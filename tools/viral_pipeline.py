"""Upgrade viral_pipeline.py with Whisper sentence-synced yellow TV subtitles & --only-drama/--only-aura support."""
from __future__ import annotations

import argparse
import difflib
import json
import math
import re
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any

import cv2
import numpy as np
import soundfile as sf
import torch
import whisper
from scipy.signal import butter, sosfiltfilt

sys.path.insert(0, str(Path(__file__).resolve().parent))
import viral_master_lib as vml  # noqa: E402

SR = vml.SR
AURA_BED_RAW = Path(r"C:\Projekte\marketing-video-forge\campaigns\uploader-free-launch\viral_omni\audio\aura_ref_raw_48k.wav")
TENSION_BED = Path(r"C:\Projekte\marketing-video-forge\campaigns\tubeapi-cinema-v5\audio\nocturnal_cello.mp3")

CAMPAIGNS: dict[str, dict[str, Any]] = {
    "uploader": {
        "dir": Path(r"C:\Projekte\marketing-video-forge\campaigns\uploader-free-launch\viral_uploader"),
        "out_dir": Path(r"C:\Projekte\marketing-video-forge\campaigns\uploader-free-launch\out"),
        "theme": "tubeapi_light",
        "drama_out_name": "06_uploader_boardroom_drama_1x1.mp4",
        "aura_out_4x3": "07_uploader_god_aura_edit_4x3.mp4",
        "aura_out_9x16": "07b_uploader_god_aura_edit_9x16.mp4",
        "drama_endcard": {
            "kicker": "FREE PUBLIC DROP",
            "headline_lines": ["Zero-CDP YouTube", "Uploader."],
            "subline": "Real OS mouse & keyboard · Starts Private · 100% local",
            "cta_pill": "Want all 6 platforms + Autopilot? DM me.",
        },
        "aura_endcard": {
            "kicker": "ZERO-CDP YOUTUBE UPLOADER",
            "headline_lines": ["Free Public", "Drop."],
            "subline": "94 / 100 human motion · Zero Playwright · 100% local",
            "cta_pill": "DM me for the 6-platform fleet.",
        },
        "stamp_clip": "up09_marcus_stamp",
        "max_out_overrides": {
            "up04_tara_nocdp": 6.42,
        },
        "internal_cut_overrides": {
            "up05_marcus_clean": (3.92, 6.26),
        },
        "crop_zoom_overrides": {},
        "endcard_dur_s": 3.40,
        "display_subs": {
            "up01_elena_hook": ["Marcus! He uploaded 12 YouTube videos while we were at lunch?!"],
            "up02_cole_nap": ["Actually 14.", "I took a nap."],
            "up03_marcus_rested": ["Mm. Well rested.", "Good habits."],
            "up04_tara_nocdp": ["We checked for Selenium, Playwright, Chrome DevTools...", "NOTHING! Zero debugger ports open!"],
            "up05_marcus_clean": ["Mm. Clean Chrome. Respects his computer.", "Next."],
            "up06_elena_mouse": ["He moved the mouse like a real human...", "made a typo in the title, and hit Backspace!"],
            "up07_cole_thumbs": ["Fat thumbs.", "Happens when you upload manually."],
            "up08_tara_private": ["It even checks the video ID and starts Private!", "Score: 94 out of 100!"],
            "up09_marcus_stamp": ["Mm. Safer than our own staff.", "Verified human. Approved."],
            "up10_elena_free": ["Wait... you're dropping the entire YouTube Uploader for FREE?!"],
            "up11_marcus_twist": ["Mm. Good. I'm running 40 channels on it right now.", "DM him for the 6-platform fleet."],
        },
        "drama_tail_overrides": {
            "up01_elena_hook": 0.34,
            "up02_cole_nap": 0.48,
            "up03_marcus_rested": 0.40,
            "up04_tara_nocdp": 0.34,
            "up05_marcus_clean": 0.40,
            "up06_elena_mouse": 0.34,
            "up07_cole_thumbs": 0.45,
            "up08_tara_private": 0.38,
            "up09_marcus_stamp": 0.95,
            "up10_elena_free": 0.42,
            "up11_marcus_twist": 1.05,
        },
        "aura_sequence": [
            # Exact measured scene cut cadence of ref_A_aura_ai.mp4:
            # [2.125, 3.625, 5.750, 7.500, 8.708, 10.333, 11.417, 12.833, 14.875, 17.333, 18.600]
            ("ua01_opener", 0.000, 2.125, None),
            ("ua02_jets", 2.125, 3.625, 2.6),
            ("ua03_motorcade", 3.625, 5.750, 3.9),
            ("ua04_airport_pass", 5.750, 7.500, 2.7),
            ("ua05_hypercar_drift", 7.500, 8.708, 2.4),
            ("ua05_hypercar_drift", 8.708, 10.333, 4.7),
            ("ua06_benchpress_laptops", 10.333, 11.417, 1.8),
            ("ua06_benchpress_laptops", 11.417, 12.833, 4.9),
            ("ua07_velvet_briefcase", 12.833, 14.875, 2.4),
            ("ua08_rooftop_upload", 14.875, 17.333, 1.8),
        ],
        "aura_endcard_dur_s": 1.267,
    },
    "avatarity": {
        "dir": Path(r"C:\Projekte\marketing-video-forge\campaigns\avatarity-omni-custom-voices"),
        "out_dir": Path(r"C:\Projekte\marketing-video-forge\campaigns\avatarity-omni-custom-voices\out"),
        "theme": "avatarity_dark",
        "drama_out_name": "01_avatarity_price_shock_boardroom_1x1.mp4",
        "aura_out_4x3": "02_avatarity_fourteen_cents_aura_4x3.mp4",
        "aura_out_9x16": "02b_avatarity_fourteen_cents_aura_9x16.mp4",
        "drama_endcard": {
            "kicker": "OMNI 1.2 FLASH · 50% PRICE SLASH",
            "headline_lines": ["$0.14 / 8s Clip.", "Custom Voices Live."],
            "subline": "Persistent @Agent cast · 9 refs · Video edit from $0.06 · $0 extra",
            "cta_pill": "avatarity.dev",
        },
        "aura_endcard": {
            "kicker": "AVATARITY · OMNI 1.2 FLASH",
            "headline_lines": ["$0.14 / Clip.", "Custom Voices Free."],
            "subline": "50% off · No $200/mo lock-in · Video editing & @Agent cast live",
            "cta_pill": "avatarity.dev",
        },
        "stamp_clip": None,
        "display_subs": {
            "av01_victor_brag": ["Our AI video plan is a steal!", "$200 bucks a month, 50 cents a clip!"],
            "av02_chloe_slash": ["Avatarity just cut Omni 1.2 in half.", "$0.14 an 8-second clip. No subscription."],
            "av03_victor_cope": ["14 cents? Probably random voices every shot.", "And zero real video editing."],
            "av04_chloe_voices": ["Custom voices are live. $0 extra.", "9 reference images and video editing from $0.06."],
            "av05_don_meta": ["Wait. Listen to us.", "Same exact voice across every single scene."],
            "av06_chloe_twist": ["Yeah. This entire video was made on Avatarity", "with custom voices."],
            "av07_victor_meltdown": ["FOURTEEN CENTS?!", "Who's gonna pay my $200 subscription?!"],
            "av08_don_closer": ["Mm. Nobody.", "Switch the whole studio to avatarity.dev."],
        },
        "drama_tail_overrides": {
            "av01_victor_brag": 0.30,
            "av02_chloe_slash": 0.35,
            "av03_victor_cope": 0.34,
            "av04_chloe_voices": 0.34,
            "av05_don_meta": 0.48,
            "av06_chloe_twist": 0.52,
            "av07_victor_meltdown": 0.45,
            "av08_don_closer": 0.95,
        },
        "aura_sequence": [
            # Exact measured scene cut cadence of ref_A_aura_ai.mp4:
            # [2.125, 3.625, 5.750, 7.500, 8.708, 10.333, 11.417, 12.833, 14.875, 17.333, 18.600]
            ("ax01_opener", 0.000, 2.125, None),
            ("ax02_hollywood_jets", 2.125, 3.625, 3.2),
            ("ax03_red_carpet_coin", 3.625, 5.750, 3.1),
            ("ax06_voice_booth", 5.750, 7.500, 1.8),
            ("ax07_shred_200", 7.500, 8.708, 1.1),
            ("ax07_shred_200", 8.708, 10.333, 3.2),
            ("ax04_benchpress_cameras", 10.333, 11.417, 1.6),
            ("ax04_benchpress_cameras", 11.417, 12.833, 4.6),
            ("ax05_velvet_clapboard", 12.833, 14.875, 2.5),
            ("ax08_rooftop_slate", 14.875, 17.333, 2.6),
        ],
        "aura_endcard_dur_s": 1.267,
    },
    "krwl": {
        "dir": Path(r"C:\Projekte\marketing-video-forge\campaigns\krwl-launch"),
        "out_dir": Path(r"C:\Projekte\marketing-video-forge\campaigns\krwl-launch\out"),
        "theme": "tubeapi_light",
        "drama_out_name": "02_krwl_boardroom_drama_1x1.mp4",
        "aura_out_4x3": "03_krwl_god_aura_edit_4x3.mp4",
        "aura_out_9x16": "03b_krwl_god_aura_edit_9x16.mp4",
        "drama_endcard": {
            "kicker": "MIT OPEN SOURCE · FREE",
            "headline_lines": ["krwl.", "0 Deps. 0 API Keys."],
            "subline": "286,000+ businesses · 170 GB SQLite on 1 VPS · Node ESM",
            "cta_pill": "github.com/konradschrein-star/krwl",
        },
        "aura_endcard": {
            "kicker": "ZERO DEPENDENCIES · ZERO API KEYS",
            "headline_lines": ["krwl.", "Open Source."],
            "subline": "286,000+ businesses · @Instagram, emails & phones to CSV",
            "cta_pill": "github.com/konradschrein-star/krwl",
        },
        "stamp_clip": "kr07_arthur_stamp",
        "endcard_dur_s": 3.20,
        "display_subs": {
            "kr01_kira_bill": ["Arthur! We spent $40,000 on scraping credits last year!"],
            "kr02_devon_vps": ["I pulled 286,000 businesses", "on a $5 VPS."],
            "kr03_arthur_math": ["Mm. Five dollars versus forty thousand.", "I prefer five."],
            "kr04_kira_keys": ["Wait — where are the API keys?!", "How many packages did you install?!"],
            "kr05_devon_zero": ["Zero API keys. Zero npm packages.", "Just Node and built-in SQLite."],
            "kr06_kira_insta": ["It grabbed every Instagram handle, email,", "and phone number into a clean CSV?!"],
            "kr07_arthur_stamp": ["Mm. Cancel every scraper subscription today.", "Give Devon a raise."],
            "kr08_devon_twist": ["No need. I open-sourced it on GitHub.", "It's called krwl. MIT license."],
        },
        "drama_tail_overrides": {
            "kr01_kira_bill": 0.35,
            "kr02_devon_vps": 0.48,
            "kr03_arthur_math": 0.42,
            "kr04_kira_keys": 0.38,
            "kr05_devon_zero": 0.45,
            "kr06_kira_insta": 0.38,
            "kr07_arthur_stamp": 0.95,
            "kr08_devon_twist": 1.05,
        },
        "aura_sequence": [
            ("ka01_opener", 0.000, 2.125, None),
            ("ka02_jets", 2.125, 3.625, 2.6),
            ("ka03_globe_motorcade", 3.625, 5.750, 5.15),
            ("ka04_shred_invoices", 5.750, 7.500, 2.30),
            ("ka05_hypercar_drift", 7.500, 8.708, 2.20),
            ("ka05_hypercar_drift", 8.708, 10.333, 4.70),
            ("ka06_benchpress_servers", 10.333, 11.417, 1.80),
            ("ka06_benchpress_servers", 11.417, 12.833, 4.80),
            ("ka07_velvet_briefcase", 12.833, 14.875, 4.60),
            ("ka08_rooftop_closer", 14.875, 17.333, 2.10),
        ],
        "aura_endcard_dur_s": 1.267,
    },
    "uploader_teaser": {
        "dir": Path(r"C:\Projekte\marketing-video-forge\campaigns\uploader-teaser-trailers"),
        "out_dir": Path(r"C:\Projekte\marketing-video-forge\campaigns\uploader-teaser-trailers\out"),
        "theme": "tubeapi_light",
        "drama_out_name": "02_teaser_ps2_leak_drama_1x1.mp4",
        "aura_out_4x3": "03_teaser_cinema_aura_4x3.mp4",
        "aura_out_9x16": "03b_teaser_cinema_aura_9x16.mp4",
        "drama_endcard": {
            "kicker": "ZERO-CDP UPLOADER · HUMAN KINEMATICS",
            "headline_lines": ["Free Public", "Drop."],
            "subline": "Real OS mouse & keyboard · Zero Playwright · 100% local",
            "cta_pill": "Dropping soon.",
        },
        "aura_endcard": {
            "kicker": "ZERO-CDP UPLOADER · HUMAN KINEMATICS",
            "headline_lines": ["Free Public", "Drop."],
            "subline": "Real OS mouse · 94 / 100 human parity · $0",
            "cta_pill": "Dropping soon.",
        },
        "stamp_clip": "td06_marcus_stamp",
        "endcard_dur_s": 2.80,
        "display_subs": {
            "td01_elena_leak": ["Marcus! Did you just tease that we're", "dropping the real uploader for free?!"],
            "td02_marcus_calm": ["Mm. Just the single-platform edition.", "Real mouse kinematics. Zero Playwright."],
            "td03_tara_price": ["People pay $500 a month for fake browser bots!", "They're gonna lose their minds!"],
            "td04_cole_trace": ["Wait till they see the cursor trace.", "Even we can't tell which one is human."],
            "td05_elena_when": ["So when does it actually go live?!", "Everyone in the DMs is asking!"],
            "td06_marcus_stamp": ["Zero CDP. Local on your machine.", "Free. Dropping soon."],
        },
        "drama_tail_overrides": {
            "td01_elena_leak": 0.35,
            "td02_marcus_calm": 0.45,
            "td03_tara_price": 0.35,
            "td04_cole_trace": 0.48,
            "td05_elena_when": 0.32,
            "td06_marcus_stamp": 1.10,
        },
        "aura_sequence": [
            ("ta01_opener", 0.000, 2.125, None),
            ("ta03_jets_break", 2.125, 3.625, 2.40),
            ("ta05_motorcade_mouse", 3.625, 5.750, 4.85),
            ("ta04_shred_bot_bill", 5.750, 7.500, 1.95),
            ("ta06_hypercar_drift", 7.500, 8.708, 2.20),
            ("ta06_hypercar_drift", 8.708, 10.333, 4.70),
            ("ta07_benchpress_mice", 10.333, 11.417, 1.80),
            ("ta07_benchpress_mice", 11.417, 12.833, 4.80),
            ("ta02_vault_unlock", 12.833, 14.875, 4.65),
            ("ta08_rooftop_dropping_soon", 14.875, 17.333, 2.20),
        ],
        "aura_endcard_dur_s": 1.267,
    },
}


