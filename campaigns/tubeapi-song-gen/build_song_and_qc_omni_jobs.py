"""Mint persistent custom Omni 1.2 Flash voices for (@Theo, @Nadia) & (@Julian, @Clara),
build + lint all 12 Omni cinema drama jobs (6 Song Gen Drama + 6 Footage Analysis Drama).
"""
from __future__ import annotations

import base64
import json
import subprocess
import sys
from pathlib import Path
from typing import Any

VPS_HOST = "65.108.6.149"
SONG_BASE = Path(r"C:\Projekte\marketing-video-forge\campaigns\tubeapi-song-gen")
QC_BASE = Path(r"C:\Projekte\marketing-video-forge\campaigns\tubeapi-footage-analysis")

REMOTE_MINT_VOICES = r"""
import glob, json, sys, urllib.error, urllib.request

def get_tok():
    for pat in ["/etc/veoforge/*.env", "/opt/veoforge-gateway/.env"]:
        for p in sorted(glob.glob(pat)):
            if "b2b" in p: continue
            for ln in open(p, encoding="utf-8", errors="ignore"):
                for k in ("VEOFLOW_API_TOKEN=", "MASTER_BEARER_TOKEN="):
                    if k in ln and not ln.strip().startswith("#"):
                        v = ln.split(k, 1)[1].strip().strip('"').strip("'")
                        if v: return v
    return ""

def get_gw():
    for port in (5952, 5954):
        try:
            with urllib.request.urlopen(f"http://127.0.0.1:{port}/ready", timeout=2) as r:
                if r.status == 200: return f"http://127.0.0.1:{port}"
        except Exception: pass
    return "http://127.0.0.1:5952"

specs = json.loads(sys.stdin.buffer.read().decode("utf-8"))
tok, gw = get_tok(), get_gw()
hdrs = {"Authorization": f"Bearer {tok}", "Content-Type": "application/json", "User-Agent": "TubeAPI-Cast/1.0"}
existing = {}
try:
    with urllib.request.urlopen(urllib.request.Request(f"{gw}/v1/voices", headers=hdrs), timeout=15) as r:
        for v in (json.loads(r.read().decode()).get("data") or []):
            if v.get("name") and v.get("id"):
                existing[v["name"]] = v["id"]
except Exception:
    pass
out = {}
for s in specs:
    nm = s["body"]["name"]
    if nm in existing:
        out[s["key"]] = existing[nm]
        continue
    req = urllib.request.Request(f"{gw}/v1/voices", data=json.dumps(s["body"]).encode(), headers=hdrs, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            obj = json.loads(r.read().decode())
            out[s["key"]] = obj.get("id") or (obj.get("data") or {}).get("id")
    except Exception as e:
        out[s["key"]] = s["fallback"]
        sys.stderr.write(f"MINT_WARN {s['key']}: {e}\n")
sys.stdout.write(json.dumps(out))
"""

PODCAST_CINEMA = (
    "RAW UNCAPTIONED 35MM CINEMA FILM FOOTAGE — ABSOLUTELY NO SUBTITLES, NO CAPTIONS, NO TEXT OVERLAYS ANYWHERE ON SCREEN. "
    "Ultra-photorealistic ARRI Alexa Mini LF 50mm f/2.0 cinema lens, Kodak Vision3 250D natural film grain, bright modern daylight "
    "YouTube podcast and recording studio with vertical warm acoustic wood-and-felt wall panels, matte black broadcast microphone arm, "
    "natural daylight window lighting, authentic human skin texture, subtle natural handheld breath, zero AI gloss, zero watermark, no logos."
)

AGENCY_CINEMA = (
    "RAW UNCAPTIONED 35MM CINEMA FILM FOOTAGE — ABSOLUTELY NO SUBTITLES, NO CAPTIONS, NO TEXT OVERLAYS ANYWHERE ON SCREEN. "
    "Ultra-photorealistic ARRI Alexa Mini LF 50mm f/2.0 cinema lens, Kodak Vision3 250D natural film grain, cool overcast northern daylight "
    "in a modern architectural glass-walled European creative agency bullpen with concrete columns and pale oak conference table, "
    "authentic human skin texture, subtle natural handheld breath, zero AI gloss, zero watermark, no logos."
)

