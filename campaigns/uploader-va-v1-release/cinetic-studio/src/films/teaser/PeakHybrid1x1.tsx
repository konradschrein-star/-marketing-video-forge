// Uploader VA — PEAK 1:1 Hybrid Aura Teasers (60fps GPU + 2D Canvas, 100% Pure Mastered Music, ZERO Weird SFX!)
// Exact proven peak rhythm: 50% crisp real-world macro hand/mouse/keyboard footage alternating every ~1.0s
// with 50% ultra-minimal 1-concept Gallery-White / Deep-Slate UI cards + circular SCS ring logo reveal.
// Rule §49 (GPU translate3d/scale3d + 2D Canvas, zero SVG MSAA stepping) & Rule §51 (zero SFX over mastered music).
import React, { useLayoutEffect, useRef } from 'react';
import { AbsoluteFill, Img, OffthreadVideo, staticFile, useCurrentFrame } from 'remotion';
import { clamp, ease, fonts, Music, settle } from '../../kit';

const lerp = (a: number, b: number, t: number) => a + (b - a) * t;

const WHITE = '#FCFCFC';
const CARD = '#FFFFFF';
const INK = '#0A0A0B';
const MUTED = '#646A73';
const SLATE = '#4F6782';
const NAVY = '#1E2C3E';
const BORDER = 'rgba(15,23,42,0.10)';
const OK = '#1E653A';
const YT_RED = '#FF0000';

const gpu = (s: number, ty = 0): React.CSSProperties => ({
  transform: `translate3d(0px, ${ty.toFixed(3)}px, 0.01px) scale3d(${s.toFixed(5)}, ${s.toFixed(5)}, 1)`,
  willChange: 'transform',
  backfaceVisibility: 'hidden',
});

// 2D Canvas Linear vs Jitter card (exact clean aesthetic of peak reference, ZERO SVG MSAA stepping!)
const BotMetricsCanvas: React.FC<{ progress: number }> = ({ progress }) => {
  const ref = useRef<HTMLCanvasElement | null>(null);
  useLayoutEffect(() => {
    const cv = ref.current;
    if (!cv) return;
    const ctx = cv.getContext('2d');
    if (!ctx) return;
    ctx.setTransform(2, 0, 0, 2, 0, 0);
    ctx.clearRect(0, 0, 860, 520);
    const p = clamp(progress, 0, 1);

    const drawCard = (y0: number, title: string, score: string) => {
      ctx.fillStyle = '#F9FAFB';
      ctx.strokeStyle = 'rgba(15,23,42,0.12)';
      ctx.lineWidth = 2;
      ctx.beginPath();
      ctx.roundRect(10, y0, 840, 232, 22);
      ctx.fill();
      ctx.stroke();

      ctx.fillStyle = '#374151';
      ctx.font = '800 32px Inter, sans-serif';
      ctx.fillText(title, 44, y0 + 56);
      ctx.fillStyle = '#6B7280';
      ctx.font = '700 28px ui-monospace, monospace';
      ctx.fillText(score, 686, y0 + 56);
    };

    // Top Card: LINEAR 19 / 100
    drawCard(10, 'LINEAR', '19 / 100');
    const lx0 = 96;
    const ly0 = 186;
    const lx1 = 740;
    const ly1 = 112;
    const curX = lerp(lx0, lx1, p);
    const curY = lerp(ly0, ly1, p);
    ctx.save();
    ctx.setLineDash([10, 8]);
    ctx.strokeStyle = '#9CA3AF';
    ctx.lineWidth = 4;
    ctx.beginPath();
    ctx.moveTo(lx0, ly0);
    ctx.lineTo(curX, curY);
    ctx.stroke();
    ctx.restore();
    ctx.strokeStyle = '#6B7280';
    ctx.lineWidth = 3.5;
    ctx.beginPath();
    ctx.arc(lx0, ly0, 10, 0, Math.PI * 2);
    ctx.stroke();
    ctx.fillStyle = '#6B7280';
    ctx.fillRect(curX - 8, curY - 8, 16, 16);

    // Bottom Card: JITTER 47 / 100
    drawCard(272, 'JITTER', '47 / 100');
    const pts: Array<[number, number]> = [
      [96, 448],
      [182, 412],
      [246, 440],
      [338, 396],
      [412, 424],
    ];
    ctx.strokeStyle = '#6B7280';
    ctx.lineWidth = 4;
    ctx.lineCap = 'round';
    ctx.lineJoin = 'round';
    const segs = pts.length - 1;
    const totalT = p * segs;
    ctx.beginPath();
    ctx.moveTo(pts[0][0], pts[0][1]);
    let ex = pts[0][0];
    let ey = pts[0][1];
    for (let i = 0; i < segs; i++) {
      const t = clamp(totalT - i, 0, 1);
      if (t <= 0) break;
      ex = lerp(pts[i][0], pts[i + 1][0], t);
      ey = lerp(pts[i][1], pts[i + 1][1], t);
      ctx.lineTo(ex, ey);
    }
    ctx.stroke();
    ctx.beginPath();
    ctx.arc(pts[0][0], pts[0][1], 10, 0, Math.PI * 2);
    ctx.stroke();
    ctx.fillStyle = '#374151';
    ctx.beginPath();
    ctx.arc(ex, ey, 9, 0, Math.PI * 2);
    ctx.fill();
    // Missed target dashed circle on right
    ctx.save();
    ctx.setLineDash([6, 6]);
    ctx.strokeStyle = '#9CA3AF';
    ctx.lineWidth = 2.5;
    ctx.beginPath();
    ctx.arc(730, 386, 20, 0, Math.PI * 2);
    ctx.stroke();
    ctx.restore();
  }, [progress]);

  return <canvas ref={ref} width={1720} height={1040} style={{ width: 860, height: 520, display: 'block' }} />;
};

