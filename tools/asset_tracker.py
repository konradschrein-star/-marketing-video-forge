"""Asset Usage Tracker (`tools/asset_tracker.py`) -> `assets/asset_usage_ledger.json`.

Marks every hero visual, 3D layer set, voice clip, song stem, and music track that has already been used.
Policy (KONRAD_TASTE_RULES §53):
- Assets CAN be reused in deliberate series / seas-of-content or as recurring music beds when explicitly marked.
- A central/hero visual or signature audio piece MUST be flagged `USED_CENTRAL` so agents never lazily recycle
  the exact same centerpiece (e.g. Normandy WWII layers, whale/rover/astronaut, song01_chorus_20s, v01_whisper)
  across unrelated brand launches.

Usage:
  python tools/asset_tracker.py status
  python tools/asset_tracker.py mark <asset_id> --path <rel_path> --role central --campaign <slug> --note "..."
  python tools/asset_tracker.py check <asset_id> --role central [--allow-series-reuse]
"""
from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parent.parent
LEDGER_PATH = REPO_ROOT / "assets" / "asset_usage_ledger.json"

DEFAULT_SEED_ASSETS: list[dict[str, Any]] = [
    {
        "asset_id": "normandy_ww2_4layers_rgba",
        "paths": [
            "campaigns/nb3-studio-launch/layers_ww2",
            "campaigns/nb3-studio-launch/nb3_assets",
        ],
        "kind": "3d_layer_set",
        "role": "central",
        "status": "USED_CENTRAL_OVERUSED",
        "usage_count": 4,
        "used_in": ["nb3-studio-launch", "tubeapi-all-models-edits", "gen14-x-6pack (deleted)", "gen14-multiplatform (deleted)"],
        "reuse_policy": "do_not_reuse_as_hero",
        "note": "WWII Normandy soldier/Spitfires/beach/sky 4-layer RGBA set. Already heavily used across multiple videos; do NOT reuse as a central hero again. Generate a brand-new subject.",
    },
    {
        "asset_id": "nb3_museum_rome_noir_worlds",
        "paths": ["campaigns/nb3-studio-launch"],
        "kind": "3d_layer_set",
        "role": "central",
        "status": "USED_CENTRAL",
        "usage_count": 1,
        "used_in": ["nb3-studio-launch"],
        "reuse_policy": "series_or_sea_of_content_only",
        "note": "Museum gallery / Ancient Rome / 1970s Noir bridge 2.5D parallax worlds.",
    },
    {
        "asset_id": "song01_skyline_glow_4stems",
        "paths": ["campaigns/tubeapi-song-gen/audio/chorus_stems/htdemucs/song01_chorus_20s"],
        "kind": "song_stems",
        "role": "central",
        "status": "USED_CENTRAL_OVERUSED",
        "usage_count": 4,
        "used_in": ["tubeapi-song-gen", "tubeapi-all-models-edits", "gen14-x-6pack (deleted)", "gen14-multiplatform (deleted)"],
        "reuse_policy": "do_not_reuse_as_hero",
        "note": "Pop-rock chorus ('Watch the skylight glow'). Already overused across multiple demos; generate a fresh track (e.g. modern instrumental / hip-hop / electronic) for any new song demo.",
    },
    {
        "asset_id": "voice_v01_whisper_v02_laugh_v03_doc_v04_hook",
        "paths": ["campaigns/tubeapi-voice-free/voices"],
        "kind": "voice_demo_clips",
        "role": "central",
        "status": "USED_CENTRAL_OVERUSED",
        "usage_count": 3,
        "used_in": ["tubeapi-voice-free", "gen14-x-6pack (deleted)", "gen14-multiplatform (deleted)"],
        "reuse_policy": "do_not_reuse_as_hero",
        "note": "'Listen to how close this sounds' / 'Yeah that's AI' / 'In the winter of 1998' / 'Need a 5-second YouTube hook'. Already overused; generate fresh voice takes for new ads.",
    },
    {
        "asset_id": "seedance_whale_volcano_rover_astronaut_clips",
        "paths": ["campaigns/tubeapi-seedance-launch"],
        "kind": "video_broll_pool",
        "role": "central",
        "status": "USED_CENTRAL_OVERUSED",
        "usage_count": 3,
        "used_in": ["tubeapi-seedance-launch", "gen14-x-6pack (deleted)", "gen14-multiplatform (deleted)"],
        "reuse_policy": "series_or_sea_of_content_only",
        "note": "Blue whale, Icelandic waterfall/volcano, desert rover, floating astronaut visor. Already used across Seedance launch + deleted Gen 14/15; do NOT recycle as main hero visuals.",
    },
    {
        "asset_id": "qwen_architect_machine_intelligence_clips",
        "paths": ["campaigns/tubeapi-obliterated-qwen"],
        "kind": "video_broll_pool",
        "role": "central",
        "status": "USED_CENTRAL",
        "usage_count": 1,
        "used_in": ["tubeapi-obliterated-qwen"],
        "reuse_policy": "series_or_sea_of_content_only",
        "note": "22 real-time anti-censorship / switches / vault / machine-intelligence clips.",
    },
    {
        "asset_id": "ps2_drama_still_love_you_slowed",
        "paths": ["assets/music/ps2_drama_still_love_you_slowed.wav"],
        "kind": "music_bed",
        "role": "music_bed",
        "status": "USED_SERIES_SIGNATURE",
        "usage_count": 4,
        "used_in": ["ps2-yacht-dmca-heist", "tubeapi-seedance-launch", "tubeapi-all-models-edits", "ps2-billionaire-dramas"],
        "reuse_policy": "reusable_for_ps2_series",
        "note": "Konrad-approved recurring signature underscore for PlayStation 2 drama series.",
    },
    {
        "asset_id": "s3lf_d3struct1on_instrumental",
        "paths": ["assets/music/s3lf_d3struct1on_instrumental.wav"],
        "kind": "music_bed",
        "role": "music_bed",
        "status": "USED_CENTRAL",
        "usage_count": 1,
        "used_in": ["qwen-35b-colab"],
        "reuse_policy": "series_or_sea_of_content_only",
        "note": "180 BPM hard-edit track used on Qwen4-35B Colab edit.",
    },
    {
        "asset_id": "seedance_sleek_minimal_108bpm",
        "paths": ["assets/music/seedance_sleek_minimal_108bpm.wav"],
        "kind": "music_bed",
        "role": "music_bed",
        "status": "USED_OVERUSED_LOUNGE",
        "usage_count": 5,
        "used_in": ["tubeapi-seedance-launch", "gen14-x-6pack (deleted)", "gen14-multiplatform (deleted)"],
        "reuse_policy": "avoid_generic_lounge",
        "note": "Mid-tempo minimal synth loop with vocal chop at 0:01 & quiet tail; overused and called out as generic lounge music. Use fresh launch music instead.",
    },
    {
        "asset_id": "sleek_modern_apple_pulse_104bpm",
        "paths": ["assets/music/sleek_modern_apple_pulse_104bpm.wav"],
        "kind": "music_bed",
        "role": "music_bed",
        "status": "USED_SUPPORTING",
        "usage_count": 2,
        "used_in": ["nb3-studio-launch", "gen15 (deleted)"],
        "reuse_policy": "series_or_sea_of_content_only",
        "note": "Clean 104 BPM glass pulse bed. Already used; source fresh launch music for new flagship campaigns.",
    },
]


