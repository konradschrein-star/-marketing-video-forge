#!/usr/bin/env python3
"""Build Wave 2 Vertical 9:16 High-Aura Velocity Drop (1080x1920, 30fps, 10.14s)
for TikTok / Instagram Reels / YouTube Shorts / X Mobile Feeds.

Upgrades from Wave 1 1:1 audit:
- Native 9:16 (1080x1920) vertical framing with full TikTok/Reels safe-zone margins
- Stronger radial dark scrim behind intro text over stock footage (10/10 contrast)
- Crisp 2x retina vertical TubeAPI.io API & Pricing Comparison cards with Slate Blue (#7A94B0)
  highlighted "$0.28 / clip" pill
- Full-bleed 9:16 Three.js Official Brushed Steel 3D Star Crest end lockup with razor-sharp
  vector CSS CTA button (zero raster aliasing)
- Exact measured Arnold Prime bass-kick transients [2.833..9.671s] + -14 LUFS loudnorm
"""
from __future__ import annotations

import base64
import json
import shutil
import subprocess
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright

REPO = Path(r"C:\Projekte\marketing-video-forge")
DREAM_CAMP = REPO / "campaigns/dreamina-launch"
CAMP = Path(__file__).resolve().parent
BUILD_DIR = CAMP / "builds/viral_9x16"
CARDS_DIR = CAMP / "cards"
OUT_DIR = CAMP / "out"
QA_DIR = CAMP / "qa"
BRAND = json.loads((REPO / "brands/tubeapi/brand.json").read_text(encoding="utf-8"))
OFFICIAL_PATHS = BRAND["logo"]["paths"]
SFX_DIR = REPO / "tools/sfx"

INTER_B64 = base64.b64encode((REPO / "brands/tubeapi/fonts/Inter.woff2").read_bytes()).decode("ascii")
MONO_B64 = base64.b64encode((REPO / "brands/tubeapi/fonts/GeistMono.woff2").read_bytes()).decode("ascii")
LOGO_PATHS = "".join(f'<path d="{d}"/>' for d in OFFICIAL_PATHS)


