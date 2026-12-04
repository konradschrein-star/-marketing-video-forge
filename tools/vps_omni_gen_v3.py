#!/usr/bin/env python3
"""Generate fresh Omni 1.2 Flash video clips via VPS1's Sovereign Internal Layer-1 API
with full support for:
  - Character Reference Portraits (`reference_images`: local paths auto-encoded to JPEG data URLs)
  - Live Persistent Custom Voices (`voices`: [{tag, voiceId}] including `cv_...` IDs!)
  - Concurrent generation (`--concurrency 2`), 3x retries, resumable skip-if-exists
  - Zero secret printing
"""
from __future__ import annotations

import argparse
import base64
import concurrent.futures
import io
import json
import subprocess
import sys
import time
from pathlib import Path
from typing import Any

from PIL import Image

VPS_HOST = "65.108.6.149"


def image_to_data_url(img_path: Path, max_side: int = 1024, quality: int = 88) -> str:
    """Convert any local image to a compact JPEG data URL for VPS1 inline-frames materialization."""
    im = Image.open(img_path).convert("RGB")
    w, h = im.size
    if max(w, h) > max_side:
        scale = max_side / float(max(w, h))
        im = im.resize((int(w * scale), int(h * scale)), Image.Resampling.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, format="JPEG", quality=quality)
    b64 = base64.b64encode(buf.getvalue()).decode("ascii")
    return f"data:image/jpeg;base64,{b64}"


def run_vps_python_stdin(py_code: str, payload_json_bytes: bytes, timeout_s: int = 340) -> subprocess.CompletedProcess[str]:
    """Run remote python on VPS1 passing potentially large JSON payload cleanly over stdin."""
    py_b64 = base64.b64encode(py_code.encode("utf-8")).decode("ascii")
    cmd = [
        "ssh", "-o", "BatchMode=yes", "-o", "ConnectTimeout=10", "-o", "ServerAliveInterval=20",
        VPS_HOST,
        f"python3 -c \"import base64; exec(base64.b64decode('{py_b64}').decode('utf-8'))\"",
    ]
    return subprocess.run(
        cmd,
        input=payload_json_bytes,
        capture_output=True,
        timeout=timeout_s,
    )


