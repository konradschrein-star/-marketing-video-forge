"""Audit all 4 PS2 Midnight Pawn Shop Omni 1.2 Flash clips via Faster-Whisper word timestamps,
4x4 contact sheet, and extracted MP3s for direct ear verification.
"""
from __future__ import annotations

import json
import subprocess
import tempfile
from pathlib import Path

from faster_whisper import WhisperModel
from PIL import Image, ImageDraw

BASE = Path(r"C:\Projekte\marketing-video-forge\campaigns\tubeapi-seedance-launch")
CLIPS_DIR = BASE / "ps2_clips"
QA_DIR = BASE / "qa"
CLIPS = [
    "pawn_01_marco_broke",
    "pawn_02_rita_roasts",
    "pawn_03_marco_shocked",
    "pawn_04_boots_teaser",
]


def main() -> None:
    QA_DIR.mkdir(parents=True, exist_ok=True)
    model = WhisperModel("small", device="cpu", compute_type="int8")
    report = {}
    rows: list[list[Image.Image]] = []

    for name in CLIPS:
        mp4 = CLIPS_DIR / f"{name}.mp4"
        mp3 = QA_DIR / f"{name}.mp3"
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(mp4), "-vn", "-c:a", "libmp3lame", "-b:a", "192k", str(mp3)], check=True)
        dur = float(subprocess.check_output(
            ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", str(mp4)],
            text=True,
        ).strip())
        segs, _ = model.transcribe(str(mp4), word_timestamps=True)
        words = []
        txt = []
        for s in segs:
            txt.append(s.text.strip())
            for w in s.words or []:
                words.append({"w": w.word.strip(), "s": round(float(w.start), 3), "e": round(float(w.end), 3)})
        report[name] = {
            "dur": round(dur, 3),
            "first_word": words[0]["s"] if words else None,
            "last_word": words[-1]["e"] if words else None,
            "text": " ".join(txt).strip(),
            "words": words,
        }
        print(f"=== {name} ({dur:.2f}s) [{report[name]['first_word']} -> {report[name]['last_word']}] ===", flush=True)
        print("  ", report[name]["text"], flush=True)

        row_imgs: list[Image.Image] = []
        with tempfile.TemporaryDirectory() as td:
            for i, frac in enumerate((0.12, 0.38, 0.65, 0.88)):
                ts = max(0.05, min(dur - 0.1, dur * frac))
                fp = Path(td) / f"f{i}.png"
                subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", f"{ts:.3f}", "-i", str(mp4), "-frames:v", "1", str(fp)], check=True)
                im = Image.open(fp).convert("RGB").resize((640, 360), Image.Resampling.LANCZOS)
                d = ImageDraw.Draw(im)
                d.rectangle([0, 0, 290, 30], fill=(0, 0, 0))
                d.text((8, 6), f"{name} t={ts:.2f}s", fill=(255, 255, 255))
                row_imgs.append(im)
        rows.append(row_imgs)

    sheet = Image.new("RGB", (640 * 4, 360 * len(rows)), (0, 0, 0))
    for r_i, row in enumerate(rows):
        for c_i, im in enumerate(row):
            sheet.paste(im, (c_i * 640, r_i * 360))
    sheet.save(QA_DIR / "pawn_clips_audit_sheet.jpg", quality=92)
    (QA_DIR / "pawn_clips_audit.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print("PAWN AUDIT COMPLETE", flush=True)


if __name__ == "__main__":
    main()
