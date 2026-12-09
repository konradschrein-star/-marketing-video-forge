"""Deterministic Three.js WebGL + Playwright frame-by-frame renderer for Video 1 (NB 3 Studio Launch Film).
Pipes crisp 1920x1080 @ 30fps JPEG frames directly to FFmpeg libx264 High CRF 15 + muxes verified broadcast L0 audio.
"""
from __future__ import annotations

import functools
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

sys.path.insert(0, str(Path(r"C:\Projekte\marketing-video-forge\tools")))
from viral_master_lib import probe_duration

BASE = Path(r"C:\Projekte\marketing-video-forge\campaigns\nb3-studio-launch")
WORK_DIR = BASE / "master_work"
OUT_DIR = BASE / "out"
QA_DIR = BASE / "qa"
VENDOR_ROOT = Path(r"C:\Projekte\marketing-graphics-forge\vendor")

W = 1920
H = 1080
FPS = 30


class DualRootHandler(http.server.SimpleHTTPRequestHandler):
    """Serve /vendor/* from marketing-graphics-forge/vendor and everything else from campaign BASE."""
    def translate_path(self, path: str) -> str:
        clean = path.split("?", 1)[0].lstrip("/")
        if clean.startswith("vendor/"):
            return str(VENDOR_ROOT / clean[len("vendor/"):])
        return str(BASE / clean)

    def log_message(self, format: str, *args: object) -> None:  # noqa: A002
        return


def build_qc_sheet(mp4_path: Path, out_jpg: Path) -> None:
    dur = probe_duration(mp4_path)
    stamps = np.linspace(1.2, max(2.0, dur - 0.8), 16)
    tiles: list[Image.Image] = []
    with tempfile.TemporaryDirectory() as td:
        for i, ts in enumerate(stamps):
            p = Path(td) / f"f{i:02d}.png"
            subprocess.run(
                ["ffmpeg", "-y", "-v", "error", "-ss", f"{ts:.3f}", "-i", str(mp4_path), "-frames:v", "1", str(p)],
                check=True,
            )
            im = Image.open(p).convert("RGB").resize((640, 360), Image.Resampling.LANCZOS)
            d = ImageDraw.Draw(im)
            d.rectangle([0, 0, 140, 30], fill=(0, 0, 0))
            d.text((8, 6), f"t={ts:05.2f}s", fill=(255, 255, 255))
            tiles.append(im)
    sheet = Image.new("RGB", (640 * 4, 360 * 4), (0, 0, 0))
    for i, im in enumerate(tiles):
        sheet.paste(im, ((i % 4) * 640, (i // 4) * 360))
    out_jpg.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out_jpg, quality=92)


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    QA_DIR.mkdir(parents=True, exist_ok=True)

    meta = json.loads((WORK_DIR / "v1_timeline.json").read_text(encoding="utf-8"))
    total_dur = float(meta["total_duration_s"])
    audio_m4a = Path(meta["audio_stats"]["m4a"])
    out_mp4 = OUT_DIR / "01_nb3_studio_launch_25d_16x9.mp4"
    n_frames = int(round(total_dur * FPS))

    # Start local static server on random free port
    httpd = socketserver.TCPServer(("127.0.0.1", 0), DualRootHandler)
    port = httpd.server_address[1]
    srv_thread = threading.Thread(target=httpd.serve_forever, daemon=True)
    srv_thread.start()

    t0 = time.time()
    print(f"Rendering Video 1 ({W}x{H} @{FPS}fps, {n_frames} frames, {total_dur:.2f}s) on port {port}...", flush=True)

    ffmpeg_cmd = [
        "ffmpeg", "-y", "-v", "error",
        "-f", "image2pipe", "-vcodec", "mjpeg", "-r", str(FPS), "-i", "pipe:0",
        "-i", str(audio_m4a),
        "-map", "0:v:0", "-map", "1:a:0",
        "-vf", "scale=in_range=full:out_range=tv,format=yuv420p",
        "-c:v", "libx264", "-profile:v", "high", "-crf", "15", "-preset", "medium", "-pix_fmt", "yuv420p",
        "-color_range", "tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
        "-c:a", "copy",
        "-movflags", "+faststart", "-shortest",
        str(out_mp4),
    ]
    proc = subprocess.Popen(ffmpeg_cmd, stdin=subprocess.PIPE)
    assert proc.stdin is not None

    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(
                headless=True,
                executable_path=r"C:\Program Files\Google\Chrome\Application\chrome.exe",
                args=[
                    "--use-gl=angle",
                    "--enable-webgl",
                    "--ignore-gpu-blocklist",
                    "--hide-scrollbars",
                    "--disable-background-timer-throttling",
                ],
            )
            page = browser.new_page(viewport={"width": W, "height": H}, device_scale_factor=1)
            page.on("pageerror", lambda err: print("PAGEERROR:", err, flush=True))
            page.on("console", lambda msg: print("CONSOLE:", msg.type, msg.text, flush=True) if msg.type == "error" else None)
            page.goto(f"http://127.0.0.1:{port}/v1_studio_3d.html", wait_until="networkidle")
            page.wait_for_function("window.__READY === true", timeout=60000)

            for f in range(n_frames):
                ts = f / float(FPS)
                page.evaluate("window.__setTime", ts)
                jpg = page.screenshot(type="jpeg", quality=95)
                proc.stdin.write(jpg)
                if f > 0 and f % 200 == 0:
                    el = time.time() - t0
                    fps_eff = f / max(el, 0.1)
                    print(f"  V1 progress: {f}/{n_frames} ({100*f/n_frames:.0f}%) | {fps_eff:.1f} f/s", flush=True)

            browser.close()
    finally:
        proc.stdin.close()
        rc = proc.wait()
        httpd.shutdown()
        if rc != 0:
            raise RuntimeError(f"FFmpeg exited with code {rc}")

    qc_jpg = QA_DIR / "01_nb3_studio_launch_qc.jpg"
    build_qc_sheet(out_mp4, qc_jpg)
    print("V1 COMPLETE:", json.dumps({
        "output": str(out_mp4),
        "qc": str(qc_jpg),
        "duration_s": round(probe_duration(out_mp4), 3),
        "size_mb": round(out_mp4.stat().st_size / (1024 * 1024), 2),
        "elapsed_s": round(time.time() - t0, 1),
    }, indent=2), flush=True)


if __name__ == "__main__":
    main()
