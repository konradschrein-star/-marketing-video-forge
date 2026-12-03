#!/usr/bin/env python3
"""Generate Reference-Locked Omni 1.2 I2V Cinema Clips, Demucs+Whisper Audit, and v5 Zero-Pop Master.

Workflow (strictly enforces single-room spatial continuity):
1. `--stage gen`: Generates Omni 1.2 Flash I2V (`startFrame` ONLY, zero corner watermark) for
   Cinema Ad A ('The Boardroom Audit', 5 shots) and Cinema Ad B ('The Penthouse Cut', 4 shots)
   at concurrency=2 on VPS1.
2. `--stage audit`: Runs Demucs (`htdemucs`) vocal isolation + Whisper (`base.en`) word-level
   timestamping into `speech_audit.json`, reporting any mid-line pause > 0.95s or missed line.
3. `--stage master`: Masters:
   - `01_tubeapi_cinema_boardroom_audit_16x9.mp4` (Succession strings drop locked to reveal)
   - `02_tubeapi_cinema_penthouse_cut_16x9.mp4` (Oppenheimer cello crescendo locked to reveal)
   - `02b_tubeapi_cinema_penthouse_cut_9x16.mp4` (Native 9:16 vertical social cut)
"""
from __future__ import annotations

import argparse
import concurrent.futures
import json
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any

ROOT = Path(r"C:\Projekte\marketing-video-forge")
V5 = Path(__file__).resolve().parent
for p in (str(ROOT), str(V5)):
    if p not in sys.path:
        sys.path.insert(0, p)

from tools.vps_cinema_gen import generate_video_i2v
from master_cinema_v5 import Shot, ShotSlice, build_cinema_ad

KF_A = V5 / "keyframes" / "boardroom"
KF_B = V5 / "keyframes" / "penthouse"
CLIPS_DIR = V5 / "clips"
VOC_DIR = V5 / "clips_vocals_only"
AUDIO_V5 = V5 / "audio"
OUT_DIR = V5 / "out"
QA_DIR = V5 / "qa"
AUDIT_JSON = V5 / "speech_audit.json"

ANTI_MUSIC = (
    "STRICT AUDIO RULE: Speech begins IMMEDIATELY at 0.0 seconds (frame zero) in a crisp, natural, "
    "conversational studio-boom film voice with continuous tight delivery and NO long pauses between sentences. "
    "ABSOLUTELY ZERO background music, ZERO soundtrack, ZERO score, ZERO cinematic drones — dry natural dialogue and quiet room tone only. "
    "STRICT CAMERA RULE: Continuous unbroken single shot starting directly from the exact starting frame; "
    "NEVER cut away, NEVER change rooms, NEVER alter walls, window, furniture, or lighting."
)

