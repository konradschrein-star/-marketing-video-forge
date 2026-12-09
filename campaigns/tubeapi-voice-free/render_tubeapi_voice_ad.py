"""Render the flagship 1920x1080 @ 60fps reactive audio-visual commercial for TubeAPI Free Unlimited Voices.

100% Live TubeAPI Proof:
  - Audio: 7 live TubeAPI Voice stunts (vx_st_kero) + 2 live TubeAPI Music beds (documentary cello + launch swell)
  - Visuals: Sample-accurate 60fps live oscilloscope, studio capsules, cinema harmonic waves, 64-bar peak-hold
    spectrum, robotic-vs-living wave proof, 9-style live matrix, and monumental FOMO finale
  - Palette: Strict TubeAPI Look B Gallery White (#FCFCFC) + Deep Obsidian (#08090A) + Slate Blue (#22303F/#4F6782/#7A94B0)
  - Zero purple/indigo/neon/traffic-lights, zero em/en dashes, zero trailing dots, zero vendor leaks, zero zoompan
"""
from __future__ import annotations

import json
import math
import subprocess
import sys
import tempfile
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import cv2
import numpy as np
import soundfile as sf
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(r"C:\Projekte\marketing-video-forge\tools")))
from viral_master_lib import (  # noqa: E402
    SR,
    find_mono_font,
    find_styled_sub_font,
    probe_duration,
)

BASE = Path(r"C:\Projekte\marketing-video-forge\campaigns\tubeapi-voice-free")
WORK_DIR = BASE / "master_work"
OUT_DIR = BASE / "out"
QA_DIR = BASE / "qa"
OUT_MP4 = OUT_DIR / "01_tubeapi_free_unlimited_voices_16x9.mp4"

W = 1920
H = 1080
FPS = 60

# Strict TubeAPI Design Tokens (RGB -> converted to BGR for OpenCV drawing where needed)
LIGHT_BG = (252, 252, 252)       # #FCFCFC
LIGHT_LINE = (224, 228, 234)     # #E0E4EA
LIGHT_INK = (10, 10, 11)         # #0A0A0B
LIGHT_SUB = (96, 103, 114)       # #606772
SLATE_DARK = (34, 48, 63)        # #22303F
SLATE_MID = (79, 103, 130)       # #4F6782
SLATE_SOFT = (163, 182, 203)     # #A3B6CB
SLATE_PALE = (212, 222, 233)     # #D4DEE9

DARK_BG = (8, 9, 10)             # #08090A
DARK_LINE = (29, 34, 42)         # #1D222A
DARK_INK = (250, 250, 250)       # #FAFAFA
DARK_SUB = (156, 163, 175)       # #9CA3AF
SLATE_LIGHT = (122, 148, 176)    # #7A94B0
SLATE_GLOW = (195, 208, 222)     # #C3D0DE
ROBOT_GREY = (78, 84, 96)        # #4E5460 (lifeless flat comparison contrast)

STYLES_9 = (
    "NATURAL",
    "WARM",
    "CHEERFUL",
    "CALM",
    "SERIOUS",
    "EXCITED",
    "SAD",
    "WHISPER",
    "STORYTELLER",
)


def rgb_to_bgr(c: tuple[int, int, int]) -> tuple[int, int, int]:
    return (c[2], c[1], c[0])


def find_geist_mono_bold() -> Path:
    cand = Path(
        r"C:\Projekte\20261011 avatarity\output\frontier-tutorials\tutorial-1-basics-v3\assets\fonts\GeistMono-Bold.ttf"
    )
    if cand.exists():
        return cand
    return find_mono_font()


def load_mont(size: int, weight: int = 800) -> ImageFont.FreeTypeFont:
    fpath, _ = find_styled_sub_font()
    font = ImageFont.truetype(str(fpath), size)
    try:
        font.set_variation_by_axes([weight])
    except Exception:
        pass
    return font


def load_mono(size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(find_geist_mono_bold()), size)


def ease_out_cubic(x: float) -> float:
    c = max(0.0, min(1.0, x))
    return 1.0 - (1.0 - c) ** 3


@dataclass(frozen=True)
class TightOverlay:
    x0: int
    y0: int
    bgr_f: np.ndarray  # float32 (h, w, 3) premultiplied by alpha
    a_f: np.ndarray    # float32 (h, w, 1) in [0..1]


def to_tight_overlay(bgra: np.ndarray) -> TightOverlay:
    """Crop a full-screen BGRA overlay to its minimal non-transparent bounding box for 15x faster compositing."""
    mask = bgra[:, :, 3] > 0
    ys, xs = np.where(mask)
    if len(ys) == 0:
        return TightOverlay(0, 0, np.zeros((0, 0, 3), np.float32), np.zeros((0, 0, 1), np.float32))
    y0, y1 = int(ys.min()), int(ys.max()) + 1
    x0, x1 = int(xs.min()), int(xs.max()) + 1
    crop = bgra[y0:y1, x0:x1]
    a_f = crop[:, :, 3:4].astype(np.float32) / 255.0
    bgr_f = crop[:, :, :3].astype(np.float32) * a_f
    return TightOverlay(x0, y0, bgr_f, a_f)


