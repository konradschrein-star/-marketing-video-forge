"""Build and mathematically verify the EXACT 99.21 BPM pure drum-stem cut map for Video 1
against isolated `drums.wav` AND raw `kpay_gymtok_bed_22p8s.wav` at 2ms resolution.
"""
from __future__ import annotations

import json
import subprocess
from pathlib import Path

import numpy as np

RAW_WAV = Path(r"C:\Projekte\marketing-video-forge\campaigns\kpay-launch\audio\kpay_gymtok_bed_22p8s.wav")
DRUMS_WAV = Path(r"C:\Projekte\marketing-video-forge\campaigns\kpay-launch\audio\_drum_analysis\htdemucs\kpay_gymtok_bed_22p8s\drums.wav")
SR = 48_000


def load_mono(p: Path) -> np.ndarray:
    raw = subprocess.check_output(["ffmpeg", "-v", "error", "-i", str(p), "-ar", str(SR), "-ac", "1", "-f", "f32le", "pipe:1"])
    return np.frombuffer(raw, dtype=np.float32).astype(np.float64)


def main() -> None:
    drums = load_mono(DRUMS_WAV)
    full = load_mono(RAW_WAV)

    # 2ms hop onset envelope on pure drums + raw full mix
    hop = int(0.002 * SR)  # 96 samples = 2ms
    win = int(0.016 * SR)  # 768 samples = 16ms
    n = (len(drums) - win) // hop
    d_rms = np.array([np.sqrt(np.mean(drums[k * hop : k * hop + win] ** 2)) for k in range(n)])
    f_rms = np.array([np.sqrt(np.mean(full[k * hop : k * hop + win] ** 2)) for k in range(n)])
    d_flux = np.maximum(0.0, np.diff(d_rms, prepend=d_rms[0]))
    f_flux = np.maximum(0.0, np.diff(f_rms, prepend=f_rms[0]))

    # Grid: t(k) = 0.335 + k * 0.6048 (99.206 BPM)
    t0 = 0.335
    beat = 0.6048
    print("=== EXACT 99.21 BPM GRID vs NEAREST PURE DRUM ATTACK (+/- 60ms window) ===")
    grid_beats: list[dict] = []
    for k in range(38):
        tg = t0 + k * beat
        if tg >= 22.75:
            break
        i0 = max(0, int((tg - 0.060) / 0.002))
        i1 = min(n, int((tg + 0.060) / 0.002))
        best_i = i0 + int(np.argmax(d_flux[i0:i1]))
        # Backtrack to true attack start (where flux crosses 25% of peak)
        atk_i = best_i
        while atk_i > max(0, best_i - 6) and d_flux[atk_i - 1] > 0.25 * d_flux[best_i]:
            atk_i -= 1
        t_atk = atk_i * 0.002
        err_ms = (t_atk - tg) * 1000.0
        strength = float(d_flux[best_i] / (np.max(d_flux) + 1e-9))
        # Also check mid-beat (+0.3024s) 8th note
        t8 = tg + beat * 0.5
        e8 = 0.0
        t8_atk = t8
        if t8 < 22.70:
            j0 = max(0, int((t8 - 0.045) / 0.002))
            j1 = min(n, int((t8 + 0.045) / 0.002))
            b8 = j0 + int(np.argmax(d_flux[j0:j1]))
            a8 = b8
            while a8 > max(0, b8 - 6) and d_flux[a8 - 1] > 0.25 * d_flux[b8]:
                a8 -= 1
            t8_atk = a8 * 0.002
            e8 = float(d_flux[b8] / (np.max(d_flux) + 1e-9))
        print(
            f"  beat {k:2d} | grid={tg:6.3f}s | drum_atk={t_atk:6.3f}s (err={err_ms:+5.1f}ms) | str={strength:.2f} | "
            f"8th@{t8:6.3f}s -> atk={t8_atk:6.3f}s (str={e8:.2f})"
        )
        grid_beats.append({"k": k, "grid": round(tg, 3), "atk": round(t_atk, 3), "str": round(strength, 3), "eighth_atk": round(t8_atk, 3), "eighth_str": round(e8, 3)})

    # Zoom specifically on 5.05s -> 8.40s every 10ms (both full RMS and drum flux) so we see the EXACT drop instant to 2ms!
    print("\n=== ZOOM: PRE-DROP SILENCE & EXACT DROP INSTANT (6.30s -> 8.35s, 20ms step) ===")
    for ms in range(6300, 8360, 20):
        k = ms // 2
        fbar = "#" * int(min(30, f_rms[k] / (np.max(f_rms) + 1e-9) * 30))
        dbar = "*" * int(min(25, d_rms[k] / (np.max(d_rms) + 1e-9) * 25))
        print(f"  {ms/1000:6.3f}s | full={f_rms[k]:.3f} {fbar:30s} | drum={d_rms[k]:.3f} {dbar}")

    out_p = RAW_WAV.parent / "verified_99bpm_grid.json"
    out_p.write_text(json.dumps(grid_beats, indent=2), encoding="utf-8")
    print(f"\nSaved -> {out_p}")


if __name__ == "__main__":
    main()
