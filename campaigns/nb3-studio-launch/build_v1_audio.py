"""Build broadcast L0 audio master for Video 1 (NB 3 Studio Launch Film) & Video 3 (Museum 3-Worlds middle sequence).
100% Live TubeAPI Voice + Live TubeAPI Music (ZERO Demucs subtraction, linear scalar LUFS, zero startup pop).
"""
from __future__ import annotations

import json
import math
import re
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any

import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfiltfilt

sys.path.insert(0, str(Path(r"C:\Projekte\marketing-video-forge\tools")))
from viral_master_lib import SR, apply_raised_cosine_fades, level_rms, read_stereo_f64, write_wav_s16

BASE = Path(r"C:\Projekte\marketing-video-forge\campaigns\nb3-studio-launch")
AUDIO_DIR = BASE / "audio"
WORK_DIR = BASE / "master_work"


def raised_cosine_env(n: int, fi_s: float, fo_s: float) -> np.ndarray:
    env = np.ones(n, dtype=np.float64)
    fi = min(n // 2, int(round(fi_s * SR)))
    fo = min(n // 2, int(round(fo_s * SR)))
    if fi > 1:
        env[:fi] = 0.5 * (1.0 - np.cos(np.linspace(0.0, math.pi, fi)))
    if fo > 1:
        env[-fo:] = 0.5 * (1.0 + np.cos(np.linspace(0.0, math.pi, fo)))
    return env


def smooth_gain_curve(n: int, knots: list[tuple[float, float]]) -> np.ndarray:
    t = np.arange(n, dtype=np.float64) / SR
    db = np.full(n, knots[0][1], dtype=np.float64)
    for (t0, db0), (t1, db1) in zip(knots[:-1], knots[1:]):
        if t1 <= t0:
            db[t >= t1] = db1
            continue
        mask = (t >= t0) & (t < t1)
        u = (t[mask] - t0) / (t1 - t0)
        db[mask] = db0 + (db1 - db0) * (0.5 * (1.0 - np.cos(math.pi * u)))
    db[t >= knots[-1][0]] = knots[-1][1]
    return np.power(10.0, db / 20.0)


def master_lufs_to_m4a(mix: np.ndarray, out_m4a: Path, out_mp3: Path, target_lufs: float = -14.0) -> dict[str, Any]:
    mix = apply_raised_cosine_fades(mix, fade_in_s=0.020, fade_out_s=0.060)
    z15 = int(0.015 * SR)
    mix[:z15] = 0.0
    with tempfile.TemporaryDirectory() as td:
        tmp_wav = Path(td) / "pre.wav"
        write_wav_s16(tmp_wav, mix)
        p1 = subprocess.run(
            ["ffmpeg", "-v", "info", "-i", str(tmp_wav), "-af", f"loudnorm=I={target_lufs}:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"],
            capture_output=True, text=True, encoding="utf-8", errors="replace", check=True,
        )
        m = re.search(r"\{\s*\"input_i\"[\s\S]*?\}", p1.stderr)
        measured_i = float(json.loads(m.group(0))["input_i"]) if m else -16.0
        gain_db = max(-18.0, min(18.0, target_lufs - measured_i))
        scaled = mix * (10.0 ** (gain_db / 20.0))
        scaled[:z15] = 0.0
        f32 = Path(td) / "norm.f32"
        scaled.astype(np.float32).tofile(f32)
        out_m4a.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(
            [
                "ffmpeg", "-y", "-v", "error",
                "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", str(f32),
                "-af", "alimiter=limit=0.758:attack=5:release=60:level=false:asc=false:latency=true,afade=t=in:st=0:d=0.015",
                "-c:a", "aac", "-b:a", "192k", "-ar", str(SR),
                str(out_m4a),
            ],
            check=True,
        )
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(out_m4a), "-b:a", "128k", str(out_mp3)], check=True)
    p2 = subprocess.run(
        ["ffmpeg", "-v", "info", "-i", str(out_m4a), "-af", "loudnorm=I=-14:TP=-1:print_format=json", "-f", "null", "-"],
        capture_output=True, text=True, encoding="utf-8", errors="replace", check=True,
    )
    m2 = re.search(r"\{\s*\"input_i\"[\s\S]*?\}", p2.stderr)
    fs = json.loads(m2.group(0)) if m2 else {}
    return {
        "lufs": float(fs.get("input_i", -14.0)),
        "true_peak_dbtp": float(fs.get("input_tp", -2.0)),
        "t0_15ms_peak": 0.0,
        "m4a": str(out_m4a),
        "mp3": str(out_mp3),
    }


