/**
 * Style 5 — Apple-Hardware "DECLASSIFIED" Tactile Mystery Teaser (18.00s @ 30fps)
 * Deterministic Canvas 2D HiDPI Kinematics & Organic Typing Renderer.
 *
 * Strict Swiss / TubeAPI Light Palette ONLY:
 *   Gallery White: #FCFCFC, #FFFFFF, #F4F4F5
 *   Carbon Ink:    #0A0A0B, #2C2C2F
 *   Neutral Greys: #6C6C72, #9B9BA1, #D4D4D8, #E4E4E7
 *   Slate Blue:    #22303F, #4F6782, #7A94B0, #A3B6CB, #C3D0DE, #EEF2F6
 * ZERO red, ZERO yellow, ZERO green, ZERO neon, ZERO emojis.
 */
import { REAL_V4_TRACES } from "./real_v4_traces.js";

const COLOR_SLOW = [195, 208, 222]; // #C3D0DE
const COLOR_MID = [122, 148, 176];  // #7A94B0
const COLOR_FAST = [34, 48, 63];    // #22303F

/**
 * Exact uneven 1/f human keystroke cadence for "Episode 14 — Cut" (8.40s .. 10.09s).
 * Identical timestamps drive hardware_cues.json (minus 16ms pre-roll).
 */
export const KEYSTROKE_EVENTS = [
  { t: 8.40, ch: "E" },
  { t: 8.51, ch: "p" },
  { t: 8.59, ch: "i" },
  { t: 8.68, ch: "s" },
  { t: 8.76, ch: "o" },
  { t: 8.86, ch: "d" },
  { t: 8.94, ch: "e" },
  { t: 9.05, ch: " " },
  { t: 9.21, ch: "1" },
  { t: 9.33, ch: "4" },
  { t: 9.44, ch: " " },
  { t: 9.62, ch: "\u2014" },
  { t: 9.73, ch: " " },
  { t: 9.89, ch: "C" },
  { t: 9.99, ch: "u" },
  { t: 10.09, ch: "t" },
];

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
    ? lerp(3.4, 4.9, u / 0.5)
    : lerp(4.9, 6.8, (u - 0.5) / 0.5);
  return base * scale;
}

export function setupHiDPICanvas(canvas, cssW, cssH, dpr = 2) {
  canvas.width = Math.round(cssW * dpr);
  canvas.height = Math.round(cssH * dpr);
  const ctx = canvas.getContext("2d");
  ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
  return { ctx, w: cssW, h: cssH, dpr };
}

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
    v: lerp(p0.v || 0, p1.v || 0, f),
    vn: lerp(p0.vn, p1.vn, f),
  };
}

/**
 * Remap a genuine v4 trace cleanly from arbitrary start (x0,y0) to end (x1,y1)
 * while preserving its real organic perpendicular bow, tremor, overshoot, and speed profile!
 */
function mapTraceEndpoints(trace, x0, y0, x1, y1, u, bowScale = 1.0) {
  const pts = trace.points;
  const s = pts[0];
  const e = pts[pts.length - 1];
  const dx = e.x - s.x;
  const dy = e.y - s.y;
  const srcLen = Math.hypot(dx, dy) || 1;
  const ux = dx / srcLen;
  const uy = dy / srcLen;
  const px = -uy;
  const py = ux;

  const tdx = x1 - x0;
  const tdy = y1 - y0;
  const dstLen = Math.hypot(tdx, tdy) || 1;
  const tux = tdx / dstLen;
  const tuy = tdy / dstLen;
  const tpx = -tuy;
  const tpy = tux;

  const p = sampleTrace(trace, u);
  const relX = p.x - s.x;
  const relY = p.y - s.y;
  const along = (relX * ux + relY * uy) / srcLen;
  const perp = ((relX * px + relY * py) / srcLen) * bowScale;

  return {
    x: x0 + along * tdx + perp * dstLen * tpx,
    y: y0 + along * tdy + perp * dstLen * tpy,
    vn: p.vn,
    v: p.v,
  };
}

function drawGalleryGrid(ctx, w, h, step = 44, alpha = 0.34) {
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

  // Subtle architectural drafting registration crosshairs in top corners & bottom-left
  ctx.strokeStyle = "rgba(163, 182, 203, 0.55)";
  ctx.lineWidth = 1.2;
  const m = 24;
  const arm = 6;
  const corners = [
    [m, m],
    [w - m, m],
    [m, h - m],
  ];
  ctx.beginPath();
  for (const [cx, cy] of corners) {
    ctx.moveTo(cx - arm, cy);
    ctx.lineTo(cx + arm, cy);
    ctx.moveTo(cx, cy - arm);
    ctx.lineTo(cx, cy + arm);
  }
  ctx.stroke();
  ctx.restore();
}

