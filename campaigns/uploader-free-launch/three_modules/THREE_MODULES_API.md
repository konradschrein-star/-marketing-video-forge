# TubeAPI / Uploader Launch — Three.js 3D WebGL Modules API

> **Verified on Windows 11 + HyperFrames `0.10.11` + `three@0.181.2` (self-contained local ESM bundle).**
> **STRICT BRAND PALETTE CONTRACT (`brands/tubeapi/brand.json`):**
> **Slate Blue ONLY + Pure Neutral White/Porcelain/Charcoal Greys.**
> Zero red, zero yellow/ochre, zero green, zero neon, zero cyan, zero purple anywhere.
> - **Gallery White / Porcelain:** `#FCFCFC`, `#FFFFFF`, `#F4F4F5`, `#ECECEE`, `#E4E4E7`
> - **Pure Neutral Greys & Obsidian Ink:** `#0A0A0B`, `#2C2C2F`, `#52525B`, `#6C6C72`, `#9B9BA1`, `#B4B4BC`, `#D4D4D8`
> - **TubeAPI Slate Blue Ramp ONLY:** `#22303F`, `#4F6782`, `#7A94B0`, `#A3B6CB`, `#C3D0DE`, `#EEF2F6`
>
> Every module is **100% deterministic** (zero `Math.random()`, `Date.now()`, `performance.now()`, or `requestAnimationFrame`), strictly driven by HyperFrames `hf-seek` timeline time `t`, defaults to `theme: 'light'` (`#FCFCFC` Look B Light), and supports `theme: 'dark'` (`#08090A` Look A Dark).

---

## 1. Files & Local Vendor Bundle

| File | Role |
| --- | --- |
| `assets/vendor/three.module.js` | Self-contained offline single-file `three@0.181.2` ESM bundle (719 KB, zero external `./three.core.js` imports). |
| `three_modules/_three_studio.js` | Shared deterministic PRNG (`mulberry32`), easing, Catmull-Rom camera rail, pure monochrome + Slate Blue theme tokens, neutral daylight light-tent & dark studio PMREM softbox generator, brushed metal / architectural grid / contact shadow textures, and exact TubeAPI 4-quadrant Star Crest SVG shape builder. |
| `three_modules/scene_biomechanics_ribbon.js` | **Module 1:** Dual-mode Biomechanics stage — `shatter_vs_flow` (brittle dark-charcoal/graphite linear beam fractures 36 pale-glass & graphite shards -> dive into glossy Slate-Blue Sigma-Lognormal ribbon) & `sigma_lognormal_ribbon` (real Plamondon Sigma-Lognormal `y = v(t)` ribbon + 8-12 Hz tremor + ISO 9241-9 Fitts Ring + `compareThree: true` racing lifeless light-grey Linear Bot vs jagged mid-grey wireframe WindMouse vs sculptural clearcoated Slate-Blue Human ribbon). |
| `three_modules/scene_zerocdp_stack.js` | **Module 2:** Apple-Silicon 4-layer exploded cutaway — Win32 SendInput/HID 500 Hz Slate-Blue kernel wave, frosted-crystal Windows UIA perception mesh + Slate-Blue scanline, gleaming brushed deep Slate-Blue `:9222` armor shield deflecting a matte-charcoal/grey dashed probe into graphite sparks & Slate-Blue ripples, isolated signed browser pane + Slate-Blue 1:1 proxy orbital ring, and 6 Slate-Blue fiber conduits. |
| `three_modules/scene_appmap_graph.js` | **Module 3:** 41-node 5-stage semantic constellation (`Dashboard -> Upload Modal -> Details -> Visibility -> Read-Back Verify`) in porcelain, neutral grey & Slate Blue + seamless camera dive into a 3D Spatial Hitbox Volume where a frosted dark-charcoal hatched glass slab (`#2C2C2F` @ 30%) slides over sculpted porcelain tiles, depressing occluded tiles to muted pale grey (`#E4E4E7`) while illuminating the exposed safe pocket in crisp signature Slate Blue (`#4F6782` / `#7A94B0`) with a deep obsidian + Slate-Blue reticle locked on the highest-clearance safe pocket. |
| `three_modules/scene_fleet_constellation.js` | **Module 4:** Central Control Plane Core with 3 Slate-Blue & silver gyroscope rings receiving strictly outbound-only Slate-Blue telemetry chevrons from 5 isolated porcelain/glass Channel Pods (`CH-01..CH-05`) with 1:1 Slate-Blue proxy halos + seamless `monolithReveal` into either the 3D brushed Slate-Blue steel **TubeAPI 4-Quadrant Star Crest** (`emblem: 'tubeapi_crest'`, default, with polished Slate-Blue & silver bezel pip) or the 3-bar **Uploader Stack Emblem** (`emblem: 'uploader_stack'`). |
| `three_modules/proof_test/` | Verified 4-second headless HyperFrames proof project (`npx hyperframes check --json` -> `ok: true`, 0 errors across lint/runtime/layout/contrast/craft; pixel-verified ZERO red/yellow/green). |

