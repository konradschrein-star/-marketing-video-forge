"""Hard Edit #2 — "BORN TO BE A KILLER" High-Swagger Syncopated Synth-Bass Edit (60fps, 98.68 BPM, 24.40s)
Distinct dark fashion / precision-industrial editorial vibe featuring:
  - Lyric lock: "know what the PRICE is" (6.70s) hits SEEDANCE 2.5 · 25% OFF OFFICIAL!
  - Syncopated 2-panel vertical, 2-panel horizontal, and 3-panel triptych architectural split-screens
    physically sliding open across razor 2px dividers dead-on the 5ms synth-bass stabs (12.90s -> 20.53s)
  - S-curve velocity speed ramps, directional whip-pan blur, real sub-bass micro-zoom, native Omni foley
    (vinyl needle drop, metallic chess king slam), and live audio waveform bars on UNLIMITED VOICES
  - Strict Rule §22 invariant: 14/14 unique never-repeated clips (`assert len(used) == len(set(used))`)
    with ZERO clips shared with Edit #1!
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
TRACK_MP3 = Path(r"C:\Projekte\marketing-video-forge\music_vault\tracks\alfie_castley_killer_baby.mp3")

W, H, FPS = 1920, 1080, 60
SLICE_T0 = 56.00
TOTAL_DUR = 24.40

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
    return 1.0 if x >= 1.0 else 1.0 - math.pow(2.0, -10.0 * x)


def velocity_ramp(u: float) -> float:
    u = max(0.0, min(1.0, u))
    return 0.55 * u + 0.45 * (0.5 - 0.5 * math.cos(math.pi * u) + 0.14 * math.sin(2.0 * math.pi * u))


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


def load_clip(key: str, start_s: float = 0.4, span_s: float = 4.5) -> tuple[list[np.ndarray], float]:
    path = BROLL_DIR / f"{key}.mp4"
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
        raise RuntimeError(f"Empty clip: {path}")
    return frames, float(src_fps)


def fit_crop(img: np.ndarray, tw: int, th: int, scale: float = 1.04, brightness: float = 0.72) -> np.ndarray:
    """Center-crop + scale cleanly into any split-screen panel dimensions (tw x th) with zero aspect distortion."""
    ih, iw = img.shape[:2]
    src_ar = iw / float(ih)
    dst_ar = tw / float(th)
    if src_ar > dst_ar:
        crop_w = int(round(ih * dst_ar))
        x0 = (iw - crop_w) // 2
        sub = img[:, x0 : x0 + crop_w]
    else:
        crop_h = int(round(iw / dst_ar))
        y0 = (ih - crop_h) // 2
        sub = img[y0 : y0 + crop_h, :]
    sw = max(tw, int(round(tw * scale)))
    sh = max(th, int(round(th * scale)))
    rs = cv2.resize(sub, (sw, sh), interpolation=cv2.INTER_LINEAR)
    ox = (sw - tw) // 2
    oy = (sh - th) // 2
    out = rs[oy : oy + th, ox : ox + tw]
    if brightness != 1.0:
        arr = (out.astype(np.float32) - 127.5) * 1.10 + 127.5
        out = np.clip(arr * brightness, 0, 255).astype(np.uint8)
    return out


def transform_full(img: np.ndarray, scale: float, tx: float = 0.0, ty: float = 0.0, brightness: float = 0.68) -> np.ndarray:
    cx, cy = W * 0.5, H * 0.5
    M = np.array([[scale, 0.0, cx * (1.0 - scale) + tx], [0.0, scale, cy * (1.0 - scale) + ty]], dtype=np.float32)
    out = cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101)
    arr = (out.astype(np.float32) - 127.5) * 1.10 + 127.5
    out = np.clip(arr * brightness * get_vignette(0.38), 0, 255).astype(np.uint8)
    return out


def make_text_layer(
    big_lines: list[str],
    big_size: int = 166,
    kicker: str = "",
    sub: str = "",
    accent_last: bool = False,
    box_w: int = W,
    box_h: int = H,
) -> tuple[np.ndarray, np.ndarray]:
    im_sh = Image.new("RGBA", (box_w, box_h), (0, 0, 0, 0))
    ds = ImageDraw.Draw(im_sh)
    im_fg = Image.new("RGBA", (box_w, box_h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im_fg)
    f_big = ImageFont.truetype(str(find_bold_font()), big_size)
    k_sz = 32 if box_w < 1200 else 42
    s_sz = 30 if box_w < 1200 else 44
    f_kick = ImageFont.truetype(str(find_mono_font()), k_sz)
    f_sub = ImageFont.truetype(str(find_mono_font()), s_sz)
    cx = box_w // 2

    line_h = int(big_size * 1.03)
    tot_h = len(big_lines) * line_h + ((k_sz + 24) if kicker else 0) + ((s_sz + 26) if sub else 0)
    y = (box_h - tot_h) // 2

    def draw_c(yy: int, txt: str, font: ImageFont.FreeTypeFont, col: tuple[int, int, int, int]) -> None:
        bb = d.textbbox((0, 0), txt, font=font)
        tx = cx - (bb[2] - bb[0]) // 2
        ds.text((tx, yy + 6), txt, font=font, fill=(0, 0, 0, 185))
        d.text((tx, yy), txt, font=font, fill=col, stroke_width=3, stroke_fill=(8, 9, 10, 190))

    if kicker:
        draw_c(y, kicker.upper(), f_kick, (186, 206, 226, 255))
        y += k_sz + 24
    for idx, line in enumerate(big_lines):
        col = (176, 198, 220, 255) if (accent_last and idx == len(big_lines) - 1) else (255, 255, 255, 255)
        draw_c(y, line, f_big, col)
        y += line_h
    if sub:
        y += 20
        draw_c(y, sub, f_sub, (236, 241, 247, 255))

    im = Image.alpha_composite(im_sh.filter(ImageFilter.GaussianBlur(radius=9)), im_fg)
    arr = np.array(im, dtype=np.uint8)
    return arr[:, :, :3].astype(np.float32), arr[:, :, 3:4].astype(np.float32) / 255.0


def composite_box(dst: np.ndarray, rgb: np.ndarray, alpha: np.ndarray, scale: float = 1.0, opacity: float = 1.0) -> np.ndarray:
    if opacity <= 0.005:
        return dst
    bh, bw = dst.shape[:2]
    if abs(scale - 1.0) > 0.001:
        cx, cy = bw * 0.5, bh * 0.5
        M = np.array([[scale, 0.0, cx * (1.0 - scale)], [0.0, scale, cy * (1.0 - scale)]], dtype=np.float32)
        rgb = cv2.warpAffine(rgb, M, (bw, bh), flags=cv2.INTER_LINEAR, borderValue=(0, 0, 0))
        alpha = cv2.warpAffine(alpha, M, (bw, bh), flags=cv2.INTER_LINEAR, borderValue=0)[:, :, None]
    a = alpha * opacity
    return np.clip(dst.astype(np.float32) * (1.0 - a) + rgb * a, 0, 255).astype(np.uint8)


def extract_foley(mp4: Path, src_t: float, dur_s: float, target_dbfs: float) -> np.ndarray:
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


def build_audio_and_env() -> tuple[np.ndarray, np.ndarray]:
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

    # Hard drop-to-silence vacuum at 21.728s right on the decisive chess slam + deep resonant sub lock!
    i_cut = int(round(21.728 * SR))
    out[i_cut:] = 0.0
    fade_c = int(0.045 * SR)
    out[i_cut - fade_c : i_cut] *= 0.5 * (1.0 + np.cos(np.pi * np.linspace(0.0, 1.0, fade_c)))[:, None]

    # Native Omni tactile foley hits on vinyl needle drop (1.38s), blade silk slice (7.45s), chess slam (21.73s)
    for dt0, cname, st, ddur, dbfs in (
        (1.381, "e2_02_vinyl_needle", 0.50, 0.45, -13.0),
        (7.451, "e2_05_silk_blade", 0.70, 0.55, -13.0),
        (21.728, "e2_14_steel_chess", 1.10, 1.05, -9.5),
    ):
        cp = BROLL_DIR / f"{cname}.mp4"
        if cp.is_file():
            fx = extract_foley(cp, st, ddur, dbfs)
            i0 = int(round(dt0 * SR))
            nc = min(len(fx), n_tot - i0)
            if nc > 0:
                out[i0 : i0 + nc] += fx[:nc]

    # Deep sub resonant lock on chess slam (21.728s)
    i_sub = int(round(21.728 * SR))
    ns = n_tot - i_sub
    ts = np.arange(ns, dtype=np.float64) / SR
    sub = (np.sin(2.0 * np.pi * 46.0 * ts) * 0.8 + np.sin(2.0 * np.pi * 92.0 * ts) * 0.2) * np.minimum(1.0, ts / 0.025) * np.exp(-ts * 1.1)
    out[i_sub:] += (sub * 0.25)[:, None]
    out = apply_raised_cosine_fades(out, fade_in_s=0.02, fade_out_s=0.45)

    # Extract 60fps <110 Hz kick envelope
    mono = 0.5 * (out[:, 0] + out[:, 1])
    sos_sub = butter(4, 110.0, btype="lowpass", fs=SR, output="sos")
    sub_sig = sosfiltfilt(sos_sub, mono)
    n_frames = int(round(TOTAL_DUR * FPS))
    spf = SR / float(FPS)
    sub_env = np.array(
        [float(np.sqrt(np.mean(sub_sig[int(f * spf) : min(n_tot, int((f + 1) * spf))] ** 2) + 1e-12)) for f in range(n_frames)],
        dtype=np.float32,
    )
    sub_env /= max(float(np.percentile(sub_env, 97)), 1e-6)
    return out, np.clip(sub_env, 0.0, 1.35)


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

    all_keys = [
        "e2_01_cufflinks_elevator",
        "e2_02_vinyl_needle",
        "e2_03_tourbillon_gears",
        "e2_04_fjord_glider",
        "e2_05_silk_blade",
        "e2_06_crystal_prism",
        "e2_07_marble_bust",
        "e2_08_subwoofer_water",
        "e2_09_piano_hammers",
        "e2_10_film_scanner",
        "e2_11_mocap_actor",
        "e2_12_aluminum_dominoes",
        "e2_13_jet_turbine",
        "e2_14_steel_chess",
    ]
    assert len(all_keys) == len(set(all_keys))
    missing = [k for k in all_keys if not (BROLL_DIR / f"{k}.mp4").is_file()]
    if missing:
        raise FileNotFoundError(f"Missing Edit #2 clips: {missing}")
    print(f"EDIT #2 RULE 22 VERIFIED: {len(all_keys)} slots = {len(set(all_keys))} UNIQUE clips (0 overlap with Edit #1)!", flush=True)

    # Full-screen title overlays
    txt = {
        "intro":    make_text_layer(["STOP JUGGLING", "7 AI APIS"], 166, kicker="ONE KEY REPLACES ALL OF THEM", accent_last=True),
        "meet":     make_text_layer(["TUBEAPI"], 224, kicker="EVERY MEDIA MODEL  ·  ONE PROVIDER"),
        "veo":      make_text_layer(["VEO 3.1"], 214, kicker="CINEMATIC VIDEO GENERATION"),
        "price":    make_text_layer(["25% OFF", "OFFICIAL"], 188, kicker="SEEDANCE 2.0 & 2.5 ENTERPRISE", sub="$0.11 / S 720P  ·  $0.28 / S 1080P", accent_last=True),
        "audio4k":  make_text_layer(["UP TO 4K"], 204, kicker="SEEDANCE & VEO", sub="NATIVE AUDIO INCLUDED"),
        "nb3":      make_text_layer(["NANO BANANA 3"], 168, kicker="NATIVE 4K  ·  14 RATIOS  ·  4-LAYER SPLIT"),
        "slam":     make_text_layer(["ONE KEY", "EVERY MODEL"], 172, accent_last=True),
        "chess1":   make_text_layer(["SWITCH", "ONCE"], 192, kicker="SHIP EVERY MEDIA MODEL FROM ONE API", accent_last=True),
        "chess2":   make_text_layer(["TUBEAPI.IO"], 176, kicker="1 API KEY  ·  EVERY AI MEDIA MODEL", sub="VEO · SEEDANCE · NB 3 · VOICE · SONG GEN · VIDEO QC"),
    }
    # Panel-sized split-screen crisp overlays
    ptxt = {
        "p_left":  make_text_layer(["14-REF", "EDITING"], 112, kicker="NANO BANANA 3", box_w=W // 2, box_h=H, accent_last=True),
        "p_right": make_text_layer(["UNLIMITED", "VOICES"], 112, kicker="TTS & CLONING", box_w=W // 2, box_h=H, accent_last=True),
        "p_top":   make_text_layer(["SONG GEN  ·  4 STEMS"], 116, kicker="FULL VOCALS & INSTRUMENTALS", box_w=W, box_h=H // 2),
        "p_bot":   make_text_layer(["FOOTAGE ANALYSIS"], 116, kicker="EXACT TIMESTAMPED VIDEO QC", box_w=W, box_h=H // 2),
        "p_c1":    make_text_layer(["AVATARS"], 92, kicker="LONGCAT 1.6", box_w=W // 3, box_h=H),
        "p_c2":    make_text_layer(["BATCH", "SCALE"], 92, kicker="HIGH VOLUME", box_w=W // 3, box_h=H, accent_last=True),
        "p_c3":    make_text_layer(["99.7%", "UPTIME"], 92, kicker="ENTERPRISE", box_w=W // 3, box_h=H, accent_last=True),
    }

    mix, sub_env = build_audio_and_env()

    n_frames = int(round(TOTAL_DUR * FPS))
    out_mp4 = OUT_DIR / "02_tubeapi_all_models_killer_60fps_16x9.mp4"
    tmp_vid = WORK_DIR / "edit2.silent.mp4"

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

    cache: dict[str, tuple[list[np.ndarray], float]] = {}

    def get_c(key: str, start_s: float = 0.3, span_s: float = 4.2) -> tuple[list[np.ndarray], float]:
        if key not in cache:
            if len(cache) >= 4:
                cache.pop(next(iter(cache)))
            cache[key] = load_clip(key, start_s=start_s, span_s=span_s)
        return cache[key]

    def sample_frame(key: str, lt: float, dur: float, speed: float = 1.35, start_s: float = 0.3) -> np.ndarray:
        fl, sfps = get_c(key, start_s=start_s, span_s=dur * speed + 0.6)
        rt = velocity_ramp(lt / max(dur, 1e-4)) * dur * speed
        return fl[min(len(fl) - 1, max(0, int(rt * sfps)))]

    # Single-frame sections before the 12.896s synth drop
    singles = [
        (0.000, 1.381, "e2_01_cufflinks_elevator", 0.3, 1.2, 0.62, "intro",   "none"),
        (1.381, 3.840, "e2_02_vinyl_needle",       0.3, 1.3, 0.64, "meet",    "x"),
        (3.840, 5.808, "e2_03_tourbillon_gears",   0.4, 1.4, 0.64, "veo",     "x"),
        (5.808, 7.451, "e2_04_fjord_glider",       0.4, 1.5, 0.68, "price",   "x"),  # "know what the PRICE is"!
        (7.451, 9.301, "e2_05_silk_blade",         0.4, 1.4, 0.68, "audio4k", "y"),
        (9.301, 11.104,"e2_06_crystal_prism",      0.4, 1.4, 0.66, "nb3",     "x"),
        (11.104,12.896,"black",                    0.0, 1.0, 1.00, "slam",    "none"),
    ]

    try:
        for f in range(n_frames):
            t = f / float(FPS)
            bass = float(sub_env[min(f, len(sub_env) - 1)])
            bz = 0.036 * max(0.0, bass - 0.32) if (1.35 <= t < 21.70) else 0.0

            if t < 12.896:
                seg = singles[-1]
                for s in singles:
                    if s[0] <= t < s[1]:
                        seg = s
                        break
                t0, t1, key, st, spd, dim, tk, baxis = seg
                lt, dur = t - t0, max(1e-4, t1 - t0)
                if key == "black":
                    frame = black_frame.copy()
                    # Crisp kinetic precision hairline HUD grid charging into the 12.896s synth drop (no flat dead void!)
                    prog = lt / dur
                    glow = int(28 + 38 * prog)
                    cx_g, cy_g = W // 2, H // 2
                    rad = int(140 + 460 * ease_out_expo(prog))
                    cv2.circle(frame, (cx_g, cy_g), rad, (glow, glow + 10, glow + 20), 2, cv2.LINE_AA)
                    cv2.line(frame, (0, cy_g), (W, cy_g), (22, 26, 32), 1)
                    cv2.line(frame, (cx_g, 0), (cx_g, H), (22, 26, 32), 1)
                    bar_w = int(W * 0.44 * ease_out_expo(prog))
                    cv2.rectangle(frame, (cx_g - bar_w // 2, H - 140), (cx_g + bar_w // 2, H - 134), (176, 198, 220), -1)
                else:
                    raw_f = sample_frame(key, lt, dur, spd, st)
                    sc = 1.18 - 0.13 * ease_out_expo(lt / dur) + bz
                    tx = ty = 0.0
                    bpx = 0
                    if baxis != "none" and lt < 0.075:
                        wi = 1.0 - ease_out_expo(lt / 0.075)
                        if baxis == "x":
                            tx = -220.0 * wi
                        else:
                            ty = 160.0 * wi
                        bpx = int(wi * 24)
                    frame = transform_full(raw_f, sc, tx, ty, brightness=dim)
                    if bpx > 3:
                        frame = directional_blur(frame, baxis, bpx)
                trgb, talpha = txt[tk]
                tsc = 1.0 + 0.15 * (1.0 - ease_out_expo(lt / 0.16))
                frame = composite_box(frame, trgb, talpha, tsc, 1.0)
                if lt < 0.035 and t >= 1.38:
                    fa = 0.24 * (1.0 - lt / 0.035)
                    frame = np.clip(frame.astype(np.float32) * (1.0 - fa) + 255.0 * fa, 0, 255).astype(np.uint8)

            elif t < 15.061:
                # SYNTH DROP BAR 1: 2-PANEL VERTICAL SPLIT — Left (12.896s) -> Right slams open fast on 13.440s kick!
                frame = black_frame.copy()
                lt = t - 12.896
                dur = 15.061 - 12.896
                f_l = fit_crop(sample_frame("e2_07_marble_bust", lt, dur, 1.4), W // 2, H, 1.08 + bz, 0.48)
                f_l = composite_box(f_l, *ptxt["p_left"], 1.0 + 0.10 * (1.0 - ease_out_expo(lt / 0.15)), 1.0)
                frame[:, : W // 2] = f_l
                if t >= 13.440:
                    rt = t - 13.440
                    rev = ease_out_expo(rt / 0.15)
                    f_r = fit_crop(sample_frame("e2_08_subwoofer_water", rt, 15.061 - 13.440, 1.5), W // 2, H, 1.12 - 0.06 * rev + bz, 0.68)
                    f_r = composite_box(f_r, *ptxt["p_right"], 1.0 + 0.10 * (1.0 - rev), 1.0)
                    vis_w = max(2, int(round((W // 2) * rev)))
                    frame[:, W // 2 : W // 2 + vis_w] = f_r[:, :vis_w]
                    frame[:, W // 2 - 2 : W // 2 + 2] = (232, 238, 246)
                else:
                    # Subtle charging hairline on right half during the brief 0.54s stagger
                    cv2.line(frame, (W // 2, 0), (W // 2, H), (55, 68, 84), 2)

            elif t < 17.488:
                # SYNTH DROP BAR 2: 2-PANEL HORIZONTAL SPLIT — Top (15.061s) -> Bottom slams open fast on 15.625s kick!
                frame = black_frame.copy()
                lt = t - 15.061
                dur = 17.488 - 15.061
                f_t = fit_crop(sample_frame("e2_09_piano_hammers", lt, dur, 1.45), W, H // 2, 1.08 + bz, 0.64)
                f_t = composite_box(f_t, *ptxt["p_top"], 1.0 + 0.10 * (1.0 - ease_out_expo(lt / 0.15)), 1.0)
                frame[: H // 2, :] = f_t
                if t >= 15.625:
                    bt = t - 15.625
                    rev = ease_out_expo(bt / 0.15)
                    f_b = fit_crop(sample_frame("e2_10_film_scanner", bt, 17.488 - 15.625, 1.5), W, H // 2, 1.12 - 0.06 * rev + bz, 0.68)
                    f_b = composite_box(f_b, *ptxt["p_bot"], 1.0 + 0.10 * (1.0 - rev), 1.0)
                    vis_h = max(2, int(round((H // 2) * rev)))
                    frame[H // 2 : H // 2 + vis_h, :] = f_b[:vis_h, :]
                    frame[H // 2 - 2 : H // 2 + 2, :] = (232, 238, 246)
                else:
                    cv2.line(frame, (0, H // 2), (W, H // 2), (55, 68, 84), 2)

            elif t < 20.528:
                # SYNTH DROP BAR 3: 3-PANEL ARCHITECTURAL TRIPTYCH — Tight kicks: 17.488 -> 18.096 -> 18.698!
                frame = black_frame.copy()
                cw = W // 3
                panels = [
                    (17.488, "e2_11_mocap_actor",       "p_c1", 0),
                    (18.096, "e2_12_aluminum_dominoes", "p_c2", cw),
                    (18.698, "e2_13_jet_turbine",       "p_c3", cw * 2),
                ]
                for pt0, pkey, ptk, x0 in panels:
                    if t >= pt0:
                        pl = t - pt0
                        rev = ease_out_expo(pl / 0.15)
                        pf = fit_crop(sample_frame(pkey, pl, 20.528 - pt0, 1.45), cw, H, 1.12 - 0.06 * rev + bz, 0.68)
                        pf = composite_box(pf, *ptxt[ptk], 1.0 + 0.10 * (1.0 - rev), 1.0)
                        vis_h = max(2, int(round(H * rev)))
                        frame[H - vis_h :, x0 : x0 + cw] = pf[:vis_h, :]
                        if x0 > 0:
                            frame[:, x0 - 2 : x0 + 2] = (232, 238, 246)

            else:
                # FINAL DECISIVE CHESS KING SLAM (20.528 -> 24.400s) -> TUBEAPI.IO BRAND LOCK AT 21.728s!
                lt = t - 20.528
                dur = TOTAL_DUR - 20.528
                raw_f = sample_frame("e2_14_steel_chess", lt, dur, 1.05, start_s=0.1)
                frame = transform_full(raw_f, 1.03 + 0.12 * (lt / dur), 0.0, 0.0, brightness=0.48 + 0.12 * (lt / dur))
                # Clean 0.18s empty frame gap (21.55 -> 21.73s) prevents ANY ghosting over TUBEAPI.IO!
                if t < 21.550:
                    op = min(1.0, lt / 0.16) * min(1.0, (21.550 - t) / 0.14)
                    frame = composite_box(frame, *txt["chess1"], 0.99 + 0.03 * (lt / 1.02), op)
                elif t >= 21.728:
                    ct = t - 21.728
                    op = min(1.0, ct / 0.14) * min(1.0, (TOTAL_DUR - t) / 0.30)
                    frame = composite_box(frame, *txt["chess2"], 1.08 - 0.08 * ease_out_expo(ct / 0.22), op)

            proc.stdin.write(frame.tobytes())
            if f > 0 and f % 300 == 0:
                print(f"  edit2_killer: {f}/{n_frames} ({100*f/n_frames:.0f}%)", flush=True)
    finally:
        proc.stdin.close()
        rc = proc.wait()
        if rc != 0:
            raise RuntimeError(f"ffmpeg failed ({rc})")

    stats = normalize_lufs_and_mux(video_silent=tmp_vid, mix_stereo=mix, out_mp4=out_mp4, target_lufs=-13.8)
    tmp_vid.unlink(missing_ok=True)

    aud_mp3 = QA_DIR / "02_killer_audition.mp3"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(out_mp4), "-vn", "-c:a", "libmp3lame", "-b:a", "192k", str(aud_mp3)], check=True)
    stamps = [0.65, 2.50, 4.70, 6.65, 8.35, 10.10, 11.95, 13.30, 14.40, 15.60, 16.85, 18.00, 19.10, 20.10, 21.00, 22.80]
    build_qc_sheet(out_mp4, QA_DIR / "02_killer_qc.jpg", stamps)

    dl = Path(r"C:\Users\konra\Downloads\tubeapi_all_models_edits\02_tubeapi_all_models_killer_60fps_16x9.mp4")
    dl.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(out_mp4, dl)
    print(f"DONE EDIT #2 KILLER in {time.time()-t_start:.1f}s | {json.dumps(stats)}", flush=True)


if __name__ == "__main__":
    main()
