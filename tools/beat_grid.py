"""Gen 12 Real Audible Drum-Transient Detector, Click-Track Auditioner & On-Beat Step-Cut Primitives (`tools/beat_grid.py`).

Solves Gen 11's root beat bugs permanently (KONRAD_TASTE_RULES §36, §38, §39):
  1. NEVER blindly trusts `librosa.beat.beat_track()` evenly-spaced tempo guesses (which drift on syncopated bars
     and fire phantom pulses during quiet choir/vocal stretches!).
  2. Extracts TRUE audible drum hits via dual-band HPSS positive transient flux (sub-kick 35-115 Hz + snare/clap
     180-3800 Hz) gated by an absolute/relative audibility loudness floor so quiet sections emit ZERO fake pulses!
  3. Synthesizes a mandatory Click-Track Audition MP3 (music + crisp woodblock click on every detected hit) so
     we ALWAYS verify beat lock BY EAR before rendering a single video frame!
  4. Provides reusable `on_beat_step_cut()` (Konrad's micro-skip stylistic device so EVERY audible beat triggers
     crisp forward visual progression), `discrete_drum_hit()` (crisp 90ms impact punch strictly on verified hits),
     and `tasteful_bridge_ramp()` (surgical seam-only speed ramp, NOT blanket rubber-band curves!).

Usage:
  python tools/beat_grid.py --mp3 track.mp3 --t0 56.0 --dur 24.4 --out-json grid.json --click-mp3 click_check.mp3 --min-gap 0.35 --mode energetic
"""
from __future__ import annotations

import argparse
import json
import math
import subprocess
import tempfile
from pathlib import Path
from typing import Any

import librosa
import numpy as np
from scipy.signal import butter, find_peaks, sosfiltfilt


def _bandpass(y: np.ndarray, sr: int, lo: float, hi: float, order: int = 4) -> np.ndarray:
    nyq = 0.5 * sr
    sos = butter(order, [max(10.0, lo) / nyq, min(nyq * 0.95, hi) / nyq], btype="bandpass", output="sos")
    return sosfiltfilt(sos, y)


