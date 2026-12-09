"""Live helper to call TubeAPI's Voice (/v1/audio/speech, /v1/tts/profiles) & Music (/v1/music/generate) APIs on VPS1."""
from __future__ import annotations

import base64
import json
import subprocess
import sys
from pathlib import Path
from typing import Any

VPS_HOST = "65.108.6.149"

REMOTE_SPEECH_PY = r"""
import glob, json, sys, urllib.request, urllib.error

def get_tok():
    for pat in ["/etc/veoforge/*.env", "/opt/veoforge-gateway/.env"]:
        for p in sorted(glob.glob(pat)):
            if "b2b" in p: continue
            for ln in open(p, encoding="utf-8", errors="ignore"):
                for k in ("VEOFLOW_API_TOKEN=", "MASTER_BEARER_TOKEN="):
                    if k in ln and not ln.strip().startswith("#"):
                        v = ln.split(k, 1)[1].strip().strip('"').strip("'")
                        if v: return v
    return ""

req_in = json.loads(sys.stdin.buffer.read().decode("utf-8"))
tok = get_tok()
hdrs = {"Authorization": f"Bearer {tok}", "Content-Type": "application/json", "User-Agent": "TubeAPI-Forge/1.0"}

# Optional: create temporary voice profile if style_prompt / speaking_rate / pitch requested
profile_id = None
if req_in.get("profile_spec"):
    pr = urllib.request.Request(
        "http://127.0.0.1:5954/v1/tts/profiles",
        data=json.dumps(req_in["profile_spec"]).encode("utf-8"),
        headers=hdrs,
        method="POST",
    )
    try:
        with urllib.request.urlopen(pr, timeout=30) as r:
            pobj = json.loads(r.read().decode("utf-8"))
            profile_id = pobj.get("id") or (pobj.get("data") or {}).get("id")
    except urllib.error.HTTPError as e:
        sys.stderr.write(f"PROFILE_ERR {e.code}: {e.read().decode('utf-8','replace')}\n")
        sys.exit(2)

speech_body = dict(req_in["speech_body"])
if profile_id:
    speech_body["voice_profile_id"] = profile_id

sr = urllib.request.Request(
    "http://127.0.0.1:5954/v1/audio/speech",
    data=json.dumps(speech_body).encode("utf-8"),
    headers=hdrs,
    method="POST",
)
try:
    with urllib.request.urlopen(sr, timeout=120) as r:
        audio = r.read()
        meta = {"status": r.status, "content_type": r.headers.get("Content-Type"), "bytes": len(audio), "profile_id": profile_id}
        sys.stderr.write("META:" + json.dumps(meta) + "\n")
        sys.stdout.buffer.write(audio)
except urllib.error.HTTPError as e:
    sys.stderr.write(f"SPEECH_ERR {e.code}: {e.read().decode('utf-8','replace')}\n")
    sys.exit(3)
finally:
    if profile_id:
        try:
            dr = urllib.request.Request(f"http://127.0.0.1:5954/v1/tts/profiles/{profile_id}", headers=hdrs, method="DELETE")
            urllib.request.urlopen(dr, timeout=10).read()
        except Exception:
            pass
"""

REMOTE_MUSIC_PY = r"""
import glob, json, sys, time, urllib.request, urllib.error

def get_tok():
    for pat in ["/etc/veoforge/*.env", "/opt/veoforge-gateway/.env"]:
        for p in sorted(glob.glob(pat)):
            if "b2b" in p: continue
            for ln in open(p, encoding="utf-8", errors="ignore"):
                for k in ("VEOFLOW_API_TOKEN=", "MASTER_BEARER_TOKEN="):
                    if k in ln and not ln.strip().startswith("#"):
                        v = ln.split(k, 1)[1].strip().strip('"').strip("'")
                        if v: return v
    return ""

req_in = json.loads(sys.stdin.buffer.read().decode("utf-8"))
tok = get_tok()
hdrs = {"Authorization": f"Bearer {tok}", "Content-Type": "application/json", "User-Agent": "TubeAPI-Forge/1.0"}

r0 = urllib.request.Request(
    "http://127.0.0.1:5954/v1/music/generate",
    data=json.dumps(req_in).encode("utf-8"),
    headers=hdrs,
    method="POST",
)
try:
    with urllib.request.urlopen(r0, timeout=60) as r:
        job_raw = json.loads(r.read().decode("utf-8"))
    job = job_raw.get("data") if isinstance(job_raw.get("data"), dict) else job_raw
except urllib.error.HTTPError as e:
    sys.stderr.write(f"MUSIC_SUBMIT_ERR {e.code}: {e.read().decode('utf-8','replace')}\n")
    sys.exit(2)

jid = job.get("id") or (job.get("data") or {}).get("id")
sys.stderr.write(f"MUSIC_JOB:{jid} initial_state={job.get('state')}\n")
if not jid:
    sys.stderr.write("NO_JOB_ID:" + json.dumps(job) + "\n")
    sys.exit(3)

deadline = time.time() + 240
cur = job
while time.time() < deadline:
    st = cur.get("state")
    if st in ("succeeded", "failed"):
        break
    time.sleep(4)
    gr = urllib.request.Request(f"http://127.0.0.1:5954/v1/music/jobs/{jid}", headers=hdrs)
    with urllib.request.urlopen(gr, timeout=30) as r:
        cur_raw = json.loads(r.read().decode("utf-8"))
        cur = cur_raw.get("data") if isinstance(cur_raw.get("data"), dict) else cur_raw
    sys.stderr.write(f"POLL:{jid} state={cur.get('state')}\n")

if cur.get("state") != "succeeded":
    sys.stderr.write("MUSIC_FAILED:" + json.dumps(cur) + "\n")
    sys.exit(4)

au = cur.get("audio_url") or f"/v1/music/jobs/{jid}/audio"
if au.startswith("/"):
    au = "http://127.0.0.1:5954" + au
ar = urllib.request.Request(au, headers=hdrs)
with urllib.request.urlopen(ar, timeout=60) as r:
    audio = r.read()
    meta = {"id": jid, "bytes": len(audio), "content_type": r.headers.get("Content-Type"), "duration_seconds": cur.get("duration_seconds")}
    sys.stderr.write("META:" + json.dumps(meta) + "\n")
    sys.stdout.buffer.write(audio)
"""


