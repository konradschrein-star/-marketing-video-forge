"""Waveform + Word-Boundary Speech & Action Analyzer for Avatarity Syndicate Veo clips.

Computes:
1. 10ms (hop=480 @ 48kHz) vocal-band (180 Hz - 3800 Hz Butterworth bandpass) RMS energy on every clip.
2. 10ms-precision refinement of Whisper word boundaries (catching silence absorbed into word #1,
   mid-sentence words like s14 'or' 1.56..3.66s, or trailing words).
3. Per-100ms visual optical motion energy profile & peak action windows (2.4s - 3.4s) for non-dialogue
   B-roll and cutaway verification.

Outputs `omni-syndicate/clips/speech_cut_map.json`.
"""
from __future__ import annotations

import json
import subprocess
from pathlib import Path
from typing import Any

import cv2
import numpy as np
from scipy.signal import butter, sosfiltfilt

BASE_DIR: Path = Path(r"C:\Projekte\20261011 avatarity\Launch videos\omni-syndicate")
CLIPS_DIR: Path = BASE_DIR / "clips"
AUDIT_JSON: Path = CLIPS_DIR / "audit_report.json"
MANIFEST_PY: Path = BASE_DIR / "build_manifests.py"
OUT_MAP_JSON: Path = CLIPS_DIR / "speech_cut_map.json"

SR: int = 48_000
HOP_SAMPLES: int = 480  # Exact 10.0 ms hop @ 48,000 Hz
HOP_SEC: float = HOP_SAMPLES / float(SR)
VOCAL_LOW_HZ: float = 180.0
VOCAL_HIGH_HZ: float = 3800.0


def load_json_safe(path: Path) -> dict[str, Any]:
    """Safely read a JSON dictionary from disk."""
    try:
        if path.exists():
            data = json.loads(path.read_text(encoding="utf-8"))
            if isinstance(data, dict):
                return data
    except Exception as exc:
        print(f"[WARN] Failed reading {path}: {exc}")
    return {}


def load_manifest_prompts() -> dict[str, str]:
    """Load scene clip prompts from manifests/03_veo_clip_jobs.json if available."""
    manifest_file = BASE_DIR / "manifests" / "03_veo_clip_jobs.json"
    out: dict[str, str] = {}
    try:
        if manifest_file.exists():
            items = json.loads(manifest_file.read_text(encoding="utf-8"))
            if isinstance(items, list):
                for item in items:
                    if isinstance(item, dict) and "name" in item and "prompt" in item:
                        out[str(item["name"])] = str(item["prompt"])
    except Exception as exc:
        print(f"[WARN] Could not parse manifest prompts: {exc}")
    return out


def decode_mono_48k(mp4_path: Path) -> np.ndarray:
    """Decode clip audio to mono float32 at 48 kHz via ffmpeg."""
    cmd = [
        "ffmpeg",
        "-v",
        "error",
        "-i",
        str(mp4_path),
        "-vn",
        "-ac",
        "1",
        "-ar",
        str(SR),
        "-f",
        "f32le",
        "-",
    ]
    try:
        proc = subprocess.run(cmd, capture_output=True, check=True, timeout=45)
        samples = np.frombuffer(proc.stdout, dtype=np.float32).copy()
        return samples
    except Exception as exc:
        print(f"[WARN] Audio decode failed for {mp4_path.name}: {exc}")
        return np.zeros(0, dtype=np.float32)


def compute_vocal_band_rms_10ms(samples: np.ndarray) -> np.ndarray:
    """Apply 4th-order zero-phase Butterworth bandpass (180-3800 Hz) and compute 10ms RMS."""
    if samples.size < HOP_SAMPLES * 2:
        return np.zeros(0, dtype=np.float32)
    nyq = 0.5 * SR
    sos = butter(
        4,
        [VOCAL_LOW_HZ / nyq, VOCAL_HIGH_HZ / nyq],
        btype="bandpass",
        output="sos",
    )
    vocal = sosfiltfilt(sos, samples).astype(np.float32)
    n_frames = len(vocal) // HOP_SAMPLES
    if n_frames <= 0:
        return np.zeros(0, dtype=np.float32)
    trimmed = vocal[: n_frames * HOP_SAMPLES].reshape(n_frames, HOP_SAMPLES)
    rms = np.sqrt(np.mean(trimmed * trimmed, axis=1) + 1e-12).astype(np.float32)
    return rms


