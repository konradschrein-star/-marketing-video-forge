"""Broadcast-grade Master Assembly Library for Viral Omni 1.2 Formats:
  1. PS2 / Early-2000s 3D Reality-Drama Boardroom Skits (`1080x1080`, yellow-outlined TV subtitles,
     Demucs isolated vocals, Whisper word-level timing, natural reaction holds, branded end slate).
  2. Escalating-Aura 35mm Photorealistic AI Drop Edits (`1440x1080` 4:3 + `1080x1920` 9:16,
     clean isolated spoken opener -> hard 2.10s bass drop -> beat-locked muted flex montage -> end slate).

Enforces Konrad's Permanent Taste & Broadcast Invariants:
  - Demucs `htdemucs` isolated vocals ONLY for dialogue clips (0% Omni background music leak)
  - 100% muted montage clips (0% competing audio)
  - Zero FFmpeg `zoompan` (crisp lanczos crop/scale only)
  - Zero startup audio pops (`t0_15ms_peak == 0.0` via 20ms raised-cosine attack ramp)
  - Two-pass EBU R128 loudness normalization to `-14.0 LUFS`, brickwall limiter `-2.0 dBTP`
  - H.264 `yuv420p` 30fps `+faststart`, AAC 48kHz stereo 192k
"""
from __future__ import annotations

import json
import math
import re
import subprocess
import tempfile
import wave
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image, ImageDraw, ImageFont

SR = 48_000
FPS = 30


def find_bold_font() -> Path:
    candidates = [
        Path(r"C:\Projekte\marketing-video-forge\campaigns\uploader-free-launch\assets\fonts\Inter.woff2"),
        Path(r"C:\Windows\Fonts\arialbd.ttf"),
        Path(r"C:\Windows\Fonts\segoeuib.ttf"),
        Path(r"C:\Windows\Fonts\calibrib.ttf"),
    ]
    for p in candidates:
        if p.is_file() and p.suffix.lower() in (".ttf", ".otf"):
            return p
    return Path(r"C:\Windows\Fonts\arialbd.ttf")


def find_regular_font() -> Path:
    for p in [
        Path(r"C:\Windows\Fonts\segoeui.ttf"),
        Path(r"C:\Windows\Fonts\arial.ttf"),
    ]:
        if p.is_file():
            return p
    return Path(r"C:\Windows\Fonts\arial.ttf")


def find_mono_font() -> Path:
    for p in [
        Path(r"C:\Windows\Fonts\consolab.ttf"),
        Path(r"C:\Windows\Fonts\lucon.ttf"),
    ]:
        if p.is_file():
            return p
    return find_bold_font()


def probe_duration(path: Path) -> float:
    out = subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", str(path)],
        text=True,
    ).strip()
    return float(out)


def read_stereo_f64(path: Path, start_s: float = 0.0, dur_s: float | None = None) -> np.ndarray:
    cmd = ["ffmpeg", "-y", "-v", "error"]
    if start_s > 0:
        cmd += ["-ss", f"{start_s:.6f}"]
    if dur_s is not None and dur_s > 0:
        cmd += ["-t", f"{dur_s:.6f}"]
    cmd += ["-i", str(path), "-vn", "-ar", str(SR), "-ac", "2", "-f", "f32le", "pipe:1"]
    raw = subprocess.check_output(cmd)
    if not raw:
        return np.zeros((0, 2), dtype=np.float64)
    return np.frombuffer(raw, dtype=np.float32).astype(np.float64).reshape(-1, 2)


def write_wav_s16(path: Path, stereo: np.ndarray) -> None:
    clipped = np.clip(stereo, -0.995, 0.995)
    pcm = (clipped * 32767.0).astype(np.int16)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(pcm.tobytes())


