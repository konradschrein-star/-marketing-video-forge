"""Build T1 v5: TikTok/Reels/Shorts 9:16 — Zero Ghost Flash + 10.2s Tight Loop + Extra Top Safe Zone (+40px) + Punchy Tactile Token Ticks, Error Thuds & SDK Switch Locks (60fps)."""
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
    synth_ui_tick,
)


def synth_refused_thud(dur_s: float = 0.15, gain: float = 0.28) -> np.ndarray:
    n = int(round(dur_s * SR))
    t = np.arange(n, dtype=np.float64) / float(SR)
    freq = 175.0 * np.exp(-t / 0.032) + 64.0
    phase = 2.0 * np.pi * np.cumsum(freq) / float(SR)
    env = (1.0 - np.exp(-t / 0.004)) * np.exp(-t / 0.046)
    sig = (np.sin(phase) * 0.78 + np.sin(phase * 1.98) * 0.22) * env * gain
    return np.stack([sig, sig], axis=-1)


def synth_resolve_chord(dur_s: float = 1.95, gain: float = 0.095) -> np.ndarray:
    n = int(round(dur_s * SR))
    t = np.arange(n, dtype=np.float64) / float(SR)
    env = (1.0 - np.exp(-t / 0.018)) * np.exp(-t / 0.78)
    sig = (
        np.sin(2.0 * np.pi * 220.0 * t) * 0.44
        + np.sin(2.0 * np.pi * 329.63 * t) * 0.30
        + np.sin(2.0 * np.pi * 440.0 * t) * 0.26
    ) * env * gain
    return np.stack([sig, sig], axis=-1)


def main() -> None:
    dur_s = 10.20
    clicks = [
        (2.75, 1340.0),
        (5.50, 1280.0),
        (6.05, 1520.0),
        (6.65, 1660.0),
        (7.25, 1840.0),
        (8.20, 1400.0),
        (8.85, 1760.0),
    ]
    mix = build_minimal_bed(
        track_wav=MUSIC_DIR / "sleek_modern_apple_pulse_104bpm.wav",
        dur_s=dur_s,
        start_s=0.0,
        fade_in_s=0.04,
        fade_out_s=0.45,
        clicks_s=clicks,
        whooshes_s=[2.73, 5.48, 8.18],
    )
    n_tot = len(mix)
    mix *= 0.56  # Restrained pulse bed so tactile foley cuts clearly on phone speakers!

    for t_thud in (0.28, 3.03):
        th = synth_refused_thud(dur_s=0.15, gain=0.26)
        i0 = int(round(t_thud * SR))
        mix[i0 : i0 + min(len(th), n_tot - i0)] += th[: min(len(th), n_tot - i0)]

    for w_start, w_end in ((0.10, 2.48), (2.86, 5.22)):
        t_cur = w_start
        idx = 0
        while t_cur < w_end:
            tk = synth_ui_tick(freq_hz=2050.0 + (idx % 4) * 160.0, dur_s=0.012, gain=0.052)
            i0 = int(round(t_cur * SR))
            if i0 + len(tk) <= n_tot:
                mix[i0 : i0 + len(tk)] += tk
            t_cur += 0.135 if (idx % 3 != 0) else 0.170
            idx += 1

    # Distinct tactile double-snap switch locks on the 3 SDK diff lines + emerald CTA click!
    for t_sw, f_sw in ((6.05, 1520.0), (6.65, 1660.0), (7.25, 1840.0), (8.85, 1760.0)):
        sw = synth_ui_tick(freq_hz=f_sw, dur_s=0.028, gain=0.14)
        i0 = int(round(t_sw * SR))
        if i0 + len(sw) <= n_tot:
            mix[i0 : i0 + len(sw)] += sw

    ch = synth_resolve_chord(dur_s=min(1.98, dur_s - 8.20), gain=0.095)
    ec_i0 = int(round(8.20 * SR))
    mix[ec_i0 : ec_i0 + min(len(ch), n_tot - ec_i0)] += ch[: min(len(ch), n_tot - ec_i0)]

    mix = apply_raised_cosine_fades(np.tanh(mix / 0.36) * 0.36, fade_in_s=0.02, fade_out_s=0.42)
    render_mp_video(
        html_rel="tiktok/t1_qwen_split_9x16.html",
        platform_subdir="tiktok",
        out_name="01_tiktok_obliterated_qwen_split_9x16.mp4",
        width=1080,
        height=1920,
        dur_s=dur_s,
        mix_stereo=mix,
        target_lufs=-14.2,
    )


if __name__ == "__main__":
    main()
