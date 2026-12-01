#!/usr/bin/env python3
"""Shot list for 2 brand-new TubeAPI.io Vertical 9:16 Character Journey Reels (2026-12-01).

Inspired by Konrad's 20+ yr video veteran feedback:
- ONE single laser-focused hook: stop burning 10x money making videos & images ->
  TubeAPI.io makes 10x more videos for 10x less money.
- Scroll-stopping imaginary characters with oversized heads & emotional Hero's Journey:
  - C1 ("BIG-HEAD BILLY"): Pixar-meets-Aardman stylized big-headed clay-cinema creator
  - C2 ("MUPPET MAX"): A24 / Jim-Henson-style handcrafted felt-puppet filmmaker
- Native 9:16 vertical framing for Reels, TikTok, Shorts, and X mobile feeds.
- Strictly NO background music (still Demucs-isolated + noise-gated in post).
"""
from __future__ import annotations

import json
from pathlib import Path

BASE = Path(__file__).resolve().parent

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
MAX = (
    "Max, a handcrafted tactile wool-felt stop-motion puppet filmmaker with an oversized fuzzy slate-grey head, "
    "massive expressive glossy glass eyes, wild silver wool tufts of hair, and tiny felt hands wearing a miniature black turtleneck"
)
MAX_MOGUL = (
    "Max, a handcrafted tactile wool-felt stop-motion puppet filmmaker with an oversized fuzzy slate-grey head, "
    "massive confident glossy glass eyes behind tiny tinted round glasses, neat silver wool hair, "
    "and tiny felt hands wearing a miniature tailored black velvet tuxedo jacket"
)

AUDIO = (
    "Audio design: crisp, close-mic expressive lip-synced English voice and subtle tactile foley ONLY. "
    "Strictly NO background music, NO musical score, NO synth drone."
)
NEG = (
    "background music, musical score, soundtrack, orchestral music, synth beat, singing, watermark, subtitles, "
    "captions, text overlay, apple logo, brand logo, UI overlay, rounded corners, border frame, deformed hands, "
    "extra fingers, blurry, low quality, cyan neon"
)


def reel_talk(style: str, setting: str, framing: str, speaker: str, line: str, exit_action: str) -> str:
    return (
        f"Continuous unbroken vertical 9:16 {style} shot, no scene cuts, full-frame cinema image edge to edge. "
        f"{setting}. {framing} "
        f"{speaker[0].upper() + speaker[1:]} begins speaking immediately at frame zero with crisp, expressive, punchy comedic timing: "
        f"\"{line}\" Right after the final word, {exit_action}, holding naturally to the end of the shot. {AUDIO}"
    )


