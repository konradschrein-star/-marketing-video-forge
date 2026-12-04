/**
 * scene_appmap_graph.js
 * Module 3 — 3D Coordinate-Free AppMap Semantic Constellation (41 Nodes) &
 * Volumetric Boolean Occlusion Subtraction Field.
 *
 * STRICT TUBEAPI MONOCHROME + SLATE BLUE PALETTE (zero red, zero yellow/ochre, zero green):
 *  - 41 semantic nodes across 5 structured workflow clusters (`Dashboard [8] -> Upload Modal [9]
 *    -> Details [10] -> Visibility [8] -> Read-Back Verify [6]`), finished in porcelain white,
 *    brushed charcoal, and TubeAPI Slate Blue (`#22303F` / `#4F6782` / `#7A94B0`) linked by
 *    curved Bezier fiber filaments and Slate Blue telemetry pulses.
 *  - Seamless dive into Node #21 unfolding a sculptural 6x4 (24-tile) 3D Spatial Hitbox Volume:
 *      - Frosted dark-charcoal hatched glass occlusion slab (`#2C2C2F` @ 30% opacity) slides
 *        across the upper-right region.
 *      - Occluded cells depress cleanly `-Z` into muted pale neutral grey (`#E4E4E7` / `#9B9BA1`).
 *      - Exposed safe clickable pocket stands proud in crisp signature Slate Blue (`#4F6782` /
 *        `#7A94B0`) with a precision deep-slate & obsidian (`#22303F` / `#0A0A0B`) target reticle
 *        snapped dead-center inside the highest-clearance safe pocket!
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
  createBeveledSlab,
  createRoundedRectShape,
  applyCameraKeyframes,
  setEnvironmentSweep,
  disposeStudioScene,
} from "./_three_studio.js";

/**
 * Procedural frosted dark-charcoal diagonal hatch texture for the sliding Occlusion Glass Slab.
 * Strictly neutral charcoal `#2C2C2F` (zero yellow/amber/red).
 */
function createOcclusionHatchTexture(THREE, isLight) {
  const size = 256;
  const c = document.createElement("canvas");
  c.width = size;
  c.height = size;
  const ctx = c.getContext("2d");

  ctx.fillStyle = isLight ? "rgba(44, 44, 47, 0.24)" : "rgba(210, 210, 213, 0.16)";
  ctx.fillRect(0, 0, size, size);

  ctx.strokeStyle = isLight ? "rgba(44, 44, 47, 0.42)" : "rgba(210, 210, 213, 0.34)";
  ctx.lineWidth = 3;
  const step = 24;
  for (let i = -size; i < size * 2; i += step) {
    ctx.beginPath();
    ctx.moveTo(i, 0);
    ctx.lineTo(i + size, size);
    ctx.stroke();
  }

  ctx.strokeStyle = isLight ? "rgba(44, 44, 47, 0.82)" : "rgba(210, 210, 213, 0.72)";
  ctx.lineWidth = 6;
  ctx.strokeRect(4, 4, size - 8, size - 8);

  const tex = new THREE.CanvasTexture(c);
  if ("SRGBColorSpace" in THREE) {
    tex.colorSpace = THREE.SRGBColorSpace;
  }
  tex.needsUpdate = true;
  return tex;
}

/**
 * Factory for Module 3: `scene_appmap_graph.js`
 */
