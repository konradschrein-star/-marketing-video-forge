# Marketing Video Forge — Ever-Improving Agent Boot Protocol (`AGENTS.md`)

This repository is Konrad's **self-improving marketing video engine**. Every feedback cycle makes the next campaign measurably sharper, faster, and free of previous mistakes.

## Mandatory Startup Checklist (Before Designing or Rendering Anything)
1. **Read `KONRAD_TASTE_RULES.md`** (every single rule — especially Sections 11–18).
2. **Read `EVOLUTION_LOG.md`** to see what Konrad praised vs explicitly rejected in recent generations.
3. **Check `assets/music/music_catalog.json`** before sourcing or generating music:
   - **ALL PlayStation 2 / Mafia City / Billionaire Dramas:** ALWAYS use `assets/music/ps2_drama_still_love_you_slowed.wav`.
   - **Hard 180 BPM Phonk / Hardware Edits:** `assets/music/s3lf_d3struct1on_instrumental.wav` is already stored & beat-mapped (`180.00 BPM`, nuclear drop at `6.615s`).
4. **Never copy unrelated reference fandoms** (Rule 15): When Konrad provides a reference edit, steal its **editing physics** (beat-sync, speed ramps, radial blur, impact frames, tri-panel splits), NEVER its unrelated anime/movie characters.
5. **Never put external TTS or flat preset voice clones over talking characters** (Rule 13): Omit `voices` on talking-character Omni jobs so the video model generates expressive raw emotional acting + physical foley (desk slams, shouts, gasps, laughs). Keep the raw native audio (don't strip foley with Demucs).
6. **Run `python tools/taste_gate.py`** on your job manifests, scripts, 3D layer folders, and final MP4s BEFORE delivering.
7. **Mandatory Human-Sensory Verification:**
   - Visually inspect full-res key frames + 16/24-frame QC contact sheets via `read_file` (especially maximum 3D parallax pan angles to verify zero occlusion holes!).
   - Directly audition final muxed MP3 audio via `read_file` — NEVER trust LUFS numbers alone.
8. **Close the Self-Improvement Loop:** After every user review cycle, immediately:
   - Append any new taste preference or failure anti-pattern to `KONRAD_TASTE_RULES.md`.
   - Add a mechanical check to `tools/taste_gate.py` if it can be detected programmatically.
   - Store any user-provided or winning music track into `assets/music/` + `assets/music/music_catalog.json`.
   - Append a concise entry to `EVOLUTION_LOG.md` and push to `origin main`.
