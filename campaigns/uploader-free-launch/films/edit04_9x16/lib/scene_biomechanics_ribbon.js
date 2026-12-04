/**
 * scene_biomechanics_ribbon.js
 * Module 1 — Dual-Mode 3D WebGL Biomechanics & Anti-Bot Physics Stage.
 *
 * Aesthetic: TubeAPI Look B Light (`theme: 'light'` default) — gallery white `#FCFCFC`
 * seamless composition, matte porcelain `#F4F4F5` plinths, frosted crystal glass `#EEF2F6`,
 * satin brushed slate-blue aluminum (`#22303F` / `#4F6782` / `#7A94B0`), clinical emerald
 * `#2F8A55` verified lock-on, editorial crimson `#C53B3B` robotic threats, warm architectural
 * ochre `#B87D14` WindMouse heuristic. Supports `theme: 'dark'` (TubeAPI Look A Dark).
 *
 * Modes:
 *  - 'shatter_vs_flow': Rigid editorial-crimson linear robot beam (t_peak=0.000) slams into a
 *    3D frosted-crystal & slate-aluminum firewall prism -> fractures deterministically into
 *    36 tumbling shards while camera dives cleanly through the fracture into a smooth
 *    Plamondon Sigma-Lognormal ribbon.
 *  - 'sigma_lognormal_ribbon': Real Plamondon Sigma-Lognormal volumetric velocity-elevated
 *    3D ribbon (y = v(t)) with slate-blue kinematic color mapping + clinical emerald lock-on
 *    + 8-12 Hz physiological micro-tremor, 72 instanced orbiting metallic beads, porcelain
 *    coordinate plane, optional ISO 9241-9 8-target Fitts Ring, and optional `compareThree: true`
 *    race (Linear Robot vs WindMouse vs Sigma-Lognormal).
 *
 * 100% deterministic: zero Math.random(), Date.now(), performance.now(), or rAF loops.
 */

import {
  getThemeTokens,
  mulberry32,
  seededRange,
  clamp,
  clamp01,
  lerp,
  smoothstep,
  easeOutCubic,
  easeOutExpo,
  createStudioRenderer,
  createStudioEnvironment,
  addStudioLighting,
  createRadialGlowTexture,
  createHaloSpriteMaterial,
  createContactShadowTexture,
  createBrushedMetalTexture,
  createArchitecturalGridTexture,
  createBeveledSlab,
  applyCameraKeyframes,
  setEnvironmentSweep,
  disposeStudioScene,
} from "./_three_studio.js";

/**
 * Evaluate Plamondon Sigma-Lognormal kinematic trajectory deterministically.
 * Combines primary ballistic lognormal stroke + corrective terminal micro-stroke
 * + 8-12 Hz physiological hand micro-tremor.
 *
 * @param {number} [samples=320]
 * @param {{ seed?: number, tremorAmp?: number }} [opts]
 */
export function computeSigmaLognormalProfile(samples = 320, opts = {}) {
  const rng = mulberry32(opts.seed ?? 92419);
  const tremorPhase1 = rng() * Math.PI * 2;
  const tremorPhase2 = rng() * Math.PI * 2;
  const tremorAmp = opts.tremorAmp ?? 0.024;

  const strokes = [
    { D: 0.91, mu: -0.42, sigma: 0.36, t0: -0.02 },
    { D: 0.14, mu: -1.18, sigma: 0.27, t0: 0.54 },
  ];

  function lognormalVel(u, s) {
    const dt = u - s.t0;
    if (dt <= 1e-4) return 0;
    const z = (Math.log(dt) - s.mu) / s.sigma;
    return (s.D / (s.sigma * Math.sqrt(2 * Math.PI) * dt)) * Math.exp(-0.5 * z * z);
  }

  const rawV = new Float32Array(samples + 1);
  const rawS = new Float32Array(samples + 1);
  let maxV = 1e-5;
  let totalS = 0;

  for (let i = 0; i <= samples; i++) {
    const u = i / samples;
    const v = lognormalVel(u, strokes[0]) + lognormalVel(u, strokes[1]);
    rawV[i] = v;
    if (v > maxV) maxV = v;
    if (i > 0) {
      totalS += 0.5 * (rawV[i - 1] + rawV[i]) * (1 / samples);
    }
    rawS[i] = totalS;
  }

  const invS = totalS > 1e-6 ? 1 / totalS : 1;
  const points = [];
  for (let i = 0; i <= samples; i++) {
    const u = i / samples;
    const progress = clamp01(rawS[i] * invS);
    const vNorm = clamp01(rawV[i] / maxV);
    const arcBow = Math.sin(progress * Math.PI) * 0.85;
    const tremorEnv =
      Math.sin(clamp01(u) * Math.PI) * (0.35 + 0.65 * smoothstep(0.48, 0.92, u));
    const tremor =
      tremorAmp *
      tremorEnv *
      (Math.sin(u * Math.PI * 2 * 9.4 + tremorPhase1) * 0.65 +
        Math.sin(u * Math.PI * 2 * 11.6 + tremorPhase2) * 0.35);

    points.push({ u, progress, vNorm, arcBow, tremor });
  }
  return points;
}

/**
 * Deterministically simulate a noisy heuristic WindMouse trajectory for 3-way race comparison.
 * Advances monotonically along X (no backtracking knots) while exhibiting erratic zig-zag
 * lateral drift and spiky velocity jitter typical of heuristic bot scripts.
 */
function computeWindMouseProfile(samples, seed = 41207) {
  const rng = mulberry32(seed);
  const pts = [];
  let z = 0;
  let vz = 0;
  let wz = 0;

  // Generate noisy non-uniform step increments that sum cleanly to 1.0 (strictly monotonic)
  const rawSteps = new Float32Array(samples);
  let stepSum = 0;
  for (let i = 0; i < samples; i++) {
    const u = i / samples;
    const burst = 0.45 + 1.15 * Math.abs(Math.sin(i * 0.29 + rng() * 0.65));
    const taper = 1 - 0.35 * smoothstep(0.84, 1.0, u);
    const s = Math.max(0.18, burst * taper);
    rawSteps[i] = s;
    stepSum += s;
  }

  let x = 0;
  pts.push({ u: 0, progress: 0, lateral: 0, vNorm: 0.08 });

  for (let i = 1; i <= samples; i++) {
    const u = i / samples;
    const dx = rawSteps[i - 1] / stepSum;
    x = clamp01(x + dx);

    // Heuristic wind drift + spring return to z=0 near target
    const envelope = Math.sin(u * Math.PI);
    const windImpulse = (rng() * 2 - 1) * 0.14 * envelope;
    wz = wz * 0.72 + windImpulse;
    vz = vz * 0.78 + wz - z * 0.11;
    z = clamp(z + vz, -0.52, 0.52);

    // Snap cleanly onto target origin/end
    const endSnap = smoothstep(0.86, 1.0, u);
    const lat = z * (1 - endSnap);

    // Jagged erratic velocity spikes (characteristic of non-biomechanical WindMouse steps)
    const speedSpike =
      clamp01(
        (dx * samples) * 0.52 +
          0.32 * Math.abs(Math.sin(u * Math.PI * 11.5 + rng() * 0.4)) +
          0.16 * Math.abs(Math.cos(u * Math.PI * 23.0))
      ) * (0.2 + 0.8 * Math.sin(clamp(u, 0.01, 0.99) * Math.PI));

    pts.push({
      u,
      progress: x,
      lateral: lat * 1.15,
      vNorm: u > 0.985 ? 0.05 : clamp01(speedSpike),
    });
  }
  return pts;
}

