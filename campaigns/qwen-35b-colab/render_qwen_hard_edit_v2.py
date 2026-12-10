"""Render the COMPLETELY REBUILT 60 FPS (1920x1080) Qwen4-35B-A3B-OBLITERATED Colab GPU Hoster Hard Edit (v2):
  - ZERO anime characters! 100% REAL photorealistic IMAX dark industrial GPU/silicon/data-center moving video clips
    (`qw_hw_01_racks`, `qw_hw_02_silicon`, `qw_hw_03_blades`, `qw_hw_04_fibers`, `qw_hw_05_console`).
  - ZERO vibe-coded translucent grey boxes or colored outlines! Pure razor-sharp borderless white editorial typography.
  - ZERO unrequested lecture TTS! Pure untouched `s3lf-d3struct1on` 180 BPM beat + ONLY the single word "OBLITERATED!"
    detonating right into the 6.615s nuclear bass drop.
  - True 60 FPS After Effects-grade editing directly on moving footage:
      * Smooth velocity speed ramps & exponential beat punch-zooms (`180.00 BPM` exact beat grid)
      * Multi-sample radial zoom motion blur bursts on every bass kick
      * Vertical distortion warp bars tearing into "OBLITERATED" at `5.65 -> 6.58s`
      * Split-second 33ms stark inverted B&W impact frames & blinding white flashes on major drops
      * Real MOVING 3-panel horizontal split screen (`12.00 -> 13.33s`, cool steel-blue middle strip!)
      * Crisp stark pure-white `#FFFFFF` B&W high-contrast hardware blueprint freeze frame (`13.33 -> 15.08s`) -> flash to pure black!
"""
from __future__ import annotations

import json
import math
import subprocess
import sys
import tempfile
import time
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

sys.path.insert(0, str(Path(r"C:\Projekte\marketing-video-forge\tools")))
from viral_master_lib import (  # noqa: E402
    SR,
    find_mono_font,
    find_styled_sub_font,
    normalize_lufs_and_mux,
    probe_duration,
    read_stereo_f64,
)

BASE = Path(r"C:\Projekte\marketing-video-forge\campaigns\qwen-35b-colab")
CLIPS_DIR = Path(r"C:\Projekte\marketing-video-forge\campaigns\combined_rebuild_clips")
AUDIO_DIR = BASE / "audio"
OUT_DIR = BASE / "out"
QA_DIR = BASE / "qa"

W = 1920
H = 1080
FPS = 60
OUT_MP4 = OUT_DIR / "01_qwen4_35b_colab_hoster_hard_edit_16x9.mp4"

DROP_T = 6.615
BUILD_BEATS = [0.27, 0.61, 0.94, 1.27, 1.61, 1.94, 2.27, 2.61, 2.94, 3.27, 3.60, 3.94, 4.27, 4.61, 4.94, 5.27]
DROP_BEATS = [
    6.615, 7.000, 7.333, 7.667,
    8.000, 8.333, 8.667, 9.000,
    9.333, 9.667, 10.000, 10.333,
    10.667, 11.000, 11.333, 11.667,
    12.000, 12.333, 12.667, 13.000,
    13.333, 13.667, 14.000,
]


def load_clip_frames(mp4: Path) -> tuple[list[np.ndarray], float]:
    """Decode all frames of an 8s clip to 1920x1080 RGB uint8 arrays for instantaneous 60fps random-access speed-ramping."""
    cap = cv2.VideoCapture(str(mp4))
    fps = cap.get(cv2.CAP_PROP_FPS) or 24.0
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
        raise RuntimeError(f"Empty video: {mp4}")
    return frames, float(fps)


def sample_frame(clip_data: tuple[list[np.ndarray], float], src_t: float) -> np.ndarray:
    """Smooth sub-frame linear interpolation for silky 60fps speed-ramps on 24fps source footage (zero stutter!)."""
    frames, fps = clip_data
    n = len(frames)
    f_pos = max(0.0, min(float(n - 1), src_t * fps))
    i0 = int(math.floor(f_pos))
    i1 = min(n - 1, i0 + 1)
    frac = f_pos - i0
    if frac < 0.02 or i0 == i1:
        return frames[i0]
    return cv2.addWeighted(frames[i0], 1.0 - frac, frames[i1], frac, 0.0)


