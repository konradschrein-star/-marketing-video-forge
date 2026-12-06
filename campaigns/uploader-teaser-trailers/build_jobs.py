"""Uploader Free Drop — FOMO Teaser Trailer Omni 1.2 Flash Job Manifests:
  - Video 02: 'THE LEAK' (6 PS2 3D Boardroom Pre-Drop FOMO Skit clips using locked
    Elena / Marcus / Cole / Tara portraits + live Avatarity Custom Voices cv_...)
  - Video 03: 'EVERY FAKE UPLOADER DIES' (8 Photorealistic 35mm Cinema Teaser clips,
    T2V with verbatim broad-shouldered founder + explicit RAW UNCAPTIONED prefix)

Strict positioning: Pre-drop FOMO teaser hinting at the Free Zero-CDP Uploader +
Real Human Mouse Kinematics drop. Final CTA: 'Dropping soon.'
Zero mention of Avatarity, zero upstream vendor names, never claims 'undetectable'.
"""
from __future__ import annotations

import json
from pathlib import Path

BASE = Path(r"C:\Projekte\marketing-video-forge\campaigns\uploader-teaser-trailers")
SRC_UPLOADER = Path(r"C:\Projekte\marketing-video-forge\campaigns\uploader-free-launch\viral_uploader")
PORTRAITS = SRC_UPLOADER / "portraits"
VOICES = json.loads((SRC_UPLOADER / "custom_voices.json").read_text(encoding="utf-8"))

PS2_STYLE = (
    "RAW UNCAPTIONED VIDEO GAME CUTSCENE — ABSOLUTELY NO SUBTITLES, NO CAPTIONS, NO TEXT OVERLAYS ANYWHERE ON SCREEN. "
    "Early-2000s PlayStation 2 era stylized 3D CGI video game cutscene, crisp angular low-poly "
    "character models with smooth slightly glossy Gouraud shading, sharp chiseled anime-western "
    "facial geometry, exaggerated dramatic eyebrows and mouth animation, bright clean daytime "
    "video game lighting, zero photorealism, authentic 2005 3D corporate drama game aesthetic, "
    "no HUD, no watermark."
)

BOARDROOM = (
    "Inside a bright sunlit corporate high-rise conference room with floor-to-ceiling glass windows "
    "overlooking a hazy stylized 3D city skyline, pale grey walls, a long polished white-and-dark "
    "conference table with printed upload analytics papers, a sleek unbranded silver laptop and "
    "a sleek white computer mouse, and a potted green ficus tree by the window."
)

AUDIO_DLG = (
    "Audio design: crisp lip-synced English voice acting and subtle indoor office room tone ONLY. "
    "Strictly NO background music, NO musical score, NO soundtrack."
)

CINEMA_STYLE = (
    "RAW UNCAPTIONED 35MM CINEMA FILM FOOTAGE — ABSOLUTELY NO SUBTITLES, NO CAPTIONS, NO TEXT OVERLAYS ANYWHERE ON SCREEN. "
    "Ultra-photorealistic ARRI Alexa Mini LF anamorphic lens, rich natural film grain, physically "
    "grounded lighting, real textures, crisp natural motion, zero sci-fi neon, zero holograms, "
    "no watermark, no brand logos."
)

FOUNDER_DESC = (
    "an impossibly broad-shouldered, heavily muscular, deadpan charismatic tech founder in his late 30s "
    "with neatly slicked-back dark hair, strong square jaw, and calm amused half-smile, wearing a "
    "bespoke dark slate-blue tailored suit over a crisp white dress shirt and deep slate-blue silk tie"
)

