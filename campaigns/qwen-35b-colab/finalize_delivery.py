"""Sync Qwen4-35B Hard Edit to Downloads, clean nested repo, update campaign_ledger.json, and verify SECRET_HITS=0."""
from __future__ import annotations

import json
import re
import shutil
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(r"C:\Projekte\marketing-video-forge")
DL = Path(r"C:\Users\konra\Downloads")


def main() -> None:
    # 1. Copy Qwen4-35B Hard Edit to Downloads
    dst_dir = DL / "qwen4_35b_colab_hoster"
    dst_dir.mkdir(parents=True, exist_ok=True)
    shutil.copy2(
        ROOT / "campaigns/qwen-35b-colab/out/01_qwen4_35b_colab_hoster_hard_edit_16x9.mp4",
        dst_dir / "01_qwen4_35b_colab_hoster_hard_edit_16x9.mp4",
    )

    # 2. Remove cloned third-party repo directory so marketing-video-forge stays clean with zero nested .git
    repo_dir = ROOT / "campaigns/qwen-35b-colab/repo"
    if repo_dir.exists():
        shutil.rmtree(repo_dir, ignore_errors=True)

    # 3. Verify all 4 Downloads folders
    for folder in ("nb3_studio_launch", "tubeapi_song_gen", "tubeapi_footage_analysis", "qwen4_35b_colab_hoster"):
        p = DL / folder
        print(f"=== Downloads\\{folder} ===")
        if p.exists():
            for f in sorted(p.iterdir()):
                if f.is_file():
                    print(f"  {f.name:54s} {f.stat().st_size / 1_048_576:6.2f} MB")

    # 4. Update campaign_ledger.json
    ledger_path = ROOT / "campaign_ledger.json"
    ledger = json.loads(ledger_path.read_text(encoding="utf-8")) if ledger_path.exists() else {"campaigns": []}
    now_iso = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    new_entries = [
        {
            "id": "ps2-billionaire-dramas-2026-12-10",
            "date": now_iso,
            "format": "PlayStation 2 / Mafia City / Billionaire Drama CGI Cutscene (Recurring Cast: Vito, Rico, Sloane)",
            "audio_policy": "ZERO synthetic white/Gaussian room-air noise; pure Demucs-isolated dialogue (-62 to -68 dBFS floor) + real product cutaways + pure-tonal Boss end-card hit",
            "deliverables": [
                {"name": "02_nb3_studio_drama_16x9.mp4", "path": "campaigns/nb3-studio-launch/out/02_nb3_studio_drama_16x9.mp4", "dur_s": 46.03, "lufs": -14.40, "p10_floor_dbfs": -64.78},
                {"name": "02_tubeapi_song_gen_drama_16x9.mp4", "path": "campaigns/tubeapi-song-gen/out/02_tubeapi_song_gen_drama_16x9.mp4", "dur_s": 42.70, "lufs": -14.15, "p10_floor_dbfs": -66.32, "gemini_score": 8.8},
                {"name": "02_tubeapi_footage_analysis_drama_16x9.mp4", "path": "campaigns/tubeapi-footage-analysis/out/02_tubeapi_footage_analysis_drama_16x9.mp4", "dur_s": 42.57, "lufs": -14.09, "p10_floor_dbfs": -68.75, "gemini_score": 9.2},
            ],
        },
        {
            "id": "qwen4-35b-colab-hoster-hard-edit-2026-12-10",
            "date": now_iso,
            "repo": "https://github.com/konradschrein-star/qwen-35b-hoster-on-colab-gpus",
            "format": "60fps AMV / Phonk Hard Edit (Monochrome-Sepia Manga + Three.js 3D GPU Monolith & Router + Tri-Panel Split + Solid-White B&W Manga Ending)",
            "music_stored": [
                "assets/music/s3lf_d3struct1on_kenyyy_ref.wav",
                "assets/music/s3lf_d3struct1on_instrumental.wav",
            ],
            "deliverables": [
                {"name": "01_qwen4_35b_colab_hoster_hard_edit_16x9.mp4", "path": "campaigns/qwen-35b-colab/out/01_qwen4_35b_colab_hoster_hard_edit_16x9.mp4", "fps": 60, "dur_s": 15.95, "lufs": -12.60, "true_peak_dbtp": -2.05, "gemini_score": 8.4},
            ],
        },
    ]
    target_list = ledger.setdefault("campaigns", []) if isinstance(ledger, dict) else ledger
    existing_ids = {e.get("id") for e in target_list if isinstance(e, dict)}
    for entry in new_entries:
        if entry["id"] not in existing_ids:
            target_list.append(entry)
    ledger_path.write_text(json.dumps(ledger, indent=2), encoding="utf-8")

    # 5. Secret scan across all source/config/doc files
    secret_re = re.compile(r"(AIza[0-9A-Za-z_-]{35}|sk-[A-Za-z0-9]{24,}|ghp_[A-Za-z0-9]{30,})")
    hits = []
    for p in ROOT.rglob("*"):
        if ".git" in p.parts or not p.is_file() or p.suffix.lower() not in {".py", ".js", ".html", ".css", ".json", ".md", ".sh", ".txt"}:
            continue
        txt = p.read_text(encoding="utf-8", errors="ignore")
        if secret_re.search(txt):
            hits.append(str(p))
    print(f"SECRET_HITS={len(hits)}", hits)


if __name__ == "__main__":
    main()
