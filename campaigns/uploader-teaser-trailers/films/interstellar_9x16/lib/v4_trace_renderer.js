/**
 * v4_trace_renderer.js
 * Deterministic SVG renderer for real Python `human-kinematics` v4 mouse traces.
 *
 * STRICT PALETTE: Pure TubeAPI Slate Blue velocity heat ramp ONLY:
 *   vn = 0.00 (slow / braking):  #C3D0DE (195, 208, 222)
 *   vn = 0.45 (mid-glide):       #7A94B0 (122, 148, 176)
 *   vn = 0.78+ (burst speed):    #22303F (34, 48, 63)
 * Zero red, zero yellow, zero green, zero neon, zero cyan.
 */

const SVG_NS = "http://www.w3.org/2000/svg";

export function clamp(v, lo, hi) {
  return Math.max(lo, Math.min(hi, v));
}

export function clamp01(v) {
  return clamp(v, 0, 1);
}

export function lerp(a, b, t) {
  return a + (b - a) * t;
}

/**
 * Sample pure TubeAPI Slate Blue velocity color for normalized speed vn in [0, 1].
 */
export function sampleSlateRgb(vn) {
  const v = clamp01(vn);
  let r;
  let g;
  let b;
  if (v < 0.35) {
    const u = v / 0.35;
    r = lerp(195, 122, u);
    g = lerp(208, 148, u);
    b = lerp(222, 176, u);
  } else if (v < 0.72) {
    const u = (v - 0.35) / 0.37;
    r = lerp(122, 79, u);
    g = lerp(148, 103, u);
    b = lerp(176, 130, u);
  } else {
    const u = (v - 0.72) / 0.28;
    r = lerp(79, 34, u);
    g = lerp(103, 48, u);
    b = lerp(130, 63, u);
  }
  return `rgb(${Math.round(r)},${Math.round(g)},${Math.round(b)})`;
}

export function sampleSlateWidth(vn, minW = 3.5, maxW = 7.4) {
  return lerp(minW, maxW, Math.pow(clamp01(vn), 0.78));
}

/**
 * Affine-map a single real v4 trace from its source start->end onto target (x0,y0)->(x1,y1),
 * preserving 100% genuine lateral bow, tremor, acceleration curve, and Meyer submovement.
 */
export function mapTraceSegment(traceObj, x0, y0, x1, y1, bowGain = 1.0) {
  const [sx0, sy0] = traceObj.start;
  const [sx1, sy1] = traceObj.end;
  const sdx = sx1 - sx0;
  const sdy = sy1 - sy0;
  const sLen = Math.hypot(sdx, sdy) || 1;
  const sux = sdx / sLen;
  const suy = sdy / sLen;
  const snx = -suy;
  const sny = sux;

  const tdx = x1 - x0;
  const tdy = y1 - y0;
  const tLen = Math.hypot(tdx, tdy) || 1;
  const tux = tdx / tLen;
  const tuy = tdy / tLen;
  const tnx = -tuy;
  const tny = tux;

  const pts = [];
  const raw = traceObj.points;
  for (let i = 0; i < raw.length; i++) {
    const [u, rx, ry, vn] = raw[i];
    const vx = rx - sx0;
    const vy = ry - sy0;
    const along = (vx * sux + vy * suy) / sLen;
    const lat = ((vx * snx + vy * sny) / sLen) * bowGain;
    const px = x0 + along * tLen * tux + lat * tLen * tnx;
    const py = y0 + along * tLen * tuy + lat * tLen * tny;
    pts.push({ u, x: px, y: py, vn });
  }
  return pts;
}

/**
 * Map a multi-hop sequence of real v4 traces directly in their native coordinate frame
 * scaled cleanly into a target viewport rectangle [padX, padY, width, height].
 */
