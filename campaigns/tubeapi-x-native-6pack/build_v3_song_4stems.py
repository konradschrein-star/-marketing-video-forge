"""Build V3 v7: Song Gen Live 4-Stem DAW — 100% Unbroken Clean Downbeat Song (5.42->17.22s), Aligned /v1/music/jobs/{id}/stems Route, 320ms Vocal Reverb Tail, 2.2s Animated JSON Highlight & 2.5s CTA (16.5s, 60fps)."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from scipy.signal import butter, sosfiltfilt

sys.path.insert(0, str(Path(__file__).resolve().parent))
from render_common import (  # noqa: E402
    FPS,
    SR,
    WORK_DIR,
    apply_raised_cosine_fades,
    level_rms,
    read_stereo_f64,
    render_html_video,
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


def synth_vocal_reverb_tail(src_seg: np.ndarray, tail_s: float = 0.42) -> np.ndarray:
    """Gentle stereo studio plate/delay decay ringing over the 11.80s JSON transition."""
    n_tail = int(round(tail_s * SR))
    out = np.zeros((n_tail, 2), dtype=np.float64)
    src = src_seg[-int(round(0.18 * SR)) :]
    t_arr = np.arange(n_tail, dtype=np.float64) / float(SR)
    env = np.exp(-t_arr / 0.13) * 0.30
    for d_ms, g in [(18, 0.55), (46, 0.40), (82, 0.28), (125, 0.18)]:
        d = int(round(d_ms * SR / 1000.0))
        m = min(len(src), n_tail - d)
        if m > 0:
            out[d : d + m] += src[:m] * (env[d : d + m, None] * g)
    return out


def main() -> None:
    # 100% UNBROKEN real generated song slice: 5.42 -> 17.22s = 11.80s (ZERO internal audio splice!)
    # 0.00 -> 1.55s (5.42->6.97s): FULL MIX starts cleanly on downbeat "Watch the skylight glow!"
    # 1.55 -> 3.85s (6.97->9.27s): SOLO VOCALS.WAV ("Turn the volume high!")
    # 3.85 -> 5.75s (9.27->11.17s): SOLO BASS + SYNTHS (lush harmonic groove)
    # 5.75 -> 8.15s (11.17->13.57s): SOLO DRUMS.WAV (booming 4-on-the-floor buildup)
    # 8.15 -> 11.80s (13.57->17.22s): FULL MIX DROP ("Every beat is ours tonight!" finishes cleanly at 11.62s + reverb tail!)
    # 11.80 -> 14.00s (2.20s): Live JSON REST payload with animated line highlight sweep
    # 14.00 -> 16.50s (2.50s): Crisp Brand Lock CTA over warm low-pass synth chord ring-out!
    dur_s = 16.50
    song_dur = 11.80
    s0 = int(round(5.42 * SR))
    n_song = int(round(song_dur * SR))
    n_tot = int(round(dur_s * SR))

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
        "vocals": smooth_gate(n_song, [(0.00, 3.85), (8.15, song_dur)]),
        "drums":  smooth_gate(n_song, [(0.00, 1.55), (5.75, song_dur)]),
        "bass":   smooth_gate(n_song, [(0.00, 1.55), (3.85, 5.75), (8.15, song_dur)]),
        "other":  smooth_gate(n_song, [(0.00, 1.55), (3.85, 5.75), (8.15, song_dur)]),
    }
    solo_boost = {
        "vocals": 1.0 + 0.42 * smooth_gate(n_song, [(1.55, 3.85)]),
        "drums":  1.0 + 0.52 * smooth_gate(n_song, [(5.75, 8.15)]),
        "bass":   1.0 + 0.28 * smooth_gate(n_song, [(3.85, 5.75)]),
        "other":  1.0 + 0.28 * smooth_gate(n_song, [(3.85, 5.75)]),
    }

    mix = np.zeros((n_tot, 2), dtype=np.float64)
    for k in ("vocals", "drums", "bass", "other"):
        mix[:n_song] += stems[k] * (gates[k] * solo_boost[k])[:, None]

    # Studio plate reverb overhang on final "tonight!" vocal across the 11.80s JSON cut
    v_tail = synth_vocal_reverb_tail(stems["vocals"], tail_s=0.42)
    t_i0 = n_song - int(round(0.06 * SR))
    mix[t_i0 : t_i0 + min(len(v_tail), n_tot - t_i0)] += v_tail[: min(len(v_tail), n_tot - t_i0)]

    # Warm low-pass filtered bass + synth harmonic chord ring-out across JSON card + CTA (11.45 -> 16.50s)!
    outro_i0 = int(round(11.45 * SR))
    outro_len = n_tot - outro_i0
    o_s0 = int(round(7.10 * SR))
    outro_raw = read_stereo_f64(STEMS_DIR / "bass.wav")[o_s0 : o_s0 + outro_len] + read_stereo_f64(STEMS_DIR / "other.wav")[o_s0 : o_s0 + outro_len]
    sos_lp = butter(3, 1800.0, btype="lowpass", fs=SR, output="sos")
    outro_warm = apply_raised_cosine_fades(level_rms(sosfiltfilt(sos_lp, outro_raw, axis=0), target_dbfs=-16.0), fade_in_s=0.35, fade_out_s=1.30)
    xf = int(round(0.35 * SR))
    mix[n_song - xf : n_song] *= np.linspace(1.0, 0.0, xf)[:, None]
    mix[outro_i0 : outro_i0 + outro_len] += outro_warm

    mix = apply_raised_cosine_fades(np.tanh(level_rms(mix, target_dbfs=-14.4) / 0.38) * 0.38, fade_in_s=0.025, fade_out_s=0.45)
    for ct, fq in [(1.55, 1550.0), (3.85, 1550.0), (4.10, 1620.0), (5.75, 1550.0), (8.15, 1550.0), (10.50, 1740.0), (11.80, 1320.0), (14.00, 1200.0)]:
        tk = synth_ui_tick(freq_hz=fq, dur_s=0.022, gain=0.058)
        i0 = int(round(ct * SR))
        mix[i0 : i0 + len(tk)] += tk

    n_frames = int(round(dur_s * FPS))
    hop = SR / float(FPS)
    n_bars = 148
    bar_hop = n_song / float(n_bars)
    env_data, bars_data = {}, {}
    for k in ("vocals", "drums", "bass", "other"):
        arr = stems[k]
        pk = float(np.percentile(np.abs(arr), 99.5)) or 1.0
        env_data[k] = [round(min(1.0, float(np.sqrt(np.mean(arr[int(round(f * hop)) : min(n_song, int(round((f + 1) * hop)))] ** 2))) / (pk * 0.55)), 4) if int(round(f * hop)) < n_song else 0.08 for f in range(n_frames)]
        bars_data[k] = [round(min(1.0, float(np.sqrt(np.mean(arr[int(round(b * bar_hop)) : min(n_song, int(round((b + 1) * bar_hop)))] ** 2))) / (pk * 0.52)), 4) for b in range(n_bars)]

    WORK_DIR.mkdir(parents=True, exist_ok=True)
    (WORK_DIR / "v3_stems_data.json").write_text(json.dumps({"env": env_data, "bars": bars_data}), encoding="utf-8")

    render_html_video(
        html_rel="v3_song_4stems_daw.html",
        out_name="03_song_gen_live_4stems_daw_16x9.mp4",
        dur_s=dur_s,
        mix_stereo=mix,
        target_lufs=-14.0,
    )


if __name__ == "__main__":
    main()
