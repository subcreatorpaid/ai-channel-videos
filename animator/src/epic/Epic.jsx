// Epic 3D format ("What If You Were Born As …" in cel-shaded 3D). Spec style "epic": the 3D stage renders each shot
// with three.js; titles, place tags, counters, name tags, chapter cards and transitions sit on top in HTML.
import React, {useLayoutEffect, useRef, useState} from 'react';
import {AbsoluteFill, Audio, useCurrentFrame, staticFile, delayRender, continueRender, interpolate} from 'remotion';
import {renderer} from './engine';
import {renderShot} from './director';

const SERIF = "'Bitter', Georgia, serif", SANS = "'Inter', Arial, sans-serif";
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const eo = (x) => 1 - Math.pow(1 - clamp(x), 3);

const fontFaces = `@font-face{font-family:'Bitter';src:url(${staticFile('Bitter-ExtraBold.ttf')});font-weight:800}
@font-face{font-family:'Inter';src:url(${staticFile('Inter-Bold.otf')});font-weight:700}@font-face{font-family:'Inter';src:url(${staticFile('Inter-Black.otf')});font-weight:900}
@font-face{font-family:'BitterI';src:url(${staticFile('Bitter-SemiBoldItalic.ttf')})}`;

const Stage = ({spec, shot, lf, frame}) => {
  const ref = useRef(null);
  const [h] = useState(() => delayRender('three'));
  useLayoutEffect(() => {
    if (!ref.current) return;
    const R = renderer(ref.current);
    try { renderShot(R, spec, shot, lf); } catch (e) { console.error(e); }
    continueRender(h);
  }, [frame]);
  return <canvas ref={ref} width={1920} height={1080} style={{position: 'absolute', inset: 0, width: 1920, height: 1080}} />;
};

// word -> frame inside a shot (falls back to the shot start)
const wordFrame = (shot, w) => { if (!w) return shot.from; const x = (shot.words || []).find((q) => q.w === String(w).toLowerCase()); return x ? x.f : shot.from; };

const HeroTitle = ({s, f, shot}) => { const t = f - wordFrame(shot, s.word), p = eo(t / 10);
  return t < 0 ? null : (<div style={{position: 'absolute', left: (s.x ?? 0.3) * 1920 - 500, top: (s.y ?? 0.42) * 1080 - 70, width: 1000, textAlign: 'center', opacity: p, transform: `scale(${1.15 - 0.15 * p})`}}>
    <div style={{fontFamily: SERIF, fontWeight: 800, fontSize: 104, color: '#F6ECD8', letterSpacing: 4, textShadow: '0 6px 0 #2a1a10, 0 0 40px rgba(0,0,0,0.5)'}}>{s.name}</div>
    {s.sub && <div style={{fontFamily: 'BitterI', fontSize: 38, color: '#F6ECD8', opacity: 0.9, textShadow: '0 3px 0 #2a1a10'}}>{s.sub}</div>}</div>); };
const Place = ({s, f, shot}) => { const t = f - shot.from, p = eo((t - 6) / 10);
  return (<div style={{position: 'absolute', left: 70, top: 60, opacity: p, transform: `translateX(${(1 - p) * -30}px)`, fontFamily: SANS, fontWeight: 900, fontSize: 30, letterSpacing: 6, color: '#F6ECD8', textShadow: '0 3px 8px rgba(0,0,0,0.7)'}}>
    {s.text}{s.sub && <div style={{fontWeight: 700, fontSize: 22, letterSpacing: 4, opacity: 0.8, marginTop: 6}}>{s.sub}</div>}</div>); };
