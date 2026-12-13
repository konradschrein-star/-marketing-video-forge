"""Unbiased, Realistic Native Gemini Video Reviewer (`tools/gemini_video_qc.py`) via TubeAPI `POST /v1/video-qc/chats`.

LOCKED-IN ANTI-POISONING DESIGN (Gen 17):
- Zero prescriptive rubrics, zero hard score caps, zero leading `--goal` flattery.
- Only gives the judge three neutral facts: Purpose, Who it is for, and Which platform it is for.
- Asks strictly for: in-depth analysis, fair criticism, big and small flaws, and a realistic performance verdict.
- Preserves exact source aspect ratio in proxy upload (16:9 -> 1280x720, 9:16 -> 720x1280, 1:1 -> 720x720).

Usage:
  python tools/gemini_video_qc.py path/to/video.mp4 \
    --purpose "Promotional launch video for TubeAPI" \
    --audience "AI builders, indie hackers, and video creators" \
    --platform "X (Twitter)"
"""
from __future__ import annotations

import argparse
import base64
import json
import os
import subprocess
import tempfile
from pathlib import Path
from typing import Any

VPS_HOST = os.environ.get("TUBEAPI_QC_SSH_HOST", "").strip()

REALISTIC_JUDGE_PROMPT = """Context:
- Intended purpose: {purpose}
- Intended audience: {audience}
- Intended platform: {platform}{facts_block}

Watch the entire video and listen to the full audio carefully.
Give:
- An in-depth analysis
- Fair criticism
- Big flaws and short/small flaws (include timestamps where helpful)
- Who this actually feels like it is for, which platform it actually fits, and what its purpose actually comes across as
- A realistic assessment of how this would perform

Be plain, honest, and realistic."""

REMOTE_CHAT_PY = r"""
import base64, glob, json, sys, time, urllib.error, urllib.request

def get_tok():
    for pat in ["/etc/veoforge/*.env", "/opt/veoforge-gateway/.env"]:
        for p in sorted(glob.glob(pat)):
            if "b2b" in p:
                continue
            for ln in open(p, encoding="utf-8", errors="ignore"):
                for k in ("VEOFLOW_API_TOKEN=", "MASTER_BEARER_TOKEN="):
                    if k in ln and not ln.strip().startswith("#"):
                        v = ln.split(k, 1)[1].strip().strip('"').strip("'")
                        if v:
                            return v
    return ""

def get_gw():
    for port in (5954, 5952):
        try:
            with urllib.request.urlopen(f"http://127.0.0.1:{port}/ready", timeout=2) as r:
                if r.status == 200:
                    return f"http://127.0.0.1:{port}"
        except Exception:
            pass
    return "http://127.0.0.1:5954"

req_in = json.loads(sys.stdin.buffer.read().decode("utf-8"))
video_bytes = base64.b64decode(req_in["video_b64"])
fname = req_in.get("filename", "qc_target.mp4")
tok, gw = get_tok(), get_gw()
hdrs = {"Authorization": f"Bearer {tok}", "Content-Type": "application/json", "User-Agent": "TubeAPI-Forge-Judge/4.0"}

# 1. Presigned upload
pr = urllib.request.Request(
    f"{gw}/v1/storage/presigned-put",
    data=json.dumps({"filename": fname, "mime_type": "video/mp4", "content_type": "video/mp4", "size_bytes": len(video_bytes)}).encode(),
    headers=hdrs,
    method="POST",
)
try:
    with urllib.request.urlopen(pr, timeout=30) as resp:
        up = json.loads(resp.read().decode())
except urllib.error.HTTPError as e:
    raise RuntimeError(f"PRESIGN HTTP {e.code} on {gw}: {e.read().decode('utf-8','replace')[:400]}")

upload_id = up.get("upload_id") or up.get("id")
put_url = up.get("upload_url") or up.get("url")
if put_url.startswith("/"):
    put_url = gw + put_url
put_hdrs = {"Content-Type": "video/mp4"}
if "/v1/storage/upload/" in put_url:
    put_hdrs["Authorization"] = f"Bearer {tok}"
with urllib.request.urlopen(urllib.request.Request(put_url, data=video_bytes, headers=put_hdrs, method="PUT"), timeout=90) as presp:
    presp.read()

# 2. Submit unbiased review via POST /v1/video-qc/chats
body = {
    "prompt": req_in["prompt"][:3980],
    "attachments": [{"upload_id": upload_id, "label": fname}],
    "model": req_in.get("model", "qc-deep"),
    "ingest_quality": req_in.get("ingest_quality", "high"),
    "auto_detect_cuts": True,
    "language": "en",
    "wait_seconds": 75,
}
res = None
for _attempt in range(6):
    qr = urllib.request.Request(f"{gw}/v1/video-qc/chats", data=json.dumps(body).encode(), headers=hdrs, method="POST")
    try:
        with urllib.request.urlopen(qr, timeout=110) as qresp:
            res = json.loads(qresp.read().decode())
        break
    except urllib.error.HTTPError as e:
        err_body = e.read().decode("utf-8", "replace")
        if e.code in (429, 502, 503, 504) and _attempt < 5:
            wait_s = min(35, 10 + _attempt * 6)
            sys.stderr.write(f"[JUDGE] HTTP {e.code} busy (attempt {_attempt + 1}/6); retrying in {wait_s}s...\n")
            sys.stderr.flush()
            time.sleep(wait_s)
            continue
        raise RuntimeError(f"HTTP {e.code} from /v1/video-qc/chats: {err_body[:600]}")
if res is None:
    raise RuntimeError("Exhausted retries posting to /v1/video-qc/chats")

poll_url = res.get("poll_url")
chat_id = res.get("chat_id") or res.get("id")
turn_id = res.get("turn_id") or ((res.get("turn") or {}).get("id"))
st = str(res.get("status") or res.get("state") or ((res.get("turn") or {}).get("status")) or "").lower()

if st in ("queued", "running", "processing", "pending", "accepted") or (poll_url and not res.get("answer") and not res.get("reply") and not res.get("text")):
    url = poll_url or (f"/v1/video-qc/chats/{chat_id}/turns/{turn_id}" if (chat_id and turn_id) else f"/v1/video-qc/chats/{chat_id}")
    if url.startswith("/"):
        url = gw + url
    for _ in range(50):
        time.sleep(3)
        with urllib.request.urlopen(urllib.request.Request(url, headers=hdrs), timeout=30) as gr:
            res = json.loads(gr.read().decode())
        st = str(res.get("status") or res.get("state") or ((res.get("turn") or {}).get("status")) or "").lower()
        if st in ("completed", "succeeded", "done", "failed", "error"):
            break

print(json.dumps(res))
"""


