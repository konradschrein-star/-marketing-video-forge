// Film #1: Uploader VA - "The Kinetic Loom"
// 60fps Three.js PBR 3D Motion Graphic Launch Film (1:1 X Flagship + 16:9 Cinema Hero)
// Zero recycled assets, zero synthetic SFX over mastered music (Rule 51), zero SVG MSAA stepping (Rule 49).
import React from 'react';
import { AbsoluteFill, useCurrentFrame, useVideoConfig } from 'remotion';
import * as THREE from 'three';
import { RoomEnvironment } from 'three/examples/jsm/environments/RoomEnvironment.js';
import { RoundedBoxGeometry } from 'three/examples/jsm/geometries/RoundedBoxGeometry.js';
import { GLView, Music, fonts, clamp } from '../../kit';

export const uploader3dDuration = 1800; // 30.0s @ 60fps
export const LOCKUP = 1580;

export const T = {
  act1End: 360,    // 6.0s  - camera dives through fractured Verification Glass into Obsidian chamber
  act2End: 720,    // 12.0s - biological curve reaches exploded 3D YouTube Studio slabs
  act3Mid: 990,    // 16.5s - shift focus to slabs 04-05
  act3End: 1200,   // 20.0s - smooth logScale pull-back to 12-node local aluminum fleet plinth
  act4End: 1560,   // 26.0s - 12 nodes converge into sculpted 3D Anvil monolith
  end: 1800,       // 30.0s
};

export const JOINS = [
  { at: 336, len: 56 },
  { at: 696, len: 54 },
  { at: 1176, len: 60 },
  { at: 1536, len: 54 },
];

// Explicit smooth math helpers (avoiding argument-order pitfalls)
const lerp = (a: number, b: number, t: number) => a + (b - a) * t;
const invLerp = (a: number, b: number, v: number) => clamp((v - a) / (b - a));
const easeOutExpo = (t: number) => (t <= 0 ? 0 : t >= 1 ? 1 : 1 - Math.pow(2, -10 * t));
const easeInOutCubic = (t: number) => (t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2);
const easeOutQuint = (t: number) => 1 - Math.pow(1 - clamp(t), 5);
const easeInOutQuart = (t: number) => (t < 0.5 ? 8 * t * t * t * t : 1 - Math.pow(-2 * t + 2, 4) / 2);
const minJerk = (t: number) => {
  const u = clamp(t);
  return u * u * u * (10 - 15 * u + 6 * u * u);
};
const logLerp = (a: number, b: number, t: number) => a * Math.pow(b / a, clamp(t));

// Procedural high-res CanvasTexture for the 5 real YouTube Studio 3D slabs
interface SlabDef {
  step: string;
  title: string;
  primary: string;
  secondary: string;
  badge: string;
}

const STUDIO_SLABS: SlabDef[] = [
  {
    step: '01 / UPLOAD',
    title: 'YouTube Studio',
    primary: 'episode_4k_master.mp4',
    secondary: 'Direct local file drop',
    badge: '100% UPLOADED',
  },
  {
    step: '02 / DETAILS',
    title: 'Metadata & Audience',
    primary: 'Title, tags & chapters',
    secondary: 'Not made for kids',
    badge: 'FIELDS LOCKED',
  },
  {
    step: '03 / MONETIZATION',
    title: 'Ad Suitability',
    primary: 'Monetization: On',
    secondary: 'Mid-rolls & certification',
    badge: 'ENABLED',
  },
  {
    step: '04 / VIDEO ELEMENTS',
    title: 'End Screens & Cards',
    primary: 'Best-for-viewer + Sub',
    secondary: 'Aligned to outro frame',
    badge: 'ATTACHED',
  },
  {
    step: '05 / VISIBILITY',
    title: 'Publish Schedule',
    primary: 'Private Draft Ready',
    secondary: 'Scheduled 18:00 local',
    badge: 'VERIFIED',
  },
];

function makeStudioSlabTexture(def: SlabDef, active: boolean): THREE.CanvasTexture {
  const c = document.createElement('canvas');
  c.width = 1024;
  c.height = 616;
  const g = c.getContext('2d')!;

  // Obsidian matte UI surface
  g.fillStyle = '#0F1218';
  g.fillRect(0, 0, 1024, 616);

  // Subtle top sheen band
  const grad = g.createLinearGradient(0, 0, 0, 180);
  grad.addColorStop(0, 'rgba(255,255,255,0.055)');
  grad.addColorStop(1, 'rgba(255,255,255,0)');
  g.fillStyle = grad;
  g.fillRect(0, 0, 1024, 180);

  // Outer precision border
  g.strokeStyle = active ? 'rgba(143, 193, 163, 0.78)' : 'rgba(122, 148, 176, 0.32)';
  g.lineWidth = active ? 8 : 4;
  g.strokeRect(12, 12, 1000, 592);

  // Header bar
  g.fillStyle = '#151922';
  g.fillRect(16, 16, 992, 92);
  g.fillStyle = 'rgba(255,255,255,0.08)';
  g.fillRect(16, 108, 992, 2);

  // YouTube Studio red mark (clean geometric play rect)
  g.fillStyle = '#D93B34';
  g.beginPath();
  g.roundRect(48, 38, 60, 44, 10);
  g.fill();
  g.fillStyle = '#FFFFFF';
  g.beginPath();
  g.moveTo(71, 50);
  g.lineTo(90, 60);
  g.lineTo(71, 70);
  g.closePath();
  g.fill();

  // Header step text
  g.fillStyle = '#F4F5F7';
  g.font = '600 32px Inter, sans-serif';
  g.fillText(def.title, 128, 72);

  g.fillStyle = '#7A94B0';
  g.font = '500 26px "Geist Mono", monospace';
  g.textAlign = 'right';
  g.fillText(def.step, 968, 70);
  g.textAlign = 'left';

  // Primary large mobile-readable label
  g.fillStyle = '#F4F5F7';
  g.font = '600 62px Inter, sans-serif';
  g.fillText(def.primary, 52, 260);

  // Secondary descriptor
  g.fillStyle = '#9BA1AE';
  g.font = '400 38px Inter, sans-serif';
  g.fillText(def.secondary, 52, 330);

  // Clean progress bar / rail
  g.fillStyle = 'rgba(255,255,255,0.09)';
  g.beginPath();
  g.roundRect(52, 396, 916, 18, 9);
  g.fill();

  g.fillStyle = active ? '#8FC1A3' : '#7A94B0';
  g.beginPath();
  g.roundRect(52, 396, active ? 916 : 360, 18, 9);
  g.fill();

  // Bottom status badge pill
  const pillW = 360;
  const pillH = 68;
  g.fillStyle = active ? 'rgba(47, 106, 76, 0.28)' : 'rgba(79, 103, 130, 0.22)';
  g.strokeStyle = active ? '#8FC1A3' : '#7A94B0';
  g.lineWidth = 3;
  g.beginPath();
  g.roundRect(52, 480, pillW, pillH, 12);
  g.fill();
  g.stroke();

  // Dot + badge text
  g.fillStyle = active ? '#8FC1A3' : '#7A94B0';
  g.beginPath();
  g.arc(92, 514, 10, 0, Math.PI * 2);
  g.fill();

  g.fillStyle = active ? '#D9F2E3' : '#C8D6E5';
  g.font = '600 28px "Geist Mono", monospace';
  g.fillText(def.badge, 120, 524);

  // Right corner Zero-CDP seal
  g.fillStyle = '#636A78';
  g.font = '500 24px "Geist Mono", monospace';
  g.textAlign = 'right';
  g.fillText('ZERO-CDP · LOCAL UIA', 968, 524);
  g.textAlign = 'left';

  const tex = new THREE.CanvasTexture(c);
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.anisotropy = 8;
  return tex;
}

