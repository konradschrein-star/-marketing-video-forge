# Acceptance Gates: Uploader VA v1.0.0 Twitter Launch Pack

- [x] G1: cinetic Remotion workspace boots and TypeScript compiles cleanly (`tsc --noEmit`)
  CHECK: npm --prefix cinetic-studio run check
  EXPECT: tsc --noEmit
  EVIDENCE: automatic-evidence=v1; definition-sha256=c23160edbfcadfa2139d4b887cd8d16a4e551c45748fa4fda980f0826b2f11b9; exit=0; EXPECT=matched; output-sha256=265b432bc6ff287edd22aa422f4b6b92948d50bcf7241b40168459e914b6f3b0; output-bytes=48; shell=C:\WINDOWS\system32\cmd.exe; cwd=C:\Projekte\marketing-video-forge\campaigns\uploader-va-v1-release; path=30ad6ad8c3bb/54 entries
- [x] G2: Video 1 (`01_uploader_va_launch_film_16x9.mp4`) exists, passes cinetic `frames.mjs check`, `taste_gate.py`, and realistic `gemini_video_qc.py` review
  CHECK: python ../../tools/taste_gate.py --video out/01_uploader_va_launch_film_16x9.mp4
  EXPECT: TASTE_GATE PASSED (0 issues)
  EVIDENCE: automatic-evidence=v1; definition-sha256=486f55ffc981c835d02a3a90fd75e9e4729362652be23336a4f0f7ac5872b8af; exit=0; EXPECT=matched; output-sha256=2871c52826739854127f4ca86084d00889217126b4eb201759a8799ac67c3d6d; output-bytes=30; shell=C:\WINDOWS\system32\cmd.exe; cwd=C:\Projekte\marketing-video-forge\campaigns\uploader-va-v1-release; path=30ad6ad8c3bb/54 entries
- [x] G3: Video 2 (`02_uploader_va_mobile_hook_4x5.mp4`) exists (1080x1350), passes `taste_gate.py`, and realistic `gemini_video_qc.py` review
  CHECK: python ../../tools/taste_gate.py --video out/02_uploader_va_mobile_hook_4x5.mp4
  EXPECT: TASTE_GATE PASSED (0 issues)
  EVIDENCE: automatic-evidence=v1; definition-sha256=0d49868d1831a477e3c19bb0161dfd12ca60264d40ea96d89b7b3656b0cafedc; exit=0; EXPECT=matched; output-sha256=2871c52826739854127f4ca86084d00889217126b4eb201759a8799ac67c3d6d; output-bytes=30; shell=C:\WINDOWS\system32\cmd.exe; cwd=C:\Projekte\marketing-video-forge\campaigns\uploader-va-v1-release; path=30ad6ad8c3bb/54 entries
- [x] G4: Video 3 (`03_uploader_va_hard_edit_1x1.mp4`) exists (1080x1080, 60fps), uses 100% fresh clips (`--no-repeat-broll`), passes `taste_gate.py`, and realistic `gemini_video_qc.py` review
  CHECK: python ../../tools/taste_gate.py --video out/03_uploader_va_hard_edit_1x1.mp4 --no-repeat-broll
  EXPECT: TASTE_GATE PASSED (0 issues)
  EVIDENCE: automatic-evidence=v1; definition-sha256=5192f9fdd3de41bd9fc752404d0268b6f57567f4ef89446c4c9f0aaf9c3bfe31; exit=0; EXPECT=matched; output-sha256=2871c52826739854127f4ca86084d00889217126b4eb201759a8799ac67c3d6d; output-bytes=30; shell=C:\WINDOWS\system32\cmd.exe; cwd=C:\Projekte\marketing-video-forge\campaigns\uploader-va-v1-release; path=30ad6ad8c3bb/54 entries
- [x] G5: Video 4 (`04_uploader_va_ps2_customs_1x1.mp4`) exists (1080x1080), uses original Airport Customs world/cast, passes `taste_gate.py`, and realistic `gemini_video_qc.py` review
  CHECK: python ../../tools/taste_gate.py --video out/04_uploader_va_ps2_customs_1x1.mp4
  EXPECT: TASTE_GATE PASSED (0 issues)
  EVIDENCE: automatic-evidence=v1; definition-sha256=d29a2df3a4c303c411f287a6de15de6ab3c20ec40b55f847786871c5273842dc; exit=0; EXPECT=matched; output-sha256=2871c52826739854127f4ca86084d00889217126b4eb201759a8799ac67c3d6d; output-bytes=30; shell=C:\WINDOWS\system32\cmd.exe; cwd=C:\Projekte\marketing-video-forge\campaigns\uploader-va-v1-release; path=30ad6ad8c3bb/54 entries
- [x] G6: Delivered pack in Downloads contains all 4 final MP4s + X copy and asset ledger records all 5 fresh campaign assets
  CHECK: python -c "import json; from pathlib import Path; d=Path(r'C:\Users\konra\Downloads\uploader_va_v1_twitter_pack'); req=['01_uploader_va_launch_film_16x9.mp4','02_uploader_va_mobile_hook_4x5.mp4','03_uploader_va_hard_edit_1x1.mp4','04_uploader_va_ps2_customs_1x1.mp4','TWITTER_LAUNCH_POSTS.md']; assert all((d/f).is_file() and (d/f).stat().st_size>1000 for f in req); led=json.loads(Path('../../assets/asset_usage_ledger.json').read_text(encoding='utf-8')); ids=[a['asset_id'] for a in led['assets']]; assert sum(1 for i in ids if i.startswith('uploader_va_v1_'))==5; print('DELIVERY_AND_LEDGER_OK')"
  EXPECT: DELIVERY_AND_LEDGER_OK
  EVIDENCE: automatic-evidence=v1; definition-sha256=9e622377c40b8b788c17c6767436e971eec6abf85c17e141b84ad5c0ce991e50; exit=0; EXPECT=matched; output-sha256=adfe93e9e5d417110b8868a45ab4847e42a0183ac9c486cf1d89034532d278f5; output-bytes=24; shell=C:\WINDOWS\system32\cmd.exe; cwd=C:\Projekte\marketing-video-forge\campaigns\uploader-va-v1-release; path=30ad6ad8c3bb/54 entries
