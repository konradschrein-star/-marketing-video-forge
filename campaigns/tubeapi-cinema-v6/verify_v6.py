#!/usr/bin/env python3
"""L0 broadcast + post-render Whisper + startup-pop audit for TubeAPI Cinema v6."""
from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

import numpy as np

ROOT = Path(r"C:\Projekte\marketing-video-forge")
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from tools.zero_pop_audio import _read_f32_wav

V6_OUT = Path(__file__).resolve().parent / "out"


def check_l0(mp4: Path) -> dict[str, object]:
    probe = json.loads(
        subprocess.check_output(
            [
                "ffprobe", "-v", "error", "-show_streams", "-show_format",
                "-of", "json", str(mp4),
            ]
        ).decode("utf-8")
    )
    vs = next(s for s in probe["streams"] if s["codec_type"] == "video")
    aus = next(s for s in probe["streams"] if s["codec_type"] == "audio")

    # Faststart check (moov before mdat)
    data = mp4.read_bytes()[:4096]
    faststart = data.find(b"moov") != -1 and (data.find(b"mdat") == -1 or data.find(b"moov") < data.find(b"mdat"))

    # EBU R128 loudness measurement
    res = subprocess.run(
        ["ffmpeg", "-hide_banner", "-i", str(mp4), "-af", "ebur128=peak=true", "-f", "null", "-"],
        capture_output=True,
        text=True,
    )
    m_i = re.findall(r"I:\s*(-?\d+\.\d+)\s*LUFS", res.stderr)
    m_tp = re.findall(r"Peak:\s*(-?\d+\.\d+)\s*dBFS", res.stderr)
    lufs = float(m_i[-1]) if m_i else None
    tp = float(m_tp[-1]) if m_tp else None

    # First 15ms startup pop check
    arr = _read_f32_wav(mp4)
    t0_15ms_peak = float(np.max(np.abs(arr[: min(len(arr), 720)]))) if len(arr) else 0.0
    t_end_20ms_peak = float(np.max(np.abs(arr[-min(len(arr), 960) :]))) if len(arr) else 0.0

    ok = (
        vs["codec_name"] == "h264"
        and vs["pix_fmt"] == "yuv420p"
        and aus["codec_name"] == "aac"
        and int(aus["sample_rate"]) == 48000
        and faststart
        and lufs is not None
        and -15.6 <= lufs <= -12.4
        and tp is not None
        and tp <= -0.9
        and t0_15ms_peak < 0.01
    )
    return {
        "file": mp4.name,
        "ok": ok,
        "res": f"{vs['width']}x{vs['height']}",
        "dur": round(float(probe["format"]["duration"]), 2),
        "mb": round(mp4.stat().st_size / 1e6, 2),
        "vcodec": vs["codec_name"],
        "pix_fmt": vs["pix_fmt"],
        "acodec": f"{aus['codec_name']}@{aus['sample_rate']}",
        "faststart": faststart,
        "lufs": lufs,
        "tp_dbfs": tp,
        "t0_15ms_peak": round(t0_15ms_peak, 5),
        "t_end_20ms_peak": round(t_end_20ms_peak, 5),
    }


def whisper_check(mp4: Path) -> None:
    import whisper

    model = whisper.load_model("base.en")
    res = model.transcribe(str(mp4), word_timestamps=True)
    print(f"\n=== WHISPER POST-RENDER AUDIT: {mp4.name} ===")
    prev_end = 0.0
    for seg in res["segments"]:
        gap = seg["start"] - prev_end
        print(f"  {seg['start']:5.2f}s -> {seg['end']:5.2f}s (gap {gap:4.2f}s) | {seg['text'].strip()}")
        prev_end = seg["end"]


def main() -> None:
    mode = sys.argv[1] if len(sys.argv) > 1 else "all"
    if mode == "whisper":
        target = Path(sys.argv[2]) if len(sys.argv) > 2 else V6_OUT / "03_tubeapi_boardroom_audit_omni12_16x9.mp4"
        whisper_check(target)
        return
    mp4s = sorted(V6_OUT.glob("*.mp4"))
    all_ok = True
    for p in mp4s:
        r = check_l0(p)
        all_ok = all_ok and bool(r["ok"])
        print(json.dumps(r))
    if mode == "all":
        b = V6_OUT / "03_tubeapi_boardroom_audit_omni12_16x9.mp4"
        if b.exists():
            whisper_check(b)
    if not all_ok:
        sys.exit(2)


if __name__ == "__main__":
    main()
