# 02 - Fleet Console & Motion Lab UI Blueprint (Look B Light Primary)

**Campaign:** `uploader-free-launch` (Free Public Uploader Launch)
**Brand System:** TubeAPI (`TubeAPI.io`) - **Look B Light (White Background + Slate Blue Details)**
**Source Audited (Read-Only):**
- `C:\Projekte\wt_v2\apps\fleet-console\src\`
- `C:\Projekte\human-kinematics\web\src\` and `C:\Projekte\human-kinematics\docs\assets\`
- `C:\Projekte\marketing-video-forge\brands\tubeapi\brand.json`
**Machine-Readable Tokens:** `C:\Projekte\marketing-video-forge\campaigns\uploader-free-launch\design_tokens.json`

---

## 1. Visual System: TubeAPI Look B Light (PRIMARY)

All 4 launch films render on **TubeAPI Look B Light** (ElevenLabs-led crisp gallery white with restrained Slate Blue accents). Fleet Console natively ships a light shadcn theme (`:root` in `index.css`), which pairs 1:1 with TubeAPI Look B Light.

### Core Rules (Non-Negotiable)
1. **White + Plain Neutral Grey + Slate Blue ONLY.** Zero blue tint in grey backgrounds/borders.
2. **ZERO neon. ZERO cyan (`#22d3ee`, `#38bdf8`, `#67e8f9`). ZERO purple/indigo (`#6366f1`, `#818cf8`, `#6250d6`).**
3. **ZERO emojis** anywhere in UI chrome, badges, or copy. Use bundled `assets/icons/ui/*.svg` (Lucide `14px` to `16px`, `stroke-width: 1.75`) and `assets/icons/platforms/*.svg`.
4. **ZERO em dashes.** Use ` · `, ` - `, or `: ` as separators.
5. **`font-variant-numeric: tabular-nums`** on every number, counter, timer, coordinate, speed readout, and chart axis.
6. **Zero invented buttons.** Every screen recreated in video must draw strictly from the real component trees documented in Sections 3 and 4.

### Look B Light Palette (`design_tokens.json -> look_b_light`)

| Role | Token | Value | Usage |
| :--- | :--- | :--- | :--- |
| Page Canvas | `bg` | `#FCFCFC` | Full viewport & main scroll canvas |
| Recessed Surface | `s1` | `#F4F4F5` | Sidebar (`#FAFAFA` / `#F4F4F5`), segmented wells, code blocks |
| Card Surface | `s2` | `#FFFFFF` | Elevated shadcn cards, inputs, modals, oscilloscope canvas |
| Hover / Active Neutral | `s3` | `#ECECEE` | Hover pills, secondary buttons, inactive tags |
| Hairline Border | `line` | `rgba(0,0,0,0.08)` | 1px card, sidebar, topbar, and table rules (`#E8E8E9` solid) |
| Strong Border | `line2` | `rgba(0,0,0,0.13)` | Active inputs, hover outlines, inset microscope frames |
| Primary Ink | `fg` | `#0A0A0B` | Headlines, primary labels, active tabs, logo fill on white |
| Secondary Ink | `fg2` | `#2C2C2F` | Body copy, list items |
| Muted Ink | `mut` | `#6C6C72` | Hints, descriptions, inactive icons, axis ticks |
| Tertiary Ink | `mut2` | `#9B9BA1` | Placeholders, dashed linear-robot trace |
| **Slate Blue Accent** | `acc` | `#4F6782` | Primary CTAs, active step rings, active badges, human curves |
| Slate Blue Main | `slate_blue.main` | `#7A94B0` | Mid-speed trajectory, chart accents, 3D metallic highlights |
| Slate Blue Darkest | `slate_blue.darkest` | `#22303F` | Peak velocity stroke, high-emphasis slate text |
| Slate Blue Pale | `slate_blue.pale` | `#C3D0DE` | Settle-speed trace, subtle architectural rules |
| Slate Blue Soft Fill | `acc_soft` | `#EEF2F6` | Active tab tint, info pills, human `[0.28-0.50]` band |
| Verified / Safe / Private | `ok` | `#2F8A55` | Verified pills, Private lock, IP/Bitwarden ready (`bg #ECFDF3`) |
| Caution / Approval Gate | `warn` | `#B45309` | Approval Gate pause, WindMouse trace (`bg #FFFBEB`) |
| Danger / Forbidden / Kill | `danger` | `#C53030` | Slide-to-kill, Forbidden Delete lock (`bg #FEF2F2`) |

> **Secondary Theme Note (`look_a_dark_secondary`):** Look A Dark (`bg #08090A`, `s1 #0F1011`, `s2 #141516`, `fg #F7F7F8`, `acc #7A94B0`, `ok #6FBF8E`) is preserved in `design_tokens.json` strictly as a secondary reference. Keep **Look B Light** as the primary theme across all launch pieces.

### Official TubeAPI 4-Quadrant Crest Logo
- Bundled SVGs:
  - Light background (`#0A0A0B` ink): `assets/icons/tubeapi-logo-light.svg`
  - Slate accent (`#4F6782`): `assets/icons/tubeapi-logo-slate.svg`
  - Dark background (`#F7F7F8`): `assets/icons/tubeapi-logo-dark.svg`
- ViewBox: `0 0 512 512`, 4 exact interlocking quadrant `<path>` strings stored in `design_tokens.json -> brand.logo.paths`.

### Velocity Heat-Trail Ramp (Look B Light Scientific Scale)
Replaces the dark-mode cyan/purple ramp with a pure, high-contrast Slate Blue gradient on white (`#FFFFFF` / `#FCFCFC`):
- `0.00` (Settle / Dwell): `#C3D0DE` (`rgb(195, 208, 222)`)
- `0.30` (Accel): `#A3B6CB` (`rgb(163, 182, 203)`)
- `0.62` (Cruise): `#7A94B0` (`rgb(122, 148, 176)`)
- `0.84` (Fast Ballistic): `#4F6782` (`rgb(79, 103, 130)`)
- `1.00` (Peak Velocity): `#22303F` (`rgb(34, 48, 63)`)
- CSS Gradient: `linear-gradient(90deg, #C3D0DE 0%, #A3B6CB 30%, #7A94B0 62%, #4F6782 84%, #22303F 100%)`

> Note on `human-kinematics` comparison lines on white:
> - **Human Motion (`Sigma-Lognormal`)**: `#4F6782` (or heat ramp `#C3D0DE -> #22303F`), area fill `rgba(79,103,130,0.12)`
> - **Naive Curve (`WindMouse`)**: `#B45309` solid
> - **Straight Robot (`Linear`)**: `#9B9BA1` dashed (`stroke-dasharray="5 4"`)

