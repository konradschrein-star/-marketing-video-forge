"""Master the three Omni syndicate ads (1080x1920, 16:9 letterboxed, 30 fps).

Reuses omni-syndicate/master_6_videos.py for the streaming compositor, the dialogue cleanup,
sidechain ducking, overlays and the Executioner drop splice. This file only turns the 10 ms
speech cut map (clips/speech_cut_map.json from qa_and_cut.py) into tight segments.

Usage: python master_ads.py [1] [2] [3]   (no args = all three)
"""
from __future__ import annotations

import json
import subprocess
import sys
from dataclasses import dataclass, field
from pathlib import Path

BASE = Path(__file__).resolve().parent
SYN = BASE.parent / "omni-syndicate"
sys.path.insert(0, str(SYN))

import master_6_videos as m6  # noqa: E402
from master_6_videos import SegmentSpec, SubtitleCue  # noqa: E402

CLIPS = BASE / "clips"
FAST = BASE / "clips_fast"
AUDIO = SYN / "audio"
GAP_SPLIT_S = 0.58  # playbook: vocal silence longer than this inside a line is cut out
PUNCH_ZOOM = 1.12  # alternate blocks punch in so a jump cut inside one shot reads as coverage


@dataclass
class Talk:
    clip: str
    subs: list[str] | None = None  # display text per block (None = cleaned whisper phrases)
    tail_extra: float = 0.0  # hold after the last word for the exit action
    head_extra: float = 0.0
    zoom: float = 1.0
    pan_x: float = 0.0
    pan_y: float = 0.0
    drop_blocks: list[int] = field(default_factory=list)  # block indexes to leave out
    keep_gaps: bool = False
    gain_db: float = 0.0


@dataclass
class Broll:
    clip: str
    in_s: float
    dur_s: float  # output seconds (after speed-up)
    speed: float = 2.5
    zoom: float = 1.0
    caption: str = ""


@dataclass
class Card:
    image: str
    dur_s: float = 2.6


CUT_MAP: dict = {}


def clean_text(t: str) -> str:
    return t.replace(" ,", ",").replace("$10 ,000", "$10,000").strip()


def fast_clip(clip: str, speed: float) -> Path:
    """Frame-blended speed-up (same recipe as Launch videos/_tools/fast_clips.py)."""
    if speed == 1.0:
        return CLIPS / f"{clip}.mp4"
    FAST.mkdir(exist_ok=True)
    out = FAST / f"{clip}_x{speed:g}.mp4"
    if not out.exists():
        vf = f"tmix=frames=3,setpts=PTS/{speed},fps=30"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(CLIPS / f"{clip}.mp4"), "-an", "-vf", vf,
                        "-c:v", "libx264", "-preset", "fast", "-crf", "15", "-g", "6", "-pix_fmt", "yuv420p", str(out)],
                       check=True)
    return out


def talk_segments(s: Talk) -> list[SegmentSpec]:
    info = CUT_MAP[s.clip]
    phrases = info["speech_phrases"]
    dur = float(info["duration_s"])
    if not phrases:
        raise RuntimeError(f"{s.clip}: no speech found")
    blocks: list[list[dict]] = [[phrases[0]]]
    for p in phrases[1:]:
        if s.keep_gaps or p["start_s"] - blocks[-1][-1]["end_s"] < GAP_SPLIT_S:
            blocks[-1].append(p)
        else:
            blocks.append([p])
    kept = [b for i, b in enumerate(blocks) if i not in s.drop_blocks]
    if s.subs is not None and len(s.subs) != len(kept):
        raise RuntimeError(f"{s.clip}: {len(kept)} blocks but {len(s.subs)} subtitle entries: "
                           + " / ".join(" ".join(p["text"] for p in b) for b in kept))
    segs: list[SegmentSpec] = []
    for bi, b in enumerate(kept):
        t_in = max(0.0, b[0]["tight_in_s"] - (s.head_extra if bi == 0 else 0.0))
        t_out = b[-1]["tight_out_s"]
        if bi == len(kept) - 1:
            t_out = min(dur - 0.05, t_out + s.tail_extra)
        seg_dur = round(t_out - t_in, 3)
        text = s.subs[bi] if s.subs is not None else clean_text(" ".join(p["text"] for p in b))
        cue_s = max(0.02, b[0]["start_s"] - t_in - 0.04)
        cue_e = min(seg_dur - 0.03, b[-1]["end_s"] - t_in + 0.16)
        zoom = s.zoom * (PUNCH_ZOOM if bi % 2 == 1 else 1.0)
        segs.append(SegmentSpec(CLIPS / f"{s.clip}.mp4", round(t_in, 3), seg_dur, use_clip_audio=True,
                                clip_gain_db=s.gain_db, base_zoom=zoom, pan_x=s.pan_x, pan_y=s.pan_y,
                                subtitles=[SubtitleCue(cue_s, cue_e, text)] if text else []))
    return segs


