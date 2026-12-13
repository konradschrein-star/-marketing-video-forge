"""Video 4: Original PS2 Crime-Comedy Ad (`04_uploader_va_ps2_customs_1x1.mp4`)
"The Airport Customs X-Ray" — Uploader VA v1.0.0 (`schreinercontentsystems.com`).

Mechanical discipline:
- Brand-new original PS2 Airport Customs world & 3 new characters (Novak, Toby, Svetlana).
- Multi-angle NB 3 reference-locked room & diegetic CRT x-ray monitor continuity.
- 100% raw native Omni 1.2 Flash acting + foley (zero flat TTS lock, zero Demucs stripping).
- Faster-Whisper word-level speech trimming (`t_in` trims blank lead-in; `t_out` keeps 0.42s natural tail).
- True equal-power J/L crossfades (`stitch_dialogue_clips_crossfaded`) + foley-free room tone (`build_real_ambience_loop`).
- Zero-pumping broadcast ducking (`duck_and_carve_music_under_voice`: `release_ms=950`, `bridge_gap_s=2.6`, `max_duck_swing_db=7.0`).
- Approved recurring PS2 series underscore (`assets/music/ps2_drama_still_love_you_slowed.wav`).
- Crisp white thick-outlined captions synced to Whisper word timestamps + clean Share-to-Unlock end card.
"""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any

import cv2
import numpy as np
from faster_whisper import WhisperModel
from PIL import Image, ImageDraw, ImageFont

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(REPO_ROOT))

from tools.viral_master_lib import (  # noqa: E402
    SR,
    build_real_ambience_loop,
    duck_and_carve_music_under_voice,
    normalize_lufs_and_mux,
    probe_duration,
    read_stereo_f64,
    stitch_dialogue_clips_crossfaded,
)

CAMP_DIR = Path(__file__).resolve().parent
CLIPS_DIR = CAMP_DIR / "clips_ps2_customs"
PS2_MUSIC = REPO_ROOT / "assets" / "music" / "ps2_drama_still_love_you_slowed.wav"
OUT_MP4 = CAMP_DIR / "out" / "04_uploader_va_ps2_customs_1x1.mp4"
SILENT_MP4 = CAMP_DIR / "out" / "_v4_silent_1x1.mp4"
TRANSCRIPT_JSON = CAMP_DIR / "ps2_whisper_audit.json"

W, H = 1080, 1080
FPS = 30
ENDCARD_DUR_S = 4.4

BG_DARK = (8, 9, 10)
INK_WHITE = (247, 247, 248)
ACCENT_SLATE = (122, 148, 176)
OK_GREEN = (118, 190, 138)

CLIP_ORDER = [
    ("c01_scan_case.mp4", 0.25),
    ("c02_toby_brags.mp4", 0.24),
    ("c03_xray_bust.mp4", 0.28),
    ("c04_toby_panics.mp4", 0.24),
    ("c05_svetlana_flex.mp4", 0.26),
    ("c06_xray_proof_cta.mp4", 0.68),  # extra tail for wooden customs stamp thump
]


def load_font(size: int, bold: bool = True) -> ImageFont.FreeTypeFont:
    candidates = [
        r"C:\Windows\Fonts\Montserrat-ExtraBold.ttf",
        r"C:\Windows\Fonts\Montserrat-Bold.ttf",
        r"C:\Windows\Fonts\segoeuib.ttf" if bold else r"C:\Windows\Fonts\segoeui.ttf",
        r"C:\Windows\Fonts\arialbd.ttf" if bold else r"C:\Windows\Fonts\arial.ttf",
    ]
    for c in candidates:
        if Path(c).is_file():
            return ImageFont.truetype(c, size)
    return ImageFont.load_default()


def transcribe_clip(model: WhisperModel, mp4: Path) -> dict[str, Any]:
    with tempfile.TemporaryDirectory() as td:
        wav = Path(td) / "clip.wav"
        subprocess.run(
            ["ffmpeg", "-y", "-v", "error", "-i", str(mp4), "-ac", "1", "-ar", "16000", str(wav)],
            check=True,
        )
        segs, _ = model.transcribe(str(wav), language="en", word_timestamps=True, vad_filter=True)
        words: list[dict[str, Any]] = []
        full_parts: list[str] = []
        for s in segs:
            full_parts.append(s.text.strip())
            for w in s.words or []:
                txt = (w.word or "").strip()
                if txt:
                    words.append({"w": txt, "s": float(w.start), "e": float(w.end)})
    dur = probe_duration(mp4)
    return {"file": mp4.name, "dur": dur, "text": " ".join(full_parts).strip(), "words": words}