---

## 2. UI Copy Clarity Audit: Keep Deep Visuals, Cut Jargon

**Konrad's rule:** Visuals can be super deep and engineering-grade (oscilloscopes, 4x landing microscope, 5-channel keystroke Gantt strip, heat calendars, coordinate-free UI maps), **but every visible word on screen must be immediately understood by any YouTube Automation (YTA) creator.**

### A. Real UI Labels That Are Already Clear (USE AS-IS)
- **App Shell:** `New post`, `Home`, `Accounts`, `Calendar`, `Posts`, `Queue`, `Autopilot`, `Analytics`, `Settings`, `Simple | Standard | Expert`, `slide to stop everything`, `Pro`
- **Upload Bay:** `Upload`, `Channel`, `Platform`, `YouTube`, `File`, `Drop a video here, or`, `Choose a file...`, `The post`, `Queue it`, `Add to the Library`, `Post type`, `Video`, `Short`, `Title`, `Description`, `Tags`, `Made for kids`, `Visibility`, `Private`, `Unlisted`, `Public`, `Scheduled`, `When`, `Now`, `Next schedule slot`, `At a time`, `Queue upload`, `Queued`
- **Home Dashboard:** `Needs you`, `Pacing`, `Quiet hours`, `Random delay`, `Jobs by state`, `Uploads per day`, `less ... more`, `Verified`, `Platform switches`, `enabled` / `off` / `parked`
- **Onboarding & Safety:** `First Safe Private Test`, `Multilogin`, `Signed Chrome / Edge`, `AliasMode`, `Previous step`, `Next step`, `Private`
- **Map Studio & Motion Lab:** `Simulate Run`, `Pause`, `Reset`, `0 Real Clicks`, `Select files`, `Save`, `Delete forever`, `Replay`, `4x LANDING`, `Human-Like`, `Your Mouse vs. v4`

### B. Overly Technical Source Labels -> Plain-English Creator Labels for Video
When showing these real UI sections in launch videos, keep the **exact component layout and deep data visuals**, but use the plain-English display wording on the right so a YTA creator gets it in 0.5 seconds:

| Source Component | Real Code Label (Too Technical for Ad Video) | Plain-English Creator Label (Use in Films) |
| :--- | :--- | :--- |
| Sidebar subtitle | `distribution control plane` | `YouTube upload studio` |
| Onboarding Step 1 | `1. Enrol Execution Node` | `1. Connect Your PC` |
| Onboarding Step 2 | `2. Browser Provider & OS Preflight` | `2. Pick Your Browser` |
| Onboarding Step 3 | `3. Bind Channel Slot` | `3. Connect Channel` |
| Onboarding Step 3 switch | `Safe fail-closed private visibility default (allow_public=false)` | `Start in Private Mode (locked safe)` |
| Onboarding Step 4 check 2 | `Zero CDP verified (CDP sockets: 0)` | `Real browser input (no bot flags)` |
| Onboarding Step 4 check 3 | `v8 kinematics active (engine: v8)` | `Human mouse & typing active` |
| Map Studio header | `Digital Map Studio & Pre-Run Simulator` | `Visual Flow Preview` |
| Map Studio mode toggle | `Live Node Probe (Read-Only UIA Check)` | `Live Check (Zero Clicks)` |
| Map Studio trust banner | `SANDBOX DRY-RUN PREVIEW · 0 REAL OS CLICKS FIRED` | `SAFE PREVIEW · 0 REAL CLICKS` |
| Map Studio locator pill | `role=button · name=/Select files/i` | `Finds button by name: "Select files"` (or keep tiny mono pill strictly as visual detail, never headline!) |
| Map Studio guard badge | `LOCKED · APPROVAL` / `LOCKED · FORBIDDEN` | `PAUSES FOR APPROVAL` / `BLOCKED · NEVER DELETES` |
| Map Studio seed button | `Re-Roll Stochastic Seed` | `New Natural Path` |
| Motion Lab telemetry `IKI CV` | `IKI CV 0.488` | `Typing Rhythm 0.49` (or keep `IKI` only in deep oscilloscope closeup) |
| Motion Lab telemetry `t_peak` | `t_peak Median 0.39` | `Peak Speed Timing 0.39` (human zone `0.28-0.50`) |
| Kinematics model pill 1 | `Sigma-Lognormal (Human v4)` | `Human Motion` (with tiny sub-tag `v4`) |
| Kinematics model pill 2 | `WindMouse (Naive)` | `Basic Bot Curve` |
| Kinematics model pill 3 | `Linear Robot` | `Straight-Line Bot` |
| Kinematics detector strip | `2/3 Power Law` / `Coalesced Sub-Samples` | `Natural Corner Slowdown` / `Real Mouse Hardware Signal` |
| Benchmark KPI | `Population Non-Linkability 82 / 100` | `Unique Every Run 82 / 100` |
| Tutorial Step 2 badge | `Auto Scroll-Reveal` / `HiDPI UIA Normalization` | `Works on Any Screen Size` |
| Overview Slot Strip | `IP · Bitwarden assigned · Bitwarden extension logged in` | `Proxy OK · Vault Ready · Signed In` |

> **Rule of Thumb for Film Directors:** Never put raw developer terms like `UIA/AX`, `CDP`, `idempotency_key`, `allow_public=false`, `Stochastic`, `Plamondon Sigma-Lognormal`, or `Coalesced Sub-Samples` in giant hero title cards. Show the real rich scientific visual (curves, grid, 4x microscope, Gantt bars) while headlines & UI callouts speak direct YTA creator language: *"Uploads like a real person"*, *"Starts Private by default"*, *"Never clicks Delete"*, *"100% Free on your own PC"*.

---

## 3. Exact Authentic App Shell Chrome (`AppShell`, `DesktopSidebar`, `TopBar`)

Source: `components/app-shell.tsx`, `components/shell/top-bar.tsx`, `components/shell/nav-config.ts`, `components/shell/kill-status.tsx`, `components/shell/slide-to-kill.tsx`, `lib/edition.tsx`, `lib/ui-complexity.tsx`.

### 3.1 Desktop Sidebar (`width: 256px`, bg `#FAFAFA` / `#F4F4F5`, right border `1px solid rgba(0,0,0,0.08)`)
1. **Header (`px-4 pt-4 pb-2`):**
   - Title: `Fleet console` (`14px`, weight 600, `#0A0A0B`)
   - Subtitle: `distribution control plane` (creator video variant: `local upload studio`, `12px`, `#6C6C72`)
   - Primary full-width CTA button (`mt-3 h-9 rounded-md`, bg `#0A0A0B` or Look B accent `#4F6782`, text `#FFFFFF`, `14px` medium):
     - Icon `plus.svg` (`16px`) + label **`New post`** (routes to `/upload`).
