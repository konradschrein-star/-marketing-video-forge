"""Master 16:9 (1920x1080 @ 30fps) Broadcast Assembly for Video B2: 'The 50-Client-Video Agency Crisis' (TubeAPI Footage Analysis).

Grounded 35mm Nordic agency bullpen drama (~52.5s):
  - @Julian (stressed agency founder whose client paused retainer over garbled captions & a hand glitch) vs
    @Clara (razor-sharp Head of Ops who wired TubeAPI Footage Analysis into the pipeline)
  - Clara opens her silver MacBook lid at 7.65s -> cuts straight to 5.0s TubeAPI Batch Publish Gate cutaway
    (`fa_v2_batch_cutaway.mp4`) auto-blocking the 2 defective Shorts before publish -> Clara closes her laptop lid at the closer
  - ZERO weird/random music: pure Demucs-isolated crisp dialogue + subtle quiet agency office room air + tactile batch UI ticks
  - Pure white Montserrat ExtraBold thick-outlined subtitles (ZERO yellow, ZERO trailing dots)
  - Stark obsidian #08090A FOOTAGE ANALYSIS end card with TubeAPI Slate Blue glow
  - Broadcast L0 audio mastering (-14.0 LUFS, TP <= -1.0 dBTP, t0_15ms_peak == 0.0, TV-range yuv420p, +faststart)
"""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any

import numpy as np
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

sys.path.insert(0, str(Path(r"C:\Projekte\marketing-video-forge\campaigns\tubeapi-song-gen")))
from master_sg_v2_drama import (  # noqa: E402
    ShotSpec,
    SubCue,
    build_qc_sheet,
    build_room_air,
    render_endcard,
    render_shot,
)

BASE = Path(r"C:\Projekte\marketing-video-forge\campaigns\tubeapi-footage-analysis")
CLIPS_DIR = BASE / "omni_clips"
VOCALS_DIR = BASE / "omni_vocals"
WORK_DIR = BASE / "master_work"
OUT_DIR = BASE / "out"
QA_DIR = BASE / "qa"
OUT_MP4 = OUT_DIR / "02_tubeapi_footage_analysis_drama_16x9.mp4"

W = 1920
H = 1080
ENDCARD_DUR = 3.40

