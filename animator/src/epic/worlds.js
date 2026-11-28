// Places for the epic 3D format. world(name, opts) builds a THREE.Scene once (cached by name + options) with its
// sky, light, fog, ground and set dressing. Ground height at (x, z) is scene.userData.h(x, z) for placing people.
import {THREE, m, G, group, toon, flat, lerp, clamp, hash, fbm, fluted, SKIES, skyDome, lights, clouds, glow, terrain, hillsFn, particles, crowd} from './engine';
import {person, poseRig, POSES} from './people';

const STONE = '#D8CDB6', STONE2 = '#BDAF94', MARBLE = '#EEE8DA', TILE = '#B5603E', WOOD = '#7A5232', PLASTER = '#E8DCC4';

// ---------------------------------------------------------------- set pieces
export const column = (r = 0.4, h = 5, col = MARBLE) => group(m(fluted(r, h), col, {pos: [0, h / 2 + 0.25, 0]}), m(G.cyl(r * 1.25, r * 1.3, 0.25, 16), col, {pos: [0, 0.12, 0]}),
  m(G.cyl(r * 1.35, r * 1.05, 0.22, 16), col, {pos: [0, h + 0.36, 0]}), m(G.box(r * 2.9, 0.18, r * 2.9), col, {pos: [0, h + 0.56, 0]}));
export const persianColumn = (h = 10) => group(m(fluted(0.42, h, 20), '#D9C7A6', {pos: [0, h / 2 + 0.6, 0]}), m(G.cyl(0.9, 1.0, 0.6, 18), '#C9B796', {pos: [0, 0.3, 0]}),
  m(G.box(2.2, 0.8, 0.8), '#C9A86A', {pos: [0, h + 1.0, 0]}), ...[-1, 1].map((s) => m(G.sph(0.42, 12, 10), '#C9A86A', {pos: [s * 1.0, h + 1.3, 0.25], scale: [1, 1.1, 1.4]})),
  ...[-1, 1].map((s) => m(G.cone(0.08, 0.35, 6), '#C9A86A', {pos: [s * 1.05, h + 1.75, 0.3], rot: [0, 0, s * -0.4], px: 1.8})));
export const roofGable = (w, d, h, col = TILE) => { const sh = new THREE.Shape([new THREE.Vector2(-w / 2, 0), new THREE.Vector2(w / 2, 0), new THREE.Vector2(0, h)]);
  const g = new THREE.ExtrudeGeometry(sh, {depth: d, bevelEnabled: false}); g.translate(0, 0, -d / 2); return m(g, col); };
export const house = (w = 5, d = 4, h = 3, wall = PLASTER, roof = TILE) => group(m(G.box(w, h, d), wall, {pos: [0, h / 2, 0]}), at(roofGable(w + 0.6, d + 0.6, 1.3, roof), 0, h, 0),
  m(G.box(0.9, 1.7, 0.1), WOOD, {pos: [0, 0.85, d / 2 + 0.02]}), m(G.box(0.6, 0.5, 0.1), '#3A2A20', {pos: [w * 0.3, h * 0.62, d / 2 + 0.02], px: 1.8}));
const at = (o, x, y, z) => { o.position.set(x, y, z); return o; };
export const tree = (kind = 'olive', s = 1) => {
  if (kind === 'cypress') return group(m(G.cyl(0.12, 0.16, 1.2, 6), '#5A3A22', {pos: [0, 0.6, 0]}), m(G.cone(0.9 * s, 6 * s, 10), '#3E5A36', {pos: [0, 1 + 3 * s, 0]}));
  if (kind === 'palm') { const g = group(m(G.cyl(0.14, 0.22, 6 * s, 7), '#8A6A44', {pos: [0, 3 * s, 0], rot: [0, 0, 0.08]}));
    for (let i = 0; i < 8; i++) { const a = (i / 8) * Math.PI * 2; g.add(m(G.box(0.35, 0.05, 2.6 * s), '#4E7A3A', {pos: [Math.cos(a) * 1.1 + 0.25, 6 * s - 0.2, Math.sin(a) * 1.1], rot: [0.5, -a + Math.PI / 2, 0], px: 1.8})); } return g; }
  const g = group(m(G.cyl(0.16, 0.24, 1.8, 7), '#6A5034', {pos: [0, 0.9, 0], rot: [0.08, 0, 0.1]}));
  const col = kind === 'oak' ? '#5E7A3E' : '#7E8C5A';
  for (let i = 0; i < 6; i++) g.add(m(G.sph(1.0 * s, 10, 8), col, {pos: [(hash(i) - 0.5) * 1.8 * s, 2.2 + hash(i + 4) * 1.0 * s, (hash(i + 8) - 0.5) * 1.6 * s], scale: [1, 0.8, 1]}));
  return g;
};
export const rock = (s = 1, col = '#9A8C78', seed = 1) => { const g = new THREE.DodecahedronGeometry(s, 0); const p = g.attributes.position;
  for (let i = 0; i < p.count; i++) { const k = Math.round(p.getX(i) * 97 / s) * 7.1 + Math.round(p.getY(i) * 97 / s) * 3.3 + Math.round(p.getZ(i) * 97 / s) * 1.7; p.setXYZ(i, p.getX(i) * (0.8 + hash(k + seed) * 0.4), p.getY(i) * (0.6 + hash(k * 2 + seed) * 0.3), p.getZ(i) * (0.8 + hash(k * 3 + seed) * 0.4)); }
  g.computeVertexNormals(); return m(g, col); };