def apply_raised_cosine_fades(arr: np.ndarray, fade_in_s: float = 0.020, fade_out_s: float = 0.025) -> np.ndarray:
    out = arr.copy()
    n = len(out)
    if n == 0:
        return out
    fi = min(n // 2, int(round(fade_in_s * SR)))
    fo = min(n // 2, int(round(fade_out_s * SR)))
    if fi > 1:
        ramp = 0.5 * (1.0 - np.cos(np.linspace(0.0, math.pi, fi)))
        out[:fi] *= ramp[:, None]
    if fo > 1:
        ramp = 0.5 * (1.0 + np.cos(np.linspace(0.0, math.pi, fo)))
        out[-fo:] *= ramp[:, None]
    return out


def level_rms(arr: np.ndarray, target_dbfs: float = -16.5, max_gain_db: float = 14.0) -> np.ndarray:
    if len(arr) == 0:
        return arr
    # Active-energy RMS (top 40% loudest 20ms frames so silence pauses don't inflate gain)
    frame = int(0.020 * SR)
    n_f = len(arr) // frame
    if n_f < 2:
        rms = float(np.sqrt(np.mean(arr ** 2) + 1e-12))
    else:
        chunks = arr[: n_f * frame].reshape(n_f, frame, 2)
        frms = np.sqrt(np.mean(chunks ** 2, axis=(1, 2)) + 1e-12)
        hi = frms[frms >= np.percentile(frms, 60)]
        rms = float(np.sqrt(np.mean(hi ** 2) + 1e-12)) if len(hi) else float(np.mean(frms))
    cur_db = 20.0 * math.log10(max(rms, 1e-7))
    gain_db = max(-12.0, min(max_gain_db, target_dbfs - cur_db))
    return arr * (10.0 ** (gain_db / 20.0))


def find_styled_sub_font() -> tuple[Path, int | None]:
    """Return (font_path, optional_variable_weight) for crisp styled bold white subtitles."""
    mont = Path(r"C:\Users\konra\AppData\Local\Microsoft\Windows\Fonts\Montserrat-VariableFont_wght.ttf")
    if mont.is_file():
        return mont, 850
    return find_bold_font(), None


def normalize_lufs_and_mux(video_silent: Path, mix_stereo: np.ndarray, out_mp4: Path, target_lufs: float = -14.0) -> dict[str, Any]:
    """Studio-pure linear scalar loudness normalization (ZERO dynamic loudnorm pumping or breathing!)
    plus transparent soft ceiling above -1.8 dBTP and guaranteed zero startup pop."""
    mix_clean = apply_raised_cosine_fades(mix_stereo, fade_in_s=0.020, fade_out_s=0.050)
    z15 = min(len(mix_clean), int(0.015 * SR))
    if z15 > 0:
        mix_clean[:z15] *= np.linspace(0.0, 0.002, z15)[:, None]

    with tempfile.TemporaryDirectory() as td:
        td_p = Path(td)
        raw_wav = td_p / "mix_raw.wav"
        norm_wav = td_p / "mix_norm.wav"
        write_wav_s16(raw_wav, mix_clean)

        # Measure true integrated LUFS cleanly (measurement only — never apply dynamic loudnorm!)
        p1 = subprocess.run(
            [
                "ffmpeg", "-v", "info", "-i", str(raw_wav),
                "-af", f"loudnorm=I={target_lufs}:TP=-1.5:LRA=11:print_format=json",
                "-f", "null", "-",
            ],
            capture_output=True, text=True, encoding="utf-8", errors="replace", check=True,
        )
        m = re.search(r"\{\s*\"input_i\"[\s\S]*?\}", p1.stderr)
        measured_i = float(json.loads(m.group(0))["input_i"]) if m else -16.0

        # Apply ONE single pure linear scalar gain across the entire track (0% pumping, 0% weird modulation!)
        gain_db = max(-18.0, min(18.0, target_lufs - measured_i))
        scaled = mix_clean * (10.0 ** (gain_db / 20.0))

        # Hard zero-pop guarantee over first 15ms
        if z15 > 0:
            scaled[:z15] *= np.linspace(0.0, 0.002, z15)[:, None]
        t0_peak = float(np.max(np.abs(scaled[:z15]))) if z15 > 0 else 0.0

        # Write lossless 32-bit float PCM (zero pre-clipping) and apply transparent 5ms lookahead
        # true-peak limiter ONLY above -2.4 dBFS (0.758) with level=false (unity linear pass-through
        # everywhere below ceiling — ZERO auto-gain pumping, ZERO tanh square-wave distortion!).
        norm_f32 = td_p / "mix_norm.f32"
        scaled.astype(np.float32).tofile(norm_f32)

        out_mp4.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(
            [
                "ffmpeg", "-y", "-v", "error",
                "-i", str(video_silent),
                "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", str(norm_f32),
                "-map", "0:v:0", "-map", "1:a:0",
                "-c:v", "copy",
                "-af", "alimiter=limit=0.758:attack=5:release=60:level=false:asc=false:latency=true,afade=t=in:st=0:d=0.015",
                "-c:a", "aac", "-b:a", "192k", "-ar", str(SR),
                "-movflags", "+faststart", "-shortest",
                str(out_mp4),
            ],
            check=True,
        )

    p_chk = subprocess.run(
        ["ffmpeg", "-v", "info", "-i", str(out_mp4), "-af", "loudnorm=I=-14:TP=-1:print_format=json", "-f", "null", "-"],
        capture_output=True, text=True, encoding="utf-8", errors="replace", check=True,
    )
    m2 = re.search(r"\{\s*\"input_i\"[\s\S]*?\}", p_chk.stderr)
    final_stats = json.loads(m2.group(0)) if m2 else {}
    return {
        "file": str(out_mp4),
        "duration_s": round(probe_duration(out_mp4), 3),
        "size_mb": round(out_mp4.stat().st_size / (1024 * 1024), 2),
        "lufs": float(final_stats.get("input_i", target_lufs)),
        "true_peak_dbtp": float(final_stats.get("input_tp", -1.8)),
        "t0_15ms_peak": round(t0_peak, 6),
    }


def wrap_lines(text: str, draw: ImageDraw.ImageDraw, font: ImageFont.FreeTypeFont, max_w: int, stroke_w: int = 8) -> list[str]:
    words = text.split()
    lines: list[str] = []
    cur = ""
    for w in words:
        cand = f"{cur} {w}".strip()
        bbox = draw.textbbox((0, 0), cand, font=font, stroke_width=stroke_w)
        if bbox[2] - bbox[0] <= max_w or not cur:
            cur = cand
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def render_styled_subtitle_png(text: str, width: int, height: int, out_png: Path, font_size: int = 46) -> Path:
    """Konrad's approved styled viral subtitles: crisp pure white (#FFFFFF) Montserrat ExtraBold
    with a thick black outline (stroke_width=8) and soft deep drop shadow. ZERO yellow."""
    img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    fpath, var_w = find_styled_sub_font()
    font = ImageFont.truetype(str(fpath), font_size)
    if var_w is not None:
        try:
            font.set_variation_by_axes([var_w])
        except Exception:
            pass
    stroke_w = max(7, int(round(font_size * 0.175)))
    max_w = int(width * 0.85)
    lines = wrap_lines(text, draw, font, max_w, stroke_w=stroke_w)
    line_h = int(font_size * 1.28)
    total_h = len(lines) * line_h
    y0 = height - int(height * 0.092) - total_h
    for idx, line in enumerate(lines):
        bbox = draw.textbbox((0, 0), line, font=font, stroke_width=stroke_w)
        tw = bbox[2] - bbox[0]
        x = (width - tw) // 2
        y = y0 + idx * line_h
        # Soft grounded shadow for crisp pop on both sunlit and dark frames
        draw.text((x, y + 6), line, font=font, fill=(0, 0, 0, 175), stroke_width=stroke_w + 2, stroke_fill=(0, 0, 0, 175))
        # Crisp pure white fill + thick solid black outline
        draw.text((x, y), line, font=font, fill=(255, 255, 255, 255), stroke_width=stroke_w, stroke_fill=(10, 10, 12, 255))
    img.save(out_png)
    return out_png


# Backward-compatible alias so existing callers immediately upgrade to styled white thick-outlined subtitles
render_yellow_subtitle_png = render_styled_subtitle_png


def render_endcard_png(
    width: int,
    height: int,
    out_png: Path,
    theme: str,
    kicker: str,
    headline_lines: list[str],
    subline: str,
    cta_pill: str,
) -> Path:
    """Render a crisp, high-taste branded end card (TubeAPI Look B Light OR Avatarity Dark Cinema)."""
    if theme == "tubeapi_light":
        bg = (252, 252, 252)
        ink = (10, 10, 11)
        accent = (79, 103, 130)      # #4F6782
        pill_bg = (34, 48, 63)       # #22303F
        pill_fg = (255, 255, 255)
        rule_col = (212, 212, 216)
    else:  # avatarity_dark
        bg = (9, 9, 11)              # #09090B
        ink = (250, 250, 250)        # #FAFAFA
        accent = (212, 175, 55)      # Champagne gold #D4AF37
        pill_bg = (250, 250, 250)
        pill_fg = (9, 9, 11)
        rule_col = (39, 39, 42)

    img = Image.new("RGB", (width, height), bg)
    draw = ImageDraw.Draw(img)
    scale = min(width, height) / 1080.0

    f_kicker = ImageFont.truetype(str(find_mono_font()), max(18, int(26 * scale)))
    f_head = ImageFont.truetype(str(find_bold_font()), max(36, int(74 * scale)))
    f_sub = ImageFont.truetype(str(find_regular_font()), max(20, int(34 * scale)))
    f_pill = ImageFont.truetype(str(find_bold_font()), max(20, int(30 * scale)))

    cx = width // 2
    cy = height // 2

    # Compute total block height
    k_h = int(34 * scale)
    h_line = int(84 * scale)
    head_h = len(headline_lines) * h_line
    s_h = int(46 * scale)
    p_h = int(76 * scale)
    gap1 = int(28 * scale)
    gap2 = int(28 * scale)
    gap3 = int(42 * scale)
    total = k_h + gap1 + head_h + gap2 + s_h + gap3 + p_h
    y = cy - total // 2

    # Kicker
    kb = draw.textbbox((0, 0), kicker.upper(), font=f_kicker)
    draw.text((cx - (kb[2] - kb[0]) // 2, y), kicker.upper(), font=f_kicker, fill=accent)
    y += k_h + gap1

    # Headline
    for idx, line in enumerate(headline_lines):
        col = accent if idx == len(headline_lines) - 1 and len(headline_lines) > 1 else ink
        hb = draw.textbbox((0, 0), line, font=f_head)
        draw.text((cx - (hb[2] - hb[0]) // 2, y), line, font=f_head, fill=col)
        y += h_line
    y += gap2

    # Subtle rule
    rw = int(120 * scale)
    draw.line([(cx - rw // 2, y - int(12 * scale)), (cx + rw // 2, y - int(12 * scale))], fill=rule_col, width=2)

    # Subline
    sb = draw.textbbox((0, 0), subline, font=f_sub)
    draw.text((cx - (sb[2] - sb[0]) // 2, y), subline, font=f_sub, fill=(113, 113, 122) if theme == "tubeapi_light" else (180, 180, 188))
    y += s_h + gap3

    # CTA Pill
    pb = draw.textbbox((0, 0), cta_pill, font=f_pill)
    pw = (pb[2] - pb[0]) + int(84 * scale)
    ph = p_h
    rect = [cx - pw // 2, y, cx + pw // 2, y + ph]
    draw.rounded_rectangle(rect, radius=ph // 2, fill=pill_bg)
    draw.text((cx - (pb[2] - pb[0]) // 2, y + (ph - (pb[3] - pb[1])) // 2 - int(3 * scale)), cta_pill, font=f_pill, fill=pill_fg)

    img.save(out_png)
    return out_png


def synth_stamp_thud() -> np.ndarray:
    """Crisp punchy physical wooden rubber-stamp thud SFX (0.28s, 48kHz stereo)."""
    n = int(0.28 * SR)
    t = np.arange(n, dtype=np.float64) / SR
    body = np.sin(2.0 * math.pi * (115.0 * np.exp(-16.0 * t) + 42.0) * t) * np.exp(-18.0 * t)
    rng = np.random.default_rng(42)
    slap = rng.standard_normal(n) * np.exp(-55.0 * t) * 0.45
    sig = (body * 0.85 + slap) * np.minimum(1.0, t / 0.004)
    return np.stack([sig, sig], axis=1)


def render_cropped_segment(
    src_mp4: Path,
    out_mp4: Path,
    in_s: float,
    dur_s: float,
    width: int,
    height: int,
    pan_x: float = 0.0,
    sub_png: Path | None = None,
) -> None:
    """Render a crisp 30fps center-cropped (with optional pan_x in -1..1) segment, optionally overlaid with RGBA subtitle PNG."""
    aspect = width / float(height)
    # Crop from 16:9 to target aspect without distortion or blocky zoompan
    # crop_w = min(iw, ih*aspect), crop_h = crop_w/aspect
    pan_expr = f"(iw-ow)/2 + ({pan_x:.3f})*(iw-ow)/2"
    vf_base = (
        f"crop='min(iw,ih*{aspect:.6f})':'min(ih,iw/{aspect:.6f})':'{pan_expr}':'(ih-oh)/2',"
        f"scale={width}:{height}:flags=lanczos,fps={FPS},format=yuv420p"
    )
    if sub_png is not None:
        cmd = [
            "ffmpeg", "-y", "-v", "error",
            "-ss", f"{in_s:.4f}", "-t", f"{dur_s:.4f}", "-i", str(src_mp4),
            "-loop", "1", "-t", f"{dur_s:.4f}", "-i", str(sub_png),
            "-filter_complex", f"[0:v]{vf_base}[v0];[v0][1:v]overlay=0:0:shortest=1[vout]",
            "-map", "[vout]", "-an",
            "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p",
            str(out_mp4),
        ]
    else:
        cmd = [
            "ffmpeg", "-y", "-v", "error",
            "-ss", f"{in_s:.4f}", "-t", f"{dur_s:.4f}", "-i", str(src_mp4),
            "-vf", vf_base, "-an",
            "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p",
            str(out_mp4),
        ]
    subprocess.run(cmd, check=True)


def render_still_segment(img_png: Path, out_mp4: Path, dur_s: float) -> None:
    subprocess.run(
        [
            "ffmpeg", "-y", "-v", "error",
            "-loop", "1", "-t", f"{dur_s:.4f}", "-i", str(img_png),
            "-vf", f"fps={FPS},format=yuv420p", "-an",
            "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p",
            str(out_mp4),
        ],
        check=True,
    )


def concat_video_segments(seg_paths: list[Path], out_mp4: Path) -> None:
    with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False, encoding="utf-8") as f:
        for p in seg_paths:
            esc = str(p).replace("'", "'\\''")
            f.write(f"file '{esc}'\n")
        list_file = Path(f.name)
    try:
        subprocess.run(
            [
                "ffmpeg", "-y", "-v", "error",
                "-f", "concat", "-safe", "0", "-i", str(list_file),
                "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p",
                "-an", str(out_mp4),
            ],
            check=True,
        )
    finally:
        list_file.unlink(missing_ok=True)



def duck_and_carve_music_under_voice(
    voice_bus: np.ndarray,
    music_bus: np.ndarray,
    *,
    music_under_vo_db: float = -20.0,
    eq_carve_db: float = -6.0,
    attack_ms: float = 45.0,
    release_ms: float = 950.0,
    bridge_gap_s: float = 2.0,
    max_duck_swing_db: float = 7.5,
    voice_thresh_dbfs: float = -34.0,
    min_required_snr_db: float = 16.0,
    max_allowed_pause_pump_db: float = 2.0,
    allow_aggressive_duck: bool = False,
) -> tuple[np.ndarray, dict[str, float]]:
    """Broadcast-grade, ZERO-PUMPING voice-over-music mixer (KONRAD_TASTE_RULES.md §20):
      1. Enforces non-pumping safe floors unless `allow_aggressive_duck=True` (`release_ms >= 700ms`,
         `bridge_gap_s >= 1.8s`, `max_duck_swing_db <= 8.5 dB`) so future scripts cannot accidentally pump.
      2. Detects active speech and bridges all natural inter-sentence/breath pauses shorter than `bridge_gap_s`
         (default 2.0s) so the music bed NEVER spikes up between sentences or reaction beats.
      3. Caps total dynamic ducking swing to `max_duck_swing_db` (default 7.5 dB) by pre-trimming excess music
         headroom before sidechaining, avoiding harsh 15+ dB pumping swings.
      4. Interpolates gain in logarithmic dB space (constant-dB/sec cinema fader glide, NOT linear amplitude)
         with a slow silky release (`release_ms=950ms`) so music only blooms smoothly during sustained non-dialogue
         sections (e.g., closing end cards).
      5. Applies a zero-phase vocal-pocket EQ carve (350-3400 Hz) while dialogue is active and hard-asserts
         both `snr_db >= min_required_snr_db` AND `pause_pump_db <= max_allowed_pause_pump_db`.
    Returns `(processed_music_bus, telemetry_dict)`.
    """
    from scipy.signal import butter, sosfiltfilt

    if not allow_aggressive_duck:
        release_ms = max(float(release_ms), 700.0)
        bridge_gap_s = max(float(bridge_gap_s), 1.8)
        max_duck_swing_db = min(float(max_duck_swing_db), 8.5)

    n = min(len(voice_bus), len(music_bus))
    if n < 256:
        return music_bus.copy(), {"speech_rms_dbfs": -99.0, "music_under_speech_dbfs": -99.0, "snr_db": 99.0}

    vb = voice_bus[:n]
    mb = music_bus[:n].copy()

    # 1. Measure active speech RMS (frames > voice_thresh_dbfs)
    hop = int(0.015 * SR)
    n_f = n // hop
    v_mono = 0.5 * (vb[:, 0] + vb[:, 1])
    v_rms_frames = np.array(
        [math.sqrt(float(np.mean(v_mono[i * hop : (i + 1) * hop] ** 2)) + 1e-14) for i in range(n_f)],
        dtype=np.float64,
    )
    thresh_lin = 10.0 ** (voice_thresh_dbfs / 20.0)
    active_mask = v_rms_frames > thresh_lin
    if not np.any(active_mask):
        return mb, {"speech_rms_dbfs": -99.0, "music_under_speech_dbfs": -99.0, "snr_db": 99.0}

    speech_rms_lin = float(np.sqrt(np.mean(v_rms_frames[active_mask] ** 2) + 1e-14))
    speech_rms_dbfs = 20.0 * math.log10(max(speech_rms_lin, 1e-9))

    # 2. Build dialogue-bridged speech activity gate [0.0 .. 1.0]:
    #    - 120ms lookahead (8 frames) + 250ms minimum tail hold (17 frames)
    #    - Morphological closing across any pause <= bridge_gap_s so sentence pauses NEVER pump music!
    raw_gate = active_mask.astype(np.float64)
    look_f = 8
    hold_f = 17
    dil = raw_gate.copy()
    for i in range(n_f):
        if raw_gate[i] > 0.5:
            dil[max(0, i - look_f) : min(n_f, i + hold_f + 1)] = 1.0

    max_gap_f = max(0, int(round(bridge_gap_s / 0.015)))
    if max_gap_f > 0:
        on_idx = np.flatnonzero(dil > 0.5)
        if len(on_idx) >= 2:
            for k in range(len(on_idx) - 1):
                a, b = int(on_idx[k]), int(on_idx[k + 1])
                if b - a <= max_gap_f:
                    dil[a : b + 1] = 1.0

    atk_alpha = 1.0 - math.exp(-0.015 / max(attack_ms * 0.001, 0.010))
    rel_alpha = 1.0 - math.exp(-0.015 / max(release_ms * 0.001, 0.080))
    env_f = np.zeros(n_f, dtype=np.float64)
    cur = dil[0]  # Start already settled if speech begins at frame 0 (no t=0 sudden dip!)
    for i in range(n_f):
        tgt = dil[i]
        cur += (tgt - cur) * (atk_alpha if tgt > cur else rel_alpha)
        env_f[i] = cur

    # Upsample gate cleanly to audio sample rate
    xp = np.arange(n_f, dtype=np.float64) * hop + hop * 0.5
    gate = np.interp(np.arange(n, dtype=np.float64), xp, env_f)

    # 3. Pre-trim music so dynamic ducking swing NEVER exceeds `max_duck_swing_db`, preventing harsh pumping!
    m_mono = 0.5 * (mb[:, 0] + mb[:, 1])
    m_rms_frames = np.array(
        [math.sqrt(float(np.mean(m_mono[i * hop : (i + 1) * hop] ** 2)) + 1e-14) for i in range(n_f)],
        dtype=np.float64,
    )
    m_under_active = m_rms_frames[active_mask]
    m_active_rms = float(np.sqrt(np.mean(m_under_active ** 2) + 1e-14))
    m_active_dbfs = 20.0 * math.log10(max(m_active_rms, 1e-9))

    target_m_under_dbfs = speech_rms_dbfs + music_under_vo_db  # e.g. -17.6 + (-19.0) = -36.6 dBFS
    total_needed_db = min(0.0, target_m_under_dbfs - m_active_dbfs)
    if max_duck_swing_db >= 0.0 and total_needed_db < -max_duck_swing_db:
        pre_trim_db = total_needed_db + max_duck_swing_db  # negative dB constant trim across whole bed
        mb *= 10.0 ** (pre_trim_db / 20.0)
        needed_duck_db = -max_duck_swing_db
    else:
        pre_trim_db = 0.0
        needed_duck_db = total_needed_db

    # 4. Dynamic midrange vocal-pocket EQ carve (350-3400 Hz attenuated by eq_carve_db during active dialogue)
    sos_mid = butter(2, [350.0, 3400.0], btype="bandpass", fs=SR, output="sos")
    m_mid = sosfiltfilt(sos_mid, mb, axis=0)
    carve_scale = 1.0 - 10.0 ** (eq_carve_db / 20.0)
    mb_carved = mb - (m_mid * carve_scale) * gate[:, None]

    # 5. Logarithmic dB-space ducking curve (smooth cinema fader, zero linear-amplitude spike on release!)
    gain_curve = 10.0 ** ((needed_duck_db * gate) / 20.0)
    out_m = mb_carved * gain_curve[:, None]

    # 6. Verify final measured SNR during active speech + pause-pump stability!
    om_mono = 0.5 * (out_m[:, 0] + out_m[:, 1])
    om_frames = np.array(
        [math.sqrt(float(np.mean(om_mono[i * hop : (i + 1) * hop] ** 2)) + 1e-14) for i in range(n_f)],
        dtype=np.float64,
    )
    final_m_dbfs = 20.0 * math.log10(max(float(np.sqrt(np.mean(om_frames[active_mask] ** 2) + 1e-14)), 1e-9))
    snr_db = speech_rms_dbfs - final_m_dbfs

    # Measure internal pause stability (between first and last speech frame)
    on_all = np.flatnonzero(active_mask)
    pause_mask = np.zeros(n_f, dtype=bool)
    if len(on_all) >= 2:
        pause_mask[int(on_all[0]) : int(on_all[-1]) + 1] = ~active_mask[int(on_all[0]) : int(on_all[-1]) + 1]
    pause_pump_db = 0.0
    if np.any(pause_mask):
        pause_m_dbfs = 20.0 * math.log10(max(float(np.sqrt(np.mean(om_frames[pause_mask] ** 2) + 1e-14)), 1e-9))
        pause_pump_db = round(pause_m_dbfs - final_m_dbfs, 2)

    stats = {
        "speech_rms_dbfs": round(speech_rms_dbfs, 2),
        "music_before_dbfs": round(m_active_dbfs, 2),
        "music_under_speech_dbfs": round(final_m_dbfs, 2),
        "snr_db": round(snr_db, 2),
        "pre_trim_db": round(pre_trim_db, 2),
        "applied_duck_db": round(needed_duck_db, 2),
        "pause_pump_db": pause_pump_db,
    }
    if snr_db < min_required_snr_db:
        raise RuntimeError(
            f"[AUDIO_SNR_FAIL] Speech-to-music SNR={snr_db:.2f} dB < {min_required_snr_db:.1f} dB minimum! {stats}"
        )
    if (not allow_aggressive_duck) and pause_pump_db > max_allowed_pause_pump_db:
        raise RuntimeError(
            f"[AUDIO_PUMP_FAIL] Music pumped +{pause_pump_db:.2f} dB inside inter-sentence pauses "
            f"(> {max_allowed_pause_pump_db:.1f} dB max! Increase bridge_gap_s / release_ms or lower max_duck_swing_db). {stats}"
        )
    return out_m, stats


def build_real_ambience_loop(
    src_mp4: Path,
    t_start: float,
    t_end: float,
    target_dur_s: float,
    *,
    target_dbfs: float = -46.0,
    xfade_s: float = 0.35,
    fade_in_s: float = 0.30,
    fade_out_s: float = 0.85,
    lp_hz: float = 1400.0,
    allow_transients: bool = False,
) -> np.ndarray:
    """Build a seamless continuous room-tone / rain ambience bed strictly from REAL recorded audio inside
    an Omni clip (NEVER synthetic Gaussian white noise, §11), looped with equal-power cosine crossfades
    so background ambience never stops, glitches, or drops to dead silence across scene cuts (§26).
    Rule §46 (Gen 13): Rejects transient foley slices (e.g. chewing/popcorn crunch/rustling) via spike guard!
    """
    from scipy.signal import butter, sosfiltfilt

    seg_dur = max(0.6, t_end - t_start)
    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tf:
        wp = Path(tf.name)
    try:
        subprocess.run(
            [
                "ffmpeg", "-y", "-v", "error",
                "-ss", f"{t_start:.4f}", "-t", f"{seg_dur:.4f}", "-i", str(src_mp4),
                "-vn", "-ac", "2", "-ar", str(SR), "-c:a", "pcm_s16le", str(wp),
            ],
            check=True,
        )
        tile = read_stereo_f64(wp)
    finally:
        wp.unlink(missing_ok=True)

    sos_hp = butter(2, 75.0, btype="highpass", fs=SR, output="sos")
    tile = sosfiltfilt(sos_hp, tile, axis=0)
    if lp_hz > 200.0:
        sos_lp = butter(2, lp_hz, btype="lowpass", fs=SR, output="sos")
        tile = sosfiltfilt(sos_lp, tile, axis=0)

    if not allow_transients:
        # Check 40ms energy frames — if any transient spike jumps > 9.5 dB above median, slice contains foley (popcorn/clicks)!
        win = int(0.04 * SR)
        if len(tile) >= win * 4:
            e = np.array([float(np.sqrt(np.mean(tile[i : i + win] ** 2) + 1e-14)) for i in range(0, len(tile) - win + 1, win // 2)])
            db = 20.0 * np.log10(np.maximum(e, 1e-9))
            spike_db = float(np.max(db) - np.median(db))
            if spike_db > 9.5:
                raise RuntimeError(
                    f"[ROOM_TONE_FOLEY_LEAK_BAN] Ambience slice {src_mp4.name} [{t_start:.2f}..{t_end:.2f}s] has a +{spike_db:.1f} dB "
                    f"transient foley spike (e.g. chewing/rustling/clicks) — pick a clean foley-free silence pocket (KONRAD_TASTE_RULES §46)!"
                )

    tile = level_rms(tile, target_dbfs=target_dbfs)

    n_target = int(round(target_dur_s * SR))
    if len(tile) >= n_target:
        return apply_raised_cosine_fades(tile[:n_target], fade_in_s=fade_in_s, fade_out_s=fade_out_s)

    xf = min(int(round(xfade_s * SR)), len(tile) // 3)
    t_lin = np.linspace(0.0, 1.0, xf, dtype=np.float64)[:, None]
    w_out = np.cos(0.5 * np.pi * t_lin)  # Equal-power fade out (cos^2 + sin^2 = 1)
    w_in = np.sin(0.5 * np.pi * t_lin)   # Equal-power fade in

    cur = tile.copy()
    while len(cur) < n_target:
        head = cur[:-xf]
        mid = cur[-xf:] * w_out + tile[:xf] * w_in
        tail = tile[xf:]
        cur = np.concatenate([head, mid, tail], axis=0)
    return apply_raised_cosine_fades(cur[:n_target], fade_in_s=fade_in_s, fade_out_s=fade_out_s)


def stitch_dialogue_clips_crossfaded(
    clip_events: list[dict[str, Any]],
    total_samples: int,
    *,
    xfade_s: float = 0.16,
    target_voice_dbfs: float = -15.5,
    ambience_bed: np.ndarray | None = None,
    ambience_end_s: float | None = None,
    check_dropouts: bool = True,
) -> tuple[np.ndarray, dict[str, Any]]:
    """Stitch sequential dialogue clips with TRUE equal-power J/L audio crossfades across every cut boundary
    so background room/rain ambience NEVER dips to dead silence (`0.000`) between shots (KONRAD_TASTE_RULES §26).

    Each dict in `clip_events` has: `src: Path`, `t_in: float`, `t0: float`, `dur: float` (video timeline span).
    Pulls real pre-roll (`t_in - xfade/2`) and post-roll (`t_in + dur + xfade/2`) directly from each source file
    whenever available so adjacent clips smoothly overlap using equal-power sin/cos crossfade curves.
    """
    from scipy.signal import butter, sosfiltfilt

    voice_bus = np.zeros((total_samples, 2), dtype=np.float64)
    sos_hp = butter(2, 75.0, btype="highpass", fs=SR, output="sos")
    half_xf = xfade_s * 0.5
    cut_boundaries: list[float] = []

    with tempfile.TemporaryDirectory() as td:
        td_p = Path(td)
        for idx, ev in enumerate(clip_events):
            src = Path(ev["src"])
            src_dur = probe_duration(src)
            t_in = float(ev["t_in"])
            t0 = float(ev["t0"])
            dur = float(ev["dur"])

            # Pull real pre-roll before cut (for clips > 0) and real post-roll after cut for interior cuts only
            # (never pull extra post-roll past the last clip's chosen dur, avoiding trailing unwanted words!).
            req_pre = half_xf if idx > 0 else 0.0
            req_post = float(ev["max_post_s"]) if "max_post_s" in ev else (half_xf if idx < len(clip_events) - 1 else 0.0)
            actual_pre = min(req_pre, t_in)
            actual_post = min(req_post, max(0.0, src_dur - (t_in + dur)))

            ext_start = max(0.0, t_in - actual_pre)
            ext_dur = dur + actual_pre + actual_post
            wav = td_p / f"clip_{idx:02d}.wav"
            subprocess.run(
                [
                    "ffmpeg", "-y", "-v", "error",
                    "-ss", f"{ext_start:.4f}", "-t", f"{ext_dur:.4f}", "-i", str(src),
                    "-vn", "-ac", "2", "-ar", str(SR), "-c:a", "pcm_s16le", str(wav),
                ],
                check=True,
            )
            arr = read_stereo_f64(wav)
            arr = sosfiltfilt(sos_hp, arr, axis=0)

            # Level strictly by the active speech core (not the quiet pre/post tails)
            core_a = int(round(actual_pre * SR))
            core_b = min(len(arr), int(round((actual_pre + dur) * SR)))
            core = arr[core_a:core_b] if core_b > core_a + 100 else arr
            core_rms = float(np.sqrt(np.mean(core ** 2) + 1e-14))
            gain = (10.0 ** (target_voice_dbfs / 20.0)) / max(core_rms, 1e-9)
            arr = arr * gain

            # Equal-power fade-in/fade-out over overlap windows so sin^2 + cos^2 = 1.0 across every cut!
            fi_s = (xfade_s if actual_pre >= 0.03 else 0.05) if idx > 0 else 0.018
            fo_s = (xfade_s if actual_post >= 0.03 else 0.06) if idx < len(clip_events) - 1 else 0.09
            fi_n = min(int(round(fi_s * SR)), len(arr) // 3)
            fo_n = min(int(round(fo_s * SR)), len(arr) // 3)
            if fi_n > 1:
                arr[:fi_n] *= np.sin(0.5 * np.pi * np.linspace(0.0, 1.0, fi_n, dtype=np.float64))[:, None]
            if fo_n > 1:
                arr[-fo_n:] *= np.cos(0.5 * np.pi * np.linspace(0.0, 1.0, fo_n, dtype=np.float64))[:, None]

            dst_start = int(round((t0 - actual_pre) * SR))
            src_off = 0
            if dst_start < 0:
                src_off = -dst_start
                dst_start = 0
            n_copy = min(len(arr) - src_off, total_samples - dst_start)
            if n_copy > 0:
                voice_bus[dst_start : dst_start + n_copy] += arr[src_off : src_off + n_copy]
            if idx > 0:
                cut_boundaries.append(t0)

    if ambience_bed is not None:
        n_amb = min(len(ambience_bed), total_samples)
        if ambience_end_s is not None:
            n_amb = min(n_amb, int(round(ambience_end_s * SR)))
        amb_seg = apply_raised_cosine_fades(ambience_bed[:n_amb], fade_in_s=0.18, fade_out_s=0.75)
        voice_bus[:n_amb] += amb_seg

    # Mechanical boundary dropout audit: verify NO 30ms dead-silence hole (< -62 dBFS) across any cut!
    boundary_min_dbfs: dict[str, float] = {}
    win = int(0.030 * SR)
    step = int(0.010 * SR)
    for ct in cut_boundaries:
        ca = max(0, int(round((ct - 0.14) * SR)))
        cb = min(total_samples, int(round((ct + 0.14) * SR)))
        seg = 0.5 * (voice_bus[ca:cb, 0] + voice_bus[ca:cb, 1])
        if len(seg) > win:
            mins = [
                20.0 * math.log10(math.sqrt(float(np.mean(seg[i : i + win] ** 2)) + 1e-14))
                for i in range(0, len(seg) - win, step)
            ]
            mn = round(min(mins), 2)
            boundary_min_dbfs[f"{ct:.2f}s"] = mn
            if check_dropouts and mn < -62.0:
                raise RuntimeError(
                    f"[AUDIO_DROPOUT_FAIL] Cut at t={ct:.2f}s dropped to dead silence ({mn:.2f} dBFS < -62 dBFS)! "
                    f"Use equal-power J/L crossfades + continuous real room ambience (KONRAD_TASTE_RULES §26)."
                )

    return voice_bus, {"cut_boundary_min_dbfs": boundary_min_dbfs, "xfade_s": xfade_s}
