#!/usr/bin/env python3
"""Upload any local MP4 video to Gemini Web App / Gemini Nicer Maker / Gemini API
for ruthless, blind, native audio+video commercial director review.

Supported backends (via VPS1, zero secrets stored or printed locally):
  - webapp      : Live Gemini Web App pool on VPS1 (`127.0.0.1:8090/v1/analyze`,
                  `gemini_webapi` 5-session warm pool over eduVPN; ~10-20s per MP4).
  - nicer-maker : VeoForge Sovereign Gemini Nicer Maker on VPS1
                  (`127.0.0.1:5951/internal/v1/gemini/analyze-video`, `gemini.google.com/app`
                  Ultra fleet supporting `3.1 Pro` / `3.8 Flash`).
  - nicer-5966  : Standalone `gemini-nicer-maker.service` (`127.0.0.1:5966/api/upload` +
                  `/api/chat`, `4 Carbon` / `4 Hydrogen` via profile-controller).
  - api         : Official Gemini Files API (`gemini-3.1-pro-preview` / `gemini-3-flash-preview`).
  - auto        : Tries `webapp` -> `nicer-maker` -> `api` automatically (default).
  - dual        : Runs BOTH `webapp` (real Gemini Web App) AND `api` (`gemini-3.1-pro-preview`)
                  and merges both critiques so blind spots never slip through.

Usage:
  python tools/gemini_review.py --video path/to/ad.mp4 --out review.md
  python tools/gemini_review.py --video path/to/ad.mp4 --backend webapp --out review.md
  python tools/gemini_review.py --video path/to/ad.mp4 --backend dual --out review.md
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
DEFAULT_API_MODEL = "gemini-3.1-pro-preview"
DEFAULT_NICER_MODEL = "3.1 Pro"

DEFAULT_REVIEW_PROMPT = """You are a ruthless, world-class commercial film director, sound designer, and viral X/TikTok growth creative director reviewing a marketing video ad for TubeAPI.io (ultra-low-cost AI video, image & voice API + Studio; dark obsidian `#08090A` & Slate Blue `#7A94B0` aesthetic, Linear/ElevenLabs luxury minimalism).

Watch the ENTIRE video carefully WITH AUDIO from 0:00 to the very last frame.
CRITICAL ANTI-HALLUCINATION RULE: Do NOT guess or assume anything you did not directly SEE or HEAR in the video. Do NOT be polite or inflate the score. Grade it as if your own $50,000 ad spend is on the line.

Return your critique in this exact structured format:

## Shot-by-Shot Grounding (Prove You Watched Every Frame)
List each shot with exact `MM:SS - MM:SS` timestamps: what is visually on screen, exact spoken words you hear, and exact on-screen text/captions you can read.

## Overall Verdict
- **Score:** X.X / 10 (9.0+ = genuinely elite, zero distracting flaws, ready to scale spend; 8.0-8.9 = strong but has fixable polish flaws; <8.0 = iterate/rework)
- **Ship Status:** SHIP | ITERATE | REJECT
- **One-Line Gut Reaction:** (Honest first impression in one sharp sentence)

## Audio & Sound Design Audit (CRITICAL)
- Does ANY clip have leaked/hallucinated background music colliding with the main soundtrack? Give exact timestamps if yes.
- Is every spoken line crisp, intelligible, and evenly balanced in volume against the music bed? Any muffled/quiet/clipped/robotic/metallic spots?
- Do SFX and music swells/drops hit the exact visual & emotional beat?

## Pacing, Cuts & Acting Audit (CRITICAL)
- Are ANY scenes cut too early (cutting off a word, punchline, facial reaction, or exit action)? List exact timestamps.
- Are ANY shots dragging too long or awkward? List exact timestamps.
- How strong is the 0-3 second scroll-stop hook?

