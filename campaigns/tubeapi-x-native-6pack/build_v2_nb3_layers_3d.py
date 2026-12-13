"""Build V2 v11: Nano Banana 3 — Real Studio Apple/Linear Minimal Pulse (sleek_modern_apple_pulse_104bpm.wav) + Precision Tactile UI Foley + Cut 0.9s Dead Hover + Live Animated Z-Depth HUD + Tight 12.0s Loop (60fps WebGL)."""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from render_common import (  # noqa: E402
    MUSIC_DIR,
    SR,
    apply_raised_cosine_fades,
    build_minimal_bed,
    render_html_video,
    synth_soft_whoosh,
    synth_ui_tick,
)


def synth_confirm_chime(dur_s: float = 1.45, gain: float = 0.095) -> np.ndarray:
    n = int(round(dur_s * SR))
    t = np.arange(n, dtype=np.float64) / float(SR)
    env = (1.0 - np.exp(-t / 0.015)) * np.exp(-t / 0.58)
    sig = (
        np.sin(2.0 * np.pi * 220.0 * t) * 0.42
        + np.sin(2.0 * np.pi * 329.63 * t) * 0.30
        + np.sin(2.0 * np.pi * 440.0 * t) * 0.20
        + np.sin(2.0 * np.pi * 659.25 * t) * 0.08
    ) * env * gain
    return np.stack([sig, sig], axis=-1)


def main() -> None:
    dur_s = 12.00
    # Real studio-mastered Apple/Linear glass pulse track + precision UI foley synced 1:1 to every visual keyframe!
    clicks = [
        (0.42, 1180.0),
        (0.95, 1420.0),
        (1.48, 1520.0),
        (2.01, 1620.0),
        (2.54, 1720.0),
        (3.10, 1340.0),
        (3.45, 1480.0),
        (3.80, 1580.0),
        (4.15, 1680.0),
        (4.50, 1280.0),
        (4.60, 1780.0),
        (4.76, 1840.0),
        (4.92, 1760.0),
        (5.08, 1880.0),
        (5.26, 1940.0),
        (5.42, 1660.0),  # normandy_4layers.zip toast!
        (6.10, 1240.0),  # 3D Compositor fly-through engage!
        (10.50, 1380.0), # End card lock
        (11.05, 1760.0), # Green tubeapi.io CTA hover!
    ]
    mix = build_minimal_bed(
        track_wav=MUSIC_DIR / "sleek_modern_apple_pulse_104bpm.wav",
        dur_s=dur_s,
        start_s=0.0,
        target_dbfs=-16.4,
        fade_in_s=0.04,
        fade_out_s=0.45,
        clicks_s=clicks,
        whooshes_s=[0.42, 3.08, 5.72, 10.46],
    )
    n_tot = len(mix)

    # Extra crisp glass whoosh emphasis on 3D explosion (0.42s) & zoom bridge (5.72s)
    for wt, g in [(0.42, 0.08), (5.72, 0.11)]:
        wh = synth_soft_whoosh(dur_s=0.36, gain=g)
        i0 = int(round(wt * SR))
        mix[i0 : i0 + min(len(wh), n_tot - i0)] += wh[: min(len(wh), n_tot - i0)]

    # Tactile keystroke emphasis on the JSON payload lines & CTA click
    for ct, fq in [(4.60, 1780.0), (4.76, 1840.0), (4.92, 1760.0), (5.08, 1880.0), (5.26, 1940.0), (5.42, 1660.0), (11.05, 1760.0)]:
        tk = synth_ui_tick(freq_hz=fq, dur_s=0.022, gain=0.072)
        i0 = int(round(ct * SR))
        if i0 + len(tk) <= n_tot:
            mix[i0 : i0 + len(tk)] += tk

    # Warm crystalline harmonic resolve chord under CTA end card
    ch = synth_confirm_chime(dur_s=min(1.48, dur_s - 10.50), gain=0.092)
    c0 = int(round(10.50 * SR))
    mix[c0 : c0 + min(len(ch), n_tot - c0)] += ch[: min(len(ch), n_tot - c0)]

    mix = apply_raised_cosine_fades(np.tanh(mix / 0.38) * 0.38, fade_in_s=0.02, fade_out_s=0.42)

    render_html_video(
        html_rel="v2_nb3_layers_3d.html",
        out_name="02_nb3_one_image_to_3d_layers_16x9.mp4",
        dur_s=dur_s,
        mix_stereo=mix,
        target_lufs=-14.2,
        use_webgl=True,
    )


if __name__ == "__main__":
    main()
