"""Audit all 4 Vice City Yacht PS2 Omni 1.2 Flash clips: exact Faster-Whisper word timestamps,
visual contact sheet (4 clips x 4 frames), and MP3 audio extraction for direct ear verification!
"""
from __future__ import annotations

import json
import subprocess
import tempfile
from pathlib import Path

from faster_whisper import WhisperModel
from PIL import Image, ImageDraw

BASE = Path(r"C:\Projekte\marketing-video-forge\campaigns\ps2-yacht-dmca-heist")
CLIPS_DIR = BASE / "clips"
QA_DIR = BASE / "qa"
CLIPS = [
    "yacht_01_vance_raid",
    "yacht_02_enzo_drop",
    "yacht_03_vance_vibes",
    "yacht_04_sal_overboard",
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
            for i, frac in enumerate((0.12, 0.36, 0.62, 0.88)):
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
    sheet.save(QA_DIR / "yacht_clips_audit_sheet.jpg", quality=92)
    (QA_DIR / "yacht_clips_audit.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print("AUDIT COMPLETE:", QA_DIR / "yacht_clips_audit_sheet.jpg", flush=True)


if __name__ == "__main__":
    main()
