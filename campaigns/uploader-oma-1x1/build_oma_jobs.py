"""Uploader 1:1 Iconic Film — 'Oma's 47 Channels'
Campaign: campaigns/uploader-oma-1x1
Format: unhinged-confessional-character x tonal-whiplash hardtechno drop
Music Vault Tracks:
  - boccherini_minuet_classical (DMCA-safe warm tea-time strings)
  - rave_hardtechno_headphones (179.64 BPM pre-computed drum grid, drop @ 33.652s)
Zero recycled tropes, zero hacker taunts, zero 'undetectable' claims, zero burned-in subtitles, zero background music in clips.
"""
from __future__ import annotations

import json
import shutil
from pathlib import Path

BASE = Path(r"C:\Projekte\marketing-video-forge\campaigns\uploader-oma-1x1")
PORTRAITS = BASE / "portraits"
SRC_OMA = Path(r"C:\Users\konra\.gemini\antigravity-cli\brain\0a4d3e88-b5d0-4fe4-af6c-150032dc5bb3\knitting_oma_1796721480322.jpg")

CINEMA_PARLOR = (
    "RAW UNCAPTIONED 35MM CINEMA FILM FOOTAGE — ABSOLUTELY NO SUBTITLES, NO CAPTIONS, NO TEXT OVERLAYS ANYWHERE ON SCREEN. "
    "Ultra-photorealistic ARRI Alexa Mini LF 50mm cinema lens, Kodak Vision3 250D natural film grain, warm sunlit "
    "traditional Bavarian parlor with wood paneling and sunlit white lace curtains, natural authentic textures, "
    "subject tightly center-framed for 1:1 square crop safety, zero neon, zero watermark, no logos."
)

AUDIO_DLG = (
    "Audio design: warm crisp natural lip-synced English voice acting (gentle calm 78-year-old European grandmother voice) "
    "and faint quiet wooden living-room ambience ONLY. Strictly NO background music, NO musical score, NO soundtrack."
)

AUDIO_FOLEY = (
    "Audio design: crisp realistic physical room foley ONLY, no dialogue. "
    "Strictly NO background music, NO musical score, NO soundtrack."
)