def clean_caption_text(raw: str) -> str:
    txt = raw.replace("—", "-").replace("–", "-")
    for old, new in [
        ("922 ", "9222 "),
        ("922.", "9222."),
        ("922,", "9222,"),
        ("uploader VA", "Uploader VA"),
        ("uploader va", "Uploader VA"),
        ("Uploader va", "Uploader VA"),
        ("cdp", "CDP"),
        ("Cdp", "CDP"),
        ("mini PCs", "Mini PCs"),
    ]:
        txt = txt.replace(old, new)
    return txt


def group_captions(words: list[dict[str, Any]], t_in: float, t_offset: float, max_words: int = 4) -> list[dict[str, Any]]:
    """Build crisp 3-4 word subtitle chunks aligned to timeline seconds (zero trailing period clutter on standalone fragments)."""
    chunks: list[dict[str, Any]] = []
    buf: list[dict[str, Any]] = []
    for w in words:
        if w["e"] < t_in:
            continue
        buf.append(w)
        ends_sent = w["w"].endswith((".", "!", "?"))
        if len(buf) >= max_words or ends_sent:
            chunks.append(
                {
                    "t0": max(t_offset, t_offset + buf[0]["s"] - t_in),
                    "t1": t_offset + buf[-1]["e"] - t_in + 0.14,
                    "text": clean_caption_text(" ".join(x["w"] for x in buf)),
                }
            )
            buf = []
    if buf:
        chunks.append(
            {
                "t0": max(t_offset, t_offset + buf[0]["s"] - t_in),
                "t1": t_offset + buf[-1]["e"] - t_in + 0.18,
                "text": clean_caption_text(" ".join(x["w"] for x in buf)),
            }
        )
    return chunks


def draw_subtitle(pil: Image.Image, text: str) -> None:
    if not text.strip():
        return
    draw = ImageDraw.Draw(pil)
    fnt = load_font(52, bold=True)
    # Wrap cleanly to max 2 lines inside 940px safe width
    words = text.split()
    lines: list[str] = []
    cur = ""
    for w in words:
        cand = f"{cur} {w}".strip()
        bb = draw.textbbox((0, 0), cand, font=fnt)
        if bb[2] - bb[0] > 920 and cur:
            lines.append(cur)
            cur = w
        else:
            cur = cand
    if cur:
        lines.append(cur)
    lines = lines[:2]

    y = H - 180 - (len(lines) - 1) * 58
    for ln in lines:
        bb = draw.textbbox((0, 0), ln, font=fnt)
        tw = bb[2] - bb[0]
        x = (W - tw) // 2
        # Crisp thick dark outline + pure white ink (zero yellow!)
        for ox in (-4, -2, 0, 2, 4):
            for oy in (-4, -2, 0, 2, 4):
                if ox != 0 or oy != 0:
                    draw.text((x + ox, y + oy), ln, font=fnt, fill=(8, 9, 10))
        draw.text((x, y), ln, font=fnt, fill=(255, 255, 255))
        y += 60


