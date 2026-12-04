#!/usr/bin/env python3
"""Generate 8 bespoke slow-motion gallery-white & slate-blue cinema clips via VPS1 Omni 1.2 Flash.

Designed strictly to avoid generic AI-slop imagery:
- Real physical materials (matte white porcelain/marble, brushed slate-blue anodized aluminum,
  optical glass, real human hands, real watchmaker mechanics, real cotton paper & ink).
- True slow-motion photography (120fps to 1000fps feel), ARRI Alexa 65 / Kodak Vision3 50D daylight.
- Zero glowing holograms, zero neon/cyan/purple, zero sci-fi HUDs, zero AI robot faces, zero text.
"""
from __future__ import annotations

import concurrent.futures
import json
import subprocess
import sys
from io import BytesIO
from pathlib import Path
from typing import Any

ROOT = Path(r"C:\Projekte\marketing-video-forge")
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from tools.vps_cinema_gen import generate_video_i2v

BASE_DIR = Path(__file__).resolve().parent
CLIPS_DIR = BASE_DIR / "clips"
QA_DIR = BASE_DIR / "qa"

STYLE_TAIL = (
    "True slow-motion cinema photography shot on ARRI Alexa 65 with Zeiss Master Prime lens, "
    "crisp gallery-white daylight studio with refined brushed slate-blue accents, authentic optical "
    "depth of field and natural Kodak Vision3 50D film grain, physically grounded real-world cinematography, "
    "zero neon, zero cyan, zero purple, zero sci-fi holograms, no text, no logos, no watermark, no subtitles."
)

SLOWMO_JOBS: list[dict[str, str]] = [
    {
        "name": "sm01_human_hand_mouse_slowmo",
        "prompt": (
            "Ultra-slow-motion 120fps close-up macro studio shot of a real human hand resting naturally on a "
            "minimalist matte-white aluminum ergonomic computer mouse on a pale architectural concrete desk, "
            "the hand glides in a gentle natural arc as the index finger softly presses the left button with "
            "lifelike micro-motion, soft northern window daylight, muted slate-blue architectural panel softly "
            "blurred in background. " + STYLE_TAIL
        ),
    },
    {
        "name": "sm02_watchmaker_precision_slowmo",
        "prompt": (
            "Ultra-slow-motion 240fps extreme macro cinema shot of fine brushed steel watchmaker tweezers "
            "lowering a precision slate-blue anodized titanium balance wheel into a minimalist matte-white "
            "ceramic mechanical housing, microscopic dust motes suspended in crisp studio daylight, razor-thin "
            "optical bokeh, serene Swiss horology craftsmanship. " + STYLE_TAIL
        ),
    },
    {
        "name": "sm03_mechanical_keys_slowmo",
        "prompt": (
            "Ultra-slow-motion 240fps low-angle side-profile macro shot of real human fingertips gliding naturally "
            "across minimalist matte-white sculpted mechanical keyboard keycaps with muted slate-blue accent keys, "
            "subtle rhythmic finger rollover depression and crisp mechanical key travel over an ivory aluminum deck, "
            "bright soft gallery shadows. " + STYLE_TAIL
        ),
    },
    {
        "name": "sm04_glass_prism_shatter_slowmo",
        "prompt": (
            "Ultra-slow-motion 1000fps Phantom Flex4K high-speed studio shot in a bright sunlit white concrete gallery "
            "as a rigid matte-black steel arrow snaps straight into a thick frosted slate-blue architectural glass block, "
            "fracturing cleanly into suspended crystal shards drifting weightlessly in bright daylight air. "
            + STYLE_TAIL
        ),
    },
    {
        "name": "sm05_white_atrium_glide_slowmo",
        "prompt": (
            "Slow majestic cinema steadicam gliding forward through a monumental minimalist white travertine marble "
            "and brushed slate-blue steel architectural atrium, tall crisp beams of morning sunlight sweeping across "
            "clean geometric columns and a calm reflective white stone floor, breathtaking quiet luxury scale. "
            + STYLE_TAIL
        ),
    },
    {
        "name": "sm06_ink_pen_arc_slowmo",
        "prompt": (
            "Ultra-slow-motion 240fps overhead macro cinema shot of a brushed slate-blue steel fountain pen nib "
            "gliding in one fluid organic curved arc across thick white cotton archival paper, crisp deep slate-blue "
            "ink flowing smoothly across textured paper fibers in clean natural studio light. " + STYLE_TAIL
        ),
    },
    {
        "name": "sm07_slate_ink_crown_slowmo",
        "prompt": (
            "Ultra-slow-motion 500fps high-speed macro cinema shot of a single heavy drop of deep slate-blue liquid "
            "falling into a shallow crystal-clear water basin resting over white Carrara marble, blooming into a "
            "sculptural translucent glass crown and pristine concentric ripples in bright studio daylight. "
            + STYLE_TAIL
        ),
    },
    {
        "name": "sm08_swiss_vault_monolith_slowmo",
        "prompt": (
            "Slow poised cinema dolly gliding smoothly down a spotless sunlit white-walled Swiss architectural data "
            "gallery lined with minimalist brushed slate-blue anodized aluminum monolithic blades, clean geometric "
            "daylight skylight reflections across matte white stone, calm monumental engineering authority. "
            + STYLE_TAIL
        ),
    },
]


def render_clip_strip(clips: list[Path], out_jpg: Path) -> None:
    """Build one clean visual audit contact sheet showing 3 frames (1.5s, 4.0s, 6.5s) from every clip."""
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
            im = Image.open(BytesIO(raw)).convert("RGB")
            d = ImageDraw.Draw(im)
            d.rectangle([0, 0, 310, 26], fill=(252, 252, 252))
            d.text((8, 6), f"{clip.stem} @ {ts:.1f}s", fill=(10, 10, 11))
            thumbs.append(im)
        row = Image.new("RGB", (tw * 3, th), (252, 252, 252))
        for idx, t in enumerate(thumbs):
            row.paste(t, (idx * tw, 0))
        rows.append(row)
    if not rows:
        return
    sheet = Image.new("RGB", (tw * 3, th * len(rows)), (252, 252, 252))
    for i, r in enumerate(rows):
        sheet.paste(r, (0, i * th))
    out_jpg.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out_jpg, quality=88)


def main() -> None:
    CLIPS_DIR.mkdir(parents=True, exist_ok=True)
    QA_DIR.mkdir(parents=True, exist_ok=True)
    only = set(sys.argv[1:]) if len(sys.argv) > 1 else None
    jobs = [j for j in SLOWMO_JOBS if not only or j["name"] in only]

    print(f"[slowmo-media] Generating {len(jobs)} slow-mo gallery-white/slate-blue Omni 1.2 clips (concurrency=3)...", flush=True)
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

    ok_clips = sorted(CLIPS_DIR.glob("sm*.mp4"))
    failed = [r for r in results if not r.get("ok")]
    if ok_clips:
        sheet = QA_DIR / "slowmo_clips_audit_sheet.jpg"
        render_clip_strip(ok_clips, sheet)
        print(f"[slowmo-media] Saved clip audit sheet -> {sheet} ({len(ok_clips)} clips)", flush=True)
    if failed:
        print(f"[slowmo-media] WARNING: {len(failed)} clip(s) failed: {[r.get('name') for r in failed]}", flush=True)
        sys.exit(1)
    print(f"[slowmo-media] All {len(ok_clips)} slow-mo clips ready!", flush=True)


if __name__ == "__main__":
    main()
