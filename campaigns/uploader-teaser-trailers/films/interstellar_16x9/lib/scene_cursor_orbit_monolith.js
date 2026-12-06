/**
 * scene_cursor_orbit_monolith.js
 * Deterministic Three.js Phase 3 Sculpture — Brushed Slate-Blue Geometric Cursor-Orbit Monolith.
 *
 * STRICT PALETTE: Gallery White (#FCFCFC) + Pure Neutral Greys + TubeAPI Slate Blue ONLY
 * (#22303F, #4F6782, #7A94B0, #A3B6CB, #C3D0DE, #EEF2F6). Zero red/yellow/green/neon/cyan.
 *
 * Strictly deterministic: driven exclusively by renderAt(localT) from HyperFrames hf-seek.
 * Guaranteed 3/4 sculptural angle throughout (NEVER turns edge-on).
 */

import {
  getThemeTokens,
  clamp01,
  lerp,
  smoothstep,
  easeOutCubic,
  createStudioRenderer,
  createStudioEnvironment,
  addStudioLighting,
  createRadialGlowTexture,
  createHaloSpriteMaterial,
  createContactShadowTexture,
  createBrushedMetalTexture,
  createArchitecturalGridTexture,
  setEnvironmentSweep,
  disposeStudioScene,
} from "./_three_studio.js";

/**
 * Create a clean architectural Swiss OS pointer arrow THREE.Shape centered optically around (0, 0).
 */
function createCursorArrowShape(THREE, scale = 1.0) {
  // Classic geometric OS pointer silhouette, optically centered & balanced
  const rawPts = [
    [-0.56, 1.08],   // sharp pointer apex (top-left)
    [-0.56, -0.82],  // left vertical spine base
    [-0.08, -0.36],  // inner notch left
    [0.24, -1.04],   // tail left outer corner
    [0.54, -0.90],   // tail right outer corner
    [0.23, -0.22],   // inner notch right
    [0.86, -0.22],   // right wing tip
  ];
  const shape = new THREE.Shape();
  for (let i = 0; i < rawPts.length; i++) {
    const x = rawPts[i][0] * scale;
    const y = rawPts[i][1] * scale;
    if (i === 0) shape.moveTo(x, y);
    else shape.lineTo(x, y);
  }
  shape.closePath();
  return shape;
}

/**
 * Create an inner recessed facet arrow for machined dual-tone metallic contrast.
 */
function createInnerFacetShape(THREE, scale = 1.0) {
  const rawPts = [
    [-0.41, 0.78],
    [-0.41, -0.48],
    [-0.07, -0.18],
    [0.52, -0.18],
  ];
  const shape = new THREE.Shape();
  for (let i = 0; i < rawPts.length; i++) {
    const x = rawPts[i][0] * scale;
    const y = rawPts[i][1] * scale;
    if (i === 0) shape.moveTo(x, y);
    else shape.lineTo(x, y);
  }
  shape.closePath();
  return shape;
}

/**
 * Build a tapered 3D velocity-arc orbit tube in TubeAPI Slate Blue tones.
 */
function createOrbitArcMesh(THREE, radius, arcRad, startAngle, colorHex, thickness = 0.038) {
  const pts = [];
  const segs = 48;
  for (let i = 0; i <= segs; i++) {
    const u = i / segs;
    const a = startAngle + u * arcRad;
    pts.push(new THREE.Vector3(Math.cos(a) * radius, Math.sin(a) * radius, 0));
  }
  const curve = new THREE.CatmullRomCurve3(pts);
  const geo = new THREE.TubeGeometry(curve, 56, thickness, 12, false);
  const mat = new THREE.MeshStandardMaterial({
    color: colorHex,
    metalness: 0.76,
    roughness: 0.24,
    envMapIntensity: 1.25,
  });
  return new THREE.Mesh(geo, mat);
}

/**
 * Compute crisp beat micro-pulse envelope (0..1) around a given beat local timestamp.
 */
function beatPulse(t, beatT, decay = 0.28) {
  const dt = t - beatT;
  if (dt < 0 || dt > decay) return 0;
  const u = dt / decay;
  return Math.sin(Math.min(1, u * 4.0) * Math.PI * 0.5) * Math.pow(1 - u, 2.2);
}

