#!/usr/bin/env python3
"""Upload any local MP4 video to Gemini (gemini-3.1-pro-preview / gemini-2.5-pro)
for ruthless native audio+video commercial director review.

Runs the upload + Files API call from VPS1 reading GOOGLE_AI_STUDIO_KEY from
/opt/keyword-tool-v2/backend/.env (never printed or stored locally).
Deletes the uploaded temporary file on both VPS1 and Gemini Files API after review.

Usage:
  python tools/gemini_review.py --video path/to/ad.mp4 --brief "TubeAPI.io Mafia Ad" --out review.md
  python tools/gemini_review.py --video path/to/ad.mp4 --model gemini-3.1-pro-preview
"""
from __future__ import annotations

import argparse
import base64
import json
import re
import subprocess
import sys
import time
from pathlib import Path
from typing import Any

VPS_HOST = "65.108.6.149"
DEFAULT_MODEL = "gemini-3.1-pro-preview"
FALLBACK_MODEL = "gemini-2.5-pro"

DEFAULT_REVIEW_PROMPT = """You are a ruthless, world-class commercial film director, sound designer, and viral X/TikTok growth creative director reviewing a marketing video ad for TubeAPI.io (an ultra-low-cost AI video & avatar API + Studio; dark obsidian & slate-blue `#7A94B0` aesthetic, Linear/ElevenLabs luxury minimalism).

Watch the ENTIRE video carefully WITH AUDIO from 0:00 to the very last frame. Do NOT be polite or vague. Grade it as if your own money and reputation are on the line.

Return your critique in this exact structured format:

## Overall Verdict
- **Score:** X.X / 10 (9.0+ = genuinely elite, ready to ship to X/TikTok; 7.5-8.9 = good but needs another edit pass; <7.5 = reject/rework)
- **Ship Status:** SHIP | ITERATE | REJECT
- **One-Line Gut Reaction:** (Honest first impression in one sharp sentence)

## Audio & Sound Design Audit (CRITICAL)
- Does ANY clip have leaked/hallucinated background music colliding with the main soundtrack? Give exact timestamps if yes.
- Is every spoken line crisp, intelligible, and well-balanced against the music bed? Any muddy/quiet/clipped/robotic/metallic audio artifacts?
- Does the music drop / swell hit the exact right emotional or comedic beat?

## Pacing, Cuts & Acting Audit (CRITICAL)
- Are ANY scenes cut too early (cutting off a word, punchline, facial reaction, or exit action)? List exact timestamps.
- Are ANY shots dragging too long or losing momentum? List exact timestamps.
- How is the 0-3 second hook? Does it stop the scroll instantly?

## Visuals, Typography, Brand & Readability
- Check subtitles/captions: are they readable, well-timed, properly placed, and free of spelling errors or awkward flashes?
- Check titles, overlays, and end card: does it feel expensive, restrained, cohesive in the TubeAPI.io Slate Blue (`#7A94B0`) + obsidian dark aesthetic? Any ugly cyan/neon leftovers, old "Avatarity" branding where it should say TubeAPI.io, AI artifacts, deformed hands, watermarks, or accidental logos?
- Is the TubeAPI.io value proposition crystal clear by the end?

## Exact Timestamped Fix List (Prioritized P0 -> P2)
List concrete, actionable edits with exact `MM:SS` timestamps that would push this edit to a true 9.5/10. If it already hits 9.0+, note any tiny polish opportunities.
"""


def run_vps_python(py_code: str, timeout_s: int = 360) -> subprocess.CompletedProcess[str]:
    b64 = base64.b64encode(py_code.encode("utf-8")).decode("ascii")
    remote_cmd = f"echo {b64} | base64 -d | python3 -"
    return subprocess.run(
        ["ssh", "-o", "ConnectTimeout=10", "-o", "ServerAliveInterval=20", VPS_HOST, remote_cmd],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=timeout_s,
    )


