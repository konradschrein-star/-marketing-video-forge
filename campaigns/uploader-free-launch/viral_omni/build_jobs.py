"""Build Omni 1.2 job manifests for both viral campaign videos:
1. Video 06: 'THE ANTI-BOT BOARDROOM' (PS2 / Early-2000s 3D Reality-Drama Skit, Damien archetype)
2. Video 07: 'MOUSE GOD AURA' (Escalating Absurd Photorealistic AI Cinema Edit, Xi/Jensen archetype)
"""
from __future__ import annotations

import json
from pathlib import Path

BASE = Path(r"C:\Projekte\marketing-video-forge\campaigns\uploader-free-launch\viral_omni")
BASE.mkdir(parents=True, exist_ok=True)

# ============================================================================
# VIDEO 06: PS2 / EARLY-2000s 3D REALITY-DRAMA SKIT ("THE ANTI-BOT BOARDROOM")
# ============================================================================
PS2_STYLE = (
    "Early-2000s PlayStation 2 era stylized 3D CGI video game cutscene, crisp angular low-poly "
    "character models with smooth slightly glossy Gouraud shading, sharp chiseled anime-western "
    "facial geometry, exaggerated dramatic eyebrows and mouth animation, bright clean daytime "
    "video game lighting, zero photorealism, authentic 2005 3D office drama game aesthetic, "
    "no HUD, no subtitles, no captions, no text overlays, no watermark."
)

BOARDROOM = (
    "Inside a bright sunlit corporate high-rise conference room with floor-to-ceiling glass windows "
    "overlooking a hazy stylized 3D city skyline, pale grey walls, a long polished white-and-dark "
    "conference table with printed telemetry papers and a sleek white computer mouse, and a potted "
    "green ficus tree by the window."
)

MARCUS = (
    "Marcus, a tall broad-shouldered stylized 3D man in his late 30s with sharp chiseled cheekbones, "
    "spiky slicked-back black hair with loose forehead strands, intense narrowed dark eyes, and a "
    "permanent poker-faced deadpan scowl, wearing a tailored dark charcoal suit, pale slate-blue dress "
    "shirt, and deep slate-blue silk tie"
)

COLE = (
    "Cole, a laid-back stylized 3D young man in his mid-20s with messy spiky sandy-brown hair, a neat "
    "goatee, wearing classic dark aviator sunglasses, a rumpled tan suit jacket over a white collared "
    "shirt with a loosened dark tie"
)

ELENA = (
    "Elena, an agitated stylized 3D woman in her late 20s with long wavy dark brown hair, wide panicked "
    "brown eyes, wearing a fitted black blazer over a crisp white top, clutching printed telemetry charts"
)

TARA = (
    "Tara, an exasperated stylized 3D woman in her early 30s with voluminous curly dark brown hair, "
    "gold chain necklaces, wearing a cream tailored blazer over a dark slate-blue top, holding up a "
    "printed audit report"
)

AUDIO_DLG = (
    "Audio design: crisp lip-synced English voice acting and subtle indoor office room tone ONLY. "
    "Strictly NO background music, NO musical score, NO soundtrack."
)


def drama_shot(shot_desc: str, speaker_label: str, delivery: str, line: str, exit_action: str) -> str:
    return (
        f"Continuous unbroken medium shot, no scene cuts, clean square edges. {PS2_STYLE} "
        f"{BOARDROOM} {shot_desc} "
        f"{speaker_label} begins speaking immediately at frame zero with {delivery}: "
        f"\"{line}\" Right as the final word ends, {exit_action}. {AUDIO_DLG}"
    )


