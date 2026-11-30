"""Clean Re-Master of the 3 Mafia / Syndicate Ads ('The Family Business') — v2 Fixed Edition.

Fixes BOTH critical defects found in the Nov 24 renders:
  1. ZERO CLASHING MUSIC: Every dialogue clip uses Demucs `htdemucs` isolated pure vocals
     (`clips_vocals_only/`) — 100% of hallucinated Omni background music is stripped before mixing!
  2. ZERO EARLY CUTS: Keeps unbroken dramatic Mafia takes (`keep_gaps=True` by default unless
     cutting an explicit unwanted phrase/logo), adds natural head breath (`0.15s`) + generous
     post-word reaction/exit-action holds (`1.0s–2.2s`), and displays per-phrase synced subtitles
     cleanly across each unbroken shot.
"""
from __future__ import annotations

import json
import subprocess
import sys
from dataclasses import dataclass, field
from pathlib import Path

BASE = Path(r"C:\Projekte\20261011 avatarity\Launch videos\omni-syndicate-ads-2026-11-24")
SYN = Path(r"C:\Projekte\20261011 avatarity\Launch videos\omni-syndicate")
sys.path.insert(0, str(SYN))

import master_6_videos as m6  # noqa: E402
from master_6_videos import SegmentSpec, SubtitleCue  # noqa: E402

CLIPS_RAW = BASE / "clips"
CLIPS_VOC = BASE / "clips_vocals_only"
FAST = BASE / "clips_fast"
AUDIO = SYN / "audio"
OUT_DIR = Path(r"C:\Users\konra\Downloads\mafia_ads_clean_v2")
OUT_DIR.mkdir(parents=True, exist_ok=True)
GAP_SPLIT_S = 0.58


@dataclass
class CleanTalk:
    clip: str
    subs: list[str]
    head_pad: float = 0.18
    tail_hold: float = 1.25  # Let the actor's reaction / exit action play out!
    max_out_s: float | None = None  # Optional ceiling (e.g. before a logo appears)
    zoom: float = 1.0
    drop_blocks: list[int] = field(default_factory=list)
    gain_db: float = 0.5


@dataclass
class CleanBroll:
    clip: str
    in_s: float
    dur_s: float
    speed: float = 2.0
    zoom: float = 1.0


@dataclass
class CleanCard:
    image: str
    dur_s: float = 2.8


def fast_clip(clip: str, speed: float) -> Path:
    if speed == 1.0:
        return CLIPS_RAW / f"{clip}.mp4"
    FAST.mkdir(exist_ok=True)
    out = FAST / f"{clip}_x{speed:g}.mp4"
    if not out.exists():
        vf = f"tmix=frames=3,setpts=PTS/{speed},fps=30"
        subprocess.run(
            ["ffmpeg", "-v", "error", "-y", "-i", str(CLIPS_RAW / f"{clip}.mp4"), "-an", "-vf", vf,
             "-c:v", "libx264", "-preset", "fast", "-crf", "15", "-g", "6", "-pix_fmt", "yuv420p", str(out)],
            check=True,
        )
    return out


