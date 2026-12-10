"""Audit all 16 PS2 Billionaire Drama Omni 1.2 Flash clips in one fast pass:
  1. Extract raw WAV + run ONE batched Demucs (`htdemucs --two-stems=vocals -j 1`) pass (zero CPU thrashing).
  2. Transcribe every Demucs vocal stem with Faster-Whisper (`small`, word timestamps).
  3. Score word fidelity vs target script line & verify zero clipped endings.
  4. Build 3 high-res visual contact sheets (`qa/grid_nb3.jpg`, `qa/grid_song_gen.jpg`, `qa/grid_footage_analysis.jpg`)
     showing 4 timestamps per clip (`0.25s, 2.2s, 4.6s, 7.1s`) for instant visual inspection.
"""
from __future__ import annotations

import difflib
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any

import cv2
import numpy as np
from faster_whisper import WhisperModel
from PIL import Image, ImageDraw, ImageFont

BASE = Path(r"C:\Projekte\marketing-video-forge\campaigns\ps2-billionaire-dramas")
CLIPS_DIR = BASE / "clips"
VOCALS_DIR = BASE / "vocals"
QA_DIR = BASE / "qa"


def norm_words(text: str) -> list[str]:
    t = text.lower().replace("3d", "three d").replace("4k", "four k").replace("tubeapi", "tube api")
    return re.findall(r"[a-z0-9']+", t)


def sample_clip_row(mp4: Path, label: str) -> tuple[Image.Image, float]:
    cap = cv2.VideoCapture(str(mp4))
    fps = cap.get(cv2.CAP_PROP_FPS) or 24.0
    n = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    dur = n / fps
    stamps = [0.25, min(2.20, dur * 0.30), min(4.60, dur * 0.62), max(0.5, dur - 0.40)]
    tw, th = 480, 270
    row = Image.new("RGB", (tw * 4, th), (12, 13, 16))
    for i, ts in enumerate(stamps):
        cap.set(cv2.CAP_PROP_POS_FRAMES, min(max(0, n - 1), int(ts * fps)))
        ok, fr = cap.read()
        if not ok:
            continue
        im = Image.fromarray(cv2.cvtColor(fr, cv2.COLOR_BGR2RGB)).resize((tw, th), Image.Resampling.LANCZOS)
        d = ImageDraw.Draw(im)
        tag = f"{label}  t={ts:.2f}s" if i == 0 else f"t={ts:.2f}s"
        box_w = 240 if i == 0 else 92
        d.rectangle([0, 0, box_w, 26], fill=(0, 0, 0))
        d.text((8, 6), tag, fill=(255, 255, 255))
        row.paste(im, (i * tw, 0))
    cap.release()
    return row, round(dur, 3)


def main() -> None:
    VOCALS_DIR.mkdir(parents=True, exist_ok=True)
    QA_DIR.mkdir(parents=True, exist_ok=True)
    jobs: list[dict[str, Any]] = json.loads((BASE / "ps2_jobs.json").read_text(encoding="utf-8"))

    durs: dict[str, float] = {}
    rows_by_campaign: dict[str, list[Image.Image]] = {"nb3": [], "song_gen": [], "footage_analysis": []}
    need_demucs: list[Path] = []

    for j in jobs:
        name = j["name"]
        mp4 = CLIPS_DIR / f"{name}.mp4"
        if not mp4.exists() or mp4.stat().st_size < 10_000:
            print(f"[MISSING] {name}", flush=True)
            continue
        row_im, dur = sample_clip_row(mp4, f"{name} ({j['speaker']})")
        durs[name] = dur
        rows_by_campaign[j["campaign"]].append(row_im)

        voc = VOCALS_DIR / f"{name}_vocals.wav"
        raw_wav = VOCALS_DIR / f"{name}_raw.wav"
        if not voc.exists():
            if not raw_wav.exists():
                subprocess.run(
                    ["ffmpeg", "-y", "-v", "error", "-i", str(mp4), "-ac", "2", "-ar", "48000", str(raw_wav)],
                    check=True,
                )
            need_demucs.append(raw_wav)

    for camp, rows in rows_by_campaign.items():
        if not rows:
            continue
        w, h = rows[0].size
        sheet = Image.new("RGB", (w, h * len(rows)), (0, 0, 0))
        for idx, r_im in enumerate(rows):
            sheet.paste(r_im, (0, idx * h))
        out_grid = QA_DIR / f"grid_{camp}.jpg"
        sheet.save(out_grid, quality=90)
        print(f"GRID READY: {out_grid} ({len(rows)} clips)", flush=True)

    tmp_out = VOCALS_DIR / "_demucs_tmp"
    if need_demucs:
        print(f"Running single-batch Demucs (-j 1) on {len(need_demucs)} clips...", flush=True)
        subprocess.run(
            [sys.executable, "-m", "demucs", "--two-stems=vocals", "-j", "1", "-o", str(tmp_out), *[str(p) for p in need_demucs]],
            check=True,
        )
        for raw_wav in need_demucs:
            name = raw_wav.stem.replace("_raw", "")
            shutil.copy2(tmp_out / "htdemucs" / raw_wav.stem / "vocals.wav", VOCALS_DIR / f"{name}_vocals.wav")
            raw_wav.unlink(missing_ok=True)
        shutil.rmtree(tmp_out, ignore_errors=True)

    print("Running Faster-Whisper word-timestamp audit...", flush=True)
    model = WhisperModel("small", device="cpu", compute_type="int8")
    report: dict[str, Any] = {}
    for j in jobs:
        name = j["name"]
        if name not in durs:
            report[name] = {"exists": False}
            continue
        voc = VOCALS_DIR / f"{name}_vocals.wav"
        segs, _ = model.transcribe(str(voc), word_timestamps=True, language="en")
        words: list[dict[str, Any]] = []
        txt_parts: list[str] = []
        for s in segs:
            txt_parts.append(s.text.strip())
            for w in s.words or []:
                words.append({
                    "word": w.word.strip(),
                    "start": round(float(w.start), 3),
                    "end": round(float(w.end), 3),
                })
        heard = " ".join(txt_parts).strip()
        target = j["line"]
        sim = round(difflib.SequenceMatcher(None, norm_words(target), norm_words(heard)).ratio(), 3)
        first_t = words[0]["start"] if words else 0.0
        last_t = words[-1]["end"] if words else durs[name]
        report[name] = {
            "exists": True,
            "campaign": j["campaign"],
            "speaker": j["speaker"],
            "dur": durs[name],
            "target": target,
            "heard": heard,
            "similarity": sim,
            "first_word_t": first_t,
            "last_word_t": last_t,
            "vocals_wav": str(voc),
            "words": words,
        }
        flag = "OK" if sim >= 0.72 and last_t <= durs[name] - 0.12 else "CHECK"
        print(
            f"  [{flag:5s}] {name:11s} ({j['speaker']:6s}) dur={durs[name]:.2f}s "
            f"speech={first_t:.2f}->{last_t:.2f}s sim={sim:.2f} | {heard}",
            flush=True,
        )

    out_json = BASE / "audit_report.json"
    out_json.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(f"AUDIT COMPLETE -> {out_json}", flush=True)


if __name__ == "__main__":
    main()
