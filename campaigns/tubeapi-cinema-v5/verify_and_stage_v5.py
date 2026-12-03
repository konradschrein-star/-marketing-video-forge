#!/usr/bin/env python3
"""Verify L0 broadcast specs on all TubeAPI Cinema v5 deliverables and stage to Downloads."""
from __future__ import annotations

import json
import re
import shutil
import subprocess
from pathlib import Path

OUT_DIR = Path(r"C:\Projekte\marketing-video-forge\campaigns\tubeapi-cinema-v5\out")
STAGE_DIR = Path(r"C:\Users\konra\Downloads\tubeapi_cinema_v5")


def main() -> None:
    mp4s = sorted(p for p in OUT_DIR.glob("*.mp4") if not p.name.endswith("_raw.mp4"))
    assert mp4s, f"No MP4s found in {OUT_DIR}"

    if STAGE_DIR.exists():
        shutil.rmtree(STAGE_DIR)
    STAGE_DIR.mkdir(parents=True, exist_ok=True)

    all_ok = True
    report: list[dict[str, object]] = []
    for p in mp4s:
        pr = json.loads(
            subprocess.check_output(
                ["ffprobe", "-v", "error", "-show_format", "-show_streams", "-of", "json", str(p)],
                text=True,
            )
        )
        v = [s for s in pr["streams"] if s["codec_type"] == "video"][0]
        a = [s for s in pr["streams"] if s["codec_type"] == "audio"][0]
        ln = subprocess.run(
            ["ffmpeg", "-v", "info", "-i", str(p), "-af", "loudnorm=I=-14:TP=-1.5:LRA=9:print_format=json", "-f", "null", "-"],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
        m = re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", ln.stderr, re.S)
        lufs = float(json.loads(m.group(0))["input_i"]) if m else -99.0
        tp = float(json.loads(m.group(0))["input_tp"]) if m else 0.0
        head = p.read_bytes()[:262144]
        moov_pos = head.find(b"moov")
        mdat_pos = head.find(b"mdat")
        fast = moov_pos != -1 and (mdat_pos == -1 or moov_pos < mdat_pos)
        dur = float(pr["format"]["duration"])
        mb = round(p.stat().st_size / 1e6, 2)
        ok = (
            v["codec_name"] == "h264"
            and v["pix_fmt"] == "yuv420p"
            and a["codec_name"] == "aac"
            and int(a["sample_rate"]) == 48000
            and fast
            and -16.0 <= lufs <= -12.2
        )
        if not ok:
            all_ok = False
        shutil.copy2(p, STAGE_DIR / p.name)
        status = "PASS" if ok else "FAIL"
        print(
            f"{status} | {p.name:48s} | {v['width']}x{v['height']} {v['r_frame_rate']:>5s} {v['pix_fmt']} | "
            f"{a['codec_name']} {a['sample_rate']}Hz | {dur:5.2f}s | {mb:5.2f}MB | LUFS={lufs:6.2f} TP={tp:5.2f} | faststart={fast}"
        )
        report.append(
            {
                "name": p.name,
                "staged": str(STAGE_DIR / p.name),
                "ok": ok,
                "width": v["width"],
                "height": v["height"],
                "fps": v["r_frame_rate"],
                "duration_s": round(dur, 2),
                "size_mb": mb,
                "lufs": lufs,
                "true_peak": tp,
                "faststart": fast,
            }
        )

    (OUT_DIR.parent / "qa" / "l0_report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(f"\nALL_L0_PASS={all_ok} | Staged {len(mp4s)} MP4s -> {STAGE_DIR}")
    if not all_ok:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
