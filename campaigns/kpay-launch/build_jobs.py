"""KPay (konrads-crypto-payment-system) — Video 2 High-Aura 35mm Cinema Gymtok Drop Edit:
9 photorealistic ARRI Alexa Mini LF cinema clips locked to Konrad's Gymtok MP3 drop.
Strictly zero burned-in captions, zero sci-fi neon, zero vendor names.
"""
from __future__ import annotations

import json
from pathlib import Path

BASE = Path(r"C:\Projekte\marketing-video-forge\campaigns\kpay-launch")

CINEMA = (
    "RAW UNCAPTIONED 35MM CINEMA FILM FOOTAGE — ABSOLUTELY NO SUBTITLES, NO CAPTIONS, NO TEXT OVERLAYS ANYWHERE ON SCREEN. "
    "Ultra-photorealistic ARRI Alexa Mini LF anamorphic lens, rich natural film grain, physically grounded lighting, "
    "real textures, crisp natural motion, zero sci-fi neon, zero holograms, no watermark, no brand logos."
)

FOUNDER = (
    "an impossibly broad-shouldered, heavily muscular, deadpan charismatic systems founder in his late 30s "
    "with neatly slicked-back dark hair, strong square jaw, and calm amused half-smile, wearing a bespoke "
    "dark slate-blue tailored suit over a crisp white dress shirt and deep slate-blue silk tie"
)

AUDIO_FOLEY = (
    "Audio design: realistic environmental foley ONLY, no dialogue. "
    "Strictly NO background music, NO musical score, NO soundtrack."
)

AUDIO_DLG = (
    "Audio design: crisp lip-synced English voice acting and subtle indoor office room tone ONLY. "
    "Strictly NO background music, NO musical score, NO soundtrack."
)

