"""Build V1: Obliterated Qwen Live Side-by-Side Refusal vs. Streaming Proof (18.0s, 60fps)."""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from render_common import MUSIC_DIR, build_minimal_bed, render_html_video  # noqa: E402


def main() -> None:
    dur_s = 14.60
    clicks = [
        (0.40, 740.0),   # Low muted thud on REFUSED #1
        (4.56, 1380.0),  # Prompt #2 switch
        (4.95, 740.0),   # Low muted thud on REFUSED #2
        (9.12, 1280.0),  # OpenAI SDK cut
        (9.80, 1620.0),  # Crisp 2-line diff swap into TubeAPI!
        (12.22, 1440.0), # Brand lock
    ]
    mix = build_minimal_bed(
        track_wav=MUSIC_DIR / "seedance_sleek_minimal_108bpm.wav",
        dur_s=dur_s,
        start_s=2.0,
        target_dbfs=-16.5,
        fade_in_s=0.08,
        fade_out_s=0.60,
        clicks_s=clicks,
    )
    render_html_video(
        html_rel="v1_qwen_split.html",
        out_name="01_obliterated_qwen_live_split_16x9.mp4",
        dur_s=dur_s,
        mix_stereo=mix,
        target_lufs=-14.2,
    )


if __name__ == "__main__":
    main()