---

## 2. Verified HyperFrames WebGL Rules (MUST FOLLOW!)

1. **Stage JS modules INSIDE each HyperFrames project root (`./lib/`):**
   HyperFrames sandboxes HTTP origin `/` to the project directory; `../` imports 404. Copy `assets/vendor/three.module.js`, `_three_studio.js`, and needed `scene_*.js` into `<your-film-dir>/lib/` and import from `./lib/...`.
2. **Duration & Timeline Contract:**
   - Always set `data-duration="<seconds>"` on `#root`.
   - **Pure Three.js composition (no GSAP):** Add `data-no-timeline` to `#root`.
   - **Hybrid Three.js + GSAP composition:** Omit `data-no-timeline`, register `window.__timelines["<id>"] = tl`, and drive Three.js via `hf-seek`.
3. **Register `window.__hf.buildReady` synchronously:**
   Resolve after scene construction and initial `renderAt(window.__hfThreeTime || 0)` so Frame 0 never renders blank.
4. **Transparent Alpha over `#FCFCFC` Porcelain White:**
   All scenes run with `alpha: true` (`clearAlpha = 0`) and `NormalBlending` halos in `theme: 'light'` so every surface composites invisibly over `#FCFCFC` gallery white.
5. **Mark full-bleed canvases `data-layout-allow-overflow`:**
   Prevents `canvas_content_at_edge` warnings on edge-spanning 3D geometry.

---

## 3. Unified Module Signature

```js
/**
 * @param {typeof import('three')} THREE  Injected Three.js namespace (path-independent)
 * @param {HTMLCanvasElement} canvas      Target canvas element
 * @param {number} width                  Composition pixel width (e.g. 1920 or 1080)
 * @param {number} height                 Composition pixel height (e.g. 1080 or 1920)
 * @param {object} [options]              Scene-specific options (all optional)
 * @returns {{ renderAt: (t: number) => void, dispose: () => void }}
 */
export function createScene(THREE, canvas, width, height, options = {});
```

Common options across **all 4 modules**:

| Option | Type | Default | Description |
| --- | --- | --- | --- |
| `theme` | `'light' \| 'dark'` | `'light'` | `'light'` = TubeAPI Look B Light (`#FCFCFC` gallery white + pure neutral greys + Slate Blue ONLY). `'dark'` = TubeAPI Look A Dark (`#08090A` + pure neutral greys + Slate Blue ONLY). |
| `duration` | `number` | `4.5`–`5.5` | Nominal internal scene duration in seconds. |
| `seed` | `number` | module-specific | Deterministic Mulberry32 seed. |
| `cameraOffset` | `[number, number, number]` | `[0, 0, 0]` | Additive `[dx, dy, dz]` camera offset (e.g., `[0, 0.3, 3.2]` for vertical `9:16` framing). |
| `exposure` | `number` | `1.06` (light) / `1.14` (dark) | ACESFilmic tone-mapping exposure override. |

---

## 4. Per-Module API Reference

### Module 1: `scene_biomechanics_ribbon.js`
Also exports `computeSigmaLognormalProfile(samples = 320, { seed, tremorAmp })`.

| Option | Type | Default | Description |
| --- | --- | --- | --- |
| `mode` | `'shatter_vs_flow' \| 'sigma_lognormal_ribbon'` | `'sigma_lognormal_ribbon'` | Mode A = Brittle charcoal/graphite beam fractures 36 pale-glass/graphite shards -> dive into glossy Slate-Blue flow. Mode B = Plamondon Sigma-Lognormal velocity-elevated (`y = v(t)`) Slate-Blue ribbon. |
| `duration` | `number` | `4.5` | Scene duration (seconds). |
| `shatterAt` | `number` | `min(duration * 0.36, 1.55)` | Exact fracture timestamp (Mode A). |
| `compareThree` | `boolean` | `false` | Mode B: Races lifeless light-grey Linear Bot (`#B4B4BC`) vs jagged mid-grey wireframe WindMouse (`#6C6C72`) vs sculptural glossy Slate-Blue Human ribbon (`#22303F` -> `#4F6782` -> `#7A94B0`). |
| `fittsRing` | `boolean` | `!compareThree` | Mode B: Renders ISO 9241-9 8-target machined porcelain & Slate-Blue Fitts Ring. |

