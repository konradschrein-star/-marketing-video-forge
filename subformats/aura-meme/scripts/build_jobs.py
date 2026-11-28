"""Shot list for the three "aura meme" Avatarity videos (2026-11-24).

Writes manifests/jobs.json for vps1_runner.py. Every prompt repeats the fixed two-sentence
character bibles verbatim so the cast stays consistent across clips. All cast members are
original archetypes; no real person, creator or brand is depicted.
"""
from __future__ import annotations

import json
from pathlib import Path

BASE = Path(__file__).resolve().parent

# ---- recurring boss (all three videos) -------------------------------------------------------
BOSS = (
    "The Price Police: a stern 70-year-old woman with a sharp silver bob haircut, small round black sunglasses "
    "and bright red lipstick. She wears an immaculate black power suit with wide shoulders, a black turtleneck "
    "and a small gold badge pinned to her lapel."
)

# ---- video 1: submarine ---------------------------------------------------------------------
VANCE = (
    "Vance: a smug 40-year-old tech CEO with slicked-back blond hair and neat stubble. He wears a grey quilted "
    "fleece vest over a crisp light-blue button-down shirt and white wireless earbuds."
)
TOBY = (
    "Toby: an anxious 23-year-old intern with messy dark curly hair and round glasses. He wears an oversized "
    "mustard-yellow hoodie with a lanyard and holds a phone with a cracked screen."
)
GREG = (
    "Greg: a relaxed 35-year-old man with a shaved head and a thick brown beard. He wears a beige tracksuit "
    "and white sneakers and holds a plastic cup of iced coffee."
)
SUB = (
    "the cramped control room of a deep-sea research submarine, red and amber instrument lights, riveted steel "
    "walls and big round brass porthole windows looking out onto the dark blue ocean floor lit by floodlights"
)

# ---- video 2: castle ------------------------------------------------------------------------
KING = (
    "King Bartholomew: a smug 30-year-old king with a short ginger beard and a heavy gold crown tilted slightly "
    "to one side. He wears a crimson velvet robe with white fur trim over a modern grey quilted fleece vest."
)
ADVISOR = (
    "The royal advisor: a nervous 55-year-old thin man with a long grey beard and a black skullcap. He wears "
    "long dark-green velvet robes and clutches a rolled parchment scroll."
)
GERALD = (
    "Sir Gerald: a broad 28-year-old knight with a blond mullet and a sunburned face. He wears full polished "
    "steel plate armor without a helmet."
)
CASTLE = (
    "a vast torch-lit medieval stone throne hall, a long banquet table with candles, banners on the walls, and "
    "tall arched windows showing a castle moat and a lowered wooden drawbridge outside in daylight"
)

# ---- video 3: monastery ---------------------------------------------------------------------
ANSELM = (
    "Brother Anselm: a serene 65-year-old monk with a white tonsure haircut and a long white beard. He wears a "
    "heavy brown wool hooded habit tied with a rope belt."
)
FELIX = (
    "Brother Felix: a nervous 25-year-old monk with a buzz cut and big ears. He wears the same heavy brown wool "
    "hooded habit and holds a lit candle."
)
DAVID = (
    "Brother David: a cheerful 30-year-old monk with a curly black beard and white wireless earbuds. He wears "
    "the same heavy brown wool hooded habit tied with a rope belt."
)
CHAPEL = (
    "a candlelit stone monastery chapel built on top of a snowy mountain peak above the clouds, rough stone "
    "walls, wooden pews, and a large arched window with a blizzard outside"
)

LOOK = (
    "Cinematic high-contrast photoreal TV-series image, shot on a 35mm cinema camera, natural skin texture, "
    "deep blacks, no scene cuts. Keep every character and the main action tightly in the center of the frame."
)
AUDIO = "Audio: crisp lip-synced English dialogue and subtle room foley only. Strictly no background music, no musical score."
AUDIO_FOLEY = "Audio: subtle room foley only, no dialogue. Strictly no background music, no musical score."
NEG = (
    "background music, musical score, soundtrack, singing, watermark, subtitles, captions, text overlay, logo, "
    "brand logo, UI overlay, cartoon, illustration, anime, deformed hands, extra fingers, blurry, low quality, "
    "scene cut, split screen"
)


def job(name: str, video: int, prompt: str, line: str = "", foley: bool = False) -> dict:
    return {
        "name": name,
        "video": video,
        "line": line,
        "prompt": f"{prompt} {LOOK} {AUDIO_FOLEY if foley else AUDIO}",
        "negative_prompt": NEG,
        "duration": 8,
        "model": "omni-1.2-flash",
        "aspect_ratio": "16:9",
    }


