#!/usr/bin/env python3
"""Generate 100% Single-Room Reference-Locked Keyframe Packs for Cinema Ad A (Boardroom) & Cinema Ad B (Penthouse).

Every camera angle is conditioned via `nano-banana-pro` `referenceImages` on the single Master Room Anchor
so walls, windows, lighting, props, and actors NEVER change between cuts.
Builds visual continuity contact sheets (`qa/boardroom_keyframes_sheet.jpg`, `qa/penthouse_keyframes_sheet.jpg`)
for mandatory visual inspection BEFORE any Omni 1.2 I2V video generation runs.
"""
from __future__ import annotations

import concurrent.futures
import json
import sys
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(r"C:\Projekte\marketing-video-forge")
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from tools.vps_cinema_gen import generate_image

V5 = ROOT / "campaigns" / "tubeapi-cinema-v5"
KF_A = V5 / "keyframes" / "boardroom"
KF_B = V5 / "keyframes" / "penthouse"
QA = V5 / "qa"
KF_A.mkdir(parents=True, exist_ok=True)
KF_B.mkdir(parents=True, exist_ok=True)
QA.mkdir(parents=True, exist_ok=True)


def make_sheet(items: list[tuple[str, Path]], out_jpg: Path, cols: int = 3) -> None:
    existing = [(lbl, p) for lbl, p in items if p.exists()]
    if not existing:
        return
    rows = (len(existing) + cols - 1) // cols
    tw, th = 640, 360
    sheet = Image.new("RGB", (cols * tw, rows * th), (8, 9, 10))
    draw = ImageDraw.Draw(sheet)
    for idx, (lbl, p) in enumerate(existing):
        im = Image.open(p).convert("RGB").resize((tw, th), Image.Resampling.LANCZOS)
        r, c = divmod(idx, cols)
        sheet.paste(im, (c * tw, r * th))
        draw.rectangle([c * tw + 10, r * th + 10, c * tw + 240, r * th + 38], fill=(8, 9, 10))
        draw.text((c * tw + 18, r * th + 18), lbl, fill=(163, 182, 203))
    sheet.save(out_jpg, quality=92)
    print(f"[sheet] Saved {out_jpg}", flush=True)


def build_boardroom_pack() -> None:
    anchor = KF_A / "a_master_room.png"
    shot1 = KF_A / "a_01_start.png"
    assert anchor.exists() and shot1.exists(), "Run smoke_vps_gen.py first for a_master_room & a_01_start"

    room_lock = (
        "Live-action 35mm cinema still INSIDE THE EXACT SAME dark fluted American walnut Manhattan boardroom "
        "shown in the reference image. 100% spatial continuity: exact same tall arched rain-streaked steel-mullioned "
        "window on frame left with cool Slate Blue night skyline bokeh, exact same dark fluted walnut wood walls and "
        "double walnut paneled doors with brass handles, exact same long polished dark walnut conference table, "
        "exact same antique green-shaded brass banker lamp glowing warm amber on the right corner of the table. "
        "ARRI Alexa Mini LF anamorphic 50mm lens, Roger Deakins chiaroscuro lighting, natural skin texture, subtle 35mm film grain, "
        "zero text, zero watermarks."
    )

    jobs_wave1 = [
        (
            "a_02_start",
            f"{room_lock} "
            "CAMERA ANGLE: Medium shot looking down the walnut table directly at the commanding 58-year-old silver-haired "
            "executive Chairman (exact same man from reference: trimmed silver beard, charcoal wool three-piece suit, crisp white shirt, "
            "dark slate silk tie, folded white pocket square) seated centered at the head of the table directly in front of the double walnut doors. "
            "The arched rain window casts cool Slate Blue edge-light across the left side of his face; the warm green-shaded brass banker lamp "
            "sits softly out of focus in the foreground right edge. Standing softly out of focus behind him near the right walnut paneling is the "
            "40-year-old CFO woman in her charcoal blazer holding her slim slate tablet. Chairman's hands rest calmly clasped on the walnut table, "
            "calm cold eyebrow raised as he begins to speak.",
            KF_A / "a_02_start.png",
            [anchor],
        ),
        (
            "a_03_start",
            f"{room_lock} "
            "CAMERA ANGLE: Medium close-up on the sharp 40-year-old CFO woman (exact same woman from reference: dark hair pulled back neatly, "
            "tailored structured charcoal blazer over dark top, holding a slim matte dark slate tablet in both hands) standing calmly near the "
            "dark fluted walnut double doors on the back wall of the exact same boardroom. Subtle warm amber spill from the green banker lamp on "
            "one side, cool blue-grey rain window reflection across the dark walnut paneling behind her. She looks calmly toward the right side of "
            "the conference table with composed precision, ready to speak.",
            KF_A / "a_03_start.png",
            [anchor],
        ),
    ]

    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as ex:
        futs = [ex.submit(generate_image, n, p, out, "16:9", "nano-banana-pro", refs) for n, p, out, refs in jobs_wave1]
        for f in concurrent.futures.as_completed(futs):
            print("  BOARDROOM W1:", json.dumps(f.result()), flush=True)

    # Wave 2: tight reaction close-ups locked to BOTH master room AND character's own angle!
    jobs_wave2 = [
        (
            "a_04_start",
            f"{room_lock} "
            "CAMERA ANGLE: Tighter dramatic 65mm close-up on the anxious 32-year-old creative director man (exact same man from references: "
            "dark short hair, black turtleneck, dark blazer) seated in his exact same spot at the dark walnut conference table. "
            "His open matte black laptop and white paper invoice folder sit on the walnut table in front of him, the glowing green-shaded brass "
            "banker lamp softly blurred in foreground right, tall arched rain window behind left. Pale, stunned expression, mouth slightly open "
            "in quiet panic as he looks across the table toward the Chairman.",
            KF_A / "a_04_start.png",
            [anchor, shot1],
        ),
        (
            "a_05_start",
            f"{room_lock} "
            "CAMERA ANGLE: Tight commanding 65mm close-up on the 58-year-old silver-haired Chairman (exact same man from references: "
            "trimmed silver beard, charcoal wool three-piece suit, crisp white shirt, dark slate tie, white pocket square) seated centered "
            "at the head of the dark walnut table directly in front of the double walnut doors. Cool Slate Blue rain light catches his silver hair "
            "and left cheekbone; warm dark walnut paneling behind him. A slim black leather folio lies open on the dark table in front of him "
            "with his right hand resting poised on its cover, delivering a cold decisive verdict with an unblinking gaze.",
            KF_A / "a_05_start.png",
            [anchor, KF_A / "a_02_start.png"],
        ),
    ]

    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as ex:
        futs = [ex.submit(generate_image, n, p, out, "16:9", "nano-banana-pro", refs) for n, p, out, refs in jobs_wave2]
        for f in concurrent.futures.as_completed(futs):
            print("  BOARDROOM W2:", json.dumps(f.result()), flush=True)

    make_sheet(
        [
            ("MASTER ROOM", anchor),
            ("SHOT 01: Liam pitch", KF_A / "a_01_start.png"),
            ("SHOT 02: Chairman stare", KF_A / "a_02_start.png"),
            ("SHOT 03: CFO numbers", KF_A / "a_03_start.png"),
            ("SHOT 04: Liam panic", KF_A / "a_04_start.png"),
            ("SHOT 05: Chairman verdict", KF_A / "a_05_start.png"),
        ],
        QA / "boardroom_keyframes_sheet.jpg",
    )