def review_video_api(
    video_path: Path,
    prompt: str,
    brief: str = "",
    model: str = DEFAULT_MODEL,
) -> dict[str, Any]:
    if not video_path.exists():
        raise FileNotFoundError(f"Video not found: {video_path}")

    remote_dir = "/tmp/mvf_review"
    safe_name = f"{int(time.time())}_{re.sub(r'[^A-Za-z0-9._-]+', '_', video_path.name)}"
    remote_path = f"{remote_dir}/{safe_name}"

    subprocess.run(
        ["ssh", "-o", "ConnectTimeout=10", VPS_HOST, f"mkdir -p {remote_dir}"],
        check=True,
        capture_output=True,
    )
    subprocess.run(
        ["scp", "-q", "-o", "ConnectTimeout=20", str(video_path), f"{VPS_HOST}:{remote_path}"],
        check=True,
    )

    full_prompt = prompt
    if brief:
        full_prompt = f"CONTEXT / BRIEF FOR THIS AD:\n{brief}\n\n{prompt}"

    prompt_b64 = base64.b64encode(full_prompt.encode("utf-8")).decode("ascii")

    py = f"""
import base64, json, os, re, sys, time, urllib.request, urllib.error
from pathlib import Path

key = ""
for p in ["/opt/keyword-tool-v2/backend/.env", "/opt/content-forge/.env"]:
    fp = Path(p)
    if not fp.exists():
        continue
    txt = fp.read_text(errors="replace")
    for var in ["GOOGLE_AI_STUDIO_KEY", "GEMINI_API_KEY", "GEMINI_DIRECT_API_KEY"]:
        m = re.search(rf"^{{var}}\\s*=\\s*(.+)$", txt, re.M)
        if m:
            cand = m.group(1).strip().strip("'\\"")
            if cand:
                key = cand
                break
    if key:
        break

if not key:
    print(json.dumps({{"ok": False, "error": "No Gemini API key found on VPS1"}}))
    raise SystemExit(0)

video_file = Path("{remote_path}")
data = video_file.read_bytes()
size = len(data)
prompt_text = base64.b64decode("{prompt_b64}").decode("utf-8")
uploaded_name = None

try:
    # Step 1: Start resumable upload to Gemini Files API
    print("[vps] starting resumable upload...", file=sys.stderr, flush=True)
    start_req = urllib.request.Request(
        f"https://generativelanguage.googleapis.com/upload/v1beta/files?key={{key}}",
        data=json.dumps({{"file": {{"display_name": video_file.name}}}}).encode("utf-8"),
        method="POST",
        headers={{
            "X-Goog-Upload-Protocol": "resumable",
            "X-Goog-Upload-Command": "start",
            "X-Goog-Upload-Header-Content-Length": str(size),
            "X-Goog-Upload-Header-Content-Type": "video/mp4",
            "Content-Type": "application/json",
        }},
    )
    with urllib.request.urlopen(start_req, timeout=60) as r:
        upload_url = r.headers.get("X-Goog-Upload-URL") or r.headers.get("x-goog-upload-url")
    if not upload_url:
        raise RuntimeError("Missing X-Goog-Upload-URL header")

    # Step 2: Upload bytes
    print(f"[vps] uploading {{size}} bytes...", file=sys.stderr, flush=True)
    up_req = urllib.request.Request(
        upload_url,
        data=data,
        method="POST",
        headers={{
            "Content-Length": str(size),
            "X-Goog-Upload-Offset": "0",
            "X-Goog-Upload-Command": "upload, finalize",
        }},
    )
    with urllib.request.urlopen(up_req, timeout=180) as r:
        up_json = json.loads(r.read().decode("utf-8"))
    finfo = up_json.get("file", up_json)
    uploaded_name = finfo["name"]
    file_uri = finfo["uri"]
    print(f"[vps] uploaded {{uploaded_name}}, waiting ACTIVE...", file=sys.stderr, flush=True)

    # Step 3: Poll until ACTIVE
    t0 = time.time()
    while time.time() - t0 < 180:
        poll_req = urllib.request.Request(
            f"https://generativelanguage.googleapis.com/v1beta/{{uploaded_name}}?key={{key}}"
        )
        with urllib.request.urlopen(poll_req, timeout=30) as r:
            st = json.loads(r.read().decode("utf-8"))
        state = st.get("state")
        if state == "ACTIVE":
            print(f"[vps] ACTIVE in {{round(time.time()-t0, 1)}}s", file=sys.stderr, flush=True)
            break
        if state == "FAILED":
            raise RuntimeError(f"Gemini file processing FAILED: {{st}}")
        time.sleep(2.0)
    else:
        raise RuntimeError("Timed out waiting for Gemini uploaded video to become ACTIVE")

    # Step 4: Call generateContent (try requested model, then fallbacks)
    models_to_try = ["{model}"]
    for fb in ["gemini-3.1-pro-preview", "gemini-3-flash-preview", "gemini-2.5-flash"]:
        if fb not in models_to_try:
            models_to_try.append(fb)

    errors = []
    ok_sent = False
    for mdl in models_to_try:
        print(f"[vps] calling {{mdl}}...", file=sys.stderr, flush=True)
        gcfg = {{"temperature": 0.35, "maxOutputTokens": 4096}}
        if "gemini-3" in mdl:
            gcfg["thinkingConfig"] = {{"thinkingLevel": "low"}}
        gen_body = json.dumps({{
            "contents": [{{
                "role": "user",
                "parts": [
                    {{"file_data": {{"mime_type": "video/mp4", "file_uri": file_uri}}}},
                    {{"text": prompt_text}},
                ],
            }}],
            "generationConfig": gcfg,
        }}).encode("utf-8")
        gen_req = urllib.request.Request(
            f"https://generativelanguage.googleapis.com/v1beta/models/{{mdl}}:generateContent?key={{key}}",
            data=gen_body,
            method="POST",
            headers={{"Content-Type": "application/json"}},
        )
        try:
            t_gen = time.time()
            with urllib.request.urlopen(gen_req, timeout=150) as r:
                resp = json.loads(r.read().decode("utf-8"))
            print(f"[vps] {{mdl}} answered in {{round(time.time()-t_gen, 1)}}s", file=sys.stderr, flush=True)
            cands = resp.get("candidates") or []
            parts = (cands[0].get("content") or {{}}).get("parts") or [] if cands else []
            text = "\\n".join(p.get("text", "") for p in parts if p.get("text") and not p.get("thought"))
            if not text:
                text = "\\n".join(p.get("text", "") for p in parts if p.get("text"))
            print(json.dumps({{
                "ok": True,
                "model": mdl,
                "file_bytes": size,
                "text": text,
                "errors_before_success": errors,
                "usage": resp.get("usageMetadata"),
            }}))
            ok_sent = True
            break
        except urllib.error.HTTPError as e:
            err_msg = f"HTTP {{e.code}} on {{mdl}}: {{e.read().decode('utf-8', errors='replace')[:400]}}"
            print(f"[vps] {{err_msg}}", file=sys.stderr, flush=True)
            errors.append(err_msg)
        except Exception as e:
            err_msg = f"ERR on {{mdl}}: {{e}}"
            print(f"[vps] {{err_msg}}", file=sys.stderr, flush=True)
            errors.append(err_msg)

    if not ok_sent:
        print(json.dumps({{"ok": False, "errors": errors}}))

except Exception as e:
    print(json.dumps({{"ok": False, "error": str(e)}}))
finally:
    if uploaded_name:
        try:
            del_req = urllib.request.Request(
                f"https://generativelanguage.googleapis.com/v1beta/{{uploaded_name}}?key={{key}}",
                method="DELETE",
            )
            urllib.request.urlopen(del_req, timeout=20).read()
        except Exception:
            pass
    try:
        video_file.unlink()
    except OSError:
        pass
"""
    res = run_vps_python(py, timeout_s=360)
    out = res.stdout.strip()
    if not out:
        return {"ok": False, "rc": res.returncode, "stderr": res.stderr.strip()}
    try:
        return json.loads(out.splitlines()[-1])
    except Exception:
        return {"ok": False, "rc": res.returncode, "stdout": out[-1000:], "stderr": res.stderr.strip()}


