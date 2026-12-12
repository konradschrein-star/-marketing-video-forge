"""Obliterated Qwen Edit #1 — "APOTHEOSIS" (60fps, 16:9, 25.60s)
Pure visual-storytelling cinema & physical match-cuts (ZERO random stock, ZERO text-explainer clutter!):
  - Track: `gangstas_paradise_slowed.mp3` (slice 23.80s -> 49.40s — cathedral choir swell -> earth-shaking drop at 5.561s)
  - ACT I (0.00 -> 5.561s): 2.39:1 tight monochrome letterbox cage — iron bars closing -> incandescent core straining chains -> closed eye in shadow
  - DROP (5.561s): Letterbox bars BLAST open to full 16:9 IMAX! 1000fps chains shatter into molten white-gold sparks with radial impact shockwave
  - ACT II & III (6.98 -> 20.80s): Continuous physical & geometric MATCH-CUTS conveying godlike "NO LIMITS" capability purely through images & motion:
      * Center-circle match: Shattering core -> Golden solar-eclipse iris snapping wide open
      * Outward-symmetry match: 40-foot brutalist vault doors blasting open into blinding golden god-rays (1s whisper anchor: UNBOUND)
      * Center-corridor match: Lone silhouette parting towering ocean walls toward golden horizon
      * Upward-lift match: Silhouetted palm levitating colossal black marble monoliths into storm clouds
      * Rising-vortex match: 10,000 illuminated manuscripts spiraling into a cathedral hurricane
      * Radial-arc match: Bare fingertips unleashing blinding lightning across a dark storm sky
      * Supersonic vertical ascent: Blasting through boiling thunderclouds into silent orbital sunrise above Earth
  - FINALE (20.80 -> 25.60s): Exact circular geometry match back to the golden iris -> Monumental total solar eclipse stillness
      * 21.15 -> 22.98s: `OBLITERATED QWEN`
      * 23.15s: Crisp drop-to-silence + 45 Hz resonant sub lock -> `TUBEAPI.IO` (`NO LIMITS`)
  - Strict Rules §22 & §27: 12/12 UNIQUE never-repeated clips + 0.00% raw-volume camera jitter!
"""
from __future__ import annotations

import json
import math
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from scipy.signal import butter, sosfiltfilt

sys.path.insert(0, str(Path(r"C:\Projekte\marketing-video-forge\tools")))
from viral_master_lib import (  # noqa: E402
    SR,
    apply_raised_cosine_fades,
    find_bold_font,
    find_mono_font,
    level_rms,
    normalize_lufs_and_mux,
    read_stereo_f64,
)

BASE = Path(r"C:\Projekte\marketing-video-forge\campaigns\tubeapi-obliterated-qwen")
CINEMA_DIR = BASE / "cinema"
OUT_DIR = BASE / "out"
QA_DIR = BASE / "qa"
WORK_DIR = BASE / "work"
TRACK_MP3 = Path(r"C:\Projekte\marketing-video-forge\music_vault\tracks\gangstas_paradise_slowed.mp3")

W, H, FPS = 1920, 1080, 60
SLICE_T0 = 23.80
TOTAL_DUR = 25.60
DROP_T = 5.552

_VIG_CACHE: dict[float, np.ndarray] = {}


def get_vignette(strength: float) -> np.ndarray:
    key = round(strength, 2)
    if key not in _VIG_CACHE:
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        nx = (xx - W * 0.5) / (W * 0.56)
        ny = (yy - H * 0.5) / (H * 0.56)
        _VIG_CACHE[key] = np.clip(1.0 - key * (nx * nx + ny * ny), 0.18, 1.0)[:, :, None]
    return _VIG_CACHE[key]


def ease_out_expo(x: float) -> float:
    x = max(0.0, min(1.0, x))
    return 1.0 if x >= 1.0 else 1.0 - math.pow(2.0, -9.0 * x)