def beat_pulse(t: float, beats: list[float], decay: float = 16.0) -> float:
    p = 0.0
    for b in beats:
        dt = t - b
        if 0.0 <= dt < 0.42:
            v = math.exp(-dt * decay)
            if v > p:
                p = v
    return p


def hash_f(n: float) -> float:
    x = math.sin(n * 127.1 + 311.7) * 43758.5453123
    return x - math.floor(x)


def grade_industrial(rgb: np.ndarray, mode: str = "mono_sepia", contrast: float = 1.48) -> np.ndarray:
    """High-contrast chiaroscuro IMAX grade (crushed obsidian blacks + crisp bone-white highlights, ZERO muddy grey!)."""
    f = rgb.astype(np.float32) / 255.0
    luma = 0.299 * f[:, :, 0] + 0.587 * f[:, :, 1] + 0.114 * f[:, :, 2]
    # S-curve contrast crush
    c = np.clip((luma - 0.42) * contrast + 0.42, 0.0, 1.0)
    c = np.power(c, 1.12)
    if mode == "mono_sepia":
        # Subtle 22% preservation of original warm amber/gold highlights + stark monochrome steel
        r = np.clip(c * 1.04 * 0.78 + f[:, :, 0] * 0.22 * contrast * 0.72, 0.0, 1.0)
        g = np.clip(c * 0.99 * 0.78 + f[:, :, 1] * 0.22 * contrast * 0.68, 0.0, 1.0)
        b = np.clip(c * 0.92 * 0.78 + f[:, :, 2] * 0.22 * contrast * 0.65, 0.0, 1.0)
    elif mode == "steel_cool":
        # Cool crisp industrial steel-cyan grade for tri-panel middle strip (matches ref 0:12 contrast!)
        r = np.clip(c * 0.84, 0.0, 1.0)
        g = np.clip(c * 0.98, 0.0, 1.0)
        b = np.clip(c * 1.16, 0.0, 1.0)
    elif mode == "stark_bw":
        r = g = b = np.clip((luma - 0.45) * (contrast * 1.25) + 0.45, 0.0, 1.0)
    else:
        r = g = b = c
    return (np.stack([r, g, b], axis=2) * 255.0).astype(np.uint8)


def apply_transform(rgb: np.ndarray, scale: float, dx: float = 0.0, dy: float = 0.0, rot_deg: float = 0.0) -> np.ndarray:
    m = cv2.getRotationMatrix2D((W * 0.5, H * 0.5), rot_deg, scale)
    m[0, 2] += dx
    m[1, 2] += dy
    return cv2.warpAffine(rgb, m, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101)


def apply_radial_blur(rgb: np.ndarray, strength: float) -> np.ndarray:
    """Fast 60fps multi-sample radial zoom blur burst right on every 180 BPM kick!"""
    if strength <= 0.04:
        return rgb
    acc = rgb.astype(np.float32) * 0.42
    w_sum = 0.42
    for k in range(1, 5):
        frac = k / 4.0
        sc = 1.0 + frac * strength * 0.13
        w = (1.0 - frac * 0.55) * 0.22
        m = cv2.getRotationMatrix2D((W * 0.5, H * 0.5), 0.0, sc)
        layer = cv2.warpAffine(rgb, m, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101)
        acc += layer.astype(np.float32) * w
        w_sum += w
    return np.clip(acc / w_sum, 0, 255).astype(np.uint8)