def _positive_flux_env(y: np.ndarray, sr: int, hop: int = 220) -> np.ndarray:
    """5ms-resolution sharp positive-energy transient envelope (emphasizes true drum attacks, ignores sustained hum)."""
    n_frames = 1 + max(0, (len(y) - hop) // hop)
    win = hop * 2
    rms = np.zeros(n_frames, dtype=np.float64)
    for i in range(n_frames):
        s = i * hop
        seg = y[s : s + win]
        if len(seg) > 0:
            rms[i] = math.sqrt(float(np.mean(seg * seg)) + 1e-12)
    # Sharp positive derivative (attack only) + smoothed peak level
    d = np.maximum(0.0, np.diff(rms, prepend=rms[0]))
    # Emphasize true abrupt attacks weighted by local energy
    return d * np.sqrt(rms + 1e-6)


def _extract_demucs_drums(wav_path: Path, cache_key: str) -> Path:
    """Separate pure `drums.wav` via Demucs (`htdemucs --two-stems=drums`) so dense rock vocals/guitars NEVER cause fake beat hits!"""
    cache_dir = Path(r"C:\Projekte\marketing-video-forge\music_vault\demucs_cache") / cache_key
    cached_drums = cache_dir / "drums.wav"
    if cached_drums.is_file() and cached_drums.stat().st_size > 10_000:
        return cached_drums
    cache_dir.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as td:
        subprocess.run(
            ["python", "-m", "demucs", "--two-stems=drums", "-n", "htdemucs", "-o", td, str(wav_path)],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        found = list(Path(td).rglob("drums.wav"))
        if not found:
            raise RuntimeError("Demucs produced no drums.wav")
        import shutil
        shutil.copy2(found[0], cached_drums)
    return cached_drums


def detect_real_drum_hits(
    mp3_path: Path,
    t0: float,
    dur: float,
    min_gap_s: float = 0.28,
    kick_weight: float = 1.0,
    snare_weight: float = 0.72,
    loudness_gate_rel: float = 0.22,
    prominence_pct: float = 78.0,
    use_demucs: bool = False,
) -> dict[str, Any]:
    """Detect strictly AUDIBLE real kick & snare transient hits (ZERO phantom pulses in quiet bars)."""
    sr = 44100
    hop = 220  # 4.99ms resolution
    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tf:
        wp = Path(tf.name)
    try:
        subprocess.run(
            [
                "ffmpeg", "-y", "-v", "error",
                "-ss", f"{t0:.3f}", "-t", f"{dur:.3f}",
                "-i", str(mp3_path), "-ac", "2" if use_demucs else "1", "-ar", str(sr), "-c:a", "pcm_s16le", str(wp),
            ],
            check=True,
        )
        if use_demucs:
            key = f"{mp3_path.stem}_{t0:.2f}_{dur:.2f}"
            drums_wav = _extract_demucs_drums(wp, key)
            y_perc, _ = librosa.load(str(drums_wav), sr=sr, mono=True)
        else:
            y, _ = librosa.load(str(wp), sr=sr)
            # Isolate percussive component cleanly via HPSS
            _, y_perc = librosa.effects.hpss(y, margin=3.2)
    finally:
        wp.unlink(missing_ok=True)
    y_kick = _bandpass(y_perc, sr, 35.0, 118.0)
    y_snare = _bandpass(y_perc, sr, 185.0, 3800.0)

    e_kick = _positive_flux_env(y_kick, sr, hop)
    e_snare = _positive_flux_env(y_snare, sr, hop)

    # Normalize each band by its 99th percentile so kick and snare contribute predictably
    nk = float(np.percentile(e_kick, 99.2)) + 1e-9
    ns = float(np.percentile(e_snare, 99.2)) + 1e-9
    e_k_n = e_kick / nk
    e_s_n = e_snare / ns

    # Local percussive RMS loudness gate (150ms window) — silences quiet intros / choir breaks completely!
    win_f = max(3, int(round(0.15 * sr / hop)))
    ker = np.ones(win_f, dtype=np.float64) / float(win_f)
    perc_rms = np.sqrt(np.convolve(np.array([float(np.mean(y_perc[i * hop : i * hop + hop] ** 2)) for i in range(len(e_kick))]), ker, mode="same") + 1e-12)
    peak_perc_rms = float(np.percentile(perc_rms, 98.0)) + 1e-9
    gate = (perc_rms / peak_perc_rms) >= loudness_gate_rel

    combined = (kick_weight * e_k_n + snare_weight * e_s_n) * gate.astype(np.float64)
    active_vals = combined[combined > 0.01]
    if len(active_vals) == 0:
        return {"t0": t0, "dur": dur, "hits": [], "strong_hits": [], "kick_hits": [], "snare_hits": []}

    prom = float(np.percentile(active_vals, prominence_pct))
    min_dist = max(2, int(round(min_gap_s * sr / hop)))
    peaks, props = find_peaks(combined, distance=min_dist, prominence=prom, height=prom * 0.85)
    p_times = [round(float(p * hop / sr), 3) for p in peaks]
    p_heights = [round(float(combined[p]), 3) for p in peaks]

    # Classify strong downbeats/drops (top 45% energy hits) vs normal beats
    strong_thr = float(np.percentile(p_heights, 55.0)) if p_heights else 1.0
    strong_hits = [t for t, h in zip(p_times, p_heights) if h >= strong_thr]

    # Separate pure kick & snare peaks for fine control
    k_pks, _ = find_peaks(e_k_n * gate, distance=min_dist, prominence=float(np.percentile(e_k_n[gate], max(70.0, prominence_pct - 4.0))))
    s_pks, _ = find_peaks(e_s_n * gate, distance=min_dist, prominence=float(np.percentile(e_s_n[gate], max(72.0, prominence_pct - 2.0))))
    kick_hits = [round(float(p * hop / sr), 3) for p in k_pks]
    snare_hits = [round(float(p * hop / sr), 3) for p in s_pks]

    # Median IOI implied BPM for info only (never forces phantom hits!)
    iois = np.diff(p_times)
    valid_iois = iois[(iois >= 0.24) & (iois <= 1.25)]
    est_bpm = round(60.0 / float(np.median(valid_iois)), 2) if len(valid_iois) >= 3 else 0.0

    return {
        "mp3": str(mp3_path),
        "t0": t0,
        "dur": dur,
        "estimated_active_bpm": est_bpm,
        "hit_count": len(p_times),
        "hits": p_times,
        "hit_strengths": p_heights,
        "strong_hits": strong_hits,
        "kick_hits": kick_hits,
        "snare_hits": snare_hits,
    }


def render_click_track_mp3(mp3_path: Path, t0: float, dur: float, hits: list[float], out_mp3: Path, strong_hits: list[float] | None = None) -> None:
    """Mix crisp audible woodblock clicks strictly on `hits` over the real track slice so beat-lock is verified BY EAR."""
    sr = 48000
    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tf1, tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tf2:
        w_in = Path(tf1.name)
        w_out = Path(tf2.name)
    try:
        subprocess.run(
            ["ffmpeg", "-y", "-v", "error", "-ss", f"{t0:.3f}", "-t", f"{dur:.3f}", "-i", str(mp3_path), "-ac", "2", "-ar", str(sr), "-c:a", "pcm_s16le", str(w_in)],
            check=True,
        )
        import soundfile as sf
        data, _ = sf.read(str(w_in), dtype="float64", always_2d=True)
        n = len(data)
        mix = data * 0.62  # Slight trim so clicks pop crystal-clear for ear audit
        strong_set = set(round(x, 3) for x in (strong_hits or []))

        # Crisp 22ms woodblock click (1950 Hz normal beat, 2850 Hz strong beat — ZERO hum!)
        cl_len = int(0.022 * sr)
        ts = np.arange(cl_len, dtype=np.float64) / sr
        click_norm = 0.52 * np.sin(2.0 * np.pi * 1950.0 * ts) * np.exp(-ts * 190.0)
        click_strong = 0.68 * np.sin(2.0 * np.pi * 2850.0 * ts) * np.exp(-ts * 170.0)

        for h in hits:
            i0 = int(round(h * sr))
            if 0 <= i0 < n:
                cl = click_strong if round(h, 3) in strong_set else click_norm
                nc = min(len(cl), n - i0)
                mix[i0 : i0 + nc, 0] += cl[:nc]
                mix[i0 : i0 + nc, 1] += cl[:nc]

        mix = np.clip(mix, -0.98, 0.98)
        sf.write(str(w_out), mix, sr, subtype="PCM_16")
        out_mp3.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(w_out), "-c:a", "libmp3lame", "-b:a", "192k", str(out_mp3)], check=True)
    finally:
        w_in.unlink(missing_ok=True)
        w_out.unlink(missing_ok=True)


