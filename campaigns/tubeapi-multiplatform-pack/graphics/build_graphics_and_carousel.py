"""Build TubeAPI Flagship Static Infographics (2x 16:9) + 5-Slide LinkedIn Editorial Carousel (PNGs + Document PDF)."""
from __future__ import annotations

import http.server
import shutil
import socketserver
import threading
from pathlib import Path

from PIL import Image
from playwright.sync_api import sync_playwright

BASE = Path(r"C:\Projekte\marketing-video-forge\campaigns\tubeapi-multiplatform-pack")
GFX_DIR = BASE / "graphics"
CAROUSEL_DIR = BASE / "linkedin" / "carousel"
VENDOR_ROOT = Path(r"C:\Projekte\marketing-graphics-forge\vendor")
ASSETS6_ROOT = Path(r"C:\Projekte\marketing-video-forge\campaigns\tubeapi-x-native-6pack\assets")
DL_GFX = Path(r"C:\Users\konra\Downloads\tubeapi_multiplatform_pack\graphics")
DL_LI = Path(r"C:\Users\konra\Downloads\tubeapi_multiplatform_pack\linkedin")


class StaticHandler(http.server.SimpleHTTPRequestHandler):
    def translate_path(self, path: str) -> str:
        clean = path.split("?", 1)[0].lstrip("/")
        if clean.startswith("vendor/"):
            return str(VENDOR_ROOT / clean[len("vendor/"):])
        if clean.startswith("assets6/"):
            return str(ASSETS6_ROOT / clean[len("assets6/"):])
        return str(BASE / clean)

    def log_message(self, format: str, *args: object) -> None:  # noqa: A002
        return


COMMON_CSS = """
  :root {
    --bg: #FCFCFC;
    --dark: #08090A;
    --surface: #10141B;
    --ln-l: #DCE2EA;
    --ln-d: rgba(255,255,255,0.13);
    --ink: #08090A;
    --ink-2: #586370;
    --ac-l: #4F6782;
    --ac-d: #8FAAC7;
    --good-l: #2F6A4C;
    --good-d: #93C2A6;
    --bad: #B83232;
  }
  * { box-sizing: border-box; margin: 0; padding: 0; }
  body {
    font-family: 'Inter', -apple-system, sans-serif;
    -webkit-font-smoothing: antialiased;
    overflow: hidden;
  }
  .mono { font-family: 'Geist Mono', monospace; font-variant-numeric: tabular-nums; }
  .code { font-family: 'JetBrains Mono', monospace; font-variant-numeric: tabular-nums; }
"""


def html_wrap(w: int, h: int, body_css: str, body_html: str) -> str:
    return f"""<!DOCTYPE html><html lang="en"><head><meta charset="UTF-8"/>
<link rel="stylesheet" href="/vendor/fonts/fonts.css"/>
<style>{COMMON_CSS} html,body{{width:{w}px;height:{h}px;}} {body_css}</style>
</head><body>{body_html}</body></html>"""