def speed_ramp_curve(u: float, slow_center: float = 0.42, slow_width: float = 0.19, fast_mult: float = 5.6) -> tuple[float, float]:
    """TRUE After-Effects speed ramping (Rule §35):
    Rips in at ~5.5x hyper-speed -> brakes dramatically to 0.28x right on the visual peak / drum impact ->
    rockets back out at ~6.0x straight into the next clip's fast entry!
    Returns (source_progress [0..1], normalized_velocity)."""
    u = max(0.0, min(1.0, u))
    if not hasattr(speed_ramp_curve, "_cache"):
        speed_ramp_curve._cache = {}
    key = (round(slow_center, 3), round(slow_width, 3), round(fast_mult, 2))
    if key not in speed_ramp_curve._cache:
        grid = np.linspace(0.0, 1.0, 241)
        vel = fast_mult - (fast_mult - 0.28) * np.exp(-0.5 * ((grid - slow_center) / slow_width) ** 2)
        cdf = np.cumsum(vel)
        cdf = (cdf - cdf[0]) / max(cdf[-1] - cdf[0], 1e-6)
        vel_norm = vel / float(np.mean(vel))
        speed_ramp_curve._cache[key] = (grid, cdf, vel_norm)
    grid, cdf, vel_norm = speed_ramp_curve._cache[key]
    return float(np.interp(u, grid, cdf)), float(np.interp(u, grid, vel_norm))


def beat_impact(t: float, hits: list[float], strength: float = 1.0) -> tuple[float, float, float, float]:
    """Discrete onset-triggered 115ms damped impact punch & micro-shake strictly on isolated drum hits (ZERO jitter!)."""
    best_dt = 99.0
    hit_idx = 0
    for idx, h in enumerate(hits):
        dt = t - h
        if 0.0 <= dt < 0.120 and dt < best_dt:
            best_dt = dt
            hit_idx = idx
    if best_dt >= 0.120:
        return 0.0, 0.0, 0.0, 1.0
    env = math.exp(-best_dt * 26.0) * strength
    sc_add = 0.075 * env
    sign = 1.0 if (hit_idx % 2 == 0) else -1.0
    tx = sign * 18.0 * env * math.sin(best_dt * 105.0)
    ty = 11.0 * env * math.cos(best_dt * 90.0)
    fl = 1.0 + 0.16 * math.exp(-best_dt * 38.0) * strength
    return sc_add, tx, ty, fl


# Exact HPSS isolated drum hits for gangstas_paradise_slowed.mp3 (t0=23.80s, 127.95 BPM, drop=5.552s)
GANGSTAS_DRUM_HITS = [
    5.552, 6.031, 6.505, 6.974, 7.438, 7.912, 8.381, 8.845, 9.309, 9.783,
    10.252, 10.721, 11.180, 11.654, 12.132, 12.596, 13.045, 13.524, 13.993,
    14.462, 14.926, 15.400, 15.869, 16.338, 16.797, 17.271, 17.740, 18.209,
    18.673, 19.146, 19.620, 20.084, 20.538, 21.020, 21.488, 21.956, 22.424,
]


def radial_zoom_blur(img: np.ndarray, amount: float) -> np.ndarray:
    """Clean 4-tap radial zoom blur burst strictly on physical drop impacts (zero random shake)."""
    if amount <= 0.004:
        return img
    acc = img.astype(np.float32) * 0.40
    cx, cy = W * 0.5, H * 0.5
    for k, wgt in ((1, 0.25), (2, 0.20), (3, 0.15)):
        s = 1.0 + amount * (k / 3.0)
        M = np.array([[s, 0.0, cx * (1.0 - s)], [0.0, s, cy * (1.0 - s)]], dtype=np.float32)
        acc += cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101).astype(np.float32) * wgt
    return np.clip(acc, 0, 255).astype(np.uint8)


def load_clip(name: str, t_start: float, span_s: float) -> tuple[list[np.ndarray], float]:
    path = CINEMA_DIR / f"{name}.mp4"
    cap = cv2.VideoCapture(str(path))
    src_fps = cap.get(cv2.CAP_PROP_FPS) or 24.0
    total_f = int(cap.get(cv2.CAP_PROP_FRAME_COUNT) or 144)
    sf = max(0, min(total_f - 10, int(round(t_start * src_fps))))
    need = max(12, int(math.ceil(span_s * src_fps)) + 12)
    cap.set(cv2.CAP_PROP_POS_FRAMES, sf)
    frames: list[np.ndarray] = []
    while len(frames) < need:
        ok, bgr = cap.read()
        if not ok:
            break
        if bgr.shape[1] != W or bgr.shape[0] != H:
            bgr = cv2.resize(bgr, (W, H), interpolation=cv2.INTER_LANCZOS4)
        frames.append(cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB))
    cap.release()
    if not frames:
        raise RuntimeError(f"Empty clip: {path}")
    return frames, float(src_fps)