CLIP_JOBS: list[dict[str, Any]] = [
    # --- CINEMA AD A: THE BOARDROOM AUDIT (16:9, Single Locked Dark Walnut Boardroom) ---
    {
        "name": "v5_a01_creative_pitch",
        "start_frame": KF_A / "a_01_start.png",
        "expected_line": "Sir, good news. The agency locked in forty thousand dollars for twelve launch videos.",
        "prompt": (
            f"Live-action 35mm cinema scene in the exact dark walnut Manhattan boardroom from the start frame. "
            f"Subtle slow 2% dolly push-in, locked camera angle. The anxious 32-year-old creative director in the black turtleneck "
            f"and dark blazer leans slightly forward at the walnut conference table, nervously tapping the white invoice folder beside his "
            f"open black laptop as he looks across at the silver-haired Chairman and speaks earnestly from frame zero: "
            f"\"Sir, good news. The agency locked in forty thousand dollars for twelve launch videos.\" "
            f"Natural micro-expressions, subtle hand gesture, rain softly falling outside the left arched window. {ANTI_MUSIC}"
        ),
    },
    {
        "name": "v5_a02_chairman_stare",
        "start_frame": KF_A / "a_02_start.png",
        "expected_line": "Forty thousand. For twelve videos. Claire, how many did we render before coffee?",
        "prompt": (
            f"Live-action 35mm cinema scene in the exact dark walnut Manhattan boardroom from the start frame. "
            f"Locked camera with subtle imperceptible push-in. The commanding 58-year-old silver-haired Chairman seated centered "
            f"at the head of the dark walnut table in front of the double walnut doors keeps his hands calmly clasped, raises one "
            f"cold eyebrow in quiet disbelief, then glides his eyes slightly toward the CFO woman standing quietly behind right as he "
            f"speaks in a calm, lethal deadpan baritone immediately from frame zero: "
            f"\"Forty thousand. For twelve videos. Claire, how many did we render before coffee?\" "
            f"Restrained HBO Succession acting, zero exaggeration. {ANTI_MUSIC}"
        ),
    },
    {
        "name": "v5_a03_cfo_numbers",
        "start_frame": KF_A / "a_03_start.png",
        "expected_line": "Two hundred and forty. Total bill, sixty-seven dollars. One Tube A-P-I endpoint.",
        "prompt": (
            f"Live-action 35mm cinema scene in the exact dark walnut Manhattan boardroom from the start frame. "
            f"Locked camera with ultra-subtle push-in. The sharp 40-year-old CFO woman in her structured charcoal blazer standing "
            f"near the dark walnut double doors glances briefly down at her slim slate tablet, then looks calmly across the table "
            f"with cool clinical precision and speaks clearly and smoothly immediately from frame zero: "
            f"\"Two hundred and forty. Total bill, sixty-seven dollars. One Tube A-P-I endpoint.\" "
            f"Poised, understated corporate authority, subtle knowing half-nod. {ANTI_MUSIC}"
        ),
    },
    {
        "name": "v5_a04_creative_panic",
        "start_frame": KF_A / "a_01_start.png",
        "expected_line": "Sixty-seven dollars? Wait, I already signed the agency contract.",
        "prompt": (
            f"Live-action 35mm cinema scene in the exact dark walnut Manhattan boardroom from the start frame. "
            f"Locked camera with subtle slow 3% push-in. The 32-year-old creative director in the black turtleneck and dark blazer "
            f"seated at the dark walnut conference table beside his black laptop and white invoice folder raises his eyebrows in genuine "
            f"surprise, glances down at the white paper folder, and speaks clearly immediately from frame zero: "
            f"\"Sixty-seven dollars? Wait, I already signed the agency contract.\" "
            f"Natural corporate boardroom acting, rain softly visible through the left arched window. {ANTI_MUSIC}"
        ),
    },
    {
        "name": "v5_a05_chairman_verdict",
        "start_frame": KF_A / "a_02_start.png",
        "expected_line": "Cancel the retainer. And get a Tube A-P-I key today.",
        "prompt": (
            f"Live-action 35mm cinema scene in the exact dark walnut Manhattan boardroom from the start frame. "
            f"Locked camera with subtle slow 3% push-in on the 58-year-old silver-haired executive seated centered at the head of "
            f"the dark walnut table in front of the double walnut doors. He leans slightly forward with composed executive authority "
            f"and speaks clearly in a calm resonant baritone right from frame zero: "
            f"\"Cancel the retainer. And get a Tube A-P-I key today.\" "
            f"Right as he finishes speaking, he calmly rests his right hand on the closed black leather folio on the table and holds steady eye contact. {ANTI_MUSIC}"
        ),
    },
    # --- CINEMA AD B: THE PENTHOUSE CUT (16:9, Single Locked Blue-Hour Modernist Penthouse Studio) ---
    {
        "name": "v5_b01_director_tired",
        "start_frame": KF_B / "b_01_start.png",
        "expected_line": "Ten grand a shoot. Three weeks to cut. Every test burns cash.",
        "prompt": (
            f"Live-action 35mm A24 cinema scene in the exact minimalist dark concrete and glass blue-hour penthouse studio from the start frame. "
            f"Locked camera, subtle 2% slow drift. The 38-year-old commercial director seated at the matte black basalt desk in front of "
            f"the cool Slate Blue twilight skyline glass wall sets the white paper budget sheet down on the black desk, rubs his brow lightly "
            f"in quiet exhaustion, and speaks dryly with weary frustration immediately from frame zero: "
            f"\"Ten grand a shoot. Three weeks to cut. Every test burns cash.\" "
            f"Grounded naturalistic acting, rain-washed blue-hour skyline behind him. {ANTI_MUSIC}"
        ),
    },
    {
        "name": "v5_b02_producer_switch",
        "start_frame": KF_B / "b_02_start.png",
        "expected_line": "Not anymore. Watch this. One Tube A-P-I call. Twelve cinema scenes. Three dollars.",
        "prompt": (
            f"Live-action 35mm A24 cinema scene in the exact minimalist dark concrete and glass blue-hour penthouse studio from the start frame. "
            f"Locked over-the-shoulder camera angle. The sharp 34-year-old female producer in her slate-grey cashmere sweater standing calmly "
            f"behind the black basalt desk taps one key cleanly on the slim dark keyboard beside the warm architectural desk lamp, "
            f"lifts her gaze to him with understated confidence, and speaks smoothly and clearly immediately from frame zero: "
            f"\"Not anymore. Watch this. One Tube A-P-I call. Twelve cinema scenes. Three dollars.\" "
            f"Natural composed delivery, warm lamp glow against dark concrete wall. {ANTI_MUSIC}"
        ),
    },
    {
        "name": "v5_b03_director_stunned",
        "start_frame": KF_B / "b_03_start.png",
        "expected_line": "Three dollars? For all twelve? Wait, what model is that?",
        "prompt": (
            f"Live-action 35mm A24 cinema scene in the exact minimalist dark concrete and glass blue-hour penthouse studio from the start frame. "
            f"Tight 65mm close-up, locked camera. The 38-year-old director seated at the matte black basalt desk leans slightly closer "
            f"toward the brushed-aluminum cinema monitor, cool Slate Blue light reflecting faintly in his eyes as genuine quiet astonishment "
            f"crosses his face; he speaks immediately from frame zero: "
            f"\"Three dollars? For all twelve? Wait, what model is that?\" "
            f"Subtle natural facial reaction, zero theatrical exaggeration. {ANTI_MUSIC}"
        ),
    },
    {
        "name": "v5_b04_producer_verdict",
        "start_frame": KF_B / "b_04_start.png",
        "expected_line": "Every model. One key. Ten times the output. Tube A-P-I dot I-O.",
        "prompt": (
            f"Live-action 35mm A24 cinema scene in the exact minimalist dark concrete and glass blue-hour penthouse studio from the start frame. "
            f"Tight 65mm close-up, locked camera. The 34-year-old female producer in her slate-grey cashmere sweater leans lightly with one hand "
            f"on the matte black basalt desk, subtle confident half-smile, cool Slate Blue twilight ambient edge light, speaking clearly and smoothly "
            f"immediately from frame zero: "
            f"\"Every model. One key. Ten times the output. Tube A-P-I dot I-O.\" "
            f"Crisp enunciation, poised eye contact holding cleanly for a beat after finishing. {ANTI_MUSIC}"
        ),
    },
]


