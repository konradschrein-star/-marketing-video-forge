"""Audit & Master ALL 3 Emotional PlayStation 2 / Mafia City / Billionaire Dramas using:
  - 100% RAW NATIVE VIDEO-MODEL AUDIO & EMOTIONAL ACTING (ZERO flat Gemini TTS clones, ZERO Demucs stripping
    desk slams/gasps/laughs — strictly honors KONRAD_TASTE_RULES.md §13!).
  - Permanent signature PS2 drama soundtrack (`assets/music/ps2_drama_still_love_you_slowed.wav`,
    strictly honors KONRAD_TASTE_RULES.md §14!), timed so the iconic slowed bass groove kicks in on the
    climax/cutaway & blooms on boss punchlines while ducking cleanly under spoken lines!
  - Hole-free NB 3 3D Normandy cutaway (`v2_monitor_cutaway.mp4`), real live Song Gen stadium chorus
    (`sg_v2_player_cutaway.mp4`), and real Footage Analysis 50-video Batch Gate (`fa_v2_batch_cutaway.mp4`).
  - Auto-builds 16-frame QC sheets + full MP3 ear-check files for mandatory direct inspection!
"""
from __future__ import annotations

import argparse
import difflib
import json
import re
import subprocess
import sys
import tempfile
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import cv2
import numpy as np
from faster_whisper import WhisperModel
from PIL import Image, ImageDraw
from scipy.signal import butter, sosfiltfilt

sys.path.insert(0, str(Path(r"C:\Projekte\marketing-video-forge\tools")))
from viral_master_lib import (  # noqa: E402
    FPS,
    SR,
    apply_raised_cosine_fades,
    level_rms,
    normalize_lufs_and_mux,
    probe_duration,
    read_stereo_f64,
)

sys.path.insert(0, str(Path(r"C:\Projekte\marketing-video-forge\campaigns\ps2-billionaire-dramas")))
from master_ps2_dramas import (  # noqa: E402
    FA_CUTAWAY,
    NB3_CUTAWAY,
    SG_ANTHEM_WAV,
    SG_CUTAWAY,
    build_qc_sheet,
    compute_global_chunk_windows,
    pure_tonal_fa_batch_fx,
    render_endcard,
    render_white_subtitle_png,
)

BASE = Path(r"C:\Projekte\marketing-video-forge\campaigns\ps2-billionaire-dramas")
CLIPS_DIR = Path(r"C:\Projekte\marketing-video-forge\campaigns\combined_rebuild_clips")
PS2_MUSIC_WAV = Path(r"C:\Projekte\marketing-video-forge\assets\music\ps2_drama_still_love_you_slowed.wav")
QA_DIR = BASE / "qa_native"

W = 1920
H = 1080
ENDCARD_DUR = 2.80


@dataclass(frozen=True)
class NativeItem:
    kind: str  # "spoken" | "nb3_cutaway" | "sg_cutaway" | "fa_cutaway"
    clip_name: str
    chunks: tuple[str, ...] = ()
    reaction_pad: float = 0.42
    force_out: float | None = None
    cutaway_src: Path | None = None
    cutaway_in: float = 0.0
    cutaway_out: float = 4.6


@dataclass(frozen=True)
class NativeDramaConfig:
    key: str
    out_mp4: Path
    qc_jpg: Path
    audition_mp3: Path
    endcard_kicker: str
    endcard_title: str
    endcard_subline: str
    endcard_cta: str
    endcard_footer: str
    music_offset_s: float  # offset into still love you (Slowed) so bass drop lands on cutaway/climax!
    items: tuple[NativeItem, ...]