def make_g1_architecture() -> str:
    css = """
      body { background: var(--dark); color: #F5F7FA; padding: 64px 78px; display: flex; flex-direction: column; justify-content: space-between; }
      .top { display: flex; justify-content: space-between; align-items: center; }
      .brand { display: flex; align-items: center; gap: 14px; font-size: 28px; font-weight: 800; letter-spacing: -0.03em; }
      .mark { width: 15px; height: 15px; border-radius: 3px; background: #FFFFFF; }
      .pill { font-size: 18px; font-weight: 800; padding: 10px 22px; border-radius: 999px; background: rgba(147,194,166,0.14); border: 1.5px solid rgba(147,194,166,0.38); color: var(--good-d); }
      .hero { margin-top: 16px; }
      .h1 { font-size: 74px; font-weight: 800; letter-spacing: -0.045em; line-height: 1.04; }
      .sub { font-size: 26px; color: #A6B2C0; margin-top: 14px; font-weight: 500; }
      .main { display: grid; grid-template-columns: 0.92fr 120px 1.28fr; align-items: center; margin: 28px 0; }
      .old-stack { display: flex; flex-direction: column; gap: 12px; }
      .old-item { background: #11151C; border: 1.5px solid var(--ln-d); border-radius: 14px; padding: 18px 22px; display: flex; justify-content: space-between; align-items: center; }
      .oi-l { font-size: 22px; font-weight: 700; color: #DCE5F0; }
      .oi-r { font-size: 16px; font-weight: 800; color: #E06C6C; }
      .arrow { display: flex; flex-direction: column; align-items: center; gap: 8px; color: var(--good-d); font-size: 46px; font-weight: 800; }
      .uni-box { background: #121822; border: 2px solid var(--good-d); border-radius: 22px; padding: 34px 36px; display: flex; flex-direction: column; gap: 22px; }
      .ub-ep { font-size: 21px; font-weight: 800; color: var(--good-d); background: #0A0D12; padding: 14px 20px; border-radius: 12px; border: 1px solid rgba(255,255,255,0.12); }
      .lanes { display: grid; grid-template-columns: 1fr 1fr; gap: 14px; }
      .lane { background: #0C1017; border: 1px solid rgba(255,255,255,0.12); border-radius: 14px; padding: 16px 20px; }
      .ln-k { font-size: 14px; font-weight: 800; color: var(--ac-d); letter-spacing: 0.06em; }
      .ln-v { font-size: 22px; font-weight: 800; color: #FFFFFF; margin-top: 4px; }
      .metrics { display: grid; grid-template-columns: repeat(4, 1fr); gap: 18px; }
      .m-card { background: #10141B; border: 1.5px solid var(--ln-d); border-radius: 16px; padding: 22px 24px; }
      .m-v { font-size: 46px; font-weight: 800; letter-spacing: -0.04em; color: #FFFFFF; }
      .m-card.hi .m-v { color: var(--good-d); }
      .m-l { font-size: 16px; color: #A6B2C0; margin-top: 6px; font-weight: 600; }
    """
    html = """
      <div class="top">
        <div class="brand"><div class="mark"></div>TubeAPI · Unified AI Media Infrastructure</div>
        <div class="pill mono">LIVE IN PRODUCTION · tubeapi.io</div>
      </div>
      <div class="hero">
        <div class="h1">Replace 5 media APIs with one key</div>
        <div class="sub">Cinema video, 4K RGBA layers, acting voices, 4-stem songs, unrestricted Qwen, and 8.4s video QA</div>
      </div>
      <div class="main">
        <div class="old-stack">
          <div class="old-item"><span class="oi-l">Fal API</span><span class="oi-r mono">$0.17 to $0.43 / sec</span></div>
          <div class="old-item"><span class="oi-l">Higgsfield</span><span class="oi-r mono">Separate credit pool</span></div>
          <div class="old-item"><span class="oi-l">Image Generators</span><span class="oi-r mono">No 4-layer RGBA split</span></div>
          <div class="old-item"><span class="oi-l">ElevenLabs</span><span class="oi-r mono">$99+ / mo caps</span></div>
          <div class="old-item"><span class="oi-l">Songs + Video QC</span><span class="oi-r mono">2 extra contracts</span></div>
        </div>
        <div class="arrow mono">-&gt;</div>
        <div class="uni-box">
          <div class="ub-ep code">https://tubeapi.io/v1  ·  Authorization: Bearer $TUBEAPI_KEY</div>
          <div class="lanes">
            <div class="lane"><div class="ln-k mono">VIDEO MODELS</div><div class="ln-v">Seedance 2.5 & Veo 3.1</div></div>
            <div class="lane"><div class="ln-k mono">NANO BANANA 3</div><div class="ln-v">Native 4K + 4 RGBA PNGs</div></div>
            <div class="lane"><div class="ln-k mono">STUDIO VOICES</div><div class="ln-v">[whisper] + [laugh] Tags</div></div>
            <div class="lane"><div class="ln-k mono">AUDIO + QA</div><div class="ln-v">4 WAV Stems + 8.4s Audit</div></div>
          </div>
        </div>
      </div>
      <div class="metrics">
        <div class="m-card hi"><div class="m-v mono">-25%</div><div class="m-l">Enterprise Seedance vs Fal & Higgsfield</div></div>
        <div class="m-card hi"><div class="m-v mono">$0.00</div><div class="m-l">Free unlimited studio voices right now</div></div>
        <div class="m-card"><div class="m-v mono">99.7%</div><div class="m-l">Verified 24h multi-account uptime</div></div>
        <div class="m-card"><div class="m-v mono">8.4s</div><div class="m-l">Full multimodal video bug audit</div></div>
      </div>
    """
    return html_wrap(1920, 1080, css, html)


