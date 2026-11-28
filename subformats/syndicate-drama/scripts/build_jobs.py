"""Shot list for the three Omni 1.2 syndicate ads (2026-11-24).

Writes manifests/jobs.json. Every prompt follows the playbook contract: one continuous shot,
speech from frame zero, a concrete exit action, room foley only, no music.
Character bibles are repeated verbatim in every shot so the cast stays consistent.
"""
from __future__ import annotations

import json
from pathlib import Path

BASE = Path(__file__).resolve().parent

DON = (
    "the boss, a heavyset 60-year-old silver-haired European crime boss with a neatly trimmed silver beard, "
    "in a bespoke charcoal three-piece suit, white pocket square and a heavy black cashmere overcoat"
)
BRUNO = (
    "the enforcer, a broad-shouldered 38-year-old bald man with a short dark beard, "
    "in a tailored black wool coat and black leather gloves"
)
NICO = (
    "the nephew, a nervous 25-year-old slim man with slicked-back dark hair and a thin mustache, "
    "in a shiny burgundy velvet blazer over a black open-collar shirt"
)
CONSIG = (
    "the consigliere, a gaunt 64-year-old man with round wire-rim glasses and a grey mustache, "
    "in a navy pinstripe suit and a grey wool scarf"
)
RIVAL = (
    "the rival buyer, a sharp 45-year-old man with a slick black ponytail in a cream linen suit "
    "and an open-collar black shirt"
)
RAIDERS = (
    "three rival crew members in black knitted ski masks and dark bomber jackets, holding bright flashlights, "
    "no weapons"
)

AUDIO = (
    "Audio design: crisp lip-synced English dialogue and subtle room foley ONLY. "
    "Strictly NO background music, NO musical score."
)
AUDIO_FOLEY = "Audio design: subtle room foley ONLY, no dialogue. Strictly NO background music, NO musical score."
NEG = (
    "background music, musical score, soundtrack, orchestral music, synth beat, singing, watermark, subtitles, "
    "captions, text overlay, logo, apple logo, brand logo, UI overlay, cartoon, illustration, deformed hands, real firearm, metal gun"
)

ROOM1 = (
    "a candlelit mahogany back room of an old trattoria at night, red leather booth, white tablecloth, "
    "heavy snow falling past a fogged window, warm tungsten key light and deep shadows"
)
DOCK = (
    "a foggy industrial harbor at night, stacked rusty shipping containers, orange sodium lamps, "
    "wet asphalt reflecting the light, a black 1970s sedan parked nearby"
)
WAREHOUSE = (
    "a vast empty concrete warehouse at night, dusty shafts of cold moonlight through high broken windows, "
    "a single unbranded matte-black laptop with a plain logo-free lid glowing on a steel crate in the middle of the floor, "
    "pallets of banded hundred-dollar bill bricks stacked in the shadows"
)


def talk(lens: str, setting: str, framing: str, speaker: str, line: str, exit_action: str) -> str:
    return (
        f"Continuous unbroken {lens} anamorphic crime-drama shot, no scene cuts, full-frame digital cinema image with clean square edges. "
        f"{setting}. {framing} "
        f"{speaker[0].upper() + speaker[1:]} begins speaking immediately at frame zero with crisp, continuous, deadpan urgency: "
        f"\"{line}\" Right as the final word ends, {exit_action}. {AUDIO}"
    )


def broll(setting: str, action: str) -> str:
    return (
        f"Continuous unbroken 35mm anamorphic crime-drama shot, no scene cuts, full-frame digital cinema image with clean square edges. "
        f"{setting}. {action} {AUDIO_FOLEY}"
    )