def generate_one_attempt(job: dict[str, Any], out_path: Path, remote_workdir: str = "/tmp/mvf_omni_v3") -> dict[str, Any]:
    name = job["name"]
    model = job.get("model", "omni-1.2-flash")
    duration = int(job.get("duration", 8))
    aspect = job.get("aspect_ratio", "16:9")
    prompt = job["prompt"]

    body: dict[str, Any] = {
        "prompt": prompt,
        "model": model,
        "durationSeconds": duration,
        "aspectRatio": aspect,
        "useDirectRpcOnly": False,
        "asyncMode": True,
    }

    # Optional character reference portrait(s)
    ref_imgs = job.get("reference_images") or []
    if ref_imgs:
        data_urls = []
        for p in ref_imgs:
            p_path = Path(p)
            if p_path.is_file():
                data_urls.append(image_to_data_url(p_path))
        if data_urls:
            body["referenceImages"] = data_urls

    # Optional persistent custom voices (cv_... or preset IDs)
    voices = job.get("voices") or []
    if voices and body.get("referenceImages"):
        body["voices"] = voices

    remote_mp4 = f"{remote_workdir}/{name}_{int(time.time())}.mp4"
    envelope = json.dumps({"body": body, "name": name, "remote_mp4": remote_mp4, "remote_workdir": remote_workdir}).encode("utf-8")

    remote_py = r"""
import json, pathlib, re, shutil, sys, time, urllib.request, urllib.error

env_in = json.loads(sys.stdin.buffer.read().decode("utf-8"))
body_bytes = json.dumps(env_in["body"]).encode("utf-8")
name = env_in["name"]
remote_mp4 = env_in["remote_mp4"]
remote_workdir = env_in["remote_workdir"]

pathlib.Path(remote_workdir).mkdir(parents=True, exist_ok=True)
env_txt = pathlib.Path("/etc/veoforge-node.env").read_text(errors="replace")
m = re.search(r"^(?:SOVEREIGN_INTERNAL_SECRET|VEOFLOW_API_TOKEN)=(.+)$", env_txt, re.M)
if not m:
    print(json.dumps({"ok": False, "name": name, "error": "VEOFLOW_API_TOKEN missing"}))
    raise SystemExit(0)
token = m.group(1).strip().strip("'\"")

base = "http://127.0.0.1:5951"
headers = {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}

job_id = None
for attempt in range(8):
    req = urllib.request.Request(f"{base}/internal/v1/video/generate", data=body_bytes, method="POST", headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            submit_resp = json.loads(r.read().decode("utf-8"))
        job_id = submit_resp.get("jobId") or submit_resp.get("taskId")
        if job_id:
            break
        print(json.dumps({"ok": False, "name": name, "error": f"No jobId: {submit_resp}"}))
        raise SystemExit(0)
    except urllib.error.HTTPError as e:
        err_body = e.read().decode("utf-8", errors="replace")
        if e.code in (429, 503) or "UNAVAILABLE" in err_body.upper():
            time.sleep(15)
            continue
        print(json.dumps({"ok": False, "name": name, "http": e.code, "error": err_body[:450]}))
        raise SystemExit(0)
    except Exception as e:
        print(json.dumps({"ok": False, "name": name, "error": str(e)}))
        raise SystemExit(0)

if not job_id:
    print(json.dumps({"ok": False, "name": name, "error": "Exhausted submit retries"}))
    raise SystemExit(0)

t0 = time.time()
q = {}
while time.time() - t0 < 280:
    time.sleep(6)
    try:
        req = urllib.request.Request(f"{base}/internal/v1/jobs/{job_id}", headers={"Authorization": f"Bearer {token}"})
        with urllib.request.urlopen(req, timeout=25) as r:
            q = json.loads(r.read().decode("utf-8"))
    except Exception:
        continue
    job_obj = q.get("job") or q
    st = str(job_obj.get("status", "")).lower()
    if st in ("completed", "succeeded", "failed", "error", "cancelled", "uncertain", "delivery_failed"):
        break

job_obj = q.get("job") or q
st = str(job_obj.get("status", "timeout")).lower()
if st not in ("completed", "succeeded"):
    print(json.dumps({"ok": False, "name": name, "job_id": job_id, "status": st, "error": job_obj.get("error") or q.get("error") or "timeout", "secs": round(time.time() - t0, 1)}))
    raise SystemExit(0)

res_obj = job_obj.get("result") or job_obj.get("video") or q.get("video") or {}
if isinstance(res_obj, list) and res_obj:
    res_obj = res_obj[0]

out_file = pathlib.Path(remote_mp4)
copied = False
if isinstance(res_obj, dict):
    fp = res_obj.get("filePath") or res_obj.get("path") or res_obj.get("localPath")
    if fp and pathlib.Path(fp).exists() and pathlib.Path(fp).stat().st_size > 100_000:
        shutil.copy2(fp, out_file)
        copied = True

if not copied:
    url = ""
    if isinstance(res_obj, dict):
        url = res_obj.get("url") or res_obj.get("videoUrl") or res_obj.get("relativeUrl") or ""
    elif isinstance(res_obj, str):
        url = res_obj
    if not url:
        url = q.get("videoUrl") or ""
    if url.startswith("/"):
        url = base + url
    if url:
        tmp_part = pathlib.Path(f"{remote_mp4}.part")
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"Authorization": f"Bearer {token}"}), timeout=120) as r:
                tmp_part.write_bytes(r.read())
        except Exception:
            with urllib.request.urlopen(urllib.request.Request(url), timeout=120) as r:
                tmp_part.write_bytes(r.read())
        if tmp_part.exists() and tmp_part.stat().st_size > 100_000:
            tmp_part.replace(out_file)
            copied = True

if copied and out_file.exists():
    print(json.dumps({
        "ok": True,
        "name": name,
        "job_id": job_id,
        "profile": job_obj.get("profile"),
        "remote_path": str(out_file),
        "bytes": out_file.stat().st_size,
        "secs": round(time.time() - t0, 1),
    }))
else:
    print(json.dumps({"ok": False, "name": name, "job_id": job_id, "error": "no_video_file_found", "raw_result": str(res_obj)[:400]}))
"""
    try:
        res = run_vps_python_stdin(remote_py, envelope, timeout_s=340)
    except subprocess.TimeoutExpired:
        return {"ok": False, "name": name, "error": "ssh_timeout"}

    stdout = res.stdout.decode("utf-8", errors="replace")
    stderr = res.stderr.decode("utf-8", errors="replace")
    lines = [l for l in stdout.strip().splitlines() if l.strip()]
    if not lines:
        return {"ok": False, "name": name, "rc": res.returncode, "stderr": stderr.strip()[:300]}
    try:
        info = json.loads(lines[-1])
    except Exception:
        return {"ok": False, "name": name, "stdout": stdout[-300:], "stderr": stderr.strip()[:200]}

    if not info.get("ok"):
        return info

    remote_path = info["remote_path"]
    out_path.parent.mkdir(parents=True, exist_ok=True)
    tmp_local = out_path.with_suffix(".mp4.part")
    subprocess.run(
        ["scp", "-q", "-o", "BatchMode=yes", "-o", "ConnectTimeout=15", f"{VPS_HOST}:{remote_path}", str(tmp_local)],
        check=True,
        timeout=90,
    )
    tmp_local.replace(out_path)
    try:
        subprocess.run(
            ["ssh", "-n", "-o", "BatchMode=yes", "-o", "ConnectTimeout=10", VPS_HOST, f"rm -f {remote_path}"],
            capture_output=True,
            timeout=20,
        )
    except Exception:
        pass
    info["local_path"] = str(out_path)
    return info


