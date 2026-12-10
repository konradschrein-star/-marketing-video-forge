"""Build all 16 fast-paced PlayStation 2 / Mafia City / Billionaire Drama Omni 1.2 Flash jobs
for TubeAPI's 3 flagship launches:
  - Drama 1 (nb3_ps2_01..06): NB 3 Studio (4K, 14 ratios, 4 transparent 3D RGBA PNG layers)
  - Drama 2 (sg_ps2_01..05):  TubeAPI Music / Song Generation (full songs, vocals, 4 stems, zero strikes)
  - Drama 3 (fa_ps2_01..05):  TubeAPI Footage Analysis (6 publish-gate checks, 50-video batch QC)

Recurring iconic PS2 cast in golden sunset skyscraper penthouse:
  - @Vito   (charon): Level 100 silver-templed mafia billionaire boss in charcoal pinstripe suit
  - @Rico   (puck):   Level 1 panicked rival producer in burgundy velvet blazer & gold chain
  - @Sloane (kore):   Cold billionaire power broker with auburn bob, cat-eye sunglasses & ivory blazer
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

BASE = Path(r"C:\Projekte\marketing-video-forge\campaigns\ps2-billionaire-dramas")
PORTRAITS = BASE / "portraits"

PS2_STYLE = (
    "RAW UNCAPTIONED VIDEO GAME CUTSCENE — ABSOLUTELY NO SUBTITLES, NO CAPTIONS, NO TEXT OVERLAYS, "
    "NO HUD, NO WATERMARK ANYWHERE ON SCREEN. Early-2000s PlayStation 2 era stylized 3D CGI video game "
    "cutscene, crisp angular low-poly character models with smooth slightly glossy Gouraud shading, "
    "chiseled stylized GTA and Mafia City 2005 game facial geometry, expressive animated eyebrows and "
    "mouth lip-sync, warm golden sunset skyscraper penthouse lighting, zero photorealism, clean full-bleed "
    "16:9 frame with zero black borders."
)

PENTHOUSE = (
    "Inside a lavish early-2000s PS2 billionaire skyscraper penthouse office at golden hour sunset, "
    "floor-to-ceiling glass windows overlooking stylized low-poly amber city skyscrapers, dark mahogany "
    "and black marble executive desk, tufted brown leather chair, rich wood wall paneling."
)

AUDIO_DLG = (
    "Audio design: crisp, punchy lip-synced English voice acting ONLY inside a quiet room. "
    "Strictly NO background music, NO musical score, NO soundtrack, NO fan hum, NO ambient noise."
)

CAST: dict[str, tuple[str, str]] = {
    "Vito": ("vito_ps2.jpg", "charon"),
    "Rico": ("rico_ps2.jpg", "puck"),
    "Sloane": ("sloane_ps2.jpg", "kore"),
}


def make_job(
    name: str,
    campaign: str,
    speaker: str,
    framing: str,
    delivery: str,
    line: str,
    exit_action: str,
) -> dict[str, Any]:
    portrait_file, voice_id = CAST[speaker]
    return {
        "name": name,
        "campaign": campaign,
        "aspect_ratio": "16:9",
        "duration": 8,
        "model": "omni-1.2-flash",
        "speaker": speaker,
        "line": line,
        "reference_images": [str(PORTRAITS / portrait_file)],
        "voices": [{"tag": speaker, "voiceId": voice_id}],
        "prompt": (
            f"Continuous unbroken medium shot, zero scene cuts, zero black borders, full-bleed frame. "
            f"{PS2_STYLE} {PENTHOUSE} {framing} "
            f"@{speaker} begins speaking immediately at frame zero with {delivery}, speaking the line "
            f"crisply once without repeating or stuttering any words: "
            f"\"{line}\" Right as the final word ends, {exit_action}. {AUDIO_DLG}"
        ),
    }


JOBS: list[dict[str, Any]] = [
    # ------------------------------------------------------------------
    # DRAMA 1: NB 3 STUDIO (6 clips + v2_monitor_cutaway.mp4)
    # ------------------------------------------------------------------
    make_job(
        "nb3_ps2_01",
        "nb3",
        "Rico",
        "Dynamic medium close-up on @Rico slamming both palms down on the black marble penthouse desk, leaning forward wide-eyed and sweating in frantic PS2 panic.",
        "frantic, breathless, fast-paced comic panic",
        "Boss! Twenty Photoshop editors just quit! We owe ten 3D Normandy scenes by midnight!",
        "@Rico throws both hands up to his forehead in total bug-eyed meltdown",
    ),
    make_job(
        "nb3_ps2_02",
        "nb3",
        "Sloane",
        "Sharp medium close-up on @Sloane poised coolly beside the marble desk in her ivory blazer and dark cat-eye sunglasses perched slightly down, raising one eyebrow with an icy smug smirk.",
        "cool, razor-sharp, effortlessly smug billionaire poise",
        "Twenty editors? Cute. I fired my entire art department yesterday.",
        "@Sloane slowly pushes her dark cat-eye sunglasses back up her nose with one finger",
    ),
    make_job(
        "nb3_ps2_03",
        "nb3",
        "Vito",
        "Dead-center symmetrical executive medium close-up on @Vito seated in his massive tufted brown leather throne behind the marble desk, hands steepled calmly beneath his chin.",
        "deep, gravelly, ice-cold mafia billionaire authority",
        "Show him, Sloane. How does a billionaire animate one still image?",
        "@Vito gives one slow, commanding half-nod without blinking",
    ),
    make_job(
        "nb3_ps2_04",
        "nb3",
        "Sloane",
        "Tight medium close-up on @Sloane leaning forward with a sharp confident hand gesture toward an unseen widescreen display in front of the golden sunset skyline.",
        "crisp, commanding, punchy high-status delivery",
        "NB 3 Studio. Native 4K, fourteen ratios, and one click explodes it into four 3D PNG layers!",
        "@Sloane snaps her fingers crisply once with a victorious cold smirk",
    ),
    make_job(
        "nb3_ps2_05",
        "nb3",
        "Rico",
        "Tight dramatic close-up on @Rico gripping the edge of the marble desk, jaw dropped and eyes bulging wide in exaggerated PS2 video game astonishment.",
        "jaw-dropped, shrill, frantic shocked disbelief",
        "Wait, those planes are floating in 3D?! How many thousands did that cost?!",
        "@Rico blinks wildly twice staring off-screen in pure disbelief",
    ),
    make_job(
        "nb3_ps2_06",
        "nb3",
        "Vito",
        "Symmetrical power close-up on @Vito leaning forward in his charcoal pinstripe suit with a merciless, stone-cold billionaire mafia glare straight ahead.",
        "deep, chilling, deadpan executive finality",
        "Three tenths of a cent on TubeAPI. You're fired, Rico. Get out of my penthouse.",
        "@Vito flicks one hand sharply toward the penthouse exit with a stone-cold scowl",
    ),
    # ------------------------------------------------------------------
    # DRAMA 2: TUBEAPI SONG GENERATION (5 clips + sg_v2_player_cutaway.mp4)
    # ------------------------------------------------------------------
    make_job(
        "sg_ps2_01",
        "song_gen",
        "Rico",
        "Urgent medium close-up on @Rico leaning frantically over the black marble desk waving a thick printed legal letter in sweaty bug-eyed PS2 terror.",
        "panicked, fast, frantic voice cracking with dread",
        "Boss! Record label lawyers just froze our half-million-dollar YouTube payout over a stock beat!",
        "@Rico slams the legal notice flat onto the marble desk staring in pure dread",
    ),
    make_job(
        "sg_ps2_02",
        "song_gen",
        "Vito",
        "Dead-center ominous medium close-up on @Vito sitting motionless in his leather wingback chair, heavy eyebrows furrowed low into a terrifying PS2 mafia boss glare.",
        "low, menacing, slow-burn icy billionaire rage",
        "You paid a stock library, and let lawyers touch my money?",
        "@Vito narrows his eyes dangerously and taps one finger firmly onto the marble desk",
    ),
    make_job(
        "sg_ps2_03",
        "song_gen",
        "Sloane",
        "Sleek medium close-up on @Sloane standing by the golden sunset penthouse windows holding up a dark unbranded smartphone with a cool, superior smirk.",
        "smooth, cutting, effortlessly dominant executive confidence",
        "Amateur hour. TubeAPI generates full radio songs, custom lyrics, and four isolated stems in one call. Listen.",
        "@Sloane casually taps the dark smartphone screen once and tilts her chin up smugly",
    ),
    make_job(
        "sg_ps2_04",
        "song_gen",
        "Rico",
        "Tight medium close-up on @Rico snapping his head up with wide bug-eyed PS2 shock, mouth hanging open in cartoonish amazement.",
        "breathless, stunned, hyper-animated disbelief",
        "Hold on, that's AI?! Real vocals, real chorus, and zero copyright strikes?!",
        "@Rico grabs both sides of his head staring off-screen in pure astonishment",
    ),
    make_job(
        "sg_ps2_05",
        "song_gen",
        "Vito",
        "Symmetrical power close-up on @Vito leaning back triumphantly into his tufted leather executive throne with a cold victorious billionaire half-smile.",
        "deep, smooth, ruthless high-status victory delivery",
        "Zero Content ID claims. Same TubeAPI key as our video and voice. Send the lawyers my regards.",
        "@Vito straightens his slate tie slowly and locks an icy gaze straight into the camera",
    ),
    # ------------------------------------------------------------------
    # DRAMA 3: TUBEAPI FOOTAGE ANALYSIS (5 clips + fa_v2_batch_cutaway.mp4)
    # ------------------------------------------------------------------
    make_job(
        "fa_ps2_01",
        "footage_analysis",
        "Vito",
        "Intense medium close-up on @Vito behind the marble penthouse desk slamming one closed fist heavily onto the desk surface with furious icy mafia intensity.",
        "booming, furious, fast-paced intimidating mafia boss anger",
        "Rico! The billionaire client canceled our contract! Your AI Short had six fingers and broken captions!",
        "@Vito points one sharp accusing finger straight forward with a stone-cold scowl",
    ),
    make_job(
        "fa_ps2_02",
        "footage_analysis",
        "Rico",
        "Frantic medium close-up on @Rico leaning defensively over the marble desk gesturing wildly with both palms up in sweaty PS2 desperation.",
        "fast, defensive, high-strung panicked pleading",
        "Boss, we shipped fifty videos at midnight! No human alive can watch every single frame!",
        "@Rico wipes sweat from his forehead with wide panicked eyes",
    ),
    make_job(
        "fa_ps2_03",
        "footage_analysis",
        "Sloane",
        "Sharp medium close-up on @Sloane crossing her arms coolly in front of the golden sunset skyline, peering sharply over her cat-eye sunglasses with cold disdain.",
        "icy, brisk, ultra-competent billionaire precision",
        "Then stop using humans. TubeAPI Footage Analysis screens fifty videos in one batch and auto-rejects slop!",
        "@Sloane pushes her dark cat-eye sunglasses cleanly back up with an icy smirk",
    ),
    make_job(
        "fa_ps2_04",
        "footage_analysis",
        "Rico",
        "Tight medium close-up on @Rico leaning forward wide-eyed with jaw dropped in exaggerated PS2 video game realization.",
        "amazed, rapid-fire incredulous shock",
        "Wait, it catches six-finger glitches, bad captions, and weak hooks automatically?! What does that cost?!",
        "@Rico drops both palms flat onto the marble desk staring off-screen stunned",
    ),
    make_job(
        "fa_ps2_05",
        "footage_analysis",
        "Vito",
        "Symmetrical power close-up on @Vito sitting tall in his charcoal pinstripe suit, hands folded calmly on the marble desk with icy unblinking executive finality.",
        "deep, unhurried, ruthless deadpan dismissal",
        "Six cents a minute, and one free review on sign-up at TubeAPI. Pack your desk, Rico.",
        "@Vito slowly turns his head slightly away in cold billionaire dismissal",
    ),
]


def main() -> None:
    BASE.mkdir(parents=True, exist_ok=True)
    for speaker, (pfile, _) in CAST.items():
        p = PORTRAITS / pfile
        if not p.is_file():
            raise FileNotFoundError(f"Missing portrait for {speaker}: {p}")
    out_json = BASE / "ps2_jobs.json"
    out_json.write_text(json.dumps(JOBS, indent=2), encoding="utf-8")
    print(f"WROTE {len(JOBS)} PS2 Billionaire Drama jobs -> {out_json}")
    for c in ("nb3", "song_gen", "footage_analysis"):
        cnt = sum(1 for j in JOBS if j["campaign"] == c)
        print(f"  {c}: {cnt} clips")


if __name__ == "__main__":
    main()
