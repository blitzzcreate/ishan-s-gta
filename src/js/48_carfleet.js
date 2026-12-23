// =====================================================================================
// How cars are drawn. All the cars of a town that are not the player's (in the traffic, parked, standing about for some job) are on one
// list, its Fleet. Before each picture they are sorted by how far off they are, and those of one shape and one fineness are drawn in one
// go, with wheels that turn and steer, brake lights, somebody at the wheel, the shade under them and their light on the road. All of that
// is told from where a car has got to: the code that drives it (70_traffic.js, 86_race.js) only moves an empty group about.
// =====================================================================================
// ----------------------------------------------------------------------------- shapes made out of the ones in 44_carbody.js
function carJoin(...L) {         // geometries put together into one
  const g = new THREE.BufferGeometry(), n = L.reduce((s, q) => s + q.attributes.position.count, 0);
  for (const [k, w, T] of [['position', 3, Float32Array], ['normal', 3, Float32Array], ['color', 3, Float32Array], ['hub', 3, Float32Array], ['mt', 4, Uint8Array]]) { const a = new T(n * w); let o = 0; for (const q of L) { const b = q.attributes[k]; if (b) a.set(b.array, o); o += q.attributes.position.count * w; } g.setAttribute(k, new THREE.BufferAttribute(a, w)); }
  return g;
}
function carCut(geo, a, b) {      // a geometry with some of its corners left out, from a up to b
  const g = new THREE.BufferGeometry(); for (const k in geo.attributes) { const A = geo.attributes[k], s = A.itemSize, n = A.array.length - (b - a) * s, q = new A.array.constructor(n); q.set(A.array.subarray(0, a * s)); q.set(A.array.subarray(b * s), a * s); g.setAttribute(k, new THREE.BufferAttribute(q, s, A.normalized)); } return g;
}
const carSeat = cg => cg.chairGeo || (cg.chairGeo = (() => { const pb = new PB('cloth'); carChair((k, r) => pb.as(k, r), 0.45 + cg.oy, -0.05 + cg.oz, 0.24, -1); return share(carHub(pb.geom())); })());      // the driver's seat, where it is when nobody has moved it
const carLean = geo => geo.lean || (geo.lean = share(geo));      // (for drawing: corners that come up more than once kept only once. What works on a car's shape goes by the long form)
const carHub = geo => { geo.setAttribute('hub', new THREE.BufferAttribute(new Float32Array(geo.attributes.position.count * 3), 3)); return geo; };      // (nothing of it turns with a wheel)
// Somebody in a front seat, as a simple shape of the car's own: on the roads where there is no Crowd to take real people from (Fleet.folk, below). The shader gives each their own clothes, skin
// and hair (45_carparts.js); it folds the one beside the driver away in most cars, and both in a car with nobody in it
// race: with a helmet in the color of the car, as the player's own for the race (49_avatar_work.js)
function carPerson(cg, pb, x, wheel, race) {
  const S = cg.S, oy = cg.oy, oz = cg.oz, k = wheel ? 0 : 3, fine = cg.q > 1, zh = -0.245 + oz, top = S.roof(Math.abs(x), zh) - 0.055, dy = oy + Math.min(0, top - (1.385 + oy)), on = (a, r) => { pb.as('human', r); pb.ax = a + k; return pb; }, c = () => _WHITE, n = (a, b) => fine ? b : a;
  on(1, 0.9).loft([[x, 0.60 + dy, -0.13 + oz, 0.155, 0.115, 0.25], [x, 0.74 + dy, -0.165 + oz, 0.158, 0.112, 0.25], [x, 0.90 + dy, -0.205 + oz, 0.180, 0.112, 0.25], [x, 1.01 + dy, -0.232 + oz, 0.200, 0.098, 0.2], [x, 1.065 + dy, -0.243 + oz, 0.172, 0.078, 0.1], [x, 1.095 + dy, -0.247 + oz, 0.085, 0.060], [x, 1.10 + dy, -0.247 + oz, 0, 0]], c(1), n(10, 22));
  for (const m of [-1, 1]) on(1, 0.9).pipe([[x + m * 0.085, 0.60 + dy, -0.08 + oz], [x + m * 0.10, 0.63 + dy, 0.18 + oz], [x + m * 0.11, 0.60 + dy, 0.36 + oz]], [0.082, 0.078, 0.066], c(4) || c(1), n(6, 12));
  if (race) {
    const Y = 1.262 + dy, Z = -0.222 + oz; pb.ax = 0; pb.as('body').loft([[-0.118, 0.092, 0.105, 0.012], [-0.100, 0.108, 0.125, 0.018], [-0.060, 0.115, 0.134, 0.013], [-0.012, 0.119, 0.136, 0.006], [0.040, 0.116, 0.130, 0], [0.085, 0.100, 0.110, 0], [0.118, 0.070, 0.077, 0], [0.136, 0.035, 0.040, 0], [0.142, 0, 0, 0]].map(([h, a, b, f]) => [x, Y + h, Z + f, a, b, 0.15]), _WHITE, 18);
    pb.as('gloss', 0.08); pb.add(G.sph, mtx(x, Y + 0.012, Z + 0.024, 0, 0.114, 0.040, 0.128), col(0x050608)); pb.as('matte', 0.6); pb.add(G.sph, mtx(x, Y - 0.115, Z + 0.004, 0, 0.082, 0.020, 0.094), col(0x0a0a0b));
  }
  if (!race) on(2, 0.55).loft([[x, 1.07 + dy, -0.247 + oz, 0.052, 0.054], [x, 1.135 + dy, -0.236 + oz, 0.047, 0.056], [x, 1.165 + dy, -0.215 + oz, 0.046, 0.072, 0.1], [x, 1.19 + dy, -0.212 + oz, 0.058, 0.082, 0.1], [x, 1.215 + dy, -0.214 + oz, 0.066, 0.086, 0.1], [x, 1.27 + dy, -0.219 + oz, 0.073, 0.092], [x, 1.325 + dy, -0.226 + oz, 0.066, 0.084], [x, 1.366 + dy, -0.232 + oz, 0.038, 0.050], [x, 1.374 + dy, -0.234 + oz, 0, 0]], c(2), n(9, 20));
  if (!race) on(3, 0.7).loft([[x, 1.185 + dy, -0.262 + oz, 0.060, 0.062], [x, 1.25 + dy, -0.262 + oz, 0.079, 0.072], [x, 1.305 + dy, -0.248 + oz, 0.081, 0.086], [x, 1.345 + dy, -0.236 + oz, 0.071, 0.092], [x, 1.380 + dy, -0.236 + oz, 0.040, 0.056], [x, 1.388 + dy, -0.238 + oz, 0, 0]], c(3), n(8, 18));
  if (fine) { on(2, 0.5).pipe([[x, 1.262 + dy, -0.129 + oz], [x, 1.232 + dy, -0.113 + oz], [x, 1.218 + dy, -0.128 + oz]], [0.007, 0.012, 0.009], c(2), 8); for (const m of [-1, 1]) pb.add(G.sph, mtx(x + m * 0.074, 1.25 + dy, -0.232 + oz, 0, 0.009, 0.028, 0.018), c(2)); }      // nose, ears
  for (const m of [-1, 1]) {
    const a = [x + m * 0.185, 1.025 + dy, -0.225 + oz], b = wheel ? [x + m * 0.255, 0.86 + dy, 0.03 + oz] : [x + m * 0.225, 0.80 + dy, -0.10 + oz], h = wheel ? [x + m * 0.158, 1.00 + oy, 0.425 + oz] : [x + m * 0.075, 0.71 + dy, 0.12 + oz], d = V3.unit(V3.sub(h, b));
    on(1, 0.9).pipe([a, [(a[0] * 0.55 + b[0] * 0.45), (a[1] * 0.55 + b[1] * 0.45), (a[2] * 0.55 + b[2] * 0.45) - 0.012], b, V3.mad(b, d, 0.12), V3.mad(h, d, -0.055)], [0.058, 0.052, 0.046, 0.042, 0.034], c(1), n(6, 14)); on(2, 0.6).pipe([V3.mad(h, d, -0.07), V3.mad(h, d, -0.02), V3.mad(h, d, 0.028)], [0.026, 0.037, 0.028], c(2), n(6, 12));
  }
  pb.ax = 0;
}
// The same body painted as a police car: white doors with the word on them, white pillars and roof. Only which corners belong to them is marked here; the shader does the painting
// (45_carparts.js), from where on the doors a corner is: across the sheet, up it, and how far it is (m) from the doors' rear edge. side, top: which corners those are (44_carbody.js)
function copPaint(cg) {
  const g = new THREE.BufferGeometry(), A = cg.all.attributes, P = A.position.array, col = A.color.array.slice(), mt = A.mt.array.slice(), D = cg.spec.doors, z1 = D[0], z0 = D[D.length - 1], zc = (z0 + z1) / 2, k = Math.min(1, (z1 - z0) / 1.5), kc = cg.S.col(cg.S.atZ(zc)), yc = lerp(kc.yb, kc.yt, 0.52);
  for (let i = cg.side[0]; i < cg.side[1]; i += 3) { const m = Math.sign(P[i * 3] + P[i * 3 + 3] + P[i * 3 + 6]) || 1; for (let j = i; j < i + 3; j++) { const z = P[j * 3 + 2]; col[j * 3] = 0.5 + m * (z - zc) / (2 * k); col[j * 3 + 1] = 0.25 + 0.5 * (P[j * 3 + 1] - yc) / k; col[j * 3 + 2] = z - z0; mt[j * 4 + 1] = Math.round(100 * (kc.yt - kc.yb) / k); mt[j * 4 + 2] = Math.round(100 * (z1 - z0)); mt[j * 4 + 3] = 1; } }
  for (let i = cg.top[0]; i < cg.top[1]; i++) mt[i * 4 + 3] = 2;
  for (const n of ['position', 'normal', 'hub']) g.setAttribute(n, A[n]); g.setAttribute('color', new THREE.BufferAttribute(col, 3)); g.setAttribute('mt', new THREE.BufferAttribute(mt, 4)); return g;
}
// What it carries: a push bar, a spotlight and a bar of lights. -> where the lamps of the light bar are
function copShape(cg, pb) {
  const S = cg.S, q = cg.q, fine = q > 1, near = q > 0, dark = col(0x0e0f11), on = (a, r) => pb.as(a, r);
  // the bar: a flat tray on two feet, a red lens on the left, a blue one on the right, a clear piece in the middle and a dark lid over them all
  const zb = clamp(S.zr1 - 0.42, S.zr0 + 0.22, S.zr1 - 0.15), hx = Math.min(S.xe - 0.05, 0.60), base = S.roof(0, zb) + 0.026, lw = hx - 0.085, lx = 0.055 + lw / 2, bx = (x, y, z, a, b, d, c, r) => near ? pb.rbox(x, y, z, a, b, d, 0, c, r) : pb.box(x, y, z, a, b, d, 0, c);
  on('matte', 0.5); for (const m of [-1, 1]) { const fx = m * (hx - 0.12), fy = S.roof(Math.abs(fx), zb); pb.box(fx, (fy + base) / 2, zb, 0.06, Math.max(0.02, base - fy + 0.02), 0.12, 0, dark); } bx(0, base + 0.010, zb, 2 * hx, 0.026, 0.285, dark, 0.010);
  on('gloss', 0.10); bx(-lx, base + 0.052, zb, lw, 0.062, 0.262, col(0x8a0f0c), 0.024); bx(lx, base + 0.052, zb, lw, 0.062, 0.262, col(0x10308f), 0.024); bx(0, base + 0.050, zb, 0.105, 0.056, 0.245, col(0xb9c0c6), 0.018); on('gloss', 0.35); bx(0, base + 0.087, zb, 2 * hx - 0.10, 0.012, 0.20, dark, 0.005);
  if (near) { on('gloss', 0.25); for (const m of [-1, 1]) pb.rbox(m * (hx - 0.012), base + 0.046, zb, 0.030, 0.050, 0.235, 0, dark, 0.012); }
  // the push bar, ahead of the grille
  const zp = S.zF + 0.095, y0 = S.col(0).yb + 0.06, yh = cg.hl.y + 0.075, n = fine ? 10 : 6; if (near) {
    on('matte', 0.45); for (const m of [-1, 1]) pb.rbox(m * 0.27, (y0 + yh) / 2, zp, 0.050, yh - y0, 0.070, 0, dark, 0.016, 0.03); pb.pipe([[-0.27, yh - 0.05, zp], [-0.50, yh - 0.05, zp - 0.025], [-0.585, yh - 0.065, zp - 0.10], [-0.60, yh - 0.12, zp - 0.17]], 0.019, dark, n); pb.pipe([[0.27, yh - 0.05, zp], [0.50, yh - 0.05, zp - 0.025], [0.585, yh - 0.065, zp - 0.10], [0.60, yh - 0.12, zp - 0.17]], 0.019, dark, n);
    pb.pipe([[-0.27, yh - 0.05, zp], [0.27, yh - 0.05, zp]], 0.019, dark, n); pb.pipe([[-0.27, y0 + 0.10, zp], [0.27, y0 + 0.10, zp]], 0.019, dark, n); on('rubber', 0.8); for (const m of [-1, 1]) pb.rbox(m * 0.27, (y0 + yh) / 2 + 0.02, zp + 0.038, 0.034, (yh - y0) * 0.72, 0.016, 0, col(0x060606), 0.006);
    // the spotlight by the windscreen
    const p = S.st.pa[1] * 0.5 + S.st.pa[0] * 0.5, A = S.wall(p, S.vOf(p, S.cap(p).yb + 0.06)); on('gloss', 0.3).turn(-A[0] - 0.045, A[1] + 0.02, A[2] + 0.04, [[0, 0], [0.036, 0.006], [0.046, 0.03], [0.040, 0.06], [0, 0.07]], dark, fine ? 14 : 8);
  } else pb.box(0, (y0 + yh) / 2, zp - 0.02, 0.62, yh - y0, 0.05, 0, dark);
  return { x: lx, y: base + 0.052, z: zb, w: lw };
}
const CARX = {};
function carWith(type, q, cop, how = '') { // a body as the traffic has it: somebody in it (how: 'b' nobody, 'r' one with a helmet on), or in police dress as well -> { geo, bar }
  const key = type + q + (cop ? 'c' : '') + how; if (CARX[key]) return CARX[key]; const cg = carGeometry(type, q), pb = new PB('body'); let bar = null;
  if (q === 1 && how === 'r') carPerson(cg, pb, -0.37, true, true); else if (q === 1 && !how) { carPerson(cg, pb, -0.37, true); carPerson(cg, pb, 0.37, false); } if (cop) bar = copShape(cg, pb); const all = cop ? copPaint(cg) : cg.all;
  return CARX[key] = { geo: pb.p.length ? carJoin(all, carHub(pb.geom())) : all, bar, cg };
}
// The stand-in that throws a car's shadow: its shape drawn in by a hair, so that the car does not lie in the shade of its own stand-in. glass: leave the panes out, for the light to come in by
function carShade(geo, by = 0.018, glass = false) {
  const P = geo.attributes.position.array, N = geo.attributes.normal.array, M = geo.attributes.mt.array, n = P.length / 3, out = []; for (let i = 0; i < n; i += 3) { const k = M[i * 4]; if (glass && k === KIND.pane[0]) continue; for (let j = i; j < i + 3; j++) out.push(P[j * 3] - N[j * 3] * by, Math.max(0.004, P[j * 3 + 1] - N[j * 3 + 1] * by), P[j * 3 + 2] - N[j * 3 + 2] * by); }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(out, 3)); return g;
}