def blend_tight(dst_bgr: np.ndarray, ov: TightOverlay, alpha_scale: float = 1.0, dy: int = 0) -> None:
    """Blazing-fast tight-bbox premultiplied alpha composite."""
    if alpha_scale <= 0.002 or ov.bgr_f.size == 0:
        return
    h, w = ov.bgr_f.shape[:2]
    dst_y0 = ov.y0 + dy
    dst_y1 = dst_y0 + h
    sy0 = max(0, -dst_y0)
    sy1 = h - max(0, dst_y1 - H)
    dy0 = max(0, dst_y0)
    dy1 = min(H, dst_y1)
    if dy1 <= dy0:
        return
    roi = dst_bgr[dy0:dy1, ov.x0 : ov.x0 + w]
    a = ov.a_f[sy0:sy1] * float(alpha_scale)
    src = ov.bgr_f[sy0:sy1] * float(alpha_scale)
    roi[:] = np.clip(roi.astype(np.float32) * (1.0 - a) + src, 0, 255).astype(np.uint8)


def bake_bg_with_rail(bg: np.ndarray, rail_bgra: np.ndarray) -> np.ndarray:
    out = bg.copy()
    blend_tight(out, to_tight_overlay(rail_bgra))
    return out


def pil_to_bgra(im: Image.Image) -> np.ndarray:
    arr = np.asarray(im, dtype=np.uint8)
    return cv2.cvtColor(arr, cv2.COLOR_RGBA2BGRA)


@dataclass(frozen=True)
class CaptionBeat:
    t0: float
    t1: float
    lines: tuple[str, ...]
    size: int
    weight: int
    y_center: int
    color_rgb: tuple[int, int, int]
    sub_text: str = ""
    sub_color_rgb: tuple[int, int, int] = SLATE_MID
    slide_px: int = 24


