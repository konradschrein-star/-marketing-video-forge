"""Generate the dark muted-cello documentary cue via live TubeAPI /v1/music/generate and copy our verified launch track."""
from __future__ import annotations

import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from tubeapi_audio_client import call_tubeapi_music

BASE = Path(r"C:\Projekte\marketing-video-forge\campaigns\tubeapi-voice-free")
MUSIC_DIR = BASE / "music"
MUSIC_DIR.mkdir(parents=True, exist_ok=True)

# Preserve our verified TubeAPI launch track cleanly
launch_wav = MUSIC_DIR / "tubeapi_launch_bed.wav"
shutil.copy2(BASE / "smoke" / "smoke_music.wav", launch_wav)

# Generate bespoke dark documentary muted-cello underscore for Stunt 3 (v03_documentary)
doc_wav = MUSIC_DIR / "tubeapi_doc_tension.wav"
print("Generating TubeAPI documentary-tension cello underscore...", flush=True)
meta = call_tubeapi_music(
    prompt=(
        "Dark investigative true-crime documentary underscore with low bowed muted cello ostinato, "
        "subtle distant felt piano pulse, deep cinematic sub-bass tension, wide open midrange pocket for a deep baritone narrator, zero vocals."
    ),
    out_path=doc_wav,
    duration_seconds=30,
    instrumental=True,
    genre="Documentary Score",
    mood="Suspenseful, dark, investigative",
    bpm=88,
    preset_id="documentary-tension",
)
print("DOC MUSIC OK:", meta, flush=True)
subprocess.run(
    ["ffmpeg", "-y", "-v", "error", "-i", str(doc_wav), "-b:a", "128k", str(MUSIC_DIR / "tubeapi_doc_tension.mp3")],
    check=True,
)
print("Saved audition MP3 ->", MUSIC_DIR / "tubeapi_doc_tension.mp3", flush=True)
