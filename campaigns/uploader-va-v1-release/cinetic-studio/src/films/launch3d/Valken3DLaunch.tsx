// Film #2: Valken Browser - "The Vault Aperture"
// 60fps Three.js PBR 3D Motion Graphic Launch Film (1:1 X Flagship + 16:9 Cinema Hero)
// Sculpted directly from Valken Browser's chamfered octagonal Vault Aperture emblem.
// Distinct fresh audio (dub_techno_123.mp3), zero synthetic SFX over music (Rule 51), zero SVG MSAA stepping (Rule 49).
import React from 'react';
import { AbsoluteFill, useCurrentFrame, useVideoConfig } from 'remotion';
import * as THREE from 'three';
import { RoomEnvironment } from 'three/examples/jsm/environments/RoomEnvironment.js';
import { RoundedBoxGeometry } from 'three/examples/jsm/geometries/RoundedBoxGeometry.js';
import { GLView, Music, fonts, clamp } from '../../kit';

export const valken3dDuration = 1920; // 32.0s @ 60fps
export const LOCKUP = 1710;

export const T = {
  act1End: 420,    // 7.0s  - +7 dB bar-1 lift: 8-blade Leica shutter opens onto Vault Chamber
  act2End: 840,    // 14.0s - chamber explodes vertically into 3 Rust security layers
  act3End: 1320,   // 22.0s - SanityGate locks green -> pull back to 24 air-gapped chambers
  act4End: 1680,   // 28.0s - camera ascends to overhead zenith mark alignment
  end: 1920,       // 32.0s
};

export const JOINS = [
  { at: 396, len: 60 },
  { at: 816, len: 54 },
  { at: 1296, len: 54 },
  { at: 1656, len: 60 },
];

const lerp = (a: number, b: number, t: number) => a + (b - a) * t;
const invLerp = (a: number, b: number, v: number) => clamp((v - a) / (b - a));
const easeOutExpo = (t: number) => (t <= 0 ? 0 : t >= 1 ? 1 : 1 - Math.pow(2, -10 * t));
const easeInOutCubic = (t: number) => (t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2);
const easeOutQuint = (t: number) => 1 - Math.pow(1 - clamp(t), 5);
const easeInOutQuart = (t: number) => (t < 0.5 ? 8 * t * t * t * t : 1 - Math.pow(-2 * t + 2, 4) / 2);
const logLerp = (a: number, b: number, t: number) => a * Math.pow(b / a, clamp(t));

// Exact chamfered octagon shape matching BrandMark.tsx (24x24 normalized to radius r)
function makeChamferedOctagonShape(r: number): THREE.Shape {
  const k = r * 0.43; // exact 45-deg chamfer ratio (7..17 on 3.25..20.75)
  const s = new THREE.Shape();
  s.moveTo(-k, r);
  s.lineTo(k, r);
  s.lineTo(r, k);
  s.lineTo(r, -k);
  s.lineTo(k, -r);
  s.lineTo(-k, -r);
  s.lineTo(-r, -k);
  s.lineTo(-r, k);
  s.closePath();
  return s;
}

function makeOctagonFrameGeometry(outerR: number, innerR: number, depth: number): THREE.ExtrudeGeometry {
  const outer = makeChamferedOctagonShape(outerR);
  const hole = makeChamferedOctagonShape(innerR);
  outer.holes.push(hole);
  const geo = new THREE.ExtrudeGeometry(outer, {
    depth,
    bevelEnabled: true,
    bevelThickness: 0.04,
    bevelSize: 0.035,
    bevelSegments: 4,
  });
  geo.center();
  return geo;
}

function makeSolidOctagonGeometry(r: number, depth: number): THREE.ExtrudeGeometry {
  const shape = makeChamferedOctagonShape(r);
  const geo = new THREE.ExtrudeGeometry(shape, {
    depth,
    bevelEnabled: true,
    bevelThickness: 0.045,
    bevelSize: 0.04,
    bevelSegments: 4,
  });
  geo.center();
  return geo;
}

function makeOpenCApertureGeometry(radius: number, thickness: number, depth: number): THREE.ExtrudeGeometry {
  // High-resolution open right-facing +/-38 deg C-ring (zero faceting on specular curves)
  const gap = (38 * Math.PI) / 180;
  const start = gap;
  const end = Math.PI * 2 - gap;
  const segs = 128;
  const s = new THREE.Shape();
  const rOut = radius + thickness / 2;
  const rIn = radius - thickness / 2;
  for (let i = 0; i <= segs; i++) {
    const a = start + (i / segs) * (end - start);
    const x = Math.cos(a) * rOut;
    const y = Math.sin(a) * rOut;
    if (i === 0) s.moveTo(x, y);
    else s.lineTo(x, y);
  }
  for (let i = segs; i >= 0; i--) {
    const a = start + (i / segs) * (end - start);
    s.lineTo(Math.cos(a) * rIn, Math.sin(a) * rIn);
  }
  s.closePath();
  const geo = new THREE.ExtrudeGeometry(s, {
    depth,
    bevelEnabled: true,
    bevelThickness: 0.022,
    bevelSize: 0.018,
    bevelSegments: 4,
    curveSegments: 64,
  });
  geo.center();
  geo.computeVertexNormals();
  return geo;
}

