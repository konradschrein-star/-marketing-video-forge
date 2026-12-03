#!/usr/bin/env python3
"""Render ultra-minimal, silky sub-pixel animated TubeAPI.io end cards directly via
Playwright/Chromium GPU compositing (ZERO FFmpeg zoompan pixel-stepping ever).

Design philosophy (quiet luxury, one focus point):
- Zero clutter: no corner badges, no episode tags, no bottom spec chip rows.
- Pure obsidian #08090A canvas with subtle Slate Blue #7A94B0 atmospheric light.
- Smooth cubic-bezier sub-pixel transform scale + clean staggered fade-in of:
  1) Official 4-quadrant interlocking Star Crest + TubeAPI.io wordmark
  2) ONE sharp headline (3-6 words max)
  3) Clean Slate Blue `tubeapi.io ->` pill
"""
from __future__ import annotations

import base64
import json
import math
import subprocess
import tempfile
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(r"C:\Projekte\marketing-video-forge")
BRAND = json.loads((ROOT / "brands" / "tubeapi" / "brand.json").read_text(encoding="utf-8"))
INTER_B64 = base64.b64encode((ROOT / "brands" / "tubeapi" / "fonts" / "Inter.woff2").read_bytes()).decode("ascii")
MONO_B64 = base64.b64encode((ROOT / "brands" / "tubeapi" / "fonts" / "GeistMono.woff2").read_bytes()).decode("ascii")
LOGO_PATHS = "".join(f'<path d="{d}"/>' for d in BRAND["logo"]["paths"])


def _ease_out_cubic(x: float) -> float:
    x = max(0.0, min(1.0, x))
    return 1.0 - (1.0 - x) ** 3


def _build_html(
    width: int,
    height: int,
    headline: str,
    subline: str = "",
    cta: str = "tubeapi.io",
) -> str:
    is_vert = height > width
    head_px = 86 if is_vert else 88
    sub_px = 30 if is_vert else 28
    brand_px = 38 if is_vert else 34
    logo_px = 48 if is_vert else 44
    cta_px = 40 if is_vert else 36
    pad_x = 76 if is_vert else 120
    sub_html = f'<p class="subline" id="el-sub">{subline}</p>' if subline else ""

    return f"""<!doctype html>
<html><head><meta charset="utf-8"><style>
@font-face {{ font-family:'Inter'; src:url('data:font/woff2;base64,{INTER_B64}') format('woff2'); font-weight:100 900; }}
@font-face {{ font-family:'GeistMono'; src:url('data:font/woff2;base64,{MONO_B64}') format('woff2'); font-weight:100 900; }}
* {{ box-sizing:border-box; margin:0; padding:0; }}
html, body {{
  width:{width}px; height:{height}px; overflow:hidden; background:#08090A; color:#F7F7F8;
  font-family:'Inter',sans-serif; -webkit-font-smoothing:antialiased; text-rendering:geometricPrecision;
}}
.stage {{
  position:relative; width:{width}px; height:{height}px;
  display:flex; flex-direction:column; align-items:center; justify-content:center;
  padding:0 {pad_x}px; text-align:center;
  background:
    radial-gradient(880px 560px at 50% 45%, rgba(122,148,176,0.16) 0%, rgba(122,148,176,0.04) 46%, rgba(8,9,10,0) 76%),
    #08090A;
}}
.inner {{
  display:flex; flex-direction:column; align-items:center; justify-content:center;
  will-change:transform, opacity; transform-origin:50% 50%;
}}
.brand {{
  display:inline-flex; align-items:center; gap:16px; margin-bottom:40px;
  will-change:transform, opacity;
}}
.brand svg {{ width:{logo_px}px; height:{logo_px}px; fill:#7A94B0; }}
.brand span {{ font-size:{brand_px}px; font-weight:600; letter-spacing:-0.025em; color:#F7F7F8; }}
.brand .tld {{ color:#A3B6CB; font-weight:500; }}
.headline {{
  font-size:{head_px}px; font-weight:700; letter-spacing:-0.04em; line-height:1.06;
  color:#F7F7F8; max-width:{width - pad_x * 2}px; margin-bottom:{24 if subline else 48}px;
  will-change:transform, opacity;
}}
.subline {{
  font-size:{sub_px}px; font-weight:420; line-height:1.42; color:#8C8C92;
  max-width:780px; margin-bottom:46px; will-change:transform, opacity;
}}
.cta {{
  display:inline-flex; align-items:center; gap:16px; padding:22px 54px; border-radius:14px;
  background:#7A94B0; color:#08090A; font-family:'GeistMono',monospace; font-size:{cta_px}px;
  font-weight:700; letter-spacing:0.01em; box-shadow:0 18px 50px rgba(0,0,0,0.55);
  will-change:transform, opacity;
}}
</style></head><body>
  <div class="stage" id="stage">
    <div class="inner" id="inner">
      <div class="brand" id="el-brand">
        <svg viewBox="0 0 512 512">{LOGO_PATHS}</svg>
        <span>TubeAPI<span class="tld">.io</span></span>
      </div>
      <h1 class="headline" id="el-head">{headline}</h1>
      {sub_html}
      <div class="cta" id="el-cta"><span>{cta}</span><span>&rarr;</span></div>
    </div>
  </div>
</body></html>"""


