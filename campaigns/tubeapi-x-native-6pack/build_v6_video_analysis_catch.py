"""Build V6 v8: Live Video Analysis Bug Catcher — Instant 0.20s Duplicate Hook + Bold Muted-Autoplay dB Meter (+5.4 dB -> -20.0 dB) + Zero Pre-CTA Lull + 13.0s Tight Loop (60fps)."""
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
    level_rms,
    read_stereo_f64,
    render_html_video,
    synth_ui_tick,
)

DOC_WAV = Path(r"C:\Projekte\marketing-video-forge\campaigns\tubeapi-voice-free\voices\v03_documentary.wav")


def synth_confirm_chime(freq_hz: float, dur_s: float = 0.26, gain: float = 0.095) -> np.ndarray:
    n = int(round(dur_s * SR))
    t = np.arange(n, dtype=np.float64) / float(SR)
    env = (1.0 - np.exp(-t / 0.008)) * np.exp(-t / 0.085)
    sig = (np.sin(2.0 * np.pi * freq_hz * t) * 0.72 + np.sin(2.0 * np.pi * freq_hz * 1.5 * t) * 0.28) * env * gain
    return np.stack([sig, sig], axis=-1)


def main() -> None:
    dur_s = 13.00
    # 2.15 -> 6.95s: Flag 2 (00:14.2 AUDIO MASKING -> 4.50s SNAP AUTO-DUCK -20.0 dB + FULL 0.78s breath after "overnight."!)
    #                Doc voice ("In the winter of 1998, 40 channels vanished overnight." 3.92s) at 2.25 -> 6.17s
    #                6.50 -> 6.92s: smooth 0.42s cosine recovery!
    # 6.95 -> 9.35s: Flag 3 (00:19.6 FROZEN STALL: 0.85s motion -> 1.55s stall, 1.8s = 108 frames 100% consistent!)
    # 9.35 -> 10.95s: Snappy 1.60s staggered FIXED resolution (updates Card #3 copy when FIXED!) -> straight to CTA!
    # 10.95 -> 13.30s: Unified #08090A Dark Endcard (2.35s) + confirmation chime + clean 380ms loop-safe fade-out!
    dur_s = 13.30
    clicks = [
        (0.20, 960.0),
        (2.15, 920.0),
        (4.50, 1620.0),
        (6.95, 1340.0),
        (7.80, 840.0),
        (10.95, 1280.0),
        (11.95, 1660.0),
    ]
    mix = build_minimal_bed(
        track_wav=MUSIC_DIR / "seedance_sleek_minimal_108bpm.wav",
        dur_s=dur_s,
        start_s=2.0,
        fade_in_s=0.05,
        fade_out_s=0.45,
        clicks_s=clicks,
        whooshes_s=[9.32, 10.92],
    )

    vo_raw = read_stereo_f64(DOC_WAV)
    vo_seg = apply_raised_cosine_fades(level_rms(vo_raw[: int(round(3.92 * SR))].copy(), target_dbfs=-15.5), fade_in_s=0.03, fade_out_s=0.08)

    n_tot = len(mix)
    t_arr = np.arange(n_tot, dtype=np.float64) / float(SR)
    bed_g = np.ones(n_tot, dtype=np.float64) * 0.72
    bed_g[(t_arr >= 2.18) & (t_arr < 4.50)] = 2.05
    bed_g[(t_arr >= 4.50) & (t_arr < 6.50)] = 0.08
    m_rec = (t_arr >= 6.50) & (t_arr < 6.92)
    u_rec = (t_arr[m_rec] - 6.50) / 0.42
    bed_g[m_rec] = 0.08 + (0.72 - 0.08) * (0.5 - 0.5 * np.cos(np.pi * u_rec))
    win = int(0.025 * SR)
    bed_g = np.convolve(bed_g, np.ones(win) / win, mode="same")
    mix *= bed_g[:, None]

    i0 = int(round(2.25 * SR))
    mix[i0 : i0 + len(vo_seg)] += vo_seg

    ch_duck = synth_confirm_chime(587.33, dur_s=0.22, gain=0.075)
    cdi = int(round(4.50 * SR))
    mix[cdi : cdi + len(ch_duck)] += ch_duck

    for ct, fq in [(9.45, 523.25), (9.75, 659.25), (9.95, 783.99)]:
        ch = synth_confirm_chime(fq, dur_s=0.28, gain=0.095)
        ci = int(round(ct * SR))
        mix[ci : ci + min(len(ch), n_tot - ci)] += ch[: min(len(ch), n_tot - ci)]

    ch_end = synth_confirm_chime(440.0, dur_s=0.36, gain=0.085)
    cei = int(round(10.95 * SR))
    mix[cei : cei + min(len(ch_end), n_tot - cei)] += ch_end[: min(len(ch_end), n_tot - cei)]

    for ct, fq in [(0.20, 960.0), (2.15, 920.0), (7.80, 840.0)]:
        tk = synth_ui_tick(freq_hz=fq, dur_s=0.028, gain=0.085)
        ci = int(round(ct * SR))
        mix[ci : ci + len(tk)] += tk

    # Smooth 420ms loop-safe end fade to true zero!
    mix = apply_raised_cosine_fades(mix, fade_in_s=0.02, fade_out_s=0.42)
    mix = np.tanh(mix / 0.35) * 0.35

    render_html_video(
        html_rel="v6_video_analysis_catch.html",
        out_name="06_video_analysis_live_bug_catch_16x9.mp4",
        dur_s=dur_s,
        mix_stereo=mix,
        target_lufs=-14.2,
    )


if __name__ == "__main__":
    main()
