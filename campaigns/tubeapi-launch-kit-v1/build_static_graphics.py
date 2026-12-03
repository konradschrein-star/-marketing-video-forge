#!/usr/bin/env python3
"""Forge 4 Billboard-Minimalist Static X/LinkedIn Graphics + 5-Slide Swipe Carousel for TubeAPI.io.

Follows marketing-graphics-forge v4.0 billboard minimalism rules strictly:
- Zero trailing periods on headings
- <= 45-55 visible words per graphic
- Strict TubeAPI.io palette: Obsidian #08090A / #0F1011 + Slate Blue #7A94B0 / #A3B6CB / #22303F
- Inter + GeistMono tabular-nums + Official Star Crest SVG
- Uses REAL frames extracted from our fresh Omni 1.2 Flash clips & single-room Nano Banana Pro keyframes.
"""
from __future__ import annotations

import base64
import json
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw
from playwright.sync_api import sync_playwright

ROOT = Path(r"C:\Projekte\marketing-video-forge")
EDITS_CLIPS = ROOT / "campaigns" / "tubeapi-edits-v1" / "clips"
V6_CACHE = ROOT / "campaigns" / "tubeapi-cinema-v6" / "_asset_cache"
KIT = Path(__file__).resolve().parent
GFX_OUT = KIT / "graphics"
CAROUSEL_OUT = GFX_OUT / "carousel_28_cent_film_set"
QA_DIR = KIT / "qa"
STILLS_DIR = KIT / "_stills_cache"

BRAND = json.loads((ROOT / "brands/tubeapi/brand.json").read_text(encoding="utf-8"))
LOGO_PATHS = "".join(f'<path d="{d}"/>' for d in BRAND["logo"]["paths"])


def _b64_font(fn: str) -> str:
    data = (ROOT / "brands/tubeapi/fonts" / fn).read_bytes()
    return f"data:font/woff2;base64,{base64.b64encode(data).decode('ascii')}"


def _b64_img(path: Path) -> str:
    mime = "image/jpeg" if path.suffix.lower() in (".jpg", ".jpeg") else "image/png"
    return f"data:{mime};base64,{base64.b64encode(path.read_bytes()).decode('ascii')}"


def _extract_still(clip_name: str, ts: float) -> Path:
    STILLS_DIR.mkdir(parents=True, exist_ok=True)
    dst = STILLS_DIR / f"{clip_name}_{int(ts*10)}.jpg"
    if not dst.exists():
        src = EDITS_CLIPS / f"{clip_name}.mp4"
        subprocess.run(
            ["ffmpeg", "-y", "-v", "error", "-ss", f"{ts:.2f}", "-i", str(src), "-frames:v", "1", "-q:v", "2", str(dst)],
            check=True,
        )
    return dst


def svg_crest(fill: str = "#7A94B0", size: int = 34) -> str:
    return f'<svg width="{size}" height="{size}" viewBox="0 0 512 512" fill="{fill}">{LOGO_PATHS}</svg>'


