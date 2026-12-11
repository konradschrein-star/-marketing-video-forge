# Marketing Video Forge — Ever-Improving Agent Boot Protocol (`AGENTS.md`)

This repository is a **self-improving marketing video engine**. Every feedback cycle makes the next campaign measurably sharper, cleaner, and permanently immune to previous failure modes.

## Mandatory Startup Checklist (Before Designing or Rendering Anything)
1. **Read `KONRAD_TASTE_RULES.md`** (every single rule, especially Sections 11–22).
2. **Read `EVOLUTION_LOG.md`** to see what succeeded vs what was explicitly rejected across Generations 1–6.
3. **Check `assets/music/music_catalog.json`** before sourcing or generating music:
   - **ALL PlayStation 2 / Vice City / Crime-Comedy Dramas:** Use `assets/music/ps2_drama_still_love_you_slowed.wav` (ducked `-20 dB` under dialogue, muted 100% during live music product demos).
   - **Sleek Tech / 3D Product Launches:** `assets/music/sleek_modern_apple_pulse_104bpm.wav` (minimalist Apple-keynote modern electronic underscore, zero clunky piano, wide open midrange for voiceover).
   - **Hard 180 BPM Phonk / Hardware Edits:** `assets/music/s3lf_d3struct1on_instrumental.wav` (Demucs clean instrumental, `180.00 BPM`, drop at `6.615s`).
4. **Broadcast Vocal-Carve Audio Mixing (Rule 20):** ALWAYS mix music under narration/dialogue through `duck_and_carve_music_under_voice()` in `tools/viral_master_lib.py` (`music_under_vo_db=-20.0`, `eq_carve_db=-6.5` across `350–3400 Hz`, hard `SNR >= 16.0 dB` assertion). Never play singing vocals underneath a speaking narrator, never chop singers mid-word, and never pitch-shift narrators down (`pitch < -0.5`).
5. **Anti-Repetition Creative Variety (Rule 19):** Never recycle the same setting, cast, or plot template across PS2/comedy commercials. Every episode must introduce a distinct world, fresh characters, and an unexpected comedic twist.
6. **Never copy unrelated reference fandoms (Rule 15):** When given a reference edit, steal its **editing physics** (beat-sync, speed ramps, impact frames, tri-panel splits), NEVER its unrelated anime/movie characters.
7. **Raw Native Character Acting (Rule 13):** Omit `voices` on talking-character Omni 1.2 Flash jobs so the video model generates expressive emotional acting + physical foley (bolt-cutter clanks, desk slams, shouts, gasps, laughs). Keep raw native audio (never strip foley with Demucs).
8. **Copy-Link Share Gate CTA (Rule 21):** For free open-source drops, tools, or starter kits, end cards route to `/drops` with `SHARE -> COPY LINK -> PASTE TO UNLOCK`.
9. **Zero Repeated B-Roll Clips (Rule 22):** 1 cut = 1 unique clip. Never recycle the same horse/car/wave/lens across multiple shots of an edit, montage, or launch film. Assert `len(used_clips) == len(set(used_clips))` in every build script and run `python tools/taste_gate.py --video <mp4> --no-repeat-broll`.
10. **Natural Post-Sentence Breathing Tails (Rule 23):** Keep `0.30–0.50s` of natural trailing audio & physical reaction breath after every sentence ends. Keep 8s Omni spoken scripts to 11–16 words max; re-roll if clipped rather than hard-cutting 20ms after `last_word.end`.
11. **Diegetic In-World Visuals for PS2 / Story Ads (Rule 24):** Never cut out of a narrative PS2 world into a jarring sterile flat HTML bar chart. Put pricing/stats physically inside the world (e.g., chalkboards, marquees, CRT screens, receipts).
12. **Mandatory Live Gemini Multi-Iteration Video QC (Rule 25):** Run `python tools/gemini_video_qc.py <final.mp4> --type <hard_edit|launch_video|ps2_comedy> --brief "..."` (calls TubeAPI's live native `/v1/video-qc` Gemini analyzer) on EVERY final MP4, fix every genuine defect it flags, and re-run until clean before showing Konrad.
9. **Run `python tools/taste_gate.py`** on job manifests, scripts, 3D layer folders, and final MP4s BEFORE delivering.
10. **Mandatory Human-Sensory Verification:**
    - Visually inspect full-res key frames + 16/24-frame QC contact sheets via `read_file` (especially maximum 3D parallax pan angles to verify zero occlusion holes).
    - Directly audition final muxed MP3 audio via `read_file` — NEVER trust LUFS numbers alone.
11. **Close the Self-Improvement Loop:** After every review cycle:
    - Append new taste preferences or failure anti-patterns to `KONRAD_TASTE_RULES.md`.
    - Add a mechanical check to `tools/taste_gate.py` whenever detectable programmatically.
    - Archive winning music tracks into `assets/music/` + `assets/music/music_catalog.json`.
    - Append a concise entry to `EVOLUTION_LOG.md` and push to `origin main`.
