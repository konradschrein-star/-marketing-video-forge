"""Clean stage Schreiner Payment System launch videos (removing old KPay MP4s) and run full L0 broadcast audit on all 4 final files."""
from __future__ import annotations

import json
import re
import shutil
import subprocess
from pathlib import Path
from typing import Any

import numpy as np

OUT_DIR = Path(r"C:\Projekte\marketing-video-forge\campaigns\kpay-launch\out")
OLD_STAGE_DIR = Path(r"C:\Users\konra\Downloads\kpay_launch_videos")
STAGE_DIR = Path(r"C:\Users\konra\Downloads\schreiner_pay_launch_videos")

OLD_KPAY_MP4S = [
    "01_kpay_gymtok_edit_16x9.mp4",
    "01b_kpay_gymtok_edit_9x16.mp4",
    "02_kpay_bliss_finanzamt_16x9.mp4",
    "02b_kpay_bliss_finanzamt_9x16.mp4",
    "01_kpay_gymtok_ui_launch_16x9.mp4",
    "01b_kpay_gymtok_ui_launch_9x16.mp4",
    "02_kpay_cinema_gymtok_4x3.mp4",
    "02b_kpay_cinema_gymtok_9x16.mp4",
]

FINAL_MP4S = [
    "01_schreiner_pay_gymtok_edit_16x9.mp4",
    "01b_schreiner_pay_gymtok_edit_9x16.mp4",
    "02_schreiner_pay_bliss_finanzamt_16x9.mp4",
    "02b_schreiner_pay_bliss_finanzamt_9x16.mp4",
]


def audit_mp4(path: Path) -> dict[str, Any]:
    probe = json.loads(
        subprocess.check_output(
            ["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(path)],
            text=True,
        )
    )
    v = next(s for s in probe["streams"] if s["codec_type"] == "video")
    a = next(s for s in probe["streams"] if s["codec_type"] == "audio")
    dur = float(probe["format"]["duration"])

    head_bytes = path.read_bytes()[:65536]
    moov_pos = head_bytes.find(b"moov")
    mdat_pos = head_bytes.find(b"mdat")
    faststart = moov_pos != -1 and (mdat_pos == -1 or moov_pos < mdat_pos)

    p_ln = subprocess.run(
        ["ffmpeg", "-v", "info", "-i", str(path), "-af", "loudnorm=I=-14:TP=-1:print_format=json", "-f", "null", "-"],
        capture_output=True, text=True, encoding="utf-8", errors="replace", check=True,
    )
    m = re.search(r"\{\s*\"input_i\"[\s\S]*?\}", p_ln.stderr)
    ln = json.loads(m.group(0)) if m else {}
    lufs = float(ln.get("input_i", -99.0))
    tp = float(ln.get("input_tp", 99.0))

    raw = subprocess.check_output(
        ["ffmpeg", "-v", "error", "-i", str(path), "-vn", "-t", "0.015", "-ar", "48000", "-ac", "2", "-f", "f32le", "pipe:1"]
    )
    arr = np.frombuffer(raw, dtype=np.float32) if raw else np.zeros(1, dtype=np.float32)
    t0_peak = float(np.max(np.abs(arr))) if len(arr) else 0.0

    ok = (
        (-15.0 <= lufs <= -13.0)
        and (tp <= -1.0)
        and (t0_peak < 0.005)
        and faststart
        and v.get("pix_fmt") == "yuv420p"
        and int(a.get("sample_rate", 0)) == 48000
    )
    return {
        "file": path.name,
        "pass": ok,
        "resolution": f"{v['width']}x{v['height']}",
        "fps": v.get("r_frame_rate"),
        "duration_s": round(dur, 3),
        "size_mb": round(path.stat().st_size / (1024 * 1024), 2),
        "lufs": round(lufs, 2),
        "true_peak_dbtp": round(tp, 2),
        "t0_15ms_peak": round(t0_peak, 6),
        "faststart": faststart,
    }


def main() -> None:
    for fn in OLD_KPAY_MP4S:
        (OUT_DIR / fn).unlink(missing_ok=True)
    if OLD_STAGE_DIR.exists():
        shutil.rmtree(OLD_STAGE_DIR, ignore_errors=True)

    STAGE_DIR.mkdir(parents=True, exist_ok=True)
    for existing in STAGE_DIR.glob("*.mp4"):
        existing.unlink(missing_ok=True)

    results: list[dict[str, Any]] = []
    for fn in FINAL_MP4S:
        src = OUT_DIR / fn
        dst = STAGE_DIR / fn
        shutil.copy2(src, dst)
        results.append(audit_mp4(dst))

    passed = sum(1 for r in results if r["pass"])
    print(json.dumps({"passed": f"{passed}/{len(results)}", "stage_dir": str(STAGE_DIR), "results": results}, indent=2))
    if passed != len(results):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
