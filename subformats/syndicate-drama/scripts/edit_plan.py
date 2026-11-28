"""Edit decisions for the three ads. Block = one spoken run inside a clip (pauses over 0.58 s split it).

Notes from clip review:
- a1_* clips carry soft rounded film-gate corners, so they get a 1.07 zoom.
- a1_03 v1 shows a real laptop maker's logo on the lid between 2.0 and 5.0 s, v2 from 5.8 s on.
  We use v2 for the first three blocks (clean) and v1 only for "No agency" (screen faces camera).
"""
from __future__ import annotations

from master_ads import Broll, Card, Talk, start_of

Z1 = 1.07

AD1 = [
    Broll("a1_00_exterior_snow", in_s=0.6, dur_s=1.4, speed=3.0),
    Talk("a1_01_nephew_brag", ["Uncle, good news. I paid an agency $10,000 for one commercial."], tail_extra=0.55, zoom=Z1),
    Talk("a1_02_boss_stray_sheep", ["$10,000.", "For one commercial.", "You have strayed, my little sheep."], tail_extra=0.55, zoom=Z1),
    Talk("a1_03_laptop_reveal_v2", ["This family makes commercials for cents.", "Avatarity.", "One laptop."],
         drop_blocks=[3], zoom=Z1),
    Talk("a1_03_laptop_reveal", ["No agency."], drop_blocks=[0, 1], tail_extra=0.25, zoom=Z1),
    Broll("a1_06_insert_laptop_cash", in_s=1.3, dur_s=1.2, speed=3.0),
    Talk("a1_04_nephew_shock", ["Cents?", "The whole commercial?", "Uncle, I gave them $10,000."], tail_extra=0.9, zoom=Z1),
    Talk("a1_05_boss_exit", ["Call the agency.", "Tell them the family has its own studio now."], tail_extra=1.6, zoom=Z1),
    Card("end_ad1.png"),
]

# Ad 2 (brief change 2026-11-24 ~02:00Z): the Omni shipment ad is dropped; no event, no prices.
AD2 = [
    Broll("b2_01_monitor_wall", in_s=0.3, dur_s=1.5, speed=3.0),
    Talk("b2_02_book_forty", ["Forty channels.", "Forty hosts.", "Not one of them has ever asked for lunch."], tail_extra=0.5),
    Talk("b2_03_nico_where", ["Uncle, I never see these people come in.", "Where do they even sit?"], tail_extra=0.5),
    Talk("b2_04_boss_dont", ["They don't sit.", "They don't sleep.", "They don't ask for a raise."], tail_extra=0.5),
    Talk("b2_05_boss_click", ["Avatarity Studio.", "Any voice.", "One click."], drop_blocks=[1], tail_extra=1.0),  # "Any face" cut: reads as real-person likeness
    Broll("b2_08_insert_cash_machine", in_s=1.3, dur_s=1.0, speed=3.0, zoom=1.08),
    Talk("b2_06_book_raise", ["Boss.", "Channel twelve says he wants a raise."], tail_extra=0.6),
    Talk("b2_07_boss_unplug", ["Channel twelve is an avatar."], drop_blocks=[1], tail_extra=0.3),
    Broll("b2_09_insert_plug", in_s=5.2, dur_s=1.2, speed=1.0),  # glove yanks the plug, sparks
    Talk("b2_10_book_withdraws", ["Never mind.", "Channel twelve withdraws his request."], tail_extra=1.0),
    Card("end_ad2.png"),
]

AD3 = [
    Broll("a3_00_exterior_van", in_s=0.1, dur_s=1.2, speed=3.0),  # stop before the grille badge shows
    Talk("a3_01_raid_entry", ["Where are the cameras?", "Where is the film crew?", "Where is the studio?"], tail_extra=0.8),
    Broll("a3_06_insert_laptop_pallets", in_s=1.0, dur_s=1.4, speed=3.0),
    Talk("a3_02_boss_laptop", ["There is no crew.", "There is no studio.", "There is only Avatarity Studio."], tail_extra=0.5),
    Talk("a3_03_watergun", ["Hands where I can see them. This one is loaded."], tail_extra=2.2),
    Talk("a3_04_raider_login", ["So one prompt makes the whole movie?", "Can I get a login?"], tail_extra=0.3),
    Talk("a3_07_squirt_reaction", ["Line up.", "One login each."], tail_extra=1.1),
    Talk("a3_05_boss_close", ["avatarity.dev.", "Tell your crew.", "Bring your own laptop."], tail_extra=0.5),
    Card("end_ad3.png"),
]

SERIES = "THE FAMILY BUSINESS  ·  RUNS ON AVATARITY"

ADS = {
    1: {"shots": AD1, "title": f"CHAPTER ONE  ·  TEN THOUSAND DOLLARS|{SERIES}", "track": "gangstas_paradise_slowed.mp3",
        "track_drop_s": 32.72, "drop_at": lambda segs: start_of(segs, "a1_03_laptop_reveal_v2"), "music_db": -2.0},
    2: {"shots": AD2, "title": f"CHAPTER TWO  ·  FORTY HOSTS|{SERIES}", "track": "executioner_slowed.mp3",
        "drop_at": lambda segs: start_of(segs, "b2_05_boss_click"), "music_db": -2.5},
    3: {"shots": AD3, "title": f"CHAPTER THREE  ·  THE RAID|{SERIES}", "track": "nature_of_daylight.mp3",
        "track_drop_s": 194.5, "drop_at": lambda segs: start_of(segs, "a3_02_boss_laptop"), "music_db": -1.5},
}