def check_clip_luma(mp4: Path) -> dict[str, Any]:
    cap = cv2.VideoCapture(str(mp4))
    n_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0)
    vals = []
    for frac in (0.15, 0.45, 0.75):
        cap.set(cv2.CAP_PROP_POS_FRAMES, int(n_frames * frac))
        ok, frame = cap.read()
        if ok and frame is not None:
            vals.append(float(np.mean(cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY))))
    cap.release()
    mean_l = round(float(np.mean(vals)), 1) if vals else 0.0
    return {"frames": n_frames, "mean_luma": mean_l, "ok": mean_l > 14.0 and n_frames > 60}


def isolate_vocals_list(src_files: list[Path], out_dir: Path) -> None:
    from demucs.apply import apply_model
    from demucs.pretrained import get_model

    out_dir.mkdir(parents=True, exist_ok=True)
    todo = [p for p in src_files if p.is_file() and not (out_dir / p.name).exists()]
    if not todo:
        print(f"[Demucs] All {len(src_files)} vocal clips already cached in {out_dir}", flush=True)
        return

    device = "cuda" if torch.cuda.is_available() else "cpu"
    print(f"[Demucs] Isolating {len(todo)} clips on {device}...", flush=True)
    model = get_model("htdemucs").to(device)
    model.eval()
    sr_m = model.samplerate
    voc_idx = model.sources.index("vocals")

    with tempfile.TemporaryDirectory() as td:
        td_p = Path(td)
        for p in todo:
            raw = subprocess.check_output(
                ["ffmpeg", "-v", "error", "-i", str(p), "-ac", "2", "-ar", str(sr_m), "-f", "f32le", "-"],
                stderr=subprocess.DEVNULL,
            )
            stereo = np.frombuffer(raw, dtype=np.float32).reshape(-1, 2)
            wav = torch.from_numpy(stereo.T.copy()).unsqueeze(0).to(device)
            ref = wav.mean(dim=1, keepdim=True)
            std = ref.std(dim=-1, keepdim=True) + 1e-8
            wav_norm = (wav - ref.mean(dim=-1, keepdim=True)) / std
            with torch.no_grad():
                sources = apply_model(model, wav_norm, shifts=1, split=True, overlap=0.25, progress=False)
            voc = (sources[0, voc_idx] * std[0] + ref.mean(dim=-1)[0]).cpu().numpy().T
            voc_wav = td_p / f"{p.stem}_voc.wav"
            sf.write(str(voc_wav), np.clip(voc, -0.98, 0.98), sr_m, subtype="PCM_24")
            dst = out_dir / p.name
            subprocess.run(
                [
                    "ffmpeg", "-v", "error", "-y",
                    "-i", str(p), "-i", str(voc_wav),
                    "-map", "0:v:0", "-map", "1:a:0",
                    "-c:v", "copy", "-c:a", "aac", "-ar", "48000", "-b:a", "192k",
                    "-shortest", str(dst),
                ],
                check=True,
            )
            print(f"  [OK] Isolated {p.name}", flush=True)


