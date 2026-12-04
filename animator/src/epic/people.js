// Characters for the epic 3D format: one jointed human rig (costume, face, hair, beard, headgear, props from a
// definition), a horse, an elephant and a chariot, plus the poses and action cycles the shots ask for.
import {THREE, m, G, group, toon, flat, lerp, clamp, ease, hash} from './engine';

const SK = {fair: '#E8B996', olive: '#D49A6E', tan: '#C08257', brown: '#9A6440', dark: '#6E4630'};
const BRONZE = '#C9963E', GOLD = '#E3B04A', IRON = '#8E9294', LEATHER = '#7A5232', LINEN = '#EDE4CF';

// ---------------------------------------------------------------- props
export const PROP = {
  sword: () => group(m(G.box(0.045, 0.62, 0.012), '#D8DDE0', {pos: [0, 0.38, 0], px: 2}), m(G.cone(0.023, 0.08, 4), '#D8DDE0', {pos: [0, 0.73, 0], px: 2}),
    m(G.box(0.14, 0.025, 0.03), GOLD, {pos: [0, 0.07, 0], px: 2}), m(G.cyl(0.016, 0.016, 0.11, 8), LEATHER, {pos: [0, 0, 0], px: 2}), m(G.sph(0.024, 8, 6), GOLD, {pos: [0, -0.06, 0], px: 2})),
  spear: (L = 2.4) => group(m(G.cyl(0.016, 0.016, L, 6), '#8B5A2B', {pos: [0, L / 2 - 0.6, 0], px: 2}), m(G.cone(0.035, 0.24, 6), '#C9CED2', {pos: [0, L - 0.48, 0], px: 2})),
  sarissa: () => PROP.spear(5.6),
  shield: (r = 0.42, field = '#B0302A') => {
    const g = group(m(G.cyl(r, r, 0.05, 28), field, {rot: [Math.PI / 2, 0, 0], px: 2.4}), m(G.tor(r, 0.025, 6, 32), BRONZE, {px: 2}));
    g.add(star(r * 0.55)); return g;
  },
  scroll: () => group(m(G.cyl(0.028, 0.028, 0.26, 10), '#E8DCC0', {rot: [0, 0, Math.PI / 2], px: 2})),
  cup: () => group(m(G.cyl(0.07, 0.02, 0.05, 14), '#B5603E', {px: 2}), m(G.cyl(0.01, 0.01, 0.06, 6), '#B5603E', {pos: [0, -0.05, 0], px: 1.5})),
  torch: () => { const g = group(m(G.cyl(0.02, 0.025, 0.6, 6), LEATHER, {pos: [0, 0.2, 0], px: 2}), m(G.cone(0.05, 0.16, 8), '#FFB040', {pos: [0, 0.56, 0], px: 0, mat: {emissive: new THREE.Color('#FF8020')}})); return g; },
  helmetbowl: () => group(m(G.sph(0.13, 14, 8, 0, Math.PI * 2, 0, Math.PI / 2), BRONZE, {rot: [Math.PI, 0, 0], px: 2})),
};
// the 16-ray star of the Macedonian royal house, flat gold
function star(r) {
  const s = new THREE.Shape(), n = 16;
  for (let i = 0; i <= n * 2; i++) { const a = (i / (n * 2)) * Math.PI * 2, rr = i % 2 ? r * 0.35 : r; i ? s.lineTo(Math.cos(a) * rr, Math.sin(a) * rr) : s.moveTo(rr, 0); }
  const mesh = new THREE.Mesh(new THREE.ShapeGeometry(s), flat(GOLD)); mesh.position.z = 0.03; return mesh;
}