const Counter = ({s, f, shot}) => { let val = null, k = 0; (s.steps || []).forEach((st, i) => { const fr = wordFrame(shot, st.word); if (f >= fr) { val = st.value; k = i; } });
  if (val == null) return null; const t = f - wordFrame(shot, s.steps[k].word), pop = 1 + 0.25 * Math.max(0, 1 - t / 6);
  return (<div style={{position: 'absolute', right: 80, top: 70, background: 'rgba(26,18,12,0.88)', border: '3px solid #C9A060', borderRadius: 10, padding: '12px 26px', textAlign: 'center', transform: `scale(${pop})`}}>
    <div style={{fontFamily: SANS, fontWeight: 900, fontSize: 18, letterSpacing: 5, color: '#C9B08A'}}>{s.label}</div>
    <div style={{fontFamily: SERIF, fontWeight: 800, fontSize: 56, color: '#F6ECD8'}}>{val}</div></div>); };
const NameTag = ({s, f, shot}) => { const t = f - (s.from ?? shot.from), p = eo(t / 8), out = 1 - eo((t - (s.frames || 70)) / 8);
  if (t < 0) return null; return (<div style={{position: 'absolute', left: 90, bottom: 90, opacity: p * out, transform: `translateY(${(1 - p) * 20}px)`}}>
    <div style={{width: 60, height: 4, background: '#C9A060', marginBottom: 10}} />
    <div style={{fontFamily: SERIF, fontWeight: 800, fontSize: 46, color: '#F6ECD8', textShadow: '0 3px 0 #2a1a10'}}>{s.name}</div>
    {s.sub && <div style={{fontFamily: SANS, fontWeight: 700, fontSize: 22, letterSpacing: 4, color: '#E8D8B8', textShadow: '0 2px 6px #000'}}>{s.sub}</div>}</div>); };
const Stamp = ({s, f, shot}) => { const t = f - wordFrame(shot, s.word); if (t < 0) return null; const p = eo(t / 6);
  return (<div style={{position: 'absolute', left: (s.x ?? 0.5) * 1920 - 400, top: (s.y ?? 0.2) * 1080, width: 800, textAlign: 'center', fontFamily: SERIF, fontWeight: 800, fontSize: s.size || 84, color: '#F6ECD8',
    letterSpacing: 6, opacity: p, transform: `scale(${1.4 - 0.4 * p})`, textShadow: '0 5px 0 #2a1a10, 0 0 30px rgba(0,0,0,0.6)'}}>{s.text}</div>); };
const Chapter = ({s, f, shot}) => { const t = f - shot.from, p = eo((t - 3) / 10), out = 1 - eo((t - (shot.frames - 8)) / 8);
  return (<AbsoluteFill style={{background: 'radial-gradient(ellipse at 50% 50%, #2a1a12 0%, #0a0604 75%)', alignItems: 'center', justifyContent: 'center', opacity: out}}>
    <div style={{fontFamily: SANS, fontWeight: 900, fontSize: 22, letterSpacing: 12, color: '#C9A060', opacity: p}}>{s.kicker || `CHAPTER ${s.n}`}</div>
    <div style={{fontFamily: SERIF, fontWeight: 800, fontSize: 92, color: '#F6ECD8', opacity: p, filter: `blur(${(1 - p) * 8}px)`, marginTop: 14}}>{s.title}</div>
    {s.sub && <div style={{fontFamily: 'BitterI', fontSize: 34, color: '#C9B08A', opacity: p, marginTop: 10}}>{s.sub}</div>}</AbsoluteFill>); };
const EndCard = ({s, f, shot}) => { const t = f - shot.from, p = eo((t - 10) / 14);
  return (<AbsoluteFill style={{alignItems: 'center', justifyContent: 'center', background: `rgba(10,6,4,${0.55 * p})`}}>
    <div style={{fontFamily: SERIF, fontWeight: 800, fontSize: 76, color: '#F6ECD8', opacity: p, textAlign: 'center', maxWidth: 1400, textShadow: '0 5px 0 #2a1a10'}}>{s.question}</div>
    <div style={{fontFamily: SANS, fontWeight: 700, fontSize: 30, color: '#E8D8B8', opacity: eo((t - 40) / 14), marginTop: 30}}>{s.text}</div></AbsoluteFill>); };

