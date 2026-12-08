"""Audit all 5 'Oma's 47 Channels' (Uploader 1:1) Omni 1.2 Flash clips:
  1. Demucs `htdemucs` vocal isolation on spoken clips (`om01_oma_opener`, `om03_oma_sunglasses`)
  2. Faster-Whisper word-level timestamps so not a single syllable is ever clipped
  3. Build 1fps square-cropped preview grids for all 5 clips so we visually verify exact framing & action timing
"""
from __future__ import annotations

import json
import subprocess
from pathlib import Path
from typing import Any

from PIL import Image, ImageDraw, ImageFont

BASE = Path(r"C:\Projekte\marketing-video-forge\campaigns\uploader-oma-1x1")
CLIPS = BASE / "clips"
VOCALS = BASE / "clips_vocals"
QA = BASE / "qa"
GRIDS = QA / "grids"

SPOKEN_CLIPS = ["om01_oma_opener", "om03_oma_sunglasses"]
ALL_CLIPS = [
    "om01_oma_opener",
    "om02_ghost_mouse_proof",
    "om03_oma_sunglasses",
    "om04_curtain_fleet_reveal",
    "om05_oma_teacup_toast",
]


def probe_duration(path: Path) -> float:
    out = subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", str(path)],
        text=True,
    ).strip()
    return float(out)


def build_clip_grid(video: Path, out_jpg: Path) -> None:
    dur = probe_duration(video)
    n_frames = max(6, min(8, int(round(dur))))
    times = [min(dur - 0.08, max(0.05, i * (dur / n_frames) + 0.12)) for i in range(n_frames)]
    cols = 4
    rows = (len(times) + cols - 1) // cols
    tw, th = 480, 270
    canvas = Image.new("RGB", (cols * tw, rows * th), (10, 10, 12))
    draw = ImageDraw.Draw(canvas)
    font = ImageFont.truetype(r"C:\Windows\Fonts\consolab.ttf", 20)
    tmp = out_jpg.parent / f"_tmp_{video.stem}"
    tmp.mkdir(parents=True, exist_ok=True)
    for idx, ts in enumerate(times):
        fp = tmp / f"f_{idx:02d}.jpg"
        subprocess.run(
            ["ffmpeg", "-y", "-v", "error", "-ss", f"{ts:.3f}", "-i", str(video), "-frames:v", "1", "-q:v", "2", str(fp)],
            check=True,
        )
        im = Image.open(fp).convert("RGB").resize((tw, th), Image.Resampling.LANCZOS)
        # Draw subtle 1:1 center crop guide lines so we see exact square crop safety at a glance!
        idraw = ImageDraw.Draw(im)
        sq_x0 = (tw - th) // 2
        sq_x1 = sq_x0 + th
        idraw.line([(sq_x0, 0), (sq_x0, th)], fill=(122, 148, 176), width=2)
        idraw.line([(sq_x1, 0), (sq_x1, th)], fill=(122, 148, 176), width=2)
        r, c = divmod(idx, cols)
        canvas.paste(im, (c * tw, r * th))
        draw.rectangle([c * tw + 6, r * th + 6, c * tw + 132, r * th + 34], fill=(0, 0, 0))
        draw.text((c * tw + 12, r * th + 9), f"t={ts:.2f}s", fill=(255, 255, 255), font=font)
        fp.unlink(missing_ok=True)
    try:
        tmp.rmdir()
    except OSError:
        pass
    out_jpg.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(out_jpg, quality=92)


def run_demucs_vocals(clip_name: str) -> Path:
    src = CLIPS / f"{clip_name}.mp4"
    VOCALS.mkdir(parents=True, exist_ok=True)
    out_wav = VOCALS / f"{clip_name}_vocals.wav"
    if out_wav.is_file() and out_wav.stat().st_size > 10_000:
        return out_wav
    raw_wav = VOCALS / f"{clip_name}_raw.wav"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(src), "-vn", "-ar", "48000", "-ac", "2", str(raw_wav)], check=True)
    sep_dir = VOCALS / "_demucs_tmp"
    subprocess.run(["python", "-m", "demucs", "--two-stems=vocals", "-n", "htdemucs", "-o", str(sep_dir), str(raw_wav)], check=True)
    voc_src = sep_dir / "htdemucs" / raw_wav.stem / "vocals.wav"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(voc_src), "-ar", "48000", "-ac", "2", str(out_wav)], check=True)
    return out_wav


def whisper_words(wav_path: Path) -> dict[str, Any]:
    from faster_whisper import WhisperModel
    model = WhisperModel("small", device="cpu", compute_type="int8")
    segments, _ = model.transcribe(str(wav_path), word_timestamps=True, language="en")
    words: list[dict[str, Any]] = []
    full_text: list[str] = []
    for seg in segments:
        full_text.append(seg.text.strip())
        for w in (seg.words or []):
            words.append({"word": w.word.strip(), "start": round(float(w.start), 3), "end": round(float(w.end), 3)})
    return {"text": " ".join(full_text).strip(), "words": words}


def main() -> None:
    QA.mkdir(parents=True, exist_ok=True)
    GRIDS.mkdir(parents=True, exist_ok=True)
    report: dict[str, Any] = {}
    for name in ALL_CLIPS:
        mp4 = CLIPS / f"{name}.mp4"
        if not mp4.is_file():
            report[name] = {"exists": False}
            print(f"[MISSING] {mp4}")
            continue
        dur = probe_duration(mp4)
        grid_p = GRIDS / f"{name}_grid.jpg"
        build_clip_grid(mp4, grid_p)
        entry: dict[str, Any] = {"exists": True, "duration": round(dur, 3), "grid": str(grid_p)}
        if name in SPOKEN_CLIPS:
            voc = run_demucs_vocals(name)
            wdata = whisper_words(voc)
            entry["vocals_wav"] = str(voc)
            entry["whisper"] = wdata
            print(f"[SPOKEN] {name} ({dur:.2f}s): {wdata['text']}")
            if wdata["words"]:
                print(f"         window: {wdata['words'][0]['start']:.2f}s -> {wdata['words'][-1]['end']:.2f}s")
        else:
            print(f"[FOLEY]  {name} ({dur:.2f}s): grid -> {grid_p}")
        report[name] = entry
    (QA / "oma_audit.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"Saved -> {QA / 'oma_audit.json'}")


if __name__ == "__main__":
    main()