def render_endcard_mp4(
    out_mp4: Path,
    headline: str,
    subline: str = "",
    cta: str = "tubeapi.io",
    width: int = 1920,
    height: int = 1080,
    dur_s: float = 3.0,
    fps: int = 24,
) -> Path:
    """Render silky GPU-composited sub-pixel animated end card MP4 (no FFmpeg zoompan)."""
    out_mp4.parent.mkdir(parents=True, exist_ok=True)
    n_frames = max(12, int(round(dur_s * fps)))
    html = _build_html(width, height, headline=headline, subline=subline, cta=cta)

    with tempfile.TemporaryDirectory(prefix="mvf_endcard_") as tmp:
        tmp_dir = Path(tmp)
        with sync_playwright() as p:
            browser = p.chromium.launch(channel="msedge", headless=True)
            page = browser.new_page(viewport={"width": width, "height": height}, device_scale_factor=1)
            page.set_content(html, wait_until="load")
            page.evaluate("document.fonts.ready")

            for i in range(n_frames):
                t = i / fps
                # Gentle smooth sub-pixel camera drift 0.985 -> 1.015 (GPU antialiased, zero integer stepping!)
                p_drift = t / max(0.01, dur_s)
                scale = 0.985 + 0.030 * (0.5 - 0.5 * math.cos(math.pi * p_drift))

                # Clean fade-in (0.00..0.42s) and smooth fade-out (last 0.42s)
                fade_out = 1.0 if t < dur_s - 0.42 else max(0.0, (dur_s - t) / 0.42)
                fade_out_e = fade_out * fade_out * (3.0 - 2.0 * fade_out)

                b_p = _ease_out_cubic(t / 0.38)
                h_p = _ease_out_cubic((t - 0.08) / 0.42)
                s_p = _ease_out_cubic((t - 0.16) / 0.42)
                c_p = _ease_out_cubic((t - 0.22) / 0.42)

                # Subtle CTA breath pulse at t=1.15..1.95s (GPU sub-pixel, quiet luxury)
                cta_pulse = 1.0
                if 1.15 <= t <= 1.95:
                    cta_pulse = 1.0 + 0.026 * math.sin(math.pi * (t - 1.15) / 0.80)

                page.evaluate(
                    """([scale, fadeOut, bp, hp, sp, cp, ctaPulse]) => {
                      const inner = document.getElementById('inner');
                      inner.style.transform = `translate3d(0,0,0) scale(${scale.toFixed(6)})`;
                      inner.style.opacity = fadeOut.toFixed(4);
                      const setEl = (id, p, dy, extraScale = 1.0) => {
                        const el = document.getElementById(id);
                        if (!el) return;
                        el.style.opacity = p.toFixed(4);
                        el.style.transform = `translate3d(0, ${(dy * (1 - p)).toFixed(3)}px, 0) scale(${extraScale.toFixed(5)})`;
                      };
                      setEl('el-brand', bp, 14);
                      setEl('el-head', hp, 20);
                      setEl('el-sub', sp, 16);
                      setEl('el-cta', cp, 16, ctaPulse);
                    }""",
                    [scale, fade_out_e, b_p, h_p, s_p, c_p, cta_pulse],
                )
                page.screenshot(path=str(tmp_dir / f"f_{i:04d}.png"), type="png")
            browser.close()

        subprocess.run(
            [
                "ffmpeg", "-y", "-v", "error",
                "-framerate", str(fps),
                "-i", str(tmp_dir / "f_%04d.png"),
                "-c:v", "libx264", "-crf", "15", "-preset", "medium", "-pix_fmt", "yuv420p",
                "-an", str(out_mp4),
            ],
            check=True,
        )
    return out_mp4


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser(description="Render silky sub-pixel TubeAPI.io end card MP4")
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--headline", required=True)
    ap.add_argument("--subline", default="")
    ap.add_argument("--width", type=int, default=1920)
    ap.add_argument("--height", type=int, default=1080)
    ap.add_argument("--dur", type=float, default=3.0)
    ap.add_argument("--fps", type=int, default=24)
    args = ap.parse_args()
    render_endcard_mp4(args.out, args.headline, args.subline, width=args.width, height=args.height, dur_s=args.dur, fps=args.fps)
    print(f"Rendered silky sub-pixel endcard -> {args.out}")
