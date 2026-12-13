"""Build V3 v8: Song Gen Live 4-Stem DAW — 280-Bin Transient-Accurate Waveforms + Tighter Solos (Earlier Full Drop at 7.30s) + Honest 'ISOLATED LEAD VOCAL' + 4.2s Latency Proof + Tactile JSON Clicks + Smooth Reverb Tail (16.5s, 60fps)."""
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


def synth_vocal_reverb_tail(src_seg: np.ndarray, tail_s: float = 0.52) -> np.ndarray:
    n_tail = int(round(tail_s * SR))
    out = np.zeros((n_tail, 2), dtype=np.float64)
    src = src_seg[-int(round(0.20 * SR)) :]
    t_arr = np.arange(n_tail, dtype=np.float64) / float(SR)
    env = np.exp(-t_arr / 0.16) * 0.32
    for d_ms, g in [(18, 0.55), (46, 0.42), (82, 0.30), (130, 0.20)]:
        d = int(round(d_ms * SR / 1000.0))
        m = min(len(src), n_tail - d)
        if m > 0:
            out[d : d + m] += src[:m] * (env[d : d + m, None] * g)
    return out


def main() -> None:
    # 100% UNBROKEN real song 5.42 -> 17.22s = 11.80s, tightened solo pacing so FULL MIX DROP hits 0.85s earlier at 7.30s!
    # 0.00 -> 1.55s: FULL MIX ("Watch the skylight glow!")
    # 1.55 -> 3.65s (2.10s): SOLO VOCALS.WAV ("Turn the volume high!")
    # 3.65 -> 5.45s (1.80s): SOLO BASS + SYNTHS (lush harmonic groove)
    # 5.45 -> 7.30s (1.85s): SOLO DRUMS.WAV (tight punchy transient kit!)
    # 7.30 -> 11.80s: FULL MIX DROP ("...the signal, every beat is ours tonight!" + ZIP export at 10.30s)
    # 11.80 -> 14.00s: Live JSON REST payload w/ tactile keystroke click on every highlighted line!
    # 14.00 -> 16.50s: Crisp Brand Lock CTA w/ extended warm low-pass chord tail fading smoothly to 16.50s!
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
        "vocals": smooth_gate(n_song, [(0.00, 3.80), (7.35, song_dur)], xf_s=0.042),
        "drums":  smooth_gate(n_song, [(0.00, 0.90), (5.65, song_dur)], xf_s=0.040),
        "bass":   smooth_gate(n_song, [(0.00, 0.90), (3.78, 5.65), (7.35, song_dur)], xf_s=0.040),
        "other":  smooth_gate(n_song, [(0.00, 0.90), (4.35, 5.65), (7.35, song_dur)], xf_s=0.042),
    }
    solo_boost = {
        "vocals": 1.0 + 0.42 * smooth_gate(n_song, [(0.90, 3.80)], xf_s=0.042),
        "drums":  1.0 + 0.52 * smooth_gate(n_song, [(5.65, 7.35)], xf_s=0.040),
        "bass":   1.0 + 0.36 * smooth_gate(n_song, [(3.78, 4.35)], xf_s=0.040) + 0.28 * smooth_gate(n_song, [(4.35, 5.65)], xf_s=0.040),
        "other":  1.0 + 0.28 * smooth_gate(n_song, [(4.35, 5.65)], xf_s=0.042),
    }

    mix = np.zeros((n_tot, 2), dtype=np.float64)
    for k in ("vocals", "drums", "bass", "other"):
        mix[:n_song] += stems[k] * (gates[k] * solo_boost[k])[:, None]

    # Natural reverb tail right when vocal solo hands off to bass at 3.80s (zero hard vocal chop!)
    v_mid_tail = synth_vocal_reverb_tail(stems["vocals"][: int(round(3.80 * SR))], tail_s=0.32)
    vm0 = int(round(3.76 * SR))
    mix[vm0 : vm0 + min(len(v_mid_tail), n_tot - vm0)] += v_mid_tail[: min(len(v_mid_tail), n_tot - vm0)] * 0.72

    v_tail = synth_vocal_reverb_tail(stems["vocals"], tail_s=0.52)
    t_i0 = n_song - int(round(0.06 * SR))
    mix[t_i0 : t_i0 + min(len(v_tail), n_tot - t_i0)] += v_tail[: min(len(v_tail), n_tot - t_i0)]

    # Warm extended harmonic chord tail fading smoothly across 11.45 -> 16.50s (ZERO abrupt cut!)
    outro_i0 = int(round(11.45 * SR))
    outro_len = n_tot - outro_i0
    o_s0 = int(round(7.10 * SR))
    outro_raw = read_stereo_f64(STEMS_DIR / "bass.wav")[o_s0 : o_s0 + outro_len] + read_stereo_f64(STEMS_DIR / "other.wav")[o_s0 : o_s0 + outro_len]
    sos_lp = butter(3, 1850.0, btype="lowpass", fs=SR, output="sos")
    outro_warm = apply_raised_cosine_fades(level_rms(sosfiltfilt(sos_lp, outro_raw, axis=0), target_dbfs=-15.8), fade_in_s=0.35, fade_out_s=1.80)
    xf = int(round(0.35 * SR))
    mix[n_song - xf : n_song] *= np.linspace(1.0, 0.0, xf)[:, None]
    mix[outro_i0 : outro_i0 + outro_len] += outro_warm

    mix = apply_raised_cosine_fades(np.tanh(level_rms(mix, target_dbfs=-14.4) / 0.38) * 0.38, fade_in_s=0.025, fade_out_s=0.65)
    # Crisp audible tactile micro-clicks on every DAW solo click + JSON highlight sweep + CTA lock!
    clicks = [
        (0.90, 1550.0), (3.78, 1550.0), (4.35, 1660.0), (5.65, 1550.0), (7.35, 1550.0), (9.95, 1740.0),
        (11.30, 1320.0), (11.80, 1760.0), (12.30, 1820.0), (12.80, 1780.0), (13.30, 1860.0),
        (14.00, 1200.0), (15.10, 1660.0),
    ]
    for ct, fq in clicks:
        tk = synth_ui_tick(freq_hz=fq, dur_s=0.024, gain=0.088)
        i0 = int(round(ct * SR))
        if i0 + len(tk) <= n_tot:
            mix[i0 : i0 + len(tk)] += tk

    # High-resolution 280-bin peak-transient waveforms so EVERY vocal breath & kick/snare hit matches audio 1:1!
    n_frames = int(round(dur_s * FPS))
    hop = SR / float(FPS)
    n_bars = 280
    bar_hop = n_song / float(n_bars)
    env_data, bars_data = {}, {}
    for k in ("vocals", "drums", "bass", "other"):
        arr = stems[k]
        mono = np.mean(np.abs(arr), axis=1)
        pk = float(np.percentile(mono, 99.6)) or 1.0
        env_data[k] = [
            round(min(1.0, float(np.percentile(mono[int(round(f * hop)) : min(n_song, int(round((f + 1) * hop)))], 92)) / (pk * 0.92)), 4)
            if int(round(f * hop)) < n_song
            else 0.04
            for f in range(n_frames)
        ]
        # True high-contrast transient shaping (exp 1.35 reveals genuine breath valleys & drum transient spikes!)
        b_vals = []
        for b in range(n_bars):
            sl = mono[int(round(b * bar_hop)) : min(n_song, int(round((b + 1) * bar_hop)))]
            v = float(np.percentile(sl, 95)) / pk if len(sl) else 0.0
            v_shaped = min(1.0, max(0.02, v ** 1.35))
            b_vals.append(round(v_shaped, 4))
        bars_data[k] = b_vals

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