def render_vertical_ui_cards() -> None:
    CARDS_DIR.mkdir(parents=True, exist_ok=True)
    # 960x1040 portrait-proportioned cards rendered at 2x retina (1920x2080)
    api_html = f"""<!doctype html><html><head><meta charset="utf-8"><style>
    @font-face {{ font-family:'Inter'; src:url('data:font/woff2;base64,{INTER_B64}') format('woff2'); font-weight:100 900; }}
    @font-face {{ font-family:'GeistMono'; src:url('data:font/woff2;base64,{MONO_B64}') format('woff2'); font-weight:100 900; }}
    * {{ box-sizing:border-box; margin:0; padding:0; }}
    body {{ width:960px; height:960px; background:#0F1011; color:#F7F7F8; font-family:'Inter',sans-serif; padding:48px; display:flex; flex-direction:column; justify-content:space-between; border:2px solid rgba(122,148,176,0.42); border-radius:28px; }}
    .top {{ display:flex; justify-content:space-between; align-items:center; border-bottom:1px solid rgba(255,255,255,0.09); padding-bottom:26px; }}
    .brand {{ display:flex; align-items:center; gap:16px; font-size:32px; font-weight:700; letter-spacing:-0.025em; }}
    .brand svg {{ width:40px; height:40px; fill:#7A94B0; }}
    .pill {{ font-family:'GeistMono',monospace; font-size:20px; color:#6FBF8E; background:rgba(111,191,142,0.14); border:1px solid rgba(111,191,142,0.38); padding:10px 20px; border-radius:999px; }}
    .code {{ font-family:'GeistMono',monospace; font-size:30px; line-height:1.78; background:#08090A; border:1px solid rgba(255,255,255,0.09); border-radius:20px; padding:40px 40px; color:#D2D2D5; }}
    .kw {{ color:#7A94B0; font-weight:700; }}
    .str {{ color:#A3B6CB; }}
    .num {{ color:#F7F7F8; font-weight:700; }}
    .cost-row {{ margin-top:14px; padding:12px 22px; border-radius:14px; background:rgba(122,148,176,0.24); border:2px solid #A3B6CB; box-shadow:0 0 36px rgba(122,148,176,0.34); display:inline-block; }}
    .foot {{ display:flex; justify-content:space-between; align-items:center; font-family:'GeistMono',monospace; font-size:21px; color:#8C8C92; }}
    .foot b {{ color:#F7F7F8; }}
    </style></head><body>
    <div class="top">
      <div class="brand"><svg viewBox="0 0 512 512">{LOGO_PATHS}</svg><span>TubeAPI<span style="color:#A3B6CB">.io</span></span></div>
      <div class="pill">200 OK · 142ms</div>
    </div>
    <div class="code">
      <div><span class="kw">POST</span> api.tubeapi.io/v1/video</div>
      <div style="margin-top:16px;">{{</div>
      <div>&nbsp;&nbsp;<span class="str">"model"</span>: <span class="num">"omni-1.2-flash"</span>,</div>
      <div>&nbsp;&nbsp;<span class="str">"duration"</span>: <span class="num">8</span>,</div>
      <div>&nbsp;&nbsp;<span class="str">"voice_sync"</span>: <span class="num">true</span>,</div>
      <div class="cost-row"><span class="str">"cost_usd"</span>: <span class="num" style="color:#F7F7F8;font-size:42px;">"$0.28"</span></div>
      <div style="margin-top:10px;">}}</div>
    </div>
    <div class="foot"><span>OMNI 1.2 · VEO 3.1 · AVATARS</span><b>ONE API KEY</b></div>
    </body></html>"""

    price_html = f"""<!doctype html><html><head><meta charset="utf-8"><style>
    @font-face {{ font-family:'Inter'; src:url('data:font/woff2;base64,{INTER_B64}') format('woff2'); font-weight:100 900; }}
    @font-face {{ font-family:'GeistMono'; src:url('data:font/woff2;base64,{MONO_B64}') format('woff2'); font-weight:100 900; }}
    * {{ box-sizing:border-box; margin:0; padding:0; }}
    body {{ width:960px; height:960px; background:#0F1011; color:#F7F7F8; font-family:'Inter',sans-serif; padding:52px; display:flex; flex-direction:column; justify-content:space-between; border:2px solid rgba(122,148,176,0.42); border-radius:28px; font-variant-numeric:tabular-nums; }}
    .hdr {{ font-size:21px; font-family:'GeistMono',monospace; letter-spacing:0.14em; color:#A3B6CB; text-transform:uppercase; }}
    .ttl {{ font-size:56px; font-weight:800; letter-spacing:-0.038em; line-height:1.06; margin-top:12px; }}
    .rows {{ display:flex; flex-direction:column; gap:24px; margin:20px 0; }}
    .row {{ display:flex; justify-content:space-between; align-items:center; padding:32px 34px; border-radius:18px; background:#141516; border:1px solid rgba(255,255,255,0.08); }}
    .row.win {{ background:rgba(34,48,63,0.92); border:2.5px solid #A3B6CB; box-shadow:0 0 46px rgba(122,148,176,0.34); }}
    .lbl {{ font-size:32px; font-weight:600; color:#8C8C92; }}
    .row.win .lbl {{ color:#F7F7F8; display:flex; align-items:center; gap:14px; font-weight:700; font-size:34px; }}
    .row.win svg {{ width:38px; height:38px; fill:#A3B6CB; }}
    .val {{ font-family:'GeistMono',monospace; font-size:38px; font-weight:700; color:#8C8C92; }}
    .row.win .val {{ color:#F7F7F8; background:rgba(122,148,176,0.26); border:1.5px solid #A3B6CB; padding:10px 22px; border-radius:14px; font-size:48px; }}
    .strike {{ text-decoration:line-through; opacity:0.62; }}
    .foot {{ font-family:'GeistMono',monospace; font-size:21px; color:#8C8C92; display:flex; justify-content:space-between; }}
    </style></head><body>
    <div>
      <div class="hdr">COST PER 8-SECOND CINEMA CLIP</div>
      <div class="ttl">10x cheaper.<br/>10x more videos.</div>
    </div>
    <div class="rows">
      <div class="row"><div class="lbl">Video Agency</div><div class="val strike">$10,000 / ad</div></div>
      <div class="row"><div class="lbl">Retail Video APIs</div><div class="val strike">$2.50 / clip</div></div>
      <div class="row win"><div class="lbl"><svg viewBox="0 0 512 512">{LOGO_PATHS}</svg><span>TubeAPI.io</span></div><div class="val">$0.28</div></div>
    </div>
    <div class="foot"><span>NO CONTRACTS · NO RETAINERS</span><span style="color:#A3B6CB">TUBEAPI.IO</span></div>
    </body></html>"""

    with sync_playwright() as p:
        b = p.chromium.launch(channel="msedge", headless=True)
        pg = b.new_page(viewport={"width": 960, "height": 960}, device_scale_factor=2)
        pg.set_content(api_html, wait_until="load")
        pg.evaluate("document.fonts.ready")
        pg.screenshot(path=str(CARDS_DIR / "ui_api_9x16.png"))
        pg.set_content(price_html, wait_until="load")
        pg.evaluate("document.fonts.ready")
        pg.screenshot(path=str(CARDS_DIR / "ui_price_9x16.png"))
        b.close()
    print("[viral-9x16] Rendered 2x retina vertical UI cards", flush=True)