export function mapMultiHopTraces(traceList, box) {
  // Compute source bounding range across nominal [90..900] x [85..325]
  const srcMinX = box.srcMinX ?? 80;
  const srcMaxX = box.srcMaxX ?? 900;
  const srcMinY = box.srcMinY ?? 85;
  const srcMaxY = box.srcMaxY ?? 325;

  const mapPt = (rx, ry) => ({
    x: box.x + ((rx - srcMinX) / (srcMaxX - srcMinX)) * box.w,
    y: box.y + ((ry - srcMinY) / (srcMaxY - srcMinY)) * box.h,
  });

  const legs = [];
  for (let l = 0; l < traceList.length; l++) {
    const tr = traceList[l];
    const pts = [];
    for (let i = 0; i < tr.points.length; i++) {
      const [u, rx, ry, vn] = tr.points[i];
      const p = mapPt(rx, ry);
      pts.push({ u, x: p.x, y: p.y, vn });
    }
    const startP = mapPt(tr.start[0], tr.start[1]);
    const endP = mapPt(tr.end[0], tr.end[1]);
    legs.push({ pts, start: startP, end: endP });
  }
  return legs;
}

/**
 * Create pre-built SVG velocity-colored <line> segments inside a <g> element.
 */
export function buildHeatSegments(groupEl, pts, minW = 3.6, maxW = 7.6) {
  const segs = [];
  for (let i = 0; i < pts.length - 1; i++) {
    const a = pts[i];
    const b = pts[i + 1];
    const vnMid = 0.5 * (a.vn + b.vn);
    const line = document.createElementNS(SVG_NS, "line");
    line.setAttribute("x1", a.x.toFixed(1));
    line.setAttribute("y1", a.y.toFixed(1));
    line.setAttribute("x2", b.x.toFixed(1));
    line.setAttribute("y2", b.y.toFixed(1));
    line.setAttribute("stroke", sampleSlateRgb(vnMid));
    line.setAttribute("stroke-width", sampleSlateWidth(vnMid, minW, maxW).toFixed(2));
    line.setAttribute("stroke-linecap", "round");
    line.setAttribute("opacity", "0");
    groupEl.appendChild(line);
    segs.push(line);
  }
  return segs;
}

/**
 * Update visibility of heat segments up to progress fraction [0, 1] and return interpolated tip.
 */
export function updateHeatSegments(segs, pts, frac, baseOpacity = 1.0, fadeTail = false) {
  const f = clamp01(frac);
  const total = segs.length;
  const exactPos = f * (pts.length - 1);
  const maxSeg = f <= 0.0005 ? -1 : Math.min(total - 1, Math.floor(exactPos));

  for (let i = 0; i < total; i++) {
    if (i <= maxSeg) {
      let op = baseOpacity;
      if (fadeTail && maxSeg > 12) {
        const age = (maxSeg - i) / Math.max(1, maxSeg);
        op = baseOpacity * lerp(1.0, 0.36, age);
      }
      segs[i].setAttribute("opacity", op.toFixed(3));
    } else {
      segs[i].setAttribute("opacity", "0");
    }
  }

  const idx0 = clamp(Math.floor(exactPos), 0, pts.length - 1);
  const idx1 = clamp(idx0 + 1, 0, pts.length - 1);
  const sub = exactPos - idx0;
  const p0 = pts[idx0];
  const p1 = pts[idx1];
  return {
    x: lerp(p0.x, p1.x, sub),
    y: lerp(p0.y, p1.y, sub),
    vn: lerp(p0.vn, p1.vn, sub),
  };
}

/**
 * Build a sliced SVG polyline path string up to progress fraction [0, 1].
 */
export function slicePolyline(pts, frac) {
  const f = clamp01(frac);
  if (f <= 0.0005) return { d: "", tip: pts[0] };
  const exactPos = f * (pts.length - 1);
  const n = Math.min(pts.length - 1, Math.floor(exactPos));
  let d = `M ${pts[0].x.toFixed(1)} ${pts[0].y.toFixed(1)}`;
  for (let i = 1; i <= n; i++) {
    d += ` L ${pts[i].x.toFixed(1)} ${pts[i].y.toFixed(1)}`;
  }
  const idx1 = clamp(n + 1, 0, pts.length - 1);
  const sub = exactPos - n;
  const tx = lerp(pts[n].x, pts[idx1].x, sub);
  const ty = lerp(pts[n].y, pts[idx1].y, sub);
  d += ` L ${tx.toFixed(1)} ${ty.toFixed(1)}`;
  return { d, tip: { x: tx, y: ty, vn: lerp(pts[n].vn, pts[idx1].vn, sub) } };
}