2. **Navigation Groups (filtered by UI Complexity mode `Simple` | `Standard` | `Expert`):**
   - **In `Simple` mode (cleanest for Free launch videos!):**
     - Group (no heading): `Home` (`house.svg`)
     - Group `Publishing`: `Autopilot` (`rocket.svg` + `Pro` lock pill), `Analytics` (`chart-column.svg` + `Pro` lock pill)
     - Group `Tools`: `Setup / Edit` (`list-checks`), `Motion Lab` (`flask-conical.svg` + `Pro` lock pill)
   - **In `Standard` mode (adds day-to-day publishing & safety):**
     - Main: `Home`, `Needs you` (`bell.svg` + red count badge if > 0), `Accounts` (`at-sign.svg`)
     - `Publishing`: `Calendar` (`calendar-days.svg`), `Posts` (`layout-grid.svg`), `Queue` (`list-ordered.svg`), `Autopilot` (`Pro`), `Analytics` (`Pro`)
     - `Operations`: `Proxies`
     - `Tools`: `Setup / Edit`, `Motion Lab` (`Pro`)
     - `System`: `Permissions` (`shield-check.svg` + `Pro`), `Settings` (`settings.svg`)
   - **In `Expert` mode:** adds `Library`, `Edit a video`, `Devices`, `Vault`, `Last 24 hours`, `Agents`, `Testing`, `Notes`, `Platforms` (`Pro`).
   - **Personal (FREE) Edition `Pro` Pill (`ProNavPill`):**
     - Small `h-[18px]` pill (`rounded`, border `rgba(79,103,130,0.28)`, bg `#EEF2F6`, text `#4F6782`, `10px` medium) containing `lock.svg` (`12px`) + `Pro`.
     - **Important Free Launch Detail:** In Personal (Free) edition (`lib/edition.tsx`), `core_upload`, `single_node`, `aliasmode_local`, `Home`, `New post`, `Accounts`, `Calendar`, `Posts`, `Queue`, `Setup`, `Tutorial & Setup`, and `Map Studio` are **UNLOCKED FREE**. Only `Autopilot`, `Analytics`, `Motion Lab (v8)`, `Platforms (multi-platform)`, and `Permissions` carry the subtle `Pro` badge.
3. **Sidebar Footer (`border-t border-black/8`):**
   - Studio utility links (`h-8`, `12px` medium, `14px` Lucide icons):
     - `Tutorial & Setup` (`book-open.svg`, visible in all modes)
     - `Map Studio` (`map.svg`, Standard+)
     - `Studio CLI` (`terminal.svg`, Standard+)
     - `Access Screening` (Expert only)
   - Bottom utility strip (`ShellFooter`):
     - Left: `VersionBadge` (8px status dot `#2F8A55` + mono `v2.4.0`)
     - Right: Theme toggle (`Sun`/`Moon`, `16px`) + Forget token (`LogOut`, `16px`)

### 3.2 Top Bar (`height: 48px`, sticky top, bg `rgba(252,252,252,0.95)`, bottom border `1px solid rgba(0,0,0,0.08)`)
- **Left cluster:**
  - Sidebar collapse button (`SidebarTrigger`)
  - Active screen title (`14px` semibold `#0A0A0B`, e.g. `Home`, `Upload`, `First-Run Onboarding`, `Map Studio`, `Motion Lab`, `Tutorial & Setup`)
  - Optional `ShareModeChip` (when privacy placeholder mode is enabled)
- **Right cluster (exact real controls, left to right):**
  1. `ComplexityModeSwitcher` (`h-8`, rounded-md, bg `#F4F4F5`, border `rgba(0,0,0,0.08)`, `p-0.5`): `layers.svg` (`14px`) + 3 radio buttons **`Simple` | `Standard` | `Expert`** (active button: bg `#FFFFFF`, border `rgba(79,103,130,0.35)`, text `#4F6782`).
  2. `ShareModeToggle`: `eye.svg` (`16px`) ghost icon toggle (hides real channel names for screen recordings!).
  3. `NeedsYouIndicator`: `bell.svg` (`16px`) with optional red count dot (`#C53030`) when open items > 0.
  4. `KillStatusControl` -> **`SlideToKill`** (signature safety control, present on EVERY route):
     - Exact geometry: `168px` wide x `32px` tall pill (`rounded-full`, border `rgba(197,48,48,0.38)`, bg `#FEF2F2`).
     - Left draggable circular red knob (`28px x 28px`, inset `2px`, bg `#C53030`, white `octagon-x.svg` `16px`).
     - Centered label (`11px` medium `#991B1B`): **`slide to stop everything`**.
     - Fired state: solid `#C53030` pill reading `Fleet stopped · 1/1 nodes acknowledged` + outline `Resume` button (`play.svg`).

---

## 4. Screen-by-Screen Authentic UI Blueprints

### 4.1 New Post / Upload Bay (`pages/upload/index.tsx`)
**Route:** `/upload` | **Page Title:** `Upload` | **Container:** single centered column `max-w-2xl` (`672px`), `gap-4` (`16px`), 3 white `Section` cards (`rounded-[10px]`, bg `#FFFFFF`, `1px solid rgba(0,0,0,0.08)`, `p-4`).

1. **Card 1: `Channel`** (right hint: `1 of 1 take jobs` or `4 of 6 take jobs`):
   - Field `Platform`: `Segmented` control (`bg #F4F4F5 p-0.5 rounded-lg`) with `youtube.svg` (`14px`) + `YouTube` (selected: bg `#FFFFFF` shadow-xs).
   - Field `Channel`: `ChannelPicker` full-width combobox (`h-9`, bg `#FFFFFF`, border `rgba(0,0,0,0.12)`): displays selected channel name + muted slot badge (e.g. `Creator Channel · YT 01`) and `ChevronsUpDown`. Dropdown shows searchable list (`Search channels or slots...`), checkmark for selectable, `lock.svg` for locked/exempt channels.
2. **Card 2: `File`**:
   - Idle state (`data-testid="drop-zone"`): dashed border (`1px dashed rgba(0,0,0,0.16)`), bg `#FCFCFC`, centered `upload.svg` (`24px` muted), text `Drop a video here, or`, outline `sm` button **`Choose a file...`**, caption `.mp4, .m4v, .mov, .webm · up to 4 GB`.
   - Uploading state: filename + `8px` progress bar (track `#ECECEE`, fill `#4F6782`) + mono `tabular-nums` readout `64% · 148.2 MB of 231.5 MB` + ghost `Cancel` button.
   - Uploaded state (`UploadedFile` card, bg `#F4F4F5` rounded-lg `p-3`): `file-video.svg` (`20px`), bold filename (`ep14_final_4k.mp4`), metadata row (`231.5 MB · 1920x1080 · 482 s · mp4`), mono SHA-256 line (`sha256 9f3c2a1b8e4d7012...`), ghost `X` clear button.
