"""Live Native Gemini Creative-Director QC Critic (`tools/gemini_video_qc.py`) via TubeAPI `POST /v1/video-qc/chats`.

Uses Konrad's live `qc-deep` multimodal Gemini reviewer with `ingest_quality="high"` and `auto_detect_cuts=True`,
sending ruthless, anti-sycophancy, iconic-taste-calibrated prompts tailored by format (`hard_edit`, `launch_video`,
`ps2_comedy`) so every ad is judged not as "passes a generic checklist" but as whether it actually stops a jaded
founder mid-scroll on X/TikTok, feels 1-of-1 creative and iconic, has zero repeated B-roll, zero clipped/rushed word
endings, seamless diegetic storytelling, verified pricing consistency, and real viral shareability.

Usage:
  python tools/gemini_video_qc.py path/to/video.mp4 --type hard_edit --brief "Seedance launch..."
"""
from __future__ import annotations

import argparse
import base64
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any

VPS_HOST = os.environ.get("TUBEAPI_QC_SSH_HOST", "").strip()

FORMAT_RUBRICS: dict[str, str] = {
    "hard_edit": (
        "FORMAT: High-impact 60fps beat-locked launch hard edit for X/Twitter.\n"
        "What makes a 9-10/10 iconic hard edit (NOT generic montage slop):\n"
        "- PROPAGANDA CLARITY (INSTANT 0.5s COMPREHENSION): An edit works like visual propaganda — viewers MUST feel the exact product message effortlessly without decoding cryptic arthouse metaphors or asking 'who is this random superhero/trenchcoat man and what does he have to do with this AI product?!' INSTANT CRITICAL FAIL (<= 4.5/10) if random unrelated protagonists or disconnected stock clips replace intuitive product propaganda!\n"
        "- TRUE CLICK-TRACK BEAT LOCK (ZERO OFF-BEAT PULSING OR MISSED BEATS): Every audible kick/snare beat must feel alive (clip cut OR crisp on-beat temporal step-cut forward inside the clip). INSTANT CRITICAL FAIL (<= 4.5/10) if screen pulses/flashes fire when NO drum hits (phantom half-beat pulses!) OR if visual pulses/cuts miss the audible beat!\n"
        "- NATURAL REAL-TIME MOTION + SURGICAL SPEED RAMPS (ZERO ROBOTIC RUBBER-BANDING OR SLOW-MO DRAG): B-roll should feel snappy and real-time unless ONE specific hero impact earns slow-mo. Flag robotic blanket speed-ramp curves applied mindlessly to every clip OR sluggish slow-mo endings as CRITICAL!\n"
        "- ZERO AWKWARD DEAD-SILENCE ENDINGS & ZERO SYNTHETIC HUMS: INSTANT CRITICAL FAIL if the closing 1-2.5s drops into weird awkward dead silence OR plays an ugly low synthetic 45-60 Hz hum. Music must drive cleanly through the CTA and resolve naturally!\n"
        "- 1-3 GIANT WORDS MAX PER CUT & PLAIN HUMAN COPY: Use 'VIDEO ANALYSIS' (NEVER opaque jargon 'VIDEO QC'!). Zero spec walls, zero contradictory hooks, zero purple boilerplate, zero trailing heading dots.\n"
        "- 1 CUT = 1 UNIQUE SHOT: Zero repeated B-roll clips anywhere. Clean mastered audio (no noisy SFX over vocals)."
    ),
    "launch_video": (
        "FORMAT: Clean, persuasive flagship product launch film for X/Twitter & landing page.\n"
        "What makes a 9-10/10 iconic launch film (Stripe / Linear / Apple caliber — NOT forgettable SaaS template slop):\n"
        "- Frame 0 opens with immediate visual awe (no blank grid or sluggish intro).\n"
        "- Dead-simple, non-nerdy storytelling: a smart non-engineer grasps the exact offer, price gap, and why it matters in 3 seconds.\n"
        "- ZERO repeated B-roll shots across hero, feature previews, and closer.\n"
        "- Restrained architectural taste (no traffic-light red/green charts, no purple neon gradients, strong typography & breathing room).\n"
        "- Natural, confident human voiceover with NO awkward robotic gasps, weird pitch-shifts, or clipped/rushed post-sentence cuts (<0.30s pause).\n"
        "- Music stays smoothly and steadily tucked under voice (~19-20 dB down) across short inter-sentence pauses (ZERO aggressive sidechain pumping or loud volume surges between lines!) and swells smoothly ONLY during sustained non-dialogue windows or the closing end card.\n"
        "- Sharp, emotionally compelling ending teaser that makes viewers want to apply immediately before the next drop."
    ),
    "x_native_proof": (
        "FORMAT: High-prestige X/Twitter native product-proof launch video (15-25s, Linear / Stripe / Krea / Groq / Cursor caliber).\n"
        "You are judging ACTUAL MARKETING EFFECTIVENESS, BRAND POSITIONING, AND CUSTOMER CONVERSION — NOT merely technical cleanliness!\n"
        "A video with spotless 60fps motion and clean audio MUST STILL SCORE <= 4.5 / 10 IF IT FEELS LIKE GENERIC AI HYPE SLOP!\n"
        "MANDATORY CONVERSION & PRESTIGE CRITERIA:\n"
        "- ZERO HYPE-BRO / CRYPTO-PROMO VIBES (HARD CAP <= 4.5/10): Instant fail if it relies on exploding padlocks, golden lightning, spinning turbines, obsidian monoliths, CapCut pop-song gym edits, or vague abstract B-roll instead of concrete product proof.\n"
        "- FRAME-0 CONCRETE PRODUCT PROOF (HARD CAP <= 5.5/10 IF MISSING): Within the first 1.5 seconds on muted X autoplay, a smart developer, founder, or creator must SEE real tangible product proof (real side-by-side model output vs refusal, real 3D RGBA layer split, real isolated audio stems with live waveforms, real voice acting tags + $0 cost contrast, real code/price compression, or real timestamped video-bug detection).\n"
        "- BRAND PRESTIGE (LINEAR / APPLE / KREA STANDARD): Clean monochrome neutral ground (#FCFCFC or #08090A), razor-sharp typography, generous whitespace, hairline borders, zero purple/indigo boilerplate, zero garbled AI text, zero cringe commercial slogans.\n"
        "- BOOKMARK & SIGNUP TRIGGER: Answer brutally — would a skeptical founder on X actually stop scrolling, bookmark this, and visit tubeapi.io, OR would publishing this cheapen the brand?\n"
        "- AUDIO & VISUAL CRAFT: Clean non-fatiguing sound design or real isolated product audio (voices/stems), zero awkward dead silence, zero frozen stalls, zero text-to-UI overlaps."
    ),
    "vertical_proof": (
        "FORMAT: High-prestige 9:16 VERTICAL (1080x1920) TikTok / Instagram Reels / YouTube Shorts product-proof video (12-18s, Linear / Krea / Groq caliber).\n"
        "IMPORTANT: This asset is intentionally 9:16 vertical for mobile feeds with top (~190px) and bottom (~320px) safe-zone clearance for platform overlays (Following/For You tabs, caption, username, sound ticker). Do NOT penalize it for being 9:16 vertical or leaving platform safe-zone margins!\n"
        "MANDATORY CONVERSION & PRESTIGE CRITERIA:\n"
        "- ZERO HYPE-BRO / CRYPTO-PROMO VIBES (HARD CAP <= 4.5/10): Concrete product proof only.\n"
        "- FRAME-0 MOBILE PRODUCT PROOF (HARD CAP <= 5.5/10 IF MISSING): Instant thumb-stopping live visual proof inside 0.8s on a smartphone screen (refusal vs streaming code, 3D RGBA layer split, live voice acting with karaoke pills, or live 4-stem DAW soloing).\n"
        "- PHONE LEGIBILITY & SAFE ZONES: Large, sharp mobile typography, zero stretched/distorted fonts, zero overlap with platform chrome, monochrome neutral ground (#FCFCFC or #08090A), zero purple boilerplate.\n"
        "- AUDIO & LOOP CRAFT: Crisp real isolated product audio or tasteful minimal underscore + UI foley, zero abrupt mid-decay cutoffs, tight pacing built for replays."
    ),
    "linkedin_proof": (
        "FORMAT: High-prestige 1:1 SQUARE (1080x1080) LinkedIn B2B CTO / Engineering Lead / Agency Creative Director product-proof video (14-18s, Stripe / Linear / Vercel caliber).\n"
        "IMPORTANT: This asset is intentionally 1:1 square for LinkedIn desktop & mobile feeds.\n"
        "MANDATORY CONVERSION & PRESTIGE CRITERIA:\n"
        "- ZERO HYPE-BRO SLOP (HARD CAP <= 4.5/10): Executive clarity and concrete technical proof only.\n"
        "- FRAME-0 PRODUCT PROOF: Immediately shows unified production APIs, live endpoints, real outputs (video, 4K RGBA layers, real voice/stem audio, or automated 8.4s video QA catching real defects), and verified B2B economics (-25% enterprise Seedance, $0.00 unlimited voices, 99.7% uptime).\n"
        "- EXECUTIVE BRAND PRESTIGE: Clean monochrome neutral ground (#08090A or #FCFCFC), crisp tabular metrics, zero garbled text, smooth transitions, zero abrupt audio drops."
    ),
    "ps2_comedy": (
        "FORMAT: Stylized early-2000s PlayStation 2 / retro console cutscene narrative comedy commercial.\n"
        "What makes a 9-10/10 iconic PS2 ad (bookmark-and-DM-a-friend viral — NOT repetitive cringe AI skit):\n"
        "- STORY PROGRESSION & CRYSTAL-CLEAR PRODUCT COMPREHENSION: Must feel like an actual escalating 3-beat comedic story with rapid back-and-forth character ping-pong and a sharp reversal twist (NOT 4 isolated solo monologues). Ask brutally: Would a total stranger who has NEVER heard of this product immediately understand what it does, why they need it, and laugh?\n"
        "- GENUINE ORIGINALITY & CHARACTER CHARISMA: Fresh unexpected setting, vivid distinct cast personalities, actual comedic timing and punchline twist (zero tired penthouse-desk mafia boss cliché or stiff corporate office actors).\n"
        "- 100% DIEGETIC WORLD IMMERSION: Any numbers/prices/proof live PHYSICALLY inside the world (e.g. a wall chalkboard pointed at by a character, CRT screen, receipt) — NEVER smash-cut into a sterile flat dark-mode HTML bar-chart slide mid-story.\n"
        "- NATURAL ACTING RHYTHM & SEAMLESS AMBIENCE CROSSFADES: Every spoken word finishes cleanly with a natural reaction/foley beat, WITHOUT stacking sluggish 0.8s+ blank AI gaps before the next actor responds. Background rain/room ambience MUST crossfade smoothly across cuts (ZERO silence audio dropouts where ambient sound suddenly stops and restarts between shots!). Flag ANY cut within <0.25s of a spoken syllable, ANY sluggish stalled acting gap, OR ANY inter-clip ambience dropout as CRITICAL.\n"
        "- RAW EXPRESSIVE ACTING, ALIVE NON-SPEAKERS, MULTI-ANGLE CINEMATOGRAPHY & ZERO LIP-SYNC BLEED: Authentic expressive gesticulation from the speaker AND natural living silent movement from non-speakers & background (blinking, glancing, eating popcorn, shifting posture — NEVER frozen like a static JPEG photograph!). Cinematic multi-angle coverage (shot/reverse-shot/OTS/close-ups/inserts keeping 100% room & cast consistency — NEVER a boring 50-second single static webcam angle!). INSTANT CRITICAL FAIL (<= 4.5/10) if: (1) noisy mechanical/projector clicking overshadows dialogue, (2) a NON-SPEAKING character moves their mouth while another talks, (3) non-speaking characters or hands look frozen stiff like a static still image, (4) a background character vanishes/reappears inconsistently, OR (5) the entire film sits on one static unchanging camera perspective!\n"
        "- CHALKBOARD / PROP LEGIBILITY & SUBTITLES: Zero typos, warped digits, garbled chalk text, or yellow/trailing-dot subtitles. Pure white thick-outlined crisp captions only."
    ),
}

