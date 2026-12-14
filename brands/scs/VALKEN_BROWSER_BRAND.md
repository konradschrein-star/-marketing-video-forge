# Valken Browser (Schreiner Content Systems) - Canonical Marketing & 3D Brand Spec

- **Product Name:** `Valken Browser` (previously `ProfileVault` / `SCS ChannelVault`; internal compatibility ID `com.schreinercontentsystems.channelvault` and `cv-node` daemon remain stable for existing installations and Uploader VA UIA interop)
- **Organization:** `Schreiner Content Systems` (`schreinercontentsystems.com`)
- **Strict Brand Firewall (`KB-05`):** Completely isolated from white-hat sister entities (`Axtrelis LLC`, `TubeAPI`, `Avatarity`, `VeoForge`). Never cross-reference sister brands in Valken Browser UI, copy, graphics, or videos.

## Visual Language & Design Tokens
- **Aesthetic:** Linear restraint + Leica hardware machining + obsidian precision optics.
- **Emblem ("The Vault Aperture / Broadcast Key"):** Symmetric `24x24` geometric mark:
  1. Chamfered octagonal vault chassis (`M 7 3.25 H 17 L 20.75 7 V 17 L 17 20.75 H 7 L 3.25 17 V 7 Z`)
  2. Concentric open C-aperture ring (`+/- 38 deg`)
  3. Two-facet broadcast play-prism keyhole (upper slate accent `#4F6782`/`#7A94B0`, lower high-contrast ink `#111317`/`#F4F5F7`)
- **Core Palette (Zero Purple/Indigo/Violet, Zero Neon Glow):**
  - Dark Ground (Hero / 3D Chamber): `#08090C` (obsidian chassis `#0E1014`, elevated `#14171D`)
  - Light Ground (Gallery / Editorial Infographics): `#FCFCFC` (surface `#F4F5F6`, pure `#FFFFFF`)
  - Signature Accent (SCS Slate Blue): `#4F6782` (light) / `#7A94B0` (dark)
  - Semantic Pass (Studio Emerald): `#2F6A4C` (light) / `#8FC1A3` (dark)
  - Semantic Warning (Muted Amber): `#8A6A2A` (light) / `#D3B274` (dark)
  - Semantic Block (Muted Crimson): `#A8433A` (light) / `#E0877D` (dark)
- **Typography:** `Inter` (`400`, `500`, `600`, tight display tracking `-0.025em`) + `Geist Mono` / `JetBrains Mono` strictly for ports, IPs, hashes, and telemetry with `tabular-nums`. Zero em-dashes, zero en-dashes, zero emojis.

## Verified Core Moats (Primary-Source Grounded)
1. **Unlimited Free Local Profiles (`$0` forever):** Competitors cap free tiers at 0 (Octo), 2 (AdsPower), 3 (Dolphin{anty}, GoLogin), or 5 (Multilogin X) and charge `$480` to `$4,200+/yr` for 100-channel / 10-seat agency fleets.
2. **Zero-CDP Native Default + Storefront Lock:** Zero `--remote-debugging-*` flags by default; zero exposed localhost automation ports (`3001`, `50325`, `58888`).
3. **OS-Honest Fingerprinting + 17-Field Post-Login Freeze:** Native OS matches host OS (zero cross-OS spoofing, zero invertible canvas/WebGL noise); 17 hardware/geo fields lock automatically after first Google login.
4. **Fail-Closed Loopback ProxyRelay (`127.0.0.1`):** Credentials stay strictly in zeroized Rust RAM (never browser `argv`); upstream drops fail closed instead of leaking home IP.
5. **16-Check Pre-Launch SanityGate + Anti-Linkage Graph:** Blocks exit-IP drift, dual-stack IPv4/IPv6 leaks, timezone mismatches (`chrono-tz` 600+ zones), AdSense blast-radius collisions, and YouTube's 2-channel/year phone slot quota.
6. **Zero-Knowledge Per-Profile E2EE:** Unique `AES-256-GCM` key per profile wrapped via `X25519` + `Argon2id` KEK + 24-word recovery kit; zero plaintext disk bytes; offline Ed25519 Pro/Fleet license keys (zero phone-home kill switch).
7. **3-Mode Adaptive Cockpit + 1-Click Migration + Native Uploader VA Handoff:** Instant switch between Beginner, Professional, and Expert modes; 1-click import from AdsPower, Dolphin{anty}, Multilogin, and GoLogin; native Zero-CDP handoff into **Uploader VA**.
