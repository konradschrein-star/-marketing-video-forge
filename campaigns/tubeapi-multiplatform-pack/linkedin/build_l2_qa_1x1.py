"""Build L2: LinkedIn 1:1 Square (1080x1080) — Automated Video QA Proof with Empty-Until-Found + True Loud-to--20dB Documentary Auto-Duck + Unified Dark Endcard (14.4s, 60fps)."""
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


def main() -> None:
    dur_s = 14.40
    clicks = [(0.80, 1420.0), (1.70, 960.0), (3.70, 920.0), (6.05, 1620.0), (8.20, 1340.0), (9.10, 840.0), (12.50, 1280.0)]
    mix = build_minimal_bed(MUSIC_DIR / "seedance_sleek_minimal_108bpm.wav", dur_s=dur_s, start_s=2.0, fade_in_s=0.08, fade_out_s=0.65, clicks_s=clicks, whooshes_s=[1.65, 10.60])

    vo_seg = apply_raised_cosine_fades(level_rms(read_stereo_f64(DOC_WAV)[: int(round(3.92 * SR))].copy(), target_dbfs=-15.5), fade_in_s=0.03, fade_out_s=0.08)
    n_tot = len(mix)
    t_arr = np.arange(n_tot, dtype=np.float64) / float(SR)
    bed_g = np.ones(n_tot, dtype=np.float64) * 0.72
    bed_g[(t_arr >= 3.72) & (t_arr < 6.05)] = 2.05
    bed_g[(t_arr >= 6.05) & (t_arr < 8.20)] = 0.08
    win = int(0.03 * SR)
    bed_g = np.convolve(bed_g, np.ones(win) / win, mode="same")
    mix *= bed_g[:, None]

    i0 = int(round(3.82 * SR))
    mix[i0 : i0 + len(vo_seg)] += vo_seg
    for ct, fq in [(10.75, 523.25), (10.92, 659.25), (11.09, 783.99)]:
        ch = synth_confirm_chime(fq, dur_s=0.28, gain=0.10)
        ci = int(round(ct * SR))
        mix[ci : ci + min(len(ch), n_tot - ci)] += ch[: min(len(ch), n_tot - ci)]
    for ct, fq in [(1.70, 960.0), (3.70, 920.0), (9.10, 840.0)]:
        tk = synth_ui_tick(freq_hz=fq, dur_s=0.028, gain=0.085)
        ci = int(round(ct * SR))
        mix[ci : ci + len(tk)] += tk
    mix = np.tanh(mix / 0.36) * 0.36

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
