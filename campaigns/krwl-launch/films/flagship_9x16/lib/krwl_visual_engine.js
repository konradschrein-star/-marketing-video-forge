/**
 * krwl_visual_engine.js
 * Deterministic HiDPI Canvas 2D Engine for the krwl Flagship Launch Film (32.00s).
 *
 * STRICT ARCHITECTURAL SWISS MONOGRAPH PALETTE:
 *   Gallery White / Surface: #FCFCFC, #FFFFFF, #F4F4F5, #E4E4E7, #D4D4D8
 *   Carbon Ink / Greys:      #0A0A0B, #2C2C2F, #6C6C72, #9B9BA1
 *   Slate-Blue Accent ONLY:  #22303F, #4F6782, #7A94B0, #A3B6CB, #C3D0DE, #EEF2F6
 *   ZERO red, ZERO yellow, ZERO green, ZERO neon.
 *
 * 100% deterministic: zero Math.random(), zero Date.now(), zero rAF loops.
 */

export function clamp(v, lo, hi) {
  return v < lo ? lo : v > hi ? hi : v;
}

export function clamp01(v) {
  return v < 0 ? 0 : v > 1 ? 1 : v;
}

export function lerp(a, b, t) {
  return a + (b - a) * t;
}

export function easeOutCubic(t) {
  const u = clamp01(t);
  return 1 - Math.pow(1 - u, 3);
}

export function easeInOutCubic(t) {
  const u = clamp01(t);
  return u < 0.5 ? 4 * u * u * u : 1 - Math.pow(-2 * u + 2, 3) / 2;
}

export function easeOutBack(t, overshoot = 1.25) {
  const u = clamp01(t);
  const c3 = overshoot + 1;
  return 1 + c3 * Math.pow(u - 1, 3) + overshoot * Math.pow(u - 1, 2);
}