function drawRoundedRectPath(ctx, x, y, w, h, r) {
  const rad = Math.min(r, w * 0.5, h * 0.5);
  ctx.beginPath();
  ctx.moveTo(x + rad, y);
  ctx.lineTo(x + w - rad, y);
  ctx.quadraticCurveTo(x + w, y, x + w, y + rad);
  ctx.lineTo(x + w, y + h - rad);
  ctx.quadraticCurveTo(x + w, y + h, x + w - rad, y + h);
  ctx.lineTo(x + rad, y + h);
  ctx.quadraticCurveTo(x, y + h, x, y + h - rad);
  ctx.lineTo(x, y + rad);
  ctx.quadraticCurveTo(x, y, x + rad, y);
  ctx.closePath();
}

export function drawPrecisionCursor(ctx, x, y, opts = {}) {
  const {
    fill = "#0A0A0B",
    stroke = "#FFFFFF",
    scale = 1.0,
    pressed = false,
  } = opts;

  ctx.save();
  ctx.translate(x, y);
  const s = scale * (pressed ? 0.88 : 1.0);
  ctx.scale(s, s);

  ctx.shadowColor = "rgba(10, 10, 11, 0.24)";
  ctx.shadowBlur = 12;
  ctx.shadowOffsetX = 0;
  ctx.shadowOffsetY = 4;

  ctx.beginPath();
  ctx.moveTo(0, 0);
  ctx.lineTo(0, 26);
  ctx.lineTo(6.8, 20.0);
  ctx.lineTo(11.6, 29.8);
  ctx.lineTo(15.4, 27.9);
  ctx.lineTo(10.6, 18.2);
  ctx.lineTo(19.0, 18.2);
  ctx.closePath();

  ctx.fillStyle = fill;
  ctx.fill();

  ctx.shadowColor = "transparent";
  ctx.lineWidth = 2.1;
  ctx.lineJoin = "round";
  ctx.strokeStyle = stroke;
  ctx.stroke();
  ctx.restore();
}

function drawTargetNode(ctx, x, y, opts = {}) {
  const {
    radius = 20,
    active = false,
    hit = false,
    hitProgress = 0,
    label = "",
    labelBelow = false,
    doubleRipple = false,
  } = opts;

  ctx.save();

  // Tactile expanding click ripples (starts cleanly at hitProgress >= 0 on the exact click frame!)
  if (hit && hitProgress >= 0 && hitProgress < 1) {
    const e1 = easeOutCubic(Math.max(0.08, hitProgress));
    const r1 = radius + e1 * (radius * 2.25);
    const a1 = (1 - easeOutCubic(hitProgress)) * 0.72;
    ctx.beginPath();
    ctx.arc(x, y, r1, 0, Math.PI * 2);
    ctx.strokeStyle = `rgba(34, 48, 63, ${a1.toFixed(3)})`;
    ctx.lineWidth = 2.6;
    ctx.stroke();

    if (doubleRipple && hitProgress >= 0.02) {
      const e2 = easeOutCubic(clamp01((hitProgress + 0.04) / 1.04));
      const r2 = radius + e2 * (radius * 3.35);
      const a2 = (1 - e2) * 0.40;
      ctx.beginPath();
      ctx.arc(x, y, r2, 0, Math.PI * 2);
      ctx.strokeStyle = `rgba(122, 148, 176, ${a2.toFixed(3)})`;
      ctx.lineWidth = 1.5;
      ctx.stroke();
    }
  }

  // Soft Slate-Wash outer halo
  if (active || hit) {
    ctx.beginPath();
    ctx.arc(x, y, radius + 8, 0, Math.PI * 2);
    ctx.fillStyle = hit
      ? "rgba(238, 242, 246, 0.95)"
      : "rgba(195, 208, 222, 0.30)";
    ctx.fill();
  }

  // Main precision ring
  ctx.beginPath();
  ctx.arc(x, y, radius, 0, Math.PI * 2);
  ctx.fillStyle = hit ? "#EEF2F6" : "#FFFFFF";
  ctx.fill();
  ctx.lineWidth = hit ? 2.6 : active ? 2.1 : 1.5;
  ctx.strokeStyle = hit ? "#22303F" : active ? "#7A94B0" : "#C3D0DE";
  ctx.stroke();

  // Center core bullseye
  ctx.beginPath();
  ctx.arc(x, y, hit ? 5.0 : 3.5, 0, Math.PI * 2);
  ctx.fillStyle = hit ? "#22303F" : active ? "#4F6782" : "#A3B6CB";
  ctx.fill();

  if (label) {
    ctx.font = "600 13px 'Geist Mono', monospace";
    ctx.fillStyle = hit ? "#22303F" : "#4F6782";
    ctx.textAlign = "center";
    if (labelBelow) {
      ctx.textBaseline = "top";
      ctx.fillText(label, x, y + radius + 10);
    } else {
      ctx.textBaseline = "bottom";
      ctx.fillText(label, x, y - radius - 9);
    }
  }

  ctx.restore();
}

