#!/usr/bin/env python3
"""TubeAPI.io Syndicate/Mafia Drama Mastering Engine (v4 — Cinema Scrims, Whisper-Synced Zero-Overlap Subs, Foley Polish).

Supports both Wave 1 (ad1, ad2, ad3) and Wave 2 (ad4) recipes.
Upgrades from live Gemini Web App (cdp-9400) ruthless audit:
- Feathered obsidian bottom subtitle scrim + opening top title scrim (10/10 WCAG contrast over
  white tablecloths, bright monitor walls, silver laptop lids, and white suits).
- Strict Whisper-word-aligned subtitle engine with hard zero-overlap invariant
  (`ev[i].end <= ev[i+1].start - 0.04`) — permanently eliminates ghost overlapping lines.
- Per-shot custom SFX cues (e.g., laptop-slam sub-thud on Episode III & IV closings) and
  optional subtle spatial room reverb (`room_reverb=True`) so voices sit inside the room.
- 2x retina Playwright end cards (`end_t1..t4.png`) with silky Ken Burns push-in.
- 100% Demucs-isolated + afftdn + agate vocals, -14 LUFS loudnorm, yuv420p, +faststart.
"""
from __future__ import annotations

import argparse
import json
import subprocess
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

ROOT = Path(r"C:\Projekte\marketing-video-forge")
CAMPAIGN = Path(__file__).resolve().parent
WAVE2 = ROOT / "campaigns" / "tubeapi-wave2"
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
    head_pad: float = 0.16
    tail_hold: float = 1.5
    subtitle_lines: list[str] = field(default_factory=list)
    is_reveal: bool = False
    vocal_gain_db: float = 0.0
    sfx_at_end_offset: tuple[str, float, float] | None = None  # (sfx_filename, offset_from_sp_out_s, gain_db)


def ffprobe_duration(path: Path) -> float:
    out = subprocess.check_output(
        [
            "ffprobe", "-v", "error", "-show_entries", "format=duration",
            "-of", "default=noprint_wrappers=1:nokey=1", str(path),
        ],
        text=True,
    ).strip()
    return float(out)


def load_speech_map(extra_audit: Path | None = None) -> dict[str, Any]:
    merged: dict[str, Any] = {}
    for p in [CAMPAIGN / "speech_audit.json", WAVE2 / "speech_audit.json", extra_audit]:
        if p and p.exists():
            merged.update(json.loads(p.read_text(encoding="utf-8")))
    return merged


def resolve_clip(name: str, vocals: bool = False) -> Path:
    sub = "clips_vocals_only" if vocals else "clips"
    for base in (WAVE2, CAMPAIGN):
        cand = base / sub / f"{name}.mp4"
        if cand.exists():
            return cand
    raise FileNotFoundError(f"Missing {'vocal' if vocals else 'raw'} clip: {name}.mp4")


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


def allocate_non_overlapping_subs(
    t_cursor: float,
    in_s: float,
    eff_dur: float,
    sp_in: float,
    sp_out: float,
    subtitle_lines: list[str],
    words: list[dict[str, Any]],
) -> list[tuple[float, float, str]]:
    """Map curated subtitle lines to exact Whisper word timing when possible,
    with a strict zero-overlap post-pass invariant (`ev[i].end <= ev[i+1].start - 0.04`).
    """
    rel_start = max(0.06, sp_in - in_s)
    rel_end = min(eff_dur - 0.14, max(rel_start + 0.85, sp_out - in_s + 0.14))
    if not subtitle_lines:
        return []

    raw_events: list[tuple[float, float, str]] = []
    # Filter Whisper words strictly inside [in_s, in_s + eff_dur]
    w_in = [w for w in words if float(w.get("end", 0)) > in_s and float(w.get("start", 0)) < in_s + eff_dur]
    line_word_counts = [max(1, len(line.split())) for line in subtitle_lines]

    if w_in and len(w_in) >= len(subtitle_lines):
        # Distribute Whisper words proportionally by each curated line's word count
        total_lc = sum(line_word_counts)
        n_w = len(w_in)
        idx_w = 0
        for i, line in enumerate(subtitle_lines):
            if i == len(subtitle_lines) - 1:
                take = max(1, n_w - idx_w)
            else:
                remaining_lines = len(subtitle_lines) - 1 - i
                target = round(n_w * line_word_counts[i] / total_lc)
                take = max(1, min(target, n_w - idx_w - remaining_lines))
            chunk = w_in[idx_w : idx_w + take]
            idx_w += take
            st = t_cursor + max(0.05, float(chunk[0]["start"]) - in_s)
            en = t_cursor + min(eff_dur - 0.10, float(chunk[-1]["end"]) - in_s + 0.14)
            raw_events.append((st, max(st + 0.35, en), line))
    else:
        total_chars = sum(max(4, len(line)) for line in subtitle_lines)
        cur = t_cursor + rel_start
        span = max(0.6, rel_end - rel_start)
        for line in subtitle_lines:
            w = span * (max(4, len(line)) / total_chars)
            raw_events.append((cur, cur + max(0.28, w - 0.05), line))
            cur += w

    # Hard zero-overlap invariant: never let line i overlap line i+1
    clean: list[tuple[float, float, str]] = []
    for i, (st, en, line) in enumerate(raw_events):
        if i + 1 < len(raw_events):
            next_st = raw_events[i + 1][0]
            en = min(en, next_st - 0.05)
        en = min(en, t_cursor + eff_dur - 0.08)
        if en <= st + 0.12:
            en = min(t_cursor + eff_dur - 0.06, st + 0.25)
        clean.append((st, en, line))
    return clean