AUDIO_DLG = (
    "Audio design: crisp natural lip-synced English voice acting and faint quiet natural room tone ONLY. "
    "Strictly NO background music, NO musical score, NO soundtrack."
)


def mint_voices() -> dict[str, str]:
    specs = [
        {
            "key": "Theo",
            "fallback": "puck",
            "body": {
                "base_voice_id": "puck",
                "name": "Theo Song Creator",
                "description": "Energetic 27-year-old European male YouTube creator speaking naturally with stressed disbelief and genuine conversational cadence",
            },
        },
        {
            "key": "Nadia",
            "fallback": "kore",
            "body": {
                "base_voice_id": "kore",
                "name": "Nadia Song Director",
                "description": "Poised, sharp 31-year-old European female creative director with warm understated confidence and crystal-clear natural articulation",
            },
        },
        {
            "key": "Julian",
            "fallback": "fenrir",
            "body": {
                "base_voice_id": "fenrir",
                "name": "Julian Agency Founder",
                "description": "Sharp 33-year-old European male video agency founder speaking with urgent tense frustration and crisp executive realism",
            },
        },
        {
            "key": "Clara",
            "fallback": "aoede",
            "body": {
                "base_voice_id": "aoede",
                "name": "Clara Ops Lead",
                "description": "Composed, razor-sharp 29-year-old European female head of operations with calm dry authority and effortless clear pacing",
            },
        },
    ]
    py_b64 = base64.b64encode(REMOTE_MINT_VOICES.encode()).decode()
    res = subprocess.run(
        ["ssh", "-o", "BatchMode=yes", f"root@{VPS_HOST}",
         f"python3 -c \"import base64; exec(base64.b64decode('{py_b64}').decode())\""],
        input=json.dumps(specs).encode(),
        capture_output=True,
        timeout=240,
        check=True,
    )
    return json.loads(res.stdout.decode())