function drawTracePolyline(ctx, trace, progress, projectFn, opts = {}) {
  const { widthScale = 1.0, alpha = 1.0, haloAlpha = 0.24 } = opts;
  const uMax = clamp01(progress);
  if (uMax <= 0.001) return null;

  const pts = trace.points;
  const n = pts.length;
  const maxIdx = Math.min(n - 1, Math.floor(uMax * (n - 1)));

  // Soft Slate-Wash architectural under-ribbon
  ctx.save();
  ctx.lineCap = "round";
  ctx.lineJoin = "round";
  ctx.beginPath();
  const pStart = projectFn(pts[0].x, pts[0].y);
  ctx.moveTo(pStart.x, pStart.y);
  for (let i = 1; i <= maxIdx; i++) {
    const pt = projectFn(pts[i].x, pts[i].y);
    ctx.lineTo(pt.x, pt.y);
  }
  const head = sampleTrace(trace, uMax);
  const pHead = projectFn(head.x, head.y);
  ctx.lineTo(pHead.x, pHead.y);
  ctx.strokeStyle = `rgba(195, 208, 222, ${(haloAlpha * alpha).toFixed(3)})`;
  ctx.lineWidth = 12 * widthScale;
  ctx.stroke();

  // Segment-by-segment velocity-colored Slate-Blue core
  for (let i = 0; i < maxIdx; i++) {
    const a = projectFn(pts[i].x, pts[i].y);
    const b = projectFn(pts[i + 1].x, pts[i + 1].y);
    const vn = (pts[i].vn + pts[i + 1].vn) * 0.5;
    ctx.beginPath();
    ctx.moveTo(a.x, a.y);
    ctx.lineTo(b.x, b.y);
    ctx.strokeStyle = vnToSlateColor(vn, alpha);
    ctx.lineWidth = vnToStrokeWidth(vn, widthScale);
    ctx.stroke();
  }

  if (maxIdx < n - 1) {
    const prev = projectFn(pts[maxIdx].x, pts[maxIdx].y);
    ctx.beginPath();
    ctx.moveTo(prev.x, prev.y);
    ctx.lineTo(pHead.x, pHead.y);
    ctx.strokeStyle = vnToSlateColor(head.vn, alpha);
    ctx.lineWidth = vnToStrokeWidth(head.vn, widthScale);
    ctx.stroke();
  }
  ctx.restore();

  return { x: pHead.x, y: pHead.y, vn: head.vn, v: head.v || 0 };
}

/**
 * BEAT 1 (0.00s - 4.20s): Split Swiss Blind Test — Frame-0 MID-ACTION Curiosity Hook!
 * Both panes start mid-sweep at t=0.00s using real v4 traces (blind_a_1..3 & blind_b_1..3).
 * At t=2.60s, Cursor B finishes its genuine overshoot + micro-correction and fires crisp tactile click!
 */