def compute_vocal_envelope_bounds(mp4: Path, w_start: float, w_end: float) -> tuple[float, float]:
    stereo = vml.read_stereo_f64(mp4)
    if len(stereo) < 960:
        return w_start, w_end
    mono = stereo.mean(axis=1)
    sos = butter(4, [180.0 / (0.5 * SR), 3800.0 / (0.5 * SR)], btype="bandpass", output="sos")
    filt = sosfiltfilt(sos, mono)
    hop = 480
    nf = len(filt) // hop
    rms = np.sqrt(np.mean(filt[: nf * hop].reshape(nf, hop) ** 2, axis=1) + 1e-12)
    thresh = max(0.008, float(np.percentile(rms, 92)) * 0.14)
    active = np.where(rms >= thresh)[0]
    if len(active) == 0:
        return w_start, w_end
    e_start = active[0] * 0.010
    e_end = (active[-1] + 1) * 0.010
    t0 = min(w_start, e_start) if abs(w_start - e_start) < 0.8 else w_start
    t1 = max(w_end, min(e_end, w_end + 0.30))
    return round(max(0.0, t0), 3), round(min(len(mono) / SR, t1), 3)


def make_audit_sheet(clip_paths: list[Path], out_jpg: Path) -> None:
    from PIL import Image, ImageDraw, ImageFont

    rows = []
    tw, th = 320, 180
    font = ImageFont.truetype(str(vml.find_bold_font()), 18)
    for p in clip_paths:
        if not p.is_file():
            continue
        cap = cv2.VideoCapture(str(p))
        nf = int(cap.get(cv2.CAP_PROP_FRAME_COUNT) or 1)
        row_im = Image.new("RGB", (tw * 3, th + 26), (18, 18, 22))
        draw = ImageDraw.Draw(row_im)
        draw.text((8, 4), p.stem, font=font, fill=(245, 245, 250))
        for idx, frac in enumerate((0.12, 0.50, 0.84)):
            cap.set(cv2.CAP_PROP_POS_FRAMES, int(nf * frac))
            ok, fr = cap.read()
            if ok and fr is not None:
                rgb = cv2.cvtColor(fr, cv2.COLOR_BGR2RGB)
                pil = Image.fromarray(rgb).resize((tw, th), Image.Resampling.LANCZOS)
                row_im.paste(pil, (idx * tw, 26))
        cap.release()
        rows.append(row_im)
    if not rows:
        return
    sheet = Image.new("RGB", (tw * 3, sum(r.height for r in rows)), (18, 18, 22))
    y = 0
    for r in rows:
        sheet.paste(r, (0, y))
        y += r.height
    out_jpg.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out_jpg, quality=88)
    print(f"[AuditSheet] Saved {out_jpg}", flush=True)