3. **Card 3: `The post`** (right hint: `YouTube`):
   - `Where it goes`: `Segmented` toggle (`Queue it` | `Add to the Library`).
   - `Post type`: `Segmented` toggle (`Video` | `Short`) - auto-detects vertical videos `<= 180 s` as `Short`!
   - `Title`: text input (`maxLength=100`).
   - `Description`: 4-row textarea.
   - `Tags`: text input (`Comma separated.`).
   - Checkbox: `Made for kids` (unchecked by default).
   - 3-column YouTube wizard row (`grid-cols-3 gap-3`): `Video language` (`English`), `Category` (`Education`), `License` (`YouTube's default` / `Standard YouTube License` / `Creative Commons - Attribution`).
   - `Playlists`: 2-row textarea (`One name per line, at most 20.`).
   - `Visibility`: select dropdown (`Private`, `Unlisted`, `Public`, `Scheduled (YouTube releases it)`, `Scheduled, then public`, `Unlisted, then public`).
   - `When`: `Segmented` toggle (`Now` | `Next schedule slot` | `At a time` -> shows `datetime-local` input + timezone).
4. **Action Footer Row:**
   - Primary button (`bg #4F6782`, text `#FFFFFF`, `h-9 px-4 rounded-md`): `send.svg` (`16px`) + **`Queue upload`** (or `Library` + `Add to the Library`).
   - Adjacent `Tone` info pill (`bg #EEF2F6`, text `#4F6782`, border `rgba(79,103,130,0.28)`): `YT 01 · YouTube`.
   - On success: crisp confirmation `Alert` card (`Queued`, mono job ID `dj_8a31f4c09e2b7714`, outline button `Open the job`, ghost button `Upload another`).

---

### 4.2 Home Dashboard (`pages/overview/index.tsx`)
**Route:** `/` | **Page Title:** `Home` | **Layout:** `grid gap-3 lg:grid-cols-2`, all cards `#FFFFFF` with `1px solid rgba(0,0,0,0.08)` and `rounded-[10px]`.

1. **Optional First-Run Banner (`LaunchOnboardingBanner`):**
   - Renders above grid when 0 nodes or 0 slots exist: `rocket.svg` in `#EEF2F6` square, title `Finish fleet onboarding`, CTA button `#4F6782` **`Launch Setup Wizard`**, dismiss `X`.
2. **Row 1 (2 columns):**
   - Left Card **`Needs you`** (hint link `open the list`): large `30px` semibold `tabular-nums` count (`0` muted or `>0` `#C53030`) + `open`, subtext `0 acknowledged · 12 resolved`.
   - Right Card **`Pacing`**: 2-column `dl` grid: `Quiet hours` (`23:00 to 07:00`, `Europe/Berlin`), `Random delay` (`up to 15m`, `added to every planned start`), `Posting times` (link to `Accounts` and `Platforms`).
3. **Row 2 (full width): `Jobs by state`** (hint: `18 in total`):
   - 9 equal clickable tiles (`grid-cols-9 gap-2`, `min-h-14`, `rounded-md`, `1px solid rgba(0,0,0,0.08)`):
     - `planned`, `ready`, `claimed`, `running`, `published, unverified` (amber `#B45309` when > 0), `verified`, `failed` (`#C53030` when > 0), `blocked` (`#C53030` when > 0), `cancelled`.
   - Each tile: large `20px` semibold `tabular-nums` count on top, `11px` muted state name below.
4. **Row 3 (full width): `Uploads per day`** (hint: `142 verified in 20 weeks`):
   - Authentic 20-week GitHub-style `HeatCalendar`:
     - `16px x 16px` square cells, `4px` gap (`20px` pitch), `4px` radius, 7 rows (Mon to Sun), month labels (`10px`) across top row.
     - 5 intensity steps `[0, 24, 46, 70, 94]%` mixing `#2F8A55` (verified green) or `#4F6782` (slate blue) against `#F4F4F5` empty cell fill.
     - Bottom legend row: date range left (`Jul 18 - Dec 4`), right `less` [5 x `12px` swatches] `more`.
     - Clicking a cell opens `DayDetail` stacked bar chart (`Verified` vs `Not verified` + `Open in Records` button).
5. **Row 4 (full width): `Nodes`** (`NodeChipsSection`):
   - Row per node: label (`Studio PC 01`), `production` `ok` Tone pill, version pill (`v2.4.0 a81f3c2`), right-aligned `heartbeat 4s ago`.
6. **Row 5 (full width): `Slot readiness`** (`SlotStrip`, hint: `IP · Bitwarden assigned · Bitwarden extension logged in`):
   - Totals line: `IP ok on 4 of 4 slots · Bitwarden ready on 4 of 4 slots`.
   - 4-column list of slots (`YT 01`, `YT 02`, ...), each row showing slot name on left + 3 `14px` Lucide status icons on right (`globe.svg`, `key-round.svg`, `shield-check.svg` tinted `#2F8A55` ok, `#C53030` missing, or `#9B9BA1` unknown).
7. **Row 6 (2 columns):**
   - Left **`Platform switches`**: 2-col list of platforms (`YouTube`, `X`, `TikTok`, `Instagram`, `LinkedIn`, `Pinterest`, `Facebook`) each with Tone badge (`enabled` green / `off` grey / `parked` amber) + `sliders-horizontal.svg`.
   - Right **`Test-targets mode`**: `on` (`ok`) or `off` (`warn`) Tone pill + allowlist rows (`slot · platform · handle`).

---

### 4.3 Guided 4-Step First-Run Onboarding (`pages/onboarding/index.tsx`)
**Route:** `/onboarding` | **Page Title:** `First-Run Onboarding` | **Top-Right Actions:** mono pill `Step 1 / 4` + outline `Exit to Setup`.

- **Top 4-Step Interactive Stepper (`grid-cols-4 gap-2`, rounded-lg border, bg `#F4F4F5` p-2):**
  1. `1. Enrol Execution Node` (creator video: `1. Connect Your PC`)
  2. `2. Browser Provider & OS Preflight` (creator video: `2. Pick Your Browser`)
  3. `3. Bind Channel Slot` (creator video: `3. Connect Channel`)
  4. `4. First Safe Private Test`
  - Current step: bg `#FFFFFF`, border `1px solid #4F6782`, number circle filled `#4F6782` with white numeral. Completed step: green check circle (`#ECFDF3`, border `#2F8A55`, check `#2F8A55`).