def svg_crest(fill: str = "#F7F7F8", size: int = 26) -> str:
    paths = "".join(f'<path d="{d}" fill="{fill}"/>' for d in OFFICIAL_PATHS)
    return f'<svg width="{size}" height="{size}" viewBox="0 0 512 512" fill="none">{paths}</svg>'


FONTS_CSS = """
@font-face { font-family: "Inter"; src: url("assets/fonts/Inter.woff2") format("woff2"); font-weight: 100 900; font-display: block; }
@font-face { font-family: "GeistMono"; src: url("assets/fonts/GeistMono.woff2") format("woff2"); font-weight: 100 900; font-display: block; }
"""

EDIT_CSS = f"""
{FONTS_CSS}
#root {{ position: absolute; inset: 0; width: 100%; height: 100%; overflow: hidden; background: #08090A; color: #F7F7F8; font-family: "Inter", sans-serif; font-variant-numeric: tabular-nums; -webkit-font-smoothing: antialiased; }}
.stage, .shot, .cam {{ position: absolute; inset: 0; }}
.shot video {{ position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover; }}
.vig {{ position: absolute; inset: 0; z-index: 450; pointer-events: none; background: radial-gradient(ellipse at center, rgba(8,9,10,0.28) 18%, rgba(8,9,10,0.88) 100%); }}
.flash {{ position: absolute; inset: 0; z-index: 900; pointer-events: none; }}
.t {{ position: absolute; inset: 0; display: flex; flex-direction: column; align-items: center; justify-content: center; padding: 64px; z-index: 520; text-align: center; pointer-events: none; }}
.t > div {{ display: flex; flex-direction: column; align-items: center; gap: 14px; }}
.t b {{ display: block; font-weight: 800; letter-spacing: -0.045em; line-height: 0.94; }}
.t.scrim > div {{ padding: 34px 52px; border-radius: 26px; background: rgba(8, 9, 10, 0.80); border: 1.5px solid rgba(122, 148, 176, 0.34); box-shadow: 0 28px 72px rgba(0,0,0,0.82); }}
.t.sh b {{ text-shadow: 0 12px 48px rgba(0,0,0,0.96), 0 3px 16px rgba(0,0,0,0.95); }}
.t .cap {{ font-size: 66px; font-weight: 700; letter-spacing: -0.032em; line-height: 1.12; color: #F7F7F8; text-shadow: 0 10px 44px rgba(0,0,0,0.98); }}
.t .cap em {{ font-style: normal; color: #A3B6CB; }}
.badge-top {{ position: absolute; top: 136px; left: 50%; transform: translateX(-50%); z-index: 640; display: inline-flex; align-items: center; gap: 12px; padding: 14px 26px; border-radius: 999px; background: rgba(15,16,17,0.94); border: 1.5px solid #7A94B0; font-size: 24px; font-weight: 650; color: #F7F7F8; white-space: nowrap; box-shadow: 0 16px 40px rgba(0,0,0,0.78); }}
.site-frame {{ position: absolute; inset: 0; display: flex; align-items: center; justify-content: center; background: radial-gradient(ellipse at 50% 45%, #16202C 0%, #08090A 72%); padding: 0 56px; }}
.site-card {{ width: 960px; border-radius: 28px; overflow: hidden; box-shadow: 0 40px 104px rgba(0,0,0,0.94); }}
.site-card img {{ display: block; width: 100%; height: auto; }}
"""

