/**
 * scene_kpay_shield.js
 * Phase 4 Closer 3D Hero Crest - Brushed Slate-Blue Watch-Only Vault Shield Monolith.
 *
 * Built on `_three_studio.js` daylight softbox PMREM studio lighting, brushed metal micro-grain,
 * architectural floor grid, soft neutral contact shadow, and `preserveDrawingBuffer: true`.
 *
 * STRICT SWISS GALLERY PALETTE (KPay / TubeAPI Look B Light):
 *   Gallery White / Crystal: #FCFCFC, #FFFFFF, #EEF2F6
 *   Slate Blue Steel ONLY:   #22303F, #4F6782, #7A94B0, #A3B6CB, #C3D0DE
 *   ZERO red, ZERO yellow, ZERO green, ZERO purple, ZERO neon.
 *
 * 100% deterministic: zero Math.random(), Date.now(), performance.now(), or rAF loops.
 * Heroic 3/4 presentation ONLY: NEVER turns edge-on.
 */

import {
  getThemeTokens,
  clamp01,
  lerp,
  smoothstep,
  easeOutExpo,
  easeOutCubic,
  easeInOutCubic,
  createStudioRenderer,
  createStudioEnvironment,
  addStudioLighting,
  createContactShadowTexture,
  createBrushedMetalTexture,
  createArchitecturalGridTexture,
  applyCameraKeyframes,
  setEnvironmentSweep,
  disposeStudioScene,
} from "./_three_studio.js";

/**
 * Create a precision Swiss architectural shield silhouette (centered around origin).
 * Clean chamfered top bar, vertical armored flanks, tapered geometric chevron base.
 */
function createVaultShieldShape(THREE, s = 1.0) {
  const shape = new THREE.Shape();
  const topY = 1.56 * s;
  const shoulderY = 1.24 * s;
  const midY = -0.18 * s;
  const tipY = -1.62 * s;
  const topHalfW = 0.94 * s;
  const fullHalfW = 1.28 * s;
  const lowerHalfW = 1.12 * s;

  shape.moveTo(-topHalfW, topY);
  shape.lineTo(topHalfW, topY);
  shape.lineTo(fullHalfW, shoulderY);
  shape.lineTo(fullHalfW, midY + 0.24 * s);
  shape.quadraticCurveTo(fullHalfW, midY - 0.14 * s, lowerHalfW, midY - 0.36 * s);
  shape.lineTo(0.14 * s, tipY + 0.08 * s);
  shape.quadraticCurveTo(0, tipY - 0.04 * s, -0.14 * s, tipY + 0.08 * s);
  shape.lineTo(-lowerHalfW, midY - 0.36 * s);
  shape.quadraticCurveTo(-fullHalfW, midY - 0.14 * s, -fullHalfW, midY + 0.24 * s);
  shape.lineTo(-fullHalfW, shoulderY);
  shape.closePath();
  return shape;
}

/**
 * Create a crisp geometric architectural checkmark seal inside the vault dial.
 */
function createCheckSealShape(THREE, s = 1.0) {
  const shape = new THREE.Shape();
  shape.moveTo(-0.34 * s, 0.02 * s);
  shape.lineTo(-0.22 * s, 0.14 * s);
  shape.lineTo(-0.07 * s, -0.02 * s);
  shape.lineTo(0.25 * s, 0.30 * s);
  shape.lineTo(0.37 * s, 0.18 * s);
  shape.lineTo(-0.07 * s, -0.26 * s);
  shape.closePath();
  return shape;
}

/**
 * Smooth impulsive envelope peaking shortly after a beat timestamp (tBeat).
 */
function beatImpulse(t, tBeat, rise = 0.055, decay = 0.48) {
  const dt = t - tBeat;
  if (dt < 0 || dt > rise + decay * 2.2) return 0;
  if (dt < rise) return easeOutCubic(dt / rise);
  const u = clamp01((dt - rise) / decay);
  return Math.pow(1 - u, 2.2);
}