function makePlayPrismFacet(upper: boolean, scale: number, depth: number): THREE.ExtrudeGeometry {
  // Upper or lower facet of the broadcast play-prism keyhole
  const s = new THREE.Shape();
  if (upper) {
    s.moveTo(-0.34 * scale, 0.52 * scale);
    s.lineTo(0.62 * scale, 0);
    s.lineTo(-0.34 * scale, 0);
  } else {
    s.moveTo(-0.34 * scale, 0);
    s.lineTo(0.62 * scale, 0);
    s.lineTo(-0.34 * scale, -0.52 * scale);
  }
  s.closePath();
  const geo = new THREE.ExtrudeGeometry(s, {
    depth,
    bevelEnabled: true,
    bevelThickness: 0.02,
    bevelSize: 0.015,
    bevelSegments: 3,
  });
  geo.translate(0, 0, -depth / 2);
  return geo;
}

function makeObsidianFloorTexture(): THREE.CanvasTexture {
  const c = document.createElement('canvas');
  c.width = 512;
  c.height = 512;
  const g = c.getContext('2d')!;
  g.fillStyle = '#08090C';
  g.fillRect(0, 0, 512, 512);
  g.strokeStyle = 'rgba(122, 148, 176, 0.09)';
  g.lineWidth = 2;
  for (let i = 0; i <= 512; i += 64) {
    g.beginPath();
    g.moveTo(i, 0);
    g.lineTo(i, 512);
    g.stroke();
    g.beginPath();
    g.moveTo(0, i);
    g.lineTo(512, i);
    g.stroke();
  }
  const tex = new THREE.CanvasTexture(c);
  tex.wrapS = tex.wrapT = THREE.RepeatWrapping;
  tex.repeat.set(18, 18);
  tex.colorSpace = THREE.SRGBColorSpace;
  return tex;
}

interface ValkenWorld {
  scene: THREE.Scene;
  camera: THREE.PerspectiveCamera;
  // Act I: Domino Contagion
  act1Group: THREE.Group;
  dominoSlabs: { group: THREE.Group; mat: THREE.MeshPhysicalMaterial; rimMat: THREE.MeshStandardMaterial }[];
  conduitBars: { mesh: THREE.Mesh; mat: THREE.MeshStandardMaterial }[];
  // Act II: 8-Blade Mechanical Leica Shutter + Isolated Chamber
  shutterGroup: THREE.Group;
  shutterBlades: THREE.Mesh[];
  // Act II & III: Hero Valken Chamber (3-layer exploded cutaway + SanityGate)
  heroGroup: THREE.Group;
  layerTopProxy: THREE.Group;
  layerMidFreeze: THREE.Group;
  layerBotVault: THREE.Group;
  coreFacetUpper: THREE.Mesh;
  coreFacetLower: THREE.Mesh;
  apertureCRing: THREE.Mesh;
  loopbackRing: THREE.Mesh;
  sanityRing: THREE.Mesh;
  sanityRingMat: THREE.MeshStandardMaterial;
  // Act IV: 24 Air-Gapped Octagonal Chambers
  fleetGroup: THREE.Group;
  fleetChambers: {
    group: THREE.Group;
    rimMat: THREE.MeshStandardMaterial;
    coreMat: THREE.MeshStandardMaterial;
    isQuarantined: boolean;
    homeX: number;
    homeZ: number;
    distCenter: number;
  }[];
  quarantineRing: THREE.Mesh;
  // Act V: Sculpted Zenith 3D BrandMark
  zenithGroup: THREE.Group;
  zenithOctagon: THREE.Mesh;
  zenithCRing: THREE.Mesh;
  zenithFacetTop: THREE.Mesh;
  zenithFacetBot: THREE.Mesh;
}

