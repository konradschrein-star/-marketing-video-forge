#!/usr/bin/env python3
"""Build TubeAPI.io Ultra-Minimal 'One Focus Point' Velocity Ads v2 (1:1 and 9:16).

Upgrades from live Gemini Web App audit:
- Pure instrumental Gesaffelstein dark-luxury pulse (`minimal_pulse_cut.mp3`, 100 BPM, ZERO vocals)
  with lush 0.85s exponential tail (zero abrupt audio cut!).
- 100% REAL TubeAPI-generated Omni 1.2 + Nano Banana Pro cinema visuals behind every beat
  (zero generic stock helicopters/jets, zero reused clips).
- Airtight math & single-focus typography:
  `$10,000` (slashed) -> `One agency ad.` -> `$0.28` -> `PER CLIP` -> `10x OUTPUT` -> `ONE KEY` -> `EVERY MODEL`
- Tight 1.78s 3D Brushed Steel Star Crest lockup + `tubeapi.io ->` + subtle `Video · Image · Voice API`.
- Float64 zero-pop cosine onset/tail + true 2-pass linear -14 LUFS loudnorm.
"""
from __future__ import annotations

import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np

ROOT = Path(r"C:\Projekte\marketing-video-forge")
V5 = Path(__file__).resolve().parent
for p in (str(ROOT), str(V5)):
    if p not in sys.path:
        sys.path.insert(0, p)

from tools.zero_pop_audio import _apply_cosine_fades, _read_f32_wav, _two_pass_linear_loudnorm, _write_pcm24_wav
from master_cinema_v5 import render_contact_sheet

DREAM_CAMP = ROOT / "campaigns/dreamina-launch"
WAVE1_CLIPS = ROOT / "campaigns/tubeapi-overnight/clips"
WAVE2_CLIPS = ROOT / "campaigns/tubeapi-wave2/clips"
SFX_DIR = ROOT / "tools/sfx"
OUT_DIR = V5 / "out"
QA_DIR = V5 / "qa"

FONTS_CSS = """
@font-face { font-family: "Inter"; src: url("assets/fonts/Inter.woff2") format("woff2"); font-weight: 100 900; font-display: block; }
@font-face { font-family: "GeistMono"; src: url("assets/fonts/GeistMono.woff2") format("woff2"); font-weight: 100 900; font-display: block; }
"""


def _clean_still_copy(src: Path, dst: Path) -> None:
    """Crop 8.8% symmetrically so zero model corner badge ever enters HyperFrames."""
    from PIL import Image
    im = Image.open(src).convert("RGB")
    w, h = im.size
    dx, dy = int(round(w * 0.088)), int(round(h * 0.088))
    im.crop((dx, dy, w - dx, h - dy)).save(dst, format="PNG")