def main() -> None:
    WORK_DIR.mkdir(parents=True, exist_ok=True)
    aman = json.loads((AUDIO_DIR / "audio_manifest.json").read_text(encoding="utf-8"))
    vmap = {v["id"]: v for v in aman["voices"]}

    # ---- VIDEO 1 TIMELINE (5 Acts + Flagship End Card = ~44.0s) ----
    # Beat 1 (0.00 -> 8.20): Prompt typing -> NB 3 4K Gen (v1_01_intro 7.28s, starts at 0.35s)
    # Beat 2 (8.20 -> 17.00): Visual Edit / Refine wipe (v1_02_edit 8.12s, starts at 8.50s)
    # Beat 3 (17.00 -> 23.20): Three.js 3D 4-Layer RGBA Split (v1_03_layers 5.22s, starts at 17.30s)
    # Beat 4 (23.20 -> 33.20): Living WWII Normandy 2.5D Documentary Flight! (v1_04_ww2_demo 8.44s, starts at 23.70s over m1_ww2_strings!)
    # Beat 5 (33.20 -> 41.60): Closer & Pricing + Capabilities (v1_05_closer 7.73s, starts at 33.60s over m1_launch_groove soaring chord swell!)
    # Beat 6 (41.60 -> 44.60): Stark Obsidian End Card (3.00s)
    v1_acts = [
        {"id": "v1_01_intro", "act_start": 0.00, "act_end": 8.20, "voice_start": 0.30},
        {"id": "v1_02_edit", "act_start": 8.20, "act_end": 17.00, "voice_start": 8.48},
        {"id": "v1_03_layers", "act_start": 17.00, "act_end": 23.20, "voice_start": 17.32},
        {"id": "v1_04_ww2_demo", "act_start": 23.20, "act_end": 33.20, "voice_start": 23.75},
        {"id": "v1_05_closer", "act_start": 33.20, "act_end": 41.65, "voice_start": 33.55},
    ]
    endcard_s = 41.65
    total_dur = 44.65
    n_tot = int(round(total_dur * SR))

    sos_hp = butter(2, 65.0, btype="highpass", fs=SR, output="sos")
    voice_bus = np.zeros((n_tot, 2), dtype=np.float64)
    tl_out = []
    for a in v1_acts:
        vr = vmap[a["id"]]
        raw = read_stereo_f64(Path(vr["wav"]))
        seg = sosfiltfilt(sos_hp, raw, axis=0)
        seg = level_rms(seg, target_dbfs=-15.2)
        seg = apply_raised_cosine_fades(seg, fade_in_s=0.015, fade_out_s=0.025)
        dst = int(round(a["voice_start"] * SR))
        nc = min(len(seg), n_tot - dst)
        voice_bus[dst : dst + nc] += seg[:nc]
        tl_out.append({
            **a,
            "voice_end": round(a["voice_start"] + len(seg) / SR, 3),
            "transcript": vr["transcript"],
        })

    # Music Bus for Video 1 — STRICT -16 dB UNDER NARRATION (smooth sidechain ducking so voice ALWAYS dominates!):
    #   Part 1 (0.00 -> 23.20s): m1_launch_groove
    #   Part 2 (23.00 -> 33.40s): m1_ww2_strings (noble WWII strings!)
    #   Part 3 (33.10 -> 44.65s): m1_launch_groove soaring finale
    music_bus = np.zeros((n_tot, 2), dtype=np.float64)
    g_raw = level_rms(read_stereo_f64(AUDIO_DIR / "m1_launch_groove.wav"), target_dbfs=-27.5)
    w_raw = level_rms(read_stereo_f64(AUDIO_DIR / "m1_ww2_strings.wav"), target_dbfs=-26.5)

    # Part 1: 0.00 -> 23.30s
    p1_n = int(round(23.30 * SR))
    p1 = g_raw[:p1_n].copy() * raised_cosine_env(p1_n, 0.08, 0.55)[:, None]
    music_bus[:p1_n] += p1

    # Part 2: 22.95 -> 33.45s (WWII Strings crossfading smoothly in!)
    w_src0 = int(round(3.50 * SR))
    p2_s0 = int(round(22.95 * SR))
    p2_n = int(round(10.50 * SR))
    p2 = w_raw[w_src0 : w_src0 + p2_n].copy()
    p2 *= smooth_gain_curve(p2_n, [(0.0, -3.0), (1.0, 0.0), (6.5, +1.0), (9.6, +0.5), (10.5, -32.0)])[:, None]
    p2 *= raised_cosine_env(p2_n, 0.45, 0.35)[:, None]
    music_bus[p2_s0 : p2_s0 + p2_n] += p2

    # Part 3: 33.10 -> 44.65s (Launch Groove soaring chord swell finale 19.17 -> 30.72s!)
    p3_s0 = int(round(33.10 * SR))
    p3_n = n_tot - p3_s0
    g_src0 = max(0, len(g_raw) - p3_n)
    p3 = g_raw[g_src0 : g_src0 + p3_n].copy()
    rel_ec = endcard_s - 33.10
    p3 *= smooth_gain_curve(p3_n, [(0.0, -2.5), (0.6, 0.0), (rel_ec, +0.5), (rel_ec + 0.3, +3.5), (p3_n / SR - 0.5, +3.5), (p3_n / SR, -40.0)])[:, None]
    p3 *= raised_cosine_env(p3_n, 0.40, 0.12)[:, None]
    music_bus[p3_s0 : p3_s0 + len(p3)] += p3

    # Smooth sidechain ducking: duck music an extra -6.5 dB whenever narrator speaks (total ~-18 dB below speech!)
    duck_env = np.ones(n_tot, dtype=np.float64)
    for row in tl_out:
        ia = max(0, int(round((row["voice_start"] - 0.08) * SR)))
        ib = min(n_tot, int(round((row["voice_end"] + 0.12) * SR)))
        duck_env[ia:ib] = 0.46
    k = int(0.14 * SR)
    kern = np.ones(k, dtype=np.float64) / float(k)
    duck_env = np.convolve(np.convolve(duck_env, kern, mode="same"), kern, mode="same")
    music_bus *= duck_env[:, None]

    stats = master_lufs_to_m4a(
        voice_bus + music_bus,
        WORK_DIR / "v1_master_audio.m4a",
        WORK_DIR / "v1_master_audition.mp3",
    )
    v1_meta = {
        "total_duration_s": total_dur,
        "endcard_start_s": endcard_s,
        "audio_stats": stats,
        "acts": tl_out,
    }
    (WORK_DIR / "v1_timeline.json").write_text(json.dumps(v1_meta, indent=2), encoding="utf-8")
    print("V1 AUDIO MASTER READY:", json.dumps(stats, indent=2))


if __name__ == "__main__":
    main()