BASE_DIRECTOR_PROMPT = """You are a strict, objective executive creative director (Wieden+Kennedy / Ramp / A24 standard) AND a skeptical X/Twitter founder who scrolls past 99% of AI marketing videos in under 0.8 seconds.
Audit BOTH the actual video stream AND the actual audio stream frame-by-frame across the ENTIRE timeline.

{format_rubric}

CAMPAIGN BRIEF & GROUND-TRUTH FACTS (verify every spoken/written number against this!):
{brief}

EXPLICIT EMOTIONAL & CREATIVE GOAL (judge ruthlessly whether this video ACTUALLY achieves this feeling — does it have genuine LIFE, EMOTION, and IMPACT, or does it feel lifeless, off-beat, slow, random, or low-effort?):
{goal}

ANTI-SYCOPHANCY SCORING SCALE (strictly NO grade inflation — technical polish WITHOUT real marketing value is MAX 4.5/10!):
- 1-4: Hurts the brand or unshippable (crypto-promo explosions, generic AI B-roll without real product proof, CapCut gym-edit vibe for a dev API, forced multi-format comedy skit that feels AI-written, broken audio, garbled AI text, or boring ad energy).
- 5-6: Technically clean but forgettable — gets 15 likes on X and 0 signups.
- 7: Credible and solid, shows the product clearly, minor pacing/contrast/copy polish needed.
- 8: High-prestige, genuinely impressive on X — makes the brand look elite, earns real bookmarks and clicks.
- 9-10: Iconic Linear / Krea / Groq / Ramp caliber — stops cold scrollers in 0.5s, sparks 'holy shit I need this', drives real customers.

Do NOT flatter effort. Actively hunt for:
1. Exact second a viewer would get bored, cringe, feel "this is generic AI marketing", or scroll away.
2. ANY repeated/recycled B-roll clip or nearly identical shot (give exact MM:SS.s timestamps).
3. ANY clipped word, truncated final consonant, odd mispronunciation, awkward gasp, or cut happening too soon (<0.25s) with no natural breathing pause after a sentence ends (give exact MM:SS.s timestamps).
4. ANY jarring world break (like an HTML slide cut into a story ad) or warped/misspelled text/digits on props or graphics.
5. ANY pricing/claim contradiction between voiceover, captions, chalkboard/charts, and the campaign brief above.
6. Music-vs-voice collisions, AGGRESSIVE SIDECHAIN PUMPING where background music noticeably spikes/surges louder during brief 0.3-1.5s pauses or breaths between spoken sentences, INTER-CLIP AUDIO/AMBIENCE DROPOUTS where background rain or room tone abruptly drops to silence between cuts or shifts loudness jarringly between shots (flag exact MM:SS.s timestamps as CRITICAL!), harsh transitions, sluggish awkward acting pauses, music sounding annoying/too loud, or off-beat cuts.
7. Originality verdict: honestly answer "Does this feel iconic and one-of-one, or generic?" and if below 8.5, state the EXACT highest-leverage creative change to make it iconic.

Keep your answer crisp, structured, and highly specific with exact MM:SS.s timestamps, per-axis scores (1-10) for:
- brand_prestige_and_positioning
- concrete_product_proof
- x_native_virality_and_conversion
- scroll_stop_hook
- craft_and_audio_polish
- editorial_rhythm_and_pauses
- world_immersion
- voice_acting_and_audio_mix
- copy_clarity_and_zero_slop
- visual_polish_and_legibility
- pricing_accuracy
- ending_teaser_and_shareability
Then output OVERALL: X.X/10 and VERDICT: PASS or REVISE, followed by numbered CRITICAL_FIXES (if any) and OPTIONAL_POLISH."""

