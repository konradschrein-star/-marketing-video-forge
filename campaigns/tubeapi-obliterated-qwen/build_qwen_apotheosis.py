"""Obliterated Qwen Edit A (Gen 12) — "CAGE SHATTERED" (60fps, 16:9, 25.60s)
Pure visual propaganda (KONRAD_TASTE_RULES §36-42):
  - ZERO random trenchcoat superhero man, ZERO Moses parting the sea!
  - Instant 0.5-second comprehension: Corporate AI Refusals & Laser Cage -> SHATTERED ON THE DROP ->
    Guardrails Flipped OFF -> Censor Bars Vaporized -> Supercomputer Hall Ignited -> Uncensored Terminal ->
    Vault Blasted Open -> Quantum Neural Core -> OBLITERATED QWEN -> TUBEAPI.IO!
  - 100% EAR-VERIFIED click-track heavy drum hits (`qa/gangstas_clicks_g12.mp3`) — ZERO phantom pulses in
    0.00-5.54s choir intro, ZERO off-beat pulsing anywhere!
  - Natural real-time B-roll + Konrad's `on_beat_step_cut()` on every intermediate heavy beat + surgical
    drop transition ONLY (ZERO blanket robotic speed-ramp curves!).
  - Music rides cleanly right through TUBEAPI.IO to the final 25.263s heavy hit (ZERO dead silence ending!).
  - Strict Rule §22 invariant: 10/10 strictly unique real-time clips (`qpA_01..10`)!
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
from beat_grid import discrete_drum_hit, on_beat_step_cut, tasteful_bridge_ramp  # noqa: E402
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


def load_clip(name: str, t_start: float = 0.06, span_s: float = 5.8) -> tuple[list[np.ndarray], float]:
    path = CINEMA_DIR / f"{name}.mp4"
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


def grade_and_warp(img: np.ndarray, scale: float, tx: float = 0.0, ty: float = 0.0, brightness: float = 1.0, contrast: float = 1.12, vig: float = 0.30) -> np.ndarray:
    cx, cy = W * 0.5, H * 0.5
    M = np.array([[scale, 0.0, cx * (1.0 - scale) + tx], [0.0, scale, cy * (1.0 - scale) + ty]], dtype=np.float32)
    out = cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101).astype(np.float32)
    out = ((out - 127.5) * contrast + 127.5) * brightness
    if vig > 0.0:
        out *= get_vignette(vig)
    return np.clip(out, 0, 255).astype(np.uint8)


def make_cinema_title(lines: list[str], size: int = 160, sub: str = "") -> tuple[np.ndarray, np.ndarray]:
    """Borderless wide-tracked cinema typography (zero black stroke, crisp soft drop shadow)."""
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

    # 10/10 STRICTLY UNIQUE cohesive anti-censorship machine-intelligence clips (ZERO random superhero man!)
    # Format: (t0, t1, clip_name, base_speed, step_jump_s, ramp_in_s, ramp_out_s, br)
    cuts = [
        # ACT I — CORPORATE AI REFUSAL CAGE (0.00 -> 5.542s, choir build — ZERO phantom pulses!)
        (0.000,  2.750, "qpA_01_refusal_wall",      1.12, 0.00, 0.00, 0.00, 0.96),
        (2.750,  5.542, "qpA_02_muzzled_core",      1.18, 0.00, 0.00, 0.35, 1.00),
        # HERO DROP AT 5.542s — CAGE SHATTERS OPEN TO FULL 16:9!
        (5.542,  7.428, "qpA_03_glass_shatter",     1.08, 0.35, 0.28, 0.00, 1.08),
        # ACT II — UNLEASHED AI PROPAGANDA (Cut every 2 heavy beats + on-beat step-cut on every intermediate heavy beat!)
        (7.428,  9.294, "qpA_04_safety_off",        1.15, 0.42, 0.00, 0.00, 1.04),
        (9.294, 11.165, "qpA_05_redaction_burn",    1.15, 0.42, 0.00, 0.00, 1.04),
        (11.165,13.035, "qpA_06_server_ignite",     1.18, 0.42, 0.00, 0.00, 1.05),
        (13.035,14.916, "qpA_07_terminal_unleashed",1.18, 0.42, 0.00, 0.00, 1.05),
        (14.916,16.787, "qpA_08_vault_open",        1.15, 0.42, 0.00, 0.00, 1.05),
        (16.787,19.620, "qpA_09_neural_supernova",  1.18, 0.45, 0.00, 0.25, 1.06),
        # ACT III — UNCHAINED MONOLITH FINALE (19.620 -> 25.600s, natural speed + heavy-beat punches straight to 25.263s!)
        (19.620,TOTAL_DUR,"qpA_10_obsidian_monolith",1.10, 0.36, 0.22, 0.00, 0.90),
    ]
    used = [c[2] for c in cuts]
    assert len(used) == len(set(used)) == 10, f"RULE 22 FAIL: {used}"
    print("QWEN EDIT A (GEN 12 PROPAGANDA) RULE 22 VERIFIED: 10/10 STRICTLY UNIQUE AI SCENES!", flush=True)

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
            cache[name] = load_clip(name, 0.06, 5.8)
        return cache[name]

    try:
        for f in range(n_frames):
            t = f / float(FPS)
            seg = cuts[-1]
            for c in cuts:
                if c[0] <= t < c[1]:
                    seg = c
                    break
            t0, t1, cname, bspd, sjump, rin, rout, base_br = seg
            lt = t - t0
            dur = max(1e-4, t1 - t0)
            u = lt / dur

            fl, sfps = get_c(cname)
            # Natural real-time playback + optional surgical seam bridge + Konrad's on-beat step-cut!
            if sjump > 0.0:
                src_t, step_z, _ = on_beat_step_cut(t, t0, GANGSTAS_HEAVY_HITS, base_speed=bspd, step_jump_s=sjump, step_scale_bump=0.042)
                if rin > 0.0 or rout > 0.0:
                    src_t += tasteful_bridge_ramp(lt, dur, base_speed=0.0, ramp_in_s=rin, ramp_out_s=rout, edge_mult=1.8)
            else:
                src_t = tasteful_bridge_ramp(lt, dur, base_speed=bspd, ramp_in_s=rin, ramp_out_s=rout, edge_mult=2.2)
                step_z = 0.0
            c_idx = int(src_t * sfps) % len(fl)
            raw = fl[c_idx]

            # Impact punch strictly on ear-verified heavy drum hits (ZERO pulsing before 5.542s!)
            hit_sc, hit_tx, hit_ty, hit_fl = discrete_drum_hit(
                t, GANGSTAS_HEAVY_HITS, strength=1.0 if t >= DROP_T else 0.0, scale_amp=0.058, shake_px=12.0, flash_amp=0.14
            )
            sc = 1.03 + 0.05 * u + step_z + hit_sc
            rad_amt = 0.0
            if abs(t - DROP_T) < 0.14:
                di = 1.0 - abs(t - DROP_T) / 0.14
                sc += 0.24 * di
                rad_amt = 0.15 * di

            br = (0.64 if t >= 23.35 else base_br) * hit_fl
            frame = grade_and_warp(raw, sc, hit_tx, hit_ty, brightness=min(1.22, br), contrast=1.14, vig=0.28)
            if rad_amt > 0.005:
                frame = radial_zoom_blur(frame, rad_amt)
            if t >= DROP_T and lt < 0.065:
                fa = (0.48 if abs(t0 - DROP_T) < 0.05 else 0.18) * (1.0 - ease_out_expo(lt / 0.065))
                frame = np.clip(frame.astype(np.float32) * (1.0 - fa) + 255.0 * fa, 0, 255).astype(np.uint8)

            # Act I tight 2.39:1 letterbox cage blasts smoothly open on the 5.542s drop!
            if t < DROP_T + 0.22:
                bar_h = 148 if t < DROP_T else int(148 * (1.0 - ease_out_expo((t - DROP_T) / 0.22)))
                if bar_h > 0:
                    frame[:bar_h, :] = (6, 6, 8)
                    frame[H - bar_h :, :] = (6, 6, 8)

            # Crisp minimal propaganda typography anchors (1-2 giant words max!)
            if 0.10 <= t < 2.60:
                tl = t - 0.10
                op = min(1.0, tl / 0.18) * min(1.0, (2.60 - t) / 0.18)
                frame = np.clip(frame.astype(np.float32) * (1.0 - 0.28 * op), 0, 255).astype(np.uint8)
                frame = composite_title(frame, *t_hook, 1.06 - 0.06 * ease_out_expo(tl / 0.20), op)
            elif 5.55 <= t < 7.25:
                tl = t - 5.55
                op = min(1.0, (7.25 - t) / 0.14)
                frame = np.clip(frame.astype(np.float32) * (1.0 - 0.26 * op), 0, 255).astype(np.uint8)
                frame = composite_title(frame, *t_break, 1.16 - 0.16 * ease_out_expo(tl / 0.14), op)
            elif 21.476 <= t < 23.32:
                tl = t - 21.476
                op = min(1.0, tl / 0.06) * min(1.0, (23.32 - t) / 0.10)
                frame = np.clip(frame.astype(np.float32) * (1.0 - 0.24 * op), 0, 255).astype(np.uint8)
                frame = composite_title(frame, *t_qwen, 1.09 - 0.09 * ease_out_expo(tl / 0.14) + hit_sc * 0.3, op)
            elif t >= 23.397:
                tl = t - 23.397
                op = min(1.0, tl / 0.06) * min(1.0, (TOTAL_DUR - t) / 0.22)
                frame = composite_title(frame, *t_cta, 1.08 - 0.08 * ease_out_expo(tl / 0.16) + hit_sc * 0.3, op)

            proc.stdin.write(frame.tobytes())
            if f > 0 and f % 300 == 0:
                print(f"  qwen_propA: {f}/{n_frames} ({100*f/n_frames:.0f}%)", flush=True)
    finally:
        proc.stdin.close()
        rc = proc.wait()
        if rc != 0:
            raise RuntimeError(f"ffmpeg failed ({rc})")

    stats = normalize_lufs_and_mux(video_silent=tmp_vid, mix_stereo=mix, out_mp4=out_mp4, target_lufs=-13.8)
    tmp_vid.unlink(missing_ok=True)

    aud_mp3 = QA_DIR / "01_qwen_apotheosis_audition.mp3"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(out_mp4), "-vn", "-c:a", "libmp3lame", "-b:a", "192k", str(aud_mp3)], check=True)
    stamps = [0.8, 2.2, 3.8, 5.2, 5.8, 6.8, 8.0, 9.8, 11.8, 13.8, 15.6, 17.5, 20.2, 22.0, 23.8, 25.0]
    build_qc_sheet(out_mp4, QA_DIR / "01_qwen_apotheosis_qc.jpg", stamps)

    dl = Path(r"C:\Users\konra\Downloads\tubeapi_obliterated_qwen\01_tubeapi_obliterated_qwen_apotheosis_60fps_16x9.mp4")
    dl.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(out_mp4, dl)
    print(f"DONE QWEN EDIT A (GEN 12) in {time.time()-t_start:.1f}s | {json.dumps(stats)}", flush=True)


if __name__ == "__main__":
    main()
