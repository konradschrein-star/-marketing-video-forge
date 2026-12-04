/**
 * scene_zerocdp_stack.js
 * Module 2 — Apple-Silicon / Dieter Rams 3D Exploded Architecture Cutaway of the
 * Zero-CDP Native OS Stack.
 *
 * 4 Architectural Layers:
 *  - Layer 1 (Bottom): Bare-Metal OS Input Kernel (`Win32 SendInput / HID 500 Hz`)
 *    Brushed deep-slate aluminum slab with etched circuit traces & live 500 Hz micro-clock wave.
 *  - Layer 2 (Middle): Read-Only Accessibility Perception Mesh (`Windows UIA`)
 *    Frosted crystal glass slab with 14 floating semantic bounding-box wireframes activated
 *    by a sweeping architectural scanline bar.
 *  - Layer 3 (Side Gate): Sealed CDP Firewall Barrier (`:9222` Blocked)
 *    Interlocking brushed-steel geometric armor shield on the right flank cleanly deflecting
 *    an incoming editorial-crimson CDP laser probe into ricochet sparks & defensive ripples.
 *  - Layer 4 (Top): Isolated Signed Browser Window (`Chrome / AliasMode / Multilogin`)
 *    Matte porcelain + frosted glass browser slab encircled by a rotating 1:1 Proxy Orbital Ring.
 *  - Vertical Signal Conduits: 6 fiber columns connecting Layer 1 -> Layer 2 -> Layer 4 with
 *    ascending HID input pulses and descending read-only UIA perception pulses.
 *
 * Defaults to `theme: 'light'` (TubeAPI Look B Light: `#FCFCFC` gallery white + slate blue).
 * Supports `theme: 'dark'` (TubeAPI Look A Dark).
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
  createStudioRenderer,
  createStudioEnvironment,
  addStudioLighting,
  createRadialGlowTexture,
  createHaloSpriteMaterial,
  createContactShadowTexture,
  createBrushedMetalTexture,
  createArchitecturalGridTexture,
  createBeveledSlab,
  createRoundedRectShape,
  applyCameraKeyframes,
  setEnvironmentSweep,
  disposeStudioScene,
} from "./_three_studio.js";

/**
 * Factory for Module 2: `scene_zerocdp_stack.js`
 *
 * @param {typeof import('three')} THREE
 * @param {HTMLCanvasElement} canvas
 * @param {number} width
 * @param {number} height
 * @param {{
 *   theme?: 'light' | 'dark',
 *   duration?: number,
 *   explodeStart?: number,
 *   explodeEnd?: number,
 *   cdpProbeAt?: number,
 *   seed?: number,
 *   cameraOffset?: [number, number, number],
 *   exposure?: number
 * }} [options]
 * @returns {{ renderAt: (t: number) => void, dispose: () => void }}
 */