export function renderBeat1Pane(ctx, w, h, side, t, opts = {}) {
  const { widthScale = 1.08, cursorScale = 1.15 } = opts;
  ctx.clearRect(0, 0, w, h);
  ctx.fillStyle = "#FFFFFF";
  ctx.fillRect(0, 0, w, h);
  drawGalleryGrid(ctx, w, h, 44, 0.34);

  const prefix = side === "A" ? "blind_a" : "blind_b";
  const tr1 = REAL_V4_TRACES[`${prefix}_1`];
  const tr2 = REAL_V4_TRACES[`${prefix}_2`];
  const tr3 = REAL_V4_TRACES[`${prefix}_3`];

  const padX = Math.max(54, w * 0.085);
  const padY = Math.max(56, h * 0.13);
  const minX = 85;
  const maxX = 895;
  const minY = 85;
  const maxY = 315;
  const availW = w - padX * 2;
  const availH = h - padY * 2;

  const proj = (rx, ry) => ({
    x: padX + ((rx - minX) / (maxX - minX)) * availW,
    y: padY + ((ry - minY) / (maxY - minY)) * availH,
  });

  // Segment schedules — ALREADY MID-BURST AT t=0.00s!
  // Seg 1 is completed before t=0.
  // Seg 2 starts right at u=0.17 (peak burst velocity!) at t=0.00s -> finishes around 0.92s (A) / 0.96s (B)
  const seg2Dur = side === "A" ? 0.92 : 0.96;
  const seg2U = clamp01(0.17 + (t / seg2Dur) * 0.83);

  // Brief natural dwell then Seg 3 sweeps 1.14s -> 2.58s (B clicks cleanly right at t = 2.60s!)
  const seg3Start = side === "A" ? 1.12 : 1.16;
  const seg3End = side === "A" ? 2.52 : 2.59;
  const seg3U = clamp01((t - seg3Start) / (seg3End - seg3Start));

  const n0 = proj(120, 290);
  const n1 = proj(490, 115);
  const n2 = proj(855, 260);
  const n3 = proj(310, 190);

  // Subtle start anchor dot
  ctx.save();
  ctx.beginPath();
  ctx.arc(n0.x, n0.y, 6, 0, Math.PI * 2);
  ctx.fillStyle = "#EEF2F6";
  ctx.fill();
  ctx.lineWidth = 1.6;
  ctx.strokeStyle = "#A3B6CB";
  ctx.stroke();
  ctx.restore();

  // Target nodes — Cursor B fires the hero tactile double-ring click right at t = 2.60s!
  const hit2 = seg2U >= 0.995;
  const hit2Prog = hit2 ? clamp01((t - seg2Dur) / 0.55) : 0;

  const clickTime = side === "B" ? 2.58 : 2.52;
  const hit3 = t >= clickTime;
  const hit3Prog = hit3
    ? (side === "B" ? clamp01((t - 2.57) / 0.85) : 1.0)
    : 0;

  drawTargetNode(ctx, n1.x, n1.y, {
    radius: 17,
    hit: true,
    hitProgress: 1,
    label: "01",
  });

  drawTargetNode(ctx, n2.x, n2.y, {
    radius: 17,
    active: seg2U < 1,
    hit: hit2,
    hitProgress: hit2Prog,
    label: "02",
    labelBelow: true,
  });

  drawTargetNode(ctx, n3.x, n3.y, {
    radius: side === "B" && hit3 ? 21 : 19,
    active: seg3U > 0 && !hit3,
    hit: hit3,
    hitProgress: hit3Prog,
    label: "03",
    labelBelow: true,
    doubleRipple: side === "B",
  });

  // Draw completed Seg 1
  drawTracePolyline(ctx, tr1, 1.0, proj, { widthScale, alpha: 0.72, haloAlpha: 0.16 });

  // Draw Seg 2
  const head2 = drawTracePolyline(ctx, tr2, seg2U, proj, {
    widthScale,
    alpha: seg3U > 0 ? 0.82 : 1.0,
    haloAlpha: 0.22,
  });

  // Draw Seg 3
  let curPos = head2;
  if (seg3U > 0) {
    const head3 = drawTracePolyline(ctx, tr3, seg3U, proj, {
      widthScale: widthScale * 1.06,
      alpha: 1.0,
      haloAlpha: 0.28,
    });
    if (head3) curPos = head3;
  }

  // Subtle deterministic micro-hover settle after click
  let cx = curPos ? curPos.x : n3.x;
  let cy = curPos ? curPos.y : n3.y;
  let speedPx = curPos ? Math.round(curPos.v) : 0;

  if (t >= seg3End) {
    const dt = t - seg3End;
    cx += Math.sin(dt * 3.1 + (side === "A" ? 0.4 : 1.9)) * 0.55;
    cy += Math.cos(dt * 2.4 + (side === "A" ? 1.1 : 0.2)) * 0.45;
    speedPx = 0;
  }

  const pressed = side === "B"
    ? (t >= 2.59 && t <= 2.74)
    : (t >= 2.52 && t <= 2.60);

  drawPrecisionCursor(ctx, cx, cy, {
    fill: side === "A" ? "#0A0A0B" : "#22303F",
    stroke: "#FFFFFF",
    scale: cursorScale,
    pressed,
  });

  // Clean subtle corner telemetry velocity readout (pure px/s, zero jargon)
  ctx.save();
  const badgeW = 148;
  const badgeH = 30;
  const bx = w - badgeW - 22;
  const by = h - badgeH - 20;
  drawRoundedRectPath(ctx, bx, by, badgeW, badgeH, 8);
  ctx.fillStyle = "rgba(252, 252, 252, 0.94)";
  ctx.fill();
  ctx.lineWidth = 1;
  ctx.strokeStyle = hit3 && side === "B" ? "#4F6782" : "#E4E4E7";
  ctx.stroke();

  ctx.font = "600 12px 'Geist Mono', monospace";
  ctx.fillStyle = hit3 && side === "B" ? "#22303F" : "#4F6782";
  ctx.textAlign = "right";
  ctx.textBaseline = "middle";
  const speedText = hit3
    ? (side === "B" ? "CLICK LOCKED" : "SETTLED")
    : `${speedPx.toLocaleString("en-US")} px/s`;
  ctx.fillText(speedText, bx + badgeW - 12, by + badgeH * 0.5 + 0.5);
  ctx.restore();

  return { clicked: hit3 };
}

/**
 * BEAT 2 (4.20s - 7.40s): Architectural Zoom — Lifeless flat grey BOT MACROS line
 * vs organic velocity-colored Slate-Blue OS cursor gliding cleanly onto Upload Queue!
 * Exact tactile click at global t = 6.40s (localT = 2.20s).
 */