def build_talk(s: CleanTalk, cut_map: dict) -> list[SegmentSpec]:
    info = cut_map[s.clip]
    phrases = info["speech_phrases"]
    dur = float(info["duration_s"])
    src = CLIPS_VOC / f"{s.clip}.mp4"
    if not src.exists():
        raise FileNotFoundError(f"Missing Demucs vocal-isolated clip: {src}")

    # Group phrases into original blocks (same grouping as edit_plan so drop_blocks matches accurately)
    blocks: list[list[dict]] = [[phrases[0]]]
    for p in phrases[1:]:
        if p["start_s"] - blocks[-1][-1]["end_s"] < GAP_SPLIT_S:
            blocks[-1].append(p)
        else:
            blocks.append([p])

    kept = [b for i, b in enumerate(blocks) if i not in s.drop_blocks]
    assert len(kept) == len(s.subs), f"{s.clip}: kept {len(kept)} blocks vs {len(s.subs)} subs"

    # If no middle block was dropped, keep the ENTIRE performance as ONE smooth unbroken shot!
    kept_indices = [i for i in range(len(blocks)) if i not in s.drop_blocks]
    is_contiguous = kept_indices == list(range(kept_indices[0], kept_indices[-1] + 1))

    if is_contiguous:
        t_in = max(0.0, kept[0][0]["start_s"] - s.head_pad)
        t_out = min(dur - 0.08, kept[-1][-1]["end_s"] + s.tail_hold)
        if s.max_out_s is not None:
            t_out = min(t_out, s.max_out_s)
        seg_dur = round(max(0.4, t_out - t_in), 3)
        cues: list[SubtitleCue] = []
        for bi, b in enumerate(kept):
            cs = max(0.03, b[0]["start_s"] - t_in - 0.05)
            ce = min(seg_dur - 0.05, b[-1]["end_s"] - t_in + 0.28)
            if bi + 1 < len(kept):
                next_s = kept[bi + 1][0]["start_s"] - t_in - 0.06
                ce = min(ce, max(cs + 0.25, next_s))
            cues.append(SubtitleCue(round(cs, 3), round(ce, 3), s.subs[bi]))
        return [
            SegmentSpec(src, round(t_in, 3), seg_dur, use_clip_audio=True,
                        clip_gain_db=s.gain_db, base_zoom=s.zoom, subtitles=cues)
        ]

    # Non-contiguous (explicitly dropped a middle block like "Any face"): split cleanly across the gap with full tail hold!
    runs: list[list[int]] = [[kept_indices[0]]]
    for idx in kept_indices[1:]:
        if idx == runs[-1][-1] + 1:
            runs[-1].append(idx)
        else:
            runs.append([idx])

    sub_pos = 0
    segs: list[SegmentSpec] = []
    for ri, run in enumerate(runs):
        run_blocks = [blocks[i] for i in run]
        t_in = max(0.0, run_blocks[0][0]["start_s"] - (s.head_pad if ri == 0 else 0.08))
        t_out = min(dur - 0.08, run_blocks[-1][-1]["end_s"] + (s.tail_hold if ri == len(runs) - 1 else 0.14))
        if s.max_out_s is not None and ri == len(runs) - 1:
            t_out = min(t_out, s.max_out_s)
        seg_dur = round(max(0.35, t_out - t_in), 3)
        cues = []
        for b in run_blocks:
            cs = max(0.02, b[0]["start_s"] - t_in - 0.04)
            ce = min(seg_dur - 0.03, b[-1]["end_s"] - t_in + 0.24)
            cues.append(SubtitleCue(round(cs, 3), round(ce, 3), s.subs[sub_pos]))
            sub_pos += 1
        zoom = s.zoom * (1.10 if ri % 2 == 1 else 1.0)
        segs.append(SegmentSpec(src, round(t_in, 3), seg_dur, use_clip_audio=True,
                                clip_gain_db=s.gain_db, base_zoom=zoom, subtitles=cues))
    return segs


def start_of(segs: list[SegmentSpec], clip: str) -> float:
    t = 0.0
    for sg in segs:
        if sg.src.stem == clip:
            return t
        t += sg.dur_sec
    raise KeyError(clip)


Z1 = 1.07

