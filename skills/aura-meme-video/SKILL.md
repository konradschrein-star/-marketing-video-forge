---
name: aura-meme-video
description: Produce 4-act deadpan comedy + drop-montage viral videos in the Avatarity Aura-Meme ("Price Police") format: jinx hook, deadpan physics-break tangent with stage-direction caption, pan to sign + recurring boss punchline, 0.4s silent micro-pause, 650Hz low-pass music bed opening on the spectral-flux drop into a 9-shot textless aura montage with callback and diegetic brand reveal. Use when the user asks for aura-meme, Price Police, or deadpan comedy-to-montage viral videos.
---

# Aura-Meme Video (`aura-meme`)

Canonical playbook from `marketing-video-forge/subformats/aura-meme/` (proven on *Submarine / Greg works remote*, *Castle / We have a moat*, and *Monastery / Vow of silence*).

## 1. Format Contract

- **Aspect / Delivery:** `1080x1080` square, `30 fps`, H.264 `yuv420p` (`CRF 19`, capped `6 Mbit/s` → ~`15 MB`), `+faststart`, AAC `48kHz`, `-14 LUFS`.
- **Duration:** `~24–28 s`.
- **Captions:** All-caps `Montserrat ExtraBold`, dead center, **zero apostrophes** (`THERES`, `WERE`), ending cleanly right where the next line begins (never overlapping across cuts).
- **Branding Rule (CRITICAL):** **Diegetic ONLY — NEVER an overlay, NEVER a CTA, NEVER mention competitor/vendor names.** Put the brand physically inside the final montage shot (e.g. `AVATARITY` on a supercar license plate). Feels 100% like an organic meme, zero "ad" smell.

## 2. The 4-Act Story Structure

1. **Act 1 — Jinx Hook (`~3–4 s`):** Two characters in an absurdly isolated location (bottom of the ocean, medieval castle, snowbound monastery). Sidekick asks: *"What if the price police come here?"* Boss replies deadpan: *"Impossible. [absurd reason]."*
2. **Act 2 — Deadpan Tangent + Physics Break (`~5–6 s`):** Cut to a third background character casually breaking the laws of physics while nobody acknowledges it (sitting dry on the ocean floor in a camping chair on a laptop; knight filming a GRWM on a floating phone; monk levitating in front of a ring light). Burn a deadpan stage-direction caption: `*GREG WORKING REMOTE*`, `*BROTHER DAVID GOING LIVE*`.
3. **Act 3 — The Sign Pan + Boss Punchline + Micro-Pause (`~6–7 s`):**
   - In-shot pan reveals a physical `NO OVERPAYING` sign in the scene (verify `pan_x` crop so the square `1080x1080` crop never cuts off the sign!).
   - Recurring boss (**"The Price Police"**: stern 70-year-old woman, silver bob, small round black sunglasses, red lipstick, black power suit, gold badge) steps in, points straight at the lens, and drops a razor-sharp 1-line punchline (e.g. *"Forty bucks a clip? That's a felony."* / *"Contact sales is not a price."*).
   - **HARD `0.40 s` SILENT MICRO-PAUSE** immediately after the punchline — music cuts to complete silence!
4. **Act 4 — 9-Shot Textless Aura Montage on the Drop (`~8–9 s`):**
   - Music explodes open to full frequency range on frame 1 of the montage (drop timed via spectral-flux analysis!).
   - **ZERO text / ZERO captions** across all 9 beat-locked luxury/aura cuts (red carpet, penthouse cash, coin floor, supercar shades).
   - **Callback shot:** The Act 2 tangent character reappears behind the velvet rope doing their bit.
   - **Final shot:** Clean readable diegetic brand reveal (`AVATARITY` license plate).

## 3. Audio & Speech-Cutting Rules (`subformats/aura-meme/scripts/master.py`)

- **MANDATORY Neural Vocal Isolation (`tools/isolate_vocals.py`):** Always run Demucs `htdemucs` vocal stem isolation on every Omni 1.2 dialogue clip BEFORE mixing so zero hallucinated Omni background music ever clashes with the `650 Hz` low-pass bed or drop track. Mute all montage clips (`audio_db=None`).
- **Pre-Drop Music Bed:** Muffled through a `650 Hz` Butterworth low-pass filter and ducked under dialogue so voices stay crisp and tension builds subconsciously.
- **Post-Drop Loudness Balance:** Full-range music sits at `DROP_DB = -5.0 dB` relative to raw peak (~`7 dB` above dialogue — punchy without blowing out ears).
- **Natural Speech & Reaction Timing:** Use `tools/analyze_speech_cuts.py` with `25 ms` raised-cosine fades, leveled loudness, and always keep `0.15 s` head breath + enough post-punchline reaction tail so gags and physics breaks land cleanly before cutting (never chop off the final syllable or reaction).
- **Visual QA Gate:** Before finalizing, verify every clip with `tools/audit_clips.py` (regenerate any shot where the physics break didn't visibly happen, e.g. missing levitation shadow gap, or where square cropping clipped the sign).