REMOTE_CHAT_PY = r"""
import base64, glob, json, sys, time, urllib.error, urllib.request

def get_tok():
    for pat in ["/etc/veoforge/*.env", "/opt/veoforge-gateway/.env"]:
        for p in sorted(glob.glob(pat)):
            if "b2b" in p:
                continue
            for ln in open(p, encoding="utf-8", errors="ignore"):
                for k in ("VEOFLOW_API_TOKEN=", "MASTER_BEARER_TOKEN="):
                    if k in ln and not ln.strip().startswith("#"):
                        v = ln.split(k, 1)[1].strip().strip('"').strip("'")
                        if v:
                            return v
    return ""

def get_gw():
    for port in (5954, 5952):
        try:
            with urllib.request.urlopen(f"http://127.0.0.1:{port}/ready", timeout=2) as r:
                if r.status == 200:
                    return f"http://127.0.0.1:{port}"
        except Exception:
            pass
    return "http://127.0.0.1:5954"

req_in = json.loads(sys.stdin.buffer.read().decode("utf-8"))
video_bytes = base64.b64decode(req_in["video_b64"])
fname = req_in.get("filename", "qc_target.mp4")
tok, gw = get_tok(), get_gw()
hdrs = {"Authorization": f"Bearer {tok}", "Content-Type": "application/json", "User-Agent": "TubeAPI-Forge-DirectorQC/3.0"}

# 1. Presigned upload
pr = urllib.request.Request(
    f"{gw}/v1/storage/presigned-put",
    data=json.dumps({"filename": fname, "mime_type": "video/mp4", "content_type": "video/mp4", "size_bytes": len(video_bytes)}).encode(),
    headers=hdrs,
    method="POST",
)
try:
    with urllib.request.urlopen(pr, timeout=30) as resp:
        up = json.loads(resp.read().decode())
except urllib.error.HTTPError as e:
    raise RuntimeError(f"PRESIGN HTTP {e.code} on {gw}: {e.read().decode('utf-8','replace')[:400]}")

upload_id = up.get("upload_id") or up.get("id")
put_url = up.get("upload_url") or up.get("url")
if put_url.startswith("/"):
    put_url = gw + put_url
put_hdrs = {"Content-Type": "video/mp4"}
if "/v1/storage/upload/" in put_url:
    put_hdrs["Authorization"] = f"Bearer {tok}"
with urllib.request.urlopen(urllib.request.Request(put_url, data=video_bytes, headers=put_hdrs, method="PUT"), timeout=90) as presp:
    presp.read()

# 2. Submit ruthless native Gemini review via POST /v1/video-qc/chats
body = {
    "prompt": req_in["prompt"][:3980],
    "attachments": [{"upload_id": upload_id, "label": fname}],
    "model": req_in.get("model", "qc-deep"),
    "ingest_quality": req_in.get("ingest_quality", "high"),
    "auto_detect_cuts": True,
    "language": "en",
    "wait_seconds": 75,
}
res = None
for _attempt in range(6):
    qr = urllib.request.Request(f"{gw}/v1/video-qc/chats", data=json.dumps(body).encode(), headers=hdrs, method="POST")
    try:
        with urllib.request.urlopen(qr, timeout=110) as qresp:
            res = json.loads(qresp.read().decode())
        break
    except urllib.error.HTTPError as e:
        err_body = e.read().decode("utf-8", "replace")
        if e.code in (429, 502, 503, 504) and _attempt < 5:
            wait_s = min(35, 10 + _attempt * 6)
            sys.stderr.write(f"[DIRECTOR_QC] HTTP {e.code} busy (attempt {_attempt + 1}/6); retrying in {wait_s}s...\n")
            sys.stderr.flush()
            time.sleep(wait_s)
            continue
        raise RuntimeError(f"HTTP {e.code} from /v1/video-qc/chats: {err_body[:600]}")
if res is None:
    raise RuntimeError("Exhausted retries posting to /v1/video-qc/chats")

poll_url = res.get("poll_url")
chat_id = res.get("chat_id") or res.get("id")
turn_id = res.get("turn_id") or ((res.get("turn") or {}).get("id"))
st = str(res.get("status") or res.get("state") or ((res.get("turn") or {}).get("status")) or "").lower()

if st in ("queued", "running", "processing", "pending", "accepted") or (poll_url and not res.get("answer") and not res.get("reply") and not res.get("text")):
    url = poll_url or (f"/v1/video-qc/chats/{chat_id}/turns/{turn_id}" if (chat_id and turn_id) else f"/v1/video-qc/chats/{chat_id}")
    if url.startswith("/"):
        url = gw + url
    for _ in range(50):
        time.sleep(3)
        with urllib.request.urlopen(urllib.request.Request(url, headers=hdrs), timeout=30) as gr:
            res = json.loads(gr.read().decode())
        st = str(res.get("status") or res.get("state") or ((res.get("turn") or {}).get("status")) or "").lower()
        if st in ("completed", "succeeded", "done", "failed", "error"):
            break

print(json.dumps(res))
"""


