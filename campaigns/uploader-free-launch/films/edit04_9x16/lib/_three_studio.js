/**
 * _three_studio.js
 * Shared deterministic studio infrastructure for TubeAPI / Uploader Launch 3D WebGL modules.
 *
 * STRICT BRAND PALETTE CONTRACT (brands/tubeapi/brand.json):
 *  - "Slate blue ONLY. Plain neutral grey base with zero blue tint in neutrals.
 *     Zero neon, zero cyan, zero purple, zero red, zero yellow/ochre, zero green."
 *  - Default `theme: 'light'` (TubeAPI Look B Light):
 *      Gallery white / porcelain: `#FCFCFC`, `#FFFFFF`, `#F4F4F5`, `#ECECEE`, `#E4E4E7`
 *      Pure neutral greys / ink:  `#0A0A0B`, `#2C2C2F`, `#52525B`, `#6C6C72`, `#9B9BA1`, `#B4B4BC`, `#D4D4D8`
 *      TubeAPI Slate Blue ONLY:   `#22303F`, `#4F6782`, `#7A94B0`, `#A3B6CB`, `#C3D0DE`, `#EEF2F6`
 *  - Optional `theme: 'dark'` (TubeAPI Look A Dark):
 *      Obsidian neutral surfaces `#08090A`..`#1B1C1E` + pure neutral greys + TubeAPI Slate Blue ONLY.
 *
 * Strictly deterministic:
 *  - Zero Math.random(), Date.now(), performance.now(), or requestAnimationFrame loops.
 *  - All procedural textures & PMREM studio environments built synchronously at init.
 *  - Accepts injected `THREE` namespace so modules are 100% path-independent.
 */

/**
 * Deterministic seeded PRNG (Mulberry32).
 * @param {number} seed
 * @returns {() => number} deterministic float in [0, 1)
 */