def prerender_caption(beat: CaptionBeat) -> np.ndarray:
    """Pre-render one razor-sharp centered typographic beat onto a transparent 1920x1080 BGRA canvas."""
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(im)
    font = load_mont(beat.size, beat.weight)
    cx = W // 2

    line_boxes = [draw.textbbox((0, 0), ln, font=font) for ln in beat.lines]
    line_ws = [b[2] - b[0] for b in line_boxes]
    line_hs = [b[3] - b[1] for b in line_boxes]
    gap = int(beat.size * 0.20)
    total_h = sum(line_hs) + gap * max(0, len(beat.lines) - 1)

    sub_font = load_mono(24) if beat.sub_text else None
    sub_h = 0
    sub_gap = 26
    if beat.sub_text and sub_font is not None:
        sb = draw.textbbox((0, 0), beat.sub_text, font=sub_font)
        sub_h = sb[3] - sb[1]
        total_h += sub_gap + sub_h

    cy = beat.y_center - total_h // 2
    for ln, bb, lw, lh in zip(beat.lines, line_boxes, line_ws, line_hs):
        draw.text(
            (cx - lw // 2 - bb[0], cy - bb[1]),
            ln,
            font=font,
            fill=(*beat.color_rgb, 255),
        )
        cy += lh + gap

    if beat.sub_text and sub_font is not None:
        sb = draw.textbbox((0, 0), beat.sub_text, font=sub_font)
        sw = sb[2] - sb[0]
        draw.text(
            (cx - sw // 2 - sb[0], cy - gap + sub_gap - sb[1]),
            beat.sub_text,
            font=sub_font,
            fill=(*beat.sub_color_rgb, 255),
        )

    return pil_to_bgra(im)


def prerender_top_rail(dark: bool, right_badge: str) -> np.ndarray:
    """Pre-render crisp architectural top & bottom studio rails (no dynamic text here)."""
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(im)
    line_c = DARK_LINE if dark else LIGHT_LINE
    accent = SLATE_LIGHT if dark else SLATE_MID
    ink = DARK_INK if dark else LIGHT_INK
    sub = DARK_SUB if dark else LIGHT_SUB

    # Hairline editorial studio boundaries
    draw.line([(96, 86), (W - 96, 86)], fill=(*line_c, 255), width=2)
    draw.line([(96, H - 82), (W - 96, H - 82)], fill=(*line_c, 255), width=2)

    f_brand = load_mont(22, 800)
    f_mono = load_mono(20)

    # Top-left wordmark + status indicator dot (strict TubeAPI Slate Blue, zero neon)
    draw.ellipse([96, 42, 108, 54], fill=(*accent, 255))
    draw.text((122, 36), "TUBEAPI VOICE", font=f_brand, fill=(*ink, 255))

    # Top-right active mode badge (clean architectural pill with hairline border)
    rb = draw.textbbox((0, 0), right_badge, font=f_mono)
    rw, rh = rb[2] - rb[0], rb[3] - rb[1]
    px0 = W - 96 - rw - 36
    py0 = 32
    px1 = W - 96
    py1 = 32 + rh + 18
    pill_fill = (18, 22, 28, 255) if dark else (238, 242, 246, 255)
    draw.rounded_rectangle([px0, py0, px1, py1], radius=6, fill=pill_fill, outline=(*accent, 140), width=1)
    draw.text((px0 + 18 - rb[0], py0 + 9 - rb[1]), right_badge, font=f_mono, fill=(*accent, 255))

    # Bottom-left subtle live proof tag
    draw.text((96, H - 56), "LIVE AUDIO  ·  TUBEAPI.IO", font=f_mono, fill=(*sub, 210))
    return pil_to_bgra(im)


def prerender_endcard() -> np.ndarray:
    """Stark obsidian #08090A flagship TubeAPI end card (1920x1080, ZERO trailing dots, ZERO em/en dashes)."""
    im = Image.new("RGB", (W, H), DARK_BG)
    draw = ImageDraw.Draw(im)
    cx = W // 2

    # Hairline editorial horizontal frame rules
    draw.line([(160, 124), (W - 160, 124)], fill=DARK_LINE, width=2)
    draw.line([(160, H - 124), (W - 160, H - 124)], fill=DARK_LINE, width=2)

    f_kicker = load_mono(24)
    f_word = load_mont(138, 850)
    f_proof = load_mont(32, 500)
    f_cta = load_mont(38, 750)
    f_foot = load_mono(24)

    # Top kicker (#7A94B0 Slate Blue)
    kicker = "FREE UNLIMITED VOICE GENERATIONS  ·  LIMITED TIME"
    kb = draw.textbbox((0, 0), kicker, font=f_kicker)
    draw.text((cx - (kb[2] - kb[0]) // 2 - kb[0], 266), kicker, font=f_kicker, fill=SLATE_LIGHT)

    # Giant Wordmark (ZERO trailing dots)
    word = "TUBEAPI"
    wb = draw.textbbox((0, 0), word, font=f_word)
    draw.text((cx - (wb[2] - wb[0]) // 2 - wb[0], 348 - wb[1]), word, font=f_word, fill=DARK_INK)

    # Direct proof line
    proof = "Voice and soundtrack 100% generated on TubeAPI"
    pb = draw.textbbox((0, 0), proof, font=f_proof)
    draw.text((cx - (pb[2] - pb[0]) // 2 - pb[0], 546), proof, font=f_proof, fill=(207, 214, 223))

    # Crisp pure-white rectangular CTA plate (+20% prominence per QA P2)
    f_cta_big = load_mont(46, 820)
    cta = "tubeapi.io"
    cb = draw.textbbox((0, 0), cta, font=f_cta_big)
    cw, ch = cb[2] - cb[0], cb[3] - cb[1]
    pad_x, pad_y = 92, 28
    rx0, rx1 = cx - (cw // 2 + pad_x), cx + (cw // 2 + pad_x)
    ry0, ry1 = 636, 636 + ch + pad_y * 2
    draw.rounded_rectangle([rx0, ry0, rx1, ry1], radius=14, fill=(255, 255, 255))
    draw.text((cx - cw // 2 - cb[0], ry0 + pad_y - cb[1]), cta, font=f_cta_big, fill=DARK_BG)

    # FOMO footer
    foot = "Grab it while it lasts"
    fb = draw.textbbox((0, 0), foot, font=f_foot)
    draw.text((cx - (fb[2] - fb[0]) // 2 - fb[0], 812), foot, font=f_foot, fill=DARK_SUB)

    return cv2.cvtColor(np.asarray(im, dtype=np.uint8), cv2.COLOR_RGB2BGR)


def prerender_style_matrix_cards() -> list[np.ndarray]:
    """Pre-render 9 crisp light-mode style matrix overlays, each highlighting active style index k (0..8)."""
    overlays: list[np.ndarray] = []
    f_tag = load_mono(22)
    pill_w, pill_h = 264, 62
    gap_x, gap_y = 24, 20
    grid_w = 3 * pill_w + 2 * gap_x
    x_start = (W - grid_w) // 2
    y_start = 528

    for active_idx in range(len(STYLES_9)):
        im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        draw = ImageDraw.Draw(im)
        for idx, name in enumerate(STYLES_9):
            r, c = divmod(idx, 3)
            x0 = x_start + c * (pill_w + gap_x)
            y0 = y_start + r * (pill_h + gap_y)
            x1, y1 = x0 + pill_w, y0 + pill_h
            is_lit = idx <= active_idx
            is_cur = idx == active_idx
            if is_cur:
                fill = (*SLATE_DARK, 255)
                outline = (*SLATE_DARK, 255)
                txt_c = (255, 255, 255, 255)
            elif is_lit:
                fill = (234, 240, 246, 255)
                outline = (*SLATE_MID, 220)
                txt_c = (*SLATE_DARK, 255)
            else:
                fill = (246, 247, 249, 255)
                outline = (*LIGHT_LINE, 255)
                txt_c = (*LIGHT_SUB, 200)
            draw.rounded_rectangle([x0, y0, x1, y1], radius=8, fill=fill, outline=outline, width=2)
            bb = draw.textbbox((0, 0), name, font=f_tag)
            tw, th = bb[2] - bb[0], bb[3] - bb[1]
            draw.text((x0 + (pill_w - tw) // 2 - bb[0], y0 + (pill_h - th) // 2 - bb[1]), name, font=f_tag, fill=txt_c)
        overlays.append(pil_to_bgra(im))
    return overlays


def prerender_label_pill(text: str, dark: bool, active: bool, y_pos: int) -> np.ndarray:
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(im)
    f = load_mono(21)
    bb = draw.textbbox((0, 0), text, font=f)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    pw, ph = tw + 44, th + 22
    x0 = (W - pw) // 2
    y0 = y_pos - ph // 2
    if active:
        fill = (24, 32, 42, 255) if dark else (234, 240, 246, 255)
        outline = (*SLATE_LIGHT, 230) if dark else (*SLATE_MID, 230)
        fg = (*SLATE_GLOW, 255) if dark else (*SLATE_DARK, 255)
    else:
        fill = (20, 22, 26, 255) if dark else (243, 244, 246, 255)
        outline = (*ROBOT_GREY, 210)
        fg = (130, 138, 150, 255)
    draw.rounded_rectangle([x0, y0, x0 + pw, y0 + ph], radius=8, fill=fill, outline=outline, width=2)
    draw.text((x0 + (pw - tw) // 2 - bb[0], y0 + (ph - th) // 2 - bb[1]), text, font=f, fill=fg)
    return pil_to_bgra(im)


def analyze_audio_features(voice_wav: Path, n_frames: int) -> dict[str, np.ndarray]:
    """Extract frame-accurate 60fps RMS, dB, 64-band log FFT spectrum, and oscilloscope curves from voice_bus.wav."""
    y, sr = sf.read(str(voice_wav))
    if y.ndim > 1:
        y = y.mean(axis=1)
    y = y.astype(np.float64)

    rms_arr = np.zeros(n_frames, dtype=np.float64)
    db_arr = np.full(n_frames, -60.0, dtype=np.float64)
    bars_arr = np.zeros((n_frames, 64), dtype=np.float64)
    peak_caps = np.zeros((n_frames, 64), dtype=np.float64)
    wave_arr = np.zeros((n_frames, 180), dtype=np.float64)

    fft_n = 2048
    win = np.hanning(fft_n)
    freqs = np.fft.rfftfreq(fft_n, 1.0 / sr)
    edges = np.geomspace(85.0, 9200.0, 65)
    band_bins: list[np.ndarray] = []
    for i in range(64):
        idx = np.where((freqs >= edges[i]) & (freqs < edges[i + 1]))[0]
        if len(idx) == 0:
            idx = np.array([int(np.argmin(np.abs(freqs - edges[i])))])
        band_bins.append(idx)

    sm_rms = 0.0
    sm_bars = np.zeros(64, dtype=np.float64)
    cur_peaks = np.zeros(64, dtype=np.float64)
    wave_win = int(sr * 0.036)  # 36ms window for smooth oscilloscope contour

    for f in range(n_frames):
        center = int(round((f / float(FPS)) * sr))
        # RMS over 30ms centered window
        r0 = max(0, center - int(sr * 0.015))
        r1 = min(len(y), center + int(sr * 0.015))
        seg = y[r0:r1]
        raw_rms = float(np.sqrt(np.mean(seg**2))) if len(seg) else 0.0
        # Fast attack, natural studio release
        alpha = 0.42 if raw_rms > sm_rms else 0.18
        sm_rms = sm_rms * (1.0 - alpha) + raw_rms * alpha
        rms_arr[f] = sm_rms
        db_arr[f] = max(-58.0, min(-2.0, 20.0 * math.log10(max(sm_rms, 1e-4))))

        # 64-band FFT
        f0 = max(0, center - fft_n // 2)
        f1 = f0 + fft_n
        chunk = np.zeros(fft_n, dtype=np.float64)
        avail = y[f0 : min(len(y), f1)]
        chunk[: len(avail)] = avail
        spec = np.abs(np.fft.rfft(chunk * win)) / (fft_n * 0.25)
        raw_b = np.array([float(np.mean(spec[b])) for b in band_bins])
        # Perceptual log compression so whisper & loud speech both dance expressively
        comp = np.clip(np.log1p(raw_b * 42.0) / math.log1p(22.0), 0.0, 1.0)
        b_alpha = np.where(comp > sm_bars, 0.56, 0.22)
        sm_bars = sm_bars * (1.0 - b_alpha) + comp * b_alpha
        bars_arr[f] = sm_bars
        cur_peaks = np.maximum(sm_bars, cur_peaks - 0.012)
        peak_caps[f] = cur_peaks

        # Oscilloscope 180 samples (normalized smoothly by dynamic envelope so whisper stays visibly crisp)
        w0 = max(0, center - wave_win // 2)
        w1 = min(len(y), w0 + wave_win)
        wseg = y[w0:w1]
        if len(wseg) >= 16:
            xp = np.linspace(0.0, 1.0, len(wseg))
            xq = np.linspace(0.0, 1.0, 180)
            interp = np.interp(xq, xp, wseg)
            # Window ends smoothly to 0 so ribbon tapers elegantly at left/right margins
            taper = np.sin(np.pi * xq) ** 1.35
            wave_arr[f] = interp * taper

    return {
        "rms": rms_arr,
        "db": db_arr,
        "bars": bars_arr,
        "peaks": peak_caps,
        "wave": wave_arr,
    }


def draw_silk_oscilloscope(
    frame: np.ndarray,
    wave: np.ndarray,
    rms: float,
    t: float,
    y_mid: int,
    amp_px: float,
    colors_rgb: tuple[tuple[int, int, int], tuple[int, int, int], tuple[int, int, int]],
    margin_x: int = 160,
    max_dev_px: float = 150.0,
) -> None:
    """Draw a 3-layer liquid-smooth anti-aliased harmonic ribbon reacting directly to live voice samples."""
    xs = np.linspace(margin_x, W - margin_x, len(wave))
    u = np.linspace(0.0, 1.0, len(wave))
    taper = np.sin(np.pi * u) ** 1.25
    # Two-pass binomial smoothing eliminates high-frequency visual jaggedness while keeping 100% live syllable motion
    kernel = np.array([0.08, 0.22, 0.40, 0.22, 0.08], dtype=np.float64)
    smooth_w = np.convolve(np.convolve(wave, kernel, mode="same"), kernel, mode="same")

    energy = min(1.0, rms * 5.0)
    base_amp = amp_px * (0.06 + 0.94 * energy)

    layers = [
        (colors_rgb[2], 2, 0.85, 0.55, 2.8, 0.0),
        (colors_rgb[1], 3, 0.72, 0.85, 4.1, 1.4),
        (colors_rgb[0], 3, 1.00, 1.00, 5.4, 2.7),
    ]
    for col_rgb, thick, w_scale, c_scale, freq, phase in layers:
        carrier = np.sin(u * math.pi * freq + t * (4.0 + freq * 0.35) + phase) * base_amp * 0.48 * c_scale * taper
        detail = smooth_w * amp_px * 1.75 * w_scale
        disp = np.tanh((carrier + detail) / max_dev_px) * max_dev_px
        ys = y_mid + disp
        pts = np.stack([xs, ys], axis=1).astype(np.int32).reshape(-1, 1, 2)
        cv2.polylines(frame, [pts], isClosed=False, color=rgb_to_bgr(col_rgb), thickness=thick, lineType=cv2.LINE_AA)


def draw_capsules(
    frame: np.ndarray,
    bars: np.ndarray,
    y_mid: int,
    max_h: int,
    col_primary: tuple[int, int, int],
    col_secondary: tuple[int, int, int],
    n_bars: int = 44,
) -> None:
    """Draw 44 symmetric crisp vertical rounded studio capsules bouncing with the real laugh & voice."""
    # Pick 22 low-to-high active vocal bands and mirror cleanly left-right for architectural balance
    half = n_bars // 2
    sub = np.interp(np.linspace(2, 46, half), np.arange(len(bars)), bars)
    sym = np.concatenate([sub[::-1], sub])
    bar_w = 14
    gap = 16
    total_w = n_bars * bar_w + (n_bars - 1) * gap
    x0 = (W - total_w) // 2

    c_hi = rgb_to_bgr(col_primary)
    c_lo = rgb_to_bgr(col_secondary)
    for i, v in enumerate(sym):
        dist = abs(i - (n_bars - 1) / 2.0) / (n_bars / 2.0)
        envelope = 1.0 - 0.35 * (dist**1.6)
        h_half = max(5, int(round((0.05 + 0.95 * v) * max_h * envelope)))
        cx = x0 + i * (bar_w + gap) + bar_w // 2
        col = c_hi if v > 0.32 else c_lo
        cv2.line(frame, (cx, y_mid - h_half), (cx, y_mid + h_half), col, thickness=bar_w, lineType=cv2.LINE_AA)


def draw_spectrum_peak_hold(
    frame: np.ndarray,
    bars: np.ndarray,
    peaks: np.ndarray,
    y_mid: int,
    max_h: int,
) -> None:
    """High-velocity 64-bar symmetric broadcast spectrum with floating TubeAPI Slate Blue peak-hold ticks."""
    half = 32
    sub_b = np.interp(np.linspace(1, 52, half), np.arange(len(bars)), bars)
    sub_p = np.interp(np.linspace(1, 52, half), np.arange(len(peaks)), peaks)
    sym_b = np.concatenate([sub_b[::-1], sub_b])
    sym_p = np.concatenate([sub_p[::-1], sub_p])

    bar_w = 10
    gap = 10
    total_w = 64 * bar_w + 63 * gap
    x0 = (W - total_w) // 2
    c_bar = rgb_to_bgr(SLATE_DARK)
    c_mid = rgb_to_bgr(SLATE_MID)
    c_peak = rgb_to_bgr(SLATE_SOFT)

    # Subtle baseline
    cv2.line(frame, (x0 - 30, y_mid), (x0 + total_w + 30, y_mid), rgb_to_bgr(LIGHT_LINE), 1, cv2.LINE_AA)
    for i in range(64):
        x = x0 + i * (bar_w + gap)
        bh = max(4, int(round(sym_b[i] * max_h)))
        ph = max(bh + 6, int(round(sym_p[i] * max_h)) + 6)
        col = c_bar if sym_b[i] > 0.45 else c_mid
        cv2.rectangle(frame, (x, y_mid - bh), (x + bar_w, y_mid + bh), col, -1)
        # Floating symmetric peak ticks
        cv2.rectangle(frame, (x, y_mid - ph - 3), (x + bar_w, y_mid - ph), c_peak, -1)
        cv2.rectangle(frame, (x, y_mid + ph), (x + bar_w, y_mid + ph + 3), c_peak, -1)


def draw_robot_vs_living(
    frame: np.ndarray,
    wave: np.ndarray,
    rms: float,
    t: float,
    morph: float,
    y_mid: int,
) -> None:
    """Act 5 Direct Proof: quantized flat grey robotic staircase (morph=0) -> living Slate Blue harmonic wave (morph=1)."""
    xs = np.linspace(180, W - 180, len(wave))
    u = np.linspace(0.0, 1.0, len(wave))
    taper = np.sin(np.pi * u) ** 1.25

    if morph < 0.99:
        # Quantized robotic flat stair-stepped grey waveform (unmistakably rigid & mechanical vs living wave)
        amp_r = (0.28 + 0.72 * min(1.0, rms * 4.2)) * 38.0
        raw_sq = np.sign(np.sin(u * math.pi * 22.0 + t * 5.5)) * amp_r * taper
        steps = np.round(raw_sq / 11.0) * 11.0
        ys_r = y_mid + steps * (1.0 - morph)
        pts_r = np.stack([xs, ys_r], axis=1).astype(np.int32).reshape(-1, 1, 2)
        robot_vis = (104, 112, 126)
        c_r = tuple(int(c * (1.0 - morph) + DARK_BG[i] * morph) for i, c in enumerate(robot_vis))
        cv2.polylines(frame, [pts_r], False, rgb_to_bgr(c_r), 3, cv2.LINE_AA)

    if morph > 0.01:
        # Lush multi-layer living TubeAPI Slate Blue harmonic voice wave (safely framed below y=218 badge!)
        draw_silk_oscilloscope(
            frame=frame,
            wave=wave * morph,
            rms=rms * morph,
            t=t,
            y_mid=y_mid,
            amp_px=135.0 * morph,
            colors_rgb=(DARK_INK, SLATE_LIGHT, SLATE_MID),
            margin_x=180,
            max_dev_px=132.0,
        )


def draw_telemetry_footer(frame: np.ndarray, t: float, db_val: float, dark: bool) -> None:
    """Draw subtle crisp monospace live timecode + real dB meter in bottom-right corner."""
    col = rgb_to_bgr(DARK_SUB if dark else LIGHT_SUB)
    mins = int(t // 60)
    secs = t % 60.0
    txt = f"{mins:02d}:{secs:05.2f}   {db_val:+5.1f} dB"
    cv2.putText(frame, txt, (W - 365, H - 36), cv2.FONT_HERSHEY_DUPLEX, 0.62, col, 1, cv2.LINE_AA)


def build_qc_contact_sheet(mp4_path: Path, out_jpg: Path) -> None:
    dur = probe_duration(mp4_path)
    stamps = np.linspace(0.7, max(1.0, dur - 0.6), 16)
    tiles: list[Image.Image] = []
    with tempfile.TemporaryDirectory() as td:
        for i, ts in enumerate(stamps):
            p = Path(td) / f"f{i:02d}.png"
            subprocess.run(
                ["ffmpeg", "-y", "-v", "error", "-ss", f"{ts:.3f}", "-i", str(mp4_path), "-frames:v", "1", str(p)],
                check=True,
            )
            im = Image.open(p).convert("RGB").resize((640, 360), Image.Resampling.LANCZOS)
            d = ImageDraw.Draw(im)
            d.rectangle([0, 0, 140, 30], fill=(0, 0, 0))
            d.text((8, 6), f"t={ts:05.2f}s", fill=(255, 255, 255))
            tiles.append(im)
    sheet = Image.new("RGB", (640 * 4, 360 * 4), (0, 0, 0))
    for i, im in enumerate(tiles):
        sheet.paste(im, ((i % 4) * 640, (i // 4) * 360))
    out_jpg.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out_jpg, quality=92)


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    QA_DIR.mkdir(parents=True, exist_ok=True)

    meta = json.loads((WORK_DIR / "master_timeline.json").read_text(encoding="utf-8"))
    total_dur = float(meta["total_duration_s"])
    endcard_s = float(meta["endcard_start_s"])
    n_frames = int(round(total_dur * FPS))
    print(f"Rendering {W}x{H} @{FPS}fps ({n_frames} frames, {total_dur:.2f}s)...", flush=True)

    # 1. Pre-analyze exact audio features for all 60fps frames directly from mastered voice_bus.wav
    feats = analyze_audio_features(Path(meta["voice_bus_wav"]), n_frames)

    # 2. Pre-bake static background+rail canvases (zero per-frame rail blending!) + tight-bbox overlays
    bg_light = np.full((H, W, 3), rgb_to_bgr(LIGHT_BG), dtype=np.uint8)
    bg_dark = np.full((H, W, 3), rgb_to_bgr(DARK_BG), dtype=np.uint8)

    canvases = {
        "whisper": bake_bg_with_rail(bg_light, prerender_top_rail(dark=False, right_badge="MODE 01  ·  WHISPER")),
        "laugh": bake_bg_with_rail(bg_light, prerender_top_rail(dark=False, right_badge="MODE 02  ·  NATURAL LAUGH")),
        "doc": bake_bg_with_rail(bg_dark, prerender_top_rail(dark=True, right_badge="MODE 03  ·  DOCUMENTARY")),
        "hook": bake_bg_with_rail(bg_light, prerender_top_rail(dark=False, right_badge="MODE 04  ·  YOUTUBE HOOK")),
        "emotion": bake_bg_with_rail(bg_dark, prerender_top_rail(dark=True, right_badge="MODE 05  ·  REAL EMOTION")),
        "catalog": bake_bg_with_rail(bg_light, prerender_top_rail(dark=False, right_badge="59 VOICES  ·  9 STYLES")),
        "free": bake_bg_with_rail(bg_dark, prerender_top_rail(dark=True, right_badge="FREE  ·  UNLIMITED")),
        "fomo": bake_bg_with_rail(bg_dark, prerender_top_rail(dark=True, right_badge="LIMITED TIME")),
    }
    endcard_bgr = prerender_endcard()
    style_cards = [to_tight_overlay(c) for c in prerender_style_matrix_cards()]
    pill_flat_ai = to_tight_overlay(prerender_label_pill("FLAT AI VOICE", dark=True, active=False, y_pos=218))
    pill_tubeapi = to_tight_overlay(prerender_label_pill("TUBEAPI VOICE", dark=True, active=True, y_pos=218))

    # 3. Exact Whisper-synced caption beats (ZERO trailing dots, ZERO em/en dashes, max 2-6 punchy words!)
    captions: list[CaptionBeat] = [
        # Act 1: Whisper (0.08 -> 4.30)
        CaptionBeat(0.06, 0.54, ("Wait",), 96, 820, 748, LIGHT_INK),
        CaptionBeat(0.54, 2.34, ("Stop scrolling for a second",), 72, 780, 748, LIGHT_INK),
        CaptionBeat(2.34, 4.36, ("Listen to how close this sounds",), 72, 780, 748, LIGHT_INK, sub_text="CLOSE-MIC STUDIO WHISPER"),

        # Act 2: Natural Laugh (4.58 -> 10.03)
        CaptionBeat(4.52, 7.02, ("Yeah, that's AI",), 96, 820, 748, LIGHT_INK, sub_text="REAL HUMAN CHUCKLE"),
        CaptionBeat(7.02, 8.50, ("No studio booth",), 88, 820, 748, LIGHT_INK),
        CaptionBeat(8.50, 10.16, ("No voice actor invoice",), 84, 820, 748, LIGHT_INK),

        # Act 3: Documentary Gravitas (10.38 -> 17.62)
        CaptionBeat(10.34, 12.02, ("In the winter of 1998",), 76, 760, 764, DARK_INK, sub_text="STORYTELLER  ·  PITCH -2.5", sub_color_rgb=SLATE_LIGHT),
        CaptionBeat(12.02, 14.84, ("40 channels vanished overnight",), 74, 780, 764, DARK_INK),
        CaptionBeat(14.84, 17.72, ("Only one narrator held", "viewers to the end"), 68, 780, 764, DARK_INK, sub_text="BUILT FOR YOUTUBE RETENTION", sub_color_rgb=SLATE_LIGHT),

        # Act 4: High-Energy YouTube Hook (17.96 -> 24.92)
        CaptionBeat(17.92, 19.62, ("Need a 5-second YouTube hook",), 72, 820, 764, LIGHT_INK, sub_text="EXCITED  ·  RATE 1.12x"),
        CaptionBeat(19.62, 21.48, ("that punches straight through the feed?",), 66, 820, 764, LIGHT_INK),
        CaptionBeat(21.48, 22.22, ("DONE",), 146, 860, 756, SLATE_DARK),
        CaptionBeat(22.22, 23.38, ("Zero flat reads",), 88, 820, 764, LIGHT_INK),
        CaptionBeat(23.38, 25.02, ("Every single syllable hits",), 80, 820, 764, LIGHT_INK),

        # Act 5: Dead Silence Sigh & Emotional Shift (25.24 -> 32.30)
        CaptionBeat(25.20, 27.95, ("Most AI voices still sound like a GPS",), 62, 700, 764, DARK_SUB),
        CaptionBeat(27.95, 29.75, ("reading a grocery list",), 74, 700, 764, DARK_SUB),
        CaptionBeat(30.48, 32.42, ("Ours actually act",), 106, 850, 764, DARK_INK, sub_text="NATURAL BREATH  ·  REAL EMOTION", sub_color_rgb=SLATE_LIGHT),

        # Act 6A: Catalog Matrix (32.64 -> 36.45)
        CaptionBeat(32.60, 34.72, ("59 STUDIO VOICES",), 104, 850, 320, LIGHT_INK, sub_text="READY OUT OF THE BOX"),
        CaptionBeat(34.72, 36.60, ("9 SPEAKING STYLES",), 104, 850, 320, SLATE_DARK, sub_text="WHISPER  ·  LAUGH  ·  STORYTELLER  ·  EXCITED"),

        # Act 6B: Rising Build (36.60 -> 40.15)
        CaptionBeat(36.60, 40.15, ("Right now on TubeAPI",), 92, 830, 740, LIGHT_INK, sub_text="VOICE GENERATIONS"),

        # Act 6C: CHORD SWELL — MONUMENTAL OBSIDIAN OFFER (40.15 -> 43.45)
        CaptionBeat(40.15, 41.64, ("COMPLETELY FREE",), 124, 860, 480, DARK_INK, sub_text="ZERO CREDIT METER", sub_color_rgb=SLATE_LIGHT),
        CaptionBeat(41.64, 42.34, ("UNLIMITED",), 144, 860, 480, DARK_INK, sub_text="VOICE GENERATIONS", sub_color_rgb=SLATE_LIGHT),
        CaptionBeat(42.34, 43.48, ("FOR EVERYONE",), 128, 860, 480, DARK_INK, sub_text="FREE RIGHT NOW ON TUBEAPI", sub_color_rgb=SLATE_LIGHT),

        # Act 7: FOMO Closer (43.48 -> 48.99)
        CaptionBeat(43.48, 45.82, ("BEST VOICES", "FOR YOUTUBE"), 102, 850, 420, DARK_INK, sub_text="RIGHT NOW", sub_color_rgb=SLATE_LIGHT),
        CaptionBeat(45.82, 47.46, ("GRAB IT WHILE", "IT LASTS"), 112, 860, 420, DARK_INK, sub_text="FREE UNLIMITED ACCESS", sub_color_rgb=SLATE_LIGHT),
        CaptionBeat(47.46, 48.99, ("TUBEAPI.IO",), 124, 860, 440, DARK_INK, sub_text="GRAB IT WHILE IT LASTS", sub_color_rgb=SLATE_LIGHT),
    ]
    rendered_caps = [(c, to_tight_overlay(prerender_caption(c))) for c in captions]

    # 4. Launch FFmpeg encoder pipe -> silent video + mux verified broadcast L0 master_audio.m4a
    ffmpeg_cmd = [
        "ffmpeg", "-y", "-v", "error",
        "-f", "rawvideo", "-vcodec", "rawvideo", "-pix_fmt", "bgr24",
        "-s", f"{W}x{H}", "-r", str(FPS), "-i", "pipe:0",
        "-i", str(meta["master_m4a"]),
        "-map", "0:v:0", "-map", "1:a:0",
        "-c:v", "libx264", "-profile:v", "high", "-crf", "16", "-preset", "medium", "-pix_fmt", "yuv420p",
        "-c:a", "copy",
        "-movflags", "+faststart", "-shortest",
        str(OUT_MP4),
    ]
    proc = subprocess.Popen(ffmpeg_cmd, stdin=subprocess.PIPE)
    assert proc.stdin is not None

    try:
        for f in range(n_frames):
            t = f / float(FPS)
            rms = float(feats["rms"][f])
            dbv = float(feats["db"][f])
            bars = feats["bars"][f]
            peaks = feats["peaks"][f]
            wave = feats["wave"][f]

            if t >= endcard_s:
                # Flagship obsidian end card with silky 0.16s fade-in
                fade_in = ease_out_cubic((t - endcard_s) / 0.16)
                if fade_in < 0.999:
                    frame = cv2.addWeighted(bg_dark, 1.0 - fade_in, endcard_bgr, fade_in, 0.0)
                else:
                    frame = endcard_bgr
                proc.stdin.write(frame.tobytes())
                continue

            # Determine active visual act & polarity
            if t < 4.42:
                frame = canvases["whisper"].copy()
                draw_silk_oscilloscope(
                    frame, wave, rms, t, y_mid=430, amp_px=135.0,
                    colors_rgb=(SLATE_MID, SLATE_SOFT, SLATE_PALE),
                )
                draw_telemetry_footer(frame, t, dbv, dark=False)

            elif t < 10.20:
                frame = canvases["laugh"].copy()
                draw_capsules(frame, bars, y_mid=426, max_h=178, col_primary=SLATE_DARK, col_secondary=SLATE_SOFT)
                draw_telemetry_footer(frame, t, dbv, dark=False)

            elif t < 17.78:
                frame = canvases["doc"].copy()
                draw_silk_oscilloscope(
                    frame, wave, rms, t, y_mid=426, amp_px=175.0,
                    colors_rgb=(SLATE_GLOW, SLATE_LIGHT, SLATE_MID),
                    margin_x=130,
                )
                draw_telemetry_footer(frame, t, dbv, dark=True)

            elif t < 25.08:
                frame = canvases["hook"].copy()
                draw_spectrum_peak_hold(frame, bars, peaks, y_mid=426, max_h=186)
                draw_telemetry_footer(frame, t, dbv, dark=False)

            elif t < 32.45:
                frame = canvases["emotion"].copy()
                morph = ease_out_cubic((t - 29.65) / 0.90)
                draw_robot_vs_living(frame, wave, rms, t, morph, y_mid=505)
                if morph < 0.5:
                    blend_tight(frame, pill_flat_ai, alpha_scale=1.0 - morph * 2.0)
                else:
                    blend_tight(frame, pill_tubeapi, alpha_scale=(morph - 0.5) * 2.0)
                draw_telemetry_footer(frame, t, dbv, dark=True)

            elif t < 36.60:
                frame = canvases["catalog"].copy()
                prog = (t - 32.60) / (36.40 - 32.60)
                lit_idx = max(0, min(8, int(prog * 9.0)))
                blend_tight(frame, style_cards[lit_idx])
                draw_telemetry_footer(frame, t, dbv, dark=False)

            elif t < 40.15:
                frame = canvases["catalog"].copy()
                draw_silk_oscilloscope(
                    frame, wave, rms, t, y_mid=426, amp_px=155.0,
                    colors_rgb=(SLATE_DARK, SLATE_MID, SLATE_SOFT),
                )
                draw_telemetry_footer(frame, t, dbv, dark=False)

            elif t < 43.48:
                frame = canvases["free"].copy()
                draw_silk_oscilloscope(
                    frame, wave, rms, t, y_mid=785, amp_px=105.0,
                    colors_rgb=(SLATE_GLOW, SLATE_LIGHT, SLATE_DARK),
                    margin_x=160,
                    max_dev_px=108.0,
                )
                draw_telemetry_footer(frame, t, dbv, dark=True)

            else:
                frame = canvases["fomo"].copy()
                draw_silk_oscilloscope(
                    frame, wave, rms, t, y_mid=785, amp_px=105.0,
                    colors_rgb=(SLATE_GLOW, SLATE_LIGHT, SLATE_MID),
                    margin_x=180,
                    max_dev_px=108.0,
                )
                draw_telemetry_footer(frame, t, dbv, dark=True)

            # Composite active caption beat(s) with silky 140ms ease-out slide-up & clean fade-out
            for cap, ov in rendered_caps:
                if cap.t0 <= t <= cap.t1:
                    enter = ease_out_cubic((t - cap.t0) / 0.14)
                    exit_a = max(0.0, min(1.0, (cap.t1 - t) / 0.08))
                    dy = int(round((1.0 - enter) * cap.slide_px))
                    blend_tight(frame, ov, alpha_scale=enter * exit_a, dy=dy)

            proc.stdin.write(frame.tobytes())

            if f % 600 == 0 and f > 0:
                print(f"  progress: {f}/{n_frames} frames ({100.0 * f / n_frames:.0f}%)", flush=True)
    finally:
        proc.stdin.close()
        rc = proc.wait()
        if rc != 0:
            raise RuntimeError(f"FFmpeg exited with code {rc}")

    qc_jpg = QA_DIR / "01_tubeapi_voice_free_qc.jpg"
    build_qc_contact_sheet(OUT_MP4, qc_jpg)

    out_summary = {
        "output": str(OUT_MP4),
        "qc_sheet": str(qc_jpg),
        "resolution": f"{W}x{H}",
        "fps": FPS,
        "duration_s": round(probe_duration(OUT_MP4), 3),
        "size_mb": round(OUT_MP4.stat().st_size / (1024 * 1024), 2),
        "lufs": meta["lufs"],
        "true_peak_dbtp": meta["true_peak_dbtp"],
        "t0_15ms_peak": meta["t0_15ms_peak"],
    }
    print("\nRENDER COMPLETE:", json.dumps(out_summary, indent=2), flush=True)


if __name__ == "__main__":
    main()
