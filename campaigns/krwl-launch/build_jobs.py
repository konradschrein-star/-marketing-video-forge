"""Build Omni 1.2 Flash job manifests for krwl (https://github.com/konradschrein-star/krwl):
  - Video 02: 'THE $40,000 SCRAPER BILL' (8 PS2 3D Boardroom Reality-Drama clips w/ locked portraits + live cv_... voices)
  - Video 03: '286,000 BUSINESSES AURA EDIT' (8 Photorealistic 35mm Escalating Aura T2V clips)
"""
from __future__ import annotations

import json
from pathlib import Path

BASE = Path(r"C:\Projekte\marketing-video-forge\campaigns\krwl-launch")
PORTRAITS = BASE / "portraits"
VOICES = json.loads((BASE / "custom_voices.json").read_text(encoding="utf-8"))

PS2_STYLE = (
    "RAW UNCAPTIONED VIDEO GAME CUTSCENE — ABSOLUTELY NO SUBTITLES, NO CAPTIONS, NO TEXT OVERLAYS ANYWHERE ON SCREEN. "
    "Early-2000s PlayStation 2 era stylized 3D CGI video game cutscene, crisp angular low-poly "
    "character models with smooth slightly glossy Gouraud shading, sharp chiseled anime-western "
    "facial geometry, exaggerated dramatic eyebrows and mouth animation, bright clean daytime "
    "video game lighting, zero photorealism, authentic 2005 3D corporate drama game aesthetic, "
    "no HUD, no watermark."
)

BOARDROOM = (
    "Inside a bright sunlit glass high-rise conference room overlooking a hazy stylized 3D city skyline, "
    "pale grey architectural walls, a dark polished conference table with printed SaaS billing invoices "
    "and an unbranded sleek silver laptop, and potted green plants by the floor-to-ceiling windows."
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
            f"@{tag} begins speaking immediately at frame zero with {delivery}, speaking the line cleanly once without repeating any words: "
            f"\"{line}\" Right as the final word ends, {exit_action}. {AUDIO_DLG}"
        ),
    }


BOARDROOM_JOBS: list[dict] = [
    drama_job(
        "kr01_kira_bill", "Kira", "kira.jpg",
        "Centered medium close-up on @Kira leaning forward over the boardroom table in wide-eyed disbelief waving a thick printed software invoice.",
        "frantic, wide-eyed corporate shock",
        "Arthur! We spent forty thousand dollars on scraping credits last year!",
        "@Kira slaps the printed invoice flat onto the conference table and stares in disbelief",
    ),
    drama_job(
        "kr02_devon_vps", "Devon", "devon.jpg",
        "Centered medium close-up on @Devon leaning back effortlessly in his conference chair in dark sunglasses, totally calm and unbothered.",
        "effortless, laid-back, deadpan dry humor",
        "I pulled two hundred eighty-six thousand businesses on one five-dollar VPS.",
        "@Devon gives a slight smirk and casually adjusts his dark sunglasses with one finger",
    ),
    drama_job(
        "kr03_arthur_math", "Arthur", "arthur.jpg",
        "Dead-center symmetrical medium close-up on @Arthur seated straight at the head of the conference table in front of sunlit skyscraper windows, hands clasped calmly.",
        "deep, gravelly, unhurried stoic deadpan authority",
        "Mm. Five dollars versus forty thousand. I prefer five.",
        "@Arthur gives one slow, decisive nod without blinking",
    ),
    drama_job(
        "kr04_kira_keys", "Kira", "kira.jpg",
        "Centered medium close-up on @Kira flipping sharply through printed audit pages, eyebrows raised high in baffled incredulity.",
        "sharp, breathless disbelief",
        "Wait, where are the API keys?! How many packages did you even install?!",
        "@Kira looks up abruptly from the pages with wide stunned eyes",
    ),
    drama_job(
        "kr05_devon_zero", "Devon", "devon.jpg",
        "Centered medium close-up on @Devon resting one arm casually on the polished desk, aviator-cool posture in sleek dark sunglasses.",
        "dry, casual, effortlessly confident deadpan",
        "Zero API keys. Zero npm packages. Just Node and built-in SQLite.",
        "@Devon gives an effortless shrug and leans back in his chair",
    ),
    drama_job(
        "kr06_kira_insta", "Kira", "kira.jpg",
        "Tight medium close-up on @Kira staring down at a printed spreadsheet table then snapping her head up in total astonishment.",
        "stunned, incredulous amazement",
        "It even grabbed every Instagram handle, email, and phone number into a clean CSV?!",
        "@Kira holds the printed spreadsheet up with both hands in shock",
    ),
    drama_job(
        "kr07_arthur_stamp", "Arthur", "arthur.jpg",
        "Centered medium shot of @Arthur seated at the head of the conference table holding a heavy wooden rubber office stamp poised above a printed invoice.",
        "deep, icy, deadpan executive finality",
        "Mm. Cancel every scraper subscription today. Give Devon a raise.",
        "@Arthur slams the heavy wooden stamp squarely down onto the paper with a decisive loud thud and holds his stone-cold stare",
    ),
    drama_job(
        "kr08_devon_twist", "Devon", "devon.jpg",
        "Tight centered medium close-up on @Devon turning smoothly toward the camera lens with a subtle knowing deadpan smirk behind his dark sunglasses.",
        "cool, relaxed, dry fourth-wall deadpan twist delivery",
        "No need. I already open-sourced it on GitHub. It's called crawl. M-I-T license.",
        "@Devon taps the sleek silver laptop lid shut calmly with one hand while holding direct eye contact with the camera",
    ),
]

