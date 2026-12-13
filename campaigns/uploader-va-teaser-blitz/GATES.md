# Acceptance Gates: Uploader VA Absolute Aura Drop & Viral Hook Blitz (12 Clean Cuts)

- [x] G1: All 4 cinetic TSX films pass Rule 49 (Skia/layout zoom ban) and Rule 51 (zero SFX over mastered songs) via `taste_gate.py`
  CHECK: python ../../tools/taste_gate.py --script ../uploader-va-v1-release/cinetic-studio/src/films/teaser/HookZoomOutAutoUpload.tsx ../uploader-va-v1-release/cinetic-studio/src/films/teaser/TonightKineticTeaser.tsx ../uploader-va-v1-release/cinetic-studio/src/films/teaser/AuraBestInWorldKinetic.tsx ../uploader-va-v1-release/cinetic-studio/src/films/teaser/PeakHybrid1x1.tsx
  EXPECT: TASTE_GATE PASSED (0 issues)
  EVIDENCE: automatic-evidence=v1; definition-sha256=4caa3ffe729b759b6eafb3e68f576b323fe3115a42a8e849e700eefae57a678c; exit=0; EXPECT=matched; output-sha256=2871c52826739854127f4ca86084d00889217126b4eb201759a8799ac67c3d6d; output-bytes=30; shell=C:\WINDOWS\system32\cmd.exe; cwd=C:\Projekte\marketing-video-forge\campaigns\uploader-va-teaser-blitz; path=30ad6ad8c3bb/54 entries
- [x] G2: 60fps GPU Real YouTube Studio Zoom-Out films (`01`, `02`) pass `taste_gate.py`
  CHECK: python ../../tools/taste_gate.py --video out/01_hook_rope_zoomout_autoupload_4x5.mp4 out/02_hook_donkey_zoomout_autoupload_4x5.mp4
  EXPECT: TASTE_GATE PASSED (0 issues)
  EVIDENCE: automatic-evidence=v1; definition-sha256=87abece232fb2f1e332e229d17b87fcff8d61efd22856db473976d2f59c7bc7c; exit=0; EXPECT=matched; output-sha256=2871c52826739854127f4ca86084d00889217126b4eb201759a8799ac67c3d6d; output-bytes=30; shell=C:\WINDOWS\system32\cmd.exe; cwd=C:\Projekte\marketing-video-forge\campaigns\uploader-va-teaser-blitz; path=30ad6ad8c3bb/54 entries
- [x] G3: Unhinged Aura Hook edits (`03`, `04`) pass `taste_gate.py --no-repeat-broll`
  CHECK: python ../../tools/taste_gate.py --video out/03_hook_rope_chinese_aura_9x16.mp4 out/04_hook_donkey_chinese_aura_9x16.mp4 --no-repeat-broll
  EXPECT: TASTE_GATE PASSED (0 issues)
  EVIDENCE: automatic-evidence=v1; definition-sha256=fb4047b04bf9eb881632dd207ba4dcdfa12ff476c84f183942deef84b8f55d2c; exit=0; EXPECT=matched; output-sha256=2871c52826739854127f4ca86084d00889217126b4eb201759a8799ac67c3d6d; output-bytes=30; shell=C:\WINDOWS\system32\cmd.exe; cwd=C:\Projekte\marketing-video-forge\campaigns\uploader-va-teaser-blitz; path=30ad6ad8c3bb/54 entries
- [x] G4: "THE FUNERAL" Mascot Aura Drop (`05`, `05b`) passes `taste_gate.py --no-repeat-broll` with zero tail-loop glitch
  CHECK: python ../../tools/taste_gate.py --video out/05_mascot_cinema_aura_vol2_4x3.mp4 out/05b_mascot_cinema_aura_vol2_9x16.mp4 --no-repeat-broll
  EXPECT: TASTE_GATE PASSED (0 issues)
  EVIDENCE: automatic-evidence=v1; definition-sha256=bca93a905bda5c383ca601d6e7498fb1c807ebc5020ee68ff7060d97c9d20b8d; exit=0; EXPECT=matched; output-sha256=2871c52826739854127f4ca86084d00889217126b4eb201759a8799ac67c3d6d; output-bytes=30; shell=C:\WINDOWS\system32\cmd.exe; cwd=C:\Projekte\marketing-video-forge\campaigns\uploader-va-teaser-blitz; path=30ad6ad8c3bb/54 entries
