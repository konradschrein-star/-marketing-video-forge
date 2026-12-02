#!/usr/bin/env python3
"""Demucs vocal isolation + Whisper word-level timestamp audit for Wave 2 clips."""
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


def run_whisper(mp4: Path) -> dict[str, Any]:
    import whisper  # type: ignore

    if not hasattr(run_whisper, "_model"):
        run_whisper._model = whisper.load_model("base.en")
    res = run_whisper._model.transcribe(str(mp4), word_timestamps=True, language="en")
    words: list[dict[str, Any]] = []
    for seg in res.get("segments", []):
        for w in seg.get("words", []):
            words.append({"word": w["word"], "start": round(float(w["start"]), 3), "end": round(float(w["end"]), 3)})
    return {"text": res.get("text", "").strip(), "words": words}


def main() -> None:
    ap = argparse.ArgumentParser(description="Isolate vocals (Demucs) and Whisper-audit Wave 2 clips")
    ap.add_argument("--prefix", default="", help="Only process clips starting with prefix")
    ap.add_argument("--force", action="store_true", help="Re-run even if cached")
    args = ap.parse_args()

    jobs: dict[str, Any] = {}
    for jf in sorted(CAMPAIGN.glob("*jobs*.json")) + sorted(CAMPAIGN.glob("*retr*.json")):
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
        if bool(j.get("line")):
            out_v = VOCAL_DIR / c.name
            if args.force or not out_v.exists() or out_v.stat().st_size < 100_000:
                talk_clips_to_isolate.append(c)

    if talk_clips_to_isolate:
        stems = [c.stem for c in talk_clips_to_isolate]
        print(f"[audit-w2] Demucs vocal isolation on {len(stems)} clips: {stems}", flush=True)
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
            wh = run_whisper(voc_path if voc_path.exists() else c)
            rec["transcript"] = wh["text"]
            rec["words"] = wh["words"]
            rec["speech_start_s"] = wh["words"][0]["start"] if wh["words"] else 0.0
            rec["speech_end_s"] = wh["words"][-1]["end"] if wh["words"] else info["duration"] - 0.5
            print(
                f"  [talk] {c.stem}: dur={info['duration']:.2f}s [{rec['speech_start_s']:.2f}s -> {rec['speech_end_s']:.2f}s] {rec['transcript']!r}",
                flush=True,
            )
        else:
            print(f"  [broll] {c.stem}: dur={info['duration']:.2f}s ({info['width']}x{info['height']})", flush=True)
        audit[c.stem] = rec

    AUDIT_JSON.write_text(json.dumps(audit, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"[audit-w2] Saved {len(audit)} clip audits -> {AUDIT_JSON}", flush=True)


if __name__ == "__main__":
    main()