def stage_assets(proj: Path) -> None:
    if proj.exists():
        shutil.rmtree(proj)
    for sub in ["assets/fonts", "assets/lib", "assets/audio", "assets/sfx", "assets/video", "assets/img", "assets/img3d", "compositions"]:
        (proj / sub).mkdir(parents=True, exist_ok=True)
    for fn in ["Inter.woff2", "GeistMono.woff2"]:
        shutil.copy2(ROOT / "brands/tubeapi/fonts" / fn, proj / "assets/fonts" / fn)
    shutil.copy2(ROOT / "components/everestchris/gsap.min.js", proj / "assets/lib/gsap.min.js")
    shutil.copy2(ROOT / "components/everestchris/shared/kit/motion/motion.js", proj / "assets/lib/motion.js")

    # 100% REAL TubeAPI / Omni 1.2 generated cinema shots (zero stock helicopters!)
    video_sources = {
        "cine_rain_city.mp4": WAVE2_CLIPS / "w2_m4_00_ext_rain.mp4",
        "cine_warehouse.mp4": WAVE1_CLIPS / "t3_00_ext_warehouse.mp4",
        "cine_crate_laptop.mp4": WAVE1_CLIPS / "t3_02_broll_crate_laptop.mp4",
        "cine_trattoria.mp4": WAVE1_CLIPS / "t1_00_ext_trattoria.mp4",
        "cine_cash_laptop.mp4": WAVE1_CLIPS / "t1_04_broll_laptop_cash.mp4",
    }
    for name, src in video_sources.items():
        shutil.copy2(src, proj / "assets/video" / name)

    # 100% REAL TubeAPI Nano Banana Pro single-room architectural stills (clean watermark-cropped)
    _clean_still_copy(V5 / "keyframes/boardroom/a_master_room.png", proj / "assets/img/cine_boardroom.png")
    _clean_still_copy(V5 / "keyframes/penthouse/b_master_room.png", proj / "assets/img/cine_penthouse.png")

    shutil.copy2(V5 / "audio/minimal_pulse_cut.mp3", proj / "assets/audio/minimal_pulse_cut.mp3")
    for sf in (
        "transitions-noise-sweep-up-02.mp3",
        "impacts-punch-impact-01.mp3",
        "transitions-fast-swish-01.mp3",
        "transitions-fast-swish-02.mp3",
        "logo-stingers-cinematic-logo-reveal-01.mp3",
    ):
        shutil.copy2(SFX_DIR / sf, proj / "assets/sfx" / sf)
    for fn in ["three-bundle.js", "dreamina-mosaic.js", "epic-world-engine.js"]:
        shutil.copy2(ROOT / "subformats/cinema-3d-launch" / fn, proj / "assets/lib" / fn)
    for fn in ["atlas.jpg", "veo_hero_atlas.jpg"]:
        shutil.copy2(DREAM_CAMP / "assets/img3d" / fn, proj / "assets/img3d" / fn)


def _zero_pop_finalize_mp4(raw_mp4: Path, final_mp4: Path) -> dict[str, float]:
    """Remaster HyperFrames audio track with float64 cosine fade-in/out + 2-pass linear -14 LUFS."""
    arr = _read_f32_wav(raw_mp4)
    arr = arr - np.mean(arr, axis=0, keepdims=True)
    arr = _apply_cosine_fades(arr, fade_in_s=0.060, fade_out_s=0.450)
    with tempfile.TemporaryDirectory(prefix="mvf_vel_aud_") as tmp:
        pre_wav = Path(tmp) / "pre.wav"
        norm_wav = Path(tmp) / "norm.wav"
        _write_pcm24_wav(pre_wav, arr)
        _two_pass_linear_loudnorm(pre_wav, norm_wav, target_i=-14.0, target_tp=-1.5)
        final_arr = _read_f32_wav(norm_wav)
        t0_peak = float(np.max(np.abs(final_arr[: min(len(final_arr), 720)]))) if len(final_arr) else 0.0
        subprocess.run(
            [
                "ffmpeg", "-y", "-v", "error",
                "-i", str(raw_mp4), "-i", str(norm_wav),
                "-map", "0:v:0", "-map", "1:a:0",
                "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
                "-movflags", "+faststart", "-shortest",
                str(final_mp4),
            ],
            check=True,
        )
    return {"t0_15ms_peak": round(t0_peak, 5)}


