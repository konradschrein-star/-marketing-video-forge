#!/usr/bin/env python3
"""Generate fresh Omni 1.2 Flash / Veo 3.1 video clips via VPS1's Sovereign
Internal Layer-1 Engine API (http://127.0.0.1:5951/internal/v1/video/generate).

Upgraded v2:
- Uses concurrent.futures.as_completed (zero head-of-line blocking)
- 260s per-attempt poll timeout + automatic 3x retry with backoff on transient
  reCAPTCHA / TOO_MUCH_TRAFFIC / timeout errors
- Skips clips that already exist (>100KB) on disk
- Never writes or prints any secret locally
"""
from __future__ import annotations

import argparse
import base64
import concurrent.futures
import json
import subprocess
import sys
import time
from pathlib import Path
from typing import Any

VPS_HOST = "65.108.6.149"


def run_vps_python(py_code: str, timeout_s: int = 340) -> subprocess.CompletedProcess[str]:
    b64 = base64.b64encode(py_code.encode("utf-8")).decode("ascii")
    return subprocess.run(
        ["ssh", "-o", "ConnectTimeout=10", "-o", "ServerAliveInterval=20", VPS_HOST, f"echo {b64} | base64 -d | python3 -"],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=timeout_s,
    )


def generate_one_attempt(job: dict[str, Any], out_path: Path, remote_workdir: str = "/tmp/mvf_omni") -> dict[str, Any]:
    name = job["name"]
    model = job.get("model", "omni-1.2-flash")
    duration = int(job.get("duration", 8))
    aspect = job.get("aspect_ratio", "16:9")
    prompt = job["prompt"]
    body = {
        "prompt": prompt,
        "model": model,
        "durationSeconds": duration,
        "aspectRatio": aspect,
        "useDirectRpcOnly": False if "omni" in model else True,
        "asyncMode": True,
    }
    body_b64 = base64.b64encode(json.dumps(body).encode("utf-8")).decode("ascii")
    remote_mp4 = f"{remote_workdir}/{name}_{int(time.time())}.mp4"

    py = f"""
import base64, json, os, re, shutil, sys, time, urllib.request, urllib.error
from pathlib import Path

Path("{remote_workdir}").mkdir(parents=True, exist_ok=True)
env_txt = Path("/etc/veoforge-node.env").read_text(errors="replace")
m = re.search(r"^(?:SOVEREIGN_INTERNAL_SECRET|VEOFLOW_API_TOKEN)=(.+)$", env_txt, re.M)
if not m:
    print(json.dumps({{"ok": False, "name": "{name}", "error": "VEOFLOW_API_TOKEN missing"}}))
    raise SystemExit(0)
token = m.group(1).strip().strip("'\\"")

base = "http://127.0.0.1:5951"
headers = {{"Authorization": f"Bearer {{token}}", "Content-Type": "application/json"}}
payload = base64.b64decode("{body_b64}")

job_id = None
for attempt in range(8):
    req = urllib.request.Request(f"{{base}}/internal/v1/video/generate", data=payload, method="POST", headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=45) as r:
            submit_resp = json.loads(r.read().decode("utf-8"))
        job_id = submit_resp.get("jobId") or submit_resp.get("taskId")
        if job_id:
            break
        print(json.dumps({{"ok": False, "name": "{name}", "error": f"No jobId: {{submit_resp}}"}}))
        raise SystemExit(0)
    except urllib.error.HTTPError as e:
        err_body = e.read().decode("utf-8", errors="replace")
        if e.code in (429, 503) or "UNAVAILABLE" in err_body.upper():
            time.sleep(15)
            continue
        print(json.dumps({{"ok": False, "name": "{name}", "http": e.code, "error": err_body[:400]}}))
        raise SystemExit(0)
    except Exception as e:
        print(json.dumps({{"ok": False, "name": "{name}", "error": str(e)}}))
        raise SystemExit(0)

if not job_id:
    print(json.dumps({{"ok": False, "name": "{name}", "error": "Exhausted submit retries"}}))
    raise SystemExit(0)

t0 = time.time()
q = {{}}
while time.time() - t0 < 270:
    time.sleep(6)
    print(".", file=sys.stderr, flush=True)
    try:
        req = urllib.request.Request(f"{{base}}/internal/v1/jobs/{{job_id}}", headers={{"Authorization": f"Bearer {{token}}"}})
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
    print(json.dumps({{"ok": False, "name": "{name}", "job_id": job_id, "status": st, "error": job_obj.get("error") or q.get("error") or "timeout", "secs": round(time.time() - t0, 1)}}))
    raise SystemExit(0)

res_obj = job_obj.get("result") or job_obj.get("video") or q.get("video") or {{}}
if isinstance(res_obj, list) and res_obj:
    res_obj = res_obj[0]

out_file = Path("{remote_mp4}")
copied = False
if isinstance(res_obj, dict):
    fp = res_obj.get("filePath") or res_obj.get("path") or res_obj.get("localPath")
    if fp and Path(fp).exists() and Path(fp).stat().st_size > 100_000:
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
        tmp_part = Path("{remote_mp4}.part")
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={{"Authorization": f"Bearer {{token}}"}}), timeout=120) as r:
                tmp_part.write_bytes(r.read())
        except Exception:
            with urllib.request.urlopen(urllib.request.Request(url), timeout=120) as r:
                tmp_part.write_bytes(r.read())
        if tmp_part.exists() and tmp_part.stat().st_size > 100_000:
            tmp_part.replace(out_file)
            copied = True

if copied and out_file.exists():
    print(json.dumps({{
        "ok": True,
        "name": "{name}",
        "job_id": job_id,
        "profile": job_obj.get("profile"),
        "remote_path": str(out_file),
        "bytes": out_file.stat().st_size,
        "secs": round(time.time() - t0, 1),
    }}))
else:
    print(json.dumps({{"ok": False, "name": "{name}", "job_id": job_id, "error": "no_video_file_found", "raw_result": str(res_obj)[:400]}}))
"""
    try:
        res = run_vps_python(py, timeout_s=340)
    except subprocess.TimeoutExpired:
        return {"ok": False, "name": name, "error": "ssh_timeout"}

    lines = [l for l in res.stdout.strip().splitlines() if l.strip()]
    if not lines:
        return {"ok": False, "name": name, "rc": res.returncode, "stderr": res.stderr.strip()[:300]}
    try:
        info = json.loads(lines[-1])
    except Exception:
        return {"ok": False, "name": name, "stdout": res.stdout[-300:], "stderr": res.stderr.strip()[:200]}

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
            ["ssh", "-o", "BatchMode=yes", "-o", "ConnectTimeout=10", VPS_HOST, f"rm -f {remote_path}"],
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
            print(f"  RETRY {job['name']} (attempt {attempt}/{max_retries} failed: {str(info.get('error'))[:120]})", flush=True)
            time.sleep(12)
    return last


