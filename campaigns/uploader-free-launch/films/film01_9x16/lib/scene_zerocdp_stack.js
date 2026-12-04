/**
 * scene_zerocdp_stack.js
 * Module 2 — Apple-Silicon / Dieter Rams 3D Exploded Architecture Cutaway of the
 * Zero-CDP Native OS Stack.
 *
 * STRICT TUBEAPI MONOCHROME + SLATE BLUE PALETTE (zero red, zero yellow/ochre, zero green):
 *  - Layer 1 (Bottom): Bare-Metal OS Input Kernel (`Win32 SendInput / HID 500 Hz`)
 *    Brushed deep-slate aluminum slab (`#22303F`) with porcelain channel & Slate Blue
 *    (`#4F6782` / `#7A94B0`) 500 Hz micro-clock waveform.
 *  - Layer 2 (Middle): Read-Only Accessibility Perception Mesh (`Windows UIA`)
 *    Frosted crystal glass slab (`#EEF2F6`) with 14 floating semantic wireframes in
 *    crisp Slate Blue (`#4F6782` / `#7A94B0`) activated by a sweeping `#4F6782` scanline.
 *  - Layer 3 (Side Gate): Sealed CDP Firewall Barrier (`:9222` Blocked)
 *    Gleaming brushed deep Slate-Blue (`#22303F` / `#4F6782`) geometric armor shield with
 *    matte porcelain interlocking ribs cleanly deflecting a harsh matte-charcoal/grey
 *    dashed `:9222` probe (`#52525B` / `#9B9BA1`) into graphite sparks & Slate Blue ripples.
 *  - Layer 4 (Top): Isolated Signed Browser Window (`Chrome / AliasMode / Multilogin`)
 *    Matte porcelain + frosted glass viewport slab encircled by a brushed Slate-Blue
 *    (`#4F6782` / `#A3B6CB`) 1:1 Proxy Orbital Ring.
 *  - Vertical Signal Conduits: 6 translucent slate fiber columns connecting Layer 1 ->
 *    Layer 2 -> Layer 4 with Slate Blue (`#22303F` / `#4F6782`) traveling pulses.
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
  const haloCharcoalTex = createRadialGlowTexture(
    THREE,
    tokens.haloCharcoalCore,
    tokens.haloCharcoalMid,
    "rgba(44, 44, 47, 0)"
  );
  const haloSlateTex = createRadialGlowTexture(
    THREE,
    tokens.haloSlateCore,
    tokens.haloSlateMid,
    "rgba(79, 103, 130, 0)"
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
      metalness: 0.76,
      roughness: 0.38,
      bumpMap: brushedTex,
      bumpScale: 0.009,
      envMapIntensity: 1.2,
    }),
    edgeColor: tokens.slateLight,
    edgeOpacity: 0.68,
  });
  layer1.add(l1Chassis.group);

  const channelPlate = createBeveledSlab(THREE, {
    width: 3.7,
    depth: 1.12,
    thickness: 0.06,
    radius: 0.14,
    bevelSize: 0.015,
    bevelThickness: 0.015,
    material: new THREE.MeshPhysicalMaterial({
      color: tokens.isLight ? tokens.porcelain : 0x10141a,
      roughness: 0.32,
      metalness: 0.14,
      clearcoat: 0.9,
      envMapIntensity: 1.1,
    }),
    edgeColor: tokens.slateMain,
    edgeOpacity: 0.75,
  });
  channelPlate.group.position.set(0, 0.18, 0.05);
  layer1.add(channelPlate.group);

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

  // Live 500 Hz HID Clock Waveform — Strictly Signature Slate Blue (#22303F + #7A94B0)
  const waveSamples = 96;
  const wavePositions = new Float32Array(waveSamples * 3);
  const waveGeo = new THREE.BufferGeometry();
  waveGeo.setAttribute("position", new THREE.BufferAttribute(wavePositions, 3));
  const waveLine = new THREE.Line(
    waveGeo,
    new THREE.LineBasicMaterial({
      color: tokens.isLight ? tokens.slateDarkest : tokens.slateLight,
      transparent: true,
      opacity: 0.96,
    })
  );
  layer1.add(waveLine);

  const wave2Positions = new Float32Array(waveSamples * 3);
  const wave2Geo = new THREE.BufferGeometry();
  wave2Geo.setAttribute("position", new THREE.BufferAttribute(wave2Positions, 3));
  const wave2Line = new THREE.Line(
    wave2Geo,
    new THREE.LineBasicMaterial({
      color: tokens.slateMain,
      transparent: true,
      opacity: 0.85,
    })
  );
  layer1.add(wave2Line);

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
      opacity: tokens.isLight ? 0.72 : 0.52,
      clearcoat: 1.0,
      clearcoatRoughness: 0.16,
      envMapIntensity: 1.3,
    }),
    edgeColor: tokens.slateInk,
    edgeOpacity: 0.8,
  });
  layer2.add(l2Slab.group);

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

  // 14 Semantic Floating UIA Wireframe Bounding Boxes — Strictly Slate Blue Ramp!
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
      color: spec.key ? tokens.slateInk : tokens.slateLight,
      roughness: 0.24,
      metalness: 0.12,
      transparent: true,
      opacity: spec.key ? 0.28 : 0.12,
      depthWrite: false,
    });
    boxGroup.add(new THREE.Mesh(boxGeo, fillMat));

    const edgeMat = new THREE.LineBasicMaterial({
      color: spec.key ? tokens.slateDarkest : tokens.slateInk,
      transparent: true,
      opacity: spec.key ? 0.9 : 0.65,
    });
    boxGroup.add(new THREE.LineSegments(new THREE.EdgesGeometry(boxGeo), edgeMat));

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

  // Sweeping Slate-Blue Architectural Scanline Bar across Layer 2
  const scanBarGroup = new THREE.Group();
  const scanCore = new THREE.Mesh(
    new THREE.BoxGeometry(0.055, 0.42, slabD - 0.28),
    new THREE.MeshBasicMaterial({
      color: tokens.slateInk,
      transparent: true,
      opacity: 0.88,
    })
  );
  scanCore.position.y = 0.28;
  scanBarGroup.add(scanCore);

  const scanPlane = new THREE.Mesh(
    new THREE.PlaneGeometry(0.65, slabD - 0.3),
    new THREE.MeshBasicMaterial({
      color: tokens.slateMain,
      transparent: true,
      opacity: tokens.isLight ? 0.18 : 0.22,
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
  // LAYER 4 (Top): Isolated Signed Browser Window + 1:1 Slate-Blue Proxy Orbital Ring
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
      metalness: tokens.isLight ? 0.1 : 0.55,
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

  const chromeRail = createBeveledSlab(THREE, {
    width: slabW - 0.34,
    depth: 0.36,
    thickness: 0.04,
    radius: 0.08,
    bevelSize: 0.008,
    bevelThickness: 0.008,
    material: new THREE.MeshStandardMaterial({
      color: tokens.isLight ? tokens.porcelainMid : 0x1e2228,
      roughness: 0.45,
      metalness: 0.18,
    }),
    edgeColor: tokens.borderGrey,
    edgeOpacity: 0.7,
  });
  chromeRail.group.position.set(0, 0.115, -1.16);
  layer4.add(chromeRail.group);

  const dotGeo = new THREE.CylinderGeometry(0.045, 0.045, 0.045, 16);
  for (let i = 0; i < 3; i++) {
    const dot = new THREE.Mesh(
      dotGeo,
      new THREE.MeshStandardMaterial({
        color: i === 0 ? tokens.charcoal : tokens.neutralLight,
        roughness: 0.38,
        metalness: 0.3,
      })
    );
    dot.position.set(-1.82 + i * 0.16, 0.135, -1.16);
    layer4.add(dot);
  }

  const addrBar = new THREE.Mesh(
    new THREE.BoxGeometry(2.1, 0.03, 0.14),
    new THREE.MeshStandardMaterial({
      color: tokens.isLight ? tokens.porcelainBright : 0x11151d,
      roughness: 0.4,
      metalness: 0.12,
    })
  );
  addrBar.position.set(0.1, 0.14, -1.16);
  layer4.add(addrBar);

  // Verified signed-binary indicator dot in deep Slate Blue (#4F6782)
  const signedDot = new THREE.Mesh(
    new THREE.CylinderGeometry(0.055, 0.055, 0.05, 18),
    new THREE.MeshStandardMaterial({
      color: tokens.slateInk,
      roughness: 0.28,
      metalness: 0.5,
    })
  );
  signedDot.position.set(1.85, 0.14, -1.16);
  layer4.add(signedDot);

  const cardMat = new THREE.MeshPhysicalMaterial({
    color: tokens.glassColor,
    roughness: 0.28,
    metalness: 0.12,
    transparent: true,
    opacity: tokens.isLight ? 0.84 : 0.65,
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
    edgeOpacity: 0.68,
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
    edgeOpacity: 0.68,
  });
  sideCard.group.position.set(1.36, 0.12, 0.18);
  layer4.add(sideCard.group);

  // 1:1 Dedicated Brushed Slate-Blue Proxy Orbital Ring encircling Layer 4
  const proxyOrbitGroup = new THREE.Group();
  proxyOrbitGroup.rotation.z = 0.06;
  const proxyRing = new THREE.Mesh(
    new THREE.TorusGeometry(3.02, 0.036, 14, 96),
    new THREE.MeshStandardMaterial({
      color: tokens.slateInk,
      metalness: 0.74,
      roughness: 0.32,
      bumpMap: brushedTex,
      bumpScale: 0.005,
      envMapIntensity: 1.25,
    })
  );
  proxyRing.rotation.x = Math.PI * 0.5;
  proxyRing.scale.set(1.0, 0.78, 1.0);
  proxyOrbitGroup.add(proxyRing);

  const proxyInnerHalo = new THREE.Mesh(
    new THREE.TorusGeometry(2.88, 0.014, 8, 96),
    new THREE.MeshBasicMaterial({
      color: tokens.slateLight,
      transparent: true,
      opacity: 0.72,
    })
  );
  proxyInnerHalo.rotation.x = Math.PI * 0.5;
  proxyInnerHalo.scale.set(1.0, 0.78, 1.0);
  proxyOrbitGroup.add(proxyInnerHalo);

  const proxyRelays = [];
  for (let i = 0; i < 4; i++) {
    const rNode = new THREE.Mesh(
      new THREE.OctahedronGeometry(0.11, 0),
      new THREE.MeshStandardMaterial({
        color: i % 2 === 0 ? tokens.slateDarkest : tokens.slateMain,
        metalness: 0.72,
        roughness: 0.3,
      })
    );
    proxyOrbitGroup.add(rNode);
    proxyRelays.push({ mesh: rNode, baseAngle: (i / 4) * Math.PI * 2 });
  }
  layer4.add(proxyOrbitGroup);
  stackRoot.add(layer4);

  // =========================================================================
  // LAYER 3 (Side Gate): Gleaming Brushed Slate-Blue Armor Shield Deflecting
  //                      a Harsh Matte-Charcoal/Grey Dashed :9222 CDP Probe!
  // =========================================================================
  const cdpGateGroup = new THREE.Group();
  cdpGateGroup.position.set(3.25, 0.45, 0.05);
  stackRoot.add(cdpGateGroup);

  const shieldFrameShape = createRoundedRectShape(THREE, 2.35, 2.55, 0.24);
  const shieldGeo = new THREE.ExtrudeGeometry(shieldFrameShape, {
    depth: 0.16,
    bevelEnabled: true,
    bevelSegments: 4,
    bevelSize: 0.036,
    bevelThickness: 0.032,
    curveSegments: 14,
  });
  shieldGeo.center();
  shieldGeo.rotateY(Math.PI * 0.5);

  const shieldCoreMesh = new THREE.Mesh(
    shieldGeo,
    new THREE.MeshPhysicalMaterial({
      color: tokens.slateDarkest,
      metalness: 0.8,
      roughness: 0.32,
      bumpMap: brushedTex,
      bumpScale: 0.01,
      clearcoat: 0.65,
      clearcoatRoughness: 0.16,
      envMapIntensity: 1.35,
    })
  );
  cdpGateGroup.add(shieldCoreMesh);

  cdpGateGroup.add(
    new THREE.LineSegments(
      new THREE.EdgesGeometry(shieldGeo, 20),
      new THREE.LineBasicMaterial({
        color: tokens.slateLight,
        transparent: true,
        opacity: 0.82,
      })
    )
  );

  // 3 Interlocking machined porcelain/slate armor ribs on outer face of shield
  const ribMat = new THREE.MeshStandardMaterial({
    color: tokens.isLight ? tokens.porcelain : tokens.slateMain,
    metalness: tokens.isLight ? 0.28 : 0.72,
    roughness: 0.36,
  });
  for (let i = -1; i <= 1; i++) {
    const rib = new THREE.Mesh(new THREE.BoxGeometry(0.08, 0.44, 1.92), ribMat);
    rib.position.set(0.12, i * 0.68, 0);
    cdpGateGroup.add(rib);
  }

  // Signature Slate-Blue perimeter vertical seal bar on inner face (zero green!)
  const sealBar = new THREE.Mesh(
    new THREE.BoxGeometry(0.065, 2.15, 0.11),
    new THREE.MeshStandardMaterial({
      color: tokens.slateInk,
      roughness: 0.28,
      metalness: 0.65,
    })
  );
  sealBar.position.set(-0.13, 0, 0);
  cdpGateGroup.add(sealBar);

  // Hexagonal defensive ripple rings expanding in Slate Blue (#4F6782 / #7A94B0)
  const rippleRings = [];
  for (let i = 0; i < 3; i++) {
    const rMat = new THREE.MeshBasicMaterial({
      color: i === 0 ? tokens.slateInk : tokens.slateMain,
      transparent: true,
      opacity: 0,
      depthWrite: false,
    });
    const rMesh = new THREE.Mesh(new THREE.TorusGeometry(0.32, 0.024, 8, 6), rMat);
    rMesh.rotation.y = Math.PI * 0.5;
    rMesh.position.set(0.18, 0.05, 0);
    cdpGateGroup.add(rMesh);
    rippleRings.push({ mesh: rMesh, mat: rMat, delay: i * 0.16 });
  }

  // Incoming Cold Matte-Charcoal/Grey Dashed :9222 Probe Beam (zero red!)
  const probeOriginX = 3.2;
  const probeHitX = 0.18;
  const probeBeamLen = probeOriginX - probeHitX;
  const probeDashCount = 14;
  const probeDashGroup = new THREE.Group();
  const probeDashMat = new THREE.MeshStandardMaterial({
    color: tokens.graphite,
    roughness: 0.65,
    metalness: 0.18,
    transparent: true,
    opacity: 0,
  });
  const probeDashes = [];
  const dashStep = probeBeamLen / probeDashCount;
  for (let i = 0; i < probeDashCount; i++) {
    const dash = new THREE.Mesh(
      new THREE.BoxGeometry(dashStep * 0.62, 0.082, 0.082),
      probeDashMat
    );
    probeDashGroup.add(dash);
    probeDashes.push(dash);
  }
  cdpGateGroup.add(probeDashGroup);

  const probeSleeveMat = new THREE.LineBasicMaterial({
    color: tokens.neutralLight,
    transparent: true,
    opacity: 0,
  });
  const probeSleeve = new THREE.LineSegments(
    new THREE.EdgesGeometry(new THREE.BoxGeometry(1, 0.22, 0.22)),
    probeSleeveMat
  );
  cdpGateGroup.add(probeSleeve);

  // Deflected Matte-Charcoal/Grey Dashed Ricochet Beam bouncing sharply upward-right
  const ricochetDir = new THREE.Vector3(0.72, 0.64, 0.26).normalize();
  const ricochetQuat = new THREE.Quaternion().setFromUnitVectors(
    new THREE.Vector3(0, 1, 0),
    ricochetDir
  );
  const ricochetGroup = new THREE.Group();
  ricochetGroup.position.set(0.19, 0.05, 0);
  ricochetGroup.quaternion.copy(ricochetQuat);
  const ricochetMat = new THREE.MeshStandardMaterial({
    color: tokens.neutralMid,
    roughness: 0.6,
    metalness: 0.2,
    transparent: true,
    opacity: 0,
  });
  const ricochetDashCount = 10;
  const ricochetDashes = [];
  for (let i = 0; i < ricochetDashCount; i++) {
    const rd = new THREE.Mesh(new THREE.BoxGeometry(0.062, 0.17, 0.062), ricochetMat);
    ricochetGroup.add(rd);
    ricochetDashes.push(rd);
  }
  cdpGateGroup.add(ricochetGroup);

  // Neutral Charcoal Impact Flash + 28 Graphite Deflection Sparks (zero red!)
  const hitFlareMat = createHaloSpriteMaterial(THREE, haloCharcoalTex, tokens.isLight, 0);
  const hitFlare = new THREE.Sprite(hitFlareMat);
  hitFlare.position.set(0.22, 0.05, 0);
  hitFlare.scale.set(1.4, 1.4, 1);
  cdpGateGroup.add(hitFlare);

  const deflectCount = 28;
  const deflectSparks = new THREE.InstancedMesh(
    new THREE.OctahedronGeometry(0.042, 0),
    new THREE.MeshStandardMaterial({
      color: 0xffffff,
      roughness: 0.45,
      metalness: 0.35,
    }),
    deflectCount
  );
  const cDefDark = new THREE.Color(tokens.graphite);
  const cDefLight = new THREE.Color(tokens.neutralLight);
  const deflectData = [];
  for (let i = 0; i < deflectCount; i++) {
    deflectSparks.setColorAt(i, i % 2 === 0 ? cDefDark : cDefLight);
    deflectData.push({
      vx: seededRange(rng, 0.9, 3.6),
      vy: seededRange(rng, -0.8, 3.4),
      vz: seededRange(rng, -1.6, 1.6),
      phase: seededRange(rng, 0, 1),
      scale: seededRange(rng, 0.55, 1.25),
    });
  }
  if (deflectSparks.instanceColor) deflectSparks.instanceColor.needsUpdate = true;
  cdpGateGroup.add(deflectSparks);

  // =========================================================================
  // VERTICAL SIGNAL CONDUITS (6 Slate-Blue Fiber Columns: Layer 1 <-> Layer 2 <-> Layer 4)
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
      color: cc.up ? tokens.slateInk : tokens.slateLight,
      transparent: true,
      opacity: tokens.isLight ? 0.44 : 0.48,
    });
    const colMesh = new THREE.Mesh(colGeo, colMat);
    colMesh.position.set(cc.x, 0, cc.z);
    conduitGroup.add(colMesh);
    conduitColumns.push({ mesh: colMesh, mat: colMat, coord: cc });

    for (let p = 0; p < 4; p++) {
      const pMesh = new THREE.Mesh(
        pulseGeo,
        new THREE.MeshStandardMaterial({
          color: cc.up ? tokens.slateDarkest : tokens.slateMain,
          metalness: 0.55,
          roughness: 0.26,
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

  const centerHaloMat = createHaloSpriteMaterial(THREE, haloSlateTex, tokens.isLight, 0.2);
  const centerHalo = new THREE.Sprite(centerHaloMat);
  centerHalo.position.set(0, 0.35, 0);
  centerHalo.scale.set(3.4, 3.4, 1);
  stackRoot.add(centerHalo);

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

    const explodeU = easeInOutCubic(smoothstep(explodeStart, explodeEnd, clampedT));
    const yL1 = lerp(-0.36, -1.18, explodeU);
    const yL2 = lerp(0.0, 0.14, explodeU);
    const yL4 = lerp(0.38, 1.56, explodeU);

    layer1.position.y = yL1;
    layer2.position.y = yL2;
    layer4.position.y = yL4;

    const breath = Math.sin(clampedT * 1.9) * 0.03 * explodeU;
    layer2.position.y += breath * 0.5;
    layer4.position.y += breath;

    // Layer 1: 500 Hz HID Clock Waveform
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

    // Layer 2: Sweeping UIA Scanline + Semantic Boxes
    const scanPhase = ((clampedT * 0.42) % 1.0) * 2.0 - 1.0;
    const scanX = scanPhase * (slabW * 0.46);
    scanBarGroup.position.x = scanX;

    for (let i = 0; i < uiaNodes.length; i++) {
      const node = uiaNodes[i];
      const dist = Math.abs(node.spec.x - scanX);
      const scanHit = smoothstep(0.95, 0.0, dist);
      const lift = explodeU * (node.liftSeed + scanHit * 0.22);
      node.group.position.y = node.baseY + lift;
      node.fillMat.opacity = (node.spec.key ? 0.24 : 0.11) + scanHit * 0.34;
      node.edgeMat.opacity = 0.58 + scanHit * 0.42;
    }

    // Layer 4: Rotating 1:1 Proxy Orbital Ring
    proxyOrbitGroup.rotation.y = clampedT * 0.48;
    for (let i = 0; i < proxyRelays.length; i++) {
      const pr = proxyRelays[i];
      const ang = pr.baseAngle + clampedT * 0.72;
      pr.mesh.position.set(Math.cos(ang) * 3.02, 0, Math.sin(ang) * 3.02 * 0.78);
      pr.mesh.rotation.y = clampedT * 2.2 + i;
    }

    // Layer 3: Brushed Slate-Blue Shield & Matte Charcoal Dashed :9222 Probe Deflection
    const gateSlide = easeOutCubic(smoothstep(explodeStart, explodeEnd * 0.92, clampedT));
    cdpGateGroup.position.x = lerp(2.75, 3.38, gateSlide);
    cdpGateGroup.position.y = lerp(0.1, 0.35, explodeU);

    const probeDt = clampedT - cdpProbeAt;
    const probeAdvance = clamp01(probeDt / 0.36);
    const hitActive = probeDt >= 0.32;
    const postHitT = Math.max(0, probeDt - 0.32);

    if (probeAdvance > 0.01) {
      const len = Math.max(0.05, probeBeamLen * probeAdvance);
      const pulse = 0.85 + 0.15 * Math.sin(clampedT * 24);
      probeDashGroup.visible = true;
      probeDashMat.opacity = 0.9 * pulse;
      const scrollPhase = (clampedT * 2.8) % 1.0;

      for (let i = 0; i < probeDashCount; i++) {
        const u = (i + scrollPhase) / probeDashCount;
        const distFromOrigin = u * probeBeamLen;
        const dash = probeDashes[i];
        dash.visible = distFromOrigin <= len;
        dash.position.set(probeOriginX - distFromOrigin, 0.05, 0);
      }

      probeSleeve.visible = true;
      probeSleeve.scale.set(len, 1, 1);
      probeSleeve.position.set(probeOriginX - len * 0.5, 0.05, 0);
      probeSleeveMat.opacity = 0.58 * pulse;
    } else {
      probeDashGroup.visible = false;
      probeSleeve.visible = false;
    }

    if (hitActive) {
      const ricLen = Math.min(2.6, easeOutCubic(clamp01(postHitT / 0.32)) * 2.6);
      ricochetGroup.visible = true;
      ricochetMat.opacity = 0.82 * (0.8 + 0.2 * Math.sin(clampedT * 20));
      const ricScroll = (postHitT * 3.2) % 1.0;

      for (let i = 0; i < ricochetDashCount; i++) {
        const u = (i + ricScroll) / ricochetDashCount;
        const d = u * 2.6;
        const rd = ricochetDashes[i];
        rd.visible = d <= ricLen;
        rd.position.set(0, d, 0);
        rd.scale.setScalar(1 - u * 0.35);
      }

      hitFlare.visible = true;
      hitFlareMat.opacity = 0.45 + 0.18 * Math.sin(clampedT * 16);
      const fScale = 1.2 + 0.2 * Math.sin(clampedT * 14);
      hitFlare.scale.set(fScale, fScale, 1);

      for (let i = 0; i < rippleRings.length; i++) {
        const rr = rippleRings[i];
        const cycle = (postHitT + rr.delay * 3.0) % 1.1;
        const u = clamp01(cycle / 1.1);
        rr.mesh.visible = true;
        rr.mesh.scale.setScalar(0.75 + easeOutCubic(u) * 3.1);
        rr.mat.opacity = (1 - u) * 0.85;
      }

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

      cdpGateGroup.position.x += Math.sin(postHitT * 38) * 0.015 * Math.exp(-postHitT * 2.2);
    } else {
      ricochetGroup.visible = false;
      hitFlare.visible = false;
      deflectSparks.visible = false;
      for (const rr of rippleRings) rr.mesh.visible = false;
    }

    // Vertical Signal Conduits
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

    centerHaloMat.opacity = (0.12 + 0.12 * explodeU) * (tokens.isLight ? 0.85 : 1.0);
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