EDIT_JS_HELPERS = """
      const $ = (id) => document.getElementById(id);
      const tl = gsap.timeline({ paused: true });
      function whip(id, t, dur, dir) {
        const el = $(id);
        const dx = dir === "L" ? 72 : dir === "R" ? -72 : 0;
        const dy = dir === "U" ? 58 : dir === "D" ? -58 : 0;
        const rot = dir === "L" ? 2.2 : dir === "R" ? -2.2 : dir === "Z" ? 1.2 : -1.0;
        tl.fromTo(el, { scale: 1.26, x: dx, y: dy, rotation: rot }, { scale: 1.03, x: 0, y: 0, rotation: 0, duration: Math.min(0.18, dur * 0.45), ease: "power4.out", immediateRender: false }, t);
        if (dur > 0.28) {
          tl.to(el, { scale: 1.09, duration: Math.max(0.08, dur - 0.22), ease: "none" }, t + Math.min(0.18, dur * 0.45));
        }
      }
      function slowPush(id, t, dur, s0, s1) {
        tl.fromTo($(id), { scale: s0 }, { scale: s1, duration: dur, ease: "none", immediateRender: false }, t);
      }
      function slam(id, t) {
        tl.fromTo($(id), { scale: 1.34, opacity: 0.25 }, { scale: 1, opacity: 1, duration: 0.13, ease: "power4.out", immediateRender: false }, t);
      }
      function shake(stageId, t, amp) {
        const el = $(stageId);
        const a = amp || 14;
        tl.to(el, { keyframes: [
          { x: a, y: -a*0.6, rotation: 0.8, duration: 0.035 },
          { x: -a*0.8, y: a*0.5, rotation: -0.6, duration: 0.035 },
          { x: a*0.4, y: -a*0.3, rotation: 0.3, duration: 0.035 },
          { x: 0, y: 0, rotation: 0, duration: 0.055 }
        ], ease: "none" }, t);
      }
"""


def stage_project(proj: Path, videos: tuple[str, ...], audio: tuple[str, ...], sfx: tuple[str, ...], cards: tuple[str, ...]) -> None:
    if proj.exists():
        shutil.rmtree(proj)
    for sub in ["assets/fonts", "assets/lib", "assets/audio", "assets/sfx", "assets/video", "assets/img", "assets/img3d", "compositions"]:
        (proj / sub).mkdir(parents=True, exist_ok=True)
    for fn in ["Inter.woff2", "GeistMono.woff2"]:
        shutil.copy2(REPO / "brands/tubeapi/fonts" / fn, proj / "assets/fonts" / fn)
    shutil.copy2(REPO / "components/everestchris/gsap.min.js", proj / "assets/lib/gsap.min.js")
    shutil.copy2(REPO / "components/everestchris/shared/kit/motion/motion.js", proj / "assets/lib/motion.js")
    for vf in videos:
        shutil.copy2(DREAM_CAMP / "assets/video" / vf, proj / "assets/video" / vf)
    for af in audio:
        shutil.copy2(DREAM_CAMP / "assets/audio" / af, proj / "assets/audio" / af)
    for sf in sfx:
        shutil.copy2(SFX_DIR / sf, proj / "assets/sfx" / sf)
    for im in cards:
        shutil.copy2(CARDS_DIR / im, proj / "assets/img" / im)
    for fn in ["three-bundle.js", "dreamina-mosaic.js", "epic-world-engine.js"]:
        shutil.copy2(REPO / "subformats/cinema-3d-launch" / fn, proj / "assets/lib" / fn)
    for fn in ["atlas.jpg", "veo_hero_atlas.jpg"]:
        shutil.copy2(DREAM_CAMP / "assets/img3d" / fn, proj / "assets/img3d" / fn)