SHOTS: tuple[ShotSpec, ...] = (
    ShotSpec(
        shot_id="s01_julian_crisis",
        src_path=CLIPS_DIR / "fa01_julian_crisis.mp4",
        clip_name="fa01_julian_crisis",
        src_in=0.00,
        src_out=7.15,
        vf_prefix=f"scale={W}:{H}:flags=lanczos",
        kind="spoken",
        cues=(
            SubCue(0.04, 2.62, "Clara, the client just\npaused our retainer"),
            SubCue(2.68, 4.92, "Two of the 40 Shorts\nwe shipped last night"),
            SubCue(4.92, 6.88, "had garbled captions\nand a hand glitch"),
        ),
    ),
    ShotSpec(
        shot_id="s02_clara_wired",
        src_path=CLIPS_DIR / "fa02_clara_wired.mp4",
        clip_name="fa02_clara_wired",
        src_in=0.00,
        src_out=7.90,
        vf_prefix=f"scale={W}:{H}:flags=lanczos",
        kind="spoken",
        cues=(
            SubCue(0.04, 3.76, "Nobody can watch 50 AI exports\nframe by frame at midnight"),
            SubCue(4.32, 7.78, "I wired TubeAPI Footage Analysis\ninto our pipeline this morning"),
        ),
    ),
    ShotSpec(
        shot_id="s03_julian_skeptic",
        src_path=CLIPS_DIR / "fa03_julian_skeptic.mp4",
        clip_name="fa03_julian_skeptic",
        src_in=0.00,
        src_out=6.10,
        vf_prefix=f"scale={W}:{H}:flags=lanczos",
        kind="spoken",
        cues=(
            SubCue(0.04, 2.34, "Another generic AI\nsummary box?"),
            SubCue(2.62, 5.74, "I do not need a polite paragraph\ntelling me the lighting looks nice"),
        ),
    ),
    ShotSpec(
        shot_id="s04_clara_checks",
        src_path=CLIPS_DIR / "fa04_clara_checks.mp4",
        clip_name="fa04_clara_checks",
        src_in=0.00,
        src_out=7.96,
        vf_prefix=f"scale={W}:{H}:flags=lanczos",
        kind="spoken",
        cues=(
            SubCue(0.04, 2.60, "It scores every clip\non six hard checks"),
            SubCue(2.84, 4.96, "pins every glitch\nto the exact second"),
            SubCue(5.18, 7.56, "and auto-rejects slop\nbefore anything ships"),
        ),
    ),
    ShotSpec(
        shot_id="s05_batch_cutaway",
        src_path=WORK_DIR / "fa_v2_batch_cutaway.mp4",
        clip_name="fa_v2_batch_cutaway",
        src_in=0.00,
        src_out=5.00,
        vf_prefix=f"scale={W}:{H}:flags=lanczos",
        kind="batch_cutaway",
        cues=(),
    ),
    ShotSpec(
        shot_id="s06_julian_floored",
        src_path=CLIPS_DIR / "fa05_julian_floored.mp4",
        clip_name="fa05_julian_floored",
        src_in=0.00,
        src_out=6.95,
        vf_prefix=f"scale={W}:{H}:flags=lanczos",
        kind="spoken",
        cues=(
            SubCue(0.04, 2.82, "Wait, it screens 50 videos\nin one batch?"),
            SubCue(3.12, 6.36, "Even lip-sync drift, bad captions,\nand weak 3-second hooks?"),
        ),
    ),
    ShotSpec(
        shot_id="s07_clara_closer",
        src_path=CLIPS_DIR / "fa06_clara_closer.mp4",
        clip_name="fa06_clara_closer",
        src_in=0.00,
        src_out=8.00,
        vf_prefix=f"scale={W}:{H}:flags=lanczos",
        kind="spoken",
        cues=(
            SubCue(0.04, 2.30, "Six cents a minute\non Fast Screen"),
            SubCue(2.30, 4.72, "or included in our\nTubeAPI plan"),
            SubCue(4.84, 7.90, "And every new account gets\none free review to test it"),
        ),
    ),
)


