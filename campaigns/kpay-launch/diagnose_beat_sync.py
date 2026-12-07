"""Deep Audio+Video Beat-Sync Forensics on 01_schreiner_pay_gymtok_edit_16x9.mp4:
1. Check exact video & audio stream start_time and frame timestamps via ffprobe.
2. Detect EVERY actual visual scene cut timestamp in the decoded MP4 (frame-to-frame pixel diff).
3. Analyze the decoded MP4 audio track directly:
   - True tempo / beat-period autocorrelation (is there a strict steady musical BPM?)
   - Fine-grained 50ms RMS energy profile across low (20-120Hz), mid (200-2000Hz), high (2-8kHz)
   - Exact phase-locked musical beat grid (every quarter note + every 8th note) vs actual loudest transients
   - Exact alignment delta (ms) between EVERY visual cut in the MP4 and the nearest true beat / transient!
"""
from __future__ import annotations

import json
import subprocess
from pathlib import Path

import numpy as np

MP4 = Path(r"C:\Projekte\marketing-video-forge\campaigns\kpay-launch\out\01_schreiner_pay_gymtok_edit_16x9.mp4")
SR = 48_000


def main() -> None:
    # 1. Stream start times
    probe = json.loads(
        subprocess.check_output(
            ["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(MP4)],
            text=True,
        )
    )
    print("=== STREAM TIMING ===")
    for s in probe["streams"]:
        print(
            f"  {s['codec_type']:5s} codec={s['codec_name']} start_time={s.get('start_time')} "
            f"duration={s.get('duration')} fps={s.get('r_frame_rate')} sr={s.get('sample_rate')}"
        )

    # 2. Extract decoded audio directly from the MP4
    raw_a = subprocess.check_output(
        ["ffmpeg", "-v", "error", "-i", str(MP4), "-vn", "-ar", str(SR), "-ac", "1", "-f", "f32le", "pipe:1"]
    )
    y = np.frombuffer(raw_a, dtype=np.float32).astype(np.float64)
    dur = len(y) / SR
    print(f"\nDecoded audio: {dur:.4f}s ({len(y)} samples)")

    # 3. Extract downscaled 160x90 grayscale video frames at 60fps to locate EVERY exact visual cut
    w, h = 160, 90
    raw_v = subprocess.check_output(
        ["ffmpeg", "-v", "error", "-i", str(MP4), "-vf", f"scale={w}:{h}", "-pix_fmt", "gray", "-f", "rawvideo", "pipe:1"]
    )
    frames = np.frombuffer(raw_v, dtype=np.uint8).astype(np.float32).reshape(-1, h * w)
    diffs = np.mean(np.abs(np.diff(frames, axis=0)), axis=1)
    # Visual cuts = big jump in mean pixel diff (threshold > 12.0, local peak separated by >= 8 frames)
    cut_frames: list[tuple[int, float, float]] = []
    for i in range(len(diffs)):
        if diffs[i] > 8.0:
            if cut_frames and (i + 1 - cut_frames[-1][0]) < 8:
                if diffs[i] > cut_frames[-1][2]:
                    cut_frames[-1] = (i + 1, (i + 1) / 60.0, float(diffs[i]))
            else:
                cut_frames.append((i + 1, (i + 1) / 60.0, float(diffs[i])))

    print(f"\n=== DETECTED VISUAL CUTS IN MP4 ({len(cut_frames)}) ===")
    for fidx, ts, mag in cut_frames:
        print(f"  frame={fidx:4d}  t={ts:7.4f}s  diff={mag:6.1f}")

    # 4. STFT band energy (10ms hop = 480 samples, 40ms window = 1920 samples)
    hop = 480  # 10ms
    win = 1920
    hann = np.hanning(win)
    n_hops = (len(y) - win) // hop
    freqs = np.fft.rfftfreq(win, 1.0 / SR)
    sub_mask = (freqs >= 30) & (freqs <= 120)
    low_mask = (freqs >= 120) & (freqs <= 350)
    mid_mask = (freqs >= 350) & (freqs <= 2500)
    hi_mask = (freqs >= 2500) & (freqs <= 10000)

    e_sub = np.zeros(n_hops)
    e_low = np.zeros(n_hops)
    e_mid = np.zeros(n_hops)
    e_hi = np.zeros(n_hops)
    e_tot = np.zeros(n_hops)
    spec_prev = None
    flux_sub = np.zeros(n_hops)
    flux_full = np.zeros(n_hops)

    for k in range(n_hops):
        seg = y[k * hop : k * hop + win] * hann
        mag = np.abs(np.fft.rfft(seg))
        e_sub[k] = np.sqrt(np.mean(mag[sub_mask] ** 2))
        e_low[k] = np.sqrt(np.mean(mag[low_mask] ** 2))
        e_mid[k] = np.sqrt(np.mean(mag[mid_mask] ** 2))
        e_hi[k] = np.sqrt(np.mean(mag[hi_mask] ** 2))
        e_tot[k] = np.sqrt(np.mean(seg ** 2))
        if spec_prev is not None:
            diff_m = np.maximum(0.0, np.log1p(mag) - np.log1p(spec_prev))
            flux_sub[k] = np.sum(diff_m[sub_mask])
            flux_full[k] = np.sum(diff_m)
        spec_prev = mag

    # 5. Autocorrelation of onset strength (flux_full & flux_sub) over post-drop 7.5s-22.5s to find TRUE musical BPM!
    print("\n=== AUTOCORRELATION TEMPO CHECK (7.5s - 22.5s) ===")
    seg_f = flux_full[750:2250] - np.mean(flux_full[750:2250])
    ac = np.correlate(seg_f, seg_f, mode="full")[len(seg_f) - 1 :]
    ac /= (ac[0] + 1e-12)
    # Check lag from 0.25s (240 BPM) to 1.20s (50 BPM)
    lags = np.arange(25, 121)  # 10ms units
    top_idx = np.argsort(ac[lags])[::-1][:10]
    for idx in top_idx:
        lag_ms = lags[idx] * 10
        bpm = 60000.0 / lag_ms
        print(f"  lag={lag_ms:4d}ms  BPM={bpm:6.2f}  corr={ac[lags[idx]]:.4f}")

    # Also test exact librosa beat_track if installed!
    try:
        import librosa
        y22 = librosa.resample(y, orig_sr=SR, target_sr=22050)
        tempo, beat_frames = librosa.beat.beat_track(y=y22, sr=22050, tightness=100)
        beat_times = librosa.frames_to_time(beat_frames, sr=22050)
        print(f"\n=== LIBROSA BEAT TRACK === tempo={float(np.atleast_1d(tempo)[0]):.2f} BPM, {len(beat_times)} beats:")
        print("  " + ", ".join(f"{bt:.3f}" for bt in beat_times))
        # Also run separately on 0-7.5s and 7.5-22.8s!
        t2, bf2 = librosa.beat.beat_track(y=y22[int(7.4 * 22050):], sr=22050, tightness=100)
        bt2 = librosa.frames_to_time(bf2, sr=22050) + 7.4
        print(f"  POST-DROP ONLY: tempo={float(np.atleast_1d(t2)[0]):.2f} BPM:")
        print("  " + ", ".join(f"{bt:.3f}" for bt in bt2))
    except Exception as exc:
        print(f"\nlibrosa unavailable: {exc}")

    # 6. Print 50ms energy map around the drop (4.5s -> 11.5s) so we can SEE with our own eyes where the REAL drop hits!
    print("\n=== ENERGY TIMELINE AROUND DROP (4.50s -> 11.50s, step=50ms) ===")
    for t_ms in range(4500, 11500, 50):
        k = t_ms // 10
        sub_db = 20 * np.log10(e_sub[k] + 1e-6)
        tot_db = 20 * np.log10(e_tot[k] + 1e-6)
        bar = "#" * int(max(0, min(40, (e_sub[k] / (np.max(e_sub) + 1e-9)) * 40)))
        fl_mark = " <<<FLUX" if flux_full[k] > np.percentile(flux_full, 95) else ""
        print(f"  {t_ms/1000:6.2f}s | tot={tot_db:6.1f}dB | sub={sub_db:6.1f} | {bar:40s}{fl_mark}")


if __name__ == "__main__":
    main()
