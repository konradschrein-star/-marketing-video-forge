# Marketing Video Forge v17.0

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
- **`KONRAD_TASTE_RULES.md`** — 54 hard design, copy, audio, Demucs beat-lock, content-aware splicing, multi-angle cinematography, foley-free room tone, 60-IQ 6-inch phone comprehension, asset-usage marking, full production skill stack (`cinetic`, `earshot`, `unlazy`, `shadcn`, `hyperframes`), and zero-poisoning realistic judge invariants codified from real shipped campaigns (Generations 1–17).
- **`EVOLUTION_LOG.md`** — Chronological ledger mapping every past failure to its root cause and permanent mechanical upgrade (Gen 1–17).
- **`tools/asset_tracker.py` + `assets/asset_usage_ledger.json`** — Marks already-used hero visuals, 3D layer sets, voice demos, song stems, and music beds (`status`, `mark`, `check`, `--allow-series-reuse`) so central hero pieces are never lazily repeated across standalone launches while still allowing deliberate series / seas-of-content reuse.
- **`tools/beat_grid.py`** — Pure Demucs drum-stem (`--demucs`, `htdemucs --two-stems=drums`) + dual-band audible transient detector (`35-115 Hz` kick + `185-3800 Hz` snare positive flux + audibility gate), mandatory **Click-Track Audition MP3** synthesizer, frame-inspected **`splice_clip_time()`** editorial splicer, `on_beat_step_cut()`, and surgical `tasteful_bridge_ramp()`.
- **`tools/nb3_multi_angle.py`** — Multi-Angle Reference-Locked Cinematography generator calling TubeAPI NB 3 (`image-3`, up to 14 refs) to turn 1 Master Room Plate into 4-5 100%-consistent cinematic camera angles obeying the 180-degree rule.
- **`tools/gemini_video_qc.py`** — Locked-in **zero-poisoning realistic Gemini `qc-deep` reviewer** (`/v1/video-qc/chats`, `high` ingest, aspect-preserving `16:9`/`9:16`/`1:1` proxy encoding, `auto_detect_cuts=True`). Zero prescriptive rubrics, zero hard score caps, zero leading `--goal` flattery — only passes neutral `--purpose`, `--audience`, and `--platform` context and asks plainly for an in-depth analysis, fair criticism, big and short flaws, audience/platform/purpose fit, and a realistic performance assessment.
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

### 3. Production Engines & Installed Skill Stack

| Style / Tool | Source / Reference | Key Capabilities |
| :--- | :--- | :--- |
| **`cinetic` (Remotion 4 Launch Films)** | Installed `Leonxlnx/cinetic` skill | Continuous-world cinematic launch films from code (`BRIEF.md`, `BEATS.md`, `T` timeline, `frames.mjs` visual checks, carried joins, 84-240px phone-readable type, real product UI) |
| **`earshot` / `real-sound` (Real SFX)** | Installed `Leonxlnx/earshot` (`python -m earshot`) | 252+ recorded-in-code SFX designs & 99 cookbook recipes (`make`, `--set ui\|film`, `build`) replacing cheap synthetic sine-wave beeps |
| **`unlazy` (Anti-Laziness Discipline)** | Installed `Leonxlnx/unlazy` skill | Depth Tree decomposition and `GATES.md` acceptance ledgers (`gate-check.mjs`) enforcing complete, verified execution |
| **`shadcn` (Real UI Primitives)** | Installed `shadcn` skill | Clean, authentic UI components whenever filming or rendering real interface elements |
| **HyperFrames Launch Films & Registry** | Installed `hyperframes` + `hyperframes-creative` + `hyperframes-registry` (~450 blocks) | Real product UI captures (NEVER invented dashboards), hook -> tension -> reveal -> proof -> payoff story spine, bold 64-120px video-scale type, real launch music + voiceover |
| **Three.js 4-Layer 2.5D Launch Film** | `campaigns/nb3-studio-launch/` | Native 4-layer RGBA PNG separation, Navier-Stokes occlusion hole-filling (`fill_parallax_holes.py`), headless Chromium WebGL deterministic frame capture, frame-locked natural VO + `-20 dB` carved score |
| **Interactive Product UI + Live Stem Studio** | `campaigns/tubeapi-song-gen/`, `campaigns/tubeapi-footage-analysis/` | Sample-accurate per-frame RMS waveform envelopes (`sg_v1_envelopes.json`), exact Whisper phrase drops, 4-stem solo DAW breakdown (`Vocals -> Drums -> Bass -> Full Mix`), zero-vocal Demucs closer bed |
| **Original PS2 / Vice City Comedy Commercials** | `campaigns/ps2-yacht-dmca-heist/`, `campaigns/ps2-billionaire-dramas/` | Early-2000s GTA Vice City / PS2 3D CGI character worlds, **raw native Omni 1.2 Flash emotional voice acting + diegetic foley** (zero flat TTS lock, zero Demucs stripping), anti-repetition world/cast rotation (§19), crisp white Montserrat ExtraBold thick-outlined subtitles |
| **60fps Beat-Locked Hard Edit Engine** | `campaigns/qwen-35b-colab/` | Pure Demucs drum-stem beat detection (`tools/beat_grid.py --demucs`), 60fps OpenCV/Canvas sub-pixel zoom & content-aware splicing, borderless kinetic typography |
| **Iconic Originality & Music Vault** | `creative/`, `tools/creative_engine.py`, `tools/music_vault.py`, `assets/music/` | 12 orthogonal ad archetypes, 20 worlds × 16 characters × 10 twists matrix, 4-campaign cooldown ledger, curated `music_catalog.json` + `asset_usage_ledger.json` |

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

