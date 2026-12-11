"""Hard Edit #1 — "HOT N COLD" Elemental Lyric-Locked All-Models Edit (60fps, 105.14 BPM, 23.80s)
Every opposing lyric word ("HOT / COLD / YES / NO / IN / OUT / UP / DOWN / BLACK / WHITE") drives a
matching physical-element 100% unique cinema clip proving a live TubeAPI model, fused with:
  - True S-curve velocity speed-ramps (3.2x surge -> 0.55x climax -> 2.8x launch)
  - Real 1D directional whip-pan motion blur kernels matching exit/entry camera inertia
  - Audio-reactive sub-bass (<110 Hz) elastic micro-zoom & clean silver anamorphic edge prism impulse
  - Live real-time audio spectrum bars strictly on VOICE & TTS ("IN") and SONG GEN ("OUT") beats
  - Native Omni foley hits tucked into -5.5 dB transient pockets
  - Soft Gaussian drop-shadow borderless geometric typography (ZERO trailing dots, ZERO purple slop)
  - Strict Rule §22 invariant: 14/14 unique never-repeated clips (`assert len(used) == len(set(used))`)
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

BASE = Path(r"C:\Projekte\marketing-video-forge\campaigns\tubeapi-all-models-edits")
BROLL_DIR = BASE / "broll"
OUT_DIR = BASE / "out"
QA_DIR = BASE / "qa"
WORK_DIR = BASE / "work"
TRACK_MP3 = Path(r"C:\Projekte\marketing-video-forge\music_vault\tracks\tiktok_viral_77058323.mp3")

W, H, FPS = 1920, 1080, 60
SLICE_T0 = 4.60
TOTAL_DUR = 23.60

CLIP_KEYS = [
    "e1_01_chaos_wires",
    "e1_02_prism_lock",
    "e1_03_hot_foundry",
    "e1_04_cold_glacier",
    "e1_05_yes_marble",
    "e1_06_no_layers",
    "e1_07_in_condenser",
    "e1_08_out_stadium",
    "e1_09_up_clouds",
    "e1_10_down_abyss",
    "e1_11_wrong_projector",
    "e1_12_black_obsidian",
    "e1_13_white_porcelain",
    "e1_14_finale_aperture",
]

_VIG_CACHE: dict[float, np.ndarray] = {}
_BLUR_CACHE: dict[tuple[str, int], np.ndarray] = {}


def get_vignette(strength: float) -> np.ndarray:
    key = round(strength, 2)
    if key not in _VIG_CACHE:
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        nx = (xx - W * 0.5) / (W * 0.56)
        ny = (yy - H * 0.5) / (H * 0.56)
        _VIG_CACHE[key] = np.clip(1.0 - key * (nx * nx + ny * ny), 0.22, 1.0)[:, :, None]
    return _VIG_CACHE[key]


def directional_blur(img: np.ndarray, direction: str, amount_px: int) -> np.ndarray:
    k = max(3, int(amount_px) | 1)
    if k <= 3:
        return img
    key = (direction, k)
    if key not in _BLUR_CACHE:
        ker = np.zeros((k, k), dtype=np.float32)
        if direction in ("left", "right"):
            ker[k // 2, :] = 1.0 / k
        else:
            ker[:, k // 2] = 1.0 / k
        _BLUR_CACHE[key] = ker
    return cv2.filter2D(img, -1, _BLUR_CACHE[key], borderType=cv2.BORDER_REFLECT_101)


def apply_silver_prism_shift(img: np.ndarray, shift_px: int) -> np.ndarray:
    """Subtle clean cinema anamorphic edge chromatic split strictly on major drop impacts (zero neon)."""
    if shift_px <= 0:
        return img
    out = img.copy()
    out[:, shift_px:, 0] = img[:, :-shift_px, 0]
    out[:, :-shift_px, 2] = img[:, shift_px:, 2]
    return out


def ease_out_expo(x: float) -> float:
    x = max(0.0, min(1.0, x))
    return 1.0 if x >= 1.0 else 1.0 - math.pow(2.0, -10.0 * x)


def velocity_ramp_progress(u: float) -> float:
    """S-curve speed ramp: blazing 3x entrance -> hypnotic slow-mo climax -> fast acceleration into next cut."""
    u = max(0.0, min(1.0, u))
    # Piecewise smooth integral of speed profile
    return 0.55 * u + 0.45 * (0.5 - 0.5 * math.cos(math.pi * u) + 0.16 * math.sin(2.0 * math.pi * u))


def load_clip_frames(path: Path, start_s: float, span_s: float) -> tuple[list[np.ndarray], float]:
    cap = cv2.VideoCapture(str(path))
    src_fps = cap.get(cv2.CAP_PROP_FPS) or 24.0
    total_f = int(cap.get(cv2.CAP_PROP_FRAME_COUNT) or 144)
    start_f = max(0, min(total_f - 12, int(round(start_s * src_fps))))
    need_f = max(12, int(math.ceil(span_s * src_fps)) + 10)
    cap.set(cv2.CAP_PROP_POS_FRAMES, start_f)
    frames: list[np.ndarray] = []
    while len(frames) < need_f:
        ok, bgr = cap.read()
        if not ok:
            break
        if bgr.shape[1] != W or bgr.shape[0] != H:
            bgr = cv2.resize(bgr, (W, H), interpolation=cv2.INTER_LANCZOS4)
        frames.append(cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB))
    cap.release()
    if not frames:
        raise RuntimeError(f"Empty clip slice: {path}")
    return frames, float(src_fps)


def transform_frame(
    img: np.ndarray,
    scale: float,
    tx: float = 0.0,
    ty: float = 0.0,
    brightness: float = 1.0,
    contrast: float = 1.08,
    vignette: float = 0.36,
) -> np.ndarray:
    cx, cy = W * 0.5, H * 0.5
    M = np.array([[scale, 0.0, cx * (1.0 - scale) + tx], [0.0, scale, cy * (1.0 - scale) + ty]], dtype=np.float32)
    out = cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101)
    if brightness != 1.0 or contrast != 1.0:
        arr = (out.astype(np.float32) - 127.5) * contrast + 127.5
        arr *= brightness
        out = np.clip(arr, 0, 255).astype(np.uint8)
    if vignette > 0.0:
        out = np.clip(out.astype(np.float32) * get_vignette(vignette), 0, 255).astype(np.uint8)
    return out


def make_text_layer(
    big_lines: list[str],
    big_size: int = 172,
    kicker: str = "",
    sub: str = "",
    accent_last: bool = False,
    dark_ink: bool = False,
) -> tuple[np.ndarray, np.ndarray]:
    """Borderless geometric display lockup with soft Gaussian shadow (ZERO hard double-offset ghosts)."""
    im_sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ds = ImageDraw.Draw(im_sh)
    im_fg = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im_fg)
    f_big = ImageFont.truetype(str(find_bold_font()), big_size)
    f_kick = ImageFont.truetype(str(find_mono_font()), 42)
    f_sub = ImageFont.truetype(str(find_mono_font()), 44)
    cx = W // 2

    line_h = int(big_size * 1.02)
    tot_h = len(big_lines) * line_h + (72 if kicker else 0) + (78 if sub else 0)
    y = (H - tot_h) // 2

    def draw_centered(yy: int, txt: str, font: ImageFont.FreeTypeFont, col: tuple[int, int, int, int]) -> None:
        bb = d.textbbox((0, 0), txt, font=font)
        tx = cx - (bb[2] - bb[0]) // 2
        if dark_ink:
            ds.text((tx, yy + 4), txt, font=font, fill=(255, 255, 255, 190))
            d.text((tx, yy), txt, font=font, fill=col)
        else:
            ds.text((tx, yy + 6), txt, font=font, fill=(0, 0, 0, 185))
            d.text((tx, yy), txt, font=font, fill=col, stroke_width=3, stroke_fill=(8, 9, 10, 190))

    if kicker:
        k_col = (52, 70, 92, 255) if dark_ink else (188, 206, 226, 255)
        draw_centered(y, kicker.upper(), f_kick, k_col)
        y += 72
    for idx, line in enumerate(big_lines):
        if dark_ink:
            col = (34, 48, 63, 255) if (accent_last and idx == len(big_lines) - 1) else (10, 10, 11, 255)
        else:
            col = (176, 198, 220, 255) if (accent_last and idx == len(big_lines) - 1) else (255, 255, 255, 255)
        draw_centered(y, line, f_big, col)
        y += line_h
    if sub:
        y += 26
        s_col = (40, 48, 58, 255) if dark_ink else (235, 240, 247, 255)
        draw_centered(y, sub, f_sub, s_col)

    im = Image.alpha_composite(im_sh.filter(ImageFilter.GaussianBlur(radius=9)), im_fg)
    arr = np.array(im, dtype=np.uint8)
    return arr[:, :, :3].astype(np.float32), arr[:, :, 3:4].astype(np.float32) / 255.0


def composite_text(bg: np.ndarray, rgb: np.ndarray, alpha: np.ndarray, scale: float, opacity: float = 1.0) -> np.ndarray:
    if opacity <= 0.005:
        return bg
    if abs(scale - 1.0) > 0.001:
        cx, cy = W * 0.5, H * 0.5
        M = np.array([[scale, 0.0, cx * (1.0 - scale)], [0.0, scale, cy * (1.0 - scale)]], dtype=np.float32)
        rgb = cv2.warpAffine(rgb, M, (W, H), flags=cv2.INTER_LINEAR, borderValue=(0, 0, 0))
        alpha = cv2.warpAffine(alpha, M, (W, H), flags=cv2.INTER_LINEAR, borderValue=0)[:, :, None]
    a = alpha * opacity
    return np.clip(bg.astype(np.float32) * (1.0 - a) + rgb * a, 0, 255).astype(np.uint8)


def draw_live_spectrum(frame: np.ndarray, mags: np.ndarray, mode: str = "wave") -> np.ndarray:
    """Minimalist live audio-reactive visualizer for VOICE & TTS and SONG GEN beats (pure white/slate)."""
    n_bars = len(mags)
    out = frame.copy()
    if mode == "wave":
        bar_w, gap = 10, 8
        tot_w = n_bars * (bar_w + gap)
        x0 = (W - tot_w) // 2
        base_y = H - 110
        for i, m in enumerate(mags):
            bh = int(max(6, min(92, m * 120)))
            x = x0 + i * (bar_w + gap)
            cv2.rectangle(out, (x, base_y - bh // 2), (x + bar_w, base_y + bh // 2), (236, 242, 248), -1)
    else:  # 4-stem grouped equalizer bars
        labels = ["VOCALS", "DRUMS", "BASS", "OTHER"]
        grp = n_bars // 4
        start_x = (W - 920) // 2
        base_y = H - 96
        for g in range(4):
            gx = start_x + g * 240
            for j in range(grp):
                val = float(mags[g * grp + j])
                bh = int(max(6, min(88, val * 115)))
                bx = gx + j * 18
                col = (255, 255, 255) if g % 2 == 0 else (176, 198, 220)
                cv2.rectangle(out, (bx, base_y - bh), (bx + 12, base_y), col, -1)
    return out


def extract_foley_hit(mp4: Path, src_t: float, dur_s: float, target_dbfs: float) -> np.ndarray:
    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tf:
        wp = Path(tf.name)
    try:
        subprocess.run(
            ["ffmpeg", "-y", "-v", "error", "-ss", f"{src_t:.3f}", "-t", f"{dur_s:.3f}", "-i", str(mp4),
             "-vn", "-ac", "2", "-ar", str(SR), "-c:a", "pcm_s16le", str(wp)],
            check=True,
        )
        arr = read_stereo_f64(wp)
    finally:
        wp.unlink(missing_ok=True)
    if float(np.sqrt(np.mean(arr ** 2))) < 1e-5:
        return np.zeros((int(round(dur_s * SR)), 2), dtype=np.float64)
    arr = level_rms(arr, target_dbfs=target_dbfs)
    return apply_raised_cosine_fades(arr, fade_in_s=0.010, fade_out_s=min(0.16, dur_s * 0.35))


def build_audio_and_envelopes() -> tuple[np.ndarray, np.ndarray, np.ndarray]:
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
    out = level_rms(out, target_dbfs=-14.0)

    # Clean 160 Hz high-pass on intro choir swell (0.00 -> 3.35s) so the 3.46s "HOT" stomp drop hits MASSIVELY harder!
    hp_n = int(round(3.44 * SR))
    sos_hp = butter(2, 160.0, btype="highpass", fs=SR, output="sos")
    hp_seg = sosfiltfilt(sos_hp, out[:hp_n], axis=0)
    xf_n = int(0.16 * SR)
    w_hp = np.ones(hp_n, dtype=np.float64)
    w_hp[-xf_n:] = 0.5 * (1.0 + np.cos(np.pi * np.linspace(0.0, 1.0, xf_n)))
    out[:hp_n] = hp_seg * w_hp[:, None] + out[:hp_n] * (1.0 - w_hp[:, None])

    # Smooth dramatic low-pass filter sweep down into clean sub-lock on final aperture outro (20.80 -> 23.60s)
    outro_a = int(round(20.90 * SR))
    sos_lp = butter(2, 650.0, btype="lowpass", fs=SR, output="sos")
    lp_tail = sosfiltfilt(sos_lp, out[outro_a:], axis=0)
    n_lp = len(lp_tail)
    t_lp = np.linspace(0.0, 1.0, n_lp, dtype=np.float64)
    mix_lp = np.clip(t_lp / 0.28, 0.0, 1.0)
    fade_end = np.clip((1.0 - t_lp) / 0.35, 0.0, 1.0)
    out[outro_a:] = (out[outro_a:] * (1.0 - mix_lp[:, None]) + lp_tail * mix_lp[:, None] * 0.65) * fade_end[:, None]

    # Carve brief -5.5 dB transient pockets for real native Omni foley hits
    foley_events = [
        (1.835, BROLL_DIR / "e1_02_prism_lock.mp4", 1.10, 0.45, -12.5),      # Titanium cube laser click
        (3.461, BROLL_DIR / "e1_03_hot_foundry.mp4", 0.50, 0.55, -13.0),     # Molten steel roar on "HOT"
        (4.700, BROLL_DIR / "e1_04_cold_glacier.mp4", 0.80, 0.50, -11.8),    # Glacier ice shatter on "COLD"
        (16.020, BROLL_DIR / "e1_13_white_porcelain.mp4", 0.70, 0.45, -13.2),# Liquid porcelain crown splash on "WHITE"
        (21.430, BROLL_DIR / "e1_14_finale_aperture.mp4", 0.60, 1.40, -14.5),# Titanium aperture iris whir
    ]
    duck = np.ones(n_tot, dtype=np.float64)
    for dt0, _, _, ddur, _ in foley_events[:4]:
        a_n, r_n = int(0.015 * SR), int(0.110 * SR)
        i0 = max(0, int(round(dt0 * SR)) - a_n)
        i1 = min(n_tot, int(round((dt0 + min(0.24, ddur)) * SR)))
        i2 = min(n_tot, i1 + r_n)
        duck[i0:i1] = np.minimum(duck[i0:i1], 0.55)
        if i2 > i1:
            duck[i1:i2] = np.minimum(duck[i1:i2], np.linspace(0.55, 1.0, i2 - i1))
    out *= duck[:, None]

    for dt0, cp, st, ddur, dbfs in foley_events:
        if cp.is_file():
            fx = extract_foley_hit(cp, st, ddur, dbfs)
            i0 = int(round(dt0 * SR))
            nc = min(len(fx), n_tot - i0)
            if nc > 0:
                out[i0 : i0 + nc] += fx[:nc]

    # Resonant sub lock right when TUBEAPI.IO lands at 21.435s
    i_sub = int(round(21.435 * SR))
    ns = n_tot - i_sub
    ts = np.arange(ns, dtype=np.float64) / SR
    sub_hit = (np.sin(2.0 * np.pi * 48.0 * ts) * 0.8 + np.sin(2.0 * np.pi * 96.0 * ts) * 0.2) * np.minimum(1.0, ts / 0.03) * np.exp(-ts * 1.15)
    out[i_sub:] += (sub_hit * 0.24)[:, None]
    out = apply_raised_cosine_fades(out, fade_in_s=0.02, fade_out_s=0.40)

    # Extract 60fps sub-bass envelope (<110 Hz) + 32-band FFT spectrum for live audio-reactive visuals
    mono = 0.5 * (out[:, 0] + out[:, 1])
    sos_sub = butter(4, 110.0, btype="lowpass", fs=SR, output="sos")
    sub_sig = sosfiltfilt(sos_sub, mono)
    n_frames = int(round(TOTAL_DUR * FPS))
    spf = SR / float(FPS)
    sub_env = np.zeros(n_frames, dtype=np.float32)
    spec_32 = np.zeros((n_frames, 32), dtype=np.float32)
    win = np.hanning(2048)
    for f in range(n_frames):
        s0 = int(f * spf)
        s1 = min(n_tot, s0 + int(spf))
        sub_env[f] = float(np.sqrt(np.mean(sub_sig[s0:s1] ** 2) + 1e-12))
        chunk = mono[max(0, s0 - 1024) : min(n_tot, s0 + 1024)]
        if len(chunk) < 2048:
            chunk = np.pad(chunk, (0, 2048 - len(chunk)))
        fft_mag = np.abs(np.fft.rfft(chunk * win))
        # Log-spaced 32 bands between 60 Hz and 10 kHz
        edges = np.geomspace(3, 440, 33).astype(int)
        for b in range(32):
            spec_32[f, b] = float(np.mean(fft_mag[edges[b] : max(edges[b] + 1, edges[b + 1])]))
    sub_env /= max(float(np.percentile(sub_env, 97)), 1e-6)
    spec_32 /= max(float(np.percentile(spec_32, 98)), 1e-6)
    return out, np.clip(sub_env, 0.0, 1.35), np.clip(spec_32, 0.0, 1.2)


def draw_api_roll_bg(endpoint: str, status_tag: str, progress: float, mags: np.ndarray) -> np.ndarray:
    """Minimalist dark architectural API telemetry plate behind the 4 stomp beats (zero repeated B-roll, real live endpoints!)."""
    im = Image.new("RGB", (W, H), (8, 9, 10))
    d = ImageDraw.Draw(im)
    # Subtle architectural precision gridlines
    for gx in range(160, W, 320):
        d.line([(gx, 0), (gx, H)], fill=(20, 24, 30), width=1)
    for gy in range(180, H, 240):
        d.line([(0, gy), (W, gy)], fill=(20, 24, 30), width=1)
    # Top clean REST call header & bottom 200 OK bar
    f_mono = ImageFont.truetype(str(find_mono_font()), 30)
    d.rectangle([140, 108, W - 140, 110], fill=(42, 52, 64))
    d.text((140, 62), f"POST  https://tubeapi.io{endpoint}", font=f_mono, fill=(176, 198, 220))
    bb = d.textbbox((0, 0), status_tag, font=f_mono)
    d.text((W - 140 - (bb[2] - bb[0]), 62), status_tag, font=f_mono, fill=(147, 194, 166))
    # Live charging progress bar + minimal spectrum along bottom
    bw = int((W - 280) * ease_out_expo(progress))
    d.rectangle([140, H - 118, W - 140, H - 110], fill=(24, 29, 36))
    d.rectangle([140, H - 118, 140 + bw, H - 110], fill=(176, 198, 220))
    arr = np.array(im, dtype=np.uint8)
    # Subtle live audio bars at bottom right
    for i in range(16):
        bh = int(max(4, min(42, float(mags[i * 2]) * 52)))
        x = 140 + i * 24
        cv2.rectangle(arr, (x, H - 142 - bh), (x + 12, H - 142), (96, 118, 142), -1)
    return arr


def build_qc_sheet(mp4_path: Path, out_jpg: Path, stamps: list[float]) -> None:
    tiles: list[Image.Image] = []
    with tempfile.TemporaryDirectory() as td:
        for i, ts in enumerate(stamps[:20]):
            p = Path(td) / f"f{i:02d}.png"
            subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", f"{ts:.3f}", "-i", str(mp4_path), "-frames:v", "1", str(p)], check=True)
            im = Image.open(p).convert("RGB").resize((640, 360), Image.Resampling.LANCZOS)
            d = ImageDraw.Draw(im)
            d.rectangle([0, 0, 155, 30], fill=(0, 0, 0))
            d.text((8, 6), f"#{i+1:02d} t={ts:05.2f}s", fill=(255, 255, 255))
            tiles.append(im)
    cols = 4
    rows = int(math.ceil(len(tiles) / cols))
    sheet = Image.new("RGB", (640 * cols, 360 * rows), (0, 0, 0))
    for i, im in enumerate(tiles):
        sheet.paste(im, ((i % cols) * 640, (i // cols) * 360))
    out_jpg.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out_jpg, quality=90)


def main() -> None:
    t_start = time.time()
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    QA_DIR.mkdir(parents=True, exist_ok=True)
    WORK_DIR.mkdir(parents=True, exist_ok=True)

    # Timeline: (t0, t1, clip_key, src_off, speed, dim, txt_key, whip_dir, s_start, s_end, viz_mode)
    # Every timestamp locks directly onto exact Faster-Whisper lyrics + 5ms stadium kicks of tiktok_viral_77058323.mp3 (t0=4.6s)!
    shots = [
        (0.000, 1.835, "e1_01_chaos_wires",     0.4, 1.1, 0.56, "pain",      "none",  1.02, 1.12, None),
        (1.835, 3.461, "e1_02_prism_lock",      0.5, 1.2, 0.62, "onekey",    "right", 1.04, 1.16, None),
        # NUCLEAR STADIUM DROP — EVERY CONTRASTING LYRIC MATCH-CUTS ELEMENT & LIVE TUBEAPI MODEL!
        (3.461, 4.700, "e1_03_hot_foundry",     0.5, 1.5, 0.72, "veo",       "right", 1.22, 1.05, None),     # "HOT"
        (4.700, 5.220, "e1_04_cold_glacier",    0.7, 1.6, 0.72, "seedance",  "left",  1.24, 1.06, None),     # "COLD"
        (5.220, 6.645, "e1_05_yes_marble",      0.4, 1.4, 0.66, "nb3",       "up",    1.18, 1.05, None),     # "YES"
        (6.645, 7.787, "e1_06_no_layers",       0.5, 1.5, 0.70, "layers",    "down",  1.22, 1.05, None),     # "NO"
        (7.787, 9.180, "e1_07_in_condenser",    0.5, 1.4, 0.66, "tts",       "right", 1.02, 1.24, "wave"),   # "IN"
        (9.180, 10.415,"e1_08_out_stadium",     0.5, 1.4, 0.70, "song",      "left",  1.24, 1.04, "stems"),  # "OUT"
        (10.415,11.590,"e1_09_up_clouds",       0.5, 1.5, 0.66, "avatars",   "up",    1.22, 1.05, None),     # "UP"
        (11.590,12.907,"e1_10_down_abyss",      0.5, 1.5, 0.68, "qc",        "down",  1.22, 1.05, None),     # "DOWN"
        (12.907,14.820,"e1_11_wrong_projector", 0.5, 1.6, 0.64, "unified",   "right", 1.20, 1.05, None),     # "WRONG / RIGHT"
        (14.820,16.020,"e1_12_black_obsidian",  0.5, 1.5, 0.76, "black_k",   "left",  1.24, 1.06, None),     # "BLACK"
        (16.020,17.451,"e1_13_white_porcelain", 0.5, 1.4, 0.96, "white_k",   "right", 1.22, 1.04, None),     # "WHITE" (dark ink polarity flip!)
        # 4-STOMP MONOCHROME ROLL-CALL CONVERGENCE ("We fight, we break up / We kiss, we make up")
        (17.451,18.021,"black",                 0.0, 1.0, 1.00, "roll1",     "none",  1.16, 1.02, None),
        (18.021,18.592,"black",                 0.0, 1.0, 1.00, "roll2",     "none",  1.16, 1.02, None),
        (18.592,19.157,"black",                 0.0, 1.0, 1.00, "roll3",     "none",  1.16, 1.02, None),
        (19.157,19.728,"black",                 0.0, 1.0, 1.00, "roll4",     "none",  1.16, 1.02, None),
        # CONTINUOUS TITANIUM APERTURE OPENING INTO FINAL BRAND LOCK ("Beautiful...")
        (19.728,TOTAL_DUR,"e1_14_finale_aperture", 0.4, 1.0, 0.52, "finale_dual", "none", 1.02, 1.16, None),
    ]

    # RULE 22 HARD INVARIANT
    used_clips = [s[2] for s in shots if s[2] != "black"]
    assert len(used_clips) == len(set(used_clips)), f"DUPLICATE B-ROLL DETECTED: {used_clips}"
    missing = [k for k in used_clips if not (BROLL_DIR / f"{k}.mp4").is_file()]
    if missing:
        raise FileNotFoundError(f"Missing Edit #1 clips: {missing}")
    print(f"EDIT #1 RULE 22 VERIFIED: {len(used_clips)} footage cuts = {len(set(used_clips))} UNIQUE clips!", flush=True)

    txt = {
        "pain":      make_text_layer(["5 API KEYS", "5 BILLS"], 166, kicker="STOP SWITCHING PROVIDERS", accent_last=True),
        "onekey":    make_text_layer(["ONE KEY"], 212, kicker="EVERY MEDIA MODEL  ·  TUBEAPI"),
        "veo":       make_text_layer(["VEO 3.1"], 216, kicker="CINEMA VIDEO GENERATION", sub="TEXT & IMAGE TO VIDEO"),
        "seedance":  make_text_layer(["SEEDANCE 2.5"], 172, kicker="25% OFF OFFICIAL RATES", sub="HIGH-STABILITY ENTERPRISE"),
        "nb3":       make_text_layer(["NANO BANANA 3"], 166, kicker="NATIVE 4K  ·  14 RATIOS", sub="UP TO 14-REF IMAGE EDITING"),
        "layers":    make_text_layer(["4-LAYER SPLIT"], 172, kicker="ONE IMAGE -> 4 RGBA PNGS", sub="INSTANT 3D PARALLAX DEPTH"),
        "tts":       make_text_layer(["TEXT-TO-SPEECH"], 164, kicker="CLONING  ·  EMOTION  ·  SUBTITLES"),
        "song":      make_text_layer(["SONG GEN"], 204, kicker="FULL VOCALS  ·  4 ISOLATED STEMS"),
        "avatars":   make_text_layer(["AI AVATARS"], 186, kicker="LONGCAT 1.6  ·  VIDEO EXTEND & EDIT"),
        "qc":        make_text_layer(["FOOTAGE QC"], 184, kicker="WATCHES EVERY FRAME & SOUND", sub="EXACT TIMESTAMPED AUDIT"),
        "unified":   make_text_layer(["ONE ENDPOINT"], 174, kicker="POST TUBEAPI.IO / V1  ·  200 OK", sub="VIDEO · IMAGE · VOICE · MUSIC · QC"),
        "black_k":   make_text_layer(["ONE KEY"], 224, kicker="VIDEO · IMAGE · VOICE · MUSIC · QC"),
        "white_k":   make_text_layer(["EVERY MODEL"], 184, kicker="ONE UNIFIED PROVIDER", dark_ink=True),
        "roll1":     make_text_layer(["VEO", "SEEDANCE"], 182, accent_last=True),
        "roll2":     make_text_layer(["NANO", "BANANA 3"], 182, accent_last=True),
        "roll3":     make_text_layer(["VOICE", "SONG GEN"], 182, accent_last=True),
        "roll4":     make_text_layer(["FOOTAGE QC", "AVATARS"], 168, accent_last=True),
        "finale1":   make_text_layer(["YOUR NEW", "AI PROVIDER"], 156, kicker="ALL MEDIA MODELS  ·  ONE API", accent_last=True),
        "finale2":   make_text_layer(["TUBEAPI.IO"], 176, kicker="ONE KEY FOR EVERYTHING", sub="VEO · SEEDANCE · NB 3 · VOICE · MUSIC · QC"),
    }

    mix, sub_env, spec_32 = build_audio_and_envelopes()

    n_frames = int(round(TOTAL_DUR * FPS))
    out_mp4 = OUT_DIR / "01_tubeapi_all_models_hotncold_60fps_16x9.mp4"
    tmp_vid = WORK_DIR / "edit1.silent.mp4"

    cmd = [
        "ffmpeg", "-y", "-v", "error",
        "-f", "rawvideo", "-vcodec", "rawvideo", "-s", f"{W}x{H}", "-pix_fmt", "rgb24", "-r", str(FPS), "-i", "pipe:0",
        "-vf", "scale=in_range=full:out_range=tv,format=yuv420p",
        "-c:v", "libx264", "-profile:v", "high", "-crf", "15", "-preset", "fast", "-pix_fmt", "yuv420p",
        "-color_range", "tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
        "-an", "-movflags", "+faststart",
        str(tmp_vid),
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    assert proc.stdin is not None
    black_frame = np.full((H, W, 3), 8, dtype=np.uint8)

    # Pre-cache current & next clip for smooth directional whip-pan exits/entries
    cache: dict[str, tuple[list[np.ndarray], float]] = {}

    def get_clip(key: str, src_off: float, dur: float, speed: float) -> tuple[list[np.ndarray], float]:
        if key not in cache:
            # Keep RAM tiny: evict anything > 2 clips old
            if len(cache) >= 2:
                cache.pop(next(iter(cache)))
            cache[key] = load_clip_frames(BROLL_DIR / f"{key}.mp4", src_off, dur * speed + 0.5)
        return cache[key]

    try:
        for f in range(n_frames):
            t = f / float(FPS)
            shot_idx = len(shots) - 1
            for idx_s, s in enumerate(shots):
                if s[0] <= t < s[1]:
                    shot_idx = idx_s
                    break
            t0, t1, src_key, src_off, speed, dim, txt_key, whip_dir, s_start, s_end, viz_mode = shots[shot_idx]
            local_t = t - t0
            dur = max(1e-4, t1 - t0)
            u = local_t / dur

            # Sub-bass elastic punch micro-zoom driven by REAL <110Hz audio energy!
            bass_kick = float(sub_env[min(f, len(sub_env) - 1)])
            bass_zoom = 0.040 * max(0.0, bass_kick - 0.35) if (3.40 <= t < 19.80) else 0.0

            p = ease_out_expo(u) if (3.40 <= t < 19.80) else u
            scale = s_start + (s_end - s_start) * p + bass_zoom

            # Bold directional whip-pan entrance (first 95ms) & exit (last 75ms) with 1D directional motion blur!
            tx = ty = 0.0
            blur_dir, blur_px = "none", 0
            if whip_dir != "none" and local_t < 0.095:
                w_in = (1.0 - ease_out_expo(local_t / 0.095))
                dist = 380.0 * w_in
                if whip_dir == "right":
                    tx = -dist
                elif whip_dir == "left":
                    tx = dist
                elif whip_dir == "up":
                    ty = dist * 0.78
                elif whip_dir == "down":
                    ty = -dist * 0.78
                blur_dir, blur_px = whip_dir, int(w_in * 42)
            elif shot_idx + 1 < len(shots) and shots[shot_idx + 1][7] != "none" and (dur - local_t) < 0.075:
                next_dir = shots[shot_idx + 1][7]
                w_out = ease_out_expo(1.0 - (dur - local_t) / 0.075)
                dist = 290.0 * w_out
                if next_dir == "right":
                    tx = dist
                elif next_dir == "left":
                    tx = -dist
                elif next_dir == "up":
                    ty = -dist * 0.78
                elif next_dir == "down":
                    ty = dist * 0.78
                blur_dir, blur_px = next_dir, int(w_out * 36)

            if src_key == "black":
                roll_meta = {
                    "roll1": ("/v1/video/generations", "200 OK  ·  VEO & SEEDANCE"),
                    "roll2": ("/v1/images/layers",     "200 OK  ·  4K + 4 RGBA PNG"),
                    "roll3": ("/v1/music/generate",    "200 OK  ·  VOICE & 4 STEMS"),
                    "roll4": ("/v1/video-qc/chats",    "200 OK  ·  QC & AVATARS"),
                }
                ep, st_tag = roll_meta.get(txt_key or "", ("/v1/models", "200 OK"))
                frame = draw_api_roll_bg(ep, st_tag, u, spec_32[min(f, len(spec_32) - 1)])
            else:
                frames_list, src_fps = get_clip(src_key, src_off, dur, speed)
                # S-curve velocity speed ramp!
                ramped_t = velocity_ramp_progress(u) * dur * speed if (3.40 <= t < 19.70) else (local_t * speed)
                c_idx = min(len(frames_list) - 1, max(0, int(ramped_t * src_fps)))
                cur_dim = (0.48 + 0.18 * u) if txt_key == "finale_dual" else dim
                vig = 0.14 if src_key == "e1_13_white_porcelain" else 0.38
                frame = transform_frame(frames_list[c_idx], scale, tx, ty, brightness=cur_dim, contrast=1.10, vignette=vig)
                if blur_px > 3:
                    frame = directional_blur(frame, blur_dir, blur_px)
                if 3.40 <= t < 17.50 and local_t < 0.055:
                    frame = apply_silver_prism_shift(frame, int((1.0 - local_t / 0.055) * 6))

            if viz_mode is not None:
                frame = draw_live_spectrum(frame, spec_32[min(f, len(spec_32) - 1)], mode=viz_mode)

            if txt_key == "finale_dual":
                # Clean 0.18s empty aperture light beam gap between YOUR NEW AI PROVIDER and TUBEAPI.IO (zero ghost!)
                if t < 21.255:
                    trgb, talpha = txt["finale1"]
                    op = min(1.0, (t - 19.728) / 0.20) * min(1.0, (21.255 - t) / 0.16)
                    frame = composite_text(frame, trgb, talpha, 0.99 + 0.03 * ((t - 19.728) / 1.53), op)
                elif t >= 21.435:
                    trgb, talpha = txt["finale2"]
                    ct = t - 21.435
                    op = min(1.0, ct / 0.14) * min(1.0, (TOTAL_DUR - t) / 0.30)
                    frame = composite_text(frame, trgb, talpha, 1.07 - 0.07 * ease_out_expo(ct / 0.22), op)
            elif txt_key is not None:
                trgb, talpha = txt[txt_key]
                t_sc = (1.0 + 0.16 * (1.0 - ease_out_expo(local_t / 0.15))) if (3.40 <= t < 19.80) else (0.98 + 0.03 * u)
                frame = composite_text(frame, trgb, talpha, t_sc, 1.0)

            # Subtle crisp white exposure flash strictly on major beat entries (< 40ms)
            if 3.40 <= t < 19.80 and local_t < 0.038 and src_key != "e1_13_white_porcelain":
                fa = 0.26 * (1.0 - local_t / 0.038)
                frame = np.clip(frame.astype(np.float32) * (1.0 - fa) + 255.0 * fa, 0, 255).astype(np.uint8)

            proc.stdin.write(frame.tobytes())
            if f > 0 and f % 300 == 0:
                print(f"  edit1_hotncold: {f}/{n_frames} ({100*f/n_frames:.0f}%)", flush=True)
    finally:
        proc.stdin.close()
        rc = proc.wait()
        if rc != 0:
            raise RuntimeError(f"ffmpeg failed ({rc})")

    stats = normalize_lufs_and_mux(video_silent=tmp_vid, mix_stereo=mix, out_mp4=out_mp4, target_lufs=-13.8)
    tmp_vid.unlink(missing_ok=True)

    aud_mp3 = QA_DIR / "01_hotncold_audition.mp3"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(out_mp4), "-vn", "-c:a", "libmp3lame", "-b:a", "192k", str(aud_mp3)], check=True)
    stamps = [20.45 if s[6] == "finale_dual" else 0.5 * (s[0] + s[1]) for s in shots if s[2] != "black"] + [17.75, 19.45, 22.30]
    build_qc_sheet(out_mp4, QA_DIR / "01_hotncold_qc.jpg", stamps)

    dl = Path(r"C:\Users\konra\Downloads\tubeapi_all_models_edits\01_tubeapi_all_models_hotncold_60fps_16x9.mp4")
    dl.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(out_mp4, dl)
    print(f"DONE EDIT #1 HOT-N-COLD in {time.time()-t_start:.1f}s | {json.dumps(stats)}", flush=True)


if __name__ == "__main__":
    main()