def extract_active_islands(
    mask: np.ndarray,
    bridge_frames: int = 10,
    min_island_frames: int = 5,
) -> list[tuple[int, int]]:
    """Convert a boolean 10ms activity mask into contiguous [start_idx, end_idx] islands.

    Bridges short stop-consonant closures (<= bridge_frames * 10ms) and discards tiny clicks.
    """
    n = len(mask)
    if n == 0:
        return []
    bridged = mask.copy()
    # Bridge micro-gaps
    in_gap = False
    gap_start = 0
    for idx in range(n):
        if not bridged[idx]:
            if not in_gap:
                in_gap = True
                gap_start = idx
        else:
            if in_gap:
                gap_len = idx - gap_start
                if gap_start > 0 and gap_len <= bridge_frames:
                    bridged[gap_start:idx] = True
                in_gap = False

    islands: list[tuple[int, int]] = []
    in_run = False
    run_start = 0
    for idx in range(n):
        if bridged[idx] and not in_run:
            in_run = True
            run_start = idx
        elif not bridged[idx] and in_run:
            if (idx - run_start) >= min_island_frames:
                islands.append((run_start, idx))
            in_run = False
    if in_run and (n - run_start) >= min_island_frames:
        islands.append((run_start, n))
    return islands


def refine_whisper_words(
    segments: list[dict[str, Any]],
    rms_10ms: np.ndarray,
    global_thresh: float,
) -> list[dict[str, Any]]:
    """Refine every Whisper word timestamp to 10ms precision using vocal-band RMS energy."""
    refined: list[dict[str, Any]] = []
    n_frames = len(rms_10ms)
    if n_frames == 0:
        return refined

    raw_words: list[dict[str, Any]] = []
    for seg in segments:
        for w in seg.get("words", []):
            raw_words.append(w)

    for idx, w in enumerate(raw_words):
        w_text = str(w.get("w", "")).strip()
        ws = float(w.get("s", 0.0))
        we = float(w.get("e", ws))
        # Expand search slightly if Whisper collapsed start==end (e.g., s == e == 2.82)
        search_s = max(0.0, ws - (0.12 if (we - ws) < 0.06 else 0.03))
        search_e = min(n_frames * HOP_SEC, we + (0.12 if (we - ws) < 0.06 else 0.04))
        if idx > 0:
            prev_e = refined[-1]["refined_e"]
            if search_s < prev_e - 0.02 and ws >= refined[-1]["whisper_e"] - 0.01:
                search_s = max(search_s, prev_e)

        i0 = max(0, min(n_frames - 1, int(round(search_s / HOP_SEC))))
        i1 = max(i0 + 1, min(n_frames, int(round(search_e / HOP_SEC))))
        win = rms_10ms[i0:i1]
        local_peak = float(np.max(win)) if win.size > 0 else 0.0
        word_thresh = max(global_thresh * 0.85, local_peak * 0.16, 0.0035)
        active = win >= word_thresh

        islands = extract_active_islands(active, bridge_frames=9, min_island_frames=3)
        if not islands:
            # Fallback to any frame >= 50% local_peak
            fallback_idx = np.where(win >= max(0.002, local_peak * 0.45))[0]
            if fallback_idx.size > 0:
                ref_s = round((i0 + int(fallback_idx[0])) * HOP_SEC, 3)
                ref_e = round((i0 + int(fallback_idx[-1]) + 1) * HOP_SEC, 3)
            else:
                ref_s = round(ws, 3)
                ref_e = round(max(ws + 0.04, we), 3)
            sub_islands_sec = [[ref_s, ref_e]]
        else:
            sub_islands_sec = [
                [round((i0 + a) * HOP_SEC, 3), round((i0 + b) * HOP_SEC, 3)]
                for a, b in islands
            ]
            # Check if Whisper absorbed a massive silence (> 0.35s) between islands inside a single word!
            if len(islands) > 1 and (we - ws) > 0.55:
                # Score each island by integrated vocal energy; pick dominant contiguous cluster
                # unless multiple islands clearly belong to a multi-syllable word (< 0.22s apart)
                merged_clusters: list[list[int]] = [[islands[0][0], islands[0][1]]]
                for isl_a, isl_b in islands[1:]:
                    gap_sec = (isl_a - merged_clusters[-1][1]) * HOP_SEC
                    if gap_sec <= 0.24:
                        merged_clusters[-1][1] = isl_b
                    else:
                        merged_clusters.append([isl_a, isl_b])
                best_cluster = max(
                    merged_clusters,
                    key=lambda cl: float(np.sum(win[cl[0] : cl[1]])),
                )
                ref_s = round((i0 + best_cluster[0]) * HOP_SEC, 3)
                ref_e = round((i0 + best_cluster[1]) * HOP_SEC, 3)
            else:
                ref_s = round((i0 + islands[0][0]) * HOP_SEC, 3)
                ref_e = round((i0 + islands[-1][1]) * HOP_SEC, 3)

        absorbed_lead = round(max(0.0, ref_s - ws), 3)
        absorbed_tail = round(max(0.0, we - ref_e), 3)
        refined.append(
            {
                "w": w_text,
                "whisper_s": round(ws, 3),
                "whisper_e": round(we, 3),
                "refined_s": ref_s,
                "refined_e": ref_e,
                "absorbed_lead_s": absorbed_lead,
                "absorbed_tail_s": absorbed_tail,
                "peak_vocal_rms": round(local_peak, 4),
                "vocal_islands_in_span": sub_islands_sec,
            }
        )
    return refined