## Visuals, Subtitles, Typography & Brand Craft (CRITICAL)
- **Subtitle Readability & Sync:** Check EVERY caption! Does white text ever collide with a bright background (white tablecloth, white invoice paper, light suit, bright flash)? Are there ANY overlapping/ghost subtitles, typos, awkward grammar (e.g. "10x less money" instead of "1/10th the cost"), or subtitles appearing over a solid color flash?
- **Titles, Overlays & End Card:** Check contrast of opening titles, UI cards, and end-card CTA text. Any aliasing/jagged text, TikTok/Reels bottom safe-zone collisions, legacy "Avatarity" branding, cyan/neon leftovers, AI hand/face artifacts, Chinese/garbled text, or accidental brand logos?
- **Value Proposition:** Is the core hook (10x cheaper / 10x more videos on TubeAPI.io) crystal clear?

## Exact Timestamped Fix List (Prioritized P0 -> P2)
List concrete, actionable edits with exact `MM:SS` timestamps that would push this edit to a true 9.5/10.
"""


def run_vps_python(py_code: str, timeout_s: int = 360) -> subprocess.CompletedProcess[str]:
    b64 = base64.b64encode(py_code.encode("utf-8")).decode("ascii")
    remote_cmd = f"echo {b64} | base64 -d | python3 -"
    return subprocess.run(
        [
            "ssh", "-n", "-o", "BatchMode=yes", "-o", "ConnectTimeout=15",
            "-o", "ServerAliveInterval=10", "-o", "ServerAliveCountMax=6",
            VPS_HOST, remote_cmd,
        ],
        stdin=subprocess.DEVNULL,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=timeout_s,
    )


def stage_video_on_vps(video_path: Path, remote_dir: str) -> str:
    if not video_path.exists():
        raise FileNotFoundError(f"Video not found: {video_path}")
    safe_name = f"{int(time.time())}_{re.sub(r'[^A-Za-z0-9._-]+', '_', video_path.name)}"
    remote_path = f"{remote_dir}/{safe_name}"
    subprocess.run(
        ["ssh", "-n", "-o", "BatchMode=yes", "-o", "ConnectTimeout=15", VPS_HOST, f"mkdir -p {remote_dir} && chmod 755 {remote_dir}"],
        stdin=subprocess.DEVNULL,
        check=True,
        capture_output=True,
        timeout=60,
    )
    subprocess.run(
        ["scp", "-q", "-o", "BatchMode=yes", "-o", "ConnectTimeout=25", str(video_path), f"{VPS_HOST}:{remote_path}"],
        stdin=subprocess.DEVNULL,
        check=True,
        timeout=150,
    )
    return remote_path


def _is_safety_refusal(text: str) -> bool:
    t = (text or "").strip().lower()
    if len(t) > 500:
        return False
    return any(
        p in t
        for p in (
            "safety filters",
            "safety checks",
            "my safety settings",
            "i can't answer this one",
            "something else you had in mind",
            "i'm hitting a wall on this one",
            "try a new topic",
            "i cannot assist with",
            "i can't help with that",
            "encountering an error",
            "try something else for you",
            "something went wrong",
            "could not be opened or loaded",
            "cannot view the frames",
            "please re-upload the video",
        )
    )


def _parse_vps_json(res: subprocess.CompletedProcess[str]) -> dict[str, Any]:
    out = res.stdout.strip()
    if not out:
        return {"ok": False, "rc": res.returncode, "stderr": res.stderr.strip()[:600]}
    try:
        obj = json.loads(out.splitlines()[-1])
        if obj.get("ok") and _is_safety_refusal(obj.get("text", "")):
            obj["ok"] = False
            obj["refused"] = True
            obj["error"] = f"safety_refusal: {obj.get('text', '')[:160]}"
        return obj
    except Exception:
        return {"ok": False, "rc": res.returncode, "stdout": out[-1000:], "stderr": res.stderr.strip()[:600]}


def review_video_webapp(video_path: Path, prompt: str, brief: str = "") -> dict[str, Any]:
    """Review via VPS1 live Gemini Web App pool (`127.0.0.1:8090/v1/analyze`)."""
    remote_path = stage_video_on_vps(video_path, "/tmp/mvf_review")
    full_prompt = f"{prompt}\n\n(Optional product note: {brief})" if brief else prompt
    prompt_b64 = base64.b64encode(full_prompt.encode("utf-8")).decode("ascii")

    py = f"""
