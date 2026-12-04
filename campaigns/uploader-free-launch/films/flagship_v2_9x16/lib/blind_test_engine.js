/**
 * Deterministic Canvas 2D Kinematics & Visual Proof Engine for
 * Official Flagship Launch Version B ("THE BLIND TEST", 32.00s).
 *
 * Strictly enforces TubeAPI Look B Light Palette ONLY:
 *   White/Porcelain: #FCFCFC, #FFFFFF, #F4F4F5, #ECECEE
 *   Neutral Greys:   #0A0A0B, #2C2C2F, #6C6C72, #9B9BA1, #D4D4D8
 *   Slate Blue ONLY: #22303F, #4F6782, #7A94B0, #A3B6CB, #C3D0DE, #EEF2F6
 * ZERO red, ZERO yellow, ZERO green, ZERO neon.
 */
import { REAL_V4_TRACES } from "./real_v4_traces.js";

const COLOR_SLOW = [195, 208, 222]; // #C3D0DE
const COLOR_MID = [122, 148, 176];  // #7A94B0
const COLOR_FAST = [34, 48, 63];    // #22303F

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

/**
 * Maps normalized speed vn (0..1) strictly onto TubeAPI Slate Blue stops:
 *   0.00 -> #C3D0DE (pale slow / braking)
 *   0.50 -> #7A94B0 (mid glide)
 *   1.00 -> #22303F (deep peak burst)
 */
export function vnToSlateColor(vn, alpha = 1.0) {
  const u = clamp01(vn);
  let r, g, b;
  if (u <= 0.5) {
    const f = u / 0.5;
    r = Math.round(lerp(COLOR_SLOW[0], COLOR_MID[0], f));
    g = Math.round(lerp(COLOR_SLOW[1], COLOR_MID[1], f));
    b = Math.round(lerp(COLOR_SLOW[2], COLOR_MID[2], f));
  } else {
    const f = (u - 0.5) / 0.5;
    r = Math.round(lerp(COLOR_MID[0], COLOR_FAST[0], f));
    g = Math.round(lerp(COLOR_MID[1], COLOR_FAST[1], f));
    b = Math.round(lerp(COLOR_MID[2], COLOR_FAST[2], f));
  }
  return alpha >= 0.999 ? `rgb(${r},${g},${b})` : `rgba(${r},${g},${b},${alpha.toFixed(3)})`;
}

export function vnToStrokeWidth(vn, scale = 1.0) {
  const u = clamp01(vn);
  const base = u <= 0.5
    ? lerp(3.5, 4.8, u / 0.5)
    : lerp(4.8, 6.5, (u - 0.5) / 0.5);
  return base * scale;
}

/**
 * Sample a v4 trace at normalized time u in [0, 1].
 */
function sampleTrace(trace, u) {
  const pts = trace.points;
  const n = pts.length;
  if (u <= 0) return pts[0];
  if (u >= 1) return pts[n - 1];
  const idxF = u * (n - 1);
  const i0 = Math.floor(idxF);
  const i1 = Math.min(n - 1, i0 + 1);
  const f = idxF - i0;
  const p0 = pts[i0];
  const p1 = pts[i1];
  return {
    u,
    x: lerp(p0.x, p1.x, f),
    y: lerp(p0.y, p1.y, f),
    vn: lerp(p0.vn, p1.vn, f),
  };
}

/**
 * Prepare a crisp 2x HiDPI canvas context sized to logical CSS dimensions.
 */
export function setupHiDPICanvas(canvas, cssW, cssH, dpr = 2) {
  canvas.width = Math.round(cssW * dpr);
  canvas.height = Math.round(cssH * dpr);
  const ctx = canvas.getContext("2d");
  ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
  return { ctx, w: cssW, h: cssH, dpr };
}

/**
 * Draw crisp architectural micro-grid on a Gallery White surface.
 */
