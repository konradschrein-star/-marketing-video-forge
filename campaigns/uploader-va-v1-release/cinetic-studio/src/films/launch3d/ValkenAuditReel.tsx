// Film #3: Valken Browser - "The $2,148 Audit"
// Original 4:5 (1080x1350) 60fps Mobile-First Viral Scroll-Stopper
// Fresh audio (minimal_emotion_128.mp3), zero SFX over music (Rule 51), zero SVG MSAA stepping (Rule 49).
import React from 'react';
import { AbsoluteFill, useCurrentFrame } from 'remotion';
import { Music, fonts, clamp } from '../../kit';

export const valkenAuditDuration = 1080; // 18.0s @ 60fps
export const LOCKUP = 885;

export const T = {
  turn: 360,     // 6.0s  - +4 dB bar-1 lift: 3D hinge from legacy audit into Valken Obsidian Cockpit
  migrate: 630,  // 10.5s - 1-click competitor migration
  payoff: 860,   // 14.3s - $2,148/yr -> $0 local + Valken Browser lockup
  end: 1080,     // 18.0s
};

export const JOINS = [
  { at: 336, len: 54 },
  { at: 612, len: 42 },
  { at: 842, len: 48 },
];

const lerp = (a: number, b: number, t: number) => a + (b - a) * t;
const invLerp = (a: number, b: number, v: number) => clamp((v - a) / (b - a));
const easeOutExpo = (t: number) => (t <= 0 ? 0 : t >= 1 ? 1 : 1 - Math.pow(2, -10 * t));
const easeInOutCubic = (t: number) => (t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2);
const easeOutQuint = (t: number) => 1 - Math.pow(1 - clamp(t), 5);

// Static crisp Vault Aperture emblem (animated strictly via parent GPU translate3d/scale3d wrapper)
function ValkenEmblemSvg({ size = 104 }: { size?: number }) {
  return (
    <svg width={size} height={size} viewBox="0 0 32 32" fill="none" xmlns="http://www.w3.org/2000/svg">
      <rect x="1" y="1" width="30" height="30" rx="7" fill="#14171D" stroke="rgba(255,255,255,0.16)" strokeWidth="1" />
      <rect x="3.25" y="3.25" width="25.5" height="25.5" rx="5" fill="#08090C" stroke="rgba(255,255,255,0.08)" strokeWidth="0.75" />
      <g transform="translate(4 4)">
        <path
          d="M 7 3.25 H 17 L 20.75 7 V 17 L 17 20.75 H 7 L 3.25 17 V 7 Z"
          stroke="#F4F5F7"
          strokeWidth="1.75"
          strokeLinejoin="round"
        />
        <path
          d="M 16.14 8.77 A 5.25 5.25 0 1 0 16.14 15.23"
          stroke="#F4F5F7"
          strokeOpacity="0.72"
          strokeWidth="1.75"
          strokeLinecap="butt"
        />
        <path d="M 10.25 8.85 L 16.1 12 L 10.25 12 Z" fill="#7A94B0" />
        <path d="M 10.25 12 L 16.1 12 L 10.25 15.15 Z" fill="#F4F5F7" />
      </g>
    </svg>
  );
}

const AUDIT_FINDINGS = [
  { label: '127.0.0.1:3001', detail: 'Localhost API probe', status: 'EXPOSED', at: 26 },
  { label: '--remote-debugging-port', detail: 'CDP automation flag', status: 'DETECTED', at: 96 },
  { label: 'Canvas pixel noise', detail: 'WWW 2025 inversion test', status: 'INVERTIBLE', at: 166 },
  { label: '100 profiles + 10 seats', detail: 'Annual vendor rent', status: '$2,148 / YR', at: 236 },
];

const SANITY_CHECKS = [
  { name: 'Zero-CDP Native Launch', detail: 'No debug port · No localhost leak', at: 405 },
  { name: '17-Field OS-Honest Freeze', detail: 'Locks automatically on first login', at: 455 },
  { name: 'Fail-Closed ProxyRelay', detail: 'Zeroized Rust RAM · 127.0.0.1 only', at: 505 },
  { name: 'X25519 + AES-256-GCM Vault', detail: '0 plaintext bytes on disk', at: 555 },
];