function buildValkenWorld(r: THREE.WebGLRenderer): ValkenWorld {
  const scene = new THREE.Scene();
  scene.background = new THREE.Color('#08090C');
  scene.fog = new THREE.Fog('#08090C', 15, 42);

  r.toneMapping = THREE.NeutralToneMapping;
  r.toneMappingExposure = 1.06;

  const pm = new THREE.PMREMGenerator(r);
  const env = pm.fromScene(new RoomEnvironment(), 0.04).texture;
  pm.dispose();
  scene.environment = env;
  scene.environmentIntensity = 0.88;

  const key = new THREE.DirectionalLight(0xf6f8fc, 2.0);
  key.position.set(-5, 9, 6);
  scene.add(key);

  const rim = new THREE.DirectionalLight(0x7a94b0, 1.35);
  rim.position.set(7, 4, -6);
  scene.add(rim);

  const underFill = new THREE.DirectionalLight(0x4f6782, 0.45);
  underFill.position.set(0, -5, 4);
  scene.add(underFill);

  const camera = new THREE.PerspectiveCamera(32, 1, 0.1, 140);

  // Obsidian studio grid floor
  const floor = new THREE.Mesh(
    new THREE.PlaneGeometry(72, 72),
    new THREE.MeshStandardMaterial({
      map: makeObsidianFloorTexture(),
      roughness: 0.48,
      metalness: 0.38,
    })
  );
  floor.rotation.x = -Math.PI / 2;
  floor.position.y = -1.65;
  scene.add(floor);

  // ========== ACT I: DOMINO CONTAGION (6 Linked Cloud Browser Monoliths) ==========
  const act1Group = new THREE.Group();
  scene.add(act1Group);

  const dominoSlabs: ValkenWorld['dominoSlabs'] = [];
  const conduitBars: ValkenWorld['conduitBars'] = [];
  const spacing = 1.24;
  for (let i = 0; i < 6; i++) {
    const x = (i - 2.5) * spacing;
    const unitGroup = new THREE.Group();
    unitGroup.position.set(x, -0.55, 0);

    const mat = new THREE.MeshPhysicalMaterial({
      color: '#191E28',
      emissive: '#0B0F17',
      emissiveIntensity: 0.25,
      roughness: 0.24,
      metalness: 0.68,
      clearcoat: 0.78,
    });
    const slab = new THREE.Mesh(new RoundedBoxGeometry(0.82, 2.15, 0.38, 4, 0.07), mat);
    unitGroup.add(slab);

    const rimMat = new THREE.MeshStandardMaterial({
      color: '#4F6782',
      emissive: '#4F6782',
      emissiveIntensity: 0.45,
      roughness: 0.25,
      metalness: 0.75,
    });
    const topBar = new THREE.Mesh(new RoundedBoxGeometry(0.76, 0.075, 0.42, 2, 0.02), rimMat);
    topBar.position.set(0, 1.1, 0);
    unitGroup.add(topBar);
    act1Group.add(unitGroup);
    dominoSlabs.push({ group: unitGroup, mat, rimMat });

    if (i < 5) {
      const cMat = new THREE.MeshStandardMaterial({
        color: '#525866',
        emissive: '#3A2322',
        emissiveIntensity: 0.3,
        roughness: 0.3,
        metalness: 0.6,
      });
      const conduit = new THREE.Mesh(new THREE.BoxGeometry(spacing - 0.74, 0.065, 0.13), cMat);
      conduit.position.set(x + spacing / 2, -1.56, 0);
      act1Group.add(conduit);
      conduitBars.push({ mesh: conduit, mat: cMat });
    }
  }

  // ========== ACT II TRANSITION: 8-BLADE LEICA TITANIUM SHUTTER APERTURE ==========
  const shutterGroup = new THREE.Group();
  shutterGroup.visible = false;
  scene.add(shutterGroup);

  const bladeMat = new THREE.MeshPhysicalMaterial({
    color: '#151922',
    roughness: 0.26,
    metalness: 0.92,
    clearcoat: 0.6,
  });
  const shutterBlades: THREE.Mesh[] = [];
  for (let i = 0; i < 8; i++) {
    const blade = new THREE.Mesh(new RoundedBoxGeometry(4.4, 2.35, 0.14, 3, 0.04), bladeMat);
    shutterGroup.add(blade);
    shutterBlades.push(blade);
  }

  // ========== ACT II & III: HERO CHAMFERED OCTAGONAL VALKEN CHAMBER (3-LAYER CUTAWAY) ==========
  const heroGroup = new THREE.Group();
  heroGroup.visible = false;
  scene.add(heroGroup);

  const titaniumMat = new THREE.MeshPhysicalMaterial({
    color: '#202632',
    roughness: 0.24,
    metalness: 0.9,
    clearcoat: 0.68,
  });
  const glassFreezeMat = new THREE.MeshPhysicalMaterial({
    color: '#52657A',
    roughness: 0.09,
    metalness: 0.24,
    transparent: true,
    opacity: 0.56,
    clearcoat: 0.96,
  });
  const slateCoreMat = new THREE.MeshPhysicalMaterial({
    color: '#7A94B0',
    emissive: '#3D5670',
    emissiveIntensity: 0.72,
    roughness: 0.2,
    metalness: 0.75,
    clearcoat: 0.8,
  });

  // Layer 1 (Top / Outer): Fail-Closed ProxyRelay Titanium Octagonal Ring
  const layerTopProxy = new THREE.Group();
  const topOctFrame = new THREE.Mesh(makeOctagonFrameGeometry(1.72, 1.34, 0.42), titaniumMat);
  topOctFrame.rotation.x = Math.PI / 2;
  layerTopProxy.add(topOctFrame);
  const topTrim = new THREE.Mesh(
    makeOctagonFrameGeometry(1.76, 1.66, 0.06),
    new THREE.MeshStandardMaterial({
      color: '#9CB3CC',
      emissive: '#4F6782',
      emissiveIntensity: 0.5,
      roughness: 0.22,
      metalness: 0.9,
    })
  );
  topTrim.rotation.x = Math.PI / 2;
  topTrim.position.y = 0.21;
  layerTopProxy.add(topTrim);
  heroGroup.add(layerTopProxy);

  // Layer 2 (Middle): 17-Field OS-Honest Optical Glass Lock Plate
  const layerMidFreeze = new THREE.Group();
  const midOctGlass = new THREE.Mesh(makeSolidOctagonGeometry(1.32, 0.28), glassFreezeMat);
  midOctGlass.rotation.x = Math.PI / 2;
  layerMidFreeze.add(midOctGlass);
  const apertureCRing = new THREE.Mesh(
    makeOpenCApertureGeometry(0.92, 0.12, 0.16),
    new THREE.MeshPhysicalMaterial({
      color: '#D8E0EB',
      roughness: 0.2,
      metalness: 0.85,
      clearcoat: 0.6,
    })
  );
  apertureCRing.rotation.x = Math.PI / 2;
  apertureCRing.position.y = 0.18;
  layerMidFreeze.add(apertureCRing);
  heroGroup.add(layerMidFreeze);

  // Layer 3 (Bottom / Inner Core): X25519 + AES-256-GCM Cryptographic Vault + Broadcast Play-Prism
  const layerBotVault = new THREE.Group();
  const botChassis = new THREE.Mesh(makeSolidOctagonGeometry(1.06, 0.42), titaniumMat);
  botChassis.rotation.x = Math.PI / 2;
  layerBotVault.add(botChassis);

  const coreFacetUpper = new THREE.Mesh(makePlayPrismFacet(true, 0.92, 0.28), slateCoreMat);
  coreFacetUpper.rotation.x = Math.PI / 2;
  coreFacetUpper.position.y = 0.24;
  layerBotVault.add(coreFacetUpper);

  const coreFacetLower = new THREE.Mesh(
    makePlayPrismFacet(false, 0.92, 0.28),
    new THREE.MeshPhysicalMaterial({
      color: '#F4F5F7',
      emissive: '#8894A5',
      emissiveIntensity: 0.25,
      roughness: 0.22,
      metalness: 0.45,
      clearcoat: 0.75,
    })
  );
  coreFacetLower.rotation.x = Math.PI / 2;
  coreFacetLower.position.y = 0.24;
  layerBotVault.add(coreFacetLower);
  heroGroup.add(layerBotVault);

  // Isolated 127.0.0.1 loopback ring floating below chamber
  const loopbackRing = new THREE.Mesh(
    new THREE.TorusGeometry(2.18, 0.025, 16, 80),
    new THREE.MeshStandardMaterial({
      color: '#7A94B0',
      emissive: '#4F6782',
      emissiveIntensity: 0.65,
      roughness: 0.25,
      metalness: 0.8,
    })
  );
  loopbackRing.rotation.x = Math.PI / 2;
  loopbackRing.position.y = -1.15;
  heroGroup.add(loopbackRing);

  // Studio Emerald 16-Check SanityGate Ring
  const sanityRingMat = new THREE.MeshStandardMaterial({
    color: '#8FC1A3',
    emissive: '#479468',
    emissiveIntensity: 1.15,
    transparent: true,
    opacity: 0,
    roughness: 0.2,
    metalness: 0.6,
  });
  const sanityRing = new THREE.Mesh(new THREE.TorusGeometry(2.05, 0.045, 16, 96), sanityRingMat);
  sanityRing.rotation.x = Math.PI / 2;
  heroGroup.add(sanityRing);

  // ========== ACT IV: 24 AIR-GAPPED OCTAGONAL CHAMBERS (6x4 GRID, ZERO CONDUITS) ==========
  const fleetGroup = new THREE.Group();
  fleetGroup.visible = false;
  scene.add(fleetGroup);

  const smallOctBodyGeo = makeSolidOctagonGeometry(0.68, 0.44);
  const smallOctRimGeo = makeOctagonFrameGeometry(0.71, 0.56, 0.08);
  const smallCoreGeo = new THREE.CylinderGeometry(0.22, 0.22, 0.12, 8);

  const fleetChambers: ValkenWorld['fleetChambers'] = [];
  const fCols = 6;
  const fRows = 4;
  for (let rz = 0; rz < fRows; rz++) {
    for (let cx = 0; cx < fCols; cx++) {
      const homeX = (cx - (fCols - 1) / 2) * 2.05;
      const homeZ = (rz - (fRows - 1) / 2) * 2.05;
      const isQuarantined = rz === 0 && cx === 0;
      const cg = new THREE.Group();
      cg.position.set(homeX, -1.25, homeZ);

      const body = new THREE.Mesh(smallOctBodyGeo, titaniumMat);
      body.rotation.x = Math.PI / 2;
      cg.add(body);

      const rimMat = new THREE.MeshStandardMaterial({
        color: '#7A94B0',
        emissive: '#4F6782',
        emissiveIntensity: 0.45,
        roughness: 0.24,
        metalness: 0.85,
      });
      const rimMesh = new THREE.Mesh(smallOctRimGeo, rimMat);
      rimMesh.rotation.x = Math.PI / 2;
      rimMesh.position.y = 0.22;
      cg.add(rimMesh);

      const coreMat = new THREE.MeshStandardMaterial({
        color: '#8FC1A3',
        emissive: '#459164',
        emissiveIntensity: 0.75,
        roughness: 0.2,
        metalness: 0.5,
      });
      const coreMesh = new THREE.Mesh(smallCoreGeo, coreMat);
      coreMesh.position.y = 0.24;
      cg.add(coreMesh);

      fleetGroup.add(cg);
      fleetChambers.push({
        group: cg,
        rimMat,
        coreMat,
        isQuarantined,
        homeX,
        homeZ,
        distCenter: Math.hypot(homeX, homeZ),
      });
    }
  }

  // Containment ring exclusively around the quarantined corner chamber
  const quarantineRing = new THREE.Mesh(
    new THREE.TorusGeometry(0.95, 0.04, 14, 48),
    new THREE.MeshStandardMaterial({
      color: '#E06860',
      emissive: '#C23830',
      emissiveIntensity: 1.4,
      transparent: true,
      opacity: 0,
    })
  );
  quarantineRing.rotation.x = Math.PI / 2;
  quarantineRing.position.set(-2.5 * 2.05, -1.02, -1.5 * 2.05);
  fleetGroup.add(quarantineRing);

  // ========== ACT V: ZENITH SCULPTED 3D BRAND MARK LOCKUP ==========
  const zenithGroup = new THREE.Group();
  zenithGroup.visible = false;
  scene.add(zenithGroup);

  const zenithOctagon = new THREE.Mesh(
    makeOctagonFrameGeometry(1.75, 1.48, 0.26),
    new THREE.MeshPhysicalMaterial({
      color: '#E8EDF4',
      roughness: 0.22,
      metalness: 0.82,
      clearcoat: 0.7,
    })
  );
  zenithGroup.add(zenithOctagon);

  const zenithCRing = new THREE.Mesh(
    makeOpenCApertureGeometry(1.06, 0.16, 0.22),
    new THREE.MeshPhysicalMaterial({
      color: '#B8C4D4',
      roughness: 0.25,
      metalness: 0.8,
      clearcoat: 0.65,
    })
  );
  zenithGroup.add(zenithCRing);

  const zenithFacetTop = new THREE.Mesh(makePlayPrismFacet(true, 1.15, 0.26), slateCoreMat);
  zenithGroup.add(zenithFacetTop);

  const zenithFacetBot = new THREE.Mesh(
    makePlayPrismFacet(false, 1.15, 0.26),
    new THREE.MeshPhysicalMaterial({
      color: '#F4F5F7',
      emissive: '#9BA5B5',
      emissiveIntensity: 0.3,
      roughness: 0.2,
      metalness: 0.4,
      clearcoat: 0.8,
    })
  );
  zenithGroup.add(zenithFacetBot);

  return {
    scene,
    camera,
    act1Group,
    dominoSlabs,
    conduitBars,
    shutterGroup,
    shutterBlades,
    heroGroup,
    layerTopProxy,
    layerMidFreeze,
    layerBotVault,
    coreFacetUpper,
    coreFacetLower,
    apertureCRing,
    loopbackRing,
    sanityRing,
    sanityRingMat,
    fleetGroup,
    fleetChambers,
    quarantineRing,
    zenithGroup,
    zenithOctagon,
    zenithCRing,
    zenithFacetTop,
    zenithFacetBot,
  };
}