def build(shots: list) -> list[SegmentSpec]:
    segs: list[SegmentSpec] = []
    for s in shots:
        if isinstance(s, Talk):
            segs += talk_segments(s)
        elif isinstance(s, Broll):
            if not (CLIPS / f"{s.clip}.mp4").exists():
                print(f"[SKIP] optional b-roll {s.clip} not generated yet")
                continue
            src = fast_clip(s.clip, s.speed)
            cues = [SubtitleCue(0.1, s.dur_s - 0.05, s.caption)] if s.caption else []
            segs.append(SegmentSpec(src, s.in_s, s.dur_s, use_clip_audio=False, is_foley_only=True,
                                    base_zoom=s.zoom, subtitles=cues))
        elif isinstance(s, Card):
            segs.append(SegmentSpec(BASE / "brand" / s.image, 0.0, s.dur_s, use_clip_audio=False, is_static_image=True))
    return segs


def start_of(segs: list[SegmentSpec], clip: str) -> float:
    """Timeline start of the first segment cut from `clip`."""
    t = 0.0
    for sg in segs:
        if sg.src.stem == clip:
            return t
        t += sg.dur_sec
    raise KeyError(clip)


def end_of(segs: list[SegmentSpec], clip: str) -> float:
    t = 0.0
    last = None
    for sg in segs:
        t += sg.dur_sec
        if sg.src.stem == clip:
            last = t
    if last is None:
        raise KeyError(clip)
    return last


def music_bed(ad: dict, segs: list[SegmentSpec], total: float):
    track = ad["track"]
    drop_t = ad["drop_at"](segs)
    if track == "executioner_slowed.mp3":
        bed, exact_drop, _kicks = m6.build_executioner_custom_bed(total, drop_t)
        return bed, exact_drop
    seek = max(0.0, ad["track_drop_s"] - drop_t)
    return m6.decode_audio_stereo_48k(AUDIO / track, start_s=seek, dur_s=total), drop_t


def main() -> None:
    global CUT_MAP
    from edit_plan import ADS  # edit decisions live in edit_plan.py

    CUT_MAP = json.loads((CLIPS / "speech_cut_map.json").read_text(encoding="utf-8"))
    want = [int(a) for a in sys.argv[1:]] or sorted(ADS)
    for n in want:
        ad = ADS[n]
        segs = build(ad["shots"])
        total = sum(s.dur_sec for s in segs)
        bed, drop = music_bed(ad, segs, total)
        out = BASE / "out" / f"omni-syndicate-ad-{n}-2026-11-24.mp4"
        print(f"ad {n}: {len(segs)} segments, {total:.2f}s, drop at {drop:.2f}s")
        m6.render_master_video(
            out_mp4=out, canvas_w=1080, canvas_h=1920, viewport_w=1080, viewport_h=608, fps=30,
            segments=segs, music_bed=bed,
            global_cues=[SubtitleCue(0.20, 3.40, ad["title"], style="top_title")],
            duck_db=-11.5, music_base_db=ad.get("music_db", -2.0), impacts=[drop],
        )


if __name__ == "__main__":
    # Run through the importable module so edit_plan.py and this entry share one set of classes.
    import master_ads

    master_ads.main()