def analyze_visual_motion(mp4_path: Path) -> dict[str, Any]:
    """Compute per-100ms frame-to-frame luma motion energy and best 2.8s / 3.2s action windows."""
    cap: cv2.VideoCapture | None = None
    try:
        cap = cv2.VideoCapture(str(mp4_path))
        if not cap.isOpened():
            return {"motion_100ms": [], "peak_2_8s_window": [0.0, 2.8], "peak_3_2s_window": [0.0, 3.2]}
        fps = float(cap.get(cv2.CAP_PROP_FPS) or 24.0)
        diffs: list[tuple[float, float]] = []
        prev_gray: np.ndarray | None = None
        f_idx = 0
        while True:
            ok, frame = cap.read()
            if not ok or frame is None:
                break
            small = cv2.resize(frame, (320, 180), interpolation=cv2.INTER_AREA)
            gray = cv2.cvtColor(small, cv2.COLOR_BGR2GRAY).astype(np.float32)
            if prev_gray is not None:
                mad = float(np.mean(np.abs(gray - prev_gray)))
                diffs.append((f_idx / fps, mad))
            prev_gray = gray
            f_idx += 1

        if not diffs:
            return {"motion_100ms": [], "peak_2_8s_window": [0.0, 2.8], "peak_3_2s_window": [0.0, 3.2]}

        dur = (f_idx - 1) / fps
        n_bins = max(1, int(np.ceil(dur / 0.10)))
        bins: list[float] = []
        for b in range(n_bins):
            t0 = b * 0.10
            t1 = t0 + 0.10
            vals = [v for (t, v) in diffs if t0 <= t < t1]
            bins.append(round(float(np.mean(vals)) if vals else 0.0, 3))

        def best_window(win_s: float) -> list[float]:
            w_bins = max(1, int(round(win_s / 0.10)))
            if len(bins) <= w_bins:
                return [0.0, round(min(dur, win_s), 2)]
            # Skip very first 200ms and final 200ms if possible to avoid edge settles
            start_min = 2 if len(bins) > w_bins + 4 else 0
            start_max = len(bins) - w_bins - (2 if len(bins) > w_bins + 4 else 0)
            best_i = start_min
            best_sum = -1.0
            for i in range(start_min, max(start_min + 1, start_max + 1)):
                s = sum(bins[i : i + w_bins])
                if s > best_sum:
                    best_sum = s
                    best_i = i
            return [round(best_i * 0.10, 2), round((best_i + w_bins) * 0.10, 2)]

        return {
            "fps": round(fps, 3),
            "duration_frames_s": round(dur, 3),
            "motion_mean": round(float(np.mean(bins)), 3),
            "motion_peak": round(float(np.max(bins)), 3),
            "peak_2_8s_window": best_window(2.8),
            "peak_3_2s_window": best_window(3.2),
            "motion_500ms": [
                round(float(np.mean(bins[i : i + 5])), 2) for i in range(0, len(bins), 5)
            ],
        }
    except Exception as exc:
        print(f"[WARN] Motion analysis failed for {mp4_path.name}: {exc}")
        return {"motion_100ms": [], "peak_2_8s_window": [0.0, 2.8], "peak_3_2s_window": [0.0, 3.2]}
    finally:
        if cap is not None:
            try:
                cap.release()
            except Exception:
                pass


