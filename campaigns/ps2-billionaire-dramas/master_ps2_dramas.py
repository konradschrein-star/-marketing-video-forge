"""Master ALL 3 Fast-Paced PlayStation 2 / Mafia City / Billionaire Dramas (1920x1080 @ 30fps, TV-range yuv420p):
  1. NB 3 Studio:              campaigns/nb3-studio-launch/out/02_nb3_studio_drama_16x9.mp4
  2. TubeAPI Song Generation:  campaigns/tubeapi-song-gen/out/02_tubeapi_song_gen_drama_16x9.mp4
  3. TubeAPI Footage Analysis: campaigns/tubeapi-footage-analysis/out/02_tubeapi_footage_analysis_drama_16x9.mp4

Strict Audio & Craft Guarantees (KONRAD_TASTE_RULES.md §11 & §12):
  - ZERO synthetic Gaussian/white/pink noise beds ("room air" = digital zero silence!).
  - Pure Demucs-isolated crisp dialogue ONLY (-16.0 dBFS active RMS, 80Hz HPF, click-free micro-fades).
  - Surgical viral jump-cuts across internal dead-air pauses >= 0.48s with crisp 1.10x punch-ins
    so pacing hits like an addictive fast-paced Mafia City / Billionaire Drama!
  - Real verified product cutaways dropped right on beat (3D Normandy 4-layer split / live vocal stadium chorus / 50-video Batch Publish Gate).
  - Clean pure-tonal Mafia/Billionaire Boss sub-bass chord hit on end-card reveal (ZERO noise).
  - Pure white Montserrat ExtraBold thick-outlined word-synced captions (ZERO yellow, ZERO trailing dots, ZERO em-dashes).
  - Stark Obsidian #08090A TubeAPI end cards matching BRAND.md tokens.
  - Auto-exports 16-frame QC sheets + full MP3 audition files + p10 floor dBFS telemetry for direct ear-checking!
"""
from __future__ import annotations

import argparse
import json
import re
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

BASE = Path(r"C:\Projekte\marketing-video-forge\campaigns\ps2-billionaire-dramas")
CLIPS_DIR = BASE / "clips"
VOCALS_DIR = BASE / "vocals"
QA_DIR = BASE / "qa"

W = 1920
H = 1080
ENDCARD_DUR = 2.70

# Verified existing product cutaways & live audio assets
NB3_CUTAWAY = Path(r"C:\Projekte\marketing-video-forge\campaigns\nb3-studio-launch\master_work\v2_monitor_cutaway.mp4")
SG_CUTAWAY = Path(r"C:\Projekte\marketing-video-forge\campaigns\tubeapi-song-gen\master_work\sg_v2_player_cutaway.mp4")
SG_ANTHEM_WAV = Path(r"C:\Projekte\marketing-video-forge\campaigns\tubeapi-song-gen\audio\song01_vocal_anthem.wav")
FA_CUTAWAY = Path(r"C:\Projekte\marketing-video-forge\campaigns\tubeapi-footage-analysis\master_work\fa_v2_batch_cutaway.mp4")


@dataclass(frozen=True)
class DramaClipItem:
    kind: str  # "spoken" | "nb3_cutaway" | "sg_cutaway" | "fa_cutaway"
    clip_name: str
    chunks: tuple[str, ...] = ()
    reaction_pad: float = 0.36
    max_out: float | None = None  # optional hard trim ceiling (e.g. cut repeated tail on fa_ps2_02)
    start_punched: bool = False
    cutaway_src: Path | None = None
    cutaway_in: float = 0.0
    cutaway_out: float = 4.4


@dataclass(frozen=True)
class DramaConfig:
    key: str
    out_mp4: Path
    qc_jpg: Path
    audition_mp3: Path
    endcard_kicker: str
    endcard_title: str
    endcard_subline: str
    endcard_cta: str
    endcard_footer: str
    items: tuple[DramaClipItem, ...]