function makeFloorGridTexture(dark: boolean): THREE.CanvasTexture {
  const c = document.createElement('canvas');
  c.width = 512;
  c.height = 512;
  const g = c.getContext('2d')!;
  g.fillStyle = dark ? '#0A0C10' : '#F0EFEA';
  g.fillRect(0, 0, 512, 512);
  g.strokeStyle = dark ? 'rgba(122, 148, 176, 0.11)' : 'rgba(17, 19, 23, 0.07)';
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
  tex.repeat.set(16, 16);
  tex.colorSpace = THREE.SRGBColorSpace;
  return tex;
}

function makeAnvilGeometry(): THREE.ExtrudeGeometry {
  // Architectural precision-machined SCS Anvil silhouette in 3D
  const s = new THREE.Shape();
  s.moveTo(-1.35, 0.72);
  s.lineTo(1.12, 0.72);
  s.lineTo(1.62, 0.42);
  s.lineTo(0.88, 0.18);
  s.lineTo(0.68, -0.34);
  s.lineTo(1.02, -0.78);
  s.lineTo(-1.05, -0.78);
  s.lineTo(-0.72, -0.34);
  s.lineTo(-0.84, 0.24);
  s.lineTo(-1.52, 0.44);
  s.closePath();

  const geo = new THREE.ExtrudeGeometry(s, {
    depth: 0.56,
    bevelEnabled: true,
    bevelThickness: 0.08,
    bevelSize: 0.07,
    bevelSegments: 5,
    curveSegments: 16,
  });
  geo.center();
  return geo;
}

interface UploaderWorld {
  scene: THREE.Scene;
  camera: THREE.PerspectiveCamera;
  keyLight: THREE.DirectionalLight;
  rimLight: THREE.DirectionalLight;
  floorLight: THREE.Mesh;
  floorDark: THREE.Mesh;
  // Act I: Mechanical Trap
  act1Group: THREE.Group;
  botCubes: THREE.Mesh[];
  rigidBars: THREE.Mesh[];
  glassWall: THREE.Mesh;
  glassWallFrame: THREE.Mesh;
  shards: { mesh: THREE.Mesh; dir: THREE.Vector3; rot: THREE.Vector3 }[];
  // Act II: Biological Curve
  act2Group: THREE.Group;
  bioCurve: THREE.CatmullRomCurve3;
  bioTube: THREE.Mesh;
  bioTubeGeo: THREE.TubeGeometry;
  stylusGroup: THREE.Group;
  velocityRings: THREE.Mesh[];
  gate2Glass: THREE.Mesh;
  gate2Rim: THREE.Mesh;
  // Act III & IV: 5 Exploded YouTube Studio Slabs
  act3Group: THREE.Group;
  slabGroups: {
    group: THREE.Group;
    frameMat: THREE.MeshPhysicalMaterial;
    faceMat: THREE.MeshBasicMaterial;
    texIdle: THREE.CanvasTexture;
    texActive: THREE.CanvasTexture;
    baseZ: number;
  }[];
  studioSplineGeo: THREE.TubeGeometry;
  studioSplineMesh: THREE.Mesh;
  // Act V: 12-Node Local Aluminum Fleet Plinth
  act4Group: THREE.Group;
  plinth: THREE.Mesh;
  fleetNodes: {
    group: THREE.Group;
    bezelMat: THREE.MeshStandardMaterial;
    homeX: number;
    homeZ: number;
    idx: number;
  }[];
  // Act VI: Sculpted 3D Anvil Monolith
  act5Group: THREE.Group;
  anvilMesh: THREE.Mesh;
  anvilRing: THREE.Mesh;
}

