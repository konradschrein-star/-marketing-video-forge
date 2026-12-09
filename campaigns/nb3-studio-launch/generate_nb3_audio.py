"""Generate ALL live TubeAPI Voice stunts + live TubeAPI Music beds for Video 1 & Video 3 (auto-detects active VPS1 port)."""
from __future__ import annotations

import base64
import json
import subprocess
from pathlib import Path
from typing import Any

import soundfile as sf
from faster_whisper import WhisperModel

VPS_HOST = "65.108.6.149"
BASE = Path(r"C:\Projekte\marketing-video-forge\campaigns\nb3-studio-launch")
AUDIO_DIR = BASE / "audio"

REMOTE_SPEECH_PY = r"""
import glob, json, sys, urllib.error, urllib.request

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
hdrs = {"Authorization": f"Bearer {tok}", "Content-Type": "application/json", "User-Agent": "TubeAPI-NB3-Audio/1.0"}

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
import glob, json, sys, time, urllib.error, urllib.request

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
hdrs = {"Authorization": f"Bearer {tok}", "Content-Type": "application/json", "User-Agent": "TubeAPI-NB3-Audio/1.0"}

r0 = urllib.request.Request(f"{gw}/v1/music/generate", data=json.dumps(req_in).encode(), headers=hdrs, method="POST")
with urllib.request.urlopen(r0, timeout=60) as r:
    jr = json.loads(r.read().decode())
    job = jr.get("data") if isinstance(jr.get("data"), dict) else jr

jid = job.get("id")
cur = job
deadline = time.time() + 240
while time.time() < deadline and cur.get("state") not in ("succeeded", "failed"):
    time.sleep(3)
    with urllib.request.urlopen(urllib.request.Request(f"{gw}/v1/music/jobs/{jid}", headers=hdrs), timeout=30) as r:
        cr = json.loads(r.read().decode())
        cur = cr.get("data") if isinstance(cr.get("data"), dict) else cr

if cur.get("state") != "succeeded":
    sys.stderr.write("MUSIC_FAILED:" + json.dumps(cur) + "\n")
    sys.exit(4)

au = cur.get("audio_url") or f"/v1/music/jobs/{jid}/audio"
if au.startswith("/"): au = gw + au
with urllib.request.urlopen(urllib.request.Request(au, headers=hdrs), timeout=60) as r:
    sys.stderr.write("META:" + json.dumps({"id": jid, "duration_seconds": cur.get("duration_seconds")}) + "\n")
    sys.stdout.buffer.write(r.read())
"""


def run_remote(py_src: str, payload: dict[str, Any], out_path: Path, timeout_s: int = 240) -> str:
    py_b64 = base64.b64encode(py_src.encode("utf-8")).decode("ascii")
    res = subprocess.run(
        ["ssh", "-o", "BatchMode=yes", "-o", "ConnectTimeout=10", f"root@{VPS_HOST}",
         f"python3 -c \"import base64; exec(base64.b64decode('{py_b64}').decode('utf-8'))\""],
        input=json.dumps(payload).encode("utf-8"),
        capture_output=True,
        timeout=timeout_s,
    )
    if res.returncode != 0:
        raise RuntimeError(f"Remote failed rc={res.returncode}: {res.stderr.decode('utf-8','replace')}")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_bytes(res.stdout)
    return res.stderr.decode("utf-8", "replace")