/**
 * TubeAPI Slate-Blue -> Clinical Emerald kinematic ramp (zero neon/cyan/purple).
 */
function sampleSigmaColor(THREE, tokens, u, vNorm) {
  const cLaunch = new THREE.Color(tokens.isLight ? tokens.slateDarkest : tokens.slateInk);
  const cPeak = new THREE.Color(tokens.isLight ? tokens.slateInk : tokens.slateMain);
  const cBrake = new THREE.Color(tokens.isLight ? tokens.slateMain : tokens.slateLight);
  const cLock = new THREE.Color(tokens.ok);

  const out = new THREE.Color();
  if (u < 0.36) {
    out.lerpColors(cLaunch, cPeak, smoothstep(0.04, 0.36, u));
  } else if (u < 0.72) {
    out.lerpColors(cPeak, cBrake, smoothstep(0.42, 0.72, u));
  } else {
    out.lerpColors(cBrake, cLock, smoothstep(0.74, 0.94, u));
  }
  if (tokens.isLight) {
    out.offsetHSL(0, 0.03 * vNorm, 0.04 * vNorm);
  } else {
    out.offsetHSL(0, 0.04 * vNorm, 0.08 * vNorm);
  }
  return out;
}

/**
 * Build a dynamically-revealable satin volumetric 3D ribbon tube + architectural velocity curtain.
 */
function createVelocityRibbon(THREE, tokens, worldPoints, colors, radius, radialSegments = 14) {
  const curve = new THREE.CatmullRomCurve3(worldPoints, false, "centripetal", 0.5);
  const tubularSegments = Math.max(128, worldPoints.length - 1);
  const tubeGeo = new THREE.TubeGeometry(curve, tubularSegments, radius, radialSegments, false);

  const posAttr = tubeGeo.attributes.position;
  const vertCount = posAttr.count;
  const vColors = new Float32Array(vertCount * 3);
  const ringVerts = radialSegments + 1;

  for (let i = 0; i <= tubularSegments; i++) {
    const frac = i / tubularSegments;
    const cIdx = Math.min(colors.length - 1, Math.floor(frac * (colors.length - 1)));
    const col = colors[cIdx];
    for (let j = 0; j < ringVerts; j++) {
      const vi = i * ringVerts + j;
      if (vi < vertCount) {
        vColors[vi * 3] = col.r;
        vColors[vi * 3 + 1] = col.g;
        vColors[vi * 3 + 2] = col.b;
      }
    }
  }
  tubeGeo.setAttribute("color", new THREE.BufferAttribute(vColors, 3));

  const tubeMat = new THREE.MeshPhysicalMaterial({
    vertexColors: true,
    roughness: tokens.isLight ? 0.32 : 0.28,
    metalness: tokens.isLight ? 0.42 : 0.36,
    clearcoat: 0.95,
    clearcoatRoughness: 0.18,
    envMapIntensity: tokens.isLight ? 1.15 : 1.25,
  });

  const tubeMesh = new THREE.Mesh(tubeGeo, tubeMat);
  const totalIndices = tubeGeo.index ? tubeGeo.index.count : vertCount;
  const indicesPerSegment = totalIndices / tubularSegments;

  // Translucent architectural velocity-elevation curtain dropping cleanly to the floor plate
  const curtainSegs = tubularSegments;
  const curtainPos = new Float32Array((curtainSegs + 1) * 2 * 3);
  const curtainCol = new Float32Array((curtainSegs + 1) * 2 * 3);
  const curtainIdx = [];
  for (let i = 0; i <= curtainSegs; i++) {
    const frac = i / curtainSegs;
    const p = curve.getPoint(frac);
    const cIdx = Math.min(colors.length - 1, Math.floor(frac * (colors.length - 1)));
    const col = colors[cIdx];

    const topI = i * 2;
    curtainPos[topI * 3] = p.x;
    curtainPos[topI * 3 + 1] = p.y;
    curtainPos[topI * 3 + 2] = p.z;
    curtainCol[topI * 3] = col.r;
    curtainCol[topI * 3 + 1] = col.g;
    curtainCol[topI * 3 + 2] = col.b;

    const botI = i * 2 + 1;
    curtainPos[botI * 3] = p.x;
    curtainPos[botI * 3 + 1] = 0.025;
    curtainPos[botI * 3 + 2] = p.z;
    if (tokens.isLight) {
      // Fade cleanly into frosted slate-tint near floor on white backdrop
      curtainCol[botI * 3] = lerp(col.r, 0.94, 0.58);
      curtainCol[botI * 3 + 1] = lerp(col.g, 0.95, 0.58);
      curtainCol[botI * 3 + 2] = lerp(col.b, 0.97, 0.58);
    } else {
      curtainCol[botI * 3] = col.r * 0.22;
      curtainCol[botI * 3 + 1] = col.g * 0.22;
      curtainCol[botI * 3 + 2] = col.b * 0.22;
    }

    if (i < curtainSegs) {
      const a = topI;
      const b = botI;
      const c = topI + 2;
      const d = botI + 2;
      curtainIdx.push(a, b, c, b, d, c);
    }
  }
  const curtainGeo = new THREE.BufferGeometry();
  curtainGeo.setAttribute("position", new THREE.BufferAttribute(curtainPos, 3));
  curtainGeo.setAttribute("color", new THREE.BufferAttribute(curtainCol, 3));
  curtainGeo.setIndex(curtainIdx);
  const curtainMat = new THREE.MeshBasicMaterial({
    vertexColors: true,
    transparent: true,
    opacity: tokens.curtainOpacity,
    side: THREE.DoubleSide,
    depthWrite: false,
    blending: tokens.isLight ? THREE.NormalBlending : THREE.AdditiveBlending,
  });
  const curtainMesh = new THREE.Mesh(curtainGeo, curtainMat);

  // Crisp etched 2D cursor projection trace along floor plate
  const groundPts = [];
  for (let i = 0; i <= curtainSegs; i++) {
    const p = curve.getPoint(i / curtainSegs);
    groundPts.push(new THREE.Vector3(p.x, 0.032, p.z));
  }
  const groundGeo = new THREE.BufferGeometry().setFromPoints(groundPts);
  const groundCol = new Float32Array((curtainSegs + 1) * 3);
  for (let i = 0; i <= curtainSegs; i++) {
    const cIdx = Math.min(colors.length - 1, Math.floor((i / curtainSegs) * (colors.length - 1)));
    const col = colors[cIdx];
    groundCol[i * 3] = col.r;
    groundCol[i * 3 + 1] = col.g;
    groundCol[i * 3 + 2] = col.b;
  }
  groundGeo.setAttribute("color", new THREE.BufferAttribute(groundCol, 3));
  const groundLine = new THREE.Line(
    groundGeo,
    new THREE.LineBasicMaterial({
      vertexColors: true,
      transparent: true,
      opacity: tokens.isLight ? 0.78 : 0.72,
    })
  );

  const group = new THREE.Group();
  group.add(curtainMesh);
  group.add(groundLine);
  group.add(tubeMesh);

  function setReveal(fraction) {
    const f = clamp01(fraction);
    const segs = Math.floor(f * tubularSegments);
    tubeGeo.setDrawRange(0, Math.floor(segs * indicesPerSegment));
    curtainGeo.setDrawRange(0, segs * 6);
    groundGeo.setDrawRange(0, segs + 1);
    group.visible = f > 0.002;
  }

  return { group, curve, setReveal, tubeMat, curtainMat };
}

