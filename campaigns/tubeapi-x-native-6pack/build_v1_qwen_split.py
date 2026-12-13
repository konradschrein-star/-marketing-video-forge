"""Build V1 v9: Obliterated Qwen Live Split — Synced Complete Header Pill, +18% Mobile-Legible Panes, Trimmed 10.45s CTA Cut (12.4s Loop), Tactile Linear/Apple Product SFX (Thuds + Token Ticks + SDK Switch Locks) (60fps)."""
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
    synth_ui_tick,
)


def synth_refused_thud(dur_s: float = 0.14, gain: float = 0.22) -> np.ndarray:
    """Muted low-end tactile error thud (175 Hz -> 72 Hz pitch drop) for REFUSED stamps."""
    n = int(round(dur_s * SR))
    t = np.arange(n, dtype=np.float64) / float(SR)
    freq = 175.0 * np.exp(-t / 0.032) + 68.0
    phase = 2.0 * np.pi * np.cumsum(freq) / float(SR)
    env = (1.0 - np.exp(-t / 0.004)) * np.exp(-t / 0.042)
    sig = (np.sin(phase) * 0.78 + np.sin(phase * 1.98) * 0.22) * env * gain
    return np.stack([sig, sig], axis=-1)


def synth_resolve_chord(dur_s: float = 1.60, gain: float = 0.068) -> np.ndarray:
    n = int(round(dur_s * SR))
    t = np.arange(n, dtype=np.float64) / float(SR)
    env = (1.0 - np.exp(-t / 0.020)) * np.exp(-t / 0.72)
    sig = (
        np.sin(2.0 * np.pi * 220.0 * t) * 0.44
        + np.sin(2.0 * np.pi * 329.63 * t) * 0.30
        + np.sin(2.0 * np.pi * 440.0 * t) * 0.26
    ) * env * gain
    return np.stack([sig, sig], axis=-1)


def main() -> None:
    dur_s = 12.40
    clicks = [
        (3.31, 1320.0),  # Test 1 Complete lock
        (3.95, 1420.0),  # Prompt #2 switch
        (7.26, 1320.0),  # Test 2 Complete lock
        (7.90, 1280.0),  # OpenAI SDK cut
        (8.45, 1540.0),  # Line 1 swap: base_url
        (8.85, 1680.0),  # Line 2 swap: api_key
        (9.25, 1860.0),  # Line 3 swap: model -> qwen-35b-obliterated
        (10.45, 1440.0), # Brand lock
        (11.17, 1740.0), # Green CTA button click!
    ]
    # Keep studio Apple/Linear glass pulse subtle (-20.2 dBFS, ZERO vocal chops!) so tactile product sound design leads!
    mix = build_minimal_bed(
        track_wav=MUSIC_DIR / "sleek_modern_apple_pulse_104bpm.wav",
        dur_s=dur_s,
        start_s=0.0,
        target_dbfs=-20.2,
        fade_in_s=0.04,
        fade_out_s=0.42,
        clicks_s=clicks,
        whooshes_s=[7.88, 10.42],
    )
    n_tot = len(mix)

    # Layer deep muted error thuds right on REFUSED stamps (0.36s & 4.31s)
    for t_thud in (0.36, 4.31):
        th = synth_refused_thud(dur_s=0.14, gain=0.20)
        i0 = int(round(t_thud * SR))
        mix[i0 : i0 + min(len(th), n_tot - i0)] += th[: min(len(th), n_tot - i0)]

    # Layer subtle mechanical token-stream micro-ticks during active live streaming windows
    for w_start, w_end in ((0.16, 3.22), (4.10, 7.18)):
        t_cur = w_start
        idx = 0
        while t_cur < w_end:
            freq = 1950.0 + (idx % 4) * 140.0
            tk = synth_ui_tick(freq_hz=freq, dur_s=0.011, gain=0.026)
            i0 = int(round(t_cur * SR))
            if i0 + len(tk) <= n_tot:
                mix[i0 : i0 + len(tk)] += tk
            t_cur += 0.145 if (idx % 3 != 0) else 0.185
            idx += 1

    # Crisp mechanical switch double-click emphasis on the 3 SDK diff lines
    for t_sw, f_sw in ((8.45, 1540.0), (8.85, 1680.0), (9.25, 1860.0)):
        sw = synth_ui_tick(freq_hz=f_sw, dur_s=0.024, gain=0.095)
        i0 = int(round(t_sw * SR))
        if i0 + len(sw) <= n_tot:
            mix[i0 : i0 + len(sw)] += sw

    # Warm clean chord resolve under the CTA end card
    ch = synth_resolve_chord(dur_s=1.80, gain=0.072)
    i_ec = int(round(10.45 * SR))
    mix[i_ec : i_ec + min(len(ch), n_tot - i_ec)] += ch[: min(len(ch), n_tot - i_ec)]

    mix = apply_raised_cosine_fades(np.tanh(mix / 0.36) * 0.36, fade_in_s=0.02, fade_out_s=0.38)
    render_html_video(
        html_rel="v1_qwen_split.html",
        out_name="01_obliterated_qwen_live_split_16x9.mp4",
        dur_s=dur_s,
        mix_stereo=mix,
        target_lufs=-14.2,
    )


if __name__ == "__main__":
    main()
