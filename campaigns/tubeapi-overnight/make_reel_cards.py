#!/usr/bin/env python3
"""Render 1080x1920 (9:16) vertical TubeAPI.io Slate Blue (#7A94B0) end cards
for the Big-Head Billy and Muppet Max Character Journey Reels.
Laser-focused on ONE simple message: Save 10x money. Make 10x more videos.
"""
from __future__ import annotations

import base64
import json
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(r"C:\Projekte\marketing-video-forge")
BRAND = json.loads((ROOT / "brands/tubeapi/brand.json").read_text(encoding="utf-8"))
OUT_DIR = Path(__file__).resolve().parent / "cards"
OUT_DIR.mkdir(parents=True, exist_ok=True)

INTER_B64 = base64.b64encode((ROOT / "brands/tubeapi/fonts/Inter.woff2").read_bytes()).decode("ascii")
MONO_B64 = base64.b64encode((ROOT / "brands/tubeapi/fonts/GeistMono.woff2").read_bytes()).decode("ascii")
LOGO_PATHS = "".join(f'<path d="{d}"/>' for d in BRAND["logo"]["paths"])

CARDS_9X16 = [
    {
        "filename": "end_c1_9x16.png",
        "eyebrow": "STOP BURNING CASH ON VIDEO TOOLS",
        "headline": "10x cheaper.<br/>10x more videos.",
        "subline": "Videos, images & voices in one stupidly cheap platform.",
        "cta": "tubeapi.io",
        "tag": "START FOR PENNIES A CLIP",
    },
    {
        "filename": "end_c2_9x16.png",
        "eyebrow": "SAVE 10X · CREATE 10X MORE",
        "headline": "Make 10x the videos.<br/>Pay 1/10th the bill.",
        "subline": "No retainers. No overpriced credits. Just create.",
        "cta": "tubeapi.io",
        "tag": "VIDEO · IMAGES · VOICES",
    },
]


def build_html(c: dict) -> str:
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>
    @font-face {{ font-family:'Inter'; src:url('data:font/woff2;base64,{INTER_B64}') format('woff2'); font-weight:100 900; }}
    @font-face {{ font-family:'GeistMono'; src:url('data:font/woff2;base64,{MONO_B64}') format('woff2'); font-weight:100 900; }}
    * {{ box-sizing:border-box; margin:0; padding:0; }}
    html, body {{
      width:1080px; height:1920px; overflow:hidden; background:#08090A; color:#F7F7F8;
      font-family:'Inter',sans-serif; -webkit-font-smoothing:antialiased;
    }}
    .stage {{
      position:relative; width:1080px; height:1920px; display:flex; flex-direction:column;
      align-items:center; justify-content:center; padding:88px 72px; text-align:center;
      background:
        radial-gradient(820px 640px at 50% 44%, rgba(122,148,176,0.20) 0%, rgba(122,148,176,0.05) 48%, rgba(8,9,10,0) 76%),
        linear-gradient(180deg, #08090A 0%, #0C0E11 52%, #08090A 100%);
    }}
    .frame {{
      position:absolute; inset:44px; border:1px solid rgba(255,255,255,0.08); border-radius:28px; pointer-events:none;
    }}
    .brand {{
      display:inline-flex; align-items:center; gap:20px; padding:18px 34px; border-radius:999px;
      background:rgba(15,16,17,0.92); border:1.5px solid rgba(122,148,176,0.34); margin-bottom:58px;
    }}
    .brand svg {{ width:48px; height:48px; fill:#7A94B0; }}
    .brand span {{ font-size:38px; font-weight:700; letter-spacing:-0.025em; }}
    .eyebrow {{
      font-family:'GeistMono',monospace; font-size:22px; font-weight:600; letter-spacing:0.16em;
      color:#A3B6CB; margin-bottom:28px;
    }}
    .headline {{
      font-size:94px; font-weight:800; letter-spacing:-0.04em; line-height:1.05;
      color:#F7F7F8; margin-bottom:34px;
    }}
    .subline {{
      font-size:34px; font-weight:450; line-height:1.42; color:#A1A1AA;
      max-width:780px; margin-bottom:74px;
    }}
    .cta {{
      display:inline-flex; align-items:center; gap:20px; padding:28px 66px; border-radius:18px;
      background:#7A94B0; color:#08090A; font-family:'GeistMono',monospace; font-size:44px;
      font-weight:700; box-shadow:0 24px 64px rgba(0,0,0,0.65);
    }}
    .tag {{
      position:absolute; bottom:240px; font-family:'GeistMono',monospace; font-size:21px;
      letter-spacing:0.16em; color:#8C8C92; padding:12px 24px; border-radius:10px;
      background:rgba(34,48,63,0.45); border:1px solid rgba(122,148,176,0.24);
    }}
    </style></head><body>
      <div class="stage">
        <div class="frame"></div>
        <div class="brand"><svg viewBox="0 0 512 512">{LOGO_PATHS}</svg><span>TubeAPI<span style="color:#A3B6CB">.io</span></span></div>
        <div class="eyebrow">{c['eyebrow']}</div>
        <div class="headline">{c['headline']}</div>
        <div class="subline">{c['subline']}</div>
        <div class="cta"><span>{c['cta']}</span><span>&rarr;</span></div>
        <div class="tag">{c['tag']}</div>
      </div>
    </body></html>"""


def main() -> None:
    with sync_playwright() as p:
        b = p.chromium.launch(channel="msedge", headless=True)
        pg = b.new_page(viewport={"width": 1080, "height": 1920}, device_scale_factor=1)
        for c in CARDS_9X16:
            pg.set_content(build_html(c), wait_until="load")
            pg.evaluate("document.fonts.ready")
            out = OUT_DIR / c["filename"]
            pg.screenshot(path=str(out))
            print(f"Rendered {out}")
        b.close()


if __name__ == "__main__":
    main()
