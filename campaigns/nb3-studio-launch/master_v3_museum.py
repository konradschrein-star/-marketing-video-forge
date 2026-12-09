"""Master 16:9 (1920x1080 @ 30fps) Broadcast Assembly for Video 3: 'Flat Images Belong in a Museum' (NB 3 Studio).

Viral 1-of-1 Wes Anderson / A24 Curator -> Three 3D Worlds Showcase (~45.2s):
  - ACT 1 (0.00 -> 7.80s): @Arthur deadpan British art gallery curator in sunlit travertine museum (pure crisp Demucs dialogue + subtle gallery room air, pure white Montserrat ExtraBold subtitles, ZERO music yet)
  - ACT 2 (7.80 -> 34.00s): Seamless Three.js 3D flight across THREE REAL NB 3 + 4-layer RGBA worlds:
      * World 01: Normandy at Storm-Lit Dusk (16:9 Native 4K, 4-layer isometric split -> 2.5D Spitfire flight)
      * World 02: Ancient Rome (21:9 Native Ultra-Wide Cinemascope 4-layer split -> 21:9 flight past centurion)
      * World 03: Midnight Bridge (1970s Rainy Noir 2.5D flight) -> NB 3 STUDIO specs plate ($0.0035)
    Scored with live TubeAPI Voice (`vx_en_oliver` phrases frame-locked to every world cut!) +
    100% RAW UNTOUCHED live TubeAPI Music (`m3_museum_cinematic.wav`: felt piano blooming into orchestral swell, smoothly sidechain-ducked under Oliver's phrases!)
  - ACT 3 (34.00 -> 41.90s): Cut back to @Arthur adjusting his tortoiseshell glasses in quiet sunlit gallery as orchestral swell resolves gently out -> deadpan closer punchline
  - ACT 4 (41.90 -> 45.20s): Stark obsidian #08090A NB 3 Studio end card (ZERO trailing dots)
  - Broadcast L0 audio mastering (-14.0 LUFS, TP <= -1.0 dBTP, t0_15ms_peak == 0.0, +faststart)
"""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image, ImageDraw
from scipy.signal import butter, sosfiltfilt

sys.path.insert(0, str(Path(r"C:\Projekte\marketing-video-forge\tools")))
from viral_master_lib import (  # noqa: E402
    FPS,
    SR,
    apply_raised_cosine_fades,
    level_rms,
    normalize_lufs_and_mux,
    probe_duration,
    read_stereo_f64,
)

# Reuse exact pure-white subtitle & obsidian endcard renderers from Video 2 for 100% campaign brand consistency
sys.path.insert(0, str(Path(r"C:\Projekte\marketing-video-forge\campaigns\nb3-studio-launch")))
from master_v2_drama import (  # noqa: E402
    SubCue,
    build_qc_contact_sheet,
    render_endcard_16x9,
    render_white_subtitle_png,
)

BASE = Path(r"C:\Projekte\marketing-video-forge\campaigns\nb3-studio-launch")
CLIPS_DIR = BASE / "omni_clips"
VOCALS_DIR = BASE / "omni_vocals"
AUDIO_DIR = BASE / "audio"
WORK_DIR = BASE / "master_work"
OUT_DIR = BASE / "out"
QA_DIR = BASE / "qa"
OUT_MP4 = OUT_DIR / "03_nb3_museum_3worlds_16x9.mp4"

W = 1920
H = 1080
ENDCARD_DUR = 3.30

OPENER_CUES: tuple[SubCue, ...] = (
    SubCue(0.04, 3.92, "Every image generator on the internet\nhands you a flat wall"),
    SubCue(4.24, 5.68, "One sheet of pixels"),
    SubCue(5.88, 7.64, "Dead on arrival"),
)

CLOSER_CUES: tuple[SubCue, ...] = (
    SubCue(0.04, 2.58, "Flat images belong in a museum"),
    SubCue(2.96, 4.22, "Not on your timeline"),
    SubCue(4.62, 7.72, "NB 3 Studio, live on TubeAPI"),
)