// ----------------------------------------------------------------------------- the shade under a car, and its headlamps' light on the road
const carAOTex = (() => {        // how much of the sky the ground under and round a car does not see: x across, y along, a third of a meter to spare on every side; darkest where the tires stand
  const W = 64, H = 128, c = mkCanvas(W, H), g = c.getContext('2d'), im = g.createImageData(W, H), d = im.data, hw = 0.93, hl = 2.33, mx = 0.36;
  for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {
    const px = Math.abs((x + 0.5) / W * 2 - 1) * (hw + mx), pz = Math.abs((y + 0.5) / H * 2 - 1) * (hl + mx), dx = Math.max(0, px - hw + 0.16), dz = Math.max(0, pz - hl + 0.30), o = Math.hypot(dx, dz), wh = Math.hypot(Math.max(0, Math.abs(px - 0.80) - 0.10) / 0.16, Math.max(0, Math.abs(pz - 1.40) - 0.07) / 0.20);
    let a = 0.90 * Math.exp(-Math.pow(o / 0.24, 1.5)); a = Math.max(a, 0.985 * Math.exp(-wh * wh)); a *= clamp((hw + mx - px) / 0.12, 0, 1) * clamp((hl + mx - pz) / 0.12, 0, 1); d[(y * W + x) * 4 + 3] = 255 * a;
  }
  g.putImageData(im, 0, 0); return new THREE.CanvasTexture(c);
})();
const carAOMat = new THREE.MeshBasicMaterial({ map: carAOTex, color: 0x000000, transparent: true, depthWrite: false, fog: false, polygonOffset: true, polygonOffsetFactor: -4, polygonOffsetUnits: -4 }), carFlat = new THREE.PlaneGeometry(1, 1).rotateX(-Math.PI / 2);
const carAOSize = (S, w) => [w + 0.72, S.zF - S.zR + 0.72, (S.zF + S.zR) / 2];
function carAO(cg) { const m = new THREE.Mesh(carFlat, carAOMat), k = carAOSize(cg.S, cg.spec.W); m.scale.set(k[0], 1, k[1]); m.position.set(0, 0.012, k[2]); m.renderOrder = 2; return m; }
const carBeamTex = (() => {      // the pool two dipped headlamps make on the road, 8 m by 20 m, the car at the lower edge
  const W = 128, H = 256, c = mkCanvas(W, H), g = c.getContext('2d'), im = g.createImageData(W, H), d = im.data;
  for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {
    const px = ((x + 0.5) / W * 2 - 1) * 4, pz = (1 - (y + 0.5) / H) * 20; let a = 0; for (const l of [-0.62, 0.62]) { const an = Math.atan2(px - l, pz + 0.5), r = Math.hypot(px - l, pz); a += Math.exp(-Math.pow(an / 0.36, 2)) * (0.35 + 0.65 * Math.exp(-Math.pow(an / 0.14, 2))) * (1 - Math.exp(-Math.pow(pz / 1.6, 2))) * Math.exp(-r / 6.2) * 1.35; }
    a *= clamp((4 - Math.abs(px)) / 1.0, 0, 1) * clamp((20 - pz) / 4, 0, 1); const i = (y * W + x) * 4; d[i] = 255; d[i + 1] = 243; d[i + 2] = 218; d[i + 3] = 255 * clamp(a, 0, 1);
  }
  g.putImageData(im, 0, 0); return new THREE.CanvasTexture(c);
})();
const carBeamMat = new THREE.MeshBasicMaterial({ ...ADDED, map: carBeamTex, fog: false, opacity: 0, polygonOffset: true, polygonOffsetFactor: -4, polygonOffsetUnits: -4 });
NIGHT.hooks.push(t => { const n = t.night; carBeamMat.opacity = n >= 1 ? 0.17 : n > 0 ? 0.045 : 0; });

