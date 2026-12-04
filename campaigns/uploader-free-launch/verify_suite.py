#!/usr/bin/env python3
"""Full-suite L0 broadcast + brand compliance verifier for uploader-free-launch v3."""
from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path
from typing import Any

import numpy as np

BASE = Path(__file__).resolve().parent
OUT_DIR = BASE / "out"


def check_mp4(path: Path) -> dict[str, Any]:
    info = json.loads(
        subprocess.check_output(
            ["ffprobe", "-v", "quiet", "-print_format", "json", "-show_format", "-show_streams", str(path)],
            text=True,
        )
    )
    vs = next(s for s in info["streams"] if s["codec_type"] == "video")
    as_ = next(s for s in info["streams"] if s["codec_type"] == "audio")

    head = path.read_bytes()[:262144]
    moov_pos = head.find(b"moov")
    mdat_pos = head.find(b"mdat")
    faststart = moov_pos >= 0 and (mdat_pos < 0 or moov_pos < mdat_pos)

    err = subprocess.run(
        ["ffmpeg", "-i", str(path), "-af", "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"],
        capture_output=True,
        text=True,
    ).stderr
    m = re.search(r"\{\s*\"input_i\".*?\}", err, re.S)
    ln = json.loads(m.group(0)) if m else {}
    lufs = float(ln.get("input_i", -99.0))
    tp = float(ln.get("input_tp", 99.0))

    raw = subprocess.check_output(
        ["ffmpeg", "-v", "error", "-i", str(path), "-t", "0.015", "-f", "f32le", "-ac", "2", "-ar", "48000", "pipe:1"]
    )
    arr = np.frombuffer(raw, dtype=np.float32)
    t0_peak = float(np.max(np.abs(arr))) if arr.size else 0.0

    dur = float(info["format"]["duration"])
    ok = (
        vs["codec_name"] == "h264"
        and vs["pix_fmt"] == "yuv420p"
        and as_["codec_name"] == "aac"
        and int(as_["sample_rate"]) == 48000
        and faststart
        and (-15.0 <= lufs <= -13.0)
        and (tp <= -1.0)
        and (t0_peak < 0.01)
    )
    return {
        "name": path.name,
        "ok": ok,
        "width": int(vs["width"]),
        "height": int(vs["height"]),
        "duration_s": round(dur, 3),
        "mb": round(path.stat().st_size / (1024 * 1024), 2),
        "codec": f"{vs['codec_name']}/{vs['pix_fmt']}+{as_['codec_name']}@{as_['sample_rate']}",
        "lufs": round(lufs, 2),
        "tp_dbtp": round(tp, 2),
        "t0_15ms_peak": round(t0_peak, 6),
        "faststart": faststart,
    }


def main() -> None:
    mp4s = sorted(OUT_DIR.glob("*.mp4"))
    if not mp4s:
        print("ERROR: No MP4s found in", OUT_DIR)
        sys.exit(1)

    results = [check_mp4(p) for p in mp4s]
    for r in results:
        tag = "PASS" if r["ok"] else "FAIL"
        print(
            f"{tag} | {r['name']:44s} | {r['width']:4d}x{r['height']:<4d} "
            f"{r['duration_s']:6.2f}s {r['mb']:5.2f}MB | LUFS={r['lufs']:6.2f} "
            f"TP={r['tp_dbtp']:6.2f} t0={r['t0_15ms_peak']:.5f} fs={r['faststart']}"
        )

    report = BASE / "qa" / "l0_broadcast_report.json"
    report.write_text(json.dumps(results, indent=2), encoding="utf-8")
    all_ok = all(r["ok"] for r in results)
    print(f"\nTOTAL={len(results)} ALL_L0_PASS={all_ok} -> {report}")
    if not all_ok:
        sys.exit(1)


if __name__ == "__main__":
    main()
