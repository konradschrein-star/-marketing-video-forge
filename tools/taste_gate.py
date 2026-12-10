"""Automated Mechanical Taste & Craft Gate (`tools/taste_gate.py`) for marketing-video-forge.

Every mistake Konrad catches becomes a permanent mechanical check here so the marketing engine
strictly improves over time and NEVER repeats a solved bug.

Usage:
  python tools/taste_gate.py --script path/to/script.py_or_html
  python tools/taste_gate.py --jobs path/to/omni_jobs.json
  python tools/taste_gate.py --layers path/to/layers_dir
  python tools/taste_gate.py --video path/to/final.mp4
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image

BANNED_COLORS_RE = re.compile(r"(#6366f1|#8b5cf6|#a855f7|#4f46e5|#818cf8|indigo-|purple-|violet-|fuchsia-)", re.I)
VENDOR_LEAK_RE = re.compile(r"\b(Lyria|Fish\s*Audio|Google\s*Vids|BELUGA|VeoFlow)\b", re.I)
NOISE_ROOM_RE = re.compile(r"(room_tone|room_air|gallery_air|ambient_air)[\s\S]{0,400}(standard_normal|randn|normal\()", re.I)


def check_script(path: Path) -> list[str]:
    errs: list[str] = []
    txt = path.read_text(encoding="utf-8", errors="ignore")
    if m := BANNED_COLORS_RE.search(txt):
        errs.append(f"[COLOR_BAN] Found banned purple/indigo token `{m.group(0)}` in {path.name}")
    if m := NOISE_ROOM_RE.search(txt):
        errs.append(f"[FAN_NOISE_BAN] Synthetic Gaussian/white noise inside room-air function in {path.name} (KONRAD_TASTE_RULES §11)")
    return errs


def check_jobs(path: Path) -> list[str]:
    errs: list[str] = []
    jobs: list[dict[str, Any]] = json.loads(path.read_text(encoding="utf-8"))
    for j in jobs:
        nm = j.get("name", "?")
        prompt = str(j.get("prompt", ""))
        line = str(j.get("line", ""))
        # Rule 13: Talking characters MUST use raw native video-model acting (no flat preset TTS voice lock)
        if j.get("voices") and (line or j.get("speaker")):
            errs.append(
                f"[RULE_13_TTS_OVER_CHAR] Job `{nm}` locks talking character `{j.get('speaker')}` to `voices={j['voices']}` — "
                f"omit `voices` so Omni generates expressive native emotional acting & foley!"
            )
        if m := VENDOR_LEAK_RE.search(line):
            errs.append(f"[VENDOR_LEAK] Spoken line in `{nm}` leaks `{m.group(0)}`")
        if "—" in line or "–" in line:
            errs.append(f"[EM_DASH] Spoken line in `{nm}` contains em/en dash")
    return errs


def check_layers(layers_dir: Path) -> list[str]:
    """Rule 17: Verify background/mid-ground terrain layers (`layer_00`, `layer_01`) have ZERO transparent holes below top silhouette."""
    errs: list[str] = []
    for fname in ("layer_00.png", "layer_01.png"):
        p = layers_dir / fname
        if not p.exists():
            continue
        rgba = np.array(Image.open(p).convert("RGBA"))
        h, w, _ = rgba.shape
        alpha = rgba[:, :, 3]
        hole_px = 0
        total_below = 0
        for x in range(w):
            ys = np.where(alpha[:, x] > 180)[0]
            if len(ys) == 0:
                continue
            ty = int(ys[0])
            below = alpha[ty:, x]
            total_below += len(below)
            hole_px += int(np.sum(below < 200))
        if total_below > 0:
            pct = 100.0 * hole_px / float(total_below)
            if pct > 1.5:
                errs.append(
                    f"[RULE_17_PARALLAX_HOLE] {layers_dir.name}/{fname} has {pct:.1f}% transparent occlusion holes below horizon — "
                    f"run fill_parallax_holes.py before 3D parallax rendering!"
                )
    return errs


def check_video(mp4: Path) -> list[str]:
    errs: list[str] = []
    if not mp4.exists():
        return [f"[MISSING] {mp4}"]
    out = subprocess.check_output(
        [
            "ffprobe", "-v", "error", "-select_streams", "v:0",
            "-show_entries", "stream=pix_fmt,color_range,width,height,r_frame_rate",
            "-of", "json", str(mp4),
        ],
        text=True,
    )
    info = json.loads(out)["streams"][0]
    if info.get("pix_fmt") != "yuv420p":
        errs.append(f"[PIX_FMT] {mp4.name} pix_fmt={info.get('pix_fmt')} (must be yuv420p)")
    if info.get("color_range") not in ("tv", "mpeg"):
        errs.append(f"[COLOR_RANGE] {mp4.name} color_range={info.get('color_range')} (must be tv)")
    return errs


def main() -> None:
    ap = argparse.ArgumentParser(description="Run automated Taste & Craft Gate checks")
    ap.add_argument("--script", type=Path, nargs="*")
    ap.add_argument("--jobs", type=Path, nargs="*")
    ap.add_argument("--layers", type=Path, nargs="*")
    ap.add_argument("--video", type=Path, nargs="*")
    args = ap.parse_args()

    all_errs: list[str] = []
    for p in args.script or []:
        all_errs.extend(check_script(p))
    for p in args.jobs or []:
        all_errs.extend(check_jobs(p))
    for p in args.layers or []:
        all_errs.extend(check_layers(p))
    for p in args.video or []:
        all_errs.extend(check_video(p))

    if all_errs:
        print(f"TASTE_GATE FAILED ({len(all_errs)} issues):")
        for e in all_errs:
            print("  FAIL:", e)
        sys.exit(1)
    print("TASTE_GATE PASSED (0 issues)")


if __name__ == "__main__":
    main()