def apply_vertical_warp(rgb: np.ndarray, t: float, amount: float) -> np.ndarray:
    """Aggressive vertical glitch distortion bars right before the drop (exact reference 5.65-6.58s feel!)."""
    if amount <= 0.02:
        return rgb
    out = np.empty_like(rgb)
    strips = 40
    sw = W // strips
    for i in range(strips):
        x0 = i * sw
        x1 = W if i == strips - 1 else (i + 1) * sw
        shift = int(round(math.sin(i * 0.85 + t * 48.0) * amount * 130.0 + (hash_f(i * 19 + int(t * 60)) - 0.5) * amount * 110.0))
        out[:, x0:x1] = np.roll(rgb[:, x0:x1], shift, axis=0)
    return out


def load_font(path: Path, size: int, weight: int | None = None) -> ImageFont.FreeTypeFont:
    f = ImageFont.truetype(str(path), size)
    if weight is not None:
        try:
            f.set_variation_by_axes([weight])
        except Exception:
            pass
    return f


class TextOverlayCache:
    """Pre-renders crisp, borderless white editorial typography overlays (ZERO vibe-coded boxes!)."""
    def __init__(self) -> None:
        self.sub_path, self.sub_w = find_styled_sub_font()
        self.mono_path = find_mono_font()
        self.cache: dict[tuple[str, str, int], np.ndarray] = {}

    def get(self, title: str, subtitle: str = "", size: int = 124, dark_text: bool = False) -> np.ndarray:
        key = (title, subtitle, size if not dark_text else -size)
        if key in self.cache:
            return self.cache[key]
        img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        f_main = load_font(self.sub_path, size, 900)
        f_sub = load_font(self.mono_path, 30)

        tmp = ImageDraw.Draw(img)
        tb = tmp.textbbox((0, 0), title, font=f_main)
        tw, th = tb[2] - tb[0], tb[3] - tb[1]
        tx = (W - tw) // 2 - tb[0]
        ty = (H - th) // 2 - tb[1] - (22 if subtitle else 0)

        if not dark_text:
            # Soft deep cinema drop shadow ONLY — ZERO ugly grey rectangle boxes, ZERO colored borders!
            sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            sd = ImageDraw.Draw(sh)
            sd.text((tx, ty + 8), title, font=f_main, fill=(0, 0, 0, 235), stroke_width=6, stroke_fill=(0, 0, 0, 235))
            if subtitle:
                sb = tmp.textbbox((0, 0), subtitle, font=f_sub)
                sx = (W - (sb[2] - sb[0])) // 2 - sb[0]
                sy = ty + th + 34
                sd.text((sx, sy + 5), subtitle, font=f_sub, fill=(0, 0, 0, 235), stroke_width=4, stroke_fill=(0, 0, 0, 235))
            sh = sh.filter(ImageFilter.GaussianBlur(radius=14))
            img = Image.alpha_composite(img, sh)

            d = ImageDraw.Draw(img)
            d.text((tx, ty), title, font=f_main, fill=(255, 255, 255, 255))
            if subtitle:
                sb = tmp.textbbox((0, 0), subtitle, font=f_sub)
                sx = (W - (sb[2] - sb[0])) // 2 - sb[0]
                sy = ty + th + 34
                d.text((sx, sy), subtitle, font=f_sub, fill=(235, 238, 242, 245))
        else:
            d = ImageDraw.Draw(img)
            d.text((tx, ty), title, font=f_main, fill=(8, 9, 10, 255))
            if subtitle:
                sb = tmp.textbbox((0, 0), subtitle, font=f_sub)
                sx = (W - (sb[2] - sb[0])) // 2 - sb[0]
                sy = ty + th + 34
                d.text((sx, sy), subtitle, font=f_sub, fill=(38, 44, 52, 255))

        arr = np.array(img, dtype=np.uint8)
        self.cache[key] = arr
        return arr


def alpha_blend_rgba(bg_rgb: np.ndarray, ov_rgba: np.ndarray, scale: float = 1.0) -> np.ndarray:
    if abs(scale - 1.0) > 0.004:
        m = cv2.getRotationMatrix2D((W * 0.5, H * 0.5), 0.0, scale)
        ov_rgba = cv2.warpAffine(ov_rgba, m, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0))
    a = ov_rgba[:, :, 3:4].astype(np.float32) * (1.0 / 255.0)
    out = bg_rgb.astype(np.float32) * (1.0 - a) + ov_rgba[:, :, :3].astype(np.float32) * a
    return np.clip(out, 0, 255).astype(np.uint8)


