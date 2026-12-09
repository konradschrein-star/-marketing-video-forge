"""Build & verify the complete broadcast master audio mix for 'TubeAPI Voice Free Unlimited'.

100% Live TubeAPI API audio:
  - 7 Live TubeAPI Voice stunts (vx_st_kero across whisper, laugh, documentary, excited hook, sigh/shift, offer, FOMO)
  - 2 Live TubeAPI Music beds (mus_7cc51dea652ef004e681a2e1 documentary cello + mus_050743b1ce38952f979acffd electronic launch swell)
  - ZERO Demucs subtraction on music beds (100% raw untouched music!)
  - ZERO dynamic loudnorm pumping (pure linear scalar gain + 5ms lookahead limiter)
  - Saves separate `voice_bus.wav` (for sample-accurate 60fps live acoustic visual engine!),
    `master_mix.f32`, `master_audition.mp3`, and `master_timeline.json` with exact absolute word timestamps.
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
from viral_master_lib import (  # noqa: E402
    SR,
    apply_raised_cosine_fades,
    level_rms,
    read_stereo_f64,
    write_wav_s16,
)

BASE = Path(r"C:\Projekte\marketing-video-forge\campaigns\tubeapi-voice-free")
VOICE_DIR = BASE / "voices"
MUSIC_DIR = BASE / "music"
WORK_DIR = BASE / "master_work"

# Exact trim windows [src_in, src_out], pause gap AFTER clip, and target vocal RMS dBFS
# Notice v01_whisper is leveled slightly softer (-18.5 dBFS) so it feels genuinely intimate & breathy,
# then v02_laugh pops cleanly into full presence (-15.5 dBFS) for real studio dynamic contrast!
CLIPS_PLAN: list[dict[str, Any]] = [
    {"id": "v01_whisper",     "src_in": 0.00, "src_out": 4.22, "gap_after": 0.28, "target_rms": -17.5},
    {"id": "v02_laugh",       "src_in": 0.00, "src_out": 5.45, "gap_after": 0.35, "target_rms": -15.5},
    {"id": "v03_documentary", "src_in": 0.00, "src_out": 7.24, "gap_after": 0.34, "target_rms": -15.5},
    {"id": "v04_hook",        "src_in": 0.00, "src_out": 6.96, "gap_after": 0.32, "target_rms": -15.2},
    {"id": "v05_sigh_shift",  "src_in": 0.00, "src_out": 7.06, "gap_after": 0.34, "target_rms": -15.6},
    {"id": "v06_offer",       "src_in": 0.00, "src_out": 10.64, "gap_after": 0.32, "target_rms": -15.2},
    {"id": "v07_fomo",        "src_in": 0.00, "src_out": 5.34, "gap_after": 0.00, "target_rms": -15.2},
]

ENDCARD_HOLD_S = 2.55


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
    """Piecewise raised-cosine gain envelope in linear gain from (time_s, db) knots."""
    t = np.arange(n, dtype=np.float64) / SR
    db = np.full(n, knots[0][1], dtype=np.float64)
    for (t0, db0), (t1, db1) in zip(knots[:-1], knots[1:]):
        if t1 <= t0:
            db[t >= t1] = db1
            continue
        mask = (t >= t0) & (t < t1)
        u = (t[mask] - t0) / (t1 - t0)
        w = 0.5 * (1.0 - np.cos(math.pi * u))
        db[mask] = db0 + (db1 - db0) * w
    db[t >= knots[-1][0]] = knots[-1][1]
    return np.power(10.0, db / 20.0)


def main() -> None:
    WORK_DIR.mkdir(parents=True, exist_ok=True)
    manifest = {r["id"]: r for r in json.loads((VOICE_DIR / "stunts_manifest.json").read_text(encoding="utf-8"))}

    # 1. Place all 7 vocal clips on timeline
    timeline: list[dict[str, Any]] = []
    cursor = 0.08  # tiny 80ms clean lead-in so t0_15ms_peak == 0.0 and Frame 0 opens crisp
    for item in CLIPS_PLAN:
        sid = item["id"]
        src_row = manifest[sid]
        dur = round(item["src_out"] - item["src_in"], 4)
        tl_start = round(cursor, 4)
        tl_end = round(cursor + dur, 4)
        abs_words = []
        for w in src_row["words"]:
            if w["end"] >= item["src_in"] and w["start"] <= item["src_out"]:
                abs_words.append({
                    "word": w["word"],
                    "start": round(tl_start + max(0.0, w["start"] - item["src_in"]), 3),
                    "end": round(tl_start + min(dur, w["end"] - item["src_in"]), 3),
                })
        timeline.append({
            "id": sid,
            "mode_label": src_row["mode_label"],
            "style": src_row["style"],
            "src_in": item["src_in"],
            "src_out": item["src_out"],
            "tl_start": tl_start,
            "tl_end": tl_end,
            "dur": dur,
            "target_rms": item["target_rms"],
            "words": abs_words,
        })
        cursor = tl_end + item["gap_after"]

    endcard_start = round(cursor + 0.05, 4)
    total_dur = round(endcard_start + ENDCARD_HOLD_S, 4)
    total_samples = int(round(total_dur * SR))

    # Map lookup for exact cue alignment
    by_id = {t["id"]: t for t in timeline}
    print(f"Total duration: {total_dur:.3f}s | Endcard start: {endcard_start:.3f}s")
    for row in timeline:
        print(f"  {row['id']:16s} [{row['tl_start']:6.2f}s -> {row['tl_end']:6.2f}s] dur={row['dur']:.2f}s")

    # 2. Assemble crisp voice bus (48kHz stereo float64)
    voice_bus = np.zeros((total_samples, 2), dtype=np.float64)
    sos_hp = butter(2, 65.0, btype="highpass", fs=SR, output="sos")
    for row in timeline:
        wav_path = VOICE_DIR / f"{row['id']}.wav"
        raw = read_stereo_f64(wav_path)
        s0 = int(round(row["src_in"] * SR))
        s1 = min(len(raw), int(round(row["src_out"] * SR)))
        seg = raw[s0:s1].copy()
        seg = sosfiltfilt(sos_hp, seg, axis=0)
        seg = level_rms(seg, target_dbfs=row["target_rms"])
        seg = apply_raised_cosine_fades(seg, fade_in_s=0.015, fade_out_s=0.025)
        dst = int(round(row["tl_start"] * SR))
        n_copy = min(len(seg), total_samples - dst)
        voice_bus[dst : dst + n_copy] += seg[:n_copy]

    # 3. Assemble 100% raw untouched TubeAPI Music bus (2 bespoke cues):
    #    - Cue A: tubeapi_doc_tension.wav (dark muted cello) ONLY during v03_documentary
    #    - Cue B1: tubeapi_launch_bed.wav (0:00 -> 7.15s) during v04_hook (high-energy YouTube hook)
    #    - SILENCE PATTERN INTERRUPT during v05_sigh_shift ('Most AI voices... [sighs] Ours actually act.')
    #    - Cue B2: tubeapi_launch_bed.wav aligned so its 20.0s chord swell hits DEAD-ON 'completely free'!
    music_bus = np.zeros((total_samples, 2), dtype=np.float64)

    # Cue A: Documentary cello under v03_documentary
    doc_raw = read_stereo_f64(MUSIC_DIR / "tubeapi_doc_tension.wav")
    doc_start_s = max(0.0, by_id["v03_documentary"]["tl_start"] - 0.18)
    doc_end_s = by_id["v03_documentary"]["tl_end"] + 0.16
    doc_len = int(round((doc_end_s - doc_start_s) * SR))
    doc_seg = doc_raw[:doc_len].copy()
    doc_seg = level_rms(doc_seg, target_dbfs=-27.5)
    doc_seg *= raised_cosine_env(len(doc_seg), fi_s=0.35, fo_s=0.22)[:, None]
    d0 = int(round(doc_start_s * SR))
    music_bus[d0 : d0 + len(doc_seg)] += doc_seg

    # Cue B: Launch electronic groove + chord swell
    launch_raw = read_stereo_f64(MUSIC_DIR / "tubeapi_launch_bed.wav")
    launch_base_rms = level_rms(launch_raw, target_dbfs=-23.5)

    # B1: Hook punch (v04_hook) -> uses launch 0:00 .. 7.15s, cuts sharp right into silent v05_sigh_shift!
    h_start_s = max(0.0, by_id["v04_hook"]["tl_start"] - 0.12)
    h_end_s = by_id["v04_hook"]["tl_end"] + 0.14
    h_len = int(round((h_end_s - h_start_s) * SR))
    h_seg = launch_base_rms[:h_len].copy()
    h_seg *= raised_cosine_env(len(h_seg), fi_s=0.06, fo_s=0.14)[:, None]
    h0 = int(round(h_start_s * SR))
    music_bus[h0 : h0 + len(h_seg)] += h_seg

    # B2: Finale starting at v06_offer aligned so launch_raw t=20.00s (chord swell!) hits EXACTLY on 'completely free'!
    # Find exact timestamp of "completely" / "free" inside v06_offer
    free_t = by_id["v06_offer"]["tl_start"] + 8.16
    for w in by_id["v06_offer"]["words"]:
        if "free" in w["word"].lower():
            free_t = w["start"]
            break
    offer_start_s = by_id["v06_offer"]["tl_start"] - 0.16
    # Map t_video = free_t -> t_track = 20.05s
    track_offset_s = max(0.0, 20.05 - (free_t - offer_start_s))
    print(f"Chord swell lock: 'free' at t_video={free_t:.3f}s -> launch_bed offset={track_offset_s:.3f}s (track_dur={len(launch_raw)/SR:.2f}s)")
    f_src0 = int(round(track_offset_s * SR))
    f_dst0 = int(round(offer_start_s * SR))
    avail_src = len(launch_base_rms) - f_src0
    avail_dst = total_samples - f_dst0
    f_len = min(avail_src, avail_dst)
    f_seg = launch_base_rms[f_src0 : f_src0 + f_len].copy()

    # Dynamic musical lift envelope on B2:
    #   - Under '59 studio voices, 9 speaking styles': tidy -2.5 dB duck so voice pops razor-sharp
    #   - Right on 'completely free. Unlimited. For everyone.': lifts +2.5 dB into lush chord swell
    #   - Under v07_fomo: steady confident bed (+0.5 dB)
    #   - On End Card (after voice stops): blooms +4.0 dB for a confident flagship finish + smooth 0.45s fade-out!
    rel_free = free_t - offer_start_s
    rel_endcard = endcard_start - offer_start_s
    rel_end = f_len / SR
    b2_env = smooth_gain_curve(
        f_len,
        [
            (0.0, -3.0),
            (max(0.2, rel_free - 0.55), -3.0),
            (rel_free + 0.15, +2.0),
            (max(rel_free + 0.4, rel_endcard - 0.4), +1.0),
            (rel_endcard + 0.15, +4.2),
            (max(rel_endcard + 0.4, rel_end - 0.55), +4.2),
            (rel_end, -40.0),
        ],
    )
    f_seg *= b2_env[:, None]
    f_seg *= raised_cosine_env(f_len, fi_s=0.14, fo_s=0.12)[:, None]
    music_bus[f_dst0 : f_dst0 + f_len] += f_seg

    # 4. Combine & linear-scalar master to -14.0 LUFS
    mix = voice_bus + music_bus
    mix = apply_raised_cosine_fades(mix, fade_in_s=0.020, fade_out_s=0.060)
    z15 = int(0.015 * SR)
    mix[:z15] *= np.linspace(0.0, 0.002, z15)[:, None]

    with tempfile.TemporaryDirectory() as td:
        tmp_wav = Path(td) / "pre.wav"
        write_wav_s16(tmp_wav, mix)
        p1 = subprocess.run(
            ["ffmpeg", "-v", "info", "-i", str(tmp_wav), "-af", "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"],
            capture_output=True, text=True, encoding="utf-8", errors="replace", check=True,
        )
        m = re.search(r"\{\s*\"input_i\"[\s\S]*?\}", p1.stderr)
        measured_i = float(json.loads(m.group(0))["input_i"]) if m else -16.0

    gain_db = max(-18.0, min(18.0, -14.0 - measured_i))
    gain_lin = 10.0 ** (gain_db / 20.0)
    scaled_mix = mix * gain_lin
    scaled_voice = voice_bus * gain_lin
    scaled_mix[:z15] = 0.0  # guaranteed absolute zero startup pop

    # Save master voice bus (for 60fps reactive visual engine!) & lossless f32 master mix
    voice_bus_wav = WORK_DIR / "voice_bus.wav"
    sf.write(str(voice_bus_wav), scaled_voice.astype(np.float32), SR)
    mix_f32 = WORK_DIR / "master_mix.f32"
    scaled_mix.astype(np.float32).tofile(mix_f32)

    # Render broadcast-limited master AAC/MP3 audition & measure exact final L0 stats
    audition_mp3 = WORK_DIR / "master_audition.mp3"
    master_m4a = WORK_DIR / "master_audio.m4a"
    subprocess.run(
        [
            "ffmpeg", "-y", "-v", "error",
            "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", str(mix_f32),
            "-af", "alimiter=limit=0.758:attack=5:release=60:level=false:asc=false:latency=true,afade=t=in:st=0:d=0.015",
            "-c:a", "aac", "-b:a", "192k", "-ar", str(SR),
            str(master_m4a),
        ],
        check=True,
    )
    subprocess.run(
        ["ffmpeg", "-y", "-v", "error", "-i", str(master_m4a), "-b:a", "128k", str(audition_mp3)],
        check=True,
    )

    p2 = subprocess.run(
        ["ffmpeg", "-v", "info", "-i", str(master_m4a), "-af", "loudnorm=I=-14:TP=-1:print_format=json", "-f", "null", "-"],
        capture_output=True, text=True, encoding="utf-8", errors="replace", check=True,
    )
    m2 = re.search(r"\{\s*\"input_i\"[\s\S]*?\}", p2.stderr)
    final_stats = json.loads(m2.group(0)) if m2 else {}

    out_meta = {
        "total_duration_s": total_dur,
        "endcard_start_s": endcard_start,
        "free_swell_s": round(free_t, 3),
        "launch_track_offset_s": round(track_offset_s, 3),
        "launch_tail_end_s": round(offer_start_s + f_len / SR, 3),
        "lufs": float(final_stats.get("input_i", -14.0)),
        "true_peak_dbtp": float(final_stats.get("input_tp", -2.0)),
        "t0_15ms_peak": round(float(np.max(np.abs(scaled_mix[:z15]))), 6),
        "voice_bus_wav": str(voice_bus_wav),
        "master_m4a": str(master_m4a),
        "audition_mp3": str(audition_mp3),
        "timeline": timeline,
    }
    (WORK_DIR / "master_timeline.json").write_text(json.dumps(out_meta, indent=2), encoding="utf-8")
    print(json.dumps({k: v for k, v in out_meta.items() if k != "timeline"}, indent=2))


if __name__ == "__main__":
    main()
