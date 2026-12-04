#!/usr/bin/env python3
"""Export genuine Python human-kinematics v4 trajectories + 25ms velocity arrays for Film 01 v4 & Version B."""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, r"C:\Projekte\human-kinematics\src")
from human_kinematics import simulate_single_reach


def sample_v4(
    start: tuple[float, float],
    end: tuple[float, float],
    persona_id: str,
    seed: int,
    target_w: float = 34.0,
) -> dict[str, Any]:
    res = simulate_single_reach(
        "sigma_lognormal_v4",
        start,
        end,
        persona_id=persona_id,
        version="v4",
        seed=seed,
        poll_hz=500.0,
        target_width=target_w,
    )
    raw_pts = res.get("points") or res.get("samples") or []
    pts: list[tuple[float, float, float, float]] = []
    for ev in raw_pts:
        if isinstance(ev, dict):
            pts.append((float(ev["x"]), float(ev["y"]), float(ev["t"]), float(ev.get("v", 0.0))))
        else:
            pts.append((float(ev[0]), float(ev[1]), float(ev[2]), float(ev[3]) if len(ev) > 3 else 0.0))

    t0 = pts[0][2]
    dur = max(pts[-1][2] - t0, 1e-6)
    max_s = max((p[3] for p in pts), default=1.0) or 1.0

    # Measure lateral bow & overshoot relative to chord
    dx, dy = end[0] - start[0], end[1] - start[1]
    chord = max(math.hypot(dx, dy), 1e-6)
    ux, uy = dx / chord, dy / chord
    nx, ny = -uy, ux
    projs = [((p[0] - start[0]) * ux + (p[1] - start[1]) * uy) / chord for p in pts]
    lats = [((p[0] - start[0]) * nx + (p[1] - start[1]) * ny) / chord for p in pts]

    # Resample to 160 evenly time-spaced points preserving authentic micro-wobble, overshoot, & velocity
    n_out = 160
    resampled: list[dict[str, float]] = []
    for k in range(n_out):
        u = k / (n_out - 1)
        tt = t0 + u * dur
        idx = 0
        while idx < len(pts) - 2 and pts[idx + 1][2] < tt:
            idx += 1
        t_a, t_b = pts[idx][2], pts[idx + 1][2]
        f = 0.0 if t_b <= t_a else max(0.0, min(1.0, (tt - t_a) / (t_b - t_a)))
        x = pts[idx][0] + f * (pts[idx + 1][0] - pts[idx][0])
        y = pts[idx][1] + f * (pts[idx + 1][1] - pts[idx][1])
        v = pts[idx][3] + f * (pts[idx + 1][3] - pts[idx][3])
        resampled.append(
            {
                "u": round(u, 4),
                "x": round(x, 2),
                "y": round(y, 2),
                "v": round(v, 1),
                "vn": round(min(1.0, max(0.0, v / max_s)), 4),
            }
        )

    metrics = res.get("metrics", {})
    return {
        "duration_s": round(dur, 4),
        "peak_speed_px_s": round(max_s, 1),
        "max_overshoot": round(max(projs) - 1.0, 4),
        "bow_min": round(min(lats), 4),
        "bow_max": round(max(lats), 4),
        "t_peak": round(float(metrics.get("t_peak", 0.35)), 3) if isinstance(metrics, dict) else 0.35,
        "has_submovement": bool(metrics.get("has_corrective_submovement", False)) if isinstance(metrics, dict) else False,
        "start": list(start),
        "end": list(end),
        "points": resampled,
    }


def pick_rich_human_trace(
    start: tuple[float, float],
    end: tuple[float, float],
    persona_prefix: str,
    seed_start: int,
    prefer_negative_bow: bool | None = None,
) -> dict[str, Any]:
    """Select an unmistakably human v4 trajectory with authentic bow, asymmetric peak, and corrective submovement."""
    best: dict[str, Any] | None = None
    best_score = -999.0
    for s in range(seed_start, seed_start + 50):
        tr = sample_v4(start, end, f"{persona_prefix}_{s}", seed=s, target_w=30.0)
        bow = max(abs(tr["bow_min"]), abs(tr["bow_max"]))
        ov = tr["max_overshoot"]
        tp = tr["t_peak"]
        score = 0.0
        if 0.045 <= bow <= 0.115:
            score += 3.5 - abs(bow - 0.078) * 18.0
        if tr["has_submovement"]:
            score += 2.5
        if 0.008 <= ov <= 0.045:
            score += 2.5
        if 0.28 <= tp <= 0.46:
            score += 2.0
        if prefer_negative_bow is True:
            if tr["bow_min"] < -0.045 and tr["bow_max"] < 0.015:
                score += 6.0
            else:
                score -= 10.0
        elif prefer_negative_bow is False:
            if tr["bow_max"] > 0.045 and tr["bow_min"] > -0.015:
                score += 6.0
            else:
                score -= 10.0
        if score > best_score:
            best_score = score
            best = tr
    assert best is not None
    return best


def main() -> None:
    out_dir = Path(__file__).resolve().parent
    traces = {
        # Film 01 main stage (1000x360): both arch upward slightly (negative y in SVG = upward!)
        "film01_ours": pick_rich_human_trace((90.0, 235.0), (910.0, 145.0), "alpha", 100, prefer_negative_bow=True),
        "film01_human": pick_rich_human_trace((90.0, 235.0), (910.0, 145.0), "beta", 200, prefer_negative_bow=True),
        # Version B Blind Test: 3-target realistic multi-step cursor sequence (Cursor A vs Cursor B)
        "blind_a_1": pick_rich_human_trace((120.0, 290.0), (490.0, 115.0), "gamma", 300),
        "blind_a_2": pick_rich_human_trace((490.0, 115.0), (855.0, 260.0), "gamma", 350),
        "blind_a_3": pick_rich_human_trace((855.0, 260.0), (310.0, 190.0), "gamma", 400),
        "blind_b_1": pick_rich_human_trace((120.0, 290.0), (490.0, 115.0), "delta", 450),
        "blind_b_2": pick_rich_human_trace((490.0, 115.0), (855.0, 260.0), "delta", 500),
        "blind_b_3": pick_rich_human_trace((855.0, 260.0), (310.0, 190.0), "delta", 550),
    }
    out_path = out_dir / "real_v4_traces.json"
    out_path.write_text(json.dumps(traces, indent=2), encoding="utf-8")
    for name, tr in traces.items():
        print(
            f"{name:14s} | dur={tr['duration_s']:.3f}s peak={tr['peak_speed_px_s']:6.1f}px/s "
            f"tp={tr['t_peak']:.2f} sub={tr['has_submovement']} "
            f"bow=[{tr['bow_min']:+.3f},{tr['bow_max']:+.3f}] ov={tr['max_overshoot']:+.4f}"
        )
    print("WROTE:", out_path)


if __name__ == "__main__":
    main()