def write_end3d_9x16(proj: Path, comp_start: float, dur: float, local_beats: list[float]) -> None:
    doc = f"""<template>
  <style>
    {FONTS_CSS}
    #root {{ position: absolute; inset: 0; width: 100%; height: 100%; overflow: hidden; background: #08090A; font-family: "Inter", sans-serif; color: #F7F7F8; -webkit-font-smoothing: antialiased; }}
    #gl-end {{ position: absolute; inset: 0; width: 100%; height: 100%; z-index: 1; }}
    .scrim {{ position: absolute; left: 0; right: 0; bottom: 0; height: 760px; z-index: 9; pointer-events: none; background: linear-gradient(to top, rgba(8,9,10,0.98) 0%, rgba(8,9,10,0.82) 55%, rgba(8,9,10,0) 100%); }}
    .end-bot {{ position: absolute; left: 64px; right: 64px; bottom: 325px; z-index: 10; display: flex; flex-direction: column; align-items: center; gap: 22px; text-align: center; }}
    .brand {{ font-family: "GeistMono", monospace; font-size: 26px; font-weight: 700; letter-spacing: 0.24em; color: #A3B6CB; }}
    .headline {{ font-size: 62px; font-weight: 800; letter-spacing: -0.04em; line-height: 1.05; color: #F7F7F8; }}
    .url {{ padding: 26px 68px; border-radius: 18px; background: #7A94B0; color: #08090A; font-family: "GeistMono", monospace; font-size: 44px; font-weight: 700; white-space: nowrap; box-shadow: 0 24px 64px rgba(0,0,0,0.90); }}
    .sub {{ font-family: "GeistMono", monospace; font-size: 22px; letter-spacing: 0.12em; color: #A3B6CB; }}
  </style>
  <div id="root" data-composition-id="end3d" data-width="1080" data-height="1920" data-duration="{dur:.4f}">
    <div id="gl-end" data-layout-allow-overflow="true"></div>
    <div id="end-lock" class="clip" data-start="0.0000" data-duration="{dur:.4f}" style="position:absolute;inset:0;z-index:10;">
      <div class="scrim"></div>
      <div id="end-in" class="end-bot">
        <div class="brand">TUBEAPI.IO</div>
        <div class="headline">10x cheaper. 10x more videos.</div>
        <div class="url">tubeapi.io &rarr;</div>
        <div class="sub">OMNI 1.2 · VEO 3.1 · AVATARS · ONE API KEY</div>
      </div>
    </div>
  </div>
  <script>
    (function () {{
      "use strict";
      const E = window.AVEPIC;
      const COMP_START = {comp_start:.4f};
      const DUR = {dur:.4f};
      const BEATS = {json.dumps([round(x, 3) for x in local_beats])};
      const S = E.buildEpicWorlds(document.getElementById("gl-end"));
      const {{ camera, finish, bloom }} = S;

      function renderAt(t) {{
        t = Math.max(0, Math.min(DUR, t));
        const kick = E.pulse(t, BEATS, 0.16);
        let flash = t < 0.12 ? 0.50 * Math.exp(-t / 0.04) : 0;
        finish.uniforms.uFlash.value = flash;
        finish.uniforms.uAberr.value = 0.0012 + 0.005 * kick;
        bloom.strength = 0.16 + 0.09 * kick;
        S.w1Group.visible = false;
        S.w3Group.visible = false;
        S.w2Group.visible = true;
        S.updateMosaic(t, {{
          startT: -2.0, wallT: -1.0, flipT: -1.0, lockT: 0.0,
          maskA: "maskCrest", maskB: "maskCrest", beats: BEATS, dimOnLock: 0.22
        }});
        const lp = E.outExpo(E.lin(t, 0.0, 0.48));
        // Pull camera slightly further back & shift crest cleanly into upper-center for 9:16 composition
        camera.position.set(0, -1.95, E.mix(22.8, 16.5, lp) - 0.30 * kick);
        camera.lookAt(0, -1.95, 0);
        camera.fov = 38 - 1.6 * kick;
        S.setEndCrest(t, 0.0, BEATS);
        camera.updateProjectionMatrix();
        S.render(t);
      }}

      const tl = gsap.timeline({{ paused: true }});
      const clock = {{ t: 0 }};
      tl.fromTo(clock, {{ t: 0 }}, {{ t: DUR, duration: DUR, ease: "none", immediateRender: false, onUpdate: () => renderAt(clock.t) }}, 0);
      tl.fromTo("#end-in", {{ y: 28, opacity: 0 }}, {{ y: 0, opacity: 1, duration: 0.30, ease: "power3.out" }}, 0.04);
      window.addEventListener("hf-seek", (e) => {{
        const lt = e.detail.time - COMP_START;
        if (lt >= -0.05 && lt <= DUR + 0.05) renderAt(lt);
      }});
      window.__hf = window.__hf || {{}};
      window.__hf.buildReady = window.__hf.buildReady || {{}};
      window.__hf.buildReady["end3d"] = Promise.all(S.pending).then(() => renderAt(0));
      window.__timelines = window.__timelines || {{}};
      window.__timelines["end3d"] = tl;
    }})();
  </script>
</template>
"""
    (proj / "compositions/end3d.html").write_text(doc, encoding="utf-8")


