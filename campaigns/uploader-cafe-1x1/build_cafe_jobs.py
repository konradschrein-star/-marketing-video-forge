"""Uploader 1:1 Grounded 35mm Dialogue Commercial — 'The Cafe Conversation' (~46s)
Campaign: campaigns/uploader-cafe-1x1
Format: grounded-dialogue-commercial (A24 / Ramp / Silicon Valley natural 2-person operator dialogue)
Audio: Pure crisp dry Demucs-isolated dialogue + uniform subtle sunlit cafe room tone ONLY (ZERO random music!)
Cast:
  - @Lukas (lukas_operator.jpg, voice cv_47581fb6f39f0a11) — tired 29yo agency operator
  - @Jonas (jonas_operator.jpg, voice cv_aa62f26fcc3e46ab) — calm 31yo systems operator
Zero recycled tropes, zero hacker taunts, zero 'undetectable' claims, zero burned-in subtitles, zero background music.
"""
from __future__ import annotations

import json
import shutil
from pathlib import Path

BASE = Path(r"C:\Projekte\marketing-video-forge\campaigns\uploader-cafe-1x1")
PORTRAITS = BASE / "portraits"
BRAIN = Path(r"C:\Users\konra\.gemini\antigravity-cli\brain\0a4d3e88-b5d0-4fe4-af6c-150032dc5bb3")

SRC_LUKAS = BRAIN / "lukas_operator_1796731917408.jpg"
SRC_JONAS = BRAIN / "jonas_operator_1796731937285.jpg"

VOICE_LUKAS = [{"tag": "Lukas", "voiceId": "cv_47581fb6f39f0a11"}]
VOICE_JONAS = [{"tag": "Jonas", "voiceId": "cv_aa62f26fcc3e46ab"}]

CAFE_CINEMA = (
    "RAW UNCAPTIONED 35MM CINEMA FILM FOOTAGE — ABSOLUTELY NO SUBTITLES, NO CAPTIONS, NO TEXT OVERLAYS ANYWHERE ON SCREEN. "
    "Ultra-photorealistic ARRI Alexa Mini LF 50mm cinema lens, Kodak Vision3 250D natural film grain, warm sunlit "
    "minimalist Berlin specialty coffee shop daylight, natural authentic skin texture and subtle handheld breath, "
    "subject tightly center-framed for 1:1 square crop safety, zero AI gloss, zero neon, zero watermark, no logos."
)

AUDIO_DLG = (
    "Audio design: crisp natural lip-synced English conversational voice acting and very faint quiet daytime cafe "
    "room tone ONLY. Strictly NO background music, NO musical score, NO soundtrack."
)

AUDIO_FOLEY = (
    "Audio design: faint quiet daytime cafe room tone and subtle soft keyboard/ceramic ambience ONLY, no dialogue. "
    "Strictly NO background music, NO musical score, NO soundtrack."
)


