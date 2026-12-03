#!/usr/bin/env python3
"""TubeAPI.io Conversion Proof Videos (Launch Kit v1).

Fills the two biggest mid-funnel conversion gaps in an AI Video API launch:
1. `01_tubeapi_240_vs_240_splitscreen_{16x9,9x16}.mp4` (16.0s):
   Visual-math split-screen proof — works 100% on mute in 1.5 seconds:
   - Left/Top ($2.40 · Typical Video API): 1 single clip, retry burns $4.80.
   - Right/Bottom ($2.40 · TubeAPI.io Omni 1.2): 8 REAL dynamic Omni 1.2 clips
     popping in live simultaneously ($2.24 total, $0.16 left over, $0.00 failed renders).
2. `02_tubeapi_dev_curl_demo_{16x9,9x16}.mp4` (18.5s):
   Developer trust proof — real `curl` POST to `api.tubeapi.io/v1/video/generations`
   -> HTTP 200 OK ($0.28) -> live Omni 1.2 cinema output preview + 100-clip cost counter.

Audio: float64 raised-cosine onset/tail + 2-pass linear -14 LUFS + -2.2 dB true-peak brickwall.
Typography: strict TubeAPI Obsidian (#08090A) + Slate Blue (#7A94B0 / #A3B6CB), zero trailing periods on headings.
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
V5 = ROOT / "campaigns" / "tubeapi-cinema-v5"
EDITS = ROOT / "campaigns" / "tubeapi-edits-v1"
KIT = Path(__file__).resolve().parent
OUT_DIR = KIT / "out"
QA_DIR = KIT / "qa"
AUDIO_CACHE = KIT / "_audio_cache"
SFX_DIR = ROOT / "tools" / "sfx"

for p in (str(ROOT), str(V5)):
    if p not in sys.path:
        sys.path.insert(0, p)

from tools.zero_pop_audio import _apply_cosine_fades, _read_f32_wav, _two_pass_linear_loudnorm, _write_pcm24_wav
from master_cinema_v5 import render_contact_sheet

BRAND = json.loads((ROOT / "brands/tubeapi/brand.json").read_text(encoding="utf-8"))
LOGO_PATHS = "".join(f'<path d="{d}"/>' for d in BRAND["logo"]["paths"])

FONTS_CSS = """
@font-face { font-family: "Inter"; src: url("assets/fonts/Inter.woff2") format("woff2"); font-weight: 100 900; font-display: block; }
@font-face { font-family: "GeistMono"; src: url("assets/fonts/GeistMono.woff2") format("woff2"); font-weight: 100 900; font-display: block; }
"""


def svg_crest(fill: str = "#7A94B0", size: int = 32) -> str:
    return f'<svg width="{size}" height="{size}" viewBox="0 0 512 512" fill="{fill}">{LOGO_PATHS}</svg>'


def _prep_score(src: Path, dst: Path, start_s: float, dur_s: float, fade_in_s: float = 0.50, fade_out_s: float = 1.00) -> Path:
    dst.parent.mkdir(parents=True, exist_ok=True)
    raw = subprocess.check_output(
        [
            "ffmpeg", "-y", "-v", "error",
            "-ss", f"{start_s:.3f}", "-t", f"{dur_s:.3f}", "-i", str(src),
            "-vn", "-ar", "48000", "-ac", "2", "-af", "highpass=f=30",
            "-f", "f32le", "pipe:1",
        ]
    )
    arr = np.frombuffer(raw, dtype=np.float32).astype(np.float64).reshape(-1, 2)
    arr = arr - np.mean(arr, axis=0, keepdims=True)
    arr = _apply_cosine_fades(arr, fade_in_s=fade_in_s, fade_out_s=fade_out_s)
    with tempfile.TemporaryDirectory(prefix="mvf_lk_mus_") as tmp:
        w = Path(tmp) / "score.wav"
        _write_pcm24_wav(w, arr)
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(w), "-b:a", "256k", str(dst)], check=True)
    return dst


def _zero_pop_finalize(raw_mp4: Path, final_mp4: Path, fade_in_s: float = 0.05, fade_out_s: float = 0.50) -> dict[str, float]:
    arr = _read_f32_wav(raw_mp4)
    arr = arr - np.mean(arr, axis=0, keepdims=True)
    arr = _apply_cosine_fades(arr, fade_in_s=fade_in_s, fade_out_s=fade_out_s)
    with tempfile.TemporaryDirectory(prefix="mvf_lk_aud_") as tmp:
        pre = Path(tmp) / "pre.wav"
        norm = Path(tmp) / "norm.wav"
        lim = Path(tmp) / "lim.wav"
        _write_pcm24_wav(pre, arr)
        _two_pass_linear_loudnorm(pre, norm, target_i=-14.0, target_tp=-1.5)
        subprocess.run(
            [
                "ffmpeg", "-y", "-v", "error", "-i", str(norm),
                "-af", "alimiter=limit=-2.8dB:attack=1:release=40:level=false",
                "-c:a", "pcm_s24le", "-ar", "48000", str(lim),
            ],
            check=True,
        )
        final_arr = _read_f32_wav(lim)
        t0_peak = float(np.max(np.abs(final_arr[: min(len(final_arr), 720)]))) if len(final_arr) else 0.0
        subprocess.run(
            [
                "ffmpeg", "-y", "-v", "error",
                "-i", str(raw_mp4), "-i", str(lim),
                "-map", "0:v:0", "-map", "1:a:0",
                "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
                "-movflags", "+faststart", "-shortest",
                str(final_mp4),
            ],
            check=True,
        )
    return {"t0_15ms_peak": round(t0_peak, 5)}


def _stage_base(proj: Path, clip_names: list[str], score_mp3: Path, sfx_files: list[str]) -> None:
    if proj.exists():
        shutil.rmtree(proj)
    for sub in ["assets/fonts", "assets/lib", "assets/audio", "assets/sfx", "assets/video"]:
        (proj / sub).mkdir(parents=True, exist_ok=True)
    for fn in ["Inter.woff2", "GeistMono.woff2"]:
        shutil.copy2(ROOT / "brands/tubeapi/fonts" / fn, proj / "assets/fonts" / fn)
    shutil.copy2(ROOT / "components/everestchris/gsap.min.js", proj / "assets/lib/gsap.min.js")
    for cn in clip_names:
        src = EDITS / "_dense_cache" / f"{cn}.mp4"
        if not src.exists():
            src = EDITS / "clips" / f"{cn}.mp4"
        shutil.copy2(src, proj / "assets/video" / f"{cn}.mp4")
    shutil.copy2(score_mp3, proj / "assets/audio/score.mp3")
    for sf in sfx_files:
        shutil.copy2(SFX_DIR / sf, proj / "assets/sfx" / sf)


def _render_hf(proj: Path, out_mp4: Path) -> dict[str, object]:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    QA_DIR.mkdir(parents=True, exist_ok=True)
    raw_mp4 = out_mp4.with_name(out_mp4.stem + "_raw.mp4")
    print(f"[launch-kit] Rendering {out_mp4.name} via HyperFrames...", flush=True)
    subprocess.run(["npx.cmd", "-y", "hyperframes", "render", str(proj), "-o", str(raw_mp4)], check=True)
    diag = _zero_pop_finalize(raw_mp4, out_mp4, fade_in_s=0.05, fade_out_s=0.55)
    raw_mp4.unlink(missing_ok=True)
    sheet = QA_DIR / f"{out_mp4.stem}_sheet.jpg"
    render_contact_sheet(out_mp4, sheet)
    mb = round(out_mp4.stat().st_size / 1e6, 2)
    print(f"[launch-kit] Built {out_mp4.name} ({mb} MB) | audio_diag={diag} | sheet={sheet}", flush=True)
    return {"mp4": str(out_mp4), "mb": mb, "audio_diag": diag, "sheet": str(sheet)}


# ==============================================================================
# VIDEO A: "$2.40 vs $2.40" VISUAL MATH SPLIT-SCREEN (16:9 & 9:16, 16.0s)
# ==============================================================================
def build_splitscreen(aspect: str) -> dict[str, object]:
    is_vert = aspect == "9x16"
    W, H = (1080, 1920) if is_vert else (1920, 1080)
    dur = 16.00
    proj = KIT / f"builds/splitscreen_{aspect}"

    # 8 distinct Omni 1.2 spectacle clips on the right side!
    grid_clips = [
        ("oe01_fpv_hypercar_tunnel", 2.4, "CLIP 01 · $0.28"),
        ("oe02_samurai_rain_clash", 2.2, "CLIP 02 · $0.56"),
        ("oe05_stealth_jet_canyon", 2.4, "CLIP 03 · $0.84"),
        ("oe04_glass_monolith_shatter", 2.0, "CLIP 04 · $1.12"),
        ("oe06_f1_midnight_chicane", 2.2, "CLIP 05 · $1.40"),
        ("oe07_skyline_parkour_leap", 2.0, "CLIP 06 · $1.68"),
        ("oe08_obsidian_wave_barrel", 1.2, "CLIP 07 · $1.96"),
        ("oe10_chess_king_shatter", 0.9, "CLIP 08 · $2.24"),
    ]
    score = _prep_score(V5 / "audio/succession_main.mp3", AUDIO_CACHE / "split_score.mp3", start_s=17.4, dur_s=dur, fade_in_s=0.45, fade_out_s=1.0)
    _stage_base(
        proj,
        [c[0] for c in grid_clips] + ["oe03_orbital_drop_atmosphere"],
        score,
        ["impacts-punch-impact-01.mp3", "transitions-fast-swish-01.mp3", "logo-stingers-cinematic-logo-reveal-01.mp3"],
    )

    # Pop-in times for the 8 TubeAPI clips (starting right on Succession strings drop at 2.60s!)
    pop_times = [2.60, 3.45, 4.30, 5.15, 6.00, 6.85, 7.70, 8.55]
    t_end = 12.60

    grid_cards_html = []
    for idx, (cname, off, lbl) in enumerate(grid_clips):
        pt = pop_times[idx]
        grid_cards_html.append(
            f'<div id="g{idx}" class="g-cell">'
            f'  <video class="clip" src="assets/video/{cname}.mp4" data-start="{pt:.2f}" data-duration="{t_end - pt:.2f}" '
            f'  data-media-start="{off:.2f}" data-track-index="{idx + 2}" muted playsinline></video>'
            f'  <div class="g-tag">{lbl}</div>'
            f'</div>'
        )

    pad_x = 48 if is_vert else 72
    pad_top = 154 if is_vert else 54
    pad_bot = 210 if is_vert else 56
    layout_dir = "column" if is_vert else "row"
    grid_cols = "repeat(2, 1fr)" if is_vert else "repeat(4, 1fr)"
    grid_rows = "repeat(4, 1fr)" if is_vert else "repeat(2, 1fr)"

    html = f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width={W}, height={H}" />
  <title>TubeAPI.io — $2.40 vs $2.40 Visual Math ({aspect})</title>
  <script src="assets/lib/gsap.min.js"></script>
  <style>
    {FONTS_CSS}
    * {{ box-sizing:border-box; margin:0; padding:0; }}
    html, body, #root {{ width:{W}px; height:{H}px; overflow:hidden; background:#08090A; color:#F7F7F8; font-family:"Inter",sans-serif; font-variant-numeric:tabular-nums; -webkit-font-smoothing:antialiased; position:relative; }}
    .stage {{ position:absolute; inset:0; padding:{pad_top}px {pad_x}px {pad_bot}px; display:flex; flex-direction:column; gap:{22 if is_vert else 24}px; }}

    /* Top header */
    .top-bar {{ display:flex; justify-content:space-between; align-items:flex-end; gap:16px; }}
    .hdr-title {{ font-size:{46 if is_vert else 44}px; font-weight:700; letter-spacing:-0.035em; line-height:1.05; }}
    .hdr-title em {{ font-style:normal; color:#A3B6CB; }}
    .hdr-sub {{ font-family:"GeistMono",monospace; font-size:{20 if is_vert else 19}px; color:#A3B6CB; letter-spacing:0.08em; text-transform:uppercase; }}

    /* Split layout */
    .split {{ flex:1; display:flex; flex-direction:{layout_dir}; gap:{20 if is_vert else 24}px; min-height:0; }}
    .pane {{ display:flex; flex-direction:column; gap:14px; border-radius:20px; padding:{22 if is_vert else 24}px; background:#0F1011; border:1px solid rgba(255,255,255,0.08); min-height:0; }}
    .pane.old {{ flex:{"0 0 33%" if is_vert else "0 0 34%"}; }}
    .pane.new {{ flex:1; background:rgba(34,48,63,0.28); border:1.5px solid #7A94B0; }}

    .p-head {{ display:flex; justify-content:space-between; align-items:center; gap:12px; }}
    .p-label {{ font-family:"GeistMono",monospace; font-size:{20 if is_vert else 19}px; font-weight:600; letter-spacing:0.08em; text-transform:uppercase; color:#8C8C92; }}
    .pane.new .p-label {{ color:#A3B6CB; display:inline-flex; align-items:center; gap:9px; }}
    .p-cost {{ font-family:"GeistMono",monospace; font-size:{30 if is_vert else 28}px; font-weight:800; color:#F7F7F8; }}
    .pane.new .p-cost {{ color:#A3B6CB; }}

    /* Left/Top single clip box */
    .single-box {{ flex:1; position:relative; border-radius:14px; overflow:hidden; background:#08090A; border:1px solid rgba(255,255,255,0.08); min-height:0; }}
    .single-box video {{ position:absolute; inset:0; width:100%; height:100%; object-fit:cover; filter:brightness(0.55) saturate(0.25) contrast(1.1); }}
    .single-overlay {{ position:absolute; inset:0; display:flex; flex-direction:column; align-items:center; justify-content:center; gap:10px; background:rgba(8,9,10,0.42); text-align:center; padding:16px; }}
    .old-big {{ font-size:{42 if is_vert else 46}px; font-weight:800; letter-spacing:-0.03em; color:#F7F7F8; }}
    .old-pill {{ font-family:"GeistMono",monospace; font-size:{18 if is_vert else 17}px; font-weight:700; letter-spacing:0.08em; color:#E88B8B; background:rgba(92,28,28,0.68); border:1px solid rgba(232,139,139,0.5); padding:8px 16px; border-radius:999px; opacity:0; }}

    /* Right/Bottom 8-clip Omni 1.2 grid */
    .g-grid {{ flex:1; display:grid; grid-template-columns:{grid_cols}; grid-template-rows:{grid_rows}; gap:12px; min-height:0; }}
    .g-cell {{ position:relative; border-radius:12px; overflow:hidden; background:#14171C; border:1.5px solid rgba(122,148,176,0.42); opacity:0; transform:scale(0.92); }}
    .g-cell video {{ position:absolute; inset:0; width:100%; height:100%; object-fit:cover; }}
    .g-tag {{ position:absolute; left:8px; bottom:8px; font-family:"GeistMono",monospace; font-size:{14 if is_vert else 13}px; font-weight:700; color:#F7F7F8; background:rgba(8,9,10,0.82); border:1px solid rgba(122,148,176,0.45); padding:4px 9px; border-radius:6px; }}

    .p-foot {{ display:flex; justify-content:space-between; align-items:center; font-family:"GeistMono",monospace; font-size:{19 if is_vert else 18}px; color:#8C8C92; padding-top:4px; }}
    .pane.new .p-foot {{ color:#C3D0DE; }}
    .pane.new .p-foot b {{ color:#6FBF8E; }}

    /* Intro card (0.00..2.55s) */
    .intro {{ position:absolute; inset:0; z-index:40; background:radial-gradient(900px 600px at 50% 45%, rgba(122,148,176,0.16) 0%, rgba(8,9,10,0) 70%), #08090A; display:flex; flex-direction:column; align-items:center; justify-content:center; text-align:center; padding:0 72px; gap:20px; }}
    .intro-k {{ font-family:"GeistMono",monospace; font-size:{24 if is_vert else 22}px; letter-spacing:0.14em; color:#A3B6CB; text-transform:uppercase; }}
    .intro-h {{ font-size:{84 if is_vert else 92}px; font-weight:750; letter-spacing:-0.045em; line-height:1.04; color:#F7F7F8; }}
    .intro-h em {{ font-style:normal; color:#A3B6CB; }}
    .intro-s {{ font-size:{32 if is_vert else 30}px; color:#C3D0DE; }}

    /* End lockup (12.60..16.00s) */
    .end-stage {{ position:absolute; inset:0; z-index:50; background:radial-gradient(900px 600px at 50% 45%, rgba(122,148,176,0.18) 0%, rgba(8,9,10,0) 70%), #08090A; display:flex; flex-direction:column; align-items:center; justify-content:center; text-align:center; padding:0 72px; }}
    .end-in {{ display:flex; flex-direction:column; align-items:center; gap:24px; }}
    .brand {{ display:inline-flex; align-items:center; gap:14px; }}
    .brand span {{ font-size:{38 if is_vert else 34}px; font-weight:700; letter-spacing:-0.025em; }}
    .brand .tld {{ color:#A3B6CB; font-weight:500; }}
    .end-h {{ font-size:{76 if is_vert else 82}px; font-weight:750; letter-spacing:-0.04em; line-height:1.05; }}
    .end-s {{ font-family:"GeistMono",monospace; font-size:{24 if is_vert else 22}px; color:#A3B6CB; }}
    .cta {{ display:inline-flex; align-items:center; gap:14px; padding:22px 56px; border-radius:14px; background:#7A94B0; color:#08090A; font-family:"GeistMono",monospace; font-size:{36 if is_vert else 34}px; font-weight:800; margin-top:8px; box-shadow:0 20px 54px rgba(0,0,0,0.60); }}
    .black-fade {{ position:absolute; inset:0; background:#08090A; z-index:90; pointer-events:none; opacity:0; }}
  </style>
</head>
<body>
  <div id="root" data-composition-id="main" data-start="0" data-duration="{dur:.2f}" data-fps="30" data-width="{W}" data-height="{H}">
    <!-- INTRO (0.00..2.60) -->
    <div id="intro" class="clip intro" data-start="0.00" data-duration="2.60" data-track-index="1">
      <div id="ik" class="intro-k">SAME $2.40 BUDGET</div>
      <div id="ih" class="intro-h">1 clip vs <em>8 clips</em></div>
      <div id="is" class="intro-s">Omni 1.2 Flash ($0.28) vs typical video API ($2.40)</div>
    </div>

    <!-- MAIN SPLIT SCREEN (2.60..12.60) -->
    <div id="main-split" class="clip stage" data-start="2.60" data-duration="10.00" data-track-index="1">
      <div class="top-bar">
        <div class="hdr-title">What <em>$2.40</em> actually buys</div>
        <div class="hdr-sub">LIVE PRODUCTION RATES &middot; 8S 1080P CLIPS</div>
      </div>
      <div class="split">
        <div class="pane old">
          <div class="p-head"><span class="p-label">Typical Video API</span><span id="old-cost" class="p-cost">$2.40</span></div>
          <div class="single-box">
            <video class="clip" src="assets/video/oe03_orbital_drop_atmosphere.mp4" data-start="2.60" data-duration="10.00" data-media-start="0.80" data-playback-rate="0.70" data-track-index="1" muted playsinline></video>
            <div class="single-overlay">
              <div class="old-big">1 clip</div>
              <div id="old-warn" class="old-pill">1 RETRY = $4.80 TOTAL</div>
            </div>
          </div>
          <div class="p-foot"><span>Output: 1 shot</span><span>Failed retry billed</span></div>
        </div>
        <div class="pane new">
          <div class="p-head"><span class="p-label">{svg_crest("#A3B6CB", 20)}<span>TubeAPI.io &middot; Omni 1.2</span></span><span id="new-cost" class="p-cost">$0.28</span></div>
          <div class="g-grid">
            {chr(10).join(grid_cards_html)}
          </div>
          <div class="p-foot"><span id="new-cnt">1 / 8 clips live</span><span>Failed renders: <b>$0.00</b></span></div>
        </div>
      </div>
    </div>

    <!-- END LOCKUP (12.60..16.00) -->
    <div id="end" class="clip end-stage" data-start="{t_end:.2f}" data-duration="{dur - t_end:.2f}" data-track-index="1">
      <div id="end-in" class="end-in">
        <div class="brand">{svg_crest("#7A94B0", 46)}<span>TubeAPI<span class="tld">.io</span></span></div>
        <div class="end-h">Stop rationing retries</div>
        <div class="end-s">Omni 1.2 $0.28 &middot; Veo 3.1 $0.0088 &middot; Prepaid from $5</div>
        <div id="cta-btn" class="cta"><span>tubeapi.io</span><span>&rarr;</span></div>
      </div>
    </div>

    <div id="fade-top" class="black-fade"></div>

    <hf-audio-group id="master-bus" data-fx-chain='{{"version":1,"nodes":[{{"type":"limiter","id":"lim","label":"Master Limiter","params":{{"limit":-1.5,"attack":2,"release":50,"level_out":0}}}}]}}'></hf-audio-group>
    <audio id="music" class="clip" src="assets/audio/score.mp3" data-timeline-role="music" data-audio-group="master-bus" data-start="0" data-duration="{dur:.2f}" data-track-index="12" data-volume="0.90"></audio>
    <audio id="sfx-drop" class="clip" src="assets/sfx/impacts-punch-impact-01.mp3" data-audio-group="master-bus" data-start="2.60" data-duration="0.55" data-track-index="13" data-volume="0.42"></audio>
    <audio id="sfx-mid" class="clip" src="assets/sfx/transitions-fast-swish-01.mp3" data-audio-group="master-bus" data-start="8.50" data-duration="0.35" data-track-index="14" data-volume="0.30"></audio>
    <audio id="sfx-end" class="clip" src="assets/sfx/logo-stingers-cinematic-logo-reveal-01.mp3" data-audio-group="master-bus" data-start="12.56" data-duration="2.60" data-track-index="15" data-volume="0.40"></audio>
  </div>
  <script>
    (function () {{
      const tl = gsap.timeline({{ paused: true }});
      const POP = {json.dumps(pop_times)};
      const newCost = document.getElementById("new-cost");
      const newCnt = document.getElementById("new-cnt");

      tl.fromTo("#fade-top", {{ opacity: 1 }}, {{ opacity: 0, duration: 0.30, ease: "power2.out" }}, 0.0);
      tl.fromTo("#ik", {{ y: 10, opacity: 0 }}, {{ y: 0, opacity: 1, duration: 0.35, ease: "power3.out" }}, 0.10);
      tl.fromTo("#ih", {{ y: 18, opacity: 0 }}, {{ y: 0, opacity: 1, duration: 0.42, ease: "power3.out" }}, 0.22);
      tl.fromTo("#is", {{ y: 12, opacity: 0 }}, {{ y: 0, opacity: 1, duration: 0.38, ease: "power3.out" }}, 0.65);

      // Reveal the 8 Omni 1.2 clips one-by-one + deterministic live cost ticker!
      POP.forEach((pt, idx) => {{
        tl.to(`#g${{idx}}`, {{ opacity: 1, scale: 1, duration: 0.24, ease: "power3.out" }}, pt);
      }});
      const clk = {{ t: 0 }};
      tl.fromTo(clk, {{ t: 0 }}, {{
        t: {dur:.2f}, duration: {dur:.2f}, ease: "none",
        onUpdate: () => {{
          let n = 0;
          for (let i = 0; i < POP.length; i++) if (clk.t >= POP[i]) n = i + 1;
          if (n <= 0) n = 1;
          const usd = (n * 0.28).toFixed(2);
          newCost.textContent = n === 8 ? "$2.24 ($0.16 left)" : `$${{usd}}`;
          newCnt.textContent = `${{n}} / 8 Omni 1.2 clips live`;
        }}
      }}, 0);

      // Left side retry warning hits halfway through right-side grid expansion
      tl.to("#old-warn", {{ opacity: 1, scale: 1.04, duration: 0.25, ease: "power3.out" }}, 5.80);
      tl.to("#old-warn", {{ scale: 1.0, duration: 0.20, ease: "power2.out" }}, 6.05);

      // End lockup
      tl.fromTo("#end-in", {{ y: 18, opacity: 0, scale: 0.98 }}, {{ y: 0, opacity: 1, scale: 1.01, duration: 0.45, ease: "power3.out" }}, {t_end:.2f});
      tl.to("#cta-btn", {{ scale: 1.03, duration: 0.35, yoyo: true, repeat: 1, ease: "sine.inOut" }}, {t_end + 1.15:.2f});
      tl.to("#fade-top", {{ opacity: 1, duration: 0.42, ease: "power2.in" }}, {dur - 0.42:.2f});

      window.__timelines = window.__timelines || {{}};
      window.__timelines["main"] = tl;
    }})();
  </script>
</body>
</html>
"""
    (proj / "index.html").write_text(html, encoding="utf-8")
    prefix = "01b" if is_vert else "01"
    return _render_hf(proj, OUT_DIR / f"{prefix}_tubeapi_240_vs_240_splitscreen_{aspect}.mp4")