JOBS: list[dict] = [
    # ---------------- AD 1: STRAY SHEEP ----------------
    {
        "name": "a1_01_nephew_brag",
        "ad": 1,
        "line": "Uncle, good news. I paid an agency ten thousand dollars for one commercial.",
        "prompt": talk(
            "50mm", ROOM1,
            f"Medium two-shot: {DON} sits in the booth with a tiny espresso cup while {NICO} stands proudly beside the table.",
            "the nephew", "Uncle, good news. I paid an agency ten thousand dollars for one commercial.",
            "the boss slowly sets his espresso cup down on the saucer with a sharp porcelain click and stares at him",
        ),
    },
    {
        "name": "a1_02_boss_stray_sheep",
        "ad": 1,
        "line": "Ten thousand dollars. For one commercial. You have strayed, my little sheep.",
        "prompt": talk(
            "85mm", ROOM1,
            f"Tight close-up on {DON}, seated in the booth, candlelight on one side of his face; {BRUNO} stands motionless in the soft-focus background.",
            "the boss", "Ten thousand dollars. For one commercial. You have strayed, my little sheep.",
            "the enforcer behind him slowly tightens his black leather gloves with an audible creak",
        ),
    },
    {
        "name": "a1_03_laptop_reveal",
        "ad": 1,
        "line": "This family makes commercials for cents. Avatarity. One laptop. No agency.",
        "prompt": talk(
            "50mm", ROOM1,
            f"{BRUNO} places a slim unbranded matte-black laptop with a plain logo-free lid on the white tablecloth and opens it; the screen's cool glow lights the face of {DON}.",
            "the boss", "This family makes commercials for cents. Avatarity. One laptop. No agency.",
            "the boss turns the glowing laptop around with two fingers so it faces the camera",
        ),
    },
    {
        "name": "a1_04_nephew_shock",
        "ad": 1,
        "line": "Cents? The whole commercial? Uncle, I gave them ten thousand dollars.",
        "prompt": talk(
            "85mm", ROOM1,
            f"Close-up on {NICO}, his face lit by the cool glow of a laptop screen just below the frame, eyes wide.",
            "the nephew", "Cents? The whole commercial? Uncle, I gave them ten thousand dollars.",
            "he swallows hard and slowly loosens his shirt collar with one finger",
        ),
    },
    {
        "name": "a1_05_boss_exit",
        "ad": 1,
        "line": "Call the agency. Tell them the family has its own studio now.",
        "prompt": talk(
            "35mm", ROOM1,
            f"{DON} rises from the booth and buttons his overcoat while {BRUNO} holds the door open to the snowy street.",
            "the boss", "Call the agency. Tell them the family has its own studio now.",
            "the boss turns and walks out the door into the falling snow, the enforcer following him",
        ),
    },
    {
        "name": "a1_06_insert_laptop_cash",
        "ad": 1,
        "line": "",
        "prompt": broll(
            ROOM1,
            "Slow dolly-in close-up on a slim unbranded matte-black laptop glowing on the white tablecloth beside a tiny espresso cup and a stack of banded hundred-dollar bills, the screen showing a cinematic film scene playing, candle flames flickering, no people speaking.",
        ),
    },
    # ---------------- AD 2: THE SHIPMENT ----------------
    {
        "name": "a2_01_consig_shipment",
        "ad": 2,
        "line": "The shipment landed, boss. Omni. Eight-second clips. Twenty-eight cents each.",
        "prompt": talk(
            "50mm", DOCK,
            f"{CONSIG} steps out of the black sedan toward {DON}, who waits by the containers in the fog.",
            "the consigliere", "The shipment landed, boss. Omni. Eight-second clips. Twenty-eight cents each.",
            "he shuts the heavy car door behind him with a solid thud",
        ),
    },
    {
        "name": "a2_02_crate_open",
        "ad": 2,
        "line": "Mother of God. It is pure cinema.",
        "prompt": talk(
            "35mm", DOCK,
            f"{BRUNO} pries open a wooden shipping crate with a crowbar; brilliant cool cyan light spills out of the crate across his face.",
            "the enforcer", "Mother of God. It is pure cinema.",
            "he lets the crowbar drop onto the wet asphalt with a loud metallic clang",
        ),
    },
    {
        "name": "a2_03_rival_question",
        "ad": 2,
        "line": "Twenty-eight cents a clip? Nobody sells that cheap. Who is your supplier?",
        "prompt": talk(
            "85mm", DOCK,
            f"Close-up on {RIVAL}, leaning on the hood of a car in the fog, cyan light from an open crate reflecting in his eyes.",
            "the rival buyer", "Twenty-eight cents a clip? Nobody sells that cheap. Who is your supplier?",
            "he slowly takes off his dark sunglasses and narrows his eyes",
        ),
    },
    {
        "name": "a2_04_boss_supplier",
        "ad": 2,
        "line": "Omni. On Avatarity. No contract. No minimum. No questions.",
        "prompt": talk(
            "85mm", DOCK,
            f"Tight close-up on {DON} in the fog, orange sodium light on one side of his face, faint cold smile.",
            "the boss", "Omni. On Avatarity. No contract. No minimum. No questions.",
            "he flicks a single silver coin onto the car hood where it spins and rings",
        ),
    },
    {
        "name": "a2_05_count_coins",
        "ad": 2,
        "line": "Twenty-eight cents. The count is good.",
        "prompt": talk(
            "50mm", DOCK,
            f"Close shot over the black car hood: {BRUNO} counts one quarter and three pennies with a gloved fingertip, deadly serious, the rival buyer watching.",
            "the enforcer", "Twenty-eight cents. The count is good.",
            "he snaps a small matte-black steel case shut with a decisive click",
        ),
    },
    {
        "name": "a2_06_insert_container_glow",
        "ad": 2,
        "line": "",
        "prompt": broll(
            DOCK,
            "Slow low crane shot as two men in dark coats swing open the steel doors of a shipping container; brilliant cool cyan light floods out into the fog, no people speaking.",
        ),
    },
    # ---------------- AD 3: ONE LAPTOP ----------------
    {
        "name": "a3_01_raid_entry",
        "ad": 3,
        "line": "Where are the cameras? Where is the film crew? Where is the studio?",
        "prompt": talk(
            "35mm", WAREHOUSE,
            f"{RAIDERS} burst through the steel side door, flashlight beams sweeping the empty floor; their leader shouts.",
            "the leader of the masked crew", "Where are the cameras? Where is the film crew? Where is the studio?",
            "all three flashlight beams swing and land on the single glowing laptop on the steel crate",
        ),
    },
    {
        "name": "a3_02_boss_laptop",
        "ad": 3,
        "line": "There is no crew. There is no studio. There is only Avatarity Studio.",
        "prompt": talk(
            "50mm", WAREHOUSE,
            f"{DON} sits calmly on a folding chair beside the steel crate, typing on the glowing laptop with one finger, flashlight beams on him.",
            "the boss", "There is no crew. There is no studio. There is only Avatarity Studio.",
            "he presses the enter key with one finger, slow and decisive",
        ),
    },
    {
        "name": "a3_03_watergun",
        "ad": 3,
        "line": "Hands where I can see them. This one is loaded.",
        "prompt": talk(
            "50mm", WAREHOUSE,
            f"{BRUNO} steps out of the shadows aiming a bright neon-yellow and orange plastic toy water pistol dead-steady at the camera, completely serious.",
            "the enforcer", "Hands where I can see them. This one is loaded.",
            "he squirts one tiny jet of water from the toy pistol onto the dusty floor",
        ),
    },
    {
        "name": "a3_04_raider_login",
        "ad": 3,
        "line": "So one prompt makes the whole movie? Can I get a login?",
        "prompt": talk(
            "85mm", WAREHOUSE,
            "Close-up on the masked crew leader in a black knitted ski mask rolled up to his forehead, revealing a sincere bearded face, flashlight lowered, staring at the glowing laptop.",
            "the crew leader", "So one prompt makes the whole movie? Can I get a login?",
            "a small jet of water from a neon-yellow toy water pistol hits his chest and he flinches",
        ),
    },
    {
        "name": "a3_05_boss_close",
        "ad": 3,
        "line": "Avatarity dot dev. Tell your crew. Bring your own laptop.",
        "prompt": talk(
            "50mm", WAREHOUSE,
            f"{DON} sits beside the steel crate with the glowing laptop, the masked crew frozen in the background.",
            "the boss", "Avatarity dot dev. Tell your crew. Bring your own laptop.",
            "he snaps the laptop lid shut and the warehouse falls into darkness",
        ),
    },
    {
        "name": "a3_06_insert_laptop_pallets",
        "ad": 3,
        "line": "",
        "prompt": broll(
            WAREHOUSE,
            "Slow dolly toward the single glowing laptop on the steel crate, dust drifting through the moonlight shafts, pallets of cash bricks in the shadows, no people.",
        ),
    },
]