def generate_with_retry(job: dict[str, Any], out_path: Path, max_retries: int = 3) -> dict[str, Any]:
    last: dict[str, Any] = {"ok": False, "name": job["name"], "error": "not_run"}
    for attempt in range(1, max_retries + 1):
        t0 = time.time()
        info = generate_one_attempt(job, out_path)
        info["attempt"] = attempt
        info["wall_secs"] = round(time.time() - t0, 1)
        info["at"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
        if info.get("ok"):
            return info
        last = info
        if attempt < max_retries:
            print(f"  RETRY {job['name']} (attempt {attempt}/{max_retries}: {str(info.get('error'))[:140]})", flush=True)
            time.sleep(12)
    return last


def main() -> None:
    ap = argparse.ArgumentParser(description="Generate Omni 1.2 Flash clips with Reference Portraits + Custom Voices via VPS1")
    ap.add_argument("--jobs", type=Path, required=True)
    ap.add_argument("--out-dir", type=Path, required=True)
    ap.add_argument("--only", nargs="*")
    ap.add_argument("--concurrency", type=int, default=2)
    ap.add_argument("--retries", type=int, default=3)
    ap.add_argument("--force", action="store_true")
    args = ap.parse_args()

    jobs: list[dict[str, Any]] = json.loads(args.jobs.read_text(encoding="utf-8"))
    if args.only:
        want = set(args.only)
        jobs = [j for j in jobs if j["name"] in want]

    args.out_dir.mkdir(parents=True, exist_ok=True)
    log_path = args.out_dir / "gen_results.jsonl"

    todo: list[tuple[int, dict[str, Any], Path]] = []
    ok_count = 0
    for idx, job in enumerate(jobs, 1):
        out_path = args.out_dir / f"{job['name']}.mp4"
        if out_path.exists() and out_path.stat().st_size > 100_000 and not args.force:
            print(f"[{idx}/{len(jobs)}] SKIP {job['name']} ({out_path.stat().st_size:,} B)", flush=True)
            ok_count += 1
        else:
            todo.append((idx, job, out_path))

    fail_count = 0
    if todo:
        def _worker(item: tuple[int, dict[str, Any], Path]) -> dict[str, Any]:
            idx, job, out_path = item
            v_str = ",".join(v.get("voiceId", "") for v in (job.get("voices") or []))
            r_cnt = len(job.get("reference_images") or [])
            print(f"[{idx}/{len(jobs)}] START {job['name']} ({job.get('aspect_ratio','16:9')}, {job.get('duration',8)}s, refs={r_cnt}, voice={v_str or 'none'})...", flush=True)
            return generate_with_retry(job, out_path, max_retries=args.retries)

        with concurrent.futures.ThreadPoolExecutor(max_workers=max(1, args.concurrency)) as ex:
            futs = [ex.submit(_worker, item) for item in todo]
            for fut in concurrent.futures.as_completed(futs):
                info = fut.result()
                with log_path.open("a", encoding="utf-8") as f:
                    f.write(json.dumps(info) + "\n")
                if info.get("ok"):
                    ok_count += 1
                    print(f"  OK {info['name']} ({info.get('bytes',0):,} B, profile={info.get('profile')}, {info.get('wall_secs')}s, try={info.get('attempt')})", flush=True)
                else:
                    fail_count += 1
                    print(f"  FAIL {info.get('name')}: {info}", flush=True)

    print(f"DONE: ok={ok_count}, fail={fail_count}", flush=True)
    sys.exit(0 if fail_count == 0 else 1)


if __name__ == "__main__":
    main()