export function renderBeat2Stage(ctx, w, h, globalT, opts = {}) {
  const { isVertical = false } = opts;
  const localT = Math.max(0, globalT - 4.20);
  ctx.clearRect(0, 0, w, h);
  ctx.fillStyle = "#FFFFFF";
  ctx.fillRect(0, 0, w, h);
  drawGalleryGrid(ctx, w, h, 44, 0.34);

  // Geometric coordinates for start point, bot macro flat rail, and Upload Queue pill button
  const startX = isVertical ? w * 0.13 : w * 0.11;
  const startY = isVertical ? h * 0.66 : h * 0.68;

  const btnW = isVertical ? 286 : 272;
  const btnH = isVertical ? 76 : 72;
  const btnCX = isVertical ? w * 0.72 : w * 0.78;
  const btnCY = isVertical ? h * 0.36 : h * 0.42;
  const btnX = btnCX - btnW * 0.5;
  const btnY = btnCY - btnH * 0.5;

  // 1. Stiff Flat Grey BOT MACROS reference line (lifeless straight segment + uniform dots)
  const botStartX = startX;
  const botStartY = isVertical ? h * 0.20 : h * 0.21;
  const botEndX = isVertical ? w * 0.84 : w * 0.82;
  const botEndY = botStartY;
  const botProgress = clamp01((localT - 0.15) / 1.45);
  const botCurX = lerp(botStartX, botEndX, botProgress);

  ctx.save();
  // Faint dashed reference guide track
  ctx.setLineDash([5, 7]);
  ctx.beginPath();
  ctx.moveTo(botStartX, botStartY);
  ctx.lineTo(botEndX, botEndY);
  ctx.strokeStyle = "#E4E4E7";
  ctx.lineWidth = 2;
  ctx.stroke();
  ctx.setLineDash([]);

  // Rigid flat grey bot stroke
  ctx.beginPath();
  ctx.moveTo(botStartX, botStartY);
  ctx.lineTo(botCurX, botStartY);
  ctx.strokeStyle = "#C4C4CA";
  ctx.lineWidth = 3.2;
  ctx.stroke();

  // Uniform robotic equal-spaced tick dots along bot line
  const botTicks = 12;
  for (let i = 0; i <= botTicks; i++) {
    const f = i / botTicks;
    if (f > botProgress) break;
    const tx = lerp(botStartX, botEndX, f);
    ctx.beginPath();
    ctx.arc(tx, botStartY, 3.0, 0, Math.PI * 2);
    ctx.fillStyle = "#B4B4BC";
    ctx.fill();
  }

  // Lifeless hollow grey square pointer at bot tip
  ctx.fillStyle = "#F4F4F5";
  ctx.strokeStyle = "#9B9BA1";
  ctx.lineWidth = 1.8;
  ctx.fillRect(botCurX - 6, botStartY - 6, 12, 12);
  ctx.strokeRect(botCurX - 6, botStartY - 6, 12, 12);

  // Label: BOT MACROS (clean legible neutral grey)
  ctx.font = "600 14px 'Geist Mono', monospace";
  ctx.fillStyle = "#6C6C72";
  ctx.textAlign = "left";
  ctx.textBaseline = "bottom";
  ctx.fillText("BOT MACROS  ·  CONSTANT VELOCITY", botStartX, botStartY - 14);
  ctx.restore();

  // 2. Crisp Upload Queue Apple/Linear Hardware Pill Button
  const clicked = globalT >= 6.40;
  const pressAnim = globalT >= 6.40 && globalT <= 6.55;
  const rippleProg = clicked ? clamp01((globalT - 6.40) / 0.85) : 0;
  const btnScale = pressAnim ? 0.965 : 1.0;

  // Expanding concentric Slate-Blue click ripples behind button
  if (clicked && rippleProg > 0 && rippleProg < 1) {
    const e1 = easeOutCubic(rippleProg);
    const pad1 = 6 + e1 * 42;
    ctx.save();
    drawRoundedRectPath(ctx, btnX - pad1, btnY - pad1 * 0.72, btnW + pad1 * 2, btnH + pad1 * 1.44, 24 + pad1 * 0.4);
    ctx.strokeStyle = `rgba(34, 48, 63, ${((1 - e1) * 0.48).toFixed(3)})`;
    ctx.lineWidth = 2.4;
    ctx.stroke();

    const e2 = easeOutCubic(clamp01((rippleProg - 0.1) / 0.9));
    const pad2 = 10 + e2 * 68;
    drawRoundedRectPath(ctx, btnX - pad2, btnY - pad2 * 0.72, btnW + pad2 * 2, btnH + pad2 * 1.44, 28 + pad2 * 0.4);
    ctx.strokeStyle = `rgba(122, 148, 176, ${((1 - e2) * 0.28).toFixed(3)})`;
    ctx.lineWidth = 1.5;
    ctx.stroke();
    ctx.restore();
  }

  ctx.save();
  ctx.translate(btnCX, btnCY);
  ctx.scale(btnScale, btnScale);
  ctx.translate(-btnCX, -btnCY);

  // Soft architectural elevation shadow
  ctx.shadowColor = clicked ? "rgba(34, 48, 63, 0.24)" : "rgba(34, 48, 63, 0.10)";
  ctx.shadowBlur = clicked ? 32 : 20;
  ctx.shadowOffsetX = 0;
  ctx.shadowOffsetY = clicked ? 12 : 8;

  drawRoundedRectPath(ctx, btnX, btnY, btnW, btnH, 18);
  ctx.fillStyle = clicked ? "#22303F" : "#FFFFFF";
  ctx.fill();

  ctx.shadowColor = "transparent";
  ctx.lineWidth = clicked ? 2.0 : 1.6;
  ctx.strokeStyle = clicked ? "#22303F" : "#C3D0DE";
  ctx.stroke();

  // Crisp Lucide-style vector icon inside button (upload arrow -> check when clicked)
  const ix = btnX + 34;
  const iy = btnCY;
  ctx.strokeStyle = clicked ? "#FFFFFF" : "#22303F";
  ctx.lineWidth = 2.2;
  ctx.lineCap = "round";
  ctx.lineJoin = "round";
  ctx.beginPath();
  if (clicked) {
    ctx.moveTo(ix - 8, iy + 1);
    ctx.lineTo(ix - 2, iy + 7);
    ctx.lineTo(ix + 9, iy - 6);
  } else {
    ctx.moveTo(ix, iy + 7);
    ctx.lineTo(ix, iy - 7);
    ctx.moveTo(ix - 6, iy - 1);
    ctx.lineTo(ix, iy - 7);
    ctx.lineTo(ix + 6, iy - 1);
    ctx.moveTo(ix - 8, iy + 9);
    ctx.lineTo(ix + 8, iy + 9);
  }
  ctx.stroke();

  // Button text
  ctx.font = "600 22px 'Inter', sans-serif";
  ctx.fillStyle = clicked ? "#FFFFFF" : "#0A0A0B";
  ctx.textAlign = "left";
  ctx.textBaseline = "middle";
  ctx.fillText("Upload Queue", btnX + 60, btnCY + 1);

  // Subtle status dot on button right edge
  ctx.beginPath();
  ctx.arc(btnX + btnW - 26, btnCY, 4.5, 0, Math.PI * 2);
  ctx.fillStyle = clicked ? "#C3D0DE" : "#7A94B0";
  ctx.fill();
  ctx.restore();

  // 3. Hero Organic Human Kinematics Trajectory (real film01_ours mapped cleanly onto Upload Queue!)
  const tr = REAL_V4_TRACES.film01_ours;
  const moveStart = 4.42;
  const moveEnd = 6.34;
  const uMove = clamp01((globalT - moveStart) / (moveEnd - moveStart));

  // Target landing inside right-center of Upload Queue pill
  const targetX = btnCX + 26;
  const targetY = btnCY + 6;
  const bowScale = isVertical ? 1.85 : 1.55;

  // Start anchor
  ctx.save();
  ctx.beginPath();
  ctx.arc(startX, startY, 7, 0, Math.PI * 2);
  ctx.fillStyle = "#EEF2F6";
  ctx.fill();
  ctx.lineWidth = 2;
  ctx.strokeStyle = "#4F6782";
  ctx.stroke();

  ctx.font = "600 14px 'Geist Mono', monospace";
  ctx.fillStyle = "#22303F";
  ctx.textAlign = "left";
  ctx.textBaseline = "top";
  ctx.fillText("HUMAN KINEMATICS  ·  OS CURSOR", startX, startY + 18);
  ctx.restore();

  // Draw velocity-colored organic curve
  const steps = 140;
  const maxStep = Math.floor(uMove * steps);
  if (maxStep >= 1) {
    ctx.save();
    ctx.lineCap = "round";
    ctx.lineJoin = "round";

    // Soft Slate-Wash architectural under-ribbon
    ctx.beginPath();
    const p0 = mapTraceEndpoints(tr, startX, startY, targetX, targetY, 0, bowScale);
    ctx.moveTo(p0.x, p0.y);
    for (let i = 1; i <= maxStep; i++) {
      const pi = mapTraceEndpoints(tr, startX, startY, targetX, targetY, i / steps, bowScale);
      ctx.lineTo(pi.x, pi.y);
    }
    const pCur = mapTraceEndpoints(tr, startX, startY, targetX, targetY, uMove, bowScale);
    ctx.lineTo(pCur.x, pCur.y);
    ctx.strokeStyle = "rgba(195, 208, 222, 0.34)";
    ctx.lineWidth = 16;
    ctx.stroke();

    // Velocity-colored Slate-Blue core
    for (let i = 0; i < maxStep; i++) {
      const a = mapTraceEndpoints(tr, startX, startY, targetX, targetY, i / steps, bowScale);
      const b = mapTraceEndpoints(tr, startX, startY, targetX, targetY, (i + 1) / steps, bowScale);
      const vn = (a.vn + b.vn) * 0.5;
      ctx.beginPath();
      ctx.moveTo(a.x, a.y);
      ctx.lineTo(b.x, b.y);
      ctx.strokeStyle = vnToSlateColor(vn, 1.0);
      ctx.lineWidth = vnToStrokeWidth(vn, 1.25);
      ctx.stroke();
    }
    ctx.restore();
  }

  const head = mapTraceEndpoints(tr, startX, startY, targetX, targetY, uMove, bowScale);

  // Subtle click pulse ring right around cursor tip on click
  if (clicked && rippleProg < 0.7) {
    const e = easeOutCubic(rippleProg / 0.7);
    ctx.save();
    ctx.beginPath();
    ctx.arc(targetX, targetY, 8 + e * 34, 0, Math.PI * 2);
    ctx.strokeStyle = `rgba(255, 255, 255, ${((1 - e) * 0.75).toFixed(3)})`;
    ctx.lineWidth = 2.0;
    ctx.stroke();
    ctx.restore();
  }

  drawPrecisionCursor(ctx, head.x, head.y, {
    fill: "#0A0A0B",
    stroke: "#FFFFFF",
    scale: isVertical ? 1.38 : 1.32,
    pressed: pressAnim,
  });
}

