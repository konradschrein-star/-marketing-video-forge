# Marketing Video Forge v15.0

An **ever-improving, agent-driven marketing & launch video engine** built to ship high-retention, broadcast-clean product films, 3D WebGL showcases, 60fps beat-locked hard edits, and iconic PS2/Vice-City character commercials without corporate AI slop.

Every production failure or review critique gets converted into a permanent rule (`KONRAD_TASTE_RULES.md`), a reusable DSP/visual primitive (`tools/viral_master_lib.py`), an automated pre-flight validator (`tools/taste_gate.py`), and an audit row in `EVOLUTION_LOG.md` so output quality compounds across campaigns.

---

## Why This Exists

Most AI marketing video pipelines fail in predictable ways:
- Music masks narration (`7–9 dB` SNR) or cuts mid-word across vocal tracks.
- Synthetic "room tone" white noise sounds like a loud laptop fan after `-14 LUFS` normalization.
- 2.5D parallax layers expose black occlusion holes under foreground cutouts.
- Character ads lock talking actors to flat TTS preset voices and recycle the exact same office/penthouse template.
- Hard edits lag `+80–250ms` behind drum hits or steal unrelated reference fandoms instead of editing physics.

**Marketing Video Forge** solves each of these mechanically in code and enforces them before a single video ships.

---

## Core Architecture

### 1. Ever-Improving Agent Loop (`AGENTS.md` + `KONRAD_TASTE_RULES.md` + `EVOLUTION_LOG.md`)
- **`AGENTS.md`** — Mandatory boot protocol for any coding/video agent working in this repo.
- **`KONRAD_TASTE_RULES.md`** — 50 hard design, copy, audio, Demucs beat-lock, content-aware splicing, multi-angle cinematography, foley-free room tone, high-prestige X-native product-proof, multi-platform safe-zone, 9/10+ launch-film micro-craft, and multi-iteration `qc-deep` convergence invariants codified from real shipped campaigns (Generations 1–15).
- **`EVOLUTION_LOG.md`** — Chronological ledger mapping every past failure to its root cause and permanent mechanical upgrade (Gen 1–15).
- **`tools/beat_grid.py`** — Pure Demucs drum-stem (`--demucs`, `htdemucs --two-stems=drums`) + dual-band audible transient detector (`35-115 Hz` kick + `185-3800 Hz` snare positive flux + audibility gate), mandatory **Click-Track Audition MP3** synthesizer, frame-inspected **`splice_clip_time()`** editorial splicer, `on_beat_step_cut()`, and surgical `tasteful_bridge_ramp()`.
- **`tools/nb3_multi_angle.py`** — Multi-Angle Reference-Locked Cinematography generator calling TubeAPI NB 3 (`image-3`, up to 14 refs) to turn 1 Master Room Plate into 4-5 100%-consistent cinematic camera angles obeying the 180-degree rule.
- **`tools/gemini_video_qc.py`** — Multi-iteration native multimodal Gemini `qc-deep` director review runner (`/v1/video-qc/chats`, `high` ingest, aspect-preserving `16:9`/`9:16`/`1:1` proxy encoding, `--goal`/`--goal-file` emotional & conversion auditing, `auto_detect_cuts=True`) with six format-specific anti-sycophancy rubrics (`x_native_proof`, `vertical_proof`, `linkedin_proof`, `hard_edit`, `launch_video`, `ps2_comedy`).
- **`tools/taste_gate.py`** — Automated CLI validator checking scripts, job manifests, 3D RGBA layer folders, and final rendered MP4s before delivery:
  ```bash
  python tools/taste_gate.py \
    --video campaigns/<slug>/out/final.mp4 --no-repeat-broll \
    --script campaigns/<slug>/master.py \
    --jobs campaigns/<slug>/omni_jobs.json \
    --layers campaigns/<slug>/layers_dir
  ```
  Automatically catches:
  - Clamped/frozen 3D or B-roll video stalls (`[FROZEN_VIDEO_STALL_BAN]` & `[SILENT_CLAMP_FREEZE_BAN]` — Rule §44)
  - Modulo `% len(fl)` frame-0 wrap glitches (`[MODULO_WRAP_GLITCH_BAN]` — Rule §45)
  - Foley/chewing transient leaks inside room-tone beds (`[ROOM_TONE_FOLEY_LEAK_BAN]` in `viral_master_lib.py` — Rule §46)
  - Synthetic 35–90 Hz electrical mains-hum sine drones (`[SYNTH_HUM_BAN]` — Rule §31)
  - Noisy mechanical/projector background prompts in PS2 dialogue jobs (`[PS2_NOISY_PROP_BAN]` — Rule §32)
  - Raw audio-volume-hooked camera zoom jitter (`[VOLUME_JITTER_BAN]` — Rule §27)
  - Hard zero-overlap dialogue concat cuts (`[HARD_DIALOGUE_CUT_BAN]` — Rule §26; requires `stitch_dialogue_clips_crossfaded()` + real room-tone bed)
  - Repeated / recycled B-roll shots across cuts (`--no-repeat-broll`, perceptual dHash + border-masked HSV histogram)
  - Aggressive music sidechain ducking parameters (`[AGGRESSIVE_DUCK_BAN]`: `release_ms < 700`, `bridge_gap_s < 1.5`, `max_duck_swing_db > 9.0`)
  - Synthetic Gaussian white-noise / room-air generators (`rng.standard_normal` fan-noise bug)
  - Flat TTS `voices` locks on talking-character Omni jobs
  - Purple/indigo AI boilerplate, yellow subtitles, em/en dashes, trailing heading dots, FFmpeg `zoompan`
  - Un-inpainted 3D parallax occlusion holes in transparent PNG layers
  - Broadcast L0 audio spec violations (`LUFS`, true-peak clipping, non-zero t=0 frame clicks)

