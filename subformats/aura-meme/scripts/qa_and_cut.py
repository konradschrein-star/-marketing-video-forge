"""Pull finished aura-meme clips from VPS1, QA them (copy of omni-syndicate-ads-2026-11-24/qa_and_cut.py), and build the 10 ms speech cut map.

Reuses omni-syndicate/audit_clips.py (probe, RMS, contact sheet) and
omni-syndicate/analyze_speech_cuts.py (vocal-band cut map) by pointing their module globals here.
Adds a blank check (signalstats YMIN/YMAX/YAVG) and a word-match score against the scripted line.

Usage: python qa_and_cut.py [--no-pull]
"""
from __future__ import annotations

import difflib
import json
import re
import subprocess
import sys
from pathlib import Path
from typing import Any

BASE = Path(__file__).resolve().parent
CLIPS = BASE / "clips"
SYN = BASE.parent / "omni-syndicate"
sys.path.insert(0, str(SYN))

import analyze_speech_cuts as asc  # noqa: E402
import audit_clips as ac  # noqa: E402

REMOTE = "root@65.108.6.149:/root/aura-meme-20261124"


def pull() -> None:
    subprocess.run(["scp", "-q", f"{REMOTE}/results.jsonl", str(BASE / "manifests" / "results.jsonl")], check=False)
    have = {p.name for p in CLIPS.glob("*.mp4")}
    ls = subprocess.run(["ssh", "-o", "BatchMode=yes", REMOTE.split(":")[0], "ls /root/aura-meme-20261124/clips"],
                        capture_output=True, text=True)
    for name in ls.stdout.split():
        if name.endswith(".mp4") and name not in have:
            subprocess.run(["scp", "-q", f"{REMOTE}/clips/{name}", str(CLIPS / name)], check=True)
            print("pulled", name)


def luma_stats(mp4: Path) -> dict[str, float]:
    proc = subprocess.run(
        ["ffmpeg", "-v", "error", "-i", str(mp4), "-vf", "fps=4,signalstats,metadata=print:file=-", "-f", "null", "-"],
        capture_output=True, text=True, timeout=120,
    )
    vals: dict[str, list[float]] = {"YMIN": [], "YMAX": [], "YAVG": []}
    for m in re.finditer(r"lavfi\.signalstats\.(YMIN|YMAX|YAVG)=([\d.]+)", proc.stdout):
        vals[m.group(1)].append(float(m.group(2)))
    if not vals["YAVG"]:
        return {"frames": 0, "blank": True}
    ranges = [mx - mn for mn, mx in zip(vals["YMIN"], vals["YMAX"])]
    flat = sum(1 for r, a in zip(ranges, vals["YAVG"]) if r < 12 or a < 6)
    return {
        "frames": len(ranges),
        "yavg_mean": round(sum(vals["YAVG"]) / len(vals["YAVG"]), 1),
        "range_min": min(ranges),
        "flat_frames": flat,
        "blank": flat > len(ranges) * 0.25,
    }


def words(s: str) -> list[str]:
    return re.findall(r"[a-z0-9]+", s.lower().replace("avatarity", "avatarity"))


def main() -> None:
    if "--no-pull" not in sys.argv:
        pull()
    jobs = {j["name"]: j for j in json.loads((BASE / "manifests" / "jobs.json").read_text(encoding="utf-8"))}
    mp4s = sorted(CLIPS.glob("*.mp4"))
    from faster_whisper import WhisperModel

    model = WhisperModel("base.en", device="cpu", compute_type="int8")
    qa_path = CLIPS / "qa_report.json"
    old: dict[str, Any] = json.loads(qa_path.read_text(encoding="utf-8")) if qa_path.exists() else {}
    report: dict[str, Any] = {}
    audit: dict[str, Any] = {}
    for mp4 in mp4s:
        stem = mp4.stem
        base_name = re.sub(r"_v\d+$", "", stem)
        job = jobs.get(stem) or jobs.get(base_name) or {}
        expected = job.get("line", "")
        meta = ac.probe_clip(mp4)
        cached = old.get(stem)
        if cached and cached.get("size_kb") == meta.get("size_kb"):
            report[stem] = cached
            audit[stem] = cached["audit"]
            continue
        segs_out: list[dict[str, Any]] = []
        if meta.get("has_audio") and expected:
            segs, _ = model.transcribe(str(mp4), language="en", word_timestamps=True, vad_filter=False)
            for s in segs:
                if s.text.strip():
                    segs_out.append({
                        "start": round(float(s.start), 3), "end": round(float(s.end), 3), "text": s.text.strip(),
                        "words": [{"w": w.word.strip(), "s": round(float(w.start), 3), "e": round(float(w.end), 3)} for w in (s.words or [])],
                    })
        heard = " ".join(s["text"] for s in segs_out)
        match = difflib.SequenceMatcher(None, words(expected), words(heard)).ratio() if expected else None
        rms = ac.extract_rms_profile(mp4)
        audit[stem] = {**meta, "expected_dialogue": expected, "rms_peak": max(rms) if rms else 0.0, "segments": segs_out}
        report[stem] = {
            "size_kb": meta.get("size_kb"), "w": meta.get("width"), "h": meta.get("height"), "dur": meta.get("duration"),
            "audio": meta.get("has_audio"), "luma": luma_stats(mp4), "expected": expected, "heard": heard,
            "match": round(match, 2) if match is not None else None, "audit": audit[stem],
        }
    qa_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    for stem, r in report.items():
        flag = "BLANK" if r["luma"].get("blank") else ("LOWMATCH" if (r["match"] is not None and r["match"] < 0.75) else "ok")
        print(f"{flag:8s} {stem:30s} {r['w']}x{r['h']} {r['dur']}s Yavg={r['luma'].get('yavg_mean')} match={r['match']} :: {r['heard'][:110]}")

    (CLIPS / "audit_report.json").write_text(json.dumps(audit, indent=2), encoding="utf-8")
    ac.build_midpoint_sheet(mp4s, BASE / "out" / "contact_sheet.jpg", cols=4)

    asc.BASE_DIR = BASE
    asc.CLIPS_DIR = CLIPS
    asc.AUDIT_JSON = CLIPS / "audit_report.json"
    asc.OUT_MAP_JSON = CLIPS / "speech_cut_map.json"
    asc.load_manifest_prompts = lambda: {n: j["prompt"] for n, j in jobs.items()}
    asc.main()


if __name__ == "__main__":
    main()