### Module 2: `scene_zerocdp_stack.js`

| Option | Type | Default | Description |
| --- | --- | --- | --- |
| `duration` | `number` | `5.0` | Scene duration (seconds). |
| `explodeStart` | `number` | `duration * 0.08` | Vertical explode start time. |
| `explodeEnd` | `number` | `duration * 0.44` | Vertical explode settle time. |
| `cdpProbeAt` | `number` | `duration * 0.36` | Timestamp when the matte-charcoal dashed `:9222` probe strikes and ricochets off the brushed deep Slate-Blue armor shield. |

### Module 3: `scene_appmap_graph.js`

| Option | Type | Default | Description |
| --- | --- | --- | --- |
| `phaseMode` | `'full' \| 'constellation' \| 'occlusion'` | `'full'` | `'full'` = 41-node constellation -> dive into Node #21 -> 24-tile Boolean Subtraction solver. `'constellation'` = 41-node flyby only. `'occlusion'` = close-up Boolean Occlusion solver only. |
| `duration` | `number` | `5.5` | Scene duration (seconds). |
| `occlusionStart` | `number` | `duration * 0.40` | Timestamp (`'full'` mode) when camera dives into Node #21 and unfolds the spatial hitbox volume. |

### Module 4: `scene_fleet_constellation.js`

| Option | Type | Default | Description |
| --- | --- | --- | --- |
| `mode` | `'constellation_to_monolith' \| 'constellation_only' \| 'monolith_only'` | `'constellation_to_monolith'` | Controls fleet-only, smooth morph-to-End-Card, or pure End Card monolith reveal. |
| `emblem` | `'tubeapi_crest' \| 'uploader_stack'` | `'tubeapi_crest'` | `'tubeapi_crest'` = Official TubeAPI 4-quadrant Star Crest (`brands/tubeapi/brand.json`) in brushed Slate-Blue steel. `'uploader_stack'` = 3-bar beveled Uploader mark (`favicon.svg`). |
| `duration` | `number` | `5.5` | Scene duration (seconds). |
| `revealAt` | `number` | `duration * 0.48` | Timestamp (`'constellation_to_monolith'`) when the 5 isolated pods converge into the Brand Monolith. |

---

## 5. Copy-Paste Verified Boilerplate (Hybrid GSAP + Three.js)

```html
<!doctype html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1920, height=1080" />
    <script src="./lib/gsap.min.js"></script>
    <style>
      html, body { margin: 0; width: 100%; height: 100%; background: #fcfcfc; overflow: hidden; }
      #root { position: relative; width: 100%; height: 100%; background: #fcfcfc; overflow: hidden; }
      #webgl { position: absolute; inset: 0; width: 100%; height: 100%; display: block; }
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="scene-zerocdp" data-start="0" data-width="1920" data-height="1080" data-duration="5">
      <canvas id="webgl" data-layout-allow-overflow></canvas>
      <h1 id="headline" style="position:absolute; top:64px; left:72px; margin:0; font-size:56px; color:#0a0a0b;">
        Zero CDP. Native OS Input.
      </h1>
    </div>

    <script>
      const tl = gsap.timeline({ paused: true });
      tl.fromTo("#headline", { y: 24, opacity: 0 }, { y: 0, opacity: 1, duration: 0.6, ease: "power3.out" }, 0.15);
      window.__timelines["scene-zerocdp"] = tl;
    </script>

    <script type="module">
      window.__hf = window.__hf || {};
      window.__hf.buildReady = window.__hf.buildReady || {};
      let done;
      window.__hf.buildReady["scene-zerocdp-3d"] = new Promise((r) => (done = r));

      import * as THREE from "./lib/three.module.js";
      import { createScene } from "./lib/scene_zerocdp_stack.js";

      const scene3d = createScene(THREE, document.getElementById("webgl"), 1920, 1080, {
        theme: "light",
        duration: 5.0,
      });

      window.addEventListener("hf-seek", (e) => {
        scene3d.renderAt(e.detail.time);
      });

      scene3d.renderAt(window.__hfThreeTime || 0);
      done();
    </script>
  </body>
</html>
```
