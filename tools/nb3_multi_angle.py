"""Gen 12 Multi-Angle Reference-Locked Cinematography Generator (`tools/nb3_multi_angle.py`).

Implements KONRAD_TASTE_RULES §41:
How to maintain 100% environment, lighting, wardrobe, and character consistency across multiple
cinematic camera angles (Wide, OTS A, Reverse OTS B, Side Reaction Close-Up, Prop/UI Insert):
  1. Start from ONE locked Master Establishing Plate (and optional close-up character sheets).
  2. Call TubeAPI NB 3 Image Editing (`POST /v1/images/generations`, `model: "image-3"`, up to 14 refs)
     with explicit camera-reposition prompts referencing the locked master plate and enforcing the
     180-degree screen-direction rule.
  3. Build a side-by-side contact sheet so every angle is visually inspected for 100% room & cast
     continuity BEFORE spending compute on video generation.

Environment:
  Set `TUBEAPI_QC_SSH_HOST` to the TubeAPI VPS host (never hardcode IPs in source!).

Usage:
  python tools/nb3_multi_angle.py --spec angles.json --out-dir portraits_angles --sheet angles_qc.jpg
"""
from __future__ import annotations

import argparse
import base64
import io
import json
import os
import subprocess
import sys
from pathlib import Path
from typing import Any

from PIL import Image, ImageDraw

VPS_HOST = os.environ.get("TUBEAPI_QC_SSH_HOST", "").strip()

REMOTE_NB3_PY = r"""
import base64, glob, json, sys, urllib.error, urllib.request

def get_tok():
    for pat in ["/etc/veoforge/*.env", "/opt/veoforge-gateway/.env"]:
        for p in sorted(glob.glob(pat)):
            if "b2b" in p:
                continue
            for ln in open(p, encoding="utf-8", errors="ignore"):
                for k in ("VEOFLOW_API_TOKEN=", "MASTER_BEARER_TOKEN="):
                    if k in ln and not ln.strip().startswith("#"):
                        v = ln.split(k, 1)[1].strip().strip('"').strip("'")
                        if v:
                            return v
    return ""

def get_gw():
    for port in (5952, 5954):
        try:
            with urllib.request.urlopen(f"http://127.0.0.1:{port}/ready", timeout=2) as r:
                if r.status == 200:
                    return f"http://127.0.0.1:{port}"
        except Exception:
            pass
    return "http://127.0.0.1:5954"

req_in = json.loads(sys.stdin.buffer.read().decode("utf-8"))
tok, gw = get_tok(), get_gw()
hdrs = {"Authorization": f"Bearer {tok}", "Content-Type": "application/json", "User-Agent": "TubeAPI-NB3-MultiAngle/1.0"}
body = req_in["body"]

r = urllib.request.Request(f"{gw}/v1/images/generations", data=json.dumps(body).encode("utf-8"), headers=hdrs, method="POST")
try:
    with urllib.request.urlopen(r, timeout=240) as resp:
        raw = json.loads(resp.read().decode("utf-8", "replace"))
except urllib.error.HTTPError as e:
    sys.stderr.write(f"HTTP_{e.code}: {e.read().decode('utf-8','replace')[:1000]}\n")
    sys.exit(2)

files = []
for idx, item in enumerate(raw.get("data") or []):
    u = item.get("url")
    if u:
        full_u = (gw + u) if u.startswith("/") else u
        with urllib.request.urlopen(urllib.request.Request(full_u, headers={"Authorization": f"Bearer {tok}", "User-Agent": "TubeAPI-NB3-MultiAngle/1.0"}), timeout=120) as rr:
            files.append({"index": idx, "url": u, "b64": base64.b64encode(rr.read()).decode("ascii")})
    elif item.get("b64_json"):
        files.append({"index": idx, "url": "", "b64": item["b64_json"]})

sys.stdout.write(json.dumps({"files": files}))
"""


def to_data_uri(img_path: Path, max_side: int = 1536) -> str:
    im = Image.open(img_path).convert("RGB")
    w, h = im.size
    if max(w, h) > max_side:
        s = max_side / float(max(w, h))
        im = im.resize((int(w * s), int(h * s)), Image.Resampling.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, format="JPEG", quality=92)
    return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode("ascii")


