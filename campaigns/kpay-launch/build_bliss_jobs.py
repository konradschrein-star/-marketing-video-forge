"""KPay (konrads-crypto-payment-system) — Video 2: 1-of-1 Iconic Comedy Film
'Meadow Bliss -> Spa Money Pings -> Sped-Up FINANZAMT Jump Scare'
5 bespoke Omni 1.2 Flash clips locked to two fresh iconic reference portraits:
  - bliss_ceo.jpg (sun-drenched Euro-tech CEO in round gold glasses & white linen)
  - finanzamt_officer.jpg (stern 55yo German Finanzamt auditor in grey 90s suit)
Strictly zero recycled tropes, zero hacker taunts, zero burned-in subtitles, zero background music.
"""
from __future__ import annotations

import json
import shutil
from pathlib import Path

BASE = Path(r"C:\Projekte\marketing-video-forge\campaigns\kpay-launch")
PORTRAITS = BASE / "portraits"
BRAIN_DIR = Path(r"C:\Users\konra\.gemini\antigravity-cli\brain\0a4d3e88-b5d0-4fe4-af6c-150032dc5bb3")

SRC_CEO = BRAIN_DIR / "bliss_ceo_1796679948123.jpg"
SRC_FINANZAMT = BRAIN_DIR / "finanzamt_officer_1796679957009.jpg"

CINEMA_SUN = (
    "RAW UNCAPTIONED 35MM CINEMA FILM FOOTAGE — ABSOLUTELY NO SUBTITLES, NO CAPTIONS, NO TEXT OVERLAYS ANYWHERE ON SCREEN. "
    "Ultra-photorealistic ARRI Alexa Mini LF 35mm cinema lens, rich warm golden-hour natural sunlight, authentic film grain, "
    "physically grounded natural motion, real clothing folds and skin texture, zero neon, zero watermark, no logos."
)

CINEMA_SPA = (
    "RAW UNCAPTIONED 35MM CINEMA FILM FOOTAGE — ABSOLUTELY NO SUBTITLES, NO CAPTIONS, NO TEXT OVERLAYS ANYWHERE ON SCREEN. "
    "Ultra-photorealistic ARRI Alexa Mini LF 50mm cinema lens, warm sunlit luxury Alpine wooden cedar-and-travertine spa "
    "with gentle drifting steam, rich natural film grain, authentic tactile textures, zero neon, zero watermark, no logos."
)

AUDIO_DLG_OUTDOOR = (
    "Audio design: natural crisp lip-synced English voice acting (light cheerful European startup founder tone) "
    "and gentle outdoor meadow breeze ONLY. Strictly NO background music, NO musical score, NO soundtrack."
)

AUDIO_DLG_SPA = (
    "Audio design: natural crisp lip-synced English voice acting (relaxed blissful European startup founder tone) "
    "and faint calm spa water/steam room ambience ONLY. Strictly NO background music, NO musical score, NO soundtrack."
)

AUDIO_FOLEY = (
    "Audio design: realistic environmental foley ONLY, no dialogue. "
    "Strictly NO background music, NO musical score, NO soundtrack."
)


