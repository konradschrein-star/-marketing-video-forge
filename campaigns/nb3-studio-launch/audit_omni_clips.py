"""Fast batched Demucs vocal isolation + Faster-Whisper word timestamps + visual preview grids for all 8 NB 3 Omni clips."""
from __future__ import annotations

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

BASE = Path(r"C:\Projekte\marketing-video-forge\campaigns\nb3-studio-launch")
CLIPS = BASE / "omni_clips"
VOCALS = BASE / "omni_vocals"
GRIDS = BASE / "qa" / "omni_grids"

CLIP_NAMES = [
    "d01_sam_3am",
    "d02_maya_switched",
    "d03_sam_skeptic",
    "d04_maya_layers",
    "d05_sam_floored",
    "d06_maya_closer",
    "m01_arthur_opener",
    "m02_arthur_closer",
]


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
    VOCALS.mkdir(parents=True, exist_ok=True)
    GRIDS.mkdir(parents=True, exist_ok=True)
    tmp_out = VOCALS / "_demucs_tmp"

    # Step 1: Generate all 8 grids + extract raw 48kHz stereo wavs immediately
    durs: dict[str, float] = {}
    need_demucs: list[Path] = []
    for name in CLIP_NAMES:
        mp4 = CLIPS / f"{name}.mp4"
        if not mp4.exists():
            print(f"[MISSING] {name}", flush=True)
            continue
        durs[name] = make_grid(mp4, GRIDS / f"{name}_grid.jpg")
        voc = VOCALS / f"{name}_vocals.wav"
        raw_wav = VOCALS / f"{name}_raw.wav"
        if not voc.exists():
            # Check if Demucs already wrote it to _demucs_tmp earlier
            cached = tmp_out / "htdemucs" / raw_wav.stem / "vocals.wav"
            if cached.exists() and cached.stat().st_size > 10000:
                shutil.copy2(cached, voc)
            else:
                if not raw_wav.exists():
                    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(mp4), "-ac", "2", "-ar", "48000", str(raw_wav)], check=True)
                need_demucs.append(raw_wav)
    print(f"Grids ready ({len(durs)}/8). Need Demucs for {len(need_demucs)} clips.", flush=True)

    # Step 2: Single batched Demucs call (loads model ONCE, uses -j 2 for fast throughput)
    if need_demucs:
        cmd = [
            sys.executable, "-m", "demucs",
            "--two-stems=vocals",
            "-j", "2",
            "-o", str(tmp_out),
            *[str(p) for p in need_demucs],
        ]
        subprocess.run(cmd, check=True)
        for raw_wav in need_demucs:
            name = raw_wav.stem.replace("_raw", "")
            voc_src = tmp_out / "htdemucs" / raw_wav.stem / "vocals.wav"
            shutil.copy2(voc_src, VOCALS / f"{name}_vocals.wav")

    # Step 3: Faster-Whisper word-level transcription on all 8 isolated vocals
    model = WhisperModel("small", device="cpu", compute_type="int8")
    out: dict[str, Any] = {}
    for name in CLIP_NAMES:
        if name not in durs:
            out[name] = {"exists": False}
            continue
        voc = VOCALS / f"{name}_vocals.wav"
        segs, _ = model.transcribe(str(voc), word_timestamps=True)
        words: list[dict[str, Any]] = []
        txt: list[str] = []
        for s in segs:
            txt.append(s.text.strip())
            for w in s.words or []:
                words.append({"word": w.word.strip(), "start": round(float(w.start), 3), "end": round(float(w.end), 3)})
        text = " ".join(txt).strip()
        out[name] = {
            "exists": True,
            "dur": durs[name],
            "vocals_wav": str(voc),
            "grid": str(GRIDS / f"{name}_grid.jpg"),
            "text": text,
            "words": words,
        }
        t0 = words[0]["start"] if words else 0.0
        t1 = words[-1]["end"] if words else durs[name]
        print(f"[OK] {name:20s} ({durs[name]:.2f}s) [{t0:.2f}->{t1:.2f}s]: {text}", flush=True)

    out_path = BASE / "qa" / "omni_audit.json"
    out_path.write_text(json.dumps(out, indent=2), encoding="utf-8")
    print("SAVED ->", out_path, flush=True)


if __name__ == "__main__":
    main()