- **Step 1 Panel (`grid lg:grid-cols-[1fr_22rem]`):**
  - Left card: `Control Plane URL` + `One-time pairing code` (`PAIR-7X4K-9M2P`), copyable CLI box (`UploaderNode.cmd enrol --plane ... --code ...`), Windows Admin Bootstrapper box with segmented `-DryRun` | `-Verify` toggle (`Non-elevated · 0 writes`).
  - Right card **`Live node heartbeat`** (`Polls every 10 s`): status dot (`#2F8A55` live / `#B45309` stale / `#9B9BA1` waiting), label `Heartbeat live`, mono count `1/1 online`, active node card with `production` pill + `heartbeat 3s ago`.
- **Step 2 Panel (`Browser Provider & OS Preflight`):**
  - 2x2 radio card grid (`grid-cols-2 gap-3`):
    1. **`Multilogin`** - green badge `Verified Live` (`Mimic engine · Zero-CDP enforced`)
    2. **`AliasMode`** - slate badge `Local Mode` (`Free local anti-detect browser`)
    3. **`Signed Chrome / Edge BYO`** - green badge `Smart App Control Compatible` (`Bring your own signed browser`)
    4. **`AdsPower`** - amber badge `Untested (Community Preview)`
  - Below grid: `Windows 11 Smart App Control Preflight` callout card (`shield-check.svg` green for Multilogin/Signed Chrome, `shield-alert.svg` amber for AliasMode) + verification checkbox.
- **Step 3 Panel (`Bind Channel Slot` - Fail-Closed Safety Showcase):**
  - Left card: `Slot name` (`YT 01`), `Channel ID or @handle` (`UC...` or `@handle`), `Slot timezone` input + 5 preset chips (`Europe/Berlin`, `America/New_York`, `America/Los_Angeles`, `Europe/London`, `UTC`), and the prominent **Safety Switch Box**:
    - `lock.svg` (`#2F8A55`) + **`Safe fail-closed private visibility default`** + `Switch` toggled **ON** (`#4F6782` / `#2F8A55`).
    - Subtext: `All initial uploads lock to private until manually promoted.`
  - Right card **`Slot binding preview`**: header `YT 01` + green lock pill **`private (fail-closed)`**, key-value summary (`Slot key: yt_01`, `Channel ID`, `Timezone`, `Browser driver`, `allow_public: false`).
- **Step 4 Panel (`First Safe Private Test`):**
  - Left card: 4 verification checklist rows with checkbox + title + right mono status badge:
    1. `Private visibility enforced` -> pill `visibility: private`
    2. `Zero CDP verified` -> pill `CDP sockets: 0`
    3. `v8 kinematics active` -> pill `engine: v8`
    4. `Node & browser preflight reviewed` -> pill `preflight: ready`
  - Action buttons: Primary `#4F6782` **`Open Upload Bay (Private Test)`** + outline **`Inspect v8 Kinematics in Motion Lab`**.
  - Right card: `Configuration summary` (Nodes online, Browser provider, Target slot, Timezone, Visibility rail `Private (fail-closed)`, Kinematics `v8 active`, Checklist progress `4 / 4`).
- **Footer bar:** `Previous step` | current step title | `#4F6782` `Next step` (or `Launch first private test` on Step 4).

---

### 4.4 Map Studio & Pre-Run Simulator (`pages/maps/map-simulator.tsx`)
**Route:** `/maps` | **Page Title:** `Digital Map Studio & Pre-Run Simulator` | **Top-Right:** `Catalog: Built-in Blueprints` pill + `+ Create Custom Map` button.

- **2-Column Layout (`lg:grid-cols-[18.5rem_1fr]`):**
  - **Left Panel (`Map Catalog`, `10 total`):**
    - Search input (`Search maps or locators...`)
    - Group 1 **`Core Platforms (6)`** (`Web UIA`): `YouTube Studio`, `X / Twitter`, `LinkedIn`, `Instagram`, `TikTok`, `Facebook` (with icon + locator count).
    - Group 2 **`Extensible Desktop & Custom Apps (4)`** (`Desktop`): `Outlook`, `Windows File Explorer`, `AdsPower`, `Microsoft Store`.
    - Bottom button: `+ Create Custom Map`.
  - **Main Workspace:**
    1. **Workspace Tabs:** `Simulate Run` (active `#4F6782` fill) | `State-Transition Graph & Map JSON` | `Versions & UI Drift v1`. Right meta: `youtube_studio · v1 active · 4 screens · 6 dry-run steps`.
    2. **Mode & Trust Bar:**
       - Left segmented group: `Simulated Preview (0 Real Clicks)` | `Live Node Probe (Read-Only UIA Check)`.
       - Right Trust Banner (`bg #EEF2F6`, border `rgba(79,103,130,0.32)`): `shield-check.svg` + mono **`SANDBOX DRY-RUN PREVIEW · 0 REAL OS CLICKS FIRED`** + badge `OS clicks: 0`.
    3. **Studio Control Deck:**
       - Row 1 `Display & Zoom:` 5 preset buttons (`1920x1080 · 100%`, `1440x900 · 100%`, `1366x768 · 125%`, `2560x1440 · 150%`, `1920x1080 · 125% Zoom`) + right badge `Calibration Match: 100% Baseline (100%)` (or amber `Scroll-Reveal Adapted`).
       - Row 2 `Execution Mode:` 7 pills (`Explore`, `Repeat Routine`, `Procedural Paths`, `Community Management`, `Unfamiliar Software`, `Popup Hygiene`, `Drift Audit`) + right `seed #1042` + outline `Re-Roll Stochastic Seed`.
    4. **Screen Selector Bar:** `Upload Video Modal` | `Channel Dashboard` | `Content Draft Readback` | `Login / 2FA Wall` (amber shield icon) + active locator pill (`role=button · name=/Select files/i`).
    5. **Schematic Wireframe Canvas (`960x540` SVG, white `#FFFFFF` window inside `#FCFCFC` stage):**
       - Window header bar (`#F4F4F5`, 3 neutral macOS-style circles `#D4D4D8`, title `YouTube Studio - Upload Video Modal`, mono route `studio.youtube.com/channel/{id}/videos/upload`).
       - Semantic UI control boxes (zero hardcoded pixel maps):
         - Toolbar: `Select files` (`role=button`)
         - Composer: `Title input` (`role=textbox`, live simulated typing with `|` caret), `Description box` (`role=textbox`)
         - Body: `Visibility: Private` (`role=radio`)
         - Footer left (danger zone, dashed crimson `#C53030` border, tint `#FEF2F2`): `Delete forever` (`LOCKED · FORBIDDEN`)
         - Footer right (approval gate, amber `#B45309` border, tint `#FFFBEB`): `Save` (`LOCKED · APPROVAL`)
       - Optional compact viewport fold line: dashed amber horizontal line labeled `AUTO SCROLL-REVEAL FOLD`.
       - **Animated Curved Cursor Trail:** multi-segment Plamondon trajectory colored with Look B Light Slate Blue ramp (`#C3D0DE -> #22303F`), stroke width `1.8px` to `4.2px` scaling with speed, vector cursor arrow (`#0A0A0B` fill, `#FFFFFF` outline) + settle dwell ring (`r=9` moving -> `r=16` dwelling).
       - **Shield Lock Checkpoint Overlay** (docked at bottom of stage on Step 5/6):
         - Approval Gate (amber border): `lock.svg` + `Shield Lock Checkpoint · Paused at Operator Approval Gate` + `#4F6782` button **`Simulate Approval & Continue`**.
         - Forbidden Delete (crimson border): `octagon-x.svg` + `Shield Lock Checkpoint · Forbidden Destructive Control Blocked` + pill **`Hard-Blocked · Cannot Bypass`**.
    6. **Playback Toolbar:** `#4F6782` `Simulate Run` / `Pause`, `Step Back`, `Step Forward`, `Reset`, speed toggle (`0.5x | 1x | 2x`), mono telemetry (`Step 4 / 6 | 3560 / 4460 ms | 1,420 px/s`), and Velocity Ramp Legend bar (`Settle` [gradient] `Peak Ballistic`, `0 hard-coded pixels`).
    7. **Pre-Run Step Audit Log:** numbered rows `01` to `06` with status icon (`check-circle-2`, `lock`, `octagon-x`), description, locator, estimated `ms`, and guard badge (`Safe`, `Approval Gate`, `Forbidden Blocked`).

