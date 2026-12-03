#!/usr/bin/env python3
"""Reference-Locked Cinema Generator via VPS1 Sovereign Engine (:5951).

Solves spatial continuity completely:
1) `generate_image`: Generates photorealistic Nano Banana Pro (`nano-banana-pro`)
   camera-angle keyframes conditioned on a single Master Room Anchor (`referenceImages`)
   so EVERY shot stays inside the exact same physical room, lighting, and props.
2) `generate_video_i2v`: Generates Omni 1.2 Flash (`omni-1.2-flash`) I2V clips anchored
   to each verified keyframe (`startFrame`) so actors animate cleanly from frame 0
   inside the locked room geometry.
"""
from __future__ import annotations

import argparse
import base64
import concurrent.futures
import json
import subprocess
import sys
import threading
import time
from pathlib import Path
from typing import Any

VPS_HOST = "65.108.6.149"
REMOTE_REF_DIR = "/var/lib/veoforge-node/mvf_refs"
_STAGE_LOCK = threading.Lock()
_STAGED_CACHE: dict[tuple[str, int], str] = {}


def _ssh(cmd: str, timeout_s: int = 60, retries: int = 3, input_bytes: bytes | None = None) -> subprocess.CompletedProcess[Any]:
    last_err: Exception | None = None
    for attempt in range(retries):
        try:
            if input_bytes is not None:
                return subprocess.run(
                    [
                        "ssh", "-o", "BatchMode=yes", "-o", "ConnectTimeout=25",
                        "-o", "ServerAliveInterval=12", "-o", "ServerAliveCountMax=4",
                        VPS_HOST, cmd,
                    ],
                    input=input_bytes,
                    capture_output=True,
                    timeout=timeout_s,
                    check=True,
                )
            return subprocess.run(
                [
                    "ssh", "-o", "BatchMode=yes", "-o", "ConnectTimeout=25",
                    "-o", "ServerAliveInterval=12", "-o", "ServerAliveCountMax=4",
                    VPS_HOST, cmd,
                ],
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=timeout_s,
            )
        except Exception as e:
            last_err = e
            if attempt + 1 < retries:
                time.sleep(3.0 * (attempt + 1))
    assert last_err is not None
    raise last_err


def _run_vps_python(py_code: str, timeout_s: int = 360) -> subprocess.CompletedProcess[str]:
    b64 = base64.b64encode(py_code.encode("utf-8")).decode("ascii")
    return subprocess.run(
        [
            "ssh", "-n", "-o", "BatchMode=yes", "-o", "ConnectTimeout=25",
            "-o", "ServerAliveInterval=10", "-o", "ServerAliveCountMax=4",
            VPS_HOST, f"echo {b64} | base64 -d | python3 -",
        ],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=timeout_s,
    )