def build_penthouse_pack() -> None:
    anchor = KF_B / "b_master_room.png"
    anchor_prompt = (
        "Live-action 35mm cinema still, ARRI Alexa Mini LF anamorphic 35mm lens, A24 / Ex Machina / Apple Films architectural cinematography. "
        "Wide establishing shot of ONE serene dark minimalist brutalist penthouse creative studio at blue hour overlooking a misty rain-washed "
        "cool Slate Blue (#7A94B0) metropolis skyline. "
        "EXACT FIXED ROOM ARCHITECTURE: floor-to-ceiling frameless dark-steel glass window wall spanning the ENTIRE LEFT side showing soft cool "
        "Slate Blue twilight skyscrapers and faint rain droplets; smooth dark charcoal board-formed architectural concrete back wall with ONE recessed "
        "horizontal warm tungsten ceiling cove strip; ONE monolithic matte black basalt studio desk in center; ONE ultra-thin brushed dark-aluminum "
        "cinema reference monitor angled slightly toward the seated chair displaying abstract dark monochrome cinema frames (zero readable text); "
        "ONE sleek matte black minimalist architectural linear desk lamp casting warm focused light across the black basalt desk. "
        "CAST IN ROOM: Seated in a black leather Eames lounge-style office chair on the left side of the desk is a 38-year-old commercial film director man "
        "(short dark salt-and-pepper hair, light stubble, tailored matte black architectural overshirt, silver watch) looking tiredly at a paper budget sheet on the desk; "
        "standing calmly on the right side behind the desk leaning lightly with one hand near a slim dark aluminum keyboard is a sharp 34-year-old female producer "
        "(dark hair in sleek low bun, fitted cool slate-grey cashmere crewneck sweater, tailored charcoal trousers). "
        "Quiet luxury color grade: deep obsidian shadows, cool Slate Blue twilight ambience, warm tungsten desk accent, subtle 35mm film grain, zero text, zero logos, zero watermarks."
    )

    print("Generating Penthouse Master Room Anchor...", flush=True)
    r_anchor = generate_image("b_master_room", anchor_prompt, anchor, "16:9", "nano-banana-pro")
    print("  PENTHOUSE ANCHOR:", json.dumps(r_anchor), flush=True)
    if not r_anchor.get("ok"):
        raise RuntimeError(f"Penthouse anchor failed: {r_anchor}")

    room_lock = (
        "Live-action 35mm cinema still INSIDE THE EXACT SAME minimalist dark concrete and glass blue-hour penthouse studio "
        "shown in the reference image. 100% spatial continuity: exact same floor-to-ceiling frameless glass wall on left overlooking "
        "cool Slate Blue twilight city skyline, exact same smooth dark charcoal board-formed concrete back wall with subtle warm ceiling cove strip, "
        "exact same monolithic matte black basalt desk, exact same brushed dark-aluminum cinema monitor and sleek matte black linear desk lamp. "
        "ARRI Alexa Mini LF anamorphic 50mm lens, A24 quiet-luxury lighting, natural skin texture, subtle 35mm film grain, zero text, zero logos, zero watermarks."
    )

    shots_w1 = [
        (
            "b_01_start",
            f"{room_lock} "
            "CAMERA ANGLE: Medium close-up on the 38-year-old commercial director man (exact same man from reference: short dark salt-and-pepper hair, "
            "light stubble, matte black architectural overshirt, silver watch) seated in his black leather chair at the monolithic black basalt desk. "
            "Floor-to-ceiling cool Slate Blue twilight skyline glass wall directly behind him on frame left; warm linear desk lamp illuminating a white "
            "paper production budget sheet in his hands on the black desk; brushed dark-aluminum monitor edge visible foreground right. Tired, frustrated "
            "expression looking up toward the producer across the desk as he begins speaking.",
            KF_B / "b_01_start.png",
            [anchor],
        ),
        (
            "b_02_start",
            f"{room_lock} "
            "CAMERA ANGLE: Medium over-the-shoulder shot looking past the director's black-overshirt shoulder (soft foreground left bokeh) toward the "
            "sharp 34-year-old female producer (exact same woman from reference: dark hair in sleek low bun, fitted cool slate-grey cashmere crewneck) "
            "standing composed behind the monolithic black basalt desk against the smooth dark charcoal board-formed concrete wall with warm cove strip. "
            "The sleek matte black architectural desk lamp glows beside her; her right index finger rests poised over a single key on the slim dark keyboard "
            "beside the brushed-aluminum cinema monitor. Confident, understated poise as she prepares to speak.",
            KF_B / "b_02_start.png",
            [anchor],
        ),
    ]

    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as ex:
        futs = [ex.submit(generate_image, n, p, out, "16:9", "nano-banana-pro", refs) for n, p, out, refs in shots_w1]
        for f in concurrent.futures.as_completed(futs):
            print("  PENTHOUSE W1:", json.dumps(f.result()), flush=True)

    shots_w2 = [
        (
            "b_03_start",
            f"{room_lock} "
            "CAMERA ANGLE: Tight 65mm reaction close-up on the 38-year-old commercial director man (exact same man from references: dark salt-and-pepper hair, "
            "light stubble, matte black architectural overshirt) seated at the black basalt desk. Soft cool Slate Blue reflection from the cinema monitor "
            "catches his eyes as he leans forward toward the screen in genuine quiet astonishment, the floor-to-ceiling twilight city skyline softly out of focus "
            "behind frame left, warm desk lamp edge glow on his right shoulder.",
            KF_B / "b_03_start.png",
            [anchor, KF_B / "b_01_start.png"],
        ),
        (
            "b_04_start",
            f"{room_lock} "
            "CAMERA ANGLE: Tight composed 65mm close-up on the 34-year-old female producer (exact same woman from references: dark hair in sleek low bun, "
            "fitted cool slate-grey cashmere crewneck) leaning subtly forward with one hand resting on the matte black basalt desk. Soft warm tungsten edge light "
            "from the linear desk lamp and cool Slate Blue blue-hour ambient light from the glass window wall behind her; smooth dark architectural concrete wall "
            "softly blurred behind. Subtle confident half-smile, speaking cleanly with authority.",
            KF_B / "b_04_start.png",
            [anchor, KF_B / "b_02_start.png"],
        ),
    ]

    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as ex:
        futs = [ex.submit(generate_image, n, p, out, "16:9", "nano-banana-pro", refs) for n, p, out, refs in shots_w2]
        for f in concurrent.futures.as_completed(futs):
            print("  PENTHOUSE W2:", json.dumps(f.result()), flush=True)

    make_sheet(
        [
            ("MASTER ROOM", anchor),
            ("SHOT 01: Marcus tired", KF_B / "b_01_start.png"),
            ("SHOT 02: Elena switch", KF_B / "b_02_start.png"),
            ("SHOT 03: Marcus stunned", KF_B / "b_03_start.png"),
            ("SHOT 04: Elena verdict", KF_B / "b_04_start.png"),
        ],
        QA / "penthouse_keyframes_sheet.jpg",
    )


if __name__ == "__main__":
    build_boardroom_pack()
    build_penthouse_pack()
    print("ALL SINGLE-ROOM KEYFRAME PACKS COMPLETE.", flush=True)
