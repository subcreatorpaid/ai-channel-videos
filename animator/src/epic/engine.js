// Epic 3D engine: cel-shaded look (3 hard light bands, warm dark-brown ink outlines of constant pixel width),
// shared by people.js (characters, horses, elephants) and worlds.js (places). Plain three.js, built once per tab.
import * as THREE from 'three';

export {THREE};
export const INK = new THREE.Color('#2a1a10');
export const W = 1920, H = 1080;

// ---------------------------------------------------------------- small maths
export const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
export const lerp = (a, b, u) => a + (b - a) * u;
export const ease = (u) => (u <= 0 ? 0 : u >= 1 ? 1 : u * u * (3 - 2 * u));
export const easeIO = (u) => (u <= 0 ? 0 : u >= 1 ? 1 : u < 0.5 ? 4 * u * u * u : 1 - Math.pow(-2 * u + 2, 3) / 2);
export const hash = (n) => { const s = Math.sin(n * 127.1 + 311.7) * 43758.5453; return s - Math.floor(s); };
export const vnoise = (x, y) => {
  const xi = Math.floor(x), yi = Math.floor(y), xf = x - xi, yf = y - yi, s = (u) => u * u * (3 - 2 * u);
  const h = (a, b) => hash(a * 57.31 + b * 113.7);
  return lerp(lerp(h(xi, yi), h(xi + 1, yi), s(xf)), lerp(h(xi, yi + 1), h(xi + 1, yi + 1), s(xf)), s(yf));
};
export const fbm = (x, y) => vnoise(x, y) * 0.55 + vnoise(x * 2.1, y * 2.1) * 0.3 + vnoise(x * 4.3, y * 4.3) * 0.15;

// ---------------------------------------------------------------- materials
// soft 6-step ramp, linearly filtered: smooth painterly shading (less faceted than hard bands)
const grad3 = new THREE.DataTexture(new Uint8Array([70, 70, 70, 255, 105, 105, 105, 255, 150, 150, 150, 255, 200, 200, 200, 255, 238, 238, 238, 255, 255, 255, 255, 255]), 6, 1, THREE.RGBAFormat);
grad3.minFilter = grad3.magFilter = THREE.LinearFilter; grad3.needsUpdate = true;
const toonCache = new Map();
export const toon = (c, o = {}) => {
  const k = typeof c === 'string' && !Object.keys(o).length ? c : null;
  if (k && toonCache.has(k)) return toonCache.get(k);
  const m = new THREE.MeshToonMaterial(Object.assign({color: new THREE.Color(c), gradientMap: grad3}, o));
  if (k) toonCache.set(k, m);
  return m;
};
export const flat = (c, o = {}) => new THREE.MeshBasicMaterial(Object.assign({color: new THREE.Color(c)}, o));

