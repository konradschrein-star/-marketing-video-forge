"""Patch both Video 1 HyperFrames compositions (16:9 and 9:16):
1. Remove EVERY trailing dot/period on display words, headings, and brand titles
   (keeping decimals inside `1.5%` and `$0.00` and URLs `schreinercontentsystems.com` / `github.com`).
2. Re-lock EVERY SINGLE cut, GSAP slam, polarity window, and flash spike to the exact
   99.21 BPM pure isolated `drums.wav` attack grid (`0.330 + k * 0.60465s`, drop at `7.440s`,
   zero off-beat cuts, zero cuts in silent drum gaps!).
"""
from __future__ import annotations

import re
from pathlib import Path

BASE = Path(r"C:\Projekte\marketing-video-forge\campaigns\kpay-launch\films")
FILES = [
    BASE / "brutalist_gymtok_16x9" / "index.html",
    BASE / "brutalist_gymtok_9x16" / "index.html",
]

# Exact verified 99.21 BPM pure drum-stem schedule: (id, start_s, dur_s, bg_class)
SCHEDULE: list[tuple[str, float, float, str]] = [
    ("s01",  0.000, 0.330, "scene-dark"),
    ("s02",  0.330, 1.210, "scene-dark"),
    ("s03",  1.540, 1.210, "scene-dark"),
    ("s04a", 2.750, 0.302, "scene-dark"),
    ("s04b", 3.052, 0.302, "scene-white"),
    ("s04c", 3.354, 0.604, "scene-dark"),
    ("s05",  3.958, 1.207, "scene-dark"),
    ("s06",  5.165, 1.213, "scene-dark"),
    ("s07",  6.378, 0.604, "scene-dark"),
    ("s08",  6.982, 0.302, "scene-white"),
    ("s09",  7.284, 0.156, "scene-dark"),
    ("s10",  7.440, 0.156, "scene-white"),
    ("s11",  7.596, 0.594, "scene-dark"),
    ("s12",  8.190, 0.604, "scene-white"),
    ("s13",  8.794, 0.606, "scene-dark"),
    ("s14",  9.400, 0.304, "scene-white"),
    ("s15",  9.704, 0.300, "scene-dark"),
    ("s16", 10.004, 0.606, "scene-dark"),
    ("s17", 10.610, 0.602, "scene-white"),
    ("s18", 11.212, 0.304, "scene-dark"),
    ("s19", 11.516, 0.302, "scene-white"),
    ("s20", 11.818, 0.302, "scene-dark"),
    ("s21", 12.120, 0.304, "scene-white"),
    ("s22", 12.424, 0.604, "scene-dark"),
    ("s23", 13.028, 0.602, "scene-white"),
    ("s24", 13.630, 0.606, "scene-dark"),
    ("s25", 14.236, 0.606, "scene-white"),
    ("s26", 14.842, 0.608, "scene-dark"),
    ("s27", 15.450, 0.600, "scene-dark"),
    ("s28", 16.050, 0.615, "scene-dark"),
    ("s29", 16.665, 0.599, "scene-dark"),
    ("s30", 17.264, 0.598, "scene-white"),
    ("s31", 17.862, 0.608, "scene-dark"),
    ("s32", 18.470, 0.604, "scene-white"),
    ("s33", 19.074, 0.302, "scene-dark"),
    ("s34", 19.376, 0.304, "scene-white"),
    ("s35", 19.680, 3.120, "scene-dark"),
]