def _clean_watermark_crop(local_img: Path, crop_pct: float = 0.015) -> Path:
    """Surgically remove Nano Banana Pro bottom-right sparkle / 'AI' corner badge via smooth
    local neighbor interpolation (preserving 98.5% of cinema composition with zero watermark pixels!).
    """
    from PIL import Image
    import numpy as np

    out_clean = local_img.parent / f".clean_{local_img.stem}.png"
    im = Image.open(local_img).convert("RGB")
    arr = np.asarray(im, dtype=np.float32).copy()
    h, w, _ = arr.shape

    # Patch both known Nano Banana Pro corner badge coordinates smoothly from immediate surrounding pixels
    boxes = [
        (int(w * 0.885), int(h * 0.790), int(w * 0.948), int(h * 0.886)),  # Gemini 4-point sparkle
        (int(w * 0.920), int(h * 0.895), int(w * 0.996), int(h * 0.992)),  # 'AI' pill badge
    ]
    for x0, y0, x1, y1 in boxes:
        x0, y0 = max(2, x0), max(2, y0)
        x1, y1 = min(w - 2, x1), min(h - 2, y1)
        bh, bw = y1 - y0, x1 - x0
        if bh <= 2 or bw <= 2:
            continue
        # Sample clean border strips around the badge and bilinearly blend across the patch
        top_strip = arr[max(0, y0 - 8) : y0, x0:x1].mean(axis=0, keepdims=True)
        bot_strip = arr[y1 : min(h, y1 + 8), x0:x1].mean(axis=0, keepdims=True)
        left_strip = arr[y0:y1, max(0, x0 - 8) : x0].mean(axis=1, keepdims=True)
        right_strip = arr[y0:y1, x1 : min(w, x1 + 8)].mean(axis=1, keepdims=True)
        wy = np.linspace(0.0, 1.0, bh, dtype=np.float32)[:, None, None]
        wx = np.linspace(0.0, 1.0, bw, dtype=np.float32)[None, :, None]
        v_interp = top_strip * (1.0 - wy) + bot_strip * wy
        h_interp = left_strip * (1.0 - wx) + right_strip * wx
        # Smooth feather mask so edges merge invisibly into surrounding film grain
        patch = 0.5 * v_interp + 0.5 * h_interp
        # Match subtle local film grain variance from the left strip
        noise_std = float(np.std(arr[y0:y1, max(0, x0 - 12) : x0] - left_strip))
        rng = np.random.default_rng(42)
        patch = patch + rng.normal(0.0, min(3.5, noise_std * 0.65), size=patch.shape).astype(np.float32)
        fy = np.maximum(0.0, np.sin(np.pi * np.linspace(0.0, 1.0, bh, dtype=np.float32)))[:, None]
        fx = np.maximum(0.0, np.sin(np.pi * np.linspace(0.0, 1.0, bw, dtype=np.float32)))[None, :]
        alpha = np.clip((fx * fy) ** 0.35 * 1.4, 0.0, 1.0)[:, :, None]
        arr[y0:y1, x0:x1] = arr[y0:y1, x0:x1] * (1.0 - alpha) + patch * alpha

    clean_im = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))
    if crop_pct > 0:
        dx, dy = int(round(w * crop_pct)), int(round(h * crop_pct))
        clean_im = clean_im.crop((dx, dy, w - dx, h - dy)).resize((w, h), Image.Resampling.LANCZOS)
    clean_im.save(out_clean, format="PNG")
    return out_clean


def stage_ref_on_vps(local_img: Path, strip_watermark: bool = True) -> str:
    """Upload a local reference image in ONE single atomic ssh stdin call (thread-safe + cached)."""
    if not local_img.exists():
        raise FileNotFoundError(f"Reference image not found: {local_img}")
    key = (str(local_img.resolve()), int(local_img.stat().st_mtime_ns))
    with _STAGE_LOCK:
        if key in _STAGED_CACHE:
            return _STAGED_CACHE[key]
        upload_src = _clean_watermark_crop(local_img) if strip_watermark else local_img
        raw_bytes = upload_src.read_bytes()
        remote_path = f"{REMOTE_REF_DIR}/{local_img.stem}_clean.png"
        _ssh(
            f"mkdir -p {REMOTE_REF_DIR} && chmod 755 {REMOTE_REF_DIR} && cat > {remote_path} && chmod 644 {remote_path}",
            timeout_s=60,
            retries=3,
            input_bytes=raw_bytes,
        )
        _STAGED_CACHE[key] = remote_path
        return remote_path