def run_audit(cfg: dict[str, Any]) -> None:
    cdir: Path = cfg["dir"]
    qa_dir = cdir / "qa"
    qa_dir.mkdir(parents=True, exist_ok=True)

    b_jobs = json.loads((cdir / "boardroom_jobs.json").read_text(encoding="utf-8"))
    a_jobs = json.loads((cdir / "aura_jobs.json").read_text(encoding="utf-8"))

    b_clips = [cdir / "clips_boardroom" / f"{j['name']}.mp4" for j in b_jobs]
    a_clips = [cdir / "clips_aura" / f"{j['name']}.mp4" for j in a_jobs]

    isolate_vocals_list(b_clips, cdir / "clips_boardroom_vocals")
    isolate_vocals_list([a_clips[0]], cdir / "clips_aura_vocals")

    print("[Whisper] Loading base model for word-level speech alignment...", flush=True)
    w_model = whisper.load_model("base")
    audit: dict[str, Any] = {"boardroom": {}, "aura": {}}

    for j in b_jobs:
        name = j["name"]
        raw_p = cdir / "clips_boardroom" / f"{name}.mp4"
        voc_p = cdir / "clips_boardroom_vocals" / f"{name}.mp4"
        if not voc_p.is_file():
            audit["boardroom"][name] = {"missing": True}
            continue
        luma = check_clip_luma(raw_p)
        dur = vml.probe_duration(voc_p)
        res = w_model.transcribe(str(voc_p), word_timestamps=True, language="en")
        txt = res.get("text", "").strip()
        segs = res.get("segments", [])
        words = []
        for sg in segs:
            for w in sg.get("words") or []:
                words.append({"w": w["word"].strip(), "s": round(float(w["start"]), 3), "e": round(float(w["end"]), 3)})
        if words:
            w_s = words[0]["s"]
            # Trim trailing laughter/chuckle tokens if >1.2s after main words, else keep natural end
            w_e = words[-1]["e"]
        elif segs:
            w_s = float(segs[0]["start"])
            w_e = float(segs[-1]["end"])
        else:
            w_s, w_e = 0.0, min(dur, 4.5)
        t_in, t_out = compute_vocal_envelope_bounds(voc_p, w_s, w_e)
        sim = round(difflib.SequenceMatcher(None, j.get("line", "").lower(), txt.lower()).ratio(), 3)
        audit["boardroom"][name] = {
            "expected": j.get("line", ""),
            "heard": txt,
            "similarity": sim,
            "duration_s": round(dur, 3),
            "speech_in_s": t_in,
            "speech_out_s": t_out,
            "words": words,
            "luma": luma,
        }
        print(f"  [B] {name:22s} sim={sim:.2f} [{t_in:4.2f}-{t_out:4.2f}s] heard='{txt}'", flush=True)

    for idx, j in enumerate(a_jobs):
        name = j["name"]
        raw_p = cdir / "clips_aura" / f"{name}.mp4"
        if not raw_p.is_file():
            audit["aura"][name] = {"missing": True}
            continue
        entry: dict[str, Any] = {"duration_s": round(vml.probe_duration(raw_p), 3), "luma": check_clip_luma(raw_p)}
        if idx == 0:
            voc_p = cdir / "clips_aura_vocals" / f"{name}.mp4"
            if voc_p.is_file():
                res = w_model.transcribe(str(voc_p), word_timestamps=True, language="en")
                txt = res.get("text", "").strip()
                segs = res.get("segments", [])
                w_s = float(segs[0]["start"]) if segs else 0.0
                w_e = float(segs[-1]["end"]) if segs else 2.2
                t_in, t_out = compute_vocal_envelope_bounds(voc_p, w_s, w_e)
                entry.update({"expected": j.get("line", ""), "heard": txt, "speech_in_s": t_in, "speech_out_s": t_out})
                print(f"  [A] {name:22s} [{t_in:4.2f}-{t_out:4.2f}s] heard='{txt}'", flush=True)
        else:
            print(f"  [A] {name:22s} dur={entry['duration_s']:.2f}s luma={entry['luma']['mean_luma']}", flush=True)
        audit["aura"][name] = entry

    (qa_dir / "speech_audit.json").write_text(json.dumps(audit, indent=2), encoding="utf-8")
    make_audit_sheet(b_clips, qa_dir / "clips_boardroom_audit.jpg")
    make_audit_sheet(a_clips, qa_dir / "clips_aura_audit.jpg")


