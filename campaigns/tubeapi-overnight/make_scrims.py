#!/usr/bin/env python3
"""Generate ultra-clean feathered obsidian (#08090A) transparent PNG gradient scrims
for cinema-grade subtitle and chapter-title legibility across 16:9 and 9:16 videos.
"""
from __future__ import annotations

from pathlib import Path
from PIL import Image

OUT = Path(r"C:\Projekte\marketing-video-forge\campaigns\tubeapi-overnight\cards")
OUT.mkdir(parents=True, exist_ok=True)


def make_vertical_gradient(w: int, h: int, alpha_fn) -> Image.Image:
    # Build 1px-wide vertical strip then resize horizontally (instant, lossless)
    strip = Image.new("RGBA", (1, h), (8, 9, 10, 0))
    px = strip.load()
    for y in range(h):
        a = max(0, min(255, int(round(alpha_fn(y / max(1, h - 1)) * 255))))
        px[0, y] = (8, 9, 10, a)
    return strip.resize((w, h), Image.Resampling.NEAREST)


def smoothstep(edge0: float, edge1: float, x: float) -> float:
    t = max(0.0, min(1.0, (x - edge0) / (edge1 - edge0)))
    return t * t * (3.0 - 2.0 * t)


def main() -> None:
    # 16:9 bottom subtitle scrim: invisible above 72%, smooth dark ramp to 0.72 at bottom
    im_16_bot = make_vertical_gradient(1920, 1080, lambda ny: 0.72 * smoothstep(0.72, 0.98, ny))
    im_16_bot.save(OUT / "scrim_16x9_bottom.png")

    # 16:9 top intro title scrim: 0.68 at top fading cleanly to 0 by 24%
    im_16_top = make_vertical_gradient(1920, 1080, lambda ny: 0.68 * (1.0 - smoothstep(0.02, 0.24, ny)))
    im_16_top.save(OUT / "scrim_16x9_top.png")

    # 9:16 mobile-safe caption band scrim (centered around MarginV=335 => y ~ 0.77..0.84)
    def reel_sub_alpha(ny: float) -> float:
        # Subtle top fade for hook badge (top 14%) + smooth bottom caption band (0.68..0.96)
        bot = 0.64 * smoothstep(0.66, 0.80, ny) * (1.0 - 0.35 * smoothstep(0.92, 1.0, ny))
        return bot

    im_9_sub = make_vertical_gradient(1080, 1920, reel_sub_alpha)
    im_9_sub.save(OUT / "scrim_9x16_subs.png")

    im_9_top = make_vertical_gradient(1080, 1920, lambda ny: 0.56 * (1.0 - smoothstep(0.04, 0.18, ny)))
    im_9_top.save(OUT / "scrim_9x16_top.png")

    print("Rendered cinema scrims ->", OUT)


if __name__ == "__main__":
    main()
