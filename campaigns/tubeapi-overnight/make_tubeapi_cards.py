#!/usr/bin/env python3
"""Render cinema-grade TubeAPI.io Slate Blue (#7A94B0) end cards and title overlays
at 1920x1080 via Playwright (msedge) using real Inter + GeistMono fonts and the
official 4-quadrant interlocking Star Crest SVG.
"""
from __future__ import annotations

import base64
import json
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(r"C:\Projekte\marketing-video-forge")
BRAND = json.loads((ROOT / "brands" / "tubeapi" / "brand.json").read_text(encoding="utf-8"))
OUT_DIR = Path(__file__).resolve().parent / "cards"
OUT_DIR.mkdir(parents=True, exist_ok=True)

INTER_B64 = base64.b64encode((ROOT / "brands" / "tubeapi" / "fonts" / "Inter.woff2").read_bytes()).decode("ascii")
MONO_B64 = base64.b64encode((ROOT / "brands" / "tubeapi" / "fonts" / "GeistMono.woff2").read_bytes()).decode("ascii")

LOGO_PATHS = "\n".join(f'<path d="{d}" />' for d in BRAND["logo"]["paths"])

ENDCARDS = [
    {
        "filename": "end_t1.png",
        "eyebrow": "THE FAMILY BUSINESS  ·  EPISODE I",
        "headline": "Skip the $40,000 agency.",
        "subline": "Every frontier video model behind one endpoint. Pennies a clip.",
        "cta": "tubeapi.io",
        "specs": ["OMNI 1.2 FLASH", "VEO 3.1", "AVATARS", "ONE API KEY"],
    },
    {
        "filename": "end_t2.png",
        "eyebrow": "THE FAMILY BUSINESS  ·  EPISODE II",
        "headline": "100 channels. Zero retainers.",
        "subline": "10x more video at 1/10th the cost. Generate cinema video, voices & avatars at scale.",
        "cta": "tubeapi.io",
        "specs": ["10X LOWER COST", "12+ LANGUAGES", "ZERO RETAINERS", "ONE ENDPOINT"],
    },
    {
        "filename": "end_t3.png",
        "eyebrow": "THE FAMILY BUSINESS  ·  EPISODE III",
        "headline": "No crew. 10x cheaper.",
        "subline": "Production-grade AI video, voices & studio workflows at 1/10th the cost.",
        "cta": "tubeapi.io",
        "specs": ["10X LOWER COST", "POST /V1/VIDEO", "OMNI 1.2 FLASH", "VEO 3.1"],
    },
    {
        "filename": "end_t4.png",
        "eyebrow": "THE FAMILY BUSINESS  ·  EPISODE IV",
        "headline": "200 ads overnight.<br/>Total bill: $56.",
        "subline": "Every frontier video, image & voice model behind one endpoint. Pennies a clip.",
        "cta": "tubeapi.io",
        "specs": ["OMNI 1.2 FLASH", "VEO 3.1", "AVATARS", "PENNIES A CLIP"],
    },
    {
        "filename": "end_viral.png",
        "eyebrow": "TUBEAPI.IO  ·  FRONTIER VIDEO INFRASTRUCTURE",
        "headline": "One endpoint. Every video model.",
        "subline": "Veo 3.1, Omni 1.2, Seedance & Avatars at wholesale API rates.",
        "cta": "tubeapi.io",
        "specs": ["NO CONTRACTS", "WHOLESALE PRICING", "REST API + STUDIO"],
    },
]


