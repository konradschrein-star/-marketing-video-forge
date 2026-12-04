/**
 * scene_krwl_globe.js
 * Act 5 Finale 3D Crest — Brushed Slate-Blue Geometric Wireframe Globe & Node Constellation.
 *
 * Reuses `_three_studio.js` daylight softbox PMREM studio lighting, brushed metal texture,
 * architectural floor grid, soft neutral contact shadow, and `preserveDrawingBuffer: true`.
 *
 * STRICT SWISS MONOGRAPH PALETTE (TubeAPI Look B Light):
 *   Gallery White / Crystal: #FCFCFC, #FFFFFF, #EEF2F6
 *   Slate Blue Steel ONLY:   #22303F, #4F6782, #7A94B0, #A3B6CB, #C3D0DE
 *   ZERO red, ZERO yellow, ZERO green, ZERO neon.
 *
 * 100% deterministic: zero Math.random(), Date.now(), performance.now(), or rAF loops.
 */

import {
  getThemeTokens,
  mulberry32,
  clamp,
  clamp01,
  lerp,
  smoothstep,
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
 * Generate N deterministically balanced points on a sphere (Golden-Angle Fibonacci spiral).
 */
function fibonacciSpherePoints(THREE, count, radius) {
  const pts = [];
  const goldenAngle = Math.PI * (3 - Math.sqrt(5));
  for (let i = 0; i < count; i++) {
    const y = 1 - (i / Math.max(1, count - 1)) * 2;
    // Keep nodes cleanly off the extreme north/south poles for clean wireframe clarity
    const clampedY = y * 0.84;
    const r = Math.sqrt(Math.max(0.0001, 1 - clampedY * clampedY));
    const theta = goldenAngle * i;
    pts.push(
      new THREE.Vector3(
        Math.cos(theta) * r * radius,
        clampedY * radius,
        Math.sin(theta) * r * radius
      )
    );
  }
  return pts;
}

export function createKrwlGlobeScene(THREE, canvas, width, height, options = {}) {
  const theme = options.theme ?? "light";
  const tokens = getThemeTokens(theme);
  const duration = Math.max(1.0, options.duration ?? 8.4);
  const seed = options.seed ?? 20261204;
  const camOffset = options.cameraOffset ?? [0, 0, 0];
  const rng = mulberry32(seed);

  const renderer = createStudioRenderer(THREE, canvas, width, height, {
    exposure: options.exposure ?? 1.08,
  });
  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(34, width / height, 0.1, 120);

  const studioEnv = createStudioEnvironment(THREE, renderer, { theme });
  scene.environment = studioEnv.texture;
  if ("environmentIntensity" in scene) {
    scene.environmentIntensity = tokens.envIntensity;
  }
  const lights = addStudioLighting(THREE, scene, { theme });

  const sweepLight = new THREE.PointLight(0xffffff, 11.0, 18, 1.4);
  sweepLight.position.set(-4.5, 2.4, 4.8);
  scene.add(sweepLight);

  const brushedTex = createBrushedMetalTexture(THREE, seed + 17);
  const gridTex = createArchitecturalGridTexture(THREE, {
    cells: 16,
    majorColor: tokens.gridMajorRgba,
    lineColor: tokens.gridMinorRgba,
    crossColor: tokens.gridCrossRgba,
  });
  const contactTex = createContactShadowTexture(THREE, 256, true);

  // Subtle architectural gallery floor + soft contact shadow beneath floating globe
  const floorGrid = new THREE.Mesh(
    new THREE.PlaneGeometry(13.0, 10.0),
    new THREE.MeshBasicMaterial({
      map: gridTex,
      transparent: true,
      opacity: 0.44,
      depthWrite: false,
    })
  );
  floorGrid.rotation.x = -Math.PI * 0.5;
  floorGrid.position.y = -2.35;
  scene.add(floorGrid);

  const floorShadow = new THREE.Mesh(
    new THREE.PlaneGeometry(6.0, 6.0),
    new THREE.MeshBasicMaterial({
      map: contactTex,
      transparent: true,
      opacity: 0.72,
      depthWrite: false,
    })
  );
  floorShadow.rotation.x = -Math.PI * 0.5;
  floorShadow.position.y = -2.33;
  scene.add(floorShadow);

  // =========================================================================
  // HERO BRUSHED SLATE-BLUE ARCHITECTURAL WIREFRAME GLOBE + NODE CONSTELLATION
  // =========================================================================
  const crestRoot = new THREE.Group();
  scene.add(crestRoot);

  const globeGroup = new THREE.Group();
  // Classic 18° architectural axial tilt
  globeGroup.rotation.z = -0.26;
  globeGroup.rotation.x = 0.16;
  crestRoot.add(globeGroup);

  const R = 1.46;

  // 1. Translucent Frosted Crystal Core Sphere (gives crisp physical depth on white)
  const coreSphere = new THREE.Mesh(
    new THREE.SphereGeometry(R * 0.96, 48, 36),
    new THREE.MeshPhysicalMaterial({
      color: 0xeef2f6,
      metalness: 0.08,
      roughness: 0.24,
      transparent: true,
      opacity: 0.76,
      clearcoat: 1.0,
      clearcoatRoughness: 0.14,
      envMapIntensity: 1.28,
    })
  );
  globeGroup.add(coreSphere);

  // 2. Crisp Geodesic Wireframe Mesh Overlay (Slate Blue Main)
  const icoGeo = new THREE.IcosahedronGeometry(R * 1.005, 2);
  const geodesicLines = new THREE.LineSegments(
    new THREE.EdgesGeometry(icoGeo, 1),
    new THREE.LineBasicMaterial({
      color: tokens.slateMain,
      transparent: true,
      opacity: 0.42,
    })
  );
  globeGroup.add(geodesicLines);

  // 3. Machined Brushed Slate-Blue Steel Meridian & Latitude Rings
  const brushedDarkMat = new THREE.MeshPhysicalMaterial({
    color: tokens.slateDarkest,
    metalness: 0.80,
    roughness: 0.30,
    bumpMap: brushedTex,
    bumpScale: 0.010,
    clearcoat: 0.78,
    clearcoatRoughness: 0.15,
    envMapIntensity: 1.48,
  });

  const brushedMidMat = new THREE.MeshPhysicalMaterial({
    color: tokens.slateInk,
    metalness: 0.74,
    roughness: 0.32,
    bumpMap: brushedTex,
    bumpScale: 0.008,
    clearcoat: 0.65,
    envMapIntensity: 1.35,
  });

  // 6 Meridian Rings (every 30 deg)
  for (let i = 0; i < 6; i++) {
    const tube = i % 2 === 0 ? 0.022 : 0.013;
    const ring = new THREE.Mesh(
      new THREE.TorusGeometry(R, tube, 14, 96),
      i % 2 === 0 ? brushedDarkMat : brushedMidMat
    );
    ring.rotation.y = (i / 6) * Math.PI;
    globeGroup.add(ring);
  }

  // Equator + 4 Parallel Latitude Rings (+/- 28°, +/- 56°)
  const latAngles = [0, 28, -28, 56, -56];
  for (const deg of latAngles) {
    const rad = (deg * Math.PI) / 180;
    const latR = Math.cos(rad) * R;
    const latY = Math.sin(rad) * R;
    const isEq = deg === 0;
    const latMesh = new THREE.Mesh(
      new THREE.TorusGeometry(latR, isEq ? 0.026 : 0.013, 14, 96),
      isEq ? brushedDarkMat : brushedMidMat
    );
    latMesh.rotation.x = Math.PI * 0.5;
    latMesh.position.y = latY;
    globeGroup.add(latMesh);
  }

  // 4. 28 Surface Business/City Nodes + Silver Precision Collars
  const nodePts = fibonacciSpherePoints(THREE, 28, R + 0.025);
  const nodeGeo = new THREE.SphereGeometry(0.052, 16, 16);
  const collarGeo = new THREE.TorusGeometry(0.082, 0.011, 8, 24);
  const collarMat = new THREE.MeshStandardMaterial({
    color: tokens.porcelainBright,
    metalness: 0.82,
    roughness: 0.24,
  });

  const nodes = [];
  const upVec = new THREE.Vector3(0, 0, 1);
  for (let i = 0; i < nodePts.length; i++) {
    const pt = nodePts[i];
    const nGroup = new THREE.Group();
    nGroup.position.copy(pt);
    const normal = pt.clone().normalize();
    nGroup.quaternion.setFromUnitVectors(upVec, normal);

    const sphere = new THREE.Mesh(nodeGeo, i % 3 === 0 ? brushedDarkMat : brushedMidMat);
    nGroup.add(sphere);

    if (i % 2 === 0) {
      const collar = new THREE.Mesh(collarGeo, collarMat);
      nGroup.add(collar);
    }

    globeGroup.add(nGroup);
    nodes.push({ group: nGroup, phase: i * 0.24, index: i });
  }

  // 5. 18 Great-Circle Elevated Crawler Arcs + 36 Gliding Discovery Beads
  const arcs = [];
  const usedPairs = new Set();
  for (let i = 0; i < nodePts.length && arcs.length < 18; i++) {
    // Pair each node with a medium-distance neighbor for balanced global arcs
    let bestJ = -1;
    let bestScore = Infinity;
    for (let j = i + 1; j < nodePts.length; j++) {
      const d = nodePts[i].distanceTo(nodePts[j]);
      if (d > R * 0.85 && d < R * 1.55) {
        const key = `${i}-${j}`;
        if (!usedPairs.has(key)) {
          const score = Math.abs(d - R * 1.18) + rng() * 0.25;
          if (score < bestScore) {
            bestScore = score;
            bestJ = j;
          }
        }
      }
    }
    if (bestJ >= 0) {
      usedPairs.add(`${i}-${bestJ}`);
      const p0 = nodePts[i];
      const p2 = nodePts[bestJ];
      const mid = p0.clone().add(p2).multiplyScalar(0.5).normalize().multiplyScalar(R * 1.24);
      const curve = new THREE.QuadraticBezierCurve3(p0, mid, p2);
      const lineGeo = new THREE.BufferGeometry().setFromPoints(curve.getPoints(32));
      const lineMat = new THREE.LineBasicMaterial({
        color: arcs.length % 2 === 0 ? tokens.slateInk : tokens.slateMain,
        transparent: true,
        opacity: 0.72,
      });
      const line = new THREE.Line(lineGeo, lineMat);
      globeGroup.add(line);
      arcs.push({ curve, line, mat: lineMat });
    }
  }

  const packetCount = arcs.length * 2;
  const packetGeo = new THREE.SphereGeometry(0.036, 12, 12);
  const packetInstanced = new THREE.InstancedMesh(
    packetGeo,
    new THREE.MeshPhysicalMaterial({
      color: tokens.slateDarkest,
      metalness: 0.78,
      roughness: 0.22,
      clearcoat: 1.0,
    }),
    packetCount
  );
  const packetMeta = [];
  for (let i = 0; i < packetCount; i++) {
    packetMeta.push({
      arcIdx: i % arcs.length,
      offset: (Math.floor(i / arcs.length) * 0.5 + rng() * 0.22) % 1.0,
      speed: 0.26 + (i % 3) * 0.04,
    });
  }
  globeGroup.add(packetInstanced);

  // 6. Signature Framed Architectural Outer Bezel Rings + Orbiting Precision Pip
  const bezelGroup = new THREE.Group();
  crestRoot.add(bezelGroup);

  const outerRing = new THREE.Mesh(
    new THREE.TorusGeometry(2.04, 0.030, 16, 112),
    new THREE.MeshStandardMaterial({
      color: tokens.slatePale,
      metalness: 0.68,
      roughness: 0.34,
      transparent: true,
      opacity: 0.94,
    })
  );
  outerRing.position.z = -0.14;
  bezelGroup.add(outerRing);

  const innerRing = new THREE.Mesh(
    new THREE.TorusGeometry(1.88, 0.012, 10, 112),
    new THREE.MeshBasicMaterial({
      color: tokens.slateMain,
      transparent: true,
      opacity: 0.58,
    })
  );
  innerRing.position.z = -0.14;
  bezelGroup.add(innerRing);

  // Polished Slate-Blue & Silver Precision Pip orbiting the bezel
  const pipGroup = new THREE.Group();
  const pipCore = new THREE.Mesh(
    new THREE.SphereGeometry(0.058, 18, 18),
    brushedDarkMat
  );
  pipGroup.add(pipCore);
  const pipRing = new THREE.Mesh(
    new THREE.TorusGeometry(0.092, 0.013, 10, 28),
    collarMat
  );
  pipGroup.add(pipRing);
  bezelGroup.add(pipGroup);

  const camKeyframes = [
    { t: 0.0, pos: [-1.45, 0.55, 8.6], target: [0, 0, 0], fov: 35, roll: 0 },
    { t: duration * 0.52, pos: [0.18, 0.20, 7.65], target: [0, 0, 0], fov: 34, roll: 0 },
    { t: duration, pos: [0.85, 0.26, 7.90], target: [0, 0, 0], fov: 34, roll: 0 },
  ];

  const dummy = new THREE.Object3D();
  const tmpPt = new THREE.Vector3();

  function renderFrame(t) {
    const clampedT = clamp(t, 0, duration + 2);
    const introU = easeOutCubic(smoothstep(0.0, 1.25, clampedT));
    const sweepPhase = clampedT / duration;

    applyCameraKeyframes(THREE, camera, camKeyframes, clampedT);
    camera.position.x += camOffset[0];
    camera.position.y += camOffset[1];
    camera.position.z += camOffset[2];
    camera.lookAt(0, options.lookAtY ?? -0.04, 0);

    setEnvironmentSweep(scene, clampedT * 0.28 + sweepPhase * 1.15, 0.05);
    sweepLight.position.set(
      lerp(-5.0, 5.0, sweepPhase),
      2.2 + Math.sin(sweepPhase * Math.PI) * 1.0,
      4.6
    );
    lights.key.position.x = lerp(6.0, 9.2, sweepPhase);

    // Hero scale-in & steady museum sculpture rotation
    crestRoot.scale.setScalar(lerp(0.84, 1.0, introU));
    crestRoot.position.y = Math.sin(clampedT * 1.05) * 0.045;

    // Globe spins gracefully along its tilted polar axis
    globeGroup.rotation.y = -0.45 + clampedT * 0.26;

    // Gentle node breathing pulses
    for (let i = 0; i < nodes.length; i++) {
      const n = nodes[i];
      const pulse = 1.0 + Math.max(0, Math.sin(clampedT * 2.2 - n.phase)) * 0.22;
      n.group.scale.setScalar(pulse * introU);
    }

    // Gliding crawler packets along great-circle arcs
    for (let i = 0; i < packetCount; i++) {
      const pm = packetMeta[i];
      const u = (pm.offset + clampedT * pm.speed) % 1.0;
      arcs[pm.arcIdx].curve.getPoint(u, tmpPt);
      dummy.position.copy(tmpPt);
      const env = Math.sin(u * Math.PI) * introU;
      dummy.scale.setScalar(Math.max(0.001, env * 1.12));
      dummy.updateMatrix();
      packetInstanced.setMatrixAt(i, dummy.matrix);
    }
    packetInstanced.instanceMatrix.needsUpdate = true;

    // Architectural outer bezel rings + orbiting precision pip
    outerRing.scale.setScalar(0.88 + 0.12 * introU);
    outerRing.rotation.z = clampedT * 0.12;
    innerRing.rotation.z = -clampedT * 0.18;
    const pipAng = -Math.PI * 0.22 + clampedT * 0.22;
    pipGroup.position.set(Math.cos(pipAng) * 2.04, Math.sin(pipAng) * 2.04, -0.10);

    // Subtle final-chord architectural shimmer near t=7.35s (global 30.95s)
    const chordDist = Math.abs(clampedT - 7.35);
    const chordBoost = Math.exp(-(chordDist * chordDist) / 0.14);
    bezelGroup.scale.setScalar(1.0 + chordBoost * 0.025);

    renderer.render(scene, camera);
  }

  function dispose() {
    disposeStudioScene(scene, renderer, [studioEnv.envRT, studioEnv.sourceTexture]);
  }

  return { renderAt: renderFrame, dispose };
}
