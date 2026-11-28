"""Audit all 20 rendered Veo 3.1 1080p syndicate clips:
1. Verify video/audio streams, resolution, FPS, and duration via ffprobe.
2. Extract word-level spoken dialogue timestamps via faster-whisper (with RMS energy fallback) so subtitles and music ducking lock to <40ms.
3. Build a 4x5 midpoint visual contact sheet for Principal Engineer visual QA.
"""
from __future__ import annotations

import json
import subprocess
from pathlib import Path
from typing import Any

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

BASE_DIR = Path(r"C:\Projekte\20261011 avatarity\Launch videos\omni-syndicate")
CLIPS_DIR = BASE_DIR / "clips"
SCRATCH_DIR = Path(
    r"C:\Users\konra\.gemini\antigravity-cli\brain\262f3c9f-f6d7-468d-aced-40f2e022ae54\scratch"
)

DIALOGUE_CLIPS: dict[str, str] = {
    "s01_snow_meeting": "Leave the old man. My agency still charges ten grand for one commercial.",
    "s02_car_binoculars": "Boss. Your agency rat is talking to Marco.",
    "s03_diner_visionpro": "The faceless AI channels just cleared eighty grand this morning, Boss. Zero actors. Good. Cancel dessert—we have a stray sheep.",
    "s05_interrogation_beg": "Please! You need studios, cameras, fifty editors! You cannot generate cinema from a laptop! You have truly lost your way, my sheep.",
    "s06_interrogation_watergun": "Send him the Avatarity link. Twenty percent for life.",
    "s07_smoky_lounge_whisper": "Don Viktor! Thieves just raided our production warehouse to steal the cameras! Relax. Ready the car. Let them see.",
    "s09_godfather_offer_closeup": "I am giving you an affiliate link you cannot refuse. They generate the AI videos. You collect twenty percent—every month, forever.",
    "s10_kiss_the_ring_deal": "Welcome to Avatarity. Never pay studio prices again.",
    "s11_limo_rearview_fear": "Boss, I am worried. What if they steal our whole studio setup? Fear is an instrument, Marco. Tonight they learn we own no cameras.",
    "s13_warehouse_empty_laptop": "Where is the film crew?! It is just one laptop printing everything!",
    "s14_warehouse_silhouette_standoff": "Put the laptop down. Or render your own on Avatarity.",
    "s19_cinema_wall_throne": "One man on Avatarity out-produces an entire studio before breakfast.",
}


def probe_clip(mp4_path: Path) -> dict[str, Any]:
    try:
        proc = subprocess.run(
            [
                "ffprobe",
                "-v",
                "error",
                "-show_entries",
                "stream=codec_type,codec_name,width,height,r_frame_rate,sample_rate,channels:format=duration,size",
                "-of",
                "json",
                str(mp4_path),
            ],
            capture_output=True,
            text=True,
            check=True,
            timeout=30,
        )
        raw = json.loads(proc.stdout)
        streams = raw.get("streams", [])
        v_stream = next((s for s in streams if s.get("codec_type") == "video"), {})
        a_stream = next((s for s in streams if s.get("codec_type") == "audio"), {})
        fmt = raw.get("format", {})
        return {
            "width": int(v_stream.get("width", 0)),
            "height": int(v_stream.get("height", 0)),
            "fps": str(v_stream.get("r_frame_rate", "")),
            "has_audio": bool(a_stream),
            "sample_rate": int(a_stream.get("sample_rate", 0)) if a_stream else 0,
            "duration": round(float(fmt.get("duration", 0.0)), 3),
            "size_kb": int(fmt.get("size", 0)) // 1024,
        }
    except Exception as exc:
        return {"error": str(exc), "has_audio": False, "duration": 0.0}


def extract_rms_profile(mp4_path: Path, sr: int = 16000) -> list[float]:
    try:
        proc = subprocess.run(
            [
                "ffmpeg",
                "-v",
                "error",
                "-i",
                str(mp4_path),
                "-vn",
                "-ac",
                "1",
                "-ar",
                str(sr),
                "-f",
                "f32le",
                "-",
            ],
            capture_output=True,
            check=True,
            timeout=30,
        )
        samples = np.frombuffer(proc.stdout, dtype=np.float32)
        if samples.size == 0:
            return []
        hop = sr // 10  # 100ms windows
        vals: list[float] = []
        for idx in range(0, len(samples), hop):
            seg = samples[idx : idx + hop]
            vals.append(round(float(np.sqrt(np.mean(seg * seg) + 1e-12)), 4))
        return vals
    except Exception:
        return []