def call_tubeapi_speech(
    text: str,
    voice: str,
    out_path: Path,
    style: str | None = None,
    response_format: str = "wav",
    profile_spec: dict[str, Any] | None = None,
) -> dict[str, Any]:
    speech_body: dict[str, Any] = {
        "model": "speech",
        "input": text,
        "voice": voice,
        "response_format": response_format,
    }
    if style:
        speech_body["style"] = style
    payload = json.dumps({"speech_body": speech_body, "profile_spec": profile_spec}).encode("utf-8")
    py_b64 = base64.b64encode(REMOTE_SPEECH_PY.encode("utf-8")).decode("ascii")
    res = subprocess.run(
        ["ssh", "-o", "BatchMode=yes", "-o", "ConnectTimeout=10", f"root@{VPS_HOST}",
         f"python3 -c \"import base64; exec(base64.b64decode('{py_b64}').decode('utf-8'))\""],
        input=payload,
        capture_output=True,
        timeout=150,
    )
    err_txt = res.stderr.decode("utf-8", "replace")
    if res.returncode != 0:
        raise RuntimeError(f"TubeAPI speech failed (rc={res.returncode}): {err_txt}")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_bytes(res.stdout)
    meta: dict[str, Any] = {"bytes": len(res.stdout)}
    for ln in err_txt.splitlines():
        if ln.startswith("META:"):
            meta.update(json.loads(ln[5:]))
    return meta


def call_tubeapi_music(
    prompt: str,
    out_path: Path,
    duration_seconds: int = 45,
    instrumental: bool = True,
    genre: str | None = None,
    mood: str | None = None,
    bpm: int | None = None,
    preset_id: str | None = None,
) -> dict[str, Any]:
    body: dict[str, Any] = {
        "prompt": prompt,
        "duration_seconds": duration_seconds,
        "instrumental": instrumental,
    }
    if genre:
        body["genre"] = genre
    if mood:
        body["mood"] = mood
    if bpm:
        body["bpm"] = bpm
    if preset_id:
        body["preset_id"] = preset_id
    payload = json.dumps(body).encode("utf-8")
    py_b64 = base64.b64encode(REMOTE_MUSIC_PY.encode("utf-8")).decode("ascii")
    res = subprocess.run(
        ["ssh", "-o", "BatchMode=yes", "-o", "ConnectTimeout=10", f"root@{VPS_HOST}",
         f"python3 -c \"import base64; exec(base64.b64decode('{py_b64}').decode('utf-8'))\""],
        input=payload,
        capture_output=True,
        timeout=260,
    )
    err_txt = res.stderr.decode("utf-8", "replace")
    if res.returncode != 0:
        raise RuntimeError(f"TubeAPI music failed (rc={res.returncode}): {err_txt}")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_bytes(res.stdout)
    meta: dict[str, Any] = {"bytes": len(res.stdout)}
    for ln in err_txt.splitlines():
        if ln.startswith("META:"):
            meta.update(json.loads(ln[5:]))
    return meta


if __name__ == "__main__":
    # Smoke test both endpoints live!
    base = Path(r"C:\Projekte\marketing-video-forge\campaigns\tubeapi-voice-free\smoke")
    print("Testing TubeAPI /v1/audio/speech (whisper + profile)...")
    m1 = call_tubeapi_speech(
        text="[whispering] Wait. Stop scrolling for a second. Listen to how close this sounds.",
        voice="vx_st_kero",
        style="whisper",
        out_path=base / "smoke_whisper.wav",
        profile_spec={
            "name": "tmp_whisper_test",
            "base_voice_id": "vx_st_kero",
            "style_prompt": "Intimate close-mic cinema studio whisper, crisp breathy texture, slow deliberate hook",
            "speaking_rate": 0.92,
        },
    )
    print("SPEECH OK:", m1)
