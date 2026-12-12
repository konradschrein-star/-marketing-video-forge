"""Build T4: TikTok/Reels/Shorts 9:16 (1080x1920) — Live 4-Stem DAW Solo Proof with Warm Ringing Outro (17.0s, 60fps)."""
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


def main() -> None:
    dur_s = 15.80
    song_dur = 13.30
    src_t0 = 4.45
    n_tot, n_song, s0 = int(round(dur_s * SR)), int(round(song_dur * SR)), int(round(src_t0 * SR))

    stems = {k: read_stereo_f64(STEMS_DIR / f"{k}.wav")[s0 : s0 + n_song].copy() for k in ("vocals", "drums", "bass", "other")}
    gates = {
        "vocals": smooth_gate(n_song, [(0.00, 2.55), (9.00, song_dur)]),
        "drums":  smooth_gate(n_song, [(0.00, 0.85), (6.50, song_dur)]),
        "bass":   smooth_gate(n_song, [(0.00, 0.85), (2.55, 6.50), (9.00, song_dur)]),
        "other":  smooth_gate(n_song, [(0.00, 0.85), (2.55, 6.50), (9.00, song_dur)]),
    }
    solo_boost = {
        "vocals": 1.0 + 0.45 * smooth_gate(n_song, [(0.85, 2.55)]),
        "drums":  1.0 + 0.55 * smooth_gate(n_song, [(6.50, 9.00)]),
        "bass":   1.0 + 0.28 * smooth_gate(n_song, [(2.55, 6.50)]),
        "other":  1.0 + 0.28 * smooth_gate(n_song, [(2.55, 6.50)]),
    }

    mix = np.zeros((n_tot, 2), dtype=np.float64)
    for k in ("vocals", "drums", "bass", "other"):
        mix[:n_song] += stems[k] * (gates[k] * solo_boost[k])[:, None]

    outro_i0 = int(round(12.95 * SR))
    outro_len = n_tot - outro_i0
    o_s0 = int(round(7.10 * SR))
    outro_raw = read_stereo_f64(STEMS_DIR / "bass.wav")[o_s0 : o_s0 + outro_len] + read_stereo_f64(STEMS_DIR / "other.wav")[o_s0 : o_s0 + outro_len]
    sos_lp = butter(3, 1400.0, btype="lowpass", fs=SR, output="sos")
    outro_warm = apply_raised_cosine_fades(level_rms(sosfiltfilt(sos_lp, outro_raw, axis=0), target_dbfs=-19.0), fade_in_s=0.35, fade_out_s=1.80)
    xf = int(round(0.35 * SR))
    mix[n_song - xf : n_song] *= np.linspace(1.0, 0.0, xf)[:, None]
    mix[outro_i0 : outro_i0 + outro_len] += outro_warm

    mix = apply_raised_cosine_fades(np.tanh(level_rms(mix, target_dbfs=-14.4) / 0.58) * 0.58, fade_in_s=0.05, fade_out_s=0.65)
    for ct, fq in [(0.85, 1550.0), (2.55, 1550.0), (6.50, 1550.0), (9.00, 1550.0), (10.90, 1720.0), (13.30, 1180.0)]:
        tk = synth_ui_tick(freq_hz=fq, dur_s=0.022, gain=0.055)
        i0 = int(round(ct * SR))
        mix[i0 : i0 + len(tk)] += tk

    n_bars = 124
    bar_hop = n_song / float(n_bars)
    bars_data = {}
    for k in ("vocals", "drums", "bass", "other"):
        arr = stems[k]
        pk = float(np.percentile(np.abs(arr), 99.5)) or 1.0
        bars_data[k] = [round(min(1.0, float(np.sqrt(np.mean(arr[int(round(b * bar_hop)) : min(n_song, int(round((b + 1) * bar_hop)))] ** 2))) / (pk * 0.52)), 4) for b in range(n_bars)]

    work = MP_BASE / "work"
    work.mkdir(parents=True, exist_ok=True)
    (work / "t4_stems_data.json").write_text(json.dumps({"bars": bars_data}), encoding="utf-8")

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