- [x] G5: All 4 60fps Kinetic Aura cuts (`06`, `06b`, `07`, `07b`) pass `taste_gate.py`
  CHECK: python ../../tools/taste_gate.py --video out/06_teaser_tonight_kinetic_fomo_9x16.mp4 out/06b_teaser_tonight_kinetic_fomo_1x1.mp4 out/07_aura_drop_best_in_world_9x16.mp4 out/07b_aura_drop_best_in_world_1x1.mp4
  EXPECT: TASTE_GATE PASSED (0 issues)
  EVIDENCE: automatic-evidence=v1; definition-sha256=d69337146474dd0e6debb529532de58bb80dbd55ba4e0aff6bee46750311b53f; exit=0; EXPECT=matched; output-sha256=2871c52826739854127f4ca86084d00889217126b4eb201759a8799ac67c3d6d; output-bytes=30; shell=C:\WINDOWS\system32\cmd.exe; cwd=C:\Projekte\marketing-video-forge\campaigns\uploader-va-teaser-blitz; path=30ad6ad8c3bb/54 entries
- [x] G6: Both 60fps Peak 1:1 Hybrid Macro + Minimal UI cuts (`08`, `09`) pass `taste_gate.py`
  CHECK: python ../../tools/taste_gate.py --video out/08_peak_hybrid_uploader_va_1x1.mp4 out/09_peak_hybrid_best_in_world_1x1.mp4
  EXPECT: TASTE_GATE PASSED (0 issues)
  EVIDENCE: automatic-evidence=v1; definition-sha256=409486b83400fafa9d3f5e3fa50c10e74e860d4411d3b71b1a969d263f81fa65; exit=0; EXPECT=matched; output-sha256=2871c52826739854127f4ca86084d00889217126b4eb201759a8799ac67c3d6d; output-bytes=30; shell=C:\WINDOWS\system32\cmd.exe; cwd=C:\Projekte\marketing-video-forge\campaigns\uploader-va-teaser-blitz; path=30ad6ad8c3bb/54 entries
- [x] G7: All 12 final clean MP4s + copy delivered to `C:\Users\konra\Downloads\uploader_va_teaser_blitz` and fresh Unhinged Aura pool logged in `assets/asset_usage_ledger.json`
  CHECK: python -c "import json; from pathlib import Path; d=Path(r'C:\Users\konra\Downloads\uploader_va_teaser_blitz'); req=['01_hook_rope_zoomout_autoupload_4x5.mp4','02_hook_donkey_zoomout_autoupload_4x5.mp4','03_hook_rope_chinese_aura_9x16.mp4','04_hook_donkey_chinese_aura_9x16.mp4','05_mascot_cinema_aura_vol2_4x3.mp4','05b_mascot_cinema_aura_vol2_9x16.mp4','06_teaser_tonight_kinetic_fomo_9x16.mp4','06b_teaser_tonight_kinetic_fomo_1x1.mp4','07_aura_drop_best_in_world_9x16.mp4','07b_aura_drop_best_in_world_1x1.mp4','08_peak_hybrid_uploader_va_1x1.mp4','09_peak_hybrid_best_in_world_1x1.mp4','TWITTER_TEASER_BLITZ_POSTS.md']; assert all((d/f).is_file() and (d/f).stat().st_size>1000 for f in req); led=json.loads(Path('../../assets/asset_usage_ledger.json').read_text(encoding='utf-8')); ids=[a['asset_id'] for a in led['assets']]; assert 'uploader_va_unhinged_aura_8clips' in ids; print('AURA_BLITZ_12_OK')"
  EXPECT: AURA_BLITZ_12_OK
  EVIDENCE: automatic-evidence=v1; definition-sha256=e2c9a37b320f520309252adcf9d24918fffc79c0633fdf74ea6f2718a38c9420; exit=0; EXPECT=matched; output-sha256=672431a17fa244e9cc48e44961b49848df68f05dd45f9eae8decdb42a2e66830; output-bytes=18; shell=C:\WINDOWS\system32\cmd.exe; cwd=C:\Projekte\marketing-video-forge\campaigns\uploader-va-teaser-blitz; path=30ad6ad8c3bb/54 entries