export const tent = (s = 1, col = '#C8A878') => { const g = new THREE.ConeGeometry(2.2 * s, 2.6 * s, 4); g.rotateY(Math.PI / 4); return group(m(g, col, {pos: [0, 1.3 * s, 0]}), m(G.box(0.8 * s, 1.2 * s, 0.05), '#5A3A22', {pos: [0, 0.6 * s, 1.55 * s], px: 1.6})); };
export const ship = (s = 1, sail = '#E8DCC0') => group(m(G.cap(0.9, 9, 10), '#6A4A30', {rot: [Math.PI / 2, 0, 0], scale: [1.3, 1, 0.5], pos: [0, 0.4, 0]}),
  m(G.box(2.0, 0.2, 9), '#8A6440', {pos: [0, 0.75, 0]}), m(G.cyl(0.08, 0.1, 7, 6), '#5A3A22', {pos: [0, 4.2, 0]}), m(G.box(5, 3.4, 0.08), sail, {pos: [0, 5.2, 0.1]}),
  m(G.cone(0.5, 1.6, 8), '#C9963E', {pos: [0, 0.6, 5.6], rot: [Math.PI / 2, 0, 0]}), ...Array.from({length: 10}, (_, i) => m(G.box(0.06, 0.06, 2.6), '#5A3A22', {pos: [i % 2 ? 1.6 : -1.6, 0.2, -3.6 + Math.floor(i / 2) * 1.8], rot: [0.5, 0, (i % 2 ? -1 : 1) * 1.1], px: 1.2})));
export const couch = () => group(m(G.box(2.2, 0.45, 0.9), WOOD, {pos: [0, 0.45, 0]}), m(G.box(2.1, 0.15, 0.85), '#A8322A', {pos: [0, 0.74, 0]}), m(G.box(0.3, 0.5, 0.85), WOOD, {pos: [-1.0, 0.95, 0]}));
export const brazier = () => group(m(G.cyl(0.35, 0.15, 0.3, 12), '#8A6A3A', {pos: [0, 1.0, 0]}), m(G.cyl(0.05, 0.08, 1.0, 6), '#5A4A30', {pos: [0, 0.5, 0]}), m(G.cone(0.25, 0.5, 8), '#FFB040', {pos: [0, 1.35, 0], px: 0, mat: {emissive: new THREE.Color('#FF8020')}}), at(glow('#FF9040', 3.5, 0.7), 0, 1.4, 0));
export const pyramid = (s = 30, col = '#E2C894') => { const g = new THREE.ConeGeometry(s * 0.75, s * 0.65, 4); g.rotateY(Math.PI / 4); return m(g, col, {pos: [0, s * 0.32, 0], px: 3}); };
export const knot = () => { const g = new THREE.TorusKnotGeometry(0.42, 0.07, 160, 10, 3, 7); return group(m(g, '#B08A5A', {px: 2}), m(G.cyl(0.06, 0.06, 2.0, 8), WOOD, {pos: [0, -1.1, 0]})); };
export const cart = () => group(m(G.box(1.6, 0.25, 2.4), WOOD, {pos: [0, 0.8, 0]}), ...[-1, 1].map((s) => m(G.cyl(0.55, 0.55, 0.1, 18), '#5A3A22', {pos: [s * 0.85, 0.55, 0], rot: [0, 0, Math.PI / 2]})), m(G.box(0.1, 0.1, 3), WOOD, {pos: [0, 0.75, 2.4]}));
export const bed = () => group(m(G.box(1.2, 0.55, 2.3), WOOD, {pos: [0, 0.3, 0]}), m(G.box(1.1, 0.18, 2.2), '#EDE4CF', {pos: [0, 0.65, 0]}), m(G.box(1.15, 0.12, 1.4), '#6A2E6E', {pos: [0, 0.75, -0.3]}), m(G.box(0.7, 0.16, 0.4), '#F4EEE4', {pos: [0, 0.8, 0.85]}));
export const cradle = () => group(m(G.sph(0.5, 18, 10, 0, Math.PI * 2, Math.PI / 2, Math.PI / 2), WOOD, {pos: [0, 0.75, 0], scale: [1, 0.6, 1.5], px: 0, mat: {side: THREE.DoubleSide}}),
  m(G.tor(0.5, 0.03, 6, 32), '#5A3A22', {pos: [0, 0.75, 0], rot: [Math.PI / 2, 0, 0], scale: [1, 1.5, 1], px: 1.6}), m(G.cyl(0.42, 0.42, 0.04, 20), '#E8DCC0', {pos: [0, 0.62, 0], scale: [1, 1, 1.45], px: 0}), m(G.box(0.08, 0.6, 0.08), WOOD, {pos: [0, 0.3, 0]}), m(G.box(0.7, 0.08, 0.08), WOOD, {pos: [0, 0.02, 0]}));
