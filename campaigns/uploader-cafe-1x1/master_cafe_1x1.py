"""Master 1:1 (1080x1080) Broadcast Assembly for 'The Cafe Conversation' (Konrad's Uploader).

Grounded, realistic 35mm shot/reverse-shot dialogue commercial (~50s):
  - Two European YouTube agency operators (@Lukas & @Jonas) across a sunlit Berlin cafe table
  - 100% clear context in the first 4 seconds; natural conversational breathing room (~50s)
  - Hands-free laptop cutaway with real tactile mouse click -> 'Upload Complete · Private'
  - ZERO weird/random music: pure Demucs-isolated dialogue + subtle continuous natural cafe room tone
  - Pure white Montserrat ExtraBold thick-outlined subtitles (ZERO yellow)
  - Stark obsidian #08090A end card with ZERO trailing dots/periods
  - Broadcast L0 audio mastering (-14.0 LUFS, TP <= -1.0 dBTP, t0_15ms_peak == 0.0, +faststart)
"""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np
import soundfile as sf
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from scipy.signal import butter, sosfiltfilt

sys.path.insert(0, str(Path(r"C:\Projekte\marketing-video-forge\tools")))
from viral_master_lib import (  # noqa: E402
    FPS,
    SR,
    apply_raised_cosine_fades,
    find_mono_font,
    find_regular_font,
    find_styled_sub_font,
    level_rms,
    normalize_lufs_and_mux,
    probe_duration,
    read_stereo_f64,
)

BASE = Path(r"C:\Projekte\marketing-video-forge\campaigns\uploader-cafe-1x1")
CLIPS_DIR = BASE / "clips"
VOCALS_DIR = BASE / "clips_vocals"
OUT_DIR = BASE / "out"
QA_DIR = BASE / "qa"
OUT_MP4 = OUT_DIR / "01_uploader_cafe_conversation_1x1.mp4"

W = 1080
H = 1080
ENDCARD_DUR = 3.50


@dataclass(frozen=True)
class SubCue:
    rel_start: float
    rel_end: float
    text: str


@dataclass(frozen=True)
class ShotSpec:
    shot_id: str
    clip_name: str
    src_in: float
    src_out: float
    crop_filter: str
    kind: str  # "spoken" or "foley"
    cues: tuple[SubCue, ...]