def build_midpoint_sheet(clips: list[Path], out_jpg: Path, cols: int = 4) -> None:
    if not clips:
        return
    rows = (len(clips) + cols - 1) // cols
    tw, th = 480, 270
    sheet = Image.new("RGB", (cols * tw, rows * th), (8, 10, 14))
    draw = ImageDraw.Draw(sheet)
    font_path = r"C:\Windows\Fonts\segoeuib.ttf"
    font = ImageFont.truetype(font_path, 17) if Path(font_path).exists() else ImageFont.load_default()

    for idx, mp4 in enumerate(clips):
        cap = cv2.VideoCapture(str(mp4))
        total_f = int(cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0)
        cap.set(cv2.CAP_PROP_POS_FRAMES, max(0, int(total_f * 0.55)))
        ok, frame = cap.read()
        cap.release()
        x = (idx % cols) * tw
        y = (idx // cols) * th
        if ok:
            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            im = Image.fromarray(rgb).resize((tw, th), Image.Resampling.LANCZOS)
            sheet.paste(im, (x, y))
        draw.rectangle([x, y, x + 310, y + 26], fill=(0, 0, 0))
        draw.text((x + 8, y + 3), mp4.stem, font=font, fill=(0, 240, 255))

    sheet.save(out_jpg, quality=90)


def main() -> None:
    mp4s = sorted(CLIPS_DIR.glob("s*.mp4"))
    print(f"Found {len(mp4s)} clips in {CLIPS_DIR}")

    whisper_model = None
    try:
        from faster_whisper import WhisperModel

        whisper_model = WhisperModel("base.en", device="cpu", compute_type="int8")
        print("Loaded faster-whisper base.en (CPU int8)")
    except Exception as exc:
        print(f"faster-whisper load skipped ({exc}); using RMS activity fallback")

    report: dict[str, Any] = {}
    for mp4 in mp4s:
        stem = mp4.stem
        meta = probe_clip(mp4)
        rms = extract_rms_profile(mp4)
        segments_out: list[dict[str, Any]] = []

        if meta.get("has_audio") and whisper_model is not None and stem in DIALOGUE_CLIPS:
            try:
                segs, _ = whisper_model.transcribe(
                    str(mp4),
                    language="en",
                    word_timestamps=True,
                    vad_filter=False,
                )
                for s in segs:
                    txt = s.text.strip()
                    if txt:
                        segments_out.append(
                            {
                                "start": round(float(s.start), 3),
                                "end": round(float(s.end), 3),
                                "text": txt,
                                "words": [
                                    {
                                        "w": w.word.strip(),
                                        "s": round(float(w.start), 3),
                                        "e": round(float(w.end), 3),
                                    }
                                    for w in (s.words or [])
                                ],
                            }
                        )
            except Exception as exc:
                print(f"Whisper error on {stem}: {exc}")

        report[stem] = {
            **meta,
            "expected_dialogue": DIALOGUE_CLIPS.get(stem, ""),
            "rms_peak": max(rms) if rms else 0.0,
            "rms_mean": round(float(np.mean(rms)), 4) if rms else 0.0,
            "segments": segments_out,
        }
        seg_summary = " | ".join(
            f"[{sg['start']:.2f}-{sg['end']:.2f}] {sg['text']}" for sg in segments_out
        )
        print(
            f"{stem:34s} {meta.get('width')}x{meta.get('height')} dur={meta.get('duration')}s "
            f"audio={meta.get('has_audio')} peak={report[stem]['rms_peak']:.3f} :: {seg_summary}"
        )

    out_json = CLIPS_DIR / "audit_report.json"
    out_json.write_text(json.dumps(report, indent=2), encoding="utf-8")

    sheet_path = SCRATCH_DIR / "clips_midpoint_sheet.jpg"
    build_midpoint_sheet(mp4s, sheet_path, cols=4)
    print(f"AUDIT COMPLETE -> {out_json} | Sheet -> {sheet_path}")


if __name__ == "__main__":
    main()
