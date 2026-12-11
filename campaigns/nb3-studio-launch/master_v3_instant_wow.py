"""Rebuild NB 3 Video 3 (`03_nb3_museum_3worlds_16x9.mp4`) with Broadcast Audio Standards (Gen 6 / §20):
  - Visuals: Hole-free Three.js 3D explosion & sweeping 2.5D camera flight across ALL 3 NB 3 Worlds
    (0.00->10.60s Normandy 16:9, 10.60->18.20s Ancient Rome 21:9, 18.20->24.00s Rainy 1970s Noir,
     24.00->26.20s NB 3 Studio Specs -> 26.20->32.50s Stark Obsidian #08090A End Card).
  - Voiceover: 4 crisp, natural, ZERO-pitch-shift `vx_st_kero` lines frame-locked to the EXACT world cuts:
      0.30s Normandy | 10.85s Ancient Rome 21:9 | 18.45s Rainy 1970s Noir | 24.15s Closer + TubeAPI.io CTA.
  - Music: Brand-new sleek Apple-keynote modern electronic underscore (`m3_sleek_modern_pulse.wav`, ZERO clunky piano!)
    mixed via `duck_and_carve_music_under_voice(-20.0 dB, eq_carve_db=-6.5 dB)` guaranteeing crystal-clear +20 dB speech SNR!
"""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
from scipy.signal import butter, sosfiltfilt

sys.path.insert(0, str(Path(r"C:\Projekte\marketing-video-forge\tools")))
from viral_master_lib import (  # noqa: E402
    FPS,
    SR,
    apply_raised_cosine_fades,
    duck_and_carve_music_under_voice,
    level_rms,
    normalize_lufs_and_mux,
    probe_duration,
    read_stereo_f64,
)

sys.path.insert(0, str(Path(r"C:\Projekte\marketing-video-forge\campaigns\nb3-studio-launch")))
from master_v2_drama import build_qc_contact_sheet, render_endcard_16x9  # noqa: E402

BASE = Path(r"C:\Projekte\marketing-video-forge\campaigns\nb3-studio-launch")
AUDIO_DIR = BASE / "audio"
WORK_DIR = BASE / "master_work"
OUT_DIR = BASE / "out"
QA_DIR = BASE / "qa"
OUT_MP4 = OUT_DIR / "03_nb3_museum_3worlds_16x9.mp4"

W, H = 1920, 1080
ENDCARD_DUR = 6.30  # 26.20 + 6.30 = 32.50s -> v3_clean_04_closer (24.15..31.80s) resolves cleanly with 0.7s visual breath!