BOARDROOM_JOBS: list[dict] = [
    {
        "name": "rd01_elena_speed",
        "aspect_ratio": "16:9",
        "duration": 8,
        "model": "omni-1.2-flash",
        "line": "He moved across the entire screen in zero point four seconds?!",
        "speaker": "ELENA",
        "prompt": drama_shot(
            f"Centered medium close-up on {ELENA}, seated at the conference table leaning forward in total shock while gesturing at printed curve charts; the side edge of {COLE}'s shoulder is slightly visible in the foreground right.",
            "Elena",
            "frantic, wide-eyed disbelief",
            "He moved across the entire screen in zero point four seconds?!",
            "Elena slaps the printed chart flat onto the conference table and stares in disbelief",
        ),
    },
    {
        "name": "rd02_cole_coffee",
        "aspect_ratio": "16:9",
        "duration": 8,
        "model": "omni-1.2-flash",
        "line": "Had coffee. Double espresso.",
        "speaker": "COLE",
        "prompt": drama_shot(
            f"Centered medium close-up on {COLE}, leaning back effortlessly in his conference chair across the sunlit window, sunglasses gleaming, completely unbothered.",
            "Cole",
            "calm, effortlessly cocky deadpan delivery",
            "Had coffee. Double espresso.",
            "Cole gives a tiny smug smirk and casually adjusts his aviator sunglasses with one finger",
        ),
    },
    {
        "name": "rd03_marcus_energy",
        "aspect_ratio": "16:9",
        "duration": 8,
        "model": "omni-1.2-flash",
        "line": "Mm. Caffeinated. I like energy.",
        "speaker": "MARCUS",
        "prompt": drama_shot(
            f"Dead-center symmetrical medium close-up on {MARCUS}, seated straight at the head of the conference table in front of the sunlit skyscraper windows, hands clasped calmly on the desk.",
            "Marcus",
            "deep, slow, ultra-deadpan gravelly authority",
            "Mm. Caffeinated. I like energy.",
            "Marcus gives one tiny slow approving nod while staring straight ahead without blinking",
        ),
    },
    {
        "name": "rd04_tara_cdp",
        "aspect_ratio": "16:9",
        "duration": 8,
        "model": "omni-1.2-flash",
        "line": "Marcus, we scanned his browser. Zero debugger ports open!",
        "speaker": "TARA",
        "prompt": drama_shot(
            f"Centered medium close-up on {TARA}, leaning forward angrily across the conference table holding up a printed paper audit report with both hands, eyebrows knitted in fury.",
            "Tara",
            "sharp, exasperated outrage",
            "Marcus, we scanned his browser. Zero debugger ports open!",
            "Tara waves the printed audit sheet vigorously and glares across the table",
        ),
    },
    {
        "name": "rd05_marcus_privacy",
        "aspect_ratio": "16:9",
        "duration": 8,
        "model": "omni-1.2-flash",
        "line": "Mm. Respects privacy. Clean browser. Next.",
        "speaker": "MARCUS",
        "prompt": drama_shot(
            f"Dead-center medium close-up on {MARCUS}, seated motionless at the head of the conference table in front of the high-rise windows, totally unmoved and stoic.",
            "Marcus",
            "deep, unbothered deadpan calm",
            "Mm. Respects privacy. Clean browser. Next.",
            "Marcus calmly taps his index finger twice on the polished conference table",
        ),
    },
    {
        "name": "rd06_elena_typo",
        "aspect_ratio": "16:9",
        "duration": 8,
        "model": "omni-1.2-flash",
        "line": "Wait, he made a typo, paused, and hit Backspace?!",
        "speaker": "ELENA",
        "prompt": drama_shot(
            f"Centered medium close-up on {ELENA}, eyes wide and eyebrows raised high in dramatic disbelief as she reads from a paper report on the conference table.",
            "Elena",
            "breathless, shocked disbelief",
            "Wait, he made a typo, paused, and hit Backspace?!",
            "Elena snaps her head up from the paper to stare across the table with her mouth open",
        ),
    },
    {
        "name": "rd07_cole_thumbs",
        "aspect_ratio": "16:9",
        "duration": 8,
        "model": "omni-1.2-flash",
        "line": "Fat thumbs. Happens to humans.",
        "speaker": "COLE",
        "prompt": drama_shot(
            f"Centered medium close-up on {COLE}, slouched comfortably in his chair in front of the bright glass office windows, aviator sunglasses on, looking totally relaxed.",
            "Cole",
            "dry, relaxed deadpan sarcasm",
            "Fat thumbs. Happens to humans.",
            "Cole shrugs both shoulders casually and lifts his chin with a slight smirk",
        ),
    },
    {
        "name": "rd08_tara_score94",
        "aspect_ratio": "16:9",
        "duration": 8,
        "model": "omni-1.2-flash",
        "line": "Marcus! His human score is ninety-four! That is higher than MINE!",
        "speaker": "TARA",
        "prompt": drama_shot(
            f"Tight dramatic medium close-up on {TARA}, furious and losing her composure, holding a printed paper up beside her face while shouting toward the head of the table.",
            "Tara",
            "loud, hysterical incredulity",
            "Marcus! His human score is ninety-four! That is higher than MINE!",
            "Tara points furiously at her own chest with one hand and grimaces in outrage",
        ),
    },
    {
        "name": "rd09_marcus_stamp",
        "aspect_ratio": "16:9",
        "duration": 8,
        "model": "omni-1.2-flash",
        "line": "Mm. More human than you. Verified. Give him full access.",
        "speaker": "MARCUS",
        "prompt": drama_shot(
            f"Centered medium shot of {MARCUS} seated at the head of the table with a heavy wooden rubber office stamp in his right hand above a document on the desk; {ELENA} and {TARA} are visible leaning in anxiously on the far left and right edges.",
            "Marcus",
            "deep, icy deadpan finality",
            "Mm. More human than you. Verified. Give him full access.",
            "Marcus slams the heavy wooden stamp squarely down onto the paper with a loud decisive thud and holds his stone-cold stare",
        ),
    },
    {
        "name": "rd10_elena_free",
        "aspect_ratio": "16:9",
        "duration": 8,
        "model": "omni-1.2-flash",
        "line": "Hold on... you are dropping this mouse engine for FREE?!",
        "speaker": "ELENA",
        "prompt": drama_shot(
            f"Tight shocked close-up on {ELENA}, jaw dropped, eyes wide, leaning forward over the table staring directly across at Cole in utter astonishment.",
            "Elena",
            "stunned, incredulous gasping urgency",
            "Hold on... you are dropping this mouse engine for FREE?!",
            "Elena blinks twice rapidly in frozen shock",
        ),
    },
    {
        "name": "rd11_marcus_twist",
        "aspect_ratio": "16:9",
        "duration": 8,
        "model": "omni-1.2-flash",
        "line": "Mm. Good. Because I am not human either. I am running version four.",
        "speaker": "MARCUS",
        "prompt": drama_shot(
            f"Dramatic centered medium shot of {MARCUS} standing slowly up behind the conference table in front of the bright high-rise skyline windows, one hand resting calmly on a sleek matte-white wireless mouse on the table; {ELENA} and {TARA} stand frozen in stunned silence on the sides.",
            "Marcus",
            "deep, slow, chillingly calm deadpan twist delivery",
            "Mm. Good. Because I am not human either. I am running version four.",
            "Marcus smoothly glides the white wireless mouse across the table in one effortless human arc while staring dead-straight into the camera without blinking",
        ),
    },
]

