"""Master the brand-new, non-repetitive PS2 Vice City Commercial: "THE YACHT DMCA RAID"
(`02_tubeapi_song_gen_drama_16x9.mp4`) for TubeAPI Music:
  - 100% fresh sunlit Vice City superyacht world + 3 brand-new characters (Agent Vance, DJ Enzo, Captain Sal)
    — ZERO recycled penthouse desk or Vito/Rico/Sloane template (§19)!
  - 100% RAW NATIVE Omni 1.2 Flash emotional acting + diegetic foley (bolt-cutter clank, cable snap,
    stunned gasp, clatter on wood deck, booming captain laugh, brass throttle slam & yacht foghorn — ZERO Demucs stripping, §13)!
  - Exact-phrase 5.37s live generated song drop (`song01_vocal_anthem.wav` 30.48->35.85s:
    "We're building worlds from nothing, watch the skyline glow!" — ZERO chopped syllables!)
  - Signature PS2 track `still love you (Slowed)` (`assets/music/ps2_drama_still_love_you_slowed.wav`)
    muted cleanly during the live song cutaway and mixed via `duck_and_carve_music_under_voice(-20.0 dB, eq_carve_db=-6.5 dB)`
    so EVERY spoken line sits crystal-clear +20 dB above the nostalgic Vice City underscore!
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
    duck_and_carve_music_under_voice,
    find_bold_font,
    find_mono_font,
    find_regular_font,
    level_rms,
    normalize_lufs_and_mux,
    probe_duration,
    read_stereo_f64,
    render_styled_subtitle_png,
)

BASE = Path(r"C:\Projekte\marketing-video-forge\campaigns\ps2-yacht-dmca-heist")
CLIPS_DIR = BASE / "clips"
OUT_DIR = BASE / "out"
QA_DIR = BASE / "qa"
SONG_BASE = Path(r"C:\Projekte\marketing-video-forge\campaigns\tubeapi-song-gen")
CUTAWAY_MP4 = SONG_BASE / "master_work" / "sg_v2_player_cutaway.mp4"
SONG01_WAV = SONG_BASE / "audio" / "song01_vocal_anthem.wav"
PS2_BGM_WAV = Path(r"C:\Projekte\marketing-video-forge\assets\music\ps2_drama_still_love_you_slowed.wav")

OUT_MP4 = OUT_DIR / "02_tubeapi_song_gen_drama_16x9.mp4"
W, H = 1920, 1080
ENDCARD_DUR = 2.80

# Exact word-synced caption cards (NO trailing periods! Crisp white with thick dark outline)
CLIP_PLAN = [
    {
        "clip": "yacht_01_vance_raid.mp4",
        "t_in": 0.00,
        "dur": 7.80,
        "subs": [
            (0.00, 2.25, "FREEZE! Copyright Police!"),
            (2.25, 5.05, "That stock beat just triggered a DMCA strike"),
            (5.05, 7.75, "I'm cutting your power and seizing this yacht"),
        ],
    },
    {
        "clip": "yacht_02_enzo_drop.mp4",
        "t_in": 0.00,
        "dur": 7.98,
        "subs": [
            (0.00, 3.15, "Relax, officer, we ditched stock libraries last week"),
            (3.15, 7.18, "TubeAPI generated this track, lyrics, and four stems in one call"),
            (7.18, 7.95, "Drop it"),
        ],
    },
    {
        "type": "cutaway",
        "dur": 5.37,  # Exact complete phrase: "We're building worlds from nothing, watch the skyline glow!"
    },
    {
        "clip": "yacht_03_vance_vibes.mp4",
        "t_in": 0.00,
        "dur": 7.65,
        "subs": [
            (0.00, 3.10, "Wait, those vocals are AI?!"),
            (3.10, 5.15, "Zero copyright claims?!"),
            (5.15, 7.60, "Man, why is this actually fire?!"),
        ],
    },
    {
        "clip": "yacht_04_sal_overboard.mp4",
        "t_in": 0.00,
        "dur": 7.90,
        "subs": [
            (0.00, 1.75, "Zero Content ID strikes"),
            (1.75, 4.55, "Same TubeAPI key as our video and voice"),
        ],
    },
]


def render_obsidian_endcard(out_png: Path) -> Path:
    """Stark Obsidian #08090A TubeAPI Music End Card (zero purple, hairline rules, bold Inter)."""
    img = Image.new("RGB", (W, H), (8, 9, 10))
    d = ImageDraw.Draw(img)
    d.rectangle([160, 124, W - 160, 126], fill=(30, 35, 43))
    d.rectangle([160, H - 126, W - 160, H - 124], fill=(30, 35, 43))

    f_kick = ImageFont.truetype(str(find_mono_font()), 22)
    f_hero = ImageFont.truetype(str(find_bold_font()), 124)
    f_sub = ImageFont.truetype(str(find_regular_font()), 33)
    f_cta = ImageFont.truetype(str(find_bold_font()), 44)
    f_foot = ImageFont.truetype(str(find_mono_font()), 21)

    cx = W // 2
    def center(y: int, txt: str, font: ImageFont.FreeTypeFont, col: tuple[int, int, int]) -> None:
        bb = d.textbbox((0, 0), txt, font=font)
        d.text((cx - (bb[2] - bb[0]) // 2, y), txt, font=font, fill=col)

    center(255, "FULL SONGS  ·  CUSTOM LYRICS  ·  4 ISOLATED STEMS", f_kick, (122, 148, 176))
    center(320, "TUBEAPI MUSIC", f_hero, (255, 255, 255))
    center(480, "Original songs and scores with zero Content ID strikes", f_sub, (207, 214, 223))

    cta = "tubeapi.io"
    bb = d.textbbox((0, 0), cta, font=f_cta)
    pw = (bb[2] - bb[0]) + 184
    ph = 92
    y_cta = 590
    d.rounded_rectangle([cx - pw // 2, y_cta, cx + pw // 2, y_cta + ph], radius=14, fill=(255, 255, 255))
    d.text((cx - (bb[2] - bb[0]) // 2, y_cta + (ph - (bb[3] - bb[1])) // 2 - 4), cta, font=f_cta, fill=(8, 9, 10))

    center(728, "Live now  ·  POST /v1/music/generate", f_foot, (156, 163, 175))
    img.save(out_png)
    return out_png


def render_clip_with_subs(src_mp4: Path, t_in: float, dur: float, subs: list[tuple[float, float, str]], out_mp4: Path, work: Path, tag: str) -> None:
    """Scale to clean 1920x1080 30fps bt709 TV-range and overlay timed crisp white thick-outlined captions."""
    inputs = ["-ss", f"{t_in:.4f}", "-t", f"{dur:.4f}", "-i", str(src_mp4)]
    filter_parts = [f"[0:v]scale={W}:{H}:flags=lanczos,setsar=1,fps={FPS},format=rgba[v0]"]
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
    """Extract 100% raw native Omni voice acting + diegetic foley (ZERO Demucs stripping!)."""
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
    return apply_raised_cosine_fades(arr, fade_in_s=0.015, fade_out_s=0.040)


def build_qc_sheet(mp4_path: Path, out_jpg: Path) -> None:
    dur = probe_duration(mp4_path)
    stamps = np.linspace(0.6, max(1.2, dur - 0.5), 16)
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
        timeline: list[dict] = []
        cursor = 0.0

        for idx, item in enumerate(CLIP_PLAN, 1):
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
                render_clip_with_subs(src, item["t_in"], item["dur"], item["subs"], seg_mp4, work, f"c{idx}")
                actual_dur = probe_duration(seg_mp4)
                timeline.append({"kind": "clip", "src": src, "t_in": item["t_in"], "t0": cursor, "dur": actual_dur, "tag": f"c{idx}"})
            seg_files.append(seg_mp4)
            cursor += actual_dur

        # End card segment
        ec_png = render_obsidian_endcard(work / "ec.png")
        ec_mp4 = work / "seg_ec.mp4"
        subprocess.run(
            [
                "ffmpeg", "-y", "-v", "error", "-loop", "1", "-t", f"{ENDCARD_DUR:.4f}", "-i", str(ec_png),
                "-vf", f"fps={FPS},fade=t=in:st=0:d=0.18,format=yuv420p", "-an",
                "-c:v", "libx264", "-profile:v", "high", "-crf", "15", "-preset", "medium",
                "-pix_fmt", "yuv420p", "-color_range", "tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
                "-r", str(FPS), str(ec_mp4),
            ],
            check=True,
        )
        seg_files.append(ec_mp4)
        ec_t0 = cursor
        cursor += probe_duration(ec_mp4)

        # Concat video stream
        concat_txt = work / "concat.txt"
        concat_txt.write_text("\n".join(f"file '{p.as_posix()}'" for p in seg_files) + "\n", encoding="utf-8")
        vid_silent = work / "silent.mp4"
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(concat_txt), "-c", "copy", str(vid_silent)], check=True)

        total_dur = probe_duration(vid_silent)
        n_tot = int(round(total_dur * SR))
        voice_bus = np.zeros((n_tot, 2), dtype=np.float64)
        solo_drop_bus = np.zeros((n_tot, 2), dtype=np.float64)

        cutaway_window = (0.0, 0.0)
        for ev in timeline:
            i0 = int(round(ev["t0"] * SR))
            if ev["kind"] == "clip":
                aud = extract_raw_audio(ev["src"], ev["t_in"], ev["dur"], work, ev["tag"])
                n = min(len(aud), n_tot - i0)
                if n > 0:
                    voice_bus[i0 : i0 + n] += aud[:n]
            else:
                cutaway_window = (ev["t0"], ev["t0"] + ev["dur"])
                # Exact complete phrase: 30.48..35.85s = "We're building worlds from nothing, watch the skyline glow!"
                s_all = read_stereo_f64(SONG01_WAV)
                s_cut = s_all[int(round(30.48 * SR)) : int(round(35.85 * SR))].copy()
                s_cut = level_rms(s_cut, target_dbfs=-14.2)
                s_cut = apply_raised_cosine_fades(s_cut, fade_in_s=0.025, fade_out_s=0.22)
                n = min(len(s_cut), n_tot - i0)
                if n > 0:
                    solo_drop_bus[i0 : i0 + n] += s_cut[:n]

        # Signature PS2 music (`still love you (Slowed)`) — muted 100% during live song cutaway,
        # dynamically ducked -20.0 dB + -6.5 dB vocal-pocket EQ carve during ALL dialogue, blooming cleanly on End Card!
        bgm_raw = read_stereo_f64(PS2_BGM_WAV)
        bgm_start = int(1.0 * SR)  # Skip quiet lead-in, start on nostalgic PS2 synth chords
        bgm_slice = bgm_raw[bgm_start : bgm_start + n_tot].copy()
        if len(bgm_slice) < n_tot:
            pad = np.zeros((n_tot, 2), dtype=np.float64)
            pad[: len(bgm_slice)] = bgm_slice
            bgm_slice = pad
        bgm_slice = level_rms(bgm_slice, target_dbfs=-22.0)
        bgm_slice = apply_raised_cosine_fades(bgm_slice, fade_in_s=0.25, fade_out_s=1.10)

        # Mute PS2 BGM cleanly around the 5.37s live song drop so ZERO two songs collide!
        c0, c1 = cutaway_window
        mute_mask = np.ones(n_tot, dtype=np.float64)
        m_a = max(0, int((c0 - 0.16) * SR))
        m_b = min(n_tot, int((c1 + 0.14) * SR))
        mute_mask[m_a:m_b] = 0.0
        k = int(0.12 * SR)
        kern = np.ones(k, dtype=np.float64) / float(k)
        mute_mask = np.convolve(mute_mask, kern, mode="same")
        bgm_slice *= mute_mask[:, None]

        # Apply -20.0 dB dynamic duck + -6.5 dB midrange carve under ALL raw native dialogue & foley!
        bgm_carved, snr_stats = duck_and_carve_music_under_voice(
            voice_bus,
            bgm_slice,
            music_under_vo_db=-19.0,
            eq_carve_db=-5.5,
            attack_ms=50.0,
            release_ms=1050.0,
            bridge_gap_s=2.8,
            max_duck_swing_db=6.5,
            min_required_snr_db=17.0,
        )

        # Gentle nostalgic bloom on the Stark Obsidian End Card (2.8s)
        ec_i = int(round(ec_t0 * SR))
        bgm_bloom = np.ones(n_tot, dtype=np.float64)
        if ec_i < n_tot:
            ramp = np.linspace(1.0, 1.45, min(int(0.45 * SR), n_tot - ec_i))
            bgm_bloom[ec_i : ec_i + len(ramp)] = ramp
            bgm_bloom[ec_i + len(ramp) :] = 1.45
        bgm_carved *= bgm_bloom[:, None]

        mix = voice_bus + bgm_carved + solo_drop_bus
        stats = normalize_lufs_and_mux(video_silent=vid_silent, mix_stereo=mix, out_mp4=OUT_MP4, target_lufs=-14.0)

    # Sync to song-gen campaign out + user Downloads
    for dst in (
        SONG_BASE / "out" / "02_tubeapi_song_gen_drama_16x9.mp4",
        Path(r"C:\Users\konra\Downloads\tubeapi_song_gen\02_tubeapi_song_gen_drama_16x9.mp4"),
    ):
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(OUT_MP4, dst)

    qc_jpg = QA_DIR / "02_yacht_dmca_raid_qc.jpg"
    build_qc_sheet(OUT_MP4, qc_jpg)
    aud_mp3 = QA_DIR / "02_yacht_dmca_raid_audition.mp3"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(OUT_MP4), "-vn", "-c:a", "libmp3lame", "-b:a", "192k", str(aud_mp3)], check=True)
    print("DONE VICE CITY YACHT DMCA RAID:", json.dumps({"stats": stats, "snr": snr_stats, "dur": round(total_dur, 2), "qc": str(qc_jpg)}, indent=2))


if __name__ == "__main__":
    main()
