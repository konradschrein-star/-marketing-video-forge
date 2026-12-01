#!/usr/bin/env python3
"""TubeAPI.io Syndicate/Mafia Drama Mastering Engine (v2 - Zero Bleed, Full Holds, Slate Blue).

Key upgrades over Nov 24 master_ads.py:
- Reads 100% Demucs-isolated vocal clips (clips_vocals_only/) and applies afftdn + agate
  so silences between words are dead-silent (zero ghost soundtrack bleed).
- Unbroken dramatic performances: 0.18s head breath + generous 1.2s-2.5s post-word exit holds.
- Sidechain-ducked cinematic score: quiet under early dialogue, swells on TubeAPI.io reveal
  and end card, plus subtle studio sub-hit and logo stinger.
- TubeAPI.io Slate Blue (#7A94B0 / #A3B6CB) mobile-legible chapter titles, clean subtitles,
  and Playwright-rendered 1080p Slate Blue end cards with smooth Ken Burns push-in.
- Enforces -14 LUFS loudnorm, yuv420p, +faststart, and outputs QA contact sheet.
"""
from __future__ import annotations

import argparse
import json
import math
import subprocess
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

ROOT = Path(r"C:\Projekte\marketing-video-forge")
CAMPAIGN = Path(__file__).resolve().parent
RAW_CLIPS = CAMPAIGN / "clips"
VOCAL_CLIPS = CAMPAIGN / "clips_vocals_only"
CARDS_DIR = CAMPAIGN / "cards"
OUT_DIR = CAMPAIGN / "out"
QA_DIR = CAMPAIGN / "qa"
AUDIO_LIB = Path(r"C:\Projekte\20261011 avatarity\Launch videos\omni-syndicate\audio")
SFX_LIB = ROOT / "tools" / "sfx"
FONT_DIR = ROOT / "brands" / "tubeapi" / "fonts"


@dataclass
class Shot:
    kind: str  # "broll" | "talk" | "card"
    clip: str
    in_s: float = 0.0
    out_s: float | None = None
    dur_s: float | None = None
    speed: float = 1.0
    zoom: float = 1.08
    head_pad: float = 0.18
    tail_hold: float = 1.8
    subtitle_lines: list[str] = field(default_factory=list)
    is_reveal: bool = False  # triggers music swell + sub hit
    vocal_gain_db: float = 0.0


def ffprobe_duration(path: Path) -> float:
    out = subprocess.check_output(
        [
            "ffprobe", "-v", "error", "-show_entries", "format=duration",
            "-of", "default=noprint_wrappers=1:nokey=1", str(path),
        ],
        text=True,
    ).strip()
    return float(out)


def load_speech_map() -> dict[str, Any]:
    p = CAMPAIGN / "speech_audit.json"
    if p.exists():
        return json.loads(p.read_text(encoding="utf-8"))
    return {}


