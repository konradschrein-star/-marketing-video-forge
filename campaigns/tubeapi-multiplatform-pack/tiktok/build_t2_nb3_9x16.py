"""Build T2: TikTok/Reels/Shorts 9:16 (1080x1920) — Nano Banana 3 Vertical 3D 4-Layer RGBA + Ratios + JSON Proof (13.2s, 60fps WebGL)."""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from render_multiplatform import MUSIC_DIR, build_minimal_bed, render_mp_video  # noqa: E402


def main() -> None:
    dur_s = 13.20
    clicks = [
        (0.50, 1220.0), (1.25, 1420.0), (1.90, 1480.0), (2.55, 1540.0), (3.20, 1600.0),
        (4.25, 1320.0), (5.35, 1420.0), (6.45, 1480.0), (7.55, 1540.0), (8.65, 1260.0), (11.00, 1460.0),
    ]
    mix = build_minimal_bed(
        track_wav=MUSIC_DIR / "seedance_sleek_minimal_108bpm.wav",
        dur_s=dur_s,
        start_s=2.0,
        fade_in_s=0.08,
        fade_out_s=0.60,
        clicks_s=clicks,
        whooshes_s=[0.50, 4.25, 8.65],
    )
    render_mp_video(
        html_rel="tiktok/t2_nb3_layers_9x16.html",
        platform_subdir="tiktok",
        out_name="02_tiktok_nb3_4layers_3d_9x16.mp4",
        width=1080,
        height=1920,
        dur_s=dur_s,
        mix_stereo=mix,
        target_lufs=-14.2,
        use_webgl=True,
    )


if __name__ == "__main__":
    main()