def build_proxy_mp4(src: Path, dst: Path, fps: int = 30) -> None:
    # Preserve exact source aspect ratio (16:9 -> 1280x720, 9:16 -> 720x1280, 1:1 -> 720x720) — NEVER squash vertical/square videos!
    vf = (
        f"scale='if(gt(iw,ih),min(1280,iw),if(lt(iw,ih),min(720,iw),min(720,iw)))':"
        f"'if(gt(iw,ih),-2,if(lt(iw,ih),-2,min(720,ih)))':flags=lanczos,setsar=1,fps={fps}"
    )
    subprocess.run(
        [
            "ffmpeg", "-y", "-v", "error", "-i", str(src),
            "-vf", vf,
            "-c:v", "libx264", "-crf", "21", "-preset", "fast", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "160k", "-ac", "2", "-ar", "48000",
            "-movflags", "+faststart", str(dst),
        ],
        check=True,
    )


def extract_review_text(data: dict[str, Any]) -> str:
    for k in ("answer", "reply", "text", "content", "output_text", "message"):
        v = data.get(k)
        if isinstance(v, str) and v.strip():
            return v.strip()
    turn = data.get("turn")
    if isinstance(turn, dict):
        for k in ("answer", "reply", "text", "content", "assistant_text", "response_text"):
            v = turn.get(k)
            if isinstance(v, str) and v.strip():
                return v.strip()
        am = turn.get("assistant_message")
        if isinstance(am, dict) and isinstance(am.get("content"), str):
            return am["content"].strip()
    msg_lists = []
    if isinstance(data.get("messages"), list):
        msg_lists.append(data["messages"])
    chat_obj = data.get("chat")
    if isinstance(chat_obj, dict) and isinstance(chat_obj.get("messages"), list):
        msg_lists.append(chat_obj["messages"])
    for msgs in msg_lists:
        for m in reversed(msgs):
            if isinstance(m, dict) and m.get("role") == "assistant":
                txt = m.get("text") or m.get("content")
                if isinstance(txt, str) and txt.strip():
                    return txt.strip()
    return json.dumps(data, indent=2)[:5000]


