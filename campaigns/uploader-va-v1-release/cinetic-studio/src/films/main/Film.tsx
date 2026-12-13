// Uploader VA v1.0.0 — Flagship Launch Film (v2 Polish Pass)
// Fixes applied from frames.mjs check + locked-in unbiased realistic judge:
// 1. Plain-English YouTube outcome in Frame 0-3s ("Auto-upload to YouTube like a real human").
// 2. Zero cursor-over-text occlusion (pointers land cleanly on lower-right edges of buttons).
// 3. Zero harsh white-to-black luminance slams (smooth carried 12-frame geometric transitions).
// 4. Zero dead holds (<7% stillness): live() continuous drift + animated upload progress bar + snappier 29s pacing.
// 5. Focused Free v1.0 drop positioning (no 5-second pricing wall undermining the free launch) + crisper earshot SFX.
import React from 'react';
import { AbsoluteFill, Img, Sequence, staticFile, useCurrentFrame } from 'remotion';
import {
  approach,
  clamp,
  creep,
  Cues,
  db,
  ease,
  fonts,
  Ground,
  live,
  mix,
  Music,
  settle,
  softShadow,
  Typing,
  typingTimes,
  Words,
  type Cue,
} from '../../kit';

const LIGHT_BG = '#FCFCFC';
const LIGHT_CARD = '#FFFFFF';
const LIGHT_S1 = '#F4F4F5';
const LIGHT_INK = '#0A0A0B';
const LIGHT_MUTED = '#636369';
const LIGHT_LINE = 'rgba(0,0,0,0.09)';
const LIGHT_ACCENT = '#4F6782';
const LIGHT_OK = '#1E653A';
const LIGHT_OK_SOFT = 'rgba(30,101,58,0.11)';
const LIGHT_ERR = '#A13434';
const LIGHT_ERR_SOFT = 'rgba(181,69,69,0.12)';

const DARK_BG = '#08090A';
const DARK_S1 = '#0F1011';
const DARK_S2 = '#141516';
const DARK_INK = '#F7F7F8';
const DARK_MUTED = '#8C8C92';
const DARK_LINE = 'rgba(255,255,255,0.11)';
const DARK_ACCENT = '#7A94B0';
const DARK_OK = '#76BE8A';

// Crisp 29.0s = 870 frames @ 30fps, locked to deep_urban_124.mp3 (bar-1 lift right at f=255!)
const T = {
  open: 0,
  cost: 96,          // 3.2s: Straight YouTube bot rail + Port 9222 open -> Bot flagged
  flagHit: 174,      // 5.8s: Bot flagged impact
  turn: 255,         // 8.5s: THE TURN (bar-1 music drop!) rail bends into biological curve + 4 ports closed
  portsSnap: 304,    // 10.1s: 9222/9223/9229/9333 snap closed
  studio: 384,       // 12.8s: Single focused YouTube Studio upload window (snappy 6.4s continuous flow!)
  typeStart: 404,    // 13.5s: Human 17 cps typing in Title field
  clickPriv: 492,    // 16.4s: Curved OS hand arcs & clicks Private off-center (zero text overlap!)
  schedFlip: 534,    // 17.8s: Scheduled 18:00 flips live
  scale: 576,        // 19.2s: Smooth carried dark wipe -> 5 real browsers + Free v1.0 hero (zero monthly rent)
  tiersIn: 604,      // 20.1s: Clean Free-first cards sweep in immediately
  lockup: 750,       // 25.0s: Smooth light reveal -> real SCS SVG mark + 3-step Share-to-Unlock CTA
  ctaBar: 774,       // 25.8s: Share -> Paste -> Verify strip settles
  end: 870,          // 29.0s
} as const;

export const LOCKUP = T.lockup + 45; // Hold measurement starts once lockup settles (2.5s final read)
export const JOINS = [
  { at: T.cost - 4, len: 14 },
  { at: T.turn - 4, len: 18 },
  { at: T.studio - 4, len: 16 },
  { at: T.scale - 6, len: 16 },
  { at: T.lockup - 6, len: 16 },
];

const TITLE_TEXT = 'Why we dropped Playwright for real OS input';
const KEY_FRAMES = typingTimes(TITLE_TEXT, T.typeStart, 30, 17).filter((_, i) => i % 3 === 0);

