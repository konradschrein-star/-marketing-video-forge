"""Build 4 genuinely distinct, individual Dreamina launch videos inside marketing-video-forge,
strictly styled to Avatarity UI 2 (Look A Dark Linear-led + Look B Light ElevenLabs-led)
and powered by Everest Chris KitMotion + Three.js Official 3D Avatarity Crest.

Outputs HyperFrames projects into campaigns/dreamina-launch/builds/{p1,p2,p3,p4}:
  p1 -> 01_arnold_prime_polarity_drop.mp4      (10.25s, Arnold Prime audio, Look B -> Look A Polarity Flip UI Drop)
  p2 -> 02_everest_claude_code_white_demo.mp4  (17.45s, Track 1 audio, All-White Look B Claude Code Cursor Product Film)
  p3 -> 03_arnold_cinema_3d_monolith.mp4       (10.25s, Arnold Prime audio, Pure 3D WebGL Turbine + Monoliths + Mosaic + 3D Crest)
  p4 -> 04_linear_bento_benchmark_dark.mp4     (16.40s, Track 4 audio, All-Dark Look A Benchmark Bars + Studio Video Bento + Receipt)
"""
import json, shutil
from pathlib import Path

REPO = Path(r"C:\Projekte\marketing-video-forge")
CAMP = REPO / "campaigns/dreamina-launch"
BUILDS = CAMP / "builds"
BRAND = json.loads((REPO / "brands/avatarity/brand.json").read_text(encoding="utf-8"))
OFFICIAL_PATHS = BRAND["logo"]["paths"]

def svg_crest(fill="#F7F7F8", size=48):
    paths = "".join(f'<path d="{d}" fill="{fill}"/>' for d in OFFICIAL_PATHS)
    return f'<svg width="{size}" height="{size}" viewBox="0 0 512 512" fill="none">{paths}</svg>'

def stage_common(proj: Path, need_3d=False, videos=()):
    if proj.exists():
        shutil.rmtree(proj)
    for sub in ["assets/fonts", "assets/lib", "assets/audio", "assets/logos", "assets/video", "assets/img3d", "compositions"]:
        (proj / sub).mkdir(parents=True, exist_ok=True)
    # Fonts (Avatarity Inter + GeistMono)
    for fn in ["Inter.woff2", "GeistMono.woff2"]:
        shutil.copy2(REPO / "brands/avatarity/fonts" / fn, proj / "assets/fonts" / fn)
    # GSAP + Everest Chris KitMotion
    shutil.copy2(REPO / "components/everestchris/gsap.min.js", proj / "assets/lib/gsap.min.js")
    shutil.copy2(REPO / "components/everestchris/shared/kit/motion/motion.js", proj / "assets/lib/motion.js")
    # Helpful crisp SVG logos from Everest Chris shared library
    for lg in ["claude.svg", "claudecode.svg", "codex.svg", "cursor.svg"]:
        sp = REPO / "components/everestchris/shared/logos" / lg
        if sp.exists():
            shutil.copy2(sp, proj / "assets/logos" / lg)
    if need_3d:
        for fn in ["three-bundle.js", "dreamina-mosaic.js", "epic-world-engine.js"]:
            shutil.copy2(REPO / "subformats/cinema-3d-launch" / fn, proj / "assets/lib" / fn)
        for fn in ["atlas.jpg", "veo_hero_atlas.jpg"]:
            shutil.copy2(CAMP / "assets/img3d" / fn, proj / "assets/img3d" / fn)
    for vf in videos:
        shutil.copy2(CAMP / "assets/video" / vf, proj / "assets/video" / vf)

FONTS_CSS = """
@font-face { font-family: "Inter"; src: url("assets/fonts/Inter.woff2") format("woff2"); font-weight: 100 900; font-display: block; }
@font-face { font-family: "GeistMono"; src: url("assets/fonts/GeistMono.woff2") format("woff2"); font-weight: 100 900; font-display: block; }
"""