def build_speech_phrases(
    refined_words: list[dict[str, Any]],
    pause_split_sec: float = 0.38,
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """Group refined words into tight spoken phrases and report internal pauses >= pause_split_sec."""
    if not refined_words:
        return [], []
    phrases: list[dict[str, Any]] = []
    pauses: list[dict[str, Any]] = []

    cur_words: list[dict[str, Any]] = [refined_words[0]]
    for prev_w, next_w in zip(refined_words, refined_words[1:]):
        gap = round(float(next_w["refined_s"]) - float(prev_w["refined_e"]), 3)
        if gap >= pause_split_sec:
            pauses.append(
                {
                    "start_s": round(float(prev_w["refined_e"]), 3),
                    "end_s": round(float(next_w["refined_s"]), 3),
                    "dur_s": gap,
                    "after_word": prev_w["w"],
                    "before_word": next_w["w"],
                }
            )
            phrases.append(
                {
                    "start_s": cur_words[0]["refined_s"],
                    "end_s": cur_words[-1]["refined_e"],
                    "tight_in_s": round(max(0.0, float(cur_words[0]["refined_s"]) - 0.15), 3),
                    "tight_out_s": round(float(cur_words[-1]["refined_e"]) + 0.20, 3),
                    "text": " ".join(x["w"] for x in cur_words),
                }
            )
            cur_words = [next_w]
        else:
            cur_words.append(next_w)

    phrases.append(
        {
            "start_s": cur_words[0]["refined_s"],
            "end_s": cur_words[-1]["refined_e"],
            "tight_in_s": round(max(0.0, float(cur_words[0]["refined_s"]) - 0.15), 3),
            "tight_out_s": round(float(cur_words[-1]["refined_e"]) + 0.20, 3),
            "text": " ".join(x["w"] for x in cur_words),
        }
    )
    return phrases, pauses


def main() -> None:
    audit = load_json_safe(AUDIT_JSON)
    prompts = load_manifest_prompts()
    mp4_files = sorted(CLIPS_DIR.glob("*.mp4"))
    print(f"Analyzing {len(mp4_files)} clips in {CLIPS_DIR} at 10ms (480 samples @ 48kHz) vocal-band precision...")

    cut_map: dict[str, Any] = {}
    for mp4 in mp4_files:
        stem = mp4.stem
        info = audit.get(stem, {})
        duration = float(info.get("duration", 7.93))
        segments = info.get("segments", [])
        has_dialogue = bool(segments)

        samples = decode_mono_48k(mp4)
        rms_10ms = compute_vocal_band_rms_10ms(samples)
        if rms_10ms.size > 0:
            p15 = float(np.percentile(rms_10ms, 15))
            p50 = float(np.percentile(rms_10ms, 50))
            p95 = float(np.percentile(rms_10ms, 95))
            peak_rms = float(np.max(rms_10ms))
            vocal_thresh = max(p15 * 2.4, p15 + 0.12 * (p95 - p15), 0.0045)
            raw_islands = extract_active_islands(
                rms_10ms >= vocal_thresh,
                bridge_frames=12,
                min_island_frames=6,
            )
            vocal_islands = [
                [round(a * HOP_SEC, 3), round(b * HOP_SEC, 3)] for a, b in raw_islands
            ]
        else:
            p15 = p50 = p95 = peak_rms = vocal_thresh = 0.0
            vocal_islands = []

        refined_words = refine_whisper_words(segments, rms_10ms, vocal_thresh) if has_dialogue else []
        phrases, internal_pauses = build_speech_phrases(refined_words, pause_split_sec=0.38)
        motion = analyze_visual_motion(mp4)

        if phrases:
            true_onset = float(phrases[0]["start_s"])
            true_offset = float(phrases[-1]["end_s"])
            dead_head = round(true_onset, 3)
            dead_tail = round(max(0.0, duration - true_offset), 3)
            rec_in = round(max(0.0, true_onset - 0.15), 3)
            rec_out = round(min(duration, true_offset + 0.20), 3)
        else:
            true_onset = 0.0
            true_offset = 0.0
            dead_head = 0.0
            dead_tail = 0.0
            rec_in, rec_out = motion["peak_3_2s_window"]

        cut_map[stem] = {
            "duration_s": round(duration, 3),
            "has_dialogue": has_dialogue,
            "expected_dialogue": info.get("expected_dialogue", ""),
            "prompt_excerpt": prompts.get(stem, "")[:220],
            "vocal_band_stats": {
                "band_hz": [VOCAL_LOW_HZ, VOCAL_HIGH_HZ],
                "hop_ms": 10.0,
                "noise_floor_p15": round(p15, 5),
                "median_p50": round(p50, 5),
                "speech_p95": round(p95, 5),
                "peak_rms": round(peak_rms, 5),
                "threshold": round(vocal_thresh, 5),
            },
            "vocal_energy_islands_s": vocal_islands,
            "true_speech_onset_s": round(true_onset, 3) if has_dialogue else None,
            "true_speech_offset_s": round(true_offset, 3) if has_dialogue else None,
            "dead_head_silence_s": dead_head if has_dialogue else None,
            "dead_tail_silence_s": dead_tail if has_dialogue else None,
            "recommended_single_span_s": [rec_in, rec_out],
            "speech_phrases": phrases,
            "internal_pauses_ge_380ms": internal_pauses,
            "refined_words": refined_words,
            "motion": motion,
            "vocal_rms_100ms_summary": [
                round(float(np.max(rms_10ms[i : i + 10])), 4)
                for i in range(0, len(rms_10ms), 10)
            ],
        }

        if has_dialogue:
            pause_str = ", ".join(
                f"{p['start_s']:.2f}..{p['end_s']:.2f}s ({p['dur_s']:.2f}s)"
                for p in internal_pauses
            ) or "none"
            print(
                f"[DIALOGUE] {stem:33s} | onset={true_onset:5.2f}s offset={true_offset:5.2f}s "
                f"| head_dead={dead_head:4.2f}s tail_dead={dead_tail:4.2f}s | pauses: {pause_str}"
            )
        else:
            w28 = motion["peak_2_8s_window"]
            w32 = motion["peak_3_2s_window"]
            print(
                f"[ACTION  ] {stem:33s} | motion_mean={motion.get('motion_mean', 0):5.2f} "
                f"peak={motion.get('motion_peak', 0):5.2f} | best_2.8s={w28} best_3.2s={w32}"
            )

    try:
        OUT_MAP_JSON.write_text(json.dumps(cut_map, indent=2), encoding="utf-8")
        print(f"\nSaved 10ms speech & action cut map -> {OUT_MAP_JSON}")
    except Exception as exc:
        raise RuntimeError(f"Failed saving {OUT_MAP_JSON}: {exc}") from exc


if __name__ == "__main__":
    main()
