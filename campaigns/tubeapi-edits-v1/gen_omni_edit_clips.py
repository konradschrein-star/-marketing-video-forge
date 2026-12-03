#!/usr/bin/env python3
"""Generate 10 unmistakable dynamic Omni 1.2 Flash spectacle clips for TubeAPI.io Viral Edits v1.

Every shot is engineered specifically to showcase what ONLY Omni 1.2 Flash excels at:
- Impossible continuous FPV camera dives & orbital whips
- Hyper-real fluid/water/glass/spark physics at 1000fps-to-realtime speed ramps
- Cohesive dark luxury color palette (obsidian charcoal #08090A + cool silver-slate highlights + crisp metallic sparks)
- ZERO static talking heads, ZERO Veo-style slow pans, ZERO neon purple/cyan slop, ZERO logos/watermarks/text.
"""
from __future__ import annotations

import concurrent.futures
import json
import subprocess
import sys
from pathlib import Path
from typing import Any

ROOT = Path(r"C:\Projekte\marketing-video-forge")
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from tools.vps_cinema_gen import generate_video_i2v

EDITS_DIR = Path(__file__).resolve().parent
CLIPS_DIR = EDITS_DIR / "clips"
QA_DIR = EDITS_DIR / "qa"

STYLE_TAIL = (
    "Shot on IMAX 65mm anamorphic digital cinema, dark obsidian shadows with subtle cool slate-blue rim light "
    "and crisp metallic specular highlights, hyper-realistic fluid motion physics, dramatic dynamic camera movement, "
    "zero neon purple or cyan, no text, no logos, no watermark, no subtitles."
)

OMNI_JOBS: list[dict[str, str]] = [
    {
        "name": "oe01_fpv_hypercar_tunnel",
        "prompt": (
            "Relentless high-speed FPV cinema drone diving off a rain-slicked midnight concrete overpass straight behind "
            "a matte-black carbon hypercar drifting sideways into a brutalist dark tunnel, roaring mist rooster-tails "
            "and molten titanium sparks erupting off the rear diffuser across wet asphalt reflections, exhilarating "
            "continuous acceleration and aggressive banking camera whip. " + STYLE_TAIL
        ),
    },
    {
        "name": "oe02_samurai_rain_clash",
        "prompt": (
            "Explosive dynamic 360-degree orbital camera whip sweeping around a dark-armored lone swordsman on a "
            "rain-drenched brutalist rooftop overlooking a foggy midnight metropolis, drawing a brushed-steel katana "
            "in a blinding flash as thousands of heavy raindrops freeze mid-air and shatter outward in a violent shockwave "
            "of crisp silver sparks and mist. " + STYLE_TAIL
        ),
    },
    {
        "name": "oe03_orbital_drop_atmosphere",
        "prompt": (
            "Continuous unbroken high-velocity camera dive plunging straight down from silent low-Earth orbit past a "
            "sleek matte-black titanium orbital ring, ripping through glowing slate-blue atmospheric shockwaves and "
            "towering dark storm clouds toward a sprawling midnight obsidian coastline far below, breathless kinetic "
            "speed and immense cinematic scale. " + STYLE_TAIL
        ),
    },
    {
        "name": "oe04_glass_monolith_shatter",
        "prompt": (
            "Hyper-kinetic forward cinema dolly smashing straight through a towering matte-black smoked obsidian glass "
            "monolith standing in a dark flooded gallery, exploding outward in razor-sharp 1000fps crystalline shards "
            "catching crisp silver and cool slate-blue rim light as shockwave ripples race across the black water floor. "
            + STYLE_TAIL
        ),
    },
    {
        "name": "oe05_stealth_jet_canyon",
        "prompt": (
            "Thrilling low-altitude wingman chase camera skimming twenty feet above jagged wet black basalt canyon walls "
            "as a matte-charcoal stealth delta fighter jet snaps into a sharp inverted barrel roll, igniting fierce "
            "silver-blue afterburner shock diamonds that slice vapor cones through freezing twilight fog. " + STYLE_TAIL
        ),
    },
    {
        "name": "oe06_f1_midnight_chicane",
        "prompt": (
            "Aggressive ground-level trackside whip-pan locked inches above rain-soaked dark tarmac as a matte-carbon "
            "Formula 1 car rockets through a brutalist midnight tunnel chicane at 200 mph, kicking up dense illuminated "
            "rain spray and violent cascades of white-hot skid-block sparks streaming directly past the camera lens. "
            + STYLE_TAIL
        ),
    },
    {
        "name": "oe07_skyline_parkour_leap",
        "prompt": (
            "Seamless dynamic trailing action camera racing beside a silhouetted dark-coat runner sprinting across a "
            "rain-slicked glass skyscraper roof ledge at blue hour and launching into a breathtaking leap across a vast "
            "misty canyon between monumental dark steel towers, wind-whipped coat physics and dizzying vertical depth. "
            + STYLE_TAIL
        ),
    },
    {
        "name": "oe08_obsidian_wave_barrel",
        "prompt": (
            "Monumental high-speed water-housing tracking camera racing straight inside the collapsing barrel of a "
            "colossal pitch-black North Atlantic storm wave curling beneath slate-blue lightning clouds, turbulent "
            "translucent black water walls, explosive foam mist and raw natural kinetic power. " + STYLE_TAIL
        ),
    },
    {
        "name": "oe09_titanium_foundry_forge",
        "prompt": (
            "Continuous sweeping robotic-arm cinema camera flying straight through a vast shadowy aerospace foundry as "
            "a massive crucible pours blinding molten white-gold titanium into a machined obsidian mold, violent ember "
            "showers and billowing steam erupting dynamically across deep charcoal shadows. " + STYLE_TAIL
        ),
    },
    {
        "name": "oe10_chess_king_shatter",
        "prompt": (
            "Hyper-dynamic rapid whip-zoom camera diving straight down onto a minimalist black-glass chessboard as a "
            "heavy brushed-steel king slams down onto the center square, shattering the dark glass board beneath it into "
            "explosive radiating fracture webs and slow-motion airborne crystal dust. " + STYLE_TAIL
        ),
    },
]