// ---------------------------------------------------------------- the human rig
// def: {skin, build: 1, height: 1, age: 'child'|'teen'|'adult'|'old', female, hair, hairCol, beard, beardCol, costume, col, col2,
//       cloak, cloakCol, head: 'phrygian'|'plumes'|'diadem'|'tiara'|'turban'|'wreath'|'veil', greaves, trousers, props: {r, l}, eyeScar}
export function person(def = {}) {
  const R = {def}, root = new THREE.Group(), skin = SK[def.skin] || def.skin || SK.olive;
  const child = def.age === 'child', teen = def.age === 'teen';
  const S = (def.height || 1) * (child ? 0.62 : teen ? 0.9 : 1), bw = (def.build || 1) * (def.female ? 0.9 : 1);
  const body = new THREE.Group(); body.scale.setScalar(S); root.add(body); R.body = body;
  const col = def.col || '#E8DCC0', col2 = def.col2 || '#B0302A';
  // pelvis + spine
  const pelvis = new THREE.Group(); pelvis.position.y = 0.98; body.add(pelvis); R.pelvis = pelvis;
  const hipsGeo = G.lathe('hips', [[0.001, -0.13], [0.13, -0.11], [0.155, -0.02], [0.13, 0.07], [0.001, 0.08]]);
  pelvis.add(m(hipsGeo, def.trousers || col, {scale: [1.25 * bw, 1, 0.85]}));
  const spine = new THREE.Group(); spine.position.y = 0.04; pelvis.add(spine); R.spine = spine;
  const torsoGeo = G.lathe('torso' + (def.female ? 'f' : ''), def.female
    ? [[0.001, -0.06], [0.12, -0.05], [0.11, 0.1], [0.135, 0.25], [0.145, 0.33], [0.14, 0.42], [0.11, 0.49], [0.05, 0.53]]
    : [[0.001, -0.06], [0.13, -0.05], [0.13, 0.1], [0.15, 0.24], [0.172, 0.35], [0.17, 0.43], [0.12, 0.5], [0.05, 0.54]]);
  const torsoCol = def.costume === 'bare' ? skin : def.costume === 'armor' ? LINEN : col;
  spine.add(m(torsoGeo, torsoCol, {scale: [1.25 * bw, 1, 0.8]}));
  if (def.costume === 'armor') {   // linothorax: shoulder flaps, gold gorgon, belt; pteruges below
    spine.add(m(G.box(0.36 * bw, 0.05, 0.25), def.armorCol || LINEN, {pos: [0, 0.47, 0], px: 2}));
    spine.add(m(G.cyl(0.05, 0.05, 0.012, 14), GOLD, {pos: [0, 0.33, 0.135], rot: [Math.PI / 2, 0, 0], px: 2}));
    spine.add(m(G.box(0.4 * bw, 0.13, 0.28), def.armorCol || LINEN, {pos: [0, 0.27, 0], px: 0}));
    spine.add(m(G.box(0.42 * bw, 0.04, 0.29), col2, {pos: [0, 0.02, 0], px: 2}));
    for (let i = 0; i < 14; i++) { const a = (i / 14) * Math.PI * 2; const st = m(G.box(0.055, 0.17, 0.012), i % 2 ? (def.armorCol || LINEN) : col2, {px: 1.6});
      st.position.set(Math.sin(a) * 0.19 * bw, -0.13, Math.cos(a) * 0.15); st.rotation.y = a; st.rotation.x = 0.12; pelvis.add(st); }
  }
  if (def.costume === 'armor' || def.costume === 'chiton' || def.costume === 'tunic') {
    const L = def.costume === 'armor' ? 0.32 : def.long ? 0.82 : 0.44;
    pelvis.add(m(skirt(L, 0.16 * bw, 0.21 * bw), def.costume === 'armor' ? col2 : col, {pos: [0, 0.02, 0]}));
    if (def.costume !== 'armor') pelvis.add(m(G.tor(0.15 * bw, 0.012, 6, 20), def.belt || LEATHER, {rot: [Math.PI / 2, 0, 0], pos: [0, 0.03, 0], scale: [1.18, 0.85, 1], px: 1.5}));
  }
  if (def.costume === 'robe' || def.costume === 'dress') {   // long robe to the ankles
    pelvis.add(m(skirt(0.9, 0.16 * bw, def.costume === 'robe' ? 0.3 : 0.27), col, {pos: [0, 0.04, 0]}));
    pelvis.add(m(G.tor(0.15 * bw, 0.016, 6, 20), def.belt || col2, {rot: [Math.PI / 2, 0, 0], pos: [0, 0.03, 0], scale: [1.2, 0.85, 1], px: 1.5}));
    if (def.costume === 'robe') { const tr = m(G.box(0.05, 0.86, 0.01), col2, {pos: [0, -0.4, 0.2], px: 1.2}); tr.rotation.x = -0.18; pelvis.add(tr); }
  }
  if (def.himation) {   // diagonal wrap over the left shoulder
    spine.add(m(G.tor(0.17 * bw, 0.045, 8, 28), def.himation, {pos: [0, 0.27, 0], rot: [Math.PI / 2, 0.62, 0], scale: [1.2, 0.85, 1], px: 1.6}));   // sash
    spine.add(m(G.sph(0.075 * bw, 12, 8), def.himation, {pos: [0.13 * bw, 0.46, 0], scale: [1.1, 0.6, 1.2], px: 1.6}));   // fold on the shoulder
  }
  // neck + head
  const neck = new THREE.Group(); neck.position.y = 0.53; spine.add(neck); R.neck = neck;
  neck.add(m(G.cyl(0.045, 0.055, 0.1, 10), skin, {pos: [0, 0.03, 0], px: 2}));
  const head = new THREE.Group(); head.position.y = 0.07; neck.add(head); R.head = head;
  buildHead(R, head, def, skin, child || teen);
  // cloak (chlamys) hangs from the shoulders behind the back
  if (def.cloak) { const c = cloak(def.cloakCol || '#7A2E5E', def.female || def.long ? 1.05 : 0.88); c.position.set(0, 0.5, -0.12); spine.add(c); R.cloak = c; }
  // arms
  for (const [sd, s] of [['L', -1], ['R', 1]]) {
    const sh = new THREE.Group(); sh.position.set(s * 0.205 * bw, 0.455, 0); spine.add(sh); R['sh' + sd] = sh;
    const sleeveCol = def.costume === 'bare' ? skin : def.costume === 'robe' ? col : def.costume === 'dress' ? col : skin;
    sh.add(m(G.sph(0.06 * bw, 12, 10), def.costume === 'armor' ? (def.armorCol || LINEN) : def.costume === 'bare' ? skin : col, {scale: [1, 0.9, 1]}));
    sh.add(m(G.cap(0.05 * bw, 0.2), sleeveCol === col && def.costume !== 'robe' && def.costume !== 'dress' ? skin : sleeveCol, {pos: [0, -0.15, 0]}));
    const el = new THREE.Group(); el.position.y = -0.29; sh.add(el); R['el' + sd] = el;
    el.add(m(def.costume === 'robe' ? G.cyl(0.06, 0.085, 0.24, 12) : G.cap(0.042 * bw, 0.19), def.costume === 'robe' ? col : skin, {pos: [0, -0.13, 0]}));
    if (def.costume === 'armor' && !child) el.add(m(G.cyl(0.048, 0.044, 0.1, 10), LEATHER, {pos: [0, -0.2, 0], px: 1.6}));
    const hd = new THREE.Group(); hd.position.y = -0.27; el.add(hd); R['hd' + sd] = hd;
    hd.add(m(G.sph(0.045, 10, 8), skin, {pos: [0, -0.045, 0.005], scale: [0.95, 1.25, 0.6], px: 1.8}));
    hd.add(m(G.cap(0.014, 0.04, 6), skin, {pos: [-s * 0.035, -0.03, 0.025], rot: [0.4, 0, s * 0.6], px: 1.4}));
  }
  // legs
  for (const [sd, s] of [['L', -1], ['R', 1]]) {
    const hp = new THREE.Group(); hp.position.set(s * 0.095 * bw, -0.04, 0); pelvis.add(hp); R['hp' + sd] = hp;
    const legCol = def.trousers || skin;
    hp.add(m(G.cap(0.07 * bw, 0.3), legCol, {pos: [0, -0.21, 0]}));
    const kn = new THREE.Group(); kn.position.y = -0.44; hp.add(kn); R['kn' + sd] = kn;
    kn.add(m(G.cap(0.05 * bw, 0.31), legCol, {pos: [0, -0.2, 0]}));
    if (def.greaves) kn.add(m(G.cyl(0.062, 0.05, 0.3, 12), BRONZE, {pos: [0, -0.19, 0.008], px: 2}));
    const ft = new THREE.Group(); ft.position.y = -0.42; kn.add(ft); R['ft' + sd] = ft;
    ft.add(m(G.box(0.085, 0.05, 0.2), def.boots || LEATHER, {pos: [0, -0.02, 0.05], px: 2}));
    if (!def.boots && !def.trousers) ft.add(m(G.box(0.075, 0.02, 0.15), skin, {pos: [0, 0.015, 0.06], px: 1.2}));
  }
  // held props
  if (def.props) for (const [k, side] of [['r', 'R'], ['l', 'L']]) {
    const p = def.props[k]; if (!p) continue;
    const obj = typeof p === 'string' ? PROP[p]() : PROP[p.kind](...(p.args || []));
    if ((typeof p === 'string' ? p : p.kind) === 'shield') { obj.position.set(side === 'L' ? -0.06 : 0.06, -0.12, 0.06); obj.rotation.y = side === 'L' ? -0.25 : 0.25; }
    else { obj.rotation.x = Math.PI / 2; obj.position.set(0, -0.07, 0.02); }
    R['hd' + side].add(obj); R['prop' + side] = obj;
  }
  root.userData.rig = R; R.root = root;
  return R;
}

