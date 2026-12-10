"""Build the clean v2 audio master for the Qwen4-35B Colab Hoster 60fps Hard Edit:
  - 100% pure untouched s3lf-d3struct1on instrumental (`ref_instrumental.wav`, 180.00 BPM, drop at 6.615s).
  - ZERO lecture TTS! ONLY the single explosive word "OBLITERATED" right inside the 5.55s -> 6.58s
    drop vacuum leading straight into the nuclear 6.615s bass drop!
"""
from __future__ import annotations

import base64
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfiltfilt

sys.path.insert(0, str(Path(r"C:\Projekte\marketing-video-forge\tools")))
from viral_master_lib import SR, apply_raised_cosine_fades, level_rms, read_stereo_f64  # noqa: E402

BASE = Path(r"C:\Projekte\marketing-video-forge\campaigns\qwen-35b-colab")
AUDIO_DIR = BASE / "audio"

REMOTE_TTS_PY = r"""
import base64, glob, json, sys, urllib.request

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
    for port in (5952, 5954):
        try:
            with urllib.request.urlopen(f"http://127.0.0.1:{port}/ready", timeout=2) as r:
                if r.status == 200:
                    return f"http://127.0.0.1:{port}"
        except Exception:
            pass
    return "http://127.0.0.1:5952"

tok, gw = get_tok(), get_gw()
hdrs = {"Authorization": f"Bearer {tok}", "Content-Type": "application/json", "User-Agent": "TubeAPI-QwenV2/1.0"}
item = json.loads(sys.stdin.buffer.read().decode("utf-8"))
pid = None
if item.get("profile_spec"):
    pr = urllib.request.Request(f"{gw}/v1/tts/profiles", data=json.dumps(item["profile_spec"]).encode(), headers=hdrs, method="POST")
    with urllib.request.urlopen(pr, timeout=30) as r:
        po = json.loads(r.read().decode())
        pid = po.get("id") or (po.get("data") or {}).get("id")
sb = dict(item["speech_body"])
if pid:
    sb["voice_profile_id"] = pid
req = urllib.request.Request(f"{gw}/v1/audio/speech", data=json.dumps(sb).encode("utf-8"), headers=hdrs, method="POST")
try:
    with urllib.request.urlopen(req, timeout=120) as r:
        sys.stdout.buffer.write(r.read())
finally:
    if pid:
        try:
            urllib.request.urlopen(urllib.request.Request(f"{gw}/v1/tts/profiles/{pid}", headers=hdrs, method="DELETE"), timeout=10).read()
        except Exception:
            pass
"""


def fetch_obliterated_word() -> Path:
    out_wav = AUDIO_DIR / "vo_obliterated_only.wav"
    if out_wav.exists() and out_wav.stat().st_size > 10_000:
        return out_wav
    spec = {
        "speech_body": {
            "model": "speech",
            "input": "OBLITERATED!",
            "voice": "vx_st_kero",
            "style": "serious",
            "response_format": "wav",
        },
        "profile_spec": {
            "name": "qwen_obliterated_word",
            "base_voice_id": "vx_st_kero",
            "style_prompt": "Deep, gravelly, menacing movie-trailer single-word drop callout with dark cinematic power",
            "speaking_rate": 0.94,
            "pitch": -3.0,
        },
    }
    py_b64 = base64.b64encode(REMOTE_TTS_PY.encode("utf-8")).decode("ascii")
    res = subprocess.run(
        [
            "ssh", "-o", "BatchMode=yes", "-o", "ConnectTimeout=10", "65.108.6.149",
            f"python3 -c \"import base64; exec(base64.b64decode('{py_b64}').decode('utf-8'))\"",
        ],
        input=json.dumps(spec).encode("utf-8"),
        capture_output=True,
        timeout=120,
        check=True,
    )
    out_wav.write_bytes(res.stdout)
    print(f"SAVED single drop word: {out_wav} ({out_wav.stat().st_size:,} B)")
    return out_wav