// From some way off a car's lamps are smaller than a dot of the picture, and yet the brightest thing on the road. A Fleet with glints() (the traffic on the freeways: 88_side_405.js) has after dark a little
// glare on each of the four, never finer than the picture is; seen only from the side they shine to. The shape: a square for each lamp, at the corners of a box as wide and long as the car (z 1: the head lamps, -1: the tail lamps)
const carGlint = (() => { const p = [], c = [], ix = []; for (const z of [1, -1]) for (const x of [-1, 1]) { const o = p.length / 3; for (const [a, b] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) { p.push(x, 1, z); c.push(a, b); } ix.push(o, o + 1, o + 2, o, o + 2, o + 3); } const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3)); g.setAttribute('corner', new THREE.Float32BufferAttribute(c, 2)); g.setIndex(ix); return g.lean = g; })();
const carGlintMat = new THREE.ShaderMaterial({ ...ADDED1, side: THREE.DoubleSide, toneMapped: false, uniforms: { uPx: { value: 500 }, uK: { value: 0 }, uHaze: GU.uHaze },
  vertexShader: `attribute vec2 corner; uniform float uPx, uK; uniform vec4 uHaze; varying vec2 vQ; varying vec3 vC;
void main() {
 mat4 M = modelMatrix * instanceMatrix; vec4 w = M * vec4( position, 1.0 ); vec3 v = cameraPosition - w.xyz; float d = length( v ), a = dot( normalize( ( M * vec4( 0.0, 0.0, position.z, 0.0 ) ).xyz ), v / d ), head = step( 0.0, position.z );
 float r = mix( 0.30, 0.60, head ), px = uPx * projectionMatrix[ 1 ][ 1 ] / d, R = max( r, 2.4 / px ), k = mix( 1.5 * smoothstep( 0.05, 0.6, a ), 4.4 * smoothstep( 0.0, 0.3, a ) + 5.6 * smoothstep( 0.5, 1.0, a ), head );      // (dipped: brightest from straight ahead)
 vec4 q = viewMatrix * w; q.xyz *= 1.0 - 0.45 / d; q.xy += corner * R; gl_Position = projectionMatrix * q; vQ = corner; vC = mix( vec3( 1.0, 0.030, 0.018 ), vec3( 1.0, 0.93, 0.80 ), head ) * k * uK * ( r / R ) * smoothstep( 8.0, 22.0, d ) * exp( - d * uHaze.x * 0.7 );
}`,
  fragmentShader: 'varying vec2 vQ; varying vec3 vC; void main() { float q = dot( vQ, vQ ); gl_FragColor = vec4( vC * max( exp( - q * 14.0 ) + 0.14 * exp( - q * 3.2 ) - 0.0057, 0.0 ), 0.0 ); }' });