def main() -> None:
    PORTRAITS.mkdir(parents=True, exist_ok=True)
    dst_ceo = PORTRAITS / "bliss_ceo.jpg"
    dst_finanzamt = PORTRAITS / "finanzamt_officer.jpg"
    shutil.copy2(SRC_CEO, dst_ceo)
    shutil.copy2(SRC_FINANZAMT, dst_finanzamt)

    jobs: list[dict] = [
        {
            "name": "kb01_meadow_skip",
            "aspect_ratio": "16:9",
            "duration": 8,
            "model": "omni-1.2-flash",
            "line": "Ah, my life is so good since I started taking crypto straight to my own wallet. Zero fees.",
            "reference_images": [str(dst_ceo)],
            "prompt": (
                f"Continuous unbroken 35mm wide-medium tracking shot, no scene cuts. {CINEMA_SUN} "
                "A vast sunlit green Alpine grassland meadow overflowing with yellow, white, and lavender wildflowers "
                "under a clear golden-hour sky with hazy mountains far behind. The blissfully smiling young European man "
                "from the reference image — tousled golden-brown hair, round gold-rimmed amber sunglasses, unbuttoned crisp "
                "white linen shirt, silver chain, loose beige linen trousers — skips and hops joyfully across the flowering "
                "meadow with both arms flung wide open in pure carefree Sound-of-Music euphoria, beaming straight toward "
                "the moving camera. He begins speaking immediately at frame zero in one breezy, joyful, genuinely amused "
                "continuous breath with ZERO pauses and a happy laugh in his voice: "
                "\"Ah, my life is so good since I started taking crypto straight to my own wallet. Zero fees.\" "
                f"Right as he finishes speaking, he throws his head back laughing and leaps happily over a patch of daisies. {AUDIO_DLG_OUTDOOR}"
            ),
        },
        {
            "name": "kb02_meadow_jump",
            "aspect_ratio": "16:9",
            "duration": 6,
            "model": "omni-1.2-flash",
            "reference_images": [str(dst_ceo)],
            "prompt": (
                f"Continuous unbroken 35mm low-angle tracking cinema shot from inside tall blooming wildflowers looking slightly up, no scene cuts. {CINEMA_SUN} "
                "Bright sunlit golden Alpine wildflower meadow with floating golden pollen in the air. The joyfully grinning "
                "European man from the reference image — tousled golden-brown hair, round gold-rimmed amber sunglasses, "
                "unbuttoned crisp white linen shirt — runs playfully through the waist-high flowers and performs an absurdly "
                "ecstatic, carefree mid-air leap with arms spread wide open toward the sun, tossing a handful of white flower "
                f"petals into the golden light with total unbothered bliss. {AUDIO_FOLEY}"
            ),
        },
        {
            "name": "kb03_spa_pings",
            "aspect_ratio": "16:9",
            "duration": 8,
            "model": "omni-1.2-flash",
            "line": "No gateway taking a cut. No frozen accounts. Just money hitting my wallet.",
            "reference_images": [str(dst_ceo)],
            "prompt": (
                f"Continuous unbroken 50mm cinema medium shot, no scene cuts. {CINEMA_SPA} "
                "Inside a serene luxury wooden Alpine thermal spa with gentle warm steam curling over a calm mineral pool behind. "
                "The blissfully smiling young European man from the reference image — tousled golden-brown hair, round gold-rimmed "
                "amber sunglasses — reclines luxuriously on a plush white spa daybed wearing a thick fluffy white terrycloth "
                "bathrobe with a crisp white towel draped loosely around his neck, holding a sleek modern smartphone in his hands. "
                "He glances casually down at his phone screen with a delighted smile, then looks warmly straight into the camera "
                "and begins speaking immediately at frame zero in a relaxed, breezy, completely unbothered voice with ZERO pauses: "
                "\"No gateway taking a cut. No frozen accounts. Just money hitting my wallet.\" "
                f"Right as he finishes, he glances happily back down at his smartphone screen and chuckles softly in pure peace. {AUDIO_DLG_SPA}"
            ),
        },
        {
            "name": "kb04_spa_zen_phone",
            "aspect_ratio": "16:9",
            "duration": 6,
            "model": "omni-1.2-flash",
            "reference_images": [str(dst_ceo)],
            "prompt": (
                f"Continuous unbroken 50mm intimate cinema close-up, no scene cuts. {CINEMA_SPA} "
                "Inside the steaming cedar-wood luxury spa. The blissfully relaxed young European man from the reference image "
                "— tousled golden-brown hair, round gold-rimmed amber sunglasses, fluffy white spa bathrobe — leans back "
                "serenely against a white linen pillow holding his smartphone tilted toward himself. Every second his smile "
                "grows wider and more peaceful as he watches his phone light up, takes a slow blissful sip from a glass of "
                "chilled cucumber water, rests the glass down, and slowly closes his eyes with a serene deeply contented sigh "
                f"as soft warm steam drifts across his face. {AUDIO_FOLEY}"
            ),
        },
        {
            "name": "kb05_finanzamt_jumpscare",
            "aspect_ratio": "16:9",
            "duration": 6,
            "model": "omni-1.2-flash",
            "reference_images": [str(dst_finanzamt)],
            "prompt": (
                "Continuous unbroken 24mm wide-angle handheld horror-comedy cinema shot, no scene cuts. "
                "RAW UNCAPTIONED 35MM CINEMA FILM FOOTAGE — ABSOLUTELY NO SUBTITLES, NO CAPTIONS, NO WATERMARK. "
                "Inside a steaming wooden luxury Alpine spa hallway whose heavy double wooden doors suddenly SLAM VIOLENTLY "
                "WIDE OPEN under cold stark clinical light. Out of the steam bursts the stern, utterly humorless 55-year-old "
                "German man from the reference image — graying slicked hair, cold deadpan scowl, rectangular silver wire-frame "
                "glasses, beige dress shirt, dark striped tie, boxy dull-grey 1990s wool suit — sprinting aggressively straight "
                "down the center of frame directly toward the camera lens at full relentless speed! As he charges right up to "
                "an intense terrifying close-up filling the lens with his cold deadpan glare, he thrusts a thick beige official "
                "German cardboard binder straight forward toward the camera clearly stamped across the cover in huge bold stark "
                "black block letters 'FINANZAMT' so the word 'FINANZAMT' is unmistakable and sharply legible right next to his "
                "dead-serious face! "
                "Audio design: heavy wooden door slam, urgent heavy dress-shoe footsteps pounding on stone, sharp paper folder rustle ONLY. "
                "Strictly NO dialogue, NO background music, NO soundtrack."
            ),
        },
    ]

    out_json = BASE / "bliss_jobs.json"
    out_json.write_text(json.dumps(jobs, indent=2), encoding="utf-8")
    print(f"Wrote {len(jobs)} jobs -> {out_json}")


if __name__ == "__main__":
    main()
