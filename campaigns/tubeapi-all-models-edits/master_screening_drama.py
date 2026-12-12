"""Video 3 (Gen 10 Rebuild) — Story-Driven Multi-Character PS2 Screening Room Comedy: "THE FLAWLESS EDIT"
(`03_tubeapi_footage_analysis_screening_ps2_16x9.mp4`)
Directly modeled on Konrad's favorite Dec 4 multi-character deadpan ping-pong cadence (Rule §30):
  - Brand-new 2003 PS2 Private Hollywood Screening Room world & 3 fresh characters (Claire, Chad, Viktor — §19)
  - 6-scene escalating Rule-of-Three story arc + final reversal twist where a total stranger immediately
    understands EVERY core capability of TubeAPI Footage Analysis (watches video frames, listens to audio mix,
    catches repeated B-roll, returns exact timestamps in 10 seconds via API!)
  - 100% raw native Omni 1.2 Flash acting & real screening-room projector hum (§25)
  - `stitch_dialogue_clips_crossfaded()` (220ms equal-power J/L overlaps + `[AUDIO_DROPOUT_FAIL]` check, §26)
  - `build_real_ambience_loop()` extracting continuous real recorded screening-room projector air (ZERO synthetic noise!)
  - Zero-pumping `duck_and_carve_music_under_voice()` (`bridge_gap_s=2.8`, `release_ms=1050`, `max_duck_swing_db=6.5`,
    `[AUDIO_PUMP_FAIL]` check, §20) over `still love you (Slowed)` (§14) blooming cleanly on the popcorn twist!
"""
from __future__ import annotations

import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(r"C:\Projekte\marketing-video-forge\tools")))
from viral_master_lib import (  # noqa: E402
    FPS,
    SR,
    apply_raised_cosine_fades,
    build_real_ambience_loop,
    duck_and_carve_music_under_voice,
    find_bold_font,
    find_mono_font,
    find_regular_font,
    level_rms,
    normalize_lufs_and_mux,
    probe_duration,
    read_stereo_f64,
    render_styled_subtitle_png,
    stitch_dialogue_clips_crossfaded,
)

BASE = Path(r"C:\Projekte\marketing-video-forge\campaigns\tubeapi-all-models-edits")
CLIPS_DIR = BASE / "ps2_screening_v2"
OUT_DIR = BASE / "out"
QA_DIR = BASE / "qa"
PS2_BGM_WAV = Path(r"C:\Projekte\marketing-video-forge\assets\music\ps2_drama_still_love_you_slowed.wav")
OUT_MP4 = OUT_DIR / "03_tubeapi_footage_analysis_screening_ps2_16x9.mp4"

W, H = 1920, 1080
ENDCARD_DUR = 3.20

CLIPS_PLAN = [
    {
        "clip": "scr2_01_setup.mp4",
        "t_in": 0.00,
        "dur": 7.82,
        "cams": [(0.00, 7.82, 1.00, 0.50, 0.50)],
        "subs": [
            (0.00, 1.56, "You checked the whole final cut?"),
            (2.20, 3.65, "Every frame. Flawless."),
            (4.35, 6.18, "I ran TubeAPI Footage Analysis."),
            (6.95, 7.72, "Never heard of it."),
        ],
    },
    {
        "clip": "scr2_02_boom_mic.mp4",
        "t_in": 0.00,
        "dur": 7.90,
        "cams": [(0.00, 7.90, 1.00, 0.50, 0.50)],
        "subs": [
            (0.00, 3.55, "At 14 seconds, a boom mic drops into a medieval battle."),
            (3.68, 4.86, "Historical weather balloon."),
            (5.26, 6.62, "Hmm. Bold choice."),
            (7.06, 7.76, "Viktor?!"),
        ],
    },
    {
        "clip": "scr2_03_audio_jazz.mp4",
        "t_in": 0.00,
        "dur": 7.86,
        "cams": [(0.00, 7.86, 1.00, 0.50, 0.50)],
        "subs": [
            (0.00, 3.04, "At 42 seconds, the music drowns the voice mid-word."),
            (3.06, 3.85, "Experimental jazz."),
            (4.06, 5.28, "It's a finance tutorial!"),
            (5.88, 7.66, "Hmm. Keeps them guessing."),
        ],
    },
    {
        "clip": "scr2_04_horse_vacuum.mp4",
        "t_in": 0.00,
        "dur": 6.85,
        "cams": [(0.00, 6.85, 1.00, 0.50, 0.50)],
        "subs": [
            (0.00, 2.15, "Same horse clip repeated four times!"),
            (2.50, 3.80, "Exact timestamps in ten seconds!"),
            (3.82, 5.10, "That horse is the main character."),
            (5.40, 6.50, "It's a vacuum commercial!"),
        ],
    },
    {
        "clip": "scr2_05_automated.mp4",
        "t_in": 0.00,
        "dur": 7.85,
        "cams": [(0.00, 7.85, 1.00, 0.50, 0.50)],
        "subs": [
            (0.00, 3.08, "Viktor, TubeAPI found 12 bugs in 10 seconds!"),
            (3.64, 4.14, "Fire him!"),
            (4.36, 6.38, "Already automated his job with TubeAPI."),
            (6.58, 7.72, "Wait, you're firing me?!"),
        ],
    },
    {
        "clip": "scr2_06_popcorn_dolly.mp4",
        "t_in": 0.00,
        "dur": 8.00,  # Smooth continuous camera dolly past Claire & Chad onto Viktor + crisp popcorn crunch!
        "cams": [(0.00, 8.00, 1.00, 0.50, 0.50)],
        "subs": [
            (0.00, 0.65, "Hmm."),
            (1.72, 3.40, "I replaced myself last Tuesday."),
            (4.02, 4.96, "Then who are you?!"),
            (5.44, 6.68, "Just here for the free popcorn."),
        ],
    },
]