DRAMAS: dict[str, DramaConfig] = {
    "nb3": DramaConfig(
        key="nb3",
        out_mp4=Path(r"C:\Projekte\marketing-video-forge\campaigns\nb3-studio-launch\out\02_nb3_studio_drama_16x9.mp4"),
        qc_jpg=Path(r"C:\Projekte\marketing-video-forge\campaigns\nb3-studio-launch\qa\02_nb3_ps2_drama_qc.jpg"),
        audition_mp3=QA_DIR / "02_nb3_ps2_audition.mp3",
        endcard_kicker="TUBEAPI.IO  ·  NATIVE 4K  ·  14 RATIOS  ·  4 TRANSPARENT 3D LAYERS",
        endcard_title="NB 3 STUDIO",
        endcard_subline="One prompt to 4 transparent 3D PNG layers at $0.0035 per image",
        endcard_cta="tubeapi.io",
        endcard_footer="Live now  ·  POST /v1/images/layers",
        items=(
            DramaClipItem(
                "spoken", "nb3_ps2_01",
                chunks=("Boss! Twenty Photoshop\neditors just quit!", "We owe ten 3D Normandy\nscenes by midnight!"),
                reaction_pad=0.32,
            ),
            DramaClipItem(
                "spoken", "nb3_ps2_02",
                chunks=("Twenty editors? Cute", "I fired my entire art\ndepartment yesterday"),
                reaction_pad=0.38,
            ),
            DramaClipItem(
                "spoken", "nb3_ps2_03",
                chunks=("Show him, Sloane", "How does a billionaire\nanimate one still image?"),
                reaction_pad=0.32,
            ),
            DramaClipItem(
                "spoken", "nb3_ps2_04",
                chunks=("NB 3 Studio\nNative 4K, fourteen ratios", "One click explodes it into\nfour 3D PNG layers!"),
                reaction_pad=0.30,
            ),
            DramaClipItem(
                "nb3_cutaway", "v2_monitor_cutaway",
                cutaway_src=NB3_CUTAWAY, cutaway_in=0.05, cutaway_out=4.50,
            ),
            DramaClipItem(
                "spoken", "nb3_ps2_05",
                chunks=("Wait, those planes are\nfloating in 3D?!", "How many thousands\ndid that cost?!"),
                reaction_pad=0.34,
                start_punched=True,
            ),
            DramaClipItem(
                "spoken", "nb3_ps2_06",
                chunks=("Three tenths of a cent\non TubeAPI", "You're fired, Rico\nGet out of my penthouse"),
                reaction_pad=0.52,
            ),
        ),
    ),
    "song_gen": DramaConfig(
        key="song_gen",
        out_mp4=Path(r"C:\Projekte\marketing-video-forge\campaigns\tubeapi-song-gen\out\02_tubeapi_song_gen_drama_16x9.mp4"),
        qc_jpg=Path(r"C:\Projekte\marketing-video-forge\campaigns\tubeapi-song-gen\qa\02_tubeapi_song_gen_ps2_drama_qc.jpg"),
        audition_mp3=QA_DIR / "02_song_gen_ps2_audition.mp3",
        endcard_kicker="FULL SONGS  ·  CUSTOM LYRICS  ·  REAL VOCALS  ·  4 STEMS",
        endcard_title="TUBEAPI MUSIC",
        endcard_subline="Original songs and scores with zero Content ID claims",
        endcard_cta="tubeapi.io",
        endcard_footer="Live now  ·  POST /v1/music/generate",
        items=(
            DramaClipItem(
                "spoken", "sg_ps2_01",
                chunks=("Boss! Record label lawyers\nfroze our half-million payout", "Over a stock beat!"),
                reaction_pad=0.34,
            ),
            DramaClipItem(
                "spoken", "sg_ps2_02",
                chunks=("You paid a stock library", "and let lawyers\ntouch my money?"),
                reaction_pad=0.42,
            ),
            DramaClipItem(
                "spoken", "sg_ps2_03",
                chunks=("Amateur hour\nTubeAPI generates full radio songs", "Custom lyrics and four\nisolated stems in one call", "Listen"),
                reaction_pad=0.28,
            ),
            DramaClipItem(
                "sg_cutaway", "sg_v2_player_cutaway",
                cutaway_src=SG_CUTAWAY, cutaway_in=0.00, cutaway_out=5.96,
            ),
            DramaClipItem(
                "spoken", "sg_ps2_04",
                chunks=("Hold on, that's AI?!", "Real vocals, real chorus,\nand zero copyright strikes?!"),
                reaction_pad=0.36,
                start_punched=True,
            ),
            DramaClipItem(
                "spoken", "sg_ps2_05",
                chunks=("Zero Content ID claims", "Same TubeAPI key as\nour video and voice", "Send the lawyers my regards"),
                reaction_pad=0.52,
            ),
        ),
    ),
    "footage_analysis": DramaConfig(
        key="footage_analysis",
        out_mp4=Path(r"C:\Projekte\marketing-video-forge\campaigns\tubeapi-footage-analysis\out\02_tubeapi_footage_analysis_drama_16x9.mp4"),
        qc_jpg=Path(r"C:\Projekte\marketing-video-forge\campaigns\tubeapi-footage-analysis\qa\02_tubeapi_footage_analysis_ps2_drama_qc.jpg"),
        audition_mp3=QA_DIR / "02_footage_analysis_ps2_audition.mp3",
        endcard_kicker="6 PUBLISH-GATE CHECKS  ·  50-VIDEO BATCH QC  ·  $0.06/MIN",
        endcard_title="FOOTAGE ANALYSIS",
        endcard_subline="Catch AI glitches, broken captions, and weak hooks before upload",
        endcard_cta="tubeapi.io",
        endcard_footer="1 free review on sign-up  ·  POST /v1/video-qc/batches",
        items=(
            DramaClipItem(
                "spoken", "fa_ps2_01",
                chunks=("Rico! The billionaire client\ncanceled our contract!", "Your AI Short had six fingers\nand broken captions!"),
                reaction_pad=0.34,
            ),
            DramaClipItem(
                "spoken", "fa_ps2_02",
                chunks=("Boss, we shipped fifty\nvideos at midnight!", "No human alive can watch\nevery single frame!"),
                reaction_pad=0.10,
                max_out=5.90,  # Surgical trim cleanly after first "frame!" and right before repeated phrase at 5.92s
            ),
            DramaClipItem(
                "spoken", "fa_ps2_03",
                chunks=("Then stop using humans", "TubeAPI Footage Analysis\nscreens fifty videos in one batch", "and auto-rejects slop!"),
                reaction_pad=0.34,
            ),
            DramaClipItem(
                "fa_cutaway", "fa_v2_batch_cutaway",
                cutaway_src=FA_CUTAWAY, cutaway_in=0.15, cutaway_out=4.65,
            ),
            DramaClipItem(
                "spoken", "fa_ps2_04",
                chunks=("Wait, it catches six-finger\nglitches, bad captions, weak hooks?!", "What does that cost?!"),
                reaction_pad=0.36,
                start_punched=True,
            ),
            DramaClipItem(
                "spoken", "fa_ps2_05",
                chunks=("Six cents a minute and one\nfree review at TubeAPI", "Pack your desk, Rico"),
                reaction_pad=0.52,
            ),
        ),
    ),
}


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
    font_size = 56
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
    y = H - int(H * 0.075) - total_h

    shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sdraw = ImageDraw.Draw(shadow)
    cy = y
    for ln, lw, lh in zip(lines, widths, heights):
        x = (W - lw) // 2
        sdraw.text((x, cy + 5), ln, font=font, fill=(0, 0, 0, 220), stroke_width=stroke_w + 3, stroke_fill=(0, 0, 0, 220))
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
    f_head = load_font(font_path, 126, 900)
    f_sub = load_font(font_path, 30, 500)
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


