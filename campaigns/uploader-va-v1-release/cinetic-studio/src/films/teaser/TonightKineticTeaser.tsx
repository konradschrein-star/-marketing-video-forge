// Uploader VA Teaser Blitz — Kinetic "DROPPING TONIGHT" FOMO Teaser (9:16 + 1:1)
// Upgraded cinetic Remotion 4 successor to 04_teaser_kinetic_fomo, locked to palantir_it_begins_edit.mp3 (drop @ 2.15s = f65).
// Zero trailing periods on kinetic headlines, real SCS tokens, real biological curve vs straight bot line, ChannelVault Beta bonus.
import React from 'react';
import { AbsoluteFill, Img, staticFile, useCurrentFrame, useVideoConfig } from 'remotion';
import { clamp, Cues, ease, fonts, Music, settle, type Cue } from '../../kit';

const lerp = (a: number, b: number, t: number) => a + (b - a) * t;

const LIGHT_BG = '#FCFCFC';
const LIGHT_CARD = '#FFFFFF';
const LIGHT_S1 = '#F4F4F5';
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

export const tonightKineticDuration = 450; // 15.0s @ 30fps, exact match to palantir_it_begins_edit.mp3

const CUES: Cue[] = [
  { at: 2, src: 'sfx/ui_thump.wav', leadMs: 10, volume: 0.9, rate: 0.98 },
  { at: 32, src: 'sfx/ui_thump.wav', leadMs: 10, volume: 0.95, rate: 1.04 },
  { at: 64, src: 'sfx/ui_thump.wav', leadMs: 10, volume: 1.0, rate: 1.0 },
  { at: 96, src: 'sfx/ui_click.wav', leadMs: 10, volume: 0.92, rate: 1.0 },
  { at: 132, src: 'sfx/ui_thump.wav', leadMs: 10, volume: 0.96, rate: 1.05 },
  { at: 170, src: 'sfx/ui_tick.wav', leadMs: 0, volume: 0.88, rate: 0.98 },
  { at: 184, src: 'sfx/ui_tick.wav', leadMs: 0, volume: 0.88, rate: 1.04 },
  { at: 198, src: 'sfx/ui_tick.wav', leadMs: 0, volume: 0.88, rate: 1.1 },
  { at: 216, src: 'sfx/ui_click.wav', leadMs: 10, volume: 0.96, rate: 0.96 },
  { at: 262, src: 'sfx/ui_thump.wav', leadMs: 10, volume: 0.95, rate: 1.02 },
  { at: 354, src: 'sfx/ui_tap.wav', leadMs: 90, volume: 0.9, rate: 1.0 },
];

