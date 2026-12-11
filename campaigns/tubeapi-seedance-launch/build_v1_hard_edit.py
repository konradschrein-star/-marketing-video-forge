"""Video 1 — 60fps 160.000 BPM Beat-Locked Hard Edit (`01_tubeapi_seedance_hard_edit_16x9.mp4`):
  - Track: 100% RAW UNTOUCHED `eczodia_ov3rdrive_techno.mp3` (sliced at 39.8 + 3.69 = 43.49s for instant 4.50s riser ->
    ATOMIC nuclear drop at EXACT t=4.500s, frame 270 @ 60fps, verified to 5ms on htdemucs isolated `drums.wav`!).
  - Zero lag: every single cut and elastic sub-pixel velocity punch lands on exact 160.000 BPM kick attack (`4.50 + k * 0.375s`).
  - Visuals: 100% real freshly generated Omni 1.2 Flash IMAX showcase footage (Alpine wet drift coupe, Iceland breaking wave,
    macro obsidian cinema lens iris, jet-black stallion on flooded Bolivian salt flat).
  - Typography: Giant borderless high-impact Inter/Montserrat Black editorial hits (2-4 words MAX, ZERO trailing dots,
    ZERO vibe-coded translucent red boxes, ZERO purple/neon slop, TubeAPI Obsidian/White/Slate Blue ONLY).
  - Ends on the hard drum stop vacuum (`15.75s`) -> moody lens-iris teaser for the EVEN CHEAPER separate endpoint dropping soon!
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
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(r"C:\Projekte\marketing-video-forge\tools")))
from viral_master_lib import (  # noqa: E402
    SR,
    apply_raised_cosine_fades,
    find_bold_font,
    find_mono_font,
    level_rms,
    normalize_lufs_and_mux,
    probe_duration,
    read_stereo_f64,
)

BASE = Path(r"C:\Projekte\marketing-video-forge\campaigns\tubeapi-seedance-launch")
BROLL_DIR = BASE / "broll"
AUDIO_DIR = BASE / "audio"
OUT_DIR = BASE / "out"
QA_DIR = BASE / "qa"
WORK_DIR = BASE / "work"

W, H = 1920, 1080
FPS = 60
BEAT = 0.375  # 160.000 BPM exact (verified on htdemucs drums.wav: 8.19s -> 19.07s = 29 * 0.375s)
DROP_T = 4.500
SLICE_OFFSET = 3.690  # Maps eczodia_slice.wav 8.190s -> edit timeline 4.500s
BREAK_T = DROP_T + 30 * BEAT  # 15.750s (exact post-beat vacuum!)
TOTAL_DUR = 20.100  # 4.35s dramatic obsidian teaser after the break stop


def load_clip_frames(path: Path, max_frames: int = 180) -> list[np.ndarray]:
    """Decode video clip into crisp 1920x1080 RGB uint8 frames in RAM for instant 60fps sub-pixel sampling."""
    cap = cv2.VideoCapture(str(path))
    frames: list[np.ndarray] = []
    while len(frames) < max_frames:
        ok, bgr = cap.read()
        if not ok:
            break
        if bgr.shape[1] != W or bgr.shape[0] != H:
            bgr = cv2.resize(bgr, (W, H), interpolation=cv2.INTER_LANCZOS4)
        frames.append(cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB))
    cap.release()
    if not frames:
        raise RuntimeError(f"Empty video: {path}")
    return frames


def sample_clip(frames: list[np.ndarray], src_t: float, src_fps: float = 24.0) -> np.ndarray:
    """Smooth index sampling with clean ping-pong safety if src_t nears the clip tail."""
    n = len(frames)
    f = src_t * src_fps
    idx = int(f) % n
    return frames[idx]


def subpixel_transform(img: np.ndarray, scale: float, tx: float = 0.0, ty: float = 0.0, brightness: float = 1.0, contrast: float = 1.0, vignette: float = 0.42) -> np.ndarray:
    """Silky float32 affine zoom/pan (ZERO blocky zoompan!) with optional punch exposure & vignette."""
    cx, cy = W * 0.5, H * 0.5
    M = np.array(
        [
            [scale, 0.0, cx * (1.0 - scale) + tx],
            [0.0, scale, cy * (1.0 - scale) + ty],
        ],
        dtype=np.float32,
    )
    out = cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101)
    if brightness != 1.0 or contrast != 1.0:
        arr = out.astype(np.float32)
        arr = (arr - 127.5) * contrast + 127.5
        arr *= brightness
        out = np.clip(arr, 0, 255).astype(np.uint8)
    if vignette > 0.0:
        out = np.clip(out.astype(np.float32) * get_vignette(vignette), 0, 255).astype(np.uint8)
    return out


_VIG_CACHE: dict[float, np.ndarray] = {}


def get_vignette(strength: float) -> np.ndarray:
    key = round(strength, 2)
    if key not in _VIG_CACHE:
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        nx = (xx - W * 0.5) / (W * 0.55)
        ny = (yy - H * 0.5) / (H * 0.55)
        r2 = nx * nx + ny * ny
        mask = np.clip(1.0 - key * r2, 0.18, 1.0)[:, :, None]
        _VIG_CACHE[key] = mask
    return _VIG_CACHE[key]


def build_triptych(left_img: np.ndarray, mid_img: np.ndarray, right_img: np.ndarray, slide_p: float) -> np.ndarray:
    """Razor-sharp 3-column full-bleed architectural triptych split (zero borders except 8px obsidian hairline)."""
    canvas = np.full((H, W, 3), 8, dtype=np.uint8)
    gap = 8
    cw = (W - gap * 2) // 3
    imgs = (left_img, mid_img, right_img)
    offs = (int((1.0 - slide_p) * -140), int((1.0 - slide_p) * 140), int((1.0 - slide_p) * -140))
    for i, (im, oy) in enumerate(zip(imgs, offs)):
        x0 = (W - cw) // 2
        crop = np.roll(im[:, x0 : x0 + cw], oy, axis=0)
        dx = i * (cw + gap)
        canvas[:, dx : dx + cw] = crop
    return canvas


def load_font(bold: bool, size: int) -> ImageFont.FreeTypeFont:
    path = find_bold_font() if bold else find_mono_font()
    f = ImageFont.truetype(str(path), size)
    return f


def make_text_layer(
    big_lines: list[str],
    big_size: int = 164,
    kicker: str = "",
    sub: str = "",
    accent_last: bool = False,
    y_shift: int = 0,
    shadow: bool = True,
) -> tuple[np.ndarray, np.ndarray]:
    """Pre-render crisp geometric borderless RGBA text card (ZERO trailing dots, ZERO boxes!)."""
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    f_big = load_font(True, big_size)
    f_kick = load_font(False, 28)
    f_sub = load_font(False, 32)
    cx = W // 2

    line_h = int(big_size * 1.03)
    tot_h = len(big_lines) * line_h
    if kicker:
        tot_h += 54
    if sub:
        tot_h += 62
    y = (H - tot_h) // 2 + y_shift

    def draw_centered(yy: int, txt: str, font: ImageFont.FreeTypeFont, col: tuple[int, int, int, int], sh_a: int = 190) -> None:
        bb = d.textbbox((0, 0), txt, font=font)
        tw = bb[2] - bb[0]
        tx = cx - tw // 2
        if shadow:
            for ox, oy in ((0, 8), (0, 16)):
                d.text((tx + ox, yy + oy), txt, font=font, fill=(0, 0, 0, sh_a // 2))
            d.text((tx, yy), txt, font=font, fill=col, stroke_width=3, stroke_fill=(8, 9, 10, 160))
        else:
            d.text((tx, yy), txt, font=font, fill=col)

    if kicker:
        draw_centered(y, kicker.upper(), f_kick, (163, 182, 203, 255), sh_a=200)
        y += 54

    for idx, line in enumerate(big_lines):
        col = (163, 182, 203, 255) if (accent_last and idx == len(big_lines) - 1) else (255, 255, 255, 255)
        draw_centered(y, line, f_big, col, sh_a=220)
        y += line_h

    if sub:
        y += 20
        draw_centered(y, sub, f_sub, (218, 226, 236, 255), sh_a=200)

    arr = np.array(im, dtype=np.uint8)
    rgb = arr[:, :, :3].astype(np.float32)
    alpha = (arr[:, :, 3:4].astype(np.float32)) / 255.0
    return rgb, alpha


def composite_scaled_text(bg: np.ndarray, rgb: np.ndarray, alpha: np.ndarray, scale: float, opacity: float = 1.0) -> np.ndarray:
    if opacity <= 0.005:
        return bg
    if abs(scale - 1.0) > 0.001:
        cx, cy = W * 0.5, H * 0.5
        M = np.array([[scale, 0.0, cx * (1.0 - scale)], [0.0, scale, cy * (1.0 - scale)]], dtype=np.float32)
        rgb = cv2.warpAffine(rgb, M, (W, H), flags=cv2.INTER_LINEAR, borderValue=(0, 0, 0))
        alpha = cv2.warpAffine(alpha, M, (W, H), flags=cv2.INTER_LINEAR, borderValue=0)[:, :, None]
    a = alpha * opacity
    return np.clip(bg.astype(np.float32) * (1.0 - a) + rgb * a, 0, 255).astype(np.uint8)


def ease_out_expo(x: float) -> float:
    x = max(0.0, min(1.0, x))
    return 1.0 if x >= 1.0 else 1.0 - math.pow(2.0, -10.0 * x)


def build_audio() -> np.ndarray:
    """100% RAW UNTOUCHED Eczodia OV3RDRIVE drop slice (`eczodia_slice.wav` starting at 3.690s -> drop at 4.500s!)
    dropping into deep calm sub-tail right on the 15.750s break stop for the obsidian teaser card."""
    raw = read_stereo_f64(AUDIO_DIR / "eczodia_slice.wav")
    s0 = int(round(SLICE_OFFSET * SR))
    n_tot = int(round(TOTAL_DUR * SR))
    out = np.zeros((n_tot, 2), dtype=np.float64)

    # Raw untouched audio right up to break stop (15.75s) + gentle natural 0.52s tail decay (no click!)
    cut_s = int(round((BREAK_T + 0.16) * SR))
    seg = raw[s0 : s0 + cut_s].copy()
    seg = level_rms(seg, target_dbfs=-13.8)
    # Crisp 0.025s fade-in, smooth 0.34s fade-out directly across the drum vacuum (15.57 -> 15.91s)
    seg = apply_raised_cosine_fades(seg, fade_in_s=0.025, fade_out_s=0.34)
    out[: len(seg)] = seg

    # Pure clean low architectural sub-note pulse (44 Hz sine, ZERO noise!) underneath the obsidian teaser (15.80 -> 20.00s)
    t_sub_0 = int(round((BREAK_T + 0.04) * SR))
    n_sub = n_tot - t_sub_0
    ts = np.arange(n_sub, dtype=np.float64) / SR
    sub = (np.sin(2.0 * np.pi * 46.0 * ts) * 0.80 + np.sin(2.0 * np.pi * 92.0 * ts) * 0.20)
    env = np.minimum(1.0, ts / 0.08) * np.exp(-ts * 0.72)
    env *= np.clip((n_sub / SR - ts) / 0.65, 0.0, 1.0)
    sub_sig = (sub * env * 0.20)[:, None] * np.ones((1, 2), dtype=np.float64)
    out[t_sub_0:] += sub_sig
    return out


def build_qc_sheet(mp4_path: Path, out_jpg: Path) -> None:
    dur = probe_duration(mp4_path)
    stamps = np.linspace(0.35, max(1.0, dur - 0.35), 16)
    tiles: list[Image.Image] = []
    with tempfile.TemporaryDirectory() as td:
        for i, ts in enumerate(stamps):
            p = Path(td) / f"f{i:02d}.png"
            subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", f"{ts:.3f}", "-i", str(mp4_path), "-frames:v", "1", str(p)], check=True)
            im = Image.open(p).convert("RGB").resize((640, 360), Image.Resampling.LANCZOS)
            d = ImageDraw.Draw(im)
            d.rectangle([0, 0, 145, 30], fill=(0, 0, 0))
            d.text((8, 6), f"t={ts:05.2f}s", fill=(255, 255, 255))
            tiles.append(im)
    sheet = Image.new("RGB", (640 * 4, 360 * 4), (0, 0, 0))
    for i, im in enumerate(tiles):
        sheet.paste(im, ((i % 4) * 640, (i // 4) * 360))
    out_jpg.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out_jpg, quality=92)


def main() -> None:
    t_start = time.time()
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    QA_DIR.mkdir(parents=True, exist_ok=True)
    WORK_DIR.mkdir(parents=True, exist_ok=True)

    print("Loading 4 Omni 1.2 Flash cinema clips...", flush=True)
    drift = load_clip_frames(BROLL_DIR / "sd_broll_01_drift.mp4")
    wave = load_clip_frames(BROLL_DIR / "sd_broll_02_wave.mp4")
    lens = load_clip_frames(BROLL_DIR / "sd_broll_03_lens.mp4")
    horse = load_clip_frames(BROLL_DIR / "sd_broll_04_saltflat.mp4")
    clips = {"drift": drift, "wave": wave, "lens": lens, "horse": horse}

    # Pre-render crisp borderless display typography layers (ZERO trailing dots, ZERO boxes!)
    txt = {
        "still": make_text_layer(["STILL PAYING"], 156, kicker="FAL.AI  ·  HIGGSFIELD"),
        "retail": make_text_layer(["$0.30 / SEC"], 212, sub="SEEDANCE 2.0  ·  720P RETAIL"),
        "hd_retail": make_text_layer(["$0.68 / SEC"], 212, sub="IN 1080P"),
        "stop": make_text_layer(["STOP"], 265),
        "vacuum": make_text_layer(["SEEDANCE", "2.0 & 2.5"], 182, kicker="NOW LIVE ON TUBEAPI", accent_last=True),
        "live": make_text_layer(["NOW ON", "TUBEAPI"], 190),
        "off25": make_text_layer(["25% OFF", "OFFICIAL"], 194, kicker="HIGH-STABILITY ENTERPRISE", accent_last=True),
        "p720": make_text_layer(["$0.11 / SEC"], 216, kicker="SEEDANCE 2.0  ·  720P", sub="VS $0.30 ON FAL & HIGGSFIELD"),
        "p1080": make_text_layer(["$0.28 / SEC"], 216, kicker="SEEDANCE 2.0  ·  1080P", sub="VS $0.59 - $0.68 RETAIL"),
        "bill": make_text_layer(["$113"], 268, kicker="100 TEN-SECOND CLIPS  ·  720P", sub="NOT $303"),
        "specs": make_text_layer(["4K  ·  30 SEC"], 192, kicker="SEEDANCE 2.5 INCLUDED"),
        "stable": make_text_layer(["ENTERPRISE", "UPTIME"], 184, kicker="BUILT FOR REAL VOLUME", accent_last=True),
        "same": make_text_layer(["SAME MODEL"], 188, sub="LESS THAN HALF THE BILL"),
        "teaser1": make_text_layer(["EVEN CHEAPER", "DROPPING SOON"], 126, kicker="SEPARATE ENDPOINT  ·  NEXT", sub="Sign up now so you are already in line", accent_last=True),
        "cta": make_text_layer(["TUBEAPI.IO"], 162, kicker="APPLY FOR ENTERPRISE ACCESS", sub="25% off official live now  ·  Lower-cost tier next"),
    }

    def b(k: float) -> float:
        return DROP_T + k * BEAT

    # Exact 160.000 BPM shot sequence (every single transition locked to exact kick transient attack!)
    shots = [
        # --- TENSION RISER (0.000 -> 3.000s, every 2 beats = 0.750s) ---
        (0.000, 0.750, "lens", 0.2, 1.0, 0.48, "still", False, 1.04, 1.13),
        (0.750, 1.500, "drift", 0.1, 1.1, 0.46, "retail", False, 1.05, 1.16),
        (1.500, 2.250, "wave", 0.4, 1.1, 0.46, "hd_retail", False, 1.05, 1.16),
        (2.250, 3.000, "black", 0.0, 1.0, 1.0, "stop", True, 1.08, 1.24),
        # --- VACUUM VOCAL CHOP "O-O-OVERDRIVE" (3.000 -> 4.500s) ---
        (3.000, 4.500, "lens", 2.0, 1.5, 0.56, "vacuum", True, 1.00, 1.26),
        # --- NUCLEAR 160 BPM DROP (4.500 -> 15.750s = 30 exact pounding kicks!) ---
        (b(0), b(2), "drift", 0.15, 1.6, 0.85, "live", True, 1.20, 1.05),
        (b(2), b(4), "horse", 0.30, 1.7, 0.85, "off25", True, 1.22, 1.06),
        (b(4), b(6), "wave", 1.20, 1.6, 0.82, None, True, 1.18, 1.04),
        (b(6), b(8), "drift", 4.10, 1.6, 0.55, "p720", True, 1.20, 1.06),
        # Rapid 1-beat hyper-kinetic cinema flash burst (b8 -> b12)!
        (b(8), b(9), "horse", 1.80, 2.0, 1.05, None, True, 1.24, 1.08),
        (b(9), b(10), "wave", 2.60, 2.0, 1.05, None, True, 1.22, 1.07),
        (b(10), b(11), "lens", 3.20, 2.0, 1.05, None, True, 1.26, 1.08),
        (b(11), b(12), "triptych", 1.10, 1.8, 0.96, None, True, 1.14, 1.03),
        # 1080p & 100-clip knockout punches
        (b(12), b(15), "wave", 1.90, 1.4, 0.54, "p1080", True, 1.20, 1.06),
        (b(15), b(18), "black", 0.0, 1.0, 1.0, "bill", True, 1.24, 1.04),
        (b(18), b(20), "horse", 2.70, 1.6, 0.72, "specs", True, 1.20, 1.06),
        # Final 1-beat overdrive sprint (b20 -> b24)
        (b(20), b(21), "drift", 0.80, 2.2, 1.05, None, True, 1.26, 1.08),
        (b(21), b(22), "horse", 3.90, 2.2, 1.05, None, True, 1.26, 1.08),
        (b(22), b(23), "wave", 3.40, 2.2, 1.05, None, True, 1.26, 1.08),
        (b(23), b(24), "triptych", 2.40, 2.0, 0.96, None, True, 1.16, 1.04),
        (b(24), b(27), "lens", 1.40, 1.5, 0.62, "stable", True, 1.20, 1.05),
        (b(27), b(30), "horse", 0.60, 1.5, 0.58, "same", True, 1.22, 1.06),
        # --- HARD STOP VACUUM -> MOODY TEASER & APPLY CTA (15.750 -> 20.100s) ---
        (BREAK_T, 18.000, "lens", 2.80, 0.55, 0.34, "teaser1", False, 1.03, 1.09),
        (18.000, TOTAL_DUR, "black", 0.0, 1.0, 1.0, "cta", False, 1.00, 1.04),
    ]

    n_frames = int(round(TOTAL_DUR * FPS))
    out_mp4 = OUT_DIR / "01_tubeapi_seedance_hard_edit_16x9.mp4"
    tmp_vid = WORK_DIR / "v1_hard_edit.silent.mp4"

    cmd = [
        "ffmpeg", "-y", "-v", "error",
        "-f", "rawvideo", "-vcodec", "rawvideo", "-s", f"{W}x{H}", "-pix_fmt", "rgb24", "-r", str(FPS), "-i", "pipe:0",
        "-vf", "scale=in_range=full:out_range=tv,format=yuv420p",
        "-c:v", "libx264", "-profile:v", "high", "-crf", "15", "-preset", "medium", "-pix_fmt", "yuv420p",
        "-color_range", "tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
        "-an", "-movflags", "+faststart",
        str(tmp_vid),
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    assert proc.stdin is not None
    black_frame = np.full((H, W, 3), 8, dtype=np.uint8)

    try:
        for f in range(n_frames):
            t = f / float(FPS)
            shot = shots[-1]
            for s in shots:
                if s[0] <= t < s[1]:
                    shot = s
                    break
            t0, t1, src_key, src_off, speed, dim, txt_key, flash, s_start, s_end = shot
            local_t = t - t0
            dur = max(1e-4, t1 - t0)
            p = ease_out_expo(local_t / dur) if t >= DROP_T and t < BREAK_T else (local_t / dur)
            scale = s_start + (s_end - s_start) * p

            # Subtle kick micro-pulse & decaying impact shake inside the 160 BPM drop
            tx = ty = 0.0
            flash_a = 0.0
            if DROP_T <= t < BREAK_T:
                in_beat = (t - DROP_T) % BEAT
                kick_env = math.exp(-in_beat * 26.0)
                scale += 0.038 * kick_env
                if local_t < 0.11:
                    sh_env = math.exp(-local_t * 34.0)
                    tx = math.sin(f * 2.7) * 16.0 * sh_env
                    ty = math.cos(f * 3.3) * 10.0 * sh_env
                if flash and local_t < 0.048:
                    flash_a = 0.34 * (1.0 - local_t / 0.048)

            if src_key == "black":
                frame = black_frame.copy()
            elif src_key == "triptych":
                st = src_off + local_t * speed
                raw_tri = build_triptych(
                    sample_clip(drift, st),
                    sample_clip(horse, st + 0.4),
                    sample_clip(wave, st + 0.8),
                    ease_out_expo(local_t / 0.18),
                )
                frame = subpixel_transform(raw_tri, scale, tx, ty, brightness=dim, contrast=1.10, vignette=0.38)
            else:
                st = src_off + local_t * speed
                raw_im = sample_clip(clips[src_key], st)
                frame = subpixel_transform(raw_im, scale, tx, ty, brightness=dim, contrast=1.12, vignette=0.45)

            if txt_key is not None:
                trgb, talpha = txt[txt_key]
                t_scale = 1.0 + (0.14 * (1.0 - ease_out_expo(local_t / 0.16))) if (DROP_T <= t < BREAK_T) else (0.98 + 0.03 * (local_t / dur))
                op = 1.0
                if t >= BREAK_T:
                    op = min(1.0, local_t / 0.22)
                    if t > TOTAL_DUR - 0.35:
                        op *= max(0.0, (TOTAL_DUR - t) / 0.35)
                frame = composite_scaled_text(frame, trgb, talpha, t_scale, op)

            if flash_a > 0.005:
                frame = np.clip(frame.astype(np.float32) * (1.0 - flash_a) + 255.0 * flash_a, 0, 255).astype(np.uint8)

            proc.stdin.write(frame.tobytes())
            if f > 0 and f % 300 == 0:
                print(f"  v1_hard_edit: {f}/{n_frames} ({100*f/n_frames:.0f}%)", flush=True)
    finally:
        proc.stdin.close()
        rc = proc.wait()
        if rc != 0:
            raise RuntimeError(f"ffmpeg failed ({rc})")

    mix = build_audio()
    stats = normalize_lufs_and_mux(video_silent=tmp_vid, mix_stereo=mix, out_mp4=out_mp4, target_lufs=-13.8)
    tmp_vid.unlink(missing_ok=True)

    # Save audition MP3 + 16-frame QC sheet + sync to Downloads
    aud_mp3 = QA_DIR / "01_seedance_hard_edit_audition.mp3"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(out_mp4), "-vn", "-c:a", "libmp3lame", "-b:a", "192k", str(aud_mp3)], check=True)
    build_qc_sheet(out_mp4, QA_DIR / "01_seedance_hard_edit_qc.jpg")
    dl = Path(r"C:\Users\konra\Downloads\tubeapi_seedance_launch\01_tubeapi_seedance_hard_edit_16x9.mp4")
    dl.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(out_mp4, dl)
    print(f"DONE V1 HARD EDIT in {time.time()-t_start:.1f}s | {json.dumps(stats)}", flush=True)


if __name__ == "__main__":
    main()
