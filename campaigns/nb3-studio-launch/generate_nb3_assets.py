"""Live TubeAPI NB 3 (/v1/images/generations) & Layer Split (/v1/images/layers) asset builder via VPS1 (:5954)."""
from __future__ import annotations

import base64
import json
import subprocess
import sys
from pathlib import Path
from typing import Any

from PIL import Image

VPS_HOST = "65.108.6.149"
BASE = Path(r"C:\Projekte\marketing-video-forge\campaigns\nb3-studio-launch")
ASSETS_DIR = BASE / "nb3_assets"

REMOTE_GEN_PY = r"""
import base64, glob, json, sys, urllib.error, urllib.request

def get_tok():
    for pat in ["/etc/veoforge/*.env", "/opt/veoforge-gateway/.env"]:
        for p in sorted(glob.glob(pat)):
            if "b2b" in p: continue
            for ln in open(p, encoding="utf-8", errors="ignore"):
                for k in ("VEOFLOW_API_TOKEN=", "MASTER_BEARER_TOKEN="):
                    if k in ln and not ln.strip().startswith("#"):
                        v = ln.split(k, 1)[1].strip().strip('"').strip("'")
                        if v: return v
    return ""

def get_gw_base():
    for port in (5952, 5954):
        try:
            with urllib.request.urlopen(f"http://127.0.0.1:{port}/ready", timeout=2) as rr:
                if rr.status == 200:
                    return f"http://127.0.0.1:{port}"
        except Exception:
            pass
    return "https://tubeapi.io"

req_in = json.loads(sys.stdin.buffer.read().decode("utf-8"))
tok = get_tok()
gw = get_gw_base()
hdrs = {"Authorization": f"Bearer {tok}", "Content-Type": "application/json", "User-Agent": "TubeAPI-NB3-Launch/1.0"}
ep = req_in["endpoint"]
body = req_in["body"]

r = urllib.request.Request(f"{gw}{ep}", data=json.dumps(body).encode("utf-8"), headers=hdrs, method="POST")
try:
    with urllib.request.urlopen(r, timeout=240) as resp:
        raw = json.loads(resp.read().decode("utf-8", "replace"))
except urllib.error.HTTPError as e:
    sys.stderr.write(f"HTTP_{e.code}: {e.read().decode('utf-8','replace')[:1000]}\n")
    sys.exit(2)

# Fetch binary URLs locally on VPS1 and return base64 inside JSON envelope
def fetch_b64(url: str) -> str:
    if url.startswith("/"):
        url = gw + url
    req = urllib.request.Request(url, headers={"Authorization": f"Bearer {tok}", "User-Agent": "TubeAPI-NB3-Launch/1.0"})
    with urllib.request.urlopen(req, timeout=120) as rr:
        return base64.b64encode(rr.read()).decode("ascii")

out = {"raw": raw, "files": []}
if ep == "/v1/images/generations":
    for idx, item in enumerate(raw.get("data") or []):
        u = item.get("url")
        if u:
            out["files"].append({"index": idx, "url": u, "b64": fetch_b64(u)})
elif ep == "/v1/images/layers":
    for item in raw.get("layers") or []:
        u = item.get("url")
        if u:
            out["files"].append({
                "index": item.get("index", 0),
                "label": item.get("label", ""),
                "width": item.get("width"),
                "height": item.get("height"),
                "url": u,
                "b64": fetch_b64(u),
            })

sys.stdout.write(json.dumps(out))
"""


def call_vps_endpoint(endpoint: str, body: dict[str, Any]) -> dict[str, Any]:
    py_b64 = base64.b64encode(REMOTE_GEN_PY.encode("utf-8")).decode("ascii")
    payload = json.dumps({"endpoint": endpoint, "body": body}).encode("utf-8")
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
        raise RuntimeError(f"{endpoint} failed (rc={res.returncode}): {res.stderr.decode('utf-8','replace')}")
    return json.loads(res.stdout.decode("utf-8"))


def to_data_uri(img_path: Path, max_side: int = 1600) -> str:
    im = Image.open(img_path).convert("RGB")
    w, h = im.size
    if max(w, h) > max_side:
        s = max_side / float(max(w, h))
        im = im.resize((int(w * s), int(h * s)), Image.Resampling.LANCZOS)
    import io
    buf = io.BytesIO()
    im.save(buf, format="JPEG", quality=92)
    return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode("ascii")


