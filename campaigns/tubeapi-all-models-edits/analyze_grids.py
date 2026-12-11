"""Extract 5ms multi-band kick/snare/synth onset grids and Whisper word maps for Edit 1 & Edit 2."""
from __future__ import annotations

import json
import os
import subprocess
import tempfile
from pathlib import Path

import librosa
import numpy as np
from scipy.signal import butter, find_peaks, sosfiltfilt

OUT_DIR = Path(r"C:\Projekte\marketing-video-forge\campaigns\tubeapi-all-models-edits\analysis")
OUT_DIR.mkdir(parents=True, exist_ok=True)


def deep_grid(name: str, src_mp3: str, t0: float, dur: float) -> None:
    wp = tempfile.mktemp(suffix=".wav")
    subprocess.run(
        ["ffmpeg", "-y", "-v", "error", "-ss", str(t0), "-t", str(dur), "-i", src_mp3, "-ac", "1", "-ar", "48000", wp],
        check=True,
    )
    y, sr = librosa.load(wp, sr=48000, mono=True)
    os.unlink(wp)

    tempo_arr, beat_frames = librosa.beat.beat_track(y=y, sr=sr, hop_length=256)
    bpm = round(float(np.atleast_1d(tempo_arr)[0]), 3)
    beats = [round(float(t), 4) for t in librosa.frames_to_time(beat_frames, sr=sr, hop_length=256)]

    hop = 240  # 5ms @ 48 kHz

    def band_peaks(lo: float, hi: float, dist_ms: int, perc: float) -> list[float]:
        sos = butter(4, hi, btype="lowpass", fs=sr, output="sos") if lo == 0 else butter(4, [lo, hi], btype="bandpass", fs=sr, output="sos")
        b = sosfiltfilt(sos, y)
        env = np.array([np.sqrt(np.mean(b[i : i + hop] ** 2) + 1e-12) for i in range(0, len(b) - hop, hop)])
        flux = np.maximum(0.0, np.diff(env, prepend=env[0]))
        pks, _ = find_peaks(flux, distance=int(dist_ms / 5), prominence=float(np.percentile(flux, perc)) * 0.5)
        return [round(float(p) * 0.005, 3) for p in pks]

    kicks = band_peaks(0, 110, 220, 88)
    snare = band_peaks(1600, 6000, 180, 88)
    synth = band_peaks(250, 1600, 160, 88)

    data = {"name": name, "src": src_mp3, "t0": t0, "dur": dur, "bpm": bpm, "beats": beats, "kicks": kicks, "snare": snare, "synth": synth}
    (OUT_DIR / f"{name}_grid.json").write_text(json.dumps(data, indent=2), encoding="utf-8")
    print(f"=== {name} | BPM={bpm} | {len(beats)} beats ===")
    print("  BEATS:", beats)
    print("  KICKS:", kicks)
    print("  SNARE (t>=10s):", [x for x in snare if x >= 10.0][:30])
    print("  SYNTH (t>=12s):", [x for x in synth if x >= 12.0][:30])


if __name__ == "__main__":
    deep_grid("edit1_slice", r"C:\Projekte\marketing-video-forge\music_vault\tracks\tiktok_viral_77058323.mp3", 4.6, 23.8)
    deep_grid("edit2_slice", r"C:\Projekte\marketing-video-forge\music_vault\tracks\alfie_castley_killer_baby.mp3", 56.0, 24.5)
