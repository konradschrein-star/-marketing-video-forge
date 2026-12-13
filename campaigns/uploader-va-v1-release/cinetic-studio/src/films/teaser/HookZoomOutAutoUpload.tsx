// Uploader VA Teaser Blitz — Viral Funny Hook -> Smooth Zoom-Out into Autonomous YouTube Studio Upload
// Supports both Rope Swing (`rope-zoomout`, 17.5s) and Donkey Bridge (`donkey-zoomout`, 15.1s) in 4:5 (1080x1350, 30fps).
import React from 'react';
import { AbsoluteFill, Img, Loop, OffthreadVideo, staticFile, useCurrentFrame } from 'remotion';
import {
  clamp,
  Cues,
  ease,
  fonts,
  Music,
  settle,
  softShadow,
  type Cue,
} from '../../kit';

const lerp = (a: number, b: number, t: number) => a + (b - a) * t;

const LIGHT_BG = '#FCFCFC';
const LIGHT_CARD = '#FFFFFF';
const LIGHT_S1 = '#F4F4F5';
const LIGHT_INK = '#0A0A0B';
const LIGHT_MUTED = '#5A5A62';
const LIGHT_LINE = 'rgba(0,0,0,0.09)';
const LIGHT_ACCENT = '#4F6782';
const LIGHT_OK = '#1E653A';
const LIGHT_OK_SOFT = 'rgba(30,101,58,0.12)';

const DARK_BG = '#08090A';
const DARK_INK = '#F7F7F8';
const DARK_ACCENT = '#7A94B0';
const DARK_OK = '#76BE8A';

export interface HookZoomConfig {
  videoSrc: string;
  loopFrames: number;
  musicSrc: string;
  musicStartFrom: number;
  zoomStartF: number;      // exact splash impact frame!
  fileName: string;
  typedTitle: string;
  durationBadge: string;
  endHeadline1: string;
  endHeadline2: string;
  channelNames: [string, string, string, string];
}

export const ROPE_CFG: HookZoomConfig = {
  videoSrc: 'teaser_blitz/rope_zoom_hook.mp4',
  loopFrames: 236, // 7.87s clean loop inside YouTube Studio preview (never hits EOF black!)
  musicSrc: 'music/beating_break_130.mp3',
  musicStartFrom: 45.21,
  zoomStartF: 224, // 7.47s: exact splash impact after "ONE!" -> swing -> CRACK -> scream -> SPLASH!
  fileName: 'rope_swing_viral.mp4',
  typedTitle: 'Wait for the mango branch',
  durationBadge: '0:09',
  endHeadline1: 'Even this uploads',
  endHeadline2: 'while you sleep',
  channelNames: ['ViralClips Daily', 'ChaosShorts HQ', 'FailVault 03', 'ShortsEngine 04'],
};

export const DONKEY_CFG: HookZoomConfig = {
  videoSrc: 'teaser_blitz/donkey_zoom_hook.mp4',
  loopFrames: 256, // 8.53s clean loop inside YouTube Studio preview (never hits EOF black!)
  musicSrc: 'music/deep_urban_124.mp3',
  musicStartFrom: 7.78,
  zoomStartF: 154, // 5.13s: exact muddy splash after creak -> SNAP -> bridge collapse -> SPLASH!
  fileName: 'bridge_collapse_clip.mp4',
  typedTitle: 'Bridge lasted 4 seconds',
  durationBadge: '0:14',
  endHeadline1: 'Stop babysitting',
  endHeadline2: 'YouTube Studio',
  channelNames: ['AnimalFails TV', 'DailyReels 02', 'ShortsFleet 03', 'AutoChannel 04'],
};

const STUDIO_LEN = 212; // ~7.07s autonomous upload + fleet proof
const LOCKUP_LEN = 96;  // 3.20s clean "Dropping tonight" CTA

export const ropeZoomDuration = ROPE_CFG.zoomStartF + STUDIO_LEN + LOCKUP_LEN;
export const donkeyZoomDuration = DONKEY_CFG.zoomStartF + STUDIO_LEN + LOCKUP_LEN;