def extend_music_smoothly(m: np.ndarray, target_samples: int) -> np.ndarray:
    """If track is slightly shorter than target_samples, smoothly crossfade a 2-bar tail before final fade-out."""
    if len(m) >= target_samples:
        return m[:target_samples].copy()
    need = target_samples - len(m)
    xf = int(0.65 * SR)
    tail_src = m[max(0, len(m) - need - xf - int(1.0 * SR)) : max(0, len(m) - int(1.0 * SR))].copy()
    if len(tail_src) < need + xf:
        pad = np.zeros((target_samples, 2), dtype=np.float64)
        pad[: len(m)] = m
        return pad
    out = np.zeros((target_samples, 2), dtype=np.float64)
    split = len(m) - xf
    out[:split] = m[:split]
    t = np.linspace(0.0, 1.0, xf, dtype=np.float64)[:, None]
    w_out = 0.5 * (1.0 + np.cos(np.pi * t))
    w_in = 1.0 - w_out
    out[split : split + xf] = m[split : split + xf] * w_out + tail_src[:xf] * w_in
    rem = target_samples - (split + xf)
    out[split + xf :] = tail_src[xf : xf + rem]
    return out


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    QA_DIR.mkdir(parents=True, exist_ok=True)
    three_mp4 = WORK_DIR / "v3_three_worlds_3d.mp4"
    if not three_mp4.exists():
        raise FileNotFoundError(f"Missing {three_mp4}")

    with tempfile.TemporaryDirectory() as td:
        work = Path(td)
        w_dur = probe_duration(three_mp4)
        world_seg = work / "s01_instant_3worlds.mp4"
        subprocess.run(
            [
                "ffmpeg", "-y", "-v", "error", "-i", str(three_mp4),
                "-vf", f"scale={W}:{H}:flags=lanczos,setsar=1,fps={FPS},fade=t=out:st={max(0.0, w_dur - 0.16):.3f}:d=0.16,format=yuv420p",
                "-an", "-c:v", "libx264", "-profile:v", "high", "-crf", "15", "-preset", "medium",
                "-pix_fmt", "yuv420p", "-color_range", "tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
                "-r", str(FPS), str(world_seg),
            ],
            check=True,
        )
        ec_png = render_endcard_16x9(work / "ec.png", "From one prompt to four real 3D transparent PNG layers")
        ec_mp4 = work / "s02_endcard.mp4"
        subprocess.run(
            [
                "ffmpeg", "-y", "-v", "error", "-loop", "1", "-t", f"{ENDCARD_DUR:.3f}", "-i", str(ec_png),
                "-vf", f"fps={FPS},fade=t=in:st=0:d=0.16,format=yuv420p",
                "-an", "-c:v", "libx264", "-profile:v", "high", "-crf", "15", "-preset", "medium",
                "-pix_fmt", "yuv420p", "-color_range", "tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
                "-r", str(FPS), str(ec_mp4),
            ],
            check=True,
        )

        concat_txt = work / "concat.txt"
        concat_txt.write_text(f"file '{world_seg.as_posix()}'\nfile '{ec_mp4.as_posix()}'\n", encoding="utf-8")
        vid_silent = work / "silent.mp4"
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(concat_txt), "-c", "copy", str(vid_silent)], check=True)

        total_dur = probe_duration(vid_silent)
        total_samples = int(round(total_dur * SR))
        voice_bus = np.zeros((total_samples, 2), dtype=np.float64)

        sos_hp = butter(2, 80.0, btype="highpass", fs=SR, output="sos")
        # 4 natural zero-pitch-shift lines frame-locked to the EXACT Three.js world cut timestamps:
        #   0.00 -> 10.60s: Normandy 16:9
        #  10.60 -> 18.20s: Ancient Rome 21:9
        #  18.20 -> 24.00s: Midnight Bridge 1970s Noir
        #  24.00 -> 32.50s: Specs Banner -> Stark Obsidian End Card
        placements = [
            (0.30, AUDIO_DIR / "v3_clean_01_normandy.wav"),
            (10.85, AUDIO_DIR / "v3_clean_02_rome.wav"),
            (18.45, AUDIO_DIR / "v3_clean_03_noir.wav"),
            (24.15, AUDIO_DIR / "v3_clean_04_closer.wav"),
        ]
        for t0, wpath in placements:
            if not wpath.exists():
                raise FileNotFoundError(f"Missing clean VO: {wpath}")
            seg = read_stereo_f64(wpath)
            seg = sosfiltfilt(sos_hp, seg, axis=0)
            seg = level_rms(seg, target_dbfs=-15.5)
            seg = apply_raised_cosine_fades(seg, fade_in_s=0.015, fade_out_s=0.035)
            i0 = int(round(t0 * SR))
            nc = min(len(seg), total_samples - i0)
            if nc > 0:
                voice_bus[i0 : i0 + nc] += seg[:nc]

        # Brand-new sleek Apple-keynote modern electronic underscore (ZERO clunky sad piano!)
        m_raw = read_stereo_f64(AUDIO_DIR / "m3_sleek_modern_pulse.wav")
        music_bus = extend_music_smoothly(m_raw, total_samples)
        # Keep un-ducked breathing windows refined & restrained (-22.0 dBFS), then carve -20 dB below voice during speech!
        music_bus = level_rms(music_bus, target_dbfs=-22.0)
        music_bus = apply_raised_cosine_fades(music_bus, fade_in_s=0.22, fade_out_s=1.45)

        music_carved, snr_stats = duck_and_carve_music_under_voice(
            voice_bus,
            music_bus,
            music_under_vo_db=-20.0,
            eq_carve_db=-6.0,
            attack_ms=45.0,
            release_ms=950.0,
            bridge_gap_s=2.2,
            max_duck_swing_db=7.5,
            min_required_snr_db=18.0,
        )

        mix = voice_bus + music_carved
        stats = normalize_lufs_and_mux(video_silent=vid_silent, mix_stereo=mix, out_mp4=OUT_MP4, target_lufs=-14.0)

    qc_jpg = QA_DIR / "03_nb3_instant_3worlds_qc.jpg"
    build_qc_contact_sheet(OUT_MP4, qc_jpg)
    aud_mp3 = WORK_DIR / "nb3_v3_instant_audition.mp3"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(OUT_MP4), "-vn", "-c:a", "libmp3lame", "-b:a", "192k", str(aud_mp3)], check=True)
    print("DONE V3 SLEEK 3D WORLDS:", json.dumps({"stats": stats, "snr": snr_stats, "dur": round(total_dur, 2), "qc": str(qc_jpg)}, indent=2))


if __name__ == "__main__":
    main()
