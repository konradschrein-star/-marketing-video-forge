"""Extract ±5ms HPSS-isolated kick, snare, and beat grids for all 3 hard-edit tracks."""
from __future__ import annotations

import json
import subprocess
from pathlib import Path

import librosa
import numpy as np
from scipy.signal import butter, find_peaks, sosfiltfilt

AUD = Path(r"C:\Projekte\marketing-video-forge\campaigns\tubeapi-obliterated-qwen\audition")
AUD.mkdir(parents=True, exist_ok=True)
OUT_JSON = AUD / "exact_drum_grids.json"

SPECS = [
    ("killer", Path(r"C:\Projekte\marketing-video-forge\music_vault\tracks\alfie_castley_killer_baby.mp3"), 56.00, 24.60),
    ("gangstas", Path(r"C:\Projekte\marketing-video-forge\music_vault\tracks\gangstas_paradise_slowed.mp3"), 23.80, 25.80),
    ("eczodia", Path(r"C:\Projekte\marketing-video-forge\music_vault\tracks\eczodia_ov3rdrive_techno.mp3"), 74.00, 26.00),
]


def main() -> None:
    sr = 44100
    hop = 220  # 4.99ms resolution!
    res: dict[str, dict] = {}
    for name, mp3, t0, dur in SPECS:
        wav = AUD / f"{name}_exact.wav"
        subprocess.run(
            ["ffmpeg", "-y", "-v", "error", "-ss", f"{t0:.3f}", "-t", f"{dur:.3f}", "-i", str(mp3), "-ac", "1", "-ar", str(sr), "-c:a", "pcm_s16le", str(wav)],
            check=True,
        )
        y, _ = librosa.load(str(wav), sr=sr)
        _, y_perc = librosa.effects.hpss(y, margin=3.0)
        sos_k = butter(4, [35, 130], btype="bandpass", fs=sr, output="sos")
        yk = sosfiltfilt(sos_k, y_perc)
        env_p = librosa.onset.onset_strength(y=y_perc, sr=sr, hop_length=hop)
        env_k = librosa.onset.onset_strength(y=yk, sr=sr, hop_length=hop)
        tempo, beats = librosa.beat.beat_track(onset_envelope=env_p, sr=sr, hop_length=hop)
        bt = librosa.frames_to_time(beats, sr=sr, hop_length=hop)
        pks_p, _ = find_peaks(env_p, distance=int(0.14 * sr / hop), prominence=float(np.percentile(env_p, 72)))
        pks_k, _ = find_peaks(env_k, distance=int(0.18 * sr / hop), prominence=float(np.percentile(env_k, 75)))
        pt_p = librosa.frames_to_time(pks_p, sr=sr, hop_length=hop)
        pt_k = librosa.frames_to_time(pks_k, sr=sr, hop_length=hop)
        bpm_val = round(float(np.atleast_1d(tempo)[0]), 2)
        res[name] = {
            "bpm": bpm_val,
            "beats": [round(float(x), 3) for x in bt],
            "kick_peaks": [round(float(x), 3) for x in pt_k],
            "perc_peaks": [round(float(x), 3) for x in pt_p],
        }
        print(f"=== {name} ({bpm_val} BPM) ===", flush=True)
        print("  beats:", res[name]["beats"][:45], flush=True)
        print("  kicks:", res[name]["kick_peaks"][:45], flush=True)
        print("  percs:", res[name]["perc_peaks"][:45], flush=True)
    OUT_JSON.write_text(json.dumps(res, indent=2), encoding="utf-8")
    print("WROTE", OUT_JSON, flush=True)


if __name__ == "__main__":
    main()