function mulberry32(seed) {
  let a = (seed | 0) >>> 0;
  return function next() {
    a = (a + 0x6d2b79f5) | 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

/**
 * Prepare a crisp 2x HiDPI 2D canvas sized to exact logical CSS pixels.
 */
export function setupHiDPICanvas(canvas, cssW, cssH, dpr = 2) {
  canvas.width = Math.round(cssW * dpr);
  canvas.height = Math.round(cssH * dpr);
  const ctx = canvas.getContext("2d");
  ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
  return { ctx, w: cssW, h: cssH, dpr };
}

function drawRoundedRect(ctx, x, y, w, h, r) {
  const rr = Math.min(r, w * 0.5, h * 0.5);
  ctx.beginPath();
  ctx.moveTo(x + rr, y);
  ctx.lineTo(x + w - rr, y);
  ctx.quadraticCurveTo(x + w, y, x + w, y + rr);
  ctx.lineTo(x + w, y + h - rr);
  ctx.quadraticCurveTo(x + w, y + h, x + w - rr, y + h);
  ctx.lineTo(x + rr, y + h);
  ctx.quadraticCurveTo(x, y + h, x, y + h - rr);
  ctx.lineTo(x, y + rr);
  ctx.quadraticCurveTo(x, y, x + rr, y);
  ctx.closePath();
}

function drawGalleryGrid(ctx, w, h, step = 48, alpha = 0.42) {
  ctx.save();
  ctx.strokeStyle = `rgba(212, 212, 216, ${alpha})`;
  ctx.lineWidth = 1;
  ctx.beginPath();
  for (let x = step; x < w; x += step) {
    ctx.moveTo(x + 0.5, 0);
    ctx.lineTo(x + 0.5, h);
  }
  for (let y = step; y < h; y += step) {
    ctx.moveTo(0, y + 0.5);
    ctx.lineTo(w, y + 0.5);
  }
  ctx.stroke();
  ctx.restore();
}

/* ============================================================================
 * ACT 1 (0.00s - 4.80s): LIVE BERLIN OPENSTREETMAP VECTOR SPIDER
 * Frame 0 opens ALREADY mid-action with active pins, spider links & 2 badges!
 * ============================================================================ */

function buildBerlinGraph() {
  const rng = mulberry32(20261204);

  // Normalized Berlin architectural map space [0..1, 0..1]
  // Hub at Berlin Mitte / Brandenburger Tor-Alexanderplatz axis (0.50, 0.46)
  const hub = { x: 0.50, y: 0.46 };

  // Spree river centerline polyline (west -> Tiergarten -> Mitte -> Kreuzberg -> east)
  const spree = [
    [0.00, 0.43],
    [0.12, 0.45],
    [0.24, 0.41],
    [0.34, 0.44],
    [0.43, 0.42],
    [0.51, 0.47],
    [0.60, 0.52],
    [0.72, 0.57],
    [0.85, 0.63],
    [1.00, 0.68],
  ];

  // Landwehr Canal subtle lower branch
  const canal = [
    [0.18, 0.48],
    [0.30, 0.56],
    [0.45, 0.62],
    [0.60, 0.64],
    [0.72, 0.57],
  ];

  // Major recognizable Berlin arterial roads
  const arteries = [
    // Straße des 17. Juni -> Unter den Linden -> Karl-Marx-Allee (East-West hero axis)
    [[0.02, 0.48], [0.22, 0.47], [0.36, 0.47], [0.50, 0.46], [0.68, 0.44], [0.98, 0.41]],
    // Friedrichstraße -> Mehringdamm (North-South spine)
    [[0.48, 0.04], [0.49, 0.28], [0.50, 0.46], [0.50, 0.68], [0.49, 0.96]],
    // Torstraße -> Invalidenstraße
    [[0.18, 0.34], [0.38, 0.35], [0.52, 0.34], [0.72, 0.36], [0.92, 0.34]],
    // Kurfürstendamm -> Tauentzien -> Potsdamer -> Leipziger
    [[0.04, 0.66], [0.22, 0.60], [0.38, 0.55], [0.50, 0.53], [0.66, 0.52]],
    // Prenzlauer Allee / Schönhauser Allee diagonal NE
    [[0.56, 0.44], [0.64, 0.28], [0.72, 0.14], [0.80, 0.02]],
    [[0.52, 0.34], [0.56, 0.18], [0.59, 0.02]],
    // Oranienstraße -> Skalitzer -> Warschauer
    [[0.46, 0.60], [0.60, 0.62], [0.74, 0.59], [0.88, 0.52]],
    // Hermannstraße / Sonnenallee SE
    [[0.62, 0.64], [0.70, 0.78], [0.78, 0.94]],
    // Bismarckstraße / Otto-Suhr-Allee NW
    [[0.05, 0.32], [0.22, 0.39], [0.36, 0.47]],
    // Ringbahn subtle outer architectural ellipse segments
    [[0.16, 0.24], [0.34, 0.16], [0.56, 0.14], [0.76, 0.20], [0.86, 0.38], [0.84, 0.62], [0.70, 0.76], [0.46, 0.79], [0.24, 0.72], [0.14, 0.52], [0.16, 0.24]],
  ];

  // Secondary architectural street blocks (short crisp street segments)
  const minorStreets = [];
  for (let i = 0; i < 68; i++) {
    const cx = 0.08 + rng() * 0.84;
    const cy = 0.08 + rng() * 0.82;
    const horiz = rng() > 0.45;
    const len = 0.05 + rng() * 0.11;
    const tilt = (rng() - 0.5) * 0.018;
    if (horiz) {
      minorStreets.push([
        [cx - len * 0.5, cy - tilt],
        [cx + len * 0.5, cy + tilt],
      ]);
    } else {
      minorStreets.push([
        [cx - tilt, cy - len * 0.5],
        [cx + tilt, cy + len * 0.5],
      ]);
    }
  }

  // Deterministic business pins clustered naturally across Berlin districts
  const anchors = [
    // Inner Mitte (already discovered at t=0.00s!)
    { x: 0.50, y: 0.46, label: "MITTE HUB", tier: 0 },
    { x: 0.44, y: 0.40, tier: 0 },
    { x: 0.56, y: 0.41, tier: 0 },
    { x: 0.46, y: 0.52, tier: 0 },
    { x: 0.55, y: 0.51, tier: 0 },
    { x: 0.40, y: 0.47, tier: 0 },
    { x: 0.60, y: 0.46, tier: 0 },
    { x: 0.51, y: 0.35, tier: 0 },
    { x: 0.43, y: 0.34, tier: 0 },
    { x: 0.58, y: 0.35, tier: 0 },
    { x: 0.37, y: 0.42, tier: 0 },
    { x: 0.63, y: 0.41, tier: 0 },
    { x: 0.49, y: 0.57, tier: 0 },
    { x: 0.38, y: 0.54, tier: 0 },
    { x: 0.61, y: 0.55, tier: 0 },
    { x: 0.53, y: 0.29, tier: 0 },
  ];

  // Expand to 72 total organic city pins radiating outward across Berlin
  const clusters = [
    { cx: 0.50, cy: 0.46, rx: 0.16, ry: 0.13, count: 14 }, // Mitte
    { cx: 0.64, cy: 0.28, rx: 0.14, ry: 0.11, count: 10 }, // Prenzlauer Berg
    { cx: 0.26, cy: 0.52, rx: 0.14, ry: 0.13, count: 10 }, // Charlottenburg
    { cx: 0.58, cy: 0.63, rx: 0.15, ry: 0.10, count: 10 }, // Kreuzberg
    { cx: 0.77, cy: 0.48, rx: 0.12, ry: 0.12, count: 6 },  // Friedrichshain
    { cx: 0.34, cy: 0.68, rx: 0.12, ry: 0.08, count: 6 },  // Schöneberg
  ];

  const nodes = anchors.map((a, idx) => {
    const dist = Math.hypot((a.x - hub.x) * 1.15, a.y - hub.y);
    return {
      id: idx,
      x: a.x,
      y: a.y,
      dist,
      // Negative discoverAt guarantees active mid-spider state right at Frame 0 (t=0.00s)!
      discoverAt: -1.35 + dist * 4.5,
      size: idx === 0 ? 7.5 : 4.2 + (idx % 3) * 0.9,
      isHero: idx === 0 || idx === 2 || idx === 10 || idx === 14,
    };
  });

  for (const cl of clusters) {
    for (let i = 0; i < cl.count; i++) {
      const ang = rng() * Math.PI * 2;
      const rad = 0.25 + Math.sqrt(rng()) * 0.75;
      const x = clamp(cl.cx + Math.cos(ang) * cl.rx * rad, 0.08, 0.92);
      const y = clamp(cl.cy + Math.sin(ang) * cl.ry * rad, 0.14, 0.76);
      const dist = Math.hypot((x - hub.x) * 1.15, y - hub.y);
      const discoverAt = Math.max(0.05, (dist - 0.12) * 8.2 + (rng() - 0.5) * 0.32);
      nodes.push({
        id: nodes.length,
        x,
        y,
        dist,
        discoverAt: Math.min(4.25, discoverAt),
        size: 3.4 + rng() * 2.2,
        isHero: rng() > 0.78,
      });
    }
  }

  // Sort by discoverAt so spanning-tree parent lookup always connects to an earlier inner node
  nodes.sort((a, b) => a.discoverAt - b.discoverAt);
  nodes.forEach((n, idx) => {
    n.id = idx;
  });

  // Build crisp spider spanning links (each node connects to nearest already-discovered node)
  const edges = [];
  for (let i = 1; i < nodes.length; i++) {
    const n = nodes[i];
    let bestJ = 0;
    let bestD = Infinity;
    for (let j = 0; j < i; j++) {
      const m = nodes[j];
      const d = Math.hypot(n.x - m.x, n.y - m.y);
      if (d < bestD && d > 0.015) {
        bestD = d;
        bestJ = j;
      }
    }
    edges.push({
      from: bestJ,
      to: i,
      startAt: Math.max(-1.2, n.discoverAt - 0.34),
      endAt: n.discoverAt,
    });
  }

  // Curated floating discovery pin callouts (strictly spaced so ZERO collisions on 16:9 or 9:16!)
  const callouts = [
    {
      x: 0.29,
      y: 0.35,
      vy: 0.25,
      title: "@berlin.dental",
      sub: "INSTAGRAM · MITTE",
      appearAt: -0.6, // Already visible at Frame 0!
      side: "left",
    },
    {
      x: 0.70,
      y: 0.33,
      vy: 0.38,
      title: "praxis-mitte.de",
      sub: "OSM · 4 SUBPAGES",
      appearAt: -0.35, // Already visible at Frame 0!
      side: "right",
    },
    {
      x: 0.72,
      y: 0.60,
      vy: 0.62,
      title: "hello@praxis.de",
      sub: "EMAIL · KREUZBERG",
      appearAt: 1.35,
      side: "right",
    },
    {
      x: 0.26,
      y: 0.61,
      vy: 0.74,
      title: "+49 30 555 0192",
      sub: "PHONE · CHARLOTTENBURG",
      appearAt: 2.55,
      side: "left",
    },
  ];

  return { hub, spree, canal, arteries, minorStreets, nodes, edges, callouts };
}

const BERLIN_GRAPH = buildBerlinGraph();

/**
 * Render Act 1: Crisp Gallery-White Berlin OSM Map + Active Spider Discovery.
 * @returns {{ discoveredCount: number }}
 */
export function renderAct1BerlinMap(ctx, w, h, t, opts = {}) {
  const isVertical = Boolean(opts.vertical);
  const g = BERLIN_GRAPH;

  ctx.clearRect(0, 0, w, h);
  ctx.fillStyle = "#FCFCFC";
  ctx.fillRect(0, 0, w, h);

  // Subtle architectural grid
  drawGalleryGrid(ctx, w, h, isVertical ? 54 : 60, 0.36);

  // Map viewport projection (leaves clean breathing room above bottom hook card)
  const padX = isVertical ? 36 : 70;
  const padTop = isVertical ? 190 : 96;
  const padBot = isVertical ? 430 : 210;
  const mapW = w - padX * 2;
  const mapH = h - padTop - padBot;

  const px = (nx) => padX + nx * mapW;
  const py = (ny) => padTop + ny * mapH;

  // 1. Subtle Tiergarten park contour
  ctx.save();
  ctx.beginPath();
  ctx.ellipse(px(0.37), py(0.47), mapW * 0.085, mapH * 0.068, -0.08, 0, Math.PI * 2);
  ctx.fillStyle = "#F4F4F5";
  ctx.fill();
  ctx.strokeStyle = "#E4E4E7";
  ctx.lineWidth = 1.2;
  ctx.stroke();
  ctx.restore();

  // 2. Spree River architectural ribbon + Landwehr Canal
  ctx.save();
  ctx.lineCap = "round";
  ctx.lineJoin = "round";
  ctx.beginPath();
  g.spree.forEach((pt, idx) => {
    if (idx === 0) ctx.moveTo(px(pt[0]), py(pt[1]));
    else ctx.lineTo(px(pt[0]), py(pt[1]));
  });
  ctx.strokeStyle = "#EEF2F6";
  ctx.lineWidth = isVertical ? 26 : 34;
  ctx.stroke();
  ctx.strokeStyle = "#C3D0DE";
  ctx.lineWidth = 1.5;
  ctx.stroke();

  ctx.beginPath();
  g.canal.forEach((pt, idx) => {
    if (idx === 0) ctx.moveTo(px(pt[0]), py(pt[1]));
    else ctx.lineTo(px(pt[0]), py(pt[1]));
  });
  ctx.strokeStyle = "#EEF2F6";
  ctx.lineWidth = isVertical ? 11 : 14;
  ctx.stroke();
  ctx.strokeStyle = "rgba(195, 208, 222, 0.72)";
  ctx.lineWidth = 1;
  ctx.stroke();
  ctx.restore();

  // 3. Minor city block grid streets
  ctx.save();
  ctx.strokeStyle = "rgba(212, 212, 216, 0.55)";
  ctx.lineWidth = 1.1;
  ctx.beginPath();
  for (const seg of g.minorStreets) {
    ctx.moveTo(px(seg[0][0]), py(seg[0][1]));
    ctx.lineTo(px(seg[1][0]), py(seg[1][1]));
  }
  ctx.stroke();

  // 4. Major Berlin arteries
  ctx.strokeStyle = "rgba(155, 155, 161, 0.42)";
  ctx.lineWidth = 2.0;
  for (const road of g.arteries) {
    ctx.beginPath();
    road.forEach((pt, idx) => {
      if (idx === 0) ctx.moveTo(px(pt[0]), py(pt[1]));
      else ctx.lineTo(px(pt[0]), py(pt[1]));
    });
    ctx.stroke();
  }
  ctx.restore();

  // 5. Whisper-clean architectural district labels
  const districts = [
    { name: "MITTE", x: 0.50, y: 0.42 },
    { name: "PRENZLAUER BERG", x: 0.65, y: 0.21 },
    { name: "CHARLOTTENBURG", x: 0.20, y: 0.49 },
    { name: "KREUZBERG", x: 0.57, y: 0.67 },
    { name: "FRIEDRICHSHAIN", x: 0.81, y: 0.47 },
  ];
  ctx.save();
  ctx.font = `600 ${isVertical ? 13 : 14}px 'Geist Mono', monospace`;
  ctx.fillStyle = "rgba(155, 155, 161, 0.78)";
  ctx.textAlign = "center";
  ctx.textBaseline = "middle";
  for (const d of districts) {
    ctx.fillText(d.name, px(d.x), py(d.y));
  }
  ctx.restore();

  // 6. Expanding Slate-Blue Radar Sweep Rings (already expanded 30% at t=0.00s!)
  const hubX = px(g.hub.x);
  const hubY = py(g.hub.y);
  const maxR = Math.hypot(mapW * 0.58, mapH * 0.58);
  const sweepProg = clamp01((t + 1.35) / 5.75);
  const rMain = maxR * (0.14 + easeOutCubic(sweepProg) * 0.86);

  ctx.save();
  // Subtle Slate Wash sonar disc
  const grad = ctx.createRadialGradient(hubX, hubY, rMain * 0.45, hubX, hubY, rMain);
  grad.addColorStop(0.0, "rgba(238, 242, 246, 0.0)");
  grad.addColorStop(0.75, "rgba(195, 208, 222, 0.14)");
  grad.addColorStop(0.98, "rgba(79, 103, 130, 0.22)");
  grad.addColorStop(1.0, "rgba(79, 103, 130, 0.0)");
  ctx.fillStyle = grad;
  ctx.beginPath();
  ctx.arc(hubX, hubY, rMain, 0, Math.PI * 2);
  ctx.fill();

  // Crisp radar outer boundary ring
  ctx.beginPath();
  ctx.arc(hubX, hubY, rMain, 0, Math.PI * 2);
  ctx.strokeStyle = "rgba(79, 103, 130, 0.42)";
  ctx.lineWidth = 1.75;
  ctx.setLineDash([6, 6]);
  ctx.stroke();
  ctx.setLineDash([]);

  // Secondary trailing pulse ring
  const pulsePhase = ((t * 0.52) % 1.0);
  const rPulse = maxR * (0.12 + pulsePhase * 0.76);
  ctx.beginPath();
  ctx.arc(hubX, hubY, rPulse, 0, Math.PI * 2);
  ctx.strokeStyle = `rgba(122, 148, 176, ${(1 - pulsePhase) * 0.34})`;
  ctx.lineWidth = 1.5;
  ctx.stroke();

  // Subtle coordinate crosshair through Mitte hub
  ctx.strokeStyle = "rgba(79, 103, 130, 0.20)";
  ctx.lineWidth = 1;
  ctx.beginPath();
  ctx.moveTo(hubX - 28, hubY);
  ctx.lineTo(hubX + 28, hubY);
  ctx.moveTo(hubX, hubY - 28);
  ctx.lineTo(hubX, hubY + 28);
  ctx.stroke();
  ctx.restore();

  // 7. Spider Edges linking discovered businesses
  ctx.save();
  for (const e of g.edges) {
    if (t < e.startAt) continue;
    const u = easeOutCubic(clamp01((t - e.startAt) / Math.max(0.08, e.endAt - e.startAt)));
    const a = g.nodes[e.from];
    const b = g.nodes[e.to];
    const x0 = px(a.x);
    const y0 = py(a.y);
    const x1 = px(b.x);
    const y1 = py(b.y);
    const cx = lerp(x0, x1, u);
    const cy = lerp(y0, y1, u);

    const age = Math.max(0, t - e.endAt);
    const fresh = clamp01(1 - age / 1.4);

    ctx.beginPath();
    ctx.moveTo(x0, y0);
    ctx.lineTo(cx, cy);
    ctx.strokeStyle = fresh > 0.25
      ? `rgba(79, 103, 130, ${(0.38 + fresh * 0.44).toFixed(3)})`
      : "rgba(122, 148, 176, 0.36)";
    ctx.lineWidth = fresh > 0.25 ? 2.1 : 1.45;
    ctx.stroke();

    // Moving spider pulse bead while traversing
    if (u > 0.05 && u < 0.98) {
      ctx.beginPath();
      ctx.arc(cx, cy, 3.6, 0, Math.PI * 2);
      ctx.fillStyle = "#22303F";
      ctx.fill();
    }
  }
  ctx.restore();

  // 8. Discovered Business Pins with Slate-Blue ripples
  let discoveredCount = 0;
  ctx.save();
  for (const n of g.nodes) {
    if (t < n.discoverAt) continue;
    discoveredCount++;
    const x = px(n.x);
    const y = py(n.y);
    const age = t - n.discoverAt;
    const pop = easeOutBack(clamp01(age / 0.28), 1.35);

    // Expanding discovery ripple ring
    if (age >= 0 && age < 1.15) {
      const rp = easeOutCubic(age / 1.15);
      ctx.beginPath();
      ctx.arc(x, y, n.size + rp * 22, 0, Math.PI * 2);
      ctx.strokeStyle = `rgba(79, 103, 130, ${((1 - rp) * 0.55).toFixed(3)})`;
      ctx.lineWidth = 1.8;
      ctx.stroke();
    }

    // Soft halo behind hero / central hub pins
    if (n.id === 0 || n.isHero) {
      ctx.beginPath();
      ctx.arc(x, y, (n.size + 7) * clamp01(pop), 0, Math.PI * 2);
      ctx.fillStyle = "rgba(195, 208, 222, 0.45)";
      ctx.fill();
    }

    // Outer white ring + crisp Slate-Blue/Obsidian pin core
    ctx.beginPath();
    ctx.arc(x, y, n.size * pop, 0, Math.PI * 2);
    ctx.fillStyle = n.id === 0 ? "#0A0A0B" : n.isHero ? "#22303F" : "#4F6782";
    ctx.fill();
    ctx.lineWidth = 2.0;
    ctx.strokeStyle = "#FFFFFF";
    ctx.stroke();
  }
  ctx.restore();

  // 9. Curated Porcelain Discovery Callout Chips (zero overlap on both 16:9 and 9:16!)
  for (const c of g.callouts) {
    if (t < c.appearAt) continue;
    const u = easeOutCubic(clamp01((t - c.appearAt) / 0.34));
    const anchorX = px(c.x);
    const anchorY = py(isVertical ? c.vy : c.y);

    // Pin dot on map
    ctx.save();
    ctx.globalAlpha = u;
    ctx.beginPath();
    ctx.arc(anchorX, anchorY, 6.5, 0, Math.PI * 2);
    ctx.fillStyle = "#22303F";
    ctx.fill();
    ctx.lineWidth = 2.5;
    ctx.strokeStyle = "#FFFFFF";
    ctx.stroke();

    const cardW = isVertical ? 286 : 276;
    const cardH = isVertical ? 68 : 68;
    let bx, by;
    if (isVertical) {
      bx = c.side === "left" ? 48 : w - cardW - 48;
      by = clamp(anchorY - cardH * 0.5 + (1 - u) * 10, padTop + 14, h - padBot - cardH - 14);
    } else {
      const offsetX = c.side === "left" ? -cardW - 26 : 26;
      bx = clamp(anchorX + offsetX, 34, w - cardW - 34);
      by = clamp(anchorY - cardH * 0.5 + (1 - u) * 10, padTop + 10, h - padBot - cardH - 12);
    }

    // Hairline leader stem connecting pin to chip
    const stemX = c.side === "left" ? bx + cardW : bx;
    const stemY = by + cardH * 0.5;
    ctx.beginPath();
    ctx.moveTo(anchorX, anchorY);
    ctx.lineTo(stemX, stemY);
    ctx.strokeStyle = "#7A94B0";
    ctx.lineWidth = 1.6;
    ctx.stroke();

    // Elevated white porcelain chip
    ctx.shadowColor = "rgba(34, 48, 63, 0.12)";
    ctx.shadowBlur = 22;
    ctx.shadowOffsetX = 0;
    ctx.shadowOffsetY = 8;
    drawRoundedRect(ctx, bx, by, cardW, cardH, 14);
    ctx.fillStyle = "rgba(255, 255, 255, 0.97)";
    ctx.fill();
    ctx.shadowColor = "transparent";
    ctx.lineWidth = 1.5;
    ctx.strokeStyle = "#C3D0DE";
    ctx.stroke();

    // Slate-Blue left accent indicator
    drawRoundedRect(ctx, bx + 12, by + 14, 4, cardH - 28, 2);
    ctx.fillStyle = "#4F6782";
    ctx.fill();

    // Crisp text inside chip
    ctx.font = `600 ${isVertical ? 18 : 19}px 'Geist Mono', monospace`;
    ctx.fillStyle = "#0A0A0B";
    ctx.textAlign = "left";
    ctx.textBaseline = "top";
    ctx.fillText(c.title, bx + 26, by + 13);

    ctx.font = `600 12px 'Geist Mono', monospace`;
    ctx.fillStyle = "#6C6C72";
    ctx.fillText(c.sub, bx + 26, by + 40);

    ctx.restore();
  }

  return { discoveredCount };
}

/* ============================================================================
 * ACT 2A (4.80s - 7.50s): LIFELESS FLAT-GREY API SCRAPER CREDIT DRAIN CHART
 * Strictly neutral flat grey (#D4D4D8 / #9B9BA1 / #6C6C72) — ZERO red/yellow!
 * ============================================================================ */

export function renderAct2CreditDrainChart(ctx, w, h, localT) {
  ctx.clearRect(0, 0, w, h);

  // Deplete credits from 1,240 -> 0 by localT = 1.48s (t = 6.28s) for crisp 1.2s 0-CREDITS sting
  const drainDur = 1.48;
  const drainProg = clamp01(localT / drainDur);
  const remainFrac = Math.pow(1 - drainProg, 1.45);
  const creditsLeft = localT >= drainDur ? 0 : Math.max(0, Math.round(1240 * remainFrac));
  const depleted = creditsLeft === 0;

  // Soft lifeless grey surface
  ctx.fillStyle = "#F4F4F5";
  drawRoundedRect(ctx, 0, 0, w, h, 16);
  ctx.fill();

  const padL = 28;
  const padR = 28;
  const padT = 26;
  const padB = 34;
  const plotW = w - padL - padR;
  const plotH = h - padT - padB;

  // Faint neutral grid lines
  ctx.save();
  ctx.strokeStyle = "#E4E4E7";
  ctx.lineWidth = 1;
  for (let i = 0; i <= 4; i++) {
    const gy = padT + (plotH * i) / 4;
    ctx.beginPath();
    ctx.moveTo(padL, gy + 0.5);
    ctx.lineTo(w - padR, gy + 0.5);
    ctx.stroke();
  }
  ctx.restore();

  // Draw burn-down stepped curve in flat lifeless grey (#9B9BA1 -> #6C6C72)
  const samples = 52;
  const totalChartT = 2.05;
  const drawSamples = Math.max(2, Math.round(clamp01(localT / totalChartT) * samples));

  ctx.save();
  ctx.beginPath();
  for (let i = 0; i <= drawSamples; i++) {
    const fracX = i / samples;
    const tAt = fracX * totalChartT;
    const p = clamp01(tAt / drainDur);
    const val = tAt >= drainDur ? 0 : Math.pow(1 - p, 1.45);
    // Deterministic mechanical API staircase drops
    const stepped = val > 0 ? Math.max(0, Math.round(val * 14) / 14) : 0;
    const x = padL + fracX * plotW;
    const y = padT + (1 - stepped) * plotH;
    if (i === 0) ctx.moveTo(x, y);
    else ctx.lineTo(x, y);
  }
  ctx.strokeStyle = "#6C6C72";
  ctx.lineWidth = 3;
  ctx.lineJoin = "round";
  ctx.stroke();

  // Fill muted flat grey under curve
  const lastFracX = drawSamples / samples;
  ctx.lineTo(padL + lastFracX * plotW, padT + plotH);
  ctx.lineTo(padL, padT + plotH);
  ctx.closePath();
  ctx.fillStyle = "rgba(155, 155, 161, 0.16)";
  ctx.fill();

  // Current cursor dot on burn-down curve
  const curT = lastFracX * totalChartT;
  const curP = clamp01(curT / drainDur);
  const curVal = curT >= drainDur ? 0 : Math.round(Math.pow(1 - curP, 1.45) * 14) / 14;
  const dotX = padL + lastFracX * plotW;
  const dotY = padT + (1 - curVal) * plotH;

  ctx.beginPath();
  ctx.arc(dotX, dotY, 6, 0, Math.PI * 2);
  ctx.fillStyle = depleted ? "#6C6C72" : "#9B9BA1";
  ctx.fill();
  ctx.lineWidth = 2.5;
  ctx.strokeStyle = "#FFFFFF";
  ctx.stroke();

  // Baseline label
  ctx.font = "600 13px 'Geist Mono', monospace";
  ctx.fillStyle = "#9B9BA1";
  ctx.textAlign = "left";
  ctx.textBaseline = "bottom";
  ctx.fillText("API CREDIT QUOTA BURN", padL, h - 8);
  ctx.textAlign = "right";
  ctx.fillText(depleted ? "LIMIT HIT (HTTP 402)" : "DRAINING...", w - padR, h - 8);
  ctx.restore();

  return { creditsLeft, remainFrac, depleted };
}

/* ============================================================================
 * ACT 2B (7.50s - 10.20s): SINGLE-COMMAND KRWL TERMINAL TYPING STATE
 * ============================================================================ */

const KRWL_CMD = 'krwl run --query dentist --in "Berlin" --out leads.csv';

export function computeAct2TerminalState(localT) {
  // Already 40% typed at localT=0, completes cleanly at 0.78s (t = 8.28s)
  const typeU = clamp01((localT + 0.44) / 1.22);
  const chars = Math.min(KRWL_CMD.length, Math.max(20, Math.round(typeU * KRWL_CMD.length)));
  const typedCmd = KRWL_CMD.slice(0, chars);
  const caretOn = Math.floor(localT * 3.6) % 2 === 0;
  return {
    typedCmd,
    caretOn,
    showLine1: localT >= 0.88,
    showLine2: localT >= 1.14,
    showLine3: localT >= 1.38,
  };
}

/* ============================================================================
 * ACT 3 (10.20s - 17.60s): LIVE SUBPAGE FAN-OUT & CONTACT EXTRACTION FLOW
 * ============================================================================ */

const EXTRACTION_SITES = [
  {
    domain: "berlin-dental.de",
    instagram: "@berlin.dental",
    email: "hello@praxis.de",
    phone: "+49 30 555 0192",
  },
  {
    domain: "mittezahn.de",
    instagram: "@mitte.zahn",
    email: "info@mittezahn.de",
    phone: "+49 30 555 0148",
  },
  {
    domain: "spree-dent.de",
    instagram: "@spree.praxis",
    email: "kontakt@spree-dent.de",
    phone: "+49 30 555 0174",
  },
  {
    domain: "charlotte-dent.de",
    instagram: "@charlotte.dent",
    email: "hi@charlotte.de",
    phone: "+49 30 555 0119",
  },
];

const SUBPAGES = [
  { path: "/", tag: "HOMEPAGE" },
  { path: "/contact", tag: "CONTACT" },
  { path: "/about", tag: "ABOUT" },
  { path: "/impressum", tag: "IMPRESSUM" },
];

function drawCubicPartial(ctx, p0, p1, p2, p3, maxU, steps = 32) {
  const n = Math.max(2, Math.round(steps * clamp01(maxU)));
  ctx.beginPath();
  for (let i = 0; i <= n; i++) {
    const u = (i / steps);
    if (u > maxU) break;
    const inv = 1 - u;
    const x =
      inv * inv * inv * p0.x +
      3 * inv * inv * u * p1.x +
      3 * inv * u * u * p2.x +
      u * u * u * p3.x;
    const y =
      inv * inv * inv * p0.y +
      3 * inv * inv * u * p1.y +
      3 * inv * u * u * p2.y +
      u * u * u * p3.y;
    if (i === 0) ctx.moveTo(x, y);
    else ctx.lineTo(x, y);
  }
  ctx.stroke();
}

function evalCubic(p0, p1, p2, p3, u) {
  const t = clamp01(u);
  const inv = 1 - t;
  return {
    x:
      inv * inv * inv * p0.x +
      3 * inv * inv * t * p1.x +
      3 * inv * t * t * p2.x +
      t * t * t * p3.x,
    y:
      inv * inv * inv * p0.y +
      3 * inv * inv * t * p1.y +
      3 * inv * t * t * p2.y +
      t * t * t * p3.y,
  };
}

function drawMiniGlyph(ctx, type, cx, cy) {
  ctx.save();
  ctx.strokeStyle = "#4F6782";
  ctx.fillStyle = "#4F6782";
  ctx.lineWidth = 1.8;
  ctx.lineCap = "round";
  ctx.lineJoin = "round";

  if (type === "instagram") {
    drawRoundedRect(ctx, cx - 8, cy - 8, 16, 16, 4.5);
    ctx.stroke();
    ctx.beginPath();
    ctx.arc(cx, cy, 3.8, 0, Math.PI * 2);
    ctx.stroke();
    ctx.beginPath();
    ctx.arc(cx + 4.4, cy - 4.4, 1.2, 0, Math.PI * 2);
    ctx.fill();
  } else if (type === "email") {
    drawRoundedRect(ctx, cx - 9, cy - 6.5, 18, 13, 2.5);
    ctx.stroke();
    ctx.beginPath();
    ctx.moveTo(cx - 8, cy - 5);
    ctx.lineTo(cx, cy + 1);
    ctx.lineTo(cx + 8, cy - 5);
    ctx.stroke();
  } else if (type === "phone") {
    // Clean minimalist handset / signal contour
    ctx.beginPath();
    ctx.arc(cx, cy, 8, Math.PI * 0.15, Math.PI * 0.85, false);
    ctx.stroke();
    drawRoundedRect(ctx, cx - 5.5, cy - 8, 11, 16, 3);
    ctx.stroke();
    ctx.beginPath();
    ctx.arc(cx, cy + 4.5, 1.2, 0, Math.PI * 2);
    ctx.fill();
  }
  ctx.restore();
}

/**
 * Render Act 3: Site -> Subpage Fan-Out (/, /contact, /about, /impressum) -> Extracted Badges.
 * Adapts cleanly between horizontal 16:9 (`w=860, h=740`) and wide-stacked 9:16 (`w=968, h=600`).
 */
export function renderAct3ExtractionFlow(ctx, w, h, localT, opts = {}) {
  const isCompact = Boolean(opts.compact);
  ctx.clearRect(0, 0, w, h);
  ctx.fillStyle = "#FFFFFF";
  ctx.fillRect(0, 0, w, h);

  drawGalleryGrid(ctx, w, h, 44, 0.30);

  // Cycle hero site smoothly as rows stack into SQLite/CSV table:
  // 0.00 - 3.55s -> Site 0 (berlin-dental.de) — hero deep read (fully popped at t=13.5s)!
  // 3.55 - 4.75s -> Site 1 (mittezahn.de)
  // 4.75 - 5.75s -> Site 2 (spree-dent.de)
  // 5.75 - 7.40s -> Site 3 (charlotte-dent.de) — fully extracted well before 16.8s!
  let siteIdx = 0;
  let cycleT = localT;
  if (localT >= 5.75) {
    siteIdx = 3;
    cycleT = (localT - 5.75) * 2.6 + 0.65;
  } else if (localT >= 4.75) {
    siteIdx = 2;
    cycleT = (localT - 4.75) * 2.5 + 0.65;
  } else if (localT >= 3.55) {
    siteIdx = 1;
    cycleT = (localT - 3.55) * 2.5 + 0.65;
  }
  const site = EXTRACTION_SITES[siteIdx];

  // Column geometry (3 clean horizontal tiers: Root Domain -> 4 Subpages -> 3 Structured Badges)
  const padX = isCompact ? 26 : 30;
  const col1W = isCompact ? 228 : 218;
  const col2W = isCompact ? 182 : 178;
  const col3W = isCompact ? 316 : 304;

  const col1X = padX;
  const col3X = w - padX - col3W;
  const col2X = Math.round((col1X + col1W + col3X - col2W) * 0.5);

  const centerY = h * 0.50;
  const rootH = 92;
  const rootRect = { x: col1X, y: centerY - rootH * 0.5, w: col1W, h: rootH };

  // 4 Subpage nodes spaced cleanly vertically
  const subH = isCompact ? 76 : 84;
  const subGap = isCompact ? 24 : 34;
  const totalSubH = subH * 4 + subGap * 3;
  const subTop = centerY - totalSubH * 0.5;
  const subRects = SUBPAGES.map((sp, i) => ({
    ...sp,
    x: col2X,
    y: subTop + i * (subH + subGap),
    w: col2W,
    h: subH,
  }));

  // 3 Structured Extraction Badge nodes spaced cleanly vertically
  const badgeSpecs = [
    { type: "instagram", label: "INSTAGRAM", value: site.instagram, fromSubs: [0, 2] },
    { type: "email", label: "EMAIL", value: site.email, fromSubs: [1, 3] },
    { type: "phone", label: "PHONE", value: site.phone, fromSubs: [1, 3] },
  ];
  const badgeH = isCompact ? 96 : 112;
  const badgeGap = isCompact ? 34 : 44;
  const totalBadgeH = badgeH * 3 + badgeGap * 2;
  const badgeTop = centerY - totalBadgeH * 0.5;
  const badgeRects = badgeSpecs.map((bs, i) => ({
    ...bs,
    x: col3X,
    y: badgeTop + i * (badgeH + badgeGap),
    w: col3W,
    h: badgeH,
  }));

  // Timing phases inside cycleT (start already slightly mid-flow at localT=0 so zero empty frame!)
  const fanProgress = clamp01((cycleT + 0.35) / 1.25);
  const extractProgress = clamp01((cycleT - 0.85) / 1.30);

  // 1. Draw Root -> Subpages curved Bezier connectors + gliding telemetry pulses
  ctx.save();
  subRects.forEach((sr, i) => {
    const startU = clamp01((fanProgress - i * 0.11) / 0.65);
    const p0 = { x: rootRect.x + rootRect.w, y: rootRect.y + rootRect.h * 0.5 };
    const p3 = { x: sr.x, y: sr.y + sr.h * 0.5 };
    const midX = (p0.x + p3.x) * 0.5;
    const p1 = { x: midX, y: p0.y };
    const p2 = { x: midX, y: p3.y };

    // Base faint track
    ctx.strokeStyle = "#E4E4E7";
    ctx.lineWidth = 2.0;
    drawCubicPartial(ctx, p0, p1, p2, p3, 1.0);

    // Active Slate-Blue crawl trace
    if (startU > 0) {
      ctx.strokeStyle = "#4F6782";
      ctx.lineWidth = 2.4;
      drawCubicPartial(ctx, p0, p1, p2, p3, easeOutCubic(startU));

      // Moving pulse bead along arc
      const beadU = ((localT * 0.72 + i * 0.23) % 1.0);
      if (startU > 0.85) {
        const pt = evalCubic(p0, p1, p2, p3, beadU);
        ctx.beginPath();
        ctx.arc(pt.x, pt.y, 4.2, 0, Math.PI * 2);
        ctx.fillStyle = "#22303F";
        ctx.fill();
      }
    }
  });

  // 2. Draw Subpages -> Extracted Badges curved connectors
  badgeRects.forEach((br, bi) => {
    const bU = clamp01((extractProgress - bi * 0.14) / 0.65);
    for (const si of br.fromSubs) {
      const sr = subRects[si];
      const p0 = { x: sr.x + sr.w, y: sr.y + sr.h * 0.5 };
      const p3 = { x: br.x, y: br.y + br.h * 0.5 };
      const midX = (p0.x + p3.x) * 0.5;
      const p1 = { x: midX, y: p0.y };
      const p2 = { x: midX, y: p3.y };

      ctx.strokeStyle = "#ECECEE";
      ctx.lineWidth = 1.8;
      drawCubicPartial(ctx, p0, p1, p2, p3, 1.0);

      if (bU > 0) {
        ctx.strokeStyle = "#7A94B0";
        ctx.lineWidth = 2.2;
        drawCubicPartial(ctx, p0, p1, p2, p3, easeOutCubic(bU));

        if (bU > 0.85) {
          const beadU = ((localT * 0.65 + bi * 0.31 + si * 0.14) % 1.0);
          const pt = evalCubic(p0, p1, p2, p3, beadU);
          ctx.beginPath();
          ctx.arc(pt.x, pt.y, 3.8, 0, Math.PI * 2);
          ctx.fillStyle = "#4F6782";
          ctx.fill();
        }
      }
    }
  });
  ctx.restore();

  // 3. Draw Root Domain Card
  ctx.save();
  ctx.shadowColor = "rgba(34, 48, 63, 0.11)";
  ctx.shadowBlur = 24;
  ctx.shadowOffsetY = 8;
  drawRoundedRect(ctx, rootRect.x, rootRect.y, rootRect.w, rootRect.h, 16);
  ctx.fillStyle = "#22303F";
  ctx.fill();
  ctx.shadowColor = "transparent";

  ctx.font = "600 12px 'Geist Mono', monospace";
  ctx.fillStyle = "#A3B6CB";
  ctx.textAlign = "left";
  ctx.textBaseline = "top";
  ctx.fillText("TARGET SITE", rootRect.x + 18, rootRect.y + 18);

  ctx.font = `600 ${isCompact ? 17 : 18}px 'Geist Mono', monospace`;
  ctx.fillStyle = "#FFFFFF";
  ctx.fillText(site.domain, rootRect.x + 18, rootRect.y + 44);
  ctx.restore();

  // 4. Draw 4 Subpage Endpoint Cards
  subRects.forEach((sr, i) => {
    const activeU = clamp01((fanProgress - i * 0.11 - 0.35) / 0.35);
    const active = activeU > 0.45;
    ctx.save();
    drawRoundedRect(ctx, sr.x, sr.y, sr.w, sr.h, 14);
    ctx.fillStyle = active ? "#EEF2F6" : "#FCFCFC";
    ctx.fill();
    ctx.lineWidth = active ? 1.8 : 1.3;
    ctx.strokeStyle = active ? "#4F6782" : "#D4D4D8";
    ctx.stroke();

    // Status dot
    ctx.beginPath();
    ctx.arc(sr.x + sr.w - 18, sr.y + 20, 4.5, 0, Math.PI * 2);
    ctx.fillStyle = active ? "#4F6782" : "#D4D4D8";
    ctx.fill();

    ctx.font = "600 11px 'Geist Mono', monospace";
    ctx.fillStyle = active ? "#4F6782" : "#9B9BA1";
    ctx.textAlign = "left";
    ctx.textBaseline = "top";
    ctx.fillText(sr.tag, sr.x + 16, sr.y + 14);

    ctx.font = `600 ${isCompact ? 18 : 20}px 'Geist Mono', monospace`;
    ctx.fillStyle = active ? "#0A0A0B" : "#6C6C72";
    ctx.fillText(sr.path, sr.x + 16, sr.y + (isCompact ? 38 : 42));
    ctx.restore();
  });

  // 5. Draw 3 Structured Contact Badge Cards
  badgeRects.forEach((br, bi) => {
    const popRaw = clamp01((extractProgress - bi * 0.16 - 0.15) / 0.45);
    const pop = easeOutBack(popRaw, 1.15);
    const visible = popRaw > 0.02;

    ctx.save();
    if (!visible) {
      drawRoundedRect(ctx, br.x, br.y, br.w, br.h, 16);
      ctx.fillStyle = "#F4F4F5";
      ctx.fill();
      ctx.setLineDash([5, 5]);
      ctx.strokeStyle = "#D4D4D8";
      ctx.lineWidth = 1.4;
      ctx.stroke();
      ctx.setLineDash([]);
      ctx.restore();
      return;
    }

    const cx = br.x + br.w * 0.5;
    const cy = br.y + br.h * 0.5;
    ctx.translate(cx, cy);
    const sc = lerp(0.92, 1.0, clamp(pop, 0, 1.06));
    ctx.scale(sc, sc);
    ctx.globalAlpha = clamp01(popRaw * 1.4);

    ctx.shadowColor = "rgba(34, 48, 63, 0.10)";
    ctx.shadowBlur = 22;
    ctx.shadowOffsetY = 8;
    drawRoundedRect(ctx, -br.w * 0.5, -br.h * 0.5, br.w, br.h, 16);
    ctx.fillStyle = "#FFFFFF";
    ctx.fill();
    ctx.shadowColor = "transparent";
    ctx.lineWidth = 1.8;
    ctx.strokeStyle = "#4F6782";
    ctx.stroke();

    // Soft icon badge square
    drawRoundedRect(ctx, -br.w * 0.5 + 16, -20, 40, 40, 10);
    ctx.fillStyle = "#EEF2F6";
    ctx.fill();
    drawMiniGlyph(ctx, br.type, -br.w * 0.5 + 36, 0);

    // Label + crisp extracted value
    ctx.font = "600 12px 'Geist Mono', monospace";
    ctx.fillStyle = "#4F6782";
    ctx.textAlign = "left";
    ctx.textBaseline = "top";
    ctx.fillText(br.label, -br.w * 0.5 + 68, -br.h * 0.5 + (isCompact ? 20 : 25));

    ctx.font = `600 ${isCompact ? 17 : 18}px 'Geist Mono', monospace`;
    const maxValW = br.w - 86;
    if (ctx.measureText(br.value).width > maxValW) {
      ctx.font = `600 15.5px 'Geist Mono', monospace`;
    }
    ctx.fillStyle = "#0A0A0B";
    ctx.fillText(br.value, -br.w * 0.5 + 68, -br.h * 0.5 + (isCompact ? 46 : 54));
    ctx.restore();
  });

  // Compute how many rows should be visible in the adjacent SQLite/CSV table
  let rowsVisible = 0;
  if (localT >= 2.25) rowsVisible = 1;
  if (localT >= 3.90) rowsVisible = 2;
  if (localT >= 5.10) rowsVisible = 3;
  if (localT >= 6.20) rowsVisible = 4;

  return { siteIdx, rowsVisible };
}
