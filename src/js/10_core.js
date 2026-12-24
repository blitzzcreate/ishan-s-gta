// =====================================================================================
// Core: renderer, helpers, procedural textures, geometry batches.
// World coordinates: +x east, +z north, +y up (meters). Headings are compass degrees.
// The "world" group is mirrored on x so east appears on the driver's right.
// =====================================================================================
const TEST = window.TEST || {};
let MODE = 'drive';                             // 'home' (title screen), 'garage', 'drive' (the town) or 'race' (the circuit)
const D2R = Math.PI / 180, CURB = 0.14;
const $ = id => document.getElementById(id);
function mulberry(a) { return function () { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
const RND = mulberry(20261114);
const rr = (a, b) => a + (b - a) * RND();
const pick = arr => arr[Math.floor(RND() * arr.length) % arr.length];
function hashStr(s) { s = String(s); let h = 2166136261; for (let i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = Math.imul(h, 16777619); } return (h >>> 0) / 4294967296; }
const fwd = h => [Math.sin(h * D2R), Math.cos(h * D2R)];
const rightOf = h => [Math.cos(h * D2R), -Math.sin(h * D2R)];
const hdgOf = (a, b) => (Math.atan2(b[0] - a[0], b[1] - a[1]) / D2R + 360) % 360;
const angDiff = (a, b) => Math.abs(((a - b + 540) % 360) - 180);
const clamp = (v, a, b) => v < a ? a : v > b ? b : v;
const lerp = (a, b, t) => a + (b - a) * t;
const pairs = f => { const o = []; for (let i = 0; i < f.length; i += 2) o.push([f[i], f[i + 1]]); return o; };
const C = hex => new THREE.Color(hex).convertSRGBToLinear();
function inPoly(x, z, pts) { let c = false; for (let i = 0, j = pts.length - 1; i < pts.length; j = i++) { const xi = pts[i][0], zi = pts[i][1], xj = pts[j][0], zj = pts[j][1]; if (((zi > z) !== (zj > z)) && (x < (xj - xi) * (z - zi) / (zj - zi) + xi)) c = !c; } return c; }
function cumLen(P) { const c = [0]; for (let i = 0; i + 1 < P.length; i++) c.push(c[i] + Math.hypot(P[i + 1][0] - P[i][0], P[i + 1][1] - P[i][1])); return c; }
function pointAt(P, cum, s) { // -> [x, z, headingDeg]
  const L = cum[cum.length - 1]; s = clamp(s, 0, L); let i = 0; while (i < cum.length - 2 && cum[i + 1] < s) i++;
  const seg = cum[i + 1] - cum[i] || 1, t = (s - cum[i]) / seg; const a = P[i], b = P[i + 1];
  return [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, hdgOf(a, b)];
}
function offsetLine(P, d) { // shift right by d
  const out = [], n = P.length;
  for (let i = 0; i < n; i++) { const a = P[Math.max(i - 1, 0)], b = P[Math.min(i + 1, n - 1)]; let tx = b[0] - a[0], tz = b[1] - a[1]; const L = Math.hypot(tx, tz) || 1; out.push([P[i][0] + tz / L * d, P[i][1] - tx / L * d]); }
  return out;
}

// ----------------------------------------------------------------------------- renderer
const BAKE = TEST.bake || 1;      // (for tests: textures that are drawn at the start made smaller, which is quicker)
// Can this graphics card draw into targets that hold more than screen colors (12_render.js)? Asked of a canvas of its own, since it decides how the real one is set up
const { HDR_OK, SAMPLES } = (() => {
  try {
    const g = document.createElement('canvas').getContext('webgl2'); if (!g || !g.getExtension('EXT_color_buffer_float')) return { HDR_OK: false, SAMPLES: 0 };
    const s = g.getInternalformatParameter(g.RENDERBUFFER, g.RGBA16F, g.SAMPLES), n = s && s.length ? Math.max(...s) : 0, l = g.getExtension('WEBGL_lose_context'); if (l) l.loseContext(); return { HDR_OK: true, SAMPLES: n };
  } catch (e) { return { HDR_OK: false, SAMPLES: 0 }; }
})();
const renderer = new THREE.WebGLRenderer({ antialias: !HDR_OK || !!TEST.plain, powerPreference: 'high-performance' });
// Three numbers of 16 bits in the room of four (the colors of the big batches: slim) are told to the graphics card as four; no shader sees the last one. For three of them many cards have no format, and their driver then makes a copy of the whole batch
// for every mesh that is cut out of it: gigabytes in a town. (three.js itself has to take them for three, else it reads the fourth as how solid something is)
{ const gl = renderer.getContext(), f = gl.vertexAttribPointer; gl.vertexAttribPointer = (i, n, type, norm, stride, at) => f.call(gl, i, n === 3 && type === gl.UNSIGNED_SHORT && stride === 8 ? 4 : n, type, norm, stride, at); }
// Many stretches of one mesh in a single call (49_people_draw.js), where the browser can do that. A shader that asks at which of them it is (gl_DrawID) has to say so before anything else
const MULTI = renderer.capabilities.isWebGL2 && !TEST.nolots && renderer.getContext().getExtension('WEBGL_multi_draw') || null;
if (MULTI) { const gl = renderer.getContext(), f = gl.shaderSource; gl.shaderSource = (s, t) => f.call(gl, s, /\bgl_DrawID\b/.test(t) ? t.replace(/^\s*#version[^\n]*\n/, l => l + '#extension GL_ANGLE_multi_draw : require\n#define MANY_LOTS\n') : t); }
let pixelRatio = Math.min(window.devicePixelRatio || 1, 2);
renderer.setPixelRatio(pixelRatio); renderer.setSize(innerWidth, innerHeight);
renderer.outputEncoding = THREE.sRGBEncoding; renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 0.6;
renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.domElement.className = 'gl'; document.body.insertBefore(renderer.domElement, document.body.firstChild);
const MAXANISO = renderer.capabilities.getMaxAnisotropy();
const scene = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(60, innerWidth / innerHeight, 0.15, 7000);
// (the group of the town in play is `world`: each town makes its own, see 22_towncore.js and 74_towns.js)

// ----------------------------------------------------------------------------- textures
function mkCanvas(w, h) { const c = document.createElement('canvas'); c.width = w; c.height = h; return c; }
function texFrom(c, o = {}) {
  const t = new THREE.CanvasTexture(c);
  if (o.srgb !== false) t.encoding = THREE.sRGBEncoding;
  t.anisotropy = Math.min(o.aniso || 8, MAXANISO);
  if (o.repeat) t.wrapS = t.wrapT = THREE.RepeatWrapping;
  return t;
}
// Photographs that come with the page (src/data/shot_*.webp, put in by tools/build.py, behind the script), because they are the same for everybody. SHOTS.get(name, f): f(image) as soon as it can be drawn, which is at once if it
// can be by now; never, if it cannot be shown
const SHOTS = (() => { const P = {}; return { get(k, f) { let q = P[k]; if (!q) { q = P[k] = { im: new Image(), on: false, L: [] }; q.im.onload = () => { q.on = true; for (const g of q.L.splice(0)) g(q.im); }; if (SHOT_DATA[k]) q.im.src = SHOT_DATA[k]; else Promise.resolve().then(() => PACKS.text('shot_' + k)).then(t => { if (t) q.im.src = UNPACK.picture(t); }, () => { }); } if (q.on) f(q.im); else q.L.push(f); } }; })();
// What is drawn or made the same for every town is made once: once(name, f) -> what f gave the first time
const ONCE = new Map(), once = (k, f) => { if (!ONCE.has(k)) ONCE.set(k, f()); return ONCE.get(k); };
// A large picture that is not ready yet (its photographs or its letters come a moment later) does not go to the graphics card twice: hold(texture) keeps it back until somebody sets needsUpdate; let go in any case after a while, whatever is on it by then (a test page takes its pictures at once and has it both times)
const hold = t => { if (window.TEST && !TEST.warm) return t; t.version = 0; setTimeout(() => { if (!t.version) t.needsUpdate = true; }, 60000); return t; };
// (the surfaces themselves, asphalt and brick and the rest, are made in 14_surfaces.js)

// ----------------------------------------------------------------------------- materials
function std(o) { const m = new THREE.MeshStandardMaterial(Object.assign({ roughness: 0.9, metalness: 0 }, o)); if (o.color !== undefined && !(o.color instanceof THREE.Color)) m.color = C(o.color); if (o.emissive !== undefined && !(o.emissive instanceof THREE.Color)) m.emissive = C(o.emissive); return m; }

// ----------------------------------------------------------------------------- geometry builders
function flatGeom(polys, y, uvs) {
  const pos = [], uv = [], idx = []; let base = 0, pi = -1; const ys = Array.isArray(y) ? y : null;
  for (const rings of polys) {
    pi++; if (ys) y = ys[pi];
    if (!rings.length || rings[0].length < 6) continue;
    const contour = pairs(rings[0]).map(p => new THREE.Vector2(p[0], p[1])); const holes = rings.slice(1).filter(r => r.length >= 6).map(r => pairs(r).map(p => new THREE.Vector2(p[0], p[1])));
    const faces = THREE.ShapeUtils.triangulateShape(contour, holes); let all = contour; for (const h of holes) all = all.concat(h);
    for (const v of all) { pos.push(v.x, y, v.y); uv.push(v.x * uvs, v.y * uvs); }
    for (const f of faces) idx.push(base + f[0], base + f[1], base + f[2]);
    base += all.length;
  }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
  g.setIndex(base > 65535 ? new THREE.Uint32BufferAttribute(idx, 1) : new THREE.Uint16BufferAttribute(idx, 1)); g.computeVertexNormals(); return g;
}
function addFlat(polys, y, mat, uvs, parent) { if (!polys || !polys.length) return null; const m = new THREE.Mesh(flatGeom(polys, y, uvs), mat); m.receiveShadow = true; (parent || world).add(m); return m; }
// A surface over rows of points, [[x, y, z], ...], all of the same length: a bank, a ramp. It looks up, whichever way the rows run. uvs: how much of the pattern there is to a meter
function addSlope(rows, mat, uvs, parent = world) {
  const g = new THREE.BufferGeometry(), p = [], u = [], ix = [], n = rows[0].length; let up = 0; for (const r of rows) for (const c of r) { p.push(...c); u.push(c[0] * uvs, c[2] * uvs); }
  for (let i = 0; i + 1 < rows.length; i++) for (let j = 0; j + 1 < n; j++) { const A = rows[i][j], B = rows[i][j + 1], D = rows[i + 1][j + 1]; up += (B[2] - A[2]) * (D[0] - A[0]) - (B[0] - A[0]) * (D[2] - A[2]); }
  for (let i = 0; i + 1 < rows.length; i++) for (let j = 0; j + 1 < n; j++) { const a = i * n + j, b = a + 1, c = a + n, d = c + 1; if (up > 0) ix.push(a, b, d, a, d, c); else ix.push(a, d, b, a, c, d); }
  g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(u, 2)); g.setIndex(ix); g.computeVertexNormals(); const m = new THREE.Mesh(g, mat); m.receiveShadow = true; parent.add(m); return m;
}

// textured quads: corners are given as seen by a viewer on the front side (left/right, bottom/top)
class QB {
  constructor() { this.p = []; this.u = []; this.n = []; this.k = null; this.count = 0; }      // (k: the two colors of a piece of writing, 40_buildings.js: SGN)
  quad(LB, RB, RT, LT, uv, n) {
    const P = this.p, U = this.u, N = this.n; const [u0, v0, u1, v1] = uv;
    P.push(LB[0], LB[1], LB[2], RT[0], RT[1], RT[2], RB[0], RB[1], RB[2], LB[0], LB[1], LB[2], LT[0], LT[1], LT[2], RT[0], RT[1], RT[2]);
    U.push(u0, v0, u1, v1, u1, v0, u0, v0, u0, v1, u1, v1);
    for (let i = 0; i < 6; i++) N.push(n[0], n[1], n[2]); this.count++; if (uv.ink) { const k = this.k || (this.k = []); for (let i = 0; i < 6; i++) k.push(...uv.ink); }
  }
  // quad given around its perimeter; front side is made to face upward
  quadUp(a, b, c, d, uv) {
    const ux = c[0] - a[0], uy = c[1] - a[1], uz = c[2] - a[2], vx = b[0] - a[0], vy = b[1] - a[1], vz = b[2] - a[2];
    let nx = uy * vz - uz * vy, ny = uz * vx - ux * vz, nz = ux * vy - uy * vx; const l = Math.hypot(nx, ny, nz) || 1; nx /= l; ny /= l; nz /= l;
    if (ny >= 0) this.quad(a, b, c, d, uv, [nx, ny, nz]); else this.quad(a, d, c, b, uv, [-nx, -ny, -nz]);
  }
  // vertical quad standing at (x,z) centered horizontally, bottom at y, facing compass heading h
  sign(x, y, z, h, w, hh, uv, push = 0) {
    const n = fwd(h), r = [-Math.cos(h * D2R), Math.sin(h * D2R)]; const cx = x + n[0] * push, cz = z + n[1] * push;
    this.quad([cx - r[0] * w / 2, y, cz - r[1] * w / 2], [cx + r[0] * w / 2, y, cz + r[1] * w / 2], [cx + r[0] * w / 2, y + hh, cz + r[1] * w / 2], [cx - r[0] * w / 2, y + hh, cz - r[1] * w / 2], uv, [n[0], 0, n[1]]);
  }
  // wall from a to b (outside on the right of a->b)
  wall(a, b, y0, y1, uv) { const dx = b[0] - a[0], dz = b[1] - a[1], L = Math.hypot(dx, dz) || 1; this.quad([a[0], y0, a[1]], [b[0], y0, b[1]], [b[0], y1, b[1]], [a[0], y1, a[1]], uv, [dz / L, 0, -dx / L]); }
  // flat decal on the ground, texture "up" = heading h
  decal(x, z, h, w, l, uv, y) {
    const f = fwd(h), r = rightOf(h);
    const P = (s, t) => [x + r[0] * s * w / 2 + f[0] * t * l / 2, y, z + r[1] * s * w / 2 + f[1] * t * l / 2];
    this.quad(P(-1, -1), P(1, -1), P(1, 1), P(-1, 1), uv, [0, 1, 0]);
  }
  geom() { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(this.p, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(this.u, 2)); g.setAttribute('normal', new THREE.Float32BufferAttribute(this.n, 3)); if (this.k) for (const [j, a] of [[0, 'aBg'], [4, 'aFg']]) { const n = this.k.length / 8, q = new Uint8Array(n * 4); for (let i = 0; i < n; i++) for (let e = 0; e < 4; e++) q[i * 4 + e] = this.k[i * 8 + j + e]; g.setAttribute(a, new THREE.BufferAttribute(q, 4, true)); } return g; }
  mesh(mat, o = {}) { if (!this.count) return null; if (o.sq) return this.made = bySquare(this.geom(), mat, o); const m = new THREE.Mesh(this.geom(), mat); m.receiveShadow = o.receive !== false; m.castShadow = !!o.cast; if (o.order) m.renderOrder = o.order; (o.parent || world).add(m); this.made = m; return m; }   // (made: kept, so that a part of it can be taken out later: 56_wreck.js)
}

// vertex-coloured solid geometry merged into one mesh
const G = {
  box: new THREE.BoxGeometry(1, 1, 1).toNonIndexed(), cyl: new THREE.CylinderGeometry(1, 1, 1, 10).toNonIndexed(), cyl6: new THREE.CylinderGeometry(1, 1, 1, 6).toNonIndexed(),
  sph: new THREE.SphereGeometry(1, 12, 8).toNonIndexed(), cone: new THREE.ConeGeometry(1, 1, 10).toNonIndexed(), cache: {}
};
function taper(rt, rb, seg = 10) { const k = rt + '_' + rb + '_' + seg; return G.cache[k] || (G.cache[k] = new THREE.CylinderGeometry(rt, rb, 1, seg).toNonIndexed()); }
const _e = new THREE.Euler(0, 0, 0, 'YXZ'), _q = new THREE.Quaternion(), _v = new THREE.Vector3(), _s = new THREE.Vector3(), _n3 = new THREE.Matrix3(), _vv = new THREE.Vector3();
function mtx(x, y, z, ry = 0, sx = 1, sy = 1, sz = 1, rx = 0, rz = 0) { _e.set(rx, ry, rz, 'YXZ'); _q.setFromEuler(_e); return new THREE.Matrix4().compose(_v.set(x, y, z), _q, _s.set(sx, sy, sz)); }
// what a solid thing is made of: [the pattern its surface has (18_solid.js), roughness, metalness]
const KIND = {
  paint: [0, 0.5, 0], gloss: [0, 0.22, 0], matte: [0, 0.88, 0], pmetal: [0, 0.38, 0.35], steel: [1, 0.42, 0.85], chrome: [0, 0.12, 1], wood: [2, 0.7, 0], conc: [3, 0.88, 0], stone: [4, 0.6, 0], cloth: [5, 0.92, 0], rubber: [6, 0.9, 0],
  bars: [7, 0.4, 0.6], glass: [8, 0.05, 0], seam: [9, 0.6, 0.15], brick: [10, 0.88, 0], mesh: [11, 0.45, 0.7], ribs: [12, 0.5, 0.3],
  body: [13, 0.34, 0.45], pane: [14, 0.05, 0], head: [15, 0, 0], tail: [16, 0, 0], grille: [17, 0, 0], plate: [18, 0.5, 0], tread: [19, 0.92, 0], human: [20, 0.8, 0],      // (cars only: 45_carparts.js)
  spray: [21, 0.25, 0], wire: [22, 0, 0], lamp: [23, 0.35, 0], marble: [24, 0.14, 0], terrazzo: [25, 0.22, 0], light: [26, 0.5, 0], leaves: [27, 0.8, 0], screen: [28, 0.3, 0]      // (wire: a batch of its own, laid with PB.wire; lamp: its own light after dark, in its own color; light: the same all day; screen: a wall of light that moves slowly)
};
// The same triangles with a corner that comes up more than once kept only once, and a list (index) of which corners each triangle has: less to keep, and far less for the graphics card to work out.
// names: the attributes that count (all of them, if left out)
function share(g, names = Object.keys(g.attributes)) {
  if (g.index) return g; const A = names.map(k => g.attributes[k]), n = A[0].count, S = A.map(a => a.itemSize * a.array.BYTES_PER_ELEMENT >> 2), W = A.map(a => { const u = new Uint32Array(a.array.buffer, a.array.byteOffset, a.array.byteLength >> 2); if (a.array instanceof Float32Array) for (let k = 0; k < u.length; k++) if (u[k] === 0x80000000) u[k] = 0; return u; });      // (-0 is 0)
  let size = 64; while (size < n * 2) size *= 2; const T = new Int32Array(size).fill(-1), I = new Uint32Array(n), of = new Uint32Array(n), same = (i, j) => { for (let a = 0; a < W.length; a++) { const u = W[a], s = S[a]; for (let k = 0; k < s; k++) if (u[i * s + k] !== u[j * s + k]) return false; } return true; }; let m = 0;
  for (let i = 0; i < n; i++) {
    let h = 0; for (let a = 0; a < W.length; a++) { const u = W[a], s = S[a]; for (let k = i * s, e = k + s; k < e; k++) { h = Math.imul(h ^ u[k], 0x5bd1e995); h ^= h >>> 15; } }
    for (let q = h & size - 1; ; q = q + 1 & size - 1) { const t = T[q]; if (t < 0) { T[q] = m; of[m] = i; I[i] = m++; break; } if (same(of[t], i)) { I[i] = t; break; } }
  }
  const o = new THREE.BufferGeometry(); A.forEach((a, k) => { const s = a.itemSize, src = a.array, b = new src.constructor(m * s); for (let i = 0; i < m; i++) for (let j = 0, p = i * s, q = of[i] * s; j < s; j++) b[p + j] = src[q + j]; o.setAttribute(names[k], new THREE.BufferAttribute(b, s, a.normalized)); });
  o.setIndex(new THREE.BufferAttribute(m < 65536 ? new Uint16Array(I) : I, 1)); return o;
}
// numbers in a row that grows, kept the way the graphics card wants them (a town's batches come to millions of them)
class Row {
  constructor(T) { this.a = new T(288); this.length = 0; }
  more(n) { const i = this.length, L = this.length = i + n; if (L > this.a.length) this.a = Row.wider(this.a, i, Math.max(L, this.a.length * 2)); return i; }      // room for n more -> where they go (this.a may be another array afterwards)
  cut() { return this.a.slice(0, this.length); }
  // Large arrays that were outgrown, or are done with, are used again for the next batch: new ones cost more time than all that is written into them. (What is left in them from before does no harm: every number is written before it is read)
  static wider(a, n, size) { const F = Row.spare; let k = -1; for (let j = 0; j < F.length; j++) if (F[j].constructor === a.constructor && F[j].length >= size && (k < 0 || F[j].length < F[k].length)) k = j; const b = k < 0 ? new a.constructor(size) : F.splice(k, 1)[0]; b.set(n < a.length ? a.subarray(0, n) : a); Row.give(a); return b; }
  static give(a) { if (a && a.length > 4000) Row.spare.push(a); }
}
Row.spare = [];                    // (let go of when the game begins: 89_ready.js)
const normalOf = (a, b, c) => { const ux = b[0] - a[0], uy = b[1] - a[1], uz = b[2] - a[2], vx = c[0] - a[0], vy = c[1] - a[1], vz = c[2] - a[2], x = uy * vz - uz * vy, y = uz * vx - ux * vz, z = ux * vy - uy * vx, l = Math.hypot(x, y, z) || 1; return [x / l, y / l, z / l]; };
// Which way round a triangle of such corners ([point, normal]) goes to agree with its normals: 1 as it is, -1 the other way, 0 it has no size
function facing(a, b, c) {
  const p = a[0], q = b[0], r = c[0], ux = q[0] - p[0], uy = q[1] - p[1], uz = q[2] - p[2], vx = r[0] - p[0], vy = r[1] - p[1], vz = r[2] - p[2], x = uy * vz - uz * vy, y = uz * vx - ux * vz, z = ux * vy - uy * vx; if (x * x + y * y + z * z < 1e-14) return 0;
  return x * (a[1][0] + b[1][0] + c[1][0]) + y * (a[1][1] + b[1][1] + c[1][1]) + z * (a[1][2] + b[1][2] + c[1][2]) < 0 ? -1 : 1;
}
// p, n, c, m: every corner's place, normal, color and what it is made of; i: the corners of each triangle
class PB {
  constructor(kind) { this.p = new Row(Float32Array); this.n = new Row(Float32Array); this.c = new Row(Float32Array); this.i = new Row(Uint32Array); this.m = null; this.ax = 0; if (kind) { this.m = new Row(Uint32Array); this.as(kind); } }
  // what is added from here on is made of this (KIND). Only a batch that was begun with a kind keeps track of it
  as(kind, rough) { const k = KIND[kind]; this.mk = (k[0] | Math.round((rough === undefined ? k[1] : rough) * 255) << 8 | Math.round(k[2] * 255) << 16) >>> 0; return this; }
  add(geom, m, col) { const g = geom.index ? geom : geom.bare || (geom.bare = share(geom, ['position', 'normal'])), P = g.attributes.position; this.put(P.array, g.attributes.normal.array, P.count, g.index.array, g.index.count, m, col); }
  put(P, N, n, I, t, m, col) {
    const e = m.elements, R = col.r, G = col.g, B = col.b, o = this.p.length / 3; _n3.getNormalMatrix(m); const k = _n3.elements;
    let j = this.p.more(n * 3); this.n.more(n * 3); this.c.more(n * 3); const p = this.p.a, q = this.n.a, c = this.c.a;
    for (let i = 0; i < n * 3; i += 3, j += 3) {
      const x = P[i], y = P[i + 1], z = P[i + 2]; p[j] = e[0] * x + e[4] * y + e[8] * z + e[12]; p[j + 1] = e[1] * x + e[5] * y + e[9] * z + e[13]; p[j + 2] = e[2] * x + e[6] * y + e[10] * z + e[14];
      const u = N[i], v = N[i + 1], w = N[i + 2], a = k[0] * u + k[3] * v + k[6] * w, b = k[1] * u + k[4] * v + k[7] * w, d = k[2] * u + k[5] * v + k[8] * w, l = 1 / (Math.sqrt(a * a + b * b + d * d) || 1); q[j] = a * l; q[j + 1] = b * l; q[j + 2] = d * l; c[j] = R; c[j + 1] = G; c[j + 2] = B;
    }
    if (this.m) { const i = this.m.more(n); this.m.a.fill((this.mk | this.ax << 24) >>> 0, i, i + n); }
    const i0 = this.i.more(t), ix = this.i.a; for (let i = 0; i < t; i++) ix[i0 + i] = o + I[i];
  }
  join(b, m) {                    // everything in another batch, put where the matrix says, keeping its colors and what it is made of
    const c0 = this.c.length, m0 = this.m ? this.m.length : 0; this.put(b.p.a, b.n.a, b.p.length / 3, b.i.a, b.i.length, m, C(0xffffff)); this.c.a.set(b.c.cut(), c0); if (this.m && b.m) this.m.a.set(b.m.cut(), m0);
  }
  // All of another batch just as it stands, so that the two are drawn as one. (v0, i0: where in this one the corners and the triangles of that one begin, for whoever keeps a note of where in it a thing is: 56_wreck.js.) Nothing can be added to that one after this
  take(b) {
    const n = b.p.length, t = b.i.length, v0 = b.v0 = this.p.length / 3, i0 = b.i0 = this.i.length; (this.guests || (this.guests = [])).push(b); if (!n) return this;
    for (const k of ['p', 'n', 'c']) { const o = this[k].more(n); this[k].a.set(b[k].a.subarray(0, n), o); } if (this.m) { const o = this.m.more(n / 3); this.m.a.set(b.m.a.subarray(0, n / 3), o); }
    this.i.more(t); const I = this.i.a, J = b.i.a; for (let k = 0; k < t; k++) I[i0 + k] = J[k] + v0; for (const r of [b.p, b.n, b.c, b.m, b.i]) if (r) { Row.give(r.a); r.a = null; } return this;
  }
  grain(m, w, h, d) { const e = m.elements, i = h >= w && h >= d ? 4 : w >= d ? 0 : 8, y = e[i + 1], L = Math.hypot(e[i], y, e[i + 2]) || 1; this.ax = Math.abs(y / L) > 0.8 ? 0 : 1 + Math.round((((Math.atan2(e[i], e[i + 2]) / Math.PI) % 1 + 1) % 1) * 253); }      // which way a plank's grain runs: along its longest side (0: upright, else its heading)
  box(x, y, z, w, h, d, ry, col, rx = 0, rz = 0) { const m = mtx(x, y, z, ry, w, h, d, rx, rz); if (this.m) this.grain(m, w, h, d); this.add(G.box, m, col); this.ax = 0; }              // centred
  rbox(x, y, z, w, h, d, ry, col, c = 0.02, rx = 0, rz = 0) { const m = mtx(x, y, z, ry, 1, 1, 1, rx, rz); if (this.m) this.grain(m, w, h, d); this.add(roundBox(w, h, d, c), m, col); this.ax = 0; }     // a box whose edges are rounded off
  cyl(x, y, z, r, h, col, rt) { this.add(rt === undefined ? G.cyl : taper(rt / r, 1), mtx(x, y + h / 2, z, 0, r, h, r), col); }   // base at y
  sph(x, y, z, r, col, sy = 1) { this.add(G.sph, mtx(x, y, z, 0, r, r * sy, r), col); }
  turn(x, y, z, prof, col, seg = 12, ry = 0) { this.add(lathe(prof, seg), mtx(x, y, z, ry), col); }      // something turned on a lathe: [[radius, height], ...] from the bottom up
  // a wire, a rope or a thin pole, for a batch of its own: it is never drawn thinner than a dot, however far off (wireMat, 18_solid.js), for which every corner tells its radius in millimeters
  wire(pts, r, col, seg = 3, metal = 0.5) {
    const k0 = this.m.length, R = i => Math.min(255, Math.round((Array.isArray(r) ? r[i] : r) * 1000)); this.pipe(pts, r, col, seg);
    for (let k = k0; k < this.m.length; k++) this.m.a[k] = (KIND.wire[0] | R(Math.floor((k - k0) / seg)) << 8 | Math.round(metal * 255) << 16) >>> 0;
  }
  // a round bar bent along a line of points
  pipe(pts, r, col, seg = 6) {
    const n = pts.length, dir = i => { const a = pts[Math.max(0, i - 1)], b = pts[Math.min(n - 1, i + 1)], d = [b[0] - a[0], b[1] - a[1], b[2] - a[2]], l = Math.hypot(d[0], d[1], d[2]) || 1; return [d[0] / l, d[1] / l, d[2] / l]; };
    const o = this.p.length / 3; let u = null; for (let i = 0; i < n; i++) {
      const t = dir(i); if (!u) u = Math.abs(t[1]) < 0.9 ? [0, 1, 0] : [1, 0, 0]; const k = u[0] * t[0] + u[1] * t[1] + u[2] * t[2]; u = [u[0] - t[0] * k, u[1] - t[1] * k, u[2] - t[2] * k]; const l = Math.hypot(u[0], u[1], u[2]) || 1; u = [u[0] / l, u[1] / l, u[2] / l];
      const v = [t[1] * u[2] - t[2] * u[1], t[2] * u[0] - t[0] * u[2], t[0] * u[1] - t[1] * u[0]], R = Array.isArray(r) ? r[i] : r, q = pts[i]; for (let j = 0; j < seg; j++) { const a = j / seg * 6.2831853, c = Math.cos(a), s = Math.sin(a), x = u[0] * c + v[0] * s, y = u[1] * c + v[1] * s, z = u[2] * c + v[2] * s; this.corner(q[0] + x * R, q[1] + y * R, q[2] + z * R, x, y, z, col); }
      if (i) for (let j = 0, a = o + (i - 1) * seg; j < seg; j++) { const k = (j + 1) % seg; this.face(a + j, a + k, a + seg + k); this.face(a + j, a + seg + k, a + seg + j); }
    }
  }
  // a body told by its level cuts, from the bottom up: [[x, y, z, half as wide, half as deep, how square (0: round)], ...]; lit as one smooth skin. A cut of no size closes it
  loft(R, col, seg = 10, turn = 0) {
    const n = R.length, nil = r => r[3] + r[4] < 1e-4, P = R.map(r => { const e = 1 - (r[5] || 0), L = []; for (let j = 0; j < seg; j++) { const a = turn + j / seg * 6.2831853, s = Math.sin(a), c = Math.cos(a); L.push([r[0] + r[3] * Math.sign(s) * Math.pow(Math.abs(s), e), r[1], r[2] + r[4] * Math.sign(c) * Math.pow(Math.abs(c), e)]); } return L; });
    const N = P.map((L, i) => L.map((q, j) => {
      if (nil(R[i])) return [0, i ? 1 : -1, 0]; const a = P[Math.max(0, i - 1)][j], b = P[Math.min(n - 1, i + 1)][j], c = L[(j + 1) % seg], d = L[(j + seg - 1) % seg], ux = b[0] - a[0], uy = b[1] - a[1], uz = b[2] - a[2], vx = c[0] - d[0], vy = c[1] - d[1], vz = c[2] - d[2];
      let x = uy * vz - uz * vy, y = uz * vx - ux * vz, z = ux * vy - uy * vx; const l = (Math.hypot(x, y, z) || 1) * (x * (q[0] - R[i][0]) + z * (q[2] - R[i][2]) < 0 ? -1 : 1); return [x / l, y / l, z / l]; }));
    this.net(P, N, col, true, (i, up) => !nil(R[up ? i + 1 : i]));
  }
  // a smooth skin over rows of points, every row as long as the others. mid: what it faces away from, a point or i -> a point; loop: each row closes round on itself
  sheet(R, col, mid, loop) {
    const n = R.length, m = R[0].length, M = typeof mid === 'function' ? mid : () => mid, d = (a, b) => [b[0] - a[0], b[1] - a[1], b[2] - a[2]];
    const N = R.map((L, i) => L.map((q, j) => {
      const u = d(R[Math.max(0, i - 1)][j], R[Math.min(n - 1, i + 1)][j]), v = loop ? d(L[(j + m - 1) % m], L[(j + 1) % m]) : d(L[Math.max(0, j - 1)], L[Math.min(m - 1, j + 1)]), c = M(i), o = [q[0] - c[0], q[1] - c[1], q[2] - c[2]];
      let x = u[1] * v[2] - u[2] * v[1], y = u[2] * v[0] - u[0] * v[2], z = u[0] * v[1] - u[1] * v[0], l = Math.hypot(x, y, z); if (l < 1e-9) { [x, y, z] = o; l = Math.hypot(x, y, z) || 1; } if (x * o[0] + y * o[1] + z * o[2] < 0) l = -l; return [x / l, y / l, z / l];
    }));
    this.net(R, N, col, loop);
  }
  // rows of points P with their normals N, joined up into triangles. on(i, up): whether the lower, or the upper, triangles between row i and the next are wanted (all of them, if left out)
  net(P, N, col, loop, on) {
    const o = this.p.length / 3, m = P[0].length, V = P.map((L, i) => L.map((q, j) => { const w = N[i][j]; this.corner(q[0], q[1], q[2], w[0], w[1], w[2], col); return [q, w, o + i * m + j]; })), T = (a, b, c) => { const f = facing(a, b, c); if (f > 0) this.face(a[2], b[2], c[2]); else if (f) this.face(a[2], c[2], b[2]); };
    for (let i = 0; i + 1 < P.length; i++) for (let j = 0; j < (loop ? m : m - 1); j++) { const k = (j + 1) % m, a = V[i][j], c = V[i + 1][k]; if (!on || on(i, 0)) T(a, V[i][k], c); if (!on || on(i, 1)) T(a, c, V[i + 1][j]); }
  }
  turned(a, b, c, col) { const f = facing(a, b, c); if (f > 0) this.smooth(a, b, c, col); else if (f) this.smooth(a, c, b, col); }      // (a triangle of such corners, the way round that agrees with its normals; nothing, if it has no size)
  corner(x, y, z, u, v, w, col) { const i = this.p.more(3); this.n.more(3); this.c.more(3); const p = this.p.a, n = this.n.a, c = this.c.a; p[i] = x; p[i + 1] = y; p[i + 2] = z; n[i] = u; n[i + 1] = v; n[i + 2] = w; c[i] = col.r; c[i + 1] = col.g; c[i + 2] = col.b; if (this.m) { const k = this.m.more(1); this.m.a[k] = (this.mk | this.ax << 24) >>> 0; } return i / 3; }      // a corner, and which way it faces -> its number
  face(a, b, c) { const i = this.i.more(3), I = this.i.a; I[i] = a; I[i + 1] = b; I[i + 2] = c; }      // a triangle, by the numbers of its corners
  smooth(a, b, c, col) { const V = q => this.corner(q[0][0], q[0][1], q[0][2], q[1][0], q[1][1], q[1][2], col), o = V(a); V(b); V(c); this.face(o, o + 1, o + 2); }     // a triangle of corners that each have a normal of their own: [point, normal]
  // flat ones
  flat(L, n, col) { const o = this.p.length / 3; for (const q of L) this.corner(q[0], q[1], q[2], n[0], n[1], n[2], col); for (let k = 2; k < L.length; k++) this.face(o, o + k - 1, o + k); }
  tri(a, b, c, col) { this.flat([a, b, c], normalOf(a, b, c), col); }
  quad(a, b, c, d, col) { const n = normalOf(a, b, c), k = normalOf(a, c, d); if (n[0] * k[0] + n[1] * k[1] + n[2] * k[2] > 0.99999) this.flat([a, b, c, d], n, col); else { this.flat([a, b, c], n, col); this.flat([a, c, d], k, col); } }
  // a moulding run round a building (P: its corners), mitred at the corners. prof: [[how far out, height], ...] from the bottom up; on(i): whether it runs along wall i (all of them, if left out)
  ring(P, prof, col, on) {
    const n = P.length, N = [], M = []; for (let i = 0; i < n; i++) { const a = P[i], b = P[(i + 1) % n], L = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1; N.push([(b[1] - a[1]) / L, -(b[0] - a[0]) / L, L]); }
    for (let i = 0; i < n; i++) { const p = N[(i + n - 1) % n], q = N[i], k = Math.max(0.35, 1 + p[0] * q[0] + p[1] * q[1]); M.push([(p[0] + q[0]) / k, (p[1] + q[1]) / k]); }
    for (let i = 0; i < n; i++) {
      if (N[i][2] < 0.05 || on && !on(i)) continue; const j = (i + 1) % n, a = P[i], b = P[j], ma = !on || on((i + n - 1) % n) ? M[i] : N[i], mb = !on || on(j) ? M[j] : N[i], A = q => [a[0] + ma[0] * q[0], q[1], a[1] + ma[1] * q[0]], B = q => [b[0] + mb[0] * q[0], q[1], b[1] + mb[1] * q[0]];
      if (this.m) this.ax = 1 + Math.round((((Math.atan2(b[0] - a[0], b[1] - a[1]) / Math.PI) % 1 + 1) % 1) * 253);
      for (let k = 0; k < prof.length - 1; k++) this.quad(A(prof[k]), A(prof[k + 1]), B(prof[k + 1]), B(prof[k]), col);
      if (ma === N[i]) for (let k = 1; k < prof.length - 1; k++) this.tri(A(prof[0]), A(prof[k + 1]), A(prof[k]), col); if (mb === N[i]) for (let k = 1; k < prof.length - 1; k++) this.tri(B(prof[0]), B(prof[k]), B(prof[k + 1]), col);
      this.ax = 0;
    }
  }
  // as something to draw; for what is still to be worked on, with every triangle's corners written out one after another
  geom(shared) {
    const g = new THREE.BufferGeometry(), I = this.i.a, n = this.i.length, m = this.m && new Uint8Array(this.m.a.buffer), A = [['position', this.p.a, 3], ['normal', this.n.a, 3], ['color', this.c.a, 3]]; if (m) A.push(['mt', m, 4]);
    for (const [k, a, s] of A) { let b; if (shared) b = a.slice(0, this.p.length / 3 * s); else { b = new a.constructor(n * s); for (let i = 0, o = 0; i < n; i++) for (let j = 0, q = I[i] * s; j < s; j++) b[o++] = a[q + j]; } g.setAttribute(k, new THREE.BufferAttribute(b, s)); }
    if (shared) g.setIndex(new THREE.BufferAttribute(this.p.length < 65536 * 3 ? new Uint16Array(I.subarray(0, n)) : this.i.cut(), 1)); return g;
  }
  mesh(mat, o = {}) {
    if (!this.p.length) return null; const g = this.geom(true); if (o.sq) { slim(g); for (const r of [this.p, this.n, this.c, this.m, this.i]) if (r) { Row.give(r.a); r.a = null; } this.made = bySquare(g, mat, o); for (const b of this.guests || []) b.made = this.made; return this.made; }      // (a big batch lets go of its own copy: nothing can be added to it after that)
    const m = new THREE.Mesh(g, mat); m.castShadow = o.cast !== false; m.receiveShadow = o.receive !== false; (o.parent || world).add(m); this.made = m; return m;
  }
}
// The same corners in two thirds of the room on the graphics card: which way they face in a byte for each axis, their colors in two bytes each. (For the big batches of a town, which come to hundreds of megabytes. How the colors are read: at the renderer, above)
function slim(g) {
  const N = g.attributes.normal, K = g.attributes.color; if (N && N.array instanceof Float32Array) { const n = N.count, a = N.array, b = new Int8Array(n * 4); for (let i = 0; i < n; i++) for (let k = 0; k < 3; k++) b[i * 4 + k] = Math.round(a[i * 3 + k] * 127); g.setAttribute('normal', new THREE.BufferAttribute(b, 4, true)); }
  if (K && K.array instanceof Float32Array) { const n = K.count, a = K.array, b = new Uint16Array(n * 4); for (let i = 0; i < n; i++) for (let k = 0; k < 3; k++) { const v = a[i * 3 + k]; b[i * 4 + k] = v <= 0 ? 0 : v >= 1 ? 65535 : v * 65535 + 0.5; } g.setAttribute('color', new THREE.InterleavedBufferAttribute(new THREE.InterleavedBuffer(b, 4), 3, 0, true)); }
  return g;
}
// A box with its edges rounded off: narrow slanting faces along the edges, lit as if they were round
function roundBox(w, h, d, c) {
  c = Math.min(c, w * 0.45, h * 0.45, d * 0.45); const key = 'b' + Math.round(w * 500) + '_' + Math.round(h * 500) + '_' + Math.round(d * 500) + '_' + Math.round(c * 2000); if (G.cache[key]) return G.cache[key];
  const p = [], n = [], H = [w / 2, h / 2, d / 2], V = (s, k) => { const q = [0, 1, 2].map(i => s[i] * (H[i] - (i === k ? 0 : c))), m = [0, 0, 0]; m[k] = s[k]; return [q, m]; };
  const tri = (a, b, e) => { const u = [0, 1, 2].map(i => b[0][i] - a[0][i]), v = [0, 1, 2].map(i => e[0][i] - a[0][i]), x = [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]], o = a[0][0] + b[0][0] + e[0][0], y = a[0][1] + b[0][1] + e[0][1], z = a[0][2] + b[0][2] + e[0][2]; for (const q of x[0] * o + x[1] * y + x[2] * z > 0 ? [a, b, e] : [a, e, b]) { p.push(...q[0]); n.push(...q[1]); } }, quad = (a, b, e, f) => { tri(a, b, e); tri(a, e, f); };
  for (let k = 0; k < 3; k++) { const i = (k + 1) % 3, j = (k + 2) % 3, S = (a, b, e) => { const s = [0, 0, 0]; s[k] = a; s[i] = b; s[j] = e; return s; };
    for (const a of [-1, 1]) quad(V(S(a, -1, -1), k), V(S(a, 1, -1), k), V(S(a, 1, 1), k), V(S(a, -1, 1), k));
    for (const a of [-1, 1]) for (const b of [-1, 1]) quad(V(S(a, b, -1), k), V(S(a, b, 1), k), V(S(a, b, 1), i), V(S(a, b, -1), i)); }
  for (const a of [-1, 1]) for (const b of [-1, 1]) for (const e of [-1, 1]) tri(V([a, b, e], 0), V([a, b, e], 1), V([a, b, e], 2));
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(n, 3)); return G.cache[key] = g;
}
// Something turned on a lathe. Where the outline bends sharply there is an edge; elsewhere it is lit as one smooth curve
function lathe(prof, seg = 12) {
  const key = 'l' + seg + JSON.stringify(prof); if (G.cache[key]) return G.cache[key]; const n = prof.length, sn = []; for (let i = 0; i < n - 1; i++) { const a = prof[i], b = prof[i + 1], x = b[1] - a[1], y = a[0] - b[0], l = Math.hypot(x, y) || 1; sn.push([x / l, y / l]); }
  const nor = (i, k) => { const o = sn[i + (k ? 1 : -1)], s = sn[i]; if (!o || o[0] * s[0] + o[1] * s[1] < 0.72) return s; const x = o[0] + s[0], y = o[1] + s[1], l = Math.hypot(x, y) || 1; return [x / l, y / l]; };
  const p = [], q = []; for (let i = 0; i < n - 1; i++) { const a = prof[i], b = prof[i + 1], na = nor(i, 0), nb = nor(i, 1); for (let j = 0; j < seg; j++) { const s = j / seg * 6.2831853, t = (j + 1) / seg * 6.2831853, V = (P, N, w) => { p.push(Math.sin(w) * P[0], P[1], Math.cos(w) * P[0]); q.push(Math.sin(w) * N[0], N[1], Math.cos(w) * N[0]); };
    if (a[0] > 1e-4) { V(a, na, s); V(a, na, t); V(b, nb, t); } if (b[0] > 1e-4) { V(a, na, s); V(b, nb, t); V(b, nb, s); } } }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(q, 3)); return G.cache[key] = g;
}
// A merged batch as one mesh for each map square it reaches into (o.sq: the town's Squares; o.cell: how wide a square is), all reading the same corners:
// what is out of sight, or farther off than o.far, is not drawn. What it gives back stands for the whole batch (56_wreck.js takes parts out of it)
// (o.dull: left out of the street that windows and wet roads mirror: 21_around.js)
const SMALL = [];      // (o.small: made of such small things that they would not show in the sun's coarse shadow map: 20_environment.js leaves these out of it)
function bySquare(geom, mat, o) {
  const P = geom.attributes.position.array, I = geom.index ? geom.index.array : null, n = (I ? I.length : P.length / 3) / 3 | 0, cell = o.cell || 96, of = new Uint16Array(n), by = new Map(), S = []; let last = NaN, q = null;      // of: which of the squares (S) a triangle is in; most often the same one as the triangle before it
  for (let i = 0; i < n; i++) { const j = i * 3, a = (I ? I[j] : j) * 3, b = (I ? I[j + 1] : j + 1) * 3, c = (I ? I[j + 2] : j + 2) * 3, k = Math.floor((P[a] + P[b] + P[c]) / 3 / cell) * 4096 + Math.floor((P[a + 2] + P[b + 2] + P[c + 2]) / 3 / cell); if (k !== last) { last = k; q = by.get(k); if (!q) { by.set(k, q = { n: 0, of: S.length }); S.push(q); } } of[i] = q.of; q.n++; }
  for (const q of S) { q.a = new Uint32Array(q.n * 3); q.n = 0; } for (let i = 0; i < n; i++) { const q = S[of[i]], a = q.a, j = i * 3, m = q.n; a[m] = I ? I[j] : j; a[m + 1] = I ? I[j + 1] : j + 1; a[m + 2] = I ? I[j + 2] : j + 2; q.n = m + 3; }
  for (const q of S) {
    const g = new THREE.BufferGeometry(), B = [1e9, 1e9, 1e9, -1e9, -1e9, -1e9]; for (const k in geom.attributes) g.setAttribute(k, geom.attributes[k]); g.setIndex(new THREE.BufferAttribute(q.a, 1));
    for (let j = 0, a = q.a, e = a.length; j < e; j++) for (let i = a[j] * 3, k = 0; k < 3; k++) { const v = P[i + k]; if (v < B[k]) B[k] = v; if (v > B[k + 3]) B[k + 3] = v; } g.boundingBox = new THREE.Box3(new THREE.Vector3(B[0], B[1], B[2]), new THREE.Vector3(B[3], B[4], B[5])); g.boundingSphere = g.boundingBox.getBoundingSphere(new THREE.Sphere());
    const m = new THREE.Mesh(g, mat); m.castShadow = o.cast !== false; m.receiveShadow = o.receive !== false; if (o.order) m.renderOrder = o.order; if (o.small) SMALL.push(m); if (o.dull) m.userData.around = 1; (o.parent || world).add(m); o.sq.part(m, o.far);
  }
  return { geometry: geom, material: mat };
}
const COL = {}; const col = hex => COL[hex] || (COL[hex] = C(hex));

// ----------------------------------------------------------------------------- instances drawn only where the camera can see them
// A town has thousands of trees and parked cars. Each kind is one InstancedMesh for the whole town, with its instances kept in blocks
// by map square. Before a frame is drawn, the blocks of the squares in view (or close by: their shadows may reach into view) are packed
// to the front of the instance buffers and the count is cut to match, so the rest never reaches the graphics card. (What throws no shadow is drawn only for the squares in view.)
// at: the group its things are in, if that is not a town's (which lies at 0, 0) but one that is moved about, such as that of a road between two towns (88_roadside.js)
class Squares {
  constructor(cell = 140, at = null) { this.at = at; this.cell = cell; this.sq = new Map(); this.sets = []; this.fr = new THREE.Frustum(); this.pm = new THREE.Matrix4(); this.inv = new THREE.Matrix4(); this.sp = new THREE.Sphere(); this.drawn = 0; this.all = 0; this.parts = []; this.hide = null; this.town = false; this.shades = true; }     // (parts: meshes of merged batches, one to a square: bySquare; at: the group all of it is in, if that is moved about; hide(square or part): true for what is not to be seen at all; town: it is a town's, and may be hidden by what stands along the road out of it: Squares.veil)
  // meshes: InstancedMeshes that show the same instances (a car's paint, trim and glass); inst: [{ m: Matrix4, x, z, c: Color }]; tinted: the one mesh
  // among them that takes each instance's colour; far and near: the set is drawn only for squares no farther than far metres and no nearer than near
  // (so a detailed set up close can hand over to a plain one of the same things farther off). each: 1: in the squares at its far end every instance is told by its own distance, 2: in those at its near end
  // (for models that are too heavy to draw a square full of them for the sake of one)
  add(meshes, inst, tinted, far = 1e9, near = -1e9, each = 0) {
    const by = new Map(), n = inst.length;
    for (const it of inst) { const i = Math.floor(it.x / this.cell), j = Math.floor(it.z / this.cell), k = i + ',' + j; (by.get(k) || by.set(k, []).get(k)).push(it); if (!this.sq.has(k)) this.sq.set(k, { x: (i + 0.5) * this.cell, z: (j + 0.5) * this.cell, on: true, seen: true, d: 0, box: new THREE.Box3(), sp: new THREE.Sphere() }); }
    const M = new THREE.InstancedBufferAttribute(new Float32Array(n * 16), 16), K = tinted ? new THREE.InstancedBufferAttribute(new Float32Array(n * 3), 3) : null, blocks = [];
    M.setUsage(THREE.DynamicDrawUsage); if (K) K.setUsage(THREE.DynamicDrawUsage);
    const B = new THREE.Box3(), one = new THREE.Box3(); for (const m of meshes) { if (!m.geometry.boundingBox) m.geometry.computeBoundingBox(); B.union(m.geometry.boundingBox); }
    const set = { meshes, M, K, blocks, far, near, each, was: null, n, B, shade: meshes.some(m => m.castShadow), cast: meshes.filter(m => m.castShadow) };
    for (const [k, list] of by) { const mat = new Float32Array(list.length * 16), colr = K ? new Float32Array(list.length * 3) : null, b = { sq: this.sq.get(k), n: list.length, mat, colr }; list.forEach((it, i) => { it.m.toArray(mat, i * 16); if (near < 0) b.sq.box.union(one.copy(B).applyMatrix4(it.m)); if (colr) it.c.toArray(colr, i * 3); (it.at || (it.at = [])).push(set, b, i); }); blocks.push(b); }   // (at: where each instance is kept, for put)
    for (const b of blocks) b.sq.box.getBoundingSphere(b.sq.sp); for (const m of meshes) { m.instanceMatrix = M; m.frustumCulled = false; } if (K) tinted.instanceColor = K;
    set.was = new Uint8Array(blocks.length).fill(2); this.sets.push(set); if (near < 0) this.all += n;
  }
  part(m, far) { const b = m.geometry.boundingBox; if (far) m.userData.far = far; this.parts.push({ m, x: (b.min.x + b.max.x) / 2, z: (b.min.z + b.max.z) / 2, r: Math.hypot(b.max.x - b.min.x, b.max.z - b.min.z) / 2, top: b.max.y, far: far || 1e9, cast: m.castShadow }); return m; }      // a mesh that is drawn as a whole
  put(it, m) { const a = it.at || []; for (let k = 0; k < a.length; k += 3) { m.toArray(a[k + 1].mat, a[k + 2] * 16); a[k].was.fill(2); if (m.elements[5] && a[k].near < 0) { const q = a[k + 1].sq; q.box.union(new THREE.Box3().copy(a[k].B).applyMatrix4(m)).getBoundingSphere(q.sp); } } }   // one instance drawn somewhere else from now on (or, with a matrix that scales it to nothing, not at all), in every set it is in
  update(cam, near = 110, pad = 28) {
    if (this.due) this.due();       // (what waits to be put in before anything is drawn: 43_flora.js)
    cam.updateMatrixWorld(); this.fr.setFromProjectionMatrix(this.pm.multiplyMatrices(cam.projectionMatrix, this.inv.copy(cam.matrixWorld).invert()));
    const rr = this.cell * 0.7072, r = rr + pad, ox = this.at ? this.at.position.x : 0, oz = this.at ? this.at.position.z : 0, sp = this.sp, V = this.town ? Squares.veil : null, veil = V && V.look(cam) ? V.hides : null;   // rr: from the middle of a square to its corner
    const shades = !(veil && V.deep); if (shades !== this.shades) { this.shades = shades; for (const S of this.sets) for (const m of S.cast) m.castShadow = shades; for (const p of this.parts) if (p.cast) p.m.castShadow = shades; }      // (deep in the woods outside a town no shadow of anything in it falls where it could be seen)
    const no = this.hide; for (const s of this.sq.values()) {       // the town is mirrored: scene x = -east
      const x = ox - s.sp.center.x, z = oz + s.sp.center.z, ok = !(no && no(s)); s.d = Math.hypot(ox - s.x - cam.position.x, oz + s.z - cam.position.z); sp.center.set(x, s.sp.center.y, z); sp.radius = s.sp.radius + 1.5;
      s.seen = ok && this.fr.intersectsSphere(sp); const v = s.seen && veil && veil(x, z, sp.radius, s.box.max.y); s.on = ok && (s.d < near + r || s.seen) && !v; if (v) s.seen = false;
    }
    let drawn = 0; const px = cam.position.x, pz = cam.position.z, K = [0.45, 0.6, 0.75, 0.9, 1][clamp(POST.Q.level, 0, 4)], went = !this.last || K !== this.last[2] || Math.abs(px - this.last[0]) + Math.abs(pz - this.last[1]) > 1.5; if (went) this.last = [px, pz, K];      // (on a slow machine the simpler models take over nearer by: 12_render.js)
    for (const S of this.sets) {
      const F = S.far * K, N = S.near * K, lo = S.each === 2 ? N - rr : N + rr; let same = true, some = false;      // (was: 0 not drawn, 1 all of it, 3 one by one, 2 to be packed anew)
      for (let i = 0; i < S.blocks.length; i++) { const b = S.blocks[i], d = b.sq.d, v = (S.shade ? b.sq.on : b.sq.seen) && d < F + rr && d >= lo ? S.each === 1 && d > F - rr || S.each === 2 && d < N + rr ? 3 : 1 : 0; if (v !== S.was[i]) { S.was[i] = v; same = false; } if (v === 3) some = true; }
      if (!same || some && went) {
        let n = 0; for (let i = 0; i < S.blocks.length; i++) {
          const b = S.blocks[i], w = S.was[i]; if (!w) continue; if (w === 1) { S.M.array.set(b.mat, n * 16); if (S.K) S.K.array.set(b.colr, n * 3); n += b.n; continue; }
          for (let j = 0; j < b.n; j++) { const d = Math.hypot(ox - b.mat[j * 16 + 12] - px, oz + b.mat[j * 16 + 14] - pz); if (S.each === 1 ? d >= F : d < N) continue; S.M.array.set(b.mat.subarray(j * 16, j * 16 + 16), n * 16); if (S.K) S.K.array.set(b.colr.subarray(j * 3, j * 3 + 3), n * 3); n++; }
        }
        S.M.updateRange.count = n * 16; S.M.needsUpdate = n > 0; if (S.K) { S.K.updateRange.count = n * 3; S.K.needsUpdate = n > 0; } for (const m of S.meshes) { m.count = n; m.visible = n > 0; } S.n = n;
      }
      if (S.near < 0) drawn += S.n;
    }
    this.drawn = drawn; for (const p of this.parts) { const x = ox - p.x, z = oz + p.z; p.m.visible = Math.hypot(x - cam.position.x, z - cam.position.z) - p.r < p.far * K && !(no && no(p)) && !(veil && veil(x, z, p.r, p.top)); }
  }
}
// Another view that is taken of the town in the same picture (the street in a shop window: 87_inside_front.js): cars and people that are seen in it are drawn although the camera itself does not see them
const ALSO = { fr: null, sees(x, y, z, r) { for (const p of this.fr.planes) if (x * p.normal.x + y * p.normal.y + z * p.normal.z + p.constant < -r) return false; return true; } };
// what hides a town from somebody on the road out of it (88_skyline.js): look(camera) -> whether anything does from there; deep: whether it does so nearly all round; hides(x, z, r, top): whether all that stands within r of (x, z), in the scene's coordinates, and is no higher than top is out of sight
Squares.veil = null;

const NIGHT = { on: false, hooks: [], sleep: false };   // things that react to time of day register here; sleep keeps the player's car dark
// The town's lights can come on as a ragged ring spreading out from a point: x, z, how far the ring has reached, how ragged
// its edge is. In normal running the ring is far past everything and this changes nothing.
const LIT = { value: new THREE.Vector4(0, 0, 1e6, 0) };
function litWave(mat, o = {}) {
  const prev = mat.onBeforeCompile, alpha = !!o.alpha, flash = (o.flash || 0).toFixed(2), cells = (o.cells || 0).toFixed(2);
  const at = alpha ? (mat.isPointsMaterial ? '#include <map_particle_fragment>' : '#include <map_fragment>') : '#include <emissivemap_fragment>';
  mat.onBeforeCompile = (sh, r) => {
    prev.call(mat, sh, r);
    sh.uniforms.uLit = LIT;
    sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vLitP;')
      .replace('#include <begin_vertex>', '#include <begin_vertex>\nvec4 litW = vec4( transformed, 1.0 );\n#ifdef USE_INSTANCING\n litW = instanceMatrix * litW;\n#endif\nvLitP = ( modelMatrix * litW ).xyz;');
    sh.fragmentShader = sh.fragmentShader.replace('#include <common>', `#include <common>
uniform vec4 uLit;
varying vec3 vLitP;
float litK() {
 float f = 0.5 + 0.5 * sin( vLitP.x * 0.043 + 2.0 * sin( vLitP.z * 0.029 ) ) * cos( vLitP.z * 0.047 + 1.7 * sin( vLitP.x * 0.021 ) );
 vec3 c = floor( vec3( vLitP.x / 6.0, vLitP.y / 3.2, vLitP.z / 6.0 ) );
 f += ${cells} * fract( sin( dot( c, vec3( 12.9898, 78.233, 37.719 ) ) ) * 43758.5453 );
 float x = uLit.z - distance( vLitP.xz, uLit.xy ) - uLit.w * f;
 return smoothstep( 0.0, 18.0, x ) * ( 1.0 + ${flash} * exp( - max( x, 0.0 ) / 50.0 ) );
}`).replace(at, at + (alpha ? '\ndiffuseColor.a *= litK();' : '\ntotalEmissiveRadiance *= litK();'));
  };
  mat.customProgramCacheKey = () => 'lit|' + alpha + '|' + flash + '|' + cells + '|' + prev.toString();
  mat.needsUpdate = true;
}