def build_endcard_html(card: dict) -> str:
    chips = "".join(f'<span class="spec-chip">{s}</span>' for s in card["specs"])
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8" />
<style>
@font-face {{
  font-family: 'Inter';
  src: url('data:font/woff2;base64,{INTER_B64}') format('woff2');
  font-weight: 100 900;
  font-style: normal;
}}
@font-face {{
  font-family: 'GeistMono';
  src: url('data:font/woff2;base64,{MONO_B64}') format('woff2');
  font-weight: 100 900;
  font-style: normal;
}}
* {{ box-sizing: border-box; margin: 0; padding: 0; }}
html, body {{
  width: 1920px;
  height: 1080px;
  overflow: hidden;
  background: #08090A;
  color: #F7F7F8;
  font-family: 'Inter', sans-serif;
  -webkit-font-smoothing: antialiased;
}}
.stage {{
  position: relative;
  width: 1920px;
  height: 1080px;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  background:
    radial-gradient(960px 560px at 50% 42%, rgba(122, 148, 176, 0.16) 0%, rgba(122, 148, 176, 0.04) 48%, rgba(8, 9, 10, 0) 76%),
    linear-gradient(180deg, #08090A 0%, #0B0C0E 55%, #08090A 100%);
}}
/* Subtle precision architectural frame */
.frame {{
  position: absolute;
  inset: 44px;
  border: 1px solid rgba(255, 255, 255, 0.07);
  border-radius: 18px;
  pointer-events: none;
}}
.frame::before, .frame::after {{
  content: '';
  position: absolute;
  left: 50%;
  transform: translateX(-50%);
  width: 240px;
  height: 1px;
  background: linear-gradient(90deg, transparent, #7A94B0, transparent);
}}
.frame::before {{ top: -1px; }}
.frame::after {{ bottom: -1px; }}

.top-bar {{
  position: absolute;
  top: 78px;
  left: 96px;
  right: 96px;
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-family: 'GeistMono', monospace;
  font-size: 16px;
  letter-spacing: 0.16em;
  color: #8C8C92;
  text-transform: uppercase;
}}
.status-dot {{
  display: inline-flex;
  align-items: center;
  gap: 10px;
  color: #A3B6CB;
}}
.status-dot i {{
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background: #6FBF8E;
  display: inline-block;
}}

.center {{
  display: flex;
  flex-direction: column;
  align-items: center;
  text-align: center;
  max-width: 1380px;
  padding: 0 60px;
}}

.brand-lockup {{
  display: inline-flex;
  align-items: center;
  gap: 20px;
  margin-bottom: 42px;
  padding: 14px 28px;
  border-radius: 999px;
  background: rgba(15, 16, 17, 0.9);
  border: 1px solid rgba(122, 148, 176, 0.28);
}}
.brand-lockup svg {{
  width: 44px;
  height: 44px;
  fill: #7A94B0;
}}
.brand-name {{
  font-size: 32px;
  font-weight: 600;
  letter-spacing: -0.025em;
  color: #F7F7F8;
}}
.brand-tld {{
  color: #A3B6CB;
  font-weight: 500;
}}

.headline {{
  font-size: 92px;
  font-weight: 700;
  letter-spacing: -0.04em;
  line-height: 1.04;
  color: #F7F7F8;
  margin-bottom: 26px;
}}

.subline {{
  font-size: 30px;
  font-weight: 400;
  letter-spacing: -0.012em;
  line-height: 1.45;
  color: #A1A1AA;
  max-width: 920px;
  margin-bottom: 52px;
}}

.cta-pill {{
  display: inline-flex;
  align-items: center;
  gap: 20px;
  padding: 26px 64px;
  border-radius: 16px;
  background: #7A94B0;
  color: #08090A;
  font-family: 'GeistMono', monospace;
  font-size: 42px;
  font-weight: 700;
  letter-spacing: 0.01em;
  box-shadow: 0 20px 60px rgba(0, 0, 0, 0.55);
}}
.cta-arrow {{
  font-family: 'Inter', sans-serif;
  font-weight: 700;
  font-size: 38px;
}}

.bottom-specs {{
  position: absolute;
  bottom: 78px;
  display: flex;
  align-items: center;
  gap: 16px;
}}
.spec-chip {{
  font-family: 'GeistMono', monospace;
  font-size: 15px;
  font-weight: 500;
  letter-spacing: 0.12em;
  color: #A3B6CB;
  background: rgba(34, 48, 63, 0.45);
  border: 1px solid rgba(122, 148, 176, 0.22);
  padding: 9px 18px;
  border-radius: 8px;
}}
</style>
</head>
<body>
  <div class="stage">
    <div class="frame"></div>
    <div class="top-bar">
      <span>{card['eyebrow']}</span>
      <span class="status-dot"><i></i>API LIVE</span>
    </div>
    <div class="center">
      <div class="brand-lockup">
        <svg viewBox="0 0 512 512">{LOGO_PATHS}</svg>
        <span class="brand-name">TubeAPI<span class="brand-tld">.io</span></span>
      </div>
      <h1 class="headline">{card['headline']}</h1>
      <p class="subline">{card['subline']}</p>
      <div class="cta-pill">
        <span>{card['cta']}</span>
        <span class="cta-arrow">&rarr;</span>
      </div>
    </div>
    <div class="bottom-specs">
      {chips}
    </div>
  </div>
</body>
</html>"""


def main() -> None:
    with sync_playwright() as p:
        browser = p.chromium.launch(channel="msedge", headless=True)
        page = browser.new_page(viewport={"width": 1920, "height": 1080}, device_scale_factor=2)
        for card in ENDCARDS:
            html = build_endcard_html(card)
            page.set_content(html, wait_until="load")
            page.evaluate("document.fonts.ready")
            out_path = OUT_DIR / card["filename"]
            page.screenshot(path=str(out_path))
            print(f"Rendered {out_path}")
        browser.close()


if __name__ == "__main__":
    main()