interface ValkenDrawState {
  f: number;
  aspect: number;
}

function drawValkenWorld(w: ValkenWorld, s: ValkenDrawState, r: THREE.WebGLRenderer) {
  const { f, aspect } = s;
  const isSquare = aspect < 1.25;
  const zoomComp = isSquare ? 1.34 : 1.0;

  w.camera.aspect = aspect;
  w.camera.fov = isSquare ? 34 : 30;
  w.camera.updateProjectionMatrix();

  // Clean exact scene swaps (zero mesh overlap across transitions!)
  w.act1Group.visible = f < 420;
  w.shutterGroup.visible = f >= 385 && f < 525;
  w.heroGroup.visible = f >= 420 && f < 1320;
  w.fleetGroup.visible = f >= 1320 && f < 1680;
  w.zenithGroup.visible = f >= 1680;

  // ---------------- ACT I: DOMINO CONTAGION (0..420) ----------------
  if (w.act1Group.visible) {
    const t1 = invLerp(0, 420, f);
    const yaw = lerp(-0.34, 0.22, easeInOutCubic(t1));
    const dist = logLerp(13.4 * zoomComp, 11.4 * zoomComp, easeInOutCubic(t1));
    w.camera.position.set(Math.sin(yaw) * dist, lerp(2.15, 1.45, t1), Math.cos(yaw) * dist);
    w.camera.lookAt(0, -0.45, 0);

    // Contagion pulse strikes monolith 0 at f=65 and cascades across all 6 monoliths (unit tilts cleanly with its top rim!)
    w.dominoSlabs.forEach((sl, i) => {
      const hitAt = 65 + i * 44;
      const p = easeOutExpo(invLerp(hitAt, hitAt + 34, f));
      const baseC = new THREE.Color('#191E28').lerp(new THREE.Color('#561B1A'), p);
      const emC = new THREE.Color('#0B0F17').lerp(new THREE.Color('#8E2622'), p);
      sl.mat.color.copy(baseC);
      sl.mat.emissive.copy(emC);
      sl.mat.emissiveIntensity = lerp(0.25, 0.85, p);

      const rimC = new THREE.Color('#4F6782').lerp(new THREE.Color('#E06860'), p);
      sl.rimMat.color.copy(rimC);
      sl.rimMat.emissive.copy(rimC);
      sl.rimMat.emissiveIntensity = lerp(0.45, 1.55, p);

      sl.group.rotation.z = -p * 0.085;
      sl.group.position.y = -0.55 - p * 0.07;
    });

    w.conduitBars.forEach((cb, i) => {
      const cHit = 85 + i * 44;
      const cp = easeOutExpo(invLerp(cHit, cHit + 28, f));
      const col = new THREE.Color('#525866').lerp(new THREE.Color('#D8544C'), cp);
      cb.mat.color.copy(col);
      cb.mat.emissive.copy(col);
      cb.mat.emissiveIntensity = lerp(0.3, 1.55, cp);
    });
  }

  // ---------------- MECHANICAL 8-BLADE LEICA SHUTTER TRANSITION (385..525) ----------------
  if (w.shutterGroup.visible) {
    // Blades sweep 100% closed across the lens at f=418..424, hiding the world swap cleanly, then open on +7dB drop!
    const closeP = easeInOutCubic(invLerp(385, 418, f));
    const openP = easeOutExpo(invLerp(424, 520, f));
    const apertureR = f < 424 ? lerp(5.4, 0.28, closeP) : lerp(0.28, 6.2, openP);
    const spin = lerp(0, 0.55, closeP) + lerp(0, 1.25, openP);

    // Pin shutter perpendicular directly in front of camera for guaranteed full-frame coverage
    const camDir = new THREE.Vector3();
    w.camera.getWorldDirection(camDir);
    w.shutterGroup.position.copy(w.camera.position).addScaledVector(camDir, 4.4);
    w.shutterGroup.quaternion.copy(w.camera.quaternion);

    w.shutterBlades.forEach((b, i) => {
      const a = (i / 8) * Math.PI * 2 + spin;
      b.position.set(Math.cos(a) * apertureR, Math.sin(a) * apertureR, (i % 2) * 0.05);
      b.rotation.z = a + 0.55;
    });
  }

  // ---------------- ACT II & III: HERO VAULT CHAMBER + 3-LAYER CUTAWAY (420..1340) ----------------
  if (w.heroGroup.visible) {
    // Explode vertically into 3 machined strata from f=840..1210, then snap cleanly together f=1210..1285
    const expIn = easeOutQuint(invLerp(840, 915, f));
    const expOut = easeInOutQuart(invLerp(1210, 1285, f));
    const explode = expIn * (1 - expOut);

    const idleSpin = (f - 420) * 0.0065;
    w.heroGroup.rotation.y = idleSpin;
    // Lift hero chamber higher on 16:9 during Act III cutaway so bottom CutawayCallout never touches layerBotVault
    const yBase = isSquare ? -0.18 : lerp(-0.18, 0.34, explode);
    w.heroGroup.position.y = yBase + Math.sin(f * 0.024) * 0.04;

    // 3 layers vertical separation (slightly tighter on 16:9 for full breathing room above callout)
    const sepScale = isSquare ? 1.0 : 0.84;
    w.layerTopProxy.position.y = lerp(0.18, 1.48 * sepScale, explode);
    w.layerMidFreeze.position.y = lerp(0.0, 0.0, explode);
    w.layerBotVault.position.y = lerp(-0.14, -1.42 * sepScale, explode);

    // Subtle rotation counters on middle C-ring & inner vault
    w.apertureCRing.rotation.z = explode * 0.85;
    w.layerBotVault.rotation.y = -explode * 0.45;
    w.loopbackRing.position.y = lerp(-1.05, -2.0 * sepScale, explode);
    w.loopbackRing.scale.setScalar(lerp(1.0, 1.16, explode));

    // SanityGate emerald lock ring snaps around the re-assembled chamber at f=1235..1320
    const sanP = easeOutExpo(invLerp(1235, 1300, f));
    w.sanityRingMat.opacity = sanP;
    w.sanityRing.scale.setScalar(lerp(1.38, 1.0, sanP));
    w.sanityRing.rotation.z = lerp(-Math.PI, 0, sanP);

    if (f >= 420 && f < 1320) {
      const t23 = invLerp(420, 1320, f);
      const yawDeg = lerp(-24, 38, easeInOutCubic(t23));
      const pitchDeg = lerp(24, 16, easeOutQuint(invLerp(420, 840, f)))
        - 4 * explode
        + 14 * easeInOutCubic(invLerp(1230, 1320, f));
      const wideBoost = isSquare ? 1.0 : 1.18;
      const dist = logLerp(7.4 * zoomComp * wideBoost, 8.9 * zoomComp * wideBoost, explode) * lerp(1.0, 0.94, invLerp(1230, 1320, f));
      const yaw = (yawDeg * Math.PI) / 180;
      const pitch = (pitchDeg * Math.PI) / 180;
      w.camera.position.set(
        Math.sin(yaw) * Math.cos(pitch) * dist,
        Math.sin(pitch) * dist,
        Math.cos(yaw) * Math.cos(pitch) * dist
      );
      w.camera.lookAt(0, isSquare ? 0.05 : -0.05, 0);
    }
  }

  // ---------------- ACT IV: 24 AIR-GAPPED CHAMBERS (1300..1720) ----------------
  if (w.fleetGroup.visible) {
    const enterP = easeOutQuint(invLerp(1305, 1395, f));
    const exitP = easeInOutCubic(invLerp(1660, 1718, f));
    const qHit = easeOutExpo(invLerp(1455, 1515, f));

    w.fleetChambers.forEach((ch) => {
      const delay = ch.distCenter * 3.5;
      const cp = easeOutExpo(invLerp(1305 + delay, 1380 + delay, f));
      ch.group.position.y = lerp(-2.2, -1.25, cp) + Math.sin(f * 0.028 + ch.distCenter) * 0.025;
      const sc = lerp(0.15, 1.0, cp) * lerp(1.0, 0.02, exitP);
      ch.group.scale.setScalar(Math.max(0.01, sc));

      if (ch.isQuarantined) {
        const qCol = new THREE.Color('#7A94B0').lerp(new THREE.Color('#E06860'), qHit);
        ch.rimMat.color.copy(qCol);
        ch.rimMat.emissive.copy(qCol);
        ch.rimMat.emissiveIntensity = lerp(0.45, 1.6, qHit);
        ch.coreMat.color.copy(new THREE.Color('#8FC1A3').lerp(new THREE.Color('#E0564E'), qHit));
        ch.coreMat.emissive.copy(new THREE.Color('#459164').lerp(new THREE.Color('#B82E28'), qHit));
      } else {
        ch.rimMat.color.set('#7A94B0');
        ch.rimMat.emissive.set('#4F6782');
        ch.rimMat.emissiveIntensity = 0.45;
        ch.coreMat.color.set('#8FC1A3');
        ch.coreMat.emissive.set('#459164');
      }
    });

    const qRingMat = w.quarantineRing.material as THREE.MeshStandardMaterial;
    qRingMat.opacity = qHit * (1 - exitP);
    w.quarantineRing.scale.setScalar(lerp(0.6, 1.08, qHit) + Math.sin(f * 0.1) * 0.03 * qHit);

    if (f >= 1320 && f < 1680) {
      const t4 = invLerp(1320, 1680, f);
      const yawDeg = lerp(28, -14, easeInOutCubic(t4));
      const pitchDeg = lerp(32, 43, easeInOutCubic(t4));
      const dist = logLerp(18.0 * zoomComp, 15.8 * zoomComp, easeInOutCubic(t4));
      const yaw = (yawDeg * Math.PI) / 180;
      const pitch = (pitchDeg * Math.PI) / 180;
      w.camera.position.set(
        Math.sin(yaw) * Math.cos(pitch) * dist,
        Math.sin(pitch) * dist - 0.5,
        Math.cos(yaw) * Math.cos(pitch) * dist
      );
      w.camera.lookAt(0, -1.15, 0);
    }
  }

  // ---------------- ACT V: ZENITH SCULPTED 3D BRANDMARK LOCKUP (1680..1920) ----------------
  if (w.zenithGroup.visible) {
    const p5 = easeOutExpo(invLerp(1680, 1775, f));
    const idleT = Math.max(0, f - 1680) / 60;
    const zTargetY = isSquare ? 0.72 : 0.78;
    const zTargetScale = isSquare ? 0.92 : 0.7;

    w.zenithGroup.position.set(0, lerp(0.15, zTargetY, p5) + Math.sin(idleT * 1.3) * 0.035, 0);
    w.zenithGroup.scale.setScalar(lerp(0.42, zTargetScale, p5));
    // Smooth alignment from slight 3D architectural tilt into dead-on iconic zenith reflection
    w.zenithGroup.rotation.x = lerp(0.75, 0.12, p5) + Math.sin(idleT * 0.8) * 0.03;
    w.zenithGroup.rotation.y = lerp(-0.68, 0.08, p5) + Math.sin(idleT * 0.7) * 0.06;

    // Concentric C-ring sweeps smoothly into final alignment
    w.zenithCRing.rotation.z = lerp(-1.2, 0, p5);
    w.zenithFacetTop.position.z = lerp(0.55, 0.04, p5);
    w.zenithFacetBot.position.z = lerp(-0.45, 0.04, p5);

    if (f >= 1680) {
      const t5 = invLerp(1680, 1920, f);
      const dist = logLerp((isSquare ? 8.8 : 9.4) * zoomComp, (isSquare ? 8.1 : 8.7) * zoomComp, t5);
      w.camera.position.set(0, 0.25, dist);
      w.camera.lookAt(0, 0.14, 0);
    }
  }

  r.render(w.scene, w.camera);
}