def render_multi_sub_segment(
    src_mp4: Path,
    out_mp4: Path,
    in_s: float,
    dur_s: float,
    width: int,
    height: int,
    timed_subs: list[tuple[float, float, Path]],
    zoom: float = 1.0,
    pan_y: float = 0.0,
) -> None:
    """Render a crisp 30fps center-cropped segment with timed sequential yellow TV subtitle PNGs."""
    aspect = width / float(height)
    vf_base = (
        f"crop='min(iw,ih*{aspect:.6f})/{zoom:.4f}':'min(ih,iw/{aspect:.6f})/{zoom:.4f}':"
        f"'(iw-ow)/2':'max(0,min(ih-oh,(ih-oh)/2+({pan_y:.4f})*ih))',"
        f"scale={width}:{height}:flags=lanczos,fps={vml.FPS},format=yuv420p"
    )
    cmd = ["ffmpeg", "-y", "-v", "error", "-ss", f"{in_s:.4f}", "-t", f"{dur_s:.4f}", "-i", str(src_mp4)]
    for _, _, png in timed_subs:
        cmd += ["-loop", "1", "-t", f"{dur_s:.4f}", "-i", str(png)]

    fc_parts = [f"[0:v]{vf_base}[v0]"]
    cur = "v0"
    for idx, (t0, t1, _) in enumerate(timed_subs, 1):
        nxt = f"v{idx}"
        fc_parts.append(f"[{cur}][{idx}:v]overlay=0:0:enable='between(t,{t0:.3f},{t1:.3f})'[{nxt}]")
        cur = nxt

    cmd += [
        "-filter_complex", ";".join(fc_parts),
        "-map", f"[{cur}]", "-an",
        "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p",
        str(out_mp4),
    ]
    subprocess.run(cmd, check=True)