NIGHT.hooks.push(t => { carGlintMat.uniforms.uK.value = t.night >= 1 ? 1 : t.night > 0 ? 0.55 : 0; });
const carLampY = ({ top: T, bot: B }) => [lerp(B[B.length - 1][1], T[T.length - 2][1], 0.74), lerp(B[0][1], T[1][1], 0.74)];      // how high its head lamps are, and its tail lamps
const _view4 = new THREE.Vector4(), carGlintSize = R => { carGlintMat.uniforms.uPx.value = R.getCurrentViewport(_view4).w / 2; };

// ----------------------------------------------------------------------------- a Fleet
const FLEETS = { near: 42, mid: 130, far: 600, lights: 160, shade: 110 };       // how far off (m) each fineness is used, and how far off headlamps light the road and cars are shaded underneath
const carTint = (c, hex) => { c.color = hex; c.hue.copy(C(hex)).multiplyScalar(0.88 + 0.24 * c.seed); };      // no two cars of one color are quite alike
class Fleet {
  constructor(parent) { this.parent = parent; this.crowd = null; this.race = false; this.folk = []; this.sat = 0; this.list = []; this.sets = new Map(); this.fr = new THREE.Frustum(); this.pm = new THREE.Matrix4(); this.inv = new THREE.Matrix4(); this.t = 0; this.drawn = 0; this.body({ type: 'sedan' }, 0); this.set('ao', carFlat, carAOMat, { cap: 64, order: 2 }); this.set('beam', carFlat, carBeamMat, { cap: 32, order: 4, tint: true }); }      // (one of each material from the start, so that their shaders are asked for together with all the others)
  // o: { type, color (hex), g: the group that is moved about, or m: a matrix it stands at; cop: in police dress; src: what has its speed (v); empty: nobody in it }
  add(o) {
    const c = Object.assign({ g: null, m: null, cop: false, src: null, empty: false, off: false, flash: -1, spin: 0, steer: 0, brake: false, px: null, pz: 0, ph: 0, v: 0, a: 0 }, o); c.S = carShape(CAR_SPEC[c.type]); c.base = c.S.s.axF - c.S.s.axR; const e = c.m ? c.m.elements : null;
    if (c.seed === undefined) c.seed = e ? hashStr(e[12].toFixed(1) + e[14].toFixed(1)) : hashStr('c' + this.list.length + c.color); c.seed = 0.01 + 0.98 * c.seed; c.hue = new THREE.Color(); carTint(c, c.color); if (e) { c.x = e[12]; c.z = e[14]; if (c.empty && c.seed < 0.3) c.steer = (c.seed - 0.15) * 3; } this.list.push(c); return c;
  }
  glints() { this.glare = this.set('glint', carGlint, carGlintMat, { cap: 64, order: 5, before: carGlintSize }); return this; }
  drop(c) { const i = this.list.indexOf(c); if (i >= 0) this.list.splice(i, 1); }
  set(key, geo, mat, o = {}) {
    let s = this.sets.get(key); if (!s) { s = { geo: carLean(geo), mat, o, n: 0, cap: 0, mesh: null }; this.sets.set(key, s); this.grow(s, o.cap || 16); } return s;
  }
  grow(s, cap) {                  // room for more of them
    const g = new THREE.BufferGeometry(), was = s.mesh; for (const k in s.geo.attributes) g.setAttribute(k, s.geo.attributes[k]); if (s.geo.index) g.setIndex(s.geo.index);
    const m = new THREE.InstancedMesh(g, s.mat, cap), dyn = (n, k) => { const a = new THREE.InstancedBufferAttribute(new Float32Array(n * k), k); a.setUsage(THREE.DynamicDrawUsage); return a; }; m.instanceMatrix = dyn(cap, 16); s.M = m.instanceMatrix; s.K = s.C = null;
    if (s.o.state) { s.K = dyn(cap, 4); g.setAttribute('aState', s.K); } if (s.o.state || s.o.tint) s.C = m.instanceColor = dyn(cap, 3);
    m.frustumCulled = false; m.castShadow = !!s.o.cast; m.receiveShadow = !!s.o.state; m.renderOrder = s.o.order || 0; if (s.o.before) m.onBeforeRender = s.o.before; if (was) { for (const k of ['M', 'K', 'C']) if (s[k] && s.old[k]) s[k].array.set(s.old[k].array); this.parent.remove(was); was.dispose(); } s.old = { M: s.M, K: s.K, C: s.C }; s.cap = cap; s.mesh = m; this.parent.add(m);
  }
  body(c, q) { const how = q !== 1 ? '' : this.race ? 'r' : this.people() ? 'b' : '', key = c.type + q + (c.cop ? 'c' : '') + how; return this.sets.get(key) || this.set(key, carWith(c.type, q, c.cop, how).geo, carPaintMat, { state: true, cap: q > 0 ? 16 : 32 }); }
  // Whoever sits in the cars that are near enough to see it: people of the Crowd of the place (crowd: 49_people.js), as many as are wanted just now, sat down in the seats of these cars before each picture
  people() { return !!this.crowd && !this.race && typeof PEOPLE !== 'undefined' && PEOPLE.on; }
  // who it is: the same person for as long as the car is near; and when one comes near, somebody whose face is in none of the cars round about, nor beside them. c.crew: [at the wheel, beside them, when each was last seen, where that was]
  crew(c, e, i, s) {
    const C2 = c.crew || (c.crew = [null, null, -9, -9, 0, 0]), t = this.tick; C2[4] = e[12]; C2[5] = e[14]; if (C2[i] && C2[2 + i] >= t - 1) { C2[2 + i] = t; return C2[i]; }
    const seen = new Set(), L = CARFOLK.list(c.cop); if (C2[1 - i] && C2[3 - i] >= t - 1) seen.add(C2[1 - i].parts[0]); for (const o of this.list) { if (o === c || !o.crew || o.off) continue; if (Math.hypot(o.crew[4] - e[12], o.crew[5] - e[14]) < 70) for (const k of [0, 1]) if (o.crew[k] && o.crew[2 + k] > t - 900) seen.add(o.crew[k].parts[0]); }
    let w = C2[i] && L.includes(C2[i]) && !seen.has(C2[i].parts[0]) ? C2[i] : null; const n0 = Math.floor(s * L.length * 0.9999); for (let k = 0; k < L.length && !w; k++) { const q = L[(n0 + k * 7) % L.length]; if (!seen.has(q.parts[0])) w = q; } C2[i] = w || L[n0]; C2[2 + i] = t; return C2[i];
  }
  sit(c, e, side) {                // side: -1 at the wheel, 1 beside it
    const s = side < 0 ? c.seed : c.seed * 5.31 + 0.4, o = this.folk[this.sat] || (this.folk[this.sat] = Object.assign(this.crowd.add(), { inside: true, fig: { v: new Float32Array(48), hip: null } })), who = this.crew(c, e, side < 0 ? 0 : 1, s - Math.floor(s)), P = CARFOLK.pose(c, who, side); this.sat++;
    o.on = true; o.who = who; o.y = e[13]; o.m.fromArray(e).multiply(P.m); o.fig.v.set(P.v); o.fig.hip = P.hip; o.fig.v[14] = side < 0 ? clamp(c.steer * 1.2, -0.5, 0.5) + (c.v < 0.3 ? P.look(this.t + s * 60) : 0) : P.look(this.t + s * 60);
  }
  put(s, e, c) { if (s.n >= s.cap) this.grow(s, s.cap * 2); s.M.array.set(e, s.n * 16); if (c && s.K) { const i = s.n * 4, k = s.K.array; k[i] = c.spin; k[i + 1] = c.steer; k[i + 2] = c.lamp; k[i + 3] = 1 + c.seed + (c.brake ? 1 : 0); s.C.array[s.n * 3] = c.hue.r; s.C.array[s.n * 3 + 1] = c.hue.g; s.C.array[s.n * 3 + 2] = c.hue.b; } return s.n++; }
  move(c, x, z, h, dt) {          // its wheels, its steering and its brake lights, from how it has moved
    if (c.px === null || dt <= 0) { if (c.px === null) { c.px = x; c.pz = z; c.ph = h; } return; }
    const dx = x - c.px, dz = z - c.pz, ds = dx * Math.sin(h) + dz * Math.cos(h); let dh = h - c.ph; while (dh > Math.PI) dh -= 2 * Math.PI; while (dh < -Math.PI) dh += 2 * Math.PI; c.px = x; c.pz = z; c.ph = h; if (Math.abs(ds) > 6) return;
    c.spin = (c.spin + ds / c.S.wr) % (Math.PI * 2); if (Math.abs(ds) > 0.004) c.steer += (clamp(Math.atan(c.base * dh / ds), -0.6, 0.6) - c.steer) * Math.min(1, dt * 9);
    const v = c.src ? Math.abs(c.src.v || 0) : Math.abs(ds / dt), a = (v - c.v) / dt; c.v = v; c.a += (clamp(a, -12, 12) - c.a) * Math.min(1, dt * 7); c.brake = !c.empty && (v < 0.4 || c.a < (c.brake ? -0.35 : -1.1));
  }
  update(cam = camera) {
    const now = GU.uTime.value, dt = clamp(now - this.t, 0, 0.1), n = NIGHT.level, glow = n >= 1 ? 1 : n > 0 ? 0.62 : 0.05, W = this.parent; this.t = now; cam.updateMatrixWorld(); this.fr.setFromProjectionMatrix(this.pm.multiplyMatrices(cam.projectionMatrix, this.inv.copy(cam.matrixWorld).invert()));
    const pl = this.fr.planes, ox = W.position.x, oz = W.position.z, cx = cam.position.x, cy = cam.position.y, cz = cam.position.z, k = Math.tan(cam.fov * D2R / 2) / 0.60 * (POST.Q.level < 2 ? 1.6 : 1), at = _cv, folk = this.people(); for (const s of this.sets.values()) s.n = 0; let drawn = 0; this.sat = 0; this.tick = (this.tick || 0) + 1;
    const ao = this.set('ao', carFlat, carAOMat, { cap: 64, order: 2 }), bm = n > 0 ? this.set('beam', carFlat, carBeamMat, { cap: 32, order: 4, tint: true }) : null, gl = n > 0 && this.glare, V = Squares.veil, veil = V && V.look(cam) ? V.hides : null;      // (veil: 10_core.js)
    for (const c of this.list) {
      if (c.off) continue; const g = c.g; let e, x, z, y = 0; if (g) { if (!g.visible) continue; g.updateMatrix(); e = g.matrix.elements; x = e[12]; y = e[13]; z = e[14]; this.move(c, x, z, g.rotation.y, dt); } else { e = c.m.elements; x = c.x; y = e[13]; z = c.z; }
      const X = ox - x, Z = oz + z, dx = X - cx, dz = Z - cz, d = Math.hypot(dx, dz, y + 0.8 - cy);      // (ox, oz: the group they are in may have been moved, as that of a road between two towns is)
      if (d > FLEETS.far / Math.min(k, 1) || veil && d > 160 && veil(X, Z, 3, y + 2.5)) continue; let seen = true; if (d > 6) for (let i = 0; i < 6; i++) { const p = pl[i]; if (X * p.normal.x + (y + 0.8) * p.normal.y + Z * p.normal.z + p.constant < -3.1) { seen = ALSO.fr && d < 60 ? ALSO.sees(X, y + 0.8, Z, 3.1) : false; break; } }
      if (d < 132 && (seen || d < 46)) this.put(this.sets.get('s' + c.type) || this.set('s' + c.type, carShade(carGeometry(c.type, -1).all), SHADE_ONLY, { cap: 48, cast: true }), e); if (!seen) continue; drawn++;
      c.lamp = c.empty ? -1 : c.flash >= 0 ? 0.25 + 1.6 * c.flash : glow; const was = c.brake; if (c.flash > 0.4) c.brake = true; const far = d * k, q = far < FLEETS.near ? 1 : far < FLEETS.mid ? 0 : -1; this.put(this.body(c, q), e, c); c.brake = was; if (folk && q === 1 && !c.empty) { this.sit(c, e, -1); if (c.seed >= 0.62) this.sit(c, e, 1); }
      if (d < FLEETS.shade) { const a = carAOSize(c.S, c.S.s.W); at.makeScale(a[0], 1, a[1]).setPosition(0, 0.012, a[2]); at.multiplyMatrices(_cw.fromArray(e), at); this.put(ao, at.elements); }
      if (!c.empty && bm && d < FLEETS.lights) { const s = bm, f = c.flash >= 0 ? 0.2 + 2 * c.flash : 1; at.makeScale(8, 1, 20).setPosition(0, 0.03, c.S.zF + 9.9); at.multiplyMatrices(_cw.fromArray(e), at); const i = this.put(s, at.elements) * 3; s.C.array[i] = s.C.array[i + 1] = s.C.array[i + 2] = f; }
      if (gl && !c.empty) { const S = c.S, y = S.lampY || (S.lampY = carLampY(S.s)); at.makeScale(S.s.W * 0.36, (y[0] + y[1]) / 2, (S.zF - S.zR) / 2).setPosition(0, 0, (S.zF + S.zR) / 2); at.elements[9] = (y[0] - y[1]) / 2; at.multiplyMatrices(_cw.fromArray(e), at); this.put(gl, at.elements); }
    }
    for (let i = this.sat; i < this.folk.length; i++) this.folk[i].on = false;
    for (const s of this.sets.values()) { const m = s.mesh; m.count = s.n; m.visible = s.n > 0; if (!s.n) continue; for (const [a, w] of [[s.M, 16], [s.K, 4], [s.C, 3]]) if (a) { a.updateRange.count = s.n * w; a.needsUpdate = true; } }
    this.drawn = drawn;
  }
}
const _cv = new THREE.Matrix4(), _cw = new THREE.Matrix4();
// Who they are and how they sit. There are a few of them, and which one is in a car is told by the car's own number; so the same car always has the same people in it
const CARFOLK = (() => {
  const N = 60, SKINS = [0xd9a47e, 0xb97f57, 0xf0c9a8, 0x8d5a3b, 0xe3b48e, 0x5c3926], list = [], cops = [], POSE = new Map();
  const who = (s, cop) => { const L = cop ? cops : list, i = Math.floor(s * (cop ? 4 : N) * 0.9999); return L[i] || (L[i] = cop ? PEOPLE.who([0x1b2740, 0x141a28, SKINS[i], [0x1b1512, 0x2e2018, 0x4a3323, 0x1b1512][i], 0x101114, 1], { f: i & 1, hair: ['short', 'tied', 'crop', 'bun'][i], up: 1, low: 0, car: 0, face: i === 2 ? 2 : 0, hand: 0, trim: 0x1b2740, build: 1 }, 'cop' + i) : null); };
  // The others are people out of the streets' own cast (so no new pieces have to be made for them), in colors of their own, and with no bag: nobody drives with one on their back. As many different faces as there are, turn about
  let all = null, force = null; function everybody(cop) {
    if (cop) return force || (force = [0, 1, 2, 3].map(i => who((i + 0.5) / 4, true))); if (all) return all; const by = new Map(), q = mulberry(8086), one = L => L[Math.floor(q() * L.length)]; for (const w of PEOPLE.extras(p => !/hat \w hard|workvest/.test(p))) { const h = w.parts[0]; if (!by.has(h)) by.set(h, []); by.get(h).push(w); }
    all = []; for (let k = 0; all.length < N && k < 9; k++) for (const L of by.values()) { const w = one(L); if (all.length < N) all.push(PEOPLE.twin(w, p => /^thing \w ([46]|5 3)/.test(p), { top: one(PEOPLE.ANY.top), legs: one(PEOPLE.ANY.legs) })); } return all;
  }
  function pose(c, w, side) {      // -> { m: where the seat is, in the car; v, hip: how they sit on it (AVATAR.MOVE); look: where they turn their head now and then }
    const key = c.type + side + w.key; let P = POSE.get(key); if (P) return P; const cg = carGeometry(c.type, 1), o = DRIVER.place(cg, 1, [[0, 1.80, -0.01], [0, 1.785, 0.055], [0, 1.785, -0.075]], 0.176), F = { v: new Float32Array(48), hip: null, c: { stance: 'relaxed' }, S: undefined }; F.v[16] = w.joint || 0.176; AVATAR.MOVE.sit(F, side < 0 ? 'wheel' : 'train', 0, side < 0 ? Object.assign({ look: 0 }, DRIVER.reach(cg, o)) : { lean: 0.24, look: 0, high: 0.30 }); for (const i of [18, 19]) F.v[i] = side < 0 ? 0.62 : 0.3;
    P = { m: new THREE.Matrix4().makeTranslation(0.37 * side, o.y - 0.112 * o.s, side < 0 ? o.z : -0.06 + cg.oz).multiply(new THREE.Matrix4().makeScale(o.s, o.s, o.s)), v: F.v.slice(), hip: F.hip ? F.hip.clone() : null, look: t => 0.55 * (smooth01(0.80, 0.95, Math.sin(t * 0.37)) - smooth01(0.80, 0.95, Math.sin(t * 0.29 + 2))) }; POSE.set(key, P); return P;
  }
  return { who, pose, list: everybody, ready() { if (PEOPLE.on) everybody(true); } };      // (ready: so that the officers' pieces are made with all the others: 89_ready.js)
})();