// a skirt with soft folds (lathe), from the waist down L metres
function skirt(L, r0, r1) {
  const key = `sk${L},${r0},${r1}`;
  const g = G.lathe(key, [[0.001, -L - 0.015], [r1 * 0.96, -L - 0.015], [r1, -L], [lerp(r0, r1, 0.6), -L * 0.6], [r0 * 1.02, -0.1], [r0, 0.02], [0.001, 0.02]], 28);
  if (!g.userData.folded) {
    const p = g.attributes.position;
    for (let i = 0; i < p.count; i++) { const x = p.getX(i), z = p.getZ(i), y = p.getY(i), a = Math.atan2(z, x), k = 1 + 0.06 * Math.sin(a * 9) * clamp(-y / L); p.setX(i, x * k * 1.1); p.setZ(i, z * k * 0.88); }
    g.computeVertexNormals(); g.userData.folded = true;
  }
  return g;
}
function cloak(color, L) {
  const g = new THREE.PlaneGeometry(0.5, L, 6, 10), p = g.attributes.position;
  for (let i = 0; i < p.count; i++) { const x = p.getX(i), y = p.getY(i), u = (y + L / 2) / L; p.setZ(i, -Math.cos(x * 4.2) * 0.07 - (1 - u) * 0.08); p.setX(i, x * (1 + (1 - u) * 0.5)); p.setY(i, y - L / 2); }
  g.computeVertexNormals();
  const c = new THREE.Group(); c.add(m(g, toon(color, {side: THREE.DoubleSide}), {px: 2})); return c;
}

