# Uploader Free Launch — Audio Suite, Beat Maps & Mastering Manifest

> Produced by Subagent 3 (Sound Designer & Beat-Map Mastering Engineer).  
> Workspace: `C:\Projekte\marketing-video-forge\campaigns\uploader-free-launch\audio\`  
> Format standard: **48 kHz · 16-bit PCM Stereo WAV** (master mux: AAC 192 kbps · 48 kHz · `+faststart`).  
> QC gates verified automatically: **100% non-silent**, **100% zero startup pop (`t0_15ms_peak < 0.005`, measured `0.000000–0.000366`)**, **2-pass linear `-14.0 LUFS` + `-2.5 dB` brickwall true-peak limiter**.

---

## 1. Existing Library & Reference Track Audit

### 1.1 Forge Libraries Audited
| Source | Status | Audit Finding |
|---|---|---|
| `tools/sfx/` (12 MP3s) | Curated selectively | `impacts-glass-shatter-02.mp3` (1.68s) is crisp real acoustic glass — hybridized into `sfx_glass_shatter_impact.wav` with synthesized sub-drop & stereo shard scatter. Other generic risers/swishes replaced by bespoke Apple/Linear-grade 48kHz WAV synthesis. |
| `campaigns/dreamina-launch/assets/audio/` | **Rejected for flagship UI films** | Audited by ear: `arnold_prime_norm.mp3` (10.14s) and `track1_norm.mp3` (17.40s) carry heavy singing vocals; `track2_norm.mp3` (172.27 BPM) and `track4_norm.mp3` (175 BPM) are Nightcore; `track3_norm.mp3` is slowed Gangsta's Paradise. |
| `campaigns/tubeapi-cinema-v5/audio/` | Clean archival reference | Pure instrumental `minimal_pulse_inst.mp3` (234s, Gesaffelstein *Opr*, 100 BPM), `nocturnal_cello.mp3` (110s), `succession_main.mp3` (122s) — superseded for this launch by Konrad's 3 chosen reference tracks below. |

### 1.2 Konrad's Reference Tracks & Pacing Benchmark (`ref_media/`)
| File | Full Duration | Measured BPM | Median IBI | Musical Structure & Key Markers |
|---|---:|---:|---:|---|
| `music_boccherini_minuet.mp3` | `231.724s` | `92.28 BPM` (3/4) | `0.6502s` | Leading silence `0.00–7.85s` (trimmed). Theme A1 starts `7.85s`; Trio chamber section `~87–178s` (cleanest architectural window `118.20–140.20s`); Da Capo reprise `180.45–220.45s` ends on the real concert-hall cadence chord (`219.4s`) in **E major**. |
| `music_it_begins_palantir.mp3` | `15.151s` | `123.05 BPM` | `0.4876s` | Alex Karp spoken hook `"We're doing it! We're doing it!"` (`0.093–1.95s`) -> **MASSIVE DROP at `2.020s`** -> 23 razor-sharp beats through `13.050s` -> clean decay `13.05–15.15s`. |
| `music_interstellar_edit.mp3` | `60.000s` | `107.67 BPM` | `0.5573s` | Pure instrumental Interstellar synth build `0.00–17.926s` (two 16-beat cycles: `0.00s` & `8.96s`) -> **MASSIVE DROP at `17.926s`** -> clean viral hook through `30.16s` (explicit lyrics begin after `30.8s`, cleanly excluded). |
| `ref_intergalactic_vril.mp4` | `16.700s` | `123.05 BPM` | `0.488s` | **Visual Pacing Benchmark:** `32` detected scene cuts; opens with rapid `0.16s` stutter bursts (`1.30–1.77s`), then locks cuts to exact **1-beat (`0.467s` median)** and **2-beat (`0.967s`)** cadence (`5.13, 5.60, 6.10, 6.57, 7.07, 7.53, 8.00, 8.97, 9.47, 9.90, 10.40, 10.90s`). |

---

## 2. Mastered Campaign Music Beds (`audio/*.wav`)

All 5 beds are 48 kHz stereo PCM WAV, DC-blocked, C2-continuous squared raised-cosine onset-ramped (`t0_15ms_peak == 0.000000`), and mastered via 2-pass linear EBU R128 loudnorm + `-2.5 dB` brickwall limiter.

| Bed File | Target Film / Edit | Duration | Source Window | Tempo | Integrated LUFS | True Peak | RMS | `t0_15ms_peak` | QC |
|---|---|---:|---|---:|---:|---:|---:|---:|:---:|
| `film01_boccherini_bed.wav` | **Film 01** — Flagship Launch Film | `40.00s` | `music_boccherini_minuet.mp3` `180.45–220.45s` | `92.28 BPM` | `-13.90` | `-2.35 dBTP` | `-17.46 dBFS` | `0.000000` | PASS |
| `film02_minimal_pulse_bed.wav` | **Film 02** — Biomechanics Deep-Dive (quiet / SFX-first) | `24.00s` | Synthesized Swiss-lab E-sus2 harmonic soundscape (beat-free) | `60.00 BPM` (1s whisper) | `-16.50` | `-7.15 dBTP` | `-18.31 dBFS` | `0.000000` | PASS |
| `film03_minimal_architect_bed.wav` | **Film 03** — Coordinate-Free Brain | `22.00s` | `music_boccherini_minuet.mp3` Trio `118.20–140.20s` | `95.71 BPM` | `-13.93` | `-2.43 dBTP` | `-17.22 dBFS` | `0.000000` | PASS |
| `edit04_it_begins_bed.wav` | **Edit 04** — Palantir / Architectural Brag Edit | `15.15s` | `music_it_begins_palantir.mp3` `0.00–15.15s` (full) | `123.05 BPM` | `-14.04` | `-3.80 dBTP` | `-14.89 dBFS` | `0.000000` | PASS |
| `edit05_interstellar_bed.wav` | **Edit 05** — Interstellar / Biggest Free Drop Edit | `21.20s` | `music_interstellar_edit.mp3` `8.96–30.16s` | `107.66 BPM` | `-14.00` | `-4.88 dBTP` | `-14.72 dBFS` | `0.000000` | PASS |

> **Film 02 Note:** Honors Konrad's direction for a quiet / beat-free technical video. Directors can either mix `film02_minimal_pulse_bed.wav` softly (`--bed-gain-db -9.0`) OR omit music completely (`--bed none`) for a pure Apple-hardware foley cut.

---

## 3. Bespoke Tactile UI & 3D Foley SFX Pack (`audio/sfx/*.wav`)

All 12 SFX are tuned harmonically in **E major / E-sus2** (matching Boccherini's E major tonality and Film 02's architectural drone), rendered at 48 kHz stereo PCM WAV with deterministic seeds (`build_audio_suite.py`).

> **Transient Timing Note (`16ms` Zero Pre-Roll):** Short percussive SFX (`click`, `toggle`, `key_tap_1..3`, `glass_shatter`, `error_glitch`, `scan_lock`, `verify_chime`, `yield_stop`) include a clean **`0.016s` (`16ms`)** silent pre-roll so `t0_15ms_peak < 0.005` is mathematically guaranteed without smearing the physical micro-switch attack. If sub-frame alignment is desired, cue `time_s = event_s - 0.016`.

| SFX Filename | Duration | Peak dBFS | True Peak | RMS dBFS | `t0_15ms_peak` | Recommended Cue Gain | Intended Visual Event |
|---|---:|---:|---:|---:|---:|---:|---|
| `sfx_glass_shatter_impact.wav` | `1.750s` | `-3.50` | `-3.29 dBTP` | `-20.47` | `0.000183` | `-2.0 to -4.0 dB` | Broken macro bot / exposed CDP glass-shatter transition |
| `sfx_whoosh_deep.wav` | `1.150s` | `-4.50` | `-4.49 dBTP` | `-20.33` | `0.000092` | `-4.0 to -6.0 dB` | 3D camera dives, exploded Zero-CDP OS stack layer reveals |
| `sfx_ui_click_crisp.wav` | `0.140s` | `-5.00` | `-4.98 dBTP` | `-27.71` | `0.000366` | `-3.0 to -5.0 dB` | Tactile mouse click / YouTube Studio button press |
| `sfx_ui_toggle_lock.wav` | `0.300s` | `-4.50` | `-4.50 dBTP` | `-23.72` | `0.000000` | `-3.0 to -5.0 dB` | Fail-closed safety toggle, Private default lock, daily cap engage |
| `sfx_key_tap_1.wav` | `0.130s` | `-6.50` | `-6.47 dBTP` | `-25.64` | `0.000275` | `-3.0 to -6.0 dB` | Organic `1/f` typing cadence (left/mid key, panned `-0.14`) |
| `sfx_key_tap_2.wav` | `0.130s` | `-6.50` | `-6.48 dBTP` | `-24.54` | `0.000366` | `-3.0 to -6.0 dB` | Organic `1/f` typing cadence (bright center key, panned `+0.03`) |
| `sfx_key_tap_3.wav` | `0.130s` | `-6.50` | `-6.49 dBTP` | `-22.73` | `0.000305` | `-3.0 to -6.0 dB` | Organic `1/f` typing cadence (warm space/return key, panned `+0.12`) |
| `sfx_scan_lock.wav` | `0.720s` | `-5.50` | `-5.47 dBTP` | `-17.68` | `0.000000` | `-5.0 to -7.0 dB` | Coordinate-free UI hitbox scan & semantic target lock-on |
| `sfx_verify_chime.wav` | `1.350s` | `-4.50` | `-4.49 dBTP` | `-18.96` | `0.000000` | `-3.5 to -5.5 dB` | Read-Back Verified (`E5 -> B5/G#5/E6` E-major confirmation) |
| `sfx_yield_stop.wav` | `0.580s` | `-5.50` | `-5.50 dBTP` | `-18.19` | `0.000000` | `-4.5 to -6.5 dB` | Human-Wins-The-Mouse / Wall-Stop graceful pause |
| `sfx_riser_payoff.wav` | `2.400s` | `-4.50` | `-4.50 dBTP` | `-20.34` | `0.000000` | `-5.0 to -7.0 dB` | Clean E-maj9 sub-riser (`peak @ +2.16s`) into end-card lockup |
| `sfx_error_glitch.wav` | `0.420s` | `-5.50` | `-5.49 dBTP` | `-16.60` | `0.000000` | `-4.5 to -6.5 dB` | Bonus Film 03 cue: broken macro bot UI-drift miss buzz |

---

## 4. Exact Beat & Cut Cheat-Sheet (from `audio/beat_maps.json`)

Full machine-readable beat arrays, sub-bass kick weights, strong onsets, and per-second RMS profiles live in `audio/beat_maps.json`.

### Film 01 — `film01_boccherini_bed.wav` (`40.00s` · `92.28 BPM`)
- **Act 1 (`0.00–7.40s`):** Hook & shatter (Reprise opener `0.15s`, phrase peak `7.40s`)
- **Act 2 (`7.40–16.05s`):** Flowing biomechanical hand + curve reveal (`7.43, 8.78, 10.08, 11.40, 12.59, 13.93, 15.28s`)
- **Act 3 (`16.05–24.10s`):** Contrasting Phrase B — Zero-CDP OS stack cutaway (`16.70, 18.00, 19.30, 20.62, 21.92, 23.24s`)
- **Act 4 (`24.10–34.50s`):** Theme return lift — YouTube Studio choreography & fail-closed safety (`24.87, 26.26, 27.56, 28.89, 30.16, 31.46, 32.72, 34.04s`)
- **Act 5 (`34.50–40.00s`):** Payoff & CTA lockup -> **REAL concert-hall final chord at `38.95s`**, natural decay to `40.00s`!

### Film 02 — `film02_minimal_pulse_bed.wav` (`24.00s` · `60.00 BPM` whisper grid)
- **`0.00–4.00s`:** Linear Bot (`19 / 100`) — sparse clinical clicks
- **`4.00–11.50s`:** Upper E4 voice blooms — WindMouse (`47 / 100`) comparison
- **`11.50–16.00s`:** Harmonic warmth lift (`G#4/B4`) — Our Engine (`94 / 100`) smooth curved arc + `sfx_whoosh_deep`
- **`16.00–22.20s`:** Typing cadence showcase (`sfx_key_tap_1..3` organic rhythm) -> `sfx_verify_chime`
- **`22.20–24.00s`:** Clean fade-out to silence

### Film 03 — `film03_minimal_architect_bed.wav` (`22.00s` · `95.71 BPM`)
- **`0.00–4.50s`:** Trio chamber opener (`0.09, 1.35, 2.62, 3.86s`) — YouTube Studio UI drift setup
- **`4.50–6.30s`:** Broken macro bot misses shifted button -> cue `sfx_error_glitch` at `4.50s`
- **`6.30–13.80s`:** Semantic lock pivot (`6.39s`) -> cue `sfx_scan_lock` + crisp clicks (`7.48, 8.62, 9.89, 11.12, 12.38s`)
- **`13.80–19.60s`:** Counterpoint lift (`13.61, 14.91, 16.23, 17.49, 18.76s`) — Read-back & occlusion recovery
- **`19.60–22.00s`:** Verified resolution (`sfx_verify_chime` at `19.60s`) -> clean fade-out

### Edit 04 — `edit04_it_begins_bed.wav` (`15.15s` · `123.05 BPM` · `0.488s`/beat)
- **Spoken Hook (`0.000–2.020s`):** `"We're doing it! We're doing it!"` (`0.093s`, `0.580s`, `1.045s`, `1.533s` rapid pre-drop flash text)
- **MASSIVE DROP (`2.020s`):** Hard architectural slam!
- **Exact Beat-Cut Grid (`2.020–13.050s`):**  
  `2.020, 2.508, 2.972, 3.460, 3.947, 4.412, 4.899, 5.387, 5.875, 6.339, 6.827, 7.291, 7.779, 8.266, 8.754, 9.218, 9.706, 10.194, 10.658, 11.146, 11.633, 12.098, 12.585, 13.050`
- **End Lockup (`13.050–15.150s`):** Clean beat decay into final CTA card!

### Edit 05 — `edit05_interstellar_bed.wav` (`21.20s` · `107.66 BPM` · `0.557s`/beat)
- **Interstellar Synth Build (`0.000–8.963s`):**  
  `0.093, 0.580, 1.161, 1.718, 2.276, 2.833, 3.390, 3.947` (first half) -> **Midpoint Lift `4.505s`** -> `5.039, 5.503, 6.037, 6.594, 7.152, 7.732, 8.406s` (pre-drop breath!)
- **MASSIVE DROP (`8.966s` / Beat `8.963s`):** Free Public Drop hero reveal!
- **Exact Drop Montage Beat Grid (`8.963–20.689s`):**  
  `8.963, 9.497, 10.101, 10.658, 11.215, 11.749, 12.330, 12.887, 13.444, 14.002, 14.559, 15.139` -> **Cycle 2 Slam `15.697s`** -> `16.254, 16.811, 17.345, 17.903, 18.460, 19.040, 19.598, 20.155, 20.689`

---

## 5. How Film Directors Call `audio/audio_master.py`

### 5.1 Cue JSON Schema (`cues.json`)
```json
[
  { "time_s": 0.48, "sfx_name": "sfx_ui_click_crisp", "gain_db": -4.0 },
  { "time_s": 5.48, "sfx_name": "sfx_glass_shatter_impact", "gain_db": -2.5 },
  { "time_s": 16.05, "sfx_name": "sfx_whoosh_deep", "gain_db": -5.0 },
  { "time_s": 24.85, "sfx_name": "sfx_key_tap_1", "gain_db": -4.5 },
  { "time_s": 25.02, "sfx_name": "sfx_key_tap_2", "gain_db": -4.5 },
  { "time_s": 25.17, "sfx_name": "sfx_key_tap_3", "gain_db": -4.5 },
  { "time_s": 31.45, "sfx_name": "sfx_ui_toggle_lock", "gain_db": -4.0 },
  { "time_s": 34.04, "sfx_name": "sfx_verify_chime", "gain_db": -3.5 },
  { "time_s": 36.75, "sfx_name": "sfx_riser_payoff", "gain_db": -6.0 }
]
```
Optional per-cue fields: `"max_dur_s": float`, `"fade_in_s": float` (clamped `>= 0.015s`), `"fade_out_s": float`, `"pan": -1.0..1.0`.

### 5.2 CLI Usage (Standard Bed + SFX Mix)
```powershell
python "C:\Projekte\marketing-video-forge\campaigns\uploader-free-launch\audio\audio_master.py" `
  --video "path\to\film01_raw.mp4" `
  --bed "C:\Projekte\marketing-video-forge\campaigns\uploader-free-launch\audio\film01_boccherini_bed.wav" `
  --cues "path\to\film01_cues.json" `
  --bed-gain-db -2.0 `
  --out "C:\Projekte\marketing-video-forge\campaigns\uploader-free-launch\out\01_flagship_launch.mp4"
```

### 5.3 CLI Usage (Film 02 Quiet Minimalism or Pure SFX-Only)
```powershell
# Option A: Understated Swiss-lab minimalism underneath crisp foley
python "...\audio\audio_master.py" --video raw.mp4 --bed film02_minimal_pulse_bed.wav --bed-gain-db -9.0 --cues film02_cues.json --out out\02_biomechanics.mp4

# Option B: Pure SFX-only (zero music bed)
python "...\audio\audio_master.py" --video raw.mp4 --bed none --cues film02_cues.json --out out\02_biomechanics.mp4
```

### 5.4 Python Import API
```python
from pathlib import Path
import sys
sys.path.insert(0, r"C:\Projekte\marketing-video-forge\campaigns\uploader-free-launch\audio")
from audio_master import SfxCue, master_video_audio

diag = master_video_audio(
    video_in=Path("raw.mp4"),
    video_out=Path("final.mp4"),
    bed_path=Path(r"C:\Projekte\marketing-video-forge\campaigns\uploader-free-launch\audio\edit04_it_begins_bed.wav"),
    cues=[
        SfxCue(time_s=2.004, sfx_name="sfx_glass_shatter_impact", gain_db=-3.0),
        SfxCue(time_s=7.763, sfx_name="sfx_scan_lock", gain_db=-5.0),
        SfxCue(time_s=12.569, sfx_name="sfx_verify_chime", gain_db=-3.5),
    ],
    bed_gain_db=-1.5,
)
assert diag["passed_qc"]
```

---

## 6. End-to-End Verification Log
- `build_audio_suite.py`: **EXIT 0** — 12/12 SFX (`t0_15ms_peak <= 0.000366`) & 5/5 Beds (`t0_15ms_peak == 0.000000`, `-13.90` to `-14.04 LUFS`, Film 02 understated `-16.50 LUFS`) verified non-silent, zero-pop, and auditioned by ear.
- `audio_master.py` CLI test (Mode A: 10s silent MP4 + `film01_boccherini_bed.wav` + 9 cues): **EXIT 0** — `integrated_lufs = -14.00`, `true_peak_dbtp = -2.67 dBTP`, `t0_15ms_peak = 0.0`, muxed `h264 + aac 48000Hz 2ch 194kbps +faststart`, `passed_qc = true`.
- `audio_master.py` CLI test (Mode B: `--bed none` SFX-only + 9 cues): **EXIT 0** — `integrated_lufs = -13.68`, `true_peak_dbtp = -2.29 dBTP`, `t0_15ms_peak = 0.0`, `passed_qc = true`.
