"""Campaign A (TRUE UPLOADER — Free YouTube Edition Drop):
Builds Omni 1.2 Flash job manifests using locked Reference Portraits + Live Custom Voices (cv_...):
  - Video 06: 'THE YOUTUBE UPLOADER AUDIT' (11 PS2 3D Reality-Drama Boardroom clips)
  - Video 07: 'THE UPLOADER GOD AURA EDIT' (8 Photorealistic 35mm Escalating Aura clips)

STRICT SEPARATION: 100% True Uploader / TubeAPI positioning. Zero mention of Avatarity.
"""
from __future__ import annotations

import json
from pathlib import Path

BASE = Path(r"C:\Projekte\marketing-video-forge\campaigns\uploader-free-launch\viral_uploader")
PORTRAITS = BASE / "portraits"
VOICES = json.loads((BASE / "custom_voices.json").read_text(encoding="utf-8"))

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
    "conference table with printed channel analytics papers and a sleek white computer mouse, and "
    "a potted green ficus tree by the window."
)

AUDIO_DLG = (
    "Audio design: crisp lip-synced English voice acting and subtle indoor office room tone ONLY. "
    "Strictly NO background music, NO musical score, NO soundtrack."
)


def v_entry(tag: str) -> list[dict[str, str]]:
    return [{"tag": tag, "voiceId": VOICES[tag]["voiceId"]}]


def drama_job(
    name: str,
    tag: str,
    portrait_file: str,
    framing: str,
    delivery: str,
    line: str,
    exit_action: str,
) -> dict:
    return {
        "name": name,
        "aspect_ratio": "16:9",
        "duration": 8,
        "model": "omni-1.2-flash",
        "speaker": tag,
        "line": line,
        "reference_images": [str(PORTRAITS / portrait_file)],
        "voices": v_entry(tag),
        "prompt": (
            f"Continuous unbroken medium shot, no scene cuts, clean square edges. {PS2_STYLE} "
            f"{BOARDROOM} {framing} "
            f"@{tag} begins speaking immediately at frame zero with {delivery}: "
            f"\"{line}\" Right as the final word ends, {exit_action}. {AUDIO_DLG}"
        ),
    }


BOARDROOM_JOBS: list[dict] = [
    drama_job(
        "up01_elena_hook", "Elena", "elena.jpg",
        "Centered medium close-up on @Elena seated at the conference table leaning forward in wide-eyed shock, gripping printed YouTube upload logs.",
        "frantic, wide-eyed corporate disbelief",
        "Marcus! He uploaded twelve YouTube videos while we were at lunch?!",
        "@Elena slaps the printed upload log flat onto the table and gasps",
    ),
    drama_job(
        "up02_cole_nap", "Cole", "cole.jpg",
        "Centered medium close-up on @Cole leaning back effortlessly in his conference chair in front of the sunlit skyscraper windows, aviator sunglasses gleaming, totally relaxed.",
        "effortless, cocky, laid-back deadpan delivery",
        "Actually fourteen. I took a nap.",
        "@Cole gives a tiny smug smirk and casually adjusts his aviator sunglasses with one finger",
    ),
    drama_job(
        "up03_marcus_rested", "Marcus", "marcus.jpg",
        "Dead-center symmetrical medium close-up on @Marcus seated straight at the head of the conference table in front of sunlit glass windows, hands steepled calmly.",
        "deep, gravelly, unhurried stoic deadpan authority",
        "Mm. Well rested. Good habits.",
        "@Marcus gives one slow approving nod without blinking",
    ),
    drama_job(
        "up04_tara_nocdp", "Tara", "tara.jpg",
        "Centered medium close-up on @Tara leaning angrily over the conference table waving a printed technical audit sheet with both hands, eyebrows furrowed sharply.",
        "sharp, loud, exasperated disbelief",
        "We checked for Selenium, Playwright, Chrome DevTools. Nothing! Zero debugger ports open!",
        "@Tara shakes the paper furiously toward the head of the table",
    ),
    drama_job(
        "up05_marcus_clean", "Marcus", "marcus.jpg",
        "Dead-center medium close-up on @Marcus sitting completely motionless at the head of the boardroom table, totally unfazed.",
        "deep, calm, poker-faced deadpan authority",
        "Mm. Clean Chrome. Respects his computer. Next.",
        "@Marcus gently taps one index finger twice on the polished desk",
    ),
    drama_job(
        "up06_elena_mouse", "Elena", "elena.jpg",
        "Centered medium close-up on @Elena staring down at printed mouse-trajectory papers then snapping her head up in total astonishment.",
        "breathless, stunned disbelief",
        "He moved the mouse like a real human, made a typo in the title, and hit Backspace!",
        "@Elena holds up both hands in helpless exasperation",
    ),
    drama_job(
        "up07_cole_thumbs", "Cole", "cole.jpg",
        "Centered medium close-up on @Cole slouched comfortably in his chair in aviator sunglasses with a casual amused half-smile.",
        "dry, casual, deadpan sarcasm",
        "Fat thumbs. Happens when you upload manually.",
        "@Cole shrugs both shoulders effortlessly and leans back",
    ),
    drama_job(
        "up08_tara_private", "Tara", "tara.jpg",
        "Tight intense medium close-up on @Tara losing her temper, clutching the printed audit sheet beside her face while shouting toward the head of the table.",
        "loud, incredulous outrage",
        "It even checks the video ID and starts Private so nothing leaks! Score: ninety-four out of a hundred!",
        "@Tara points sharply down at the audit score and glares in fury",
    ),
    drama_job(
        "up09_marcus_stamp", "Marcus", "marcus.jpg",
        "Centered medium shot of @Marcus seated at the head of the conference table holding a heavy wooden rubber office stamp poised above a printed approval form.",
        "deep, icy, deadpan finality",
        "Mm. Safer than our own staff. Verified human. Approved.",
        "@Marcus slams the heavy wooden stamp squarely down onto the paper with a decisive loud thud and stares straight ahead",
    ),
    drama_job(
        "up10_elena_free", "Elena", "elena.jpg",
        "Tight shocked close-up on @Elena, jaw dropped, eyes wide open, leaning forward staring straight across the table in total disbelief.",
        "stunned, gasping incredulity",
        "Wait... you are dropping the entire YouTube Uploader for FREE?!",
        "@Elena blinks twice rapidly in frozen shock",
    ),
    drama_job(
        "up11_marcus_twist", "Marcus", "marcus.jpg",
        "Dramatic centered medium shot of @Marcus standing slowly up behind the conference table in front of the bright high-rise skyline, one hand resting calmly on a sleek matte-white wireless mouse.",
        "deep, slow, chillingly calm deadpan twist delivery",
        "Mm. Good. Because I am running forty channels on it right now. DM him for the six-platform fleet.",
        "@Marcus smoothly glides the white wireless mouse across the table in one graceful arc without breaking eye contact with the camera",
    ),
]

