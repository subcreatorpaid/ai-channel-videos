// Director: turns one shot of the spec into a posed scene and a camera, then renders it.
// shot = {set, tod, opts, actors: [...], horses: [...], elephants: [...], chariots: [...], cam: {...}}
import {THREE, lerp, clamp, easeIO, ease, hash, stepParticles, W, H, m, G, group} from './engine';
import {person, poseRig, POSES, ACTIONS, blend, horse, poseHorse, elephant, poseElephant, chariot, poseChariot} from './people';
import * as WL from './worlds';
import {PROP} from './people';
const {world, MAP, crowdOf} = WL;

const camera = new THREE.PerspectiveCamera(38, W / H, 0.1, 2000);
const rigs = new Map();
const getRig = (key, make) => { if (!rigs.has(key)) { const r = make(); r.seed = hash(rigs.size + 1) * 100; rigs.set(key, r); } return rigs.get(key); };
const v3 = (a) => new THREE.Vector3(a[0], a[1], a[2]);
let lastScene = null;
const armyCache = new Map(), thingCache = new Map();
const routeMat = new THREE.MeshBasicMaterial({color: '#A8322A'}), dotMat = new THREE.MeshBasicMaterial({color: '#5A1A14'});
// a 'thing' is a prop (people.js PROP) or a set piece (worlds.js export) by name, or a simple coloured shape
function makeThing(o) {
  const a = o.args || [];
  if (o.kind === 'cloth') return group(m(G.box(a[0] || 1.6, 0.04, a[1] || 1.0), o.col || '#6A2A5A', {px: 1.6}));
  if (o.kind === 'water') return group(m(G.cyl(0.11, 0.11, 0.02, 16), '#6A9AB8', {px: 0}));
  if (o.kind === 'pour') { const g = new THREE.Group(); for (let i = 0; i < 14; i++) g.add(m(G.sph(0.025, 6, 4), '#7AAAC8', {pos: [0, -i * 0.07, 0], px: 0})); return g; }
  if (o.kind === 'baby') return group(m(G.cap(0.09, 0.22, 8), '#EDE4CF', {rot: [Math.PI / 2, 0, 0], px: 1.6}), m(G.sph(0.08, 12, 10), '#D49A6E', {pos: [0, 0.03, 0.2], px: 1.6}));
  if (o.kind === 'knothalf') return group(m(new THREE.TorusKnotGeometry(0.42, 0.07, 80, 10, 3, 7, ), '#B08A5A', {px: 2, scale: [1, 0.5, 1]}));
  if (o.kind === 'mound') return group(m(G.sph(1, 16, 8, 0, Math.PI * 2, 0, Math.PI / 2), o.col || '#8A7A5A', {scale: [a[0] || 2, a[1] || 1, a[0] || 2]}));
  if (o.kind === 'block') return group(m(G.box(a[0] || 1, a[1] || 1, a[2] || 1), o.col || '#C8B898', {pos: [0, (a[1] || 1) / 2, 0]}));
  if (o.kind === 'fire') {   // a cluster of flame tongues around a glowing core, on a few logs
    const g = new THREE.Group(), fl = new THREE.MeshBasicMaterial({color: '#FF8A2A'}), fy = new THREE.MeshBasicMaterial({color: '#FFD060'}), fr = new THREE.MeshBasicMaterial({color: '#E0401A', transparent: true, opacity: 0.85});
    for (let i = 0; i < 9; i++) { const a = i * 2.39, r = 0.18 + (i % 3) * 0.12, hh = 0.7 + hash(i) * 0.9; const c = new THREE.Mesh(G.cone(0.16 + hash(i + 3) * 0.1, hh, 6), i % 3 === 0 ? fy : i % 3 === 1 ? fl : fr);
      c.position.set(Math.cos(a) * r, hh / 2, Math.sin(a) * r); c.rotation.set((hash(i + 7) - 0.5) * 0.5, 0, (hash(i + 9) - 0.5) * 0.5); c.userData.flick = i; g.add(c); }
    [0, 1.3, 2.6].forEach((a) => g.add(m(G.cyl(0.06, 0.07, 1.0, 6), '#3A2414', {pos: [0, 0.06, 0], rot: [Math.PI / 2, a, 0], px: 1.4})));
    const gl = WL.glow ? null : null; const pl = new THREE.PointLight('#FF8A3A', 8, 14); pl.position.y = 1.2; g.add(pl); g.userData.fire = true; return g; }
  if (o.kind === 'snake') { const pts = []; for (let i = 0; i < 40; i++) { const a = i * 0.45; pts.push(new THREE.Vector3(Math.cos(a) * (0.35 - i * 0.006), 0.06 + i * 0.012 + (i > 30 ? (i - 30) * 0.04 : 0), Math.sin(a) * (0.35 - i * 0.006))); }
    const g = new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 120, 0.045, 8); return group(m(g, o.col || '#4A6A3A', {px: 1.6}), m(G.sph(0.06, 10, 8), o.col || '#4A6A3A', {pos: [pts[39].x, pts[39].y, pts[39].z], scale: [1, 0.7, 1.4], px: 1.6})); }
  if (o.kind === 'boar') return group(m(G.cap(0.32, 0.7, 10), '#4A3A2E', {pos: [0, 0.6, 0], rot: [Math.PI / 2, 0, 0], scale: [0.9, 1, 1.1]}), m(G.cone(0.24, 0.5, 10), '#4A3A2E', {pos: [0, 0.58, 0.62], rot: [Math.PI / 2, 0, 0]}),
    m(G.cyl(0.09, 0.09, 0.06, 10), '#6A4A3A', {pos: [0, 0.56, 0.88], rot: [Math.PI / 2, 0, 0]}), ...[-1, 1].map((sx) => m(G.cone(0.025, 0.16, 6), '#F0E8D8', {pos: [sx * 0.1, 0.52, 0.78], rot: [-0.6, 0, sx * 0.4], px: 1.2})),
    ...[[-0.18, 0.35], [0.18, 0.35], [-0.18, -0.35], [0.18, -0.35]].map(([x, z]) => m(G.cyl(0.06, 0.05, 0.45, 8), '#3A2E24', {pos: [x, 0.22, z], px: 1.6})),
    m(G.box(0.04, 0.2, 0.6), '#2A2018', {pos: [0, 0.95, 0.1], px: 1.2}), ...[-1, 1].map((sx) => m(G.cone(0.06, 0.14, 6), '#3A2E24', {pos: [sx * 0.12, 0.86, 0.52], px: 1.2})));
  if (PROP[o.kind]) return group(PROP[o.kind](...a));
  if (WL[o.kind]) return group(WL[o.kind](...a));
  return new THREE.Group();
}

