# Konrad's Permanent Video & Advertising Taste Rules (MANDATORY READ BEFORE ANY AD)

> Synthesized verbatim from Konrad's direct reviews across TubeAPI & Mouse Kinematics launch campaigns (`2026-12-03` – `2026-12-04`). Violating ANY rule below is an automatic rejection.

---

## 1. Strict Color Purity — NEVER Invent Unbranded Colors
- **TubeAPI Light (Look B) Palette ONLY:** Gallery White (`#FCFCFC` / `#FFFFFF` / `#F4F4F5`), Plain Neutral Black & Greys (`#0A0A0B`, `#2C2C2F`, `#6C6C72`, `#9B9BA1`, `#D4D4D8`), and **TubeAPI Slate Blue ONLY** (`#22303F`, `#4F6782`, `#7A94B0`, `#A3B6CB`, `#C3D0DE`, `#EEF2F6`).
- **HARD BAN:** ZERO red, ZERO yellow/ochre, ZERO bright green, ZERO neon, ZERO cyan, ZERO purple. NEVER use "traffic light" red/yellow/green for good-vs-bad comparisons. Contrast comes from **lifeless flat light grey (bad/robotic)** vs **rich architectural Slate Blue & solid obsidian ink (ours/human)**.

## 2. Simplicity & Zero-Confusion Visualizations
- **If even a technical founder has to squint for 2 seconds to understand an animation, SCRAP IT.**
- **NEVER use abstract 3D metaphors** (exploding blocks, floating 4-layer slabs, 24-cell occlusion grids) when a direct, unmistakable visual tells the truth in 0.2 seconds.
- **Direct Visual Proof beats diagrams:** For mouse kinematics, literally show:
  1. `Linear` (stiff straight line)
  2. `Sine / Bézier` (artificial symmetrical textbook curve)
  3. `Jitter` (fake chaotic noise)
  4. `Our Engine` (organic human acceleration, curve, braking)
  5. **`Real Human` overlaid directly on `Our Engine` -> visually indistinguishable.**

## 3. 100% Topical Imagery — ZERO Unrelated "Aesthetic" B-Roll
- **Every single clip must visually relate to the exact subject.**
- NEVER insert unrelated "luxury" slow-mo clips (watchmaker gears, marble atriums, ink droplets, server hallways) into a mouse kinematics video — viewers immediately ask *"what does a watch have to do with a mouse?"*
- For mouse/input kinematics, ONLY use real-world imagery directly showing **hands on a mouse, fingertips on a keyboard, real cursors, clean screens, and live cursor curves**.
- Keep AI-generated footage **slow-motion, physically grounded, gallery-lit** — zero sci-fi holograms, zero glowing robots, zero AI-looking prompts.

## 4. Cut Text By 70% — Nobody Reads Paragraphs In Ads
- **MAX 2–5 big bold words per beat** (or a single huge focal number like `94 / 100`).
- **NEVER** put mini-articles, 4-column spec sheets with fine print, multi-line JSON walls, or dense floating pill boxes into fast edits.
- **ZERO overly-technical jargon on screen** (never write `Plamondon`, `Sigma-Lognormal`, `ISO 9241-9`, `Fitts R²`, `t_peak`, `UIA`, `Win32 SendInput`, `RBAC`, `PolyForm`, `Voss-McCartney`, `blake2b`). Visualizations can be mathematically deep; every single on-screen word must be plain English anyone understands instantaneously.

## 5. True Musicality — Feel The Voice, Melody, Swing, and Beat!
- **Classical / Official Launch Videos (e.g., Luigi Boccherini Minuet — 3/4 waltz):**
  - The **swing, pacing, and transitions MUST match the melody and 3/4 phrase rhythm** — never robotic fixed-interval cuts!
  - **DO NOT layer weird synthetic whooshes, glass shatters, or sci-fi SFX over classical string music.** Let the music breathe cleanly.
- **Voice-Synced Openers (e.g., `"We're doing it, we're doing it!"`):**
  - **FEEL THE EMOTION & ENTHUSIASM OF THE VOICE!** When the voice screams excitedly, giant bold typography MUST physically explode with energy (elastic slam, scale punch, kinetic motion) synced to the exact syllable — NEVER static polite small text!
- **Beat-Synced High-Aura Edits (e.g., Palantir `123 BPM`, Interstellar `108 BPM`):**
  - **Cut ON EVERY SINGLE BEAT (`beat, beat, beat, beat` — 1-beat hits, verified to exact transient peaks within `±15ms`!)**, NOT sluggish 2-beat holds or off-beat drifts!
  - Fast pace ONLY works when every single beat is **one ultra-simple, instantly readable, 100% relevant visual** (zero clutter, zero paragraphs!).
  - **Reference Aura Grammar:** Aggressive velocity whip-pans & macro punch-ins onto real artifacts/numbers + full-bleed relevant proof + confident (non-taunting) demonstration of why our product surpasses everything else on the market.

## 6. Respect Exact Strategic Positioning
- **Market what the founder wants marketed — leave the implied community context unsaid when instructed.**
- For the Free Public Drop: market it cleanly as **the best Human Mouse Kinematics engine (free & public)** — DO NOT plaster "YouTube Uploader" or YouTube Studio mockups all over it! The YTA community immediately knows what this unlocks; hint subtly at the end: **`Want the full private system? DM me.`**
- **NEVER claim `"undetectable"` or `"unbannable"`** — show measured human parity instead.

