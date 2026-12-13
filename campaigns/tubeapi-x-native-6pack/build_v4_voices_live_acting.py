"""Build V4 v6: Free Unlimited Voices — High-Contrast 3-Way Escalation ([laugh] -> [whisper] -> [excited]), Accurate 1,000-Run Cost Math ($49.50 vs $0.00), +110ms Tighter Karaoke Sync & 0.45s Whisper Tail (60fps)."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from faster_whisper import WhisperModel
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

VOICE_DIR = Path(r"C:\Projekte\marketing-video-forge\campaigns\tubeapi-voice-free\voices")


def trim_silence(arr: np.ndarray, pad_head_s: float = 0.03, pad_tail_s: float = 0.06) -> tuple[np.ndarray, float]:
    mono = np.mean(np.abs(arr), axis=1)
    win = int(0.02 * SR)
    rms = np.sqrt(np.convolve(mono * mono, np.ones(win) / win, mode="same"))
    pk = float(np.max(rms)) or 1.0
    idx = np.where(rms > pk * 0.018)[0]
    if len(idx) == 0:
        return arr, 0.0
    i0 = max(0, int(idx[0]) - int(pad_head_s * SR))
    i1 = min(len(arr), int(idx[-1]) + int(pad_tail_s * SR))
    return arr[i0:i1].copy(), i0 / float(SR)


def synth_resolve_chord(dur_s: float = 1.50, gain: float = 0.085) -> np.ndarray:
    n = int(round(dur_s * SR))
    t = np.arange(n, dtype=np.float64) / float(SR)
    env = (1.0 - np.exp(-t / 0.018)) * np.exp(-t / 0.62)
    sig = (np.sin(2.0 * np.pi * 220.0 * t) * 0.45 + np.sin(2.0 * np.pi * 329.63 * t) * 0.30 + np.sin(2.0 * np.pi * 440.0 * t) * 0.25) * env * gain
    return np.stack([sig, sig], axis=-1)


def clean_words(fn: str, words: list[dict]) -> list[dict]:
    out: list[dict] = []
    i = 0
    while i < len(words):
        w = dict(words[i])
        if fn == "v02_laugh.wav" and w["w"].lower() == "in" and i + 1 < len(words) and words[i + 1]["w"].lower().startswith("voice"):
            out.append({"w": "invoice.", "t0": w["t0"], "t1": words[i + 1]["t1"]})
            i += 2
            continue
        if fn == "v04_hook.wav" and w["w"] == "5" and i + 1 < len(words) and words[i + 1]["w"].startswith("-"):
            out.append({"w": "5-second", "t0": w["t0"], "t1": words[i + 1]["t1"]})
            i += 2
            continue
        out.append(w)
        i += 1
    if out and out[0]["w"]:
        out[0]["w"] = out[0]["w"][0].upper() + out[0]["w"][1:]
    return out


def main() -> None:
    # Massive 3-way acting escalation:
    # 1. [laugh]   v02_laugh.wav -> conversational chuckle ("Yeah, that's AI. No studio booth, no voice actor invoice.")
    # 2. [whisper] v01_whisper.wav (2.18..4.35s) -> intimate ASMR ("Listen to how close this sounds.") + 0.48s breath tail!
    # 3. [excited] v04_hook.wav (0.0..4.15s) -> electric high-energy ("Need a 5-second YouTube hook that punches straight through the feed? Done.")
    # Lead Frame 0 with our strongest spine-tingling close-mic ASMR [whisper] -> [laugh] -> [excited] + generous 0.65s $49.50 hold!
    specs = [
        ("v01_whisper.wav", "[whisper]", "Listen to how close this sounds.",                                                 2.38, 4.38, 0.44),
        ("v02_laugh.wav",   "[laugh]",   "Yeah, that's AI. No studio booth, no voice actor invoice.",                       0.0,  None, 0.16),
        ("v04_hook.wav",    "[excited]", "Need a 5-second YouTube hook that punches straight through the feed? Done.",       0.0,  4.12, 0.65),
    ]
    model = WhisperModel("base", device="cpu", compute_type="int8")
    sos_hp = butter(2, 75.0, btype="highpass", fs=SR, output="sos")

    clips_meta = []
    segs: list[tuple[float, np.ndarray]] = []
    cur_t = 0.06

    for fn, tag, full_txt, sl0, sl1, gap_after in specs:
        p = VOICE_DIR / fn
        raw_full = sosfiltfilt(sos_hp, read_stereo_f64(p), axis=0)
        sliced = raw_full[int(round(sl0 * SR)) : (len(raw_full) if sl1 is None else min(len(raw_full), int(round(sl1 * SR))))].copy()
        trimmed, off_rel = trim_silence(sliced, pad_head_s=0.03, pad_tail_s=0.06)
        total_off_s = sl0 + off_rel
        trimmed = apply_raised_cosine_fades(level_rms(trimmed, target_dbfs=-14.4), fade_in_s=0.015, fade_out_s=0.035)
        dur = len(trimmed) / float(SR)

        wsegs, _ = model.transcribe(str(p), word_timestamps=True)
        raw_words = []
        for s in wsegs:
            for w in s.words:
                if w.end <= total_off_s + 0.02:
                    continue
                if sl1 is not None and w.start >= sl1 - 0.06:
                    continue
                wt0 = max(0.0, round(w.start - total_off_s, 3))
                wt1 = max(wt0 + 0.05, round(w.end - total_off_s, 3))
                if wt0 < dur:
                    raw_words.append({"w": w.word.strip(), "t0": wt0, "t1": wt1})
        words = clean_words(fn, raw_words)
        clips_meta.append({"file": fn, "tag": tag, "full_text": full_txt, "t0": round(cur_t, 3), "dur": round(dur, 3), "words": words})
        segs.append((cur_t, trimmed))
        cur_t += dur + gap_after

    endcard_t = round(cur_t, 2)
    total_dur = round(endcard_t + 2.25, 2)
    n_tot = int(round(total_dur * SR))
    mix = np.zeros((n_tot, 2), dtype=np.float64)

    for idx, (t0, arr) in enumerate(segs):
        i0 = int(round(t0 * SR))
        mix[i0 : i0 + min(len(arr), n_tot - i0)] += arr[: min(len(arr), n_tot - i0)]
        if idx > 0:
            tk = synth_ui_tick(freq_hz=1440.0, dur_s=0.022, gain=0.055)
            ti = max(0, i0 - int(0.12 * SR))
            mix[ti : ti + len(tk)] += tk

    ec_i0 = int(round(endcard_t * SR))
    tk_end = synth_ui_tick(freq_hz=1240.0, dur_s=0.024, gain=0.065)
    mix[ec_i0 : ec_i0 + len(tk_end)] += tk_end
    ch = synth_resolve_chord(dur_s=min(1.65, total_dur - endcard_t - 0.04), gain=0.085)
    mix[ec_i0 : ec_i0 + len(ch)] += ch
    mix = np.tanh(mix / 0.38) * 0.38

    n_frames = int(round(total_dur * FPS))
    hop = SR / float(FPS)
    pk = float(np.percentile(np.abs(mix), 99.4)) or 1.0
    env = [round(min(1.0, float(np.sqrt(np.mean(mix[int(round(f * hop)) : min(n_tot, int(round((f + 1) * hop)))] ** 2))) / (pk * 0.42)), 4) for f in range(n_frames)]

    WORK_DIR.mkdir(parents=True, exist_ok=True)
    (WORK_DIR / "v4_voice_data.json").write_text(json.dumps({"total_dur": total_dur, "endcard_t": endcard_t, "clips": clips_meta, "env": env}), encoding="utf-8")
    print(f"V4 v6 VOICE TIMELINE: total={total_dur}s, endcard={endcard_t}s", flush=True)

    render_html_video(
        html_rel="v4_voices_live_acting.html",
        out_name="04_voice_acting_live_tags_16x9.mp4",
        dur_s=total_dur,
        mix_stereo=mix,
        target_lufs=-14.2,
    )


if __name__ == "__main__":
    main()