# 4. Check already-used hero assets before picking media
python tools/asset_tracker.py status
python tools/asset_tracker.py check my_new_hero --role central

# 5. Generate real recorded-in-code SFX with earshot
python -m earshot make "a crisp mechanical switch click" -o sfx_click.wav

# 6. Run the automated pre-flight taste & broadcast gate before shipping
python tools/taste_gate.py \
  --video campaigns/nb3-studio-launch/out/03_nb3_museum_3worlds_16x9.mp4 \
  --script campaigns/nb3-studio-launch/master_v3_instant_wow.py

# 7. Run the locked-in unbiased realistic video judge
python tools/gemini_video_qc.py path/to/final.mp4 \
  --purpose "Promotional launch video for TubeAPI" \
  --audience "AI builders, indie hackers, and creators scrolling on mobile" \
  --platform "X (Twitter)"
```

---

## Repository Map

```text
marketing-video-forge/
├── AGENTS.md                        # Self-improving agent startup & feedback-loop protocol
├── KONRAD_TASTE_RULES.md            # 54 non-negotiable audio, visual, phone-clarity, asset-marking & skill rules
├── EVOLUTION_LOG.md                 # Gen 1 -> Gen 17 failure-to-upgrade engineering log
├── tools/
│   ├── viral_master_lib.py          # Broadcast LUFS muxer, zero-pumping vocal-carve DSP, foley-free room tone
│   ├── beat_grid.py                 # Demucs drum-stem beat extraction, click-track audition & splice_clip_time()
│   ├── nb3_multi_angle.py           # Reference-locked multi-angle NB 3 scene generator
│   ├── taste_gate.py                # Automated frozen-stall, modulo-wrap, zero-repeat B-roll & audio gate
│   ├── gemini_video_qc.py           # Locked-in zero-poisoning realistic Gemini qc-deep reviewer CLI
│   ├── asset_tracker.py             # Hero & supporting asset usage tracker (blocks lazy repetition)
│   ├── creative_engine.py           # Combinatorial originality pitcher, copy linter & ledger auditor
│   ├── music_vault.py               # Drum-stem beat-grid extractor & music catalog manager
│   └── vps_omni_gen_v3.py           # Concurrent Omni 1.2 Flash clip runner with portrait refs
├── creative/
│   ├── iconic_formats.json          # 12 orthogonal viral ad archetypes
│   ├── originality_matrix.json      # Worlds, characters, twists & retired trope banlist
│   └── campaign_ledger.json         # Cross-campaign anti-repetition cooldown memory
├── assets/
│   ├── asset_usage_ledger.json      # Tracks already-used central visuals, stems, voices & music beds
│   └── music/music_catalog.json     # Indexed soundtracks + usage status + exact mix recipes
├── subformats/                      # Reusable HyperFrames / Drama / Aura-Meme templates
└── campaigns/                       # Clean archive of active & shipped campaigns (obsolete drafts purged)
```

---

## Non-Negotiable Broadcast & Taste Invariants

- **Audio Intelligibility:** Music sits `-20 dB` under active narration with `-6.5 dB` dynamic midrange vocal-pocket carving (`SNR >= 16–20 dB` verified automatically). Zero synthetic Gaussian room-air beds. Zero vocal-on-vocal collisions. Zero mid-word cuts.
- **Loudness & Mastering:** `-14.0 LUFS ± 1.0`, True Peak `<= -1.0 dBTP`, `t=0..15ms` peak `< 0.005`, `bt709` TV-range `yuv420p` H.264 `+faststart`.
- **Visual Craft:** Sub-pixel 60fps Canvas/WebGL/OpenCV motion (zero FFmpeg `zoompan` wobble), hole-filled 3D RGBA layers, crisp white Montserrat ExtraBold thick-outlined subtitles (zero yellow), zero purple/indigo boilerplate, zero trailing dots on headlines.
- **Originality:** Every comedy/drama episode uses a fresh world, cast, and twist (`KONRAD_TASTE_RULES.md §19`); reference edits lend editing physics only, never unrelated fandoms (`§15`).