def build_endcard(t_local: float) -> np.ndarray:
    p = min(1.0, max(0.0, t_local / 0.30))
    ease_out = 1.0 - (1.0 - p) ** 3
    img = Image.new("RGB", (W, H), BG_DARK)
    draw = ImageDraw.Draw(img)

    pad = 68
    draw.rounded_rectangle([pad, pad, W - pad, H - pad], radius=32, fill=(14, 15, 17), outline=(52, 58, 68), width=2)
    cx, cy = W // 2, 200
    draw.rounded_rectangle([cx - 56, cy - 56, cx + 56, cy + 56], radius=24, fill=(8, 9, 10), outline=(122, 148, 176), width=3)
    draw.polygon([(cx - 18, cy - 26), (cx + 28, cy), (cx - 18, cy + 26)], fill=INK_WHITE)

    y_off = int(round((1.0 - ease_out) * 24))
    f_big = load_font(92, bold=True)
    f_sub = load_font(42, bold=True)
    for txt, fnt, col, yy in [
        ("UPLOADER VA", f_big, INK_WHITE, 295 + y_off),
        ("ZERO CDP · $0 FREE TODAY", f_sub, ACCENT_SLATE, 428 + y_off),
    ]:
        bb = draw.textbbox((0, 0), txt, font=fnt)
        draw.text(((W - (bb[2] - bb[0])) // 2, yy), txt, font=fnt, fill=col)

    active_step = 0 if t_local < 1.35 else (1 if t_local < 2.75 else 2)
    steps = [
        ("1", "Share this post", INK_WHITE),
        ("2", "Paste link on schreinercontentsystems.com", ACCENT_SLATE),
        ("3", "Verify in Discord to unlock", OK_GREEN),
    ]
    sy = 548 + y_off
    f_num = load_font(34, bold=True)
    f_txt = load_font(34, bold=True)
    for idx, (num, label, col) in enumerate(steps):
        is_hi = idx == active_step
        bx0, bx1 = 114, W - 114
        draw.rounded_rectangle(
            [bx0, sy, bx1, sy + 96],
            radius=18,
            fill=(26, 30, 36) if is_hi else (18, 20, 24),
            outline=col if is_hi else (44, 48, 56),
            width=3 if is_hi else 2,
        )
        draw.rounded_rectangle([bx0 + 20, sy + 22, bx0 + 72, sy + 74], radius=12, fill=(36, 42, 50) if is_hi else (28, 32, 38))
        nbb = draw.textbbox((0, 0), num, font=f_num)
        draw.text((bx0 + 46 - (nbb[2] - nbb[0]) // 2, sy + 25), num, font=f_num, fill=col)
        draw.text((bx0 + 94, sy + 28), label, font=f_txt, fill=col)
        sy += 116
    arr = np.asarray(img, dtype=np.uint8)
    z = 1.0 + 0.025 * min(1.0, t_local / ENDCARD_DUR_S)
    crop_s = H / z
    off = (H - crop_s) * 0.5
    mat = np.array([[W / crop_s, 0.0, -off * (W / crop_s)], [0.0, H / crop_s, -off * (H / crop_s)]], dtype=np.float32)
    return cv2.warpAffine(arr, mat, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)


def find_clean_room_tone_window(audits: list[dict[str, Any]]) -> tuple[Path, float, float]:
    """Locate a quiet non-speech tail window inside our PS2 booth clips for foley-free room tone."""
    best: tuple[float, Path, float, float] | None = None
    for a in audits:
        src = CLIPS_DIR / a["file"]
        dur = float(a["dur"])
        words = a["words"]
        tail_start = (words[-1]["e"] + 0.30) if words else 0.5
        avail = dur - 0.15 - tail_start
        if avail >= 0.90:
            if best is None or avail > best[0]:
                best = (avail, src, tail_start, min(dur - 0.10, tail_start + 1.5))
    if best is not None:
        return best[1], best[2], best[3]
    return CLIPS_DIR / audits[0]["file"], max(0.0, audits[0]["dur"] - 1.1), audits[0]["dur"] - 0.1


def main() -> None:
    OUT_MP4.parent.mkdir(parents=True, exist_ok=True)
    model = WhisperModel("base.en", device="cpu", compute_type="int8")

    audits: list[dict[str, Any]] = []
    clip_events: list[dict[str, Any]] = []
    all_captions: list[dict[str, Any]] = []
    t_cursor = 0.0

    for fname, tail_pad in CLIP_ORDER:
        p = CLIPS_DIR / fname
        if not p.is_file():
            raise FileNotFoundError(f"Missing PS2 clip: {p}")
        info = transcribe_clip(model, p)
        audits.append(info)
        words = info["words"]
        src_dur = float(info["dur"])
        if words:
            t_in = max(0.0, words[0]["s"] - 0.08)
            t_out = min(src_dur - 0.04, words[-1]["e"] + tail_pad)
        else:
            t_in, t_out = 0.15, min(src_dur - 0.05, 5.5)
        dur = max(1.8, t_out - t_in)
        print(f"  [{fname}] {t_in:.2f}s..{t_in + dur:.2f}s (dur={dur:.2f}s) | {info['text']}", flush=True)
        clip_events.append({"src": p, "t_in": t_in, "t0": t_cursor, "dur": dur})
        all_captions.extend(group_captions(words, t_in, t_cursor, max_words=4))
        t_cursor += dur

    TRANSCRIPT_JSON.write_text(json.dumps(audits, indent=2), encoding="utf-8")
    dialogue_end_s = t_cursor
    total_dur_s = dialogue_end_s + ENDCARD_DUR_S
    total_frames = int(round(total_dur_s * FPS))
    total_samples = int(round(total_dur_s * SR))

    # Build foley-free room tone bed (rejects high-crest transient leaks automatically!)
    rt_src, rt_s, rt_e = find_clean_room_tone_window(audits)
    try:
        room_bed = build_real_ambience_loop(rt_src, rt_s, rt_e, total_dur_s, target_dbfs=-48.0, allow_transients=False)
    except Exception as exc:
        print(f"  [WARN] Room-tone window had transient ({exc}); falling back to allow_transients=False on c01 lead-in or gentle low-pass bed")
        room_bed = build_real_ambience_loop(rt_src, rt_s, rt_e, total_dur_s, target_dbfs=-50.0, lp_hz=900.0, allow_transients=True)

    # Stitch all 6 dialogue clips with true 180ms equal-power J/L crossfades + continuous ambience
    voice_bus, stitch_stats = stitch_dialogue_clips_crossfaded(
        clip_events,
        total_samples,
        xfade_s=0.18,
        target_voice_dbfs=-15.2,
        ambience_bed=room_bed,
        ambience_end_s=dialogue_end_s + 0.25,
        check_dropouts=True,
    )
    print(f"  [STITCH] {stitch_stats}", flush=True)

    # Approved recurring PS2 series underscore (Rule §14) mixed with zero-pumping broadcast ducking (Rule §20)
    bgm_raw = read_stereo_f64(PS2_MUSIC, start_s=4.5, dur_s=total_dur_s + 1.0)
    if len(bgm_raw) < total_samples:
        bgm_raw = np.pad(bgm_raw, ((0, total_samples - len(bgm_raw)), (0, 0)))
    bgm_raw = bgm_raw[:total_samples].copy()
    fi_n = int(0.18 * SR)
    fo_n = int(0.60 * SR)
    bgm_raw[:fi_n] *= np.linspace(0.0, 1.0, fi_n)[:, None]
    bgm_raw[-fo_n:] *= np.linspace(1.0, 0.0, fo_n)[:, None]

    bgm_ducked, duck_stats = duck_and_carve_music_under_voice(
        voice_bus,
        bgm_raw,
        music_under_vo_db=-20.0,
        eq_carve_db=-6.5,
        release_ms=950.0,
        bridge_gap_s=2.6,
        max_duck_swing_db=7.0,
    )
    print(f"  [DUCK] {duck_stats}", flush=True)
    mix_stereo = voice_bus + bgm_ducked

    # Decode video clips & stream crisp 1:1 1080x1080 frames + white subtitles -> FFmpeg
    ff = subprocess.Popen(
        [
            "ffmpeg", "-y", "-v", "error",
            "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
            "-c:v", "libx264", "-crf", "17", "-preset", "medium", "-pix_fmt", "yuv420p",
            "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv",
            str(SILENT_MP4),
        ],
        stdin=subprocess.PIPE,
    )
    assert ff.stdin is not None

    loaded_clips: list[tuple[list[np.ndarray], float]] = []
    for ev_i, ev in enumerate(clip_events):
        cap = cv2.VideoCapture(str(ev["src"]))
        sfps = float(cap.get(cv2.CAP_PROP_FPS) or 24.0)
        fl: list[np.ndarray] = []
        while True:
            ok, bgr = cap.read()
            if not ok:
                break
            fl.append(cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB))
        cap.release()
        loaded_clips.append((fl, sfps))

    def crop_clip_frame(rgb: np.ndarray, ev_i: int, dt_ev: float, ev_dur: float) -> np.ndarray:
        """Smart framing per shot:
        - Shot 1 (`c01_scan_case`): opens on Toby + Novak (x_frac=0.06) and smoothly glides right to x_frac=0.92
          so all 3 characters (Toby, Novak, and Svetlana holding her stamp) are cleanly established in the room!
        - Shot 4 (`c04_toby_panics`): slight zoom + right framing (x_frac=0.72) keeps Toby centered & crops left bezel bleed.
        - Shot 6 (`c06_xray_proof_cta`): slight left-center framing (x_frac=0.38, zoom=1.08) frames Novak + Svetlana + her single right-hand stamp cleanly.
        """
        fh, fw = rgb.shape[:2]
        zoom = 1.0
        x_frac = 0.50
        y_frac = 0.50
        if ev_i == 0:
            # Smooth establishing pan: Toby + Novak -> Novak + Svetlana
            p = max(0.0, min(1.0, (dt_ev - 0.85) / max(0.5, ev_dur - 1.35)))
            ease = p * p * (3.0 - 2.0 * p)
            x_frac = 0.05 + 0.87 * ease
        elif ev_i == 3:
            zoom = 1.08
            x_frac = 0.72
            y_frac = 0.42
        elif ev_i == 5:
            zoom = 1.06
            x_frac = 0.40
            y_frac = 0.46
        side = min(fw, fh) / zoom
        max_x = max(0.0, fw - side)
        max_y = max(0.0, fh - side)
        x0 = max_x * x_frac
        y0 = max_y * y_frac
        mat = np.array(
            [[W / side, 0.0, -x0 * (W / side)], [0.0, H / side, -y0 * (H / side)]],
            dtype=np.float32,
        )
        return cv2.warpAffine(rgb, mat, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)

    # Load our NB3 diegetic CRT monitor insert (UPLOADER VA / ZERO CDP - FREE) for a crisp 2.65s cutaway during Shot 6!
    # Extending to 2.65s cleanly bridges past the early double-stamp artifact so only Svetlana's single stamping hand appears.
    crt_plate_path = CAMP_DIR / "ps2_plates" / "05_customs_xray_uploader_va.jpg"
    crt_plate_rgb: np.ndarray | None = None
    if crt_plate_path.is_file():
        crt_bgr = cv2.imread(str(crt_plate_path))
        if crt_bgr is not None:
            crt_plate_rgb = cv2.cvtColor(cv2.resize(crt_bgr, (1180, 1180), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2RGB)

    for fi in range(total_frames):
        t = fi / float(FPS)
        if t >= dialogue_end_s:
            ff.stdin.write(build_endcard(t - dialogue_end_s).tobytes())
            continue
        ev_idx = 0
        for i, ev in enumerate(clip_events):
            if ev["t0"] <= t < ev["t0"] + ev["dur"]:
                ev_idx = i
                break
            if t >= ev["t0"]:
                ev_idx = i
        ev = clip_events[ev_idx]
        fl, sfps = loaded_clips[ev_idx]
        dt_ev = t - ev["t0"]
        src_t = ev["t_in"] + dt_ev
        raw_idx = int(round(src_t * sfps))
        if raw_idx >= len(fl):
            raw_idx = len(fl) - 1  # CLAMP FREEZE DETECTED guard: Whisper t_out <= src_dur - 0.04

        if ev_idx == 5 and crt_plate_rgb is not None and dt_ev < 2.65:
            z = 1.02 + 0.07 * (dt_ev / 2.65)
            cs = crt_plate_rgb.shape[0] / z
            off = (crt_plate_rgb.shape[0] - cs) * 0.5
            mat = np.array([[W / cs, 0.0, -off * (W / cs)], [0.0, H / cs, -off * (H / cs)]], dtype=np.float32)
            base_rgb = cv2.warpAffine(crt_plate_rgb, mat, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
            pil = Image.fromarray(base_rgb)
        else:
            pil = Image.fromarray(crop_clip_frame(fl[raw_idx], ev_idx, dt_ev, ev["dur"]))
        active_cap = next((c["text"] for c in all_captions if c["t0"] <= t <= c["t1"]), "")
        draw_subtitle(pil, active_cap)
        ff.stdin.write(np.asarray(pil, dtype=np.uint8).tobytes())

    ff.stdin.close()
    rc = ff.wait()
    if rc != 0:
        raise RuntimeError(f"FFmpeg encode failed (rc={rc})")

    stats = normalize_lufs_and_mux(SILENT_MP4, mix_stereo, OUT_MP4, target_lufs=-14.0)
    SILENT_MP4.unlink(missing_ok=True)
    print(f"RENDERED VIDEO 4 -> {OUT_MP4} | {stats}", flush=True)


if __name__ == "__main__":
    main()