// actor pose at time t (seconds into the shot), u = 0..1 progress through the shot
function actorPose(a, t, u) {
  let P = Object.assign({}, POSES[a.pose] || {});
  if (a.act && ACTIONS[a.act]) P = Object.assign(P, ACTIONS[a.act](t + (a.t0 || 0)));
  if (a.to && a.act !== 'fall') { const k = a.moveEase === 'linear' ? u : easeIO(u); P.x = lerp(a.x, a.to[0], k); P.z = lerp(a.z, a.to[1], k); }
  else { P.x = a.x || 0; P.z = a.z || 0; }
  if (a.ry != null) P.ry = a.ry; else if (a.to) P.ry = Math.atan2(a.to[0] - a.x, a.to[1] - a.z);
  if (a.poseTo && a.at != null) { const k = ease(clamp((u - a.at) / (a.atDur || 0.15))); P = blend(P, Object.assign({}, POSES[a.poseTo]), k, {x: P.x, z: P.z, ry: P.ry}); }
  if (a.talk) P.talk = true;
  if (a.brow) P.brow = a.brow; if (a.frown) P.frown = a.frown;
  if (a.hy != null) P.hy = (P.hy || 0) + a.hy; if (a.hx != null) P.hx = (P.hx || 0) + a.hx;
  return P;
}