JOBS: list[dict] = [
    # =========================================================================
    # CHARACTER REEL 1: BIG-HEAD BILLY (Stylized Clay-Cinema Creator, 9:16)
    # =========================================================================
    {
        "name": "c1_01_drowning",
        "reel": 1,
        "line": "Three thousand dollars this month. And I only got twelve videos.",
        "subtitle_lines": ["$3,000 this month.", "And I only got 12 videos."],
        "prompt": reel_talk(
            "35mm macro stylized 3D clay-cinema",
            "a dim cramped late-night creator bedroom with moody shadows, cluttered miniature wooden desk buried chest-deep under towering stacks of ominous red paper invoices",
            f"Vertical medium shot: {BILLY} sits buried among towering stacks of red monthly bills looking straight into the camera in dramatic despair.",
            "Billy", "Three thousand dollars this month. And I only got twelve videos.",
            "another heavy stack of red paper bills drops from above onto the desk with a comical thud, tipping his tiny coffee mug sideways",
        ),
    },
    {
        "name": "c1_02_piggybank",
        "reel": 1,
        "line": "Every single retry costs five bucks. I am literally going broke.",
        "subtitle_lines": ["Every retry costs $5.", "I'm literally going broke."],
        "prompt": reel_talk(
            "50mm macro stylized 3D clay-cinema",
            "a dark cramped desk lit by the harsh red glow of an unbranded matte-black laptop screen, a tiny ceramic pink piggy bank resting beside the keyboard",
            f"Vertical close-up on {BILLY}, leaning his giant stressed oversized head inches from the screen while clutching his tiny temples.",
            "Billy", "Every single retry costs five bucks. I am literally going broke.",
            "the tiny pink ceramic piggy bank beside him cleanly cracks in half and collapses into dust while his giant eyes widen in shock",
        ),
    },
    {
        "name": "c1_03_discovery",
        "reel": 1,
        "line": "Wait. Tube A-P-I? Ten times cheaper?",
        "subtitle_lines": ["Wait... TubeAPI.io?", "10x cheaper?!"],
        "prompt": reel_talk(
            "50mm macro stylized 3D clay-cinema",
            "the dim bedroom suddenly transformed as a serene, luminous cool slate-blue light beam radiates softly from an unbranded matte-black laptop on the desk",
            f"Vertical medium close-up on {BILLY}, his oversized face bathed in calm silver-blue screen light as his dark eye circles lift and his giant jaw drops in pure awe.",
            "Billy", "Wait. Tube A-P-I? Ten times cheaper?",
            "he taps one glowing slate-blue key with his tiny finger and a crisp gust of wind sweeps every red bill cleanly off his desk",
        ),
    },
    {
        "name": "c1_04_king",
        "reel": 1,
        "line": "Now I make ten times the videos. And save ten times the money.",
        "subtitle_lines": ["10x more videos.", "10x less money."],
        "prompt": reel_talk(
            "35mm macro stylized 3D clay-cinema",
            "a sleek luxury dark obsidian studio lounge accented with calm cool slate-blue rim lighting, floating crisp miniature cinema screens and neat stacks of saved cash beside an unbranded matte-black laptop",
            f"Vertical medium shot: {BILLY_KING} leans back effortlessly in a miniature dark velvet armchair looking totally relaxed and triumphant.",
            "Billy", "Now I make ten times the videos. And save ten times the money.",
            "he casually raises a tiny porcelain espresso cup, takes a smooth unbothered sip, and nods slowly",
        ),
    },
    {
        "name": "c1_05_cta",
        "reel": 1,
        "line": "Stop burning cash making videos. Go to Tube A-P-I dot I-O.",
        "subtitle_lines": ["Stop burning cash.", "Go to tubeapi.io."],
        "prompt": reel_talk(
            "85mm macro stylized 3D clay-cinema",
            "the sleek dark obsidian lounge with warm key light and subtle refined slate-blue rim glow",
            f"Vertical punchy close-up: {BILLY_KING} leans his giant oversized head right up toward the camera lens, lowering his tiny dark sunglasses down his nose with a charismatic smirk.",
            "Billy", "Stop burning cash making videos. Go to Tube A-P-I dot I-O.",
            "he gives one clean deadpan wink and snaps his tiny fingers with crisp confidence",
        ),
    },

    # =========================================================================
    # CHARACTER REEL 2: MUPPET MAX (A24 Tactile Felt-Puppet Filmmaker, 9:16)
    # =========================================================================
    {
        "name": "c2_01_wallet_fire",
        "reel": 2,
        "line": "My wallet is literally on fire. Just to render ten clips.",
        "subtitle_lines": ["My wallet is on fire.", "Just to render 10 clips."],
        "prompt": reel_talk(
            "35mm macro A24 tactile stop-motion felt-puppet cinema",
            "a dimly lit handcrafted miniature editing room with moody tungsten light, tiny cluttered wooden desk stacked with plain white overdue invoice envelopes",
            f"Vertical medium shot: {MAX} sits frantically at the tiny desk holding open a miniature leather wallet with comical little wisps of smoke curling out of it, staring dead-eyed into the camera.",
            "Max", "My wallet is literally on fire. Just to render ten clips.",
            "he flips the tiny empty leather wallet upside down and shakes it twice as a single tiny white paper moth flutters out",
        ),
    },
    {
        "name": "c2_02_stuck",
        "reel": 2,
        "line": "I have a hundred video ideas. And zero budget left.",
        "subtitle_lines": ["100 video ideas.", "Zero budget left."],
        "prompt": reel_talk(
            "50mm macro A24 tactile stop-motion felt-puppet cinema",
            "the dim handcrafted miniature editing desk with a tiny dark matte-black keyboard and empty coffee cup",
            f"Vertical tight close-up: {MAX} has his oversized fuzzy slate-grey felt head slumped dramatically onto the tiny desk, peeking up with his massive glossy glass eyes in comedic misery.",
            "Max", "I have a hundred video ideas. And zero budget left.",
            "he lets out a heavy defeated sigh and flops his fuzzy felt forehead gently down onto the tiny keyboard",
        ),
    },
    {
        "name": "c2_03_spark",
        "reel": 2,
        "line": "Hold on. Tube A-P-I makes videos and images for pennies?",
        "subtitle_lines": ["Hold on...", "TubeAPI.io makes videos", "and images for pennies?"],
        "prompt": reel_talk(
            "50mm macro A24 tactile stop-motion felt-puppet cinema",
            "the miniature editing room suddenly bathed in a clean, serene slate-blue glow radiating from a sleek unbranded matte-black miniature laptop screen",
            f"Vertical medium close-up: {MAX} bolts upright, his oversized fuzzy felt head illuminated by cool slate-blue light as his massive glass eyes sparkle wide in sudden epiphany.",
            "Max", "Hold on. Tube A-P-I makes videos and images for pennies?",
            "both of his tiny felt hands shoot excitedly into the air in pure miniature celebration",
        ),
    },
    {
        "name": "c2_04_mogul",
        "reel": 2,
        "line": "Ten times the content. A tenth of the bill. Every single day.",
        "subtitle_lines": ["10x the content.", "A tenth of the bill."],
        "prompt": reel_talk(
            "35mm macro A24 tactile stop-motion felt-puppet cinema",
            "a luxurious miniature dark obsidian cinema studio accented with refined cool slate-blue light, a wall of tiny glowing studio monitors playing vibrant scenes behind a miniature leather director's chair",
            f"Vertical medium shot: {MAX_MOGUL} leans back calmly in the miniature leather director's chair holding a tiny matte-black cinema clapperboard.",
            "Max", "Ten times the content. A tenth of the bill. Every single day.",
            "he calmly snaps the tiny cinema clapperboard shut with a sharp crisp clap and smiles proudly",
        ),
    },
    {
        "name": "c2_05_closer",
        "reel": 2,
        "line": "Save ten X. Make ten X more. Tube A-P-I dot I-O.",
        "subtitle_lines": ["Save 10x. Make 10x more.", "tubeapi.io"],
        "prompt": reel_talk(
            "85mm macro A24 tactile stop-motion felt-puppet cinema",
            "the luxurious dark obsidian miniature cinema studio with soft warm key light and subtle slate-blue rim light",
            f"Vertical tight macro close-up: {MAX_MOGUL} leans his oversized fuzzy felt head close to the camera lens with a charismatic deadpan grin.",
            "Max", "Save ten X. Make ten X more. Tube A-P-I dot I-O.",
            "he gives a crisp, charming two-finger director's salute right to the camera",
        ),
    },
]


def main() -> None:
    out = [
        {
            **j,
            "negative_prompt": NEG,
            "duration": 8,
            "model": "omni-1.2-flash",
            "aspect_ratio": "9:16",
        }
        for j in JOBS
    ]
    p = BASE / "character_jobs.json"
    p.write_text(json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Wrote {len(out)} vertical 9:16 character-journey jobs -> {p}")


if __name__ == "__main__":
    main()