def build_batch_cutaway_foley(duration_s: float) -> np.ndarray:
    """Clean, tactile executive UI micro-ticks as 50 clips screen + two subtle clean flag pings + soft confirm tone."""
    n = int(round(duration_s * SR))
    out = np.zeros((n, 2), dtype=np.float64)
    rng = np.random.default_rng(314)

    # Subtle rapid mechanical scan ticks (0.15 -> 2.35s)
    for t_tk in np.linspace(0.18, 2.25, 16):
        i0 = int(round(float(t_tk) * SR))
        tn = int(0.014 * SR)
        tt = np.arange(tn) / SR
        tk = (np.sin(2 * np.pi * 2400 * tt) * np.exp(-tt * 420) * 0.45 + rng.standard_normal(tn) * np.exp(-tt * 650) * 0.14) * 0.085
        if i0 + tn < n:
            out[i0 : i0 + tn, 0] += tk
            out[i0 : i0 + tn, 1] += tk

    # Two subtle muted amber flag tones on SHORT #19 (1.18s) & SHORT #37 (2.08s)
    for t_fl in (1.18, 2.08):
        i0 = int(round(t_fl * SR))
        tn = int(0.14 * SR)
        tt = np.arange(tn) / SR
        ping = (np.sin(2 * np.pi * 520 * tt) * 0.6 + np.sin(2 * np.pi * 780 * tt) * 0.25) * np.exp(-tt * 22) * 0.16
        if i0 + tn < n:
            out[i0 : i0 + tn, 0] += ping
            out[i0 : i0 + tn, 1] += ping

    # Soft harmonic confirmation chime when 48 Clean Clips Approved appears (2.98s)
    i0 = int(round(2.98 * SR))
    tn = int(0.42 * SR)
    tt = np.arange(tn) / SR
    chime = (
        np.sin(2 * np.pi * 587.33 * tt) * 0.45
        + np.sin(2 * np.pi * 880.0 * tt) * 0.35
        + np.sin(2 * np.pi * 1174.66 * tt) * 0.20
    ) * np.exp(-tt * 8.5) * (1.0 - np.exp(-tt * 140.0)) * 0.14
    if i0 + tn < n:
        out[i0 : i0 + tn, 0] += chime
        out[i0 : i0 + tn, 1] += chime

    return apply_raised_cosine_fades(out, fade_in_s=0.025, fade_out_s=0.045)


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    QA_DIR.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory() as td:
        work = Path(td)
        segs: list[Path] = []
        rows: list[dict[str, Any]] = []
        cursor = 0.0

        for idx, shot in enumerate(SHOTS):
            sp, dur = render_shot(shot, work, is_last=(idx == len(SHOTS) - 1))
            segs.append(sp)
            rows.append({"shot_id": shot.shot_id, "clip": shot.clip_name, "kind": shot.kind, "tl_start": round(cursor, 4), "dur": round(dur, 4)})
            cursor += dur

        dlg_end = cursor
        ec_png = render_endcard(
            work / "ec.png",
            "PUBLISH GATE  ·  REVIEW CHAT  ·  50-VIDEO BATCH QC",
            "FOOTAGE ANALYSIS",
            "See what your video does before you publish",
            "tubeapi.io",
            "1 free review on sign-up  ·  Included in monthly plans",
        )
        ec_mp4 = work / "s99_endcard.mp4"
        subprocess.run(
            [
                "ffmpeg", "-y", "-v", "error", "-loop", "1", "-t", f"{ENDCARD_DUR:.3f}", "-i", str(ec_png),
                "-vf", f"fps={FPS},fade=t=in:st=0:d=0.16,format=yuv420p", "-an",
                "-c:v", "libx264", "-profile:v", "high", "-crf", "15", "-preset", "medium",
                "-pix_fmt", "yuv420p", "-color_range", "tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
                "-r", str(FPS), str(ec_mp4),
            ],
            check=True,
        )
        segs.append(ec_mp4)
        total_dur = cursor + probe_duration(ec_mp4)

        concat_txt = work / "concat.txt"
        concat_txt.write_text("\n".join(f"file '{p.as_posix()}'" for p in segs), encoding="utf-8")
        vid_silent = work / "silent.mp4"
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(concat_txt), "-c", "copy", str(vid_silent)], check=True)

        total_samples = int(round(total_dur * SR))
        mix = np.zeros((total_samples, 2), dtype=np.float64)
        air = build_room_air(dlg_end, seed=512)
        mix[: min(len(air), total_samples)] += air[: min(len(air), total_samples)]

        sos_hp = butter(2, 80.0, btype="highpass", fs=SR, output="sos")
        for shot, row in zip(SHOTS, rows):
            dst0 = int(round(row["tl_start"] * SR))
            dst_n = int(round(row["dur"] * SR))
            if shot.kind == "spoken":
                voc = read_stereo_f64(VOCALS_DIR / f"{shot.clip_name}_vocals.wav")
                s0 = int(round(shot.src_in * SR))
                seg = voc[s0 : min(len(voc), s0 + dst_n)].copy()
                seg = sosfiltfilt(sos_hp, seg, axis=0)
                seg = level_rms(seg, target_dbfs=-16.5)
                seg = apply_raised_cosine_fades(seg, fade_in_s=0.018, fade_out_s=0.028)
            else:
                seg = build_batch_cutaway_foley(row["dur"])
            nc = min(len(seg), total_samples - dst0)
            if nc > 0:
                mix[dst0 : dst0 + nc] += seg[:nc]

        stats = normalize_lufs_and_mux(video_silent=vid_silent, mix_stereo=mix, out_mp4=OUT_MP4, target_lufs=-14.0)

    qc_jpg = QA_DIR / "02_tubeapi_footage_analysis_drama_qc.jpg"
    build_qc_sheet(OUT_MP4, qc_jpg)
    print("DONE FOOTAGE ANALYSIS DRAMA V2:", json.dumps({"stats": stats, "qc": str(qc_jpg), "dur": round(total_dur, 2)}, indent=2))


if __name__ == "__main__":
    main()