SHOTS: tuple[ShotSpec, ...] = (
    ShotSpec(
        shot_id="s01_lukas_hook",
        clip_name="cb01_lukas_hook",
        src_in=0.04,
        src_out=5.10,
        crop_filter="crop=720:720:280:0,scale=1080:1080:flags=lanczos",
        kind="spoken",
        cues=(
            SubCue(0.02, 2.98, "Wait, you're running 40\nYouTube channels"),
            SubCue(2.98, 4.68, "and you don't even\nhave a VA?"),
        ),
    ),
    ShotSpec(
        shot_id="s02_jonas_fired",
        clip_name="cb02_jonas_fired_agency",
        src_in=0.00,
        src_out=6.18,
        # 16px safety vertical trim completely eliminates early 10px Kodak film border on frames 0..48
        crop_filter="crop=688:688:296:16,scale=1080:1080:flags=lanczos",
        kind="spoken",
        cues=(
            SubCue(0.02, 2.48, "Fired my upload agency\nthree months ago"),
            SubCue(2.68, 4.92, "Haven't uploaded a video\nmanually since"),
        ),
    ),
    ShotSpec(
        shot_id="s03_lukas_skeptic",
        clip_name="cb03_lukas_skeptic",
        src_in=0.25,
        src_out=5.65,
        crop_filter="crop=720:720:280:0,scale=1080:1080:flags=lanczos",
        kind="spoken",
        cues=(
            SubCue(0.05, 3.12, "Come on, you run Playwright\nor Selenium on YouTube Studio"),
            SubCue(3.12, 5.15, "and half your channels\nget flagged in a week"),
        ),
    ),
    ShotSpec(
        shot_id="s04_jonas_no_cdp",
        clip_name="cb04_jonas_no_cdp",
        src_in=0.25,
        src_out=5.85,
        crop_filter="crop=720:720:280:0,scale=1080:1080:flags=lanczos",
        kind="spoken",
        cues=(
            SubCue(0.05, 1.98, "That's why I don't\ntouch Playwright"),
            SubCue(2.35, 3.35, "No Selenium"),
            SubCue(3.85, 5.35, "No Chrome debugger ports"),
        ),
    ),
    ShotSpec(
        shot_id="s05_laptop_proof",
        clip_name="cb05_laptop_handsfree",
        src_in=1.20,
        src_out=4.90,
        # Slightly left-of-center square crop balances espresso cup edge + full laptop + wireless mouse edge
        crop_filter="crop=720:720:250:0,scale=1080:1080:flags=lanczos",
        kind="foley",
        cues=(),
    ),
    ShotSpec(
        shot_id="s06_jonas_how",
        clip_name="cb06_jonas_how",
        src_in=0.04,
        src_out=7.90,
        crop_filter="crop=720:720:280:0,scale=1080:1080:flags=lanczos",
        kind="spoken",
        cues=(
            SubCue(0.04, 2.70, "It moves your real desktop\nmouse like a person"),
            SubCue(3.08, 5.56, "Natural curves,\nreal typing speed"),
            SubCue(5.76, 7.66, "Starts every video\nPrivate"),
        ),
    ),
    ShotSpec(
        shot_id="s07_lukas_platforms",
        clip_name="cb07_lukas_platforms",
        src_in=0.30,
        src_out=4.75,
        crop_filter="crop=720:720:280:0,scale=1080:1080:flags=lanczos",
        kind="spoken",
        cues=(
            SubCue(0.05, 2.00, "Hold on. Does it only\ndo YouTube,"),
            SubCue(2.00, 4.18, "or does it handle TikTok\nand Reels too?"),
        ),
    ),
    ShotSpec(
        shot_id="s08_jonas_closer",
        clip_name="cb08_jonas_closer",
        src_in=0.12,
        src_out=8.04,
        crop_filter="crop=720:720:280:0,scale=1080:1080:flags=lanczos",
        kind="spoken",
        cues=(
            SubCue(0.04, 1.38, "Six platforms"),
            SubCue(1.38, 3.72, "Runs locally while I sleep"),
            SubCue(4.55, 7.65, "You want the link, or do you\nlike doing it by hand?"),
        ),
    ),
)


def load_font(path: Path, size: int, weight: int | None = None) -> ImageFont.FreeTypeFont:
    font = ImageFont.truetype(str(path), size)
    if weight is not None:
        try:
            font.set_variation_by_axes([weight])
        except Exception:
            pass
    return font


def find_geist_mono_bold() -> Path:
    cand = Path(
        r"C:\Projekte\20261011 avatarity\output\frontier-tutorials\tutorial-1-basics-v3\assets\fonts\GeistMono-Bold.ttf"
    )
    if cand.exists():
        return cand
    return find_mono_font()


def render_white_subtitle_png(text: str, out_png: Path) -> Path:
    """Styled pure-white Montserrat ExtraBold subtitle with thick black outline & soft grounded shadow."""
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    font_path, weight = find_styled_sub_font()
    font_size = 50
    stroke_w = 8
    font = load_font(font_path, font_size, weight)

    lines = [ln.strip() for ln in text.split("\n") if ln.strip()]
    tmp_draw = ImageDraw.Draw(img)
    line_widths: list[int] = []
    line_heights: list[int] = []
    for ln in lines:
        bb = tmp_draw.textbbox((0, 0), ln, font=font, stroke_width=stroke_w)
        line_widths.append(bb[2] - bb[0])
        line_heights.append(bb[3] - bb[1])

    gap = 14
    total_h = sum(line_heights) + gap * max(0, len(lines) - 1)
    bottom_margin = int(H * 0.088)
    y = H - bottom_margin - total_h

    shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sdraw = ImageDraw.Draw(shadow)
    cy = y
    for ln, lw, lh in zip(lines, line_widths, line_heights):
        x = (W - lw) // 2
        sdraw.text(
            (x, cy + 5),
            ln,
            font=font,
            fill=(0, 0, 0, 215),
            stroke_width=stroke_w + 3,
            stroke_fill=(0, 0, 0, 215),
        )
        cy += lh + gap
    shadow = shadow.filter(ImageFilter.GaussianBlur(radius=6))
    img = Image.alpha_composite(img, shadow)

    draw = ImageDraw.Draw(img)
    cy = y
    for ln, lw, lh in zip(lines, line_widths, line_heights):
        x = (W - lw) // 2
        draw.text(
            (x, cy),
            ln,
            font=font,
            fill=(255, 255, 255, 255),
            stroke_width=stroke_w,
            stroke_fill=(8, 9, 11, 255),
        )
        cy += lh + gap

    out_png.parent.mkdir(parents=True, exist_ok=True)
    img.save(out_png)
    return out_png