VOICE_LINES: list[dict[str, Any]] = [
    # Video 1 — Flagship Launch Film (vx_st_kero)
    {
        "id": "v1_01_intro",
        "voice": "vx_st_kero",
        "style": "serious",
        "text": "NB 3 Studio is live on TubeAPI. Type one prompt. Get native 4K in any of fourteen aspect ratios.",
        "profile_spec": {
            "name": "nb3_v1_intro",
            "base_voice_id": "vx_st_kero",
            "style_prompt": "Crisp, modern, confident flagship product launch narrator, clear articulation on NB 3 Studio and 4K",
            "speaking_rate": 1.04,
            "pitch": -0.4,
        },
    },
    {
        "id": "v1_02_edit",
        "voice": "vx_st_kero",
        "style": "warm",
        "text": "Need to change the mood? Edit with up to fourteen reference images. Shift lighting, sky, or scene details without starting over.",
        "profile_spec": {
            "name": "nb3_v1_edit",
            "base_voice_id": "vx_st_kero",
            "style_prompt": "Warm, smart, effortless creative director tone explaining a seamless visual adjustment",
            "speaking_rate": 1.05,
        },
    },
    {
        "id": "v1_03_layers",
        "voice": "vx_st_kero",
        "style": "serious",
        "text": "Then one click splits your flat image into four real transparent PNG depth layers.",
        "profile_spec": {
            "name": "nb3_v1_layers",
            "base_voice_id": "vx_st_kero",
            "style_prompt": "Focused, decisive technical clarity building anticipation for a 3D reveal",
            "speaking_rate": 1.02,
            "pitch": -0.6,
        },
    },
    {
        "id": "v1_04_ww2_demo",
        "voice": "vx_st_kero",
        "style": "storyteller",
        "text": "June sixth, nineteen forty-four. Before dawn broke over Normandy, a single still frame became a living 3D documentary scene.",
        "profile_spec": {
            "name": "nb3_v1_ww2",
            "base_voice_id": "vx_st_kero",
            "style_prompt": "Deep, resonant, authoritative World War II cinema documentary narrator with dramatic weight and deliberate pacing",
            "speaking_rate": 0.90,
            "pitch": -2.4,
        },
    },
    {
        "id": "v1_05_closer",
        "voice": "vx_st_kero",
        "style": "serious",
        "text": "Built for YouTube creators. Three tenths of a cent per image on Pro. NB 3 Studio, live now at TubeAPI dot I O.",
        "profile_spec": {
            "name": "nb3_v1_close",
            "base_voice_id": "vx_st_kero",
            "style_prompt": "Confident, memorable Apple-keynote closer, crisp delivery on TubeAPI dot I O",
            "speaking_rate": 1.02,
            "pitch": -0.4,
        },
    },
    # Video 3 — Art Museum 3-World Original Film (vx_en_oliver documentary/editorial voice)
    {
        "id": "v3_01_depth",
        "voice": "vx_en_oliver",
        "style": "storyteller",
        "text": "Watch what happens when an image actually has depth.",
        "profile_spec": {
            "name": "nb3_v3_depth",
            "base_voice_id": "vx_en_oliver",
            "style_prompt": "Poised, refined, slightly hushed museum documentary narrator with quiet awe and authority",
            "speaking_rate": 0.94,
            "pitch": -1.0,
        },
    },
    {
        "id": "v3_02_worlds",
        "voice": "vx_en_oliver",
        "style": "storyteller",
        "text": "Normandy at storm-lit dusk. Ancient Rome in twenty-one by nine. Rain-soaked nineteen seventies noir.",
        "profile_spec": {
            "name": "nb3_v3_worlds",
            "base_voice_id": "vx_en_oliver",
            "style_prompt": "Cinematic documentary narrator pausing cleanly between three distinct historical worlds with prestige gravitas",
            "speaking_rate": 0.95,
            "pitch": -1.0,
        },
    },
    {
        "id": "v3_03_specs",
        "voice": "vx_en_oliver",
        "style": "serious",
        "text": "Three YouTube worlds. Each one started as a single NB 3 prompt, edited with up to fourteen references, and split natively into four transparent layers. Three tenths of a cent an image.",
        "profile_spec": {
            "name": "nb3_v3_specs",
            "base_voice_id": "vx_en_oliver",
            "style_prompt": "Sharp, articulate, composed editorial authority with crisp pacing and quiet conviction",
            "speaking_rate": 1.04,
            "pitch": -0.6,
        },
    },
]

