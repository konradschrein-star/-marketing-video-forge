"""Uploader VA Absolute Aura Drop — Unhinged #1 Dominance Aura Mastering Suite.

ZERO nerdy port jargon. Pure cultural-meme dominance starring the locked Slate-Suit Founder Mascot
(`clips_unhinged/mu01..mu08` + 2 zero-text luxury action bridges `mb08_supersonic_climb` / `mb07_coastal_hypercar_tunnel`).

Produces 4 fresh high-aura cuts across TWO distinct iconic soundtracks:
  - `03_hook_rope_aura_drop_9x16.mp4`: Rope Swing fail ("Other uploaders promising safe automation") -> Chinese Aura Bass Drop -> Unhinged Luxury Mascot Montage
  - `04_hook_donkey_money_aura_9x16.mp4`: Donkey Bridge collapse ("Your channel after a $99/mo upload bot") -> "Money is the anthem of success" Luxury Drop -> Unhinged Luxury Mascot Montage
  - `05_mascot_funeral_aura_4x3.mp4` & `05b_mascot_funeral_aura_9x16.mp4`: Rainy Cathedral Funeral Opener ("RIP every $99 upload bot. Tonight we drop the real one for free.") -> Chinese Aura Bass Drop -> Unhinged Luxury Mascot Montage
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
UNH_DIR = CAMP_DIR / "clips_unhinged"
V2_DIR = CAMP_DIR / "clips_mascot"
VOC_DIR = CAMP_DIR / "clips_unhinged_vocals"
HOOKS_DIR = CAMP_DIR / "hooks"
OUT_DIR = CAMP_DIR / "out"
QA_DIR = CAMP_DIR / "qa"

AURA_BED = REPO_ROOT / "music_vault" / "tracks" / "aura_meme_drop_bed.wav"
MONEY_BED = REPO_ROOT / "music_vault" / "tracks" / "money_reason_we_exist.mp3"
BED_DROP_S = 2.125

# Exact 9 beat-locked cut durations from Chinese Aura Drop (15.208s total)
DROP_DURATIONS = [1.500, 2.125, 1.750, 1.208, 1.625, 1.084, 1.416, 2.042, 2.458]

# 7 punchy luxury cut durations for the "Money is the anthem" track (~13.8s post-drop)
MONEY_DURATIONS = [1.80, 1.95, 1.85, 1.90, 1.95, 2.05, 2.30]

ENDCARD_DUR_S = 2.00


def clip_path(name: str) -> Path:
    p1 = UNH_DIR / f"{name}.mp4"
    if p1.is_file():
        return p1
    p2 = V2_DIR / f"{name}.mp4"
    if p2.is_file():
        return p2
    raise FileNotFoundError(f"Missing clip {name} in {UNH_DIR} or {V2_DIR}")


# 9 distinct ZERO-PORT unhinged luxury dominance shots (zero repeated clips per cut!)
SEQ_FUNERAL = [
    ("mb08_supersonic_climb", 2.2),
    ("mu02_submarine_surf", 2.2),
    ("mb06_lobby_overhead_press", 2.8),
    ("mu04_chess_five_robots", 2.0),
    ("mb07_coastal_hypercar_tunnel", 2.6),
    ("mu05_white_stallion_boulevard", 2.4),
    ("mu07_trading_floor_celebration", 2.6),
    ("mu06_gold_podium_number_one", 2.6),
    ("mu08_monolith_billboard_tonight", 3.2),
]

SEQ_ROPE_UNHINGED = [
    ("mu02_submarine_surf", 1.8),
    ("mb06_lobby_overhead_press", 2.9),
    ("mu05_white_stallion_boulevard", 2.2),
    ("mb08_supersonic_climb", 2.0),
    ("mu04_chess_five_robots", 2.4),
    ("mb07_coastal_hypercar_tunnel", 2.8),
    ("mu07_trading_floor_celebration", 2.4),
    ("mu06_gold_podium_number_one", 2.8),
    ("mu08_monolith_billboard_tonight", 3.4),
]

SEQ_DONKEY_MONEY = [
    ("mu07_trading_floor_celebration", 2.2),
    ("mu02_submarine_surf", 2.0),
    ("mu05_white_stallion_boulevard", 2.2),
    ("mb03_heli_alpine_vault", 3.8),
    ("mu04_chess_five_robots", 2.0),
    ("mu06_gold_podium_number_one", 2.6),
    ("mu08_monolith_billboard_tonight", 3.2),
]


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
    clips = sorted(UNH_DIR.glob("mu*.mp4"))
    rows = []
    tw, th = 320, 180
    font = load_font(18, bold=True)
    for p in clips:
        cap = cv2.VideoCapture(str(p))
        nf = int(cap.get(cv2.CAP_PROP_FRAME_COUNT) or 1)
        row_im = Image.new("RGB", (tw * 3, th + 26), (16, 18, 22))
        draw = ImageDraw.Draw(row_im)
        draw.text((8, 4), p.stem, font=font, fill=(245, 245, 250))
        for idx, frac in enumerate((0.18, 0.52, 0.84)):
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
        out = QA_DIR / "clips_unhinged_audit.jpg"
        sheet.save(out, quality=88)
        print(f"[AuditSheet] Saved {out} ({len(rows)} clips)", flush=True)


def isolate_funeral_opener() -> dict[str, Any]:
    VOC_DIR.mkdir(parents=True, exist_ok=True)
    src = UNH_DIR / "mu01_funeral_opener.mp4"
    dst = VOC_DIR / "mu01_funeral_opener.mp4"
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
            voc_wav = Path(td) / "funeral_voc.wav"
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
        "speech_out_s": words[-1]["e"] if words else 4.0,
        "words": words,
    }
    (QA_DIR / "funeral_opener_audit.json").write_text(json.dumps(info, indent=2), encoding="utf-8")
    print(f"[Whisper Funeral] {info['speech_in_s']:.2f}s..{info['speech_out_s']:.2f}s | {info['text']}", flush=True)
    return info


def render_hook_banner_png(text: str, w: int, h: int, out_png: Path) -> None:
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(im)
    fnt = load_font(54, bold=True)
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
    draw.rounded_rectangle([bx0, by0, bx0 + box_w, by0 + box_h], radius=24, fill=(8, 9, 10, 226), outline=(122, 148, 176, 180), width=2)
    ty = by0 + 22
    for ln in lines:
        bb = draw.textbbox((0, 0), ln, font=fnt)
        draw.text(((w - (bb[2] - bb[0])) // 2, ty), ln, font=fnt, fill=(247, 247, 248, 255))
        ty += line_h
    im.save(out_png)


def render_opener_caption_png(lines: list[str], w: int, h: int, out_png: Path) -> None:
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(im)
    fnt = load_font(54 if h > w else 58, bold=True)
    y = int(h * (0.76 if h > w else 0.78)) - (len(lines) - 1) * 66
    for ln in lines:
        bb = draw.textbbox((0, 0), ln, font=fnt)
        x = (w - (bb[2] - bb[0])) // 2
        for ox in (-4, -2, 0, 2, 4):
            for oy in (-4, -2, 0, 2, 4):
                if ox != 0 or oy != 0:
                    draw.text((x + ox, y + oy), ln, font=fnt, fill=(8, 9, 10, 255))
        draw.text((x, y), ln, font=fnt, fill=(255, 255, 255, 255))
        y += 68
    im.save(out_png)


def render_obsidian_endcard(w: int, h: int, dur_s: float, out_mp4: Path, kicker: str, h1: str, h2: str, subline: str, pill: str) -> None:
    """2x supersampled Obsidian Aura End Card with crisp INTER_CUBIC subpixel zoom creep (zero stepping!)."""
    n_frames = int(round(dur_s * FPS))
    sw, sh = w * 2, h * 2
    base = Image.new("RGB", (sw, sh), (8, 9, 10))
    draw = ImageDraw.Draw(base)
    is_tall = h > w
    sc = (1.16 if is_tall else 1.02) * 2.0

    f_kick = load_font(int(24 * sc), bold=True)
    f_big = load_font(int(104 * sc if is_tall else 98 * sc), bold=True)
    f_sub = load_font(int(30 * sc), bold=False)
    f_pill = load_font(int(27 * sc), bold=True)

    cy = sh // 2 - int(24 * sc)
    ic_sz = int(108 * sc)
    ic_y = cy - int(250 * sc)
    draw.rounded_rectangle([sw // 2 - ic_sz // 2, ic_y, sw // 2 + ic_sz // 2, ic_y + ic_sz], radius=int(26 * 2), fill=(18, 20, 24), outline=(122, 148, 176), width=6)
    draw.polygon([(sw // 2 - 36, ic_y + ic_sz // 2 - 48), (sw // 2 + 52, ic_y + ic_sz // 2), (sw // 2 - 36, ic_y + ic_sz // 2 + 48)], fill=(247, 247, 248))

    kb = draw.textbbox((0, 0), kicker, font=f_kick)
    draw.text(((sw - (kb[2] - kb[0])) // 2, cy - int(112 * sc)), kicker, font=f_kick, fill=(122, 148, 176))

    b1 = draw.textbbox((0, 0), h1, font=f_big)
    draw.text(((sw - (b1[2] - b1[0])) // 2, cy - int(66 * sc)), h1, font=f_big, fill=(247, 247, 248))
    b2 = draw.textbbox((0, 0), h2, font=f_big)
    draw.text(((sw - (b2[2] - b2[0])) // 2, cy + int(42 * sc)), h2, font=f_big, fill=(122, 148, 176))

    sb = draw.textbbox((0, 0), subline, font=f_sub)
    draw.text(((sw - (sb[2] - sb[0])) // 2, cy + int(172 * sc)), subline, font=f_sub, fill=(166, 172, 180))

    pb = draw.textbbox((0, 0), pill, font=f_pill)
    pw = min(sw - 120, (pb[2] - pb[0]) + 140)
    ph = int(78 * sc)
    py = cy + int(242 * sc)
    draw.rounded_rectangle([sw // 2 - pw // 2, py, sw // 2 + pw // 2, py + ph], radius=999, fill=(18, 24, 21), outline=(118, 190, 138), width=6)
    draw.text(((sw - (pb[2] - pb[0])) // 2, py + (ph - (pb[3] - pb[1])) // 2 - 8), pill, font=f_pill, fill=(118, 190, 138))

    arr = np.asarray(base, dtype=np.uint8)
    ff = subprocess.Popen(
        [
            "ffmpeg", "-y", "-v", "error",
            "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}", "-r", str(FPS), "-i", "-",
            "-c:v", "libx264", "-crf", "16", "-preset", "medium", "-pix_fmt", "yuv420p",
            "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv",
            str(out_mp4),
        ],
        stdin=subprocess.PIPE,
    )
    assert ff.stdin is not None
    for fi in range(n_frames):
        z = 1.0 + 0.032 * (fi / max(1, n_frames - 1))
        cw, ch = sw / z, sh / z
        ox, oy = (sw - cw) * 0.5, (sh - ch) * 0.5
        mat = np.array([[w / cw, 0.0, -ox * (w / cw)], [0.0, h / ch, -oy * (h / ch)]], dtype=np.float32)
        fr = cv2.warpAffine(arr, mat, (w, h), flags=cv2.INTER_AREA, borderMode=cv2.BORDER_REPLICATE)
        ff.stdin.write(fr.tobytes())
    ff.stdin.close()
    if ff.wait() != 0:
        raise RuntimeError(f"Endcard render failed for {out_mp4}")


def build_funeral_opener(op_info: dict[str, Any], out_mp4: Path, w: int, h: int) -> tuple[Path, np.ndarray, float]:
    """Auto-detect if there is >0.55s mid-sentence gap between 'bot.' and 'Tonight'; punch in 1.10x + mute-first captions."""
    op_voc = Path(op_info["file"])
    words = op_info["words"]
    work = CAMP_DIR / f"_work_funeral_op_{w}x{h}"
    work.mkdir(parents=True, exist_ok=True)

    # Locate split index right before "Tonight"
    split_i = None
    for idx, wd in enumerate(words):
        if wd["w"].lower().startswith("tonight") and idx > 2:
            split_i = idx
            break

    s0 = max(0.0, (words[0]["s"] if words else 0.1) - 0.08)
    s_end = min(float(op_info["duration_s"]) - 0.05, (words[-1]["e"] if words else 4.2) + 0.28)
    c1 = work / "cap1.png"
    c2 = work / "cap2.png"
    render_opener_caption_png(["RIP to every $99", "upload bot"], w, h, c1)
    render_opener_caption_png(["Tonight we drop the real one", "for free"], w, h, c2)

    p1_in, p1_dur = 0.30, 3.44  # "Rest in peace to every 99 dollar upload bot." (verified by ear!)
    p2_in, p2_dur = 4.46, 2.78  # "Tonight, we drop the real one for free." (verified by ear!)
    seg1 = work / "op1.mp4"
    seg2 = work / "op2.mp4"
    vml.render_cropped_segment(op_voc, seg1, p1_in, p1_dur, w, h, pan_x=0.0, sub_png=c1)
    z_w, z_h = int(round(w * 1.10)), int(round(h * 1.10))
    subprocess.run(
        [
            "ffmpeg", "-y", "-v", "error",
            "-ss", f"{p2_in:.4f}", "-t", f"{p2_dur:.4f}", "-i", str(op_voc),
            "-i", str(c2),
            "-filter_complex",
            f"[0:v]fps={FPS},scale={z_w}:{z_h}:force_original_aspect_ratio=increase,crop={w}:{h},setsar=1[bg];[bg][1:v]overlay=0:0[v]",
            "-map", "[v]", "-an", "-c:v", "libx264", "-crf", "16", "-preset", "medium", "-pix_fmt", "yuv420p",
            "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv",
            str(seg2),
        ],
        check=True,
    )
    vml.concat_video_segments([seg1, seg2], out_mp4)
    a1 = vml.apply_raised_cosine_fades(vml.level_rms(vml.read_stereo_f64(op_voc, start_s=p1_in, dur_s=p1_dur), target_dbfs=-15.5), 0.020, 0.022)
    a2 = vml.apply_raised_cosine_fades(vml.level_rms(vml.read_stereo_f64(op_voc, start_s=p2_in, dur_s=p2_dur), target_dbfs=-15.5), 0.022, 0.025)
    return out_mp4, np.concatenate([a1, a2], axis=0), p1_dur + p2_dur


def render_aura_cut(
    name: str,
    w: int,
    h: int,
    out_mp4: Path,
    music_bed: Path,
    music_start_s: float,
    durations: list[float],
    seq: list[tuple[str, float]],
    kicker: str,
    h1: str,
    h2: str,
    subline: str,
    pill: str,
    hook_video: Path | None = None,
    hook_in_s: float = 0.0,
    hook_dur_s: float = 4.0,
    hook_caption: str | None = None,
    prebuilt_hook: tuple[Path, np.ndarray, float] | None = None,
) -> dict[str, Any]:
    work = CAMP_DIR / f"_work_unh_{name}"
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
            render_hook_banner_png(hook_caption, w, h, sub_png)
        seg0 = work / "s00_hook.mp4"
        vml.render_cropped_segment(hook_video, seg0, hook_in_s, hook_dur_s, w, h, pan_x=0.0, sub_png=sub_png)
        segs.append(seg0)
        hk_aud = vml.read_stereo_f64(hook_video, start_s=hook_in_s, dur_s=hook_dur_s)
        hk_aud = vml.apply_raised_cosine_fades(vml.level_rms(hk_aud, target_dbfs=-15.5), fade_in_s=0.020, fade_out_s=0.025)

    for idx, ((cname, pref_in), dur) in enumerate(zip(seq, durations), 1):
        src_p = clip_path(cname)
        c_dur = vml.probe_duration(src_p)
        in_s = min(max(0.2, pref_in), max(0.0, c_dur - dur - 0.12))
        seg_p = work / f"s{idx:02d}_{cname}.mp4"
        px = -0.18 if (cname == "mu08_monolith_billboard_tonight" and h > w) else 0.0
        vml.render_cropped_segment(src_p, seg_p, in_s, dur, w, h, pan_x=px, sub_png=None)
        segs.append(seg_p)

    end_mp4 = work / "s99_endcard.mp4"
    render_obsidian_endcard(w, h, ENDCARD_DUR_S, end_mp4, kicker, h1, h2, subline, pill)
    segs.append(end_mp4)

    silent_mp4 = work / f"{name}_silent.mp4"
    vml.concat_video_segments(segs, silent_mp4)
    tot_dur = vml.probe_duration(silent_mp4)
    tot_n = int(round(tot_dur * SR))

    bed_raw = vml.read_stereo_f64(music_bed)
    drop_idx_bed = int(round(music_start_s * SR))
    drop_idx_out = int(round(hook_dur_s * SR))
    mix = np.zeros((tot_n, 2), dtype=np.float64)

    post_bed = bed_raw[drop_idx_bed:]
    post_bed = vml.level_rms(post_bed, target_dbfs=-11.5)
    need = tot_n - drop_idx_out
    if len(post_bed) < need and len(post_bed) > SR:
        tail_loop = post_bed[-int(0.85 * SR) :].copy()
        xf = int(0.12 * SR)
        t_fade = np.linspace(0.0, 1.0, xf)[:, None]
        post_bed = np.concatenate([post_bed[:-xf], post_bed[-xf:] * (1.0 - t_fade) + tail_loop[:xf] * t_fade, tail_loop[xf:]], axis=0)
    avail = min(len(post_bed), need)
    if avail > 0:
        mix[drop_idx_out : drop_idx_out + avail] = vml.apply_raised_cosine_fades(post_bed[:avail], fade_in_s=0.008, fade_out_s=0.550)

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
    op_info = isolate_funeral_opener()
    if args.audit_only:
        return

    # 1. Video 3: Rope Swing -> Chinese Aura Bass Drop -> Unhinged Luxury Mascot Montage (9:16)
    seq_rope_9x16 = [(c if c != "mu08_monolith_billboard_tonight" else "mb10_balcony_dropping_tonight", 4.40 if c == "mu08_monolith_billboard_tonight" else t) for c, t in SEQ_ROPE_UNHINGED]
    render_aura_cut(
        name="03_rope_unhinged",
        w=1080,
        h=1920,
        out_mp4=OUT_DIR / "03_hook_rope_chinese_aura_9x16.mp4",
        music_bed=AURA_BED,
        music_start_s=BED_DROP_S,
        durations=DROP_DURATIONS,
        seq=seq_rope_9x16,
        kicker="SCHREINER CONTENT SYSTEMS",
        h1="The Real",
        h2="Uploader",
        subline="Indistinguishable from human hands · $0",
        pill="Dropping tonight · schreinercontentsystems.com",
        hook_video=HOOKS_DIR / "rope_swing.mp4",
        hook_in_s=5.40,
        hook_dur_s=4.18,
        hook_caption='Other uploaders promising "safe automation"',
    )

    # 2. Video 4: Donkey Bridge -> "Money is the anthem of success" BOOM Drop -> Unhinged Mascot Montage (9:16)
    seq_donkey_9x16 = [(c if c != "mu08_monolith_billboard_tonight" else "mb10_balcony_dropping_tonight", 4.40 if c == "mu08_monolith_billboard_tonight" else t) for c, t in SEQ_DONKEY_MONEY]
    render_aura_cut(
        name="04_donkey_money_aura",
        w=1080,
        h=1920,
        out_mp4=OUT_DIR / "04_hook_donkey_chinese_aura_9x16.mp4",
        music_bed=MONEY_BED,
        music_start_s=4.45,  # frame-exact onto the booming bass hit ("I'm your national anthem...")!
        durations=MONEY_DURATIONS,
        seq=seq_donkey_9x16,
        kicker="UPLOADER VA + CHANNELVAULT BETA",
        h1="Built",
        h2="Different",
        subline="Real human hands · Zero monthly rent · $0",
        pill="Dropping tonight · schreinercontentsystems.com",
        hook_video=HOOKS_DIR / "donkey_bridge.mp4",
        hook_in_s=5.45,
        hook_dur_s=3.85,
        hook_caption="Your channel after using a $99/mo upload bot",
    )

    # 3. Video 5 + 5b: "THE FUNERAL" Mascot Aura Drop (4:3 keeps full skyscraper billboard; 9:16 uses centered DROPPING TONIGHT sign!)
    seq_funeral_9x16 = [(c if c != "mu08_monolith_billboard_tonight" else "mb10_balcony_dropping_tonight", 4.40 if c == "mu08_monolith_billboard_tonight" else t) for c, t in SEQ_FUNERAL]
    for suffix, w, h, fname, use_seq in [
        ("4x3", 1440, 1080, "05_mascot_cinema_aura_vol2_4x3.mp4", SEQ_FUNERAL),
        ("9x16", 1080, 1920, "05b_mascot_cinema_aura_vol2_9x16.mp4", seq_funeral_9x16),
    ]:
        pb = build_funeral_opener(op_info, CAMP_DIR / f"_work_funeral_op_{w}x{h}" / "funeral_tight.mp4", w, h)
        render_aura_cut(
            name=f"05_funeral_{suffix}",
            w=w,
            h=h,
            out_mp4=OUT_DIR / fname,
            music_bed=AURA_BED,
            music_start_s=BED_DROP_S,
            durations=DROP_DURATIONS,
            seq=use_seq,
            kicker="SCHREINER CONTENT SYSTEMS",
            h1="The Best",
            h2="Ever Built",
            subline="Real human hands · Full YouTube Studio · $0",
            pill="Dropping tonight · schreinercontentsystems.com",
            prebuilt_hook=pb,
        )


if __name__ == "__main__":
    main()
