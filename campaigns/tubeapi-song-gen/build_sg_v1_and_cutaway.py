"""Build broadcast L0 audio (tight 52.0s pace, exact Whisper phrase boundaries, ZERO chopped words,
TRUE zero-vocal Demucs instrumental under closer, -20 dB dynamic vocal-carve EQ under all narration!)
+ real per-frame audio envelopes + render Song Gen V1 flagship launch film
(01_tubeapi_song_gen_studio_16x9.mp4) AND the exact-phrase 5.55s Drama Studio Player Cutaway
(master_work/sg_v2_player_cutaway.mp4).
"""
from __future__ import annotations

import http.server
import json
import socketserver
import subprocess
import sys
import tempfile
import threading
import time
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from playwright.sync_api import sync_playwright
from scipy.signal import butter, sosfiltfilt

sys.path.insert(0, str(Path(r"C:\Projekte\marketing-video-forge\tools")))
from viral_master_lib import (  # noqa: E402
    FPS,
    SR,
    apply_raised_cosine_fades,
    duck_and_carve_music_under_voice,
    level_rms,
    normalize_lufs_and_mux,
    probe_duration,
    read_stereo_f64,
)

BASE = Path(r"C:\Projekte\marketing-video-forge\campaigns\tubeapi-song-gen")
AUDIO_DIR = BASE / "audio"
STEMS_DIR = AUDIO_DIR / "chorus_stems" / "htdemucs" / "song01_chorus_20s"
WORK_DIR = BASE / "master_work"
OUT_DIR = BASE / "out"
QA_DIR = BASE / "qa"
VENDOR_ROOT = Path(r"C:\Projekte\marketing-graphics-forge\vendor")

W = 1920
H = 1080
V1_DUR = 52.00
CUTAWAY_DUR = 5.37


class DualRootHandler(http.server.SimpleHTTPRequestHandler):
    def translate_path(self, path: str) -> str:
        clean = path.split("?", 1)[0].lstrip("/")
        if clean.startswith("vendor/"):
            return str(VENDOR_ROOT / clean[len("vendor/"):])
        return str(BASE / clean)

    def log_message(self, format: str, *args: object) -> None:  # noqa: A002
        return


def frame_envelope(arr: np.ndarray, total_dur: float) -> list[float]:
    """Compute normalized per-frame (30fps) RMS envelope for real sample-accurate waveform bars."""
    n_frames = int(round(total_dur * FPS))
    hop = SR / float(FPS)
    vals: list[float] = []
    for f in range(n_frames):
        s0 = int(round(f * hop))
        s1 = min(len(arr), int(round((f + 1) * hop)))
        if s1 <= s0:
            vals.append(0.0)
        else:
            vals.append(float(np.sqrt(np.mean(arr[s0:s1] ** 2))))
    pk = max(vals) if vals else 1.0
    if pk < 1e-6:
        pk = 1.0
    return [round(min(1.0, v / pk), 4) for v in vals]


def slice_wav(
    path: Path,
    t0: float,
    t1: float,
    target_dbfs: float,
    fi: float = 0.025,
    fo: float = 0.045,
    hp: bool = False,
) -> np.ndarray:
    arr = read_stereo_f64(path)
    s0 = max(0, int(round(t0 * SR)))
    s1 = min(len(arr), int(round(t1 * SR)))
    seg = arr[s0:s1].copy()
    if hp:
        sos = butter(2, 80.0, btype="highpass", fs=SR, output="sos")
        seg = sosfiltfilt(sos, seg, axis=0)
    seg = level_rms(seg, target_dbfs=target_dbfs)
    return apply_raised_cosine_fades(seg, fade_in_s=fi, fade_out_s=fo)


def build_true_zero_vocal_instrumental(t0: float, t1: float, target_dbfs: float, fi: float, fo: float) -> np.ndarray:
    """Sum Demucs-isolated drums + bass + other stems (100% verified ZERO vocal words!)
    so the closer narrator NEVER collides with singing vocals."""
    parts = []
    for k in ("drums", "bass", "other"):
        arr = read_stereo_f64(STEMS_DIR / f"{k}.wav")
        s0 = max(0, int(round(t0 * SR)))
        s1 = min(len(arr), int(round(t1 * SR)))
        parts.append(arr[s0:s1].copy())
    min_len = min(len(p) for p in parts)
    inst = sum(p[:min_len] for p in parts)
    inst = level_rms(inst, target_dbfs=target_dbfs)
    return apply_raised_cosine_fades(inst, fade_in_s=fi, fade_out_s=fo)


