"""Build broadcast L0 audio + render Footage Analysis V1 flagship launch film (01_tubeapi_footage_analysis_launch_16x9.mp4)
AND the 5.0s Drama Batch Cutaway (master_work/fa_v2_batch_cutaway.mp4) via Playwright + FFmpeg TV-range yuv420p.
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

BASE = Path(r"C:\Projekte\marketing-video-forge\campaigns\tubeapi-footage-analysis")
AUDIO_DIR = BASE / "audio"
WORK_DIR = BASE / "master_work"
OUT_DIR = BASE / "out"
QA_DIR = BASE / "qa"
VENDOR_ROOT = Path(r"C:\Projekte\marketing-graphics-forge\vendor")

W = 1920
H = 1080
V1_DUR = 46.80
CUTAWAY_DUR = 5.00


class DualRootHandler(http.server.SimpleHTTPRequestHandler):
    def translate_path(self, path: str) -> str:
        clean = path.split("?", 1)[0].lstrip("/")
        if clean.startswith("vendor/"):
            return str(VENDOR_ROOT / clean[len("vendor/"):])
        return str(BASE / clean)

    def log_message(self, format: str, *args: object) -> None:  # noqa: A002
        return


def build_v1_audio_mix() -> np.ndarray:
    """Mix live TubeAPI VO (fa_01..fa_05) + 100% raw untouched live TubeAPI Apple-keynote bed (qc_launch_bed_v2) + crisp UI ticks."""
    total_samples = int(round(V1_DUR * SR))
    voice_bus = np.zeros((total_samples, 2), dtype=np.float64)
    music_bus = np.zeros((total_samples, 2), dtype=np.float64)
    sfx_bus = np.zeros((total_samples, 2), dtype=np.float64)

    placements = [
        (0.25, AUDIO_DIR / "fa_01_intro.wav"),
        (8.35, AUDIO_DIR / "fa_02_checks.wav"),
        (19.45, AUDIO_DIR / "fa_03_chat.wav"),
        (27.35, AUDIO_DIR / "fa_04_batch.wav"),
        (36.85, AUDIO_DIR / "fa_05_closer.wav"),
    ]
    duck_windows: list[tuple[float, float]] = []
    sos_hp = butter(2, 80.0, btype="highpass", fs=SR, output="sos")
    for t_start, wpath in placements:
        seg = read_stereo_f64(wpath)
        seg = sosfiltfilt(sos_hp, seg, axis=0)
        seg = level_rms(seg, target_dbfs=-16.0)
        seg = apply_raised_cosine_fades(seg, fade_in_s=0.015, fade_out_s=0.025)
        i0 = int(round(t_start * SR))
        nc = min(len(seg), total_samples - i0)
        if nc > 0:
            voice_bus[i0 : i0 + nc] += seg[:nc]
            duck_windows.append((t_start, t_start + nc / SR))

    # Seamless 2-pass crossfade of raw untouched qc_launch_bed_v2.wav (30.72s) across 46.80s
    # Leveled cleanly so music sits ~16 dB below narration when ducked (voice-first broadcast mix)
    bed_raw = read_stereo_f64(AUDIO_DIR / "qc_launch_bed_v2.wav")
    bed_raw = level_rms(bed_raw, target_dbfs=-25.5)
    xf = int(1.60 * SR)
    ramp = np.linspace(0.0, 1.0, xf)[:, None]
    fi = 0.5 * (1.0 - np.cos(np.pi * ramp))
    fo = 1.0 - fi
    # Part 1: 0 -> 23.0s (clean driving pulse), Part 2: 5.0 -> 30.4s (contains the sleek synth drop around 24s!)
    p1 = bed_raw[: int(23.5 * SR)].copy()
    p2 = bed_raw[int(5.0 * SR) : int(30.6 * SR)].copy()
    stitched = np.zeros((len(p1) + len(p2) - xf, 2), dtype=np.float64)
    p1[-xf:] *= fo
    p2[:xf] *= fi
    stitched[: len(p1)] += p1
    stitched[len(p1) - xf : len(p1) - xf + len(p2)] += p2
    n_m = min(len(stitched), total_samples)
    m_slice = stitched[:n_m].copy()
    m_slice = apply_raised_cosine_fades(m_slice, fade_in_s=0.18, fade_out_s=1.40)
    music_bus[:n_m] += m_slice

    # Smooth musical ducking under speech (-6.7 dB -> -32.2 dBFS music vs -16.0 dBFS voice = 16.2 dB clarity)
    duck = np.ones(total_samples, dtype=np.float64)
    for a, b in duck_windows:
        duck[max(0, int((a - 0.08) * SR)) : min(total_samples, int((b + 0.10) * SR))] = 0.46
    k = int(0.12 * SR)
    kern = np.ones(k, dtype=np.float64) / float(k)
    duck = np.convolve(np.convolve(duck, kern, mode="same"), kern, mode="same")
    music_bus *= duck[:, None]

    # Subtle crisp pure-tonal ticks on key UI state reveals (zero synthetic white noise)
    for tick_t in (6.05, 11.25, 13.85, 16.35, 19.35, 27.25, 31.45, 36.75):
        i0 = int(round(tick_t * SR))
        tn = int(0.018 * SR)
        tt = np.arange(tn) / SR
        tk = (np.sin(2 * np.pi * 2200 * tt) * np.exp(-tt * 380) * 0.55) * 0.10
        if i0 + tn < total_samples:
            sfx_bus[i0 : i0 + tn, 0] += tk
            sfx_bus[i0 : i0 + tn, 1] += tk

    return voice_bus + music_bus + sfx_bus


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

    httpd = socketserver.TCPServer(("127.0.0.1", 0), DualRootHandler)
    port = httpd.server_address[1]
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    try:
        # 1. Render 5.0s Batch Cutaway for Footage Analysis Drama V2
        render_html_video(port, "fa_v2_batch_cutaway.html", CUTAWAY_DUR, WORK_DIR / "fa_v2_batch_cutaway.mp4", None)
        # 2. Render Flagship Footage Analysis V1 Launch Film + Broadcast L0 Audio
        mix = build_v1_audio_mix()
        out_v1 = OUT_DIR / "01_tubeapi_footage_analysis_launch_16x9.mp4"
        render_html_video(port, "fa_v1_studio.html", V1_DUR, out_v1, mix)
        build_qc_sheet(out_v1, QA_DIR / "01_tubeapi_footage_analysis_qc.jpg")
    finally:
        httpd.shutdown()


if __name__ == "__main__":
    main()