def main() -> None:
    vids = mint_voices()
    print("MINTED VOICES:", vids, flush=True)

    p_theo = str(SONG_BASE / "portraits" / "theo_creator.jpg")
    p_nadia = str(SONG_BASE / "portraits" / "nadia_director.jpg")
    p_julian = str(QC_BASE / "portraits" / "julian_agency.jpg")
    p_clara = str(QC_BASE / "portraits" / "clara_ops.jpg")

    v_theo = [{"tag": "Theo", "voiceId": vids["Theo"]}]
    v_nadia = [{"tag": "Nadia", "voiceId": vids["Nadia"]}]
    v_julian = [{"tag": "Julian", "voiceId": vids["Julian"]}]
    v_clara = [{"tag": "Clara", "voiceId": vids["Clara"]}]

    # ---- PACK A DRAMA: THE CONTENT ID DEMONETIZATION STRIKE (6 Spoken Clips) ----
    song_jobs: list[dict[str, Any]] = [
        {
            "name": "sg01_theo_strike",
            "aspect_ratio": "16:9",
            "duration": 8,
            "model": "omni-1.2-flash",
            "speaker": "Theo",
            "line": "Nadia, our two million view documentary just got demonetized. The stock library licensed a loop that triggered a copyright strike.",
            "reference_images": [p_theo],
            "voices": v_theo,
            "prompt": (
                f"Continuous unbroken 50mm cinema medium close-up, no scene cuts. {PODCAST_CINEMA} "
                "@Theo sits stressed at the daylight podcast studio desk clutching his matte black smartphone beside the broadcast microphone arm, "
                "looking off-camera right toward Nadia in genuine frustration. @Theo begins speaking immediately at frame zero in one urgent, "
                "natural conversational breath with ZERO pauses: "
                "\"Nadia, our two million view documentary just got demonetized. The stock library licensed a loop that triggered a copyright strike.\" "
                f"Right as he finishes, he sets the phone down on the oak desk and exhales in disbelief. {AUDIO_DLG}"
            ),
        },
        {
            "name": "sg02_nadia_switched",
            "aspect_ratio": "16:9",
            "duration": 8,
            "model": "omni-1.2-flash",
            "speaker": "Nadia",
            "line": "Again? I canceled our stock music license last month. Every single track in episode four was generated on TubeAPI.",
            "reference_images": [p_nadia],
            "voices": v_nadia,
            "prompt": (
                f"Continuous unbroken 50mm cinema reverse-angle medium close-up, no scene cuts. {PODCAST_CINEMA} "
                "@Nadia sits calmly across the oak desk in her cream knit sweater with studio headphones resting around her neck, "
                "looking off-camera left toward Theo with an amused, calm smirk. @Nadia begins speaking immediately at frame zero in a relaxed, "
                "confident tone with ZERO pauses: "
                "\"Again? I canceled our stock music license last month. Every single track in episode four was generated on TubeAPI.\" "
                f"Right as she finishes, she tilts her head slightly with quiet confidence. {AUDIO_DLG}"
            ),
        },
        {
            "name": "sg03_theo_skeptic",
            "aspect_ratio": "16:9",
            "duration": 8,
            "model": "omni-1.2-flash",
            "speaker": "Theo",
            "line": "Wait, like generic elevator synth loops? I need real hooks, custom lyrics for our intros, and clean instrumental beds.",
            "reference_images": [p_theo],
            "voices": v_theo,
            "prompt": (
                f"Continuous unbroken 50mm cinema medium close-up, no scene cuts. {PODCAST_CINEMA} "
                "@Theo leans slightly forward at the oak studio desk beside the microphone arm, eyebrows furrowed skeptically as he looks "
                "off-camera right at Nadia and gestures naturally with one hand. @Theo begins speaking immediately at frame zero in one brisk "
                "skeptical breath with ZERO pauses: "
                "\"Wait, like generic elevator synth loops? I need real hooks, custom lyrics for our intros, and clean instrumental beds.\" "
                f"Right as he finishes, he waits skeptically for her reply. {AUDIO_DLG}"
            ),
        },
        {
            "name": "sg04_nadia_stems",
            "aspect_ratio": "16:9",
            "duration": 8,
            "model": "omni-1.2-flash",
            "speaker": "Nadia",
            "line": "Full songs with vocals, custom lyrics, exact BPM, and four separate stems. Listen to the track I generated for Friday.",
            "reference_images": [p_nadia],
            "voices": v_nadia,
            "prompt": (
                f"Continuous unbroken 50mm cinema reverse-angle medium close-up, no scene cuts. {PODCAST_CINEMA} "
                "@Nadia sits poised at the oak studio desk with studio headphones around her neck, gesturing subtly toward the laptop edge "
                "while looking off-camera left at Theo. @Nadia begins speaking immediately at frame zero in a crisp, clear conversational cadence "
                "with ZERO pauses: "
                "\"Full songs with vocals, custom lyrics, exact BPM, and four separate stems. Listen to the track I generated for Friday.\" "
                f"Right as she finishes, she reaches down cleanly to press spacebar off-frame. {AUDIO_DLG}"
            ),
        },
        {
            "name": "sg05_theo_floored",
            "aspect_ratio": "16:9",
            "duration": 8,
            "model": "omni-1.2-flash",
            "speaker": "Theo",
            "line": "Hold on. That's an actual radio-ready hook with real vocals. And nobody can ever hit us with a claim?",
            "reference_images": [p_theo],
            "voices": v_theo,
            "prompt": (
                f"Continuous unbroken 50mm cinema medium close-up, no scene cuts. {PODCAST_CINEMA} "
                "@Theo looks down momentarily toward the desk speakers then looks back up off-camera right at Nadia with wide amazed eyes "
                "and a slow impressed nod. @Theo begins speaking immediately at frame zero in genuine stunned awe with ZERO pauses: "
                "\"Hold on. That's an actual radio-ready hook with real vocals. And nobody can ever hit us with a claim?\" "
                f"Right as he finishes, he leans back slowly, completely won over. {AUDIO_DLG}"
            ),
        },
        {
            "name": "sg06_nadia_closer",
            "aspect_ratio": "16:9",
            "duration": 8,
            "model": "omni-1.2-flash",
            "speaker": "Nadia",
            "line": "Zero copyright strikes. Same TubeAPI key as our voices and video. Put that stock library invoice in the trash, Theo.",
            "reference_images": [p_nadia],
            "voices": v_nadia,
            "prompt": (
                f"Continuous unbroken 50mm cinema reverse-angle medium close-up, no scene cuts. {PODCAST_CINEMA} "
                "@Nadia smiles warmly with sharp understated confidence, resting one hand lightly on her studio headphones while looking "
                "off-camera left at Theo. @Nadia begins speaking immediately at frame zero in one clean, dry punchline breath with ZERO pauses: "
                "\"Zero copyright strikes. Same TubeAPI key as our voices and video. Put that stock library invoice in the trash, Theo.\" "
                f"Right as she finishes, she gives a slight satisfied smirk and holds eye contact. {AUDIO_DLG}"
            ),
        },
    ]

    # ---- PACK B DRAMA: THE 50-CLIENT-VIDEO AGENCY CRISIS (6 Spoken Clips) ----
    qc_jobs: list[dict[str, Any]] = [
        {
            "name": "fa01_julian_crisis",
            "aspect_ratio": "16:9",
            "duration": 8,
            "model": "omni-1.2-flash",
            "speaker": "Julian",
            "line": "Clara, the client just paused our retainer. Two of the forty Shorts we shipped last night had garbled captions and a hand glitch.",
            "reference_images": [p_julian],
            "voices": v_julian,
            "prompt": (
                f"Continuous unbroken 50mm cinema medium close-up, no scene cuts. {AGENCY_CINEMA} "
                "@Julian sits tense leaning forward over the pale oak conference table in his dark navy knit polo, looking off-camera right "
                "toward Clara with genuine executive stress. @Julian begins speaking immediately at frame zero in one urgent, tight conversational "
                "breath with ZERO pauses: "
                "\"Clara, the client just paused our retainer. Two of the forty Shorts we shipped last night had garbled captions and a hand glitch.\" "
                f"Right as he finishes, he presses his palms briefly onto the oak table in frustration. {AUDIO_DLG}"
            ),
        },
        {
            "name": "fa02_clara_wired",
            "aspect_ratio": "16:9",
            "duration": 8,
            "model": "omni-1.2-flash",
            "speaker": "Clara",
            "line": "Nobody can watch fifty AI exports frame by frame at midnight. I wired TubeAPI Footage Analysis into our pipeline this morning.",
            "reference_images": [p_clara],
            "voices": v_clara,
            "prompt": (
                f"Continuous unbroken 50mm cinema reverse-angle medium close-up, no scene cuts. {AGENCY_CINEMA} "
                "@Clara sits composed across the pale oak conference table in her matte charcoal blazer beside her closed silver laptop, "
                "looking off-camera left toward Julian with razor-sharp calm. @Clara begins speaking immediately at frame zero in a clear, "
                "steady matter-of-fact cadence with ZERO pauses: "
                "\"Nobody can watch fifty AI exports frame by frame at midnight. I wired TubeAPI Footage Analysis into our pipeline this morning.\" "
                f"Right as she finishes, she folds her hands calmly on the desk. {AUDIO_DLG}"
            ),
        },
        {
            "name": "fa03_julian_skeptic",
            "aspect_ratio": "16:9",
            "duration": 8,
            "model": "omni-1.2-flash",
            "speaker": "Julian",
            "line": "Another generic AI summary box? I do not need a polite paragraph telling me the lighting looks nice.",
            "reference_images": [p_julian],
            "voices": v_julian,
            "prompt": (
                f"Continuous unbroken 50mm cinema medium close-up, no scene cuts. {AGENCY_CINEMA} "
                "@Julian shakes his head subtly across the pale oak table looking off-camera right at Clara with blunt executive skepticism, "
                "gesturing sharply once with his hand. @Julian begins speaking immediately at frame zero in one crisp skeptical breath with ZERO pauses: "
                "\"Another generic AI summary box? I do not need a polite paragraph telling me the lighting looks nice.\" "
                f"Right as he finishes, he narrows his eyes waiting for proof. {AUDIO_DLG}"
            ),
        },
        {
            "name": "fa04_clara_checks",
            "aspect_ratio": "16:9",
            "duration": 8,
            "model": "omni-1.2-flash",
            "speaker": "Clara",
            "line": "It scores every clip on six hard checks, pins every glitch to the exact second, and auto-rejects slop before anything ships.",
            "reference_images": [p_clara],
            "voices": v_clara,
            "prompt": (
                f"Continuous unbroken 50mm cinema reverse-angle medium close-up, no scene cuts. {AGENCY_CINEMA} "
                "@Clara leans slightly forward with quiet authority, gesturing precisely with one hand as she looks off-camera left at Julian. "
                "@Clara begins speaking immediately at frame zero in a crisp, measured voice with ZERO pauses: "
                "\"It scores every clip on six hard checks, pins every glitch to the exact second, and auto-rejects slop before anything ships.\" "
                f"Right as she finishes, she subtly opens her silver laptop lid to show him the live batch screen. {AUDIO_DLG}"
            ),
        },
        {
            "name": "fa05_julian_floored",
            "aspect_ratio": "16:9",
            "duration": 8,
            "model": "omni-1.2-flash",
            "speaker": "Julian",
            "line": "Wait, it screens fifty videos in one batch? Even lip-sync drift, bad captions, and weak three-second hooks?",
            "reference_images": [p_julian],
            "voices": v_julian,
            "prompt": (
                f"Continuous unbroken 50mm cinema medium close-up, no scene cuts. {AGENCY_CINEMA} "
                "@Julian glances down at the screen then looks sharply back up off-camera right at Clara as genuine relief and surprise break "
                "across his face. @Julian begins speaking immediately at frame zero in an impressed, urgent breath with ZERO pauses: "
                "\"Wait, it screens fifty videos in one batch? Even lip-sync drift, bad captions, and weak three-second hooks?\" "
                f"Right as he finishes, he exhales with visible relief. {AUDIO_DLG}"
            ),
        },
        {
            "name": "fa06_clara_closer",
            "aspect_ratio": "16:9",
            "duration": 8,
            "model": "omni-1.2-flash",
            "speaker": "Clara",
            "line": "Six cents a minute on Fast Screen, or included in our TubeAPI plan. And every new account gets one free review to test it.",
            "reference_images": [p_clara],
            "voices": v_clara,
            "prompt": (
                f"Continuous unbroken 50mm cinema reverse-angle medium close-up, no scene cuts. {AGENCY_CINEMA} "
                "@Clara gives a cool, composed slight smile across the pale oak conference table while looking off-camera left at Julian. "
                "@Clara begins speaking immediately at frame zero in one smooth, authoritative closing breath with ZERO pauses: "
                "\"Six cents a minute on Fast Screen, or included in our TubeAPI plan. And every new account gets one free review to test it.\" "
                f"Right as she finishes, she gently closes her silver laptop lid with calm finality. {AUDIO_DLG}"
            ),
        },
    ]

    for label, base, jobs in (("SONG_GEN", SONG_BASE, song_jobs), ("FOOTAGE_QC", QC_BASE, qc_jobs)):
        out_p = base / "omni_jobs.json"
        out_p.write_text(json.dumps(jobs, indent=2), encoding="utf-8")
        print(f"[OK] {label}: wrote {len(jobs)} jobs -> {out_p}", flush=True)


if __name__ == "__main__":
    main()
