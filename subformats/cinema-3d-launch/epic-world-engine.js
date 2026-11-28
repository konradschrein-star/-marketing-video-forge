/* Avatarity Dreamina Epic 3D World Engine — 1080x1080 Square
 * - EXACT Official Avatarity 4-Quadrant Interlocking Star Crest (from AvatarityLogo.tsx)
 * - Strict Avatarity Slate Blue (#7A94B0 / #A3B6CB / #4F6782 / #22303F) + Neutral Obsidian (#08090A) + Brushed Steel (#F7F7F8)
 * - ZERO cyan, ZERO turquoise, ZERO purple, ZERO neon rainbow!
 * - Full 3D Worlds: Orbital Chrome/Slate Turbine + 16 Cinema Monoliths, 2,304-Tile 3D Vortex Storm -> Sculpted Mosaic Wall -> Official Crest Lockup!
 */
(function () {
  "use strict";
  const THREE = window.THREE;
  const X = window.THREEX;

  const PAL = {
    bg: 0x08090a,
    panel: 0x141516,
    steel: 0xf4f5f7,
    steelDark: 0x181a1e,
    slateMain: 0x7a94b0,
    slateLight: 0xa3b6cb,
    slateInk: 0x4f6782,
    slateDark: 0x22303f,
    slatePale: 0xc3d0de,
  };

  // EXACT Official Avatarity 4-Quadrant Star Crest (512 master grid — from frontend/src/components/brand/AvatarityLogo.tsx)
  const MARK = {
    TR: "M 262.37,55.72 L 262.37,135.96 L 266.19,172.90 L 271.92,193.91 L 280.20,211.10 L 293.57,224.48 L 316.50,237.21 L 354.07,245.49 L 383.36,247.40 L 485.89,246.77 L 447.04,235.30 L 408.20,214.29 L 368.08,216.84 L 348.98,213.65 L 337.51,208.56 L 327.32,198.37 L 323.50,185.00 L 326.05,166.53 L 332.42,149.97 L 298.03,117.49 L 296.12,162.71 L 299.30,186.27 L 304.40,200.92 L 311.40,213.01 L 323.50,225.75 L 336.24,234.03 L 353.43,241.03 L 333.05,235.30 L 317.13,225.11 L 303.76,209.83 L 293.57,186.27 L 289.11,157.61 L 289.75,108.58 Z",
    TL: "M 249.63,55.72 L 221.61,108.58 L 222.25,159.52 L 217.79,186.91 L 208.88,207.92 L 193.59,225.75 L 177.03,235.94 L 159.84,240.40 L 187.22,227.02 L 199.32,214.29 L 208.88,197.09 L 215.24,167.16 L 213.33,117.49 L 178.95,150.61 L 186.59,170.35 L 187.86,187.54 L 185.31,196.46 L 177.67,206.01 L 166.21,212.38 L 150.29,216.20 L 124.18,216.84 L 103.16,214.29 L 64.32,235.30 L 25.47,246.77 L 126.73,247.40 L 162.39,244.86 L 199.96,235.94 L 222.25,221.93 L 238.17,197.73 L 247.08,162.07 L 249.63,121.31 Z",
    BR: "M 485.89,261.41 L 347.06,261.41 L 312.04,269.69 L 296.12,277.33 L 287.84,284.34 L 273.83,307.90 L 266.83,333.37 L 263.64,365.85 L 262.37,455.64 L 290.39,427.62 L 288.48,377.95 L 292.94,333.37 L 304.40,302.17 L 321.59,281.15 L 333.05,273.51 L 334.33,274.79 L 315.22,292.62 L 305.67,309.81 L 300.58,325.09 L 295.48,363.30 L 297.39,420.62 L 333.69,386.87 L 324.78,352.48 L 324.14,331.46 L 328.60,316.18 L 338.15,304.72 L 347.70,298.99 L 365.53,294.53 L 405.65,297.07 L 435.58,277.97 L 464.88,266.51 Z",
    BL: "M 25.47,261.41 L 71.96,276.06 L 93.61,287.52 L 105.71,297.07 L 123.54,294.53 L 150.29,295.16 L 162.39,298.35 L 176.40,307.26 L 184.04,318.73 L 187.22,330.19 L 186.59,353.75 L 177.67,386.87 L 213.97,420.62 L 215.88,360.12 L 208.88,318.09 L 193.59,287.52 L 167.48,269.69 L 180.22,274.15 L 192.96,283.70 L 211.42,310.45 L 220.34,342.29 L 222.89,370.31 L 220.98,426.99 L 249.00,455.64 L 248.36,377.95 L 245.17,336.56 L 236.90,305.99 L 221.61,282.43 L 198.05,269.05 L 164.30,261.41 Z",
  };

  const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v));
  const mix = (a, b, k) => a + (b - a) * k;
  const lin = (t, a, b) => clamp((t - a) / Math.max(1e-6, b - a));
  const outExpo = (k) => (k >= 1 ? 1 : 1 - Math.pow(2, -10 * k));
  const inExpo = (k) => (k <= 0 ? 0 : Math.pow(2, 10 * k - 10));
  const outCubic = (k) => 1 - Math.pow(1 - k, 3);
  const inOutCubic = (k) => (k < 0.5 ? 4 * k * k * k : 1 - Math.pow(-2 * k + 2, 3) / 2);
  const outBack = (k, s = 1.65) => 1 + (s + 1) * Math.pow(k - 1, 3) + s * Math.pow(k - 1, 2);

  function mulberry32(a) {
    return function () {
      a |= 0; a = (a + 0x6d2b79f5) | 0;
      let t = Math.imul(a ^ (a >>> 15), 1 | a);
      t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
  }
  const hash = (i, s = 1) => mulberry32((i * 2654435761) ^ (s * 40503))();

  function lastIdx(t, hits) {
    let lo = 0, hi = hits.length - 1, r = -1;
    while (lo <= hi) { const m = (lo + hi) >> 1; if (hits[m] <= t) { r = m; lo = m + 1; } else hi = m - 1; }
    return r;
  }

  function pulse(t, hits, decay = 0.14, from = -Infinity, to = Infinity) {
    const i = lastIdx(t, hits);
    if (i < 0) return 0;
    const h = hits[i];
    if (h < from || h > to) return 0;
    return Math.exp(-(t - h) / decay);
  }

  function pathToShape(d) {
    const pts = d.replace(/[MLZ]/g, " ").trim().split(/\s+/).map((p) => p.split(",").map(Number));
    const v = pts.map(([x, y]) => new THREE.Vector2((x - 256) / 256, -(y - 256) / 256));
    if (THREE.ShapeUtils.isClockWise(v)) v.reverse();
    return new THREE.Shape(v);
  }

  /** Official 4-Quadrant Extruded 3D Avatarity Crest — each quadrant pivots on its centroid. */
  function buildOfficialCrest(material, depth = 0.16, bevel = 0.022) {
    const group = new THREE.Group();
    const pieces = {};
    for (const key of ["TL", "TR", "BL", "BR"]) {
      const geo = new THREE.ExtrudeGeometry(pathToShape(MARK[key]), {
        depth,
        bevelEnabled: true,
        bevelThickness: bevel,
        bevelSize: bevel * 0.6,
        bevelSegments: 3,
        curveSegments: 1,
      });
      geo.computeBoundingBox();
      const c = new THREE.Vector3();
      geo.boundingBox.getCenter(c);
      geo.translate(-c.x, -c.y, -c.z);
      const mesh = new THREE.Mesh(geo, material);
      const pivot = new THREE.Group();
      pivot.add(mesh);
      pivot.userData.home = c.clone();
      pivot.position.copy(c);
      group.add(pivot);
      pieces[key] = pivot;
    }
    return { group, pieces };
  }

  function chromeMat(color = PAL.steel, rough = 0.18, metal = 0.98) {
    return new THREE.MeshStandardMaterial({ color, metalness: metal, roughness: rough, envMapIntensity: 1.15 });
  }
  function slateMetalMat(color = PAL.slateMain, rough = 0.28, metal = 0.72) {
    return new THREE.MeshStandardMaterial({ color, metalness: metal, roughness: rough, envMapIntensity: 1.05 });
  }
  function darkCarbonMat(color = 0x131518, rough = 0.30, metal = 0.88) {
    return new THREE.MeshStandardMaterial({ color, metalness: metal, roughness: rough, envMapIntensity: 0.95 });
  }

  // Clean cinematic film finish: crisp chromatic kick on beats + subtle vignette + subtle 35mm grain + impact flash (ZERO neon)
  const FinishShader = {
    uniforms: {
      tDiffuse: { value: null },
      uTime: { value: 0 },
      uAberr: { value: 0.0012 },
      uVig: { value: 0.34 },
      uGrain: { value: 0.032 },
      uFlash: { value: 0.0 },
    },
    vertexShader: "varying vec2 vUv; void main(){ vUv=uv; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.0); }",
    fragmentShader: [
      "uniform sampler2D tDiffuse; uniform float uTime; uniform float uAberr; uniform float uVig; uniform float uGrain; uniform float uFlash; varying vec2 vUv;",
      "float h(vec2 p){ return fract(sin(dot(p, vec2(12.9898,78.233)))*43758.5453); }",
      "void main(){",
      "  vec2 d = vUv - 0.5; float r = length(d);",
      "  vec2 off = d * uAberr * (0.35 + r);",
      "  vec3 c; c.r = texture2D(tDiffuse, vUv + off).r; c.g = texture2D(tDiffuse, vUv).g; c.b = texture2D(tDiffuse, vUv - off).b;",
      "  c *= 1.0 - uVig * smoothstep(0.28, 0.88, r);",
      "  c += (h(vUv * vec2(1080.0, 1080.0) + floor(uTime * 30.0) * 7.31) - 0.5) * uGrain;",
      "  c = mix(c, vec3(0.98, 0.99, 1.0), clamp(uFlash, 0.0, 1.0));",
      "  gl_FragColor = vec4(max(c, vec3(0.0)), 1.0);",
      "}",
    ].join("\n"),
  };

  /** Build the complete 1080x1080 Avatarity Multi-World 3D Rig (Turbine + 16 Cinema Monoliths + 2,304-Tile Vortex/Mosaic Wall + Hero Official Crest). */
  function buildEpicWorlds(host) {
    const M = window.DM_MOSAIC;
    const W = 1080, H = 1080;
    const canvas = document.createElement("canvas");
    canvas.width = W; canvas.height = H;
    canvas.style.cssText = "position:absolute;inset:0;width:100%;height:100%;display:block;";
    host.appendChild(canvas);

    const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, preserveDrawingBuffer: true, powerPreference: "high-performance" });
    renderer.setPixelRatio(1);
    renderer.setSize(W, H, false);
    renderer.toneMapping = THREE.ACESFilmicToneMapping;
    renderer.toneMappingExposure = 1.06;
    renderer.outputColorSpace = THREE.SRGBColorSpace;

    const scene = new THREE.Scene();
    scene.background = new THREE.Color(PAL.bg);
    const pm = new THREE.PMREMGenerator(renderer);
    scene.environment = pm.fromScene(new X.RoomEnvironment(), 0.04).texture;
    scene.environmentIntensity = 0.85;

    const camera = new THREE.PerspectiveCamera(40, 1.0, 0.05, 320);
    camera.position.set(0, 0, 8.2);

    const composer = new X.EffectComposer(renderer);
    composer.setPixelRatio(1);
    composer.setSize(W, H);
    composer.addPass(new X.RenderPass(scene, camera));
    // Ultra-refined specular-only highlight pass (threshold 0.94, strength 0.16 — crisp steel sheen, ZERO neon glow!)
    const bloom = new X.UnrealBloomPass(new THREE.Vector2(W, H), 0.16, 0.28, 0.94);
    composer.addPass(bloom);
    composer.addPass(new X.OutputPass());
    const finish = new X.ShaderPass(FinishShader);
    composer.addPass(finish);

    // Studio Lighting: Crisp White Key + Cool Slate Blue Architectural Rims (ZERO cyan, ZERO purple)
    const keyLight = new THREE.DirectionalLight(0xffffff, 3.0);
    keyLight.position.set(5, 7, 9);
    scene.add(keyLight);

    const rimSlate = new THREE.PointLight(PAL.slateMain, 18, 36, 1.5);
    rimSlate.position.set(-6, 3.5, 5);
    scene.add(rimSlate);

    const rimSteel = new THREE.PointLight(0xeef2f6, 12, 34, 1.5);
    rimSteel.position.set(6, -3.5, 6);
    scene.add(rimSteel);

    // Load cinema atlases deterministically
    const maxAniso = Math.min(8, renderer.capabilities.getMaxAnisotropy());
    const loader = new THREE.TextureLoader();
    const pending = [];
    function loadTex(url) {
      let resFn;
      pending.push(new Promise((r) => { resFn = r; }));
      const tex = loader.load(url, () => { tex.needsUpdate = true; resFn(); }, undefined, () => resFn());
      tex.colorSpace = THREE.SRGBColorSpace;
      tex.minFilter = THREE.LinearMipmapLinearFilter;
      tex.magFilter = THREE.LinearFilter;
      tex.generateMipmaps = true;
      tex.anisotropy = maxAniso;
      return tex;
    }
    const atlasTex = loadTex("assets/img3d/atlas.jpg");
    const veoHeroTex = loadTex("assets/img3d/veo_hero_atlas.jpg");

    // Materials (Strict Brushed Steel + Matte Carbon + Slate Blue)
    const matChrome = chromeMat(0xf4f5f7, 0.16, 0.98);
    const matSlate = slateMetalMat(PAL.slateMain, 0.24, 0.78);
    const matSlateBright = new THREE.MeshStandardMaterial({ color: PAL.slateLight, metalness: 0.65, roughness: 0.22, emissive: PAL.slateDark, emissiveIntensity: 0.45 });
    const matCarbon = darkCarbonMat(0x121417, 0.28, 0.90);

    // =========================================================================
    // WORLD 1: OFFICIAL AVATARITY 3D TURBINE + 16 ORBITING CINEMA MONOLITHS
    // =========================================================================
    const w1Group = new THREE.Group();
    scene.add(w1Group);

    const turbineRoot = new THREE.Group();
    w1Group.add(turbineRoot);

    const w1Crest = buildOfficialCrest(matChrome, 0.17, 0.024);
    w1Crest.group.scale.setScalar(1.42);
    turbineRoot.add(w1Crest.group);

    // Machined Split Ring (81% savings arc in Slate Blue #7A94B0 + Brushed Steel)
    const splitRingGroup = new THREE.Group();
    const arcSlate = new THREE.Mesh(new THREE.TorusGeometry(1.74, 0.056, 20, 96, Math.PI * 2 * 0.81), matSlateBright);
    const arcSteel = new THREE.Mesh(new THREE.TorusGeometry(1.74, 0.026, 16, 64, Math.PI * 2 * 0.15), matChrome);
    arcSteel.rotation.z = Math.PI * 2 * 0.83;
    splitRingGroup.add(arcSlate, arcSteel);
    turbineRoot.add(splitRingGroup);

    // 60 Precision Machined Radial Pins
    const PIN_N = 60;
    const pinGeo = new X.RoundedBoxGeometry(0.052, 0.21, 0.085, 2, 0.014);
    const pinMesh = new THREE.InstancedMesh(pinGeo, matChrome, PIN_N);
    pinMesh.frustumCulled = false;
    const dummy = new THREE.Object3D();
    const cSlate = new THREE.Color(PAL.slateLight);
    const cSteel = new THREE.Color(0xdfe3e8);
    for (let i = 0; i < PIN_N; i++) {
      const ang = (i / PIN_N) * Math.PI * 2;
      dummy.position.set(Math.cos(ang) * 2.18, Math.sin(ang) * 2.18, 0);
      dummy.rotation.set(0, 0, ang - Math.PI * 0.5);
      dummy.scale.setScalar(i % 5 === 0 ? 1.25 : 0.84);
      dummy.updateMatrix();
      pinMesh.setMatrixAt(i, dummy.matrix);
      pinMesh.setColorAt(i, i < 12 ? cSlate : cSteel);
    }
    pinMesh.instanceMatrix.needsUpdate = true;
    if (pinMesh.instanceColor) pinMesh.instanceColor.needsUpdate = true;
    turbineRoot.add(pinMesh);

    const gimbalA = new THREE.Mesh(new THREE.TorusGeometry(2.58, 0.026, 16, 128), matChrome);
    const gimbalB = new THREE.Mesh(new THREE.TorusGeometry(2.90, 0.020, 16, 128), matSlate);
    turbineRoot.add(gimbalA, gimbalB);

    const shockMat = new THREE.MeshBasicMaterial({ color: PAL.slateLight, transparent: true, opacity: 0 });
    const shockRing = new THREE.Mesh(new THREE.TorusGeometry(1.85, 0.028, 12, 120), shockMat);
    w1Group.add(shockRing);

    // 16 Orbiting 3D Cinema Screen Monoliths (machined carbon bodies + slate hairline rims + real cinema frames)
    const monoBodyGeo = new X.RoundedBoxGeometry(2.34, 1.32, 0.10, 3, 0.028);
    const monoRimGeo = new THREE.EdgesGeometry(new THREE.BoxGeometry(2.36, 1.34, 0.11));
    const monoRimMat = new THREE.LineBasicMaterial({ color: PAL.slateMain, transparent: true, opacity: 0.72 });
    const screenMat = new THREE.MeshBasicMaterial({ map: veoHeroTex });
    const monoliths = [];

    function makeCellPlaneGeo(w, h, col, row, cols, rows) {
      const g = new THREE.PlaneGeometry(w, h);
      const uv = g.attributes.uv;
      const u0 = col / cols + 0.002, u1 = (col + 1) / cols - 0.002;
      const v0 = 1.0 - (row + 1) / rows + 0.002, v1 = 1.0 - row / rows - 0.002;
      for (let k = 0; k < uv.count; k++) uv.setXY(k, mix(u0, u1, uv.getX(k)), mix(v0, v1, uv.getY(k)));
      uv.needsUpdate = true;
      return g;
    }

    for (let i = 0; i < 16; i++) {
      const grp = new THREE.Group();
      const body = new THREE.Mesh(monoBodyGeo, matCarbon);
      const rim = new THREE.LineSegments(monoRimGeo, monoRimMat);
      const pGeo = makeCellPlaneGeo(2.22, 1.20, i % 4, Math.floor(i / 4), 4, 4);
      const front = new THREE.Mesh(pGeo, screenMat); front.position.z = 0.056;
      const back = new THREE.Mesh(pGeo, screenMat); back.position.z = -0.056; back.rotation.y = Math.PI;
      grp.add(body, rim, front, back);
      const ringIdx = i < 8 ? 0 : 1;
      const slot = i % 8;
      grp.userData = {
        ring: ringIdx,
        baseAng: (slot / 8) * Math.PI * 2 + (ringIdx ? 0.39 : 0),
        radius: ringIdx === 0 ? 4.45 : 6.75,
        yAmp: ringIdx === 0 ? 1.25 : 2.25,
        phase: hash(i, 31) * Math.PI * 2,
      };
      w1Group.add(grp);
      monoliths.push(grp);
    }
    w1Group.visible = false;

    // =========================================================================
    // WORLD 2: 2,304-TILE 3D VORTEX STORM -> LIVING MOSAIC WALL -> CREST
    // =========================================================================
    const w2Group = new THREE.Group();
    scene.add(w2Group);

    const N = M.n, COLS = M.cols, ROWS = M.rows;
    const PITCH = 0.255;
    const wallX = (idx) => ((idx % COLS) - (COLS - 1) * 0.5) * PITCH;
    const wallY = (idx) => ((ROWS - 1) * 0.5 - Math.floor(idx / COLS)) * PITCH;

    const tileGeo = new THREE.PlaneGeometry(1, 1);
    const aUvOff = new Float32Array(N * 2);
    const aBri = new Float32Array(N);
    const aSlate = new Float32Array(N);
    for (let i = 0; i < N; i++) {
      const ac = M.atlasCell[i];
      aUvOff[i * 2] = (ac % M.atlasCols) / M.atlasCols;
      aUvOff[i * 2 + 1] = 1.0 - (Math.floor(ac / M.atlasCols) + 1) / M.atlasRows;
      aBri[i] = 1.0;
      aSlate[i] = 0.0;
    }
    tileGeo.setAttribute("aUvOff", new THREE.InstancedBufferAttribute(aUvOff, 2));
    const attrBri = new THREE.InstancedBufferAttribute(aBri, 1);
    const attrSlate = new THREE.InstancedBufferAttribute(aSlate, 1);
    tileGeo.setAttribute("aBri", attrBri);
    tileGeo.setAttribute("aSlate", attrSlate);

    // Slate-Blue desaturation cinema shader (ZERO cyan, ZERO neon — pure Slate Blue #7A94B0/#C3D0DE highlights!)
    const tileMat = new THREE.ShaderMaterial({
      uniforms: {
        uTex: { value: atlasTex },
        uScale: { value: new THREE.Vector2(1 / M.atlasCols, 1 / M.atlasRows) },
        uCropX: { value: 1.0 },
      },
      vertexShader: [
        "attribute vec2 aUvOff; attribute float aBri; attribute float aSlate;",
        "uniform vec2 uScale;",
        "varying vec2 vUv; varying float vBri; varying float vSlate;",
        "void main(){",
        "  vUv = aUvOff + uv * uScale; vBri = aBri; vSlate = aSlate;",
        "  gl_Position = projectionMatrix * modelViewMatrix * instanceMatrix * vec4(position, 1.0);",
        "}",
      ].join("\n"),
      fragmentShader: [
        "uniform sampler2D uTex; varying vec2 vUv; varying float vBri; varying float vSlate;",
        "void main(){",
        "  vec3 col = texture2D(uTex, vUv).rgb;",
        "  float lum = dot(col, vec3(0.299, 0.587, 0.114));",
        "  col = mix(vec3(lum), col, 0.52);",
        "  vec3 slateHi = mix(vec3(0.478, 0.580, 0.690), vec3(0.95, 0.96, 0.98), clamp(lum * 1.15, 0.0, 1.0));",
        "  col = mix(col, slateHi, clamp(vSlate, 0.0, 1.0));",
        "  gl_FragColor = vec4(col * vBri, 1.0);",
        "}",
      ].join("\n"),
      side: THREE.DoubleSide,
    });

    const tilesMesh = new THREE.InstancedMesh(tileGeo, tileMat, N);
    tilesMesh.frustumCulled = false;
    w2Group.add(tilesMesh);

    const tileState = [];
    for (let i = 0; i < N; i++) {
      tileState.push({
        zOff: hash(i, 1) * 42.0,
        ang0: hash(i, 2) * Math.PI * 2,
        rad: 1.6 + Math.pow(hash(i, 3), 0.72) * 5.8,
        tw: hash(i, 4) * Math.PI * 2,
        spin: (hash(i, 5) - 0.5) * 4.0,
        wallDelay: hash(i, 6),
        flipDelay: (i % COLS) / COLS * 0.5 + hash(i, 7) * 0.35,
        flipDir: hash(i, 8) > 0.5 ? 1 : -1,
      });
    }
    w2Group.visible = false;

    // =========================================================================
    // WORLD 3: 3D ARCHITECTURAL OBSIDIAN PRICE CORRIDOR (for build-ups/ledgers)
    // =========================================================================
    const w3Group = new THREE.Group();
    scene.add(w3Group);
    const slabGeo = new X.RoundedBoxGeometry(0.92, 4.6, 0.92, 3, 0.04);
    const SLAB_N = 24;
    const slabMesh = new THREE.InstancedMesh(slabGeo, matCarbon, SLAB_N);
    slabMesh.frustumCulled = false;
    w3Group.add(slabMesh);
    w3Group.visible = false;

    // =========================================================================
    // HERO OFFICIAL 3D AVATARITY CREST (for drops, transitions & end lockups)
    // =========================================================================
    const heroCrest = buildOfficialCrest(matChrome, 0.18, 0.025);
    heroCrest.group.visible = false;
    scene.add(heroCrest.group);

    function updateTurbine(t, beats, enterP) {
      const kick = pulse(t, beats, 0.14);
      let stepAng = 0;
      for (let k = 0; k < beats.length; k++) {
        if (t >= beats[k]) stepAng += 0.24 * outBack(lin(t, beats[k], beats[k] + 0.18), 1.9);
      }
      turbineRoot.scale.setScalar(mix(0.32, 1.0, enterP) * (1.0 + 0.05 * kick));
      turbineRoot.rotation.set(Math.cos(t * 0.65) * 0.18, Math.sin(t * 0.78) * 0.36, 0);
      for (const key of ["TL", "TR", "BL", "BR"]) {
        const pc = w1Crest.pieces[key];
        const h = pc.userData.home;
        const sp = 1.0 + 0.24 * kick;
        pc.position.set(h.x * sp, h.y * sp, 0.09 * kick);
        pc.rotation.set(0, 0, 0);
      }
      splitRingGroup.rotation.z = stepAng * 0.82;
      pinMesh.rotation.z = -stepAng;
      gimbalA.rotation.set(0.65 + t * 0.52, stepAng * 0.34, 0.22);
      gimbalB.rotation.set(-0.50 - t * 0.44, -stepAng * 0.44, -0.28);

      const bi = lastIdx(t, beats);
      if (bi >= 0 && bi % 2 === 0) {
        const bp = lin(t - beats[bi], 0, 0.58);
        shockRing.visible = bp < 1;
        shockRing.scale.setScalar(mix(0.7, 3.4, outExpo(bp)));
        shockMat.opacity = (1 - bp) * 0.72;
      } else {
        shockRing.visible = false;
      }

      for (let i = 0; i < 16; i++) {
        const m = monoliths[i];
        const d = m.userData;
        const ang = d.baseAng + (d.ring === 0 ? 1 : -1) * (t * 0.42 + stepAng * 0.16);
        const r = d.radius + 0.28 * kick;
        m.position.set(Math.cos(ang) * r, Math.sin(ang * 2.0 + d.phase) * d.yAmp, Math.sin(ang) * r * 0.70 - 1.4);
        m.lookAt(0, 0, 2.2);
        m.scale.setScalar(mix(0.2, d.ring === 0 ? 0.92 : 1.06, enterP));
      }
      return kick;
    }

    function updateCorridor(t, beats) {
      const kick = pulse(t, beats, 0.16);
      const travel = t * 5.2;
      for (let i = 0; i < SLAB_N; i++) {
        const side = i % 2 === 0 ? -1 : 1;
        const lane = Math.floor(i / 2);
        const z = ((lane * 2.8 + travel) % 33.6) - 26.0;
        const x = side * (2.75 + (lane % 3) * 0.85);
        const y = Math.sin(lane * 1.3) * 0.45 - 0.5;
        dummy.position.set(x, y, z);
        dummy.rotation.set(0, side * 0.12, 0);
        dummy.scale.set(1, 1 + 0.08 * kick, 1);
        dummy.updateMatrix();
        slabMesh.setMatrixAt(i, dummy.matrix);
      }
      slabMesh.instanceMatrix.needsUpdate = true;
      return kick;
    }

    const posA = new THREE.Vector3();
    const posB = new THREE.Vector3();
    const euler = new THREE.Euler();

    function updateMosaic(t, opts) {
      // opts: { startT, wallT, flipT, lockT, maskA, maskB, beats, dimOnLock }
      const kick = pulse(t, opts.beats || [], 0.14);
      let tr = Math.max(0, t - opts.startT) * 10.2;
      for (const b of (opts.beats || [])) {
        if (b >= opts.startT && b < opts.wallT && t > b) {
          tr += 2.0 * outExpo(lin(t, b, b + 0.20));
        }
      }
      const dimLock = opts.lockT != null && t >= opts.lockT
        ? mix(1.0, opts.dimOnLock != null ? opts.dimOnLock : 0.20, outExpo(lin(t, opts.lockT, opts.lockT + 0.42)))
        : 1.0;

      const mA = M[opts.maskA || "mask043"];
      const mB = M[opts.maskB || "maskCrest"];

      for (let i = 0; i < N; i++) {
        const s = tileState[i];
        const cp = M.destA[i];
        const cl = M.destB[i];

        const zLoop = ((s.zOff + tr) % 42.0) - 32.0;
        const twist = s.ang0 + zLoop * 0.085 + t * 0.55;
        const rStorm = s.rad * (1.0 + 0.06 * kick);
        posA.set(Math.cos(twist) * rStorm, Math.sin(twist) * rStorm * 0.88, zLoop);

        let rx = Math.sin(t * 2.0 + s.tw) * 0.45;
        let ry = Math.cos(t * 1.6 + s.tw) * 0.45;
        let rz = s.spin * 0.18 + twist * 0.10;
        let sx = 0.72, sy = 0.44, bri = 0.96, sl = 0.08;

        if (t >= opts.wallT) {
          const mp = inOutCubic(lin(t, opts.wallT + s.wallDelay * 0.34, opts.wallT + 0.52 + s.wallDelay * 0.34));
          const litA = mA[cp];
          const cc = cp % COLS, cr = Math.floor(cp / COLS);
          const edge = clamp(Math.min(cc, COLS - 1 - cc, cr, ROWS - 1 - cr) / 8);

          posB.set(wallX(cp), wallY(cp), litA > 0.35 ? 0.34 + 0.14 * kick : 0.0);
          posA.lerp(posB, mp);
          posA.z += Math.sin(Math.PI * mp) * 3.2 * (1 - mp);
          rx = mix(rx, 0, mp); ry = mix(ry, 0, mp); rz = mix(rz, 0, mp);
          sx = mix(sx, 0.244, mp); sy = mix(sy, 0.244, mp);
          bri = mix(bri, mix(0.14 + 0.10 * edge, 1.24 + 0.14 * kick, litA), mp);
          sl = mix(sl, litA * (0.72 + 0.18 * kick), mp);
        }

        if (opts.flipT != null && t >= opts.flipT) {
          const fp = inOutCubic(lin(t, opts.flipT + s.flipDelay * 0.42, opts.flipT + 0.46 + s.flipDelay * 0.42));
          const litB = mB[cl];
          const lc = cl % COLS, lr = Math.floor(cl / COLS);
          const edgeL = clamp(Math.min(lc, COLS - 1 - lc, lr, ROWS - 1 - lr) / 8);

          posA.set(
            mix(wallX(cp), wallX(cl), fp),
            mix(wallY(cp), wallY(cl), fp),
            Math.sin(Math.PI * fp) * 2.1 + (litB > 0.35 ? 0.36 + 0.14 * kick : 0.0) * fp
          );
          ry = Math.PI * fp * s.flipDir;
          bri = mix(bri, mix(0.12 + 0.09 * edgeL, 1.28 + 0.14 * kick, litB), fp);
          sl = mix(sl, litB * (0.76 + 0.16 * kick), fp);
        }

        euler.set(rx, ry, rz);
        dummy.position.copy(posA);
        dummy.quaternion.setFromEuler(euler);
        dummy.scale.set(sx, sy, 1);
        dummy.updateMatrix();
        tilesMesh.setMatrixAt(i, dummy.matrix);
        attrBri.array[i] = bri * dimLock;
        attrSlate.array[i] = sl * dimLock;
      }
      tilesMesh.instanceMatrix.needsUpdate = true;
      attrBri.needsUpdate = true;
      attrSlate.needsUpdate = true;
      return kick;
    }

    const dirs = { TL: [-1, 1], TR: [1, 1], BL: [-1, -1], BR: [1, -1] };

    function setEndCrest(t, lockT, beats) {
      const dt = Math.max(0, t - lockT);
      const kick = pulse(t, beats || [], 0.20);
      const k = 1.0 - clamp(outBack(lin(dt, 0, 0.52), 1.32));
      heroCrest.group.visible = true;
      heroCrest.group.position.set(0, 1.05, 1.4);
      heroCrest.group.scale.setScalar(1.42 + 0.05 * kick);
      heroCrest.group.rotation.set(Math.sin(dt * 1.1) * 0.05, Math.sin(dt * 1.2) * 0.24, 0);
      for (const key of ["TL", "TR", "BL", "BR"]) {
        const pc = heroCrest.pieces[key];
        const h = pc.userData.home;
        const d = dirs[key];
        pc.position.set(h.x + d[0] * 4.4 * k + h.x * 0.08 * kick, h.y + d[1] * 3.4 * k + h.y * 0.08 * kick, -4.8 * k);
        pc.rotation.set(d[1] * 1.5 * k, d[0] * 1.8 * k, d[0] * 0.9 * k);
      }
      keyLight.intensity = 3.8;
      keyLight.position.set(Math.sin(dt * 1.4 - 0.5) * 6.0, 3.6, 10.5);
      rimSlate.intensity = 22;
      rimSlate.position.set(Math.cos(dt * 1.2) * 5.0, 2.2, 6.8);
    }

    function render(t) {
      finish.uniforms.uTime.value = t;
      composer.render();
    }

    return {
      THREE, scene, camera, bloom, finish, keyLight, rimSlate, rimSteel,
      w1Group, w2Group, w3Group, heroCrest,
      updateTurbine, updateCorridor, updateMosaic, setEndCrest,
      render, pending,
    };
  }

  function drive(renderAt) {
    window.addEventListener("hf-seek", (e) => renderAt(e.detail.time));
    renderAt(window.__hfThreeTime || 0);
  }

  window.AVEPIC = {
    PAL, MARK, clamp, mix, lin, outExpo, inExpo, outCubic, inOutCubic, outBack,
    hash, lastIdx, pulse, buildOfficialCrest, buildEpicWorlds, drive,
  };
})();