function buildUploaderWorld(r: THREE.WebGLRenderer): UploaderWorld {
  const scene = new THREE.Scene();
  scene.background = new THREE.Color('#F3F2EE');
  scene.fog = new THREE.Fog('#F3F2EE', 16, 42);

  r.toneMapping = THREE.NeutralToneMapping;
  r.toneMappingExposure = 1.05;

  const pm = new THREE.PMREMGenerator(r);
  const env = pm.fromScene(new RoomEnvironment(), 0.04).texture;
  pm.dispose();
  scene.environment = env;
  scene.environmentIntensity = 0.72;

  const keyLight = new THREE.DirectionalLight(0xffffff, 1.85);
  keyLight.position.set(-5, 9, 6);
  scene.add(keyLight);

  const rimLight = new THREE.DirectionalLight(0x8ba8c7, 1.15);
  rimLight.position.set(7, 4, -5);
  scene.add(rimLight);

  const fillLight = new THREE.DirectionalLight(0xd9e4f0, 0.5);
  fillLight.position.set(0, -4, 6);
  scene.add(fillLight);

  const camera = new THREE.PerspectiveCamera(32, 1, 0.1, 120);

  // Two precision studio floors (swapped seamlessly at world flip)
  const floorLight = new THREE.Mesh(
    new THREE.PlaneGeometry(56, 56),
    new THREE.MeshStandardMaterial({
      map: makeFloorGridTexture(false),
      roughness: 0.85,
      metalness: 0.05,
    })
  );
  floorLight.rotation.x = -Math.PI / 2;
  floorLight.position.y = -1.35;
  scene.add(floorLight);

  const floorDark = new THREE.Mesh(
    new THREE.PlaneGeometry(56, 56),
    new THREE.MeshStandardMaterial({
      map: makeFloorGridTexture(true),
      roughness: 0.55,
      metalness: 0.3,
    })
  );
  floorDark.rotation.x = -Math.PI / 2;
  floorDark.position.y = -1.35;
  floorDark.visible = false;
  scene.add(floorDark);

  // ========== ACT I: MECHANICAL TRAP (Gallery Ceramic Light World) ==========
  const act1Group = new THREE.Group();
  scene.add(act1Group);

  const darkBotMat = new THREE.MeshPhysicalMaterial({
    color: '#191D24',
    roughness: 0.34,
    metalness: 0.55,
    clearcoat: 0.35,
  });

  const botCubes: THREE.Mesh[] = [];
  const botPositions: [number, number, number][] = [
    [-3.4, -0.75, 1.3],
    [-1.4, -0.75, -0.9],
    [-0.1, -0.75, 1.0],
  ];
  for (const pos of botPositions) {
    const m = new THREE.Mesh(new RoundedBoxGeometry(1.05, 1.05, 1.05, 4, 0.08), darkBotMat.clone());
    m.position.set(...pos);
    act1Group.add(m);
    botCubes.push(m);
  }

  // Rigid 90-degree rectilinear red-copper bot vectors
  const rigidMat = new THREE.MeshStandardMaterial({
    color: '#C24A3E',
    emissive: '#7A2018',
    emissiveIntensity: 0.65,
    roughness: 0.28,
    metalness: 0.5,
  });

  const barSpecs: { from: [number, number, number]; to: [number, number, number] }[] = [
    { from: [-3.4, -0.65, 1.3], to: [-1.4, -0.65, 1.3] },
    { from: [-1.4, -0.65, 1.3], to: [-1.4, -0.65, -0.9] },
    { from: [-1.4, -0.65, -0.9], to: [-0.1, -0.65, -0.9] },
    { from: [-0.1, -0.65, -0.9], to: [-0.1, -0.65, 1.0] },
    { from: [-0.1, -0.65, 1.0], to: [1.55, -0.65, 1.0] },
  ];
  const rigidBars: THREE.Mesh[] = [];
  for (const spec of barSpecs) {
    const a = new THREE.Vector3(...spec.from);
    const b = new THREE.Vector3(...spec.to);
    const len = a.distanceTo(b);
    const bar = new THREE.Mesh(new THREE.BoxGeometry(len, 0.085, 0.085), rigidMat.clone());
    const mid = a.clone().add(b).multiplyScalar(0.5);
    bar.position.copy(mid);
    if (Math.abs(b.z - a.z) > 0.1) bar.rotation.y = Math.PI / 2;
    bar.userData = { fullLen: len, a, b };
    act1Group.add(bar);
    rigidBars.push(bar);
  }

  // Towering Frosted Glass Verification Monolith at x = +1.7 (calibrated cleanly below top headline)
  const glassWall = new THREE.Mesh(
    new RoundedBoxGeometry(0.18, 2.95, 4.1, 4, 0.04),
    new THREE.MeshPhysicalMaterial({
      color: '#DCE4EE',
      roughness: 0.14,
      metalness: 0.08,
      transparent: true,
      opacity: 0.72,
      clearcoat: 0.85,
    })
  );
  glassWall.position.set(1.75, 0.12, 0.1);
  act1Group.add(glassWall);

  const glassWallFrame = new THREE.Mesh(
    new RoundedBoxGeometry(0.24, 0.11, 4.18, 3, 0.03),
    new THREE.MeshStandardMaterial({
      color: '#4F6782',
      emissive: '#4F6782',
      emissiveIntensity: 0.35,
      roughness: 0.25,
      metalness: 0.7,
    })
  );
  glassWallFrame.position.set(1.75, 1.62, 0.1);
  act1Group.add(glassWallFrame);

  // Recoil shards spawned on impact
  const shards: { mesh: THREE.Mesh; dir: THREE.Vector3; rot: THREE.Vector3 }[] = [];
  for (let i = 0; i < 12; i++) {
    const angle = (i / 12) * Math.PI * 2;
    const shard = new THREE.Mesh(
      new THREE.OctahedronGeometry(0.13 + (i % 3) * 0.04, 0),
      new THREE.MeshPhysicalMaterial({
        color: '#C24A3E',
        emissive: '#6E1E17',
        emissiveIntensity: 0.5,
        roughness: 0.22,
        metalness: 0.4,
      })
    );
    shard.position.set(1.58, -0.65, 1.0);
    shard.visible = false;
    act1Group.add(shard);
    shards.push({
      mesh: shard,
      dir: new THREE.Vector3(
        -0.9 - (i % 4) * 0.35,
        0.5 + Math.sin(angle) * 0.75,
        Math.cos(angle) * 1.05
      ),
      rot: new THREE.Vector3(1.8 + i * 0.2, 2.4 - i * 0.15, 1.2 + i * 0.1),
    });
  }

  // ========== ACT II: BIOLOGICAL CURVE (Obsidian Chamber) ==========
  const act2Group = new THREE.Group();
  act2Group.visible = false;
  scene.add(act2Group);

  const bioCurve = new THREE.CatmullRomCurve3([
    new THREE.Vector3(-4.2, -0.78, 1.5),
    new THREE.Vector3(-2.6, 0.12, 0.9),
    new THREE.Vector3(-0.9, -0.52, -0.3),
    new THREE.Vector3(0.55, 0.24, -0.1),
    new THREE.Vector3(2.15, -0.22, 0.25),
    new THREE.Vector3(4.1, 0.05, -0.4),
  ]);
  const bioTubeGeo = new THREE.TubeGeometry(bioCurve, 180, 0.068, 16, false);
  const bioTubeMat = new THREE.MeshPhysicalMaterial({
    color: '#9CB8D4',
    emissive: '#4F6782',
    emissiveIntensity: 0.85,
    roughness: 0.18,
    metalness: 0.65,
    clearcoat: 0.9,
  });
  const bioTube = new THREE.Mesh(bioTubeGeo, bioTubeMat);
  act2Group.add(bioTube);

  // Sculpted Brushed-Titanium Optical Stylus riding the curve
  const stylusGroup = new THREE.Group();
  const stylusBody = new THREE.Mesh(
    new THREE.CylinderGeometry(0.11, 0.03, 0.88, 24),
    new THREE.MeshPhysicalMaterial({
      color: '#D8DDE6',
      roughness: 0.22,
      metalness: 0.92,
      clearcoat: 0.6,
    })
  );
  stylusBody.position.y = 0.46;
  stylusGroup.add(stylusBody);

  const stylusCollar = new THREE.Mesh(
    new THREE.TorusGeometry(0.125, 0.024, 14, 32),
    new THREE.MeshStandardMaterial({
      color: '#7A94B0',
      emissive: '#7A94B0',
      emissiveIntensity: 0.8,
      roughness: 0.2,
      metalness: 0.7,
    })
  );
  stylusCollar.rotation.x = Math.PI / 2;
  stylusCollar.position.y = 0.56;
  stylusGroup.add(stylusCollar);

  const stylusTip = new THREE.Mesh(
    new THREE.SphereGeometry(0.085, 20, 20),
    new THREE.MeshBasicMaterial({ color: '#E8F2FC' })
  );
  stylusGroup.add(stylusTip);
  act2Group.add(stylusGroup);

  // Subtle velocity cadence rings spaced along the curve
  const velocityRings: THREE.Mesh[] = [];
  for (let i = 0; i < 14; i++) {
    const u = minJerk((i + 1) / 15);
    const pt = bioCurve.getPoint(u);
    const tan = bioCurve.getTangent(u);
    const ring = new THREE.Mesh(
      new THREE.TorusGeometry(0.24, 0.011, 10, 32),
      new THREE.MeshStandardMaterial({
        color: '#7A94B0',
        emissive: '#4F6782',
        emissiveIntensity: 0.55,
        transparent: true,
        opacity: 0.5,
        roughness: 0.3,
        metalness: 0.6,
      })
    );
    ring.position.copy(pt);
    ring.quaternion.setFromUnitVectors(new THREE.Vector3(0, 0, 1), tan);
    ring.userData = { u };
    act2Group.add(ring);
    velocityRings.push(ring);
  }

  // Second Glass Verification Gate at x = +1.5 (generous air below top headline)
  const gate2Glass = new THREE.Mesh(
    new RoundedBoxGeometry(0.14, 2.28, 3.2, 4, 0.04),
    new THREE.MeshPhysicalMaterial({
      color: '#222A38',
      roughness: 0.14,
      metalness: 0.12,
      transparent: true,
      opacity: 0.42,
      clearcoat: 0.9,
    })
  );
  gate2Glass.position.set(1.5, -0.2, 0.08);
  act2Group.add(gate2Glass);

  const gate2Rim = new THREE.Mesh(
    new RoundedBoxGeometry(0.19, 0.085, 3.26, 3, 0.03),
    new THREE.MeshStandardMaterial({
      color: '#7A94B0',
      emissive: '#4F6782',
      emissiveIntensity: 0.6,
      roughness: 0.25,
      metalness: 0.8,
    })
  );
  gate2Rim.position.set(1.5, 0.96, 0.08);
  act2Group.add(gate2Rim);

  // ========== ACT III & IV: 5 EXPLODED 3D YOUTUBE STUDIO SLABS ==========
  const act3Group = new THREE.Group();
  act3Group.visible = false;
  scene.add(act3Group);

  const slabGroups: UploaderWorld['slabGroups'] = [];
  for (let i = 0; i < STUDIO_SLABS.length; i++) {
    const g = new THREE.Group();
    const baseZ = 3.1 - i * 1.55;
    g.position.set(0, 0.18, baseZ);

    const frameMat = new THREE.MeshPhysicalMaterial({
      color: '#1C222D',
      emissive: '#10151E',
      emissiveIntensity: 0.3,
      roughness: 0.26,
      metalness: 0.84,
      clearcoat: 0.6,
    });
    const slabBody = new THREE.Mesh(new RoundedBoxGeometry(3.45, 2.08, 0.14, 4, 0.07), frameMat);
    g.add(slabBody);

    const texIdle = makeStudioSlabTexture(STUDIO_SLABS[i], false);
    const texActive = makeStudioSlabTexture(STUDIO_SLABS[i], true);
    const faceMat = new THREE.MeshBasicMaterial({ map: texIdle });
    const facePlane = new THREE.Mesh(new THREE.PlaneGeometry(3.26, 1.96), faceMat);
    facePlane.position.z = 0.075;
    g.add(facePlane);

    // Back subtle etched metallic plate
    const backPlane = new THREE.Mesh(
      new THREE.PlaneGeometry(3.26, 1.96),
      new THREE.MeshStandardMaterial({ color: '#11151D', roughness: 0.4, metalness: 0.75 })
    );
    backPlane.rotation.y = Math.PI;
    backPlane.position.z = -0.075;
    g.add(backPlane);

    act3Group.add(g);
    slabGroups.push({ group: g, frameMat, faceMat, texIdle, texActive, baseZ });
  }

  // Luminous spline weaving through the top rail of all 5 slabs
  const studioSplineCurve = new THREE.CatmullRomCurve3([
    new THREE.Vector3(-2.3, 0.55, 4.1),
    new THREE.Vector3(-1.85, 1.05, 3.1),
    new THREE.Vector3(1.85, 1.15, 1.55),
    new THREE.Vector3(-1.85, 1.08, 0.0),
    new THREE.Vector3(1.85, 1.15, -1.55),
    new THREE.Vector3(0.0, 1.25, -3.1),
  ]);
  const studioSplineGeo = new THREE.TubeGeometry(studioSplineCurve, 200, 0.042, 12, false);
  const studioSplineMesh = new THREE.Mesh(
    studioSplineGeo,
    new THREE.MeshStandardMaterial({
      color: '#A5D6B8',
      emissive: '#5EA87D',
      emissiveIntensity: 0.95,
      roughness: 0.2,
      metalness: 0.4,
    })
  );
  act3Group.add(studioSplineMesh);

  // ========== ACT V: 12-NODE LOCAL BRUSHED ALUMINUM FLEET PLINTH ==========
  const act4Group = new THREE.Group();
  act4Group.visible = false;
  scene.add(act4Group);

  const plinth = new THREE.Mesh(
    new RoundedBoxGeometry(9.6, 0.36, 7.2, 4, 0.09),
    new THREE.MeshPhysicalMaterial({
      color: '#11151C',
      roughness: 0.36,
      metalness: 0.65,
      clearcoat: 0.3,
    })
  );
  plinth.position.set(0, -1.16, 0);
  act4Group.add(plinth);

  const fleetNodes: UploaderWorld['fleetNodes'] = [];
  const cols = 4;
  const rows = 3;
  for (let rIdx = 0; rIdx < rows; rIdx++) {
    for (let cIdx = 0; cIdx < cols; cIdx++) {
      const idx = rIdx * cols + cIdx;
      const homeX = (cIdx - (cols - 1) / 2) * 2.15;
      const homeZ = (rIdx - (rows - 1) / 2) * 2.05;
      const ng = new THREE.Group();
      ng.position.set(homeX, -0.58, homeZ);

      const chassis = new THREE.Mesh(
        new RoundedBoxGeometry(1.62, 0.68, 1.52, 4, 0.08),
        new THREE.MeshPhysicalMaterial({
          color: '#AEB6C2',
          roughness: 0.28,
          metalness: 0.88,
          clearcoat: 0.35,
        })
      );
      ng.add(chassis);

      // Recessed dark obsidian display insert on top
      const inset = new THREE.Mesh(
        new RoundedBoxGeometry(1.24, 0.06, 1.14, 3, 0.03),
        new THREE.MeshPhysicalMaterial({
          color: '#0D1016',
          roughness: 0.16,
          metalness: 0.4,
          clearcoat: 0.8,
        })
      );
      inset.position.y = 0.33;
      ng.add(inset);

      // Crisp emerald telemetry bar along the front lip
      const bezelMat = new THREE.MeshStandardMaterial({
        color: '#4F6782',
        emissive: '#4F6782',
        emissiveIntensity: 0.35,
        roughness: 0.2,
        metalness: 0.5,
      });
      const ledBar = new THREE.Mesh(new RoundedBoxGeometry(0.68, 0.055, 0.055, 2, 0.02), bezelMat);
      ledBar.position.set(0, 0.08, 0.76);
      ng.add(ledBar);

      act4Group.add(ng);
      fleetNodes.push({ group: ng, bezelMat, homeX, homeZ, idx });
    }
  }

  // ========== ACT VI: SCULPTED 3D ANVIL MONOLITH ==========
  const act5Group = new THREE.Group();
  act5Group.visible = false;
  scene.add(act5Group);

  const anvilMesh = new THREE.Mesh(
    makeAnvilGeometry(),
    new THREE.MeshPhysicalMaterial({
      color: '#19202B',
      roughness: 0.24,
      metalness: 0.9,
      clearcoat: 0.72,
      clearcoatRoughness: 0.16,
    })
  );
  act5Group.add(anvilMesh);

  const anvilRing = new THREE.Mesh(
    new THREE.TorusGeometry(2.05, 0.028, 18, 96),
    new THREE.MeshStandardMaterial({
      color: '#7A94B0',
      emissive: '#4F6782',
      emissiveIntensity: 0.65,
      roughness: 0.25,
      metalness: 0.8,
    })
  );
  act5Group.add(anvilRing);

  return {
    scene,
    camera,
    keyLight,
    rimLight,
    floorLight,
    floorDark,
    act1Group,
    botCubes,
    rigidBars,
    glassWall,
    glassWallFrame,
    shards,
    act2Group,
    bioCurve,
    bioTube,
    bioTubeGeo,
    stylusGroup,
    velocityRings,
    gate2Glass,
    gate2Rim,
    act3Group,
    slabGroups,
    studioSplineGeo,
    studioSplineMesh,
    act4Group,
    plinth,
    fleetNodes,
    act5Group,
    anvilMesh,
    anvilRing,
  };
}