# ============================================================================
# VIDEO 07: TRUE UPLOADER ESCALATING AI AURA EDIT (Xi / Jensen 35mm Cinema Style)
# ============================================================================
CINEMA_STYLE = (
    "Ultra-photorealistic 35mm cinema film footage, ARRI Alexa Mini LF anamorphic lens, rich natural "
    "film grain, physically grounded lighting, real textures, crisp natural motion, zero sci-fi neon, "
    "zero holograms, no subtitles, no watermark, no brand logos."
)

FOLEY_ONLY = (
    "Audio design: realistic environmental foley ONLY, no dialogue. "
    "Strictly NO background music, NO musical score, NO soundtrack."
)

AURA_JOBS: list[dict] = [
    {
        "name": "ua01_opener",
        "aspect_ratio": "16:9",
        "duration": 8,
        "model": "omni-1.2-flash",
        "speaker": "Architect",
        "line": "Yeah. We are dropping the real uploader for free.",
        "reference_images": [str(PORTRAITS / "architect.jpg")],
        "voices": v_entry("Architect"),
        "prompt": (
            f"Continuous unbroken 50mm cinema shot, no scene cuts. {CINEMA_STYLE} "
            f"Inside a grand sunlit minimalist walnut-and-marble executive office. @Architect sits squarely "
            f"in a massive leather executive chair facing dead-straight into the camera beside an unbranded "
            f"matte-silver laptop, holding a sleek matte-white wireless computer mouse casually in his palm "
            f"while two stoic suited bodyguards stand motionless behind him. "
            f"@Architect begins speaking immediately at frame zero with effortless, amused, deep deadpan confidence: "
            f"\"Yeah. We are dropping the real uploader for free.\" Right as the final word ends, he gives a slight "
            f"knowing grin and clicks the white mouse button once with a crisp audible click. {AUDIO_DLG}"
        ),
    },
    {
        "name": "ua02_jets",
        "aspect_ratio": "16:9",
        "duration": 8,
        "model": "omni-1.2-flash",
        "prompt": (
            f"Continuous unbroken aerial 35mm cinema tracking shot, no scene cuts. {CINEMA_STYLE} "
            f"Three matte slate-grey stealth fighter jets scream closely past the camera banking steeply "
            f"through bright high-altitude sunlit clouds in tight synchronized formation, leaving sweeping "
            f"white vapor contrails curving gracefully across a pale blue sky. {FOLEY_ONLY}"
        ),
    },
    {
        "name": "ua03_motorcade",
        "aspect_ratio": "16:9",
        "duration": 8,
        "model": "omni-1.2-flash",
        "reference_images": [str(PORTRAITS / "architect.jpg")],
        "prompt": (
            f"Continuous unbroken 85mm telephoto cinema shot, no scene cuts. {CINEMA_STYLE} "
            f"Outside a monumental white limestone European grand courtyard archway at golden hour. "
            f"A gleaming obsidian-black luxury Maybach sedan pulls smoothly to a stop; the rear door swings open "
            f"and the broad-shouldered man from the reference image in his dark slate-blue suit steps out calmly "
            f"waving to a massive cheering crowd behind velvet ropes with flashing cameras, holding a sleek "
            f"matte-white wireless computer mouse high in one hand. {FOLEY_ONLY}"
        ),
    },
    {
        "name": "ua04_airport_pass",
        "aspect_ratio": "16:9",
        "duration": 8,
        "model": "omni-1.2-flash",
        "reference_images": [str(PORTRAITS / "architect.jpg")],
        "prompt": (
            f"Continuous unbroken 35mm dolly tracking shot, no scene cuts. {CINEMA_STYLE} "
            f"Inside a gleaming bright white architectural airport security hall. The broad-shouldered man from "
            f"the reference image in his dark slate-blue suit and sleek dark sunglasses strolls effortlessly "
            f"through a minimalist brushed-steel walk-through scanner gate without breaking stride; the crisp "
            f"dark-slate digital sign directly above the arch lights up clearly with bold white letters reading "
            f"'ZERO CDP · 94 HUMAN', while two amazed uniformed security officers snap to attention and salute him. "
            f"{FOLEY_ONLY}"
        ),
    },
    {
        "name": "ua05_hypercar_drift",
        "aspect_ratio": "16:9",
        "duration": 8,
        "model": "omni-1.2-flash",
        "prompt": (
            f"Continuous unbroken low-angle high-speed tracking shot, no scene cuts. {CINEMA_STYLE} "
            f"At night on a wide floodlit modern race circuit under bright stadium lights. A sleek glossy "
            f"deep slate-blue hypercar executes an impossibly smooth graceful sweeping drift right toward "
            f"the camera with light tire smoke, while a boxy plain dull-grey sedan awkwardly spins out off "
            f"the straight edge far behind it. {FOLEY_ONLY}"
        ),
    },
    {
        "name": "ua06_benchpress_laptops",
        "aspect_ratio": "16:9",
        "duration": 8,
        "model": "omni-1.2-flash",
        "reference_images": [str(PORTRAITS / "architect.jpg")],
        "prompt": (
            f"Continuous unbroken 50mm gritty cinema medium-wide shot, no scene cuts. {CINEMA_STYLE} "
            f"Inside an upscale moody architectural concrete gym. The broad-shouldered man from the reference "
            f"image STILL WEARING HIS FULL TAILORED DARK SLATE-BLUE SUIT AND TIE lies flat on a heavy weight bench, "
            f"powerfully bench-pressing a massive steel barbell whose ends are hilariously loaded with giant heavy "
            f"steel racks packed with stacked sleek matte-silver laptops and white wireless mice instead of weight "
            f"plates; he presses the absurdly heavy barbell cleanly upward with heroic deadpan intensity. {FOLEY_ONLY}"
        ),
    },
    {
        "name": "ua07_velvet_briefcase",
        "aspect_ratio": "16:9",
        "duration": 8,
        "model": "omni-1.2-flash",
        "prompt": (
            f"Continuous unbroken 50mm cinema shot, no scene cuts. {CINEMA_STYLE} "
            f"Inside a warm wood-paneled Swiss haute-horlogerie luxury boutique with glass display cabinets. "
            f"A distinguished silver-haired master jeweler in a dark turtleneck and crisp white cotton gloves "
            f"stands behind a polished counter smiling proudly as he slowly opens a heavy dark leather "
            f"velvet-lined luxury presentation briefcase facing the camera, revealing a pristine matte-white "
            f"wireless computer mouse and sleek unbranded silver laptop gleaming under a museum spotlight like "
            f"a million-dollar timepiece. {FOLEY_ONLY}"
        ),
    },
    {
        "name": "ua08_rooftop_upload",
        "aspect_ratio": "16:9",
        "duration": 8,
        "model": "omni-1.2-flash",
        "reference_images": [str(PORTRAITS / "architect.jpg")],
        "prompt": (
            f"Continuous unbroken 50mm twilight cinema shot, no scene cuts. {CINEMA_STYLE} "
            f"On a grand minimalist white-stone penthouse terrace overlooking a glittering dusk city skyline. "
            f"The broad-shouldered man from the reference image wearing sleek sunglasses leans calmly against "
            f"a marble railing sipping a tiny white espresso cup while three sleek unbranded silver laptops "
            f"on the marble table behind him glow softly; he glances dead-straight into the camera with a "
            f"subtle confident smirk and walks casually out of frame. {FOLEY_ONLY}"
        ),
    },
]

(BASE / "boardroom_jobs.json").write_text(json.dumps(BOARDROOM_JOBS, indent=2), encoding="utf-8")
(BASE / "aura_jobs.json").write_text(json.dumps(AURA_JOBS, indent=2), encoding="utf-8")
print(f"[Campaign A: True Uploader] Wrote {len(BOARDROOM_JOBS)} boardroom + {len(AURA_JOBS)} aura jobs to {BASE}")
