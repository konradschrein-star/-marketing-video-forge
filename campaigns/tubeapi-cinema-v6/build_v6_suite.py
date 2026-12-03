#!/usr/bin/env python3
"""TubeAPI.io Taste-First Marketing Film Suite v6 (100% Live Production Truth, Zero Cringe).

Live production verified from https://avatarity.dev/api/v1/models & /api/studio/plans:
- Omni 1.2 Flash (`omni-1.2-flash`): 8s-15s native audio + video, from $0.28 (8s) prepaid from $5 (no subscription).
- Veo 3.1 Lite (`veo-3.1-lite`): from $0.0088 / 8s video on Pro ($70/mo = 8,000 videos + 20,000 images).
- Nano Banana Pro (`nano-banana-pro`): reference-locked keyframes, from $0.0035 / image on Pro.
- Failed renders are never billed ($0.00).

Builds 6 clean deliverables:
1. `01_tubeapi_28_cent_film_set_16x9.mp4` & `01b_tubeapi_28_cent_film_set_9x16.mp4` (20.4s quiet cinema proof)
2. `02_tubeapi_pipeline_140_breakdown_16x9.mp4` & `02b_tubeapi_pipeline_140_breakdown_9x16.mp4` (21.0s behind-the-pipeline film)
3. `04_tubeapi_omni12_kinetic_1x1.mp4` & `04b_tubeapi_omni12_kinetic_9x16.mp4` (10.6s fast-scroll Omni 1.2 cut)

Every deliverable uses:
- Chromium/HyperFrames sub-pixel GPU rendering (zero FFmpeg zoompan).
- Float64 PCM raised-cosine onset/tail + true 2-pass linear -14 LUFS loudnorm (zero pops).
- Clean watermark-stripped real TubeAPI cinema clips & keyframes (zero stock helicopters, zero NVIDIA, zero fake claims).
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
V6 = Path(__file__).resolve().parent
for p in (str(ROOT), str(V5)):
    if p not in sys.path:
        sys.path.insert(0, p)

from tools.zero_pop_audio import _apply_cosine_fades, _read_f32_wav, _two_pass_linear_loudnorm, _write_pcm24_wav
from tools.vps_cinema_gen import _clean_watermark_crop
from master_cinema_v5 import render_contact_sheet

DREAM_CAMP = ROOT / "campaigns/dreamina-launch"
WAVE1_CLIPS = ROOT / "campaigns/tubeapi-overnight/clips"
WAVE2_CLIPS = ROOT / "campaigns/tubeapi-wave2/clips"
SFX_DIR = ROOT / "tools/sfx"
OUT_DIR = V6 / "out"
QA_DIR = V6 / "qa"
CACHE_DIR = V6 / "_asset_cache"

BRAND = json.loads((ROOT / "brands/tubeapi/brand.json").read_text(encoding="utf-8"))
LOGO_PATHS = "".join(f'<path d="{d}"/>' for d in BRAND["logo"]["paths"])

FONTS_CSS = """
@font-face { font-family: "Inter"; src: url("assets/fonts/Inter.woff2") format("woff2"); font-weight: 100 900; font-display: block; }
@font-face { font-family: "GeistMono"; src: url("assets/fonts/GeistMono.woff2") format("woff2"); font-weight: 100 900; font-display: block; }
"""


def _prep_dense_gop_clip(src: Path, dst: Path) -> Path:
    """Re-encode video clip with dense 15-frame GOP & muted audio for instant deterministic HyperFrames seeking."""
    if dst.exists() and dst.stat().st_size > 100_000:
        return dst
    dst.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(
        [
            "ffmpeg", "-y", "-v", "error", "-i", str(src),
            "-an", "-c:v", "libx264", "-crf", "16", "-preset", "fast",
            "-r", "30", "-g", "15", "-keyint_min", "15", "-pix_fmt", "yuv420p",
            "-movflags", "+faststart", str(dst),
        ],
        check=True,
    )
    return dst


def _prep_clean_score(src: Path, dst: Path, start_s: float, dur_s: float, fade_in_s: float = 0.65, fade_out_s: float = 1.15) -> Path:
    """Slice cinema score cleanly with float64 raised-cosine onset and fade-out tail (zero abrupt cut, zero pops)."""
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
    with tempfile.TemporaryDirectory(prefix="mvf_v6_mus_") as tmp:
        w = Path(tmp) / "score.wav"
        _write_pcm24_wav(w, arr)
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(w), "-b:a", "256k", str(dst)], check=True)
    return dst


def ensure_cached_assets() -> dict[str, Path]:
    """Prepare all dense-GOP real TubeAPI video clips, clean watermark-free keyframes, and cinema score beds once."""
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    clips_map = {
        "a01_pitch": V5 / "clips/v5_a01_creative_pitch.mp4",
        "a02_chair": V5 / "clips/v5_a02_chairman_stare.mp4",
        "a03_cfo": V5 / "clips/v5_a03_cfo_numbers.mp4",
        "a05_verdict": V5 / "clips/v5_a05_chairman_verdict.mp4",
        "b01_tired": V5 / "clips/v5_b01_director_tired.mp4",
        "b02_elena": V5 / "clips/v5_b02_producer_switch.mp4",
        "b03_stunned": V5 / "clips/v5_b03_director_stunned.mp4",
        "b04_elena_cu": V5 / "clips/v5_b04_producer_verdict.mp4",
        "rain_city": WAVE2_CLIPS / "w2_m4_00_ext_rain.mp4",
        "warehouse": WAVE1_CLIPS / "t3_00_ext_warehouse.mp4",
        "crate_laptop": WAVE1_CLIPS / "t3_02_broll_crate_laptop.mp4",
        "trattoria": WAVE1_CLIPS / "t1_00_ext_trattoria.mp4",
        "cash_laptop": WAVE1_CLIPS / "t1_04_broll_laptop_cash.mp4",
    }
    out: dict[str, Path] = {}
    for k, src in clips_map.items():
        out[k] = _prep_dense_gop_clip(src, CACHE_DIR / f"{k}.mp4")

    # Clean watermark-free stills from our single-room boardroom & penthouse shoots
    stills = {
        "kf_master": V5 / "keyframes/boardroom/a_master_room.png",
        "kf_a01": V5 / "keyframes/boardroom/a_01_start.png",
        "kf_a02": V5 / "keyframes/boardroom/a_02_start.png",
        "kf_a03": V5 / "keyframes/boardroom/a_03_start.png",
        "kf_a04": V5 / "keyframes/boardroom/a_04_start.png",
        "kf_a05": V5 / "keyframes/boardroom/a_05_start.png",
        "kf_b_master": V5 / "keyframes/penthouse/b_master_room.png",
    }
    for k, src in stills.items():
        dst = CACHE_DIR / f"{k}.png"
        if not dst.exists():
            cleaned = _clean_watermark_crop(src, crop_pct=0.015)
            shutil.copy2(cleaned, dst)
        out[k] = dst

    # Clean cinema score beds
    # 1) Oppenheimer solo strings crescendo at 44.5s -> start at 35.7s so crescendo blooms right on live receipt at t=8.8s!
    out["score_filmset"] = _prep_clean_score(V5 / "audio/nocturnal_cello.mp3", CACHE_DIR / "score_filmset.mp3", start_s=35.7, dur_s=20.4, fade_in_s=0.6, fade_out_s=1.2)
    # 2) Succession piano build -> iconic strings drop at 20.0s -> start at 11.5s so drop hits right on STEP 02 at t=8.5s!
    out["score_pipeline"] = _prep_clean_score(V5 / "audio/succession_main.mp3", CACHE_DIR / "score_pipeline.mp3", start_s=11.5, dur_s=21.0, fade_in_s=0.5, fade_out_s=1.2)
    out["score_kinetic"] = V5 / "audio/minimal_pulse_cut.mp3"
    return out


def _zero_pop_finalize(raw_mp4: Path, final_mp4: Path, fade_in_s: float = 0.08, fade_out_s: float = 0.55) -> dict[str, float]:
    """Master HyperFrames audio with float64 raised-cosine onset/tail + true 2-pass linear -14 LUFS."""
    arr = _read_f32_wav(raw_mp4)
    arr = arr - np.mean(arr, axis=0, keepdims=True)
    arr = _apply_cosine_fades(arr, fade_in_s=fade_in_s, fade_out_s=fade_out_s)
    with tempfile.TemporaryDirectory(prefix="mvf_v6_aud_") as tmp:
        pre = Path(tmp) / "pre.wav"
        norm = Path(tmp) / "norm.wav"
        _write_pcm24_wav(pre, arr)
        _two_pass_linear_loudnorm(pre, norm, target_i=-14.0, target_tp=-1.5)
        final_arr = _read_f32_wav(norm)
        t0_peak = float(np.max(np.abs(final_arr[: min(len(final_arr), 720)]))) if len(final_arr) else 0.0
        subprocess.run(
            [
                "ffmpeg", "-y", "-v", "error",
                "-i", str(raw_mp4), "-i", str(norm),
                "-map", "0:v:0", "-map", "1:a:0",
                "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
                "-movflags", "+faststart", "-shortest",
                str(final_mp4),
            ],
            check=True,
        )
    return {"t0_15ms_peak": round(t0_peak, 5)}


def _base_stage_project(proj: Path, assets: dict[str, Path], vid_keys: list[str], img_keys: list[str], audio_key: str, sfx_files: list[str], include_3d: bool = False) -> None:
    if proj.exists():
        shutil.rmtree(proj)
    for sub in ["assets/fonts", "assets/lib", "assets/audio", "assets/sfx", "assets/video", "assets/img", "assets/img3d", "compositions"]:
        (proj / sub).mkdir(parents=True, exist_ok=True)
    for fn in ["Inter.woff2", "GeistMono.woff2"]:
        shutil.copy2(ROOT / "brands/tubeapi/fonts" / fn, proj / "assets/fonts" / fn)
    shutil.copy2(ROOT / "components/everestchris/gsap.min.js", proj / "assets/lib/gsap.min.js")
    shutil.copy2(ROOT / "components/everestchris/shared/kit/motion/motion.js", proj / "assets/lib/motion.js")
    for k in vid_keys:
        shutil.copy2(assets[k], proj / "assets/video" / f"{k}.mp4")
    for k in img_keys:
        shutil.copy2(assets[k], proj / "assets/img" / f"{k}.png")
    shutil.copy2(assets[audio_key], proj / "assets/audio/score.mp3")
    for sf in sfx_files:
        shutil.copy2(SFX_DIR / sf, proj / "assets/sfx" / sf)
    if include_3d:
        for fn in ["three-bundle.js", "dreamina-mosaic.js", "epic-world-engine.js"]:
            shutil.copy2(ROOT / "subformats/cinema-3d-launch" / fn, proj / "assets/lib" / fn)
        for fn in ["atlas.jpg", "veo_hero_atlas.jpg"]:
            shutil.copy2(DREAM_CAMP / "assets/img3d" / fn, proj / "assets/img3d" / fn)


def _render_hf(proj: Path, out_mp4: Path, fade_out_s: float = 0.55) -> dict[str, object]:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    QA_DIR.mkdir(parents=True, exist_ok=True)
    raw_mp4 = out_mp4.with_name(out_mp4.stem + "_raw.mp4")
    print(f"[v6] Rendering {out_mp4.name} via HyperFrames...", flush=True)
    subprocess.run(["npx.cmd", "-y", "hyperframes", "render", str(proj), "-o", str(raw_mp4)], check=True)
    diag = _zero_pop_finalize(raw_mp4, out_mp4, fade_in_s=0.07, fade_out_s=fade_out_s)
    raw_mp4.unlink(missing_ok=True)
    sheet = QA_DIR / f"{out_mp4.stem}_sheet.jpg"
    render_contact_sheet(out_mp4, sheet)
    mb = round(out_mp4.stat().st_size / 1e6, 2)
    print(f"[v6] Built {out_mp4.name} ({mb} MB) | audio_diag={diag} | sheet={sheet}", flush=True)
    return {"mp4": str(out_mp4), "mb": mb, "audio_diag": diag, "sheet": str(sheet)}


# ==============================================================================
# FILM 1: "YOU'RE LOOKING AT A 28-CENT FILM SET." (16:9 & 9:16, 20.4s)
# ==============================================================================
def build_filmset_proof(assets: dict[str, Path], aspect: str) -> dict[str, object]:
    is_vert = aspect == "9x16"
    W, H = (1080, 1920) if is_vert else (1920, 1080)
    dur = 20.40
    proj = V6 / f"builds/filmset_{aspect}"
    _base_stage_project(
        proj,
        assets,
        vid_keys=["a05_verdict", "b01_tired", "b03_stunned", "rain_city", "crate_laptop"],
        img_keys=[],
        audio_key="score_filmset",
        sfx_files=["logo-stingers-cinematic-logo-reveal-01.mp3"],
    )

    h1_px = 76 if is_vert else 74
    sub_px = 34 if is_vert else 30
    mono_px = 23 if is_vert else 21
    pad_x = 76 if is_vert else 140
    tbl_w = 928 if is_vert else 1120
    row_name_px = 34 if is_vert else 32
    row_meta_px = 21 if is_vert else 19
    row_price_px = 46 if is_vert else 44
    end_head_px = 76 if is_vert else 78
    end_cta_px = 38 if is_vert else 34
    pos_b01 = "52% 40%" if is_vert else "50% 45%"
    pos_b03 = "68% 36%" if is_vert else "50% 42%"

    html = f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width={W}, height={H}" />
  <title>TubeAPI.io — 28-Cent Film Set ({aspect})</title>
  <script src="assets/lib/gsap.min.js"></script>
  <style>
    {FONTS_CSS}
    * {{ box-sizing:border-box; margin:0; padding:0; }}
    html, body, #root {{ width:{W}px; height:{H}px; overflow:hidden; background:#08090A; color:#F7F7F8; font-family:"Inter",sans-serif; font-variant-numeric:tabular-nums; -webkit-font-smoothing:antialiased; position:relative; }}
    .layer {{ position:absolute; inset:0; overflow:hidden; }}
    .cam {{ position:absolute; inset:0; will-change:transform; }}
    .cam video {{ width:100%; height:100%; object-fit:cover; display:block; }}
    .scrim-cin {{ position:absolute; inset:0; background:linear-gradient(to top, rgba(8,9,10,0.88) 0%, rgba(8,9,10,0.34) 44%, rgba(8,9,10,0.32) 100%); pointer-events:none; }}
    .copy-bot {{ position:absolute; left:{pad_x}px; right:{pad_x}px; bottom:{280 if is_vert else 120}px; z-index:20; display:flex; flex-direction:column; align-items:{"center" if is_vert else "flex-start"}; text-align:{"center" if is_vert else "left"}; gap:18px; }}
    .copy-mid {{ position:absolute; inset:0; padding:0 {pad_x}px; z-index:20; display:flex; flex-direction:column; align-items:center; justify-content:center; text-align:center; gap:20px; }}
    .h1 {{ font-size:{h1_px}px; font-weight:650; letter-spacing:-0.036em; line-height:1.06; color:#F7F7F8; text-shadow:0 12px 44px rgba(0,0,0,0.86); text-wrap:balance; }}
    .h1 em {{ font-style:normal; color:#A3B6CB; }}
    .sub {{ font-size:{sub_px}px; font-weight:460; letter-spacing:-0.015em; line-height:1.35; color:#E4EAF1; text-shadow:0 8px 32px rgba(0,0,0,0.92); }}
    .mono-tag {{ font-family:"GeistMono",monospace; font-size:{mono_px}px; font-weight:500; letter-spacing:0.09em; text-transform:uppercase; color:#C3D0DE; }}

    /* Receipt stage (Linear / Stripe hairline craft — zero neon, zero clutter) */
    .receipt-stage {{ position:absolute; inset:0; background:radial-gradient(960px 640px at 50% 42%, rgba(122,148,176,0.12) 0%, rgba(8,9,10,0) 70%), #08090A; display:flex; flex-direction:column; align-items:center; justify-content:center; padding:0 {pad_x}px; }}
    .receipt-box {{ width:100%; max-width:{tbl_w}px; display:flex; flex-direction:column; gap:18px; }}
    .r-kicker {{ font-family:"GeistMono",monospace; font-size:{mono_px}px; letter-spacing:0.14em; color:#A3B6CB; text-transform:uppercase; margin-bottom:4px; }}
    .r-title {{ font-size:{56 if is_vert else 52}px; font-weight:650; letter-spacing:-0.035em; line-height:1.08; color:#F7F7F8; margin-bottom:14px; }}
    .r-row {{ display:flex; justify-content:space-between; align-items:center; gap:20px; padding:{30 if is_vert else 28}px {34 if is_vert else 36}px; border-radius:16px; background:#0F1011; border:1px solid rgba(255,255,255,0.09); }}
    .r-row.primary {{ background:rgba(34,48,63,0.52); border:1.5px solid #7A94B0; }}
    .r-left {{ display:flex; flex-direction:column; gap:6px; }}
    .r-name {{ font-size:{row_name_px}px; font-weight:620; letter-spacing:-0.02em; color:#F7F7F8; }}
    .r-meta {{ font-family:"GeistMono",monospace; font-size:{row_meta_px}px; color:#A3A7B0; }}
    .r-right {{ display:flex; align-items:baseline; gap:18px; flex-shrink:0; }}
    .r-old {{ font-family:"GeistMono",monospace; font-size:{26 if is_vert else 24}px; color:#8C9AAA; text-decoration:line-through; }}
    .r-price {{ font-family:"GeistMono",monospace; font-size:{row_price_px}px; font-weight:700; color:#F7F7F8; letter-spacing:-0.03em; }}
    .r-row.primary .r-price {{ color:#A3B6CB; }}
    .r-foot {{ display:flex; justify-content:space-between; align-items:center; padding-top:14px; border-top:1px solid rgba(255,255,255,0.08); font-family:"GeistMono",monospace; font-size:{mono_px}px; color:#A3A7B0; margin-top:4px; }}
    .r-foot b {{ color:#F7F7F8; font-weight:600; }}

    /* Quiet sub-pixel end card */
    .end-stage {{ position:absolute; inset:0; background:radial-gradient(880px 560px at 50% 45%, rgba(122,148,176,0.16) 0%, rgba(8,9,10,0) 72%), #08090A; display:flex; flex-direction:column; align-items:center; justify-content:center; text-align:center; padding:0 {pad_x}px; }}
    .end-inner {{ display:flex; flex-direction:column; align-items:center; gap:26px; will-change:transform,opacity; }}
    .brand {{ display:inline-flex; align-items:center; gap:16px; }}
    .brand svg {{ width:{48 if is_vert else 44}px; height:{48 if is_vert else 44}px; fill:#7A94B0; }}
    .brand span {{ font-size:{38 if is_vert else 34}px; font-weight:650; letter-spacing:-0.025em; }}
    .brand .tld {{ color:#A3B6CB; font-weight:500; }}
    .end-h {{ font-size:{end_head_px}px; font-weight:700; letter-spacing:-0.04em; line-height:1.06; color:#F7F7F8; }}
    .end-s {{ font-family:"GeistMono",monospace; font-size:{24 if is_vert else 22}px; color:#A3B6CB; }}
    .cta {{ display:inline-flex; align-items:center; gap:14px; padding:22px 54px; border-radius:14px; background:#7A94B0; color:#08090A; font-family:"GeistMono",monospace; font-size:{end_cta_px}px; font-weight:750; margin-top:10px; box-shadow:0 20px 54px rgba(0,0,0,0.55); }}
    .black-fade {{ position:absolute; inset:0; background:#08090A; z-index:90; pointer-events:none; opacity:0; }}
  </style>
</head>
<body>
  <div id="root" data-composition-id="main" data-start="0" data-duration="{dur:.2f}" data-fps="30" data-width="{W}" data-height="{H}">
    <!-- SCENE 1 (0.00..4.60): Dark Walnut Boardroom — Poised silent Chairman stare (zero muted lip-flapping!) -->
    <div id="s1" class="clip layer" data-start="0.00" data-duration="4.60" data-track-index="1">
      <div id="cam1" class="cam"><video class="clip" src="assets/video/a05_verdict.mp4" data-start="0.00" data-duration="4.60" data-media-start="4.25" data-playback-rate="0.72" data-track-index="1" muted playsinline style="filter:brightness(0.86) contrast(1.04);"></video></div>
      <div class="scrim-cin"></div>
      <div class="copy-bot">
        <div id="s1-h" class="h1">You’re looking at a <em>28-cent</em> film set.</div>
        <div id="s1-m" class="mono-tag">OMNI 1.2 FLASH &middot; 8S CLIP &middot; NATIVE AUDIO</div>
      </div>
    </div>

    <!-- SCENE 2A (4.60..6.70) & 2B (6.70..8.80): Locked Blue-Hour Penthouse — Pure silent poise beats -->
    <div id="s2a" class="clip layer" data-start="4.60" data-duration="2.10" data-track-index="2">
      <div id="cam2a" class="cam"><video class="clip" src="assets/video/b01_tired.mp4" data-start="4.60" data-duration="2.10" data-media-start="5.75" data-track-index="2" muted playsinline style="object-position:{pos_b01};filter:brightness(0.88) contrast(1.04);"></video></div>
      <div class="scrim-cin"></div>
    </div>
    <div id="s2b" class="clip layer" data-start="6.70" data-duration="2.10" data-track-index="2">
      <div id="cam2b" class="cam"><video class="clip" src="assets/video/b03_stunned.mp4" data-start="6.70" data-duration="2.10" data-media-start="4.95" data-track-index="2" muted playsinline style="object-position:{pos_b03};filter:brightness(0.88) contrast(1.04);"></video></div>
      <div class="scrim-cin"></div>
    </div>
    <div id="s2-txt" class="clip copy-bot" data-start="4.60" data-duration="4.20" data-track-index="3" style="z-index:30;">
      <div id="s2-h" class="h1">Same room. Five camera angles.</div>
      <div id="s2-s" class="sub">No studio. No crew. No six-week wait.</div>
    </div>

    <!-- SCENE 3 (8.80..13.60): Exact Live Production API Pricing Receipt -->
    <div id="s3" class="clip receipt-stage" data-start="8.80" data-duration="4.80" data-track-index="1" style="z-index:25;">
      <div class="receipt-box">
        <div id="r-k" class="r-kicker">LIVE PRODUCTION API &middot; TUBEAPI.IO</div>
        <div id="r-t" class="r-title">Pay per clip, not per studio day.</div>
        <div id="r-1" class="r-row primary">
          <div class="r-left"><div class="r-name">Omni 1.2 Flash</div><div class="r-meta">8-15s video &middot; native audio &middot; 1080p</div></div>
          <div class="r-right"><span class="r-old">$2.40</span><span class="r-price">$0.28</span></div>
        </div>
        <div id="r-2" class="r-row">
          <div class="r-left"><div class="r-name">Veo 3.1 Lite</div><div class="r-meta">8,000 videos on $70 Pro plan</div></div>
          <div class="r-right"><span class="r-price">$0.0088</span></div>
        </div>
        <div id="r-3" class="r-row">
          <div class="r-left"><div class="r-name">Nano Banana Pro</div><div class="r-meta">reference-locked keyframes</div></div>
          <div class="r-right"><span class="r-price">$0.0035</span></div>
        </div>
        <div id="r-f" class="r-foot"><span>Failed renders: <b>$0.00</b></span><span>Prepaid packs from <b>$5</b></span></div>
      </div>
    </div>

    <!-- SCENE 4 (13.60..17.20): "Stop rationing retries." -->
    <div id="s4a" class="clip layer" data-start="13.60" data-duration="1.80" data-track-index="1">
      <div id="cam4a" class="cam"><video class="clip" src="assets/video/rain_city.mp4" data-start="13.60" data-duration="1.80" data-media-start="0.80" data-track-index="1" muted playsinline style="filter:brightness(0.56) contrast(1.08);"></video></div>
      <div class="scrim-cin"></div>
    </div>
    <div id="s4b" class="clip layer" data-start="15.40" data-duration="1.80" data-track-index="1">
      <div id="cam4b" class="cam"><video class="clip" src="assets/video/crate_laptop.mp4" data-start="15.40" data-duration="1.80" data-media-start="1.00" data-track-index="1" muted playsinline style="filter:brightness(0.54) contrast(1.08);"></video></div>
      <div class="scrim-cin"></div>
    </div>
    <div id="s4-txt" class="clip copy-mid" data-start="13.60" data-duration="3.60" data-track-index="3" style="z-index:35;">
      <div id="s4-h" class="h1" style="font-size:{84 if is_vert else 86}px;">Stop rationing retries.</div>
      <div id="s4-s" class="sub" style="font-size:{36 if is_vert else 34}px;">Ship ten times the shots on the same budget.</div>
    </div>

    <!-- SCENE 5 (17.20..20.40): Silky GPU End Card -->
    <div id="s5" class="clip end-stage" data-start="17.20" data-duration="3.20" data-track-index="1" style="z-index:40;">
      <div id="end-in" class="end-inner">
        <div id="e-b" class="brand"><svg viewBox="0 0 512 512">{LOGO_PATHS}</svg><span>TubeAPI<span class="tld">.io</span></span></div>
        <div id="e-h" class="end-h">Omni 1.2 from $0.28.</div>
        <div id="e-s" class="end-s">Veo 3.1 Lite from $0.0088 &middot; Prepaid from $5</div>
        <div id="e-c" class="cta"><span>tubeapi.io</span><span>&rarr;</span></div>
      </div>
    </div>

    <div id="fade-top" class="black-fade"></div>

    <hf-audio-group id="master-bus" data-fx-chain='{{"version":1,"nodes":[{{"type":"limiter","id":"lim","label":"Master Limiter","params":{{"limit":-1.5,"attack":2,"release":50,"level_out":0}}}}]}}'></hf-audio-group>
    <audio id="music" class="clip" src="assets/audio/score.mp3" data-timeline-role="music" data-audio-group="master-bus" data-start="0" data-duration="{dur:.2f}" data-track-index="8" data-volume="0.92"></audio>
    <audio id="stinger" class="clip" src="assets/sfx/logo-stingers-cinematic-logo-reveal-01.mp3" data-audio-group="master-bus" data-start="17.16" data-duration="2.60" data-track-index="9" data-volume="0.34"></audio>
  </div>
  <script>
    (function () {{
      const tl = gsap.timeline({{ paused: true }});
      // Smooth cinema fade-in & slow lens drift (no shakes, no clichés)
      tl.fromTo("#fade-top", {{ opacity: 1 }}, {{ opacity: 0, duration: 0.45, ease: "power2.out" }}, 0.0);
      tl.fromTo("#cam1", {{ scale: 1.03 }}, {{ scale: 1.085, duration: 4.60, ease: "none" }}, 0.0);
      tl.fromTo("#s1-h", {{ y: 18, opacity: 0 }}, {{ y: 0, opacity: 1, duration: 0.55, ease: "power3.out" }}, 0.30);
      tl.fromTo("#s1-m", {{ y: 12, opacity: 0 }}, {{ y: 0, opacity: 1, duration: 0.45, ease: "power3.out" }}, 1.15);

      tl.fromTo("#cam2a", {{ scale: 1.03 }}, {{ scale: 1.07, duration: 2.10, ease: "none" }}, 4.60);
      tl.fromTo("#cam2b", {{ scale: 1.03 }}, {{ scale: 1.07, duration: 2.10, ease: "none" }}, 6.70);
      tl.fromTo("#s2-h", {{ y: 18, opacity: 0 }}, {{ y: 0, opacity: 1, duration: 0.50, ease: "power3.out" }}, 4.78);
      tl.fromTo("#s2-s", {{ y: 14, opacity: 0 }}, {{ y: 0, opacity: 1, duration: 0.48, ease: "power3.out" }}, 5.65);

      // Clean staggered receipt reveal (zero dead black beat at 8.80s)
      tl.fromTo("#r-k", {{ y: 10, opacity: 0.3 }}, {{ y: 0, opacity: 1, duration: 0.28, ease: "power3.out" }}, 8.80);
      tl.fromTo("#r-t", {{ y: 14, opacity: 0.2 }}, {{ y: 0, opacity: 1, duration: 0.34, ease: "power3.out" }}, 8.86);
      tl.fromTo("#r-1", {{ y: 16, opacity: 0 }}, {{ y: 0, opacity: 1, duration: 0.34, ease: "power3.out" }}, 9.02);
      tl.fromTo("#r-2", {{ y: 16, opacity: 0 }}, {{ y: 0, opacity: 1, duration: 0.34, ease: "power3.out" }}, 9.26);
      tl.fromTo("#r-3", {{ y: 16, opacity: 0 }}, {{ y: 0, opacity: 1, duration: 0.34, ease: "power3.out" }}, 9.50);
      tl.fromTo("#r-f", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.34, ease: "power2.out" }}, 9.78);

      tl.fromTo("#cam4a", {{ scale: 1.04 }}, {{ scale: 1.09, duration: 1.80, ease: "none" }}, 13.60);
      tl.fromTo("#cam4b", {{ scale: 1.04 }}, {{ scale: 1.09, duration: 1.80, ease: "none" }}, 15.40);
      tl.fromTo("#s4-h", {{ y: 18, opacity: 0 }}, {{ y: 0, opacity: 1, duration: 0.48, ease: "power3.out" }}, 13.78);
      tl.fromTo("#s4-s", {{ y: 14, opacity: 0 }}, {{ y: 0, opacity: 1, duration: 0.48, ease: "power3.out" }}, 14.55);

      // Silky sub-pixel end card drift & breath
      tl.fromTo("#end-in", {{ scale: 0.985 }}, {{ scale: 1.015, duration: 3.20, ease: "sine.inOut" }}, 17.20);
      tl.fromTo("#e-b", {{ y: 14, opacity: 0 }}, {{ y: 0, opacity: 1, duration: 0.40, ease: "power3.out" }}, 17.28);
      tl.fromTo("#e-h", {{ y: 18, opacity: 0 }}, {{ y: 0, opacity: 1, duration: 0.44, ease: "power3.out" }}, 17.38);
      tl.fromTo("#e-s", {{ y: 14, opacity: 0 }}, {{ y: 0, opacity: 1, duration: 0.40, ease: "power3.out" }}, 17.50);
      tl.fromTo("#e-c", {{ y: 14, opacity: 0 }}, {{ y: 0, opacity: 1, duration: 0.42, ease: "power3.out" }}, 17.60);
      tl.to("#e-c", {{ scale: 1.028, duration: 0.42, yoyo: true, repeat: 1, ease: "sine.inOut" }}, 18.45);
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
    prefix = "01b" if is_vert else "01"
    return _render_hf(proj, OUT_DIR / f"{prefix}_tubeapi_28_cent_film_set_{aspect}.mp4", fade_out_s=0.65)


# ==============================================================================
# FILM 2: "THIS AD COST $1.40 TO SHOOT." — BEHIND THE PIPELINE (16:9 & 9:16, 21.0s)
# ==============================================================================
def build_pipeline_breakdown(assets: dict[str, Path], aspect: str) -> dict[str, object]:
    is_vert = aspect == "9x16"
    W, H = (1080, 1920) if is_vert else (1920, 1080)
    dur = 21.00
    proj = V6 / f"builds/pipeline_{aspect}"
    _base_stage_project(
        proj,
        assets,
        vid_keys=["a01_pitch", "a03_cfo", "a05_verdict"],
        img_keys=["kf_master", "kf_a01", "kf_a02", "kf_a03", "kf_a04", "kf_a05"],
        audio_key="score_pipeline",
        sfx_files=["impacts-punch-impact-01.mp3", "logo-stingers-cinematic-logo-reveal-01.mp3"],
    )

    pad_x = 72 if is_vert else 128
    h1_px = 74 if is_vert else 74
    mono_px = 22 if is_vert else 19
    cols = 2 if is_vert else 3
    grid_gap = 18 if is_vert else 20
    pos_a01 = "62% 40%" if is_vert else "50% 45%"
    pos_a03 = "78% 35%" if is_vert else "50% 42%"

    html = f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width={W}, height={H}" />
  <title>TubeAPI.io — $1.40 Pipeline Breakdown ({aspect})</title>
  <script src="assets/lib/gsap.min.js"></script>
  <style>
    {FONTS_CSS}
    * {{ box-sizing:border-box; margin:0; padding:0; }}
    html, body, #root {{ width:{W}px; height:{H}px; overflow:hidden; background:#08090A; color:#F7F7F8; font-family:"Inter",sans-serif; font-variant-numeric:tabular-nums; -webkit-font-smoothing:antialiased; position:relative; }}
    .layer {{ position:absolute; inset:0; overflow:hidden; }}
    .cam {{ position:absolute; inset:0; will-change:transform; }}
    .cam video, .cam img {{ width:100%; height:100%; object-fit:cover; display:block; }}
    .scrim {{ position:absolute; inset:0; background:linear-gradient(to top, rgba(8,9,10,0.90) 0%, rgba(8,9,10,0.30) 46%, rgba(8,9,10,0.45) 100%); pointer-events:none; }}
    .copy-bot {{ position:absolute; left:{pad_x}px; right:{pad_x}px; bottom:{270 if is_vert else 112}px; z-index:25; display:flex; flex-direction:column; align-items:{"center" if is_vert else "flex-start"}; text-align:{"center" if is_vert else "left"}; gap:16px; }}
    .step-top {{ position:absolute; top:{160 if is_vert else 64}px; left:{pad_x}px; right:{pad_x}px; z-index:25; display:flex; justify-content:{"center" if is_vert else "space-between"}; align-items:center; }}
    .eyebrow {{ font-family:"GeistMono",monospace; font-size:{mono_px}px; font-weight:600; letter-spacing:0.13em; color:#A3B6CB; text-transform:uppercase; }}
    .spec-pill {{ font-family:"GeistMono",monospace; font-size:{mono_px - 1}px; color:#D2D2D5; background:rgba(15,16,17,0.82); border:1px solid rgba(122,148,176,0.38); padding:8px 16px; border-radius:999px; }}
    .h1 {{ font-size:{h1_px}px; font-weight:660; letter-spacing:-0.036em; line-height:1.06; color:#F7F7F8; text-shadow:0 12px 44px rgba(0,0,0,0.9); text-wrap:balance; }}
    .h1 em {{ font-style:normal; color:#A3B6CB; }}
    .sub {{ font-family:"GeistMono",monospace; font-size:{mono_px + 1}px; color:#C3D0DE; letter-spacing:0.04em; }}

    /* Step 01: Real Locked-Room Keyframe Sheet Showcase */
    .grid-stage {{ position:absolute; inset:0; background:#08090A; display:flex; flex-direction:column; justify-content:center; padding:{220 if is_vert else 120}px {pad_x}px {240 if is_vert else 110}px; gap:28px; }}
    .kf-grid {{ display:grid; grid-template-columns:repeat({cols}, 1fr); gap:{grid_gap}px; width:100%; }}
    .kf-card {{ position:relative; border-radius:12px; overflow:hidden; border:1.5px solid rgba(255,255,255,0.10); aspect-ratio:16/9; background:#0F1011; }}
    .kf-card.anchor {{ border-color:#7A94B0; }}
    .kf-card img {{ width:100%; height:100%; object-fit:cover; display:block; }}
    .kf-lbl {{ position:absolute; left:12px; bottom:10px; font-family:"GeistMono",monospace; font-size:{15 if is_vert else 14}px; color:#F7F7F8; background:rgba(8,9,10,0.78); padding:4px 10px; border-radius:6px; letter-spacing:0.06em; }}

    /* Step 03: Restrained 4-line Real API Terminal */
    .term-stage {{ position:absolute; inset:0; background:radial-gradient(960px 640px at 50% 45%, rgba(122,148,176,0.12) 0%, rgba(8,9,10,0) 70%), #08090A; display:flex; flex-direction:column; align-items:center; justify-content:center; padding:0 {pad_x}px; gap:30px; }}
    .term-card {{ width:100%; max-width:{936 if is_vert else 1160}px; background:#0F1011; border:1px solid rgba(255,255,255,0.10); border-radius:20px; padding:{44 if is_vert else 46}px {38 if is_vert else 52}px; font-family:"GeistMono",monospace; box-shadow:0 30px 90px rgba(0,0,0,0.65); }}
    .t-ep {{ font-size:{22 if is_vert else 27}px; color:#F7F7F8; font-weight:600; padding-bottom:26px; border-bottom:1px solid rgba(255,255,255,0.08); margin-bottom:26px; white-space:nowrap; }}
    .t-ep span {{ color:#7A94B0; font-weight:700; margin-right:12px; }}
    .t-line {{ display:flex; justify-content:space-between; align-items:center; padding:16px 0; font-size:{24 if is_vert else 26}px; border-bottom:1px solid rgba(255,255,255,0.05); gap:16px; }}
    .t-line:last-child {{ border-bottom:none; padding-bottom:0; }}
    .t-k {{ color:#D2D2D5; }}
    .t-k em {{ font-style:normal; color:#A3B6CB; font-size:{20 if is_vert else 21}px; margin-left:10px; }}
    .t-v {{ color:#F7F7F8; font-weight:700; white-space:nowrap; }}
    .t-v.acc {{ color:#A3B6CB; }}
    .t-v.ok {{ color:#6FBF8E; }}

    /* End Lockup */
    .end-stage {{ position:absolute; inset:0; background:radial-gradient(880px 560px at 50% 45%, rgba(122,148,176,0.16) 0%, rgba(8,9,10,0) 72%), #08090A; display:flex; flex-direction:column; align-items:center; justify-content:center; text-align:center; padding:0 {pad_x}px; }}
    .end-inner {{ display:flex; flex-direction:column; align-items:center; gap:26px; will-change:transform,opacity; }}
    .brand {{ display:inline-flex; align-items:center; gap:16px; }}
    .brand svg {{ width:{48 if is_vert else 44}px; height:{48 if is_vert else 44}px; fill:#7A94B0; }}
    .brand span {{ font-size:{38 if is_vert else 34}px; font-weight:650; letter-spacing:-0.025em; }}
    .brand .tld {{ color:#A3B6CB; font-weight:500; }}
    .end-h {{ font-size:{78 if is_vert else 82}px; font-weight:700; letter-spacing:-0.04em; line-height:1.06; color:#F7F7F8; }}
    .end-s {{ font-family:"GeistMono",monospace; font-size:{24 if is_vert else 22}px; color:#A3B6CB; }}
    .cta {{ display:inline-flex; align-items:center; gap:14px; padding:22px 54px; border-radius:14px; background:#7A94B0; color:#08090A; font-family:"GeistMono",monospace; font-size:{38 if is_vert else 34}px; font-weight:750; margin-top:8px; box-shadow:0 20px 54px rgba(0,0,0,0.55); }}
    .black-fade {{ position:absolute; inset:0; background:#08090A; z-index:90; pointer-events:none; opacity:0; }}
  </style>
</head>
<body>
  <div id="root" data-composition-id="main" data-start="0" data-duration="{dur:.2f}" data-fps="30" data-width="{W}" data-height="{H}">
    <!-- HOOK (0.00..4.10): Wide Boardroom Anchor -> Live Omni 1.2 Motion -->
    <div id="p0a" class="clip layer" data-start="0.00" data-duration="2.00" data-track-index="1">
      <div id="cam0a" class="cam"><img src="assets/img/kf_master.png" alt="" style="filter:brightness(0.84) contrast(1.04);" /></div>
      <div class="scrim"></div>
    </div>
    <div id="p0b" class="clip layer" data-start="2.00" data-duration="2.10" data-track-index="1">
      <div id="cam0b" class="cam"><video class="clip" src="assets/video/a01_pitch.mp4" data-start="2.00" data-duration="2.10" data-media-start="5.82" data-playback-rate="0.92" data-track-index="1" muted playsinline style="object-position:{pos_a01};filter:brightness(0.86) contrast(1.04);"></video></div>
      <div class="scrim"></div>
    </div>
    <div id="p0-txt" class="clip copy-bot" data-start="0.00" data-duration="4.10" data-track-index="3" style="z-index:30;">
      <div id="p0-h" class="h1">This ad cost <em>$1.40</em> to shoot.</div>
      <div id="p0-s" class="sub">5 OMNI 1.2 CLIPS &times; $0.28 &middot; 100% API PIPELINE</div>
    </div>

    <!-- STEP 01 (4.10..8.50): Lock the Room — Real 6-Angle Nano Banana Pro Keyframe Sheet -->
    <div id="p1" class="clip grid-stage" data-start="4.10" data-duration="4.40" data-track-index="1" style="z-index:20;">
      <div style="display:flex;justify-content:space-between;align-items:flex-end;gap:16px;flex-wrap:wrap;">
        <div>
          <div id="p1-e" class="eyebrow" style="margin-bottom:10px;">01 / LOCK THE ROOM</div>
          <div id="p1-h" class="h1" style="font-size:{54 if is_vert else 52}px;text-shadow:none;">One room anchor. Five camera angles.</div>
        </div>
        <div id="p1-sp" class="spec-pill">Nano Banana Pro &middot; $0.0035 / still</div>
      </div>
      <div class="kf-grid">
        <div id="kf0" class="kf-card anchor"><img src="assets/img/kf_master.png" alt="" /><div class="kf-lbl">ROOM ANCHOR</div></div>
        <div id="kf1" class="kf-card"><img src="assets/img/kf_a01.png" alt="" /><div class="kf-lbl">ANGLE 01</div></div>
        <div id="kf2" class="kf-card"><img src="assets/img/kf_a02.png" alt="" /><div class="kf-lbl">ANGLE 02</div></div>
        <div id="kf3" class="kf-card"><img src="assets/img/kf_a03.png" alt="" /><div class="kf-lbl">ANGLE 03</div></div>
        <div id="kf4" class="kf-card"><img src="assets/img/kf_a04.png" alt="" /><div class="kf-lbl">ANGLE 04</div></div>
        <div id="kf5" class="kf-card"><img src="assets/img/kf_a05.png" alt="" /><div class="kf-lbl">ANGLE 05</div></div>
      </div>
    </div>

    <!-- STEP 02 (8.50..13.40): Animate on Omni 1.2 — ALL 3 shots in the EXACT SAME BOARDROOM from Step 01 (silent poise!) -->
    <div id="p2a" class="clip layer" data-start="8.50" data-duration="1.65" data-track-index="1">
      <div id="cam2a" class="cam"><video class="clip" src="assets/video/a05_verdict.mp4" data-start="8.50" data-duration="1.65" data-media-start="4.35" data-track-index="1" muted playsinline style="filter:brightness(0.88) contrast(1.04);"></video></div>
      <div class="scrim"></div>
    </div>
    <div id="p2b" class="clip layer" data-start="10.15" data-duration="1.60" data-track-index="1">
      <div id="cam2b" class="cam"><video class="clip" src="assets/video/a03_cfo.mp4" data-start="10.15" data-duration="1.60" data-media-start="6.28" data-playback-rate="0.90" data-track-index="1" muted playsinline style="object-position:{pos_a03};filter:brightness(0.88) contrast(1.04);"></video></div>
      <div class="scrim"></div>
    </div>
    <div id="p2c" class="clip layer" data-start="11.75" data-duration="1.65" data-track-index="1">
      <div id="cam2c" class="cam"><video class="clip" src="assets/video/a01_pitch.mp4" data-start="11.75" data-duration="1.65" data-media-start="5.82" data-track-index="1" muted playsinline style="object-position:{pos_a01};filter:brightness(0.88) contrast(1.04);"></video></div>
      <div class="scrim"></div>
    </div>
    <div id="p2-ui" class="clip layer" data-start="8.50" data-duration="4.90" data-track-index="3" style="z-index:30;pointer-events:none;">
      <div class="step-top"><div class="eyebrow">02 / ANIMATE ON OMNI 1.2</div>{"" if is_vert else '<div class="spec-pill">Omni 1.2 Flash &middot; $0.28 / 8s</div>'}</div>
      <div class="copy-bot">
        <div id="p2-h" class="h1">Same room. Real motion. Native audio.</div>
        <div id="p2-s" class="sub">OMNI 1.2 FLASH &middot; 8S TO 15S &middot; $0.28 PER CLIP</div>
      </div>
    </div>

    <!-- STEP 03 (13.40..17.80): Restrained 4-Line Production API Call -->
    <div id="p3" class="clip term-stage" data-start="13.40" data-duration="4.40" data-track-index="1" style="z-index:25;">
      <div id="p3-e" class="eyebrow">03 / ONE KEY FOR YOUR PIPELINE</div>
      <div id="p3-card" class="term-card">
        <div id="tl0" class="t-ep"><span>POST</span>api.tubeapi.io/v1/video/generations</div>
        <div id="tl1" class="t-line"><div class="t-k">omni-1.2-flash <em>8s + audio</em></div><div class="t-v acc">$0.28</div></div>
        <div id="tl2" class="t-line"><div class="t-k">veo-3.1-lite <em>Pro allowance</em></div><div class="t-v">$0.0088</div></div>
        <div id="tl3" class="t-line"><div class="t-k">nano-banana-pro <em>keyframes</em></div><div class="t-v">$0.0035</div></div>
        <div id="tl4" class="t-line"><div class="t-k">failed_renders</div><div class="t-v ok">$0.00</div></div>
      </div>
      <div id="p3-s" class="sub">PREPAID PACKS FROM $5 &middot; NO SUBSCRIPTION REQUIRED</div>
    </div>

    <!-- END LOCKUP (17.80..21.00) -->
    <div id="p4" class="clip end-stage" data-start="17.80" data-duration="3.20" data-track-index="1" style="z-index:40;">
      <div id="end-in" class="end-inner">
        <div id="e-b" class="brand"><svg viewBox="0 0 512 512">{LOGO_PATHS}</svg><span>TubeAPI<span class="tld">.io</span></span></div>
        <div id="e-h" class="end-h">Build your own studio.</div>
        <div id="e-s" class="end-s">Omni 1.2 &middot; Veo 3.1 &middot; Nano Banana</div>
        <div id="e-c" class="cta"><span>tubeapi.io</span><span>&rarr;</span></div>
      </div>
    </div>

    <div id="fade-top" class="black-fade"></div>

    <hf-audio-group id="master-bus" data-fx-chain='{{"version":1,"nodes":[{{"type":"limiter","id":"lim","label":"Master Limiter","params":{{"limit":-1.5,"attack":2,"release":50,"level_out":0}}}}]}}'></hf-audio-group>
    <audio id="music" class="clip" src="assets/audio/score.mp3" data-timeline-role="music" data-audio-group="master-bus" data-start="0" data-duration="{dur:.2f}" data-track-index="8" data-volume="0.92"></audio>
    <audio id="sfx-drop" class="clip" src="assets/sfx/impacts-punch-impact-01.mp3" data-audio-group="master-bus" data-start="8.50" data-duration="0.60" data-track-index="9" data-volume="0.32"></audio>
    <audio id="stinger" class="clip" src="assets/sfx/logo-stingers-cinematic-logo-reveal-01.mp3" data-audio-group="master-bus" data-start="17.75" data-duration="2.60" data-track-index="10" data-volume="0.34"></audio>
  </div>
  <script>
    (function () {{
      const tl = gsap.timeline({{ paused: true }});
      tl.fromTo("#fade-top", {{ opacity: 1 }}, {{ opacity: 0, duration: 0.40, ease: "power2.out" }}, 0.0);
      tl.fromTo("#cam0a", {{ scale: 1.02 }}, {{ scale: 1.07, duration: 2.00, ease: "none" }}, 0.0);
      tl.fromTo("#cam0b", {{ scale: 1.03 }}, {{ scale: 1.08, duration: 2.10, ease: "none" }}, 2.00);
      tl.fromTo("#p0-h", {{ y: 18, opacity: 0 }}, {{ y: 0, opacity: 1, duration: 0.50, ease: "power3.out" }}, 0.22);
      tl.fromTo("#p0-s", {{ y: 12, opacity: 0 }}, {{ y: 0, opacity: 1, duration: 0.45, ease: "power3.out" }}, 0.85);

      // Step 01 staggered room-angle reveals (zero dead black frame at 4.10s!)
      tl.fromTo("#p1-e", {{ y: 8, opacity: 0.35 }}, {{ y: 0, opacity: 1, duration: 0.26, ease: "power3.out" }}, 4.10);
      tl.fromTo("#p1-h", {{ y: 12, opacity: 0.25 }}, {{ y: 0, opacity: 1, duration: 0.32, ease: "power3.out" }}, 4.14);
      tl.fromTo("#p1-sp", {{ opacity: 0.2 }}, {{ opacity: 1, duration: 0.32, ease: "power2.out" }}, 4.22);
      for (let i = 0; i < 6; i++) {{
        tl.fromTo(`#kf${{i}}`, {{ y: 16, opacity: 0, scale: 0.97 }}, {{ y: 0, opacity: 1, scale: 1, duration: 0.32, ease: "power3.out" }}, 4.16 + i * 0.18);
      }}

      // Step 02 animated cinema cuts
      tl.fromTo("#cam2a", {{ scale: 1.03 }}, {{ scale: 1.075, duration: 1.65, ease: "none" }}, 8.50);
      tl.fromTo("#cam2b", {{ scale: 1.03 }}, {{ scale: 1.075, duration: 1.60, ease: "none" }}, 10.15);
      tl.fromTo("#cam2c", {{ scale: 1.03 }}, {{ scale: 1.075, duration: 1.65, ease: "none" }}, 11.75);
      tl.fromTo("#p2-h", {{ y: 16, opacity: 0 }}, {{ y: 0, opacity: 1, duration: 0.45, ease: "power3.out" }}, 8.65);
      tl.fromTo("#p2-s", {{ y: 12, opacity: 0 }}, {{ y: 0, opacity: 1, duration: 0.42, ease: "power3.out" }}, 9.25);

      // Step 03 clean 4-line API card
      tl.fromTo("#p3-e", {{ y: 10, opacity: 0 }}, {{ y: 0, opacity: 1, duration: 0.35, ease: "power3.out" }}, 13.52);
      tl.fromTo("#p3-card", {{ y: 18, opacity: 0 }}, {{ y: 0, opacity: 1, duration: 0.42, ease: "power3.out" }}, 13.66);
      for (let i = 1; i <= 4; i++) {{
        tl.fromTo(`#tl${{i}}`, {{ x: -10, opacity: 0 }}, {{ x: 0, opacity: 1, duration: 0.32, ease: "power3.out" }}, 13.92 + (i - 1) * 0.24);
      }}
      tl.fromTo("#p3-s", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.40, ease: "power2.out" }}, 15.10);

      // End card
      tl.fromTo("#end-in", {{ scale: 0.985 }}, {{ scale: 1.015, duration: 3.20, ease: "sine.inOut" }}, 17.80);
      tl.fromTo("#e-b", {{ y: 14, opacity: 0 }}, {{ y: 0, opacity: 1, duration: 0.40, ease: "power3.out" }}, 17.88);
      tl.fromTo("#e-h", {{ y: 18, opacity: 0 }}, {{ y: 0, opacity: 1, duration: 0.44, ease: "power3.out" }}, 17.98);
      tl.fromTo("#e-s", {{ y: 14, opacity: 0 }}, {{ y: 0, opacity: 1, duration: 0.40, ease: "power3.out" }}, 18.10);
      tl.fromTo("#e-c", {{ y: 14, opacity: 0 }}, {{ y: 0, opacity: 1, duration: 0.42, ease: "power3.out" }}, 18.20);
      tl.to("#e-c", {{ scale: 1.028, duration: 0.42, yoyo: true, repeat: 1, ease: "sine.inOut" }}, 19.05);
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
    return _render_hf(proj, OUT_DIR / f"{prefix}_tubeapi_pipeline_140_breakdown_{aspect}.mp4", fade_out_s=0.65)


# ==============================================================================
# FILM 4: "OMNI 1.2 · $0.28" FAST-SCROLL KINETIC CUT (1:1 & 9:16, 10.6s)
# ==============================================================================
def build_omni12_kinetic(assets: dict[str, Path], aspect: str) -> dict[str, object]:
    is_vert = aspect == "9x16"
    W, H = (1080, 1920) if is_vert else (1080, 1080)
    proj = V6 / f"builds/omni12_kinetic_{aspect}"
    _base_stage_project(
        proj,
        assets,
        vid_keys=["rain_city", "warehouse", "crate_laptop", "trattoria", "cash_laptop"],
        img_keys=["kf_master", "kf_b_master"],
        audio_key="score_kinetic",
        sfx_files=[
            "transitions-fast-swish-01.mp3",
            "transitions-noise-sweep-up-02.mp3",
            "impacts-punch-impact-01.mp3",
            "logo-stingers-cinematic-logo-reveal-01.mp3",
        ],
        include_3d=True,
    )

    t_drop, t_b2, t_b3, t_b4, t_b5, t_lock, total_dur = 2.860, 4.063, 5.248, 6.455, 7.616, 8.824, 10.600
    all_beats = [2.860, 3.483, 4.063, 4.644, 5.248, 5.851, 6.455, 7.036, 7.616, 8.220, 8.824, 9.404]

    edit_css = f"""
{FONTS_CSS}
#root {{ position:absolute; inset:0; width:100%; height:100%; overflow:hidden; background:#08090A; color:#F7F7F8; font-family:"Inter",sans-serif; font-variant-numeric:tabular-nums; -webkit-font-smoothing:antialiased; }}
.stage, .shot, .cam {{ position:absolute; inset:0; }}
.shot video, .shot img {{ position:absolute; inset:0; width:100%; height:100%; object-fit:cover; }}
.vig {{ position:absolute; inset:0; z-index:450; pointer-events:none; background:radial-gradient(ellipse at center, rgba(8,9,10,0.38) 12%, rgba(8,9,10,0.92) 96%); }}
.flash {{ position:absolute; inset:0; z-index:900; pointer-events:none; }}
.t {{ position:absolute; inset:0; display:flex; flex-direction:column; align-items:center; justify-content:center; padding:64px; z-index:520; text-align:center; pointer-events:none; }}
.t > div {{ position:relative; display:flex; flex-direction:column; align-items:center; justify-content:center; gap:20px; }}
.hero-strike {{ position:relative; font-size:{204 if is_vert else 214}px; font-weight:800; letter-spacing:-0.055em; line-height:0.95; color:#F7F7F8; text-shadow:0 16px 56px rgba(0,0,0,0.95); }}
.strike-bar {{ position:absolute; left:-5%; right:-5%; top:50%; height:14px; border-radius:999px; background:#7A94B0; transform-origin:left center; transform:translateY(-50%) scaleX(0); box-shadow:0 0 28px rgba(122,148,176,0.55); }}
.hero-sub {{ font-size:{66 if is_vert else 70}px; font-weight:650; letter-spacing:-0.035em; color:#E8E8EC; text-shadow:0 12px 44px rgba(0,0,0,0.96); }}
.hero-price {{ font-size:{256 if is_vert else 276}px; font-weight:800; letter-spacing:-0.06em; line-height:0.90; color:#A3B6CB; text-shadow:0 16px 64px rgba(0,0,0,0.98); }}
.hero-price-sm {{ font-size:{182 if is_vert else 198}px; font-weight:800; letter-spacing:-0.055em; line-height:0.92; color:#F7F7F8; text-shadow:0 16px 64px rgba(0,0,0,0.98); }}
.hero-word {{ font-size:{92 if is_vert else 98}px; font-weight:800; letter-spacing:-0.045em; line-height:1.00; color:#F7F7F8; text-shadow:0 14px 52px rgba(0,0,0,0.98); }}
.hero-word.accent {{ color:#A3B6CB; }}
.ctx {{ font-family:"GeistMono",monospace; font-size:{30 if is_vert else 32}px; font-weight:600; letter-spacing:0.12em; color:#E4EAF1; background:rgba(8,9,10,0.72); border:1px solid rgba(122,148,176,0.45); padding:10px 24px; border-radius:999px; text-transform:uppercase; }}
"""

    body: list[str] = []
    js: list[str] = []
    n = 0

    def add_vid(key: str, a: float, b: float, off: float = 0.6, rate: float = 1.0, bri: float = 0.44, move: str = "Z") -> None:
        nonlocal n
        n += 1
        pid, vid = f"p{n}", f"v{n}"
        ra = f' data-playback-rate="{rate:.2f}"' if abs(rate - 1.0) > 0.02 else ""
        body.append(
            f'<div class="shot" style="z-index:{10+n}"><div class="cam" id="{pid}">'
            f'<video id="{vid}" class="clip" src="assets/video/{key}.mp4" data-start="{a:.4f}" data-duration="{b-a:.4f}" '
            f'data-media-start="{off:.2f}"{ra} data-track-index="{n%2}" style="filter:brightness({bri:.2f}) saturate(0.55) contrast(1.14);" muted playsinline></video></div></div>'
        )
        js.append(f'slowPush("{pid}", {a:.4f}, {b-a:.4f}, 1.05, 1.14);' if move == "SLOW" else f'whip("{pid}", {a:.4f}, {b-a:.4f}, "{move}");')

    def add_img(key: str, a: float, b: float, bri: float = 0.46, move: str = "Z") -> None:
        nonlocal n
        n += 1
        pid = f"p{n}"
        body.append(
            f'<div class="shot" style="z-index:{10+n}"><div class="cam" id="{pid}">'
            f'<img class="clip" src="assets/img/{key}.png" data-start="{a:.4f}" data-duration="{b-a:.4f}" '
            f'data-track-index="{n%2}" style="filter:brightness({bri:.2f}) saturate(0.70) contrast(1.12);" alt="" /></div></div>'
        )
        js.append(f'whip("{pid}", {a:.4f}, {b-a:.4f}, "{move}");')

    def add_txt(a: float, b: float, inner: str) -> None:
        nonlocal n
        n += 1
        tid, iid = f"t{n}", f"ti{n}"
        body.append(f'<div id="{tid}" class="clip t" data-start="{a:.4f}" data-duration="{b-a:.4f}" data-track-index="4"><div id="{iid}">{inner}</div></div>')
        js.append(f'slam("{iid}", {a:.4f});')

    def add_flash(a: float, d: float = 0.045, col: str = "#F7F7F8") -> None:
        nonlocal n
        n += 1
        body.append(f'<div id="fl{n}" class="clip flash" data-start="{a:.4f}" data-duration="{d:.4f}" data-track-index="6" style="background:{col};"></div>')

    # 100% REAL LIVE PRODUCTION CONTEXT — ZERO FAKE "EVERY MODEL", ZERO NVIDIA!
    add_vid("rain_city", 0.000, 1.440, off=0.6, rate=0.90, bri=0.40, move="SLOW")
    add_txt(0.000, 1.440, '<div class="hero-strike">$2.40<div id="strike-line" class="strike-bar"></div></div><div class="ctx">TYPICAL VIDEO API</div>')
    js.append('tl.to("#strike-line", { scaleX: 1, duration: 0.22, ease: "power3.out" }, 0.62);')

    add_vid("warehouse", 1.440, t_drop - 0.060, off=1.0, rate=1.0, bri=0.44, move="SLOW")
    add_txt(1.440, t_drop - 0.060, '<div class="hero-sub">For one 8s AI clip.</div>')
    add_flash(t_drop - 0.060, 0.060, "#08090A")

    add_flash(t_drop, 0.045, "#F7F7F8")
    add_vid("crate_laptop", t_drop, t_b2, off=0.7, rate=1.35, bri=0.46, move="Z")
    add_txt(t_drop, t_b2, '<div class="hero-price">$0.28</div><div class="ctx">OMNI 1.2 FLASH &middot; 8S + AUDIO</div>')

    add_vid("trattoria", t_b2, t_b3, off=1.2, rate=1.35, bri=0.46, move="L")
    add_txt(t_b2, t_b3, '<div class="hero-word">STOP RATIONING<br/>RETRIES.</div>')

    add_flash(t_b3, 0.040, "#F7F7F8")
    add_vid("cash_laptop", t_b3, t_b4, off=1.0, rate=1.40, bri=0.46, move="R")
    add_txt(t_b3, t_b4, '<div class="hero-price-sm">$0.0088</div><div class="ctx">VEO 3.1 LITE &middot; PRO</div>')

    add_img("kf_master", t_b4, t_b5, bri=0.46, move="Z")
    add_txt(t_b4, t_b5, '<div class="hero-price" style="color:#6FBF8E;">$0.00</div><div class="ctx">ON FAILED RENDERS</div>')

    add_flash(t_b5, 0.040, "#F7F7F8")
    add_img("kf_b_master", t_b5, t_lock, bri=0.48, move="L")
    add_txt(t_b5, t_lock - 0.05, '<div class="hero-word accent">OMNI 1.2<br/>VEO 3.1</div><div class="ctx">NANO BANANA PRO</div>')
    js.append(f'tl.to("#edit-stage", {{ scale: 1.14, opacity: 0.12, duration: 0.14, ease: "power3.in" }}, {t_lock - 0.14:.4f});')
    add_flash(t_lock - 0.040, 0.040, "#7A94B0")

    edit_doc = f"""<template>
  <style>{edit_css}</style>
  <div id="root" data-composition-id="edit" data-width="{W}" data-height="{H}" data-duration="{t_lock:.4f}">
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
        const dx = dir === "L" ? 44 : dir === "R" ? -44 : 0;
        tl.fromTo(el, {{ scale: 1.20, x: dx }}, {{ scale: 1.07, x: 0, duration: Math.min(0.18, dur * 0.30), ease: "power4.out", immediateRender: false }}, t);
        if (dur > 0.25) tl.to(el, {{ scale: 1.13, duration: Math.max(0.08, dur - 0.20), ease: "none" }}, t + Math.min(0.18, dur * 0.30));
      }}
      function slowPush(id, t, dur, s0, s1) {{
        tl.fromTo($(id), {{ scale: s0 }}, {{ scale: s1, duration: dur, ease: "none", immediateRender: false }}, t);
      }}
      function slam(id, t) {{
        tl.fromTo($(id), {{ scale: 1.18, opacity: 0.15 }}, {{ scale: 1, opacity: 1, duration: 0.14, ease: "power4.out", immediateRender: false }}, t);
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

    end_dur = total_dur - t_lock
    local_beats = [round(b - t_lock, 3) for b in all_beats if b >= t_lock]
    cam_y = -1.75 if is_vert else -1.05
    cam_z0, cam_z1 = (22.4, 16.2) if is_vert else (18.8, 13.8)
    bot_pos = 310 if is_vert else 96

    end3d_doc = f"""<template>
  <style>
    {FONTS_CSS}
    #root {{ position:absolute; inset:0; width:100%; height:100%; overflow:hidden; background:#08090A; font-family:"Inter",sans-serif; color:#F7F7F8; -webkit-font-smoothing:antialiased; }}
    #gl-end {{ position:absolute; inset:0; width:100%; height:100%; z-index:1; }}
    .scrim {{ position:absolute; left:0; right:0; bottom:0; height:{540 if is_vert else 360}px; z-index:9; pointer-events:none; background:linear-gradient(to top, rgba(8,9,10,0.96) 0%, rgba(8,9,10,0.70) 58%, rgba(8,9,10,0) 100%); }}
    .end-bot {{ position:absolute; left:64px; right:64px; bottom:{bot_pos}px; z-index:10; display:flex; flex-direction:column; align-items:center; gap:20px; text-align:center; }}
    .url {{ padding:28px 78px; border-radius:18px; background:#7A94B0; color:#08090A; font-family:"GeistMono",monospace; font-size:52px; font-weight:800; white-space:nowrap; box-shadow:0 24px 64px rgba(0,0,0,0.88); will-change:transform; }}
    .sub {{ font-family:"GeistMono",monospace; font-size:24px; font-weight:500; letter-spacing:0.08em; color:#A3B6CB; }}
  </style>
  <div id="root" data-composition-id="end3d" data-width="{W}" data-height="{H}" data-duration="{end_dur:.4f}">
    <div id="gl-end" data-layout-allow-overflow="true"></div>
    <div id="end-lock" class="clip" data-start="0.0000" data-duration="{end_dur:.4f}" style="position:absolute;inset:0;z-index:10;">
      <div class="scrim"></div>
      <div id="end-in" class="end-bot">
        <div id="cta-btn" class="url">tubeapi.io &rarr;</div>
        <div class="sub">Starts at $5 &middot; No subscription</div>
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
        finish.uniforms.uFlash.value = t < 0.12 ? 0.35 * Math.exp(-t / 0.04) : 0;
        finish.uniforms.uAberr.value = 0.001 + 0.003 * kick;
        bloom.strength = 0.14 + 0.07 * kick;
        S.w1Group.visible = false; S.w3Group.visible = false; S.w2Group.visible = true;
        S.updateMosaic(t, {{ startT: -2.0, wallT: -1.0, flipT: -1.0, lockT: 0.0, maskA: "maskCrest", maskB: "maskCrest", beats: BEATS, dimOnLock: 0.20 }});
        const lp = E.outExpo(E.lin(t, 0.0, 0.45));
        camera.position.set(0, {cam_y}, E.mix({cam_z0}, {cam_z1}, lp) - 0.25 * kick);
        camera.lookAt(0, {cam_y}, 0);
        camera.fov = 38 - 1.4 * kick;
        S.setEndCrest(t, 0.0, BEATS);
        camera.updateProjectionMatrix();
        S.render(t);
      }}
      const tl = gsap.timeline({{ paused: true }});
      const clock = {{ t: 0 }};
      tl.fromTo(clock, {{ t: 0 }}, {{ t: DUR, duration: DUR, ease: "none", immediateRender: false, onUpdate: () => renderAt(clock.t) }}, 0);
      tl.fromTo("#end-in", {{ y: 24, opacity: 0 }}, {{ y: 0, opacity: 1, duration: 0.26, ease: "power3.out" }}, 0.04);
      tl.to("#cta-btn", {{ scale: 1.035, duration: 0.18, yoyo: true, repeat: 1, ease: "power2.out" }}, 0.56);
      window.addEventListener("hf-seek", (e) => {{ const lt = e.detail.time - COMP_START; if (lt >= -0.05 && lt <= DUR + 0.05) renderAt(lt); }});
      window.__hf = window.__hf || {{}}; window.__hf.buildReady = window.__hf.buildReady || {{}};
      window.__hf.buildReady["end3d"] = Promise.all(S.pending).then(() => renderAt(0));
      window.__timelines = window.__timelines || {{}}; window.__timelines["end3d"] = tl;
    }})();
  </script>
</template>
"""
    (proj / "compositions/end3d.html").write_text(end3d_doc, encoding="utf-8")

    sfx_list = [
        ("sfx-slash", "transitions-fast-swish-01.mp3", 0.60, 0.35, 0.40),
        ("sfx-rise", "transitions-noise-sweep-up-02.mp3", 1.52, 1.32, 0.34),
        ("sfx-drop1", "impacts-punch-impact-01.mp3", t_drop, 0.55, 0.54),
        ("sfx-b2", "impacts-punch-impact-01.mp3", t_b2, 0.45, 0.40),
        ("sfx-b3", "impacts-punch-impact-01.mp3", t_b3, 0.55, 0.50),
        ("sfx-b4", "impacts-punch-impact-01.mp3", t_b4, 0.45, 0.40),
        ("sfx-b5", "impacts-punch-impact-01.mp3", t_b5, 0.55, 0.50),
        ("sfx-lock", "logo-stingers-cinematic-logo-reveal-01.mp3", t_lock - 0.04, 1.80, 0.54),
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
  <meta name="viewport" content="width={W}, height={H}" />
  <title>TubeAPI.io — Omni 1.2 Kinetic ({aspect})</title>
  <script src="assets/lib/gsap.min.js"></script>
  <script src="assets/lib/motion.js"></script>
  <script src="assets/lib/three-bundle.js"></script>
  <script src="assets/lib/dreamina-mosaic.js"></script>
  <script src="assets/lib/epic-world-engine.js"></script>
  <style>
    * {{ margin:0; padding:0; box-sizing:border-box; }}
    html, body, #root {{ width:{W}px; height:{H}px; overflow:hidden; background:#08090A; position:relative; }}
  </style>
</head>
<body>
  <div id="root" data-composition-id="main" data-start="0" data-duration="{total_dur:.4f}" data-fps="30" data-width="{W}" data-height="{H}">
    <div id="edit" data-composition-id="edit" data-composition-src="compositions/edit.html" data-start="0.0000" data-duration="{t_lock:.4f}" data-track-index="1" data-track-kind="graphics" style="position:absolute;inset:0;z-index:1;"></div>
    <div id="end3d" data-composition-id="end3d" data-composition-src="compositions/end3d.html" data-start="{t_lock:.4f}" data-duration="{end_dur:.4f}" data-track-index="2" data-track-kind="graphics" style="position:absolute;inset:0;z-index:2;"></div>
    <hf-audio-group id="master-bus" data-fx-chain='{{"version":1,"nodes":[{{"type":"limiter","id":"lim","label":"Master Limiter","params":{{"limit":-1.5,"attack":2,"release":50,"level_out":0}}}}]}}'></hf-audio-group>
    <audio id="music" class="clip" src="assets/audio/score.mp3" data-timeline-role="music" data-audio-group="master-bus" data-start="0" data-duration="{total_dur:.4f}" data-track-index="8" data-volume="0.90"></audio>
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
    prefix = "04b" if is_vert else "04"
    return _render_hf(proj, OUT_DIR / f"{prefix}_tubeapi_omni12_kinetic_{aspect}.mp4", fade_out_s=0.45)


def main() -> None:
    targets = sys.argv[1:] or ["filmset_16x9", "filmset_9x16", "pipeline_16x9", "pipeline_9x16", "kinetic_1x1", "kinetic_9x16"]
    assets = ensure_cached_assets()
    for t in targets:
        if t == "filmset_16x9":
            build_filmset_proof(assets, "16x9")
        elif t == "filmset_9x16":
            build_filmset_proof(assets, "9x16")
        elif t == "pipeline_16x9":
            build_pipeline_breakdown(assets, "16x9")
        elif t == "pipeline_9x16":
            build_pipeline_breakdown(assets, "9x16")
        elif t == "kinetic_1x1":
            build_omni12_kinetic(assets, "1x1")
        elif t == "kinetic_9x16":
            build_omni12_kinetic(assets, "9x16")
        else:
            raise ValueError(f"Unknown target: {t}")


if __name__ == "__main__":
    main()