export function createScene(THREE, canvas, width, height, options = {}) {
  const theme = options.theme ?? "light";
  const tokens = getThemeTokens(theme);
  const phaseMode = options.phaseMode ?? "full";
  const duration = Math.max(0.5, options.duration ?? 5.5);
  const occlusionStart = options.occlusionStart ?? duration * 0.4;
  const seed = options.seed ?? 41041;
  const camOffset = options.cameraOffset ?? [0, 0, 0];
  const rng = mulberry32(seed);

  const renderer = createStudioRenderer(THREE, canvas, width, height, {
    exposure: options.exposure ?? tokens.exposure,
  });
  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(37, width / height, 0.1, 160);

  const studioEnv = createStudioEnvironment(THREE, renderer, { theme });
  scene.environment = studioEnv.texture;
  if ("environmentIntensity" in scene) {
    scene.environmentIntensity = tokens.envIntensity;
  }
  addStudioLighting(THREE, scene, { theme });

  const brushedTex = createBrushedMetalTexture(THREE, seed + 17);
  const gridTex = createArchitecturalGridTexture(THREE, {
    cells: 16,
    majorColor: tokens.gridMajorRgba,
    lineColor: tokens.gridMinorRgba,
    crossColor: tokens.gridCrossRgba,
  });
  const contactTex = createContactShadowTexture(THREE, 256, tokens.isLight);
  const hatchTex = createOcclusionHatchTexture(THREE, tokens.isLight);
  const haloSlateTex = createRadialGlowTexture(
    THREE,
    tokens.haloSlateCore,
    tokens.haloSlateMid,
    "rgba(79, 103, 130, 0)"
  );

  const floorGrid = new THREE.Mesh(
    new THREE.PlaneGeometry(16.0, 10.0),
    new THREE.MeshBasicMaterial({
      map: gridTex,
      transparent: true,
      opacity: tokens.isLight ? 0.58 : 0.45,
      depthWrite: false,
    })
  );
  floorGrid.rotation.x = -Math.PI * 0.5;
  floorGrid.position.set(0, -2.35, 0);
  scene.add(floorGrid);

  // =========================================================================
  // PART 1: 41-NODE 5-STAGE SEMANTIC CONSTELLATION (Pure Neutral + Slate Blue ONLY)
  // =========================================================================
  const constellationGroup = new THREE.Group();
  scene.add(constellationGroup);

  const stageSpecs = [
    { name: "Dashboard", count: 8, center: [-5.1, 0.15, 0.55], radius: 1.05, color: tokens.neutralMid },
    { name: "Upload Modal", count: 9, center: [-2.65, 0.55, -0.45], radius: 1.15, color: tokens.slateMain },
    { name: "Details", count: 10, center: [0.0, 0.25, 0.3], radius: 1.25, color: tokens.slateInk },
    { name: "Visibility", count: 8, center: [2.7, 0.5, -0.35], radius: 1.08, color: tokens.slateMain },
    { name: "Read-Back Verify", count: 6, center: [5.15, 0.2, 0.35], radius: 0.95, color: tokens.slateDarkest },
  ];

  const nodes = [];
  let globalIdx = 0;
  let heroNodeIndex = 20;

  const nodeOctGeo = new THREE.OctahedronGeometry(0.165, 0);
  const nodeEdgeGeo = new THREE.EdgesGeometry(nodeOctGeo, 12);
  const nodeRingGeo = new THREE.TorusGeometry(0.24, 0.015, 8, 28);

  for (let s = 0; s < stageSpecs.length; s++) {
    const st = stageSpecs[s];

    const stageHaloRing = new THREE.Mesh(
      new THREE.TorusGeometry(st.radius * 1.12, 0.014, 8, 56),
      new THREE.MeshBasicMaterial({
        color: s === 2 || s === 4 ? tokens.slateMain : tokens.borderGrey,
        transparent: true,
        opacity: tokens.isLight ? 0.7 : 0.35,
      })
    );
    stageHaloRing.rotation.x = Math.PI * 0.5;
    stageHaloRing.position.set(st.center[0], st.center[1] - 0.85, st.center[2]);
    constellationGroup.add(stageHaloRing);

    for (let k = 0; k < st.count; k++) {
      const isClusterAnchor = k === 0;
      const isHero = s === 2 && k === 0;
      if (isHero) heroNodeIndex = globalIdx;

      let pos;
      if (isClusterAnchor) {
        pos = new THREE.Vector3(st.center[0], st.center[1], st.center[2]);
      } else {
        const frac = k / st.count;
        const theta = k * 2.39996 + s * 1.1;
        const phi = Math.acos(1 - 2 * clamp(frac * 0.88 + 0.06, 0.05, 0.95));
        const r = st.radius * seededRange(rng, 0.58, 1.05);
        pos = new THREE.Vector3(
          st.center[0] + Math.sin(phi) * Math.cos(theta) * r * 0.88,
          st.center[1] + Math.cos(phi) * r * 0.78,
          st.center[2] + Math.sin(phi) * Math.sin(theta) * r * 0.88
        );
      }

      const nodeGroup = new THREE.Group();
      const baseScale = isHero ? 1.55 : isClusterAnchor ? 1.25 : seededRange(rng, 0.72, 1.04);

      const coreMat = new THREE.MeshPhysicalMaterial({
        color: isHero
          ? tokens.slateDarkest
          : isClusterAnchor
            ? st.color
            : tokens.isLight
              ? tokens.porcelainBright
              : tokens.porcelainBright,
        metalness: isClusterAnchor || isHero ? 0.62 : 0.22,
        roughness: 0.28,
        clearcoat: 1.0,
        clearcoatRoughness: 0.14,
        envMapIntensity: 1.2,
      });
      nodeGroup.add(new THREE.Mesh(nodeOctGeo, coreMat));

      const edgeMat = new THREE.LineBasicMaterial({
        color: isHero || s === 4 ? tokens.slateDarkest : st.color,
        transparent: true,
        opacity: isClusterAnchor ? 0.92 : 0.68,
      });
      nodeGroup.add(new THREE.LineSegments(nodeEdgeGeo, edgeMat));

      let collar = null;
      if (isClusterAnchor || k % 3 === 0) {
        collar = new THREE.Mesh(
          nodeRingGeo,
          new THREE.MeshBasicMaterial({
            color: isHero || s === 4 ? tokens.slateInk : tokens.slateMain,
            transparent: true,
            opacity: isHero ? 0.94 : 0.48,
          })
        );
        collar.rotation.set(seededRange(rng, -0.6, 0.6), seededRange(rng, 0, Math.PI), 0);
        nodeGroup.add(collar);
      }

      nodeGroup.position.copy(pos);
      nodeGroup.scale.setScalar(baseScale);
      constellationGroup.add(nodeGroup);

      nodes.push({
        id: globalIdx,
        stage: s,
        isAnchor: isClusterAnchor,
        isHero,
        pos,
        group: nodeGroup,
        collar,
        baseScale,
        bobPhase: seededRange(rng, 0, Math.PI * 2),
      });
      globalIdx++;
    }
  }

  const edges = [];
  const stageAnchors = nodes.filter((n) => n.isAnchor);

  function addFiberEdge(nodeA, nodeB, isBackbone = false) {
    const mid = nodeA.pos.clone().add(nodeB.pos).multiplyScalar(0.5);
    const dist = nodeA.pos.distanceTo(nodeB.pos);
    mid.y += (isBackbone ? 0.42 : seededRange(rng, -0.22, 0.34)) * clamp(dist * 0.35, 0.25, 1.1);
    mid.z += seededRange(rng, -0.25, 0.25);

    const curve = new THREE.QuadraticBezierCurve3(nodeA.pos, mid, nodeB.pos);
    const pts = curve.getPoints(28);
    const lineGeo = new THREE.BufferGeometry().setFromPoints(pts);

    const lineMat = new THREE.LineBasicMaterial({
      color: isBackbone ? tokens.slateInk : tokens.isLight ? tokens.borderGrey : tokens.slateInk,
      transparent: true,
      opacity: isBackbone ? 0.86 : tokens.isLight ? 0.65 : 0.42,
    });
    constellationGroup.add(new THREE.Line(lineGeo, lineMat));

    if (isBackbone) {
      const spineMesh = new THREE.Mesh(
        new THREE.TubeGeometry(curve, 32, 0.026, 8, false),
        new THREE.MeshStandardMaterial({
          color: nodeB.stage === 4 ? tokens.slateDarkest : tokens.slateInk,
          metalness: 0.55,
          roughness: 0.3,
          transparent: true,
          opacity: 0.86,
        })
      );
      constellationGroup.add(spineMesh);
    }

    edges.push({ curve, isBackbone, stage: nodeA.stage });
  }

  for (let s = 0; s < stageAnchors.length - 1; s++) {
    addFiberEdge(stageAnchors[s], stageAnchors[s + 1], true);
  }

  for (let i = 0; i < nodes.length; i++) {
    const n = nodes[i];
    if (!n.isAnchor) {
      addFiberEdge(stageAnchors[n.stage], n, false);
    }
    if (n.stage < 4 && i % 3 === 1) {
      const nextStageNodes = nodes.filter((m) => m.stage === n.stage + 1);
      const target = nextStageNodes[i % nextStageNodes.length];
      if (target) addFiberEdge(n, target, false);
    }
  }

  // 32 Traveling Telemetry Pulses strictly in TubeAPI Slate Blue (#22303F / #4F6782 / #7A94B0)
  const pulseCount = 32;
  const pulseInstanced = new THREE.InstancedMesh(
    new THREE.SphereGeometry(0.055, 12, 12),
    new THREE.MeshStandardMaterial({
      color: 0xffffff,
      metalness: 0.45,
      roughness: 0.24,
    }),
    pulseCount
  );
  const pulseData = [];
  const colDeep = new THREE.Color(tokens.slateDarkest);
  const colInk = new THREE.Color(tokens.slateInk);
  const colMain = new THREE.Color(tokens.slateMain);
  for (let i = 0; i < pulseCount; i++) {
    const edgeIdx = i < 12 ? i % 4 : (i * 5) % edges.length;
    pulseData.push({
      edge: edges[edgeIdx],
      offset: seededRange(rng, 0, 1),
      speed: seededRange(rng, 0.28, 0.56),
      scale: i < 12 ? 1.25 : 0.85,
    });
    pulseInstanced.setColorAt(i, i < 12 ? colDeep : i % 2 === 0 ? colInk : colMain);
  }
  if (pulseInstanced.instanceColor) pulseInstanced.instanceColor.needsUpdate = true;
  constellationGroup.add(pulseInstanced);

  const heroAnchorPos = nodes[heroNodeIndex].pos.clone();
  const heroHalo = new THREE.Sprite(
    createHaloSpriteMaterial(THREE, haloSlateTex, tokens.isLight, 0.5)
  );
  heroHalo.position.copy(heroAnchorPos);
  heroHalo.scale.set(1.6, 1.6, 1);
  constellationGroup.add(heroHalo);

  // =========================================================================
  // PART 2: 3D SPATIAL HITBOX VOLUME & BOOLEAN OCCLUSION SOLVER
  // Matte Porcelain Tiles + Frosted Dark-Charcoal Hatched Occluder + Signature Slate-Blue Safe Pocket!
  // =========================================================================
  const solverGroup = new THREE.Group();
  solverGroup.position.copy(heroAnchorPos);
  scene.add(solverGroup);

  const hitW = 3.24;
  const hitH = 2.12;
  const frameOuter = createBeveledSlab(THREE, {
    width: hitW + 0.26,
    depth: hitH + 0.26,
    thickness: 0.14,
    radius: 0.22,
    bevelSize: 0.025,
    bevelThickness: 0.02,
    horizontal: false,
    material: new THREE.MeshPhysicalMaterial({
      color: tokens.isLight ? tokens.porcelainBright : 0x13161b,
      roughness: 0.42,
      metalness: tokens.isLight ? 0.08 : 0.55,
      transparent: true,
      opacity: tokens.isLight ? 0.94 : 0.82,
      clearcoat: 0.85,
    }),
    edgeColor: tokens.slatePale,
    edgeOpacity: 0.9,
  });
  frameOuter.group.position.z = -0.14;
  solverGroup.add(frameOuter.group);

  const solverShadow = new THREE.Mesh(
    new THREE.PlaneGeometry(5.8, 3.2),
    new THREE.MeshBasicMaterial({
      map: contactTex,
      transparent: true,
      opacity: tokens.isLight ? 0.62 : 0.55,
      depthWrite: false,
    })
  );
  solverShadow.rotation.x = -Math.PI * 0.5;
  solverShadow.position.set(0, -1.65, 0);
  solverGroup.add(solverShadow);

  // 6 x 4 = 24 Volumetric Sculpted Tiles
  // Start matte porcelain -> occluded tiles depress into pale grey (#E4E4E7) ->
  // safe exposed pocket glows crisp TubeAPI Slate Blue (#4F6782 / #7A94B0)!
  const gridCols = 6;
  const gridRows = 4;
  const cellGap = 0.048;
  const cellW = (hitW - cellGap * (gridCols + 1)) / gridCols;
  const cellH = (hitH - cellGap * (gridRows + 1)) / gridRows;
  const cellDepth = 0.12;
  const cellGeo = new THREE.BoxGeometry(cellW, cellH, cellDepth);
  const cellEdgeGeo = new THREE.EdgesGeometry(cellGeo);

  const hitboxCells = [];
  for (let r = 0; r < gridRows; r++) {
    for (let c = 0; c < gridCols; c++) {
      const cx = -hitW * 0.5 + cellGap + cellW * 0.5 + c * (cellW + cellGap);
      const cy = -hitH * 0.5 + cellGap + cellH * 0.5 + r * (cellH + cellGap);

      const cellGroup = new THREE.Group();
      const fillMat = new THREE.MeshPhysicalMaterial({
        color: tokens.porcelain,
        roughness: 0.34,
        metalness: 0.25,
        bumpMap: brushedTex,
        bumpScale: 0.004,
        transparent: true,
        opacity: 0.92,
        clearcoat: 0.85,
      });
      cellGroup.add(new THREE.Mesh(cellGeo, fillMat));

      const edgeMat = new THREE.LineBasicMaterial({
        color: tokens.slateDarkest,
        transparent: true,
        opacity: 0.62,
      });
      cellGroup.add(new THREE.LineSegments(cellEdgeGeo, edgeMat));

      cellGroup.position.set(cx, cy, 0.0);
      solverGroup.add(cellGroup);

      hitboxCells.push({
        group: cellGroup,
        fillMat,
        edgeMat,
        cx,
        cy,
        halfW: cellW * 0.5,
        halfH: cellH * 0.5,
      });
    }
  }

  // Sliding Frosted Dark-Charcoal Hatched Occlusion Glass Slab (#2C2C2F @ 30% opacity)
  const occW = 2.28;
  const occH = 1.48;
  const occGroup = new THREE.Group();

  const occShape = createRoundedRectShape(THREE, occW, occH, 0.16);
  const occSlabGeo = new THREE.ExtrudeGeometry(occShape, {
    depth: 0.09,
    bevelEnabled: true,
    bevelSegments: 3,
    bevelSize: 0.022,
    bevelThickness: 0.02,
    curveSegments: 12,
  });
  occSlabGeo.center();

  const occSlabMat = new THREE.MeshPhysicalMaterial({
    color: tokens.charcoal,
    roughness: 0.26,
    metalness: 0.1,
    transparent: true,
    opacity: tokens.isLight ? 0.26 : 0.3,
    clearcoat: 1.0,
    clearcoatRoughness: 0.15,
    depthWrite: false,
  });
  occGroup.add(new THREE.Mesh(occSlabGeo, occSlabMat));

  const occHatchPlane = new THREE.Mesh(
    new THREE.PlaneGeometry(occW - 0.14, occH - 0.14),
    new THREE.MeshBasicMaterial({
      map: hatchTex,
      transparent: true,
      opacity: 0.86,
      depthWrite: false,
    })
  );
  occHatchPlane.position.z = 0.07;
  occGroup.add(occHatchPlane);

  occGroup.add(
    new THREE.LineSegments(
      new THREE.EdgesGeometry(occSlabGeo, 18),
      new THREE.LineBasicMaterial({
        color: tokens.charcoal,
        transparent: true,
        opacity: 0.88,
      })
    )
  );
  occGroup.position.set(2.4, 1.3, 0.36);
  solverGroup.add(occGroup);

  // Precision Obsidian + Deep Slate-Blue Safe Clickable Centroid Reticle (#22303F / #0A0A0B)
  const reticleGroup = new THREE.Group();
  const retOuter = new THREE.Mesh(
    new THREE.TorusGeometry(0.29, 0.028, 12, 48),
    new THREE.MeshStandardMaterial({
      color: tokens.isLight ? tokens.inkBlack : tokens.porcelainBright,
      metalness: 0.72,
      roughness: 0.28,
    })
  );
  reticleGroup.add(retOuter);

  const retInner = new THREE.Mesh(
    new THREE.TorusGeometry(0.145, 0.02, 10, 32),
    new THREE.MeshStandardMaterial({
      color: tokens.porcelainBright,
      metalness: 0.25,
      roughness: 0.22,
    })
  );
  reticleGroup.add(retInner);

  const retDot = new THREE.Mesh(
    new THREE.SphereGeometry(0.055, 16, 16),
    new THREE.MeshStandardMaterial({
      color: tokens.slateDarkest,
      metalness: 0.7,
      roughness: 0.25,
    })
  );
  reticleGroup.add(retDot);

  const tickMat = new THREE.MeshBasicMaterial({
    color: tokens.isLight ? tokens.inkBlack : tokens.slateLight,
  });
  for (let i = 0; i < 4; i++) {
    const ang = (i / 4) * Math.PI * 2;
    const tk = new THREE.Mesh(new THREE.BoxGeometry(0.13, 0.024, 0.024), tickMat);
    tk.position.set(Math.cos(ang) * 0.38, Math.sin(ang) * 0.38, 0);
    tk.rotation.z = ang;
    reticleGroup.add(tk);
  }

  const lockBeam = new THREE.Mesh(
    new THREE.CylinderGeometry(0.018, 0.018, 1.35, 12),
    new THREE.MeshBasicMaterial({
      color: tokens.slateDarkest,
      transparent: true,
      opacity: 0.65,
    })
  );
  lockBeam.rotation.x = Math.PI * 0.5;
  lockBeam.position.z = 0.68;
  reticleGroup.add(lockBeam);

  const retHalo = new THREE.Sprite(
    createHaloSpriteMaterial(THREE, haloSlateTex, tokens.isLight, 0.55)
  );
  retHalo.scale.set(1.35, 1.35, 1);
  reticleGroup.add(retHalo);
  reticleGroup.position.set(0, 0, 0.2);
  solverGroup.add(reticleGroup);

  const hx = heroAnchorPos.x;
  const hy = heroAnchorPos.y;
  const hz = heroAnchorPos.z;

  const camKeyframes =
    phaseMode === "constellation"
      ? [
          { t: 0.0, pos: [-6.4, 2.8, 9.2], target: [-1.2, 0.25, 0.0], fov: 38, roll: 0 },
          { t: duration * 0.5, pos: [0.4, 2.3, 8.6], target: [0.4, 0.3, 0.0], fov: 36, roll: -0.015 },
          { t: duration, pos: [5.4, 2.4, 8.2], target: [1.8, 0.25, 0.0], fov: 36, roll: 0 },
        ]
      : phaseMode === "occlusion"
        ? [
            { t: 0.0, pos: [hx - 1.4, hy + 1.0, hz + 6.4], target: [hx, hy + 0.08, hz], fov: 36, roll: 0 },
            { t: duration * 0.5, pos: [hx - 0.55, hy + 0.65, hz + 5.75], target: [hx - 0.05, hy + 0.05, hz], fov: 35, roll: -0.008 },
            { t: duration, pos: [hx + 0.9, hy + 0.55, hz + 5.95], target: [hx - 0.08, hy + 0.02, hz], fov: 34, roll: 0 },
          ]
        : [
            { t: 0.0, pos: [-4.6, 2.6, 10.6], target: [-0.2, 0.3, 0.0], fov: 38, roll: 0 },
            { t: occlusionStart * 0.82, pos: [-1.2, 1.85, 8.4], target: [hx, hy, hz], fov: 36, roll: -0.015 },
            { t: occlusionStart + 0.65, pos: [hx - 0.95, hy + 0.82, hz + 6.1], target: [hx, hy + 0.08, hz], fov: 36, roll: 0.008 },
            { t: duration * 0.78, pos: [hx + 0.55, hy + 0.62, hz + 5.65], target: [hx - 0.05, hy + 0.06, hz], fov: 35, roll: 0.0 },
            { t: duration, pos: [hx + 0.95, hy + 0.65, hz + 5.85], target: [hx - 0.05, hy + 0.06, hz], fov: 35, roll: 0.0 },
          ];

  const dummy = new THREE.Object3D();
  const cPorcelain = new THREE.Color(tokens.porcelain);
  const cSafeSlate = new THREE.Color(tokens.slateMain);
  const cSafeInk = new THREE.Color(tokens.slateInk);
  const cOccludedGrey = new THREE.Color(tokens.paleGrey);
  const cEdgeSafe = new THREE.Color(tokens.slateDarkest);
  const cEdgeOcc = new THREE.Color(tokens.neutralLight);
  const cTmpSafe = new THREE.Color();

  function renderAt(t) {
    const clampedT = clamp(t, 0, duration + 2);
    setEnvironmentSweep(scene, clampedT * 0.3, 0.05);

    applyCameraKeyframes(THREE, camera, camKeyframes, clampedT);
    camera.position.x += camOffset[0];
    camera.position.y += camOffset[1];
    camera.position.z += camOffset[2];

    for (let i = 0; i < nodes.length; i++) {
      const n = nodes[i];
      n.group.position.y = n.pos.y + Math.sin(clampedT * 1.45 + n.bobPhase) * 0.055;
      n.group.rotation.y = clampedT * (n.isAnchor ? 0.65 : 0.4) + n.bobPhase;
      if (n.collar) {
        n.collar.rotation.z = clampedT * 0.9 + n.bobPhase;
      }
    }

    for (let i = 0; i < pulseCount; i++) {
      const pd = pulseData[i];
      const u = (pd.offset + clampedT * pd.speed) % 1.0;
      const pt = pd.edge.curve.getPoint(u);
      dummy.position.copy(pt);
      const fade = Math.sin(u * Math.PI);
      dummy.scale.setScalar(pd.scale * (0.45 + 0.75 * fade));
      dummy.updateMatrix();
      pulseInstanced.setMatrixAt(i, dummy.matrix);
    }
    pulseInstanced.instanceMatrix.needsUpdate = true;

    let unfoldU = 0;
    let slideU = 0;

    if (phaseMode === "constellation") {
      unfoldU = 0;
      slideU = 0;
    } else if (phaseMode === "occlusion") {
      unfoldU = easeOutBack(smoothstep(0.0, 0.45, clampedT), 0.75);
      slideU = easeInOutCubic(smoothstep(0.32, Math.min(duration * 0.68, 2.2), clampedT));
    } else {
      unfoldU = easeOutBack(smoothstep(occlusionStart - 0.1, occlusionStart + 0.62, clampedT), 0.7);
      slideU = easeInOutCubic(
        smoothstep(occlusionStart + 0.42, Math.min(duration * 0.82, occlusionStart + 1.85), clampedT)
      );
    }

    const clampedUnfold = clamp(unfoldU, 0, 1.08);
    solverGroup.visible = clampedUnfold > 0.01;
    solverGroup.scale.setScalar(Math.max(0.001, clampedUnfold));
    solverGroup.rotation.y = lerp(-0.18, 0.14, slideU);
    solverGroup.rotation.x = -0.06;

    const recedeZ = smoothstep(0.12, 0.85, clampedUnfold) * -2.25;
    constellationGroup.position.z = recedeZ;

    nodes[heroNodeIndex].group.visible = clampedUnfold < 0.35;
    heroHalo.visible = clampedUnfold < 0.35;

    const occX = lerp(2.85, 0.56, slideU);
    const occY = lerp(1.55, 0.34, slideU);
    occGroup.position.set(occX, occY, lerp(0.58, 0.34, slideU));
    occGroup.visible = slideU > 0.01 || phaseMode === "occlusion";

    const occMinX = occX - occW * 0.5;
    const occMaxX = occX + occW * 0.5;
    const occMinY = occY - occH * 0.5;
    const occMaxY = occY + occH * 0.5;

    // Sculptural porcelain -> signature Slate Blue safe pocket vs pale-grey depressed occluded cells
    const activeHighlight = smoothstep(0.15, 0.75, slideU);
    let bestWeightSum = 0;
    let safeWeightedX = 0;
    let safeWeightedY = 0;

    for (let i = 0; i < hitboxCells.length; i++) {
      const cell = hitboxCells[i];
      const overlapX = Math.max(
        0,
        Math.min(cell.cx + cell.halfW, occMaxX) - Math.max(cell.cx - cell.halfW, occMinX)
      );
      const overlapY = Math.max(
        0,
        Math.min(cell.cy + cell.halfH, occMaxY) - Math.max(cell.cy - cell.halfH, occMinY)
      );
      const overlapFrac = clamp01((overlapX * overlapY) / (cellW * cellH));
      const occFactor = smoothstep(0.04, 0.28, overlapFrac);

      // Compute clearance from occluder so deep safe pocket highlights richest Signature Slate Blue
      const dxOut = Math.max(occMinX - cell.cx, cell.cx - occMaxX, 0);
      const dyOut = Math.max(occMinY - cell.cy, cell.cy - occMaxY, 0);
      const clearance = Math.hypot(dxOut, dyOut);
      const deepPocket = smoothstep(0.05, 1.15, clearance);

      cTmpSafe.lerpColors(cPorcelain, cSafeSlate, activeHighlight);
      cTmpSafe.lerp(cSafeInk, activeHighlight * deepPocket * 0.72);

      cell.fillMat.color.lerpColors(cTmpSafe, cOccludedGrey, occFactor);
      cell.fillMat.opacity = lerp(tokens.isLight ? 0.94 : 0.86, 0.42, occFactor);
      cell.edgeMat.color.lerpColors(cEdgeSafe, cEdgeOcc, occFactor);
      cell.edgeMat.opacity = lerp(0.75, 0.48, occFactor);

      cell.group.position.z = lerp(0.045 + deepPocket * 0.025 * activeHighlight, -0.06, occFactor);
      const s = lerp(1.0, 0.89, occFactor);
      cell.group.scale.set(s, s, lerp(1.0, 0.48, occFactor));

      if (occFactor < 0.15) {
        const w = Math.pow(clearance + 0.08, 3.0);
        safeWeightedX += cell.cx * w;
        safeWeightedY += cell.cy * w;
        bestWeightSum += w;
      }
    }

    const safeCX = bestWeightSum > 1e-5 ? safeWeightedX / bestWeightSum : -1.05;
    const safeCY = bestWeightSum > 1e-5 ? safeWeightedY / bestWeightSum : -0.45;
    reticleGroup.position.set(safeCX, safeCY, 0.22);
    retOuter.rotation.z = clampedT * 1.4;
    retInner.rotation.z = -clampedT * 2.1;

    const pulse = 1 + 0.08 * Math.sin(clampedT * 6.0) * smoothstep(0.4, 1.0, slideU);
    retOuter.scale.setScalar(pulse);
    lockBeam.material.opacity = 0.35 + 0.48 * smoothstep(0.3, 1.0, slideU);
    retHalo.scale.setScalar(1.15 + 0.35 * smoothstep(0.4, 1.0, slideU));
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
