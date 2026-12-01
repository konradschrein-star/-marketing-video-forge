#!/usr/bin/env python3
"""Shot list for 3 brand-new TubeAPI.io Syndicate/Mafia Drama ads (2026-12-01).

Every prompt enforces the upgraded syndicate-drama-video contract:
- Verbatim character bibles across every shot of an ad
- Tight 6-14 word lines spoken from frame zero so 2-3s remain for the exit action
- Spoken pronunciation written as 'Tube A-P-I' so Omni 1.2 never slurs 'TubeAPI'
- Cool steel-slate monitor glow + warm tungsten candlelight (zero cyan neon)
- Plain unbranded matte-black laptop lid (zero Apple/brand logos)
- Strictly NO background music (still Demucs-isolated in post as L0 guardrail)
"""
from __future__ import annotations

import json
from pathlib import Path

BASE = Path(__file__).resolve().parent

DON = (
    "the boss, a commanding 60-year-old silver-haired European crime boss with a neatly trimmed silver beard, "
    "in a bespoke charcoal three-piece wool suit, crisp white pocket square, and heavy black cashmere overcoat"
)
BRUNO = (
    "the enforcer, a broad-shouldered 38-year-old bald man with a short dark beard and stoic expression, "
    "in a tailored black wool overcoat and black leather gloves"
)
NICO = (
    "the nephew, a nervous 25-year-old slim man with slicked-back dark hair and a thin mustache, "
    "in a dark burgundy tailored blazer over an open-collar black shirt"
)
BOOK = (
    "the bookkeeper, a sharp 58-year-old woman with silver-streaked dark hair pulled into a tight bun, "
    "dark tortoiseshell glasses, wearing a tailored charcoal turtleneck under a dark blazer"
)
GURU = (
    "the rival video agency founder, a flashy 34-year-old man with slicked-back dark hair in an expensive cream suit "
    "and tinted designer sunglasses, holding a folding reflector"
)

AUDIO = (
    "Audio design: crisp, close-mic lip-synced English dialogue and subtle natural room foley ONLY. "
    "Strictly NO background music, NO musical score, NO synth drone."
)
AUDIO_FOLEY = (
    "Audio design: subtle natural room foley ONLY, no dialogue. "
    "Strictly NO background music, NO musical score."
)
NEG = (
    "background music, musical score, soundtrack, orchestral music, synth beat, singing, watermark, subtitles, "
    "captions, text overlay, logo, apple logo, brand logo, UI overlay, rounded corners, film gate border, "
    "vignette frame, cartoon, illustration, deformed hands, extra fingers, real firearm, metal gun, cyan neon"
)

TRATTORIA = (
    "a candlelit mahogany back room of an old trattoria at night, dark leather booth, crisp white tablecloth, "
    "snow falling softly past a fogged window, warm tungsten key light and deep filmic shadows"
)
OFFICE = (
    "a dim wood-paneled back office at night, a wall of twelve glowing steel-blue monitors in the background "
    "playing different YouTube video channels, a vintage brass desk lamp, warm mahogany and deep obsidian shadows"
)
WAREHOUSE = (
    "a vast dark concrete warehouse at night, shafts of cold silver-blue moonlight through high industrial windows, "
    "a single unbranded matte-black laptop with a plain logo-free lid glowing softly on a steel crate in the center, "
    "neatly banded stacks of hundred-dollar bills in the shadows"
)


def talk(lens: str, setting: str, framing: str, speaker: str, line: str, exit_action: str) -> str:
    return (
        f"Continuous unbroken {lens} anamorphic 35mm crime-drama shot, no scene cuts, full-frame cinema image "
        f"with crisp square edges to all four corners. {setting}. {framing} "
        f"{speaker[0].upper() + speaker[1:]} begins speaking immediately at frame zero with crisp, clear, deadpan delivery: "
        f"\"{line}\" Right after the final word, {exit_action}, holding the moment naturally to the end of the shot. {AUDIO}"
    )


def broll(setting: str, action: str) -> str:
    return (
        f"Continuous unbroken 35mm anamorphic crime-drama shot, no scene cuts, full-frame cinema image "
        f"with crisp square edges to all four corners. {setting}. {action} {AUDIO_FOLEY}"
    )