/**
 * Precision machined target pedestal (Dieter Rams porcelain + satin slate aluminum).
 */
function createTargetPedestal(THREE, tokens, brushedTex, radius = 0.42, accentHex = 0x4f6782) {
  const group = new THREE.Group();

  const baseMat = new THREE.MeshStandardMaterial({
    color: tokens.isLight ? tokens.porcelainBright : tokens.chassisMid,
    metalness: tokens.isLight ? 0.14 : 0.78,
    roughness: tokens.isLight ? 0.48 : 0.42,
    bumpMap: brushedTex,
    bumpScale: 0.005,
    envMapIntensity: 0.95,
  });
  const base = new THREE.Mesh(
    new THREE.CylinderGeometry(radius, radius * 1.12, 0.14, 36),
    baseMat
  );
  base.position.y = 0.07;
  group.add(base);

  const bezelMat = new THREE.MeshStandardMaterial({
    color: tokens.isLight ? tokens.slateMain : tokens.slateInk,
    metalness: 0.68,
    roughness: 0.38,
    bumpMap: brushedTex,
    bumpScale: 0.006,
    envMapIntensity: 1.1,
  });
  const bezel = new THREE.Mesh(
    new THREE.CylinderGeometry(radius * 0.92, radius * 0.96, 0.055, 36),
    bezelMat
  );
  bezel.position.y = 0.16;
  group.add(bezel);

  const glassCapMat = new THREE.MeshPhysicalMaterial({
    color: tokens.glassColor,
    roughness: 0.24,
    metalness: 0.06,
    transparent: true,
    opacity: tokens.isLight ? 0.78 : 0.56,
    clearcoat: 1.0,
    clearcoatRoughness: 0.14,
    envMapIntensity: 1.25,
  });
  const cap = new THREE.Mesh(
    new THREE.CylinderGeometry(radius * 0.78, radius * 0.82, 0.04, 36),
    glassCapMat
  );
  cap.position.y = 0.195;
  group.add(cap);

  const ringMat = new THREE.MeshStandardMaterial({
    color: accentHex,
    metalness: 0.42,
    roughness: 0.32,
    transparent: true,
    opacity: 0.92,
  });
  const outerRing = new THREE.Mesh(
    new THREE.TorusGeometry(radius * 0.86, 0.022, 12, 48),
    ringMat
  );
  outerRing.rotation.x = Math.PI * 0.5;
  outerRing.position.y = 0.215;
  group.add(outerRing);

  const innerRingMat = new THREE.MeshBasicMaterial({
    color: accentHex,
    transparent: true,
    opacity: 0.55,
  });
  const innerRing = new THREE.Mesh(
    new THREE.TorusGeometry(radius * 0.44, 0.015, 10, 36),
    innerRingMat
  );
  innerRing.rotation.x = Math.PI * 0.5;
  innerRing.position.y = 0.218;
  group.add(innerRing);

  const coreDotMat = new THREE.MeshStandardMaterial({
    color: accentHex,
    metalness: 0.3,
    roughness: 0.3,
    transparent: true,
    opacity: 0.96,
  });
  const coreDot = new THREE.Mesh(
    new THREE.CylinderGeometry(0.06, 0.06, 0.03, 24),
    coreDotMat
  );
  coreDot.position.y = 0.216;
  group.add(coreDot);

  return { group, ringMat, innerRingMat, coreDotMat, outerRing, innerRing };
}

/**
 * Factory for Module 1: `scene_biomechanics_ribbon.js`
 *
 * @param {typeof import('three')} THREE
 * @param {HTMLCanvasElement} canvas
 * @param {number} width
 * @param {number} height
 * @param {{
 *   theme?: 'light' | 'dark',
 *   mode?: 'shatter_vs_flow' | 'sigma_lognormal_ribbon',
 *   duration?: number,
 *   shatterAt?: number,
 *   compareThree?: boolean,
 *   fittsRing?: boolean,
 *   seed?: number,
 *   cameraOffset?: [number, number, number],
 *   exposure?: number
 * }} [options]
 * @returns {{ renderAt: (t: number) => void, dispose: () => void }}
 */
