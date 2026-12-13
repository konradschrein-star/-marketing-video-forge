// Uploader VA Teaser Blitz — 60fps Zero-Jitter GPU + 2D Canvas Kinetic "DROPPING TONIGHT" FOMO Teaser (9:16 + 1:1)
// Rule §49 compliant: 60fps, GPU translate3d(..., 0.01px) scale3d(...) + willChange: 'transform', 2D <canvas> curve drawing (ZERO SVG MSAA stepping!).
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

export const tonightKineticDuration = 900; // 15.0s @ 60fps, locked to palantir_it_begins_edit.mp3 (drop @ f=128)

const CUES: Cue[] = [
  { at: 4, src: 'sfx/ui_thump.wav', leadMs: 10, volume: 0.9, rate: 0.98 },
  { at: 64, src: 'sfx/ui_thump.wav', leadMs: 10, volume: 0.95, rate: 1.04 },
  { at: 128, src: 'sfx/ui_thump.wav', leadMs: 10, volume: 1.0, rate: 1.0 },
  { at: 192, src: 'sfx/ui_click.wav', leadMs: 10, volume: 0.92, rate: 1.0 },
  { at: 264, src: 'sfx/ui_thump.wav', leadMs: 10, volume: 0.96, rate: 1.05 },
  { at: 340, src: 'sfx/ui_tick.wav', leadMs: 0, volume: 0.88, rate: 0.98 },
  { at: 368, src: 'sfx/ui_tick.wav', leadMs: 0, volume: 0.88, rate: 1.04 },
  { at: 396, src: 'sfx/ui_tick.wav', leadMs: 0, volume: 0.88, rate: 1.1 },
  { at: 432, src: 'sfx/ui_click.wav', leadMs: 10, volume: 0.96, rate: 0.96 },
  { at: 524, src: 'sfx/ui_thump.wav', leadMs: 10, volume: 0.95, rate: 1.02 },
  { at: 708, src: 'sfx/ui_tap.wav', leadMs: 90, volume: 0.9, rate: 1.0 },
];

// 2D Canvas curve comparison (zero SVG Skia MSAA stepping!)
const KinematicsCanvas: React.FC<{ width: number; height: number; progress: number; kind: 'bot' | 'human' }> = ({
  width,
  height,
  progress,
  kind,
}) => {
  const ref = useRef<HTMLCanvasElement | null>(null);
  useLayoutEffect(() => {
    const cv = ref.current;
    if (!cv) return;
    const ctx = cv.getContext('2d');
    if (!ctx) return;
    const dpr = 2;
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    ctx.clearRect(0, 0, width, height);

    const p = clamp(progress, 0, 1);
    const x0 = 24;
    const x1 = width - 24;

    ctx.lineCap = 'round';
    ctx.lineJoin = 'round';
    if (kind === 'bot') {
      const y = height * 0.5;
      const curX = lerp(x0, x1, p);
      ctx.beginPath();
      ctx.moveTo(x0, y);
      ctx.lineTo(curX, y);
      ctx.strokeStyle = LIGHT_ERR;
      ctx.lineWidth = 6.5;
      ctx.stroke();
      ctx.beginPath();
      ctx.arc(curX, y, 9, 0, Math.PI * 2);
      ctx.fillStyle = LIGHT_ERR;
      ctx.fill();
    } else {
      const steps = 80;
      const n = Math.max(2, Math.floor(steps * p));
      ctx.beginPath();
      let lx = x0;
      let ly = height * 0.78;
      for (let i = 0; i <= n; i++) {
        const t = i / steps;
        const u = 1 - t;
        // Cubic bezier matching Sigma-Lognormal arc
        const px = u * u * u * x0 + 3 * u * u * t * (width * 0.28) + 3 * u * t * t * (width * 0.58) + t * t * t * x1;
        const py =
          u * u * u * (height * 0.78) +
          3 * u * u * t * (height * 0.14) +
          3 * u * t * t * (height * 0.2) +
          t * t * t * (height * 0.52);
        if (i === 0) ctx.moveTo(px, py);
        else ctx.lineTo(px, py);
        lx = px;
        ly = py;
      }
      ctx.strokeStyle = LIGHT_ACCENT;
      ctx.lineWidth = 7;
      ctx.stroke();
      ctx.beginPath();
      ctx.arc(lx, ly, 9, 0, Math.PI * 2);
      ctx.fillStyle = LIGHT_OK;
      ctx.fill();
    }
  }, [width, height, progress, kind]);

  return <canvas ref={ref} width={width * 2} height={height * 2} style={{ width, height, display: 'block' }} />;
};

