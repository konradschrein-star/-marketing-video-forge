r"""One-time bulk ingestion of ALL discovered music tracks from Konrad's Downloads and past campaigns
into `C:\Projekte\marketing-video-forge\music_vault\`, with deduplication, vibe/DMCA tagging,
and pre-computed drum-stem beat grids for the top high-velocity edit tracks.
"""
from __future__ import annotations

import json
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import music_vault as mv  # noqa: E402

DL = Path(r"C:\Users\konra\Downloads")
CAMP = Path(r"C:\Projekte\marketing-video-forge\campaigns")


def find_dl(prefix: str) -> Path | None:
    for p in DL.iterdir():
        if p.is_file() and p.suffix.lower() in (".mp3", ".wav", ".m4a", ".flac") and prefix.lower() in p.name.lower():
            return p
    return None


def main() -> None:
    specs: list[dict] = [
        # --- KONRAD'S DOWNLOADS (Viral Social / Gymtok / Rave / Cinema Edit Audio) ---
        {
            "src": find_dl("#Gymtok #gymedit"),
            "id": "gymtok_phonk_drop",
            "title": "Gymtok Phonk Drop (99.21 BPM)",
            "vibes": ["hype", "gymtok", "phonk", "brutalist", "bass-drop"],
            "dmca_safe": False,
            "best_formats": ["brutalist-drum-locked-kinetic", "aura-meme"],
            "notes": "Verified 99.21 BPM zero-drift groove; slice 2.0s-24.8s has buildup roll 2.75-5.10s, silence 5.16s, nuclear drop 7.44s.",
            "recommended_slice": {"start_s": 2.0, "dur_s": 22.8},
            "analyze_drums": False,  # We copy our already-verified exact 99.21 BPM grid below!
        },
        {
            "src": find_dl("#rave #song #hardtechno"),
            "id": "rave_hardtechno_headphones",
            "title": "Rave Hardtechno / Hardstyle",
            "vibes": ["rave", "hardtechno", "hardstyle", "high-bpm", "adrenaline"],
            "dmca_safe": False,
            "best_formats": ["brutalist-drum-locked-kinetic", "tactile-macro-hardware-asmr"],
            "notes": "High-energy hardtechno/hardstyle banger for ultra-fast developer/product hype drops.",
            "analyze_drums": True,
        },
        {
            "src": find_dl("TikTok video #7705832305037757716"),
            "id": "tiktok_viral_77058323",
            "title": "TikTok Viral Edit Track #77058323",
            "vibes": ["tiktok", "viral-edit", "modern", "punchy"],
            "dmca_safe": False,
            "best_formats": ["brutalist-drum-locked-kinetic", "unhinged-confessional-character"],
            "notes": "Curated viral TikTok edit audio from Konrad's Downloads.",
            "analyze_drums": True,
        },
        {
            "src": find_dl("Zyzz Legacy Hardstyle"),
            "id": "zyzz_legacy_hardstyle",
            "title": "Zyzz Legacy Hardstyle",
            "vibes": ["hardstyle", "euphoric", "gym", "anthem", "triumphant"],
            "dmca_safe": False,
            "best_formats": ["brutalist-drum-locked-kinetic", "tonal-whiplash-jumpscare"],
            "notes": "Euphoric Zyzz hardstyle anthem — insane comedic contrast if paired with a boring/mundane task or big product drop.",
            "analyze_drums": False,
        },
        {
            "src": find_dl("ECZODIA - OV3RDRIVE"),
            "id": "eczodia_ov3rdrive_techno",
            "title": "ECZODIA - OV3RDRIVE",
            "vibes": ["industrial", "hard-techno", "dark", "mechanical", "overdrive"],
            "dmca_safe": False,
            "best_formats": ["brutalist-drum-locked-kinetic", "tactile-macro-hardware-asmr"],
            "notes": "Relentless industrial overdrive techno — ideal for speed/throughput/benchmark hardware edits.",
            "analyze_drums": False,
        },
        {
            "src": find_dl("Arnold schwarznegger prime"),
            "id": "arnold_prime_gym",
            "title": "Arnold Prime Gym Motivation Edit",
            "vibes": ["gym", "short-punch", "motivational", "classic-edit"],
            "dmca_safe": False,
            "best_formats": ["brutalist-drum-locked-kinetic", "silent-physical-metaphor"],
            "notes": "Punchy ~10s classic gym edit audio.",
            "analyze_drums": False,
        },
        {
            "src": find_dl("Alfie Castley - Killer, Baby"),
            "id": "alfie_castley_killer_baby",
            "title": "Alfie Castley - Killer, Baby",
            "vibes": ["swagger", "dark-pop", "anti-hero", "cinematic", "confident"],
            "dmca_safe": False,
            "best_formats": ["unhinged-confessional-character", "silent-physical-metaphor"],
            "notes": "Charismatic villain/anti-hero dark-pop swagger track for cinematic character pieces.",
            "analyze_drums": False,
        },
        {
            "src": find_dl("money is the reason we exist"),
            "id": "money_reason_we_exist",
            "title": "Money Is The Reason We Exist Monologue Edit",
            "vibes": ["monologue", "finance", "wolf-of-wall-street", "hype", "ironic"],
            "dmca_safe": False,
            "best_formats": ["tonal-whiplash-jumpscare", "vhs-1993-infomercial-rip"],
            "notes": "Spoken-word finance/money edit audio — hilarious with deadpan satire or zero-fee payment contrast.",
            "analyze_drums": False,
        },
        {
            "src": find_dl("Gangsta's Paradise - Slowed"),
            "id": "gangstas_paradise_slowed",
            "title": "Gangsta's Paradise (Slowed)",
            "vibes": ["slowed", "choir", "empire", "ominous", "dramatic"],
            "dmca_safe": False,
            "best_formats": ["deadpan-bureaucracy-window", "evening-news-emergency"],
            "notes": "Slowed iconic dark choir — legendary for dramatic over-serious satire of mundane tech problems.",
            "analyze_drums": False,
        },
        {
            "src": find_dl("Godfather Song"),
            "id": "godfather_mafia_strings",
            "title": "The Godfather Theme Strings",
            "vibes": ["mafia", "italian", "strings", "syndicate", "classic-cinema"],
            "dmca_safe": False,
            "best_formats": ["syndicate-drama", "deadpan-bureaucracy-window"],
            "notes": "Classic mafia syndicate theme for crime-drama sketches.",
            "analyze_drums": False,
        },

        # --- CAMPAIGN VAULT (DMCA-Safe Classical / Minimalist / Cinema + Viral Reference Beds) ---
        {
            "src": CAMP / "uploader-free-launch" / "ref_media" / "music_boccherini_minuet.mp3",
            "id": "boccherini_minuet_classical",
            "title": "Boccherini String Quintet Minuet (Public Domain)",
            "vibes": ["classical", "baroque", "pastoral", "ironic-comedy", "luxury", "dmca-safe"],
            "dmca_safe": True,
            "best_formats": ["tonal-whiplash-jumpscare", "tabletop-diorama-craft", "mockumentary-field-study", "motion-product-drop"],
            "notes": "100% DMCA-safe public domain sunny classical strings — proven gold for meadow/spa comedy & luxury launch films.",
            "analyze_drums": False,
        },
        {
            "src": CAMP / "tubeapi-cinema-v5" / "audio" / "minimal_pulse_inst.mp3",
            "id": "minimal_pulse_instrumental",
            "title": "Minimal Architectural Pulse Instrumental",
            "vibes": ["minimal", "clean", "product-launch", "precision", "dmca-safe"],
            "dmca_safe": True,
            "best_formats": ["split-screen-live-proof", "tactile-macro-hardware-asmr", "motion-product-drop"],
            "notes": "Clean DMCA-safe understated minimalist pulse for flagship product launches & technical explainers.",
            "analyze_drums": False,
        },
        {
            "src": CAMP / "tubeapi-cinema-v5" / "audio" / "nocturnal_cello.mp3",
            "id": "nocturnal_cello_solo",
            "title": "Nocturnal Solo Cello",
            "vibes": ["cello", "thriller", "tense", "minimal", "drama", "dmca-safe"],
            "dmca_safe": True,
            "best_formats": ["deadpan-bureaucracy-window", "mockumentary-field-study", "evening-news-emergency"],
            "notes": "DMCA-safe solo cello — use ONLY for pure moody thriller/drama (NEVER splice before a phonk drop!).",
            "analyze_drums": False,
        },
        {
            "src": CAMP / "uploader-free-launch" / "audio" / "film03_minimal_architect_bed.wav",
            "id": "minimal_architect_bed",
            "title": "Minimal Architect Precision Bed",
            "vibes": ["minimal", "hardware", "clean", "modern", "dmca-safe"],
            "dmca_safe": True,
            "best_formats": ["tactile-macro-hardware-asmr", "split-screen-live-proof", "cinema-3d-launch"],
            "notes": "Crisp DMCA-safe 48kHz architectural launch bed.",
            "analyze_drums": False,
        },
        {
            "src": CAMP / "uploader-free-launch" / "ref_media" / "music_interstellar_edit.mp3",
            "id": "interstellar_trailer_drop",
            "title": "Interstellar Cinema Trailer Edit",
            "vibes": ["cinematic", "epic", "fomo-teaser", "orchestral-drop", "organ"],
            "dmca_safe": False,
            "best_formats": ["brutalist-drum-locked-kinetic", "cinema-3d-launch"],
            "notes": "Iconic Interstellar teaser trailer drop audio.",
            "analyze_drums": True,
        },
        {
            "src": CAMP / "uploader-free-launch" / "ref_media" / "music_it_begins_palantir.mp3",
            "id": "palantir_it_begins_edit",
            "title": "Palantir 'It Begins' Tense Edit",
            "vibes": ["palantir", "classified", "tense", "fomo-teaser", "percussive"],
            "dmca_safe": False,
            "best_formats": ["brutalist-drum-locked-kinetic", "evening-news-emergency"],
            "notes": "Short tense Palantir-style classified launch teaser track.",
            "analyze_drums": False,
        },
        {
            "src": CAMP / "uploader-free-launch" / "viral_omni" / "audio" / "aura_ref_raw_48k.wav",
            "id": "aura_meme_drop_bed",
            "title": "Original Aura Meme Drop Bed (48kHz Raw)",
            "vibes": ["aura-meme", "drop", "viral-x", "hype"],
            "dmca_safe": False,
            "best_formats": ["aura-meme", "brutalist-drum-locked-kinetic"],
            "notes": "Raw untouched 48kHz Aura drop bed — always keep raw (ZERO Demucs subtraction on music!).",
            "analyze_drums": True,
        },
        {
            "src": CAMP / "tubeapi-cinema-v5" / "audio" / "succession_main.mp3",
            "id": "succession_boardroom_theme",
            "title": "Succession Prestige Boardroom Theme",
            "vibes": ["prestige", "boardroom", "satire", "piano", "corporate-parody"],
            "dmca_safe": False,
            "best_formats": ["reality-drama-boardroom-skit", "evening-news-emergency", "deadpan-bureaucracy-window"],
            "notes": "Classic corporate-satire prestige strings & piano beat.",
            "analyze_drums": False,
        },
        {
            "src": CAMP / "dreamina-launch" / "assets" / "audio" / "track1_norm.mp3",
            "id": "dreamina_pureflex_edit",
            "title": "Dreamina Pureflex Edit Bed",
            "vibes": ["short-edit", "punchy", "clean-beat", "hype"],
            "dmca_safe": False,
            "best_formats": ["brutalist-drum-locked-kinetic"],
            "notes": "Compact high-energy edit track from Dreamina/TubeAPI pureflex cut.",
            "analyze_drums": False,
        },
        {
            "src": CAMP / "dreamina-launch" / "assets" / "audio" / "track2_norm.mp3",
            "id": "dreamina_dark_pulse_edit",
            "title": "Dreamina Dark Pulse Edit Bed",
            "vibes": ["dark", "pulse", "short-edit", "electronic"],
            "dmca_safe": False,
            "best_formats": ["brutalist-drum-locked-kinetic"],
            "notes": "Dark rhythmic electronic edit bed.",
            "analyze_drums": False,
        },
        {
            "src": CAMP / "dreamina-launch" / "assets" / "audio" / "track3_norm.mp3",
            "id": "dreamina_empire_edit",
            "title": "Dreamina Empire Edit Bed",
            "vibes": ["empire", "dramatic", "heavy-beat", "hype"],
            "dmca_safe": False,
            "best_formats": ["brutalist-drum-locked-kinetic", "cinema-3d-launch"],
            "notes": "Heavy dramatic empire edit track.",
            "analyze_drums": False,
        },
        {
            "src": CAMP / "dreamina-launch" / "assets" / "audio" / "track4_norm.mp3",
            "id": "dreamina_hype_drop_edit",
            "title": "Dreamina Hype Drop Edit Bed",
            "vibes": ["hype", "drop", "fast", "short-edit"],
            "dmca_safe": False,
            "best_formats": ["brutalist-drum-locked-kinetic"],
            "notes": "Fast punchy drop track for short vertical cuts.",
            "analyze_drums": False,
        },
        {
            "src": CAMP / "tubeapi-cinema-v6" / "_asset_cache" / "score_filmset.mp3",
            "id": "cinema_score_filmset",
            "title": "Cinema Score — Filmset",
            "vibes": ["cinematic", "warm", "editorial", "dmca-safe"],
            "dmca_safe": True,
            "best_formats": ["mockumentary-field-study", "tabletop-diorama-craft", "tactile-macro-hardware-asmr"],
            "notes": "Clean editorial score from TubeAPI cinema v6.",
            "analyze_drums": False,
        },
        {
            "src": CAMP / "tubeapi-cinema-v6" / "_asset_cache" / "score_pipeline.mp3",
            "id": "cinema_score_pipeline",
            "title": "Cinema Score — Pipeline",
            "vibes": ["tech", "precision", "driving", "dmca-safe"],
            "dmca_safe": True,
            "best_formats": ["split-screen-live-proof", "tactile-macro-hardware-asmr"],
            "notes": "Driving minimalist tech score from TubeAPI cinema v6.",
            "analyze_drums": False,
        },
    ]

    ingested = 0
    for sp in specs:
        src = sp["src"]
        if src is None or not Path(src).is_file():
            print(f"[MISSING] {sp['id']} ({src})")
            continue
        print(f"Ingesting {sp['id']} <- {Path(src).name} ...")
        mv.ingest_track(
            src_path=Path(src),
            track_id=sp["id"],
            title=sp["title"],
            vibes=sp["vibes"],
            dmca_safe=sp["dmca_safe"],
            best_formats=sp["best_formats"],
            notes=sp["notes"],
            recommended_slice=sp.get("recommended_slice"),
            run_drum_analysis=sp.get("analyze_drums", False),
        )
        ingested += 1

    # Attach our already-verified exact 99.21 BPM pure drum-stem grid for `gymtok_phonk_drop`
    src_grid = CAMP / "kpay-launch" / "audio" / "verified_99bpm_grid.json"
    if src_grid.is_file():
        beats = json.loads(src_grid.read_text(encoding="utf-8"))
        grid_doc = {
            "track_id": "gymtok_phonk_drop",
            "slice_start_s": 2.0,
            "slice_dur_s": 22.8,
            "bpm": 99.21,
            "beat_s": 0.6048,
            "phase_t0_s": 0.330,
            "silence_cutout_s": 5.165,
            "drop_candidate_s": 7.440,
            "beats": beats,
        }
        (mv.GRIDS_DIR / "gymtok_phonk_drop.json").write_text(json.dumps(grid_doc, indent=2) + "\n", encoding="utf-8")
        cat = mv.load_catalog()
        if "gymtok_phonk_drop" in cat["tracks"]:
            cat["tracks"]["gymtok_phonk_drop"]["drum_grid"] = "music_vault/grids/gymtok_phonk_drop.json"
            cat["tracks"]["gymtok_phonk_drop"]["verified_bpm"] = 99.21
            cat["tracks"]["gymtok_phonk_drop"]["verified_phase_t0_s"] = 0.330
            cat["tracks"]["gymtok_phonk_drop"]["drop_candidate_s"] = 7.440
            mv.save_catalog(cat)

    # Also store the clean pre-sliced 22.8s gymtok WAV & our custom Bliss/Finanzamt SFX pack under music_vault/sfx/
    sfx_dst = mv.VAULT_DIR / "sfx"
    sfx_dst.mkdir(parents=True, exist_ok=True)
    for sfx_src_dir in [
        CAMP / "kpay-launch" / "audio" / "bliss_sfx",
        CAMP / "uploader-free-launch" / "audio" / "sfx",
    ]:
        if sfx_src_dir.is_dir():
            for f in sfx_src_dir.glob("*.wav"):
                shutil.copy2(f, sfx_dst / f.name)

    print(f"\nDONE: Ingested {ingested} unique music tracks -> {mv.TRACKS_DIR}")
    print(f"Catalog saved -> {mv.CATALOG_PATH}")


if __name__ == "__main__":
    main()