def build_proxy_mp4(src: Path, dst: Path, fps: int = 30) -> None:
    """Preserve exact source aspect ratio (16:9 -> 1280x720, 9:16 -> 720x1280, 1:1 -> 720x720)."""
    vf = (
        f"scale='if(gt(iw,ih),min(1280,iw),if(lt(iw,ih),min(720,iw),min(720,iw)))':"
        f"'if(gt(iw,ih),-2,if(lt(iw,ih),-2,min(720,ih)))':flags=lanczos,setsar=1,fps={fps}"
    )
    subprocess.run(
        [
            "ffmpeg", "-y", "-v", "error", "-i", str(src),
            "-vf", vf,
            "-c:v", "libx264", "-crf", "21", "-preset", "fast", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "160k", "-ac", "2", "-ar", "48000",
            "-movflags", "+faststart", str(dst),
        ],
        check=True,
    )


def extract_review_text(data: dict[str, Any]) -> str:
    for k in ("answer", "reply", "text", "content", "output_text", "message"):
        v = data.get(k)
        if isinstance(v, str) and v.strip():
            return v.strip()
    turn = data.get("turn")
    if isinstance(turn, dict):
        for k in ("answer", "reply", "text", "content", "assistant_text", "response_text"):
            v = turn.get(k)
            if isinstance(v, str) and v.strip():
                return v.strip()
        am = turn.get("assistant_message")
        if isinstance(am, dict) and isinstance(am.get("content"), str):
            return am["content"].strip()
    msg_lists = []
    if isinstance(data.get("messages"), list):
        msg_lists.append(data["messages"])
    chat_obj = data.get("chat")
    if isinstance(chat_obj, dict) and isinstance(chat_obj.get("messages"), list):
        msg_lists.append(chat_obj["messages"])
    for msgs in msg_lists:
        for m in reversed(msgs):
            if isinstance(m, dict) and m.get("role") == "assistant":
                txt = m.get("text") or m.get("content")
                if isinstance(txt, str) and txt.strip():
                    return txt.strip()
    return json.dumps(data, indent=2)[:5000]


