"""Video 3 — Original PS2 Footage Analysis Comedy: "THE COURTROOM ALIBI"
(`03_tubeapi_footage_analysis_courtroom_ps2_16x9.mp4`)
Built from frame 1 with EVERY Gen 8 & Gen 9 pipeline invariant:
  - 100% original 2003 PS2 Oak Courtroom world & 4 fresh characters (Vinny Slick, Prosecutor Irene + CRT cart,
    Gino the Lasagna Chef, Judge Hammerstein — ZERO recycled sets/casts §19!)
  - 100% diegetic proof: wheeled courtroom CRT TV cart displaying spelling-exact TubeAPI Footage Analysis timestamps (§24)
  - 100% raw native Omni 1.2 Flash acting + physical foley (briefcase slam, CRT glass taps, mic sweat laugh, double gavel)
  - `stitch_dialogue_clips_crossfaded()` (180ms equal-power J/L overlaps + `[AUDIO_DROPOUT_FAIL]` check, §26)
  - `build_real_ambience_loop()` extracting continuous real recorded courtroom air from our own clip (ZERO synthetic noise!)
  - Zero-pumping `duck_and_carve_music_under_voice()` (`bridge_gap_s=2.8`, `release_ms=1050`, `max_duck_swing_db=6.5`,
    `[AUDIO_PUMP_FAIL]` check, §20) over signature `still love you (Slowed)` (§14) blooming cleanly after the double gavel!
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
CLIPS_DIR = BASE / "ps2_clips"
WORK_DIR = BASE / "work_court"
OUT_DIR = BASE / "out"
QA_DIR = BASE / "qa"
PS2_BGM_WAV = Path(r"C:\Projekte\marketing-video-forge\assets\music\ps2_drama_still_love_you_slowed.wav")
OUT_MP4 = OUT_DIR / "03_tubeapi_footage_analysis_courtroom_ps2_16x9.mp4"

W, H = 1920, 1080
ENDCARD_DUR = 3.20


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
    center(458, "Catch continuity errors, audio bugs, and stolen ATMs at exact timestamps", f_sub, (214, 221, 230))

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
    src_mp4: Path, t_in: float, dur: float, subs: list[tuple[float, float, str]], out_mp4: Path, work: Path, tag: str, zoom: float = 1.0
) -> None:
    inputs = ["-ss", f"{t_in:.4f}", "-t", f"{dur:.4f}", "-i", str(src_mp4)]
    if zoom > 1.005:
        zw, zh = int(round(W * zoom)), int(round(H * zoom))
        base_vf = f"[0:v]scale={zw}:{zh}:flags=lanczos,crop={W}:{H}:(iw-{W})/2:(ih-{H})/2.6,setsar=1,fps={FPS},format=rgba[v0]"
    else:
        base_vf = f"[0:v]scale={W}:{H}:flags=lanczos,setsar=1,fps={FPS},format=rgba[v0]"
    filter_parts = [base_vf]
    prev = "[v0]"
    for idx, (s0, s1, txt) in enumerate(subs, 1):
        png = work / f"{tag}_sub_{idx}.png"
        render_styled_subtitle_png(txt, W, H, png, font_size=52)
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
            "-c:v", "libx264", "-profile:v", "high", "-crf", "15", "-preset", "medium",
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
    WORK_DIR.mkdir(parents=True, exist_ok=True)
    plan_file = WORK_DIR / "court_plan.json"
    if not plan_file.is_file():
        raise FileNotFoundError(f"Missing Whisper-aligned {plan_file}")
    plan = json.loads(plan_file.read_text(encoding="utf-8"))

    with tempfile.TemporaryDirectory() as td:
        work = Path(td)
        seg_files: list[Path] = []
        clip_evs: list[dict] = []
        cursor = 0.0

        for idx, item in enumerate(plan["clips"], 1):
            seg_mp4 = work / f"seg_{idx:02d}.mp4"
            src = CLIPS_DIR / item["clip"]
            subs = [(float(a), float(b), str(c)) for a, b, c in item["subs"]]
            render_clip_with_subs(src, float(item["t_in"]), float(item["dur"]), subs, seg_mp4, work, f"c{idx}", zoom=float(item.get("zoom", 1.0)))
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

        amb_cfg = plan["ambience"]
        room_bed = build_real_ambience_loop(
            CLIPS_DIR / amb_cfg["clip"],
            t_start=float(amb_cfg["t_start"]),
            t_end=float(amb_cfg["t_end"]),
            target_dur_s=ec_t0 + 0.85,
            target_dbfs=-35.5,
            xfade_s=0.35,
            fade_in_s=0.20,
            fade_out_s=0.85,
        )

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

        bgm_carved, snr_stats = duck_and_carve_music_under_voice(
            voice_bus,
            bgm,
            music_under_vo_db=-16.8,
            eq_carve_db=-5.5,
            attack_ms=50.0,
            release_ms=1050.0,
            bridge_gap_s=2.8,
            max_duck_swing_db=6.5,
            min_required_snr_db=16.0,
        )

        ea = int(round(ec_t0 * SR))
        if ea < n_tot:
            ramp_n = min(int(0.85 * SR), n_tot - ea)
            bloom = np.ones(n_tot, dtype=np.float64)
            bloom[ea : ea + ramp_n] = 1.0 + 0.35 * 0.5 * (1.0 - np.cos(np.pi * np.linspace(0.0, 1.0, ramp_n)))
            bloom[ea + ramp_n :] = 1.35
            bgm_carved *= bloom[:, None]

        mix = voice_bus + bgm_carved
        stats = normalize_lufs_and_mux(video_silent=vid_silent, mix_stereo=mix, out_mp4=OUT_MP4, target_lufs=-14.0)

    dl = Path(r"C:\Users\konra\Downloads\tubeapi_all_models_edits\03_tubeapi_footage_analysis_courtroom_ps2_16x9.mp4")
    dl.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(OUT_MP4, dl)

    qc_jpg = QA_DIR / "03_courtroom_ps2_qc.jpg"
    build_qc_sheet(OUT_MP4, qc_jpg)
    aud_mp3 = QA_DIR / "03_courtroom_ps2_audition.mp3"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(OUT_MP4), "-vn", "-c:a", "libmp3lame", "-b:a", "192k", str(aud_mp3)], check=True)
    print("DONE PS2 COURTROOM ALIBI:", json.dumps({"stats": stats, "snr": snr_stats, "xfade": xfade_stats, "dur": round(total_dur, 2), "qc": str(qc_jpg)}, indent=2))


if __name__ == "__main__":
    main()
