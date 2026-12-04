/**
 * scene_fleet_constellation.js
 * Module 4 — 3D Plane-to-Node Fleet Constellation + Hero 3D Brushed Slate-Blue Steel Brand Monolith.
 *
 * STRICT TUBEAPI MONOCHROME + SLATE BLUE PALETTE (zero red, zero yellow/ochre, zero green):
 *  - Central Control Plane Core with 3 counter-rotating machined gyroscope rings strictly
 *    in TubeAPI Slate Blue & Silver (`#22303F`, `#4F6782`, `#A3B6CB`).
 *  - 5 Orbiting Isolated Channel/Node Glass Pods (`CH-01..CH-05`) in matte porcelain &
 *    frosted crystal glass, each wrapped in its own brushed Slate-Blue & silver 1:1 Proxy
 *    Halo Ring, streaming strictly outbound-only Slate-Blue (`#4F6782`) telemetry chevrons.
 *  - Seamless `monolithReveal` transition into:
 *      - `emblem: 'tubeapi_crest'` (default): Official TubeAPI 4-quadrant interlocking Star
 *        Crest (`brands/tubeapi/brand.json`) extruded in beveled brushed deep Slate-Blue steel
 *        (`#22303F`) framed by dual brushed-slate architectural rings + polished Slate Blue &
 *        silver-white orbiting pip!
 *      - `emblem: 'uploader_stack'`: Exact 3-bar beveled squircle Uploader mark (`favicon.svg`).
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
  easeInOutCubic,
  easeOutBack,
  createStudioRenderer,
  createStudioEnvironment,
  addStudioLighting,
  createRadialGlowTexture,
  createHaloSpriteMaterial,
  createContactShadowTexture,
  createBrushedMetalTexture,
  createArchitecturalGridTexture,
  createRoundedRectShape,
  createCapsuleBarShape,
  createTubeAPICrestShapes,
  applyCameraKeyframes,
  setEnvironmentSweep,
  disposeStudioScene,
} from "./_three_studio.js";

/**
 * Isolated Dieter-Rams Channel/Node Glass Pod (`CH-01..CH-05`) with 1:1 Slate-Blue Proxy Halo.
 */
