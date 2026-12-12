"""Build V5 v7: 5 APIs to 1 Key Flagship — Frame-0 RGBA Explosion + Smooth Whisper-to-Vocals (-3.5dB) & Vocal Tail + Dimmed-Inactive Code Execution + Punchy Mobile-Readable Economics + 2.4s Interactive CTA (17.2s, 60fps)."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from scipy.signal import butter, sosfiltfilt

sys.path.insert(0, str(Path(__file__).resolve().parent))
from render_common import (  # noqa: E402
    FPS,
    MUSIC_DIR,
    SR,
    WORK_DIR,
    apply_raised_cosine_fades,
    build_minimal_bed,
    level_rms,
    read_stereo_f64,
    render_html_video,
    synth_ui_tick,
)

VOICE_WAV = Path(r"C:\Projekte\marketing-video-forge\campaigns\tubeapi-voice-free\voices\v01_whisper.wav")
STEMS_DIR = Path(r"C:\Projekte\marketing-video-forge\campaigns\tubeapi-song-gen\audio\chorus_stems\htdemucs\song01_chorus_20s")


def add_studio_tail(seg: np.ndarray, tail_s: float = 0.22, decay_s: float = 0.075) -> np.ndarray:
    """Add a gentle stereo room-tail overhang so vocal stem transitions never chop dryly."""
    n_tail = int(round(tail_s * SR))
    out = np.zeros((len(seg) + n_tail, 2), dtype=np.float64)
    out[: len(seg)] = seg
    # Feed last 85ms of vocal energy into two slightly offset damped taps
    src = seg[-int(round(0.095 * SR)) :]
    t_arr = np.arange(n_tail, dtype=np.float64) / float(SR)
    env = np.exp(-t_arr / decay_s) * 0.26
    for delay_ms, g in [(24, 0.55), (52, 0.35), (84, 0.22)]:
        d = int(round(delay_ms * SR / 1000.0))
        m = min(len(src), n_tail - d)
        if m > 0:
            out[len(seg) + d : len(seg) + d + m] += src[:m] * (env[d : d + m, None] * g)
    return out


def main() -> None:
    dur_s = 17.20
    n_tot = int(round(dur_s * SR))
    # 0.00 -> 2.15s: 01 4K LAYERS (Frame-0 4-layer RGBA explosion!)
    # 2.15 -> 4.25s: 02 VIDEO (Seedance 2.5 floating astronaut + live 200 OK badge)
    # 4.25 -> 7.05s: 03 VOICES (0.35s smooth low-pass sweep into whisper 4.45->6.45s + generous 0.60s calm breath tail!)
    # 7.05 -> 10.60s: 04 4 STEMS (VOCALS pulled -3.5dB to -17.3dBFS w/ 60ms fade-in + 220ms studio tail -> booming DRUMS!)
    # 10.60 -> 12.40s: 05 ANALYSIS (aligned <15s timestamps: 00:02.1, 00:06.4, 00:11.8)
    # 12.40 -> 14.80s: Unified Dark Economics (2.40s bold mobile-legible 1-line subtext!)
    # 14.80 -> 17.20s: Brand Lock CTA (2.40s generous hold + interactive cursor click at 15.85s + 350ms smooth fade-out!)
    clicks = [
        (2.15, 1400.0),
        (4.25, 1480.0),
        (7.05, 1520.0),
        (8.77, 1580.0),
        (10.60, 1360.0),
        (12.40, 1280.0),
        (14.80, 1440.0),
        (15.85, 1660.0),  # CTA button click micro-interaction!
    ]
    bed = build_minimal_bed(
        track_wav=MUSIC_DIR / "seedance_sleek_minimal_108bpm.wav",
        dur_s=dur_s,
        start_s=2.0,
        fade_in_s=0.06,
        fade_out_s=0.45,
        clicks_s=clicks,
        whooshes_s=[2.15],
    )

    sos_lp = butter(4, 380.0, btype="lowpass", fs=SR, output="sos")
    bed_lp = sosfiltfilt(sos_lp, bed, axis=0)

    t_arr = np.arange(n_tot, dtype=np.float64) / float(SR)
    lp_mix = np.zeros(n_tot, dtype=np.float64)
    m_lp = (t_arr >= 3.90) & (t_arr < 4.35)
    lp_mix[m_lp] = np.clip((t_arr[m_lp] - 3.90) / 0.35, 0.0, 1.0)
    bed_swept = bed * (1.0 - lp_mix[:, None]) + bed_lp * lp_mix[:, None]

    # Smooth 0.24s cosine ramp out before whisper & smooth ramp back in at 10.60s
    g = np.ones(n_tot, dtype=np.float64)
    g[(t_arr >= 4.25) & (t_arr < 10.60)] = 0.0
    win = int(0.20 * SR)
    g = np.convolve(g, np.ones(win) / win, mode="same")
    mix = bed_swept * g[:, None]

    # Clean whisper (2.38->4.38s = 2.00s) at 4.45 -> 6.45s -> FULL 0.60s calm breath tail before vocals!
    v_raw = read_stereo_f64(VOICE_WAV)
    v_seg = apply_raised_cosine_fades(
        level_rms(v_raw[int(round(2.38 * SR)) : min(len(v_raw), int(round(4.38 * SR)))].copy(), target_dbfs=-14.6),
        fade_in_s=0.03,
        fade_out_s=0.07,
    )
    vi0 = int(round(4.45 * SR))
    mix[vi0 : vi0 + len(v_seg)] += v_seg

    # VOCALS.WAV pulled -3.5 dB (-17.2 dBFS) with smooth 60ms fade-in + 220ms studio room tail (ZERO headphone startle!)
    voc_core = apply_raised_cosine_fades(
        level_rms(read_stereo_f64(STEMS_DIR / "vocals.wav")[int(round(5.28 * SR)) : int(round(6.98 * SR))].copy(), target_dbfs=-17.2),
        fade_in_s=0.06,
        fade_out_s=0.05,
    )
    voc_seg = add_studio_tail(voc_core, tail_s=0.22, decay_s=0.075)
    sv0 = int(round(7.05 * SR))
    mix[sv0 : sv0 + min(len(voc_seg), n_tot - sv0)] += voc_seg[: min(len(voc_seg), n_tot - sv0)]

    # Booming DRUMS.WAV (11.15->12.91s) leveled smoothly (-15.0 dBFS) at 8.77 -> 10.53s
    drm_seg = apply_raised_cosine_fades(
        level_rms(read_stereo_f64(STEMS_DIR / "drums.wav")[int(round(11.15 * SR)) : int(round(12.91 * SR))].copy(), target_dbfs=-15.0),
        fade_in_s=0.03,
        fade_out_s=0.06,
    )
    sd0 = int(round(8.77 * SR))
    mix[sd0 : sd0 + len(drm_seg)] += drm_seg

    tk_end = synth_ui_tick(freq_hz=880.0, dur_s=0.035, gain=0.075)
    ei = int(round(14.80 * SR))
    mix[ei : ei + len(tk_end)] += tk_end

    mix = apply_raised_cosine_fades(mix, fade_in_s=0.02, fade_out_s=0.38)
    mix = np.tanh(mix / 0.34) * 0.34

    n_frames = int(round(dur_s * FPS))
    hop = SR / float(FPS)
    voice_bus = np.zeros((n_tot, 2), dtype=np.float64); voice_bus[vi0 : vi0 + len(v_seg)] = v_seg
    voc_bus = np.zeros((n_tot, 2), dtype=np.float64); voc_bus[sv0 : sv0 + min(len(voc_seg), n_tot - sv0)] = voc_seg[: min(len(voc_seg), n_tot - sv0)]
    drm_bus = np.zeros((n_tot, 2), dtype=np.float64); drm_bus[sd0 : sd0 + len(drm_seg)] = drm_seg
    bass_raw = read_stereo_f64(STEMS_DIR / "bass.wav")
    other_raw = read_stereo_f64(STEMS_DIR / "other.wav")

    def env_60(buf: np.ndarray) -> list[float]:
        pk = float(np.percentile(np.abs(buf), 99.5)) or 1.0
        return [
            round(min(1.0, float(np.sqrt(np.mean(buf[int(round(f * hop)) : min(len(buf), int(round((f + 1) * hop)))] ** 2))) / (pk * 0.48)), 4)
            if int(round(f * hop)) < len(buf)
            else 0.10
            for f in range(n_frames)
        ]

    WORK_DIR.mkdir(parents=True, exist_ok=True)
    (WORK_DIR / "v5_audio_env.json").write_text(
        json.dumps({"voice_env": env_60(voice_bus), "stem_env": {"vocals": env_60(voc_bus), "drums": env_60(drm_bus), "bass": env_60(bass_raw), "other": env_60(other_raw)}}),
        encoding="utf-8",
    )

    render_html_video(
        html_rel="v5_five_to_one.html",
        out_name="05_five_apis_to_one_workflow_16x9.mp4",
        dur_s=dur_s,
        mix_stereo=mix,
        target_lufs=-14.2,
    )


if __name__ == "__main__":
    main()
