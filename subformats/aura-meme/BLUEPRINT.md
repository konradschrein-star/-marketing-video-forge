# Aura-meme videos + syndicate ads (2026-11-24)

**Gemini review pending: Konrad restarts Edge, then run gemini-video-review on all files.**
gemini.google.com stayed stuck loading in Edge on two attempts on 2026-11-24, so none of the six files below has had a Gemini verdict yet.
When you run the review, ask Gemini two questions for each file:
- Does it look like a low-quality AI generation, or high-quality AI close to a real TV show?
- Would it go viral, or does it feel like an ad?

| File | Size | Upload copy (<10 MB) |
|---|---|---|
| aura-meme-1-2026-11-24.mp4 (submarine) | 14.9 MB | aura-meme/out/aura-meme-1-review.mp4 |
| aura-meme-2-2026-11-24.mp4 (castle) | 15.4 MB | aura-meme/out/aura-meme-2-review.mp4 |
| aura-meme-3-2026-11-24.mp4 (monastery) | 14.8 MB | aura-meme/out/aura-meme-3-review.mp4 |
| omni-syndicate-ad-1-2026-11-24.mp4 | 8.8 MB | (itself) |
| omni-syndicate-ad-2-2026-11-24.mp4 | 9.8 MB | omni-syndicate-ads-2026-11-24/review/ad2-review.mp4 |
| omni-syndicate-ad-3-2026-11-24.mp4 | 7.9 MB | (itself) |

The syndicate ads were made by the omni-syndicate-ads agent; their scripts are in `omni-syndicate-ads-2026-11-24/`.

## Aura-meme series: format

The series copies the structure of the reference meme ("private property on the moon"), but every joke is new.
- **Format:** 1080x1080, about 26 s. Captions are all-caps Montserrat ExtraBold, dead center, with no apostrophes (THERES, WERE). The last state of each line runs a little past the cut.
- **Recurring boss, "the Price Police":** a stern 70-year-old woman with a silver bob, small round black sunglasses, red lipstick, a black power suit and a gold badge. She is an original archetype. She turns up wherever someone overpays for AI video, however remote the place is.
- **Four acts:**
  1. Jinx hook.
  2. Deadpan tangent with one physics break that nobody acknowledges, plus a stage-direction caption.
  3. In-shot pan to a "NO OVERPAYING" sign, then the boss walks in and delivers her line pointing at the lens. A 0.4 s silent micro-pause follows.
  4. A 9-shot aura montage on the beat with no text: red carpet / penthouse cash / coin floor / supercar shades. The tangent character reappears behind the velvet rope as the callback.
- **Branding:** only inside the scene, never as an overlay. It appears as the AVATARITY license plate in the last shot. No CTA and no other brands. No real person, creator or vendor name appears anywhere.
- **Music:** "Killer, Baby". Its drop (49.46 s, 99.4 BPM, found by spectral-flux analysis) is timed to land on the first montage frame. Before the drop the music sits low, muffled by a 650 Hz low-pass and ducked under the dialogue, then cuts to silence for the micro-pause and opens to full range on the drop.
- **Cuts:** a 10 ms vocal-band cut map (reused `omni-syndicate/analyze_speech_cuts.py`) cuts every silence longer than 0.38 s inside a line. Each dialogue slice gets 25 ms raised-cosine fades and is levelled to the same loudness. When a jump cut lands inside one shot, the next slice punches in 1.1x so it reads as a second camera angle.

## Scripts

**1. Submarine ("Greg works remote")**
- Toby (anxious intern): "What if the price police are down here?"
- Vance (vest CEO): "There's no way. We're at the bottom of the ocean."
- Through the porthole, Greg sits on the sea floor in a camping chair, dry and with no diving gear, typing on a laptop.
- Toby: "Is that Greg?" Vance: "Greg works remote now." Caption: *GREG WORKING REMOTE*
- The camera pans to a second porthole showing a NO OVERPAYING sign. The hatch opens and the Price Police says: **"Forty bucks a clip? That's a felony."**
- Montage. Callback: Greg behind the rope with his iced coffee.

**2. Castle ("We have a moat")**
- Advisor: "Sire, what if the price police come here?"
- King (crown, with a fleece vest under the robe): "Impossible. We have a moat."
- Sir Gerald, in full plate, films a get-ready-with-me video on a phone floating in mid-air: "Get ready with me for the siege." Caption: *SIR GERALD FILMING A GRWM*
- The camera pans to the drawbridge sign. The boss walks in and says: **"A moat is not a pricing strategy."** (She is paying off the startup meaning of "moat".)
- Callback: Gerald behind the rope, filming.

**3. Monastery ("vow of silence")**
- Felix: "What if the price police come up here?"
- Anselm, saying it out loud: "Impossible. We took a vow of silence."
- Brother David levitates a meter above the floor in front of a ring light: "Chat, day forty of the vow of silence." Caption: *BROTHER DAVID GOING LIVE*
- The camera pans to the sign in the blizzard. The boss walks in and says: **"Brother. Contact sales is not a price."**
- Callback: David behind the rope, filming.

## Self-review fixes (instead of Gemini, which is pending)

- The first hook clip sat in the Omni queue for 30 min and timed out, so it was regenerated (`v1_01_hook_r2`).
- In video 3 the first Brother David take showed no levitation, so the physics break was missing. It was regenerated (`v3_02_david_r2`) with a visible gap and shadow under him.
- The car-headrest "AVATARITY" embroidery could not be read. I added a license-plate shot instead (`m_plate`), which reads cleanly.
- Captions from one line overlapped the next line's first word at cuts. Each caption now ends where the next one starts.
- In all three videos the square crop cut off the sign on the pan shots. Each video now has its own pan offset and in-point.
- The first test render put the drop 11 dB above the dialogue. The music after the drop is now 5 dB lower, which leaves the drop about 7 dB above the dialogue.
- The first render was 107 MB because of film grain at CRF 16. The finals use CRF 19 capped at 6 Mbit/s and come out around 15 MB.
- Known deviation from the blueprint: the drop lands at about 17 s instead of 23 s because the speech cuts removed every pause. Each video runs 26 s.

## Rebuild

All work is in `aura-meme/`. For the scripts, see `build_jobs.py` → VPS1 `/root/aura-meme-20261124/vps1_runner.py`.
1. Pull the clips and build the cut map: `qa_and_cut.py`
2. Render: `python master.py 1 2 3` (edit decisions are in `edit_plan.py`)

All clips were generated on QA usr_a15dc7d3 as free-event Omni 1.2 at 0¢ each (22 submissions, 21 clips delivered).
