"""Generate fresh natural zero-pitch-shift voiceover lines (vx_st_kero, pitch=0.0) +
a brand-new sleek modern architectural dark-minimalist electronic score for TubeAPI Seedance Launch V2.
"""
from __future__ import annotations

import base64
import json
import subprocess
import time
from pathlib import Path

BASE = Path(r"C:\Projekte\marketing-video-forge\campaigns\tubeapi-seedance-launch")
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
hdrs = {"Authorization": f"Bearer {tok}", "Content-Type": "application/json", "User-Agent": "TubeAPI-Seedance-VO/1.0"}
sb = dict(req_in["speech_body"])
sr = urllib.request.Request(f"{gw}/v1/audio/speech", data=json.dumps(sb).encode(), headers=hdrs, method="POST")
with urllib.request.urlopen(sr, timeout=120) as r:
    sys.stdout.buffer.write(r.read())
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
hdrs = {"Authorization": f"Bearer {tok}", "Content-Type": "application/json", "User-Agent": "TubeAPI-Seedance-Music/1.0"}
req = urllib.request.Request(f"{gw}/v1/music/generate", data=body, headers=hdrs, method="POST")
with urllib.request.urlopen(req, timeout=60) as r:
    jr = json.loads(r.read().decode())
job = jr.get("data") if isinstance(jr.get("data"), dict) else jr
jid = job.get("id")
cur = job
deadline = time.time() + 200
while time.time() < deadline and str(cur.get("state") or cur.get("status") or "").lower() not in ("succeeded", "completed", "failed", "error"):
    time.sleep(3)
    with urllib.request.urlopen(urllib.request.Request(f"{gw}/v1/music/jobs/{jid}", headers=hdrs), timeout=20) as r:
        cr = json.loads(r.read().decode())
        cur = cr.get("data") if isinstance(cr.get("data"), dict) else cr

s = str(cur.get("state") or cur.get("status") or "").lower()
if s not in ("succeeded", "completed"):
    raise RuntimeError(f"Music failed: {cur}")
url = cur.get("audio_url") or cur.get("url") or f"/v1/music/jobs/{jid}/audio"
if url.startswith("/"):
    url = gw + url
with urllib.request.urlopen(urllib.request.Request(url, headers=hdrs), timeout=120) as ar:
    sys.stdout.buffer.write(ar.read())
"""


def run_remote(py_code: str, payload: bytes, out_path: Path, timeout_s: int = 220) -> None:
    b64 = base64.b64encode(py_code.encode("utf-8")).decode("ascii")
    last_err = ""
    for attempt in range(1, 5):
        res = subprocess.run(
            ["ssh", "-o", "BatchMode=yes", "-o", "ConnectTimeout=10", "65.108.6.149",
             f"python3 -c \"import base64; exec(base64.b64decode('{b64}').decode('utf-8'))\""],
            input=payload, capture_output=True, timeout=timeout_s,
        )
        if res.returncode == 0 and len(res.stdout) > 8000:
            out_path.write_bytes(res.stdout)
            return
        last_err = res.stderr.decode("utf-8", "replace")[:260]
        print(f"  RETRY {out_path.name} ({attempt}/4): {last_err}", flush=True)
        time.sleep(6)
    raise RuntimeError(f"Failed {out_path.name}: {last_err}")


def main() -> None:
    AUDIO_DIR.mkdir(parents=True, exist_ok=True)
    # Plain-English, human, non-nerdy lines — natural zero-pitch-shift vx_st_kero!
    lines = [
        ("vo_01_intro", "Seedance two point zero and two point five are now live on TubeAPI."),
        ("vo_02_price", "On fal and Higgsfield, 720p Seedance runs around thirty cents a second. On our high-stability enterprise tier, it is eleven cents, twenty-five percent off official rates. Same video model, less than half the bill."),
        ("vo_03_hd", "In 1080p, it drops from around sixty to sixty-eight cents down to twenty-eight cents a second. Built for heavy daily volume, with up to 4K quality and thirty-second clips."),
        ("vo_04_teaser", "And we are just getting started. An even cheaper separate Seedance endpoint is dropping next. Apply for enterprise access now at tubeapi.io so you are already in line when it unlocks."),
    ]
    for lid, text in lines:
        out_wav = AUDIO_DIR / f"{lid}.wav"
        if out_wav.exists() and out_wav.stat().st_size > 10_000:
            print(f"  SKIP {out_wav.name} ({out_wav.stat().st_size:,} B)", flush=True)
            continue
        print(f"[VO] Generating {lid}...", flush=True)
        payload = json.dumps({
            "speech_body": {
                "model": "speech",
                "input": text,
                "voice": "vx_st_kero",
                "style": "serious",
                "response_format": "wav",
            },
        }).encode("utf-8")
        run_remote(REMOTE_SPEECH_PY, payload, out_wav, timeout_s=120)
        mp3 = out_wav.with_suffix(".mp3")
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(out_wav), "-c:a", "libmp3lame", "-b:a", "192k", str(mp3)], check=True)
        print(f"  OK {out_wav.name} ({out_wav.stat().st_size:,} B)", flush=True)
        time.sleep(2.0)

    # Fresh crisp modern dark-minimalist architectural electronic track for Launch V2
    mus_wav = AUDIO_DIR / "seedance_launch_score.wav"
    if not (mus_wav.exists() and mus_wav.stat().st_size > 100_000):
        print("[MUSIC] Generating sleek fresh electronic product-launch score...", flush=True)
        m_body = json.dumps({
            "prompt": (
                "Expensive minimalist design-studio technology launch instrumental underscore at 108 BPM, "
                "crisp muted warm bass pluck groove, sleek glassy ambient chord swells, restrained modern "
                "soft percussive pulse, builds quiet tension and polish near the finale, huge clean midrange "
                "pocket for human narration, zero solo piano, zero harsh leads, zero vocals."
            ),
            "duration_seconds": 30,
            "instrumental": True,
            "genre": "Electronic Minimal",
            "mood": "Confident, sleek, expensive, forward-looking",
            "bpm": 108,
            "preset_id": "tech-product-launch",
        }).encode("utf-8")
        run_remote(REMOTE_MUSIC_PY, m_body, mus_wav, timeout_s=220)
        mp3 = mus_wav.with_suffix(".mp3")
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(mus_wav), "-c:a", "libmp3lame", "-b:a", "192k", str(mp3)], check=True)
        vault = Path(r"C:\Projekte\marketing-video-forge\assets\music\seedance_sleek_minimal_108bpm.wav")
        vault.write_bytes(mus_wav.read_bytes())
        print(f"  OK {mus_wav.name} ({mus_wav.stat().st_size:,} B) + archived to vault!", flush=True)


if __name__ == "__main__":
    main()