DRAMAS: dict[str, NativeDramaConfig] = {
    "nb3": NativeDramaConfig(
        key="nb3",
        out_mp4=Path(r"C:\Projekte\marketing-video-forge\campaigns\nb3-studio-launch\out\02_nb3_studio_drama_16x9.mp4"),
        qc_jpg=Path(r"C:\Projekte\marketing-video-forge\campaigns\nb3-studio-launch\qa\02_nb3_ps2_native_qc.jpg"),
        audition_mp3=QA_DIR / "02_nb3_ps2_native_audition.mp3",
        endcard_kicker="TUBEAPI.IO  ·  NATIVE 4K  ·  14 RATIOS  ·  4 TRANSPARENT 3D LAYERS",
        endcard_title="NB 3 STUDIO",
        endcard_subline="One prompt to 4 transparent 3D PNG layers at $0.0035 per image",
        endcard_cta="tubeapi.io",
        endcard_footer="Live now  ·  POST /v1/images/layers",
        music_offset_s=0.0,  # 0->21.5s iconic intro + build across first 4 clips -> heavy bass kicks right on 3D cutaway!
        items=(
            NativeItem("spoken", "nb3_nat_01", chunks=("Boss! Twenty Photoshop\neditors just quit!", "We owe ten 3D Normandy\nscenes by midnight!"), reaction_pad=0.38),
            NativeItem("spoken", "nb3_nat_02", chunks=("Ha! Twenty editors? Cute", "I fired my entire art\ndepartment yesterday"), reaction_pad=0.44),
            NativeItem("spoken", "nb3_nat_03", chunks=("Show him, Sloane", "How does a billionaire\nanimate one still image?"), reaction_pad=0.38),
            NativeItem("spoken", "nb3_nat_04", chunks=("NB 3 Studio!\nNative 4K, fourteen ratios", "One click explodes it into\nfour 3D PNG layers!"), reaction_pad=0.38),
            NativeItem("nb3_cutaway", "v2_monitor_cutaway", cutaway_src=NB3_CUTAWAY, cutaway_in=0.05, cutaway_out=4.60),
            NativeItem("spoken", "nb3_nat_05", chunks=("Wait, those planes are\nfloating in 3D?!", "How many thousands\ndid that cost?!"), reaction_pad=0.40),
            NativeItem("spoken", "nb3_nat_06", chunks=("Three tenths of a cent\non TubeAPI", "You're fired, Rico\nGet out of my penthouse"), reaction_pad=0.58),
        ),
    ),
    "song_gen": NativeDramaConfig(
        key="song_gen",
        out_mp4=Path(r"C:\Projekte\marketing-video-forge\campaigns\tubeapi-song-gen\out\02_tubeapi_song_gen_drama_16x9.mp4"),
        qc_jpg=Path(r"C:\Projekte\marketing-video-forge\campaigns\tubeapi-song-gen\qa\02_song_gen_ps2_native_qc.jpg"),
        audition_mp3=QA_DIR / "02_song_gen_ps2_native_audition.mp3",
        endcard_kicker="FULL SONGS  ·  CUSTOM LYRICS  ·  REAL VOCALS  ·  4 STEMS",
        endcard_title="TUBEAPI MUSIC",
        endcard_subline="Original songs and scores with zero Content ID claims",
        endcard_cta="tubeapi.io",
        endcard_footer="Live now  ·  POST /v1/music/generate",
        music_offset_s=3.8,  # Enters right on moody vocal synth build, mutes for live Skyline Glow chorus, returns on heavy groove!
        items=(
            NativeItem("spoken", "sg_nat_01", chunks=("Boss! Record label lawyers\nfroze our half-million payout", "Over a stock beat!"), reaction_pad=0.40),
            NativeItem("spoken", "sg_nat_02", chunks=("You paid a stock library", "and let lawyers\ntouch my money?"), reaction_pad=0.46, force_out=7.65),
            NativeItem("spoken", "sg_nat_03", chunks=("Amateur hour\nTubeAPI generates full radio songs", "Custom lyrics and four\nisolated stems in one call", "Listen"), reaction_pad=0.34),
            NativeItem("sg_cutaway", "sg_v2_player_cutaway", cutaway_src=SG_CUTAWAY, cutaway_in=0.00, cutaway_out=5.96),
            NativeItem("spoken", "sg_nat_04", chunks=("Hold on, that's AI?!", "Real vocals, real chorus,\nand zero copyright strikes?!"), reaction_pad=0.42),
            NativeItem("spoken", "sg_nat_05", chunks=("Zero Content ID claims", "Same TubeAPI key as\nour video and voice", "Send the lawyers my regards"), reaction_pad=0.58),
        ),
    ),
    "footage_analysis": NativeDramaConfig(
        key="footage_analysis",
        out_mp4=Path(r"C:\Projekte\marketing-video-forge\campaigns\tubeapi-footage-analysis\out\02_tubeapi_footage_analysis_drama_16x9.mp4"),
        qc_jpg=Path(r"C:\Projekte\marketing-video-forge\campaigns\tubeapi-footage-analysis\qa\02_footage_analysis_ps2_native_qc.jpg"),
        audition_mp3=QA_DIR / "02_footage_analysis_ps2_native_audition.mp3",
        endcard_kicker="6 PUBLISH-GATE CHECKS  ·  50-VIDEO BATCH QC  ·  $0.06/MIN",
        endcard_title="FOOTAGE ANALYSIS",
        endcard_subline="Catch AI glitches, broken captions, and weak hooks before upload",
        endcard_cta="tubeapi.io",
        endcard_footer="1 free review on sign-up  ·  POST /v1/video-qc/batches",
        music_offset_s=2.0,  # Heavy slowed bass lands right as the 50-video Batch Gate slams down!
        items=(
            NativeItem("spoken", "fa_nat_01", chunks=("Rico! The billionaire client\ncanceled our contract!", "Your AI Short had six fingers\nand broken captions!"), reaction_pad=0.40),
            NativeItem("spoken", "fa_nat_02", chunks=("Boss, we shipped fifty\nvideos at midnight!", "No human alive can watch\nevery single frame!"), reaction_pad=0.38),
            NativeItem("spoken", "fa_nat_03", chunks=("Then stop using humans", "TubeAPI Footage Analysis\nscreens fifty videos in one batch", "and auto-rejects slop!"), reaction_pad=0.40),
            NativeItem("fa_cutaway", "fa_v2_batch_cutaway", cutaway_src=FA_CUTAWAY, cutaway_in=0.15, cutaway_out=4.65),
            NativeItem("spoken", "fa_nat_04", chunks=("Wait, it catches six-finger\nglitches, bad captions, weak hooks?!", "What does that cost?!"), reaction_pad=0.42),
            NativeItem("spoken", "fa_nat_05", chunks=("Six cents a minute and one\nfree review at TubeAPI", "Pack your desk, Rico"), reaction_pad=0.58),
        ),
    ),
}


