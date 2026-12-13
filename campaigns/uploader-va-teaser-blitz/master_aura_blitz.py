"""Uploader VA Teaser Blitz — Chinese Music Aura-Farm Mastering Suite.

Masters 4 final MP4s synced to `music_vault/tracks/aura_meme_drop_bed.wav` (exact drop @ 2.125s):
  - Video 3: `03_hook_rope_chinese_aura_9x16.mp4` (Rope Swing crack+splash -> Chinese bass drop -> 9 fresh Mascot cuts)
  - Video 4: `04_hook_donkey_chinese_aura_9x16.mp4` (Donkey Bridge collapse+splash -> Chinese bass drop -> 9 fresh Mascot cuts)
  - Video 5: `05_mascot_cinema_aura_vol2_4x3.mp4` (Mascot spoken opener Vol. 2 -> Chinese bass drop -> 9 fresh Mascot cuts)
  - Video 5b: `05b_mascot_cinema_aura_vol2_9x16.mp4` (Vertical 9:16 companion cut of Mascot Aura Vol. 2)

Mechanical rules:
  - 9 distinct fresh Mascot clips (`mb02..mb10`) per edit: ZERO repeated B-roll inside any cut!
  - Neural Demucs `htdemucs` vocal isolation on `mb01_opener_tonight` + Whisper word-level trim.
  - Exact raw untouched Chinese aura-farm drop (`aura_meme_drop_bed.wav` from 2.125s, leveled cleanly to -11.5 dBFS RMS).
  - Clean Gallery-White SCS Teaser End Card (`2.40s`, subtle zoom creep, zero trailing periods, `Dropping tonight`).
  - Normalized to `-14.0 LUFS` with `t0_15ms_peak: 0.0` (zero boundary pops).
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any

import cv2
import numpy as np
import soundfile as sf
import torch
from faster_whisper import WhisperModel
from PIL import Image, ImageDraw, ImageFont

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(REPO_ROOT))
sys.path.insert(0, str(REPO_ROOT / "tools"))

import viral_master_lib as vml  # noqa: E402

SR = vml.SR
FPS = 30
CAMP_DIR = Path(__file__).resolve().parent
CLIPS_DIR = CAMP_DIR / "clips_mascot"
VOC_DIR = CAMP_DIR / "clips_mascot_vocals"
HOOKS_DIR = CAMP_DIR / "hooks"
OUT_DIR = CAMP_DIR / "out"
QA_DIR = CAMP_DIR / "qa"
AURA_BED = REPO_ROOT / "music_vault" / "tracks" / "aura_meme_drop_bed.wav"
BED_DROP_S = 2.125

# Exact measured beat-locked cadence from Chinese Aura-Farm drop (9 distinct cuts = 15.208s total drop montage!)
DROP_DURATIONS = [
    1.500,  # cut 1: 0.000 -> 1.500
    2.125,  # cut 2: 1.500 -> 3.625
    1.750,  # cut 3: 3.625 -> 5.375
    1.208,  # cut 4: 5.375 -> 6.583
    1.625,  # cut 5: 6.583 -> 8.208
    1.084,  # cut 6: 8.208 -> 9.292
    1.416,  # cut 7: 9.292 -> 10.708
    2.042,  # cut 8: 10.708 -> 12.750
    2.458,  # cut 9: 12.750 -> 15.208
]

# 9 distinct fresh clips per cut (zero repeats, exact action peaks — mb05 enters on mouse click, mb10 enters with both hands holding sign!)
SEQ_MASCOT_V2 = [
    ("mb08_supersonic_climb", 2.2),
    ("mb04_jet_runway_mouse", 4.5),
    ("mb02_yacht_shred_9222", 3.0),
    ("mb07_coastal_hypercar_tunnel", 2.6),
    ("mb06_lobby_overhead_press", 2.8),
    ("mb03_heli_alpine_vault", 4.0),
    ("mb05_mini_pc_wall_click", 5.55),
    ("mb09_vault_port_closed", 4.65),
    ("mb10_balcony_dropping_tonight", 4.40),
]

SEQ_ROPE_AURA = [
    ("mb08_supersonic_climb", 2.0),
    ("mb02_yacht_shred_9222", 3.0),
    ("mb04_jet_runway_mouse", 4.5),
    ("mb07_coastal_hypercar_tunnel", 2.8),
    ("mb06_lobby_overhead_press", 2.9),
    ("mb05_mini_pc_wall_click", 5.55),
    ("mb03_heli_alpine_vault", 4.0),
    ("mb09_vault_port_closed", 4.65),
    ("mb10_balcony_dropping_tonight", 4.40),
]

SEQ_DONKEY_AURA = [
    ("mb03_heli_alpine_vault", 3.8),
    ("mb05_mini_pc_wall_click", 5.55),
    ("mb07_coastal_hypercar_tunnel", 2.4),
    ("mb02_yacht_shred_9222", 3.0),
    ("mb06_lobby_overhead_press", 2.8),
    ("mb08_supersonic_climb", 2.4),
    ("mb04_jet_runway_mouse", 4.5),
    ("mb09_vault_port_closed", 4.65),
    ("mb10_balcony_dropping_tonight", 4.40),
]

ENDCARD_DUR_S = 1.95


def load_font(size: int, bold: bool = True) -> ImageFont.FreeTypeFont:
    candidates = [
        r"C:\Windows\Fonts\Montserrat-ExtraBold.ttf" if bold else r"C:\Windows\Fonts\Montserrat-SemiBold.ttf",
        r"C:\Windows\Fonts\Montserrat-Bold.ttf",
        r"C:\Windows\Fonts\segoeuib.ttf" if bold else r"C:\Windows\Fonts\segoeui.ttf",
        r"C:\Windows\Fonts\arialbd.ttf" if bold else r"C:\Windows\Fonts\arial.ttf",
    ]
    for c in candidates:
        if Path(c).is_file():
            return ImageFont.truetype(c, size)
    return ImageFont.load_default()


def make_audit_sheet() -> None:
    QA_DIR.mkdir(parents=True, exist_ok=True)
    clips = sorted(CLIPS_DIR.glob("mb*.mp4"))
    rows = []
    tw, th = 320, 180
    font = load_font(18, bold=True)
    for p in clips:
        cap = cv2.VideoCapture(str(p))
        nf = int(cap.get(cv2.CAP_PROP_FRAME_COUNT) or 1)
        row_im = Image.new("RGB", (tw * 3, th + 26), (16, 18, 22))
        draw = ImageDraw.Draw(row_im)
        draw.text((8, 4), p.stem, font=font, fill=(245, 245, 250))
        for idx, frac in enumerate((0.15, 0.50, 0.82)):
            cap.set(cv2.CAP_PROP_POS_FRAMES, int(nf * frac))
            ok, fr = cap.read()
            if ok and fr is not None:
                rgb = cv2.cvtColor(fr, cv2.COLOR_BGR2RGB)
                pil = Image.fromarray(rgb).resize((tw, th), Image.Resampling.LANCZOS)
                row_im.paste(pil, (idx * tw, 26))
        cap.release()
        rows.append(row_im)
    if rows:
        sheet = Image.new("RGB", (tw * 3, sum(r.height for r in rows)), (16, 18, 22))
        y = 0
        for r in rows:
            sheet.paste(r, (0, y))
            y += r.height
        out = QA_DIR / "clips_mascot_audit.jpg"
        sheet.save(out, quality=88)
        print(f"[AuditSheet] Saved {out} ({len(rows)} clips)", flush=True)


def isolate_opener_vocal() -> dict[str, Any]:
    VOC_DIR.mkdir(parents=True, exist_ok=True)
    src = CLIPS_DIR / "mb01_opener_tonight.mp4"
    dst = VOC_DIR / "mb01_opener_tonight.mp4"
    if not dst.is_file():
        from demucs.apply import apply_model
        from demucs.pretrained import get_model

        device = "cuda" if torch.cuda.is_available() else "cpu"
        print(f"[Demucs] Isolating {src.name} on {device}...", flush=True)
        model = get_model("htdemucs").to(device)
        model.eval()
        sr_m = model.samplerate
        voc_idx = model.sources.index("vocals")
        with tempfile.TemporaryDirectory() as td:
            raw = subprocess.check_output(
                ["ffmpeg", "-v", "error", "-i", str(src), "-ac", "2", "-ar", str(sr_m), "-f", "f32le", "-"],
                stderr=subprocess.DEVNULL,
            )
            stereo = np.frombuffer(raw, dtype=np.float32).reshape(-1, 2)
            wav = torch.from_numpy(stereo.T.copy()).unsqueeze(0).to(device)
            ref = wav.mean(dim=1, keepdim=True)
            std = ref.std(dim=-1, keepdim=True) + 1e-8
            wav_norm = (wav - ref.mean(dim=-1, keepdim=True)) / std
            with torch.no_grad():
                sources = apply_model(model, wav_norm, shifts=1, split=True, overlap=0.25, progress=False)
            voc = (sources[0, voc_idx] * std[0] + ref.mean(dim=-1)[0]).cpu().numpy().T
            voc_wav = Path(td) / "opener_voc.wav"
            sf.write(str(voc_wav), np.clip(voc, -0.98, 0.98), sr_m, subtype="PCM_24")
            subprocess.run(
                [
                    "ffmpeg", "-v", "error", "-y",
                    "-i", str(src), "-i", str(voc_wav),
                    "-map", "0:v:0", "-map", "1:a:0",
                    "-c:v", "copy", "-c:a", "aac", "-ar", "48000", "-b:a", "192k",
                    "-shortest", str(dst),
                ],
                check=True,
            )
        print(f"  [OK] Isolated {dst}", flush=True)

    # Whisper word timestamps on isolated opener vocal
    w_model = WhisperModel("base.en", device="cpu", compute_type="int8")
    with tempfile.TemporaryDirectory() as td:
        wav16 = Path(td) / "op.wav"
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(dst), "-ac", "1", "-ar", "16000", str(wav16)], check=True)
        segs, _ = w_model.transcribe(str(wav16), language="en", word_timestamps=True, vad_filter=True)
        words = []
        txt_parts = []
        for s in segs:
            txt_parts.append(s.text.strip())
            for w in s.words or []:
                if (w.word or "").strip():
                    words.append({"w": w.word.strip(), "s": float(w.start), "e": float(w.end)})
    dur = vml.probe_duration(dst)
    info = {
        "file": str(dst),
        "duration_s": dur,
        "text": " ".join(txt_parts).strip(),
        "speech_in_s": words[0]["s"] if words else 0.0,
        "speech_out_s": words[-1]["e"] if words else 3.4,
        "words": words,
    }
    (QA_DIR / "opener_audit.json").write_text(json.dumps(info, indent=2), encoding="utf-8")
    print(f"[Whisper Opener] {info['speech_in_s']:.2f}s..{info['speech_out_s']:.2f}s | {info['text']}", flush=True)
    return info


def render_hook_caption_overlay(text: str, w: int, h: int, out_png: Path) -> None:
    """Clean, high-contrast meme top-banner caption for the cold-open funny hook ONLY (zero trailing period)."""
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(im)
    fnt = load_font(54 if w == 1080 else 58, bold=True)
    words = text.split()
    lines: list[str] = []
    cur = ""
    max_w = int(w * 0.84)
    for wd in words:
        cand = f"{cur} {wd}".strip()
        bb = draw.textbbox((0, 0), cand, font=fnt)
        if bb[2] - bb[0] > max_w and cur:
            lines.append(cur)
            cur = wd
        else:
            cur = cand
    if cur:
        lines.append(cur)

    line_h = 68
    box_h = len(lines) * line_h + 44
    box_w = min(int(w * 0.90), max((draw.textbbox((0, 0), ln, font=fnt)[2] for ln in lines), default=400) + 68)
    bx0 = (w - box_w) // 2
    by0 = int(h * 0.095)
    draw.rounded_rectangle([bx0, by0, bx0 + box_w, by0 + box_h], radius=24, fill=(8, 9, 10, 224), outline=(122, 148, 176, 175), width=2)
    ty = by0 + 22
    for ln in lines:
        bb = draw.textbbox((0, 0), ln, font=fnt)
        tw = bb[2] - bb[0]
        draw.text(((w - tw) // 2, ty), ln, font=fnt, fill=(247, 247, 248, 255))
        ty += line_h
    im.save(out_png)


def render_opener_caption_png(lines: list[str], w: int, h: int, out_png: Path) -> None:
    """Crisp white thick-outlined captions for mute-first X playback during spoken Mascot opener ONLY."""
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(im)
    fnt = load_font(56 if h > w else 58, bold=True)
    y = int(h * (0.76 if h > w else 0.78)) - (len(lines) - 1) * 66
    for ln in lines:
        bb = draw.textbbox((0, 0), ln, font=fnt)
        tw = bb[2] - bb[0]
        x = (w - tw) // 2
        for ox in (-4, -2, 0, 2, 4):
            for oy in (-4, -2, 0, 2, 4):
                if ox != 0 or oy != 0:
                    draw.text((x + ox, y + oy), ln, font=fnt, fill=(8, 9, 10, 255))
        draw.text((x, y), ln, font=fnt, fill=(255, 255, 255, 255))
        y += 68
    im.save(out_png)


def render_animated_endcard(w: int, h: int, dur_s: float, out_mp4: Path, headline1: str, headline2: str, subline: str, pill: str) -> None:
    """Obsidian Dark SCS Teaser End Card (eliminates harsh twilight->white flash-bang on dark-mode X/Reels!)."""
    n_frames = int(round(dur_s * FPS))
    base = Image.new("RGB", (w, h), (8, 9, 10))
    draw = ImageDraw.Draw(base)
    is_tall = h > w
    sc = 1.16 if is_tall else 1.02

    f_kick = load_font(int(24 * sc), bold=True)
    f_big = load_font(int(104 * sc if is_tall else 98 * sc), bold=True)
    f_sub = load_font(int(31 * sc), bold=False)
    f_pill = load_font(int(27 * sc), bold=True)

    cy = h // 2 - int(24 * sc)
    ic_sz = int(108 * sc)
    ic_y = cy - int(250 * sc)
    draw.rounded_rectangle([w // 2 - ic_sz // 2, ic_y, w // 2 + ic_sz // 2, ic_y + ic_sz], radius=26, fill=(18, 20, 24), outline=(122, 148, 176), width=3)
    draw.polygon([(w // 2 - 18, ic_y + ic_sz // 2 - 24), (w // 2 + 26, ic_y + ic_sz // 2), (w // 2 - 18, ic_y + ic_sz // 2 + 24)], fill=(247, 247, 248))

    kick = "ZERO-CDP UPLOADER · HUMAN KINEMATICS"
    kb = draw.textbbox((0, 0), kick, font=f_kick)
    draw.text(((w - (kb[2] - kb[0])) // 2, cy - int(112 * sc)), kick, font=f_kick, fill=(122, 148, 176))

    b1 = draw.textbbox((0, 0), headline1, font=f_big)
    draw.text(((w - (b1[2] - b1[0])) // 2, cy - int(66 * sc)), headline1, font=f_big, fill=(247, 247, 248))
    b2 = draw.textbbox((0, 0), headline2, font=f_big)
    draw.text(((w - (b2[2] - b2[0])) // 2, cy + int(42 * sc)), headline2, font=f_big, fill=(122, 148, 176))

    sb = draw.textbbox((0, 0), subline, font=f_sub)
    draw.text(((w - (sb[2] - sb[0])) // 2, cy + int(172 * sc)), subline, font=f_sub, fill=(166, 172, 180))

    pb = draw.textbbox((0, 0), pill, font=f_pill)
    pw = min(w - 64, (pb[2] - pb[0]) + 72)
    ph = int(78 * sc)
    py = cy + int(242 * sc)
    draw.rounded_rectangle([w // 2 - pw // 2, py, w // 2 + pw // 2, py + ph], radius=999, fill=(18, 24, 21), outline=(118, 190, 138), width=3)
    draw.text(((w - (pb[2] - pb[0])) // 2, py + (ph - (pb[3] - pb[1])) // 2 - 4), pill, font=f_pill, fill=(118, 190, 138))

    arr = np.asarray(base, dtype=np.uint8)
    ff = subprocess.Popen(
        [
            "ffmpeg", "-y", "-v", "error",
            "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}", "-r", str(FPS), "-i", "-",
            "-c:v", "libx264", "-crf", "17", "-preset", "medium", "-pix_fmt", "yuv420p",
            "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv",
            str(out_mp4),
        ],
        stdin=subprocess.PIPE,
    )
    assert ff.stdin is not None
    for fi in range(n_frames):
        z = 1.0 + 0.032 * (fi / max(1, n_frames - 1))
        cw, ch = w / z, h / z
        ox, oy = (w - cw) * 0.5, (h - ch) * 0.5
        mat = np.array([[w / cw, 0.0, -ox * (w / cw)], [0.0, h / ch, -oy * (h / ch)]], dtype=np.float32)
        fr = cv2.warpAffine(arr, mat, (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        ff.stdin.write(fr.tobytes())
    ff.stdin.close()
    if ff.wait() != 0:
        raise RuntimeError(f"Endcard render failed for {out_mp4}")


def build_tight_opener_clip(op_voc: Path, out_mp4: Path, w: int, h: int) -> tuple[Path, np.ndarray, float]:
    """Tighten mid-sentence gap in mb01_opener_tonight with 1.10x punch-in + mute-first burned-in white captions."""
    work = CAMP_DIR / f"_work_opener_{w}x{h}"
    work.mkdir(parents=True, exist_ok=True)
    p1_in, p1_dur = 0.14, 3.48  # "They're still paying 99 bucks a month to get flagged."
    p2_in, p2_dur = 4.62, 2.38  # "Tonight we drop the real one for free."
    s1 = work / "op_part1.mp4"
    s2 = work / "op_part2.mp4"
    c1 = work / "cap1.png"
    c2 = work / "cap2.png"
    render_opener_caption_png(["They're still paying $99/mo", "to get flagged"], w, h, c1)
    render_opener_caption_png(["Tonight we drop the real one", "for free"], w, h, c2)
    vml.render_cropped_segment(op_voc, s1, p1_in, p1_dur, w, h, pan_x=0.0, sub_png=c1)
    # 1.10x punch-in jump-cut + burned-in caption on Sentence 2
    z_w, z_h = int(round(w * 1.10)), int(round(h * 1.10))
    subprocess.run(
        [
            "ffmpeg", "-y", "-v", "error",
            "-ss", f"{p2_in:.4f}", "-t", f"{p2_dur:.4f}", "-i", str(op_voc),
            "-i", str(c2),
            "-filter_complex",
            f"[0:v]fps={FPS},scale={z_w}:{z_h}:force_original_aspect_ratio=increase,crop={w}:{h},setsar=1[bg];[bg][1:v]overlay=0:0[v]",
            "-map", "[v]",
            "-an", "-c:v", "libx264", "-crf", "17", "-preset", "medium", "-pix_fmt", "yuv420p",
            "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv",
            str(s2),
        ],
        check=True,
    )
    vml.concat_video_segments([s1, s2], out_mp4)
    a1 = vml.read_stereo_f64(op_voc, start_s=p1_in, dur_s=p1_dur)
    a2 = vml.read_stereo_f64(op_voc, start_s=p2_in, dur_s=p2_dur)
    a1 = vml.apply_raised_cosine_fades(vml.level_rms(a1, target_dbfs=-15.5), fade_in_s=0.020, fade_out_s=0.022)
    a2 = vml.apply_raised_cosine_fades(vml.level_rms(a2, target_dbfs=-15.5), fade_in_s=0.022, fade_out_s=0.025)
    aud = np.concatenate([a1, a2], axis=0)
    return out_mp4, aud, p1_dur + p2_dur


def render_aura_cut(
    name: str,
    w: int,
    h: int,
    out_mp4: Path,
    hook_video: Path | None,
    hook_in_s: float,
    hook_dur_s: float,
    hook_caption: str | None,
    seq: list[tuple[str, float]],
    headline1: str,
    headline2: str,
    subline: str,
    pill: str,
    prebuilt_hook: tuple[Path, np.ndarray, float] | None = None,
) -> dict[str, Any]:
    work = CAMP_DIR / f"_work_{name}"
    work.mkdir(parents=True, exist_ok=True)
    segs: list[Path] = []

    if prebuilt_hook is not None:
        seg0, hk_aud, hook_dur_s = prebuilt_hook
        segs.append(seg0)
    else:
        assert hook_video is not None
        sub_png: Path | None = None
        if hook_caption:
            sub_png = work / "hook_cap.png"
            render_hook_caption_overlay(hook_caption, w, h, sub_png)
        seg0 = work / "s00_hook.mp4"
        vml.render_cropped_segment(hook_video, seg0, hook_in_s, hook_dur_s, w, h, pan_x=0.0, sub_png=sub_png)
        segs.append(seg0)
        hk_aud = vml.read_stereo_f64(hook_video, start_s=hook_in_s, dur_s=hook_dur_s)
        hk_aud = vml.level_rms(hk_aud, target_dbfs=-15.5)
        hk_aud = vml.apply_raised_cosine_fades(hk_aud, fade_in_s=0.020, fade_out_s=0.025)

    assert len(seq) == len(DROP_DURATIONS), "Sequence must match 9 beat-locked drop cuts"
    for idx, ((cname, pref_in), dur) in enumerate(zip(seq, DROP_DURATIONS), 1):
        src_p = CLIPS_DIR / f"{cname}.mp4"
        if not src_p.is_file():
            raise FileNotFoundError(f"Missing Mascot clip: {src_p}")
        c_dur = vml.probe_duration(src_p)
        in_s = min(max(0.2, pref_in), max(0.0, c_dur - dur - 0.12))
        seg_p = work / f"s{idx:02d}_{cname}.mp4"
        px = 0.28 if (cname == "mb09_vault_port_closed" and h > w) else 0.0
        vml.render_cropped_segment(src_p, seg_p, in_s, dur, w, h, pan_x=px, sub_png=None)
        segs.append(seg_p)

    end_mp4 = work / "s99_endcard.mp4"
    render_animated_endcard(w, h, ENDCARD_DUR_S, end_mp4, headline1, headline2, subline, pill)
    segs.append(end_mp4)

    silent_mp4 = work / f"{name}_silent.mp4"
    vml.concat_video_segments(segs, silent_mp4)
    tot_dur = vml.probe_duration(silent_mp4)
    tot_n = int(round(tot_dur * SR))

    # Exact raw untouched Chinese Aura-Farm bass cannon drop right at hook end!
    bed_raw = vml.read_stereo_f64(AURA_BED)
    drop_idx_bed = int(round(BED_DROP_S * SR))
    drop_idx_out = int(round(hook_dur_s * SR))
    mix = np.zeros((tot_n, 2), dtype=np.float64)

    post_bed = bed_raw[drop_idx_bed:]
    post_bed = vml.level_rms(post_bed, target_dbfs=-11.5)
    need = tot_n - drop_idx_out
    # Smoothly extend the final low-bass tail if endcard exceeds bed length by ~0.7s (zero dead silence on CTA!)
    if len(post_bed) < need and len(post_bed) > SR:
        tail_loop = post_bed[-int(0.85 * SR) :].copy()
        xf = int(0.12 * SR)
        t_fade = np.linspace(0.0, 1.0, xf)[:, None]
        ext = post_bed[:-xf]
        bridge = post_bed[-xf:] * (1.0 - t_fade) + tail_loop[:xf] * t_fade
        post_bed = np.concatenate([ext, bridge, tail_loop[xf:]], axis=0)
    avail = min(len(post_bed), need)
    if avail > 0:
        mix[drop_idx_out : drop_idx_out + avail] = vml.apply_raised_cosine_fades(
            post_bed[:avail], fade_in_s=0.008, fade_out_s=0.550
        )

    n_h = min(len(hk_aud), drop_idx_out)
    mix[:n_h] = hk_aud[:n_h]

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    metrics = vml.normalize_lufs_and_mux(silent_mp4, mix, out_mp4, target_lufs=-14.0)
    print(f"[MASTER {name} OK] {json.dumps(metrics)}", flush=True)
    return metrics


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--audit-only", action="store_true")
    args = ap.parse_args()

    make_audit_sheet()
    op_info = isolate_opener_vocal()
    if args.audit_only:
        return

    # 1. Video 3: Rope Swing (tightened 4.18s crack -> splash!) -> Chinese Aura-Farm Bass Drop + 9 Fresh Mascot Cuts (9:16)
    render_aura_cut(
        name="03_hook_rope_aura",
        w=1080,
        h=1920,
        out_mp4=OUT_DIR / "03_hook_rope_chinese_aura_9x16.mp4",
        hook_video=HOOKS_DIR / "rope_swing.mp4",
        hook_in_s=5.40,
        hook_dur_s=4.18,  # enters RIGHT on loud branch CRACK -> scream -> 9.58s muddy splash!
        hook_caption="Your $99/mo bot trying to upload 1 video",
        seq=SEQ_ROPE_AURA,
        headline1="Free Public",
        headline2="Drop",
        subline="Real OS mouse · Port 9222 closed · $0",
        pill="Dropping tonight · schreinercontentsystems.com",
    )

    # 2. Video 4: Donkey Bridge (tightened 3.85s snap -> collapse splash!) -> Chinese Aura-Farm Bass Drop + 9 Fresh Mascot Cuts (9:16)
    render_aura_cut(
        name="04_hook_donkey_aura",
        w=1080,
        h=1920,
        out_mp4=OUT_DIR / "04_hook_donkey_chinese_aura_9x16.mp4",
        hook_video=HOOKS_DIR / "donkey_bridge.mp4",
        hook_in_s=5.45,
        hook_dur_s=3.85,  # enters right before plank SNAP -> collapse -> 9.30s muddy splash!
        hook_caption="Average YouTube uploader with port 9222 open",
        seq=SEQ_DONKEY_AURA,
        headline1="Zero CDP",
        headline2="Real Hands",
        subline="Uploader VA + ChannelVault Beta · $0 Free",
        pill="Dropping tonight · schreinercontentsystems.com",
    )

    # 3. Video 5 + 5b: Official Sequel to 03_teaser_cinema_aura (4:3 Cinema + 9:16 Vertical!)
    op_voc = VOC_DIR / "mb01_opener_tonight.mp4"

    for suffix, w, h, fname in [
        ("4x3", 1440, 1080, "05_mascot_cinema_aura_vol2_4x3.mp4"),
        ("9x16", 1080, 1920, "05b_mascot_cinema_aura_vol2_9x16.mp4"),
    ]:
        pb = build_tight_opener_clip(op_voc, CAMP_DIR / f"_work_opener_{w}x{h}" / "opener_tight.mp4", w, h)
        render_aura_cut(
            name=f"05_mascot_v2_{suffix}",
            w=w,
            h=h,
            out_mp4=OUT_DIR / fname,
            hook_video=None,
            hook_in_s=0.0,
            hook_dur_s=pb[2],
            hook_caption=None,
            seq=SEQ_MASCOT_V2,
            headline1="Free Public",
            headline2="Drop",
            subline="Real OS mouse · 94/100 human parity · $0",
            pill="Dropping tonight · schreinercontentsystems.com",
            prebuilt_hook=pb,
        )


if __name__ == "__main__":
    main()
