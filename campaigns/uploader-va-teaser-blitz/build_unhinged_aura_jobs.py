"""Uploader VA Absolute Aura Drop — 8 Brand-New Unhinged Luxury Dominance Mascot Scenes (Omni 1.2 Flash).

ZERO nerdy port jargon. Pure #1 undisputed cultural-meme dominance starring the locked
Slate-Suit Founder Mascot (`brands/scs/mascot_executive_ref.jpg`).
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
    "grounded lighting, real textures, crisp real-time natural motion, zero sci-fi neon, zero holograms, "
    "no watermark, no brand logos."
)

FOUNDER_DESC = (
    "the exact same impossibly broad-shouldered, heavily muscular, deadpan charismatic founder in his late 30s "
    "from the reference image, with neatly slicked-back dark hair, strong square jaw, and calm amused half-smile, "
    "wearing a bespoke dark slate-blue tailored suit over a crisp white dress shirt and deep slate-blue silk tie"
)

AUDIO_DLG = (
    "Audio design: crisp lip-synced English voice acting and subtle soft outdoor rain ambience ONLY. "
    "Strictly NO background music, NO musical score, NO soundtrack."
)

AUDIO_FOLEY = (
    "Audio design: realistic environmental foley ONLY, no dialogue. "
    "Strictly NO background music, NO musical score, NO soundtrack."
)

JOBS: list[dict] = [
    {
        "name": "mu01_funeral_opener",
        "aspect_ratio": "16:9",
        "duration": 8,
        "model": "omni-1.2-flash",
        "reference_images": [MASCOT_REF],
        "line": "Rest in peace to every ninety-nine dollar upload bot. Tonight we drop the real one for free.",
        "prompt": (
            f"Continuous unbroken 50mm cinema shot, no scene cuts. {CINEMA_STYLE} "
            f"Outside monumental rainy grey limestone European cathedral steps in moody dramatic overcast light while dark-suited mourners "
            f"holding black umbrellas walk slowly down the steps behind him keeping their mouths closed. "
            f"{FOUNDER_DESC} stands dry under a stone arch facing dead-straight into the camera holding a sleek matte-white wireless computer mouse "
            f"at chest height. He begins speaking immediately at frame zero in one smooth crisp continuous three-second breath with ZERO long pauses, "
            f"deep gravelly deadpan authority: \"Rest in peace to every ninety-nine dollar upload bot. Tonight we drop the real one for free.\" "
            f"Right as the final word ends, he gives one crisp click on the white mouse with an icy amused smirk. {AUDIO_DLG}"
        ),
    },
    {
        "name": "mu02_submarine_surf",
        "aspect_ratio": "16:9",
        "duration": 8,
        "model": "omni-1.2-flash",
        "reference_images": [MASCOT_REF],
        "prompt": (
            f"Continuous unbroken sweeping 35mm cinema aerial tracking shot, no scene cuts. {CINEMA_STYLE} "
            f"In open sunlit turquoise ocean waters surrounded by crisp white sea spray. A massive sleek matte-black naval submarine "
            f"glides forward slicing cleanly through the swells; standing effortlessly upright on top of the wet black submarine hull "
            f"STILL WEARING HIS FULL BESPOKE DARK SLATE-BLUE SUIT AND TIE, {FOUNDER_DESC} calmly sips a tiny white porcelain espresso cup "
            f"with one hand and holds up a gleaming matte-white wireless computer mouse with his other hand, wind brushing his jacket with heroic deadpan poise. {AUDIO_FOLEY}"
        ),
    },
    {
        "name": "mu03_mona_lisa_mouse",
        "aspect_ratio": "16:9",
        "duration": 8,
        "model": "omni-1.2-flash",
        "reference_images": [MASCOT_REF],
        "prompt": (
            f"Continuous unbroken 50mm grand gallery cinema shot, no scene cuts. {CINEMA_STYLE} "
            f"Inside a monumental sunlit Louvre-style European art museum hall with soaring marble arches and red velvet stanchion ropes. "
            f"Centered under a dramatic museum gallery spotlight sits a single pristine white marble pedestal displaying one sleek matte-white "
            f"wireless computer mouse like a priceless masterpiece while a dense crowd of awe-struck visitors lean over the velvet ropes snapping smartphone photos. "
            f"{FOUNDER_DESC} stands calmly beside the pedestal with arms folded watching the crowd with an amused deadpan half-smile. {AUDIO_FOLEY}"
        ),
    },
    {
        "name": "mu04_chess_five_robots",
        "aspect_ratio": "16:9",
        "duration": 8,
        "model": "omni-1.2-flash",
        "reference_images": [MASCOT_REF],
        "prompt": (
            f"Continuous unbroken 35mm lateral tracking cinema shot, no scene cuts. {CINEMA_STYLE} "
            f"Inside a warm sunlit wood-paneled European grandmasters hall with a long row of five polished walnut chessboards. "
            f"{FOUNDER_DESC} strides effortlessly along the row of tables, flicking a single white chess piece on board after board to cleanly topple "
            f"the opponent kings without even slowing down while five stiff brushed-metal humanoid robots wearing grey blazers sit across the tables "
            f"staring down at their losing boards in mechanical confusion. {AUDIO_FOLEY}"
        ),
    },
    {
        "name": "mu05_white_stallion_boulevard",
        "aspect_ratio": "16:9",
        "duration": 8,
        "model": "omni-1.2-flash",
        "reference_images": [MASCOT_REF],
        "prompt": (
            f"Continuous unbroken 85mm golden-hour cinema tracking shot, no scene cuts. {CINEMA_STYLE} "
            f"Down a grand Parisian white-limestone avenue bathed in warm late-afternoon sunlight lined with cheering spectators and flashing cameras behind velvet ropes. "
            f"{FOUNDER_DESC} STILL WEARING HIS FULL TAILORED DARK SLATE-BLUE SUIT AND TIE rides calmly astride a majestic pure-white stallion "
            f"trotting proudly straight toward the camera, casually raising a sleek matte-white wireless computer mouse in one hand like a royal scepter with a calm deadpan smirk. {AUDIO_FOLEY}"
        ),
    },
    {
        "name": "mu06_gold_podium_number_one",
        "aspect_ratio": "16:9",
        "duration": 8,
        "model": "omni-1.2-flash",
        "reference_images": [MASCOT_REF],
        "prompt": (
            f"Continuous unbroken 50mm epic stadium cinema shot, no scene cuts. {CINEMA_STYLE} "
            f"Inside a colossal floodlit architectural stadium arena as shimmering golden confetti drifts slowly down through bright shafts of stadium light. "
            f"{FOUNDER_DESC} stands triumphantly alone on top of the gleaming white-marble center '1' first-place victory podium holding up a crisp matte-white "
            f"wireless computer mouse toward the roaring stands while the lower '2' and '3' podium steps beside him stand completely empty, smiling deadpan straight into the lens. {AUDIO_FOLEY}"
        ),
    },
    {
        "name": "mu07_trading_floor_celebration",
        "aspect_ratio": "16:9",
        "duration": 8,
        "model": "omni-1.2-flash",
        "reference_images": [MASCOT_REF],
        "prompt": (
            f"Continuous unbroken 35mm cinematic slow-push shot, no scene cuts. {CINEMA_STYLE} "
            f"Inside a dramatic sunlit marble-and-glass financial exchange hall as dozens of ecstatic suited brokers erupt into celebration "
            f"throwing cascades of shredded white paper invoices high into the air like snow. {FOUNDER_DESC} walks calmly straight down the center aisle "
            f"toward the camera completely unbothered, casually adjusting his deep slate-blue silk tie with a cool knowing half-smile. {AUDIO_FOLEY}"
        ),
    },
    {
        "name": "mu08_monolith_billboard_tonight",
        "aspect_ratio": "16:9",
        "duration": 8,
        "model": "omni-1.2-flash",
        "reference_images": [MASCOT_REF],
        "prompt": (
            f"Continuous unbroken 50mm blue-hour luxury cinema shot, no scene cuts. {CINEMA_STYLE} "
            f"On a grand stone rooftop terrace overlooking a towering modern European glass skyscraper at twilight whose massive sleek dark slate-blue architectural screen "
            f"clearly displays crisp bold minimalist white typography 'THE REAL UPLOADER · FREE TONIGHT'. "
            f"In the foreground right, {FOUNDER_DESC} wearing sleek dark aviator sunglasses turns smoothly toward the camera raising a small white porcelain espresso cup "
            f"in a calm silent toast with an amused deadpan smirk. {AUDIO_FOLEY}"
        ),
    },
]


def main() -> None:
    out = CAMP_DIR / "unhinged_aura_jobs.json"
    out.write_text(json.dumps(JOBS, indent=2), encoding="utf-8")
    print(f"Wrote {len(JOBS)} unhinged #1 Mascot Aura jobs -> {out}")


if __name__ == "__main__":
    main()
