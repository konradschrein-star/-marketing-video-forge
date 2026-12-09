"""Generate all 7 live TubeAPI Voice stunt clips via /v1/tts/profiles + /v1/audio/speech,
transcribe word-level timestamps with Faster-Whisper, and create audition MP3s.
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path
from typing import Any

import soundfile as sf
from faster_whisper import WhisperModel

sys.path.insert(0, str(Path(__file__).parent))
from tubeapi_audio_client import call_tubeapi_speech

BASE = Path(r"C:\Projekte\marketing-video-forge\campaigns\tubeapi-voice-free")
VOICE_DIR = BASE / "voices"
VOICE_ID = "vx_st_kero"  # Deep, rich, dynamic power narrator verified on smoke_whisper.wav

STUNTS: list[dict[str, Any]] = [
    {
        "id": "v01_whisper",
        "mode_label": "MODE 01  ·  WHISPER",
        "style": "whisper",
        "text": "[whispering] Wait. Stop scrolling for a second. Listen to how close this sounds.",
        "profile_spec": {
            "name": "ad_stunt_whisper",
            "base_voice_id": VOICE_ID,
            "style_prompt": "Intimate close-mic cinema studio whisper, crisp natural breath texture, slow deliberate scroll-stopping hook",
            "speaking_rate": 0.92,
        },
    },
    {
        "id": "v02_laugh",
        "mode_label": "MODE 02  ·  NATURAL LAUGH",
        "style": "cheerful",
        "text": "[chuckles] Yeah, that's AI. No studio booth. No voice actor invoice.",
        "profile_spec": {
            "name": "ad_stunt_laugh",
            "base_voice_id": VOICE_ID,
            "style_prompt": "Start with a brief, genuine, relaxed human chuckle, then speak casually and effortlessly like a sharp YouTube creator talking to a friend",
            "speaking_rate": 1.03,
        },
    },
    {
        "id": "v03_documentary",
        "mode_label": "MODE 03  ·  DOCUMENTARY",
        "style": "storyteller",
        "text": "In the winter of nineteen ninety-eight, forty channels vanished overnight. Only one narrator held viewers to the end.",
        "profile_spec": {
            "name": "ad_stunt_doc",
            "base_voice_id": VOICE_ID,
            "style_prompt": "Deep, dark, authoritative true-crime documentary narrator with resonant low baritone gravity and deliberate dramatic phrasing",
            "speaking_rate": 0.88,
            "pitch": -2.5,
        },
    },
    {
        "id": "v04_hook",
        "mode_label": "MODE 04  ·  YOUTUBE HOOK",
        "style": "excited",
        "text": "Need a five-second YouTube hook that punches straight through the feed? Done! Zero flat reads, every single syllable hits!",
        "profile_spec": {
            "name": "ad_stunt_hook",
            "base_voice_id": VOICE_ID,
            "style_prompt": "High-energy viral YouTube creator delivering an explosive opening hook, fast crisp punchy rhythm, genuine momentum, zero cheesy radio announcer voice",
            "speaking_rate": 1.12,
            "pitch": 1.0,
        },
    },
    {
        "id": "v05_sigh_shift",
        "mode_label": "MODE 05  ·  REAL EMOTION",
        "style": "serious",
        "text": "[sighs] Most AI voices still sound like a GPS reading a grocery list. Ours actually act.",
        "profile_spec": {
            "name": "ad_stunt_sigh",
            "base_voice_id": VOICE_ID,
            "style_prompt": "Begin with a soft, natural, weary human sigh and dry deadpan disappointment, pause briefly before 'Ours actually act', then deliver the final three words with sharp quiet confidence",
            "speaking_rate": 0.96,
            "pitch": -0.8,
        },
    },
    {
        "id": "v06_offer",
        "mode_label": "FREE  ·  UNLIMITED",
        "style": "serious",
        "text": "Fifty-nine studio voices. Nine live styles. And right now, voice generations on TubeAPI are completely free. Unlimited. For everyone.",
        "profile_spec": {
            "name": "ad_stunt_offer",
            "base_voice_id": VOICE_ID,
            "style_prompt": "Confident, authoritative, crystal-clear flagship commercial narrator, strong crisp pacing, emphasize 'completely free', 'Unlimited', and 'For everyone' with clean conviction",
            "speaking_rate": 1.02,
            "pitch": -0.5,
        },
    },
    {
        "id": "v07_fomo",
        "mode_label": "GRAB IT WHILE IT LASTS",
        "style": "warm",
        "text": "Best voices for YouTube right now. Grab it while it lasts. TubeAPI dot I O.",
        "profile_spec": {
            "name": "ad_stunt_fomo",
            "base_voice_id": VOICE_ID,
            "style_prompt": "Close, confident, grounded founder tone with crisp urgency on 'Grab it while it lasts', ending cleanly and memorably on 'TubeAPI dot I O'",
            "speaking_rate": 0.98,
            "pitch": -0.5,
        },
    },
]


def main() -> None:
    VOICE_DIR.mkdir(parents=True, exist_ok=True)
    # Reuse verified smoke_whisper.wav if already golden? No — generate fresh cleanly so all 7 share identical pipeline
    model = WhisperModel("small", device="cpu", compute_type="int8")
    manifest: list[dict[str, Any]] = []

    for stunt in STUNTS:
        sid = stunt["id"]
        wav_path = VOICE_DIR / f"{sid}.wav"
        mp3_path = VOICE_DIR / f"{sid}.mp3"
        print(f"Generating {sid} ({stunt['style']})...", flush=True)
        meta = call_tubeapi_speech(
            text=stunt["text"],
            voice=VOICE_ID,
            style=stunt["style"],
            out_path=wav_path,
            response_format="wav",
            profile_spec=stunt["profile_spec"],
        )
        y, sr = sf.read(wav_path)
        dur = len(y) / float(sr)
        # Convert small MP3 for direct audition
        subprocess.run(
            ["ffmpeg", "-y", "-v", "error", "-i", str(wav_path), "-b:a", "128k", str(mp3_path)],
            check=True,
        )
        # Word-level timestamps via Faster-Whisper
        segs, _ = model.transcribe(str(wav_path), word_timestamps=True)
        words = []
        full_txt = []
        for s in segs:
            full_txt.append(s.text.strip())
            for w in s.words or []:
                words.append({"word": w.word.strip(), "start": round(float(w.start), 3), "end": round(float(w.end), 3)})
        row = {
            "id": sid,
            "mode_label": stunt["mode_label"],
            "style": stunt["style"],
            "script": stunt["text"],
            "wav": str(wav_path),
            "mp3": str(mp3_path),
            "sr": sr,
            "dur": round(dur, 3),
            "peak": round(float(abs(y).max()), 4),
            "transcript": " ".join(full_txt).strip(),
            "words": words,
            "api_meta": meta,
        }
        manifest.append(row)
        print(f"  OK {sid}: dur={dur:.2f}s transcript={row['transcript']!r}", flush=True)

    out_json = VOICE_DIR / "stunts_manifest.json"
    out_json.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(f"\nALL 7 STUNTS DONE -> {out_json}", flush=True)


if __name__ == "__main__":
    main()