// Clean floating macro video slot with subtle GPU drift (60fps, zero jitter!)
const MacroShot: React.FC<{ src: string; startFromSec?: number; localF: number; durF: number }> = ({
  src,
  startFromSec = 0.5,
  localF,
  durF,
}) => {
  const s = lerp(1.02, 1.08, clamp(localF / Math.max(1, durF), 0, 1));
  return (
    <AbsoluteFill style={{ backgroundColor: '#111', overflow: 'hidden' }}>
      <div style={{ width: 1080, height: 1080, ...gpu(s) }}>
        <OffthreadVideo
          src={staticFile(src)}
          startFrom={Math.round(startFromSec * 60)}
          muted
          style={{ width: 1080, height: 1080, objectFit: 'cover' }}
        />
      </div>
    </AbsoluteFill>
  );
};

// Clean white SCS circular ring logo reveal (exact peak aesthetic, GPU-composited!)
const PeakRingEndcard: React.FC<{ localF: number; durF: number; title: string; subtitle: string; pill: string }> = ({
  localF,
  durF,
  title,
  subtitle,
  pill,
}) => {
  const pop = settle(localF, 26);
  const textP = settle(localF - 14, 24);
  const floatY = Math.sin(localF * 0.05) * 5;
  const ringScale = lerp(0.92, 1.02, clamp(localF / durF, 0, 1));
  return (
    <AbsoluteFill
      style={{
        backgroundColor: WHITE,
        justifyContent: 'center',
        alignItems: 'center',
        backgroundImage:
          'linear-gradient(rgba(15,23,42,0.025) 1px, transparent 1px), linear-gradient(90deg, rgba(15,23,42,0.025) 1px, transparent 1px)',
        backgroundSize: '90px 90px',
      }}
    >
      <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', textAlign: 'center' }}>
        {/* Circular orbiting ring emblem + real SCS winged-play icon */}
        <div
          style={{
            width: 340,
            height: 340,
            borderRadius: 999,
            border: '4px solid rgba(15,23,42,0.11)',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            position: 'relative',
            backgroundColor: '#FFFFFF',
            boxShadow: '0 24px 60px rgba(30,44,62,0.10)',
            ...gpu(lerp(0.84, 1.0, pop) * ringScale, floatY),
          }}
        >
          <div
            style={{
              width: 244,
              height: 244,
              borderRadius: 999,
              backgroundColor: NAVY,
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
            }}
          >
            <Img src={staticFile('scs-icon.svg')} style={{ width: 132, height: 132 }} />
          </div>
          {/* Small orbit marker dot on ring */}
          <div
            style={{
              position: 'absolute',
              right: -7,
              top: '50%',
              width: 14,
              height: 14,
              marginTop: -7,
              borderRadius: 99,
              backgroundColor: NAVY,
            }}
          />
        </div>

        {/* Soft elliptical floor shadow */}
        <div
          style={{
            width: 240,
            height: 22,
            borderRadius: 999,
            backgroundColor: 'rgba(15,23,42,0.09)',
            filter: 'blur(10px)',
            marginTop: 22,
            marginBottom: 42,
            opacity: pop,
          }}
        />

        <div style={{ opacity: textP, ...gpu(1, lerp(18, 0, textP)) }}>
          <div style={{ fontSize: 66, fontWeight: 800, letterSpacing: '-0.04em', color: INK, lineHeight: 1.05 }}>{title}</div>
          <div style={{ fontSize: 56, fontWeight: 800, letterSpacing: '-0.035em', color: SLATE, marginTop: 8 }}>{subtitle}</div>
          <div
            style={{
              marginTop: 36,
              display: 'inline-block',
              padding: '20px 44px',
              borderRadius: 999,
              backgroundColor: NAVY,
              color: '#FFFFFF',
              fontFamily: fonts.mono,
              fontSize: 30,
              fontWeight: 700,
            }}
          >
            {pill}
          </div>
        </div>
      </div>
    </AbsoluteFill>
  );
};

