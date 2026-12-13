// Uploader VA — "THE BEST EVER BUILT" Absolute Aura Drop Kinetic Film (60fps GPU + 2D Canvas, 9:16 + 1:1)
// Scored to `money_reason_we_exist.mp3` ("Money is the anthem of success...").
// Zero nerdy port repetition — pure undisputed #1 dominance, side-by-side "One of these hands isn't real" 2D canvas proof!
import React, { useLayoutEffect, useRef } from 'react';
import { AbsoluteFill, Img, staticFile, useCurrentFrame, useVideoConfig } from 'remotion';
import { clamp, Cues, ease, fonts, Music, settle, type Cue } from '../../kit';

const lerp = (a: number, b: number, t: number) => a + (b - a) * t;

const LIGHT_BG = '#FCFCFC';
const LIGHT_CARD = '#FFFFFF';
const LIGHT_INK = '#0A0A0B';
const LIGHT_MUTED = '#5B5B63';
const LIGHT_LINE = 'rgba(0,0,0,0.10)';
const LIGHT_ACCENT = '#4F6782';
const LIGHT_OK = '#1E653A';
const LIGHT_ERR = '#A13434';

const DARK_BG = '#08090A';
const DARK_INK = '#F7F7F8';
const DARK_ACCENT = '#7A94B0';
const DARK_OK = '#76BE8A';
const DARK_ERR = '#E07A7A';

export const auraBestDuration = 960; // 16.0s @ 60fps

const CUES: Cue[] = [
  { at: 4, src: 'sfx/ui_thump.wav', leadMs: 10, volume: 0.92, rate: 0.96 },
  { at: 108, src: 'sfx/ui_click.wav', leadMs: 10, volume: 0.95, rate: 1.0 },
  { at: 216, src: 'sfx/ui_thump.wav', leadMs: 10, volume: 1.0, rate: 1.04 },
  { at: 330, src: 'sfx/ui_click.wav', leadMs: 10, volume: 0.94, rate: 1.02 },
  { at: 456, src: 'sfx/ui_thump.wav', leadMs: 10, volume: 0.96, rate: 1.0 },
  { at: 576, src: 'sfx/ui_click.wav', leadMs: 10, volume: 0.94, rate: 1.06 },
  { at: 684, src: 'sfx/ui_thump.wav', leadMs: 10, volume: 0.98, rate: 0.98 },
  { at: 780, src: 'sfx/ui_tap.wav', leadMs: 90, volume: 0.92, rate: 1.0 },
];

const gpu = (s: number, ty = 0): React.CSSProperties => ({
  transform: `translate3d(0px, ${ty.toFixed(3)}px, 0.01px) scale3d(${s.toFixed(5)}, ${s.toFixed(5)}, 1)`,
  willChange: 'transform',
  backfaceVisibility: 'hidden',
});