def ass_time(t: float) -> str:
    t = max(0.0, t)
    h = int(t // 3600)
    m = int((t % 3600) // 60)
    s = t % 60.0
    cs = int(round((s - int(s)) * 100))
    si = int(s)
    if cs >= 100:
        cs = 0
        si += 1
    return f"{h}:{m:02d}:{si:02d}.{cs:02d}"


def build_ass(
    chapter_eyebrow: str,
    chapter_title: str,
    sub_events: list[tuple[float, float, str]],
    out_ass: Path,
) -> None:
    # ASS colors are &HAABBGGRR&
    # White #F7F7F8 -> &H00F8F7F7&
    # Slate Light #A3B6CB -> &H00CBB6A3&
    # Slate Main #7A94B0 -> &H00B0947A&
    # Obsidian Shadow #08090A -> &H400A0908&
    header = """[Script Info]
ScriptType: v4.00+
PlayResX: 1920
PlayResY: 1080
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Sub,Inter,58,&H00F8F7F7,&H00CBB6A3,&H000A0908,&H9008090A,1,0,0,0,100,100,0.4,0,1,3.2,2.0,2,140,140,74,1
Style: Eyebrow,Geist Mono,28,&H00CBB6A3,&H00CBB6A3,&H0008090A,&H8008090A,1,0,0,0,100,100,3.2,0,1,2.4,1.5,8,84,84,56,1
Style: Chapter,Inter,54,&H00F8F7F7,&H00F8F7F7,&H0008090A,&H8008090A,1,0,0,0,100,100,0.6,0,1,3.0,2.0,8,84,84,96,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    lines = [header]
    # Mobile-legible top-center chapter badge cleanly over opening B-roll (0.08s - 1.55s, never touches actor face)
    lines.append(
        f"Dialogue: 2,{ass_time(0.08)},{ass_time(1.55)},Eyebrow,,0,0,0,,{{\\fad(180,280)}}{chapter_eyebrow}\n"
    )
    lines.append(
        f"Dialogue: 2,{ass_time(0.12)},{ass_time(1.55)},Chapter,,0,0,0,,{{\\fad(200,280)}}{chapter_title}\n"
    )
    for st, en, txt in sub_events:
        safe = txt.replace("\n", "\\N")
        lines.append(
            f"Dialogue: 1,{ass_time(st)},{ass_time(en)},Sub,,0,0,0,,{{\\fad(70,90)}}{safe}\n"
        )
    out_ass.write_text("".join(lines), encoding="utf-8")


def render_contact_sheet(mp4: Path, out_jpg: Path, cols: int = 4, rows: int = 3) -> None:
    dur = ffprobe_duration(mp4)
    n = cols * rows
    # Sample evenly across the entire video including hook, middle, and end card
    times = [min(dur - 0.15, (i + 0.35) * dur / n) for i in range(n)]
    tmp_dir = out_jpg.parent / f".frames_{mp4.stem}"
    tmp_dir.mkdir(parents=True, exist_ok=True)
    frame_paths: list[Path] = []
    for idx, ts in enumerate(times):
        fp = tmp_dir / f"f_{idx:02d}.jpg"
        subprocess.run(
            [
                "ffmpeg", "-y", "-v", "error", "-ss", f"{ts:.3f}", "-i", str(mp4),
                "-frames:v", "1", "-vf", "scale=480:270", "-q:v", "3", str(fp),
            ],
            check=True,
        )
        frame_paths.append(fp)

    from PIL import Image, ImageDraw
    sheet = Image.new("RGB", (cols * 480, rows * 270), (8, 9, 10))
    draw = ImageDraw.Draw(sheet)
    for idx, (fp, ts) in enumerate(zip(frame_paths, times)):
        im = Image.open(fp)
        r, c = divmod(idx, cols)
        sheet.paste(im, (c * 480, r * 270))
        draw.rectangle([c * 480 + 8, r * 270 + 8, c * 480 + 96, r * 270 + 34], fill=(8, 9, 10))
        draw.text((c * 480 + 14, r * 270 + 14), f"{ts:05.2f}s", fill=(163, 182, 203))
    out_jpg.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out_jpg, quality=90)
    for fp in frame_paths:
        fp.unlink(missing_ok=True)
    tmp_dir.rmdir()


def build_ad(
    ad_id: str,
    title: str,
    eyebrow: str,
    shots: list[Shot],
    music_track: Path,
    track_start_s: float = 0.0,
    track_drop_s: float | None = None,
    music_early_db: float = -19.0,
    music_reveal_db: float = -10.5,
    music_end_db: float = -4.5,
    out_name: str = "",
) -> Path:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    QA_DIR.mkdir(parents=True, exist_ok=True)
    work = CAMPAIGN / f"_work_{ad_id}"
    work.mkdir(parents=True, exist_ok=True)
    speech_map = load_speech_map()

    seg_videos: list[Path] = []
    seg_audios: list[Path] = []
    seg_meta: list[dict[str, Any]] = []
    sub_events: list[tuple[float, float, str]] = []
    t_cursor = 0.0
    reveal_time_s: float | None = None

    for idx, sh in enumerate(shots):
        v_out = work / f"seg_{idx:02d}_v.mp4"
        a_out = work / f"seg_{idx:02d}_a.wav"

        if sh.kind == "card":
            card_png = CARDS_DIR / sh.clip
            dur = sh.dur_s or 3.2
            # Smooth 1.00 -> 1.035 Ken Burns zoom on Slate Blue end card
            frames = int(round(dur * 24))
            vf = (
                f"scale=1920:1080:flags=lanczos,"
                f"zoompan=z='1+0.035*on/{frames}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={frames}:s=1920x1080:fps=24,"
                f"fade=t=in:st=0:d=0.35,fade=t=out:st={dur-0.45:.2f}:d=0.45,format=yuv420p"
            )
            subprocess.run(
                [
                    "ffmpeg", "-y", "-v", "error", "-loop", "1", "-i", str(card_png),
                    "-t", f"{dur:.3f}", "-vf", vf, "-c:v", "libx264", "-crf", "16", "-preset", "fast",
                    "-an", str(v_out),
                ],
                check=True,
            )
            subprocess.run(
                [
                    "ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", f"anullsrc=r=48000:cl=stereo",
                    "-t", f"{dur:.3f}", "-c:a", "pcm_s16le", str(a_out),
                ],
                check=True,
            )
            seg_videos.append(v_out)
            seg_audios.append(a_out)
            seg_meta.append({"kind": "card", "clip": sh.clip, "start": t_cursor, "dur": dur})
            t_cursor += dur
            continue

        # Video source: prefer raw clip for pristine video; vocal clip for talking audio
        raw_src = RAW_CLIPS / f"{sh.clip}.mp4"
        if not raw_src.exists():
            raise FileNotFoundError(f"Missing clip: {raw_src}")
        clip_dur = ffprobe_duration(raw_src)

        if sh.kind == "broll":
            in_s = sh.in_s
            src_dur = (sh.dur_s or 1.3) * sh.speed
            out_s = min(clip_dur - 0.05, in_s + src_dur)
            eff_dur = (out_s - in_s) / sh.speed
            crop_w = f"iw/{sh.zoom:.4f}"
            crop_h = f"ih/{sh.zoom:.4f}"
            vf = (
                f"setpts=(PTS-STARTPTS)/{sh.speed:.4f},"
                f"crop={crop_w}:{crop_h},scale=1920:1080:flags=lanczos,"
                f"eq=contrast=1.03:saturation=0.95,fps=24,format=yuv420p"
            )
            subprocess.run(
                [
                    "ffmpeg", "-y", "-v", "error", "-ss", f"{in_s:.3f}", "-to", f"{out_s:.3f}",
                    "-i", str(raw_src), "-vf", vf, "-c:v", "libx264", "-crf", "16", "-preset", "fast",
                    "-an", str(v_out),
                ],
                check=True,
            )
            subprocess.run(
                [
                    "ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo",
                    "-t", f"{eff_dur:.3f}", "-c:a", "pcm_s16le", str(a_out),
                ],
                check=True,
            )
            seg_videos.append(v_out)
            seg_audios.append(a_out)
            seg_meta.append({"kind": "broll", "clip": sh.clip, "start": t_cursor, "dur": eff_dur})
            t_cursor += eff_dur
            continue

        # TALK shot: use speech_audit.json timestamps if available, ALWAYS unbroken with generous exit hold
        audit = speech_map.get(sh.clip) or {}
        sp_in = float(audit.get("speech_start_s", 0.0))
        sp_out = float(audit.get("speech_end_s", clip_dur - 0.5))
        in_s = sh.in_s if sh.in_s > 0 else max(0.0, sp_in - sh.head_pad)
        if sh.out_s is not None:
            out_s = min(clip_dur - 0.04, sh.out_s)
        else:
            out_s = min(clip_dur - 0.04, max(sp_out + sh.tail_hold, in_s + 2.0))
        eff_dur = out_s - in_s

        if sh.is_reveal and reveal_time_s is None:
            reveal_time_s = t_cursor

        crop_w = f"iw/{sh.zoom:.4f}"
        crop_h = f"ih/{sh.zoom:.4f}"
        # Smooth fade-to-black right before end card so transition feels cinematic, never clipped (Gemini P1)
        is_before_card = (idx + 1 < len(shots) and shots[idx + 1].kind == "card")
        fade_out_vf = f",fade=t=out:st={max(0.0, eff_dur-0.35):.3f}:d=0.35" if is_before_card else ""
        vf = (
            f"crop={crop_w}:{crop_h},scale=1920:1080:flags=lanczos,"
            f"eq=contrast=1.03:saturation=0.95{fade_out_vf},fps=24,format=yuv420p"
        )
        subprocess.run(
            [
                "ffmpeg", "-y", "-v", "error", "-ss", f"{in_s:.3f}", "-to", f"{out_s:.3f}",
                "-i", str(raw_src), "-vf", vf, "-c:v", "libx264", "-crf", "16", "-preset", "fast",
                "-an", str(v_out),
            ],
            check=True,
        )

        # Audio MUST come from Demucs-isolated vocal track (clips_vocals_only/)
        voc_src = VOCAL_CLIPS / f"{sh.clip}.mp4"
        if not voc_src.exists():
            raise FileNotFoundError(f"Missing Demucs vocal-isolated clip: {voc_src} (run isolate_vocals.py first!)")

        # Clean cinema vocal chain: de-rumble + denoise + tight noise gate (kills Demucs ghost residue) + gentle comp + normalize
        gain = f",volume={sh.vocal_gain_db:+.1f}dB" if abs(sh.vocal_gain_db) > 0.05 else ""
        af = (
            f"aresample=48000,highpass=f=85,lowpass=f=11500,"
            f"afftdn=nr=14:nf=-42,"
            f"agate=threshold=0.014:ratio=8:attack=6:release=180:knee=2.5,"
            f"acompressor=threshold=-20dB:ratio=2.8:attack=10:release=120:makeup=2,"
            f"loudnorm=I=-16:TP=-1.5:LRA=9{gain},"
            f"afade=t=in:st=0:d=0.04,afade=t=out:st={max(0.0, eff_dur-0.06):.3f}:d=0.06"
        )
        subprocess.run(
            [
                "ffmpeg", "-y", "-v", "error", "-ss", f"{in_s:.3f}", "-to", f"{out_s:.3f}",
                "-i", str(voc_src), "-vn", "-af", af, "-ar", "48000", "-ac", "2", "-c:a", "pcm_s16le",
                str(a_out),
            ],
            check=True,
        )

        # Build crisp subtitle events from Whisper word/phrase chunks or evenly across spoken window
        words = audit.get("words") or []
        if sh.subtitle_lines:
            # Map clean curated subtitle_lines proportionally across [sp_in, sp_out]
            rel_start = max(0.05, sp_in - in_s)
            rel_end = min(eff_dur - 0.15, max(rel_start + 1.0, sp_out - in_s + 0.18))
            total_chars = sum(max(4, len(line)) for line in sh.subtitle_lines)
            cur = t_cursor + rel_start
            span = rel_end - rel_start
            for line in sh.subtitle_lines:
                w = span * (max(4, len(line)) / total_chars)
                sub_events.append((cur, cur + max(0.55, w - 0.04), line))
                cur += w
        elif words:
            # Group Whisper words into <=6-word clean lines
            grp: list[dict[str, Any]] = []
            for w in words:
                ws, we = float(w["start"]), float(w["end"])
                if we < in_s or ws > out_s:
                    continue
                grp.append(w)
                if len(grp) >= 6 or w["word"].strip().endswith((".", "?", "!")):
                    st = t_cursor + max(0.0, float(grp[0]["start"]) - in_s)
                    en = t_cursor + min(eff_dur, float(grp[-1]["end"]) - in_s + 0.15)
                    txt = " ".join(x["word"].strip() for x in grp)
                    sub_events.append((st, en, txt))
                    grp = []
            if grp:
                st = t_cursor + max(0.0, float(grp[0]["start"]) - in_s)
                en = t_cursor + min(eff_dur, float(grp[-1]["end"]) - in_s + 0.15)
                txt = " ".join(x["word"].strip() for x in grp)
                sub_events.append((st, en, " ".join(x["word"].strip() for x in grp)))

        seg_videos.append(v_out)
        seg_audios.append(a_out)
        seg_meta.append({"kind": "talk", "clip": sh.clip, "start": t_cursor, "dur": eff_dur, "is_reveal": sh.is_reveal})
        t_cursor += eff_dur

    total_dur = t_cursor
    if reveal_time_s is None:
        reveal_time_s = total_dur * 0.42

    # Concat video segments cleanly
    v_list = work / "v_concat.txt"
    v_list.write_text("".join(f"file '{p.as_posix()}'\n" for p in seg_videos), encoding="utf-8")
    concat_v = work / "video_raw.mp4"
    subprocess.run(
        ["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(v_list), "-c", "copy", str(concat_v)],
        check=True,
    )

    # Concat isolated dialogue WAVs
    a_list = work / "a_concat.txt"
    a_list.write_text("".join(f"file '{p.as_posix()}'\n" for p in seg_audios), encoding="utf-8")
    vocals_wav = work / "vocals_full.wav"
    subprocess.run(
        ["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(a_list), "-c", "copy", str(vocals_wav)],
        check=True,
    )

    # Build ASS subtitles + Slate Blue chapter badge
    ass_path = work / "subs.ass"
    build_ass(eyebrow, title, sub_events, ass_path)

    # Prepare main soundtrack aligned so track_drop_s lands cleanly on reveal_time_s
    m_start = track_start_s
    if track_drop_s is not None:
        m_start = max(0.0, track_drop_s - reveal_time_s)

    end_card_start = seg_meta[-1]["start"] if seg_meta and seg_meta[-1]["kind"] == "card" else total_dur - 3.2

    # Dynamic volume curve for music:
    # - Very restrained under early setup dialogue (music_early_db)
    # - Smooth swell right into reveal_time_s (music_reveal_db)
    # - Confident swell into end_card_start (music_end_db), smooth fade-out at end
    v_early = 10 ** (music_early_db / 20.0)
    v_rev = 10 ** (music_reveal_db / 20.0)
    v_end = 10 ** (music_end_db / 20.0)
    r_t = max(0.5, reveal_time_s)
    e_t = max(r_t + 0.5, end_card_start)

    vol_expr = (
        f"if(lt(t,{r_t-0.4:.2f}),{v_early:.4f},"
        f"if(lt(t,{r_t+0.25:.2f}),{v_early:.4f}+({v_rev-v_early:.4f})*(t-{r_t-0.4:.2f})/0.65,"
        f"if(lt(t,{e_t-0.25:.2f}),{v_rev:.4f},"
        f"if(lt(t,{e_t+0.35:.2f}),{v_rev:.4f}+({v_end-v_rev:.4f})*(t-{e_t-0.25:.2f})/0.60,"
        f"{v_end:.4f}))))"
    )

    # Mix vocals + sidechain-ducked music + subtle studio SFX (sub hit on reveal + logo stinger on end card)
    sub_sfx = SFX_LIB / "impacts-punch-impact-01.mp3"
    stinger_sfx = SFX_LIB / "logo-stingers-cinematic-logo-reveal-01.mp3"
    r_ms = int(round(r_t * 1000))
    e_ms = int(round(max(0, (e_t - 0.10)) * 1000))

    inputs = [
        "-i", str(vocals_wav),
        "-ss", f"{m_start:.3f}", "-t", f"{total_dur+0.5:.3f}", "-i", str(music_track),
    ]
    filter_parts = [
        f"[0:a]asplit=2[voc_mix][voc_sc]",
        f"[1:a]aresample=48000,highpass=f=35,volume='{vol_expr}':eval=frame,afade=t=in:st=0:d=0.6,afade=t=out:st={max(0.0, total_dur-0.9):.2f}:d=0.9[mus_env]",
        f"[mus_env][voc_sc]sidechaincompress=threshold=0.025:ratio=3.2:attack=25:release=320:makeup=1[mus_duck]",
    ]
    mix_labels = ["[voc_mix]", "[mus_duck]"]

    idx_in = 2
    if sub_sfx.exists():
        inputs += ["-i", str(sub_sfx)]
        filter_parts.append(
            f"[{idx_in}:a]aresample=48000,volume=-14dB,adelay={r_ms}|{r_ms},apad=whole_dur={total_dur:.3f}[sfx_rev]"
        )
        mix_labels.append("[sfx_rev]")
        idx_in += 1
    if stinger_sfx.exists():
        inputs += ["-i", str(stinger_sfx)]
        filter_parts.append(
            f"[{idx_in}:a]aresample=48000,volume=-13dB,adelay={e_ms}|{e_ms},apad=whole_dur={total_dur:.3f}[sfx_end]"
        )
        mix_labels.append("[sfx_end]")
        idx_in += 1

    filter_parts.append(
        f"{''.join(mix_labels)}amix=inputs={len(mix_labels)}:duration=first:normalize=0,"
        f"loudnorm=I=-14:TP=-1.2:LRA=8[aout]"
    )

    mixed_wav = work / "mixed_master.wav"
    subprocess.run(
        [
            "ffmpeg", "-y", "-v", "error", *inputs,
            "-filter_complex", ";".join(filter_parts),
            "-map", "[aout]", "-t", f"{total_dur:.3f}", "-ar", "48000", "-ac", "2", "-c:a", "pcm_s16le",
            str(mixed_wav),
        ],
        check=True,
    )

    # Burn subtitles & mux final H.264 + AAC + faststart
    final_mp4 = OUT_DIR / (out_name or f"tubeapi-{ad_id}.mp4")
    ass_escaped = ass_path.as_posix().replace(":", "\\:")
    fonts_escaped = FONT_DIR.as_posix().replace(":", "\\:")
    vf_final = f"ass='{ass_escaped}':fontsdir='{fonts_escaped}',format=yuv420p"

    subprocess.run(
        [
            "ffmpeg", "-y", "-v", "error",
            "-i", str(concat_v), "-i", str(mixed_wav),
            "-vf", vf_final,
            "-map", "0:v:0", "-map", "1:a:0",
            "-c:v", "libx264", "-crf", "17", "-preset", "medium", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
            "-movflags", "+faststart", "-shortest",
            str(final_mp4),
        ],
        check=True,
    )

    sheet_jpg = QA_DIR / f"{final_mp4.stem}_sheet.jpg"
    render_contact_sheet(final_mp4, sheet_jpg)
    print(f"[master] Built {final_mp4} ({total_dur:.2f}s, {final_mp4.stat().st_size/1e6:.2f} MB) + sheet {sheet_jpg}", flush=True)
    return final_mp4


def get_ad_recipes() -> dict[str, dict[str, Any]]:
    return {
        "ad1": {
            "eyebrow": "TUBEAPI.IO  ·  EPISODE I",
            "title": "THE $40,000 INVOICE",
            "music": AUDIO_LIB / "gangstas_paradise_slowed.mp3",
            "track_drop_s": 32.72,
            "music_early_db": -20.0,
            "music_reveal_db": -9.5,
            "music_end_db": -2.5,
            "shots": [
                Shot("broll", "t1_00_ext_trattoria", in_s=1.0, dur_s=1.1, speed=1.4, zoom=1.08),
                Shot("talk", "t1_01_nephew_invoice", tail_hold=1.5, subtitle_lines=["Uncle, big news.", "$40,000. Thirty videos.", "Agency quality."]),
                Shot("talk", "t1_02_boss_forty", tail_hold=1.7, subtitle_lines=["$40,000. For thirty videos.", "You are breaking my heart."]),
                Shot("talk", "t1_03_boss_tubeapi_v2", tail_hold=1.4, zoom=1.12, is_reveal=True, subtitle_lines=["We use TubeAPI.io.", "One endpoint. Every model.", "Pennies a clip."]),
                Shot("broll", "t1_04_broll_laptop_cash", in_s=1.2, dur_s=0.75, speed=1.8, zoom=1.08),
                Shot("talk", "t1_05_nephew_contract", tail_hold=1.0, subtitle_lines=["Pennies?", "Uncle, I signed a 12-month retainer."]),
                Shot("talk", "t1_06_boss_exit", tail_hold=3.8, subtitle_lines=["Cancel it.", "The family runs on TubeAPI.io now."]),
                Shot("card", "end_t1.png", dur_s=3.0),
            ],
        },
        "ad2": {
            "eyebrow": "TUBEAPI.IO  ·  EPISODE II",
            "title": "ONE HUNDRED CHANNELS",
            "music": AUDIO_LIB / "executioner_slowed.mp3",
            "track_drop_s": 14.0,
            "music_early_db": -20.0,
            "music_reveal_db": -10.0,
            "music_end_db": -2.8,
            "shots": [
                Shot("broll", "t2_00_broll_monitors", in_s=0.6, dur_s=1.1, speed=1.4, zoom=1.08),
                Shot("talk", "t2_01_book_hundred", tail_hold=1.2, zoom=1.08, subtitle_lines=["100 channels uploaded overnight.", "Twelve languages. Zero late edits."]),
                Shot("talk", "t2_02_nephew_actors", tail_hold=1.3, zoom=1.08, subtitle_lines=["Wait, Uncle.", "How many editors and voice actors do we have?"]),
                Shot("talk", "t2_03_boss_zero", tail_hold=1.3, zoom=1.10, is_reveal=True, subtitle_lines=["Zero. One endpoint. TubeAPI.io.", "Every video. Every voice."]),
                Shot("talk", "t2_04_book_phone", tail_hold=1.4, zoom=1.08, subtitle_lines=["Boss.", "Channel 47 says he needs a weekend off."]),
                Shot("talk", "t2_05_boss_apicall", tail_hold=3.4, zoom=1.08, subtitle_lines=["Channel 47 is an API call.", "Bruno."]),
                Shot("talk", "t2_06_book_nevermind", tail_hold=2.4, zoom=1.08, subtitle_lines=["Never mind.", "He says he loves weekends."]),
                Shot("card", "end_t2.png", dur_s=3.0),
            ],
        },
        "ad3": {
            "eyebrow": "TUBEAPI.IO  ·  EPISODE III",
            "title": "THE AGENCY RAID",
            "music": AUDIO_LIB / "nature_of_daylight.mp3",
            "track_drop_s": 194.5,
            "music_early_db": -19.5,
            "music_reveal_db": -9.5,
            "music_end_db": -2.8,
            "shots": [
                Shot("broll", "t3_00_ext_warehouse", in_s=0.8, dur_s=1.2, speed=1.3, zoom=1.08),
                Shot("talk", "t3_01_guru_barge", tail_hold=1.6, zoom=1.08, subtitle_lines=["Where are the cameras?", "Where are the fifty editors?"]),
                Shot("broll", "t3_02_broll_crate_laptop", in_s=0.8, dur_s=1.0, speed=1.5, zoom=1.08),
                Shot("talk", "t3_03_boss_no_crew", tail_hold=1.7, zoom=1.10, is_reveal=True, subtitle_lines=["No cameras. No fifty editors.", "Just TubeAPI.io."]),
                Shot("talk", "t3_04_bruno_stamp", tail_hold=2.5, zoom=1.08, subtitle_lines=["One API key. Unlimited videos.", "Your agency is retired."]),
                Shot("talk", "t3_05_guru_beg", tail_hold=1.5, zoom=1.08, subtitle_lines=["Hold on.", "One endpoint renders all of this?", "Can I get a key?"]),
                Shot("talk", "t3_06_boss_close", tail_hold=2.6, zoom=1.08, subtitle_lines=["tubeapi.io.", "Bring your own laptop."]),
                Shot("card", "end_t3.png", dur_s=3.0),
            ],
        },
    }


def main() -> None:
    ap = argparse.ArgumentParser(description="Master TubeAPI.io Syndicate Drama ads")
    ap.add_argument("ads", nargs="+", choices=["ad1", "ad2", "ad3"], help="Which ads to build")
    ap.add_argument("--suffix", default="v1", help="Output filename suffix (e.g. v1, v2)")
    args = ap.parse_args()

    recipes = get_ad_recipes()
    for ad_id in args.ads:
        r = recipes[ad_id]
        build_ad(
            ad_id=ad_id,
            title=r["title"],
            eyebrow=r["eyebrow"],
            shots=r["shots"],
            music_track=r["music"],
            track_drop_s=r.get("track_drop_s"),
            music_early_db=r["music_early_db"],
            music_reveal_db=r["music_reveal_db"],
            music_end_db=r["music_end_db"],
            out_name=f"tubeapi-mafia-{ad_id}-{args.suffix}.mp4",
        )


if __name__ == "__main__":
    main()