interface DrawState {
  f: number;
  aspect: number;
}

function drawUploaderWorld(w: UploaderWorld, s: DrawState, r: THREE.WebGLRenderer) {
  const { f, aspect } = s;
  const isSquare = aspect < 1.25;
  const zoomComp = isSquare ? 1.32 : 1.0;

  w.camera.aspect = aspect;
  w.camera.fov = isSquare ? 34 : 30;
  w.camera.updateProjectionMatrix();

  // Seamless world ground flip as camera dives through glass wall at f=345..375
  const darkP = easeInOutCubic(invLerp(346, 376, f));
  const bgColor = new THREE.Color('#F3F2EE').lerp(new THREE.Color('#090B0F'), darkP);
  w.scene.background = bgColor;
  (w.scene.fog as THREE.Fog).color.copy(bgColor);
  w.floorLight.visible = darkP < 0.5;
  w.floorDark.visible = darkP >= 0.5;
  w.scene.environmentIntensity = lerp(0.75, 0.92, darkP);

  // Strict clean act boundaries (zero mesh overlap bleed across transitions!)
  w.act1Group.visible = f < 362;
  w.act2Group.visible = f >= 362 && f < 720;
  w.act3Group.visible = f >= 720 && f < 1200;
  w.act4Group.visible = f >= 1200 && f < 1560;
  w.act5Group.visible = f >= 1560;

  // ---------------- ACT I: MECHANICAL TRAP (0..360) ----------------
  if (w.act1Group.visible) {
    const diveP = easeInOutQuart(invLerp(315, 385, f));
    const tOrbit = invLerp(0, 315, f);
    const camYaw = lerp(-0.56, -0.18, easeInOutCubic(tOrbit));
    const camDist = logLerp(11.4 * zoomComp, 2.2, diveP);
    const camY = lerp(3.4, 0.4, diveP);
    const lookX = lerp(-0.3, 2.2, diveP);
    w.camera.position.set(
      lookX + Math.sin(camYaw) * camDist,
      camY,
      Math.cos(camYaw) * camDist
    );
    w.camera.lookAt(lookX, lerp(-0.15, 0.2, diveP), lerp(0.1, 0.2, diveP));

    // Rigid stepped bar progression (0..185)
    for (let i = 0; i < w.rigidBars.length; i++) {
      const segStart = 12 + i * 33;
      const segP = clamp((f - segStart) / 28);
      const bar = w.rigidBars[i];
      bar.visible = segP > 0.01;
      bar.scale.x = Math.max(0.01, segP);
      const a = bar.userData.a as THREE.Vector3;
      const b = bar.userData.b as THREE.Vector3;
      const curEnd = a.clone().lerp(b, segP);
      bar.position.copy(a.clone().add(curEnd).multiplyScalar(0.5));
    }

    // Impact at f = 185 against Verification Glass
    const impactP = easeOutExpo(invLerp(185, 290, f));
    const wallFrameMat = w.glassWallFrame.material as THREE.MeshStandardMaterial;
    if (f >= 185) {
      const alertCol = new THREE.Color('#4F6782').lerp(new THREE.Color('#C24A3E'), Math.min(1, impactP * 2.2));
      wallFrameMat.color.copy(alertCol);
      wallFrameMat.emissive.copy(alertCol);
      wallFrameMat.emissiveIntensity = lerp(0.35, 1.35, Math.min(1, impactP * 2));
    } else {
      wallFrameMat.color.set('#4F6782');
      wallFrameMat.emissive.set('#4F6782');
      wallFrameMat.emissiveIntensity = 0.35;
    }

    // Recoil shards fly off glass cleanly
    for (const sh of w.shards) {
      sh.mesh.visible = f >= 185 && f < 365;
      if (sh.mesh.visible) {
        const sp = easeOutExpo(invLerp(185, 310, f));
        sh.mesh.position.set(
          1.58 + sh.dir.x * sp * 1.55,
          -0.65 + sh.dir.y * sp * 1.45 - sp * sp * 0.45,
          1.0 + sh.dir.z * sp * 1.45
        );
        sh.mesh.rotation.set(sh.rot.x * sp * 2, sh.rot.y * sp * 2, sh.rot.z * sp * 2);
        sh.mesh.scale.setScalar(lerp(1.0, 0.35, invLerp(260, 360, f)));
      }
    }

    // Subtle idle breathing on bot cubes
    w.botCubes.forEach((c, idx) => {
      c.position.y = -0.75 + Math.sin(f * 0.035 + idx * 1.1) * 0.035;
    });
  }

  // ---------------- ACT II: BIOLOGICAL CURVE (348..760) ----------------
  if (w.act2Group.visible) {
    const curveP = minJerk(invLerp(368, 695, f));
    const totalIndices = w.bioTubeGeo.index ? w.bioTubeGeo.index.count : 0;
    w.bioTubeGeo.setDrawRange(0, Math.floor(totalIndices * curveP));

    // Position stylus cleanly at leading edge of biological trajectory
    const tipPt = w.bioCurve.getPoint(Math.max(0.002, curveP));
    const tipTan = w.bioCurve.getTangent(Math.max(0.002, curveP));
    w.stylusGroup.position.copy(tipPt);
    w.stylusGroup.rotation.z = -0.32 + tipTan.y * 0.35;
    w.stylusGroup.rotation.x = 0.24 - tipTan.z * 0.25;

    // Velocity rings reveal smoothly as stylus passes
    for (const ring of w.velocityRings) {
      const u = ring.userData.u as number;
      const rp = easeOutExpo(invLerp(u - 0.04, u + 0.05, curveP));
      ring.visible = rp > 0.01;
      ring.scale.setScalar(lerp(0.35, 1.0, rp));
      (ring.material as THREE.MeshStandardMaterial).opacity = lerp(0, 0.52, rp);
    }

    // Second glass gate turns calm studio emerald when biological spline passes through (~curveP = 0.68)
    const passP = easeOutExpo(invLerp(0.64, 0.78, curveP));
    const g2Mat = w.gate2Rim.material as THREE.MeshStandardMaterial;
    const passCol = new THREE.Color('#7A94B0').lerp(new THREE.Color('#8FC1A3'), passP);
    g2Mat.color.copy(passCol);
    g2Mat.emissive.copy(passCol);
    g2Mat.emissiveIntensity = lerp(0.55, 1.25, passP);

    if (f >= 360 && f < 720) {
      const t2 = invLerp(360, 720, f);
      const exitP = easeInOutCubic(invLerp(670, 720, f));
      const lookX = lerp(-2.6, 2.35, easeInOutCubic(t2));
      const camX = lookX + lerp(-1.8, 1.2, easeInOutCubic(t2));
      const camY = lerp(1.55, 1.15, t2) + Math.sin(t2 * Math.PI) * 0.35;
      const camZ = logLerp(7.4 * zoomComp, 5.6 * zoomComp, exitP);
      w.camera.position.set(camX, camY, camZ);
      w.camera.lookAt(lookX + 0.2, 0.15, 0.05);
    }
  }

  // ---------------- ACT III & IV: 5 EXPLODED YOUTUBE STUDIO SLABS (700..1250) ----------------
  if (w.act3Group.visible) {
    const enterP = easeOutQuint(invLerp(705, 780, f));
    const exitP = easeInOutQuart(invLerp(1170, 1245, f));

    // Spline threads all 5 slabs smoothly from f=750..1130
    const spP = easeInOutCubic(invLerp(750, 1135, f));
    const idxCount = w.studioSplineGeo.index ? w.studioSplineGeo.index.count : 0;
    w.studioSplineGeo.setDrawRange(0, Math.floor(idxCount * spP));

    w.slabGroups.forEach((sl, i) => {
      const activeAt = 785 + i * 74;
      const isAct = f >= activeAt;
      const actP = easeOutExpo(invLerp(activeAt, activeAt + 34, f));
      sl.faceMat.map = isAct ? sl.texActive : sl.texIdle;
      sl.faceMat.needsUpdate = true;

      const fCol = new THREE.Color('#1C222D').lerp(new THREE.Color('#2B4639'), actP);
      const eCol = new THREE.Color('#10151E').lerp(new THREE.Color('#6BB38A'), actP);
      sl.frameMat.color.copy(fCol);
      sl.frameMat.emissive.copy(eCol);
      sl.frameMat.emissiveIntensity = lerp(0.25, 0.65, actP);

      // Smooth arrival & vertical float + dramatic 3D lateral fan-out so all 5 slabs read in depth
      const zSpread = lerp(0.35, 1.0, enterP) * lerp(1.0, 0.12, exitP);
      const xFan = (i - 2) * 0.46 * enterP * (1 - exitP);
      const yLift = -0.16 + actP * 0.16 + Math.sin(f * 0.025 + i * 0.9) * 0.028;
      sl.group.position.set(xFan, lerp(yLift, -0.5, exitP), sl.baseZ * zSpread);
      sl.group.rotation.x = lerp(0, -Math.PI * 0.42, exitP);
      const sc = lerp(0.82, 0.96, enterP) * lerp(1.0, 0.46, exitP);
      sl.group.scale.setScalar(sc);
    });

    if (f >= 720 && f < 1200) {
      const t3 = invLerp(720, 1200, f);
      const yawDeg = lerp(-40, 28, easeInOutCubic(t3));
      const pitchDeg = lerp(17, 11, easeInOutCubic(t3)) + exitP * 24;
      const dist = logLerp(9.1 * zoomComp, 8.0 * zoomComp, invLerp(720, 1140, f));
      const yaw = (yawDeg * Math.PI) / 180;
      const pitch = (pitchDeg * Math.PI) / 180;
      const targetZ = lerp(1.9, -2.0, easeInOutCubic(t3));
      w.camera.position.set(
        Math.sin(yaw) * Math.cos(pitch) * dist,
        0.15 + Math.sin(pitch) * dist,
        targetZ + Math.cos(yaw) * Math.cos(pitch) * dist
      );
      w.camera.lookAt(0, -0.05, targetZ);
    }
  }

  // ---------------- ACT V: 12-NODE LOCAL ALUMINUM FLEET PLINTH (1190..1610) ----------------
  if (w.act4Group.visible) {
    const arriveP = easeOutExpo(invLerp(1195, 1280, f));
    const convergeP = easeInOutQuart(invLerp(1515, 1595, f));

    w.plinth.scale.set(lerp(0.65, 1, arriveP) * lerp(1, 0.25, convergeP), 1, lerp(0.65, 1, arriveP) * lerp(1, 0.25, convergeP));
    w.plinth.position.y = lerp(-1.8, -1.16, arriveP) - convergeP * 1.4;

    w.fleetNodes.forEach((node) => {
      const stagger = node.idx * 5;
      const np = easeOutQuint(invLerp(1205 + stagger, 1275 + stagger, f));
      const waveAt = 1310 + node.idx * 14;
      const waveP = easeOutExpo(invLerp(waveAt, waveAt + 40, f));

      const x = lerp(node.homeX, 0, convergeP);
      const z = lerp(node.homeZ, 0, convergeP);
      const y = lerp(-1.55, -0.58, np) + Math.sin(f * 0.032 + node.idx * 0.55) * 0.032 + convergeP * 0.72;
      node.group.position.set(x, y, z);
      node.group.scale.setScalar(lerp(0.2, 1.0, np) * lerp(1.0, 0.05, convergeP));

      const ledCol = new THREE.Color('#4F6782').lerp(new THREE.Color('#8FC1A3'), waveP);
      node.bezelMat.color.copy(ledCol);
      node.bezelMat.emissive.copy(ledCol);
      node.bezelMat.emissiveIntensity = lerp(0.35, 1.65, waveP);
    });

    if (f >= 1200 && f < 1560) {
      const t4 = invLerp(1200, 1560, f);
      const yawDeg = lerp(26, -14, easeInOutCubic(t4));
      const pitchDeg = lerp(38, 28, easeInOutCubic(t4));
      const dist = logLerp(14.5 * zoomComp, 12.8 * zoomComp, easeInOutCubic(t4));
      const yaw = (yawDeg * Math.PI) / 180;
      const pitch = (pitchDeg * Math.PI) / 180;
      w.camera.position.set(
        Math.sin(yaw) * Math.cos(pitch) * dist,
        Math.sin(pitch) * dist - 0.15,
        Math.cos(yaw) * Math.cos(pitch) * dist
      );
      w.camera.lookAt(0, -0.55, 0);
    }
  }

  // ---------------- ACT VI: SCULPTED 3D ANVIL LOCKUP (1560..1800) ----------------
  if (w.act5Group.visible) {
    const p5 = easeOutExpo(invLerp(1560, 1655, f));
    const idleT = Math.max(0, f - 1560) / 60;
    const sc = lerp(0.28, isSquare ? 0.88 : 0.72, p5);
    const anvilY = isSquare ? 0.94 : 0.84;
    w.anvilMesh.scale.setScalar(sc);
    w.anvilMesh.position.set(0, lerp(0.1, anvilY, p5) + Math.sin(idleT * 1.4) * 0.035, 0);
    w.anvilMesh.rotation.y = lerp(-1.15, 0.22, p5) + idleT * 0.22;
    w.anvilMesh.rotation.x = lerp(0.35, 0.12, p5);

    w.anvilRing.scale.setScalar(lerp(0.35, isSquare ? 0.84 : 0.68, p5));
    w.anvilRing.position.set(0, anvilY, -0.3);
    w.anvilRing.rotation.y = -idleT * 0.18;
    w.anvilRing.rotation.x = 0.26 + Math.sin(idleT * 0.9) * 0.06;

    if (f >= 1560) {
      const t5 = invLerp(1560, 1800, f);
      const dist = logLerp((isSquare ? 8.3 : 8.8) * zoomComp, (isSquare ? 7.6 : 8.2) * zoomComp, t5);
      w.camera.position.set(lerp(-0.4, 0.25, t5), 0.3, dist);
      w.camera.lookAt(0, 0.16, 0);
    }
  }

  r.render(w.scene, w.camera);
}