// Side-by-side "One of these hands isn't real" 2D Canvas proof (zero SVG Skia MSAA stepping!)
const DualHumanTraceCanvas: React.FC<{ width: number; height: number; progress: number; variant: 'A' | 'B' }> = ({
  width,
  height,
  progress,
  variant,
}) => {
  const ref = useRef<HTMLCanvasElement | null>(null);
  useLayoutEffect(() => {
    const cv = ref.current;
    if (!cv) return;
    const ctx = cv.getContext('2d');
    if (!ctx) return;
    ctx.setTransform(2, 0, 0, 2, 0, 0);
    ctx.clearRect(0, 0, width, height);

    // Faint subtle calibration grid
    ctx.strokeStyle = 'rgba(10,10,11,0.05)';
    ctx.lineWidth = 1;
    for (let x = 24; x < width; x += 36) {
      ctx.beginPath();
      ctx.moveTo(x, 0);
      ctx.lineTo(x, height);
      ctx.stroke();
    }
    for (let y = 24; y < height; y += 36) {
      ctx.beginPath();
      ctx.moveTo(0, y);
      ctx.lineTo(width, y);
      ctx.stroke();
    }

    const p = clamp(progress, 0, 1);
    const pts: Array<[number, number]> =
      variant === 'A'
        ? [
            [width * 0.12, height * 0.82],
            [width * 0.44, height * 0.22],
            [width * 0.84, height * 0.68],
          ]
        : [
            [width * 0.13, height * 0.8],
            [width * 0.46, height * 0.24],
            [width * 0.82, height * 0.66],
          ];

    // Target waypoints
    for (const [wx, wy] of pts) {
      ctx.beginPath();
      ctx.arc(wx, wy, 10, 0, Math.PI * 2);
      ctx.strokeStyle = 'rgba(79,103,130,0.35)';
      ctx.lineWidth = 2;
      ctx.stroke();
    }

    const totalSteps = 120;
    const drawSteps = Math.max(2, Math.floor(totalSteps * p));
    ctx.beginPath();
    let lx = pts[0][0];
    let ly = pts[0][1];
    for (let i = 0; i <= drawSteps; i++) {
      const t = i / totalSteps;
      let px: number;
      let py: number;
      if (t < 0.52) {
        const s = t / 0.52;
        const u = 1 - s;
        const cx = width * (variant === 'A' ? 0.24 : 0.26);
        const cy = height * (variant === 'A' ? 0.34 : 0.36);
        px = u * u * pts[0][0] + 2 * u * s * cx + s * s * pts[1][0];
        py = u * u * pts[0][1] + 2 * u * s * cy + s * s * pts[1][1];
      } else {
        const s = (t - 0.52) / 0.48;
        const u = 1 - s;
        const cx = width * (variant === 'A' ? 0.68 : 0.66);
        const cy = height * (variant === 'A' ? 0.28 : 0.31);
        px = u * u * pts[1][0] + 2 * u * s * cx + s * s * pts[2][0];
        py = u * u * pts[1][1] + 2 * u * s * cy + s * s * pts[2][1];
      }
      // Subtle organic tremor
      const jitter = Math.sin(i * (variant === 'A' ? 0.9 : 1.05)) * 1.1;
      px += jitter;
      py -= jitter * 0.7;
      if (i === 0) ctx.moveTo(px, py);
      else ctx.lineTo(px, py);
      lx = px;
      ly = py;
    }
    ctx.strokeStyle = LIGHT_ACCENT;
    ctx.lineWidth = 5;
    ctx.lineCap = 'round';
    ctx.lineJoin = 'round';
    ctx.stroke();

    ctx.beginPath();
    ctx.arc(lx, ly, 7, 0, Math.PI * 2);
    ctx.fillStyle = LIGHT_INK;
    ctx.fill();
  }, [width, height, progress, variant]);

  return <canvas ref={ref} width={width * 2} height={height * 2} style={{ width, height, display: 'block' }} />;
};

