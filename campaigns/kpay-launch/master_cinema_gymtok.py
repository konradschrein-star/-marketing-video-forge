"""KPay Video 2 — High-Aura 35mm Cinema Gymtok Drop Edit Master Assembler.

Audio Architecture (100% Rule 7 compliant):
  - 100% RAW UNTOUCHED Konrad Gymtok bed (`kpay_gymtok_bed_22p8s.wav`, ZERO Demucs on music!)
  - Demucs `htdemucs` isolated clean spoken line (`kp03_founder_opener`: "Hack my server. You get zero.")
    placed cleanly inside the natural `5.165s - 7.450s` pre-drop sub-bass drop-out breath,
    with gentle linear dip (-4.5 dB) ONLY during the 2s spoken line, springing back to 0 dB
    EXACTLY at the `7.450s` MASSIVE BASS DROP!
  - Pure linear scalar LUFS normalization + transparent 5ms lookahead `alimiter` (`level=false`).

Video Architecture:
  - Builds BOTH `1440x1080` (`4:3` cinema) and `1080x1920` (`9:16` vertical) @ 30fps `yuv420p` `+faststart`.
  - Clean styled pure-white Montserrat ExtraBold thick-outlined subtitle ONLY on the spoken pre-drop line
    (ZERO yellow subtitles!), plus ultra-crisp Swiss Gallery White end card showcasing
    `KPay. Open Source.` + `schreinercontentsystems.com` + GitHub repo.
"""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(r"C:\Projekte\marketing-video-forge\tools")))
import viral_master_lib as vml  # noqa: E402

CAMPAIGN = Path(r"C:\Projekte\marketing-video-forge\campaigns\kpay-launch")
CLIPS = CAMPAIGN / "clips_cinema"
VOCALS = CAMPAIGN / "clips_cinema_vocals"
QA = CAMPAIGN / "qa"
OUT = CAMPAIGN / "out"
BED_WAV = CAMPAIGN / "audio" / "kpay_gymtok_bed_22p8s.wav"
SR = vml.SR
FPS = 30

# Exact beat-locked cut sequence against `kpay_gymtok_bed_22p8s.wav` (22.800s total)
# Each tuple: (clip_id, out_t0, out_t1, src_in_s_override)
SEQUENCE: list[tuple[str, float, float, float | None]] = [
    # Phase 1 Build (0.000 - 5.100s): Cold-wallet safe lock -> Hacker sees PRIVATE KEYS: 0 / STEALABLE: $0.00
    ("kp01_vault_unplug", 0.000, 2.775, 3.60),
    ("kp02_hacker_zero", 2.775, 5.100, 1.95),
    # Phase 2 Pre-Drop Silence Breath (5.100 - 7.450s, 2.350s exact for 2.30s speech!): "Hack my server. You get zero."
    ("kp03_founder_opener", 5.100, 7.450, None),
    # Phase 3 MASSIVE GYMTOK BASS DROP (7.450 - 18.570s): Cut strictly on measured kick transients!
    ("kp04_jets_break", 7.450, 8.895, 2.00),
    ("kp05_shred_gateway", 8.895, 10.710, 4.10),
    ("kp06_titanium_case", 10.710, 12.535, 4.95),
    ("kp07_hypercar_drift", 12.535, 14.520, 2.00),
    ("kp08_gym_benchpress", 14.520, 16.605, 3.20),
    # Bar 2 Heavy Slam (16.605s) -> Rooftop placard reveal!
    ("kp09_rooftop_kpay", 16.605, 18.570, 3.10),
]
ENDCARD_START = 18.570
TOTAL_DUR = 22.800


