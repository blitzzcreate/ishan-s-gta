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
const renderer = new THREE.WebGLRenderer({ antialias: true, powerPreference: 'high-performance' });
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
function makeVNoise(seed) {
  const r = mulberry(seed), N = 256, tab = new Float32Array(N * N); for (let i = 0; i < N * N; i++) tab[i] = r();
  return function (x, y, period) {
    const xi = Math.floor(x), yi = Math.floor(y), fx = x - xi, fy = y - yi, sx = fx * fx * (3 - 2 * fx), sy = fy * fy * (3 - 2 * fy);
    const x0 = ((xi % period) + period) % period, x1 = (x0 + 1) % period, y0 = ((yi % period) + period) % period, y1 = (y0 + 1) % period;
    const a = tab[y0 * N + x0], b = tab[y0 * N + x1], c = tab[y1 * N + x0], d = tab[y1 * N + x1];
    return a + (b - a) * sx + (c - a) * sy + (a - b - c + d) * sx * sy;
  };
}
function fbm(n, x, y, oct, period) { let v = 0, a = 0.5, f = 1, s = 0; for (let o = 0; o < oct; o++) { v += a * n(x * f, y * f, period * f); s += a; a *= 0.5; f *= 2; } return v / s; }
function pixelTex(S, fn, o = {}) {
  const c = mkCanvas(S, S), g = c.getContext('2d'), im = g.createImageData(S, S), d = im.data; let i = 0;
  for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) { const v = fn(x, y); d[i++] = v[0]; d[i++] = v[1]; d[i++] = v[2]; d[i++] = v.length > 3 ? v[3] : 255; }
  g.putImageData(im, 0, 0); if (o.post) o.post(g, S);
  if (o.raw) return c;
  return texFrom(c, o);
}
const nzA = makeVNoise(11), nzB = makeVNoise(23), nzC = makeVNoise(37);
const TX = {};
{
  let pr = mulberry(5);
  TX.asphalt = pixelTex(512, (x, y) => { const n = fbm(nzA, x / 64, y / 64, 4, 8), s = pr(); let g = 46 + n * 30 + (s - 0.5) * 22; if (s > 0.988) g += 44; else if (s < 0.03) g -= 14; return [g, g, g * 1.04]; }, {
    repeat: true, post(g, S) {
      const r = mulberry(77); g.lineCap = 'round';
      for (let k = 0; k < 8; k++) { let x = r() * S, y = r() * S, a = r() * 6.28; g.strokeStyle = 'rgba(16,16,18,' + (0.3 + r() * 0.3) + ')'; g.lineWidth = 0.8 + r() * 1.0; g.beginPath(); g.moveTo(x, y); for (let i = 0; i < 36; i++) { a += (r() - 0.5) * 0.9; x += Math.cos(a) * 7; y += Math.sin(a) * 7; g.lineTo(x, y); } g.stroke(); }
    }
  });
  pr = mulberry(6);
  TX.concrete = pixelTex(512, (x, y) => { const n = fbm(nzB, x / 64, y / 64, 4, 8), s = pr(); const g = 168 + n * 30 + (s - 0.5) * 18 - (s > 0.992 ? 30 : 0); return [g + 5, g + 3, g - 4]; }, { repeat: true });
  pr = mulberry(7);
  TX.paver = pixelTex(512, (x, y) => {
    const cy = Math.floor(y / 32), ox = (cy % 2) * 32, bx = Math.floor((x + ox) / 64) % 8, s = pr();
    const tone = 150 + ((bx * 7 + cy * 13) * 2654435761 >>> 24) / 255 * 46; const jx = (x + ox) % 64, jy = y % 32; const joint = (jx < 2 || jy < 2) ? -42 : 0;
    const g = tone + joint + (s - 0.5) * 18; return [g + 6, g + 2, g - 6];
  }, { repeat: true });
  pr = mulberry(8);
  TX.grass = pixelTex(512, (x, y) => {
    const n = fbm(nzC, x / 32, y / 32, 4, 16), m = fbm(nzA, x / 128 + 9, y / 128 + 3, 3, 4), s = pr(); const k = 0.8 + n * 0.26 + (s - 0.5) * 0.3 + (m - 0.5) * 0.22;
    const dry = clamp((m - 0.5) * 1.6, 0, 0.4); return [(66 + dry * 46) * k, (97 + dry * 14) * k, (48 + dry * 6) * k];
  }, { repeat: true });
  pr = mulberry(9);
  TX.gravel = pixelTex(256, (x, y) => { const s = pr(), n = fbm(nzB, x / 32, y / 32, 3, 8); const g = 132 + n * 40 + (s - 0.5) * 60; return [g + 12, g + 4, g - 14]; }, { repeat: true });
  pr = mulberry(10);
  TX.sand = pixelTex(256, (x, y) => { const s = pr(), n = fbm(nzC, x / 32, y / 32, 3, 8); const g = 186 + n * 30 + (s - 0.5) * 22; return [g + 14, g + 4, g - 26]; }, { repeat: true });
  pr = mulberry(12);
  TX.dirt = pixelTex(256, (x, y) => { const s = pr(), n = fbm(nzA, x / 32, y / 32, 4, 8); const g = 96 + n * 50 + (s - 0.5) * 26; return [g + 16, g + 2, g - 16]; }, { repeat: true });
  pr = mulberry(13);
  TX.roof = pixelTex(256, (x, y) => { const s = pr(), n = fbm(nzB, x / 64, y / 64, 3, 4); const g = 150 + n * 60 + (s - 0.5) * 34; return [g, g, g]; }, { repeat: true });
  pr = mulberry(14);
  TX.shingle = pixelTex(256, (x, y) => { const row = Math.floor(y / 16), ox = (row % 2) * 16, jx = (x + ox) % 32, s = pr(); const tone = 120 + (((Math.floor((x + ox) / 32) * 31 + row * 17) * 2654435761 >>> 24) / 255) * 50; const g = tone + (s - 0.5) * 26 - (jx < 1 ? 30 : 0) - ((y % 16) < 2 ? 46 : 0); return [g, g, g]; }, { repeat: true });
  pr = mulberry(15);
  TX.wood = pixelTex(256, (x, y) => { const pl = Math.floor(x / 32), s = pr(); const tone = 118 + ((pl * 2654435761 >>> 24) / 255) * 34 + fbm(nzA, x / 8, y / 96, 3, 8) * 26; const g = tone + (s - 0.5) * 12 - ((x % 32) < 2 ? 55 : 0); return [g + 18, g, g - 26]; }, { repeat: true });
  pr = mulberry(16);
  TX.rock = pixelTex(256, (x, y) => { const s = pr(), n = fbm(nzC, x / 32, y / 32, 4, 8), m = fbm(nzB, x / 16, y / 16, 2, 16); const g = 78 + n * 70 + (m > 0.62 ? -30 : 0) + (s - 0.5) * 22; return [g + 2, g, g - 4]; }, { repeat: true });
  pr = mulberry(17);
  TX.leaf = pixelTex(128, (x, y) => { const s = pr(), n = fbm(nzA, x / 16, y / 16, 3, 8); const k = 0.62 + n * 0.5 + (s - 0.5) * 0.4; return [215 * k, 235 * k, 205 * k]; }, { repeat: true });
  // worn paint: alpha holes
  pr = mulberry(18);
  TX.paint = pixelTex(256, (x, y) => { const s = pr(), n = fbm(nzB, x / 32, y / 32, 4, 8); const a = (n > 0.69 || s > 0.965) ? 0 : 255; const g = 236 + (s - 0.5) * 22; return [g, g, g, a]; }, { repeat: true });
  // water normal map (tileable)
  const H = (u, v) => fbm(nzC, u * 6, v * 6, 3, 6) * 1.0 + fbm(nzB, u * 14 + 3, v * 14 + 7, 2, 14) * 0.3;
  TX.waterN = pixelTex(512, (x, y) => { const u = x / 512, v = y / 512, e = 1 / 512; const dx = (H(u + e, v) - H(u - e, v)) * 22, dy = (H(u, v + e) - H(u, v - e)) * 22; const l = Math.hypot(dx, dy, 1); return [(-dx / l * 0.5 + 0.5) * 255, (-dy / l * 0.5 + 0.5) * 255, (1 / l * 0.5 + 0.5) * 255]; }, { repeat: true, srgb: false });
}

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