def render_clip_strip(clips: list[Path], out_jpg: Path) -> None:
    """Build one clean visual audit contact sheet showing 3 frames (1.5s, 4.0s, 6.5s) from every generated clip."""
    from PIL import Image, ImageDraw

    rows: list[Image.Image] = []
    tw, th = 480, 270
    for clip in clips:
        thumbs: list[Image.Image] = []
        for ts in (1.5, 4.0, 6.5):
            raw = subprocess.check_output(
                [
                    "ffmpeg", "-v", "error", "-ss", f"{ts:.2f}", "-i", str(clip),
                    "-frames:v", "1", "-vf", f"scale={tw}:{th}:force_original_aspect_ratio=increase,crop={tw}:{th}",
                    "-f", "image2pipe", "-vcodec", "png", "pipe:1",
                ]
            )
            from io import BytesIO
            im = Image.open(BytesIO(raw)).convert("RGB")
            d = ImageDraw.Draw(im)
            d.rectangle([0, 0, 290, 26], fill=(8, 9, 10))
            d.text((8, 6), f"{clip.stem} @ {ts:.1f}s", fill=(247, 247, 248))
            thumbs.append(im)
        row = Image.new("RGB", (tw * 3, th), (8, 9, 10))
        for idx, t in enumerate(thumbs):
            row.paste(t, (idx * tw, 0))
        rows.append(row)
    if not rows:
        return
    sheet = Image.new("RGB", (tw * 3, th * len(rows)), (8, 9, 10))
    for i, r in enumerate(rows):
        sheet.paste(r, (0, i * th))
    out_jpg.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out_jpg, quality=88)


def main() -> None:
    CLIPS_DIR.mkdir(parents=True, exist_ok=True)
    QA_DIR.mkdir(parents=True, exist_ok=True)
    only = set(sys.argv[1:]) if len(sys.argv) > 1 else None
    jobs = [j for j in OMNI_JOBS if not only or j["name"] in only]

    print(f"[omni-edits] Generating {len(jobs)} dynamic Omni 1.2 Flash clips (concurrency=3)...", flush=True)
    results: list[dict[str, Any]] = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as ex:
        futs = [
            ex.submit(
                generate_video_i2v,
                j["name"],
                j["prompt"],
                CLIPS_DIR / f"{j['name']}.mp4",
                None,
                None,
                "16:9",
                8,
                "omni-1.2-flash",
                3,
            )
            for j in jobs
        ]
        for f in concurrent.futures.as_completed(futs):
            res = f.result()
            results.append(res)
            print("  CLIP:", json.dumps(res), flush=True)

    ok_clips = sorted(CLIPS_DIR.glob("oe*.mp4"))
    failed = [r for r in results if not r.get("ok")]
    if ok_clips:
        sheet = QA_DIR / "omni_clips_audit_sheet.jpg"
        render_clip_strip(ok_clips, sheet)
        print(f"[omni-edits] Saved clip audit sheet -> {sheet} ({len(ok_clips)} clips)", flush=True)
    if failed:
        print(f"[omni-edits] WARNING: {len(failed)} clip(s) failed: {[r.get('name') for r in failed]}", flush=True)
        sys.exit(1)
    print(f"[omni-edits] All {len(ok_clips)} dynamic Omni 1.2 Flash clips ready!", flush=True)


if __name__ == "__main__":
    main()
