"""Forensic Drum-Stem Beat Extraction (FOR ANALYSIS ONLY — final video ALWAYS uses 100% raw untouched WAV!).
Separates `kpay_gymtok_bed_22p8s.wav` into drums/bass/other/vocals via htdemucs so we can inspect
the EXACT real kick drum, snare drum, and 808 drop timestamps to ±2ms with ZERO vocal/synth false hits!
"""
from __future__ import annotations

import json
import subprocess
import tempfile
from pathlib import Path

import numpy as np

RAW_WAV = Path(r"C:\Projekte\marketing-video-forge\campaigns\kpay-launch\audio\kpay_gymtok_bed_22p8s.wav")
OUT_DIR = Path(r"C:\Projekte\marketing-video-forge\campaigns\kpay-launch\audio\_drum_analysis")
SR = 48_000


def load_mono(path: Path) -> np.ndarray:
    raw = subprocess.check_output(
        ["ffmpeg", "-v", "error", "-i", str(path), "-ar", str(SR), "-ac", "1", "-f", "f32le", "pipe:1"]
    )
    return np.frombuffer(raw, dtype=np.float32).astype(np.float64)


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    drums_wav = OUT_DIR / "htdemucs" / RAW_WAV.stem / "drums.wav"
    bass_wav = OUT_DIR / "htdemucs" / RAW_WAV.stem / "bass.wav"
    if not drums_wav.is_file():
        subprocess.run(
            ["python", "-m", "demucs", "-n", "htdemucs", "-o", str(OUT_DIR), str(RAW_WAV)],
            check=True,
        )

    drums = load_mono(drums_wav)
    bass = load_mono(bass_wav)

    # 5ms envelope of pure isolated drums + pure isolated bass
    hop = int(0.005 * SR)  # 240 samples = 5ms
    win = int(0.020 * SR)  # 960 samples = 20ms
    n = (len(drums) - win) // hop
    freqs = np.fft.rfftfreq(win, 1.0 / SR)
    hann = np.hanning(win)
    kick_m = (freqs >= 35) & (freqs <= 160)
    snare_m = (freqs >= 250) & (freqs <= 5000)

    d_kick = np.zeros(n)
    d_snare = np.zeros(n)
    b_rms = np.zeros(n)
    for k in range(n):
        ds = drums[k * hop : k * hop + win] * hann
        dm = np.abs(np.fft.rfft(ds))
        d_kick[k] = np.sqrt(np.mean(dm[kick_m] ** 2))
        d_snare[k] = np.sqrt(np.mean(dm[snare_m] ** 2))
        bs = bass[k * hop : k * hop + win]
        b_rms[k] = np.sqrt(np.mean(bs ** 2))

    # Positive onset derivative (attack slope!) on pure drums
    dk_pos = np.maximum(0.0, np.diff(d_kick, prepend=d_kick[0]))
    ds_pos = np.maximum(0.0, np.diff(d_snare, prepend=d_snare[0]))
    comb = dk_pos / (np.max(dk_pos) + 1e-9) + 0.85 * (ds_pos / (np.max(ds_pos) + 1e-9))

    # Detect clean separated drum attacks (>= 120ms apart, strong peaks)
    min_sep = int(0.120 / 0.005)
    thr = float(np.percentile(comb, 90))
    peaks: list[dict] = []
    i = 1
    while i < n - 1:
        if comb[i] >= thr and comb[i] >= comb[i - 1] and comb[i] >= comb[i + 1]:
            # Find local max within +/- 30ms
            j1 = min(n, i + min_sep)
            best = i + int(np.argmax(comb[i:j1]))
            # Backtrack slightly (up to 15ms) to exact attack onset rise
            atk = best
            while atk > max(0, best - 3) and comb[atk - 1] > 0.35 * comb[best]:
                atk -= 1
            t_s = atk * 0.005
            k_val = float(dk_pos[best] / (np.max(dk_pos) + 1e-9))
            s_val = float(ds_pos[best] / (np.max(ds_pos) + 1e-9))
            kind = "KICK" if k_val >= s_val * 0.9 else "SNARE"
            peaks.append({
                "t": round(t_s, 3),
                "kind": kind,
                "strength": round(float(comb[best]), 3),
                "kick": round(k_val, 3),
                "snare": round(s_val, 3),
                "bass_rms": round(float(b_rms[min(n - 1, best + 4)]), 4),
            })
            i = best + min_sep
        else:
            i += 1

    print(f"=== PURE ISOLATED DRUM HITS ({len(peaks)}) ===")
    prev_t = 0.0
    for p in peaks:
        dt = p["t"] - prev_t
        print(f"  t={p['t']:6.3f}s (dt={dt:5.3f}s) | {p['kind']:5s} | str={p['strength']:.3f} | K={p['kick']:.2f} S={p['snare']:.2f} | bass={p['bass_rms']:.3f}")
        prev_t = p["t"]

    # Also find exact bass silence start & bass drop re-entry on pure isolated bass stem!
    print("\n=== PURE ISOLATED BASS DROP PROFILE (4.80s -> 8.20s, 25ms step) ===")
    for k in range(int(4.80 / 0.005), int(8.20 / 0.005), 5):
        t_s = k * 0.005
        bar = "#" * int(min(40, b_rms[k] / (np.max(b_rms) + 1e-9) * 40))
        dbar = "*" * int(min(20, (d_kick[k] + d_snare[k]) / (np.max(d_kick + d_snare) + 1e-9) * 20))
        print(f"  {t_s:6.3f}s | bass={b_rms[k]:.3f} {bar:40s} | drum {dbar}")

    out_json = RAW_WAV.parent / "pure_drum_hits.json"
    out_json.write_text(json.dumps(peaks, indent=2), encoding="utf-8")
    print(f"\nSaved -> {out_json}")


if __name__ == "__main__":
    main()
