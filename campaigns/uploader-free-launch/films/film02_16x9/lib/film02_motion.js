/**
 * Deterministic physics & typing engine for Film 02 (16:9 & 9:16).
 * Pure math from timeline time `t` — zero Math.random(), Date.now(), or timers.
 */

export function clamp(v, lo, hi) {
  return Math.max(lo, Math.min(hi, v));
}

export function clamp01(v) {
  return Math.max(0, Math.min(1, v));
}

export function lerp(a, b, u) {
  return a + (b - a) * u;
}

export function smoothstep(edge0, edge1, x) {
  const u = clamp01((x - edge0) / Math.max(1e-6, edge1 - edge0));
  return u * u * (3 - 2 * u);
}

/**
 * Deterministic PRNG (Mulberry32) for repeatable jitter-bot simulation.
 */
function mulberry32(seed) {
  let a = seed >>> 0;
  return function () {
    a |= 0;
    a = (a + 0x6d2b79f5) | 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

/**
 * Compute 3 speed profiles over normalized move progress u in [0, 1]:
 * - human: smooth asymmetric bell curve peaking ~0.39 inside [0.28..0.50] with subtle terminal micro-correction
 * - jitter: noisy spiky heuristic velocity
 * - robot: flat constant-speed rectangular box
 */
export function buildSpeedProfiles(samples = 160) {
  const rng = mulberry32(202602);
  const human = [];
  const jitter = [];
  const robot = [];

  // Primary ballistic stroke + tiny corrective terminal wave
  function stroke(u, D, mu, sigma, t0) {
    const dt = u - t0;
    if (dt <= 1e-4) return 0;
    const z = (Math.log(dt) - mu) / sigma;
    return (D / (sigma * Math.sqrt(2 * Math.PI) * dt)) * Math.exp(-0.5 * z * z);
  }

  let maxH = 1e-5;
  const rawH = [];
  for (let i = 0; i <= samples; i++) {
    const u = i / samples;
    // Primary ballistic wave peaks cleanly at u ~ 0.37 (dead-center in Human Zone 0.28..0.50)
    // plus tiny realistic corrective deceleration ripple around u ~ 0.80, smoothly landing at 0
    const primary = stroke(u, 0.94, -0.84, 0.36, -0.02);
    const corrective = stroke(u, 0.085, -1.95, 0.28, 0.64);
    const endTaper = 1 - smoothstep(0.9, 1.0, u);
    const v = (primary + corrective) * endTaper;
    rawH.push(v);
    if (v > maxH) maxH = v;
  }

  for (let i = 0; i <= samples; i++) {
    const u = i / samples;
    const vh = clamp01(rawH[i] / maxH);
    human.push({ u, v: vh, pxPerSec: Math.round(vh * 3920) });

    // Flat boxcar robot speed
    let vr = 0.55;
    if (u < 0.015) vr = (u / 0.015) * 0.55;
    else if (u > 0.985) vr = ((1 - u) / 0.015) * 0.55;
    robot.push({ u, v: vr, pxPerSec: Math.round(vr * 3920) });

    // Spiky jitter bot speed
    const env = Math.sin(clamp(u, 0.01, 0.99) * Math.PI);
    const spike =
      0.34 +
      0.38 * Math.abs(Math.sin(u * Math.PI * 13.5 + rng() * 0.6)) +
      0.24 * Math.abs(Math.cos(u * Math.PI * 27.0 + 0.4));
    const vj = u < 0.02 || u > 0.98 ? 0.04 : clamp01(spike * (0.35 + 0.65 * env));
    jitter.push({ u, v: vj, pxPerSec: Math.round(vj * 3920) });
  }

  return { human, jitter, robot };
}

/**
 * Evaluate the 4x microscope cursor position (normalized in lens coordinates)
 * for Scene 2 local time `lt` in [0, 7.0]:
 * - Approaches gently along a natural bowed curve from lower-left into the Upload button
 * - Slight realistic overshoot (~5% past center) around lt = 3.45s
 * - Tiny organic micro-correction back onto button center around lt = 3.45s..4.55s
 * - Subtle physiological hand steadiness micro-tremor around lt = 4.55s..4.98s
 * - Crisp click at lt = 5.00s (global t = 10.50s)
 */
export function evaluateMicroscopePath(lt) {
  // Coordinates in SVG lens space (0..280 x 0..280), button center at (140, 142)
  const cx = 140;
  const cy = 142;

  // Progress of entry into the 4x lens (visible from lt = 1.6s to 5.0s)
  const approachU = smoothstep(1.2, 3.55, lt);
  const overshootU = smoothstep(3.15, 3.65, lt);
  const correctU = smoothstep(3.65, 4.55, lt);
  const settleU = smoothstep(4.55, 5.0, lt);

  // Curved primary approach from bottom-left (20, 232) -> overshoot point (158, 134)
  const p0x = 18;
  const p0y = 236;
  const ctrlx = 76;
  const ctrly = 144;
  const ovx = 158;
  const ovy = 133;

  const inv = 1 - approachU;
  let x = inv * inv * p0x + 2 * inv * approachU * ctrlx + approachU * approachU * ovx;
  let y = inv * inv * p0y + 2 * inv * approachU * ctrly + approachU * approachU * ovy;

  // Micro-correction glide from (158, 133) -> (141, 141) with tiny curved dip
  if (lt > 3.55) {
    const cInv = 1 - correctU;
    const mx = 151;
    const my = 146;
    const tx = cx + 1;
    const ty = cy - 1;
    x = cInv * cInv * ovx + 2 * cInv * correctU * mx + correctU * correctU * tx;
    y = cInv * cInv * ovy + 2 * cInv * correctU * my + correctU * correctU * ty;
  }

  // Subtle organic hand micro-tremor (9-11 Hz physiological steadiness, < 1.6px)
  const tremorAmp = (0.35 + 1.15 * smoothstep(2.2, 4.2, lt)) * (1 - 0.55 * settleU);
  const txOff =
    Math.sin(lt * Math.PI * 2 * 9.3) * 0.65 * tremorAmp +
    Math.cos(lt * Math.PI * 2 * 11.4) * 0.35 * tremorAmp;
  const tyOff =
    Math.cos(lt * Math.PI * 2 * 8.7) * 0.6 * tremorAmp +
    Math.sin(lt * Math.PI * 2 * 10.9) * 0.4 * tremorAmp;

  // Freeze cleanly on button press after click at lt = 5.0s
  const postClick = smoothstep(4.96, 5.06, lt);
  x += txOff * (1 - postClick * 0.85);
  y += tyOff * (1 - postClick * 0.85);

  const clicked = lt >= 5.0;
  const clickAge = Math.max(0, lt - 5.0);

  let phase = "Approaching smoothly";
  if (lt >= 5.0) phase = "Natural Click · Verified";
  else if (lt >= 4.45) phase = "Steady hand settle";
  else if (lt >= 3.55) phase = "Tiny micro-correction";
  else if (lt >= 3.05) phase = "Natural overshoot";

  return { x, y, clicked, clickAge, phase, overshootU, correctU };
}

/**
 * Exact deterministic typing schedule for Film 02 Scene 3 (12.5s - 18.5s).
 * Types "How I Scaled 5 Faceless Channle", pauses 180ms, hits Backspace twice, finishes "els"
 * -> "How I Scaled 5 Faceless Channels".
 * Synced 1:1 with cues.json sfx_key_tap_1..3!
 */
export const TYPING_EVENTS = [
  { t: 12.82, char: "H", iki: 110, kind: "normal", sfx: "sfx_key_tap_1" },
  { t: 12.945, char: "o", iki: 125, kind: "normal", sfx: "sfx_key_tap_2" },
  { t: 13.04, char: "w", iki: 95, kind: "normal", sfx: "sfx_key_tap_1" },
  { t: 13.185, char: " ", iki: 145, kind: "space", sfx: "sfx_key_tap_3" },
  { t: 13.345, char: "I", iki: 160, kind: "normal", sfx: "sfx_key_tap_2" },
  { t: 13.455, char: " ", iki: 110, kind: "space", sfx: "sfx_key_tap_3" },
  { t: 13.635, char: "S", iki: 180, kind: "normal", sfx: "sfx_key_tap_1" },
  { t: 13.745, char: "c", iki: 110, kind: "normal", sfx: "sfx_key_tap_2" },
  { t: 13.83, char: "a", iki: 85, kind: "normal", sfx: "sfx_key_tap_1" },
  { t: 13.945, char: "l", iki: 115, kind: "normal", sfx: "sfx_key_tap_2" },
  { t: 14.035, char: "e", iki: 90, kind: "normal", sfx: "sfx_key_tap_1" },
  { t: 14.13, char: "d", iki: 95, kind: "normal", sfx: "sfx_key_tap_2" },
  { t: 14.27, char: " ", iki: 140, kind: "space", sfx: "sfx_key_tap_3" },
  { t: 14.475, char: "5", iki: 205, kind: "normal", sfx: "sfx_key_tap_1" },
  { t: 14.595, char: " ", iki: 120, kind: "space", sfx: "sfx_key_tap_3" },
  { t: 14.76, char: "F", iki: 165, kind: "normal", sfx: "sfx_key_tap_2" },
  { t: 14.855, char: "a", iki: 95, kind: "normal", sfx: "sfx_key_tap_1" },
  { t: 14.96, char: "c", iki: 105, kind: "normal", sfx: "sfx_key_tap_2" },
  { t: 15.04, char: "e", iki: 80, kind: "normal", sfx: "sfx_key_tap_1" },
  { t: 15.145, char: "l", iki: 105, kind: "normal", sfx: "sfx_key_tap_2" },
  { t: 15.225, char: "e", iki: 80, kind: "normal", sfx: "sfx_key_tap_1" },
  { t: 15.32, char: "s", iki: 95, kind: "normal", sfx: "sfx_key_tap_2" },
  { t: 15.405, char: "s", iki: 85, kind: "normal", sfx: "sfx_key_tap_2" },
  { t: 15.535, char: " ", iki: 130, kind: "space", sfx: "sfx_key_tap_3" },
  { t: 15.7, char: "C", iki: 165, kind: "normal", sfx: "sfx_key_tap_1" },
  { t: 15.795, char: "h", iki: 95, kind: "normal", sfx: "sfx_key_tap_2" },
  { t: 15.885, char: "a", iki: 90, kind: "normal", sfx: "sfx_key_tap_1" },
  { t: 15.98, char: "n", iki: 95, kind: "normal", sfx: "sfx_key_tap_2" },
  { t: 16.07, char: "n", iki: 90, kind: "normal", sfx: "sfx_key_tap_2" },
  { t: 16.155, char: "l", iki: 85, kind: "typo", sfx: "sfx_key_tap_1" },
  { t: 16.245, char: "e", iki: 90, kind: "typo", sfx: "sfx_key_tap_2" },
  // 180ms natural realization pause (16.245 -> 16.425)
  { t: 16.425, char: "BS", iki: 180, kind: "bs", sfx: "sfx_key_tap_3" },
  { t: 16.575, char: "BS", iki: 150, kind: "bs", sfx: "sfx_key_tap_3" },
  { t: 16.745, char: "e", iki: 170, kind: "fix", sfx: "sfx_key_tap_1" },
  { t: 16.855, char: "l", iki: 110, kind: "fix", sfx: "sfx_key_tap_2" },
  { t: 16.96, char: "s", iki: 105, kind: "fix", sfx: "sfx_key_tap_1" },
];

export function evaluateTypingState(globalT) {
  let text = "";
  let firedCount = 0;
  let lastEvent = null;

  for (let i = 0; i < TYPING_EVENTS.length; i++) {
    const ev = TYPING_EVENTS[i];
    if (globalT >= ev.t) {
      firedCount++;
      lastEvent = ev;
      if (ev.char === "BS") {
        text = text.slice(0, -1);
      } else {
        text += ev.char;
      }
    }
  }

  const inTypoWindow = globalT >= 16.155 && globalT < 16.575;
  const inPauseWindow = globalT >= 16.245 && globalT < 16.425;
  const inBsWindow = globalT >= 16.425 && globalT < 16.745;
  const isComplete = globalT >= 16.96;

  // Split normal prefix vs amber typo highlight if currently showing "Channle" or "Channl"
  let cleanPrefix = text;
  let typoTail = "";
  if (inTypoWindow && text.startsWith("How I Scaled 5 Faceless Chann")) {
    cleanPrefix = "How I Scaled 5 Faceless Chann";
    typoTail = text.slice(cleanPrefix.length);
  }

  let statusText = "Typing organically...";
  let statusKind = "slate";
  if (isComplete) {
    statusText = "Natural rhythm confirmed";
    statusKind = "ok";
  } else if (inBsWindow) {
    statusText = "Backspace x2 · Self-corrected";
    statusKind = "warn";
  } else if (inPauseWindow) {
    statusText = "180 ms natural pause · Caught typo";
    statusKind = "warn";
  } else if (inTypoWindow) {
    statusText = "Natural typo detected";
    statusKind = "warn";
  }

  return {
    text,
    cleanPrefix,
    typoTail,
    firedCount,
    lastEvent,
    inTypoWindow,
    inPauseWindow,
    inBsWindow,
    isComplete,
    statusText,
    statusKind,
    charCount: text.length,
  };
}