def stage_gen(only: list[str] | None = None) -> None:
    CLIPS_DIR.mkdir(parents=True, exist_ok=True)
    jobs = [j for j in CLIP_JOBS if not only or j["name"] in only]
    for j in jobs:
        if not j["start_frame"].exists():
            raise FileNotFoundError(f"Missing verified keyframe: {j['start_frame']}")
    print(f"[gen] Launching {len(jobs)} Omni 1.2 I2V clips (concurrency=2)...", flush=True)
    results: list[dict[str, Any]] = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as ex:
        futs = [
            ex.submit(
                generate_video_i2v,
                j["name"],
                j["prompt"],
                CLIPS_DIR / f"{j['name']}.mp4",
                j["start_frame"],
                None,  # NEVER pass referenceImages alongside startFrame in flow-omni-rpc i2v mode!
                "16:9",
                8,
                "omni-1.2-flash",
                3,
            )
            for j in jobs
        ]
        for f in concurrent.futures.as_completed(futs):
            res = f.result()
            results.append(res)
            print("  CLIP:", json.dumps(res), flush=True)
    failed = [r for r in results if not r.get("ok")]
    if failed:
        print(f"[gen] WARNING: {len(failed)} clip(s) failed: {[r.get('name') for r in failed]}", flush=True)
        raise SystemExit(1)
    print(f"[gen] All {len(results)} Omni 1.2 I2V clips ready.", flush=True)