### 2. Broadcast Zero-Pumping Audio & Vocal-Carve DSP (`tools/viral_master_lib.py`)
- **`duck_and_carve_music_under_voice()`** — Zero-pumping broadcast voice-over-music engine:
  - Bridges natural inter-sentence pauses (`bridge_gap_s >= 1.8s`, default `2.0s`, `2.8s` for PS2 dialogue) so background music NEVER spikes loudly between sentences or breaths.
  - Interpolates gain in **logarithmic dB space** with slow cinema release (`release_ms >= 700ms`, default `950ms`) and caps total dynamic swing via pre-trim (`max_duck_swing_db <= 8.5 dB`, default `7.5 dB`).
  - Applies a zero-phase **`-5.5 to -6.5 dB` vocal-pocket EQ carve (`350–3400 Hz`)** during active dialogue so synths/guitars/piano never fight speech intelligibility.
  - Hard-fails the build (`RuntimeError`) if effective Speech-to-Music SNR drops below `16.0 dB` (`[AUDIO_SNR_FAIL]`) OR if music pumps more than `2.0 dB` inside inter-sentence pauses (`[AUDIO_PUMP_FAIL]`).
- **`normalize_lufs_and_mux()`** — Two-pass linear EBU R128 loudness normalization to **`-14.0 LUFS`**, oversampled true-peak ceiling (`<= -1.5 dBTP`), `0.0` opening transient click check, AAC 192k + `+faststart`.
- **Exact Phrase-Boundary & Zero-Vocal Stem Policy:** Uses Faster-Whisper word timestamps + librosa downbeat grids so vocal demos never slice a singer mid-syllable, and sums Demucs `drums + bass + other` stems whenever an instrumental bed sits under narration.

### 3. Six Battle-Tested Video & Multi-Platform Engines

