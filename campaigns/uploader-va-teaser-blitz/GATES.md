# Acceptance Gates: Uploader VA Absolute Aura Drop & Viral Hook Blitz

- [x] G1: All 3 cinetic TSX films pass Rule 49 taste_gate (`svgOrigin` & CSS layout zoom ban) and TypeScript compiles cleanly
  CHECK: python ../../tools/taste_gate.py --script ../uploader-va-v1-release/cinetic-studio/src/films/teaser/HookZoomOutAutoUpload.tsx ../uploader-va-v1-release/cinetic-studio/src/films/teaser/TonightKineticTeaser.tsx ../uploader-va-v1-release/cinetic-studio/src/films/teaser/AuraBestInWorldKinetic.tsx
  EXPECT: TASTE_GATE PASSED (0 issues)
  EVIDENCE: automatic-evidence=v1; definition-sha256=da64e125cfcad6af50529e611fddf849b1f298216e8aabd9b6c3d631ed626b25; exit=0; EXPECT=matched; output-sha256=2871c52826739854127f4ca86084d00889217126b4eb201759a8799ac67c3d6d; output-bytes=30; shell=C:\WINDOWS\system32\cmd.exe; cwd=C:\Projekte\marketing-video-forge\campaigns\uploader-va-teaser-blitz; path=30ad6ad8c3bb/54 entries
- [x] G2: 60fps GPU Real YouTube Studio Zoom-Out films (`01`, `02`) pass `taste_gate.py`
  CHECK: python ../../tools/taste_gate.py --video out/01_hook_rope_zoomout_autoupload_4x5.mp4 out/02_hook_donkey_zoomout_autoupload_4x5.mp4
  EXPECT: TASTE_GATE PASSED (0 issues)
  EVIDENCE: automatic-evidence=v1; definition-sha256=87abece232fb2f1e332e229d17b87fcff8d61efd22856db473976d2f59c7bc7c; exit=0; EXPECT=matched; output-sha256=2871c52826739854127f4ca86084d00889217126b4eb201759a8799ac67c3d6d; output-bytes=30; shell=C:\WINDOWS\system32\cmd.exe; cwd=C:\Projekte\marketing-video-forge\campaigns\uploader-va-teaser-blitz; path=30ad6ad8c3bb/54 entries
- [x] G3: Unhinged Aura Hook edits (`03`, `04`) pass `taste_gate.py --no-repeat-broll`
  CHECK: python ../../tools/taste_gate.py --video out/03_hook_rope_chinese_aura_9x16.mp4 out/04_hook_donkey_chinese_aura_9x16.mp4 --no-repeat-broll
  EXPECT: TASTE_GATE PASSED (0 issues)
  EVIDENCE: automatic-evidence=v1; definition-sha256=fb4047b04bf9eb881632dd207ba4dcdfa12ff476c84f183942deef84b8f55d2c; exit=0; EXPECT=matched; output-sha256=2871c52826739854127f4ca86084d00889217126b4eb201759a8799ac67c3d6d; output-bytes=30; shell=C:\WINDOWS\system32\cmd.exe; cwd=C:\Projekte\marketing-video-forge\campaigns\uploader-va-teaser-blitz; path=30ad6ad8c3bb/54 entries
- [x] G4: "THE FUNERAL" Mascot Aura Drop (`05`, `05b`) passes `taste_gate.py --no-repeat-broll`
  CHECK: python ../../tools/taste_gate.py --video out/05_mascot_cinema_aura_vol2_4x3.mp4 out/05b_mascot_cinema_aura_vol2_9x16.mp4 --no-repeat-broll
  EXPECT: TASTE_GATE PASSED (0 issues)
  EVIDENCE: automatic-evidence=v1; definition-sha256=bca93a905bda5c383ca601d6e7498fb1c807ebc5020ee68ff7060d97c9d20b8d; exit=0; EXPECT=matched; output-sha256=2871c52826739854127f4ca86084d00889217126b4eb201759a8799ac67c3d6d; output-bytes=30; shell=C:\WINDOWS\system32\cmd.exe; cwd=C:\Projekte\marketing-video-forge\campaigns\uploader-va-teaser-blitz; path=30ad6ad8c3bb/54 entries
- [x] G5: All 4 60fps Kinetic Aura cuts (`06`, `06b`, `07`, `07b`) pass `taste_gate.py`
  CHECK: python ../../tools/taste_gate.py --video out/06_teaser_tonight_kinetic_fomo_9x16.mp4 out/06b_teaser_tonight_kinetic_fomo_1x1.mp4 out/07_aura_drop_best_in_world_9x16.mp4 out/07b_aura_drop_best_in_world_1x1.mp4
  EXPECT: TASTE_GATE PASSED (0 issues)
  EVIDENCE: automatic-evidence=v1; definition-sha256=d69337146474dd0e6debb529532de58bb80dbd55ba4e0aff6bee46750311b53f; exit=0; EXPECT=matched; output-sha256=2871c52826739854127f4ca86084d00889217126b4eb201759a8799ac67c3d6d; output-bytes=30; shell=C:\WINDOWS\system32\cmd.exe; cwd=C:\Projekte\marketing-video-forge\campaigns\uploader-va-teaser-blitz; path=30ad6ad8c3bb/54 entries
- [x] G6: All 10 final MP4s + copy delivered to `C:\Users\konra\Downloads\uploader_va_teaser_blitz` and fresh Unhinged Aura pool logged in `assets/asset_usage_ledger.json`
  CHECK: python -c "import json; from pathlib import Path; d=Path(r'C:\Users\konra\Downloads\uploader_va_teaser_blitz'); req=['01_hook_rope_zoomout_autoupload_4x5.mp4','02_hook_donkey_zoomout_autoupload_4x5.mp4','03_hook_rope_chinese_aura_9x16.mp4','04_hook_donkey_chinese_aura_9x16.mp4','05_mascot_cinema_aura_vol2_4x3.mp4','05b_mascot_cinema_aura_vol2_9x16.mp4','06_teaser_tonight_kinetic_fomo_9x16.mp4','06b_teaser_tonight_kinetic_fomo_1x1.mp4','07_aura_drop_best_in_world_9x16.mp4','07b_aura_drop_best_in_world_1x1.mp4','TWITTER_TEASER_BLITZ_POSTS.md']; assert all((d/f).is_file() and (d/f).stat().st_size>1000 for f in req); led=json.loads(Path('../../assets/asset_usage_ledger.json').read_text(encoding='utf-8')); ids=[a['asset_id'] for a in led['assets']]; assert 'uploader_va_unhinged_aura_8clips' in ids; print('AURA_BLITZ_10_OK')"
  EXPECT: AURA_BLITZ_10_OK
  EVIDENCE: automatic-evidence=v1; definition-sha256=f41d5b5c0d42bfd627e3322601ff527c6321fdb4bed7d566af587307e3888896; exit=0; EXPECT=matched; output-sha256=5528f7b788c608953b476e71d62bfbad45de8f84aef14ad088e68cf4ef405166; output-bytes=18; shell=C:\WINDOWS\system32\cmd.exe; cwd=C:\Projekte\marketing-video-forge\campaigns\uploader-va-teaser-blitz; path=30ad6ad8c3bb/54 entries
