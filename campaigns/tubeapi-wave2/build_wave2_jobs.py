#!/usr/bin/env python3
"""Wave 2 TubeAPI.io Shot List (2026-12-02):
- Reel C3 (9:16): Tin-Can Tim — Retro 1950s Wind-Up Tin Robot with Giant CRT TV Head (5 shots)
- Reel C4 (9:16): Big-Head Billy Ep. 2 — The $15,000 Agency Quote (5 shots)
- Mafia Ep. IV (16:9): The Competitor's Call — Dark Walnut Espresso Bar (6 shots)

Craft invariants:
- Verbatim character bibles across every shot of each series
- Tight 6-13 word lines spoken immediately from frame zero so 2-3s remain for unbroken exit action
- Brand pronounced 'Tube A-P-I' / 'Tube A-P-I dot I-O' so Omni 1.2 never slurs
- Zero bright white tablecloths under subtitles; plain white invoice paper or green US $100 bills only
- Plain unbranded matte-black laptops (zero brand logos), cool Slate Blue (#7A94B0) lighting
- Strictly NO background music (still Demucs-isolated + noise-gated in post)
"""
from __future__ import annotations

import json
from pathlib import Path

BASE = Path(__file__).resolve().parent

TIM_BROKE = (
    "Tim, a hyper-detailed handcrafted miniature 1950s retro brushed-tin wind-up robot with a hilariously giant "
    "oversized boxy vintage CRT television for a head, expressive glowing pixelated eyes on his curved glass TV face, "
    "a tiny brass wind-up key on his back, and scuffed tin arms with tiny mechanical pincer hands"
)
TIM_PRO = (
    "Tim, a hyper-detailed sleek upgraded dark obsidian and brushed steel miniature robot with a hilariously giant "
    "oversized sleek matte-black retro-futuristic glass monitor head glowing serene cool slate-blue, calm confident "
    "expressive eyes behind miniature tinted dark sunglasses, and polished brushed-steel arms"
)

BILLY = (
    "Billy, a hyper-detailed stylized 3D clay-cinema miniature character with a hilariously giant oversized round head "
    "three times normal proportion, wild messy dark hair, huge expressive exhausted eyes with dark circles, "
    "and a tiny slumped body wearing a rumpled charcoal hoodie"
)
BILLY_KING = (
    "Billy, a hyper-detailed stylized 3D clay-cinema miniature character with a hilariously giant oversized round head "
    "three times normal proportion, neatly styled dark hair, calm rested eyes behind sleek tiny dark sunglasses, "
    "and a tiny body wearing a crisp tailored dark charcoal jacket"
)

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

AUDIO_REEL = (
    "Audio design: crisp, close-mic expressive lip-synced English voice and subtle tactile foley ONLY. "
    "Strictly NO background music, NO musical score, NO synth drone."
)
AUDIO_DRAMA = (
    "Audio design: crisp, close-mic lip-synced English dialogue and subtle natural room foley ONLY. "
    "Strictly NO background music, NO musical score, NO synth drone."
)
AUDIO_FOLEY = (
    "Audio design: subtle natural rain and street foley ONLY, no dialogue. "
    "Strictly NO background music, NO musical score."
)

NEG_REEL = (
    "background music, musical score, soundtrack, orchestral music, synth beat, singing, watermark, subtitles, "
    "captions, text overlay, apple logo, brand logo, UI overlay, rounded corners, border frame, deformed hands, "
    "extra fingers, blurry, low quality, cyan neon, red banknotes, chinese characters"
)
NEG_DRAMA = (
    "background music, musical score, soundtrack, orchestral music, synth beat, singing, watermark, subtitles, "
    "captions, text overlay, logo, apple logo, brand logo, UI overlay, rounded corners, film gate border, "
    "vignette frame, cartoon, illustration, deformed hands, extra fingers, real firearm, white tablecloth, cyan neon"
)

ESPRESSO_BAR = (
    "a dimly lit private dark walnut wood booth inside an old European espresso bar at night, "
    "bare dark polished mahogany tabletop with NO white tablecloth, rain streaking down tall dark windows, "
    "warm low tungsten sconce light and deep obsidian filmic shadows"
)