export const theatreSeats = (R = 22, rows = 12) => { const g = new THREE.Group(), t0 = -Math.PI * 0.62, tl = Math.PI * 1.24;
  for (let i = 0; i < rows; i++) { const r = R + i * 1.1;
    g.add(m(new THREE.CylinderGeometry(r, r, 0.5, 64, 1, true, t0, tl), '#B8AA90', {pos: [0, 0.25 + i * 0.5, 0], px: 1.4, mat: {side: THREE.DoubleSide}}));
    const tread = new THREE.RingGeometry(r, r + 1.1, 64, 1, Math.PI / 2 - t0 - tl, tl); tread.rotateX(-Math.PI / 2);
    g.add(m(tread, i % 2 ? STONE : '#CFC2A6', {pos: [0, 0.5 + i * 0.5, 0], px: 0, mat: {side: THREE.DoubleSide}})); }
  return g; };
export const banner = (col = '#7A2E5E') => group(m(G.cyl(0.04, 0.04, 4, 6), WOOD, {pos: [0, 2, 0], px: 1.6}), m(G.box(0.9, 1.3, 0.02), col, {pos: [0.45, 3.2, 0], px: 1.6}));

// ---------------------------------------------------------------- army blocks (instanced)
const soldierTemplate = (kind) => {
  const defs = {
    phalanx: {skin: 'olive', costume: 'armor', col2: '#B0302A', head: 'phrygian', greaves: true, props: {r: 'sarissa', l: {kind: 'shield', args: [0.33, '#B0302A']}}},
    hoplite: {skin: 'olive', costume: 'armor', col2: '#3E5A8A', head: 'phrygian', crest: '#2A2A2A', greaves: true, props: {r: 'spear', l: {kind: 'shield', args: [0.45, '#2E3E6A']}}},
    persian: {skin: 'tan', costume: 'robe', col: '#C8A040', col2: '#4A5A8A', trousers: '#4A3A5A', head: 'turban', col3: '#E8D8B0', props: {r: 'spear', l: {kind: 'shield', args: [0.38, '#8A6A30']}}},
    indian: {skin: 'brown', costume: 'chiton', col: '#F2EAD8', head: 'turban', col2: '#E8D8B0', props: {r: 'spear'}},
    macedon: {skin: 'olive', costume: 'chiton', col: '#B0302A', head: 'phrygian', props: {r: 'spear', l: {kind: 'shield', args: [0.33, '#B0302A']}}},
    civilian: {skin: 'olive', costume: 'chiton', col: '#D8C9A6', hair: 'curly'},
  };
  const R = person(defs[kind] || defs.phalanx); poseRig(R, kind === 'phalanx' ? POSES.march : kind === 'civilian' ? {} : POSES.hold, 0);
  if (kind === 'phalanx' && R.propR) { R.propR.rotation.x = Math.PI / 2 - 0.1; }
  return R.root;
};
const tplCache = {};
export const army = (kind, {rows = 8, cols = 16, dx = 1.1, dz = 1.2, x = 0, z = 0, ry = 0, jitter = 0.15, h} = {}) => {
  const t = tplCache[kind] || (tplCache[kind] = soldierTemplate(kind)), xf = [];
  for (let r = 0; r < rows; r++) for (let c = 0; c < cols; c++) {
    const lx = (c - (cols - 1) / 2) * dx + (hash(r * 31 + c) - 0.5) * jitter, lz = (r - (rows - 1) / 2) * dz + (hash(r * 7 + c * 3) - 0.5) * jitter;
    const wx = x + lx * Math.cos(ry) + lz * Math.sin(ry), wz = z - lx * Math.sin(ry) + lz * Math.cos(ry);
    xf.push([wx, h ? h(wx, wz) : 0, wz, ry + (hash(r + c * 5) - 0.5) * 0.12, 0.96 + hash(r * 3 + c) * 0.08]);
  }
  return crowd(t, xf, 1.6);
};
export const crowdOf = (kind, xf) => crowd(tplCache[kind] || (tplCache[kind] = soldierTemplate(kind)), xf, 1.6);

// ---------------------------------------------------------------- worlds
const flatFn = () => 0;
function base(tod, {ground = ['#9AA06A', '#B8A878', '#8A8A70', 14], h = flatFn, size = 700, fogMul = 1, noClouds} = {}) {
  const S = SKIES[tod] || SKIES.day, sc = new THREE.Scene();
  sc.background = new THREE.Color(S.hor); sc.fog = new THREE.Fog(S.fog, S.fogD[0] * fogMul, S.fogD[1] * fogMul);
  sc.add(skyDome(S)); sc.add(lights(S)); if (!noClouds && tod !== 'interior') sc.add(clouds(S));
  if (ground) { const t = terrain({size, seg: 140, hfn: h, colors: ground}); sc.add(t); }
  sc.userData.h = h; sc.userData.S = S; sc.userData.fx = [];
  return sc;
}
const mountains = (sc, col = '#8A8EA0', r = 260, n = 18, hmax = 60) => { for (let i = 0; i < n; i++) { const a = (i / n) * Math.PI * 2 + hash(i) * 0.3, hh = 25 + hash(i + 5) * hmax;
  const g = new THREE.ConeGeometry(hh * 1.5, hh, 9, 1); sc.add(m(g, col, {pos: [Math.cos(a) * r, hh / 2 - 4, Math.sin(a) * r], rot: [0, hash(i) * 3, 0], px: 0})); } };