function buildHead(R, head, def, skin, young) {
  const hc = def.hairCol || '#3A2618', bc = def.beardCol || hc;
  const skull = m(G.sph(0.105, 32, 24), skin, {pos: [0, 0.12, 0], scale: [0.9, 1.04, 1.0]}); head.add(skull);
  head.add(m(G.sph(0.085, 28, 20), skin, {pos: [0, 0.065, 0.014], scale: [0.92, 0.9, 0.95], px: 0}));
  head.add(m(G.box(0.018, 0.045, 0.028), skin, {pos: [0, 0.098, 0.1], rot: [-0.25, 0, 0], px: 1.1}));                 // nose
  [-1, 1].forEach((s) => head.add(m(G.sph(0.022, 8, 6), skin, {pos: [s * 0.094, 0.11, 0], scale: [0.45, 1, 0.7], px: 1.5})));  // ears
  // eyes: white, iris, upper lid line; Philip's right eye is a closed scarred slit
  R.eyes = [];
  [-1, 1].forEach((s) => {
    const scar = def.eyeScar && s === 1;
    const e = new THREE.Group(); e.position.set(s * 0.038, 0.127, 0.089); head.add(e);
    if (scar) { e.add(new THREE.Mesh(G.box(0.03, 0.005, 0.005), flat('#3a2418'))); e.add(m(G.box(0.006, 0.07, 0.006), '#9A5040', {rot: [0, 0, 0.3], px: 0})); return; }
    e.add(new THREE.Mesh(G.sph(0.019, 12, 8), flat('#F4EEE4'))); e.children[0].scale.set(1.25, 0.78, 0.4);
    const iris = new THREE.Mesh(G.sph(0.0115, 10, 8), flat(def.eyeCol || '#3A2A1C')); iris.position.z = 0.0065; iris.scale.set(1, 1, 0.4); e.add(iris);
    e.add(new THREE.Mesh(G.box(0.05, 0.006, 0.008), flat('#2a1a10'))); e.children[2].position.set(0, 0.014, 0.004);
    R.eyes.push(e);
  });
  [-1, 1].forEach((s) => { const b = new THREE.Mesh(G.box(0.044, 0.012, 0.012), flat(hc === '#E8E4DC' ? '#9A948C' : '#2a1a10')); b.position.set(s * 0.038, 0.152, 0.092); b.rotation.z = -s * 0.08; head.add(b); (R.brows ||= []).push(b); });
  const mouth = new THREE.Mesh(G.box(0.04, 0.007, 0.01), flat('#5A2A20')); mouth.position.set(0, 0.062, 0.094); head.add(mouth); R.mouth = mouth;
  if (def.female) { const lip = new THREE.Mesh(G.box(0.03, 0.006, 0.006), flat('#A04A40')); lip.position.set(0, 0.06, 0.096); head.add(lip); }
  // hair
  const hair = new THREE.Group(); head.add(hair);
  const H = def.hair || 'short';
  if (H !== 'bald' && def.head !== 'phrygian' && def.head !== 'plumes' && def.head !== 'tiara' && def.head !== 'turban') {
    hair.add(m(G.sph(0.114, 20, 12, 0, Math.PI * 2, 0, Math.PI * 0.4), hc, {pos: [0, 0.135, -0.014], scale: [0.95, 1.05, 1.05], rot: [-0.32, 0, 0]}));
    hair.add(m(G.sph(0.11, 16, 10, 0, Math.PI * 2, Math.PI * 0.3, Math.PI * 0.4), hc, {pos: [0, 0.13, -0.022], scale: [0.95, 1.02, 1.0], rot: [-1.1, 0, 0], px: 1.6}));
    if (H === 'curly' || H === 'lion') for (let i = 0; i < 22; i++) {
      const a = (i / 22) * Math.PI * 2, up = hash(i) * 0.6;
      if (Math.sin(a) > 0.55 && up < 0.35) continue;   // keep the face clear
      hair.add(m(G.sph(0.028 + hash(i + 3) * 0.012, 8, 6), hc, {pos: [Math.cos(a) * 0.1, 0.17 + up * 0.08 - (Math.sin(a) < -0.2 ? 0.05 : 0), Math.sin(a) * 0.1 - 0.012], px: 1.6}));
    }
    if (H === 'lion') {   // the swept-up quiff over the brow, curls to the jaw
      hair.add(m(G.sph(0.05, 10, 8), hc, {pos: [0, 0.235, 0.06], scale: [1.5, 0.75, 0.9], rot: [-0.4, 0, 0], px: 2}));
      [-1, 1].forEach((s) => hair.add(m(G.cap(0.035, 0.08, 8), hc, {pos: [s * 0.095, 0.085, -0.02], px: 2})));
    }
    if (H === 'long' || H === 'bun') hair.add(m(G.cap(0.075, H === 'long' ? 0.22 : 0.02, 10), hc, {pos: [0, H === 'long' ? 0.0 : 0.15, -0.075], scale: [1.25, 1, 0.6]}));
    if (H === 'bun') hair.add(m(G.sph(0.045, 10, 8), hc, {pos: [0, 0.2, -0.1]}));
    if (H === 'balding') { hair.clear(); [-1, 1].forEach((s) => hair.add(m(G.sph(0.05, 10, 8), hc, {pos: [s * 0.075, 0.1, -0.04], scale: [0.6, 1, 1.2], px: 1.6}))); hair.add(m(G.sph(0.06, 10, 8), hc, {pos: [0, 0.1, -0.08], scale: [1.4, 0.9, 0.6], px: 1.6})); }
  }
  // beard
  const B = def.beard;
  if (B && !young) {
    const L = B === 'long' ? 0.12 : B === 'persian' ? 0.14 : 0.035;
    head.add(m(G.sph(0.088, 16, 10, 0, Math.PI * 2, Math.PI * 0.45, Math.PI * 0.55), bc, {pos: [0, 0.09, 0.006], scale: [0.95, 1, 1.0]}));
    if (L > 0.05) head.add(m(B === 'persian' ? G.box(0.1, L, 0.06) : G.cone(0.06, L, 10), bc, {pos: [0, 0.0 - L / 2 + 0.02, 0.055], rot: [B === 'persian' ? 0.1 : Math.PI + 0.25, 0, 0]}));
    head.add(m(G.box(0.06, 0.012, 0.02), bc, {pos: [0, 0.078, 0.095], px: 1.2}));   // moustache
  }
  // headgear
  const HG = def.head;
  if (HG === 'phrygian' || HG === 'plumes') {
    head.add(m(G.sph(0.12, 18, 12, 0, Math.PI * 2, 0, Math.PI * 0.55), BRONZE, {pos: [0, 0.125, -0.005], scale: [0.95, 1.05, 1.06]}));
    head.add(m(G.cone(0.07, 0.12, 12), BRONZE, {pos: [0, 0.25, 0.04], rot: [0.9, 0, 0]}));     // forward-leaning peak
    [-1, 1].forEach((s) => head.add(m(G.box(0.012, 0.09, 0.07), BRONZE, {pos: [s * 0.098, 0.07, 0.04], rot: [0, 0, s * 0.12], px: 1.8})));
    head.add(m(G.box(0.2, 0.018, 0.04), BRONZE, {pos: [0, 0.16, 0.085], px: 1.6}));
    if (HG === 'plumes') [-1, 1].forEach((s) => head.add(m(G.box(0.02, 0.24, 0.06), '#F4F0E8', {pos: [s * 0.11, 0.28, -0.01], rot: [-0.15, 0, s * 0.18], px: 1.6})));
    if (def.crest) head.add(m(G.box(0.03, 0.08, 0.22), def.crest, {pos: [0, 0.27, -0.02], px: 1.8}));
  }
  if (HG === 'diadem' || HG === 'wreath') head.add(m(G.tor(0.104, 0.008, 6, 28), HG === 'wreath' ? GOLD : '#F4F0E8', {pos: [0, 0.16, -0.005], rot: [Math.PI / 2 - 0.12, 0, 0], scale: [0.92, 1.02, 1], px: 1.2}));
  if (HG === 'tiara') { head.add(m(G.cyl(0.1, 0.095, 0.17, 18), def.col2 || '#E8C060', {pos: [0, 0.24, -0.005]})); head.add(m(G.tor(0.1, 0.012, 6, 24), GOLD, {pos: [0, 0.165, 0], rot: [Math.PI / 2, 0, 0], px: 1.2})); }
  if (HG === 'turban') { for (let i = 0; i < 3; i++) head.add(m(G.tor(0.098 - i * 0.012, 0.03, 8, 24), def.col2 || '#E8D8B0', {pos: [0, 0.17 + i * 0.035, -0.005], rot: [Math.PI / 2 - 0.1, 0, 0], px: 1.6})); head.add(m(G.sph(0.03, 8, 6), GOLD, {pos: [0, 0.2, 0.1], px: 1.2})); }
  if (HG === 'veil') head.add(m(G.sph(0.125, 16, 12, 0, Math.PI * 2, 0, Math.PI * 0.62), def.col2 || '#E8DCC8', {pos: [0, 0.12, -0.02], scale: [1, 1.05, 1.1]}));
  if (def.age === 'old' && !B) head.add(m(G.box(0.05, 0.004, 0.004), '#7A5040', {pos: [0, 0.165, 0.098], px: 0}));
}