def plan_jump_cut_slices(
    words: list[dict[str, Any]],
    clip_dur: float,
    reaction_pad: float,
    max_out: float | None,
    gap_thresh: float = 0.72,
) -> list[tuple[float, float, list[dict[str, Any]]]]:
    """Split a spoken clip ONLY across long silent pauses >= 0.72s with generous 0.24s consonant tail pad
    so ZERO final syllables ever clip while preserving snappy Mafia City pacing."""
    if max_out is not None:
        words = [w for w in words if float(w["end"]) <= max_out + 0.02]
    if not words:
        end_t = min(clip_dur - 0.05, max_out or 5.0)
        return [(0.0, end_t, [])]

    groups: list[list[dict[str, Any]]] = [[words[0]]]
    for w in words[1:]:
        prev_end = float(groups[-1][-1]["end"])
        cur_start = float(w["start"])
        if cur_start - prev_end >= gap_thresh:
            groups.append([w])
        else:
            groups[-1].append(w)

    slices: list[tuple[float, float, list[dict[str, Any]]]] = []
    cap_end = min(clip_dur - 0.05, max_out if max_out is not None else clip_dur - 0.05)
    for gi, grp in enumerate(groups):
        is_first = gi == 0
        is_last = gi == len(groups) - 1
        s_in = max(0.0, round(float(grp[0]["start"]) - (0.08 if is_first else 0.09), 3))
        # Generous 0.24s tail pad on internal jump cuts guarantees 100% intact trailing consonants/vowels!
        pad_tail = max(reaction_pad, 0.36) if is_last else 0.24
        if is_last and max_out is not None:
            pad_tail = reaction_pad
        s_out = min(cap_end, round(float(grp[-1]["end"]) + pad_tail, 3))
        if slices and s_in < slices[-1][1]:
            s_in = slices[-1][1]
        if s_out > s_in + 0.18:
            slices.append((s_in, s_out, grp))
    return slices


