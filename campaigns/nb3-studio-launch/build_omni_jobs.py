"""Register persistent custom Omni 1.2 Flash voices for @Sam, @Maya, and @Arthur,
and build all 8 Omni cinema jobs (6 for Video 2 Edit-Suite Drama + 2 for Video 3 Museum Gallery).
"""
from __future__ import annotations

import base64
import json
import shutil
import subprocess
from pathlib import Path
from typing import Any

VPS_HOST = "65.108.6.149"
BASE = Path(r"C:\Projekte\marketing-video-forge\campaigns\nb3-studio-launch")
PORTRAITS = BASE / "portraits"
BRAIN = Path(r"C:\Users\konra\.gemini\antigravity-cli\brain\0a4d3e88-b5d0-4fe4-af6c-150032dc5bb3")

SRC_SAM = BRAIN / "sam_editor_jpg_1796847549647.jpg"
SRC_MAYA = BRAIN / "maya_producer_jpg_1796847581325.jpg"
SRC_ARTHUR = BRAIN / "arthur_curator_jpg_1796847558836.jpg"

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
hdrs = {"Authorization": f"Bearer {tok}", "Content-Type": "application/json", "User-Agent": "TubeAPI-NB3-Cast/1.0"}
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
        with urllib.request.urlopen(req, timeout=45) as r:
            obj = json.loads(r.read().decode())
            vid = obj.get("id") or (obj.get("data") or {}).get("id")
            out[s["key"]] = vid
    except Exception as e:
        out[s["key"]] = s["fallback"]
        sys.stderr.write(f"MINT_WARN {s['key']}: {e}\n")
