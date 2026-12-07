"""Audit all 5 KPay Video 2 ('Bliss Meadow -> Spa Pings -> Sped-Up FINANZAMT') Omni clips:
  1. Demucs `htdemucs` vocal isolation on spoken clips (`kb01_meadow_skip`, `kb03_spa_pings`)
  2. Faster-Whisper word-level alignment on isolated vocals so we never clip a single syllable
  3. Build 1fps contact-sheet grids for every clip + master audit overview sheet for visual inspection
"""
from __future__ import annotations

import json
import subprocess
from pathlib import Path
from typing import Any

from PIL import Image, ImageDraw, ImageFont

BASE = Path(r"C:\Projekte\marketing-video-forge\campaigns\kpay-launch")
CLIPS = BASE / "clips_bliss"
VOCALS = BASE / "clips_bliss_vocals"
QA = BASE / "qa"
GRIDS = QA / "grids_bliss"

SPOKEN_CLIPS = ["kb01_meadow_skip", "kb03_spa_pings"]
ALL_CLIPS = [
    "kb01_meadow_skip",
    "kb02_meadow_jump",
    "kb03_spa_pings",
    "kb04_spa_zen_phone",
    "kb05_finanzamt_jumpscare",
]


def probe_duration(path: Path) -> float:
    out = subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", str(path)],
        text=True,
    ).strip()
    return float(out)


def extract_frame(video: Path, t_s: float, dst: Path) -> None:
    subprocess.run(
        [
            "ffmpeg", "-y", "-v", "error",
            "-ss", f"{t_s:.3f}", "-i", str(video),
            "-frames:v", "1", "-q:v", "2", str(dst),
        ],
        check=True,
    )


def build_clip_1fps_grid(video: Path, out_jpg: Path) -> None:
    dur = probe_duration(video)
    n_frames = max(4, min(8, int(round(dur))))
    times = [min(dur - 0.08, max(0.05, i * (dur / n_frames) + 0.15)) for i in range(n_frames)]
    cols = 4
    rows = (len(times) + cols - 1) // cols
    tw, th = 480, 270
    canvas = Image.new("RGB", (cols * tw, rows * th), (10, 10, 12))
    draw = ImageDraw.Draw(canvas)
    font = ImageFont.truetype(r"C:\Windows\Fonts\consolab.ttf", 20)
    tmp_dir = out_jpg.parent / f"_tmp_{video.stem}"
    tmp_dir.mkdir(parents=True, exist_ok=True)
    for idx, ts in enumerate(times):
        f_img = tmp_dir / f"f_{idx:02d}.jpg"
        extract_frame(video, ts, f_img)
        im = Image.open(f_img).convert("RGB").resize((tw, th), Image.Resampling.LANCZOS)
        r, c = divmod(idx, cols)
        canvas.paste(im, (c * tw, r * th))
        draw.rectangle([c * tw + 8, r * th + 8, c * tw + 135, r * th + 38], fill=(0, 0, 0))
        draw.text((c * tw + 14, r * th + 12), f"t={ts:.2f}s", fill=(255, 255, 255), font=font)
        f_img.unlink(missing_ok=True)
    try:
        tmp_dir.rmdir()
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
    subprocess.run(
        ["ffmpeg", "-y", "-v", "error", "-i", str(src), "-vn", "-ar", "48000", "-ac", "2", str(raw_wav)],
        check=True,
    )
    sep_dir = VOCALS / "_demucs_tmp"
    subprocess.run(
        ["python", "-m", "demucs", "--two-stems=vocals", "-n", "htdemucs", "-o", str(sep_dir), str(raw_wav)],
        check=True,
    )
    voc_src = sep_dir / "htdemucs" / raw_wav.stem / "vocals.wav"
    subprocess.run(
        ["ffmpeg", "-y", "-v", "error", "-i", str(voc_src), "-ar", "48000", "-ac", "2", str(out_wav)],
        check=True,
    )
    return out_wav


def whisper_words(wav_path: Path) -> dict[str, Any]:
    try:
        from faster_whisper import WhisperModel
        model = WhisperModel("small", device="cpu", compute_type="int8")
        segments, info = model.transcribe(str(wav_path), word_timestamps=True, language="en")
        words: list[dict[str, Any]] = []
        full_text: list[str] = []
        for seg in segments:
            full_text.append(seg.text.strip())
            for w in (seg.words or []):
                words.append({"word": w.word.strip(), "start": round(float(w.start), 3), "end": round(float(w.end), 3)})
        return {"text": " ".join(full_text).strip(), "words": words}
    except Exception as exc:
        return {"text": f"WHISPER_ERR: {exc}", "words": []}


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
        grid_path = GRIDS / f"{name}_grid.jpg"
        build_clip_1fps_grid(mp4, grid_path)
        entry: dict[str, Any] = {"exists": True, "duration": round(dur, 3), "grid": str(grid_path)}
        if name in SPOKEN_CLIPS:
            voc_wav = run_demucs_vocals(name)
            wdata = whisper_words(voc_wav)
            entry["vocals_wav"] = str(voc_wav)
            entry["whisper"] = wdata
            print(f"[SPOKEN] {name} ({dur:.2f}s): {wdata['text']}")
            if wdata["words"]:
                print(f"         speech window: {wdata['words'][0]['start']:.2f}s -> {wdata['words'][-1]['end']:.2f}s ({len(wdata['words'])} words)")
        else:
            print(f"[FOLEY]  {name} ({dur:.2f}s): grid -> {grid_path}")
        report[name] = entry

    out_json = QA / "bliss_audit.json"
    out_json.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(f"Saved audit report -> {out_json}")


if __name__ == "__main__":
    main()
