"""Video 3 — Original PS2 Commercial: "MIDNIGHT PAWN SHOP" (`03_tubeapi_seedance_ps2_16x9.mp4`):
  - Brand-new 1-of-1 world: gritty rainy 2 AM 2003 PS2 roadside pawn shop (ZERO penthouse desk, ZERO yacht deck, §19!).
  - 3 iconic new characters: Marco (broke indie filmmaker hawking his car keys & silver trophy),
    Mama Rita (beehive-hair New York pawn shop granny with brass loupe behind steel counter bars),
    and Boots (deadpan mustard-yellow rain-slicker courier guarding the cool slate-blue locked back-room door).
  - 100% RAW NATIVE Omni 1.2 Flash emotional voice acting + real diegetic foley (keys sliding across wood counter,
    stunned gasp, face-palm, rattling wooden beaded curtain, two hollow knocks on heavy steel door — ZERO Demucs stripping, §13!).
  - Clean 3.60s Obsidian Price Comparison Cutaway (`fal.ai $0.30/s · Higgsfield ~$0.30/s -> TubeAPI Enterprise $0.11/s`).
  - Permanent signature PS2 track `still love you (Slowed)` (`assets/music/ps2_drama_still_love_you_slowed.wav`, §14!)
    mixed via `duck_and_carve_music_under_voice(-20.0 dB, eq_carve_db=-6.5 dB, min_required_snr_db=17.0)`!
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
from scipy.signal import butter, sosfiltfilt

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

BASE = Path(r"C:\Projekte\marketing-video-forge\campaigns\tubeapi-seedance-launch")
CLIPS_DIR = BASE / "ps2_clips"
WORK_DIR = BASE / "work"
OUT_DIR = BASE / "out"
QA_DIR = BASE / "qa"
CUTAWAY_MP4 = WORK_DIR / "pawn_price_cutaway.mp4"
PS2_BGM_WAV = Path(r"C:\Projekte\marketing-video-forge\assets\music\ps2_drama_still_love_you_slowed.wav")

OUT_MP4 = OUT_DIR / "03_tubeapi_seedance_ps2_16x9.mp4"
W, H = 1920, 1080
ENDCARD_DUR = 3.20

# Updated after Whisper verification on pawn_01 and pawn_03!
DEFAULT_PLAN = [
    {
        "clip": "pawn_01_marco_broke.mp4",
        "t_in": 0.00,
        "dur": 7.80,
        "subs": [
            (0.00, 3.00, "Mama Rita, give me 500 cash for my car!"),
            (3.00, 5.75, "Seedance on fal and Higgsfield is 30 cents a second"),
            (5.75, 7.75, "It wiped out my rent!"),
        ],
    },
    {
        "clip": "pawn_02_rita_roasts.mp4",
        "t_in": 0.00,
        "dur": 7.46,  # Exact clean end right after "twenty-five percent off official" (zero clipped "rock-")!
        "subs": [
            (0.00, 1.75, "Keep your junkbox, kid"),
            (1.75, 3.12, "Nobody pays retail"),
            (3.12, 5.95, "TubeAPI has Seedance Enterprise at 11 cents a second"),
            (5.95, 7.42, "25% off official"),
        ],
    },
    {
        "type": "cutaway",
        "dur": 3.40,
    },
    {
        "clip": "pawn_03_marco_shocked.mp4",
        "t_in": 0.00,
        "dur": 7.40,
        "subs": [
            (0.00, 3.45, "Wait, the exact same Seedance 2.0 and 2.5?"),
            (3.45, 4.95, "High stability?"),
            (4.95, 7.35, "I almost sold my car!"),
        ],
    },
    {
        "clip": "pawn_04_boots_teaser.mp4",
        "t_in": 0.00,
        "dur": 6.74,  # Ends right after the two eerie hollow metallic knocks on the steel door!
        "subs": [
            (0.00, 1.90, "Shhh, hang on kid"),
            (1.90, 6.05, "TubeAPI is dropping an even cheaper separate Seedance endpoint soon"),
        ],
    },
]


def render_obsidian_endcard(out_png: Path) -> Path:
    img = Image.new("RGB", (W, H), (8, 9, 10))
    d = ImageDraw.Draw(img)
    d.rectangle([160, 124, W - 160, 126], fill=(30, 35, 43))
    d.rectangle([160, H - 126, W - 160, H - 124], fill=(30, 35, 43))

    f_kick = ImageFont.truetype(str(find_mono_font()), 28)
    f_teaser = ImageFont.truetype(str(find_mono_font()), 28)
    f_hero = ImageFont.truetype(str(find_bold_font()), 124)
    f_sub = ImageFont.truetype(str(find_regular_font()), 33)
    f_cta = ImageFont.truetype(str(find_bold_font()), 42)
    f_foot = ImageFont.truetype(str(find_mono_font()), 22)

    cx = W // 2

    def center(y: int, txt: str, font: ImageFont.FreeTypeFont, col: tuple[int, int, int]) -> None:
        bb = d.textbbox((0, 0), txt, font=font)
        d.text((cx - (bb[2] - bb[0]) // 2, y), txt, font=font, fill=col)

    center(234, "SEEDANCE 2.0 & 2.5  ·  25% OFF OFFICIAL LIVE NOW", f_kick, (122, 148, 176))
    center(298, "TUBEAPI", f_hero, (255, 255, 255))
    center(460, "High-stability enterprise access live today", f_sub, (207, 214, 223))

    cta = "Apply at tubeapi.io"
    bb = d.textbbox((0, 0), cta, font=f_cta)
    pw = (bb[2] - bb[0]) + 150
    ph = 92
    y_cta = 562
    d.rounded_rectangle([cx - pw // 2, y_cta, cx + pw // 2, y_cta + ph], radius=14, fill=(255, 255, 255))
    d.text((cx - (bb[2] - bb[0]) // 2, y_cta + (ph - (bb[3] - bb[1])) // 2 - 4), cta, font=f_cta, fill=(8, 9, 10))

    center(706, "EVEN CHEAPER SEPARATE ENDPOINT DROPPING SOON", f_teaser, (214, 226, 238))
    center(754, "Sign up now so you are already first in line", f_foot, (164, 172, 184))
    img.save(out_png)
    return out_png


def render_clip_with_subs(src_mp4: Path, t_in: float, dur: float, subs: list[tuple[float, float, str]], out_mp4: Path, work: Path, tag: str, zoom: float = 1.0) -> None:
    inputs = ["-ss", f"{t_in:.4f}", "-t", f"{dur:.4f}", "-i", str(src_mp4)]
    if zoom > 1.005:
        zw = int(round(W * zoom))
        zh = int(round(H * zoom))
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
            "ffmpeg", "-y", "-v", "error",
            *inputs,
            "-filter_complex", ";".join(filter_parts),
            "-map", "[vout]", "-an",
            "-c:v", "libx264", "-profile:v", "high", "-crf", "15", "-preset", "medium",
            "-pix_fmt", "yuv420p", "-color_range", "tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
            "-r", str(FPS), str(out_mp4),
        ],
        check=True,
    )


def extract_raw_audio(src_mp4: Path, t_in: float, dur: float, work: Path, tag: str) -> np.ndarray:
    """Extract 100% raw native Omni acting + pawn shop foley (ZERO Demucs stripping!)."""
    wav = work / f"{tag}_raw.wav"
    subprocess.run(
        ["ffmpeg", "-y", "-v", "error", "-ss", f"{t_in:.4f}", "-t", f"{dur:.4f}", "-i", str(src_mp4),
         "-vn", "-ac", "2", "-ar", str(SR), "-c:a", "pcm_s16le", str(wav)],
        check=True,
    )
    arr = read_stereo_f64(wav)
    sos = butter(2, 75.0, btype="highpass", fs=SR, output="sos")
    arr = sosfiltfilt(sos, arr, axis=0)
    arr = level_rms(arr, target_dbfs=-15.5)
    return apply_raised_cosine_fades(arr, fade_in_s=0.015, fade_out_s=0.045)


def build_qc_sheet(mp4_path: Path, out_jpg: Path) -> None:
    dur = probe_duration(mp4_path)
    stamps = np.linspace(0.55, max(1.2, dur - 0.45), 16)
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
    plan_file = WORK_DIR / "pawn_plan.json"
    plan = json.loads(plan_file.read_text(encoding="utf-8")) if plan_file.exists() else DEFAULT_PLAN

    with tempfile.TemporaryDirectory() as td:
        work = Path(td)
        seg_files: list[Path] = []
        timeline: list[dict] = []
        cursor = 0.0

        for idx, item in enumerate(plan, 1):
            seg_mp4 = work / f"seg_{idx:02d}.mp4"
            if item.get("type") == "cutaway":
                subprocess.run(
                    [
                        "ffmpeg", "-y", "-v", "error", "-t", f"{item['dur']:.4f}", "-i", str(CUTAWAY_MP4),
                        "-vf", f"scale={W}:{H}:flags=lanczos,setsar=1,fps={FPS},format=yuv420p", "-an",
                        "-c:v", "libx264", "-profile:v", "high", "-crf", "15", "-preset", "medium",
                        "-pix_fmt", "yuv420p", "-color_range", "tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
                        "-r", str(FPS), str(seg_mp4),
                    ],
                    check=True,
                )
                actual_dur = probe_duration(seg_mp4)
                timeline.append({"kind": "cutaway", "t0": cursor, "dur": actual_dur})
            else:
                src = CLIPS_DIR / item["clip"]
                subs = [(float(a), float(b), str(c)) for a, b, c in item["subs"]]
                zoom = float(item.get("zoom", 1.0))
                render_clip_with_subs(src, float(item["t_in"]), float(item["dur"]), subs, seg_mp4, work, f"c{idx}", zoom=zoom)
                actual_dur = probe_duration(seg_mp4)
                timeline.append({"kind": "clip", "src": src, "t_in": float(item["t_in"]), "t0": cursor, "dur": actual_dur, "tag": f"c{idx}"})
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

        # Continuous REAL recorded rainy pawn-shop room ambience extracted from pawn_01's clean rain tail (6.55..7.95s)
        # so the rain NEVER stops, drops out, or switches texture abruptly across cuts (ZERO synthetic noise, §11 & §26!).
        rain_bed = build_real_ambience_loop(
            CLIPS_DIR / "pawn_01_marco_complete.mp4",
            t_start=6.55,
            t_end=7.95,
            target_dur_s=ec_t0 + 0.90,
            target_dbfs=-38.0,
            xfade_s=0.35,
            fade_in_s=0.20,
            fade_out_s=0.85,
        )

        # True equal-power 180ms J/L audio crossfades across every single cut boundary (zero dead-silence dropouts!)
        clip_evs = [ev for ev in timeline if ev["kind"] == "clip"]
        voice_bus, xfade_stats = stitch_dialogue_clips_crossfaded(
            clip_evs,
            n_tot,
            xfade_s=0.18,
            target_voice_dbfs=-15.5,
            ambience_bed=rain_bed,
            ambience_end_s=ec_t0 + 0.90,
            check_dropouts=True,
        )

        # Permanent signature PS2 track: `still love you (Slowed)` (§14), steady non-pumping cinema underscore
        # (bridge_gap_s=2.8 holds bed 100% steady across EVERY sentence pause & shot cut; glides smoothly up +6.5 dB
        # ONLY once the dialogue scene ends on the closing obsidian end card!).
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
            music_under_vo_db=-19.0,
            eq_carve_db=-5.5,
            attack_ms=50.0,
            release_ms=1050.0,
            bridge_gap_s=2.8,
            max_duck_swing_db=6.5,
            min_required_snr_db=17.0,
        )

        # Gentle nostalgic swell ONLY on the final obsidian end card (after Boots' double door knock!)
        ea = int(round(ec_t0 * SR))
        if ea < n_tot:
            ramp_n = min(int(0.85 * SR), n_tot - ea)
            bloom = np.ones(n_tot, dtype=np.float64)
            bloom[ea : ea + ramp_n] = 1.0 + 0.35 * 0.5 * (1.0 - np.cos(np.pi * np.linspace(0.0, 1.0, ramp_n)))
            bloom[ea + ramp_n :] = 1.35
            bgm_carved *= bloom[:, None]

        mix = voice_bus + bgm_carved
        stats = normalize_lufs_and_mux(video_silent=vid_silent, mix_stereo=mix, out_mp4=OUT_MP4, target_lufs=-14.0)

    dl = Path(r"C:\Users\konra\Downloads\tubeapi_seedance_launch\03_tubeapi_seedance_ps2_16x9.mp4")
    dl.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(OUT_MP4, dl)

    qc_jpg = QA_DIR / "03_seedance_ps2_qc.jpg"
    build_qc_sheet(OUT_MP4, qc_jpg)
    aud_mp3 = QA_DIR / "03_seedance_ps2_audition.mp3"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(OUT_MP4), "-vn", "-c:a", "libmp3lame", "-b:a", "192k", str(aud_mp3)], check=True)
    print("DONE PS2 MIDNIGHT PAWN SHOP:", json.dumps({"stats": stats, "snr": snr_stats, "xfade": xfade_stats, "dur": round(total_dur, 2), "qc": str(qc_jpg)}, indent=2))


if __name__ == "__main__":
    main()