/**
 * Compute organic human typing state at global time t for Beat 3 ("Episode 14 — Cut").
 */
export function computeBeat3TypingState(globalT) {
  let text = "";
  let typedCount = 0;
  for (let i = 0; i < KEYSTROKE_EVENTS.length; i++) {
    if (globalT >= KEYSTROKE_EVENTS[i].t) {
      text += KEYSTROKE_EVENTS[i].ch;
      typedCount = i + 1;
    }
  }
  const typingActive = globalT >= 8.15 && globalT <= 10.22;
  // Crisp deterministic blink only while waiting before typing; solid while actively typing
  const caretOn = typingActive
    ? (globalT < 8.40 ? (Math.floor(globalT * 2.2) % 2 === 0) : true)
    : false;
  return { text, typedCount, typingActive, caretOn };
}

/**
 * BEAT 3 (7.40s - 11.80s): Precision OS Cursor overlay sweeping from Title Input -> Upload button
 * using genuine v4 trace (blind_a_2), clicking at exact t = 10.60s!
 */
export function renderBeat3CursorOverlay(ctx, w, h, globalT, coords) {
  ctx.clearRect(0, 0, w, h);
  if (globalT < 7.35 || globalT > 11.85) return;

  const { inputParkX, inputParkY, uploadBtnX, uploadBtnY, scale = 1.25 } = coords;
  const trEnter = REAL_V4_TRACES.blind_b_1;
  const trMove = REAL_V4_TRACES.blind_a_2;

  const entryStartX = inputParkX - 240;
  const entryStartY = inputParkY + 130;

  let cx = inputParkX;
  let cy = inputParkY;
  let pressed = false;

  if (globalT < 8.32) {
    // Smooth entry glide into Title field area
    const u = clamp01((globalT - 7.52) / 0.74);
    const p = mapTraceEndpoints(trEnter, entryStartX, entryStartY, inputParkX, inputParkY, u, 0.85);
    cx = p.x;
    cy = p.y;
  } else if (globalT < 10.12) {
    // Calm natural hand rest beside input box during organic typing
    const dt = globalT - 8.32;
    cx = inputParkX + Math.sin(dt * 2.1) * 1.1;
    cy = inputParkY + Math.cos(dt * 1.7) * 0.9;
  } else {
    // Organic arc from input field directly onto Upload button center (10.12s -> 10.58s)
    const u = clamp01((globalT - 10.12) / 0.45);
    const steps = 90;
    const maxStep = Math.floor(u * steps);

    // Trail fades gently after click settles
    const trailFade = globalT > 10.75 ? clamp01(1 - (globalT - 10.75) / 0.65) : 1.0;

    if (maxStep >= 1 && trailFade > 0.01) {
      ctx.save();
      ctx.lineCap = "round";
      ctx.lineJoin = "round";
      for (let i = 0; i < maxStep; i++) {
        const a = mapTraceEndpoints(trMove, inputParkX, inputParkY, uploadBtnX, uploadBtnY, i / steps, 1.35);
        const b = mapTraceEndpoints(trMove, inputParkX, inputParkY, uploadBtnX, uploadBtnY, (i + 1) / steps, 1.35);
        const vn = (a.vn + b.vn) * 0.5;
        ctx.beginPath();
        ctx.moveTo(a.x, a.y);
        ctx.lineTo(b.x, b.y);
        ctx.strokeStyle = vnToSlateColor(vn, 0.88 * trailFade);
        ctx.lineWidth = vnToStrokeWidth(vn, 0.95);
        ctx.stroke();
      }
      ctx.restore();
    }

    const head = mapTraceEndpoints(trMove, inputParkX, inputParkY, uploadBtnX, uploadBtnY, u, 1.35);
    cx = head.x;
    cy = head.y;
    pressed = globalT >= 10.60 && globalT <= 10.74;
  }

  // Click ripple right at Upload button at t = 10.60s
  if (globalT >= 10.60 && globalT < 11.40) {
    const p = clamp01((globalT - 10.60) / 0.72);
    const e = easeOutCubic(p);
    ctx.save();
    ctx.beginPath();
    ctx.arc(uploadBtnX, uploadBtnY, 10 + e * 52, 0, Math.PI * 2);
    ctx.strokeStyle = `rgba(79, 103, 130, ${((1 - e) * 0.65).toFixed(3)})`;
    ctx.lineWidth = 2.4;
    ctx.stroke();
    ctx.restore();
  }

  drawPrecisionCursor(ctx, cx, cy, {
    fill: "#0A0A0B",
    stroke: "#FFFFFF",
    scale,
    pressed,
  });
}