MUSIC_BEDS: list[dict[str, Any]] = [
    {
        "id": "m1_launch_groove",
        "body": {
            "prompt": "Sleek architectural tech keynote instrumental with crisp modular synth arpeggio, tight minimal rimshot and deep analog sub pulse, warm rising chord progression in the final third, wide open midrange pocket for voiceover, zero vocals.",
            "duration_seconds": 30,
            "instrumental": True,
            "genre": "Electronic Cinematic",
            "mood": "Sleek, modern, architectural",
            "bpm": 116,
            "preset_id": "tech-product-launch",
        },
    },
    {
        "id": "m1_ww2_strings",
        "body": {
            "prompt": "Prestige World War II cinema documentary orchestral score with deep warm cellos, noble sustained low brass horn swell, subtle restrained resonant timpani heartbeat, wide emotional space for a deep narrator, zero vocals.",
            "duration_seconds": 30,
            "instrumental": True,
            "genre": "Cinematic Orchestral",
            "mood": "Epic, solemn, historical",
            "bpm": 84,
            "preset_id": "dramatic-cinema-reveal",
        },
    },
    {
        "id": "m3_museum_cinematic",
        "body": {
            "prompt": "Minimalist prestige A24 film score starting with delicate felt piano notes and chamber strings, building gracefully into a lush soaring widescreen orchestral and subtle analog pulse climax, zero vocals.",
            "duration_seconds": 30,
            "instrumental": True,
            "genre": "Chamber Cinematic",
            "mood": "Refined, wondrous, prestige",
            "bpm": 96,
            "preset_id": "dramatic-cinema-reveal",
        },
    },
]


def main() -> None:
    AUDIO_DIR.mkdir(parents=True, exist_ok=True)
    model = WhisperModel("small", device="cpu", compute_type="int8")
    manifest: dict[str, Any] = {"voices": [], "music": []}

    for v in VOICE_LINES:
        wav = AUDIO_DIR / f"{v['id']}.wav"
        mp3 = AUDIO_DIR / f"{v['id']}.mp3"
        if not wav.exists():
            print(f"[VOICE] Generating {v['id']} ({v['voice']}/{v['style']})...", flush=True)
            run_remote(
                REMOTE_SPEECH_PY,
                {
                    "speech_body": {"model": "speech", "input": v["text"], "voice": v["voice"], "style": v["style"], "response_format": "wav"},
                    "profile_spec": v["profile_spec"],
                },
                wav,
                timeout_s=140,
            )
            subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(wav), "-b:a", "128k", str(mp3)], check=True)
        y, sr = sf.read(wav)
        dur = len(y) / float(sr)
        segs, _ = model.transcribe(str(wav), word_timestamps=True)
        words = []
        txt = []
        for s in segs:
            txt.append(s.text.strip())
            for w in s.words or []:
                words.append({"word": w.word.strip(), "start": round(float(w.start), 3), "end": round(float(w.end), 3)})
        row = {"id": v["id"], "voice": v["voice"], "style": v["style"], "dur": round(dur, 3), "wav": str(wav), "mp3": str(mp3), "transcript": " ".join(txt).strip(), "words": words}
        manifest["voices"].append(row)
        print(f"  OK {v['id']} ({dur:.2f}s): {row['transcript']!r}", flush=True)

    for m in MUSIC_BEDS:
        wav = AUDIO_DIR / f"{m['id']}.wav"
        mp3 = AUDIO_DIR / f"{m['id']}.mp3"
        if not wav.exists():
            print(f"[MUSIC] Generating {m['id']}...", flush=True)
            meta_err = run_remote(REMOTE_MUSIC_PY, m["body"], wav, timeout_s=260)
            subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(wav), "-b:a", "128k", str(mp3)], check=True)
        else:
            meta_err = ""
        y, sr = sf.read(wav)
        dur = len(y) / float(sr)
        manifest["music"].append({"id": m["id"], "dur": round(dur, 3), "sr": sr, "wav": str(wav), "mp3": str(mp3), "meta": meta_err.strip()})
        print(f"  OK {m['id']} ({dur:.2f}s @ {sr}Hz)", flush=True)

    out_j = AUDIO_DIR / "audio_manifest.json"
    out_j.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(f"\nALL NB 3 VOICE + MUSIC ASSETS READY -> {out_j}", flush=True)


if __name__ == "__main__":
    main()