def run_judge(
    video_path: Path,
    purpose: str,
    audience: str,
    platform: str,
    facts: str = "",
    model: str = "qc-deep",
    ingest: str = "high",
    fps: int = 30,
) -> dict[str, Any]:
    if not VPS_HOST:
        raise RuntimeError("Set TUBEAPI_QC_SSH_HOST env var (SSH alias or host running TubeAPI /v1/video-qc/chats).")
    facts_block = f"\n- Reference facts (if mentioned): {facts.strip()}" if facts.strip() else ""
    prompt = REALISTIC_JUDGE_PROMPT.format(
        purpose=purpose.strip() or "Promotional / launch video",
        audience=audience.strip() or "General tech, creator, and builder audience scrolling on mobile",
        platform=platform.strip() or "X (Twitter)",
        facts_block=facts_block,
    )
    with tempfile.TemporaryDirectory() as td:
        proxy = Path(td) / f"{video_path.stem}_proxy.mp4"
        build_proxy_mp4(video_path, proxy, fps=fps)
        raw_bytes = proxy.read_bytes()
    print(f"[JUDGE] Uploading {video_path.name} ({len(raw_bytes)/1e6:.2f} MB proxy, {fps}fps) -> /v1/video-qc/chats ({model}, {ingest})...", flush=True)
    payload = json.dumps({
        "filename": video_path.name,
        "video_b64": base64.b64encode(raw_bytes).decode("ascii"),
        "prompt": prompt,
        "model": model,
        "ingest_quality": ingest,
    }).encode("utf-8")
    b64_py = base64.b64encode(REMOTE_CHAT_PY.encode("utf-8")).decode("ascii")
    res = subprocess.run(
        ["ssh", "-o", "BatchMode=yes", "-o", "ConnectTimeout=10", VPS_HOST,
         f"python3 -c \"import base64; exec(base64.b64decode('{b64_py}').decode('utf-8'))\""],
        input=payload,
        capture_output=True,
        timeout=420,
    )
    if res.returncode != 0:
        raise RuntimeError(f"Judge failed (rc={res.returncode}): {res.stderr.decode('utf-8','replace')[-900:]}")
    data = json.loads(res.stdout.decode("utf-8", "replace"))
    qa_dir = video_path.parent.parent / "qa"
    qa_dir.mkdir(parents=True, exist_ok=True)
    out_json = qa_dir / f"{video_path.stem}_judge.json"
    out_md = qa_dir / f"{video_path.stem}_judge.md"
    out_json.write_text(json.dumps(data, indent=2), encoding="utf-8")
    review_txt = extract_review_text(data)
    out_md.write_text(review_txt + "\n", encoding="utf-8")
    print(f"\n================ REALISTIC JUDGE: {video_path.name} ================\n{review_txt}\n=====================================================================\n", flush=True)
    return data


def main() -> None:
    ap = argparse.ArgumentParser(description="Simple, unbiased, realistic native Gemini video judge via TubeAPI /v1/video-qc/chats")
    ap.add_argument("video", type=Path)
    ap.add_argument("--purpose", default="Promotional launch / advertising video", help="What is the purpose of this video?")
    ap.add_argument("--audience", default="Creators, developers, and general social media scrollers", help="Who is this video for?")
    ap.add_argument("--platform", default="X (Twitter)", help="Which platform is this video for?")
    ap.add_argument("--facts", default="", help="Optional neutral product facts to verify if mentioned (never leading goals)")
    ap.add_argument("--facts-file", type=Path, default=None, help="Optional UTF-8 file of neutral product facts")
    ap.add_argument("--fps", type=int, choices=(30, 60), default=30, help="Proxy framerate (use 60 for fast-cut edits)")
    ap.add_argument("--model", choices=("qc-fast", "qc-standard", "qc-deep", "qc-max"), default="qc-deep")
    ap.add_argument("--ingest", choices=("auto", "low", "medium", "high", "original"), default="high")
    args = ap.parse_args()
    facts_text = args.facts_file.read_text(encoding="utf-8").strip() if args.facts_file else args.facts
    run_judge(
        video_path=args.video,
        purpose=args.purpose,
        audience=args.audience,
        platform=args.platform,
        facts=facts_text,
        model=args.model,
        ingest=args.ingest,
        fps=args.fps,
    )


if __name__ == "__main__":
    main()
