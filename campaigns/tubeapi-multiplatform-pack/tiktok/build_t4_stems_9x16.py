"""Build T4 v3: TikTok/Reels/Shorts 9:16 — 100% Unbroken Clean Downbeat Song (5.42->17.22s), 220-Bin Transient-Accurate Waveforms + Live Vertical dB Meters + Tight 1.85s Drums Solo + Warm Ringing Chord Across End Card (14.0s, 60fps)."""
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
    SR,
    apply_raised_cosine_fades,
    level_rms,
    read_stereo_f64,
    render_mp_video,
    synth_ui_tick,
)

STEMS_DIR = Path(r"C:\Projekte\marketing-video-forge\campaigns\tubeapi-song-gen\audio\chorus_stems\htdemucs\song01_chorus_20s")


def smooth_gate(n_tot: int, windows: list[tuple[float, float]], xf_s: float = 0.032) -> np.ndarray:
    g = np.zeros(n_tot, dtype=np.float64)
    xf_n = max(1, int(round(xf_s * SR)))
    for t0, t1 in windows:
        i0, i1 = max(0, int(round(t0 * SR))), min(n_tot, int(round(t1 * SR)))
        if i1 <= i0:
            continue
        seg = np.ones(i1 - i0, dtype=np.float64)
        fi = min(xf_n, len(seg) // 3)
        if i0 > 0 and fi > 1:
            seg[:fi] = 0.5 * (1.0 - np.cos(np.pi * np.linspace(0.0, 1.0, fi)))
        if i1 < n_tot and fi > 1:
            seg[-fi:] = 0.5 * (1.0 + np.cos(np.pi * np.linspace(0.0, 1.0, fi)))
        g[i0:i1] = np.maximum(g[i0:i1], seg)
    return g


def synth_vocal_reverb_tail(src_seg: np.ndarray, tail_s: float = 0.52) -> np.ndarray:
    n_tail = int(round(tail_s * SR))
    out = np.zeros((n_tail, 2), dtype=np.float64)
    src = src_seg[-int(round(0.20 * SR)) :]
    t_arr = np.arange(n_tail, dtype=np.float64) / float(SR)
    env = np.exp(-t_arr / 0.16) * 0.34
    for d_ms, g in [(18, 0.55), (46, 0.42), (82, 0.30), (130, 0.20)]:
        d = int(round(d_ms * SR / 1000.0))
        m = min(len(src), n_tail - d)
        if m > 0:
            out[d : d + m] += src[:m] * (env[d : d + m, None] * g)
    return out


def main() -> None:
    # 100% UNBROKEN downbeat song 5.42->17.22s = 11.80s + 2.20s warm ringing CTA = 14.00s!
    dur_s = 14.00
    song_dur = 11.80
    s0 = int(round(5.42 * SR))
    n_tot, n_song = int(round(dur_s * SR)), int(round(song_dur * SR))

    stems: dict[str, np.ndarray] = {}
    for k in ("vocals", "drums", "bass", "other"):
        raw = read_stereo_f64(STEMS_DIR / f"{k}.wav")
        seg = raw[s0 : s0 + n_song].copy()
        if len(seg) < n_song:
            pad = np.zeros((n_song, 2), dtype=np.float64)
            pad[: len(seg)] = seg
            seg = pad
        stems[k] = seg

    gates = {
        "vocals": smooth_gate(n_song, [(0.00, 3.65), (7.30, song_dur)]),
        "drums":  smooth_gate(n_song, [(0.00, 1.55), (5.45, song_dur)]),
        "bass":   smooth_gate(n_song, [(0.00, 1.55), (3.65, 5.45), (7.30, song_dur)]),
        "other":  smooth_gate(n_song, [(0.00, 1.55), (3.65, 5.45), (7.30, song_dur)]),
    }
    solo_boost = {
        "vocals": 1.0 + 0.42 * smooth_gate(n_song, [(1.55, 3.65)]),
        "drums":  1.0 + 0.52 * smooth_gate(n_song, [(5.45, 7.30)]),
        "bass":   1.0 + 0.28 * smooth_gate(n_song, [(3.65, 5.45)]),
        "other":  1.0 + 0.28 * smooth_gate(n_song, [(3.65, 5.45)]),
    }

    mix = np.zeros((n_tot, 2), dtype=np.float64)
    for k in ("vocals", "drums", "bass", "other"):
        mix[:n_song] += stems[k] * (gates[k] * solo_boost[k])[:, None]

    # Vocal reverb tail + loud warm low-pass harmonic chord ringing cleanly across entire end card (ZERO dead silence!)
    v_tail = synth_vocal_reverb_tail(stems["vocals"], tail_s=0.52)
    ti0 = n_song - int(round(0.06 * SR))
    mix[ti0 : ti0 + min(len(v_tail), n_tot - ti0)] += v_tail[: min(len(v_tail), n_tot - ti0)]

    outro_i0 = int(round(11.45 * SR))
    outro_len = n_tot - outro_i0
    o_s0 = int(round(7.10 * SR))
    outro_raw = read_stereo_f64(STEMS_DIR / "bass.wav")[o_s0 : o_s0 + outro_len] + read_stereo_f64(STEMS_DIR / "other.wav")[o_s0 : o_s0 + outro_len]
    sos_lp = butter(3, 1850.0, btype="lowpass", fs=SR, output="sos")
    outro_warm = apply_raised_cosine_fades(level_rms(sosfiltfilt(sos_lp, outro_raw, axis=0), target_dbfs=-15.5), fade_in_s=0.35, fade_out_s=0.95)
    xf = int(round(0.35 * SR))
    mix[n_song - xf : n_song] *= np.linspace(1.0, 0.0, xf)[:, None]
    mix[outro_i0 : outro_i0 + outro_len] += outro_warm

    mix = apply_raised_cosine_fades(np.tanh(level_rms(mix, target_dbfs=-14.4) / 0.38) * 0.38, fade_in_s=0.025, fade_out_s=0.45)
    for ct, fq in [(1.55, 1550.0), (3.65, 1550.0), (5.45, 1550.0), (7.30, 1550.0), (10.10, 1740.0), (11.80, 1220.0)]:
        tk = synth_ui_tick(freq_hz=fq, dur_s=0.022, gain=0.060)
        i0 = int(round(ct * SR))
        if i0 + len(tk) <= n_tot:
            mix[i0 : i0 + len(tk)] += tk

    # 220-bin transient-accurate peak bars + 60fps live meter envelopes!
    n_frames = int(round(dur_s * FPS))
    hop = SR / float(FPS)
    n_bars = 220
    bar_hop = n_song / float(n_bars)
    env_data, bars_data = {}, {}
    for k in ("vocals", "drums", "bass", "other"):
        mono = np.mean(np.abs(stems[k]), axis=1)
        pk = float(np.percentile(mono, 99.6)) or 1.0
        env_data[k] = [round(min(1.0, float(np.percentile(mono[int(round(f * hop)) : min(n_song, int(round((f + 1) * hop)))], 92)) / (pk * 0.92)), 4) if int(round(f * hop)) < n_song else 0.04 for f in range(n_frames)]
        bars_data[k] = [round(min(1.0, max(0.02, (float(np.percentile(mono[int(round(b * bar_hop)) : min(n_song, int(round((b + 1) * bar_hop)))], 95)) / pk) ** 1.35)), 4) for b in range(n_bars)]

    work = MP_BASE / "work"
    work.mkdir(parents=True, exist_ok=True)
    (work / "t4_stems_data.json").write_text(json.dumps({"env": env_data, "bars": bars_data}), encoding="utf-8")

    render_mp_video(
        html_rel="tiktok/t4_song_stems_9x16.html",
        platform_subdir="tiktok",
        out_name="04_tiktok_song_4stems_solo_9x16.mp4",
        width=1080,
        height=1920,
        dur_s=dur_s,
        mix_stereo=mix,
        target_lufs=-14.0,
    )


if __name__ == "__main__":
    main()