function drawGalleryGrid(ctx, w, h, step = 44) {
  ctx.save();
  ctx.strokeStyle = "rgba(212, 212, 216, 0.36)";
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

/**
 * Draw crisp, modern editorial macOS/desktop pointer arrow at (x, y).
 */
export function drawPrecisionCursor(ctx, x, y, opts = {}) {
  const {
    fill = "#0A0A0B",
    stroke = "#FFFFFF",
    scale = 1.0,
    pressed = false,
  } = opts;

  ctx.save();
  ctx.translate(x, y);
  const s = scale * (pressed ? 0.90 : 1.0);
  ctx.scale(s, s);

  // Subtle grounded elevation shadow
  ctx.shadowColor = "rgba(10, 10, 11, 0.22)";
  ctx.shadowBlur = 10;
  ctx.shadowOffsetX = 0;
  ctx.shadowOffsetY = 4;

  ctx.beginPath();
  ctx.moveTo(0, 0);
  ctx.lineTo(0, 25);
  ctx.lineTo(6.6, 19.2);
  ctx.lineTo(11.2, 28.6);
  ctx.lineTo(14.8, 26.8);
  ctx.lineTo(10.2, 17.5);
  ctx.lineTo(18.2, 17.5);
  ctx.closePath();

  ctx.fillStyle = fill;
  ctx.fill();

  ctx.shadowColor = "transparent";
  ctx.lineWidth = 2.0;
  ctx.lineJoin = "round";
  ctx.strokeStyle = stroke;
  ctx.stroke();
  ctx.restore();
}

/**
 * Draw an architectural target ring with optional hit ripple and number.
 */
function drawTargetNode(ctx, x, y, opts = {}) {
  const {
    radius = 20,
    active = false,
    hit = false,
    hitProgress = 0, // 0..1 after click
    label = "",
    neutralGrey = false,
  } = opts;

  ctx.save();

  // Hit expanding slate-blue ripple
  if (hit && hitProgress > 0 && hitProgress < 1) {
    const rExp = radius + easeOutCubic(hitProgress) * (radius * 1.45);
    const alpha = (1 - easeOutCubic(hitProgress)) * 0.55;
    ctx.beginPath();
    ctx.arc(x, y, rExp, 0, Math.PI * 2);
    ctx.strokeStyle = neutralGrey
      ? `rgba(155, 155, 161, ${alpha.toFixed(3)})`
      : `rgba(79, 103, 130, ${alpha.toFixed(3)})`;
    ctx.lineWidth = 2.2;
    ctx.stroke();
  }

  // Soft outer aura when active or hit
  if (active || hit) {
    ctx.beginPath();
    ctx.arc(x, y, radius + 7, 0, Math.PI * 2);
    ctx.fillStyle = neutralGrey
      ? "rgba(212, 212, 216, 0.25)"
      : hit
        ? "rgba(238, 242, 246, 0.92)"
        : "rgba(195, 208, 222, 0.34)";
    ctx.fill();
  }

  // Outer precision ring
  ctx.beginPath();
  ctx.arc(x, y, radius, 0, Math.PI * 2);
  ctx.fillStyle = hit
    ? (neutralGrey ? "#ECECEE" : "#EEF2F6")
    : "#FFFFFF";
  ctx.fill();
  ctx.lineWidth = hit ? 2.5 : (active ? 2.2 : 1.6);
  ctx.strokeStyle = neutralGrey
    ? (hit ? "#6C6C72" : "#9B9BA1")
    : (hit ? "#4F6782" : active ? "#7A94B0" : "#C3D0DE");
  ctx.stroke();

  // Center core dot
  ctx.beginPath();
  ctx.arc(x, y, hit ? 4.5 : 3.4, 0, Math.PI * 2);
  ctx.fillStyle = neutralGrey
    ? (hit ? "#6C6C72" : "#9B9BA1")
    : (hit ? "#22303F" : active ? "#4F6782" : "#A3B6CB");
  ctx.fill();

  // Crisp subtle numeral beside target
  if (label) {
    ctx.font = "600 14px 'Geist Mono', monospace";
    ctx.fillStyle = neutralGrey ? "#6C6C72" : (hit ? "#22303F" : "#6C6C72");
    ctx.textAlign = "center";
    if (opts.labelBelow) {
      ctx.textBaseline = "top";
      ctx.fillText(label, x, y + radius + 10);
    } else {
      ctx.textBaseline = "bottom";
      ctx.fillText(label, x, y - radius - 9);
    }
  }

  ctx.restore();
}

/**
 * Project nominal v4 trace space (x in 80..920, y in 70..330) into canvas rect.
 */
function makeProjector(w, h, padX, padY) {
  const minX = 75;
  const maxX = 915;
  const minY = 65;
  const maxY = 335;
  const spanX = maxX - minX;
  const spanY = maxY - minY;
  const availW = Math.max(10, w - padX * 2);
  const availH = Math.max(10, h - padY * 2);
  const scale = Math.min(availW / spanX, availH / spanY);
  const drawW = spanX * scale;
  const drawH = spanY * scale;
  const offX = (w - drawW) * 0.5 - minX * scale;
  const offY = (h - drawH) * 0.5 - minY * scale;
  return {
    scale,
    px: (x) => x * scale + offX,
    py: (y) => y * scale + offY,
  };
}

/**
 * Draw a single real v4 trace up to normalized progress u in [0, 1]
 * using the pure TubeAPI Slate Blue speed heat scale (#C3D0DE -> #7A94B0 -> #22303F).
 */
function drawHeatTrail(ctx, trace, uMax, proj, opts = {}) {
  const { widthScale = 1.0, opacity = 1.0, showGlow = true } = opts;
  const pts = trace.points;
  const n = pts.length;
  const clampedU = clamp01(uMax);
  if (clampedU <= 0.002) return;

  const exactEnd = clampedU * (n - 1);
  const lastFull = Math.floor(exactEnd);

  ctx.save();
  ctx.lineCap = "round";
  ctx.lineJoin = "round";

  // Subtle architectural slate under-glow on fast zones
  if (showGlow) {
    for (let i = 0; i < lastFull; i++) {
      const p0 = pts[i];
      const p1 = pts[i + 1];
      const vn = (p0.vn + p1.vn) * 0.5;
      if (vn < 0.35) continue;
      ctx.beginPath();
      ctx.moveTo(proj.px(p0.x), proj.py(p0.y));
      ctx.lineTo(proj.px(p1.x), proj.py(p1.y));
      ctx.strokeStyle = vnToSlateColor(vn, 0.14 * opacity);
      ctx.lineWidth = vnToStrokeWidth(vn, widthScale) * 2.2;
      ctx.stroke();
    }
  }

  // Primary precision heat-colored segments
  for (let i = 0; i < lastFull; i++) {
    const p0 = pts[i];
    const p1 = pts[i + 1];
    const vn = (p0.vn + p1.vn) * 0.5;
    ctx.beginPath();
    ctx.moveTo(proj.px(p0.x), proj.py(p0.y));
    ctx.lineTo(proj.px(p1.x), proj.py(p1.y));
    ctx.strokeStyle = vnToSlateColor(vn, opacity);
    ctx.lineWidth = vnToStrokeWidth(vn, widthScale);
    ctx.stroke();
  }

  // Partial final segment for silky sub-sample interpolation
  if (lastFull < n - 1 && exactEnd > lastFull) {
    const p0 = pts[lastFull];
    const p1 = pts[lastFull + 1];
    const f = exactEnd - lastFull;
    const tx = lerp(p0.x, p1.x, f);
    const ty = lerp(p0.y, p1.y, f);
    const vn = lerp(p0.vn, p1.vn, f);
    ctx.beginPath();
    ctx.moveTo(proj.px(p0.x), proj.py(p0.y));
    ctx.lineTo(proj.px(tx), proj.py(ty));
    ctx.strokeStyle = vnToSlateColor(vn, opacity);
    ctx.lineWidth = vnToStrokeWidth(vn, widthScale);
    ctx.stroke();
  }

  ctx.restore();
}

/**
 * FRAME 0 / ACT 1A (0.00s - 1.80s):
 * Live dual-cursor preview stage ALREADY MID-ARC at t = 0.00s!
 * Renders Cursor A & Cursor B side-by-side (or stacked cleanly inside the preview pane)
 * already carving luminous Slate-Blue speed trails toward glowing target rings!
 */
export function renderAct1APreview(ctx, w, h, localT, isPortrait = false) {
  ctx.clearRect(0, 0, w, h);
  ctx.fillStyle = "#FCFCFC";
  ctx.fillRect(0, 0, w, h);
  drawGalleryGrid(ctx, w, h, 42);

  // Subtle horizontal divider splitting Cursor A (top) and Cursor B (bottom) inside the preview stage
  const topPad = isPortrait ? 92 : 68;
  const botPad = isPortrait ? 64 : 185;
  const usableH = h - topPad - botPad;
  const midY = topPad + usableH * 0.5;

  ctx.save();
  ctx.strokeStyle = "#E4E4E7";
  ctx.lineWidth = 1.5;
  ctx.beginPath();
  ctx.moveTo(44, midY);
  ctx.lineTo(w - 44, midY);
  ctx.stroke();
  ctx.restore();

  // Local time 0.0 -> 1.80 maps ALREADY mid-arc at peak velocity burst!
  const pNorm = clamp01(localT / 1.8);
  const uHop1 = 1.0;
  const uHop2A = clamp01(0.25 + pNorm * 0.75);
  const uHop2B = clamp01(0.22 + pNorm * 0.78);

  const lanes = [
    {
      name: "CURSOR A",
      traces: [REAL_V4_TRACES.blind_a_1, REAL_V4_TRACES.blind_a_2],
      u2: uHop2A,
      y0: topPad,
      laneH: usableH * 0.5,
      cursorFill: "#0A0A0B",
    },
    {
      name: "CURSOR B",
      traces: [REAL_V4_TRACES.blind_b_1, REAL_V4_TRACES.blind_b_2],
      u2: uHop2B,
      y0: midY,
      laneH: usableH * 0.5,
      cursorFill: "#22303F",
    },
  ];

  for (const lane of lanes) {
    ctx.save();
    ctx.translate(0, lane.y0);

    // Subtle crisp lane label pill top-left
    ctx.font = "600 15px 'Geist Mono', monospace";
    ctx.fillStyle = "#4F6782";
    ctx.textAlign = "left";
    ctx.textBaseline = "top";
    ctx.fillText(lane.name, 46, 20);

    const proj = makeProjector(w, lane.laneH, 52, 42);
    const t1 = lane.traces[0];
    const t2 = lane.traces[1];

    // Origin dot
    ctx.beginPath();
    ctx.arc(proj.px(t1.start[0]), proj.py(t1.start[1]), 5, 0, Math.PI * 2);
    ctx.fillStyle = "#A3B6CB";
    ctx.fill();

    // Target 1 (hit) and Target 2 (active / hit near end)
    drawTargetNode(ctx, proj.px(t1.end[0]), proj.py(t1.end[1]), {
      radius: 17,
      hit: true,
      hitProgress: 1.0,
      label: "01",
    });
    const hit2 = lane.u2 >= 0.96;
    drawTargetNode(ctx, proj.px(t2.end[0]), proj.py(t2.end[1]), {
      radius: 19,
      active: !hit2,
      hit: hit2,
      hitProgress: hit2 ? clamp01((lane.u2 - 0.96) / 0.04) : 0,
      label: "02",
    });

    // Draw completed Hop 1 (subtle history) and active Hop 2 (vivid!)
    drawHeatTrail(ctx, t1, uHop1, proj, { widthScale: 0.92, opacity: 0.65, showGlow: false });
    drawHeatTrail(ctx, t2, lane.u2, proj, { widthScale: 1.12, opacity: 1.0, showGlow: true });

    // Live cursor head
    const cur = sampleTrace(t2, lane.u2);
    drawPrecisionCursor(ctx, proj.px(cur.x), proj.py(cur.y), {
      fill: lane.cursorFill,
      scale: 1.15,
      pressed: hit2,
    });

    ctx.restore();
  }
}

/**
 * ACT 1B (1.80s - 7.50s) & ACT 2A (7.50s - 10.60s):
 * Full 3-Target Blind Test for ONE pane (Cursor A or Cursor B).
 *   localT in [0, 5.7] for Act 1B live race
 *   localT >= 5.7 for Act 2A frozen completed reveal trails
 */
export function renderBlindTestPane(ctx, w, h, tracePrefix, localT, opts = {}) {
  const {
    isPortrait = false,
    cursorFill = "#0A0A0B",
    widthScale = 1.15,
    revealGlow = false,
  } = opts;

  ctx.clearRect(0, 0, w, h);
  ctx.fillStyle = "#FFFFFF";
  ctx.fillRect(0, 0, w, h);
  drawGalleryGrid(ctx, w, h, isPortrait ? 38 : 44);

  const t1 = REAL_V4_TRACES[`${tracePrefix}_1`];
  const t2 = REAL_V4_TRACES[`${tracePrefix}_2`];
  const t3 = REAL_V4_TRACES[`${tracePrefix}_3`];

  // Exact 3-target timing schedule inside Act 1B (localT = globalT - 1.80):
  // Hop 1: 0.08s -> 1.48s (click @ 1.48s, settle -> 1.80s)
  // Hop 2: 1.80s -> 3.22s (click @ 3.22s, settle -> 3.60s)
  // Hop 3: 3.60s -> 5.08s (click @ 5.08s, settle -> 5.70s)
  // Subtle authentic organic offset (Cursor B starts 0.05s different so they don't look synchronized!)
  const dt = tracePrefix === "blind_b" ? 0.06 : 0.0;

  const u1 = clamp01((localT - (0.06 + dt)) / 1.38);
  const u2 = clamp01((localT - (1.80 + dt * 0.7)) / 1.40);
  const u3 = clamp01((localT - (3.60 - dt * 0.5)) / 1.44);

  const hit1T = localT - (1.44 + dt);
  const hit2T = localT - (3.20 + dt * 0.7);
  const hit3T = localT - (5.04 - dt * 0.5);

  const proj = makeProjector(w, h, isPortrait ? 44 : 52, isPortrait ? 46 : 56);

  // Origin start anchor
  ctx.save();
  ctx.beginPath();
  ctx.arc(proj.px(t1.start[0]), proj.py(t1.start[1]), 6, 0, Math.PI * 2);
  ctx.fillStyle = "#C3D0DE";
  ctx.fill();
  ctx.strokeStyle = "#7A94B0";
  ctx.lineWidth = 1.5;
  ctx.stroke();
  ctx.restore();

  // Draw the 3 target rings
  drawTargetNode(ctx, proj.px(t1.end[0]), proj.py(t1.end[1]), {
    radius: isPortrait ? 19 : 21,
    active: u1 > 0 && hit1T < 0,
    hit: hit1T >= 0,
    hitProgress: hit1T >= 0 ? clamp01(hit1T / 0.55) : 0,
    label: "TARGET 1",
  });
  drawTargetNode(ctx, proj.px(t2.end[0]), proj.py(t2.end[1]), {
    radius: isPortrait ? 19 : 21,
    active: u2 > 0 && hit2T < 0,
    hit: hit2T >= 0,
    hitProgress: hit2T >= 0 ? clamp01(hit2T / 0.55) : 0,
    label: "TARGET 2",
  });
  drawTargetNode(ctx, proj.px(t3.end[0]), proj.py(t3.end[1]), {
    radius: isPortrait ? 19 : 21,
    active: u3 > 0 && hit3T < 0,
    hit: hit3T >= 0,
    hitProgress: hit3T >= 0 ? clamp01(hit3T / 0.65) : 0,
    label: "TARGET 3",
    labelBelow: true,
  });

  // Draw speed-colored Slate-Blue heat trails
  drawHeatTrail(ctx, t1, u1, proj, {
    widthScale,
    opacity: u2 > 0 && !revealGlow ? 0.80 : 0.96,
    showGlow: true,
  });
  if (u2 > 0) {
    drawHeatTrail(ctx, t2, u2, proj, {
      widthScale,
      opacity: u3 > 0 && !revealGlow ? 0.85 : 0.98,
      showGlow: true,
    });
  }
  if (u3 > 0) {
    drawHeatTrail(ctx, t3, u3, proj, {
      widthScale,
      opacity: 1.0,
      showGlow: true,
    });
  }

  // Compute current active cursor position & click press state
  let cur;
  let pressed = false;
  if (u3 > 0) {
    cur = sampleTrace(t3, u3);
    pressed = hit3T >= 0 && hit3T < 0.16;
  } else if (u2 > 0) {
    cur = sampleTrace(t2, u2);
    pressed = hit2T >= 0 && hit2T < 0.16;
  } else {
    cur = sampleTrace(t1, u1);
    pressed = hit1T >= 0 && hit1T < 0.16;
  }

  drawPrecisionCursor(ctx, proj.px(cur.x), proj.py(cur.y), {
    fill: cursorFill,
    scale: isPortrait ? 1.18 : 1.24,
    pressed,
  });
}

/**
 * ACT 2B (10.60s - 14.00s):
 * Brutal Contrast - "This is what normal bots look like."
 * Cold, dead-grey ruler-straight linear path with equally spaced robotic dots
 * + flat lifeless horizontal speed bar underneath!
 */
export function renderStandardBotContrast(ctx, w, h, localT, isPortrait = false) {
  ctx.clearRect(0, 0, w, h);
  ctx.fillStyle = "#FFFFFF";
  ctx.fillRect(0, 0, w, h);
  drawGalleryGrid(ctx, w, h, isPortrait ? 40 : 44);

  // Split canvas height: upper 72% rigid trajectory, lower 28% flat lifeless speed strip
  const trajH = h * 0.72;
  const barTop = trajH + 14;
  const barH = h - barTop - 16;

  // Waypoints matching the same 3-target geometry
  const p0 = { x: 120, y: 270 };
  const p1 = { x: 490, y: 125 };
  const p2 = { x: 855, y: 255 };
  const p3 = { x: 310, y: 190 };

  const proj = makeProjector(w, trajH, isPortrait ? 46 : 64, isPortrait ? 38 : 46);

  // Robotic constant-speed timing (zero ease, zero acceleration, instant corner snap!)
  const s1 = clamp01((localT - 0.12) / 0.85);
  const s2 = clamp01((localT - 1.05) / 0.85);
  const s3 = clamp01((localT - 1.98) / 0.90);

  const segments = [
    { a: p0, b: p1, u: s1, label: "TARGET 1" },
    { a: p1, b: p2, u: s2, label: "TARGET 2" },
    { a: p2, b: p3, u: s3, label: "TARGET 3" },
  ];

  // Faint rigid reference dashes
  ctx.save();
  ctx.setLineDash([6, 8]);
  ctx.strokeStyle = "#E4E4E7";
  ctx.lineWidth = 1.5;
  ctx.beginPath();
  ctx.moveTo(proj.px(p0.x), proj.py(p0.y));
  ctx.lineTo(proj.px(p1.x), proj.py(p1.y));
  ctx.lineTo(proj.px(p2.x), proj.py(p2.y));
  ctx.lineTo(proj.px(p3.x), proj.py(p3.y));
  ctx.stroke();
  ctx.restore();

  // Origin dot
  ctx.beginPath();
  ctx.arc(proj.px(p0.x), proj.py(p0.y), 5.5, 0, Math.PI * 2);
  ctx.fillStyle = "#D4D4D8";
  ctx.fill();

  // Targets in cold lifeless grey
  drawTargetNode(ctx, proj.px(p1.x), proj.py(p1.y), {
    radius: isPortrait ? 18 : 20,
    hit: s1 >= 1,
    hitProgress: 1,
    label: "TARGET 1",
    neutralGrey: true,
  });
  drawTargetNode(ctx, proj.px(p2.x), proj.py(p2.y), {
    radius: isPortrait ? 18 : 20,
    hit: s2 >= 1,
    hitProgress: 1,
    label: "TARGET 2",
    neutralGrey: true,
  });
  drawTargetNode(ctx, proj.px(p3.x), proj.py(p3.y), {
    radius: isPortrait ? 18 : 20,
    hit: s3 >= 1,
    hitProgress: 1,
    label: "TARGET 3",
    labelBelow: true,
    neutralGrey: true,
  });

  // Draw ruler-straight dead-grey line + robotic equally-spaced ticks
  let curX = p0.x;
  let curY = p0.y;
  for (const seg of segments) {
    if (seg.u <= 0) continue;
    const tx = lerp(seg.a.x, seg.b.x, seg.u);
    const ty = lerp(seg.a.y, seg.b.y, seg.u);
    curX = tx;
    curY = ty;

    ctx.save();
    ctx.strokeStyle = "#9B9BA1";
    ctx.lineWidth = 4.0;
    ctx.lineCap = "butt";
    ctx.beginPath();
    ctx.moveTo(proj.px(seg.a.x), proj.py(seg.a.y));
    ctx.lineTo(proj.px(tx), proj.py(ty));
    ctx.stroke();

    // Equally spaced robotic sample ticks (the telltale bot signature!)
    const dotCount = 12;
    for (let k = 1; k <= dotCount; k++) {
      const f = k / dotCount;
      if (f > seg.u) break;
      const dx = lerp(seg.a.x, seg.b.x, f);
      const dy = lerp(seg.a.y, seg.b.y, f);
      ctx.beginPath();
      ctx.arc(proj.px(dx), proj.py(dy), 3.2, 0, Math.PI * 2);
      ctx.fillStyle = "#6C6C72";
      ctx.fill();
    }
    ctx.restore();
  }

  // Robotic stiff grey cursor
  drawPrecisionCursor(ctx, proj.px(curX), proj.py(curY), {
    fill: "#6C6C72",
    scale: isPortrait ? 1.16 : 1.24,
  });

  // Bottom strip: ONE dead-simple flat lifeless speed bar (ZERO confusing multi-axis charts!)
  const padL = isPortrait ? 44 : 64;
  const padR = isPortrait ? 44 : 64;
  const trackX = padL;
  const trackW = w - padL - padR;

  ctx.save();
  // Soft recessed strip background
  ctx.fillStyle = "#F4F4F5";
  ctx.strokeStyle = "#E4E4E7";
  ctx.lineWidth = 1.5;
  ctx.beginPath();
  ctx.roundRect(trackX, barTop, trackW, barH, 12);
  ctx.fill();
  ctx.stroke();

  // Label top-left inside strip
  ctx.font = "600 13px 'Geist Mono', monospace";
  ctx.fillStyle = "#6C6C72";
  ctx.textAlign = "left";
  ctx.textBaseline = "top";
  ctx.fillText("SPEED PROFILE  /  CONSTANT LINEAR", trackX + 20, barTop + 14);

  // Dead flat square-wave speed line (robotic step up -> flat line -> step down)
  const overallU = clamp01((localT - 0.12) / 2.76);
  const lineBaseY = barTop + barH - 22;
  const flatY = barTop + barH * 0.56;
  const plotL = trackX + 20;
  const plotW = trackW - 40;
  const plotEnd = plotL + plotW * overallU;

  // Baseline
  ctx.strokeStyle = "#D4D4D8";
  ctx.lineWidth = 1.5;
  ctx.beginPath();
  ctx.moveTo(plotL, lineBaseY);
  ctx.lineTo(plotL + plotW, lineBaseY);
  ctx.stroke();

  if (overallU > 0.01) {
    // Flat square fill underneath
    ctx.fillStyle = "rgba(155, 155, 161, 0.22)";
    ctx.fillRect(plotL, flatY, plotW * overallU, lineBaseY - flatY);

    // Flat rigid step line
    ctx.strokeStyle = "#6C6C72";
    ctx.lineWidth = 3.2;
    ctx.beginPath();
    ctx.moveTo(plotL, lineBaseY);
    ctx.lineTo(plotL, flatY);
    ctx.lineTo(plotEnd, flatY);
    ctx.stroke();

    // Moving square dot at end of flat speed line
    ctx.fillStyle = "#6C6C72";
    ctx.fillRect(plotEnd - 4, flatY - 4, 8, 8);
  }
  ctx.restore();
}

/**
 * ACT 3C (19.00s - 21.50s):
 * Outside-In OS Cursor Proof - "No browser hacks. Just a real cursor."
 * Draws a real v4 speed-colored Slate-Blue trail starting OUTSIDE the minimalist
 * white browser window (on the surrounding gallery desk), curving naturally over
 * the window chrome right onto the `Continue` button and clicking it!
 */
export function renderOutsideInCursor(ctx, w, h, localT, btnCenterX, btnCenterY, startX, startY) {
  ctx.clearRect(0, 0, w, h);

  // Use genuine film01_ours v4 trace normalized and mapped onto (startX,startY) -> (btnCenterX,btnCenterY)
  const src = REAL_V4_TRACES.film01_ours;
  const pts = src.points;
  const sx0 = src.start[0];
  const sy0 = src.start[1];
  const ex0 = src.end[0];
  const ey0 = src.end[1];

  // Similarity transform (rotation + uniform scale) preserving authentic organic curvature & speed!
  const dx0 = ex0 - sx0;
  const dy0 = ey0 - sy0;
  const len0 = Math.hypot(dx0, dy0);
  const ang0 = Math.atan2(dy0, dx0);

  const dx1 = btnCenterX - startX;
  const dy1 = btnCenterY - startY;
  const len1 = Math.hypot(dx1, dy1);
  const ang1 = Math.atan2(dy1, dx1);

  const sc = len1 / len0;
  const dAng = ang1 - ang0;
  const cosA = Math.cos(dAng);
  const sinA = Math.sin(dAng);

  function mapPt(pt) {
    const rx = (pt.x - sx0) * sc;
    const ry = (pt.y - sy0) * sc;
    return {
      x: startX + rx * cosA - ry * sinA,
      y: startY + rx * sinA + ry * cosA,
      vn: pt.vn,
    };
  }

  // Movement: 0.14s -> 1.14s glide in from outside window, click @ 1.18s (global 20.18s)!
  const uMove = clamp01((localT - 0.14) / 1.00);
  const clickT = localT - 1.18;
  const clicked = clickT >= 0;

  // Origin ring outside browser frame
  ctx.save();
  ctx.beginPath();
  ctx.arc(startX, startY, 7, 0, Math.PI * 2);
  ctx.fillStyle = "#EEF2F6";
  ctx.fill();
  ctx.strokeStyle = "#4F6782";
  ctx.lineWidth = 2;
  ctx.stroke();
  ctx.restore();

  // Draw speed-colored Slate-Blue heat trail crossing cleanly across the browser border
  if (uMove > 0.002) {
    const n = pts.length;
    const exactEnd = uMove * (n - 1);
    const lastFull = Math.floor(exactEnd);

    ctx.save();
    ctx.lineCap = "round";
    ctx.lineJoin = "round";

    for (let i = 0; i < lastFull; i++) {
      const a = mapPt(pts[i]);
      const b = mapPt(pts[i + 1]);
      const vn = (a.vn + b.vn) * 0.5;
      ctx.beginPath();
      ctx.moveTo(a.x, a.y);
      ctx.lineTo(b.x, b.y);
      ctx.strokeStyle = vnToSlateColor(vn, 0.96);
      ctx.lineWidth = vnToStrokeWidth(vn, 1.15);
      ctx.stroke();
    }
    ctx.restore();
  }

  // Click ripple right on the Continue button
  if (clicked && clickT < 0.70) {
    const rp = clamp01(clickT / 0.65);
    const r = 14 + easeOutCubic(rp) * 52;
    const alpha = (1 - easeOutCubic(rp)) * 0.65;
    ctx.save();
    ctx.beginPath();
    ctx.arc(btnCenterX, btnCenterY, r, 0, Math.PI * 2);
    ctx.strokeStyle = `rgba(79, 103, 130, ${alpha.toFixed(3)})`;
    ctx.lineWidth = 2.6;
    ctx.stroke();
    ctx.restore();
  }

  // Cursor head
  const curRaw = sampleTrace(src, uMove);
  const cur = mapPt(curRaw);
  drawPrecisionCursor(ctx, cur.x, cur.y, {
    fill: "#0A0A0B",
    scale: 1.32,
    pressed: clickT >= 0 && clickT < 0.16,
  });

  return { clicked, pressing: clickT >= 0 && clickT < 0.16 };
}

/**
 * Deterministic organic human typing engine for Act 3B (16.50s - 19.00s):
 * Types naturally with realistic cadence, makes 1 realistic typo ("motin"),
 * pauses briefly like a real person noticing it, hits [Backspace], and finishes cleanly.
 */
export function computeHumanTypingState(localT) {
  // Timeline inside 2.50s clip:
  // 0.00 -> 0.15: "h" already starting cleanly
  // sequence of events with authentic variable inter-key intervals
  const events = [
    { t: 0.00, text: "h", key: "" },
    { t: 0.09, text: "hu", key: "" },
    { t: 0.19, text: "hum", key: "" },
    { t: 0.27, text: "huma", key: "" },
    { t: 0.37, text: "human", key: "" },
    { t: 0.48, text: "human ", key: "" },
    { t: 0.60, text: "human m", key: "" },
    { t: 0.70, text: "human mo", key: "" },
    { t: 0.80, text: "human mot", key: "" },
    { t: 0.90, text: "human moti", key: "" },
    { t: 1.00, text: "human motin", key: "TYPO" }, // natural typo!
    // Brief real-human notice pause (0.32s)
    { t: 1.32, text: "human moti", key: "BACKSPACE" }, // real backspace fix!
    { t: 1.50, text: "human motio", key: "" },
    { t: 1.64, text: "human motion", key: "" },
    { t: 1.80, text: "human motion.", key: "DONE" },
  ];

  let cur = events[0];
  for (const ev of events) {
    if (localT >= ev.t) cur = ev;
  }
  const showBackspaceBadge = localT >= 1.22 && localT <= 1.56;
  const caretOn = Math.floor(localT * 2.4) % 2 === 0 || localT < 1.85;
  return {
    text: cur.text,
    showBackspaceBadge,
    caretOn,
    isTypoMoment: localT >= 1.00 && localT < 1.32,
  };
}