def compute_phrase_windows(phrases: list[str], words: list[dict[str, Any]], seg_t_in: float, speech_span: float, seg_dur: float) -> list[tuple[float, float, str]]:
    """Map 1..3 clean display phrases proportionally (or via Whisper words) onto non-overlapping [t0, t1] windows."""
    if len(phrases) == 1:
        return [(0.04, min(seg_dur - 0.04, speech_span + 0.30), phrases[0])]

    counts = [max(1, len(re.findall(r"[A-Za-z0-9]+", p))) for p in phrases]
    tot_w = sum(counts)
    out: list[tuple[float, float, str]] = []

    if len(words) >= len(phrases) * 2:
        # Map cumulative word proportions cleanly to actual Whisper word start/end times
        acc = 0
        for idx, (p, c) in enumerate(zip(phrases, counts)):
            wi0 = min(len(words) - 1, int(round((acc / tot_w) * len(words))))
            acc += c
            wi1 = min(len(words) - 1, max(wi0, int(round((acc / tot_w) * len(words))) - 1))
            t0 = max(0.03, words[wi0]["s"] - seg_t_in - 0.04)
            if idx == len(phrases) - 1:
                t1 = min(seg_dur - 0.04, words[-1]["e"] - seg_t_in + 0.32)
            else:
                nxt_wi = min(len(words) - 1, wi1 + 1)
                t1 = max(t0 + 0.35, words[nxt_wi]["s"] - seg_t_in - 0.04)
            out.append((round(t0, 3), round(t1, 3), p))
        return out

    # Fallback: proportional split across speech_span
    cursor = 0.04
    for idx, (p, c) in enumerate(zip(phrases, counts)):
        span = speech_span * (c / tot_w)
        t0 = cursor
        t1 = min(seg_dur - 0.04, cursor + span + (0.28 if idx == len(phrases) - 1 else -0.03))
        out.append((round(t0, 3), round(max(t0 + 0.30, t1), 3), p))
        cursor += span
    return out


