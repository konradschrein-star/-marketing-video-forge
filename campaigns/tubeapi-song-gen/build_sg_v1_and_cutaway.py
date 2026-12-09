"""Build broadcast L0 audio + real per-frame audio envelopes + render Song Gen V1 flagship launch film
(01_tubeapi_song_gen_studio_16x9.mp4) AND the 6.8s Drama Studio Player Cutaway (master_work/sg_v2_player_cutaway.mp4).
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
V1_DUR = 57.60
CUTAWAY_DUR = 6.80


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


def slice_wav(path: Path, t0: float, t1: float, target_dbfs: float, fi: float = 0.025, fo: float = 0.045, hp: bool = False) -> np.ndarray:
    arr = read_stereo_f64(path)
    s0 = max(0, int(round(t0 * SR)))
    s1 = min(len(arr), int(round(t1 * SR)))
    seg = arr[s0:s1].copy()
    if hp:
        sos = butter(2, 80.0, btype="highpass", fs=SR, output="sos")
        seg = sosfiltfilt(sos, seg, axis=0)
    seg = level_rms(seg, target_dbfs=target_dbfs)
    return apply_raised_cosine_fades(seg, fade_in_s=fi, fade_out_s=fo)


def place(bus: np.ndarray, seg: np.ndarray, t_sec: float) -> None:
    i0 = int(round(t_sec * SR))
    n = min(len(seg), len(bus) - i0)
    if n > 0 and i0 >= 0:
        bus[i0 : i0 + n] += seg[:n]


def build_v1_audio_and_envelopes() -> np.ndarray:
    """Assemble live Song Gen V1 showcase audio:
    - Live vocal anthem chorus drop (10.85 -> 16.90s)
    - Live 82 BPM Lo-Fi beat drop (20.85 -> 25.10s)
    - Live 88 BPM Cinematic Orchestral score drop (29.75 -> 34.40s)
    - Real 4-Stem Solo Breakdown (Vocals -> Drums -> Bass -> Full Mix Explosion!) synced word-for-word to sg_04_stems!
    - Live closer over soft stadium instrumental resolving on Stark Obsidian End Card
    """
    n_tot = int(round(V1_DUR * SR))
    vo_bus = np.zeros((n_tot, 2), dtype=np.float64)
    mus_bus = np.zeros((n_tot, 2), dtype=np.float64)
    st_bus = {k: np.zeros((n_tot, 2), dtype=np.float64) for k in ("vocals", "drums", "bass", "other")}

    # 1. ACT 1 (0.00 -> 16.90s): sg_01_intro over soft synth intro -> MASSIVE CHORUS DROP at 10.85s!
    vo1 = slice_wav(AUDIO_DIR / "sg_01_intro.wav", 0.0, 10.85, target_dbfs=-16.0, fi=0.015, fo=0.025, hp=True)
    place(vo_bus, vo1, 0.15)
    # Soft driving synth intro bed (0:00 -> 10.90s from song01 0:00..10.90s)
    s1_intro = slice_wav(AUDIO_DIR / "song01_vocal_anthem.wav", 0.0, 11.10, target_dbfs=-25.5, fi=0.18, fo=0.35)
    place(mus_bus, s1_intro, 0.0)
    # FULL UN-DUCKED STADIUM VOCAL CHORUS DROP (song01 30.15 -> 36.45s = "We're building worlds from nothing, watch the skyline glow / Turn the volume higher, let the whole world know"!)
    s1_chorus = slice_wav(AUDIO_DIR / "song01_vocal_anthem.wav", 30.15, 36.45, target_dbfs=-14.2, fi=0.03, fo=0.22)
    place(mus_bus, s1_chorus, 10.85)

    # 2. ACT 2 (16.90 -> 25.10s): sg_02_lofi -> LIVE 82 BPM LO-FI DROP at 20.85s!
    vo2 = slice_wav(AUDIO_DIR / "sg_02_lofi.wav", 0.0, 4.51, target_dbfs=-16.0, fi=0.015, fo=0.025, hp=True)
    place(vo_bus, vo2, 17.00)
    lofi_pre = slice_wav(AUDIO_DIR / "song02_lofi_beat.wav", 0.0, 4.00, target_dbfs=-26.0, fi=0.20, fo=0.18)
    place(mus_bus, lofi_pre, 16.95)
    lofi_drop = slice_wav(AUDIO_DIR / "song02_lofi_beat.wav", 4.00, 8.35, target_dbfs=-14.6, fi=0.04, fo=0.24)
    place(mus_bus, lofi_drop, 20.85)

    # 3. ACT 3 (25.10 -> 34.40s): sg_03_orch -> LIVE 88 BPM ORCHESTRAL CLIMAX DROP at 29.75s!
    vo3 = slice_wav(AUDIO_DIR / "sg_03_orch.wav", 0.0, 5.28, target_dbfs=-16.0, fi=0.015, fo=0.025, hp=True)
    place(vo_bus, vo3, 25.25)
    orch_pre = slice_wav(AUDIO_DIR / "song03_orchestral_score.wav", 0.0, 4.70, target_dbfs=-25.0, fi=0.25, fo=0.22)
    place(mus_bus, orch_pre, 25.15)
    # Grab lush swelling brass & strings climax (song03 14.5 -> 19.3s)
    orch_drop = slice_wav(AUDIO_DIR / "song03_orchestral_score.wav", 14.50, 19.30, target_dbfs=-14.5, fi=0.12, fo=0.28)
    place(mus_bus, orch_drop, 29.75)

    # 4. ACT 4 (34.40 -> 46.20s): REAL 4-STEM SOLO BREAKDOWN!
    # Slice sg_04_stems cleanly at its exact word timestamps:
    #   0.00..3.30: "And every track splits cleanly into four isolated stems."
    #   3.58..4.15: "Vocals"
    #   4.26..4.70: "Drums"
    #   4.95..5.35: "Bass"
    #   5.85..6.45: "Full mix"
    st_intro = slice_wav(AUDIO_DIR / "sg_04_stems.wav", 0.00, 3.30, target_dbfs=-16.0, fi=0.015, fo=0.025, hp=True)
    st_voc_cue = slice_wav(AUDIO_DIR / "sg_04_stems.wav", 3.58, 4.15, target_dbfs=-15.8, fi=0.012, fo=0.025, hp=True)
    st_drm_cue = slice_wav(AUDIO_DIR / "sg_04_stems.wav", 4.26, 4.70, target_dbfs=-15.8, fi=0.012, fo=0.025, hp=True)
    st_bas_cue = slice_wav(AUDIO_DIR / "sg_04_stems.wav", 4.95, 5.35, target_dbfs=-15.8, fi=0.012, fo=0.025, hp=True)
    st_mix_cue = slice_wav(AUDIO_DIR / "sg_04_stems.wav", 5.85, 6.45, target_dbfs=-15.8, fi=0.012, fo=0.025, hp=True)

    place(vo_bus, st_intro, 34.45)
    place(vo_bus, st_voc_cue, 37.85)  # "Vocals" -> 38.42 -> SOLO VOCALS (38.30 -> 39.95)
    place(vo_bus, st_drm_cue, 39.95)  # "Drums"  -> 40.39 -> SOLO DRUMS  (40.30 -> 41.90)
    place(vo_bus, st_bas_cue, 41.90)  # "Bass"   -> 42.30 -> SOLO BASS   (42.20 -> 43.70)
    place(vo_bus, st_mix_cue, 43.70)  # "Full mix" -> 44.30 -> FULL MIX EXPLOSION (44.15 -> 46.50)!

    # Real isolated stems from chorus_stems/htdemucs/song01_chorus_20s/ (starts at 29.0s of song01 -> chorus begins at +1.15s!)
    # Notice: chorus_20s t=1.15..16.50 spans the ENTIRE chorus!
    #   Vocals solo: t=1.20..3.00 ("We're building worlds from nothing!")
    #   Drums solo:  t=3.00..4.75 (punchy stadium chorus drums!)
    #   Bass solo:   t=4.75..6.40 (driving synth bassline!)
    #   Full mix:    t=7.60..10.20 ("No static in the signal, every beat is ours tonight!")
    stem_voc = slice_wav(STEMS_DIR / "vocals.wav", 1.20, 2.90, target_dbfs=-14.8, fi=0.02, fo=0.06)
    stem_drm = slice_wav(STEMS_DIR / "drums.wav", 3.00, 4.65, target_dbfs=-14.8, fi=0.02, fo=0.06)
    stem_bas = slice_wav(STEMS_DIR / "bass.wav", 4.75, 6.30, target_dbfs=-14.5, fi=0.02, fo=0.06)
    place(st_bus["vocals"], stem_voc, 38.30)
    place(st_bus["drums"], stem_drm, 40.30)
    place(st_bus["bass"], stem_bas, 42.20)
    place(mus_bus, stem_voc, 38.30)
    place(mus_bus, stem_drm, 40.30)
    place(mus_bus, stem_bas, 42.20)

    # Full mix explosion on "No static in the signal, every beat is ours tonight!" (chorus_20s 7.80 -> 10.60s)
    for k in ("vocals", "drums", "bass", "other"):
        part = slice_wav(STEMS_DIR / f"{k}.wav", 7.80, 10.30, target_dbfs=-18.5, fi=0.02, fo=0.18)
        place(st_bus[k], part, 44.10)
    full_blast = slice_wav(AUDIO_DIR / "song01_chorus_20s.wav", 7.80, 10.30, target_dbfs=-14.0, fi=0.02, fo=0.25)
    place(mus_bus, full_blast, 44.10)

    # 5. ACT 5 (46.20 -> 57.60s): sg_05_closer over warm instrumental bed resolving gracefully on obsidian end card!
    vo5 = slice_wav(AUDIO_DIR / "sg_05_closer.wav", 0.0, 10.39, target_dbfs=-16.0, fi=0.015, fo=0.025, hp=True)
    place(vo_bus, vo5, 46.50)
    # Clean instrumental stem from TubeAPI `/stems` (zero competing vocal lyrics during closer narration!)
    inst_end = slice_wav(AUDIO_DIR / "stems" / "instrumental.wav", 30.20, 41.50, target_dbfs=-22.5, fi=0.35, fo=1.60)
    place(mus_bus, inst_end, 46.25)

    total_mix = vo_bus + mus_bus

    # Export real per-frame envelopes JSON for sg_v1_studio.html & sg_v2_player_cutaway.html!
    WORK_DIR.mkdir(parents=True, exist_ok=True)
    env_v1 = {
        "mix": frame_envelope(mus_bus, V1_DUR),
        "vocals": frame_envelope(st_bus["vocals"], V1_DUR),
        "drums": frame_envelope(st_bus["drums"], V1_DUR),
        "bass": frame_envelope(st_bus["bass"], V1_DUR),
        "other": frame_envelope(st_bus["other"], V1_DUR),
    }
    (WORK_DIR / "sg_v1_envelopes.json").write_text(json.dumps(env_v1), encoding="utf-8")

    # Also save exact cutaway audio (6.80s stadium vocal chorus for Song Gen Drama V2) + its envelope!
    cut_audio = slice_wav(AUDIO_DIR / "song01_vocal_anthem.wav", 30.15, 30.15 + CUTAWAY_DUR, target_dbfs=-14.5, fi=0.04, fo=0.14)
    (WORK_DIR / "sg_v2_cutaway_env.json").write_text(json.dumps(frame_envelope(cut_audio, CUTAWAY_DUR)), encoding="utf-8")

    return total_mix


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

    mix = build_v1_audio_and_envelopes()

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
