"""Iconic Originality Engine & Pre-Flight Anti-Slop Gate for marketing-video-forge (v2.0).

Solves the 4 root causes of repetitive AI marketing videos:
  1. Cross-campaign creative memory (`creative/campaign_ledger.json`) — prevents reusing characters,
     worlds, twists, or tracks across consecutive campaigns.
  2. Combinatorial originality pitcher (`pitch`) — deals N radically distinct 1-of-1 concepts from
     `iconic_formats.json` x `originality_matrix.json` x `music_vault/catalog.json` with hard cooldowns.
  3. Pre-flight Omni prompt linter (`lint-jobs`) — blocks recycled tropes, OpSec hacker taunts,
     missing 'NO SUBTITLES' / 'NO background music' guards BEFORE spending a dime on generation.
  4. Anti-AI-copy & anti-slop linter (`lint-copy`) — blocks trailing dots/periods on display headings,
     AI marketing clichés, purple/indigo slop, yellow subtitle hexes, `force3D: false`, and `zoompan`.

CLI usage:
  python tools/creative_engine.py pitch --product "TubeAPI" --value-prop "real human uploads" --count 4 [--dmca-safe] [--seed 42]
  python tools/creative_engine.py lint-jobs campaigns/<slug>/jobs.json
  python tools/creative_engine.py lint-copy campaigns/<slug>/films/edit/index.html
  python tools/creative_engine.py audit-ledger
  python tools/creative_engine.py record --campaign <slug> --product "..." --format <id> --world <id> --character <id> --twist <id> --track <id>
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import random
import re
import sys
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parent.parent
CREATIVE_DIR = REPO_ROOT / "creative"
FORMATS_PATH = CREATIVE_DIR / "iconic_formats.json"
MATRIX_PATH = CREATIVE_DIR / "originality_matrix.json"
LEDGER_PATH = CREATIVE_DIR / "campaign_ledger.json"
MUSIC_CATALOG_PATH = REPO_ROOT / "music_vault" / "catalog.json"

# Hard-banned recycled visual tropes (Konrad Permanent Rule §10)
BANNED_PROMPT_PATTERNS: list[tuple[str, str]] = [
    (r"\bbroad[- ]shouldered\b|\bheavily muscular\b|\bslicked[- ]back dark hair\b", "Recycled muscular slate-suit founder archetype (HARD BAN)"),
    (r"\bslate[- ]blue tailored suit\b", "Recycled slate-blue tailored suit founder trope (HARD BAN)"),
    (r"\bstealth fighter jet|\bfighter jets\b", "Recycled fighter jets trope (HARD BAN)"),
    (r"\bmaybach\b|\bmotorcade under\b", "Recycled Maybach motorcade trope (HARD BAN)"),
    (r"\bpaper shredder\b|\bshredder\b", "Recycled invoice paper-shredder trope (HARD BAN)"),
    (r"\bvelvet[- ]lined.*briefcase\b|\btitanium briefcase\b", "Recycled velvet briefcase trope (HARD BAN)"),
    (r"\bhypercar drift|\bdrifting supercar\b", "Recycled hypercar drift trope (HARD BAN)"),
    (r"\bbench[- ]?press", "Recycled tailored-suit bench press trope (HARD BAN)"),
    (r"\brooftop.*placard\b|\bplacard\b", "Recycled rooftop placard trope (HARD BAN)"),
    (r"\bhoodie hacker\b|\byoung hacker in a dark\b", "Recycled hoodie-hacker trope (HARD BAN)"),
]

# Hard-banned OpSec / legal / policy claims
OPSEC_TAUNT_PATTERNS: list[tuple[str, str]] = [
    (r"\bhack my server\b|\btry to hack\b|\bhack us\b|\bsteal from (my|our) server\b", "OpSec violation: NEVER taunt hackers in public ads!"),
    (r"\bundectable\b|\bundetectable\b|\bunbannable\b|\bunhackable\b", "Absolute security/detection claim banned — show calm verifiable proof instead."),
]

# Hard-banned AI-ish corporate copywriting clichés
BANNED_AI_COPY_PATTERNS: list[tuple[str, str]] = [
    (r"\bcut out the middleman\b", "AI copywriting cliché — write blunt human speech instead (e.g. 'No middleman')"),
    (r"\binstant proof\b", "Corporate AI cliché — show concrete proof instead"),
    (r"\benterprise[- ]grade\b", "Corporate SaaS slop phrase"),
    (r"\bstrict watch[- ]only guard\b", "Jargon/corporate AI phrase — say 'No private keys on your server'"),
    (r"\bno custodial risk\b", "Robotic jargon — say 'Straight to your wallet'"),
    (r"\bgame[- ]changer\b|\brevolutioniz\w+\b|\bsupercharg\w+\b|\bunlock the power\b|\belevate your\b|\bnext[- ]generation\b|\breimagin\w+\b", "Generic AI hype slop"),
]

# Hard-banned UI/visual code regressions
BANNED_CODE_PATTERNS: list[tuple[str, str]] = [
    (r"\b(?:indigo|purple|violet|fuchsia)-\d{2,3}\b|#6366f1|#8b5cf6|#a855f7|#4f46e5|#818cf8", "Hard-banned purple/indigo/violet color detected!"),
    (r"force3D\s*:\s*false", "Rule 9 violation: `force3D: false` causes blocky Chromium integer glyph jitter!"),
    (r"\bzoompan\b", "Rule 7 violation: FFmpeg `zoompan` causes blocky jitter — use Lanczos or GPU GSAP!"),
    (r"#FFD700|#FFE600|#FFFF00", "Rule 7 violation: Yellow subtitle color banned — use pure white #FFFFFF with thick black outline!"),
]


def _load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def recent_used_sets(ledger: dict[str, Any]) -> dict[str, set[str]]:
    k = int(ledger.get("cooldown_campaigns", 4))
    recent = ledger.get("campaigns", [])[-k:]
    out: dict[str, set[str]] = {"formats": set(), "worlds": set(), "characters": set(), "twists": set(), "tracks": set()}
    for c in recent:
        for key in out:
            out[key].update(c.get(key, []))
    return out


def pick_fresh(items: list[dict[str, Any]], used: set[str], rng: random.Random, count: int) -> list[dict[str, Any]]:
    fresh = [it for it in items if it["id"] not in used and not it.get("recently_used")]
    stale = [it for it in items if it not in fresh]
    rng.shuffle(fresh)
    rng.shuffle(stale)
    pool = fresh + stale
    return pool[:count]


def pitch_concepts(
    product: str,
    value_prop: str,
    audience: str,
    count: int = 4,
    dmca_safe_only: bool = False,
    seed: int | None = None,
) -> list[dict[str, Any]]:
    formats_doc = _load_json(FORMATS_PATH)
    matrix_doc = _load_json(MATRIX_PATH)
    ledger_doc = _load_json(LEDGER_PATH)
    music_doc = _load_json(MUSIC_CATALOG_PATH) if MUSIC_CATALOG_PATH.is_file() else {"tracks": {}}

    used = recent_used_sets(ledger_doc)
    rng = random.Random(seed if seed is not None else random.SystemRandom().randint(1, 10_000_000))

    fmt_pool = [f for f in formats_doc["formats"] if (not dmca_safe_only or f.get("dmca_friendly", True))]
    chosen_fmts = pick_fresh(fmt_pool, used["formats"], rng, count)
    chosen_worlds = pick_fresh(matrix_doc["worlds"], used["worlds"], rng, count)
    chosen_chars = pick_fresh(matrix_doc["characters"], used["characters"], rng, count)
    chosen_twists = pick_fresh(matrix_doc["twists"], used["twists"], rng, count)

    tracks = list(music_doc.get("tracks", {}).values())
    if dmca_safe_only:
        tracks = [t for t in tracks if t.get("dmca_safe")]

    pitches: list[dict[str, Any]] = []
    used_tracks_here: set[str] = set()
    for i in range(len(chosen_fmts)):
        fmt = chosen_fmts[i]
        world = chosen_worlds[i % len(chosen_worlds)]
        char = chosen_chars[i % len(chosen_chars)]
        twist = chosen_twists[i % len(chosen_twists)]

        # Match best vaulted music track by vibe overlap + anti-repeat cooldown
        vibes = set(fmt.get("audio_vibes", []))
        if "dry-dialogue" in vibes and len(vibes) == 1:
            picked_track = {"id": "NONE_DRY_DIALOGUE", "title": "Pure Dry Dialogue Only (Zero Music)", "dmca_safe": True}
        else:
            scored: list[tuple[int, dict[str, Any]]] = []
            for tr in tracks:
                if tr["id"] in used_tracks_here:
                    continue
                overlap = len(vibes & set(tr.get("vibes", [])))
                fmt_bonus = 3 if fmt["id"] in tr.get("best_formats", []) else 0
                fresh_bonus = 2 if tr["id"] not in used["tracks"] else 0
                grid_bonus = 1 if tr.get("drum_grid") else 0
                scored.append((overlap * 2 + fmt_bonus + fresh_bonus + grid_bonus, tr))
            scored.sort(key=lambda x: x[0], reverse=True)
            if scored:
                top_n = scored[: min(3, len(scored))]
                picked_track = rng.choice(top_n)[1]
                used_tracks_here.add(picked_track["id"])
            else:
                picked_track = {"id": "NONE_DRY_DIALOGUE", "title": "Pure Dry Dialogue / Custom Foley", "dmca_safe": True}

        pitches.append({
            "slot": i + 1,
            "product": product,
            "value_prop": value_prop,
            "audience": audience,
            "format": {"id": fmt["id"], "name": fmt["name"], "engine": fmt["engine"]},
            "world": world,
            "character": char,
            "twist": twist,
            "music": {
                "id": picked_track["id"],
                "title": picked_track.get("title"),
                "dmca_safe": picked_track.get("dmca_safe"),
                "bpm": picked_track.get("verified_bpm") or picked_track.get("estimated_bpm"),
                "drum_grid": picked_track.get("drum_grid"),
            },
            "hook_0_2s": fmt["hook_0_2s"],
            "anti_cliche_rule": fmt["anti_cliche_rule"],
            "creative_constraints": [
                "ZERO trailing dots/periods on any display heading or title",
                "ZERO hacker taunts or absolute security claims",
                "Pure white Montserrat ExtraBold thick-outlined subtitles ONLY (never yellow)",
                "If beat-synced, lock every cut within +-10ms to isolated drums.wav grid",
            ],
        })
    return pitches


def lint_jobs_file(path: Path) -> dict[str, Any]:
    raw = json.loads(path.read_text(encoding="utf-8"))
    jobs = raw if isinstance(raw, list) else raw.get("jobs", [])
    violations: list[dict[str, Any]] = []

    for j in jobs:
        name = j.get("name", "<unnamed>")
        prompt = str(j.get("prompt", ""))
        line = str(j.get("line", ""))
        combined = f"{prompt}\n{line}"

        for pat, msg in BANNED_PROMPT_PATTERNS + OPSEC_TAUNT_PATTERNS + BANNED_AI_COPY_PATTERNS:
            if re.search(pat, combined, re.IGNORECASE):
                violations.append({"job": name, "severity": "ERROR", "rule": msg, "pattern": pat})

        if "NO SUBTITLES" not in prompt.upper() and "NO CAPTIONS" not in prompt.upper():
            violations.append({"job": name, "severity": "ERROR", "rule": "Missing explicit 'NO SUBTITLES / NO CAPTIONS' guard in Omni prompt"})
        if "NO BACKGROUND MUSIC" not in prompt.upper() and "NO SOUNDTRACK" not in prompt.upper():
            violations.append({"job": name, "severity": "ERROR", "rule": "Missing explicit 'NO background music / NO soundtrack' guard in Omni prompt"})

    return {
        "file": str(path),
        "jobs_checked": len(jobs),
        "ok": len(violations) == 0,
        "violation_count": len(violations),
        "violations": violations,
    }


def lint_copy_file(path: Path) -> dict[str, Any]:
    txt = path.read_text(encoding="utf-8", errors="replace")
    violations: list[dict[str, Any]] = []

    for pat, msg in OPSEC_TAUNT_PATTERNS + BANNED_AI_COPY_PATTERNS + BANNED_CODE_PATTERNS:
        for m in re.finditer(pat, txt, re.IGNORECASE):
            line_no = txt.count("\n", 0, m.start()) + 1
            violations.append({"line": line_no, "severity": "ERROR", "rule": msg, "match": m.group(0)})

    # Detect trailing periods on short HTML display headings (h1/h2/h3 or class="disp" / "final-brand")
    if path.suffix.lower() in (".html", ".htm"):
        heading_pat = re.compile(r'<(?:h[1-3]|div)[^>]*?(?:class="[^"]*(?:disp|final-brand|title|headline)[^"]*")?[^>]*>([^<]{2,48})</(?:h[1-3]|div)>', re.IGNORECASE)
        for m in heading_pat.finditer(txt):
            inner = m.group(1).strip()
            # Ignore URLs, version numbers, decimal figures like $0.00, or sentences > 6 words
            if inner.endswith(".") and len(inner.split()) <= 5 and not re.search(r"\.\w{2,4}$|\d\.\d$", inner):
                line_no = txt.count("\n", 0, m.start()) + 1
                violations.append({"line": line_no, "severity": "ERROR", "rule": "Trailing period/dot on display heading (Rule §10)", "match": inner})

    return {
        "file": str(path),
        "ok": len(violations) == 0,
        "violation_count": len(violations),
        "violations": violations,
    }


def record_campaign(args: argparse.Namespace) -> dict[str, Any]:
    ledger = _load_json(LEDGER_PATH)
    entry = {
        "campaign": args.campaign,
        "date": dt.date.today().isoformat(),
        "product": args.product,
        "formats": [x.strip() for x in args.format.split(",") if x.strip()],
        "worlds": [x.strip() for x in args.world.split(",") if x.strip()],
        "characters": [x.strip() for x in args.character.split(",") if x.strip()],
        "twists": [x.strip() for x in args.twist.split(",") if x.strip()],
        "tracks": [x.strip() for x in args.track.split(",") if x.strip()],
    }
    ledger["campaigns"] = [c for c in ledger.get("campaigns", []) if c.get("campaign") != args.campaign]
    ledger["campaigns"].append(entry)
    LEDGER_PATH.write_text(json.dumps(ledger, indent=2) + "\n", encoding="utf-8")
    return entry


def audit_ledger() -> dict[str, Any]:
    formats_doc = _load_json(FORMATS_PATH)
    matrix_doc = _load_json(MATRIX_PATH)
    ledger_doc = _load_json(LEDGER_PATH)
    used = recent_used_sets(ledger_doc)

    unused_formats = [f["id"] for f in formats_doc["formats"] if f["id"] not in used["formats"]]
    unused_worlds = [w["id"] for w in matrix_doc["worlds"] if w["id"] not in used["worlds"] and not w.get("recently_used")]
    unused_chars = [c["id"] for c in matrix_doc["characters"] if c["id"] not in used["characters"] and not c.get("recently_used")]
    unused_twists = [t["id"] for t in matrix_doc["twists"] if t["id"] not in used["twists"]]

    return {
        "campaigns_recorded": len(ledger_doc.get("campaigns", [])),
        "cooldown_window": ledger_doc.get("cooldown_campaigns", 4),
        "permanently_retired_tropes": len(matrix_doc.get("permanently_retired_tropes", [])),
        "fresh_formats_ready": unused_formats,
        "fresh_worlds_count": len(unused_worlds),
        "fresh_characters_count": len(unused_chars),
        "fresh_twists_count": len(unused_twists),
    }


def main() -> None:
    ap = argparse.ArgumentParser(description="Iconic Originality Engine & Anti-Slop Gate (v2.0)")
    sub = ap.add_subparsers(dest="cmd", required=True)

    p_pitch = sub.add_parser("pitch", help="Deal N orthogonal 1-of-1 iconic campaign pitches")
    p_pitch.add_argument("--product", required=True)
    p_pitch.add_argument("--value-prop", required=True)
    p_pitch.add_argument("--audience", default="founders and builders")
    p_pitch.add_argument("--count", type=int, default=4)
    p_pitch.add_argument("--dmca-safe", action="store_true")
    p_pitch.add_argument("--seed", type=int, default=None)

    p_lj = sub.add_parser("lint-jobs", help="Pre-flight anti-slop & OpSec gate for Omni jobs.json")
    p_lj.add_argument("path")

    p_lc = sub.add_parser("lint-copy", help="Pre-flight anti-slop & no-dots linter for HTML/copy/scripts")
    p_lc.add_argument("path")

    sub.add_parser("audit-ledger", help="Show creative diversity & fresh unused formats/worlds/characters")

    p_rec = sub.add_parser("record", help="Record a shipped campaign into creative/campaign_ledger.json")
    p_rec.add_argument("--campaign", required=True)
    p_rec.add_argument("--product", required=True)
    p_rec.add_argument("--format", required=True)
    p_rec.add_argument("--world", required=True)
    p_rec.add_argument("--character", required=True)
    p_rec.add_argument("--twist", required=True)
    p_rec.add_argument("--track", required=True)

    args = ap.parse_args()
    if args.cmd == "pitch":
        print(json.dumps(pitch_concepts(args.product, args.value_prop, args.audience, args.count, args.dmca_safe, args.seed), indent=2))
    elif args.cmd == "lint-jobs":
        res = lint_jobs_file(Path(args.path))
        print(json.dumps(res, indent=2))
        if not res["ok"]:
            sys.exit(1)
    elif args.cmd == "lint-copy":
        res = lint_copy_file(Path(args.path))
        print(json.dumps(res, indent=2))
        if not res["ok"]:
            sys.exit(1)
    elif args.cmd == "audit-ledger":
        print(json.dumps(audit_ledger(), indent=2))
    elif args.cmd == "record":
        print(json.dumps(record_campaign(args), indent=2))


if __name__ == "__main__":
    main()