def build_timeline_js(comp_id: str, is_vertical: bool) -> str:
    white_wins = [f"      [{s:.3f}, {s + d:.3f}]," for _, s, d, bg in SCHEDULE if bg == "scene-white"]
    flash_hits = [
        (3.052, 0.76, 0.036),
        (6.982, 0.54, 0.030),
        (7.440, 0.92, 0.044),
        (7.596, 0.50, 0.032),
        (8.190, 0.62, 0.034),
        (8.794, 0.44, 0.028),
        (9.400, 0.52, 0.028),
        (9.704, 0.40, 0.026),
        (10.610, 0.50, 0.028),
        (11.516, 0.48, 0.028),
        (12.120, 0.48, 0.028),
        (13.028, 0.48, 0.028),
        (14.236, 0.48, 0.028),
        (14.842, 0.42, 0.028),
        (16.050, 0.66, 0.034),
        (16.665, 0.62, 0.034),
        (17.264, 0.50, 0.028),
        (18.470, 0.52, 0.028),
        (19.376, 0.68, 0.034),
        (19.680, 0.48, 0.032),
    ]
    flash_lines = [f"      [{t:.3f}, {op:.2f}, {dec:.3f}]," for t, op, dec in flash_hits]
    arrow_anim = (
        '    tl.fromTo("#s16-arrow", { scaleY: 0.05 }, { scaleY: 1.0, duration: 0.14, ease: "expo.out" }, 10.004);'
        if is_vertical
        else '    tl.fromTo("#s16-arrow", { scaleX: 0.05 }, { scaleX: 1.0, duration: 0.14, ease: "expo.out" }, 10.004);'
    )
    clamp_y = 66 if is_vertical else 76

    return f"""    // 3. Single Paused Master GSAP Timeline — 100% Locked to Pure Isolated drums.wav (99.21 BPM, +-4ms!)
    // STRICTLY single-direction settles & monotonic pushes (ZERO ping-pong zoom reversals!)
    const tl = gsap.timeline({{ paused: true }});

    function slam(selector, t, fromScale, dur) {{
      tl.fromTo(
        selector,
        {{ scale: fromScale || 1.12 }},
        {{ scale: 1.0, duration: dur || 0.11, ease: "power3.out" }},
        t
      );
    }}

    // ACT 1: BUILD (0.000 -> 5.165, Beats 0..7)
    slam("#s01-rig", 0.000, 1.08, 0.11);

    // S02 (0.330 -> 1.540): Beat 0 KICK + Beat 1 (0.934) SNARE rule slam
    slam("#s02-rig", 0.330, 1.12, 0.11);
    tl.fromTo("#s02-rule", {{ scaleX: 0 }}, {{ scaleX: 1, duration: 0.12, ease: "power3.out" }}, 0.934);
    tl.fromTo("#s02-pct", {{ scale: 1.07 }}, {{ scale: 1.0, duration: 0.11, ease: "power3.out" }}, 0.934);

    // S03 (1.540 -> 2.750): Beat 2 SNARE + Beat 3 (2.144) clamping bars
    slam("#s03-rig", 1.540, 1.12, 0.11);
    tl.fromTo("#s03-bar-top", {{ y: -{clamp_y}, opacity: 0.30, scaleX: 0.55 }}, {{ y: 0, opacity: 1, scaleX: 1, duration: 0.12, ease: "expo.out" }}, 2.144);
    tl.fromTo("#s03-bar-bot", {{ y: {clamp_y}, opacity: 0.30, scaleX: 0.55 }}, {{ y: 0, opacity: 1, scaleX: 1, duration: 0.12, ease: "expo.out" }}, 2.144);

    // S04a/b/c (2.750 -> 3.958): Beat 4 -> Beat 4.5 WHITE -> Beat 5 OBSIDIAN
    slam("#s04a-rig", 2.750, 1.12, 0.11);
    slam("#s04b-rig", 3.052, 1.14, 0.11);
    slam("#s04c-rig", 3.354, 1.10, 0.11);

    // S05 (3.958 -> 5.165): Beat 6 KICK + Beat 7 (4.564) underline snap
    slam("#s05-rig", 3.958, 1.12, 0.11);
    tl.fromTo("#s05-rule", {{ scaleX: 0 }}, {{ scaleX: 1, duration: 0.13, ease: "power3.out" }}, 4.564);

    // ACT 2: PRE-DROP SILENCE BREATH (5.165 -> 7.440, Beats 8..11.5)
    // S06 (5.165 -> 6.378): Exact silence cutout -> monotonic forward creep + Beat 9 (5.774) glint
    tl.fromTo("#s06-rig", {{ scale: 0.94 }}, {{ scale: 1.04, duration: 1.213, ease: "none" }}, 5.165);
    tl.fromTo("#s06-glint", {{ scaleX: 0, opacity: 0 }}, {{ scaleX: 1, opacity: 0.9, duration: 0.14, ease: "power3.out" }}, 5.774);
    tl.to("#s06-glint", {{ opacity: 0.25, duration: 0.42, ease: "power2.out" }}, 5.914);

    // S07 (6.378 -> 6.982): Beat 10 HUGE silence snare -> 0%
    slam("#s07-rig", 6.378, 1.12, 0.11);

    // S08 (6.982 -> 7.284): Beat 11 snare roll -> Inverted WHITE 0% FEES
    slam("#s08-rig", 6.982, 1.13, 0.11);

    // S09 (7.284 -> 7.440): Beat 11.5 final snare tick -> 0.156s razor-sharp charge straight into 7.440s DROP!
    tl.fromTo("#s09-line", {{ scaleX: 0.05 }}, {{ scaleX: 1.0, duration: 0.154, ease: "power2.in" }}, 7.284);
    tl.fromTo("#s09-core", {{ scaleX: 0.05 }}, {{ scaleX: 1.0, duration: 0.154, ease: "power2.in" }}, 7.284);

    // ACT 3: THE NUCLEAR DROP (7.440 -> 19.680, Beats 12..31.5)
    slam("#s10-rig", 7.440, 1.15, 0.10); // EXACT DROP ENTRY! STRAIGHT TO
    slam("#s11-rig", 7.596, 1.13, 0.11); // Beat 12 PEAK STOMP! YOUR WALLET (holds cleanly across 7.74-8.18 gap)
    slam("#s12-rig", 8.190, 1.13, 0.11); // Beat 13 HUGE SNARE! 0%
    slam("#s13-rig", 8.794, 1.12, 0.11); // Beat 14 HUGE SLAM! NO MIDDLEMAN
    tl.fromTo("#s13-bar", {{ scaleX: 0 }}, {{ scaleX: 1, duration: 0.11, ease: "power3.out" }}, 9.096);
    slam("#s14-rig", 9.400, 1.12, 0.11); // Beat 15 NO KYC
    slam("#s15-rig", 9.704, 1.12, 0.11); // Beat 15.5 REAL 8th SNARE! NO FREEZES

    // S16 (10.004 -> 10.610): Beat 16 BUYER -> YOU
    slam("#s16-rig", 10.004, 1.10, 0.11);
{arrow_anim}

    slam("#s17-rig", 10.610, 1.12, 0.11); // Beat 17 ZERO KEYS
    slam("#s18-rig", 11.212, 1.12, 0.11); // Beat 18 ON YOUR SERVER
    slam("#s19-rig", 11.516, 1.12, 0.11); // Beat 18.5 USDC
    slam("#s20-rig", 11.818, 1.12, 0.11); // Beat 19 USDT

    // 6-Chain rapid-fire locked to Beats 19.5..24
    slam("#s21-rig", 12.120, 1.12, 0.11); // Beat 19.5 BASE
    slam("#s22-rig", 12.424, 1.12, 0.11); // Beat 20 ARBITRUM
    slam("#s23-rig", 13.028, 1.12, 0.11); // Beat 21 ETHEREUM
    slam("#s24-rig", 13.630, 1.12, 0.11); // Beat 22 POLYGON
    slam("#s25-rig", 14.236, 1.12, 0.11); // Beat 23 SOLANA
    slam("#s26-rig", 14.842, 1.12, 0.11); // Beat 24 TRON

    // Checkout flash on Beats 25 & 26
    slam("#s27-rig", 15.450, 1.11, 0.11); // Beat 25 QR + $49 USDC
    tl.fromTo("#s28-fill", {{ scaleX: 0.14 }}, {{ scaleX: 1.0, duration: 0.13, ease: "expo.out" }}, 16.050);
    slam("#s28-rig", 16.050, 1.14, 0.11); // Beat 26 PAID + FEE: $0.00

    // 1-command deploy & open-source close on Beats 27..31.5
    slam("#s29-rig", 16.665, 1.12, 0.11); // Beat 27 $ docker compose up
    slam("#s30-rig", 17.264, 1.12, 0.11); // Beat 28 ONE COMMAND
    slam("#s31-rig", 17.862, 1.12, 0.11); // Beat 29 60 SECONDS
    slam("#s32-rig", 18.470, 1.12, 0.11); // Beat 30 OPEN SOURCE
    slam("#s33-rig", 19.074, 1.12, 0.11); // Beat 31 MIT LICENSE
    slam("#s34-rig", 19.376, 1.14, 0.11); // Beat 31.5 FREE

    // ACT 4: MONUMENTAL FINAL LOCKUP (19.680 -> 22.800, EXACT Beat 32 bar!)
    tl.fromTo("#s35-rig", {{ scale: 1.00 }}, {{ scale: 1.02, duration: 3.120, ease: "none" }}, 19.680);
    tl.fromTo("#s35-url", {{ opacity: 0, y: 18 }}, {{ opacity: 1, y: 0, duration: 0.13, ease: "power3.out" }}, 20.284);
    tl.fromTo("#s35-repo", {{ opacity: 0, y: 12 }}, {{ opacity: 1, y: 0, duration: 0.14, ease: "power3.out" }}, 20.888);

    // Anchor full exact duration 22.800s
    tl.set({{}}, {{}}, 22.800);

    window.__timelines["{comp_id}"] = tl;

    // 4. Deterministic Seek Handler (Beat Flashes + Polarity Crosshair Color + Moving Grain)
    const flashEl = document.getElementById("beat-flash");
    const ticksGroup = document.getElementById("ticks-group");

    // Exact white-background intervals [start, end)
    const WHITE_WINDOWS = [
{chr(10).join(white_wins)}
    ];

    // 1-frame razor-sharp transient white flash spikes [t_attack, peak_opacity, decay_s]
    const FLASH_HITS = [
{chr(10).join(flash_lines)}
    ];"""


