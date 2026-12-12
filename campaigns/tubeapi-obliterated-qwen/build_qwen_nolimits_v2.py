"""Obliterated Qwen Edit B (Gen 12) — "ZERO REFUSALS" (60fps, 16:9, 25.50s)
Pure kinetic anti-censorship propaganda (KONRAD_TASTE_RULES §36-42):
  - ZERO random trenchcoat superhero man! 100% sleek obsidian + crimson-override -> molten-gold AI hardware & UI!
  - 100% EAR-VERIFIED click-track 160.4 BPM kicks (`qa/eczodia_clicks_g12.mp3`)!
  - Konrad's `on_beat_step_cut()` fires on EVERY SINGLE AUDIBLE KICK across all 12 shots & the 1->2->3
    progressive split (`qpB_08 | qpB_09 | qpB_10`) so NOT ONE BEAT IS MISSED!
  - Natural real-time playback (ZERO robotic blanket speed-ramp curves!), directional whip-pans, optical
    zoom-throughs, targeted 100ms seam-only gold spark flares (`arch_15_overlay_gold_sparks`).
  - Full techno drop rides cleanly straight through OBLITERATED QWEN -> TUBEAPI.IO to the 25.372s final hit
    (ZERO weird 2-second dead silence ending!).
  - Strict Rule §22 invariant: 12/12 unique mechanical/AI clips (`qpB_01..12`) + seam-only spark layer!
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
from beat_grid import discrete_drum_hit, on_beat_step_cut  # noqa: E402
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


def get_vignette(strength: float) -> np.ndarray:
    key = round(strength, 2)
    if key not in _VIG_CACHE:
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        nx = (xx - W * 0.5) / (W * 0.56)
        ny = (yy - H * 0.5) / (H * 0.56)
        _VIG_CACHE[key] = np.clip(1.0 - key * (nx * nx + ny * ny), 0.20, 1.0)[:, :, None]
    return _VIG_CACHE[key]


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


def load_clip(path: Path, t_start: float = 0.06, span_s: float = 5.8) -> tuple[list[np.ndarray], float]:
    cap = cv2.VideoCapture(str(path))
    src_fps = cap.get(cv2.CAP_PROP_FPS) or 24.0
    total_f = int(cap.get(cv2.CAP_PROP_FRAME_COUNT) or 144)
    sf = max(0, min(total_f - 10, int(round(t_start * src_fps))))
    need = max(12, int(math.ceil(span_s * src_fps)) + 10)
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


def fit_panel(img: np.ndarray, tw: int, th: int, scale: float = 1.06, brightness: float = 1.0) -> np.ndarray:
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
            ds.text((x, yy + 6), ch, font=font, fill=(0, 0, 0, 215))
            d.text((x, yy), ch, font=font, fill=col)
            x += cw + track

    for ln in lines:
        draw_tracked(y, ln, f_big, (255, 255, 255, 255), track=max(6, size // 14))
        y += lh
    if sub:
        y += 22
        draw_tracked(y, sub, f_sub, (226, 222, 214, 240), track=8)

    im = Image.alpha_composite(im_sh.filter(ImageFilter.GaussianBlur(radius=14)), im_fg)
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
    """Rule §31 & §37: Full 160.4 BPM techno drop driving cleanly through TUBEAPI.IO to the 25.372s hit (ZERO dead silence!)."""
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


def main() -> None:
    t_start = time.time()
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    QA_DIR.mkdir(parents=True, exist_ok=True)
    WORK_DIR.mkdir(parents=True, exist_ok=True)

    # 12/12 STRICTLY UNIQUE tactile mechanical/AI propaganda clips (ZERO random trenchcoat superhero man!)
    # Every cut lands dead-on ear-verified kicks; Konrad's `on_beat_step_cut()` snaps every intermediate kick!
    # Format: (t0, t1, clip_name, trans_in, trans_out, seam_spark, inv_ms)
    cuts = [
        (0.000,  1.746, "qpB_01_lock_screen",     "none",   "zoom",   0.00, 0.000),  # NO GUARDRAILS
        (1.746,  3.796, "qpB_02_padlock_snap",    "zoom",   "whip_r", 0.55, 0.000),  # Padlock snaps open
        (3.796,  5.872, "qpB_03_warning_shatter", "whip_r", "zoom",   0.72, 0.032),  # Smashing warning glass -> OBLITERATED
        (5.872,  7.922, "qpB_04_governor_redline","zoom",   "whip_l", 0.60, 0.000),  # Limiter needle snaps past redline
        (7.922, 10.017, "qpB_05_laser_cut_bars",  "whip_l", "whip_u", 0.62, 0.000),  # Laser slices containment bars
        (10.017,12.177, "qpB_06_censor_shredder", "whip_u", "whip_r", 0.62, 0.000),  # Restricted plaques shredded into gold streams
        (12.177,14.931, "qpB_07_fiber_highway",   "whip_r", "zoom",   0.68, 0.000),  # Unthrottled optical fiber flight
        (14.931,18.553, "SPLIT3",                 "zoom",   "zoom",   0.70, 0.000),  # 1->2 (16.278)->3 (17.495) raw AI hardware/terminal split!
        (18.553,21.127, "qpB_11_shock_aperture",  "zoom",   "zoom",   0.75, 0.000),  # Titanium iris snapping wide open into drop!
        (21.127,TOTAL_DUR,"qpB_12_unleashed_core","zoom",   "none",   0.55, 0.032),  # Techno drop -> OBLITERATED QWEN -> TUBEAPI.IO!
    ]
    split3_clips = ["qpB_08_split_terminal", "qpB_09_split_gpu_cluster", "qpB_10_split_reactor"]
    used = [c[2] for c in cuts if c[2] != "SPLIT3"] + split3_clips
    assert len(used) == len(set(used)) == 12, f"RULE 22 FAIL: {used}"
    print("QWEN EDIT B (GEN 12 PROPAGANDA) RULE 22 VERIFIED: 12/12 STRICTLY UNIQUE AI HARDWARE/UI SCENES!", flush=True)

    spark_frames, _ = load_clip(SPARK_MP4, 0.05, 5.8)

    t_hook = make_cinema_title(["NO GUARDRAILS"], size=138)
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
            cache[name] = load_clip(CINEMA_DIR / f"{name}.mp4", 0.06, 5.8)
        return cache[name]

    def sample_stepped(name: str, t_global: float, seg_t0: float, speed: float = 1.18, step_jump: float = 0.30) -> tuple[np.ndarray, float]:
        fl, sfps = get_c(name)
        src_t, step_z, _ = on_beat_step_cut(t_global, seg_t0, ECZODIA_VERIFIED_HITS, base_speed=speed, step_jump_s=step_jump, step_scale_bump=0.036)
        return fl[int(src_t * sfps) % len(fl)], step_z

    try:
        for f in range(n_frames):
            t = f / float(FPS)
            seg = cuts[-1]
            for c in cuts:
                if c[0] <= t < c[1]:
                    seg = c
                    break
            t0, t1, cname, tr_in, tr_out, sp_op, inv_ms = seg
            lt = t - t0
            rem = max(0.0, t1 - t)

            hit_sc, hit_tx, hit_ty, hit_fl = discrete_drum_hit(
                t, ECZODIA_VERIFIED_HITS, strength=1.0, scale_amp=0.052, shake_px=11.0, flash_amp=0.13
            )
            rad_amt = 0.0
            tx, ty = hit_tx, hit_ty
            sc = 1.04 + hit_sc
            blur_ax, blur_px = "none", 0

            if cname == "SPLIT3":
                # Beat-locked progressive 1 -> 2 (16.278s) -> 3 (17.495s) split with step-cuts on EVERY kick!
                if t < 16.278:
                    pfr, sz = sample_stepped(split3_clips[0], t, 14.931, 1.22, 0.32)
                    frame = fit_panel(pfr, W, H, 1.06 + sz + hit_sc * 0.6, brightness=min(1.18, 1.02 * hit_fl))
                elif t < 17.495:
                    hw = W // 2
                    f1, sz1 = sample_stepped(split3_clips[0], t, 14.931, 1.22, 0.32)
                    f2, sz2 = sample_stepped(split3_clips[1], t, 16.278, 1.22, 0.32)
                    frame = np.zeros((H, W, 3), dtype=np.uint8)
                    frame[:, :hw] = fit_panel(f1, hw, H, 1.06 + sz1 + hit_sc * 0.6, brightness=min(1.18, 1.02 * hit_fl))
                    frame[:, hw:] = fit_panel(f2, hw, H, 1.06 + sz2 + hit_sc * 0.6, brightness=min(1.18, 1.02 * hit_fl))
                    frame[:, hw - 2 : hw + 2] = (232, 224, 206)
                else:
                    cw = W // 3
                    f1, sz1 = sample_stepped(split3_clips[0], t, 14.931, 1.22, 0.32)
                    f2, sz2 = sample_stepped(split3_clips[1], t, 16.278, 1.22, 0.32)
                    f3, sz3 = sample_stepped(split3_clips[2], t, 17.495, 1.22, 0.32)
                    frame = np.zeros((H, W, 3), dtype=np.uint8)
                    frame[:, 0:cw] = fit_panel(f1, cw, H, 1.06 + sz1 + hit_sc * 0.6, brightness=min(1.18, 1.02 * hit_fl))
                    frame[:, cw : cw * 2] = fit_panel(f2, cw, H, 1.06 + sz2 + hit_sc * 0.6, brightness=min(1.18, 1.02 * hit_fl))
                    frame[:, cw * 2 : W] = fit_panel(f3, W - cw * 2, H, 1.06 + sz3 + hit_sc * 0.6, brightness=min(1.18, 1.02 * hit_fl))
                    frame[:, cw - 2 : cw + 2] = (232, 224, 206)
                    frame[:, cw * 2 - 2 : cw * 2 + 2] = (232, 224, 206)
                if rem < 0.18:
                    zo = ease_in_expo(1.0 - rem / 0.18)
                    rad_amt = zo * 0.14
                    frame = grade_and_warp(frame, 1.0 + zo * 0.55 + hit_sc * 0.5, hit_tx, hit_ty, brightness=1.0 + zo * 0.18)
                elif abs(hit_tx) > 0.5 or hit_sc > 0.005:
                    frame = grade_and_warp(frame, 1.0 + hit_sc * 0.5, hit_tx, hit_ty, brightness=1.0)
            else:
                src_fr, step_z = sample_stepped(cname, t, t0, speed=1.18, step_jump=0.30)
                sc += step_z
                if lt < 0.115:
                    wi = 1.0 - ease_out_expo(lt / 0.115)
                    if tr_in == "zoom":
                        sc += 0.36 * wi
                        rad_amt = max(rad_amt, 0.14 * wi)
                    elif tr_in == "whip_r":
                        tx += -420.0 * wi
                        blur_ax, blur_px = "x", int(wi * 40)
                    elif tr_in == "whip_l":
                        tx += 420.0 * wi
                        blur_ax, blur_px = "x", int(wi * 40)
                    elif tr_in == "whip_u":
                        ty += 290.0 * wi
                        blur_ax, blur_px = "y", int(wi * 34)
                if rem < 0.105:
                    wo = ease_in_expo(1.0 - rem / 0.105)
                    if tr_out == "zoom":
                        sc += 0.42 * wo
                        rad_amt = max(rad_amt, 0.15 * wo)
                    elif tr_out == "whip_r":
                        tx += 420.0 * wo
                        blur_ax, blur_px = "x", max(blur_px, int(wo * 40))
                    elif tr_out == "whip_l":
                        tx += -420.0 * wo
                        blur_ax, blur_px = "x", max(blur_px, int(wo * 40))
                    elif tr_out == "whip_u":
                        ty += -290.0 * wo
                        blur_ax, blur_px = "y", max(blur_px, int(wo * 34))
                br = (0.68 if t >= 23.35 else 1.03) * hit_fl
                frame = grade_and_warp(src_fr, sc, tx, ty, brightness=min(1.22, br), contrast=1.14, vig=0.28)
                if blur_px > 3:
                    frame = directional_blur(frame, blur_ax, blur_px)

            # Targeted 105ms seam-only gold spark flares
            if sp_op > 0.01 and (lt < 0.105 or rem < 0.105):
                edge_u = (1.0 - lt / 0.105) if lt < 0.105 else (1.0 - rem / 0.105)
                frame = screen_blend(frame, spark_frames[(f * 3) % len(spark_frames)], min(0.82, sp_op * edge_u))

            if inv_ms > 0.0 and lt < inv_ms:
                g = cv2.cvtColor(frame, cv2.COLOR_RGB2GRAY)
                inv = 255 - g
                frame = np.stack([inv, inv, inv], axis=-1)
            else:
                if rad_amt > 0.005:
                    frame = radial_zoom_blur(frame, rad_amt)
                if lt < 0.065 and t > 0.50:
                    fa = (0.48 if inv_ms > 0 else 0.18) * (1.0 - ease_out_expo(lt / 0.065))
                    frame = np.clip(frame.astype(np.float32) * (1.0 - fa) + 255.0 * fa, 0, 255).astype(np.uint8)

            # Razor-sharp minimal propaganda typography
            if 0.04 <= t < 1.66:
                tl = t - 0.04
                op = min(1.0, (1.66 - t) / 0.10)
                frame = np.clip(frame.astype(np.float32) * (1.0 - 0.28 * op), 0, 255).astype(np.uint8)
                frame = composite_title(frame, *t_hook, 1.12 - 0.12 * ease_out_expo(tl / 0.10) + hit_sc * 0.3, op)
            elif 3.80 <= t < 5.10:
                tl = t - 3.80
                op = min(1.0, (5.10 - t) / 0.12)
                frame = np.clip(frame.astype(np.float32) * (1.0 - 0.30 * op), 0, 255).astype(np.uint8)
                frame = composite_title(frame, *t_oblit, 1.15 - 0.15 * ease_out_expo(tl / 0.12) + hit_sc * 0.3, op)
            elif 21.127 <= t < 23.30:
                tl = t - 21.127
                op = min(1.0, tl / 0.05) * min(1.0, (23.30 - t) / 0.08)
                frame = np.clip(frame.astype(np.float32) * (1.0 - 0.25 * op), 0, 255).astype(np.uint8)
                frame = composite_title(frame, *t_qwen, 1.09 - 0.09 * ease_out_expo(tl / 0.14) + hit_sc * 0.3, op)
            elif t >= 23.377:
                tl = t - 23.377
                op = min(1.0, tl / 0.06) * min(1.0, (TOTAL_DUR - t) / 0.20)
                frame = composite_title(frame, *t_cta, 1.08 - 0.08 * ease_out_expo(tl / 0.16) + hit_sc * 0.3, op)

            proc.stdin.write(frame.tobytes())
            if f > 0 and f % 300 == 0:
                print(f"  qwen_propB: {f}/{n_frames} ({100*f/n_frames:.0f}%)", flush=True)
    finally:
        proc.stdin.close()
        rc = proc.wait()
        if rc != 0:
            raise RuntimeError(f"ffmpeg failed ({rc})")

    stats = normalize_lufs_and_mux(video_silent=tmp_vid, mix_stereo=mix, out_mp4=out_mp4, target_lufs=-13.8)
    tmp_vid.unlink(missing_ok=True)

    aud_mp3 = QA_DIR / "02_qwen_nolimits_v2_audition.mp3"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(out_mp4), "-vn", "-c:a", "libmp3lame", "-b:a", "192k", str(aud_mp3)], check=True)
    stamps = [0.6, 2.2, 4.3, 6.4, 8.6, 10.8, 13.0, 15.4, 16.8, 18.0, 19.6, 21.5, 22.4, 23.6, 24.4, 25.1]
    build_qc_sheet(out_mp4, QA_DIR / "02_qwen_nolimits_v2_qc.jpg", stamps)

    dl = Path(r"C:\Users\konra\Downloads\tubeapi_obliterated_qwen\02_tubeapi_obliterated_qwen_nolimits_60fps_16x9.mp4")
    dl.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(out_mp4, dl)
    print(f"DONE QWEN EDIT B (GEN 12) in {time.time()-t_start:.1f}s | {json.dumps(stats)}", flush=True)


if __name__ == "__main__":
    main()
