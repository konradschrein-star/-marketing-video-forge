"""Build 4 TRUE Viral X + TikTok Edits inside marketing-video-forge (v3 — Proper Edit Craft).

Every edit features:
  - Exact sub-frame measured bass-kick onset sync (NOT guessed BPM!)
  - Real TikTok/X camera physics: directional whip-pans, velocity zoom-throughs, bass-hit shake, exposure flashes
  - Native HyperFrames speed-ramps (0.45x slow-mo build -> 1.8x-2.4x post-drop velocity)
  - Studio Frontier Sound SFX mix (risers, whip-swishes, record scratch, glass shatter, sub punch)
  - Real high-aura footage (F-22, SpaceX Starship catch, Trinity fireball, Nvidia datacenter, US Mint printer, Empire Veo)
  - Real 2x retina captures of live avatarity.dev/Dreamina-Setup-For-Free + physical swinging mechanical price tag + Official 3D Avatarity Crest
  - Strict Avatarity UI 2 Slate Blue (#7A94B0 / #A3B6CB / #4F6782 / #22303F) + Neutral Obsidian (#08090A)

Outputs:
  e1 -> 01_arnold_prime_velocity_edit.mp4       (10.14s · Arnold Prime · Exact 2.833s drop + 14 kick cuts)
  e2 -> 02_physical_price_tag_drop.mp4          (10.14s · Arnold Prime · Swinging physical hang-tag + odometer + 3D live site pan)
  e3 -> 03_gangstas_paradise_empire_edit.mp4    (24.00s · Gangsta's Paradise Slowed · Slow-mo dark empire + 5 surgical bass slams + 3D Turbine)
  e4 -> 04_175bpm_roast_to_godmode_edit.mp4     (16.32s · Track 4 Nightcore · TRUE 175 BPM 0.343s kick grid · Roast -> Humble Superior -> Wild Blitz)
"""
import json, shutil
from pathlib import Path

REPO = Path(r"C:\Projekte\marketing-video-forge")
CAMP = REPO / "campaigns/dreamina-launch"
BUILDS = CAMP / "builds_v3"
BRAND = json.loads((REPO / "brands/avatarity/brand.json").read_text(encoding="utf-8"))
OFFICIAL_PATHS = BRAND["logo"]["paths"]
SFX_DIR = REPO / "tools/sfx"

FONTS_CSS = """
@font-face { font-family: "Inter"; src: url("assets/fonts/Inter.woff2") format("woff2"); font-weight: 100 900; font-display: block; }
@font-face { font-family: "GeistMono"; src: url("assets/fonts/GeistMono.woff2") format("woff2"); font-weight: 100 900; font-display: block; }
"""

def svg_crest(fill="#F7F7F8", size=48):
    paths = "".join(f'<path d="{d}" fill="{fill}"/>' for d in OFFICIAL_PATHS)
    return f'<svg width="{size}" height="{size}" viewBox="0 0 512 512" fill="none">{paths}</svg>'

def stage_project(proj: Path, videos=(), audio=(), sfx=(), imgs=(), need_3d=False):
    if proj.exists():
        shutil.rmtree(proj)
    for sub in ["assets/fonts", "assets/lib", "assets/audio", "assets/sfx", "assets/video", "assets/img", "assets/img3d", "compositions"]:
        (proj / sub).mkdir(parents=True, exist_ok=True)
    for fn in ["Inter.woff2", "GeistMono.woff2"]:
        shutil.copy2(REPO / "brands/avatarity/fonts" / fn, proj / "assets/fonts" / fn)
    shutil.copy2(REPO / "components/everestchris/gsap.min.js", proj / "assets/lib/gsap.min.js")
    shutil.copy2(REPO / "components/everestchris/shared/kit/motion/motion.js", proj / "assets/lib/motion.js")
    for vf in videos:
        shutil.copy2(CAMP / "assets/video" / vf, proj / "assets/video" / vf)
    for af in audio:
        shutil.copy2(CAMP / "assets/audio" / af, proj / "assets/audio" / af)
    for sf in sfx:
        shutil.copy2(SFX_DIR / sf, proj / "assets/sfx" / sf)
    for im in imgs:
        shutil.copy2(CAMP / "assets/site_captures" / im, proj / "assets/img" / im)
    if need_3d:
        for fn in ["three-bundle.js", "dreamina-mosaic.js", "epic-world-engine.js"]:
            shutil.copy2(REPO / "subformats/cinema-3d-launch" / fn, proj / "assets/lib" / fn)
        for fn in ["atlas.jpg", "veo_hero_atlas.jpg"]:
            shutil.copy2(CAMP / "assets/img3d" / fn, proj / "assets/img3d" / fn)

