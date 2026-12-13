"""Build L1 v4: LinkedIn 1:1 Square (1080x1080) — Continuous Smooth Low-Pass Modular Pulse (Zero 4.2s Audio Dropout), Level-Matched Vocal Stem (-21.5 dBFS), Crisp 16.05s Loop (Trimmed 1.15s End Hold + Warm Resolve Chord) (60fps)."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from scipy.signal import butter, sosfiltfilt

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from render_multiplatform import (  # noqa: E402
    FPS,
    MP_BASE,
    MUSIC_DIR,
    SR,
    apply_raised_cosine_fades,
    build_minimal_bed,
    level_rms,
    read_stereo_f64,
    render_mp_video,
    synth_ui_tick,
)

VOICE_WAV = Path(r"C:\Projekte\marketing-video-forge\campaigns\tubeapi-voice-free\voices\v01_whisper.wav")
STEMS_DIR = Path(r"C:\Projekte\marketing-video-forge\campaigns\tubeapi-song-gen\audio\chorus_stems\htdemucs\song01_chorus_20s")


def add_studio_tail(seg: np.ndarray, tail_s: float = 0.24, decay_s: float = 0.085) -> np.ndarray:
    n_tail = int(round(tail_s * SR))
    out = np.zeros((len(seg) + n_tail, 2), dtype=np.float64)
    out[: len(seg)] = seg
    src = seg[-int(round(0.095 * SR)) :]
    t_arr = np.arange(n_tail, dtype=np.float64) / float(SR)
    env = np.exp(-t_arr / decay_s) * 0.26
    for delay_ms, g in [(24, 0.55), (52, 0.35), (84, 0.22)]:
        d = int(round(delay_ms * SR / 1000.0))
        m = min(len(src), n_tail - d)
        if m > 0:
            out[len(seg) + d : len(seg) + d + m] += src[:m] * (env[d : d + m, None] * g)
    return out


def synth_resolve_chord(dur_s: float = 1.40, gain: float = 0.085) -> np.ndarray:
    n = int(round(dur_s * SR))
    t = np.arange(n, dtype=np.float64) / float(SR)
    env = (1.0 - np.exp(-t / 0.020)) * np.exp(-t / 0.65)
    sig = (
        np.sin(2.0 * np.pi * 220.0 * t) * 0.45
        + np.sin(2.0 * np.pi * 329.63 * t) * 0.30
        + np.sin(2.0 * np.pi * 440.0 * t) * 0.25
    ) * env * gain
    return np.stack([sig, sig], axis=-1)


def main() -> None:
    dur_s = 16.05
    n_tot = int(round(dur_s * SR))
    clicks = [
        (2.15, 1400.0),
        (4.25, 1480.0),
        (7.05, 1520.0),
        (8.77, 1580.0),
        (10.60, 1360.0),
        (12.40, 1280.0),
        (12.56, 1380.0),
        (12.72, 1480.0),
        (14.80, 1440.0),
        (15.35, 1740.0),
    ]
    # Start at 0.0s so the punchiest groove spans 0..16.05s continuously with zero quiet breakdown!
    bed = build_minimal_bed(
        MUSIC_DIR / "seedance_sleek_minimal_108bpm.wav",
        dur_s=dur_s,
        start_s=0.0,
        fade_in_s=0.05,
        fade_out_s=0.35,
        clicks_s=clicks,
        whooshes_s=[2.15, 12.38, 14.78],
    )

    sos_lp = butter(4, 340.0, btype="lowpass", fs=SR, output="sos")
    bed_lp = sosfiltfilt(sos_lp, bed, axis=0)
    t_arr = np.arange(n_tot, dtype=np.float64) / float(SR)

    # Smooth low-pass warm cushion underneath [whisper] (NEVER drops to dead silence!)
    lp_mix = np.zeros(n_tot, dtype=np.float64)
    lp_mix[(t_arr >= 4.05) & (t_arr < 7.15)] = 1.0
    win_lp = int(0.18 * SR)
    lp_mix = np.convolve(lp_mix, np.ones(win_lp) / win_lp, mode="same")
    bed_swept = bed * (1.0 - lp_mix[:, None]) + bed_lp * lp_mix[:, None]

    # Gentle -12 dB duck (0.26) during whisper -> subtle 0.08 during isolated music stems -> full 1.0 at QA & Economics!
    g = np.ones(n_tot, dtype=np.float64)
    g[(t_arr >= 4.20) & (t_arr < 7.05)] = 0.26
    g[(t_arr >= 7.05) & (t_arr < 10.60)] = 0.08
    win = int(0.18 * SR)
    g = np.convolve(g, np.ones(win) / win, mode="same")
    mix = bed_swept * g[:, None]

    # Clean whisper onset 2.38..4.38s
    v_raw = read_stereo_f64(VOICE_WAV)
    v_seg = apply_raised_cosine_fades(
        level_rms(v_raw[int(round(2.38 * SR)) : min(len(v_raw), int(round(4.38 * SR)))].copy(), target_dbfs=-15.0),
        fade_in_s=0.03,
        fade_out_s=0.07,
    )
    vi0 = int(round(4.45 * SR))
    mix[vi0 : vi0 + len(v_seg)] += v_seg

    # Level-matched VOCALS.WAV (-21.2 dBFS -> zero loudness jump from whisper!) + lush 240ms tail
    voc_core = apply_raised_cosine_fades(
        level_rms(read_stereo_f64(STEMS_DIR / "vocals.wav")[int(round(5.28 * SR)) : int(round(6.88 * SR))].copy(), target_dbfs=-21.2),
        fade_in_s=0.08,
        fade_out_s=0.06,
    )
    voc_seg = add_studio_tail(voc_core, tail_s=0.24, decay_s=0.085)
    sv0 = int(round(7.15 * SR))
    mix[sv0 : sv0 + min(len(voc_seg), n_tot - sv0)] += voc_seg[: min(len(voc_seg), n_tot - sv0)]

    # Smooth drum fade-out at 10.60s (150ms raised-cosine so groove never stops mid-hit!)
    drm_seg = apply_raised_cosine_fades(
        level_rms(read_stereo_f64(STEMS_DIR / "drums.wav")[int(round(11.15 * SR)) : int(round(12.98 * SR))].copy(), target_dbfs=-16.0),
        fade_in_s=0.03,
        fade_out_s=0.15,
    )
    sd0 = int(round(8.77 * SR))
    mix[sd0 : sd0 + min(len(drm_seg), n_tot - sd0)] += drm_seg[: min(len(drm_seg), n_tot - sd0)]

    # Crisp click + warm harmonic chord resolve under tightened 1.25s CTA end card
    tk_end = synth_ui_tick(freq_hz=1180.0, dur_s=0.028, gain=0.085)
    ei = int(round(14.80 * SR))
    mix[ei : ei + len(tk_end)] += tk_end
    ch = synth_resolve_chord(dur_s=min(1.22, dur_s - 14.80), gain=0.088)
    mix[ei : ei + min(len(ch), n_tot - ei)] += ch[: min(len(ch), n_tot - ei)]

    mix = apply_raised_cosine_fades(np.tanh(mix / 0.34) * 0.34, fade_in_s=0.02, fade_out_s=0.28)

    n_frames = int(round(dur_s * FPS))
    hop = SR / float(FPS)
    voice_bus = np.zeros((n_tot, 2), dtype=np.float64); voice_bus[vi0 : vi0 + len(v_seg)] = v_seg
    voc_bus = np.zeros((n_tot, 2), dtype=np.float64); voc_bus[sv0 : sv0 + min(len(voc_seg), n_tot - sv0)] = voc_seg[: min(len(voc_seg), n_tot - sv0)]
    drm_bus = np.zeros((n_tot, 2), dtype=np.float64); drm_bus[sd0 : sd0 + min(len(drm_seg), n_tot - sd0)] = drm_seg[: min(len(drm_seg), n_tot - sd0)]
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

    work = MP_BASE / "work"
    work.mkdir(parents=True, exist_ok=True)
    (work / "l1_audio_env.json").write_text(
        json.dumps({"voice_env": env_60(voice_bus), "stem_env": {"vocals": env_60(voc_bus), "drums": env_60(drm_bus), "bass": env_60(bass_raw), "other": env_60(other_raw)}}),
        encoding="utf-8",
    )

    render_mp_video(
        html_rel="linkedin/l1_cto_stack_1x1.html",
        platform_subdir="linkedin",
        out_name="01_linkedin_5apis_to_1_cto_1x1.mp4",
        width=1080,
        height=1080,
        dur_s=dur_s,
        mix_stereo=mix,
        target_lufs=-14.2,
    )


if __name__ == "__main__":
    main()