# ============================================================================
# VIDEO 07: ESCALATING ABSURD AI AURA EDIT ("MOUSE GOD AURA", Xi/Jensen Style)
# ============================================================================
CINEMA_STYLE = (
    "Ultra-photorealistic 35mm cinema film footage, ARRI Alexa Mini LF anamorphic lens, rich natural "
    "film grain, physically grounded lighting, real textures, crisp natural motion, zero sci-fi neon, "
    "zero holograms, no subtitles, no watermark, no brand logos."
)

ARCHITECT = (
    "an impossibly broad-shouldered, heavily muscular, deadpan charismatic man in his late 30s with "
    "neatly slicked-back dark hair, strong square jaw, and a calm amused half-smile, wearing a crisp "
    "tailored white dress shirt stretched tight across his chest and a deep slate-blue silk tie"
)

ARCHITECT_SUIT = (
    "the same impossibly broad-shouldered, heavily muscular, deadpan charismatic man in his late 30s "
    "with neatly slicked-back dark hair and strong square jaw, wearing a bespoke dark slate-blue "
    "tailored suit over a crisp white dress shirt and deep slate-blue silk tie"
)

FOLEY_ONLY = (
    "Audio design: rich realistic environmental foley ONLY, no dialogue. "
    "Strictly NO background music, NO musical score, NO soundtrack."
)

