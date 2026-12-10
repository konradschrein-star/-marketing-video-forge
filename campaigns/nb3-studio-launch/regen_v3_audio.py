"""Generate FRESH modern sleek cinematic electronic underscore (NO clunky sad piano!) +
clean, natural, zero-pitch-shift voiceover lines frame-locked to the EXACT world cuts in NB 3 Video 3!
"""
from __future__ import annotations

import base64
import json
import subprocess
import time
from pathlib import Path

BASE = Path(r"C:\Projekte\marketing-video-forge\campaigns\nb3-studio-launch")
AUDIO_DIR = BASE / "audio"

REMOTE_SPEECH_PY = r"""
import glob, json, sys, urllib.request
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
def get_gw():
    for port in (5952, 5954):
        try:
            with urllib.request.urlopen(f"http://127.0.0.1:{port}/ready", timeout=2) as r:
                if r.status == 200: return f"http://127.0.0.1:{port}"
        except Exception: pass
    return "http://127.0.0.1:5952"

req_in = json.loads(sys.stdin.buffer.read().decode("utf-8"))
tok, gw = get_tok(), get_gw()
hdrs = {"Authorization": f"Bearer {tok}", "Content-Type": "application/json", "User-Agent": "TubeAPI-NB3-V3/2.0"}
pid = None
if req_in.get("profile_spec"):
    pr = urllib.request.Request(f"{gw}/v1/tts/profiles", data=json.dumps(req_in["profile_spec"]).encode(), headers=hdrs, method="POST")
    with urllib.request.urlopen(pr, timeout=30) as r:
        po = json.loads(r.read().decode())
        pid = po.get("id") or (po.get("data") or {}).get("id")
sb = dict(req_in["speech_body"])
if pid: sb["voice_profile_id"] = pid
sr = urllib.request.Request(f"{gw}/v1/audio/speech", data=json.dumps(sb).encode(), headers=hdrs, method="POST")
try:
    with urllib.request.urlopen(sr, timeout=120) as r:
        sys.stdout.buffer.write(r.read())
finally:
    if pid:
        try:
            urllib.request.urlopen(urllib.request.Request(f"{gw}/v1/tts/profiles/{pid}", headers=hdrs, method="DELETE"), timeout=10).read()
        except Exception: pass
"""

REMOTE_MUSIC_PY = r"""
import glob, json, sys, time, urllib.request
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
def get_gw():
    for port in (5952, 5954):
        try:
            with urllib.request.urlopen(f"http://127.0.0.1:{port}/ready", timeout=2) as r:
                if r.status == 200: return f"http://127.0.0.1:{port}"
        except Exception: pass
    return "http://127.0.0.1:5952"

body = sys.stdin.buffer.read()
tok, gw = get_tok(), get_gw()
hdrs = {"Authorization": f"Bearer {tok}", "Content-Type": "application/json", "User-Agent": "TubeAPI-NB3-Music/2.0"}
req = urllib.request.Request(f"{gw}/v1/music/generate", data=body, headers=hdrs, method="POST")
with urllib.request.urlopen(req, timeout=60) as r:
    job = json.loads(r.read().decode())
jid = job.get("id") or (job.get("data") or {}).get("id")
for _ in range(90):
    time.sleep(3)
    with urllib.request.urlopen(urllib.request.Request(f"{gw}/v1/music/jobs/{jid}", headers=hdrs), timeout=20) as r:
        st = json.loads(r.read().decode())
    d = st.get("data") or st
    s = str(d.get("state") or d.get("status") or "").lower()
    if s in ("completed", "succeeded"):
        url = d.get("audio_url") or d.get("url") or ((d.get("output") or {}).get("audio_url")) or f"/v1/music/jobs/{jid}/audio"
        if url and url.startswith("/"):
            url = gw + url
        with urllib.request.urlopen(urllib.request.Request(url, headers=hdrs), timeout=120) as ar:
            sys.stdout.buffer.write(ar.read())
        raise SystemExit(0)
    if s in ("failed", "error"):
        raise RuntimeError(f"Music failed: {d}")
raise RuntimeError("Music timeout")
"""