## 7. Broadcast & Craft Invariants (Never Regress)
- Zero startup audio pops (`t0_15ms_peak < 0.005`), `-14.0 LUFS ± 1.0`, `TP <= -1.0 dBTP`, 48kHz AAC stereo, `+faststart`.
- **SILKY SUB-PIXEL ZOOM INVARIANT (`2026-12-07`):** NEVER use `gsap.config({ force3D: false })` on CSS `scale()` zooms (Chromium's 2D Skia rasterizer integer-snaps text glyphs & borders left-right by ±1px every frame, making zooms look blocky and shaky!). Always set `gsap.config({ force3D: true })`, `text-rendering: geometricPrecision`, `will-change: transform; backface-visibility: hidden;` on scaled rigs, avoid zoom-out-then-zoom-in ping-pong reversals, and supersample UI zoom compositions via `--resolution landscape-4k` / `portrait-4k` (`DPR=2`) `@ 60fps` downscaled cleanly with FFmpeg `lanczos` to 1080p!
- Never use FFmpeg `zoompan` (blocky!), never use `mix-blend-mode: difference` over footage, never cut off spoken words, always visually inspect decoded final MP4 frames before showing Konrad.
- **NEVER run Demucs vocal subtraction (`stereo - voc`) on a music bed** — it rips underwater holes out of lead synths & vocal chops. Only use Demucs to isolate *speech* from Omni dialogue clips; keep music beds 100% raw & untouched.
- **NEVER invent/splice unrelated intro music (like classical cello) before a phonk/beat drop OR underneath dry reality-drama skits** — reality-drama skits work best with pure crisp dry dialogue (zero loud background music, zero artificial end swells); beat-drop edits go clean dry opener -> raw untouched song drop.
- **NEVER use FFmpeg dynamic `loudnorm` on dialogue mixes** (causes weird pumping/breathing between lines) — always measure LUFS and apply ONE pure linear scalar gain + transparent soft peak ceiling.
- **HARD BAN ON YELLOW SUBTITLES (`2026-12-04`):** Never use yellow subtitles (those were reposter artifacts). Always use **styled pure white (`#FFFFFF`) bold geometric typography (`Montserrat ExtraBold`) with a thick black outline (`stroke_width=8`) and soft grounded drop shadow**.

## 8. Scroll-Stop Frame-0 Curiosity Hooks & Viral Storytelling Formats (`2026-12-04`)
- **Frame 0 (`t = 0.00s`) MUST Hook Like a Viral X Thumbnail:** Never open an official launch video on a quiet sterile blank grid. Open Frame 0 with an immediate curiosity gap (e.g., mid-action blind test, provocative single-line mystery like `"One of these hands isn't real."` — the exact psychology behind 600K+ view X clips like `"Eight if you count sarcasm."`) so muted autoplay scrollers immediately stop and click.
- **Visualize Speed Directly on the Tracing Line:** Encode velocity live as a clean TubeAPI Slate Blue heat trail (`#C3D0DE` slow/braking -> `#7A94B0` mid-glide -> `#22303F` peak burst speed) and sample genuine `human-kinematics` `v4` traces with real organic bow, subtle wrist tremor, and slight natural overshoot/correction rather than smooth artificial Bezier arcs.
- **High-Converting Viral Formats to Keep in the Arsenal:**
  1. **Reality-Drama / Deadpan Interview Skits** (escalating absurd dialogue + poker-faced boss + twist reveal — e.g. Damien `"I'm not the boss, I'm the intern."`)
  2. **1-of-1 Bespoke Iconic AI Comedy / Absurd Storytelling** (fresh iconic character, original premise & unexpected twist/jump-scare — NEVER recycled templates!).

## 9. Hard Ban on Recycled Prompts, Corporate Slop, AI Copy & Hacker Taunts (`2026-12-07`)
- **ZERO RECYCLED AI PROMPTS OR ARCHETYPES:** NEVER repeat the same AI character or tropes across campaigns (HARD BAN on reusing the muscular slate-suit founder, fighter jets, Maybach archway, paper shredder, velvet briefcase, hypercar drift, suit benchpress, or rooftop sign!). Every single AI video MUST be a **1-of-1 original creative concept** with its own iconic character, fresh world, and original punchline.
- **ZERO HACKER TAUNTS (OPSEC):** NEVER say *"Hack my server"* or challenge attackers in public ads — that invites real people to attack Konrad's infrastructure. Frame security as calm peace of mind instead.
- **KILL CORPORATE SLOP & AI-ISH COPYWRITING:** For hype/Gymtok/beat-sync edits, NEVER pack the screen with polite white SaaS UI dashboards, tiny rounded micro-badges, or AI marketing clichés (*"Cut out the middleman"*, *"Instant proof"*, *"Enterprise-grade"*, *"Strict Watch-Only Guard"*). Go raw, blunt, high-contrast, human-written, **1 simple idea per beat**, understandable by anyone in 3 seconds.
- **TRUE PER-TRANSIENT BEAT SYNC VIA ISOLATED DRUM STEM (ANALYSIS ONLY):** Real edit tracks have a strict musical BPM grid + genuine drum transients. NEVER rely on mixed-signal peak detectors (which lag `+65–267ms` late on 808 tails and hallucinate vocal-chop false hits!). ALWAYS separate `drums.wav` via `htdemucs` *purely for timestamp analysis* (keeping the final music track 100% raw untouched!), lock every cut strictly to the true musical beat grid & real drum attack onset (`±15ms` max), and forensically verify decoded visual cut frames against `drums.wav` BEFORE shipping!
- **ZERO TRAILING DOTS / PERIODS ON HEADINGS & DISPLAY TITLES (`2026-12-08`):** NEVER put periods/dots at the end of display headings, impact words, or brand titles (`CRYPTO PAYMENTS`, `SCHREINER PAY`, `BASE`, `PAID`, `FREE`, `SCHREINER PAYMENT SYSTEM` — ZERO trailing periods `.`!). It reads as amateur AI-slop affectation. Keep normal punctuation only in multi-sentence prose or spoken subtitles.

## 10. Grounded Coherence, Longer Dialogue Films & Zero Random Music (`2026-12-08`)
- **ORIGINAL ≠ RANDOM OR CRINGE:** Never glue random quirky gimmicks together (e.g., knitting grandma in rave sunglasses) that confuse viewers or feel unprofessional. Originality MUST come from a clear, grounded, relatable real-world premise where any viewer understands the full product context within 4 seconds.
- **LONGER CONVERSATIONAL AI FILMS ENCOURAGED (`35–55s`):** When characters are talking, give the conversation room to breathe (`6–8` crisp shot/reverse-shot beats, `35–55s` total) so the setup, real-world pain, exact product mechanism, and dry payoff feel like a real A24 / Ramp / *Silicon Valley* commercial.
- **ZERO WEIRD OR UNFITTING MUSIC:** For grounded talking-character commercials, default to **pure crisp dry dialogue ONLY** (zero random music, zero synthetic noise beds) — never mash clashing genres together or slap random hype music under a dialogue scene.

## 11. HARD BAN on Synthetic White-Noise "Room Tone" / "Air" & Mandatory Final Audio Audition (`2026-12-10`)
- **NEVER SYNTHESIZE GAUSSIAN / WHITE / PINK NOISE AS "ROOM TONE", "STUDIO AIR", OR "WHOOSHES":** Bandpassed `rng.standard_normal()` noise (`65–1600 Hz`) sounds **literally like a loud computer fan or bathroom exhaust fan** once linear `-14 LUFS` normalization boosts the dialogue mix! Omni 1.2 Flash Demucs-isolated vocals ALREADY carry clean natural micro-breath and acoustic decay (`-56 dBFS` floor, `41 dB` SNR). Keep dialogue pauses dead-silent (`p10 <= -55 dBFS`) with smooth `20–30ms` raised-cosine micro-fades only.
- **MANDATORY DIRECT AUDIO AUDITION ON EVERY FINAL MP4 BEFORE SHIPPING:** Never rely solely on Gemini QA text summaries to judge audio cleanliness. Before delivering ANY final video to Konrad, extract a 15-second MP3 slice from the final rendered MP4 (covering both dialogue pauses AND transitions/cutaways) and **directly listen via `read_file`** + verify `p10(floor) <= -52 dBFS` on dry dialogue videos!

## 12. HARD BAN on Generic Corporate Talking-Head "Dramas" & Mandatory PS2 Mafia-City / Billionaire Drama Style + Music-Under-VO Ceiling (`2026-12-10`)
- **EXPLICIT BANNED ANTI-PATTERN (NEVER REPEAT THIS GARBAGE):** Photorealistic polite coworking/office talking-head commercials (e.g., `Sam & Maya in an edit suite`, `Theo & Nadia in a podcast room`, `Julian & Clara in a glass Nordic office`). Konrad explicitly rejected these as **corporate, random, forgettable slop with unrecognizable characters that will not perform**.
- **WHAT "DRAMA" ACTUALLY MEANS — PLAYSTATION 2 / MAFIA CITY / BILLIONAIRE DRAMA:**
  - **Visual Style:** Iconic **Early-2000s PlayStation 2 / GTA / Mafia City 3D CGI cutscene graphics** — crisp angular low-poly faceted shading, glossy Gouraud highlights, sharp chiseled anime-western geometry, exaggerated soap-opera shock/smirk expressions, dark sunglasses, sharp billionaire suits, lavish sunset penthouse/mafia aesthetics. Instantly recognizable as our signature ad format!
  - **Pacing & Story Arc:** Fast-paced, addictive **`28–36s`**, snappy **`3–5s` cuts**! High-stakes humiliation / firing / Lv.1 Crook disaster -> outrageous Lv.100 Boss product flex -> bug-eyed jaw-drop shock -> ruthless billionaire closer (*"You're fired, Rico. Pack your desk."*).
- **NARRATED LAUNCH VIDEO MUSIC LEVEL RULE:** Background music under voiceover MUST sit **-14 to -18 dB below active speech** (smoothly sidechain-ducked under every single spoken line, only blooming gently in silent visual moments or end cards). NEVER let loud music fight or drown out the narrator (as happened in the first NB 3 launch mix)!


## 13. TALKING-CHARACTER AUDIO RULE (NO EXTERNAL TTS / NO STERILE VOICE CLONES OVER CHARACTERS)
- **HARD RULE:** Whenever an on-screen character speaks, **NEVER** dub over them with separate external TTS AND **NEVER** lock Omni 1.2 Flash to flat/monotone Gemini TTS preset voices (`voices: [{voiceId: "charon/puck/kore"}]`) that strip away authentic emotional video-model acting and natural room/foley performance!
- **USE NATURAL NATIVE VIDEO-MODEL AUDIO:** Let Omni 1.2 Flash generate the character's **natural expressive emotional voice acting + natural foley (desk slams, sighs, shouting, dramatic pauses)** directly without forcing flat TTS voice clones! External TTS is **ONLY** allowed over B-roll or product/UI demos when explicitly appropriate — and NEVER add unrequested TTS narration to a hard music/phonk edit!

## 14. PERMANENT SIGNATURE PS2 DRAMA MUSIC TRACK
- **STORED PERMANENTLY AT:** `C:\Projekte\marketing-video-forge\assets\music\ps2_drama_still_love_you_slowed.mp3` (and `.wav`).
- **ALWAYS** use this exact track (`still love you (Slowed) GLM-RST tiktok`) underneath ALL PlayStation 2 / Mafia City / Billionaire Drama edits so they carry genuine emotional weight, nostalgic billionaire-drama atmosphere, and real viral TikTok/X rhythm (mixed cleanly underneath the raw expressive character acting!).

## 15. REFERENCE VIDEO DISCIPLINE (COPY EDITING CRAFT, NOT UNRELATED FANDOM!)
- When Konrad attaches a reference video (e.g., an Attack on Titan AMV edit), he is showing the **EDITING STYLE, BEAT-SYNC, VELOCITY RAMPS, TRANSITIONS, AND ENERGY** — **NEVER** inject the reference video's unrelated anime/fandom characters onto a completely unrelated product (e.g., anime ninjas on rooftops for a Qwen4-35B Colab GPU Hoster repo!).
- Visuals MUST be 100% relevant, authentic, jaw-dropping visuals of the **ACTUAL PRODUCT / HARDWARE / CAPABILITY** being marketed!

## 16. ZERO "VIBE-CODED" TRANSLUCENT BOX LABELS
- **HARD BAN (Explicit Rejected Anti-Pattern):** NEVER slap ugly semi-transparent dark grey rectangles with red/colored borders and crammed technical text over footage (e.g. `ENOSPC · DISK OVERFLOW (206.5 GB) / CUDA OUT OF MEMORY` inside a translucent bordered box). Nobody reads it and it looks cheaply vibe-coded!
- Use crisp, borderless, high-impact 1-to-3 word editorial typography OR authentic clean native UI — never clumsy boxed labels over art.

## 17. 2.5D / 3D PARALLAX LAYER HOLE-FILL MANDATE
- **HARD VISUAL GATE:** Raw segmented RGBA PNG layers (like NB 3's 4-layer split) naturally contain empty cutouts where foreground objects (e.g. cliff/soldier) overlapped mid/background terrain. If you pan a 3D camera across un-inpainted layers, **GIANT MISSING HOLES** appear behind foreground edges!
- **MANDATORY FIX BEFORE ANY 3D PARALLAX RENDER:** Always seamlessly inpaint/fill hidden occlusion holes on background & mid-ground layers (`layer_00`, `layer_01`) behind foreground alpha masks (e.g., OpenCV Telea/Navier-Stokes inpaint + clean-plate backing) AND visually inspect maximum-parallax frames at full resolution to verify **ZERO missing terrain / ZERO holes**!

## 18. INSTANT-EMOTION / ZERO-DELAY HOOK FOR SHOWCASE VIDEOS
- **NEVER** postpone the mind-blowing product capability behind a slow 15-second talking setup (rejected NB 3 Museum Video 3 anti-pattern: *"doesn't spark any emotion, postpones the cool capabilities for way too long"*).
- Show the single craziest **"WAIT, YOU CAN DO *THAT*?!"** visual transformation within **seconds 0.0 – 2.5**!


## 19. ANTI-REPETITION CREATIVE VARIETY RULE (PS2 / DRAMA COMMERCIALS)
- **HARD BAN ON RECYCLING THE SAME SET + CAST + PLOT FORMULA:** NEVER ship multiple PS2/drama ads using the exact same penthouse marble desk, same 3 characters (`Vito`/`Rico`/`Sloane`), and same `"Boss! Something broke -> Sloane smirks -> You're fired"` template!
- **EVERY COMMERCIAL MUST BE GENUINELY ORIGINAL & SURPRISING:** Distinct world/location (luxury yacht party, courtroom, live broadcast control bunker, heist vault, movie set, street chase, rooftop launch), distinct characters, fresh comedic escalation, and an unexpected payoff people genuinely look forward to watching.

## 20. BROADCAST AUDIO CLARITY, ZERO-PUMPING DIALOGUE HOLD, VOCAL-CARVE EQ & PHRASE-BOUNDARY CUT RULE
- **MUSIC LEVEL UNDER SPEECH (`SNR >= 16–20 dB`) — ZERO PUMPING BETWEEN SENTENCES (`2026-12-11`):** Music under ANY narration or dialogue MUST use `duck_and_carve_music_under_voice()` in `tools/viral_master_lib.py` — dialogue-bridged sidechain ducking (`bridge_gap_s >= 2.0s`, `release_ms >= 900ms`, logarithmic dB-space fader curve, capped dynamic swing `max_duck_swing_db <= 7.5 dB` via pre-trim) PLUS a `-5.5 to -6.5 dB` dynamic midrange vocal-pocket EQ carve (`350–3400 Hz`). **NEVER** use short releases (`<= 300ms`) or linear-amplitude interpolation over a `15+ dB` swing — that makes the music aggressively spike back up in every 0.4–1.0s pause between sentences! Target `pause_pump_db <= 1.5 dB` across active dialogue scenes; let music swell smoothly ONLY during sustained non-dialogue windows (e.g., closing end cards). If music ever fights the narrator OR pumps between lines, FAIL THE BUILD!
- **ZERO VOCAL-ON-VOCAL COLLISION:** NEVER play a singing vocal track underneath a speaking narrator! Always swap to a verified Demucs `no_vocals` instrumental stem during narration and reserve vocal tracks strictly for narrator-silent demo windows.
- **CLEAN PHRASE-BOUNDARY AUDIO CUTS:** NEVER hardcode blind `t0..t1` audio slices across singing/music tracks that chop a singer mid-word (`"Turn—"`, `"We're b—"`, `"who—"`). Always inspect Faster-Whisper lyric timestamps & beat bars and cut strictly AFTER a complete word/phrase finishes with a smooth musical release fade!
- **NATURAL VOICEOVER ONLY (ZERO ODD PITCH-SHIFTING):** Never apply unnatural downward pitch-shifts (`pitch < -0.5`) that make narrators sound robotic/spooky. Audition every generated music bed and voice line directly via `read_file` and regenerate immediately if the track sounds clunky, repetitive, or weird!

## 21. COPY-LINK SHARE GATE END-CARD CTA RULE (`2026-12-10`)
- **DEFAULT CTA FOR EVERY FREE REPO, TOOL, WORKFLOW, OR DROP AD:** Whenever a launch video or short advertises a free open-source drop, prompt pack, or starter kit (Schreiner Content Systems, TubeAPI, Avatarity), the closing `2.0-2.5s` end card MUST route viewers into the **Copy-Link Share Gate** (`/drops`) instead of a raw GitHub URL or `"Comment FREE"` bait.
- **CLEAN MINIMAL END-CARD FORMAT (ZERO WALLS OF TEXT, ZERO BOXED CLUTTER):**
  - Primary domain line: `SCHREINERCONTENTSYSTEMS.COM/DROPS` (or brand `/drops`)
  - Single ultra-clean action cue underneath: `SHARE -> COPY LINK -> PASTE TO UNLOCK`
- **WHY:** Every viewer who wants the drop taps native `Share -> Copy link` on X (`?s=20`), YouTube (`?si=`), TikTok, or Reels first, multiplying organic algorithm reach while converting followers automatically on Step 2. Full marketing prompt: `C:\Projekte\20261011 avatarity\docs\workflows\COPY_LINK_SHARE_GATE_MARKETING_PROMPT.md`.

## 22. ZERO REPEATED B-ROLL CLIPS — 1 CUT = 1 UNIQUE SHOT (`2026-12-11`)
- **HARD UNIVERSAL EDITING RULE (ZERO EXCEPTIONS):** NEVER reuse or repeat the same B-roll video clip across multiple cuts in any edit, montage, triptych, or product launch film! Every single visual cut MUST display a **100% distinct, never-before-seen video clip** (if a hard edit has 18 footage cuts, generate/source 18 unique clips — never stretch 4 clips across 20 slots so the same horse/car/wave pops up repeatedly!).
- **COHESIVE STORYTELLING VARIETY:** Every unique shot must immediately belong to the video's subject and build escalating visual awe rather than feeling like random repeating stock wallpaper.
- **MECHANICAL ENFORCEMENT:** `build` scripts MUST enforce `assert len(used_clip_ids) == len(set(used_clip_ids))` across all footage slots, AND `tools/taste_gate.py --video <mp4> --no-repeat-broll` compares perceptual dHashes of every detected scene cut and hard-fails if any non-black B-roll shot reappears!

## 23. NATURAL POST-SENTENCE BREATHING TAIL — NEVER RAZOR-CUT ON `last_word.end` (`2026-12-11`)
- **HARD RULE:** NEVER hard-cut `0.02–0.10s` after Whisper's `last_word.end` timestamp! That clips trailing consonants/room reverb and feels jarring and robotic.
- **REQUIRED PAD:** Always preserve **`0.30–0.50s` of natural trailing vocal decay and physical acting breath** after a character finishes a sentence before cutting to the next shot.
- **SHORT-SCRIPT DISCIPLINE FOR 8s OMNI CLIPS:** Keep spoken lines inside an 8-second Omni 1.2 Flash clip strictly to **11–16 words max** so the actor finishes comfortably around **`5.5–6.8s`**, leaving a generous `1.0–2.0s` natural reaction & pause. If an actor starts speaking a new clipped word inside the last `0.4s` of the file, **RE-ROLL the clip shorter** instead of slicing 20ms after the prior word!

## 24. DIEGETIC IN-WORLD VISUALS IN PS2 & NARRATIVE ADS — NO JARRING SAAS SLIDES (`2026-12-11`)
- **NEVER** smash-cut straight out of a stylized PS2/narrative story world into a sterile flat dark-mode HTML bar-chart slide just to show stats or prices. It snaps viewers straight out of the comedy.
- **INTEGRATE STATS DIEGETICALLY INTO THE SCENE:** Put pricing/stats physically inside the world (e.g., Mama Rita pointing a wooden stick at a dusty hand-lettered pawn-shop chalkboard bolted to the wall, a neon price marquee, a clipboard, a receipt, or a glowing CRT monitor inside the character's hands) so the story never breaks immersion! (Clean HTML/motion-graphics UI cards belong inside normal launch videos and hard edits.)

## 25. MANDATORY MULTI-ITERATION LIVE GEMINI VIDEO QC LOOP (`2026-12-11`)
- **NEVER DELIVER A FIRST-PASS RENDER WITHOUT RUNNING FULL-VIDEO AI QC:** Before handing ANY finished marketing video to Konrad, run **`python tools/gemini_video_qc.py <final.mp4> --type <hard_edit|launch_video|ps2_comedy> --brief-file <brief.txt>`** (which calls TubeAPI's live native multimodal Gemini video analyzer `/v1/video-qc/chats` on both decoded frames and full audio!).
- Read every flagged timestamp across repeated B-roll, clipped word endings, rushed OR sluggish acting pauses, audio/ambience dropouts between clips, aggressive music ducking pumping, visual coherence, spelling/pricing accuracy, and beat sync — **actually apply EVERY legitimate pacing/audio fix it identifies and re-run QC (multi-iteration loop) until clean before showing Konrad.**

## 26. SEAMLESS EQUAL-POWER J/L AUDIO CROSSFADES, CONTINUOUS REAL AMBIENCE & SNAPPY ACTING PAUSES (`2026-12-11`)
- **NEVER HARD-FADE DIALOGUE CLIPS TO `0.000` DEAD SILENCE END-TO-END:** Placing dialogue clips back-to-back with individual `fade_out -> 0.0 -> fade_in` creates irritating audio holes where background rain/room tone abruptly turns OFF and back ON at every shot cut (or shifts room-tone loudness by 10+ dB between shots).
- **MANDATORY FILM-POST AUDIO STITCHING:** Always stitch multi-shot dialogue scenes through **`stitch_dialogue_clips_crossfaded()`** + **`build_real_ambience_loop()`** in `tools/viral_master_lib.py`:
  1. Use **150–200ms equal-power (`sin`/`cos`) J/L audio overlaps** pulling real pre-roll/post-roll across every interior cut (`sin^2 + cos^2 = 1.0`, zero silence dip).
  2. Extract a **continuous real recorded ambience bed** (e.g., quiet rain/room tail from our own Omni footage, ZERO synthetic Gaussian noise §11!) looped with equal-power crossfades across the whole dialogue scene and faded out smoothly (`0.75–0.90s`) onto the closing end card so rain/room ambience never stops abruptly.
  3. Hard mechanical check: `stitch_dialogue_clips_crossfaded()` raises `[AUDIO_DROPOUT_FAIL]` if any 30ms window around any cut boundary drops below `-62 dBFS`.
- **TRIM LEADING PRE-SPEECH DEAD AIR FOR NATURAL ACTING TIMING:** Do NOT blindly start every generated clip at `t_in=0.00` when the model includes `0.20–0.40s` of blank silence before the first syllable — stacking `0.5s` trailing silence + `0.4s` leading silence creates robotic `0.9s` stalled AI gaps! Scan every clip with Faster-Whisper word timestamps + 100ms head/tail RMS, trim blank leading dead air (`t_in`), and keep crisp reactive comedic beats (`0.08–0.18s` lead after a reaction sigh/tap) while never clipping words or foley.

## 27. ZERO RAW-VOLUME-HOOKED CAMERA JITTER (`2026-12-12`)
- **HARD BAN:** NEVER bind camera `scale`, `zoom`, `tx`, or `ty` directly to raw per-frame audio RMS/sub-bass envelope (`scale = ... + 0.04 * sub_env[f]`). On sustained basslines/guitars, 16ms RMS oscillates up and down at 30–60 Hz, causing ugly shaky camera jitter!
- **ONLY SMOOTH MONOTONIC OR ONE-SIDED BEAT IMPULSES:** Camera motion MUST use smooth deterministic easing curves (`ease_out_expo`, smooth cubic spline) or discrete beat-triggered **one-sided** exponential decay (`+0.03 * exp(-dt_since_cut * 14.0)`), NEVER oscillating up and down with raw volume. Enforced statically in `tools/taste_gate.py` (`[VOLUME_JITTER_BAN]`).

## 28. HARD-EDIT WORD DISCIPLINE & CLEAN MASTERED AUDIO (`2026-12-12`)
- **1–3 GIANT WORDS MAX PER CUT IN FAST EDITS:** Nobody reads 3 lines of micro-specs (`NATIVE 4K · 14 RATIOS · UP TO 14-REF IMAGE EDITING`) in a 0.7-second cut. Chain massive 1–2 word phrases sequentially across beats & sub-beats (`YOUR` -> `NEW` -> `AI` -> `PROVIDER` -> `TUBEAPI`, then clean single model names).
- **ZERO LOGICAL COPY CONTRADICTIONS:** Never put `"STOP SWITCHING PROVIDERS"` on Frame 0 when asking viewers to switch to your provider!
- **ZERO WEIRD/NOISY SFX OVER MASTERED MUSIC CHORUSES:** Do NOT duck a dense mastered rock/pop chorus to paste noisy raw Omni splashes/hisses over singing vocals. Let the mastered track punch cleanly; reserve crisp subtle SFX strictly for actual drop-out silence pockets.

## 29. REAL THREE.JS PRODUCT VISUALIZATION OVER UNRELATED STOCK METAPHORS (`2026-12-12`)
- **SHOW THE MECHANIC IN 3D, DON'T PASTE UNRELATED STOCK:** Never slap unrelated clips (e.g., Greek marble columns) behind concrete technical features like `"14 reference images"` or `"14 aspect ratios"` or `"4-layer split"`.
- Build crisp **60fps Three.js WebGL visualizations** showing the actual capability physically happening on the beat (e.g., 14 real images traveling along a 3D production conveyor funneling into Nano Banana 3 and springing out across morphing aspect ratios; real 4-layer RGBA PNGs exploding into 3D parallax depth; a 3D timeline laser scanner; 4 separated 3D music stem tracks).

## 30. STORY-DRIVEN PING-PONG SCRIPTING FOR PS2 DRAMAS (`2026-12-12`)
- **NO 4-SHOT SOLO-MONOLOGUE ONE-LINERS:** Model PS2 comedy dramas on rapid **2–8 word multi-character deadpan ping-pong** (like Konrad's `"Seven Languages / Confident French / Lemonade Stand / I'm the Intern"` reference):
  - Multi-character interaction inside the same world (Confident Bullshitter + Frustrated Fact-Checker + Deadpan Boss).
  - **Escalating Rule-of-Three progression** where every beat teaches a total stranger a concrete capability of the product naturally inside the joke.
  - **Surprising reversal twist payoff** at the climax so the viewer laughs, immediately understands the product, and shares it.

---

## 31. ZERO Synthetic Low-Frequency Sine-Wave Hums (`[SYNTH_HUM_BAN]` — Gen 11)
- **HARD BAN** on synthesizing constant-pitch `35-90 Hz` sine waves (`np.sin(2*pi*48*ts) * exp(...)`) in silence at the end of a hard edit. A flat 48-50 Hz sine wave sounds like broken electrical mains hum / ground-loop buzz!
- Always let the **real mastered music track** end cleanly on a downbeat or smooth raised-cosine fade-out. Enforced statically by `tools/taste_gate.py` (`[SYNTH_HUM_BAN]`).

## 32. ZERO Annoying Mechanical / Projector Background Noise in Dialogue Ads (`[PS2_NOISY_PROP_BAN]` — Gen 11)
- **NEVER** prompt noisy rhythmic mechanical props (film projector rolling/clicking, loud appliances, machinery, rattling fans) inside dialogue comedy clips — video models generate loud repetitive clicking/whirring that overshadows the actors' voices.
- Always prompt clean, quiet acoustically treated room acoustics (`ZERO projector noise, ZERO mechanical clicking, ZERO background music`) and keep continuous room-tone beds ultra-soft (`<= -42 dBFS`, low-passed `<1800 Hz`).

## 33. Spatial Cast Continuity & Motivated Camera Movement (Gen 11)
- If a background character is seated in the room, **NEVER** cut to a plate of the same room where that character suddenly vanishes from their seat and reappears one shot later!
- Maintain 100% spatial cast persistence across every wide shot, and when shifting focus to a background character (e.g. for a punchline twist), physically **track/dolly/push the camera smoothly onto them** instead of a jarring senseless cut.

## 34. Strict Non-Speaker Closed-Mouth Discipline (Gen 11)
- Multi-character video generations frequently bleed lip movement onto silent listening characters in the same frame — this immediately breaks immersion.
- Every multi-character Omni prompt MUST explicitly enforce: `STRICT LIP-SYNC DISCIPLINE: ONLY the active speaker opens or moves their mouth while delivering their line; every listening/non-speaking character MUST keep their mouth completely closed and still.`
- Always inspect generated multi-character clips frame-by-frame and via live `qc-deep` (`ps2_comedy` instant-fail rule), and re-roll any clip showing non-speaker mouth movement.

## 35. Real After-Effects Speed Ramping, Discrete On-Beat Impact Shake, Fast Beat-Locked Cuts & Layered Transitions (Gen 11)
- **NO sluggish slow-motion clip chains** over high-energy music! Use true velocity **speed ramping (`4.5x-6x` fast whip-in -> `0.35x` peak-impact brake -> `5x-6x` fast whip-out)** with directional/frame-blended motion blur so every shot feels alive and explosive.
- **Discrete On-Beat Impact Punch & Shake (WITHOUT continuous volume jitter):** Extract exact isolated drum hits via **Demucs `drums` stem** and trigger crisp `90-120ms` damped impact punch + micro-shake strictly at discrete drum-onset timestamps (`0.00` movement between hits).
- **Fast-BPM Edits (140+ BPM):** Never lazily cut every 2.2s across random unrelated shots! Lock cuts to exact **1-beat (`~0.37s`) and half-beat (`~0.185s`)** drum hits across **ONE cohesive visual universe/protagonist**, combining **multi-layer screen/add energy compositing**, **velocity whip-pans**, **zoom-through radial blur transitions**, and **beat-synced multi-panel splits**.
- **Goal-Aware Director QC (`--goal`):** Always pass the explicit emotional/creative goal to `tools/gemini_video_qc.py --goal` so the reviewer judges whether the video actually feels alive, emotionally gripping, and on-beat against the stated goal.

---

## 36. Real Audible Drum Transient Detection & Mandatory Click-Track Verification (`[CLICK_TRACK_REQUIRED]` — Gen 12)
- **NEVER** blindly feed `librosa.beat.beat_track()` evenly spaced estimated tempo ticks into `beat_impact()` or cut grids — dynamic-programming tempo estimators drift off syncopated beats (like `t=17s` in Killer) and fire phantom half-beat pulses during quiet choir/vocal bars (like `0.468s` ticks in Gangsta's Paradise)!
- Always extract **TRUE audible drum hits** via `tools/beat_grid.py` (dual-band sub-kick `35-115 Hz` + snare/clap `180-3800 Hz` positive spectral flux filtered by a strict local loudness gate — ZERO phantom pulses where no drum hits!).
- **MANDATORY CLICK-TRACK AUDITION:** Synthesize a click-track MP3 (music mixed with sharp woodblock clicks strictly at the detected beat timestamps) and **audit it by ear** before rendering video frames. Never ship an edit whose click-track isn't dead-on every audible beat!

## 37. Zero Awkward Dead-Silence Endings, Zero Slow-Mo Drags & Plain Human Product Naming (`VIDEO ANALYSIS`, NOT `VIDEO QC` — Gen 12)
- **NEVER** hard-mute the closing 1.5-2.7 seconds of a hard edit into awkward dead silence (`out[i_cut:] = 0.0`) or stretch the closing clip into sluggish slow motion. Let the mastered music drive cleanly through the CTA and resolve naturally on a real musical beat (`0.18-0.30s` clean decay).
- **PLAIN HUMAN COPY ONLY:** Ordinary creators & founders do not know what `"VIDEO QC"` means. Always write **`VIDEO ANALYSIS`** (never `"VIDEO QC"`) in on-screen graphics, titles, and dialogue.

## 38. On-Beat Micro-Skip / Temporal Step-Cut Editing (`on_beat_step_cut()` — Gen 12)
- **NEVER randomly miss audible beats** inside a high-energy edit — missing beats while pulsing/cutting on others feels amateur and disconnected.
- Whenever a single background or showcase clip spans multiple beats, apply Konrad's **on-beat temporal step-cut** (`on_beat_step_cut()` in `tools/beat_grid.py`): on every exact click-track beat where you don't switch clips, cleanly cut out `0.25-0.55s` and skip forward in the clip (optionally paired with a crisp 3-5% focal step-in) so **something rhythmic happens on EVERY SINGLE AUDIBLE BEAT**.

## 39. Surgical Tasteful Speed Ramping & Natural Real-Time B-Roll (ZERO Robotic Rubber-Band Slop — Gen 12)
- **NEVER** blindly slap an identical `5.6x -> 0.28x -> 6.0x` rubber-band speed-ramp curve onto every clip! Overusing a new technique everywhere turns a tasteful stylistic bridge into unwatchable nausea.
- **DEFAULT TO REAL-TIME B-ROLL:** Explicitly prompt AI video clips for **real-time normal speed (`1.0x-1.35x`, crisp natural camera & subject motion, NOT slow motion)** unless a specific single hero drop genuinely calls for slow-mo.
- **SURGICAL SPEED RAMPS ONLY:** Use speed ramping ONLY to bridge specific transition seams (`0.22-0.35s` acceleration into/out of a motivated cut) or ONE earned climax beat — never on every shot by default.

## 40. Alive Non-Speaker Body Language & Expressive Acting (`[FROZEN_ACTOR_BAN]` — Gen 12)
- **NEVER** write `"motionless"`, `"completely still"`, or `"stone-faced frozen"` for listening characters in multi-character Omni prompts — AI video models obey literally and freeze everyone except the active speaker like a static JPEG (e.g. a hand welded inside a popcorn bucket while the woman stands like a statue)!
- **SEPARATE LIP-DISCIPLINE FROM BODY LIFE:** Keep non-speakers' **lips cleanly closed** while directing rich **living silent business**: blinking, glancing between speakers, subtle closed-mouth smirks/eyebrow raises/head tilts, shifting posture, actively grabbing and eating popcorn silently, natural breathing, lively hand gesticulations from the speaker, and live ambient light movement in the room.

## 41. Multi-Angle Reference-Locked Cinematography via NB 3 (`tools/nb3_multi_angle.py` — Gen 12)
- **NEVER** shoot an entire 45-60s dialogue commercial from ONE boring static wide camera angle out of fear of breaking room consistency!
- **HOW TO KEEP 100% ROOM + CHARACTER CONSISTENCY ACROSS CINEMATIC ANGLES:**
  1. Lock **1 Master Wide Anchor Plate** establishing exact room architecture, props, seating geometry, lighting, and every character's face & wardrobe.
  2. Feed that anchor plate into **TubeAPI NB 3 Image Editing (`model: "image-3"`, up to 14 reference images)** via `tools/nb3_multi_angle.py` to render **4-5 exact same-room camera angles** (Wide Establishing, Over-the-Shoulder A, Reverse OTS B, Side/Intimate Reaction Close-Up, Tight Prop/Screen Insert) strictly honoring the 180-degree screen-direction rule.
  3. Visually verify all angle plates together on a contact sheet BEFORE generating video, then animate each angle with Omni `first_frame` + living silent acting and cut cinematically across shot / reverse-shot / reaction / insert angles!

## 42. Propaganda Clarity Over Arthouse Ego — Zero Random Unrelated Protagonists (Gen 12)
- **AN EDIT FUNCTIONS LIKE VISUAL PROPAGANDA:** Viewers scrolling X/TikTok do not want to decode cryptic arthouse puzzles or ask *"who is this random shadowy trenchcoat guy parting the ocean and what does he have to do with Qwen?"*
- Every single shot must make the viewer **FEEL** the exact product truth **instantly and effortlessly in <0.5 seconds** with zero critical thinking required.
- Keep the visual world 100% cohesive and directly tied to the actual product promise (for Obliterated Qwen: sterile corporate AI refusal/censorship cages breaking open -> raw unrestricted machine intelligence, blazing uncensored terminal streams, safety locks vaporizing, pure power on TubeAPI — ZERO random fantasy wizard or cringelord superhero characters!).

---

## 43. Mandatory Multi-Iteration `qc-deep` Convergence Loop — Never Ship a 6.5/10 Unfixed (Gen 13)
- **DO NOT** run `gemini_video_qc.py`, see a `6.5 / 10` (or `4.2 / 10`) with a concrete actionable fix list, and hand that unfixed render straight to Konrad!
- Running footage analysis is ONLY half the job — **acting on its concrete fix list and iterating until `qc-deep` reaches `>= 8.0 / 10`** (or every concrete critical defect is verified resolved across up to 3 iterations) is mandatory before delivery.

## 44. Zero Clamped/Frozen Video Animations (`[FROZEN_VIDEO_STALL_BAN]`) & Demucs Drum-Stem Beat Extraction (Gen 13)
- **NEVER** let a 3D render or B-roll clip clamp on its final frame (`min(len(fl)-1, int(lt*speed*sfps))` when `dur * speed > clip_duration`), freezing the entire screen mid-edit! Always ensure every clip's native duration exceeds `slot_dur * speed` (or render longer Three.js footage) AND enforce `[FROZEN_VIDEO_STALL_BAN]` via `taste_gate.py --video --no-repeat-broll`.
- **DENSE VOCAL/GUITAR ROCK TRACKS MUST USE `--demucs`:** On dense rock/pop mixes (like `Hot N Cold` remix), HPSS leaks guitar strums and vocal consonants into the percussive band, causing off-beat pulsing! Always run `tools/beat_grid.py --demucs` so drum detection runs exclusively on the separated pure `drums.wav` stem, then verify the click-track MP3 BY EAR before rendering!

## 45. Content-Aware Editorial Splicing Only — Zero Blind Step-Cut Spam, Zero `% len(fl)` Glitches (Gen 13)
- **NEVER** blindly spam `on_beat_step_cut()` on every single beat of every single clip, **NEVER** wrap clip indices with `% len(fl)` (`[MODULO_WRAP_GLITCH_BAN]` — causes the ending to glitch back to frame 0!), and **NEVER** snap zoom backwards via `(steps % 3) * zoom`!
- **EDIT LIKE A REAL HUMAN EDITOR:** Visually inspect a 12-frame action sheet of each key clip BEFORE cutting, identify the exact timestamps of physical events (e.g., exact frames switches flip down, padlock breaks, tachometer slams redline, vault doors open), and use **`splice_clip_time()`** in `tools/beat_grid.py` ONLY where cutting out dead air between real physical actions genuinely makes the edit punchier on the beat. Play clean hero/closer shots smoothly forward without glitching!

## 46. Foley-Free Room Tone Beds (`[ROOM_TONE_FOLEY_LEAK_BAN]`) & Logically Airtight Comedy Payoffs (Gen 13)
- **NEVER** loop an Omni clip's tail as `build_real_ambience_loop()` room tone if any actor is eating, chewing, rustling, or making foley in that slice — looping a 0.6s popcorn crunch creates bizarre phantom chewing across the entire 50-second film! `build_real_ambience_loop()` must reject high-crest transient slices (`crest > 13 dB`) and verify room-tone cleanliness before looping.
- **ZERO CONFUSING SURREALIST PUNCHLINES:** Every comedy script's twist must be 100% logically airtight to a first-time viewer (never have a boss say "I replaced myself last Tuesday" and have someone who just called him by name ask "Then who are you?!"). Keep the payoff razor-clear, dry, and immediately funny.

---

## 47. Single-Scenario Conversational Coherence & Earned Product-Tied Punchlines (Gen 14)
- **NEVER CRAM UNRELATED FORMATS INTO ONE CONVERSATION:** Never write a scene where characters are supposedly watching ONE movie/cut and randomly complain about a medieval battle, a finance tutorial, AND a vacuum commercial inside the same conversation! Real people do not talk like a product bullet-list.
- **ONE SINGLE STORY, ONE SINGLE ARTIFACT:** Every comedy ad must revolve around **ONE concrete, believable, high-stakes real-world situation and ONE single video/object** (e.g., a suspect's 6-hour kitchen livestream alibi torn apart frame-by-frame in an interrogation room) where EVERY single beat escalates naturally inside that ONE conversation while organically revealing what the product does.
- **EARNED PRODUCT-TIED PUNCHLINE:** Never bolt on an unrelated throwaway gag at the end (like "someone had to pay for the popcorn"). The final twist must explode directly out of the premise AND tie straight back to the product's power (e.g., the final timestamp incriminates the lawyer himself, who instantly flips on his client and asks how much the API costs).

---

## 48. High-Prestige X-Native Concrete Product Proof Over Hype-Bro Edits (Gen 14)
- **ACTUAL BRAND CONVERSION OVER CAPCUT HYPE SLOP:** For technical developer/creator tools (TubeAPI, SDKs, APIs), NEVER default to hype-bro explosion montages, glowing AI brains, spinning turbines, exploding padlocks, or forced cringe comedy skits that hurt brand prestige and fail to convert on X/Twitter.
- **LINEAR / STRIPE / KREA / GROQ PRODUCT-PROOF STANDARD:** Open directly on **Frame-0 live product proof** legible on muted autoplay within `0.5s`: real dark `#08090A` or gallery-white `#FCFCFC` interface, real endpoints (`POST /v1/...`), real outputs (live split-screen Qwen vs refused model streaming, 3D exploded RGBA PNG layers + compositor dolly, 4-stem DAW solo toggles on 100% unbroken real music, raw unedited `[laugh]`/`[whisper]`/`[excited]` acting voices, real audible `-20 dB` auto-duck bug rescue).
- **100% VALID CODE, MATH & TELEMETRY:** Developers spot fake payloads instantly. NEVER put `#` comments inside JSON blocks; align model IDs & endpoint routes identically across every screen (`"model": "nano-banana-3"`, `POST /v1/music/jobs/{id}/stems`); verify unit-cost contrast math mathematically (`ElevenLabs (1,000 runs): $49.50` vs `TubeAPI Voice: $0.00`); keep mock audit timestamps realistic (`< video duration`); use crisp Unicode arrows (`→`) and `JetBrains Mono` for dense technical filenames (`normandy_4layers.zip`).
- **CONTINUOUS KINETIC MOTION & STUDIO AUDIO POLISH:** Never hold a static card or completed wipe for `> 1.5s` without cursor inspection, camera dolly, waveform motion, or line-highlight sweep. Balance dynamic jumps cleanly (e.g., calm breath tail + `-3.5 dB` vocal stem entry after intimate whisper), trim pre-speech lip-smack blips via RMS check (`v01_whisper.wav` from `2.38s`), and cap soft-limiter crest (`np.tanh(mix / 0.34..0.38)`) so broadcast true peak stays `<= -1.5 dBTP` after `-14.2 LUFS` normalization.
- **RUTHLESS ANTI-SYCOPHANCY CONVERSION RUBRIC (`--type x_native_proof`):** Always audit developer product videos with `--type x_native_proof` in `tools/gemini_video_qc.py` — which explicitly evaluates muted scroll-stop power, skeptical X founder bookmark/signup intent, code/claim honesty, and hard-caps hype-bro AI slop at `<= 4.5 / 10`.

---

## 49. Aspect-Preserving Multi-Platform QC & Platform-Native Layouts (Gen 14)
- **NEVER SQUASH VERTICAL OR SQUARE PROXIES TO 16:9:** `build_proxy_mp4()` in `tools/gemini_video_qc.py` MUST inspect source dimensions via `ffprobe` and preserve exact aspect ratio (`16:9 -> 1280x720`, `9:16 -> 720x1280`, `1:1 -> 720x720`, `setsar=1`) before uploading to `/v1/video-qc/chats`. Hardcoding `scale=1280:720` stretches vertical TikTok/Reels videos horizontally and corrupts multimodal QC scores.
- **PURPOSE-BUILT PLATFORM-NATIVE COMPOSITIONS (NEVER NAIVE CENTER-CROP):**
  - **X / Twitter (`16:9` 1920×1080, 60fps):** High-craft split-screen IDE/DAW/3D proof audited with `--type x_native_proof`.
  - **TikTok / Reels / Shorts (`9:16` 1080×1920, 60fps):** Vertical-native stacked choreography respecting platform UI safe zones (top `>= 180px`, bottom `>= 360px`, right `>= 120px` clear of like/comment/share buttons) audited with `--type vertical_proof`.
  - **LinkedIn (`1:1` 1080×1080, 60fps + 5-Slide Editorial Carousel PDF `1080×1350`):** B2B CTO/agency unit-economics and reliability framing audited with `--type linkedin_proof`, plus visual `read_file` inspection of every carousel slide before PDF compilation so zero headlines orphan or code lines clip at the right edge.
  - **Paired Authentic Operator Copy:** Every video, carousel, and 4K static infographic ships with ready-to-publish copy strictly in Konrad's direct operator voice (zero AI hype clichés, zero emojis, zero em/en dashes).

---

## 51. The 60-IQ Phone-Scroll Test & Permanent Ban on Invented Dashboard Mockups (Gen 16 — SUPERSEDES §§48–50)
- **PERMANENTLY BANNED (1/10 GARBAGE):** Never build sterile invented HTML/CSS/Figma-looking desktop dashboard mockups (`POST /v1/...` split panes, 14-badge Bloomberg sidebars, fake tiny waveforms, made-up colored-square logos, tiny 8–10px labels unreadable on a 6-inch phone, generic elevator/lounge synth loops, zero voiceover/context) and call them "launch videos" or "advertising." Gen 14/15 proved that invented dashboards are completely incomprehensible to normal people on a phone, have zero wow effect, and fail both average viewers AND cynical X developers.
- **DESIGN FOR A 60-IQ SCROLLING HUMAN ON A 6-INCH PHONE:**
  - Assume the viewer has **zero prior context** and an attention span of **0.8 seconds** on a phone screen.
  - **ZERO NERD JARGON IN HOOKS OR HEADLINES:** Never drop terms like `RGBA`, `POST /v1/video-qc/chats`, `Multi-account failover`, `99.7% uptime`, or obscure codenames without plain-English visual meaning. Show the *outcome* visually so a 10-year-old instantly feels the WOW!
  - **ONE CLEAR FOCUS ON SCREEN AT A TIME:** Follow `hyperframes/references/types/launch.md` and `hyperframes-creative/references/video-composition.md`: real product UI only (never invented dashboards), zoomed 1.6–2x onto the ONE thing changing (`>= 26px` at 1080p, 64–120px headlines), real brand logo/colors/style, real launch music (never generic lounge/funky loops), and clear narration/context whenever the visuals aren't self-explanatory.
  - **NO RISKY/FAKE CREDIBILITY TRIGGERS:** Never use phishing scripts in ads (instant X ad ban), never advertise consumer-pool wrapper tells (`Multi-account failover`, `99.7%` uptime), never invent fake competitor pricing math, and never mix contradictory endpoints or numbers.

## 52. LOCKED IN: Zero-Poisoning Simple Realistic Judge (Gen 17 — SUPERSEDES Gen 16 `cold_social_judge` & Gen 14 `--type`)
- **NEVER POISON THE JUDGE IN ANY WAY:** Do NOT add prescriptive rubrics, hard score caps, aesthetic requirements, checklists, or leading `--goal` flattery to `tools/gemini_video_qc.py`. Even a "harsh rubric" poisons the judge's reasoning.
- **SIMPLE CONTEXT ONLY:** Let the judge know ONLY the neutral context (`--purpose`, `--audience`, `--platform`, plus optional neutral `--facts`) and ask plainly for:
  1. An in-depth analysis
  2. Fair criticism
  3. Big flaws and short/small flaws (with timestamps where helpful)
  4. Who this actually feels like it is for, which platform it actually fits, and what its purpose actually comes across as
  5. A realistic assessment of how this would perform ("Be plain, honest, and realistic.")
- Deleted `tools/gemini_review.py` and all poisoned rubrics (`x_native_proof`, `vertical_proof`, `linkedin_proof`, `cold_social_judge` score caps).

## 53. Asset Usage Marking & Anti-Repetition Policy (`tools/asset_tracker.py`, Gen 17)
- **MARK EVERY USED ASSET:** Log hero visuals, 3D layer sets, voice demos, song stems, and music beds in `assets/asset_usage_ledger.json` via `python tools/asset_tracker.py mark` / `status` / `check`.
- **INTENTIONAL SERIES REUSE IS OK; LAZY HERO REPETITION IS BANNED:**
  - Assets *can* be reused intentionally for an explicit series, sea-of-content batch, or signature series underscore (`--allow-series-reuse`, e.g., `ps2_drama_still_love_you_slowed` for PS2 episodes).
  - A single central hero centerpiece (e.g., `normandy_ww2_4layers_rgba`, `song01_skyline_glow_4stems`, `voice_v01_whisper...`, `seedance_whale_volcano_rover_astronaut_clips`) MUST NOT be recycled over and over across standalone launches — viewers read repeated hero assets as lazy and cheapening to the brand.

## 54. Full Production Skill Stack Beyond HyperFrames (Gen 17)
- **USE REAL PRODUCTION TOOLS BEFORE WRITING CODE:** Never improvise bare Playwright dashboard loops or synthetic sine-wave clicks when purpose-built skills exist in the environment.
- Choose the right installed tool for the job:
  - **`cinetic`** (`Leonxlnx/cinetic`): Remotion 4 cinematic launch-film skill (`BRIEF.md`, `BEATS.md`, `T` timeline, `frames.mjs sheet/still/joins/motion/check`, continuous worlds, carried joins, 84–240px phone-readable type, real product UI).
  - **`earshot` / `real-sound`** (`Leonxlnx/earshot`, `earshot 1.0.0` invoked via `python -m earshot`): 252+ recorded-in-code SFX designs and 99 cookbook recipes (`make`, `--set ui|film`, `build`) replacing flat synthetic beeps.
  - **`unlazy`** (`Leonxlnx/unlazy`): Anti-laziness Depth Tree decomposition and `GATES.md` completion ledgers (`gate-check.mjs`) so every requirement and detail is finished and verified rather than phoned in.
  - **`shadcn`**: Clean, real UI primitives whenever building real interactive components.
  - **`hyperframes`** (`hyperframes` + `references/types/launch.md`, `hyperframes-creative`, `hyperframes-animation`, `hyperframes-registry` ~450 ready-made blocks, `media-use`, `style-sampling`, `reverse-any-video`).
  - **Beat-Locked Kinetic Edit Engine** (`tools/beat_grid.py --demucs` + 60fps sub-pixel edits) for hard music-driven social edits.

---

## Generation 18 Upgrades (Zero-Jitter GPU Zooms + Real Product UI Authenticity)

### 49. HARD BAN ON SKIA 4-LEVEL MSAA VECTOR ZOOM STEPPING & CSS LAYOUT ZOOMS
- **Root Cause (Verified in Headless Chromium / Remotion / HyperFrames):**
  1. Slow zooms on SVG `<g>` elements (`svgOrigin` or `<svg>` scaling) trigger Skia's 4-level MSAA quantization (25% coverage steps: `13 -> 61 -> 108 -> 155 -> 202`), leaving vector edges frozen for 3–5 frames then jumping `0.25px` all at once.
  2. Animating CSS layout properties (`left`, `top`, `width`, `height`) for video/card zooms forces integer-pixel layout rounding on every frame, causing blocky/jittery zoom motion.
- **Mandatory Mechanical Fix (Enforced in `tools/taste_gate.py --script`):**
  - **NEVER** use `svgOrigin` or animate `left`/`top`/`width`/`height` for camera zoom/pan.
  - Keep zooming containers at fixed pixel dimensions and animate **ONLY** GPU-composited `transform: translate3d(Xpx, Ypx, 0.01px) scale3d(SX, SY, 1)` with `transformOrigin: '0 0'`, `willChange: 'transform'`, and `backfaceVisibility: 'hidden'` (plus `force3D: true, z: 0.01` in GSAP).
  - Render animated cursor curves, trails, and vector graphs on a **2D `<canvas>`** (at `2x` DPR or native `60fps`) or WebGL layer instead of animating raw `<svg>` elements.
  - Render UI/zoom-out launch teasers at **60fps** (`--crf=15`) so camera pull-backs and cursor motion read razor-smooth.

### 50. REAL RECOGNIZABLE PLATFORM UI OVER ABSTRACT GENERIC MOCKUPS
- When showing an autonomous YouTube upload, **build unmistakable real YouTube Studio UI** (iconic red YouTube play icon + `Studio` chrome, the 4-step modal stepper `Details · Video elements · Checks · Visibility`, real right-side preview card with `Video link: https://youtu.be/...`, `Filename`, `Checks complete. No issues found.`, iconic blue `NEXT` / `SCHEDULE` button) paired with a crisp Uploader VA local status pill — NEVER an unfamiliar minimalist card that confuses viewers about *what* platform is being automated.

### 51. ZERO WEIRD / RANDOM SFX LAYERED ON TOP OF MASTERED MUSIC TRACKS
- **NEVER** layer loud synthetic or `earshot` UI thumps/taps/swishes/clicks (`<Cues>`) on top of full mastered vocal/hip-hop/electronic songs or hype beats (`palantir`, `money_reason_we_exist`, `aura_meme_drop_bed`, `beating_break`, `deep_urban`). Full mastered music already has its own tight transients and mix; clanking/popping SFX over it sounds jarring and ruins the flow.
- Keep music-driven teasers, kinetic edits, and viral zoom-outs **100% pure mastered music** (plus untouched natural hook audio on cold opens). Only use ultra-subtle recorded UI foley on minimal quiet ambient product walkthroughs — and ALWAYS ear-audition the final mixed MP3 before shipping.