AUDIO_FOLEY = (
    "Audio design: realistic environmental foley ONLY, no dialogue. "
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
        "td01_elena_leak", "Elena", "elena.jpg",
        "Centered medium close-up on @Elena leaning forward over the conference table in wide-eyed corporate panic, clutching a glowing smartphone in one hand.",
        "frantic, wide-eyed shocked disbelief",
        "Marcus! Did you just tease that we're dropping the real uploader for free?!",
        "@Elena slaps the phone face-up onto the conference table and stares in disbelief",
    ),
    drama_job(
        "td02_marcus_calm", "Marcus", "marcus.jpg",
        "Dead-center symmetrical medium close-up on @Marcus seated straight at the head of the conference table in front of sunlit skyscraper windows, hands clasped calmly beside a sleek white mouse.",
        "deep, gravelly, icy stoic deadpan calm",
        "Mm. Just the single-platform edition. Real mouse kinematics. Zero Playwright.",
        "@Marcus gives one slow, unbothered blink without moving a muscle",
    ),
    drama_job(
        "td03_tara_price", "Tara", "tara.jpg",
        "Centered medium close-up on @Tara leaning forward sharply across the table, eyes wide and eyebrows raised in loud exasperated outrage.",
        "sharp, loud exasperated disbelief",
        "People pay five hundred dollars a month for fake browser bots! They're gonna lose their minds!",
        "@Tara throws both hands up sharply and shakes her head",
    ),
    drama_job(
        "td04_cole_trace", "Cole", "cole.jpg",
        "Centered medium close-up on @Cole leaning back effortlessly in his conference chair in dark aviator sunglasses, totally relaxed with an amused smirk.",
        "effortless, laid-back cocky deadpan humor",
        "Wait till they see the cursor trace. Even we can't tell which one is human.",
        "@Cole casually nudges his sunglasses up with one finger and smirks",
    ),
    drama_job(
        "td05_elena_when", "Elena", "elena.jpg",
        "Centered medium close-up on @Elena leaning eagerly over the desk with wide stunned eyes, pressing both palms flat on the conference table.",
        "urgent, breathless curiosity",
        "So when does it actually go live?! Everyone in the DMs is asking!",
        "@Elena leans in waiting intently for his answer",
    ),
    drama_job(
        "td06_marcus_stamp", "Marcus", "marcus.jpg",
        "Dead-center symmetrical medium close-up on @Marcus at the head of the boardroom table holding a heavy classic wooden executive stamp above a crisp printed dossier.",
        "deep, gravelly, unhurried final deadpan authority",
        "Zero CDP. Local on your machine. Free. Dropping soon.",
        "@Marcus brings the heavy wooden stamp down firmly onto the paper with one decisive slam and stares straight into the camera",
    ),
]