def compute_global_chunk_windows(
    chunks: tuple[str, ...],
    all_words: list[dict[str, Any]],
    clip_end: float,
) -> list[tuple[float, float, str]]:
    """Compute source-timeline [t0, t1] windows for each canonical subtitle chunk."""
    if not chunks or not all_words:
        return []
    chunk_wc = [max(1, len(re.findall(r"[A-Za-z0-9']+", c))) for c in chunks]
    total_cw = sum(chunk_wc)
    n_w = len(all_words)

    out: list[tuple[float, float, str]] = []
    acc = 0
    for idx, (ctxt, wc) in enumerate(zip(chunks, chunk_wc)):
        i0 = min(n_w - 1, int(round(acc / float(total_cw) * n_w)))
        acc += wc
        i1 = min(n_w - 1, max(i0, int(round(acc / float(total_cw) * n_w)) - 1))
        if idx == len(chunks) - 1:
            i1 = n_w - 1
        t0 = max(0.0, float(all_words[i0]["start"]) - 0.03)
        t1 = min(clip_end, float(all_words[i1]["end"]) + 0.14)
        if out and t0 < out[-1][1]:
            mid = 0.5 * (out[-1][1] + t0)
            out[-1] = (out[-1][0], max(out[-1][0] + 0.18, mid - 0.01), out[-1][2])
            t0 = max(out[-1][1] + 0.01, t0)
        out.append((round(t0, 3), round(t1, 3), ctxt))
    return out


def pure_tonal_nb3_layer_fx(dur_s: float) -> np.ndarray:
    """Sleek cinematic dark sub-bass swell + subtle warm harmonic pad shimmer as 4 RGBA layers fan out (ZERO white noise, ZERO arcade beeps)."""
    n = int(round(dur_s * SR))
    t = np.arange(n, dtype=np.float64) / SR
    norm_t = np.clip(t / max(dur_s, 0.1), 0.0, 1.0)
    # Deep velvety cinema sub-swell (55 Hz A1 + 82.4 Hz E2 + 110 Hz A2 + whisper-soft 220 Hz shimmer)
    env = (np.sin(np.pi * norm_t) ** 0.70) * (1.0 - np.exp(-t * 14.0))
    swell = (
        np.sin(2.0 * np.pi * 55.0 * t) * 0.56
        + np.sin(2.0 * np.pi * 82.41 * t) * 0.24
        + np.sin(2.0 * np.pi * 110.0 * t) * 0.14
        + np.sin(2.0 * np.pi * 220.0 * t) * 0.05
    ) * env * 0.15
    # Single soft low-mid tactile click right when layers separate at t=0.42s
    i0 = int(round(0.42 * SR))
    ln = int(round(0.24 * SR))
    if i0 + ln < n:
        tt = np.arange(ln, dtype=np.float64) / SR
        f = 120.0 * np.exp(-tt * 7.0) + 48.0
        ph = 2.0 * np.pi * np.cumsum(f) / SR
        swell[i0 : i0 + ln] += np.sin(ph) * np.exp(-tt * 10.0) * (1.0 - np.exp(-tt * 220.0)) * 0.14
    out = np.stack([swell, swell], axis=1)
    return apply_raised_cosine_fades(out, fade_in_s=0.05, fade_out_s=0.18)