def main() -> None:
    ap = argparse.ArgumentParser(description="Generate Omni 1.2 / Veo clips via VPS1 Sovereign Engine API")
    ap.add_argument("--jobs", type=Path, required=True, help="JSON list of job dicts")
    ap.add_argument("--out-dir", type=Path, required=True, help="Local clips output directory")
    ap.add_argument("--only", nargs="*", help="Optional subset of job names to run")
    ap.add_argument("--concurrency", type=int, default=2, help="Max concurrent clip jobs (default: 2)")
    ap.add_argument("--retries", type=int, default=3, help="Max attempts per clip (default: 3)")
    ap.add_argument("--force", action="store_true", help="Regenerate even if local MP4 already exists")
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
            print(f"[{idx}/{len(jobs)}] START {job['name']} ({job.get('aspect_ratio', '16:9')}, {job.get('duration', 8)}s)...", flush=True)
            return generate_with_retry(job, out_path, max_retries=args.retries)

        with concurrent.futures.ThreadPoolExecutor(max_workers=max(1, args.concurrency)) as ex:
            futs = [ex.submit(_worker, item) for item in todo]
            for fut in concurrent.futures.as_completed(futs):
                info = fut.result()
                with log_path.open("a", encoding="utf-8") as f:
                    f.write(json.dumps(info) + "\n")
                if info.get("ok"):
                    ok_count += 1
                    print(
                        f"  OK {info['name']} ({info.get('bytes', 0):,} B, profile={info.get('profile')}, {info.get('wall_secs')}s, try={info.get('attempt')})",
                        flush=True,
                    )
                else:
                    fail_count += 1
                    print(f"  FAIL {info.get('name')}: {info}", flush=True)

    print(f"DONE: ok={ok_count}, fail={fail_count}", flush=True)
    sys.exit(0 if fail_count == 0 else 1)


if __name__ == "__main__":
    main()