def save_image_and_report(b64_data: str, out_path: Path) -> dict[str, Any]:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    raw = base64.b64decode(b64_data)
    out_path.write_bytes(raw)
    im = Image.open(out_path)
    info = {"path": str(out_path), "size": list(im.size), "mode": im.mode, "bytes": len(raw)}
    if im.mode == "RGBA":
        import numpy as np
        a = np.asarray(im)[:, :, 3]
        info["transparent_pct"] = round(float((a < 16).mean() * 100.0), 1)
    return info


def main() -> None:
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    manifest: dict[str, Any] = {}

    # 1. WORLD A: WWII Normandy Base (16:9 2K) -> Edited Golden Dusk + Spitfires -> 4-Layer RGBA Split!
    ww2_base = ASSETS_DIR / "ww2_base.png"
    if not ww2_base.exists():
        print("[1/6] Generating NB 3 WWII Normandy base (16:9, 2K)...", flush=True)
        res = call_vps_endpoint("/v1/images/generations", {
            "model": "image-3",
            "aspect_ratio": "16:9",
            "resolution": "2k",
            "prompt": (
                "Cinematic painterly historical documentary matte illustration of the Normandy coast at overcast pale grey dawn, "
                "one lone Allied soldier in silhouette standing on a jagged rocky foreground bunker ridge in the lower left, "
                "distant naval landing ships anchored along a misty curving beach in the midground, heavy pale overcast clouds above, "
                "crisp multi-plane depth separation between foreground cliff, midground coast, and distant sky, museum archival oil-and-cinema style, "
                "zero text, zero borders, zero watermark."
            ),
        })
        manifest["ww2_base"] = save_image_and_report(res["files"][0]["b64"], ww2_base)
        print("  OK ww2_base:", manifest["ww2_base"], flush=True)
    else:
        im = Image.open(ww2_base)
        manifest["ww2_base"] = {"path": str(ww2_base), "size": list(im.size), "mode": im.mode}

    ww2_edit = ASSETS_DIR / "ww2_edited.png"
    if not ww2_edit.exists():
        print("[2/6] Editing NB 3 WWII Normandy -> Golden Storm Dusk + Spitfires (image-3 edit)...", flush=True)
        res = call_vps_endpoint("/v1/images/generations", {
            "model": "image-3",
            "aspect_ratio": "16:9",
            "resolution": "2k",
            "image": to_data_uri(ww2_base),
            "prompt": (
                "Keep the exact same rocky foreground cliff ridge, lone Allied soldier silhouette, and curving Normandy shoreline composition, "
                "but dramatically shift the lighting to storm-lit golden amber sunset with dramatic warm sunbeams piercing dark storm clouds, "
                "and add three vintage WWII Spitfire fighter planes flying in crisp formation across the mid-upper sky, rich high-contrast cinema matte painting, zero text."
            ),
        })
        manifest["ww2_edited"] = save_image_and_report(res["files"][0]["b64"], ww2_edit)
        print("  OK ww2_edited:", manifest["ww2_edited"], flush=True)
    else:
        im = Image.open(ww2_edit)
        manifest["ww2_edited"] = {"path": str(ww2_edit), "size": list(im.size), "mode": im.mode}

    ww2_layers_dir = ASSETS_DIR / "ww2_layers"
    if len(list(ww2_layers_dir.glob("layer_*.png"))) < 4:
        print("[3/6] Splitting NB 3 WWII Edited image into 4 native transparent RGBA PNG layers (/v1/images/layers)...", flush=True)
        res = call_vps_endpoint("/v1/images/layers", {
            "image": to_data_uri(ww2_edit, max_side=1920),
            "prompt": "Separate cleanly into 4 depth planes: foreground soldier and rocky cliff ridge, midground coast and ships, Spitfire aircraft formation, and distant golden storm sky background.",
        })
        manifest["ww2_layers"] = []
        for f in res["files"]:
            idx = int(f["index"])
            p = ww2_layers_dir / f"layer_{idx:02d}.png"
            info = save_image_and_report(f["b64"], p)
            info["label"] = f.get("label", f"layer_{idx}")
            manifest["ww2_layers"].append(info)
            print(f"  OK ww2 layer {idx}: {info}", flush=True)

    # 2. WORLD B: Ancient Rome Colosseum (21:9 Ultra-Wide 2K!) -> 4-Layer RGBA Split!
    rome_img = ASSETS_DIR / "rome_21x9.png"
    if not rome_img.exists():
        print("[4/6] Generating NB 3 Ancient Rome ultra-wide 21:9 (2K)...", flush=True)
        res = call_vps_endpoint("/v1/images/generations", {
            "model": "image-3",
            "aspect_ratio": "21:9",
            "resolution": "2k",
            "prompt": (
                "Epic ultra-wide 21:9 historical documentary matte painting of the Ancient Roman Colosseum at glowing amber dusk, "
                "foreground weathered fluted marble column on the left and a solitary Roman centurion standing in silhouette on a stone balcony, "
                "midground towering sandstone arena arches lit by flickering bronze torches, distant warm twilight sky and drifting embers, "
                "distinct multi-plane 3D depth separation, museum archival cinema illustration, zero text."
            ),
        })
        manifest["rome_21x9"] = save_image_and_report(res["files"][0]["b64"], rome_img)
        print("  OK rome_21x9:", manifest["rome_21x9"], flush=True)

    rome_layers_dir = ASSETS_DIR / "rome_layers"
    if len(list(rome_layers_dir.glob("layer_*.png"))) < 4:
        print("[5/6] Splitting Ancient Rome 21:9 into 4 transparent RGBA PNG layers (/v1/images/layers)...", flush=True)
        res = call_vps_endpoint("/v1/images/layers", {
            "image": to_data_uri(rome_img, max_side=1920),
            "prompt": "Separate cleanly into foreground marble column and Roman centurion silhouette, midground Colosseum arches and torches, distant city skyline, and twilight sky.",
        })
        manifest["rome_layers"] = []
        for f in res["files"]:
            idx = int(f["index"])
            p = rome_layers_dir / f"layer_{idx:02d}.png"
            info = save_image_and_report(f["b64"], p)
            info["label"] = f.get("label", f"layer_{idx}")
            manifest["rome_layers"].append(info)
            print(f"  OK rome layer {idx}: {info}", flush=True)

    # 3. WORLD C: 1970s Rainy Noir Detective Bridge (16:9 2K) -> 4-Layer RGBA Split!
    noir_img = ASSETS_DIR / "noir_16x9.png"
    if not noir_img.exists():
        print("[6/6] Generating NB 3 1970s Rainy Noir Detective Bridge (16:9, 2K)...", flush=True)
        res = call_vps_endpoint("/v1/images/generations", {
            "model": "image-3",
            "aspect_ratio": "16:9",
            "resolution": "2k",
            "prompt": (
                "Moody 1970s European true-crime documentary matte painting of a rain-slicked stone bridge at midnight, "
                "foreground dark wrought-iron bridge railing and a solitary detective silhouette in a trench coat and fedora looking over the edge, "
                "midground glowing warm tungsten vintage streetlamps cutting through thick slate-blue river fog, "
                "distant Gothic cathedral spires and moody slate night sky, crisp depth-plane separation, zero text."
            ),
        })
        manifest["noir_16x9"] = save_image_and_report(res["files"][0]["b64"], noir_img)
        print("  OK noir_16x9:", manifest["noir_16x9"], flush=True)

    noir_layers_dir = ASSETS_DIR / "noir_layers"
    if len(list(noir_layers_dir.glob("layer_*.png"))) < 4:
        print("[6b/6] Splitting 1970s Noir Bridge into 4 transparent RGBA PNG layers (/v1/images/layers)...", flush=True)
        res = call_vps_endpoint("/v1/images/layers", {
            "image": to_data_uri(noir_img, max_side=1920),
            "prompt": "Separate cleanly into foreground iron railing and trench-coat detective silhouette, midground glowing streetlamps and cobblestone bridge, distant foggy city spires, and slate night sky.",
        })
        manifest["noir_layers"] = []
        for f in res["files"]:
            idx = int(f["index"])
            p = noir_layers_dir / f"layer_{idx:02d}.png"
            info = save_image_and_report(f["b64"], p)
            info["label"] = f.get("label", f"layer_{idx}")
            manifest["noir_layers"].append(info)
            print(f"  OK noir layer {idx}: {info}", flush=True)

    man_path = ASSETS_DIR / "nb3_assets_manifest.json"
    man_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(f"\nALL NB 3 REAL ASSETS + 12 TRANSPARENT RGBA LAYERS READY -> {man_path}", flush=True)


if __name__ == "__main__":
    main()
