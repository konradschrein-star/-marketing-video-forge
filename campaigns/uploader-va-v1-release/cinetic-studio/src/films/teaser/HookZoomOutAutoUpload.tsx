// Uploader VA Teaser Blitz — 60fps Zero-Jitter GPU Zoom-Out into REAL YouTube Studio Autonomous Upload
// Built to Rule §49-50:
//   - 60fps pure GPU compositing: `transform: translate3d(x, y, 0.01px) scale3d(s, s, 1)` + `willChange: 'transform'`
//     (ZERO CSS layout width/height zoom animation, ZERO Skia 4-level MSAA SVG stepping!)
//   - 2D `<canvas>` layer for the biological Sigma-Lognormal cursor velocity trail.
//   - Pixel-authentic YouTube Studio Upload modal (`studio.youtube.com`, red YouTube Studio mark, 4-step stepper
//     Details -> Video elements -> Checks -> Visibility, real video preview card with youtu.be link & HD check footer,
//     iconic Next -> Schedule button) + crisp mobile-readable Uploader VA local status bar.
import React, { useLayoutEffect, useRef } from 'react';
import { AbsoluteFill, Img, Loop, OffthreadVideo, staticFile, useCurrentFrame } from 'remotion';
import { clamp, Cues, ease, fonts, Music, settle, softShadow, type Cue } from '../../kit';

const lerp = (a: number, b: number, t: number) => a + (b - a) * t;

// Authentic YouTube Studio light-mode + SCS Obsidian tokens (zero purple/indigo!)
const YT_RED = '#FF0000';
const YT_BLUE = '#065FD4';
const YT_BG = '#F9F9F9';
const YT_CARD = '#FFFFFF';
const YT_BORDER = '#E0E0E0';
const YT_INK = '#0F0F0F';
const YT_MUTED = '#606060';
const YT_SUBTLE = '#F2F2F2';

const SCS_DARK = '#08090A';
const SCS_INK = '#F7F7F8';
const SCS_ACCENT = '#7A94B0';
const SCS_OK = '#1E653A';
const SCS_OK_BRIGHT = '#76BE8A';

export interface HookZoomConfig {
  videoSrc: string;
  loopFrames: number;
  musicSrc: string;
  musicStartFrom: number;
  zoomStartF: number; // exact splash impact frame @ 60fps!
  fileName: string;
  videoUrl: string;
  typedTitle: string;
  typedDesc: string;
  durationBadge: string;
  endHeadline1: string;
  endHeadline2: string;
}

// 1.18x sped-up, 1080x1920 Lanczos-sharpened 60fps hooks -> razor-snappy payoff!
export const ROPE_CFG: HookZoomConfig = {
  videoSrc: 'teaser_blitz/rope_zoom_hook_60.mp4',
  loopFrames: 400, // ~6.67s clean loop inside YouTube Studio preview
  musicSrc: 'music/beating_break_130.mp3',
  musicStartFrom: 45.21,
  zoomStartF: 378, // 6.30s @ 60fps: exact splash after "ONE!" -> swing -> CRACK -> SPLASH!
  fileName: 'rope_swing_viral.mp4',
  videoUrl: 'https://youtu.be/x9K4mPqR8vQ',
  typedTitle: 'Wait for the mango branch',
  typedDesc: 'Scheduled hands-free by Uploader VA',
  durationBadge: '0:09',
  endHeadline1: 'Even this uploads',
  endHeadline2: 'while you sleep',
};

export const DONKEY_CFG: HookZoomConfig = {
  videoSrc: 'teaser_blitz/donkey_zoom_hook_60.mp4',
  loopFrames: 440, // ~7.33s clean loop inside YouTube Studio preview
  musicSrc: 'music/deep_urban_124.mp3',
  musicStartFrom: 7.78,
  zoomStartF: 252, // 4.20s @ 60fps: exact splash after creak -> SNAP -> bridge collapse!
  fileName: 'bridge_collapse_clip.mp4',
  videoUrl: 'https://youtu.be/m2R8vLqT4nA',
  typedTitle: 'Bridge lasted 4 seconds',
  typedDesc: 'Scheduled hands-free by Uploader VA',
  durationBadge: '0:14',
  endHeadline1: 'Stop babysitting',
  endHeadline2: 'YouTube Studio',
};

const STUDIO_LEN = 384; // 6.40s @ 60fps: snappy Details -> typing -> Next -> Visibility Private -> Schedule!
const LOCKUP_LEN = 186; // 3.10s @ 60fps: crisp Dropping tonight CTA

export const ropeZoomDuration = ROPE_CFG.zoomStartF + STUDIO_LEN + LOCKUP_LEN;
export const donkeyZoomDuration = DONKEY_CFG.zoomStartF + STUDIO_LEN + LOCKUP_LEN;

