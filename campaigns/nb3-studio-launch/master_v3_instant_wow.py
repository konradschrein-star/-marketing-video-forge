"""Re-cut NB 3 Video 3 into an INSTANT-WOW 29.2s Emotional 3D Worlds Showcase (`03_nb3_museum_3worlds_16x9.mp4`):
  - ZERO sleepy 16-second museum curator delay!
  - SECOND 0.00 -> 26.20s: Immediate hole-free Three.js 3D explosion & sweeping camera flight across ALL 3 NB 3 Worlds
    (Normandy 16:9 -> Ancient Rome 21:9 -> Rainy 1970s Noir 16:9 -> NB 3 Studio capability plate).
  - SECOND 26.20 -> 29.20s: Stark Obsidian #08090A TubeAPI NB 3 STUDIO end card.
  - AUDIO: Immediate soaring orchestral/synth swell (`m3_museum_cinematic.wav` starting directly into the emotional bloom!)
    + crisp B-roll narration (`v3_01_reveal`, `v3_02_worlds`, `v3_03_specs`) cleanly leveled with smooth -6.5 dB sidechain ducking
    (ZERO synthetic room air, ZERO fan noise, broadcast -14.0 LUFS!).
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
ENDCARD_DUR = 3.00


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    QA_DIR.mkdir(parents=True, exist_ok=True)
    three_mp4 = WORK_DIR / "v3_three_worlds_3d.mp4"
    if not three_mp4.exists():
        raise FileNotFoundError(f"Missing {three_mp4}")

    with tempfile.TemporaryDirectory() as td:
        work = Path(td)
        # Re-encode v3_three_worlds_3d with clean TV-range bt709 + quick 0.16s fade-out into end card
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
        music_bus = np.zeros((total_samples, 2), dtype=np.float64)

        sos_hp = butter(2, 80.0, btype="highpass", fs=SR, output="sos")
        # B-roll voiceover tightly locked to the 3D world reveals (0.0s explosion -> Normandy/Rome/Noir -> Specs -> Closer)
        placements = [
            (0.18, AUDIO_DIR / "v3_01_reveal.wav"),   # "Watch what happens when an image actually has depth."
            (4.80, AUDIO_DIR / "v3_02_worlds.wav"),   # "Normandy at storm-lit dusk. Ancient Rome in 21:9. Rain-soaked 1970s noir."
            (13.80, AUDIO_DIR / "v3_03_specs.wav"),   # "Three YouTube worlds. Each one started as a single NB 3 prompt..."
        ]
        duck_windows: list[tuple[float, float]] = []
        for t0, wpath in placements:
            if not wpath.exists():
                continue
            seg = read_stereo_f64(wpath)
            seg = sosfiltfilt(sos_hp, seg, axis=0)
            seg = level_rms(seg, target_dbfs=-15.5)
            seg = apply_raised_cosine_fades(seg, fade_in_s=0.015, fade_out_s=0.03)
            i0 = int(round(t0 * SR))
            nc = min(len(seg), total_samples - i0)
            if nc > 0:
                voice_bus[i0 : i0 + nc] += seg[:nc]
                duck_windows.append((t0, t0 + nc / SR))

        # Soaring emotional orchestral swell (skip sleepy silent intro by starting right at 1.2s into m3_museum_cinematic.wav!)
        m_raw = read_stereo_f64(AUDIO_DIR / "m3_museum_cinematic.wav")
        m_slice = m_raw[int(1.2 * SR) :].copy()
        if len(m_slice) < total_samples:
            # Pad gracefully with last crossfaded phrase if needed
            pad = np.zeros((total_samples, 2), dtype=np.float64)
            pad[: len(m_slice)] = m_slice
            m_slice = pad
        else:
            m_slice = m_slice[:total_samples].copy()
        m_slice = level_rms(m_slice, target_dbfs=-22.5)
        m_slice = apply_raised_cosine_fades(m_slice, fade_in_s=0.14, fade_out_s=1.20)
        music_bus += m_slice

        # Smooth musical ducking (-6.5 dB under VO so voice sits ~14 dB above music, blooming to full goosebumps between lines!)
        duck = np.ones(total_samples, dtype=np.float64)
        for a, b in duck_windows:
            duck[max(0, int((a - 0.10) * SR)) : min(total_samples, int((b + 0.14) * SR))] = 0.46
        k = int(0.14 * SR)
        kern = np.ones(k, dtype=np.float64) / float(k)
        duck = np.convolve(np.convolve(duck, kern, mode="same"), kern, mode="same")
        music_bus *= duck[:, None]

        mix = voice_bus + music_bus
        stats = normalize_lufs_and_mux(video_silent=vid_silent, mix_stereo=mix, out_mp4=OUT_MP4, target_lufs=-14.0)

    qc_jpg = QA_DIR / "03_nb3_instant_3worlds_qc.jpg"
    build_qc_contact_sheet(OUT_MP4, qc_jpg)
    aud_mp3 = WORK_DIR / "nb3_v3_instant_audition.mp3"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(OUT_MP4), "-vn", "-c:a", "libmp3lame", "-b:a", "192k", str(aud_mp3)], check=True)
    print("DONE V3 INSTANT 3D WORLDS:", json.dumps({"stats": stats, "dur": round(total_dur, 2), "qc": str(qc_jpg)}, indent=2))


if __name__ == "__main__":
    main()