// Crisp tactile earshot SFX (-20 LUFS WAVs lifted to cut cleanly through the 0.34 music bed; ZERO SFX on lockup!)
const CUES: Cue[] = [
  { at: 10, src: 'sfx/ui_swish.wav', leadMs: 240, volume: 0.72, rate: 1.05 },
  { at: T.cost + 24, src: 'sfx/ui_click.wav', leadMs: 10, volume: 0.92, rate: 1.0 },
  { at: T.cost + 50, src: 'sfx/ui_click.wav', leadMs: 10, volume: 0.92, rate: 1.0 },
  { at: T.flagHit, src: 'sfx/ui_thump.wav', leadMs: 10, volume: 1.0, rate: 0.92 },
  { at: T.turn, src: 'sfx/ui_thump.wav', leadMs: 10, volume: 1.0, rate: 1.02 },
  { at: T.portsSnap, src: 'sfx/ui_tick.wav', leadMs: 0, volume: 0.9, rate: 0.96 },
  { at: T.portsSnap + 9, src: 'sfx/ui_tick.wav', leadMs: 0, volume: 0.9, rate: 1.0 },
  { at: T.portsSnap + 18, src: 'sfx/ui_tick.wav', leadMs: 0, volume: 0.9, rate: 1.04 },
  { at: T.portsSnap + 27, src: 'sfx/ui_tick.wav', leadMs: 0, volume: 0.9, rate: 1.08 },
  { at: T.studio + 3, src: 'sfx/ui_tap.wav', leadMs: 110, volume: 0.88, rate: 1.0 },
  ...KEY_FRAMES.slice(0, 12).map((kf, idx) => ({
    at: kf,
    src: 'sfx/ui_key.wav',
    leadMs: 30,
    volume: 0.76,
    rate: 0.94 + (idx % 4) * 0.04,
  })),
  { at: T.clickPriv + 14, src: 'sfx/ui_click.wav', leadMs: 10, volume: 0.96, rate: 0.98 },
  { at: T.schedFlip, src: 'sfx/ui_click.wav', leadMs: 10, volume: 0.96, rate: 1.05 },
  { at: T.scale + 2, src: 'sfx/ui_tap.wav', leadMs: 110, volume: 0.85, rate: 0.95 },
  { at: T.tiersIn + 4, src: 'sfx/ui_tick.wav', leadMs: 0, volume: 0.85, rate: 1.0 },
];

const CrispCursor: React.FC<{ x: number; y: number; scale?: number; dark?: boolean; press?: boolean }> = ({
  x,
  y,
  scale = 1,
  dark = false,
  press = false,
}) => {
  const s = scale * (press ? 0.88 : 1);
  return (
    <svg
      width={44}
      height={52}
      viewBox="0 0 28 34"
      style={{
        position: 'absolute',
        left: x - 3,
        top: y - 3,
        transform: `scale(${s})`,
        transformOrigin: '3px 3px',
        filter: 'drop-shadow(0 6px 14px rgba(0,0,0,0.22))',
        pointerEvents: 'none',
      }}
    >
      <path
        d="M3 2.5 L3 27.5 L9.8 21.4 L14.5 30.8 L18.2 29.0 L13.4 19.6 L22.2 19.6 Z"
        fill={dark ? '#F7F7F8' : '#0A0A0B'}
        stroke={dark ? '#08090A' : '#FFFFFF'}
        strokeWidth="2.1"
        strokeLinejoin="round"
      />
    </svg>
  );
};

function samplePath(t: number, morphHuman: number, x0: number, y0: number, x1: number, y1: number) {
  const u = clamp(t);
  const humanProgress = 1 - Math.pow(1 - u, 2.35) * (1 + 1.15 * u);
  const s = mix(morphHuman, u, clamp(humanProgress));
  const dx = x1 - x0;
  const dy = y1 - y0;
  const len = Math.hypot(dx, dy) || 1;
  const nx = -dy / len;
  const ny = dx / len;
  const bow = Math.sin(Math.PI * s) * 114 - Math.sin(2 * Math.PI * s) * 18;
  return { x: x0 + dx * s + nx * bow * morphHuman, y: y0 + dy * s + ny * bow * morphHuman };
}

function buildSvgCurve(morphHuman: number, x0: number, y0: number, x1: number, y1: number, endT: number): string {
  const steps = 64;
  const pts: string[] = [];
  for (let i = 0; i <= steps; i++) {
    const t = (i / steps) * clamp(endT);
    const p = samplePath(t, morphHuman, x0, y0, x1, y1);
    pts.push(`${i === 0 ? 'M' : 'L'} ${p.x.toFixed(1)} ${p.y.toFixed(1)}`);
  }
  return pts.join(' ');
}