ADS = {
    1: {
        "title": "CHAPTER ONE  ·  TEN THOUSAND DOLLARS|THE FAMILY BUSINESS  ·  RUNS ON AVATARITY",
        "track": "gangstas_paradise_slowed.mp3",
        "track_drop_s": 32.72,
        "drop_clip": "a1_03_laptop_reveal_v2",
        "music_db": -2.2,
        "shots": [
            CleanBroll("a1_00_exterior_snow", in_s=0.4, dur_s=2.0, speed=2.0),
            CleanTalk("a1_01_nephew_brag", ["Uncle, good news. I paid an agency $10,000 for one commercial."], tail_hold=1.45, zoom=Z1),
            CleanTalk("a1_02_boss_stray_sheep", ["$10,000.", "For one commercial.", "You have strayed, my little sheep."], tail_hold=1.55, zoom=Z1),
            CleanTalk("a1_03_laptop_reveal_v2", ["This family makes commercials for cents.", "Avatarity.", "One laptop."], drop_blocks=[3], tail_hold=0.45, max_out_s=5.70, zoom=Z1),
            CleanTalk("a1_03_laptop_reveal", ["No agency."], drop_blocks=[0, 1], head_pad=0.10, tail_hold=0.80, zoom=Z1),
            CleanBroll("a1_06_insert_laptop_cash", in_s=0.8, dur_s=1.8, speed=2.0),
            CleanTalk("a1_04_nephew_shock", ["Cents?", "The whole commercial?", "Uncle, I gave them $10,000."], tail_hold=1.60, zoom=Z1),
            CleanTalk("a1_05_boss_exit", ["Call the agency.", "Tell them the family has its own studio now."], tail_hold=2.40, zoom=Z1),
            CleanCard("end_ad1.png", dur_s=2.8),
        ],
    },
    2: {
        "title": "CHAPTER TWO  ·  FORTY HOSTS|THE FAMILY BUSINESS  ·  RUNS ON AVATARITY",
        "track": "executioner_slowed.mp3",
        "track_drop_s": 0.0,
        "drop_clip": "b2_05_boss_click",
        "music_db": -2.5,
        "shots": [
            CleanBroll("b2_01_monitor_wall", in_s=0.2, dur_s=2.0, speed=2.0),
            CleanTalk("b2_02_book_forty", ["Forty channels.", "Forty hosts.", "Not one of them has ever asked for lunch."], tail_hold=1.00),
            CleanTalk("b2_03_nico_where", ["Uncle, I never see these people come in.", "Where do they even sit?"], tail_hold=1.20),
            CleanTalk("b2_04_boss_dont", ["They don't sit.", "They don't sleep.", "They don't ask for a raise."], tail_hold=1.20),
            CleanTalk("b2_05_boss_click", ["Avatarity Studio.", "Any voice.", "One click."], drop_blocks=[1], tail_hold=1.30),
            CleanBroll("b2_08_insert_cash_machine", in_s=0.8, dur_s=1.6, speed=2.0, zoom=1.08),
            CleanTalk("b2_06_book_raise", ["Boss.", "Channel twelve says he wants a raise."], tail_hold=1.20),
            CleanTalk("b2_07_boss_unplug", ["Channel twelve is an avatar."], drop_blocks=[1], tail_hold=1.00),
            CleanBroll("b2_09_insert_plug", in_s=4.8, dur_s=1.9, speed=1.0),
            CleanTalk("b2_10_book_withdraws", ["Never mind.", "Channel twelve withdraws his request."], tail_hold=1.80),
            CleanCard("end_ad2.png", dur_s=2.8),
        ],
    },
    3: {
        "title": "CHAPTER THREE  ·  THE RAID|THE FAMILY BUSINESS  ·  RUNS ON AVATARITY",
        "track": "nature_of_daylight.mp3",
        "track_drop_s": 194.5,
        "drop_clip": "a3_02_boss_laptop",
        "music_db": -1.8,
        "shots": [
            CleanBroll("a3_00_exterior_van", in_s=0.1, dur_s=1.6, speed=2.2),
            CleanTalk("a3_01_raid_entry", ["Where are the cameras?", "Where is the film crew?", "Where is the studio?"], tail_hold=1.40),
            CleanBroll("a3_06_insert_laptop_pallets", in_s=0.8, dur_s=1.8, speed=2.0),
            CleanTalk("a3_02_boss_laptop", ["There is no crew.", "There is no studio.", "There is only Avatarity Studio."], tail_hold=1.35),
            CleanTalk("a3_03_watergun", ["Hands where I can see them. This one is loaded."], tail_hold=2.60),
            CleanTalk("a3_04_raider_login", ["So one prompt makes the whole movie?", "Can I get a login?"], tail_hold=1.15),
            CleanTalk("a3_07_squirt_reaction", ["Line up.", "One login each."], tail_hold=1.90),
            CleanTalk("a3_05_boss_close", ["avatarity.dev.", "Tell your crew.", "Bring your own laptop."], tail_hold=1.40),
            CleanCard("end_ad3.png", dur_s=2.8),
        ],
    },
}


def main() -> None:
    cut_map = json.loads((CLIPS_RAW / "speech_cut_map.json").read_text(encoding="utf-8"))
    want = [int(a) for a in sys.argv[1:]] or [1, 2, 3]
    for n in want:
        ad = ADS[n]
        segs: list[SegmentSpec] = []
        for s in ad["shots"]:
            if isinstance(s, CleanTalk):
                segs += build_talk(s, cut_map)
            elif isinstance(s, CleanBroll):
                src = fast_clip(s.clip, s.speed)
                segs.append(SegmentSpec(src, s.in_s, s.dur_s, use_clip_audio=False, is_foley_only=True, base_zoom=s.zoom))
            elif isinstance(s, CleanCard):
                segs.append(SegmentSpec(BASE / "brand" / s.image, 0.0, s.dur_s, use_clip_audio=False, is_static_image=True))

        total = sum(sg.dur_sec for sg in segs)
        drop_t = start_of(segs, ad["drop_clip"])
        if ad["track"] == "executioner_slowed.mp3":
            bed, exact_drop, _ = m6.build_executioner_custom_bed(total, drop_t)
        else:
            seek = max(0.0, ad["track_drop_s"] - drop_t)
            bed = m6.decode_audio_stereo_48k(AUDIO / ad["track"], start_s=seek, dur_s=total)
            exact_drop = drop_t

        out = OUT_DIR / f"mafia-ad-{n}-clean-v2.mp4"
        print(f"Mastering clean Mafia Ad {n}: {len(segs)} segments, {total:.2f}s, drop={exact_drop:.2f}s -> {out.name}", flush=True)
        m6.render_master_video(
            out_mp4=out, canvas_w=1080, canvas_h=1920, viewport_w=1080, viewport_h=608, fps=30,
            segments=segs, music_bed=bed,
            global_cues=[SubtitleCue(0.20, 3.40, ad["title"], style="top_title")],
            duck_db=-12.0, music_base_db=ad["music_db"], impacts=[exact_drop],
        )


if __name__ == "__main__":
    main()