def trim_silence(sig: np.ndarray, thresh_db: float = -36.0) -> np.ndarray:
    mono = np.abs(sig.mean(axis=1))
    thr = 10.0 ** (thresh_db / 20.0) * (float(np.max(mono)) + 1e-12)
    idx = np.where(mono > thr)[0]
    if len(idx) == 0:
        return sig
    i0 = max(0, int(idx[0]) - int(0.02 * SR))
    i1 = min(len(sig), int(idx[-1]) + int(0.06 * SR))
    return sig[i0:i1].copy()


def add_cinematic_hall(sig: np.ndarray, decay: float = 0.65) -> np.ndarray:
    pad = int(0.65 * SR)
    buf = np.zeros((len(sig) + pad, 2), dtype=np.float64)
    buf[: len(sig)] += sig
    for ms, gl, gr in ((58, 0.34, 0.22), (120, 0.20, 0.30), (195, 0.20, 0.14), (290, 0.10, 0.14)):
        off = int(round(ms * 0.001 * SR))
        buf[off : off + len(sig), 0] += sig[:, 0] * gl * decay
        buf[off : off + len(sig), 1] += sig[:, 1] * gr * decay
    return buf


def main() -> None:
    word_wav = fetch_obliterated_word()
    inst = read_stereo_f64(AUDIO_DIR / "ref_instrumental.wav")
    total_samples = len(inst)
    total_dur = total_samples / float(SR)

    # Pure untouched instrumental from 0.00 -> 5.45s and 6.60 -> 15.95s; brief -6.5 dB pocket ONLY at 5.55->6.52s for "OBLITERATED!"
    music = inst.copy()
    duck = np.ones(total_samples, dtype=np.float64)
    duck[int(5.52 * SR) : int(6.54 * SR)] = 0.45
    k = int(0.07 * SR)
    kern = np.ones(k, dtype=np.float64) / float(k)
    duck = np.convolve(duck, kern, mode="same")
    music *= duck[:, None]

    sos_hp = butter(2, 110.0, btype="highpass", fs=SR, output="sos")
    vo = trim_silence(read_stereo_f64(word_wav))
    vo = sosfiltfilt(sos_hp, vo, axis=0)
    vo = np.tanh(vo * 2.5) / np.tanh(2.5)
    vo = level_rms(vo, target_dbfs=-6.5)
    vo = add_cinematic_hall(vo, decay=0.62)
    vo = apply_raised_cosine_fades(vo, fade_in_s=0.01, fade_out_s=0.14)

    mix = music.copy()
    # Place single word "OBLITERATED!" right at 5.64s so it detonates directly into the 6.615s nuclear bass drop!
    i0 = int(round(5.64 * SR))
    n = min(len(vo), total_samples - i0)
    if n > 0:
        mix[i0 : i0 + n] += vo[:n]

    # Subtle pure-tonal rising sub-bass tension sweep 5.38 -> 6.58s (ZERO white noise!)
    r_n = int(round(1.20 * SR))
    rt = np.arange(r_n, dtype=np.float64) / SR
    rf = 40.0 * (2.8 ** (rt / 1.20))
    rph = 2.0 * np.pi * np.cumsum(rf) / SR
    riser = np.sin(rph) * ((rt / 1.20) ** 1.9) * 0.16
    r0 = int(round(5.38 * SR))
    mix[r0 : r0 + r_n, 0] += riser
    mix[r0 : r0 + r_n, 1] += riser

    peak = float(np.max(np.abs(mix))) + 1e-12
    if peak > 0.92:
        mix = np.tanh(mix / peak * 1.15) / np.tanh(1.15) * 0.92
    mix = apply_raised_cosine_fades(mix, fade_in_s=0.012, fade_out_s=0.14)

    out_wav = AUDIO_DIR / "qwen_v2_master_audio.wav"
    out_mp3 = AUDIO_DIR / "qwen_v2_master_audio.mp3"
    sf.write(out_wav, mix, SR, subtype="PCM_16")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(out_wav), "-c:a", "libmp3lame", "-b:a", "192k", str(out_mp3)], check=True)
    print(f"QWEN V2 AUDIO READY: {out_wav} ({total_dur:.3f}s, word dur={len(vo)/SR:.2f}s)")


if __name__ == "__main__":
    main()