export function createScene(THREE, canvas, width, height, options = {}) {
  const tokens = getThemeTokens("light");
  const isVertical = height > width;
  const duration = options.duration ?? 2.74;
  const beatTimes = options.beatLocalTimes ?? [1.138, 1.695];

  const renderer = createStudioRenderer(THREE, canvas, width, height, {
    exposure: options.exposure ?? 1.08,
  });

  const scene = new THREE.Scene();
  const env = createStudioEnvironment(THREE, renderer, { theme: "light" });
  scene.environment = env.texture;
  scene.environmentIntensity = 1.0;

  addStudioLighting(THREE, scene, {
    theme: "light",
    keyIntensity: 2.3,
    rimIntensity: 1.65,
    fillIntensity: 0.95,
    hemiIntensity: 1.15,
  });

  const aspect = width / Math.max(1, height);
  const camera = new THREE.PerspectiveCamera(isVertical ? 34 : 32, aspect, 0.1, 80);

  // Place monolith cleanly in the upper ~40% of the canvas so lockup text below has huge breathing room
  const baseCamZ = options.cameraZ ?? (isVertical ? 9.6 : 7.35);
  const targetY = options.targetY ?? (isVertical ? -1.48 : -1.16);
  const camY = options.camY ?? (isVertical ? 0.52 : 0.42);

  const brushedTex = createBrushedMetalTexture(THREE, 719, 512);
  const gridTex = createArchitecturalGridTexture(THREE, {
    size: 512,
    cells: 12,
    majorColor: "rgba(79, 103, 130, 0.20)",
    lineColor: "rgba(79, 103, 130, 0.08)",
    crossColor: "rgba(34, 48, 63, 0.34)",
  });
  const shadowTex = createContactShadowTexture(THREE, 256, true);
  const haloTex = createRadialGlowTexture(
    THREE,
    "rgba(79, 103, 130, 0.46)",
    "rgba(122, 148, 176, 0.18)",
    "rgba(195, 208, 222, 0)",
    256
  );

  const stageGroup = new THREE.Group();
  scene.add(stageGroup);

  // Subtle architectural reticle disc & soft neutral floor shadow directly beneath monolith
  const floorGrid = new THREE.Mesh(
    new THREE.PlaneGeometry(4.6, 4.6),
    new THREE.MeshBasicMaterial({
      map: gridTex,
      transparent: true,
      opacity: 0.52,
      depthWrite: false,
    })
  );
  floorGrid.rotation.x = -Math.PI * 0.5;
  floorGrid.position.y = -1.72;
  stageGroup.add(floorGrid);

  const contactShadow = new THREE.Mesh(
    new THREE.PlaneGeometry(3.5, 3.5),
    new THREE.MeshBasicMaterial({
      map: shadowTex,
      transparent: true,
      opacity: 0.72,
      depthWrite: false,
    })
  );
  contactShadow.rotation.x = -Math.PI * 0.5;
  contactShadow.position.y = -1.70;
  stageGroup.add(contactShadow);

  // Hero assembly group (receives gentle 3/4 rotation + beat pulses)
  const monolithRoot = new THREE.Group();
  stageGroup.add(monolithRoot);

  // 1. Machined Deep Slate-Blue Steel Cursor Monolith
  const cursorGroup = new THREE.Group();
  // Slight natural pointer cant so it looks iconic, not vertical-stiff
  cursorGroup.rotation.z = 0.06;
  monolithRoot.add(cursorGroup);

  const bodyShape = createCursorArrowShape(THREE, 0.92);
  const bodyGeo = new THREE.ExtrudeGeometry(bodyShape, {
    depth: 0.28,
    bevelEnabled: true,
    bevelThickness: 0.055,
    bevelSize: 0.045,
    bevelSegments: 5,
    steps: 1,
    curveSegments: 16,
  });
  bodyGeo.center();

  const bodyMat = new THREE.MeshPhysicalMaterial({
    color: tokens.slateDarkest, // #22303F
    metalness: 0.82,
    roughness: 0.28,
    clearcoat: 0.55,
    clearcoatRoughness: 0.16,
    bumpMap: brushedTex,
    bumpScale: 0.008,
    envMapIntensity: 1.35,
  });
  const cursorMesh = new THREE.Mesh(bodyGeo, bodyMat);
  cursorGroup.add(cursorMesh);

  // Crisp machined chamfer edge highlight lines
  const cursorEdgeGeo = new THREE.EdgesGeometry(bodyGeo, 24);
  const cursorEdgeMat = new THREE.LineBasicMaterial({
    color: tokens.slateLight, // #A3B6CB
    transparent: true,
    opacity: 0.62,
  });
  const cursorEdges = new THREE.LineSegments(cursorEdgeGeo, cursorEdgeMat);
  cursorGroup.add(cursorEdges);

  // Raised machined Slate-Ink front & back inlay plate for tactile 3D relief
  const facetShape = createInnerFacetShape(THREE, 0.88);
  const facetGeo = new THREE.ExtrudeGeometry(facetShape, {
    depth: 0.04,
    bevelEnabled: true,
    bevelThickness: 0.015,
    bevelSize: 0.015,
    bevelSegments: 3,
  });
  facetGeo.center();

  const facetMat = new THREE.MeshPhysicalMaterial({
    color: tokens.slateInk, // #4F6782
    metalness: 0.72,
    roughness: 0.22,
    clearcoat: 0.85,
    clearcoatRoughness: 0.10,
    bumpMap: brushedTex,
    bumpScale: 0.004,
    envMapIntensity: 1.4,
  });

  const frontFacet = new THREE.Mesh(facetGeo, facetMat);
  frontFacet.position.set(-0.04, 0.08, 0.195);
  cursorGroup.add(frontFacet);

  const backFacet = new THREE.Mesh(facetGeo, facetMat);
  backFacet.position.set(-0.04, 0.08, -0.195);
  cursorGroup.add(backFacet);

  // 2. Outer Architectural Slate-Ink Gyroscope Orbit Ring
  const outerRingGroup = new THREE.Group();
  outerRingGroup.rotation.set(0.46, -0.28, 0.18);
  monolithRoot.add(outerRingGroup);

  const outerRingMat = new THREE.MeshStandardMaterial({
    color: tokens.slateInk, // #4F6782
    metalness: 0.84,
    roughness: 0.26,
    bumpMap: brushedTex,
    bumpScale: 0.005,
    envMapIntensity: 1.3,
  });
  const outerRing = new THREE.Mesh(new THREE.TorusGeometry(1.78, 0.032, 18, 96), outerRingMat);
  outerRingGroup.add(outerRing);

  // Precision quadrant calibration ticks on outer ring
  const tickGeo = new THREE.BoxGeometry(0.14, 0.026, 0.048);
  const tickMat = new THREE.MeshStandardMaterial({
    color: tokens.slateDarkest,
    metalness: 0.86,
    roughness: 0.24,
  });
  for (let q = 0; q < 4; q++) {
    const a = (q * Math.PI) / 2;
    const tick = new THREE.Mesh(tickGeo, tickMat);
    tick.position.set(Math.cos(a) * 1.78, Math.sin(a) * 1.78, 0);
    tick.rotation.z = a;
    outerRingGroup.add(tick);
  }

  // Orbiting velocity arc & machined Slate-Blue comet pip riding the outer ring
  const orbitArcPivot = new THREE.Group();
  outerRingGroup.add(orbitArcPivot);

  const arcTail = createOrbitArcMesh(THREE, 1.78, 0.88, -0.88, tokens.slatePale, 0.036);
  const arcMid = createOrbitArcMesh(THREE, 1.78, 0.56, -0.56, tokens.slateMain, 0.044);
  const arcHead = createOrbitArcMesh(THREE, 1.78, 0.28, -0.28, tokens.slateDarkest, 0.052);
  orbitArcPivot.add(arcTail, arcMid, arcHead);

  const pipMat = new THREE.MeshPhysicalMaterial({
    color: tokens.slateDarkest,
    metalness: 0.88,
    roughness: 0.16,
    clearcoat: 1.0,
    clearcoatRoughness: 0.08,
    envMapIntensity: 1.5,
  });
  const orbitPip = new THREE.Mesh(new THREE.SphereGeometry(0.095, 24, 24), pipMat);
  orbitPip.position.set(1.78, 0, 0);
  orbitArcPivot.add(orbitPip);

  const pipHalo = new THREE.Sprite(createHaloSpriteMaterial(THREE, haloTex, true, 0.62));
  pipHalo.scale.set(0.55, 0.55, 1);
  pipHalo.position.set(1.78, 0, 0);
  orbitArcPivot.add(pipHalo);

  // 3. Inner Counter-Tilted Anodized Silver-Slate Precision Ring
  const innerRingGroup = new THREE.Group();
  innerRingGroup.rotation.set(-0.62, 0.44, -0.24);
  monolithRoot.add(innerRingGroup);

  const innerRingMat = new THREE.MeshStandardMaterial({
    color: tokens.slateLight, // #A3B6CB
    metalness: 0.88,
    roughness: 0.22,
    envMapIntensity: 1.35,
  });
  const innerRing = new THREE.Mesh(new THREE.TorusGeometry(1.42, 0.020, 16, 84), innerRingMat);
  innerRingGroup.add(innerRing);

  const innerPip = new THREE.Mesh(
    new THREE.OctahedronGeometry(0.068, 0),
    new THREE.MeshStandardMaterial({
      color: tokens.slateInk,
      metalness: 0.82,
      roughness: 0.22,
    })
  );
  innerPip.position.set(-1.42, 0, 0);
  innerRingGroup.add(innerPip);

  // 4. Subtle gallery ambient Slate-Blue depth halo behind the monolith
  const coreHalo = new THREE.Sprite(createHaloSpriteMaterial(THREE, haloTex, true, 0.42));
  coreHalo.scale.set(4.6, 4.6, 1);
  coreHalo.position.set(0, 0.05, -0.65);
  monolithRoot.add(coreHalo);

  function renderAt(rawLocalT) {
    const t = Math.max(0, Math.min(duration, Number.isFinite(rawLocalT) ? rawLocalT : 0));
    const uAll = clamp01(t / Math.max(0.001, duration));
    const introU = easeOutCubic(clamp01(t / 0.52));

    // Beat micro-pulses at 19.598s (localT 1.138) and 20.155s (localT 1.695)
    let pulse = 0;
    for (let i = 0; i < beatTimes.length; i++) {
      pulse = Math.max(pulse, beatPulse(t, beatTimes[i], 0.30));
    }

    // Heroic 3/4 yaw sweep: -28 deg -> +18 deg (ALWAYS faces camera cleanly, NEVER edge-on!)
    const yawIntro = lerp(-0.52, -0.26, introU);
    const yawGlide = lerp(0.0, 0.56, smoothstep(0.0, 1.0, uAll));
    const totalYaw = yawIntro + yawGlide;

    // Sculptural subtle hover & entry lift
    const hoverY = Math.sin(t * 2.15) * 0.055;
    const entryY = lerp(-0.24, 0.0, introU);
    monolithRoot.position.set(0, entryY + hoverY, 0);

    // Subtle crisp scale entry + beat impulse
    const baseScale = lerp(0.86, 1.0, introU) * (1.0 + pulse * 0.048);
    monolithRoot.scale.setScalar(baseScale);

    // Cursor core stays cleanly readable in 3/4 view
    cursorGroup.rotation.y = totalYaw;
    cursorGroup.rotation.x = lerp(0.20, 0.10, uAll) + Math.cos(t * 1.7) * 0.03;

    // Rings rotate gracefully around the monolith with crisp mechanical precision
    outerRingGroup.rotation.y = -0.28 + t * 0.24;
    outerRingGroup.rotation.x = 0.48 + Math.sin(t * 1.1) * 0.06;
    orbitArcPivot.rotation.z = 0.72 + t * 1.42 + pulse * 0.08;

    innerRingGroup.rotation.y = 0.44 - t * 0.36;
    innerRingGroup.rotation.x = -0.58 + Math.cos(t * 1.3) * 0.06;
    innerRingGroup.rotation.z = -0.24 + t * 0.65;

    // Ground shadow tracks hover subtly
    const shadowScale = 1.0 - hoverY * 0.45 + pulse * 0.04;
    contactShadow.scale.set(shadowScale, shadowScale, 1);
    floorGrid.rotation.z = t * 0.05;

    // Specular reflection sweep across brushed Slate steel
    setEnvironmentSweep(scene, 0.35 + t * 0.42, 0.06);

    // Smooth subtle cinematic push-in on camera
    const camZ = lerp(baseCamZ + 0.35, baseCamZ - 0.15, uAll);
    camera.position.set(0, camY, camZ);
    camera.lookAt(0, targetY, 0);

    renderer.render(scene, camera);
  }

  function dispose() {
    disposeStudioScene(scene, renderer, [env.envRT, env.sourceTexture, brushedTex, gridTex, shadowTex, haloTex]);
  }

  return { renderAt, dispose };
}