def splice_clip_time(
    t: float,
    segments: list[tuple[float, float, float]],
) -> float:
    """Gen 13 Content-Aware Editorial Splice Helper (Rule §45).

    Instead of blindly jumping forward every beat with random math (which slices mid-action and wraps
    back to frame 0!), pass explicit frame-inspected splice segments:
      segments = [(timeline_t0, src_start_s, speed), ...]
    Example for a 5-switch toggle bank where switches physically snap at src=1.50s, 3.08s, 4.62s:
      [(7.428, 1.50, 1.05), (8.401, 3.08, 1.05), (8.850, 4.62, 1.05)]
    Cleanly removes dead pauses between physical actions and lands each real motion dead-on the beat,
    with ZERO modulo wrap-arounds and ZERO fake zoom resets!
    """
    chosen = segments[0]
    for seg in segments:
        if t >= seg[0]:
            chosen = seg
        else:
            break
    tl_t0, src_t0, spd = chosen
    return src_t0 + max(0.0, t - tl_t0) * spd


def on_beat_step_cut(
    t: float,
    seg_t0: float,
    beat_hits: list[float],
    base_speed: float = 1.15,
    step_jump_s: float = 0.36,
    step_scale_bump: float = 0.0,
) -> tuple[float, float, int]:
    """Use ONLY sparingly on intentionally selected rhythmic B-roll beats (NEVER blindly across every clip
    or with `(steps % 3)` backwards zoom resets, and NEVER modulo-wrapped `% len(fl)` — Rule §45!).
    Prefer `splice_clip_time()` with frame-inspected action timestamps for real editorial precision."""
    steps = 0
    for h in beat_hits:
        if h > seg_t0 + 0.08 and h <= t:
            steps += 1
    src_t = (t - seg_t0) * base_speed + steps * step_jump_s
    # Strictly monotonic gentle creep (NEVER snapping backwards via `steps % 3`!)
    zoom_add = min(0.08, steps * step_scale_bump)
    return src_t, zoom_add, steps


