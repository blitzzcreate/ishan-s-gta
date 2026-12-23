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
const carLean = geo => geo.lean || (geo.lean = share(geo));      // (for drawing: corners that come up more than once kept only once. What works on a car's shape goes by the long form)
const carHub = geo => { geo.setAttribute('hub', new THREE.BufferAttribute(new Float32Array(geo.attributes.position.count * 3), 3)); return geo; };      // (nothing of it turns with a wheel)
// Somebody in a front seat. In the traffic the shader gives each their own clothes, skin and hair (45_carparts.js); it folds the one beside the driver away in most cars, and both in a
// car with nobody in it. hue: the colors of the one who drives the player's car, which are told here
function carPerson(cg, pb, x, wheel, hue) {
  const S = cg.S, oy = cg.oy, oz = cg.oz, k = wheel ? 0 : 3, fine = cg.q > 1, zh = -0.245 + oz, top = S.roof(Math.abs(x), zh) - 0.055, dy = oy + Math.min(0, top - (1.385 + oy)), on = (a, r) => { pb.as('human', r); pb.ax = a + k; return pb; }, c = a => hue ? hue[a - 1] : _WHITE, n = (a, b) => fine ? b : a;
  on(1, 0.9).loft([[x, 0.60 + dy, -0.13 + oz, 0.155, 0.115, 0.25], [x, 0.74 + dy, -0.165 + oz, 0.158, 0.112, 0.25], [x, 0.90 + dy, -0.205 + oz, 0.180, 0.112, 0.25], [x, 1.01 + dy, -0.232 + oz, 0.200, 0.098, 0.2], [x, 1.065 + dy, -0.243 + oz, 0.172, 0.078, 0.1], [x, 1.095 + dy, -0.247 + oz, 0.085, 0.060], [x, 1.10 + dy, -0.247 + oz, 0, 0]], c(1), n(10, 22));
  for (const m of [-1, 1]) on(1, 0.9).pipe([[x + m * 0.085, 0.60 + dy, -0.08 + oz], [x + m * 0.10, 0.63 + dy, 0.18 + oz], [x + m * 0.11, 0.60 + dy, 0.36 + oz]], [0.082, 0.078, 0.066], c(4) || c(1), n(6, 12));
  on(2, 0.55).loft([[x, 1.07 + dy, -0.247 + oz, 0.052, 0.054], [x, 1.135 + dy, -0.236 + oz, 0.047, 0.056], [x, 1.165 + dy, -0.215 + oz, 0.046, 0.072, 0.1], [x, 1.19 + dy, -0.212 + oz, 0.058, 0.082, 0.1], [x, 1.215 + dy, -0.214 + oz, 0.066, 0.086, 0.1], [x, 1.27 + dy, -0.219 + oz, 0.073, 0.092], [x, 1.325 + dy, -0.226 + oz, 0.066, 0.084], [x, 1.366 + dy, -0.232 + oz, 0.038, 0.050], [x, 1.374 + dy, -0.234 + oz, 0, 0]], c(2), n(9, 20));
  on(3, 0.7).loft([[x, 1.185 + dy, -0.262 + oz, 0.060, 0.062], [x, 1.25 + dy, -0.262 + oz, 0.079, 0.072], [x, 1.305 + dy, -0.248 + oz, 0.081, 0.086], [x, 1.345 + dy, -0.236 + oz, 0.071, 0.092], [x, 1.380 + dy, -0.236 + oz, 0.040, 0.056], [x, 1.388 + dy, -0.238 + oz, 0, 0]], c(3), n(8, 18));
  if (fine) { on(2, 0.5).pipe([[x, 1.262 + dy, -0.129 + oz], [x, 1.232 + dy, -0.113 + oz], [x, 1.218 + dy, -0.128 + oz]], [0.007, 0.012, 0.009], c(2), 8); for (const m of [-1, 1]) pb.add(G.sph, mtx(x + m * 0.074, 1.25 + dy, -0.232 + oz, 0, 0.009, 0.028, 0.018), c(2)); }      // nose, ears
  for (const m of [-1, 1]) {
    const a = [x + m * 0.185, 1.025 + dy, -0.225 + oz], b = wheel ? [x + m * 0.255, 0.86 + dy, 0.03 + oz] : [x + m * 0.225, 0.80 + dy, -0.10 + oz], h = wheel ? [x + m * 0.158, 1.00 + oy, 0.425 + oz] : [x + m * 0.075, 0.71 + dy, 0.12 + oz], d = V3.unit(V3.sub(h, b));
    on(1, 0.9).pipe([a, [(a[0] * 0.55 + b[0] * 0.45), (a[1] * 0.55 + b[1] * 0.45), (a[2] * 0.55 + b[2] * 0.45) - 0.012], b, V3.mad(b, d, 0.12), V3.mad(h, d, -0.055)], [0.058, 0.052, 0.046, 0.042, 0.034], c(1), n(6, 14)); on(2, 0.6).pipe([V3.mad(h, d, -0.07), V3.mad(h, d, -0.02), V3.mad(h, d, 0.028)], [0.026, 0.037, 0.028], c(2), n(6, 12));
  }
  pb.ax = 0;
}
// The driver's own arms, for the view from their seat: two hands closed round the rim of the wheel and the sleeves they come out of. A hand is made at three o'clock on the wheel, round
// the wheel's middle (its face toward -z), the other is its mirror image; a sleeve runs along +z from the wrist, 0.3 m of it. hue: as above. -> { hand: [left, right], sleeve }
function carArms(hue) {
  const R = 0.182, at = (m, deg, r, t) => { const a = deg * D2R; return [m * (R + r * Math.sin(a)), t, -r * Math.cos(a)]; }, skin = hue[1], nail = skin.clone().lerp(C(0xf2d6c4), 0.45), out = { hand: [], sleeve: null };       // (deg: round the rim, 0 on the driver's side of it, 90 outside; r: from the middle of the rim; t: along it, up)
  for (const m of [-1, 1]) {
    const pb = new PB('human'); pb.as('human', 0.55); pb.ax = 2;
    // the back of the hand, from the wrist to the knuckles: cuts across it, each as wide as the rim is long there
    const cut = (deg, r, t, w, h, tilt) => { const c = at(m, deg, r, t), a = deg * D2R, o = [m * Math.sin(a), 0, -Math.cos(a)], L = []; for (let j = 0; j < 14; j++) { const q = j / 14 * 6.2831853, x = Math.cos(q), y = Math.sin(q), u = w * Math.sign(x) * Math.pow(Math.abs(x), 0.8), v = h * Math.sign(y) * Math.pow(Math.abs(y), 0.85); L.push([c[0] + o[0] * v + m * Math.cos(a) * u * tilt, c[1] + u, c[2] + o[2] * v + Math.sin(a) * u * tilt]); } return L; };
    const rows = [cut(13, 0.139, -0.069, 0.003, 0.003, -0.5), cut(13.5, 0.136, -0.067, 0.018, 0.014, -0.5), cut(14, 0.128, -0.062, 0.027, 0.021, -0.5), cut(17, 0.108, -0.050, 0.029, 0.020, -0.45), cut(23, 0.086, -0.033, 0.035, 0.0195, -0.35), cut(34, 0.064, -0.016, 0.040, 0.0185, -0.2), cut(50, 0.050, -0.003, 0.0405, 0.0145, -0.08), cut(66, 0.0435, 0.001, 0.0395, 0.0110, 0), cut(80, 0.0395, 0.001, 0.0370, 0.0060, 0)];
    pb.sheet(rows, skin, i => at(m, [14, 14, 14, 17, 23, 34, 50, 66, 80][i], [0.128, 0.128, 0.128, 0.108, 0.086, 0.064, 0.050, 0.0435, 0.0395][i], [-0.062, -0.062, -0.062, -0.050, -0.033, -0.016, -0.003, 0.001, 0.001][i]), true);
    // four fingers over the far side of the rim and back to this one, from the first to the last
    [[0.0305, 0.0090, 1], [0.0100, 0.0094, 1.03], [-0.0105, 0.0088, 1], [-0.0295, 0.0076, 0.92]].forEach(([t, w, k]) => {
      pb.pipe([[56, 0.0445, 0.8], [74, 0.0440, 0.95], [100, 0.0395, 1.04], [122, 0.0340, 0.98], [146, 0.0292, 1.02], [172, 0.0262, 0.94], [200, 0.0256, 0.96], [226 * k, 0.0258, 0.98], [250 * k, 0.0262, 0.90], [268 * k, 0.0262, 0.72], [276 * k, 0.0260, 0.36], [279 * k, 0.0258, 0.02]].map(q => at(m, q[0], q[1], t * (q[0] < 80 ? 0.94 : 1))), [0.8, 0.95, 1.04, 0.98, 1.02, 0.94, 0.96, 0.98, 0.90, 0.72, 0.36, 0.02].map(q => q * w), skin, 10);
      const c = at(m, 72, 0.0475, t); pb.add(G.sph, mtx(c[0], c[1], c[2], 0, w * 1.05, w * 1.0, w * 1.05), skin);
    });
    // the thumb, laid along the near side of the rim, pointing up it
    pb.pipe([at(m, 24, 0.080, -0.034), at(m, 14, 0.060, -0.018), at(m, 2, 0.044, -0.001), at(m, -8, 0.0335, 0.016), at(m, -13, 0.0295, 0.033), at(m, -14, 0.0278, 0.048), at(m, -13, 0.0268, 0.060), at(m, -12, 0.0262, 0.067), at(m, -12, 0.0258, 0.0695)], [0.0120, 0.0165, 0.0155, 0.0125, 0.0108, 0.0112, 0.0092, 0.0050, 0.0003], skin, 12);
    { const c = at(m, -14, 0.0372, 0.0545); pb.as('human', 0.28); pb.add(G.sph, mtx(c[0], c[1], c[2], 0, 0.0066, 0.0088, 0.0022), nail); pb.as('human', 0.55); }
    pb.ax = 0; out.hand.push(carHub(pb.geom()));
  }
  const pb = new PB('human'), cloth = hue[0]; pb.as('human', 0.5); pb.ax = 2; pb.pipe([[0, 0, -0.0245], [0, 0, -0.022], [0, 0, -0.014], [0, 0, -0.002], [0, 0, 0.012], [0, 0, 0.03], [0, 0, 0.06]], [0.0004, 0.0125, 0.0215, 0.0255, 0.0250, 0.0255, 0.028], skin, 16); pb.as('human', 0.92); pb.ax = 1;
  pb.pipe([[0, 0, 0.0385], [0, 0, 0.034], [0, 0, 0.036], [0, 0, 0.056], [0, 0, 0.0585], [0, 0, 0.0605], [0, 0.0010, 0.082], [0, 0, 0.100], [0, -0.0015, 0.118], [0, 0, 0.150], [0, 0.0015, 0.172], [0, 0, 0.215], [0, -0.001, 0.26], [0, 0, 0.32], [0, 0, 0.40]], [0.0285, 0.0320, 0.0345, 0.0355, 0.0340, 0.0360, 0.0400, 0.0385, 0.0415, 0.0410, 0.0435, 0.0450, 0.0480, 0.0500, 0.0520], cloth, 20); pb.ax = 0;
  out.sleeve = carHub(pb.geom()); return out;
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
function carWith(type, q, cop) {       // a body as the traffic has it: somebody in it, or in police dress as well -> { geo, bar }
  const key = type + q + (cop ? 'c' : ''); if (CARX[key]) return CARX[key]; const cg = carGeometry(type, q), pb = new PB('body'); let bar = null;
  if (q === 1) { carPerson(cg, pb, -0.37, true); carPerson(cg, pb, 0.37, false); } if (cop) bar = copShape(cg, pb); const all = cop ? copPaint(cg) : cg.all;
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
  constructor(parent) { this.parent = parent; this.list = []; this.sets = new Map(); this.fr = new THREE.Frustum(); this.pm = new THREE.Matrix4(); this.inv = new THREE.Matrix4(); this.t = 0; this.drawn = 0; this.body({ type: 'sedan' }, 0); this.set('ao', carFlat, carAOMat, { cap: 64, order: 2 }); this.set('beam', carFlat, carBeamMat, { cap: 32, order: 4, tint: true }); }      // (one of each material from the start, so that their shaders are asked for together with all the others)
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
  body(c, q) { const key = c.type + q + (c.cop ? 'c' : ''); return this.sets.get(key) || this.set(key, carWith(c.type, q, c.cop).geo, carPaintMat, { state: true, cap: q > 0 ? 16 : 32 }); }
  put(s, e, c) { if (s.n >= s.cap) this.grow(s, s.cap * 2); s.M.array.set(e, s.n * 16); if (c && s.K) { const i = s.n * 4, k = s.K.array; k[i] = c.spin; k[i + 1] = c.steer; k[i + 2] = c.lamp; k[i + 3] = 1 + c.seed + (c.brake ? 1 : 0); s.C.array[s.n * 3] = c.hue.r; s.C.array[s.n * 3 + 1] = c.hue.g; s.C.array[s.n * 3 + 2] = c.hue.b; } return s.n++; }
  move(c, x, z, h, dt) {          // its wheels, its steering and its brake lights, from how it has moved
    if (c.px === null || dt <= 0) { if (c.px === null) { c.px = x; c.pz = z; c.ph = h; } return; }
    const dx = x - c.px, dz = z - c.pz, ds = dx * Math.sin(h) + dz * Math.cos(h); let dh = h - c.ph; while (dh > Math.PI) dh -= 2 * Math.PI; while (dh < -Math.PI) dh += 2 * Math.PI; c.px = x; c.pz = z; c.ph = h; if (Math.abs(ds) > 6) return;
    c.spin = (c.spin + ds / c.S.wr) % (Math.PI * 2); if (Math.abs(ds) > 0.004) c.steer += (clamp(Math.atan(c.base * dh / ds), -0.6, 0.6) - c.steer) * Math.min(1, dt * 9);
    const v = c.src ? Math.abs(c.src.v || 0) : Math.abs(ds / dt), a = (v - c.v) / dt; c.v = v; c.a += (clamp(a, -12, 12) - c.a) * Math.min(1, dt * 7); c.brake = !c.empty && (v < 0.4 || c.a < (c.brake ? -0.35 : -1.1));
  }
  update(cam = camera) {
    const now = GU.uTime.value, dt = clamp(now - this.t, 0, 0.1), n = NIGHT.level, glow = n >= 1 ? 1 : n > 0 ? 0.62 : 0.05, W = this.parent; this.t = now; cam.updateMatrixWorld(); this.fr.setFromProjectionMatrix(this.pm.multiplyMatrices(cam.projectionMatrix, this.inv.copy(cam.matrixWorld).invert()));
    const pl = this.fr.planes, ox = W.position.x, oz = W.position.z, cx = cam.position.x, cy = cam.position.y, cz = cam.position.z, k = Math.tan(cam.fov * D2R / 2) / 0.60 * (POST.Q.level < 2 ? 1.6 : 1), at = _cv; for (const s of this.sets.values()) s.n = 0; let drawn = 0;
    const ao = this.set('ao', carFlat, carAOMat, { cap: 64, order: 2 }), bm = n > 0 ? this.set('beam', carFlat, carBeamMat, { cap: 32, order: 4, tint: true }) : null, gl = n > 0 && this.glare, V = Squares.veil, veil = V && V.look(cam) ? V.hides : null;      // (veil: 10_core.js)
    for (const c of this.list) {
      if (c.off) continue; const g = c.g; let e, x, z, y = 0; if (g) { if (!g.visible) continue; g.updateMatrix(); e = g.matrix.elements; x = e[12]; y = e[13]; z = e[14]; this.move(c, x, z, g.rotation.y, dt); } else { e = c.m.elements; x = c.x; y = e[13]; z = c.z; }
      const X = ox - x, Z = oz + z, dx = X - cx, dz = Z - cz, d = Math.hypot(dx, dz, y + 0.8 - cy);      // (ox, oz: the group they are in may have been moved, as that of a road between two towns is)
      if (d > FLEETS.far / Math.min(k, 1) || veil && d > 160 && veil(X, Z, 3, y + 2.5)) continue; let seen = true; if (d > 6) for (let i = 0; i < 6; i++) { const p = pl[i]; if (X * p.normal.x + (y + 0.8) * p.normal.y + Z * p.normal.z + p.constant < -3.1) { seen = false; break; } }
      if (d < 132 && (seen || d < 46)) this.put(this.sets.get('s' + c.type) || this.set('s' + c.type, carShade(carGeometry(c.type, -1).all), SHADE_ONLY, { cap: 48, cast: true }), e); if (!seen) continue; drawn++;
      c.lamp = c.empty ? -1 : c.flash >= 0 ? 0.25 + 1.6 * c.flash : glow; const was = c.brake; if (c.flash > 0.4) c.brake = true; const far = d * k, q = far < FLEETS.near ? 1 : far < FLEETS.mid ? 0 : -1; this.put(this.body(c, q), e, c); c.brake = was;
      if (d < FLEETS.shade) { const a = carAOSize(c.S, c.S.s.W); at.makeScale(a[0], 1, a[1]).setPosition(0, 0.012, a[2]); at.multiplyMatrices(_cw.fromArray(e), at); this.put(ao, at.elements); }
      if (!c.empty && bm && d < FLEETS.lights) { const s = bm, f = c.flash >= 0 ? 0.2 + 2 * c.flash : 1; at.makeScale(8, 1, 20).setPosition(0, 0.03, c.S.zF + 9.9); at.multiplyMatrices(_cw.fromArray(e), at); const i = this.put(s, at.elements) * 3; s.C.array[i] = s.C.array[i + 1] = s.C.array[i + 2] = f; }
      if (gl && !c.empty) { const S = c.S, y = S.lampY || (S.lampY = carLampY(S.s)); at.makeScale(S.s.W * 0.36, (y[0] + y[1]) / 2, (S.zF - S.zR) / 2).setPosition(0, 0, (S.zF + S.zR) / 2); at.elements[9] = (y[0] - y[1]) / 2; at.multiplyMatrices(_cw.fromArray(e), at); this.put(gl, at.elements); }
    }
    for (const s of this.sets.values()) { const m = s.mesh; m.count = s.n; m.visible = s.n > 0; if (!s.n) continue; for (const [a, w] of [[s.M, 16], [s.K, 4], [s.C, 3]]) if (a) { a.updateRange.count = s.n * w; a.needsUpdate = true; } }
    this.drawn = drawn;
  }
}
const _cv = new THREE.Matrix4(), _cw = new THREE.Matrix4();

// ----------------------------------------------------------------------------- a car one can see through, for a run that has been driven before
const _hide = new THREE.MeshBasicMaterial({ colorWrite: false, transparent: true });       // (draws nothing but how far off things are, so that only the nearest skin of the car is seen, and not its insides)
function carGhost(type, color, glow = color.clone().multiplyScalar(0.35)) {    // -> { g, m }: m.opacity, m.color and m.emissive as wanted
  const geo = carGeometry(type, 1).all, g = new THREE.Group(), m = new THREE.MeshStandardMaterial({ color, emissive: glow, roughness: 0.25, metalness: 0.0, transparent: true, opacity: 0.5, depthFunc: THREE.LessEqualDepth });
  m.onBeforeCompile = sh => { withGU(sh); sh.fragmentShader = sh.fragmentShader.replace('gl_FragColor = vec4( outgoingLight, diffuseColor.a );', 'float fr = pow( 1.0 - clamp( abs( dot( normalize( vNormal ), normalize( vViewPosition ) ) ), 0.0, 1.0 ), 1.7 ); outgoingLight += totalEmissiveRadiance * 3.0 * fr; gl_FragColor = vec4( outgoingLight, clamp( diffuseColor.a * ( 0.30 + 0.90 * fr ), 0.0, 1.0 ) );'); };
  m.customProgramCacheKey = () => 'ghost'; const a = new THREE.Mesh(geo, _hide), b = new THREE.Mesh(geo, m); a.renderOrder = 4.5; b.renderOrder = 5; g.add(a); g.add(b); return { g, m };
}