AURA_JOBS: list[dict] = [
    {
        "name": "au01_opener_free",
        "aspect_ratio": "16:9",
        "duration": 8,
        "model": "omni-1.2-flash",
        "line": "Yeah. We are dropping it for free.",
        "prompt": (
            f"Continuous unbroken 50mm cinema shot, no scene cuts. {CINEMA_STYLE} "
            f"Inside a grand sunlit minimalist walnut-and-marble executive office. {ARCHITECT} sits squarely "
            f"in a massive leather executive chair facing dead-straight into the camera, calmly holding a sleek "
            f"matte-white wireless computer mouse resting in his palm like a prized artifact while two stoic "
            f"suited bodyguards stand motionless behind him. "
            f"He begins speaking immediately at frame zero with effortless, amused, deep deadpan confidence: "
            f"\"Yeah. We are dropping it for free.\" Right as the final word ends, he gives a slight knowing grin "
            f"and clicks the white mouse button once with a crisp audible click. {AUDIO_DLG}"
        ),
    },
    {
        "name": "au02_fighter_jets",
        "aspect_ratio": "16:9",
        "duration": 8,
        "model": "omni-1.2-flash",
        "prompt": (
            f"Continuous unbroken aerial cinema tracking shot, no scene cuts. {CINEMA_STYLE} "
            f"Three matte slate-grey stealth fighter jets scream closely past the camera banking steeply "
            f"through bright high-altitude sunlit clouds in tight synchronized formation, leaving sweeping "
            f"white vapor contrails curving smoothly across a pale blue sky. {FOLEY_ONLY}"
        ),
    },
    {
        "name": "au03_motorcade_drop",
        "aspect_ratio": "16:9",
        "duration": 8,
        "model": "omni-1.2-flash",
        "prompt": (
            f"Continuous unbroken 85mm telephoto cinema shot, no scene cuts. {CINEMA_STYLE} "
            f"Outside a monumental white limestone European grand courtyard archway at golden hour. "
            f"A gleaming obsidian-black luxury Maybach sedan glides to a smooth stop; the rear door swings open "
            f"and {ARCHITECT_SUIT} steps out calmly waving to a massive cheering crowd behind velvet ropes "
            f"with cameras flashing, casually holding a pristine matte-white wireless computer mouse in his other hand. "
            f"{FOLEY_ONLY}"
        ),
    },
    {
        "name": "au04_airport_human_check",
        "aspect_ratio": "16:9",
        "duration": 8,
        "model": "omni-1.2-flash",
        "prompt": (
            f"Continuous unbroken 35mm dolly tracking shot, no scene cuts. {CINEMA_STYLE} "
            f"Inside a gleaming bright white architectural airport security hall. {ARCHITECT_SUIT} wearing dark "
            f"sunglasses strolls effortlessly through a minimalist brushed-steel walk-through security scanner "
            f"gate without breaking stride; the clean crisp dark-slate digital sign mounted directly above the "
            f"scanner arch lights up clearly with bold white letters reading '94 HUMAN PASS', while two amazed "
            f"uniformed security officers beside the gate snap to attention and salute him. {FOLEY_ONLY}"
        ),
    },
    {
        "name": "au05_night_hypercar_drift",
        "aspect_ratio": "16:9",
        "duration": 8,
        "model": "omni-1.2-flash",
        "prompt": (
            f"Continuous unbroken low-angle high-speed camera car tracking shot, no scene cuts. {CINEMA_STYLE} "
            f"At night on a wide floodlit modern race track with white stadium lights overhead. A sleek glossy "
            f"deep slate-blue hypercar executes an impossibly smooth graceful sweeping drift right toward the "
            f"camera with faint tire smoke, while a boxy plain dull-grey sedan awkwardly spins out far behind it. "
            f"{FOLEY_ONLY}"
        ),
    },
    {
        "name": "au06_benchpress_mice",
        "aspect_ratio": "16:9",
        "duration": 8,
        "model": "omni-1.2-flash",
        "prompt": (
            f"Continuous unbroken 50mm gritty cinema medium-wide shot, no scene cuts. {CINEMA_STYLE} "
            f"Inside an upscale moody architectural gym with dark concrete walls. {ARCHITECT_SUIT} STILL WEARING "
            f"HIS FULL TAILORED DARK SLATE-BLUE SUIT AND TIE lies flat on a heavy weight bench, powerfully "
            f"bench-pressing a massive steel barbell whose ends are hilariously stacked with giant heavy steel "
            f"racks packed with dozens of sleek matte-white ergonomic computer mice instead of gym weight plates; "
            f"he presses the absurdly heavy barbell cleanly upward with heroic deadpan intensity. {FOLEY_ONLY}"
        ),
    },
    {
        "name": "au07_velvet_box_mouse",
        "aspect_ratio": "16:9",
        "duration": 8,
        "model": "omni-1.2-flash",
        "prompt": (
            f"Continuous unbroken 50mm cinema shot, no scene cuts. {CINEMA_STYLE} "
            f"Inside a warm wood-paneled Swiss haute-horlogerie luxury boutique with glass display cabinets. "
            f"A distinguished silver-haired master jeweler in a dark turtleneck and crisp white cotton gloves "
            f"stands behind a polished counter smiling proudly as he slowly opens a heavy dark leather "
            f"velvet-lined watch presentation briefcase facing the camera, revealing a single pristine "
            f"matte-white wireless ergonomic computer mouse gleaming under a soft museum spotlight like a "
            f"million-dollar timepiece. {FOLEY_ONLY}"
        ),
    },
    {
        "name": "au08_polygraph_espresso",
        "aspect_ratio": "16:9",
        "duration": 8,
        "model": "omni-1.2-flash",
        "prompt": (
            f"Continuous unbroken 50mm film-noir cinema shot, no scene cuts. {CINEMA_STYLE} "
            f"Inside a dramatic wood-and-glass interrogation room with sharp daylight venetian blind shadows. "
            f"{ARCHITECT_SUIT} sits totally relaxed hooked up to a vintage mechanical paper polygraph machine "
            f"on the table; he calmly sips from a tiny white porcelain espresso cup while the mechanical needle "
            f"draws a smooth graceful curve on the moving paper strip, and a stressed detective sitting opposite "
            f"him stares down at the paper and slowly drops his pen in stunned disbelief. {FOLEY_ONLY}"
        ),
    },
    {
        "name": "au09_gallery_walkout",
        "aspect_ratio": "16:9",
        "duration": 8,
        "model": "omni-1.2-flash",
        "prompt": (
            f"Continuous unbroken 85mm slow-motion cinema tracking shot, no scene cuts. {CINEMA_STYLE} "
            f"In a soaring sunlit white marble architectural gallery hall with tall columns. {ARCHITECT_SUIT} "
            f"wearing sleek dark sunglasses walks effortlessly straight toward the camera in confident slow-motion, "
            f"casually tossing a pristine matte-white wireless computer mouse once into the air and catching it "
            f"smoothly in his palm without even looking down. {FOLEY_ONLY}"
        ),
    },
    {
        "name": "au10_rooftop_finale",
        "aspect_ratio": "16:9",
        "duration": 8,
        "model": "omni-1.2-flash",
        "prompt": (
            f"Continuous unbroken 50mm golden-dusk cinema shot, no scene cuts. {CINEMA_STYLE} "
            f"On a grand minimalist white-stone penthouse terrace overlooking a wide twilight city skyline. "
            f"{ARCHITECT_SUIT} stands calmly beside a clean white marble podium holding an unbranded matte-silver "
            f"laptop and a sleek matte-white wireless mouse; he rests his hand on the mouse, slides it in one "
            f"confident smooth arc, looks dead-straight into the camera with a subtle amused smirk, and strolls "
            f"casually away toward the glass doors. {FOLEY_ONLY}"
        ),
    },
]

(BASE / "boardroom_jobs.json").write_text(json.dumps(BOARDROOM_JOBS, indent=2), encoding="utf-8")
(BASE / "aura_jobs.json").write_text(json.dumps(AURA_JOBS, indent=2), encoding="utf-8")
print(f"Wrote {len(BOARDROOM_JOBS)} boardroom jobs + {len(AURA_JOBS)} aura jobs to {BASE}")