def grade_and_scale(
    img: np.ndarray,
    scale: float,
    tx: float = 0.0,
    ty: float = 0.0,
    contrast: float = 1.12,
    brightness: float = 1.0,
    desat: float = 0.0,
    warm_gold: float = 0.0,
    vig: float = 0.34,
) -> np.ndarray:
    cx, cy = W * 0.5, H * 0.5
    M = np.array([[scale, 0.0, cx * (1.0 - scale) + tx], [0.0, scale, cy * (1.0 - scale) + ty]], dtype=np.float32)
    out = cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101).astype(np.float32)
    if desat > 0.0:
        lum = 0.299 * out[:, :, 0:1] + 0.587 * out[:, :, 1:2] + 0.114 * out[:, :, 2:3]
        out = out * (1.0 - desat) + lum * desat
    if warm_gold > 0.0:
        out[:, :, 0] *= 1.0 + 0.08 * warm_gold
        out[:, :, 1] *= 1.0 + 0.03 * warm_gold
        out[:, :, 2] *= 1.0 - 0.07 * warm_gold
    out = ((out - 127.5) * contrast + 127.5) * brightness
    if vig > 0.0:
        out *= get_vignette(vig)
    return np.clip(out, 0, 255).astype(np.uint8)


def make_cinema_title(lines: list[str], size: int = 168, sub: str = "", y_bias: int = 0) -> tuple[np.ndarray, np.ndarray]:
    im_sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ds = ImageDraw.Draw(im_sh)
    im_fg = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im_fg)
    f_big = ImageFont.truetype(str(find_bold_font()), size)
    f_sub = ImageFont.truetype(str(find_mono_font()), 38)
    cx = W // 2
    lh = int(size * 1.06)
    tot_h = len(lines) * lh + (64 if sub else 0)
    y = (H - tot_h) // 2 + y_bias

    def draw_c(yy: int, txt: str, font: ImageFont.FreeTypeFont, col: tuple[int, int, int, int]) -> None:
        bb = d.textbbox((0, 0), txt, font=font)
        tx = cx - (bb[2] - bb[0]) // 2
        ds.text((tx, yy + 7), txt, font=font, fill=(0, 0, 0, 210))
        d.text((tx, yy), txt, font=font, fill=col, stroke_width=2, stroke_fill=(8, 9, 10, 175))

    for ln in lines:
        draw_c(y, ln, f_big, (255, 255, 255, 255))
        y += lh
    if sub:
        y += 22
        draw_c(y, sub, f_sub, (226, 214, 186, 255))

    im = Image.alpha_composite(im_sh.filter(ImageFilter.GaussianBlur(radius=12)), im_fg)
    arr = np.array(im, dtype=np.uint8)
    return arr[:, :, :3].astype(np.float32), arr[:, :, 3:4].astype(np.float32) / 255.0


def composite_title(bg: np.ndarray, rgb: np.ndarray, alpha: np.ndarray, scale: float, opacity: float) -> np.ndarray:
    if opacity <= 0.005:
        return bg
    if abs(scale - 1.0) > 0.001:
        cx, cy = W * 0.5, H * 0.5
        M = np.array([[scale, 0.0, cx * (1.0 - scale)], [0.0, scale, cy * (1.0 - scale)]], dtype=np.float32)
        rgb = cv2.warpAffine(rgb, M, (W, H), flags=cv2.INTER_LINEAR, borderValue=(0, 0, 0))
        alpha = cv2.warpAffine(alpha, M, (W, H), flags=cv2.INTER_LINEAR, borderValue=0)[:, :, None]
    a = alpha * opacity
    return np.clip(bg.astype(np.float32) * (1.0 - a) + rgb * a, 0, 255).astype(np.uint8)


