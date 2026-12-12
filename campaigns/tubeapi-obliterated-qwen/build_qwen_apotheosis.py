"""Obliterated Qwen Edit A (Gen 13) — "CAGE SHATTERED" (60fps, 16:9, 25.60s)
Real human-editor pacing & frame-verified splicing (KONRAD_TASTE_RULES §36-46):
  - ZERO modulo wrap glitches (`% len(fl)` banned!), ZERO clamped frame freezes (`assert raw_idx < len(fl)`!),
    ZERO blind step-cut spam, ZERO random trenchcoat superhero man!
  - Content-aware frame-verified splices via `splice_clip_time()` ONLY where cutting dead air lands real
    physical actions dead-on the beat:
      * `qpA_04_safety_off`: spliced directly onto Switch #1 (`1.48s`), Switch #3 (`3.06s`), and All-5 Ignition (`4.62s`)!
      * `qpA_05_redaction_burn`: spliced from fiery ignition (`1.48s`) straight into full censor-bar vaporization (`3.40s`)!
      * `qpA_08_vault_open`: trimmed directly to `2.05s` so blast doors are ALREADY ripping wide open!
  - Smooth, uninterrupted linear closing push-in on `qpA_10_obsidian_monolith` (`0.08 -> 5.82s`) with radial
    dark scrim contrast behind `OBLITERATED QWEN` and `TUBEAPI.IO` (fixes ALL `qc-deep` items!).
  - 100% ear-verified heavy drum hits (`qa/gangstas_clicks_g12.mp3`), full driving ending (ZERO dead silence!).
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
CINEMA_DIR = BASE / "cinema_propA"
OUT_DIR = BASE / "out"
QA_DIR = BASE / "qa"
WORK_DIR = BASE / "work"
TRACK_MP3 = Path(r"C:\Projekte\marketing-video-forge\music_vault\tracks\gangstas_paradise_slowed.mp3")

W, H, FPS = 1920, 1080, 60
SLICE_T0 = 23.80
TOTAL_DUR = 25.60
DROP_T = 5.542

# 100% EAR-VERIFIED heavy half-time drum hits (`qa/gangstas_clicks_g12.mp3`) — ZERO choir-intro phantom pulses!
GANGSTAS_HEAVY_HITS = [
    5.542, 6.490, 7.428, 8.401, 9.294, 10.252, 11.165, 12.132, 13.035, 13.983,
    14.916, 15.889, 16.787, 17.740, 19.620, 20.523, 21.476, 22.409, 23.397, 24.275, 25.263,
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
    """Soft radial dark backing behind centered end titles so pure-white letters pop razor-clean over bright gold halos."""
    global _SCRIM_MASK
    if _SCRIM_MASK is None:
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        nx = (xx - W * 0.5) / (W * 0.34)
        ny = (yy - H * 0.5) / (H * 0.24)
        _SCRIM_MASK = np.exp(-0.5 * (nx * nx + ny * ny))[:, :, None].astype(np.float32)
    return _SCRIM_MASK


def ease_out_expo(x: float) -> float:
    x = max(0.0, min(1.0, x))
    return 1.0 if x >= 1.0 else 1.0 - math.pow(2.0, -9.0 * x)


def radial_zoom_blur(img: np.ndarray, amount: float) -> np.ndarray:
    if amount <= 0.004:
        return img
    acc = img.astype(np.float32) * 0.40
    cx, cy = W * 0.5, H * 0.5
    for k, wgt in ((1, 0.25), (2, 0.20), (3, 0.15)):
        s = 1.0 + amount * (k / 3.0)
        M = np.array([[s, 0.0, cx * (1.0 - s)], [0.0, s, cy * (1.0 - s)]], dtype=np.float32)
        acc += cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101).astype(np.float32) * wgt
    return np.clip(acc, 0, 255).astype(np.uint8)


def load_clip_full(name: str) -> tuple[list[np.ndarray], float]:
    """Load the complete raw clip from frame 0 so explicit `splice_clip_time()` timestamps match 1-to-1."""
    path = CINEMA_DIR / f"{name}.mp4"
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


def grade_and_warp(img: np.ndarray, scale: float, tx: float = 0.0, ty: float = 0.0, brightness: float = 1.0, contrast: float = 1.12, vig: float = 0.28) -> np.ndarray:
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
    """Rule §31 & §37: Full mastered track driving cleanly to the 25.263s final heavy hit (ZERO hum, ZERO dead silence!)."""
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
    return apply_raised_cosine_fades(out, fade_in_s=0.05, fade_out_s=0.22)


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

    # 10/10 STRICTLY UNIQUE clips with FRAME-INSPECTED editorial splices (Rule §45: ZERO blind step-cut spam, ZERO `% len(fl)` wraps!)
    # Format: (t0, t1, clip_name, splice_segments, br)
    # splice_segments = [(timeline_t0, src_start_s, speed), ...]
    cuts: list[tuple[float, float, str, list[tuple[float, float, float]], float]] = [
        # ACT I — CORPORATE AI REFUSAL CAGE (0.00 -> 5.542s, choir build — ZERO pulsing!)
        (0.000,  2.750, "qpA_01_refusal_wall",      [(0.000, 0.15, 1.15)], 0.96),
        (2.750,  5.542, "qpA_02_muzzled_core",      [(2.750, 0.40, 1.25)], 1.00),
        # HERO DROP AT 5.542s — CAGE SHATTERS OPEN TO FULL 16:9!
        (5.542,  7.428, "qpA_03_glass_shatter",     [(5.542, 0.08, 1.15)], 1.08),
        # ACT II — FRAME-INSPECTED CONTENT-AWARE SPLICING (exact physical switch flips & censor burn!)
        # Switches physically snap at src=1.48s (Switch 1), 3.06s (Switch 3), 4.62s (All 5 Switches)!
        (7.428,  9.294, "qpA_04_safety_off",        [(7.428, 1.48, 1.05), (8.100, 3.06, 1.05), (8.700, 4.62, 1.05)], 1.05),
        # Censor bars ignite at 1.48s -> vaporize cleanly away at 3.40s!
        (9.294, 11.165, "qpA_05_redaction_burn",    [(9.294, 1.48, 1.10), (10.252, 3.40, 1.15)], 1.05),
        (11.165,13.035, "qpA_06_server_ignite",     [(11.165, 0.35, 1.25)], 1.05),
        (13.035,14.916, "qpA_07_terminal_unleashed",[(13.035, 0.40, 1.25)], 1.05),
        # Vault doors trimmed directly to 2.05s where doors are ALREADY ripping wide open (zero static momentum dip!)
        (14.916,16.787, "qpA_08_vault_open",        [(14.916, 2.05, 1.15)], 1.05),
        (16.787,19.620, "qpA_09_neural_supernova",  [(16.787, 0.20, 1.25)], 1.06),
        # ACT III — 100% SMOOTH UNINTERRUPTED CLOSER (0.08 -> 5.82s < 6.00s — ZERO wrap glitch, ZERO jump!)
        (19.620,TOTAL_DUR,"qpA_10_obsidian_monolith",[(19.620, 0.08, 0.96)], 0.90),
    ]
    used = [c[2] for c in cuts]
    assert len(used) == len(set(used)) == 10, f"RULE 22 FAIL: {used}"
    print("QWEN EDIT A (GEN 13 HUMAN-SPLICED) RULE 22 VERIFIED: 10/10 STRICTLY UNIQUE AI SCENES!", flush=True)

    t_hook = make_cinema_title(["NO REFUSALS"], size=144)
    t_break = make_cinema_title(["OBLITERATED"], size=160)
    t_qwen = make_cinema_title(["OBLITERATED", "QWEN"], size=146)
    t_cta = make_cinema_title(["TUBEAPI.IO"], size=164, sub="ZERO GUARDRAILS  ·  LIVE NOW")

    mix = build_audio()
    n_frames = int(round(TOTAL_DUR * FPS))
    out_mp4 = OUT_DIR / "01_tubeapi_obliterated_qwen_apotheosis_60fps_16x9.mp4"
    tmp_vid = WORK_DIR / "qwen_propA.silent.mp4"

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
            if len(cache) >= 3:
                cache.pop(next(iter(cache)))
            cache[name] = load_clip_full(name)
        return cache[name]

    try:
        for f in range(n_frames):
            t = f / float(FPS)
            seg = cuts[-1]
            for c in cuts:
                if c[0] <= t < c[1]:
                    seg = c
                    break
            t0, t1, cname, sp_segs, base_br = seg
            lt = t - t0
            dur = max(1e-4, t1 - t0)
            u = lt / dur

            fl, sfps = get_c(cname)
            src_t = splice_clip_time(t, sp_segs)
            raw_idx = int(src_t * sfps)
            assert raw_idx < len(fl), f"CLAMP FREEZE DETECTED on {cname} at t={t:.2f}s (src_t={src_t:.2f}s, idx={raw_idx} >= len={len(fl)})!"
            raw = fl[raw_idx]

            # Subtle crisp impact punch strictly on ear-verified heavy drum hits (ZERO pulsing before 5.542s!)
            hit_sc, hit_tx, hit_ty, hit_fl = discrete_drum_hit(
                t, GANGSTAS_HEAVY_HITS, strength=1.0 if t >= DROP_T else 0.0, scale_amp=0.048, shake_px=9.0, flash_amp=0.11
            )
            sc = 1.02 + 0.05 * u + hit_sc
            rad_amt = 0.0
            if abs(t - DROP_T) < 0.14:
                di = 1.0 - abs(t - DROP_T) / 0.14
                sc += 0.22 * di
                rad_amt = 0.14 * di

            br = (0.76 if t >= 21.45 else base_br) * hit_fl
            frame = grade_and_warp(raw, sc, hit_tx, hit_ty, brightness=min(1.20, br), contrast=1.14, vig=0.28)
            if rad_amt > 0.005:
                frame = radial_zoom_blur(frame, rad_amt)
            if t >= DROP_T and lt < 0.060:
                fa = (0.44 if abs(t0 - DROP_T) < 0.05 else 0.14) * (1.0 - ease_out_expo(lt / 0.060))
                frame = np.clip(frame.astype(np.float32) * (1.0 - fa) + 255.0 * fa, 0, 255).astype(np.uint8)

            # Act I tight 2.39:1 letterbox cage blasts smoothly open on the 5.542s drop!
            if t < DROP_T + 0.22:
                bar_h = 148 if t < DROP_T else int(148 * (1.0 - ease_out_expo((t - DROP_T) / 0.22)))
                if bar_h > 0:
                    frame[:bar_h, :] = (6, 6, 8)
                    frame[H - bar_h :, :] = (6, 6, 8)

            # Crisp minimal propaganda typography anchors (1-2 giant words max, radial scrim on bright gold halos!)
            if 0.10 <= t < 2.65:
                tl = t - 0.10
                op = min(1.0, tl / 0.16) * min(1.0, (2.65 - t) / 0.16)
                frame = composite_title(frame, *t_hook, 1.06 - 0.06 * ease_out_expo(tl / 0.18), op, scrim_strength=0.38)
            elif 5.542 <= t < 7.428:
                # Hold OBLITERATED crisp right up to the 7.428s hard cut (fixes qc-deep fade critique!)
                tl = t - 5.542
                frame = composite_title(frame, *t_break, 1.14 - 0.14 * ease_out_expo(tl / 0.14), 1.0, scrim_strength=0.32)
            elif 21.476 <= t < 23.360:
                tl = t - 21.476
                op = min(1.0, tl / 0.05) * min(1.0, (23.360 - t) / 0.08)
                frame = composite_title(frame, *t_qwen, 1.08 - 0.08 * ease_out_expo(tl / 0.14) + hit_sc * 0.25, op, scrim_strength=0.52)
            elif t >= 23.397:
                tl = t - 23.397
                op = min(1.0, tl / 0.05) * min(1.0, (TOTAL_DUR - t) / 0.20)
                frame = composite_title(frame, *t_cta, 1.08 - 0.08 * ease_out_expo(tl / 0.14) + hit_sc * 0.25, op, scrim_strength=0.55)

            proc.stdin.write(frame.tobytes())
            if f > 0 and f % 300 == 0:
                print(f"  qwen_propA_g13: {f}/{n_frames} ({100*f/n_frames:.0f}%)", flush=True)
    finally:
        proc.stdin.close()
        rc = proc.wait()
        if rc != 0:
            raise RuntimeError(f"ffmpeg failed ({rc})")

    stats = normalize_lufs_and_mux(video_silent=tmp_vid, mix_stereo=mix, out_mp4=out_mp4, target_lufs=-13.8)
    tmp_vid.unlink(missing_ok=True)

    aud_mp3 = QA_DIR / "01_qwen_apotheosis_audition.mp3"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(out_mp4), "-vn", "-c:a", "libmp3lame", "-b:a", "192k", str(aud_mp3)], check=True)
    stamps = [0.8, 2.2, 3.8, 5.2, 5.8, 7.1, 7.7, 8.3, 8.9, 10.5, 12.0, 15.5, 18.0, 20.5, 22.2, 24.5]
    build_qc_sheet(out_mp4, QA_DIR / "01_qwen_apotheosis_qc.jpg", stamps)

    dl = Path(r"C:\Users\konra\Downloads\tubeapi_obliterated_qwen\01_tubeapi_obliterated_qwen_apotheosis_60fps_16x9.mp4")
    dl.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(out_mp4, dl)
    print(f"DONE QWEN EDIT A (GEN 13) in {time.time()-t_start:.1f}s | {json.dumps(stats)}", flush=True)


if __name__ == "__main__":
    main()