def load_ledger() -> dict[str, Any]:
    if LEDGER_PATH.exists():
        return json.loads(LEDGER_PATH.read_text(encoding="utf-8"))
    return {
        "version": "1.0",
        "description": "Tracks used hero visuals, 3D layers, voices, stems, and music beds so central pieces are never lazily repeated across standalone launches (reusable only for deliberate series / seas of content).",
        "updated_at": datetime.now(timezone.utc).isoformat(),
        "assets": DEFAULT_SEED_ASSETS,
    }


def save_ledger(data: dict[str, Any]) -> None:
    data["updated_at"] = datetime.now(timezone.utc).isoformat()
    LEDGER_PATH.parent.mkdir(parents=True, exist_ok=True)
    LEDGER_PATH.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")


def cmd_init() -> None:
    data = load_ledger()
    existing_ids = {a["asset_id"] for a in data["assets"]}
    for item in DEFAULT_SEED_ASSETS:
        if item["asset_id"] not in existing_ids:
            data["assets"].append(item)
    save_ledger(data)
    print(f"Saved {len(data['assets'])} tracked assets -> {LEDGER_PATH}")


def cmd_status() -> None:
    data = load_ledger()
    print(f"Asset Usage Ledger ({len(data['assets'])} tracked items) — {LEDGER_PATH}\n")
    for a in data["assets"]:
        print(f"  [{a['status']:22s}] x{a['usage_count']}  {a['asset_id']}  (policy: {a['reuse_policy']})")
        print(f"      used_in: {', '.join(a['used_in'])}")
        if a.get("note"):
            print(f"      note:    {a['note']}")


