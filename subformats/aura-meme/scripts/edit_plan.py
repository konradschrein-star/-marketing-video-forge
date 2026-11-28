"""Edit decisions for the aura-meme videos (filled in after reviewing the clips)."""
from __future__ import annotations

from master import BEAT_S, Cue, Plan, Shot, Talk, add_shot, add_talk

PAUSE_S = 0.40  # micro-pause between the boss's last word and the drop


def montage(plan: Plan, shots: list[tuple], have: dict) -> None:
    """Beat-grid montage. shots = (clip, in_s, beats, pan_x, zoom). Missing clips fall back to the first one."""
    for clip, in_s, beats, pan_x, zoom in shots:
        if clip not in have:
            clip, in_s, pan_x, zoom = shots[0][0], shots[0][1], shots[0][3], shots[0][4]
        add_shot(plan, Shot(clip, in_s, round(beats * BEAT_S, 4), pan_x=pan_x, zoom=zoom))


def stage(plan: Plan, text: str, t0: float, t1: float) -> None:
    plan.cues.append(Cue(round(t0, 3), round(t1, 3), text))


def aura(carpet: str, carpet_pan: float) -> list[tuple]:
    """A-B-C-B-D-A-D (+ plate). A = red carpet, B = penthouse, C = coin floor, D = supercar."""
    return [
        (carpet, 1.2, 2, 0.0, 1.0),          # A: walk-in, centered
        ("m_penthouse", 1.6, 1, 0.0, 1.15),  # B: cash flick
        ("m_floor", 2.2, 2, 0.0, 1.0),       # C: coins falling on her
        ("m_penthouse", 5.0, 1, 0.0, 1.35),  # B: tighter
        ("m_car", 1.6, 2, 0.0, 1.0),         # D: shades come down
        (carpet, 4.6, 2, carpet_pan, 1.0),   # A: callback, the tangent character behind the rope
        ("m_car", 4.4, 2, 0.0, 1.15),        # D: shades back up
        ("m_plate", 0.2, 3, 0.0, 1.3),       # plate pulls away (the brand, diegetic)
    ]


def build_plan(n: int, cut_map: dict) -> tuple[Plan, float, float]:
    plan = Plan()
    if n == 1:
        add_talk(plan, cut_map, Talk("v1_01_hook_r2", ["What if the price police are down here?", "There's no way.",
                                                       "We're at the bottom of the ocean."], pan_x=-0.6))
        add_talk(plan, cut_map, Talk("v1_02_greg", ["Is that Greg?", "Greg works remote now."], hold_last=0.0))
        s0 = plan.t
        add_shot(plan, Shot("v1_02_greg", 4.6, 2.6, zoom=1.6, zoom_end=1.9, audio_db=-8))
        add_shot(plan, Shot("v1_03_sign", 2.2, 3.2, speed=1.6, audio_db=-6, zoom=1.05, pan_x=0.7))
        stage(plan, "*GREG WORKING REMOTE*", s0, s0 + 3.6)
        add_talk(plan, cut_map, Talk("v1_04_boss", ["Forty bucks a clip?", "That's a felony."], head=2.3, tail=PAUSE_S,
                                     hold_last=0.3))
        drop = plan.t  # the boss slice tail carries the micro-pause; the montage starts on the drop
        montage(plan, aura("v1_m_carpet", -0.75), cut_map)
        return plan, drop, PAUSE_S
    if n == 2:
        add_talk(plan, cut_map, Talk("v2_01_hook", ["Sire, what if the price police come here?", "Impossible.",
                                                    "We have a moat."], pan_x=-0.25))
        add_talk(plan, cut_map, Talk("v2_02_gerald", ["Get ready with me for the siege."], hold_last=0.0))
        s0 = plan.t
        add_shot(plan, Shot("v2_02_gerald", 2.0, 2.4, zoom=1.15, zoom_end=1.35, audio_db=-8))
        add_shot(plan, Shot("v2_03_sign", 3.4, 3.0, speed=1.5, audio_db=-6, zoom=1.0, pan_x=-0.1))
        stage(plan, "*SIR GERALD FILMING A GRWM*", s0, s0 + 3.2)
        add_talk(plan, cut_map, Talk("v2_04_boss", ["A moat is not a pricing strategy."], head=2.6, tail=PAUSE_S,
                                     hold_last=0.3))
        drop = plan.t
        montage(plan, aura("v2_m_carpet", -0.75), cut_map)
        return plan, drop, PAUSE_S
    if n == 3:
        add_talk(plan, cut_map, Talk("v3_01_hook", ["What if the price police come up here?", "Impossible.",
                                                    "We took a vow of silence."], pan_x=0.1))
        david = "v3_02_david_r2" if "v3_02_david_r2" in cut_map else "v3_02_david"
        add_talk(plan, cut_map, Talk(david, ["Chat, day forty of the vow of silence."], hold_last=0.0))
        s0 = plan.t
        info = cut_map[david]
        add_shot(plan, Shot(david, min(float(info["true_speech_offset_s"]) + 0.4, 5.2), 2.4, zoom=1.0,
                            audio_db=-8))
        add_shot(plan, Shot("v3_03_sign", 3.2, 2.5, speed=1.5, audio_db=-6, pan_x=0.8))
        stage(plan, "*BROTHER DAVID GOING LIVE*", s0, s0 + 3.2)
        add_talk(plan, cut_map, Talk("v3_04_boss", ["Brother.", "Contact sales is not a price."], head=2.2, tail=PAUSE_S,
                                     hold_last=0.3))
        drop = plan.t
        montage(plan, aura("v3_m_carpet", -0.6), cut_map)
        return plan, drop, PAUSE_S
    raise KeyError(n)