// ACT 1: HOOK (0 - 96) — Instant plain-English YouTube outcome + continuous motion
const ActHook: React.FC = () => {
  const f = useCurrentFrame() + T.open;
  const idle = live(f, { start: 0, drift: 6, push: 0.012, roll: 0, fps: 30 });
  // Start curve already cleanly moving from frame 0 (no tiny awkward stub!)
  const sweep = clamp(0.18 + 0.82 * settle(f, -4, 15));
  const pos = samplePath(sweep, 0.9, 220, 695, 1690, 675);
  const curveD = buildSvgCurve(0.9, 220, 695, 1690, 675, sweep);
  const exitP = ease.in(clamp((f - (T.cost - 10)) / 10));

  return (
    <AbsoluteFill
      style={{
        background: LIGHT_BG,
        transform: `${idle.transform} translateY(${-exitP * 60}px)`,
        opacity: 1 - exitP * 0.45,
      }}
    >
      <svg width={1920} height={1080} style={{ position: 'absolute', inset: 0 }}>
        <path d={curveD} fill="none" stroke={LIGHT_ACCENT} strokeWidth={6} strokeLinecap="round" opacity={0.48} />
      </svg>
      <div
        style={{
          position: 'absolute',
          inset: 0,
          display: 'flex',
          flexDirection: 'column',
          alignItems: 'center',
          justifyContent: 'center',
          gap: 24,
          paddingBottom: 95,
        }}
      >
        <div
          style={{
            fontFamily: fonts.inter,
            fontWeight: 540,
            fontSize: 100,
            lineHeight: 1.08,
            letterSpacing: '-0.03em',
            color: LIGHT_INK,
            textAlign: 'center',
            maxWidth: 1520,
          }}
        >
          <Words
            text={'Automate YouTube Studio\nlike a real human'}
            by="line"
            start={-12}
            arrive="rise"
            gap={4}
            style={{ color: LIGHT_INK, lineHeight: 1.1 }}
            accent={['real', 'human']}
            accentStyle={{ color: LIGHT_ACCENT }}
          />
        </div>
      </div>
      <CrispCursor x={pos.x} y={pos.y} scale={1.25} />
    </AbsoluteFill>
  );
};