// ----------------------------------------------------------------------------- a car one can see through, for a run that has been driven before
const _hide = new THREE.MeshBasicMaterial({ colorWrite: false, transparent: true });       // (draws nothing but how far off things are, so that only the nearest skin of the car is seen, and not its insides)
function carGhost(type, color, glow = color.clone().multiplyScalar(0.35)) {    // -> { g, m }: m.opacity, m.color and m.emissive as wanted
  const geo = carGeometry(type, 1).all, g = new THREE.Group(), m = new THREE.MeshStandardMaterial({ color, emissive: glow, roughness: 0.25, metalness: 0.0, transparent: true, opacity: 0.5, depthFunc: THREE.LessEqualDepth });
  m.onBeforeCompile = sh => { withGU(sh); sh.fragmentShader = sh.fragmentShader.replace('gl_FragColor = vec4( outgoingLight, diffuseColor.a );', 'float fr = pow( 1.0 - clamp( abs( dot( normalize( vNormal ), normalize( vViewPosition ) ) ), 0.0, 1.0 ), 1.7 ); outgoingLight += totalEmissiveRadiance * 3.0 * fr; gl_FragColor = vec4( outgoingLight, clamp( diffuseColor.a * ( 0.30 + 0.90 * fr ), 0.0, 1.0 ) );'); };
  m.customProgramCacheKey = () => 'ghost'; const a = new THREE.Mesh(geo, _hide), b = new THREE.Mesh(geo, m); a.renderOrder = 4.5; b.renderOrder = 5; g.add(a); g.add(b); return { g, m };
}
