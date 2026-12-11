"""Video 2 — Crisp Normal Product Launch Film (`02_tubeapi_seedance_launch_16x9.mp4`, 44.50s @ 30fps)
+ Sleek 3.60s Price Comparison Cutaway (`work/pawn_price_cutaway.mp4`) for the PS2 Pawn Shop commercial.
  - Uses deterministic 24fps extracted JPEG frames of all 4 real Omni 1.2 Flash cinema clips (zero seek lag).
  - Natural zero-pitch-shift serious `vx_st_kero` VO lines frame-locked to every scene cut.
  - Brand-new sleek 108 BPM electronic launch score (`seedance_launch_score.wav`) seamlessly extended to 44.50s
    and processed through `duck_and_carve_music_under_voice(-20.0 dB, eq_carve_db=-6.5 dB, min_required_snr_db=18.0)`.
"""
from __future__ import annotations

import http.server
import json
import shutil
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

BASE = Path(r"C:\Projekte\marketing-video-forge\campaigns\tubeapi-seedance-launch")
BROLL_DIR = BASE / "broll"
AUDIO_DIR = BASE / "audio"
WORK_DIR = BASE / "work"
FRAMES_DIR = WORK_DIR / "frames2"
OUT_DIR = BASE / "out"
QA_DIR = BASE / "qa"
VENDOR_ROOT = Path(r"C:\Projekte\marketing-graphics-forge\vendor")

W, H = 1920, 1080
LAUNCH_DUR = 50.00
CUTAWAY_DUR = 3.60


class DualRootHandler(http.server.SimpleHTTPRequestHandler):
    def translate_path(self, path: str) -> str:
        clean = path.split("?", 1)[0].lstrip("/")
        if clean.startswith("vendor/"):
            return str(VENDOR_ROOT / clean[len("vendor/"):])
        return str(BASE / clean)

    def log_message(self, format: str, *args: object) -> None:  # noqa: A002
        return


def extract_broll_frames() -> None:
    FRAMES_DIR.mkdir(parents=True, exist_ok=True)
    u = BASE / "broll_unique"
    mapping = {
        "server": u / "u01_server_dark.mp4",
        "crane": u / "u13_crane_stage.mp4",
        "tokyo": u / "u04_tokyo_rain.mp4",
        "astro": u / "u05_astronaut_visor.mp4",
        "glass": u / "u11_glass_shatter.mp4",
        "cymbal": u / "u12_drummer_cymbal.mp4",
        "vault": u / "u15_vault_door.mp4",
    }
    counts: dict[str, int] = {}
    for key, src_p in mapping.items():
        d = FRAMES_DIR / key
        existing = sorted(d.glob("*.jpg")) if d.exists() else []
        if len(existing) >= 100:
            counts[key] = len(existing)
            continue
        d.mkdir(parents=True, exist_ok=True)
        subprocess.run(
            ["ffmpeg", "-y", "-v", "error", "-i", str(src_p),
             "-vf", "fps=24,scale=1920:1080:flags=lanczos", "-q:v", "3", str(d / "%04d.jpg")],
            check=True,
        )
        counts[key] = len(sorted(d.glob("*.jpg")))
        print(f"  extracted {key}: {counts[key]} frames", flush=True)
    (FRAMES_DIR / "counts.json").write_text(json.dumps(counts), encoding="utf-8")


def extend_music_smoothly(m: np.ndarray, target_samples: int) -> np.ndarray:
    """Seamlessly crossfade a clean mid-track pulse loop so a 30.7s bed glides smoothly across 44.5s."""
    if len(m) >= target_samples:
        return m[:target_samples].copy()
    xf = int(1.60 * SR)
    # Grab lush grooved section (12.0s -> end-1.0s) to loop once cleanly
    loop_seg = m[int(10.0 * SR) : max(int(12.0 * SR), len(m) - int(0.8 * SR))].copy()
    cur = m[: len(m) - int(0.8 * SR)].copy()
    t = np.linspace(0.0, 1.0, xf, dtype=np.float64)[:, None]
    w_out = 0.5 * (1.0 + np.cos(np.pi * t))
    w_in = 1.0 - w_out
    while len(cur) < target_samples:
        part = loop_seg
        head = cur[:-xf]
        mid = cur[-xf:] * w_out + part[:xf] * w_in
        tail = part[xf:]
        cur = np.concatenate([head, mid, tail], axis=0)
    return cur[:target_samples].copy()