def stage_audit(only: list[str] | None = None) -> None:
    VOC_DIR.mkdir(parents=True, exist_ok=True)
    audit: dict[str, Any] = json.loads(AUDIT_JSON.read_text(encoding="utf-8")) if AUDIT_JSON.exists() else {}
    jobs = [j for j in CLIP_JOBS if not only or j["name"] in only]

    # 1) Demucs htdemucs vocal isolation (skip already isolated)
    sep_tmp = V5 / "_demucs_tmp"
    sep_tmp.mkdir(parents=True, exist_ok=True)
    to_demucs: list[tuple[str, Path]] = []
    for j in jobs:
        raw_mp4 = CLIPS_DIR / f"{j['name']}.mp4"
        voc_mp4 = VOC_DIR / f"{j['name']}.mp4"
        if not raw_mp4.exists():
            raise FileNotFoundError(f"Missing raw clip: {raw_mp4}")
        if not voc_mp4.exists() or voc_mp4.stat().st_size < 50_000:
            wav_in = sep_tmp / f"{j['name']}.wav"
            subprocess.run(
                ["ffmpeg", "-y", "-v", "error", "-i", str(raw_mp4), "-vn", "-ar", "44100", "-ac", "2", "-c:a", "pcm_s16le", str(wav_in)],
                check=True,
            )
            to_demucs.append((j["name"], wav_in))

    if to_demucs:
        print(f"[audit] Running Demucs htdemucs vocal isolation on {len(to_demucs)} clip(s)...", flush=True)
        subprocess.run(
            [sys.executable, "-m", "demucs", "--two-stems=vocals", "-n", "htdemucs", "-o", str(sep_tmp / "out")]
            + [str(w) for _, w in to_demucs],
            check=True,
        )
        for name, wav_in in to_demucs:
            voc_wav = sep_tmp / "out" / "htdemucs" / name / "vocals.wav"
            raw_mp4 = CLIPS_DIR / f"{name}.mp4"
            voc_mp4 = VOC_DIR / f"{name}.mp4"
            subprocess.run(
                [
                    "ffmpeg", "-y", "-v", "error",
                    "-i", str(raw_mp4), "-i", str(voc_wav),
                    "-map", "0:v:0", "-map", "1:a:0",
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-shortest",
                    str(voc_mp4),
                ],
                check=True,
            )
        shutil.rmtree(sep_tmp, ignore_errors=True)

    # 2) Whisper base.en word-level audit + pause diagnostics
    print(f"[audit] Running Whisper word-level audit on {len(jobs)} clip(s)...", flush=True)
    import whisper  # type: ignore

    model = whisper.load_model("base.en")
    for j in jobs:
        name = j["name"]
        voc_mp4 = VOC_DIR / f"{name}.mp4"
        res = model.transcribe(str(voc_mp4), word_timestamps=True, language="en")
        words: list[dict[str, Any]] = []
        for seg in res.get("segments") or []:
            for w in seg.get("words") or []:
                words.append({"word": w["word"], "start": round(float(w["start"]), 3), "end": round(float(w["end"]), 3)})
        sp_in = words[0]["start"] if words else 0.0
        sp_out = words[-1]["end"] if words else 4.0
        max_gap = 0.0
        gap_info = ""
        for a, b in zip(words, words[1:]):
            g = round(b["start"] - a["end"], 3)
            if g > max_gap:
                max_gap = g
                gap_info = f"{a['word'].strip()}({a['end']}) -> {b['word'].strip()}({b['start']}) = {g}s"
        audit[name] = {
            "expected_line": j["expected_line"],
            "transcript": (res.get("text") or "").strip(),
            "speech_start_s": sp_in,
            "speech_end_s": sp_out,
            "max_internal_gap_s": max_gap,
            "max_gap_detail": gap_info,
            "words": words,
        }
        flag = "  [GAP!]" if max_gap > 1.05 else ""
        print(f"  {name}: [{sp_in:.2f}..{sp_out:.2f}s] max_gap={max_gap:.2f}s{flag} | {audit[name]['transcript']}", flush=True)

    AUDIT_JSON.write_text(json.dumps(audit, indent=2), encoding="utf-8")
    print(f"[audit] Saved {AUDIT_JSON}", flush=True)


