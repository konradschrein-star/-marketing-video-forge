"""Shared deterministic 60fps multi-aspect (9:16 TikTok/Reels & 1:1 LinkedIn) HTML/WebGL renderer + broadcast audio muxer."""
from __future__ import annotations

import hashlib
import http.server
import json
import math
import shutil
import socketserver
import subprocess
import sys
import tempfile
import threading
import time
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image, ImageDraw
from playwright.sync_api import sync_playwright

sys.path.insert(0, str(Path(r"C:\Projekte\marketing-video-forge\tools")))
from viral_master_lib import (  # noqa: E402
    SR,
    apply_raised_cosine_fades,
    level_rms,
    normalize_lufs_and_mux,
    read_stereo_f64,
)

MP_BASE = Path(r"C:\Projekte\marketing-video-forge\campaigns\tubeapi-multiplatform-pack")
ASSETS6_ROOT = Path(r"C:\Projekte\marketing-video-forge\campaigns\tubeapi-x-native-6pack\assets")
VENDOR_ROOT = Path(r"C:\Projekte\marketing-graphics-forge\vendor")
MUSIC_DIR = Path(r"C:\Projekte\marketing-video-forge\assets\music")
DL_MP_ROOT = Path(r"C:\Users\konra\Downloads\tubeapi_multiplatform_pack")

FPS = 60


class MultiRootHandler(http.server.SimpleHTTPRequestHandler):
    def translate_path(self, path: str) -> str:
        clean = path.split("?", 1)[0].lstrip("/")
        if clean.startswith("vendor/"):
            return str(VENDOR_ROOT / clean[len("vendor/"):])
        if clean.startswith("assets6/"):
            return str(ASSETS6_ROOT / clean[len("assets6/"):])
        return str(MP_BASE / clean)

    def log_message(self, format: str, *args: object) -> None:  # noqa: A002
        return


def synth_ui_tick(freq_hz: float = 1350.0, dur_s: float = 0.022, gain: float = 0.055) -> np.ndarray:
    n = int(round(dur_s * SR))
    t = np.arange(n, dtype=np.float64) / float(SR)
    env = np.exp(-t / 0.0045) * (1.0 - np.exp(-t / 0.0005))
    sig = (np.sin(2.0 * np.pi * freq_hz * t) * 0.72 + np.sin(2.0 * np.pi * (freq_hz * 1.92) * t) * 0.28) * env * gain
    return np.stack([sig, sig], axis=-1)


def synth_soft_whoosh(dur_s: float = 0.34, gain: float = 0.09) -> np.ndarray:
    n = int(round(dur_s * SR))
    t = np.arange(n, dtype=np.float64) / float(SR)
    u = t / dur_s
    env = np.sin(np.pi * u) ** 2
    f_sweep = 160.0 + 360.0 * (u ** 1.4)
    phase = 2.0 * np.pi * np.cumsum(f_sweep) / float(SR)
    sig = (np.sin(phase) * 0.65 + np.sin(phase * 1.5) * 0.35) * env * gain
    return np.stack([sig, sig], axis=-1)


def build_minimal_bed(
    track_wav: Path,
    dur_s: float,
    start_s: float = 2.0,
    fade_in_s: float = 0.12,
    fade_out_s: float = 0.65,
    clicks_s: list[tuple[float, float]] | None = None,
    whooshes_s: list[float] | None = None,
) -> np.ndarray:
    raw = read_stereo_f64(track_wav)
    s0 = int(round(start_s * SR))
    n_tot = int(round(dur_s * SR))
    seg = raw[s0 : s0 + n_tot].copy()
    if len(seg) < n_tot:
        pad = np.zeros((n_tot, 2), dtype=np.float64)
        pad[: len(seg)] = seg
        seg = pad
    seg = level_rms(seg, target_dbfs=-14.4)
    seg = apply_raised_cosine_fades(seg, fade_in_s=fade_in_s, fade_out_s=fade_out_s)
    if clicks_s:
        for ct, freq in clicks_s:
            tk = synth_ui_tick(freq_hz=freq, dur_s=0.024, gain=0.055)
            i0 = int(round(ct * SR))
            n = min(len(tk), n_tot - i0)
            if i0 >= 0 and n > 0:
                seg[i0 : i0 + n] += tk[:n]
    if whooshes_s:
        for wt in whooshes_s:
            wh = synth_soft_whoosh(dur_s=0.36, gain=0.08)
            i0 = int(round(wt * SR))
            n = min(len(wh), n_tot - i0)
            if i0 >= 0 and n > 0:
                seg[i0 : i0 + n] += wh[:n]
    seg = np.tanh(seg / 0.42) * 0.42
    return seg


