# Marketing Video Forge v2.0 (`fmt_marketing-video-forge`)

Standalone multi-style marketing & launch video engine following the **Content Forge V2** standalone format contract (`ADR-001 §2.10`).

Built to produce **1-of-1 iconic, shareable, anti-slop campaigns** — never recycled AI prompts, never corporate SaaS templates, never lagging off-beat cuts.

## Core v2.0 Systems

### 1. Iconic Originality Engine (`creative/` + `tools/creative_engine.py`)
- **`creative/iconic_formats.json`** — **12 orthogonal ad archetype engines** (`tonal-whiplash-jumpscare`, `mockumentary-field-study`, `vhs-1993-infomercial-rip`, `tabletop-diorama-craft`, `evening-news-emergency`, `deadpan-bureaucracy-window`, `silent-physical-metaphor`, `unhinged-confessional-character`, `tactile-macro-hardware-asmr`, `brutalist-drum-locked-kinetic`, `reality-drama-boardroom-skit`, `split-screen-live-proof`).
- **`creative/originality_matrix.json`** — Combinatorial originality pools (**20 non-generic worlds × 16 iconic characters × 10 structural twists × 5 audio-irony pairings**) plus a permanent retirement list banning recycled AI tropes.
- **`creative/campaign_ledger.json`** — Cross-campaign creative memory enforcing a 4-campaign cooldown on formats, worlds, characters, twists, and music tracks.
- **Pre-Flight Anti-Slop & OpSec Gates (`tools/creative_engine.py`):**
  ```bash
  # Deal 4 radically orthogonal 1-of-1 concepts paired with vaulted tracks
  python tools/creative_engine.py pitch --product "MyApp" --value-prop "0% fees" --count 4 --dmca-safe

  # Hard-block recycled tropes, hacker taunts, and missing NO SUBTITLES / NO MUSIC guards BEFORE VPS1 generation
  python tools/creative_engine.py lint-jobs campaigns/<slug>/jobs.json

  # Hard-block trailing heading dots, AI copywriting cliches, purple/indigo slop, force3D:false, zoompan, yellow subs
  python tools/creative_engine.py lint-copy campaigns/<slug>/films/edit/index.html

  # Audit creative diversity & record shipped campaigns
  python tools/creative_engine.py audit-ledger
  ```

### 2. Permanent Drum-Stem-Locked Music Vault (`music_vault/` + `tools/music_vault.py`)
All raw music beds (DMCA-safe classical/minimal scores + curated viral X/TikTok/Gymtok/Hardstyle/Cinema tracks) live cleanly in `music_vault/tracks/` with a tracked `music_vault/catalog.json` and pre-computed isolated `drums.wav` beat grids in `music_vault/grids/`.
- **Zero-Lag Beat Sync:** Isolates `drums.wav` + `bass.wav` via `htdemucs` *strictly for timestamp extraction* (final video audio ALWAYS uses the 100% raw untouched track), locking visual cuts within `±8ms` of real audible drum attacks instead of lagging `+65–267ms` late on mixed 808 tails.
  ```bash
  python tools/music_vault.py list
  python tools/music_vault.py list --dmca-safe
  python tools/music_vault.py list --vibe hype
  python tools/music_vault.py analyze-drums <track_id> --start 0 --dur 25
  python tools/music_vault.py slice <track_id> --start 2.0 --dur 22.8 --out bed.wav
  ```

## Legacy & Core Subformats

| Subformat | Engine | Fingerprint |
|---|---|---|
| `subformats/syndicate-drama` | Omni 1.2 + Whisper 10ms speech cuts | Mafia / crime-drama dialogue sketches, chapter cards, music drop timed to reveal |
| `subformats/aura-meme` | Omni 1.2 + spectral-flux drop + FFmpeg | 4-act deadpan comedy, physics break, 0.4s micro-pause, low-pass opening on drop |
| `subformats/motion-product-drop` | HyperFrames 4K 60fps + `KitMotion` | Brutalist obsidian/white & Gallery Light kinetic product UI (Rule 9 GPU `force3D: true`) |
| `subformats/cinema-3d-launch` | HyperFrames + Three.js + `music_vault` | Pure 3D WebGL architectural hardware & extruded brand sculptures |

## Taste & Broadcast Invariants (`KONRAD_TASTE_RULES.md`)
- **Zero trailing dots/periods** on display headings, impact words, or brand titles.
- **Zero recycled prompts / zero hacker taunts / zero AI clichés / zero corporate SaaS dashboard clutter.**
- **White Montserrat ExtraBold thick-outlined subtitles ONLY** (hard ban on yellow subtitles).
- **Silky Sub-Pixel Zooms (Rule 9):** `gsap.config({ force3D: true })`, `geometricPrecision`, 4K DPR=2 `@ 60fps` Lanczos downscale.
- **Broadcast L0:** `-14.0 LUFS ± 1.0`, `TP <= -1.0 dBTP`, `t0_15ms_peak < 0.005`, linear scalar gain + oversampled true-peak ceiling, `+faststart`.