export function renderShot(R, spec, shot, lf) {
  const fps = 30, t = lf / fps, dur = Math.max(1, shot.frames) / fps, u = clamp(lf / Math.max(1, shot.frames - 1));
  const sc = world(shot.set, shot.tod || 'day', shot.opts || {});
  const h0 = sc.userData.h || (() => 0), fl = sc.userData.floor, h = fl ? (x, z) => Math.max(h0(x, z), fl(x, z)) : h0;
  // detach everything we added for the previous shot
  if (lastScene) lastScene.children.filter((c) => c.userData.dyn).forEach((c) => lastScene.remove(c));
  lastScene = sc;
  const add = (o) => { o.userData.dyn = true; sc.add(o); };
  const used = {};
  const key = (id) => { used[id] = (used[id] || 0) + 1; return used[id] > 1 ? `${id}#${used[id]}` : id; };
  (shot.actors || []).forEach((a) => {
    const def = Object.assign({}, spec.cast[a.id] || {}, a.def || {});
    const r = getRig(key(a.id) + (a.def ? JSON.stringify(a.def) : ''), () => person(def));
    const P = actorPose(a, t, u); poseRig(r, P, t + (r.seed || 0));
    const fx_ = r.root.position.x, fz_ = r.root.position.z; r.root.position.y = (a.y != null ? a.y + (fl ? fl(fx_, fz_) : 0) : h(fx_, fz_)) + (a.dy || 0);
    if (a.scale) r.root.scale.setScalar(a.scale);
    add(r.root);
  });
  (shot.horses || []).forEach((hs) => {
    const def = Object.assign({}, spec.cast[hs.id] || {}, hs.def || {});
    const r = getRig(key(hs.id), () => horse(def));
    const P = {gait: hs.gait, headTurn: hs.headTurn, headDown: hs.headDown, rearU: hs.rearU};
    if (hs.to) { const k = hs.moveEase === 'ease' ? easeIO(u) : u; P.x = lerp(hs.x, hs.to[0], k); P.z = lerp(hs.z, hs.to[1], k); P.ry = Math.atan2(hs.to[0] - hs.x, hs.to[1] - hs.z); }
    else { P.x = hs.x || 0; P.z = hs.z || 0; P.ry = hs.ry || 0; }
    if (hs.ry != null) P.ry = hs.ry;
    poseHorse(r, P, t + (hs.t0 || 0)); r.root.position.y = h(P.x, P.z);
    r.root.rotation.z = hs.lie ? Math.PI / 2 : 0; if (hs.lie) r.root.position.y += 0.35;
    // rider
    r.saddle.children.slice().forEach((c) => r.saddle.remove(c));
    if (hs.rider) {
      const rd = getRig(key(hs.rider), () => person(Object.assign({}, spec.cast[hs.rider] || {}, hs.riderDef || {})));
      const RP = Object.assign({}, POSES[hs.riderPose || 'ride'] || POSES.ride); if (hs.riderTalk) RP.talk = true;
      poseRig(rd, RP, t); rd.root.position.set(0, -0.98 + 0.05, -0.05); rd.root.rotation.set(0, 0, 0); rd.root.scale.setScalar(1 / 1);
      r.saddle.add(rd.root);
    }
    add(r.root);
  });
  (shot.elephants || []).forEach((e, i) => {
    const r = getRig(key('elephant'), () => elephant(Object.assign({tower: true}, e.def || {})));
    const P = {gait: e.gait, trumpet: e.trumpet, ry: e.ry || 0};
    if (e.to) { P.x = lerp(e.x, e.to[0], u); P.z = lerp(e.z, e.to[1], u); P.ry = Math.atan2(e.to[0] - e.x, e.to[1] - e.z); } else { P.x = e.x; P.z = e.z; }
    poseElephant(r, P, t + i * 0.7); r.root.position.y = h(P.x, P.z); if (e.scale) r.root.scale.setScalar(e.scale); add(r.root);
  });
  (shot.chariots || []).forEach((c, i) => {
    const r = getRig(key('chariot'), () => chariot(c.def || {}));
    const P = {speed: 8, ry: c.ry || 0};
    if (c.to) { P.x = lerp(c.x, c.to[0], u); P.z = lerp(c.z, c.to[1], u); P.ry = Math.atan2(c.to[0] - c.x, c.to[1] - c.z); } else { P.x = c.x; P.z = c.z; }
    poseChariot(r, P, t + i * 0.3); r.root.position.y = h(P.x, P.z); add(r.root);
  });
  // moving armies: cached crowds per shot, slid by move = [dx, dz] over the shot (with a marching bob)
  (shot.armies || []).forEach((a) => {
    const k = 'army' + JSON.stringify(a); if (!armyCache.has(k)) armyCache.set(k, WL.army(a.kind, Object.assign({h}, a, {x: a.x || 0, z: a.z || 0})));
    const g = armyCache.get(k), mv = a.move || [0, 0], kk = a.moveEase ? easeIO(u) : u;
    g.position.set(mv[0] * kk, a.bob === false ? 0 : Math.abs(Math.sin(t * (a.speed || 6))) * 0.05, mv[1] * kk); add(g);
  });
  // loose things: props and set pieces placed by the shot (spear in the sand, cradle, helmet of water, cloak...)
  (shot.things || []).forEach((o, i) => {
    const k = 'thing' + i + JSON.stringify(o.kind) + (o.col || '') + (o.args ? JSON.stringify(o.args) : '');
    if (!thingCache.has(k)) thingCache.set(k, makeThing(o));
    const g = thingCache.get(k), mv = o.to ? easeIO(u) : 0;
    const x = lerp(o.x || 0, o.to ? o.to[0] : o.x || 0, mv), z = lerp(o.z || 0, o.to ? o.to[2] : o.z || 0, mv);
    const fy = fl ? fl(o.x || 0, o.z || 0) : 0, y0 = o.y != null ? o.y + fy : h(o.x || 0, o.z || 0); const y = lerp(y0, o.to ? o.to[1] + fy : y0, mv);
    g.position.set(x, y, z); g.rotation.set(o.rx || 0, (o.ry || 0) + (o.spin ? t * o.spin : 0), o.rz || 0); g.scale.setScalar(o.s || 1); add(g);
    if (g.userData.fire) g.children.forEach((c) => { if (c.userData.flick != null) { const k = c.userData.flick; c.scale.set(1, 0.75 + 0.35 * Math.abs(Math.sin(t * (7 + k) + k * 1.7)), 1); } });
  });
  // route on the table map: a red line that grows from place to place, with a marker at its head
  if (shot.route && sc.userData.mapW) {
    const R2 = shot.route, Wm = sc.userData.mapW, Hm = sc.userData.mapH, P = R2.path.map((n) => MAP[n]).map(([a, b]) => new THREE.Vector3((a - 0.5) * Wm, 0.06, (b - 0.5) * Hm));
    const prog = lerp(R2.u0 ?? 0, R2.u1 ?? 1, ease(clamp((u - (R2.start || 0)) / (R2.dur || 0.8)))) * (P.length - 1);
    const grp = new THREE.Group(); let head = P[0];
    for (let i = 0; i < P.length - 1 && i < prog; i++) {
      const a = P[i], b = P[i + 1].clone().sub(a).multiplyScalar(Math.min(1, prog - i)).add(a), d = b.clone().sub(a), L = d.length(); head = b;
      if (L < 0.01) continue; const seg = new THREE.Mesh(G.box(1, 1, 1), routeMat); seg.scale.set(0.16, 0.05, L); seg.position.copy(a).add(b).multiplyScalar(0.5); seg.lookAt(b.x, seg.position.y, b.z); grp.add(seg);
    }
    P.forEach((p, i) => { if (i <= prog + 0.001) { const d = new THREE.Mesh(G.cyl(0.28, 0.28, 0.08, 16), dotMat); d.position.copy(p); grp.add(d); } });
    const mk = m(G.cone(0.35, 0.9, 12), '#A8322A', {pos: [head.x, 0.6 + Math.abs(Math.sin(t * 4)) * 0.2, head.z], rot: [Math.PI, 0, 0], px: 2}); grp.add(mk);
    add(grp);
  }
  // particles + water
  sc.userData.fx.forEach((p) => stepParticles(p, t + lf * 0.0));
  if (sc.userData.water) { const p = sc.userData.water.geometry.attributes.position;
    for (let i = 0; i < p.count; i++) { const x = p.getX(i), z = p.getZ(i); p.setY(i, Math.sin(x * 0.12 + t * 1.4) * 0.35 + Math.cos(z * 0.09 + t * 1.1) * 0.35); }
    p.needsUpdate = true; sc.userData.water.geometry.computeVertexNormals(); }
  if (sc.userData.knot) { sc.userData.knot.rotation.y = t * 0.3; sc.userData.knot.visible = !(shot.knotCut != null && u > shot.knotCut); }
  // camera: from -> to, look -> lookTo, fov -> fovTo, with gentle handheld drift and an optional shake
  const C = shot.cam || {};
  const k = C.ease === 'linear' ? u : C.ease === 'in' ? u * u : C.ease === 'out' ? 1 - (1 - u) * (1 - u) : easeIO(u);
  const from = v3(C.from || [0, 1.7, 6]), to = v3(C.to || C.from || [0, 1.7, 6]);
  const look = v3(C.look || [0, 1.4, 0]), lookTo = v3(C.lookTo || C.look || [0, 1.4, 0]);
  const pos = from.lerp(to, k), tgt = look.lerp(lookTo, k);
  const hh = C.handheld ?? 0.025;
  pos.x += Math.sin(t * 0.9 + 1.3) * hh; pos.y += Math.sin(t * 1.3) * hh * 0.7;
  if (C.shake) { const s = C.shake * (C.shakeDecay ? Math.max(0, 1 - t / C.shakeDecay) : 1); pos.x += (hash(lf * 1.1) - 0.5) * s; pos.y += (hash(lf * 2.3 + 1) - 0.5) * s; }
  if (C.orbit) { const a = lerp(C.orbit[0], C.orbit[1], k), r = C.radius || 6, cy = C.height || 1.8; pos.set(tgt.x + Math.sin(a) * r, cy, tgt.z + Math.cos(a) * r); }
  camera.fov = lerp(C.fov || 38, C.fovTo || C.fov || 38, k); camera.updateProjectionMatrix();
  camera.position.copy(pos); camera.lookAt(tgt); if (C.roll) camera.rotateZ(lerp(C.roll[0], C.roll[1] ?? C.roll[0], k));
  R.render(sc, camera);
}