function ValkenBeatHeadline({
  text,
  sub,
  start,
  end,
  isSquare,
  accentBadge,
}: {
  text: string;
  sub?: string;
  start: number;
  end: number;
  isSquare: boolean;
  accentBadge?: { label: string; tone: 'slate' | 'good' | 'bad' };
}) {
  const f = useCurrentFrame();
  if (f < start || f > end + 20) return null;
  const pIn = easeOutExpo(invLerp(start, start + 26, f));
  const pOut = easeInOutCubic(invLerp(end - 18, end, f));
  const y = lerp(30, 0, pIn) - pOut * 24;
  const opacity = pIn * (1 - pOut);

  const badgeColors = {
    slate: { bg: 'rgba(79, 103, 130, 0.24)', border: '#7A94B0', text: '#C8D6E5' },
    good: { bg: 'rgba(47, 106, 76, 0.26)', border: '#8FC1A3', text: '#D9F2E3' },
    bad: { bg: 'rgba(168, 67, 58, 0.28)', border: '#E0877D', text: '#F8D4D0' },
  };

  return (
    <div
      style={{
        position: 'absolute',
        top: isSquare ? 86 : 64,
        left: '8%',
        right: '8%',
        textAlign: 'center',
        pointerEvents: 'none',
        transform: `translate3d(0, ${y}px, 0.01px)`,
        willChange: 'transform',
        opacity,
      }}
    >
      <div
        style={{
          fontFamily: fonts.inter,
          fontWeight: 500,
          fontSize: isSquare ? 62 : 72,
          letterSpacing: '-0.028em',
          lineHeight: 1.06,
          color: '#F4F5F7',
        }}
      >
        {text}
      </div>
      {sub ? (
        <div
          style={{
            marginTop: 14,
            fontFamily: fonts.mono,
            fontWeight: 400,
            fontSize: isSquare ? 24 : 25,
            letterSpacing: '0.015em',
            color: '#9BA1AE',
            fontVariantNumeric: 'tabular-nums',
          }}
        >
          {sub}
        </div>
      ) : null}
      {accentBadge ? (
        <div
          style={{
            display: 'inline-flex',
            alignItems: 'center',
            gap: 10,
            marginTop: 18,
            padding: '10px 22px',
            borderRadius: 6,
            backgroundColor: badgeColors[accentBadge.tone].bg,
            border: `1.5px solid ${badgeColors[accentBadge.tone].border}`,
            fontFamily: fonts.mono,
            fontSize: 22,
            fontWeight: 500,
            color: badgeColors[accentBadge.tone].text,
            fontVariantNumeric: 'tabular-nums',
          }}
        >
          <span
            style={{
              width: 9,
              height: 9,
              borderRadius: '50%',
              backgroundColor: badgeColors[accentBadge.tone].border,
            }}
          />
          {accentBadge.label}
        </div>
      ) : null}
    </div>
  );
}

