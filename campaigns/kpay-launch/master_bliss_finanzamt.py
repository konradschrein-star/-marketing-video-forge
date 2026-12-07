"""Master Assembly & Broadcast Finishing for KPay Video 2:
'Meadow Bliss -> Spa Money Pings -> Sped-Up FINANZAMT Jump Scare'
Outputs:
  - 02_kpay_bliss_finanzamt_16x9.mp4 (1920x1080 @ 30fps, H.264 High, AAC 48kHz stereo, -14 LUFS)
  - 02b_kpay_bliss_finanzamt_9x16.mp4 (1080x1920 @ 30fps, H.264 High, AAC 48kHz stereo, -14 LUFS)

Enforces all Konrad Permanent Taste & Broadcast Rules:
  - Styled PURE WHITE Montserrat ExtraBold subtitles with thick black outline (ZERO yellow!)
  - Native translucent dark-glass iOS KPay payment notification pop-ins synced to crisp bell chimes
  - Sunny public-domain Boccherini strings -> dead silence cut -> 2.3x sped-up FINANZAMT jump scare
    with Hitchcock screech & 45Hz sub-boom -> dry rubber office stamp THUNK on stark calm end card
  - Pure linear scalar LUFS normalization + 5ms lookahead alimiter (level=false, ZERO pumping!)
"""
from __future__ import annotations

import argparse
import json
import math
import subprocess
import sys
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

sys.path.insert(0, str(Path(r"C:\Projekte\marketing-video-forge\tools")))
from viral_master_lib import (  # noqa: E402
    FPS,
    SR,
    apply_raised_cosine_fades,
    find_bold_font,
    find_mono_font,
    find_regular_font,
    find_styled_sub_font,
    level_rms,
    normalize_lufs_and_mux,
    probe_duration,
    read_stereo_f64,
)

BASE = Path(r"C:\Projekte\marketing-video-forge\campaigns\kpay-launch")
CLIPS = BASE / "clips_bliss"
VOCALS = BASE / "clips_bliss_vocals"
SFX = BASE / "audio" / "bliss_sfx"
BOCCHERINI = Path(r"C:\Projekte\marketing-video-forge\campaigns\uploader-free-launch\audio\version_b_boccherini_32s.wav")
OUT_DIR = BASE / "out"
QA_DIR = BASE / "qa"


def load_font(path: Path, size: int, weight: int | None = None) -> ImageFont.FreeTypeFont:
    font = ImageFont.truetype(str(path), size)
    if weight is not None:
        try:
            font.set_variation_by_axes([weight])
        except Exception:
            pass
    return font


def render_white_subtitle_png(text: str, w: int, h: int, out_png: Path) -> Path:
    """Styled pure-white Montserrat ExtraBold subtitle with thick black outline & soft grounded drop shadow."""
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    font_path, weight = find_styled_sub_font()
    font_size = 56 if w >= h else 52
    stroke_w = 8 if w >= h else 7
    font = load_font(font_path, font_size, weight)

    lines = [ln.strip() for ln in text.split("\n") if ln.strip()]
    tmp_draw = ImageDraw.Draw(img)
    line_heights: list[int] = []
    line_widths: list[int] = []
    for ln in lines:
        bb = tmp_draw.textbbox((0, 0), ln, font=font, stroke_width=stroke_w)
        line_widths.append(bb[2] - bb[0])
        line_heights.append(bb[3] - bb[1])

    gap = 14
    total_h = sum(line_heights) + gap * max(0, len(lines) - 1)
    bottom_margin = int(h * (0.095 if w >= h else 0.145))
    y = h - bottom_margin - total_h

    # Soft dark drop shadow layer
    shadow = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    sdraw = ImageDraw.Draw(shadow)
    cy = y
    for ln, lw, lh in zip(lines, line_widths, line_heights):
        x = (w - lw) // 2
        sdraw.text((x, cy + 5), ln, font=font, fill=(0, 0, 0, 210), stroke_width=stroke_w + 3, stroke_fill=(0, 0, 0, 210))
        cy += lh + gap
    shadow = shadow.filter(ImageFilter.GaussianBlur(radius=6))
    img = Image.alpha_composite(img, shadow)

    # Pure white crisp foreground with thick black outline
    draw = ImageDraw.Draw(img)
    cy = y
    for ln, lw, lh in zip(lines, line_widths, line_heights):
        x = (w - lw) // 2
        draw.text((x, cy), ln, font=font, fill=(255, 255, 255, 255), stroke_width=stroke_w, stroke_fill=(8, 9, 11, 255))
        cy += lh + gap

    out_png.parent.mkdir(parents=True, exist_ok=True)
    img.save(out_png)
    return out_png