// Biological Sigma-Lognormal curved pointer path (never robotic straight line!)
function humanPoint(
  ax: number,
  ay: number,
  bx: number,
  by: number,
  tRaw: number,
  arcOffset: number,
): { x: number; y: number } {
  const t = clamp(tRaw, 0, 1);
  const s = t < 0.5 ? 2 * t * t : 1 - Math.pow(-2 * t + 2, 2) / 2;
  const dx = bx - ax;
  const dy = by - ay;
  const len = Math.hypot(dx, dy) || 1;
  const nx = -dy / len;
  const ny = dx / len;
  const arc = Math.sin(Math.PI * s) * arcOffset;
  const micro = Math.sin(s * Math.PI * 3.0) * 3.0 * Math.sin(Math.PI * s);
  return {
    x: ax + dx * s + nx * (arc + micro),
    y: ay + dy * s + ny * (arc + micro),
  };
}

// 2D Canvas layer for zero-jitter subpixel cursor trail + crisp cursor (ZERO Skia SVG MSAA stepping!)
const CursorCanvas: React.FC<{
  points: Array<{ x: number; y: number }>;
  cx: number;
  cy: number;
  press: boolean;
  visible: boolean;
}> = ({ points, cx, cy, press, visible }) => {
  const ref = useRef<HTMLCanvasElement | null>(null);

  useLayoutEffect(() => {
    const cv = ref.current;
    if (!cv) return;
    const ctx = cv.getContext('2d');
    if (!ctx) return;
    ctx.clearRect(0, 0, 1080, 1350);
    if (!visible) return;

    // Subtle biological trajectory ribbon (tapered opacity + width)
    if (points.length > 2) {
      ctx.save();
      ctx.lineCap = 'round';
      ctx.lineJoin = 'round';
      for (let i = 1; i < points.length; i++) {
        const frac = i / points.length;
        ctx.beginPath();
        ctx.moveTo(points[i - 1].x, points[i - 1].y);
        ctx.lineTo(points[i].x, points[i].y);
        ctx.strokeStyle = `rgba(6, 95, 212, ${(frac * 0.42).toFixed(3)})`;
        ctx.lineWidth = 2 + frac * 3.5;
        ctx.stroke();
      }
      ctx.restore();
    }

    // Crisp native OS pointer rendered directly on 2D canvas
    ctx.save();
    ctx.translate(cx, cy);
    const sc = press ? 1.28 : 1.46;
    ctx.scale(sc, sc);
    ctx.shadowColor = 'rgba(0,0,0,0.28)';
    ctx.shadowBlur = 10;
    ctx.shadowOffsetY = 4;
    ctx.beginPath();
    ctx.moveTo(0, 0);
    ctx.lineTo(0, 25);
    ctx.lineTo(6.8, 18.9);
    ctx.lineTo(11.5, 28.3);
    ctx.lineTo(15.2, 26.5);
    ctx.lineTo(10.4, 17.1);
    ctx.lineTo(19.2, 17.1);
    ctx.closePath();
    ctx.fillStyle = '#0A0A0B';
    ctx.fill();
    ctx.lineWidth = 2.0;
    ctx.strokeStyle = '#FFFFFF';
    ctx.stroke();
    ctx.restore();
  }, [points, cx, cy, press, visible]);

  return (
    <canvas
      ref={ref}
      width={1080}
      height={1350}
      style={{
        position: 'absolute',
        inset: 0,
        pointerEvents: 'none',
        willChange: 'transform',
        transform: 'translate3d(0px, 0px, 0.01px)',
      }}
    />
  );
};

// Authentic YouTube Studio play badge (fixed static icon, never zoomed on SVG!)
const YouTubeStudioBadge: React.FC = () => (
  <div style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
    <div
      style={{
        width: 44,
        height: 31,
        borderRadius: 9,
        backgroundColor: YT_RED,
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'center',
      }}
    >
      <div
        style={{
          width: 0,
          height: 0,
          borderTop: '7px solid transparent',
          borderBottom: '7px solid transparent',
          borderLeft: '12px solid #FFFFFF',
          marginLeft: 3,
        }}
      />
    </div>
    <span style={{ fontSize: 30, fontWeight: 800, letterSpacing: '-0.03em', color: YT_INK }}>Studio</span>
  </div>
);