AURA_JOBS: list[dict] = [
    {
        "name": "ta01_opener",
        "aspect_ratio": "16:9",
        "duration": 8,
        "model": "omni-1.2-flash",
        "line": "Every fake uploader dies this week. We're dropping the real one for free.",
        "prompt": (
            f"Continuous unbroken 50mm cinema shot, no scene cuts. {CINEMA_STYLE} "
            f"Inside a grand sunlit minimalist walnut-and-marble executive office. {FOUNDER_DESC} sits squarely "
            f"in a massive leather executive chair facing dead-straight into the camera with one hand resting calmly "
            f"on a sleek matte-white wireless computer mouse beside an unbranded silver laptop while two stoic suited "
            f"bodyguards stand motionless behind him. He begins speaking immediately at frame zero in one single crisp "
            f"continuous three-second breath with ZERO pauses between phrases, effortless deep deadpan confidence: "
            f"\"Every fake uploader dies this week. We're dropping the real one for free.\" Right as the final word ends, "
            f"he gives one crisp click on the white mouse and holds a cold amused half-smile. {AUDIO_DLG}"
        ),
    },
    {
        "name": "ta02_vault_unlock",
        "aspect_ratio": "16:9",
        "duration": 8,
        "model": "omni-1.2-flash",
        "prompt": (
            f"Continuous unbroken 50mm luxury cinema macro shot, no scene cuts. {CINEMA_STYLE} "
            f"Inside a warm dimly lit walnut-paneled private gallery vault. A distinguished silver-haired master craftsman "
            f"in a black turtleneck and crisp white cotton gloves stands behind a dark display table, smoothly unlatching "
            f"and swinging open a heavy matte-black velvet-lined titanium briefcase toward the camera as warm overhead light "
            f"illuminates a sleek white wireless computer mouse resting beside a brushed-steel engraved plaque clearly reading "
            f"'ZERO-CDP · FREE' in clean bold dark engraving. {AUDIO_FOLEY}"
        ),
    },
    {
        "name": "ta03_jets_break",
        "aspect_ratio": "16:9",
        "duration": 8,
        "model": "omni-1.2-flash",
        "prompt": (
            f"Continuous unbroken aerial 35mm cinema tracking shot, no scene cuts. {CINEMA_STYLE} "
            f"Three matte slate-grey stealth fighter jets scream closely past the camera banking sharply in tight formation "
            f"through dramatic golden-hour cloud decks, trailing crisp sweeping white vapor contrails across a cool pale sky. {AUDIO_FOLEY}"
        ),
    },
    {
        "name": "ta04_shred_bot_bill",
        "aspect_ratio": "16:9",
        "duration": 8,
        "model": "omni-1.2-flash",
        "prompt": (
            f"Continuous unbroken 50mm cinema shot, no scene cuts. {CINEMA_STYLE} "
            f"Inside a bright sunlit minimalist glass penthouse office. {FOUNDER_DESC} calmly sips a tiny white porcelain "
            f"espresso cup with one hand while feeding a crisp paper invoice clearly printed with bold dark text "
            f"'FAKE BOT $500/MO' straight into a sleek brushed-steel paper shredder with his other hand as white paper "
            f"ribbons pour out below, holding a calm amused deadpan smirk straight into the camera. {AUDIO_FOLEY}"
        ),
    },
    {
        "name": "ta05_motorcade_mouse",
        "aspect_ratio": "16:9",
        "duration": 8,
        "model": "omni-1.2-flash",
        "prompt": (
            f"Continuous unbroken 85mm telephoto cinema shot, no scene cuts. {CINEMA_STYLE} "
            f"Outside a monumental white limestone European grand courtyard archway at golden hour. A gleaming obsidian-black "
            f"luxury Maybach sedan glides to a smooth stop; the rear door swings open and {FOUNDER_DESC} steps out calmly "
            f"waving to a massive cheering crowd behind velvet ropes with flashing cameras, triumphantly holding up a sleek "
            f"minimalist matte-white wireless computer mouse in one hand. {AUDIO_FOLEY}"
        ),
    },
    {
        "name": "ta06_hypercar_drift",
        "aspect_ratio": "16:9",
        "duration": 8,
        "model": "omni-1.2-flash",
        "prompt": (
            f"Continuous unbroken low-angle high-speed tracking shot, no scene cuts. {CINEMA_STYLE} "
            f"At night on a wide floodlit modern race circuit under bright stadium lights. A sleek glossy deep slate-blue "
            f"hypercar executes an impossibly smooth sweeping drift through billowing white tire smoke straight toward "
            f"the camera, leaving a dull boxy grey sedan stalled far behind in the mist. {AUDIO_FOLEY}"
        ),
    },
    {
        "name": "ta07_benchpress_mice",
        "aspect_ratio": "16:9",
        "duration": 8,
        "model": "omni-1.2-flash",
        "prompt": (
            f"Continuous unbroken 50mm gritty cinema medium-wide shot, no scene cuts. {CINEMA_STYLE} "
            f"Inside an upscale moody architectural concrete gym. {FOUNDER_DESC} STILL WEARING HIS FULL TAILORED DARK "
            f"SLATE-BLUE SUIT AND TIE lies flat on a heavy weight bench, powerfully bench-pressing a massive chrome barbell "
            f"loaded on both ends with gleaming stacks of brushed-aluminum laptops and chrome studio weights; he presses "
            f"the barbell smoothly upward with heroic deadpan composure. {AUDIO_FOLEY}"
        ),
    },
    {
        "name": "ta08_rooftop_dropping_soon",
        "aspect_ratio": "16:9",
        "duration": 8,
        "model": "omni-1.2-flash",
        "prompt": (
            f"Continuous unbroken 50mm twilight cinema shot, no scene cuts. {CINEMA_STYLE} "
            f"On a minimalist white-marble penthouse rooftop terrace overlooking a sparkling twilight city skyline at blue hour, "
            f"an unbranded silver laptop and sleek white mouse sitting open on a low stone table beside him. {FOUNDER_DESC} "
            f"wearing sleek dark aviator sunglasses stands calmly facing the camera and smoothly holds up a crisp architectural "
            f"dark slate-blue metal placard clearly displaying clean bold white letters 'DROPPING SOON' right at chest height "
            f"with a knowing deadpan smirk, holding steady for the camera. {AUDIO_FOLEY}"
        ),
    },
]


def main() -> None:
    BASE.mkdir(parents=True, exist_ok=True)
    (BASE / "boardroom_jobs.json").write_text(json.dumps(BOARDROOM_JOBS, indent=2), encoding="utf-8")
    (BASE / "aura_jobs.json").write_text(json.dumps(AURA_JOBS, indent=2), encoding="utf-8")
    print(f"[uploader_teaser] Wrote {len(BOARDROOM_JOBS)} boardroom + {len(AURA_JOBS)} aura jobs to {BASE}")


if __name__ == "__main__":
    main()
