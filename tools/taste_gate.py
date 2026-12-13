"""Automated Mechanical Taste & Craft Gate (`tools/taste_gate.py`) for marketing-video-forge.

Every mistake Konrad catches becomes a permanent mechanical check here so the marketing engine
strictly improves over time and NEVER repeats a solved bug.

Usage:
  python tools/taste_gate.py --script path/to/script.py_or_html
  python tools/taste_gate.py --jobs path/to/omni_jobs.json
  python tools/taste_gate.py --layers path/to/layers_dir
  python tools/taste_gate.py --video path/to/final.mp4
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image

BANNED_COLORS_RE = re.compile(r"(#6366f1|#8b5cf6|#a855f7|#4f46e5|#818cf8|indigo-|purple-|violet-|fuchsia-)", re.I)
VENDOR_LEAK_RE = re.compile(r"\b(Lyria|Fish\s*Audio|Google\s*Vids|BELUGA|VeoFlow)\b", re.I)
NOISE_ROOM_RE = re.compile(r"(room_tone|room_air|gallery_air|ambient_air)[\s\S]{0,400}(standard_normal|randn|normal\()", re.I)
DUCK_CALL_RE = re.compile(r"duck_and_carve_music_under_voice\s*\(([\s\S]{0,500}?)\)", re.M)


def check_script(path: Path) -> list[str]:
    errs: list[str] = []
    txt = path.read_text(encoding="utf-8", errors="ignore")
    if m := BANNED_COLORS_RE.search(txt):
        errs.append(f"[COLOR_BAN] Found banned purple/indigo token `{m.group(0)}` in {path.name}")
    if m := NOISE_ROOM_RE.search(txt):
        errs.append(f"[FAN_NOISE_BAN] Synthetic Gaussian/white noise inside room-air function in {path.name} (KONRAD_TASTE_RULES §11)")
    # Rule 20 (Gen 8): Hard ban on aggressive pumping ducking parameters in any campaign script
    if path.name != "viral_master_lib.py":
        for dm in DUCK_CALL_RE.finditer(txt):
            body = dm.group(1)
            if rm := re.search(r"release_ms\s*=\s*([0-9]+(?:\.[0-9]+)?)", body):
                if float(rm.group(1)) < 700.0:
                    errs.append(
                        f"[AGGRESSIVE_DUCK_BAN] `{rm.group(0)}` in {path.name} is < 700ms and causes music pumping "
                        f"between sentences (use release_ms>=900.0 & bridge_gap_s>=2.0, KONRAD_TASTE_RULES §20)"
                    )
            if gm := re.search(r"bridge_gap_s\s*=\s*([0-9]+(?:\.[0-9]+)?)", body):
                if float(gm.group(1)) < 1.5:
                    errs.append(
                        f"[AGGRESSIVE_DUCK_BAN] `{gm.group(0)}` in {path.name} is < 1.5s and causes music spikes "
                        f"between sentences (KONRAD_TASTE_RULES §20)"
                    )
            if sm := re.search(r"max_duck_swing_db\s*=\s*([0-9]+(?:\.[0-9]+)?)", body):
                if float(sm.group(1)) > 9.0:
                    errs.append(
                        f"[AGGRESSIVE_DUCK_BAN] `{sm.group(0)}` in {path.name} exceeds 9.0 dB max cinema swing "
                        f"(KONRAD_TASTE_RULES §20)"
                    )
        # Rule 26 (Gen 9): Multi-shot dialogue scripts must crossfade clip audio via stitch_dialogue_clips_crossfaded()
        if ("extract_raw_audio" in txt and "voice_bus[" in txt) and ("stitch_dialogue_clips_crossfaded" not in txt):
            errs.append(
                f"[HARD_DIALOGUE_CUT_BAN] {path.name} places dialogue clips end-to-end onto voice_bus without "
                f"stitch_dialogue_clips_crossfaded() — causes dead-silence rain/ambience dropouts between shots (KONRAD_TASTE_RULES §26)"
            )
        # Rule 27 (Gen 10): Hard ban on hooking camera zoom/scale directly to raw per-frame audio RMS/sub_env (causes 30-60 Hz jitter!)
        if re.search(r"(bass_zoom|rms_zoom|vol_zoom)\s*=[\s\S]{0,160}(sub_env|rms_env|audio_env)", txt) or re.search(
            r"scale\s*[\+\=][\s\S]{0,120}(bass_zoom|sub_env\[)", txt
        ):
            errs.append(
                f"[VOLUME_JITTER_BAN] {path.name} couples camera scale/zoom directly to raw per-frame audio volume/sub_env — "
                f"causes shaky camera jitter on sustained bass! Use smooth deterministic beat-triggered one-sided decay only (KONRAD_TASTE_RULES §27)"
            )
        # Rule 31 (Gen 11): Hard ban on constant-pitch 35-90 Hz synthetic sine-wave drones ("mains hum") in silence!
        if re.search(r"np\.sin\s*\(\s*2(?:\.0)?\s*\*\s*np\.pi\s*\*\s*(?:[3-8][0-9](?:\.[0-9]+)?|90(?:\.0)?)\s*\*", txt):
            errs.append(
                f"[SYNTH_HUM_BAN] {path.name} synthesizes a constant-pitch 35-90 Hz sine-wave drone — "
                f"sounds like weird electrical mains hum in silence! Let the real mastered track fade out cleanly instead (KONRAD_TASTE_RULES §31)"
            )
        # Rule 37 (Gen 12): Plain human product terminology — NEVER put opaque jargon "VIDEO QC" in on-screen copy!
        if re.search(r'["\']VIDEO\s+QC["\']', txt):
            errs.append(
                f"[JARGON_VIDEO_QC_BAN] {path.name} uses opaque on-screen copy `VIDEO QC` — "
                f"use plain human wording `VIDEO ANALYSIS` instead (KONRAD_TASTE_RULES §37)"
            )
        # Rule 37 (Gen 12): Ban hard-muting the closing >1.0s of a hard edit into dead silence (`out[i_cut:] = 0.0`)!
        if re.search(r"out\[\s*i_cut\s*:\s*\]\s*=\s*0\.0", txt):
            errs.append(
                f"[DEAD_SILENCE_OUTRO_BAN] {path.name} hard-mutes the closing tail (`out[i_cut:] = 0.0`) — "
                f"weird dead silence at the end ruins edit energy! Let the music drive cleanly through the CTA (KONRAD_TASTE_RULES §37)"
            )
        # Rule 39 (Gen 12): Ban blanket robotic rubber-band speed-ramp curves (`vel = 5.6 - ...`) across every clip!
        if re.search(r"def\s+speed_ramp_curve\b", txt):
            errs.append(
                f"[ROBOTIC_SPEEDRAMP_BAN] {path.name} defines a blanket bell-curve `speed_ramp_curve()` — "
                f"use natural real-time playback + surgical seam bridges (`tasteful_bridge_ramp` / `on_beat_step_cut` in tools/beat_grid.py, KONRAD_TASTE_RULES §38-39)"
            )
        # Rule 44 (Gen 13): Ban silent last-frame clamping (`min(len(fl) - 1, ...`) on video playback without explicit assertion!
        if re.search(r"min\s*\(\s*len\s*\(\s*fl\s*\)\s*-\s*1", txt) and "CLAMP FREEZE DETECTED" not in txt:
            errs.append(
                f"[SILENT_CLAMP_FREEZE_BAN] {path.name} silently clamps `min(len(fl) - 1, ...)` — "
                f"causes 3D/video animations to stop dead mid-shot! Assert `raw_idx < len(fl)` or ensure clip duration >= slot_dur * speed (KONRAD_TASTE_RULES §44)"
            )
        # Rule 45 (Gen 13): Ban modulo frame wrap-around (`% len(fl)`) on main shot playback (causes glitchy reset back to frame 0!)
        if re.search(r"int\s*\([^\)]*\)\s*%\s*len\s*\(\s*fl\s*\)", txt):
            errs.append(
                f"[MODULO_WRAP_GLITCH_BAN] {path.name} wraps clip frames with `% len(fl)` — "
                f"causes jarring reset back to frame 0 mid-shot! Ensure clip duration fits and use explicit `splice_clip_time()` (KONRAD_TASTE_RULES §45)"
            )
    # Rule 49 (Gen 18): Hard ban on Skia 4-level MSAA vector zoom stepping (`svgOrigin`) & integer-snapping CSS layout zooms in Chromium/Remotion/HyperFrames!
    if path.suffix.lower() in {".tsx", ".ts", ".jsx", ".js", ".html"}:
        if re.search(r"\bsvgOrigin\b", txt):
            errs.append(
                f"[SKIA_SVG_ORIGIN_BAN] {path.name} uses `svgOrigin` — Chromium Skia rasterizes SVG vector zooms in 4-level MSAA "
                f"25% coverage steps (frozen 3-5 frames, then 0.25px snap!). Move zoom to GPU-composited HTML wrapper "
                f"(`willChange: 'transform'`, `translate3d(..., 0.01px) scale3d(...)`) or 2D `<canvas>` / WebGL (KONRAD_TASTE_RULES §49)"
            )
        if re.search(r"\b(?:width|height)\s*:\s*(?:vidW|vidH|lerp\(|mix\(|interpolate\()", txt):
            errs.append(
                f"[LAYOUT_ZOOM_JITTER_BAN] {path.name} animates CSS layout `width`/`height` during zoom — Chromium rounds layout boxes "
                f"to integer pixels every frame causing visible jitter! Keep fixed box size and animate GPU `transform: translate3d(x, y, 0.01px) scale3d(sx, sy, 1)` "
                f"with `willChange: 'transform'` (KONRAD_TASTE_RULES §49)"
            )
        # Rule 51 (Gen 18): Hard ban on layering synthetic/earshot <Cues> SFX over full mastered hype/vocal songs!
        if ("<Cues" in txt) and re.search(r"(palantir_it_begins|money_reason_we_exist|aura_meme_drop|eczodia|gymtok|beating_break)", txt, re.I):
            errs.append(
                f"[SFX_OVER_SONG_BAN] {path.name} layers `<Cues>` UI sound effects over a full mastered song/beat — "
                f"clanking thumps/clicks ruin mastered music! Keep music-driven teasers pure mastered track only (KONRAD_TASTE_RULES §51)"
            )
    return errs


def check_jobs(path: Path) -> list[str]:
    errs: list[str] = []
    jobs: list[dict[str, Any]] = json.loads(path.read_text(encoding="utf-8"))
    for j in jobs:
        nm = j.get("name", "?")
        prompt = str(j.get("prompt", ""))
        line = str(j.get("line", ""))
        # Rule 13: Talking characters MUST use raw native video-model acting (no flat preset TTS voice lock)
        if j.get("voices") and (line or j.get("speaker")):
            errs.append(
                f"[RULE_13_TTS_OVER_CHAR] Job `{nm}` locks talking character `{j.get('speaker')}` to `voices={j['voices']}` — "
                f"omit `voices` so Omni generates expressive native emotional acting & foley!"
            )
        if m := VENDOR_LEAK_RE.search(line):
            errs.append(f"[VENDOR_LEAK] Spoken line in `{nm}` leaks `{m.group(0)}`")
        if "—" in line or "–" in line:
            errs.append(f"[EM_DASH] Spoken line in `{nm}` contains em/en dash")
        # Rule 32 (Gen 11): Ban prompting noisy projector hum/rolling/clicking inside dialogue comedy clips!
        if re.search(r"(projector\s+(hum|whir|click|roll|clatter)|vintage\s+projector\s+sound)", prompt, re.I) and not re.search(
            r"ZERO\s+projector", prompt, re.I
        ):
            errs.append(
                f"[PS2_NOISY_PROP_BAN] Job `{nm}` prompts mechanical projector hum/clicking noise — "
                f"overshadows dialogue! Prompt clean quiet room acoustics + ZERO projector noise (KONRAD_TASTE_RULES §32)"
            )
        # Rule 40 (Gen 12): NEVER tell Omni to freeze non-speakers "motionless" or "completely still" — causes stiff JPEG mannequins!
        if re.search(r"\b(motionless|completely\s+still|frozen\s+still|stone-still)\b", prompt, re.I):
            errs.append(
                f"[FROZEN_ACTOR_BAN] Job `{nm}` prompts `motionless/completely still` — freezes background actors like a JPEG! "
                f"Keep lips closed ONLY while prompting natural living silent movement (blinking, glancing, eating popcorn, gesturing, KONRAD_TASTE_RULES §40)"
            )
        # Rule 37 (Gen 12): Plain human copy ("Video Analysis", not "Video QC")
        if re.search(r"\bVideo\s+QC\b", line, re.I):
            errs.append(
                f"[JARGON_VIDEO_QC_BAN] Spoken line in `{nm}` says `Video QC` — use `Video Analysis` instead (KONRAD_TASTE_RULES §37)"
            )
    return errs


def check_layers(layers_dir: Path) -> list[str]:
    """Rule 17: Verify background/mid-ground terrain layers (`layer_00`, `layer_01`) have ZERO transparent holes below top silhouette."""
    errs: list[str] = []
    for fname in ("layer_00.png", "layer_01.png"):
        p = layers_dir / fname
        if not p.exists():
            continue
        rgba = np.array(Image.open(p).convert("RGBA"))
        h, w, _ = rgba.shape
        alpha = rgba[:, :, 3]
        hole_px = 0
        total_below = 0
        for x in range(w):
            ys = np.where(alpha[:, x] > 180)[0]
            if len(ys) == 0:
                continue
            ty = int(ys[0])
            below = alpha[ty:, x]
            total_below += len(below)
            hole_px += int(np.sum(below < 200))
        if total_below > 0:
            pct = 100.0 * hole_px / float(total_below)
            if pct > 1.5:
                errs.append(
                    f"[RULE_17_PARALLAX_HOLE] {layers_dir.name}/{fname} has {pct:.1f}% transparent occlusion holes below horizon — "
                    f"run fill_parallax_holes.py before 3D parallax rendering!"
                )
    return errs


def check_video(mp4: Path) -> list[str]:
    errs: list[str] = []
    if not mp4.exists():
        return [f"[MISSING] {mp4}"]
    out = subprocess.check_output(
        [
            "ffprobe", "-v", "error", "-select_streams", "v:0",
            "-show_entries", "stream=pix_fmt,color_range,width,height,r_frame_rate",
            "-of", "json", str(mp4),
        ],
        text=True,
    )
    info = json.loads(out)["streams"][0]
    if info.get("pix_fmt") != "yuv420p":
        errs.append(f"[PIX_FMT] {mp4.name} pix_fmt={info.get('pix_fmt')} (must be yuv420p)")
    if info.get("color_range") not in ("tv", "mpeg"):
        errs.append(f"[COLOR_RANGE] {mp4.name} color_range={info.get('color_range')} (must be tv)")
    return errs


def check_no_frozen_stalls(mp4: Path, max_stall_s: float = 0.55, ignore_tail_s: float = 0.0) -> list[str]:
    """Rule 44 (Gen 13): Fail if background scene motion freezes/clamps on a static frame for >= max_stall_s!
    Masks top 34% title band & normalizes brightness so text swaps or flash pulses CANNOT hide a frozen 3D animation."""
    import cv2

    cap = cv2.VideoCapture(str(mp4))
    fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
    total_f = int(cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0)
    total_dur = total_f / fps if fps > 0 else 0.0
    step = max(1, int(round(fps / 10.0)))  # Sample at 10 Hz
    prev = None
    stall_start: float | None = None
    errs: list[str] = []
    f_idx = 0
    while True:
        ok, bgr = cap.read()
        if not ok:
            break
        if f_idx % step == 0:
            t = f_idx / fps
            if ignore_tail_s > 0.0 and t >= total_dur - ignore_tail_s:
                break
            h_f = bgr.shape[0]
            # Inspect lower 62% of frame (under top title band) normalized for brightness pulses
            roi = cv2.resize(bgr[int(h_f * 0.36) :, :], (160, 58)).astype(np.float32)
            # Intentional pure monochrome closing brand slate (e.g. >=80% pure #FFFFFF white or #08090A dark canvas in final 3.5s)
            # is an intentional brand lock endcard, NOT a clamped/frozen 3D animation or B-roll clip.
            if t >= total_dur - 3.5 and (float(np.mean(roi > 235.0)) > 0.80 or float(np.mean(roi < 22.0)) > 0.80):
                stall_start = None
                prev = roi - float(np.mean(roi))
                f_idx += 1
                continue
            roi = roi - float(np.mean(roi))
            if prev is not None:
                diff = float(np.mean(np.abs(roi - prev)))
                if diff < 0.42:
                    if stall_start is None:
                        stall_start = t
                else:
                    if stall_start is not None and (t - stall_start) >= max_stall_s:
                        errs.append(
                            f"[FROZEN_VIDEO_STALL_BAN] {mp4.name}: background animation froze for {t - stall_start:.2f}s "
                            f"({stall_start:.2f}s -> {t:.2f}s) — clip duration exceeded / clamped to last frame (KONRAD_TASTE_RULES §44)"
                        )
                    stall_start = None
            prev = roi
        f_idx += 1
    if stall_start is not None:
        end_t = f_idx / fps
        if (end_t - stall_start) >= max_stall_s:
            errs.append(
                f"[FROZEN_VIDEO_STALL_BAN] {mp4.name}: background animation froze for {end_t - stall_start:.2f}s "
                f"({stall_start:.2f}s -> {end_t:.2f}s) (KONRAD_TASTE_RULES §44)"
            )
    cap.release()
    return errs


def _dhash(gray: np.ndarray, size: int = 8) -> np.ndarray:
    """Compute perceptual 64-bit horizontal difference hash on a grayscale frame."""
    import cv2

    small = cv2.resize(gray, (size + 1, size), interpolation=cv2.INTER_AREA)
    return (small[:, 1:] > small[:, :-1]).flatten()


def check_no_repeated_shots(mp4: Path, max_hamming: int = 12, max_corr: float = 0.90) -> list[str]:
    """Rule 22: Detect non-black scene cuts and FAIL if any non-adjacent B-roll shot reappears inside the same edit."""
    import cv2

    cap = cv2.VideoCapture(str(mp4))
    fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
    step = max(1, int(round(fps / 15.0)))  # Sample at ~15 Hz for fast accurate cut detection
    prev = None
    cut_times = [0.0]
    f_idx = 0
    while True:
        ok, bgr = cap.read()
        if not ok:
            break
        if f_idx % step == 0:
            sm = cv2.resize(bgr, (96, 54)).astype(np.float32)
            if prev is not None:
                diff = float(np.mean(np.abs(sm - prev)))
                t = f_idx / fps
                if diff > 28.0 and (t - cut_times[-1]) >= 0.30:
                    cut_times.append(t)
            prev = sm
        f_idx += 1
    total_t = f_idx / fps
    cut_times.append(total_t)

    raw_sigs: list[tuple[float, np.ndarray, np.ndarray, np.ndarray, float]] = []
    for i in range(len(cut_times) - 1):
        mid_t = 0.5 * (cut_times[i] + cut_times[i + 1])
        cap.set(cv2.CAP_PROP_POS_FRAMES, int(round(mid_t * fps)))
        ok, bgr = cap.read()
        if not ok:
            continue
        gray = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY)
        # Skip solid dark obsidian text-only title cards (low spatial luminance variance)
        if float(np.mean(gray)) < 16.0 or float(np.std(gray)) < 18.0:
            continue
        # Mask out center title band slightly so identical footage with different overlay text is STILL caught!
        h_g, w_g = gray.shape
        border_mask = np.zeros((h_g, w_g), dtype=np.uint8)
        border_mask[: int(h_g * 0.34), :] = 255
        border_mask[int(h_g * 0.66) :, :] = 255
        hsv = cv2.cvtColor(bgr, cv2.COLOR_BGR2HSV)
        hist = cv2.calcHist([hsv], [0, 1, 2], border_mask, [12, 8, 8], [0, 180, 0, 256, 0, 256]).flatten()
        top1_bin = float(hist.max() / max(float(hist.sum()), 1.0))
        cv2.normalize(hist, hist)
        raw_sigs.append((mid_t, _dhash(gray, 8), _dhash(gray, 12), hist, top1_bin))
    cap.release()

    # Merge adjacent flash/beat-shake split segments that belong to the SAME continuous shot
    # (discrete 100ms on-beat drum flashes spike frame-delta > 28 without actually changing shots).
    sigs: list[tuple[float, np.ndarray, np.ndarray, np.ndarray, float]] = []
    for item in raw_sigs:
        if sigs:
            pt, ph, ph12, pc, pt1 = sigs[-1]
            ct, ch, ch12, cc, ct1 = item
            adj_ham = int(np.sum(ph != ch))
            adj_corr = float(cv2.compareHist(pc.astype(np.float32), cc.astype(np.float32), cv2.HISTCMP_CORREL))
            if (ct - pt) <= 1.85 and (adj_ham <= 14 or (adj_ham <= 18 and adj_corr >= 0.85)):
                continue
        sigs.append(item)

    errs: list[str] = []
    seen_pairs: set[tuple[int, int]] = set()
    for i in range(len(sigs)):
        ti, hi, h12i, ci, t1i = sigs[i]
        for j in range(i + 1, len(sigs)):
            tj, hj, h12j, cj, t1j = sigs[j]
            ham = int(np.sum(hi != hj))
            ham12 = int(np.sum(h12i != h12j))
            corr = float(cv2.compareHist(ci.astype(np.float32), cj.astype(np.float32), cv2.HISTCMP_CORREL))
            # Two distinct flat brand-system UI/pricing slides or heavy-obsidian backlit silhouettes place >=48% of
            # border pixels in one solid HSV bin (corr~1.0); require near-identical full-frame dHash there while
            # keeping strict 144-bit dHash confirmation so two distinct dark radial match-cuts (fist glass vs eclipse)
            # don't false-positive while genuine repeated B-roll clips (ham12 <= 32) ALWAYS fail!
            both_flat_border = t1i >= 0.48 and t1j >= 0.48
            is_dup = (ham <= 8 and ham12 <= 24) if both_flat_border else (
                ((ham <= max_hamming and corr >= 0.55) or (corr >= 0.94 and ham <= 12)) and ham12 <= 32
            )
            if is_dup:
                if (i, j) not in seen_pairs:
                    seen_pairs.add((i, j))
                    errs.append(
                        f"[RULE_22_DUPLICATE_BROLL] {mp4.name}: shot at t={ti:.2f}s repeats at t={tj:.2f}s "
                        f"(dHash_dist={ham}, dHash12={ham12}, border_hist_corr={corr:.2f})"
                    )
    return errs


def main() -> None:
    ap = argparse.ArgumentParser(description="Run automated Taste & Craft Gate checks")
    ap.add_argument("--script", type=Path, nargs="*")
    ap.add_argument("--jobs", type=Path, nargs="*")
    ap.add_argument("--layers", type=Path, nargs="*")
    ap.add_argument("--video", type=Path, nargs="*")
    ap.add_argument("--no-repeat-broll", action="store_true", help="Fail if any non-black B-roll shot repeats (Rule 22)")
    args = ap.parse_args()

    all_errs: list[str] = []
    for p in args.script or []:
        all_errs.extend(check_script(p))
    for p in args.jobs or []:
        all_errs.extend(check_jobs(p))
    for p in args.layers or []:
        all_errs.extend(check_layers(p))
    for p in args.video or []:
        all_errs.extend(check_video(p))
        if args.no_repeat_broll:
            all_errs.extend(check_no_repeated_shots(p))
            all_errs.extend(check_no_frozen_stalls(p, max_stall_s=0.55, ignore_tail_s=0.0))

    if all_errs:
        print(f"TASTE_GATE FAILED ({len(all_errs)} issues):")
        for e in all_errs:
            print("  FAIL:", e)
        sys.exit(1)
    print("TASTE_GATE PASSED (0 issues)")


if __name__ == "__main__":
    main()