function createChannelPod(THREE, tokens, brushedTex, podIndex) {
  const podGroup = new THREE.Group();

  const capMat = new THREE.MeshStandardMaterial({
    color: tokens.isLight ? tokens.porcelainBright : tokens.porcelainBright,
    metalness: tokens.isLight ? 0.2 : 0.72,
    roughness: 0.36,
    bumpMap: brushedTex,
    bumpScale: 0.005,
    envMapIntensity: 1.05,
  });
  const topCap = new THREE.Mesh(new THREE.CylinderGeometry(0.24, 0.28, 0.14, 24), capMat);
  topCap.position.y = 0.32;
  podGroup.add(topCap);

  const botCap = new THREE.Mesh(new THREE.CylinderGeometry(0.28, 0.24, 0.14, 24), capMat);
  botCap.position.y = -0.32;
  podGroup.add(botCap);

  const glassBody = new THREE.Mesh(
    new THREE.CylinderGeometry(0.27, 0.27, 0.5, 24),
    new THREE.MeshPhysicalMaterial({
      color: tokens.glassColor,
      roughness: 0.22,
      metalness: 0.08,
      transparent: true,
      opacity: tokens.isLight ? 0.68 : 0.52,
      clearcoat: 1.0,
      clearcoatRoughness: 0.12,
      envMapIntensity: 1.35,
    })
  );
  podGroup.add(glassBody);

  // Inner TubeAPI Slate Blue core (zero green!)
  const innerCore = new THREE.Mesh(
    new THREE.OctahedronGeometry(0.145, 0),
    new THREE.MeshStandardMaterial({
      color: podIndex % 2 === 0 ? tokens.slateInk : tokens.slateMain,
      metalness: 0.62,
      roughness: 0.26,
    })
  );
  podGroup.add(innerCore);

  const collarMat = new THREE.MeshStandardMaterial({
    color: tokens.slateDarkest,
    metalness: 0.78,
    roughness: 0.34,
  });
  const topCollar = new THREE.Mesh(new THREE.TorusGeometry(0.275, 0.018, 10, 32), collarMat);
  topCollar.rotation.x = Math.PI * 0.5;
  topCollar.position.y = 0.25;
  podGroup.add(topCollar);

  const botCollar = new THREE.Mesh(new THREE.TorusGeometry(0.275, 0.018, 10, 32), collarMat);
  botCollar.rotation.x = Math.PI * 0.5;
  botCollar.position.y = -0.25;
  podGroup.add(botCollar);

  // Dedicated 1:1 Isolated Brushed Slate-Blue & Silver Proxy Halo Ring
  const proxyHaloGroup = new THREE.Group();
  const proxyHalo = new THREE.Mesh(
    new THREE.TorusGeometry(0.56, 0.022, 12, 48),
    new THREE.MeshStandardMaterial({
      color: tokens.slateInk,
      metalness: 0.74,
      roughness: 0.32,
    })
  );
  proxyHalo.rotation.x = Math.PI * 0.5;
  proxyHaloGroup.add(proxyHalo);

  const proxyAccent = new THREE.Mesh(
    new THREE.TorusGeometry(0.61, 0.011, 8, 48),
    new THREE.MeshBasicMaterial({
      color: tokens.slateLight,
      transparent: true,
      opacity: 0.78,
    })
  );
  proxyAccent.rotation.x = Math.PI * 0.5;
  proxyHaloGroup.add(proxyAccent);

  // Polished Slate-Blue & silver proxy lock bead orbiting this pod
  const proxyNode = new THREE.Mesh(
    new THREE.SphereGeometry(0.052, 12, 12),
    new THREE.MeshStandardMaterial({
      color: tokens.slateDarkest,
      metalness: 0.75,
      roughness: 0.22,
    })
  );
  proxyNode.position.set(0.56, 0, 0);
  proxyHaloGroup.add(proxyNode);

  proxyHaloGroup.rotation.set(0.32 * (podIndex % 2 === 0 ? 1 : -1), 0, 0.24 * (podIndex - 2) * 0.4);
  podGroup.add(proxyHaloGroup);

  return { podGroup, innerCore, proxyHaloGroup, proxyNode };
}

/**
 * Hero 3D TubeAPI 4-Quadrant Interlocking Star Crest Monolith (Brushed Slate-Blue Steel + Silver).
 */