/**
 * BEAT 5 (14.80s - 18.00s): Fine architectural speed-colored cursor arc drawing a subtle halo
 * above the "Free Public Drop." lockup!
 */
export function renderBeat5Halo(ctx, w, h, globalT, opts = {}) {
  const { isVertical = false } = opts;
  ctx.clearRect(0, 0, w, h);
  const localT = Math.max(0, globalT - 14.80);

  const cx = w * 0.5;
  const arcSpan = isVertical ? w * 0.72 : w * 0.44;
  const startX = cx - arcSpan * 0.5;
  const endX = cx + arcSpan * 0.5;
  const baseY = h * 0.76;

  // Delicate architectural concentric circular halo guide lines (gallery hairline)
  ctx.save();
  const haloR = isVertical ? 260 : 320;
  const haloCY = baseY + haloR * 0.68;

  ctx.beginPath();
  ctx.arc(cx, haloCY, haloR, Math.PI * 1.18, Math.PI * 1.82);
  ctx.strokeStyle = "rgba(195, 208, 222, 0.55)";
  ctx.lineWidth = 1.2;
  ctx.stroke();

  ctx.beginPath();
  ctx.arc(cx, haloCY, haloR + 22, Math.PI * 1.24, Math.PI * 1.76);
  ctx.strokeStyle = "rgba(228, 228, 231, 0.80)";
  ctx.lineWidth = 1.0;
  ctx.stroke();

  // Start & end precision nodes
  ctx.beginPath();
  ctx.arc(startX, baseY, 4.5, 0, Math.PI * 2);
  ctx.fillStyle = "#C3D0DE";
  ctx.fill();

  const uArc = clamp01(localT / 1.05);
  const settled = uArc >= 0.995;
  const settleProg = settled ? clamp01((localT - 1.05) / 0.85) : 0;

  drawTargetNode(ctx, endX, baseY, {
    radius: 13,
    active: !settled,
    hit: settled,
    hitProgress: settleProg,
  });

  // Real v4 velocity-colored arc crowning the lockup (positive bowScale = upward crown!)
  const tr = REAL_V4_TRACES.film01_ours;
  const bowScale = isVertical ? 2.45 : 2.15;
  const steps = 130;
  const maxStep = Math.floor(uArc * steps);

  if (maxStep >= 1) {
    ctx.lineCap = "round";
    ctx.lineJoin = "round";

    // Soft Slate-Wash under-halo
    ctx.beginPath();
    const p0 = mapTraceEndpoints(tr, startX, baseY, endX, baseY, 0, bowScale);
    ctx.moveTo(p0.x, p0.y);
    for (let i = 1; i <= maxStep; i++) {
      const pi = mapTraceEndpoints(tr, startX, baseY, endX, baseY, i / steps, bowScale);
      ctx.lineTo(pi.x, pi.y);
    }
    const pHead = mapTraceEndpoints(tr, startX, baseY, endX, baseY, uArc, bowScale);
    ctx.lineTo(pHead.x, pHead.y);
    ctx.strokeStyle = "rgba(195, 208, 222, 0.28)";
    ctx.lineWidth = 13;
    ctx.stroke();

    // Crisp velocity-colored Slate-Blue sweep
    for (let i = 0; i < maxStep; i++) {
      const a = mapTraceEndpoints(tr, startX, baseY, endX, baseY, i / steps, bowScale);
      const b = mapTraceEndpoints(tr, startX, baseY, endX, baseY, (i + 1) / steps, bowScale);
      const vn = (a.vn + b.vn) * 0.5;
      ctx.beginPath();
      ctx.moveTo(a.x, a.y);
      ctx.lineTo(b.x, b.y);
      ctx.strokeStyle = vnToSlateColor(vn, 1.0);
      ctx.lineWidth = vnToStrokeWidth(vn, 0.95);
      ctx.stroke();
    }
  }

  const head = mapTraceEndpoints(tr, startX, baseY, endX, baseY, uArc, bowScale);
  drawPrecisionCursor(ctx, head.x, head.y, {
    fill: "#22303F",
    stroke: "#FFFFFF",
    scale: isVertical ? 1.18 : 1.12,
    pressed: settled && localT >= 1.05 && localT <= 1.18,
  });

  ctx.restore();
}