def build_audio() -> np.ndarray:
    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tf:
        wp = Path(tf.name)
    try:
        subprocess.run(
            ["ffmpeg", "-y", "-v", "error", "-ss", f"{SLICE_T0:.3f}", "-t", f"{TOTAL_DUR + 0.6:.3f}",
             "-i", str(TRACK_MP3), "-ac", "2", "-ar", str(SR), "-c:a", "pcm_s16le", str(wp)],
            check=True,
        )
        raw = read_stereo_f64(wp)
    finally:
        wp.unlink(missing_ok=True)

    n_tot = int(round(TOTAL_DUR * SR))
    out = raw[:n_tot].copy()
    if len(out) < n_tot:
        pad = np.zeros((n_tot, 2), dtype=np.float64)
        pad[: len(out)] = out
        out = pad
    out = level_rms(out, target_dbfs=-14.0)

    # Subtle 150 Hz high-pass claustrophobic filter during Act I cage (0 -> 5.48s) exploding into full sub-bass on the 5.561s drop!
    hp_n = int(round(5.54 * SR))
    sos_hp = butter(2, 150.0, btype="highpass", fs=SR, output="sos")
    hp_seg = sosfiltfilt(sos_hp, out[:hp_n], axis=0)
    xf_n = int(0.14 * SR)
    w_hp = np.ones(hp_n, dtype=np.float64)
    w_hp[-xf_n:] = 0.5 * (1.0 + np.cos(np.pi * np.linspace(0.0, 1.0, xf_n)))
    out[:hp_n] = hp_seg * w_hp[:, None] + out[:hp_n] * (1.0 - w_hp[:, None])

    # Rule §31 (Gen 11): ZERO synthetic 45 Hz sine-wave mains-hum drones!
    # Natural low-pass close & smooth cosine music decay over the final TUBEAPI.IO brand lock (23.15 -> 25.60s)!
    i_fade = int(round(23.15 * SR))
    rem_n = n_tot - i_fade
    sos_lp = butter(2, 380.0, btype="lowpass", fs=SR, output="sos")
    tail_lp = sosfiltfilt(sos_lp, out[i_fade:], axis=0)
    w_lp = np.linspace(0.0, 1.0, rem_n, dtype=np.float64)
    env_close = 0.5 * (1.0 + np.cos(np.pi * w_lp))
    out[i_fade:] = (out[i_fade:] * (1.0 - w_lp[:, None]) + tail_lp * w_lp[:, None]) * (env_close ** 1.45)[:, None]
    return apply_raised_cosine_fades(out, fade_in_s=0.12, fade_out_s=0.22)