function createTubeAPICrestMonolith(THREE, tokens, brushedTex) {
  const group = new THREE.Group();
  const shapes = createTubeAPICrestShapes(THREE, 3.25);

  const crestMat = new THREE.MeshPhysicalMaterial({
    color: tokens.isLight ? tokens.slateDarkest : tokens.porcelainBright,
    metalness: 0.78,
    roughness: 0.32,
    bumpMap: brushedTex,
    bumpScale: 0.011,
    clearcoat: 0.76,
    clearcoatRoughness: 0.16,
    envMapIntensity: 1.48,
  });

  const crestEdgeMat = new THREE.LineBasicMaterial({
    color: tokens.isLight ? tokens.slateMain : tokens.slateLight,
    transparent: true,
    opacity: 0.72,
  });

  const quadDirs = [
    new THREE.Vector3(1, 1, 0).normalize(),
    new THREE.Vector3(-1, 1, 0).normalize(),
    new THREE.Vector3(1, -1, 0).normalize(),
    new THREE.Vector3(-1, -1, 0).normalize(),
  ];

  const quadrants = [];
  for (let i = 0; i < shapes.length; i++) {
    const geo = new THREE.ExtrudeGeometry(shapes[i], {
      depth: 0.24,
      bevelEnabled: true,
      bevelSegments: 4,
      steps: 1,
      bevelSize: 0.028,
      bevelThickness: 0.028,
      curveSegments: 12,
    });
    geo.translate(0, 0, -0.12);

    const qGroup = new THREE.Group();
    qGroup.add(new THREE.Mesh(geo, crestMat));
    qGroup.add(new THREE.LineSegments(new THREE.EdgesGeometry(geo, 22), crestEdgeMat));
    group.add(qGroup);

    quadrants.push({ group: qGroup, dir: quadDirs[i], index: i });
  }

  const haloRingMat = new THREE.MeshStandardMaterial({
    color: tokens.isLight ? tokens.slatePale : tokens.slateInk,
    metalness: 0.68,
    roughness: 0.36,
    transparent: true,
    opacity: 0.92,
  });
  const outerRing = new THREE.Mesh(new THREE.TorusGeometry(1.98, 0.032, 16, 96), haloRingMat);
  outerRing.position.z = -0.18;
  group.add(outerRing);

  const innerRing = new THREE.Mesh(
    new THREE.TorusGeometry(1.82, 0.012, 10, 96),
    new THREE.MeshBasicMaterial({
      color: tokens.slateMain,
      transparent: true,
      opacity: 0.6,
    })
  );
  innerRing.position.z = -0.18;
  group.add(innerRing);

  // Polished Signature Slate-Blue & Silver Precision Pip (ZERO green!)
  const pipGroup = new THREE.Group();
  const statusPip = new THREE.Mesh(
    new THREE.SphereGeometry(0.056, 18, 18),
    new THREE.MeshPhysicalMaterial({
      color: tokens.slateInk,
      metalness: 0.72,
      roughness: 0.22,
      clearcoat: 1.0,
      clearcoatRoughness: 0.1,
    })
  );
  pipGroup.add(statusPip);
  const pipCollar = new THREE.Mesh(
    new THREE.TorusGeometry(0.088, 0.012, 10, 28),
    new THREE.MeshStandardMaterial({
      color: tokens.porcelainBright,
      metalness: 0.8,
      roughness: 0.25,
    })
  );
  pipGroup.add(pipCollar);
  pipGroup.position.set(1.4, -1.4, -0.15);
  group.add(pipGroup);

  function updateParts(assembleU, t) {
    const lockU = easeOutCubic(assembleU);
    for (let i = 0; i < quadrants.length; i++) {
      const q = quadrants[i];
      const stagger = clamp01((assembleU - i * 0.06) / 0.76);
      const slide = (1 - easeOutBack(stagger, 0.45)) * 1.15;
      q.group.position.set(q.dir.x * slide, q.dir.y * slide, (1 - easeOutCubic(stagger)) * 0.45);
      q.group.rotation.z = (1 - easeOutCubic(stagger)) * 0.22 * (i % 2 === 0 ? 1 : -1);
    }
    outerRing.scale.setScalar(0.84 + 0.16 * lockU);
    outerRing.rotation.z = t * 0.16;
    innerRing.rotation.z = -t * 0.22;
    // Gently orbit the polished slate-blue pip along the architectural bezel ring
    const pipAng = -Math.PI * 0.25 + t * 0.24;
    pipGroup.position.set(Math.cos(pipAng) * 1.98, Math.sin(pipAng) * 1.98, -0.15);
  }

  return { group, updateParts };
}

/**
 * Hero 3D Uploader 3-Bar Layered Stack Monolith (matching `favicon.svg` exactly).
 */