// transitions at a shot's start: flash, dip (to black), whip (motion blur sideways), zoom (punch through)
const trStyle = (tr, t) => {
  if (tr === 'whip') { const k = 1 - eo(t / 7); return {filter: `blur(${k * 26}px)`, transform: `translateX(${k * 260}px) scale(${1 + k * 0.08})`}; }
  if (tr === 'zoom') { const k = 1 - eo(t / 9); return {filter: `blur(${k * 14}px)`, transform: `scale(${1 + k * 0.35})`}; }
  if (tr === 'tilt') { const k = 1 - eo(t / 9); return {filter: `blur(${k * 18}px)`, transform: `translateY(${k * -300}px)`}; }
  if (tr === 'iris') { const k = eo(t / 12); return {clipPath: `circle(${k * 120}% at 50% 50%)`}; }
  if (tr === 'slide') { const k = 1 - eo(t / 10); return {transform: `translateX(${k * 1920}px)`}; }
  return {};
};
// the outgoing half of a transition: zoom/into pushes through the frame, whip smears out
const outStyle = (tr, left) => {
  if (tr === 'zoom' || tr === 'into') { const k = clamp(1 - left / 8); return {filter: `blur(${k * k * 16}px)`, transform: `scale(${1 + k * k * 0.6})`}; }
  if (tr === 'whip') { const k = clamp(1 - left / 6); return {filter: `blur(${k * 22}px)`, transform: `translateX(${-k * 240}px)`}; }
  return {};
};

export const Epic = (props) => {
  const f = useCurrentFrame();
  const shots = props.shots || [];
  let i = shots.findIndex((s) => f >= s.from && f < s.from + s.frames); if (i < 0) i = f < (shots[0]?.from || 0) ? 0 : shots.length - 1;
  const shot = shots[i] || {from: 0, frames: 1};
  const lf = f - shot.from, is3d = shot.set && shot.type !== 'chapter';
  const tr = shot.tr || 'cut';
  const flash = tr === 'flash' ? Math.max(0, 1 - lf / 8) : 0, dip = tr === 'dip' ? Math.max(0, 1 - lf / 10) : 0;
  const prev = shots[i - 1], outDip = shots[i + 1]?.tr === 'dip' ? clamp((lf - (shot.frames - 8)) / 8) : 0;
  const O = shot.overlays || {};
  return (<AbsoluteFill style={{background: '#000', overflow: 'hidden'}}>
    <style>{fontFaces}</style>
    {props.audio && <Audio src={staticFile(props.audio)} />}
    <AbsoluteFill style={outStyle(shots[i + 1]?.tr, shot.frames - lf)}><AbsoluteFill style={trStyle(tr === 'into' ? 'zoom' : tr, lf)}>{is3d && <Stage spec={props} shot={shot} lf={lf} frame={f} />}</AbsoluteFill></AbsoluteFill>
    {/* film grade: vignette + faint grain */}
    <AbsoluteFill style={{pointerEvents: 'none', background: 'radial-gradient(ellipse at 50% 45%, rgba(0,0,0,0) 55%, rgba(20,10,4,0.45) 100%)'}} />
    {shot.type === 'chapter' && <Chapter s={shot} f={f} shot={shot} />}
    {O.hero && <HeroTitle s={O.hero} f={f} shot={shot} />}
    {O.place && <Place s={O.place} f={f} shot={shot} />}
    {O.counter && <Counter s={O.counter} f={f} shot={shot} />}
    {O.stamp && <Stamp s={O.stamp} f={f} shot={shot} />}
    {O.name && <NameTag s={O.name} f={f} shot={shot} />}
    {O.end && <EndCard s={O.end} f={f} shot={shot} />}
    {flash > 0 && <AbsoluteFill style={{background: '#FFF6E0', opacity: flash}} />}
    {(dip > 0 || outDip > 0) && <AbsoluteFill style={{background: '#000', opacity: Math.max(dip, outDip)}} />}
    {props.fadeOut && f > props.total - 45 && <AbsoluteFill style={{background: '#000', opacity: (f - (props.total - 45)) / 45}} />}
  </AbsoluteFill>);
};