def reel_talk(style: str, setting: str, framing: str, speaker: str, line: str, exit_action: str) -> str:
    return (
        f"Continuous unbroken vertical 9:16 {style} shot, no scene cuts, full-frame cinema image edge to edge. "
        f"{setting}. {framing} "
        f"{speaker[0].upper() + speaker[1:]} begins speaking immediately at frame zero with crisp, expressive, punchy comedic timing: "
        f"\"{line}\" Right after the final word, {exit_action}, holding naturally to the end of the shot. {AUDIO_REEL}"
    )


def drama_talk(lens: str, setting: str, framing: str, speaker: str, line: str, exit_action: str) -> str:
    return (
        f"Continuous unbroken {lens} anamorphic 35mm crime-drama shot, no scene cuts, full-frame cinema image "
        f"with crisp square edges to all four corners. {setting}. {framing} "
        f"{speaker[0].upper() + speaker[1:]} begins speaking immediately at frame zero with crisp, clear, deadpan delivery: "
        f"\"{line}\" Right after the final word, {exit_action}, holding the moment naturally to the end of the shot. {AUDIO_DRAMA}"
    )


JOBS: list[dict] = [
    # =========================================================================
    # REEL C3: TIN-CAN TIM (Retro 1950s Wind-Up Robot with Giant CRT Head, 9:16)
    # =========================================================================
    {
        "name": "w2_c3_01_overheated",
        "group": "c3",
        "aspect_ratio": "9:16",
        "line": "Two thousand bucks in render fees. My circuits are literally melting.",
        "subtitle_lines": ["$2,000 in render fees.", "My circuits are literally melting."],
        "negative_prompt": NEG_REEL,
        "prompt": reel_talk(
            "35mm macro Pixar-meets-A24 miniature stop-motion cinema",
            "a dim cluttered dark wooden workshop bench at night with moody shadows, tiny coils of copper wire and crumpled plain white paper receipts scattered around",
            f"Vertical medium shot: {TIM_BROKE} sits slumped at the dark workbench, his giant CRT TV face glowing stressed warm amber-red with tiny comical wisps of grey steam puffing out from his side vents as he stares into the camera.",
            "Tim", "Two thousand bucks in render fees. My circuits are literally melting.",
            "a tiny puff of grey steam pops from the top of his CRT head and his mechanical arms flop down heavily onto the dark wood bench",
        ),
    },
    {
        "name": "w2_c3_02_empty_jar",
        "group": "c3",
        "aspect_ratio": "9:16",
        "line": "Five bucks every single retry. I cannot even afford to experiment.",
        "subtitle_lines": ["$5 every single retry.", "I can't afford to experiment."],
        "negative_prompt": NEG_REEL,
        "prompt": reel_talk(
            "50mm macro Pixar-meets-A24 miniature stop-motion cinema",
            "the dim dark wooden workshop bench lit softly by a muted warm tungsten desk lamp",
            f"Vertical tight close-up on {TIM_BROKE} holding up a tiny clear glass jar containing just two lonely copper pennies, his giant CRT eyes drooping with tragic comedic despair.",
            "Tim", "Five bucks every single retry. I cannot even afford to experiment.",
            "he gently shakes the tiny glass jar twice so the two pennies clink sadly inside, then sets it down and hangs his giant TV head low",
        ),
    },
    {
        "name": "w2_c3_03_plug_in",
        "group": "c3",
        "aspect_ratio": "9:16",
        "line": "Wait. Tube A-P-I renders cinema videos for pennies?",
        "subtitle_lines": ["Wait... TubeAPI.io", "renders videos for pennies?"],
        "negative_prompt": NEG_REEL,
        "prompt": reel_talk(
            "50mm macro Pixar-meets-A24 miniature stop-motion cinema",
            "the dim dark wooden workbench suddenly bathed in a serene, luminous cool slate-blue light radiating from an open unbranded matte-black laptop sitting cleanly on the dark bench",
            f"Vertical medium close-up on {TIM_BROKE}, holding a sleek braided cool slate-blue power cable plugged into the side of his giant CRT head as his entire screen shifts to calm luminous slate-blue with huge wide-eyed awe.",
            "Tim", "Wait. Tube A-P-I renders cinema videos for pennies?",
            "his giant CRT screen sparkles brightly in cool slate-blue and his tiny metal top antenna springs straight upright with a crisp celebratory ping",
        ),
    },
    {
        "name": "w2_c3_04_studio_king",
        "group": "c3",
        "aspect_ratio": "9:16",
        "line": "Now I render ten times the videos. For a tenth of the cost.",
        "subtitle_lines": ["10x the videos.", "A tenth of the cost."],
        "negative_prompt": NEG_REEL,
        "prompt": reel_talk(
            "35mm macro Pixar-meets-A24 miniature stop-motion cinema",
            "a sleek dark obsidian luxury studio lounge accented with refined cool slate-blue rim lighting, dark matte monitors playing film scenes in the background and neat stacks of green US hundred-dollar bills beside an unbranded matte-black laptop on a dark charcoal desk",
            f"Vertical medium shot: {TIM_PRO} reclines effortlessly in a miniature dark leather director armchair looking completely relaxed and triumphant.",
            "Tim", "Now I render ten times the videos. For a tenth of the cost.",
            "he casually lifts a tiny polished chrome oil-can espresso cup, takes a smooth unbothered sip, and gives a slow satisfied nod",
        ),
    },
    {
        "name": "w2_c3_05_cta",
        "group": "c3",
        "aspect_ratio": "9:16",
        "line": "Stop burning cash on video tools. Go to Tube A-P-I dot I-O.",
        "subtitle_lines": ["Stop burning cash.", "Go to tubeapi.io."],
        "negative_prompt": NEG_REEL,
        "prompt": reel_talk(
            "85mm macro Pixar-meets-A24 miniature stop-motion cinema",
            "the sleek dark obsidian luxury studio with warm key light and subtle refined cool slate-blue rim glow",
            f"Vertical punchy macro close-up: {TIM_PRO} leans his giant glowing slate-blue monitor head right toward the camera lens with a charismatic confident smile.",
            "Tim", "Stop burning cash on video tools. Go to Tube A-P-I dot I-O.",
            "he gives one crisp deadpan wink on his glass screen and raises a confident two-finger chrome salute",
        ),
    },

    # =========================================================================
    # REEL C4: BIG-HEAD BILLY EP. 2 — THE AGENCY QUOTE (9:16)
    # =========================================================================
    {
        "name": "w2_c4_01_quote",
        "group": "c4",
        "aspect_ratio": "9:16",
        "line": "Fifteen thousand dollars? For five ads? And a six-week wait?",
        "subtitle_lines": ["$15,000 for five ads?", "And a six-week wait?"],
        "negative_prompt": NEG_REEL,
        "prompt": reel_talk(
            "35mm macro stylized 3D clay-cinema",
            "a dim cramped late-night creator studio with moody shadows and a dark matte charcoal wooden desk",
            f"Vertical medium shot: {BILLY} sits at the dark charcoal desk holding a single plain folded white paper quote in his tiny hands, his giant exhausted eyes bulging out in total disbelief straight at the camera.",
            "Billy", "Fifteen thousand dollars? For five ads? And a six-week wait?",
            "his giant oversized jaw drops wide open in shock and the plain paper slips cleanly out of his tiny hands down out of frame",
        ),
    },
    {
        "name": "w2_c4_02_twenty_hooks",
        "group": "c4",
        "aspect_ratio": "9:16",
        "line": "I just wanted to test twenty hooks. Not sell my kidney.",
        "subtitle_lines": ["I just wanted to test 20 hooks.", "Not sell my kidney."],
        "negative_prompt": NEG_REEL,
        "prompt": reel_talk(
            "50mm macro stylized 3D clay-cinema",
            "the dim dark charcoal desk lit softly from one side by an open unbranded matte-black laptop with a subtle reddish warning glow",
            f"Vertical close-up on {BILLY} clutching his tiny hands against his giant stressed clay forehead, exhausted dark circles under his massive eyes.",
            "Billy", "I just wanted to test twenty hooks. Not sell my kidney.",
            "he lets out a heavy dramatic sigh and slowly flops his giant oversized forehead down onto his crossed tiny arms on the dark desk",
        ),
    },
    {
        "name": "w2_c4_03_switch",
        "group": "c4",
        "aspect_ratio": "9:16",
        "line": "Hold on. Tube A-P-I has every video model? For pennies a clip?",
        "subtitle_lines": ["Hold on... TubeAPI.io", "has every model for pennies?"],
        "negative_prompt": NEG_REEL,
        "prompt": reel_talk(
            "50mm macro stylized 3D clay-cinema",
            "the dim creator studio transformed by a serene, luminous cool slate-blue glow radiating cleanly from an already-open unbranded matte-black laptop on the dark charcoal desk",
            f"Vertical medium close-up on {BILLY}, his oversized clay face bathed in cool slate-blue light as his dark eye circles soften and his giant eyes light up in pure realization.",
            "Billy", "Hold on. Tube A-P-I has every video model? For pennies a clip?",
            "he reaches out with one tiny index finger, taps a single glowing key cleanly, and breaks into a huge triumphant grin",
        ),
    },
    {
        "name": "w2_c4_04_fifty_ads",
        "group": "c4",
        "aspect_ratio": "9:16",
        "line": "Fifty ads before lunch. One tenth the budget.",
        "subtitle_lines": ["50 ads before lunch.", "One tenth the budget."],
        "negative_prompt": NEG_REEL,
        "prompt": reel_talk(
            "35mm macro stylized 3D clay-cinema",
            "a sleek dark obsidian luxury cinema lounge accented with calm cool slate-blue rim lighting, dark studio screens softly glowing in the background and neat stacks of green US hundred-dollar bills beside an unbranded matte-black laptop on a dark obsidian table",
            f"Vertical medium shot: {BILLY_KING} leans back smoothly in a miniature dark leather armchair looking effortlessly rich and unbothered.",
            "Billy", "Fifty ads before lunch. One tenth the budget.",
            "he calmly raises a tiny dark matte ceramic espresso cup in a subtle toast toward the camera with a cool confident smirk",
        ),
    },
    {
        "name": "w2_c4_05_cta",
        "group": "c4",
        "aspect_ratio": "9:16",
        "line": "Make ten times more videos. Keep ninety percent of your cash. Tube A-P-I dot I-O.",
        "subtitle_lines": ["Make 10x more videos.", "Keep 90% of your cash.", "tubeapi.io"],
        "negative_prompt": NEG_REEL,
        "prompt": reel_talk(
            "85mm macro stylized 3D clay-cinema",
            "the sleek dark obsidian lounge with warm studio key light and subtle refined cool slate-blue rim glow",
            f"Vertical punchy close-up: {BILLY_KING} leans his giant oversized head smoothly toward the camera lens, nudging his tiny dark sunglasses down his nose with effortless charisma.",
            "Billy", "Make ten times more videos. Keep ninety percent of your cash. Tube A-P-I dot I-O.",
            "he gives one crisp deadpan wink and a smooth confident nod directly to the lens",
        ),
    },

    # =========================================================================
    # MAFIA EPISODE IV: THE COMPETITOR'S CALL (16:9, Dark Walnut Espresso Bar)
    # =========================================================================
    {
        "name": "w2_m4_00_ext_rain",
        "group": "m4",
        "aspect_ratio": "16:9",
        "line": "",
        "negative_prompt": NEG_DRAMA,
        "prompt": (
            "Continuous unbroken 35mm anamorphic crime-drama shot, no scene cuts, full-frame cinema image with crisp "
            "square edges to all four corners. A dark wet cobblestone European alley at night in steady rain, warm "
            "amber glow spilling from the tall mahogany windows of an old espresso bar. Low slow cinematic tracking "
            "shot as a black luxury sedan pulls smoothly to the curb, headlights glinting across rain puddles, no "
            f"people speaking. {AUDIO_FOLEY}"
        ),
    },
    {
        "name": "w2_m4_01_nico_panic",
        "group": "m4",
        "aspect_ratio": "16:9",
        "line": "Uncle, our rival just launched forty video ads this morning.",
        "subtitle_lines": ["Uncle, our rival just launched", "forty video ads this morning."],
        "negative_prompt": NEG_DRAMA,
        "prompt": drama_talk(
            "50mm", ESPRESSO_BAR,
            f"Medium two-shot across the bare dark polished mahogany table: {DON} sits completely calm holding a tiny matte-black espresso cup while {NICO} leans in breathlessly clutching his dark smartphone.",
            "the nephew", "Uncle, our rival just launched forty video ads this morning.",
            "the boss does not flinch at all, calmly setting his tiny matte-black espresso cup down onto the dark walnut table with a quiet click",
        ),
    },
    {
        "name": "w2_m4_02_don_howmuch",
        "group": "m4",
        "aspect_ratio": "16:9",
        "line": "Forty ads. Good for them. How much did they pay their agency?",
        "subtitle_lines": ["Forty ads. Good for them.", "How much did they pay their agency?"],
        "negative_prompt": NEG_DRAMA,
        "prompt": drama_talk(
            "85mm", ESPRESSO_BAR,
            f"Tight cinematic close-up on {DON} seated in the dark leather booth, warm tungsten sconce light sculpting half his face, deep obsidian shadow on the other; {BRUNO} stands motionless in soft focus behind him.",
            "the boss", "Forty ads. Good for them. How much did they pay their agency?",
            "the boss tilts his chin slightly and raises one silver eyebrow with serene, icy amusement",
        ),
    },
    {
        "name": "w2_m4_03_nico_sixty",
        "group": "m4",
        "aspect_ratio": "16:9",
        "line": "Sixty thousand dollars. And three months of production.",
        "subtitle_lines": ["Sixty thousand dollars.", "And three months of production."],
        "negative_prompt": NEG_DRAMA,
        "prompt": drama_talk(
            "85mm", ESPRESSO_BAR,
            f"Close-up on {NICO} sitting across the bare dark walnut table, rain glinting on the dark glass behind him, tense and sweating slightly.",
            "the nephew", "Sixty thousand dollars. And three months of production.",
            "he shakes his head nervously and glances down at the dark mahogany tabletop waiting for the boss to explode",
        ),
    },
    {
        "name": "w2_m4_04_don_launch",
        "group": "m4",
        "aspect_ratio": "16:9",
        "line": "Cute. Launch two hundred ads tonight. Run it through Tube A-P-I.",
        "subtitle_lines": ["Cute. Launch 200 ads tonight.", "Run it through TubeAPI.io."],
        "negative_prompt": NEG_DRAMA,
        "prompt": drama_talk(
            "50mm", ESPRESSO_BAR,
            f"Medium shot on {DON} seated behind an already-open slim unbranded matte-black laptop with a plain logo-free lid on the bare dark walnut table; cool steel-blue screen light softly illuminates his face while {BRUNO} stands stoically behind him.",
            "the boss", "Cute. Launch two hundred ads tonight. Run it through Tube A-P-I.",
            "the boss taps a single key smoothly with one finger and calmly closes the matte-black laptop lid with quiet finality",
        ),
    },
    {
        "name": "w2_m4_05_bruno_cost",
        "group": "m4",
        "aspect_ratio": "16:9",
        "line": "Total bill. Fifty-six dollars. Sleep well.",
        "subtitle_lines": ["Total bill. Fifty-six dollars.", "Sleep well."],
        "negative_prompt": NEG_DRAMA,
        "prompt": drama_talk(
            "85mm", ESPRESSO_BAR,
            f"Imposing cinematic close-up on {BRUNO} standing in the rain-lit shadows beside the dark leather booth, completely deadpan and motionless.",
            "the enforcer", "Total bill. Fifty-six dollars. Sleep well.",
            "he slowly adjusts his black leather glove at his wrist without blinking and steps smoothly back into the shadow",
        ),
    },
]


def main() -> None:
    out = [
        {
            **j,
            "duration": 8,
            "model": "omni-1.2-flash",
        }
        for j in JOBS
    ]
    BASE.mkdir(parents=True, exist_ok=True)
    p = BASE / "wave2_jobs.json"
    p.write_text(json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Wrote {len(out)} Wave 2 jobs (10 vertical 9:16 + 6 cinema 16:9) -> {p}")


if __name__ == "__main__":
    main()