def generate_image(
    name: str,
    prompt: str,
    out_path: Path,
    aspect_ratio: str = "16:9",
    model: str = "nano-banana-pro",
    reference_images: list[Path] | None = None,
    retries: int = 3,
) -> dict[str, Any]:
    if out_path.exists() and out_path.stat().st_size > 25_000:
        return {"ok": True, "name": name, "skipped": True, "local_path": str(out_path)}

    remote_refs = [stage_ref_on_vps(p) for p in (reference_images or [])]
    body: dict[str, Any] = {
        "prompt": prompt,
        "model": model,
        "aspectRatio": aspect_ratio,
        "outputCount": 1,
        "asyncMode": True,
    }
    if remote_refs:
        body["referenceImages"] = remote_refs

    body_b64 = base64.b64encode(json.dumps(body).encode("utf-8")).decode("ascii")
    last: dict[str, Any] = {"ok": False, "name": name, "error": "not_run"}

    for attempt in range(1, retries + 1):
        remote_out = f"/tmp/mvf_img_{name}_{int(time.time())}.png"
        py = f"""
import base64, json, os, re, shutil, sys, time, urllib.request, urllib.error
from pathlib import Path

env_txt = Path("/etc/veoforge-node.env").read_text(errors="replace")
tok = re.search(r"^(?:SOVEREIGN_INTERNAL_SECRET|VEOFLOW_API_TOKEN)=(.+)$", env_txt, re.M).group(1).strip().strip("'\\"")
base = "http://127.0.0.1:5951"
headers = {{"Authorization": f"Bearer {{tok}}", "Content-Type": "application/json"}}
payload = base64.b64decode("{body_b64}")

req = urllib.request.Request(f"{{base}}/internal/v1/image/generate", data=payload, method="POST", headers=headers)
try:
    with urllib.request.urlopen(req, timeout=45) as r:
        sub = json.loads(r.read().decode("utf-8"))
except urllib.error.HTTPError as e:
    print(json.dumps({{"ok": False, "name": "{name}", "http": e.code, "error": e.read().decode(errors="replace")[:400]}}))
    raise SystemExit(0)

jid = sub.get("jobId") or sub.get("taskId")
if not jid:
    print(json.dumps({{"ok": False, "name": "{name}", "error": f"No jobId: {{sub}}"}}))
    raise SystemExit(0)

t0 = time.time()
q = {{}}
while time.time() - t0 < 180:
    time.sleep(4)
    print(".", file=sys.stderr, flush=True)
    try:
        with urllib.request.urlopen(urllib.request.Request(f"{{base}}/internal/v1/jobs/{{jid}}", headers={{"Authorization": f"Bearer {{tok}}"}}), timeout=20) as r:
            q = json.loads(r.read().decode("utf-8"))
    except Exception:
        continue
    job = q.get("job") or q
    st = str(job.get("status", "")).lower()
    if st in ("completed", "succeeded", "failed", "error", "cancelled", "delivery_failed"):
        break

job = q.get("job") or q
st = str(job.get("status", "timeout")).lower()
if st not in ("completed", "succeeded"):
    print(json.dumps({{"ok": False, "name": "{name}", "job_id": jid, "status": st, "error": job.get("error") or q.get("error")}}))
    raise SystemExit(0)

res = job.get("result") or job.get("images") or job.get("image") or {{}}
if isinstance(res, dict) and isinstance(res.get("images"), list) and res["images"]:
    res = res["images"][0]
elif isinstance(res, list) and res:
    res = res[0]

out_file = Path("{remote_out}")
copied = False
if isinstance(res, dict):
    fp = res.get("filePath") or res.get("path") or res.get("localPath")
    if fp and Path(fp).exists() and Path(fp).stat().st_size > 10_000:
        shutil.copy2(fp, out_file)
        copied = True
if not copied:
    url = (res.get("url") or res.get("relativeUrl") or "") if isinstance(res, dict) else (res if isinstance(res, str) else "")
    if url.startswith("/"):
        url = base + url
    if url:
        with urllib.request.urlopen(urllib.request.Request(url, headers={{"Authorization": f"Bearer {{tok}}"}}), timeout=60) as r:
            out_file.write_bytes(r.read())
        copied = out_file.exists() and out_file.stat().st_size > 10_000

if copied:
    b64_img = base64.b64encode(out_file.read_bytes()).decode("ascii")
    nbytes = out_file.stat().st_size
    try:
        out_file.unlink()
    except Exception:
        pass
    print(json.dumps({{"ok": True, "name": "{name}", "profile": job.get("profile"), "bytes": nbytes, "secs": round(time.time()-t0, 1), "image_b64": b64_img}}))
else:
    print(json.dumps({{"ok": False, "name": "{name}", "error": "no_image_found", "raw": str(res)[:300]}}))
"""
        try:
            r = _run_vps_python(py, timeout_s=240)
            lines = [l for l in r.stdout.strip().splitlines() if l.strip()]
            info = json.loads(lines[-1]) if lines else {"ok": False, "stderr": r.stderr[:250]}
        except Exception as e:
            info = {"ok": False, "name": name, "error": str(e)}

        if info.get("ok") and info.get("image_b64"):
            out_path.parent.mkdir(parents=True, exist_ok=True)
            raw_img = base64.b64decode(info.pop("image_b64"))
            tmp = out_path.with_suffix(".part")
            tmp.write_bytes(raw_img)
            tmp.replace(out_path)
            info["local_path"] = str(out_path)
            return info
        last = info
        if attempt < retries:
            print(f"  RETRY IMG {name} ({attempt}/{retries}): {info}", flush=True)
            time.sleep(8)
    return last


