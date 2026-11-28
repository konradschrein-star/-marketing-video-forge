# The Family Business: three Avatarity ads, 2026-11-24

Three vertical ads (1080x1920, cinema 16:9 letterboxed, 30 fps, about -14 LUFS) in the syndicate crime-drama style.
They are about Avatarity only. They make no mention of the free event, Omni or the $0.28 price. Each one has a
chapter title, burned-in subtitles and its own end card.

The clips were made with Omni 1.2 on the QA account `usr_a15dc7d349d0bb5936df1875`: 8 s each, 32 clips in total,
all at cost 0. Every clip was checked for blanks (luma YMIN/YMAX) and line accuracy (Whisper).

Working folder: `omni-syndicate-ads-2026-11-24/`
- `build_jobs.py`: shots and character bibles
- `vps1_runner.py`: serial submitter
- `qa_and_cut.py`: QA and the 10 ms cut map
- `edit_plan.py` and `master_ads.py`: the edit
- `publish.sh`: loudness pass and copy to this folder

The edit reuses `omni-syndicate/master_6_videos.py`, `audit_clips.py` and `analyze_speech_cuts.py`. The original
shipment ad was dropped in the brief change; it is parked in `out/dropped/`.

## Ad 1: Chapter One, Ten Thousand Dollars (`omni-syndicate-ad-1-2026-11-24.mp4`, 28.4 s)
Pitch: the nephew paid an agency $10,000 for one commercial. The boss shows him the family makes them on one laptop.
Music: *Gangsta's Paradise (Slowed)*. The drop lands on the laptop reveal.
1. Black sedan stops in the snow outside the trattoria (a1_00, task_mwu2r8va_abd4322e75c9)
2. Nephew: "Uncle, good news. I paid an agency $10,000 for one commercial." (a1_01, task_mwu0h441_bbe5fcbf04ed)
3. Boss: "$10,000. For one commercial. You have strayed, my little sheep." (a1_02, task_mwu0if11_4d02feb42572)
4. Boss: "This family makes commercials for cents. Avatarity. One laptop." (a1_03 v2, task_mwu13rko_c65ef888e536)
5. Boss: "No agency." The screen faces the camera. (a1_03 v1, task_mwu0jpmr_06bc6a38321e; only the logo-free tail is used)
6. Insert: laptop, espresso and cash (a1_06, task_mwu0nwtb_ebd0dce5e163)
7. Nephew: "Cents? The whole commercial? Uncle, I gave them $10,000." (a1_04, task_mwu0lbrf_30a2af878b35)
8. Boss: "Call the agency. Tell them the family has its own studio now." He walks out into the snow. (a1_05, task_mwu0mmaq_cbd905c2040f)
9. End card: COMMERCIALS WITHOUT THE AGENCY · ONE LAPTOP · NO CREW · NO $10,000 INVOICE · avatarity.dev

## Ad 2: Chapter Two, Forty Hosts (`omni-syndicate-ad-2-2026-11-24.mp4`, 31.4 s)
Pitch: the family runs 40 faceless channels with Avatarity Studio avatars and voices, until channel twelve asks for a raise.
Music: *EXECUTIONER (Slowed)*. The phonk drop hits on "Avatarity Studio."
1. The boss in silhouette before a wall of 12 monitors (b2_01, task_mwu1o34d_dc33c650894c)
2. Bookkeeper: "Forty channels. Forty hosts. Not one of them has ever asked for lunch." (b2_02, task_mwu2gi73_47f7b7398acf)
3. Nephew: "Uncle, I never see these people come in. Where do they even sit?" (b2_03, task_mwu2hsrl_cad3619851fc)
4. Boss: "They don't sit. They don't sleep. They don't ask for a raise." (b2_04, task_mwu2j3cu_8dda3c324d02)
5. Boss: "Avatarity Studio. Any voice. One click." All 12 screens switch at once. (b2_05, task_mwu2kec1_7abb21103153). The spoken "Any face." is cut out because it reads like real-person likeness, which we don't offer.
6. Insert: cash-counting machine (b2_08, task_mwu2pb4f_e261694447f9)
7. Bookkeeper on the phone: "Boss. Channel twelve says he wants a raise." (b2_06, task_mwu2me3j_901f7d7916dc)
8. Boss: "Channel twelve is an avatar." (b2_07, task_mwu2noyh_b03de6fbc02a)
9. Insert: a gloved hand yanks the plug and sparks fly (b2_09, task_mwu30ad4_cd5384ef9971)
10. Bookkeeper: "Never mind. Channel twelve withdraws his request." She hangs up. (b2_10, task_mwu3900t_8ad00f9b20ba)
11. End card: A FACELESS CHANNEL EMPIRE · AI AVATARS · AI VOICES · AVATARITY STUDIO

## Ad 3: Chapter Three, The Raid (`omni-syndicate-ad-3-2026-11-24.mp4`, 28.8 s)
Pitch: a rival crew raids the family's "studio" and finds one laptop, a toy water pistol and a sign-up pitch.
Music: *On the Nature of Daylight*. The climax lands on "There is no crew."
1. A van skids up in the rain and masked raiders storm the door (a3_00, task_mwu2sjeq_882362bb29c4; cut before the van's badge shows)
2. Raiders: "Where are the cameras? Where is the film crew? Where is the studio?" (a3_01, task_mwu0vzw4_70bab60ddce4)
3. Insert: one laptop on a crate (a3_06, task_mwu12sa5_c028432a6355)
4. Boss: "There is no crew. There is no studio. There is only Avatarity Studio." (a3_02, task_mwu0xaet_dd3fb61ee0dc)
5. Enforcer with a neon toy water pistol: "Hands where I can see them. This one is loaded." Then a squirt. (a3_03, task_mwu0yl10_d6150ae6b1f9)
6. Raider: "So one prompt makes the whole movie? Can I get a login?" (a3_04, task_mwu10isp_fef409a7b534)
7. Enforcer: "Line up. One login each." He squirts the raider. (a3_07, task_mwu18wzn_8568c0a18176)
8. Boss: "avatarity.dev. Tell your crew. Bring your own laptop." (a3_05, task_mwu11tch_22e1bdcba084)
9. End card: STUDIO = ONE LAPTOP · ONE PROMPT · NO CREW · NO CAMERAS

## Open points before posting
- **Music licensing needed** (all from `omni-syndicate/audio`, the same source as the earlier syndicate edits). Clear these or swap them before posting:
  - ad 1: *Gangsta's Paradise (Slowed)* (`gangstas_paradise_slowed.mp3`)
  - ad 2: *EXECUTIONER (Slowed)* (`executioner_slowed.mp3`)
  - ad 3: *On the Nature of Daylight* (`nature_of_daylight.mp3`)
- **Gemini review:** pending. The browser got stuck on the night of 2026-11-24, so the review waits until Konrad restarts Edge. All three MP4s are under the 10 MB upload limit.
  - Upload copies: ad 1 and ad 3 are under 10 MB as they are. Ad 2 is 10.07 MB, so a copy under the upload limit is at `omni-syndicate-ads-2026-11-24/review/ad2-review.mp4`.
- **Pronunciation:** Omni says "Avatarity" a little loosely. Whisper heard "Averterity". The subtitles spell it correctly.
- **Product claim:** ad 2 says "Avatarity Studio. Any voice. One click.", and its end card says "AI avatars · AI voices". Check that this matches what is switched on when the ads go out.
- **Brands:** I found no real brands on screen. The laptop and van logos were cut around, and the ad 3 laptops carry only a plain round mark.
- **Unused clips:** the clips from the dropped Omni shipment ad (a2_*) are not used.