// Biological Sigma-Lognormal-inspired curved pointer path (never straight line!)
function humanPoint(
  ax: number,
  ay: number,
  bx: number,
  by: number,
  tRaw: number,
  arcOffset: number,
): { x: number; y: number } {
  const t = clamp(tRaw, 0, 1);
  // Bell-shaped velocity curve + gentle natural perpendicular arc + micro-overshoot settle
  const s = t < 0.5 ? 2 * t * t : 1 - Math.pow(-2 * t + 2, 2) / 2;
  const dx = bx - ax;
  const dy = by - ay;
  const len = Math.hypot(dx, dy) || 1;
  const nx = -dy / len;
  const ny = dx / len;
  const arc = Math.sin(Math.PI * s) * arcOffset;
  const micro = Math.sin(s * Math.PI * 3.0) * 3.2 * Math.sin(Math.PI * s);
  return {
    x: ax + dx * s + nx * (arc + micro),
    y: ay + dy * s + ny * (arc + micro),
  };
}

const Pointer: React.FC<{ x: number; y: number; press?: boolean; scale?: number }> = ({
  x,
  y,
  press = false,
  scale = 1.25,
}) => (
  <svg
    width={44}
    height={52}
    viewBox="0 0 28 34"
    style={{
      position: 'absolute',
      left: x - 3,
      top: y - 3,
      transform: `scale(${scale * (press ? 0.86 : 1)})`,
      transformOrigin: '3px 3px',
      filter: 'drop-shadow(0 6px 14px rgba(0,0,0,0.28))',
      pointerEvents: 'none',
    }}
  >
    <path
      d="M3 2.5 L3 27.5 L9.8 21.4 L14.5 30.8 L18.2 29.0 L13.4 19.6 L22.2 19.6 Z"
      fill="#0A0A0B"
      stroke="#FFFFFF"
      strokeWidth="2.1"
      strokeLinejoin="round"
    />
  </svg>
);