function createUploaderStackMonolith(THREE, tokens, brushedTex) {
  const group = new THREE.Group();

  const plinthShape = createRoundedRectShape(THREE, 2.85, 2.85, 0.623);
  const plinthGeo = new THREE.ExtrudeGeometry(plinthShape, {
    depth: 0.34,
    bevelEnabled: true,
    bevelSegments: 5,
    steps: 1,
    bevelSize: 0.065,
    bevelThickness: 0.06,
    curveSegments: 20,
  });
  plinthGeo.center();

  const plinthMat = new THREE.MeshPhysicalMaterial({
    color: tokens.slateDarkest,
    metalness: 0.78,
    roughness: 0.34,
    bumpMap: brushedTex,
    bumpScale: 0.01,
    clearcoat: 0.68,
    clearcoatRoughness: 0.18,
    envMapIntensity: 1.4,
  });
  group.add(new THREE.Mesh(plinthGeo, plinthMat));
  group.add(
    new THREE.LineSegments(
      new THREE.EdgesGeometry(plinthGeo, 20),
      new THREE.LineBasicMaterial({
        color: tokens.slateLight,
        transparent: true,
        opacity: 0.72,
      })
    )
  );

  const barMat = new THREE.MeshPhysicalMaterial({
    color: tokens.porcelainBright,
    metalness: 0.72,
    roughness: 0.26,
    bumpMap: brushedTex,
    bumpScale: 0.006,
    clearcoat: 0.9,
    clearcoatRoughness: 0.14,
    envMapIntensity: 1.45,
  });

  const barSpecs = [
    { len: 1.62, x: 0.0, y: 0.54 },
    { len: 1.62, x: 0.0, y: 0.0 },
    { len: 1.06, x: -0.28, y: -0.54 },
  ];
  const bars = [];
  for (let i = 0; i < barSpecs.length; i++) {
    const bs = barSpecs[i];
    const barShape = createCapsuleBarShape(THREE, bs.len, 0.24);
    const barGeo = new THREE.ExtrudeGeometry(barShape, {
      depth: 0.14,
      bevelEnabled: true,
      bevelSegments: 4,
      steps: 1,
      bevelSize: 0.022,
      bevelThickness: 0.022,
      curveSegments: 16,
    });
    barGeo.center();
    const bMesh = new THREE.Mesh(barGeo, barMat);
    bMesh.position.set(bs.x, bs.y, 0.26);
    group.add(bMesh);
    bars.push({ mesh: bMesh, spec: bs });
  }

  function updateParts(assembleU) {
    for (let i = 0; i < bars.length; i++) {
      const b = bars[i];
      const stagger = clamp01((assembleU - i * 0.09) / 0.72);
      const ease = easeOutBack(stagger, 0.5);
      b.mesh.position.x = lerp(b.spec.x - 0.85, b.spec.x, ease);
      b.mesh.position.z = lerp(0.68, 0.27, easeOutCubic(stagger));
    }
  }

  return { group, updateParts };
}

/**
 * Factory for Module 4: `scene_fleet_constellation.js`
 */