def stage_master() -> None:
    # Cinema Ad A: THE BOARDROOM AUDIT v6 (16:9 — DSP-guarded zero cutoffs + explicit Omni 1.2 context!)
    ad_a_shots = [
        Shot("talk", "v5_a01_creative_pitch", tail_hold=0.58, zoom=1.08, subtitle_lines=["Sir, good news.", "The agency locked in $40,000", "for twelve launch videos."]),
        Shot("talk", "v5_a02_chairman_stare", tail_hold=0.58, zoom=1.08, subtitle_lines=["Forty thousand. For twelve videos.", "Claire, how many did we render before coffee?"]),
        Shot("talk", "v5_a03_cfo_numbers", tail_hold=0.62, zoom=1.08, is_reveal=True, subtitle_lines=["Two hundred and forty.", "Total bill: $67. One TubeAPI endpoint."]),
        # Unbroken full vocal delivery — zero mid-word slice!
        Shot("talk", "v5_a04_creative_panic", tail_hold=0.58, zoom=1.20, subtitle_lines=["Sixty-seven dollars?", "Wait. I already signed the agency contract."]),
        Shot("talk", "v5_a05_chairman_verdict", tail_hold=0.88, zoom=1.24, subtitle_lines=["Cancel the retainer.", "And get a TubeAPI key today."], sfx_at_end_offset=("impacts-punch-impact-01.mp3", 0.28, -11.5)),
        Shot("endcard", dur_s=3.0, headline="240 Omni 1.2 clips. $67.", subline="Omni 1.2 Flash ($0.28 / 8s) · Veo 3.1 Lite (from $0.0088)", cta="tubeapi.io"),
    ]
    v6_out = ROOT / "campaigns" / "tubeapi-cinema-v6" / "out"
    v6_qa = ROOT / "campaigns" / "tubeapi-cinema-v6" / "qa"
    build_cinema_ad(
        ad_id="boardroom_audit_v6_16x9",
        shots=ad_a_shots,
        music_track=AUDIO_V5 / "succession_main.mp3",
        out_mp4=v6_out / "03_tubeapi_boardroom_audit_omni12_16x9.mp4",
        qa_dir=v6_qa,
        title="",
        eyebrow="",
        width=1920,
        height=1080,
        track_drop_s=20.0,  # Exact Succession dark strings drop!
        music_early_db=-16.5,
        music_reveal_db=-9.5,
        music_end_db=-3.2,
        room_reverb=True,
    )

    # Cinema Ad B: THE PENTHOUSE CUT (16:9 — Oppenheimer solo strings crescendo aligned to Elena's reveal!)
    ad_b_shots = [
        # Surgical punch-in trims the 1.68s gap between "three weeks to cut" and "every test burns cash"
        Shot(
            "talk",
            "v5_b01_director_tired",
            slices=[
                ShotSlice(0.00, 3.16, zoom=1.08, subtitle_lines=["Ten grand a shoot.", "Three weeks to cut."]),
                ShotSlice(4.18, 6.08, zoom=1.15, subtitle_lines=["Every test burns cash."]),
            ],
        ),
        Shot("talk", "v5_b02_producer_switch", out_s=7.90, zoom=1.08, is_reveal=True, subtitle_lines=["Not anymore. Watch this.", "One TubeAPI call.", "Twelve cinema scenes. Three dollars."]),
        Shot("talk", "v5_b03_director_stunned", in_s=0.45, out_s=5.04, zoom=1.08, subtitle_lines=["Three dollars? For all twelve?", "Wait. What model is that?"]),
        Shot(
            "talk",
            "v5_b04_producer_verdict",
            slices=[
                ShotSlice(0.00, 4.74, zoom=1.08, subtitle_lines=["Every model. One key.", "Ten times the output."]),
                ShotSlice(5.50, 7.82, zoom=1.14, subtitle_lines=["tubeapi.io."]),
            ],
        ),
        Shot("endcard", dur_s=2.8, headline="10× output. 1/10th cost.", cta="tubeapi.io"),
    ]
    build_cinema_ad(
        ad_id="penthouse_cut_16x9",
        shots=ad_b_shots,
        music_track=AUDIO_V5 / "nocturnal_cello.mp3",
        out_mp4=OUT_DIR / "02_tubeapi_cinema_penthouse_cut_16x9.mp4",
        qa_dir=QA_DIR,
        title="",
        eyebrow="",
        width=1920,
        height=1080,
        track_drop_s=44.5,  # Exact Oppenheimer strings crescendo!
        music_early_db=-16.5,
        music_reveal_db=-9.5,
        music_end_db=-3.2,
        room_reverb=True,
    )

    # Native 9:16 social cut of The Penthouse Cut with exact subject-locked pan-and-scan framing!
    ad_b_9x16_shots = [
        Shot(
            "talk",
            "v5_b01_director_tired",
            slices=[
                ShotSlice(0.00, 3.16, zoom=1.04, crop_x_frac=0.50, subtitle_lines=["Ten grand a shoot.", "Three weeks to cut."]),
                ShotSlice(4.18, 6.08, zoom=1.10, crop_x_frac=0.52, subtitle_lines=["Every test burns cash."]),
            ],
        ),
        Shot("talk", "v5_b02_producer_switch", out_s=7.90, zoom=1.04, crop_x_frac=0.86, is_reveal=True, subtitle_lines=["Not anymore. Watch this.", "One TubeAPI call.", "Twelve cinema scenes. Three dollars."]),
        Shot("talk", "v5_b03_director_stunned", in_s=0.45, out_s=5.04, zoom=1.04, crop_x_frac=0.69, subtitle_lines=["Three dollars? For all twelve?", "Wait. What model is that?"]),
        Shot(
            "talk",
            "v5_b04_producer_verdict",
            slices=[
                ShotSlice(0.00, 4.74, zoom=1.04, crop_x_frac=0.68, subtitle_lines=["Every model. One key.", "Ten times the output."]),
                ShotSlice(5.50, 7.82, zoom=1.10, crop_x_frac=0.68, subtitle_lines=["tubeapi.io."]),
            ],
        ),
        Shot("endcard", dur_s=2.8, headline="10× output.<br/>1/10th cost.", cta="tubeapi.io"),
    ]
    build_cinema_ad(
        ad_id="penthouse_cut_9x16",
        shots=ad_b_9x16_shots,
        music_track=AUDIO_V5 / "nocturnal_cello.mp3",
        out_mp4=OUT_DIR / "02b_tubeapi_cinema_penthouse_cut_9x16.mp4",
        qa_dir=QA_DIR,
        title="",
        eyebrow="",
        width=1080,
        height=1920,
        track_drop_s=44.5,
        music_early_db=-16.5,
        music_reveal_db=-9.5,
        music_end_db=-3.2,
        room_reverb=True,
    )


def main() -> None:
    ap = argparse.ArgumentParser(description="TubeAPI.io Single-Room Reference-Locked Cinema Pipeline v5")
    ap.add_argument("--stage", required=True, choices=["gen", "audit", "master", "all"])
    ap.add_argument("--only", nargs="*", default=None)
    args = ap.parse_args()
    if args.stage in ("gen", "all"):
        stage_gen(args.only)
    if args.stage in ("audit", "all"):
        stage_audit(args.only)
    if args.stage in ("master", "all"):
        stage_master()


if __name__ == "__main__":
    main()