// ---------------------------------------------------------------- poses
// pose keys (radians): x z ry y | lean twist bend | hx hy hz | l/r: sx sy sz ex | l/r: hx hz kx fx | jaw
const D = {lsz: 0.08, rsz: 0.08, lex: -0.12, rex: -0.12, lhz: 0.02, rhz: 0.02};
export const POSES = {
  stand: {},
  idle: {},
  hips: {lsz: 0.7, lex: -1.5, lsy: 0.4, rsz: 0.7, rex: -1.5, rsy: -0.4},
  cross: {lsx: -0.5, lsz: 0.15, lex: -1.9, lsy: -0.6, rsx: -0.45, rsz: 0.15, rex: -1.9, rsy: 0.6},
  point: {rsx: -1.45, rsz: 0.1, rex: -0.05, hy: -0.1},
  raise: {rsx: -2.7, rsz: 0.2, rex: -0.1, lsx: -0.2, hx: -0.15},
  cheer: {rsx: -2.8, rsz: 0.3, rex: -0.2, lsx: -2.8, lsz: 0.3, lex: -0.2, hx: -0.2},
  shout: {rsx: -2.2, rsz: 0.4, rex: -0.4, lean: 0.08, hx: -0.15, jaw: 1},
  guard: {lsx: -0.9, lsz: 0.3, lex: -1.4, rsx: -0.6, rsz: 0.2, rex: -1.3, lhx: -0.25, rhx: 0.2, lkx: 0.25, rkx: 0.3, y: -0.03, lean: 0.12},
  shieldup: {lsx: -1.3, lsz: 0.2, lex: -1.2, rsx: -0.4, rex: -1.0, lean: 0.1, lhx: -0.2, rhx: 0.2, rkx: 0.3, lkx: 0.2, y: -0.04},
  kneel: {lhx: -1.5, lkx: 1.5, rhx: 0.2, rkx: 2.2, rfx: 0.6, y: -0.45, lean: 0.15},
  sit: {lhx: -1.55, rhx: -1.55, lkx: 1.5, rkx: 1.5, y: -0.47, lex: -0.9, rex: -0.9, lsx: -0.3, rsx: -0.3},
  recline: {lhx: -1.2, rhx: -1.4, lkx: 1.2, rkx: 1.6, y: -0.6, lean: -0.35, lsx: -0.6, lex: -1.6, rsx: -0.4, rex: -1.2},
  lie: {lie: 1, lsz: 0.15, rsz: 0.15},
  mourn: {lsx: -1.6, lex: -2.2, lsz: 0.2, rsx: -1.6, rex: -2.2, rsz: 0.2, hx: 0.6, lean: 0.35, bend: 0.2},
  slump: {hx: 0.5, lean: 0.2, lsz: 0.05, rsz: 0.05, lex: -0.3, rex: -0.3},
  bow: {lean: 0.9, hx: 0.3, lsx: -0.6, rsx: -0.6, lex: -0.8, rex: -0.8},
  prostrate: {lhx: -1.5, lkx: 2.4, rhx: -1.5, rkx: 2.4, y: -0.62, lean: 1.3, lsx: -2.6, rsx: -2.6},
  drink: {rsx: -1.2, rsz: 0.3, rex: -2.1, rsy: 0.6, hx: -0.25},
  hold: {lsx: -0.9, lex: -1.0, rsx: -0.9, rex: -1.0, lsz: 0.1, rsz: 0.1},
  throw: {rsx: -2.6, rsz: 0.1, rex: -0.5, lsx: -1.2, lean: -0.15, twist: 0.4, lhx: -0.35, rhx: 0.35, rkx: 0.2},
  thrust: {rsx: -1.4, rex: -0.1, lsx: -1.0, lex: -1.2, lean: 0.25, twist: -0.3, lhx: -0.45, rhx: 0.35, lkx: 0.35, y: -0.05},
  swing: {rsx: -2.4, rsz: 0.6, rex: -0.9, lsx: -1.0, lex: -1.2, twist: 0.5, lhx: -0.3, rhx: 0.3, y: -0.03},
  ride: {lhx: -1.0, rhx: -1.0, lhz: 0.55, rhz: 0.55, lkx: 1.3, rkx: 1.3, lex: -1.0, rex: -1.0, lsx: -0.5, rsx: -0.5, y: 0},
  rideraise: {lhx: -1.0, rhx: -1.0, lhz: 0.55, rhz: 0.55, lkx: 1.3, rkx: 1.3, rsx: -2.6, rsz: 0.2, rex: -0.2, lsx: -0.6, lex: -1.0},
  ridepoint: {lhx: -1.0, rhx: -1.0, lhz: 0.55, rhz: 0.55, lkx: 1.3, rkx: 1.3, rsx: -1.5, rex: -0.05, lsx: -0.6, lex: -1.0, lean: 0.15},
  fallen: {lie: 1, lsz: 0.8, rsz: 1.1, lhx: -0.3, rkx: 0.6},
  march: {rsx: -0.15, rex: -1.7, rsz: 0.1, lsx: -0.6, lex: -1.2},
};
// action cycles: (t seconds) -> pose
const walkC = (t, f = 1.6, a = 1) => { const ph = t * Math.PI * 2 * f * 0.5, s = Math.sin(ph), c = Math.cos(ph);
  return {lhx: 0.42 * s * a, rhx: -0.42 * s * a, lkx: (Math.max(0, -c) * 0.85 + 0.08) * a, rkx: (Math.max(0, c) * 0.85 + 0.08) * a, lsx: -0.35 * s * a, rsx: 0.35 * s * a, lex: -0.3, rex: -0.3, y: -Math.abs(c) * 0.025 * a, twist: 0.06 * s }; };