sys.stdout.write(json.dumps(out))
"""


def mint_voices() -> dict[str, str]:
    specs = [
        {
            "key": "Sam",
            "fallback": "puck",
            "body": {
                "base_voice_id": "puck",
                "name": "Sam NB3 Editor",
                "description": "Tired 30-year-old European male video editor speaking naturally at 3 AM with subtle dry frustration and authentic conversational pacing",
            },
        },
        {
            "key": "Maya",
            "fallback": "kore",
            "body": {
                "base_voice_id": "kore",
                "name": "Maya NB3 Producer",
                "description": "Calm, sharp 28-year-old European female documentary producer with dry understated confidence and smooth clear natural delivery",
            },
        },
        {
            "key": "Arthur",
            "fallback": "charon",
            "body": {
                "base_voice_id": "charon",
                "name": "Arthur Gallery Curator",
                "description": "Refined 54-year-old British art museum curator with calm stoic baritone authority, deadpan elegance, and crystal-clear articulation",
            },
        },
    ]
    py_b64 = base64.b64encode(REMOTE_MINT_VOICES.encode()).decode()
    res = subprocess.run(
        ["ssh", "-o", "BatchMode=yes", f"root@{VPS_HOST}",
         f"python3 -c \"import base64; exec(base64.b64decode('{py_b64}').decode())\""],
        input=json.dumps(specs).encode(),
        capture_output=True,
        timeout=180,
        check=True,
    )
    return json.loads(res.stdout.decode())


STUDIO_CINEMA = (
    "RAW UNCAPTIONED 35MM CINEMA FILM FOOTAGE — ABSOLUTELY NO SUBTITLES, NO CAPTIONS, NO TEXT OVERLAYS ANYWHERE ON SCREEN. "
    "Ultra-photorealistic ARRI Alexa Mini LF 50mm f/1.4 cinema lens, Kodak Vision3 500T natural film grain, warm late-night "
    "tungsten desk lamp lighting in a walnut acoustic-slat post-production editing suite, authentic human skin texture, "
    "subtle natural handheld breath, zero AI gloss, zero neon, zero watermark, no logos."
)

GALLERY_CINEMA = (
    "RAW UNCAPTIONED 35MM CINEMA FILM FOOTAGE — ABSOLUTELY NO SUBTITLES, NO CAPTIONS, NO TEXT OVERLAYS ANYWHERE ON SCREEN. "
    "Ultra-photorealistic ARRI Alexa Mini LF 50mm cinema lens, Kodak Vision3 250D natural film grain, quiet sunlit "
    "minimalist European architectural art gallery with pale travertine limestone walls and natural museum skylight, "
    "symmetrical Wes Anderson / A24 poise, authentic skin texture, zero AI gloss, zero watermark, no logos."
)

AUDIO_DLG = (
    "Audio design: crisp natural lip-synced English voice acting and faint quiet natural room tone ONLY. "
    "Strictly NO background music, NO musical score, NO soundtrack."
)


def main() -> None:
    PORTRAITS.mkdir(parents=True, exist_ok=True)
    dst_sam = PORTRAITS / "sam_editor.jpg"
    dst_maya = PORTRAITS / "maya_producer.jpg"
    dst_arthur = PORTRAITS / "arthur_curator.jpg"
    shutil.copy2(SRC_SAM, dst_sam)
    shutil.copy2(SRC_MAYA, dst_maya)
    shutil.copy2(SRC_ARTHUR, dst_arthur)

    vids = mint_voices()
    print("MINTED VOICES:", vids)

    v_sam = [{"tag": "Sam", "voiceId": vids["Sam"]}]
    v_maya = [{"tag": "Maya", "voiceId": vids["Maya"]}]
    v_arthur = [{"tag": "Arthur", "voiceId": vids["Arthur"]}]

    jobs: list[dict[str, Any]] = [
        # ---- VIDEO 2: 3 AM EDIT-SUITE DRAMA (6 Spoken Shots) ----
        {
            "name": "d01_sam_3am",
            "aspect_ratio": "16:9",
            "duration": 8,
            "model": "omni-1.2-flash",
            "speaker": "Sam",
            "line": "Maya, it's three in the morning. I've spent six hours cutting soldiers out in Photoshop just to get four parallax layers.",
            "reference_images": [str(dst_sam)],
            "voices": v_sam,
            "prompt": (
                f"Continuous unbroken 50mm cinema medium close-up, no scene cuts. {STUDIO_CINEMA} "
                "@Sam sits exhausted at the dark late-night editing desk beside his dark ceramic mug and aluminum keyboard, "
                "looking off-camera right toward Maya with genuine 3 AM fatigue and exasperation. @Sam begins speaking "
                "immediately at frame zero in one tired, natural conversational breath with ZERO pauses: "
                "\"Maya, it's three in the morning. I've spent six hours cutting soldiers out in Photoshop just to get four parallax layers.\" "
                f"Right as he finishes, he exhales softly and rubs the bridge of his nose in fatigue. {AUDIO_DLG}"
            ),
        },
        {
            "name": "d02_maya_switched",
            "aspect_ratio": "16:9",
            "duration": 8,
            "model": "omni-1.2-flash",
            "speaker": "Maya",
            "line": "You're still masking stills by hand? We switched the whole history channel to NB 3 Studio on Tuesday.",
            "reference_images": [str(dst_maya)],
            "voices": v_maya,
            "prompt": (
                f"Continuous unbroken 50mm cinema reverse-angle medium close-up, no scene cuts. {STUDIO_CINEMA} "
                "@Maya leans comfortably against the walnut editing counter holding her matte off-white ceramic coffee mug, "
                "looking off-camera left toward Sam with calm, amused disbelief. @Maya begins speaking immediately at frame zero "
                "in a relaxed, sharp, matter-of-fact tone with ZERO pauses: "
                "\"You're still masking stills by hand? We switched the whole history channel to NB 3 Studio on Tuesday.\" "
                f"Right as she finishes, she takes a calm small sip from her coffee mug. {AUDIO_DLG}"
            ),
        },
        {
            "name": "d03_sam_skeptic",
            "aspect_ratio": "16:9",
            "duration": 8,
            "model": "omni-1.2-flash",
            "speaker": "Sam",
            "line": "Come on. Image generators hand you one flat JPEG. The second you zoom in on YouTube it looks like a cheap slideshow.",
            "reference_images": [str(dst_sam)],
            "voices": v_sam,
            "prompt": (
                f"Continuous unbroken 50mm cinema medium close-up, no scene cuts. {STUDIO_CINEMA} "
                "@Sam sits at the dark late-night editing desk looking off-camera right at Maya with skeptical eyebrows raised, "
                "gesturing lightly with one hand as he pushes back. @Sam begins speaking immediately at frame zero in one brisk, "
                "skeptical conversational breath with ZERO pauses: "
                "\"Come on. Image generators hand you one flat JPEG. The second you zoom in on YouTube it looks like a cheap slideshow.\" "
                f"Right as he finishes, he shakes his head slightly waiting for her answer. {AUDIO_DLG}"
            ),
        },
        {
            "name": "d04_maya_layers",
            "aspect_ratio": "16:9",
            "duration": 8,
            "model": "omni-1.2-flash",
            "speaker": "Maya",
            "line": "Not anymore. Native 4K, fourteen ratios, edit with fourteen references, and one click splits it into four transparent PNG layers.",
            "reference_images": [str(dst_maya)],
            "voices": v_maya,
            "prompt": (
                f"Continuous unbroken 50mm cinema reverse-angle medium close-up, no scene cuts. {STUDIO_CINEMA} "
                "@Maya stands relaxed in the walnut-slat studio holding her warm mug in one hand and ticking points lightly "
                "with her other hand as she looks off-camera left toward Sam. @Maya begins speaking immediately at frame zero "
                "in a crisp, calm, confident tone with ZERO pauses: "
                "\"Not anymore. Native 4K, fourteen ratios, edit with fourteen references, and one click splits it into four transparent PNG layers.\" "
                f"Right as she finishes, she nods calmly toward the studio monitor beside Sam. {AUDIO_DLG}"
            ),
        },
        {
            "name": "d05_sam_floored",
            "aspect_ratio": "16:9",
            "duration": 8,
            "model": "omni-1.2-flash",
            "speaker": "Sam",
            "line": "Wait. Those edges are already cut out? How much are we burning per episode?",
            "reference_images": [str(dst_sam)],
            "voices": v_sam,
            "prompt": (
                f"Continuous unbroken 50mm cinema medium close-up, no scene cuts. {STUDIO_CINEMA} "
                "@Sam leans toward the dark monitor edge on the left with wide-eyed genuine surprise, then turns his gaze "
                "off-camera right to Maya completely stunned. @Sam begins speaking immediately at frame zero in a quiet, "
                "genuinely impressed tone with ZERO pauses: "
                "\"Wait. Those edges are already cut out? How much are we burning per episode?\" "
                f"Right as he finishes, he stares across the desk waiting for the price. {AUDIO_DLG}"
            ),
        },
        {
            "name": "d06_maya_closer",
            "aspect_ratio": "16:9",
            "duration": 8,
            "model": "omni-1.2-flash",
            "speaker": "Maya",
            "line": "Three tenths of a cent an image on TubeAPI. Go home, Sam. The Normandy intro is already rendered.",
            "reference_images": [str(dst_maya)],
            "voices": v_maya,
            "prompt": (
                f"Continuous unbroken 50mm cinema reverse-angle medium close-up, no scene cuts. {STUDIO_CINEMA} "
                "@Maya holds her matte off-white coffee mug with a dry, knowing, effortless half-smile looking off-camera left "
                "at Sam. @Maya begins speaking immediately at frame zero in a calm, deadpan, warm closing tone with ZERO pauses: "
                "\"Three tenths of a cent an image on TubeAPI. Go home, Sam. The Normandy intro is already rendered.\" "
                f"Right as she finishes, she raises her coffee mug slightly in a relaxed dry salute. {AUDIO_DLG}"
            ),
        },
        # ---- VIDEO 3: ART GALLERY CURATOR ORIGINAL (2 Iconic Live-Action Bookends) ----
        {
            "name": "m01_arthur_opener",
            "aspect_ratio": "16:9",
            "duration": 8,
            "model": "omni-1.2-flash",
            "speaker": "Arthur",
            "line": "Every image generator on the internet hands you a flat wall. One sheet of pixels. Dead on arrival.",
            "reference_images": [str(dst_arthur)],
            "voices": v_arthur,
            "prompt": (
                f"Continuous unbroken symmetrical 50mm cinema medium close-up, no scene cuts. {GALLERY_CINEMA} "
                "@Arthur stands perfectly poised and dead-center inside the quiet sunlit travertine European art gallery "
                "with the out-of-focus framed painting behind his shoulder, gazing calmly straight into the lens with refined "
                "deadpan British gravitas. @Arthur begins speaking immediately at frame zero in a smooth, measured, stoic voice "
                "with ZERO pauses: "
                "\"Every image generator on the internet hands you a flat wall. One sheet of pixels. Dead on arrival.\" "
                f"Right as he finishes, he lifts one eyebrow slightly in quiet understated disdain. {AUDIO_DLG}"
            ),
        },
        {
            "name": "m02_arthur_closer",
            "aspect_ratio": "16:9",
            "duration": 8,
            "model": "omni-1.2-flash",
            "speaker": "Arthur",
            "line": "Flat images belong in a museum. Not on your timeline. NB 3 Studio, live on TubeAPI.",
            "reference_images": [str(dst_arthur)],
            "voices": v_arthur,
            "prompt": (
                f"Continuous unbroken symmetrical 50mm cinema medium close-up, no scene cuts. {GALLERY_CINEMA} "
                "@Arthur stands poised and dead-center inside the quiet sunlit travertine art gallery, adjusting the bridge "
                "of his tortoiseshell glasses once with refined understatement as he looks straight into the lens. @Arthur begins "
                "speaking immediately at frame zero in a dry, deadpan, authoritative British voice with ZERO pauses: "
                "\"Flat images belong in a museum. Not on your timeline. NB 3 Studio, live on TubeAPI.\" "
                f"Right as he finishes, he gives a barely perceptible dry knowing nod. {AUDIO_DLG}"
            ),
        },
    ]

    jobs_path = BASE / "omni_jobs.json"
    jobs_path.write_text(json.dumps(jobs, indent=2), encoding="utf-8")
    print(f"Wrote {len(jobs)} Omni jobs -> {jobs_path}")


if __name__ == "__main__":
    main()