// outline hull: pushed out along the normal in screen space, so lines stay the same thickness near or far
const outlineCache = {};
export const outlineMat = (px = 3) => {
  if (outlineCache[px]) return outlineCache[px];
  const m = new THREE.ShaderMaterial({
    uniforms: {px: {value: px}, res: {value: new THREE.Vector2(W, H)}, col: {value: INK}},
    vertexShader: `uniform float px; uniform vec2 res;
      void main(){
        vec4 wp = vec4(position, 1.0);
        vec3 nn = normal;
        #ifdef USE_INSTANCING
          wp = instanceMatrix * wp; nn = mat3(instanceMatrix) * nn;
        #endif
        vec4 c = projectionMatrix * modelViewMatrix * wp;
        vec3 n = normalize(normalMatrix * nn); vec4 cn = projectionMatrix * vec4(n, 0.0);
        vec2 d = normalize(cn.xy + 1e-6); c.xy += d * px * 2.0 / res * c.w; gl_Position = c; }`,
    fragmentShader: `uniform vec3 col; void main(){ gl_FragColor = vec4(col, 1.0); }`,
    side: THREE.BackSide,
  });
  return (outlineCache[px] = m);
};
// hull geometry with normals averaged by position so the hull never splits at hard edges
const smoothCache = new WeakMap();
export const smoothGeo = (geo) => {
  if (smoothCache.has(geo)) return smoothCache.get(geo);
  const g = geo.index ? geo.toNonIndexed() : geo.clone();
  g.computeVertexNormals();
  const p = g.attributes.position, n = g.attributes.normal, acc = new Map();
  const key = (i) => `${p.getX(i).toFixed(3)},${p.getY(i).toFixed(3)},${p.getZ(i).toFixed(3)}`;
  for (let i = 0; i < p.count; i++) { const k = key(i), a = acc.get(k) || [0, 0, 0]; a[0] += n.getX(i); a[1] += n.getY(i); a[2] += n.getZ(i); acc.set(k, a); }
  for (let i = 0; i < p.count; i++) { const a = acc.get(key(i)), l = Math.hypot(...a) || 1; n.setXYZ(i, a[0] / l, a[1] / l, a[2] / l); }
  smoothCache.set(geo, g);
  return g;
};
// a toon mesh with ink: m(geo, color, {px, pos, rot, scale})
export const m = (geo, col, o = {}) => {
  const mat = col && col.isMaterial ? col : toon(col, o.mat || {});
  const mesh = new THREE.Mesh(geo, mat);
  const px = o.px == null ? 2.6 : o.px;
  if (px > 0) mesh.add(new THREE.Mesh(smoothGeo(geo), outlineMat(px)));
  if (o.pos) mesh.position.set(...o.pos);
  if (o.rot) mesh.rotation.set(...o.rot);
  if (o.scale) typeof o.scale === 'number' ? mesh.scale.setScalar(o.scale) : mesh.scale.set(...o.scale);
  return mesh;
};
export const group = (...kids) => { const g = new THREE.Group(); kids.forEach((k) => k && g.add(k)); return g; };
export const at = (obj, x = 0, y = 0, z = 0) => { obj.position.set(x, y, z); return obj; };

// ---------------------------------------------------------------- geometry helpers (cached)
const gc = new Map();
const cached = (k, f) => { if (!gc.has(k)) gc.set(k, f()); return gc.get(k); };
export const G = {
  box: (w, h, d) => cached(`b${w},${h},${d}`, () => new THREE.BoxGeometry(w, h, d)),
  sph: (r, ws = 16, hs = 12, ...a) => cached(`s${r},${ws},${hs},${a.join(',')}`, () => new THREE.SphereGeometry(r, ws, hs, ...a)),
  cyl: (r0, r1, h, s = 14) => cached(`c${r0},${r1},${h},${s}`, () => new THREE.CylinderGeometry(r0, r1, h, s)),
  cap: (r, l, s = 10) => cached(`p${r},${l},${s}`, () => new THREE.CapsuleGeometry(r, l, 4, s)),
  cone: (r, h, s = 12) => cached(`k${r},${h},${s}`, () => new THREE.ConeGeometry(r, h, s)),
  tor: (r, t, rs = 8, ts = 24, arc = Math.PI * 2) => cached(`t${r},${t},${rs},${ts},${arc}`, () => new THREE.TorusGeometry(r, t, rs, ts, arc)),
  lathe: (key, pts, s = 18) => cached(`l${key}`, () => new THREE.LatheGeometry(pts.map(([x, y]) => new THREE.Vector2(x, y)), s)),
};

// fluted column shaft
export const fluted = (r, h, n = 16) => cached(`fl${r},${h},${n}`, () => {
  const g = new THREE.CylinderGeometry(r * 0.92, r, h, n * 2, 1);
  const p = g.attributes.position;
  for (let i = 0; i < p.count; i++) { const x = p.getX(i), z = p.getZ(i), a = Math.atan2(z, x); const k = 1 - 0.06 * Math.max(0, Math.cos(a * n)); p.setX(i, x * k); p.setZ(i, z * k); }
  g.computeVertexNormals(); return g;
});

