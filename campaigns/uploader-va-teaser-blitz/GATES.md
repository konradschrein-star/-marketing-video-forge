# Acceptance Gates: Uploader VA Pre-Drop Teaser & Viral Hook Blitz

- [x] G1: Official Mascot Bible (`brands/scs/MASCOT_BIBLE.md`) and canonical portrait (`brands/scs/mascot_executive_ref.jpg`) exist and `cinetic-studio` TypeScript compiles cleanly
  CHECK: npm --prefix ../uploader-va-v1-release/cinetic-studio run check
  EXPECT: tsc --noEmit
  EVIDENCE: automatic-evidence=v1; definition-sha256=36bc4a40b82bbace038cb8a497dd8abddf483c8bd49c1fd7db833104c04fcfca; exit=0; EXPECT=matched; output-sha256=265b432bc6ff287edd22aa422f4b6b92948d50bcf7241b40168459e914b6f3b0; output-bytes=48; shell=C:\WINDOWS\system32\cmd.exe; cwd=C:\Projekte\marketing-video-forge\campaigns\uploader-va-teaser-blitz; path=30ad6ad8c3bb/54 entries
- [x] G2: Video 1 (`01_hook_rope_zoomout_autoupload_4x5.mp4`) and Video 2 (`02_hook_donkey_zoomout_autoupload_4x5.mp4`) pass `taste_gate.py`
  CHECK: python ../../tools/taste_gate.py --video out/01_hook_rope_zoomout_autoupload_4x5.mp4 out/02_hook_donkey_zoomout_autoupload_4x5.mp4
  EXPECT: TASTE_GATE PASSED (0 issues)
  EVIDENCE: automatic-evidence=v1; definition-sha256=87abece232fb2f1e332e229d17b87fcff8d61efd22856db473976d2f59c7bc7c; exit=0; EXPECT=matched; output-sha256=2871c52826739854127f4ca86084d00889217126b4eb201759a8799ac67c3d6d; output-bytes=30; shell=C:\WINDOWS\system32\cmd.exe; cwd=C:\Projekte\marketing-video-forge\campaigns\uploader-va-teaser-blitz; path=30ad6ad8c3bb/54 entries
- [x] G3: Video 3 (`03_hook_rope_chinese_aura_9x16.mp4`) and Video 4 (`04_hook_donkey_chinese_aura_9x16.mp4`) pass `taste_gate.py --no-repeat-broll`
  CHECK: python ../../tools/taste_gate.py --video out/03_hook_rope_chinese_aura_9x16.mp4 out/04_hook_donkey_chinese_aura_9x16.mp4 --no-repeat-broll
  EXPECT: TASTE_GATE PASSED (0 issues)
  EVIDENCE: automatic-evidence=v1; definition-sha256=fb4047b04bf9eb881632dd207ba4dcdfa12ff476c84f183942deef84b8f55d2c; exit=0; EXPECT=matched; output-sha256=2871c52826739854127f4ca86084d00889217126b4eb201759a8799ac67c3d6d; output-bytes=30; shell=C:\WINDOWS\system32\cmd.exe; cwd=C:\Projekte\marketing-video-forge\campaigns\uploader-va-teaser-blitz; path=30ad6ad8c3bb/54 entries
- [x] G4: Video 5 (`05_mascot_cinema_aura_vol2_4x3.mp4` and `05b_mascot_cinema_aura_vol2_9x16.mp4`) pass `taste_gate.py --no-repeat-broll`
  CHECK: python ../../tools/taste_gate.py --video out/05_mascot_cinema_aura_vol2_4x3.mp4 out/05b_mascot_cinema_aura_vol2_9x16.mp4 --no-repeat-broll
  EXPECT: TASTE_GATE PASSED (0 issues)
  EVIDENCE: automatic-evidence=v1; definition-sha256=bca93a905bda5c383ca601d6e7498fb1c807ebc5020ee68ff7060d97c9d20b8d; exit=0; EXPECT=matched; output-sha256=2871c52826739854127f4ca86084d00889217126b4eb201759a8799ac67c3d6d; output-bytes=30; shell=C:\WINDOWS\system32\cmd.exe; cwd=C:\Projekte\marketing-video-forge\campaigns\uploader-va-teaser-blitz; path=30ad6ad8c3bb/54 entries
- [x] G5: Video 6 (`06_teaser_tonight_kinetic_fomo_9x16.mp4` and `06b_teaser_tonight_kinetic_fomo_1x1.mp4`) pass `taste_gate.py`
  CHECK: python ../../tools/taste_gate.py --video out/06_teaser_tonight_kinetic_fomo_9x16.mp4 out/06b_teaser_tonight_kinetic_fomo_1x1.mp4
  EXPECT: TASTE_GATE PASSED (0 issues)
  EVIDENCE: automatic-evidence=v1; definition-sha256=187f7b6ab94f08e56062434a4014b7ab7b08b6da793a98cf8c0815abc597665c; exit=0; EXPECT=matched; output-sha256=2871c52826739854127f4ca86084d00889217126b4eb201759a8799ac67c3d6d; output-bytes=30; shell=C:\WINDOWS\system32\cmd.exe; cwd=C:\Projekte\marketing-video-forge\campaigns\uploader-va-teaser-blitz; path=30ad6ad8c3bb/54 entries
- [x] G6: All 8 final MP4s + copy delivered to `C:\Users\konra\Downloads\uploader_va_teaser_blitz` and fresh Mascot Vol 2 assets logged in `assets/asset_usage_ledger.json`
  CHECK: python -c "import json; from pathlib import Path; d=Path(r'C:\Users\konra\Downloads\uploader_va_teaser_blitz'); req=['01_hook_rope_zoomout_autoupload_4x5.mp4','02_hook_donkey_zoomout_autoupload_4x5.mp4','03_hook_rope_chinese_aura_9x16.mp4','04_hook_donkey_chinese_aura_9x16.mp4','05_mascot_cinema_aura_vol2_4x3.mp4','05b_mascot_cinema_aura_vol2_9x16.mp4','06_teaser_tonight_kinetic_fomo_9x16.mp4','06b_teaser_tonight_kinetic_fomo_1x1.mp4','TWITTER_TEASER_BLITZ_POSTS.md']; assert all((d/f).is_file() and (d/f).stat().st_size>1000 for f in req); led=json.loads(Path('../../assets/asset_usage_ledger.json').read_text(encoding='utf-8')); ids=[a['asset_id'] for a in led['assets']]; assert 'uploader_va_mascot_aura_vol2_10clips' in ids; print('BLITZ_DELIVERY_OK')"
  EXPECT: BLITZ_DELIVERY_OK
  EVIDENCE: automatic-evidence=v1; definition-sha256=610cc1dff29559fd47753483dc6a677e2be41d93889d4c83afd8324a6e0738d1; exit=0; EXPECT=matched; output-sha256=7fee88ce3346443789d1890ad2cbe6d8fb1699b9c13010464443cd780ca0bc82; output-bytes=19; shell=C:\WINDOWS\system32\cmd.exe; cwd=C:\Projekte\marketing-video-forge\campaigns\uploader-va-teaser-blitz; path=30ad6ad8c3bb/54 entries
