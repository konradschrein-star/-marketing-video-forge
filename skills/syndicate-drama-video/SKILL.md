---
name: syndicate-drama-video
description: Produce high-aura Omni 1.2 crime-drama ("The Family Business" / mafia syndicate) marketing ads and sketches with verbatim character bibles, frame-zero deadpan dialogue, zero-music generation, Whisper/luma clip auditing, 10ms vocal-band silence cutting with 1.12x jump-cut punch-ins, music-drop alignment on the reveal, burned-in subtitles, and branded end cards. Use when the user asks for mafia/syndicate drama ads, character-driven Omni 1.2 video sketches, or narrative viral ads in the Avatarity syndicate format.
---

# Syndicate Drama Video (`syndicate-drama`)

Canonical playbook from `marketing-video-forge/subformats/syndicate-drama/` (proven on *The Family Business* chapters 1–3 and the 6-video Omni syndicate series).

## 1. Format Contract

- **Aspect / Delivery:** `1080x1920` (9:16 vertical with `16:9` cinema letterbox) OR `1080x1080` square, `30 fps`, H.264 `yuv420p`, `+faststart`, AAC `48kHz`, normalized to `-14 LUFS`.
- **Duration:** `25–32 s` per episode/ad.
- **Structure:**
  1. Establishing exterior insert (`1.5–2.2 s`, `2.5–3.0x` frame-blended speed-up `tmix=frames=3,setpts=PTS/speed,fps=30`).
  2. Chapter title overlay (`CHAPTER ONE · ...`).
  3. **Dialogue Setup (2–3 beats):** Deadpan absurdity / painful status-quo mistake (e.g. nephew paid an agency `$10,000`, or competitor wrapper charges `$0.47/s`).
  4. **The Reveal + Music Drop:** The Boss delivers the product punchline right as the music drop hits (`Gangsta's Paradise (Slowed)`, `EXECUTIONER (Slowed)`, or `On the Nature of Daylight`).
  5. **Tactile Insert (`1.0–1.8 s`, `2.5–3x`):** Physical proof shot (unbranded matte-black laptop + cash, cash counter, sparks from pulling a plug).
  6. **Escalation / Callback Gag:** One absurd deadpan twist (e.g. Channel 12 avatar asks for a raise → plug yanked → *"Never mind"*; enforcer pulls a neon toy water pistol → squirts raider).
  7. **Closing Boss Line + Custom End Card (`2.6 s`):** Clean Brand Lockup (strict brand palette from `brands/<brand>/brand.json`).

## 2. Omni 1.2 Prompting Rules (NON-NEGOTIABLE)

Every generated `8 s` Omni 1.2 clip MUST obey this contract (see `subformats/syndicate-drama/scripts/build_jobs.py`):

1. **Verbatim Character Bibles:** Repeat the exact character description word-for-word in every shot they appear in (age, hair, facial hair, exact suit/coat) so faces and wardrobe stay locked across cuts.
   - Standard cast: `DON` (60yo silver-haired European boss, charcoal 3-piece suit, black cashmere overcoat), `BRUNO` (38yo bald enforcer, black wool coat + leather gloves), `NICO` (25yo nervous nephew, slicked dark hair, burgundy velvet blazer), `CONSIG` (64yo consigliere, wire-rim glasses, navy pinstripe), `RAIDERS` (ski masks, dark bomber jackets, flashlights, **no real weapons**).
2. **Verbatim Setting Bibles:** Repeat the exact room/location lighting description (`ROOM1` candlelit mahogany trattoria with snow outside, `WAREHOUSE` moonlit concrete warehouse with unbranded matte-black laptop on steel crate, `DOCK` foggy sodium-lit harbor).
3. **Speech from Frame Zero:** Always instruct: `"Continuous unbroken 50mm/85mm anamorphic crime-drama shot, no scene cuts... [Speaker] begins speaking immediately at frame zero with crisp, continuous, deadpan urgency: \"<exact line>\""` — eliminates wasted 2-second pauses.
4. **Concrete Exit Action:** Every talking shot ends with a physical sound/action right after the final word (`"Right as the final word ends, the boss slowly sets his espresso cup down on the saucer with a sharp porcelain click"`).
5. **ZERO Music in Generated Clips:** Always include:
   - Dialogue shots: `"Audio design: crisp lip-synced English dialogue and subtle room foley ONLY. Strictly NO background music, NO musical score."`
   - B-roll shots: `"Audio design: subtle room foley ONLY, no dialogue. Strictly NO background music, NO musical score."`
   - Negative prompt: `"background music, musical score, soundtrack, watermark, subtitles, captions, text overlay, apple logo, brand logo, deformed hands, real firearm, metal gun"`.
6. **Brand / Safety Hygiene:** Explicitly describe laptops as `"unbranded matte-black laptop with a plain logo-free lid"` and replace any weapon gag with a `"bright neon plastic toy water pistol"`.

## 3. Production & Mastering Pipeline

All scripts live in `C:\Projekte\marketing-video-forge\subformats\syndicate-drama\scripts\` and `tools/`:

1. **Generate clips:** Author `build_jobs.py` → submit serially via `vps1_runner.py` (or `tools/generate_footage.py`).
2. **Audit every clip (`tools/audit_clips.py` + `qa_and_cut.py`):**
   - Check luma (`YMIN/YMAX`) for blank/black renders.
   - Run Whisper transcription to verify spoken line accuracy and cut around mispronounced brand words or hallucinated logos.
   - Build the `10 ms` vocal-band speech cut map (`tools/analyze_speech_cuts.py` → `clips/speech_cut_map.json`).
3. **Tight Dialogue Editing (`master_ads.py` + `master_6_videos.py`):**
   - Automatically remove internal vocal silences longer than `GAP_SPLIT_S = 0.58 s`.
   - Apply `PUNCH_ZOOM = 1.12` on alternating intra-shot slices so jump cuts read cleanly as a second camera angle.
   - Speed up silent establishing / insert B-roll with frame blending (`tmix=frames=3,setpts=PTS/speed,fps=30`).
   - Sidechain-duck the music bed under dialogue, then open full-range right on the Boss's reveal line.
   - Burn crisp subtitles (spelling brand names accurately even if Omni slurs pronunciation) and append the branded end card.
4. **L0 Verification (`tools/verify_delivery.py`):**
   - Verify `-14 LUFS`, `+faststart`, codec, and visually inspect the contact sheet before delivery.
   - Flag any copyrighted reference music tracks for clearance/swap before paid posting.