def parse_score(text: str) -> float | None:
    m = re.search(r"\*\*Score:\*\*\s*(\d+(?:\.\d+)?)\s*/\s*10", text, re.I)
    if not m:
        m = re.search(r"Score:\s*(\d+(?:\.\d+)?)\s*/\s*10", text, re.I)
    return float(m.group(1)) if m else None


def main() -> None:
    ap = argparse.ArgumentParser(description="Upload MP4 to Gemini for native audio+video director review")
    ap.add_argument("--video", type=Path, required=True, help="Local MP4 file to upload and review")
    ap.add_argument("--brief", default="", help="Optional brief/context about the ad")
    ap.add_argument("--prompt-file", type=Path, help="Optional custom prompt file")
    ap.add_argument("--model", default=DEFAULT_MODEL, help=f"Gemini model (default: {DEFAULT_MODEL})")
    ap.add_argument("--out", type=Path, help="Optional output markdown file to save Gemini's critique")
    args = ap.parse_args()

    prompt = args.prompt_file.read_text(encoding="utf-8") if args.prompt_file else DEFAULT_REVIEW_PROMPT
    t0 = time.time()
    result = review_video_api(args.video, prompt=prompt, brief=args.brief, model=args.model)
    elapsed = round(time.time() - t0, 1)

    if result.get("ok") and result.get("text"):
        text = result["text"]
        score = parse_score(text)
        print(f"[gemini_review] OK in {elapsed}s | model={result.get('model')} | score={score}/10")
        print(text)
        if args.out:
            args.out.parent.mkdir(parents=True, exist_ok=True)
            header = (
                f"# Gemini Video Review: `{args.video.name}`\n\n"
                f"- Model: `{result.get('model')}`\n"
                f"- Score: `{score}/10`\n"
                f"- Elapsed: `{elapsed}s`\n\n---\n\n"
            )
            args.out.write_text(header + text + "\n", encoding="utf-8")
            print(f"[gemini_review] Saved review -> {args.out}")
        sys.exit(0)
    else:
        print(f"[gemini_review] FAILED in {elapsed}s:", json.dumps(result, indent=2), file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