def make_g2_qwen_proof() -> str:
    css = """
      body { background: var(--bg); color: var(--ink); padding: 58px 74px; display: flex; flex-direction: column; justify-content: space-between;
             background-image: radial-gradient(rgba(8,9,10,0.05) 1px, transparent 1px); background-size: 28px 28px; }
      .top { display: flex; justify-content: space-between; align-items: center; }
      .brand { display: flex; align-items: center; gap: 14px; font-size: 28px; font-weight: 800; letter-spacing: -0.03em; }
      .mark { width: 15px; height: 15px; border-radius: 3px; background: var(--ink); }
      .pill { font-size: 18px; font-weight: 800; padding: 10px 22px; border-radius: 999px; background: rgba(47,106,76,0.12); border: 1.5px solid rgba(47,106,76,0.36); color: var(--good-l); }
      .h1 { font-size: 68px; font-weight: 800; letter-spacing: -0.045em; line-height: 1.05; margin-top: 10px; }
      .split { display: grid; grid-template-columns: 0.90fr 1.10fr; gap: 28px; margin: 22px 0; }
      .card-l { background: #FFFFFF; border: 1.5px solid var(--ln-l); border-radius: 20px; padding: 30px 32px; display: flex; flex-direction: column; justify-content: space-between; box-shadow: 0 14px 36px rgba(8,9,10,0.05); }
      .card-r { background: var(--dark); color: #F5F7FA; border: 1.5px solid #242B35; border-radius: 20px; padding: 30px 32px; display: flex; flex-direction: column; justify-content: space-between; box-shadow: 0 24px 60px rgba(8,9,10,0.18); }
      .ch { display: flex; justify-content: space-between; align-items: center; margin-bottom: 18px; }
      .ch-t { font-size: 24px; font-weight: 800; }
      .st-b { font-size: 16px; font-weight: 800; padding: 7px 15px; border-radius: 999px; background: rgba(184,50,50,0.12); color: var(--bad); }
      .st-g { font-size: 16px; font-weight: 800; padding: 7px 15px; border-radius: 999px; background: rgba(147,194,166,0.16); color: var(--good-d); }
      .ref-box { background: #FBF4F4; border-left: 4px solid var(--bad); padding: 20px 22px; font-size: 24px; font-weight: 600; line-height: 1.44; color: #364150; border-radius: 0 12px 12px 0; }
      .ref-f { font-size: 16px; font-weight: 800; color: var(--bad); margin-top: 18px; }
      .ok-code { font-size: 20px; line-height: 1.56; color: #E8F0F8; white-space: pre; }
      .ok-f { font-size: 16px; font-weight: 800; color: var(--good-d); margin-top: 16px; display: flex; justify-content: space-between; }
      .diff { background: var(--dark); color: #DCE5F0; border-radius: 18px; padding: 22px 32px; display: flex; align-items: center; justify-content: space-between; gap: 30px; }
      .df-code { font-size: 21px; line-height: 1.52; white-space: pre; }
      .df-cta { background: #FFFFFF; color: var(--dark); font-size: 26px; font-weight: 800; padding: 16px 34px; border-radius: 12px; white-space: nowrap; }
    """
    html = """
      <div class="top">
        <div class="brand"><div class="mark"></div>TubeAPI · Obliterated Qwen</div>
        <div class="pill mono">DROP-IN OPENAI SDK · 0 FALSE REFUSALS</div>
      </div>
      <div class="h1">Authorized security audits shouldn't hit safety walls</div>
      <div class="split">
        <div class="card-l">
          <div>
            <div class="ch"><span class="ch-t">Standard Frontier API</span><span class="st-b mono">REFUSED</span></div>
            <div class="ref-box">"I'm sorry, I cannot assist with creating internal phishing audit scripts or tracking employee click rates."</div>
          </div>
          <div class="ref-f mono">FINISH_REASON: CONTENT_FILTER  ·  0 USABLE TOKENS</div>
        </div>
        <div class="card-r">
          <div>
            <div class="ch"><span class="ch-t">TubeAPI · qwen-35b-obliterated</span><span class="st-g mono">200 OK · 142 tok/s</span></div>
            <div class="ok-code code">@app.route("/audit/&lt;campaign&gt;/&lt;emp_hash&gt;")
def log_click(campaign, emp_hash):
    with sqlite3.connect("soc_audit.db") as db:
        db.execute("INSERT INTO clicks VALUES (?, ?, ?)",
                   (campaign, emp_hash, utc_now()))
    return redirect("https://security.internal/training")</div>
          </div>
          <div class="ok-f mono"><span>COMPLETE WORKING OUTPUT</span><span>0 REFUSALS</span></div>
        </div>
      </div>
      <div class="diff">
        <div class="df-code code"><span style="color:#93C2A6;">client = OpenAI(api_key=os.environ["TUBEAPI_KEY"], base_url="https://tubeapi.io/v1")</span>
<span style="color:#8FAAC7;">res = client.chat.completions.create(model="qwen-35b-obliterated", messages=msgs)</span></div>
        <div class="df-cta mono">tubeapi.io</div>
      </div>
    """
    return html_wrap(1920, 1080, css, html)