def generate_video_i2v(
    name: str,
    prompt: str,
    out_path: Path,
    start_frame: Path | None = None,
    reference_images: list[Path] | None = None,
    aspect_ratio: str = "16:9",
    duration: int = 8,
    model: str = "omni-1.2-flash",
    retries: int = 3,
) -> dict[str, Any]:
    if out_path.exists() and out_path.stat().st_size > 100_000:
        return {"ok": True, "name": name, "skipped": True, "local_path": str(out_path)}

    body: dict[str, Any] = {
        "prompt": prompt,
        "model": model,
        "durationSeconds": duration,
        "aspectRatio": aspect_ratio,
        "useDirectRpcOnly": False if "omni" in model else True,
        "asyncMode": True,
    }
    if start_frame is not None:
        body["startFrame"] = stage_ref_on_vps(start_frame)
    if reference_images:
        body["referenceImages"] = [stage_ref_on_vps(p) for p in reference_images[:3]]

    body_b64 = base64.b64encode(json.dumps(body).encode("utf-8")).decode("ascii")
    last: dict[str, Any] = {"ok": False, "name": name, "error": "not_run"}

    for attempt in range(1, retries + 1):
        remote_mp4 = f"/tmp/mvf_omni/{name}_{int(time.time())}.mp4"
        py = f"""
import base64, json, os, re, shutil, sys, time, urllib.request, urllib.error
from pathlib import Path

Path("/tmp/mvf_omni").mkdir(parents=True, exist_ok=True)
env_txt = Path("/etc/veoforge-node.env").read_text(errors="replace")
tok = re.search(r"^(?:SOVEREIGN_INTERNAL_SECRET|VEOFLOW_API_TOKEN)=(.+)$", env_txt, re.M).group(1).strip().strip("'\\"")
base = "http://127.0.0.1:5951"
headers = {{"Authorization": f"Bearer {{tok}}", "Content-Type": "application/json"}}
payload = base64.b64decode("{body_b64}")

req = urllib.request.Request(f"{{base}}/internal/v1/video/generate", data=payload, method="POST", headers=headers)
try:
    with urllib.request.urlopen(req, timeout=60) as r:
        sub = json.loads(r.read().decode("utf-8"))
except urllib.error.HTTPError as e:
    print(json.dumps({{"ok": False, "name": "{name}", "http": e.code, "error": e.read().decode(errors="replace")[:400]}}))
    raise SystemExit(0)

jid = sub.get("jobId") or sub.get("taskId")
if not jid:
    print(json.dumps({{"ok": False, "name": "{name}", "error": f"No jobId: {{sub}}"}}))
    raise SystemExit(0)

t0 = time.time()
q = {{}}
while time.time() - t0 < 420:
    time.sleep(6)
    print(".", file=sys.stderr, flush=True)
    try:
        with urllib.request.urlopen(urllib.request.Request(f"{{base}}/internal/v1/jobs/{{jid}}", headers={{"Authorization": f"Bearer {{tok}}"}}), timeout=25) as r:
            q = json.loads(r.read().decode("utf-8"))
    except Exception:
        continue
    job = q.get("job") or q
    st = str(job.get("status", "")).lower()
    if st in ("completed", "succeeded", "failed", "error", "cancelled", "uncertain", "delivery_failed"):
        break

job = q.get("job") or q
st = str(job.get("status", "timeout")).lower()
if st not in ("completed", "succeeded"):
    print(json.dumps({{"ok": False, "name": "{name}", "job_id": jid, "status": st, "error": job.get("error") or q.get("error") or "timeout"}}))
    raise SystemExit(0)

res = job.get("result") or job.get("video") or q.get("video") or {{}}
if isinstance(res, list) and res:
    res = res[0]
out_file = Path("{remote_mp4}")
copied = False
if isinstance(res, dict):
    fp = res.get("filePath") or res.get("path") or res.get("localPath")
    if fp and Path(fp).exists() and Path(fp).stat().st_size > 100_000:
        shutil.copy2(fp, out_file)
        copied = True
if not copied:
    url = (res.get("url") or res.get("videoUrl") or res.get("relativeUrl") or "") if isinstance(res, dict) else (res if isinstance(res, str) else "")
    if url.startswith("/"):
        url = base + url
    if url:
        with urllib.request.urlopen(urllib.request.Request(url, headers={{"Authorization": f"Bearer {{tok}}"}}), timeout=120) as r:
            out_file.write_bytes(r.read())
        copied = out_file.exists() and out_file.stat().st_size > 100_000

if copied:
    print(json.dumps({{"ok": True, "name": "{name}", "profile": job.get("profile"), "remote_path": str(out_file), "bytes": out_file.stat().st_size, "secs": round(time.time()-t0, 1)}}), flush=True)
else:
    print(json.dumps({{"ok": False, "name": "{name}", "error": "no_video_file_found", "raw": str(res)[:300]}}), flush=True)
sys.stdout.flush()
sys.stderr.flush()
os._exit(0)
"""
        try:
            r = _run_vps_python(py, timeout_s=360)
            lines = [l for l in r.stdout.strip().splitlines() if l.strip()]
            info = json.loads(lines[-1]) if lines else {"ok": False, "stderr": r.stderr[:250]}
        except Exception as e:
            # Check if remote_mp4 actually completed before an SSH hang!
            try:
                chk = _ssh(f"test -s {remote_mp4} && stat -c%s {remote_mp4} || echo 0", timeout_s=20, retries=2)
                sz = int((chk.stdout or "0").strip().splitlines()[-1])
            except Exception:
                sz = 0
            if sz > 100_000:
                info = {"ok": True, "name": name, "remote_path": remote_mp4, "bytes": sz, "recovered_after_ssh_timeout": True}
            else:
                info = {"ok": False, "name": name, "error": str(e)}

        if info.get("ok"):
            out_path.parent.mkdir(parents=True, exist_ok=True)
            tmp = out_path.with_suffix(".mp4.part")
            for dl_try in range(3):
                try:
                    subprocess.run(
                        ["scp", "-q", "-o", "BatchMode=yes", "-o", "ConnectTimeout=25", f"{VPS_HOST}:{info['remote_path']}", str(tmp)],
                        check=True,
                        timeout=120,
                    )
                    break
                except Exception:
                    if dl_try == 2:
                        raise
                    time.sleep(3)
            tmp.replace(out_path)
            try:
                _ssh(f"rm -f {info['remote_path']}", timeout_s=20, retries=1)
            except Exception:
                pass
            info["local_path"] = str(out_path)
            return info
        last = info
        if attempt < retries:
            print(f"  RETRY VID {name} ({attempt}/{retries}): {str(info.get('error'))[:120]}", flush=True)
            time.sleep(10)
    return last


if __name__ == "__main__":
    print("vps_cinema_gen ready.")