def build_minimal_velocity(aspect: str) -> Path:
    assert aspect in ("1x1", "9x16")
    is_vert = (aspect == "9x16")
    width, height = (1080, 1920) if is_vert else (1080, 1080)
    proj = V5 / f"builds/minimal_velocity_v2_{aspect}"
    stage_assets(proj)

    # Exact librosa-measured beats of Gesaffelstein Opr instrumental cut (`minimal_pulse_cut.mp3`)
    # Huge drop lands at 2.860s; 2-beat intervals (~1.20s) keep every single focal beat crisp & readable!
    t_drop = 2.860
    t_b2 = 4.063
    t_b3 = 5.248
    t_b4 = 6.455
    t_b5 = 7.616
    t_lock = 8.824
    total_dur = 10.600
    all_beats = [2.860, 3.483, 4.063, 4.644, 5.248, 5.851, 6.455, 7.036, 7.616, 8.220, 8.824, 9.404]

    hero_num_px = 274 if is_vert else 292
    strike_px = 192 if is_vert else 204
    word_px = 118 if is_vert else 126
    sub_px = 68 if is_vert else 72

    edit_css = f"""
{FONTS_CSS}
#root {{ position:absolute; inset:0; width:100%; height:100%; overflow:hidden; background:#08090A; color:#F7F7F8; font-family:"Inter",sans-serif; font-variant-numeric:tabular-nums; -webkit-font-smoothing:antialiased; }}
.stage, .shot, .cam {{ position:absolute; inset:0; }}
.shot video, .shot img {{ position:absolute; inset:0; width:100%; height:100%; object-fit:cover; }}
.vig {{ position:absolute; inset:0; z-index:450; pointer-events:none; background:radial-gradient(ellipse at center, rgba(8,9,10,0.34) 12%, rgba(8,9,10,0.90) 96%); }}
.flash {{ position:absolute; inset:0; z-index:900; pointer-events:none; }}
.t {{ position:absolute; inset:0; display:flex; flex-direction:column; align-items:center; justify-content:center; padding:64px; z-index:520; text-align:center; pointer-events:none; }}
.t > div {{ position:relative; display:flex; flex-direction:column; align-items:center; justify-content:center; }}
.hero-strike {{ position:relative; font-size:{strike_px}px; font-weight:800; letter-spacing:-0.055em; line-height:0.95; color:#F7F7F8; text-shadow:0 16px 56px rgba(0,0,0,0.95); }}
.strike-bar {{ position:absolute; left:-5%; right:-5%; top:50%; height:14px; border-radius:999px; background:#7A94B0; transform-origin:left center; transform:translateY(-50%) scaleX(0); box-shadow:0 0 28px rgba(122,148,176,0.55); }}
.hero-sub {{ font-size:{sub_px}px; font-weight:650; letter-spacing:-0.035em; color:#E8E8EC; text-shadow:0 12px 44px rgba(0,0,0,0.96); }}
.hero-price {{ font-size:{hero_num_px}px; font-weight:800; letter-spacing:-0.06em; line-height:0.92; color:#A3B6CB; text-shadow:0 16px 64px rgba(0,0,0,0.98); }}
.hero-word {{ font-size:{word_px}px; font-weight:800; letter-spacing:-0.048em; line-height:0.95; color:#F7F7F8; text-shadow:0 14px 52px rgba(0,0,0,0.98); }}
.hero-word.accent {{ color:#A3B6CB; }}
"""

    body: list[str] = []
    js: list[str] = []
    n = 0

    def add_video(clip: str, a: float, b: float, off: float = 0.8, rate: float = 1.0, bri: float = 0.48, desat: bool = False, move: str = "Z") -> None:
        nonlocal n
        n += 1
        pid, vid = f"p{n}", f"v{n}"
        flt = f"brightness({bri:.2f}) saturate(0.28) contrast(1.18)" if desat else f"brightness({bri:.2f}) saturate(0.72) contrast(1.12)"
        rate_attr = f' data-playback-rate="{rate:.2f}"' if abs(rate - 1.0) > 0.02 else ""
        body.append(
            f'<div class="shot" style="z-index:{10 + n}"><div class="cam" id="{pid}">'
            f'<video id="{vid}" class="clip" src="assets/video/{clip}" data-start="{a:.4f}" data-duration="{b - a:.4f}" '
            f'data-media-start="{off:.2f}"{rate_attr} data-track-index="{n % 2}" style="filter:{flt};" muted playsinline></video></div></div>'
        )
        if move == "SLOW":
            js.append(f'slowPush("{pid}", {a:.4f}, {b - a:.4f}, 1.06, 1.15);')
        else:
            js.append(f'whip("{pid}", {a:.4f}, {b - a:.4f}, "{move}");')

    def add_still(img: str, a: float, b: float, bri: float = 0.50, move: str = "Z") -> None:
        nonlocal n
        n += 1
        pid, sid = f"p{n}", f"im{n}"
        flt = f"brightness({bri:.2f}) saturate(0.76) contrast(1.12)"
        body.append(
            f'<div class="shot" style="z-index:{10 + n}"><div class="cam" id="{pid}">'
            f'<img id="{sid}" class="clip" src="assets/img/{img}" data-start="{a:.4f}" data-duration="{b - a:.4f}" '
            f'data-track-index="{n % 2}" style="filter:{flt};" alt="" /></div></div>'
        )
        js.append(f'whip("{pid}", {a:.4f}, {b - a:.4f}, "{move}");')

    def add_text(a: float, b: float, inner: str, do_slam: bool = True) -> None:
        nonlocal n
        n += 1
        tid, iid = f"t{n}", f"ti{n}"
        body.append(
            f'<div id="{tid}" class="clip t" data-start="{a:.4f}" data-duration="{b - a:.4f}" data-track-index="4">'
            f'<div id="{iid}">{inner}</div></div>'
        )
        if do_slam:
            js.append(f'slam("{iid}", {a:.4f});')

    def add_flash(a: float, dur: float = 0.050, color: str = "#F7F7F8") -> None:
        nonlocal n
        n += 1
        body.append(
            f'<div id="fl{n}" class="clip flash" data-start="{a:.4f}" data-duration="{dur:.4f}" data-track-index="6" style="background:{color};"></div>'
        )

    def add_shake(t: float, amp: int = 12) -> None:
        js.append(f'shake("edit-stage", {t:.4f}, {amp});')

    # 0.000 -> 1.440s: $10,000 cleanly slashed over real Omni 1.2 dark rainy street cinema
    add_video("cine_rain_city.mp4", 0.000, 1.440, off=0.6, rate=0.90, bri=0.44, desat=True, move="SLOW")
    add_text(0.000, 1.440, '<div class="hero-strike">$10,000<div id="strike-line" class="strike-bar"></div></div>', do_slam=True)
    js.append('tl.to("#strike-line", { scaleX: 1, duration: 0.22, ease: "power3.out" }, 0.62);')

    # 1.440 -> 2.800s: Clean 3-word setup over real Omni 1.2 dark warehouse raid
    add_video("cine_warehouse.mp4", 1.440, t_drop - 0.060, off=1.0, rate=1.0, bri=0.46, desat=False, move="SLOW")
    add_text(1.440, t_drop - 0.060, '<div class="hero-sub">One agency ad.</div>', do_slam=True)
    add_flash(t_drop - 0.060, 0.060, "#08090A")

    # 2.860s DROP: $0.28 over real Omni 1.2 moody laptop/crate cinema
    add_flash(t_drop, 0.048, "#F7F7F8")
    add_shake(t_drop, 14)
    add_video("cine_crate_laptop.mp4", t_drop, t_b2, off=0.7, rate=1.35, bri=0.48, move="Z")
    add_text(t_drop, t_b2, '<div class="hero-price">$0.28</div>', do_slam=True)

    # 4.063s: PER CLIP (airtight math!) over real Omni 1.2 noir trattoria exterior
    add_shake(t_b2, 10)
    add_video("cine_trattoria.mp4", t_b2, t_b3, off=1.2, rate=1.35, bri=0.48, move="L")
    add_text(t_b2, t_b3, '<div class="hero-word">PER CLIP</div>', do_slam=True)

    # 5.248s: 10x MORE VIDEO over real Omni 1.2 cash/laptop desk shot
    add_flash(t_b3, 0.042, "#F7F7F8")
    add_shake(t_b3, 12)
    add_video("cine_cash_laptop.mp4", t_b3, t_b4, off=1.0, rate=1.40, bri=0.48, move="R")
    add_text(t_b3, t_b4, '<div class="hero-word accent">10&times; MORE VIDEO</div>', do_slam=True)

    # 6.455s: ONE KEY over real TubeAPI Nano Banana Pro dark walnut Manhattan boardroom
    add_shake(t_b4, 10)
    add_still("cine_boardroom.png", t_b4, t_b5, bri=0.50, move="Z")
    add_text(t_b4, t_b5, '<div class="hero-word">ONE KEY</div>', do_slam=True)

    # 7.616s: EVERY MODEL over real TubeAPI Nano Banana Pro blue-hour modernist penthouse
    add_flash(t_b5, 0.042, "#F7F7F8")
    add_shake(t_b5, 12)
    add_still("cine_penthouse.png", t_b5, t_lock, bri=0.52, move="L")
    add_text(t_b5, t_lock - 0.05, '<div class="hero-word accent">EVERY MODEL</div>', do_slam=True)
    js.append(f'tl.to("#edit-stage", {{ scale: 1.16, opacity: 0.10, duration: 0.14, ease: "power3.in" }}, {t_lock - 0.14:.4f});')
    add_flash(t_lock - 0.042, 0.042, "#7A94B0")

    edit_doc = f"""<template>
  <style>{edit_css}</style>
  <div id="root" data-composition-id="edit" data-width="{width}" data-height="{height}" data-duration="{t_lock:.4f}">
    <div id="edit-stage" class="stage" data-layout-allow-overflow="" data-layout-allow-overlap="">
      {chr(10).join(body)}
      <div class="vig"></div>
    </div>
  </div>
  <script>
    (function () {{
      const $ = (id) => document.getElementById(id);
      const tl = gsap.timeline({{ paused: true }});
      function whip(id, t, dur, dir) {{
        const el = $(id);
        const dx = dir === "L" ? 48 : dir === "R" ? -48 : 0;
        const rot = dir === "L" ? 1.4 : dir === "R" ? -1.4 : 0.7;
        tl.fromTo(el, {{ scale: 1.24, x: dx, rotation: rot }}, {{ scale: 1.08, x: 0, rotation: 0, duration: Math.min(0.18, dur * 0.30), ease: "power4.out", immediateRender: false }}, t);
        if (dur > 0.25) {{
          tl.to(el, {{ scale: 1.14, duration: Math.max(0.08, dur - 0.20), ease: "none" }}, t + Math.min(0.18, dur * 0.30));
        }}
      }}
      function slowPush(id, t, dur, s0, s1) {{
        tl.fromTo($(id), {{ scale: s0 }}, {{ scale: s1, duration: dur, ease: "none", immediateRender: false }}, t);
      }}
      function slam(id, t) {{
        tl.fromTo($(id), {{ scale: 1.24, opacity: 0.18 }}, {{ scale: 1, opacity: 1, duration: 0.14, ease: "power4.out", immediateRender: false }}, t);
      }}
      function shake(stageId, t, amp) {{
        const el = $(stageId);
        const a = amp || 12;
        tl.to(el, {{ keyframes: [
          {{ x: a, y: -a*0.5, rotation: 0.5, duration: 0.035 }},
          {{ x: -a*0.7, y: a*0.4, rotation: -0.4, duration: 0.035 }},
          {{ x: 0, y: 0, rotation: 0, duration: 0.055 }}
        ], ease: "none" }}, t);
      }}
      {chr(10).join("      " + l for l in js)}
      tl.to({{}}, {{ duration: {t_lock:.4f} }}, 0);
      window.__timelines = window.__timelines || {{}};
      window.__timelines["edit"] = tl;
    }})();
  </script>
</template>
"""
    (proj / "compositions/edit.html").write_text(edit_doc, encoding="utf-8")

    # Tight 1.78s 3D Brushed Steel Star Crest lockup + `tubeapi.io ->` + subtle 4-word clarifier
    end_dur = total_dur - t_lock
    local_beats = [round(b - t_lock, 3) for b in all_beats if b >= t_lock]
    cam_y = -1.75 if is_vert else -1.05
    cam_z0, cam_z1 = (22.4, 16.2) if is_vert else (18.8, 13.8)
    bot_pos = 315 if is_vert else 98

    end3d_doc = f"""<template>
  <style>
    {FONTS_CSS}
    #root {{ position:absolute; inset:0; width:100%; height:100%; overflow:hidden; background:#08090A; font-family:"Inter",sans-serif; color:#F7F7F8; -webkit-font-smoothing:antialiased; }}
    #gl-end {{ position:absolute; inset:0; width:100%; height:100%; z-index:1; }}
    .scrim {{ position:absolute; left:0; right:0; bottom:0; height:{540 if is_vert else 360}px; z-index:9; pointer-events:none; background:linear-gradient(to top, rgba(8,9,10,0.96) 0%, rgba(8,9,10,0.70) 58%, rgba(8,9,10,0) 100%); }}
    .end-bot {{ position:absolute; left:64px; right:64px; bottom:{bot_pos}px; z-index:10; display:flex; flex-direction:column; align-items:center; gap:20px; text-align:center; }}
    .url {{ padding:28px 78px; border-radius:18px; background:#7A94B0; color:#08090A; font-family:"GeistMono",monospace; font-size:52px; font-weight:800; white-space:nowrap; box-shadow:0 24px 64px rgba(0,0,0,0.88); will-change:transform; }}
    .sub {{ font-family:"GeistMono",monospace; font-size:24px; font-weight:500; letter-spacing:0.10em; color:#A3B6CB; }}
  </style>
  <div id="root" data-composition-id="end3d" data-width="{width}" data-height="{height}" data-duration="{end_dur:.4f}">
    <div id="gl-end" data-layout-allow-overflow="true"></div>
    <div id="end-lock" class="clip" data-start="0.0000" data-duration="{end_dur:.4f}" style="position:absolute;inset:0;z-index:10;">
      <div class="scrim"></div>
      <div id="end-in" class="end-bot">
        <div id="cta-btn" class="url">tubeapi.io &rarr;</div>
        <div class="sub">Video &middot; Image &middot; Voice API</div>
      </div>
    </div>
  </div>
  <script>
    (function () {{
      "use strict";
      const E = window.AVEPIC;
      const COMP_START = {t_lock:.4f};
      const DUR = {end_dur:.4f};
      const BEATS = {json.dumps(local_beats)};
      const S = E.buildEpicWorlds(document.getElementById("gl-end"));
      const {{ camera, finish, bloom }} = S;

      function renderAt(t) {{
        t = Math.max(0, Math.min(DUR, t));
        const kick = E.pulse(t, BEATS, 0.16);
        let flash = t < 0.12 ? 0.38 * Math.exp(-t / 0.04) : 0;
        finish.uniforms.uFlash.value = flash;
        finish.uniforms.uAberr.value = 0.001 + 0.004 * kick;
        bloom.strength = 0.15 + 0.08 * kick;
        S.w1Group.visible = false;
        S.w3Group.visible = false;
        S.w2Group.visible = true;
        S.updateMosaic(t, {{
          startT: -2.0, wallT: -1.0, flipT: -1.0, lockT: 0.0,
          maskA: "maskCrest", maskB: "maskCrest", beats: BEATS, dimOnLock: 0.20
        }});
        const lp = E.outExpo(E.lin(t, 0.0, 0.45));
        camera.position.set(0, {cam_y}, E.mix({cam_z0}, {cam_z1}, lp) - 0.28 * kick);
        camera.lookAt(0, {cam_y}, 0);
        camera.fov = 38 - 1.5 * kick;
        S.setEndCrest(t, 0.0, BEATS);
        camera.updateProjectionMatrix();
        S.render(t);
      }}

      const tl = gsap.timeline({{ paused: true }});
      const clock = {{ t: 0 }};
      tl.fromTo(clock, {{ t: 0 }}, {{ t: DUR, duration: DUR, ease: "none", immediateRender: false, onUpdate: () => renderAt(clock.t) }}, 0);
      tl.fromTo("#end-in", {{ y: 24, opacity: 0 }}, {{ y: 0, opacity: 1, duration: 0.26, ease: "power3.out" }}, 0.04);
      tl.to("#cta-btn", {{ scale: 1.04, duration: 0.16, yoyo: true, repeat: 1, ease: "power2.out" }}, 0.56);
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

    sfx_list = [
        ("sfx-slash", "transitions-fast-swish-01.mp3", 0.60, 0.35, 0.42),
        ("sfx-rise", "transitions-noise-sweep-up-02.mp3", 1.52, 1.32, 0.36),
        ("sfx-drop1", "impacts-punch-impact-01.mp3", t_drop, 0.55, 0.56),
        ("sfx-sw1", "impacts-punch-impact-01.mp3", t_b2, 0.45, 0.42),
        ("sfx-drop2", "impacts-punch-impact-01.mp3", t_b3, 0.55, 0.52),
        ("sfx-sw2", "impacts-punch-impact-01.mp3", t_b4, 0.45, 0.42),
        ("sfx-drop3", "impacts-punch-impact-01.mp3", t_b5, 0.55, 0.52),
        ("sfx-lock", "logo-stingers-cinematic-logo-reveal-01.mp3", t_lock - 0.04, 1.80, 0.58),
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
  <meta name="viewport" content="width={width}, height={height}" />
  <title>TubeAPI.io — Minimal Velocity ({aspect})</title>
  <script src="assets/lib/gsap.min.js"></script>
  <script src="assets/lib/motion.js"></script>
  <script src="assets/lib/three-bundle.js"></script>
  <script src="assets/lib/dreamina-mosaic.js"></script>
  <script src="assets/lib/epic-world-engine.js"></script>
  <style>
    * {{ margin:0; padding:0; box-sizing:border-box; }}
    html, body, #root {{ width:{width}px; height:{height}px; overflow:hidden; background:#08090A; position:relative; }}
  </style>
</head>
<body>
  <div id="root" data-composition-id="main" data-start="0" data-duration="{total_dur:.4f}" data-fps="30" data-width="{width}" data-height="{height}">
    <div id="edit" data-composition-id="edit" data-composition-src="compositions/edit.html" data-start="0.0000" data-duration="{t_lock:.4f}" data-track-index="1" data-track-kind="graphics" style="position:absolute;inset:0;z-index:1;"></div>
    <div id="end3d" data-composition-id="end3d" data-composition-src="compositions/end3d.html" data-start="{t_lock:.4f}" data-duration="{end_dur:.4f}" data-track-index="2" data-track-kind="graphics" style="position:absolute;inset:0;z-index:2;"></div>
    <hf-audio-group id="master-bus" data-fx-chain='{{"version":1,"nodes":[{{"type":"limiter","id":"lim","label":"Master Limiter","params":{{"limit":-1.5,"attack":2,"release":50,"level_out":0}}}}]}}'></hf-audio-group>
    <audio id="music" class="clip" src="assets/audio/minimal_pulse_cut.mp3" data-timeline-role="music" data-audio-group="master-bus" data-start="0" data-duration="{total_dur:.4f}" data-track-index="8" data-volume="0.92"></audio>
    {sfx_tags}
  </div>
  <script>
    (function () {{
      const tl = gsap.timeline({{ paused: true }});
      tl.to({{}}, {{ duration: {total_dur:.4f} }}, 0);
      window.__timelines = window.__timelines || {{}};
      window.__timelines["main"] = tl;
    }})();
  </script>
</body>
</html>
"""
    (proj / "index.html").write_text(index_doc, encoding="utf-8")

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    QA_DIR.mkdir(parents=True, exist_ok=True)
    prefix = "06" if is_vert else "05"
    raw_mp4 = OUT_DIR / f"{prefix}_tubeapi_minimal_velocity_{aspect}_raw.mp4"
    final_mp4 = OUT_DIR / f"{prefix}_tubeapi_minimal_velocity_{aspect}.mp4"

    print(f"[minimal-v2-{aspect}] Rendering HyperFrames ({width}x{height})...", flush=True)
    subprocess.run(["npx.cmd", "-y", "hyperframes", "render", str(proj), "-o", str(raw_mp4)], check=True)
    diag = _zero_pop_finalize_mp4(raw_mp4, final_mp4)
    raw_mp4.unlink(missing_ok=True)
    sheet = QA_DIR / f"{final_mp4.stem}_sheet.jpg"
    render_contact_sheet(final_mp4, sheet)
    print(f"[minimal-v2-{aspect}] Built {final_mp4.name} ({final_mp4.stat().st_size/1e6:.2f} MB) | audio_diag={diag} | sheet={sheet}", flush=True)
    return final_mp4


if __name__ == "__main__":
    targets = sys.argv[1:] or ["1x1", "9x16"]
    for t in targets:
        build_minimal_velocity(t)