// =========================================================================
// CUT A: 08_peak_hybrid_uploader_va_1x1 (15.0s @ 60fps, pure Palantir track)
// =========================================================================
export const peakPalantirDuration = 900;

export const PeakHybridPalantirFilm: React.FC = () => {
  const f = useCurrentFrame(); // 60fps

  const renderScene = () => {
    // 0.00-1.07s (0..64): WE'RE / DOING / IT stacked on white
    if (f < 64) {
      return (
        <AbsoluteFill style={{ backgroundColor: WHITE, justifyContent: 'center', alignItems: 'center' }}>
          <div
            style={{
              textAlign: 'center',
              fontSize: 138,
              fontWeight: 900,
              letterSpacing: '-0.05em',
              lineHeight: 0.94,
              color: INK,
              ...gpu(lerp(0.92, 1.02, settle(f, 18))),
            }}
          >
            <div>WE&apos;RE</div>
            {f >= 20 && <div>DOING</div>}
            {f >= 42 && <div style={{ color: SLATE }}>IT</div>}
          </div>
        </AbsoluteFill>
      );
    }

    // 1.07-2.13s (64..128): Macro overhead mouse glide on sunlit white desk
    if (f < 128) return <MacroShot src="macro/overhead_mouse.mp4" startFromSec={0.6} localF={f - 64} durF={64} />;

    // 2.13-3.20s (128..192 — BEAT DROP!): Macro extreme close-up white mouse click
    if (f < 192) return <MacroShot src="macro/click_profile.mp4" startFromSec={0.8} localF={f - 128} durF={64} />;

    // 3.20-4.27s (192..256): Ultra-clean LINEAR 19/100 vs JITTER 47/100 2D Canvas card
    if (f < 256) {
      const p = ease.out(clamp((f - 192) / 44, 0, 1));
      return (
        <AbsoluteFill style={{ backgroundColor: WHITE, justifyContent: 'center', alignItems: 'center' }}>
          <BotMetricsCanvas progress={p} />
        </AbsoluteFill>
      );
    }

    // 4.27-5.33s (256..320): Macro low-angle hand on sleek white mouse
    if (f < 320) return <MacroShot src="macro/hand_mouse_low.mp4" startFromSec={0.5} localF={f - 256} durF={64} />;

    // 5.33-6.40s (320..384): Macro fingers typing on mechanical keyboard
    if (f < 384) return <MacroShot src="macro/mech_keys.mp4" startFromSec={0.7} localF={f - 320} durF={64} />;

    // 6.40-7.47s (384..448): Ultra-clean 1-card YouTube Studio Verified pill (NOT repetitive port jargon!)
    if (f < 448) {
      const p = settle(f - 384, 18);
      return (
        <AbsoluteFill style={{ backgroundColor: WHITE, justifyContent: 'center', alignItems: 'center', padding: 80 }}>
          <div
            style={{
              width: 880,
              borderRadius: 24,
              backgroundColor: CARD,
              border: `2px solid ${BORDER}`,
              boxShadow: '0 22px 54px rgba(15,23,42,0.08)',
              overflow: 'hidden',
              ...gpu(lerp(0.94, 1.0, p)),
            }}
          >
            <div style={{ padding: '20px 34px', backgroundColor: '#F6F7F9', borderBottom: `1.5px solid ${BORDER}`, display: 'flex', alignItems: 'center', gap: 14 }}>
              <div style={{ width: 22, height: 16, borderRadius: 4, backgroundColor: YT_RED }} />
              <span style={{ fontFamily: fonts.mono, fontSize: 26, fontWeight: 700, color: MUTED }}>studio.youtube.com</span>
            </div>
            <div style={{ padding: '44px 36px', backgroundColor: '#EFF4FA', display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
              <span style={{ fontFamily: fonts.mono, fontSize: 40, fontWeight: 800, color: NAVY }}>status: &quot;uploaded_private&quot;</span>
              <span style={{ fontFamily: fonts.mono, fontSize: 32, fontWeight: 800, color: OK }}>✓</span>
            </div>
          </div>
        </AbsoluteFill>
      );
    }

    // 7.47-8.53s (448..512): Ultra-clean human typo `humn` [Backspace] -> `human` card
    if (f < 512) {
      const lf = f - 448;
      const fixed = lf >= 38;
      return (
        <AbsoluteFill style={{ backgroundColor: WHITE, justifyContent: 'center', alignItems: 'center', padding: 80 }}>
          <div
            style={{
              width: 880,
              height: 156,
              borderRadius: 22,
              backgroundColor: CARD,
              border: `3.5px solid ${NAVY}`,
              padding: '0 40px',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'space-between',
              ...gpu(lerp(0.95, 1.0, settle(lf, 16))),
            }}
          >
            <div style={{ fontFamily: fonts.mono, fontSize: 64, fontWeight: 800, color: INK, display: 'flex', alignItems: 'center' }}>
              <span>hum</span>
              {!fixed ? (
                <span style={{ backgroundColor: '#D6E4F5', color: NAVY, padding: '2px 10px', borderRadius: 8 }}>n</span>
              ) : (
                <span style={{ color: OK }}>an</span>
              )}
              <span style={{ display: 'inline-block', width: 4, height: 64, backgroundColor: NAVY, marginLeft: 8 }} />
            </div>
            <div
              style={{
                padding: '16px 28px',
                borderRadius: 14,
                backgroundColor: NAVY,
                color: '#FFFFFF',
                fontFamily: fonts.mono,
                fontSize: 30,
                fontWeight: 700,
                transform: `scale(${lf >= 30 && lf <= 38 ? 0.92 : 1})`,
              }}
            >
              [Backspace]
            </div>
          </div>
        </AbsoluteFill>
      );
    }

    // 8.53-9.60s (512..576): Fresh overhead macro hand gliding mouse
    if (f < 576) return <MacroShot src="macro/he_mouse.mp4" startFromSec={1.0} localF={f - 512} durF={64} />;

    // 9.60-10.67s (576..640): Deep Slate Comparison Bar (Bots 19 vs Ours 94)
    if (f < 640) {
      const p = ease.out(clamp((f - 576) / 36, 0, 1));
      return (
        <AbsoluteFill style={{ backgroundColor: NAVY, justifyContent: 'center', alignItems: 'center', padding: 90 }}>
          <div style={{ width: 900, display: 'flex', flexDirection: 'column', gap: 54 }}>
            <div>
              <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: 48, fontWeight: 800, color: '#9FB1C5', marginBottom: 18 }}>
                <span>Bots</span>
                <span style={{ fontFamily: fonts.mono }}>19</span>
              </div>
              <div style={{ height: 42, borderRadius: 12, backgroundColor: 'rgba(255,255,255,0.10)', overflow: 'hidden' }}>
                <div style={{ height: '100%', width: `${(19 * p).toFixed(1)}%`, borderRadius: 12, backgroundColor: '#6D839C' }} />
              </div>
            </div>
            <div>
              <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: 54, fontWeight: 900, color: '#FFFFFF', marginBottom: 18 }}>
                <span>Ours</span>
                <span style={{ fontFamily: fonts.mono }}>94</span>
              </div>
              <div style={{ height: 46, borderRadius: 12, backgroundColor: 'rgba(255,255,255,0.10)', overflow: 'hidden' }}>
                <div style={{ height: '100%', width: `${(94 * p).toFixed(1)}%`, borderRadius: 12, backgroundColor: '#FFFFFF' }} />
              </div>
            </div>
          </div>
        </AbsoluteFill>
      );
    }

    // 10.67-11.73s (640..704): ONE GIANT WORD — TONIGHT
    if (f < 704) {
      return (
        <AbsoluteFill style={{ backgroundColor: NAVY, justifyContent: 'center', alignItems: 'center' }}>
          <div
            style={{
              fontSize: 162,
              fontWeight: 900,
              letterSpacing: '-0.05em',
              color: '#FFFFFF',
              ...gpu(lerp(0.88, 1.04, settle(f - 640, 20))),
            }}
          >
            TONIGHT
          </div>
        </AbsoluteFill>
      );
    }

    // 11.73-15.00s (704..900): Clean White Circular Ring Logo Reveal
    return (
      <PeakRingEndcard
        localF={f - 704}
        durF={196}
        title="Uploader VA"
        subtitle="Free · Tonight"
        pill="schreinercontentsystems.com"
      />
    );
  };

  return (
    <AbsoluteFill style={{ fontFamily: fonts.inter, overflow: 'hidden' }}>
      {/* 100% PURE MASTERED TRACK — ZERO WEIRD SFX! */}
      <Music
        src="teaser_blitz/palantir_it_begins_edit.mp3"
        startFrom={0}
        enterAt={0}
        endAt={peakPalantirDuration - 10}
        volume={0.90}
        fadeIn={3}
        fadeOut={32}
      />
      {renderScene()}
    </AbsoluteFill>
  );
};

