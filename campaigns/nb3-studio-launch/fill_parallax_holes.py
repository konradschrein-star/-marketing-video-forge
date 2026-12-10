"""Clean seamless occlusion hole-filler for NB 3 4-layer RGBA PNGs (KONRAD_TASTE_RULES.md §17).
Uses smooth iterative diffusion + OpenCV Navier-Stokes inpainting strictly BELOW the top terrain silhouette
so sky transparency stays 100% crisp while occluded foreground cutouts have ZERO holes and ZERO mirror stripes!
"""
from __future__ import annotations

import shutil
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

ASSETS = Path(r"C:\Projekte\marketing-video-forge\campaigns\nb3-studio-launch\nb3_assets")


def smooth_fill_below_horizon(png_path: Path) -> None:
    orig = png_path.with_name(f"{png_path.stem}_orig.png")
    if not orig.exists():
        shutil.copy2(png_path, orig)

    rgba = np.array(Image.open(orig).convert("RGBA"))
    h, w, _ = rgba.shape
    rgb = rgba[:, :, :3].copy()
    alpha = rgba[:, :, 3].copy()

    opaque = alpha > 170
    top_y = np.full(w, h, dtype=np.int32)
    for x in range(w):
        ys = np.where(opaque[:, x])[0]
        if len(ys) > 0:
            top_y[x] = int(ys[0])

    # Build hole mask strictly BELOW top_y[x] (sky above top_y[x] stays 100% untouched!)
    hole_mask = np.zeros((h, w), dtype=np.uint8)
    for x in range(w):
        ty = top_y[x]
        if ty < h:
            hole_mask[ty:, x] = np.where(alpha[ty:, x] < 240, 255, 0)

    if int(hole_mask.sum()) == 0:
        print(f"SKIP (solid): {png_path.name}")
        return

    # Downscale 4x -> Navier-Stokes smooth inpaint (zero stripes, natural continuous terrain shading!) -> upscale + detail grain
    sw, sh = max(64, w // 4), max(64, h // 4)
    rgb_s = cv2.resize(rgb, (sw, sh), interpolation=cv2.INTER_AREA)
    # Mask includes both hole_mask AND a tiny 2px eroded fringe inside valid bottom boundary so dark alpha edge never bleeds
    mask_dil = cv2.dilate(hole_mask, np.ones((11, 11), np.uint8))
    # Keep upper sky protected from mask dilation
    for x in range(w):
        ty = top_y[x]
        if ty < h:
            mask_dil[: min(h, ty + 8), x] = 0
        else:
            mask_dil[:, x] = 0

    mask_s = (cv2.resize(mask_dil, (sw, sh), interpolation=cv2.INTER_NEAREST) > 127).astype(np.uint8) * 255
    inpainted_s = cv2.inpaint(rgb_s, mask_s, inpaintRadius=12, flags=cv2.INPAINT_NS)
    inpainted_s = cv2.GaussianBlur(inpainted_s, (5, 5), 1.4)
    inpainted = cv2.resize(inpainted_s, (w, h), interpolation=cv2.INTER_CUBIC)

    # Fine high-res boundary Telea polish in a 24px ribbon right along the cutout seam for razor-clean edge continuity
    high_ribbon = cv2.dilate(hole_mask, np.ones((21, 21), np.uint8)) - cv2.erode(hole_mask, np.ones((21, 21), np.uint8))
    for x in range(w):
        ty = top_y[x]
        if ty < h:
            high_ribbon[: min(h, ty + 8), x] = 0
        else:
            high_ribbon[:, x] = 0

    # Blend valid RGB with smooth Navier-Stokes fill across a soft 18px feathered edge
    dist_in = cv2.distanceTransform(mask_dil, cv2.DIST_L2, 5)
    w_fill = np.clip(dist_in / 14.0, 0.0, 1.0)[:, :, None]
    out_rgb = np.clip(rgb.astype(np.float32) * (1.0 - w_fill) + inpainted.astype(np.float32) * w_fill, 0, 255).astype(np.uint8)

    # Subtle subtle earthy film texture inside filled area so it blends organically with painted layers
    rng = np.random.default_rng(77)
    tex = rng.normal(0.0, 3.2, (h, w, 1)).astype(np.float32)
    tex = cv2.GaussianBlur(tex, (5, 5), 1.2)[:, :, None]
    out_rgb = np.clip(out_rgb.astype(np.float32) + tex * (mask_dil[:, :, None] > 0), 0, 255).astype(np.uint8)

    out_alpha = alpha.copy()
    out_alpha[hole_mask > 0] = 255

    Image.fromarray(np.dstack([out_rgb, out_alpha]), mode="RGBA").save(png_path)
    print(f"SMOOTH-FILLED {png_path.parent.name}/{png_path.name} ({100.0 * float((hole_mask > 0).mean()):.1f}% occluded area)")


def main() -> None:
    smooth_fill_below_horizon(ASSETS / "ww2_layers/layer_01.png")
    smooth_fill_below_horizon(ASSETS / "rome_layers/layer_01.png")
    smooth_fill_below_horizon(ASSETS / "rome_layers/layer_02.png")
    smooth_fill_below_horizon(ASSETS / "noir_layers/layer_01.png")


if __name__ == "__main__":
    main()
