"""Render all 4 deterministic 60fps Three.js product-mechanics scenes via headless Chromium WebGL."""
from __future__ import annotations

import http.server
import socketserver
import subprocess
import threading
import time
from pathlib import Path

from playwright.sync_api import sync_playwright

BASE = Path(r"C:\Projekte\marketing-video-forge\campaigns\tubeapi-all-models-edits")
OUT_DIR = BASE / "three_renders"
VENDOR_ROOT = Path(r"C:\Projekte\marketing-graphics-forge\vendor")

W, H, FPS = 1920, 1080, 60

SCENES = [
    ("s0", "s0_video_deck.mp4", 2.20),
    ("s1", "s1_nb3_funnel_ratios.mp4", 2.60),
    ("s2", "s2_4layer_explosion.mp4", 2.00),
    ("s3", "s3_voices_4stems.mp4", 2.60),
    ("s4", "s4_video_qc_scanner.mp4", 2.00),
    ("s5", "s5_unified_hub.mp4", 4.20),
]


class DualHandler(http.server.SimpleHTTPRequestHandler):
    def translate_path(self, path: str) -> str:
        clean = path.split("?", 1)[0].lstrip("/")
        if clean.startswith("vendor/"):
            return str(VENDOR_ROOT / clean[len("vendor/"):])
        return str(BASE / clean)

    def log_message(self, format: str, *args: object) -> None:  # noqa: A002
        return


def main() -> None:
    import sys
    only = set(sys.argv[1:])
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    httpd = socketserver.TCPServer(("127.0.0.1", 0), DualHandler)
    port = httpd.server_address[1]
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(
                headless=True,
                executable_path=r"C:\Program Files\Google\Chrome\Application\chrome.exe",
                args=[
                    "--hide-scrollbars",
                    "--disable-background-timer-throttling",
                    "--use-gl=angle",
                    "--use-angle=swiftshader",
                    "--enable-webgl",
                ],
            )
            page = browser.new_page(viewport={"width": W, "height": H}, device_scale_factor=1)
            page.goto(f"http://127.0.0.1:{port}/three_product_scenes.html", wait_until="networkidle")
            page.wait_for_function("window.__READY === true", timeout=30000)

            for sid, fname, dur in SCENES:
                if only and sid not in only:
                    continue
                t0 = time.time()
                out_mp4 = OUT_DIR / fname
                n_frames = int(round(dur * FPS))
                cmd = [
                    "ffmpeg", "-y", "-v", "error",
                    "-f", "image2pipe", "-vcodec", "mjpeg", "-r", str(FPS), "-i", "pipe:0",
                    "-vf", "scale=in_range=full:out_range=tv,format=yuv420p",
                    "-c:v", "libx264", "-profile:v", "high", "-crf", "14", "-preset", "fast", "-pix_fmt", "yuv420p",
                    "-an", "-movflags", "+faststart", str(out_mp4),
                ]
                proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
                assert proc.stdin is not None
                try:
                    for f in range(n_frames):
                        page.evaluate("([s, t]) => window.__setSceneTime(s, t)", [sid, f / float(FPS)])
                        proc.stdin.write(page.screenshot(type="jpeg", quality=95))
                finally:
                    proc.stdin.close()
                    rc = proc.wait()
                    if rc != 0:
                        raise RuntimeError(f"ffmpeg failed ({rc}) for {fname}")
                print(f"RENDERED {fname} ({n_frames}f @ 60fps) in {time.time()-t0:.1f}s", flush=True)
            browser.close()
    finally:
        httpd.shutdown()


if __name__ == "__main__":
    main()
