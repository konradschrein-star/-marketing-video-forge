"""Build T1: TikTok/Reels/Shorts 9:16 (1080x1920) — Obliterated Qwen Vertical Split + 3-Line SDK Diff (13.4s, 60fps)."""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from render_multiplatform import MUSIC_DIR, build_minimal_bed, render_mp_video  # noqa: E402


def main() -> None:
    dur_s = 13.40
    clicks = [
        (0.35, 860.0),   # Case 1 REFUSED hit
        (3.55, 1520.0),  # Case 1 200 OK complete
        (4.00, 1280.0),  # Case 2 start
        (4.35, 860.0),   # Case 2 REFUSED hit
        (7.65, 1520.0),  # Case 2 200 OK complete
        (8.10, 1340.0),  # SDK diff card cut
        (8.82, 1620.0),  # 3-line swap to tubeapi.io/v1!
        (11.40, 1400.0), # Brand lock
    ]
    mix = build_minimal_bed(
        track_wav=MUSIC_DIR / "seedance_sleek_minimal_108bpm.wav",
        dur_s=dur_s,
        start_s=2.0,
        fade_in_s=0.08,
        fade_out_s=0.60,
        clicks_s=clicks,
        whooshes_s=[8.10],
    )
    render_mp_video(
        html_rel="tiktok/t1_qwen_split_9x16.html",
        platform_subdir="tiktok",
        out_name="01_tiktok_obliterated_qwen_split_9x16.mp4",
        width=1080,
        height=1920,
        dur_s=dur_s,
        mix_stereo=mix,
        target_lufs=-14.2,
    )


if __name__ == "__main__":
    main()
