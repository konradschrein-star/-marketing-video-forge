"""Build V2 v7: Nano Banana 3 — 3.4s Continuous 3D Orbit + Animated 2x2 Alpha Inspector w/ Cursor Hover + Razor-Sharp JetBrains Mono JSON + 3.6s Live 3D Compositor Parallax Fly-Through + Surgical Foley (15.6s, 60fps WebGL)."""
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


def synth_sub_resolve(dur_s: float = 1.60, gain: float = 0.09) -> np.ndarray:
    n = int(round(dur_s * SR))
    t = np.arange(n, dtype=np.float64) / float(SR)
    env = (1.0 - np.exp(-t / 0.02)) * np.exp(-t / 0.65)
    sig = (np.sin(2.0 * np.pi * 110.0 * t) * 0.50 + np.sin(2.0 * np.pi * 220.0 * t) * 0.30 + np.sin(2.0 * np.pi * 329.63 * t) * 0.20) * env * gain
    return np.stack([sig, sig], axis=-1)


def main() -> None:
    dur_s = 15.60
    # 0.00 -> 3.40s: Continuous 3D RGBA explosion + solo sweep + non-stop Z-push & orbit
    # 3.40 -> 6.80s: 2x2 Alpha-Wipe Inspector + interactive cursor hovering across all 4 cards (ZERO static stall!)
    # 6.80 -> 9.40s: Valid application/json stream (JetBrains Mono, razor-sharp normandy_4layers.zip) + 0.85s hold
    # 9.40 -> 13.00s: LIVE 3D Compositor Parallax Fly-Through (real Three.js 4-layer camera dolly + compositor timeline!)
    # 13.00 -> 15.60s: Crisp End Card CTA (2.60s hold!) with sub-resolve + 0.85s clean tail decay!
    clicks = [
        (0.45, 1180.0),  # 3D Z-split trigger
        (1.00, 1420.0),  # Solo Layer 3
        (1.55, 1480.0),  # Solo Layer 2
        (2.10, 1540.0),  # Solo Layer 1
        (2.65, 1600.0),  # Solo Layer 0
        (3.40, 1320.0),  # 2x2 Alpha-Wipe entry shutter
        (3.75, 1440.0),  # Alpha wipe sweep
        (5.15, 1520.0),  # Cursor inspect card 1
        (5.75, 1580.0),  # Cursor inspect card 2
        (6.30, 1640.0),  # Cursor inspect card 3
        (6.95, 1780.0),  # JSON keystroke stream
        (7.20, 1840.0),
        (7.45, 1760.0),
        (7.70, 1880.0),
        (8.00, 1820.0),
        (8.45, 1680.0),  # Downloaded normandy_4layers.zip confirmation!
        (9.40, 1240.0),  # Drop straight into 3D Compositor fly-through!
        (13.00, 1400.0), # Brand CTA lock!
    ]
    mix = build_minimal_bed(
        track_wav=MUSIC_DIR / "seedance_sleek_minimal_108bpm.wav",
        dur_s=dur_s,
        start_s=2.0,
        fade_in_s=0.06,
        fade_out_s=0.95,
        clicks_s=clicks,
        whooshes_s=[0.45, 3.38, 6.78, 9.38, 12.98],
    )
    # Extra crisp tactile air-whoosh on 3D explosion & compositor fly-through + warm sub-resolve on CTA!
    n_tot = len(mix)
    for wt, g in [(0.45, 0.11), (9.38, 0.12)]:
        wh = synth_soft_whoosh(dur_s=0.42, gain=g)
        i0 = int(round(wt * SR))
        mix[i0 : i0 + min(len(wh), n_tot - i0)] += wh[: min(len(wh), n_tot - i0)]
    res = synth_sub_resolve(dur_s=2.20, gain=0.10)
    r0 = int(round(13.00 * SR))
    mix[r0 : r0 + min(len(res), n_tot - r0)] += res[: min(len(res), n_tot - r0)]
    tk_zip = synth_ui_tick(freq_hz=1720.0, dur_s=0.028, gain=0.075)
    z0 = int(round(8.45 * SR))
    mix[z0 : z0 + len(tk_zip)] += tk_zip

    mix = apply_raised_cosine_fades(np.tanh(mix / 0.36) * 0.36, fade_in_s=0.03, fade_out_s=0.85)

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