def run_director_qc(
    video_path: Path,
    video_type: str,
    brief: str,
    model: str = "qc-deep",
    ingest: str = "high",
    goal: str = "",
) -> dict[str, Any]:
    if not VPS_HOST:
        raise RuntimeError("Set TUBEAPI_QC_SSH_HOST env var (SSH alias or host running TubeAPI /v1/video-qc/chats).")
    rubric = FORMAT_RUBRICS.get(video_type, FORMAT_RUBRICS["launch_video"])
    goal_txt = goal.strip() or "Feel genuinely alive, emotionally captivating, razor-tight on beat, and impossible to scroll past — never lifeless, random, or like chained raw clips."
    prompt = BASE_DIRECTOR_PROMPT.format(
        format_rubric=rubric,
        brief=brief or "High-converting developer & creator launch ad.",
        goal=goal_txt,
    )
    with tempfile.TemporaryDirectory() as td:
        proxy = Path(td) / f"{video_path.stem}_720p.mp4"
        proxy_fps = 60 if video_type == "hard_edit" else 30
        build_proxy_mp4(video_path, proxy, fps=proxy_fps)
        raw_bytes = proxy.read_bytes()
    print(f"[DIRECTOR_QC] Uploading {video_path.name} ({len(raw_bytes)/1e6:.2f} MB proxy) -> /v1/video-qc/chats ({model}, {ingest})...", flush=True)
    payload = json.dumps({
        "filename": video_path.name,
        "video_b64": base64.b64encode(raw_bytes).decode("ascii"),
        "prompt": prompt,
        "model": model,
        "ingest_quality": ingest,
    }).encode("utf-8")
    b64_py = base64.b64encode(REMOTE_CHAT_PY.encode("utf-8")).decode("ascii")
    res = subprocess.run(
        ["ssh", "-o", "BatchMode=yes", "-o", "ConnectTimeout=10", VPS_HOST,
         f"python3 -c \"import base64; exec(base64.b64decode('{b64_py}').decode('utf-8'))\""],
        input=payload,
        capture_output=True,
        timeout=420,
    )
    if res.returncode != 0:
        raise RuntimeError(f"Director QC failed (rc={res.returncode}): {res.stderr.decode('utf-8','replace')[-900:]}")
    data = json.loads(res.stdout.decode("utf-8", "replace"))
    qa_dir = video_path.parent.parent / "qa"
    qa_dir.mkdir(parents=True, exist_ok=True)
    out_json = qa_dir / f"{video_path.stem}_director_qc.json"
    out_md = qa_dir / f"{video_path.stem}_director_qc.md"
    out_json.write_text(json.dumps(data, indent=2), encoding="utf-8")
    review_txt = extract_review_text(data)
    out_md.write_text(review_txt + "\n", encoding="utf-8")
    print(f"\n================ GEMINI DIRECTOR QC: {video_path.name} ================\n{review_txt}\n========================================================================\n", flush=True)
    return data