// textured quads: corners are given as seen by a viewer on the front side (left/right, bottom/top)
class QB {
  constructor() { this.p = []; this.u = []; this.n = []; this.count = 0; }
  quad(LB, RB, RT, LT, uv, n) {
    const P = this.p, U = this.u, N = this.n; const [u0, v0, u1, v1] = uv;
    P.push(LB[0], LB[1], LB[2], RT[0], RT[1], RT[2], RB[0], RB[1], RB[2], LB[0], LB[1], LB[2], LT[0], LT[1], LT[2], RT[0], RT[1], RT[2]);
    U.push(u0, v0, u1, v1, u1, v0, u0, v0, u0, v1, u1, v1);
    for (let i = 0; i < 6; i++) N.push(n[0], n[1], n[2]); this.count++;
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
  geom() { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(this.p, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(this.u, 2)); g.setAttribute('normal', new THREE.Float32BufferAttribute(this.n, 3)); return g; }
  mesh(mat, o = {}) { if (!this.count) return null; const m = new THREE.Mesh(this.geom(), mat); m.receiveShadow = o.receive !== false; m.castShadow = !!o.cast; if (o.order) m.renderOrder = o.order; (o.parent || world).add(m); this.made = m; return m; }   // (made: kept, so that a part of it can be taken out later: 56_wreck.js)
}

// vertex-coloured solid geometry merged into one mesh
const G = {
  box: new THREE.BoxGeometry(1, 1, 1).toNonIndexed(), cyl: new THREE.CylinderGeometry(1, 1, 1, 10).toNonIndexed(), cyl6: new THREE.CylinderGeometry(1, 1, 1, 6).toNonIndexed(),
  sph: new THREE.SphereGeometry(1, 12, 8).toNonIndexed(), cone: new THREE.ConeGeometry(1, 1, 10).toNonIndexed(), cache: {}
};
function taper(rt, rb, seg = 10) { const k = rt + '_' + rb + '_' + seg; return G.cache[k] || (G.cache[k] = new THREE.CylinderGeometry(rt, rb, 1, seg).toNonIndexed()); }
const _e = new THREE.Euler(0, 0, 0, 'YXZ'), _q = new THREE.Quaternion(), _v = new THREE.Vector3(), _s = new THREE.Vector3(), _n3 = new THREE.Matrix3(), _vv = new THREE.Vector3();
function mtx(x, y, z, ry = 0, sx = 1, sy = 1, sz = 1, rx = 0, rz = 0) { _e.set(rx, ry, rz, 'YXZ'); _q.setFromEuler(_e); return new THREE.Matrix4().compose(_v.set(x, y, z), _q, _s.set(sx, sy, sz)); }
class PB {
  constructor() { this.p = []; this.n = []; this.c = []; }
  add(geom, m, col) {
    const pos = geom.attributes.position, nor = geom.attributes.normal; _n3.getNormalMatrix(m);
    for (let i = 0; i < pos.count; i++) {
      _vv.fromBufferAttribute(pos, i).applyMatrix4(m); this.p.push(_vv.x, _vv.y, _vv.z);
      _vv.fromBufferAttribute(nor, i).applyMatrix3(_n3).normalize(); this.n.push(_vv.x, _vv.y, _vv.z); this.c.push(col.r, col.g, col.b);
    }
  }
  box(x, y, z, w, h, d, ry, col, rx = 0, rz = 0) { this.add(G.box, mtx(x, y, z, ry, w, h, d, rx, rz), col); }              // centred
  cyl(x, y, z, r, h, col, rt) { this.add(rt === undefined ? G.cyl : taper(rt / r, 1), mtx(x, y + h / 2, z, 0, r, h, r), col); }   // base at y
  sph(x, y, z, r, col, sy = 1) { this.add(G.sph, mtx(x, y, z, 0, r, r * sy, r), col); }
  tri(a, b, c, col) { const ux = b[0] - a[0], uy = b[1] - a[1], uz = b[2] - a[2], vx = c[0] - a[0], vy = c[1] - a[1], vz = c[2] - a[2]; let nx = uy * vz - uz * vy, ny = uz * vx - ux * vz, nz = ux * vy - uy * vx; const l = Math.hypot(nx, ny, nz) || 1; nx /= l; ny /= l; nz /= l; for (const q of [a, b, c]) { this.p.push(q[0], q[1], q[2]); this.n.push(nx, ny, nz); this.c.push(col.r, col.g, col.b); } }
  quad(a, b, c, d, col) { this.tri(a, b, c, col); this.tri(a, c, d, col); }
  geom() { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(this.p, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(this.n, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(this.c, 3)); return g; }
  mesh(mat, o = {}) { if (!this.p.length) return null; const m = new THREE.Mesh(this.geom(), mat); m.castShadow = o.cast !== false; m.receiveShadow = o.receive !== false; (o.parent || world).add(m); this.made = m; return m; }
}
const COL = {}; const col = hex => COL[hex] || (COL[hex] = C(hex));

// ----------------------------------------------------------------------------- instances drawn only where the camera can see them
// A town has thousands of trees and parked cars. Each kind is one InstancedMesh for the whole town, with its instances kept in blocks
// by map square. Before a frame is drawn, the blocks of the squares in view (or close by: their shadows may reach into view) are packed
// to the front of the instance buffers and the count is cut to match, so the rest never reaches the graphics card.
class Squares {
  constructor(cell = 140) { this.cell = cell; this.sq = new Map(); this.sets = []; this.fr = new THREE.Frustum(); this.pm = new THREE.Matrix4(); this.inv = new THREE.Matrix4(); this.sp = new THREE.Sphere(); this.drawn = 0; this.all = 0; }
  // meshes: InstancedMeshes that show the same instances (a car's paint, trim and glass); inst: [{ m: Matrix4, x, z, c: Color }]; tinted: the one mesh
  // among them that takes each instance's colour; far and near: the set is drawn only for squares no farther than far metres and no nearer than near
  // (so a detailed set up close can hand over to a plain one of the same things farther off)
  add(meshes, inst, tinted, far = 1e9, near = -1e9) {
    const by = new Map(), n = inst.length;
    for (const it of inst) { const i = Math.floor(it.x / this.cell), j = Math.floor(it.z / this.cell), k = i + ',' + j; (by.get(k) || by.set(k, []).get(k)).push(it); if (!this.sq.has(k)) this.sq.set(k, { x: (i + 0.5) * this.cell, z: (j + 0.5) * this.cell, on: true, d: 0 }); }
    const M = new THREE.InstancedBufferAttribute(new Float32Array(n * 16), 16), K = tinted ? new THREE.InstancedBufferAttribute(new Float32Array(n * 3), 3) : null, blocks = [];
    M.setUsage(THREE.DynamicDrawUsage); if (K) K.setUsage(THREE.DynamicDrawUsage);
    const set = { meshes, M, K, blocks, far, near, was: null, n };
    for (const [k, list] of by) { const mat = new Float32Array(list.length * 16), colr = K ? new Float32Array(list.length * 3) : null, b = { sq: this.sq.get(k), n: list.length, mat, colr }; list.forEach((it, i) => { it.m.toArray(mat, i * 16); if (colr) it.c.toArray(colr, i * 3); (it.at || (it.at = [])).push(set, b, i); }); blocks.push(b); }   // (at: where each instance is kept, for put)
    for (const m of meshes) { m.instanceMatrix = M; m.frustumCulled = false; } if (K) tinted.instanceColor = K;
    set.was = new Uint8Array(blocks.length).fill(2); this.sets.push(set); if (near < 0) this.all += n;
  }
  put(it, m) { const a = it.at || []; for (let k = 0; k < a.length; k += 3) { m.toArray(a[k + 1].mat, a[k + 2] * 16); a[k].was.fill(2); } }   // one instance drawn somewhere else from now on (or, with a matrix that scales it to nothing, not at all), in every set it is in
  update(cam, near = 110, pad = 28) {
    cam.updateMatrixWorld(); this.fr.setFromProjectionMatrix(this.pm.multiplyMatrices(cam.projectionMatrix, this.inv.copy(cam.matrixWorld).invert()));
    const rr = this.cell * 0.7072, r = rr + pad; this.sp.radius = r;   // rr: from the middle of a square to its corner
    for (const s of this.sq.values()) { s.d = Math.hypot(-s.x - cam.position.x, s.z - cam.position.z); this.sp.center.set(-s.x, 8, s.z); s.on = s.d < near + r || this.fr.intersectsSphere(this.sp); }   // the town is mirrored: scene x = -east
    let drawn = 0;
    for (const S of this.sets) {
      let same = true; for (let i = 0; i < S.blocks.length; i++) { const b = S.blocks[i], v = b.sq.on && b.sq.d < S.far + rr && b.sq.d >= S.near + rr ? 1 : 0; if (v !== S.was[i]) { S.was[i] = v; same = false; } }
      if (!same) { let n = 0; for (let i = 0; i < S.blocks.length; i++) if (S.was[i]) { const b = S.blocks[i]; S.M.array.set(b.mat, n * 16); if (S.K) S.K.array.set(b.colr, n * 3); n += b.n; } S.M.needsUpdate = true; if (S.K) S.K.needsUpdate = true; for (const m of S.meshes) { m.count = n; m.visible = n > 0; } S.n = n; }
      if (S.near < 0) drawn += S.n;
    }
    this.drawn = drawn;
  }
}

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