def render_captioned_clip(
    src_mp4: Path,
    src_in: float,
    src_out: float,
    cues: tuple[SubCue, ...],
    out_seg: Path,
    work_dir: Path,
    prefix: str,
    fade_in_s: float = 0.0,
    fade_out_s: float = 0.0,
) -> tuple[Path, float]:
    dur = round(src_out - src_in, 4)
    cmd: list[str] = [
        "ffmpeg", "-y", "-v", "error",
        "-ss", f"{src_in:.4f}",
        "-t", f"{dur:.4f}",
        "-i", str(src_mp4),
    ]
    for idx, cue in enumerate(cues):
        png = work_dir / f"{prefix}_sub_{idx:02d}.png"
        render_white_subtitle_png(cue.text, png)
        cmd.extend(["-loop", "1", "-t", f"{dur:.4f}", "-i", str(png)])

    fc: list[str] = [f"[0:v]scale={W}:{H}:flags=lanczos,setsar=1,fps={FPS},format=rgba[base]"]
    prev = "base"
    for idx, cue in enumerate(cues):
        nxt = f"v{idx}"
        fc.append(
            f"[{prev}][{idx + 1}:v]overlay=0:0:shortest=1:enable='between(t,{cue.rel_start:.3f},{cue.rel_end:.3f})'[{nxt}]"
        )
        prev = nxt

    tail_filters: list[str] = []
    if fade_in_s > 0.0:
        tail_filters.append(f"fade=t=in:st=0:d={fade_in_s:.3f}")
    if fade_out_s > 0.0:
        st = max(0.0, dur - fade_out_s)
        tail_filters.append(f"fade=t=out:st={st:.3f}:d={fade_out_s:.3f}")
    tail_filters.append("format=yuv420p")
    fc.append(f"[{prev}]{','.join(tail_filters)}[vout]")

    cmd.extend([
        "-filter_complex", ";".join(fc),
        "-map", "[vout]",
        "-an",
        "-c:v", "libx264", "-profile:v", "high", "-crf", "15", "-preset", "medium", "-tune", "film",
        "-r", str(FPS),
        str(out_seg),
    ])
    subprocess.run(cmd, check=True)
    return out_seg, probe_duration(out_seg)


def render_worlds_segment(src_mp4: Path, out_seg: Path) -> tuple[Path, float]:
    """Re-encode Three.js 3-worlds showcase cleanly at exact matching h264 High CRF 15 + brief 120ms fades."""
    dur = probe_duration(src_mp4)
    st_out = max(0.0, dur - 0.14)
    subprocess.run(
        [
            "ffmpeg", "-y", "-v", "error",
            "-i", str(src_mp4),
            "-vf", f"scale={W}:{H}:flags=lanczos,setsar=1,fps={FPS},fade=t=in:st=0:d=0.14,fade=t=out:st={st_out:.3f}:d=0.14,format=yuv420p",
            "-an",
            "-c:v", "libx264", "-profile:v", "high", "-crf", "15", "-preset", "medium",
            "-r", str(FPS),
            str(out_seg),
        ],
        check=True,
    )
    return out_seg, probe_duration(out_seg)


def render_endcard_video(work_dir: Path) -> tuple[Path, float]:
    png = work_dir / "endcard_v3.png"
    render_endcard_16x9(png, "Generate, edit, and split any world into 3D layers")
    out_seg = work_dir / "s99_endcard.mp4"
    subprocess.run(
        [
            "ffmpeg", "-y", "-v", "error",
            "-loop", "1", "-t", f"{ENDCARD_DUR:.3f}", "-i", str(png),
            "-vf", f"fps={FPS},fade=t=in:st=0:d=0.16,format=yuv420p",
            "-an",
            "-c:v", "libx264", "-profile:v", "high", "-crf", "15", "-preset", "medium",
            "-r", str(FPS),
            str(out_seg),
        ],
        check=True,
    )
    return out_seg, probe_duration(out_seg)


def build_gallery_room_air(duration_s: float, seed: int) -> np.ndarray:
    """Ultra-clean sunlit travertine gallery air tone (-47.5 dBFS) so Arthur's shots feel physically grounded."""
    rng = np.random.default_rng(seed)
    n = int(round(duration_s * SR))
    white = rng.standard_normal((n, 2))
    sos = butter(2, [90.0, 2200.0], btype="bandpass", fs=SR, output="sos")
    bed = sosfiltfilt(sos, white, axis=0)
    mid = 0.5 * (bed[:, 0] + bed[:, 1])
    bed[:, 0] = 0.70 * mid + 0.30 * bed[:, 0]
    bed[:, 1] = 0.70 * mid + 0.30 * bed[:, 1]
    cur = float(np.sqrt(np.mean(bed**2))) or 1.0
    bed *= (10.0 ** (-47.5 / 20.0)) / cur
    return apply_raised_cosine_fades(bed, fade_in_s=0.045, fade_out_s=0.140)


