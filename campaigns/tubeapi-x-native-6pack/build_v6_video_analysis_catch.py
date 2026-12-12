"""Build V6 v6: Live Video Analysis Bug Catcher — 0.55s Fast Hook + Instant 98.4% Telemetry Sync + Persistent Card #2 FIXED State + Smooth Bed Recovery + 2.65s Endcard Hold (14.4s, 60fps)."""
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
    dur_s = 14.40
    # 0.00 -> 0.55s: Ultra-fast scan (0.55s -> inside 0.8s muted scroll threshold!)
    # 0.55 -> 2.55s: Flag 1 slides in (00:07.4 DUPLICATE CLIP · instant 98.4% IDENTICAL telemetry match!)
    # 2.55 -> 7.05s: Flag 2 slides in (00:14.2 AUDIO MASKING -> 4.90s SNAP AUTO-DUCK -20 dB CLEAN & Card #2 STAYS FIXED!)
    #                Real documentary voice ("In the winter of 1998, 40 channels vanished overnight." 3.92s) at 2.65 -> 6.57s
    #                2.55 -> 4.90s: bed loud (2.05x masks voice) -> 4.90 -> 6.72s: snap down to 0.08x (-28 dB!) -> 6.72 -> 7.12s: smooth 0.40s cosine recovery!
    # 7.05 -> 9.55s: Flag 3 slides in (00:19.6 FROZEN STALL: 0.90s rover motion -> 1.60s hard stall; Card #2 stays green FIXED!)
    # 9.55 -> 11.75s: Smooth scrub into Clip 5 (astronaut) + staggered green FIXED for Card #1 (9.65s) & Card #3 (9.95s) + 3-note chime!
    # 11.75 -> 14.40s: Unified #08090A Dark Endcard (2.65s generous hold!) + low-end confirmation chime + 350ms smooth fade-out!
    clicks = [
        (0.55, 960.0),
        (2.55, 920.0),
        (4.90, 1620.0),  # Snap auto-duck click!
        (7.05, 1340.0),
        (7.95, 840.0),   # Hard freeze hit!
        (11.75, 1280.0), # Endcard lock click!
    ]
    mix = build_minimal_bed(
        track_wav=MUSIC_DIR / "seedance_sleek_minimal_108bpm.wav",
        dur_s=dur_s,
        start_s=2.0,
        fade_in_s=0.06,
        fade_out_s=0.45,
        clicks_s=clicks,
        whooshes_s=[0.50, 9.50],
    )

    vo_raw = read_stereo_f64(DOC_WAV)
    vo_seg = apply_raised_cosine_fades(level_rms(vo_raw[: int(round(3.92 * SR))].copy(), target_dbfs=-15.5), fade_in_s=0.03, fade_out_s=0.08)

    n_tot = len(mix)
    t_arr = np.arange(n_tot, dtype=np.float64) / float(SR)
    bed_g = np.ones(n_tot, dtype=np.float64) * 0.72
    bed_g[(t_arr >= 2.58) & (t_arr < 4.90)] = 2.05   # Loud music masking dialogue
    bed_g[(t_arr >= 4.90) & (t_arr < 6.72)] = 0.08   # Instant -28 dB snap auto-duck clean!
    # Smooth 0.40s raised-cosine ramp back from 0.08 -> 0.72 (6.72 -> 7.12s, ZERO audible bump!)
    m_rec = (t_arr >= 6.72) & (t_arr < 7.12)
    u_rec = (t_arr[m_rec] - 6.72) / 0.40
    bed_g[m_rec] = 0.08 + (0.72 - 0.08) * (0.5 - 0.5 * np.cos(np.pi * u_rec))
    win = int(0.025 * SR)
    bed_g = np.convolve(bed_g, np.ones(win) / win, mode="same")
    mix *= bed_g[:, None]

    i0 = int(round(2.65 * SR))
    mix[i0 : i0 + len(vo_seg)] += vo_seg

    # Subtle green confirmation chime when Card #2 auto-ducks at 4.90s
    ch_duck = synth_confirm_chime(587.33, dur_s=0.22, gain=0.075)
    cdi = int(round(4.90 * SR))
    mix[cdi : cdi + len(ch_duck)] += ch_duck

    # Staggered resolution chimes on Card #1 (9.65s), Card #3 (9.95s), and final pass chord (10.12s)
    for ct, fq in [(9.65, 523.25), (9.95, 659.25), (10.12, 783.99)]:
        ch = synth_confirm_chime(fq, dur_s=0.28, gain=0.095)
        ci = int(round(ct * SR))
        mix[ci : ci + min(len(ch), n_tot - ci)] += ch[: min(len(ch), n_tot - ci)]

    # Endcard lock low-end UI confirmation click + warm chime at 11.75s
    ch_end = synth_confirm_chime(440.0, dur_s=0.36, gain=0.085)
    cei = int(round(11.75 * SR))
    mix[cei : cei + min(len(ch_end), n_tot - cei)] += ch_end[: min(len(ch_end), n_tot - cei)]

    for ct, fq in [(0.55, 960.0), (2.55, 920.0), (7.95, 840.0)]:
        tk = synth_ui_tick(freq_hz=fq, dur_s=0.028, gain=0.085)
        ci = int(round(ct * SR))
        mix[ci : ci + len(tk)] += tk

    # Clean 350ms smooth end fade-out so loop never clips!
    mix = apply_raised_cosine_fades(mix, fade_in_s=0.02, fade_out_s=0.35)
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
