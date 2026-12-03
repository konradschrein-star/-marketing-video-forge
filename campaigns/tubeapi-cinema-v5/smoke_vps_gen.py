#!/usr/bin/env python3
"""Smoke-test Nano Banana Pro Master Room Anchor + referenceImages angle + Omni 1.2 I2V on VPS1."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(r"C:\Projekte\marketing-video-forge")
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from tools.vps_cinema_gen import generate_image, generate_video_i2v

OUT = ROOT / "campaigns" / "tubeapi-cinema-v5" / "keyframes" / "boardroom"
OUT.mkdir(parents=True, exist_ok=True)

# 1. Master Room Anchor for Cinema Ad A ("The Boardroom Audit") — Roger Deakins architectural lock
anchor_prompt = (
    "Live-action 35mm cinema film still, ARRI Alexa Mini LF anamorphic 35mm lens, Roger Deakins lighting, "
    "wide architectural establishing shot of ONE private Manhattan executive boardroom at night during rain. "
    "EXACT FIXED ROOM ARCHITECTURE: dark fluted American walnut wood-paneled walls on back and right; "
    "tall arched floor-to-ceiling steel-mullioned rain-streaked glass window on the LEFT showing soft cool blue-grey Manhattan city bokeh; "
    "long polished dark walnut conference table running down the center; ONE antique brass green-shaded banker lamp glowing warm amber on the right corner of the table; "
    "heavy double walnut doors centered on the far back wall; sleek brushed dark steel espresso tray on table. "
    "CAST SEATED AT TABLE: at the far head of the table sits a commanding silver-haired 58-year-old executive man in a tailored charcoal wool three-piece suit, crisp white shirt, dark slate silk tie, trimmed silver beard (calm, intense); "
    "seated on the right foreground side of the table facing him is an anxious 32-year-old creative director man in a slim black turtleneck and dark blazer with a matte black laptop open in front of him; "
    "standing quietly near the back walnut door in shadow is a sharp 40-year-old CFO woman in a tailored charcoal structured blazer holding a slim slate tablet. "
    "Photorealistic prestige HBO Succession / A24 cinematography, rich shadow depth, subtle natural 35mm film grain, zero text, zero logos, zero watermarks."
)

print("1) Generating Master Room Anchor (nano-banana-pro)...", flush=True)
r1 = generate_image("a_master_room", anchor_prompt, OUT / "a_master_room.png", aspect_ratio="16:9", model="nano-banana-pro")
print("ANCHOR:", json.dumps(r1), flush=True)
if not r1.get("ok"):
    raise SystemExit(1)

# 2. Shot 1 conditioned on Master Room Anchor — tight over-the-shoulder / medium on Creative Director
shot1_prompt = (
    "Live-action 35mm cinema still INSIDE THE EXACT SAME dark fluted walnut boardroom shown in the reference image. "
    "Maintain 100% spatial continuity: exact same tall arched rain-streaked steel-mullioned window on left with cool blue-grey city bokeh, "
    "exact same dark fluted walnut wood walls, exact same antique brass green-shaded banker lamp glowing warm amber on the walnut conference table, "
    "exact same brushed dark steel espresso tray. "
    "CAMERA ANGLE: Medium close-up at eye level on the anxious 32-year-old creative director man in the black turtleneck and dark blazer seated at the dark walnut table, "
    "slightly angled toward the head of the table, leaning forward nervously with his open matte black laptop and a thick white agency invoice folder beside his hand, "
    "mouth slightly tense as he prepares to speak. Soft over-the-shoulder foreground bokeh of the silver-haired executive's charcoal suit shoulder on extreme frame left. "
    "Exact same ARRI Alexa Mini LF 50mm lens, Roger Deakins chiaroscuro lighting, natural skin texture, 35mm film grain, zero text, zero watermarks."
)

print("2) Generating Shot 1 locked to Master Room Anchor (referenceImages)...", flush=True)
r2 = generate_image(
    "a_01_start",
    shot1_prompt,
    OUT / "a_01_start.png",
    aspect_ratio="16:9",
    model="nano-banana-pro",
    reference_images=[OUT / "a_master_room.png"],
)
print("SHOT1:", json.dumps(r2), flush=True)
