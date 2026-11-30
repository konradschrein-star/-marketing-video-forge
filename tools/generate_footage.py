"""Generate bespoke cinema videos (Veo / Seedance) and editorial images via the Avatarity API.

Usage:
  python tools/generate_footage.py jobs.json --out campaigns/<name>/assets/generated --concurrency 3

Security:
  - Reads AVATARITY_API_KEY from environment, then repo `.env.local`, then AVATARITY_ENV_FILE.
  - Never prints or logs API keys.
"""
from __future__ import annotations

import argparse
import base64
import json
import mimetypes
import os
import sys
import threading
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

BASE = os.environ.get("AVATARITY_BASE_URL", "https://avatarity.dev/v1")
REPO_ROOT = Path(__file__).resolve().parent.parent
POLL_SECONDS = 8
TIMEOUT_SECONDS = 20 * 60
_lock = threading.Lock()


def load_key() -> str:
    key = os.environ.get("AVATARITY_API_KEY", "").strip()
    if key:
        return key
    candidates = [REPO_ROOT / ".env.local", REPO_ROOT / ".env"]
    if os.environ.get("AVATARITY_ENV_FILE"):
        candidates.insert(0, Path(os.environ["AVATARITY_ENV_FILE"]))
    for env_file in candidates:
        if env_file.exists():
            for line in env_file.read_text(encoding="utf-8", errors="ignore").splitlines():
                if line.startswith("AVATARITY_API_KEY="):
                    val = line.split("=", 1)[1].strip().strip('"').strip("'")
                    if val:
                        return val
    raise SystemExit("AVATARITY_API_KEY not found in env, .env.local, or AVATARITY_ENV_FILE")


def log(msg: str) -> None:
    with _lock:
        print(time.strftime("%H:%M:%S"), msg, flush=True)


def request(key: str, method: str, path: str, body: dict | None = None) -> dict:
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(
        path if path.startswith("http") else BASE + path,
        data=data,
        method=method,
        headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
    )
    try:
        with urllib.request.urlopen(req, timeout=120) as res:
            return json.loads(res.read().decode() or "{}")
    except urllib.error.HTTPError as err:
        detail = err.read().decode(errors="replace")[:500]
        raise RuntimeError(f"HTTP {err.code} {method} {path}: {detail}") from None


def as_image_ref(value: str) -> str:
    if value.startswith(("http://", "https://", "data:")):
        return value
    p = Path(value)
    mime = mimetypes.guess_type(p.name)[0] or "image/png"
    return f"data:{mime};base64," + base64.b64encode(p.read_bytes()).decode()


def download(key: str, url: str, dest: Path) -> None:
    headers = {"Authorization": f"Bearer {key}"} if "avatarity.dev" in url else {}
    req = urllib.request.Request(url, headers=headers)
    tmp = dest.with_suffix(dest.suffix + ".part")
    with urllib.request.urlopen(req, timeout=300) as res, open(tmp, "wb") as fh:
        while chunk := res.read(1 << 20):
            fh.write(chunk)
    tmp.replace(dest)


def submit(key: str, job: dict) -> dict:
    kind = job.get("kind", "video")
    if kind == "video":
        body = {
            "model": job.get("model", "veo-3.1-lite"),
            "prompt": job["prompt"],
            "aspect_ratio": job.get("aspect_ratio", "16:9"),
            "resolution": job.get("resolution", "1080p"),
        }
        for field in ("start_frame", "end_frame"):
            if job.get(field):
                body[field] = as_image_ref(job[field])
        return request(key, "POST", "/videos/generations", body)
    body = {
        "model": job.get("model", "nano-banana-pro"),
        "prompt": job["prompt"],
        "n": 1,
        "aspect_ratio": job.get("aspect_ratio", "16:9"),
    }
    if job.get("reference_images"):
        body["reference_images"] = [as_image_ref(r) for r in job["reference_images"]]
    return request(key, "POST", "/images/create", body)


def task_id_of(res: dict) -> str | None:
    for key in ("id", "task_id"):
        if res.get(key):
            return res[key]
    data = res.get("data")
    if isinstance(data, dict):
        return data.get("id") or data.get("task_id")
    return None


def image_url_of(res: dict) -> str | None:
    for key in ("image_url", "url"):
        if isinstance(res.get(key), str):
            return res[key]
    for key in ("images", "data", "image_urls", "output"):
        val = res.get(key)
        if isinstance(val, list) and val:
            first = val[0]
            if isinstance(first, str):
                return first
            if isinstance(first, dict):
                return first.get("url") or first.get("image_url") or (
                    "data:image/png;base64," + first["b64_json"] if first.get("b64_json") else None
                )
    return None


def run_job(key: str, job: dict, out: Path) -> dict:
    name = job["name"]
    ext = ".mp4" if job.get("kind", "video") == "video" else ".png"
    dest = out / f"{name}{ext}"
    if dest.exists():
        return {"name": name, "status": "skipped", "file": str(dest)}
    last = "unknown"
    for attempt in range(1, 3):
        try:
            res = submit(key, job)
            tid = task_id_of(res)
            log(f"{name}: submitted {tid or '(sync)'} try {attempt}")
            started = time.time()
            while True:
                url = res.get("video_url") or image_url_of(res)
                status = res.get("status") or (res.get("data") or {}).get("status")
                if url and status in (None, "succeeded"):
                    if url.startswith("data:"):
                        dest.write_bytes(base64.b64decode(url.split(",", 1)[1]))
                    else:
                        download(key, url, dest)
                    log(f"{name}: done -> {dest.name}")
                    return {"name": name, "status": "succeeded", "task_id": tid, "file": str(dest)}
                if status in ("failed", "cancelled"):
                    raise RuntimeError(json.dumps(res.get("error") or res)[:400])
                if not tid or time.time() - started > TIMEOUT_SECONDS:
                    raise RuntimeError(f"no result (status={status})")
                time.sleep(POLL_SECONDS)
                res = request(key, "GET", f"/tasks/{tid}")
                if isinstance(res.get("data"), dict) and "status" in res["data"]:
                    res = res["data"]
        except Exception as err:  # noqa: BLE001
            log(f"{name}: FAILED try {attempt}: {err}")
            last = str(err)
            if "CONTENT_POLICY" in last or ("HTTP 4" in last and "HTTP 429" not in last):
                break
            time.sleep(15)
    return {"name": name, "status": "failed", "error": last}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("jobs")
    ap.add_argument("--out", required=True)
    ap.add_argument("--concurrency", type=int, default=3)
    args = ap.parse_args()
    key = load_key()
    jobs = json.loads(Path(args.jobs).read_text(encoding="utf-8"))
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    manifest_path = out / "manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8")) if manifest_path.exists() else {}
    with ThreadPoolExecutor(max_workers=args.concurrency) as pool:
        futures = {pool.submit(run_job, key, j, out): j for j in jobs}
        for fut in as_completed(futures):
            job = futures[fut]
            result = fut.result()
            with _lock:
                manifest[job["name"]] = {
                    **{k: v for k, v in job.items() if k not in ("start_frame", "end_frame", "reference_images")},
                    **result,
                }
                manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    failed = [n for n, r in manifest.items() if r.get("status") == "failed"]
    print(json.dumps({"total": len(manifest), "failed": failed}))
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