const runC = (t) => { const p = walkC(t, 2.6, 1.6); p.lean = 0.22; p.lex = -1.4; p.rex = -1.4; p.y = p.y * 2; return p; };
const talkC = (t) => ({rsx: -0.55 + Math.sin(t * 2.3) * 0.25, rsz: 0.2, rex: -1.1 + Math.sin(t * 3.1) * 0.25, rsy: -0.3, hy: Math.sin(t * 0.9) * 0.12, hx: Math.sin(t * 1.7) * 0.05});
const swingC = (t, f = 1.4) => { const u = (t * f) % 1, k = u < 0.35 ? ease(u / 0.35) : 1 - ease((u - 0.35) / 0.65);
  return blend(POSES.guard, POSES.swing, 1 - k, {rsx: lerp(-2.4, -0.5, k), twist: lerp(0.5, -0.45, k), lean: lerp(0.0, 0.3, k)}); };
const thrustC = (t, f = 1.2) => { const u = (t * f) % 1, k = u < 0.3 ? ease(u / 0.3) : 1 - ease((u - 0.3) / 0.7); return blend(POSES.guard, POSES.thrust, k); };
export const ACTIONS = {
  walk: (t) => walkC(t), run: runC, march: (t) => Object.assign(walkC(t, 1.7, 0.8), POSES.march),
  talk: talkC, swing: swingC, thrust: thrustC,
  breathe: (t) => ({y: Math.sin(t * 1.6) * 0.004, hx: Math.sin(t * 0.7) * 0.03}),
  cheer: (t) => Object.assign({}, POSES.cheer, {lsx: -2.8 + Math.sin(t * 6) * 0.25, rsx: -2.8 + Math.cos(t * 6) * 0.25, y: Math.abs(Math.sin(t * 6)) * 0.04}),
  shout: (t) => Object.assign({}, POSES.shout, {rsx: -2.2 + Math.sin(t * 4) * 0.2, jaw: 1}),
  mourn: (t) => Object.assign({}, POSES.mourn, {lean: 0.35 + Math.sin(t * 2.2) * 0.04}),
  fall: (t) => (t < 0.6 ? blend(POSES.stand, {lean: -0.6, hx: -0.4, lsz: 0.6, rsz: 0.6, y: -0.2}, ease(t / 0.6)) : Object.assign({}, POSES.fallen, {fallT: clamp((t - 0.6) / 0.4)})),
  throw: (t) => (t < 0.5 ? blend(POSES.stand, POSES.throw, ease(t / 0.5)) : blend(POSES.throw, {rsx: -0.6, rex: -0.1, lean: 0.35, twist: -0.4, lhx: -0.4, rhx: 0.4, lkx: 0.3}, ease((t - 0.5) / 0.25))),
};
export function blend(a, b, u, extra) {
  const o = {}; new Set([...Object.keys(a), ...Object.keys(b)]).forEach((k) => { o[k] = lerp(a[k] ?? D[k] ?? 0, b[k] ?? D[k] ?? 0, u); });
  return extra ? Object.assign(o, extra) : o;
}
export function poseRig(R, P, t = 0) {
  const g = (k) => P[k] ?? D[k] ?? 0;
  R.root.position.set(P.x || 0, (P.y0 || 0), P.z || 0); R.root.rotation.set(0, P.ry || 0, 0);
  R.pelvis.position.y = 0.98 + g('y'); R.pelvis.rotation.set(g('lean') * 0.35, g('twist') * 0.4, 0); R.spine.rotation.set(g('lean') * 0.65 + g('bend'), g('twist') * 0.6, 0);
  if (P.lie) { R.pelvis.rotation.x = -Math.PI / 2 * (P.fallT ?? 1); R.pelvis.position.y = lerp(0.98, 0.16, P.fallT ?? 1); }
  R.head.rotation.set(g('hx'), g('hy'), g('hz'));
  R.shL.rotation.set(g('lsx'), g('lsy'), -g('lsz')); R.shR.rotation.set(g('rsx'), g('rsy'), g('rsz'));
  R.elL.rotation.set(g('lex'), 0, 0); R.elR.rotation.set(g('rex'), 0, 0);
  R.hpL.rotation.set(g('lhx'), 0, -g('lhz')); R.hpR.rotation.set(g('rhx'), 0, g('rhz'));
  R.knL.rotation.x = g('lkx'); R.knR.rotation.x = g('rkx'); R.ftL.rotation.x = g('lfx') - g('lkx') * 0.2; R.ftR.rotation.x = g('rfx') - g('rkx') * 0.2;
  // face: talking jaw, blinks, brow lift
  const open = P.talk ? Math.max(0, Math.sin(t * 17) * 0.5 + Math.sin(t * 7.3) * 0.5) : 0;
  R.mouth.scale.y = 1 + (g('jaw') * 4 + open * 3.2);
  const blink = ((t * 30 + (R.seed || 0)) % 110) < 3;
  R.eyes.forEach((e) => { e.scale.y = blink ? 0.12 : 1; });
  if (R.brows) R.brows.forEach((b, i) => { b.position.y = 0.148 + (P.brow || 0) * 0.008; b.rotation.z = (i ? 1 : -1) * (0.08 + (P.frown || 0) * 0.25); });
  if (R.cloak) R.cloak.rotation.x = 0.06 + Math.sin(t * 1.8 + (R.seed || 0)) * 0.04 + (P.cloakWind || 0);
}