export function createScene(THREE, canvas, width, height, options = {}) {
  const theme = options.theme ?? "light";
  const tokens = getThemeTokens(theme);
  const mode = options.mode ?? "constellation_to_monolith";
  const emblem = options.emblem ?? "tubeapi_crest";
  const duration = Math.max(0.5, options.duration ?? 5.5);
  const revealAt = options.revealAt ?? duration * 0.48;
  const seed = options.seed ?? 50051;
  const camOffset = options.cameraOffset ?? [0, 0, 0];
  const rng = mulberry32(seed);

  const renderer = createStudioRenderer(THREE, canvas, width, height, {
    exposure: options.exposure ?? tokens.exposure,
  });
  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(36, width / height, 0.1, 150);

  const studioEnv = createStudioEnvironment(THREE, renderer, { theme });
  scene.environment = studioEnv.texture;
  if ("environmentIntensity" in scene) {
    scene.environmentIntensity = tokens.envIntensity;
  }
  const lights = addStudioLighting(THREE, scene, { theme });

  const sweepLight = new THREE.PointLight(0xffffff, tokens.isLight ? 10.0 : 14.0, 18, 1.4);
  sweepLight.position.set(-4.5, 2.2, 4.5);
  scene.add(sweepLight);

  const brushedTex = createBrushedMetalTexture(THREE, seed + 29);
  const gridTex = createArchitecturalGridTexture(THREE, {
    cells: 16,
    majorColor: tokens.gridMajorRgba,
    lineColor: tokens.gridMinorRgba,
    crossColor: tokens.gridCrossRgba,
  });
  const contactTex = createContactShadowTexture(THREE, 256, tokens.isLight);
  const haloSlateTex = createRadialGlowTexture(
    THREE,
    tokens.haloSlateCore,
    tokens.haloSlateMid,
    "rgba(79, 103, 130, 0)"
  );

  const floorGroup = new THREE.Group();
  const floorGrid = new THREE.Mesh(
    new THREE.PlaneGeometry(14.0, 11.0),
    new THREE.MeshBasicMaterial({
      map: gridTex,
      transparent: true,
      opacity: tokens.isLight ? 0.62 : 0.48,
      depthWrite: false,
    })
  );
  floorGrid.rotation.x = -Math.PI * 0.5;
  floorGrid.position.y = -2.35;
  floorGroup.add(floorGrid);

  const floorShadow = new THREE.Mesh(
    new THREE.PlaneGeometry(6.4, 6.4),
    new THREE.MeshBasicMaterial({
      map: contactTex,
      transparent: true,
      opacity: tokens.isLight ? 0.78 : 0.72,
      depthWrite: false,
    })
  );
  floorShadow.rotation.x = -Math.PI * 0.5;
  floorShadow.position.y = -2.33;
  floorGroup.add(floorShadow);
  scene.add(floorGroup);

  // =========================================================================
  // PART 1: CONTROL PLANE CORE + 5 ORBITING ISOLATED CHANNEL PODS (CH-01..CH-05)
  // Strictly Slate Blue & Silver-White (ZERO green!)
  // =========================================================================
  const fleetGroup = new THREE.Group();
  scene.add(fleetGroup);

  const coreGroup = new THREE.Group();
  const coreGeo = new THREE.IcosahedronGeometry(0.76, 1);
  const coreMesh = new THREE.Mesh(
    coreGeo,
    new THREE.MeshPhysicalMaterial({
      color: tokens.slateDarkest,
      metalness: 0.78,
      roughness: 0.32,
      bumpMap: brushedTex,
      bumpScale: 0.008,
      clearcoat: 0.8,
      envMapIntensity: 1.38,
    })
  );
  coreGroup.add(coreMesh);
  coreGroup.add(
    new THREE.LineSegments(
      new THREE.EdgesGeometry(coreGeo, 15),
      new THREE.LineBasicMaterial({
        color: tokens.slateLight,
        transparent: true,
        opacity: 0.78,
      })
    )
  );

  // 3 Precision Concentric Machined Gyroscope Rings — Strictly Slate Blue & Silver!
  const ringConfigs = [
    { r: 1.24, tube: 0.032, color: tokens.slateDarkest, tiltX: 0.42, tiltZ: 0.18, speed: 0.65 },
    { r: 1.56, tube: 0.024, color: tokens.slateInk, tiltX: -0.58, tiltZ: 0.35, speed: -0.48 },
    { r: 1.84, tube: 0.02, color: tokens.slateLight, tiltX: 0.22, tiltZ: -0.62, speed: 0.34 },
  ];
  const gyroRings = [];
  for (let i = 0; i < ringConfigs.length; i++) {
    const rc = ringConfigs[i];
    const rMesh = new THREE.Mesh(
      new THREE.TorusGeometry(rc.r, rc.tube, 14, 84),
      new THREE.MeshStandardMaterial({
        color: rc.color,
        metalness: 0.74,
        roughness: 0.3,
      })
    );
    rMesh.rotation.set(rc.tiltX, 0, rc.tiltZ);
    coreGroup.add(rMesh);
    gyroRings.push({ mesh: rMesh, cfg: rc });
  }
  fleetGroup.add(coreGroup);

  const podCount = 5;
  const orbitRadius = 3.72;
  const pods = [];
  const arcVisuals = [];

  for (let i = 0; i < podCount; i++) {
    const angle = (i / podCount) * Math.PI * 2 - Math.PI * 0.18;
    const basePos = new THREE.Vector3(
      Math.cos(angle) * orbitRadius,
      Math.sin(i * 1.45) * 0.42,
      Math.sin(angle) * orbitRadius * 0.84
    );

    const pod = createChannelPod(THREE, tokens, brushedTex, i);
    pod.podGroup.position.copy(basePos);
    fleetGroup.add(pod.podGroup);
    pods.push({ ...pod, baseAngle: angle, baseY: basePos.y, index: i });

    const midPt = basePos
      .clone()
      .multiplyScalar(0.5)
      .add(new THREE.Vector3(0, 1.05 + (i % 2) * 0.32, 0));
    const curve = new THREE.QuadraticBezierCurve3(basePos.clone(), midPt, new THREE.Vector3(0, 0, 0));

    const arcGeo = new THREE.BufferGeometry().setFromPoints(curve.getPoints(36));
    const arcMat = new THREE.LineBasicMaterial({
      color: tokens.slateMain,
      transparent: true,
      opacity: tokens.isLight ? 0.7 : 0.55,
    });
    const arcLine = new THREE.Line(arcGeo, arcMat);
    fleetGroup.add(arcLine);
    arcVisuals.push({ line: arcLine, geo: arcGeo, mat: arcMat, curve });
  }

  // 20 Directional Outbound-Only Telemetry Chevrons in Signature Slate Blue (#4F6782)
  const packetCount = 20;
  const packetGeo = new THREE.ConeGeometry(0.062, 0.22, 10);
  packetGeo.rotateX(Math.PI * 0.5);
  const packetInstanced = new THREE.InstancedMesh(
    packetGeo,
    new THREE.MeshStandardMaterial({
      color: tokens.slateInk,
      metalness: 0.65,
      roughness: 0.26,
    }),
    packetCount
  );
  const packetMeta = [];
  for (let i = 0; i < packetCount; i++) {
    packetMeta.push({
      podIdx: i % podCount,
      offset: (Math.floor(i / podCount) / 4 + seededRange(rng, 0, 0.08)) % 1.0,
      speed: 0.34 + (i % 3) * 0.04,
    });
  }
  fleetGroup.add(packetInstanced);

  const centerHalo = new THREE.Sprite(
    createHaloSpriteMaterial(THREE, haloSlateTex, tokens.isLight, 0.36)
  );
  centerHalo.scale.set(3.2, 3.2, 1);
  fleetGroup.add(centerHalo);

  // =========================================================================
  // PART 2: HERO 3D BRUSHED SLATE-BLUE STEEL BRAND MONOLITH
  // =========================================================================
  const monolith =
    emblem === "uploader_stack"
      ? createUploaderStackMonolith(THREE, tokens, brushedTex)
      : createTubeAPICrestMonolith(THREE, tokens, brushedTex);
  scene.add(monolith.group);

  const camKeyframes =
    mode === "constellation_only"
      ? [
          { t: 0.0, pos: [-4.8, 3.5, 9.6], target: [0, 0.05, 0], fov: 36, roll: 0 },
          { t: duration * 0.52, pos: [0.8, 2.75, 8.4], target: [0, 0.1, 0], fov: 35, roll: -0.01 },
          { t: duration, pos: [4.4, 2.95, 9.0], target: [0, 0.05, 0], fov: 35, roll: 0 },
        ]
      : mode === "monolith_only"
        ? [
            { t: 0.0, pos: [-1.55, 0.65, 8.2], target: [0, 0, 0], fov: 35, roll: 0 },
            { t: duration * 0.55, pos: [0.25, 0.22, 7.35], target: [0, 0, 0], fov: 34, roll: 0 },
            { t: duration, pos: [0.95, 0.28, 7.65], target: [0, 0, 0], fov: 34, roll: 0 },
          ]
        : [
            { t: 0.0, pos: [-4.0, 3.45, 9.8], target: [0, 0.1, 0], fov: 37, roll: 0 },
            { t: revealAt * 0.85, pos: [1.1, 2.55, 8.6], target: [0, 0.1, 0], fov: 36, roll: -0.012 },
            { t: revealAt + 0.9, pos: [-0.65, 0.45, 7.8], target: [0, 0, 0], fov: 35, roll: 0.0 },
            { t: duration, pos: [0.55, 0.22, 7.45], target: [0, 0, 0], fov: 34, roll: 0.0 },
          ];

  const dummy = new THREE.Object3D();
  const tmpPt = new THREE.Vector3();
  const tmpNext = new THREE.Vector3();

  function renderAt(t) {
    const clampedT = clamp(t, 0, duration + 2);

    applyCameraKeyframes(THREE, camera, camKeyframes, clampedT);
    camera.position.x += camOffset[0];
    camera.position.y += camOffset[1];
    camera.position.z += camOffset[2];
    if (options.recenterLookAt) {
      camera.lookAt(0, options.lookAtY ?? 0, 0);
    }

    let morphU = 0;
    if (mode === "constellation_only") {
      morphU = 0;
    } else if (mode === "monolith_only") {
      morphU = easeInOutCubic(smoothstep(0.0, Math.min(1.15, duration * 0.45), clampedT));
    } else {
      morphU = easeInOutCubic(
        smoothstep(revealAt, Math.min(duration * 0.84, revealAt + 1.35), clampedT)
      );
    }

    const sweepPhase =
      mode === "monolith_only"
        ? clampedT / duration
        : smoothstep(revealAt * 0.8, duration, clampedT);
    setEnvironmentSweep(scene, clampedT * 0.35 + sweepPhase * 1.4, 0.06);
    sweepLight.position.set(lerp(-5.2, 5.2, sweepPhase), 2.1 + Math.sin(sweepPhase * Math.PI) * 1.1, 4.4);
    lights.key.position.x = lerp(6.0, 9.0, sweepPhase);

    const fleetVis = 1 - smoothstep(0.52, 0.88, morphU);
    fleetGroup.visible = fleetVis > 0.01 && mode !== "monolith_only";

    if (fleetGroup.visible) {
      const convergeScale = lerp(1.0, 0.32, smoothstep(0.05, 0.82, morphU));
      coreGroup.scale.setScalar(lerp(1.0, 0.15, smoothstep(0.25, 0.82, morphU)));
      coreMesh.rotation.y = clampedT * 0.42;
      coreMesh.rotation.x = clampedT * 0.25;

      for (let i = 0; i < gyroRings.length; i++) {
        const gr = gyroRings[i];
        gr.mesh.rotation.y = clampedT * gr.cfg.speed;
        gr.mesh.rotation.z = gr.cfg.tiltZ + clampedT * gr.cfg.speed * 0.4;
      }

      const orbitSpin = clampedT * 0.22 + morphU * 1.1;
      for (let i = 0; i < pods.length; i++) {
        const p = pods[i];
        const ang = p.baseAngle + orbitSpin;
        const r = orbitRadius * convergeScale;
        const px = Math.cos(ang) * r;
        const py = (p.baseY + Math.sin(clampedT * 1.5 + i * 1.2) * 0.12) * convergeScale;
        const pz = Math.sin(ang) * r * 0.84;

        p.podGroup.position.set(px, py, pz);
        p.podGroup.scale.setScalar(fleetVis);
        p.innerCore.rotation.y = clampedT * 1.6 + i;
        p.proxyHaloGroup.rotation.y = clampedT * 1.1 + i * 0.7;

        const av = arcVisuals[i];
        av.curve.v0.set(px, py, pz);
        av.curve.v1.set(px * 0.48, py * 0.48 + (1.05 + (i % 2) * 0.28) * convergeScale, pz * 0.48);
        av.curve.v2.set(0, 0, 0);
        const pts = av.curve.getPoints(32);
        av.geo.setFromPoints(pts);
        av.mat.opacity = (tokens.isLight ? 0.7 : 0.55) * fleetVis;
      }

      for (let i = 0; i < packetCount; i++) {
        const pm = packetMeta[i];
        const u = (pm.offset + clampedT * pm.speed) % 1.0;
        const clampedU = lerp(0.06, 0.94, u);
        const curve = arcVisuals[pm.podIdx].curve;
        curve.getPoint(clampedU, tmpPt);
        curve.getPoint(Math.min(0.99, clampedU + 0.025), tmpNext);

        dummy.position.copy(tmpPt);
        dummy.lookAt(tmpNext);
        const env = Math.sin(u * Math.PI) * fleetVis;
        dummy.scale.setScalar(Math.max(0.001, env * 1.15));
        dummy.updateMatrix();
        packetInstanced.setMatrixAt(i, dummy.matrix);
      }
      packetInstanced.instanceMatrix.needsUpdate = true;
    }

    const monolithPresence =
      mode === "monolith_only" ? 1.0 : smoothstep(0.28, 0.85, morphU);
    monolith.group.visible = monolithPresence > 0.01 && mode !== "constellation_only";
    if (monolith.group.visible) {
      const assembleU = mode === "monolith_only" ? morphU : smoothstep(0.32, 0.96, morphU);
      monolith.group.scale.setScalar(Math.max(0.001, easeOutCubic(monolithPresence)));
      monolith.group.rotation.y = lerp(-0.34, 0.18, sweepPhase);
      monolith.group.rotation.x = lerp(0.08, -0.02, sweepPhase);
      monolith.group.position.y = Math.sin(clampedT * 1.1) * 0.04;
      monolith.updateParts(assembleU, clampedT);
    }

    floorGrid.material.opacity =
      (tokens.isLight ? 0.62 : 0.48) * lerp(1.0, 0.25, monolithPresence);
  }

  function renderFrame(t) {
    renderAt(t);
    renderer.render(scene, camera);
  }

  function dispose() {
    disposeStudioScene(scene, renderer, [studioEnv.envRT, studioEnv.sourceTexture]);
  }

  return { renderAt: renderFrame, dispose };
}