# ==============================================================================
# PIECE 1: 01_arnold_prime_polarity_drop.mp4 (10.25s · Arnold Prime 117.45 BPM)
# Look B Gallery White (#FCFCFC) -> HARD POLARITY FLIP on 2.88s Drop -> Look A Obsidian (#08090A)
# Zero stock clips! 100% Avatarity UI 2 kinetic surfaces + Everest Chris KitMotion.
# ==============================================================================
def build_p1():
    proj = BUILDS / "p1"
    stage_common(proj)
    shutil.copy2(CAMP / "assets/audio/arnold_prime_norm.mp3", proj / "assets/audio/arnold_prime_norm.mp3")
    shutil.copy2(CAMP / "assets/audio/impact-trailer-hit.mp3", proj / "assets/audio/impact-trailer-hit.mp3")

    # Exact librosa beats from arnold_prime_beats.json:
    # B00=0.070 B01=0.534 B02=1.022 B03=1.486 B04=1.950 B05=2.415
    # DROP = B06=2.879 | B07=3.390 B08=3.924 B09=4.435 B10=4.946 B11=5.457 B12=5.991 B13=6.502 B14=7.036 B15=7.546 B16=8.081 B17=8.591 B18=9.125 B19=9.636
    doc = f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=1080, height=1080" />
  <title>01 — Arnold Prime Polarity Drop</title>
  <script src="assets/lib/gsap.min.js"></script>
  <script src="assets/lib/motion.js"></script>
  <style>
    {FONTS_CSS}
    * {{ margin: 0; padding: 0; box-sizing: border-box; }}
    html, body {{ width: 1080px; height: 1080px; overflow: hidden; background: #FCFCFC; }}
    #root {{
      position: relative; width: 1080px; height: 1080px; overflow: hidden;
      font-family: "Inter", sans-serif; font-feature-settings: "cv11", "ss03";
      -webkit-font-smoothing: antialiased; font-variant-numeric: tabular-nums;
    }}
    .scene {{ position: absolute; inset: 0; display: flex; flex-direction: column; align-items: center; justify-content: center; padding: 72px; }}
    .look-b {{ background: #FCFCFC; color: #0A0A0B; }}
    .look-a {{ background: #08090A; color: #F7F7F8; }}
    .mono {{ font-family: "GeistMono", monospace; }}

    /* Look B Everest Price Tag Card */
    .eyebrow-b {{
      display: inline-flex; align-items: center; gap: 8px; padding: 8px 18px; border-radius: 999px;
      background: #EEF2F6; color: #4F6782; font-size: 20px; font-weight: 510; letter-spacing: -0.01em; margin-bottom: 28px;
    }}
    .h-b {{ font-size: 56px; font-weight: 350; letter-spacing: -0.03em; line-height: 1.08; text-align: center; margin-bottom: 38px; }}
    .h-b em {{ font-style: normal; color: #9B9BA1; }}
    .card-b {{
      width: 840px; border-radius: 20px; background: #FFFFFF; padding: 28px 34px;
      box-shadow: 0 0 0 1px rgba(0,0,0,0.08), 0 24px 60px -24px rgba(20,30,45,0.20);
      display: flex; flex-direction: column; gap: 14px;
    }}
    .prow-b {{
      display: flex; align-items: center; justify-content: space-between; padding: 18px 22px;
      border-radius: 12px; background: #F4F4F5; border: 1px solid rgba(0,0,0,0.05);
    }}
    .prow-b .name {{ font-size: 26px; font-weight: 500; color: #2C2C2F; }}
    .prow-b .val {{ position: relative; font-size: 36px; font-weight: 600; letter-spacing: -0.025em; color: #0A0A0B; }}
    .strike-bar {{
      position: absolute; left: -6px; right: -6px; top: 50%; height: 4px; border-radius: 4px;
      background: #4F6782; transform-origin: 0% 50%; transform: scaleX(0);
    }}

    /* Look A Dark Drop Hero */
    .glow-slate {{
      position: absolute; width: 760px; height: 760px; border-radius: 50%;
      background: radial-gradient(circle, rgba(122,148,176,0.16) 0%, rgba(122,148,176,0) 68%);
      pointer-events: none;
    }}
    .pill-a {{
      display: inline-flex; align-items: center; gap: 10px; padding: 10px 22px; border-radius: 999px;
      background: rgba(122,148,176,0.13); border: 1px solid rgba(122,148,176,0.45);
      color: #A3B6CB; font-size: 20px; font-weight: 550; letter-spacing: 0.02em;
    }}
    .mega-price {{
      font-size: 204px; font-weight: 600; letter-spacing: -0.055em; line-height: 0.92; color: #F7F7F8;
      margin: 26px 0 18px; display: flex; align-items: baseline; gap: 10px;
    }}
    .mega-price span {{ font-size: 54px; font-weight: 450; color: #A3B6CB; letter-spacing: -0.02em; }}
    .two-tone-a {{ font-size: 40px; font-weight: 480; letter-spacing: -0.025em; color: #F7F7F8; text-align: center; line-height: 1.25; }}
    .two-tone-a em {{ font-style: normal; color: #8C8C92; }}

    /* Look A Avatarity UI 2 Studio Composer */
    .win-a {{
      width: 900px; border-radius: 18px; background: #0F1011;
      box-shadow: 0 32px 84px -20px rgba(0,0,0,0.85), 0 0 0 1px rgba(255,255,255,0.09);
      overflow: hidden;
    }}
    .win-bar {{
      height: 50px; padding: 0 22px; display: flex; align-items: center; gap: 9px;
      border-bottom: 1px solid rgba(255,255,255,0.08); font-size: 16px; color: #8C8C92;
    }}
    .win-bar i {{ width: 11px; height: 11px; border-radius: 50%; background: #26282C; }}
    .win-bar .live {{ margin-left: auto; display: inline-flex; align-items: center; gap: 8px; color: #A3B6CB; font-weight: 500; }}
    .win-bar .live::before {{ content: ""; width: 8px; height: 8px; border-radius: 50%; background: #7A94B0; }}
    .win-body {{ padding: 34px; display: flex; flex-direction: column; gap: 24px; }}
    .comp-box {{
      border-radius: 14px; background: #141516; border: 1px solid rgba(255,255,255,0.09);
      padding: 26px; display: flex; flex-direction: column; gap: 22px;
    }}
    .comp-text {{ font-size: 30px; font-weight: 450; color: #F7F7F8; letter-spacing: -0.015em; min-height: 44px; }}
    .comp-row {{ display: flex; align-items: center; gap: 10px; }}
    .chip-a {{ padding: 8px 16px; border-radius: 999px; background: #1B1C1E; color: #8C8C92; font-size: 18px; font-weight: 500; }}
    .chip-a.on {{ background: rgba(122,148,176,0.16); color: #A3B6CB; box-shadow: inset 0 0 0 1px rgba(122,148,176,0.45); }}
    .gen-btn {{
      margin-left: auto; padding: 12px 26px; border-radius: 999px;
      background: #7A94B0; color: #0D141C; font-size: 20px; font-weight: 600; letter-spacing: -0.01em;
    }}

    /* Look A Parallel Queue (from Avatarity UI 2 shot-p2.png) */
    .q-row {{
      display: grid; grid-template-columns: 1fr 120px; gap: 14px; align-items: center;
      padding: 18px 22px; border-radius: 12px; background: #141516; border: 1px solid rgba(255,255,255,0.07);
    }}
    .q-title {{ font-size: 22px; font-weight: 520; color: #F7F7F8; margin-bottom: 10px; }}
    .q-track {{ height: 6px; border-radius: 6px; background: #1B1C1E; overflow: hidden; }}
    .q-fill {{ height: 100%; width: 100%; border-radius: 6px; background: #7A94B0; transform-origin: 0% 50%; transform: scaleX(0); }}
    .q-badge {{
      justify-self: end; padding: 6px 14px; border-radius: 999px; font-size: 16px; font-weight: 600;
      background: rgba(111,191,142,0.14); color: #6FBF8E;
    }}

    /* Pricing split (from Avatarity UI 2) */
    .plans {{ display: grid; grid-template-columns: 1fr 1fr; gap: 22px; width: 880px; }}
    .pcard {{
      border-radius: 18px; padding: 36px 32px; background: #0F1011;
      border: 1px solid rgba(255,255,255,0.09); display: flex; flex-direction: column; gap: 14px;
    }}
    .pcard.hi {{ background: rgba(122,148,176,0.10); border: 1.5px solid #7A94B0; }}
    .pcard .tier {{ font-size: 20px; font-weight: 520; color: #8C8C92; display: flex; align-items: center; justify-content: space-between; }}
    .pcard.hi .tier {{ color: #A3B6CB; }}
    .pcard .tag {{ padding: 4px 12px; border-radius: 999px; background: #7A94B0; color: #0D141C; font-size: 14px; font-weight: 600; }}
    .pcard .cost {{ font-size: 88px; font-weight: 600; letter-spacing: -0.05em; line-height: 1; color: #F7F7F8; margin: 6px 0; }}
    .pcard .cost span {{ font-size: 28px; font-weight: 450; color: #8C8C92; }}
    .pcard .desc {{ font-size: 21px; color: #8C8C92; line-height: 1.45; }}

    /* End Lockup */
    .crest-box {{
      width: 210px; height: 210px; border-radius: 44px; background: #0F1011;
      border: 1px solid rgba(122,148,176,0.35); display: flex; align-items: center; justify-content: center;
      box-shadow: 0 32px 84px -16px rgba(0,0,0,0.9), inset 0 1px 0 rgba(255,255,255,0.08);
      margin-bottom: 34px;
    }}
    .url-pill {{
      padding: 20px 36px; border-radius: 14px; background: #0F1011; border: 1.5px solid #7A94B0;
      font-size: 31px; font-weight: 500; color: #F7F7F8; letter-spacing: -0.02em; margin-top: 22px;
    }}
    .flash {{ position: absolute; inset: 0; background: #F7F7F8; z-index: 90; pointer-events: none; }}
    .cursor {{
      position: absolute; width: 28px; height: 28px; z-index: 60; pointer-events: none;
      filter: drop-shadow(0 6px 12px rgba(0,0,0,0.45));
    }}
  </style>
</head>
<body>
  <div id="root" data-composition-id="main" data-start="0" data-duration="10.25" data-fps="30" data-width="1080" data-height="1080">

    <!-- SCENE 1 (0.00 -> 2.88s): LOOK B GALLERY WHITE — Wrapper Price Stack + Strike -->
    <div id="s1" class="clip scene look-b" data-start="0" data-duration="2.88" data-track-index="1">
      <div class="eyebrow-b">Seedance 2.5 · 720p API pricing</div>
      <div class="h-b">What wrappers charge. <em>Every second.</em></div>
      <div id="s1-card" class="card-b">
        <div id="r1" class="prow-b"><span class="name">fal.ai</span><span class="val">$0.473/s<i id="st1" class="strike-bar"></i></span></div>
        <div id="r2" class="prow-b"><span class="name">WaveSpeed AI</span><span class="val">$0.360/s<i id="st2" class="strike-bar"></i></span></div>
        <div id="r3" class="prow-b"><span class="name">Higgsfield</span><span class="val">$0.265/s<i id="st3" class="strike-bar"></i></span></div>
        <div id="r4" class="prow-b"><span class="name">Official ByteDance API</span><span class="val">$0.231/s<i id="st4" class="strike-bar"></i></span></div>
      </div>
    </div>

    <!-- DROP FLASH (2.88s EXACT ARNOLD BASS DROP!) -->
    <div id="fl1" class="clip flash" data-start="2.88" data-duration="0.07" data-track-index="7"></div>

    <!-- SCENE 2 (2.88 -> 4.44s): LOOK A DARK POLARITY FLIP — $0.043/sec Slam -->
    <div id="s2" class="clip scene look-a" data-start="2.88" data-duration="1.56" data-track-index="2">
      <div class="glow-slate"></div>
      <div id="s2-in" style="display:flex;flex-direction:column;align-items:center;position:relative;z-index:2;">
        <div class="pill-a">YOUR OWN DREAMINA SETUP</div>
        <div class="mega-price">$0.043<span>/ sec</span></div>
        <div class="two-tone-a">81% cheaper than official.<br/><em>91% cheaper than fal.ai.</em></div>
      </div>
    </div>

    <!-- SCENE 3 (4.44 -> 6.00s): AVATARITY UI 2 STUDIO COMPOSER + LIVE CLICK -->
    <div id="s3" class="clip scene look-a" data-start="4.44" data-duration="1.56" data-track-index="3">
      <div class="glow-slate"></div>
      <div id="s3-win" class="win-a" style="position:relative;z-index:2;">
        <div class="win-bar"><i></i><i></i><i></i><span>Avatarity · Dreamina Setup</span><span class="live">MIT Open Source</span></div>
        <div class="win-body">
          <div style="font-size:38px;font-weight:510;letter-spacing:-0.025em;">1 prompt. <span style="color:#8C8C92;">Working private API in 5 min.</span></div>
          <div class="comp-box">
            <div style="font-size:17px;color:#8C8C92;">Paste into Claude Code, Codex, or AGY</div>
            <div id="typed-prompt" class="comp-text mono"></div>
            <div class="comp-row">
              <span class="chip-a on">Claude</span>
              <span class="chip-a on">Codex</span>
              <span class="chip-a on">AGY</span>
              <span class="chip-a">720p · $0.043/s</span>
              <div id="gen-btn" class="gen-btn">Deploy Free</div>
            </div>
          </div>
        </div>
        <svg id="cur1" class="cursor" viewBox="0 0 28 28" style="left:600px;top:380px;">
          <path d="M5 3 L5 23 L10.5 17.5 L15.5 25 L18.5 23.2 L13.5 15.8 L21 15.2 Z" fill="#F7F7F8" stroke="#08090A" stroke-width="1.8" stroke-linejoin="round"/>
        </svg>
      </div>
    </div>

    <!-- SCENE 4 (6.00 -> 7.55s): AVATARITY UI 2 PARALLEL QUEUE + ARCHITECTURE -->
    <div id="s4" class="clip scene look-a" data-start="6.00" data-duration="1.55" data-track-index="4">
      <div class="glow-slate"></div>
      <div id="s4-win" class="win-a" style="position:relative;z-index:2;">
        <div class="win-bar"><i></i><i></i><i></i><span>Private Engine · Native Signing</span><span class="live">200 OK</span></div>
        <div class="win-body" style="gap:16px;">
          <div class="q-row"><div><div class="q-title">Native webmssdk signing</div><div class="q-track"><div id="qf1" class="q-fill"></div></div></div><div class="q-badge">Ready</div></div>
          <div class="q-row"><div><div class="q-title">Zero Playwright · Zero CDP ports</div><div class="q-track"><div id="qf2" class="q-fill"></div></div></div><div class="q-badge">Verified</div></div>
          <div class="q-row"><div><div class="q-title">100% private to your own account</div><div class="q-track"><div id="qf3" class="q-fill"></div></div></div><div class="q-badge">Active</div></div>
        </div>
      </div>
    </div>

    <!-- SCENE 5 (7.55 -> 8.59s): AVATARITY UI 2 PRICING SPLIT ($0 vs $30/mo) -->
    <div id="s5" class="clip scene look-a" data-start="7.55" data-duration="1.04" data-track-index="5">
      <div class="glow-slate"></div>
      <div id="s5-plans" class="plans" style="position:relative;z-index:2;">
        <div class="pcard">
          <div class="tier">Self-Host Free <span style="font-size:15px;color:#6FBF8E;">MIT</span></div>
          <div class="cost">$0</div>
          <div class="desc">1 prompt into Claude, Codex, or AGY. Live in 5 minutes.</div>
        </div>
        <div class="pcard hi">
          <div class="tier">Hosted 24/7 <span class="tag">Hands-off</span></div>
          <div class="cost">$30<span>/mo</span></div>
          <div class="desc">Dedicated private IP. +$15/mo per extra account.</div>
        </div>
      </div>
    </div>

    <!-- SCENE 6 (8.59 -> 10.25s): AVATARITY LOOK A OFFICIAL CREST END LOCKUP -->
    <div id="s6" class="clip scene look-a" data-start="8.59" data-duration="1.66" data-track-index="6">
      <div class="glow-slate"></div>
      <div id="s6-in" style="display:flex;flex-direction:column;align-items:center;position:relative;z-index:2;">
        <div class="crest-box">{svg_crest("#F7F7F8", 132)}</div>
        <div style="font-size:21px;font-weight:600;letter-spacing:0.28em;color:#A3B6CB;">AVATARITY</div>
        <div class="url-pill mono">avatarity.dev/Dreamina-Setup-For-Free</div>
        <div style="margin-top:18px;font-size:22px;color:#8C8C92;">Free Open Source ($0) · Or Hosted ($30/mo)</div>
      </div>
    </div>

    <hf-audio-group id="master-bus" data-fx-chain='{{"version":1,"nodes":[{{"type":"limiter","id":"lim","label":"Master Limiter","params":{{"limit":-1.5,"attack":2,"release":50,"level_out":0}}}}]}}'></hf-audio-group>
    <audio id="music" class="clip" src="assets/audio/arnold_prime_norm.mp3" data-timeline-role="music" data-audio-group="master-bus" data-start="0" data-duration="10.14" data-track-index="8" data-volume="0.98"></audio>
    <audio id="sfx-drop" class="clip" src="assets/audio/impact-trailer-hit.mp3" data-audio-group="master-bus" data-start="2.88" data-duration="1.2" data-track-index="9" data-volume="0.30"></audio>
  </div>
  <script>
    (function () {{
      const tl = gsap.timeline({{ paused: true }});
      const K = window.KitMotion;

      // Scene 1: Look B price rows arrive on exact Arnold beats B01..B04, strike on B05 (2.415s)!
      tl.fromTo("#r1", {{ y: 20, opacity: 0 }}, {{ y: 0, opacity: 1, duration: 0.28, ease: "kit-out" }}, 0.10);
      tl.fromTo("#r2", {{ y: 20, opacity: 0 }}, {{ y: 0, opacity: 1, duration: 0.28, ease: "kit-out" }}, 0.53);
      tl.fromTo("#r3", {{ y: 20, opacity: 0 }}, {{ y: 0, opacity: 1, duration: 0.28, ease: "kit-out" }}, 1.02);
      tl.fromTo("#r4", {{ y: 20, opacity: 0 }}, {{ y: 0, opacity: 1, duration: 0.28, ease: "kit-out" }}, 1.49);
      tl.fromTo("#s1-card", {{ scale: 1 }}, {{ scale: 1.045, duration: 0.85, ease: "power2.in" }}, 1.95);
      tl.fromTo(["#st1", "#st2", "#st3", "#st4"], {{ scaleX: 0 }}, {{ scaleX: 1, duration: 0.24, stagger: 0.04, ease: "kit-outExpo" }}, 2.41);

      // Scene 2: Exact 2.88s Arnold Drop -> Dark Polarity Flip!
      tl.fromTo("#s2-in", {{ scale: 1.18, opacity: 0 }}, {{ scale: 1, opacity: 1, duration: 0.28, ease: "kit-popDigit" }}, 2.88);
      tl.fromTo("#s2-in", {{ scale: 1.04 }}, {{ scale: 1, duration: 0.18, ease: "kit-out" }}, 3.39);
      tl.fromTo("#s2-in", {{ scale: 1.04 }}, {{ scale: 1, duration: 0.18, ease: "kit-out" }}, 3.92);

      // Scene 3 (4.44s): Composer window + live typed prompt + cursor click on 5.46s beat
      tl.fromTo("#s3-win", {{ y: 28, scale: 0.96, opacity: 0 }}, {{ y: 0, scale: 1, opacity: 1, duration: 0.26, ease: "kit-out" }}, 4.44);
      const pEl = document.getElementById("typed-prompt");
      const fullPrompt = "setup dreamina-api --free --native";
      const tw = {{ p: 0 }};
      tl.fromTo(tw, {{ p: 0 }}, {{
        p: 1, duration: 0.85, ease: "none", immediateRender: false,
        onUpdate: () => {{ pEl.textContent = fullPrompt.slice(0, Math.round(tw.p * fullPrompt.length)) + (tw.p < 1 ? "▌" : ""); }}
      }}, 4.55);
      tl.fromTo("#cur1", {{ x: -160, y: 40, opacity: 0 }}, {{ x: 135, y: -96, opacity: 1, duration: 0.45, ease: "kit-out" }}, 4.95);
      tl.fromTo("#gen-btn", {{ scale: 1 }}, {{ scale: 0.92, duration: 0.08, yoyo: true, repeat: 1, ease: "kit-out" }}, 5.46);

      // Scene 4 (6.00s): Parallel Queue fills cleanly on beats
      tl.fromTo("#s4-win", {{ y: 26, scale: 0.96, opacity: 0 }}, {{ y: 0, scale: 1, opacity: 1, duration: 0.26, ease: "kit-out" }}, 6.00);
      tl.fromTo("#qf1", {{ scaleX: 0 }}, {{ scaleX: 1, duration: 0.45, ease: "kit-outExpo" }}, 6.12);
      tl.fromTo("#qf2", {{ scaleX: 0 }}, {{ scaleX: 1, duration: 0.48, ease: "kit-outExpo" }}, 6.32);
      tl.fromTo("#qf3", {{ scaleX: 0 }}, {{ scaleX: 1, duration: 0.50, ease: "kit-outExpo" }}, 6.50);

      // Scene 5 (7.55s): Pricing columns
      tl.fromTo("#s5-plans", {{ y: 26, scale: 0.96, opacity: 0 }}, {{ y: 0, scale: 1, opacity: 1, duration: 0.26, ease: "kit-out" }}, 7.55);
      tl.fromTo("#s5-plans", {{ scale: 1.03 }}, {{ scale: 1, duration: 0.18, ease: "kit-out" }}, 8.08);

      // Scene 6 (8.59s): Crest End Lockup
      tl.fromTo("#s6-in", {{ y: 24, scale: 0.94, opacity: 0 }}, {{ y: 0, scale: 1, opacity: 1, duration: 0.34, ease: "kit-out" }}, 8.59);
      tl.fromTo("#s6-in", {{ scale: 1.035 }}, {{ scale: 1, duration: 0.20, ease: "kit-out" }}, 9.13);
      tl.fromTo("#s6-in", {{ scale: 1.035 }}, {{ scale: 1, duration: 0.20, ease: "kit-out" }}, 9.64);
      tl.to({{}}, {{ duration: 10.25 }}, 0);

      window.__timelines = window.__timelines || {{}};
      window.__timelines["main"] = tl;
    }})();
  </script>
</body>
</html>
"""
    (proj / "index.html").write_text(doc, encoding="utf-8")


# ==============================================================================
# PIECE 2: 02_everest_claude_code_white_demo.mp4 (17.45s · Track 1 123.05 BPM)
# 100% GALLERY WHITE ELEVENLABS-LED LOOK B (#FCFCFC) + Everest Chris Claude Code Terminal + Cursor!
# ==============================================================================
def build_p2():
    proj = BUILDS / "p2"
    stage_common(proj)
    shutil.copy2(CAMP / "assets/audio/track1_norm.mp3", proj / "assets/audio/track1_norm.mp3")

    # track1.json key beats: B04=2.043, B08=4.017, B12=5.991, B16=7.964, B20=9.961, B24=11.935, B29=14.420
    doc = f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=1080, height=1080" />
  <title>02 — Everest Claude Code White Product Film</title>
  <script src="assets/lib/gsap.min.js"></script>
  <script src="assets/lib/motion.js"></script>
  <style>
    {FONTS_CSS}
    * {{ margin: 0; padding: 0; box-sizing: border-box; }}
    html, body {{ width: 1080px; height: 1080px; overflow: hidden; background: #FCFCFC; }}
    #root {{
      position: relative; width: 1080px; height: 1080px; overflow: hidden; background: #FCFCFC; color: #0A0A0B;
      font-family: "Inter", sans-serif; font-feature-settings: "cv11", "ss03";
      -webkit-font-smoothing: antialiased; font-variant-numeric: tabular-nums;
    }}
    .scene {{ position: absolute; inset: 0; display: flex; flex-direction: column; align-items: center; justify-content: center; padding: 72px; }}
    .mono {{ font-family: "GeistMono", monospace; }}

    /* Look B ElevenLabs Editorial Typography */
    .tint-pill {{
      display: inline-flex; align-items: center; gap: 10px; padding: 10px 20px; border-radius: 999px;
      background: #EEF2F6; color: #4F6782; font-size: 20px; font-weight: 520; border: 1px solid #C3D0DE;
    }}
    .hero-b {{ font-size: 86px; font-weight: 340; letter-spacing: -0.032em; line-height: 1.04; text-align: center; margin-top: 28px; color: #0A0A0B; }}
    .hero-b em {{ font-style: normal; color: #9B9BA1; }}

    /* Look B Elevated Price Comparison Card */
    .card-w {{
      width: 880px; border-radius: 22px; background: #FFFFFF; padding: 34px 38px;
      box-shadow: 0 0 0 1px rgba(0,0,0,0.09), 0 26px 64px -26px rgba(20,30,45,0.20);
      display: flex; flex-direction: column; gap: 14px;
    }}
    .row-w {{
      display: flex; align-items: center; justify-content: space-between; padding: 20px 24px;
      border-radius: 14px; background: #F4F4F5;
    }}
    .row-w.win {{ background: #EEF2F6; border: 1.5px solid #4F6782; }}
    .row-w .l {{ display: flex; flex-direction: column; gap: 3px; }}
    .row-w .l b {{ font-size: 25px; font-weight: 560; color: #0A0A0B; }}
    .row-w .l small {{ font-size: 17px; color: #6C6C72; }}
    .row-w .p {{ position: relative; font-size: 40px; font-weight: 600; letter-spacing: -0.03em; color: #0A0A0B; }}
    .row-w.win .p {{ color: #4F6782; font-size: 48px; }}
    .st-line {{
      position: absolute; left: -6px; right: -6px; top: 50%; height: 4px; border-radius: 4px;
      background: #4F6782; transform-origin: 0% 50%; transform: scaleX(0);
    }}

    /* Everest Chris Light macOS Claude Code Terminal Window */
    .mac-win {{
      width: 900px; border-radius: 16px; background: #FFFFFF; overflow: hidden;
      box-shadow: 0 0 0 1px rgba(0,0,0,0.12), 0 28px 66px -22px rgba(20,30,45,0.24);
    }}
    .mac-bar {{
      height: 46px; padding: 0 18px; display: flex; align-items: center; position: relative;
      background: #F4F4F5; border-bottom: 1px solid rgba(0,0,0,0.08);
    }}
    .dots {{ display: flex; gap: 8px; }}
    .dots i {{ width: 12px; height: 12px; border-radius: 50%; }}
    .dots i:nth-child(1) {{ background: #FF5F57; }}
    .dots i:nth-child(2) {{ background: #FEBC2E; }}
    .dots i:nth-child(3) {{ background: #28C840; }}
    .mac-ttl {{
      position: absolute; left: 0; right: 0; display: flex; align-items: center; justify-content: center; gap: 8px;
      font-size: 16px; font-weight: 560; color: #2C2C2F;
    }}
    .term-body {{ padding: 28px 32px; display: flex; flex-direction: column; gap: 18px; background: #FFFFFF; font-size: 20px; line-height: 1.5; }}
    .t-prompt {{
      padding: 16px 20px; border-radius: 12px; background: #F4F4F5; border: 1px solid rgba(0,0,0,0.07);
      color: #0A0A0B; font-weight: 500;
    }}
    .t-step {{ display: flex; align-items: center; gap: 14px; font-size: 20px; color: #2C2C2F; }}
    .t-chk {{
      width: 26px; height: 26px; border-radius: 999px; background: #EEF2F6; color: #4F6782;
      display: inline-flex; align-items: center; justify-content: center; font-weight: 700; font-size: 15px; flex: none;
    }}
    .t-step .verb {{ color: #4F6782; font-weight: 600; min-width: 68px; }}
    .t-resp {{
      padding: 18px 22px; border-radius: 12px; background: #EEF2F6; border: 1.5px solid #4F6782;
      color: #0A0A0B; font-size: 19px; display: flex; flex-direction: column; gap: 6px;
    }}
    .ok-tag {{
      display: inline-flex; align-items: center; gap: 8px; font-weight: 600; color: #2F8A55; font-size: 18px;
    }}

    /* Look B Pricing Cards */
    .pgrid-b {{ display: grid; grid-template-columns: 1fr 1fr; gap: 24px; width: 880px; }}
    .pc-b {{
      border-radius: 20px; padding: 38px 32px; background: #FFFFFF;
      box-shadow: 0 0 0 1px rgba(0,0,0,0.09), 0 18px 42px -20px rgba(20,30,45,0.16);
      display: flex; flex-direction: column; gap: 14px;
    }}
    .pc-b.hi {{ box-shadow: 0 0 0 2px #4F6782, 0 26px 56px -20px rgba(79,103,130,0.28); }}
    .pc-b .num {{ font-size: 86px; font-weight: 500; letter-spacing: -0.05em; line-height: 1; color: #0A0A0B; margin: 6px 0; }}
    .pc-b .num span {{ font-size: 28px; color: #6C6C72; }}
    .cta-dark {{
      margin-top: 12px; height: 50px; border-radius: 999px; background: #0A0A0B; color: #FFFFFF;
      display: flex; align-items: center; justify-content: center; font-size: 19px; font-weight: 520;
    }}
    .cta-slate {{
      margin-top: 12px; height: 50px; border-radius: 999px; background: #4F6782; color: #FFFFFF;
      display: flex; align-items: center; justify-content: center; font-size: 19px; font-weight: 520;
    }}

    /* Look B End Lockup */
    .crest-w {{
      width: 204px; height: 204px; border-radius: 44px; background: #FFFFFF;
      box-shadow: 0 0 0 1px rgba(0,0,0,0.09), 0 24px 60px -22px rgba(20,30,45,0.22);
      display: flex; align-items: center; justify-content: center; margin-bottom: 34px;
    }}
    .url-w {{
      padding: 20px 36px; border-radius: 999px; background: #0A0A0B; color: #FFFFFF;
      font-size: 30px; font-weight: 500; letter-spacing: -0.02em; margin-top: 22px;
    }}
  </style>
</head>
<body>
  <div id="root" data-composition-id="main" data-start="0" data-duration="17.45" data-fps="30" data-width="1080" data-height="1080">

    <!-- ACT 1 (0.00 -> 2.04s): ElevenLabs Look B Hero -->
    <div id="a1" class="clip scene" data-start="0" data-duration="2.04" data-track-index="1">
      <div id="a1-in" style="display:flex;flex-direction:column;align-items:center;">
        <div class="tint-pill">MIT Open Source · Seedance 2.5 API</div>
        <div class="hero-b">The cheapest<br/>Seedance 2.5 API.<br/><em>Open sourced.</em></div>
      </div>
    </div>

    <!-- ACT 2 (2.04 -> 5.99s): 1,000 Clips Invoice Math + Strike-through -->
    <div id="a2" class="clip scene" data-start="2.04" data-duration="3.95" data-track-index="2">
      <div style="font-size:44px;font-weight:360;letter-spacing:-0.025em;margin-bottom:28px;text-align:center;">
        1,000 clips at 720p. <span style="color:#9B9BA1;">Same model, 11× price gap.</span>
      </div>
      <div id="a2-card" class="card-w">
        <div id="w1" class="row-w"><div class="l"><b>fal.ai</b><small>$0.473 / sec</small></div><div class="p">$2,365<i id="ws1" class="st-line"></i></div></div>
        <div id="w2" class="row-w"><div class="l"><b>Higgsfield</b><small>$0.265 / sec</small></div><div class="p">$1,325<i id="ws2" class="st-line"></i></div></div>
        <div id="w3" class="row-w"><div class="l"><b>Official ByteDance API</b><small>$0.231 / sec</small></div><div class="p">$1,155<i id="ws3" class="st-line"></i></div></div>
        <div id="w4" class="row-w win"><div class="l"><b>Your Dreamina Setup</b><small>$0.043 / sec · Save $2,148 (-91%)</small></div><div class="p">$217</div></div>
      </div>
    </div>

    <!-- ACT 3 (5.99 -> 11.94s): Everest Chris Light Claude Code Terminal -->
    <div id="a3" class="clip scene" data-start="5.99" data-duration="5.95" data-track-index="3">
      <div style="font-size:42px;font-weight:360;letter-spacing:-0.025em;margin-bottom:24px;text-align:center;">
        Copy one prompt. <span style="color:#9B9BA1;">Live in 5 minutes.</span>
      </div>
      <div id="a3-win" class="mac-win">
        <div class="mac-bar">
          <div class="dots"><i></i><i></i><i></i></div>
          <div class="mac-ttl"><img src="assets/logos/claude.svg" width="18" height="18" alt="" /> Claude Code · Codex · AGY</div>
        </div>
        <div class="term-body">
          <div id="cc-prompt" class="t-prompt mono"></div>
          <div id="cc-s1" class="t-step"><span class="t-chk">✓</span><span class="verb mono">Read</span><span>Native <b class="mono">webmssdk</b> request signer (0 Playwright, 0 CDP)</span></div>
          <div id="cc-s2" class="t-step"><span class="t-chk">✓</span><span class="verb mono">Config</span><span>Bound privately to your own Dreamina account</span></div>
          <div id="cc-s3" class="t-step"><span class="t-chk">✓</span><span class="verb mono">Bash</span><span class="mono">POST /v1/videos · seedance-2.5 · 720p</span></div>
          <div id="cc-resp" class="t-resp mono">
            <span class="ok-tag">● HTTP 200 OK · Private API Live</span>
            <span>cost_per_sec: "$0.043"  ·  vs_official: "-81%"  ·  setup: "4m 42s"</span>
          </div>
        </div>
      </div>
    </div>

    <!-- ACT 4 (11.94 -> 14.42s): Look B Pricing Cards ($0 MIT vs $30/mo Hosted) -->
    <div id="a4" class="clip scene" data-start="11.94" data-duration="2.48" data-track-index="4">
      <div style="font-size:48px;font-weight:360;letter-spacing:-0.025em;margin-bottom:32px;text-align:center;">
        Run it free. <span style="color:#9B9BA1;">Or let us host it 24/7.</span>
      </div>
      <div id="a4-grid" class="pgrid-b">
        <div id="pc1" class="pc-b hi">
          <div style="font-size:20px;font-weight:560;color:#4F6782;">Self-Host · MIT Open Source</div>
          <div class="num">$0</div>
          <div style="font-size:20px;color:#6C6C72;line-height:1.45;">1 prompt in Claude, Codex, or AGY. Full source on GitHub.</div>
          <div class="cta-dark">Copy setup prompt</div>
        </div>
        <div id="pc2" class="pc-b">
          <div style="font-size:20px;font-weight:560;color:#6C6C72;">Hosted 24/7 · Dedicated IP</div>
          <div class="num">$30<span>/mo</span></div>
          <div style="font-size:20px;color:#6C6C72;line-height:1.45;">Zero setup. Private IP. +$15/mo per extra account.</div>
          <div class="cta-slate">Get hosted setup</div>
        </div>
      </div>
    </div>

    <!-- ACT 5 (14.42 -> 17.45s): Look B Clean Gallery-White Avatarity Lockup -->
    <div id="a5" class="clip scene" data-start="14.42" data-duration="3.03" data-track-index="5">
      <div id="a5-in" style="display:flex;flex-direction:column;align-items:center;">
        <div class="crest-w">{svg_crest("#0A0A0B", 128)}</div>
        <div style="font-size:21px;font-weight:600;letter-spacing:0.28em;color:#4F6782;">AVATARITY</div>
        <div class="url-w mono">avatarity.dev/Dreamina-Setup-For-Free</div>
        <div style="margin-top:18px;font-size:22px;color:#6C6C72;">Free Open Source ($0) · Or Hosted ($30/mo)</div>
      </div>
    </div>

    <hf-audio-group id="master-bus" data-fx-chain='{{"version":1,"nodes":[{{"type":"limiter","id":"lim","label":"Master Limiter","params":{{"limit":-1.5,"attack":2,"release":50,"level_out":0}}}}]}}'></hf-audio-group>
    <audio id="music" class="clip" src="assets/audio/track1_norm.mp3" data-timeline-role="music" data-audio-group="master-bus" data-start="0" data-duration="17.40" data-track-index="8" data-volume="0.98"></audio>
  </div>
  <script>
    (function () {{
      const tl = gsap.timeline({{ paused: true }});

      // Act 1 (0.00 - 2.04s)
      tl.fromTo("#a1-in", {{ y: 24, opacity: 0 }}, {{ y: 0, opacity: 1, duration: 0.45, ease: "kit-out" }}, 0.05);

      // Act 2 (2.04 - 5.99s): Rows step in on beats 4, 5, 6; strikes + winning $217 card pop on beat 8 (4.02s)!
      tl.fromTo("#w1", {{ y: 18, opacity: 0 }}, {{ y: 0, opacity: 1, duration: 0.28, ease: "kit-out" }}, 2.04);
      tl.fromTo("#w2", {{ y: 18, opacity: 0 }}, {{ y: 0, opacity: 1, duration: 0.28, ease: "kit-out" }}, 2.53);
      tl.fromTo("#w3", {{ y: 18, opacity: 0 }}, {{ y: 0, opacity: 1, duration: 0.28, ease: "kit-out" }}, 3.03);
      tl.fromTo(["#ws1", "#ws2", "#ws3"], {{ scaleX: 0 }}, {{ scaleX: 1, duration: 0.26, stagger: 0.06, ease: "kit-outExpo" }}, 3.55);
      tl.fromTo("#w4", {{ y: 26, scale: 0.96, opacity: 0 }}, {{ y: 0, scale: 1, opacity: 1, duration: 0.36, ease: "kit-popDigit" }}, 4.02);

      // Act 3 (5.99 - 11.94s): Claude Code terminal builds live
      tl.fromTo("#a3-win", {{ y: 30, scale: 0.96, opacity: 0 }}, {{ y: 0, scale: 1, opacity: 1, duration: 0.36, ease: "kit-out" }}, 5.99);
      const ccP = document.getElementById("cc-prompt");
      const cmd = "> Follow avatarity.dev/Dreamina-Setup-For-Free";
      const tw = {{ p: 0 }};
      tl.fromTo(tw, {{ p: 0 }}, {{
        p: 1, duration: 1.55, ease: "none", immediateRender: false,
        onUpdate: () => {{ ccP.textContent = cmd.slice(0, Math.round(tw.p * cmd.length)) + (tw.p < 1 ? "▌" : ""); }}
      }}, 6.30);
      tl.fromTo("#cc-s1", {{ y: 14, opacity: 0 }}, {{ y: 0, opacity: 1, duration: 0.28, ease: "kit-out" }}, 7.96);
      tl.fromTo("#cc-s2", {{ y: 14, opacity: 0 }}, {{ y: 0, opacity: 1, duration: 0.28, ease: "kit-out" }}, 8.70);
      tl.fromTo("#cc-s3", {{ y: 14, opacity: 0 }}, {{ y: 0, opacity: 1, duration: 0.28, ease: "kit-out" }}, 9.35);
      tl.fromTo("#cc-resp", {{ y: 18, scale: 0.97, opacity: 0 }}, {{ y: 0, scale: 1, opacity: 1, duration: 0.34, ease: "kit-pop" }}, 9.96);

      // Act 4 (11.94 - 14.42s): Pricing cards lift on beat 24
      tl.fromTo("#pc1", {{ y: 28, opacity: 0 }}, {{ y: 0, opacity: 1, duration: 0.34, ease: "kit-out" }}, 11.94);
      tl.fromTo("#pc2", {{ y: 28, opacity: 0 }}, {{ y: 0, opacity: 1, duration: 0.34, ease: "kit-out" }}, 12.22);
      tl.fromTo("#pc1", {{ y: 0 }}, {{ y: -8, duration: 0.30, ease: "kit-out" }}, 13.00);

      // Act 5 (14.42 - 17.45s): White Crest End Lockup
      tl.fromTo("#a5-in", {{ y: 24, scale: 0.95, opacity: 0 }}, {{ y: 0, scale: 1, opacity: 1, duration: 0.42, ease: "kit-out" }}, 14.42);
      tl.to({{}}, {{ duration: 17.45 }}, 0);

      window.__timelines = window.__timelines || {{}};
      window.__timelines["main"] = tl;
    }})();
  </script>
</body>
</html>
"""
    (proj / "index.html").write_text(doc, encoding="utf-8")


# ==============================================================================
# PIECE 3: 03_arnold_cinema_3d_monolith.mp4 (10.25s · Arnold Prime 117.45 BPM)
# 100% PURE 3D WEBGL ARCHITECTURAL HARDWARE FILM:
#   0.00-2.88s: Official 3D Avatarity Turbine + 16 Orbiting Cinema Monoliths (World 1!)
#   2.88s DROP: Punches straight into 2,304-Tile 3D Mosaic Storm (81% -> .043)
#   7.04s LOCK: 4-Piece Official 3D Brushed Steel Avatarity Crest Assembly!
# ==============================================================================
def build_p3():
    proj = BUILDS / "p3"
    stage_common(proj, need_3d=True)
    shutil.copy2(CAMP / "assets/audio/arnold_prime_norm.mp3", proj / "assets/audio/arnold_prime_norm.mp3")
    shutil.copy2(CAMP / "assets/audio/impact-trailer-hit.mp3", proj / "assets/audio/impact-trailer-hit.mp3")

    beats = json.loads((CAMP / "assets/audio/arnold_prime_beats.json").read_text())["beats"]
    beats_js = json.dumps([round(x, 3) for x in beats])

    doc = f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=1080, height=1080" />
  <title>03 — Arnold Prime 3D Hardware Monolith</title>
  <script src="assets/lib/gsap.min.js"></script>
  <script src="assets/lib/three-bundle.js"></script>
  <script src="assets/lib/dreamina-mosaic.js"></script>
  <script src="assets/lib/epic-world-engine.js"></script>
  <style>
    {FONTS_CSS}
    * {{ margin: 0; padding: 0; box-sizing: border-box; }}
    html, body {{ width: 1080px; height: 1080px; overflow: hidden; background: #08090A; }}
    #root {{
      position: relative; width: 1080px; height: 1080px; overflow: hidden; background: #08090A;
      font-family: "Inter", sans-serif; color: #F7F7F8; font-variant-numeric: tabular-nums;
    }}
    #gl {{ position: absolute; inset: 0; width: 1080px; height: 1080px; z-index: 1; }}
    .ov {{
      position: absolute; inset: 0; z-index: 10; pointer-events: none;
      display: flex; flex-direction: column; align-items: center; justify-content: center; text-align: center; padding: 72px;
    }}
    .ov-bot {{
      position: absolute; left: 56px; right: 56px; bottom: 82px; z-index: 12;
      display: flex; flex-direction: column; align-items: center; gap: 16px; text-align: center;
    }}
    .scrim {{
      position: absolute; left: 0; right: 0; bottom: 0; height: 400px; z-index: 11; pointer-events: none;
      background: linear-gradient(to top, rgba(8,9,10,0.95) 0%, rgba(8,9,10,0.68) 55%, rgba(8,9,10,0) 100%);
    }}
    .kicker {{
      padding: 9px 20px; border-radius: 999px; background: rgba(15,16,17,0.88);
      border: 1px solid rgba(122,148,176,0.45); color: #A3B6CB; font-size: 20px; font-weight: 550; letter-spacing: 0.04em;
    }}
    .title {{ font-size: 92px; font-weight: 700; letter-spacing: -0.045em; line-height: 0.96; text-shadow: 0 16px 54px rgba(0,0,0,0.95); }}
    .title em {{ font-style: normal; color: #A3B6CB; }}
    .url {{
      padding: 18px 34px; border-radius: 12px; background: rgba(15,16,17,0.96); border: 1.5px solid #7A94B0;
      font-family: "GeistMono", monospace; font-size: 31px; font-weight: 500; color: #F7F7F8; white-space: nowrap;
    }}
  </style>
</head>
<body>
  <div id="root" data-composition-id="main" data-start="0" data-duration="10.25" data-fps="30" data-width="1080" data-height="1080">
    <div id="gl" data-layout-allow-overflow="true"></div>

    <!-- 0.00 -> 1.49s: Pre-drop over 3D Turbine -->
    <div id="c1" class="clip ov" data-start="0.00" data-duration="1.49" data-track-index="2" style="justify-content:flex-end;padding-bottom:108px;">
      <div id="c1-in" style="display:flex;flex-direction:column;align-items:center;gap:14px;">
        <div class="kicker">SEEDANCE 2.5 · 720P API</div>
        <div class="title" style="font-size:66px;">THEY CHARGE <em>$0.473/S</em></div>
      </div>
    </div>

    <!-- 1.49 -> 2.82s: Build over zooming 3D Turbine -->
    <div id="c2" class="clip ov" data-start="1.49" data-duration="1.33" data-track-index="3" style="justify-content:flex-end;padding-bottom:108px;">
      <div id="c2-in" style="display:flex;flex-direction:column;align-items:center;gap:14px;">
        <div class="kicker">NO PLAYWRIGHT · NATIVE WEBMSSDK</div>
        <div class="title" style="font-size:68px;">WE DROPPED IT TO <em>$0.043/S</em></div>
      </div>
    </div>

    <!-- 2.88 -> 4.95s: Drop over 3D 81% Mosaic Wall -->
    <div id="c3" class="clip ov" data-start="2.88" data-duration="2.07" data-track-index="4" style="justify-content:flex-end;padding-bottom:84px;">
      <div id="c3-in" style="display:flex;flex-direction:column;align-items:center;gap:10px;">
        <div class="kicker" style="background:rgba(34,48,63,0.92);border-color:#7A94B0;color:#F7F7F8;">81% CHEAPER THAN OFFICIAL · 91% VS FAL.AI</div>
      </div>
    </div>

    <!-- 4.95 -> 7.04s: Second Wave over 3D .043 Mosaic Wall -->
    <div id="c4" class="clip ov" data-start="4.95" data-duration="2.09" data-track-index="5" style="justify-content:flex-end;padding-bottom:84px;">
      <div id="c4-in" style="display:flex;flex-direction:column;align-items:center;gap:10px;">
        <div class="kicker" style="background:rgba(34,48,63,0.92);border-color:#7A94B0;color:#F7F7F8;">1 PROMPT · 5 MIN · $0 MIT OR $30/MO HOSTED</div>
      </div>
    </div>

    <!-- 7.04 -> 10.25s: Official 3D Brushed Steel Crest End Lockup -->
    <div id="c5" class="clip" data-start="7.04" data-duration="3.21" data-track-index="6" style="position:absolute;inset:0;z-index:11;">
      <div class="scrim"></div>
      <div id="c5-in" class="ov-bot">
        <div style="font-size:21px;font-weight:600;letter-spacing:0.28em;color:#A3B6CB;">AVATARITY</div>
        <div class="url">avatarity.dev/Dreamina-Setup-For-Free</div>
        <div style="font-size:22px;color:#C3D0DE;">Free Open Source ($0) · Or Hosted ($30/mo)</div>
      </div>
    </div>

    <hf-audio-group id="master-bus" data-fx-chain='{{"version":1,"nodes":[{{"type":"limiter","id":"lim","label":"Master Limiter","params":{{"limit":-1.5,"attack":2,"release":50,"level_out":0}}}}]}}'></hf-audio-group>
    <audio id="music" class="clip" src="assets/audio/arnold_prime_norm.mp3" data-timeline-role="music" data-audio-group="master-bus" data-start="0" data-duration="10.14" data-track-index="8" data-volume="0.98"></audio>
    <audio id="sfx-drop" class="clip" src="assets/audio/impact-trailer-hit.mp3" data-audio-group="master-bus" data-start="2.88" data-duration="1.2" data-track-index="9" data-volume="0.28"></audio>
  </div>
  <script>
    (function () {{
      "use strict";
      const E = window.AVEPIC;
      const DUR = 10.25;
      const DROP = 2.88;
      const FLIP = 4.95;
      const LOCK = 7.04;
      const BEATS = {beats_js};
      const S = E.buildEpicWorlds(document.getElementById("gl"));
      const {{ camera, finish, bloom }} = S;

      function renderAt(t) {{
        t = Math.max(0, Math.min(DUR, t));
        const kick = t >= DROP ? E.pulse(t, BEATS, 0.16) : 0;
        let flash = 0;
        if (t >= DROP && t < DROP + 0.16) flash = Math.max(flash, 0.58 * Math.exp(-(t - DROP) / 0.042));
        if (t >= LOCK && t < LOCK + 0.16) flash = Math.max(flash, 0.48 * Math.exp(-(t - LOCK) / 0.045));
        finish.uniforms.uFlash.value = flash;
        finish.uniforms.uAberr.value = 0.001 + 0.0055 * kick;
        bloom.strength = 0.15 + 0.09 * kick;

        if (t < DROP) {{
          // World 1: 3D Avatarity Turbine + 16 Orbiting Cinema Monoliths!
          S.w1Group.visible = true;
          S.w2Group.visible = false;
          S.w3Group.visible = false;
          S.heroCrest.group.visible = false;
          S.updateTurbine(t, BEATS.slice(0, 6), E.outExpo(E.lin(t, 0, 0.75)));
          const p = E.inOutCubic(E.lin(t, 0, DROP));
          const z = E.mix(10.8, 3.8, p);
          camera.position.set(Math.sin(t * 0.9) * 0.65, 0.35 * (1 - p), z);
          camera.lookAt(0, 0, 0);
          camera.fov = E.mix(42, 48, p);
        }} else {{
          // World 2: 2,304-Tile 3D Mosaic (mask81 -> mask043 -> maskCrest + Official 3D Brushed Steel Crest!)
          S.w1Group.visible = false;
          S.w2Group.visible = true;
          S.w3Group.visible = false;
          S.heroCrest.group.visible = false;

          S.updateMosaic(t, {{
            startT: DROP - 0.5,
            wallT: DROP,
            flipT: FLIP,
            lockT: LOCK,
            maskA: "mask81",
            maskB: t < LOCK - 0.35 ? "mask043" : "maskCrest",
            beats: BEATS,
            dimOnLock: 0.22
          }});

          if (t < LOCK) {{
            camera.position.set(Math.sin((t - DROP) * 1.1) * 0.4, 0, E.mix(14.2, 16.4, E.outExpo(E.lin(t, DROP, LOCK))) - 0.45 * kick);
            camera.lookAt(0, 0, 0);
            camera.fov = 40 - 2.8 * kick;
          }} else {{
            const lp = E.outExpo(E.lin(t, LOCK, LOCK + 0.55));
            camera.position.set(0, 0, E.mix(17.2, 11.4, lp));
            camera.lookAt(0, 0, 0);
            camera.rotation.z = 0;
            camera.fov = 38;
            S.setEndCrest(t, LOCK, BEATS);
          }}
        }}
        camera.updateProjectionMatrix();
        S.render(t);
      }}

      const tl = gsap.timeline({{ paused: true }});
      const clock = {{ t: 0 }};
      tl.fromTo(clock, {{ t: 0 }}, {{ t: DUR, duration: DUR, ease: "none", immediateRender: false, onUpdate: () => renderAt(clock.t) }}, 0);
      tl.fromTo("#c1-in", {{ y: 20, opacity: 0 }}, {{ y: 0, opacity: 1, duration: 0.32, ease: "power3.out" }}, 0.05);
      tl.fromTo("#c2-in", {{ y: 20, opacity: 0 }}, {{ y: 0, opacity: 1, duration: 0.26, ease: "power3.out" }}, 1.49);
      tl.fromTo("#c3-in", {{ y: 20, opacity: 0 }}, {{ y: 0, opacity: 1, duration: 0.26, ease: "power3.out" }}, 2.92);
      tl.fromTo("#c4-in", {{ y: 20, opacity: 0 }}, {{ y: 0, opacity: 1, duration: 0.26, ease: "power3.out" }}, 4.98);
      tl.fromTo("#c5-in", {{ y: 28, opacity: 0 }}, {{ y: 0, opacity: 1, duration: 0.38, ease: "power3.out" }}, LOCK + 0.05);

      window.addEventListener("hf-seek", (e) => renderAt(e.detail.time));
      window.__hf = window.__hf || {{}};
      window.__hf.buildReady = window.__hf.buildReady || {{}};
      window.__hf.buildReady["main"] = Promise.all(S.pending).then(() => renderAt(0));
      window.__timelines = window.__timelines || {{}};
      window.__timelines["main"] = tl;
    }})();
  </script>
</body>
</html>
"""
    (proj / "index.html").write_text(doc, encoding="utf-8")


# ==============================================================================
# PIECE 4: 04_linear_bento_benchmark_dark.mp4 (16.40s · Track 4 117.45 BPM)
# 100% LOOK A DARK LINEAR-LED BENTO & DATA TEARDOWN:
#   0.00-7.00s: Everest Chris vertical benchmark-bars (5 overpriced bars -> 4.81s DROP -> $0.043 Slate Blue winner!)
#   7.00-10.60s: Authentic Avatarity UI 2 Studio 4-Video Player Bento (curated UI Lab loops inside hairline cards!)
#   10.60-14.21s: Everest Chris animated run-receipt ($2,365 -> $217, Save $2,148, Zero Playwright)
#   14.21-16.40s: Minimalist Look A Avatarity Bento Lockup!
# ==============================================================================
def build_p4():
    proj = BUILDS / "p4"
    vids = ("orbital-horizon.mp4", "jet-afterburner.mp4", "robotic-foundry.mp4", "turbine.mp4")
    stage_common(proj, videos=vids)
    shutil.copy2(CAMP / "assets/audio/track4_norm.mp3", proj / "assets/audio/track4_norm.mp3")

    # track4.json key beats: B08=4.807 (DROP), B12=6.966, B19=10.611, B26=14.211
    doc = f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=1080, height=1080" />
  <title>04 — Linear Dark Bento Benchmark & Receipt</title>
  <script src="assets/lib/gsap.min.js"></script>
  <script src="assets/lib/motion.js"></script>
  <style>
    {FONTS_CSS}
    * {{ margin: 0; padding: 0; box-sizing: border-box; }}
    html, body {{ width: 1080px; height: 1080px; overflow: hidden; background: #08090A; }}
    #root {{
      position: relative; width: 1080px; height: 1080px; overflow: hidden; background: #08090A; color: #F7F7F8;
      font-family: "Inter", sans-serif; font-feature-settings: "cv11", "ss03";
      -webkit-font-smoothing: antialiased; font-variant-numeric: tabular-nums;
    }}
    .scene {{ position: absolute; inset: 0; display: flex; flex-direction: column; align-items: center; justify-content: center; padding: 64px; }}
    .mono {{ font-family: "GeistMono", monospace; }}
    .glow {{
      position: absolute; width: 760px; height: 760px; border-radius: 50%;
      background: radial-gradient(circle, rgba(122,148,176,0.14) 0%, rgba(122,148,176,0) 68%); pointer-events: none;
    }}

    /* Everest Benchmark Bars (Look A Dark Linear) */
    .bench-card {{
      width: 920px; border-radius: 20px; background: #0F1011; padding: 36px 38px 34px;
      border: 1px solid rgba(255,255,255,0.08); box-shadow: 0 32px 84px -20px rgba(0,0,0,0.85);
      position: relative; z-index: 2;
    }}
    .bench-head {{ display: flex; align-items: baseline; justify-content: space-between; margin-bottom: 34px; }}
    .bench-head h2 {{ font-size: 32px; font-weight: 520; letter-spacing: -0.025em; }}
    .bench-head span {{ font-size: 18px; color: #8C8C92; }}
    .cols {{
      display: grid; grid-template-columns: repeat(6, 1fr); gap: 16px; height: 470px; align-items: end;
      border-bottom: 1px solid rgba(255,255,255,0.08); padding-bottom: 18px;
    }}
    .col {{ display: flex; flex-direction: column; align-items: center; justify-content: flex-end; height: 100%; gap: 12px; }}
    .col .val {{ font-size: 21px; font-weight: 600; color: #D2D2D5; letter-spacing: -0.02em; }}
    .col.win .val {{ color: #A3B6CB; font-size: 24px; }}
    .bar-wrap {{ width: 100%; height: 360px; display: flex; align-items: flex-end; }}
    .bar {{
      width: 100%; border-radius: 10px 10px 4px 4px; background: #222428;
      border: 1px solid rgba(255,255,255,0.06); transform-origin: 50% 100%; transform: scaleY(0);
    }}
    .col.win .bar {{ background: #7A94B0; border-color: #A3B6CB; }}
    .col .lbl {{ font-size: 16px; font-weight: 500; color: #8C8C92; text-align: center; height: 40px; display: flex; align-items: center; }}
    .col.win .lbl {{ color: #F7F7F8; font-weight: 600; }}
    .win-badge {{
      padding: 6px 14px; border-radius: 999px; background: rgba(122,148,176,0.18);
      border: 1px solid #7A94B0; color: #A3B6CB; font-size: 16px; font-weight: 600;
    }}

    /* Avatarity UI 2 Studio 4-Card Video Bento */
    .studio-win {{
      width: 930px; border-radius: 20px; background: #0F1011;
      border: 1px solid rgba(255,255,255,0.09); box-shadow: 0 32px 84px -20px rgba(0,0,0,0.85);
      overflow: hidden; position: relative; z-index: 2;
    }}
    .s-bar {{
      height: 48px; padding: 0 20px; display: flex; align-items: center; gap: 8px;
      border-bottom: 1px solid rgba(255,255,255,0.08); font-size: 15px; color: #8C8C92;
    }}
    .s-bar i {{ width: 10px; height: 10px; border-radius: 50%; background: #232529; }}
    .vgrid {{ display: grid; grid-template-columns: 1fr 1fr; gap: 14px; padding: 20px; }}
    .vcard {{
      position: relative; aspect-ratio: 16 / 10; border-radius: 12px; overflow: hidden;
      background: #141516; border: 1px solid rgba(255,255,255,0.08);
    }}
    .vcard video {{ position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover; }}
    .vtag {{
      position: absolute; left: 12px; bottom: 12px; z-index: 4; padding: 5px 11px; border-radius: 7px;
      background: rgba(8,9,10,0.72); border: 1px solid rgba(255,255,255,0.12);
      font-size: 14px; font-weight: 520; color: #F7F7F8;
    }}
    .vok {{
      position: absolute; right: 12px; top: 12px; z-index: 4; padding: 4px 10px; border-radius: 999px;
      background: rgba(111,191,142,0.18); border: 1px solid rgba(111,191,142,0.45);
      font-size: 13px; font-weight: 600; color: #6FBF8E;
    }}

    /* Everest Run Receipt Card (Look A Dark) */
    .rcpt {{
      width: 820px; border-radius: 20px; background: #0F1011; padding: 38px 42px;
      border: 1px solid rgba(255,255,255,0.09); box-shadow: 0 32px 84px -20px rgba(0,0,0,0.85);
      display: flex; flex-direction: column; gap: 18px; position: relative; z-index: 2;
    }}
    .r-head {{ display: flex; align-items: center; justify-content: space-between; padding-bottom: 18px; border-bottom: 1px dashed rgba(255,255,255,0.14); }}
    .r-row {{ display: flex; justify-content: space-between; align-items: center; font-size: 22px; color: #8C8C92; }}
    .r-row b {{ color: #F7F7F8; font-weight: 600; }}
    .r-row.hi {{ padding: 16px 20px; margin: 6px -20px; border-radius: 12px; background: rgba(122,148,176,0.13); border: 1px solid #7A94B0; color: #C3D0DE; }}
    .r-row.hi b {{ color: #F7F7F8; font-size: 32px; }}
    .r-foot {{ padding-top: 16px; border-top: 1px dashed rgba(255,255,255,0.14); display: flex; justify-content: space-between; font-size: 18px; color: #A3B6CB; }}

    .crest-box {{
      width: 210px; height: 210px; border-radius: 44px; background: #0F1011;
      border: 1px solid rgba(122,148,176,0.35); display: flex; align-items: center; justify-content: center;
      box-shadow: 0 32px 84px -16px rgba(0,0,0,0.9); margin-bottom: 32px;
    }}
    .url-a {{
      padding: 20px 36px; border-radius: 14px; background: #0F1011; border: 1.5px solid #7A94B0;
      font-size: 31px; font-weight: 500; color: #F7F7F8; margin-top: 20px;
    }}
  </style>
</head>
<body>
  <div id="root" data-composition-id="main" data-start="0" data-duration="16.40" data-fps="30" data-width="1080" data-height="1080">

    <!-- ACT 1 (0.00 -> 6.97s): Vertical Benchmark Bars -> 4.81s Drop Slate Winner -->
    <div id="b1" class="clip scene" data-start="0" data-duration="6.97" data-track-index="1">
      <div class="glow"></div>
      <div class="bench-card">
        <div class="bench-head">
          <h2>Seedance 2.5 · 720p API</h2>
          <span>USD per second</span>
        </div>
        <div class="cols">
          <div class="col"><div id="bv1" class="val">$0.473</div><div class="bar-wrap"><div id="bb1" class="bar" style="height:350px;"></div></div><div class="lbl">fal.ai</div></div>
          <div class="col"><div id="bv2" class="val">$0.360</div><div class="bar-wrap"><div id="bb2" class="bar" style="height:266px;"></div></div><div class="lbl">WaveSpeed</div></div>
          <div class="col"><div id="bv3" class="val">$0.315</div><div class="bar-wrap"><div id="bb3" class="bar" style="height:233px;"></div></div><div class="lbl">Kie.ai</div></div>
          <div class="col"><div id="bv4" class="val">$0.265</div><div class="bar-wrap"><div id="bb4" class="bar" style="height:196px;"></div></div><div class="lbl">Higgsfield</div></div>
          <div class="col"><div id="bv5" class="val">$0.231</div><div class="bar-wrap"><div id="bb5" class="bar" style="height:171px;"></div></div><div class="lbl">Official</div></div>
          <div class="col win">
            <div id="bw-tag" class="win-badge">-91%</div>
            <div id="bv6" class="val">$0.043</div>
            <div class="bar-wrap" style="height:310px;"><div id="bb6" class="bar" style="height:34px;"></div></div>
            <div class="lbl">Your Setup</div>
          </div>
        </div>
        <div id="b-sub" style="margin-top:22px;display:flex;justify-content:space-between;font-size:20px;color:#8C8C92;">
          <span>Same 720p model. Direct native <span class="mono" style="color:#A3B6CB;">webmssdk</span> signing.</span>
          <span style="color:#F7F7F8;font-weight:600;">81% below ByteDance</span>
        </div>
      </div>
    </div>

    <!-- ACT 2 (6.97 -> 10.61s): Avatarity UI 2 Studio 4-Video Player Bento (sub-composition) -->
    <div id="b2" data-composition-id="studio-bento" data-composition-src="compositions/studio_bento.html" data-start="6.97" data-duration="3.64" data-track-index="2" data-track-kind="graphics" style="position:absolute;inset:0;z-index:5;"></div>

    <!-- ACT 3 (10.61 -> 14.21s): Everest Run Receipt Card -->
    <div id="b3" class="clip scene" data-start="10.61" data-duration="3.60" data-track-index="3">
      <div class="glow"></div>
      <div id="b3-rcpt" class="rcpt">
        <div class="r-head">
          <div style="display:flex;align-items:center;gap:12px;">{svg_crest("#F7F7F8", 30)}<span style="font-size:22px;font-weight:600;letter-spacing:-0.01em;">RUN RECEIPT · 1,000 × 5s</span></div>
          <span class="mono" style="font-size:17px;color:#6FBF8E;">● 200 OK</span>
        </div>
        <div id="rr1" class="r-row"><span>fal.ai wrapper cost</span><b class="mono" style="text-decoration:line-through;color:#8C8C92;">$2,365.00</b></div>
        <div id="rr2" class="r-row"><span>Official ByteDance API</span><b class="mono" style="text-decoration:line-through;color:#8C8C92;">$1,155.00</b></div>
        <div id="rr3" class="r-row hi"><span>Your own Dreamina setup</span><b class="mono">$217.00</b></div>
        <div id="rr4" class="r-row"><span>Net savings per 1,000 clips</span><b class="mono" style="color:#6FBF8E;">+$2,148.00 (-91%)</b></div>
        <div id="rr5" class="r-foot mono"><span>ZERO PLAYWRIGHT · ZERO CDP</span><span>$0 MIT · OR $30/MO HOSTED</span></div>
      </div>
    </div>

    <!-- ACT 4 (14.21 -> 16.40s): Look A Minimalist Avatarity Lockup -->
    <div id="b4" class="clip scene" data-start="14.21" data-duration="2.19" data-track-index="4">
      <div class="glow"></div>
      <div id="b4-in" style="display:flex;flex-direction:column;align-items:center;position:relative;z-index:2;">
        <div class="crest-box">{svg_crest("#F7F7F8", 132)}</div>
        <div style="font-size:21px;font-weight:600;letter-spacing:0.28em;color:#A3B6CB;">AVATARITY</div>
        <div class="url-a mono">avatarity.dev/Dreamina-Setup-For-Free</div>
        <div style="margin-top:18px;font-size:22px;color:#8C8C92;">Free Open Source ($0) · Or Hosted ($30/mo)</div>
      </div>
    </div>

    <hf-audio-group id="master-bus" data-fx-chain='{{"version":1,"nodes":[{{"type":"limiter","id":"lim","label":"Master Limiter","params":{{"limit":-1.5,"attack":2,"release":50,"level_out":0}}}}]}}'></hf-audio-group>
    <audio id="music" class="clip" src="assets/audio/track4_norm.mp3" data-timeline-role="music" data-audio-group="master-bus" data-start="0" data-duration="16.36" data-track-index="8" data-volume="0.98"></audio>
  </div>
  <script>
    (function () {{
      const tl = gsap.timeline({{ paused: true }});

      // Act 1: 5 competitor bars climb on pre-drop beats; 4.81s DROP slams in $0.043 Slate Blue winner!
      tl.fromTo("#bb1", {{ scaleY: 0 }}, {{ scaleY: 1, duration: 0.45, ease: "kit-outExpo" }}, 0.15);
      tl.fromTo("#bv1", {{ y: 12, opacity: 0 }}, {{ y: 0, opacity: 1, duration: 0.25, ease: "kit-out" }}, 0.30);
      tl.fromTo("#bb2", {{ scaleY: 0 }}, {{ scaleY: 1, duration: 0.45, ease: "kit-outExpo" }}, 0.95);
      tl.fromTo("#bv2", {{ y: 12, opacity: 0 }}, {{ y: 0, opacity: 1, duration: 0.25, ease: "kit-out" }}, 1.10);
      tl.fromTo("#bb3", {{ scaleY: 0 }}, {{ scaleY: 1, duration: 0.45, ease: "kit-outExpo" }}, 1.85);
      tl.fromTo("#bv3", {{ y: 12, opacity: 0 }}, {{ y: 0, opacity: 1, duration: 0.25, ease: "kit-out" }}, 2.00);
      tl.fromTo("#bb4", {{ scaleY: 0 }}, {{ scaleY: 1, duration: 0.45, ease: "kit-outExpo" }}, 2.75);
      tl.fromTo("#bv4", {{ y: 12, opacity: 0 }}, {{ y: 0, opacity: 1, duration: 0.25, ease: "kit-out" }}, 2.90);
      tl.fromTo("#bb5", {{ scaleY: 0 }}, {{ scaleY: 1, duration: 0.45, ease: "kit-outExpo" }}, 3.65);
      tl.fromTo("#bv5", {{ y: 12, opacity: 0 }}, {{ y: 0, opacity: 1, duration: 0.25, ease: "kit-out" }}, 3.80);

      // 4.81s DROP! Dim competitors & slam in Slate Blue $0.043 winner + -91% badge
      tl.fromTo(["#bb1","#bb2","#bb3","#bb4","#bb5"], {{ opacity: 1 }}, {{ opacity: 0.32, duration: 0.25, ease: "kit-out" }}, 4.81);
      tl.fromTo("#bb6", {{ scaleY: 0 }}, {{ scaleY: 1, duration: 0.35, ease: "kit-popDigit" }}, 4.81);
      tl.fromTo(["#bv6","#bw-tag","#b-sub"], {{ y: 16, opacity: 0 }}, {{ y: 0, opacity: 1, duration: 0.32, stagger: 0.06, ease: "kit-pop" }}, 4.86);

      // Act 2 (6.97s) runs inside compositions/studio_bento.html

      // Act 3 (10.61s): Receipt prints line by line on beats
      tl.fromTo("#b3-rcpt", {{ y: 28, scale: 0.96, opacity: 0 }}, {{ y: 0, scale: 1, opacity: 1, duration: 0.30, ease: "kit-out" }}, 10.61);
      tl.fromTo("#rr1", {{ y: 14, opacity: 0 }}, {{ y: 0, opacity: 1, duration: 0.24, ease: "kit-out" }}, 10.90);
      tl.fromTo("#rr2", {{ y: 14, opacity: 0 }}, {{ y: 0, opacity: 1, duration: 0.24, ease: "kit-out" }}, 11.40);
      tl.fromTo("#rr3", {{ y: 18, scale: 0.97, opacity: 0 }}, {{ y: 0, scale: 1, opacity: 1, duration: 0.30, ease: "kit-popDigit" }}, 11.95);
      tl.fromTo("#rr4", {{ y: 14, opacity: 0 }}, {{ y: 0, opacity: 1, duration: 0.24, ease: "kit-out" }}, 12.60);
      tl.fromTo("#rr5", {{ y: 12, opacity: 0 }}, {{ y: 0, opacity: 1, duration: 0.24, ease: "kit-out" }}, 13.15);

      // Act 4 (14.21s): End Lockup
      tl.fromTo("#b4-in", {{ y: 24, scale: 0.95, opacity: 0 }}, {{ y: 0, scale: 1, opacity: 1, duration: 0.38, ease: "kit-out" }}, 14.21);
      tl.to({{}}, {{ duration: 16.40 }}, 0);

      window.__timelines = window.__timelines || {{}};
      window.__timelines["main"] = tl;
    }})();
  </script>
</body>
</html>
"""
    (proj / "index.html").write_text(doc, encoding="utf-8")

    bento_doc = f"""<template>
  <style>
    {FONTS_CSS}
    #root {{ position: absolute; inset: 0; width: 100%; height: 100%; overflow: hidden; background: #08090A; color: #F7F7F8; font-family: "Inter", sans-serif; display: flex; flex-direction: column; align-items: center; justify-content: center; padding: 64px; }}
    .glow {{ position: absolute; width: 760px; height: 760px; border-radius: 50%; background: radial-gradient(circle, rgba(122,148,176,0.14) 0%, rgba(122,148,176,0) 68%); pointer-events: none; }}
    .studio-win {{ width: 930px; border-radius: 20px; background: #0F1011; border: 1px solid rgba(255,255,255,0.09); box-shadow: 0 32px 84px -20px rgba(0,0,0,0.85); overflow: hidden; position: relative; z-index: 2; }}
    .s-bar {{ height: 48px; padding: 0 20px; display: flex; align-items: center; gap: 8px; border-bottom: 1px solid rgba(255,255,255,0.08); font-size: 15px; color: #8C8C92; }}
    .s-bar i {{ width: 10px; height: 10px; border-radius: 50%; background: #232529; }}
    .vgrid {{ display: grid; grid-template-columns: 1fr 1fr; gap: 14px; padding: 20px; }}
    .vcard {{ position: relative; aspect-ratio: 16 / 10; border-radius: 12px; overflow: hidden; background: #141516; border: 1px solid rgba(255,255,255,0.08); }}
    .vcard video {{ position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover; }}
    .vtag {{ position: absolute; left: 12px; bottom: 12px; z-index: 4; padding: 5px 11px; border-radius: 7px; background: rgba(8,9,10,0.72); border: 1px solid rgba(255,255,255,0.12); font-size: 14px; font-weight: 520; color: #F7F7F8; }}
    .vok {{ position: absolute; right: 12px; top: 12px; z-index: 4; padding: 4px 10px; border-radius: 999px; background: rgba(111,191,142,0.18); border: 1px solid rgba(111,191,142,0.45); font-size: 13px; font-weight: 600; color: #6FBF8E; }}
  </style>
  <div id="root" data-composition-id="studio-bento" data-width="1080" data-height="1080" data-duration="3.64">
    <div class="glow"></div>
    <div style="font-size:44px;font-weight:510;letter-spacing:-0.025em;margin-bottom:24px;position:relative;z-index:2;">
      Same cinema output. <span style="color:#8C8C92;">91% less per second.</span>
    </div>
    <div id="b2-win" class="studio-win">
      <div class="s-bar"><i></i><i></i><i></i><span>Avatarity · Private Dreamina Queue</span><span style="margin-left:auto;color:#A3B6CB;">4 running · $0.043/s</span></div>
      <div class="vgrid">
        <div class="vcard"><video id="v1" class="clip" src="assets/video/orbital-horizon.mp4" data-start="0" data-duration="3.64" data-media-start="0.2" data-track-index="1" muted playsinline></video><div class="vtag">orbital-horizon · 720p</div><div class="vok">Ready</div></div>
        <div class="vcard"><video id="v2" class="clip" src="assets/video/jet-afterburner.mp4" data-start="0" data-duration="3.64" data-media-start="0.2" data-track-index="2" muted playsinline></video><div class="vtag">jet-afterburner · 720p</div><div class="vok">Ready</div></div>
        <div class="vcard"><video id="v3" class="clip" src="assets/video/robotic-foundry.mp4" data-start="0" data-duration="3.64" data-media-start="0.2" data-track-index="3" muted playsinline></video><div class="vtag">robotic-foundry · 720p</div><div class="vok">Ready</div></div>
        <div class="vcard"><video id="v4" class="clip" src="assets/video/turbine.mp4" data-start="0" data-duration="3.64" data-media-start="0.2" data-track-index="4" muted playsinline></video><div class="vtag">turbine-core · 720p</div><div class="vok">Ready</div></div>
      </div>
    </div>
  </div>
  <script>
    (function () {{
      const tl = gsap.timeline({{ paused: true }});
      tl.fromTo("#b2-win", {{ y: 26, scale: 0.96, opacity: 0 }}, {{ y: 0, scale: 1, opacity: 1, duration: 0.34, ease: "kit-out" }}, 0);
      tl.to({{}}, {{ duration: 3.64 }}, 0);
      window.__timelines = window.__timelines || {{}};
      window.__timelines["studio-bento"] = tl;
    }})();
  </script>
</template>
"""
    (proj / "compositions/studio_bento.html").write_text(bento_doc, encoding="utf-8")


if __name__ == "__main__":
    build_p1()
    build_p2()
    build_p3()
    build_p4()
    print("Built all 4 genuinely individual pieces cleanly inside C:\\Projekte\\marketing-video-forge\\campaigns\\dreamina-launch\\builds\\!")