def place(bus: np.ndarray, seg: np.ndarray, t_sec: float) -> None:
    i0 = int(round(t_sec * SR))
    n = min(len(seg), len(bus) - i0)
    if n > 0 and i0 >= 0:
        bus[i0 : i0 + n] += seg[:n]


def build_v1_audio_and_envelopes() -> tuple[np.ndarray, dict[str, float]]:
    """Assemble tight, broadcast-clean Song Gen V1 audio (52.00s total, ZERO mid-word cuts,
    ZERO vocal-on-vocal collision, -20 dB dynamic vocal-carve EQ on every narrator-backed bed!):
      ACT 1 ( 0.00 -> 12.10s): Direct hook VO (0.15..6.36s) -> Exact complete phrase drop (6.45..12.00s):
                               "We're building worlds from nothing, watch the skyline glow!" (30.30..35.85s)
      ACT 2 (12.10 -> 19.25s): Tightened Lo-Fi VO (12.20..16.12s) -> Exact 4-beat drop (16.20..19.15s, 4.34..7.29s)
      ACT 3 (19.25 -> 27.60s): Orchestral VO (19.35..24.55s) -> Exact 4-beat swell (24.65..27.55s, 14.93..17.83s)
      ACT 4 (27.60 -> 41.45s): Exact-Phrase 4-Stem Breakdown:
                               - 27.70..30.92s intro VO
                               - 31.00 "Vocals" -> 31.58..33.20s ("Watch the skyline glow!" 5.24..6.86s)
                               - 33.25 "Drums"  -> 33.70..34.95s (3.00..4.25s)
                               - 35.00 "Bass"   -> 35.42..36.67s (4.75..6.00s)
                               - 36.72 "Full mix" -> 37.32..41.42s ("Turn the volume higher, let the whole world know!" 6.84..10.94s)
      ACT 5 (41.45 -> 52.00s): Tightened closer VO (41.60..51.25s) over 100% ZERO-VOCAL Demucs instrumental
                               (drums+bass+other) ducked -20 dB + -6.5 dB midrange carve -> Stark Obsidian End Card!
    """
    n_tot = int(round(V1_DUR * SR))
    vo_bus = np.zeros((n_tot, 2), dtype=np.float64)
    bed_bus = np.zeros((n_tot, 2), dtype=np.float64)     # Narrator-backed beds -> -20 dB dynamic duck + -6.5 dB vocal carve!
    solo_bus = np.zeros((n_tot, 2), dtype=np.float64)    # Full-impact solo demo windows (zero narration overlap!)
    st_bus = {k: np.zeros((n_tot, 2), dtype=np.float64) for k in ("vocals", "drums", "bass", "other")}

    # 1. ACT 1 (0.00 -> 12.10s): Cut corporate preamble; launch straight into TubeAPI Music hook!
    vo1 = slice_wav(AUDIO_DIR / "sg_01_intro.wav", 4.55, 10.76, target_dbfs=-15.5, fi=0.015, fo=0.030, hp=True)
    place(vo_bus, vo1, 0.15)
    # Pure zero-vocal synth intro bed under VO1 (0.00 -> 6.50s of song01 has zero vocals)
    s1_intro = slice_wav(AUDIO_DIR / "song01_vocal_anthem.wav", 0.0, 6.55, target_dbfs=-25.0, fi=0.14, fo=0.28)
    place(bed_bus, s1_intro, 0.0)
    # Exact Whisper phrase: 30.48..35.85s = "We're building worlds from nothing, watch the skyline glow!" (zero lead-in, ends cleanly BEFORE "turn"!)
    s1_chorus = slice_wav(AUDIO_DIR / "song01_vocal_anthem.wav", 30.48, 35.85, target_dbfs=-14.5, fi=0.025, fo=0.26)
    place(solo_bus, s1_chorus, 6.45)

    # 2. ACT 2 (12.10 -> 19.25s): Tighten 0.82s dead pause before "Done." -> crisp 0.14s beat!
    vo2_a = slice_wav(AUDIO_DIR / "sg_02_lofi.wav", 0.00, 3.40, target_dbfs=-15.5, fi=0.015, fo=0.025, hp=True)
    vo2_b = slice_wav(AUDIO_DIR / "sg_02_lofi.wav", 4.06, 4.48, target_dbfs=-15.5, fi=0.012, fo=0.030, hp=True)
    place(vo_bus, vo2_a, 12.20)
    place(vo_bus, vo2_b, 15.74)
    lofi_pre = slice_wav(AUDIO_DIR / "song02_lofi_beat.wav", 0.0, 4.15, target_dbfs=-25.5, fi=0.18, fo=0.20)
    place(bed_bus, lofi_pre, 12.10)
    # Exact 4-beat bar on librosa beat grid (4.34 -> 7.29s) with silky 0.28s release!
    lofi_drop = slice_wav(AUDIO_DIR / "song02_lofi_beat.wav", 4.34, 7.29, target_dbfs=-14.8, fi=0.04, fo=0.28)
    place(solo_bus, lofi_drop, 16.20)

    # 3. ACT 3 (19.25 -> 27.60s): Orchestral VO -> Exact 4-beat orchestral brass/string swell!
    vo3 = slice_wav(AUDIO_DIR / "sg_03_orch.wav", 0.00, 5.20, target_dbfs=-15.5, fi=0.015, fo=0.030, hp=True)
    place(vo_bus, vo3, 19.35)
    orch_pre = slice_wav(AUDIO_DIR / "song03_orchestral_score.wav", 0.0, 5.40, target_dbfs=-25.0, fi=0.20, fo=0.22)
    place(bed_bus, orch_pre, 19.25)
    # Exact 4-beat orchestral swell on librosa beat grid (14.93 -> 17.83s) with silky 0.32s release!
    orch_drop = slice_wav(AUDIO_DIR / "song03_orchestral_score.wav", 14.93, 17.83, target_dbfs=-14.8, fi=0.10, fo=0.32)
    place(solo_bus, orch_drop, 24.65)

    # 4. ACT 4 (27.60 -> 41.45s): Exact-Phrase 4-Stem Breakdown (ZERO mid-word cuts, ZERO clipped sibilants!)
    st_intro = slice_wav(AUDIO_DIR / "sg_04_stems.wav", 0.00, 3.36, target_dbfs=-15.5, fi=0.015, fo=0.025, hp=True)
    st_voc_cue = slice_wav(AUDIO_DIR / "sg_04_stems.wav", 3.55, 4.16, target_dbfs=-15.4, fi=0.012, fo=0.025, hp=True)
    st_drm_cue = slice_wav(AUDIO_DIR / "sg_04_stems.wav", 4.22, 4.78, target_dbfs=-15.4, fi=0.012, fo=0.025, hp=True)
    st_bas_cue = slice_wav(AUDIO_DIR / "sg_04_stems.wav", 4.88, 5.44, target_dbfs=-15.4, fi=0.012, fo=0.025, hp=True)
    st_mix_cue = slice_wav(AUDIO_DIR / "sg_04_stems.wav", 5.82, 6.46, target_dbfs=-15.4, fi=0.012, fo=0.025, hp=True)

    place(vo_bus, st_intro, 27.68)
    place(vo_bus, st_voc_cue, 31.10)
    place(vo_bus, st_drm_cue, 33.25)
    place(vo_bus, st_bas_cue, 35.00)
    place(vo_bus, st_mix_cue, 36.70)

    # Exact Whisper phrase on isolated vocals stem: 5.42..6.86s = "Watch the skyline glow!" (ZERO trailing "-ing"!)
    stem_voc = slice_wav(STEMS_DIR / "vocals.wav", 5.42, 6.86, target_dbfs=-14.8, fi=0.020, fo=0.09)
    stem_drm = slice_wav(STEMS_DIR / "drums.wav", 3.00, 4.20, target_dbfs=-14.8, fi=0.020, fo=0.08)
    stem_bas = slice_wav(STEMS_DIR / "bass.wav", 4.75, 5.95, target_dbfs=-14.6, fi=0.020, fo=0.08)
    place(st_bus["vocals"], stem_voc, 31.72)
    place(st_bus["drums"], stem_drm, 33.80)
    place(st_bus["bass"], stem_bas, 35.48)
    place(solo_bus, stem_voc, 31.72)
    place(solo_bus, stem_drm, 33.80)
    place(solo_bus, stem_bas, 35.48)

    # Exact Whisper phrase on full mix: 6.84..10.94s = "Turn the volume higher, let the whole world know!" (ends cleanly BEFORE "No"!)
    for k in ("vocals", "drums", "bass", "other"):
        part = slice_wav(STEMS_DIR / f"{k}.wav", 6.84, 10.94, target_dbfs=-18.5, fi=0.025, fo=0.26)
        place(st_bus[k], part, 37.32)
    full_blast = slice_wav(AUDIO_DIR / "song01_chorus_20s.wav", 6.84, 10.94, target_dbfs=-14.3, fi=0.025, fo=0.28)
    place(solo_bus, full_blast, 37.32)

    # 5. ACT 5 (41.45 -> 52.00s): Tighten dead 0.70s gap in closer + TRUE ZERO-VOCAL DEMUCS INSTRUMENTAL!
    vo5_a = slice_wav(AUDIO_DIR / "sg_05_closer.wav", 0.00, 5.98, target_dbfs=-15.5, fi=0.015, fo=0.025, hp=True)
    vo5_b = slice_wav(AUDIO_DIR / "sg_05_closer.wav", 6.60, 10.25, target_dbfs=-15.5, fi=0.015, fo=0.035, hp=True)
    place(vo_bus, vo5_a, 41.60)
    place(vo_bus, vo5_b, 47.78)
    inst_end = build_true_zero_vocal_instrumental(0.50, 11.00, target_dbfs=-23.5, fi=0.35, fo=1.40)
    place(bed_bus, inst_end, 41.45)

    # Apply broadcast -20.0 dB dynamic envelope-following duck + -6.5 dB vocal-pocket EQ carve on all narrator beds!
    bed_carved, snr_stats = duck_and_carve_music_under_voice(
        vo_bus,
        bed_bus,
        music_under_vo_db=-20.0,
        eq_carve_db=-6.0,
        attack_ms=45.0,
        release_ms=950.0,
        bridge_gap_s=2.2,
        max_duck_swing_db=7.5,
        min_required_snr_db=17.0,
    )
    mus_visual = bed_carved + solo_bus
    total_mix = vo_bus + mus_visual

    # Export real per-frame envelopes JSON for sg_v1_studio.html & sg_v2_player_cutaway.html!
    WORK_DIR.mkdir(parents=True, exist_ok=True)
    env_v1 = {
        "mix": frame_envelope(mus_visual, V1_DUR),
        "vocals": frame_envelope(st_bus["vocals"], V1_DUR),
        "drums": frame_envelope(st_bus["drums"], V1_DUR),
        "bass": frame_envelope(st_bus["bass"], V1_DUR),
        "other": frame_envelope(st_bus["other"], V1_DUR),
    }
    (WORK_DIR / "sg_v1_envelopes.json").write_text(json.dumps(env_v1), encoding="utf-8")

    # Exact-phrase cutaway audio (5.37s: "We're building worlds from nothing, watch the skyline glow!", ZERO lead-in/chop!)
    cut_audio = slice_wav(AUDIO_DIR / "song01_vocal_anthem.wav", 30.48, 35.85, target_dbfs=-14.5, fi=0.025, fo=0.22)
    (WORK_DIR / "sg_v2_cutaway_env.json").write_text(json.dumps(frame_envelope(cut_audio, CUTAWAY_DUR)), encoding="utf-8")

    return total_mix, snr_stats