| Style / Engine | Reference Campaign(s) | Key Techniques |
| :--- | :--- | :--- |
| **X-Native & Multi-Platform Product-Proof Suite (`16:9`, `9:16`, `1:1` + Carousel PDF + 4K Static)** | `campaigns/tubeapi-x-native-6pack/`, `campaigns/tubeapi-multiplatform-pack/` | Linear/Stripe/Krea Frame-0 live UI proofs (split-screen LLM streaming, 3D RGBA compositor dolly, 100% unbroken 4-stem DAW, raw `[laugh]`/`[whisper]`/`[excited]` karaoke voice contrast, live audible `-20 dB` auto-duck QA), strict vertical safe zones, B2B LinkedIn carousel PDF + paired operator copy |
| **Three.js 4-Layer 2.5D Launch Film** | `campaigns/nb3-studio-launch/` | Native 4-layer RGBA PNG separation, Navier-Stokes occlusion hole-filling (`fill_parallax_holes.py`), headless Chromium WebGL deterministic frame capture, frame-locked natural VO + `-20 dB` carved modern electronic score |
| **Interactive Product UI + Live Stem Studio** | `campaigns/tubeapi-song-gen/`, `campaigns/tubeapi-footage-analysis/` | Sample-accurate per-frame RMS waveform envelopes (`sg_v1_envelopes.json`), exact Whisper phrase drops, 4-stem solo DAW breakdown (`Vocals -> Drums -> Bass -> Full Mix`), zero-vocal Demucs closer bed |
| **Original PS2 / Vice City Comedy Commercials** | `campaigns/ps2-yacht-dmca-heist/`, `campaigns/ps2-billionaire-dramas/` | Early-2000s GTA Vice City / PS2 3D CGI character worlds, **raw native Omni 1.2 Flash emotional voice acting + diegetic foley** (zero flat TTS lock, zero Demucs stripping), anti-repetition world/cast rotation (§19), crisp white Montserrat ExtraBold thick-outlined subtitles |
| **60fps Beat-Locked Hard Edit Engine** | `campaigns/qwen-35b-colab/` | Scipy sub-bass/onset beat detection (`±8ms` precision), 60fps OpenCV/Canvas sub-pixel zoom & speed-ramp physics, borderless kinetic typography, Demucs clean instrumental + impact-word drop |
| **Iconic Originality & Music Vault** | `creative/`, `tools/creative_engine.py`, `tools/music_vault.py`, `assets/music/` | 12 orthogonal ad archetypes, 20 worlds × 16 characters × 10 twists matrix, 4-campaign cooldown ledger, curated reusable `music_catalog.json` |

---

## Quickstart

### Prerequisites
- Python 3.11+ (`numpy`, `scipy`, `pillow`, `soundfile`, `librosa`, `faster-whisper`, `playwright`, `opencv-python`)
- `ffmpeg` & `ffprobe` on `PATH`
- Google Chrome / Chromium (for deterministic HTML/WebGL frame capture)

### Common Workflows

```bash
# 1. Pitch 4 radically distinct 1-of-1 concepts from the Originality Engine
python tools/creative_engine.py pitch --product "MyProduct" --value-prop "10x faster renders" --count 4 --dmca-safe

# 2. List vaulted music tracks & extract isolated drum beat grids
python tools/music_vault.py list
python tools/music_vault.py analyze-drums <track_id> --start 0 --dur 25

# 3. Mix voiceover + music with broadcast -20 dB ducking & -6.5 dB vocal-pocket EQ carve
python -c "
from pathlib import Path
from tools.viral_master_lib import read_stereo_f64, duck_and_carve_music_under_voice
vo = read_stereo_f64(Path('voice.wav'))
bgm = read_stereo_f64(Path('music.wav'))
bgm_carved, stats = duck_and_carve_music_under_voice(vo, bgm, music_under_vo_db=-20.0, eq_carve_db=-6.5)
print(stats)
"

# 4. Run the automated pre-flight taste & broadcast gate before shipping
python tools/taste_gate.py \
  --video campaigns/nb3-studio-launch/out/03_nb3_museum_3worlds_16x9.mp4 \
  --script campaigns/nb3-studio-launch/master_v3_instant_wow.py
```

---

## Repository Map

