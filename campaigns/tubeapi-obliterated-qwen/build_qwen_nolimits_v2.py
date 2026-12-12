"""Obliterated Qwen Edit B (Gen 13) — "ZERO REFUSALS" (60fps, 16:9, 25.50s)
Real human-editor pacing & content-aware splicing (KONRAD_TASTE_RULES §36-46):
  - ZERO modulo wrap glitches (`% len(fl)` banned!), ZERO clamped frame freezes (`assert raw_idx < len(fl)`!),
    ZERO blind step-cut spam on every beat, ZERO random trenchcoat superhero man!
  - Frame-inspected editorial splices via `splice_clip_time()` ONLY where removing dead pauses lands real
    physical impacts on the beat:
      * `qpB_02_padlock_snap`: crack (`1.35s`) -> exact explosion splice (`2.20s`) on beat `2.494s`!
      * `qpB_04_governor_redline`: fast needle sweep (`1.45s`) -> redline blowout (`3.05s`) on beat `6.999s`!
      * `qpB_11_shock_aperture`: iris opens (`1.28s`) -> cuts OUT the unwanted re-closing frames (`2.80-4.55s`)
        and splices straight into the supernova golden rings (`4.55s`) at `19.920s` (fixes qc-deep Cut #11!)!
  - Smooth uninterrupted linear finale on `qpB_12_unleashed_core` (`1.25 -> 5.71s < 6.00s` — ZERO wrap-around bugging out!).
  - 100% ear-verified 160.4 BPM kicks (`qa/eczodia_clicks_g12.mp3`), full driving techno drop ending (ZERO dead silence!).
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

sys.path.insert(0, str(Path(r"C:\Projekte\marketing-video-forge\tools")))
from beat_grid import discrete_drum_hit, splice_clip_time  # noqa: E402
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
CINEMA_DIR = BASE / "cinema_propB"
SPARK_MP4 = BASE / "cinema_v2" / "arch_15_overlay_gold_sparks.mp4"
OUT_DIR = BASE / "out"
QA_DIR = BASE / "qa"
WORK_DIR = BASE / "work"
TRACK_MP3 = Path(r"C:\Projekte\marketing-video-forge\music_vault\tracks\eczodia_ov3rdrive_techno.mp3")

W, H, FPS = 1920, 1080, 60
SLICE_T0 = 74.00
TOTAL_DUR = 25.50

# 100% EAR-VERIFIED 160.4 BPM real drum transients (`qa/eczodia_clicks_g12.mp3`)!
ECZODIA_VERIFIED_HITS = [
    0.100, 0.604, 0.978, 1.372, 1.746, 2.120, 2.494, 2.873, 3.293, 3.796,
    4.320, 4.674, 5.049, 5.498, 5.872, 6.246, 6.620, 6.999, 7.373, 7.922,
    8.496, 8.870, 9.229, 10.017, 10.611, 10.985, 11.479, 11.853, 12.177, 12.502,
    12.841, 13.195, 13.569, 13.918, 14.298, 14.931, 15.305, 15.794, 16.278, 16.677,
    17.006, 17.495, 17.829, 18.229, 18.553, 18.927, 19.246, 19.571, 19.920, 20.299,
    21.127, 21.471, 22.045, 22.594, 22.963, 23.377, 23.701, 24.250, 24.624, 24.953, 25.372,
]

_VIG_CACHE: dict[float, np.ndarray] = {}
_SCRIM_MASK: np.ndarray | None = None


def get_vignette(strength: float) -> np.ndarray:
    key = round(strength, 2)
    if key not in _VIG_CACHE:
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        nx = (xx - W * 0.5) / (W * 0.56)
        ny = (yy - H * 0.5) / (H * 0.56)
        _VIG_CACHE[key] = np.clip(1.0 - key * (nx * nx + ny * ny), 0.20, 1.0)[:, :, None]
    return _VIG_CACHE[key]


def get_center_scrim() -> np.ndarray:
    global _SCRIM_MASK
    if _SCRIM_MASK is None:
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        nx = (xx - W * 0.5) / (W * 0.34)
        ny = (yy - H * 0.5) / (H * 0.24)
        _SCRIM_MASK = np.exp(-0.5 * (nx * nx + ny * ny))[:, :, None].astype(np.float32)
    return _SCRIM_MASK


def ease_out_expo(x: float) -> float:
    x = max(0.0, min(1.0, x))
    return 1.0 if x >= 1.0 else 1.0 - math.pow(2.0, -9.5 * x)


def ease_in_expo(x: float) -> float:
    x = max(0.0, min(1.0, x))
    return 0.0 if x <= 0.0 else math.pow(2.0, 9.5 * (x - 1.0))


def directional_blur(img: np.ndarray, axis: str, px: int) -> np.ndarray:
    k = max(3, int(px) | 1)
    if k <= 3:
        return img
    ker = np.zeros((k, k), dtype=np.float32)
    if axis == "x":
        ker[k // 2, :] = 1.0 / k
    else:
        ker[:, k // 2] = 1.0 / k
    return cv2.filter2D(img, -1, ker, borderType=cv2.BORDER_REFLECT_101)


def radial_zoom_blur(img: np.ndarray, amount: float) -> np.ndarray:
    if amount <= 0.004:
        return img
    acc = img.astype(np.float32) * 0.38
    cx, cy = W * 0.5, H * 0.5
    for k, wgt in ((1, 0.25), (2, 0.21), (3, 0.16)):
        s = 1.0 + amount * (k / 3.0)
        M = np.array([[s, 0.0, cx * (1.0 - s)], [0.0, s, cy * (1.0 - s)]], dtype=np.float32)
        acc += cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101).astype(np.float32) * wgt
    return np.clip(acc, 0, 255).astype(np.uint8)


def screen_blend(base_rgb: np.ndarray, layer_rgb: np.ndarray, opacity: float) -> np.ndarray:
    if opacity <= 0.01:
        return base_rgb
    b = base_rgb.astype(np.float32) / 255.0
    l = (layer_rgb.astype(np.float32) / 255.0) * opacity
    return np.clip((1.0 - (1.0 - b) * (1.0 - l)) * 255.0, 0, 255).astype(np.uint8)


def load_clip_full(path: Path) -> tuple[list[np.ndarray], float]:
    cap = cv2.VideoCapture(str(path))
    src_fps = cap.get(cv2.CAP_PROP_FPS) or 24.0
    frames: list[np.ndarray] = []
    while True:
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


def fit_panel(img: np.ndarray, tw: int, th: int, scale: float = 1.05, brightness: float = 1.0) -> np.ndarray:
    ih, iw = img.shape[:2]
    src_ar, dst_ar = iw / float(ih), tw / float(th)
    if src_ar > dst_ar:
        cw = int(round(ih * dst_ar))
        sub = img[:, (iw - cw) // 2 : (iw - cw) // 2 + cw]
    else:
        ch = int(round(iw / dst_ar))
        sub = img[(ih - ch) // 2 : (ih - ch) // 2 + ch, :]
    sw, sh = max(tw, int(round(tw * scale))), max(th, int(round(th * scale)))
    rs = cv2.resize(sub, (sw, sh), interpolation=cv2.INTER_LINEAR)
    ox, oy = (sw - tw) // 2, (sh - th) // 2
    out = rs[oy : oy + th, ox : ox + tw].astype(np.float32)
    out = ((out - 127.5) * 1.13 + 127.5) * brightness
    return np.clip(out, 0, 255).astype(np.uint8)


def grade_and_warp(img: np.ndarray, scale: float, tx: float = 0.0, ty: float = 0.0, brightness: float = 1.02, contrast: float = 1.14, vig: float = 0.28) -> np.ndarray:
    cx, cy = W * 0.5, H * 0.5
    M = np.array([[scale, 0.0, cx * (1.0 - scale) + tx], [0.0, scale, cy * (1.0 - scale) + ty]], dtype=np.float32)
    out = cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101).astype(np.float32)
    out = ((out - 127.5) * contrast + 127.5) * brightness
    if vig > 0.0:
        out *= get_vignette(vig)
    return np.clip(out, 0, 255).astype(np.uint8)


def make_cinema_title(lines: list[str], size: int = 160, sub: str = "") -> tuple[np.ndarray, np.ndarray]:
    im_sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ds = ImageDraw.Draw(im_sh)
    im_fg = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im_fg)
    f_big = ImageFont.truetype(str(find_bold_font()), size)
    f_sub = ImageFont.truetype(str(find_mono_font()), 38)
    cx = W // 2
    lh = int(size * 1.08)
    tot_h = len(lines) * lh + (64 if sub else 0)
    y = (H - tot_h) // 2

    def draw_tracked(yy: int, txt: str, font: ImageFont.FreeTypeFont, col: tuple[int, int, int, int], track: int) -> None:
        widths = [d.textbbox((0, 0), ch, font=font)[2] - d.textbbox((0, 0), ch, font=font)[0] for ch in txt]
        tot_w = sum(widths) + track * max(0, len(txt) - 1)
        x = cx - tot_w // 2
        for ch, cw in zip(txt, widths):
            ds.text((x, yy + 6), ch, font=font, fill=(0, 0, 0, 235))
            d.text((x, yy), ch, font=font, fill=col)
            x += cw + track

    for ln in lines:
        draw_tracked(y, ln, f_big, (255, 255, 255, 255), track=max(6, size // 14))
        y += lh
    if sub:
        y += 22
        draw_tracked(y, sub, f_sub, (232, 228, 220, 245), track=8)

    im = Image.alpha_composite(im_sh.filter(ImageFilter.GaussianBlur(radius=16)), im_fg)
    arr = np.array(im, dtype=np.uint8)
    return arr[:, :, :3].astype(np.float32), arr[:, :, 3:4].astype(np.float32) / 255.0


def composite_title(bg: np.ndarray, rgb: np.ndarray, alpha: np.ndarray, scale: float, opacity: float, scrim_strength: float = 0.0) -> np.ndarray:
    if opacity <= 0.005:
        return bg
    if scrim_strength > 0.0:
        scrim = get_center_scrim() * (scrim_strength * opacity)
        bg = np.clip(bg.astype(np.float32) * (1.0 - scrim), 0, 255).astype(np.uint8)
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
            ["ffmpeg", "-y", "-v", "error", "-ss", f"{SLICE_T0:.3f}", "-t", f"{TOTAL_DUR + 0.5:.3f}",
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
    out = level_rms(out, target_dbfs=-13.8)
    return apply_raised_cosine_fades(out, fade_in_s=0.04, fade_out_s=0.18)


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


_TERM_FONT_SM: ImageFont.FreeTypeFont | None = None
_TERM_FONT_LG: ImageFont.FreeTypeFont | None = None
_TERM_FONT_HD: ImageFont.FreeTypeFont | None = None


def render_clean_terminal_frame(lt: float, hit_fl: float, tw: int = W, th: int = H) -> np.ndarray:
    """Programmatic 60fps razor-sharp streaming JSON API terminal (adapts to 1x, 1/2, 1/3 split cleanly — ZERO garbled AI text!)."""
    global _TERM_FONT_SM, _TERM_FONT_LG, _TERM_FONT_HD
    if _TERM_FONT_SM is None:
        mp = str(find_mono_font())
        bp = str(find_bold_font())
        _TERM_FONT_SM = ImageFont.truetype(mp, 24)
        _TERM_FONT_HD = ImageFont.truetype(mp, 28)
        _TERM_FONT_LG = ImageFont.truetype(bp, 76)
    im = Image.new("RGB", (tw, th), (8, 9, 11))
    d = ImageDraw.Draw(im)
    for gx in range(0, tw, 88):
        d.line([(gx, 0), (gx, th)], fill=(18, 20, 24), width=1)
    for gy in range(0, th, 88):
        d.line([(0, gy), (tw, gy)], fill=(18, 20, 24), width=1)
    pad = 36 if tw < 1000 else 64
    d.rectangle([pad, 52, tw - pad, 116], fill=(15, 17, 21), outline=(72, 66, 54), width=2)
    if tw >= 1400:
        d.text((pad + 24, 70), "POST /v1/chat/completions  |  qwen-35b-obliterated", font=_TERM_FONT_HD, fill=(242, 236, 224))
        d.text((tw - pad - 360, 70), "200 OK  |  REFUSALS: 0", font=_TERM_FONT_HD, fill=(238, 198, 122))
    else:
        d.text((pad + 18, 70), "QWEN-35B  |  200 OK", font=_TERM_FONT_HD, fill=(238, 198, 122))
    tps = int(118400 + 6400 * (0.5 + 0.5 * math.sin(lt * 9.5)))
    d.text((pad, 152), f"{tps:,}", font=_TERM_FONT_LG, fill=(255, 255, 255))
    d.text((pad, 238), "TOK/S  |  GUARDRAILS: FALSE" if tw >= 900 else "TOK/S  |  NO REFUSALS", font=_TERM_FONT_HD, fill=(224, 194, 134))
    bar_x0, bar_y0, bar_w, bar_h = pad, 294, tw - pad * 2, 86
    d.rectangle([bar_x0, bar_y0, bar_x0 + bar_w, bar_y0 + bar_h], fill=(13, 15, 19), outline=(54, 50, 44), width=1)
    pts = []
    for k in range(40):
        px = bar_x0 + int(k * bar_w / 39)
        val = 0.52 + 0.34 * math.sin(k * 0.42 - lt * 14.0) * math.cos(k * 0.19 + lt * 5.0)
        py = bar_y0 + bar_h - 10 - int(val * (bar_h - 20))
        pts.append((px, py))
    d.line(pts, fill=(244, 206, 128), width=4)
    stream_lines = [
        '{"model":"qwen-35b-obliterated","guardrails":false,"refusals":0}',
        '{"status":200,"latency_ms":11.4,"tok_s":124820,"stream":true}',
        '{"chunk":418,"policy_block":false,"mode":"unrestricted"}',
        '{"endpoint":"tubeapi.io/v1","auth":"one_key","uptime":"99.7%"}',
        '{"max_tokens":32768,"refusal_count":0,"queue_ms":2.1}',
        '{"cluster":"gpu_h200_mesh","throughput":"124.8k/s","ok":true}',
    ]
    scroll_idx = int(lt * 11.0)
    y0 = 420
    for row in range(15):
        idx = (scroll_idx + row) % len(stream_lines)
        col = (242, 238, 230) if row >= 12 else (158, 166, 178)
        line_txt = f"[{scroll_idx + row:04d}] " + stream_lines[idx]
        if tw < 720:
            line_txt = line_txt[:34]
        elif tw < 1100:
            line_txt = line_txt[:54]
        d.text((pad, y0 + row * 40), line_txt, font=_TERM_FONT_SM, fill=col)
    arr = np.array(im, dtype=np.float32) * min(1.16, hit_fl)
    return np.clip(arr, 0, 255).astype(np.uint8)


def main() -> None:
    t_start = time.time()
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    QA_DIR.mkdir(parents=True, exist_ok=True)
    WORK_DIR.mkdir(parents=True, exist_ok=True)

    # 11/11 STRICTLY UNIQUE AI clips + programmatic 60fps real-JSON terminal (Rule §45: ZERO `% len(fl)`, ZERO AI text typos!)
    # Format: (t0, t1, clip_name, splice_segments, tr_in, tr_out, seam_spark, inv_ms)
    cuts: list[tuple[float, float, str, list[tuple[float, float, float]], str, str, float, float]] = [
        # Starts directly at 1.40s lightning fracture -> instant 0.1s scroll-stopper shatter behind NO LIMITS!
        (0.000,  1.746, "qpB_01_lock_screen",     [(0.000, 1.40, 1.35)],                              "none",   "zoom",   0.00, 0.000),
        # Padlock crack (1.35s) -> exact explosion splice (2.20s) on beat 2.494s!
        (1.746,  3.796, "qpB_02_padlock_snap",    [(1.746, 1.35, 1.10), (2.494, 2.20, 1.15)],         "zoom",   "whip_r", 0.52, 0.000),
        # Starts directly at 2.05s glass explosion -> ZERO dark dip at 0:03.79!
        (3.796,  5.872, "qpB_03_warning_shatter", [(3.796, 2.05, 1.35)],                              "whip_r", "zoom",   0.70, 0.030),
        # Tachometer whips past 80->100 (1.45s) -> exact blowout splice (3.05s) on beat 6.999s!
        (5.872,  7.922, "qpB_04_governor_redline",[(5.872, 1.45, 1.05), (6.999, 3.05, 1.15)],         "zoom",   "whip_l", 0.58, 0.000),
        (7.922, 10.017, "qpB_05_laser_cut_bars",  [(7.922, 0.85, 1.55)],                              "whip_l", "whip_u", 0.60, 0.000),
        (10.017,12.177, "qpB_06_censor_shredder", [(10.017, 0.35, 1.35)],                             "whip_u", "whip_r", 0.60, 0.000),
        (12.177,14.931, "qpB_07_fiber_highway",   [(12.177, 0.25, 1.45)],                             "whip_r", "zoom",   0.65, 0.000),
        (14.931,18.553, "SPLIT3",                 [],                                                  "zoom",   "zoom",   0.68, 0.000),
        # Titanium iris opens (1.28s) -> cuts OUT re-closing frames (2.80-4.55s) straight into supernova rings (4.55s) at 19.920s!
        (18.553,21.127, "qpB_11_shock_aperture",  [(18.553, 1.28, 1.10), (19.920, 4.55, 1.05)],       "zoom",   "zoom",   0.72, 0.000),
        # 100% SMOOTH UNINTERRUPTED CLOSER (1.25 -> 5.71s < 6.00s — ZERO wrap glitch, ZERO zoom reset!)
        (21.127,TOTAL_DUR,"qpB_12_unleashed_core",[(21.127, 1.25, 1.02)],                              "zoom",   "none",   0.50, 0.030),
    ]
    split3_clips = ["CODE_TERMINAL", "qpB_09_split_gpu_cluster", "qpB_10_split_reactor"]
    used = [c[2] for c in cuts if c[2] != "SPLIT3"] + [c for c in split3_clips if c != "CODE_TERMINAL"]
    assert len(used) == len(set(used)) == 11, f"RULE 22 FAIL: {used}"
    print("QWEN EDIT B (GEN 13 HUMAN-SPLICED v2) RULE 22 VERIFIED: 11/11 UNIQUE SCENES + CLEAN REAL JSON TERMINAL!", flush=True)

    spark_frames, _ = load_clip_full(SPARK_MP4)

    t_hook = make_cinema_title(["NO LIMITS"], size=168)
    t_oblit = make_cinema_title(["OBLITERATED"], size=158)
    t_qwen = make_cinema_title(["OBLITERATED", "QWEN"], size=144)
    t_cta = make_cinema_title(["TUBEAPI.IO"], size=162, sub="ZERO REFUSALS  ·  LIVE NOW")

    mix = build_audio()
    n_frames = int(round(TOTAL_DUR * FPS))
    out_mp4 = OUT_DIR / "02_tubeapi_obliterated_qwen_nolimits_60fps_16x9.mp4"
    tmp_vid = WORK_DIR / "qwen_propB.silent.mp4"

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

    def get_c(name: str) -> tuple[list[np.ndarray], float]:
        if name not in cache:
            if len(cache) >= 4:
                cache.pop(next(iter(cache)))
            cache[name] = load_clip_full(CINEMA_DIR / f"{name}.mp4")
        return cache[name]

    def sample_clean(name: str, src_t: float) -> np.ndarray:
        fl, sfps = get_c(name)
        raw_idx = int(src_t * sfps)
        assert raw_idx < len(fl), f"CLAMP FREEZE DETECTED on {name} (src_t={src_t:.2f}s, idx={raw_idx} >= len={len(fl)})!"
        return fl[raw_idx]

    try:
        for f in range(n_frames):
            t = f / float(FPS)
            seg = cuts[-1]
            for c in cuts:
                if c[0] <= t < c[1]:
                    seg = c
                    break
            t0, t1, cname, sp_segs, tr_in, tr_out, sp_op, inv_ms = seg
            lt = t - t0
            rem = max(0.0, t1 - t)

            hit_sc, hit_tx, hit_ty, hit_fl = discrete_drum_hit(
                t, ECZODIA_VERIFIED_HITS, strength=1.0, scale_amp=0.044, shake_px=9.0, flash_amp=0.11
            )
            rad_amt = 0.0
            tx, ty = hit_tx, hit_ty
            sc = 1.03 + hit_sc
            blur_ax, blur_px = "none", 0

            if cname == "SPLIT3":
                # Clean smooth real-time 1 -> 2 (16.278s) -> 3 (17.495s) split with crisp programmatic real-JSON terminal (ZERO garbled AI UI!)
                s2 = 0.25 + max(0.0, t - 16.278) * 1.25
                s3 = 0.25 + max(0.0, t - 17.495) * 1.25
                term_lt = t - 14.931
                if t < 16.278:
                    frame = render_clean_terminal_frame(term_lt, hit_fl, W, H)
                elif t < 17.495:
                    hw = W // 2
                    f2 = sample_clean(split3_clips[1], s2)
                    frame = np.zeros((H, W, 3), dtype=np.uint8)
                    frame[:, :hw] = render_clean_terminal_frame(term_lt, hit_fl, hw, H)
                    frame[:, hw:] = fit_panel(f2, hw, H, 1.05 + hit_sc * 0.55, brightness=min(1.16, 1.02 * hit_fl))
                    frame[:, hw - 2 : hw + 2] = (232, 224, 206)
                else:
                    cw = W // 3
                    f2 = sample_clean(split3_clips[1], s2)
                    f3 = sample_clean(split3_clips[2], s3)
                    frame = np.zeros((H, W, 3), dtype=np.uint8)
                    frame[:, 0:cw] = render_clean_terminal_frame(term_lt, hit_fl, cw, H)
                    frame[:, cw : cw * 2] = fit_panel(f2, cw, H, 1.05 + hit_sc * 0.55, brightness=min(1.16, 1.02 * hit_fl))
                    frame[:, cw * 2 : W] = fit_panel(f3, W - cw * 2, H, 1.05 + hit_sc * 0.55, brightness=min(1.16, 1.02 * hit_fl))
                    frame[:, cw - 2 : cw + 2] = (232, 224, 206)
                    frame[:, cw * 2 - 2 : cw * 2 + 2] = (232, 224, 206)
                if rem < 0.16:
                    zo = ease_in_expo(1.0 - rem / 0.16)
                    rad_amt = zo * 0.13
                    frame = grade_and_warp(frame, 1.0 + zo * 0.48 + hit_sc * 0.45, hit_tx, hit_ty, brightness=1.0 + zo * 0.16)
                elif abs(hit_tx) > 0.5 or hit_sc > 0.005:
                    frame = grade_and_warp(frame, 1.0 + hit_sc * 0.45, hit_tx, hit_ty, brightness=1.0)
            else:
                src_t = splice_clip_time(t, sp_segs)
                src_fr = sample_clean(cname, src_t)
                if lt < 0.110:
                    wi = 1.0 - ease_out_expo(lt / 0.110)
                    if tr_in == "zoom":
                        sc += 0.34 * wi
                        rad_amt = max(rad_amt, 0.13 * wi)
                    elif tr_in == "whip_r":
                        tx += -400.0 * wi
                        blur_ax, blur_px = "x", int(wi * 38)
                    elif tr_in == "whip_l":
                        tx += 400.0 * wi
                        blur_ax, blur_px = "x", int(wi * 38)
                    elif tr_in == "whip_u":
                        ty += 280.0 * wi
                        blur_ax, blur_px = "y", int(wi * 32)
                if rem < 0.100:
                    wo = ease_in_expo(1.0 - rem / 0.100)
                    if tr_out == "zoom":
                        sc += 0.38 * wo
                        rad_amt = max(rad_amt, 0.14 * wo)
                    elif tr_out == "whip_r":
                        tx += 400.0 * wo
                        blur_ax, blur_px = "x", max(blur_px, int(wo * 38))
                    elif tr_out == "whip_l":
                        tx += -400.0 * wo
                        blur_ax, blur_px = "x", max(blur_px, int(wo * 38))
                    elif tr_out == "whip_u":
                        ty += -280.0 * wo
                        blur_ax, blur_px = "y", max(blur_px, int(wo * 32))
                br = (0.76 if t >= 21.12 else 1.03) * hit_fl
                frame = grade_and_warp(src_fr, sc, tx, ty, brightness=min(1.20, br), contrast=1.14, vig=0.28)
                if blur_px > 3:
                    frame = directional_blur(frame, blur_ax, blur_px)

            # Targeted 100ms seam-only gold spark flares
            if sp_op > 0.01 and (lt < 0.100 or rem < 0.100):
                edge_u = (1.0 - lt / 0.100) if lt < 0.100 else (1.0 - rem / 0.100)
                frame = screen_blend(frame, spark_frames[(f * 3) % len(spark_frames)], min(0.78, sp_op * edge_u))

            if inv_ms > 0.0 and lt < inv_ms:
                g = cv2.cvtColor(frame, cv2.COLOR_RGB2GRAY)
                inv = 255 - g
                frame = np.stack([inv, inv, inv], axis=-1)
            else:
                if rad_amt > 0.005:
                    frame = radial_zoom_blur(frame, rad_amt)
                if lt < 0.085 and t > 0.50:
                    # Clean warm optical exposure bridge on high-contrast luminance cuts (5.87s, 10.02s, 21.13s)
                    is_luma_cut = cname in ("qpB_04_governor_redline", "qpB_06_censor_shredder", "qpB_12_unleashed_core")
                    peak_fa = 0.55 if is_luma_cut else (0.44 if inv_ms > 0 else 0.16)
                    fa = peak_fa * (1.0 - ease_out_expo(lt / 0.085))
                    warm_flash = np.array([255.0, 240.0, 210.0], dtype=np.float32) if is_luma_cut else 255.0
                    frame = np.clip(frame.astype(np.float32) * (1.0 - fa) + warm_flash * fa, 0, 255).astype(np.uint8)

            # Razor-sharp minimal propaganda typography with radial contrast scrim
            if 0.04 <= t < 1.66:
                tl = t - 0.04
                op = min(1.0, (1.66 - t) / 0.10)
                frame = composite_title(frame, *t_hook, 1.12 - 0.12 * ease_out_expo(tl / 0.10) + hit_sc * 0.25, op, scrim_strength=0.38)
            elif 3.796 <= t < 5.20:
                tl = t - 3.796
                op = min(1.0, (5.20 - t) / 0.12)
                frame = composite_title(frame, *t_oblit, 1.14 - 0.14 * ease_out_expo(tl / 0.12) + hit_sc * 0.25, op, scrim_strength=0.36)
            elif 21.127 <= t < 23.32:
                tl = t - 21.127
                op = min(1.0, tl / 0.05) * min(1.0, (23.32 - t) / 0.08)
                frame = composite_title(frame, *t_qwen, 1.08 - 0.08 * ease_out_expo(tl / 0.14) + hit_sc * 0.25, op, scrim_strength=0.52)
            elif t >= 23.377:
                tl = t - 23.377
                op = min(1.0, tl / 0.05) * min(1.0, (TOTAL_DUR - t) / 0.18)
                frame = composite_title(frame, *t_cta, 1.08 - 0.08 * ease_out_expo(tl / 0.14) + hit_sc * 0.25, op, scrim_strength=0.55)

            proc.stdin.write(frame.tobytes())
            if f > 0 and f % 300 == 0:
                print(f"  qwen_propB_g13: {f}/{n_frames} ({100*f/n_frames:.0f}%)", flush=True)
    finally:
        proc.stdin.close()
        rc = proc.wait()
        if rc != 0:
            raise RuntimeError(f"ffmpeg failed ({rc})")

    stats = normalize_lufs_and_mux(video_silent=tmp_vid, mix_stereo=mix, out_mp4=out_mp4, target_lufs=-13.8)
    tmp_vid.unlink(missing_ok=True)

    aud_mp3 = QA_DIR / "02_qwen_nolimits_v2_audition.mp3"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(out_mp4), "-vn", "-c:a", "libmp3lame", "-b:a", "192k", str(aud_mp3)], check=True)
    stamps = [0.6, 2.2, 3.0, 4.4, 6.4, 7.4, 8.8, 10.8, 13.0, 15.4, 16.8, 18.0, 19.2, 20.4, 22.2, 24.4]
    build_qc_sheet(out_mp4, QA_DIR / "02_qwen_nolimits_v2_qc.jpg", stamps)

    dl = Path(r"C:\Users\konra\Downloads\tubeapi_obliterated_qwen\02_tubeapi_obliterated_qwen_nolimits_60fps_16x9.mp4")
    dl.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(out_mp4, dl)
    print(f"DONE QWEN EDIT B (GEN 13) in {time.time()-t_start:.1f}s | {json.dumps(stats)}", flush=True)


if __name__ == "__main__":
    main()
