"""Build T2 v4: TikTok/Reels/Shorts 9:16 — True 16:9 Stacked RGBA Inspector (Full Soldier Frame) + Crisp Valid JSON + Tight 11.4s Loop + Apple/Linear Studio Pulse + Tactile Foley & Smooth Resolve Tail (60fps WebGL)."""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from render_multiplatform import (  # noqa: E402
    MUSIC_DIR,
    SR,
    apply_raised_cosine_fades,
    build_minimal_bed,
    render_mp_video,
    synth_soft_whoosh,
    synth_ui_tick,
)


def synth_confirm_chime(dur_s: float = 1.75, gain: float = 0.095) -> np.ndarray:
    n = int(round(dur_s * SR))
    t = np.arange(n, dtype=np.float64) / float(SR)
    env = (1.0 - np.exp(-t / 0.015)) * np.exp(-t / 0.65)
    sig = (
        np.sin(2.0 * np.pi * 220.0 * t) * 0.42
        + np.sin(2.0 * np.pi * 329.63 * t) * 0.30
        + np.sin(2.0 * np.pi * 440.0 * t) * 0.20
        + np.sin(2.0 * np.pi * 659.25 * t) * 0.08
    ) * env * gain
    return np.stack([sig, sig], axis=-1)


def main() -> None:
    dur_s = 11.40
    clicks = [
        (0.55, 1420.0), (1.15, 1480.0), (1.75, 1540.0), (2.35, 1600.0),
        (3.10, 1320.0), (3.42, 1480.0), (3.74, 1580.0), (4.06, 1680.0),
        (4.35, 1260.0), (4.47, 1780.0), (4.65, 1840.0), (4.83, 1880.0), (5.01, 1920.0), (5.40, 1680.0),
        (6.20, 1240.0), (9.60, 1460.0), (10.35, 1740.0),
    ]
    mix = build_minimal_bed(
        track_wav=MUSIC_DIR / "sleek_modern_apple_pulse_104bpm.wav",
        dur_s=dur_s,
        start_s=0.0,
        fade_in_s=0.04,
        fade_out_s=0.45,
        clicks_s=clicks,
        whooshes_s=[3.08, 4.33, 6.02, 9.58],
    )
    n_tot = len(mix)
    mix *= 0.72
    for wt, g in [(0.15, 0.09), (6.02, 0.12)]:
        wh = synth_soft_whoosh(dur_s=0.34, gain=g)
        i0 = int(round(wt * SR))
        mix[i0 : i0 + min(len(wh), n_tot - i0)] += wh[: min(len(wh), n_tot - i0)]
    for ct, fq in [(4.47, 1780.0), (4.65, 1840.0), (4.83, 1880.0), (5.40, 1680.0), (10.35, 1740.0)]:
        tk = synth_ui_tick(freq_hz=fq, dur_s=0.024, gain=0.088)
        i0 = int(round(ct * SR))
        if i0 + len(tk) <= n_tot:
            mix[i0 : i0 + len(tk)] += tk

    ch = synth_confirm_chime(dur_s=min(1.78, dur_s - 9.60), gain=0.092)
    c0 = int(round(9.60 * SR))
    mix[c0 : c0 + min(len(ch), n_tot - c0)] += ch[: min(len(ch), n_tot - c0)]

    mix = apply_raised_cosine_fades(np.tanh(mix / 0.36) * 0.36, fade_in_s=0.02, fade_out_s=0.42)
    render_mp_video(
        html_rel="tiktok/t2_nb3_layers_9x16.html",
        platform_subdir="tiktok",
        out_name="02_tiktok_nb3_4layers_3d_9x16.mp4",
        width=1080,
        height=1920,
        dur_s=dur_s,
        mix_stereo=mix,
        target_lufs=-14.2,
        use_webgl=True,
    )


if __name__ == "__main__":
    main()