def norm_words(text: str) -> list[str]:
    return re.findall(r"[a-z0-9']+", text.lower().replace("3d", "three d").replace("4k", "four k").replace("tubeapi", "tube api"))


def audit_native_clips(only_keys: list[str] | None) -> dict[str, Any]:
    """Extract RAW native WAVs (ZERO Demucs stripping!) + transcribe word timestamps + build contact grids."""
    QA_DIR.mkdir(parents=True, exist_ok=True)
    raw_dir = BASE / "native_raw_wav"
    raw_dir.mkdir(parents=True, exist_ok=True)

    jobs_all = json.loads(Path(r"C:\Projekte\marketing-video-forge\campaigns\combined_rebuild_jobs.json").read_text(encoding="utf-8"))
    ps2_jobs = [j for j in jobs_all if j.get("campaign") and (not only_keys or j["campaign"] in only_keys)]

    model = WhisperModel("small", device="cpu", compute_type="int8")
    audit: dict[str, Any] = {}
    rows_by_camp: dict[str, list[Image.Image]] = {}

    for j in ps2_jobs:
        nm = j["name"]
        mp4 = CLIPS_DIR / f"{nm}.mp4"
        if not mp4.exists() or mp4.stat().st_size < 10_000:
            print(f"[MISSING] {nm}", flush=True)
            audit[nm] = {"exists": False}
            continue

        raw_wav = raw_dir / f"{nm}.wav"
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(mp4), "-ac", "2", "-ar", str(SR), str(raw_wav)], check=True)
        dur = probe_duration(mp4)

        # Contact row
        cap = cv2.VideoCapture(str(mp4))
        fps_c = cap.get(cv2.CAP_PROP_FPS) or 24.0
        n_c = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        row_im = Image.new("RGB", (480 * 4, 270), (0, 0, 0))
        for ci, ts in enumerate([0.3, 2.3, 4.7, max(0.5, dur - 0.4)]):
            cap.set(cv2.CAP_PROP_POS_FRAMES, min(max(0, n_c - 1), int(ts * fps_c)))
            ok, fr = cap.read()
            if ok:
                tile = Image.fromarray(cv2.cvtColor(fr, cv2.COLOR_BGR2RGB)).resize((480, 270), Image.Resampling.LANCZOS)
                d = ImageDraw.Draw(tile)
                d.rectangle([0, 0, 220 if ci == 0 else 90, 26], fill=(0, 0, 0))
                d.text((6, 6), f"{nm} ({j['speaker']}) t={ts:.1f}s" if ci == 0 else f"t={ts:.1f}s", fill=(255, 255, 255))
                row_im.paste(tile, (ci * 480, 0))
        cap.release()
        rows_by_camp.setdefault(j["campaign"], []).append(row_im)

        segs_raw, _ = model.transcribe(str(raw_wav), word_timestamps=True, language="en")
        segs = list(segs_raw)
        words = [{"word": w.word.strip(), "start": round(float(w.start), 3), "end": round(float(w.end), 3)} for s in segs for w in (s.words or [])]
        heard = " ".join(s.text.strip() for s in segs).strip()
        sim = round(difflib.SequenceMatcher(None, norm_words(j["line"]), norm_words(heard)).ratio(), 3)
        first_t = words[0]["start"] if words else 0.0
        last_t = words[-1]["end"] if words else dur
        audit[nm] = {
            "exists": True,
            "campaign": j["campaign"],
            "speaker": j["speaker"],
            "dur": round(dur, 3),
            "target": j["line"],
            "heard": heard,
            "similarity": sim,
            "first_word_t": first_t,
            "last_word_t": last_t,
            "raw_wav": str(raw_wav),
            "words": words,
        }
        flag = "OK" if sim >= 0.70 else "CHECK"
        print(f"  [{flag:5s}] {nm:10s} ({j['speaker']:6s}) speech={first_t:.2f}->{last_t:.2f}s sim={sim:.2f} | {heard}", flush=True)

    for camp, rows in rows_by_camp.items():
        if not rows:
            continue
        sheet = Image.new("RGB", (480 * 4, 270 * len(rows)), (0, 0, 0))
        for ri, r_im in enumerate(rows):
            sheet.paste(r_im, (0, ri * 270))
        sheet.save(QA_DIR / f"grid_native_{camp}.jpg", quality=90)

    (BASE / "native_audit_report.json").write_text(json.dumps(audit, indent=2), encoding="utf-8")
    return audit