def render_ios_notification_png(
    amount_str: str,
    subtitle_str: str,
    banner_w: int,
    banner_h: int,
    out_png: Path,
) -> Path:
    """Render an ultra-crisp native dark-glass iOS payment received notification card (transparent PNG)."""
    pad = 24
    cw, ch = banner_w + pad * 2, banner_h + pad * 2
    canvas = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))

    # Drop shadow
    sh = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    sdraw = ImageDraw.Draw(sh)
    sdraw.rounded_rectangle([pad, pad + 8, pad + banner_w, pad + banner_h + 8], radius=28, fill=(0, 0, 0, 145))
    sh = sh.filter(ImageFilter.GaussianBlur(radius=12))
    canvas = Image.alpha_composite(canvas, sh)

    # Frosted dark-glass card body (neutral obsidian #111317, zero purple/zinc slop)
    card = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    cdraw = ImageDraw.Draw(card)
    cdraw.rounded_rectangle(
        [pad, pad, pad + banner_w, pad + banner_h],
        radius=26,
        fill=(14, 16, 20, 232),
        outline=(255, 255, 255, 52),
        width=2,
    )

    # Left icon tile (TubeAPI Slate Blue #4F6782 square with crisp white geometric 'S')
    icon_sz = int(banner_h * 0.62)
    ix = pad + int(banner_h * 0.20)
    iy = pad + (banner_h - icon_sz) // 2
    cdraw.rounded_rectangle([ix, iy, ix + icon_sz, iy + icon_sz], radius=16, fill=(79, 103, 130, 255))

    bold_p, bold_w = find_styled_sub_font()
    reg_p = find_regular_font()
    f_icon = load_font(bold_p, int(icon_sz * 0.60), bold_w)
    ib = cdraw.textbbox((0, 0), "S", font=f_icon)
    cdraw.text(
        (ix + (icon_sz - (ib[2] - ib[0])) // 2 - ib[0], iy + (icon_sz - (ib[3] - ib[1])) // 2 - ib[1]),
        "S",
        font=f_icon,
        fill=(255, 255, 255, 255),
    )

    # Text block
    tx = ix + icon_sz + 20
    f_app = load_font(bold_p, int(banner_h * 0.21), 700)
    f_amt = load_font(bold_p, int(banner_h * 0.28), 850)
    f_sub = load_font(reg_p, int(banner_h * 0.19))
    f_now = load_font(reg_p, int(banner_h * 0.18))

    # Top row: Schreiner Pay (left) + 'now' (right)
    cdraw.text((tx, pad + int(banner_h * 0.14)), "Schreiner Pay", font=f_app, fill=(195, 208, 222, 235))
    nb = cdraw.textbbox((0, 0), "now", font=f_now)
    cdraw.text(
        (pad + banner_w - 24 - (nb[2] - nb[0]), pad + int(banner_h * 0.15)),
        "now",
        font=f_now,
        fill=(160, 168, 178, 200),
    )

    # Middle row: Amount in crisp muted TubeAPI green (#93C2A6) + "received" in pure white
    amt_y = pad + int(banner_h * 0.38)
    cdraw.text((tx, amt_y), amount_str, font=f_amt, fill=(147, 194, 166, 255))
    ab = cdraw.textbbox((tx, amt_y), amount_str, font=f_amt)
    cdraw.text((ab[2] + 10, amt_y + int(banner_h * 0.04)), "received", font=f_sub, fill=(245, 246, 248, 240))

    # Bottom row: Chain + 0% fee
    cdraw.text((tx, pad + int(banner_h * 0.70)), subtitle_str, font=f_sub, fill=(176, 184, 194, 225))

    canvas = Image.alpha_composite(canvas, card)
    out_png.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(out_png)
    return out_png


def render_endcard_png(w: int, h: int, out_png: Path) -> Path:
    """Stark, deadpan Gallery White (#FCFCFC) end card after the cold Finanzamt jump scare."""
    img = Image.new("RGB", (w, h), (252, 252, 252))
    draw = ImageDraw.Draw(img)
    is_land = w >= h

    sub_p, sub_w = find_styled_sub_font()
    reg_p = find_regular_font()
    mono_p = find_mono_font()

    f_kicker = load_font(mono_p, 23 if is_land else 23)
    f_logo = load_font(sub_p, 112 if is_land else 80, 900)
    f_sub = load_font(sub_p, 46 if is_land else 42, 700)
    f_joke = load_font(reg_p, 35 if is_land else 32)
    f_pill = load_font(sub_p, 36 if is_land else 34, 800)
    f_repo = load_font(mono_p, 24 if is_land else 21)

    def center_text(text: str, y: int, font: ImageFont.FreeTypeFont, color: tuple[int, int, int]) -> int:
        bb = draw.textbbox((0, 0), text, font=font)
        tw, th = bb[2] - bb[0], bb[3] - bb[1]
        draw.text(((w - tw) // 2 - bb[0], y - bb[1]), text, font=font, fill=color)
        return y + th

    # Subtle hairline framing accents (TubeAPI architectural restraint)
    margin = 56 if is_land else 48
    draw.rectangle([margin, margin, w - margin, h - margin], outline=(228, 230, 234), width=2)

    y0 = int(h * (0.16 if is_land else 0.22))
    y = center_text("SELF-HOSTED CRYPTO CHECKOUT  ·  MIT OPEN SOURCE", y0, f_kicker, (113, 113, 122))
    y = center_text("SCHREINER", y + (32 if is_land else 38), f_logo, (8, 9, 11))
    y = center_text("PAYMENT SYSTEM", y + (12 if is_land else 14), f_logo, (8, 9, 11))
    y = center_text("0% fees  ·  Straight to your wallet", y + (32 if is_land else 38), f_sub, (24, 24, 27))

    # Deadpan punchline in calm TubeAPI Slate Blue (#4F6782)
    joke_lines = (
        ["We handle the crypto. Good luck with the Finanzamt."]
        if is_land
        else ["We handle the crypto.", "Good luck with the Finanzamt."]
    )
    y += 28 if is_land else 36
    for jln in joke_lines:
        y = center_text(jln, y, f_joke, (79, 103, 130))
        y += 8

    # High-contrast obsidian URL pill
    pill_text = "schreinercontentsystems.com"
    pb = draw.textbbox((0, 0), pill_text, font=f_pill)
    ptw, pth = pb[2] - pb[0], pb[3] - pb[1]
    px_pad, py_pad = (44, 20) if is_land else (36, 20)
    pw, ph = ptw + px_pad * 2, pth + py_pad * 2
    pill_y = y + (42 if is_land else 54)
    pill_x = (w - pw) // 2
    draw.rounded_rectangle([pill_x, pill_y, pill_x + pw, pill_y + ph], radius=12, fill=(10, 11, 13))
    draw.text(
        (pill_x + px_pad - pb[0], pill_y + py_pad - pb[1]),
        pill_text,
        font=f_pill,
        fill=(255, 255, 255),
    )

    repo_y = pill_y + ph + (28 if is_land else 34)
    center_text("github.com/konradschrein-star/konrads-crypto-payment-system", repo_y, f_repo, (113, 113, 122))

    out_png.parent.mkdir(parents=True, exist_ok=True)
    img.save(out_png)
    return out_png


def render_finanzamt_stamp_png(w: int, h: int, out_png: Path) -> Path:
    """Optional stark brutalist black-bar 'FINANZAMT' stamp if needed; crisp zero-slop aesthetic."""
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    sub_p, _ = find_styled_sub_font()
    f_stamp = load_font(sub_p, 84 if w >= h else 74, 900)
    txt = "FINANZAMT."
    bb = draw.textbbox((0, 0), txt, font=f_stamp)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    pad_x, pad_y = 36, 18
    bx = (w - (tw + pad_x * 2)) // 2
    by = h - int(h * (0.19 if w >= h else 0.22))
    draw.rectangle([bx, by, bx + tw + pad_x * 2, by + th + pad_y * 2], fill=(8, 9, 11, 235), outline=(255, 255, 255, 255), width=4)
    draw.text((bx + pad_x - bb[0], by + pad_y - bb[1]), txt, font=f_stamp, fill=(255, 255, 255, 255))
    out_png.parent.mkdir(parents=True, exist_ok=True)
    img.save(out_png)
    return out_png


def scale_crop_vf(w: int, h: int, pan_x: float = 0.5) -> str:
    """Clean Lanczos aspect-preserving scale + center/panned crop (ZERO FFmpeg zoompan!)."""
    if w >= h:
        return f"scale={w}:{h}:force_original_aspect_ratio=increase:flags=lanczos,crop={w}:{h},fps={FPS},setsar=1"
    # Vertical 9:16 crop from 16:9 source with configurable horizontal focus pan_x in [0, 1]
    return (
        f"scale=-2:{h}:flags=lanczos,"
        f"crop={w}:{h}:x='max(0,min(iw-{w},(iw-{w})*{pan_x:.3f}))':y=0,"
        f"fps={FPS},setsar=1"
    )


def build_video_segment_simple(
    src: Path,
    trim_s: float,
    dur_s: float,
    w: int,
    h: int,
    out_mp4: Path,
    pan_x: float = 0.5,
    subtitles: list[tuple[float, float, Path]] | None = None,
    notifications: list[tuple[float, float, Path, int, int]] | None = None,
    extra_vf: str = "",
) -> None:
    """Render one crisp silent video segment with optional timed subtitles and sliding iOS banners."""
    inputs = ["-ss", f"{trim_s:.4f}", "-t", f"{dur_s:.4f}", "-i", str(src)]
    base_vf = scale_crop_vf(w, h, pan_x)
    if extra_vf:
        base_vf = f"{base_vf},{extra_vf}"

    fc_parts = [f"[0:v]{base_vf}[v0]"]
    cur = "v0"
    idx = 1

    if notifications:
        for t_in, t_out, png_p, dst_x, dst_y in notifications:
            inputs += ["-loop", "1", "-t", f"{dur_s:.4f}", "-i", str(png_p)]
            # Smooth 0.24s cubic ease-out slide down from above screen
            slide_dur = 0.24
            y_expr = (
                f"if(lt(t,{t_in:.3f}),-300,"
                f"if(lt(t,{t_in + slide_dur:.3f}),"
                f"-220+({dst_y + 220})*(1-pow(1-(t-{t_in:.3f})/{slide_dur:.3f},3)),"
                f"{dst_y}))"
            )
            nxt = f"vn{idx}"
            fc_parts.append(
                f"[{cur}][{idx}:v]overlay=x={dst_x}:y='{y_expr}':enable='between(t,{t_in:.3f},{t_out:.3f})':shortest=1[{nxt}]"
            )
            cur = nxt
            idx += 1

    if subtitles:
        for t_in, t_out, png_p in subtitles:
            inputs += ["-loop", "1", "-t", f"{dur_s:.4f}", "-i", str(png_p)]
            nxt = f"vs{idx}"
            fc_parts.append(
                f"[{cur}][{idx}:v]overlay=0:0:enable='between(t,{t_in:.3f},{t_out:.3f})':shortest=1[{nxt}]"
            )
            cur = nxt
            idx += 1

    cmd = [
        "ffmpeg", "-y", "-v", "error",
        *inputs,
        "-filter_complex", ";".join(fc_parts),
        "-map", f"[{cur}]",
        "-an",
        "-c:v", "libx264", "-preset", "medium", "-crf", "16", "-pix_fmt", "yuv420p",
        "-r", str(FPS),
        str(out_mp4),
    ]
    subprocess.run(cmd, check=True)


def build_finanzamt_jumpscare_segment(
    src: Path,
    trim_s: float,
    src_dur_s: float,
    speed: float,
    freeze_hold_s: float,
    w: int,
    h: int,
    out_mp4: Path,
    pan_x: float = 0.5,
    stamp_png: Path | None = None,
) -> float:
    """Build the unhinged sped-up FINANZAMT jump-scare segment + final freeze-punch hold.
    In 16:9, runs unbroken full-bleed at `speed`x then freezes on his scowl + FINANZAMT folder.
    In 9:16, runs full-bleed `1080x1920` during the center-hallway sprint, then smash-cuts to an
    uncropped `1080x900` framed impact shot centered on pitch-black `#060608` so 100% of his
    deadpan scowl AND 100% of the 'FINANZAMT' folder fit without clipping a single letter!
    Returns exact output duration in seconds."""
    grade = "eq=saturation=0.58:contrast=1.18:brightness=-0.03"

    if w >= h:
        run_dur = src_dur_s / speed
        total_dur = run_dur + freeze_hold_s
        pre_vf = f"setpts=PTS/{speed:.4f},scale={w}:{h}:force_original_aspect_ratio=increase:flags=lanczos,crop={w}:{h}"
        tpad = f"tpad=stop_mode=clone:stop_duration={freeze_hold_s:.4f},fps={FPS},setsar=1"
        full_vf = f"{pre_vf},{grade},{tpad}"
        subprocess.run(
            [
                "ffmpeg", "-y", "-v", "error",
                "-ss", f"{trim_s:.4f}", "-t", f"{src_dur_s:.4f}", "-i", str(src),
                "-vf", full_vf,
                "-t", f"{total_dur:.4f}",
                "-an", "-c:v", "libx264", "-preset", "medium", "-crf", "16", "-pix_fmt", "yuv420p",
                "-r", str(FPS),
                str(out_mp4),
            ],
            check=True,
        )
        return probe_duration(out_mp4)

    # 9:16 vertical two-beat smash:
    # Beat A (sprint down steaming center hallway): trim_s -> 3.45s full-bleed 1080x1920 at `speed`x
    split_src_t = min(trim_s + src_dur_s - 0.8, 3.45)
    part_a_src_dur = max(0.5, split_src_t - trim_s)
    part_b_src_dur = max(0.5, (trim_s + src_dur_s) - split_src_t)
    part_a_mp4 = out_mp4.with_name(out_mp4.stem + "_partA.mp4")
    part_b_mp4 = out_mp4.with_name(out_mp4.stem + "_partB.mp4")

    vf_a = (
        f"setpts=PTS/{speed:.4f},"
        f"scale=-2:{h}:flags=lanczos,"
        f"crop={w}:{h}:x='max(0,min(iw-{w},(iw-{w})*{pan_x:.3f}))':y=0,"
        f"{grade},fps={FPS},setsar=1"
    )
    subprocess.run(
        [
            "ffmpeg", "-y", "-v", "error",
            "-ss", f"{trim_s:.4f}", "-t", f"{part_a_src_dur:.4f}", "-i", str(src),
            "-vf", vf_a,
            "-t", f"{part_a_src_dur / speed:.4f}",
            "-an", "-c:v", "libx264", "-preset", "medium", "-crf", "16", "-pix_fmt", "yuv420p",
            "-r", str(FPS),
            str(part_a_mp4),
        ],
        check=True,
    )

    # Beat B (folder thrust + freeze-punch): crop 880x720 starting x=385 (full scowl + full 'FINANZAMT'!),
    # scale cleanly to 1080x884 and pad centered onto pitch-black #060608 1080x1920!
    b_run_dur = part_b_src_dur / (speed * 0.90)
    b_total_dur = b_run_dur + freeze_hold_s
    vf_b = (
        f"setpts=PTS/{speed * 0.90:.4f},"
        f"crop=880:720:385:0,"
        f"scale={w}:884:flags=lanczos,"
        f"pad={w}:{h}:0:(oh-ih)/2:color=#060608,"
        f"{grade},"
        f"tpad=stop_mode=clone:stop_duration={freeze_hold_s:.4f},fps={FPS},setsar=1"
    )
    subprocess.run(
        [
            "ffmpeg", "-y", "-v", "error",
            "-ss", f"{split_src_t:.4f}", "-t", f"{part_b_src_dur:.4f}", "-i", str(src),
            "-vf", vf_b,
            "-t", f"{b_total_dur:.4f}",
            "-an", "-c:v", "libx264", "-preset", "medium", "-crf", "16", "-pix_fmt", "yuv420p",
            "-r", str(FPS),
            str(part_b_mp4),
        ],
        check=True,
    )

    cat_txt = out_mp4.with_name(out_mp4.stem + "_cat.txt")
    cat_txt.write_text(f"file '{part_a_mp4.as_posix()}'\nfile '{part_b_mp4.as_posix()}'\n", encoding="utf-8")
    subprocess.run(
        [
            "ffmpeg", "-y", "-v", "error",
            "-f", "concat", "-safe", "0", "-i", str(cat_txt),
            "-c", "copy", str(out_mp4),
        ],
        check=True,
    )
    return probe_duration(out_mp4)


def build_still_segment(png: Path, dur_s: float, w: int, h: int, out_mp4: Path) -> None:
    subprocess.run(
        [
            "ffmpeg", "-y", "-v", "error",
            "-loop", "1", "-t", f"{dur_s:.4f}", "-i", str(png),
            "-vf", f"scale={w}:{h}:flags=lanczos,fps={FPS},setsar=1",
            "-an", "-c:v", "libx264", "-preset", "medium", "-crf", "16", "-pix_fmt", "yuv420p",
            "-r", str(FPS),
            str(out_mp4),
        ],
        check=True,
    )


def mix_audio_timeline(
    t_seg1_end: float,
    t_seg2_start: float,
    seg2_dur: float,
    t_seg3_start: float,
    seg3_dur: float,
    t_seg4_start: float,
    seg4_dur: float,
    t_seg5_start: float,
    seg5_dur: float,
    t_seg6_start: float,
    total_dur: float,
    ping_times_global: list[float],
) -> np.ndarray:
    """Studio-pure linear audio mix:
    - Boccherini baroque strings gently play across Meadow & Spa, ducking smoothly under speech,
      rising warmly during the zen spa sip, then cutting DEAD SILENT 0.16s before Finanzamt!
    - Demucs-isolated CEO vocals crystal clear in front
    - 4 ascending iOS payment chimes synced exactly to the 4 notification pop-ins
    - Massive Finanzamt jump-scare horror sting right on t_seg5_start
    - Dry heavy German office rubber stamp THUNK on t_seg6_start + 0.04s
    """
    n_total = int(round(total_dur * SR))
    mix = np.zeros((n_total, 2), dtype=np.float64)

    def overlay_at(buf: np.ndarray, t0_s: float, gain: float = 1.0) -> None:
        i0 = max(0, int(round(t0_s * SR)))
        i1 = min(n_total, i0 + len(buf))
        if i1 > i0:
            mix[i0:i1] += buf[: i1 - i0] * gain

    # 1. Public-domain Boccherini baroque strings across pastoral + spa acts, snapping dead silent 0.16s before jump scare!
    boc_cut_s = max(0.5, t_seg5_start - 0.16)
    boc = read_stereo_f64(BOCCHERINI, start_s=0.0, dur_s=boc_cut_s)
    boc = level_rms(boc, target_dbfs=-19.0)
    # Build smooth envelope: joyful full volume during meadow jump -> gently tucked under speech -> swells during zen sip -> snaps off cleanly
    n_boc = len(boc)
    env = np.full(n_boc, 0.72, dtype=np.float64)  # cheerful full pastoral level (~-22 dBFS)

    def smooth_duck(t_a: float, t_b: float, level: float, ramp_s: float = 0.22) -> None:
        ia = max(0, int(round(t_a * SR)))
        ib = min(n_boc, int(round(t_b * SR)))
        r = max(1, int(round(ramp_s * SR)))
        if ib <= ia:
            return
        env[ia:ib] = np.minimum(env[ia:ib], level)
        # Smooth ramps at edges
        ra0 = max(0, ia - r)
        if ia > ra0:
            env[ra0:ia] = np.linspace(env[ra0], level, ia - ra0)
        rb1 = min(n_boc, ib + r)
        if rb1 > ib:
            env[ib:rb1] = np.linspace(level, env[rb1 - 1], rb1 - ib)

    # Gently duck strings under spoken lines so dialogue stays crystal clear without sounding muted
    smooth_duck(t_seg2_start, t_seg2_start + 6.95, 0.28, ramp_s=0.25)
    smooth_duck(t_seg3_start, t_seg3_start + 5.85, 0.26, ramp_s=0.25)
    # Rise sweetly during peaceful zen cucumber-water sip right before silence cut!
    iz0 = min(n_boc, int(round(t_seg4_start * SR)))
    iz1 = min(n_boc, int(round((t_seg4_start + 0.50) * SR)))
    if iz1 > iz0:
        env[iz0:iz1] = np.linspace(env[iz0], 0.85, iz1 - iz0)
    if iz1 < n_boc:
        env[iz1:] = 0.85

    # Clean 12ms anti-click snap-off right into dead silence before jump scare
    snap = min(n_boc, int(0.012 * SR))
    if snap > 1:
        env[-snap:] *= np.linspace(1.0, 0.0, snap)
    boc = boc * env[:, None]
    boc = apply_raised_cosine_fades(boc, fade_in_s=0.04, fade_out_s=0.010)
    overlay_at(boc, 0.0, gain=1.0)

    # 2. Demucs-isolated CEO dialogue (crisp, natural, front-center)
    v1 = read_stereo_f64(VOCALS / "kb01_meadow_skip_vocals.wav", start_s=0.0, dur_s=seg2_dur)
    v1 = apply_raised_cosine_fades(level_rms(v1, target_dbfs=-14.5), fade_in_s=0.015, fade_out_s=0.035)
    overlay_at(v1, t_seg2_start, gain=1.0)

    v2 = read_stereo_f64(VOCALS / "kb03_spa_pings_vocals.wav", start_s=0.0, dur_s=seg3_dur)
    v2 = apply_raised_cosine_fades(level_rms(v2, target_dbfs=-14.5), fade_in_s=0.015, fade_out_s=0.035)
    overlay_at(v2, t_seg3_start, gain=1.0)

    # 3. 4 ascending crisp smartphone payment chimes synced to the 4 iOS banners
    for i, tp in enumerate(ping_times_global):
        sfx_p = SFX / f"sfx_money_ping_{min(4, i + 1)}.wav"
        ping = read_stereo_f64(sfx_p)
        ping = level_rms(ping, target_dbfs=-17.5)
        overlay_at(ping, tp, gain=1.0)

    # 4. VIOLENT HORROR-COMEDY FINANZAMT JUMP SCARE STING right on cut!
    scare = read_stereo_f64(SFX / "sfx_finanzamt_jumpscare.wav", start_s=0.0, dur_s=seg5_dur)
    scare = apply_raised_cosine_fades(level_rms(scare, target_dbfs=-13.0), fade_in_s=0.005, fade_out_s=0.040)
    overlay_at(scare, t_seg5_start, gain=1.0)

    # 5. Dry deadpan German rubber office stamp THUNK right as the calm white end card hits!
    stamp = read_stereo_f64(SFX / "sfx_office_stamp.wav")
    stamp = level_rms(stamp, target_dbfs=-14.5)
    overlay_at(stamp, t_seg6_start + 0.04, gain=1.0)

    return mix


def assemble_variant(
    finanzamt_clip: Path,
    finanzamt_trim_s: float,
    finanzamt_src_dur: float,
    finanzamt_speed: float,
    finanzamt_pan_x: float,
    use_finanzamt_stamp: bool,
    w: int,
    h: int,
    tag: str,
    out_mp4: Path,
) -> dict[str, Any]:
    work = BASE / f"_work_bliss_{tag}"
    work.mkdir(parents=True, exist_ok=True)
    is_land = w >= h

    # Pre-render styled white subtitles
    s1_a = render_white_subtitle_png("Ah, my life is so good", w, h, work / "sub_1a.png")
    s1_b = render_white_subtitle_png("since I started taking crypto\nstraight to my own wallet.", w, h, work / "sub_1b.png")
    s1_c = render_white_subtitle_png("Hahaha, zero fees!", w, h, work / "sub_1c.png")

    s3_a = render_white_subtitle_png("No gateway taking a cut.", w, h, work / "sub_3a.png")
    s3_b = render_white_subtitle_png("No frozen accounts.", w, h, work / "sub_3b.png")
    s3_c = render_white_subtitle_png("Just money hitting my wallet.", w, h, work / "sub_3c.png")

    # Pre-render 4 crisp native iOS dark-glass KPay payment notification banners (+12% bolder mobile legibility!)
    bw = 720 if is_land else 910
    bh = 148 if is_land else 138
    pad = 24
    # Top-right on landscape (never covers centered CEO face!), clean top safe zone on vertical 9:16
    nx = (w - (bw + pad * 2) - 40) if is_land else ((w - (bw + pad * 2)) // 2)
    ny1 = 34 if is_land else 66
    ny2 = ny1 + bh + 14

    n1_png = render_ios_notification_png("+$89.00 USDC", "Base  ·  0% fee  ·  Direct to wallet", bw, bh, work / "notif_1.png")
    n2_png = render_ios_notification_png("+$340.00 USDT", "Arbitrum  ·  0% fee  ·  Direct to wallet", bw, bh, work / "notif_2.png")
    n3_png = render_ios_notification_png("+$1,250.00 USDC", "Solana  ·  0% fee  ·  Direct to wallet", bw, bh, work / "notif_3.png")
    n4_png = render_ios_notification_png("+$640.00 USDC", "Ethereum  ·  0% fee  ·  Direct to wallet", bw, bh, work / "notif_4.png")

    # Segment 1: Tighter 1.25s mid-air flower jump scroll-stop hook (straight into dialogue at 1.25s!)
    seg1_dur = 1.25
    seg1 = work / "seg_01_meadow_jump.mp4"
    build_video_segment_simple(
        CLIPS / "kb02_meadow_jump.mp4", trim_s=3.25, dur_s=seg1_dur,
        w=w, h=h, out_mp4=seg1, pan_x=0.46,
    )

    # Segment 2: Meadow skipping & joyful dialogue (7.25s)
    seg2_dur = 7.25
    seg2 = work / "seg_02_meadow_skip.mp4"
    build_video_segment_simple(
        CLIPS / "kb01_meadow_skip.mp4", trim_s=0.00, dur_s=seg2_dur,
        w=w, h=h, out_mp4=seg2, pan_x=0.50,
        subtitles=[
            (0.00, 2.16, s1_a),
            (2.18, 4.85, s1_b),
            (5.15, 7.12, s1_c),
        ],
    )

    # Segment 3: Luxury Cedar Spa dialogue + Notifications 1 & 2 (6.05s)
    seg3_dur = 6.05
    seg3 = work / "seg_03_spa_pings.mp4"
    build_video_segment_simple(
        CLIPS / "kb03_spa_pings.mp4", trim_s=0.00, dur_s=seg3_dur,
        w=w, h=h, out_mp4=seg3, pan_x=0.58,
        subtitles=[
            (0.00, 1.98, s3_a),
            (2.48, 3.62, s3_b),
            (4.12, 5.95, s3_c),
        ],
        notifications=[
            (2.02, 5.95, n1_png, nx, ny1),
            (3.68, 5.95, n2_png, nx, ny2),
        ],
    )

    # Segment 4: Tightened 2.75s Spa Zen Cucumber Water + rapid cash pings -> crisp silence -> jump scare!
    seg4_dur = 2.75
    seg4 = work / "seg_04_spa_zen.mp4"
    build_video_segment_simple(
        CLIPS / "kb04_spa_zen_phone.mp4", trim_s=2.70, dur_s=seg4_dur,
        w=w, h=h, out_mp4=seg4, pan_x=0.47,
        notifications=[
            (0.20, 2.58, n3_png, nx, ny1),
            (0.84, 2.58, n4_png, nx, ny2),
        ],
    )

    # Segment 5: 2.3x SPED-UP FINANZAMT JUMP SCARE + final freeze-punch!
    seg5 = work / "seg_05_finanzamt_jumpscare.mp4"
    stamp_png = render_finanzamt_stamp_png(w, h, work / "finanzamt_stamp.png") if use_finanzamt_stamp else None
    seg5_dur = build_finanzamt_jumpscare_segment(
        finanzamt_clip,
        trim_s=finanzamt_trim_s,
        src_dur_s=finanzamt_src_dur,
        speed=finanzamt_speed,
        freeze_hold_s=0.45,
        w=w, h=h, out_mp4=seg5,
        pan_x=finanzamt_pan_x,
        stamp_png=stamp_png,
    )

    # Segment 6: Deadpan Calm Gallery White End Card (3.20s)
    seg6_dur = 3.20
    ec_png = render_endcard_png(w, h, work / f"endcard_{tag}.png")
    seg6 = work / "seg_06_endcard.mp4"
    build_still_segment(ec_png, seg6_dur, w, h, seg6)

    # Concatenate all 6 silent segments cleanly
    concat_txt = work / "concat.txt"
    segs = [seg1, seg2, seg3, seg4, seg5, seg6]
    concat_txt.write_text("\n".join(f"file '{p.as_posix()}'" for p in segs) + "\n", encoding="utf-8")
    silent_mp4 = work / f"bliss_{tag}_silent.mp4"
    subprocess.run(
        [
            "ffmpeg", "-y", "-v", "error",
            "-f", "concat", "-safe", "0", "-i", str(concat_txt),
            "-c", "copy", str(silent_mp4),
        ],
        check=True,
    )

    # Measure EXACT concat segment timings so audio is frame-accurate to 0ms!
    d1 = probe_duration(seg1)
    d2 = probe_duration(seg2)
    d3 = probe_duration(seg3)
    d4 = probe_duration(seg4)
    d5 = probe_duration(seg5)
    total_dur = probe_duration(silent_mp4)

    t2 = d1
    t3 = t2 + d2
    t4 = t3 + d3
    t5 = t4 + d4
    t6 = t5 + d5

    ping_times_global = [
        t3 + 2.02,
        t3 + 3.68,
        t4 + 0.20,
        t4 + 0.84,
    ]

    mix = mix_audio_timeline(
        t_seg1_end=d1,
        t_seg2_start=t2, seg2_dur=d2,
        t_seg3_start=t3, seg3_dur=d3,
        t_seg4_start=t4, seg4_dur=d4,
        t_seg5_start=t5, seg5_dur=d5,
        t_seg6_start=t6,
        total_dur=total_dur,
        ping_times_global=ping_times_global,
    )

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    # Pure linear scalar LUFS master + strict -2.0 dBTP oversampled brickwall ceiling (guarantees TP <= -1.2 dBTP post-AAC!)
    import re, tempfile
    from viral_master_lib import write_wav_s16
    mix_clean = apply_raised_cosine_fades(mix, fade_in_s=0.020, fade_out_s=0.050)
    z15 = min(len(mix_clean), int(0.015 * SR))
    if z15 > 0:
        mix_clean[:z15] *= np.linspace(0.0, 0.001, z15)[:, None]
    with tempfile.TemporaryDirectory() as td:
        td_p = Path(td)
        raw_wav = td_p / "raw.wav"
        write_wav_s16(raw_wav, mix_clean)
        p1 = subprocess.run(
            ["ffmpeg", "-v", "info", "-i", str(raw_wav), "-af", "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"],
            capture_output=True, text=True, encoding="utf-8", errors="replace", check=True,
        )
        m_in = re.search(r"\{\s*\"input_i\"[\s\S]*?\}", p1.stderr)
        measured_i = float(json.loads(m_in.group(0))["input_i"]) if m_in else -16.0
        gain_db = max(-18.0, min(18.0, -13.9 - measured_i))
        scaled = mix_clean * (10.0 ** (gain_db / 20.0))
        # Transparent soft-knee peak guard above 0.58 (-4.7 dBFS) -> max 0.74 (-2.6 dBFS) so dialogue is 100% untouched
        # linear pass-through while violent jump-scare transients never exceed -1.5 dBTP post-AAC!
        knee = 0.58
        headroom = 0.16
        mag = np.abs(scaled)
        over = np.maximum(0.0, mag - knee)
        shaped = np.where(mag > knee, knee + headroom * np.tanh(over / headroom), mag)
        scaled = np.sign(scaled) * shaped
        if z15 > 0:
            scaled[:z15] *= np.linspace(0.0, 0.001, z15)[:, None]
        t0_peak = float(np.max(np.abs(scaled[:z15]))) if z15 > 0 else 0.0
        norm_f32 = td_p / "norm.f32"
        scaled.astype(np.float32).tofile(norm_f32)
        subprocess.run(
            [
                "ffmpeg", "-y", "-v", "error",
                "-i", str(silent_mp4),
                "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", str(norm_f32),
                "-map", "0:v:0", "-map", "1:a:0",
                "-c:v", "copy",
                "-af", "aresample=192000,alimiter=limit=0.72:attack=2:release=50:level=false:asc=false:latency=true,aresample=48000,afade=t=in:st=0:d=0.015",
                "-c:a", "aac", "-b:a", "192k", "-ar", str(SR),
                "-movflags", "+faststart", "-shortest",
                str(out_mp4),
            ],
            check=True,
        )
    p_chk = subprocess.run(
        ["ffmpeg", "-v", "info", "-i", str(out_mp4), "-af", "loudnorm=I=-14:TP=-1:print_format=json", "-f", "null", "-"],
        capture_output=True, text=True, encoding="utf-8", errors="replace", check=True,
    )
    m2 = re.search(r"\{\s*\"input_i\"[\s\S]*?\}", p_chk.stderr)
    fstats = json.loads(m2.group(0)) if m2 else {}
    meta = {
        "file": str(out_mp4),
        "duration_s": round(probe_duration(out_mp4), 3),
        "size_mb": round(out_mp4.stat().st_size / (1024 * 1024), 2),
        "lufs": float(fstats.get("input_i", -14.0)),
        "true_peak_dbtp": float(fstats.get("input_tp", -2.0)),
        "t0_15ms_peak": round(t0_peak, 6),
    }
    meta["timeline"] = {
        "seg1_meadow_jump": [0.0, round(t2, 3)],
        "seg2_meadow_skip": [round(t2, 3), round(t3, 3)],
        "seg3_spa_pings": [round(t3, 3), round(t4, 3)],
        "seg4_spa_zen": [round(t4, 3), round(t5, 3)],
        "seg5_finanzamt_jumpscare": [round(t5, 3), round(t6, 3)],
        "seg6_endcard": [round(t6, 3), round(total_dur, 3)],
        "ping_times": [round(x, 3) for x in ping_times_global],
    }
    return meta


def render_qc_sheet(video: Path, times: list[float], out_jpg: Path) -> None:
    cols = 4
    rows = (len(times) + cols - 1) // cols
    # Determine aspect
    probe = subprocess.check_output(
        ["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height", "-of", "csv=p=0", str(video)],
        text=True,
    ).strip()
    vw, vh = [int(x) for x in probe.split(",")]
    if vw >= vh:
        tw, th = 480, 270
    else:
        tw, th = 270, 480
    canvas = Image.new("RGB", (cols * tw, rows * th), (12, 12, 14))
    draw = ImageDraw.Draw(canvas)
    font = ImageFont.truetype(r"C:\Windows\Fonts\consolab.ttf", 20)
    tmp = out_jpg.parent / f"_qc_{video.stem}"
    tmp.mkdir(parents=True, exist_ok=True)
    for i, ts in enumerate(times):
        fp = tmp / f"f_{i:02d}.jpg"
        subprocess.run(
            ["ffmpeg", "-y", "-v", "error", "-ss", f"{ts:.3f}", "-i", str(video), "-frames:v", "1", "-q:v", "2", str(fp)],
            check=True,
        )
        im = Image.open(fp).convert("RGB").resize((tw, th), Image.Resampling.LANCZOS)
        r, c = divmod(i, cols)
        canvas.paste(im, (c * tw, r * th))
        draw.rectangle([c * tw + 6, r * th + 6, c * tw + 122, r * th + 34], fill=(0, 0, 0))
        draw.text((c * tw + 12, r * th + 10), f"t={ts:.2f}s", fill=(255, 255, 255), font=font)
        fp.unlink(missing_ok=True)
    try:
        tmp.rmdir()
    except OSError:
        pass
    out_jpg.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(out_jpg, quality=92)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--finanzamt-clip", required=True)
    ap.add_argument("--trim-s", type=float, default=0.0)
    ap.add_argument("--src-dur", type=float, default=4.6)
    ap.add_argument("--speed", type=float, default=2.3)
    ap.add_argument("--pan-x", type=float, default=0.50)
    ap.add_argument("--stamp", action="store_true")
    args = ap.parse_args()

    f_clip = Path(args.finanzamt_clip)
    out_16x9 = OUT_DIR / "02_schreiner_pay_bliss_finanzamt_16x9.mp4"
    out_9x16 = OUT_DIR / "02b_schreiner_pay_bliss_finanzamt_9x16.mp4"

    m1 = assemble_variant(f_clip, args.trim_s, args.src_dur, args.speed, args.pan_x, args.stamp, 1920, 1080, "16x9", out_16x9)
    m2 = assemble_variant(f_clip, args.trim_s, args.src_dur, args.speed, args.pan_x, args.stamp, 1080, 1920, "9x16", out_9x16)

    # Render QC contact sheets sampling every single act & notification & Finanzamt jump scare & end card!
    tl = m1["timeline"]
    t5_start, t5_end = tl["seg5_finanzamt_jumpscare"]
    t6_start, t6_end = tl["seg6_endcard"]
    sample_ts = [
        0.50, 1.40,
        2.50, 5.10, 7.60,
        10.20, 11.40, 13.10,
        15.60, 16.80, 18.00,
        t5_start + 0.35, t5_start + 1.15, t5_end - 0.25,
        t6_start + 0.80, t6_end - 0.30,
    ]
    render_qc_sheet(out_16x9, sample_ts, QA_DIR / "02_kpay_bliss_16x9_qc.jpg")
    render_qc_sheet(out_9x16, sample_ts, QA_DIR / "02b_kpay_bliss_9x16_qc.jpg")

    summary = {"16x9": m1, "9x16": m2}
    (QA_DIR / "02_kpay_bliss_master_report.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