export function mulberry32(seed) {
  let a = (seed | 0) >>> 0;
  return function next() {
    a = (a + 0x6d2b79f5) | 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

/**
 * Deterministic hash of an integer index into [0, 1).
 * @param {number} index
 * @param {number} [salt=1337]
 * @returns {number}
 */
export function hashIndex(index, salt = 1337) {
  let h = (Math.imul(index | 0, 0x27d4eb2d) ^ Math.imul(salt | 0, 0x165667b1)) >>> 0;
  h ^= h >>> 15;
  h = Math.imul(h, 0x85ebca6b) >>> 0;
  h ^= h >>> 13;
  return h / 4294967296;
}

export function seededRange(rng, min, max) {
  return min + (max - min) * rng();
}

export function clamp(value, min, max) {
  if (!Number.isFinite(value)) return min;
  return value < min ? min : value > max ? max : value;
}

export function clamp01(value) {
  return clamp(value, 0, 1);
}

export function lerp(a, b, t) {
  return a + (b - a) * t;
}

export function smoothstep(edge0, edge1, x) {
  const denom = edge1 - edge0;
  if (Math.abs(denom) < 1e-8) return x >= edge1 ? 1 : 0;
  const u = clamp01((x - edge0) / denom);
  return u * u * (3 - 2 * u);
}

export function smootherstep(edge0, edge1, x) {
  const denom = edge1 - edge0;
  if (Math.abs(denom) < 1e-8) return x >= edge1 ? 1 : 0;
  const u = clamp01((x - edge0) / denom);
  return u * u * u * (u * (u * 6 - 15) + 10);
}

export function easeOutCubic(t) {
  const u = clamp01(t);
  return 1 - Math.pow(1 - u, 3);
}

export function easeInOutCubic(t) {
  const u = clamp01(t);
  return u < 0.5 ? 4 * u * u * u : 1 - Math.pow(-2 * u + 2, 3) / 2;
}

export function easeOutExpo(t) {
  const u = clamp01(t);
  return u >= 1 ? 1 : 1 - Math.pow(2, -10 * u);
}

export function easeInOutQuint(t) {
  const u = clamp01(t);
  return u < 0.5 ? 16 * u * u * u * u * u : 1 - Math.pow(-2 * u + 2, 5) / 2;
}

export function easeOutBack(t, overshoot = 1.35) {
  const u = clamp01(t);
  const c3 = overshoot + 1;
  return 1 + c3 * Math.pow(u - 1, 3) + overshoot * Math.pow(u - 1, 2);
}

/**
 * TubeAPI Official Slate Blue Ramp (from brands/tubeapi/brand.json).
 */
export const TUBEAPI_SLATE = Object.freeze({
  darkest: 0x22303f,
  ink: 0x4f6782,
  main: 0x7a94b0,
  lightText: 0xa3b6cb,
  pale: 0xc3d0de,
  tint: 0xeef2f6,
});

/**
 * Pure monochrome neutral + TubeAPI Slate Blue ONLY theme tokens.
 * Zero red, zero yellow/ochre, zero green, zero neon/cyan/purple.
 *
 * @param {'light' | 'dark'} [theme='light']
 */
export function getThemeTokens(theme = "light") {
  const isLight = theme !== "dark";
  if (isLight) {
    return {
      theme: "light",
      isLight: true,
      // Pure neutral whites & ceramics (zero blue/yellow tint in neutrals)
      bgHex: 0xfcfcfc,
      porcelainBright: 0xffffff,
      porcelain: 0xf4f4f5,
      porcelainMid: 0xececee,
      paleGrey: 0xe4e4e7,
      borderGrey: 0xd4d4d8,
      silverGrey: 0xb4b4bc,
      neutralLight: 0x9b9ba1,
      neutralMid: 0x6c6c72,
      graphite: 0x52525b,
      charcoal: 0x2c2c2f,
      inkBlack: 0x0a0a0b,
      // Frosted crystal glass
      glassColor: 0xeef2f6,
      glassOpacity: 0.66,
      glassEdge: 0x4f6782,
      glassEdgeOpacity: 0.65,
      // TubeAPI Slate Blue ramp ONLY
      slateDarkest: 0x22303f,
      slateInk: 0x4f6782,
      slateMain: 0x7a94b0,
      slateLight: 0xa3b6cb,
      slatePale: 0xc3d0de,
      slateTint: 0xeef2f6,
      // Grid & shadow RGBA strings (strictly slate blue & neutral charcoal)
      gridMajorRgba: "rgba(79, 103, 130, 0.22)",
      gridMinorRgba: "rgba(79, 103, 130, 0.10)",
      gridCrossRgba: "rgba(34, 48, 63, 0.40)",
      shadowRgba: "rgba(10, 10, 11, 0.22)",
      haloSlateCore: "rgba(79, 103, 130, 0.54)",
      haloSlateMid: "rgba(122, 148, 176, 0.22)",
      haloDeepCore: "rgba(34, 48, 63, 0.48)",
      haloDeepMid: "rgba(79, 103, 130, 0.20)",
      haloCharcoalCore: "rgba(44, 44, 47, 0.42)",
      haloCharcoalMid: "rgba(108, 108, 114, 0.16)",
      // Rendering guidance
      exposure: 1.06,
      envIntensity: 0.92,
      curtainOpacity: 0.22,
    };
  }
  return {
    theme: "dark",
    isLight: false,
    bgHex: 0x08090a,
    porcelainBright: 0x242528,
    porcelain: 0x141516,
    porcelainMid: 0x0f1011,
    paleGrey: 0x2c2c2f,
    borderGrey: 0x3f3f46,
    silverGrey: 0x71717a,
    neutralLight: 0x8c8c92,
    neutralMid: 0x5f5f65,
    graphite: 0x3f3f46,
    charcoal: 0xd2d2d5,
    inkBlack: 0xf7f7f8,
    glassColor: 0x182230,
    glassOpacity: 0.52,
    glassEdge: 0x7a94b0,
    glassEdgeOpacity: 0.65,
    slateDarkest: 0x22303f,
    slateInk: 0x4f6782,
    slateMain: 0x7a94b0,
    slateLight: 0xa3b6cb,
    slatePale: 0xc3d0de,
    slateTint: 0x1e2a38,
    gridMajorRgba: "rgba(122, 148, 176, 0.24)",
    gridMinorRgba: "rgba(122, 148, 176, 0.10)",
    gridCrossRgba: "rgba(163, 182, 203, 0.40)",
    shadowRgba: "rgba(0, 0, 0, 0.62)",
    haloSlateCore: "rgba(195, 208, 222, 0.88)",
    haloSlateMid: "rgba(122, 148, 176, 0.44)",
    haloDeepCore: "rgba(163, 182, 203, 0.86)",
    haloDeepMid: "rgba(79, 103, 130, 0.42)",
    haloCharcoalCore: "rgba(210, 210, 213, 0.68)",
    haloCharcoalMid: "rgba(140, 140, 146, 0.28)",
    exposure: 1.14,
    envIntensity: 0.78,
    curtainOpacity: 0.24,
  };
}

/**
 * Create a standardized HyperFrames-safe WebGLRenderer.
 */
export function createStudioRenderer(THREE, canvas, width, height, options = {}) {
  const renderer = new THREE.WebGLRenderer({
    canvas,
    alpha: true,
    antialias: true,
    preserveDrawingBuffer: true,
    powerPreference: "high-performance",
  });
  renderer.setSize(width, height, false);
  renderer.setPixelRatio(1);
  if ("SRGBColorSpace" in THREE) {
    renderer.outputColorSpace = THREE.SRGBColorSpace;
  }
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = options.exposure ?? 1.06;
  renderer.setClearColor(0x000000, 0);
  return renderer;
}

/**
 * Procedural equirectangular PMREM Studio Softbox Environment.
 * Strictly neutral whites/greys + TubeAPI Slate Blue negative-fill cards (zero yellow/red/green).
 */
export function createStudioEnvironment(THREE, renderer, options = {}) {
  const isLight = (options.theme ?? "light") !== "dark";
  const w = 1024;
  const h = 512;
  const envCanvas = document.createElement("canvas");
  envCanvas.width = w;
  envCanvas.height = h;
  const ctx = envCanvas.getContext("2d");

  function paintSoftbox(cx, cy, rx, ry, innerColor, midColor, alpha = 1) {
    ctx.save();
    ctx.translate(cx, cy);
    ctx.scale(1, ry / rx);
    const g = ctx.createRadialGradient(0, 0, rx * 0.08, 0, 0, rx);
    g.addColorStop(0.0, innerColor);
    g.addColorStop(0.48, midColor);
    g.addColorStop(1.0, "rgba(0,0,0,0)");
    ctx.globalAlpha = alpha;
    ctx.fillStyle = g;
    ctx.beginPath();
    ctx.arc(0, 0, rx, 0, Math.PI * 2);
    ctx.fill();
    ctx.restore();
  }

  if (isLight) {
    // Pure daylight neutral-white light tent with crisp slate-blue negative-fill cards
    const bg = ctx.createLinearGradient(0, 0, 0, h);
    bg.addColorStop(0.0, "#f2f4f7");
    bg.addColorStop(0.32, "#fafafa");
    bg.addColorStop(0.49, "#ffffff");
    bg.addColorStop(0.55, "#dde4ec");
    bg.addColorStop(0.78, "#f0f1f3");
    bg.addColorStop(1.0, "#e6e7ea");
    ctx.fillStyle = bg;
    ctx.fillRect(0, 0, w, h);

    // Architectural dark slate-blue negative-fill reflection flags for crisp metal contrast on white
    const negBand1 = ctx.createLinearGradient(w * 0.08, 0, w * 0.28, 0);
    negBand1.addColorStop(0, "rgba(34, 48, 63, 0)");
    negBand1.addColorStop(0.5, "rgba(34, 48, 63, 0.72)");
    negBand1.addColorStop(1, "rgba(34, 48, 63, 0)");
    ctx.fillStyle = negBand1;
    ctx.fillRect(w * 0.08, h * 0.22, w * 0.2, h * 0.44);

    const negBand2 = ctx.createLinearGradient(w * 0.62, 0, w * 0.84, 0);
    negBand2.addColorStop(0, "rgba(79, 103, 130, 0)");
    negBand2.addColorStop(0.5, "rgba(34, 48, 63, 0.66)");
    negBand2.addColorStop(1, "rgba(79, 103, 130, 0)");
    ctx.fillStyle = negBand2;
    ctx.fillRect(w * 0.62, h * 0.26, w * 0.22, h * 0.38);

    // Subtle slate-blue horizon strip
    const horizonGrad = ctx.createLinearGradient(0, h * 0.47, 0, h * 0.54);
    horizonGrad.addColorStop(0, "rgba(79, 103, 130, 0)");
    horizonGrad.addColorStop(0.5, "rgba(79, 103, 130, 0.38)");
    horizonGrad.addColorStop(1, "rgba(79, 103, 130, 0)");
    ctx.fillStyle = horizonGrad;
    ctx.fillRect(0, h * 0.47, w, h * 0.07);

    // Pure neutral-white overhead & side softbox strips (zero warm/yellow cast)
    paintSoftbox(
      w * 0.42,
      h * 0.18,
      w * 0.26,
      h * 0.09,
      "rgba(255, 255, 255, 1.0)",
      "rgba(244, 244, 245, 0.78)",
      1.0
    );
    paintSoftbox(
      w * 0.88,
      h * 0.24,
      w * 0.18,
      h * 0.11,
      "rgba(255, 255, 255, 1.0)",
      "rgba(238, 242, 246, 0.68)",
      0.95
    );
  } else {
    const bg = ctx.createLinearGradient(0, 0, 0, h);
    bg.addColorStop(0.0, "#08090a");
    bg.addColorStop(0.38, "#10141b");
    bg.addColorStop(0.52, "#1c2634");
    bg.addColorStop(0.68, "#0e1014");
    bg.addColorStop(1.0, "#060708");
    ctx.fillStyle = bg;
    ctx.fillRect(0, 0, w, h);

    const horizonGrad = ctx.createLinearGradient(0, h * 0.44, 0, h * 0.56);
    horizonGrad.addColorStop(0, "rgba(163, 182, 203, 0)");
    horizonGrad.addColorStop(0.5, "rgba(163, 182, 203, 0.26)");
    horizonGrad.addColorStop(1, "rgba(163, 182, 203, 0)");
    ctx.fillStyle = horizonGrad;
    ctx.fillRect(0, h * 0.44, w, h * 0.12);

    paintSoftbox(
      w * 0.28,
      h * 0.22,
      w * 0.22,
      h * 0.11,
      "rgba(247, 247, 248, 0.96)",
      "rgba(210, 210, 213, 0.42)",
      0.95
    );
    paintSoftbox(
      w * 0.74,
      h * 0.28,
      w * 0.24,
      h * 0.12,
      "rgba(195, 208, 222, 0.96)",
      "rgba(122, 148, 176, 0.42)",
      0.92
    );
  }

  const sourceTexture = new THREE.CanvasTexture(envCanvas);
  sourceTexture.mapping = THREE.EquirectangularReflectionMapping;
  if ("SRGBColorSpace" in THREE) {
    sourceTexture.colorSpace = THREE.SRGBColorSpace;
  }
  sourceTexture.needsUpdate = true;

  const pmrem = new THREE.PMREMGenerator(renderer);
  pmrem.compileEquirectangularShader();
  const envRT = pmrem.fromEquirectangular(sourceTexture);
  pmrem.dispose();

  return {
    envRT,
    texture: envRT.texture,
    sourceTexture,
  };
}

/**
 * Pure neutral-white key + cool slate-blue rim + crisp porcelain hemisphere bounce.
 * Zero yellow/orange color cast!
 */
export function addStudioLighting(THREE, scene, opts = {}) {
  const isLight = (opts.theme ?? "light") !== "dark";

  const key = new THREE.DirectionalLight(
    0xffffff,
    opts.keyIntensity ?? (isLight ? 2.15 : 2.3)
  );
  key.position.set(7.5, 11.0, 7.5);
  scene.add(key);

  const rim = new THREE.DirectionalLight(
    0xa3b6cb,
    opts.rimIntensity ?? (isLight ? 1.5 : 1.85)
  );
  rim.position.set(-9.0, 6.5, -7.5);
  scene.add(rim);

  const kicker = new THREE.DirectionalLight(
    isLight ? 0xeef2f6 : 0x7a94b0,
    opts.fillIntensity ?? (isLight ? 0.85 : 0.6)
  );
  kicker.position.set(-3.5, -3.5, 8.0);
  scene.add(kicker);

  const hemi = new THREE.HemisphereLight(
    isLight ? 0xffffff : 0xc3d0de,
    isLight ? 0xd4d4d8 : 0x101215,
    opts.hemiIntensity ?? (isLight ? 1.15 : 0.78)
  );
  scene.add(hemi);

  return { key, rim, kicker, hemi };
}

/**
 * Procedural radial-gradient halo texture (strictly neutral or slate blue).
 */
export function createRadialGlowTexture(
  THREE,
  coreColor = "rgba(79,103,130,0.54)",
  midColor = "rgba(122,148,176,0.22)",
  outerColor = "rgba(122,148,176,0)",
  size = 256
) {
  const c = document.createElement("canvas");
  c.width = size;
  c.height = size;
  const ctx = c.getContext("2d");
  const half = size * 0.5;
  const g = ctx.createRadialGradient(half, half, 0, half, half, half);
  g.addColorStop(0.0, coreColor);
  g.addColorStop(0.28, midColor);
  g.addColorStop(0.66, outerColor);
  g.addColorStop(1.0, "rgba(0,0,0,0)");
  ctx.fillStyle = g;
  ctx.fillRect(0, 0, size, size);
  const tex = new THREE.CanvasTexture(c);
  if ("SRGBColorSpace" in THREE) {
    tex.colorSpace = THREE.SRGBColorSpace;
  }
  tex.needsUpdate = true;
  return tex;
}

/**
 * Theme-calibrated halo SpriteMaterial (NormalBlending on white gallery canvas).
 */
export function createHaloSpriteMaterial(THREE, texture, isLight, opacity = 0.72) {
  return new THREE.SpriteMaterial({
    map: texture,
    blending: isLight ? THREE.NormalBlending : THREE.AdditiveBlending,
    transparent: true,
    depthWrite: false,
    opacity,
  });
}

/**
 * Soft pure-neutral contact shadow disc texture.
 */
export function createContactShadowTexture(THREE, size = 256, isLight = true) {
  const c = document.createElement("canvas");
  c.width = size;
  c.height = size;
  const ctx = c.getContext("2d");
  const half = size * 0.5;
  const alpha = isLight ? 0.22 : 0.62;
  const rgb = isLight ? "10, 10, 11" : "2, 2, 4";
  const g = ctx.createRadialGradient(half, half, size * 0.06, half, half, half);
  g.addColorStop(0.0, `rgba(${rgb}, ${alpha})`);
  g.addColorStop(0.46, `rgba(${rgb}, ${alpha * 0.52})`);
  g.addColorStop(0.82, `rgba(${rgb}, ${alpha * 0.12})`);
  g.addColorStop(1.0, `rgba(${rgb}, 0)`);
  ctx.fillStyle = g;
  ctx.fillRect(0, 0, size, size);
  const tex = new THREE.CanvasTexture(c);
  tex.needsUpdate = true;
  return tex;
}

/**
 * Procedural horizontal satin brushed-metal micro-grain bump texture.
 */
export function createBrushedMetalTexture(THREE, seed = 404, size = 512) {
  const c = document.createElement("canvas");
  c.width = size;
  c.height = size;
  const ctx = c.getContext("2d");
  const rng = mulberry32(seed);

  ctx.fillStyle = "#808080";
  ctx.fillRect(0, 0, size, size);

  for (let y = 0; y < size; y++) {
    const shade = Math.floor(116 + rng() * 26);
    ctx.fillStyle = `rgb(${shade},${shade},${shade})`;
    ctx.fillRect(0, y, size, 1);
  }
  for (let i = 0; i < 550; i++) {
    const y = Math.floor(rng() * size);
    const x = Math.floor(rng() * size * 0.6);
    const len = Math.floor(size * (0.25 + rng() * 0.75));
    const bright = rng() > 0.5;
    ctx.fillStyle = bright ? "rgba(224,224,228,0.14)" : "rgba(44,44,47,0.15)";
    ctx.fillRect(x, y, len, 1);
  }

  const tex = new THREE.CanvasTexture(c);
  tex.wrapS = THREE.RepeatWrapping;
  tex.wrapT = THREE.RepeatWrapping;
  tex.repeat.set(1.5, 1.5);
  tex.needsUpdate = true;
  return tex;
}

/**
 * Procedural architectural coordinate grid texture with subtle crosshairs & edge fade.
 */
export function createArchitecturalGridTexture(THREE, opts = {}) {
  const size = opts.size ?? 1024;
  const cells = opts.cells ?? 16;
  const c = document.createElement("canvas");
  c.width = size;
  c.height = size;
  const ctx = c.getContext("2d");

  ctx.clearRect(0, 0, size, size);
  if (opts.bgTint) {
    ctx.fillStyle = opts.bgTint;
    ctx.fillRect(0, 0, size, size);
  }

  const step = size / cells;
  ctx.lineWidth = 1.25;
  for (let i = 0; i <= cells; i++) {
    const pos = Math.round(i * step) + 0.5;
    const isMajor = i % 4 === 0;
    ctx.strokeStyle = isMajor
      ? opts.majorColor ?? "rgba(79, 103, 130, 0.22)"
      : opts.lineColor ?? "rgba(79, 103, 130, 0.10)";
    ctx.beginPath();
    ctx.moveTo(pos, 0);
    ctx.lineTo(pos, size);
    ctx.stroke();

    ctx.beginPath();
    ctx.moveTo(0, pos);
    ctx.lineTo(size, pos);
    ctx.stroke();
  }

  ctx.strokeStyle = opts.crossColor ?? "rgba(34, 48, 63, 0.40)";
  ctx.lineWidth = 1.5;
  for (let gx = 0; gx <= cells; gx += 4) {
    for (let gy = 0; gy <= cells; gy += 4) {
      const px = gx * step;
      const py = gy * step;
      ctx.beginPath();
      ctx.moveTo(px - 6, py);
      ctx.lineTo(px + 6, py);
      ctx.moveTo(px, py - 6);
      ctx.lineTo(px, py + 6);
      ctx.stroke();
    }
  }

  ctx.globalCompositeOperation = "destination-in";
  const mask = ctx.createRadialGradient(
    size * 0.5,
    size * 0.5,
    size * 0.18,
    size * 0.5,
    size * 0.5,
    size * 0.5
  );
  mask.addColorStop(0, "rgba(255,255,255,1)");
  mask.addColorStop(0.75, "rgba(255,255,255,0.88)");
  mask.addColorStop(1, "rgba(255,255,255,0)");
  ctx.fillStyle = mask;
  ctx.fillRect(0, 0, size, size);
  ctx.globalCompositeOperation = "source-over";

  const tex = new THREE.CanvasTexture(c);
  if ("SRGBColorSpace" in THREE) {
    tex.colorSpace = THREE.SRGBColorSpace;
  }
  tex.anisotropy = 4;
  tex.needsUpdate = true;
  return tex;
}

export function createRoundedRectShape(THREE, width, height, radius) {
  const w = width * 0.5;
  const h = height * 0.5;
  const r = Math.min(radius, w * 0.95, h * 0.95);
  const shape = new THREE.Shape();
  shape.moveTo(-w + r, -h);
  shape.lineTo(w - r, -h);
  shape.quadraticCurveTo(w, -h, w, -h + r);
  shape.lineTo(w, h - r);
  shape.quadraticCurveTo(w, h, w - r, h);
  shape.lineTo(-w + r, h);
  shape.quadraticCurveTo(-w, h, -w, h - r);
  shape.lineTo(-w, -h + r);
  shape.quadraticCurveTo(-w, -h, -w + r, -h);
  return shape;
}

export function createCapsuleBarShape(THREE, totalLength, thickness) {
  const r = thickness * 0.5;
  const halfStraight = Math.max(0.001, totalLength * 0.5 - r);
  const shape = new THREE.Shape();
  shape.absarc(-halfStraight, 0, r, Math.PI * 0.5, Math.PI * 1.5, false);
  shape.lineTo(halfStraight, -r);
  shape.absarc(halfStraight, 0, r, -Math.PI * 0.5, Math.PI * 0.5, false);
  shape.lineTo(-halfStraight, r);
  return shape;
}

const TUBEAPI_CREST_PATHS = [
  "M 262.37,55.72 L 262.37,135.96 L 266.19,172.90 L 271.92,193.91 L 280.20,211.10 L 293.57,224.48 L 316.50,237.21 L 354.07,245.49 L 383.36,247.40 L 485.89,246.77 L 447.04,235.30 L 408.20,214.29 L 368.08,216.84 L 348.98,213.65 L 337.51,208.56 L 327.32,198.37 L 323.50,185.00 L 326.05,166.53 L 332.42,149.97 L 298.03,117.49 L 296.12,162.71 L 299.30,186.27 L 304.40,200.92 L 311.40,213.01 L 323.50,225.75 L 336.24,234.03 L 353.43,241.03 L 333.05,235.30 L 317.13,225.11 L 303.76,209.83 L 293.57,186.27 L 289.11,157.61 L 289.75,108.58 Z",
  "M 249.63,55.72 L 221.61,108.58 L 222.25,159.52 L 217.79,186.91 L 208.88,207.92 L 193.59,225.75 L 177.03,235.94 L 159.84,240.40 L 187.22,227.02 L 199.32,214.29 L 208.88,197.09 L 215.24,167.16 L 213.33,117.49 L 178.95,150.61 L 186.59,170.35 L 187.86,187.54 L 185.31,196.46 L 177.67,206.01 L 166.21,212.38 L 150.29,216.20 L 124.18,216.84 L 103.16,214.29 L 64.32,235.30 L 25.47,246.77 L 126.73,247.40 L 162.39,244.86 L 199.96,235.94 L 222.25,221.93 L 238.17,197.73 L 247.08,162.07 L 249.63,121.31 Z",
  "M 485.89,261.41 L 347.06,261.41 L 312.04,269.69 L 296.12,277.33 L 287.84,284.34 L 273.83,307.90 L 266.83,333.37 L 263.64,365.85 L 262.37,455.64 L 290.39,427.62 L 288.48,377.95 L 292.94,333.37 L 304.40,302.17 L 321.59,281.15 L 333.05,273.51 L 334.33,274.79 L 315.22,292.62 L 305.67,309.81 L 300.58,325.09 L 295.48,363.30 L 297.39,420.62 L 333.69,386.87 L 324.78,352.48 L 324.14,331.46 L 328.60,316.18 L 338.15,304.72 L 347.70,298.99 L 365.53,294.53 L 405.65,297.07 L 435.58,277.97 L 464.88,266.51 Z",
  "M 25.47,261.41 L 71.96,276.06 L 93.61,287.52 L 105.71,297.07 L 123.54,294.53 L 150.29,295.16 L 162.39,298.35 L 176.40,307.26 L 184.04,318.73 L 187.22,330.19 L 186.59,353.75 L 177.67,386.87 L 213.97,420.62 L 215.88,360.12 L 208.88,318.09 L 193.59,287.52 L 167.48,269.69 L 180.22,274.15 L 192.96,283.70 L 211.42,310.45 L 220.34,342.29 L 222.89,370.31 L 220.98,426.99 L 249.00,455.64 L 248.36,377.95 L 245.17,336.56 L 236.90,305.99 L 221.61,282.43 L 198.05,269.05 L 164.30,261.41 Z",
];

export function createTubeAPICrestShapes(THREE, targetSpan = 3.2) {
  const scale = targetSpan / 460;
  const cx = 256;
  const cy = 256;

  return TUBEAPI_CREST_PATHS.map((d) => {
    const shape = new THREE.Shape();
    const pairs = d.match(/-?\d+(\.\d+)?,-?\d+(\.\d+)?/g) || [];
    for (let i = 0; i < pairs.length; i++) {
      const [xs, ys] = pairs[i].split(",");
      const x = (parseFloat(xs) - cx) * scale;
      const y = -(parseFloat(ys) - cy) * scale;
      if (i === 0) shape.moveTo(x, y);
      else shape.lineTo(x, y);
    }
    shape.closePath();
    return shape;
  });
}

export function createBeveledSlab(THREE, cfg) {
  const shape = createRoundedRectShape(THREE, cfg.width, cfg.depth, cfg.radius);
  const bevelSize = cfg.bevelSize ?? 0.04;
  const bevelThickness = cfg.bevelThickness ?? 0.035;
  const geo = new THREE.ExtrudeGeometry(shape, {
    depth: Math.max(0.01, cfg.thickness - bevelThickness * 2),
    bevelEnabled: true,
    bevelSegments: 4,
    steps: 1,
    bevelSize,
    bevelThickness,
    curveSegments: 16,
  });
  geo.center();
  if (cfg.horizontal !== false) {
    geo.rotateX(-Math.PI * 0.5);
  }

  const group = new THREE.Group();
  const mesh = new THREE.Mesh(geo, cfg.material);
  group.add(mesh);

  let edges = null;
  if (cfg.edgeColor !== undefined) {
    const edgeGeo = new THREE.EdgesGeometry(geo, 22);
    const edgeMat = new THREE.LineBasicMaterial({
      color: cfg.edgeColor,
      transparent: true,
      opacity: cfg.edgeOpacity ?? 0.58,
    });
    edges = new THREE.LineSegments(edgeGeo, edgeMat);
    group.add(edges);
  }

  return { group, mesh, edges, geometry: geo };
}

export function applyCameraKeyframes(THREE, camera, keyframes, t) {
  if (!keyframes || keyframes.length === 0) return;
  if (keyframes.length === 1 || t <= keyframes[0].t) {
    const kf = keyframes[0];
    camera.position.set(kf.pos[0], kf.pos[1], kf.pos[2]);
    if (kf.fov && Math.abs(camera.fov - kf.fov) > 0.01) {
      camera.fov = kf.fov;
      camera.updateProjectionMatrix();
    }
    camera.lookAt(kf.target[0], kf.target[1], kf.target[2]);
    if (kf.roll) camera.rotation.z += kf.roll;
    return;
  }
  const last = keyframes[keyframes.length - 1];
  if (t >= last.t) {
    camera.position.set(last.pos[0], last.pos[1], last.pos[2]);
    if (last.fov && Math.abs(camera.fov - last.fov) > 0.01) {
      camera.fov = last.fov;
      camera.updateProjectionMatrix();
    }
    camera.lookAt(last.target[0], last.target[1], last.target[2]);
    if (last.roll) camera.rotation.z += last.roll;
    return;
  }

  let idx = 0;
  for (let i = 0; i < keyframes.length - 1; i++) {
    if (t >= keyframes[i].t && t <= keyframes[i + 1].t) {
      idx = i;
      break;
    }
  }

  const k0 = keyframes[Math.max(0, idx - 1)];
  const k1 = keyframes[idx];
  const k2 = keyframes[idx + 1];
  const k3 = keyframes[Math.min(keyframes.length - 1, idx + 2)];

  const span = Math.max(1e-6, k2.t - k1.t);
  const rawU = clamp01((t - k1.t) / span);
  const u = smootherstep(0, 1, rawU);

  function catmull(p0, p1, p2, p3, s) {
    const s2 = s * s;
    const s3 = s2 * s;
    return (
      0.5 *
      (2 * p1 +
        (-p0 + p2) * s +
        (2 * p0 - 5 * p1 + 4 * p2 - p3) * s2 +
        (-p0 + 3 * p1 - 3 * p2 + p3) * s3)
    );
  }

  const px = catmull(k0.pos[0], k1.pos[0], k2.pos[0], k3.pos[0], u);
  const py = catmull(k0.pos[1], k1.pos[1], k2.pos[1], k3.pos[1], u);
  const pz = catmull(k0.pos[2], k1.pos[2], k2.pos[2], k3.pos[2], u);

  const tx = lerp(k1.target[0], k2.target[0], u);
  const ty = lerp(k1.target[1], k2.target[1], u);
  const tz = lerp(k1.target[2], k2.target[2], u);

  camera.position.set(px, py, pz);
  const fov1 = k1.fov ?? camera.fov;
  const fov2 = k2.fov ?? fov1;
  const nextFov = lerp(fov1, fov2, u);
  if (Math.abs(camera.fov - nextFov) > 0.01) {
    camera.fov = nextFov;
    camera.updateProjectionMatrix();
  }
  camera.lookAt(tx, ty, tz);

  const roll1 = k1.roll ?? 0;
  const roll2 = k2.roll ?? 0;
  const roll = lerp(roll1, roll2, u);
  if (Math.abs(roll) > 1e-5) {
    camera.rotation.z += roll;
  }
}

export function setEnvironmentSweep(scene, yawRad, pitchRad = 0) {
  if (scene.environmentRotation) {
    scene.environmentRotation.set(pitchRad, yawRad, 0);
  }
}

export function disposeStudioScene(scene, renderer, extras = []) {
  const textures = new Set();
  scene.traverse((obj) => {
    if (obj.geometry && typeof obj.geometry.dispose === "function") {
      obj.geometry.dispose();
    }
    const mats = Array.isArray(obj.material) ? obj.material : obj.material ? [obj.material] : [];
    for (const mat of mats) {
      for (const key of Object.keys(mat)) {
        const val = mat[key];
        if (val && val.isTexture) {
          textures.add(val);
        }
      }
      if (typeof mat.dispose === "function") {
        mat.dispose();
      }
    }
  });
  for (const tex of textures) {
    if (typeof tex.dispose === "function") {
      tex.dispose();
    }
  }
  for (const item of extras) {
    if (item && typeof item.dispose === "function") {
      item.dispose();
    }
  }
  if (renderer && typeof renderer.dispose === "function") {
    renderer.dispose();
  }
}