const AuraBestBase: React.FC = () => {
  const f = useCurrentFrame(); // 60fps
  const { width, height } = useVideoConfig();
  const isSquare = width === height;
  const S = isSquare ? 0.85 : 1.0;
  const drift = Math.sin(f * 0.055) * 3.0;

  const renderAct = () => {
    // 0.00-1.80s: EVERY OTHER UPLOADER IS A TOY
    if (f < 108) {
      const p = settle(f, 24);
      return (
        <AbsoluteFill style={{ backgroundColor: DARK_BG, justifyContent: 'center', alignItems: 'center', padding: 64 }}>
          <div style={{ textAlign: 'center', ...gpu(lerp(0.9, 1.02, p), drift) }}>
            <div style={{ fontSize: Math.round(30 * S), fontWeight: 700, letterSpacing: '0.16em', color: DARK_ACCENT, marginBottom: 20 }}>
              UNFILTERED TRUTH
            </div>
            <div style={{ fontSize: Math.round(92 * S), fontWeight: 800, letterSpacing: '-0.045em', lineHeight: 0.98, color: DARK_INK }}>
              EVERY OTHER
              <br />
              UPLOADER
              <br />
              <span style={{ color: DARK_ACCENT }}>IS A TOY</span>
            </div>
          </div>
        </AbsoluteFill>
      );
    }

    // 1.80-3.60s: $99/MO BOTS KILL MONETIZED CHANNELS
    if (f < 216) {
      const p = settle(f - 108, 22);
      return (
        <AbsoluteFill style={{ backgroundColor: LIGHT_BG, justifyContent: 'center', alignItems: 'center', padding: 64 }}>
          <div style={{ textAlign: 'center', ...gpu(lerp(0.92, 1.03, p)) }}>
            <div style={{ fontFamily: fonts.mono, fontSize: Math.round(52 * S), fontWeight: 800, color: LIGHT_ERR, textDecoration: 'line-through', marginBottom: 16 }}>
              $99/MO WRAPPERS
            </div>
            <div style={{ fontSize: Math.round(82 * S), fontWeight: 800, letterSpacing: '-0.04em', lineHeight: 1.02, color: LIGHT_INK }}>
              FAKE CLICKS
              <br />
              FLAGGED CHANNELS
            </div>
          </div>
        </AbsoluteFill>
      );
    }

    // 3.60-5.50s: WE ENGINEERED THE REAL ONE
    if (f < 330) {
      const p = settle(f - 216, 22);
      return (
        <AbsoluteFill style={{ backgroundColor: DARK_BG, justifyContent: 'center', alignItems: 'center', padding: 64 }}>
          <div style={{ textAlign: 'center', ...gpu(lerp(1.12, 1.0, p), drift) }}>
            <div style={{ fontSize: Math.round(28 * S), fontWeight: 700, letterSpacing: '0.18em', color: DARK_OK, marginBottom: 18 }}>
              SCHREINER CONTENT SYSTEMS
            </div>
            <div style={{ fontSize: Math.round(108 * S), fontWeight: 800, letterSpacing: '-0.045em', lineHeight: 0.96, color: DARK_INK }}>
              WE BUILT
              <br />
              <span style={{ color: DARK_ACCENT }}>THE REAL ONE</span>
            </div>
          </div>
        </AbsoluteFill>
      );
    }

    // 5.50-7.60s: ONE OF THESE HANDS ISN'T REAL (2D Canvas Dual Trace!)
    if (f < 456) {
      const drawP = ease.out(clamp((f - 330) / 86, 0, 1));
      const boxW = isSquare ? 410 : 440;
      const boxH = isSquare ? 280 : 340;
      return (
        <AbsoluteFill style={{ backgroundColor: LIGHT_BG, justifyContent: 'center', alignItems: 'center', padding: 48 }}>
          <div style={{ textAlign: 'center', width: boxW * 2 + 28, ...gpu(1, drift) }}>
            <div style={{ fontSize: Math.round(52 * S), fontWeight: 800, letterSpacing: '-0.035em', color: LIGHT_INK, marginBottom: 28 }}>
              One of these hands isn&apos;t real
            </div>
            <div style={{ display: 'flex', gap: 28, justifyContent: 'center' }}>
              {[
                ['HUMAN', 'A'],
                ['???', 'B'],
              ].map(([lbl, v]) => (
                <div
                  key={v}
                  style={{
                    width: boxW,
                    borderRadius: 22,
                    padding: 20,
                    backgroundColor: LIGHT_CARD,
                    border: `2px solid ${LIGHT_LINE}`,
                  }}
                >
                  <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: 12 }}>
                    <span style={{ padding: '4px 12px', borderRadius: 8, backgroundColor: DARK_BG, color: DARK_INK, fontFamily: fonts.mono, fontSize: 18, fontWeight: 700 }}>
                      {lbl}
                    </span>
                    <span style={{ fontFamily: fonts.mono, fontSize: 18, fontWeight: 700, color: LIGHT_OK }}>LIVE TRACE</span>
                  </div>
                  <DualHumanTraceCanvas width={boxW - 44} height={boxH} progress={drawP} variant={v as 'A' | 'B'} />
                </div>
              ))}
            </div>
            <div style={{ marginTop: 24, fontFamily: fonts.mono, fontSize: Math.round(24 * S), fontWeight: 700, color: LIGHT_ACCENT }}>
              94 / 100 HUMAN PARITY · REAL OS INPUT
            </div>
          </div>
        </AbsoluteFill>
      );
    }

    // 7.60-9.60s: FULL YOUTUBE STUDIO CONTROL
    if (f < 576) {
      const p = settle(f - 456, 22);
      return (
        <AbsoluteFill style={{ backgroundColor: DARK_BG, justifyContent: 'center', alignItems: 'center', padding: 64 }}>
          <div style={{ textAlign: 'center', ...gpu(lerp(0.92, 1.02, p)) }}>
            <div style={{ fontFamily: fonts.mono, fontSize: Math.round(26 * S), fontWeight: 700, letterSpacing: '0.14em', color: DARK_ACCENT, marginBottom: 18 }}>
              NOT A CRIPPLED API TOOL
            </div>
            <div style={{ fontSize: Math.round(86 * S), fontWeight: 800, letterSpacing: '-0.04em', lineHeight: 1.0, color: DARK_INK }}>
              FULL YOUTUBE
              <br />
              STUDIO CONTROL
            </div>
            <div style={{ marginTop: 28, fontSize: Math.round(30 * S), fontWeight: 600, color: DARK_OK }}>
              Monetization · End screens · Private drafts · Scheduling
            </div>
          </div>
        </AbsoluteFill>
      );
    }

    // 9.60-11.40s: BUILT FOR OUR OWN EMPIRE -> $0 FREE FOREVER
    if (f < 684) {
      const p = settle(f - 576, 22);
      return (
        <AbsoluteFill style={{ backgroundColor: LIGHT_BG, justifyContent: 'center', alignItems: 'center', padding: 64 }}>
          <div style={{ textAlign: 'center', ...gpu(lerp(0.9, 1.04, p)) }}>
            <div style={{ fontSize: Math.round(32 * S), fontWeight: 700, color: LIGHT_MUTED, marginBottom: 14 }}>
              BUILT FOR OUR OWN FLEET
            </div>
            <div style={{ fontSize: Math.round(136 * S), fontWeight: 800, letterSpacing: '-0.05em', color: LIGHT_OK, lineHeight: 0.94 }}>
              $0 FREE
            </div>
            <div style={{ marginTop: 22, fontSize: Math.round(30 * S), fontWeight: 700, color: LIGHT_INK }}>
              + SCS ChannelVault Anti-Detect Beta
            </div>
          </div>
        </AbsoluteFill>
      );
    }

    // 11.40-13.00s: THE BEST EVER BUILT
    if (f < 780) {
      const p = settle(f - 684, 20);
      return (
        <AbsoluteFill style={{ backgroundColor: DARK_BG, justifyContent: 'center', alignItems: 'center', padding: 64 }}>
          <div style={{ textAlign: 'center', ...gpu(lerp(0.92, 1.05, p)) }}>
            <div style={{ fontSize: Math.round(98 * S), fontWeight: 800, letterSpacing: '-0.045em', lineHeight: 0.98, color: DARK_INK }}>
              THE BEST
              <br />
              <span style={{ color: DARK_ACCENT }}>EVER BUILT</span>
            </div>
          </div>
        </AbsoluteFill>
      );
    }

    // 13.00-16.00s: SLEEK OBSIDIAN AURA LOCKUP
    const lf = f - 780;
    const lockScale = lerp(0.985, 1.032, clamp(lf / 180, 0, 1));
    return (
      <AbsoluteFill style={{ backgroundColor: DARK_BG, justifyContent: 'center', alignItems: 'center', padding: 64 }}>
        <div style={{ textAlign: 'center', display: 'flex', flexDirection: 'column', alignItems: 'center', ...gpu(lockScale) }}>
          <div
            style={{
              width: Math.round(124 * S),
              height: Math.round(124 * S),
              borderRadius: 30,
              backgroundColor: '#121519',
              border: `2.5px solid ${DARK_ACCENT}`,
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              marginBottom: 42,
            }}
          >
            <Img src={staticFile('scs-icon.svg')} style={{ width: Math.round(74 * S), height: Math.round(74 * S) }} />
          </div>
          <div style={{ fontSize: Math.round(24 * S), fontWeight: 700, letterSpacing: '0.16em', color: DARK_ACCENT, marginBottom: 16 }}>
            UPLOADER VA · SCHREINER CONTENT SYSTEMS
          </div>
          <div style={{ fontSize: Math.round(96 * S), fontWeight: 800, letterSpacing: '-0.045em', lineHeight: 0.98, color: DARK_INK }}>
            DROPPING
            <br />
            <span style={{ color: DARK_ACCENT }}>TONIGHT</span>
          </div>
          <div style={{ marginTop: 24, fontSize: Math.round(28 * S), fontWeight: 500, color: '#A1A6AE' }}>
            Windows 11 + macOS · $0 Free forever
          </div>
          <div
            style={{
              marginTop: 42,
              padding: '22px 42px',
              borderRadius: 999,
              backgroundColor: '#121A16',
              border: `2.5px solid ${DARK_OK}`,
              color: DARK_OK,
              fontFamily: fonts.mono,
              fontSize: Math.round(28 * S),
              fontWeight: 700,
            }}
          >
            schreinercontentsystems.com
          </div>
        </div>
      </AbsoluteFill>
    );
  };

  return (
    <AbsoluteFill style={{ fontFamily: fonts.inter, overflow: 'hidden' }}>
      <Music
        src="teaser_blitz/money_reason_we_exist.mp3"
        startFrom={0}
        enterAt={0}
        endAt={auraBestDuration - 14}
        volume={0.58}
        fadeIn={4}
        fadeOut={38}
      />
      <Cues cues={CUES} />
      {renderAct()}
    </AbsoluteFill>
  );
};

export const AuraBest9x16Film: React.FC = () => <AuraBestBase />;
export const AuraBest1x1Film: React.FC = () => <AuraBestBase />;