JOBS: list[dict] = [
    {
        "name": "kp01_vault_unplug",
        "aspect_ratio": "16:9",
        "duration": 8,
        "model": "omni-1.2-flash",
        "prompt": (
            f"Continuous unbroken 50mm luxury cinema medium shot, no scene cuts. {CINEMA} "
            f"Inside a grand sunlit minimalist walnut-and-marble executive office. {FOUNDER} sits calmly at a dark mahogany "
            f"desk beside an unbranded silver laptop, smoothly unplugging a sleek small brushed-titanium USB hardware cold "
            f"wallet device from the laptop, placing it neatly inside a heavy matte-black steel desk safe, and turning the "
            f"steel latch locked with calm deadpan confidence. {AUDIO_FOLEY}"
        ),
    },
    {
        "name": "kp02_hacker_zero",
        "aspect_ratio": "16:9",
        "duration": 8,
        "model": "omni-1.2-flash",
        "prompt": (
            f"Continuous unbroken 50mm moody cinema medium shot, no scene cuts. {CINEMA} "
            f"Inside a dimly lit dark-slate server room with matte black server racks in soft focus behind. A frantic young "
            f"hacker in a dark charcoal hoodie leans intently over a crisp matte terminal monitor angled clearly toward the "
            f"camera displaying clean large stark white monospace text 'PRIVATE KEYS: 0' and beneath it 'STEALABLE: $0.00' "
            f"on a dark slate screen; the hacker freezes, drops his hands from the keyboard in total stunned disbelief, and "
            f"stares blankly at the zero balance. {AUDIO_FOLEY}"
        ),
    },
    {
        "name": "kp03_founder_opener",
        "aspect_ratio": "16:9",
        "duration": 8,
        "model": "omni-1.2-flash",
        "line": "Hack my server. You get zero.",
        "prompt": (
            f"Continuous unbroken 50mm cinema shot, no scene cuts. {CINEMA} "
            f"Inside a grand sunlit minimalist walnut-and-marble executive office. {FOUNDER} sits squarely in a massive "
            f"leather executive chair facing dead-straight into the camera behind a polished desk with an unbranded silver "
            f"laptop while two stoic suited bodyguards stand motionless behind him. He begins speaking immediately at frame "
            f"zero in one crisp continuous two-second breath with ZERO pauses, deep gravelly icy deadpan confidence: "
            f"\"Hack my server. You get zero.\" Right as the final word ends, he leans back slightly with a cold knowing "
            f"half-smile and holds unbroken eye contact straight into the camera. {AUDIO_DLG}"
        ),
    },
    {
        "name": "kp04_jets_break",
        "aspect_ratio": "16:9",
        "duration": 8,
        "model": "omni-1.2-flash",
        "prompt": (
            f"Continuous unbroken aerial 35mm cinema tracking shot, no scene cuts. {CINEMA} "
            f"Three matte slate-grey stealth fighter jets scream closely past the camera banking sharply in tight tactical "
            f"formation through dramatic sunlit high-altitude cloud decks, leaving sweeping white vapor contrails across "
            f"a crisp pale blue sky. {AUDIO_FOLEY}"
        ),
    },
    {
        "name": "kp05_shred_gateway",
        "aspect_ratio": "16:9",
        "duration": 8,
        "model": "omni-1.2-flash",
        "prompt": (
            f"Continuous unbroken 50mm cinema shot, no scene cuts. {CINEMA} "
            f"Inside a bright sunlit minimalist glass penthouse office. {FOUNDER} calmly sips a tiny white porcelain "
            f"espresso cup with one hand while feeding a crisp paper invoice clearly printed with bold dark text "
            f"'GATEWAY FEE 1.5% FROZEN' straight into a sleek brushed-steel paper shredder centered in frame as white "
            f"paper ribbons pour out below, holding a calm amused deadpan smirk straight into the camera. {AUDIO_FOLEY}"
        ),
    },
    {
        "name": "kp06_titanium_case",
        "aspect_ratio": "16:9",
        "duration": 8,
        "model": "omni-1.2-flash",
        "prompt": (
            f"Continuous unbroken 50mm luxury cinema macro shot, no scene cuts. {CINEMA} "
            f"Inside a warm dimly lit walnut-paneled private gallery vault. A distinguished silver-haired master craftsman "
            f"in a black turtleneck and crisp white cotton gloves stands behind a dark display table, smoothly unlatching "
            f"and swinging open a heavy matte-black velvet-lined titanium briefcase toward the camera as warm overhead light "
            f"illuminates a sleek brushed-steel cold hardware wallet resting beside a precision-engraved steel plaque clearly "
            f"reading '0% FEE · 0 KEYS' in clean bold dark engraving. {AUDIO_FOLEY}"
        ),
    },
    {
        "name": "kp07_hypercar_drift",
        "aspect_ratio": "16:9",
        "duration": 8,
        "model": "omni-1.2-flash",
        "prompt": (
            f"Continuous unbroken low-angle high-speed tracking shot, no scene cuts. {CINEMA} "
            f"At night on a wide floodlit modern race circuit under bright stadium lights. A sleek glossy deep slate-blue "
            f"hypercar executes an impossibly smooth sweeping drift through billowing white tire smoke right toward the "
            f"camera, leaving a dull boxy plain-grey armored bank van stalled far behind in the mist. {AUDIO_FOLEY}"
        ),
    },
    {
        "name": "kp08_gym_benchpress",
        "aspect_ratio": "16:9",
        "duration": 8,
        "model": "omni-1.2-flash",
        "prompt": (
            f"Continuous unbroken 50mm gritty cinema medium-wide shot, no scene cuts. {CINEMA} "
            f"Inside an upscale moody architectural concrete gym with dramatic overhead spotlights. {FOUNDER} STILL WEARING "
            f"HIS FULL TAILORED DARK SLATE-BLUE SUIT AND TIE lies flat on a heavy weight bench, powerfully bench-pressing "
            f"a massive chrome barbell loaded on both ends with heavy brushed-steel vault plates and server rack blades; "
            f"he presses the barbell smoothly upward with heroic deadpan composure. {AUDIO_FOLEY}"
        ),
    },
    {
        "name": "kp09_rooftop_kpay",
        "aspect_ratio": "16:9",
        "duration": 8,
        "model": "omni-1.2-flash",
        "prompt": (
            f"Continuous unbroken 50mm twilight cinema shot, no scene cuts. {CINEMA} "
            f"On a minimalist white-marble penthouse rooftop terrace overlooking a sparkling twilight city skyline at blue hour, "
            f"an unbranded silver laptop resting on a low stone table beside him. {FOUNDER} wearing sleek dark aviator "
            f"sunglasses stands calmly facing the camera and smoothly raises a crisp architectural dark slate-blue metal "
            f"placard clearly displaying clean bold white letters 'KPAY · 0% FEE' centered at chest height with a knowing "
            f"deadpan smirk, holding steady for the camera. {AUDIO_FOLEY}"
        ),
    },
]


def main() -> None:
    BASE.mkdir(parents=True, exist_ok=True)
    (BASE / "cinema_jobs.json").write_text(json.dumps(JOBS, indent=2), encoding="utf-8")
    print(f"[kpay] Wrote {len(JOBS)} cinema jobs to {BASE / 'cinema_jobs.json'}")


if __name__ == "__main__":
    main()