def build_viral_9x16(suffix: str = "v1") -> Path:
    render_vertical_ui_cards()
    vids = (
        "real_wallstreet_floor.mp4", "f1-sparks.mp4",
        "real_f22_afterburner.mp4", "real_starship_catch.mp4", "gen_empire_07_chess_king.mp4",
        "real_nvidia_datacenter.mp4",
    )
    sfx = (
        "transitions-noise-sweep-up-02.mp3", "impacts-punch-impact-01.mp3",
        "transitions-fast-swish-01.mp3", "transitions-fast-swish-02.mp3",
    )
    stage_project(BUILD_DIR, videos=vids, audio=("arnold_prime_norm.mp3",), sfx=sfx, cards=("ui_api_9x16.png", "ui_price_9x16.png"))

    K = [2.833, 3.413, 3.936, 4.458, 4.981, 5.492, 6.014, 6.536, 7.070, 7.593, 8.115, 8.626, 9.149, 9.671]
    t_lock = K[10]  # 8.115s

    body: list[str] = []
    js: list[str] = []
    n = 0

    def add_video(clip: str, a: float, b: float, off: float = 0.6, rate: float = 1.0, bri: float = 0.52, desat: bool = False, move: str = "Z") -> None:
        nonlocal n
        n += 1
        pid, vid = f"p{n}", f"v{n}"
        flt = f"brightness({bri:.2f}) saturate(0.16) contrast(1.18)" if desat else f"brightness({bri:.2f}) contrast(1.10)"
        rate_attr = f' data-playback-rate="{rate:.2f}"' if abs(rate - 1.0) > 0.02 else ""
        body.append(
            f'<div class="shot" style="z-index:{10 + n}"><div class="cam" id="{pid}">'
            f'<video id="{vid}" class="clip" src="assets/video/{clip}" data-start="{a:.4f}" data-duration="{b - a:.4f}" '
            f'data-media-start="{off:.2f}"{rate_attr} data-track-index="{n % 2}" style="filter:{flt};" muted playsinline></video></div></div>'
        )
        if move == "SLOW":
            js.append(f'slowPush("{pid}", {a:.4f}, {b - a:.4f}, 1.02, 1.14);')
        else:
            js.append(f'whip("{pid}", {a:.4f}, {b - a:.4f}, "{move}");')

    def add_card_pan(img: str, a: float, b: float, rotY: float = 5, s0: float = 0.96, s1: float = 1.05) -> None:
        nonlocal n
        n += 1
        sid, cid = f"sp{n}", f"sc{n}"
        body.append(
            f'<div id="{sid}" class="clip site-frame" data-start="{a:.4f}" data-duration="{b - a:.4f}" data-track-index="3" style="z-index:{10 + n};perspective:1400px;">'
            f'<div id="{cid}" class="site-card"><img src="assets/img/{img}" alt="" /></div></div>'
        )
        js.append(
            f'tl.fromTo("#{cid}", {{ scale: {s0}, rotateY: {rotY}, rotateX: 3 }}, '
            f'{{ scale: {s1}, rotateY: {-rotY*0.35:.1f}, rotateX: 0, duration: {b - a:.4f}, ease: "power2.out", immediateRender: false }}, {a:.4f});'
        )

    def add_text(a: float, b: float, inner: str, do_slam: bool = True, cls: str = "t sh scrim") -> None:
        nonlocal n
        n += 1
        tid, iid = f"t{n}", f"ti{n}"
        body.append(
            f'<div id="{tid}" class="clip {cls}" data-start="{a:.4f}" data-duration="{b - a:.4f}" data-track-index="4">'
            f'<div id="{iid}">{inner}</div></div>'
        )
        if do_slam:
            js.append(f'slam("{iid}", {a:.4f});')

    def add_flash(a: float, dur: float = 0.067, color: str = "#F7F7F8") -> None:
        nonlocal n
        n += 1
        body.append(
            f'<div id="fl{n}" class="clip flash" data-start="{a:.4f}" data-duration="{dur:.4f}" data-track-index="6" style="background:{color};"></div>'
        )

    def add_shake(t: float, amp: int = 16) -> None:
        js.append(f'shake("edit-stage", {t:.4f}, {amp});')

    # 0.00 -> 2.766s: Brighter moody slow-push stock + high-contrast obsidian scrim card
    add_video("real_wallstreet_floor.mp4", 0.000, 1.250, off=0.6, rate=0.65, bri=0.46, desat=True, move="SLOW")
    add_text(0.000, 1.250, '<div class="cap">Still paying <em>$10,000</em><br/>for one video ad?</div>', do_slam=True, cls="t sh scrim")

    add_video("f1-sparks.mp4", 1.250, K[0] - 0.067, off=0.5, rate=0.75, bri=0.48, desat=False, move="SLOW")
    add_text(1.250, K[0] - 0.067, '<div class="cap">10x cheaper. 10x more.<br/><b style="font-size:116px;color:#A3B6CB;margin-top:14px;text-shadow:0 0 38px rgba(122,148,176,0.48),0 12px 44px rgba(0,0,0,0.95);">TUBEAPI.IO</b></div>', do_slam=True, cls="t sh scrim")
    add_flash(K[0] - 0.067, 0.067, "#000000")

    # 2.833s DROP
    add_flash(K[0], 0.067, "#F7F7F8")
    add_shake(K[0], 18)
    body.append(
        f'<div id="bd_top" class="clip badge-top" data-start="{K[0]:.4f}" data-duration="{t_lock - K[0]:.4f}" data-track-index="5">'
        f'{svg_crest("#7A94B0", 26)}<span>TubeAPI.io · Wholesale Video API</span></div>'
    )

    add_video("real_f22_afterburner.mp4", K[0], K[1], off=0.6, rate=1.9, bri=0.52, move="Z")
    add_text(K[0], K[1], '<b style="font-size:210px;color:#A3B6CB;text-shadow:0 0 42px rgba(122,148,176,0.55),0 10px 40px rgba(0,0,0,0.98);">$0.28</b>', cls="t sh scrim")

    add_video("real_starship_catch.mp4", K[1], K[2], off=1.1, rate=2.1, bri=0.54, move="L")
    add_text(K[1], K[2], '<b style="font-size:128px;color:#F7F7F8;text-shadow:0 0 32px rgba(122,148,176,0.40),0 10px 40px rgba(0,0,0,0.98);">10X CHEAPER</b>', cls="t sh scrim")

    add_card_pan("ui_api_9x16.png", K[2], K[5], rotY=5, s0=0.95, s1=1.04)
    add_shake(K[2], 10)
    add_shake(K[3], 7)
    add_shake(K[4], 9)

    add_flash(K[5], 0.067, "#F7F7F8")
    add_shake(K[5], 16)
    add_video("gen_empire_07_chess_king.mp4", K[5], K[6], off=0.4, rate=1.8, bri=0.54, move="R")
    add_text(K[5], K[6], '<b style="font-size:138px;color:#A3B6CB;text-shadow:0 0 38px rgba(122,148,176,0.52),0 10px 40px rgba(0,0,0,0.98);">ANY VIDEO</b>', cls="t sh scrim")

    add_card_pan("ui_price_9x16.png", K[6], K[9], rotY=-5, s0=0.95, s1=1.04)
    add_shake(K[6], 10)
    add_shake(K[7], 7)
    add_shake(K[8], 9)

    add_flash(K[9], 0.067, "#F7F7F8")
    add_shake(K[9], 16)
    add_video("real_nvidia_datacenter.mp4", K[9], K[10], off=1.0, rate=2.0, bri=0.50, move="Z")
    add_text(K[9], K[10] - 0.05, '<b style="font-size:146px;color:#A3B6CB;text-shadow:0 0 42px rgba(122,148,176,0.55),0 12px 44px rgba(0,0,0,0.98);">10X MORE</b>', cls="t sh scrim")
    js.append(f'tl.to("#edit-stage", {{ scale: 1.22, opacity: 0.15, duration: 0.14, ease: "power3.in" }}, {K[10] - 0.14:.4f});')
    add_flash(K[10] - 0.05, 0.05, "#A3B6CB")

    edit_doc = f"""<template>
  <style>{EDIT_CSS}</style>
  <div id="root" data-composition-id="edit" data-width="1080" data-height="1920" data-duration="{t_lock:.4f}">
    <div id="edit-stage" class="stage" data-layout-allow-overflow="" data-layout-allow-overlap="">
      {chr(10).join(body)}
      <div class="vig"></div>
    </div>
  </div>
  <script>
    (function () {{
      {EDIT_JS_HELPERS}
      {chr(10).join("      " + l for l in js)}
      tl.to({{}}, {{ duration: {t_lock:.4f} }}, 0);
      window.__timelines = window.__timelines || {{}};
      window.__timelines["edit"] = tl;
    }})();
  </script>
</template>
"""
    (BUILD_DIR / "compositions/edit.html").write_text(edit_doc, encoding="utf-8")
    write_end3d_9x16(BUILD_DIR, t_lock, 10.64 - t_lock, [k - t_lock for k in K if k >= t_lock])

    sfx_list = [
        ("sfx-rise", "transitions-noise-sweep-up-02.mp3", 1.43, 1.40, 0.34),
        ("sfx-drop1", "impacts-punch-impact-01.mp3", K[0], 0.55, 0.48),
        ("sfx-sw1", "transitions-fast-swish-01.mp3", K[1] - 0.08, 0.35, 0.28),
        ("sfx-sw2", "transitions-fast-swish-02.mp3", K[2] - 0.08, 0.38, 0.28),
        ("sfx-drop2", "impacts-punch-impact-01.mp3", K[4], 0.55, 0.42),
        ("sfx-sw3", "transitions-fast-swish-01.mp3", K[6] - 0.08, 0.35, 0.28),
        ("sfx-drop3", "impacts-punch-impact-01.mp3", K[8], 0.55, 0.42),
        ("sfx-lock", "impacts-punch-impact-01.mp3", t_lock, 0.55, 0.46),
    ]
    sfx_tags = "\n    ".join(
        f'<audio id="{aid}" class="clip" src="assets/sfx/{fn}" data-audio-group="master-bus" '
        f'data-start="{st:.4f}" data-duration="{du:.4f}" data-track-index="{9 + i}" data-volume="{vol:.2f}"></audio>'
        for i, (aid, fn, st, du, vol) in enumerate(sfx_list)
    )
    index_doc = f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=1080, height=1920" />
  <title>TubeAPI.io — Vertical Velocity Drop</title>
  <script src="assets/lib/gsap.min.js"></script>
  <script src="assets/lib/motion.js"></script>
  <script src="assets/lib/three-bundle.js"></script>
  <script src="assets/lib/dreamina-mosaic.js"></script>
  <script src="assets/lib/epic-world-engine.js"></script>
  <style>
    * {{ margin: 0; padding: 0; box-sizing: border-box; }}
    html, body, #root {{ width: 1080px; height: 1920px; overflow: hidden; background: #08090A; position: relative; }}
  </style>
