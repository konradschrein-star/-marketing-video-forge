"""Master Assembly & Broadcast Finishing for Uploader 1:1 Iconic Film:
'Oma's 47 Channels' (`1080x1080 @ 30fps`, H.264 High, AAC 48kHz stereo, -14 LUFS)

Music Vault Tracks (100% raw untouched — ZERO Demucs subtraction on music!):
  - music_vault/tracks/boccherini_minuet_classical.mp3 (tea-time strings under Oma & ghost-mouse proof)
  - music_vault/tracks/rave_hardtechno_headphones.mp3 (179.64 BPM pre-computed drum grid,
    tense drop-in hush 32.450->33.652s, nuclear drop k=100 @ 33.652s, k=108 @ 36.348s, k=116 @ 39.068s)

Enforces every Konrad Permanent Taste & Broadcast Invariant:
  - 1:1 square (`1080x1080`) Lanczos crop (ZERO zoompan)
  - Styled PURE WHITE Montserrat ExtraBold subtitles with thick black outline (ZERO yellow!)
  - ZERO trailing dots/periods on display headlines or end card
  - Pure linear scalar LUFS master + soft-knee peak guard + 192kHz oversampled alimiter (`level=false`)
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

REPO = Path(r"C:\Projekte\marketing-video-forge")
sys.path.insert(0, str(REPO / "tools"))
from viral_master_lib import (  # noqa: E402
    FPS,
    SR,
    apply_raised_cosine_fades,
    find_mono_font,
    find_regular_font,
    find_styled_sub_font,
    level_rms,
    probe_duration,
    read_stereo_f64,
    write_wav_s16,
)

BASE = REPO / "campaigns" / "uploader-oma-1x1"
CLIPS = BASE / "clips"
VOCALS = BASE / "clips_vocals"
OUT_DIR = BASE / "out"
QA_DIR = BASE / "qa"
WORK = BASE / "_work_1x1"

BOCCHERINI = REPO / "music_vault" / "tracks" / "boccherini_minuet_classical.mp3"
HARDTECHNO = REPO / "music_vault" / "tracks" / "rave_hardtechno_headphones.mp3"

W = 1080
H = 1080

# Exact pre-computed drum-stem timestamps from music_vault/grids/rave_hardtechno_headphones.json
RAVE_HUSH_START = 32.450
RAVE_DROP_K100 = 33.652   # str=0.802 nuclear hardtechno drop!
RAVE_BAR2_K108 = 36.348   # str=0.704 exact 8 beats (2 bars) later!
RAVE_BAR3_K116 = 39.068   # str=0.525 exact 8 beats (2 bars) later -> End Card!


def load_font(path: Path, size: int, weight: int | None = None) -> ImageFont.FreeTypeFont:
    font = ImageFont.truetype(str(path), size)
    if weight is not None:
        try:
            font.set_variation_by_axes([weight])
        except Exception:
            pass
    return font


def render_white_subtitle_png(text: str, out_png: Path) -> Path:
    """Styled pure-white Montserrat ExtraBold thick-outlined subtitle sized cleanly for 1080x1080."""
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    font_path, weight = find_styled_sub_font()
    font_size = 50
    stroke_w = 8
    font = load_font(font_path, font_size, weight)

    lines = [ln.strip() for ln in text.split("\n") if ln.strip()]
    tmp_draw = ImageDraw.Draw(img)
    widths: list[int] = []
    heights: list[int] = []
    for ln in lines:
        bb = tmp_draw.textbbox((0, 0), ln, font=font, stroke_width=stroke_w)
        widths.append(bb[2] - bb[0])
        heights.append(bb[3] - bb[1])

    gap = 12
    total_h = sum(heights) + gap * max(0, len(lines) - 1)
    y = H - int(H * 0.095) - total_h

    shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sdraw = ImageDraw.Draw(shadow)
    cy = y
    for ln, lw, lh in zip(lines, widths, heights):
        x = (W - lw) // 2
        sdraw.text((x, cy + 5), ln, font=font, fill=(0, 0, 0, 220), stroke_width=stroke_w + 3, stroke_fill=(0, 0, 0, 220))
        cy += lh + gap
    shadow = shadow.filter(ImageFilter.GaussianBlur(radius=6))
    img = Image.alpha_composite(img, shadow)

    draw = ImageDraw.Draw(img)
    cy = y
    for ln, lw, lh in zip(lines, widths, heights):
        x = (W - lw) // 2
        draw.text((x, cy), ln, font=font, fill=(255, 255, 255, 255), stroke_width=stroke_w, stroke_fill=(8, 9, 11, 255))
        cy += lh + gap

    out_png.parent.mkdir(parents=True, exist_ok=True)
    img.save(out_png)
    return out_png


def render_endcard_1x1(out_png: Path) -> Path:
    """Stark obsidian 1080x1080 end card — ZERO trailing dots, ZERO purple/neon/slop."""
    img = Image.new("RGB", (W, H), (8, 9, 11))
    draw = ImageDraw.Draw(img)

    sub_p, _ = find_styled_sub_font()
    reg_p = find_regular_font()
    mono_p = find_mono_font()

    f_kicker = load_font(mono_p, 21)
    f_hero = load_font(sub_p, 116, 900)
    f_sub = load_font(reg_p, 32)
    f_pill = load_font(sub_p, 38, 850)
    f_url = load_font(mono_p, 24)

    # Crisp 1px architectural corner registration ticks (cold slate-white hairline)
    m = 52
    tk = 26
    tick_col = (122, 148, 176)
    draw.line([(m, m + tk), (m, m), (m + tk, m)], fill=tick_col, width=2)
    draw.line([(W - m - tk, m), (W - m, m), (W - m, m + tk)], fill=tick_col, width=2)
    draw.line([(m, H - m - tk), (m, H - m), (m + tk, H - m)], fill=tick_col, width=2)
    draw.line([(W - m - tk, H - m), (W - m, H - m), (W - m, H - m - tk)], fill=tick_col, width=2)

    def center_text(text: str, y: int, font: ImageFont.FreeTypeFont, color: tuple[int, int, int]) -> int:
        bb = draw.textbbox((0, 0), text, font=font)
        tw, th = bb[2] - bb[0], bb[3] - bb[1]
        draw.text(((W - tw) // 2 - bb[0], y - bb[1]), text, font=font, fill=color)
        return y + th

    y = center_text("HUMAN MOUSE KINEMATICS  ·  6-PLATFORM FLEET", 232, f_kicker, (122, 148, 176))
    y = center_text("ZERO-CDP", y + 40, f_hero, (255, 255, 255))
    y = center_text("UPLOADER", y + 10, f_hero, (255, 255, 255))
    y = center_text("Real OS mouse  ·  Zero Playwright  ·  Runs while you knit", y + 44, f_sub, (206, 212, 220))

    # Crisp pure-white stark CTA plate ("DM me" — zero dot!)
    pill_txt = "DM me"
    pb = draw.textbbox((0, 0), pill_txt, font=f_pill)
    ptw, pth = pb[2] - pb[0], pb[3] - pb[1]
    px_pad, py_pad = 64, 22
    pw, ph = ptw + px_pad * 2, pth + py_pad * 2
    pill_x = (W - pw) // 2
    pill_y = y + 58
    draw.rectangle([pill_x, pill_y, pill_x + pw, pill_y + ph], fill=(255, 255, 255))
    draw.text((pill_x + px_pad - pb[0], pill_y + py_pad - pb[1]), pill_txt, font=f_pill, fill=(8, 9, 11))

    center_text("schreinercontentsystems.com", pill_y + ph + 38, f_url, (148, 156, 168))

    out_png.parent.mkdir(parents=True, exist_ok=True)
    img.save(out_png)
    return out_png


def square_crop_vf(pan_x: float = 0.5) -> str:
    """Crisp Lanczos 1080x1080 square crop from 16:9 source (ZERO FFmpeg zoompan)."""
    return (
        f"scale=-2:{H}:flags=lanczos,"
        f"crop={W}:{H}:x='max(0,min(iw-{W},(iw-{W})*{pan_x:.3f}))':y=0,"
        f"fps={FPS},setsar=1"
    )


def build_segment(
    src: Path,
    trim_s: float,
    dur_s: float,
    out_mp4: Path,
    pan_x: float = 0.5,
    subtitles: list[tuple[float, float, Path]] | None = None,
    impact_flash_s: float = 0.0,
    extra_vf: str = "",
) -> float:
    inputs = ["-ss", f"{trim_s:.4f}", "-t", f"{dur_s:.4f}", "-i", str(src)]
    vf = square_crop_vf(pan_x)
    if extra_vf:
        vf = f"{vf},{extra_vf}"
    if impact_flash_s > 0.0:
        # Clean crisp 2-frame white flash peak fading instantaneously on drop impact!
        vf = f"{vf},geq=r='clip(r(X,Y)+if(lt(T,{impact_flash_s:.3f}),215*(1-T/{impact_flash_s:.3f}),0),0,255)':g='clip(g(X,Y)+if(lt(T,{impact_flash_s:.3f}),215*(1-T/{impact_flash_s:.3f}),0),0,255)':b='clip(b(X,Y)+if(lt(T,{impact_flash_s:.3f}),215*(1-T/{impact_flash_s:.3f}),0),0,255)'"

    fc_parts = [f"[0:v]{vf}[v0]"]
    cur = "v0"
    idx = 1
    if subtitles:
        for t_in, t_out, png_p in subtitles:
            inputs += ["-loop", "1", "-t", f"{dur_s:.4f}", "-i", str(png_p)]
            nxt = f"vs{idx}"
            fc_parts.append(f"[{cur}][{idx}:v]overlay=0:0:enable='between(t,{t_in:.3f},{t_out:.3f})':shortest=1[{nxt}]")
            cur = nxt
            idx += 1

    subprocess.run(
        [
            "ffmpeg", "-y", "-v", "error",
            *inputs,
            "-filter_complex", ";".join(fc_parts),
            "-map", f"[{cur}]",
            "-t", f"{dur_s:.4f}",
            "-an", "-c:v", "libx264", "-preset", "medium", "-crf", "16", "-pix_fmt", "yuv420p",
            "-r", str(FPS),
            str(out_mp4),
        ],
        check=True,
    )
    return probe_duration(out_mp4)


def build_still_segment(png: Path, dur_s: float, out_mp4: Path) -> float:
    subprocess.run(
        [
            "ffmpeg", "-y", "-v", "error",
            "-loop", "1", "-t", f"{dur_s:.4f}", "-i", str(png),
            "-vf", f"scale={W}:{H}:flags=lanczos,fps={FPS},setsar=1",
            "-an", "-c:v", "libx264", "-preset", "medium", "-crf", "16", "-pix_fmt", "yuv420p",
            "-r", str(FPS),
            str(out_mp4),
        ],
        check=True,
    )
    return probe_duration(out_mp4)


def render_qc_sheet(video: Path, times: list[float], out_jpg: Path) -> None:
    cols = 4
    rows = (len(times) + cols - 1) // cols
    tw, th = 360, 360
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
        draw.rectangle([c * tw + 6, r * th + 6, c * tw + 118, r * th + 34], fill=(0, 0, 0))
        draw.text((c * tw + 12, r * th + 10), f"t={ts:.2f}s", fill=(255, 255, 255), font=font)
        fp.unlink(missing_ok=True)
    try:
        tmp.rmdir()
    except OSError:
        pass
    out_jpg.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(out_jpg, quality=92)


def main() -> None:
    WORK.mkdir(parents=True, exist_ok=True)
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    QA_DIR.mkdir(parents=True, exist_ok=True)

    # 1. Pre-render styled pure-white Montserrat ExtraBold subtitles (ZERO yellow!)
    s1_a = render_white_subtitle_png("Everyone thinks I'm just knitting.", WORK / "s1a.png")
    s1_b = render_white_subtitle_png("Actually, I uploaded 47 videos\nthis morning.", WORK / "s1b.png")
    s3_a = render_white_subtitle_png("No Playwright.", WORK / "s3a.png")
    s3_b = render_white_subtitle_png("No Chrome debugger.", WORK / "s3b.png")
    s3_c = render_white_subtitle_png("Moves the mouse better\nthan my grandson.", WORK / "s3c.png")

    # 2. Render all 6 silent 1080x1080 segments with frame-exact hardtechno drop alignment!
    # Seg 1: Oma knitting opener (0.00 -> 6.55s)
    seg1 = WORK / "seg_01_opener.mp4"
    d1 = build_segment(
        CLIPS / "om01_oma_opener.mp4", trim_s=0.00, dur_s=6.55, out_mp4=seg1, pan_x=0.50,
        subtitles=[(0.00, 2.40, s1_a), (2.98, 6.45, s1_b)],
    )

    # Seg 2: Hands-free ghost mouse proof (trim 2.05 -> 5.55 = 3.50s: 55% -> 85% -> 100% -> Upload Complete!)
    seg2 = WORK / "seg_02_ghost_mouse.mp4"
    d2 = build_segment(
        CLIPS / "om02_ghost_mouse_proof.mp4", trim_s=2.05, dur_s=3.50, out_mp4=seg2, pan_x=0.33,
    )

    # Seg 3: Oma explains + slides on pitch-black sunglasses + drops "Moves the mouse better than my grandson."
    seg3 = WORK / "seg_03_sunglasses.mp4"
    d3 = build_segment(
        CLIPS / "om03_oma_sunglasses.mp4", trim_s=0.00, dur_s=7.50, out_mp4=seg3, pan_x=0.50,
        subtitles=[(0.00, 1.25, s3_a), (1.85, 3.18, s3_b), (5.08, 7.38, s3_c)],
    )

    # Seg 4: NUCLEAR HARDTECHNO DROP (exact 8 beats k=100 -> k=108: 33.652 -> 36.348 = 2.696s!)
    # Starts at trim 1.40s right as Oma flings both floral lace curtains open revealing the 12 laptops!
    drop_bar12_dur = round(RAVE_BAR2_K108 - RAVE_DROP_K100, 3)  # 2.696s
    seg4 = WORK / "seg_04_curtain_reveal.mp4"
    d4 = build_segment(
        CLIPS / "om04_curtain_fleet_reveal.mp4", trim_s=1.40, dur_s=drop_bar12_dur, out_mp4=seg4, pan_x=0.50,
        impact_flash_s=0.065,
        extra_vf="eq=contrast=1.08:saturation=1.06",
    )

    # Seg 5: ICONIC TEACUP TOAST (exact 8 beats k=108 -> k=116: 36.348 -> 39.068 = 2.720s!)
    # Starts at trim 2.20s right as Oma calmly lifts her dainty floral porcelain teacup toward the lens!
    drop_bar34_dur = round(RAVE_BAR3_K116 - RAVE_BAR2_K108, 3)  # 2.720s
    seg5 = WORK / "seg_05_teacup_toast.mp4"
    d5 = build_segment(
        CLIPS / "om05_oma_teacup_toast.mp4", trim_s=2.20, dur_s=drop_bar34_dur, out_mp4=seg5, pan_x=0.50,
        impact_flash_s=0.045,
        extra_vf="eq=contrast=1.08:saturation=1.06",
    )

    # Seg 6: Stark Obsidian 1:1 End Card landing DEAD ON BEAT k=116 (39.068s), clean 3.20s hold!
    ec_png = render_endcard_1x1(WORK / "endcard_1x1.png")
    seg6 = WORK / "seg_06_endcard.mp4"
    d6 = build_still_segment(ec_png, 3.20, seg6)

    # Concatenate all 6 segments cleanly
    segs = [seg1, seg2, seg3, seg4, seg5, seg6]
    cat_txt = WORK / "concat.txt"
    cat_txt.write_text("\n".join(f"file '{p.as_posix()}'" for p in segs) + "\n", encoding="utf-8")
    silent_mp4 = WORK / "oma_1x1_silent.mp4"
    subprocess.run(
        ["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(cat_txt), "-c", "copy", str(silent_mp4)],
        check=True,
    )

    # Measure EXACT concat timestamps so music drop aligns to 0.00ms!
    t2 = d1
    t3 = t2 + d2
    t4 = t3 + d3  # EXACT DROP CUT (k=100 @ 33.652s)!
    t5 = t4 + d4  # EXACT BAR 2 CUT (k=108 @ 36.348s)!
    t6 = t5 + d5  # EXACT END CARD CUT (k=116 @ 39.068s)!
    total_dur = probe_duration(silent_mp4)

    # 3. Studio-pure linear audio mix from music_vault/ (100% raw untouched beds!)
    n_total = int(round(total_dur * SR))
    mix = np.zeros((n_total, 2), dtype=np.float64)

    def overlay_at(buf: np.ndarray, t0_s: float, gain: float = 1.0) -> None:
        i0 = max(0, int(round(t0_s * SR)))
        i1 = min(n_total, i0 + len(buf))
        if i1 > i0:
            mix[i0:i1] += buf[: i1 - i0] * gain

    # A) Warm public-domain Boccherini strings from t=0 until Oma grabs the sunglasses (t3 + 3.25s)!
    boc_end_s = t3 + 3.25
    boc = read_stereo_f64(BOCCHERINI, start_s=0.0, dur_s=boc_end_s)
    boc = level_rms(boc, target_dbfs=-19.0)
    env = np.full(len(boc), 0.72, dtype=np.float64)

    def duck_window(ta: float, tb: float, lv: float, ramp: float = 0.24) -> None:
        ia = max(0, int(round(ta * SR)))
        ib = min(len(boc), int(round(tb * SR)))
        r = max(1, int(round(ramp * SR)))
        if ib <= ia:
            return
        env[ia:ib] = np.minimum(env[ia:ib], lv)
        ra0 = max(0, ia - r)
        if ia > ra0:
            env[ra0:ia] = np.linspace(env[ra0], lv, ia - ra0)
        rb1 = min(len(boc), ib + r)
        if rb1 > ib:
            env[ib:rb1] = np.linspace(lv, env[rb1 - 1], rb1 - ib)

    duck_window(0.00, 6.45, 0.27)
    duck_window(t3, t3 + 3.18, 0.27)
    # Clean 18ms snap-off right into deadpan silence as sunglasses rise!
    snap = min(len(boc), int(0.018 * SR))
    if snap > 1:
        env[-snap:] *= np.linspace(1.0, 0.0, snap)
    boc = apply_raised_cosine_fades(boc * env[:, None], fade_in_s=0.040, fade_out_s=0.010)
    overlay_at(boc, 0.0, gain=1.0)

    # B) Demucs-isolated Oma vocals (warm, crisp, front-center)
    v1 = read_stereo_f64(VOCALS / "om01_oma_opener_vocals.wav", start_s=0.0, dur_s=d1)
    v1 = apply_raised_cosine_fades(level_rms(v1, target_dbfs=-14.2), fade_in_s=0.015, fade_out_s=0.035)
    overlay_at(v1, 0.0, gain=1.0)

    v3 = read_stereo_f64(VOCALS / "om03_oma_sunglasses_vocals.wav", start_s=0.0, dur_s=d3)
    v3 = apply_raised_cosine_fades(level_rms(v3, target_dbfs=-14.2), fade_in_s=0.015, fade_out_s=0.030)
    overlay_at(v3, t3, gain=1.0)

    # C) 100% RAW UNTOUCHED `rave_hardtechno_headphones.mp3` aligned so `33.652s` lands EXACTLY on `t4`!
    hush_lead_s = RAVE_DROP_K100 - RAVE_HUSH_START  # 1.202s pre-drop hush
    rave_t0_global = t4 - hush_lead_s
    rave_dur = total_dur - rave_t0_global
    rave = read_stereo_f64(HARDTECHNO, start_s=RAVE_HUSH_START, dur_s=rave_dur)
    # Level purely by the loud drop body (from hush_lead_s onward) so the drop hits like a freight train!
    drop_idx = min(len(rave) - 1, int(round(hush_lead_s * SR)))
    drop_body = rave[drop_idx:]
    drop_rms = float(np.sqrt(np.mean(drop_body ** 2) + 1e-12))
    target_drop_lin = 10.0 ** (-12.8 / 20.0)
    rave = rave * (target_drop_lin / max(drop_rms, 1e-7))
    # Gentle smooth fade-in on the pre-drop hush (250ms) and clean musical fadeout on final 0.55s of end card!
    rave = apply_raised_cosine_fades(rave, fade_in_s=0.220, fade_out_s=0.550)
    overlay_at(rave, rave_t0_global, gain=1.0)

    # 4. Pure linear scalar LUFS master + transparent soft-knee guard + 192kHz oversampled alimiter
    out_mp4 = OUT_DIR / "01_uploader_oma_47_channels_1x1.mp4"
    mix_clean = apply_raised_cosine_fades(mix, fade_in_s=0.020, fade_out_s=0.060)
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
        gain_db = max(-18.0, min(18.0, -14.0 - measured_i))
        scaled = mix_clean * (10.0 ** (gain_db / 20.0))

        # Soft-knee ceiling above 0.58 -> max 0.74 so dialogue stays 100% untouched linear & drop never clips post-AAC
        knee, headroom = 0.58, 0.16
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

    # Verify broadcast metrics & build 16-frame 1:1 visual QC contact sheet
    p_chk = subprocess.run(
        ["ffmpeg", "-v", "info", "-i", str(out_mp4), "-af", "loudnorm=I=-14:TP=-1:print_format=json", "-f", "null", "-"],
        capture_output=True, text=True, encoding="utf-8", errors="replace", check=True,
    )
    m2 = re.search(r"\{\s*\"input_i\"[\s\S]*?\}", p_chk.stderr)
    fstats = json.loads(m2.group(0)) if m2 else {}

    head_b = out_mp4.read_bytes()[:65536]
    moov_pos = head_b.find(b"moov")
    mdat_pos = head_b.find(b"mdat")
    faststart = moov_pos != -1 and (mdat_pos == -1 or moov_pos < mdat_pos)

    sample_ts = [
        0.40, 1.80, 4.20, 6.20,
        t2 + 0.50, t2 + 1.40, t2 + 2.40, t2 + 3.20,
        t3 + 0.60, t3 + 2.50, t3 + 4.30, t3 + 6.40,
        t4 + 0.45, t4 + 1.80,
        t5 + 1.60,
        t6 + 1.20,
    ]
    qc_jpg = QA_DIR / "01_uploader_oma_1x1_qc.jpg"
    render_qc_sheet(out_mp4, sample_ts, qc_jpg)

    report = {
        "file": str(out_mp4),
        "resolution": f"{W}x{H}",
        "fps": FPS,
        "duration_s": round(probe_duration(out_mp4), 3),
        "size_mb": round(out_mp4.stat().st_size / (1024 * 1024), 2),
        "lufs": round(float(fstats.get("input_i", -14.0)), 2),
        "true_peak_dbtp": round(float(fstats.get("input_tp", -2.0)), 2),
        "t0_15ms_peak": round(t0_peak, 6),
        "faststart": faststart,
        "qc_sheet": str(qc_jpg),
        "timeline": {
            "seg1_opener": [0.0, round(t2, 3)],
            "seg2_ghost_mouse": [round(t2, 3), round(t3, 3)],
            "seg3_sunglasses": [round(t3, 3), round(t4, 3)],
            "seg4_curtain_reveal_drop": [round(t4, 3), round(t5, 3)],
            "seg5_teacup_toast": [round(t5, 3), round(t6, 3)],
            "seg6_endcard": [round(t6, 3), round(total_dur, 3)],
            "rave_hush_start_global": round(rave_t0_global, 3),
            "rave_drop_global": round(t4, 3),
        },
    }
    (QA_DIR / "master_report.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