---

### 4.5 Motion Lab & Live Node Cursor Trace (`pages/lab/index.tsx` + `live-trace-overlay.tsx`)
**Route:** `/lab` | **Page Title:** `Motion Lab` | **View Tabs:** `Simulation Bench` | `Live Node Trace`.

- **Live Node Trace Panel (`LiveNodeTraceOverlay`):**
  1. **Control Toolbar:**
     - Header badge: `Live Telemetry Stream` (`#2F8A55` dot) or `Replay Demo Mode (Node Idle)` (`#4F6782` dot).
     - Active Model & Step Pill: model badge (`Procedural Map` / `Vision Jev` / `BYOK`) + active goal string + mono latency (`14 ms`) + confidence (`99%`).
     - Selectors: `Execution node` (`Execution Node 01`), `Replay trace` (`Social Post · Typing & Clicks` | `Modal Recovery · Vision Jev` | `Studio Upload · Procedural Map`), `Pause`/`Play demo`, `Restart`.
  2. **7-Card Real-Time Telemetry Strip (`grid-cols-7 gap-2`, white cards, mono `tabular-nums`):**
     - `KINEMATICS` (`v8`), `DROP RATE` (`0.3%`), `TIMING DRIFT` (`1.4 ms`), `T_PEAK MEDIAN` (`0.39` + green badge `0.28-0.50` + horizontal mini gauge bar showing `[28%..50%]` green zone with marker needle), `PATH RATIO` (`1.04x`), `IKI CV` (`0.24`), `SELF-HEAL` (`1`).
  3. **2-Column Stage (`lg:grid-cols-[1fr_22rem]`):**
     - **Left (`Speed-Dot Trajectory Canvas`):**
       - Header controls: `Speed Heat Trail` toggle button, live speed (`1,280 px/s`), timecode (`1820 / 2540 ms`), `Hitboxes` switch.
       - `1920x1080` SVG canvas (120px light calibration grid `#F1F1F3`): target wireframe boxes with live typed mono text, dashed semantic safe-ellipse hitboxes (`CTA`, `INPUT`, `ICON`, `DISMISS`), continuous Slate Blue heat-trail segments + speed dots + click landing dwell rings (`#2F8A55` hit / `#B45309` re-aim) + live pointer reticle.
       - Replay Scrubber bar: `Play/Pause`, timeline slider, mono `ms` timecode, speed pills (`0.25x | 0.5x | 1x`).
       - `Speed Heat Scale` bar (`0 px/s · Settle` -> `Peak px/s` with live vertical marker).
       - **`Keystroke Cadence Pulses` bar:** 16 vertical bars scaling with each key's IKI (`#4F6782` normal, `#B45309` typo, `#C53030` backspace `BS`) + single-char mono labels beneath (`P`, `r`, `o`, `d`, `u`, `c`, `t`, `SP`, ...).
     - **Right (`Click & Typing Event Stream`):** chronological cards showing badge (`Procedural Map`, `Hitbox OK`, `Typing Pulse`, `Vision Jev · Self-Heal`), `+ms` timestamp, title, and mono metrics (`dwell 82 ms · offset 3.4 px`).

---

### 4.6 Interactive Tutorial & Calibration (`pages/tutorial/index.tsx`)
**Route:** `/tutorial` | **Page Title:** `Customer Tutorial & Environment Calibration` | **Actions:** `Step X of 6`, `XX% Complete`, `Reset Tutorial`.

- **6-Step Progress Bar:** `1 Connect Agent` -> `2 Screen & DPI` -> `3 Dry-Run Lab` -> `4 Modes & Models` -> `5 Ecosystem` -> `6 Safe Launch`.
- **Key Visual Beats for Launch Films:**
  - **Step 1 (Coding Agent Setup):** 3 cards (`Claude Code` / `claude`, `Antigravity` / `agy`, `Codex` / `codex` with bundled logos from `assets/icons/agents/`), Browser Provider pills (`Signed Chrome` | `Multilogin` | `AliasMode`), 1-click `Copy Prompt` button.
  - **Step 2 (Any Screen / DPI Calibration):** 4 live telemetry tiles (`Detected Screen`, `Device Pixel Ratio`, `Live Viewport`, `Browser Locale`), preset chips (`1920x1080 @ 100%`, `1440x900 @ 100%`, `1366x768 @ 125%`, `2560x1440 @ 150%`, `de-DE Locale`), nested rectangle diagram comparing effective viewport vs `1920x1080` baseline, and `Generate Calibrated Map v2` button.
  - **Step 3 (Zero-Risk Practice Sandbox, `640x280` SVG):**
    - Top badge: `SANDBOX PRACTICE · 0 REAL CLICKS FIRED`.
    - Controls: `#4F6782` `Run Practice Cursor`, `Reset`, live `Speed: X px/s`, `Real OS Clicks: 0`.
    - 4 schematic targets: `1. Upload` (`button · safe`), `2. Title` (`textbox · safe`), `3. Private Save` (`draft · safe`), and dashed crimson `Shield-Locked: Delete` (`HALTED · APPROVAL REQUIRED`).
    - Animated curved trail stops cleanly above `Delete` and reveals callout box: **`SHIELD LOCK ENGAGED - PAUSED BEFORE DELETE`**.
  - **Step 4:** 7 Execution Mode cards + 4 Decision Model cards (`Google Gemini CUA`, `OpenAI CUA`, `Local UI-TARS / Qwen / LAYA`, `JEV`).
  - **Step 6:** 4/4 Safe Launch Checklist + 3 direct action cards (`Open Map Studio`, `Open Studio CLI`, `Run First Private Upload`).

