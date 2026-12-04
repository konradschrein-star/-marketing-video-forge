"""Campaign B (AVATARITY OMNI 1.2 FLASH — 50% Price Slash + Live Custom Voices + Video Editing):
Builds completely separate Omni 1.2 Flash job manifests using LIVE Avatarity Custom Voices (cv_...)
and locked Reference Portraits so the ad ITSELF is meta-proof of $0.14/clip + persistent @Agent voices!
  - Video B1: 'THE $0.14 BOARDROOM MELTDOWN' (8 PS2 3D Reality-Drama Price-Shock clips)
  - Video B2: 'FOURTEEN CENTS AURA' (8 Photorealistic 35mm Escalating Aura clips)

STRICT GUARDRAILS:
  - ZERO cross-mixing with TubeAPI / Uploader.
  - ZERO upstream vendor names (no Google, Flow, Gemini, Veo, HeyGen, macaron_cookie, abra).
  - Prompt-designed custom voices ONLY — never claim MP3 voice cloning.
"""
from __future__ import annotations

import json
from pathlib import Path

BASE = Path(r"C:\Projekte\marketing-video-forge\campaigns\avatarity-omni-custom-voices")
PORTRAITS = BASE / "portraits"
VOICES = json.loads((BASE / "custom_voices.json").read_text(encoding="utf-8"))

PS2_STYLE = (
    "Early-2000s PlayStation 2 era stylized 3D CGI video game cutscene, crisp angular low-poly "
    "character models with smooth slightly glossy Gouraud shading, sharp chiseled anime-western "
    "facial geometry, exaggerated dramatic eyebrows and mouth animation, bright clean daytime "
    "video game lighting, zero photorealism, authentic 2005 3D corporate drama game aesthetic, "
    "no HUD, no subtitles, no captions, no text overlays, no watermark."
)

BOARDROOM = (
    "Inside a bright sunlit glass skyscraper boardroom overlooking a hazy stylized 3D city skyline, "
    "pale grey architectural walls, a dark polished conference table with a sleek silver tablet and "
    "printed pricing sheets, and two green potted plants by the windows."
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
        "av01_victor_brag", "Victor", "victor.jpg",
        "Centered medium close-up on @Victor standing proudly beside the conference table gesturing broadly with cocky salesman confidence.",
        "smug, fast-talking startup CEO bravado",
        "Our AI video plan is a steal! Two hundred bucks a month, fifty cents a clip!",
        "@Victor flashes an overly proud grin and adjusts his burgundy blazer lapels",
    ),
    drama_job(
        "av02_chloe_slash", "Chloe", "chloe.jpg",
        "Centered medium close-up on @Chloe seated calmly across the table glancing down at a sleek unbranded tablet then looking smoothly up with dry amusement.",
        "cool, crisp, devastatingly calm deadpan precision",
        "Avatarity just cut Omni one point two in half. Fourteen cents an eight-second clip. No subscription.",
        "@Chloe tilts the tablet calmly toward the table without changing expression",
    ),
    drama_job(
        "av03_victor_cope", "Victor", "victor.jpg",
        "Centered medium close-up on @Victor visibly nervous now, forcing a tight dismissive laugh while waving one hand.",
        "nervous, defensive, strained corporate dismissal",
        "Fourteen cents? Probably random voices every shot. And zero real video editing.",
        "@Victor wipes his forehead briefly and tries to force a confident smile",
    ),
    drama_job(
        "av04_chloe_voices", "Chloe", "chloe.jpg",
        "Centered medium close-up on @Chloe leaning slightly forward, hands folded neatly on the table, totally unbothered.",
        "sharp, matter-of-fact deadpan clarity",
        "Custom voices are live. Zero extra cost. Nine reference images and video editing from six cents.",
        "@Chloe gives a tiny serene nod and taps the table once",
    ),
    drama_job(
        "av05_don_meta", "Don", "don.jpg",
        "Dead-center symmetrical medium close-up on @Don seated at the head of the glass boardroom table, leaning forward slowly while looking straight toward the camera.",
        "deep, gravelly, unhurried billionaire calm",
        "Wait. Listen to us. Same exact voice across every single scene.",
        "@Don narrows his eyes slightly with quiet dry amusement",
    ),
    drama_job(
        "av06_chloe_twist", "Chloe", "chloe.jpg",
        "Tight clean medium close-up on @Chloe turning her gaze directly into the camera lens with an unmistakable knowing deadpan smirk.",
        "dry, witty, meta fourth-wall deadpan delivery",
        "Yeah. This entire video was made on Avatarity with custom voices.",
        "@Chloe raises one eyebrow slightly while holding direct eye contact with the camera",
    ),
    drama_job(
        "av07_victor_meltdown", "Victor", "victor.jpg",
        "Tight dramatic medium close-up on @Victor completely losing his composure, eyes bulging, grabbing both sides of his head in pure panic.",
        "loud, cracking, panicked corporate meltdown",
        "Fourteen cents?! Who is going to pay my two hundred dollar subscription?!",
        "@Victor drops both hands onto the conference table and stares ahead in horrified disbelief",
    ),
    drama_job(
        "av08_don_closer", "Don", "don.jpg",
        "Dead-center authoritative medium shot of @Don seated calmly at the head of the boardroom table holding a sleek black fountain pen.",
        "deep, slow, final stoic authority",
        "Mm. Nobody. Switch the whole studio to Avatarity dot dev.",
        "@Don calmly clicks the cap onto his black fountain pen and stares dead-straight into the camera without blinking",
    ),
]