// ---------------------------------------------------------------- horse (Bucephalus is black with a white star)
export function horse(def = {}) {
  const R = {def}, root = new THREE.Group(), c = def.col || '#2A2420', c2 = def.mane || '#141210';
  const body = new THREE.Group(); body.position.y = 1.42; root.add(body); R.body = body;
  body.add(m(G.cap(0.29, 0.9, 14), c, {rot: [Math.PI / 2, 0, 0], scale: [0.95, 1, 1.05]}));
  body.add(m(G.sph(0.4, 14, 12), c, {pos: [0, 0.04, 0.5], scale: [0.95, 1.05, 0.9]}));     // chest
  body.add(m(G.sph(0.41, 14, 12), c, {pos: [0, 0.06, -0.55], scale: [1.0, 1.0, 0.9]}));    // rump
  if (def.cloth) body.add(m(G.box(0.8, 0.04, 0.7), def.cloth, {pos: [0, 0.37, 0.05], scale: [1, 1, 1], px: 2}));
  if (def.cloth) [-1, 1].forEach((s) => body.add(m(G.box(0.02, 0.36, 0.66), def.cloth, {pos: [s * 0.39, 0.2, 0.05], px: 2})));
  const neck = new THREE.Group(); neck.position.set(0, 0.25, 0.72); body.add(neck); R.neck = neck;
  neck.add(m(G.cap(0.2, 0.5, 12), c, {pos: [0, 0.3, 0.12], rot: [0.55, 0, 0], scale: [0.8, 1, 1.1]}));
  for (let i = 0; i < 7; i++) neck.add(m(G.box(0.05, 0.14, 0.1), c2, {pos: [0, 0.2 + i * 0.075, -0.07 + i * 0.045], rot: [0.55, 0, 0], px: 1.6}));
  const head = new THREE.Group(); head.position.set(0, 0.66, 0.36); neck.add(head); R.head = head;
  head.add(m(G.cap(0.13, 0.36, 12), c, {pos: [0, -0.12, 0.17], rot: [2.05, 0, 0], scale: [0.85, 1, 1.0]}));
  head.add(m(G.sph(0.105, 12, 10), c, {pos: [0, -0.27, 0.33], scale: [0.9, 0.85, 1.1]}));
  head.add(m(G.sph(0.14, 12, 10), c, {pos: [0, 0.0, 0.0], scale: [0.85, 0.95, 1.0], px: 0}));
  [-1, 1].forEach((s) => { head.add(m(G.cone(0.035, 0.12, 6), c, {pos: [s * 0.06, 0.12, 0.0], rot: [-0.2, 0, s * 0.2], px: 1.6}));
    const e = new THREE.Mesh(G.sph(0.025, 8, 6), flat('#0c0806')); e.position.set(s * 0.105, -0.02, 0.1); head.add(e); });
  if (def.star) head.add(m(G.cyl(0.05, 0.05, 0.01, 10), '#F4F0E8', {pos: [0, -0.02, 0.135], rot: [1.0, 0, 0], px: 0}));
  if (def.bridle) head.add(m(G.tor(0.1, 0.012, 6, 16), LEATHER, {pos: [0, -0.2, 0.26], rot: [0.5, Math.PI / 2, 0], px: 1}));
  const tail = new THREE.Group(); tail.position.set(0, 0.22, -0.9); body.add(tail); R.tail = tail;
  tail.add(m(G.cap(0.06, 0.55, 8), c2, {pos: [0, -0.3, -0.06], rot: [0.25, 0, 0]}));
  R.legs = [];
  for (const [x, z, front] of [[-0.2, 0.5, 1], [0.2, 0.5, 1], [-0.21, -0.55, 0], [0.21, -0.55, 0]]) {
    const up = new THREE.Group(); up.position.set(x, -0.15, z); body.add(up);
    up.add(m(G.cap(front ? 0.1 : 0.13, 0.4, 10), c, {pos: [0, -0.26, 0]}));
    const lo = new THREE.Group(); lo.position.y = -0.58; up.add(lo);
    lo.add(m(G.cap(0.05, 0.44, 8), c, {pos: [0, -0.26, 0]}));
    lo.add(m(G.cyl(0.065, 0.08, 0.09, 10), '#1A1410', {pos: [0, -0.56, 0.01], px: 1.8}));
    if (def.socks) lo.add(m(G.cyl(0.058, 0.058, 0.12, 10), '#F4F0E8', {pos: [0, -0.46, 0], px: 1.2}));
    R.legs.push({up, lo, front});
  }
  R.saddle = new THREE.Group(); R.saddle.position.set(0, 0.4, 0.05); body.add(R.saddle);
  R.root = root; root.userData.rig = R; return R;
}
// gait: 'stand' | 'walk' | 'gallop' | 'rear'
export function poseHorse(R, P, t) {
  R.root.position.set(P.x || 0, 0, P.z || 0); R.root.rotation.set(0, P.ry || 0, 0);
  const gait = P.gait || 'stand';
  const f = gait === 'gallop' ? 2.2 : gait === 'walk' ? 0.9 : 0, ph = t * Math.PI * 2 * f;
  const offs = gait === 'gallop' ? [0, 0.25, 0.55, 0.75] : [0, 0.5, 0.25, 0.75];
  R.legs.forEach((L, i) => {
    if (!f) { L.up.rotation.x = 0; L.lo.rotation.x = 0; return; }
    const s = Math.sin(ph + offs[i] * Math.PI * 2), a = gait === 'gallop' ? 0.75 : 0.35;
    L.up.rotation.x = s * a; L.lo.rotation.x = L.front ? Math.max(0, -Math.cos(ph + offs[i] * Math.PI * 2)) * 1.2 * a * 1.4 : -Math.max(0, Math.cos(ph + offs[i] * Math.PI * 2)) * 1.0 * a;
  });
  let pitch = gait === 'gallop' ? Math.sin(ph) * 0.06 : 0, lift = gait === 'gallop' ? Math.abs(Math.sin(ph)) * 0.1 : gait === 'walk' ? Math.abs(Math.sin(ph)) * 0.02 : Math.sin(t * 1.5) * 0.008;
  if (gait === 'rear') {
    const u = clamp(P.rearU ?? (0.5 - Math.cos(t * 2.4) * 0.5));
    pitch = -0.75 * u; lift = 0.45 * u;
    R.legs.forEach((L) => { if (L.front) { L.up.rotation.x = -0.9 * u + Math.sin(t * 9) * 0.25 * u; L.lo.rotation.x = 1.4 * u; } else { L.up.rotation.x = 0.6 * u; L.lo.rotation.x = -0.4 * u; } });
  }
  R.body.position.y = 1.42 + lift; R.body.rotation.x = pitch;
  R.neck.rotation.x = (P.headDown || 0) + (gait === 'gallop' ? Math.sin(ph + 1) * 0.08 : Math.sin(t * 0.8) * 0.04) + (gait === 'rear' ? -0.3 : 0);
  R.head.rotation.y = P.headTurn || 0;
  R.tail.rotation.x = 0.3 + (gait === 'gallop' ? 0.6 : Math.sin(t * 2) * 0.1);
}