const scatter = (sc, f, n, rmin, rmax, seed = 1, hFn) => { for (let i = 0; i < n; i++) { const a = hash(i * 1.7 + seed) * Math.PI * 2, r = rmin + hash(i * 3.1 + seed) * (rmax - rmin);
  const o = f(i); const x = Math.cos(a) * r, z = Math.sin(a) * r; o.position.set(x, hFn ? hFn(x, z) : 0, z); o.rotation.y = hash(i + seed) * 6; sc.add(o); } };

const BUILD = {
  // Pella: palace courtyard with a pebble-mosaic floor, colonnade, red roofs, hills behind
  pella: (tod) => { const h = hillsFn(10, 60, 0.01, 45), sc = base(tod, {h, ground: ['#9AA06A', '#B4A474', '#8A8A70', 10]});
    sc.add(m(G.box(36, 0.3, 26), '#D9CDB0', {pos: [0, 0.15, 0], px: 2}));
    sc.add(m(G.cyl(9, 9, 0.02, 64), '#CDBF9E', {pos: [0, 0.31, 0], px: 0})); for (let i = 0; i < 3; i++) sc.add(m(G.tor(4 + i * 2.2, 0.05, 4, 64), '#8A7A5A', {pos: [0, 0.33, 0], rot: [Math.PI / 2, 0, 0], px: 0}));
    for (let i = 0; i < 9; i++) { sc.add(at(column(0.38, 4.6), -16 + i * 4, 0.3, -12)); }
    [-1, 1].forEach((s) => { for (let i = 0; i < 5; i++) sc.add(at(column(0.38, 4.6), s * 17, 0.3, -9 + i * 4.5)); });
    sc.add(m(G.box(38, 1.0, 3), MARBLE, {pos: [0, 5.9, -12]})); sc.add(at(roofGable(39, 6, 2.4), 0, 6.3, -13.5));
    [-1, 1].forEach((s) => { sc.add(m(G.box(3, 1.0, 26), MARBLE, {pos: [s * 17, 5.9, 0]})); sc.add(m(G.box(6, 6, 26), PLASTER, {pos: [s * 21, 3, 0]})); });
    sc.add(m(G.box(40, 7, 2), PLASTER, {pos: [0, 3.5, -16]}));
    scatter(sc, () => tree('cypress', 1), 14, 30, 60, 3, h); scatter(sc, () => house(5, 4, 3), 10, 45, 90, 7, h); mountains(sc, '#9098A8');
    [-1, 1].forEach((s) => sc.add(at(banner('#7A2E5E'), s * 8, 0.3, -10.5)));
    sc.userData.floor = (x, z) => (Math.abs(x) < 18 && Math.abs(z) < 13 ? 0.3 : 0);
    return sc; },
  // Macedonian countryside: barley fields, stone farmhouses, goats, olive trees
  village: (tod) => { const h = hillsFn(8, 50, 0.014, 25), sc = base(tod, {h, ground: ['#C8B068', '#9AA060', '#8A8A70', 9]});
    for (let i = 0; i < 6; i++) { const hs = house(4 + hash(i) * 2, 3.5, 2.6, '#D8CCB0'); hs.position.set(-18 + i * 7 + hash(i) * 3, h(-18 + i * 7, -14 - hash(i + 2) * 8), -14 - hash(i + 2) * 8); hs.rotation.y = (hash(i) - 0.5) * 0.6; sc.add(hs); }
    scatter(sc, () => tree('olive', 0.9), 26, 12, 70, 5, h); scatter(sc, () => rock(0.6 + Math.random() * 0.6), 30, 6, 60, 9, h);
    for (let i = 0; i < 9; i++) { const g = goat(); g.position.set(6 + hash(i) * 10, 0, 4 + hash(i + 1) * 8); g.rotation.y = hash(i) * 6; sc.add(g); }
    mountains(sc, '#8E96A4'); return sc; },
  // feast hall interior: columns, couches, tables, braziers, warm torchlight
  hall: () => { const sc = base('interior', {ground: null}); sc.add(m(G.box(30, 0.2, 30), '#8A6A48', {pos: [0, -0.1, 0], px: 0}));
    for (let i = 0; i < 10; i++) sc.add(m(G.box(3, 0.02, 3), i % 2 ? '#A8322A' : '#D8C8A0', {pos: [-13.5 + i * 3, 0.01, 0], px: 0}));
    sc.add(m(G.box(30, 8, 0.4), '#6A3A28', {pos: [0, 4, -10]})); [-1, 1].forEach((s) => sc.add(m(G.box(0.4, 8, 30), '#6A3A28', {pos: [s * 12, 4, 0]})));
    for (let i = 0; i < 6; i++) { sc.add(at(column(0.32, 6, '#C8B898'), -10 + i * 4, 0, -7)); sc.add(at(column(0.32, 6, '#C8B898'), -10 + i * 4, 0, 6)); }
    for (let i = 0; i < 5; i++) { const c = couch(); c.position.set(-8 + i * 4, 0, -3.5); sc.add(c); sc.add(m(G.box(1.2, 0.5, 0.6), '#6A4A30', {pos: [-8 + i * 4, 0.25, -2.4]})); }
    for (let i = 0; i < 4; i++) { const b = brazier(); b.position.set(-9 + i * 6, 0, 1); sc.add(b); const pl = new THREE.PointLight('#FF9A50', 6, 14); pl.position.set(-9 + i * 6, 2, 1); sc.add(pl); }
    for (let i = 0; i < 6; i++) sc.add(m(G.box(1.6, 1.0, 0.05), ['#A8322A', '#C8A040', '#2E4A6A'][i % 3], {pos: [-10 + i * 4, 5, -9.75], px: 1.6}));
    return sc; },
  // Mieza: the school in a grove of the nymphs, stone benches, a stream, caves
  mieza: (tod) => { const h = hillsFn(7, 40, 0.02, 14), sc = base(tod, {h, ground: ['#7E9A58', '#9AA868', '#7A8070', 8]});
    scatter(sc, () => tree('oak', 1.3), 30, 10, 50, 2, h); scatter(sc, () => rock(1 + Math.random(), '#A89C88'), 18, 8, 40, 4, h);
    for (let i = 0; i < 3; i++) sc.add(m(G.box(2.4, 0.45, 0.6), STONE, {pos: [-3 + i * 3, 0.22, 1.5 + (i % 2)]}));
    sc.add(m(G.box(40, 0.05, 2.2), '#6A9AB0', {pos: [0, 0.03, -5], rot: [0, 0.2, 0], px: 0}));
    sc.add(at(rock(4, '#A49880', 3), -8, 0, -12)); sc.add(at(rock(5, '#A49880', 7), 6, 0, -14));
    for (let i = 0; i < 4; i++) sc.add(at(column(0.28, 3.2), -3 + i * 2, 0, -9));
    mountains(sc, '#8E9AA0'); return sc; },
  // open battle plain with an optional river, distant hills and dust
  plain: (tod, o = {}) => { const h = hillsFn(o.amp ?? 4, 80, 0.008, 60), sc = base(tod, {h, ground: o.ground || ['#A8A06A', '#BCA878', '#8A8A70', 12]});
    if (o.river) sc.add(m(G.box(500, 0.1, o.riverW || 14), o.riverCol || '#6A8EA0', {pos: [0, 0.15, o.riverZ ?? 0], rot: [0, o.riverRot || 0, 0], px: 0}));
    scatter(sc, () => tree(o.trees || 'olive', 1), 22, 70, 150, 6, h); scatter(sc, () => rock(0.8), 30, 20, 120, 8, h);
    mountains(sc, o.mtn || '#8E96A4', 300, 20, 70); return sc; },
  // the sea crossing to Asia: water, ships, a beach
  sea: (tod) => { const sc = base(tod, {ground: null});
    const wg = new THREE.PlaneGeometry(900, 900, 120, 120); wg.rotateX(-Math.PI / 2); const water = new THREE.Mesh(wg, toon('#4E7E96')); water.userData.wave = true; sc.add(water); sc.userData.water = water;
    const beach = terrain({size: 260, seg: 60, hfn: (x, z) => clamp((z - 30) * 0.12, -2, 6) + fbm(x * 0.05, z * 0.05) * 2, colors: ['#E2CC98', '#C8B080', '#8A9A60', 3]}); beach.position.z = 60; sc.add(beach);
    for (let i = 0; i < 9; i++) { const s = ship(1, i % 3 ? '#E8DCC0' : '#A8322A'); s.position.set(-30 + (i % 3) * 22 + hash(i) * 6, 0, -20 - Math.floor(i / 3) * 24 + hash(i + 3) * 8); sc.add(s); }
    mountains(sc, '#8A96A4', 280); return sc; },
  // theatre of Aegae
  theatre: (tod) => { const h = hillsFn(10, 50, 0.01, 40), sc = base(tod, {h}); const t = theatreSeats(); t.position.set(0, 0, 0); sc.add(t);
    const xf = []; for (let r = 1; r < 10; r++) for (let k = 0; k < 46; k++) { const a = -Math.PI * 0.58 + (k / 45) * Math.PI * 1.16 + (hash(r * 9 + k) - 0.5) * 0.02, rr = 22 + r * 1.1 + 0.5;
      if (hash(r * 13 + k * 7) < 0.25) continue; xf.push([Math.sin(a) * rr, 0.5 + r * 0.5 - 0.45, Math.cos(a) * rr, a + Math.PI, 0.95 + hash(k + r) * 0.1]); }
    sc.add(crowdOf('civilian', xf)); sc.userData.floor = (x, z) => (Math.hypot(x, z) < 10 ? 0.2 : 0);
    sc.add(m(G.cyl(10, 10, 0.2, 40), '#D8C8A8', {pos: [0, 0.1, 0]})); sc.add(m(G.box(26, 5, 2), STONE2, {pos: [0, 2.5, -14]}));
    for (let i = 0; i < 6; i++) sc.add(at(column(0.3, 4), -10 + i * 4, 0, -12.6));
    scatter(sc, () => tree('cypress'), 12, 40, 80, 9, h); mountains(sc); return sc; },
  // Gordium: dark temple with the ox-cart and the knot
  gordium: () => { const sc = base('interior', {ground: null}); sc.add(m(G.box(30, 0.2, 30), '#6A5440', {pos: [0, -0.1, 0], px: 0}));
    sc.add(m(G.box(20, 9, 0.4), '#5A4030', {pos: [0, 4.5, -6]})); for (let i = 0; i < 5; i++) sc.add(at(column(0.35, 6.5, '#B8A888'), -8 + i * 4, 0, -4.5));
    const c = cart(); c.position.set(0, 0, -1); sc.add(c); const k = knot(); k.position.set(0, 2.1, 1.3); sc.add(k); sc.userData.knot = k;
    [-3.5, 3.5].forEach((x) => { const b = brazier(); b.position.set(x, 0, 0.5); sc.add(b); const pl = new THREE.PointLight('#FF9A50', 7, 12); pl.position.set(x, 2, 0.5); sc.add(pl); });
    const shaft = glow('#FFE0A0', 10, 0.25); shaft.position.set(0, 6, -1); sc.add(shaft); return sc; },
  // Persian court: tall bull-headed columns, steps, carpets
  persia: (tod) => { const sc = base(tod, {ground: ['#D8C8A0', '#C8B48A', '#B8A07A', 10]});
    sc.add(m(G.box(60, 1.2, 50), '#CDB894', {pos: [0, 0.6, -10]})); for (let i = 0; i < 8; i++) sc.add(m(G.box(20, 0.2, 0.8), '#C2AC86', {pos: [0, 0.1 + i * 0.15, 15.6 - i * 0.8], px: 1.6}));
    for (let r = 0; r < 4; r++) for (let c = 0; c < 6; c++) sc.add(at(persianColumn(11), -15 + c * 6, 1.2, -4 - r * 7));
    sc.add(m(G.box(14, 0.03, 30), '#8A2A2A', {pos: [0, 1.22, -10], px: 0}));
    sc.add(m(G.box(3, 1.4, 1.6), '#C9A86A', {pos: [0, 1.9, -24]})); sc.add(m(G.box(3.2, 2.5, 0.3), '#C9A86A', {pos: [0, 3.1, -24.8]}));
    scatter(sc, () => tree('cypress', 1.2), 16, 45, 90, 4); mountains(sc, '#B0A08A', 260);
    sc.userData.floor = (x, z) => (Math.abs(x) < 30 && z > -35 && z < 15 ? 1.2 : z >= 15 && z < 16 && Math.abs(x) < 10 ? 1.2 - (z - 15) : 0); return sc; },
  // desert (Siwa, Gedrosia): dunes, a few palms
  desert: (tod, o = {}) => { const h = (x, z) => (Math.sin(x * 0.04 + z * 0.02) * 3 + fbm(x * 0.02, z * 0.02) * 6) * clamp(Math.hypot(x, z) / 25), sc = base(tod, {h, ground: ['#E8CC90', '#D8B478', '#C89C68', 8]});
    if (o.palms) scatter(sc, () => tree('palm', 1), 14, 10, 40, 3, h); scatter(sc, () => rock(1.2, '#C8A070'), 14, 20, 120, 5, h); mountains(sc, '#C8A884', 300, 14, 40); return sc; },
  // Egypt: Nile bank, palms, pyramids on the horizon, a temple pylon
  egypt: (tod) => { const sc = base(tod, {ground: ['#D8C08A', '#C8B07A', '#A89868', 10]});
    sc.add(m(G.box(600, 0.1, 30), '#5A8AA0', {pos: [0, 0.12, -40], px: 0})); scatter(sc, () => tree('palm', 1), 24, 15, 60, 4);
    [[-120, -220, 70], [-30, -260, 90], [70, -230, 55]].forEach(([x, z, s]) => sc.add(at(pyramid(s), x, 0, z)));
    sc.add(m(G.box(6, 12, 3), '#D8C094', {pos: [-7, 6, -6], rot: [0, 0, 0.03]})); sc.add(m(G.box(6, 12, 3), '#D8C094', {pos: [7, 6, -6], rot: [0, 0, -0.03]})); sc.add(m(G.box(3, 7, 2), '#2A1A10', {pos: [0, 3.5, -6.5], px: 0}));
    return sc; },
  // India: green riverbank, monsoon light, palms
  india: (tod, o = {}) => { const h = hillsFn(3, 60, 0.012, 50), sc = base(tod, {h, ground: ['#6E9A50', '#8AA860', '#6A8060', 10]});
    sc.add(m(G.box(500, 0.1, 30), '#6A8A80', {pos: [0, 0.15, o.riverZ ?? -25], px: 0})); scatter(sc, () => tree(hash(Math.random() * 99) > 0.5 ? 'palm' : 'oak', 1.1), 40, 30, 120, 3, h);
    mountains(sc, '#7E8E8A', 280, 18, 50); return sc; },
  // Alexander's tent at night
  tent: () => { const sc = base('interior', {ground: null}); sc.add(m(G.box(20, 0.2, 20), '#6A5038', {pos: [0, -0.1, 0], px: 0}));
    const t = new THREE.ConeGeometry(9, 7, 8, 1, true); const tm_ = new THREE.Mesh(t, toon('#B08A5A', {side: THREE.DoubleSide})); tm_.position.y = 3.5; sc.add(tm_);
    sc.add(m(G.cyl(0.12, 0.12, 7, 8), WOOD, {pos: [0, 3.5, 0]})); const b = bed(); b.position.set(-3, 0, -2); sc.add(b);
    const br = brazier(); br.position.set(1.5, 0, 1); sc.add(br); const pl = new THREE.PointLight('#FF9A50', 8, 16); pl.position.set(1.5, 2, 1); sc.add(pl);
    sc.add(m(G.box(2, 0.8, 1), WOOD, {pos: [3, 0.4, -2]})); sc.add(m(G.cyl(0.6, 0.6, 0.02, 20), '#E8DCC0', {pos: [3, 0.82, -2], px: 1})); return sc; },
  // Babylon: blue glazed walls and gate, palms, the palace bedchamber is 'chamber'
  babylon: (tod) => { const sc = base(tod, {ground: ['#D8C8A0', '#C8B48A', '#B8A07A', 10]});
    sc.add(m(G.box(80, 14, 4), '#2E5A9A', {pos: [0, 7, -30]})); for (let i = 0; i < 9; i++) sc.add(m(G.box(3, 18, 5), '#2A5090', {pos: [-36 + i * 9, 9, -30]}));
    for (let r = 0; r < 3; r++) for (let i = 0; i < 12; i++) sc.add(m(G.box(1.6, 1.0, 0.1), '#E8C060', {pos: [-30 + i * 5.4, 3 + r * 3.5, -27.9], px: 1.2}));
    sc.add(m(G.box(8, 10, 4.2), '#1A1410', {pos: [0, 5, -29.9], px: 0})); scatter(sc, () => tree('palm', 1.1), 20, 12, 60, 6); return sc; },
  chamber: () => { const sc = base('interior', {ground: null}); sc.add(m(G.box(20, 0.2, 20), '#6A5440', {pos: [0, -0.1, 0], px: 0}));
    sc.add(m(G.box(16, 8, 0.4), '#2E4A7A', {pos: [0, 4, -5]})); for (let i = 0; i < 8; i++) sc.add(m(G.box(1.2, 0.8, 0.05), '#E8C060', {pos: [-6 + i * 1.7, 5, -4.75], px: 1}));
    const b = bed(); b.position.set(0, 0, -2); b.rotation.y = Math.PI / 2; sc.add(b);
    [-3, 3].forEach((x) => { const br = brazier(); br.position.set(x, 0, 0); sc.add(br); const pl = new THREE.PointLight('#FF9A50', 6, 12); pl.position.set(x, 2, 0); sc.add(pl); }); return sc; },
  // a dark glowing backdrop for portraits and big moments
  void: (tod = 'glow') => { const sc = base(tod === 'day' ? 'glow' : tod, {ground: null, noClouds: true}); sc.add(m(G.cyl(30, 30, 0.2, 40), '#2A1810', {pos: [0, -0.1, 0], px: 0})); return sc; },
  // a table map of the known world, Greece to India, for routes and fly-ins
  map: () => { const sc = base('interior', {ground: null}); const tex = mapTexture(); const t = new THREE.Mesh(new THREE.PlaneGeometry(40, 22), new THREE.MeshToonMaterial({map: tex, gradientMap: undefined}));
    t.rotation.x = -Math.PI / 2; sc.add(t); sc.add(m(G.box(41, 0.6, 23), '#5A3A22', {pos: [0, -0.32, 0]})); sc.userData.mapW = 40; sc.userData.mapH = 22;
    const pl = new THREE.PointLight('#FFC080', 30, 60); pl.position.set(0, 14, 6); sc.add(pl); return sc; },
};
function goat() { return group(m(G.cap(0.18, 0.45, 8), '#EDE6D8', {pos: [0, 0.55, 0], rot: [Math.PI / 2, 0, 0]}), m(G.sph(0.12, 8, 6), '#EDE6D8', {pos: [0, 0.72, 0.38]}),
  ...[[-0.1, 0.2], [0.1, 0.2], [-0.1, -0.2], [0.1, -0.2]].map(([x, z]) => m(G.cyl(0.03, 0.03, 0.4, 6), '#D8D0C0', {pos: [x, 0.2, z], px: 1.4})),
  ...[-1, 1].map((s) => m(G.cone(0.025, 0.14, 5), '#8A7A62', {pos: [s * 0.05, 0.86, 0.34], rot: [-0.6, 0, s * 0.3], px: 1.2}))); }