def slice_voice_phrase(wav_path: Path, t0: float, t1: float, target_dbfs: float = -16.2) -> np.ndarray:
    """Slice an exact clean phrase from a live TubeAPI Voice WAV with 80Hz HPF and smooth micro-fades."""
    arr = read_stereo_f64(wav_path)
    s0 = max(0, int(round(t0 * SR)))
    s1 = min(len(arr), int(round(t1 * SR)))
    seg = arr[s0:s1].copy()
    sos_hp = butter(2, 80.0, btype="highpass", fs=SR, output="sos")
    seg = sosfiltfilt(sos_hp, seg, axis=0)
    seg = level_rms(seg, target_dbfs=target_dbfs)
    return apply_raised_cosine_fades(seg, fade_in_s=0.015, fade_out_s=0.032)


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    QA_DIR.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory() as td:
        work = Path(td)

        # 1. Render visual segments
        op_seg, op_dur = render_captioned_clip(
            CLIPS_DIR / "m01_arthur_opener.mp4",
            src_in=0.00,
            src_out=7.82,
            cues=OPENER_CUES,
            out_seg=work / "s01_arthur_opener.mp4",
            work_dir=work,
            prefix="m01",
            fade_out_s=0.14,
        )
        w3_seg, w3_dur = render_worlds_segment(
            WORK_DIR / "v3_three_worlds_3d.mp4",
            work / "s02_three_worlds.mp4",
        )
        cl_seg, cl_dur = render_captioned_clip(
            CLIPS_DIR / "m02_arthur_closer.mp4",
            src_in=0.00,
            src_out=7.90,
            cues=CLOSER_CUES,
            out_seg=work / "s03_arthur_closer.mp4",
            work_dir=work,
            prefix="m02",
            fade_in_s=0.14,
            fade_out_s=0.16,
        )
        ec_seg, ec_dur = render_endcard_video(work)

        t_worlds_start = op_dur
        t_closer_start = op_dur + w3_dur
        t_ec_start = op_dur + w3_dur + cl_dur
        total_dur = t_ec_start + ec_dur

        concat_txt = work / "concat.txt"
        concat_txt.write_text(
            "\n".join(f"file '{p.as_posix()}'" for p in (op_seg, w3_seg, cl_seg, ec_seg)),
            encoding="utf-8",
        )
        video_silent = work / "video_silent.mp4"
        subprocess.run(
            ["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(concat_txt), "-c", "copy", str(video_silent)],
            check=True,
        )

        # 2. Build Broadcast Stereo Audio Mix
        total_samples = int(round(total_dur * SR))
        voice_bus = np.zeros((total_samples, 2), dtype=np.float64)
        music_bus = np.zeros((total_samples, 2), dtype=np.float64)
        air_bus = np.zeros((total_samples, 2), dtype=np.float64)

        # Subtle museum gallery air under Arthur opener & closer
        air_op = build_gallery_room_air(op_dur + 0.10, seed=101)
        air_bus[: min(len(air_op), total_samples)] += air_op[: min(len(air_op), total_samples)]
        air_cl = build_gallery_room_air(cl_dur + 0.05, seed=202)
        c0 = int(round(t_closer_start * SR))
        nc = min(len(air_cl), total_samples - c0)
        if nc > 0:
            air_bus[c0 : c0 + nc] += air_cl[:nc]

        # Arthur Opener (Demucs isolated dialogue)
        arthur1 = slice_voice_phrase(VOCALS_DIR / "m01_arthur_opener_vocals.wav", 0.00, op_dur, target_dbfs=-16.5)
        voice_bus[: min(len(arthur1), total_samples)] += arthur1[: min(len(arthur1), total_samples)]

        # Arthur Closer (Demucs isolated dialogue)
        arthur2 = slice_voice_phrase(VOCALS_DIR / "m02_arthur_closer_vocals.wav", 0.00, cl_dur, target_dbfs=-16.5)
        n2 = min(len(arthur2), total_samples - c0)
        if n2 > 0:
            voice_bus[c0 : c0 + n2] += arthur2[:n2]

        # Oliver (live TubeAPI Voice vx_en_oliver) phrases FRAME-LOCKED to each Three.js 3D world cut!
        v3_depth = AUDIO_DIR / "v3_01_depth.wav"
        v3_worlds = AUDIO_DIR / "v3_02_worlds.wav"
        v3_specs = AUDIO_DIR / "v3_03_specs.wav"

        oliver_placements: list[tuple[float, Path, float, float, str]] = [
            # (rel_start_inside_worlds_s, wav, src_t0, src_t1, label)
            (0.18, v3_depth, 0.00, 3.18, "Watch what happens when an image actually has depth"),
            (4.25, v3_worlds, 0.00, 2.60, "Normandy at storm-lit dusk"),
            (7.25, v3_specs, 8.65, 11.45, "Split natively into four transparent layers"),
            (10.95, v3_worlds, 2.66, 5.42, "Ancient Rome in 21 by 9"),
            (14.12, v3_specs, 2.24, 5.76, "Each one started as a single NB 3 prompt"),
            (18.52, v3_worlds, 5.60, 8.40, "Rain-soaked 1970s noir"),
            (21.55, v3_specs, 5.96, 8.08, "edited with up to 14 references"),
            (23.95, v3_specs, 11.72, 13.74, "Three tenths of a cent an image"),
        ]

        # Track voice intervals for buttery smooth sidechain music ducking
        duck_intervals: list[tuple[float, float]] = []
        for rel_t, wpath, st0, st1, _lbl in oliver_placements:
            phr = slice_voice_phrase(wpath, st0, st1, target_dbfs=-16.0)
            abs_t = t_worlds_start + rel_t
            idx0 = int(round(abs_t * SR))
            ncp = min(len(phr), total_samples - idx0)
            if ncp > 0:
                voice_bus[idx0 : idx0 + ncp] += phr[:ncp]
                duck_intervals.append((abs_t, abs_t + ncp / SR))

        # 100% RAW UNTOUCHED live TubeAPI Music (`m3_museum_cinematic.wav`, 30.72s):
        # Starts softly at t_worlds_start - 0.15s (delicate felt piano -> orchestral swell across Rome & Noir),
        # resolves gracefully over 1.35s into Arthur's museum closer so his punchline lands in quiet gallery authority!
        music_raw = read_stereo_f64(AUDIO_DIR / "m3_museum_cinematic.wav")
        # Normalize base music bed to -16.5 dBFS RMS before musical ducking envelope
        music_raw = level_rms(music_raw, target_dbfs=-16.5)

        m_start_s = max(0.0, t_worlds_start - 0.15)
        m_end_s = min(total_dur, t_closer_start + 1.35)
        m_len_s = m_end_s - m_start_s
        m_samples = min(len(music_raw), int(round(m_len_s * SR)))
        m_seg = music_raw[:m_samples].copy()
        # Smooth piano entry (0.55s) and graceful orchestral resolution fade-out (1.35s) under Arthur's glasses beat
        m_seg = apply_raised_cosine_fades(m_seg, fade_in_s=0.55, fade_out_s=1.35)

        m0 = int(round(m_start_s * SR))
        nm = min(len(m_seg), total_samples - m0)
        if nm > 0:
            music_bus[m0 : m0 + nm] += m_seg[:nm]

        # Build smooth sidechain ducking envelope: 1.0 in pure cinematic breaths, 0.42 (-7.5 dB) under Oliver VO
        duck_env = np.ones(total_samples, dtype=np.float64)
        for a, b in duck_intervals:
            ia = max(0, int(round((a - 0.08) * SR)))
            ib = min(total_samples, int(round((b + 0.12) * SR)))
            duck_env[ia:ib] = 0.42
        # Smooth with 140ms boxcar moving average twice (zero clicks, lush cinema ducking!)
        k = int(0.14 * SR)
        kernel = np.ones(k, dtype=np.float64) / float(k)
        duck_env = np.convolve(duck_env, kernel, mode="same")
        duck_env = np.convolve(duck_env, kernel, mode="same")
        music_bus *= duck_env[:, None]

        # Final clean stereo sum
        mix = air_bus + music_bus + voice_bus

        stats = normalize_lufs_and_mux(
            video_silent=video_silent,
            mix_stereo=mix,
            out_mp4=OUT_MP4,
            target_lufs=-14.0,
        )

    qc_jpg = QA_DIR / "03_nb3_museum_3worlds_qc.jpg"
    build_qc_contact_sheet(OUT_MP4, qc_jpg)

    manifest = {
        "title": "Flat Images Belong in a Museum — NB 3 Studio",
        "output": str(OUT_MP4),
        "qc_sheet": str(qc_jpg),
        "resolution": f"{W}x{H}",
        "fps": FPS,
        "audio_stats": stats,
        "sections": {
            "arthur_opener": {"start": 0.0, "end": round(op_dur, 3)},
            "three_worlds_3d": {"start": round(t_worlds_start, 3), "end": round(t_closer_start, 3)},
            "arthur_closer": {"start": round(t_closer_start, 3), "end": round(t_ec_start, 3)},
            "endcard": {"start": round(t_ec_start, 3), "end": round(total_dur, 3)},
        },
        "total_duration_s": round(total_dur, 3),
    }
    (QA_DIR / "03_nb3_museum_3worlds_manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(json.dumps(manifest, indent=2))


if __name__ == "__main__":
    main()