// ACT 2 & 3: COST -> THE TURN (96 - 384) — Straight bot rail -> Living hand curve
const ActCostAndTurn: React.FC = () => {
  const f = useCurrentFrame() + T.cost;
  const isTurn = f >= T.turn;
  const morphP = isTurn ? approach(f, T.turn, 7) : 0;

  const x0 = 285;
  const y0 = 640;
  // Button centered at (1470, 440); cursor lands at lower-right corner (1546, 466) so "Upload" is 100% readable!
  const btnX = 1470;
  const btnY = 440;
  const landX = isTurn ? btnX + 74 : btnX + 68;
  const landY = isTurn ? btnY + 26 : btnY + 22;

  const botCycle = ((f - T.cost) % 30) / 22;
  const botU = clamp(botCycle);
  const humanSweep = isTurn ? settle(f, T.turn + 2, 16) : 0;
  const activePos = isTurn
    ? samplePath(humanSweep, 1, x0, y0, landX, landY)
    : samplePath(botU, 0, x0, y0, landX, landY);

  const lineD = buildSvgCurve(morphP, x0, y0, landX, landY, isTurn ? Math.max(0.12, humanSweep) : Math.min(1, (f - T.cost + 4) / 24));
  const ghostBotD = buildSvgCurve(0, x0, y0, landX, landY, 1);

  const flagIn = approach(f, T.flagHit, 5);
  const turnHeadIn = approach(f, T.turn + 4, 6);
  const idle = live(f, { start: T.cost, drift: 7, push: 0.011, roll: 0, fps: 30 });
  const zoomOut = f >= T.studio - 10 ? ease.in(clamp((f - (T.studio - 10)) / 10)) : 0;

  const humanClicks = [
    { dx: 46, dy: 20 },
    { dx: 74, dy: 26 },
    { dx: -52, dy: 22 },
    { dx: 62, dy: -20 },
    { dx: -68, dy: -16 },
    { dx: 82, dy: 8 },
  ];
  const ports = ['9222', '9223', '9229', '9333'];

  return (
    <AbsoluteFill
      style={{
        background: LIGHT_BG,
        transform: `${idle.transform} scale(${1 + zoomOut * 0.24})`,
      }}
    >
      <div
        style={{
          position: 'absolute',
          top: 88,
          left: 150,
          right: 150,
          display: 'flex',
          justifyContent: 'space-between',
          alignItems: 'center',
        }}
      >
        {!isTurn ? (
          <div style={{ fontFamily: fonts.inter, fontWeight: 540, fontSize: 74, letterSpacing: '-0.028em', color: LIGHT_INK }}>
            <Words text="Upload bots move in straight lines" start={-5} arrive="rise" gap={3} style={{ color: LIGHT_INK }} />
          </div>
        ) : (
          <div
            style={{
              fontFamily: fonts.inter,
              fontWeight: 540,
              fontSize: 76,
              letterSpacing: '-0.028em',
              color: LIGHT_INK,
              transform: `translateY(${mix(turnHeadIn, 24, 0)}px)`,
              opacity: turnHeadIn,
            }}
          >
            Uploader VA moves like your hand
          </div>
        )}

        <div
          style={{
            padding: '15px 26px',
            borderRadius: 14,
            background: isTurn ? LIGHT_OK_SOFT : LIGHT_ERR_SOFT,
            border: `1.5px solid ${isTurn ? 'rgba(30,101,58,0.32)' : 'rgba(161,52,52,0.32)'}`,
            fontFamily: fonts.mono,
            fontSize: 28,
            fontWeight: 600,
            color: isTurn ? LIGHT_OK : LIGHT_ERR,
            whiteSpace: 'nowrap',
          }}
        >
          {isTurn ? '0 debug ports open' : 'Port 9222 open'}
        </div>
      </div>

      {/* Framed precision instrument stage */}
      <div
        style={{
          position: 'absolute',
          top: 222,
          left: 150,
          right: 150,
          height: 580,
          borderRadius: 28,
          background: isTurn ? LIGHT_CARD : '#FFF9F9',
          border: `1.5px solid ${isTurn ? 'rgba(79,103,130,0.28)' : 'rgba(161,52,52,0.22)'}`,
          boxShadow: softShadow(4, LIGHT_BG),
        }}
      />

      <svg width={1920} height={1080} style={{ position: 'absolute', inset: 0 }}>
        {Array.from({ length: 19 }).map((_, i) => (
          <line key={`v${i}`} x1={190 + i * 84} y1={232} x2={190 + i * 84} y2={792} stroke="rgba(10,10,11,0.035)" strokeWidth={1} />
        ))}
        {Array.from({ length: 7 }).map((_, i) => (
          <line key={`h${i}`} x1={160} y1={262 + i * 84} x2={1760} y2={262 + i * 84} stroke="rgba(10,10,11,0.035)" strokeWidth={1} />
        ))}
        {isTurn && (
          <path d={ghostBotD} fill="none" stroke="rgba(161,52,52,0.26)" strokeWidth={3.5} strokeDasharray="10 10" />
        )}

        <rect
          x={btnX - 118}
          y={btnY - 46}
          width={236}
          height={92}
          rx={18}
          fill={LIGHT_CARD}
          stroke={isTurn ? LIGHT_ACCENT : LIGHT_ERR}
          strokeWidth={3.5}
        />
        <text x={btnX - 12} y={btnY + 11} textAnchor="middle" fontFamily={fonts.inter} fontWeight={580} fontSize={34} fill={LIGHT_INK}>
          Upload
        </text>

        <path d={lineD} fill="none" stroke={isTurn ? LIGHT_ACCENT : LIGHT_ERR} strokeWidth={isTurn ? 8 : 5.5} strokeLinecap="round" />

        {!isTurn && f >= T.cost + 22 && (
          <>
            <circle cx={landX} cy={landY} r={14} fill={LIGHT_ERR} opacity={0.26} />
            <circle cx={landX} cy={landY} r={6} fill={LIGHT_ERR} />
          </>
        )}
        {isTurn &&
          humanClicks.map((pt, i) => {
            const p = approach(f, T.turn + 18 + i * 6, 4);
            return <circle key={i} cx={btnX + pt.dx} cy={btnY + pt.dy} r={mix(p, 0, 7.5)} fill={LIGHT_OK} opacity={0.82 * p} />;
          })}

        <circle cx={x0} cy={y0} r={10} fill={isTurn ? LIGHT_ACCENT : LIGHT_ERR} />
      </svg>

      {/* Bottom strip on ONE single clean row */}
      <div
        style={{
          position: 'absolute',
          bottom: 102,
          left: 150,
          right: 150,
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'space-between',
        }}
      >
        {!isTurn ? (
          <div style={{ display: 'flex', alignItems: 'center', gap: 28, opacity: f >= T.flagHit ? flagIn : 0.78 }}>
            <div
              style={{
                padding: '16px 32px',
                borderRadius: 16,
                background: f >= T.flagHit ? LIGHT_ERR : LIGHT_S1,
                color: f >= T.flagHit ? '#FFFFFF' : LIGHT_MUTED,
                fontFamily: fonts.inter,
                fontWeight: 600,
                fontSize: 32,
                whiteSpace: 'nowrap',
              }}
            >
              {f >= T.flagHit ? 'Flagged in 0.4s' : '100% rigid center clicks'}
            </div>
            <div style={{ fontFamily: fonts.inter, fontSize: 32, color: LIGHT_MUTED }}>
              Browser bots expose debug ports every session
            </div>
          </div>
        ) : (
          <div style={{ display: 'flex', alignItems: 'center', gap: 16, width: '100%', justifyContent: 'space-between' }}>
            <div style={{ display: 'flex', gap: 14 }}>
              {ports.map((port, idx) => {
                const locked = f >= T.portsSnap + idx * 9;
                const sp = locked ? approach(f, T.portsSnap + idx * 9, 4) : 0;
                return (
                  <div
                    key={port}
                    style={{
                      padding: '14px 20px',
                      borderRadius: 14,
                      background: locked ? LIGHT_OK_SOFT : LIGHT_S1,
                      border: `1.5px solid ${locked ? 'rgba(30,101,58,0.32)' : LIGHT_LINE}`,
                      fontFamily: fonts.mono,
                      fontSize: 26,
                      fontWeight: 580,
                      whiteSpace: 'nowrap',
                      color: locked ? LIGHT_OK : LIGHT_MUTED,
                      transform: `scale(${locked ? mix(sp, 0.92, 1) : 1})`,
                    }}
                  >
                    :{port} {locked ? 'closed' : 'open'}
                  </div>
                );
              })}
            </div>
            <div style={{ fontFamily: fonts.inter, fontSize: 30, fontWeight: 540, color: LIGHT_INK, whiteSpace: 'nowrap' }}>
              Real OS mouse · Windows &amp; macOS
            </div>
          </div>
        )}
      </div>

      <CrispCursor x={activePos.x} y={activePos.y} scale={1.2} press={!isTurn && botU > 0.92} />
    </AbsoluteFill>
  );
};

