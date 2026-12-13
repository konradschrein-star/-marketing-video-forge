"""Uploader VA Teaser Blitz — 10 Brand-New Fresh Mascot Aura Vol. 2 Clips (Omni 1.2 Flash).

Uses canonical locked Mascot reference portrait (`brands/scs/mascot_executive_ref.jpg`) +
verbatim `FOUNDER_DESC` from `brands/scs/MASCOT_BIBLE.md`.
Zero recycled scenes from `uploader-teaser-trailers` (`ta01..ta08`).
"""
from __future__ import annotations

import json
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
CAMP_DIR = Path(__file__).resolve().parent
MASCOT_REF = str(REPO_ROOT / "brands" / "scs" / "mascot_executive_ref.jpg")

CINEMA_STYLE = (
    "RAW UNCAPTIONED 35MM CINEMA FILM FOOTAGE - ABSOLUTELY NO SUBTITLES, NO CAPTIONS, NO TEXT OVERLAYS ANYWHERE ON SCREEN. "
    "Ultra-photorealistic ARRI Alexa Mini LF anamorphic lens, rich natural film grain, physically "
    "grounded lighting, real textures, crisp natural motion, zero sci-fi neon, zero holograms, "
    "no watermark, no brand logos."
)

FOUNDER_DESC = (
    "the exact same impossibly broad-shouldered, heavily muscular, deadpan charismatic tech founder in his late 30s "
    "from the reference image, with neatly slicked-back dark hair, strong square jaw, and calm amused half-smile, "
    "wearing a bespoke dark slate-blue tailored suit over a crisp white dress shirt and deep slate-blue silk tie"
)

AUDIO_DLG = (
    "Audio design: crisp lip-synced English voice acting and subtle quiet marble room tone ONLY. "
    "Strictly NO background music, NO musical score, NO soundtrack."
)

AUDIO_FOLEY = (
    "Audio design: realistic environmental foley ONLY, no dialogue. "
    "Strictly NO background music, NO musical score, NO soundtrack."
)