// ---------------------------------------------------------------- war elephant
export function elephant(def = {}) {
  const R = {def}, root = new THREE.Group(), c = def.col || '#8A847C';
  const body = new THREE.Group(); body.position.y = 2.15; root.add(body); R.body = body;
  body.add(m(G.sph(1.0, 18, 14), c, {scale: [0.95, 0.95, 1.35]}));
  const head = new THREE.Group(); head.position.set(0, 0.35, 1.25); body.add(head); R.head = head;
  head.add(m(G.sph(0.6, 16, 12), c, {scale: [0.95, 1, 0.9]}));
  [-1, 1].forEach((s) => { head.add(m(G.sph(0.55, 12, 10), c, {pos: [s * 0.6, 0.0, -0.2], scale: [0.18, 1.0, 0.9]}));
    head.add(m(G.cone(0.06, 0.7, 8), '#F2EAD8', {pos: [s * 0.25, -0.55, 0.45], rot: [-2.2, 0, 0], px: 1.8}));
    const e = new THREE.Mesh(G.sph(0.04, 8, 6), flat('#140c08')); e.position.set(s * 0.38, 0.12, 0.42); head.add(e); });
  R.trunk = [];
  let parent = head; for (let i = 0; i < 7; i++) { const s = new THREE.Group(); s.position.set(0, i ? -0.24 : -0.25, i ? 0.02 : 0.48); parent.add(s);
    s.add(m(G.cyl(0.17 - i * 0.017, 0.15 - i * 0.017, 0.26, 10), c, {pos: [0, -0.12, 0], px: 1.8})); R.trunk.push(s); parent = s; }
  R.legs = [];
  for (const [x, z] of [[-0.55, 0.75], [0.55, 0.75], [-0.55, -0.85], [0.55, -0.85]]) {
    const L = new THREE.Group(); L.position.set(x, -0.55, z); body.add(L); L.add(m(G.cyl(0.32, 0.3, 1.65, 12), c, {pos: [0, -0.75, 0]})); R.legs.push(L);
  }
  if (def.tower) { body.add(m(G.box(1.2, 0.08, 1.4), def.cloth || '#A8322A', {pos: [0, 0.95, -0.1], px: 2})); body.add(m(G.box(1.0, 0.5, 1.1), LEATHER, {pos: [0, 1.25, -0.1], px: 2})); }
  R.root = root; root.userData.rig = R; return R;
}
export function poseElephant(R, P, t) {
  R.root.position.set(P.x || 0, 0, P.z || 0); R.root.rotation.set(0, P.ry || 0, 0);
  const walk = P.gait === 'walk' || P.gait === 'charge', f = P.gait === 'charge' ? 1.1 : 0.6;
  R.legs.forEach((L, i) => { L.rotation.x = walk ? Math.sin(t * Math.PI * 2 * f + [0, Math.PI, Math.PI / 2, Math.PI * 1.5][i]) * 0.3 : 0; });
  R.body.position.y = 2.15 + (walk ? Math.abs(Math.sin(t * Math.PI * 2 * f)) * 0.06 : 0);
  const up = P.trumpet ? -0.35 : 0.12;
  R.trunk.forEach((s, i) => { s.rotation.x = up + Math.sin(t * 1.6 + i * 0.6) * 0.08 * (i + 1) * (P.trumpet ? 0.3 : 1); });
  R.head.rotation.x = P.trumpet ? -0.3 : Math.sin(t * 0.8) * 0.05;
}

// ---------------------------------------------------------------- scythed chariot (two horses)
export function chariot(def = {}) {
  const R = {def}, root = new THREE.Group();
  const car = group(m(G.box(1.1, 0.12, 0.9), '#7A5232', {pos: [0, 0.8, 0]}), m(G.box(1.1, 0.55, 0.06), def.col || '#A8322A', {pos: [0, 1.1, 0.42]}),
    m(G.box(0.06, 0.45, 0.85), def.col || '#A8322A', {pos: [-0.55, 1.05, 0]}), m(G.box(0.06, 0.45, 0.85), def.col || '#A8322A', {pos: [0.55, 1.05, 0]}));
  root.add(car); R.wheels = [];
  [-1, 1].forEach((s) => { const w = new THREE.Group(); w.position.set(s * 0.7, 0.55, 0); root.add(w);
    w.add(m(G.tor(0.5, 0.04, 6, 24), '#5A3A22', {rot: [0, Math.PI / 2, 0], px: 2}));
    for (let i = 0; i < 6; i++) w.add(m(G.box(0.03, 0.95, 0.03), '#5A3A22', {rot: [(i / 6) * Math.PI, 0, 0], px: 1.2}));
    w.add(m(G.box(0.9, 0.04, 0.08), '#C9CED2', {pos: [s * 0.45, 0, 0], px: 1.6}));   // scythe
    R.wheels.push(w); });
  root.add(m(G.cyl(0.04, 0.04, 2.6, 6), '#5A3A22', {pos: [0, 0.9, 1.6], rot: [Math.PI / 2, 0, 0], px: 1.6}));
  R.horses = [-0.45, 0.45].map((x) => { const h = horse({col: def.horseCol || '#8A5A32', mane: '#3A2418', bridle: true}); h.root.position.set(x, 0, 2.6); root.add(h.root); return h; });
  R.root = root; root.userData.rig = R; return R;
}
export function poseChariot(R, P, t) {
  R.root.position.set(P.x || 0, 0, P.z || 0); R.root.rotation.set(0, P.ry || 0, 0);
  R.wheels.forEach((w) => { w.rotation.x = t * (P.speed || 6); });
  R.horses.forEach((h, i) => { poseHorse(h, {gait: 'gallop'}, t + i * 0.13); h.root.position.set(i ? 0.45 : -0.45, 0, 2.6); });
}