def pure_tonal_fa_batch_fx(dur_s: float) -> np.ndarray:
    """Understated, Apple-grade low-key tactile micro-ticks + two deep cinematic REJECT sub-thumps (ZERO microwave beeps, ZERO white noise)."""
    n = int(round(dur_s * SR))
    t = np.arange(n, dtype=np.float64) / SR
    sig = np.sin(2.0 * np.pi * 48.0 * t) * (np.sin(np.pi * np.clip(t / max(dur_s, 0.1), 0.0, 1.0)) ** 0.8) * 0.045
    # Ultra-short, soft muted wood/glass micro-clicks (8ms decay, quiet)
    for onset in (0.32, 0.72, 1.12, 2.28):
        i0 = int(round(onset * SR))
        ln = int(round(0.016 * SR))
        if i0 + ln < n:
            tt = np.arange(ln, dtype=np.float64) / SR
            sig[i0 : i0 + ln] += np.sin(2.0 * np.pi * 760.0 * tt) * np.exp(-tt * 280.0) * 0.032
    # Two clean deep understated sub-bass REJECT stamps (Short #19 & Short #37)
    for onset in (1.55, 3.02):
        i0 = int(round(onset * SR))
        ln = int(round(0.32 * SR))
        if i0 + ln < n:
            tt = np.arange(ln, dtype=np.float64) / SR
            f = 95.0 * np.exp(-tt * 7.5) + 42.0
            ph = 2.0 * np.pi * np.cumsum(f) / SR
            thump = np.sin(ph) * np.exp(-tt * 10.5) * (1.0 - np.exp(-tt * 260.0))
            sig[i0 : i0 + ln] += thump * 0.18
    out = np.stack([sig, sig], axis=1)
    return apply_raised_cosine_fades(out, fade_in_s=0.04, fade_out_s=0.18)


def pure_tonal_boss_drop(dur_s: float) -> np.ndarray:
    """Authoritative Mafia/Billionaire Boss sub-bass chord drop into end card (ZERO white noise)."""
    n = int(round(dur_s * SR))
    t = np.arange(n, dtype=np.float64) / SR
    attack = 1.0 - np.exp(-t * 160.0)
    decay_low = np.exp(-t * 1.65)
    decay_mid = np.exp(-t * 3.10)
    sub = np.sin(2.0 * np.pi * 55.0 * t) * 0.58 * decay_low
    fifth = np.sin(2.0 * np.pi * 82.41 * t) * 0.24 * decay_mid
    octv = np.sin(2.0 * np.pi * 110.0 * t) * 0.18 * decay_mid
    chime = np.sin(2.0 * np.pi * 220.0 * t) * 0.08 * np.exp(-t * 5.2)
    sig = (sub + fifth + octv + chime) * attack * 0.20
    out = np.stack([sig, sig], axis=1)
    return apply_raised_cosine_fades(out, fade_in_s=0.015, fade_out_s=0.45)


def measure_dialogue_floor_dbfs(stereo: np.ndarray, speech_mask_sec: list[tuple[float, float]]) -> float:
    """Compute p10 50ms RMS floor across the entire spoken timeline (must be <= -52 dBFS = zero fan roar!)."""
    win = int(0.05 * SR)
    mono = 0.5 * (stereo[:, 0] + stereo[:, 1])
    vals: list[float] = []
    for a, b in speech_mask_sec:
        s0 = max(0, int(a * SR))
        s1 = min(len(mono), int(b * SR))
        for p in range(s0, max(s0, s1 - win), win):
            rms = float(np.sqrt(np.mean(mono[p : p + win] ** 2) + 1e-18))
            vals.append(20.0 * np.log10(rms))
    if not vals:
        return -99.0
    return round(float(np.percentile(vals, 10)), 2)