def render_obsidian_endcard(out_png: Path) -> Path:
    img = Image.new("RGB", (W, H), (8, 9, 10))
    d = ImageDraw.Draw(img)
    d.rectangle([160, 124, W - 160, 126], fill=(30, 35, 43))
    d.rectangle([160, H - 126, W - 160, H - 124], fill=(30, 35, 43))

    f_kick = ImageFont.truetype(str(find_mono_font()), 28)
    f_hero = ImageFont.truetype(str(find_bold_font()), 124)
    f_sub = ImageFont.truetype(str(find_regular_font()), 35)
    f_cta = ImageFont.truetype(str(find_bold_font()), 42)
    f_foot = ImageFont.truetype(str(find_mono_font()), 26)
    cx = W // 2

    def center(y: int, txt: str, font: ImageFont.FreeTypeFont, col: tuple[int, int, int]) -> None:
        bb = d.textbbox((0, 0), txt, font=font)
        d.text((cx - (bb[2] - bb[0]) // 2, y), txt, font=font, fill=col)

    center(226, "FOOTAGE ANALYSIS API  ·  EVERY FRAME & SOUND", f_kick, (148, 174, 202))
    center(296, "TUBEAPI", f_hero, (255, 255, 255))
    center(458, "Catches visual bugs, audio mix issues, and repeated clips in seconds", f_sub, (214, 221, 230))

    cta = "Try free at tubeapi.io"
    bb = d.textbbox((0, 0), cta, font=f_cta)
    pw = (bb[2] - bb[0]) + 150
    ph = 92
    y_cta = 562
    d.rounded_rectangle([cx - pw // 2, y_cta, cx + pw // 2, y_cta + ph], radius=14, fill=(255, 255, 255))
    d.text((cx - (bb[2] - bb[0]) // 2, y_cta + (ph - (bb[3] - bb[1])) // 2 - 4), cta, font=f_cta, fill=(8, 9, 10))

    center(706, "VEO · SEEDANCE · NANO BANANA 3 · VOICE · SONG GEN · VIDEO QC", f_foot, (196, 210, 224))
    img.save(out_png)
    return out_png


def render_clip_with_subs(
    src_mp4: Path,
    t_in: float,
    dur: float,
    subs: list[tuple[float, float, str]],
    cams: list[tuple[float, float, float, float, float]],
    out_mp4: Path,
    work: Path,
    tag: str,
) -> None:
    inputs = ["-ss", f"{t_in:.4f}", "-t", f"{dur:.4f}", "-i", str(src_mp4)]
    filter_parts = [f"[0:v]scale={W}:{H}:flags=lanczos,setsar=1,fps={FPS},format=rgba[v0]"]
    prev = "[v0]"
    for idx, (s0, s1, txt) in enumerate(subs, 1):
        png = work / f"{tag}_sub_{idx}.png"
        render_styled_subtitle_png(txt, W, H, png, font_size=50)
        inputs += ["-loop", "1", "-t", f"{dur:.4f}", "-i", str(png)]
        nxt = f"[v{idx}]"
        filter_parts.append(f"{prev}[{idx}:v]overlay=0:0:enable='between(t,{s0:.3f},{s1:.3f})'{nxt}")
        prev = nxt
    filter_parts.append(f"{prev}format=yuv420p[vout]")

    subprocess.run(
        [
            "ffmpeg", "-y", "-v", "error", *inputs,
            "-filter_complex", ";".join(filter_parts),
            "-map", "[vout]", "-an",
            "-c:v", "libx264", "-profile:v", "high", "-crf", "15", "-preset", "fast",
            "-pix_fmt", "yuv420p", "-color_range", "tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
            "-r", str(FPS), str(out_mp4),
        ],
        check=True,
    )


def build_qc_sheet(mp4_path: Path, out_jpg: Path) -> None:
    dur = probe_duration(mp4_path)
    stamps = np.linspace(0.50, max(1.2, dur - 0.45), 16)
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
        seg_files: list[Path] = []
        clip_evs: list[dict] = []
        cursor = 0.0

        for idx, item in enumerate(CLIPS_PLAN, 1):
            seg_mp4 = work / f"seg_{idx:02d}.mp4"
            src = CLIPS_DIR / item["clip"]
            render_clip_with_subs(src, float(item["t_in"]), float(item["dur"]), item["subs"], item["cams"], seg_mp4, work, f"c{idx}")
            actual_dur = probe_duration(seg_mp4)
            clip_evs.append({"src": src, "t_in": float(item["t_in"]), "t0": cursor, "dur": actual_dur})
            seg_files.append(seg_mp4)
            cursor += actual_dur

        ec_png = render_obsidian_endcard(work / "ec.png")
        ec_mp4 = work / "seg_ec.mp4"
        subprocess.run(
            [
                "ffmpeg", "-y", "-v", "error", "-loop", "1", "-t", f"{ENDCARD_DUR:.4f}", "-i", str(ec_png),
                "-vf", f"fps={FPS},fade=t=in:st=0:d=0.16,format=yuv420p", "-an",
                "-c:v", "libx264", "-profile:v", "high", "-crf", "15", "-preset", "medium",
                "-pix_fmt", "yuv420p", "-color_range", "tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
                "-r", str(FPS), str(ec_mp4),
            ],
            check=True,
        )
        seg_files.append(ec_mp4)
        ec_t0 = cursor

        concat_txt = work / "concat.txt"
        concat_txt.write_text("\n".join(f"file '{p.as_posix()}'" for p in seg_files) + "\n", encoding="utf-8")
        vid_silent = work / "silent.mp4"
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(concat_txt), "-c", "copy", str(vid_silent)], check=True)

        total_dur = probe_duration(vid_silent)
        n_tot = int(round(total_dur * SR))

        # Rule §32 (Gen 11): Ultra-clean quiet studio room tone from scr2_04 (ZERO projector clicking/rolling noise!)
        room_bed = build_real_ambience_loop(
            CLIPS_DIR / "scr2_04_horse_vacuum.mp4",
            t_start=7.02,
            t_end=7.96,
            target_dur_s=ec_t0 + 0.85,
            target_dbfs=-44.0,
            xfade_s=0.30,
            fade_in_s=0.20,
            fade_out_s=0.85,
        )

        # Gen 9: 220ms equal-power J/L overlaps + `[AUDIO_DROPOUT_FAIL]` boundary guard
        voice_bus, xfade_stats = stitch_dialogue_clips_crossfaded(
            clip_evs,
            n_tot,
            xfade_s=0.22,
            target_voice_dbfs=-15.5,
            ambience_bed=room_bed,
            ambience_end_s=ec_t0 + 0.85,
            check_dropouts=True,
        )

        bgm_raw = read_stereo_f64(PS2_BGM_WAV)
        bgm_start = int(0.8 * SR)
        bgm = bgm_raw[bgm_start : bgm_start + n_tot].copy()
        if len(bgm) < n_tot:
            pad = np.zeros((n_tot, 2), dtype=np.float64)
            pad[: len(bgm)] = bgm
            bgm = pad
        bgm = level_rms(bgm, target_dbfs=-22.0)
        bgm = apply_raised_cosine_fades(bgm, fade_in_s=0.35, fade_out_s=1.25)

        # Gen 8: Zero-pumping dialogue-bridged dB-space music ducking + `[AUDIO_PUMP_FAIL]` check
        bgm_carved, snr_stats = duck_and_carve_music_under_voice(
            voice_bus,
            bgm,
            music_under_vo_db=-14.6,
            eq_carve_db=-5.0,
            attack_ms=50.0,
            release_ms=1050.0,
            bridge_gap_s=2.8,
            max_duck_swing_db=6.0,
            min_required_snr_db=14.5,
        )

        # Smooth bloom starting right as Viktor delivers "free popcorn" -> full 1.6s deadpan chew -> obsidian end card!
        bloom_t0 = ec_t0 - 1.35
        ea = int(round(bloom_t0 * SR))
        if ea < n_tot:
            ramp_n = min(int(1.25 * SR), n_tot - ea)
            bloom = np.ones(n_tot, dtype=np.float64)
            bloom[ea : ea + ramp_n] = 1.0 + 0.40 * 0.5 * (1.0 - np.cos(np.pi * np.linspace(0.0, 1.0, ramp_n)))
            bloom[ea + ramp_n :] = 1.40
            bgm_carved *= bloom[:, None]

        mix = voice_bus + bgm_carved
        stats = normalize_lufs_and_mux(video_silent=vid_silent, mix_stereo=mix, out_mp4=OUT_MP4, target_lufs=-14.0)

    dl = Path(r"C:\Users\konra\Downloads\tubeapi_all_models_edits\03_tubeapi_footage_analysis_screening_ps2_16x9.mp4")
    dl.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(OUT_MP4, dl)

    qc_jpg = QA_DIR / "03_screening_ps2_qc.jpg"
    build_qc_sheet(OUT_MP4, qc_jpg)
    aud_mp3 = QA_DIR / "03_screening_ps2_audition.mp3"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(OUT_MP4), "-vn", "-c:a", "libmp3lame", "-b:a", "192k", str(aud_mp3)], check=True)
    print("DONE PS2 SCREENING ROOM:", json.dumps({"stats": stats, "snr": snr_stats, "xfade": xfade_stats, "dur": round(total_dur, 2), "qc": str(qc_jpg)}, indent=2))


if __name__ == "__main__":
    main()