# ============================================================================
# VIDEO B2: FOURTEEN CENTS AURA EDIT (Xi / Jensen 35mm Cinema Drop Style)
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
        "name": "ax01_opener",
        "aspect_ratio": "16:9",
        "duration": 8,
        "model": "omni-1.2-flash",
        "speaker": "CinemaBoss",
        "line": "Fourteen cents a clip. Custom voices free.",
        "reference_images": [str(PORTRAITS / "cinema_boss.jpg")],
        "voices": v_entry("CinemaBoss"),
        "prompt": (
            f"Continuous unbroken 50mm cinema shot, no scene cuts. {CINEMA_STYLE} "
            f"Inside a warm wood-paneled luxury film-studio penthouse overlooking city lights. @CinemaBoss "
            f"sits comfortably in a deep leather armchair swirling a tiny white porcelain espresso cup while "
            f"looking straight into the camera with an effortless amused half-smile. "
            f"@CinemaBoss begins speaking immediately at frame zero with rich, calm, deadpan movie-mogul authority: "
            f"\"Fourteen cents a clip. Custom voices free.\" Right as the final word ends, he sets the porcelain "
            f"cup neatly onto its saucer with a crisp audible click. {AUDIO_DLG}"
        ),
    },
    {
        "name": "ax02_hollywood_jets",
        "aspect_ratio": "16:9",
        "duration": 8,
        "model": "omni-1.2-flash",
        "prompt": (
            f"Continuous unbroken aerial 35mm cinema tracking shot, no scene cuts. {CINEMA_STYLE} "
            f"Three matte-black stealth fighter jets blast closely past the camera banking steeply through "
            f"golden sunset clouds in dramatic cinematic formation with glowing afterburners. {FOLEY_ONLY}"
        ),
    },
    {
        "name": "ax03_red_carpet_coin",
        "aspect_ratio": "16:9",
        "duration": 8,
        "model": "omni-1.2-flash",
        "reference_images": [str(PORTRAITS / "cinema_boss.jpg")],
        "prompt": (
            f"Continuous unbroken 85mm telephoto cinema shot, no scene cuts. {CINEMA_STYLE} "
            f"Outside a grand classical cinema theater premiere at night with flashing photographer strobes "
            f"and cheering crowds behind red velvet ropes. A gleaming black Rolls-Royce pulls smoothly to the curb; "
            f"the charismatic bearded man from the reference image in his bespoke black tuxedo steps out calmly "
            f"and flips a single gleaming silver coin into the air and catches it cleanly without breaking stride. "
            f"{FOLEY_ONLY}"
        ),
    },
    {
        "name": "ax04_benchpress_cameras",
        "aspect_ratio": "16:9",
        "duration": 8,
        "model": "omni-1.2-flash",
        "reference_images": [str(PORTRAITS / "cinema_boss.jpg")],
        "prompt": (
            f"Continuous unbroken 50mm gritty cinema medium-wide shot, no scene cuts. {CINEMA_STYLE} "
            f"Inside a moody dark-concrete luxury gym. The charismatic bearded man from the reference image "
            f"STILL WEARING HIS FULL BLACK TUXEDO AND BOW TIE lies on a heavy steel bench press, powerfully "
            f"pressing a massive chrome barbell whose ends are hilariously loaded with heavy matte-black "
            f"Hollywood cinema cameras and vintage brass studio microphones instead of gym weights; he presses "
            f"the barbell cleanly upward with heroic deadpan composure. {FOLEY_ONLY}"
        ),
    },
    {
        "name": "ax05_velvet_clapboard",
        "aspect_ratio": "16:9",
        "duration": 8,
        "model": "omni-1.2-flash",
        "prompt": (
            f"Continuous unbroken 50mm cinema shot, no scene cuts. {CINEMA_STYLE} "
            f"Inside a warm wood-paneled luxury Swiss boutique with glass display cabinets. A silver-haired "
            f"white-gloved concierge behind the polished counter smiles proudly as he slowly opens a heavy "
            f"velvet-lined black leather presentation case facing the camera, revealing a sleek matte-black "
            f"cinema slate clapboard cleanly engraved with crisp white text reading '$0.14 / CLIP' gleaming "
            f"under a museum spotlight. {FOLEY_ONLY}"
        ),
    },
    {
        "name": "ax06_voice_booth",
        "aspect_ratio": "16:9",
        "duration": 8,
        "model": "omni-1.2-flash",
        "prompt": (
            f"Continuous unbroken 35mm cinema dolly shot, no scene cuts. {CINEMA_STYLE} "
            f"Inside a warm golden-lit mahogany Hollywood voice-over recording studio behind acoustic glass. "
            f"Three wildly distinct stylish actors in bespoke evening attire stand side-by-side at three vintage "
            f"silver condenser microphones wearing studio headphones, nodding smoothly in confident unison as "
            f"the warm analog studio console meter peaks cleanly in front of them. {FOLEY_ONLY}"
        ),
    },
    {
        "name": "ax07_shred_200",
        "aspect_ratio": "16:9",
        "duration": 8,
        "model": "omni-1.2-flash",
        "reference_images": [str(PORTRAITS / "cinema_boss.jpg")],
        "prompt": (
            f"Continuous unbroken 50mm cinema shot, no scene cuts. {CINEMA_STYLE} "
            f"Inside a sleek sunlit modernist penthouse office. The charismatic bearded man from the reference "
            f"image in his black tuxedo casually feeds a thick crisp invoice boldly printed with '$200 / MO' "
            f"into a sleek brushed-steel paper shredder with one hand while calmly sipping espresso with his "
            f"other hand and smirking straight at the camera. {FOLEY_ONLY}"
        ),
    },
    {
        "name": "ax08_rooftop_slate",
        "aspect_ratio": "16:9",
        "duration": 8,
        "model": "omni-1.2-flash",
        "reference_images": [str(PORTRAITS / "cinema_boss.jpg")],
        "prompt": (
            f"Continuous unbroken 50mm twilight cinema shot, no scene cuts. {CINEMA_STYLE} "
            f"On a grand penthouse rooftop terrace overlooking a sparkling twilight skyline. The charismatic "
            f"bearded man from the reference image in his black tuxedo and sleek dark sunglasses walks smoothly "
            f"toward the camera, holds up a crisp matte-black cinema clapboard cleanly displaying white text "
            f"'AVATARITY.DEV', snaps the clapboard shut decisively, and strolls effortlessly past the lens. "
            f"{FOLEY_ONLY}"
        ),
    },
]

(BASE / "boardroom_jobs.json").write_text(json.dumps(BOARDROOM_JOBS, indent=2), encoding="utf-8")
(BASE / "aura_jobs.json").write_text(json.dumps(AURA_JOBS, indent=2), encoding="utf-8")
print(f"[Campaign B: Avatarity Omni 1.2] Wrote {len(BOARDROOM_JOBS)} boardroom + {len(AURA_JOBS)} aura jobs to {BASE}")