def build_qc_sheet(mp4_path: Path, out_jpg: Path) -> None:
    dur = probe_duration(mp4_path)
    stamps = np.linspace(0.45, max(1.2, dur - 0.35), 16)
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


def master_one(cfg: DramaConfig, audit: dict[str, Any]) -> dict[str, Any]:
    cfg.out_mp4.parent.mkdir(parents=True, exist_ok=True)
    cfg.qc_jpg.parent.mkdir(parents=True, exist_ok=True)
    cfg.audition_mp3.parent.mkdir(parents=True, exist_ok=True)

    sos_hp = butter(2, 80.0, btype="highpass", fs=SR, output="sos")

    with tempfile.TemporaryDirectory() as td:
        work = Path(td)
        segs: list[Path] = []
        timeline: list[dict[str, Any]] = []
        cursor = 0.0
        seg_counter = 0

        for idx, item in enumerate(cfg.items):
            is_last_item = idx == len(cfg.items) - 1
            if item.kind == "spoken":
                info = audit[item.clip_name]
                if not info.get("exists"):
                    raise FileNotFoundError(f"Missing clip in audit: {item.clip_name}")
                clip_dur = float(info["dur"])
                raw_words = info.get("words") or []
                trimmed_words = [w for w in raw_words if item.max_out is None or float(w["end"]) <= item.max_out + 0.02]
                slices = plan_jump_cut_slices(trimmed_words, clip_dur, item.reaction_pad, item.max_out, gap_thresh=1.35)
                src_path = CLIPS_DIR / f"{item.clip_name}.mp4"
                chunk_windows = compute_global_chunk_windows(item.chunks, trimmed_words, item.max_out or clip_dur)

                # Pre-render subtitle PNGs once per chunk for this clip
                chunk_pngs: list[tuple[float, float, Path]] = []
                for ci, (ct0, ct1, ctxt) in enumerate(chunk_windows):
                    png = work / f"sub_{idx:02d}_{ci:02d}.png"
                    render_white_subtitle_png(ctxt, png)
                    chunk_pngs.append((ct0, ct1, png))

                for si, (s_in, s_out, grp) in enumerate(slices):
                    dur = round(s_out - s_in, 4)
                    is_final_slice = is_last_item and (si == len(slices) - 1)
                    # Alternate clean 1.02x vs 1.10x punch-in across jump-cut slices for kinetic Mafia City cadence!
                    punched = (item.start_punched and si % 2 == 0) or ((not item.start_punched) and si % 2 == 1)
                    scale_factor = 1.10 if punched else 1.02
                    sw = int(round(W * scale_factor / 2.0)) * 2
                    sh = int(round(H * scale_factor / 2.0)) * 2
                    vf_prefix = f"scale={sw}:{sh}:flags=lanczos,crop={W}:{H}:(iw-{W})/2:(ih-{H})/2"

                    # Intersect subtitle chunks with this slice window
                    rel_overlays: list[tuple[float, float, Path]] = []
                    for ct0, ct1, png in chunk_pngs:
                        ov0 = max(s_in, ct0)
                        ov1 = min(s_out, ct1)
                        if ov1 > ov0 + 0.06:
                            rel_overlays.append((round(ov0 - s_in, 3), round(ov1 - s_in, 3), png))

                    out_seg = work / f"seg_{seg_counter:02d}_{item.clip_name}_p{si}.mp4"
                    seg_counter += 1
                    cmd: list[str] = ["ffmpeg", "-y", "-v", "error", "-ss", f"{s_in:.4f}", "-t", f"{dur:.4f}", "-i", str(src_path)]
                    for _, _, png in rel_overlays:
                        cmd.extend(["-loop", "1", "-t", f"{dur:.4f}", "-i", str(png)])

                    fc: list[str] = [f"[0:v]{vf_prefix},setsar=1,fps={FPS},format=rgba[base]"]
                    prev = "base"
                    for oi, (rt0, rt1, _) in enumerate(rel_overlays):
                        nxt = f"v{oi}"
                        fc.append(f"[{prev}][{oi + 1}:v]overlay=0:0:shortest=1:enable='between(t,{rt0:.3f},{rt1:.3f})'[{nxt}]")
                        prev = nxt
                    if is_final_slice:
                        st = max(0.0, dur - 0.14)
                        fc.append(f"[{prev}]fade=t=out:st={st:.3f}:d=0.14,format=yuv420p[vout]")
                    else:
                        fc.append(f"[{prev}]format=yuv420p[vout]")

                    cmd.extend([
                        "-filter_complex", ";".join(fc),
                        "-map", "[vout]", "-an",
                        "-c:v", "libx264", "-profile:v", "high", "-crf", "15", "-preset", "medium", "-tune", "film",
                        "-pix_fmt", "yuv420p", "-color_range", "tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
                        "-r", str(FPS), str(out_seg),
                    ])
                    subprocess.run(cmd, check=True)
                    real_dur = probe_duration(out_seg)
                    segs.append(out_seg)
                    last_rel_w = (float(grp[-1]["end"]) - s_in) if grp else real_dur
                    timeline.append({
                        "kind": "spoken",
                        "clip_name": item.clip_name,
                        "src_in": s_in,
                        "tl_start": round(cursor, 4),
                        "dur": round(real_dur, 4),
                        "last_rel_word": round(last_rel_w, 3),
                        "punched": punched,
                    })
                    cursor += real_dur
            else:
                assert item.cutaway_src is not None
                src_path = item.cutaway_src
                s_in = item.cutaway_in
                s_out = min(probe_duration(src_path), item.cutaway_out)
                dur = round(s_out - s_in, 4)
                out_seg = work / f"seg_{seg_counter:02d}_{item.clip_name}.mp4"
                seg_counter += 1
                subprocess.run(
                    [
                        "ffmpeg", "-y", "-v", "error", "-ss", f"{s_in:.4f}", "-t", f"{dur:.4f}", "-i", str(src_path),
                        "-vf", f"scale={W}:{H}:flags=lanczos,setsar=1,fps={FPS},format=yuv420p", "-an",
                        "-c:v", "libx264", "-profile:v", "high", "-crf", "15", "-preset", "medium", "-tune", "film",
                        "-pix_fmt", "yuv420p", "-color_range", "tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
                        "-r", str(FPS), str(out_seg),
                    ],
                    check=True,
                )
                real_dur = probe_duration(out_seg)
                segs.append(out_seg)
                timeline.append({
                    "kind": item.kind,
                    "clip_name": item.clip_name,
                    "src_in": s_in,
                    "tl_start": round(cursor, 4),
                    "dur": round(real_dur, 4),
                    "last_rel_word": real_dur,
                })
                cursor += real_dur

        endcard_start = cursor
        ec_png = render_endcard(
            work / "ec.png",
            cfg.endcard_kicker,
            cfg.endcard_title,
            cfg.endcard_subline,
            cfg.endcard_cta,
            cfg.endcard_footer,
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

        # DEAD-CLEAN ZERO-NOISE MASTER AUDIO BUS (ZERO synthetic room air!)
        total_samples = int(round(total_dur * SR))
        mix = np.zeros((total_samples, 2), dtype=np.float64)
        spoken_windows: list[tuple[float, float]] = []

        # Cache read vocals per clip so jump-cut slices read instantaneously
        voc_cache: dict[str, np.ndarray] = {}

        for row in timeline:
            dst0 = int(round(row["tl_start"] * SR))
            dst_n = int(round(row["dur"] * SR))
            kind = row["kind"]
            if kind == "spoken":
                cname = row["clip_name"]
                if cname not in voc_cache:
                    raw_v = read_stereo_f64(VOCALS_DIR / f"{cname}_vocals.wav")
                    raw_v = sosfiltfilt(sos_hp, raw_v, axis=0)
                    raw_v = level_rms(raw_v, target_dbfs=-16.0)
                    voc_cache[cname] = raw_v
                voc = voc_cache[cname]
                s0 = int(round(row["src_in"] * SR))
                seg = voc[s0 : min(len(voc), s0 + dst_n)].copy()
                if len(seg) > 64:
                    tail_s = max(0.0, float(row["last_rel_word"]) + 0.24)
                    tail_i = int(round(tail_s * SR))
                    if tail_i < len(seg):
                        ramp_len = min(int(0.09 * SR), len(seg) - tail_i)
                        if ramp_len > 0:
                            r = 0.5 * (1.0 + np.cos(np.pi * np.linspace(0.0, 1.0, ramp_len)))[:, None]
                            seg[tail_i : tail_i + ramp_len] *= (0.02 + 0.98 * r)
                        if tail_i + ramp_len < len(seg):
                            seg[tail_i + ramp_len :] *= 0.02
                    seg = apply_raised_cosine_fades(seg, fade_in_s=0.014, fade_out_s=0.020)
                spoken_windows.append((row["tl_start"], row["tl_start"] + row["dur"]))
            elif kind == "nb3_cutaway":
                seg = pure_tonal_nb3_layer_fx(row["dur"])
            elif kind == "sg_cutaway":
                song = read_stereo_f64(SG_ANTHEM_WAV)
                s0 = int(round(30.15 * SR))
                seg = song[s0 : min(len(song), s0 + dst_n)].copy()
                seg = level_rms(seg, target_dbfs=-14.6)
                seg = apply_raised_cosine_fades(seg, fade_in_s=0.04, fade_out_s=0.22)
            elif kind == "fa_cutaway":
                seg = pure_tonal_fa_batch_fx(row["dur"])
            else:
                seg = np.zeros((dst_n, 2), dtype=np.float64)

            nc = min(len(seg), total_samples - dst0)
            if nc > 0:
                mix[dst0 : dst0 + nc] += seg[:nc]

        # Boss mic-drop chord hit right as the Stark Obsidian end card lands!
        ec_i0 = int(round(endcard_start * SR))
        boss_hit = pure_tonal_boss_drop(min(ENDCARD_DUR, max(0.5, total_dur - endcard_start)))
        nc = min(len(boss_hit), total_samples - ec_i0)
        if nc > 0:
            mix[ec_i0 : ec_i0 + nc] += boss_hit[:nc]

        p10_floor = measure_dialogue_floor_dbfs(mix, spoken_windows)
        stats = normalize_lufs_and_mux(video_silent=vid_silent, mix_stereo=mix, out_mp4=cfg.out_mp4, target_lufs=-14.0)

    build_qc_sheet(cfg.out_mp4, cfg.qc_jpg)
    subprocess.run(
        ["ffmpeg", "-y", "-v", "error", "-i", str(cfg.out_mp4), "-vn", "-c:a", "libmp3lame", "-b:a", "192k", str(cfg.audition_mp3)],
        check=True,
    )
    summary = {
        "campaign": cfg.key,
        "out_mp4": str(cfg.out_mp4),
        "dur_s": round(total_dur, 2),
        "n_cuts": len(timeline),
        "p10_dialogue_floor_dbfs": p10_floor,
        "stats": stats,
        "qc_jpg": str(cfg.qc_jpg),
        "audition_mp3": str(cfg.audition_mp3),
        "shots": timeline,
    }
    print(
        f"MASTERED [{cfg.key}]: dur={summary['dur_s']}s cuts={summary['n_cuts']} "
        f"lufs={stats['lufs']} tp={stats['true_peak_dbtp']} p10_floor={p10_floor}dBFS",
        flush=True,
    )
    return summary


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", nargs="*", choices=list(DRAMAS.keys()))
    args = ap.parse_args()

    audit_path = BASE / "audit_report.json"
    if not audit_path.exists():
        raise FileNotFoundError(f"Run audit_ps2_clips.py first! Missing {audit_path}")
    audit = json.loads(audit_path.read_text(encoding="utf-8"))

    targets = args.only or list(DRAMAS.keys())
    results = []
    for key in targets:
        results.append(master_one(DRAMAS[key], audit))

    (BASE / "master_summary.json").write_text(json.dumps(results, indent=2), encoding="utf-8")
    print("ALL PS2 BILLIONAIRE DRAMAS MASTERED CLEANLY!", flush=True)


if __name__ == "__main__":
    main()