const HookZoomOutFilm: React.FC<{ cfg: HookZoomConfig }> = ({ cfg }) => {
  const f = useCurrentFrame();
  const Z0 = cfg.zoomStartF;
  const LOCKUP_START = Z0 + STUDIO_LEN;
  const TOTAL = LOCKUP_START + LOCKUP_LEN;

  // Smooth pull-back progress: 0 = full screen 1080x1350 viral hook, 1 = docked inside YouTube Studio preview
  const zoomP = ease.expoOut(clamp((f - Z0) / 28, 0, 1));
  const studioF = f - Z0; // local frame inside autonomous upload studio phase

  // Target video preview box inside YouTube Studio card (1080x1350 canvas)
  const PREVIEW_X = 636;
  const PREVIEW_Y = 304;
  const PREVIEW_W = 352;
  const PREVIEW_H = 224;

  const vidX = lerp(0, PREVIEW_X, zoomP);
  const vidY = lerp(0, PREVIEW_Y, zoomP);
  const vidW = lerp(1080, PREVIEW_W, zoomP);
  const vidH = lerp(1350, PREVIEW_H, zoomP);
  const vidR = lerp(0, 14, zoomP);

  // Subtle camera breath once docked
  const uiDriftY = zoomP > 0.1 ? Math.sin(f * 0.09) * 3.0 : 0;

  // Autonomous typing, visibility click, schedule click, and multi-channel fleet queue
  const typeStart = 30;
  const typeDur = 46;
  const typedCount =
    studioF < typeStart
      ? 0
      : Math.min(cfg.typedTitle.length, Math.floor(((studioF - typeStart) / typeDur) * cfg.typedTitle.length));
  const typedText = cfg.typedTitle.slice(0, typedCount);

  const uploadPct = clamp(Math.round(lerp(16, 100, ease.out(clamp((studioF - 14) / 74, 0, 1)))), 0, 100);
  const privateClicked = studioF >= 102;
  const scheduleClicked = studioF >= 138;
  const fleetReveal = settle(studioF - 122, 24);

  // Biological curved cursor trajectory inside YouTube Studio card
  let cx = 1040;
  let cy = 620;
  let cPress = false;
  const trailPts: Array<{ x: number; y: number }> = [];

  const evalCursor = (sf: number): { x: number; y: number; press: boolean } => {
    if (sf < 18) return { x: 1050, y: 650, press: false };
    if (sf < 36) {
      // Glide to Title box
      const p = humanPoint(1040, 620, 310, 412, (sf - 18) / 14, -46);
      return { ...p, press: sf >= 31 && sf <= 35 };
    }
    if (sf < 80) {
      // Subtle human idle drift near title edge while typing
      return { x: 310 + Math.sin(sf * 0.14) * 5, y: 412 + Math.cos(sf * 0.11) * 3, press: false };
    }
    if (sf < 110) {
      // Sweep cleanly down to "Private (Safe default)" radio pill
      const p = humanPoint(310, 412, 236, 616, (sf - 80) / 20, 44);
      return { ...p, press: sf >= 101 && sf <= 105 };
    }
    if (sf < 148) {
      // Sweep right-down to "Schedule 18:00" primary CTA button
      const p = humanPoint(236, 616, 868, 706, (sf - 110) / 26, -54);
      return { ...p, press: sf >= 137 && sf <= 142 };
    }
    // Rest cleanly near Scheduled badge with gentle alive drift
    return {
      x: 868 + Math.sin((sf - 148) * 0.12) * 8,
      y: 706 + Math.cos((sf - 148) * 0.1) * 5,
      press: false,
    };
  };

  if (studioF >= 18) {
    const cur = evalCursor(studioF);
    cx = cur.x;
    cy = cur.y;
    cPress = cur.press;
    // Build subtle biological trail of last 28 frames
    for (let k = Math.max(18, studioF - 28); k <= studioF; k += 2) {
      trailPts.push(evalCursor(k));
    }
  }

  // Carried dark wipe into final Teaser Lockup
  const wipeP = ease.expoOut(clamp((f - (LOCKUP_START - 10)) / 16, 0, 1));
  const lockF = f - LOCKUP_START;
  const lockScale = lerp(0.985, 1.035, clamp(Math.max(0, lockF) / LOCKUP_LEN, 0, 1));

  // Tactile earshot SFX cues timed to zoom-out, click, mechanical typing, and schedule lock
  const cues: Cue[] = [
    { at: Z0, src: 'sfx/ui_swish.wav', leadMs: 30, volume: 0.92, rate: 1.0 },
    { at: Z0 + 31, src: 'sfx/ui_click.wav', leadMs: 10, volume: 0.96, rate: 1.0 },
    { at: Z0 + 36, src: 'sfx/ui_key.wav', leadMs: 0, volume: 0.85, rate: 0.96 },
    { at: Z0 + 44, src: 'sfx/ui_key.wav', leadMs: 0, volume: 0.85, rate: 1.04 },
    { at: Z0 + 52, src: 'sfx/ui_key.wav', leadMs: 0, volume: 0.85, rate: 0.98 },
    { at: Z0 + 60, src: 'sfx/ui_key.wav', leadMs: 0, volume: 0.85, rate: 1.06 },
    { at: Z0 + 68, src: 'sfx/ui_key.wav', leadMs: 0, volume: 0.85, rate: 1.0 },
    { at: Z0 + 101, src: 'sfx/ui_click.wav', leadMs: 10, volume: 0.98, rate: 0.98 },
    { at: Z0 + 137, src: 'sfx/ui_thump.wav', leadMs: 10, volume: 1.0, rate: 1.02 },
    { at: Z0 + 150, src: 'sfx/ui_tick.wav', leadMs: 0, volume: 0.88, rate: 1.0 },
    { at: Z0 + 162, src: 'sfx/ui_tick.wav', leadMs: 0, volume: 0.88, rate: 1.06 },
    { at: LOCKUP_START - 4, src: 'sfx/ui_tap.wav', leadMs: 90, volume: 0.9, rate: 1.0 },
  ];

  // Raw hook audio stays 100% loud through splash, then fades smoothly out across 16 frames (stays silent on loop #2!)
  const curVideoVol = f <= Z0 + 2 ? 0.96 : f >= Z0 + 18 ? 0 : 0.96 * (1 - (f - (Z0 + 2)) / 16);

  return (
    <AbsoluteFill style={{ backgroundColor: LIGHT_BG, fontFamily: fonts.inter, overflow: 'hidden' }}>
      {/* Clean groove music kicks in right on zoom-out, balanced cleanly under earshot tactile SFX */}
      <Music
        src={cfg.musicSrc}
        startFrom={cfg.musicStartFrom}
        enterAt={Z0}
        endAt={TOTAL - 8}
        volume={0.38}
        fadeIn={8}
        fadeOut={24}
      />
      <Cues cues={cues} />

      {/* Layer 1: Clean Gallery-White YouTube Studio + Autonomous Fleet Desktop Canvas (revealed as video zooms out!) */}
      <AbsoluteFill
        style={{
          backgroundColor: LIGHT_BG,
          opacity: clamp(zoomP * 1.4, 0, 1),
          transform: `translateY(${uiDriftY}px)`,
        }}
      >
        {/* Subtle technical grid */}
        <div
          style={{
            position: 'absolute',
            inset: 0,
            backgroundImage:
              'linear-gradient(rgba(10,10,11,0.03) 1px, transparent 1px), linear-gradient(90deg, rgba(10,10,11,0.03) 1px, transparent 1px)',
            backgroundSize: '44px 44px',
          }}
        />

        {/* Top Crisp Header — mobile-readable on 6" X feed */}
        <div
          style={{
            position: 'absolute',
            top: 56,
            left: 56,
            right: 56,
            display: 'flex',
            justifyContent: 'space-between',
            alignItems: 'flex-start',
            opacity: settle(studioF - 6, 16),
            transform: `translateY(${lerp(18, 0, settle(studioF - 6, 16))}px)`,
          }}
        >
          <div>
            <div
              style={{
                fontSize: 22,
                fontWeight: 700,
                letterSpacing: '0.09em',
                textTransform: 'uppercase',
                color: LIGHT_ACCENT,
                marginBottom: 8,
              }}
            >
              UPLOADER VA · AUTONOMOUS STUDIO RUN
            </div>
            <div style={{ fontSize: 54, fontWeight: 700, letterSpacing: '-0.035em', color: LIGHT_INK, lineHeight: 1.04 }}>
              Uploaded hands-free
            </div>
          </div>
          <div
            style={{
              padding: '12px 18px',
              borderRadius: 999,
              backgroundColor: LIGHT_OK_SOFT,
              border: `1.5px solid ${LIGHT_OK}`,
              color: LIGHT_OK,
              fontFamily: fonts.mono,
              fontSize: 20,
              fontWeight: 700,
              letterSpacing: '0.02em',
              marginTop: 8,
            }}
          >
            PORT 9222: CLOSED
          </div>
        </div>

        {/* Main YouTube Studio Upload Dialog Card */}
        <div
          style={{
            position: 'absolute',
            left: 52,
            right: 52,
            top: 214,
            height: 556,
            borderRadius: 24,
            backgroundColor: LIGHT_CARD,
            border: `1.5px solid ${LIGHT_LINE}`,
            boxShadow: softShadow(0.11),
            overflow: 'hidden',
            transform: `scale(${lerp(0.95, 1, zoomP)})`,
          }}
        >
          {/* Dialog Top Chrome */}
          <div
            style={{
              height: 68,
              padding: '0 28px',
              borderBottom: `1px solid ${LIGHT_LINE}`,
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'space-between',
              backgroundColor: '#FAFAFB',
            }}
          >
            <div style={{ display: 'flex', alignItems: 'center', gap: 14 }}>
              <div style={{ display: 'flex', gap: 8 }}>
                <div style={{ width: 12, height: 12, borderRadius: 99, backgroundColor: '#D4D4D8' }} />
                <div style={{ width: 12, height: 12, borderRadius: 99, backgroundColor: '#D4D4D8' }} />
                <div style={{ width: 12, height: 12, borderRadius: 99, backgroundColor: '#D4D4D8' }} />
              </div>
              <span style={{ fontSize: 23, fontWeight: 700, color: LIGHT_INK, marginLeft: 8 }}>YouTube Studio</span>
              <span style={{ fontSize: 20, color: LIGHT_MUTED, fontFamily: fonts.mono }}>· {cfg.fileName}</span>
            </div>
            <div
              style={{
                padding: '6px 14px',
                borderRadius: 8,
                backgroundColor: LIGHT_S1,
                fontFamily: fonts.mono,
                fontSize: 18,
                fontWeight: 600,
                color: LIGHT_ACCENT,
              }}
            >
              REAL OS INPUT
            </div>
          </div>

          {/* Left Column: Title + Visibility + Status */}
          <div style={{ position: 'absolute', left: 30, top: 90, width: 516 }}>
            <div style={{ fontSize: 18, fontWeight: 700, color: LIGHT_MUTED, textTransform: 'uppercase', letterSpacing: '0.07em', marginBottom: 10 }}>
              Title (required)
            </div>
            <div
              style={{
                height: 82,
                borderRadius: 14,
                border: `2px solid ${studioF >= 31 && studioF < 82 ? LIGHT_ACCENT : LIGHT_LINE}`,
                backgroundColor: LIGHT_BG,
                padding: '0 20px',
                display: 'flex',
                alignItems: 'center',
                fontSize: 28,
                fontWeight: 600,
                color: LIGHT_INK,
              }}
            >
              <span>{typedText}</span>
              {studioF >= 31 && studioF < 86 && Math.floor(f / 7) % 2 === 0 && (
                <span style={{ display: 'inline-block', width: 3, height: 32, backgroundColor: LIGHT_ACCENT, marginLeft: 3 }} />
              )}
            </div>

            {/* Live Upload Progress Bar */}
            <div style={{ marginTop: 26 }}>
              <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: 19, fontWeight: 600, color: LIGHT_MUTED, marginBottom: 8 }}>
                <span>{uploadPct >= 100 ? 'Checks complete · No issues' : 'Uploading HD stream'}</span>
                <span style={{ fontFamily: fonts.mono, color: uploadPct >= 100 ? LIGHT_OK : LIGHT_ACCENT, fontVariantNumeric: 'tabular-nums' }}>
                  {uploadPct}%
                </span>
              </div>
              <div style={{ height: 10, borderRadius: 99, backgroundColor: LIGHT_S1, overflow: 'hidden' }}>
                <div
                  style={{
                    height: '100%',
                    width: `${uploadPct}%`,
                    borderRadius: 99,
                    backgroundColor: uploadPct >= 100 ? LIGHT_OK : LIGHT_ACCENT,
                  }}
                />
              </div>
            </div>

            {/* Visibility Row */}
            <div style={{ marginTop: 32 }}>
              <div style={{ fontSize: 18, fontWeight: 700, color: LIGHT_MUTED, textTransform: 'uppercase', letterSpacing: '0.07em', marginBottom: 12 }}>
                Visibility · Safe Default
              </div>
              <div style={{ display: 'flex', gap: 14 }}>
                <div
                  style={{
                    flex: 1,
                    height: 66,
                    borderRadius: 14,
                    padding: '0 18px',
                    display: 'flex',
                    alignItems: 'center',
                    gap: 12,
                    backgroundColor: privateClicked ? LIGHT_OK_SOFT : LIGHT_S1,
                    border: `2px solid ${privateClicked ? LIGHT_OK : LIGHT_LINE}`,
                  }}
                >
                  <div
                    style={{
                      width: 22,
                      height: 22,
                      borderRadius: 99,
                      border: `2.5px solid ${privateClicked ? LIGHT_OK : LIGHT_MUTED}`,
                      display: 'flex',
                      alignItems: 'center',
                      justifyContent: 'center',
                    }}
                  >
                    {privateClicked && <div style={{ width: 10, height: 10, borderRadius: 99, backgroundColor: LIGHT_OK }} />}
                  </div>
                  <span style={{ fontSize: 23, fontWeight: 700, color: privateClicked ? LIGHT_OK : LIGHT_INK }}>Private draft</span>
                </div>
                <div
                  style={{
                    width: 190,
                    height: 66,
                    borderRadius: 14,
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'center',
                    backgroundColor: LIGHT_S1,
                    border: `1.5px solid ${LIGHT_LINE}`,
                    fontFamily: fonts.mono,
                    fontSize: 20,
                    fontWeight: 600,
                    color: LIGHT_MUTED,
                  }}
                >
                  18:00 UTC
                </div>
              </div>
            </div>
          </div>

          {/* Right Column Preview Metadata below the docked live video */}
          <div style={{ position: 'absolute', left: 584, top: 326, width: 352 }}>
            <div
              style={{
                padding: '14px 16px',
                borderRadius: 14,
                backgroundColor: LIGHT_S1,
                border: `1px solid ${LIGHT_LINE}`,
                fontFamily: fonts.mono,
                fontSize: 17,
                color: LIGHT_MUTED,
                lineHeight: 1.45,
              }}
            >
              <div>video_id: verified</div>
              <div style={{ color: LIGHT_OK, fontWeight: 700 }}>CDP: 0 · Playwright: 0</div>
            </div>

            {/* Schedule / Done Primary Button */}
            <div
              style={{
                marginTop: 22,
                height: 68,
                borderRadius: 14,
                backgroundColor: scheduleClicked ? LIGHT_OK : DARK_BG,
                color: DARK_INK,
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                fontSize: 24,
                fontWeight: 700,
                letterSpacing: '-0.01em',
                transform: `scale(${studioF >= 137 && studioF <= 142 ? 0.96 : 1})`,
              }}
            >
              {scheduleClicked ? 'Scheduled · Private' : 'Schedule upload'}
            </div>
          </div>
        </div>

        {/* Multi-Channel Autonomous Queue Stack below Dialog */}
        <div
          style={{
            position: 'absolute',
            left: 52,
            right: 52,
            top: 804,
            opacity: fleetReveal,
            transform: `translateY(${lerp(28, 0, fleetReveal)}px)`,
          }}
        >
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 14 }}>
            <span style={{ fontSize: 21, fontWeight: 700, letterSpacing: '0.08em', textTransform: 'uppercase', color: LIGHT_MUTED }}>
              LOCAL FLEET QUEUE · ZERO API QUOTA
            </span>
            <span style={{ fontFamily: fonts.mono, fontSize: 19, fontWeight: 700, color: LIGHT_ACCENT }}>
              WIN 11 + MACOS · CHANNELVAULT READY
            </span>
          </div>

          <div style={{ display: 'flex', flexDirection: 'column', gap: 12 }}>
            {cfg.channelNames.map((ch, idx) => {
              const rowP = settle(studioF - (128 + idx * 10), 16);
              const done = idx < 3 || studioF >= 178;
              const pct = done ? 100 : clamp(Math.round(lerp(34, 96, clamp((studioF - 150) / 28, 0, 1))), 34, 99);
              return (
                <div
                  key={ch}
                  style={{
                    height: 74,
                    borderRadius: 16,
                    padding: '0 22px',
                    backgroundColor: LIGHT_CARD,
                    border: `1.5px solid ${done ? 'rgba(30,101,58,0.28)' : LIGHT_LINE}`,
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'space-between',
                    opacity: rowP,
                    transform: `translateY(${lerp(16, 0, rowP)}px)`,
                  }}
                >
                  <div style={{ display: 'flex', alignItems: 'center', gap: 14 }}>
                    <div
                      style={{
                        width: 12,
                        height: 12,
                        borderRadius: 99,
                        backgroundColor: done ? LIGHT_OK : LIGHT_ACCENT,
                      }}
                    />
                    <span style={{ fontSize: 25, fontWeight: 700, color: LIGHT_INK }}>{ch}</span>
                  </div>
                  <div
                    style={{
                      padding: '8px 14px',
                      borderRadius: 10,
                      backgroundColor: done ? LIGHT_OK_SOFT : LIGHT_S1,
                      color: done ? LIGHT_OK : LIGHT_ACCENT,
                      fontFamily: fonts.mono,
                      fontSize: 18,
                      fontWeight: 700,
                      fontVariantNumeric: 'tabular-nums',
                    }}
                  >
                    {done ? 'UPLOADED · PRIVATE' : `UPLOADING ${pct}%`}
                  </div>
                </div>
              );
            })}
          </div>
        </div>

        {/* Biological Curved Mouse Trail SVG + Live OS Pointer */}
        {studioF >= 18 && studioF < STUDIO_LEN - 6 && (
          <>
            <svg
              width={1080}
              height={1350}
              style={{ position: 'absolute', inset: 0, pointerEvents: 'none' }}
            >
              {trailPts.length > 1 && (
                <polyline
                  points={trailPts.map((pt) => `${pt.x.toFixed(1)},${pt.y.toFixed(1)}`).join(' ')}
                  fill="none"
                  stroke={LIGHT_ACCENT}
                  strokeWidth={4}
                  strokeLinecap="round"
                  strokeLinejoin="round"
                  opacity={0.45}
                />
              )}
            </svg>
            <Pointer x={cx} y={cy} press={cPress} />
          </>
        )}
      </AbsoluteFill>

      {/* Layer 2: THE ACTUAL VIRAL HOOK VIDEO — Smoothly zooms from 1080x1350 FULLSCREEN right into the YouTube Studio Preview Box! */}
      {f < LOCKUP_START + 8 && (
        <div
          style={{
            position: 'absolute',
            left: vidX,
            top: vidY + uiDriftY * zoomP,
            width: vidW,
            height: vidH,
            borderRadius: vidR,
            overflow: 'hidden',
            boxShadow: zoomP > 0.05 ? softShadow(0.24 * zoomP) : 'none',
            border: zoomP > 0.05 ? `1.5px solid rgba(10,10,11,${0.14 * zoomP})` : 'none',
            backgroundColor: '#000',
          }}
        >
          <Loop durationInFrames={cfg.loopFrames}>
            <OffthreadVideo
              src={staticFile(cfg.videoSrc)}
              volume={curVideoVol}
              style={{ width: '100%', height: '100%', objectFit: 'cover' }}
            />
          </Loop>
          {/* Subtle live YouTube duration pill appears once docked */}
          {zoomP > 0.7 && (
            <div
              style={{
                position: 'absolute',
                right: 12,
                bottom: 10,
                padding: '4px 10px',
                borderRadius: 6,
                backgroundColor: 'rgba(8,9,10,0.84)',
                color: '#FFFFFF',
                fontFamily: fonts.mono,
                fontSize: 16,
                fontWeight: 700,
                opacity: clamp((zoomP - 0.7) / 0.3, 0, 1),
              }}
            >
              {cfg.durationBadge}
            </div>
          )}
        </div>
      )}

      {/* Layer 3: Carried Dark Wipe -> Clean SCS Pre-Drop Teaser Lockup ("Dropping tonight") */}
      {wipeP > 0 && (
        <AbsoluteFill
          style={{
            backgroundColor: DARK_BG,
            clipPath: `inset(${((1 - wipeP) * 100).toFixed(2)}% 0% 0% 0%)`,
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
              transform: `scale(${lockScale})`,
            }}
          >
            <div
              style={{
                width: 108,
                height: 108,
                borderRadius: 26,
                backgroundColor: '#121417',
                border: `2px solid ${DARK_ACCENT}`,
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                marginBottom: 42,
              }}
            >
              <Img src={staticFile('scs-icon.svg')} style={{ width: 64, height: 64 }} />
            </div>

            <div
              style={{
                fontSize: 22,
                fontWeight: 700,
                letterSpacing: '0.14em',
                textTransform: 'uppercase',
                color: DARK_ACCENT,
                marginBottom: 18,
              }}
            >
              UPLOADER VA · ZERO CDP
            </div>

            <div
              style={{
                fontSize: 78,
                fontWeight: 700,
                letterSpacing: '-0.04em',
                lineHeight: 1.04,
                color: DARK_INK,
              }}
            >
              {cfg.endHeadline1}
              <br />
              <span style={{ color: DARK_ACCENT }}>{cfg.endHeadline2}</span>
            </div>

            <div
              style={{
                marginTop: 28,
                fontSize: 28,
                fontWeight: 500,
                color: '#A1A6AE',
              }}
            >
              Real OS mouse · Port 9222 closed · $0 Free forever
            </div>

            <div
              style={{
                marginTop: 44,
                padding: '20px 38px',
                borderRadius: 16,
                backgroundColor: '#14181D',
                border: `2px solid ${DARK_OK}`,
                color: DARK_OK,
                fontFamily: fonts.mono,
                fontSize: 28,
                fontWeight: 700,
                letterSpacing: '0.01em',
              }}
            >
              Dropping tonight · schreinercontentsystems.com
            </div>
          </div>
        </AbsoluteFill>
      )}
    </AbsoluteFill>
  );
};

export const HookRopeZoomOutFilm: React.FC = () => <HookZoomOutFilm cfg={ROPE_CFG} />;
export const HookDonkeyZoomOutFilm: React.FC = () => <HookZoomOutFilm cfg={DONKEY_CFG} />;