const MIGRATION_SOURCES = ['AdsPower', 'Dolphin{anty}', 'Multilogin X', 'GoLogin'];

export const ValkenAuditReelFilm: React.FC = () => {
  const f = useCurrentFrame();

  // Turn progress (340..392): smooth 3D architectural hinge from Light Audit -> Obsidian Cockpit
  const hingeP = easeInOutCubic(invLerp(340, 392, f));
  const showLight = f < 368;
  const showDark = f >= 364;

  // Act 1 rolling annual cost counter (whole sharp integers, never smeared)
  const billVal = Math.round(lerp(0, 2148, easeOutQuint(invLerp(20, 310, f))));

  // Act 2 -> Act 3 (SanityGate -> 1-Click Migrate) slide
  const migP = easeInOutCubic(invLerp(612, 654, f));
  // Act 3 exits cleanly (842..870) BEFORE Act 4 enters (872..916) -> ZERO text overprint!
  const migExitP = easeInOutCubic(invLerp(842, 870, f));
  const payP = easeOutExpo(invLerp(872, 918, f));

  // Subtle living motion on holds (keeps every frame alive)
  const idleDriftY = Math.sin(f * 0.035) * 4;

  return (
    <AbsoluteFill
      style={{
        backgroundColor: showDark && !showLight ? '#08090C' : '#F4F5F6',
        perspective: 1800,
        overflow: 'hidden',
      }}
    >
      {/* Fresh dark minimal electronic track synced to +4 dB bar-1 drop at f=360 (6.0s) */}
      <Music
        src="music/minimal_emotion_128.mp3"
        startFrom={24.41}
        volume={0.86}
        fadeIn={14}
        fadeOut={48}
      />

      {/* ==================== ACT I: THE $2,148 LEGACY BROWSER AUDIT (0..368) ==================== */}
      {showLight ? (
        <AbsoluteFill
          style={{
            backgroundColor: '#F4F5F6',
            padding: '108px 76px',
            display: 'flex',
            flexDirection: 'column',
            justifyContent: 'space-between',
            transform: `translate3d(0, ${lerp(0, -48, hingeP) + idleDriftY * 0.4}px, 0.01px) rotateX(${lerp(0, 74, hingeP)}deg) scale3d(${lerp(1, 0.9, hingeP)}, ${lerp(1, 0.9, hingeP)}, 1)`,
            transformOrigin: '50% 42%',
            willChange: 'transform',
            opacity: 1 - invLerp(354, 368, f),
          }}
        >
          {/* Top Audit Header */}
          <div>
            <div
              style={{
                display: 'inline-flex',
                alignItems: 'center',
                gap: 12,
                padding: '10px 20px',
                borderRadius: 6,
                backgroundColor: '#ECEEF0',
                border: '1px solid rgba(15,18,24,0.12)',
                fontFamily: fonts.mono,
                fontSize: 22,
                color: '#525866',
                fontVariantNumeric: 'tabular-nums',
              }}
            >
              <span style={{ width: 10, height: 10, borderRadius: '50%', backgroundColor: '#A8433A' }} />
              CLOUD ANTI-DETECT AUDIT
            </div>

            <div
              style={{
                marginTop: 26,
                fontFamily: fonts.inter,
                fontWeight: 600,
                fontSize: 72,
                lineHeight: 1.04,
                letterSpacing: '-0.03em',
                color: '#111317',
              }}
            >
              Why your browser
              <br />
              costs{' '}
              <span style={{ color: '#A8433A', fontVariantNumeric: 'tabular-nums' }}>
                ${billVal.toLocaleString('en-US')}/yr
              </span>
            </div>
          </div>

          {/* 4 Mobile-Readable Diagnostic Rows */}
          <div style={{ display: 'flex', flexDirection: 'column', gap: 20 }}>
            {AUDIT_FINDINGS.map((row) => {
              const rp = easeOutExpo(invLerp(row.at, row.at + 26, f));
              return (
                <div
                  key={row.label}
                  style={{
                    backgroundColor: '#FFFFFF',
                    borderRadius: 10,
                    border: '1.5px solid rgba(15,18,24,0.11)',
                    padding: '26px 30px',
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'space-between',
                    gap: 18,
                    transform: `translate3d(0, ${lerp(36, 0, rp)}px, 0.01px)`,
                    willChange: 'transform',
                    opacity: rp,
                  }}
                >
                  <div>
                    <div
                      style={{
                        fontFamily: fonts.mono,
                        fontWeight: 500,
                        fontSize: 30,
                        color: '#111317',
                        fontVariantNumeric: 'tabular-nums',
                      }}
                    >
                      {row.label}
                    </div>
                    <div
                      style={{
                        marginTop: 6,
                        fontFamily: fonts.inter,
                        fontSize: 24,
                        color: '#525866',
                      }}
                    >
                      {row.detail}
                    </div>
                  </div>
                  <div
                    style={{
                      padding: '10px 18px',
                      borderRadius: 6,
                      backgroundColor: 'rgba(168, 67, 58, 0.12)',
                      border: '1.5px solid rgba(168, 67, 58, 0.45)',
                      fontFamily: fonts.mono,
                      fontWeight: 600,
                      fontSize: 23,
                      color: '#A8433A',
                      whiteSpace: 'nowrap',
                      fontVariantNumeric: 'tabular-nums',
                    }}
                  >
                    {row.status}
                  </div>
                </div>
              );
            })}
          </div>

          {/* Clean Bottom Bar */}
          <div
            style={{
              display: 'flex',
              justifyContent: 'space-between',
              alignItems: 'center',
              fontFamily: fonts.mono,
              fontSize: 22,
              color: '#868E9C',
              borderTop: '1px solid rgba(15,18,24,0.1)',
              paddingTop: 22,
            }}
          >
            <span>VERIFIED BENCHMARK · 2026</span>
            <span style={{ color: '#A8433A', fontWeight: 600 }}>4 FAILURES FOUND</span>
          </div>
        </AbsoluteFill>
      ) : null}

      {/* ==================== ACTS II–IV: VALKEN BROWSER OBSIDIAN COCKPIT (364..1080) ==================== */}
      {showDark ? (
        <AbsoluteFill
          style={{
            backgroundColor: '#08090C',
            transform: `translate3d(0, ${lerp(56, 0, easeOutExpo(invLerp(364, 412, f)))}px, 0.01px) rotateX(${lerp(-42, 0, easeOutExpo(invLerp(364, 412, f)))}deg)`,
            transformOrigin: '50% 50%',
            willChange: 'transform',
            opacity: invLerp(364, 380, f),
          }}
        >
          {/* Persistent Top Architectural Cockpit Bar (acts II & III) */}
          <div
            style={{
              position: 'absolute',
              top: 72,
              left: 72,
              right: 72,
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'space-between',
              opacity: 1 - migExitP,
              transform: `translate3d(0, ${-migExitP * 32}px, 0.01px)`,
              willChange: 'transform',
            }}
          >
            <div style={{ display: 'flex', alignItems: 'center', gap: 16 }}>
              <ValkenEmblemSvg size={54} />
              <div>
                <div style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
                  <span style={{ fontFamily: fonts.inter, fontWeight: 600, fontSize: 32, color: '#F4F5F7', letterSpacing: '-0.02em' }}>
                    Valken Browser
                  </span>
                  <span
                    style={{
                      padding: '4px 10px',
                      borderRadius: 5,
                      backgroundColor: 'rgba(122, 148, 176, 0.2)',
                      border: '1px solid rgba(122, 148, 176, 0.45)',
                      fontFamily: fonts.mono,
                      fontSize: 18,
                      color: '#C8D6E5',
                    }}
                  >
                    RUST · LOCAL
                  </span>
                </div>
                <div style={{ fontFamily: fonts.mono, fontSize: 20, color: '#636A78', marginTop: 2 }}>
                  Schreiner Content Systems
                </div>
              </div>
            </div>

            <div
              style={{
                padding: '10px 18px',
                borderRadius: 6,
                backgroundColor: '#14171D',
                border: '1px solid rgba(255,255,255,0.12)',
                fontFamily: fonts.mono,
                fontSize: 21,
                color: '#8FC1A3',
              }}
            >
              ZERO-CDP
            </div>
          </div>

          {/* -------- ACT II: SANITYGATE 16/16 REAL SHIPPED COCKPIT (364..658) -------- */}
          {f < 664 ? (
            <div
              style={{
                position: 'absolute',
                top: 205,
                left: 72,
                right: 72,
                bottom: 92,
                display: 'flex',
                flexDirection: 'column',
                justifyContent: 'center',
                gap: 54,
                transform: `translate3d(${lerp(0, -1080, migP)}px, ${idleDriftY * 0.5}px, 0.01px)`,
                willChange: 'transform',
                opacity: 1 - migP,
              }}
            >
              <div>
                <div
                  style={{
                    fontFamily: fonts.inter,
                    fontWeight: 500,
                    fontSize: 68,
                    lineHeight: 1.06,
                    letterSpacing: '-0.028em',
                    color: '#F4F5F7',
                  }}
                >
                  Built in Rust
                  <br />
                  <span style={{ color: '#7A94B0' }}>Zero leaked ports</span>
                </div>
              </div>

              {/* Single-Component Mobile-Readable SanityGate Panel */}
              <div
                style={{
                  backgroundColor: '#0E1014',
                  borderRadius: 12,
                  border: '1.5px solid rgba(255,255,255,0.12)',
                  padding: '32px 32px',
                  display: 'flex',
                  flexDirection: 'column',
                  gap: 20,
                }}
              >
                <div
                  style={{
                    display: 'flex',
                    justifyContent: 'space-between',
                    alignItems: 'center',
                    paddingBottom: 18,
                    borderBottom: '1px solid rgba(255,255,255,0.08)',
                  }}
                >
                  <span style={{ fontFamily: fonts.mono, fontSize: 24, color: '#9BA1AE' }}>
                    PROFILE · CHANNEL_04_US
                  </span>
                  <span
                    style={{
                      fontFamily: fonts.mono,
                      fontSize: 24,
                      fontWeight: 600,
                      color: f >= 575 ? '#8FC1A3' : '#7A94B0',
                      fontVariantNumeric: 'tabular-nums',
                    }}
                  >
                    {f >= 575 ? 'SANITYGATE 16/16 ✓' : 'VERIFYING...'}
                  </span>
                </div>

                {SANITY_CHECKS.map((chk) => {
                  const cp = easeOutExpo(invLerp(chk.at, chk.at + 24, f));
                  return (
                    <div
                      key={chk.name}
                      style={{
                        display: 'flex',
                        alignItems: 'center',
                        justifyContent: 'space-between',
                        padding: '20px 24px',
                        borderRadius: 8,
                        backgroundColor: '#14171D',
                        border: `1px solid ${cp > 0.7 ? 'rgba(143, 193, 163, 0.35)' : 'rgba(255,255,255,0.08)'}`,
                        transform: `translate3d(0, ${lerp(24, 0, cp)}px, 0.01px)`,
                        willChange: 'transform',
                        opacity: cp,
                      }}
                    >
                      <div>
                        <div style={{ fontFamily: fonts.inter, fontWeight: 500, fontSize: 30, color: '#F4F5F7' }}>
                          {chk.name}
                        </div>
                        <div style={{ fontFamily: fonts.inter, fontSize: 22, color: '#9BA1AE', marginTop: 4 }}>
                          {chk.detail}
                        </div>
                      </div>
                      <div
                        style={{
                          padding: '8px 16px',
                          borderRadius: 6,
                          backgroundColor: 'rgba(47, 106, 76, 0.25)',
                          border: '1px solid #8FC1A3',
                          fontFamily: fonts.mono,
                          fontSize: 21,
                          fontWeight: 600,
                          color: '#8FC1A3',
                        }}
                      >
                        PASS
                      </div>
                    </div>
                  );
                })}
              </div>
            </div>
          ) : null}

          {/* -------- ACT III: 1-CLICK COMPETITOR MIGRATION (612..872) -------- */}
          {f >= 612 && f < 872 ? (
            <div
              style={{
                position: 'absolute',
                top: 205,
                left: 72,
                right: 72,
                bottom: 92,
                display: 'flex',
                flexDirection: 'column',
                justifyContent: 'center',
                gap: 54,
                transform: `translate3d(${lerp(1080, 0, migP) - migExitP * 1080}px, ${idleDriftY * 0.5}px, 0.01px)`,
                willChange: 'transform',
                opacity: migP * (1 - migExitP),
              }}
            >
              <div
                style={{
                  fontFamily: fonts.inter,
                  fontWeight: 500,
                  fontSize: 68,
                  lineHeight: 1.06,
                  letterSpacing: '-0.028em',
                  color: '#F4F5F7',
                }}
              >
                Import your fleet
                <br />
                <span style={{ color: '#8FC1A3' }}>in one click</span>
              </div>

              <div
                style={{
                  backgroundColor: '#0E1014',
                  borderRadius: 12,
                  border: '1.5px solid rgba(255,255,255,0.12)',
                  padding: '36px 34px',
                  display: 'flex',
                  flexDirection: 'column',
                  gap: 28,
                }}
              >
                <div style={{ fontFamily: fonts.mono, fontSize: 23, color: '#9BA1AE' }}>
                  AUTO-DETECTING MIGRATOR · COOKIES + PROXIES
                </div>

                {/* 2x2 Competitor Chips */}
                <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 18 }}>
                  {MIGRATION_SOURCES.map((src, idx) => {
                    const sp = easeOutExpo(invLerp(655 + idx * 18, 685 + idx * 18, f));
                    return (
                      <div
                        key={src}
                        style={{
                          padding: '24px 24px',
                          borderRadius: 8,
                          backgroundColor: '#14171D',
                          border: '1.5px solid rgba(122, 148, 176, 0.35)',
                          display: 'flex',
                          alignItems: 'center',
                          justifyContent: 'space-between',
                          transform: `translate3d(0, ${lerp(20, 0, sp)}px, 0.01px)`,
                          willChange: 'transform',
                          opacity: sp,
                        }}
                      >
                        <span style={{ fontFamily: fonts.inter, fontWeight: 500, fontSize: 30, color: '#F4F5F7' }}>
                          {src}
                        </span>
                        <span style={{ fontFamily: fonts.mono, fontSize: 22, color: '#8FC1A3' }}>READY</span>
                      </div>
                    );
                  })}
                </div>

                {/* Live Import Progress Bar */}
                {(() => {
                  const prog = easeOutQuint(invLerp(715, 810, f));
                  const count = Math.round(lerp(0, 100, prog));
                  return (
                    <div
                      style={{
                        marginTop: 8,
                        padding: '26px 26px',
                        borderRadius: 8,
                        backgroundColor: '#14171D',
                        border: '1px solid rgba(143, 193, 163, 0.32)',
                      }}
                    >
                      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'baseline' }}>
                        <span style={{ fontFamily: fonts.inter, fontWeight: 500, fontSize: 32, color: '#F4F5F7', fontVariantNumeric: 'tabular-nums' }}>
                          {count} local profiles sealed
                        </span>
                        <span style={{ fontFamily: fonts.mono, fontSize: 26, fontWeight: 600, color: '#8FC1A3', fontVariantNumeric: 'tabular-nums' }}>
                          $0 / mo
                        </span>
                      </div>
                      <div
                        style={{
                          marginTop: 18,
                          height: 14,
                          borderRadius: 7,
                          backgroundColor: 'rgba(255,255,255,0.08)',
                          overflow: 'hidden',
                        }}
                      >
                        <div
                          style={{
                            width: '100%',
                            height: '100%',
                            backgroundColor: '#8FC1A3',
                            transformOrigin: '0% 50%',
                            transform: `scale3d(${Math.max(0.01, prog)}, 1, 1)`,
                            willChange: 'transform',
                          }}
                        />
                      </div>
                    </div>
                  );
                })()}
              </div>
            </div>
          ) : null}

          {/* -------- ACT IV: THE $2,148 -> $0 PAYOFF + VALKEN BROWSER LOCKUP (872..1080) -------- */}
          {f >= 872 ? (
            <AbsoluteFill
              style={{
                padding: '120px 76px',
                display: 'flex',
                flexDirection: 'column',
                alignItems: 'center',
                justifyContent: 'center',
                textAlign: 'center',
                transform: `translate3d(0, ${lerp(42, 0, payP) + idleDriftY * 0.35}px, 0.01px)`,
                willChange: 'transform',
                opacity: payP,
              }}
            >
              {/* Cost Callback: $2,148/yr struck through -> $0 Local */}
              <div style={{ position: 'relative', display: 'inline-block' }}>
                <span
                  style={{
                    fontFamily: fonts.mono,
                    fontSize: 54,
                    fontWeight: 500,
                    color: '#636A78',
                    fontVariantNumeric: 'tabular-nums',
                  }}
                >
                  $2,148 / yr
                </span>
                <div
                  style={{
                    position: 'absolute',
                    left: -12,
                    right: -12,
                    top: '50%',
                    height: 5,
                    backgroundColor: '#E0877D',
                    transformOrigin: '0% 50%',
                    transform: `scale3d(${easeOutExpo(invLerp(872, 912, f))}, 1, 1)`,
                    willChange: 'transform',
                  }}
                />
              </div>

              <div
                style={{
                  marginTop: 18,
                  fontFamily: fonts.inter,
                  fontWeight: 600,
                  fontSize: 132,
                  lineHeight: 1.0,
                  letterSpacing: '-0.04em',
                  color: '#8FC1A3',
                  fontVariantNumeric: 'tabular-nums',
                }}
              >
                $0
              </div>
              <div
                style={{
                  marginTop: 10,
                  fontFamily: fonts.inter,
                  fontSize: 32,
                  color: '#9BA1AE',
                }}
              >
                Unlimited local profiles forever
              </div>

              {/* Sculpted Emblem + Lockup */}
              <div
                style={{
                  marginTop: 72,
                  display: 'flex',
                  flexDirection: 'column',
                  alignItems: 'center',
                  transform: `scale3d(${lerp(0.88, 1, easeOutExpo(invLerp(895, 955, f)))}, ${lerp(0.88, 1, easeOutExpo(invLerp(895, 955, f)))}, 1)`,
                  willChange: 'transform',
                }}
              >
                <ValkenEmblemSvg size={126} />
                <div
                  style={{
                    marginTop: 28,
                    fontFamily: fonts.inter,
                    fontWeight: 600,
                    fontSize: 74,
                    letterSpacing: '-0.03em',
                    color: '#F4F5F7',
                  }}
                >
                  Valken Browser
                </div>
                <div
                  style={{
                    marginTop: 14,
                    fontFamily: fonts.inter,
                    fontSize: 28,
                    color: '#9BA1AE',
                  }}
                >
                  Zero-CDP · X25519 Vault · Native Uploader VA
                </div>
                <div
                  style={{
                    marginTop: 24,
                    padding: '14px 32px',
                    borderRadius: 8,
                    backgroundColor: '#14171D',
                    border: '1.5px solid rgba(122, 148, 176, 0.45)',
                    fontFamily: fonts.mono,
                    fontSize: 26,
                    color: '#C8D6E5',
                  }}
                >
                  schreinercontentsystems.com
                </div>
              </div>
            </AbsoluteFill>
          ) : null}
        </AbsoluteFill>
      ) : null}
    </AbsoluteFill>
  );
};