const HookZoomOutFilm: React.FC<{ cfg: HookZoomConfig }> = ({ cfg }) => {
  const f = useCurrentFrame(); // 60fps frame index!
  const Z0 = cfg.zoomStartF;
  const LOCKUP_START = Z0 + STUDIO_LEN;
  const TOTAL = LOCKUP_START + LOCKUP_LEN;

  // Silky 60fps GPU camera pull-back (52 frames = 0.87s expoOut)
  const zoomP = ease.expoOut(clamp((f - Z0) / 52, 0, 1));
  const sf = f - Z0; // local 60fps frame inside Real YouTube Studio phase

  // UNIFORM GPU SCALE into the right-hand YouTube Studio preview box!
  // Fixed 1080x1350 video container -> scale 1.0 -> 0.3185 (= 344x430px pixel-flush inside Studio preview card!)
  const PREVIEW_SCALE = 0.3185;
  const PREVIEW_X = 662;
  const PREVIEW_Y = 364;

  const vidScale = lerp(1.0, PREVIEW_SCALE, zoomP);
  const vidTx = lerp(0, PREVIEW_X, zoomP);
  const vidTy = lerp(0, PREVIEW_Y, zoomP);
  // Subtle GPU-composited border-radius illusion via clipPath inset with rounded corners (zero layout reflow!)
  const clipR = lerp(0, 36, zoomP); // scaled by 0.312 -> crisp 11px visual radius when docked!

  // Real YouTube Studio live state progression (60fps frame markers)
  // 0..52: Zoom-out lands inside YouTube Studio "Upload videos" (Step 1: Details)
  // 52..156: Biological OS cursor clicks Title input & types video title
  // 156..218: Cursor glides down-right & clicks iconic YouTube "NEXT" button -> switches modal to Step 4: Visibility!
  // 218..288: Cursor selects "Private" radio (safe default!) -> clicks "SCHEDULE" (blue -> green Scheduled · Private!)
  // 288..384: Studio shows verified Private scheduled receipt + Uploader VA bar confirms 4 channels queued & Port 9222 closed!
  const typeStart = 64;
  const typeDur = 84;
  const typedCount =
    sf < typeStart ? 0 : Math.min(cfg.typedTitle.length, Math.floor(((sf - typeStart) / typeDur) * cfg.typedTitle.length));
  const typedText = cfg.typedTitle.slice(0, typedCount);

  const onVisibilityStep = sf >= 214;
  const privateSelected = sf >= 256;
  const scheduledDone = sf >= 304;
  const uploadPct = clamp(Math.round(lerp(24, 100, ease.out(clamp((sf - 18) / 115, 0, 1)))), 0, 100);
  const activeStepperIdx = onVisibilityStep ? 3 : sf >= 145 ? 2 : 0;

  // Biological OS cursor coordinates (60fps)
  const evalCursor = (k: number): { x: number; y: number; press: boolean } => {
    if (k < 34) return { x: 1055, y: 780, press: false };
    if (k < 68) {
      // Glide into Title input box
      const p = humanPoint(1055, 780, 300, 488, (k - 34) / 28, -56);
      return { ...p, press: k >= 60 && k <= 67 };
    }
    if (k < 156) {
      return { x: 300 + Math.sin(k * 0.08) * 4, y: 488 + Math.cos(k * 0.06) * 2.5, press: false };
    }
    if (k < 218) {
      // Sweep cleanly down-right to YouTube Studio "NEXT" button (bottom right of modal)
      const p = humanPoint(300, 488, 932, 1004, (k - 156) / 48, 62);
      return { ...p, press: k >= 206 && k <= 215 };
    }
    if (k < 262) {
      // Sweep up-left to "Private" radio option inside Visibility card
      const p = humanPoint(932, 1004, 240, 560, (k - 218) / 36, -64);
      return { ...p, press: k >= 252 && k <= 260 };
    }
    if (k < 312) {
      // Sweep down-right back to iconic YouTube "SCHEDULE" button
      const p = humanPoint(240, 560, 916, 1004, (k - 262) / 38, 52);
      return { ...p, press: k >= 300 && k <= 309 };
    }
    return {
      x: 916 + Math.sin((k - 312) * 0.07) * 6,
      y: 1004 + Math.cos((k - 312) * 0.06) * 4,
      press: false,
    };
  };

  let cx = 1055;
  let cy = 780;
  let cPress = false;
  const trailPts: Array<{ x: number; y: number }> = [];
  if (sf >= 34 && sf < STUDIO_LEN - 12) {
    const cur = evalCursor(sf);
    cx = cur.x;
    cy = cur.y;
    cPress = cur.press;
    for (let k = Math.max(34, sf - 44); k <= sf; k += 2) {
      trailPts.push(evalCursor(k));
    }
  }

  // Carried dark wipe into final Teaser Lockup (GPU translate3d only — zero clip-path jitter!)
  const wipeP = ease.expoOut(clamp((f - (LOCKUP_START - 18)) / 28, 0, 1));
  const lockF = Math.max(0, f - LOCKUP_START);
  const lockScale = lerp(0.985, 1.032, clamp(lockF / LOCKUP_LEN, 0, 1));

  // Earshot tactile mechanical SFX cues @ 60fps
  const cues: Cue[] = [
    { at: Z0, src: 'sfx/ui_swish.wav', leadMs: 25, volume: 0.92, rate: 1.02 },
    { at: Z0 + 60, src: 'sfx/ui_click.wav', leadMs: 10, volume: 0.96, rate: 1.0 },
    { at: Z0 + 70, src: 'sfx/ui_key.wav', leadMs: 0, volume: 0.85, rate: 0.96 },
    { at: Z0 + 84, src: 'sfx/ui_key.wav', leadMs: 0, volume: 0.85, rate: 1.04 },
    { at: Z0 + 98, src: 'sfx/ui_key.wav', leadMs: 0, volume: 0.85, rate: 0.98 },
    { at: Z0 + 112, src: 'sfx/ui_key.wav', leadMs: 0, volume: 0.85, rate: 1.06 },
    { at: Z0 + 126, src: 'sfx/ui_key.wav', leadMs: 0, volume: 0.85, rate: 1.0 },
    { at: Z0 + 140, src: 'sfx/ui_key.wav', leadMs: 0, volume: 0.85, rate: 1.03 },
    { at: Z0 + 206, src: 'sfx/ui_click.wav', leadMs: 10, volume: 0.98, rate: 0.98 },
    { at: Z0 + 252, src: 'sfx/ui_click.wav', leadMs: 10, volume: 0.98, rate: 1.04 },
    { at: Z0 + 300, src: 'sfx/ui_thump.wav', leadMs: 10, volume: 1.0, rate: 1.02 },
    { at: LOCKUP_START - 8, src: 'sfx/ui_tap.wav', leadMs: 90, volume: 0.9, rate: 1.0 },
  ];

  // Raw viral audio plays loud through splash, fades cleanly over 26 frames @ 60fps (stays muted on loop #2!)
  const curVideoVol = f <= Z0 + 4 ? 0.96 : f >= Z0 + 32 ? 0 : 0.96 * (1 - (f - (Z0 + 4)) / 28);

  const steps = ['Details', 'Video elements', 'Checks', 'Visibility'];

  return (
    <AbsoluteFill style={{ backgroundColor: YT_BG, fontFamily: fonts.inter, overflow: 'hidden' }}>
      <Music
        src={cfg.musicSrc}
        startFrom={cfg.musicStartFrom}
        enterAt={Z0}
        endAt={TOTAL - 16}
        volume={0.36}
        fadeIn={14}
        fadeOut={42}
      />
      <Cues cues={cues} />

      {/* LAYER 1: UNMISTAKABLE REAL YOUTUBE STUDIO BROWSER & UPLOAD MODAL */}
      <AbsoluteFill
        style={{
          backgroundColor: '#E9ECEF',
          opacity: clamp(zoomP * 1.35, 0, 1),
          willChange: 'transform, opacity',
          transform: 'translate3d(0px, 0px, 0.01px)',
        }}
      >
        {/* Browser Chrome (Chrome Tab + Address Bar showing studio.youtube.com) */}
        <div
          style={{
            position: 'absolute',
            left: 28,
            right: 28,
            top: 34,
            height: 1020,
            borderRadius: 22,
            backgroundColor: YT_BG,
            border: '1.5px solid rgba(0,0,0,0.14)',
            boxShadow: softShadow(0.16),
            overflow: 'hidden',
          }}
        >
          {/* Chrome Address Bar */}
          <div
            style={{
              height: 58,
              backgroundColor: '#F1F3F4',
              borderBottom: `1px solid ${YT_BORDER}`,
              padding: '0 22px',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'space-between',
            }}
          >
            <div style={{ display: 'flex', gap: 10 }}>
              <div style={{ width: 14, height: 14, borderRadius: 99, backgroundColor: '#FF5F56' }} />
              <div style={{ width: 14, height: 14, borderRadius: 99, backgroundColor: '#FFBD2E' }} />
              <div style={{ width: 14, height: 14, borderRadius: 99, backgroundColor: '#27C93F' }} />
            </div>
            <div
              style={{
                width: 620,
                height: 36,
                borderRadius: 99,
                backgroundColor: '#FFFFFF',
                border: '1px solid #DADCE0',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                gap: 8,
                fontFamily: fonts.mono,
                fontSize: 18,
                color: '#3C4043',
              }}
            >
              <span style={{ color: SCS_OK, fontWeight: 700 }}>HTTPS</span>
              <span>studio.youtube.com/channel/upload</span>
            </div>
            <div style={{ width: 64 }} />
          </div>

          {/* Authentic YouTube Studio Top App Header */}
          <div
            style={{
              height: 76,
              backgroundColor: YT_CARD,
              borderBottom: `1px solid ${YT_BORDER}`,
              padding: '0 28px',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'space-between',
            }}
          >
            <YouTubeStudioBadge />
            <div style={{ display: 'flex', alignItems: 'center', gap: 14 }}>
              <div
                style={{
                  padding: '8px 16px',
                  borderRadius: 99,
                  backgroundColor: 'rgba(30,101,58,0.11)',
                  border: `1.5px solid ${SCS_OK}`,
                  color: SCS_OK,
                  fontFamily: fonts.mono,
                  fontSize: 18,
                  fontWeight: 700,
                }}
              >
                AUTONOMOUS · REAL OS MOUSE
              </div>
            </div>
          </div>

          {/* Real YouTube Studio Upload Dialog Surface */}
          <div
            style={{
              position: 'absolute',
              left: 20,
              right: 20,
              top: 152,
              bottom: 20,
              borderRadius: 16,
              backgroundColor: YT_CARD,
              border: `1px solid ${YT_BORDER}`,
              boxShadow: '0 8px 32px rgba(0,0,0,0.08)',
              display: 'flex',
              flexDirection: 'column',
              overflow: 'hidden',
            }}
          >
            {/* Dialog Header: Live Title + Saved as private badge */}
            <div
              style={{
                height: 68,
                padding: '0 28px',
                borderBottom: `1px solid ${YT_BORDER}`,
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'space-between',
              }}
            >
              <div style={{ fontSize: 27, fontWeight: 700, color: YT_INK, letterSpacing: '-0.02em' }}>
                {typedText || cfg.fileName}
              </div>
              <div
                style={{
                  padding: '6px 14px',
                  borderRadius: 6,
                  backgroundColor: scheduledDone ? 'rgba(30,101,58,0.12)' : YT_SUBTLE,
                  color: scheduledDone ? SCS_OK : YT_MUTED,
                  fontSize: 18,
                  fontWeight: 600,
                }}
              >
                {scheduledDone ? 'Scheduled · Private' : 'Saved as private'}
              </div>
            </div>

            {/* Iconic 4-Step YouTube Studio Stepper: Details -> Video elements -> Checks -> Visibility */}
            <div
              style={{
                height: 86,
                padding: '0 44px',
                borderBottom: `1px solid ${YT_BORDER}`,
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'space-between',
                position: 'relative',
              }}
            >
              {/* Connecting rail */}
              <div style={{ position: 'absolute', left: 90, right: 90, top: 34, height: 3, backgroundColor: '#D6D6D6' }} />
              <div
                style={{
                  position: 'absolute',
                  left: 90,
                  width: `${(activeStepperIdx / 3) * 760}px`,
                  top: 34,
                  height: 3,
                  backgroundColor: YT_BLUE,
                }}
              />
              {steps.map((label, idx) => {
                const done = idx < activeStepperIdx || scheduledDone;
                const active = idx === activeStepperIdx;
                return (
                  <div key={label} style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', zIndex: 2, minWidth: 150 }}>
                    <div
                      style={{
                        width: 28,
                        height: 28,
                        borderRadius: 99,
                        backgroundColor: done || active ? YT_BLUE : '#FFFFFF',
                        border: `3px solid ${done || active ? YT_BLUE : '#CCCCCC'}`,
                        display: 'flex',
                        alignItems: 'center',
                        justifyContent: 'center',
                        color: '#FFFFFF',
                        fontSize: 15,
                        fontWeight: 800,
                      }}
                    >
                      {done ? '✓' : active ? '' : ''}
                    </div>
                    <span
                      style={{
                        marginTop: 8,
                        fontSize: 19,
                        fontWeight: active ? 700 : 500,
                        color: active ? YT_BLUE : YT_MUTED,
                      }}
                    >
                      {label}
                    </span>
                  </div>
                );
              })}
            </div>

            {/* Main 2-Column Studio Body */}
            <div style={{ flex: 1, position: 'relative', padding: '24px 28px' }}>
              {/* Left Form Pane (width 566px) */}
              <div style={{ width: 560 }}>
                {!onVisibilityStep ? (
                  <>
                    <div style={{ fontSize: 30, fontWeight: 700, color: YT_INK, marginBottom: 18 }}>Details</div>

                    {/* Title (required) Box */}
                    <div
                      style={{
                        borderRadius: 10,
                        border: `2px solid ${sf >= 60 && sf < 156 ? YT_BLUE : '#CCCCCC'}`,
                        padding: '12px 18px 16px',
                        backgroundColor: YT_CARD,
                      }}
                    >
                      <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: 16, fontWeight: 600, color: sf >= 60 && sf < 156 ? YT_BLUE : YT_MUTED }}>
                        <span>Title (required)</span>
                        <span style={{ fontFamily: fonts.mono }}>{typedText.length}/100</span>
                      </div>
                      <div style={{ marginTop: 8, fontSize: 27, fontWeight: 600, color: YT_INK, minHeight: 38, display: 'flex', alignItems: 'center' }}>
                        <span>{typedText}</span>
                        {sf >= 60 && sf < 158 && Math.floor(f / 14) % 2 === 0 && (
                          <span style={{ display: 'inline-block', width: 2.5, height: 30, backgroundColor: YT_BLUE, marginLeft: 3 }} />
                        )}
                      </div>
                    </div>

                    {/* Description Box */}
                    <div
                      style={{
                        marginTop: 18,
                        borderRadius: 10,
                        border: '1.5px solid #CCCCCC',
                        padding: '12px 18px 18px',
                        backgroundColor: YT_CARD,
                      }}
                    >
                      <div style={{ fontSize: 16, fontWeight: 600, color: YT_MUTED }}>Description</div>
                      <div style={{ marginTop: 8, fontSize: 21, color: '#333333', lineHeight: 1.38 }}>
                        {sf >= 120 ? cfg.typedDesc : 'Tell viewers about your video'}
                      </div>
                    </div>

                    {/* Audience Radio (Authentic YouTube Studio!) */}
                    <div style={{ marginTop: 22 }}>
                      <div style={{ fontSize: 21, fontWeight: 700, color: YT_INK, marginBottom: 10 }}>Audience</div>
                      <div style={{ display: 'flex', alignItems: 'center', gap: 12, padding: '10px 14px', borderRadius: 10, backgroundColor: YT_SUBTLE }}>
                        <div
                          style={{
                            width: 22,
                            height: 22,
                            borderRadius: 99,
                            border: `2.5px solid ${YT_INK}`,
                            display: 'flex',
                            alignItems: 'center',
                            justifyContent: 'center',
                          }}
                        >
                          <div style={{ width: 10, height: 10, borderRadius: 99, backgroundColor: YT_INK }} />
                        </div>
                        <span style={{ fontSize: 21, fontWeight: 600, color: YT_INK }}>No, it&apos;s not made for kids</span>
                      </div>
                    </div>

                    {/* Monetization & End Screen badges */}
                    <div style={{ marginTop: 18, display: 'flex', gap: 12 }}>
                      <div style={{ padding: '8px 14px', borderRadius: 8, backgroundColor: 'rgba(30,101,58,0.1)', color: SCS_OK, fontSize: 17, fontWeight: 700 }}>
                        Monetization: Ready
                      </div>
                      <div style={{ padding: '8px 14px', borderRadius: 8, backgroundColor: YT_SUBTLE, color: YT_MUTED, fontSize: 17, fontWeight: 600 }}>
                        End screen: Template A
                      </div>
                    </div>
                  </>
                ) : (
                  <>
                    <div style={{ fontSize: 30, fontWeight: 700, color: YT_INK, marginBottom: 18 }}>Visibility</div>
                    <div style={{ borderRadius: 12, border: `1.5px solid ${YT_BORDER}`, padding: 20 }}>
                      <div style={{ fontSize: 22, fontWeight: 700, color: YT_INK, marginBottom: 14 }}>Save or publish</div>

                      {/* Private Radio */}
                      <div
                        style={{
                          padding: '16px 18px',
                          borderRadius: 10,
                          backgroundColor: privateSelected ? 'rgba(6,95,212,0.08)' : YT_CARD,
                          border: `2px solid ${privateSelected ? YT_BLUE : YT_BORDER}`,
                          display: 'flex',
                          alignItems: 'flex-start',
                          gap: 14,
                        }}
                      >
                        <div
                          style={{
                            width: 24,
                            height: 24,
                            marginTop: 2,
                            borderRadius: 99,
                            border: `2.5px solid ${privateSelected ? YT_BLUE : YT_MUTED}`,
                            display: 'flex',
                            alignItems: 'center',
                            justifyContent: 'center',
                            flexShrink: 0,
                          }}
                        >
                          {privateSelected && <div style={{ width: 12, height: 12, borderRadius: 99, backgroundColor: YT_BLUE }} />}
                        </div>
                        <div>
                          <div style={{ fontSize: 24, fontWeight: 700, color: YT_INK }}>Private (Fail-closed safe default)</div>
                          <div style={{ fontSize: 18, color: YT_MUTED, marginTop: 4 }}>Only you can watch before scheduled drop</div>
                        </div>
                      </div>

                      {/* Schedule Row */}
                      <div
                        style={{
                          marginTop: 14,
                          padding: '16px 18px',
                          borderRadius: 10,
                          backgroundColor: scheduledDone ? 'rgba(30,101,58,0.1)' : YT_SUBTLE,
                          border: `1.5px solid ${scheduledDone ? SCS_OK : YT_BORDER}`,
                          display: 'flex',
                          justifyContent: 'space-between',
                          alignItems: 'center',
                        }}
                      >
                        <div>
                          <div style={{ fontSize: 22, fontWeight: 700, color: scheduledDone ? SCS_OK : YT_INK }}>Schedule publish</div>
                          <div style={{ fontSize: 18, color: YT_MUTED, marginTop: 2 }}>Dec 13 · 18:00 UTC · Auto-verified</div>
                        </div>
                        <span style={{ fontFamily: fonts.mono, fontSize: 18, fontWeight: 700, color: scheduledDone ? SCS_OK : YT_BLUE }}>
                          {scheduledDone ? 'LOCKED ✓' : 'READY'}
                        </span>
                      </div>
                    </div>

                    {/* Multi-channel queue confirmation pill */}
                    <div
                      style={{
                        marginTop: 20,
                        padding: '16px 20px',
                        borderRadius: 12,
                        backgroundColor: SCS_DARK,
                        color: SCS_INK,
                        display: 'flex',
                        justifyContent: 'space-between',
                        alignItems: 'center',
                      }}
                    >
                      <span style={{ fontSize: 20, fontWeight: 700 }}>Local Studio read-back receipt</span>
                      <span style={{ fontFamily: fonts.mono, fontSize: 18, fontWeight: 700, color: SCS_OK_BRIGHT }}>
                        {scheduledDone ? 'VERIFIED PRIVATE' : 'CHECKING...'}
                      </span>
                    </div>
                  </>
                )}
              </div>

              {/* Right Column: Real YouTube Studio Video Preview Metadata Card */}
              <div
                style={{
                  position: 'absolute',
                  right: 26,
                  top: 24,
                  width: 344,
                  borderRadius: 12,
                  backgroundColor: YT_SUBTLE,
                  border: `1px solid ${YT_BORDER}`,
                  overflow: 'hidden',
                }}
              >
                {/* Exact slot where the GPU-scaled video lands (337x421) */}
                <div style={{ height: 428, backgroundColor: '#111111' }} />
                {/* Video link & Filename directly below thumbnail — unmistakable YouTube Studio! */}
                <div style={{ padding: '14px 16px' }}>
                  <div style={{ fontSize: 15, color: YT_MUTED, fontWeight: 600 }}>Video link</div>
                  <div style={{ fontSize: 18, color: YT_BLUE, fontWeight: 600, marginTop: 2, fontFamily: fonts.mono }}>
                    {cfg.videoUrl}
                  </div>
                  <div style={{ fontSize: 15, color: YT_MUTED, fontWeight: 600, marginTop: 10 }}>Filename</div>
                  <div style={{ fontSize: 18, color: YT_INK, fontWeight: 600, marginTop: 2, fontFamily: fonts.mono }}>
                    {cfg.fileName}
                  </div>
                </div>
              </div>
            </div>

            {/* Iconic YouTube Studio Modal Footer (Checks Complete + NEXT / SCHEDULE button) */}
            <div
              style={{
                height: 82,
                padding: '0 28px',
                borderTop: `1px solid ${YT_BORDER}`,
                backgroundColor: YT_CARD,
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'space-between',
              }}
            >
              <div style={{ display: 'flex', alignItems: 'center', gap: 14 }}>
                <div
                  style={{
                    padding: '6px 12px',
                    borderRadius: 6,
                    backgroundColor: uploadPct >= 100 ? 'rgba(30,101,58,0.12)' : 'rgba(6,95,212,0.12)',
                    color: uploadPct >= 100 ? SCS_OK : YT_BLUE,
                    fontFamily: fonts.mono,
                    fontSize: 18,
                    fontWeight: 800,
                  }}
                >
                  {uploadPct >= 100 ? 'HD ✓' : `${uploadPct}%`}
                </div>
                <span style={{ fontSize: 21, fontWeight: 600, color: YT_MUTED }}>
                  {uploadPct >= 100 ? 'Checks complete. No issues found.' : 'Uploading to YouTube Studio...'}
                </span>
              </div>

              <div
                style={{
                  padding: '14px 34px',
                  borderRadius: 99,
                  backgroundColor: scheduledDone ? SCS_OK : YT_INK,
                  color: '#FFFFFF',
                  fontSize: 22,
                  fontWeight: 700,
                  letterSpacing: '0.01em',
                  transform: `scale(${(sf >= 206 && sf <= 215) || (sf >= 300 && sf <= 309) ? 0.95 : 1})`,
                }}
              >
                {scheduledDone ? 'Scheduled ✓' : onVisibilityStep ? 'Schedule' : 'Next'}
              </div>
            </div>
          </div>
        </div>

        {/* Floating Bottom Uploader VA Engine Status Dock (Large & Crystal Clear on 6" Phones!) */}
        <div
          style={{
            position: 'absolute',
            left: 28,
            right: 28,
            bottom: 38,
            height: 224,
            borderRadius: 24,
            backgroundColor: SCS_DARK,
            border: '2px solid rgba(122,148,176,0.38)',
            padding: '26px 32px',
            display: 'flex',
            flexDirection: 'column',
            justifyContent: 'space-between',
            boxShadow: softShadow(0.26),
          }}
        >
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: 16 }}>
              <div
                style={{
                  width: 56,
                  height: 56,
                  borderRadius: 14,
                  backgroundColor: '#14171C',
                  border: `1.5px solid ${SCS_ACCENT}`,
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'center',
                }}
              >
                <Img src={staticFile('scs-icon.svg')} style={{ width: 34, height: 34 }} />
              </div>
              <div>
                <div style={{ fontSize: 30, fontWeight: 800, color: SCS_INK, letterSpacing: '-0.02em' }}>Uploader VA</div>
                <div style={{ fontSize: 20, color: '#A1A6AE', fontWeight: 500 }}>Driving real Chrome · Zero Playwright</div>
              </div>
            </div>

            <div
              style={{
                padding: '12px 20px',
                borderRadius: 99,
                backgroundColor: 'rgba(118,190,138,0.14)',
                border: `2px solid ${SCS_OK_BRIGHT}`,
                color: SCS_OK_BRIGHT,
                fontFamily: fonts.mono,
                fontSize: 22,
                fontWeight: 800,
              }}
            >
              100% AUTONOMOUS
            </div>
          </div>

          <div style={{ display: 'flex', gap: 16 }}>
            {[
              ['HUMAN MOTION', '94 / 100 parity'],
              ['FULL STUDIO', 'Monetization + End Screens'],
              ['FREE TONIGHT', '$0 forever'],
            ].map(([k, v]) => (
              <div
                key={k}
                style={{
                  flex: 1,
                  padding: '14px 18px',
                  borderRadius: 14,
                  backgroundColor: '#13161B',
                  border: '1px solid rgba(255,255,255,0.08)',
                }}
              >
                <div style={{ fontFamily: fonts.mono, fontSize: 16, fontWeight: 700, color: SCS_ACCENT }}>{k}</div>
                <div style={{ fontSize: 22, fontWeight: 700, color: SCS_INK, marginTop: 4 }}>{v}</div>
              </div>
            ))}
          </div>
        </div>
      </AbsoluteFill>

      {/* LAYER 2: THE ACTUAL VIRAL HOOK VIDEO — PURE 60FPS GPU `translate3d + scale3d` (ZERO LAYOUT JITTER!) */}
      {f < LOCKUP_START + 12 && (
        <div
          style={{
            position: 'absolute',
            left: 0,
            top: 0,
            width: 1080,
            height: 1350,
            transformOrigin: '0 0',
            transform: `translate3d(${vidTx.toFixed(3)}px, ${vidTy.toFixed(3)}px, 0.01px) scale3d(${vidScale.toFixed(5)}, ${vidScale.toFixed(5)}, 1)`,
            willChange: 'transform',
            backfaceVisibility: 'hidden',
            clipPath: clipR > 0.5 ? `inset(0px round ${clipR.toFixed(1)}px)` : 'none',
            overflow: 'hidden',
            backgroundColor: '#000',
          }}
        >
          <Loop durationInFrames={cfg.loopFrames}>
            <OffthreadVideo
              src={staticFile(cfg.videoSrc)}
              volume={curVideoVol}
              style={{ width: 1080, height: 1350, objectFit: 'cover' }}
            />
          </Loop>

          {/* YouTube Studio video player bottom bar fades in once docked! */}
          {zoomP > 0.72 && (
            <div
              style={{
                position: 'absolute',
                left: 0,
                right: 0,
                bottom: 0,
                height: 112,
                background: 'linear-gradient(transparent, rgba(0,0,0,0.85))',
                padding: '0 34px 26px',
                display: 'flex',
                alignItems: 'flex-end',
                justifyContent: 'space-between',
                opacity: clamp((zoomP - 0.72) / 0.28, 0, 1),
              }}
            >
              <span style={{ color: '#FFFFFF', fontFamily: fonts.mono, fontSize: 44, fontWeight: 700 }}>
                ▶ 0:04 / {cfg.durationBadge}
              </span>
              <span style={{ color: '#FFFFFF', fontFamily: fonts.mono, fontSize: 40, fontWeight: 700 }}>HD</span>
            </div>
          )}
        </div>
      )}

      {/* LAYER 3: 2D CANVAS BIOLOGICAL CURSOR & TRAIL (ABOVE STUDIO + VIDEO PREVIEW!) */}
      <CursorCanvas
        points={trailPts}
        cx={cx}
        cy={cy}
        press={cPress}
        visible={sf >= 34 && sf < STUDIO_LEN - 12 && wipeP < 0.35}
      />

      {/* LAYER 4: PURE GPU SLIDE-UP OBSIDIAN TEASER LOCKUP (ZERO CLIP-PATH OR SKIA STEPPING!) */}
      {wipeP > 0 && (
        <div
          style={{
            position: 'absolute',
            left: 0,
            top: 0,
            width: 1080,
            height: 1350,
            backgroundColor: SCS_DARK,
            transform: `translate3d(0px, ${lerp(1350, 0, wipeP).toFixed(2)}px, 0.01px)`,
            willChange: 'transform',
            backfaceVisibility: 'hidden',
            display: 'flex',
            flexDirection: 'column',
            alignItems: 'center',
            justifyContent: 'center',
            padding: '0 72px',
          }}
        >
          <div
            style={{
              display: 'flex',
              flexDirection: 'column',
              alignItems: 'center',
              textAlign: 'center',
              transform: `translate3d(0px, 0px, 0.01px) scale3d(${lockScale.toFixed(5)}, ${lockScale.toFixed(5)}, 1)`,
              willChange: 'transform',
              backfaceVisibility: 'hidden',
            }}
          >
            <div
              style={{
                width: 112,
                height: 112,
                borderRadius: 28,
                backgroundColor: '#121417',
                border: `2px solid ${SCS_ACCENT}`,
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                marginBottom: 42,
              }}
            >
              <Img src={staticFile('scs-icon.svg')} style={{ width: 66, height: 66 }} />
            </div>

            <div
              style={{
                fontSize: 24,
                fontWeight: 700,
                letterSpacing: '0.14em',
                textTransform: 'uppercase',
                color: SCS_ACCENT,
                marginBottom: 18,
              }}
            >
              THE REAL YOUTUBE UPLOADER
            </div>

            <div
              style={{
                fontSize: 80,
                fontWeight: 800,
                letterSpacing: '-0.04em',
                lineHeight: 1.04,
                color: SCS_INK,
              }}
            >
              {cfg.endHeadline1}
              <br />
              <span style={{ color: SCS_ACCENT }}>{cfg.endHeadline2}</span>
            </div>

            <div
              style={{
                marginTop: 28,
                fontSize: 28,
                fontWeight: 500,
                color: '#A1A6AE',
              }}
            >
              Indistinguishable from human hands · $0 Free tonight
            </div>

            <div
              style={{
                marginTop: 46,
                padding: '22px 40px',
                borderRadius: 999,
                backgroundColor: '#121A16',
                border: `2.5px solid ${SCS_OK_BRIGHT}`,
                color: SCS_OK_BRIGHT,
                fontFamily: fonts.mono,
                fontSize: 28,
                fontWeight: 700,
              }}
            >
              Dropping tonight · schreinercontentsystems.com
            </div>
          </div>
        </div>
      )}
    </AbsoluteFill>
  );
};

export const HookRopeZoomOutFilm: React.FC = () => <HookZoomOutFilm cfg={ROPE_CFG} />;
export const HookDonkeyZoomOutFilm: React.FC = () => <HookZoomOutFilm cfg={DONKEY_CFG} />;