// the known world, roughly: Greece, Asia Minor, the Levant, Egypt, Persia, Bactria, India
export const MAP = {Pella: [0.12, 0.3], Chaeronea: [0.11, 0.4], Granicus: [0.19, 0.33], Gordium: [0.25, 0.38], Issus: [0.32, 0.47], Tyre: [0.32, 0.56], Alexandria: [0.26, 0.68], Siwa: [0.19, 0.72],
  Gaugamela: [0.42, 0.44], Babylon: [0.44, 0.56], Persepolis: [0.56, 0.62], Bactria: [0.72, 0.32], Hydaspes: [0.86, 0.44], Hyphasis: [0.9, 0.42], Gedrosia: [0.72, 0.7]};
function mapTexture() {
  const c = document.createElement('canvas'); c.width = 2048; c.height = 1126; const x = c.getContext('2d');
  x.fillStyle = '#9CB8B8'; x.fillRect(0, 0, c.width, c.height);
  const land = (pts, col = '#E8D6A8') => { x.beginPath(); pts.forEach(([u, v], i) => (i ? x.lineTo(u * c.width, v * c.height) : x.moveTo(u * c.width, v * c.height))); x.closePath(); x.fillStyle = col; x.fill(); x.strokeStyle = '#6A4A2E'; x.lineWidth = 5; x.stroke(); };
  land([[0, 0], [1, 0], [1, 0.52], [0.93, 0.62], [0.86, 0.66], [0.78, 0.72], [0.66, 0.74], [0.6, 0.68], [0.55, 0.7], [0.5, 0.62], [0.47, 0.6], [0.45, 0.66], [0.4, 0.78], [0.36, 0.98], [0.34, 1], [0, 1], [0, 0.7], [0.1, 0.66], [0.2, 0.64], [0.3, 0.62], [0.33, 0.52], [0.3, 0.46], [0.18, 0.44], [0.15, 0.5], [0.08, 0.45], [0.05, 0.38], [0, 0.36]]);
  land([[0.07, 0.44], [0.12, 0.42], [0.14, 0.5], [0.1, 0.55], [0.08, 0.5]]);
  x.fillStyle = '#9CB8B8'; x.beginPath(); x.ellipse(0.2 * c.width, 0.22 * c.height, 0.12 * c.width, 0.07 * c.height, 0, 0, Math.PI * 2); x.fill(); x.stroke();   // Black Sea
  x.beginPath(); x.ellipse(0.55 * c.width, 0.2 * c.height, 0.03 * c.width, 0.09 * c.height, 0, 0, Math.PI * 2); x.fill(); x.stroke();   // Caspian
  x.strokeStyle = '#6A8A9A'; x.lineWidth = 6; [[[0.4, 0.3], [0.43, 0.45], [0.46, 0.6]], [[0.36, 0.32], [0.42, 0.5], [0.46, 0.6]], [[0.27, 0.98], [0.27, 0.7]], [[0.82, 0.3], [0.85, 0.5], [0.82, 0.64]]].forEach((r) => { x.beginPath(); r.forEach(([u, v], i) => (i ? x.lineTo(u * c.width, v * c.height) : x.moveTo(u * c.width, v * c.height))); x.stroke(); });
  for (let i = 0; i < 70; i++) { const u = 0.35 + hash(i) * 0.6, v = 0.1 + hash(i + 5) * 0.5; x.fillStyle = 'rgba(120,90,60,0.35)'; x.beginPath(); x.moveTo(u * c.width, v * c.height); x.lineTo(u * c.width + 22, v * c.height - 30); x.lineTo(u * c.width + 44, v * c.height); x.fill(); }
  x.font = 'italic 54px serif'; x.fillStyle = '#5A3A22'; x.textAlign = 'center';
  [['MACEDONIA', 0.1, 0.27], ['ASIA MINOR', 0.25, 0.4], ['EGYPT', 0.25, 0.8], ['PERSIA', 0.58, 0.55], ['BACTRIA', 0.72, 0.27], ['INDIA', 0.9, 0.5]].forEach(([t, u, v]) => x.fillText(t, u * c.width, v * c.height));
  const tex = new THREE.CanvasTexture(c); tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 4; return tex;
}

const worldCache = new Map();
export function world(name, tod = 'day', o = {}) {
  const k = `${name}|${tod}|${JSON.stringify(o)}`;
  if (worldCache.has(k)) { const v = worldCache.get(k); worldCache.delete(k); worldCache.set(k, v); return v; }
  const sc = (BUILD[name] || BUILD.plain)(tod, o);
  if (o.fx) [].concat(o.fx).forEach((f) => { const p = particles(f, f === 'rain' ? 3000 : 900, f === 'rain' ? [80, 40, 80] : [60, 25, 60]); sc.add(p); sc.userData.fx.push(p); });
  if (o.armies) o.armies.forEach((a) => sc.add(army(a.kind, Object.assign({h: sc.userData.h}, a))));
  worldCache.set(k, sc); if (worldCache.size > 10) worldCache.delete(worldCache.keys().next().value);
  return sc;
}
export const WORLD_NAMES = Object.keys(BUILD);