```text
marketing-video-forge/
├── AGENTS.md                        # Self-improving agent startup & feedback-loop protocol
├── KONRAD_TASTE_RULES.md            # 50 non-negotiable audio, visual, product-proof, micro-craft & copy rules
├── EVOLUTION_LOG.md                 # Gen 1 -> Gen 15 failure-to-upgrade engineering log
├── tools/
│   ├── viral_master_lib.py          # Broadcast LUFS muxer, zero-pumping vocal-carve DSP, foley-free room tone
│   ├── beat_grid.py                 # Demucs drum-stem beat extraction, click-track audition & splice_clip_time()
│   ├── nb3_multi_angle.py           # Reference-locked multi-angle NB 3 scene generator
│   ├── taste_gate.py                # Automated frozen-stall, modulo-wrap, zero-repeat B-roll & audio gate
│   ├── gemini_video_qc.py           # Live multi-iteration native Gemini qc-deep director review CLI
│   ├── creative_engine.py           # Combinatorial originality pitcher, copy linter & ledger auditor
│   ├── music_vault.py               # Drum-stem beat-grid extractor & music catalog manager
│   └── vps_omni_gen_v3.py           # Concurrent Omni 1.2 Flash clip runner with portrait refs
├── creative/
│   ├── iconic_formats.json          # 12 orthogonal viral ad archetypes
│   ├── originality_matrix.json      # Worlds, characters, twists & retired trope banlist
│   └── campaign_ledger.json         # Cross-campaign anti-repetition cooldown memory
├── assets/music/
│   └── music_catalog.json           # Indexed reusable soundtracks + exact mix recipes
├── subformats/                      # Reusable HyperFrames / Drama / Aura-Meme templates
└── campaigns/
    ├── tubeapi-x-native-6pack/      # Gen 15 6 flagship 16:9 X-native product-proof films (7.2-8.6/10 qc-deep)
    ├── tubeapi-multiplatform-pack/  # Gen 15 TikTok 9:16 (4x, 6.5-8.2/10), LinkedIn 1:1 (2x, 7.8-8.6/10) + Carousel PDF + 4K Graphics + Copy
    ├── nb3-studio-launch/           # Three.js 4-layer 2.5D launch + hole-filler + 3-worlds film
    ├── tubeapi-song-gen/            # Interactive Song Studio + 4-stem solo breakdown + cutaway
    ├── ps2-yacht-dmca-heist/        # Original Vice City superyacht PS2 comedy ("The Yacht DMCA Raid")
    ├── ps2-billionaire-dramas/      # PS2 native-acting billionaire drama series
    ├── qwen-35b-colab/              # 60fps 180 BPM beat-locked hard GPU/silicon launch edit
    ├── tubeapi-footage-analysis/    # Multi-clip vision/footage analysis launch pack
    └── tubeapi-voice-free/          # Unlimited voice generation FOMO showcase
```

---

## Non-Negotiable Broadcast & Taste Invariants

- **Audio Intelligibility:** Music sits `-20 dB` under active narration with `-6.5 dB` dynamic midrange vocal-pocket carving (`SNR >= 16–20 dB` verified automatically). Zero synthetic Gaussian room-air beds. Zero vocal-on-vocal collisions. Zero mid-word cuts.
- **Loudness & Mastering:** `-14.0 LUFS ± 1.0`, True Peak `<= -1.0 dBTP`, `t=0..15ms` peak `< 0.005`, `bt709` TV-range `yuv420p` H.264 `+faststart`.
- **Visual Craft:** Sub-pixel 60fps Canvas/WebGL/OpenCV motion (zero FFmpeg `zoompan` wobble), hole-filled 3D RGBA layers, crisp white Montserrat ExtraBold thick-outlined subtitles (zero yellow), zero purple/indigo boilerplate, zero trailing dots on headlines.
- **Originality:** Every comedy/drama episode uses a fresh world, cast, and twist (`KONRAD_TASTE_RULES.md §19`); reference edits lend editing physics only, never unrelated fandoms (`§15`).