// =========================================================================
// CUT B: 09_peak_hybrid_best_in_world_1x1 (16.0s @ 60fps, pure Money track)
// =========================================================================
export const peakMoneyDuration = 960;

export const PeakHybridMoneyFilm: React.FC = () => {
  const f = useCurrentFrame(); // 60fps

  const renderScene = () => {
    // 0.00-1.60s (0..96): EVERY OTHER UPLOADER / IS A TOY
    if (f < 96) {
      return (
        <AbsoluteFill style={{ backgroundColor: NAVY, justifyContent: 'center', alignItems: 'center', padding: 72 }}>
          <div style={{ textAlign: 'center', fontSize: 102, fontWeight: 900, letterSpacing: '-0.045em', lineHeight: 0.96, color: '#FFFFFF', ...gpu(lerp(0.92, 1.02, settle(f, 22))) }}>
            EVERY OTHER
            <br />
            UPLOADER
            <br />
            <span style={{ color: '#8CA6C2' }}>IS A TOY</span>
          </div>
        </AbsoluteFill>
      );
    }

    // 1.60-2.90s (96..174): Fresh macro hand gliding sleek mouse
    if (f < 174) return <MacroShot src="macro/he_mouse.mp4" startFromSec={0.8} localF={f - 96} durF={78} />;

    // 2.90-4.30s (174..258): Ultra-clean Pricing Destruction Card ($99/mo vs $0)
    if (f < 258) {
      const p = settle(f - 174, 20);
      return (
        <AbsoluteFill style={{ backgroundColor: WHITE, justifyContent: 'center', alignItems: 'center', padding: 80 }}>
          <div style={{ width: 880, display: 'flex', flexDirection: 'column', gap: 28, ...gpu(lerp(0.94, 1.0, p)) }}>
            <div style={{ padding: '38px 42px', borderRadius: 24, backgroundColor: '#F6F7F9', border: `2px solid ${BORDER}`, display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
              <span style={{ fontSize: 40, fontWeight: 700, color: MUTED }}>Fake bot wrappers</span>
              <span style={{ fontFamily: fonts.mono, fontSize: 48, fontWeight: 800, color: '#A13434', textDecoration: 'line-through' }}>$99/mo</span>
            </div>
            <div style={{ padding: '44px 42px', borderRadius: 24, backgroundColor: NAVY, display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
              <span style={{ fontSize: 46, fontWeight: 900, color: '#FFFFFF' }}>Uploader VA</span>
              <span style={{ fontFamily: fonts.mono, fontSize: 64, fontWeight: 900, color: '#76BE8A' }}>$0</span>
            </div>
          </div>
        </AbsoluteFill>
      );
    }

    // 4.30-5.60s (258..336 — BASS DROP!): Fresh macro mechanical keyboard typing
    if (f < 336) return <MacroShot src="macro/he_typing.mp4" startFromSec={0.8} localF={f - 258} durF={78} />;

    // 5.60-6.90s (336..414): Macro white mouse click profile
    if (f < 414) return <MacroShot src="macro/click_profile.mp4" startFromSec={1.0} localF={f - 336} durF={78} />;

    // 6.90-8.20s (414..492): Clean 1-Concept Card — FULL YOUTUBE STUDIO
    if (f < 492) {
      const p = settle(f - 414, 20);
      return (
        <AbsoluteFill style={{ backgroundColor: WHITE, justifyContent: 'center', alignItems: 'center', padding: 80 }}>
          <div style={{ textAlign: 'center', ...gpu(lerp(0.92, 1.02, p)) }}>
            <div style={{ fontFamily: fonts.mono, fontSize: 28, fontWeight: 800, letterSpacing: '0.14em', color: SLATE, marginBottom: 18 }}>
              NOT A CRIPPLED API TOOL
            </div>
            <div style={{ fontSize: 96, fontWeight: 900, letterSpacing: '-0.045em', lineHeight: 0.96, color: INK }}>
              FULL YOUTUBE
              <br />
              STUDIO
            </div>
            <div style={{ marginTop: 26, fontSize: 34, fontWeight: 700, color: OK }}>
              Monetization · End screens · Private
            </div>
          </div>
        </AbsoluteFill>
      );
    }

    // 8.20-9.50s (492..570): Fresh macro Mini PC fleet hardware shot
    if (f < 570) return <MacroShot src="macro/he_minipc.mp4" startFromSec={1.0} localF={f - 492} durF={78} />;

    // 9.50-10.90s (570..654): Deep Slate Comparison Bar (Bots 19 vs Ours 94)
    if (f < 654) {
      const p = ease.out(clamp((f - 570) / 40, 0, 1));
      return (
        <AbsoluteFill style={{ backgroundColor: NAVY, justifyContent: 'center', alignItems: 'center', padding: 90 }}>
          <div style={{ width: 900, display: 'flex', flexDirection: 'column', gap: 54 }}>
            <div>
              <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: 48, fontWeight: 800, color: '#9FB1C5', marginBottom: 18 }}>
                <span>Bots</span>
                <span style={{ fontFamily: fonts.mono }}>19</span>
              </div>
              <div style={{ height: 42, borderRadius: 12, backgroundColor: 'rgba(255,255,255,0.10)', overflow: 'hidden' }}>
                <div style={{ height: '100%', width: `${(19 * p).toFixed(1)}%`, borderRadius: 12, backgroundColor: '#6D839C' }} />
              </div>
            </div>
            <div>
              <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: 54, fontWeight: 900, color: '#FFFFFF', marginBottom: 18 }}>
                <span>Uploader VA</span>
                <span style={{ fontFamily: fonts.mono }}>94</span>
              </div>
              <div style={{ height: 46, borderRadius: 12, backgroundColor: 'rgba(255,255,255,0.10)', overflow: 'hidden' }}>
                <div style={{ height: '100%', width: `${(94 * p).toFixed(1)}%`, borderRadius: 12, backgroundColor: '#FFFFFF' }} />
              </div>
            </div>
          </div>
        </AbsoluteFill>
      );
    }

    // 10.90-12.30s (654..738): ONE STATEMENT — THE BEST EVER BUILT
    if (f < 738) {
      return (
        <AbsoluteFill style={{ backgroundColor: NAVY, justifyContent: 'center', alignItems: 'center', padding: 64 }}>
          <div style={{ textAlign: 'center', fontSize: 124, fontWeight: 900, letterSpacing: '-0.05em', lineHeight: 0.94, color: '#FFFFFF', ...gpu(lerp(0.9, 1.04, settle(f - 654, 22))) }}>
            THE BEST
            <br />
            <span style={{ color: '#8CA6C2' }}>EVER BUILT</span>
          </div>
        </AbsoluteFill>
      );
    }

    // 12.30-16.00s (738..960): Clean White Circular Ring Logo Reveal
    return (
      <PeakRingEndcard
        localF={f - 738}
        durF={222}
        title="Uploader VA"
        subtitle="+ ChannelVault Beta · $0"
        pill="schreinercontentsystems.com"
      />
    );
  };

  return (
    <AbsoluteFill style={{ fontFamily: fonts.inter, overflow: 'hidden' }}>
      {/* 100% PURE MASTERED TRACK — ZERO WEIRD SFX! */}
      <Music
        src="teaser_blitz/money_reason_we_exist.mp3"
        startFrom={0}
        enterAt={0}
        endAt={peakMoneyDuration - 12}
        volume={0.90}
        fadeIn={3}
        fadeOut={34}
      />
      {renderScene()}
    </AbsoluteFill>
  );
};