---

### 4.7 `human-kinematics` Neuromotor Physics Lab (Re-Skinned to Look B Light)
Source: `C:\Projekte\human-kinematics\web\src\` (`HeaderBar.tsx`, `App.tsx`, `PointerStage.tsx`, `TelemetryPanel.tsx`, `KeystrokeLab.tsx`, `BenchmarkLab.tsx`) and reference screenshots in `C:\Projekte\human-kinematics\docs\assets\`.

This is the **scientific proof centerpiece** for showing why mouse & keyboard actuation looks 100% human. Re-skin its dark surfaces cleanly onto Look B Light (`#FCFCFC` page, `#FFFFFF` cards & SVG stage, `1px solid rgba(0,0,0,0.08)` borders, `#4F6782`/`#22303F` Slate Blue trajectories, `#B45309` WindMouse, `#9B9BA1` dashed Linear Robot):

1. **Header Bar (`h-14`, `#FFFFFF`, bottom rule `rgba(0,0,0,0.08)`):**
   - Left: `activity.svg` inside `28x28` `#EEF2F6` rounded square + mono **`human-kinematics`** | `Neuromotor Input Physics Lab` (creator variant: `Human Motion Lab`).
   - Center 5-tab bar (`bg #F4F4F5 p-0.5 rounded-lg`): **`Pointer Kinematics`** | **`Keystroke Dynamics`** | **`Adversarial Benchmark`** | `Your Mouse vs. v4` | `Build Your Engine`.
   - Right: `Live Python API` status pill + `v1.0.0 · v1-v4 Core` + `Docs`.
2. **Tab 1 - Pointer Kinematics (65% Stage / 35% Telemetry Split):**
   - **Control Strip:** 4 model pills (`Sigma-Lognormal (Human v4)` slate dot, `WindMouse (Naive)` amber dot, `Linear Robot` grey dot, `Overlay All 3`), HID Polling segmented toggle (`125 Hz | 500 Hz | 1,000 Hz`), action buttons (`Compare All 3` `#4F6782`, `Fitts 8-Target Ring`, `Replay`, `Clear`).
   - **Left `PointerStage` (`840x500` SVG oscilloscope):**
     - Top bar: `(136, 356) -> (688, 146) · 591 px · -20.8 deg` + 5 layer toggle chips (`Speed Heat`, `Velocity Dots`, `Chord`, `Coalescing 60Hz`, `4x Zoom`).
     - Grid: `20px` minor (`#F1F1F3`), `100px` major (`#E4E4E7`), mono axis ticks (`100..800`, `100..400`).
     - Curves: `ORIGIN` crosshair -> smooth bowed Slate Blue human trajectory with `bow 8.1% (48px)` chord callout vs jagged amber WindMouse vs dashed grey Linear line -> `TARGET · W=32px` dashed slate aperture.
     - **Floating `4x LANDING` Microscope Inset** (`168px` wide, docked in clearest corner, `#FFFFFF` fill, `rgba(0,0,0,0.13)` border, `5px` magnified reticle, header `4x LANDING · err 1.1px`): zooms 4x into the micro-deceleration & final settle inside the target circle.
     - Footer bar: `v(t) 0 [Slate Blue gradient] 3,952 px/s` scale badge + model legend + scrubber + `783 / 783 ms` + `Seed` + `Replay`.
   - **Right `TelemetryPanel` (3 stacked white cards):**
     1. **`Velocity Profile v(t)` (`380x168` SVG):** shaded `#EEF2F6` human zone `[0.28-0.50]` labeled `0.28-0.50`, smooth asymmetric Slate Blue bell curve (`t_peak = 0.395`) towering over flat dashed Linear line & noisy amber WindMouse line.
     2. **`Biomechanics Telemetry` (2x3 `tabular-nums` grid):** `Path Ratio` (`1.015x`), `Peak Time (t_peak)` (`0.395`, `human [0.28-0.50]`), `Peak Speed` (`3,952 px/s`), `Lateral Bow` (`8.1%`), `Polling / Samples` (`500 Hz · 279`), `Fitts Index (ID)` (`4.28 bits`).
     3. **`Detector Readiness`:** header badge **`5/5 · Human-Like`** (`#EEF2F6` bg, `#22303F` text) + 5 checkmark pills (`Asymmetric Bell`, `2/3 Power Law`, `Curvature Band`, `Coalesced Sub-Samples`, `Non-Linear Variance`).
3. **Tab 2 - Keystroke Dynamics (`KeystrokeLab.tsx`):**
   - Top input strip: `Target Phrase` + WPM pills (`65 | 85 | 110 WPM`) + `QWERTY Typos` toggle + `Seed` + `#4F6782` `Simulate Human Typing`.
   - `Live Typo & Self-Correction Playback` terminal box (amber highlight on live typo character before realistic `BS` self-correction!).
   - **`Keystroke Dwell & N-Key Rollover Gantt Strip`:** 5 cycling lanes (`CH1`..`CH5`), 500ms vertical gridlines, Slate Blue `#4F6782` rounded dwell pills (`N`, `e`, `u`, `r`, `o`...), pale slate overlap bridges showing authentic N-key rollover (`rollover +9ms`), and amber `#B45309` bars for typos + `BS` backspace!
   - Bottom split: 6 metric cards (`Effective WPM: 85.7`, `IKI Mean: 130 ms`, `IKI CV: 0.488`, `Dwell Mean: 81 ms`, `Rollover %: 28.8%`, `Typo Rate: 4.1%`) + **`1/f Inter-Key Interval Rhythm`** SVG waveform (`#4F6782` organic human timing curve oscillating naturally around dashed `#9B9BA1` robot metronome line).