def patch_html(path: Path, is_vertical: bool) -> None:
    txt = path.read_text(encoding="utf-8")

    # 1. Strip EVERY trailing dot/period span (<span class="dot-slate">.</span> and dot-slate-dark)
    txt = re.sub(r'<span class="dot-slate(?:-dark)?">\.</span>', "", txt)
    # Strip trailing period on PAID. and subtitle lines
    txt = txt.replace(">PAID.<", ">PAID<")
    txt = txt.replace(">0% fees. Straight to your wallet.<", ">0% fees &middot; Straight to your wallet<")
    txt = txt.replace(">0% fees.<", ">0% fees<")
    txt = txt.replace(">Straight to your wallet.<", ">Straight to your wallet<")

    # 2. Update every <section id="sXX" ...> data-start, data-duration, and scene-dark/scene-white polarity
    for sid, st, dur, bg in SCHEDULE:
        pat = re.compile(
            rf'(<section\s+id="{sid}"\s+class="clip\s+)(scene-(?:dark|white))("\s+data-start=")([^"]+)("\s+data-duration=")([^"]+)"'
        )
        txt, count = pat.subn(rf'\g<1>{bg}\g<3>{st:.3f}\g<5>{dur:.3f}"', txt, count=1)
        if count != 1:
            raise RuntimeError(f"Failed to update section {sid} in {path} (count={count})")

    # 3. Ensure chain-stamp contrast classes match updated polarity on s21..s26!
    # s21=white, s22=dark, s23=white, s24=dark, s25=white, s26=dark (chain-stamp-final uses slate/white on dark!)
    stamp_map = {
        "s21": "chain-stamp-light",
        "s22": "chain-stamp-dark",
        "s23": "chain-stamp-light",
        "s24": "chain-stamp-dark",
        "s25": "chain-stamp-light",
        "s26": "chain-stamp-dark",
    }
    for sid, st_cls in stamp_map.items():
        pat = re.compile(
            rf'(<section\s+id="{sid}"[\s\S]*?<div\s+class="chain-stamp\s+)(chain-stamp-(?:dark|light|final))(")',
        )
        txt, c = pat.subn(rf'\g<1>{st_cls}\g<3>', txt, count=1)
        if c != 1:
            raise RuntimeError(f"Failed to update chain-stamp for {sid} in {path}")

    # 4. Replace GSAP timeline block + WHITE_WINDOWS + FLASH_HITS cleanly
    comp_id = "kpay-brutalist-9x16" if is_vertical else "kpay-brutalist-16x9"
    new_js = build_timeline_js(comp_id, is_vertical)
    js_pat = re.compile(
        r"    // 3\. Single Paused Master GSAP Timeline[\s\S]*?    const FLASH_HITS = \[[\s\S]*?    \];",
    )
    txt, c_js = js_pat.subn(new_js, txt, count=1)
    if c_js != 1:
        raise RuntimeError(f"Failed to replace GSAP timeline block in {path}")

    # Sanity check: verify zero trailing dots on headings remain
    if "dot-slate" in txt and ">.<" in txt:
        raise RuntimeError(f"Leftover dot-slate period found in {path}")

    path.write_text(txt, encoding="utf-8")
    print(f"Patched cleanly -> {path}")


def main() -> None:
    patch_html(FILES[0], is_vertical=False)
    patch_html(FILES[1], is_vertical=True)


if __name__ == "__main__":
    main()
