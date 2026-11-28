# Marketing Video Forge (`fmt_marketing-video-forge`)

Standalone multi-style marketing & launch video repository following the **Content Forge V2** standalone format contract (`ADR-001 §2.10`).

Every video style lives as an independent **subformat** with its own visual fingerprint, director blueprint, and deterministic L0 verifier — so campaigns produce genuinely distinct, high-aura pieces rather than reskins of one template.

## Subformats

| Subformat | Engine | Fingerprint |
|---|---|---|
| `subformats/syndicate-drama` | Omni 1.2 + Whisper 10ms speech cuts | Mafia / "Family Business" narrative dialogue sketches, chapter cards, music drop timed to reveal |
| `subformats/aura-meme` | Omni 1.2 + spectral-flux drop + FFmpeg | 4-act deadpan comedy ("Price Police"), physics break, 0.4s micro-pause, 650Hz low-pass opens into 9-shot montage, diegetic brand |
| `subformats/motion-product-drop` | HyperFrames + `KitMotion` (69 Everest Chris components) | Linear-dark (Look A) & ElevenLabs-light (Look B) kinetic product UI, price-cut reels, real Claude Code/Codex terminal skins, benchmark bars, receipts |
| `subformats/cinema-3d-launch` | HyperFrames + Three.js + `librosa` | Pure 3D WebGL architectural hardware & extruded brand crest sculptures, orbiting monoliths, 2,304-tile mosaic storm |

## Shared Systems

- `brands/<brand>/` — Venture-agnostic design tokens, typography, official 2D SVG & 3D logo rigs (first kit: `brands/avatarity/`, synced to **Avatarity UI 2** Look A Dark `#08090A` / Look B Light `#FCFCFC` + Slate Blue `#7A94B0` / `#4F6782`).
- `components/everestchris/` — Full catalog (`catalog.json`) of all 69 free HyperFrames motion components from `everestchris.com/components`, plus the shared `KitMotion` (`transitions.dev` seek-safe GSAP engine), 10 native app skins (`claude-code`, `codex`, `cursor`, `chatgpt`, `gemini`, `grok`, `perplexity`, `device`, `messaging`), fonts, and SVG logos.
- `tools/` — `beats.py` (`librosa` beat/kick maps), `analyze_speech_cuts.py` (10ms vocal-band trimmer), `audit_clips.py` (luma/Whisper QA), and `verify_delivery.py` (L0 codec/LUFS/`faststart`/contact-sheet verifier).
- `cfv2_format/marketing-video-forge/` — Content Forge V2 format manifest & L0 invariants for hub symbiosis.