JOBS.append({
    "name": "a3_07_squirt_reaction",
    "ad": 3,
    "line": "Line up. One login each.",
    "prompt": talk(
        "50mm", WAREHOUSE,
        f"Medium two-shot: {BRUNO} faces a bearded rival crew member in a black knitted beanie and dark bomber jacket; the enforcer holds a bright neon-yellow and orange plastic toy water pistol.",
        "the enforcer", "Line up. One login each.",
        "he squirts one small jet of water from the toy pistol onto the crew member's chest, the crew member flinches and the enforcer stays completely deadpan",
    ),
})

# ---------------- AD 2 (v2, 2026-11-24 brief change): THE FACELESS EMPIRE ----------------
# Replaces the Omni shipment ad. About Avatarity Studio avatars + voice; no event, no prices.
BOOK = (
    "the bookkeeper, a plump 52-year-old woman with a sharp silver bob haircut and red reading glasses, "
    "in a black turtleneck and a string of pearls"
)
OFFICE = (
    "a smoky 1970s wood-paneled back office above a closed nightclub at night, green banker's lamps, "
    "a cash-counting machine on a leather-topped desk, and one whole wall covered by twelve glowing monitors, "
    "each showing a different smiling news-style presenter talking to camera"
)
JOBS += [
    {
        "name": "b2_01_monitor_wall",
        "ad": 2,
        "line": "",
        "prompt": broll(
            OFFICE,
            f"Slow push-in toward the wall of twelve glowing monitors, every screen a different presenter talking; {DON} stands in silhouette in front of the wall with his hands behind his back, smoke drifting through the screen light, no people speaking.",
        ),
    },
    {
        "name": "b2_02_book_forty",
        "ad": 2,
        "line": "Forty channels. Forty hosts. Not one of them has ever asked for lunch.",
        "prompt": talk(
            "50mm", OFFICE,
            f"Medium shot of {BOOK} at the leather desk with an open ledger, the monitor wall glowing behind her.",
            "the bookkeeper", "Forty channels. Forty hosts. Not one of them has ever asked for lunch.",
            "she snaps the heavy ledger shut with a loud thump",
        ),
    },
    {
        "name": "b2_03_nico_where",
        "ad": 2,
        "line": "Uncle, I never see these people come in. Where do they even sit?",
        "prompt": talk(
            "85mm", OFFICE,
            f"Close-up on {NICO}, the glow of the monitor wall flickering across his confused face.",
            "the nephew", "Uncle, I never see these people come in. Where do they even sit?",
            "he looks slowly around the empty office, confused",
        ),
    },
    {
        "name": "b2_04_boss_dont",
        "ad": 2,
        "line": "They don't sit. They don't sleep. They don't ask for a raise.",
        "prompt": talk(
            "85mm", OFFICE,
            f"Tight close-up on {DON} lit by the cool glow of the monitor wall, a tiny espresso cup in his hand.",
            "the boss", "They don't sit. They don't sleep. They don't ask for a raise.",
            "he sets the espresso cup down on its saucer with a sharp click",
        ),
    },
    {
        "name": "b2_05_boss_click",
        "ad": 2,
        "line": "Avatarity Studio. Any face. Any voice. One click.",
        "prompt": talk(
            "35mm", OFFICE,
            f"Wide shot: {DON} stands at the leather desk in front of the monitor wall, one finger resting on an unbranded black keyboard.",
            "the boss", "Avatarity Studio. Any face. Any voice. One click.",
            "he presses one key and all twelve monitors switch at once to twelve brand-new presenters",
        ),
    },
    {
        "name": "b2_06_book_raise",
        "ad": 2,
        "line": "Boss. Channel twelve says he wants a raise.",
        "prompt": talk(
            "85mm", OFFICE,
            f"Close-up on {BOOK} holding a black rotary telephone receiver to her ear, completely deadpan, peering over her red glasses.",
            "the bookkeeper", "Boss. Channel twelve says he wants a raise.",
            "she slowly lowers the telephone receiver and raises one eyebrow",
        ),
    },
    {
        "name": "b2_07_boss_unplug",
        "ad": 2,
        "line": "Channel twelve is an avatar. Bruno.",
        "prompt": talk(
            "50mm", OFFICE,
            f"Medium two-shot: {DON} in the foreground, {BRUNO} standing beside the glowing monitor wall behind him.",
            "the boss", "Channel twelve is an avatar. Bruno.",
            "the enforcer yanks the power cable out of one monitor and that screen goes black while the other eleven keep talking",
        ),
    },
    {
        "name": "b2_08_insert_cash_machine",
        "ad": 2,
        "line": "",
        "prompt": broll(
            OFFICE,
            "Extreme close-up of the cash-counting machine riffling a thick stack of hundred-dollar bills at high speed, the monitor wall reflected in its chrome, no people speaking.",
        ),
    },
    # Establishing shots for visual variety in ads 1 and 3
    {
        "name": "a1_00_exterior_snow",
        "ad": 1,
        "line": "",
        "prompt": broll(
            "a narrow old-town street at night in heavy snowfall, a warmly lit trattoria window with lace curtains, old stone facades",
            "Low tracking shot as a long black 1970s sedan glides to a stop in the snow in front of the glowing trattoria window, headlights cutting through the snowfall, no people speaking.",
        ),
    },
    {
        "name": "a3_00_exterior_van",
        "ad": 3,
        "line": "",
        "prompt": broll(
            "the outside of a huge abandoned brick warehouse at night in heavy rain, wet cobblestones, one flickering sodium lamp",
            f"A black panel van skids to a stop on the wet cobblestones and {RAIDERS} jump out and run toward the steel side door, flashlight beams slicing through the rain, no people speaking.",
        ),
    },
]