// Focused bottom-safe architectural cutaway callout (one active layer at a time during Act III)
function CutawayCallout({
  step,
  title,
  detail,
  start,
  end,
  isSquare,
  good,
}: {
  step: string;
  title: string;
  detail: string;
  start: number;
  end: number;
  isSquare: boolean;
  good?: boolean;
}) {
  const f = useCurrentFrame();
  if (f < start || f > end + 16) return null;
  const pIn = easeOutExpo(invLerp(start, start + 22, f));
  const pOut = easeInOutCubic(invLerp(end - 16, end, f));
  const y = lerp(24, 0, pIn) + pOut * 16;
  const opacity = pIn * (1 - pOut);

  return (
    <div
      style={{
        position: 'absolute',
        bottom: isSquare ? 88 : 66,
        left: '8%',
        right: '8%',
        display: 'flex',
        justifyContent: 'center',
        pointerEvents: 'none',
        transform: `translate3d(0, ${y}px, 0.01px)`,
        willChange: 'transform',
        opacity,
      }}
    >
      <div
        style={{
          display: 'inline-flex',
          flexDirection: 'column',
          alignItems: 'center',
          padding: isSquare ? '18px 34px' : '16px 36px',
          borderRadius: 8,
          backgroundColor: 'rgba(14, 16, 20, 0.88)',
          border: `1.5px solid ${good ? 'rgba(143, 193, 163, 0.55)' : 'rgba(122, 148, 176, 0.36)'}`,
        }}
      >
        <div
          style={{
            fontFamily: fonts.mono,
            fontSize: 21,
            color: good ? '#8FC1A3' : '#7A94B0',
            letterSpacing: '0.04em',
            fontVariantNumeric: 'tabular-nums',
          }}
        >
          {step}
        </div>
        <div
          style={{
            marginTop: 6,
            fontFamily: fonts.inter,
            fontWeight: 500,
            fontSize: isSquare ? 34 : 36,
            letterSpacing: '-0.02em',
            color: '#F4F5F7',
          }}
        >
          {title}
        </div>
        <div
          style={{
            marginTop: 4,
            fontFamily: fonts.inter,
            fontWeight: 400,
            fontSize: isSquare ? 22 : 24,
            color: '#9BA1AE',
          }}
        >
          {detail}
        </div>
      </div>
    </div>
  );
}