const TonightKineticBase: React.FC = () => {
  const f = useCurrentFrame();
  const { width, height } = useVideoConfig();
  const isSquare = width === height;
  const S = isSquare ? 0.86 : 1.0;

  const beatBreath = Math.sin(f * 0.12) * 3.5;

  const renderBeat = () => {
    // 0.00-1.07s: WE'RE DOING IT
    if (f < 32) {
      const p = settle(f, 12);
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
              transform: `scale(${lerp(0.88, 1.02, p)}) translateY(${beatBreath}px)`,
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

    // 1.07-2.13s: TONIGHT
    if (f < 64) {
      const lf = f - 32;
      const p = settle(lf, 12);
      return (
        <AbsoluteFill style={{ backgroundColor: LIGHT_BG, justifyContent: 'center', alignItems: 'center', padding: 64 }}>
          <div
            style={{
              textAlign: 'center',
              transform: `scale(${lerp(0.86, 1.06, p)})`,
            }}
          >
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

    // 2.13-3.20s: BEAT DROP — UPLOADER VA / ZERO CDP
    if (f < 96) {
      const lf = f - 64;
      const p = settle(lf, 10);
      return (
        <AbsoluteFill style={{ backgroundColor: DARK_BG, justifyContent: 'center', alignItems: 'center', padding: 64 }}>
          <div style={{ textAlign: 'center', transform: `scale(${lerp(1.16, 1.0, p)}) translateY(${beatBreath}px)` }}>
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

    // 3.20-4.40s: LIVE BOT VS HUMAN CURVE COMPARISON
    if (f < 132) {
      const lf = f - 96;
      const drawP = ease.out(clamp(lf / 26, 0, 1));
      const cardW = isSquare ? 880 : 920;
      const svgW = cardW - 64;
      const botX = lerp(24, svgW - 24, drawP);
      return (
        <AbsoluteFill style={{ backgroundColor: LIGHT_BG, justifyContent: 'center', alignItems: 'center', padding: 48 }}>
          <div style={{ width: cardW, display: 'flex', flexDirection: 'column', gap: 26, transform: `translateY(${beatBreath}px)` }}>
            {/* Bot card */}
            <div style={{ borderRadius: 24, padding: 30, backgroundColor: LIGHT_CARD, border: `2px solid rgba(161,52,52,0.28)` }}>
              <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: 16 }}>
                <span style={{ fontSize: Math.round(26 * S), fontWeight: 800, color: LIGHT_ERR }}>PLAYWRIGHT BOT</span>
                <span style={{ fontFamily: fonts.mono, fontSize: Math.round(22 * S), fontWeight: 700, color: LIGHT_ERR }}>STRAIGHT LINE · FLAGGED</span>
              </div>
              <svg width={svgW} height={110}>
                <line x1={24} y1={55} x2={botX} y2={55} stroke={LIGHT_ERR} strokeWidth={6} strokeLinecap="round" />
                <circle cx={botX} cy={55} r={9} fill={LIGHT_ERR} />
              </svg>
            </div>

            {/* Human curve card */}
            <div style={{ borderRadius: 24, padding: 30, backgroundColor: LIGHT_CARD, border: `2px solid ${LIGHT_ACCENT}` }}>
              <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: 16 }}>
                <span style={{ fontSize: Math.round(26 * S), fontWeight: 800, color: LIGHT_INK }}>UPLOADER VA</span>
                <span style={{ fontFamily: fonts.mono, fontSize: Math.round(22 * S), fontWeight: 700, color: LIGHT_OK }}>94 / 100 HUMAN PARITY</span>
              </div>
              <svg width={svgW} height={130}>
                <path
                  d={`M 24 98 C ${svgW * 0.28} 18, ${svgW * 0.56} 26, ${svgW - 24} 64`}
                  fill="none"
                  stroke={LIGHT_ACCENT}
                  strokeWidth={7}
                  strokeLinecap="round"
                  strokeDasharray={1000}
                  strokeDashoffset={1000 * (1 - drawP)}
                />
              </svg>
            </div>
          </div>
        </AbsoluteFill>
      );
    }

    // 4.40-5.60s: PORT 9222 CLOSED
    if (f < 168) {
      const lf = f - 132;
      const p = settle(lf, 12);
      return (
        <AbsoluteFill style={{ backgroundColor: DARK_BG, justifyContent: 'center', alignItems: 'center', padding: 64 }}>
          <div style={{ textAlign: 'center', transform: `scale(${lerp(0.9, 1.03, p)})` }}>
            <div style={{ fontFamily: fonts.mono, fontSize: Math.round(30 * S), fontWeight: 700, color: DARK_ACCENT, marginBottom: 18 }}>
              PORT 9222 · 9223 · 9229 · 9333
            </div>
            <div style={{ fontSize: Math.round(132 * S), fontWeight: 800, letterSpacing: '-0.045em', color: DARK_OK, lineHeight: 0.98 }}>
              CLOSED
            </div>
            <div style={{ marginTop: 22, fontSize: Math.round(32 * S), fontWeight: 600, color: DARK_INK }}>
              Real OS mouse &amp; real keyboard
            </div>
          </div>
        </AbsoluteFill>
      );
    }

    // 5.60-7.20s: FULL YOUTUBE STUDIO CONTROL (not crippled API!)
    if (f < 216) {
      const lf = f - 168;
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
                const rp = settle(lf - i * 7, 12);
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
                      transform: `translateY(${lerp(16, 0, rp)}px)`,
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

    // 7.20-8.70s: $99/MO BOTS -> $0 FREE FOREVER
    if (f < 261) {
      const lf = f - 216;
      const p = settle(lf, 12);
      return (
        <AbsoluteFill style={{ backgroundColor: DARK_BG, justifyContent: 'center', alignItems: 'center', padding: 64 }}>
          <div style={{ width: isSquare ? 820 : 860, display: 'flex', flexDirection: 'column', gap: 26, transform: `scale(${lerp(0.94, 1.02, p)})` }}>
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

    // 8.70-10.30s: + CHANNELVAULT ANTI-DETECT BETA
    if (f < 309) {
      const lf = f - 261;
      const p = settle(lf, 12);
      return (
        <AbsoluteFill style={{ backgroundColor: LIGHT_BG, justifyContent: 'center', alignItems: 'center', padding: 64 }}>
          <div style={{ textAlign: 'center', transform: `scale(${lerp(0.92, 1.02, p)})` }}>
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

    // 10.30-11.80s: WINDOWS 11 + MACOS · 100% LOCAL
    if (f < 354) {
      const lf = f - 309;
      const p = settle(lf, 12);
      return (
        <AbsoluteFill style={{ backgroundColor: DARK_BG, justifyContent: 'center', alignItems: 'center', padding: 64 }}>
          <div style={{ textAlign: 'center', transform: `scale(${lerp(0.92, 1.04, p)})` }}>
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

    // 11.80-15.00s: CLEAN GALLERY-WHITE SCS LOCKUP — DROPPING TONIGHT
    const lf = f - 354;
    const lockScale = lerp(0.98, 1.035, clamp(lf / 96, 0, 1));
    return (
      <AbsoluteFill style={{ backgroundColor: LIGHT_BG, justifyContent: 'center', alignItems: 'center', padding: 64 }}>
        <div style={{ textAlign: 'center', display: 'flex', flexDirection: 'column', alignItems: 'center', transform: `scale(${lockScale})` }}>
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
        endAt={tonightKineticDuration - 6}
        volume={0.56}
        fadeIn={2}
        fadeOut={18}
      />
      <Cues cues={CUES} />
      {renderBeat()}
    </AbsoluteFill>
  );
};

export const TonightKinetic9x16Film: React.FC = () => <TonightKineticBase />;
export const TonightKinetic1x1Film: React.FC = () => <TonightKineticBase />;