def master_drama(cfg: dict[str, Any]) -> dict[str, Any]:
    cdir: Path = cfg["dir"]
    out_dir: Path = cfg["out_dir"]
    out_dir.mkdir(parents=True, exist_ok=True)
    audit = json.loads((cdir / "qa" / "speech_audit.json").read_text(encoding="utf-8"))
    b_jobs = json.loads((cdir / "boardroom_jobs.json").read_text(encoding="utf-8"))

    work_b = cdir / "_work_boardroom"
    work_b.mkdir(parents=True, exist_ok=True)

    seg_files: list[Path] = []
    audio_chunks: list[np.ndarray] = []
    stamp_timeline_s: float | None = None
    cur_t = 0.0

    for idx, j in enumerate(b_jobs):
        name = j["name"]
        info = audit["boardroom"].get(name, {})
        if info.get("missing"):
            raise FileNotFoundError(f"Missing boardroom clip: {name}")
        voc_p = cdir / "clips_boardroom_vocals" / f"{name}.mp4"
        clip_dur = float(info["duration_s"])
        words = list(info.get("words") or [])
        s_in = float(words[0]["s"]) if words else float(info["speech_in_s"])
        s_out = float(words[-1]["e"]) if words else float(info["speech_out_s"])
        # Trim trailing chuckle filler ('heh') cleanly if present at very end of clip
        while len(words) > 4 and re.sub(r"[^a-z]", "", words[-1]["w"].lower()) in ("heh", "ha", "haha", "uh", "um"):
            words = words[:-1]
            s_out = float(words[-1]["e"])
        head = 0.08 if idx > 0 else 0.04
        tail = float(cfg["drama_tail_overrides"].get(name, 0.40))

        t_in = max(0.0, s_in - head)
        t_out = min(clip_dur - 0.05, s_out + tail)
        max_out = cfg.get("max_out_overrides", {}).get(name)
        if max_out is not None:
            t_out = min(t_out, float(max_out))
            words = [w for w in words if w["e"] <= float(max_out)]
        dur = round(max(1.10, t_out - t_in), 3)

        internal_cut = cfg.get("internal_cut_overrides", {}).get(name)
        phrases = cfg.get("display_subs", {}).get(name, [j["line"]])
        zoom_val, pany_val = cfg.get("crop_zoom_overrides", {}).get(name, (1.0, 0.0))

        if internal_cut is not None and len(phrases) == 2:
            cut_a, cut_b = float(internal_cut[0]), float(internal_cut[1])
            parts = [
                (t_in, min(cut_a, t_out), phrases[0], zoom_val),
                (max(cut_b, t_in), t_out, phrases[1], zoom_val * 1.08),
            ]
            for pi, (p_in, p_out, p_txt, p_zoom) in enumerate(parts):
                p_dur = round(max(0.55, p_out - p_in), 3)
                sub_png = work_b / f"sub_{idx:02d}_{pi}_{name}.png"
                vml.render_yellow_subtitle_png(p_txt, 1080, 1080, sub_png, font_size=48)
                seg_mp4 = work_b / f"seg_{idx:02d}_{pi}_{name}.mp4"
                render_multi_sub_segment(
                    voc_p, seg_mp4, p_in, p_dur, 1080, 1080,
                    [(0.03, max(0.30, p_dur - 0.04), sub_png)],
                    zoom=p_zoom, pan_y=pany_val,
                )
                seg_files.append(seg_mp4)
                n_samp = int(round(p_dur * SR))
                aud = vml.read_stereo_f64(voc_p, start_s=p_in, dur_s=p_dur)
                if len(aud) < n_samp:
                    aud = np.pad(aud, ((0, n_samp - len(aud)), (0, 0)))
                else:
                    aud = aud[:n_samp]
                aud = vml.level_rms(aud, target_dbfs=-16.0)
                aud = vml.apply_raised_cosine_fades(aud, fade_in_s=0.018, fade_out_s=0.022)
                audio_chunks.append(aud)
                cur_t += p_dur
            continue

        windows = compute_phrase_windows(phrases, words, t_in, max(0.8, min(s_out, t_out) - t_in), dur)
        timed_pngs: list[tuple[float, float, Path]] = []
        for pi, (pt0, pt1, ptxt) in enumerate(windows):
            sub_png = work_b / f"sub_{idx:02d}_{pi}_{name}.png"
            vml.render_yellow_subtitle_png(ptxt, 1080, 1080, sub_png, font_size=48)
            timed_pngs.append((pt0, pt1, sub_png))

        seg_mp4 = work_b / f"seg_{idx:02d}_{name}.mp4"
        render_multi_sub_segment(voc_p, seg_mp4, t_in, dur, 1080, 1080, timed_pngs, zoom=zoom_val, pan_y=pany_val)
        seg_files.append(seg_mp4)

        n_samp = int(round(dur * SR))
        aud = vml.read_stereo_f64(voc_p, start_s=t_in, dur_s=dur)
        if len(aud) < n_samp:
            aud = np.pad(aud, ((0, n_samp - len(aud)), (0, 0)))
        else:
            aud = aud[:n_samp]
        aud = vml.level_rms(aud, target_dbfs=-16.0)
        aud = vml.apply_raised_cosine_fades(aud, fade_in_s=0.018, fade_out_s=0.022)
        audio_chunks.append(aud)

        if cfg.get("stamp_clip") == name:
            stamp_timeline_s = cur_t + (s_out - t_in) + 0.08
        cur_t += dur

    end_dur = float(cfg.get("endcard_dur_s", 2.80))
    end_png = work_b / "endcard_1x1.png"
    ec = cfg["drama_endcard"]
    vml.render_endcard_png(1080, 1080, end_png, cfg["theme"], ec["kicker"], ec["headline_lines"], ec["subline"], ec["cta_pill"])
    end_mp4 = work_b / "seg_99_endcard.mp4"
    vml.render_still_segment(end_png, end_mp4, end_dur)
    seg_files.append(end_mp4)
    audio_chunks.append(np.zeros((int(round(end_dur * SR)), 2), dtype=np.float64))

    silent_drama = work_b / "drama_silent.mp4"
    vml.concat_video_segments(seg_files, silent_drama)
    total_dur = vml.probe_duration(silent_drama)
    total_n = int(round(total_dur * SR))

    mix = np.concatenate(audio_chunks, axis=0)
    if len(mix) < total_n:
        mix = np.pad(mix, ((0, total_n - len(mix)), (0, 0)))
    else:
        mix = mix[:total_n]

    # Pure dry crystal-clear voices ONLY (ZERO loud cello bed, ZERO artificial end swells!)
    if stamp_timeline_s is not None:
        thud = vml.synth_stamp_thud() * 0.88
        idx0 = int(round(stamp_timeline_s * SR))
        idx1 = min(total_n, idx0 + len(thud))
        if idx0 >= 0 and idx1 > idx0:
            mix[idx0:idx1] += thud[: idx1 - idx0]

    drama_out = out_dir / cfg["drama_out_name"]
    metrics = vml.normalize_lufs_and_mux(silent_drama, mix, drama_out)
    print(f"[MASTER DRAMA OK] {json.dumps(metrics)}", flush=True)
    return metrics


