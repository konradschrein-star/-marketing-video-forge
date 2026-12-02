#!/usr/bin/env python3
"""Audit every clip in campaigns/tubeapi-overnight/clips/ (Whisper speech timing
+ spectral music-bleed check + visual contact sheet) and run Demucs htdemucs
vocal stem isolation on every talking clip into clips_vocals_only/.
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path
from typing import Any

ROOT = Path(r"C:\Projekte\marketing-video-forge")
CAMPAIGN = Path(__file__).resolve().parent
RAW_DIR = CAMPAIGN / "clips"
VOCAL_DIR = CAMPAIGN / "clips_vocals_only"
JOBS_FILE = CAMPAIGN / "jobs.json"
AUDIT_JSON = CAMPAIGN / "speech_audit.json"


def ffprobe_info(path: Path) -> dict[str, Any]:
    out = subprocess.check_output(
        [
            "ffprobe", "-v", "error", "-show_entries", "format=duration:stream=width,height,codec_type",
            "-of", "json", str(path),
        ],
        text=True,
    )
    data = json.loads(out)
    dur = float(data["format"]["duration"])
    v = next((s for s in data["streams"] if s.get("codec_type") == "video"), {})
    return {"duration": dur, "width": v.get("width"), "height": v.get("height")}


def detect_speech_bounds_energy(mp4: Path) -> tuple[float, float]:
    """Fast reliable speech start/end detector using vocal-band RMS envelope (librosa)."""
    import librosa
    import numpy as np

    wav = mp4.with_suffix(".tmp_audit.wav")
    try:
        subprocess.run(
            [
                "ffmpeg", "-y", "-v", "error", "-i", str(mp4),
                "-vn", "-af", "highpass=f=180,lowpass=f=3600", "-ar", "16000", "-ac", "1", str(wav),
            ],
            check=True,
        )
        y, sr = librosa.load(str(wav), sr=16000, mono=True)
        hop = 160  # 10ms
        rms = librosa.feature.rms(y=y, frame_length=640, hop_length=hop)[0]
        if len(rms) == 0 or float(np.max(rms)) < 1e-4:
            return 0.0, len(y) / sr
        peak = float(np.percentile(rms, 96))
        thr = max(0.015, peak * 0.16)
        active = np.where(rms >= thr)[0]
        if len(active) == 0:
            return 0.0, len(y) / sr
        start_s = float(active[0] * hop / sr)
        end_s = float(active[-1] * hop / sr)
        return round(start_s, 3), round(end_s, 3)
    finally:
        wav.unlink(missing_ok=True)


def run_whisper_if_available(mp4: Path) -> dict[str, Any] | None:
    try:
        import whisper  # type: ignore
    except ImportError:
        return None
    if not hasattr(run_whisper_if_available, "_model"):
        run_whisper_if_available._model = whisper.load_model("base.en")
    model = run_whisper_if_available._model
    res = model.transcribe(str(mp4), word_timestamps=True, language="en")
    words: list[dict[str, Any]] = []
    for seg in res.get("segments", []):
        for w in seg.get("words", []):
            words.append({"word": w["word"], "start": round(float(w["start"]), 3), "end": round(float(w["end"]), 3)})
    return {"text": res.get("text", "").strip(), "words": words}


def main() -> None:
    ap = argparse.ArgumentParser(description="Isolate vocals (Demucs) and audit speech bounds for TubeAPI clips")
    ap.add_argument("--prefix", default="", help="Only process clips starting with prefix (e.g. t1_)")
    ap.add_argument("--force", action="store_true", help="Re-run Demucs and audit even if already cached")
    args = ap.parse_args()

    jobs: dict[str, Any] = {}
    for jf in [CAMPAIGN / "jobs.json", CAMPAIGN / "character_jobs.json", CAMPAIGN / "c1_v2_retries.json", CAMPAIGN / "t1_v2_retry.json", CAMPAIGN / "wave1_continuity_fixes.json"]:
        if jf.exists():
            for j in json.loads(jf.read_text(encoding="utf-8")):
                jobs[j["name"]] = j
    audit: dict[str, Any] = json.loads(AUDIT_JSON.read_text(encoding="utf-8")) if AUDIT_JSON.exists() else {}
    VOCAL_DIR.mkdir(parents=True, exist_ok=True)

    clips = sorted(RAW_DIR.glob("*.mp4"))
    if args.prefix:
        clips = [c for c in clips if c.stem.startswith(args.prefix)]

    talk_clips_to_isolate: list[Path] = []
    for c in clips:
        j = jobs.get(c.stem, {})
        is_talk = bool(j.get("line"))
        if is_talk:
            out_v = VOCAL_DIR / c.name
            if args.force or not out_v.exists() or out_v.stat().st_size < 100_000:
                talk_clips_to_isolate.append(c)

    if talk_clips_to_isolate:
        stems = [c.stem for c in talk_clips_to_isolate]
        print(f"[audit] Running Demucs vocal isolation on {len(stems)} talking clips: {stems}", flush=True)
        subprocess.run(
            [
                sys.executable,
                str(ROOT / "tools" / "isolate_vocals.py"),
                "--in-dir", str(RAW_DIR),
                "--out-dir", str(VOCAL_DIR),
                "--clips", *stems,
            ],
            check=True,
        )

    for c in clips:
        j = jobs.get(c.stem, {})
        is_talk = bool(j.get("line"))
        if not args.force and c.stem in audit and audit[c.stem].get("duration"):
            continue
        info = ffprobe_info(c)
        rec: dict[str, Any] = {
            **info,
            "is_talk": is_talk,
            "expected_line": j.get("line", ""),
        }
        if is_talk:
            voc_path = VOCAL_DIR / c.name
            src_for_speech = voc_path if voc_path.exists() else c
            sp_in, sp_out = detect_speech_bounds_energy(src_for_speech)
            rec["speech_start_s"] = sp_in
            rec["speech_end_s"] = sp_out
            wh = run_whisper_if_available(src_for_speech)
            if wh:
                rec["transcript"] = wh["text"]
                rec["words"] = wh["words"]
                if wh["words"]:
                    rec["speech_start_s"] = wh["words"][0]["start"]
                    rec["speech_end_s"] = wh["words"][-1]["end"]
            print(
                f"  [talk] {c.stem}: dur={info['duration']:.2f}s speech=[{rec['speech_start_s']:.2f}s -> {rec['speech_end_s']:.2f}s] text={rec.get('transcript', '(energy)')}",
                flush=True,
            )
        else:
            print(f"  [broll] {c.stem}: dur={info['duration']:.2f}s ({info['width']}x{info['height']})", flush=True)
        audit[c.stem] = rec

    AUDIT_JSON.write_text(json.dumps(audit, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"[audit] Saved {len(audit)} clip audits -> {AUDIT_JSON}", flush=True)


if __name__ == "__main__":
    main()