def main() -> None:
    PORTRAITS.mkdir(parents=True, exist_ok=True)
    dst_oma = PORTRAITS / "knitting_oma.jpg"
    shutil.copy2(SRC_OMA, dst_oma)

    jobs: list[dict] = [
        {
            "name": "om01_oma_opener",
            "aspect_ratio": "16:9",
            "duration": 8,
            "model": "omni-1.2-flash",
            "line": "Everyone thinks I'm just knitting. Actually, I uploaded forty-seven videos this morning.",
            "reference_images": [str(dst_oma)],
            "prompt": (
                f"Continuous unbroken 50mm cinema medium close-up, no scene cuts. {CINEMA_PARLOR} "
                "The sweet 78-year-old Bavarian grandmother from the reference image — neatly pinned silver hair, thin round "
                "gold reading glasses, cream-white chunky knit wool cardigan over floral blouse — sits dead-center at her "
                "wooden table calmly clicking wooden knitting needles on a cream wool scarf beside her white floral porcelain "
                "teacup. She looks warmly straight into the camera with a gentle amused smile and begins speaking immediately "
                "at frame zero in one smooth, calm, cozy grandmotherly breath with ZERO pauses: "
                "\"Everyone thinks I'm just knitting. Actually, I uploaded forty-seven videos this morning.\" "
                f"Right as she finishes speaking, she gently sets the knitting needles down and smiles sweetly into the lens. {AUDIO_DLG}"
            ),
        },
        {
            "name": "om02_ghost_mouse_proof",
            "aspect_ratio": "16:9",
            "duration": 6,
            "model": "omni-1.2-flash",
            "prompt": (
                "Continuous unbroken 50mm tactile cinema close-up, no scene cuts. "
                "RAW UNCAPTIONED 35MM CINEMA FILM FOOTAGE — ABSOLUTELY NO SUBTITLES, NO CAPTIONS, NO WATERMARK. "
                "Tightly centered on a sunlit rustic Bavarian oak table beside a white floral porcelain teapot and a ball of "
                "cream knitting yarn. A sleek unbranded matte silver laptop sits open squarely in the center of frame with "
                "a clean minimalist wireless mouse resting untouched beside it — NO hands and NO person anywhere near the desk. "
                "On the crisp matte laptop display, a clean minimalist dark upload progress window smoothly ticks upward "
                "while a crisp white mouse pointer glides organically in a natural curved arc across the screen all by itself, "
                "sunlit dust motes drifting calmly in the warm afternoon window light. "
                f"{AUDIO_FOLEY}"
            ),
        },
        {
            "name": "om03_oma_sunglasses",
            "aspect_ratio": "16:9",
            "duration": 8,
            "model": "omni-1.2-flash",
            "line": "No Playwright. No Chrome debugger. Moves the mouse better than my grandson.",
            "reference_images": [str(dst_oma)],
            "prompt": (
                f"Continuous unbroken 50mm cinema medium close-up, no scene cuts. {CINEMA_PARLOR} "
                "The sweet 78-year-old Bavarian grandmother from the reference image — pinned silver hair, cream knit cardigan, "
                "floral blouse — sits dead-center at her wooden parlor table beside her floral porcelain teacup. She looks "
                "straight into the camera with warm quiet confidence and begins speaking immediately at frame zero in one "
                "relaxed, natural, crisp breath with ZERO pauses: "
                "\"No Playwright. No Chrome debugger. Moves the mouse better than my grandson.\" "
                "Immediately after the last word, she calmly lifts a pair of sleek matte-black wraparound sunglasses with both "
                "hands and slides them smoothly straight onto her face, her warm smile flattening into a cool, completely "
                f"unbothered deadpan poker face staring straight into the lens. {AUDIO_DLG}"
            ),
        },
        {
            "name": "om04_curtain_fleet_reveal",
            "aspect_ratio": "16:9",
            "duration": 6,
            "model": "omni-1.2-flash",
            "reference_images": [str(dst_oma)],
            "prompt": (
                "Continuous unbroken 35mm cinema medium-wide shot, no scene cuts. "
                "RAW UNCAPTIONED 35MM CINEMA FILM FOOTAGE — ABSOLUTELY NO SUBTITLES, NO CAPTIONS, NO WATERMARK. "
                "Inside the traditional wood-paneled Bavarian parlor, tightly center-composed for 1:1 square framing. "
                "The 78-year-old grandmother from the reference image — pinned silver hair, cream-white chunky knit cardigan "
                "over floral blouse, now wearing sleek matte-black wraparound sunglasses with an utterly cool deadpan poker "
                "face — stands squarely in the center of frame and briskly pulls open two wide white floral lace curtains "
                "behind her, dramatically revealing a neat floor-to-ceiling oak wall cabinet packed with twelve sleek open "
                "silver laptops humming quietly in three illuminated horizontal rows showing crisp minimalist progress screens. "
                "She turns calmly back straight toward the camera with hands folded, completely unbothered. "
                "Audio design: brisk fabric curtain swoosh and quiet subtle laptop fan hum ONLY. "
                "Strictly NO dialogue, NO background music, NO soundtrack."
            ),
        },
        {
            "name": "om05_oma_teacup_toast",
            "aspect_ratio": "16:9",
            "duration": 6,
            "model": "omni-1.2-flash",
            "reference_images": [str(dst_oma)],
            "prompt": (
                "Continuous unbroken 85mm shallow-depth-of-field 35mm cinema close-up, no scene cuts. "
                "RAW UNCAPTIONED 35MM CINEMA FILM FOOTAGE — ABSOLUTELY NO SUBTITLES, NO CAPTIONS, NO WATERMARK. "
                "Dead-centered portrait inside the Bavarian parlor with the soft-focus glowing oak shelves of open laptops "
                "shimmering cleanly behind her. The 78-year-old grandmother from the reference image — silver hair, cream knit "
                "cardigan, floral blouse, wearing sleek matte-black wraparound sunglasses with an iconic stone-cold deadpan "
                "boss expression — calmly raises her dainty white floral porcelain teacup slightly toward the camera lens in "
                "a slow, effortless silent toast with pinky delicately lifted, holding deadpan eye contact straight through "
                "the dark sunglasses into the lens as soft afternoon dust motes catch the light. "
                f"{AUDIO_FOLEY}"
            ),
        },
    ]

    out_json = BASE / "oma_jobs.json"
    out_json.write_text(json.dumps(jobs, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {len(jobs)} jobs -> {out_json}")


if __name__ == "__main__":
    main()