def run_remote(py_code: str, payload: bytes, out_path: Path, timeout_s: int = 240) -> None:
    b64 = base64.b64encode(py_code.encode("utf-8")).decode("ascii")
    last_err = ""
    for attempt in range(1, 5):
        res = subprocess.run(
            ["ssh", "-o", "BatchMode=yes", "-o", "ConnectTimeout=10", "65.108.6.149", f"python3 -c \"import base64; exec(base64.b64decode('{b64}').decode('utf-8'))\""],
            input=payload, capture_output=True, timeout=timeout_s,
        )
        if res.returncode == 0 and len(res.stdout) > 8000:
            out_path.write_bytes(res.stdout)
            return
        last_err = res.stderr.decode("utf-8", "replace")[:300]
        print(f"  RETRY {out_path.name} ({attempt}/4): {last_err}", flush=True)
        time.sleep(5)
    raise RuntimeError(f"Failed {out_path.name}: {last_err}")


def main() -> None:
    AUDIO_DIR.mkdir(parents=True, exist_ok=True)
    # 1. Fresh, natural, modern tech-director voice lines (ZERO odd pitch-down, ZERO spooky tone!)
    lines = [
        ("v3_clean_01_normandy", "One NB 3 prompt. Exploded into four real 3D depth layers."),
        ("v3_clean_02_rome", "Ancient Rome, in native twenty-one by nine."),
        ("v3_clean_03_noir", "Rain-soaked nineteen seventies noir, edited with up to fourteen references."),
        ("v3_clean_04_closer", "Three tenths of a cent an image. NB 3 Studio, live now at TubeAPI dot I O."),
    ]
    for lid, text in lines:
        out_wav = AUDIO_DIR / f"{lid}.wav"
        if out_wav.exists() and out_wav.stat().st_size > 10_000:
            print(f"  SKIP {out_wav.name} ({out_wav.stat().st_size:,} B)", flush=True)
            continue
        print(f"[VO] Generating natural line {lid}...", flush=True)
        payload = json.dumps({
            "speech_body": {"model": "speech", "input": text, "voice": "vx_st_kero", "style": "serious", "response_format": "wav"},
        }).encode("utf-8")
        run_remote(REMOTE_SPEECH_PY, payload, out_wav, timeout_s=120)
        print(f"  OK {out_wav.name} ({out_wav.stat().st_size:,} B)", flush=True)

    # 2. Brand-new sleek modern Apple-keynote ambient electronic score (ZERO clunky sad solo piano!)
    music_wav = AUDIO_DIR / "m3_sleek_modern_pulse.wav"
    music_mp3 = AUDIO_DIR / "m3_sleek_modern_pulse.mp3"
    if not (music_wav.exists() and music_wav.stat().st_size > 100_000):
        print("[MUSIC] Generating brand-new sleek modern cinematic electronic underscore...", flush=True)
        m_body = json.dumps({
            "prompt": (
                "Sleek, expensive Apple keynote and Linear product launch cinematic electronic underscore, "
                "warm deep analog sub-bass pulse, restrained atmospheric wide synth pads, subtle crisp minimalist "
                "electronic percussion at 104 BPM, clean open midrange space designed for voiceover, zero solo piano, "
                "zero repetitive arpeggios, zero vocals, modern refined minimalism."
            ),
            "duration_seconds": 30,
            "instrumental": True,
            "genre": "Ambient Electronic",
            "mood": "Sleek, modern, architectural, inspiring",
            "bpm": 104,
            "preset_id": "tech-product-launch",
        }).encode("utf-8")
        run_remote(REMOTE_MUSIC_PY, m_body, music_wav, timeout_s=260)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(music_wav), "-c:a", "libmp3lame", "-b:a", "192k", str(music_mp3)], check=True)
    vault_dst = Path(r"C:\Projekte\marketing-video-forge\assets\music\sleek_modern_apple_pulse_104bpm.wav")
    vault_dst.write_bytes(music_wav.read_bytes())
    print(f"  OK {music_wav.name} ({music_wav.stat().st_size:,} B) + archived in vault!", flush=True)


if __name__ == "__main__":
    main()