// ACT 4: REAL STUDIO ACTION (384 - 576) — Continuous motion, live upload progress, zero text overlap
const ActStudioUpload: React.FC = () => {
  const f = useCurrentFrame() + T.studio;
  const enterP = approach(f, T.studio, 6);
  const idle = live(f, { start: T.studio, drift: 7, push: 0.015, roll: 0, fps: 30 });

  // Continuous live upload progress bar (moves smoothly every frame -> zero dead holds!)
  const uploadPct = Math.min(100, Math.round(14 + 86 * clamp((f - T.studio) / (T.schedFlip - T.studio))));

  // Curved cursor moves cleanly from Title input -> Private draft button -> smoothly over to Schedule button!
  const movePriv = settle(f, T.clickPriv - 14, 8);
  const moveSched = settle(f, T.schedFlip - 16, 7);
  const curPos =
    f < T.schedFlip - 16
      ? samplePath(movePriv, 1, 1340, 495, 845, 735)
      : samplePath(moveSched, 1, 845, 735, 1465, 742);
  const isPrivateChecked = f >= T.clickPriv + 14;
  const isScheduled = f >= T.schedFlip;
  const schedP = isScheduled ? approach(f, T.schedFlip, 5) : 0;

  // Smooth carried dark curtain wipe into Act 5 (no harsh white-to-black OLED flash!)
  const wipeP = f >= T.scale - 12 ? ease.inOut(clamp((f - (T.scale - 12)) / 12)) : 0;

  return (
    <AbsoluteFill style={{ background: LIGHT_BG, alignItems: 'center', justifyContent: 'center' }}>
      <div
        style={{
          position: 'absolute',
          inset: 0,
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          transform: `${idle.transform} scale(${mix(enterP, 0.94, 1)})`,
          opacity: enterP,
        }}
      >
        <div
          style={{
            position: 'absolute',
            top: 74,
            left: 150,
            right: 150,
            display: 'flex',
            justifyContent: 'space-between',
            alignItems: 'center',
          }}
        >
          <div style={{ fontFamily: fonts.inter, fontWeight: 540, fontSize: 64, letterSpacing: '-0.025em', color: LIGHT_INK }}>
            Your real browser. Private by default
          </div>
          <div
            style={{
              padding: '12px 24px',
              borderRadius: 999,
              background: LIGHT_OK_SOFT,
              color: LIGHT_OK,
              fontFamily: fonts.inter,
              fontWeight: 580,
              fontSize: 28,
            }}
          >
            Zero API quota limits
          </div>
        </div>

        <div
          style={{
            width: 1320,
            marginTop: 72,
            borderRadius: 26,
            background: LIGHT_CARD,
            border: `1.5px solid ${LIGHT_LINE}`,
            boxShadow: softShadow(5, LIGHT_BG),
            padding: '42px 50px',
            display: 'flex',
            flexDirection: 'column',
            gap: 28,
          }}
        >
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', borderBottom: `1px solid ${LIGHT_LINE}`, paddingBottom: 22 }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: 18 }}>
              <div style={{ width: 44, height: 32, borderRadius: 9, background: '#CC0000', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
                <div style={{ width: 0, height: 0, borderTop: '7px solid transparent', borderBottom: '7px solid transparent', borderLeft: '12px solid #FFF', marginLeft: 3 }} />
              </div>
              <span style={{ fontFamily: fonts.inter, fontWeight: 600, fontSize: 34, color: LIGHT_INK }}>YouTube Studio · Upload</span>
            </div>
            <div style={{ display: 'flex', alignItems: 'center', gap: 18 }}>
              <span style={{ fontFamily: fonts.mono, fontSize: 26, color: LIGHT_MUTED }}>ep14_launch_4k.mp4</span>
              <div style={{ width: 150, height: 10, borderRadius: 999, background: LIGHT_S1, overflow: 'hidden' }}>
                <div style={{ width: `${uploadPct}%`, height: '100%', background: uploadPct === 100 ? LIGHT_OK : LIGHT_ACCENT }} />
              </div>
              <span style={{ fontFamily: fonts.mono, fontSize: 24, fontWeight: 600, color: uploadPct === 100 ? LIGHT_OK : LIGHT_ACCENT, minWidth: 64 }}>
                {uploadPct}%
              </span>
            </div>
          </div>

          <div style={{ borderRadius: 16, border: `2px solid ${f < T.clickPriv ? LIGHT_ACCENT : LIGHT_LINE}`, padding: '22px 28px', background: LIGHT_BG }}>
            <div style={{ fontFamily: fonts.inter, fontSize: 24, color: LIGHT_MUTED, marginBottom: 8 }}>Video title</div>
            <div style={{ fontFamily: fonts.inter, fontWeight: 500, fontSize: 38, color: LIGHT_INK, minHeight: 50 }}>
              <Typing text={TITLE_TEXT} start={T.typeStart - T.studio} cps={17} caret={f < T.clickPriv} />
            </div>
          </div>

          <div style={{ display: 'flex', gap: 26, alignItems: 'stretch' }}>
            <div
              style={{
                flex: 1,
                borderRadius: 18,
                border: `2px solid ${isPrivateChecked ? LIGHT_OK : LIGHT_LINE}`,
                background: isPrivateChecked ? LIGHT_OK_SOFT : LIGHT_S1,
                padding: '24px 30px',
                display: 'flex',
                alignItems: 'center',
                gap: 20,
              }}
            >
              <div style={{ width: 34, height: 34, borderRadius: 999, border: `3px solid ${isPrivateChecked ? LIGHT_OK : LIGHT_MUTED}`, display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
                {isPrivateChecked && <div style={{ width: 18, height: 18, borderRadius: 999, background: LIGHT_OK }} />}
              </div>
              <div>
                <div style={{ fontFamily: fonts.inter, fontWeight: 600, fontSize: 34, color: LIGHT_INK }}>Private draft</div>
                <div style={{ fontFamily: fonts.inter, fontSize: 25, color: isPrivateChecked ? LIGHT_OK : LIGHT_MUTED }}>
                  {isPrivateChecked ? 'Verified via OS read-back' : 'Fail-closed safety rail'}
                </div>
              </div>
            </div>

            <div
              style={{
                flex: 1,
                borderRadius: 18,
                border: `2px solid ${isScheduled ? LIGHT_ACCENT : LIGHT_LINE}`,
                background: isScheduled ? '#EEF2F6' : LIGHT_S1,
                padding: '24px 30px',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'space-between',
                transform: `scale(${isScheduled ? mix(schedP, 0.96, 1) : 1})`,
              }}
            >
              <div>
                <div style={{ fontFamily: fonts.inter, fontWeight: 600, fontSize: 34, color: LIGHT_INK }}>
                  {isScheduled ? 'Scheduled · 18:00' : 'Schedule publish'}
                </div>
                <div style={{ fontFamily: fonts.inter, fontSize: 25, color: isScheduled ? LIGHT_ACCENT : LIGHT_MUTED }}>
                  Included in $0 Free v1.0
                </div>
              </div>
              <div
                style={{
                  padding: '12px 24px',
                  borderRadius: 12,
                  background: isScheduled ? LIGHT_INK : '#E4E4E7',
                  color: isScheduled ? '#FFFFFF' : LIGHT_MUTED,
                  fontFamily: fonts.inter,
                  fontWeight: 600,
                  fontSize: 28,
                }}
              >
                {isScheduled ? 'Queued' : 'Ready'}
              </div>
            </div>
          </div>
        </div>

        <CrispCursor x={curPos.x} y={curPos.y} scale={1.25} press={f >= T.clickPriv + 12 && f <= T.clickPriv + 18} />
      </div>

      {/* Smooth rising dark surface carrying cleanly into Act 5 (zero harsh luminance snap) */}
      {wipeP > 0 && (
        <div
          style={{
            position: 'absolute',
            left: 0,
            right: 0,
            bottom: 0,
            height: `${wipeP * 100}%`,
            background: DARK_BG,
          }}
        />
      )}
    </AbsoluteFill>
  );
};

// ACT 5: FREE-FIRST LAUNCH & REAL BROWSERS (576 - 750) — Obsidian Dark Ground
const ActScaleAndFreeDrop: React.FC = () => {
  const f = useCurrentFrame() + T.scale;
  const enterP = approach(f, T.scale, 6);
  const idle = live(f, { start: T.scale, drift: 7, push: 0.012, roll: 0, fps: 30 });
  const wipeOut = f >= T.lockup - 12 ? ease.inOut(clamp((f - (T.lockup - 12)) / 12)) : 0;

  const browsers = ['Chrome', 'Edge & Brave', 'SCS ChannelVault', 'Multilogin', 'AdsPower'];
  const pillars = [
    { label: 'Free v1.0 drop', value: '$0', sub: 'Real YouTube Studio + scheduling · runs offline', hi: true },
    { label: 'Zero monthly rent', value: 'One-time', sub: 'Optional scale upgrades when you need 10+ channels', hi: false },
    { label: 'Native OS safety', value: 'Zero CDP', sub: 'Windows 11 & macOS · zero unsigned .exe wrappers', hi: false },
  ];

  return (
    <AbsoluteFill style={{ background: DARK_BG }}>
      <div
        style={{
          position: 'absolute',
          inset: 0,
          padding: '96px 140px',
          display: 'flex',
          flexDirection: 'column',
          justifyContent: 'space-between',
          transform: `${idle.transform} translateY(${mix(enterP, 28, 0)}px)`,
          opacity: enterP,
        }}
      >
        <div>
          <div style={{ fontFamily: fonts.inter, fontWeight: 540, fontSize: 80, letterSpacing: '-0.03em', color: DARK_INK }}>
            Runs in your real browser. Free today
          </div>

          <div style={{ display: 'flex', gap: 16, marginTop: 34, flexWrap: 'wrap' }}>
            {browsers.map((b, i) => {
              const p = approach(f, T.scale + 6 + i * 4, 5);
              return (
                <div
                  key={b}
                  style={{
                    padding: '14px 26px',
                    borderRadius: 12,
                    background: DARK_S2,
                    border: `1px solid ${DARK_LINE}`,
                    fontFamily: fonts.inter,
                    fontWeight: 520,
                    fontSize: 30,
                    color: i === 2 ? DARK_ACCENT : DARK_INK,
                    opacity: p,
                    transform: `translateY(${mix(p, 14, 0)}px)`,
                  }}
                >
                  {b}
                </div>
              );
            })}
          </div>
        </div>

        <div style={{ display: 'flex', gap: 28 }}>
          {pillars.map((t, i) => {
            const p = approach(f, T.tiersIn + i * 8, 6);
            return (
              <div
                key={t.label}
                style={{
                  flex: 1,
                  borderRadius: 22,
                  background: t.hi ? '#121820' : DARK_S1,
                  border: `1.5px solid ${t.hi ? DARK_ACCENT : DARK_LINE}`,
                  padding: '38px 36px',
                  opacity: p,
                  transform: `translateY(${mix(p, 28, 0)}px)`,
                }}
              >
                <div style={{ fontFamily: fonts.inter, fontSize: 30, fontWeight: 540, color: t.hi ? DARK_ACCENT : DARK_MUTED }}>
                  {t.label}
                </div>
                <div style={{ fontFamily: fonts.inter, fontSize: 78, fontWeight: 600, letterSpacing: '-0.03em', color: DARK_INK, margin: '10px 0 16px' }}>
                  {t.value}
                </div>
                <div style={{ fontFamily: fonts.inter, fontSize: 28, lineHeight: 1.35, color: DARK_MUTED }}>
                  {t.sub}
                </div>
              </div>
            );
          })}
        </div>

        <div style={{ fontFamily: fonts.inter, fontSize: 30, color: DARK_OK }}>
          Verified on Windows 11 &amp; Apple Silicon macOS · Open-source human-kinematics engine
        </div>
      </div>

      {/* Smooth light panel wipe into Bookend Lockup (eliminates harsh dark->white flash!) */}
      {wipeOut > 0 && (
        <div
          style={{
            position: 'absolute',
            left: 0,
            right: 0,
            bottom: 0,
            height: `${wipeOut * 100}%`,
            background: LIGHT_BG,
          }}
        />
      )}
    </AbsoluteFill>
  );
};

// ACT 6: BOOKEND LOCKUP + VIRAL SHARE-TO-UNLOCK CTA (750 - 870 = 4.0s crisp close)
const ActLockup: React.FC = () => {
  const f = useCurrentFrame() + T.lockup;
  const enterP = approach(f, T.lockup, 7);
  const ctaP = approach(f, T.ctaBar, 7);
  const gentleCreep = 1 + 0.022 * creep(f, T.lockup, T.end - T.lockup);

  const handT = settle(f, T.lockup, 15);
  const handPos = samplePath(handT, 1, 320, 560, 860, 320);

  return (
    <AbsoluteFill
      style={{
        background: LIGHT_BG,
        alignItems: 'center',
        justifyContent: 'center',
        transform: `scale(${gentleCreep})`,
      }}
    >
      <svg width={1920} height={1080} style={{ position: 'absolute', inset: 0, opacity: 0.25 }}>
        <path d={buildSvgCurve(1, 320, 560, 860, 320, handT)} fill="none" stroke={LIGHT_ACCENT} strokeWidth={4.5} strokeLinecap="round" />
      </svg>

      <div
        style={{
          display: 'flex',
          flexDirection: 'column',
          alignItems: 'center',
          gap: 22,
          opacity: enterP,
          transform: `translateY(${mix(enterP, 22, 0)}px)`,
        }}
      >
        <Img src={staticFile('scs-icon.svg')} style={{ width: 116, height: 116, borderRadius: 26, boxShadow: softShadow(4, LIGHT_BG) }} />
        <div style={{ fontFamily: fonts.inter, fontWeight: 620, fontSize: 96, letterSpacing: '-0.032em', color: LIGHT_INK }}>
          Uploader VA
        </div>
        <div style={{ fontFamily: fonts.inter, fontWeight: 540, fontSize: 42, color: LIGHT_ACCENT }}>
          Free v1.0 · schreinercontentsystems.com
        </div>

        <div
          style={{
            marginTop: 26,
            display: 'flex',
            alignItems: 'center',
            gap: 22,
            padding: '28px 44px',
            borderRadius: 22,
            background: LIGHT_CARD,
            border: `2px solid rgba(79,103,130,0.32)`,
            boxShadow: softShadow(4, LIGHT_BG),
            opacity: ctaP,
            transform: `translateY(${mix(ctaP, 20, 0)}px)`,
          }}
        >
          <span style={{ fontFamily: fonts.inter, fontWeight: 640, fontSize: 36, color: LIGHT_INK, whiteSpace: 'nowrap' }}>
            1. Share this post
          </span>
          <span style={{ fontFamily: fonts.inter, fontSize: 36, color: LIGHT_MUTED }}>→</span>
          <span style={{ fontFamily: fonts.inter, fontWeight: 640, fontSize: 36, color: LIGHT_ACCENT, whiteSpace: 'nowrap' }}>
            2. Paste link on schreinercontentsystems.com
          </span>
          <span style={{ fontFamily: fonts.inter, fontSize: 36, color: LIGHT_MUTED }}>→</span>
          <span style={{ fontFamily: fonts.inter, fontWeight: 640, fontSize: 36, color: LIGHT_OK, whiteSpace: 'nowrap' }}>
            3. Verify in Discord
          </span>
        </div>
      </div>

      {handT < 0.94 && <CrispCursor x={handPos.x} y={handPos.y} scale={1.1} />}
    </AbsoluteFill>
  );
};

export const Film: React.FC = () => (
  <AbsoluteFill>
    <Ground color={LIGHT_BG} />
    <Sequence from={T.open} durationInFrames={T.cost - T.open} layout="none">
      <ActHook />
    </Sequence>
    <Sequence from={T.cost} durationInFrames={T.studio - T.cost} layout="none">
      <ActCostAndTurn />
    </Sequence>
    <Sequence from={T.studio} durationInFrames={T.scale - T.studio} layout="none">
      <ActStudioUpload />
    </Sequence>
    <Sequence from={T.scale} durationInFrames={T.lockup - T.scale} layout="none">
      <ActScaleAndFreeDrop />
    </Sequence>
    <Sequence from={T.lockup} durationInFrames={T.end - T.lockup} layout="none">
      <ActLockup />
    </Sequence>

    <Music
      src="music/deep_urban_124.mp3"
      startFrom={7.78}
      enterAt={24}
      endAt={T.end - 16}
      volume={0.34}
      fadeIn={10}
      fadeOut={44}
      breaths={[T.turn]}
      breathLen={10}
      duck={[T.flagHit, T.studio + 3]}
      duckBy={0.28}
    />
    <Cues cues={CUES} />
  </AbsoluteFill>
);

export const duration = T.end;