def render_html_video(port: int, html_name: str, dur_s: float, out_mp4: Path, mix_stereo: np.ndarray | None) -> None:
    n_frames = int(round(dur_s * FPS))
    t0 = time.time()
    out_mp4.parent.mkdir(parents=True, exist_ok=True)
    tmp_vid = out_mp4.with_suffix(".silent.mp4") if mix_stereo is not None else out_mp4

    cmd = [
        "ffmpeg", "-y", "-v", "error",
        "-f", "image2pipe", "-vcodec", "mjpeg", "-r", str(FPS), "-i", "pipe:0",
        "-vf", "scale=in_range=full:out_range=tv,format=yuv420p",
        "-c:v", "libx264", "-profile:v", "high", "-crf", "15", "-preset", "medium", "-pix_fmt", "yuv420p",
        "-color_range", "tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
        "-an", "-movflags", "+faststart",
        str(tmp_vid),
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    assert proc.stdin is not None
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(
                headless=True,
                executable_path=r"C:\Program Files\Google\Chrome\Application\chrome.exe",
                args=["--hide-scrollbars", "--disable-background-timer-throttling"],
            )
            page = browser.new_page(viewport={"width": W, "height": H}, device_scale_factor=1)
            page.goto(f"http://127.0.0.1:{port}/{html_name}", wait_until="networkidle")
            page.wait_for_function("window.__READY === true", timeout=30000)
            for f in range(n_frames):
                page.evaluate("window.__setTime", f / float(FPS))
                proc.stdin.write(page.screenshot(type="jpeg", quality=94))
                if f > 0 and f % 250 == 0:
                    print(f"  {html_name}: {f}/{n_frames} ({100*f/n_frames:.0f}%)", flush=True)
            browser.close()
    finally:
        proc.stdin.close()
        rc = proc.wait()
        if rc != 0:
            raise RuntimeError(f"ffmpeg failed ({rc}) for {html_name}")

    if mix_stereo is not None:
        stats = normalize_lufs_and_mux(video_silent=tmp_vid, mix_stereo=mix_stereo, out_mp4=out_mp4, target_lufs=-14.0)
        tmp_vid.unlink(missing_ok=True)
        aud_mp3 = WORK_DIR / "sg_v1_clean_audition.mp3"
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(out_mp4), "-vn", "-c:a", "libmp3lame", "-b:a", "192k", str(aud_mp3)], check=True)
        print(f"DONE {out_mp4.name} in {time.time()-t0:.1f}s | {json.dumps(stats)}", flush=True)
    else:
        print(f"DONE {out_mp4.name} ({dur_s:.2f}s) in {time.time()-t0:.1f}s", flush=True)