export function createScene(THREE, canvas, width, height, options = {}) {
  const theme = options.theme ?? "light";
  const tokens = getThemeTokens(theme);
  const duration = Math.max(0.5, options.duration ?? 5.0);
  const explodeStart = options.explodeStart ?? duration * 0.08;
  const explodeEnd = options.explodeEnd ?? duration * 0.44;
  const cdpProbeAt = options.cdpProbeAt ?? duration * 0.36;
  const seed = options.seed ?? 92221;
  const camOffset = options.cameraOffset ?? [0, 0, 0];
  const rng = mulberry32(seed);

  const renderer = createStudioRenderer(THREE, canvas, width, height, {
    exposure: options.exposure ?? tokens.exposure,
  });
  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(36, width / height, 0.1, 140);

  const studioEnv = createStudioEnvironment(THREE, renderer, { theme });
  scene.environment = studioEnv.texture;
  if ("environmentIntensity" in scene) {
    scene.environmentIntensity = tokens.envIntensity;
  }
  addStudioLighting(THREE, scene, { theme });

  const brushedTex = createBrushedMetalTexture(THREE, seed + 5);
  const gridTex = createArchitecturalGridTexture(THREE, {
    cells: 14,
    majorColor: tokens.gridMajorRgba,
    lineColor: tokens.gridMinorRgba,
    crossColor: tokens.gridCrossRgba,
  });
  const contactTex = createContactShadowTexture(THREE, 256, tokens.isLight);
  const haloCrimsonTex = createRadialGlowTexture(
    THREE,
    tokens.haloCrimsonCore,
    tokens.haloCrimsonMid,
    "rgba(197, 59, 59, 0)"
  );
  const haloOkTex = createRadialGlowTexture(
    THREE,
    tokens.haloOkCore,
    tokens.haloOkMid,
    "rgba(47, 138, 85, 0)"
  );

  // Subtle architectural base floor grid + grounded contact shadow beneath stack
  const stageFloor = new THREE.Group();
  const floorGrid = new THREE.Mesh(
    new THREE.PlaneGeometry(11.5, 9.0),
    new THREE.MeshBasicMaterial({
      map: gridTex,
      transparent: true,
      opacity: tokens.isLight ? 0.72 : 0.65,
      depthWrite: false,
    })
  );
  floorGrid.rotation.x = -Math.PI * 0.5;
  floorGrid.position.y = -1.65;
  stageFloor.add(floorGrid);

  const floorShadow = new THREE.Mesh(
    new THREE.PlaneGeometry(7.2, 5.8),
    new THREE.MeshBasicMaterial({
      map: contactTex,
      transparent: true,
      opacity: tokens.isLight ? 0.85 : 0.78,
      depthWrite: false,
    })
  );
  floorShadow.rotation.x = -Math.PI * 0.5;
  floorShadow.position.set(-0.2, -1.63, 0);
  stageFloor.add(floorShadow);
  scene.add(stageFloor);

  // Master stack root shifted slightly left so Layer 3 (Side CDP Shield) balances the 16:9 frame
  const stackRoot = new THREE.Group();
  stackRoot.position.set(-0.55, 0.0, 0);
  scene.add(stackRoot);

  const slabW = 4.55;
  const slabD = 3.15;

  // =========================================================================
  // LAYER 1 (Bottom): Bare-Metal OS Input Kernel (Win32 SendInput / HID 500 Hz)
  // =========================================================================
  const layer1 = new THREE.Group();
  const l1Chassis = createBeveledSlab(THREE, {
    width: slabW,
    depth: slabD,
    thickness: 0.34,
    radius: 0.28,
    bevelSize: 0.045,
    bevelThickness: 0.04,
    material: new THREE.MeshStandardMaterial({
      color: tokens.isLight ? tokens.slateDarkest : 0x151b24,
      metalness: 0.74,
      roughness: 0.4,
      bumpMap: brushedTex,
      bumpScale: 0.009,
      envMapIntensity: 1.15,
    }),
    edgeColor: tokens.slateLight,
    edgeOpacity: 0.65,
  });
  layer1.add(l1Chassis.group);

  // Machined recessed central wave channel plate on top of Layer 1
  const channelPlate = createBeveledSlab(THREE, {
    width: 3.7,
    depth: 1.12,
    thickness: 0.06,
    radius: 0.14,
    bevelSize: 0.015,
    bevelThickness: 0.015,
    material: new THREE.MeshPhysicalMaterial({
      color: tokens.isLight ? tokens.porcelain : 0x10151d,
      roughness: 0.32,
      metalness: 0.18,
      clearcoat: 0.9,
      envMapIntensity: 1.1,
    }),
    edgeColor: tokens.slateMain,
    edgeOpacity: 0.75,
  });
  channelPlate.group.position.set(0, 0.18, 0.05);
  layer1.add(channelPlate.group);

  // Etched architectural PCB trace lines on Layer 1 top surface
  const pcbMat = new THREE.LineBasicMaterial({
    color: tokens.isLight ? tokens.slatePale : tokens.slateMain,
    transparent: true,
    opacity: 0.65,
  });
  const tracePaths = [
    [
      [-1.9, 0.18, -1.1],
      [-1.2, 0.18, -1.1],
      [-0.85, 0.18, -0.58],
    ],
    [
      [1.9, 0.18, -1.1],
      [1.2, 0.18, -1.1],
      [0.85, 0.18, -0.58],
    ],
    [
      [-1.9, 0.18, 1.15],
      [-1.1, 0.18, 1.15],
      [-0.75, 0.18, 0.65],
    ],
    [
      [1.9, 0.18, 1.15],
      [1.1, 0.18, 1.15],
      [0.75, 0.18, 0.65],
    ],
    [
      [-2.0, 0.18, 0.05],
      [-1.85, 0.18, 0.05],
    ],
    [
      [1.85, 0.18, 0.05],
      [2.05, 0.18, 0.05],
    ],
  ];
  for (const pts of tracePaths) {
    const g = new THREE.BufferGeometry().setFromPoints(
      pts.map((p) => new THREE.Vector3(p[0], p[1], p[2]))
    );
    layer1.add(new THREE.Line(g, pcbMat));
  }

  // Live 500 Hz HID Micro-Clock Sine Waveform (updated deterministically from t!)
  const waveSamples = 96;
  const wavePositions = new Float32Array(waveSamples * 3);
  const waveGeo = new THREE.BufferGeometry();
  waveGeo.setAttribute("position", new THREE.BufferAttribute(wavePositions, 3));
  const waveLine = new THREE.Line(
    waveGeo,
    new THREE.LineBasicMaterial({
      color: tokens.ok,
      transparent: true,
      opacity: 0.96,
    })
  );
  layer1.add(waveLine);

  // Secondary harmonic wave ribbon (slate blue)
  const wave2Positions = new Float32Array(waveSamples * 3);
  const wave2Geo = new THREE.BufferGeometry();
  wave2Geo.setAttribute("position", new THREE.BufferAttribute(wave2Positions, 3));
  const wave2Line = new THREE.Line(
    wave2Geo,
    new THREE.LineBasicMaterial({
      color: tokens.slateInk,
      transparent: true,
      opacity: 0.8,
    })
  );
  layer1.add(wave2Line);

  // 4 Precision corner mounting pins on Layer 1
  const pinMat = new THREE.MeshStandardMaterial({
    color: tokens.slateLight,
    metalness: 0.85,
    roughness: 0.34,
  });
  const cornerCoords = [
    [-1.92, -1.24],
    [1.92, -1.24],
    [-1.92, 1.24],
    [1.92, 1.24],
  ];
  for (const [cx, cz] of cornerCoords) {
    const pin = new THREE.Mesh(new THREE.CylinderGeometry(0.065, 0.065, 0.42, 16), pinMat);
    pin.position.set(cx, 0.04, cz);
    layer1.add(pin);
  }
  stackRoot.add(layer1);

  // =========================================================================
  // LAYER 2 (Middle): Read-Only Accessibility Perception Mesh (Windows UIA)
  // =========================================================================
  const layer2 = new THREE.Group();
  const l2Slab = createBeveledSlab(THREE, {
    width: slabW,
    depth: slabD,
    thickness: 0.16,
    radius: 0.28,
    bevelSize: 0.032,
    bevelThickness: 0.028,
    material: new THREE.MeshPhysicalMaterial({
      color: tokens.glassColor,
      roughness: 0.24,
      metalness: 0.08,
      transparent: true,
      opacity: tokens.isLight ? 0.7 : 0.52,
      clearcoat: 1.0,
      clearcoatRoughness: 0.16,
      envMapIntensity: 1.3,
    }),
    edgeColor: tokens.slateInk,
    edgeOpacity: 0.78,
  });
  layer2.add(l2Slab.group);

  // Subtle etched UIA grid across Layer 2
  const l2Grid = new THREE.Mesh(
    new THREE.PlaneGeometry(slabW - 0.36, slabD - 0.36),
    new THREE.MeshBasicMaterial({
      map: gridTex,
      transparent: true,
      opacity: 0.55,
      depthWrite: false,
    })
  );
  l2Grid.rotation.x = -Math.PI * 0.5;
  l2Grid.position.y = 0.088;
  layer2.add(l2Grid);

  // 14 Semantic Floating UIA Bounding-Box Wireframes (buttons, inputs, sidebar, primary CTA)
  const uiaBoxSpecs = [
    { x: -1.45, z: -0.82, w: 0.92, d: 0.44, h: 0.24, key: false },
    { x: -0.22, z: -0.82, w: 1.18, d: 0.44, h: 0.28, key: false },
    { x: 1.25, z: -0.82, w: 1.24, d: 0.44, h: 0.32, key: true },
    { x: -1.45, z: -0.1, w: 0.92, d: 0.66, h: 0.22, key: false },
    { x: -0.22, z: -0.1, w: 1.18, d: 0.66, h: 0.38, key: true },
    { x: 1.12, z: -0.1, w: 0.95, d: 0.66, h: 0.24, key: false },
    { x: 1.82, z: -0.1, w: 0.28, d: 0.66, h: 0.2, key: false },
    { x: -1.45, z: 0.68, w: 0.92, d: 0.54, h: 0.22, key: false },
    { x: -0.42, z: 0.68, w: 0.76, d: 0.54, h: 0.26, key: false },
    { x: 0.45, z: 0.68, w: 0.68, d: 0.54, h: 0.34, key: true },
    { x: 1.38, z: 0.68, w: 0.96, d: 0.54, h: 0.28, key: false },
    { x: -0.92, z: 1.18, w: 0.54, d: 0.22, h: 0.16, key: false },
    { x: 0.0, z: 1.18, w: 0.88, d: 0.22, h: 0.18, key: false },
    { x: 1.1, z: 1.18, w: 0.72, d: 0.22, h: 0.22, key: true },
  ];

  const uiaNodes = [];
  for (let i = 0; i < uiaBoxSpecs.length; i++) {
    const spec = uiaBoxSpecs[i];
    const boxGroup = new THREE.Group();
    const boxGeo = new THREE.BoxGeometry(spec.w, spec.h, spec.d);
    const fillMat = new THREE.MeshPhysicalMaterial({
      color: spec.key ? tokens.ok : tokens.slateMain,
      roughness: 0.25,
      metalness: 0.1,
      transparent: true,
      opacity: spec.key ? 0.22 : 0.12,
      depthWrite: false,
    });
    const fillMesh = new THREE.Mesh(boxGeo, fillMat);
    boxGroup.add(fillMesh);

    const edgeMat = new THREE.LineBasicMaterial({
      color: spec.key ? tokens.ok : tokens.slateInk,
      transparent: true,
      opacity: 0.75,
    });
    const edgeMesh = new THREE.LineSegments(new THREE.EdgesGeometry(boxGeo), edgeMat);
    boxGroup.add(edgeMesh);

    boxGroup.position.set(spec.x, 0.12 + spec.h * 0.5, spec.z);
    layer2.add(boxGroup);
    uiaNodes.push({
      group: boxGroup,
      fillMat,
      edgeMat,
      spec,
      baseY: 0.12 + spec.h * 0.5,
      liftSeed: seededRange(rng, 0.08, 0.22),
    });
  }

  // Sweeping Architectural Scanline Bar across Layer 2
  const scanBarGroup = new THREE.Group();
  const scanCore = new THREE.Mesh(
    new THREE.BoxGeometry(0.055, 0.42, slabD - 0.28),
    new THREE.MeshBasicMaterial({
      color: tokens.slateInk,
      transparent: true,
      opacity: 0.85,
    })
  );
  scanCore.position.y = 0.28;
  scanBarGroup.add(scanCore);

  const scanPlane = new THREE.Mesh(
    new THREE.PlaneGeometry(0.65, slabD - 0.3),
    new THREE.MeshBasicMaterial({
      color: tokens.slateMain,
      transparent: true,
      opacity: tokens.isLight ? 0.16 : 0.22,
      side: THREE.DoubleSide,
      depthWrite: false,
    })
  );
  scanPlane.rotation.x = -Math.PI * 0.5;
  scanPlane.position.set(-0.3, 0.105, 0);
  scanBarGroup.add(scanPlane);
  layer2.add(scanBarGroup);

  stackRoot.add(layer2);

  // =========================================================================
  // LAYER 4 (Top): Isolated Signed Browser Window + 1:1 Proxy Orbital Ring
  // =========================================================================
  const layer4 = new THREE.Group();
  const l4Base = createBeveledSlab(THREE, {
    width: slabW,
    depth: slabD,
    thickness: 0.2,
    radius: 0.28,
    bevelSize: 0.036,
    bevelThickness: 0.032,
    material: new THREE.MeshPhysicalMaterial({
      color: tokens.isLight ? tokens.porcelainBright : 0x161b24,
      roughness: tokens.isLight ? 0.36 : 0.34,
      metalness: tokens.isLight ? 0.12 : 0.55,
      transparent: true,
      opacity: tokens.isLight ? 0.92 : 0.86,
      clearcoat: 0.95,
      clearcoatRoughness: 0.16,
      envMapIntensity: 1.15,
    }),
    edgeColor: tokens.slateInk,
    edgeOpacity: 0.72,
  });
  layer4.add(l4Base.group);

  // Minimalist Dieter-Rams browser chrome strip (3 monochrome dots + address rail + clean viewport blocks)
  const chromeRail = createBeveledSlab(THREE, {
    width: slabW - 0.34,
    depth: 0.36,
    thickness: 0.04,
    radius: 0.08,
    bevelSize: 0.008,
    bevelThickness: 0.008,
    material: new THREE.MeshStandardMaterial({
      color: tokens.isLight ? tokens.porcelainMid : 0x1e2532,
      roughness: 0.45,
      metalness: 0.2,
    }),
    edgeColor: tokens.slatePale,
    edgeOpacity: 0.6,
  });
  chromeRail.group.position.set(0, 0.115, -1.16);
  layer4.add(chromeRail.group);

  const dotGeo = new THREE.CylinderGeometry(0.045, 0.045, 0.045, 16);
  for (let i = 0; i < 3; i++) {
    const dot = new THREE.Mesh(
      dotGeo,
      new THREE.MeshStandardMaterial({
        color: i === 0 ? tokens.slateDarkest : tokens.slateMain,
        roughness: 0.35,
        metalness: 0.4,
      })
    );
    dot.position.set(-1.82 + i * 0.16, 0.135, -1.16);
    layer4.add(dot);
  }

  // Address bar capsule
  const addrBar = new THREE.Mesh(
    new THREE.BoxGeometry(2.1, 0.03, 0.14),
    new THREE.MeshStandardMaterial({
      color: tokens.isLight ? tokens.porcelainBright : 0x11151d,
      roughness: 0.4,
      metalness: 0.15,
    })
  );
  addrBar.position.set(0.1, 0.14, -1.16);
  layer4.add(addrBar);

  // Verified signed-binary indicator dot in top-right of browser bar
  const signedDot = new THREE.Mesh(
    new THREE.CylinderGeometry(0.055, 0.055, 0.05, 18),
    new THREE.MeshStandardMaterial({
      color: tokens.ok,
      roughness: 0.28,
      metalness: 0.25,
    })
  );
  signedDot.position.set(1.85, 0.14, -1.16);
  layer4.add(signedDot);

  // Abstract clean studio media card & sidebar blocks inside viewport
  const cardMat = new THREE.MeshPhysicalMaterial({
    color: tokens.glassColor,
    roughness: 0.28,
    metalness: 0.12,
    transparent: true,
    opacity: tokens.isLight ? 0.82 : 0.65,
    clearcoat: 0.85,
  });
  const mainCard = createBeveledSlab(THREE, {
    width: 2.35,
    depth: 1.48,
    thickness: 0.045,
    radius: 0.12,
    bevelSize: 0.01,
    bevelThickness: 0.01,
    material: cardMat,
    edgeColor: tokens.slateMain,
    edgeOpacity: 0.65,
  });
  mainCard.group.position.set(-0.68, 0.12, 0.18);
  layer4.add(mainCard.group);

  const sideCard = createBeveledSlab(THREE, {
    width: 1.32,
    depth: 1.48,
    thickness: 0.045,
    radius: 0.12,
    bevelSize: 0.01,
    bevelThickness: 0.01,
    material: cardMat,
    edgeColor: tokens.slateMain,
    edgeOpacity: 0.65,
  });
  sideCard.group.position.set(1.36, 0.12, 0.18);
  layer4.add(sideCard.group);

  // 1:1 Dedicated Proxy Orbital Ring encircling Layer 4
  const proxyOrbitGroup = new THREE.Group();
  proxyOrbitGroup.rotation.z = 0.06;
  const proxyRingMat = new THREE.MeshStandardMaterial({
    color: tokens.slateInk,
    metalness: 0.72,
    roughness: 0.34,
    bumpMap: brushedTex,
    bumpScale: 0.005,
    envMapIntensity: 1.2,
  });
  const proxyRing = new THREE.Mesh(new THREE.TorusGeometry(3.02, 0.036, 14, 96), proxyRingMat);
  proxyRing.rotation.x = Math.PI * 0.5;
  proxyRing.scale.set(1.0, 0.78, 1.0);
  proxyOrbitGroup.add(proxyRing);

  const proxyInnerHalo = new THREE.Mesh(
    new THREE.TorusGeometry(2.88, 0.014, 8, 96),
    new THREE.MeshBasicMaterial({
      color: tokens.ok,
      transparent: true,
      opacity: 0.65,
    })
  );
  proxyInnerHalo.rotation.x = Math.PI * 0.5;
  proxyInnerHalo.scale.set(1.0, 0.78, 1.0);
  proxyOrbitGroup.add(proxyInnerHalo);

  // 4 Orbiting Encrypted Proxy Relay Beacons on the 1:1 ring
  const proxyRelays = [];
  for (let i = 0; i < 4; i++) {
    const rNode = new THREE.Mesh(
      new THREE.OctahedronGeometry(0.11, 0),
      new THREE.MeshStandardMaterial({
        color: i % 2 === 0 ? tokens.ok : tokens.slateDarkest,
        metalness: 0.65,
        roughness: 0.3,
      })
    );
    proxyOrbitGroup.add(rNode);
    proxyRelays.push({ mesh: rNode, baseAngle: (i / 4) * Math.PI * 2 });
  }
  layer4.add(proxyOrbitGroup);
  stackRoot.add(layer4);

  // =========================================================================
  // LAYER 3 (Side Gate): Sealed CDP Firewall Barrier (:9222 Blocked & Deflected)
  // =========================================================================
  const cdpGateGroup = new THREE.Group();
  cdpGateGroup.position.set(3.25, 0.45, 0.05);
  stackRoot.add(cdpGateGroup);

  // Interlocking geometric brushed-slate & porcelain chevron armor plates
  const shieldFrameShape = createRoundedRectShape(THREE, 2.35, 2.55, 0.24);
  const shieldGeo = new THREE.ExtrudeGeometry(shieldFrameShape, {
    depth: 0.14,
    bevelEnabled: true,
    bevelSegments: 3,
    bevelSize: 0.035,
    bevelThickness: 0.03,
    curveSegments: 12,
  });
  shieldGeo.center();
  shieldGeo.rotateY(Math.PI * 0.5);

  const shieldMainMat = new THREE.MeshPhysicalMaterial({
    color: tokens.isLight ? tokens.slateDarkest : 0x1a2230,
    metalness: 0.78,
    roughness: 0.36,
    bumpMap: brushedTex,
    bumpScale: 0.01,
    clearcoat: 0.45,
    envMapIntensity: 1.25,
  });
  const shieldCoreMesh = new THREE.Mesh(shieldGeo, shieldMainMat);
  cdpGateGroup.add(shieldCoreMesh);

  const shieldEdgeLines = new THREE.LineSegments(
    new THREE.EdgesGeometry(shieldGeo, 20),
    new THREE.LineBasicMaterial({
      color: tokens.slateLight,
      transparent: true,
      opacity: 0.78,
    })
  );
  cdpGateGroup.add(shieldEdgeLines);

  // 3 Interlocking machined steel armor ribs on outer face of shield
  const ribMat = new THREE.MeshStandardMaterial({
    color: tokens.isLight ? tokens.porcelain : tokens.slateMain,
    metalness: tokens.isLight ? 0.35 : 0.75,
    roughness: 0.38,
  });
  for (let i = -1; i <= 1; i++) {
    const rib = new THREE.Mesh(new THREE.BoxGeometry(0.08, 0.44, 1.92), ribMat);
    rib.position.set(0.11, i * 0.68, 0);
    cdpGateGroup.add(rib);
  }

  // Clinical-emerald sealed perimeter vertical lock bar on inner face
  const sealBar = new THREE.Mesh(
    new THREE.BoxGeometry(0.06, 2.15, 0.1),
    new THREE.MeshStandardMaterial({
      color: tokens.ok,
      roughness: 0.28,
      metalness: 0.25,
    })
  );
  sealBar.position.set(-0.12, 0, 0);
  cdpGateGroup.add(sealBar);

  // Hexagonal defensive ripple rings expanding upon CDP probe impact
  const rippleRings = [];
  for (let i = 0; i < 3; i++) {
    const rMat = new THREE.MeshBasicMaterial({
      color: i === 0 ? tokens.crimson : tokens.ok,
      transparent: true,
      opacity: 0,
      depthWrite: false,
    });
    const rMesh = new THREE.Mesh(new THREE.TorusGeometry(0.32, 0.024, 8, 6), rMat);
    rMesh.rotation.y = Math.PI * 0.5;
    rMesh.position.set(0.17, 0.05, 0);
    cdpGateGroup.add(rMesh);
    rippleRings.push({ mesh: rMesh, mat: rMat, delay: i * 0.16 });
  }

  // Incoming Editorial-Crimson CDP Probe Laser (:9222) from outer right (+X) -> Shield (+0.16)
  const probeOriginX = 3.2; // in cdpGateGroup local coords
  const probeHitX = 0.17;
  const probeBeamLen = probeOriginX - probeHitX;
  const probeBeamMat = new THREE.MeshBasicMaterial({
    color: tokens.crimson,
    transparent: true,
    opacity: 0,
  });
  const probeBeam = new THREE.Mesh(new THREE.CylinderGeometry(0.048, 0.048, 1, 14), probeBeamMat);
  probeBeam.rotation.z = Math.PI * 0.5;
  cdpGateGroup.add(probeBeam);

  // Wireframe hazard sleeve around incoming CDP probe
  const probeSleeveMat = new THREE.LineBasicMaterial({
    color: tokens.crimson,
    transparent: true,
    opacity: 0,
  });
  const probeSleeve = new THREE.LineSegments(
    new THREE.EdgesGeometry(new THREE.BoxGeometry(1, 0.22, 0.22)),
    probeSleeveMat
  );
  cdpGateGroup.add(probeSleeve);

  // Deflected Ricochet Laser bouncing sharply upward-right away from stack!
  const ricochetDir = new THREE.Vector3(0.72, 0.64, 0.26).normalize();
  const ricochetMat = new THREE.MeshBasicMaterial({
    color: tokens.crimsonSoft,
    transparent: true,
    opacity: 0,
  });
  const ricochetBeam = new THREE.Mesh(
    new THREE.CylinderGeometry(0.032, 0.045, 1, 12),
    ricochetMat
  );
  const ricochetQuat = new THREE.Quaternion().setFromUnitVectors(
    new THREE.Vector3(0, 1, 0),
    ricochetDir
  );
  ricochetBeam.quaternion.copy(ricochetQuat);
  cdpGateGroup.add(ricochetBeam);

  // Impact flare sprite + 28 deterministic deflection sparks
  const hitFlareMat = createHaloSpriteMaterial(THREE, haloCrimsonTex, tokens.isLight, 0);
  const hitFlare = new THREE.Sprite(hitFlareMat);
  hitFlare.position.set(0.22, 0.05, 0);
  hitFlare.scale.set(1.5, 1.5, 1);
  cdpGateGroup.add(hitFlare);

  const deflectCount = 28;
  const deflectSparks = new THREE.InstancedMesh(
    new THREE.OctahedronGeometry(0.042, 0),
    new THREE.MeshStandardMaterial({
      color: tokens.crimson,
      roughness: 0.3,
      metalness: 0.3,
    }),
    deflectCount
  );
  const deflectData = [];
  for (let i = 0; i < deflectCount; i++) {
    deflectData.push({
      vx: seededRange(rng, 0.9, 3.6),
      vy: seededRange(rng, -0.8, 3.4),
      vz: seededRange(rng, -1.6, 1.6),
      phase: seededRange(rng, 0, 1),
      scale: seededRange(rng, 0.55, 1.25),
    });
  }
  cdpGateGroup.add(deflectSparks);

  // =========================================================================
  // VERTICAL SIGNAL CONDUITS (6 Precision Fiber Columns: Layer 1 <-> Layer 2 <-> Layer 4)
  // =========================================================================
  const conduitCoords = [
    { x: -1.48, z: -0.78, up: true },
    { x: -0.45, z: -0.78, up: false },
    { x: 0.72, z: -0.78, up: true },
    { x: -1.48, z: 0.74, up: false },
    { x: -0.25, z: 0.74, up: true },
    { x: 1.05, z: 0.74, up: true },
  ];

  const conduitGroup = new THREE.Group();
  const conduitColumns = [];
  const colGeo = new THREE.CylinderGeometry(0.022, 0.022, 1.0, 12);
  const pulseGeo = new THREE.SphereGeometry(0.068, 14, 14);
  const conduitPulses = [];

  for (let i = 0; i < conduitCoords.length; i++) {
    const cc = conduitCoords[i];
    const colMat = new THREE.MeshBasicMaterial({
      color: cc.up ? tokens.ok : tokens.slateInk,
      transparent: true,
      opacity: tokens.isLight ? 0.42 : 0.48,
    });
    const colMesh = new THREE.Mesh(colGeo, colMat);
    colMesh.position.set(cc.x, 0, cc.z);
    conduitGroup.add(colMesh);
    conduitColumns.push({ mesh: colMesh, mat: colMat, coord: cc });

    // 4 traveling pulses per conduit
    for (let p = 0; p < 4; p++) {
      const pMesh = new THREE.Mesh(
        pulseGeo,
        new THREE.MeshStandardMaterial({
          color: cc.up ? tokens.ok : tokens.slateInk,
          metalness: 0.35,
          roughness: 0.25,
        })
      );
      conduitGroup.add(pMesh);
      conduitPulses.push({
        mesh: pMesh,
        coord: cc,
        offset: (p / 4 + i * 0.13) % 1,
        speed: cc.up ? 0.52 : -0.46,
      });
    }
  }
  stackRoot.add(conduitGroup);

  // Subtle verified ambient halo at center of stack
  const okCenterHaloMat = createHaloSpriteMaterial(THREE, haloOkTex, tokens.isLight, 0.24);
  const okCenterHalo = new THREE.Sprite(okCenterHaloMat);
  okCenterHalo.position.set(0, 0.35, 0);
  okCenterHalo.scale.set(3.4, 3.4, 1);
  stackRoot.add(okCenterHalo);

  // Apple-keynote camera dive: Establishing 3/4 -> Explode Reveal -> Dive into UIA/Browser gap + Shield deflection
  const camKeyframes = [
    { t: 0.0, pos: [-3.9, 3.4, 9.6], target: [0.35, 0.25, 0.0], fov: 36, roll: 0.0 },
    { t: duration * 0.34, pos: [-1.2, 2.75, 8.6], target: [0.55, 0.42, 0.0], fov: 36, roll: -0.008 },
    { t: duration * 0.66, pos: [2.5, 2.15, 7.6], target: [0.75, 0.52, 0.0], fov: 37, roll: 0.012 },
    { t: duration, pos: [1.7, 1.85, 6.8], target: [0.45, 0.62, 0.0], fov: 36, roll: 0.0 },
  ];

  const sparkDummy = new THREE.Object3D();

  function renderAt(t) {
    const clampedT = clamp(t, 0, duration + 2);
    setEnvironmentSweep(scene, clampedT * 0.34 + 0.3, 0.06);

    applyCameraKeyframes(THREE, camera, camKeyframes, clampedT);
    camera.position.x += camOffset[0];
    camera.position.y += camOffset[1];
    camera.position.z += camOffset[2];

    // 1. Staggered Vertical Explode Separation
    const explodeU = easeInOutCubic(smoothstep(explodeStart, explodeEnd, clampedT));
    const yL1 = lerp(-0.36, -1.18, explodeU);
    const yL2 = lerp(0.0, 0.14, explodeU);
    const yL4 = lerp(0.38, 1.56, explodeU);

    layer1.position.y = yL1;
    layer2.position.y = yL2;
    layer4.position.y = yL4;

    // Subtle precision hover breath after explosion settles
    const breath = Math.sin(clampedT * 1.9) * 0.03 * explodeU;
    layer2.position.y += breath * 0.5;
    layer4.position.y += breath;

    // 2. Layer 1: Live 500 Hz HID Clock Waveform
    const wArr = waveGeo.attributes.position.array;
    const w2Arr = wave2Geo.attributes.position.array;
    for (let i = 0; i < waveSamples; i++) {
      const frac = i / (waveSamples - 1);
      const x = lerp(-1.72, 1.72, frac);
      const env = Math.sin(frac * Math.PI);
      const z1 =
        0.05 +
        Math.sin(frac * Math.PI * 12 - clampedT * 10.5) * 0.26 * env +
        Math.sin(frac * Math.PI * 26 - clampedT * 18.0) * 0.07 * env;
      const z2 = 0.05 + Math.cos(frac * Math.PI * 8 - clampedT * 7.2) * 0.19 * env;
      wArr[i * 3] = x;
      wArr[i * 3 + 1] = 0.24;
      wArr[i * 3 + 2] = z1;
      w2Arr[i * 3] = x;
      w2Arr[i * 3 + 1] = 0.225;
      w2Arr[i * 3 + 2] = z2;
    }
    waveGeo.attributes.position.needsUpdate = true;
    wave2Geo.attributes.position.needsUpdate = true;

    // 3. Layer 2: Sweeping UIA Scanline + Floating Semantic Bounding Boxes
    const scanPhase = ((clampedT * 0.42) % 1.0) * 2.0 - 1.0; // -1..+1
    const scanX = scanPhase * (slabW * 0.46);
    scanBarGroup.position.x = scanX;

    for (let i = 0; i < uiaNodes.length; i++) {
      const node = uiaNodes[i];
      const dist = Math.abs(node.spec.x - scanX);
      const scanHit = smoothstep(0.95, 0.0, dist);
      const lift = explodeU * (node.liftSeed + scanHit * 0.22);
      node.group.position.y = node.baseY + lift;
      node.fillMat.opacity = (node.spec.key ? 0.2 : 0.11) + scanHit * 0.34;
      node.edgeMat.opacity = 0.58 + scanHit * 0.42;
    }

    // 4. Layer 4: Rotating 1:1 Proxy Orbital Ring
    proxyOrbitGroup.rotation.y = clampedT * 0.48;
    for (let i = 0; i < proxyRelays.length; i++) {
      const pr = proxyRelays[i];
      const ang = pr.baseAngle + clampedT * 0.72;
      pr.mesh.position.set(Math.cos(ang) * 3.02, 0, Math.sin(ang) * 3.02 * 0.78);
      pr.mesh.rotation.y = clampedT * 2.2 + i;
    }

    // 5. Layer 3: Side CDP Firewall Barrier & Crimson :9222 Probe Deflection
    const gateSlide = easeOutCubic(smoothstep(explodeStart, explodeEnd * 0.92, clampedT));
    cdpGateGroup.position.x = lerp(2.75, 3.38, gateSlide);
    cdpGateGroup.position.y = lerp(0.1, 0.35, explodeU);

    const probeDt = clampedT - cdpProbeAt;
    const probeAdvance = clamp01(probeDt / 0.36);
    const hitActive = probeDt >= 0.32;
    const postHitT = Math.max(0, probeDt - 0.32);

    // Incoming crimson beam fires from outer right to shield face
    if (probeAdvance > 0.01) {
      const len = Math.max(0.05, probeBeamLen * probeAdvance);
      const pulse = 0.85 + 0.15 * Math.sin(clampedT * 28);
      probeBeam.visible = true;
      probeBeam.scale.set(1, len, 1);
      probeBeam.position.set(probeOriginX - len * 0.5, 0.05, 0);
      probeBeamMat.opacity = 0.92 * pulse;

      probeSleeve.visible = true;
      probeSleeve.scale.set(len, 1, 1);
      probeSleeve.position.set(probeOriginX - len * 0.5, 0.05, 0);
      probeSleeveMat.opacity = 0.65 * pulse;
    } else {
      probeBeam.visible = false;
      probeSleeve.visible = false;
    }

    // Deflected ricochet beam & defensive shield ripple rings
    if (hitActive) {
      const ricLen = Math.min(2.6, easeOutCubic(clamp01(postHitT / 0.32)) * 2.6);
      ricochetBeam.visible = true;
      ricochetBeam.scale.set(1, Math.max(0.05, ricLen), 1);
      ricochetBeam.position
        .set(0.18, 0.05, 0)
        .addScaledVector(ricochetDir, ricLen * 0.5);
      ricochetMat.opacity = 0.88 * (0.8 + 0.2 * Math.sin(clampedT * 22));

      hitFlare.visible = true;
      hitFlareMat.opacity = 0.68 + 0.24 * Math.sin(clampedT * 18);
      const fScale = 1.3 + 0.25 * Math.sin(clampedT * 16);
      hitFlare.scale.set(fScale, fScale, 1);

      for (let i = 0; i < rippleRings.length; i++) {
        const rr = rippleRings[i];
        const cycle = (postHitT + rr.delay * 3.0) % 1.1;
        const u = clamp01(cycle / 1.1);
        rr.mesh.visible = true;
        rr.mesh.scale.setScalar(0.75 + easeOutCubic(u) * 3.1);
        rr.mat.opacity = (1 - u) * 0.82;
      }

      // Deterministic looping ricochet spark shower
      deflectSparks.visible = true;
      for (let i = 0; i < deflectCount; i++) {
        const sd = deflectData[i];
        const life = (postHitT * 1.15 + sd.phase) % 1.0;
        sparkDummy.position.set(
          0.22 + sd.vx * life * 0.72,
          0.05 + sd.vy * life * 0.72 - 1.4 * life * life,
          sd.vz * life * 0.72
        );
        sparkDummy.rotation.set(life * 8 + i, life * 6, i);
        sparkDummy.scale.setScalar(sd.scale * (1 - life));
        sparkDummy.updateMatrix();
        deflectSparks.setMatrixAt(i, sparkDummy.matrix);
      }
      deflectSparks.instanceMatrix.needsUpdate = true;

      // Subtle defensive recoil micro-vibration on shield
      cdpGateGroup.position.x += Math.sin(postHitT * 38) * 0.015 * Math.exp(-postHitT * 2.2);
    } else {
      ricochetBeam.visible = false;
      hitFlare.visible = false;
      deflectSparks.visible = false;
      for (const rr of rippleRings) rr.mesh.visible = false;
    }

    // 6. Vertical Signal Conduits spanning Layer 1 <-> Layer 4
    const colBottom = yL1 + 0.16;
    const colTop = yL4 - 0.1;
    const colSpan = Math.max(0.12, colTop - colBottom);
    const colMid = (colBottom + colTop) * 0.5;

    for (let i = 0; i < conduitColumns.length; i++) {
      const col = conduitColumns[i];
      col.mesh.position.y = colMid;
      col.mesh.scale.set(1, colSpan, 1);
      col.mat.opacity = (tokens.isLight ? 0.38 : 0.45) * (0.35 + 0.65 * explodeU);
    }
    for (let i = 0; i < conduitPulses.length; i++) {
      const cp = conduitPulses[i];
      let frac = (cp.offset + clampedT * cp.speed) % 1.0;
      if (frac < 0) frac += 1.0;
      cp.mesh.visible = explodeU > 0.15;
      cp.mesh.position.set(cp.coord.x, lerp(colBottom, colTop, frac), cp.coord.z);
      const edgeFade = Math.sin(frac * Math.PI);
      cp.mesh.scale.setScalar(0.55 + 0.65 * edgeFade);
    }

    okCenterHaloMat.opacity = (0.14 + 0.14 * explodeU) * (tokens.isLight ? 0.85 : 1.0);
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
