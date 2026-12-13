"""Build L2 v4: LinkedIn 1:1 Square (1080x1080) — Full-Energy Frame-0 Audio + Live Shot-Swap Rescue on Card #1 + Crisp +5.4 dB -> -20.0 dB Ducking + Repaired 60fps Rover + Continuous Musical Outro Through 13.3s (60fps)."""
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
    level_rms,
    read_stereo_f64,
    render_mp_video,
    synth_ui_tick,
)

DOC_WAV = Path(r"C:\Projekte\marketing-video-forge\campaigns\tubeapi-voice-free\voices\v03_documentary.wav")


def synth_confirm_chime(freq_hz: float, dur_s: float = 0.26, gain: float = 0.095) -> np.ndarray:
    n = int(round(dur_s * SR))
    t = np.arange(n, dtype=np.float64) / float(SR)
    env = (1.0 - np.exp(-t / 0.008)) * np.exp(-t / 0.085)
    sig = (np.sin(2.0 * np.pi * freq_hz * t) * 0.72 + np.sin(2.0 * np.pi * freq_hz * 1.5 * t) * 0.28) * env * gain
    return np.stack([sig, sig], axis=-1)


def synth_resolve_chord(dur_s: float = 2.05, gain: float = 0.095) -> np.ndarray:
    n = int(round(dur_s * SR))
    t = np.arange(n, dtype=np.float64) / float(SR)
    env = (1.0 - np.exp(-t / 0.018)) * np.exp(-t / 1.10)
    sig = (
        np.sin(2.0 * np.pi * 220.0 * t) * 0.44
        + np.sin(2.0 * np.pi * 329.63 * t) * 0.30
        + np.sin(2.0 * np.pi * 440.0 * t) * 0.26
    ) * env * gain
    return np.stack([sig, sig], axis=-1)


def main() -> None:
    dur_s = 13.30
    clicks = [
        (0.06, 1180.0),  # Instant Frame-0 tactile scan start
        (0.20, 960.0),   # Duplicate lock ping
        (1.55, 1620.0),  # Card #1 shot-swap FIXED click!
        (2.15, 920.0),   # Audio masking alert
        (4.50, 1660.0),  # Card #2 auto-duck FIXED click!
        (6.65, 1340.0),  # Rover section
        (7.40, 840.0),   # Frozen stall alert
        (9.20, 1740.0),  # Card #3 repaired 60fps FIXED click!
        (11.15, 1280.0), # End card
        (12.00, 1680.0), # Green CTA button click!
    ]
    # start_s=0.0 keeps the strongest continuous rhythmic groove from 0.00s all the way through 13.30s (ZERO silent intro or outro dropout!)
    mix = build_minimal_bed(
        MUSIC_DIR / "seedance_sleek_minimal_108bpm.wav",
        dur_s=dur_s,
        start_s=0.0,
        fade_in_s=0.03,
        fade_out_s=0.32,
        clicks_s=clicks,
        whooshes_s=[8.82, 11.12],
    )

    vo_seg = apply_raised_cosine_fades(
        level_rms(read_stereo_f64(DOC_WAV)[: int(round(3.92 * SR))].copy(), target_dbfs=-15.2),
        fade_in_s=0.03,
        fade_out_s=0.08,
    )
    n_tot = len(mix)
    t_arr = np.arange(n_tot, dtype=np.float64) / float(SR)

    # Full-energy groove at 0.0..2.18s (1.0) & 6.68..13.30s (1.0), hot masking at 2.18..4.50s (1.80), crisp -20 dB auto-duck at 4.50..6.32s (0.09)!
    bed_g = np.ones(n_tot, dtype=np.float64) * 1.00
    bed_g[(t_arr >= 2.18) & (t_arr < 4.50)] = 1.80
    bed_g[(t_arr >= 4.50) & (t_arr < 6.32)] = 0.09
    m_rec = (t_arr >= 6.32) & (t_arr < 6.72)
    u_rec = (t_arr[m_rec] - 6.32) / 0.40
    bed_g[m_rec] = 0.09 + (1.00 - 0.09) * (0.5 - 0.5 * np.cos(np.pi * u_rec))
    win = int(0.025 * SR)
    bed_g = np.convolve(bed_g, np.ones(win) / win, mode="same")
    mix *= bed_g[:, None]

    i0 = int(round(2.25 * SR))
    mix[i0 : i0 + len(vo_seg)] += vo_seg

    # Distinct confirm chimes on each visually earned FIXED lock: 1.55s (Card #1), 4.50s (Card #2), 9.20s (Card #3) + lush CTA chord tail!
    for ct, fq in [(1.55, 523.25), (4.50, 659.25), (9.20, 783.99), (11.15, 440.0)]:
        ch = synth_confirm_chime(fq, dur_s=0.28, gain=0.10)
        ci = int(round(ct * SR))
        mix[ci : ci + min(len(ch), n_tot - ci)] += ch[: min(len(ch), n_tot - ci)]

    for ct, fq in [(0.08, 1240.0), (0.20, 960.0), (2.15, 920.0), (7.40, 840.0)]:
        tk = synth_ui_tick(freq_hz=fq, dur_s=0.028, gain=0.095)
        ci = int(round(ct * SR))
        mix[ci : ci + len(tk)] += tk

    # Warm lush harmonic resolve chord sustaining smoothly alongside the rhythmic groove through 13.30s!
    ch_end = synth_resolve_chord(dur_s=min(2.12, dur_s - 11.15), gain=0.088)
    ei = int(round(11.15 * SR))
    mix[ei : ei + min(len(ch_end), n_tot - ei)] += ch_end[: min(len(ch_end), n_tot - ei)]

    mix = apply_raised_cosine_fades(np.tanh(mix / 0.36) * 0.36, fade_in_s=0.015, fade_out_s=0.30)

    render_mp_video(
        html_rel="linkedin/l2_video_qa_1x1.html",
        platform_subdir="linkedin",
        out_name="02_linkedin_video_analysis_qa_1x1.mp4",
        width=1080,
        height=1080,
        dur_s=dur_s,
        mix_stereo=mix,
        target_lufs=-14.2,
    )


if __name__ == "__main__":
    main()
