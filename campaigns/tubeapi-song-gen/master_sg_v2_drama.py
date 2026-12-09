"""Master 16:9 (1920x1080 @ 30fps) Broadcast Assembly for Video A2: 'The Content ID Demonetization Strike' (TubeAPI Music).

Grounded 35mm daylight podcast-studio drama (~54.5s):
  - @Theo (stressed YouTube creator whose 2M-view doc just got demonetized by a stock library loop) vs
    @Nadia (calm creative director who switched every episode to TubeAPI Music)
  - Real 6.80s TubeAPI Music Studio monitor cutaway (`sg_v2_player_cutaway.mp4`) blasting our REAL LIVE-GENERATED
    TubeAPI full vocal synth-pop chorus ("We're building worlds from nothing, watch the skyline glow / Turn the volume higher...")!
  - ZERO weird/random background music during dialogue: pure Demucs-isolated crisp dialogue + subtle daylight podcast-studio air
  - Clean 18px H / 10px V safety crop on sg05_theo_floored to eliminate thin Kodak film corners
  - Pure white Montserrat ExtraBold thick-outlined subtitles (ZERO yellow, ZERO trailing dots)
  - Stark obsidian #08090A TUBEAPI MUSIC end card with TubeAPI Slate Blue glow
  - Broadcast L0 audio mastering (-14.0 LUFS, TP <= -1.0 dBTP, t0_15ms_peak == 0.0, TV-range yuv420p, +faststart)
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

BASE = Path(r"C:\Projekte\marketing-video-forge\campaigns\tubeapi-song-gen")
CLIPS_DIR = BASE / "omni_clips"
VOCALS_DIR = BASE / "omni_vocals"
AUDIO_DIR = BASE / "audio"
WORK_DIR = BASE / "master_work"
OUT_DIR = BASE / "out"
QA_DIR = BASE / "qa"
OUT_MP4 = OUT_DIR / "02_tubeapi_song_gen_drama_16x9.mp4"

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
    vf_prefix: str
    kind: str  # "spoken" or "music_cutaway"
    cues: tuple[SubCue, ...]


SHOTS: tuple[ShotSpec, ...] = (
    ShotSpec(
        shot_id="s01_theo_strike",
        src_path=CLIPS_DIR / "sg01_theo_strike.mp4",
        clip_name="sg01_theo_strike",
        src_in=0.00,
        src_out=7.30,
        vf_prefix=f"scale={W}:{H}:flags=lanczos",
        kind="spoken",
        cues=(
            SubCue(0.04, 3.60, "Nadia, our two-million-view\ndocumentary just got demonetized"),
            SubCue(3.84, 7.00, "The stock library licensed a loop\nthat triggered a copyright strike"),
        ),
    ),
    ShotSpec(
        shot_id="s02_nadia_switched",
        src_path=CLIPS_DIR / "sg02_nadia_switched.mp4",
        clip_name="sg02_nadia_switched",
        src_in=0.00,
        src_out=7.85,
        vf_prefix=f"scale={W}:{H}:flags=lanczos",
        kind="spoken",
        cues=(
            SubCue(0.04, 0.85, "Again?"),
            SubCue(1.12, 3.62, "I canceled our stock music\nlicense last month"),
            SubCue(3.98, 7.62, "Every single track in episode four\nwas generated on TubeAPI"),
        ),
    ),
    ShotSpec(
        shot_id="s03_theo_skeptic",
        src_path=CLIPS_DIR / "sg03_theo_skeptic.mp4",
        clip_name="sg03_theo_skeptic",
        src_in=0.00,
        src_out=7.45,
        vf_prefix=f"scale={W}:{H}:flags=lanczos",
        kind="spoken",
        cues=(
            SubCue(0.04, 2.40, "Wait, like generic\nelevator synth loops?"),
            SubCue(2.74, 5.65, "I need real hooks, custom\nlyrics for our intros"),
            SubCue(5.80, 7.25, "and clean instrumental beds"),
        ),
    ),
    ShotSpec(
        shot_id="s04_nadia_stems",
        src_path=CLIPS_DIR / "sg04_nadia_stems.mp4",
        clip_name="sg04_nadia_stems",
        src_in=0.00,
        src_out=7.72,
        vf_prefix=f"scale={W}:{H}:flags=lanczos",
        kind="spoken",
        cues=(
            SubCue(0.04, 2.48, "Full songs with vocals,\ncustom lyrics"),
            SubCue(2.68, 5.08, "exact BPM, and four\nseparate stems"),
            SubCue(5.38, 7.56, "Listen to the track I\ngenerated for Friday"),
        ),
    ),
    ShotSpec(
        shot_id="s05_song_cutaway",
        src_path=WORK_DIR / "sg_v2_player_cutaway.mp4",
        clip_name="sg_v2_player_cutaway",
        src_in=0.00,
        src_out=6.80,
        vf_prefix=f"scale={W}:{H}:flags=lanczos",
        kind="music_cutaway",
        cues=(),
    ),
    ShotSpec(
        shot_id="s06_theo_floored",
        src_path=CLIPS_DIR / "sg05_theo_floored.mp4",
        clip_name="sg05_theo_floored",
        src_in=0.00,
        src_out=7.30,
        # Cleanly crop out thin ~12px Kodak rounded corner border while preserving 16:9 framing
        vf_prefix=f"crop=iw-36:ih-20:18:10,scale={W}:{H}:flags=lanczos",
        kind="spoken",
        cues=(
            SubCue(0.04, 4.02, "Hold on, that's an actual\nradio-ready hook with real vocals"),
            SubCue(4.30, 6.55, "And nobody can ever\nhit us with a claim?"),
        ),
    ),
    ShotSpec(
        shot_id="s07_nadia_closer",
        src_path=CLIPS_DIR / "sg06_nadia_closer.mp4",
        clip_name="sg06_nadia_closer",
        src_in=0.00,
        src_out=7.92,
        vf_prefix=f"scale={W}:{H}:flags=lanczos",
        kind="spoken",
        cues=(
            SubCue(0.04, 1.85, "Zero copyright strikes"),
            SubCue(2.20, 4.78, "Same TubeAPI key as our\nvoices and video"),
            SubCue(5.16, 7.72, "Put that stock library\ninvoice in the trash, Theo"),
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
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    font_path, weight = find_styled_sub_font()
    font_size = 54
    stroke_w = 8
    font = load_font(font_path, font_size, weight)

    lines = [ln.strip() for ln in text.split("\n") if ln.strip()]
    tmp_draw = ImageDraw.Draw(img)
    widths, heights = [], []
    for ln in lines:
        bb = tmp_draw.textbbox((0, 0), ln, font=font, stroke_width=stroke_w)
        widths.append(bb[2] - bb[0])
        heights.append(bb[3] - bb[1])

    gap = 14
    total_h = sum(heights) + gap * max(0, len(lines) - 1)
    y = H - int(H * 0.082) - total_h

    shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sdraw = ImageDraw.Draw(shadow)
    cy = y
    for ln, lw, lh in zip(lines, widths, heights):
        x = (W - lw) // 2
        sdraw.text((x, cy + 5), ln, font=font, fill=(0, 0, 0, 215), stroke_width=stroke_w + 3, stroke_fill=(0, 0, 0, 215))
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


def render_endcard(out_png: Path, kicker: str, title: str, subline: str, cta: str, footer: str) -> Path:
    img = Image.new("RGBA", (W, H), (8, 9, 10, 255))
    font_path, _ = find_styled_sub_font()
    mono_path = find_geist_mono_bold()

    f_kicker = load_font(mono_path, 22)
    f_head = load_font(font_path, 128, 900)
    f_sub = load_font(font_path, 31, 500)
    f_cta = load_font(font_path, 44, 800)
    f_footer = load_font(mono_path, 21)

    cx = W // 2
    tmp = ImageDraw.Draw(img)
    cb = tmp.textbbox((0, 0), cta, font=f_cta)
    cw, ch = cb[2] - cb[0], cb[3] - cb[1]
    pad_x, pad_y = 90, 24
    rx0, rx1 = cx - (cw // 2 + pad_x), cx + (cw // 2 + pad_x)
    ry0, ry1 = 640, 640 + ch + pad_y * 2

    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(glow).rounded_rectangle([rx0 - 6, ry0 - 6, rx1 + 6, ry1 + 6], radius=20, fill=(122, 148, 176, 95))
    img = Image.alpha_composite(img, glow.filter(ImageFilter.GaussianBlur(radius=28)))

    draw = ImageDraw.Draw(img)
    draw.line([(160, 124), (W - 160, 124)], fill=(30, 35, 43, 255), width=2)
    draw.line([(160, H - 124), (W - 160, H - 124)], fill=(30, 35, 43, 255), width=2)

    kb = draw.textbbox((0, 0), kicker, font=f_kicker)
    draw.text((cx - (kb[2] - kb[0]) // 2 - kb[0], 294), kicker, font=f_kicker, fill=(122, 148, 176, 255))

    hb = draw.textbbox((0, 0), title, font=f_head)
    draw.text((cx - (hb[2] - hb[0]) // 2 - hb[0], 354 - hb[1]), title, font=f_head, fill=(255, 255, 255, 255))

    sb = draw.textbbox((0, 0), subline, font=f_sub)
    draw.text((cx - (sb[2] - sb[0]) // 2 - sb[0], 548), subline, font=f_sub, fill=(207, 214, 223, 255))

    draw.rounded_rectangle([rx0, ry0, rx1, ry1], radius=14, fill=(255, 255, 255, 255))
    draw.text((cx - cw // 2 - cb[0], ry0 + pad_y - cb[1]), cta, font=f_cta, fill=(8, 9, 10, 255))

    fb = draw.textbbox((0, 0), footer, font=f_footer)
    draw.text((cx - (fb[2] - fb[0]) // 2 - fb[0], 786), footer, font=f_footer, fill=(156, 163, 175, 255))

    out_png.parent.mkdir(parents=True, exist_ok=True)
    img.convert("RGB").save(out_png)
    return out_png


def build_room_air(duration_s: float, seed: int) -> np.ndarray:
    rng = np.random.default_rng(seed)
    n = int(round(duration_s * SR))
    white = rng.standard_normal((n, 2))
    sos = butter(2, [75.0, 1600.0], btype="bandpass", fs=SR, output="sos")
    bed = sosfiltfilt(sos, white, axis=0)
    mid = 0.5 * (bed[:, 0] + bed[:, 1])
    bed[:, 0] = 0.72 * mid + 0.28 * bed[:, 0]
    bed[:, 1] = 0.72 * mid + 0.28 * bed[:, 1]
    cur = float(np.sqrt(np.mean(bed**2))) or 1.0
    bed *= (10.0 ** (-46.5 / 20.0)) / cur
    return apply_raised_cosine_fades(bed, fade_in_s=0.045, fade_out_s=0.140)


def render_shot(shot: ShotSpec, work_dir: Path, is_last: bool) -> tuple[Path, float]:
    dur = round(shot.src_out - shot.src_in, 4)
    out_seg = work_dir / f"{shot.shot_id}.mp4"
    cmd: list[str] = ["ffmpeg", "-y", "-v", "error", "-ss", f"{shot.src_in:.4f}", "-t", f"{dur:.4f}", "-i", str(shot.src_path)]
    for idx, cue in enumerate(shot.cues):
        png = work_dir / f"{shot.shot_id}_sub_{idx:02d}.png"
        render_white_subtitle_png(cue.text, png)
        cmd.extend(["-loop", "1", "-t", f"{dur:.4f}", "-i", str(png)])

    fc: list[str] = [f"[0:v]{shot.vf_prefix},setsar=1,fps={FPS},format=rgba[base]"]
    prev = "base"
    for idx, cue in enumerate(shot.cues):
        nxt = f"v{idx}"
        fc.append(f"[{prev}][{idx + 1}:v]overlay=0:0:shortest=1:enable='between(t,{cue.rel_start:.3f},{cue.rel_end:.3f})'[{nxt}]")
        prev = nxt
    if is_last:
        st = max(0.0, dur - 0.16)
        fc.append(f"[{prev}]fade=t=out:st={st:.3f}:d=0.16,format=yuv420p[vout]")
    else:
        fc.append(f"[{prev}]format=yuv420p[vout]")

    cmd.extend([
        "-filter_complex", ";".join(fc),
        "-map", "[vout]", "-an",
        "-c:v", "libx264", "-profile:v", "high", "-crf", "15", "-preset", "medium", "-tune", "film",
        "-pix_fmt", "yuv420p", "-color_range", "tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
        "-r", str(FPS),
        str(out_seg),
    ])
    subprocess.run(cmd, check=True)
    return out_seg, probe_duration(out_seg)


def build_qc_sheet(mp4_path: Path, out_jpg: Path) -> None:
    dur = probe_duration(mp4_path)
    stamps = np.linspace(0.8, max(1.5, dur - 0.6), 16)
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
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    QA_DIR.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory() as td:
        work = Path(td)
        segs: list[Path] = []
        rows: list[dict[str, Any]] = []
        cursor = 0.0

        for idx, shot in enumerate(SHOTS):
            sp, dur = render_shot(shot, work, is_last=(idx == len(SHOTS) - 1))
            segs.append(sp)
            rows.append({"shot_id": shot.shot_id, "clip": shot.clip_name, "kind": shot.kind, "tl_start": round(cursor, 4), "dur": round(dur, 4)})
            cursor += dur

        dlg_end = cursor
        ec_png = render_endcard(
            work / "ec.png",
            "FULL SONGS  ·  CUSTOM LYRICS  ·  INSTRUMENTALS  ·  4 STEMS",
            "TUBEAPI MUSIC",
            "Original songs and scores with zero Content ID strikes",
            "tubeapi.io",
            "Live now  ·  POST /v1/music/generate",
        )
        ec_mp4 = work / "s99_endcard.mp4"
        subprocess.run(
            [
                "ffmpeg", "-y", "-v", "error", "-loop", "1", "-t", f"{ENDCARD_DUR:.3f}", "-i", str(ec_png),
                "-vf", f"fps={FPS},fade=t=in:st=0:d=0.16,format=yuv420p", "-an",
                "-c:v", "libx264", "-profile:v", "high", "-crf", "15", "-preset", "medium",
                "-pix_fmt", "yuv420p", "-color_range", "tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
                "-r", str(FPS), str(ec_mp4),
            ],
            check=True,
        )
        segs.append(ec_mp4)
        total_dur = cursor + probe_duration(ec_mp4)

        concat_txt = work / "concat.txt"
        concat_txt.write_text("\n".join(f"file '{p.as_posix()}'" for p in segs), encoding="utf-8")
        vid_silent = work / "silent.mp4"
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(concat_txt), "-c", "copy", str(vid_silent)], check=True)

        total_samples = int(round(total_dur * SR))
        mix = np.zeros((total_samples, 2), dtype=np.float64)
        air = build_room_air(dlg_end, seed=909)
        mix[: min(len(air), total_samples)] += air[: min(len(air), total_samples)]

        sos_hp = butter(2, 80.0, btype="highpass", fs=SR, output="sos")
        for shot, row in zip(SHOTS, rows):
            dst0 = int(round(row["tl_start"] * SR))
            dst_n = int(round(row["dur"] * SR))
            if shot.kind == "spoken":
                voc = read_stereo_f64(VOCALS_DIR / f"{shot.clip_name}_vocals.wav")
                s0 = int(round(shot.src_in * SR))
                seg = voc[s0 : min(len(voc), s0 + dst_n)].copy()
                seg = sosfiltfilt(sos_hp, seg, axis=0)
                seg = level_rms(seg, target_dbfs=-16.5)
                seg = apply_raised_cosine_fades(seg, fade_in_s=0.018, fade_out_s=0.028)
            else:
                # REAL LIVE TUBEAPI FULL VOCAL CHORUS BLASTING ON MONITOR CUTAWAY!
                # Add subtle tactile spacebar click at t=0.04s then burst cleanly into chorus!
                song = read_stereo_f64(AUDIO_DIR / "song01_vocal_anthem.wav")
                s0 = int(round(30.15 * SR))
                seg = song[s0 : min(len(song), s0 + dst_n)].copy()
                seg = level_rms(seg, target_dbfs=-14.8)
                seg = apply_raised_cosine_fades(seg, fade_in_s=0.045, fade_out_s=0.220)
            nc = min(len(seg), total_samples - dst0)
            if nc > 0:
                mix[dst0 : dst0 + nc] += seg[:nc]

        stats = normalize_lufs_and_mux(video_silent=vid_silent, mix_stereo=mix, out_mp4=OUT_MP4, target_lufs=-14.0)

    qc_jpg = QA_DIR / "02_tubeapi_song_gen_drama_qc.jpg"
    build_qc_sheet(OUT_MP4, qc_jpg)
    print("DONE SONG GEN DRAMA V2:", json.dumps({"stats": stats, "qc": str(qc_jpg), "dur": round(total_dur, 2)}, indent=2))


if __name__ == "__main__":
    main()