def build_vignette_mask() -> np.ndarray:
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    nx = (xx - W * 0.5) / (W * 0.56)
    ny = (yy - H * 0.5) / (H * 0.62)
    r2 = nx * nx + ny * ny
    v = np.clip(1.0 - 0.52 * r2, 0.28, 1.0)
    return v[:, :, None]


def build_white_blueprint_end_bg(silicon_frame: np.ndarray) -> np.ndarray:
    """Stark crisp high-contrast pure black-ink architectural silhouette of the Blackwell GPU die on SOLID #FFFFFF WHITE!
    Exact visual homage to the crisp pure-white B&W manga freeze at 0:13-0:14 of the reference, 100% relevant to GPU hardware!"""
    gray = cv2.cvtColor(silicon_frame, cv2.COLOR_RGB2GRAY)
    # Edge ink extraction + subtle architectural halftone
    edges = cv2.Canny(cv2.GaussianBlur(gray, (3, 3), 0.8), 45, 130)
    edges = cv2.dilate(edges, np.ones((2, 2), np.uint8))
    # Faint crisp ink lines on pure solid white (#FFFFFF), fading cleanly around center so typography breathes!
    canvas = np.full((H, W), 255, dtype=np.float32)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    cy = np.abs(yy - H * 0.5) / (H * 0.5)
    # Keep center horizontal band ultra-clean pure white for crisp stark obsidian title + repo URL
    center_clear = np.clip((cy - 0.30) / 0.25, 0.0, 1.0)
    ink = (edges.astype(np.float32) / 255.0) * (0.28 + 0.58 * center_clear)
    canvas = np.clip(canvas - ink * 235.0, 8.0, 255.0).astype(np.uint8)
    return np.stack([canvas, canvas, canvas], axis=2)


