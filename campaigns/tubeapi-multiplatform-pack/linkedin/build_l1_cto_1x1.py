"""Build L1: LinkedIn 1:1 Square (1080x1080) — B2B CTO/Agency Direct Frame-0 Unified Stack + Animated Economics (15.6s, 60fps)."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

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


def main() -> None:
    dur_s = 15.60
    n_tot = int(round(dur_s * SR))
    clicks = [(2.10, 1400.0), (4.30, 1480.0), (6.85, 1520.0), (8.56, 1580.0), (10.45, 1360.0), (12.25, 1280.0), (14.10, 1440.0)]
    bed = build_minimal_bed(MUSIC_DIR / "seedance_sleek_minimal_108bpm.wav", dur_s=dur_s, start_s=2.0, fade_in_s=0.06, fade_out_s=0.75, clicks_s=clicks, whooshes_s=[2.10])

    t_arr = np.arange(n_tot, dtype=np.float64) / float(SR)
    g = np.ones(n_tot, dtype=np.float64)
    g[(t_arr >= 4.28) & (t_arr < 10.45)] = 0.0
    win = int(0.05 * SR)
    g = np.convolve(g, np.ones(win) / win, mode="same")
    mix = bed * g[:, None]

    v_raw = read_stereo_f64(VOICE_WAV)
    v_seg = apply_raised_cosine_fades(level_rms(v_raw[int(round(2.18 * SR)) : min(len(v_raw), int(round(4.35 * SR)))].copy(), target_dbfs=-14.2), fade_in_s=0.025, fade_out_s=0.06)
    vi0 = int(round(4.36 * SR))
    mix[vi0 : vi0 + len(v_seg)] += v_seg

    voc_seg = apply_raised_cosine_fades(level_rms(read_stereo_f64(STEMS_DIR / "vocals.wav")[int(round(5.28 * SR)) : int(round(6.98 * SR))].copy(), target_dbfs=-13.8), fade_in_s=0.025, fade_out_s=0.035)
    sv0 = int(round(6.88 * SR))
    mix[sv0 : sv0 + len(voc_seg)] += voc_seg

    drm_seg = apply_raised_cosine_fades(level_rms(read_stereo_f64(STEMS_DIR / "drums.wav")[int(round(11.15 * SR)) : int(round(12.92 * SR))].copy(), target_dbfs=-13.8), fade_in_s=0.025, fade_out_s=0.05)
    sd0 = int(round(8.56 * SR))
    mix[sd0 : sd0 + len(drm_seg)] += drm_seg

    tk_end = synth_ui_tick(freq_hz=880.0, dur_s=0.035, gain=0.07)
    ei = int(round(14.10 * SR))
    mix[ei : ei + len(tk_end)] += tk_end
    mix = np.tanh(mix / 0.34) * 0.34

    n_frames = int(round(dur_s * FPS))
    hop = SR / float(FPS)
    voice_bus = np.zeros((n_tot, 2), dtype=np.float64); voice_bus[vi0 : vi0 + len(v_seg)] = v_seg
    voc_bus = np.zeros((n_tot, 2), dtype=np.float64); voc_bus[sv0 : sv0 + len(voc_seg)] = voc_seg
    drm_bus = np.zeros((n_tot, 2), dtype=np.float64); drm_bus[sd0 : sd0 + len(drm_seg)] = drm_seg
    bass_raw = read_stereo_f64(STEMS_DIR / "bass.wav")
    other_raw = read_stereo_f64(STEMS_DIR / "other.wav")

    def env_60(buf: np.ndarray) -> list[float]:
        pk = float(np.percentile(np.abs(buf), 99.5)) or 1.0
        return [round(min(1.0, float(np.sqrt(np.mean(buf[int(round(f * hop)) : min(len(buf), int(round((f + 1) * hop)))] ** 2))) / (pk * 0.48)), 4) if int(round(f * hop)) < len(buf) else 0.10 for f in range(n_frames)]

    work = MP_BASE / "work"
    work.mkdir(parents=True, exist_ok=True)
    (work / "l1_audio_env.json").write_text(json.dumps({"voice_env": env_60(voice_bus), "stem_env": {"vocals": env_60(voc_bus), "drums": env_60(drm_bus), "bass": env_60(bass_raw), "other": env_60(other_raw)}}), encoding="utf-8")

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