</head>
<body>
  <div id="root" data-composition-id="main" data-start="0" data-duration="10.6400" data-fps="30" data-width="1080" data-height="1920">
    <div id="edit" data-composition-id="edit" data-composition-src="compositions/edit.html" data-start="0.0000" data-duration="{t_lock:.4f}" data-track-index="1" data-track-kind="graphics" style="position:absolute;inset:0;z-index:1;"></div>
    <div id="end3d" data-composition-id="end3d" data-composition-src="compositions/end3d.html" data-start="{t_lock:.4f}" data-duration="{10.64 - t_lock:.4f}" data-track-index="2" data-track-kind="graphics" style="position:absolute;inset:0;z-index:2;"></div>
    <hf-audio-group id="master-bus" data-fx-chain='{{"version":1,"nodes":[{{"type":"limiter","id":"lim","label":"Master Limiter","params":{{"limit":-1.5,"attack":2,"release":50,"level_out":0}}}}]}}'></hf-audio-group>
    <audio id="music" class="clip" src="assets/audio/arnold_prime_norm.mp3" data-timeline-role="music" data-audio-group="master-bus" data-start="0" data-duration="10.6400" data-track-index="8" data-volume="0.96"></audio>
    {sfx_tags}
  </div>
  <script>
    (function () {{
      const tl = gsap.timeline({{ paused: true }});
      tl.to({{}}, {{ duration: 10.6400 }}, 0);
      window.__timelines = window.__timelines || {{}};
      window.__timelines["main"] = tl;
    }})();
  </script>
</body>
</html>
"""
    (BUILD_DIR / "index.html").write_text(index_doc, encoding="utf-8")

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    raw_mp4 = OUT_DIR / f"tubeapi-viral-9x16-{suffix}_raw.mp4"
    final_mp4 = OUT_DIR / f"tubeapi-viral-9x16-{suffix}.mp4"

    print("[viral-9x16] Rendering via HyperFrames...", flush=True)
    subprocess.run(
        ["npx.cmd", "-y", "hyperframes", "render", str(BUILD_DIR), "-o", str(raw_mp4)],
        check=True,
    )
    subprocess.run(
        [
            "ffmpeg", "-y", "-v", "error", "-i", str(raw_mp4),
            "-c:v", "copy", "-af", "loudnorm=I=-14:TP=-1.2:LRA=8",
            "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
            "-movflags", "+faststart", str(final_mp4),
        ],
        check=True,
    )
    raw_mp4.unlink(missing_ok=True)
    print(f"[viral-9x16] Built {final_mp4} ({final_mp4.stat().st_size/1e6:.2f} MB)", flush=True)
    return final_mp4


if __name__ == "__main__":
    suf = sys.argv[1] if len(sys.argv) > 1 else "v1"
    build_viral_9x16(suf)
