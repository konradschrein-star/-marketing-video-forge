"""Render the 60 FPS (1920x1080) Qwen4-35B-A3B-OBLITERATED Colab GPU Hoster AMV Hard Edit,
mux our beat-locked s3lf-d3struct1on + TubeAPI VO audio master, verify loudness & zero clipping,
and generate a 24-frame QC contact sheet + MP3 ear-check.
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

sys.path.insert(0, str(Path(r"C:\Projekte\marketing-video-forge\tools")))
from viral_master_lib import (  # noqa: E402
    SR,
    normalize_lufs_and_mux,
    probe_duration,
    read_stereo_f64,
)

BASE = Path(r"C:\Projekte\marketing-video-forge\campaigns\qwen-35b-colab")
AUDIO_DIR = BASE / "audio"
OUT_DIR = BASE / "out"
QA_DIR = BASE / "qa"
VENDOR_ROOT = Path(r"C:\Projekte\marketing-graphics-forge\vendor")

W = 1920
H = 1080
FPS = 60  # TRUE 60 FPS matching Konrad's reference edit!
OUT_MP4 = OUT_DIR / "01_qwen4_35b_colab_hoster_hard_edit_16x9.mp4"


class DualRootHandler(http.server.SimpleHTTPRequestHandler):
    def translate_path(self, path: str) -> str:
        clean = path.split("?", 1)[0].lstrip("/")
        if clean.startswith("vendor/"):
            return str(VENDOR_ROOT / clean[len("vendor/") :])
        return str(BASE / clean)

    def log_message(self, format: str, *args: object) -> None:  # noqa: A002
        return


def build_qc_sheet(mp4_path: Path, out_jpg: Path) -> None:
    dur = probe_duration(mp4_path)
    stamps = [
        0.22, 0.90, 2.50, 3.60, 4.55, 5.20,
        5.95, 6.45, 6.72, 7.45, 8.15, 8.85,
        9.55, 10.20, 10.85, 11.50, 12.25, 12.85,
        13.55, 14.15, 14.65, 14.95, 15.25, 15.65,
    ]
    stamps = [min(dur - 0.05, s) for s in stamps]
    tiles: list[Image.Image] = []
    with tempfile.TemporaryDirectory() as td:
        for i, ts in enumerate(stamps):
            p = Path(td) / f"f{i:02d}.png"
            subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", f"{ts:.3f}", "-i", str(mp4_path), "-frames:v", "1", str(p)], check=True)
            im = Image.open(p).convert("RGB").resize((480, 270), Image.Resampling.LANCZOS)
            d = ImageDraw.Draw(im)
            d.rectangle([0, 0, 118, 26], fill=(0, 0, 0))
            d.text((6, 6), f"t={ts:05.2f}s", fill=(255, 255, 255))
            tiles.append(im)
    sheet = Image.new("RGB", (480 * 6, 270 * 4), (0, 0, 0))
    for i, im in enumerate(tiles):
        sheet.paste(im, ((i % 6) * 480, (i // 6) * 270))
    out_jpg.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out_jpg, quality=92)


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    QA_DIR.mkdir(parents=True, exist_ok=True)

    mix = read_stereo_f64(AUDIO_DIR / "qwen_hard_master_audio.wav")
    dur_s = len(mix) / float(SR)
    n_frames = int(round(dur_s * FPS))
    print(f"Rendering Qwen4-35B Hard Edit: {dur_s:.3f}s @ {FPS}fps = {n_frames} frames...", flush=True)

    httpd = socketserver.TCPServer(("127.0.0.1", 0), DualRootHandler)
    port = httpd.server_address[1]
    threading.Thread(target=httpd.serve_forever, daemon=True).start()

    tmp_vid = OUT_MP4.with_suffix(".silent.mp4")
    t0 = time.time()
    cmd = [
        "ffmpeg", "-y", "-v", "error",
        "-f", "image2pipe", "-vcodec", "mjpeg", "-r", str(FPS), "-i", "pipe:0",
        "-vf", "scale=in_range=full:out_range=tv,format=yuv420p",
        "-c:v", "libx264", "-profile:v", "high", "-crf", "14", "-preset", "medium", "-pix_fmt", "yuv420p",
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
                args=[
                    "--hide-scrollbars",
                    "--disable-background-timer-throttling",
                    "--enable-webgl",
                    "--ignore-gpu-blocklist",
                ],
            )
            page = browser.new_page(viewport={"width": W, "height": H}, device_scale_factor=1)
            page.on("pageerror", lambda err: print("PAGE_ERROR:", err, flush=True))
            page.goto(f"http://127.0.0.1:{port}/qwen_amv_hard_edit.html", wait_until="networkidle")
            page.wait_for_function("window.__READY === true", timeout=30000)

            for f in range(n_frames):
                page.evaluate("window.__setTime", f / float(FPS))
                proc.stdin.write(page.screenshot(type="jpeg", quality=94))
                if f > 0 and f % 180 == 0:
                    print(f"  Frame {f}/{n_frames} ({100.0 * f / n_frames:.0f}%) [{time.time()-t0:.1f}s]", flush=True)
            browser.close()
    finally:
        proc.stdin.close()
        rc = proc.wait()
        httpd.shutdown()
        if rc != 0:
            raise RuntimeError(f"FFmpeg encode failed ({rc})")

    # Hard phonk edit master loudness (-12.5 LUFS, TP <= -1.0 dBTP)
    stats = normalize_lufs_and_mux(video_silent=tmp_vid, mix_stereo=mix, out_mp4=OUT_MP4, target_lufs=-12.5)
    tmp_vid.unlink(missing_ok=True)

    qc_jpg = QA_DIR / "qwen_35b_hard_edit_qc.jpg"
    build_qc_sheet(OUT_MP4, qc_jpg)

    aud_mp3 = QA_DIR / "qwen_35b_hard_edit_final_audition.mp3"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(OUT_MP4), "-vn", "-c:a", "libmp3lame", "-b:a", "192k", str(aud_mp3)], check=True)

    print(f"DONE in {time.time()-t0:.1f}s | {json.dumps({'stats': stats, 'qc': str(qc_jpg), 'mp3': str(aud_mp3)}, indent=2)}", flush=True)


if __name__ == "__main__":
    main()
