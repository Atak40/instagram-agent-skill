// Remotion sürümü: kelime kelime zıplayan altyazılar, yaylı geçişler, ilerleme çubuğu.
import React from 'react';
import { AbsoluteFill, Audio, Img, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig, Easing } from 'remotion';
import plan from './plan.json';

const IMGS = ['a_s1.png', 'a_s2.png', 'a_s3.png', null, 'a_s5.png'];
const SANS = 'DejaVu Sans', SERIF = 'DejaVu Serif';

const Scene: React.FC<{ i: number; from: number; to: number }> = ({ i, from, to }) => {
  const f = useCurrentFrame(); const { fps } = useVideoConfig();
  const local = f - from, len = to - from;
  const enter = spring({ frame: local, fps, config: { damping: 18, mass: 0.8 } });
  const zoom = interpolate(local, [0, len], [1.08, 1.2]);
  const pan = interpolate(local, [0, len], i % 2 ? [30, -30] : [-30, 30]);
  const radius = interpolate(enter, [0, 1], [0, 150]);
  const out = interpolate(local, [len - 6, len], [1, 0], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });
  return (
    <AbsoluteFill style={{ clipPath: `circle(${radius}% at 50% 45%)`, opacity: out }}>
      <Img src={staticFile(IMGS[i]!)} style={{ width: '100%', height: '100%', objectFit: 'cover',
        transform: `scale(${zoom}) translateX(${pan}px)` }} />
      <AbsoluteFill style={{ background: 'linear-gradient(transparent 55%, rgba(0,0,0,0.65) 80%, rgba(0,0,0,0.75))' }} />
    </AbsoluteFill>
  );
};

const Caption: React.FC<{ text: string; from: number; to: number }> = ({ text, from, to }) => {
  const f = useCurrentFrame(); const { fps } = useVideoConfig();
  const words = text.split(' ');
  const speak = (to - from) - fps * 0.6;
  const per = speak / words.length;
  return (
    <div style={{ position: 'absolute', top: 1180, left: 70, right: 70, display: 'flex', flexWrap: 'wrap',
      justifyContent: 'center', gap: '10px 20px' }}>
      {words.map((w, k) => {
        const start = from + 2 + k * per;
        const s = spring({ frame: f - start, fps, config: { damping: 12, stiffness: 180 } });
        const active = f >= start && f < start + per;
        return (
          <span key={k} style={{ fontFamily: SANS, fontWeight: 800, fontSize: 74, lineHeight: 1.15,
            color: active ? '#FFD447' : 'white', opacity: s, transform: `translateY(${(1 - s) * 40}px) scale(${0.7 + 0.3 * s})`,
            textShadow: '0 4px 0 #000, 0 0 24px rgba(0,0,0,0.6)', display: 'inline-block' }}>{w}</span>
        );
      })}
    </div>
  );
};

const Quote: React.FC<{ from: number; to: number }> = ({ from, to }) => {
  const f = useCurrentFrame(); const { fps } = useVideoConfig();
  const local = f - from, len = to - from;
  const q = plan.quote as any;
  const p = spring({ frame: local, fps, config: { damping: 14 } });
  const words = ('“' + q.tr + '”').split(' ');
  const reveal = len * 0.55;
  const out = interpolate(local, [len - 6, len], [1, 0], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });
  return (
    <AbsoluteFill style={{ background: '#F6EFE3', opacity: out, alignItems: 'center' }}>
      <Img src={staticFile('a_s5.png')} style={{ position: 'absolute', width: '100%', height: '100%', objectFit: 'cover',
        filter: 'blur(40px)', opacity: 0.25 }} />
      <div style={{ marginTop: 330, width: 460, height: 460, borderRadius: '50%', border: '14px solid #C8202A',
        overflow: 'hidden', transform: `scale(${p}) rotate(${(1 - p) * -20}deg)` }}>
        <Img src={staticFile('portre.jpg')} style={{ width: '100%', height: '100%', objectFit: 'cover', filter: 'grayscale(1)' }} />
      </div>
      <div style={{ fontFamily: SANS, fontSize: 52, marginTop: 40, opacity: p }}>{q.name_tr}</div>
      <div style={{ fontFamily: SANS, fontSize: 34, color: '#888', opacity: p }}>{q.years_tr}</div>
      <div style={{ fontFamily: SERIF, fontSize: 66, lineHeight: 1.3, textAlign: 'center', margin: '60px 80px 0' }}>
        {words.map((w, k) => {
          const s = interpolate(local - 6 - (k * reveal) / words.length, [0, 8], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });
          return <span key={k} style={{ opacity: s, display: 'inline-block', marginRight: 16, transform: `translateY(${(1 - s) * 20}px)` }}>{w}</span>;
        })}
      </div>
    </AbsoluteFill>
  );
};

export const Video: React.FC = () => {
  const f = useCurrentFrame(); const { fps, durationInFrames } = useVideoConfig();
  const tl = plan.timeline.map(([a, b]) => [Math.round(a * fps), Math.round(b * fps)]);
  const intro = Math.round(plan.intro * fps);
  const idx = tl.findIndex(([a, b], j) => f < b || j === tl.length - 1);
  const coverZoom = interpolate(f, [0, intro], [1, 1.06]);
  return (
    <AbsoluteFill style={{ background: '#000' }}>
      <Audio src={staticFile('ses.wav')} />
      {f < intro ? (
        <AbsoluteFill style={{ opacity: interpolate(f, [intro - 6, intro], [1, 0], { extrapolateLeft: 'clamp' }) }}>
          <Img src={staticFile('kapak.png')} style={{ width: '100%', height: '100%', transform: `scale(${coverZoom})` }} />
        </AbsoluteFill>
      ) : idx === 3 ? (
        <Quote from={tl[3][0]} to={tl[3][1]} />
      ) : (
        <>
          <Scene i={idx} from={tl[idx][0]} to={tl[idx][1]} />
          <Caption text={plan.lines[idx] as string} from={tl[idx][0]} to={tl[idx][1]} />
        </>
      )}
      <div style={{ position: 'absolute', top: 0, left: 0, height: 10, background: '#FFD447',
        width: `${(f / durationInFrames) * 100}%`, boxShadow: '0 0 12px #FFD447' }} />
    </AbsoluteFill>
  );
};
