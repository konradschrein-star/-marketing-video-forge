#!/usr/bin/env python3
"""TubeAPI.io Vertical 9:16 Character Journey Reels Mastering Engine (v4 — 1080x1920, 24fps).

Supports Wave 1 (c1 Big-Head Billy, c2 Muppet Max) AND Wave 2 (c3 Tin-Can Tim, c4 Big-Head Billy Ep 2).
Upgrades from live Gemini Web App (cdp-9400) ruthless audit:
- Feathered obsidian caption scrim (`scrim_9x16_subs.png`) + top hook scrim (`scrim_9x16_top.png`)
  so white captions pop 10/10 even over white invoices, bright desks, and bright laptops.
- Crisp 4-frame Slate-Blue glow burst (0.08s+0.08s instead of 0.40s solid wall!) + strict subtitle
  clamping so captions NEVER render over a transition flash.
- Exact Whisper-word-aligned subtitle engine with strict zero-overlap invariant.
- 2x retina Playwright end cards (`end_c1..c4_9x16.png`) with TikTok/Reels bottom safe-zone (355px).
- 100% Demucs-isolated + afftdn + agate vocals, sidechain-ducked Hero's Journey score, -14 LUFS.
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
class ReelShot:
    kind: str  # "talk" | "card"
    clip: str
    in_s: float = 0.0
    out_s: float | None = None
    dur_s: float | None = None
    zoom: float = 1.03
    head_pad: float = 0.14
    tail_hold: float = 1.45
    subtitle_lines: list[str] = field(default_factory=list)
    is_reveal: bool = False
    vocal_gain_db: float = 0.0
    flash_out: bool = False
    sfx_at_end_offset: tuple[str, float, float] | None = None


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
    merged: dict[str, Any] = {}
    for p in (CAMPAIGN / "speech_audit.json", WAVE2 / "speech_audit.json"):
        if p.exists():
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


def allocate_reel_subs(
    t_cursor: float,
    in_s: float,
    eff_dur: float,
    sp_in: float,
    sp_out: float,
    subtitle_lines: list[str],
    words: list[dict[str, Any]],
    has_flash_in: bool = False,
    has_flash_out: bool = False,
) -> list[tuple[float, float, str]]:
    if not subtitle_lines:
        return []
    min_rel = 0.16 if has_flash_in else 0.05
    max_rel = eff_dur - (0.14 if has_flash_out else 0.08)
    rel_start = max(min_rel, sp_in - in_s)
    rel_end = min(max_rel, max(rel_start + 0.80, sp_out - in_s + 0.14))

    w_in = [w for w in words if float(w.get("end", 0)) > in_s and float(w.get("start", 0)) < in_s + eff_dur]
    line_word_counts = [max(1, len(line.split())) for line in subtitle_lines]

    raw_events: list[tuple[float, float, str]] = []
    if w_in and len(w_in) >= len(subtitle_lines):
        total_lc = sum(line_word_counts)
        n_w = len(w_in)
        idx_w = 0
        for i, line in enumerate(subtitle_lines):
            if i == len(subtitle_lines) - 1:
                take = max(1, n_w - idx_w)
            else:
                rem = len(subtitle_lines) - 1 - i
                target = round(n_w * line_word_counts[i] / total_lc)
                take = max(1, min(target, n_w - idx_w - rem))
            chunk = w_in[idx_w : idx_w + take]
            idx_w += take
            st = t_cursor + max(min_rel, float(chunk[0]["start"]) - in_s)
            en = t_cursor + min(max_rel, float(chunk[-1]["end"]) - in_s + 0.14)
            raw_events.append((st, max(st + 0.35, en), line))
    else:
        total_chars = sum(max(4, len(line)) for line in subtitle_lines)
        cur = t_cursor + rel_start
        span = max(0.6, rel_end - rel_start)
        for line in subtitle_lines:
            w = span * (max(4, len(line)) / total_chars)
            raw_events.append((cur, cur + max(0.30, w - 0.05), line))
            cur += w

    clean: list[tuple[float, float, str]] = []
    for i, (st, en, line) in enumerate(raw_events):
        if i + 1 < len(raw_events):
            en = min(en, raw_events[i + 1][0] - 0.05)
        en = min(en, t_cursor + max_rel)
        if en <= st + 0.12:
            en = min(t_cursor + max_rel, st + 0.25)
        clean.append((st, en, line))
    return clean


def build_reel_ass(hook_badge: str, sub_events: list[tuple[float, float, str]], out_ass: Path) -> None:
    header = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: ReelSub,Inter,72,&H00F8F7F7,&H00CBB6A3,&H0008090A,&HA008090A,1,0,0,0,100,100,0.4,0,1,4.8,2.6,2,82,82,350,1
Style: TopTag,Geist Mono,34,&H00CBB6A3,&H00CBB6A3,&H0008090A,&H9608090A,1,0,0,0,100,100,2.4,0,1,3.2,1.8,8,64,64,165,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    lines = [header]
    if hook_badge:
        lines.append(
            f"Dialogue: 2,{ass_time(0.10)},{ass_time(2.80)},TopTag,,0,0,0,,{{\\fad(160,300)}}{hook_badge}\n"
        )
    for st, en, txt in sub_events:
        safe = txt.replace("\n", "\\N")
        for kw in ("TubeAPI.io", "tubeapi.io", "TubeAPI", "10x", "1/10th", "$3,000", "$2,000", "$15,000", "90%"):
            if kw in safe:
                safe = safe.replace(kw, f"{{\\c&H00CBB6A3&}}{kw}{{\\c&H00F8F7F7&}}")
        lines.append(
            f"Dialogue: 1,{ass_time(st)},{ass_time(en)},ReelSub,,0,0,0,,{{\\fad(45,65)}}{safe}\n"
        )
    out_ass.write_text("".join(lines), encoding="utf-8")


def render_vertical_contact_sheet(mp4: Path, out_jpg: Path, cols: int = 5, rows: int = 2) -> None:
    dur = ffprobe_duration(mp4)
    n = cols * rows
    times = [min(dur - 0.15, (i + 0.35) * dur / n) for i in range(n)]
    tmp_dir = out_jpg.parent / f".vframes_{mp4.stem}"
    tmp_dir.mkdir(parents=True, exist_ok=True)
    fps: list[Path] = []
    for idx, ts in enumerate(times):
        fp = tmp_dir / f"f_{idx:02d}.jpg"
        subprocess.run(
            [
                "ffmpeg", "-y", "-v", "error", "-ss", f"{ts:.3f}", "-i", str(mp4),
                "-frames:v", "1", "-vf", "scale=270:480", "-q:v", "3", str(fp),
            ],
            check=True,
        )
        fps.append(fp)

    from PIL import Image, ImageDraw
    sheet = Image.new("RGB", (cols * 270, rows * 480), (8, 9, 10))
    draw = ImageDraw.Draw(sheet)
    for idx, (fp, ts) in enumerate(zip(fps, times)):
        im = Image.open(fp)
        r, c = divmod(idx, cols)
        sheet.paste(im, (c * 270, r * 480))
        draw.rectangle([c * 270 + 6, r * 480 + 6, c * 270 + 82, r * 480 + 30], fill=(8, 9, 10))
        draw.text((c * 270 + 10, r * 480 + 11), f"{ts:05.2f}s", fill=(163, 182, 203))
    out_jpg.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out_jpg, quality=90)
    for fp in fps:
        fp.unlink(missing_ok=True)
    tmp_dir.rmdir()


def build_reel(
    reel_id: str,
    hook_badge: str,
    shots: list[ReelShot],
    music_track: Path,
    track_drop_s: float | None = None,
    music_early_db: float = -19.5,
    music_reveal_db: float = -9.5,
    music_end_db: float = -4.2,
    out_dir: Path | None = None,
    qa_dir: Path | None = None,
    out_name: str = "",
) -> Path:
    dest_out = out_dir or OUT_DIR
    dest_qa = qa_dir or QA_DIR
    dest_out.mkdir(parents=True, exist_ok=True)
    dest_qa.mkdir(parents=True, exist_ok=True)
    work = dest_out.parent / f"_work_{reel_id}"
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
            dur = sh.dur_s or 3.1
            frames = int(round(dur * 24))
            # Source PNG is 2x retina (2160x3840) -> smooth zoompan directly down to 1080x1920!
            vf = (
                f"zoompan=z='1+0.035*on/{frames}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={frames}:s=1080x1920:fps=24,"
                f"fade=t=in:st=0:d=0.30,fade=t=out:st={dur-0.40:.2f}:d=0.40,format=yuv420p"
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
        voc_src = resolve_clip(sh.clip, vocals=True)
        clip_dur = ffprobe_duration(raw_src)
        audit = speech_map.get(sh.clip) or {}
        sp_in = float(audit.get("speech_start_s", 0.0))
        sp_out = float(audit.get("speech_end_s", clip_dur - 0.5))
        in_s = sh.in_s if sh.in_s > 0 else max(0.0, sp_in - sh.head_pad)
        out_s = min(clip_dur - 0.04, sh.out_s) if sh.out_s is not None else min(clip_dur - 0.04, max(sp_out + sh.tail_hold, in_s + 1.9))
        eff_dur = out_s - in_s

        if sh.is_reveal and reveal_time_s is None:
            reveal_time_s = t_cursor

        # Crisp 2-frame+2-frame (0.08s+0.08s) Slate Blue transformation flash (never a sluggish flat wall!)
        has_flash_in = idx > 0 and shots[idx - 1].flash_out
        is_before_card = idx + 1 < len(shots) and shots[idx + 1].kind == "card"
        flash_vf = f",fade=t=out:st={max(0.0, eff_dur-0.08):.3f}:d=0.08:color=#A3B6CB" if sh.flash_out else ""
        flash_in = ",fade=t=in:st=0:d=0.08:color=#A3B6CB" if has_flash_in else ""
        card_fade = f",fade=t=out:st={max(0.0, eff_dur-0.30):.3f}:d=0.30" if (is_before_card and not sh.flash_out) else ""
        vf = (
            f"scale=w=ceil(1080*{sh.zoom:.4f}/2)*2:h=ceil(1920*{sh.zoom:.4f}/2)*2:force_original_aspect_ratio=increase:flags=lanczos,"
            f"crop=1080:1920,eq=contrast=1.03:saturation=1.02{flash_in}{flash_vf}{card_fade},fps=24,format=yuv420p"
        )
        subprocess.run(
            [
                "ffmpeg", "-y", "-v", "error", "-ss", f"{in_s:.3f}", "-to", f"{out_s:.3f}",
                "-i", str(raw_src), "-vf", vf, "-c:v", "libx264", "-crf", "16", "-preset", "fast",
                "-an", str(v_out),
            ],
            check=True,
        )

        gain = f",volume={sh.vocal_gain_db:+.1f}dB" if abs(sh.vocal_gain_db) > 0.05 else ""
        af = (
            f"aresample=48000,highpass=f=85,lowpass=f=12000,"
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

        if sh.subtitle_lines:
            sub_events.extend(
                allocate_reel_subs(
                    t_cursor, in_s, eff_dur, sp_in, sp_out,
                    sh.subtitle_lines, audit.get("words") or [],
                    has_flash_in=has_flash_in, has_flash_out=sh.flash_out,
                )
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
            "is_reveal": sh.is_reveal, "flash_out": sh.flash_out, "extra_sfx": extra_sfx,
        })
        t_cursor += eff_dur

    total_dur = t_cursor
    if reveal_time_s is None:
        reveal_time_s = total_dur * 0.40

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
    build_reel_ass(hook_badge, sub_events, ass_path)

    m_start = max(0.0, (track_drop_s - reveal_time_s)) if track_drop_s is not None else 0.0
    end_card_start = seg_meta[-1]["start"] if seg_meta and seg_meta[-1]["kind"] == "card" else total_dur - 3.0

    v_early = 10 ** (music_early_db / 20.0)
    v_rev = 10 ** (music_reveal_db / 20.0)
    v_end = 10 ** (music_end_db / 20.0)
    r_t = max(0.5, reveal_time_s)
    e_t = max(r_t + 0.5, end_card_start)

    vol_expr = (
        f"if(lt(t,{r_t-0.35:.2f}),{v_early:.4f},"
        f"if(lt(t,{r_t+0.25:.2f}),{v_early:.4f}+({v_rev-v_early:.4f})*(t-{r_t-0.35:.2f})/0.60,"
        f"if(lt(t,{e_t-0.25:.2f}),{v_rev:.4f},"
        f"if(lt(t,{e_t+0.35:.2f}),{v_rev:.4f}+({v_end-v_rev:.4f})*(t-{e_t-0.25:.2f})/0.60,"
        f"{v_end:.4f}))))"
    )

    sub_sfx = SFX_LIB / "impacts-punch-impact-01.mp3"
    stinger_sfx = SFX_LIB / "logo-stingers-cinematic-logo-reveal-01.mp3"
    r_ms = int(round(r_t * 1000))
    e_ms = int(round(max(0, (e_t - 0.10)) * 1000))

    inputs = [
        "-i", str(vocals_wav),
        "-ss", f"{m_start:.3f}", "-t", f"{total_dur+0.5:.3f}", "-i", str(music_track),
    ]
    filter_parts = [
        "[0:a]asplit=2[voc_mix][voc_sc]",
        f"[1:a]aresample=48000,highpass=f=35,volume='{vol_expr}':eval=frame,afade=t=in:st=0:d=0.4,afade=t=out:st={max(0.0, total_dur-0.8):.2f}:d=0.8[mus_env]",
        "[mus_env][voc_sc]sidechaincompress=threshold=0.025:ratio=3.2:attack=25:release=300:makeup=1[mus_duck]",
    ]
    mix_labels = ["[voc_mix]", "[mus_duck]"]
    idx_in = 2
    if sub_sfx.exists():
        inputs += ["-i", str(sub_sfx)]
        filter_parts.append(
            f"[{idx_in}:a]aresample=48000,volume=-13dB,adelay={r_ms}|{r_ms},apad=whole_dur={total_dur:.3f}[sfx_rev]"
        )
        mix_labels.append("[sfx_rev]")
        idx_in += 1
    if stinger_sfx.exists():
        inputs += ["-i", str(stinger_sfx)]
        filter_parts.append(
            f"[{idx_in}:a]aresample=48000,volume=-12dB,adelay={e_ms}|{e_ms},apad=whole_dur={total_dur:.3f}[sfx_end]"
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
        if meta.get("flash_out"):
            wh = SFX_LIB / "transitions-fast-swish-02.mp3"
            if wh.exists():
                w_ms = int(round(max(0.0, meta["start"] + meta["dur"] - 0.16) * 1000))
                inputs += ["-i", str(wh)]
                lbl = f"sfx_fl_{m_idx}"
                filter_parts.append(
                    f"[{idx_in}:a]aresample=48000,volume=-15dB,adelay={w_ms}|{w_ms},apad=whole_dur={total_dur:.3f}[{lbl}]"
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

    final_mp4 = dest_out / (out_name or f"tubeapi-reel-{reel_id}.mp4")
    ass_escaped = ass_path.as_posix().replace(":", "\\:")
    fonts_escaped = FONT_DIR.as_posix().replace(":", "\\:")
    scrim_sub = CARDS_DIR / "scrim_9x16_subs.png"
    scrim_top = CARDS_DIR / "scrim_9x16_top.png"

    if scrim_sub.exists() and scrim_top.exists():
        v_fc = (
            f"[0:v][2:v]overlay=0:0:enable='lt(t,{end_card_start - 0.25:.2f})'[v1];"
            f"[v1][3:v]overlay=0:0:enable='lt(t,2.90)'[v2];"
            f"[v2]ass='{ass_escaped}':fontsdir='{fonts_escaped}',format=yuv420p[vout]"
        )
        subprocess.run(
            [
                "ffmpeg", "-y", "-v", "error",
                "-i", str(concat_v), "-i", str(mixed_wav),
                "-i", str(scrim_sub), "-i", str(scrim_top),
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
    render_vertical_contact_sheet(final_mp4, sheet_jpg)
    print(f"[reel] Built {final_mp4} ({total_dur:.2f}s, {final_mp4.stat().st_size/1e6:.2f} MB) + sheet {sheet_jpg}", flush=True)
    return final_mp4


def get_reel_recipes() -> dict[str, dict[str, Any]]:
    return {
        "c1": {
            "hook_badge": "WHY CREATORS ARE SWITCHING",
            "music": AUDIO_LIB / "gangstas_paradise_slowed.mp3",
            "track_drop_s": 32.72,
            "music_early_db": -20.0,
            "music_reveal_db": -9.5,
            "music_end_db": -4.2,
            "shots": [
                ReelShot("talk", "c1_01_drowning", tail_hold=1.5, subtitle_lines=["$3,000 this month.", "And I only got 12 videos."]),
                ReelShot("talk", "c1_02_piggybank", tail_hold=2.2, subtitle_lines=["Every retry costs $5.", "I'm literally going broke."], sfx_at_end_offset=("impacts-glass-shatter-02.mp3", 0.35, -8.0)),
                ReelShot("talk", "c1_03_discovery_v2", tail_hold=2.2, is_reveal=True, flash_out=True, subtitle_lines=["Wait... TubeAPI.io?", "10x cheaper?!"]),
                # Gemini Web App P0+P1: Fresh c1_04_king_v3 matches audio ("tenth of the cost") + zero Apple logo + snappy pace!
                ReelShot("talk", "c1_04_king_v3", tail_hold=1.10, subtitle_lines=["10x more videos.", "1/10th the cost."]),
                ReelShot("talk", "c1_05_cta_v2", tail_hold=1.35, subtitle_lines=["Stop burning cash.", "Go to tubeapi.io."]),
                ReelShot("card", "end_c1_9x16.png", dur_s=3.0),
            ],
        },
        "c2": {
            "hook_badge": "POV: YOUR AI VIDEO BILL",
            "music": AUDIO_LIB / "executioner_slowed.mp3",
            "track_drop_s": 14.0,
            "music_early_db": -20.0,
            "music_reveal_db": -10.0,
            "music_end_db": -4.2,
            "shots": [
                ReelShot("talk", "c2_01_wallet_fire", tail_hold=2.7, subtitle_lines=["My wallet is on fire.", "Just to render 10 clips."]),
                ReelShot("talk", "c2_02_stuck", tail_hold=1.6, subtitle_lines=["100 video ideas.", "Zero budget left."]),
                # Gemini Web App P1: Extend celebration beat + clean 2-line subtitle split
                ReelShot("talk", "c2_03_spark", tail_hold=2.45, is_reveal=True, flash_out=True, subtitle_lines=["Hold on... TubeAPI.io", "makes videos for pennies?"]),
                ReelShot("talk", "c2_04_mogul", tail_hold=1.65, zoom=1.08, subtitle_lines=["10x the content.", "A tenth of the bill."]),
                ReelShot("talk", "c2_05_closer", tail_hold=1.35, subtitle_lines=["Save 10x. Make 10x more.", "tubeapi.io"]),
                # Gemini Web App P1: Hold end card slightly longer (3.2s) for URL recall
                ReelShot("card", "end_c2_9x16.png", dur_s=3.2),
            ],
        },
        "c3": {
            "hook_badge": "POV: YOUR RENDER BILL",
            "music": AUDIO_LIB / "executioner_slowed.mp3",
            "track_drop_s": 14.0,
            "music_early_db": -20.0,
            "music_reveal_db": -9.5,
            "music_end_db": -4.2,
            "shots": [
                ReelShot("talk", "w2_c3_01_overheated", tail_hold=1.7, subtitle_lines=["$2,000 in render fees.", "My circuits are literally melting."]),
                ReelShot("talk", "w2_c3_02_empty_jar", tail_hold=1.8, subtitle_lines=["$5 every single retry.", "I can't afford to experiment."]),
                ReelShot("talk", "w2_c3_03_plug_in", tail_hold=1.9, is_reveal=True, flash_out=True, subtitle_lines=["Wait... TubeAPI.io", "renders videos for pennies?"]),
                ReelShot("talk", "w2_c3_04_studio_king", tail_hold=1.35, subtitle_lines=["10x the videos.", "A tenth of the cost."]),
                ReelShot("talk", "w2_c3_05_cta", tail_hold=1.15, subtitle_lines=["Stop burning cash.", "Go to tubeapi.io."]),
                ReelShot("card", "end_c3_9x16.png", dur_s=3.2),
            ],
        },
        "c4": {
            "hook_badge": "BIG-HEAD BILLY · EPISODE II",
            "music": AUDIO_LIB / "gangstas_paradise_slowed.mp3",
            "track_drop_s": 32.72,
            "music_early_db": -20.0,
            "music_reveal_db": -9.5,
            "music_end_db": -4.2,
            "shots": [
                ReelShot("talk", "w2_c4_01_quote", tail_hold=1.7, subtitle_lines=["$15,000 for five ads?", "And a six-week wait?"]),
                ReelShot("talk", "w2_c4_02_twenty_hooks", tail_hold=1.6, subtitle_lines=["I just wanted to test 20 hooks.", "Not sell my kidney."]),
                ReelShot("talk", "w2_c4_03_switch", tail_hold=1.8, is_reveal=True, flash_out=True, subtitle_lines=["Hold on... TubeAPI.io", "has every model for pennies?"]),
                ReelShot("talk", "w2_c4_04_fifty_ads", tail_hold=1.35, subtitle_lines=["50 ads before lunch.", "One tenth the budget."]),
                ReelShot("talk", "w2_c4_05_cta", tail_hold=1.15, subtitle_lines=["Make 10x more videos.", "Keep 90% of your cash.", "tubeapi.io"]),
                ReelShot("card", "end_c4_9x16.png", dur_s=3.2),
            ],
        },
    }


def main() -> None:
    ap = argparse.ArgumentParser(description="Master vertical 9:16 TubeAPI.io Character Journey Reels")
    ap.add_argument("reels", nargs="+", choices=["c1", "c2", "c3", "c4"], help="Which reels to build")
    ap.add_argument("--suffix", default="v4", help="Output filename suffix")
    ap.add_argument("--out-dir", type=Path, default=None)
    ap.add_argument("--qa-dir", type=Path, default=None)
    args = ap.parse_args()

    recipes = get_reel_recipes()
    for rid in args.reels:
        r = recipes[rid]
        build_reel(
            reel_id=rid,
            hook_badge=r["hook_badge"],
            shots=r["shots"],
            music_track=r["music"],
            track_drop_s=r.get("track_drop_s"),
            music_early_db=r["music_early_db"],
            music_reveal_db=r["music_reveal_db"],
            music_end_db=r["music_end_db"],
            out_dir=args.out_dir,
            qa_dir=args.qa_dir,
            out_name=f"tubeapi-reel-{rid}-{args.suffix}.mp4",
        )


if __name__ == "__main__":
    main()