def montage(name: str, video: int, scene: str) -> dict:
    return job(name, video, f"{BOSS} {scene}", foley=True)


JOBS: list[dict] = [
    # ================= VIDEO 1 =================
    job("v1_01_hook", 1,
        f"{TOBY} {VANCE} Setting: {SUB}. Medium two-shot: Vance sits at the sonar console, Toby stands right behind "
        "him nervously glancing at the porthole. Toby begins speaking immediately at frame zero, worried and quiet: "
        "\"What if the price police are down here?\" Vance answers without looking up, bored and totally certain: "
        "\"There's no way. We're at the bottom of the ocean.\" Then Vance sips from a small espresso cup.",
        line="What if the price police are down here? There's no way. We're at the bottom of the ocean."),
    job("v1_02_greg", 1,
        f"{TOBY} {VANCE} {GREG} Setting: {SUB}. Shot from inside over the shoulders of Toby and Vance, looking "
        "through a big round porthole: outside on the floodlit ocean floor Greg sits in a folding camping chair, "
        "completely dry, no diving gear, typing on a laptop on his knees and sipping his iced coffee while a fish "
        "swims past his head. Toby begins speaking immediately at frame zero, squinting: \"Is that Greg?\" "
        "Vance replies flatly, unbothered: \"Greg works remote now.\"",
        line="Is that Greg? Greg works remote now."),
    job("v1_03_sign", 1,
        f"{TOBY} {VANCE} Setting: {SUB}. The camera starts on Toby and Vance standing at a porthole, then slowly "
        "pans right along the riveted wall to a second round porthole. Through it, on the floodlit sandy ocean "
        "floor, stands a battered rusty metal sign on a post with bold white block letters reading \"NO OVERPAYING\". "
        "Toby and Vance freeze completely, eyes wide, slowly turning their heads toward the sign. A low hull creak.",
        foley=True),
    job("v1_04_boss", 1,
        f"{BOSS} {TOBY} {VANCE} Setting: {SUB}. The heavy round steel hatch swings open with a loud metal clank. "
        "The Price Police steps through into the submarine, perfectly dry, stomps two steps toward the camera while "
        "Toby and Vance freeze behind her, then raises her arm and points straight into the lens and says flatly, "
        "with total authority: \"Forty bucks a clip? That's a felony.\" She holds the point, motionless.",
        line="Forty bucks a clip? That's a felony."),
    montage("v1_m_carpet", 1,
            f"{GREG} Slow-motion: the Price Police walks slowly down a red carpet straight toward the camera at a "
            "glamorous night premiere, flashbulbs popping, bodyguards in black suits, gold velvet ropes on both "
            "sides. Behind the velvet rope on the left stands Greg holding his iced coffee and a laptop, watching her "
            "pass with total respect."),
    # ================= VIDEO 2 =================
    job("v2_01_hook", 2,
        f"{ADVISOR} {KING} Setting: {CASTLE}. Medium two-shot: King Bartholomew lounges sideways on a huge stone "
        "throne, the royal advisor leans in beside him. The advisor begins speaking immediately at frame zero, worried "
        "and quiet: \"Sire, what if the price police come here?\" The king answers lazily without looking at him, "
        "completely certain: \"Impossible. We have a moat.\" Then he bites into a turkey leg.",
        line="Sire, what if the price police come here? Impossible. We have a moat."),
    job("v2_02_gerald", 2,
        f"{GERALD} Setting: {CASTLE}. Sir Gerald stands at the banquet table filming himself on a smartphone that "
        "floats in midair in front of his face with nothing holding it. He pulls on a steel gauntlet and begins "
        "speaking to the phone immediately at frame zero in a bubbly influencer voice: \"Get ready with me for the "
        "siege.\" Then he blows a kiss at the phone. Courtiers in the background ignore the floating phone.",
        line="Get ready with me for the siege."),
    job("v2_03_sign", 2,
        f"{KING} {ADVISOR} Setting: {CASTLE}. The camera starts on the king on his throne and the advisor, then "
        "slowly pans left across the hall to a tall arched window. Outside, at the end of the lowered wooden "
        "drawbridge over the moat, stands a weathered wooden sign nailed to a post with big painted white letters "
        "reading \"NO OVERPAYING\". The king and the advisor freeze, eyes wide, slowly turning toward the window.",
        foley=True),
    job("v2_04_boss", 2,
        f"{BOSS} {KING} Setting: {CASTLE}. The heavy oak doors of the throne hall swing open with a boom. The Price "
        "Police strides in, soaking wet from the chest down with moat water dripping from her suit, stomps two steps "
        "toward the camera while the king freezes on his throne behind her, then raises her arm, points straight "
        "into the lens and says flatly, with total authority: \"A moat is not a pricing strategy.\" She holds the "
        "point, motionless.",
        line="A moat is not a pricing strategy."),
    montage("v2_m_carpet", 2,
            f"{GERALD} Slow-motion: the Price Police walks slowly down a red carpet straight toward the camera at a "
            "glamorous night premiere, flashbulbs popping, bodyguards in black suits, gold velvet ropes on both "
            "sides. Behind the velvet rope on the left stands Sir Gerald in his armor, filming her on a smartphone "
            "that floats in midair, watching with total respect."),
    # ================= VIDEO 3 =================
    job("v3_01_hook", 3,
        f"{FELIX} {ANSELM} Setting: {CHAPEL}. Medium two-shot: Brother Anselm kneels in prayer with closed eyes, "
        "Brother Felix kneels beside him holding his candle. Felix begins whispering immediately at frame zero, "
        "worried: \"What if the price police come up here?\" Anselm answers calmly with his eyes still closed, "
        "completely certain: \"Impossible. We took a vow of silence.\" Felix slowly nods.",
        line="What if the price police come up here? Impossible. We took a vow of silence."),
    job("v3_02_david", 3,
        f"{DAVID} Setting: {CHAPEL}. Brother David sits cross-legged, levitating calmly one foot above a meditation "
        "cushion, in front of a glowing ring light and a phone on a small tripod. He begins speaking to the phone "
        "immediately at frame zero, cheerful livestreamer voice: \"Chat, day forty of the vow of silence.\" Then he "
        "waves at the phone. Two monks walk past in the background without reacting.",
        line="Chat, day forty of the vow of silence."),
    job("v3_03_sign", 3,
        f"{ANSELM} {FELIX} Setting: {CHAPEL}. The camera starts on Brother Anselm and Brother Felix kneeling, then "
        "slowly pans right to the large arched window. Outside, on the snowy mountain path in the blizzard, stands "
        "a wooden sign half buried in snow with big carved white letters reading \"NO OVERPAYING\". Both monks "
        "freeze, eyes wide, slowly turning toward the window. Wind howls.",
        foley=True),
    job("v3_04_boss", 3,
        f"{BOSS} {ANSELM} {FELIX} Setting: {CHAPEL}. The chapel door bursts open in a gust of snow. The Price Police "
        "strides in with snow on her shoulders and sunglasses, not out of breath at all, stomps two steps toward the "
        "camera while the monks freeze behind her, then raises her arm, points straight into the lens and says "
        "flatly, with total authority: \"Brother. Contact sales is not a price.\" She holds the point, motionless.",
        line="Brother. Contact sales is not a price."),
    montage("v3_m_carpet", 3,
            f"{DAVID} Slow-motion: the Price Police walks slowly down a red carpet straight toward the camera at a "
            "glamorous night premiere, flashbulbs popping, bodyguards in black suits, gold velvet ropes on both "
            "sides. Behind the velvet rope on the left stands Brother David levitating one foot above the ground, "
            "filming her on a phone, watching with total respect."),
    # ================= shared aura montage =================
    montage("m_penthouse", 0,
            "In a dark luxury penthouse at night with floor-to-ceiling windows over a glittering city skyline, the "
            "Price Police stands at a white marble kitchen island and slowly counts a thick stack of hundred-dollar "
            "bills, flicking each bill with her thumb, deadpan, unbothered."),
    montage("m_floor", 0,
            "Top-down overhead shot looking straight down: the Price Police lies on her back on a floor completely "
            "covered in thousands of shiny silver coins, arms spread wide, sunglasses on, perfectly deadpan, while "
            "a few more coins rain down around her."),
    montage("m_car", 0,
            "Inside a matte-black supercar at night, the Price Police sits in the driver seat, neon city lights "
            "sliding across the windshield; she slowly lowers her small round sunglasses with one finger, looks "
            "at the camera over them, then pushes them back up. Quilted black leather seats with a headrest "
            "embroidered in white with the word AVATARITY."),
]


def main() -> None:
    out = BASE / "manifests" / "jobs.json"
    order = {1: 0, 0: 1, 2: 2, 3: 3}
    jobs = sorted(JOBS, key=lambda j: order[j["video"]])
    out.write_text(json.dumps(jobs, indent=1), encoding="utf-8")
    print(f"wrote {len(JOBS)} jobs -> {out}")


if __name__ == "__main__":
    main()