def master_aura(cfg: dict[str, Any]) -> list[dict[str, Any]]:
    cdir: Path = cfg["dir"]
    out_dir: Path = cfg["out_dir"]
    out_dir.mkdir(parents=True, exist_ok=True)
    audit = json.loads((cdir / "qa" / "speech_audit.json").read_text(encoding="utf-8"))
    results = []

    for label, w, h, out_name in [
        ("4x3", 1440, 1080, cfg["aura_out_4x3"]),
        ("9x16", 1080, 1920, cfg["aura_out_9x16"]),
    ]:
        work_a = cdir / f"_work_aura_{label}"
        work_a.mkdir(parents=True, exist_ok=True)
        asegs: list[Path] = []
        seq = cfg["aura_sequence"]

        op_name, _, bed_drop_s, _ = seq[0]
        op_info = audit["aura"][op_name]
        op_voc = cdir / "clips_aura_vocals" / f"{op_name}.mp4"
        s_in = float(op_info.get("speech_in_s", 0.0))
        s_out = float(op_info.get("speech_out_s", 2.2))
        op_t_in = max(0.0, s_in - 0.04)
        # Keep 100% natural 1.0x deadpan voice speed with crisp 0.12s beat right before the raw untouched bass drop!
        op_dur = round(min(float(op_info["duration_s"]) - op_t_in - 0.05, max(2.125, (s_out - op_t_in) + 0.12)), 3)

        op_seg = work_a / f"a00_{op_name}.mp4"
        vml.render_cropped_segment(op_voc, op_seg, op_t_in, op_dur, w, h, pan_x=0.0, sub_png=None)
        asegs.append(op_seg)

        for idx, (cname, t0, t1, pref_in) in enumerate(seq[1:], 1):
            src_p = cdir / "clips_aura" / f"{cname}.mp4"
            dur = round(t1 - t0, 4)
            c_dur = vml.probe_duration(src_p)
            in_s = min(max(0.2, float(pref_in or 1.0)), max(0.0, c_dur - dur - 0.1))
            seg_p = work_a / f"a{idx:02d}_{cname}.mp4"
            vml.render_cropped_segment(src_p, seg_p, in_s, dur, w, h, pan_x=0.0, sub_png=None)
            asegs.append(seg_p)

        end_dur_a = float(cfg.get("aura_endcard_dur_s", 1.267))
        end_png_a = work_a / f"endcard_{label}.png"
        eca = cfg["aura_endcard"]
        vml.render_endcard_png(w, h, end_png_a, cfg["theme"], eca["kicker"], eca["headline_lines"], eca["subline"], eca["cta_pill"])
        end_seg_a = work_a / "a99_endcard.mp4"
        vml.render_still_segment(end_png_a, end_seg_a, end_dur_a)
        asegs.append(end_seg_a)

        silent_aura = work_a / f"aura_{label}_silent.mp4"
        vml.concat_video_segments(asegs, silent_aura)
        tot_dur_a = vml.probe_duration(silent_aura)
        tot_n_a = int(round(tot_dur_a * SR))

        # 100% RAW UNTOUCHED DROP MUSIC (ZERO Demucs subtraction, ZERO classical cello intro!)
        # Opener = pure crisp dry voice -> exact 2.125s raw full-range track drop through 18.600s natural end!
        bed_raw = vml.read_stereo_f64(AURA_BED_RAW)
        drop_idx_bed = int(round(bed_drop_s * SR))
        drop_idx_out = int(round(op_dur * SR))
        mix_a = np.zeros((tot_n_a, 2), dtype=np.float64)

        post_bed = bed_raw[drop_idx_bed:]
        # Level post_bed cleanly so opener voice and drop sit naturally balanced (~5 dB drop lift, never blown out)
        post_bed = vml.level_rms(post_bed, target_dbfs=-11.5)
        avail = min(len(post_bed), tot_n_a - drop_idx_out)
        if avail > 0:
            mix_a[drop_idx_out : drop_idx_out + avail] = vml.apply_raised_cosine_fades(
                post_bed[:avail], fade_in_s=0.008, fade_out_s=0.180
            )

        # Pure clean 1.0x Demucs isolated opener vocal (ZERO unrelated intro music!)
        voc_a = vml.read_stereo_f64(op_voc, start_s=op_t_in, dur_s=op_dur)
        voc_a = vml.level_rms(voc_a, target_dbfs=-15.5)
        voc_a = vml.apply_raised_cosine_fades(voc_a, fade_in_s=0.020, fade_out_s=0.025)
        n_v = min(len(voc_a), drop_idx_out)
        mix_a[:n_v] = voc_a[:n_v]

        out_a = out_dir / out_name
        metrics = vml.normalize_lufs_and_mux(silent_aura, mix_a, out_a)
        print(f"[MASTER AURA {label} OK] {json.dumps(metrics)}", flush=True)
        results.append(metrics)
    return results


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--campaign", choices=list(CAMPAIGNS.keys()), required=True)
    ap.add_argument("--step", choices=["audit", "master", "all"], default="all")
    ap.add_argument("--only", choices=["drama", "aura", "both"], default="both")
    args = ap.parse_args()
    cfg = CAMPAIGNS[args.campaign]
    if args.step in ("audit", "all"):
        run_audit(cfg)
    if args.step in ("master", "all"):
        if args.only in ("drama", "both"):
            master_drama(cfg)
        if args.only in ("aura", "both"):
            master_aura(cfg)


if __name__ == "__main__":
    main()
