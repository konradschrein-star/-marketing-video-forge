"""Reusable batched Demucs vocal isolation + Faster-Whisper word timestamps + visual preview grids for Omni drama clips."""
from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any

import cv2
import numpy as np
from faster_whisper import WhisperModel
from PIL import Image, ImageDraw


def make_grid(mp4: Path, out_jpg: Path) -> float:
    cap = cv2.VideoCapture(str(mp4))
    fps = cap.get(cv2.CAP_PROP_FPS) or 24.0
    n = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    dur = n / fps
    if not out_jpg.exists():
        stamps = np.linspace(0.12, max(0.5, dur - 0.35), 8)
        tiles: list[Image.Image] = []
        for ts in stamps:
            cap.set(cv2.CAP_PROP_POS_FRAMES, min(n - 1, int(ts * fps)))
            ok, fr = cap.read()
            if not ok:
                continue
            im = Image.fromarray(cv2.cvtColor(fr, cv2.COLOR_BGR2RGB)).resize((480, 270), Image.Resampling.LANCZOS)
            d = ImageDraw.Draw(im)
            d.rectangle([0, 0, 105, 24], fill=(0, 0, 0))
            d.text((6, 5), f"t={ts:.2f}s", fill=(255, 255, 255))
            tiles.append(im)
        sheet = Image.new("RGB", (480 * 4, 270 * 2), (0, 0, 0))
        for i, im in enumerate(tiles[:8]):
            sheet.paste(im, ((i % 4) * 480, (i // 4) * 270))
        out_jpg.parent.mkdir(parents=True, exist_ok=True)
        sheet.save(out_jpg, quality=90)
    cap.release()
    return round(dur, 3)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--campaign", required=True)
    args = ap.parse_args()

    base = Path(args.campaign)
    clips_dir = base / "omni_clips"
    vocals_dir = base / "omni_vocals"
    grids_dir = base / "qa" / "omni_grids"
    vocals_dir.mkdir(parents=True, exist_ok=True)
    grids_dir.mkdir(parents=True, exist_ok=True)
    tmp_out = vocals_dir / "_demucs_tmp"

    jobs = json.loads((base / "omni_jobs.json").read_text(encoding="utf-8"))
    names = [j["name"] for j in jobs]

    durs: dict[str, float] = {}
    need_demucs: list[Path] = []
    for name in names:
        mp4 = clips_dir / f"{name}.mp4"
        if not mp4.exists() or mp4.stat().st_size < 10000:
            print(f"[MISSING] {name}", flush=True)
            continue
        durs[name] = make_grid(mp4, grids_dir / f"{name}_grid.jpg")
        voc = vocals_dir / f"{name}_vocals.wav"
        raw_wav = vocals_dir / f"{name}_raw.wav"
        if not voc.exists():
            if not raw_wav.exists():
                subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(mp4), "-ac", "2", "-ar", "48000", str(raw_wav)], check=True)
            need_demucs.append(raw_wav)

    print(f"Grids ready ({len(durs)}/{len(names)}). Need Demucs for {len(need_demucs)} clips.", flush=True)
    if need_demucs:
        subprocess.run(
            [sys.executable, "-m", "demucs", "--two-stems=vocals", "-j", "1", "-o", str(tmp_out), *[str(p) for p in need_demucs]],
            check=True,
        )
        for raw_wav in need_demucs:
            name = raw_wav.stem.replace("_raw", "")
            shutil.copy2(tmp_out / "htdemucs" / raw_wav.stem / "vocals.wav", vocals_dir / f"{name}_vocals.wav")

    model = WhisperModel("small", device="cpu", compute_type="int8")
    out: dict[str, Any] = {}
    for name in names:
        if name not in durs:
            out[name] = {"exists": False}
            continue
        voc = vocals_dir / f"{name}_vocals.wav"
        segs, _ = model.transcribe(str(voc), word_timestamps=True)
        words, txt = [], []
        for s in segs:
            txt.append(s.text.strip())
            for w in s.words or []:
                words.append({"word": w.word.strip(), "start": round(float(w.start), 3), "end": round(float(w.end), 3)})
        text = " ".join(txt).strip()
        out[name] = {"exists": True, "dur": durs[name], "vocals_wav": str(voc), "grid": str(grids_dir / f"{name}_grid.jpg"), "text": text, "words": words}
        t0 = words[0]["start"] if words else 0.0
        t1 = words[-1]["end"] if words else durs[name]
        print(f"[OK] {name:22s} ({durs[name]:.2f}s) [{t0:.2f}->{t1:.2f}s]: {text}", flush=True)

    out_path = base / "qa" / "omni_audit.json"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(out, indent=2), encoding="utf-8")
    print("SAVED ->", out_path, flush=True)


if __name__ == "__main__":
    main()