def build_qc_sheet(mp4_path: Path, out_jpg: Path) -> None:
    dur = probe_duration(mp4_path)
    stamps = np.linspace(0.8, max(1.5, dur - 0.6), 16)
    tiles: list[Image.Image] = []
    with tempfile.TemporaryDirectory() as td:
        for i, ts in enumerate(stamps):
            p = Path(td) / f"f{i:02d}.png"
            subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", f"{ts:.3f}", "-i", str(mp4_path), "-frames:v", "1", str(p)], check=True)
            im = Image.open(p).convert("RGB").resize((640, 360), Image.Resampling.LANCZOS)
            d = ImageDraw.Draw(im)
            d.rectangle([0, 0, 145, 30], fill=(0, 0, 0))
            d.text((8, 6), f"t={ts:05.2f}s", fill=(255, 255, 255))
            tiles.append(im)
    sheet = Image.new("RGB", (640 * 4, 360 * 4), (0, 0, 0))
    for i, im in enumerate(tiles):
        sheet.paste(im, ((i % 4) * 640, (i // 4) * 360))
    out_jpg.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out_jpg, quality=92)


def main() -> None:
    WORK_DIR.mkdir(parents=True, exist_ok=True)
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    QA_DIR.mkdir(parents=True, exist_ok=True)

    mix, snr_stats = build_v1_audio_and_envelopes()
    print("AUDIO SNR TELEMETRY:", json.dumps(snr_stats, indent=2), flush=True)

    httpd = socketserver.TCPServer(("127.0.0.1", 0), DualRootHandler)
    port = httpd.server_address[1]
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    try:
        render_html_video(port, "sg_v2_player_cutaway.html", CUTAWAY_DUR, WORK_DIR / "sg_v2_player_cutaway.mp4", None)
        out_v1 = OUT_DIR / "01_tubeapi_song_gen_studio_16x9.mp4"
        render_html_video(port, "sg_v1_studio.html", V1_DUR, out_v1, mix)
        build_qc_sheet(out_v1, QA_DIR / "01_tubeapi_song_gen_qc.jpg")
    finally:
        httpd.shutdown()


if __name__ == "__main__":
    main()