export const Valken3DLaunchCore: React.FC = () => {
  const f = useCurrentFrame();
  const { width, height } = useVideoConfig();
  const aspect = width / height;
  const isSquare = aspect < 1.25;

  const lockupP = easeOutExpo(invLerp(1715, 1780, f));

  return (
    <AbsoluteFill style={{ backgroundColor: '#08090C' }}>
      {/* Fresh Berlin minimal dub-techno synced to +7 dB bar-1 lift at 7.0s Vault Aperture opening (Rule 51: zero SFX over music) */}
      <Music
        src="music/dub_techno_123.mp3"
        startFrom={24.31}
        volume={0.86}
        fadeIn={16}
        fadeOut={64}
      />

      {/* Real 60fps Three.js PBR WebGL Stage */}
      <GLView
        id={`valken-3d-vault-${width}x${height}`}
        build={buildValkenWorld}
        draw={drawValkenWorld}
        state={{ f, aspect }}
        width={width}
        height={height}
        ss={1.25}
      />

      {/* Act I Headline */}
      <ValkenBeatHeadline
        text="One linked signal burns the fleet"
        sub="Exposed CDP ports · Cloud-custodied cookies"
        start={14}
        end={394}
        isSquare={isSquare}
      />

      {/* Act II Headline */}
      <ValkenBeatHeadline
        text="Zero-CDP by default"
        sub="Native Rust · Air-gapped local chamber"
        start={452}
        end={820}
        isSquare={isSquare}
        accentBadge={{ label: '127.0.0.1 LOOPBACK ONLY', tone: 'slate' }}
      />

      {/* Act III Headline + Single-Focused 3-Layer Cutaway Callouts */}
      <ValkenBeatHeadline
        text="Three Rust isolation layers"
        start={854}
        end={1300}
        isSquare={isSquare}
      />
      <CutawayCallout
        step="LAYER 01 · NETWORK"
        title="Fail-closed ProxyRelay"
        detail="Credentials stay in zeroized RAM, never browser argv"
        start={868}
        end={996}
        isSquare={isSquare}
      />
      <CutawayCallout
        step="LAYER 02 · HARDWARE"
        title="17-field OS-honest lock"
        detail="Freezes on first Google login · Zero fake canvas noise"
        start={1004}
        end={1126}
        isSquare={isSquare}
      />
      <CutawayCallout
        step="LAYER 03 · VAULT"
        title="X25519 + AES-256-GCM"
        detail="Per-profile zero-knowledge encryption · 0 plaintext bytes"
        start={1134}
        end={1232}
        isSquare={isSquare}
      />
      <CutawayCallout
        step="PRE-LAUNCH GATE"
        title="SanityGate 16/16 passed"
        detail="Exit IP · Dual-stack DNS · Anti-linkage ledger verified"
        start={1238}
        end={1315}
        isSquare={isSquare}
        good
      />

      {/* Act IV Headline */}
      <ValkenBeatHeadline
        text="Unlimited local profiles"
        sub="One quarantined channel · 23 untouched · $0 local"
        start={1346}
        end={1664}
        isSquare={isSquare}
      />

      {/* Act V Zenith Architectural Lockup */}
      {f >= 1705 ? (
        <div
          style={{
            position: 'absolute',
            left: '8%',
            right: '8%',
            bottom: isSquare ? 114 : 92,
            textAlign: 'center',
            pointerEvents: 'none',
            transform: `translate3d(0, ${lerp(28, 0, lockupP)}px, 0.01px)`,
            willChange: 'transform',
            opacity: lockupP,
          }}
        >
          <div
            style={{
              fontFamily: fonts.inter,
              fontWeight: 500,
              fontSize: isSquare ? 78 : 88,
              letterSpacing: '-0.03em',
              lineHeight: 1.04,
              color: '#F4F5F7',
            }}
          >
            Valken Browser
          </div>
          <div
            style={{
              marginTop: 14,
              fontFamily: fonts.inter,
              fontWeight: 400,
              fontSize: isSquare ? 27 : 29,
              letterSpacing: '-0.01em',
              color: '#9BA1AE',
            }}
          >
            Zero-CDP · X25519 Vault · Unlimited Local Free
          </div>
          <div
            style={{
              marginTop: 18,
              fontFamily: fonts.mono,
              fontWeight: 400,
              fontSize: isSquare ? 24 : 25,
              letterSpacing: '0.02em',
              color: '#7A94B0',
            }}
          >
            schreinercontentsystems.com
          </div>
        </div>
      ) : null}
    </AbsoluteFill>
  );
};