def discrete_drum_hit(
    t: float,
    hits: list[float],
    strength: float = 1.0,
    scale_amp: float = 0.055,
    shake_px: float = 11.0,
    flash_amp: float = 0.12,
    window_s: float = 0.095,
) -> tuple[float, float, float, float]:
    """Crisp 95ms onset-locked impact punch STRICTLY on verified audible drum hits (0.00 between hits!)."""
    best_dt = 99.0
    hit_idx = 0
    for idx, h in enumerate(hits):
        dt = t - h
        if 0.0 <= dt < window_s and dt < best_dt:
            best_dt = dt
            hit_idx = idx
    if best_dt >= window_s or strength <= 0.001:
        return 0.0, 0.0, 0.0, 1.0
    env = math.exp(-best_dt * 32.0) * strength
    sc_add = scale_amp * env
    sign = 1.0 if (hit_idx % 2 == 0) else -1.0
    tx = sign * shake_px * env * math.sin(best_dt * 120.0)
    ty = (shake_px * 0.6) * env * math.cos(best_dt * 105.0)
    fl = 1.0 + flash_amp * math.exp(-best_dt * 45.0) * strength
    return sc_add, tx, ty, fl


def tasteful_bridge_ramp(
    lt: float,
    dur: float,
    base_speed: float = 1.12,
    ramp_in_s: float = 0.0,
    ramp_out_s: float = 0.0,
    edge_mult: float = 2.4,
) -> float:
    """Gen 12 surgical seam-only speed ramp (Rule §39):
    Plays the clip cleanly at NATURAL real-time speed (`base_speed`, ZERO slow-mo drag!) and ONLY
    accelerates smoothly across the optional `ramp_in_s` entry or `ramp_out_s` exit seam when requested!
    """
    lt = max(0.0, min(dur, lt))
    # Integrate simple piecewise boost over entry/exit seam only (analytic, zero slow-mo dip!)
    t_lin = lt * base_speed
    boost = max(0.0, edge_mult - base_speed)
    if ramp_in_s > 0.01:
        x = min(lt, ramp_in_s)
        # Boost decays quadratically from `boost` at t=0 to 0 at t=ramp_in_s
        t_lin += boost * (x - (x * x) / ramp_in_s + (x * x * x) / (3.0 * ramp_in_s * ramp_in_s))
    if ramp_out_s > 0.01 and lt > dur - ramp_out_s:
        x = lt - (dur - ramp_out_s)
        t_lin += boost * ((x * x * x) / (3.0 * ramp_out_s * ramp_out_s))
    return t_lin


def main() -> None:
    ap = argparse.ArgumentParser(description="Extract verified audible drum hits + click-track audition MP3")
    ap.add_argument("--mp3", type=Path, required=True)
    ap.add_argument("--t0", type=float, default=0.0)
    ap.add_argument("--dur", type=float, required=True)
    ap.add_argument("--min-gap", type=float, default=0.28)
    ap.add_argument("--kick-weight", type=float, default=1.0)
    ap.add_argument("--snare-weight", type=float, default=0.72)
    ap.add_argument("--loudness-gate", type=float, default=0.22)
    ap.add_argument("--prominence-pct", type=float, default=78.0)
    ap.add_argument("--demucs", action="store_true", help="Isolate pure drums stem via Demucs (essential for rock/vocal tracks!)")
    ap.add_argument("--out-json", type=Path, required=True)
    ap.add_argument("--click-mp3", type=Path, required=True)
    args = ap.parse_args()

    res = detect_real_drum_hits(
        args.mp3, args.t0, args.dur,
        min_gap_s=args.min_gap,
        kick_weight=args.kick_weight,
        snare_weight=args.snare_weight,
        loudness_gate_rel=args.loudness_gate,
        prominence_pct=args.prominence_pct,
        use_demucs=args.demucs,
    )
    args.out_json.parent.mkdir(parents=True, exist_ok=True)
    args.out_json.write_text(json.dumps(res, indent=2), encoding="utf-8")
    render_click_track_mp3(args.mp3, args.t0, args.dur, res["hits"], args.click_mp3, res["strong_hits"])
    print(f"VERIFIED DRUM GRID ({res['hit_count']} hits, ~{res['estimated_active_bpm']} BPM) -> {args.out_json}")
    print("  hits:", res["hits"])
    print("  strong:", res["strong_hits"])
    print("  click_mp3:", args.click_mp3)


if __name__ == "__main__":
    main()