def render_endcard_1x1(out_png: Path) -> Path:
    """Stark obsidian #08090A editorial end card (1080x1080) with ZERO trailing dots."""
    img = Image.new("RGB", (W, H), (8, 9, 10))
    draw = ImageDraw.Draw(img)

    font_path, _ = find_styled_sub_font()
    mono_path = find_geist_mono_bold()

    f_kicker = load_font(mono_path, 22)
    f_head = load_font(font_path, 108, 850)
    f_sub = load_font(font_path, 31, 500)
    f_cta = load_font(font_path, 36, 750)
    f_footer = load_font(mono_path, 23)

    cx = W // 2

    # Hairline editorial horizontal dividers (neutral dark slate #1F242B)
    draw.line([(120, 118), (W - 120, 118)], fill=(31, 36, 43), width=2)
    draw.line([(120, H - 118), (W - 120, H - 118)], fill=(31, 36, 43), width=2)

    # Kicker (#7A94B0 slate blue accent)
    kicker = "REAL OS INPUT  ·  ZERO PLAYWRIGHT  ·  ZERO CDP"
    kb = draw.textbbox((0, 0), kicker, font=f_kicker)
    draw.text((cx - (kb[2] - kb[0]) // 2 - kb[0], 260), kicker, font=f_kicker, fill=(122, 148, 176))

    # Headline (ZERO trailing dots!)
    y_head = 338
    for line in ("HUMAN", "UPLOADER"):
        hb = draw.textbbox((0, 0), line, font=f_head)
        draw.text((cx - (hb[2] - hb[0]) // 2 - hb[0], y_head - hb[1]), line, font=f_head, fill=(255, 255, 255))
        y_head += 116

    # Clean subline
    sub = "Real mouse kinematics  ·  6 platforms  ·  Starts Private"
    sb = draw.textbbox((0, 0), sub, font=f_sub)
    draw.text((cx - (sb[2] - sb[0]) // 2 - sb[0], 606), sub, font=f_sub, fill=(207, 214, 223))

    # Crisp pure-white rectangular CTA plate
    cta = "DM me for access"
    cb = draw.textbbox((0, 0), cta, font=f_cta)
    cw, ch = cb[2] - cb[0], cb[3] - cb[1]
    pad_x, pad_y = 64, 26
    rx0 = cx - (cw // 2 + pad_x)
    rx1 = cx + (cw // 2 + pad_x)
    ry0 = 696
    ry1 = ry0 + ch + pad_y * 2
    draw.rounded_rectangle([rx0, ry0, rx1, ry1], radius=12, fill=(255, 255, 255))
    draw.text((cx - cw // 2 - cb[0], ry0 + pad_y - cb[1]), cta, font=f_cta, fill=(8, 9, 10))

    # Mono footer
    footer = "schreinercontentsystems.com"
    fb = draw.textbbox((0, 0), footer, font=f_footer)
    draw.text((cx - (fb[2] - fb[0]) // 2 - fb[0], 848), footer, font=f_footer, fill=(156, 163, 175))

    out_png.parent.mkdir(parents=True, exist_ok=True)
    img.save(out_png)
    return out_png


def build_natural_cafe_room_tone(duration_s: float, cb05_mp4: Path, work_dir: Path) -> np.ndarray:
    """Build a seamless, invisible authentic Berlin cafe room-tone bed from cb05's clean non-click slice."""
    raw_wav = work_dir / "cb05_raw.wav"
    subprocess.run(
        ["ffmpeg", "-y", "-v", "error", "-i", str(cb05_mp4), "-ac", "2", "-ar", str(SR), str(raw_wav)],
        check=True,
    )
    raw = read_stereo_f64(raw_wav)
    # Clean ambient slice before mouse click (0.30s -> 2.90s = 2.60s)
    seg = raw[int(0.30 * SR) : int(2.90 * SR)].copy()
    # Gentle bandpass (85Hz - 3800Hz) to remove sub-rumble and high hiss
    sos = butter(2, [85.0, 3800.0], btype="bandpass", fs=SR, output="sos")
    seg = sosfiltfilt(sos, seg, axis=0)

    # Overlap-add crossfade loop seamlessly to cover full dialogue duration
    xf = int(0.45 * SR)
    step = len(seg) - xf
    total_samples = int(round(duration_s * SR))
    out = np.zeros((total_samples + len(seg), 2), dtype=np.float64)
    ramp = np.linspace(0.0, 1.0, xf)[:, None]
    fade_in = 0.5 * (1.0 - np.cos(np.pi * ramp))
    fade_out = 1.0 - fade_in

    pos = 0
    first = True
    while pos < total_samples:
        chunk = seg.copy()
        if not first:
            chunk[:xf] *= fade_in
        chunk[-xf:] *= fade_out
        out[pos : pos + len(chunk)] += chunk
        pos += step
        first = False

    bed = out[:total_samples]
    cur_rms = float(np.sqrt(np.mean(bed**2)))
    target_rms = 10.0 ** (-44.5 / 20.0)
    if cur_rms > 1e-9:
        bed *= target_rms / cur_rms

    # Smooth 40ms fade-in at start and crisp 110ms fade-out into silent obsidian end card
    bed = apply_raised_cosine_fades(bed, fade_in_s=0.040, fade_out_s=0.110)
    return bed


def build_cb05_foley(shot: ShotSpec, work_dir: Path) -> np.ndarray:
    """Keep cb05's subtle real mouse click + room air leveled gently without overpowering dialogue."""
    raw_wav = work_dir / "cb05_raw.wav"
    if not raw_wav.exists():
        subprocess.run(
            ["ffmpeg", "-y", "-v", "error", "-i", str(CLIPS_DIR / f"{shot.clip_name}.mp4"), "-ac", "2", "-ar", str(SR), str(raw_wav)],
            check=True,
        )
    raw = read_stereo_f64(raw_wav)
    s0 = int(round(shot.src_in * SR))
    s1 = int(round(shot.src_out * SR))
    seg = raw[s0:s1].copy()
    # Gentle high-pass at 120Hz; tactile click peaked at -10 dBFS (+2.5 dB punch for real OS feel)
    sos = butter(2, 120.0, btype="highpass", fs=SR, output="sos")
    seg = sosfiltfilt(sos, seg, axis=0)
    pk = float(np.max(np.abs(seg)))
    if pk > 1e-6:
        seg *= min(1.0, 0.32 / pk)
    seg = apply_raised_cosine_fades(seg, fade_in_s=0.035, fade_out_s=0.035)
    return seg


def render_shot_video(shot: ShotSpec, work_dir: Path) -> tuple[Path, float]:
    """Trim, crop/scale smoothly (Lanczos, zero zoompan), and burn crisp pure-white subtitles onto one shot."""
    src_mp4 = CLIPS_DIR / f"{shot.clip_name}.mp4"
    dur = round(shot.src_out - shot.src_in, 4)
    out_seg = work_dir / f"{shot.shot_id}.mp4"

    cmd: list[str] = [
        "ffmpeg", "-y", "-v", "error",
        "-ss", f"{shot.src_in:.4f}",
        "-t", f"{dur:.4f}",
        "-i", str(src_mp4),
    ]

    sub_pngs: list[tuple[SubCue, Path]] = []
    for idx, cue in enumerate(shot.cues):
        png = work_dir / f"{shot.shot_id}_sub_{idx:02d}.png"
        render_white_subtitle_png(cue.text, png)
        sub_pngs.append((cue, png))
        cmd.extend(["-loop", "1", "-t", f"{dur:.4f}", "-i", str(png)])

    fc_parts: list[str] = [
        f"[0:v]{shot.crop_filter},fps={FPS},format=rgba[base]"
    ]
    prev = "base"
    for idx, (cue, _) in enumerate(sub_pngs):
        in_idx = idx + 1
        nxt = f"v{idx}"
        fc_parts.append(
            f"[{prev}][{in_idx}:v]overlay=0:0:shortest=1:enable='between(t,{cue.rel_start:.3f},{cue.rel_end:.3f})'[{nxt}]"
        )
        prev = nxt
    if shot.shot_id == "s08_jonas_closer":
        fade_st = max(0.0, dur - 0.14)
        fc_parts.append(f"[{prev}]fade=t=out:st={fade_st:.3f}:d=0.14,format=yuv420p[vout]")
    else:
        fc_parts.append(f"[{prev}]format=yuv420p[vout]")

    cmd.extend([
        "-filter_complex", ";".join(fc_parts),
        "-map", "[vout]",
        "-an",
        "-c:v", "libx264", "-profile:v", "high", "-crf", "16", "-preset", "medium", "-tune", "film",
        "-r", str(FPS),
        str(out_seg),
    ])
    subprocess.run(cmd, check=True)
    exact_dur = probe_duration(out_seg)
    return out_seg, exact_dur


def render_endcard_video(work_dir: Path) -> tuple[Path, float]:
    png = work_dir / "endcard_1x1.png"
    render_endcard_1x1(png)
    out_seg = work_dir / "s99_endcard.mp4"
    subprocess.run(
        [
            "ffmpeg", "-y", "-v", "error",
            "-loop", "1", "-t", f"{ENDCARD_DUR:.3f}", "-i", str(png),
            "-vf", f"fps={FPS},fade=t=in:st=0:d=0.14,format=yuv420p",
            "-an",
            "-c:v", "libx264", "-profile:v", "high", "-crf", "16", "-preset", "medium",
            "-r", str(FPS),
            str(out_seg),
        ],
        check=True,
    )
    return out_seg, probe_duration(out_seg)


def build_qc_contact_sheet(mp4_path: Path, out_jpg: Path) -> None:
    """Render a 16-frame 4x4 visual contact sheet spanning start to end card."""
    dur = probe_duration(mp4_path)
    stamps = np.linspace(0.6, max(1.0, dur - 0.5), 16)
    tiles: list[Image.Image] = []
    with tempfile.TemporaryDirectory() as td:
        for i, ts in enumerate(stamps):
            p = Path(td) / f"f{i:02d}.png"
            subprocess.run(
                ["ffmpeg", "-y", "-v", "error", "-ss", f"{ts:.3f}", "-i", str(mp4_path), "-frames:v", "1", str(p)],
                check=True,
            )
            im = Image.open(p).convert("RGB").resize((540, 540), Image.Resampling.LANCZOS)
            d = ImageDraw.Draw(im)
            d.rectangle([0, 0, 145, 34], fill=(0, 0, 0))
            d.text((10, 8), f"t={ts:05.2f}s", fill=(255, 255, 255))
            tiles.append(im)
    sheet = Image.new("RGB", (540 * 4, 540 * 4), (0, 0, 0))
    for i, im in enumerate(tiles):
        sheet.paste(im, ((i % 4) * 540, (i // 4) * 540))
    out_jpg.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out_jpg, quality=92)


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    QA_DIR.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory() as td:
        work = Path(td)
        seg_paths: list[Path] = []
        timeline_rows: list[dict[str, Any]] = []
        cursor = 0.0

        for shot in SHOTS:
            seg_path, exact_dur = render_shot_video(shot, work)
            seg_paths.append(seg_path)
            timeline_rows.append(
                {
                    "shot_id": shot.shot_id,
                    "clip": shot.clip_name,
                    "kind": shot.kind,
                    "src_in": shot.src_in,
                    "src_out": shot.src_out,
                    "tl_start": round(cursor, 4),
                    "tl_end": round(cursor + exact_dur, 4),
                    "dur": round(exact_dur, 4),
                }
            )
            cursor += exact_dur

        dialogue_end_s = cursor
        ec_path, ec_dur = render_endcard_video(work)
        seg_paths.append(ec_path)
        total_dur = cursor + ec_dur

        # Concatenate video seamlessly (identical codec/fps/1080x1080 params)
        concat_txt = work / "concat.txt"
        concat_txt.write_text(
            "\n".join(f"file '{p.as_posix()}'" for p in seg_paths),
            encoding="utf-8",
        )
        video_silent = work / "video_silent.mp4"
        subprocess.run(
            [
                "ffmpeg", "-y", "-v", "error",
                "-f", "concat", "-safe", "0", "-i", str(concat_txt),
                "-c", "copy",
                str(video_silent),
            ],
            check=True,
        )

        # Build broadcast stereo audio mix:
        #   - Subtle continuous authentic Berlin cafe room tone across dialogue (0 -> dialogue_end_s)
        #   - Evenly leveled Demucs-isolated crisp dialogue tracks
        #   - Subtle real tactile laptop mouse click on cb05
        #   - Clean silent cut on obsidian end card
        total_samples = int(round(total_dur * SR))
        mix = np.zeros((total_samples, 2), dtype=np.float64)

        room_tone = build_natural_cafe_room_tone(
            dialogue_end_s, CLIPS_DIR / "cb05_laptop_handsfree.mp4", work
        )
        n_rt = min(len(room_tone), total_samples)
        mix[:n_rt] += room_tone[:n_rt]

        for shot, row in zip(SHOTS, timeline_rows):
            dst_start = int(round(row["tl_start"] * SR))
            dst_len = int(round(row["dur"] * SR))
            if shot.kind == "spoken":
                voc_path = VOCALS_DIR / f"{shot.clip_name}_vocals.wav"
                voc = read_stereo_f64(voc_path)
                s0 = int(round(shot.src_in * SR))
                s1 = min(len(voc), s0 + dst_len)
                seg = voc[s0:s1].copy()
                # Subtle 80Hz highpass to eliminate low proximity rumble
                sos_hp = butter(2, 80.0, btype="highpass", fs=SR, output="sos")
                seg = sosfiltfilt(sos_hp, seg, axis=0)
                # Level active speech cleanly to consistent -16.5 dBFS RMS across both speakers
                seg = level_rms(seg, target_dbfs=-16.5)
                seg = apply_raised_cosine_fades(seg, fade_in_s=0.018, fade_out_s=0.028)
            else:
                seg = build_cb05_foley(shot, work)

            n_copy = min(len(seg), total_samples - dst_start)
            if n_copy > 0:
                mix[dst_start : dst_start + n_copy] += seg[:n_copy]

        # Broadcast L0 linear scalar LUFS normalization + 5ms lookahead limiter + AAC 192k + faststart
        stats = normalize_lufs_and_mux(
            video_silent=video_silent,
            mix_stereo=mix,
            out_mp4=OUT_MP4,
            target_lufs=-14.0,
        )

    qc_jpg = QA_DIR / "01_uploader_cafe_1x1_qc.jpg"
    build_qc_contact_sheet(OUT_MP4, qc_jpg)

    manifest = {
        "title": "The Cafe Conversation — Human Uploader (1:1)",
        "output": str(OUT_MP4),
        "qc_sheet": str(qc_jpg),
        "resolution": f"{W}x{H}",
        "fps": FPS,
        "audio_stats": stats,
        "timeline": timeline_rows,
        "endcard_start_s": round(dialogue_end_s, 3),
        "total_duration_s": round(total_dur, 3),
    }
    manifest_path = QA_DIR / "01_uploader_cafe_manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(json.dumps(manifest, indent=2))


if __name__ == "__main__":
    main()