def master_one_native(cfg: NativeDramaConfig, audit: dict[str, Any]) -> dict[str, Any]:
    cfg.out_mp4.parent.mkdir(parents=True, exist_ok=True)
    cfg.qc_jpg.parent.mkdir(parents=True, exist_ok=True)
    cfg.audition_mp3.parent.mkdir(parents=True, exist_ok=True)

    sos_hp = butter(2, 70.0, btype="highpass", fs=SR, output="sos")  # keeps punchy desk slams while trimming sub-70Hz DC rumble!

    with tempfile.TemporaryDirectory() as td:
        work = Path(td)
        segs: list[Path] = []
        timeline: list[dict[str, Any]] = []
        cursor = 0.0

        for idx, item in enumerate(cfg.items):
            is_last = idx == len(cfg.items) - 1
            if item.kind == "spoken":
                info = audit[item.clip_name]
                if not info.get("exists"):
                    raise FileNotFoundError(f"Missing clip {item.clip_name}")
                clip_dur = float(info["dur"])
                words = info.get("words") or []
                # Keep frame 0.00 so opening desk slams / foley right before first word stay 100% intact!
                src_in = 0.0
                last_t = float(info["last_word_t"])
                if item.force_out is not None:
                    src_out = min(round(clip_dur - 0.04, 3), item.force_out)
                    # Evenly map 2nd chunk after menacing inhale when Whisper stopped early at pause
                    cues = [(0.10, 2.35, item.chunks[0]), (3.10, src_out - 0.20, item.chunks[1])] if len(item.chunks) == 2 else compute_global_chunk_windows(item.chunks, words, src_out)
                    last_t = src_out - 0.35
                else:
                    src_out = min(round(clip_dur - 0.04, 3), round(last_t + item.reaction_pad, 3))
                    if src_out < 1.5:
                        src_out = min(clip_dur - 0.04, 5.5)
                    cues = compute_global_chunk_windows(item.chunks, words, src_out)
                dur = round(src_out - src_in, 4)
                src_path = CLIPS_DIR / f"{item.clip_name}.mp4"

                sw = int(round(W * 1.02 / 2.0)) * 2
                sh = int(round(H * 1.02 / 2.0)) * 2
                vf_prefix = f"scale={sw}:{sh}:flags=lanczos,crop={W}:{H}:(iw-{W})/2:(ih-{H})/2"

                out_seg = work / f"seg_{idx:02d}_{item.clip_name}.mp4"
                cmd: list[str] = ["ffmpeg", "-y", "-v", "error", "-ss", f"{src_in:.4f}", "-t", f"{dur:.4f}", "-i", str(src_path)]
                for ci, (_, _, ctxt) in enumerate(cues):
                    png = work / f"sub_{idx:02d}_{ci:02d}.png"
                    render_white_subtitle_png(ctxt, png)
                    cmd.extend(["-loop", "1", "-t", f"{dur:.4f}", "-i", str(png)])

                fc: list[str] = [f"[0:v]{vf_prefix},setsar=1,fps={FPS},format=rgba[base]"]
                prev = "base"
                for ci, (ct0, ct1, _) in enumerate(cues):
                    nxt = f"v{ci}"
                    fc.append(f"[{prev}][{ci + 1}:v]overlay=0:0:shortest=1:enable='between(t,{max(0.02, ct0):.3f},{min(dur - 0.04, ct1):.3f})'[{nxt}]")
                    prev = nxt
                if is_last:
                    st = max(0.0, dur - 0.14)
                    fc.append(f"[{prev}]fade=t=out:st={st:.3f}:d=0.14,format=yuv420p[vout]")
                else:
                    fc.append(f"[{prev}]format=yuv420p[vout]")

                cmd.extend([
                    "-filter_complex", ";".join(fc),
                    "-map", "[vout]", "-an",
                    "-c:v", "libx264", "-profile:v", "high", "-crf", "15", "-preset", "medium", "-tune", "film",
                    "-pix_fmt", "yuv420p", "-color_range", "tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
                    "-r", str(FPS), str(out_seg),
                ])
                subprocess.run(cmd, check=True)
                real_dur = probe_duration(out_seg)
                segs.append(out_seg)
                timeline.append({
                    "kind": "spoken",
                    "clip_name": item.clip_name,
                    "raw_wav": info["raw_wav"],
                    "tl_start": round(cursor, 4),
                    "dur": round(real_dur, 4),
                    "first_w": float(info["first_word_t"]),
                    "last_w": float(last_t),
                })
                cursor += real_dur
            else:
                assert item.cutaway_src is not None
                s_in = item.cutaway_in
                s_out = min(probe_duration(item.cutaway_src), item.cutaway_out)
                dur = round(s_out - s_in, 4)
                out_seg = work / f"seg_{idx:02d}_{item.clip_name}.mp4"
                subprocess.run(
                    [
                        "ffmpeg", "-y", "-v", "error", "-ss", f"{s_in:.4f}", "-t", f"{dur:.4f}", "-i", str(item.cutaway_src),
                        "-vf", f"scale={W}:{H}:flags=lanczos,setsar=1,fps={FPS},format=yuv420p", "-an",
                        "-c:v", "libx264", "-profile:v", "high", "-crf", "15", "-preset", "medium", "-tune", "film",
                        "-pix_fmt", "yuv420p", "-color_range", "tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
                        "-r", str(FPS), str(out_seg),
                    ],
                    check=True,
                )
                real_dur = probe_duration(out_seg)
                segs.append(out_seg)
                timeline.append({
                    "kind": item.kind,
                    "clip_name": item.clip_name,
                    "tl_start": round(cursor, 4),
                    "dur": round(real_dur, 4),
                })
                cursor += real_dur

        ec_png = render_endcard(work / "ec.png", cfg.endcard_kicker, cfg.endcard_title, cfg.endcard_subline, cfg.endcard_cta, cfg.endcard_footer)
        ec_mp4 = work / "s99_endcard.mp4"
        subprocess.run(
            [
                "ffmpeg", "-y", "-v", "error", "-loop", "1", "-t", f"{ENDCARD_DUR:.3f}", "-i", str(ec_png),
                "-vf", f"fps={FPS},fade=t=in:st=0:d=0.16,format=yuv420p", "-an",
                "-c:v", "libx264", "-profile:v", "high", "-crf", "15", "-preset", "medium",
                "-pix_fmt", "yuv420p", "-color_range", "tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
                "-r", str(FPS), str(ec_mp4),
            ],
            check=True,
        )
        segs.append(ec_mp4)
        total_dur = cursor + probe_duration(ec_mp4)

        concat_txt = work / "concat.txt"
        concat_txt.write_text("\n".join(f"file '{p.as_posix()}'" for p in segs), encoding="utf-8")
        vid_silent = work / "silent.mp4"
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(concat_txt), "-c", "copy", str(vid_silent)], check=True)

        # AUDIO MASTER: 100% RAW NATIVE EMOTIONAL VIDEO AUDIO + SIGNATURE `still love you (Slowed)` PS2 MUSIC BED!
        total_samples = int(round(total_dur * SR))
        voice_bus = np.zeros((total_samples, 2), dtype=np.float64)
        cutaway_bus = np.zeros((total_samples, 2), dtype=np.float64)
        duck_env = np.ones(total_samples, dtype=np.float64)

        for row in timeline:
            dst0 = int(round(row["tl_start"] * SR))
            dst_n = int(round(row["dur"] * SR))
            kind = row["kind"]
            if kind == "spoken":
                # RAW NATIVE OMNI AUDIO (preserves 100% emotion, yelling, desk slams, finger snaps, gasps!)
                raw = read_stereo_f64(Path(row["raw_wav"]))
                seg = raw[: min(len(raw), dst_n)].copy()
                if len(seg) > 64:
                    seg = sosfiltfilt(sos_hp, seg, axis=0)
                    seg = level_rms(seg, target_dbfs=-15.2)
                    seg = apply_raised_cosine_fades(seg, fade_in_s=0.015, fade_out_s=0.030)
                nc = min(len(seg), total_samples - dst0)
                if nc > 0:
                    voice_bus[dst0 : dst0 + nc] += seg[:nc]
                # Duck PS2 music bed cleanly under spoken lines (-9.5 dB under voice -> voice shines with full emotion while music vibes underneath!)
                s_a = max(0, int((row["tl_start"] + max(0.0, row["first_w"] - 0.08)) * SR))
                s_b = min(total_samples, int((row["tl_start"] + min(row["dur"], row["last_w"] + 0.16)) * SR))
                duck_env[s_a:s_b] = np.minimum(duck_env[s_a:s_b], 0.34)
            elif kind == "sg_cutaway":
                # Mute PS2 background track completely during real live TubeAPI vocal song chorus so zero songs collide!
                s_a = max(0, int((row["tl_start"] - 0.12) * SR))
                s_b = min(total_samples, int((row["tl_start"] + row["dur"] + 0.10) * SR))
                duck_env[s_a:s_b] = 0.0
                song = read_stereo_f64(SG_ANTHEM_WAV)
                s0 = int(round(30.15 * SR))
                seg = song[s0 : min(len(song), s0 + dst_n)].copy()
                seg = level_rms(seg, target_dbfs=-14.2)
                seg = apply_raised_cosine_fades(seg, fade_in_s=0.04, fade_out_s=0.22)
                nc = min(len(seg), total_samples - dst0)
                if nc > 0:
                    cutaway_bus[dst0 : dst0 + nc] += seg[:nc]
            elif kind == "fa_cutaway":
                # Let `still love you (Slowed)` bloom cleanly over the 50-video batch gate + subtle deep REJECT sub-thumps!
                fx = pure_tonal_fa_batch_fx(row["dur"]) * 0.72
                nc = min(len(fx), total_samples - dst0)
                if nc > 0:
                    cutaway_bus[dst0 : dst0 + nc] += fx[:nc]
            # Note: On `nb3_cutaway`, `still love you (Slowed)` blooms up cleanly to full emotional bass impact over the 3D Normandy split!

        # Smooth envelope transitions (zero abrupt pumping!)
        k = int(0.14 * SR)
        kern = np.ones(k, dtype=np.float64) / float(k)
        duck_env = np.convolve(np.convolve(duck_env, kern, mode="same"), kern, mode="same")

        # Load permanent PS2 signature track `still love you (Slowed)` (78.8s — covers entire ~44s drama cleanly with zero loop!)
        m_full = read_stereo_f64(PS2_MUSIC_WAV)
        m_start = int(round(cfg.music_offset_s * SR))
        m_slice = m_full[m_start : m_start + total_samples].copy()
        if len(m_slice) < total_samples:
            pad = np.zeros((total_samples, 2), dtype=np.float64)
            pad[: len(m_slice)] = m_slice
            m_slice = pad
        # Base bloom level -21.5 dBFS -> when ducked by 0.34 (-9.4 dB) sits at -30.9 dBFS vs -15.2 dBFS voice = 15.7 dB crystal vocal clarity + lush PS2 mood!
        m_slice = level_rms(m_slice, target_dbfs=-21.5)
        m_slice = apply_raised_cosine_fades(m_slice, fade_in_s=0.10, fade_out_s=0.85)
        music_bus = m_slice * duck_env[:, None]

        mix = voice_bus + cutaway_bus + music_bus
        stats = normalize_lufs_and_mux(video_silent=vid_silent, mix_stereo=mix, out_mp4=cfg.out_mp4, target_lufs=-14.0)

    build_qc_sheet(cfg.out_mp4, cfg.qc_jpg)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(cfg.out_mp4), "-vn", "-c:a", "libmp3lame", "-b:a", "192k", str(cfg.audition_mp3)], check=True)
    res = {"campaign": cfg.key, "out_mp4": str(cfg.out_mp4), "dur_s": round(total_dur, 2), "stats": stats, "qc": str(cfg.qc_jpg), "mp3": str(cfg.audition_mp3)}
    print(f"MASTERED NATIVE PS2 [{cfg.key}]: dur={res['dur_s']}s lufs={stats['lufs']} tp={stats['true_peak_dbtp']}", flush=True)
    return res


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", nargs="*", choices=list(DRAMAS.keys()))
    ap.add_argument("--skip-audit", action="store_true")
    args = ap.parse_args()

    targets = args.only or list(DRAMAS.keys())
    audit_path = BASE / "native_audit_report.json"
    if args.skip_audit and audit_path.exists():
        audit = json.loads(audit_path.read_text(encoding="utf-8"))
    else:
        audit = audit_native_clips(targets)

    results = []
    for k in targets:
        results.append(master_one_native(DRAMAS[k], audit))
    (BASE / "native_master_summary.json").write_text(json.dumps(results, indent=2), encoding="utf-8")
    print("ALL NATIVE-ACTING PS2 DRAMAS MASTERED CLEANLY!")


if __name__ == "__main__":
    main()