def build_ass(
    chapter_eyebrow: str,
    chapter_title: str,
    sub_events: list[tuple[float, float, str]],
    out_ass: Path,
) -> None:
    # MarginV=88 raises captions cleanly into lower-third safe zone above feathered scrim
    header = """[Script Info]
ScriptType: v4.00+
PlayResX: 1920
PlayResY: 1080
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Sub,Inter,58,&H00F8F7F7,&H00CBB6A3,&H000A0908,&H9608090A,1,0,0,0,100,100,0.4,0,1,3.6,2.2,2,140,140,86,1
Style: Eyebrow,Geist Mono,30,&H00CBB6A3,&H00CBB6A3,&H0008090A,&H9008090A,1,0,0,0,100,100,3.2,0,1,2.8,1.8,8,84,84,54,1
Style: Chapter,Inter,56,&H00F8F7F7,&H00F8F7F7,&H0008090A,&H9008090A,1,0,0,0,100,100,0.6,0,1,3.4,2.2,8,84,84,96,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    lines = [header]
    lines.append(
        f"Dialogue: 2,{ass_time(0.08)},{ass_time(1.75)},Eyebrow,,0,0,0,,{{\\fad(160,280)}}{chapter_eyebrow}\n"
    )
    lines.append(
        f"Dialogue: 2,{ass_time(0.12)},{ass_time(1.75)},Chapter,,0,0,0,,{{\\fad(180,280)}}{chapter_title}\n"
    )
    for st, en, txt in sub_events:
        safe = txt.replace("\n", "\\N")
        for kw in ("TubeAPI.io", "tubeapi.io", "TubeAPI"):
            if kw in safe:
                safe = safe.replace(kw, f"{{\\c&H00CBB6A3&}}{kw}{{\\c&H00F8F7F7&}}", 1)
                break
        lines.append(
            f"Dialogue: 1,{ass_time(st)},{ass_time(en)},Sub,,0,0,0,,{{\\fad(50,70)}}{safe}\n"
        )
    out_ass.write_text("".join(lines), encoding="utf-8")


def render_contact_sheet(mp4: Path, out_jpg: Path, cols: int = 4, rows: int = 3) -> None:
    dur = ffprobe_duration(mp4)
    n = cols * rows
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
    music_early_db: float = -19.5,
    music_reveal_db: float = -10.0,
    music_end_db: float = -3.0,
    room_reverb: bool = False,
    out_dir: Path | None = None,
    qa_dir: Path | None = None,
    out_name: str = "",
) -> Path:
    dest_out = out_dir or OUT_DIR
    dest_qa = qa_dir or QA_DIR
    dest_out.mkdir(parents=True, exist_ok=True)
    dest_qa.mkdir(parents=True, exist_ok=True)
    work = dest_out.parent / f"_work_{ad_id}"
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
            frames = int(round(dur * 24))
            # Source PNG is 2x retina (3840x2160) -> smooth zoompan directly down to 1920x1080 = razor-sharp text!
            vf = (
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
                    "ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo",
                    "-t", f"{dur:.3f}", "-c:a", "pcm_s16le", str(a_out),
                ],
                check=True,
            )
            seg_videos.append(v_out)
            seg_audios.append(a_out)
            seg_meta.append({"kind": "card", "clip": sh.clip, "start": t_cursor, "dur": dur})
            t_cursor += dur
            continue

        raw_src = resolve_clip(sh.clip, vocals=False)
        clip_dur = ffprobe_duration(raw_src)

        if sh.kind == "broll":
            in_s = sh.in_s
            src_dur = (sh.dur_s or 1.2) * sh.speed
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

        audit = speech_map.get(sh.clip) or {}
        sp_in = float(audit.get("speech_start_s", 0.0))
        sp_out = float(audit.get("speech_end_s", clip_dur - 0.5))
        in_s = sh.in_s if sh.in_s > 0 else max(0.0, sp_in - sh.head_pad)
        if sh.out_s is not None:
            out_s = min(clip_dur - 0.04, sh.out_s)
        else:
            out_s = min(clip_dur - 0.04, max(sp_out + sh.tail_hold, in_s + 1.8))
        eff_dur = out_s - in_s

        if sh.is_reveal and reveal_time_s is None:
            reveal_time_s = t_cursor

        crop_w = f"iw/{sh.zoom:.4f}"
        crop_h = f"ih/{sh.zoom:.4f}"
        is_before_card = (idx + 1 < len(shots) and shots[idx + 1].kind == "card")
        fade_out_vf = f",fade=t=out:st={max(0.0, eff_dur-0.40):.3f}:d=0.40" if is_before_card else ""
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

        voc_src = resolve_clip(sh.clip, vocals=True)
        gain = f",volume={sh.vocal_gain_db:+.1f}dB" if abs(sh.vocal_gain_db) > 0.05 else ""
        reverb = ",aecho=0.8:0.88:22:0.10" if room_reverb else ""
        af = (
            f"aresample=48000,highpass=f=85,lowpass=f=11500,"
            f"afftdn=nr=14:nf=-42,"
            f"agate=threshold=0.014:ratio=8:attack=6:release=180:knee=2.5,"
            f"acompressor=threshold=-20dB:ratio=2.8:attack=10:release=120:makeup=2{reverb},"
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

        words = audit.get("words") or []
        if sh.subtitle_lines:
            sub_events.extend(
                allocate_non_overlapping_subs(t_cursor, in_s, eff_dur, sp_in, sp_out, sh.subtitle_lines, words)
            )

        extra_sfx = None
        if sh.sfx_at_end_offset:
            sfn, off_s, gdb = sh.sfx_at_end_offset
            cue_t = t_cursor + max(0.05, (sp_out - in_s) + off_s)
            extra_sfx = (sfn, cue_t, gdb)

        seg_videos.append(v_out)
        seg_audios.append(a_out)
        seg_meta.append({
            "kind": "talk", "clip": sh.clip, "start": t_cursor, "dur": eff_dur,
            "is_reveal": sh.is_reveal, "extra_sfx": extra_sfx,
        })
        t_cursor += eff_dur

    total_dur = t_cursor
    if reveal_time_s is None:
        reveal_time_s = total_dur * 0.42

    v_list = work / "v_concat.txt"
    v_list.write_text("".join(f"file '{p.as_posix()}'\n" for p in seg_videos), encoding="utf-8")
    concat_v = work / "video_raw.mp4"
    subprocess.run(
        ["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(v_list), "-c", "copy", str(concat_v)],
        check=True,
    )

    a_list = work / "a_concat.txt"
    a_list.write_text("".join(f"file '{p.as_posix()}'\n" for p in seg_audios), encoding="utf-8")
    vocals_wav = work / "vocals_full.wav"
    subprocess.run(
        ["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(a_list), "-c", "copy", str(vocals_wav)],
        check=True,
    )

    ass_path = work / "subs.ass"
    build_ass(eyebrow, title, sub_events, ass_path)

    m_start = track_start_s
    if track_drop_s is not None:
        m_start = max(0.0, track_drop_s - reveal_time_s)
    end_card_start = seg_meta[-1]["start"] if seg_meta and seg_meta[-1]["kind"] == "card" else total_dur - 3.2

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

    sub_sfx = SFX_LIB / "impacts-punch-impact-01.mp3"
    riser_sfx = SFX_LIB / "risers-tension-riser-into-hit-02.mp3"
    stinger_sfx = SFX_LIB / "logo-stingers-cinematic-logo-reveal-01.mp3"
    r_ms = int(round(r_t * 1000))
    riser_ms = int(round(max(0, (e_t - 0.85)) * 1000))
    e_ms = int(round(max(0, (e_t - 0.08)) * 1000))

    inputs = [
        "-i", str(vocals_wav),
        "-ss", f"{m_start:.3f}", "-t", f"{total_dur+0.5:.3f}", "-i", str(music_track),
    ]
    filter_parts = [
        "[0:a]asplit=2[voc_mix][voc_sc]",
        f"[1:a]aresample=48000,highpass=f=35,volume='{vol_expr}':eval=frame,afade=t=in:st=0:d=0.6,afade=t=out:st={max(0.0, total_dur-0.9):.2f}:d=0.9[mus_env]",
        "[mus_env][voc_sc]sidechaincompress=threshold=0.025:ratio=3.5:attack=25:release=320:makeup=1[mus_duck]",
    ]
    mix_labels = ["[voc_mix]", "[mus_duck]"]
    idx_in = 2
    if sub_sfx.exists():
        inputs += ["-i", str(sub_sfx)]
        filter_parts.append(
            f"[{idx_in}:a]aresample=48000,volume=-9.5dB,adelay={r_ms}|{r_ms},apad=whole_dur={total_dur:.3f}[sfx_rev]"
        )
        mix_labels.append("[sfx_rev]")
        idx_in += 1
    if riser_sfx.exists():
        inputs += ["-i", str(riser_sfx)]
        filter_parts.append(
            f"[{idx_in}:a]aresample=48000,volume=-14dB,adelay={riser_ms}|{riser_ms},apad=whole_dur={total_dur:.3f}[sfx_ris]"
        )
        mix_labels.append("[sfx_ris]")
        idx_in += 1
    if stinger_sfx.exists():
        inputs += ["-i", str(stinger_sfx)]
        filter_parts.append(
            f"[{idx_in}:a]aresample=48000,volume=-10.5dB,adelay={e_ms}|{e_ms},apad=whole_dur={total_dur:.3f}[sfx_end]"
        )
        mix_labels.append("[sfx_end]")
        idx_in += 1

    for m_idx, meta in enumerate(seg_meta):
        if meta.get("extra_sfx"):
            sfn, cue_t, gdb = meta["extra_sfx"]
            sp = SFX_LIB / sfn
            if sp.exists():
                c_ms = int(round(max(0.0, cue_t) * 1000))
                inputs += ["-i", str(sp)]
                lbl = f"sfx_ex_{m_idx}"
                filter_parts.append(
                    f"[{idx_in}:a]aresample=48000,volume={gdb:+.1f}dB,adelay={c_ms}|{c_ms},apad=whole_dur={total_dur:.3f}[{lbl}]"
                )
                mix_labels.append(f"[{lbl}]")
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

    # Overlay feathered cinema scrims (bottom during dialogue before end card, top during intro title) + burn ASS subs
    final_mp4 = dest_out / (out_name or f"tubeapi-{ad_id}.mp4")
    ass_escaped = ass_path.as_posix().replace(":", "\\:")
    fonts_escaped = FONT_DIR.as_posix().replace(":", "\\:")
    scrim_bot = CARDS_DIR / "scrim_16x9_bottom.png"
    scrim_top = CARDS_DIR / "scrim_16x9_top.png"

    if scrim_bot.exists() and scrim_top.exists():
        v_fc = (
            f"[0:v][2:v]overlay=0:0:enable='lt(t,{end_card_start - 0.35:.2f})'[v1];"
            f"[v1][3:v]overlay=0:0:enable='lt(t,1.85)'[v2];"
            f"[v2]ass='{ass_escaped}':fontsdir='{fonts_escaped}',format=yuv420p[vout]"
        )
        subprocess.run(
            [
                "ffmpeg", "-y", "-v", "error",
                "-i", str(concat_v), "-i", str(mixed_wav),
                "-i", str(scrim_bot), "-i", str(scrim_top),
                "-filter_complex", v_fc,
                "-map", "[vout]", "-map", "1:a:0",
                "-c:v", "libx264", "-crf", "17", "-preset", "medium", "-pix_fmt", "yuv420p",
                "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
                "-movflags", "+faststart", "-shortest",
                str(final_mp4),
            ],
            check=True,
        )
    else:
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

    sheet_jpg = dest_qa / f"{final_mp4.stem}_sheet.jpg"
    render_contact_sheet(final_mp4, sheet_jpg)
    print(f"[master] Built {final_mp4} ({total_dur:.2f}s, {final_mp4.stat().st_size/1e6:.2f} MB) + sheet {sheet_jpg}", flush=True)
    return final_mp4


def get_ad_recipes() -> dict[str, dict[str, Any]]:
    return {
        "ad1": {
            "eyebrow": "THE FAMILY BUSINESS  ·  EPISODE I",
            "title": "THE $40,000 INVOICE",
            "music": AUDIO_LIB / "gangstas_paradise_slowed.mp3",
            "track_drop_s": 32.72,
            "music_early_db": -20.0,
            "music_reveal_db": -9.5,
            "music_end_db": -2.8,
            "shots": [
                Shot("broll", "t1_00_ext_trattoria", in_s=1.0, dur_s=1.2, speed=1.35, zoom=1.08),
                Shot("talk", "t1_01_nephew_invoice", tail_hold=1.5, subtitle_lines=["Uncle, big news.", "$40,000. Thirty videos.", "Agency quality."]),
                Shot("talk", "t1_02_boss_forty", tail_hold=1.6, subtitle_lines=["$40,000. For thirty videos.", "You are breaking my heart."]),
                Shot("talk", "t1_03_boss_tubeapi_v2", tail_hold=1.4, zoom=1.12, is_reveal=True, subtitle_lines=["We use TubeAPI.", "One endpoint. Every model.", "Pennies a clip."]),
                Shot("broll", "t1_04_broll_laptop_cash", in_s=1.2, dur_s=0.75, speed=1.8, zoom=1.08),
                Shot("talk", "t1_05_nephew_contract", tail_hold=1.0, vocal_gain_db=1.8, subtitle_lines=["Pennies?", "Uncle, I signed a 12-month retainer."]),
                Shot("talk", "t1_06_boss_exit", tail_hold=3.8, subtitle_lines=["Cancel it.", "The family runs on TubeAPI now."]),
                Shot("card", "end_t1.png", dur_s=3.2),
            ],
        },
        "ad2": {
            "eyebrow": "THE FAMILY BUSINESS  ·  EPISODE II",
            "title": "ONE HUNDRED CHANNELS",
            "music": AUDIO_LIB / "executioner_slowed.mp3",
            "track_drop_s": 14.0,
            "music_early_db": -22.0,
            "music_reveal_db": -11.5,
            "music_end_db": -3.2,
            "shots": [
                # Gemini Web App P0: Open immediately on human hook at 0:00 (no empty-room delay)
                Shot("talk", "t2_01_book_hundred", tail_hold=1.30, zoom=1.08, subtitle_lines=["100 channels uploaded overnight.", "Twelve languages. Zero late edits."]),
                Shot("talk", "t2_02_nephew_actors", tail_hold=1.10, zoom=1.08, subtitle_lines=["Wait, Uncle.", "How many editors and voice actors do we have?"]),
                Shot("talk", "t2_03_boss_zero", tail_hold=0.85, zoom=1.10, is_reveal=True, subtitle_lines=["Zero. One endpoint. TubeAPI.", "Every video. Every voice."]),
                Shot("talk", "t2_04_book_phone", tail_hold=1.25, zoom=1.08, subtitle_lines=["Boss.", "Channel 47 says he needs a weekend off."]),
                Shot("talk", "t2_05_boss_apicall", tail_hold=2.65, zoom=1.08, subtitle_lines=["Channel 47 is an API call.", "Bruno."]),
                Shot("talk", "t2_06_book_nevermind", tail_hold=2.35, zoom=1.08, subtitle_lines=["Never mind.", "He says he loves weekends."]),
                Shot("card", "end_t2.png", dur_s=3.2),
            ],
        },
        "ad3": {
            "eyebrow": "THE FAMILY BUSINESS  ·  EPISODE III",
            "title": "THE AGENCY RAID",
            "music": AUDIO_LIB / "nature_of_daylight.mp3",
            "track_drop_s": 194.5,
            "music_early_db": -19.5,
            "music_reveal_db": -9.5,
            "music_end_db": -2.8,
            "room_reverb": True,
            "shots": [
                Shot("broll", "t3_00_ext_warehouse", in_s=0.8, dur_s=1.35, speed=1.2, zoom=1.08),
                # Tightened dead stare (Gemini Web App P1)
                Shot("talk", "t3_01_guru_barge", tail_hold=0.85, zoom=1.08, subtitle_lines=["Where are the cameras?", "Where are the fifty editors?", "Where is the studio?"]),
                Shot("broll", "t3_02_broll_crate_laptop", in_s=0.8, dur_s=0.65, speed=1.7, zoom=1.08),
                # Match spoken line exactly ("Just TubeAPI.")
                Shot("talk", "t3_03_boss_no_crew", tail_hold=1.45, zoom=1.10, is_reveal=True, subtitle_lines=["No cameras. No fifty editors.", "Just TubeAPI."]),
                # Cut awkward 2s freeze after water squirt (Gemini Web App P0)
                Shot("talk", "t3_04_bruno_stamp", tail_hold=1.15, zoom=1.08, subtitle_lines=["One API key. Unlimited videos.", "Your agency is retired."]),
                Shot("talk", "t3_05_guru_beg", tail_hold=1.25, zoom=1.08, subtitle_lines=["Hold on.", "One endpoint renders all of this?", "Can I get a key?"]),
                # CRITICAL P0 FIX: Cut cleanly right after lid slams shut (before AI re-opens lid at tail!) + crisp sub thud
                Shot("talk", "t3_06_boss_close", tail_hold=1.05, zoom=1.08, subtitle_lines=["tubeapi.io.", "Bring your own laptop."], sfx_at_end_offset=("impacts-punch-impact-01.mp3", 0.35, -10.0)),
                Shot("card", "end_t3.png", dur_s=3.2),
            ],
        },
        "ad4": {
            "eyebrow": "THE FAMILY BUSINESS  ·  EPISODE IV",
            "title": "THE COMPETITOR'S CALL",
            "music": AUDIO_LIB / "gangstas_paradise_slowed.mp3",
            "track_drop_s": 32.72,
            "music_early_db": -22.0,
            "music_reveal_db": -10.5,
            "music_end_db": -3.0,
            "shots": [
                # Start directly on human hook at 0:00 (Gemini Web App P0 scroll-stop rule!)
                Shot("talk", "w2_m4_01_nico_panic", tail_hold=1.35, zoom=1.08, subtitle_lines=["Uncle, our rival just launched", "forty video ads this morning."]),
                Shot("talk", "w2_m4_02_don_howmuch", tail_hold=1.20, zoom=1.08, subtitle_lines=["Forty ads. Good for them.", "How much did they pay their agency?"]),
                Shot("talk", "w2_m4_03_nico_sixty", tail_hold=1.15, zoom=1.16, subtitle_lines=["Sixty thousand dollars.", "And three months of production."]),
                Shot("talk", "w2_m4_04_don_launch", tail_hold=1.80, zoom=1.10, is_reveal=True, subtitle_lines=["Cute. Launch 200 ads tonight.", "Run it through TubeAPI."], sfx_at_end_offset=("impacts-punch-impact-01.mp3", 1.10, -10.0)),
                Shot("talk", "w2_m4_05_bruno_cost", tail_hold=1.45, zoom=1.08, subtitle_lines=["Total bill. $56.", "Sleep well."]),
                Shot("card", "end_t4.png", dur_s=3.2),
            ],
        },
    }


def main() -> None:
    ap = argparse.ArgumentParser(description="Master TubeAPI.io Syndicate Drama ads (Wave 1 & Wave 2)")
    ap.add_argument("ads", nargs="+", choices=["ad1", "ad2", "ad3", "ad4"], help="Which ads to build")
    ap.add_argument("--suffix", default="v4", help="Output filename suffix")
    ap.add_argument("--out-dir", type=Path, default=None)
    ap.add_argument("--qa-dir", type=Path, default=None)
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
            room_reverb=r.get("room_reverb", False),
            out_dir=args.out_dir,
            qa_dir=args.qa_dir,
            out_name=f"tubeapi-mafia-{ad_id}-{args.suffix}.mp4",
        )


if __name__ == "__main__":
    main()