// ---------------------------------------------------------------- sky + light
export const SKIES = {
  day: {top: '#5E9FD6', hor: '#E9E2CF', sun: '#FFF4D6', sunDir: [0.5, 0.75, 0.35], amb: 0.62, key: 2.1, keyCol: '#FFF1DA', fog: '#DCD8C6', fogD: [60, 420], hemiG: '#8C7A5A'},
  golden: {top: '#6E8FC0', hor: '#F2C48A', sun: '#FFD9A0', sunDir: [0.75, 0.32, 0.25], amb: 0.55, key: 2.3, keyCol: '#FFD7A0', fog: '#E8C49A', fogD: [50, 380], hemiG: '#7A5A3A'},
  dusk: {top: '#3A4A7A', hor: '#E8906A', sun: '#FFB080', sunDir: [0.8, 0.14, 0.2], amb: 0.5, key: 1.8, keyCol: '#FFB28A', fog: '#C88A78', fogD: [40, 320], hemiG: '#4A3A44'},
  night: {top: '#0B1230', hor: '#2C3A66', sun: '#CBD8FF', sunDir: [-0.4, 0.6, 0.3], amb: 0.38, key: 0.9, keyCol: '#AFC2FF', fog: '#1E2848', fogD: [30, 240], hemiG: '#1A1A2A'},
  storm: {top: '#2E3640', hor: '#6E7880', sun: '#C8D0D8', sunDir: [0.3, 0.6, 0.4], amb: 0.5, key: 1.1, keyCol: '#C8D4E0', fog: '#5A646C', fogD: [20, 200], hemiG: '#2A2E30'},
  desert: {top: '#7FA8D0', hor: '#F4D9A8', sun: '#FFF8E0', sunDir: [0.3, 0.9, 0.2], amb: 0.7, key: 2.4, keyCol: '#FFF0D0', fog: '#EED6AA', fogD: [60, 500], hemiG: '#C8A070'},
  interior: {top: '#1A120C', hor: '#3A2618', sun: '#FFB060', sunDir: [0.4, 0.8, 0.5], amb: 0.45, key: 1.5, keyCol: '#FFC080', fog: '#22160E', fogD: [18, 80], hemiG: '#2A1A10'},
  glow: {top: '#1A0E0A', hor: '#8A3A1E', sun: '#FFB070', sunDir: [0.6, 0.4, 0.6], amb: 0.5, key: 2.0, keyCol: '#FFC08A', fog: '#3A1A10', fogD: [20, 120], hemiG: '#2A140C'},
};
export const skyDome = (S) => {
  const mat = new THREE.ShaderMaterial({
    uniforms: {top: {value: new THREE.Color(S.top)}, hor: {value: new THREE.Color(S.hor)}, sun: {value: new THREE.Color(S.sun)}, sd: {value: new THREE.Vector3(...S.sunDir).normalize()}},
    vertexShader: 'varying vec3 vp; void main(){ vp = normalize(position); gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.0); }',
    fragmentShader: `uniform vec3 top, hor, sun, sd; varying vec3 vp;
      void main(){ float h = clamp(vp.y, -0.2, 1.0); vec3 c = mix(hor, top, smoothstep(0.0, 0.55, h));
        float s = max(0.0, dot(vp, sd)); c += sun * (pow(s, 600.0) * 1.6 + pow(s, 12.0) * 0.25);
        c = floor(c * 24.0) / 24.0; gl_FragColor = vec4(c, 1.0); }`,
    side: THREE.BackSide, depthWrite: false, fog: false,
  });
  const d = new THREE.Mesh(new THREE.SphereGeometry(900, 32, 16), mat); d.renderOrder = -10; return d;
};
export const lights = (S) => {
  const g = new THREE.Group();
  g.add(new THREE.AmbientLight('#ffffff', S.amb));
  g.add(new THREE.HemisphereLight(S.top, S.hemiG, 0.35));
  const k = new THREE.DirectionalLight(S.keyCol, S.key); k.position.set(...S.sunDir.map((v) => v * 100)); g.add(k);
  const r = new THREE.DirectionalLight(S.hor, 0.5); r.position.set(-S.sunDir[0] * 100, 40, -S.sunDir[2] * 100); g.add(r);
  return g;
};
// soft painted clouds
export const clouds = (S, n = 14, seed = 1) => {
  const g = new THREE.Group(), tex = softTex();
  for (let i = 0; i < n; i++) {
    const sp = new THREE.Sprite(new THREE.SpriteMaterial({map: tex, color: new THREE.Color(S.hor).lerp(new THREE.Color('#ffffff'), 0.5), transparent: true, opacity: 0.55, depthWrite: false, fog: false}));
    const a = hash(i + seed) * Math.PI * 2, r = 300 + hash(i * 3 + seed) * 300;
    sp.position.set(Math.cos(a) * r, 90 + hash(i * 7 + seed) * 110, Math.sin(a) * r); sp.scale.set(220 + hash(i) * 200, 50 + hash(i + 9) * 40, 1); g.add(sp);
  }
  return g;
};
let _soft;
export const softTex = () => {
  if (_soft) return _soft;
  const c = document.createElement('canvas'); c.width = c.height = 128; const x = c.getContext('2d');
  const gr = x.createRadialGradient(64, 64, 4, 64, 64, 62); gr.addColorStop(0, 'rgba(255,255,255,1)'); gr.addColorStop(0.6, 'rgba(255,255,255,0.55)'); gr.addColorStop(1, 'rgba(255,255,255,0)');
  x.fillStyle = gr; x.fillRect(0, 0, 128, 128); _soft = new THREE.CanvasTexture(c); return _soft;
};
export const glow = (col, size, op = 0.8) => { const s = new THREE.Sprite(new THREE.SpriteMaterial({map: softTex(), color: new THREE.Color(col), transparent: true, opacity: op, depthWrite: false, blending: THREE.AdditiveBlending, fog: false})); s.scale.set(size, size, 1); return s; };

