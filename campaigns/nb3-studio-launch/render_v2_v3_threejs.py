"""Render Three.js WebGL visual segments for Video 2 (4.8s dark edit-suite cutaway) & Video 3 (26.2s 3-world 3D flight)."""
from __future__ import annotations

import http.server
import socketserver
import subprocess
import threading
import time
from pathlib import Path

from playwright.sync_api import sync_playwright

BASE = Path(r"C:\Projekte\marketing-video-forge\campaigns\nb3-studio-launch")
WORK_DIR = BASE / "master_work"
VENDOR_ROOT = Path(r"C:\Projekte\marketing-graphics-forge\vendor")

W, H, FPS = 1920, 1080, 30


class DualRootHandler(http.server.SimpleHTTPRequestHandler):
    def translate_path(self, path: str) -> str:
        clean = path.split("?", 1)[0].lstrip("/")
        if clean.startswith("vendor/"):
            return str(VENDOR_ROOT / clean[len("vendor/"):])
        return str(BASE / clean)

    def log_message(self, format: str, *args: object) -> None:  # noqa: A002
        return


def render_html_video(page, port: int, html_name: str, dur_s: float, out_mp4: Path) -> None:
    n_frames = int(round(dur_s * FPS))
    out_mp4.parent.mkdir(parents=True, exist_ok=True)
    proc = subprocess.Popen(
        [
            "ffmpeg", "-y", "-v", "error",
            "-f", "image2pipe", "-vcodec", "mjpeg", "-r", str(FPS), "-i", "pipe:0",
            "-an", "-c:v", "libx264", "-profile:v", "high", "-crf", "15", "-preset", "medium", "-pix_fmt", "yuv420p",
            str(out_mp4),
        ],
        stdin=subprocess.PIPE,
    )
    assert proc.stdin is not None
    t0 = time.time()
    page.goto(f"http://127.0.0.1:{port}/{html_name}", wait_until="networkidle")
    page.wait_for_function("window.__READY === true", timeout=30000)
    try:
        for f in range(n_frames):
            page.evaluate("window.__setTime", f / float(FPS))
            proc.stdin.write(page.screenshot(type="jpeg", quality=95))
            if f > 0 and f % 200 == 0:
                print(f"  {html_name}: {f}/{n_frames} ({100*f/n_frames:.0f}%)", flush=True)
    finally:
        proc.stdin.close()
        rc = proc.wait()
        if rc != 0:
            raise RuntimeError(f"FFmpeg rc={rc}")
    print(f"DONE {out_mp4.name} ({dur_s:.2f}s) in {time.time()-t0:.1f}s", flush=True)


def main() -> None:
    httpd = socketserver.TCPServer(("127.0.0.1", 0), DualRootHandler)
    port = httpd.server_address[1]
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(
                headless=True,
                executable_path=r"C:\Program Files\Google\Chrome\Application\chrome.exe",
                args=["--use-gl=angle", "--enable-webgl", "--ignore-gpu-blocklist", "--hide-scrollbars"],
            )
            page = browser.new_page(viewport={"width": W, "height": H}, device_scale_factor=1)
            page.on("pageerror", lambda err: print("PAGEERROR:", err, flush=True))
            render_html_video(page, port, "v2_monitor_cutaway.html", 4.80, WORK_DIR / "v2_monitor_cutaway.mp4")
            render_html_video(page, port, "v3_three_worlds_3d.html", 26.20, WORK_DIR / "v3_three_worlds_3d.mp4")
            browser.close()
    finally:
        httpd.shutdown()


if __name__ == "__main__":
    main()
