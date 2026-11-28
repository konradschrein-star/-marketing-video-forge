#!/usr/bin/env python3
"""Serial Omni clip runner for the aura-meme videos (runs on VPS1; copy of the syndicate-ads runner).

Usage: python3 vps1_runner.py <workdir>
  <workdir>/jobs.json      list of {name, prompt, negative_prompt, duration, model, aspect_ratio}
  <workdir>/clips/<name>.mp4  downloaded output (existing files are skipped)
  <workdir>/results.jsonl  one line per finished task
  <workdir>/STOP           written (with the reason) when the runner must not continue

The QA key is read from /etc/veoforge/qa-models.env into a 0600 header file; never printed.
One clip at a time (free Omni is per-user serial). Stops on any submit error, on any
non-zero cost, on a per-user limit code, or after 3 failed tasks in a row.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import time
from pathlib import Path

BASE_URL = "https://avatarity.dev"
RESOLVE = ["--resolve", "avatarity.dev:443:127.0.0.1"]
POLL_S = 15
SPACING_S = 90  # gap between submissions (capacity is tight)
SLOW_S = 15 * 60  # a task that took longer than this pauses the queue
SLOW_PAUSE_S = 30 * 60
TASK_TIMEOUT_S = 30 * 60


def log(msg: str) -> None:
    print(f"{time.strftime('%H:%M:%S', time.gmtime())}Z {msg}", flush=True)


def header_file(workdir: Path) -> Path:
    key = ""
    for line in Path("/etc/veoforge/qa-models.env").read_text().splitlines():
        if line.startswith("QA_MODELS_PROD_KEY="):
            key = line.split("=", 1)[1].strip().strip("'\"")
    if not key:
        raise SystemExit("QA_MODELS_PROD_KEY missing")
    h = workdir / ".h"
    old = os.umask(0o077)
    try:
        h.write_text(f"Authorization: Bearer {key}\n")
    finally:
        os.umask(old)
    return h


def curl_json(args: list[str]) -> tuple[int, dict | str]:
    proc = subprocess.run(
        ["curl", "-s", "-m", "60", "-w", "\n%{http_code}", *RESOLVE, *args],
        capture_output=True, text=True,
    )
    body, _, code = proc.stdout.rpartition("\n")
    try:
        status = int(code)
    except ValueError:
        status = 0
    try:
        return status, json.loads(body)
    except json.JSONDecodeError:
        return status, body


def stop(workdir: Path, reason: str) -> None:
    (workdir / "STOP").write_text(reason + "\n")
    log(f"STOP: {reason}")
    sys.exit(3)


def main() -> None:
    workdir = Path(sys.argv[1]).resolve()
    clips = workdir / "clips"
    clips.mkdir(exist_ok=True)
    h = header_file(workdir)
    results = workdir / "results.jsonl"

    while True:
        if (workdir / "STOP").exists():
            log("STOP file present; exiting")
            return
        jobs = json.loads((workdir / "jobs.json").read_text())
        done = {p.stem for p in clips.glob("*.mp4")}
        failed = set()
        if results.exists():
            for line in results.read_text().splitlines():
                try:
                    r = json.loads(line)
                except json.JSONDecodeError:
                    continue
                if r.get("status") != "completed":
                    failed.add(r["name"])
        todo = [j for j in jobs if j["name"] not in done and j["name"] not in failed]
        if not todo:
            log("queue empty; idle 60s (append jobs to jobs.json to continue)")
            time.sleep(60)
            continue
        job = todo[0]
        pending = workdir / "pending.json"
        if pending.exists():
            p = json.loads(pending.read_text())
            if p.get("name") == job["name"]:
                task_id = p["task_id"]
                log(f"resuming {job['name']} -> {task_id}")
                pending.unlink()
                poll_and_record(workdir, h, job, task_id, results, clips, float(p.get("at", time.time())))
                continue
        body = {k: job[k] for k in ("model", "prompt", "negative_prompt", "duration", "aspect_ratio") if k in job}
        req = workdir / "req.json"
        req.write_text(json.dumps(body))
        status, resp = curl_json([
            "-X", "POST", f"{BASE_URL}/v1/video/generations",
            "-H", f"@{h}", "-H", "content-type: application/json", "--data", f"@{req}",
        ])
        text = json.dumps(resp) if not isinstance(resp, str) else resp
        if status == 429 or "ONE_AT_A_TIME" in text.upper():
            log(f"busy (HTTP {status}); retry {job['name']} in 30s")
            time.sleep(30)
            continue
        if status not in (200, 201, 202) or not isinstance(resp, dict) or not resp.get("task_id"):
            if "LIMIT" in text.upper():
                stop(workdir, f"limit on submit {job['name']}: HTTP {status} {text[:400]}")
            stop(workdir, f"submit failed {job['name']}: HTTP {status} {text[:400]}")
        task_id = resp["task_id"]
        log(f"submitted {job['name']} -> {task_id}")
        (workdir / "pending.json").write_text(json.dumps({"name": job["name"], "task_id": task_id, "at": time.time()}))
        poll_and_record(workdir, h, job, task_id, results, clips, time.time())
        (workdir / "pending.json").unlink(missing_ok=True)


FAILS = {"in_row": 0}


def poll_and_record(workdir: Path, h: Path, job: dict, task_id: str, results: Path, clips: Path, t0: float) -> None:
    q: dict = {}
    while time.time() - t0 < TASK_TIMEOUT_S:
        time.sleep(POLL_S)
        st, q2 = curl_json([f"{BASE_URL}/v1/video/query?task_id={task_id}", "-H", f"@{h}"])
        if not isinstance(q2, dict):
            continue
        q = q2
        if q.get("status") in ("completed", "succeeded", "failed", "error", "cancelled"):
            break
    state = q.get("status", "timeout")
    cost = q.get("actual_cost_units") or 0
    rec = {
        "name": job["name"], "task_id": task_id, "status": "completed" if state in ("completed", "succeeded") else state,
        "cost_units": cost, "error": q.get("error"), "secs": round(time.time() - t0),
        "at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
    }
    if rec["status"] == "completed":
        url = q.get("video_url") or q.get("url") or ""
        if url.startswith("/"):
            url = BASE_URL + url
        out = clips / f"{job['name']}.mp4"
        tmp = clips / f".{job['name']}.part"
        subprocess.run(["curl", "-s", "-L", "-m", "300", *RESOLVE, url, "-H", f"@{h}", "-o", str(tmp)], check=False)
        if tmp.exists() and tmp.stat().st_size > 100_000:
            tmp.rename(out)
            rec["bytes"] = out.stat().st_size
            FAILS["in_row"] = 0
        else:
            rec["status"] = "download_failed"
    if rec["status"] != "completed":
        FAILS["in_row"] += 1
    with results.open("a") as f:
        f.write(json.dumps(rec) + "\n")
    log(f"{job['name']} {rec['status']} cost={cost} err={rec['error']} {rec['secs']}s")
    if cost and float(cost) > 0:
        stop(workdir, f"non-zero cost {cost} on {job['name']} ({task_id})")
    if rec["error"] and "LIMIT" in json.dumps(rec["error"]).upper():
        stop(workdir, f"limit on task {job['name']}: {rec['error']}")
    if FAILS["in_row"] >= 3:
        stop(workdir, "3 failed tasks in a row")
    if rec["secs"] > SLOW_S:
        log(f"slow task ({rec['secs']}s): pausing {SLOW_PAUSE_S}s")
        time.sleep(SLOW_PAUSE_S)
    else:
        time.sleep(SPACING_S)


if __name__ == "__main__":
    main()
