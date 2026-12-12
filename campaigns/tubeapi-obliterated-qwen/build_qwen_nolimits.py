"""Obliterated Qwen Edit #2 — "NO LIMITS" (60fps, 16:9, 26.20s)
Hyper-kinetic lyric-locked match-cut barrage ("Push yourself to your limit -> NO LIMIT -> AGAIN, AGAIN -> NUCLEAR DROP!"):
  - Track: `eczodia_ov3rdrive_techno.mp3` (slice 74.00s -> 100.20s, 161.50 BPM exact beat grid!)
    * `0.00 -> 6.20s`: "...push yourself to your limit -> feel alive again -> NO LIMIT!" (Act I: Armored glass corridor -> hand cracking barrier -> redline turbine)
    * `6.20 -> 9.44s`: FIRST SHATTER & STROBE BUILD (`qwB_04` armored glass obliterating into 10,000 diamonds -> `qwB_05` steel chess king shattering marble into zero-G!)
    * `9.44 -> 17.50s`: ESCALATING GODLIKE MATCH-CUT BARRAGE LOCKED TO "AGAIN, AGAIN, AGAIN..." RISER:
        - `qwB_06_liquid_chrome_step` (liquid mercury striding straight through solid steel!)
        - `qwB_07_city_folding_90` (entire metropolis skyline folding 90 degrees into clouds!)
        - `qwB_08_blackhole_light_bend` (gravitational singularity warping starlight!)
        - `qwB_09_molten_forge_prism` (hydraulic forge hammer blasting sparks into levitating crystal monolith!)
        - `qwB_10_clockwork_dive` (FPV blistering dive straight through concentric celestial astrolabe rings!)
    * `21.20s` (NUCLEAR 161.5 BPM DROP!): `qwB_11_storm_silhouette_aura` (blinding circular shockwave freezing every raindrop mid-air!) -> `qwB_12_horizon_lightspeed` (blistering mirror-desert sprint into pure white sun -> hard silence drop -> `OBLITERATED QWEN` / `TUBEAPI.IO`)
  - Clean `1.16x` overscan crop on `qwB_03` and `qwB_11` removing thin letterbox borders 100% cleanly!
  - Strict Rules §22 & §27: 12/12 UNIQUE clips (0 overlap with Edit A!) + 0.00% raw-volume camera jitter!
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
TRACK_MP3 = Path(r"C:\Projekte\marketing-video-forge\music_vault\tracks\eczodia_ov3rdrive_techno.mp3")

W, H, FPS = 1920, 1080, 60
SLICE_T0 = 74.00
TOTAL_DUR = 25.50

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
    return 1.0 if x >= 1.0 else 1.0 - math.pow(2.0, -9.5 * x)


def velocity_ramp(u: float, strength: float = 0.40) -> float:
    u = max(0.0, min(1.0, u))
    return (1.0 - strength) * u + strength * (0.5 - 0.5 * math.cos(math.pi * u) + 0.18 * math.sin(2.0 * math.pi * u))


def radial_zoom_blur(img: np.ndarray, amount: float) -> np.ndarray:
    if amount <= 0.004:
        return img
    acc = img.astype(np.float32) * 0.38
    cx, cy = W * 0.5, H * 0.5
    for k, wgt in ((1, 0.26), (2, 0.21), (3, 0.15)):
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


def grade_and_scale(img: np.ndarray, scale: float, contrast: float = 1.14, brightness: float = 1.0, cool_steel: float = 0.0, vig: float = 0.30) -> np.ndarray:
    cx, cy = W * 0.5, H * 0.5
    M = np.array([[scale, 0.0, cx * (1.0 - scale)], [0.0, scale, cy * (1.0 - scale)]], dtype=np.float32)
    out = cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101).astype(np.float32)
    if cool_steel > 0.0:
        out[:, :, 0] *= 1.0 - 0.06 * cool_steel
        out[:, :, 2] *= 1.0 + 0.06 * cool_steel
    out = ((out - 127.5) * contrast + 127.5) * brightness
    if vig > 0.0:
        out *= get_vignette(vig)
    return np.clip(out, 0, 255).astype(np.uint8)


def make_cinema_title(lines: list[str], size: int = 186, sub: str = "") -> tuple[np.ndarray, np.ndarray]:
    """Luxury A24/Apple editorial cinema typography: wide-tracked crisp pure white + soft ambient shadow (ZERO thick black stroke!)."""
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
            ds.text((x, yy + 6), ch, font=font, fill=(0, 0, 0, 200))
            d.text((x, yy), ch, font=font, fill=col)
            x += cw + track

    for ln in lines:
        draw_tracked(y, ln, f_big, (255, 255, 255, 255), track=8)
        y += lh
    if sub:
        y += 26
        draw_tracked(y, sub, f_sub, (186, 206, 226, 255), track=4)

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
    out = level_rms(out, target_dbfs=-13.8)

    # Hard drop-to-silence vacuum at 23.65s right before TUBEAPI.IO slams cleanly at 23.82s with a pure 46 Hz sub hit!
    i_cut = int(round(23.65 * SR))
    out[i_cut:] = 0.0
    fc = int(0.055 * SR)
    out[i_cut - fc : i_cut] *= 0.5 * (1.0 + np.cos(np.pi * np.linspace(0.0, 1.0, fc)))[:, None]

    i_sub = int(round(23.82 * SR))
    ns = n_tot - i_sub
    ts = np.arange(ns, dtype=np.float64) / SR
    sub = (np.sin(2.0 * np.pi * 46.0 * ts) * 0.85 + np.sin(2.0 * np.pi * 92.0 * ts) * 0.15) * np.minimum(1.0, ts / 0.025) * np.exp(-ts * 1.15)
    out[i_sub:] += (sub * 0.28)[:, None]
    return apply_raised_cosine_fades(out, fade_in_s=0.05, fade_out_s=0.40)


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

    # Exact Eczodia Ov3rdrive timestamps relative to SLICE_T0=74.00s (161.50 BPM):
    #   0.00 -> 6.20s: "...push yourself to your limit -> feel alive again -> NO LIMIT!"
    #   6.20s: SHATTER DROP! ("NO LIMIT" -> armored glass obliterates!)
    #   9.44s: Strobe beat opens -> liquid chrome / folding city / black hole / forge / clockwork dive accelerating through "AGAIN, AGAIN..."
    #  21.22s (95.22s abs): NUCLEAR HARD-TECHNO DROP -> shockwave freezing rain -> lightspeed horizon -> silence drop -> TUBEAPI.IO!
    # Format: (t0, t1, clip_name, src_off, src_span, s_start, s_end, flash_in, blur_in, cool, invert_ms)
    cuts = [
        (0.000,  2.220, "qwB_01_glass_corridor",         1.0, 3.6, 1.04, 1.16, 0.00, 0.00, 0.5, 0.000),
        (2.220,  4.450, "qwB_02_hand_cracking_wall",     1.65,3.2, 1.02, 1.15, 0.30, 0.08, 0.4, 0.000),  # Starts ALREADY slamming lit glass — ZERO black dip!
        (4.450,  6.200, "qwB_03_pressure_gauge_redline", 1.2, 3.4, 1.32, 1.40, 0.22, 0.08, 0.1, 0.000),  # 1.32x+ overscan 100% eliminates bottom IMAX watermark!
        # "NO LIMIT" SHATTER AT 6.200s!
        (6.200,  8.150, "qwB_04_glass_obliterate",       0.5, 3.5, 1.18, 1.02, 0.80, 0.16, 0.3, 0.034),  # 2-frame B&W impact flash -> 10,000 glass diamonds!
        (8.150, 10.050, "qwB_05_chess_shatter_orbit",    0.5, 3.6, 1.16, 1.02, 0.42, 0.12, 0.1, 0.000),  # MATCH CUT: Zero-G marble shards!
        (10.050,12.250, "qwB_06_liquid_chrome_step",     0.9, 3.8, 1.02, 1.14, 0.36, 0.10, 0.3, 0.000),  # MATCH CUT: Liquid chrome walking through steel!
        (12.250,14.550, "qwB_07_city_folding_90",        0.6, 4.0, 1.02, 1.14, 0.32, 0.10, 0.0, 0.000),  # MATCH CUT: Metropolis folding 90 degrees!
        (14.550,16.800, "qwB_08_blackhole_light_bend",   0.5, 4.0, 1.02, 1.16, 0.34, 0.11, 0.0, 0.000),  # MATCH CUT: Circular black hole light-bend!
        (16.800,19.000, "qwB_09_molten_forge_prism",     0.8, 4.0, 1.15, 1.02, 0.42, 0.13, 0.0, 0.000),  # MATCH CUT: Forge blast -> obsidian prism!
        (19.000,21.220, "qwB_10_clockwork_dive",         0.4, 4.2, 1.02, 1.22, 0.36, 0.12, 0.0, 0.000),  # RISER ("AGAIN AGAIN AGAIN"): Hyperspeed dive into white!
        # NUCLEAR HARD-TECHNO DROP AT 21.220s! Starts ALREADY mid-blinding white-gold shockwave flare (ZERO dark dip!)
        (21.220,22.850, "qwB_11_storm_silhouette_aura",  2.05,3.2, 1.26, 1.16, 0.90, 0.16, 0.0, 0.034),
        (22.850,TOTAL_DUR,"qwB_12_horizon_lightspeed",   0.6, 4.5, 1.02, 1.12, 0.45, 0.10, 0.2, 0.000),  # Blistering desert sprint -> silence lock -> TUBEAPI.IO!
    ]
    used = [c[2] for c in cuts]
    assert len(used) == len(set(used)), f"DUPLICATE CLIP: {used}"
    print(f"QWEN EDIT B (NO LIMITS) RULE 22 VERIFIED: {len(used)}/{len(set(used))} UNIQUE IMAX SCENES!", flush=True)

    # Ultra-minimalist A24/Apple tracked cinema titles (instant 0.2s scroll-stop hook + 3 peak anchors!)
    t_hook = make_cinema_title(["NO GUARDRAILS"], size=134)
    t_oblit = make_cinema_title(["OBLITERATED"], size=154)
    t_qwen = make_cinema_title(["OBLITERATED", "QWEN"], size=144)
    t_cta = make_cinema_title(["TUBEAPI.IO"], size=158, sub="UNLIMITED AI  ·  NOW LIVE")

    mix = build_audio()
    n_frames = int(round(TOTAL_DUR * FPS))
    out_mp4 = OUT_DIR / "02_tubeapi_obliterated_qwen_nolimits_60fps_16x9.mp4"
    tmp_vid = WORK_DIR / "qwen_nolimits.silent.mp4"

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
            t0, t1, cname, soff, sspan, s0, s1, fl_in, bl_in, cool, inv_ms = seg
            lt = t - t0
            dur = max(1e-4, t1 - t0)
            u = lt / dur

            fl, sfps = get_c(cname, soff, sspan)
            prog = u if t >= 22.85 else velocity_ramp(u, strength=0.38)
            c_idx = min(len(fl) - 1, max(0, int(prog * (len(fl) - 1))))

            # Strictly monotonic 0.00% jitter smooth zoom (Rule §27!)
            p_sc = ease_out_expo(u) if (6.20 <= t < 22.85 and s0 > s1) else u
            scale = s0 + (s1 - s0) * p_sc
            bright = 0.65 if t >= 23.65 else 1.02
            frame = grade_and_scale(fl[c_idx], scale, contrast=1.15, brightness=bright, cool_steel=cool, vig=0.30)

            # Split-second 2-frame B&W negative impact hit strictly on the 2 nuclear shatter drops!
            if inv_ms > 0.0 and lt < inv_ms:
                gray = cv2.cvtColor(frame, cv2.COLOR_RGB2GRAY)
                inv = 255 - gray
                frame = np.stack([inv, inv, inv], axis=-1)
            else:
                if bl_in > 0.0 and lt < 0.13:
                    frame = radial_zoom_blur(frame, bl_in * (1.0 - ease_out_expo(lt / 0.13)))
                if fl_in > 0.0 and lt < 0.10:
                    fa = fl_in * (1.0 - ease_out_expo(lt / 0.10))
                    frame = np.clip(frame.astype(np.float32) * (1.0 - fa) + 255.0 * fa, 0, 255).astype(np.uint8)

            # Subtle beat-locked strobe dim pulse ONLY during the 19.00 -> 21.18s "AGAIN, AGAIN, AGAIN..." riser!
            if 19.00 <= t < 21.18:
                beat_ph = ((t - 19.00) / 0.371) % 1.0
                if beat_ph < 0.16:
                    fa = 0.24 * (1.0 - beat_ph / 0.16)
                    frame = np.clip(frame.astype(np.float32) * (1.0 - fa) + 255.0 * fa, 0, 255).astype(np.uint8)

            # Instant 0.2s scroll-stop hook + 3 razor-sharp minimal typography anchors!
            if 0.16 <= t < 1.85:
                tl = t - 0.16
                op = min(1.0, tl / 0.08) * min(1.0, (1.85 - t) / 0.18)
                frame = composite_title(frame, *t_hook, 1.04 - 0.04 * ease_out_expo(tl / 0.18), op * 0.90)
            elif 6.24 <= t < 7.35:
                tl = t - 6.24
                op = min(1.0, (7.35 - t) / 0.18)
                frame = composite_title(frame, *t_oblit, 1.10 - 0.10 * ease_out_expo(tl / 0.18), op)
            elif 22.88 <= t < 23.66:
                tl = t - 22.88
                op = min(1.0, tl / 0.06) * min(1.0, (23.66 - t) / 0.10)
                frame = composite_title(frame, *t_qwen, 1.06 - 0.06 * ease_out_expo(tl / 0.16), op)
            elif t >= 23.82:
                tl = t - 23.82
                op = min(1.0, tl / 0.08) * min(1.0, (TOTAL_DUR - t) / 0.25)
                frame = composite_title(frame, *t_cta, 1.07 - 0.07 * ease_out_expo(tl / 0.20), op)

            proc.stdin.write(frame.tobytes())
            if f > 0 and f % 300 == 0:
                print(f"  qwen_nolimits: {f}/{n_frames} ({100*f/n_frames:.0f}%)", flush=True)
    finally:
        proc.stdin.close()
        rc = proc.wait()
        if rc != 0:
            raise RuntimeError(f"ffmpeg failed ({rc})")

    stats = normalize_lufs_and_mux(video_silent=tmp_vid, mix_stereo=mix, out_mp4=out_mp4, target_lufs=-13.8)
    tmp_vid.unlink(missing_ok=True)

    aud_mp3 = QA_DIR / "02_qwen_nolimits_audition.mp3"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(out_mp4), "-vn", "-c:a", "libmp3lame", "-b:a", "192k", str(aud_mp3)], check=True)
    stamps = [0.9, 3.1, 5.2, 6.45, 7.6, 9.0, 11.1, 13.4, 15.6, 17.8, 20.1, 21.6, 22.4, 23.2, 24.4, 25.4]
    build_qc_sheet(out_mp4, QA_DIR / "02_qwen_nolimits_qc.jpg", stamps)

    dl = Path(r"C:\Users\konra\Downloads\tubeapi_obliterated_qwen\02_tubeapi_obliterated_qwen_nolimits_60fps_16x9.mp4")
    dl.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(out_mp4, dl)
    print(f"DONE QWEN EDIT B (NO LIMITS) in {time.time()-t_start:.1f}s | {json.dumps(stats)}", flush=True)


if __name__ == "__main__":
    main()