const gpu = (s: number, ty = 0): React.CSSProperties => ({
  transform: `translate3d(0px, ${ty.toFixed(3)}px, 0.01px) scale3d(${s.toFixed(5)}, ${s.toFixed(5)}, 1)`,
  willChange: 'transform',
  backfaceVisibility: 'hidden',
});

const TonightKineticBase: React.FC = () => {
  const f = useCurrentFrame(); // 60fps
  const { width, height } = useVideoConfig();
  const isSquare = width === height;
  const S = isSquare ? 0.86 : 1.0;
  const beatBreath = Math.sin(f * 0.06) * 3.0;

  const renderBeat = () => {
    if (f < 64) {
      const p = settle(f, 24);
      return (
        <AbsoluteFill style={{ backgroundColor: LIGHT_BG, justifyContent: 'center', alignItems: 'center', padding: 64 }}>
          <div
            style={{
              textAlign: 'center',
              fontSize: Math.round(118 * S),
              fontWeight: 800,
              letterSpacing: '-0.045em',
              lineHeight: 0.96,
              color: LIGHT_INK,
              ...gpu(lerp(0.88, 1.02, p), beatBreath),
            }}
          >
            WE&apos;RE
            <br />
            DOING
            <br />
            <span style={{ color: LIGHT_ACCENT }}>IT</span>
          </div>
        </AbsoluteFill>
      );
    }

    if (f < 128) {
      const p = settle(f - 64, 24);
      return (
        <AbsoluteFill style={{ backgroundColor: LIGHT_BG, justifyContent: 'center', alignItems: 'center', padding: 64 }}>
          <div style={{ textAlign: 'center', ...gpu(lerp(0.86, 1.05, p)) }}>
            <div style={{ fontSize: Math.round(30 * S), fontWeight: 700, letterSpacing: '0.18em', color: LIGHT_MUTED, marginBottom: 16 }}>
              WE NEVER PLANNED TO RELEASE IT
            </div>
            <div style={{ fontSize: Math.round(142 * S), fontWeight: 800, letterSpacing: '-0.05em', lineHeight: 0.95, color: LIGHT_ACCENT }}>
              TONIGHT
            </div>
          </div>
        </AbsoluteFill>
      );
    }

    if (f < 192) {
      const p = settle(f - 128, 20);
      return (
        <AbsoluteFill style={{ backgroundColor: DARK_BG, justifyContent: 'center', alignItems: 'center', padding: 64 }}>
          <div style={{ textAlign: 'center', ...gpu(lerp(1.14, 1.0, p), beatBreath) }}>
            <div style={{ fontSize: Math.round(28 * S), fontWeight: 700, letterSpacing: '0.18em', color: DARK_ACCENT, marginBottom: 18 }}>
              THE REAL ONE
            </div>
            <div style={{ fontSize: Math.round(118 * S), fontWeight: 800, letterSpacing: '-0.045em', lineHeight: 0.96, color: DARK_INK }}>
              UPLOADER VA
            </div>
            <div style={{ marginTop: 24, fontFamily: fonts.mono, fontSize: Math.round(28 * S), fontWeight: 700, color: DARK_OK }}>
              ZERO PLAYWRIGHT · ZERO CDP
            </div>
          </div>
        </AbsoluteFill>
      );
    }

    if (f < 264) {
      const drawP = ease.out(clamp((f - 192) / 52, 0, 1));
      const cardW = isSquare ? 880 : 920;
      const cw = cardW - 64;
      return (
        <AbsoluteFill style={{ backgroundColor: LIGHT_BG, justifyContent: 'center', alignItems: 'center', padding: 48 }}>
          <div style={{ width: cardW, display: 'flex', flexDirection: 'column', gap: 26, ...gpu(1, beatBreath) }}>
            <div style={{ borderRadius: 24, padding: 30, backgroundColor: LIGHT_CARD, border: '2px solid rgba(161,52,52,0.28)' }}>
              <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: 16 }}>
                <span style={{ fontSize: Math.round(26 * S), fontWeight: 800, color: LIGHT_ERR }}>PLAYWRIGHT BOT</span>
                <span style={{ fontFamily: fonts.mono, fontSize: Math.round(22 * S), fontWeight: 700, color: LIGHT_ERR }}>STRAIGHT LINE · FLAGGED</span>
              </div>
              <KinematicsCanvas width={cw} height={110} progress={drawP} kind="bot" />
            </div>

            <div style={{ borderRadius: 24, padding: 30, backgroundColor: LIGHT_CARD, border: `2px solid ${LIGHT_ACCENT}` }}>
              <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: 16 }}>
                <span style={{ fontSize: Math.round(26 * S), fontWeight: 800, color: LIGHT_INK }}>UPLOADER VA</span>
                <span style={{ fontFamily: fonts.mono, fontSize: Math.round(22 * S), fontWeight: 700, color: LIGHT_OK }}>94 / 100 HUMAN PARITY</span>
              </div>
              <KinematicsCanvas width={cw} height={130} progress={drawP} kind="human" />
            </div>
          </div>
        </AbsoluteFill>
      );
    }

    if (f < 336) {
      const p = settle(f - 264, 24);
      return (
        <AbsoluteFill style={{ backgroundColor: DARK_BG, justifyContent: 'center', alignItems: 'center', padding: 64 }}>
          <div style={{ textAlign: 'center', ...gpu(lerp(0.9, 1.03, p)) }}>
            <div style={{ fontFamily: fonts.mono, fontSize: Math.round(28 * S), fontWeight: 700, color: DARK_ACCENT, marginBottom: 18 }}>
              ZERO BOT FINGERPRINTS
            </div>
            <div style={{ fontSize: Math.round(124 * S), fontWeight: 800, letterSpacing: '-0.045em', color: DARK_OK, lineHeight: 0.96 }}>
              REAL HANDS
            </div>
            <div style={{ marginTop: 22, fontSize: Math.round(32 * S), fontWeight: 600, color: DARK_INK }}>
              Indistinguishable from a human editor
            </div>
          </div>
        </AbsoluteFill>
      );
    }

    if (f < 432) {
      const lf = f - 336;
      const items = ['Monetization toggles', 'End-screen templates', 'Private draft default', 'Zero API quota limits'];
      return (
        <AbsoluteFill style={{ backgroundColor: LIGHT_BG, justifyContent: 'center', alignItems: 'center', padding: 56 }}>
          <div style={{ width: isSquare ? 840 : 880 }}>
            <div style={{ fontSize: Math.round(24 * S), fontWeight: 700, letterSpacing: '0.12em', color: LIGHT_ACCENT, marginBottom: 14 }}>
              FULL YOUTUBE STUDIO CONTROL
            </div>
            <div style={{ fontSize: Math.round(62 * S), fontWeight: 800, letterSpacing: '-0.035em', color: LIGHT_INK, marginBottom: 34, lineHeight: 1.05 }}>
              Everything the API blocks
            </div>
            <div style={{ display: 'flex', flexDirection: 'column', gap: 16 }}>
              {items.map((txt, i) => {
                const rp = settle(lf - i * 14, 24);
                return (
                  <div
                    key={txt}
                    style={{
                      padding: '22px 26px',
                      borderRadius: 18,
                      backgroundColor: LIGHT_CARD,
                      border: `1.5px solid ${LIGHT_LINE}`,
                      display: 'flex',
                      justifyContent: 'space-between',
                      alignItems: 'center',
                      opacity: rp,
                      ...gpu(1, lerp(16, 0, rp)),
                    }}
                  >
                    <span style={{ fontSize: Math.round(32 * S), fontWeight: 700, color: LIGHT_INK }}>{txt}</span>
                    <span style={{ fontFamily: fonts.mono, fontSize: Math.round(22 * S), fontWeight: 700, color: LIGHT_OK }}>LIVE</span>
                  </div>
                );
              })}
            </div>
          </div>
        </AbsoluteFill>
      );
    }

    if (f < 522) {
      const p = settle(f - 432, 24);
      return (
        <AbsoluteFill style={{ backgroundColor: DARK_BG, justifyContent: 'center', alignItems: 'center', padding: 64 }}>
          <div style={{ width: isSquare ? 820 : 860, display: 'flex', flexDirection: 'column', gap: 26, ...gpu(lerp(0.94, 1.02, p)) }}>
            <div
              style={{
                padding: '32px 36px',
                borderRadius: 22,
                backgroundColor: '#14161A',
                border: '1.5px solid rgba(255,255,255,0.08)',
                display: 'flex',
                justifyContent: 'space-between',
                alignItems: 'center',
              }}
            >
              <span style={{ fontSize: Math.round(34 * S), fontWeight: 600, color: '#8A9099' }}>Playwright wrappers</span>
              <span style={{ fontFamily: fonts.mono, fontSize: Math.round(44 * S), fontWeight: 700, color: DARK_ERR, textDecoration: 'line-through' }}>
                $99/mo
              </span>
            </div>
            <div
              style={{
                padding: '38px 36px',
                borderRadius: 24,
                backgroundColor: '#121A17',
                border: `2.5px solid ${DARK_OK}`,
                display: 'flex',
                justifyContent: 'space-between',
                alignItems: 'center',
              }}
            >
              <div>
                <div style={{ fontSize: Math.round(40 * S), fontWeight: 800, color: DARK_INK }}>Uploader VA Free</div>
                <div style={{ fontSize: Math.round(23 * S), fontWeight: 600, color: DARK_OK, marginTop: 6 }}>Single-channel scheduling included</div>
              </div>
              <span style={{ fontFamily: fonts.mono, fontSize: Math.round(68 * S), fontWeight: 800, color: DARK_OK }}>$0</span>
            </div>
          </div>
        </AbsoluteFill>
      );
    }

    if (f < 618) {
      const p = settle(f - 522, 24);
      return (
        <AbsoluteFill style={{ backgroundColor: LIGHT_BG, justifyContent: 'center', alignItems: 'center', padding: 64 }}>
          <div style={{ textAlign: 'center', ...gpu(lerp(0.92, 1.02, p)) }}>
            <div style={{ fontFamily: fonts.mono, fontSize: Math.round(24 * S), fontWeight: 700, letterSpacing: '0.12em', color: LIGHT_ACCENT, marginBottom: 18 }}>
              COMPANION DROP
            </div>
            <div style={{ fontSize: Math.round(84 * S), fontWeight: 800, letterSpacing: '-0.04em', lineHeight: 1.0, color: LIGHT_INK }}>
              + CHANNELVAULT
              <br />
              <span style={{ color: LIGHT_ACCENT }}>BETA</span>
            </div>
            <div style={{ marginTop: 26, fontSize: Math.round(30 * S), fontWeight: 600, color: LIGHT_MUTED }}>
              Local encrypted profiles · Zero monthly seats
            </div>
          </div>
        </AbsoluteFill>
      );
    }

    if (f < 708) {
      const p = settle(f - 618, 24);
      return (
        <AbsoluteFill style={{ backgroundColor: DARK_BG, justifyContent: 'center', alignItems: 'center', padding: 64 }}>
          <div style={{ textAlign: 'center', ...gpu(lerp(0.92, 1.04, p)) }}>
            <div style={{ fontSize: Math.round(88 * S), fontWeight: 800, letterSpacing: '-0.04em', lineHeight: 1.02, color: DARK_INK }}>
              WIN 11 + MACOS
            </div>
            <div style={{ marginTop: 22, fontFamily: fonts.mono, fontSize: Math.round(30 * S), fontWeight: 700, color: DARK_ACCENT }}>
              100% LOCAL · 66 MCP TOOLS
            </div>
          </div>
        </AbsoluteFill>
      );
    }

    const lf = f - 708;
    const lockScale = lerp(0.985, 1.032, clamp(lf / 192, 0, 1));
    return (
      <AbsoluteFill style={{ backgroundColor: LIGHT_BG, justifyContent: 'center', alignItems: 'center', padding: 64 }}>
        <div style={{ textAlign: 'center', display: 'flex', flexDirection: 'column', alignItems: 'center', ...gpu(lockScale) }}>
          <div
            style={{
              width: Math.round(120 * S),
              height: Math.round(120 * S),
              borderRadius: 28,
              backgroundColor: DARK_BG,
              border: `2.5px solid ${LIGHT_ACCENT}`,
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              marginBottom: 40,
            }}
          >
            <Img src={staticFile('scs-icon.svg')} style={{ width: Math.round(70 * S), height: Math.round(70 * S) }} />
          </div>
          <div style={{ fontSize: Math.round(24 * S), fontWeight: 700, letterSpacing: '0.14em', color: LIGHT_ACCENT, marginBottom: 16 }}>
            ZERO-CDP UPLOADER · HUMAN KINEMATICS
          </div>
          <div style={{ fontSize: Math.round(92 * S), fontWeight: 800, letterSpacing: '-0.045em', lineHeight: 0.98, color: LIGHT_INK }}>
            DROPPING
            <br />
            <span style={{ color: LIGHT_ACCENT }}>TONIGHT</span>
          </div>
          <div style={{ marginTop: 24, fontSize: Math.round(28 * S), fontWeight: 600, color: LIGHT_MUTED }}>
            Real OS mouse · $0 Free forever
          </div>
          <div
            style={{
              marginTop: 40,
              padding: '20px 38px',
              borderRadius: 999,
              backgroundColor: DARK_BG,
              color: DARK_INK,
              fontFamily: fonts.mono,
              fontSize: Math.round(26 * S),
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
        src="teaser_blitz/palantir_it_begins_edit.mp3"
        startFrom={0}
        enterAt={0}
        endAt={tonightKineticDuration - 12}
        volume={0.56}
        fadeIn={4}
        fadeOut={36}
      />
      <Cues cues={CUES} />
      {renderBeat()}
    </AbsoluteFill>
  );
};

export const TonightKinetic9x16Film: React.FC = () => <TonightKineticBase />;
export const TonightKinetic1x1Film: React.FC = () => <TonightKineticBase />;