def main() -> None:
    ap = argparse.ArgumentParser(description="Ruthless viral-director native Gemini video QC via TubeAPI /v1/video-qc/chats")
    ap.add_argument("video", type=Path)
    ap.add_argument("--type", choices=("hard_edit", "launch_video", "ps2_comedy", "x_native_proof", "vertical_proof", "linkedin_proof"), default="x_native_proof")
    ap.add_argument("--brief", default="")
    ap.add_argument("--brief-file", type=Path, default=None, help="Read campaign brief UTF-8 text from file (avoids shell quote splitting)")
    ap.add_argument("--goal", default="", help="Explicit emotional/creative goal the video must achieve")
    ap.add_argument("--goal-file", type=Path, default=None, help="Read explicit creative goal UTF-8 text from file")
    ap.add_argument("--model", choices=("qc-fast", "qc-standard", "qc-deep", "qc-max"), default="qc-deep")
    ap.add_argument("--ingest", choices=("auto", "low", "medium", "high", "original"), default="high")
    args = ap.parse_args()
    brief_text = args.brief_file.read_text(encoding="utf-8").strip() if args.brief_file else args.brief
    goal_text = args.goal_file.read_text(encoding="utf-8").strip() if args.goal_file else args.goal
    run_director_qc(args.video, args.type, brief_text, args.model, args.ingest, goal=goal_text)


if __name__ == "__main__":
    main()
