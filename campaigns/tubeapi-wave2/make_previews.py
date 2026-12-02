#!/usr/bin/env python3
"""Render mid-frame preview strips for all generated Wave 2 clips so we inspect
character consistency & visual craft BEFORE mastering.
"""
from __future__ import annotations

import subprocess
from pathlib import Path
from PIL import Image, ImageDraw

CLIPS = Path(r"C:\Projekte\marketing-video-forge\campaigns\tubeapi-wave2\clips")
QA = Path(r"C:\Projekte\marketing-video-forge\campaigns\tubeapi-wave2\qa")
QA.mkdir(parents=True, exist_ok=True)


def make_strip(prefix: str, out_name: str, w: int, h: int) -> None:
    files = sorted(CLIPS.glob(f"{prefix}*.mp4"))
    if not files:
        return
    tmp = QA / f".tmp_{prefix}"
    tmp.mkdir(parents=True, exist_ok=True)
    thumbs: list[tuple[str, Path]] = []
    for f in files:
        for t in (1.5, 5.5):
            fp = tmp / f"{f.stem}_{t:.1f}.jpg"
            subprocess.run(
                [
                    "ffmpeg", "-y", "-v", "error", "-ss", str(t), "-i", str(f),
                    "-frames:v", "1", "-vf", f"scale={w}:{h}", "-q:v", "3", str(fp),
                ],
                check=True,
            )
            thumbs.append((f"{f.stem}@{t:.1f}s", fp))
    cols = len(files)
    rows = 2
    sheet = Image.new("RGB", (cols * w, rows * h), (8, 9, 10))
    draw = ImageDraw.Draw(sheet)
    for i, (lbl, fp) in enumerate(thumbs):
        c, r = divmod(i, 2)
        im = Image.open(fp)
        sheet.paste(im, (c * w, r * h))
        draw.rectangle([c * w + 4, r * h + 4, c * w + w - 4, r * h + 26], fill=(8, 9, 10))
        draw.text((c * w + 8, r * h + 8), lbl[:28], fill=(163, 182, 203))
        fp.unlink(missing_ok=True)
    sheet.save(QA / out_name, quality=90)
    tmp.rmdir()
    print("Saved", QA / out_name)


def main() -> None:
    make_strip("w2_c3_", "preview_w2_c3_tim.jpg", 270, 480)
    make_strip("w2_c4_", "preview_w2_c4_billy2.jpg", 270, 480)
    make_strip("w2_m4_", "preview_w2_m4_mafia4.jpg", 320, 180)


if __name__ == "__main__":
    main()