4. **Tab 3 - Adversarial Benchmark (`BenchmarkLab.tsx`):**
   - 4 KPI tiles: `Total Reaches Evaluated: 90`, `Sigma-Lognormal Pass Rate: 100%`, `Fitts's Law R²: 0.965`, `Population Non-Linkability: 82 / 100`.
   - Side-by-side 3-model comparison table ending in verdict badges: `Linear Robot` (`Synthetic Flag` grey) | `WindMouse` (`Borderline` amber) | `Sigma-Lognormal v4` (`Human-Like` Slate Blue).
   - Right stacked plots: `Fitts's Law Linearity (ID vs MT)` scatter plot (`R² = 0.965`) + `Trial Non-Linkability Cloud (t_peak vs Bow %)` showing stochastic human points clustered cleanly inside the dashed `human zone` rectangle.

---

## 5. Bundled Offline HyperFrames Asset Pack & Verification

All assets are stored locally inside `C:\Projekte\marketing-video-forge\campaigns\uploader-free-launch\assets\` for **100% deterministic, zero-network HyperFrames rendering**.

### 5.1 HyperFrames CLI Verification
- Tested command in `C:\Projekte\marketing-video-forge`: `npx hyperframes --version`
- Verified installed version: **`0.10.11`** (exit code `0`, ships vendored `gsap@3.15.0` and `gsap@3.14.2`).

### 5.2 Local Fonts & Exact `@font-face` CSS
All 6 bundled `.woff2` files passed `wOF2` binary header verification. Copy `assets/fonts/` into each HyperFrames composition's `assets/fonts/` folder (or reference via relative path) and include:

```css
/* Primary TubeAPI UI & Display Sans (Variable weight 100-900: Regular 400, Medium 500, SemiBold 600, Bold 700, ExtraBold 800) */
@font-face {
  font-family: 'Inter';
  font-style: normal;
  font-weight: 100 900;
  font-display: block;
  src: url('assets/fonts/Inter.woff2') format('woff2');
}

@font-face {
  font-family: 'Inter';
  font-style: italic;
  font-weight: 100 900;
  font-display: block;
  src: url('assets/fonts/Inter-italic.woff2') format('woff2');
}

/* Primary TubeAPI Monospace (Counters, Coordinates, CLI, Telemetry) */
@font-face {
  font-family: 'GeistMono';
  font-style: normal;
  font-weight: 100 900;
  font-display: block;
  src: url('assets/fonts/GeistMono.woff2') format('woff2');
}

/* Optional Secondary Lab Monospace (human-kinematics oscilloscope parity) */
@font-face {
  font-family: 'JetBrains Mono';
  font-style: normal;
  font-weight: 100 800;
  font-display: block;
  src: url('assets/fonts/JetBrainsMono-normal.woff2') format('woff2');
}
```

> Ready-to-link stylesheet also written at `assets/fonts/fonts.css`.
> Font files bundled:
> - `assets/fonts/Inter.woff2` (`48,256 B`, TubeAPI canonical variable sans)
> - `assets/fonts/GeistMono.woff2` (`23,108 B`, TubeAPI canonical variable mono)
> - `assets/fonts/Inter-normal.woff2` (`73,016 B`, optical-size variable normal)
> - `assets/fonts/Inter-italic.woff2` (`79,744 B`, optical-size variable italic)
> - `assets/fonts/JetBrainsMono-normal.woff2` (`40,480 B`)
> - `assets/fonts/JetBrainsMono-italic.woff2` (`42,928 B`)

### 5.3 Local Three.js ESM & GSAP Vendor Pack (`assets/vendor/`)
1. **Primary Three.js ESM (`assets/vendor/three.module.js`):**
   - Version: **`three@0.181.2`** (`REVISION = "181"`)
   - Size: **`719,759 bytes`**
   - Verified via Node ESM `import()`: **428 exports** (`Scene`, `PerspectiveCamera`, `WebGLRenderer`, `Mesh`, `BoxGeometry`, `MeshStandardMaterial`, `ShaderMaterial`, `CatmullRomCurve3`, `TubeGeometry`, `BufferGeometry`, `Points`, `Line`, `LineBasicMaterial`, `Color`, `Vector3`, `Group`, `AmbientLight`, `DirectionalLight`, `PointLight`, `Clock`, etc.), **`hasImport: false`** (100% self-contained single file, zero external dependencies).
   - Usage in HyperFrames `<script type="module">`:
     ```html
     <script type="module">
       import * as THREE from './assets/vendor/three.module.js';
       // Deterministic seek-safe Three.js scene driven by HyperFrames seek(t)
     </script>
     ```
2. **Optional Three.js IIFE + Post/Geometry Helpers (`assets/vendor/three-bundle.js`):**
   - Size: **`709,225 bytes`** (binds `window.THREE` and `window.THREEX` with `EffectComposer`, `RenderPass`, `UnrealBloomPass`, `OutputPass`, `ShaderPass`, `RoomEnvironment`, `RoundedBoxGeometry`).
3. **Local GSAP `3.15.0` (`assets/vendor/gsap.min.js` + plugins):**
   - `assets/vendor/gsap.min.js` (`72,927 B`)
   - `assets/vendor/CustomEase.min.js` (`7,143 B`)
   - `assets/vendor/MotionPathPlugin.min.js` (`22,002 B` - ideal for deterministic curved pointer motion paths!)

### 5.4 Real Bundled SVG Icon Pack (`assets/icons/`)
- **TubeAPI Brand Crest:** `tubeapi-logo-light.svg`, `tubeapi-logo-slate.svg`, `tubeapi-logo-dark.svg`
- **Authentic Platform Marks (`assets/icons/platforms/`, 7 SVGs extracted from Fleet Console's `@icons-pack/react-simple-icons`):** `youtube.svg`, `youtubestudio.svg`, `x.svg`, `tiktok.svg`, `instagram.svg`, `facebook.svg`, `pinterest.svg`
- **Coding Agent Marks (`assets/icons/agents/`, 7 SVGs):** `claude.svg`, `claudecode.svg`, `codex.svg`, `gemini.svg`, `github.svg`, `google.svg`, `openai.svg`
- **Authentic Lucide UI Icons (`assets/icons/ui/`, 43 SVGs extracted from Fleet Console's `lucide-react@1.55.0`):** `activity`, `at-sign`, `bell`, `book-open`, `calendar-days`, `chart-column`, `check`, `circle-check`, `compass`, `cpu`, `crosshair`, `eye`, `file-video`, `flame`, `flask-conical`, `gauge`, `globe`, `house`, `key-round`, `keyboard`, `layers`, `layout-grid`, `list-ordered`, `lock`, `map`, `monitor`, `mouse-pointer-click`, `octagon-x`, `pause`, `play`, `plus`, `rocket`, `rotate-ccw`, `send`, `settings`, `shield-alert`, `shield-check`, `shuffle`, `sliders-horizontal`, `target`, `terminal`, `upload`, `zoom-in`.