// Restrained top-safe architectural caption (no card plates, no eyebrows, sentence case)
function BeatHeadline({
  text,
  sub,
  start,
  end,
  dark,
  isSquare,
}: {
  text: string;
  sub?: string;
  start: number;
  end: number;
  dark: boolean;
  isSquare: boolean;
}) {
  const f = useCurrentFrame();
  if (f < start || f > end + 20) return null;
  const pIn = easeOutExpo(invLerp(start, start + 26, f));
  const pOut = easeInOutCubic(invLerp(end - 18, end, f));
  const y = lerp(34, 0, pIn) - pOut * 28;
  const opacity = pIn * (1 - pOut);

  return (
    <div
      style={{
        position: 'absolute',
        top: isSquare ? 88 : 68,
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
          fontSize: isSquare ? 64 : 74,
          letterSpacing: '-0.028em',
          lineHeight: 1.06,
          color: dark ? '#F4F5F7' : '#111317',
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
            fontSize: isSquare ? 24 : 26,
            letterSpacing: '0.02em',
            color: dark ? '#9BA1AE' : '#525866',
            fontVariantNumeric: 'tabular-nums',
          }}
        >
          {sub}
        </div>
      ) : null}
    </div>
  );
}

export const Uploader3DLaunchCore: React.FC = () => {
  const f = useCurrentFrame();
  const { width, height } = useVideoConfig();
  const aspect = width / height;
  const isSquare = aspect < 1.25;

  const lockupP = easeOutExpo(invLerp(1595, 1655, f));

  return (
    <AbsoluteFill style={{ backgroundColor: f < 362 ? '#F3F2EE' : '#090B0F' }}>
      {/* Pure untouched studio-mastered minimal techno synced to bar 1 downbeat at 6.0s Turn (Rule 51: zero SFX over music) */}
      <Music
        src="music/minimal_techno_02_128.mp3"
        startFrom={24.5}
        volume={0.86}
        fadeIn={16}
        fadeOut={60}
      />

      {/* Real 60fps Three.js PBR WebGL Stage */}
      <GLView
        id={`uploader-3d-loom-${width}x${height}`}
        build={buildUploaderWorld}
        draw={drawUploaderWorld}
        state={{ f, aspect }}
        width={width}
        height={height}
        ss={1.25}
      />

      {/* Beat Headlines (1 line at a time, 8%+ safe margins, GPU translate3d) */}
      <BeatHeadline
        text="Scripts move in straight lines"
        sub="Exposed debug ports get flagged"
        start={14}
        end={336}
        dark={false}
        isSquare={isSquare}
      />
      <BeatHeadline
        text="Humans don't"
        sub="Zero-CDP biological motor curves"
        start={384}
        end={696}
        dark={true}
        isSquare={isSquare}
      />
      <BeatHeadline
        text="Real YouTube Studio"
        sub="Upload · Details · Monetization"
        start={742}
        end={984}
        dark={true}
        isSquare={isSquare}
      />
      <BeatHeadline
        text="Every step verified"
        sub="End screens · Private scheduled drafts"
        start={996}
        end={1182}
        dark={true}
        isSquare={isSquare}
      />
      <BeatHeadline
        text="One local machine"
        sub="12 channels · Windows 11 & macOS · $0 free edition"
        start={1224}
        end={1534}
        dark={true}
        isSquare={isSquare}
      />

      {/* Architectural End Lockup seated cleanly below the sculpted 3D Anvil */}
      {f >= 1585 ? (
        <div
          style={{
            position: 'absolute',
            left: '8%',
            right: '8%',
            bottom: isSquare ? 118 : 96,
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
            Uploader VA
          </div>
          <div
            style={{
              marginTop: 14,
              fontFamily: fonts.inter,
              fontWeight: 400,
              fontSize: isSquare ? 28 : 30,
              letterSpacing: '-0.01em',
              color: '#9BA1AE',
            }}
          >
            Zero-CDP · Local · Free forever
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