export function createKpayShieldScene(THREE, canvas, cssWidth, cssHeight, options = {}) {
  const theme = options.theme ?? "light";
  const tokens = getThemeTokens(theme);
  const duration = Math.max(1.0, options.duration ?? 4.23);
  const seed = options.seed ?? 20261207;
  const supersample = options.supersample ?? 2;
  // Beat timestamps relative to Phase 4 start (18.570s):
  // Kick 19.780s -> localT 1.210s; Kick 20.990s -> localT 2.420s
  const beatTimes = options.beatTimes ?? [1.21, 2.42];
  const camOffset = options.cameraOffset ?? [0, 0, 0];

  const renderW = Math.round(cssWidth * supersample);
  const renderH = Math.round(cssHeight * supersample);

  const renderer = createStudioRenderer(THREE, canvas, renderW, renderH, {
    exposure: options.exposure ?? 1.08,
  });

  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(34, cssWidth / cssHeight, 0.1, 120);

  const studioEnv = createStudioEnvironment(THREE, renderer, { theme });
  scene.environment = studioEnv.texture;
  if ("environmentIntensity" in scene) {
    scene.environmentIntensity = tokens.envIntensity;
  }
  addStudioLighting(THREE, scene, { theme });

  // Dynamic specular gallery sweep light (glides across brushed Slate bevels on beats)
  const sweepLight = new THREE.PointLight(0xffffff, 13.5, 20, 1.35);
  sweepLight.position.set(-4.2, 2.6, 5.2);
  scene.add(sweepLight);

  const rimAccentLight = new THREE.PointLight(0xa3b6cb, 9.0, 18, 1.4);
  rimAccentLight.position.set(4.5, -1.2, 4.2);
  scene.add(rimAccentLight);

  const brushedTex = createBrushedMetalTexture(THREE, seed + 31);
  const gridTex = createArchitecturalGridTexture(THREE, {
    cells: 16,
    majorColor: tokens.gridMajorRgba,
    lineColor: tokens.gridMinorRgba,
    crossColor: tokens.gridCrossRgba,
  });
  const contactTex = createContactShadowTexture(THREE, 256, true);

  // Architectural gallery floor plane + grounded soft neutral contact shadow
  const floorGrid = new THREE.Mesh(
    new THREE.PlaneGeometry(14.0, 10.0),
    new THREE.MeshBasicMaterial({
      map: gridTex,
      transparent: true,
      opacity: 0.42,
      depthWrite: false,
    })
  );
  floorGrid.rotation.x = -Math.PI * 0.5;
  floorGrid.position.y = -2.28;
  scene.add(floorGrid);

  const floorShadow = new THREE.Mesh(
    new THREE.PlaneGeometry(5.8, 5.8),
    new THREE.MeshBasicMaterial({
      map: contactTex,
      transparent: true,
      opacity: 0.74,
      depthWrite: false,
    })
  );
  floorShadow.rotation.x = -Math.PI * 0.5;
  floorShadow.position.y = -2.26;
  scene.add(floorShadow);

  // =========================================================================
  // MATERIALS - Brushed Anodized Slate Blue Steel + Machined Porcelain Chrome
  // =========================================================================
  const brushedDeepSlate = new THREE.MeshPhysicalMaterial({
    color: tokens.slateDarkest,
    metalness: 0.82,
    roughness: 0.28,
    bumpMap: brushedTex,
    bumpScale: 0.011,
    clearcoat: 0.85,
    clearcoatRoughness: 0.14,
    envMapIntensity: 1.55,
  });

  const brushedMidSlate = new THREE.MeshPhysicalMaterial({
    color: tokens.slateInk,
    metalness: 0.76,
    roughness: 0.30,
    bumpMap: brushedTex,
    bumpScale: 0.008,
    clearcoat: 0.72,
    clearcoatRoughness: 0.18,
    envMapIntensity: 1.42,
  });

  const satinSilverMat = new THREE.MeshPhysicalMaterial({
    color: tokens.slatePale,
    metalness: 0.86,
    roughness: 0.22,
    clearcoat: 0.90,
    clearcoatRoughness: 0.12,
    envMapIntensity: 1.50,
  });

  const porcelainSealMat = new THREE.MeshPhysicalMaterial({
    color: tokens.porcelainBright,
    metalness: 0.24,
    roughness: 0.18,
    clearcoat: 1.0,
    clearcoatRoughness: 0.10,
    envMapIntensity: 1.35,
  });

  const frostedGlassMat = new THREE.MeshPhysicalMaterial({
    color: 0xeef2f6,
    metalness: 0.06,
    roughness: 0.20,
    transparent: true,
    opacity: 0.72,
    clearcoat: 1.0,
    clearcoatRoughness: 0.12,
    envMapIntensity: 1.30,
  });

  // =========================================================================
  // HERO SCULPTURE: BRUSHED SLATE-BLUE WATCH-ONLY VAULT SHIELD MONOLITH
  // =========================================================================
  const monolithRoot = new THREE.Group();
  scene.add(monolithRoot);

  const shieldGroup = new THREE.Group();
  monolithRoot.add(shieldGroup);

  // 1. Primary Heavy Beveled Armored Shield Chassis (#22303F)
  const outerShape = createVaultShieldShape(THREE, 1.0);
  const outerGeo = new THREE.ExtrudeGeometry(outerShape, {
    depth: 0.34,
    bevelEnabled: true,
    bevelSegments: 5,
    steps: 1,
    bevelSize: 0.085,
    bevelThickness: 0.085,
    curveSegments: 24,
  });
  outerGeo.center();
  const outerShield = new THREE.Mesh(outerGeo, brushedDeepSlate);
  shieldGroup.add(outerShield);

  // Precision hairline machined chamfer outline on outer chassis
  const outerEdge = new THREE.LineSegments(
    new THREE.EdgesGeometry(outerGeo, 26),
    new THREE.LineBasicMaterial({
      color: tokens.slateLight,
      transparent: true,
      opacity: 0.45,
    })
  );
  shieldGroup.add(outerEdge);

  // 2. Inset Secondary Chamfered Frame (#4F6782)
  const midShape = createVaultShieldShape(THREE, 0.84);
  const midGeo = new THREE.ExtrudeGeometry(midShape, {
    depth: 0.14,
    bevelEnabled: true,
    bevelSegments: 4,
    steps: 1,
    bevelSize: 0.045,
    bevelThickness: 0.045,
    curveSegments: 24,
  });
  midGeo.center();
  const midShield = new THREE.Mesh(midGeo, brushedMidSlate);
  midShield.position.z = 0.20;
  shieldGroup.add(midShield);

  // 3. Recessed Frosted Optical Crystal Plate (#EEF2F6)
  const glassShape = createVaultShieldShape(THREE, 0.72);
  const glassGeo = new THREE.ExtrudeGeometry(glassShape, {
    depth: 0.04,
    bevelEnabled: true,
    bevelSegments: 3,
    steps: 1,
    bevelSize: 0.02,
    bevelThickness: 0.02,
    curveSegments: 20,
  });
  glassGeo.center();
  const glassPlate = new THREE.Mesh(glassGeo, frostedGlassMat);
  glassPlate.position.z = 0.30;
  shieldGroup.add(glassPlate);

  // 4. Precision Watch-Only Vault Dial Assembly (centered inside shield)
  const vaultDialGroup = new THREE.Group();
  vaultDialGroup.position.set(0, 0.06, 0.36);
  shieldGroup.add(vaultDialGroup);

  // Outer machined dial bezel
  const dialOuter = new THREE.Mesh(
    new THREE.TorusGeometry(0.62, 0.056, 18, 84),
    brushedDeepSlate
  );
  vaultDialGroup.add(dialOuter);

  // Inner satin-silver precision ring
  const dialSilver = new THREE.Mesh(
    new THREE.TorusGeometry(0.51, 0.020, 14, 72),
    satinSilverMat
  );
  dialSilver.position.z = 0.03;
  vaultDialGroup.add(dialSilver);

  // Deep vault recessed core disc
  const dialBacking = new THREE.Mesh(
    new THREE.CylinderGeometry(0.49, 0.49, 0.06, 64),
    brushedDeepSlate
  );
  dialBacking.rotation.x = Math.PI * 0.5;
  dialBacking.position.z = -0.02;
  vaultDialGroup.add(dialBacking);

  // 6 Machined Radial Chain Indexing Pegs on the rotating vault dial (60 deg spacing)
  const detentRingGroup = new THREE.Group();
  vaultDialGroup.add(detentRingGroup);
  const pegGeo = new THREE.BoxGeometry(0.055, 0.16, 0.07);
  for (let i = 0; i < 6; i++) {
    const angle = (i / 6) * Math.PI * 2;
    const peg = new THREE.Mesh(pegGeo, satinSilverMat);
    peg.position.set(Math.cos(angle) * 0.62, Math.sin(angle) * 0.62, 0.032);
    peg.rotation.z = angle - Math.PI * 0.5;
    detentRingGroup.add(peg);
  }

  // Crisp Geometric Checkmark Verification Seal mounted proud inside the vault core
  const checkShape = createCheckSealShape(THREE, 0.92);
  const checkGeo = new THREE.ExtrudeGeometry(checkShape, {
    depth: 0.075,
    bevelEnabled: true,
    bevelSegments: 3,
    steps: 1,
    bevelSize: 0.016,
    bevelThickness: 0.016,
  });
  checkGeo.center();
  const checkSeal = new THREE.Mesh(checkGeo, porcelainSealMat);
  checkSeal.position.set(0.01, 0.0, 0.055);
  vaultDialGroup.add(checkSeal);

  // Subtle architectural rear spine plate for sculptural thickness from 3/4 angles
  const backPlate = new THREE.Mesh(
    new THREE.BoxGeometry(0.32, 2.15, 0.12),
    satinSilverMat
  );
  backPlate.position.set(0, -0.04, -0.22);
  shieldGroup.add(backPlate);

  // 5. Twin Architectural Halo Bezel Rings + 6 Orbiting Chain Constellation Nodes
  const bezelGroup = new THREE.Group();
  bezelGroup.position.set(0, -0.02, -0.24);
  monolithRoot.add(bezelGroup);

  const outerRing = new THREE.Mesh(
    new THREE.TorusGeometry(2.14, 0.028, 16, 112),
    new THREE.MeshStandardMaterial({
      color: tokens.slatePale,
      metalness: 0.70,
      roughness: 0.30,
      transparent: true,
      opacity: 0.92,
    })
  );
  bezelGroup.add(outerRing);

  const innerRing = new THREE.Mesh(
    new THREE.TorusGeometry(1.94, 0.012, 10, 112),
    new THREE.MeshBasicMaterial({
      color: tokens.slateMain,
      transparent: true,
      opacity: 0.55,
    })
  );
  bezelGroup.add(innerRing);

  // 6 Orbiting Chain Nodes (Base, Arbitrum, Ethereum, Polygon, Solana, Tron)
  const chainNodes = [];
  const nodeCoreGeo = new THREE.SphereGeometry(0.058, 18, 18);
  const nodeRingGeo = new THREE.TorusGeometry(0.095, 0.012, 10, 28);
  for (let i = 0; i < 6; i++) {
    const ng = new THREE.Group();
    const core = new THREE.Mesh(nodeCoreGeo, i % 2 === 0 ? brushedDeepSlate : brushedMidSlate);
    ng.add(core);
    const halo = new THREE.Mesh(nodeRingGeo, satinSilverMat);
    ng.add(halo);
    bezelGroup.add(ng);
    chainNodes.push({ group: ng, baseAngle: (i / 6) * Math.PI * 2 + 0.35 });
  }

  // Smooth heroic camera trajectory (keeps shield centered, large, and commanding)
  const camKeyframes = [
    { t: 0.0, pos: [-0.95, 0.36, 8.35], target: [0, -0.08, 0], fov: 34, roll: 0 },
    { t: duration * 0.55, pos: [0.15, 0.16, 7.70], target: [0, -0.06, 0], fov: 33.5, roll: 0 },
    { t: duration, pos: [0.72, 0.22, 7.85], target: [0, -0.06, 0], fov: 33.5, roll: 0 },
  ];

  function renderAt(localT) {
    const t = Math.max(0, Math.min(duration, localT));
    const u = clamp01(t / duration);

    // Subtle beat impulses on exact measured kicks (19.780s -> 1.210s, 20.990s -> 2.420s)
    const b1 = beatImpulse(t, beatTimes[0], 0.05, 0.45);
    const b2 = beatImpulse(t, beatTimes[1], 0.05, 0.45);
    const beatPulse = Math.max(b1, b2);

    // Mechanical Swiss watchmaker detent ticks on the 6-chain vault dial at each kick
    const tick1 = smoothstep(beatTimes[0] - 0.02, beatTimes[0] + 0.28, t);
    const tick2 = smoothstep(beatTimes[1] - 0.02, beatTimes[1] + 0.28, t);
    detentRingGroup.rotation.z = -(tick1 + tick2) * (Math.PI / 6) - u * 0.22;

    // Entry single-direction crisp expo slam settle (1.07 -> 1.00, ZERO ping-pong!)
    const entryU = easeOutExpo(clamp01(t / 0.28));
    const shieldScale = lerp(1.07, 1.0, entryU);
    shieldGroup.scale.setScalar(shieldScale);

    // Heroic 3/4 continuous sweep — NEVER edge-on! Stays strictly within [-20 deg, +18 deg]
    const yaw = lerp(-0.34, 0.30, easeInOutCubic(u));
    const pitch = 0.07 - 0.05 * Math.sin(u * Math.PI);
    shieldGroup.rotation.set(pitch, yaw, -0.03 * Math.cos(u * Math.PI));

    // Calm floating elevation + tactile vertical beat buoyancy
    const floatY = Math.sin(u * Math.PI * 1.4) * 0.06 + beatPulse * 0.055;
    monolithRoot.position.y = floatY;

    // Orbit 6 chain nodes smoothly along outer architectural ring
    for (let i = 0; i < chainNodes.length; i++) {
      const a = chainNodes[i].baseAngle + u * 0.68 + (tick1 + tick2) * 0.14;
      chainNodes[i].group.position.set(Math.cos(a) * 2.14, Math.sin(a) * 2.14, 0.02);
      chainNodes[i].group.scale.setScalar(1.0 + beatPulse * 0.12);
    }

    // Bezel subtle parallax angle matching heroic 3/4 view
    bezelGroup.rotation.y = yaw * 0.35;
    bezelGroup.rotation.x = pitch * 0.4;

    // Specular gallery softbox light glide + crisp beat flash on brushed bevels
    const sweepX = lerp(-4.8, 4.8, u);
    sweepLight.position.set(sweepX, 2.6 + beatPulse * 0.6, 5.2);
    sweepLight.intensity = 13.5 + beatPulse * 9.5;
    setEnvironmentSweep(scene, lerp(-0.35, 0.45, u), 0);

    // Subtle grounded contact shadow response
    floorShadow.material.opacity = 0.74 - beatPulse * 0.08;

    // Camera interpolation + optional layout framing offset
    applyCameraKeyframes(THREE, camera, camKeyframes, t);
    if (camOffset[0] || camOffset[1] || camOffset[2]) {
      camera.position.x += camOffset[0];
      camera.position.y += camOffset[1];
      camera.position.z += camOffset[2];
      camera.lookAt(0, options.lookAtY ?? -0.06, 0);
    }

    renderer.render(scene, camera);
  }

  return {
    renderAt,
    dispose() {
      disposeStudioScene(scene, renderer, [studioEnv.envRT, studioEnv.sourceTexture]);
    },
  };
}