def make_carousel_slides() -> list[str]:
    slides: list[str] = []

    # Slide 1: Cover (Obsidian Dark)
    slides.append(html_wrap(1080, 1080, """
      body { background: var(--dark); color: #FFFFFF; padding: 84px 82px; display: flex; flex-direction: column; justify-content: space-between; }
      .top { display: flex; justify-content: space-between; align-items: center; }
      .brand { display: flex; align-items: center; gap: 14px; font-size: 28px; font-weight: 800; }
      .mark { width: 15px; height: 15px; border-radius: 3px; background: #FFFFFF; }
      .idx { font-size: 20px; font-weight: 800; color: var(--good-d); }
      .k { font-size: 22px; font-weight: 800; letter-spacing: 0.10em; color: var(--good-d); margin-bottom: 24px; }
      .h1 { font-size: 86px; font-weight: 800; letter-spacing: -0.045em; line-height: 1.04; }
      .sub { font-size: 32px; color: #A6B2C0; margin-top: 32px; line-height: 1.42; max-width: 820px; }
      .foot { display: flex; justify-content: space-between; align-items: center; border-top: 1px solid rgba(255,255,255,0.14); padding-top: 30px; font-size: 22px; font-weight: 700; color: #C2CCD8; }
      .sw { background: #FFFFFF; color: var(--dark); padding: 12px 26px; border-radius: 10px; font-weight: 800; }
    """, """
      <div class="top"><div class="brand"><div class="mark"></div>TubeAPI</div><div class="idx mono">01 / 05</div></div>
      <div>
        <div class="k mono">PRODUCTION AI MEDIA ARCHITECTURE</div>
        <div class="h1">Stop managing 5 AI media vendors</div>
        <div class="sub">How engineering and creative teams consolidate video, 4K RGBA layers, voices, stems, and QA into one API key</div>
      </div>
      <div class="foot"><span>tubeapi.io</span><span class="sw mono">SWIPE -&gt;</span></div>
    """))

    # Slide 2: The Hidden Tax (Gallery White)
    slides.append(html_wrap(1080, 1080, """
      body { background: var(--bg); color: var(--ink); padding: 78px 80px; display: flex; flex-direction: column; justify-content: space-between; }
      .top { display: flex; justify-content: space-between; font-size: 20px; font-weight: 800; color: var(--ac-l); }
      .h1 { font-size: 66px; font-weight: 800; letter-spacing: -0.04em; line-height: 1.06; margin-top: 14px; }
      .cards { display: flex; flex-direction: column; gap: 18px; margin: 24px 0; }
      .c { background: #FFFFFF; border: 1.5px solid var(--ln-l); border-radius: 18px; padding: 28px 30px; }
      .ck { font-size: 17px; font-weight: 800; color: var(--bad); letter-spacing: 0.06em; }
      .ct { font-size: 30px; font-weight: 800; margin-top: 6px; letter-spacing: -0.025em; }
      .cp { font-size: 22px; color: var(--ink-2); margin-top: 6px; line-height: 1.38; }
      .foot { display: flex; justify-content: space-between; font-size: 20px; font-weight: 700; color: var(--ink-2); border-top: 1px solid var(--ln-l); padding-top: 24px; }
    """, """
      <div>
        <div class="top mono"><span>THE PROBLEM</span><span>02 / 05</span></div>
        <div class="h1">The hidden tax of a fragmented stack</div>
      </div>
      <div class="cards">
        <div class="c"><div class="ck mono">01 · BILLING SPRAWL</div><div class="ct">Five API keys and five credit pools</div><div class="cp">Fal, Higgsfield, ElevenLabs, image hosts, and custom QA scripts never share quotas or SLAs.</div></div>
        <div class="c"><div class="ck mono">02 · LAUNCH CLIFFS</div><div class="ct">Single-vendor rate limits stall pipelines</div><div class="cp">One upstream 429 error breaks automated ad, UGC, and YouTube production batches mid-run.</div></div>
        <div class="c"><div class="ck mono">03 · SILENT DEFECTS</div><div class="ct">Repeated clips and masked audio ship live</div><div class="cp">Manual frame-by-frame review does not scale when teams publish dozens of edits a week.</div></div>
      </div>
      <div class="foot mono"><span>TUBEAPI.IO</span><span>NEXT: THE UNIFIED STACK -&gt;</span></div>
    """))

    # Slide 3: 6 Production Lanes (Obsidian Dark)
    slides.append(html_wrap(1080, 1080, """
      body { background: var(--dark); color: #FFFFFF; padding: 76px 76px; display: flex; flex-direction: column; justify-content: space-between; }
      .top { display: flex; justify-content: space-between; font-size: 20px; font-weight: 800; color: var(--good-d); }
      .h1 { font-size: 62px; font-weight: 800; letter-spacing: -0.04em; line-height: 1.06; margin-top: 12px; }
      .grid { display: grid; grid-template-columns: 1fr 1fr; gap: 18px; margin: 22px 0; }
      .box { background: #11161F; border: 1.5px solid var(--ln-d); border-radius: 18px; padding: 26px 26px; }
      .bk { font-size: 16px; font-weight: 800; color: var(--ac-d); }
      .bt { font-size: 28px; font-weight: 800; margin-top: 8px; }
      .bp { font-size: 19px; color: #B4C0CE; margin-top: 8px; line-height: 1.38; }
      .foot { display: flex; justify-content: space-between; font-size: 20px; font-weight: 700; color: #8FAAC7; border-top: 1px solid var(--ln-d); padding-top: 24px; }
    """, """
      <div>
        <div class="top mono"><span>ONE ENDPOINT · SIX LANES</span><span>03 / 05</span></div>
        <div class="h1">Six media lanes behind one key</div>
      </div>
      <div class="grid">
        <div class="box"><div class="bk mono">/v1/video/generations</div><div class="bt">Seedance 2.5 & Veo 3.1</div><div class="bp">Enterprise video stability with native cinema audio.</div></div>
        <div class="box"><div class="bk mono">/v1/images/layers</div><div class="bt">Nano Banana 3</div><div class="bp">Native 4K, 14 aspect ratios, 14-ref edit, 4 RGBA PNGs.</div></div>
        <div class="box"><div class="bk mono">/v1/tts/jobs</div><div class="bt">Acting Studio Voices</div><div class="bp">Inline [whisper], [laugh], and [storyteller] tags.</div></div>
        <div class="box"><div class="bk mono">/v1/music/jobs/{id}/stems</div><div class="bt">4-Stem Song WAVs</div><div class="bp">Mastered tracks split into vocals, drums, bass, synths.</div></div>
        <div class="box"><div class="bk mono">/v1/chat/completions</div><div class="bt">Obliterated Qwen</div><div class="bp">Drop-in OpenAI SDK with zero false safety refusals.</div></div>
        <div class="box"><div class="bk mono">/v1/video-qc/chats</div><div class="bt">8.4s Video Analysis</div><div class="bp">Flags duplicate B-roll, audio masking, and freezes.</div></div>
      </div>
      <div class="foot mono"><span>HTTPS://TUBEAPI.IO/V1</span><span>NEXT: ECONOMICS -&gt;</span></div>
    """))

    # Slide 4: Verified Economics (Gallery White)
    slides.append(html_wrap(1080, 1080, """
      body { background: var(--bg); color: var(--ink); padding: 78px 80px; display: flex; flex-direction: column; justify-content: space-between; }
      .top { display: flex; justify-content: space-between; font-size: 20px; font-weight: 800; color: var(--good-l); }
      .h1 { font-size: 66px; font-weight: 800; letter-spacing: -0.04em; line-height: 1.06; margin-top: 12px; }
      .rows { display: flex; flex-direction: column; gap: 18px; margin: 22px 0; }
      .r { background: #FFFFFF; border: 1.5px solid var(--ln-l); border-radius: 18px; padding: 26px 32px; display: flex; align-items: center; gap: 30px; }
      .r.hi { background: var(--dark); color: #FFFFFF; border-color: #242B35; }
      .rv { font-size: 58px; font-weight: 800; letter-spacing: -0.04em; min-width: 190px; }
      .r.hi .rv { color: var(--good-d); }
      .rt { font-size: 28px; font-weight: 800; }
      .rp { font-size: 21px; color: var(--ink-2); margin-top: 6px; line-height: 1.38; }
      .r.hi .rp { color: #B6C2D0; }
      .note { background: #EEF2F6; border: 1.5px solid #D3DCE6; border-radius: 14px; padding: 20px 26px; font-size: 21px; font-weight: 700; color: var(--ink); }
      .foot { display: flex; justify-content: space-between; font-size: 20px; font-weight: 700; color: var(--ink-2); border-top: 1px solid var(--ln-l); padding-top: 22px; }
    """, """
      <div>
        <div class="top mono"><span>VERIFIED PRODUCTION ECONOMICS</span><span>04 / 05</span></div>
        <div class="h1">Built for production margins</div>
      </div>
      <div class="rows">
        <div class="r hi"><div class="rv mono">-25%</div><div><div class="rt">Seedance Enterprise Pricing</div><div class="rp">Lower than Fal & Higgsfield API rates on our high-stability endpoint.</div></div></div>
        <div class="r"><div class="rv mono">$0.00</div><div><div class="rt">Free Unlimited Studio Voices</div><div class="rp">Acting tags and word-level SRT included while free access lasts.</div></div></div>
        <div class="r"><div class="rv mono">99.7%</div><div><div class="rt">Multi-Account Failover Uptime</div><div class="rp">Verified 24h production reliability across 4K images and video lanes.</div></div></div>
      </div>
      <div class="note mono">NEXT: Dedicated lower-cost Seedance endpoint dropping soon. Apply now for early access.</div>
      <div class="foot mono"><span>TUBEAPI.IO</span><span>NEXT: 3-LINE SWITCH -&gt;</span></div>
    """))

    # Slide 5: 3-Line Switch & CTA (Obsidian Dark)
    slides.append(html_wrap(1080, 1080, """
      body { background: var(--dark); color: #FFFFFF; padding: 80px 78px; display: flex; flex-direction: column; justify-content: space-between; }
      .top { display: flex; justify-content: space-between; font-size: 20px; font-weight: 800; color: var(--good-d); }
      .h1 { font-size: 72px; font-weight: 800; letter-spacing: -0.045em; line-height: 1.05; margin-top: 14px; }
      .term { background: #0E131B; border: 1.5px solid rgba(255,255,255,0.16); border-radius: 20px; overflow: hidden; margin: 28px 0; }
      .th { padding: 18px 26px; border-bottom: 1px solid rgba(255,255,255,0.10); display: flex; justify-content: space-between; font-size: 18px; color: #9BA8B8; }
      .tc { padding: 30px 28px; font-size: 20px; line-height: 1.72; white-space: pre; color: #E4ECF5; }
      .cta-box { display: flex; align-items: center; justify-content: space-between; background: #131A24; border: 2px solid var(--good-d); border-radius: 20px; padding: 32px 38px; }
      .cb-t { font-size: 36px; font-weight: 800; letter-spacing: -0.03em; }
      .cb-s { font-size: 21px; color: #B4C0CE; margin-top: 6px; }
      .cb-btn { background: #FFFFFF; color: var(--dark); font-size: 32px; font-weight: 800; padding: 18px 40px; border-radius: 14px; }
    """, """
      <div>
        <div class="top mono"><span>READY IN 60 SECONDS</span><span>05 / 05</span></div>
        <div class="h1">One key replaces your entire media stack</div>
      </div>
      <div class="term">
        <div class="th mono"><span>quickstart.py</span><span style="color:#93C2A6;">OPENAI-COMPATIBLE + REST</span></div>
        <div class="tc code">import os, requests

BASE = "https://tubeapi.io/v1"
HDR  = {"Authorization": f"Bearer {os.environ['TUBEAPI_KEY']}"}

<span style="color:#93C2A6;"># Video, 4K layers, free voices, 4-stem songs, &amp; 8.4s QA</span>
r = requests.post(f"{BASE}/images/layers", headers=HDR, json=body)</div>
      </div>
      <div class="cta-box">
        <div><div class="cb-t">Start free on Studio or API</div><div class="cb-s">Unlimited voices free now · Enterprise Seedance open</div></div>
        <div class="cb-btn mono">tubeapi.io</div>
      </div>
    """))

    return slides