def build_audio() -> tuple[np.ndarray, dict[str, float]]:
    n_tot = int(round(LAUNCH_DUR * SR))
    vo_bus = np.zeros((n_tot, 2), dtype=np.float64)
    sos_hp = butter(2, 80.0, btype="highpass", fs=SR, output="sos")

    placements = [
        (0.35, AUDIO_DIR / "vo_01_intro.wav"),    # 0.35 -> 4.42 (Hero, 0.93s clean breath!)
        (5.35, AUDIO_DIR / "vo_02_price.wav"),    # 5.35 -> 18.97 (720p API + 100 clips, 1.03s clean breath!)
        (20.00, AUDIO_DIR / "vo_03_hd.wav"),      # 20.00 -> 35.04 (1080p API + S2.5 + pillars, 0.96s clean breath!)
        (36.00, AUDIO_DIR / "vo_04_teaser.wav"),  # 36.00 -> 48.41 (Obsidian teaser -> CTA, 1.59s lush swell tail!)
    ]
    for t0, wpath in placements:
        seg = read_stereo_f64(wpath)
        seg = sosfiltfilt(sos_hp, seg, axis=0)
        seg = level_rms(seg, target_dbfs=-15.5)
        seg = apply_raised_cosine_fades(seg, fade_in_s=0.015, fade_out_s=0.035)
        i0 = int(round(t0 * SR))
        nc = min(len(seg), n_tot - i0)
        if nc > 0:
            vo_bus[i0 : i0 + nc] += seg[:nc]

    m_raw = read_stereo_f64(AUDIO_DIR / "seedance_launch_score.wav")
    m_ext = extend_music_smoothly(m_raw, n_tot)
    m_ext = level_rms(m_ext, target_dbfs=-22.0)
    m_ext = apply_raised_cosine_fades(m_ext, fade_in_s=0.22, fade_out_s=1.40)

    m_carved, snr_stats = duck_and_carve_music_under_voice(
        vo_bus,
        m_ext,
        music_under_vo_db=-20.0,
        eq_carve_db=-6.0,
        attack_ms=45.0,
        release_ms=950.0,
        bridge_gap_s=2.2,
        max_duck_swing_db=7.0,
        min_required_snr_db=18.0,
    )
    # Iteration 3 dynamic music swell on odometer reveal (15.4..16.2s) and closing parting vault door (47.8..50.0s)
    swell = np.ones(n_tot, dtype=np.float64)
    for t_s, t_e, gain in ((15.40, 16.05, 1.25), (48.00, LAUNCH_DUR, 1.88)):
        ia, ib = int(round(t_s * SR)), min(n_tot, int(round(t_e * SR)))
        if ib > ia:
            ramp = 1.0 + (gain - 1.0) * 0.5 * (1.0 - np.cos(np.pi * np.linspace(0.0, 1.0, ib - ia)))
            swell[ia:ib] = np.maximum(swell[ia:ib], ramp)
    m_carved *= swell[:, None]
    m_carved = apply_raised_cosine_fades(m_carved, fade_in_s=0.02, fade_out_s=0.85)
    return vo_bus + m_carved, snr_stats


def render_html(port: int, html_name: str, dur_s: float, out_mp4: Path, mix: np.ndarray | None) -> None:
    n_frames = int(round(dur_s * FPS))
    t0 = time.time()
    out_mp4.parent.mkdir(parents=True, exist_ok=True)
    tmp_vid = out_mp4.with_suffix(".silent.mp4") if mix is not None else out_mp4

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
                # Wait briefly if an <img> src just switched and isn't decoded yet
                page.evaluate("() => Promise.all(Array.from(document.images).map(i => i.complete ? null : new Promise(r => { i.onload = i.onerror = r; })))")
                proc.stdin.write(page.screenshot(type="jpeg", quality=94))
                if f > 0 and f % 250 == 0:
                    print(f"  {html_name}: {f}/{n_frames} ({100*f/n_frames:.0f}%)", flush=True)
            browser.close()
    finally:
        proc.stdin.close()
        rc = proc.wait()
        if rc != 0:
            raise RuntimeError(f"ffmpeg failed ({rc}) for {html_name}")

    if mix is not None:
        stats = normalize_lufs_and_mux(video_silent=tmp_vid, mix_stereo=mix, out_mp4=out_mp4, target_lufs=-14.0)
        tmp_vid.unlink(missing_ok=True)
        aud_mp3 = QA_DIR / "02_seedance_launch_audition.mp3"
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(out_mp4), "-vn", "-c:a", "libmp3lame", "-b:a", "192k", str(aud_mp3)], check=True)
        print(f"DONE {out_mp4.name} in {time.time()-t0:.1f}s | {json.dumps(stats)}", flush=True)
    else:
        print(f"DONE {out_mp4.name} ({dur_s:.2f}s) in {time.time()-t0:.1f}s", flush=True)


def build_qc_sheet(mp4_path: Path, out_jpg: Path) -> None:
    dur = probe_duration(mp4_path)
    stamps = np.linspace(0.6, max(1.2, dur - 0.5), 16)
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

    extract_broll_frames()
    mix, snr_stats = build_audio()
    print("V2 LAUNCH AUDIO SNR:", json.dumps(snr_stats, indent=2), flush=True)

    httpd = socketserver.TCPServer(("127.0.0.1", 0), DualRootHandler)
    port = httpd.server_address[1]
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    try:
        out_mp4 = OUT_DIR / "02_tubeapi_seedance_launch_16x9.mp4"
        render_html(port, "seedance_launch.html", LAUNCH_DUR, out_mp4, mix)
        build_qc_sheet(out_mp4, QA_DIR / "02_seedance_launch_qc.jpg")
        dl = Path(r"C:\Users\konra\Downloads\tubeapi_seedance_launch\02_tubeapi_seedance_launch_16x9.mp4")
        dl.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(out_mp4, dl)
    finally:
        httpd.shutdown()


if __name__ == "__main__":
    main()