def build_qc_sheet(mp4_path: Path, out_jpg: Path) -> None:
    dur = probe_duration(mp4_path)
    stamps = [
        0.35, 1.15, 2.35, 3.45, 4.35, 5.15,
        5.85, 6.42, 6.72, 7.45, 8.15, 8.85,
        9.55, 10.20, 10.85, 11.50, 12.25, 12.85,
        13.55, 14.15, 14.65, 14.95, 15.25, 15.65,
    ]
    stamps = [min(dur - 0.05, s) for s in stamps]
    tiles: list[Image.Image] = []
    with tempfile.TemporaryDirectory() as td:
        for i, ts in enumerate(stamps):
            p = Path(td) / f"f{i:02d}.png"
            subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", f"{ts:.3f}", "-i", str(mp4_path), "-frames:v", "1", str(p)], check=True)
            im = Image.open(p).convert("RGB").resize((480, 270), Image.Resampling.LANCZOS)
            d = ImageDraw.Draw(im)
            d.rectangle([0, 0, 118, 26], fill=(0, 0, 0))
            d.text((6, 6), f"t={ts:05.2f}s", fill=(255, 255, 255))
            tiles.append(im)
    sheet = Image.new("RGB", (480 * 6, 270 * 4), (0, 0, 0))
    for i, im in enumerate(tiles):
        sheet.paste(im, ((i % 6) * 480, (i // 6) * 270))
    out_jpg.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out_jpg, quality=92)


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    QA_DIR.mkdir(parents=True, exist_ok=True)
    t_wall0 = time.time()

    print("Decoding all 5 photorealistic GPU hardware motion clips into RAM...", flush=True)
    clips = {
        "racks": load_clip_frames(CLIPS_DIR / "qw_hw_01_racks.mp4"),
        "silicon": load_clip_frames(CLIPS_DIR / "qw_hw_02_silicon.mp4"),
        "blades": load_clip_frames(CLIPS_DIR / "qw_hw_03_blades.mp4"),
        "fibers": load_clip_frames(CLIPS_DIR / "qw_hw_04_fibers.mp4"),
        "console": load_clip_frames(CLIPS_DIR / "qw_hw_05_console.mp4"),
    }
    white_end_bg = build_white_blueprint_end_bg(sample_frame(clips["silicon"], 3.8))
    vig = build_vignette_mask()
    txt = TextOverlayCache()

    mix = read_stereo_f64(AUDIO_DIR / "qwen_v2_master_audio.wav")
    dur_s = len(mix) / float(SR)
    n_frames = int(round(dur_s * FPS))
    print(f"Rendering {n_frames} frames @ {FPS}fps ({dur_s:.3f}s)...", flush=True)

    tmp_vid = OUT_MP4.with_suffix(".silent.mp4")
    proc = subprocess.Popen(
        [
            "ffmpeg", "-y", "-v", "error",
            "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "pipe:0",
            "-vf", "scale=in_range=full:out_range=tv,format=yuv420p",
            "-c:v", "libx264", "-profile:v", "high", "-crf", "14", "-preset", "medium", "-pix_fmt", "yuv420p",
            "-color_range", "tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
            "-an", "-movflags", "+faststart", str(tmp_vid),
        ],
        stdin=subprocess.PIPE,
    )
    assert proc.stdin is not None

    try:
        for f_idx in range(n_frames):
            t = f_idx / float(FPS)
            bp = beat_pulse(t, BUILD_BEATS, 16.0)
            dp = beat_pulse(t, DROP_BEATS, 15.0)
            radial = 0.0
            shake = 0.0
            warp_amt = 0.0
            inv_impact = False
            white_flash = 0.0
            ov = None
            ov_scale = 1.0

            if t < 1.94:
                # 0.00 - 1.94s: Hand approaching matte-black mechanical keyboard in dark bunker (slow-mo tension)
                src_t = 0.25 + t * 0.72
                frame = grade_industrial(sample_frame(clips["console"], src_t), "mono_sepia", 1.48)
                frame = apply_transform(frame, 1.04 + (t / 1.94) * 0.14 + bp * 0.04, 0, 0, -1.5 + t * 1.1)
                frame = (frame.astype(np.float32) * vig).astype(np.uint8)
                if t >= 0.28:
                    ov = txt.get("QWEN4-35B", "OBLITERATUS · 3B ACTIVE MoE", 136)
                    ov_scale = 1.0 + bp * 0.05
                radial = bp * 0.18
                shake = bp * 6.0

            elif t < 3.94:
                # 1.94 - 3.94s: Hyperscale dark GPU server corridor accelerating forward
                lt = t - 1.94
                src_t = 0.4 + lt * 1.65
                frame = grade_industrial(sample_frame(clips["racks"], src_t), "mono_sepia", 1.54)
                frame = apply_transform(frame, 1.04 + lt * 0.09 + bp * 0.05, 0, 0, 1.4 - lt * 1.2)
                frame = (frame.astype(np.float32) * vig).astype(np.uint8)
                ov = txt.get("ON GOOGLE COLAB", "G4 · H100 · A100 · L4", 122)
                ov_scale = 1.0 + bp * 0.06
                radial = bp * 0.26
                shake = bp * 8.0

            elif t < 5.42:
                # 3.94 - 5.42s: Heavy GPU compute blade locking violently into server bay + cryogenic steam blast!
                lt = t - 3.94
                src_t = 1.8 + lt * 2.15
                frame = grade_industrial(sample_frame(clips["blades"], src_t), "mono_sepia", 1.58)
                frame = apply_transform(frame, 1.05 + lt * 0.14 + bp * 0.07, 0, 0, -2.2 + lt * 1.8)
                frame = (frame.astype(np.float32) * vig).astype(np.uint8)
                if t < 4.68:
                    ov = txt.get("ZERO OOM", "20B PLE OFFLOADED TO CPU RAM", 138)
                else:
                    ov = txt.get("ZERO ENOSPC", "35.5 GB SELECTIVE STAGING", 132)
                ov_scale = 1.0 + bp * 0.08
                radial = 0.14 + bp * 0.35
                shake = 4.0 + bp * 12.0

            elif t < DROP_T:
                # 5.42 - 6.615s: FINGER SLAMS ENTER KEY + BLINDING FLASH + VERTICAL DISTORTION WARP + "OBLITERATED" DROP!
                lt = t - 5.42
                p = lt / (DROP_T - 5.42)
                # Console clip hits key slam right around 2.1-3.1s!
                src_t = 1.65 + p * 1.75
                frame = grade_industrial(sample_frame(clips["console"], src_t), "mono_sepia", 1.68)
                frame = apply_transform(frame, 1.06 + (p ** 2.2) * 0.42, 0, 0, -3.5 * p)
                frame = (frame.astype(np.float32) * vig).astype(np.uint8)
                ov = txt.get("OBLITERATED", "", 158)
                ov_scale = 0.94 + (p ** 1.6) * 0.34
                warp_amt = max(0.0, (p - 0.18) / 0.82)
                radial = 0.25 + (p ** 1.8) * 0.85
                shake = 8.0 + p * 26.0
                inv_impact = 6.50 <= t < 6.555
                white_flash = 1.0 if t >= 6.555 else 0.0

            elif t < 8.00:
                # 6.615 - 8.00s: DROP BAR 1 — ELECTRIC PLASMA SURGING ACROSS BLACKWELL SILICON DIE @ HIGH SPEED!
                lt = t - 6.615
                src_t = 0.8 + lt * 3.4
                frame = grade_industrial(sample_frame(clips["silicon"], src_t), "mono_sepia", 1.62)
                frame = apply_transform(frame, 1.06 + dp * 0.16, 0, 0, (4.2 if int(t * 6) % 2 else -4.2) * dp)
                frame = (frame.astype(np.float32) * vig).astype(np.uint8)
                if t < 7.333:
                    ov = txt.get("G4 · H100 · A100 · L4", "96GB BLACKWELL TO 24GB L4", 118)
                else:
                    ov = txt.get("60s COLD BOOT", "PREBUILT CUDA llama-server", 132)
                ov_scale = 1.0 + dp * 0.11
                radial = 0.22 + dp * 0.95
                shake = 6.0 + dp * 26.0
                inv_impact = (6.615 <= t < 6.652) or (7.333 <= t < 7.365)
                white_flash = max(0.0, 1.0 - (t - 6.652) / 0.075) if 6.652 <= t < 6.727 else 0.0

            elif t < 9.333:
                # 8.00 - 9.333s: DROP BAR 2 — CRYOGENIC BLADES BLAST + HYPER-SPEED SERVER RACKS!
                lt = t - 8.00
                if t < 8.667:
                    frame = grade_industrial(sample_frame(clips["blades"], 3.8 + lt * 4.2), "mono_sepia", 1.66)
                    ov = txt.get("1M CONTEXT", "Q8_0 KV · FLASH ATTENTION · MTP", 142)
                else:
                    frame = grade_industrial(sample_frame(clips["racks"], 2.8 + (t - 8.667) * 5.2), "mono_sepia", 1.68)
                    ov = txt.get("llama.cpp + vLLM", "FULL BF16 + MULTIMODAL VISION", 122)
                frame = apply_transform(frame, 1.06 + dp * 0.17, 0, 0, (-4.5 if t < 8.667 else 4.5) * dp)
                frame = (frame.astype(np.float32) * vig).astype(np.uint8)
                ov_scale = 1.0 + dp * 0.11
                radial = 0.24 + dp * 0.95
                shake = 8.0 + dp * 26.0
                inv_impact = (8.00 <= t < 8.035) or (8.667 <= t < 8.702) or (9.00 <= t < 9.035)
                white_flash = max(0.0, 1.0 - (t - 8.035) / 0.07) if 8.035 <= t < 8.105 else 0.0

            elif t < 10.667:
                # 9.333 - 10.667s: DROP BAR 3 — HIGH-SPEED FIBER-OPTIC WARP CORE EXPLODING INTO PURE WHITE LIGHT!
                lt = t - 9.333
                src_t = 1.4 + lt * 4.5
                frame = grade_industrial(sample_frame(clips["fibers"], src_t), "mono_sepia", 1.65)
                frame = apply_transform(frame, 1.06 + dp * 0.18 + lt * 0.14, 0, 0, math.sin(lt * 10.0) * 3.5)
                frame = (frame.astype(np.float32) * vig).astype(np.uint8)
                if t < 10.00:
                    ov = txt.get("ONE ENDPOINT", "OPENAI + CLAUDE CODE /v1/messages", 136)
                else:
                    ov = txt.get("MULTI-GPU POOL", "MULTI-ACCOUNT AUTO FAILOVER", 128)
                ov_scale = 1.0 + dp * 0.11
                radial = 0.28 + dp * 0.95
                shake = 7.0 + dp * 24.0
                inv_impact = (9.333 <= t < 9.368) or (10.00 <= t < 10.035)
                white_flash = max(0.0, 1.0 - (t - 10.035) / 0.065) if 10.035 <= t < 10.10 else 0.0

            elif t < 12.00:
                # 10.667 - 12.00s: DROP BAR 4 — RAPID 0.333s BEAT-LOCKED MULTI-CLIP SMASH CUTS!
                sub_idx = int((t - 10.667) / 0.3333)
                sub_t = (t - 10.667) - sub_idx * 0.3333
                seq = [("console", 4.6), ("silicon", 5.2), ("racks", 5.4), ("blades", 4.9)]
                ckey, base_s = seq[sub_idx % len(seq)]
                frame = grade_industrial(sample_frame(clips[ckey], base_s + sub_t * 3.6), "mono_sepia", 1.72)
                frame = apply_transform(frame, 1.08 + dp * 0.19, 0, 0, (5.0 if sub_idx % 2 else -5.0) * dp)
                frame = (frame.astype(np.float32) * vig).astype(np.uint8)
                if t < 11.333:
                    ov = txt.get("1-CLICK COLAB", "OR HEADLESS CLI FLEET", 134)
                else:
                    ov = txt.get("CU ANTI-BURN", "AUTO IDLE STOP · ZERO WASTE", 134)
                ov_scale = 1.0 + dp * 0.12
                radial = 0.25 + dp * 0.98
                shake = 8.0 + dp * 28.0
                inv_impact = (10.667 <= t < 10.705) or (11.333 <= t < 11.370)
                white_flash = max(0.0, 1.0 - (t - 10.705) / 0.065) if 10.705 <= t < 10.77 else 0.0

            elif t < 13.333:
                # 12.00 - 13.333s: DROP BAR 5 — REAL MOVING TRI-PANEL HORIZONTAL SPLIT SCREEN (COOL STEEL MIDDLE STRIP!)
                lt = t - 12.00
                sh = H // 3
                f_top = grade_industrial(sample_frame(clips["racks"], 1.2 + lt * 3.8), "mono_sepia", 1.62)
                f_mid = grade_industrial(sample_frame(clips["silicon"], 2.0 + lt * 3.8), "steel_cool", 1.68)
                f_bot = grade_industrial(sample_frame(clips["fibers"], 3.0 + lt * 3.6), "stark_bw", 1.62)
                f_top = apply_transform(f_top, 1.12 + dp * 0.12, (lt - 0.65) * 140.0, 0, 0)
                f_mid = apply_transform(f_mid, 1.12 + dp * 0.14, -(lt - 0.65) * 160.0, 0, 0)
                f_bot = apply_transform(f_bot, 1.12 + dp * 0.12, (lt - 0.65) * 140.0, 0, 0)
                frame = np.empty((H, W, 3), dtype=np.uint8)
                frame[0:sh] = f_top[sh : 2 * sh]
                frame[sh : 2 * sh] = f_mid[sh : 2 * sh]
                frame[2 * sh : H] = f_bot[sh : 2 * sh]
                # Razor clean panel dividers
                frame[sh - 4 : sh + 4, :] = 0
                frame[sh - 1 : sh + 1, :] = 255
                frame[2 * sh - 4 : 2 * sh + 4, :] = 0
                frame[2 * sh - 1 : 2 * sh + 1, :] = 255
                ov = txt.get("OPEN SOURCE", "100% SELF-HOSTED · MIT", 148)
                ov_scale = 1.0 + dp * 0.10
                radial = 0.15 + dp * 0.65
                shake = 4.0 + dp * 16.0
                inv_impact = (12.00 <= t < 12.035) or (12.667 <= t < 12.70)

            elif t < 15.08:
                # 13.333 - 15.08s: STARK PURE-WHITE #FFFFFF B&W HARDWARE BLUEPRINT FREEZE FRAME (EXACT REF ENDING ENERGY!)
                lt = t - 13.333
                settle = 1.04 - 0.04 * (1.0 - math.exp(-lt * 6.0))
                frame = apply_transform(white_end_bg, settle, 0, 0, 0)
                ov = txt.get("QWEN4-35B COLAB HOSTER", "github.com/konradschrein-star/qwen-35b-hoster-on-colab-gpus", 94, dark_text=True)
                ov_scale = 1.0
                inv_impact = 13.333 <= t < 13.372
                white_flash = 1.0 if t >= 15.03 else 0.0

            else:
                # 15.08 - 15.956s: CRISP CUT TO PURE BLACK AS REVERB FADES OUT
                frame = np.zeros((H, W, 3), dtype=np.uint8)

            # Composite crisp borderless typography cleanly BEFORE radial/warp/impact so text reacts physically with the edit!
            if ov is not None:
                frame = alpha_blend_rgba(frame, ov, scale=ov_scale)

            # Damped directional camera shake
            if shake > 0.5:
                sx = (hash_f(f_idx * 17.0 + 1.0) - 0.5) * 2.0 * shake
                sy = (hash_f(f_idx * 31.0 + 2.0) - 0.5) * 2.0 * shake
                frame = apply_transform(frame, 1.03, sx, sy, 0.0)

            if warp_amt > 0.02:
                frame = apply_vertical_warp(frame, t, warp_amt)

            if radial > 0.05:
                frame = apply_radial_blur(frame, radial)

            if inv_impact:
                g = cv2.cvtColor(frame, cv2.COLOR_RGB2GRAY)
                _, bw = cv2.threshold(g, 118, 255, cv2.THRESH_BINARY_INV)
                frame = np.stack([bw, bw, bw], axis=2)

            if white_flash > 0.01:
                a = min(1.0, white_flash)
                frame = np.clip(frame.astype(np.float32) * (1.0 - a) + 255.0 * a, 0, 255).astype(np.uint8)

            proc.stdin.write(frame.tobytes())
            if f_idx > 0 and f_idx % 240 == 0:
                print(f"  Frame {f_idx}/{n_frames} ({100.0 * f_idx / n_frames:.0f}%) [{time.time() - t_wall0:.1f}s]", flush=True)
    finally:
        proc.stdin.close()
        rc = proc.wait()
        if rc != 0:
            raise RuntimeError(f"FFmpeg encode failed ({rc})")

    stats = normalize_lufs_and_mux(video_silent=tmp_vid, mix_stereo=mix, out_mp4=OUT_MP4, target_lufs=-12.5)
    tmp_vid.unlink(missing_ok=True)

    qc_jpg = QA_DIR / "qwen_35b_hard_edit_v2_qc.jpg"
    build_qc_sheet(OUT_MP4, qc_jpg)
    aud_mp3 = QA_DIR / "qwen_35b_hard_edit_v2_audition.mp3"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(OUT_MP4), "-vn", "-c:a", "libmp3lame", "-b:a", "192k", str(aud_mp3)], check=True)
    print(f"QWEN V2 DONE in {time.time() - t_wall0:.1f}s | {json.dumps({'stats': stats, 'qc': str(qc_jpg)}, indent=2)}", flush=True)


if __name__ == "__main__":
    main()