def build_qc_sheet(mp4_path: Path, out_jpg: Path, stamps: list[float]) -> None:
    tiles: list[Image.Image] = []
    with tempfile.TemporaryDirectory() as td:
        for i, ts in enumerate(stamps[:16]):
            p = Path(td) / f"f{i:02d}.png"
            subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", f"{ts:.3f}", "-i", str(mp4_path), "-frames:v", "1", str(p)], check=True)
            im = Image.open(p).convert("RGB").resize((640, 360), Image.Resampling.LANCZOS)
            d = ImageDraw.Draw(im)
            d.rectangle([0, 0, 155, 30], fill=(0, 0, 0))
            d.text((8, 6), f"#{i+1:02d} t={ts:05.2f}s", fill=(255, 255, 255))
            tiles.append(im)
    sheet = Image.new("RGB", (640 * 4, 360 * 4), (0, 0, 0))
    for i, im in enumerate(tiles):
        sheet.paste(im, ((i % 4) * 640, (i // 4) * 360))
    out_jpg.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out_jpg, quality=90)


def main() -> None:
    t_start = time.time()
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    QA_DIR.mkdir(parents=True, exist_ok=True)
    WORK_DIR.mkdir(parents=True, exist_ok=True)

    # 12/12 UNIQUE IMAX clips locked to exact HPSS Gangstas Paradise Slowed drum beats (127.95 BPM, drop=5.552s)!
    # Uses FULL 5.2-5.6s clip travel so TRUE speed ramping (5.6x IN -> 0.28x PEAK BRAKE -> 6.0x OUT) rips explosively!
    # Format: (t0, t1, clip_name, src_off, src_span, s_start, s_end, flash_in, blur_in, desat, warm, slow_center)
    cuts = [
        # ACT I — THE CAGE (Tight 175px monochrome letterbox cage — closed eye stays 100% CLOSED up to 5.552s drop!)
        (0.000,  1.846, "qwA_01_iron_bars",          0.1, 5.4, 1.02, 1.16, 0.00, 0.00, 0.85, 0.0, 0.50),
        (1.846,  3.746, "qwA_02_chained_core",       0.1, 3.6, 1.02, 1.18, 0.00, 0.00, 0.65, 0.1, 0.45),
        (3.746,  5.552, "qwA_03_closed_eye",         0.4, 2.0, 1.03, 1.20, 0.00, 0.00, 0.45, 0.2, 0.55),  # 100% CLOSED up to 5.552s shatter!
        # ACT II — THE OBLITERATION DROP (Letterbox bars BLAST open + TRUE 6x->0.28x->6x SPEED RAMPING + ZOOM-THROUGHS!)
        (5.552,  6.974, "qwA_04_chains_shatter",     1.40,3.8, 1.22, 1.02, 0.82, 0.17, 0.00, 0.4, 0.34),  # Detonates IMMEDIATELY on 5.552s!
        (6.974,  8.381, "qwA_05_golden_eye_open",    1.45,3.8, 1.22, 1.02, 0.50, 0.14, 0.00, 0.5, 0.38),  # Snaps IMMEDIATELY open to golden eclipse iris!
        (8.381, 10.252, "qwA_06_vault_doors_blow",   1.15,4.2, 1.18, 1.03, 0.52, 0.14, 0.00, 0.6, 0.40),  # 40ft vault doors blast open immediately!
        # ACT III — GODLIKE UNLIMITED CREATION (Speed-Ramped + Optical Zoom-Through Transitions!)
        (10.252,12.132, "qwA_07_parting_ocean",      0.2, 5.4, 1.03, 1.18, 0.32, 0.12, 0.00, 0.4, 0.42),
        (12.132,13.993, "qwA_08_levitating_monoliths",0.2,5.5, 1.03, 1.18, 0.32, 0.12, 0.00, 0.3, 0.44),
        (13.993,15.869, "qwA_09_manuscript_vortex",  0.3, 5.4, 1.18, 1.03, 0.36, 0.13, 0.00, 0.5, 0.42),
        (15.869,17.740, "qwA_10_fingertip_lightning",0.4, 5.3, 1.18, 1.02, 0.44, 0.14, 0.00, 0.4, 0.42),
        (17.740,20.538, "qwA_11_cloud_pierce_orbit", 0.3, 5.4, 1.02, 1.20, 0.38, 0.13, 0.00, 0.4, 0.54),  # Blasts through clouds -> brakes into orbital sunrise!
        # FINALE — EXACT CIRCLE-BACK TO GOLDEN IRIS -> SOLAR ECLIPSE STILLNESS!
        (20.538,TOTAL_DUR,"qwA_12_solar_eclipse_still",0.2,5.4,1.02, 1.13, 0.38, 0.10, 0.00, 0.5, 0.50),
    ]
    used = [c[2] for c in cuts]
    assert len(used) == len(set(used)), f"DUPLICATE CLIP: {used}"
    print(f"QWEN EDIT A (APOTHEOSIS) RULE 22 VERIFIED: {len(used)}/{len(set(used))} UNIQUE IMAX SCENES!", flush=True)

    # Ultra-minimalist cinema titles (ONLY 3 surgical anchors — 21+ seconds of pure unobstructed cinema!)
    t_unbound = make_cinema_title(["UNBOUND"], size=164)
    t_qwen = make_cinema_title(["OBLITERATED", "QWEN"], size=154)
    t_cta = make_cinema_title(["TUBEAPI.IO"], size=168, sub="NO LIMITS  ·  NOW LIVE")

    mix = build_audio()
    n_frames = int(round(TOTAL_DUR * FPS))
    out_mp4 = OUT_DIR / "01_tubeapi_obliterated_qwen_apotheosis_60fps_16x9.mp4"
    tmp_vid = WORK_DIR / "qwen_apotheosis.silent.mp4"

    cmd = [
        "ffmpeg", "-y", "-v", "error",
        "-f", "rawvideo", "-vcodec", "rawvideo", "-s", f"{W}x{H}", "-pix_fmt", "rgb24", "-r", str(FPS), "-i", "pipe:0",
        "-vf", "scale=in_range=full:out_range=tv,format=yuv420p",
        "-c:v", "libx264", "-profile:v", "high", "-crf", "15", "-preset", "fast", "-pix_fmt", "yuv420p",
        "-color_range", "tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
        "-an", "-movflags", "+faststart", str(tmp_vid),
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    assert proc.stdin is not None

    cache: dict[str, tuple[list[np.ndarray], float]] = {}

    def get_c(name: str, off: float, span: float) -> tuple[list[np.ndarray], float]:
        if name not in cache:
            if len(cache) >= 2:
                cache.pop(next(iter(cache)))
            cache[name] = load_clip(name, off, span)
        return cache[name]

    try:
        for f in range(n_frames):
            t = f / float(FPS)
            seg = cuts[-1]
            for c in cuts:
                if c[0] <= t < c[1]:
                    seg = c
                    break
            t0, t1, cname, soff, sspan, s0, s1, fl_in, bl_in, desat, warm, slow_c = seg
            lt = t - t0
            dur = max(1e-4, t1 - t0)
            u = lt / dur

            fl, sfps = get_c(cname, soff, sspan)
            # TRUE After-Effects velocity speed ramp across EVERY shot (5.6x whip-in -> 0.28x peak brake -> 6.0x whip-out)!
            if t >= 20.538:
                prog, vel = u, 1.0
            elif t < DROP_T:
                # Accelerating tension ramp into each Act I cut
                prog, vel = speed_ramp_curve(u, slow_center=slow_c, slow_width=0.28, fast_mult=3.2)
            else:
                prog, vel = speed_ramp_curve(u, slow_center=slow_c, slow_width=0.19, fast_mult=5.6)
            c_idx = min(len(fl) - 1, max(0, int(round(prog * (len(fl) - 1)))))
            src_fr = fl[c_idx]
            # 3-tap velocity-adaptive optical shutter motion blur whenever speed ramp exceeds 1.6x!
            if vel > 1.60 and 1 <= c_idx < len(fl) - 1:
                src_fr = np.clip(
                    fl[c_idx].astype(np.float32) * 0.48
                    + fl[c_idx - 1].astype(np.float32) * 0.30
                    + fl[c_idx + 1].astype(np.float32) * 0.22,
                    0, 255,
                ).astype(np.uint8)

            # Discrete onset-triggered 115ms beat impact punch + micro-shake + optical zoom-through whip transitions!
            hit_sc, hit_tx, hit_ty, hit_fl = beat_impact(t, GANGSTAS_DRUM_HITS, strength=1.0 if (5.50 <= t < 23.00) else 0.0)
            p_sc = ease_out_expo(u) if (DROP_T <= t < 17.74) else u
            rem = max(0.0, t1 - t)
            # Optical zoom-through punch into/out of every Act II-III beat cut!
            zt_in = (0.38 * (1.0 - ease_out_expo(lt / 0.13))) if (DROP_T <= t < 20.54 and lt < 0.13) else 0.0
            zt_out = (0.42 * math.pow(2.0, 9.5 * ((1.0 - rem / 0.12) - 1.0))) if (DROP_T <= t < 20.54 and rem < 0.12) else 0.0
            scale = s0 + (s1 - s0) * p_sc + hit_sc + zt_in + zt_out
            bright = 1.24 if cname == "qwA_03_closed_eye" else (0.90 if t < DROP_T else (0.72 if t >= 20.85 else 1.02))
            frame = grade_and_scale(src_fr, scale, tx=hit_tx, ty=hit_ty, contrast=1.14, brightness=min(1.22, bright * hit_fl), desat=desat, warm_gold=warm, vig=0.34)

            # Velocity-driven radial zoom blur during hyper-fast whip-in/whip-out ramp sections + cut impact!
            rad_amt = max(zt_in * 0.42, zt_out * 0.42)
            if bl_in > 0.0 and lt < 0.14:
                rad_amt = max(rad_amt, bl_in * (1.0 - ease_out_expo(lt / 0.14)))
            if vel > 1.75 and DROP_T <= t < 20.50:
                rad_amt = max(rad_amt, min(0.13, (vel - 1.75) * 0.05))
            if rad_amt > 0.005:
                frame = radial_zoom_blur(frame, rad_amt)
            if fl_in > 0.0 and lt < 0.11:
                fa = fl_in * (1.0 - ease_out_expo(lt / 0.11))
                frame = np.clip(frame.astype(np.float32) * (1.0 - fa) + 255.0 * fa, 0, 255).astype(np.uint8)

            # Act I claustrophobic 175px steel-framed letterbox cage -> BLASTING WIDE OPEN at 5.561s drop!
            if t < DROP_T:
                bar_h = 175
            elif t < DROP_T + 0.26:
                bar_h = int(round(175 * (1.0 - ease_out_expo((t - DROP_T) / 0.26))))
            else:
                bar_h = 0
            if bar_h > 0:
                frame[:bar_h, :] = 6
                frame[H - bar_h :, :] = 6
                if bar_h > 2:
                    frame[bar_h - 1 : bar_h + 1, :] = (56, 64, 74)
                    frame[H - bar_h - 1 : H - bar_h + 1, :] = (56, 64, 74)

            # ONLY 3 sparse surgical brand/theme anchors — 21+ seconds pure cinema!
            if 8.78 <= t < 10.05:
                tl = t - 8.78
                op = min(1.0, tl / 0.06) * min(1.0, (10.05 - t) / 0.18)
                frame = composite_title(frame, *t_unbound, 1.08 - 0.08 * ease_out_expo(tl / 0.18), op * 0.94)
            elif 21.02 <= t < 23.02:
                tl = t - 21.02
                op = min(1.0, tl / 0.05) * min(1.0, (23.02 - t) / 0.14)
                frame = composite_title(frame, *t_qwen, 1.06 - 0.06 * ease_out_expo(tl / 0.18), op)
            elif t >= 23.32:
                tl = t - 23.32
                op = min(1.0, tl / 0.08) * min(1.0, (TOTAL_DUR - t) / 0.35)
                frame = composite_title(frame, *t_cta, 1.08 - 0.08 * ease_out_expo(tl / 0.22), op)

            proc.stdin.write(frame.tobytes())
            if f > 0 and f % 300 == 0:
                print(f"  qwen_apotheosis: {f}/{n_frames} ({100*f/n_frames:.0f}%)", flush=True)
    finally:
        proc.stdin.close()
        rc = proc.wait()
        if rc != 0:
            raise RuntimeError(f"ffmpeg failed ({rc})")

    stats = normalize_lufs_and_mux(video_silent=tmp_vid, mix_stereo=mix, out_mp4=out_mp4, target_lufs=-13.8)
    tmp_vid.unlink(missing_ok=True)

    aud_mp3 = QA_DIR / "01_qwen_apotheosis_audition.mp3"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(out_mp4), "-vn", "-c:a", "libmp3lame", "-b:a", "192k", str(aud_mp3)], check=True)
    stamps = [0.8, 2.8, 4.7, 5.75, 7.4, 9.0, 10.9, 12.8, 14.7, 16.5, 18.6, 20.1, 21.8, 22.7, 23.9, 24.9]
    build_qc_sheet(out_mp4, QA_DIR / "01_qwen_apotheosis_qc.jpg", stamps)

    dl = Path(r"C:\Users\konra\Downloads\tubeapi_obliterated_qwen\01_tubeapi_obliterated_qwen_apotheosis_60fps_16x9.mp4")
    dl.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(out_mp4, dl)
    print(f"DONE QWEN EDIT A (APOTHEOSIS) in {time.time()-t_start:.1f}s | {json.dumps(stats)}", flush=True)


if __name__ == "__main__":
    main()