def call_nb3_edit(prompt: str, ref_paths: list[Path], aspect_ratio: str = "16:9", resolution: str = "2k") -> bytes:
    if not VPS_HOST:
        raise RuntimeError("Set TUBEAPI_QC_SSH_HOST env var before calling nb3_multi_angle.py")
    body: dict[str, Any] = {
        "model": "image-3",
        "aspect_ratio": aspect_ratio,
        "resolution": resolution,
        "prompt": prompt,
    }
    if len(ref_paths) == 1:
        body["image"] = to_data_uri(ref_paths[0])
    elif len(ref_paths) > 1:
        body["images"] = [to_data_uri(p) for p in ref_paths[:14]]
        body["image"] = body["images"][0]

    py_b64 = base64.b64encode(REMOTE_NB3_PY.encode("utf-8")).decode("ascii")
    payload = json.dumps({"body": body}).encode("utf-8")
    res = subprocess.run(
        [
            "ssh", "-o", "BatchMode=yes", "-o", "ConnectTimeout=10", "-o", "ServerAliveInterval=20",
            f"root@{VPS_HOST}",
            f"python3 -c \"import base64; exec(base64.b64decode('{py_b64}').decode('utf-8'))\"",
        ],
        input=payload,
        capture_output=True,
        timeout=300,
    )
    if res.returncode != 0:
        raise RuntimeError(f"NB3 failed (rc={res.returncode}): {res.stderr.decode('utf-8', 'replace')}")
    data = json.loads(res.stdout.decode("utf-8"))
    if not data.get("files"):
        raise RuntimeError(f"NB3 returned 0 images: {data}")
    return base64.b64decode(data["files"][0]["b64"])


def build_contact_sheet(paths: list[tuple[str, Path]], out_jpg: Path) -> None:
    tiles: list[Image.Image] = []
    for label, p in paths:
        im = Image.open(p).convert("RGB").resize((640, 360), Image.Resampling.LANCZOS)
        d = ImageDraw.Draw(im)
        d.rectangle([0, 0, 290, 30], fill=(0, 0, 0))
        d.text((8, 6), label, fill=(255, 255, 255))
        tiles.append(im)
    cols = min(3, len(tiles)) if len(tiles) <= 6 else 4
    rows = (len(tiles) + cols - 1) // cols
    sheet = Image.new("RGB", (640 * cols, 360 * rows), (12, 12, 14))
    for i, im in enumerate(tiles):
        sheet.paste(im, ((i % cols) * 640, (i // cols) * 360))
    out_jpg.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out_jpg, quality=92)


def main() -> None:
    ap = argparse.ArgumentParser(description="Generate reference-locked multi-angle camera plates via TubeAPI NB 3")
    ap.add_argument("--spec", type=Path, required=True)
    ap.add_argument("--out-dir", type=Path, required=True)
    ap.add_argument("--sheet", type=Path, required=True)
    ap.add_argument("--force", action="store_true")
    args = ap.parse_args()

    spec = json.loads(args.spec.read_text(encoding="utf-8"))
    args.out_dir.mkdir(parents=True, exist_ok=True)
    saved: list[tuple[str, Path]] = []

    for item in spec:
        name = item["name"]
        out_p = args.out_dir / f"{name}.jpg"
        if item.get("copy_from"):
            src = Path(item["copy_from"])
            Image.open(src).convert("RGB").save(out_p, format="JPEG", quality=94)
            print(f"  [ANCHOR] {name} -> {out_p}", flush=True)
        elif out_p.is_file() and not args.force:
            print(f"  [CACHED] {name} -> {out_p}", flush=True)
        else:
            refs = [Path(r) for r in item.get("refs", [])]
            print(f"  [NB3] Generating {name} (refs={len(refs)})...", flush=True)
            raw = call_nb3_edit(
                prompt=item["prompt"],
                ref_paths=refs,
                aspect_ratio=item.get("aspect_ratio", "16:9"),
                resolution=item.get("resolution", "2k"),
            )
            im = Image.open(io.BytesIO(raw)).convert("RGB")
            im.save(out_p, format="JPEG", quality=94)
            print(f"  [OK] {name}: {im.size[0]}x{im.size[1]} -> {out_p}", flush=True)
        saved.append((name, out_p))

    build_contact_sheet(saved, args.sheet)
    print(f"CONTACT SHEET -> {args.sheet}", flush=True)


if __name__ == "__main__":
    main()