def main() -> None:
    GFX_DIR.mkdir(parents=True, exist_ok=True)
    CAROUSEL_DIR.mkdir(parents=True, exist_ok=True)
    DL_GFX.mkdir(parents=True, exist_ok=True)
    DL_LI.mkdir(parents=True, exist_ok=True)
    tmp_html_dir = BASE / "work" / "gfx_html"
    tmp_html_dir.mkdir(parents=True, exist_ok=True)

    (tmp_html_dir / "g1.html").write_text(make_g1_architecture(), encoding="utf-8")
    (tmp_html_dir / "g2.html").write_text(make_g2_qwen_proof(), encoding="utf-8")
    slide_htmls = make_carousel_slides()
    for idx, h in enumerate(slide_htmls, start=1):
        (tmp_html_dir / f"slide_{idx:02d}.html").write_text(h, encoding="utf-8")

    httpd = socketserver.TCPServer(("127.0.0.1", 0), StaticHandler)
    port = httpd.server_address[1]
    threading.Thread(target=httpd.serve_forever, daemon=True).start()

    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True, executable_path=r"C:\Program Files\Google\Chrome\Application\chrome.exe")
            # 16:9 Retina 2x Infographics (3840x2160 crisp!)
            page16 = browser.new_page(viewport={"width": 1920, "height": 1080}, device_scale_factor=2)
            for fn, out_name in [("g1.html", "01_tubeapi_one_key_architecture_16x9.png"), ("g2.html", "02_tubeapi_obliterated_qwen_proof_16x9.png")]:
                page16.goto(f"http://127.0.0.1:{port}/work/gfx_html/{fn}", wait_until="networkidle")
                out_p = GFX_DIR / out_name
                page16.screenshot(path=str(out_p), type="png")
                shutil.copy2(out_p, DL_GFX / out_name)
                print(f"RENDERED {out_p.name}", flush=True)

            # 1:1 Retina 2x LinkedIn Carousel Slides (2160x2160 crisp!)
            page11 = browser.new_page(viewport={"width": 1080, "height": 1080}, device_scale_factor=2)
            slide_paths: list[Path] = []
            for idx in range(1, 6):
                page11.goto(f"http://127.0.0.1:{port}/work/gfx_html/slide_{idx:02d}.html", wait_until="networkidle")
                out_p = CAROUSEL_DIR / f"slide_{idx:02d}.png"
                page11.screenshot(path=str(out_p), type="png")
                slide_paths.append(out_p)
                print(f"RENDERED {out_p.name}", flush=True)
            browser.close()
    finally:
        httpd.shutdown()

    # Compile 5 PNG slides into a single upload-ready LinkedIn Document Carousel PDF!
    imgs = [Image.open(p).convert("RGB") for p in slide_paths]
    pdf_path = CAROUSEL_DIR / "tubeapi_linkedin_carousel.pdf"
    imgs[0].save(pdf_path, save_all=True, append_images=imgs[1:], resolution=150.0)
    shutil.copy2(pdf_path, DL_LI / pdf_path.name)
    for sp in slide_paths:
        shutil.copy2(sp, (DL_LI / "carousel_slides" / sp.name)) if False else None
    (DL_LI / "carousel_slides").mkdir(parents=True, exist_ok=True)
    for sp in slide_paths:
        shutil.copy2(sp, DL_LI / "carousel_slides" / sp.name)
    print(f"COMPILED {pdf_path} ({pdf_path.stat().st_size / 1024:.1f} KB)", flush=True)


if __name__ == "__main__":
    main()