def wrap_doc(W: int, H: int, body_css: str, body_html: str) -> str:
    inter_uri = _b64_font("Inter.woff2")
    mono_uri = _b64_font("GeistMono.woff2")
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<style>
@font-face {{ font-family:"Inter"; src:url("{inter_uri}") format("woff2"); font-weight:100 900; }}
@font-face {{ font-family:"GeistMono"; src:url("{mono_uri}") format("woff2"); font-weight:100 900; }}
* {{ box-sizing:border-box; margin:0; padding:0; }}
html, body {{ width:{W}px; height:{H}px; overflow:hidden; background:#08090A; color:#F7F7F8; font-family:"Inter",sans-serif; font-variant-numeric:tabular-nums; -webkit-font-smoothing:antialiased; }}
.brand-row {{ display:inline-flex; align-items:center; gap:12px; font-size:26px; font-weight:700; letter-spacing:-0.025em; color:#F7F7F8; }}
.brand-row .tld {{ color:#A3B6CB; font-weight:500; }}
.kicker {{ font-family:"GeistMono",monospace; font-size:20px; font-weight:600; letter-spacing:0.13em; text-transform:uppercase; color:#A3B6CB; }}
{body_css}
</style>
</head>
<body>{body_html}</body>
</html>"""


def build_all_docs() -> list[tuple[Path, int, int, str]]:
    # Extract crisp peak frames from our fresh Omni 1.2 spectacle clips
    st = {
        "car": _b64_img(_extract_still("oe01_fpv_hypercar_tunnel", 3.8)),
        "sam": _b64_img(_extract_still("oe02_samurai_rain_clash", 3.8)),
        "orb": _b64_img(_extract_still("oe03_orbital_drop_atmosphere", 1.5)),
        "gls": _b64_img(_extract_still("oe04_glass_monolith_shatter", 3.6)),
        "jet": _b64_img(_extract_still("oe05_stealth_jet_canyon", 4.0)),
        "f1": _b64_img(_extract_still("oe06_f1_midnight_chicane", 3.8)),
        "prk": _b64_img(_extract_still("oe07_skyline_parkour_leap", 3.8)),
        "wav": _b64_img(_extract_still("oe08_obsidian_wave_barrel", 2.0)),
        "chs": _b64_img(_extract_still("oe10_chess_king_shatter", 1.6)),
        "kf0": _b64_img(V6_CACHE / "kf_master.png"),
        "kf1": _b64_img(V6_CACHE / "kf_a01.png"),
        "kf2": _b64_img(V6_CACHE / "kf_a02.png"),
        "kf3": _b64_img(V6_CACHE / "kf_a03.png"),
        "kf4": _b64_img(V6_CACHE / "kf_a04.png"),
        "kf5": _b64_img(V6_CACHE / "kf_a05.png"),
    }

    docs: list[tuple[Path, int, int, str]] = []

    # 1) 01_cost_of_100_clips_16x9.png (1920x1080) — Billboard Linear Horizontal Bar Chart
    docs.append((
        GFX_OUT / "01_cost_of_100_clips_16x9.png", 1920, 1080,
        wrap_doc(
            1920, 1080,
            """
            .wrap { width:100%; height:100%; padding:84px 110px; display:flex; flex-direction:column; justify-content:space-between; background:radial-gradient(960px 620px at 82% 24%, rgba(122,148,176,0.13) 0%, rgba(8,9,10,0) 70%), #08090A; }
            .top { display:flex; justify-content:space-between; align-items:flex-start; }
            .h1 { font-size:74px; font-weight:750; letter-spacing:-0.04em; line-height:1.05; margin-top:16px; }
            .h1 em { font-style:normal; color:#A3B6CB; }
            .bars { display:flex; flex-direction:column; gap:34px; margin:16px 0; }
            .b-row { display:flex; flex-direction:column; gap:14px; }
            .b-meta { display:flex; justify-content:space-between; align-items:baseline; }
            .b-name { font-size:32px; font-weight:650; letter-spacing:-0.02em; color:#F7F7F8; }
            .b-sub { font-family:"GeistMono",monospace; font-size:21px; color:#8C9AAA; margin-left:16px; }
            .b-val { font-family:"GeistMono",monospace; font-size:48px; font-weight:800; letter-spacing:-0.03em; }
            .track { width:100%; height:54px; border-radius:12px; background:#0F1011; border:1px solid rgba(255,255,255,0.08); overflow:hidden; position:relative; }
            .fill { height:100%; border-radius:11px; }
            .fill.old { width:100%; background:linear-gradient(90deg, #27292E 0%, #3A3D45 100%); }
            .fill.omni { width:11.7%; background:linear-gradient(90deg, #4F6782 0%, #7A94B0 100%); }
            .fill.veo { width:1.6%; min-width:26px; background:#6FBF8E; }
            .b-row.hi .b-val { color:#A3B6CB; }
            .b-row.veo .b-val { color:#6FBF8E; }
            .foot { display:flex; justify-content:space-between; align-items:center; padding-top:26px; border-top:1px solid rgba(255,255,255,0.09); font-family:"GeistMono",monospace; font-size:22px; color:#A3B6CB; }
            .foot b { color:#F7F7F8; }
            """,
            f"""
            <div class="wrap">
              <div class="top">
                <div>
                  <div class="kicker">LIVE PRODUCTION API BENCHMARK</div>
                  <div class="h1">What <em>100</em> eight-second AI clips cost</div>
                </div>
                <div class="brand-row">{svg_crest("#7A94B0", 36)}<span>TubeAPI<span class="tld">.io</span></span></div>
              </div>
              <div class="bars">
                <div class="b-row">
                  <div class="b-meta"><div><span class="b-name">Typical Video API</span><span class="b-sub">~$2.40 per 8s clip</span></div><div class="b-val" style="color:#8C8C92;">$240</div></div>
                  <div class="track"><div class="fill old"></div></div>
                </div>
                <div class="b-row hi">
                  <div class="b-meta"><div><span class="b-name">TubeAPI &middot; Omni 1.2 Flash</span><span class="b-sub">$0.28 / 8s + native audio &middot; -88%</span></div><div class="b-val">$28</div></div>
                  <div class="track"><div class="fill omni"></div></div>
                </div>
                <div class="b-row veo">
                  <div class="b-meta"><div><span class="b-name">TubeAPI &middot; Veo 3.1 Lite</span><span class="b-sub">$0.0088 effective on $70 Pro plan</span></div><div class="b-val">$0.88</div></div>
                  <div class="track"><div class="fill veo"></div></div>
                </div>
              </div>
              <div class="foot">
                <span>Failed renders: <b>$0.00</b> &middot; Prepaid packs from <b>$5</b></span>
                <span><b>tubeapi.io</b></span>
              </div>
            </div>
            """,
        ),
    ))

    # 2) 02_240_vs_240_unit_matrix_16x9.png (1920x1080) — $2.40 = 1 frame vs 8 real Omni 1.2 shots
    tiles = [
        (st["car"], "$0.28"), (st["sam"], "$0.56"), (st["jet"], "$0.84"), (st["gls"], "$1.12"),
        (st["f1"], "$1.40"), (st["prk"], "$1.68"), (st["wav"], "$1.96"), (st["chs"], "$2.24"),
    ]
    tiles_html = "".join(f'<div class="tile"><img src="{u}" /><div class="t-tag">{p}</div></div>' for u, p in tiles)
    docs.append((
        GFX_OUT / "02_240_vs_240_unit_matrix_16x9.png", 1920, 1080,
        wrap_doc(
            1920, 1080,
            """
            .wrap { width:100%; height:100%; padding:68px 84px; display:flex; flex-direction:column; gap:30px; background:#08090A; }
            .top { display:flex; justify-content:space-between; align-items:flex-end; }
            .h1 { font-size:62px; font-weight:750; letter-spacing:-0.04em; line-height:1.05; margin-top:10px; }
            .h1 em { font-style:normal; color:#A3B6CB; }
            .split { flex:1; display:flex; gap:26px; min-height:0; }
            .pane { display:flex; flex-direction:column; gap:16px; border-radius:20px; padding:26px; background:#0F1011; border:1px solid rgba(255,255,255,0.08); }
            .pane.old { flex:0 0 34%; }
            .pane.new { flex:1; background:rgba(34,48,63,0.30); border:1.5px solid #7A94B0; }
            .ph { display:flex; justify-content:space-between; align-items:center; font-family:"GeistMono",monospace; }
            .pl { font-size:20px; color:#8C8C92; font-weight:600; letter-spacing:0.08em; text-transform:uppercase; }
            .pane.new .pl { color:#A3B6CB; }
            .pc { font-size:32px; font-weight:800; color:#F7F7F8; }
            .pane.new .pc { color:#A3B6CB; }
            .one { flex:1; position:relative; border-radius:14px; overflow:hidden; }
            .one img { width:100%; height:100%; object-fit:cover; filter:brightness(0.55) saturate(0.2); }
            .one-ov { position:absolute; inset:0; display:flex; flex-direction:column; align-items:center; justify-content:center; gap:10px; background:rgba(8,9,10,0.40); }
            .one-ov b { font-size:58px; font-weight:800; letter-spacing:-0.03em; }
            .one-ov span { font-family:"GeistMono",monospace; font-size:18px; color:#E88B8B; background:rgba(92,28,28,0.68); border:1px solid rgba(232,139,139,0.5); padding:7px 14px; border-radius:999px; }
            .grid8 { flex:1; display:grid; grid-template-columns:repeat(4,1fr); grid-template-rows:repeat(2,1fr); gap:12px; }
            .tile { position:relative; border-radius:12px; overflow:hidden; border:1px solid rgba(122,148,176,0.42); }
            .tile img { width:100%; height:100%; object-fit:cover; display:block; }
            .t-tag { position:absolute; left:8px; bottom:8px; font-family:"GeistMono",monospace; font-size:14px; font-weight:700; color:#F7F7F8; background:rgba(8,9,10,0.82); padding:4px 8px; border-radius:6px; }
            .pf { display:flex; justify-content:space-between; font-family:"GeistMono",monospace; font-size:19px; color:#8C8C92; }
            .pane.new .pf { color:#C3D0DE; }
            .pane.new .pf b { color:#6FBF8E; }
            """,
            f"""
            <div class="wrap">
              <div class="top">
                <div><div class="kicker">SAME $2.40 BUDGET &middot; 8S 1080P CLIPS</div><div class="h1">1 clip vs <em>8 Omni 1.2 clips</em></div></div>
                <div class="brand-row">{svg_crest("#7A94B0", 34)}<span>TubeAPI<span class="tld">.io</span></span></div>
              </div>
              <div class="split">
                <div class="pane old">
                  <div class="ph"><span class="pl">Typical Video API</span><span class="pc">$2.40</span></div>
                  <div class="one"><img src="{st['orb']}" /><div class="one-ov"><b>1 clip</b><span>1 RETRY = $4.80</span></div></div>
                  <div class="pf"><span>Budget spent</span><span>Retry billed</span></div>
                </div>
                <div class="pane new">
                  <div class="ph"><span class="pl">TubeAPI.io &middot; Omni 1.2 Flash</span><span class="pc">$2.24 ($0.16 left)</span></div>
                  <div class="grid8">{tiles_html}</div>
                  <div class="pf"><span>8 distinct 8s clips + native audio</span><span>Failed renders: <b>$0.00</b></span></div>
                </div>
              </div>
            </div>
            """,
        ),
    ))

    # 3) 03_140_ad_receipt_4x5.png (1080x1350) — Stripe-grade Obsidian Production Receipt
    docs.append((
        GFX_OUT / "03_140_ad_receipt_4x5.png", 1080, 1350,
        wrap_doc(
            1080, 1350,
            """
            .wrap { width:100%; height:100%; padding:84px 76px; display:flex; flex-direction:column; justify-content:space-between; background:radial-gradient(840px 560px at 50% 24%, rgba(122,148,176,0.16) 0%, rgba(8,9,10,0) 70%), #08090A; }
            .head { display:flex; justify-content:space-between; align-items:center; }
            .h1 { font-size:66px; font-weight:750; letter-spacing:-0.04em; line-height:1.05; margin-top:26px; }
            .h1 em { font-style:normal; color:#A3B6CB; }
            .strip { display:grid; grid-template-columns:repeat(3,1fr); gap:12px; margin:34px 0 28px; }
            .strip img { width:100%; aspect-ratio:16/9; object-fit:cover; border-radius:10px; border:1px solid rgba(122,148,176,0.40); display:block; }
            .card { background:#0F1011; border:1.5px solid rgba(122,148,176,0.45); border-radius:20px; padding:34px 38px; display:flex; flex-direction:column; gap:18px; }
            .r { display:flex; justify-content:space-between; align-items:baseline; padding-bottom:18px; border-bottom:1px solid rgba(255,255,255,0.08); font-family:"GeistMono",monospace; }
            .r:last-child { border-bottom:none; padding-bottom:0; }
            .rk { font-size:24px; color:#D8DCE2; }
            .rk span { display:block; font-size:17px; color:#8C9AAA; margin-top:4px; }
            .rv { font-size:28px; font-weight:750; color:#F7F7F8; }
            .r.tot { padding-top:8px; }
            .r.tot .rk { font-size:26px; font-weight:700; color:#F7F7F8; }
            .r.tot .rv { font-size:48px; color:#A3B6CB; }
            .foot { display:flex; justify-content:space-between; align-items:center; font-family:"GeistMono",monospace; font-size:22px; color:#A3B6CB; }
            .cta-pill { background:#7A94B0; color:#08090A; font-weight:800; padding:14px 30px; border-radius:12px; }
            """,
            f"""
            <div class="wrap">
              <div>
                <div class="head">
                  <div class="kicker">PRODUCTION RECEIPT</div>
                  <div class="brand-row">{svg_crest("#7A94B0", 30)}<span>TubeAPI<span class="tld">.io</span></span></div>
                </div>
                <div class="h1">Actual API cost for a<br/><em>5-angle</em> cinema ad</div>
                <div class="strip">
                  <img src="{st['kf0']}" /><img src="{st['kf2']}" /><img src="{st['kf3']}" />
                </div>
                <div class="card">
                  <div class="r"><div class="rk">5&times; Nano Banana Pro<span>Locked room anchor + 5 camera angles</span></div><div class="rv">$0.0175</div></div>
                  <div class="r"><div class="rk">5&times; Omni 1.2 Flash<span>8s 1080p clips with native audio</span></div><div class="rv">$1.40</div></div>
                  <div class="r"><div class="rk">Failed retries<span>Automatically refunded on error</span></div><div class="rv" style="color:#6FBF8E;">$0.00</div></div>
                  <div class="r tot"><div class="rk">Total shoot cost<span>vs $40,000 agency quote</span></div><div class="rv">$1.42</div></div>
                </div>
              </div>
              <div class="foot">
                <span>Prepaid packs from $5</span>
                <span class="cta-pill">tubeapi.io &rarr;</span>
              </div>
            </div>
            """,
        ),
    ))

    # 4) 04_one_curl_dev_card_16x9.png (1920x1080) — Developer X Launch Hero Card
    docs.append((
        GFX_OUT / "04_one_curl_dev_card_16x9.png", 1920, 1080,
        wrap_doc(
            1920, 1080,
            """
            .wrap { width:100%; height:100%; padding:80px 96px; display:flex; flex-direction:column; justify-content:space-between; background:radial-gradient(920px 600px at 78% 50%, rgba(122,148,176,0.14) 0%, rgba(8,9,10,0) 70%), #08090A; }
            .top { display:flex; justify-content:space-between; align-items:flex-end; }
            .h1 { font-size:66px; font-weight:750; letter-spacing:-0.04em; line-height:1.05; margin-top:12px; }
            .h1 em { font-style:normal; color:#A3B6CB; }
            .cols { display:grid; grid-template-columns:1.08fr 0.92fr; gap:30px; margin:24px 0; }
            .term { background:#0F1011; border:1px solid rgba(255,255,255,0.10); border-radius:20px; overflow:hidden; display:flex; flex-direction:column; }
            .tbar { padding:16px 24px; background:#141619; border-bottom:1px solid rgba(255,255,255,0.07); font-family:"GeistMono",monospace; font-size:18px; color:#8C9AAA; display:flex; justify-content:space-between; }
            .tbody { padding:34px 32px; font-family:"GeistMono",monospace; font-size:23px; line-height:1.7; color:#D8DCE2; white-space:pre-wrap; }
            .k { color:#A3B6CB; } .ok { color:#6FBF8E; font-weight:700; }
            .rates { display:flex; flex-direction:column; gap:16px; justify-content:space-between; }
            .rrow { display:flex; justify-content:space-between; align-items:center; padding:26px 30px; border-radius:16px; background:#0F1011; border:1px solid rgba(255,255,255,0.09); }
            .rrow.hi { background:rgba(34,48,63,0.48); border:1.5px solid #7A94B0; }
            .rn { font-size:30px; font-weight:680; }
            .rs { font-family:"GeistMono",monospace; font-size:18px; color:#A3A7B0; margin-top:4px; }
            .rp { font-family:"GeistMono",monospace; font-size:42px; font-weight:800; color:#F7F7F8; }
            .rrow.hi .rp { color:#A3B6CB; }
            .foot { display:flex; justify-content:space-between; align-items:center; padding-top:20px; border-top:1px solid rgba(255,255,255,0.09); font-family:"GeistMono",monospace; font-size:22px; color:#A3B6CB; }
            .foot b { color:#F7F7F8; }
            """,
            f"""
            <div class="wrap">
              <div class="top">
                <div><div class="kicker">LIVE PRODUCTION REST API</div><div class="h1">One endpoint. <em>Real unit economics</em></div></div>
                <div class="brand-row">{svg_crest("#7A94B0", 36)}<span>TubeAPI<span class="tld">.io</span></span></div>
              </div>
              <div class="cols">
                <div class="term">
                  <div class="tbar"><span>POST /v1/video/generations</span><span style="color:#6FBF8E;">200 OK</span></div>
                  <div class="tbody"><span class="k">curl</span> -X POST https://api.tubeapi.io/v1/video/generations \\
  -H "Authorization: Bearer $TUBEAPI_KEY" \\
  -d '{{
    <span class="k">"model"</span>: "omni-1.2-flash",
    <span class="k">"duration"</span>: 8,
    <span class="k">"prompt"</span>: "FPV hypercar tunnel drift"
  }}'

<span class="ok">// billed: $0.28 · failed_charge: $0.00</span></div>
                </div>
                <div class="rates">
                  <div class="rrow hi"><div><div class="rn">Omni 1.2 Flash</div><div class="rs">8-15s video &middot; native audio</div></div><div class="rp">$0.28</div></div>
                  <div class="rrow"><div><div class="rn">Veo 3.1 Lite</div><div class="rs">8,000 videos on $70 Pro</div></div><div class="rp">$0.0088</div></div>
                  <div class="rrow"><div><div class="rn">Nano Banana Pro</div><div class="rs">reference-locked keyframes</div></div><div class="rp">$0.0035</div></div>
                  <div class="rrow"><div><div class="rn">Failed renders</div><div class="rs">never deducted from balance</div></div><div class="rp" style="color:#6FBF8E;">$0.00</div></div>
                </div>
              </div>
              <div class="foot"><span>Prepaid packs from <b>$5</b> &middot; No subscription required</span><span><b>tubeapi.io</b></span></div>
            </div>
            """,
        ),
    ))

    # 5) 5-Slide 4:5 Swipe Carousel (1080x1350): "How we shot a 28-cent film set"
    c_css_base = """
    .slide { width:100%; height:100%; padding:76px 72px; display:flex; flex-direction:column; justify-content:space-between; background:radial-gradient(840px 560px at 50% 35%, rgba(122,148,176,0.15) 0%, rgba(8,9,10,0) 70%), #08090A; position:relative; }
    .sh { display:flex; justify-content:space-between; align-items:center; }
    .num { font-family:"GeistMono",monospace; font-size:20px; color:#A3B6CB; letter-spacing:0.12em; }
    .h1 { font-size:66px; font-weight:760; letter-spacing:-0.042em; line-height:1.04; }
    .h1 em { font-style:normal; color:#A3B6CB; }
    .sub { font-size:28px; color:#C3D0DE; line-height:1.35; margin-top:16px; }
    .sf { display:flex; justify-content:space-between; align-items:center; padding-top:20px; border-top:1px solid rgba(255,255,255,0.09); font-family:"GeistMono",monospace; font-size:20px; color:#A3B6CB; }
    """
    # Slide 1
    docs.append((
        CAROUSEL_OUT / "slide_01_hook.png", 1080, 1350,
        wrap_doc(
            1080, 1350,
            c_css_base + ".hero-img { width:100%; height:560px; border-radius:18px; overflow:hidden; border:1.5px solid rgba(122,148,176,0.5); margin:34px 0; } .hero-img img { width:100%; height:100%; object-fit:cover; display:block; }",
            f"""
            <div class="slide">
              <div>
                <div class="sh"><div class="brand-row">{svg_crest("#7A94B0", 28)}<span>TubeAPI<span class="tld">.io</span></span></div><div class="num">01 / 05</div></div>
                <div class="hero-img"><img src="{st['sam']}" /></div>
                <div class="h1">How we shot a<br/><em>28-cent</em> film set</div>
                <div class="sub">No studio. No crew. One REST API pipeline built on Omni 1.2 Flash.</div>
              </div>
              <div class="sf"><span>LIVE PRODUCTION PIPELINE</span><span>SWIPE &rarr;</span></div>
            </div>
            """,
        ),
    ))
    # Slide 2
    docs.append((
        CAROUSEL_OUT / "slide_02_lock_room.png", 1080, 1350,
        wrap_doc(
            1080, 1350,
            c_css_base + ".g6 { display:grid; grid-template-columns:1fr 1fr; gap:14px; margin:34px 0; } .g6 .c { position:relative; border-radius:12px; overflow:hidden; aspect-ratio:16/9; border:1px solid rgba(255,255,255,0.12); } .g6 .c.hi { border:2px solid #7A94B0; } .g6 img { width:100%; height:100%; object-fit:cover; } .g6 span { position:absolute; left:10px; bottom:8px; font-family:'GeistMono',monospace; font-size:14px; background:rgba(8,9,10,0.82); padding:4px 9px; border-radius:6px; }",
            f"""
            <div class="slide">
              <div>
                <div class="sh"><div class="kicker">STEP 01 / CONTINUITY</div><div class="num">02 / 05</div></div>
                <div class="h1" style="margin-top:20px;">Lock one room. Shoot <em>5 angles</em></div>
                <div class="g6">
                  <div class="c hi"><img src="{st['kf0']}" /><span>ROOM ANCHOR</span></div>
                  <div class="c"><img src="{st['kf1']}" /><span>ANGLE 01</span></div>
                  <div class="c"><img src="{st['kf2']}" /><span>ANGLE 02</span></div>
                  <div class="c"><img src="{st['kf3']}" /><span>ANGLE 03</span></div>
                  <div class="c"><img src="{st['kf4']}" /><span>ANGLE 04</span></div>
                  <div class="c"><img src="{st['kf5']}" /><span>ANGLE 05</span></div>
                </div>
                <div class="sub">Nano Banana Pro reference-locked keyframes at $0.0035 per still.</div>
              </div>
              <div class="sf"><span>NANO BANANA PRO &middot; $0.0035</span><span>SWIPE &rarr;</span></div>
            </div>
            """,
        ),
    ))
    # Slide 3
    docs.append((
        CAROUSEL_OUT / "slide_03_omni12_motion.png", 1080, 1350,
        wrap_doc(
            1080, 1350,
            c_css_base + ".g4 { display:grid; grid-template-columns:1fr 1fr; gap:16px; margin:36px 0; } .g4 img { width:100%; aspect-ratio:16/10; object-fit:cover; border-radius:14px; border:1.5px solid rgba(122,148,176,0.45); display:block; }",
            f"""
            <div class="slide">
              <div>
                <div class="sh"><div class="kicker">STEP 02 / MOTION</div><div class="num">03 / 05</div></div>
                <div class="h1" style="margin-top:20px;">Animate on <em>Omni 1.2 Flash</em></div>
                <div class="g4">
                  <img src="{st['car']}" /><img src="{st['sam']}" />
                  <img src="{st['jet']}" /><img src="{st['gls']}" />
                </div>
                <div class="sub">Dynamic FPV camera rides, physics, and native audio. 8s to 15s at $0.28 per clip.</div>
              </div>
              <div class="sf"><span>OMNI 1.2 FLASH &middot; $0.28 / 8S</span><span>SWIPE &rarr;</span></div>
            </div>
            """,
        ),
    ))
    # Slide 4
    docs.append((
        CAROUSEL_OUT / "slide_04_unit_math.png", 1080, 1350,
        wrap_doc(
            1080, 1350,
            c_css_base + ".rows { display:flex; flex-direction:column; gap:18px; margin:40px 0; } .row { display:flex; justify-content:space-between; align-items:center; padding:30px 32px; border-radius:16px; background:#0F1011; border:1px solid rgba(255,255,255,0.09); } .row.hi { background:rgba(34,48,63,0.52); border:1.5px solid #7A94B0; } .rn { font-size:32px; font-weight:680; } .rs { font-family:'GeistMono',monospace; font-size:19px; color:#A3A7B0; margin-top:4px; } .rp { font-family:'GeistMono',monospace; font-size:46px; font-weight:800; } .row.hi .rp { color:#A3B6CB; }",
            """
            <div class="slide">
              <div>
                <div class="sh"><div class="kicker">STEP 03 / UNIT ECONOMICS</div><div class="num">04 / 05</div></div>
                <div class="h1" style="margin-top:20px;">Stop rationing <em>retries</em></div>
                <div class="rows">
                  <div class="row hi"><div><div class="rn">Omni 1.2 Flash</div><div class="rs">8s + native audio (vs $2.40)</div></div><div class="rp">$0.28</div></div>
                  <div class="row"><div><div class="rn">Veo 3.1 Lite</div><div class="rs">8,000 videos on $70 Pro</div></div><div class="rp">$0.0088</div></div>
                  <div class="row"><div><div class="rn">Nano Banana Pro</div><div class="rs">reference-locked stills</div></div><div class="rp">$0.0035</div></div>
                  <div class="row"><div><div class="rn">Failed renders</div><div class="rs">zero wasted balance</div></div><div class="rp" style="color:#6FBF8E;">$0.00</div></div>
                </div>
              </div>
              <div class="sf"><span>10&times; THE SHOTS ON THE SAME BUDGET</span><span>SWIPE &rarr;</span></div>
            </div>
            """,
        ),
    ))
    # Slide 5
    docs.append((
        CAROUSEL_OUT / "slide_05_cta.png", 1080, 1350,
        wrap_doc(
            1080, 1350,
            c_css_base + ".mid { flex:1; display:flex; flex-direction:column; align-items:center; justify-content:center; text-align:center; gap:28px; } .cta { padding:26px 68px; border-radius:16px; background:#7A94B0; color:#08090A; font-family:'GeistMono',monospace; font-size:40px; font-weight:800; margin-top:12px; }",
            f"""
            <div class="slide">
              <div class="sh"><div class="kicker">TUBEAPI.IO</div><div class="num">05 / 05</div></div>
              <div class="mid">
                {svg_crest("#7A94B0", 88)}
                <div class="h1">Build your own studio</div>
                <div class="sub" style="margin-top:0;">Prepaid packs from $5 &middot; No subscription required</div>
                <div class="cta">tubeapi.io &rarr;</div>
              </div>
              <div class="sf"><span>OMNI 1.2 &middot; VEO 3.1 &middot; NANO BANANA PRO</span><span>SAVE THIS POST</span></div>
            </div>
            """,
        ),
    ))
    return docs


def render_audit_sheet(paths: list[Path], out_jpg: Path) -> None:
    tw, th = 560, 360
    cols = 3
    rows = (len(paths) + cols - 1) // cols
    sheet = Image.new("RGB", (tw * cols, th * rows), (12, 13, 16))
    for i, p in enumerate(paths):
        im = Image.open(p).convert("RGB")
        im.thumbnail((tw - 16, th - 36))
        cell = Image.new("RGB", (tw, th), (12, 13, 16))
        x = (tw - im.width) // 2
        y = 30 + (th - 30 - im.height) // 2
        cell.paste(im, (x, y))
        d = ImageDraw.Draw(cell)
        d.text((10, 8), p.name, fill=(163, 182, 203))
        sheet.paste(cell, ((i % cols) * tw, (i // cols) * th))
    out_jpg.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out_jpg, quality=90)


def main() -> None:
    GFX_OUT.mkdir(parents=True, exist_ok=True)
    CAROUSEL_OUT.mkdir(parents=True, exist_ok=True)
    docs = build_all_docs()
    written: list[Path] = []
    with sync_playwright() as p:
        exe = next(
            (c for c in (
                r"C:\Program Files\Google\Chrome\Application\chrome.exe",
                r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
            ) if Path(c).exists()),
            None,
        )
        browser = p.chromium.launch(executable_path=exe) if exe else p.chromium.launch()
        for out_path, W, H, html in docs:
            page = browser.new_page(viewport={"width": W, "height": H}, device_scale_factor=1)
            page.set_content(html, wait_until="load")
            page.wait_for_timeout(120)
            out_path.parent.mkdir(parents=True, exist_ok=True)
            page.screenshot(path=str(out_path))
            page.close()
            written.append(out_path)
            print(f"[gfx] Rendered {out_path.relative_to(KIT)} ({W}x{H})", flush=True)
        browser.close()
    sheet = QA_DIR / "static_graphics_audit_sheet.jpg"
    render_audit_sheet(written, sheet)
    print(f"[gfx] Saved audit sheet -> {sheet} ({len(written)} PNGs)", flush=True)


if __name__ == "__main__":
    main()
