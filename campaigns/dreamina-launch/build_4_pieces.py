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

    <!-- SCENE 1 (0.00 -> 2.88s): LOOK B GALLERY WHITE — Dead-simple hook: Seedance 2.5 API $0.47/s -> SLASHED! -->
    <div id="s1" class="clip scene look-b" data-start="0" data-duration="2.88" data-track-index="1">
      <div class="eyebrow-b">Seedance 2.5 API</div>
      <div id="s1-card" class="card-b" style="width:760px;padding:58px 48px;align-items:center;gap:18px;">
        <div style="font-size:30px;font-weight:480;color:#6C6C72;letter-spacing:-0.015em;">What everyone else charges</div>
        <div style="position:relative;font-size:172px;font-weight:650;letter-spacing:-0.055em;line-height:0.95;color:#0A0A0B;">
          $0.47<span style="font-size:58px;font-weight:450;color:#6C6C72;">/s</span>
          <i id="st1" class="strike-bar" style="height:10px;border-radius:6px;"></i>
        </div>
        <div id="r2" style="font-size:24px;font-weight:500;color:#9B9BA1;">fal.ai · WaveSpeed · ByteDance</div>
      </div>
    </div>

    <!-- DROP FLASH (2.88s EXACT ARNOLD BASS DROP!) -->
    <div id="fl1" class="clip flash" data-start="2.88" data-duration="0.07" data-track-index="7"></div>

    <!-- SCENE 2 (2.88 -> 4.44s): LOOK A DARK POLARITY FLIP — GIANT $0.04/s! -->
    <div id="s2" class="clip scene look-a" data-start="2.88" data-duration="1.56" data-track-index="2">
      <div class="glow-slate"></div>
      <div id="s2-in" style="display:flex;flex-direction:column;align-items:center;position:relative;z-index:2;">
        <div class="pill-a">91% CHEAPER · SEEDANCE 2.5 API</div>
        <div class="mega-price" style="font-size:232px;">$0.04<span>/s</span></div>
      </div>
    </div>

    <!-- SCENE 3 (4.44 -> 6.00s): GIANT FREE. OPEN SOURCE VISUAL PUNCH -->
    <div id="s3" class="clip scene look-a" data-start="4.44" data-duration="1.56" data-track-index="3">
      <div class="glow-slate"></div>
      <div id="s3-win" style="display:flex;flex-direction:column;align-items:center;gap:22px;position:relative;z-index:2;">
        <div class="pill-a">MIT OPEN SOURCE</div>
        <div style="font-size:236px;font-weight:700;letter-spacing:-0.055em;line-height:0.9;color:#A3B6CB;">FREE.</div>
        <div style="font-size:34px;font-weight:480;color:#8C8C92;">Your own private API · <span style="color:#F7F7F8;">$0</span></div>
      </div>
    </div>

    <!-- SCENE 4 (6.00 -> 7.55s): ULTRA-CLEAN VISUAL PROGRESS SLAM: 1 PROMPT -> 5 MIN -> LIVE -->
    <div id="s4" class="clip scene look-a" data-start="6.00" data-duration="1.55" data-track-index="4">
      <div class="glow-slate"></div>
      <div id="s4-win" class="win-a" style="width:820px;position:relative;z-index:2;">
        <div class="win-bar"><i></i><i></i><i></i><span>Seedance 2.5 API</span><span class="live">200 OK</span></div>
        <div class="win-body" style="padding:44px 40px;gap:26px;">
          <div style="display:flex;align-items:baseline;justify-content:space-between;">
            <span style="font-size:56px;font-weight:600;letter-spacing:-0.035em;">1 Prompt</span>
            <span style="font-size:32px;font-weight:500;color:#A3B6CB;">5 min → Live</span>
          </div>
          <div class="q-track" style="height:14px;border-radius:10px;"><div id="qf1" class="q-fill" style="border-radius:10px;"></div></div>
          <div style="display:flex;justify-content:space-between;align-items:center;">
            <span class="mono" style="font-size:22px;color:#8C8C92;">Claude · Codex · AGY</span>
            <span class="q-badge" style="font-size:20px;padding:8px 18px;">● $0.043/s LIVE</span>
          </div>
        </div>
      </div>
    </div>

    <!-- SCENE 5 (7.55 -> 10.25s): AVATARITY LOOK A OFFICIAL CREST END LOCKUP -->
    <div id="s6" class="clip scene look-a" data-start="7.55" data-duration="2.70" data-track-index="6">
      <div class="glow-slate"></div>
      <div id="s6-in" style="display:flex;flex-direction:column;align-items:center;position:relative;z-index:2;">
        <div class="crest-box">{svg_crest("#F7F7F8", 136)}</div>
        <div style="font-size:22px;font-weight:600;letter-spacing:0.28em;color:#A3B6CB;">AVATARITY</div>
        <div class="url-pill mono">avatarity.dev/Dreamina-Setup-For-Free</div>
        <div style="margin-top:18px;font-size:23px;color:#8C8C92;">Free ($0) · Or Hosted ($30/mo)</div>
      </div>
    </div>

    <hf-audio-group id="master-bus" data-fx-chain='{{"version":1,"nodes":[{{"type":"limiter","id":"lim","label":"Master Limiter","params":{{"limit":-1.5,"attack":2,"release":50,"level_out":0}}}}]}}'></hf-audio-group>
    <audio id="music" class="clip" src="assets/audio/arnold_prime_norm.mp3" data-timeline-role="music" data-audio-group="master-bus" data-start="0" data-duration="10.14" data-track-index="8" data-volume="0.98"></audio>
    <audio id="sfx-drop" class="clip" src="assets/audio/impact-trailer-hit.mp3" data-audio-group="master-bus" data-start="2.88" data-duration="1.2" data-track-index="9" data-volume="0.30"></audio>
  </div>
  <script>
    (function () {{
      const tl = gsap.timeline({{ paused: true }});

      // Scene 1: Ultra-simple Look B card enters -> zooms -> slashes on beat B04/B05!
      tl.fromTo("#s1-card", {{ y: 24, scale: 0.94, opacity: 0 }}, {{ y: 0, scale: 1, opacity: 1, duration: 0.36, ease: "kit-out" }}, 0.08);
      tl.fromTo("#r2", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.25, ease: "kit-out" }}, 1.02);
      tl.fromTo("#s1-card", {{ scale: 1 }}, {{ scale: 1.07, duration: 0.90, ease: "power2.in" }}, 1.95);
      tl.fromTo("#st1", {{ scaleX: 0 }}, {{ scaleX: 1, duration: 0.28, ease: "kit-outExpo" }}, 2.41);

      // Scene 2: Exact 2.88s Arnold Drop -> Dark Polarity Flip!
      tl.fromTo("#s2-in", {{ scale: 1.24, opacity: 0 }}, {{ scale: 1, opacity: 1, duration: 0.28, ease: "kit-popDigit" }}, 2.88);
      tl.fromTo("#s2-in", {{ scale: 1.05 }}, {{ scale: 1, duration: 0.18, ease: "kit-out" }}, 3.39);
      tl.fromTo("#s2-in", {{ scale: 1.05 }}, {{ scale: 1, duration: 0.18, ease: "kit-out" }}, 3.92);

      // Scene 3 (4.44s): Giant FREE. slams on beat
      tl.fromTo("#s3-win", {{ scale: 1.22, opacity: 0 }}, {{ scale: 1, opacity: 1, duration: 0.26, ease: "kit-popDigit" }}, 4.44);
      tl.fromTo("#s3-win", {{ scale: 1.05 }}, {{ scale: 1, duration: 0.18, ease: "kit-out" }}, 4.95);
      tl.fromTo("#s3-win", {{ scale: 1.05 }}, {{ scale: 1, duration: 0.18, ease: "kit-out" }}, 5.46);

      // Scene 4 (6.00s): 1 Prompt -> 5 min progress bar slams to 100%
      tl.fromTo("#s4-win", {{ y: 26, scale: 0.95, opacity: 0 }}, {{ y: 0, scale: 1, opacity: 1, duration: 0.24, ease: "kit-out" }}, 6.00);
      tl.fromTo("#qf1", {{ scaleX: 0 }}, {{ scaleX: 1, duration: 0.72, ease: "kit-outExpo" }}, 6.12);
      tl.fromTo("#s4-win", {{ scale: 1.04 }}, {{ scale: 1, duration: 0.18, ease: "kit-out" }}, 7.04);

      // Scene 5 (7.55s): Crest End Lockup (pulses on beats 8.08, 8.59, 9.13, 9.64)
      tl.fromTo("#s6-in", {{ y: 26, scale: 0.94, opacity: 0 }}, {{ y: 0, scale: 1, opacity: 1, duration: 0.34, ease: "kit-out" }}, 7.55);
      tl.fromTo("#s6-in", {{ scale: 1.035 }}, {{ scale: 1, duration: 0.20, ease: "kit-out" }}, 8.59);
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

    <!-- ACT 1 (0.00 -> 2.04s): Unmistakable 4-word hook on Gallery White -->
    <div id="a1" class="clip scene" data-start="0" data-duration="2.04" data-track-index="1">
      <div id="a1-in" style="display:flex;flex-direction:column;align-items:center;">
        <div class="tint-pill">FREE OPEN-SOURCE API · $0</div>
        <div class="hero-b" style="font-size:96px;">Seedance 2.5 API.<br/><em>100% Free.</em></div>
      </div>
    </div>

    <!-- ACT 2 (2.04 -> 5.99s): Dead-simple 2-number price slash! -->
    <div id="a2" class="clip scene" data-start="2.04" data-duration="3.95" data-track-index="2">
      <div id="a2-card" class="card-w" style="width:820px;padding:44px 44px;gap:20px;">
        <div id="w1" class="row-w" style="padding:28px 30px;">
          <div class="l"><b style="font-size:32px;">Other APIs</b><small style="font-size:20px;">fal.ai · WaveSpeed · ByteDance</small></div>
          <div class="p" style="font-size:66px;">$0.47/s<i id="ws1" class="st-line" style="height:6px;"></i></div>
        </div>
        <div id="w4" class="row-w win" style="padding:32px 30px;">
          <div class="l"><b style="font-size:34px;">Your Own API</b><small style="font-size:21px;color:#4F6782;font-weight:520;">91% cheaper · MIT Free</small></div>
          <div class="p" style="font-size:78px;">$0.04/s</div>
        </div>
      </div>
    </div>

    <!-- ACT 3 (5.99 -> 11.94s): Ultra-clean visual Claude Code API demo (minimal text!) -->
    <div id="a3" class="clip scene" data-start="5.99" data-duration="5.95" data-track-index="3">
      <div style="font-size:48px;font-weight:360;letter-spacing:-0.025em;margin-bottom:28px;text-align:center;">
        Your own API. <span style="color:#9B9BA1;">1 prompt.</span>
      </div>
      <div id="a3-win" class="mac-win" style="width:860px;">
        <div class="mac-bar">
          <div class="dots"><i></i><i></i><i></i></div>
          <div class="mac-ttl"><img src="assets/logos/claude.svg" width="18" height="18" alt="" /> Claude Code · Codex · AGY</div>
        </div>
        <div class="term-body" style="padding:34px 36px;gap:22px;">
          <div id="cc-prompt" class="t-prompt mono" style="font-size:24px;padding:20px 24px;"></div>
          <div id="cc-s1" class="t-step" style="font-size:23px;"><span class="t-chk">✓</span><span class="mono" style="color:#4F6782;font-weight:600;">POST /v1/video</span><span style="color:#6C6C72;">→ Private API live in 5 min</span></div>
          <div id="cc-resp" class="t-resp mono" style="padding:24px 26px;font-size:24px;flex-direction:row;align-items:center;justify-content:space-between;">
            <span class="ok-tag" style="font-size:24px;">● 200 OK · API LIVE</span>
            <span style="font-weight:700;color:#4F6782;">$0.043 / sec</span>
          </div>
        </div>
      </div>
    </div>

    <!-- ACT 4 (11.94 -> 14.42s): GIANT FREE ($0) VISUAL SLAM -->
    <div id="a4" class="clip scene" data-start="11.94" data-duration="2.48" data-track-index="4">
      <div id="pc1" class="pc-b hi" style="width:760px;padding:54px 48px;align-items:center;text-align:center;gap:14px;">
        <div class="tint-pill" style="font-size:22px;">MIT OPEN SOURCE</div>
        <div class="num" style="font-size:196px;font-weight:650;margin:8px 0;color:#4F6782;">FREE</div>
        <div style="font-size:28px;color:#0A0A0B;font-weight:500;">$0 self-hosted · <span style="color:#6C6C72;">or $30/mo hosted 24/7</span></div>
      </div>
    </div>

    <!-- ACT 5 (14.42 -> 17.45s): Look B Clean Gallery-White Avatarity Lockup -->
    <div id="a5" class="clip scene" data-start="14.42" data-duration="3.03" data-track-index="5">
      <div id="a5-in" style="display:flex;flex-direction:column;align-items:center;">
        <div class="crest-w">{svg_crest("#0A0A0B", 132)}</div>
        <div style="font-size:22px;font-weight:600;letter-spacing:0.28em;color:#4F6782;">AVATARITY</div>
        <div class="url-w mono">avatarity.dev/Dreamina-Setup-For-Free</div>
        <div style="margin-top:18px;font-size:23px;color:#6C6C72;">Free ($0) · Or Hosted ($30/mo)</div>
      </div>
    </div>

    <hf-audio-group id="master-bus" data-fx-chain='{{"version":1,"nodes":[{{"type":"limiter","id":"lim","label":"Master Limiter","params":{{"limit":-1.5,"attack":2,"release":50,"level_out":0}}}}]}}'></hf-audio-group>
    <audio id="music" class="clip" src="assets/audio/track1_norm.mp3" data-timeline-role="music" data-audio-group="master-bus" data-start="0" data-duration="17.40" data-track-index="8" data-volume="0.98"></audio>
  </div>
  <script>
    (function () {{
      const tl = gsap.timeline({{ paused: true }});

      // Act 1 (0.00 - 2.04s)
      tl.fromTo("#a1-in", {{ y: 24, opacity: 0 }}, {{ y: 0, opacity: 1, duration: 0.42, ease: "kit-out" }}, 0.05);

      // Act 2 (2.04 - 5.99s): 2 numbers only — others $0.47/s -> struck -> Yours $0.04/s!
      tl.fromTo("#w1", {{ y: 20, opacity: 0 }}, {{ y: 0, opacity: 1, duration: 0.30, ease: "kit-out" }}, 2.04);
      tl.fromTo("#ws1", {{ scaleX: 0 }}, {{ scaleX: 1, duration: 0.30, ease: "kit-outExpo" }}, 3.55);
      tl.fromTo("#w4", {{ y: 26, scale: 0.95, opacity: 0 }}, {{ y: 0, scale: 1, opacity: 1, duration: 0.38, ease: "kit-popDigit" }}, 4.02);

      // Act 3 (5.99 - 11.94s): Minimal visual Claude Code API build
      tl.fromTo("#a3-win", {{ y: 30, scale: 0.96, opacity: 0 }}, {{ y: 0, scale: 1, opacity: 1, duration: 0.36, ease: "kit-out" }}, 5.99);
      const ccP = document.getElementById("cc-prompt");
      const cmd = "> Set up my free Seedance 2.5 API";
      const tw = {{ p: 0 }};
      tl.fromTo(tw, {{ p: 0 }}, {{
        p: 1, duration: 1.40, ease: "none", immediateRender: false,
        onUpdate: () => {{ ccP.textContent = cmd.slice(0, Math.round(tw.p * cmd.length)) + (tw.p < 1 ? "▌" : ""); }}
      }}, 6.30);
      tl.fromTo("#cc-s1", {{ y: 16, opacity: 0 }}, {{ y: 0, opacity: 1, duration: 0.30, ease: "kit-out" }}, 8.20);
      tl.fromTo("#cc-resp", {{ y: 20, scale: 0.96, opacity: 0 }}, {{ y: 0, scale: 1, opacity: 1, duration: 0.36, ease: "kit-pop" }}, 9.96);

      // Act 4 (11.94 - 14.42s): Giant FREE pop
      tl.fromTo("#pc1", {{ scale: 1.14, opacity: 0 }}, {{ scale: 1, opacity: 1, duration: 0.34, ease: "kit-popDigit" }}, 11.94);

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

    <!-- 0.00 -> 1.49s: Crystal-clear hook over 3D Turbine -->
    <div id="c1" class="clip ov" data-start="0.00" data-duration="1.49" data-track-index="2" style="justify-content:flex-end;padding-bottom:96px;">
      <div id="c1-in" style="display:flex;flex-direction:column;align-items:center;gap:12px;">
        <div class="title" style="font-size:66px;">LOOKING FOR <em>CHEAP SEEDANCE?</em></div>
      </div>
    </div>

    <!-- 1.49 -> 2.82s: Instant clarity right before drop -->
    <div id="c2" class="clip ov" data-start="1.49" data-duration="1.33" data-track-index="3" style="justify-content:flex-end;padding-bottom:96px;">
      <div id="c2-in" style="display:flex;flex-direction:column;align-items:center;gap:12px;">
        <div class="title" style="font-size:68px;">WE MADE THE API <em>FREE.</em></div>
      </div>
    </div>

    <!-- 2.88 -> 4.95s: Drop over 3D 81% Mosaic Wall -->
    <div id="c3" class="clip ov" data-start="2.88" data-duration="2.07" data-track-index="4" style="justify-content:flex-end;padding-bottom:84px;">
      <div id="c3-in" style="display:flex;flex-direction:column;align-items:center;gap:10px;">
        <div class="kicker" style="background:rgba(34,48,63,0.92);border-color:#7A94B0;color:#F7F7F8;">$0.04/S SEEDANCE 2.5 API</div>
      </div>
    </div>

    <!-- 4.95 -> 7.04s: Second Wave over 3D .043 Mosaic Wall -->
    <div id="c4" class="clip ov" data-start="4.95" data-duration="2.09" data-track-index="5" style="justify-content:flex-end;padding-bottom:84px;">
      <div id="c4-in" style="display:flex;flex-direction:column;align-items:center;gap:10px;">
        <div class="kicker" style="background:rgba(34,48,63,0.92);border-color:#7A94B0;color:#F7F7F8;">100% FREE OPEN SOURCE · $0</div>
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
# PIECE 4: 04_avatarity_roast_to_godmode.mp4 (16.40s · Track 4 117.45 BPM)
# ACT 1 (0.00-4.81s): Clowning on the competition (fal.ai, WaveSpeed, Higgsfield, Official)
# ACT 2 (4.81-6.34s): White flash -> Humble superior Avatarity Look A entry over orbital Earth ($0.043/s)
# ACT 3 (6.34-14.21s): 15-shot EVERY-BEAT wild cinema imagery blitz (1 brand-new high-aura clip per beat!)
# ACT 4 (14.21-16.40s): Official 3D Brushed Steel Interlocking Avatarity Crest lockup!
# ==============================================================================
def build_p4():
    proj = BUILDS / "p4"
    vids = (
        "cubicle.mp4", "cash.mp4", "chains.mp4", "press.mp4",
        "orbital-horizon.mp4", "jet-afterburner.mp4", "f1-sparks.mp4", "fusion-core.mp4",
        "robotic-foundry.mp4", "bullet-train.mp4", "cyber-metropolis.mp4", "gold-foundry.mp4",
        "turbine.mp4", "diamond-prism.mp4", "datacenter.mp4", "eagle.mp4",
        "switchback.mp4", "hourglass.mp4", "dawn-mist.mp4", "wall16.mp4",
    )
    stage_common(proj, need_3d=True, videos=vids)
    shutil.copy2(CAMP / "assets/audio/track4_norm.mp3", proj / "assets/audio/track4_norm.mp3")
    shutil.copy2(CAMP / "assets/audio/impact-trailer-hit.mp3", proj / "assets/audio/impact-trailer-hit.mp3")

    B = json.loads((CAMP / "assets/audio/track4.json").read_text())["beats"]
    t_end = B[26]  # 14.211s exact lock beat!

    # Build blitz.html (0.00 -> 14.211s)
    shots_html, js_lines = [], []
    n = 0
    def add_shot(clip, a, b, off=1.2, bri=0.72, desat=False):
        nonlocal n
        n += 1
        flt = f"brightness({bri:.2f}) saturate(0.22) contrast(1.15)" if desat else f"brightness({bri:.2f}) contrast(1.06)"
        shots_html.append(
            f'<div class="shot" style="z-index:{10 + n}"><div class="p" id="p{n}">'
            f'<video id="v{n}" class="clip" src="assets/video/{clip}" '
            f'data-start="{a:.4f}" data-duration="{b - a:.4f}" data-media-start="{off:.2f}" '
            f'data-track-index="{n % 2}" style="filter:{flt};" muted playsinline></video></div></div>'
        )
        js_lines.append(f'kick("p{n}", {a:.4f});')

    def add_text(a, b, inner, slam=True, cls="t sh"):
        nonlocal n
        n += 1
        shots_html.append(
            f'<div id="t{n}" class="clip {cls}" data-start="{a:.4f}" data-duration="{b - a:.4f}" data-track-index="4">'
            f'<div id="ti{n}">{inner}</div></div>'
        )
        if slam:
            js_lines.append(f'slam("ti{n}", {a:.4f});')

    def add_badge(a, b, label, is_slate=False):
        nonlocal n
        n += 1
        ic = svg_crest("#F7F7F8", 22) if is_slate else '<i class="dot-bad"></i>'
        cls = "badge-tl badge-slate" if is_slate else "badge-tl"
        shots_html.append(
            f'<div id="bd{n}" class="clip {cls}" data-start="{a:.4f}" data-duration="{b - a:.4f}" data-track-index="5">'
            f'{ic}<span>{label}</span></div>'
        )

    def add_flash(a, dur=0.067, color="#F7F7F8"):
        nonlocal n
        n += 1
        shots_html.append(
            f'<div id="fl{n}" class="clip flash" data-start="{a:.4f}" data-duration="{dur:.4f}" '
            f'data-track-index="6" style="background:{color};"></div>'
        )

    # ACT 1 (0.00 -> 4.74s): CLOWNING ON THE COMPETITION (bleak, desaturated, deadpan roast cards)
    roasts = [
        ("cubicle.mp4", 0.000, B[1], 0.15, "fal.ai", "$0.473/s", "11× WRAPPER MARKUP", "Paying $2,365 for 1,000 clips."),
        ("cash.mp4",    B[1],  B[3], 0.15, "WaveSpeed AI", "$0.360/s", "TRIPLE THE BILL", "Same model. Pure margin tax."),
        ("chains.mp4",  B[3],  B[5], 0.15, "Higgsfield", "$0.265/s", "CREDIT TRAP", "Locked inside monthly tiers."),
        ("press.mp4",   B[5],  B[8] - 0.067, 0.15, "Official ByteDance", "$0.231/s", "STILL 5.3× TOO MUCH", "$1,155 per 1k clips. Hard pass."),
    ]
    for clip, a, b, off, vendor, price, stamp, roast_line in roasts:
        add_shot(clip, a, b, off=off, bri=0.40, desat=True)
        add_badge(a, b, vendor, is_slate=False)
        add_text(
            a, b,
            f'<div class="roast-pill">{stamp}</div>'
            f'<b style="font-size:154px;color:#F7F7F8;">{price}</b>'
            f'<div class="roast-sub">{roast_line}</div>'
        )
    # 2-frame pitch black stop right before drop!
    add_flash(B[8] - 0.067, 0.067, "#000000")

    # ACT 2 (B08=4.807 -> B11=6.339s): WHITE FLASH -> HUMBLE SUPERIOR AVATARITY ENTRY OVER EARTH FROM ORBIT!
    add_flash(B[8], 0.067, "#F7F7F8")
    add_badge(B[8], t_end, "Avatarity · Your own Dreamina API", is_slate=True)
    add_shot("orbital-horizon.mp4", B[8], B[11], off=0.60, bri=0.58)
    add_text(
        B[8], B[11],
        '<div class="humble-card">'
        '<div class="h-eye">Meanwhile, quietly:</div>'
        '<div class="h-num">$0.043<span>/ sec</span></div>'
        '<div class="h-sub">We open sourced it. Copy one prompt.</div>'
        '<div class="h-pill">-81% vs Official · -91% vs fal.ai · MIT $0</div>'
        '</div>'
    )

    # ACT 3 (B11=6.339 -> B26=14.211s): 15-SHOT EVERY-BEAT WILD CINEMA IMAGERY BLITZ!
    wild_blitz = [
        ("jet-afterburner.mp4", 11, 12, 1.2, '<b style="font-size:218px;color:#A3B6CB;">-91%</b><b style="font-size:66px;">VS FAL.AI</b>', True, "t sh"),
        ("f1-sparks.mp4",       12, 13, 1.0, '<b style="font-size:218px;color:#F7F7F8;">-81%</b><b style="font-size:66px;color:#A3B6CB;">VS OFFICIAL</b>', False, "t diff"),
        ("fusion-core.mp4",     13, 14, 1.2, '<b style="font-size:146px;">NATIVE</b><b style="font-size:94px;color:#A3B6CB;">WEBMSSDK</b>', False, "t sh"),
        ("robotic-foundry.mp4", 14, 15, 1.4, '<b style="font-size:184px;">ZERO</b><b style="font-size:92px;color:#A3B6CB;">PLAYWRIGHT</b>', False, "t sh"),
        ("bullet-train.mp4",    15, 16, 1.2, '<b style="font-size:192px;color:#A3B6CB;">5 MIN</b><b style="font-size:68px;">TO LIVE API</b>', True, "t sh"),
        ("cyber-metropolis.mp4",16, 17, 1.4, '<b style="font-size:138px;">1 PROMPT</b><div class="slate-cta">Claude · Codex · AGY</div>', False, "t sh"),
        ("gold-foundry.mp4",    17, 18, 1.2, '<b style="font-size:214px;color:#F7F7F8;">$217</b><b style="font-size:58px;color:#A3B6CB;">PER 1,000 CLIPS</b>', False, "t sh"),
        ("turbine.mp4",         18, 19, 1.2, '<b style="font-size:148px;">ZERO CDP</b><b style="font-size:56px;color:#A3B6CB;">NO BROWSER HACKS</b>', False, "t sh"),
        ("diamond-prism.mp4",   19, 20, 1.2, '<b style="font-size:208px;color:#A3B6CB;">100%</b><b style="font-size:96px;">PRIVATE</b>', True, "t sh"),
        ("datacenter.mp4",      20, 21, 1.2, '<b style="font-size:168px;color:#A3B6CB;">200 OK</b><div class="ok-pill">● DIRECT ENDPOINT</div>', False, "t sh"),
        ("eagle.mp4",           21, 22, 1.2, '<b style="font-size:118px;color:#F7F7F8;">SAVE $2,148</b><b style="font-size:56px;color:#A3B6CB;">EVERY 1K VIDEOS</b>', False, "t sh"),
        ("switchback.mp4",      22, 23, 1.2, '<b style="font-size:198px;">720P</b><b style="font-size:70px;color:#A3B6CB;">SEEDANCE 2.5</b>', False, "t diff"),
        ("hourglass.mp4",       23, 24, 1.2, '<b style="font-size:232px;color:#A3B6CB;">$0</b><div class="slate-cta">MIT OPEN SOURCE</div>', True, "t sh"),
        ("dawn-mist.mp4",       24, 25, 1.2, '<b style="font-size:154px;">$30/MO</b><div class="slate-cta">OR HOSTED 24/7</div>', False, "t sh"),
        ("wall16.mp4",          25, 26, 0.2, '<b style="font-size:132px;letter-spacing:0.06em;">AVATARITY</b><b style="font-size:54px;color:#A3B6CB;">NO WRAPPERS.</b>', False, "t sh"),
    ]
    for clip, bi, bj, off, inner, do_flash, cls in wild_blitz:
        a, b = B[bi], B[bj]
        if do_flash:
            add_flash(a, 0.067, "#F7F7F8")
        add_shot(clip, a, b, off=off, bri=0.76 if clip != "wall16.mp4" else 0.56)
        add_text(a, b, inner, slam=True, cls=cls)

    blitz_doc = f"""<template>
  <style>
    {FONTS_CSS}
    #root {{ position: absolute; inset: 0; width: 100%; height: 100%; overflow: hidden; background: #08090A; color: #F7F7F8; font-family: "Inter", sans-serif; font-variant-numeric: tabular-nums; }}
    .stage, .shot, .p {{ position: absolute; inset: 0; }}
    .shot video {{ position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover; }}
    .vig {{ position: absolute; inset: 0; z-index: 450; pointer-events: none; background: radial-gradient(circle at center, rgba(8,9,10,0.06) 36%, rgba(8,9,10,0.78) 100%); }}
    .flash {{ position: absolute; inset: 0; z-index: 900; pointer-events: none; }}
    .t {{ position: absolute; inset: 0; display: flex; flex-direction: column; align-items: center; justify-content: center; padding: 72px; z-index: 500; text-align: center; }}
    .t.diff {{ mix-blend-mode: difference; }}
    .t > div {{ display: flex; flex-direction: column; align-items: center; gap: 14px; }}
    .t b {{ display: block; font-weight: 800; letter-spacing: -0.048em; line-height: 0.94; }}
    .t.sh b {{ text-shadow: 0 14px 56px rgba(0,0,0,0.94), 0 2px 16px rgba(0,0,0,0.88); }}
    .badge-tl {{
      position: absolute; top: 52px; left: 52px; z-index: 640;
      display: inline-flex; align-items: center; gap: 12px;
      padding: 13px 22px; border-radius: 11px;
      background: rgba(15,16,17,0.92); border: 1.5px solid rgba(255,255,255,0.12);
      font-size: 22px; font-weight: 600; color: #8C8C92;
    }}
    .badge-slate {{ background: rgba(34,48,63,0.94); border-color: #7A94B0; color: #F7F7F8; box-shadow: 0 14px 36px rgba(0,0,0,0.65); }}
    .dot-bad {{ width: 10px; height: 10px; border-radius: 50%; background: #6C6C72; }}
    .roast-pill {{
      padding: 10px 22px; border-radius: 999px; background: rgba(15,16,17,0.92);
      border: 1.5px solid rgba(255,255,255,0.16); color: #D2D2D5;
      font-size: 21px; font-weight: 700; letter-spacing: 0.06em;
    }}
    .roast-sub {{ font-size: 30px; font-weight: 500; color: #8C8C92; letter-spacing: -0.015em; text-shadow: 0 6px 24px rgba(0,0,0,0.95); }}
    .humble-card {{
      width: 840px; padding: 42px 46px; border-radius: 22px;
      background: rgba(15,16,17,0.88); border: 1.5px solid rgba(122,148,176,0.65);
      box-shadow: 0 32px 84px -16px rgba(0,0,0,0.92);
      display: flex; flex-direction: column; align-items: center; gap: 14px;
    }}
    .h-eye {{ font-size: 26px; font-weight: 500; color: #A3B6CB; letter-spacing: -0.01em; }}
    .h-num {{ font-size: 148px; font-weight: 700; letter-spacing: -0.055em; line-height: 0.92; color: #F7F7F8; display: flex; align-items: baseline; gap: 10px; }}
    .h-num span {{ font-size: 46px; font-weight: 450; color: #A3B6CB; }}
    .h-sub {{ font-size: 30px; font-weight: 480; color: #D2D2D5; letter-spacing: -0.015em; margin-top: 4px; }}
    .h-pill {{
      margin-top: 8px; padding: 10px 24px; border-radius: 999px;
      background: rgba(34,48,63,0.92); border: 1px solid #7A94B0; color: #C3D0DE;
      font-size: 21px; font-weight: 600;
    }}
    .slate-cta {{
      padding: 15px 32px; border-radius: 12px; background: #7A94B0; color: #08090A;
      font-size: 27px; font-weight: 700; letter-spacing: -0.015em;
      box-shadow: 0 18px 46px rgba(0,0,0,0.75);
    }}
    .ok-pill {{
      padding: 12px 26px; border-radius: 999px; background: rgba(15,16,17,0.92);
      border: 1.5px solid #6FBF8E; color: #6FBF8E; font-family: "GeistMono", monospace;
      font-size: 24px; font-weight: 600;
    }}
  </style>
  <div id="root" data-composition-id="blitz" data-width="1080" data-height="1080" data-duration="{t_end:.4f}">
    <div class="stage" data-layout-allow-overflow="" data-layout-allow-overlap="">
      {chr(10).join(shots_html)}
      <div class="vig"></div>
    </div>
  </div>
  <script>
    (function () {{
      const $ = (id) => document.getElementById(id);
      const tl = gsap.timeline({{ paused: true }});
      const kick = (id, t) => tl.fromTo($(id), {{ scale: 1.13 }}, {{ scale: 1, duration: 0.18, ease: "power3.out" }}, t);
      const slam = (id, t) => tl.fromTo($(id), {{ scale: 1.42 }}, {{ scale: 1, duration: 0.11, ease: "power4.out" }}, t);
      {chr(10).join("      " + l for l in js_lines)}
      tl.to({{}}, {{ duration: {t_end:.4f} }}, 0);
      window.__timelines = window.__timelines || {{}};
      window.__timelines["blitz"] = tl;
    }})();
  </script>
</template>
"""
    (proj / "compositions/blitz.html").write_text(blitz_doc, encoding="utf-8")

    # ACT 4 (14.211 -> 16.40s): Official 3D Brushed Steel Avatarity Crest End Lockup (local-time synced!)
    end_dur = 16.40 - t_end
    local_beats = [round(b - t_end, 3) for b in B if b >= t_end]
    end3d_doc = f"""<template>
  <style>
    {FONTS_CSS}
    #root {{ position: absolute; inset: 0; width: 100%; height: 100%; overflow: hidden; background: #08090A; font-family: "Inter", sans-serif; color: #F7F7F8; }}
    #gl4 {{ position: absolute; inset: 0; width: 100%; height: 100%; z-index: 1; }}
    .scrim {{ position: absolute; left: 0; right: 0; bottom: 0; height: 420px; z-index: 9; pointer-events: none; background: linear-gradient(to top, rgba(8,9,10,0.95) 0%, rgba(8,9,10,0.68) 54%, rgba(8,9,10,0) 100%); }}
    .end-bot {{ position: absolute; left: 56px; right: 56px; bottom: 86px; z-index: 10; display: flex; flex-direction: column; align-items: center; gap: 18px; }}
    .brand {{ font-size: 21px; font-weight: 600; letter-spacing: 0.28em; color: #A3B6CB; }}
    .url {{ padding: 18px 34px; border-radius: 12px; background: rgba(15,16,17,0.96); border: 1.5px solid #7A94B0; font-family: "GeistMono", monospace; font-size: 31px; font-weight: 500; color: #F7F7F8; white-space: nowrap; box-shadow: 0 18px 50px rgba(0,0,0,0.85); }}
    .sub {{ font-size: 22px; font-weight: 500; color: #C3D0DE; }}
  </style>
  <div id="root" data-composition-id="end3d" data-width="1080" data-height="1080" data-duration="{end_dur:.4f}">
    <div id="gl4" data-layout-allow-overflow="true"></div>
    <div class="scrim"></div>
    <div id="e4-in" class="end-bot">
      <div class="brand">AVATARITY</div>
      <div class="url">avatarity.dev/Dreamina-Setup-For-Free</div>
      <div class="sub">Free Open Source ($0) · Or Hosted ($30/mo)</div>
    </div>
  </div>
  <script>
    (function () {{
      "use strict";
      const E = window.AVEPIC;
      const COMP_START = {t_end:.4f};
      const DUR = {end_dur:.4f};
      const BEATS = {json.dumps(local_beats)};
      const S = E.buildEpicWorlds(document.getElementById("gl4"));
      const {{ camera, finish, bloom }} = S;

      function renderAt(t) {{
        t = Math.max(0, Math.min(DUR, t));
        const kick = E.pulse(t, BEATS, 0.16);
        finish.uniforms.uFlash.value = t < 0.15 ? 0.52 * Math.exp(-t / 0.04) : 0;
        finish.uniforms.uAberr.value = 0.0012 + 0.005 * kick;
        bloom.strength = 0.15 + 0.08 * kick;

        S.w1Group.visible = false;
        S.w3Group.visible = false;
        S.w2Group.visible = true;
        S.updateMosaic(t, {{ startT: -2.0, wallT: -1.0, flipT: -1.0, lockT: 0.0, maskA: "maskCrest", maskB: "maskCrest", beats: BEATS, dimOnLock: 0.22 }});

        const lp = E.outExpo(E.lin(t, 0, 0.52));
        camera.position.set(0, 0, E.mix(17.2, 11.4, lp));
        camera.lookAt(0, 0, 0);
        camera.fov = 38;
        S.setEndCrest(t, 0.0, BEATS);
        camera.updateProjectionMatrix();
        S.render(t);
      }}

      const tl = gsap.timeline({{ paused: true }});
      const clock = {{ t: 0 }};
      tl.fromTo(clock, {{ t: 0 }}, {{ t: DUR, duration: DUR, ease: "none", immediateRender: false, onUpdate: () => renderAt(clock.t) }}, 0);
      tl.fromTo("#e4-in", {{ y: 28, opacity: 0 }}, {{ y: 0, opacity: 1, duration: 0.36, ease: "power3.out" }}, 0.06);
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
    (proj / "compositions/end3d.html").write_text(end3d_doc, encoding="utf-8")

    root_doc = f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=1080, height=1080" />
  <title>04 — Competition Roast to Humble Superior Avatarity Blitz</title>
  <script src="assets/lib/gsap.min.js"></script>
  <script src="assets/lib/three-bundle.js"></script>
  <script src="assets/lib/dreamina-mosaic.js"></script>
  <script src="assets/lib/epic-world-engine.js"></script>
  <style>
    * {{ margin: 0; padding: 0; box-sizing: border-box; }}
    html, body, #root {{ width: 1080px; height: 1080px; overflow: hidden; background: #08090A; position: relative; }}
  </style>
</head>
<body>
  <div id="root" data-composition-id="main" data-start="0" data-duration="16.40" data-fps="30" data-width="1080" data-height="1080">
    <div id="blitz" data-composition-id="blitz" data-composition-src="compositions/blitz.html" data-start="0" data-duration="{t_end:.4f}" data-track-index="1" data-track-kind="graphics" style="position:absolute;inset:0;z-index:1;"></div>
    <div id="end3d" data-composition-id="end3d" data-composition-src="compositions/end3d.html" data-start="{t_end:.4f}" data-duration="{end_dur:.4f}" data-track-index="2" data-track-kind="graphics" style="position:absolute;inset:0;z-index:2;"></div>
    <hf-audio-group id="master-bus" data-fx-chain='{{"version":1,"nodes":[{{"type":"limiter","id":"lim","label":"Master Limiter","params":{{"limit":-1.5,"attack":2,"release":50,"level_out":0}}}}]}}'></hf-audio-group>
    <audio id="music" class="clip" src="assets/audio/track4_norm.mp3" data-timeline-role="music" data-audio-group="master-bus" data-start="0" data-duration="16.36" data-track-index="8" data-volume="0.98"></audio>
    <audio id="sfx-drop" class="clip" src="assets/audio/impact-trailer-hit.mp3" data-audio-group="master-bus" data-start="{t_end:.4f}" data-duration="1.2" data-track-index="9" data-volume="0.30"></audio>
  </div>
  <script>
    (function () {{
      const tl = gsap.timeline({{ paused: true }});
      tl.to({{}}, {{ duration: 16.40 }}, 0);
      window.__timelines = window.__timelines || {{}};
      window.__timelines["main"] = tl;
    }})();
  </script>
</body>
</html>
"""
    (proj / "index.html").write_text(root_doc, encoding="utf-8")


if __name__ == "__main__":
    build_p1()
    build_p2()
    build_p3()
    build_p4()
    print("Built all 4 genuinely individual pieces cleanly inside C:\\Projekte\\marketing-video-forge\\campaigns\\dreamina-launch\\builds\\!")