def cmd_mark(args: argparse.Namespace) -> None:
    data = load_ledger()
    found = next((a for a in data["assets"] if a["asset_id"] == args.asset_id), None)
    if found is None:
        status = "USED_CENTRAL" if args.role == "central" else ("USED_SUPPORTING" if args.role == "supporting" else "USED_MUSIC_BED")
        policy = "series_or_sea_of_content_only" if args.role == "central" else "reusable_with_variety"
        found = {
            "asset_id": args.asset_id,
            "paths": [args.path] if args.path else [],
            "kind": args.kind,
            "role": args.role,
            "status": status,
            "usage_count": 0,
            "used_in": [],
            "reuse_policy": policy,
            "note": args.note or "",
        }
        data["assets"].append(found)
    if args.path and args.path not in found["paths"]:
        found["paths"].append(args.path)
    if args.campaign not in found["used_in"]:
        found["used_in"].append(args.campaign)
    found["usage_count"] = max(found["usage_count"] + 1, len(found["used_in"]))
    if found["role"] == "central" and found["usage_count"] >= 2:
        found["status"] = "USED_CENTRAL_OVERUSED"
        found["reuse_policy"] = "do_not_reuse_as_hero"
    if args.note:
        found["note"] = args.note
    save_ledger(data)
    print(f"MARKED {found['asset_id']} -> {found['status']} (x{found['usage_count']}, campaigns={found['used_in']})")


def cmd_check(args: argparse.Namespace) -> None:
    data = load_ledger()
    found = next((a for a in data["assets"] if a["asset_id"] == args.asset_id), None)
    if found is None:
        print(f"OK (FRESH / UNUSED): {args.asset_id}")
        return
    if args.role == "central" and found["status"].startswith("USED_CENTRAL") and not args.allow_series_reuse:
        print(f"BLOCKED [{found['status']}]: '{args.asset_id}' was already used {found['usage_count']}x in {found['used_in']}.")
        print(f"Policy: {found['reuse_policy']} — {found.get('note', '')}")
        print("Generate a fresh asset for a new central hero, or pass --allow-series-reuse ONLY for an explicit series / sea-of-content batch.")
        sys.exit(2)
    print(f"ALLOWED [{found['status']}]: {args.asset_id} (x{found['usage_count']}, policy={found['reuse_policy']})")


def main() -> None:
    ap = argparse.ArgumentParser(description="Track used hero & supporting media assets so central pieces are never lazily repeated.")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("init", help="Seed/update assets/asset_usage_ledger.json with known used assets")
    sub.add_parser("status", help="Print all marked assets and their usage counts")
    pm = sub.add_parser("mark", help="Mark an asset as used in a campaign")
    pm.add_argument("asset_id")
    pm.add_argument("--path", default="")
    pm.add_argument("--kind", default="media")
    pm.add_argument("--role", choices=("central", "supporting", "music_bed"), default="central")
    pm.add_argument("--campaign", required=True)
    pm.add_argument("--note", default="")
    pc = sub.add_parser("check", help="Check whether an asset is fresh or already used as a central hero")
    pc.add_argument("asset_id")
    pc.add_argument("--role", choices=("central", "supporting", "music_bed"), default="central")
    pc.add_argument("--allow-series-reuse", action="store_true")
    args = ap.parse_args()
    if args.cmd == "init":
        cmd_init()
    elif args.cmd == "status":
        cmd_status()
    elif args.cmd == "mark":
        cmd_mark(args)
    elif args.cmd == "check":
        cmd_check(args)


if __name__ == "__main__":
    main()