import base64, json, os, re, sys, time, urllib.request, urllib.error
from pathlib import Path

video_file = Path("{remote_path}")
try:
    env_txt = Path("/opt/gemini-pool-api/.env").read_text(errors="replace")
    m = re.search(r"^GEMINI_API_KEY\\s*=\\s*(.+)$", env_txt, re.M)
    if not m:
        print(json.dumps({{"ok": False, "backend": "webapp", "error": "GEMINI_API_KEY missing in /opt/gemini-pool-api/.env"}}))
        raise SystemExit(0)
    key = m.group(1).strip().strip("'\\"")
    prompt_text = base64.b64decode("{prompt_b64}").decode("utf-8")
    data = video_file.read_bytes()
    boundary = "----MVFGeminiWebAppBoundary8090"
    parts = (
        f"--{{boundary}}\\r\\nContent-Disposition: form-data; name=\\"prompt\\"\\r\\n\\r\\n{{prompt_text}}\\r\\n"
        f"--{{boundary}}\\r\\nContent-Disposition: form-data; name=\\"file\\"; filename=\\"{{video_file.name}}\\"\\r\\n"
        f"Content-Type: video/mp4\\r\\n\\r\\n"
    ).encode("utf-8") + data + f"\\r\\n--{{boundary}}--\\r\\n".encode("utf-8")

    req = urllib.request.Request(
        "http://127.0.0.1:8090/v1/analyze",
        data=parts,
        method="POST",
        headers={{
            "x-api-key": key,
            "Content-Type": f"multipart/form-data; boundary={{boundary}}",
            "Content-Length": str(len(parts)),
        }},
    )
    t0 = time.time()
    print(f"[webapp] uploading {{len(data):,}}B to :8090/v1/analyze...", file=sys.stderr, flush=True)
    import threading
    _stop = threading.Event()
    def _hb():
        while not _stop.wait(5.0):
            print(".", file=sys.stderr, end="", flush=True)
    threading.Thread(target=_hb, daemon=True).start()
    try:
        with urllib.request.urlopen(req, timeout=180) as r:
            resp = json.loads(r.read().decode("utf-8"))
    finally:
        _stop.set()
    txt = resp.get("text") or ""
    print(json.dumps({{
        "ok": bool(txt.strip()),
        "backend": "webapp",
        "model": f"gemini-webapp ({{resp.get('account', 'pool')}})",
        "account": resp.get("account"),
        "file_bytes": len(data),
        "secs": round(time.time() - t0, 1),
        "text": txt,
    }}))
except urllib.error.HTTPError as e:
    print(json.dumps({{"ok": False, "backend": "webapp", "http": e.code, "error": e.read().decode(errors="replace")[:500]}}))
except Exception as e:
    print(json.dumps({{"ok": False, "backend": "webapp", "error": str(e)}}))
finally:
    try:
        video_file.unlink()
    except OSError:
        pass
"""
    return _parse_vps_json(run_vps_python(py, timeout_s=260))


def review_video_nicer_maker(
    video_path: Path,
    prompt: str,
    brief: str = "",
    model: str = DEFAULT_NICER_MODEL,
) -> dict[str, Any]:
    """Review via VeoForge Sovereign Gemini Nicer Maker (`127.0.0.1:5951/internal/v1/gemini/analyze-video`)."""
    remote_path = stage_video_on_vps(video_path, "/var/lib/veoforge-node/mvf_review")
    full_prompt = f"{prompt}\n\n(Optional product note: {brief})" if brief else prompt
    prompt_b64 = base64.b64encode(full_prompt.encode("utf-8")).decode("ascii")

    py = f"""
import base64, json, os, re, sys, time, urllib.request, urllib.error
from pathlib import Path

video_file = Path("{remote_path}")
try:
    os.chmod(video_file, 0o644)
    env_txt = Path("/etc/veoforge-node.env").read_text(errors="replace")
    m = re.search(r"^(?:SOVEREIGN_INTERNAL_SECRET|VEOFLOW_API_TOKEN)=(.+)$", env_txt, re.M)
    if not m:
        print(json.dumps({{"ok": False, "backend": "nicer-maker", "error": "VEOFLOW_API_TOKEN missing"}}))
        raise SystemExit(0)
    tok = m.group(1).strip().strip("'\\"")
    prompt_text = base64.b64decode("{prompt_b64}").decode("utf-8")
    body = json.dumps({{
        "videoPath": str(video_file),
        "prompt": prompt_text,
        "model": "{model}",
        "newChat": True,
        "preferTier": "ultra",
        "maxAttempts": 2,
    }}).encode("utf-8")
    req = urllib.request.Request(
        "http://127.0.0.1:5951/internal/v1/gemini/analyze-video",
        data=body,
        method="POST",
        headers={{"Authorization": f"Bearer {{tok}}", "Content-Type": "application/json"}},
    )
    t0 = time.time()
    print(f"[nicer-maker] calling :5951/internal/v1/gemini/analyze-video (model={model})...", file=sys.stderr, flush=True)
    with urllib.request.urlopen(req, timeout=220) as r:
        resp = json.loads(r.read().decode("utf-8"))
    txt = resp.get("text") or resp.get("analysis") or ""
    print(json.dumps({{
        "ok": bool(txt.strip()),
        "backend": "nicer-maker",
        "model": f"gemini-nicer-maker ({{resp.get('model') or '{model}'}})",
        "profile": resp.get("profile"),
        "secs": round(time.time() - t0, 1),
        "text": txt,
    }}))
except urllib.error.HTTPError as e:
    print(json.dumps({{"ok": False, "backend": "nicer-maker", "http": e.code, "error": e.read().decode(errors="replace")[:500]}}))
except Exception as e:
    print(json.dumps({{"ok": False, "backend": "nicer-maker", "error": str(e)}}))
finally:
    try:
        video_file.unlink()
    except OSError:
        pass
"""
    return _parse_vps_json(run_vps_python(py, timeout_s=260))


def review_video_nicer_5966(
    video_path: Path,
    prompt: str,
    brief: str = "",
    model: str = "4 Carbon",
    account: str | None = None,
) -> dict[str, Any]:
    """Review via standalone `gemini-nicer-maker.service` (`127.0.0.1:5966/api/upload` + `/api/chat`)."""
    remote_path = stage_video_on_vps(video_path, "/tmp/mvf_review")
    full_prompt = f"{prompt}\n\n(Optional product note: {brief})" if brief else prompt
    prompt_b64 = base64.b64encode(full_prompt.encode("utf-8")).decode("ascii")
    acct_json = json.dumps(account)

    py = f"""
import base64, json, os, re, sys, time, urllib.request, urllib.error
from pathlib import Path

video_file = Path("{remote_path}")
try:
    env_txt = Path("/etc/gemini-nicer-maker.env").read_text(errors="replace")
    m = re.search(r"^VEOFLOW_API_TOKEN\\s*=\\s*(.+)$", env_txt, re.M)
    if not m:
        print(json.dumps({{"ok": False, "backend": "nicer-5966", "error": "VEOFLOW_API_TOKEN missing"}}))
        raise SystemExit(0)
    tok = m.group(1).strip().strip("'\\"")
    hdrs = {{"Authorization": f"Bearer {{tok}}", "x-api-key": tok}}
    data = video_file.read_bytes()
    boundary = "----MVFGNM5966Boundary"
    body = (
        f"--{{boundary}}\\r\\nContent-Disposition: form-data; name=\\"file\\"; filename=\\"{{video_file.name}}\\"\\r\\n"
        f"Content-Type: video/mp4\\r\\n\\r\\n"
    ).encode("utf-8") + data + f"\\r\\n--{{boundary}}--\\r\\n".encode("utf-8")
    up_req = urllib.request.Request(
        "http://127.0.0.1:5966/api/upload",
        data=body,
        method="POST",
        headers={{**hdrs, "Content-Type": f"multipart/form-data; boundary={{boundary}}", "Content-Length": str(len(body))}},
    )
    with urllib.request.urlopen(up_req, timeout=60) as r:
        up = json.loads(r.read().decode("utf-8"))
    fpath = up.get("filePath") or (up.get("file") or {{}}).get("filePath")
    if not fpath:
        raise RuntimeError(f"Upload missing filePath: {{up}}")

    prompt_text = base64.b64decode("{prompt_b64}").decode("utf-8")
    payload = {{
        "prompt": prompt_text,
        "model": "{model}",
        "thinking": True,
        "attachments": [fpath],
        "newChat": True,
        "asyncMode": True,
        "cleanupInputs": True,
    }}
    acct = {acct_json}
    if acct:
        payload["account"] = acct
    creq = urllib.request.Request(
        "http://127.0.0.1:5966/api/chat",
        data=json.dumps(payload).encode("utf-8"),
        method="POST",
        headers={{**hdrs, "Content-Type": "application/json"}},
    )
    with urllib.request.urlopen(creq, timeout=30) as r:
        cresp = json.loads(r.read().decode("utf-8"))
    jid = cresp.get("jobId") or cresp.get("id")
    t0 = time.time()
    job = {{}}
    while time.time() - t0 < 220:
        time.sleep(4)
        with urllib.request.urlopen(urllib.request.Request(f"http://127.0.0.1:5966/api/jobs/{{jid}}", headers=hdrs), timeout=15) as r:
            job = json.loads(r.read().decode("utf-8")).get("job", {{}})
        if job.get("status") in ("completed", "failed", "error", "cancelled"):
            break
    if job.get("status") == "completed":
        txt = (job.get("result") or {{}}).get("text", "") if isinstance(job.get("result"), dict) else ""
        print(json.dumps({{
            "ok": bool(txt.strip()),
            "backend": "nicer-5966",
            "model": f"gemini-nicer-5966 ({model})",
            "account": job.get("accountId"),
            "secs": round(time.time() - t0, 1),
            "text": txt,
        }}))
    else:
        print(json.dumps({{"ok": False, "backend": "nicer-5966", "status": job.get("status"), "error": job.get("error")}}))
except Exception as e:
    print(json.dumps({{"ok": False, "backend": "nicer-5966", "error": str(e)}}))
finally:
    try:
        video_file.unlink()
    except OSError:
        pass
"""
    return _parse_vps_json(run_vps_python(py, timeout_s=280))


def review_video_api(
    video_path: Path,
    prompt: str,
    brief: str = "",
    model: str = DEFAULT_API_MODEL,
) -> dict[str, Any]:
    """Review via official Gemini Files API (gemini-3.1-pro-preview / gemini-3-flash-preview)."""
    remote_path = stage_video_on_vps(video_path, "/tmp/mvf_review")
    full_prompt = f"{prompt}\n\n(Optional product note: {brief})" if brief else prompt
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
    print(json.dumps({{"ok": False, "backend": "api", "error": "No Gemini API key found on VPS1"}}))
    raise SystemExit(0)

video_file = Path("{remote_path}")
data = video_file.read_bytes()
size = len(data)
prompt_text = base64.b64decode("{prompt_b64}").decode("utf-8")
uploaded_name = None

try:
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

    up_req = urllib.request.Request(
        upload_url,
        data=data,
        method="POST",
        headers={{"Content-Length": str(size), "X-Goog-Upload-Offset": "0", "X-Goog-Upload-Command": "upload, finalize"}},
    )
    with urllib.request.urlopen(up_req, timeout=180) as r:
        up_json = json.loads(r.read().decode("utf-8"))
    finfo = up_json.get("file", up_json)
    uploaded_name = finfo["name"]
    file_uri = finfo["uri"]

    t0 = time.time()
    while time.time() - t0 < 180:
        with urllib.request.urlopen(f"https://generativelanguage.googleapis.com/v1beta/{{uploaded_name}}?key={{key}}", timeout=30) as r:
            st = json.loads(r.read().decode("utf-8"))
        state = st.get("state")
        if state == "ACTIVE":
            break
        if state == "FAILED":
            raise RuntimeError(f"Gemini file processing FAILED: {{st}}")
        time.sleep(2.0)
    else:
        raise RuntimeError("Timed out waiting for Gemini uploaded video to become ACTIVE")

    models_to_try = ["{model}"]
    for fb in ["gemini-3.1-pro-preview", "gemini-3-flash-preview", "gemini-2.5-flash"]:
        if fb not in models_to_try:
            models_to_try.append(fb)

    errors = []
    ok_sent = False
    for mdl in models_to_try:
        gcfg = {{"temperature": 0.25, "maxOutputTokens": 4096}}
        if "gemini-3" in mdl:
            gcfg["thinkingConfig"] = {{"thinkingLevel": "medium"}}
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
            import threading
            _stop = threading.Event()
            def _hb():
                while not _stop.wait(5.0):
                    print(".", file=sys.stderr, end="", flush=True)
            threading.Thread(target=_hb, daemon=True).start()
            t_gen = time.time()
            try:
                with urllib.request.urlopen(gen_req, timeout=180) as r:
                    resp = json.loads(r.read().decode("utf-8"))
            finally:
                _stop.set()
            cands = resp.get("candidates") or []
            parts = (cands[0].get("content") or {{}}).get("parts") or [] if cands else []
            text = "\\n".join(p.get("text", "") for p in parts if p.get("text") and not p.get("thought"))
            if not text:
                text = "\\n".join(p.get("text", "") for p in parts if p.get("text"))
            print(json.dumps({{
                "ok": True,
                "backend": "api",
                "model": mdl,
                "file_bytes": size,
                "secs": round(time.time() - t_gen, 1),
                "text": text,
                "errors_before_success": errors,
            }}))
            ok_sent = True
            break
        except urllib.error.HTTPError as e:
            errors.append(f"HTTP {{e.code}} on {{mdl}}: {{e.read().decode('utf-8', errors='replace')[:300]}}")
        except Exception as e:
            errors.append(f"ERR on {{mdl}}: {{e}}")

    if not ok_sent:
        print(json.dumps({{"ok": False, "backend": "api", "errors": errors}}))
except Exception as e:
    print(json.dumps({{"ok": False, "backend": "api", "error": str(e)}}))
finally:
    if uploaded_name:
        try:
            urllib.request.urlopen(
                urllib.request.Request(f"https://generativelanguage.googleapis.com/v1beta/{{uploaded_name}}?key={{key}}", method="DELETE"),
                timeout=20,
            ).read()
        except Exception:
            pass
    try:
        video_file.unlink()
    except OSError:
        pass
"""
    return _parse_vps_json(run_vps_python(py, timeout_s=360))


def review_video(
    video_path: Path,
    prompt: str,
    brief: str = "",
    backend: str = "auto",
    model: str | None = None,
    account: str | None = None,
) -> dict[str, Any]:
    if backend == "webapp":
        return review_video_webapp(video_path, prompt, brief)
    if backend == "nicer-maker":
        return review_video_nicer_maker(video_path, prompt, brief, model=model or DEFAULT_NICER_MODEL)
    if backend == "nicer-5966":
        return review_video_nicer_5966(video_path, prompt, brief, model=model or "4 Carbon", account=account)
    if backend == "api":
        return review_video_api(video_path, prompt, brief, model=model or DEFAULT_API_MODEL)
    if backend == "dual":
        r_web = review_video_webapp(video_path, prompt, brief)
        r_api = review_video_api(video_path, prompt, brief, model=model or DEFAULT_API_MODEL)
        sections = []
        if r_web.get("ok") and r_web.get("text"):
            sections.append(f"# Reviewer 1 — Gemini Web App (`{r_web.get('model')}`)\n\n{r_web['text']}")
        else:
            sections.append(f"# Reviewer 1 — Gemini Web App FAILED\n\n`{r_web}`")
        if r_api.get("ok") and r_api.get("text"):
            sections.append(f"# Reviewer 2 — Gemini API (`{r_api.get('model')}`)\n\n{r_api['text']}")
        else:
            sections.append(f"# Reviewer 2 — Gemini API FAILED\n\n`{r_api}`")
        ok = bool((r_web.get("ok") and r_web.get("text")) or (r_api.get("ok") and r_api.get("text")))
        return {
            "ok": ok,
            "backend": "dual",
            "model": f"{r_web.get('model', 'webapp-err')} + {r_api.get('model', 'api-err')}",
            "text": "\n\n---\n\n".join(sections),
            "webapp": {k: v for k, v in r_web.items() if k != "text"},
            "api": {k: v for k, v in r_api.items() if k != "text"},
        }

    # auto: prefer live real Gemini Web App (`webapp`) -> `api` (skip slow failing RPC if webapp refused)
    attempts: list[dict[str, Any]] = []
    chain = [
        ("webapp", lambda: review_video_webapp(video_path, prompt, brief)),
        ("api", lambda: review_video_api(video_path, prompt, brief, model=model or DEFAULT_API_MODEL)),
        ("nicer-maker", lambda: review_video_nicer_maker(video_path, prompt, brief, model=model or DEFAULT_NICER_MODEL)),
    ]
    for name, fn in chain:
        res = fn()
        if res.get("ok") and res.get("text"):
            res["fallback_chain"] = attempts
            return res
        attempts.append({"backend": name, "error": res.get("error") or res.get("errors") or res.get("stderr")})
    return {"ok": False, "backend": "auto", "attempts": attempts}


def parse_score(text: str) -> float | None:
    scores = [
        float(m.group(1))
        for m in re.finditer(r"(?:\*\*)?Score:?(?:\*\*)?:?\s*(?:\*\*)?(\d+(?:\.\d+)?)\s*/\s*10", text, re.I)
    ]
    if not scores:
        return None
    return round(sum(scores) / len(scores), 2)


def main() -> None:
    ap = argparse.ArgumentParser(description="Upload MP4 to Gemini Web App / Nicer Maker / API for director review")
    ap.add_argument("--video", type=Path, required=True, help="Local MP4 file to upload and review")
    ap.add_argument("--brief", default="", help="Optional minimal product note (avoid plot spoilers for blind audit)")
    ap.add_argument("--prompt-file", type=Path, help="Optional custom prompt file")
    ap.add_argument(
        "--backend",
        default="auto",
        choices=["auto", "webapp", "nicer-maker", "nicer-5966", "api", "dual"],
        help="Review backend (default: auto -> live Gemini Web App first)",
    )
    ap.add_argument("--model", default=None, help="Optional model override for nicer-maker/nicer-5966/api")
    ap.add_argument("--account", default=None, help="Optional account label for nicer-5966")
    ap.add_argument("--out", type=Path, help="Optional output markdown file to save Gemini's critique")
    args = ap.parse_args()

    prompt = args.prompt_file.read_text(encoding="utf-8") if args.prompt_file else DEFAULT_REVIEW_PROMPT
    t0 = time.time()
    result = review_video(
        args.video,
        prompt=prompt,
        brief=args.brief,
        backend=args.backend,
        model=args.model,
        account=args.account,
    )
    elapsed = round(time.time() - t0, 1)

    if result.get("ok") and result.get("text"):
        text = result["text"]
        score = parse_score(text)
        print(f"[gemini_review] OK in {elapsed}s | backend={result.get('backend')} | model={result.get('model')} | score={score}/10")
        print(text)
        if args.out:
            args.out.parent.mkdir(parents=True, exist_ok=True)
            header = (
                f"# Gemini Video Review: `{args.video.name}`\n\n"
                f"- Backend: `{result.get('backend')}`\n"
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