// ---------------------------------------------------------------- terrain
export const terrain = ({size = 600, seg = 160, hfn, colors, flatR = 0}) => {
  const g = new THREE.PlaneGeometry(size, size, seg, seg); g.rotateX(-Math.PI / 2);
  const p = g.attributes.position, col = new Float32Array(p.count * 3), c = new THREE.Color();
  for (let i = 0; i < p.count; i++) {
    const x = p.getX(i), z = p.getZ(i), h = hfn(x, z); p.setY(i, h);
    const n = fbm(x * 0.05, z * 0.05);
    c.set(colors[0]).lerp(new THREE.Color(colors[1]), clamp(n * 1.4 - 0.2));
    if (colors[2] && h > (colors[3] ?? 8)) c.lerp(new THREE.Color(colors[2]), clamp((h - (colors[3] ?? 8)) / 10));
    col[i * 3] = c.r; col[i * 3 + 1] = c.g; col[i * 3 + 2] = c.b;
  }
  g.setAttribute('color', new THREE.BufferAttribute(col, 3)); g.computeVertexNormals();
  const mesh = new THREE.Mesh(g, new THREE.MeshToonMaterial({vertexColors: true, gradientMap: grad3}));
  mesh.userData.h = hfn;
  return mesh;
};
export const hillsFn = (amp = 6, far = 40, freq = 0.012, flatR = 30) => (x, z) => {
  const d = Math.hypot(x, z), k = clamp((d - flatR) / far);
  return (fbm(x * freq + 10, z * freq + 3) - 0.35) * amp * (0.25 + k * 2.2) + k * k * amp * 1.2;
};

