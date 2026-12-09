"""Master 16:9 (1920x1080 @ 30fps) Broadcast Assembly for Video 2: 'The 3 AM Edit-Suite Breakdown' (NB 3 Studio).

Grounded, realistic 35mm late-night drama commercial (~50.7s):
  - @Sam (exhausted motion designer spending 6 hours cutting soldiers in Photoshop) vs
    @Maya (calm documentary producer switching the whole history channel to NB 3 Studio)
  - Real Three.js 3D 4-layer WWII split monitor cutaway (`v2_monitor_cutaway.mp4`) right on cue
  - ZERO weird/random music: pure Demucs-isolated dialogue + subtle continuous quiet edit-suite room tone
    + crisp tactile mouse click & velvet glass-plane separation air on the monitor cutaway
  - Pure white Montserrat ExtraBold thick-outlined subtitles (ZERO yellow, ZERO trailing periods)
  - Stark obsidian #08090A NB 3 Studio end card with TubeAPI Slate Blue glow & ZERO trailing dots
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
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from scipy.signal import butter, sosfiltfilt

sys.path.insert(0, str(Path(r"C:\Projekte\marketing-video-forge\tools")))
from viral_master_lib import (  # noqa: E402
    FPS,
    SR,
    apply_raised_cosine_fades,
    find_mono_font,
    find_styled_sub_font,
    level_rms,
    normalize_lufs_and_mux,
    probe_duration,
    read_stereo_f64,
)

BASE = Path(r"C:\Projekte\marketing-video-forge\campaigns\nb3-studio-launch")
CLIPS_DIR = BASE / "omni_clips"
VOCALS_DIR = BASE / "omni_vocals"
WORK_DIR = BASE / "master_work"
OUT_DIR = BASE / "out"
QA_DIR = BASE / "qa"
OUT_MP4 = OUT_DIR / "02_nb3_studio_drama_16x9.mp4"

W = 1920
H = 1080
ENDCARD_DUR = 3.40


@dataclass(frozen=True)
class SubCue:
    rel_start: float
    rel_end: float
    text: str


@dataclass(frozen=True)
class ShotSpec:
    shot_id: str
    src_path: Path
    clip_name: str
    src_in: float
    src_out: float
    kind: str  # "spoken" or "cutaway"
    cues: tuple[SubCue, ...]


SHOTS: tuple[ShotSpec, ...] = (
    ShotSpec(
        shot_id="s01_sam_3am",
        src_path=CLIPS_DIR / "d01_sam_3am.mp4",
        clip_name="d01_sam_3am",
        src_in=0.00,
        src_out=7.30,
        kind="spoken",
        cues=(
            SubCue(0.04, 2.15, "Maya, it's three in the morning"),
            SubCue(2.30, 5.02, "I've spent six hours cutting\nsoldiers out in Photoshop"),
            SubCue(5.02, 6.95, "just to get four parallax layers"),
        ),
    ),
    ShotSpec(
        shot_id="s02_maya_switched",
        src_path=CLIPS_DIR / "d02_maya_switched.mp4",
        clip_name="d02_maya_switched",
        src_in=0.00,
        src_out=7.05,
        kind="spoken",
        cues=(
            SubCue(0.04, 2.25, "You're still masking stills by hand?"),
            SubCue(2.80, 6.08, "We switched the whole history\nchannel to NB 3 Studio on Tuesday"),
        ),
    ),
    ShotSpec(
        shot_id="s03_sam_skeptic",
        src_path=CLIPS_DIR / "d03_sam_skeptic.mp4",
        clip_name="d03_sam_skeptic",
        src_in=0.00,
        src_out=7.15,
        kind="spoken",
        cues=(
            SubCue(0.04, 3.80, "Come on, image generators\nhand you one flat JPEG"),
            SubCue(3.80, 5.52, "The second you zoom in on YouTube"),
            SubCue(5.52, 6.98, "it looks like a cheap slideshow"),
        ),
    ),
    ShotSpec(
        shot_id="s04_maya_layers",
        src_path=CLIPS_DIR / "d04_maya_layers.mp4",
        clip_name="d04_maya_layers",
        src_in=0.00,
        src_out=7.88,
        kind="spoken",
        cues=(
            SubCue(0.04, 0.96, "Not anymore"),
            SubCue(1.12, 3.12, "Native 4K, 14 ratios"),
            SubCue(3.24, 4.65, "Edit with 14 references"),
            SubCue(4.76, 7.76, "and one click splits it into\nfour transparent PNG layers"),
        ),
    ),
    ShotSpec(
        shot_id="s05_monitor_cutaway",
        src_path=WORK_DIR / "v2_monitor_cutaway.mp4",
        clip_name="v2_monitor_cutaway",
        src_in=0.00,
        src_out=4.80,
        kind="cutaway",
        cues=(),
    ),
    ShotSpec(
        shot_id="s06_sam_floored",
        src_path=CLIPS_DIR / "d05_sam_floored.mp4",
        clip_name="d05_sam_floored",
        src_in=0.00,
        src_out=6.05,
        kind="spoken",
        cues=(
            SubCue(0.04, 3.10, "Wait, those edges are\nalready cut out?"),
            SubCue(3.76, 5.72, "How much are we burning\nper episode?"),
        ),
    ),
    ShotSpec(
        shot_id="s07_maya_closer",
        src_path=CLIPS_DIR / "d06_maya_closer.mp4",
        clip_name="d06_maya_closer",
        src_in=0.00,
        src_out=7.05,
        kind="spoken",
        cues=(
            SubCue(0.04, 2.86, "Three tenths of a cent\nan image on TubeAPI"),
            SubCue(3.22, 4.22, "Go home, Sam"),
            SubCue(4.48, 6.32, "The Normandy intro is\nalready rendered"),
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
    for cand in (
        Path(r"C:\Projekte\marketing-graphics-forge\vendor\fonts\GeistMono-Bold.ttf"),
        Path(r"C:\Projekte\20261011 avatarity\output\frontier-tutorials\tutorial-1-basics-v3\assets\fonts\GeistMono-Bold.ttf"),
    ):
        if cand.exists():
            return cand
    return find_mono_font()


def render_white_subtitle_png(text: str, out_png: Path) -> Path:
    """Styled pure-white Montserrat ExtraBold subtitle with thick black outline & grounded soft shadow."""
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    font_path, weight = find_styled_sub_font()
    font_size = 54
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
    bottom_margin = int(H * 0.082)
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


def render_endcard_16x9(out_png: Path, subline: str) -> Path:
    """Stark obsidian #08090A NB 3 Studio end card (1920x1080) with subtle Slate Blue glow & ZERO trailing dots."""
    img = Image.new("RGBA", (W, H), (8, 9, 10, 255))

    font_path, _ = find_styled_sub_font()
    mono_path = find_geist_mono_bold()

    f_kicker = load_font(mono_path, 22)
    f_head = load_font(font_path, 134, 900)
    f_sub = load_font(font_path, 30, 500)
    f_cta = load_font(font_path, 46, 800)
    f_footer = load_font(mono_path, 21)

    cx = W // 2

    # Compute CTA geometry first so we can render a soft Slate Blue ambient glow behind it
    tmp = ImageDraw.Draw(img)
    cta = "tubeapi.io"
    cb = tmp.textbbox((0, 0), cta, font=f_cta)
    cw, ch = cb[2] - cb[0], cb[3] - cb[1]
    pad_x, pad_y = 92, 24
    rx0 = cx - (cw // 2 + pad_x)
    rx1 = cx + (cw // 2 + pad_x)
    ry0 = 640
    ry1 = ry0 + ch + pad_y * 2

    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gdraw = ImageDraw.Draw(glow)
    gdraw.rounded_rectangle([rx0 - 6, ry0 - 6, rx1 + 6, ry1 + 6], radius=20, fill=(122, 148, 176, 95))
    glow = glow.filter(ImageFilter.GaussianBlur(radius=28))
    img = Image.alpha_composite(img, glow)

    draw = ImageDraw.Draw(img)
    # Hairline editorial dividers (#1E232B)
    draw.line([(160, 124), (W - 160, 124)], fill=(30, 35, 43, 255), width=2)
    draw.line([(160, H - 124), (W - 160, H - 124)], fill=(30, 35, 43, 255), width=2)

    # Kicker (#7A94B0 Slate Blue)
    kicker = "NATIVE 4K  ·  14 RATIOS  ·  14-REF EDIT  ·  4-LAYER SPLIT"
    kb = draw.textbbox((0, 0), kicker, font=f_kicker)
    draw.text((cx - (kb[2] - kb[0]) // 2 - kb[0], 294), kicker, font=f_kicker, fill=(122, 148, 176, 255))

    # Main Title (ZERO trailing dots)
    title = "NB 3 STUDIO"
    hb = draw.textbbox((0, 0), title, font=f_head)
    draw.text((cx - (hb[2] - hb[0]) // 2 - hb[0], 354 - hb[1]), title, font=f_head, fill=(255, 255, 255, 255))

    # Subline
    sb = draw.textbbox((0, 0), subline, font=f_sub)
    draw.text((cx - (sb[2] - sb[0]) // 2 - sb[0], 548), subline, font=f_sub, fill=(207, 214, 223, 255))

    # Crisp pure-white rectangular CTA plate
    draw.rounded_rectangle([rx0, ry0, rx1, ry1], radius=14, fill=(255, 255, 255, 255))
    draw.text((cx - cw // 2 - cb[0], ry0 + pad_y - cb[1]), cta, font=f_cta, fill=(8, 9, 10, 255))

    # Mono footer
    footer = "Live now  ·  $0.0035 per image on Pro"
    fb = draw.textbbox((0, 0), footer, font=f_footer)
    draw.text((cx - (fb[2] - fb[0]) // 2 - fb[0], 786), footer, font=f_footer, fill=(156, 163, 175, 255))

    out_png.parent.mkdir(parents=True, exist_ok=True)
    img.convert("RGB").save(out_png)
    return out_png


def build_quiet_edit_suite_room_tone(duration_s: float) -> np.ndarray:
    """Synthesize a clean, subtle late-night studio air bed (-46.5 dBFS) so cuts never drop to digital zero."""
    rng = np.random.default_rng(20261209)
    n = int(round(duration_s * SR))
    white = rng.standard_normal((n, 2))
    # Warm low-passed studio air (65Hz - 1400Hz) with tiny stereo width
    sos = butter(2, [65.0, 1400.0], btype="bandpass", fs=SR, output="sos")
    bed = sosfiltfilt(sos, white, axis=0)
    # Correlate L/R gently (70% mono room, 30% stereo width)
    mid = 0.5 * (bed[:, 0] + bed[:, 1])
    bed[:, 0] = 0.72 * mid + 0.28 * bed[:, 0]
    bed[:, 1] = 0.72 * mid + 0.28 * bed[:, 1]
    cur_rms = float(np.sqrt(np.mean(bed**2)))
    target_rms = 10.0 ** (-46.5 / 20.0)
    if cur_rms > 1e-9:
        bed *= target_rms / cur_rms
    return apply_raised_cosine_fades(bed, fade_in_s=0.045, fade_out_s=0.140)


def build_cutaway_foley(duration_s: float) -> np.ndarray:
    """Crisp tactile UI mouse click at 0.32s + velvet low-frequency 3D depth separation air swell."""
    n = int(round(duration_s * SR))
    out = np.zeros((n, 2), dtype=np.float64)

    # 1. Tactile desktop mouse click at t=0.32s (18ms damped resonant transient)
    c0 = int(0.32 * SR)
    cn = int(0.022 * SR)
    tc = np.arange(cn) / SR
    rng = np.random.default_rng(77)
    click = (
        np.sin(2.0 * np.pi * 2450.0 * tc) * np.exp(-tc * 340.0) * 0.55
        + np.sin(2.0 * np.pi * 1120.0 * tc) * np.exp(-tc * 240.0) * 0.45
        + rng.standard_normal(cn) * np.exp(-tc * 520.0) * 0.28
    )
    click *= 0.20 / max(float(np.max(np.abs(click))), 1e-6)
    out[c0 : c0 + cn, 0] += click
    out[c0 : c0 + cn, 1] += click

    # 2. Velvet glass-plane air whoosh as the 4 layers split (t=0.45s -> 2.10s)
    w0 = int(0.45 * SR)
    wn = int(1.65 * SR)
    tw = np.arange(wn) / SR
    noise = rng.standard_normal((wn, 2))
    sos_air = butter(2, [110.0, 780.0], btype="bandpass", fs=SR, output="sos")
    air = sosfiltfilt(sos_air, noise, axis=0)
    env = np.sin(np.pi * np.clip(tw / 1.65, 0.0, 1.0)) ** 1.6
    # Subtle warm sub-thump under the split peak
    sub = np.sin(2.0 * np.pi * (82.0 - 26.0 * (tw / 1.65)) * tw) * (np.sin(np.pi * np.clip(tw / 1.65, 0.0, 1.0)) ** 2.2)
    air_rms = float(np.sqrt(np.mean(air**2))) or 1.0
    whoosh = (air / air_rms) * (10.0 ** (-22.0 / 20.0)) * env[:, None]
    whoosh[:, 0] += sub * 0.065
    whoosh[:, 1] += sub * 0.065
    out[w0 : w0 + wn] += whoosh

    # 3. Subtle second gentle lock-in breeze as camera snaps into 2.5D parallax (t=2.45s -> 3.45s)
    s0 = int(2.45 * SR)
    sn = int(1.00 * SR)
    ts = np.arange(sn) / SR
    n2 = rng.standard_normal((sn, 2))
    a2 = sosfiltfilt(sos_air, n2, axis=0)
    e2 = np.sin(np.pi * np.clip(ts / 1.00, 0.0, 1.0)) ** 1.8
    a2_rms = float(np.sqrt(np.mean(a2**2))) or 1.0
    out[s0 : s0 + sn] += (a2 / a2_rms) * (10.0 ** (-25.5 / 20.0)) * e2[:, None]

    return apply_raised_cosine_fades(out, fade_in_s=0.025, fade_out_s=0.045)


def render_shot_video(shot: ShotSpec, work_dir: Path, is_last_live: bool) -> tuple[Path, float]:
    dur = round(shot.src_out - shot.src_in, 4)
    out_seg = work_dir / f"{shot.shot_id}.mp4"

    cmd: list[str] = [
        "ffmpeg", "-y", "-v", "error",
        "-ss", f"{shot.src_in:.4f}",
        "-t", f"{dur:.4f}",
        "-i", str(shot.src_path),
    ]

    sub_pngs: list[tuple[SubCue, Path]] = []
    for idx, cue in enumerate(shot.cues):
        png = work_dir / f"{shot.shot_id}_sub_{idx:02d}.png"
        render_white_subtitle_png(cue.text, png)
        sub_pngs.append((cue, png))
        cmd.extend(["-loop", "1", "-t", f"{dur:.4f}", "-i", str(png)])

    fc_parts: list[str] = [
        f"[0:v]scale={W}:{H}:flags=lanczos,setsar=1,fps={FPS},format=rgba[base]"
    ]
    prev = "base"
    for idx, (cue, _) in enumerate(sub_pngs):
        in_idx = idx + 1
        nxt = f"v{idx}"
        fc_parts.append(
            f"[{prev}][{in_idx}:v]overlay=0:0:shortest=1:enable='between(t,{cue.rel_start:.3f},{cue.rel_end:.3f})'[{nxt}]"
        )
        prev = nxt

    if is_last_live:
        fade_st = max(0.0, dur - 0.16)
        fc_parts.append(f"[{prev}]fade=t=out:st={fade_st:.3f}:d=0.16,format=yuv420p[vout]")
    else:
        fc_parts.append(f"[{prev}]format=yuv420p[vout]")

    cmd.extend([
        "-filter_complex", ";".join(fc_parts),
        "-map", "[vout]",
        "-an",
        "-c:v", "libx264", "-profile:v", "high", "-crf", "15", "-preset", "medium", "-tune", "film",
        "-r", str(FPS),
        str(out_seg),
    ])
    subprocess.run(cmd, check=True)
    return out_seg, probe_duration(out_seg)


def render_endcard_video(work_dir: Path, subline: str) -> tuple[Path, float]:
    png = work_dir / "endcard_16x9.png"
    render_endcard_16x9(png, subline)
    out_seg = work_dir / "s99_endcard.mp4"
    subprocess.run(
        [
            "ffmpeg", "-y", "-v", "error",
            "-loop", "1", "-t", f"{ENDCARD_DUR:.3f}", "-i", str(png),
            "-vf", f"fps={FPS},fade=t=in:st=0:d=0.16,format=yuv420p",
            "-an",
            "-c:v", "libx264", "-profile:v", "high", "-crf", "15", "-preset", "medium",
            "-r", str(FPS),
            str(out_seg),
        ],
        check=True,
    )
    return out_seg, probe_duration(out_seg)


def build_qc_contact_sheet(mp4_path: Path, out_jpg: Path) -> None:
    dur = probe_duration(mp4_path)
    stamps = np.linspace(0.8, max(1.5, dur - 0.6), 16)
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
            d.rectangle([0, 0, 145, 30], fill=(0, 0, 0))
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

    with tempfile.TemporaryDirectory() as td:
        work = Path(td)
        seg_paths: list[Path] = []
        timeline_rows: list[dict[str, Any]] = []
        cursor = 0.0

        for idx, shot in enumerate(SHOTS):
            seg_path, exact_dur = render_shot_video(shot, work, is_last_live=(idx == len(SHOTS) - 1))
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
        ec_path, ec_dur = render_endcard_video(work, "Four transparent PNG depth layers in one click")
        seg_paths.append(ec_path)
        total_dur = cursor + ec_dur

        concat_txt = work / "concat.txt"
        concat_txt.write_text("\n".join(f"file '{p.as_posix()}'" for p in seg_paths), encoding="utf-8")
        video_silent = work / "video_silent.mp4"
        subprocess.run(
            ["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(concat_txt), "-c", "copy", str(video_silent)],
            check=True,
        )

        # Broadcast stereo mix: pure Demucs dialogue + subtle quiet edit-suite room tone + crisp monitor split foley
        total_samples = int(round(total_dur * SR))
        mix = np.zeros((total_samples, 2), dtype=np.float64)

        room_tone = build_quiet_edit_suite_room_tone(dialogue_end_s)
        n_rt = min(len(room_tone), total_samples)
        mix[:n_rt] += room_tone[:n_rt]

        for shot, row in zip(SHOTS, timeline_rows):
            dst_start = int(round(row["tl_start"] * SR))
            dst_len = int(round(row["dur"] * SR))
            if shot.kind == "spoken":
                voc = read_stereo_f64(VOCALS_DIR / f"{shot.clip_name}_vocals.wav")
                s0 = int(round(shot.src_in * SR))
                s1 = min(len(voc), s0 + dst_len)
                seg = voc[s0:s1].copy()
                sos_hp = butter(2, 80.0, btype="highpass", fs=SR, output="sos")
                seg = sosfiltfilt(sos_hp, seg, axis=0)
                seg = level_rms(seg, target_dbfs=-16.5)
                seg = apply_raised_cosine_fades(seg, fade_in_s=0.018, fade_out_s=0.028)
            else:
                seg = build_cutaway_foley(row["dur"])

            n_copy = min(len(seg), total_samples - dst_start)
            if n_copy > 0:
                mix[dst_start : dst_start + n_copy] += seg[:n_copy]

        stats = normalize_lufs_and_mux(
            video_silent=video_silent,
            mix_stereo=mix,
            out_mp4=OUT_MP4,
            target_lufs=-14.0,
        )

    qc_jpg = QA_DIR / "02_nb3_studio_drama_qc.jpg"
    build_qc_contact_sheet(OUT_MP4, qc_jpg)

    manifest = {
        "title": "The 3 AM Edit-Suite Breakdown — NB 3 Studio",
        "output": str(OUT_MP4),
        "qc_sheet": str(qc_jpg),
        "resolution": f"{W}x{H}",
        "fps": FPS,
        "audio_stats": stats,
        "timeline": timeline_rows,
        "endcard_start_s": round(dialogue_end_s, 3),
        "total_duration_s": round(total_dur, 3),
    }
    (QA_DIR / "02_nb3_studio_drama_manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(json.dumps(manifest, indent=2))


if __name__ == "__main__":
    main()