JOBS: list[dict] = [
    # =========================================================================
    # AD 1: THE INVOICE (Trattoria Back Room - $40k agency vs TubeAPI.io)
    # =========================================================================
    {
        "name": "t1_00_ext_trattoria",
        "ad": 1,
        "line": "",
        "prompt": broll(
            "a quiet cobblestone street at night in gentle snowfall, warm amber light glowing through the tall frosted windows of an old trattoria",
            "Slow cinematic tracking shot as a sleek black vintage sedan glides to a stop in the snow outside the trattoria, warm headlights slicing through snowflakes, no people speaking.",
        ),
    },
    {
        "name": "t1_01_nephew_invoice",
        "ad": 1,
        "line": "Uncle, big news. Forty thousand dollars. Thirty videos. Agency quality.",
        "subtitle_lines": ["Uncle, big news.", "$40,000. Thirty videos.", "Agency quality."],
        "prompt": talk(
            "50mm", TRATTORIA,
            f"Medium two-shot across the white tablecloth: {DON} sits calmly holding a tiny porcelain espresso cup while {NICO} stands proudly beside the booth sliding a thick paper invoice onto the table.",
            "the nephew", "Uncle, big news. Forty thousand dollars. Thirty videos. Agency quality.",
            "the boss slowly lowers his espresso cup onto the saucer with a sharp porcelain click and locks an ice-cold stare onto him",
        ),
    },
    {
        "name": "t1_02_boss_forty",
        "ad": 1,
        "line": "Forty thousand dollars. For thirty videos. You are breaking my heart.",
        "subtitle_lines": ["$40,000.", "For thirty videos.", "You are breaking my heart."],
        "prompt": talk(
            "85mm", TRATTORIA,
            f"Tight cinematic close-up on {DON} seated in the leather booth, warm candlelight on half his face, deep shadows on the other; {BRUNO} stands motionless in soft focus behind him.",
            "the boss", "Forty thousand dollars. For thirty videos. You are breaking my heart.",
            "the enforcer behind him slowly pulls his black leather glove tighter with an audible leather creak while the boss stays completely still",
        ),
    },
    {
        "name": "t1_03_boss_tubeapi",
        "ad": 1,
        "line": "We use Tube A-P-I. One endpoint. Every model. Pennies a clip.",
        "subtitle_lines": ["We use TubeAPI.io.", "One endpoint. Every model.", "Pennies a clip."],
        "prompt": talk(
            "50mm", TRATTORIA,
            f"{BRUNO} sets a slim unbranded matte-black laptop with a plain logo-free lid onto the white tablecloth and opens it; cool steel-blue screen light softly illuminates the face of {DON}.",
            "the boss", "We use Tube A-P-I. One endpoint. Every model. Pennies a clip.",
            "the boss rotates the glowing laptop smoothly with two fingers toward the nephew with a calm, unbothered nod",
        ),
    },
    {
        "name": "t1_04_broll_laptop_cash",
        "ad": 1,
        "line": "",
        "prompt": broll(
            TRATTORIA,
            "Slow smooth macro dolly-in on a slim unbranded matte-black laptop with a plain lid glowing with cool steel-blue light on a white tablecloth beside a tiny espresso cup and neat banded stacks of hundred-dollar bills, candle flames gently flickering, no people speaking.",
        ),
    },
    {
        "name": "t1_05_nephew_contract",
        "ad": 1,
        "line": "Pennies? Uncle, I signed a twelve month retainer.",
        "subtitle_lines": ["Pennies?", "Uncle, I signed a twelve-month retainer."],
        "prompt": talk(
            "85mm", TRATTORIA,
            f"Close-up on {NICO}, his pale face lit from below by the cool steel-blue glow of a laptop screen, eyes wide with sudden dread.",
            "the nephew", "Pennies? Uncle, I signed a twelve month retainer.",
            "he swallows hard, blinks rapidly, and slowly tugs at his shirt collar with two trembling fingers",
        ),
    },
    {
        "name": "t1_06_boss_exit",
        "ad": 1,
        "line": "Cancel it. The family runs on Tube A-P-I now.",
        "subtitle_lines": ["Cancel it.", "The family runs on TubeAPI.io now."],
        "prompt": talk(
            "35mm", TRATTORIA,
            f"{DON} rises smoothly from the booth, buttons his black cashmere overcoat, while {BRUNO} opens the heavy wooden door to the snowy street.",
            "the boss", "Cancel it. The family runs on Tube A-P-I now.",
            "the boss adjusts his collar and walks calmly out into the falling snow while the enforcer follows and closes the door behind them",
        ),
    },

    # =========================================================================
    # AD 2: THE HUNDRED CHANNELS (Monitor Wall Office - Scaling Faceless Channels)
    # =========================================================================
    {
        "name": "t2_00_broll_monitors",
        "ad": 2,
        "line": "",
        "prompt": broll(
            OFFICE,
            "Slow wide tracking shot across a wall of twelve crisp steel-blue glowing monitors playing cinematic footage in dark unison inside a mahogany syndicate office, a vintage brass lamp glowing on a heavy desk, no people speaking.",
        ),
    },
    {
        "name": "t2_01_book_hundred",
        "ad": 2,
        "line": "One hundred channels uploaded overnight. Twelve languages. Zero late edits.",
        "subtitle_lines": ["100 channels uploaded overnight.", "Twelve languages.", "Zero late edits."],
        "prompt": talk(
            "50mm", OFFICE,
            f"Medium shot in front of the glowing monitor wall: {BOOK} stands beside the mahogany desk closing a black leather ledger as {DON} listens quietly from his leather chair.",
            "the bookkeeper", "One hundred channels uploaded overnight. Twelve languages. Zero late edits.",
            "she rests her hand firmly on the leather ledger and glances sharply over her glasses toward the nephew",
        ),
    },
    {
        "name": "t2_02_nephew_actors",
        "ad": 2,
        "line": "Wait, Uncle. How many editors and voice actors do we even have?",
        "subtitle_lines": ["Wait, Uncle.", "How many editors and voice actors", "do we even have?"],
        "prompt": talk(
            "85mm", OFFICE,
            f"Close-up on {NICO} standing in the dim office, looking left and right in genuine confusion at the empty chairs and glowing monitor wall behind him.",
            "the nephew", "Wait, Uncle. How many editors and voice actors do we even have?",
            "he cranes his neck peering toward the empty hallway door looking for a crew that does not exist",
        ),
    },
    {
        "name": "t2_03_boss_zero",
        "ad": 2,
        "line": "Zero. One endpoint. Tube A-P-I. Every video. Every voice.",
        "subtitle_lines": ["Zero.", "One endpoint. TubeAPI.io.", "Every video. Every voice."],
        "prompt": talk(
            "85mm", OFFICE,
            f"Tight cinematic close-up on {DON} seated in the leather chair, warm brass desk lamp on one side and cool steel-blue monitor light on the other, completely serene.",
            "the boss", "Zero. One endpoint. Tube A-P-I. Every video. Every voice.",
            "he calmly taps a single key on a matte-black laptop in front of him and leans back into the shadow",
        ),
    },
    {
        "name": "t2_04_book_phone",
        "ad": 2,
        "line": "Boss. Channel forty-seven says he needs a weekend off.",
        "subtitle_lines": ["Boss.", "Channel 47 says he needs a weekend off."],
        "prompt": talk(
            "50mm", OFFICE,
            f"Medium close-up on {BOOK} holding a heavy black vintage rotary telephone receiver to her ear beside the monitor wall, completely deadpan.",
            "the bookkeeper", "Boss. Channel forty-seven says he needs a weekend off.",
            "she covers the mouthpiece with one hand and looks steadily across the room toward the boss waiting for his order",
        ),
    },
    {
        "name": "t2_05_boss_apicall",
        "ad": 2,
        "line": "Channel forty-seven is an A-P-I call. Bruno.",
        "subtitle_lines": ["Channel 47 is an API call.", "Bruno."],
        "prompt": talk(
            "50mm", OFFICE,
            f"Medium two-shot: {DON} sits calmly in the foreground while {BRUNO} stands beside the wall of glowing steel-blue monitors behind him.",
            "the boss", "Channel forty-seven is an A-P-I call. Bruno.",
            "the enforcer reaches calmly behind one glowing monitor and yanks the thick power cord out so that single screen snaps to black",
        ),
    },
    {
        "name": "t2_06_book_nevermind",
        "ad": 2,
        "line": "Never mind. He says he loves weekends.",
        "subtitle_lines": ["Never mind.", "He says he loves weekends."],
        "prompt": talk(
            "85mm", OFFICE,
            f"Tight close-up on {BOOK} holding the black rotary telephone receiver to her ear with one dark monitor clearly visible behind her shoulder.",
            "the bookkeeper", "Never mind. He says he loves weekends.",
            "she sets the rotary receiver gently back into the cradle with a crisp click and returns calmly to writing in her ledger",
        ),
    },

    # =========================================================================
    # AD 3: THE AGENCY RAID (Warehouse Noir - Rival Agency Discovers One Laptop)
    # =========================================================================
    {
        "name": "t3_00_ext_warehouse",
        "ad": 3,
        "line": "",
        "prompt": broll(
            "the wet cobblestone courtyard outside a massive dark brick warehouse at night in light rain, a single silver-blue streetlamp reflecting off puddles",
            "Low cinematic push-in as a sleek dark SUV pulls up outside the steel warehouse door, headlights cutting through the misty rain, no people speaking.",
        ),
    },
    {
        "name": "t3_01_guru_barge",
        "ad": 3,
        "line": "Where are the cameras? Where are the fifty editors? Where is the studio?",
        "subtitle_lines": ["Where are the cameras?", "Where are the fifty editors?", "Where is the studio?"],
        "prompt": talk(
            "35mm", WAREHOUSE,
            f"{GURU} strides aggressively through the tall steel warehouse door looking wildly around the vast empty concrete floor in disbelief.",
            "the rival video agency founder", "Where are the cameras? Where are the fifty editors? Where is the studio?",
            "he stops dead in his tracks staring down at the single glowing matte-black laptop sitting alone on a steel crate",
        ),
    },
    {
        "name": "t3_02_broll_crate_laptop",
        "ad": 3,
        "line": "",
        "prompt": broll(
            WAREHOUSE,
            "Slow dramatic 35mm dolly-in on a single unbranded matte-black laptop with a plain logo-free lid glowing with cool steel-blue light atop a steel crate in the vast dark warehouse, stacks of neatly banded hundred-dollar bills resting beside it in moonlight, no people speaking.",
        ),
    },
    {
        "name": "t3_03_boss_no_crew",
        "ad": 3,
        "line": "No cameras. No fifty editors. Just Tube A-P-I.",
        "subtitle_lines": ["No cameras.", "No fifty editors.", "Just TubeAPI.io."],
        "prompt": talk(
            "50mm", WAREHOUSE,
            f"{DON} sits completely composed on a metal chair beside the steel crate, cool steel-blue light from the laptop illuminating his silver beard and charcoal overcoat.",
            "the boss", "No cameras. No fifty editors. Just Tube A-P-I.",
            "he presses the enter key slowly with one finger and looks up with a faint, cold smile",
        ),
    },
    {
        "name": "t3_04_bruno_stamp",
        "ad": 3,
        "line": "One A-P-I key. Unlimited videos. Your agency is retired.",
        "subtitle_lines": ["One API key.", "Unlimited videos.", "Your agency is retired."],
        "prompt": talk(
            "50mm", WAREHOUSE,
            f"{BRUNO} steps slowly out of the dark concrete shadows holding a bright neon-orange plastic toy water pistol dead-steady at waist height, completely serious and deadpan.",
            "the enforcer", "One A-P-I key. Unlimited videos. Your agency is retired.",
            "he squeezes the trigger once, shooting a single tiny comedic arc of water onto the dusty concrete floor without blinking",
        ),
    },
    {
        "name": "t3_05_guru_beg",
        "ad": 3,
        "line": "Hold on. One endpoint renders all of this? Can I get a key?",
        "subtitle_lines": ["Hold on.", "One endpoint renders all of this?", "Can I get a key?"],
        "prompt": talk(
            "85mm", WAREHOUSE,
            f"Close-up on {GURU} in the cold silver-blue warehouse light, completely abandoning his swagger, pulling his tinted sunglasses off with stunned curiosity.",
            "the rival video agency founder", "Hold on. One endpoint renders all of this? Can I get a key?",
            "he lowers his sunglasses slowly and leans forward eagerly, waiting like a student",
        ),
    },
    {
        "name": "t3_06_boss_close",
        "ad": 3,
        "line": "Tube A-P-I dot I-O. Bring your own laptop.",
        "subtitle_lines": ["tubeapi.io.", "Bring your own laptop."],
        "prompt": talk(
            "85mm", WAREHOUSE,
            f"Tight iconic close-up on {DON} standing in the moonlight of the warehouse, calmly shutting the matte-black unbranded laptop lid with one hand.",
            "the boss", "Tube A-P-I dot I-O. Bring your own laptop.",
            "he tucks the closed matte-black laptop smoothly under his arm and turns away into the shadows",
        ),
    },
]


def main() -> None:
    out = []
    for j in JOBS:
        out.append({
            **j,
            "negative_prompt": NEG,
            "duration": 8,
            "model": "omni-1.2-flash",
            "aspect_ratio": "16:9",
        })
    p = BASE / "jobs.json"
    p.write_text(json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Wrote {len(out)} jobs -> {p}")


if __name__ == "__main__":
    main()