// ---------------------------------------------------------------- instanced crowds (armies)
// build a crowd from a template Object3D (its meshes are merged per material) and a list of transforms
export const crowd = (template, xforms, px = 2) => {
  const g = new THREE.Group(); template.updateMatrixWorld(true);
  const parts = [];
  template.traverse((o) => { if (o.isMesh && !(o.material && o.material.isShaderMaterial)) parts.push(o); });
  const M = new THREE.Matrix4(), q = new THREE.Quaternion(), s = new THREE.Vector3(1, 1, 1), pos = new THREE.Vector3(), e = new THREE.Euler();
  parts.forEach((o) => {
    const im = new THREE.InstancedMesh(o.geometry, o.material, xforms.length);
    const ih = new THREE.InstancedMesh(smoothGeo(o.geometry), outlineMat(px), xforms.length);
    xforms.forEach((t, i) => {
      pos.set(t[0], t[1], t[2]); e.set(0, t[3] || 0, 0); q.setFromEuler(e); s.setScalar(t[4] || 1);
      M.compose(pos, q, s).multiply(o.matrixWorld); im.setMatrixAt(i, M); ih.setMatrixAt(i, M);
    });
    im.frustumCulled = ih.frustumCulled = false; g.add(im); g.add(ih);
  });
  return g;
};

// ---------------------------------------------------------------- particles (rain, dust, embers, snow)
export const particles = (kind, n = 1500, box = [120, 60, 120], col) => {
  const g = new THREE.BufferGeometry(), p = new Float32Array(n * 3);
  for (let i = 0; i < n; i++) { p[i * 3] = (hash(i) - 0.5) * box[0]; p[i * 3 + 1] = hash(i + 0.37) * box[1]; p[i * 3 + 2] = (hash(i + 0.71) - 0.5) * box[2]; }
  g.setAttribute('position', new THREE.BufferAttribute(p, 3));
  const C = {rain: '#C8D4E0', dust: '#E8D2A8', embers: '#FFB050', snow: '#FFFFFF', sparks: '#FFD080'}[kind];
  const mat = new THREE.PointsMaterial({color: col || C, size: kind === 'rain' ? 0.12 : kind === 'embers' || kind === 'sparks' ? 0.35 : 0.25, map: softTex(), transparent: true, opacity: kind === 'dust' ? 0.35 : 0.85,
    depthWrite: false, blending: kind === 'embers' || kind === 'sparks' ? THREE.AdditiveBlending : THREE.NormalBlending, sizeAttenuation: true});
  const pts = new THREE.Points(g, mat); pts.userData = {kind, base: p.slice(), box}; pts.frustumCulled = false;
  return pts;
};
export const stepParticles = (pts, t) => {
  const {kind, base, box} = pts.userData, p = pts.geometry.attributes.position;
  const v = {rain: [6, -38, 0], dust: [3, 0.3, 1], embers: [0.6, 2.2, 0.3], snow: [0.8, -2, 0.3], sparks: [0, 3, 0]}[kind];
  for (let i = 0; i < p.count; i++) {
    let y = base[i * 3 + 1] + v[1] * t; y = ((y % box[1]) + box[1]) % box[1];
    const wob = kind === 'rain' ? 0 : Math.sin(t * 1.3 + i) * 0.6;
    p.setXYZ(i, ((base[i * 3] + v[0] * t + wob + box[0] / 2) % box[0] + box[0]) % box[0] - box[0] / 2, y, base[i * 3 + 2] + v[2] * t);
  }
  p.needsUpdate = true;
};

// ---------------------------------------------------------------- renderer (one per browser tab)
let R = null;
export const renderer = (canvas) => {
  if (R && R.domElement === canvas) return R;
  R = new THREE.WebGLRenderer({canvas, antialias: false, preserveDrawingBuffer: true, alpha: false});
  R.setPixelRatio(1); R.setSize(W, H, false);
  R.outputColorSpace = THREE.SRGBColorSpace;
  return R;
};