def main() -> None:
    PORTRAITS.mkdir(parents=True, exist_ok=True)
    dst_lukas = PORTRAITS / "lukas_operator.jpg"
    dst_jonas = PORTRAITS / "jonas_operator.jpg"
    shutil.copy2(SRC_LUKAS, dst_lukas)
    shutil.copy2(SRC_JONAS, dst_jonas)

    jobs: list[dict] = [
        {
            "name": "cb01_lukas_hook",
            "aspect_ratio": "16:9",
            "duration": 8,
            "model": "omni-1.2-flash",
            "speaker": "Lukas",
            "line": "Wait. You're running forty YouTube channels, and you don't even have a VA?",
            "reference_images": [str(dst_lukas)],
            "voices": VOICE_LUKAS,
            "prompt": (
                f"Continuous unbroken 50mm cinema medium close-up, no scene cuts. {CAFE_CINEMA} "
                "@Lukas sits dead-center at the pale oak cafe table beside his open silver laptop edge and half-empty "
                "glass of iced coffee, staring across the table in genuine exhausted disbelief. @Lukas begins speaking "
                "immediately at frame zero in one natural, slightly incredulous conversational breath with ZERO pauses: "
                "\"Wait. You're running forty YouTube channels, and you don't even have a VA?\" "
                f"Right as he finishes, he leans back slightly waiting for an answer with raised eyebrows. {AUDIO_DLG}"
            ),
        },
        {
            "name": "cb02_jonas_fired_agency",
            "aspect_ratio": "16:9",
            "duration": 8,
            "model": "omni-1.2-flash",
            "speaker": "Jonas",
            "line": "Fired my upload agency three months ago. Haven't uploaded a video manually since.",
            "reference_images": [str(dst_jonas)],
            "voices": VOICE_JONAS,
            "prompt": (
                f"Continuous unbroken 50mm cinema reverse-angle medium close-up, no scene cuts. {CAFE_CINEMA} "
                "@Jonas sits dead-center across the pale warm oak table in his matte charcoal overshirt over white tee "
                "with his small white ceramic espresso cup and saucer neatly in front of him, completely rested and relaxed. "
                "@Jonas begins speaking immediately at frame zero in a calm, understated, effortless tone with ZERO pauses: "
                "\"Fired my upload agency three months ago. Haven't uploaded a video manually since.\" "
                f"Right as he finishes, he lifts the small white espresso cup smoothly for a calm sip. {AUDIO_DLG}"
            ),
        },
        {
            "name": "cb03_lukas_skeptic",
            "aspect_ratio": "16:9",
            "duration": 8,
            "model": "omni-1.2-flash",
            "speaker": "Lukas",
            "line": "Come on. You run Playwright or Selenium on YouTube Studio and half your channels get flagged in a week.",
            "reference_images": [str(dst_lukas)],
            "voices": VOICE_LUKAS,
            "prompt": (
                f"Continuous unbroken 50mm cinema medium close-up, no scene cuts. {CAFE_CINEMA} "
                "@Lukas leans slightly forward across the pale oak cafe table beside his iced coffee with a skeptical "
                "frown, gesturing lightly with one hand as he voices real operator skepticism. @Lukas begins speaking "
                "immediately at frame zero in one brisk, grounded, skeptical breath with ZERO pauses: "
                "\"Come on. You run Playwright or Selenium on YouTube Studio and half your channels get flagged in a week.\" "
                f"Right as he finishes, he shakes his head slightly with a knowing skeptical expression. {AUDIO_DLG}"
            ),
        },
        {
            "name": "cb04_jonas_no_cdp",
            "aspect_ratio": "16:9",
            "duration": 8,
            "model": "omni-1.2-flash",
            "speaker": "Jonas",
            "line": "That's why I don't touch Playwright. No Selenium. No Chrome debugger ports.",
            "reference_images": [str(dst_jonas)],
            "voices": VOICE_JONAS,
            "prompt": (
                f"Continuous unbroken 50mm cinema reverse-angle medium close-up, no scene cuts. {CAFE_CINEMA} "
                "@Jonas sits calmly across the pale warm oak cafe table beside his white espresso cup with quiet matter-of-fact "
                "clarity and an understated subtle smile. @Jonas begins speaking immediately at frame zero in one crisp, "
                "measured, completely unbothered conversational breath with ZERO pauses: "
                "\"That's why I don't touch Playwright. No Selenium. No Chrome debugger ports.\" "
                f"Right as he finishes, he gestures calmly down toward the laptop on the table. {AUDIO_DLG}"
            ),
        },
        {
            "name": "cb05_laptop_handsfree",
            "aspect_ratio": "16:9",
            "duration": 6,
            "model": "omni-1.2-flash",
            "prompt": (
                "Continuous unbroken 50mm tactile cinema close-up, no scene cuts. "
                "RAW UNCAPTIONED 35MM CINEMA FILM FOOTAGE — ABSOLUTELY NO SUBTITLES, NO CAPTIONS, NO WATERMARK. "
                "Tightly center-framed for 1:1 square crop on a pale warm oak cafe table in soft Berlin morning daylight "
                "beside a small white ceramic espresso cup on a saucer. A sleek unbranded matte silver laptop sits open "
                "facing squarely toward the camera with a clean wireless mouse resting untouched beside it — NO hands "
                "anywhere near the keyboard, trackpad, or mouse. On the crisp matte dark screen, a minimalist dark video "
                "upload progress dialog smoothly progresses from 74 percent to 100 percent while a realistic white mouse "
                "pointer glides naturally in a subtle human curve across the window all by itself, landing cleanly on "
                "a subtle muted-green checkmark reading 'Upload Complete · Private'. "
                f"{AUDIO_FOLEY}"
            ),
        },
        {
            "name": "cb06_jonas_how",
            "aspect_ratio": "16:9",
            "duration": 8,
            "model": "omni-1.2-flash",
            "speaker": "Jonas",
            "line": "It moves your real desktop mouse like a person. Natural curves, real typing speed. Starts every video Private.",
            "reference_images": [str(dst_jonas)],
            "voices": VOICE_JONAS,
            "prompt": (
                f"Continuous unbroken 50mm cinema reverse-angle medium close-up, no scene cuts. {CAFE_CINEMA} "
                "@Jonas sits relaxed across the sunlit pale oak cafe table in his charcoal overshirt over white tee, "
                "explaining calmly in plain simple terms with natural relaxed hand rhythm. @Jonas begins speaking immediately "
                "at frame zero in one smooth, clear, completely grounded conversational breath with ZERO pauses: "
                "\"It moves your real desktop mouse like a person. Natural curves, real typing speed. Starts every video Private.\" "
                f"Right as he finishes, he rests his hands calmly on the oak table beside his espresso cup. {AUDIO_DLG}"
            ),
        },
        {
            "name": "cb07_lukas_platforms",
            "aspect_ratio": "16:9",
            "duration": 8,
            "model": "omni-1.2-flash",
            "speaker": "Lukas",
            "line": "Hold on. Does it only do YouTube, or does it handle TikTok and Reels too?",
            "reference_images": [str(dst_lukas)],
            "voices": VOICE_LUKAS,
            "prompt": (
                f"Continuous unbroken 50mm cinema medium close-up, no scene cuts. {CAFE_CINEMA} "
                "@Lukas sits dead-center at the pale oak cafe table beside his laptop and iced coffee; his skepticism "
                "visibly melts into genuine focused interest as he leans forward attentively. @Lukas begins speaking "
                "immediately at frame zero in one crisp, genuinely curious conversational breath with ZERO pauses: "
                "\"Hold on. Does it only do YouTube, or does it handle TikTok and Reels too?\" "
                f"Right as he finishes, he holds quiet intense eye contact waiting for Jonas's answer. {AUDIO_DLG}"
            ),
        },
        {
            "name": "cb08_jonas_closer",
            "aspect_ratio": "16:9",
            "duration": 8,
            "model": "omni-1.2-flash",
            "speaker": "Jonas",
            "line": "Six platforms. Runs locally while I sleep. You want the link, or do you like doing it by hand?",
            "reference_images": [str(dst_jonas)],
            "voices": VOICE_JONAS,
            "prompt": (
                f"Continuous unbroken 50mm cinema reverse-angle medium close-up, no scene cuts. {CAFE_CINEMA} "
                "@Jonas sits calmly across the sunlit pale oak cafe table holding his white ceramic espresso cup with a "
                "subtle, confident, dryly amused half-smile. @Jonas begins speaking immediately at frame zero in one "
                "smooth, understated, razor-sharp conversational breath with ZERO pauses: "
                "\"Six platforms. Runs locally while I sleep. You want the link, or do you like doing it by hand?\" "
                "Right as the last word lands, he sets the white ceramic espresso cup neatly down onto its saucer with "
                f"a gentle crisp porcelain click and holds a quiet relaxed gaze. {AUDIO_DLG}"
            ),
        },
    ]

    out_json = BASE / "cafe_jobs.json"
    out_json.write_text(json.dumps(jobs, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {len(jobs)} jobs -> {out_json}")


if __name__ == "__main__":
    main()