# ============================================================================
# VIDEO 03: ESCALATING ABSURD 35MM CINEMA AURA EDIT ("286,000 BUSINESSES AURA")
# ============================================================================
CINEMA_STYLE = (
    "RAW UNCAPTIONED 35MM CINEMA FILM FOOTAGE — ABSOLUTELY NO SUBTITLES, NO CAPTIONS, NO TEXT OVERLAYS ANYWHERE ON SCREEN. "
    "Ultra-photorealistic ARRI Alexa Mini LF anamorphic lens, rich natural film grain, physically grounded lighting, "
    "real textures, crisp natural motion, zero sci-fi neon, zero holograms, no watermark, no brand logos."
)

FOLEY_ONLY = (
    "Audio design: realistic environmental foley ONLY, no dialogue. "
    "Strictly NO background music, NO musical score, NO soundtrack."
)

FOUNDER = (
    "an impossibly broad-shouldered, heavily muscular, deadpan charismatic systems founder in his late 30s "
    "with neatly slicked-back dark hair, strong square jaw, and calm amused half-smile, wearing a bespoke "
    "dark slate-blue tailored suit over a crisp white dress shirt and deep slate-blue silk tie"
)

AURA_JOBS: list[dict] = [
    {
        "name": "ka01_opener",
        "aspect_ratio": "16:9",
        "duration": 8,
        "model": "omni-1.2-flash",
        "line": "Zero dependencies. Zero API keys. Open source.",
        "prompt": (
            f"Continuous unbroken 50mm cinema shot, no scene cuts. {CINEMA_STYLE} "
            f"Inside a grand sunlit minimalist walnut-and-marble library office with a brass globe on the desk. "
            f"{FOUNDER} sits squarely in a massive leather executive chair facing dead-straight into the camera "
            f"beside a sleek unbranded silver laptop while two stoic suited bodyguards stand motionless behind him. "
            f"He begins speaking immediately at frame zero with effortless, amused, deep deadpan confidence: "
            f"\"Zero dependencies. Zero API keys. Open source.\" Right as the final word ends, he taps the Enter "
            f"key once cleanly with a crisp audible click and gives a subtle knowing grin. {AUDIO_DLG}"
        ),
    },
    {
        "name": "ka02_jets",
        "aspect_ratio": "16:9",
        "duration": 8,
        "model": "omni-1.2-flash",
        "prompt": (
            f"Continuous unbroken aerial 35mm cinema tracking shot, no scene cuts. {CINEMA_STYLE} "
            f"Three matte slate-grey stealth fighter jets scream closely past the camera banking sharply "
            f"through bright high-altitude sunlit clouds in crisp tight formation, leaving sweeping white "
            f"vapor contrails curving across a clear pale blue sky. {FOLEY_ONLY}"
        ),
    },
    {
        "name": "ka03_globe_motorcade",
        "aspect_ratio": "16:9",
        "duration": 8,
        "model": "omni-1.2-flash",
        "prompt": (
            f"Continuous unbroken 85mm telephoto cinema shot, no scene cuts. {CINEMA_STYLE} "
            f"Outside a monumental white limestone European grand courtyard archway at golden hour. "
            f"A gleaming obsidian-black luxury Maybach sedan pulls smoothly to a stop; the rear door swings open "
            f"and {FOUNDER} steps out calmly waving to a massive cheering crowd behind velvet ropes with flashing "
            f"cameras, triumphantly holding up a tiny gleaming silver metal SSD drive in one hand. {FOLEY_ONLY}"
        ),
    },
    {
        "name": "ka04_shred_invoices",
        "aspect_ratio": "16:9",
        "duration": 8,
        "model": "omni-1.2-flash",
        "prompt": (
            f"Continuous unbroken 50mm cinema shot, no scene cuts. {CINEMA_STYLE} "
            f"Inside a bright sunlit minimalist glass penthouse office. {FOUNDER} calmly sips a tiny white "
            f"porcelain espresso cup with one hand while feeding a crisp paper billing invoice clearly printed "
            f"with bold dark text 'SCRAPER API $499/MO' straight into a sleek brushed-steel paper shredder "
            f"with his other hand, holding an amused deadpan smirk straight into the camera. {FOLEY_ONLY}"
        ),
    },
    {
        "name": "ka05_hypercar_drift",
        "aspect_ratio": "16:9",
        "duration": 8,
        "model": "omni-1.2-flash",
        "prompt": (
            f"Continuous unbroken low-angle high-speed tracking shot, no scene cuts. {CINEMA_STYLE} "
            f"At night on a wide floodlit modern race circuit under bright stadium lights. A sleek glossy "
            f"deep slate-blue hypercar executes an impossibly smooth sweeping drift through billowing white "
            f"tire smoke right toward the camera, while a boxy plain dull-grey delivery van stalls far behind it. "
            f"{FOLEY_ONLY}"
        ),
    },
    {
        "name": "ka06_benchpress_servers",
        "aspect_ratio": "16:9",
        "duration": 8,
        "model": "omni-1.2-flash",
        "prompt": (
            f"Continuous unbroken 50mm gritty cinema medium-wide shot, no scene cuts. {CINEMA_STYLE} "
            f"Inside an upscale moody architectural concrete gym. {FOUNDER} STILL WEARING HIS FULL TAILORED "
            f"DARK SLATE-BLUE SUIT AND TIE lies flat on a heavy weight bench, powerfully bench-pressing a massive "
            f"chrome barbell whose ends are hilariously stacked with heavy brushed-steel 1U VPS server rack "
            f"blades instead of gym weight plates; he presses the absurdly heavy barbell cleanly upward with "
            f"heroic deadpan composure. {FOLEY_ONLY}"
        ),
    },
    {
        "name": "ka07_velvet_briefcase",
        "aspect_ratio": "16:9",
        "duration": 8,
        "model": "omni-1.2-flash",
        "prompt": (
            f"Continuous unbroken 50mm cinema shot, no scene cuts. {CINEMA_STYLE} "
            f"Inside a warm wood-paneled Swiss haute-horlogerie luxury boutique with glass display cabinets. "
            f"A distinguished silver-haired master jeweler in a dark turtleneck and crisp white cotton gloves "
            f"stands behind a polished counter smiling proudly as he slowly opens a heavy dark leather "
            f"velvet-lined presentation briefcase facing the camera, revealing a sleek brushed-titanium plaque "
            f"cleanly engraved with bold crisp text reading '0 DEPS · MIT' beside a gleaming silver SSD under "
            f"a museum spotlight. {FOLEY_ONLY}"
        ),
    },
    {
        "name": "ka08_rooftop_closer",
        "aspect_ratio": "16:9",
        "duration": 8,
        "model": "omni-1.2-flash",
        "prompt": (
            f"Continuous unbroken 50mm twilight cinema shot, no scene cuts. {CINEMA_STYLE} "
            f"On a grand minimalist white-stone penthouse terrace overlooking a sparkling twilight skyline. "
            f"{FOUNDER} wearing sleek dark sunglasses stands beside a clean white marble table with a sleek "
            f"unbranded silver laptop; he casually holds up a crisp dark slate-blue placard cleanly printed "
            f"with bold white text reading 'KRWL · MIT', gives a calm knowing nod toward the camera, and "
            f"strolls effortlessly out of frame. {FOLEY_ONLY}"
        ),
    },
]

(BASE / "boardroom_jobs.json").write_text(json.dumps(BOARDROOM_JOBS, indent=2), encoding="utf-8")
(BASE / "aura_jobs.json").write_text(json.dumps(AURA_JOBS, indent=2), encoding="utf-8")
print(f"[krwl] Wrote {len(BOARDROOM_JOBS)} boardroom + {len(AURA_JOBS)} aura jobs to {BASE}")