def write_end3d(proj: Path, comp_start: float, dur: float, local_beats: list[float], use_turbine_intro=False, lock_offset=0.0):
    """Official 3D Brushed Steel Avatarity Crest End Lockup (composition-local time synced)."""
    doc = f"""<template>
  <style>
    {FONTS_CSS}
    #root {{ position: absolute; inset: 0; width: 100%; height: 100%; overflow: hidden; background: #08090A; font-family: "Inter", sans-serif; color: #F7F7F8; }}
    #gl-end {{ position: absolute; inset: 0; width: 100%; height: 100%; z-index: 1; }}
    .scrim {{ position: absolute; left: 0; right: 0; bottom: 0; height: 430px; z-index: 9; pointer-events: none; background: linear-gradient(to top, rgba(8,9,10,0.96) 0%, rgba(8,9,10,0.72) 55%, rgba(8,9,10,0) 100%); }}
    .end-bot {{ position: absolute; left: 56px; right: 56px; bottom: 84px; z-index: 10; display: flex; flex-direction: column; align-items: center; gap: 16px; }}
    .brand {{ font-size: 21px; font-weight: 600; letter-spacing: 0.28em; color: #A3B6CB; }}
    .url {{ padding: 18px 34px; border-radius: 12px; background: rgba(15,16,17,0.96); border: 1.5px solid #7A94B0; font-family: "GeistMono", monospace; font-size: 31px; font-weight: 500; color: #F7F7F8; white-space: nowrap; box-shadow: 0 20px 54px rgba(0,0,0,0.88); }}
    .sub {{ font-size: 22px; font-weight: 500; color: #C3D0DE; }}
  </style>
  <div id="root" data-composition-id="end3d" data-width="1080" data-height="1080" data-duration="{dur:.4f}">
    <div id="gl-end" data-layout-allow-overflow="true"></div>
    <div id="end-lock" class="clip" data-start="{lock_offset:.4f}" data-duration="{max(0.4, dur - lock_offset):.4f}" style="position:absolute;inset:0;z-index:10;">
      <div class="scrim"></div>
      <div id="end-in" class="end-bot">
        <div class="brand">AVATARITY</div>
        <div class="url">avatarity.dev/Dreamina-Setup-For-Free</div>
        <div class="sub">Free Open Source ($0) · Or Hosted ($30/mo)</div>
      </div>
    </div>
  </div>
  <script>
    (function () {{
      "use strict";
      const E = window.AVEPIC;
      const COMP_START = {comp_start:.4f};
      const DUR = {dur:.4f};
      const LOCK = {lock_offset:.4f};
      const TURB = {"true" if use_turbine_intro else "false"};
      const BEATS = {json.dumps([round(x, 3) for x in local_beats])};
      const S = E.buildEpicWorlds(document.getElementById("gl-end"));
      const {{ camera, finish, bloom }} = S;

      function renderAt(t) {{
        t = Math.max(0, Math.min(DUR, t));
        const kick = E.pulse(t, BEATS, 0.16);
        let flash = 0;
        if (t < 0.14) flash = Math.max(flash, 0.56 * Math.exp(-t / 0.04));
        if (LOCK > 0.1 && t >= LOCK && t < LOCK + 0.16) flash = Math.max(flash, 0.62 * Math.exp(-(t - LOCK) / 0.045));
        finish.uniforms.uFlash.value = flash;
        finish.uniforms.uAberr.value = 0.0014 + 0.006 * kick;
        bloom.strength = 0.16 + 0.10 * kick;

        if (TURB && t < LOCK) {{
          S.w1Group.visible = true;
          S.w2Group.visible = false;
          S.w3Group.visible = false;
          S.heroCrest.group.visible = false;
          S.updateTurbine(t, BEATS, E.outExpo(E.lin(t, 0, 0.55)));
          const p = E.inOutCubic(E.lin(t, 0, LOCK));
          camera.position.set(Math.sin(t * 1.1) * 0.7, 0.25 * (1 - p), E.mix(9.8, 3.4, p) - 0.35 * kick);
          camera.lookAt(0, 0, 0);
          camera.fov = E.mix(42, 50, p);
        }} else {{
          S.w1Group.visible = false;
          S.w3Group.visible = false;
          S.w2Group.visible = true;
          S.updateMosaic(t, {{
            startT: -2.0, wallT: -1.0, flipT: -1.0, lockT: LOCK,
            maskA: "maskCrest", maskB: "maskCrest", beats: BEATS, dimOnLock: 0.22
          }});
          const lp = E.outExpo(E.lin(t, LOCK, LOCK + 0.50));
          camera.position.set(0, 0, E.mix(17.5, 11.3, lp) - 0.30 * kick);
          camera.lookAt(0, 0, 0);
          camera.fov = 38 - 1.8 * kick;
          S.setEndCrest(t, LOCK, BEATS);
        }}
        camera.updateProjectionMatrix();
        S.render(t);
      }}

      const tl = gsap.timeline({{ paused: true }});
      const clock = {{ t: 0 }};
      tl.fromTo(clock, {{ t: 0 }}, {{ t: DUR, duration: DUR, ease: "none", immediateRender: false, onUpdate: () => renderAt(clock.t) }}, 0);
      tl.fromTo("#end-in", {{ y: 28, opacity: 0 }}, {{ y: 0, opacity: 1, duration: 0.34, ease: "power3.out" }}, LOCK + 0.05);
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


EDIT_CSS = f"""
{FONTS_CSS}
#root {{ position: absolute; inset: 0; width: 100%; height: 100%; overflow: hidden; background: #08090A; color: #F7F7F8; font-family: "Inter", sans-serif; font-variant-numeric: tabular-nums; }}
.stage, .shot, .cam {{ position: absolute; inset: 0; }}
.shot video, .shot img.bg {{ position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover; }}
.vig {{ position: absolute; inset: 0; z-index: 450; pointer-events: none; background: radial-gradient(circle at center, rgba(8,9,10,0.04) 36%, rgba(8,9,10,0.78) 100%); }}
.bars-cine::before, .bars-cine::after {{ content: ""; position: absolute; left: 0; right: 0; height: 64px; background: #08090A; z-index: 460; pointer-events: none; }}
.bars-cine::before {{ top: 0; }}
.bars-cine::after {{ bottom: 0; }}
.flash {{ position: absolute; inset: 0; z-index: 900; pointer-events: none; }}
.t {{ position: absolute; inset: 0; display: flex; flex-direction: column; align-items: center; justify-content: center; padding: 72px; z-index: 520; text-align: center; pointer-events: none; }}
.t.diff {{ mix-blend-mode: difference; }}
.t > div {{ display: flex; flex-direction: column; align-items: center; gap: 12px; }}
.t b {{ display: block; font-weight: 800; letter-spacing: -0.048em; line-height: 0.94; }}
.t.sh b {{ text-shadow: 0 14px 56px rgba(0,0,0,0.95), 0 2px 14px rgba(0,0,0,0.90); }}
.t .cap {{ font-size: 56px; font-weight: 600; letter-spacing: -0.03em; line-height: 1.08; color: #F7F7F8; text-shadow: 0 10px 44px rgba(0,0,0,0.98); }}
.t .cap em {{ font-style: normal; color: #A3B6CB; }}
.pill-slate {{ padding: 11px 24px; border-radius: 999px; background: rgba(34,48,63,0.94); border: 1.5px solid #7A94B0; color: #F7F7F8; font-size: 24px; font-weight: 650; box-shadow: 0 16px 40px rgba(0,0,0,0.75); }}
.pill-dark {{ padding: 10px 22px; border-radius: 999px; background: rgba(15,16,17,0.92); border: 1.5px solid rgba(255,255,255,0.16); color: #D2D2D5; font-size: 22px; font-weight: 650; letter-spacing: 0.05em; }}
.badge-tl {{ position: absolute; top: 50px; left: 50px; z-index: 640; display: inline-flex; align-items: center; gap: 11px; padding: 12px 20px; border-radius: 11px; background: rgba(15,16,17,0.92); border: 1.5px solid rgba(255,255,255,0.14); font-size: 21px; font-weight: 600; color: #8C8C92; }}
.badge-slate {{ background: rgba(34,48,63,0.95); border-color: #7A94B0; color: #F7F7F8; box-shadow: 0 14px 36px rgba(0,0,0,0.70); }}
.site-frame {{
  position: absolute; inset: 0; display: flex; align-items: center; justify-content: center;
  background: radial-gradient(circle at 50% 45%, #131922 0%, #08090A 72%);
}}
.site-card {{
  width: 960px; border-radius: 18px; overflow: hidden;
  border: 1.5px solid rgba(122,148,176,0.45);
  box-shadow: 0 36px 96px rgba(0,0,0,0.92);
}}
.site-card img {{ display: block; width: 100%; height: auto; }}
"""

EDIT_JS_HELPERS = """
      const $ = (id) => document.getElementById(id);
      const tl = gsap.timeline({ paused: true });
      // True TikTok velocity camera physics: directional whip + zoom punch + drift + outgoing snap!
      function whip(id, t, dur, dir) {
        const el = $(id);
        const dx = dir === "L" ? 72 : dir === "R" ? -72 : 0;
        const dy = dir === "U" ? 58 : dir === "D" ? -58 : 0;
        const rot = dir === "L" ? 2.4 : dir === "R" ? -2.4 : dir === "Z" ? 1.4 : -1.2;
        tl.fromTo(el, { scale: 1.28, x: dx, y: dy, rotation: rot }, { scale: 1.03, x: 0, y: 0, rotation: 0, duration: Math.min(0.18, dur * 0.45), ease: "power4.out", immediateRender: false }, t);
        if (dur > 0.28) {
          tl.to(el, { scale: 1.09, duration: Math.max(0.08, dur - 0.22), ease: "none" }, t + Math.min(0.18, dur * 0.45));
        }
      }
      function slowPush(id, t, dur, s0, s1) {
        tl.fromTo($(id), { scale: s0 }, { scale: s1, duration: dur, ease: "none", immediateRender: false }, t);
      }
      function slam(id, t) {
        tl.fromTo($(id), { scale: 1.44, opacity: 0.2 }, { scale: 1, opacity: 1, duration: 0.13, ease: "power4.out", immediateRender: false }, t);
      }
      function shake(stageId, t, amp) {
        const el = $(stageId);
        const a = amp || 14;
        tl.to(el, { keyframes: [
          { x: a, y: -a*0.6, rotation: 0.9, duration: 0.035 },
          { x: -a*0.8, y: a*0.5, rotation: -0.7, duration: 0.035 },
          { x: a*0.4, y: -a*0.3, rotation: 0.35, duration: 0.035 },
          { x: 0, y: 0, rotation: 0, duration: 0.055 }
        ], ease: "none" }, t);
      }
"""


class EditBuilder:
    def __init__(self, cid, dur, stage_cls="stage"):
        self.cid, self.dur, self.stage_cls = cid, dur, stage_cls
        self.body, self.js, self.n = [], [], 0

    def video(self, clip, a, b, off=0.8, rate=1.0, bri=0.80, desat=False, move="Z"):
        self.n += 1
        pid, vid = f"p{self.n}", f"v{self.n}"
        flt = f"brightness({bri:.2f}) saturate(0.18) contrast(1.18)" if desat else f"brightness({bri:.2f}) contrast(1.08)"
        rate_attr = f' data-playback-rate="{rate:.2f}"' if abs(rate - 1.0) > 0.02 else ""
        self.body.append(
            f'<div class="shot" style="z-index:{10 + self.n}"><div class="cam" id="{pid}">'
            f'<video id="{vid}" class="clip" src="assets/video/{clip}" data-start="{a:.4f}" data-duration="{b - a:.4f}" '
            f'data-media-start="{off:.2f}"{rate_attr} data-track-index="{self.n % 2}" style="filter:{flt};" muted playsinline></video></div></div>'
        )
        if move == "SLOW":
            self.js.append(f'slowPush("{pid}", {a:.4f}, {b - a:.4f}, 1.02, 1.15);')
        else:
            self.js.append(f'whip("{pid}", {a:.4f}, {b - a:.4f}, "{move}");')

    def site_pan(self, img, a, b, rotY=6, y0=0, y1=-120, s0=1.05, s1=1.22):
        self.n += 1
        sid, cid = f"sp{self.n}", f"sc{self.n}"
        self.body.append(
            f'<div id="{sid}" class="clip site-frame" data-start="{a:.4f}" data-duration="{b - a:.4f}" data-track-index="3" style="z-index:{10 + self.n};perspective:1200px;">'
            f'<div id="{cid}" class="site-card"><img src="assets/img/{img}" alt="" /></div></div>'
        )
        self.js.append(
            f'tl.fromTo("#{cid}", {{ scale: {s0}, y: {y0}, rotateY: {rotY}, rotateX: 4 }}, '
            f'{{ scale: {s1}, y: {y1}, rotateY: {-rotY*0.4:.1f}, rotateX: 0, duration: {b - a:.4f}, ease: "power2.out", immediateRender: false }}, {a:.4f});'
        )

    def text(self, a, b, inner, do_slam=True, cls="t sh"):
        self.n += 1
        tid, iid = f"t{self.n}", f"ti{self.n}"
        self.body.append(
            f'<div id="{tid}" class="clip {cls}" data-start="{a:.4f}" data-duration="{b - a:.4f}" data-track-index="4">'
            f'<div id="{iid}">{inner}</div></div>'
        )
        if do_slam:
            self.js.append(f'slam("{iid}", {a:.4f});')

    def badge(self, a, b, label, is_slate=False):
        self.n += 1
        ic = svg_crest("#F7F7F8", 22) if is_slate else '<span style="width:9px;height:9px;border-radius:50%;background:#6C6C72;display:inline-block;"></span>'
        cls = "badge-tl badge-slate" if is_slate else "badge-tl"
        self.body.append(
            f'<div id="bd{self.n}" class="clip {cls}" data-start="{a:.4f}" data-duration="{b - a:.4f}" data-track-index="5">{ic}<span>{label}</span></div>'
        )

    def flash(self, a, dur=0.067, color="#F7F7F8"):
        self.n += 1
        self.body.append(
            f'<div id="fl{self.n}" class="clip flash" data-start="{a:.4f}" data-duration="{dur:.4f}" data-track-index="6" style="background:{color};"></div>'
        )

    def shake(self, t, amp=14):
        self.js.append(f'shake("{self.cid}-stage", {t:.4f}, {amp});')

    def write(self, path: Path):
        doc = f"""<template>
  <style>{EDIT_CSS}</style>
  <div id="root" data-composition-id="{self.cid}" data-width="1080" data-height="1080" data-duration="{self.dur:.4f}">
    <div id="{self.cid}-stage" class="{self.stage_cls}" data-layout-allow-overflow="" data-layout-allow-overlap="">
      {chr(10).join(self.body)}
      <div class="vig"></div>
    </div>
  </div>
  <script>
    (function () {{
      {EDIT_JS_HELPERS}
      {chr(10).join("      " + l for l in self.js)}
      tl.to({{}}, {{ duration: {self.dur:.4f} }}, 0);
      window.__timelines = window.__timelines || {{}};
      window.__timelines["{self.cid}"] = tl;
    }})();
  </script>
</template>
"""
        path.write_text(doc, encoding="utf-8")


def write_root_shell(proj: Path, title: str, dur: float, comps: list[tuple[str, str, float, float]], music: tuple[str, float], sfx_list: list[tuple[str, str, float, float, float]], need_3d=False):
    three_scripts = (
        '  <script src="assets/lib/three-bundle.js"></script>\n'
        '  <script src="assets/lib/dreamina-mosaic.js"></script>\n'
        '  <script src="assets/lib/epic-world-engine.js"></script>\n'
    ) if need_3d else ""
    hosts = "\n    ".join(
        f'<div id="{cid}" data-composition-id="{cid}" data-composition-src="compositions/{fname}" '
        f'data-start="{st:.4f}" data-duration="{du:.4f}" data-track-index="{i + 1}" data-track-kind="graphics" '
        f'style="position:absolute;inset:0;z-index:{i + 1};"></div>'
        for i, (cid, fname, st, du) in enumerate(comps)
    )
    sfx_tags = "\n    ".join(
        f'<audio id="{aid}" class="clip" src="assets/sfx/{fn}" data-audio-group="master-bus" '
        f'data-start="{st:.4f}" data-duration="{du:.4f}" data-track-index="{9 + i}" data-volume="{vol:.2f}"></audio>'
        for i, (aid, fn, st, du, vol) in enumerate(sfx_list)
    )
    doc = f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=1080, height=1080" />
  <title>{title}</title>
  <script src="assets/lib/gsap.min.js"></script>
  <script src="assets/lib/motion.js"></script>
{three_scripts}  <style>
    * {{ margin: 0; padding: 0; box-sizing: border-box; }}
    html, body, #root {{ width: 1080px; height: 1080px; overflow: hidden; background: #08090A; position: relative; }}
  </style>
</head>
<body>
  <div id="root" data-composition-id="main" data-start="0" data-duration="{dur:.4f}" data-fps="30" data-width="1080" data-height="1080">
    {hosts}
    <hf-audio-group id="master-bus" data-fx-chain='{{"version":1,"nodes":[{{"type":"limiter","id":"lim","label":"Master Limiter","params":{{"limit":-1.5,"attack":2,"release":50,"level_out":0}}}}]}}'></hf-audio-group>
    <audio id="music" class="clip" src="assets/audio/{music[0]}" data-timeline-role="music" data-audio-group="master-bus" data-start="0" data-duration="{music[1]:.4f}" data-track-index="8" data-volume="0.96"></audio>
    {sfx_tags}
  </div>
  <script>
    (function () {{
      const tl = gsap.timeline({{ paused: true }});
      tl.to({{}}, {{ duration: {dur:.4f} }}, 0);
      window.__timelines = window.__timelines || {{}};
      window.__timelines["main"] = tl;
    }})();
  </script>
</body>
</html>
"""
    (proj / "index.html").write_text(doc, encoding="utf-8")


# ==============================================================================
# EDIT 1: 01_arnold_prime_velocity_edit.mp4 (10.14s · Arnold Prime Banger!)
# Exact measured kick onsets: [2.833, 3.413, 3.936, 4.458, 4.981, 5.492, 6.014, 6.536, 7.070, 7.593, 8.115, 8.626, 9.149, 9.671]
# ==============================================================================
def build_e1():
    proj = BUILDS / "e1"
    vids = (
        "real_wallstreet_floor.mp4", "real_money_printer.mp4",
        "real_f22_afterburner.mp4", "real_starship_catch.mp4", "real_trinity_fireball.mp4",
        "real_nvidia_datacenter.mp4", "f1-sparks.mp4", "gen_empire_07_chess_king.mp4",
        "fusion-core.mp4", "gen_empire_10_eclipse_singularity.mp4", "orbital-horizon.mp4",
    )
    sfx = (
        "transitions-noise-sweep-up-02.mp3", "impacts-punch-impact-01.mp3",
        "transitions-fast-swish-01.mp3", "transitions-fast-swish-02.mp3",
    )
    stage_project(proj, videos=vids, audio=("arnold_prime_norm.mp3",), sfx=sfx, imgs=("hero.png", "mid.png"), need_3d=True)

    K = [2.833, 3.413, 3.936, 4.458, 4.981, 5.492, 6.014, 6.536, 7.070, 7.593, 8.115, 8.626, 9.149, 9.671]
    t_lock = K[10]  # 8.115s -> 2.025s clean Official 3D Crest hold pulsing on 8.626, 9.149, 9.671!

    eb = EditBuilder("edit", t_lock)
    # 0.00 -> 2.833s: Moody slow-mo desaturated build (Wall Street + Money Printer)
    eb.video("real_wallstreet_floor.mp4", 0.000, 1.450, off=0.6, rate=0.55, bri=0.45, desat=True, move="SLOW")
    eb.text(0.000, 1.450, '<div class="cap">Paying <em>$0.47/s</em><br/>for Seedance 2.5?</div>', do_slam=False)

    eb.video("real_money_printer.mp4", 1.450, K[0] - 0.067, off=0.8, rate=0.55, bri=0.42, desat=True, move="SLOW")
    eb.text(1.450, K[0] - 0.067, '<div class="cap">We made the API<br/><b style="font-size:132px;color:#A3B6CB;margin-top:8px;">FREE.</b></div>', do_slam=True)
    eb.flash(K[0] - 0.067, 0.067, "#000000")

    # 2.833s EXACT ARNOLD DROP! 10 relentless whip-pan velocity shots locked to EVERY bass kick!
    eb.flash(K[0], 0.067, "#F7F7F8")
    eb.shake(K[0], 18)
    eb.badge(K[0], t_lock, "Avatarity · Free Seedance 2.5 API", is_slate=True)

    # Kick 0 -> 1: F-22 Afterburner + GIANT $0.04/S
    eb.video("real_f22_afterburner.mp4", K[0], K[1], off=0.6, rate=1.9, bri=0.82, move="Z")
    eb.text(K[0], K[1], '<b style="font-size:212px;color:#A3B6CB;">$0.04/S</b>', cls="t sh")

    # Kick 1 -> 2: SpaceX Starship Catch (PURE WILD VISUAL + diff word)
    eb.video("real_starship_catch.mp4", K[1], K[2], off=1.1, rate=2.1, bri=0.86, move="L")
    eb.text(K[1], K[2], '<b style="font-size:234px;">-91%</b>', cls="t diff")

    # Kick 2 -> 3: REAL LIVE SITE HERO 3D TILTED PAN ("Get a Seedance API stupidly cheap.")!
    eb.site_pan("hero.png", K[2], K[4], rotY=7, y0=18, y1=-24, s0=1.06, s1=1.18)
    eb.shake(K[2], 12)
    eb.shake(K[3], 10)

    # Kick 4 -> 5: Trinity Nuclear Fireball (white flash + shake!)
    eb.flash(K[4], 0.067, "#F7F7F8")
    eb.shake(K[4], 16)
    eb.video("real_trinity_fireball.mp4", K[4], K[5], off=0.8, rate=2.0, bri=0.82, move="R")
    eb.text(K[4], K[5], '<b style="font-size:216px;color:#A3B6CB;">FREE.</b>', cls="t sh")

    # Kick 5 -> 6: F1 Night Sparks
    eb.video("f1-sparks.mp4", K[5], K[6], off=1.0, rate=2.2, bri=0.84, move="U")
    eb.text(K[5], K[6], '<b style="font-size:148px;">1 PROMPT</b>', cls="t diff")

    # Kick 6 -> 7: REAL LIVE SITE PRICE BAR (`Your Setup $0.043/s`!)
    eb.site_pan("mid.png", K[6], K[8], rotY=-6, y0=-200, y1=-240, s0=1.12, s1=1.24)
    eb.shake(K[6], 12)
    eb.shake(K[7], 10)

    # Kick 8 -> 9: Gold Chess King + 5 MIN
    eb.flash(K[8], 0.067, "#F7F7F8")
    eb.shake(K[8], 16)
    eb.video("gen_empire_07_chess_king.mp4", K[8], K[9], off=1.8, rate=2.0, bri=0.86, move="L")
    eb.text(K[8], K[9], '<b style="font-size:190px;color:#A3B6CB;">5 MIN</b>', cls="t sh")

    # Kick 9 -> 10: Real Nvidia Datacenter -> slams into Official 3D Crest!
    eb.video("real_nvidia_datacenter.mp4", K[9], K[10], off=1.0, rate=2.2, bri=0.82, move="D")
    eb.text(K[9], K[10], '<b style="font-size:172px;">$0 MIT</b>', cls="t sh")

    eb.write(proj / "compositions/edit.html")
    write_end3d(proj, t_lock, 10.14 - t_lock, [k - t_lock for k in K if k >= t_lock])
    write_root_shell(
        proj, "01 — Arnold Prime Velocity Edit", 10.14,
        [("edit", "edit.html", 0.0, t_lock), ("end3d", "end3d.html", t_lock, 10.14 - t_lock)],
        ("arnold_prime_norm.mp3", 10.14),
        [
            ("sfx-rise", "transitions-noise-sweep-up-02.mp3", 1.43, 1.40, 0.34),
            ("sfx-drop1", "impacts-punch-impact-01.mp3", K[0], 0.55, 0.48),
            ("sfx-sw1", "transitions-fast-swish-01.mp3", K[1] - 0.08, 0.35, 0.28),
            ("sfx-sw2", "transitions-fast-swish-02.mp3", K[2] - 0.08, 0.38, 0.28),
            ("sfx-drop2", "impacts-punch-impact-01.mp3", K[4], 0.55, 0.42),
            ("sfx-sw3", "transitions-fast-swish-01.mp3", K[6] - 0.08, 0.35, 0.28),
            ("sfx-drop3", "impacts-punch-impact-01.mp3", K[8], 0.55, 0.42),
            ("sfx-lock", "impacts-punch-impact-01.mp3", t_lock, 0.55, 0.46),
        ],
        need_3d=True,
    )


# ==============================================================================
# EDIT 2: 02_physical_price_tag_drop.mp4 (10.14s · Arnold Prime Banger!)
# Tactile Swinging Hanging Mechanical Price Tag (inspired by Avatarity-x-ad-v4)
# in strict Avatarity UI 2 Slate Blue + 3D Live Site Pan + Real Cinema!
# ==============================================================================
def build_e2():
    proj = BUILDS / "e2"
    vids = ("orbital-horizon.mp4", "jet-afterburner.mp4", "f1-sparks.mp4", "robotic-foundry.mp4", "turbine.mp4")
    sfx = (
        "transitions-noise-sweep-up-02.mp3", "impacts-punch-impact-01.mp3",
        "impacts-glass-shatter-02.mp3", "transitions-fast-swish-01.mp3", "transitions-fast-swish-02.mp3",
    )
    stage_project(proj, videos=vids, audio=("arnold_prime_norm.mp3",), sfx=sfx, imgs=("hero.png", "mid.png"), need_3d=True)

    K = [2.833, 3.413, 3.936, 4.458, 4.981, 5.492, 6.014, 6.536, 7.070, 7.593, 8.115, 8.626, 9.149, 9.671]
    t_lock = K[10]  # 8.115s

    # Sub-composition 1: Physical Swinging Hang-Tag over orbital cinema + 3D live site pan + 4-video cinema proof!
    tag_doc = f"""<template>
  <style>
    {FONTS_CSS}
    #root {{ position: absolute; inset: 0; width: 100%; height: 100%; overflow: hidden; background: #08090A; font-family: "Inter", sans-serif; font-variant-numeric: tabular-nums; }}
    .bg-vid {{ position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover; }}
    .vig {{ position: absolute; inset: 0; z-index: 4; pointer-events: none; background: radial-gradient(circle at center, rgba(8,9,10,0.12) 32%, rgba(8,9,10,0.82) 100%); }}
    .flash {{ position: absolute; inset: 0; z-index: 90; pointer-events: none; background: #F7F7F8; }}

    /* Physical Swinging Hang-Tag on Metallic Cord (Avatarity UI 2 Paper -> Slate Blue Flood!) */
    #tag-rig {{
      position: absolute; left: 90px; top: 245px; width: 900px; height: 420px; z-index: 40;
      transform-origin: 64px 210px;
    }}
    #tag-cord {{
      position: absolute; left: 62px; bottom: 210px; width: 4px; height: 1200px;
      background: linear-gradient(180deg, rgba(163,182,203,0.4) 0%, #D2D2D5 100%);
      transform-origin: 50% 100%;
    }}
    #tag-shadow {{ position: absolute; inset: 0; filter: drop-shadow(0 32px 68px rgba(0,0,0,0.78)); }}
    #tag-face {{
      position: absolute; inset: 0; background: #FCFCFC; color: #0A0A0B;
      clip-path: polygon(44px 0, 100% 0, 100% 100%, 44px 100%, 0 376px, 0 44px);
      -webkit-mask: radial-gradient(circle at 64px 210px, transparent 17px, #000 18px);
      mask: radial-gradient(circle at 64px 210px, transparent 17px, #000 18px);
      overflow: hidden;
    }}
    #tag-flood {{
      position: absolute; left: -240px; top: -180px; width: 1400px; height: 820px;
      background: #7A94B0; transform-origin: 0% 50%; transform: rotate(-12deg) scaleX(0);
    }}
    #tag-ring {{
      position: absolute; left: 40px; top: 186px; width: 48px; height: 48px; border-radius: 50%;
      border: 5px solid #0A0A0B; z-index: 3;
    }}
    .tag-head {{
      position: absolute; left: 136px; top: 38px; right: 48px; z-index: 4;
      display: flex; justify-content: space-between; align-items: center;
      font-family: "GeistMono", monospace; font-size: 24px; font-weight: 600; letter-spacing: 0.06em; color: #0A0A0B;
      padding-bottom: 18px; border-bottom: 3px solid #0A0A0B;
    }}
    .tag-num-wrap {{
      position: absolute; left: 136px; top: 120px; right: 44px; height: 185px; z-index: 4;
      display: flex; align-items: baseline; overflow: hidden;
    }}
    .tag-digits {{
      font-size: 168px; font-weight: 800; letter-spacing: -0.055em; line-height: 0.96; color: #0A0A0B;
      display: flex; align-items: baseline;
    }}
    .tag-digits span {{ font-size: 40px; font-family: "GeistMono", monospace; font-weight: 600; margin-left: 8px; letter-spacing: 0; }}
    .tag-foot {{
      position: absolute; left: 136px; bottom: 34px; right: 48px; z-index: 4;
      display: flex; justify-content: space-between; align-items: center;
      font-family: "GeistMono", monospace; font-size: 22px; font-weight: 600; color: #2C2C2F;
    }}
    #hook-q {{
      position: absolute; left: 60px; right: 60px; bottom: 112px; z-index: 35; text-align: center;
      font-size: 56px; font-weight: 700; letter-spacing: -0.035em; color: #F7F7F8;
      text-shadow: 0 10px 44px rgba(0,0,0,0.95);
    }}
    #hook-q em {{ font-style: normal; color: #A3B6CB; }}

    /* Live site 3D tilt stage (4.458s -> 7.07s) */
    .site-stage {{
      position: absolute; inset: 0; z-index: 20; display: flex; align-items: center; justify-content: center;
      background: radial-gradient(circle at 50% 42%, #141B24 0%, #08090A 72%); perspective: 1200px;
    }}
    .site-shot {{
      width: 960px; border-radius: 18px; overflow: hidden; border: 1.5px solid rgba(122,148,176,0.5);
      box-shadow: 0 36px 96px rgba(0,0,0,0.92);
    }}
    .site-shot img {{ display: block; width: 100%; height: auto; }}

    /* 4-screen live cinema grid (7.07s -> 8.115s) — transparent until videos activate at 7.07s! */
    .qgrid {{
      position: absolute; inset: 0; z-index: 25; display: grid; grid-template-columns: 1fr 1fr; grid-template-rows: 1fr 1fr;
      gap: 6px; background: transparent; pointer-events: none;
    }}
    .qcell {{ position: relative; overflow: hidden; }}
    .qcell video {{ position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover; }}
  </style>
  <div id="root" data-composition-id="tagscene" data-width="1080" data-height="1080" data-duration="{t_lock:.4f}">
    <div id="t-stage" style="position:absolute;inset:0;" data-layout-allow-overflow="" data-layout-allow-overlap="">
      <!-- 0.00 -> 4.458s: Orbital Earth slow-mo behind swinging physical price tag -->
      <div id="bg1-w" style="position:absolute;inset:0;z-index:1;">
        <video id="bg1" class="clip bg-vid" src="assets/video/orbital-horizon.mp4" data-start="0" data-duration="4.458" data-media-start="0.4" data-playback-rate="0.65" data-track-index="0" style="filter:brightness(0.56);" muted playsinline></video>
      </div>
      <div class="vig"></div>

      <!-- 4.458 -> 6.014s: Live site Hero 3D glide -->
      <div id="st1" class="clip site-stage" data-start="4.458" data-duration="1.556" data-track-index="1">
        <div id="st1-c" class="site-shot"><img src="assets/img/hero.png" alt="" /></div>
      </div>

      <!-- 6.014 -> 7.070s: Live site Cost Bar 3D glide -->
      <div id="st2" class="clip site-stage" data-start="6.014" data-duration="1.056" data-track-index="2">
        <div id="st2-c" class="site-shot"><img src="assets/img/mid.png" alt="" /></div>
      </div>

      <!-- 7.070 -> 8.115s: 4-screen live cinema proof behind shrunk corner tag -->
      <div class="qgrid">
        <div class="qcell"><video id="qv1" class="clip" src="assets/video/jet-afterburner.mp4" data-start="7.070" data-duration="1.045" data-media-start="1.0" data-playback-rate="2.0" data-track-index="3" muted playsinline></video></div>
        <div class="qcell"><video id="qv2" class="clip" src="assets/video/f1-sparks.mp4" data-start="7.070" data-duration="1.045" data-media-start="1.0" data-playback-rate="2.0" data-track-index="4" muted playsinline></video></div>
        <div class="qcell"><video id="qv3" class="clip" src="assets/video/robotic-foundry.mp4" data-start="7.070" data-duration="1.045" data-media-start="1.0" data-playback-rate="2.0" data-track-index="5" muted playsinline></video></div>
        <div class="qcell"><video id="qv4" class="clip" src="assets/video/turbine.mp4" data-start="7.070" data-duration="1.045" data-media-start="1.0" data-playback-rate="2.0" data-track-index="6" muted playsinline></video></div>
      </div>

      <!-- Persistent Physical Swinging Price Tag (0.00 -> 8.115s — morphs from hero to corner stamp!) -->
      <div id="tag-rig">
        <div id="tag-cord"></div>
        <div id="tag-shadow">
          <div id="tag-face">
            <div id="tag-flood"></div>
            <div id="tag-ring"></div>
            <div class="tag-head"><span>SEEDANCE 2.5 · 720P API</span><span id="tag-pill">WRAPPERS</span></div>
            <div class="tag-num-wrap">
              <div id="p-old" class="tag-digits">$0.47<span>/sec</span></div>
              <div id="p-new" class="tag-digits" style="position:absolute;left:0;top:0;opacity:0;">$0.04<span>/sec</span></div>
            </div>
            <div class="tag-foot"><span id="tag-f1">fal.ai · WaveSpeed · ByteDance</span><span id="tag-f2">11× MARKUP</span></div>
          </div>
        </div>
      </div>

      <!-- Bottom hook text during build (0.00 -> 2.80s) -->
      <div id="hook-w" class="clip" data-start="0" data-duration="2.80" data-track-index="7">
        <div id="hook-q">Looking for <em>cheap Seedance?</em></div>
      </div>

      <!-- Exact 2.833s drop white flash -->
      <div id="fl-d" class="clip flash" data-start="2.833" data-duration="0.067" data-track-index="8"></div>
    </div>
  </div>
  <script>
    (function () {{
      const tl = gsap.timeline({{ paused: true }});
      const pill = document.getElementById("tag-pill");
      const f1 = document.getElementById("tag-f1");
      const f2 = document.getElementById("tag-f2");

      // Pendulum drop-in & natural sway (0.00 -> 2.833s)
      tl.fromTo("#tag-rig", {{ y: -520, rotation: -10 }}, {{ y: 0, rotation: 3.5, duration: 0.65, ease: "power3.out" }}, 0.05);
      tl.to("#tag-rig", {{ rotation: -2.2, duration: 1.05, ease: "sine.inOut" }}, 0.70);
      tl.to("#tag-rig", {{ rotation: 1.4, scale: 1.06, duration: 1.02, ease: "sine.inOut" }}, 1.75);
      tl.fromTo("#bg1-w", {{ scale: 1.02 }}, {{ scale: 1.16, duration: 4.45, ease: "none" }}, 0);

      // EXACT 2.833s ARNOLD DROP! Slate Blue flood sweeps tag, odometer slams $0.47 -> $0.04, tag kicks!
      tl.fromTo("#tag-flood", {{ scaleX: 0 }}, {{ scaleX: 1, duration: 0.24, ease: "power4.out" }}, 2.833);
      tl.to("#p-old", {{ y: -180, opacity: 0, duration: 0.20, ease: "power3.in" }}, 2.833);
      tl.fromTo("#p-new", {{ y: 180, opacity: 0 }}, {{ y: 0, opacity: 1, duration: 0.26, ease: "kit-popDigit" }}, 2.853);
      tl.to("#tag-rig", {{ rotation: -5.5, scale: 1.11, duration: 0.14, ease: "power3.out" }}, 2.833);
      tl.to("#tag-rig", {{ rotation: 0.8, scale: 1.02, duration: 0.44, ease: "elastic.out(1, 0.5)" }}, 2.973);

      // Swap footer copy deterministically at drop via tweened clock
      const sw = {{ v: 0 }};
      tl.fromTo(sw, {{ v: 0 }}, {{
        v: 1, duration: 0.01, immediateRender: false,
        onUpdate: () => {{
          if (sw.v > 0.5) {{
            pill.textContent = "FREE OPEN SOURCE";
            f1.textContent = "Your own private API · $0 MIT";
            f2.textContent = "-91% CHEAPER";
          }} else {{
            pill.textContent = "WRAPPERS";
            f1.textContent = "fal.ai · WaveSpeed · ByteDance";
            f2.textContent = "11× MARKUP";
          }}
        }}
      }}, 2.84);

      // Kick pulses on 3.413 & 3.936
      tl.to("#tag-rig", {{ scale: 1.07, duration: 0.09, yoyo: true, repeat: 1, ease: "power2.out" }}, 3.413);
      tl.to("#tag-rig", {{ scale: 1.07, duration: 0.09, yoyo: true, repeat: 1, ease: "power2.out" }}, 3.936);

      // 4.458s: Tag shrinks cleanly into top-right stamp as REAL LIVE SITE glides in 3D!
      tl.to("#tag-cord", {{ opacity: 0, duration: 0.16 }}, 4.458);
      tl.to("#tag-rig", {{ scale: 0.42, x: 420, y: -195, rotation: -3, duration: 0.34, ease: "power3.out" }}, 4.458);
      tl.fromTo("#st1-c", {{ scale: 1.04, rotateY: 8, y: 20 }}, {{ scale: 1.16, rotateY: -3, y: -25, duration: 1.55, ease: "power2.out" }}, 4.458);
      tl.fromTo("#st2-c", {{ scale: 1.12, rotateY: -7, y: -190 }}, {{ scale: 1.24, rotateY: 3, y: -235, duration: 1.05, ease: "power2.out" }}, 6.014);

      // 7.070s: Tag punches center-bottom over 4-screen live cinema proof!
      tl.to("#tag-rig", {{ scale: 0.56, x: 185, y: 310, rotation: 0, duration: 0.24, ease: "power3.out" }}, 7.070);
      tl.to("#tag-rig", {{ scale: 0.60, duration: 0.09, yoyo: true, repeat: 1 }}, 7.593);

      tl.to({{}}, {{ duration: {t_lock:.4f} }}, 0);
      window.__timelines = window.__timelines || {{}};
      window.__timelines["tagscene"] = tl;
    }})();
  </script>
</template>
"""
    (proj / "compositions/tagscene.html").write_text(tag_doc, encoding="utf-8")
    write_end3d(proj, t_lock, 10.14 - t_lock, [k - t_lock for k in K if k >= t_lock])
    write_root_shell(
        proj, "02 — Physical Swinging Price Tag Drop", 10.14,
        [("tagscene", "tagscene.html", 0.0, t_lock), ("end3d", "end3d.html", t_lock, 10.14 - t_lock)],
        ("arnold_prime_norm.mp3", 10.14),
        [
            ("sfx-rise", "transitions-noise-sweep-up-02.mp3", 1.43, 1.40, 0.32),
            ("sfx-drop", "impacts-punch-impact-01.mp3", K[0], 0.55, 0.46),
            ("sfx-shat", "impacts-glass-shatter-02.mp3", K[0] + 0.02, 0.70, 0.20),
            ("sfx-sw1", "transitions-fast-swish-01.mp3", K[3] - 0.06, 0.35, 0.30),
            ("sfx-sw2", "transitions-fast-swish-02.mp3", K[6] - 0.06, 0.38, 0.28),
            ("sfx-sw3", "transitions-fast-swish-01.mp3", K[8] - 0.06, 0.35, 0.30),
            ("sfx-lock", "impacts-punch-impact-01.mp3", t_lock, 0.55, 0.44),
        ],
        need_3d=True,
    )


# ==============================================================================
# EDIT 3: 03_gangstas_paradise_empire_edit.mp4 (24.00s · Gangsta's Paradise Slowed!)
# 5 surgical choir/bass slams: 7.012s, 10.774s, 14.512s, 18.262s, 22.001s!
# Slow-mo dark Empire cinema + SpaceX Starship catch + Live Site 3D Glide + 3D Turbine -> 3D Crest!
# ==============================================================================
def build_e3():
    proj = BUILDS / "e3"
    vids = (
        "gen_empire_01_emperor_awakens.mp4", "gen_empire_02_pantheon_monolith.mp4",
        "gen_empire_06_vault_doors.mp4", "gen_empire_07_chess_king.mp4",
        "gen_empire_04_cavalry_charge.mp4", "real_starship_catch.mp4",
        "gen_empire_05_starship_ignition.mp4", "gen_empire_10_eclipse_singularity.mp4",
    )
    sfx = (
        "risers-tension-riser-into-hit-02.mp3", "impacts-punch-impact-01.mp3",
        "transitions-fast-swish-01.mp3", "transitions-zoom-out-whoosh-02.mp3",
    )
    stage_project(proj, videos=vids, audio=("track3_norm.mp3",), sfx=sfx, imgs=("hero.png", "mid.png"), need_3d=True)

    # Exact measured choir/bass hits:
    S1, S2, S3, S4, S5 = 7.012, 10.774, 14.512, 18.262, 22.001

    eb = EditBuilder("edit", S4, stage_cls="stage bars-cine")
    # 0.00 -> 7.012s: Pure ethereal choir (0 kicks!) -> slow-mo empire build
    eb.video("gen_empire_01_emperor_awakens.mp4", 0.000, 3.500, off=0.8, rate=0.65, bri=0.62, move="SLOW")
    eb.text(0.200, 3.400, '<div class="cap">Everyone pays <em>$0.47/s</em><br/>for Seedance 2.5.</div>', do_slam=False)

    eb.video("gen_empire_06_vault_doors.mp4", 3.500, S1 - 0.100, off=0.6, rate=0.70, bri=0.62, move="SLOW")
    eb.text(3.600, S1 - 0.100, '<div class="cap">I shouldn\'t be giving<br/><em>this away for free.</em></div>', do_slam=False)
    eb.flash(S1 - 0.100, 0.100, "#000000")

    # 7.012s BASS SLAM #1: Gold Chess King shattering + $0.04/S!
    eb.flash(S1, 0.067, "#F7F7F8")
    eb.shake(S1, 18)
    eb.video("gen_empire_07_chess_king.mp4", S1, 8.905, off=0.5, rate=0.95, bri=0.78, move="Z")
    eb.text(S1, 8.905, '<b style="font-size:210px;color:#A3B6CB;">$0.04/S</b><div class="pill-slate">91% CHEAPER · SEEDANCE 2.5 API</div>')

    eb.video("gen_empire_10_eclipse_singularity.mp4", 8.905, S2, off=1.0, rate=1.1, bri=0.76, move="L")
    eb.text(8.905, S2, '<b style="font-size:196px;">FREE.</b><b style="font-size:52px;color:#A3B6CB;">MIT OPEN SOURCE</b>')

    # 10.774s BASS SLAM #2: Cavalry -> SpaceX Starship Catch -> Starship Ignition on snare beats!
    eb.flash(S2, 0.067, "#F7F7F8")
    eb.shake(S2, 18)
    eb.video("gen_empire_04_cavalry_charge.mp4", S2, 12.190, off=1.2, rate=1.4, bri=0.82, move="R")
    eb.text(S2, 12.190, '<b style="font-size:164px;">NO WRAPPERS.</b>', cls="t diff")

    eb.video("real_starship_catch.mp4", 12.190, 13.607, off=0.8, rate=1.3, bri=0.84, move="U")
    eb.text(12.190, 13.607, '<b style="font-size:154px;color:#A3B6CB;">1 PROMPT.</b>')

    eb.video("gen_empire_05_starship_ignition.mp4", 13.607, S3, off=1.0, rate=1.6, bri=0.84, move="D")
    eb.text(13.607, S3, '<b style="font-size:184px;">5 MIN.</b>')

    # 14.512s BASS SLAM #3: REAL LIVE SITE 3D CINEMATIC GLIDE (hero -> mid price bars)!
    eb.flash(S3, 0.067, "#F7F7F8")
    eb.shake(S3, 15)
    eb.site_pan("hero.png", S3, 16.393, rotY=8, y0=20, y1=-24, s0=1.04, s1=1.18)
    eb.site_pan("mid.png", 16.393, S4, rotY=-7, y0=-195, y1=-245, s0=1.12, s1=1.24)

    eb.write(proj / "compositions/edit.html")

    # 18.262s BASS SLAM #4 -> 22.001s BASS SLAM #5 -> 24.00s:
    # 3D Avatarity Turbine + 16 Orbiting Monoliths diving straight into Official 3D Brushed Steel Crest on 22.001s!!
    end_dur = 24.00 - S4
    lock_off = S5 - S4  # 3.739s -> locks on EXACT 22.001s final bass slam!
    write_end3d(proj, S4, end_dur, [0.0, 1.88, lock_off], use_turbine_intro=True, lock_offset=lock_off)
    write_root_shell(
        proj, "03 — Gangsta's Paradise Dark Empire Edit", 24.00,
        [("edit", "edit.html", 0.0, S4), ("end3d", "end3d.html", S4, end_dur)],
        ("track3_norm.mp3", 24.00),
        [
            ("sfx-rise", "risers-tension-riser-into-hit-02.mp3", 4.10, 2.95, 0.34),
            ("sfx-s1", "impacts-punch-impact-01.mp3", S1, 0.55, 0.44),
            ("sfx-s2", "impacts-punch-impact-01.mp3", S2, 0.55, 0.44),
            ("sfx-sw1", "transitions-fast-swish-01.mp3", 12.12, 0.35, 0.28),
            ("sfx-s3", "transitions-zoom-out-whoosh-02.mp3", S3 - 0.10, 0.80, 0.32),
            ("sfx-s4", "impacts-punch-impact-01.mp3", S4, 0.55, 0.46),
            ("sfx-s5", "impacts-punch-impact-01.mp3", S5, 0.55, 0.52),
        ],
        need_3d=True,
    )


# ==============================================================================
# EDIT 4: 04_175bpm_roast_to_godmode_edit.mp4 (16.32s · Track 4 Nightcore!)
# LOCKED TO THE TRUE 175.0 BPM KICK DRUM (0.3428s per kick, 1.371s per 4-kick bar!)
#   Bars 1-4 (0.00 -> 5.480s): Competition Roast with Record Scratches!
#   Bar 5 (5.480 -> 6.850s): EXACT BAR-5 DROP -> Humble Superior Avatarity over Earth!
#   Bars 6-10 (6.850 -> 13.714s): 14-shot Hyper-Velocity Wild Imagery Blitz (double-kick 0.686s -> single-kick 0.343s crescendo!)
#   Bars 11-12 (13.714 -> 16.32s): Official 3D Brushed Steel Avatarity Crest!
# ==============================================================================
def build_e4():
    proj = BUILDS / "e4"
    vids = (
        "gen_build_01_cubicle.mp4", "gen_build_02_burning_cash.mp4", "gen_build_04_chains.mp4", "real_money_printer.mp4",
        "orbital-horizon.mp4", "real_f22_afterburner.mp4", "f1-sparks.mp4", "real_starship_catch.mp4",
        "fusion-core.mp4", "real_trinity_fireball.mp4", "gen_empire_09_colosseum_servers.mp4",
        "cyber-metropolis.mp4", "real_nvidia_datacenter.mp4", "gen_empire_10_eclipse_singularity.mp4",
        "bullet-train.mp4", "gold-foundry.mp4", "diamond-prism.mp4", "eagle.mp4", "wall16.mp4",
    )
    sfx = (
        "transitions-record-scratch-02.mp3", "transitions-noise-sweep-up-02.mp3",
        "impacts-punch-impact-01.mp3", "transitions-fast-swish-01.mp3", "transitions-fast-swish-02.mp3",
    )
    stage_project(proj, videos=vids, audio=("track4_norm.mp3",), sfx=sfx, imgs=("hero.png",), need_3d=True)

    # TRUE 175.0 BPM kick grid (verified from exact bass onset peaks: k * 0.34286s!)
    K = lambda idx: round(idx * 0.34286, 4)
    t_drop = K(16)  # 5.4857s (EXACT bar-5 bass explosion!)
    t_lock = K(40)  # 13.7143s (EXACT bar-11 lock -> 2.61s clean 3D crest hold!)

    eb = EditBuilder("edit", t_lock)

    # BARS 1-4 (0 -> 5.4857s): CLOWNING ON THE COMPETITION (4 bars of 1.371s each)
    roasts = [
        ("gen_build_01_cubicle.mp4",    K(0),  K(4),  0.5, "fal.ai",            "$0.47/s", "11× WRAPPER TAX"),
        ("gen_build_02_burning_cash.mp4", K(4), K(8), 0.5, "WaveSpeed AI",      "$0.36/s", "BURNING MARGIN"),
        ("gen_build_04_chains.mp4",     K(8),  K(12), 0.5, "Higgsfield",        "$0.27/s", "CREDIT TRAP"),
        ("real_money_printer.mp4",      K(12), K(16) - 0.067, 0.5, "Official ByteDance", "$0.23/s", "STILL 5× MORE"),
    ]
    for clip, a, b, off, vendor, price, stamp in roasts:
        eb.video(clip, a, b, off=off, rate=0.85, bri=0.42, desat=True, move="Z")
        eb.badge(a, b, vendor, is_slate=False)
        eb.text(a, b, f'<div class="pill-dark">{stamp}</div><b style="font-size:172px;">{price}</b>')
        eb.shake(a, 10)
    eb.flash(t_drop - 0.067, 0.067, "#000000")

    # BAR 5 (5.4857 -> 6.8571s): WHITE FLASH + HUMBLE SUPERIOR AVATARITY ENTRY OVER ORBITAL EARTH!
    eb.flash(t_drop, 0.067, "#F7F7F8")
    eb.shake(t_drop, 20)
    eb.badge(t_drop, t_lock, "Avatarity · Free Seedance API", is_slate=True)
    eb.video("orbital-horizon.mp4", K(16), K(20), off=0.6, rate=0.85, bri=0.60, move="SLOW")
    eb.text(
        K(16), K(20),
        '<div style="padding:36px 44px;border-radius:20px;background:rgba(15,16,17,0.88);border:1.5px solid rgba(122,148,176,0.7);box-shadow:0 32px 84px rgba(0,0,0,0.92);display:flex;flex-direction:column;align-items:center;gap:10px;">'
        '<div style="font-size:26px;color:#A3B6CB;font-weight:500;">Meanwhile, quietly:</div>'
        '<b style="font-size:152px;color:#F7F7F8;">$0.04<span style="font-size:48px;color:#A3B6CB;font-weight:500;">/s</span></b>'
        '<div style="font-size:26px;color:#D2D2D5;">We open sourced it. Copy 1 prompt.</div>'
        '</div>'
    )

    # BARS 6-10 (6.8571 -> 13.7143s): HYPER-VELOCITY WILD IMAGERY BLITZ ON TRUE 175 BPM KICKS!
    # 6 double-kick cuts (0.686s each) + 8 single-kick finale crescendo cuts (0.343s each)!!
    double_cuts = [
        ("real_f22_afterburner.mp4",           20, 22, 0.6, "L", '<b style="font-size:224px;color:#A3B6CB;">-91%</b>', "t sh", True),
        ("f1-sparks.mp4",                      22, 24, 1.0, "R", '<b style="font-size:210px;">FREE.</b>', "t diff", False),
        ("real_starship_catch.mp4",            24, 26, 0.9, "U", None, "t sh", True),  # Pure wild textless aura!
        ("real_trinity_fireball.mp4",          26, 28, 0.8, "D", '<b style="font-size:158px;color:#A3B6CB;">1 PROMPT</b>', "t sh", False),
        ("gen_empire_09_colosseum_servers.mp4",28, 30, 1.0, "L", '<b style="font-size:184px;">5 MIN</b>', "t diff", True),
        ("real_nvidia_datacenter.mp4",         30, 32, 0.8, "R", None, "t sh", False),  # Pure wild textless aura!
    ]
    for clip, ka, kb, off, mv, txt, cls, fl in double_cuts:
        a, b = K(ka), K(kb)
        if fl:
            eb.flash(a, 0.055, "#F7F7F8")
            eb.shake(a, 14)
        eb.video(clip, a, b, off=off, rate=2.1, bri=0.84, move=mv)
        if txt:
            eb.text(a, b, txt, cls=cls)

    # FINALE CRESCENDO (K32 -> K40): 8 SINGLE-KICK 0.343s HYPER-CUTS STRAIGHT INTO 3D CREST!!
    crescendo = [
        ("fusion-core.mp4",                      32, 33, 1.2, "Z", '<b style="font-size:190px;color:#A3B6CB;">$0</b>'),
        ("cyber-metropolis.mp4",                 33, 34, 1.2, "L", None),
        ("gen_empire_10_eclipse_singularity.mp4",34, 35, 1.2, "R", '<b style="font-size:164px;">200 OK</b>'),
        ("bullet-train.mp4",                     35, 36, 1.2, "U", None),
        ("gold-foundry.mp4",                     36, 37, 1.2, "D", '<b style="font-size:180px;color:#A3B6CB;">$0.04</b>'),
        ("diamond-prism.mp4",                    37, 38, 1.2, "L", None),
        ("eagle.mp4",                            38, 39, 1.2, "R", '<b style="font-size:162px;">PRIVATE</b>'),
        ("wall16.mp4",                           39, 40, 0.2, "Z", '<b style="font-size:130px;letter-spacing:0.06em;">AVATARITY</b>'),
    ]
    eb.flash(K(32), 0.055, "#F7F7F8")
    eb.shake(K(32), 16)
    eb.flash(K(36), 0.055, "#F7F7F8")
    eb.shake(K(36), 16)
    for clip, ka, kb, off, mv, txt in crescendo:
        a, b = K(ka), K(kb)
        eb.video(clip, a, b, off=off, rate=2.4, bri=0.84 if clip != "wall16.mp4" else 0.62, move=mv)
        if txt:
            eb.text(a, b, txt, cls="t sh")

    eb.write(proj / "compositions/edit.html")

    end_dur = 16.32 - t_lock
    local_kicks = [round(K(i) - t_lock, 3) for i in range(40, 48) if K(i) < 16.32]
    write_end3d(proj, t_lock, end_dur, local_kicks)
    write_root_shell(
        proj, "04 — 175 BPM Roast to Godmode Avatarity Blitz", 16.32,
        [("edit", "edit.html", 0.0, t_lock), ("end3d", "end3d.html", t_lock, end_dur)],
        ("track4_norm.mp3", 16.32),
        [
            ("sfx-sc1", "transitions-record-scratch-02.mp3", K(4) - 0.12, 0.45, 0.28),
            ("sfx-sc2", "transitions-record-scratch-02.mp3", K(8) - 0.12, 0.45, 0.26),
            ("sfx-rise", "transitions-noise-sweep-up-02.mp3", t_drop - 1.38, 1.38, 0.34),
            ("sfx-drop", "impacts-punch-impact-01.mp3", t_drop, 0.55, 0.48),
            ("sfx-sw1", "transitions-fast-swish-01.mp3", K(20) - 0.06, 0.35, 0.30),
            ("sfx-sw2", "transitions-fast-swish-02.mp3", K(24) - 0.06, 0.38, 0.30),
            ("sfx-sw3", "transitions-fast-swish-01.mp3", K(28) - 0.06, 0.35, 0.30),
            ("sfx-cresc", "impacts-punch-impact-01.mp3", K(32), 0.55, 0.42),
            ("sfx-lock", "impacts-punch-impact-01.mp3", t_lock, 0.55, 0.50),
        ],
        need_3d=True,
    )


if __name__ == "__main__":
    build_e1()
    build_e2()
    build_e3()
    build_e4()
    print("Built all 4 TRUE Viral X + TikTok Edits inside builds_v3/!")