def build_qc_sheet(mp4_path: Path, out_jpg: Path, dur_s: float, width: int, height: int, count: int = 16) -> None:
    tiles: list[Image.Image] = []
    if height > width:
        tw, th = 324, 576
        cols = 8 if count >= 16 else 4
    elif width == height:
        tw, th = 420, 420
        cols = 4
    else:
        tw, th = 640, 360
        cols = 4
    stamps = [round(0.15 + (dur_s - 0.35) * (i / max(1, count - 1)), 2) for i in range(count)]
    with tempfile.TemporaryDirectory() as td:
        for i, ts in enumerate(stamps):
            p = Path(td) / f"f{i:02d}.png"
            subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", f"{ts:.3f}", "-i", str(mp4_path), "-frames:v", "1", str(p)], check=True)
            im = Image.open(p).convert("RGB").resize((tw, th), Image.Resampling.LANCZOS)
            d = ImageDraw.Draw(im)
            d.rectangle([0, 0, 146, 26], fill=(8, 9, 10))
            d.text((8, 6), f"#{i+1:02d} t={ts:05.2f}s", fill=(255, 255, 255))
            tiles.append(im)
    rows = int(math.ceil(len(tiles) / cols))
    sheet = Image.new("RGB", (tw * cols, th * rows), (0, 0, 0))
    for i, im in enumerate(tiles):
        sheet.paste(im, ((i % cols) * tw, (i // cols) * th))
    out_jpg.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out_jpg, quality=92)


def render_mp_video(
    html_rel: str,
    platform_subdir: str,
    out_name: str,
    width: int,
    height: int,
    dur_s: float,
    mix_stereo: np.ndarray,
    target_lufs: float = -14.2,
    use_webgl: bool = False,
) -> dict[str, Any]:
    t_start = time.time()
    out_dir = MP_BASE / platform_subdir / "out"
    qa_dir = MP_BASE / platform_subdir / "qa"
    work_dir = MP_BASE / "work"
    dl_dir = DL_MP_ROOT / platform_subdir
    for d in (out_dir, qa_dir, work_dir, dl_dir):
        d.mkdir(parents=True, exist_ok=True)

    out_mp4 = out_dir / out_name
    tmp_vid = work_dir / f"{out_mp4.stem}.silent.mp4"
    n_frames = int(round(dur_s * FPS))

    httpd = socketserver.TCPServer(("127.0.0.1", 0), MultiRootHandler)
    port = httpd.server_address[1]
    threading.Thread(target=httpd.serve_forever, daemon=True).start()

    try:
        args = ["--hide-scrollbars", "--disable-background-timer-throttling"]
        if use_webgl:
            args += ["--use-gl=angle", "--use-angle=swiftshader", "--enable-webgl"]
        with sync_playwright() as p:
            browser = p.chromium.launch(
                headless=True,
                executable_path=r"C:\Program Files\Google\Chrome\Application\chrome.exe",
                args=args,
            )
            page = browser.new_page(viewport={"width": width, "height": height}, device_scale_factor=1)
            page.goto(f"http://127.0.0.1:{port}/{html_rel}", wait_until="networkidle")
            page.wait_for_function("window.__READY === true", timeout=30000)

            cmd = [
                "ffmpeg", "-y", "-v", "error",
                "-f", "image2pipe", "-vcodec", "mjpeg", "-r", str(FPS), "-i", "pipe:0",
                "-vf", "scale=in_range=full:out_range=tv,format=yuv420p",
                "-c:v", "libx264", "-profile:v", "high", "-crf", "14", "-preset", "fast", "-pix_fmt", "yuv420p",
                "-color_range", "tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
                "-an", "-movflags", "+faststart", str(tmp_vid),
            ]
            proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
            assert proc.stdin is not None
            try:
                for f in range(n_frames):
                    page.evaluate("(t) => window.__setTime(t)", f / float(FPS))
                    proc.stdin.write(page.screenshot(type="jpeg", quality=95))
                    if f > 0 and f % 300 == 0:
                        print(f"  [{out_mp4.stem}] {f}/{n_frames} ({100*f/n_frames:.0f}%)", flush=True)
            finally:
                proc.stdin.close()
                rc = proc.wait()
                if rc != 0:
                    raise RuntimeError(f"ffmpeg failed ({rc}) for {out_name}")
            browser.close()
    finally:
        httpd.shutdown()

    stats = normalize_lufs_and_mux(video_silent=tmp_vid, mix_stereo=mix_stereo, out_mp4=out_mp4, target_lufs=target_lufs)
    tmp_vid.unlink(missing_ok=True)

    aud_mp3 = qa_dir / f"{out_mp4.stem}_audition.mp3"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(out_mp4), "-vn", "-c:a", "libmp3lame", "-b:a", "192k", str(aud_mp3)], check=True)
    qc_jpg = qa_dir / f"{out_mp4.stem}_qc.jpg"
    build_qc_sheet(out_mp4, qc_jpg, dur_s, width, height, count=16)

    dl_mp4 = dl_dir / out_name
    shutil.copy2(out_mp4, dl_mp4)
    sha = hashlib.sha256(out_mp4.read_bytes()).hexdigest()[:16]
    stats["sha256"] = sha
    stats["qc_jpg"] = str(qc_jpg)
    stats["aud_mp3"] = str(aud_mp3)
    stats["dl_mp4"] = str(dl_mp4)
    print(f"DONE {out_name} ({width}x{height}) in {time.time()-t_start:.1f}s | {json.dumps(stats)}", flush=True)
    return stats