export function createScene(THREE, canvas, width, height, options = {}) {
  const theme = options.theme ?? "light";
  const tokens = getThemeTokens(theme);
  const mode = options.mode ?? "sigma_lognormal_ribbon";
  const duration = Math.max(0.5, options.duration ?? 4.5);
  const shatterAt = options.shatterAt ?? Math.min(duration * 0.36, 1.55);
  const compareThree = options.compareThree ?? false;
  const fittsRing = options.fittsRing ?? !compareThree;
  const seed = options.seed ?? 13371;
  const camOffset = options.cameraOffset ?? [0, 0, 0];

  const renderer = createStudioRenderer(THREE, canvas, width, height, {
    exposure: options.exposure ?? tokens.exposure,
  });
  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(38, width / height, 0.1, 140);

  const studioEnv = createStudioEnvironment(THREE, renderer, { theme });
  scene.environment = studioEnv.texture;
  if ("environmentIntensity" in scene) {
    scene.environmentIntensity = tokens.envIntensity;
  }
  addStudioLighting(THREE, scene, { theme });

  const brushedTex = createBrushedMetalTexture(THREE, seed + 11);
  const gridTex = createArchitecturalGridTexture(THREE, {
    cells: 16,
    majorColor: tokens.gridMajorRgba,
    lineColor: tokens.gridMinorRgba,
    crossColor: tokens.gridCrossRgba,
  });
  const contactTex = createContactShadowTexture(THREE, 256, tokens.isLight);

  const haloOkTex = createRadialGlowTexture(
    THREE,
    tokens.haloOkCore,
    tokens.haloOkMid,
    "rgba(47, 138, 85, 0)"
  );
  const haloCrimsonTex = createRadialGlowTexture(
    THREE,
    tokens.haloCrimsonCore,
    tokens.haloCrimsonMid,
    "rgba(197, 59, 59, 0)"
  );
  const haloWarnTex = createRadialGlowTexture(
    THREE,
    tokens.haloWarnCore,
    tokens.haloWarnMid,
    "rgba(184, 125, 20, 0)"
  );

  // Architectural Matte Porcelain (light) or Obsidian (dark) Coordinate Floor Plane
  const floorGroup = new THREE.Group();
  const floorSlab = createBeveledSlab(THREE, {
    width: 11.4,
    depth: 7.4,
    thickness: 0.18,
    radius: 0.42,
    bevelSize: 0.042,
    bevelThickness: 0.036,
    material: new THREE.MeshStandardMaterial({
      color: tokens.porcelain,
      metalness: tokens.isLight ? 0.06 : 0.72,
      roughness: tokens.isLight ? 0.56 : 0.44,
      bumpMap: brushedTex,
      bumpScale: tokens.isLight ? 0.0025 : 0.006,
      envMapIntensity: tokens.isLight ? 0.65 : 0.9,
    }),
    edgeColor: tokens.isLight ? tokens.slatePale : tokens.slateInk,
    edgeOpacity: tokens.isLight ? 0.85 : 0.55,
  });
  floorSlab.group.position.y = -0.09;
  floorGroup.add(floorSlab.group);

  const gridPlane = new THREE.Mesh(
    new THREE.PlaneGeometry(11.0, 7.0),
    new THREE.MeshBasicMaterial({
      map: gridTex,
      transparent: true,
      opacity: tokens.isLight ? 0.95 : 0.9,
      depthWrite: false,
    })
  );
  gridPlane.rotation.x = -Math.PI * 0.5;
  gridPlane.position.y = 0.012;
  floorGroup.add(gridPlane);

  const contactShadow = new THREE.Mesh(
    new THREE.PlaneGeometry(14.5, 10.5),
    new THREE.MeshBasicMaterial({
      map: contactTex,
      transparent: true,
      opacity: tokens.isLight ? 0.88 : 0.78,
      depthWrite: false,
    })
  );
  contactShadow.rotation.x = -Math.PI * 0.5;
  contactShadow.position.y = -0.23;
  floorGroup.add(contactShadow);
  scene.add(floorGroup);

  let modeRender = () => {};

  if (mode === "shatter_vs_flow") {
    // =========================================================================
    // MODE A: Rigid Editorial-Crimson Linear Robot Beam -> 36-Shard Crystal & Slate
    //         Firewall Fracture -> Camera Dive Into Smooth Sigma-Lognormal Flow
    // =========================================================================
    const rng = mulberry32(seed + 77);

    // 1. Machined Robot Emitter Turret on Left (-4.65, 1.35, 0)
    const emitterGroup = new THREE.Group();
    emitterGroup.position.set(-4.65, 1.35, 0);
    const emitterBody = new THREE.Mesh(
      new THREE.CylinderGeometry(0.28, 0.36, 0.85, 8),
      new THREE.MeshStandardMaterial({
        color: tokens.slateDarkest,
        metalness: 0.72,
        roughness: 0.38,
        bumpMap: brushedTex,
        bumpScale: 0.008,
      })
    );
    emitterBody.rotation.z = -Math.PI * 0.5;
    emitterGroup.add(emitterBody);

    const emitterRing = new THREE.Mesh(
      new THREE.TorusGeometry(0.32, 0.032, 10, 24),
      new THREE.MeshStandardMaterial({
        color: tokens.crimson,
        metalness: 0.35,
        roughness: 0.32,
      })
    );
    emitterRing.rotation.y = Math.PI * 0.5;
    emitterRing.position.x = 0.44;
    emitterGroup.add(emitterRing);

    const emitterGlow = new THREE.Sprite(
      createHaloSpriteMaterial(THREE, haloCrimsonTex, tokens.isLight, 0.8)
    );
    emitterGlow.position.set(0.46, 0, 0);
    emitterGlow.scale.set(1.3, 1.3, 1);
    emitterGroup.add(emitterGlow);
    scene.add(emitterGroup);

    // 2. Rigid Linear Robotic Wireframe Beam (dead-straight, t_peak=0.000)
    const beamGroup = new THREE.Group();
    const beamStart = -4.2;
    const beamImpactX = -0.18;
    const beamFullLen = beamImpactX - beamStart;

    const beamCoreMat = new THREE.MeshStandardMaterial({
      color: tokens.crimson,
      roughness: 0.3,
      metalness: 0.2,
      transparent: true,
      opacity: 0.96,
    });
    const beamCore = new THREE.Mesh(new THREE.BoxGeometry(1, 0.095, 0.095), beamCoreMat);
    beamGroup.add(beamCore);

    const beamWireGeo = new THREE.EdgesGeometry(new THREE.BoxGeometry(1, 0.3, 0.3));
    const beamWireMat = new THREE.LineBasicMaterial({
      color: tokens.crimson,
      transparent: true,
      opacity: 0.88,
    });
    beamGroup.add(new THREE.LineSegments(beamWireGeo, beamWireMat));

    const tickMat = new THREE.MeshBasicMaterial({
      color: tokens.crimson,
      transparent: true,
      opacity: 0.78,
    });
    for (let i = 0; i < 12; i++) {
      const tick = new THREE.Mesh(new THREE.BoxGeometry(0.026, 0.4, 0.4), tickMat);
      tick.position.x = (i / 11 - 0.5) * 0.92;
      beamGroup.add(tick);
    }
    beamGroup.position.set(beamStart, 1.35, 0);
    scene.add(beamGroup);

    // 3. 3D Frosted Crystal & Satin Slate Firewall Prism (EXACTLY 36 Voronoi-style shards)
    const firewallGroup = new THREE.Group();
    firewallGroup.position.set(0, 1.45, 0);
    scene.add(firewallGroup);

    const frameRingMat = new THREE.MeshStandardMaterial({
      color: tokens.isLight ? tokens.slateDarkest : tokens.chassisMid,
      metalness: 0.72,
      roughness: 0.38,
      envMapIntensity: 1.05,
    });
    const hexFrame = new THREE.Mesh(new THREE.TorusGeometry(2.15, 0.072, 8, 6), frameRingMat);
    hexFrame.rotation.y = Math.PI * 0.5;
    firewallGroup.add(hexFrame);

    const hexGlowMat = new THREE.LineBasicMaterial({
      color: tokens.crimson,
      transparent: true,
      opacity: 0.78,
    });
    const hexGlowEdges = new THREE.LineSegments(
      new THREE.EdgesGeometry(new THREE.TorusGeometry(2.15, 0.072, 8, 6), 15),
      hexGlowMat
    );
    hexGlowEdges.rotation.y = Math.PI * 0.5;
    firewallGroup.add(hexGlowEdges);

    const shardGlassMat = new THREE.MeshPhysicalMaterial({
      color: tokens.isLight ? 0xe5edf5 : 0x261522,
      roughness: 0.24,
      metalness: 0.14,
      transparent: true,
      opacity: tokens.isLight ? 0.78 : 0.68,
      clearcoat: 1.0,
      clearcoatRoughness: 0.14,
      envMapIntensity: 1.35,
    });
    const shardSlateMat = new THREE.MeshStandardMaterial({
      color: tokens.isLight ? tokens.slateInk : 0x1e2634,
      roughness: 0.4,
      metalness: 0.68,
      bumpMap: brushedTex,
      bumpScale: 0.008,
      envMapIntensity: 1.1,
    });
    const shardCrimsonMat = new THREE.MeshStandardMaterial({
      color: tokens.crimson,
      roughness: 0.38,
      metalness: 0.36,
      envMapIntensity: 0.95,
    });

    const shards = [];
    const cols = 6;
    const rows = 6;
    const wallW = 2.65;
    const wallH = 2.45;
    const cellW = wallW / cols;
    const cellH = wallH / rows;

    const gridPts = [];
    for (let r = 0; r <= rows; r++) {
      gridPts[r] = [];
      for (let c = 0; c <= cols; c++) {
        const isEdge = r === 0 || r === rows || c === 0 || c === cols;
        const jz = isEdge ? 0 : seededRange(rng, -cellW * 0.28, cellW * 0.28);
        const jy = isEdge ? 0 : seededRange(rng, -cellH * 0.28, cellH * 0.28);
        gridPts[r][c] = {
          z: (c - cols * 0.5) * cellW + jz,
          y: (r - rows * 0.5) * cellH + jy,
        };
      }
    }

    for (let r = 0; r < rows; r++) {
      for (let c = 0; c < cols; c++) {
        const idx = r * cols + c;
        const p00 = gridPts[r][c];
        const p10 = gridPts[r][c + 1];
        const p11 = gridPts[r + 1][c + 1];
        const p01 = gridPts[r + 1][c];

        const cz = (p00.z + p10.z + p11.z + p01.z) * 0.25;
        const cy = (p00.y + p10.y + p11.y + p01.y) * 0.25;

        const shape = new THREE.Shape();
        shape.moveTo(p00.z - cz, p00.y - cy);
        shape.lineTo(p10.z - cz, p10.y - cy);
        shape.lineTo(p11.z - cz, p11.y - cy);
        shape.lineTo(p01.z - cz, p01.y - cy);
        shape.closePath();

        const depth = seededRange(rng, 0.22, 0.36);
        const geo = new THREE.ExtrudeGeometry(shape, {
          depth,
          bevelEnabled: true,
          bevelSegments: 2,
          steps: 1,
          bevelSize: 0.018,
          bevelThickness: 0.022,
        });
        geo.center();
        geo.rotateY(Math.PI * 0.5);

        const isCenterHit = Math.hypot(cy, cz) < 0.65;
        const isSlate = (idx + r) % 3 === 0;
        const shardMat = isCenterHit
          ? shardCrimsonMat
          : isSlate
            ? shardSlateMat
            : shardGlassMat;

        const shardGroup = new THREE.Group();
        shardGroup.add(new THREE.Mesh(geo, shardMat));

        const edgeMat = new THREE.LineBasicMaterial({
          color: isCenterHit ? tokens.crimson : tokens.isLight ? tokens.slateDarkest : tokens.crimsonSoft,
          transparent: true,
          opacity: isCenterHit ? 0.92 : 0.68,
        });
        shardGroup.add(new THREE.LineSegments(new THREE.EdgesGeometry(geo, 16), edgeMat));

        const basePos = new THREE.Vector3(seededRange(rng, -0.025, 0.025), cy, cz);
        shardGroup.position.copy(basePos);
        firewallGroup.add(shardGroup);

        const radialLen = Math.max(0.15, Math.hypot(cy, cz));
        const blastSpeed = seededRange(rng, 2.2, 4.8) * (1.25 - clamp01(radialLen / 2.2) * 0.45);
        const vx = seededRange(rng, 1.4, 4.4);
        const vy = (cy / radialLen) * blastSpeed * 0.72 + seededRange(rng, 0.5, 2.1);
        const vz = (cz / radialLen) * blastSpeed * 0.95 + seededRange(rng, -0.6, 0.6);

        shards.push({
          group: shardGroup,
          edgeMat,
          basePos,
          vel: new THREE.Vector3(vx, vy, vz),
          rotVel: new THREE.Vector3(
            seededRange(rng, -4.6, 4.6),
            seededRange(rng, -5.2, 5.2),
            seededRange(rng, -4.6, 4.6)
          ),
          delay: clamp01(radialLen / 2.2) * 0.09,
        });
      }
    }

    // 4. Impact Shockwave Ring + Core Flare + 90 Instanced Crisp Shards/Sparks
    const shockMat = new THREE.MeshBasicMaterial({
      color: tokens.crimson,
      transparent: true,
      opacity: 0,
      depthWrite: false,
    });
    const shockRing = new THREE.Mesh(new THREE.TorusGeometry(0.4, 0.036, 12, 64), shockMat);
    shockRing.rotation.y = Math.PI * 0.5;
    shockRing.position.set(0.05, 1.35, 0);
    scene.add(shockRing);

    const impactFlareMat = createHaloSpriteMaterial(THREE, haloCrimsonTex, tokens.isLight, 0);
    const impactFlare = new THREE.Sprite(impactFlareMat);
    impactFlare.position.set(-0.08, 1.35, 0);
    scene.add(impactFlare);

    const sparkCount = 84;
    const sparkMesh = new THREE.InstancedMesh(
      new THREE.OctahedronGeometry(0.048, 0),
      new THREE.MeshStandardMaterial({
        color: tokens.crimson,
        roughness: 0.35,
        metalness: 0.4,
      }),
      sparkCount
    );
    const sparkData = [];
    const sparkDummy = new THREE.Object3D();
    for (let i = 0; i < sparkCount; i++) {
      sparkData.push({
        vx: seededRange(rng, -1.5, 6.2),
        vy: seededRange(rng, -1.2, 4.2),
        vz: seededRange(rng, -3.4, 3.4),
        scale: seededRange(rng, 0.55, 1.35),
      });
    }
    scene.add(sparkMesh);

    // 5. Post-Fracture Sigma-Lognormal Flow Ribbon gliding smoothly to verified target
    const sigmaProfile = computeSigmaLognormalProfile(240, { seed: seed + 303 });
    const flowPts = [];
    const flowCols = [];
    for (let i = 0; i < sigmaProfile.length; i++) {
      const p = sigmaProfile[i];
      const x = lerp(-4.1, 4.2, p.progress);
      const y = 0.35 + p.vNorm * 1.44 + p.tremor * 0.4;
      const z = -p.arcBow * 1.35 + p.tremor * 2.2;
      flowPts.push(new THREE.Vector3(x, y, z));
      flowCols.push(sampleSigmaColor(THREE, tokens, p.u, p.vNorm));
    }
    const flowRibbon = createVelocityRibbon(THREE, tokens, flowPts, flowCols, 0.09, 14);
    scene.add(flowRibbon.group);

    const targetPed = createTargetPedestal(THREE, tokens, brushedTex, 0.58, tokens.ok);
    targetPed.group.position.set(4.2, 0.01, 0);
    scene.add(targetPed.group);

    const targetHaloMat = createHaloSpriteMaterial(THREE, haloOkTex, tokens.isLight, 0.35);
    const targetHalo = new THREE.Sprite(targetHaloMat);
    targetHalo.position.set(4.2, 0.42, 0);
    targetHalo.scale.set(2.0, 2.0, 1);
    scene.add(targetHalo);

    const flowTipHead = new THREE.Mesh(
      new THREE.SphereGeometry(0.13, 20, 20),
      new THREE.MeshStandardMaterial({
        color: tokens.ok,
        metalness: 0.35,
        roughness: 0.25,
      })
    );
    scene.add(flowTipHead);

    const camKeyframes = [
      { t: 0.0, pos: [-3.2, 3.1, 7.6], target: [-0.4, 1.25, 0.0], fov: 38, roll: 0.0 },
      { t: shatterAt * 0.85, pos: [-1.4, 2.35, 5.9], target: [0.0, 1.35, 0.0], fov: 36, roll: -0.02 },
      { t: shatterAt + 0.35, pos: [-0.9, 1.85, 3.9], target: [0.8, 1.25, -0.1], fov: 42, roll: 0.04 },
      { t: shatterAt + 1.35, pos: [1.3, 1.95, 3.6], target: [2.4, 0.95, -0.3], fov: 40, roll: 0.02 },
      { t: duration, pos: [2.2, 2.55, 5.4], target: [1.5, 0.95, -0.2], fov: 36, roll: 0.0 },
    ];

    modeRender = (t) => {
      const clampedT = clamp(t, 0, duration + 2);
      setEnvironmentSweep(scene, clampedT * 0.36, 0.05);

      applyCameraKeyframes(THREE, camera, camKeyframes, clampedT);
      camera.position.x += camOffset[0];
      camera.position.y += camOffset[1];
      camera.position.z += camOffset[2];

      const fireStart = 0.12;
      const beamSpan = Math.max(0.25, shatterAt - fireStart);
      const beamProgress = clamp01((clampedT - fireStart) / beamSpan);
      const postShatterFade = 1 - smoothstep(shatterAt + 0.06, shatterAt + 0.55, clampedT);
      const currLen = Math.max(0.02, beamFullLen * beamProgress);

      beamGroup.visible = beamProgress > 0.001 && postShatterFade > 0.01;
      beamGroup.scale.set(currLen, 1, 1);
      beamGroup.position.set(beamStart + currLen * 0.5, 1.35, 0);
      beamCoreMat.opacity = 0.96 * postShatterFade;
      beamWireMat.opacity = 0.88 * postShatterFade;
      tickMat.opacity = 0.78 * postShatterFade;
      emitterGlow.material.opacity = (0.45 + 0.45 * beamProgress) * postShatterFade;

      const dtRaw = Math.max(0, clampedT - shatterAt);
      const dtSim = dtRaw <= 0 ? 0 : Math.pow(dtRaw, 0.78) * 0.92;
      const stressTremble =
        clampedT < shatterAt && beamProgress > 0.75
          ? Math.sin(clampedT * 95) * 0.028 * smoothstep(0.75, 1.0, beamProgress)
          : 0;

      hexFrame.scale.setScalar(1 + smoothstep(0, 0.9, dtRaw) * 0.38);
      hexGlowMat.opacity = 0.78 * (1 - smoothstep(0.05, 0.55, dtRaw));
      const frameFade = 1 - smoothstep(0.08, 0.52, dtRaw);
      frameRingMat.opacity = frameFade;
      frameRingMat.transparent = dtRaw > 0.04;
      hexFrame.visible = frameFade > 0.02;

      const gravity = -3.8;
      for (let i = 0; i < shards.length; i++) {
        const s = shards[i];
        const localDt = Math.max(0, dtSim - s.delay);
        if (localDt <= 0) {
          s.group.position.set(s.basePos.x + stressTremble, s.basePos.y, s.basePos.z);
          s.group.rotation.set(0, 0, 0);
          s.edgeMat.opacity = 0.76;
        } else {
          const px = s.basePos.x + s.vel.x * localDt;
          let py = s.basePos.y + s.vel.y * localDt + 0.5 * gravity * localDt * localDt;
          const pz = s.basePos.z + s.vel.z * localDt;
          if (py < -1.28) {
            py = -1.28 + Math.abs(py + 1.28) * 0.32;
          }
          s.group.position.set(px, py, pz);
          s.group.rotation.set(s.rotVel.x * localDt, s.rotVel.y * localDt, s.rotVel.z * localDt);
          s.edgeMat.opacity = 0.82 * (1 - smoothstep(1.3, 2.8, dtRaw));
        }
      }

      if (dtRaw > 0) {
        const shockU = clamp01(dtRaw / 0.85);
        shockRing.visible = shockU < 1;
        shockRing.scale.setScalar(1 + easeOutExpo(shockU) * 7.0);
        shockMat.opacity = (1 - shockU) * 0.88;

        const flareU = clamp01(dtRaw / 0.55);
        impactFlare.visible = flareU < 1;
        impactFlareMat.opacity = Math.pow(1 - flareU, 1.5) * 0.82;
        const flareScale = 1.8 + easeOutCubic(flareU) * 3.8;
        impactFlare.scale.set(flareScale, flareScale, 1);

        const sparkFade = 1 - smoothstep(0.25, 1.55, dtRaw);
        sparkMesh.visible = sparkFade > 0.02;
        for (let i = 0; i < sparkCount; i++) {
          const sd = sparkData[i];
          sparkDummy.position.set(
            -0.05 + sd.vx * dtSim,
            Math.max(0.06, 1.35 + sd.vy * dtSim - 1.9 * dtSim * dtSim),
            sd.vz * dtSim
          );
          sparkDummy.rotation.set(dtSim * 6 + i, dtSim * 4.5, i);
          sparkDummy.scale.setScalar(sd.scale * sparkFade);
          sparkDummy.updateMatrix();
          sparkMesh.setMatrixAt(i, sparkDummy.matrix);
        }
        sparkMesh.instanceMatrix.needsUpdate = true;
      } else {
        shockRing.visible = false;
        impactFlare.visible = false;
        sparkMesh.visible = false;
      }

      const flowStart = shatterAt + 0.18;
      const flowSpan = Math.max(0.8, duration - flowStart - 0.25);
      const flowU = clamp01((clampedT - flowStart) / flowSpan);
      flowRibbon.setReveal(flowU);
      if (flowU > 0.005) {
        flowTipHead.visible = true;
        flowTipHead.position.copy(flowRibbon.curve.getPoint(flowU));
      } else {
        flowTipHead.visible = false;
      }

      const lockPulse = smoothstep(0.75, 1.0, flowU);
      targetPed.outerRing.scale.setScalar(1 + lockPulse * 0.16);
      targetHaloMat.opacity = 0.22 + lockPulse * 0.58;
      targetHalo.scale.setScalar(1.7 + lockPulse * 1.2);
    };
  } else {
    // =========================================================================
    // MODE B: Plamondon Sigma-Lognormal Velocity Ribbon (+ Fitts Ring & CompareThree)
    // =========================================================================
    const rng = mulberry32(seed + 409);

    // Architectural Velocity-Elevation Reference Scale along back edge
    const scaleGroup = new THREE.Group();
    scaleGroup.position.set(0, 0, -3.15);
    const scaleLineMat = new THREE.LineBasicMaterial({
      color: tokens.isLight ? tokens.slatePale : tokens.slateInk,
      transparent: true,
      opacity: tokens.isLight ? 0.78 : 0.45,
    });
    for (let level = 1; level <= 3; level++) {
      const y = level * 0.78;
      const g = new THREE.BufferGeometry().setFromPoints([
        new THREE.Vector3(-4.8, y, 0),
        new THREE.Vector3(4.8, y, 0),
      ]);
      scaleGroup.add(new THREE.Line(g, scaleLineMat));
    }
    scene.add(scaleGroup);

    const ringPedestals = [];
    let targetPos = new THREE.Vector3(3.85, 0.01, 0.0);
    let startPos = new THREE.Vector3(-3.85, 0.01, 0.0);

    if (fittsRing && !compareThree) {
      const ringRadius = 3.15;
      const ringGuide = new THREE.Mesh(
        new THREE.TorusGeometry(ringRadius, 0.02, 8, 96),
        new THREE.MeshBasicMaterial({
          color: tokens.isLight ? tokens.slatePale : tokens.slateInk,
          transparent: true,
          opacity: tokens.isLight ? 0.85 : 0.35,
        })
      );
      ringGuide.rotation.x = Math.PI * 0.5;
      ringGuide.position.y = 0.03;
      scene.add(ringGuide);

      for (let i = 0; i < 8; i++) {
        const angle = (i / 8) * Math.PI * 2;
        const px = Math.cos(angle) * ringRadius;
        const pz = Math.sin(angle) * ringRadius;
        const isTarget = i === 0;
        const isStart = i === 4;
        const ped = createTargetPedestal(
          THREE,
          tokens,
          brushedTex,
          isTarget ? 0.54 : 0.36,
          isTarget ? tokens.ok : isStart ? tokens.slateInk : tokens.slateMain
        );
        ped.group.position.set(px, 0.01, pz);
        if (!isTarget && !isStart) {
          ped.ringMat.opacity = 0.45;
          ped.innerRingMat.opacity = 0.25;
          ped.coreDotMat.opacity = 0.4;
        }
        scene.add(ped.group);
        ringPedestals.push({ ped, isTarget, isStart, angle });
      }
      startPos.set(-ringRadius, 0.01, 0);
      targetPos.set(ringRadius, 0.01, 0);
    } else {
      const startPed = createTargetPedestal(THREE, tokens, brushedTex, 0.46, tokens.slateInk);
      startPed.group.position.copy(startPos);
      scene.add(startPed.group);

      const destPed = createTargetPedestal(THREE, tokens, brushedTex, 0.6, tokens.ok);
      destPed.group.position.copy(targetPos);
      scene.add(destPed.group);
      ringPedestals.push({ ped: destPed, isTarget: true, isStart: false, angle: 0 });
    }

    const destGlowMat = createHaloSpriteMaterial(THREE, haloOkTex, tokens.isLight, 0.34);
    const destGlow = new THREE.Sprite(destGlowMat);
    destGlow.position.set(targetPos.x, 0.42, targetPos.z);
    destGlow.scale.set(2.2, 2.2, 1);
    scene.add(destGlow);

    // 1. Primary Hero Ribbon: Plamondon Sigma-Lognormal
    const sigmaProfile = computeSigmaLognormalProfile(300, { seed: seed + 19 });
    const elevScale = 2.28;
    const sigmaPts = [];
    const sigmaCols = [];
    const baseZOffset = compareThree ? 0.65 : 0.0;

    for (let i = 0; i < sigmaProfile.length; i++) {
      const p = sigmaProfile[i];
      const x = lerp(startPos.x, targetPos.x, p.progress);
      const y = 0.26 + p.vNorm * elevScale + p.tremor * 0.45;
      const z =
        lerp(startPos.z, targetPos.z, p.progress) +
        (compareThree ? baseZOffset * Math.sin(p.progress * Math.PI) : 0) +
        p.arcBow * (compareThree ? 1.05 : 1.45) +
        p.tremor * 3.1;
      sigmaPts.push(new THREE.Vector3(x, y, z));
      sigmaCols.push(sampleSigmaColor(THREE, tokens, p.u, p.vNorm));
    }
    const sigmaRibbon = createVelocityRibbon(THREE, tokens, sigmaPts, sigmaCols, 0.105, 16);
    scene.add(sigmaRibbon.group);

    // Precision Machined Leading Cursor Head
    const headGroup = new THREE.Group();
    headGroup.add(
      new THREE.Mesh(
        new THREE.SphereGeometry(0.145, 24, 24),
        new THREE.MeshStandardMaterial({
          color: tokens.isLight ? tokens.porcelainBright : tokens.ok,
          metalness: 0.25,
          roughness: 0.22,
        })
      )
    );
    const headRing = new THREE.Mesh(
      new THREE.TorusGeometry(0.24, 0.028, 12, 36),
      new THREE.MeshStandardMaterial({
        color: tokens.slateDarkest,
        metalness: 0.72,
        roughness: 0.34,
      })
    );
    headGroup.add(headRing);
    const headGlow = new THREE.Sprite(
      createHaloSpriteMaterial(THREE, haloOkTex, tokens.isLight, 0.68)
    );
    headGlow.scale.set(1.25, 1.25, 1);
    headGroup.add(headGlow);
    scene.add(headGroup);

    // 72 Instanced Crisp Satin Micro-Spheres orbiting along the Sigma-Lognormal Ribbon
    const particleCount = 72;
    const beadGeo = new THREE.SphereGeometry(0.044, 12, 12);
    const beadMat = new THREE.MeshStandardMaterial({
      color: 0xffffff,
      metalness: 0.52,
      roughness: 0.32,
      envMapIntensity: 1.1,
    });
    const orbitBeads = new THREE.InstancedMesh(beadGeo, beadMat, particleCount);
    const particleSeeds = [];
    for (let i = 0; i < particleCount; i++) {
      particleSeeds.push({
        baseU: i / particleCount,
        radius: seededRange(rng, 0.16, 0.42),
        angleOffset: seededRange(rng, 0, Math.PI * 2),
        spinSpeed: seededRange(rng, 2.0, 4.8) * (i % 2 === 0 ? 1 : -1),
        scale: seededRange(rng, 0.68, 1.32),
      });
    }
    scene.add(orbitBeads);

    // 2. Optional CompareThree Race Ribbons (Linear Robot Crimson + WindMouse Ochre)
    let linearRibbon = null;
    let linearTip = null;
    let windRibbon = null;
    let windTip = null;

    if (compareThree) {
      const linPts = [];
      const linCols = [];
      const cCrimson = new THREE.Color(tokens.crimson);
      const cCrimsonHi = new THREE.Color(tokens.crimsonSoft);
      const linCount = 240;
      for (let i = 0; i <= linCount; i++) {
        const u = i / linCount;
        const x = lerp(startPos.x, targetPos.x, u);
        const plateau = u < 0.03 ? u / 0.03 : u > 0.97 ? (1 - u) / 0.03 : 1.0;
        const y = 0.26 + plateau * 1.22;
        const z = -1.72 * Math.sin(u * Math.PI);
        linPts.push(new THREE.Vector3(x, y, z));
        linCols.push(i % 10 < 5 ? cCrimson : cCrimsonHi);
      }
      linearRibbon = createVelocityRibbon(THREE, tokens, linPts, linCols, 0.068, 10);
      scene.add(linearRibbon.group);

      linearTip = new THREE.Mesh(
        new THREE.BoxGeometry(0.16, 0.16, 0.16),
        new THREE.MeshStandardMaterial({
          color: tokens.crimson,
          roughness: 0.35,
          metalness: 0.3,
        })
      );
      scene.add(linearTip);

      const windProfile = computeWindMouseProfile(240, seed + 515);
      const wPts = [];
      const wCols = [];
      const cWarn = new THREE.Color(tokens.warn);
      const cWarnHi = new THREE.Color(tokens.warnSoft);
      for (let i = 0; i < windProfile.length; i++) {
        const wp = windProfile[i];
        const x = lerp(startPos.x, targetPos.x, wp.progress);
        const y = 0.26 + wp.vNorm * 1.52;
        const z = -0.32 * Math.sin(wp.progress * Math.PI) + wp.lateral * 0.55;
        wPts.push(new THREE.Vector3(x, y, z));
        wCols.push(wp.vNorm > 0.65 ? cWarnHi : cWarn);
      }
      windRibbon = createVelocityRibbon(THREE, tokens, wPts, wCols, 0.072, 10);
      scene.add(windRibbon.group);

      windTip = new THREE.Mesh(
        new THREE.OctahedronGeometry(0.11, 0),
        new THREE.MeshStandardMaterial({
          color: tokens.warn,
          roughness: 0.35,
          metalness: 0.35,
        })
      );
      scene.add(windTip);
    }

    const camKeyframes = compareThree
      ? [
          { t: 0.0, pos: [-5.4, 4.35, 9.4], target: [-0.2, 0.95, 0.0], fov: 37, roll: 0 },
          { t: duration * 0.45, pos: [-0.6, 3.35, 9.1], target: [0.15, 1.05, 0.0], fov: 36, roll: -0.01 },
          { t: duration * 0.82, pos: [2.4, 3.15, 8.2], target: [0.85, 0.92, 0.05], fov: 35, roll: 0.008 },
          { t: duration, pos: [2.9, 3.45, 8.6], target: [0.65, 0.9, 0.0], fov: 35, roll: 0 },
        ]
      : [
          { t: 0.0, pos: [-5.0, 4.15, 8.6], target: [-0.2, 0.95, 0.2], fov: 37, roll: 0 },
          { t: duration * 0.42, pos: [-0.3, 3.05, 8.1], target: [0.2, 1.1, 0.25], fov: 36, roll: -0.015 },
          { t: duration * 0.78, pos: [2.5, 2.85, 7.2], target: [1.35, 0.82, 0.15], fov: 35, roll: 0.008 },
          { t: duration, pos: [2.9, 3.25, 7.6], target: [1.15, 0.8, 0.1], fov: 35, roll: 0 },
        ];

    const beadDummy = new THREE.Object3D();
    const upVec = new THREE.Vector3(0, 1, 0);
    const sideVec = new THREE.Vector3();
    const binormVec = new THREE.Vector3();

    modeRender = (t) => {
      const clampedT = clamp(t, 0, duration + 2);
      const uNorm = clamp01(clampedT / (duration * 0.86));
      setEnvironmentSweep(scene, clampedT * 0.32, 0.05);

      applyCameraKeyframes(THREE, camera, camKeyframes, clampedT);
      camera.position.x += camOffset[0];
      camera.position.y += camOffset[1];
      camera.position.z += camOffset[2];

      const revealU = clamp01(uNorm);
      sigmaRibbon.setReveal(revealU);

      const tipU = clamp(revealU, 0.002, 0.999);
      const tipPos = sigmaRibbon.curve.getPoint(tipU);
      headGroup.visible = revealU > 0.004;
      headGroup.position.copy(tipPos);
      headRing.rotation.x = clampedT * 3.1;
      headRing.rotation.y = clampedT * 2.3;

      // Update instanced orbiting satin micro-spheres along revealed ribbon
      orbitBeads.visible = revealU > 0.02;
      for (let i = 0; i < particleCount; i++) {
        const ps = particleSeeds[i];
        const streamU = (ps.baseU + clampedT * 0.22) % 1.0;
        const activeU = streamU * Math.max(0.01, revealU);
        const pt = sigmaRibbon.curve.getPoint(clamp(activeU, 0.001, 0.999));
        const tan = sigmaRibbon.curve.getTangent(clamp(activeU, 0.001, 0.999));
        sideVec.crossVectors(tan, upVec);
        if (sideVec.lengthSq() < 1e-5) sideVec.set(1, 0, 0);
        sideVec.normalize();
        binormVec.crossVectors(sideVec, tan).normalize();

        const ang = ps.angleOffset + clampedT * ps.spinSpeed + activeU * 14.0;
        const r = ps.radius * (0.55 + 0.45 * Math.sin(activeU * Math.PI));
        beadDummy.position.set(
          pt.x + (sideVec.x * Math.cos(ang) + binormVec.x * Math.sin(ang)) * r,
          pt.y + (sideVec.y * Math.cos(ang) + binormVec.y * Math.sin(ang)) * r,
          pt.z + (sideVec.z * Math.cos(ang) + binormVec.z * Math.sin(ang)) * r
        );
        beadDummy.scale.setScalar(ps.scale * (0.55 + 0.45 * Math.sin(activeU * Math.PI)));
        beadDummy.updateMatrix();
        orbitBeads.setMatrixAt(i, beadDummy.matrix);

        const cIdx = Math.min(sigmaCols.length - 1, Math.floor(activeU * (sigmaCols.length - 1)));
        orbitBeads.setColorAt(i, sigmaCols[cIdx]);
      }
      orbitBeads.instanceMatrix.needsUpdate = true;
      if (orbitBeads.instanceColor) orbitBeads.instanceColor.needsUpdate = true;

      if (compareThree && linearRibbon && windRibbon) {
        const linU = clamp01(clampedT / (duration * 0.72));
        linearRibbon.setReveal(linU);
        linearTip.visible = linU > 0.005;
        if (linearTip.visible) {
          linearTip.position.copy(linearRibbon.curve.getPoint(clamp(linU, 0.002, 0.999)));
          linearTip.rotation.y = clampedT * 2.5;
        }

        const windU = clamp01(clampedT / (duration * 0.92));
        windRibbon.setReveal(windU);
        windTip.visible = windU > 0.005;
        if (windTip.visible) {
          windTip.position.copy(windRibbon.curve.getPoint(clamp(windU, 0.002, 0.999)));
          windTip.rotation.set(clampedT * 3.4, clampedT * 2.1, 0);
        }
      }

      const arrivalLock = smoothstep(0.84, 1.0, revealU);
      const pulseWave = 0.5 + 0.5 * Math.sin(clampedT * 6.5);
      for (let i = 0; i < ringPedestals.length; i++) {
        const rp = ringPedestals[i];
        if (rp.isTarget) {
          rp.ped.outerRing.scale.setScalar(1 + arrivalLock * (0.14 + pulseWave * 0.07));
          rp.ped.innerRing.scale.setScalar(1 + arrivalLock * 0.18);
        }
      }
      destGlowMat.opacity = 0.2 + arrivalLock * (0.48 + pulseWave * 0.12);
      destGlow.scale.setScalar(1.8 + arrivalLock * 1.15);
    };
  }

  function renderAt(t) {
    modeRender(t);
    renderer.render(scene, camera);
  }

  function dispose() {
    disposeStudioScene(scene, renderer, [studioEnv.envRT, studioEnv.sourceTexture]);
  }

  return { renderAt, dispose };
}
