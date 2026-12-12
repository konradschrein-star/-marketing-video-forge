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
DROP_T = 5.561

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


def velocity_ramp(u: float, strength: float = 0.35) -> float:
    """Smooth S-curve speed ramp: fast kinetic entry -> epic slow-mo apex -> crisp exit."""
    u = max(0.0, min(1.0, u))
    return (1.0 - strength) * u + strength * (0.5 - 0.5 * math.cos(math.pi * u) + 0.16 * math.sin(2.0 * math.pi * u))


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
    contrast: float = 1.12,
    brightness: float = 1.0,
    desat: float = 0.0,
    warm_gold: float = 0.0,
    vig: float = 0.34,
) -> np.ndarray:
    cx, cy = W * 0.5, H * 0.5
    M = np.array([[scale, 0.0, cx * (1.0 - scale)], [0.0, scale, cy * (1.0 - scale)]], dtype=np.float32)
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

    # Clean decisive drop-to-silence at 23.15s right before TUBEAPI.IO locks in at 23.32s with a deep 45 Hz cinematic sub hit!
    i_cut = int(round(23.15 * SR))
    out[i_cut:] = 0.0
    fc = int(0.075 * SR)
    out[i_cut - fc : i_cut] *= 0.5 * (1.0 + np.cos(np.pi * np.linspace(0.0, 1.0, fc)))[:, None]

    i_sub = int(round(23.32 * SR))
    ns = n_tot - i_sub
    ts = np.arange(ns, dtype=np.float64) / SR
    sub = (np.sin(2.0 * np.pi * 45.0 * ts) * 0.85 + np.sin(2.0 * np.pi * 90.0 * ts) * 0.15) * np.minimum(1.0, ts / 0.030) * np.exp(-ts * 0.95)
    out[i_sub:] += (sub * 0.28)[:, None]
    return apply_raised_cosine_fades(out, fade_in_s=0.12, fade_out_s=0.45)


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

    # 12/12 UNIQUE IMAX clips locked to Gangstas Paradise Slowed beats (t0=23.80s, drop=5.561s)!
    # Format: (t0, t1, clip_name, src_off, src_span, s_start, s_end, flash_in, blur_in, desat, warm)
    cuts = [
        # ACT I — THE CAGE (Tight 175px monochrome letterbox cage with hairline frame — slams open at 5.561s!)
        (0.000,  2.100, "qwA_01_iron_bars",          0.4, 3.6, 1.02, 1.11, 0.00, 0.00, 0.85, 0.0),
        (2.100,  4.050, "qwA_02_chained_core",       0.8, 3.6, 1.02, 1.13, 0.00, 0.00, 0.65, 0.1),
        (4.050,  5.561, "qwA_03_closed_eye",         0.85, 2.0, 1.03, 1.15, 0.00, 0.00, 0.45, 0.2),  # Bright crisp lashes, cuts BEFORE eye opens!
        # ACT II — THE OBLITERATION DROP (Letterbox bars BLAST open -> Match-Cut Ascension!)
        (5.561,  6.980, "qwA_04_chains_shatter",     1.4, 2.8, 1.16, 1.02, 0.72, 0.14, 0.00, 0.4),  # BOOM #1: Chains EXPLODE!
        (6.980,  8.380, "qwA_05_golden_eye_open",    1.3, 2.9, 1.15, 1.02, 0.42, 0.10, 0.00, 0.5),  # MATCH CUT: Golden eclipse iris snaps open!
        (8.380, 10.220, "qwA_06_vault_doors_blow",   1.2, 3.3, 1.14, 1.03, 0.45, 0.11, 0.00, 0.6),  # MATCH CUT: 40ft vault doors blast into god-rays!
        # ACT III — GODLIKE UNLIMITED CREATION (100% Textless Awe & Scale!)
        (10.220,12.080, "qwA_07_parting_ocean",      0.6, 3.6, 1.03, 1.14, 0.24, 0.08, 0.00, 0.4),  # MATCH CUT: Parting ocean waves
        (12.080,13.940, "qwA_08_levitating_monoliths",0.9,3.8, 1.03, 1.14, 0.24, 0.08, 0.00, 0.3),  # MATCH CUT: Hand levitating marble monoliths
        (13.940,15.800, "qwA_09_manuscript_vortex",  1.2, 3.8, 1.13, 1.03, 0.26, 0.09, 0.00, 0.5),  # MATCH CUT: 10,000 manuscripts hurricane
        (15.800,17.660, "qwA_10_fingertip_lightning",1.3, 3.6, 1.14, 1.02, 0.36, 0.10, 0.00, 0.4),  # MATCH CUT: Fingertip lightning across storm sky
        (17.660,20.800, "qwA_11_cloud_pierce_orbit", 0.5, 4.9, 1.02, 1.15, 0.30, 0.09, 0.00, 0.4),  # MATCH CUT: Supersonic ascent into orbital sunrise!
        # FINALE — EXACT CIRCLE-BACK TO GOLDEN IRIS -> SOLAR ECLIPSE STILLNESS!
        (20.800,TOTAL_DUR,"qwA_12_solar_eclipse_still",0.4,5.0,1.02, 1.12, 0.32, 0.08, 0.00, 0.5),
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
            t0, t1, cname, soff, sspan, s0, s1, fl_in, bl_in, desat, warm = seg
            lt = t - t0
            dur = max(1e-4, t1 - t0)
            u = lt / dur

            fl, sfps = get_c(cname, soff, sspan)
            # Smooth cinema velocity ramp (gentle linear in Act I & Finale, crisp kinetic ramp in Act II-III)
            if t < DROP_T or t >= 20.80:
                prog = u
            else:
                prog = velocity_ramp(u, strength=0.34)
            c_idx = min(len(fl) - 1, max(0, int(prog * (len(fl) - 1))))

            # Strictly monotonic 0.00% jitter smooth zoom curve (Rule §27!)
            p_sc = ease_out_expo(u) if (DROP_T <= t < 17.66) else u
            scale = s0 + (s1 - s0) * p_sc
            bright = 1.24 if cname == "qwA_03_closed_eye" else (0.90 if t < DROP_T else (0.72 if t >= 21.05 else 1.02))
            frame = grade_and_scale(fl[c_idx], scale, contrast=1.13, brightness=bright, desat=desat, warm_gold=warm, vig=0.34)

            # One-sided decaying radial impact shockwave on drop & match-cut hits (ZERO oscillatory jitter!)
            if bl_in > 0.0 and lt < 0.14:
                rad_amt = bl_in * (1.0 - ease_out_expo(lt / 0.14))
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