JOBS += [
    {
        "name": "b2_09_insert_plug",
        "ad": 2,
        "line": "",
        "prompt": broll(
            OFFICE,
            "Extreme close-up: a black leather-gloved hand grips a thick power cable at an old brass wall socket and yanks the plug out in one sharp motion, sparks of screen light flickering across the wood paneling, no people speaking.",
        ),
    },
    {
        "name": "b2_10_book_withdraws",
        "ad": 2,
        "line": "Never mind. Channel twelve withdraws his request.",
        "prompt": talk(
            "85mm", OFFICE,
            f"Close-up on {BOOK} holding a black rotary telephone receiver to her ear, peering over her red glasses, one monitor behind her now dark.",
            "the bookkeeper", "Never mind. Channel twelve withdraws his request.",
            "she hangs the receiver back on the rotary phone with a firm click and goes back to her ledger",
        ),
    },
]


# Regenerations: (new name, base job name, prompt tweaks applied to the base prompt)
RETRIES: list[tuple[str, str, list[tuple[str, str]]]] = [
    ("a1_03_laptop_reveal_v2", "a1_03_laptop_reveal", []),
]


def main() -> None:
    by_name = {j["name"]: j for j in JOBS}
    for new, base, tweaks in RETRIES:
        j = dict(by_name[base])
        for a, b in tweaks:
            j["prompt"] = j["prompt"].replace(a, b)
        j["name"] = new
        JOBS.append(j)
    out = []
    for j in JOBS:
        out.append({**j, "negative_prompt": NEG, "duration": 8, "model": "omni-1.2-flash", "aspect_ratio": "16:9"})
    p = BASE / "manifests" / "jobs.json"
    p.write_text(json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"wrote {len(out)} jobs -> {p}")


if __name__ == "__main__":
    main()