def run_audit() -> dict[str, Any]:
    """Isolate vocals on kp03_founder_opener, run Whisper, check luma, and build visual audit sheet + 1fps grids."""
    import torch
    import soundfile as sf
    import whisper
    from demucs.apply import apply_model
    from demucs.pretrained import get_model

    QA.mkdir(parents=True, exist_ok=True)
    VOCALS.mkdir(parents=True, exist_ok=True)

    # 1. Demucs vocal isolation on kp03_founder_opener ONLY
    opener = CLIPS / "kp03_founder_opener.mp4"
    opener_voc = VOCALS / "kp03_founder_opener.mp4"
    if opener.is_file() and not opener_voc.exists():
        device = "cuda" if torch.cuda.is_available() else "cpu"
        print(f"[Demucs] Isolating kp03_founder_opener on {device}...", flush=True)
        model = get_model("htdemucs").to(device)
        model.eval()
        sr_m = model.samplerate
        voc_idx = model.sources.index("vocals")
        with tempfile.TemporaryDirectory() as td:
            raw = subprocess.check_output(
                ["ffmpeg", "-v", "error", "-i", str(opener), "-ac", "2", "-ar", str(sr_m), "-f", "f32le", "-"],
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
            voc_wav = Path(td) / "voc.wav"
            sf.write(str(voc_wav), np.clip(voc, -0.98, 0.98), sr_m, subtype="PCM_24")
            subprocess.run(
                [
                    "ffmpeg", "-v", "error", "-y", "-i", str(opener), "-i", str(voc_wav),
                    "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy",
                    "-c:a", "aac", "-ar", "48000", "-b:a", "192k", "-shortest", str(opener_voc),
                ],
                check=True,
            )
        print("  [OK] Isolated kp03_founder_opener.mp4", flush=True)

    # 2. Whisper word-level timing on kp03_founder_opener
    wm = whisper.load_model("small")
    wres = wm.transcribe(str(opener_voc), language="en", word_timestamps=True, fp16=False)
    words = []
    for seg in wres.get("segments", []):
        for w in seg.get("words", []):
            words.append({"w": w["word"].strip(), "s": round(float(w["start"]), 3), "e": round(float(w["end"]), 3)})
    s_in = words[0]["s"] if words else 0.0
    s_out = words[-1]["e"] if words else 2.2
    heard = wres.get("text", "").strip()
    print(f"[Whisper] kp03_founder_opener [{s_in:.2f}-{s_out:.2f}s] heard={heard!r}", flush=True)
    for w in words:
        print(f"    {w['s']:.2f}-{w['e']:.2f} {w['w']}", flush=True)

    # 3. Audit contact sheet across all 9 clips
    clips = sorted(CLIPS.glob("kp*.mp4"))
    tw, th = 320, 180
    font = ImageFont.truetype(str(vml.find_bold_font()), 18)
    rows = []
    for p in clips:
        cap = cv2.VideoCapture(str(p))
        nf = int(cap.get(cv2.CAP_PROP_FRAME_COUNT) or 1)
        row_im = Image.new("RGB", (tw * 3, th + 26), (18, 18, 22))
        draw = ImageDraw.Draw(row_im)
        draw.text((8, 4), p.stem, font=font, fill=(245, 245, 250))
        for idx, frac in enumerate((0.12, 0.50, 0.85)):
            cap.set(cv2.CAP_PROP_POS_FRAMES, max(0, min(nf - 1, int(nf * frac))))
            ok, fr = cap.read()
            if ok and fr is not None:
                im = Image.fromarray(cv2.cvtColor(fr, cv2.COLOR_BGR2RGB)).resize((tw, th), Image.Resampling.LANCZOS)
                row_im.paste(im, (idx * tw, 26))
        cap.release()
        rows.append(row_im)
    sheet = Image.new("RGB", (tw * 3, sum(r.height for r in rows)), (18, 18, 22))
    y = 0
    for r in rows:
        sheet.paste(r, (0, y))
        y += r.height
    sheet_path = QA / "clips_cinema_audit.jpg"
    sheet.save(sheet_path, quality=88)
    print(f"[AuditSheet] Saved {sheet_path}", flush=True)

    # 4. 1fps timing grids for prop-heavy clips
    grids_dir = QA / "grids"
    grids_dir.mkdir(exist_ok=True)
    for cid in ("kp01_vault_unplug", "kp02_hacker_zero", "kp05_shred_gateway", "kp06_titanium_case", "kp09_rooftop_kpay"):
        src = CLIPS / f"{cid}.mp4"
        if src.is_file():
            subprocess.run(
                [
                    "ffmpeg", "-y", "-v", "error", "-i", str(src),
                    "-vf", "fps=1,scale=320:180,drawtext=text='%{n}s':x=8:y=8:fontsize=20:fontcolor=white:box=1:boxcolor=black@0.7,tile=4x2",
                    "-frames:v", "1", str(grids_dir / f"{cid}_grid.jpg"),
                ],
                check=True,
            )

    report = {
        "kp03_founder_opener": {"heard": heard, "speech_in_s": s_in, "speech_out_s": s_out, "words": words},
        "clips": [p.name for p in clips],
    }
    (QA / "cinema_audit.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    return report


def render_kpay_endcard(width: int, height: int, out_png: Path) -> Path:
    """Swiss Gallery White KPay end card showcasing skreinercontentsystems.com + GitHub repo."""
    bg = (252, 252, 252)
    ink = (10, 10, 11)
    accent = (79, 103, 130)      # #4F6782
    pill_bg = (34, 48, 63)       # #22303F
    pill_fg = (255, 255, 255)
    mut = (108, 108, 114)

    img = Image.new("RGB", (width, height), bg)
    draw = ImageDraw.Draw(img)
    scale = min(width, height) / 1080.0
    cx, cy = width // 2, height // 2

    f_kicker = ImageFont.truetype(str(vml.find_mono_font()), max(18, int(24 * scale)))
    f_head = ImageFont.truetype(str(vml.find_bold_font()), max(44, int(86 * scale)))
    f_sub = ImageFont.truetype(str(vml.find_regular_font()), max(20, int(32 * scale)))
    f_pill = ImageFont.truetype(str(vml.find_bold_font()), max(20, int(30 * scale)))
    f_foot = ImageFont.truetype(str(vml.find_mono_font()), max(14, int(19 * scale)))

    kicker = "ZERO PRIVATE KEYS · 0% FEES · 6 CHAINS"
    h1 = "KPay."
    h2 = "Open Source."
    sub = "Direct to your cold wallet · Official USDC & USDT · MIT"
    cta = "schreinercontentsystems.com"
    foot = "github.com/konradschrein-star/konrads-crypto-payment-system"

    k_h = int(32 * scale)
    hl_h = int(94 * scale)
    s_h = int(42 * scale)
    p_h = int(76 * scale)
    f_h = int(28 * scale)
    total = k_h + int(26 * scale) + hl_h * 2 + int(26 * scale) + s_h + int(38 * scale) + p_h + int(28 * scale) + f_h
    y = cy - total // 2

    kb = draw.textbbox((0, 0), kicker, font=f_kicker)
    draw.text((cx - (kb[2] - kb[0]) // 2, y), kicker, font=f_kicker, fill=accent)
    y += k_h + int(26 * scale)

    for idx, line in enumerate((h1, h2)):
        hb = draw.textbbox((0, 0), line, font=f_head)
        draw.text((cx - (hb[2] - hb[0]) // 2, y), line, font=f_head, fill=ink if idx == 0 else accent)
        y += hl_h
    y += int(26 * scale)

    sb = draw.textbbox((0, 0), sub, font=f_sub)
    draw.text((cx - (sb[2] - sb[0]) // 2, y), sub, font=f_sub, fill=mut)
    y += s_h + int(38 * scale)

    pb = draw.textbbox((0, 0), cta, font=f_pill)
    pw = (pb[2] - pb[0]) + int(76 * scale)
    ph = p_h
    rx0, ry0 = cx - pw // 2, y
    draw.rounded_rectangle([rx0, ry0, rx0 + pw, ry0 + ph], radius=ph // 2, fill=pill_bg)
    draw.text((cx - (pb[2] - pb[0]) // 2, ry0 + (ph - (pb[3] - pb[1])) // 2 - int(3 * scale)), cta, font=f_pill, fill=pill_fg)
    y += ph + int(28 * scale)

    fb = draw.textbbox((0, 0), foot, font=f_foot)
    draw.text((cx - (fb[2] - fb[0]) // 2, y), foot, font=f_foot, fill=mut)

    img.save(out_png)
    return out_png


def master_cinema() -> list[dict[str, Any]]:
    audit = json.loads((QA / "cinema_audit.json").read_text(encoding="utf-8"))
    op_info = audit["kp03_founder_opener"]
    op_voc = VOCALS / "kp03_founder_opener.mp4"
    op_in = max(0.0, float(op_info["speech_in_s"]) - 0.08)
    op_speech_dur = max(1.0, float(op_info["speech_out_s"]) - op_in + 0.14)

    OUT.mkdir(parents=True, exist_ok=True)
    bed_raw = vml.read_stereo_f64(BED_WAV)
    results = []

    for label, W, H, out_name in [
        ("4x3", 1440, 1080, "02_kpay_cinema_gymtok_4x3.mp4"),
        ("9x16", 1080, 1920, "02b_kpay_cinema_gymtok_9x16.mp4"),
    ]:
        work = CAMPAIGN / f"_work_cinema_{label}"
        work.mkdir(parents=True, exist_ok=True)
        seg_files: list[Path] = []
        actual_t = 0.0
        speech_slot_t0 = 5.165
        speech_slot_dur = 2.285

        for idx, (cid, t0, t1, in_ov) in enumerate(SEQUENCE):
            seg_dur = round(t1 - t0, 3)
            src = CLIPS / f"{cid}.mp4"
            seg_mp4 = work / f"seg_{idx:02d}_{cid}.mp4"
            if cid == "kp03_founder_opener":
                speech_slot_t0 = actual_t
                speech_slot_dur = seg_dur
                in_s = op_in
                # Render clean styled pure-white Montserrat ExtraBold thick-outlined subtitle!
                sub_png = work / f"sub_opener_{label}.png"
                vml.render_styled_subtitle_png(
                    "Hack my server. You get zero.",
                    W, H, sub_png,
                    font_size=54 if W >= 1440 else 44,
                )
                # Trim & crop with crisp Lanczos + overlay styled white subtitle during spoken window
                vf = (
                    f"[0:v]scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,"
                    f"crop={W}:{H},fps={FPS},setsar=1,format=rgba[bg];"
                    f"[bg][1:v]overlay=0:0:enable='between(t,0.0,{min(seg_dur, op_speech_dur):.3f})',format=yuv420p[v]"
                )
                subprocess.run(
                    [
                        "ffmpeg", "-y", "-v", "error",
                        "-ss", f"{in_s:.3f}", "-t", f"{seg_dur:.3f}", "-i", str(src),
                        "-loop", "1", "-t", f"{seg_dur:.3f}", "-i", str(sub_png),
                        "-filter_complex", vf, "-map", "[v]", "-an",
                        "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p",
                        str(seg_mp4),
                    ],
                    check=True,
                )
            else:
                src_dur = vml.probe_duration(src)
                in_s = min(max(0.0, float(in_ov or 1.5)), max(0.0, src_dur - seg_dur - 0.1))
                pan_x = 0.0
                if cid == "kp02_hacker_zero":
                    pan_x = -0.78 if label == "9x16" else -0.95
                elif cid == "kp01_vault_unplug":
                    pan_x = -0.25 if label == "9x16" else -0.10
                elif cid == "kp06_titanium_case" and label == "9x16":
                    pan_x = 0.52
                vml.render_cropped_segment(src, seg_mp4, in_s, seg_dur, W, H, pan_x=pan_x)
            seg_files.append(seg_mp4)
            actual_t += seg_dur

        # End card filling exact remainder to TOTAL_DUR (22.800s)
        ec_dur = round(max(2.5, TOTAL_DUR - actual_t), 3)
        ec_png = work / f"endcard_{label}.png"
        render_kpay_endcard(W, H, ec_png)
        ec_mp4 = work / "seg_99_endcard.mp4"
        vml.render_still_segment(ec_png, ec_mp4, ec_dur)
        seg_files.append(ec_mp4)

        silent_vid = work / f"cinema_{label}_silent.mp4"
        vml.concat_video_segments(seg_files, silent_vid)
        tot_s = vml.probe_duration(silent_vid)
        tot_n = int(round(tot_s * SR))

        # Audio mix: 100% RAW UNTOUCHED Gymtok bed + clean Demucs isolated spoken line in 5.165-7.450s breath!
        mix = np.zeros((tot_n, 2), dtype=np.float64)
        n_bed = min(len(bed_raw), tot_n)
        bed_seg = bed_raw[:n_bed].copy()

        # Gentle clean linear envelope dip (-5.0 dB) ONLY over the spoken line inside the pre-drop silence breath,
        # snapping straight back to full 1.000 gain right before the 7.450s massive bass drop!
        sp_s0 = int(round(speech_slot_t0 * SR))
        sp_len = int(round(min(op_speech_dur, speech_slot_dur - 0.04) * SR))
        sp_s1 = min(n_bed, sp_s0 + sp_len)
        ramp = int(round(0.080 * SR))
        env = np.ones(n_bed, dtype=np.float64)
        dip = 10.0 ** (-5.5 / 20.0)
        if sp_s1 > sp_s0 + 2 * ramp:
            env[sp_s0 : sp_s0 + ramp] = np.linspace(1.0, dip, ramp)
            env[sp_s0 + ramp : sp_s1 - ramp] = dip
            env[sp_s1 - ramp : sp_s1] = np.linspace(dip, 1.0, ramp)
        bed_seg *= env[:, None]
        mix[:n_bed] = bed_seg

        # Layer crisp Demucs isolated spoken line on top of the pre-drop silence breath
        voc = vml.read_stereo_f64(op_voc, start_s=op_in, dur_s=min(op_speech_dur, speech_slot_dur - 0.04))
        voc = vml.level_rms(voc, target_dbfs=-13.5)
        voc = vml.apply_raised_cosine_fades(voc, fade_in_s=0.015, fade_out_s=0.025)
        nv = min(len(voc), tot_n - sp_s0)
        if nv > 0:
            mix[sp_s0 : sp_s0 + nv] += voc[:nv]

        out_mp4 = OUT / out_name
        metrics = vml.normalize_lufs_and_mux(silent_vid, mix, out_mp4)
        print(f"[MASTER KPAY CINEMA {label} OK] {json.dumps(metrics)}", flush=True)
        results.append(metrics)

    # Extract 8-frame decoded QC strip of 4:3 master
    subprocess.run(
        [
            "ffmpeg", "-y", "-v", "error", "-i", str(OUT / "02_kpay_cinema_gymtok_4x3.mp4"),
            "-vf", "select='eq(n,45)+eq(n,120)+eq(n,185)+eq(n,245)+eq(n,300)+eq(n,355)+eq(n,465)+eq(n,540)+eq(n,615)',scale=480:360,tile=3x3",
            "-frames:v", "1", str(QA / "02_kpay_cinema_4x3_qc.jpg"),
        ],
        check=True,
    )
    return results


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "audit"
    if mode == "audit":
        run_audit()
    elif mode == "master":
        master_cinema()
    else:
        run_audit()
        master_cinema()