# ==============================================================================
# VIDEO B: "ONE CURL. 28 CENTS." DEVELOPER TRUST DEMO (16:9 & 9:16, 18.5s)
# ==============================================================================
def build_dev_curl_demo(aspect: str) -> dict[str, object]:
    is_vert = aspect == "9x16"
    W, H = (1080, 1920) if is_vert else (1920, 1080)
    dur = 18.50
    proj = KIT / f"builds/dev_curl_{aspect}"

    score = _prep_score(V5 / "audio/nocturnal_cello.mp3", AUDIO_CACHE / "dev_score.mp3", start_s=38.0, dur_s=dur, fade_in_s=0.45, fade_out_s=1.0)
    _stage_base(
        proj,
        ["oe01_fpv_hypercar_tunnel", "oe02_samurai_rain_clash", "oe05_stealth_jet_canyon"],
        score,
        ["impacts-punch-impact-01.mp3", "logo-stingers-cinematic-logo-reveal-01.mp3"],
    )

    t_resp = 5.40
    t_end = 14.90
    pad_x = 52 if is_vert else 96
    pad_top = 156 if is_vert else 72
    pad_bot = 216 if is_vert else 72
    body_dir = "column" if is_vert else "row"

    html = f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width={W}, height={H}" />
  <title>TubeAPI.io — One Curl 28 Cents Demo ({aspect})</title>
  <script src="assets/lib/gsap.min.js"></script>
  <style>
    {FONTS_CSS}
    * {{ box-sizing:border-box; margin:0; padding:0; }}
    html, body, #root {{ width:{W}px; height:{H}px; overflow:hidden; background:#08090A; color:#F7F7F8; font-family:"Inter",sans-serif; font-variant-numeric:tabular-nums; -webkit-font-smoothing:antialiased; position:relative; }}
    .stage {{ position:absolute; inset:0; background:radial-gradient(960px 640px at 50% 42%, rgba(122,148,176,0.12) 0%, rgba(8,9,10,0) 70%), #08090A; padding:{pad_top}px {pad_x}px {pad_bot}px; display:flex; flex-direction:column; gap:24px; }}
    .hdr {{ display:flex; justify-content:space-between; align-items:flex-end; gap:16px; }}
    .hdr-k {{ font-family:"GeistMono",monospace; font-size:{20 if is_vert else 19}px; color:#A3B6CB; letter-spacing:0.12em; text-transform:uppercase; margin-bottom:8px; }}
    .hdr-h {{ font-size:{52 if is_vert else 50}px; font-weight:720; letter-spacing:-0.036em; line-height:1.05; }}
    .hdr-h em {{ font-style:normal; color:#A3B6CB; }}
    .hdr-pill {{ font-family:"GeistMono",monospace; font-size:{19 if is_vert else 18}px; color:#6FBF8E; background:rgba(36,84,56,0.38); border:1px solid rgba(111,191,142,0.5); padding:8px 16px; border-radius:999px; opacity:0; }}

    .work {{ flex:1; display:flex; flex-direction:{body_dir}; gap:24px; min-height:0; }}
    .term {{ flex:{"0 0 47%" if is_vert else "0 0 48%"}; background:#0F1011; border:1px solid rgba(255,255,255,0.10); border-radius:18px; display:flex; flex-direction:column; overflow:hidden; box-shadow:0 28px 80px rgba(0,0,0,0.65); }}
    .term-bar {{ display:flex; align-items:center; justify-content:space-between; padding:{"12px 20px" if is_vert else "16px 22px"}; background:#141619; border-bottom:1px solid rgba(255,255,255,0.07); font-family:"GeistMono",monospace; font-size:17px; color:#8C8C92; }}
    .dots {{ display:flex; gap:8px; }}
    .dot {{ width:11px; height:11px; border-radius:50%; background:rgba(255,255,255,0.18); }}
    .term-body {{ flex:1; padding:{"18px 24px" if is_vert else "30px"}; font-family:"GeistMono",monospace; font-size:{18 if is_vert else 22}px; line-height:{1.42 if is_vert else 1.65}; color:#D8DCE2; white-space:pre-wrap; overflow:hidden; }}
    .c-cmd {{ color:#7A94B0; font-weight:700; }}
    .c-key {{ color:#A3B6CB; }}
    .c-str {{ color:#F7F7F8; }}
    .c-ok {{ color:#6FBF8E; font-weight:700; }}
    .resp-box {{ margin-top:{"12px" if is_vert else "20px"}; padding-top:{"12px" if is_vert else "18px"}; border-top:1px solid rgba(255,255,255,0.08); opacity:0; }}

    .preview {{ flex:1; display:flex; flex-direction:column; gap:16px; min-height:0; }}
    .vid-card {{ flex:1; position:relative; border-radius:18px; overflow:hidden; background:#0F1011; border:1.5px solid #7A94B0; box-shadow:0 28px 80px rgba(0,0,0,0.65); opacity:0.15; }}
    .vid-card video {{ position:absolute; inset:0; width:100%; height:100%; object-fit:cover; }}
    .vid-wait {{ position:absolute; inset:0; display:flex; flex-direction:column; align-items:center; justify-content:center; gap:10px; font-family:"GeistMono",monospace; font-size:20px; color:#8C8C92; background:#0F1011; }}
    .vid-badge {{ position:absolute; left:18px; top:18px; z-index:10; font-family:"GeistMono",monospace; font-size:16px; font-weight:700; color:#F7F7F8; background:rgba(8,9,10,0.82); border:1px solid rgba(122,148,176,0.55); padding:7px 14px; border-radius:999px; opacity:0; }}

    .stats-row {{ display:grid; grid-template-columns:repeat(3, 1fr); gap:14px; opacity:0; }}
    .stat {{ background:#0F1011; border:1px solid rgba(255,255,255,0.09); border-radius:14px; padding:18px 20px; }}
    .stat.hi {{ background:rgba(34,48,63,0.45); border-color:#7A94B0; }}
    .st-k {{ font-family:"GeistMono",monospace; font-size:{15 if is_vert else 15}px; color:#A3A7B0; text-transform:uppercase; letter-spacing:0.06em; }}
    .st-v {{ font-family:"GeistMono",monospace; font-size:{30 if is_vert else 32}px; font-weight:800; color:#F7F7F8; margin-top:6px; }}
    .stat.hi .st-v {{ color:#A3B6CB; }}

    /* End lockup */
    .end-stage {{ position:absolute; inset:0; z-index:50; background:radial-gradient(900px 600px at 50% 45%, rgba(122,148,176,0.18) 0%, rgba(8,9,10,0) 70%), #08090A; display:flex; flex-direction:column; align-items:center; justify-content:center; text-align:center; padding:0 72px; }}
    .end-in {{ display:flex; flex-direction:column; align-items:center; gap:24px; }}
    .brand {{ display:inline-flex; align-items:center; gap:14px; }}
    .brand span {{ font-size:{38 if is_vert else 34}px; font-weight:700; letter-spacing:-0.025em; }}
    .brand .tld {{ color:#A3B6CB; font-weight:500; }}
    .end-h {{ font-size:{74 if is_vert else 80}px; font-weight:750; letter-spacing:-0.04em; line-height:1.05; }}
    .end-s {{ font-family:"GeistMono",monospace; font-size:{24 if is_vert else 22}px; color:#A3B6CB; }}
    .cta {{ display:inline-flex; align-items:center; gap:14px; padding:22px 56px; border-radius:14px; background:#7A94B0; color:#08090A; font-family:"GeistMono",monospace; font-size:{36 if is_vert else 34}px; font-weight:800; margin-top:8px; box-shadow:0 20px 54px rgba(0,0,0,0.60); }}
    .black-fade {{ position:absolute; inset:0; background:#08090A; z-index:90; pointer-events:none; opacity:0; }}
  </style>
</head>
<body>
  <div id="root" data-composition-id="main" data-start="0" data-duration="{dur:.2f}" data-fps="30" data-width="{W}" data-height="{H}">
    <div id="demo-stage" class="clip stage" data-start="0.00" data-duration="{t_end:.2f}" data-track-index="1">
      <div class="hdr">
        <div>
          <div class="hdr-k">LIVE REST API &middot; ZERO SDK LOCK-IN</div>
          <div class="hdr-h">One curl. <em>28 cents</em></div>
        </div>
        <div id="ok-pill" class="hdr-pill">200 OK &middot; $0.28 BILLED</div>
      </div>

      <div class="work">
        <div class="term">
          <div class="term-bar"><div class="dots"><div class="dot"></div><div class="dot"></div><div class="dot"></div></div><span>bash &mdash; api.tubeapi.io</span></div>
          <div class="term-body">
            <div id="code-out"></div>
            <div id="resp-box" class="resp-box"><span class="c-ok">HTTP/1.1 200 OK</span>
{{
  <span class="c-key">"model"</span>: <span class="c-str">"omni-1.2-flash"</span>,
  <span class="c-key">"duration"</span>: <span class="c-str">8</span>,
  <span class="c-key">"cost_usd"</span>: <span class="c-ok">0.28</span>,
  <span class="c-key">"failed_charge"</span>: <span class="c-ok">0.00</span>
}}</div>
          </div>
        </div>

        <div class="preview">
          <div id="vid-card" class="vid-card">
            <div id="vid-wait" class="vid-wait"><span>Waiting for POST /v1/video/generations ...</span></div>
            <video id="pv1" class="clip" src="assets/video/oe01_fpv_hypercar_tunnel.mp4" data-start="{t_resp:.2f}" data-duration="3.15" data-media-start="2.40" data-track-index="2" muted playsinline></video>
            <video id="pv2" class="clip" src="assets/video/oe02_samurai_rain_clash.mp4" data-start="{t_resp + 3.15:.2f}" data-duration="3.15" data-media-start="2.40" data-track-index="2" muted playsinline></video>
            <video id="pv3" class="clip" src="assets/video/oe05_stealth_jet_canyon.mp4" data-start="{t_resp + 6.30:.2f}" data-duration="{t_end - (t_resp + 6.30):.2f}" data-media-start="2.60" data-track-index="2" muted playsinline></video>
            <div id="vid-badge" class="vid-badge">OUTPUT &middot; OMNI 1.2 FLASH &middot; 1080P + AUDIO</div>
          </div>

          <div id="stats-row" class="stats-row">
            <div class="stat hi"><div class="st-k">100 Clips (Omni 1.2)</div><div class="st-v">$28</div></div>
            <div class="stat"><div class="st-k">Typical API (100)</div><div class="st-v" style="color:#8C9AAA;text-decoration:line-through;">$240</div></div>
            <div class="stat"><div class="st-k">Veo 3.1 Lite (Pro)</div><div class="st-v">$0.0088</div></div>
          </div>
        </div>
      </div>
    </div>

    <div id="end" class="clip end-stage" data-start="{t_end:.2f}" data-duration="{dur - t_end:.2f}" data-track-index="1">
      <div id="end-in" class="end-in">
        <div class="brand">{svg_crest("#7A94B0", 46)}<span>TubeAPI<span class="tld">.io</span></span></div>
        <div class="end-h">Ship your first clip in 60s</div>
        <div class="end-s">Prepaid from $5 &middot; No subscription &middot; $0 on failed renders</div>
        <div id="cta-btn" class="cta"><span>tubeapi.io</span><span>&rarr;</span></div>
      </div>
    </div>

    <div id="fade-top" class="black-fade"></div>

    <hf-audio-group id="master-bus" data-fx-chain='{{"version":1,"nodes":[{{"type":"limiter","id":"lim","label":"Master Limiter","params":{{"limit":-1.5,"attack":2,"release":50,"level_out":0}}}}]}}'></hf-audio-group>
    <audio id="music" class="clip" src="assets/audio/score.mp3" data-timeline-role="music" data-audio-group="master-bus" data-start="0" data-duration="{dur:.2f}" data-track-index="8" data-volume="0.88"></audio>
    <audio id="sfx-ok" class="clip" src="assets/sfx/impacts-punch-impact-01.mp3" data-audio-group="master-bus" data-start="{t_resp:.2f}" data-duration="0.55" data-track-index="9" data-volume="0.34"></audio>
    <audio id="sfx-end" class="clip" src="assets/sfx/logo-stingers-cinematic-logo-reveal-01.mp3" data-audio-group="master-bus" data-start="{t_end - 0.04:.2f}" data-duration="2.60" data-track-index="10" data-volume="0.38"></audio>
  </div>
  <script>
    (function () {{
      const tl = gsap.timeline({{ paused: true }});
      const CODE = `$ curl -X POST https://api.tubeapi.io/v1/video/generations \\\\
  -H "Authorization: Bearer $TUBEAPI_KEY" \\\\
  -d '{{
    "model": "omni-1.2-flash",
    "duration": 8,
    "prompt": "FPV hypercar drifting through rain tunnel"
  }}'`;
      const outEl = document.getElementById("code-out");
      const ty = {{ n: 0 }};
      tl.fromTo("#fade-top", {{ opacity: 1 }}, {{ opacity: 0, duration: 0.35, ease: "power2.out" }}, 0.0);
      tl.fromTo(ty, {{ n: 0 }}, {{
        n: CODE.length, duration: 4.55, ease: "none",
        onUpdate: () => {{
          const s = CODE.slice(0, Math.floor(ty.n));
          outEl.textContent = s + (ty.n < CODE.length ? "_" : "");
        }}
      }}, 0.35);

      // Response hits at 5.40s -> live Omni 1.2 cinema output lights up!
      tl.to("#ok-pill", {{ opacity: 1, duration: 0.25, ease: "power3.out" }}, {t_resp:.2f});
      tl.to("#resp-box", {{ opacity: 1, duration: 0.32, ease: "power3.out" }}, {t_resp:.2f});
      tl.to("#vid-wait", {{ opacity: 0, duration: 0.20 }}, {t_resp:.2f});
      tl.to("#vid-card", {{ opacity: 1, duration: 0.30, ease: "power3.out" }}, {t_resp:.2f});
      tl.to("#vid-badge", {{ opacity: 1, duration: 0.30 }}, {t_resp + 0.15:.2f});
      tl.fromTo("#stats-row", {{ y: 14, opacity: 0 }}, {{ y: 0, opacity: 1, duration: 0.42, ease: "power3.out" }}, {t_resp + 0.50:.2f});

      // End lockup
      tl.fromTo("#end-in", {{ y: 18, opacity: 0, scale: 0.985 }}, {{ y: 0, opacity: 1, scale: 1.01, duration: 0.45, ease: "power3.out" }}, {t_end:.2f});
      tl.to("#cta-btn", {{ scale: 1.03, duration: 0.35, yoyo: true, repeat: 1, ease: "sine.inOut" }}, {t_end + 1.15:.2f});
      tl.to("#fade-top", {{ opacity: 1, duration: 0.45, ease: "power2.in" }}, {dur - 0.45:.2f});

      tl.to({{}}, {{ duration: {dur:.2f} }}, 0);
      window.__timelines = window.__timelines || {{}};
      window.__timelines["main"] = tl;
    }})();
  </script>
</body>
</html>
"""
    (proj / "index.html").write_text(html, encoding="utf-8")
    prefix = "02b" if is_vert else "02"
    return _render_hf(proj, OUT_DIR / f"{prefix}_tubeapi_dev_curl_demo_{aspect}.mp4")


def main() -> None:
    targets = sys.argv[1:] or ["split_16x9", "split_9x16", "dev_16x9", "dev_9x16"]
    for t in targets:
        if t == "split_16x9":
            build_splitscreen("16x9")
        elif t == "split_9x16":
            build_splitscreen("9x16")
        elif t == "dev_16x9":
            build_dev_curl_demo("16x9")
        elif t == "dev_9x16":
            build_dev_curl_demo("9x16")
        else:
            raise ValueError(f"Unknown target: {t}")


if __name__ == "__main__":
    main()