JOBS: list[dict] = [
    {
        "name": "mb01_opener_tonight",
        "aspect_ratio": "16:9",
        "duration": 8,
        "model": "omni-1.2-flash",
        "reference_images": [MASCOT_REF],
        "line": "They're still paying ninety-nine bucks a month to get flagged. Tonight we drop the real one for free.",
        "prompt": (
            f"Continuous unbroken 50mm cinema shot, no scene cuts. {CINEMA_STYLE} "
            f"Inside a grand sunlit minimalist travertine-and-walnut private Swiss bank vault corridor. "
            f"{FOUNDER_DESC} stands squarely facing dead-straight into the camera behind a sleek dark stone podium "
            f"with one hand resting calmly on a matte-white wireless computer mouse beside an open silver laptop, "
            f"while two stoic dark-suited guards stand alert behind him keeping their mouths closed with subtle natural breathing and occasional calm glances. He begins speaking immediately at frame zero "
            f"in one single crisp continuous three-second breath with ZERO pauses between phrases, deep effortless deadpan confidence: "
            f"\"They're still paying ninety-nine bucks a month to get flagged. Tonight we drop the real one for free.\" "
            f"Right as the final word ends, he gives one sharp click on the white mouse and holds an icy amused smirk. {AUDIO_DLG}"
        ),
    },
    {
        "name": "mb02_yacht_shred_9222",
        "aspect_ratio": "16:9",
        "duration": 8,
        "model": "omni-1.2-flash",
        "reference_images": [MASCOT_REF],
        "prompt": (
            f"Continuous unbroken 50mm golden-hour cinema shot, no scene cuts. {CINEMA_STYLE} "
            f"On the gleaming teak aft deck of a massive white superyacht cruising across calm deep-blue Mediterranean water at golden hour. "
            f"{FOUNDER_DESC} calmly sips a tiny white porcelain espresso cup with one hand while feeding a crisp paper invoice "
            f"clearly printed in bold dark letters 'PORT 9222 OPEN $99/MO' straight into a brushed-steel deck paper shredder with his other hand "
            f"as crisp white paper ribbons cascade out in the sea breeze, holding a calm amused deadpan smirk straight into the camera. {AUDIO_FOLEY}"
        ),
    },
    {
        "name": "mb03_heli_alpine_vault",
        "aspect_ratio": "16:9",
        "duration": 8,
        "model": "omni-1.2-flash",
        "reference_images": [MASCOT_REF],
        "prompt": (
            f"Continuous unbroken 50mm sunlit cinema tracking shot, no scene cuts. {CINEMA_STYLE} "
            f"On a crisp snow-dusted Swiss Alpine stone helipad overlooking sunlit jagged mountain peaks. "
            f"A gleaming matte-slate luxury helicopter rests with slowing rotors; the cabin door slides open and {FOUNDER_DESC} "
            f"wearing sleek dark aviator sunglasses steps effortlessly onto the snow holding up a sleek matte-white wireless computer mouse "
            f"in one hand and a compact matte-black aluminum equipment case in the other with unbothered deadpan poise. {AUDIO_FOLEY}"
        ),
    },
    {
        "name": "mb04_jet_runway_mouse",
        "aspect_ratio": "16:9",
        "duration": 8,
        "model": "omni-1.2-flash",
        "reference_images": [MASCOT_REF],
        "prompt": (
            f"Continuous unbroken 85mm telephoto twilight cinema shot, no scene cuts. {CINEMA_STYLE} "
            f"On a sleek wet private aviation tarmac at blue hour with crisp warm runway floodlights. "
            f"A matte slate-grey Gulfstream private jet sits behind him with stairs lowered; {FOUNDER_DESC} strides smoothly down the airstairs "
            f"straight toward the camera while photographers behind a barrier flash softly in the background, calmly holding up a crisp "
            f"matte-white wireless computer mouse like a trophy with a cold amused half-smile. {AUDIO_FOLEY}"
        ),
    },
    {
        "name": "mb05_mini_pc_wall_click",
        "aspect_ratio": "16:9",
        "duration": 8,
        "model": "omni-1.2-flash",
        "reference_images": [MASCOT_REF],
        "prompt": (
            f"Continuous unbroken 35mm architectural tracking shot, no scene cuts. {CINEMA_STYLE} "
            f"Inside a minimalist sunlit concrete-and-steel European engineering studio. A pristine symmetrical shelf wall holds twelve "
            f"identical brushed-aluminum Mini PCs humming silently with tiny soft white power LEDs. {FOUNDER_DESC} glides calmly past the wall "
            f"of hardware and places one steady hand on a sleek white wireless computer mouse resting on a pale limestone plinth, "
            f"giving a single confident click while looking straight at the camera. {AUDIO_FOLEY}"
        ),
    },
    {
        "name": "mb06_lobby_overhead_press",
        "aspect_ratio": "16:9",
        "duration": 8,
        "model": "omni-1.2-flash",
        "reference_images": [MASCOT_REF],
        "prompt": (
            f"Continuous unbroken 50mm grand cinema wide shot, no scene cuts. {CINEMA_STYLE} "
            f"Inside an opulent sunlit white-marble European five-star palace hotel lobby with soaring columns and crystal chandeliers "
            f"while stunned well-dressed onlookers pause in the background. {FOUNDER_DESC} STILL WEARING HIS FULL TAILORED DARK SLATE-BLUE SUIT AND TIE "
            f"stands dead-center effortlessly overhead-pressing a massive gleaming chrome barbell loaded on both ends with stacked brushed-aluminum "
            f"laptops and chrome studio plates straight into the air with heroic deadpan composure and a calm half-smile. {AUDIO_FOLEY}"
        ),
    },
    {
        "name": "mb07_coastal_hypercar_tunnel",
        "aspect_ratio": "16:9",
        "duration": 8,
        "model": "omni-1.2-flash",
        "prompt": (
            f"Continuous unbroken low-angle high-speed cinema tracking shot, no scene cuts. {CINEMA_STYLE} "
            f"On a sunlit Mediterranean coastal cliffside highway emerging from a dramatic carved stone tunnel. "
            f"A sleek glossy deep slate-blue hypercar explodes smoothly out of the tunnel shadow into bright golden afternoon sunlight "
            f"carving a razor-sharp sweeping arc around the coastal bend at exhilarating real-time speed, crisp road reflection, zero neon. {AUDIO_FOLEY}"
        ),
    },
    {
        "name": "mb08_supersonic_climb",
        "aspect_ratio": "16:9",
        "duration": 8,
        "model": "omni-1.2-flash",
        "prompt": (
            f"Continuous unbroken aerial 35mm cinema tracking shot, no scene cuts. {CINEMA_STYLE} "
            f"High above a dramatic ocean of sunlit golden cumulus clouds under a deep steel-blue sky. "
            f"A sleek matte slate-and-white supersonic delta-wing jet screams tightly past the camera pitching into a steep vertical climb "
            f"through the cloud deck, trailing twin razor-sharp white vapor ribbons at crisp real-time speed. {AUDIO_FOLEY}"
        ),
    },
    {
        "name": "mb09_vault_port_closed",
        "aspect_ratio": "16:9",
        "duration": 8,
        "model": "omni-1.2-flash",
        "prompt": (
            f"Continuous unbroken 50mm luxury cinema macro shot, no scene cuts. {CINEMA_STYLE} "
            f"Inside a warm dimly lit walnut-and-marble private gallery vault. Crisp white cotton-gloved hands smoothly unlatch "
            f"and lift the lid of a heavy matte-obsidian velvet-lined titanium case toward the camera as clean overhead gallery light "
            f"illuminates a sleek matte-white wireless computer mouse resting beside a brushed-steel plaque cleanly engraved "
            f"'PORT 9222 CLOSED' in crisp dark typography. {AUDIO_FOLEY}"
        ),
    },
    {
        "name": "mb10_balcony_dropping_tonight",
        "aspect_ratio": "16:9",
        "duration": 8,
        "model": "omni-1.2-flash",
        "reference_images": [MASCOT_REF],
        "prompt": (
            f"Continuous unbroken 50mm twilight cinema shot, no scene cuts. {CINEMA_STYLE} "
            f"On a grand limestone European penthouse balcony overlooking sparkling blue-hour city lights, with an open silver laptop "
            f"and matte-white wireless mouse on a low stone table beside him. {FOUNDER_DESC} wearing sleek dark aviator sunglasses "
            f"stands calmly facing straight into the camera and smoothly raises a crisp architectural dark slate-blue metal placard "
            f"clearly displaying clean bold white letters 'DROPPING TONIGHT' right at chest height with a knowing deadpan smirk. {AUDIO_FOLEY}"
        ),
    },
]


def main() -> None:
    out = CAMP_DIR / "mascot_jobs.json"
    out.write_text(json.dumps(JOBS, indent=2), encoding="utf-8")
    print(f"Wrote {len(JOBS)} fresh Mascot Aura Vol. 2 jobs -> {out}")


if __name__ == "__main__":
    main()
