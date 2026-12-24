// =====================================================================================
// People. There is one modelled figure, with everything anybody might wear on it: what is shown of that (hair, jacket, skirt, backpack, cap), its colors and
// how it holds itself are told for each person, and the graphics card bends it at the hips, knees, ankles, waist, neck, shoulders and elbows. A street full
// of people is drawn in a few calls that way, those close by in full and those farther off more simply.
//   MAN.dress(look, seed)       what somebody wears, from the colors the game gives them ([shirt, trousers, skin, hair, shoes, sleeves])
//   MAN.know(look, how)         somebody in particular: what else they wear, and how their hair is
//   MAN.move(somebody, ...), MAN.limp(...)     how they hold themselves: standing about, walking, running; or thrown through the air
//   new Crowd(parent)           everybody in one place: add() -> somebody, update(camera) -> drawn
// =====================================================================================
const MAN = (() => {
  const TAU = Math.PI * 2, HY = 1.62, HZ = 0.012, SKIN = 0, TOP = 1, LEG = 2, HAIR = 3, SHOE = 4, TRIM = 5, DARK = 6, LIGHT = 7, INNER = 8, METAL = 9;      // HY, HZ: the middle of the head. The rest: whose color a part has (INNER: the shirt under an open jacket)
  // what can be chosen, by group: hair 1, upper 2, lower 3, carried 4, face 5, in the hand 6
  const HAIRS = { bald: 0, short: 1, curly: 2, slick: 3, bob: 4, long: 5, crop: 6, bun: 7, pony: 8, tied: 9, cap: 10, hat: 11, beanie: 12 };
  const tab = T => { const f = T[0].slice(1).map((_, k) => pchip(T.map(r => [r[0], r[k + 1]]))); return y => f.map(g => g(y)); };      // cuts through a limb, [[how far along, a, b, ...], ...], read smoothly between
  const sup = (a, w, d, k) => { const c = Math.cos(a), s = Math.sin(a), e = 2 / k; return [w * Math.sign(c) * Math.pow(Math.abs(c), e), d * Math.sign(s) * Math.pow(Math.abs(s), e)]; };      // a point on a rounded outline; a quarter turn is straight ahead (+z)
  const bell = (x, c, w) => Math.exp(-((x - c) / w) * ((x - c) / w));

  class Fig {
    constructor() { this.p = []; this.n = []; this.j = []; this.s = []; this.m = []; this.ix = []; }
    // a skin: P(a, v) -> [x, y, z], a going round (all the way, or over arc: [from, to]) and v along it. o: slot, g: [group, from, to], limb and w(x, y, z) -> [w1, w2, w3] (how far each joint takes it along),
    // shade(x, y, z, a, v), fem(x, y, z) -> how a woman's figure differs, vs: where along it the cuts are, out: a point it faces away from
    skin(P, nu, nv, o) {
      const open = o.arc, cols = open ? nu + 1 : nu, a0 = open ? open[0] : 0, a1 = open ? open[1] : TAU, vs = o.vs || Array.from({ length: nv + 1 }, (_, j) => j / nv), X = [], at = this.p.length / 3, T = []; nv = vs.length - 1;
      for (let j = 0; j <= nv; j++) for (let i = 0; i < cols; i++) X.push(P(a0 + (a1 - a0) * i / nu, vs[j]));
      const N = X.map(() => [0, 0, 0]), tri = (a, b, c) => { const A = X[a], u = V3.sub(X[b], A), v = V3.sub(X[c], A), n = V3.cross(u, v); if (Math.hypot(...n) < 1e-11) return; for (const q of [a, b, c]) for (let k = 0; k < 3; k++) N[q][k] += n[k]; T.push(a, b, c); };
      for (let j = 0; j < nv; j++) for (let i = 0; i < nu; i++) { const a = j * cols + i, b = j * cols + (i + 1) % cols, c = a + cols, d = b + cols; tri(a, c, b); tri(b, c, d); }
      let vol = 0; const O = o.out || X.reduce((s, q) => V3.mad(s, q, 1 / X.length), [0, 0, 0]); for (let i = 0; i < T.length; i += 3) { const A = V3.sub(X[T[i]], O), B = V3.sub(X[T[i + 1]], O), C = V3.sub(X[T[i + 2]], O); vol += V3.dot(A, V3.cross(B, C)); }
      const f = vol < 0 ? -1 : 1; if (f < 0) for (let i = 0; i < T.length; i += 3) { const t = T[i + 1]; T[i + 1] = T[i + 2]; T[i + 2] = t; }
      for (const j of [0, nv]) { const L = Array.from({ length: cols }, (_, i) => j * cols + i), c = X[L[0]]; if (L.some(q => Math.hypot(...V3.sub(X[q], c)) > 1e-4)) continue; const s = L.reduce((t, q) => V3.mad(t, N[q], 1), [0, 0, 0]); for (const q of L) N[q] = s; }      // (a closed end is one point)
      X.forEach((q, i) => {
        const n = V3.unit(N[i]), w = o.w ? o.w(q[0], q[1], q[2]) : [1, 0, 0], d = o.fem ? o.fem(q[0], q[1], q[2]) : [0, 0, 0], j = Math.floor(i / cols), g = o.g || [0, 0, 0];
        this.p.push(q[0], q[1], q[2]); this.n.push(n[0] * f, n[1] * f, n[2] * f); this.j.push(o.limb || 0, w[0], w[1] || 0, w[2] || 0); this.s.push(o.slot, g[0], g[1], g[2]); this.m.push(d[0], d[1], d[2], o.shade ? o.shade(q[0], q[1], q[2], a0 + (a1 - a0) * (i % cols) / nu, vs[j]) : 1);
      });
      for (const t of T) this.ix.push(at + t);
    }
    ball(c, r, nu, nv, o) { this.skin((a, v) => { const t = v * Math.PI, s = Math.sin(t); return [c[0] + r[0] * s * Math.cos(a), c[1] - r[1] * Math.cos(t), c[2] + r[2] * s * Math.sin(a)]; }, nu, nv, o); }
    // a box with soft corners, by its middle and half its size (R: turns a point of it, before it is put in place)
    box(c, h, o, R) { const k = 5; this.skin((a, v) => { const t = v * 4, y = t < 0.5 ? -1 : t > 3.5 ? 1 : (t - 2) / 1.5 * 0.96, s = t < 0.5 || t > 3.5 ? 0 : t < 1 || t > 3 ? 0.93 : 1, q = sup(a, h[0] * s, h[2] * s, k); let p = [q[0], y * h[1], q[1]]; if (R) p = R(p); return [c[0] + p[0], c[1] + p[1], c[2] + p[2]]; }, 12, 4, Object.assign({ vs: [0, 0.126, 0.25, 0.75, 0.874, 1], out: c }, o)); }
    geom() {
      const g = new THREE.BufferGeometry(), A = (n, a, k, T = Float32Array) => g.setAttribute(n, new THREE.BufferAttribute(new T(a), k)); A('position', this.p, 3); A('normal', this.n, 3); A('aJ', this.j, 4); A('aS', this.s, 4, Uint8Array); A('aM', this.m, 4); g.setIndex(this.ix); g.tris = this.ix.length / 3; return g;
    }
  }

  // ----------------------------------------------------------------------------- the figure at rest: standing straight, arms hanging, soles on the ground
  const SM = smooth01, body = tab([[0.90, 0.1775, 0.1135, 0.1290, -0.006, 2.4], [0.95, 0.1765, 0.1130, 0.1210, -0.005, 2.4], [1.00, 0.1700, 0.1095, 0.1080, -0.003, 2.4], [1.08, 0.161, 0.106, 0.096, 0.000, 2.4], [1.18, 0.172, 0.112, 0.103, 0.000, 2.4], [1.28, 0.188, 0.117, 0.114, -0.002, 2.5], [1.35, 0.193, 0.107, 0.119, -0.006, 2.6], [1.395, 0.184, 0.090, 0.112, -0.010, 2.6], [1.425, 0.158, 0.076, 0.098, -0.012, 2.5], [1.448, 0.112, 0.067, 0.083, -0.010, 2.3], [1.464, 0.076, 0.061, 0.069, -0.006, 2.1], [1.478, 0.063, 0.060, 0.063, -0.004, 2]]);
  const bodyAt = (a, y, off = 0) => { const [w, f, b, z, k] = body(y), q = sup(a, w + off, (Math.sin(a) > 0 ? f : b) + off, k); const s = Math.sin(a); return [q[0], y - (s > 0 ? 0.034 * s * s : 0.006) * smooth01(1.415, 1.478, y), z + q[1]]; };
  const bodyFem = (x, y, z) => { const w = body(clamp(y, 0.9, 1.478))[0], s = clamp(x / w, -1, 1); return [s * (-0.022 * bell(y, 1.38, 0.10) - 0.017 * bell(y, 1.10, 0.09) + 0.010 * bell(y, 0.94, 0.09)), 0, z > 0 ? 0.034 * bell(Math.abs(x), 0.074, 0.056) * bell(y, 1.262, 0.062) - 0.012 * bell(y, 1.09, 0.08) : -0.006 * bell(y, 1.12, 0.09) - 0.010 * bell(y, 0.93, 0.07)]; };
  const chest = (x, y) => [SM(0.92, 1.10, y), 0, 0];
  const skull = tab([[-0.112, 0.012, 0.050, 0.000, 2], [-0.106, 0.030, 0.074, 0.012, 2.2], [-0.092, 0.046, 0.083, 0.030, 2.3], [-0.070, 0.0565, 0.084, 0.045, 2.4], [-0.045, 0.063, 0.084, 0.060, 2.4], [-0.020, 0.0675, 0.083, 0.076, 2.3], [0.005, 0.071, 0.0815, 0.088, 2.2], [0.025, 0.073, 0.080, 0.095, 2.2], [0.045, 0.074, 0.085, 0.099, 2.2], [0.070, 0.074, 0.084, 0.100, 2.2], [0.095, 0.070, 0.073, 0.093, 2.1], [0.115, 0.058, 0.056, 0.075, 2], [0.128, 0.040, 0.036, 0.051, 2], [0.1355, 0.018, 0.016, 0.024, 2], [0.1375, 0.0001, 0.0001, 0.0001, 2]]);
  function headAt(a, y, off = 0, plain = false) {      // y from the middle of the head
    const [w, f, b, k] = skull(y), q = sup(a, w, Math.sin(a) > 0 ? f : b, k); let x = q[0], z = q[1];
    if (!plain && z > 0.03) { const X = Math.abs(x); z += -0.0075 * bell(X, 0.031, 0.013) * bell(y, 0.021, 0.011) + 0.004 * bell(X, 0, 0.021) * bell(y, -0.056, 0.009) + 0.004 * bell(X, 0, 0.02) * bell(y, -0.092, 0.012) + 0.003 * bell(X, 0.046, 0.014) * bell(y, -0.006, 0.016); }
    if (off) { const l = Math.hypot(x, y - 0.02, z) || 1; x += x / l * off; z += z / l * off; y += (y - 0.02) / l * off; }
    return [x, HY + y, HZ + z];
  }
  const onHead = () => [1, 1, 0], headFem = (x, y, z) => { const r = y - HY; return [-x * (0.05 + 0.13 * SM(-0.02, -0.09, r)), r < -0.06 ? 0.004 : 0, 0]; };
  const leg = tab([[0.050, 0.056, 0.063, 0.092, -0.014], [0.110, 0.053, 0.060, 0.092, -0.014], [0.280, 0.059, 0.066, 0.091, -0.014], [0.380, 0.058, 0.065, 0.090, -0.012], [0.475, 0.060, 0.068, 0.089, 0.002], [0.600, 0.070, 0.079, 0.088, 0.004], [0.750, 0.082, 0.094, 0.087, 0.000], [0.840, 0.086, 0.099, 0.085, -0.006], [0.900, 0.080, 0.088, 0.082, -0.008], [0.930, 0.074, 0.078, 0.082, -0.008]]);
  const shin = tab([[0.060, 0.034, 0.041, 0.092, -0.016], [0.110, 0.035, 0.043, 0.092, -0.016], [0.280, 0.052, 0.058, 0.091, -0.022], [0.340, 0.053, 0.058, 0.091, -0.020], [0.430, 0.046, 0.053, 0.090, -0.004], [0.480, 0.049, 0.056, 0.089, 0.002], [0.560, 0.056, 0.064, 0.088, 0.003], [0.640, 0.058, 0.066, 0.088, 0.003], [0.750, 0.064, 0.074, 0.087, 0.000], [0.930, 0.064, 0.082, 0.082, -0.006]]);
  const hips = (x, y) => [1 - SM(0.80, 0.95, y), 1 - SM(0.42, 0.53, y), 0], foot = () => [1, 1, 1];
  const arm = tab([[0.878, 0.031, 0.038, 0.204, 0.004], [0.950, 0.037, 0.042, 0.203, 0.002], [1.050, 0.044, 0.048, 0.200, -0.004], [1.120, 0.045, 0.049, 0.198, -0.008], [1.160, 0.046, 0.051, 0.197, -0.009], [1.250, 0.052, 0.058, 0.194, -0.010], [1.325, 0.0575, 0.066, 0.187, -0.011], [1.370, 0.0555, 0.066, 0.178, -0.012], [1.400, 0.0465, 0.058, 0.167, -0.013], [1.418, 0.0330, 0.044, 0.155, -0.014], [1.428, 0.0180, 0.026, 0.143, -0.014], [1.431, 0.0002, 0.0002, 0.138, -0.014]]);
  const bare = tab([[0.868, 0.024, 0.030, 0.204, 0.005], [0.900, 0.025, 0.031, 0.204, 0.004], [0.960, 0.030, 0.035, 0.203, 0.002], [1.050, 0.038, 0.042, 0.200, -0.004], [1.120, 0.037, 0.041, 0.198, -0.008], [1.160, 0.038, 0.043, 0.197, -0.009], [1.260, 0.045, 0.050, 0.193, -0.010]]);
  const arms = (x, y) => [1 - 0.75 * SM(1.355, 1.430, y), 1 - SM(1.075, 1.165, y), 0], hand = () => [1, 1, 0], armFem = x => [-Math.sign(x) * 0.016 - (Math.abs(x) - 0.19) * Math.sign(x) * 0.12, 0, 0];
  const lineOf = T => { const f = pchip(T.map(q => [q[0] * D2R, q[1]])); return a => { let t = Math.abs(a - Math.PI / 2) % TAU; if (t > Math.PI) t = TAU - t; return f(t); }; };      // where the hair begins, by how far round from the front (degrees)
  const HL = lineOf([[0, 0.090], [22, 0.092], [38, 0.082], [50, 0.056], [62, 0.018], [72, -0.004], [84, 0.004], [92, 0.022], [104, 0.006], [120, -0.046], [150, -0.070], [180, -0.076]]), HB = lineOf([[0, 0.062], [26, 0.058], [44, 0.020], [58, -0.030], [74, -0.066], [100, -0.088], [180, -0.096]]), HLG = lineOf([[0, 0.084], [20, 0.074], [40, 0.040], [56, -0.020], [72, -0.070], [100, -0.094], [180, -0.100]]);

  function build(q) {
    const F = new Fig(), n = (a, b, c) => [a, b, c][q], both = f => { for (const m of [1, -1]) f(m); }, under = (x, y) => 0.62 + 0.38 * SM(1.02, 1.30, y);
    // trunk, neck, and the seat of the trousers
    F.skin((a, v) => bodyAt(a, v), n(9, 16, 28), 0, { vs: q ? [0.90, 0.95, 1.0, 1.05, 1.10, 1.15, 1.2, 1.25, 1.30, 1.35, 1.385, 1.415, 1.438, 1.455, 1.468, 1.478].filter((_, i) => q > 1 || i % 2 === 1 || i === 0 || i > 11) : [0.90, 1.06, 1.24, 1.36, 1.43, 1.478], slot: INNER, w: chest, fem: bodyFem, shade: (x, y) => 0.90 + 0.10 * SM(0.93, 1.0, y) });
    const nape = tab([[1.385, 0.112, 0.080, 0.086, -0.012], [1.415, 0.090, 0.066, 0.078, -0.010], [1.440, 0.069, 0.058, 0.069, -0.006], [1.465, 0.0580, 0.0555, 0.0620, -0.002], [1.500, 0.0540, 0.0550, 0.0585, 0.002], [1.555, 0.0530, 0.0560, 0.0580, 0.006]]);
    F.skin((a, v) => { const y = lerp(1.385, 1.555, v), [w, f, b, z] = nape(y), q = sup(a, w, Math.sin(a) > 0 ? f : b, 2.1); return [q[0], y, z + q[1]]; }, n(6, 12, 20), n(2, 5, 8), { slot: SKIN, w: (x, y) => [1, SM(1.45, 1.54, y), 0], fem: (x, y, z) => [-x * 0.14, 0, -z * 0.12], shade: (x, y) => 0.90 - 0.22 * SM(1.49, 1.55, y) });
    const seat = tab([[0.772, 0.020, 0.030, 0.040, -0.006], [0.792, 0.080, 0.072, 0.082, -0.006], [0.83, 0.146, 0.096, 0.108, -0.006], [0.90, 0.169, 0.105, 0.121, -0.006], [0.95, 0.167, 0.104, 0.112, -0.005], [1.00, 0.160, 0.100, 0.098, -0.003], [1.03, 0.152, 0.096, 0.090, -0.002]]);
    F.skin((a, v) => { const y = lerp(0.772, 1.03, v), [w, f, b, z] = seat(y), q = sup(a, w, Math.sin(a) > 0 ? f : b, 2.4); return [q[0], y, z + q[1]]; }, n(8, 14, 24), n(3, 5, 9), { slot: LEG, w: chest, fem: (x, y, z) => [x * 0.05, 0, z < 0 ? -0.012 * bell(y, 0.9, 0.07) : -0.006], shade: (x, y) => 0.72 + 0.28 * SM(0.78, 0.88, y) });
    // legs in trousers; bare, with shorts or a skirt; shoes
    both(m => {
      const L = m > 0 ? 1 : 2, tube = (T, y0, y1, k) => (a, v) => { const y = lerp(y0, y1, v), [w, d, x, z] = T(y), q = sup(a, w, d, k); return [m * x + q[0], y, z + q[1]]; }, inner = (x, y) => 0.74 + 0.26 * SM(-0.02, 0.05, m * x - 0.075 + 0.09 * (1 - SM(0.45, 0.8, y)));
      F.skin(tube(leg, 0.05, 0.93, 2.3), n(6, 10, 16), n(4, 8, 16), { slot: LEG, limb: L, w: hips, g: [3, 0, 0], shade: inner, fem: (x, y) => [(m * x - 0.09) * m * -0.10 * (1 - SM(0.55, 0.8, y)), 0, 0] });
      F.skin(tube(shin, 0.06, 0.93, 2.1), n(6, 10, 16), n(4, 9, 16), { slot: SKIN, limb: L, w: hips, g: [3, 1, 3], shade: inner });
      F.skin((a, v) => { const y = lerp(0.53, 0.93, v), [w, d, x, z] = leg(y), q = sup(a, w + 0.012 * (1 - v), d + 0.012 * (1 - v), 2.3); return [m * x + q[0], y, z + q[1]]; }, n(6, 10, 16), n(2, 4, 7), { slot: LEG, limb: L, w: hips, g: [3, 1, 1], shade: inner });
      const sole = tab([[-0.090, 0.0001, 0.02], [-0.086, 0.020, 0.052], [-0.072, 0.031, 0.080], [-0.040, 0.0355, 0.098], [0.000, 0.0365, 0.095], [0.040, 0.0405, 0.079], [0.080, 0.0460, 0.062], [0.120, 0.0475, 0.051], [0.152, 0.0405, 0.043], [0.170, 0.0270, 0.035], [0.178, 0.0001, 0.028]]), out = (x, z) => m * (0.092 + (z + 0.015) * 0.13) + x;
      F.skin((a, v) => { const z = lerp(-0.090, 0.178, v), [w, h] = sole(z), q = sup(a, w, h / 2, 2.6); return [out(q[0], z), Math.max(0.010, h / 2 + q[1]), z]; }, n(6, 10, 16), n(5, 9, 16), { slot: SHOE, limb: L, w: foot, out: [m * 0.1, 0.03, 0.04], shade: (x, y) => 0.75 + 0.25 * SM(0.01, 0.05, y) });
      F.skin((a, v) => { const z = lerp(-0.090, 0.178, v), [w] = sole(z), q = sup(a, w + (w > 0.001 ? 0.0035 : 0), 0.012, 4); return [out(q[0], z), 0.012 + q[1], z]; }, n(4, 8, 8), n(4, 8, 14), { slot: LIGHT, limb: L, w: foot, out: [m * 0.1, 0.012, 0.04] });
    });
    F.skin((a, y) => { const k = 1 - SM(0.50, 0.95, y), [w, f, b, z] = body(Math.max(y, 0.90)), q = sup(a, w + 0.007 + 0.024 * k, (Math.sin(a) > 0 ? f : b) + 0.007 + 0.034 * k, 2.4), p = 1 + 0.030 * k * Math.cos(a * 9); return [q[0] * p, y, z + q[1] * p]; }, n(10, 18, 36), 0, { vs: q > 1 ? [0.50, 0.57, 0.64, 0.71, 0.78, 0.84, 0.90, 0.95, 1.0, 1.045] : q ? [0.50, 0.62, 0.75, 0.90, 1.0, 1.045] : [0.50, 0.70, 0.90, 1.045], slot: LEG, limb: 5, w: (x, y) => [0.72 * (1 - SM(0.72, 1.0, y)), SM(0.92, 1.1, y), 0], g: [3, 2, 3], fem: (x, y, z) => bodyFem(x, Math.max(y, 0.9), z), shade: (x, y, z, a) => 0.88 + 0.12 * Math.cos(a * 9) * SM(1.0, 0.7, y) });
    // arms: short sleeves over bare arms, or long ones; hands
    both(m => {
      const L = m > 0 ? 3 : 4, tube = (T, y0, y1, e = 0) => (a, v) => { const y = lerp(y0, y1, v), [w, d, x, z] = T(y), q = sup(a, w + e * (1 - v), d + e * (1 - v), 2.1); return [m * x + q[0], y, z + q[1]]; }, inner = x => 0.72 + 0.28 * SM(-0.05, 0.02, m * x - 0.19);
      F.skin(tube(arm, 0.878, 1.431), n(6, 9, 14), 0, { vs: [0, 0.10, 0.22, 0.32, 0.40, 0.47, 0.54, 0.64, 0.76, 0.86, 0.93, 0.975, 1].filter((_, i) => q > 1 || i % 2 === 0 || q && i > 8), slot: TOP, limb: L, w: arms, g: [2, 1, 5], fem: armFem, shade: inner });
      F.skin(tube(bare, 0.868, 1.26), n(6, 9, 14), n(3, 6, 10), { slot: SKIN, limb: L, w: arms, g: [2, 0, 0], fem: armFem, shade: inner }); F.skin(tube(bare, 0.868, 1.26), n(6, 9, 14), n(3, 6, 10), { slot: SKIN, limb: L, w: arms, g: [2, 6, 6], fem: armFem, shade: inner });
      for (const g of [0, 6]) F.skin(tube(arm, 1.205, 1.431, 0.006), n(6, 9, 14), n(3, 5, 8), { slot: g ? INNER : TOP, limb: L, w: arms, g: [2, g, g], fem: armFem, shade: inner });
      const H = (o = {}) => Object.assign({ slot: SKIN, limb: L, w: hand, fem: armFem }, o), palm = tab([[0.790, 0.0125, 0.036, 0.200, 0.010], [0.815, 0.0145, 0.040, 0.202, 0.009], [0.845, 0.0155, 0.037, 0.204, 0.007], [0.872, 0.0170, 0.029, 0.204, 0.005], [0.890, 0.0190, 0.027, 0.204, 0.005]]);
      F.skin((a, v) => { const y = lerp(0.785, 0.890, v), [w, d, x, z] = palm(y), s = v === 0 ? 0.6 : 1, q = sup(a, w * s, d * s, 2.6); return [m * x + q[0], y, z + q[1]]; }, n(5, 8, 12), n(2, 4, 6), H());
      const digit = (z0, z1, y0, y1, r, bend) => F.skin((a, v) => { const t = v, k = v > 0.9 ? 0.55 : 1 - 0.18 * v, q = sup(a, r * 0.92 * k, r * k, 2); return [m * (0.2005 - bend * t * t) + q[0], lerp(y0, y1, t), lerp(z0, z1, t) + 0.006 * t * t + q[1]]; }, n(5, 6, 8), 0, H({ vs: q > 1 ? [0, 0.35, 0.65, 0.88, 1] : [0, 0.6, 1] }));
      if (q > 1) { digit(0.036, 0.038, 0.798, 0.722, 0.0092, 0.022); digit(0.018, 0.019, 0.796, 0.712, 0.0096, 0.026); digit(0.000, 0.000, 0.797, 0.718, 0.0092, 0.028); digit(-0.017, -0.018, 0.802, 0.736, 0.0080, 0.026); }
      else F.skin((a, v) => { const q = sup(a, 0.0095 * (1 - 0.3 * v), 0.036 * (1 - 0.22 * v), 2.8); return [m * (0.2005 - 0.026 * v * v) + q[0], lerp(0.800, 0.718, v), 0.009 + 0.004 * v + q[1]]; }, n(4, 8, 8), n(1, 2, 3), H());
      if (q) F.skin((a, v) => { const k = v > 0.9 ? 0.6 : 1 - 0.2 * v, q = sup(a, 0.0098 * k, 0.0105 * k, 2); return [m * (0.199 - 0.012 * v) + q[0], lerp(0.862, 0.772, v), lerp(0.024, 0.056, Math.sqrt(v)) + q[1]]; }, 6, 4, H());
    });
    // the head: face, nose, ears
    F.skin((a, v) => headAt(a, v), n(8, 18, 32), 0, { vs: q > 1 ? [-0.112, -0.106, -0.098, -0.090, -0.080, -0.070, -0.062, -0.056, -0.050, -0.042, -0.032, -0.020, -0.008, 0.004, 0.012, 0.018, 0.024, 0.030, 0.038, 0.046, 0.058, 0.072, 0.088, 0.104, 0.118, 0.129, 0.1355, 0.1375] : q ? [-0.112, -0.104, -0.088, -0.066, -0.046, -0.022, 0.002, 0.022, 0.044, 0.070, 0.098, 0.120, 0.1335, 0.1375] : [-0.112, -0.085, -0.04, 0.02, 0.08, 0.118, 0.1375], slot: SKIN, w: onHead, fem: headFem, out: [0, HY, 0.01], shade: (x, y, z) => 1 - 0.30 * SM(-0.085, -0.112, y - HY) - 0.10 * bell(Math.abs(x), 0.031, 0.016) * bell(y - HY, 0.023, 0.011) * (z > 0 ? 1 : 0) });
    if (q) {
      const nose = tab([[0, 0.0065, 0.001], [0.12, 0.0068, 0.0055], [0.45, 0.0082, 0.0120], [0.70, 0.0118, 0.0185], [0.82, 0.0150, 0.0200], [0.92, 0.0145, 0.0130], [1, 0.0110, -0.0030]]);
      F.skin((a, v) => { const y = lerp(0.034, -0.030, v), [w, h] = nose(v), f = skull(clamp(y, -0.1, 0.1))[1] - 0.0035 - 0.006 * Math.pow(Math.abs(Math.cos(a)), 3); return [Math.cos(a) * w * 1.12, HY + y, HZ + f + Math.sin(a) * h]; }, n(4, 6, 10), 0, { vs: q > 1 ? [0, 0.12, 0.3, 0.45, 0.6, 0.72, 0.82, 0.9, 0.96, 1] : [0, 0.2, 0.5, 0.8, 0.92, 1], arc: [0, Math.PI], slot: SKIN, w: onHead, fem: (x, y, z) => [-x * 0.12, 0, -0.002], out: [0, HY - 0.005, HZ + 0.05], shade: (x, y) => 0.96 - 0.22 * SM(-0.020, -0.029, y - HY) });
      both(m => F.skin((a, v) => { const t = v * Math.PI, s = Math.sin(t), y = -Math.cos(t); return [m * (0.0715 + 0.007 + 0.0045 * (s * Math.cos(a)) - 0.006 * s * Math.sin(a) * 1), HY + 0.002 + y * 0.029 + 0, HZ - 0.012 + 0.016 * s * Math.sin(a) * (0.8 + 0.25 * y) - 0.004 * y]; }, n(5, 7, 12), n(3, 5, 8), { slot: SKIN, w: onHead, fem: (x, y, z) => [-x * 0.05, 0, 0], shade: (x, y, z, a) => 0.86 }));
    }
    // hair: a second skin over the head that comes out of it along the hairline
    const shell = (line, T, o) => F.skin((a, v) => { const y0 = line(a) - 0.014 + (o.rag || 0) * (0.6 * Math.sin(a * 13 + 1) + 0.4 * Math.sin(a * 29)), u = 1 - Math.pow(1 - v, 1.35), y = lerp(y0, 0.1374, u), k = SM(0, o.soft || 0.42, v); let e = -0.003 * (1 - k) + T * k + (o.top || 0) * SM(0.05, 0.12, y); if (o.more) e += o.more(a, y) * k; return headAt(a, y, e, true); }, o.nu || n(9, 18, 34), o.nv || n(3, 7, 13), Object.assign({ slot: HAIR, w: onHead, fem: headFem, out: [0, HY, 0], shade: (x, y, z, a, v) => Math.min(1, v * 1.6) }, o)), round = a => Math.sin(a);
    shell(HL, 0.013, { g: [1, 1, 1], top: 0.012, rag: q ? 0.0045 : 0, more: (a, y) => 0.008 * bell(Math.cos(a), 0, 0.5) * Math.max(0, round(a)) * SM(0.07, 0.11, y) + (q ? 0.0022 * Math.sin(a * 11 + y * 90) : 0) });
    shell(HL, 0.026, { g: [1, 2, 2], top: 0.016, rag: q ? 0.004 : 0, more: (a, y) => q ? 0.006 * Math.sin(a * 9 + 40 * y) * Math.sin(y * 150 + a * 4) : 0 });
    shell(a => HL(a) + 0.006 * Math.cos(a), 0.010, { g: [1, 3, 3], top: 0.006, more: (a, y) => 0.006 * SM(0.05, 0.1, y) * Math.max(0, round(a)) + (q > 1 ? 0.0012 * Math.sin(Math.cos(a) * 46) : 0) });
    shell(HB, 0.019, { g: [1, 4, 4], top: 0.006, soft: 0.16, more: (a, y) => 0.006 * bell(y, -0.05, 0.035) + (q > 1 ? 0.0015 * Math.sin(a * 23) : 0) });
    shell(HLG, 0.016, { g: [1, 5, 5], top: 0.004, soft: 0.16, more: a => q > 1 ? 0.0014 * Math.sin(a * 21) : 0 });
    shell(HL, 0.0065, { g: [1, 6, 12], top: 0.002, more: a => 0 });
    F.skin((a, v) => { const y = lerp(1.60, 1.315, v), w = 0.082 + 0.016 * bell(v, 0.45, 0.35) - 0.05 * SM(0.8, 1, v), d = 0.034 - 0.024 * SM(0.6, 1, v), q = sup(a, w * (1 + (n(0, 0, 0.03)) * Math.sin(a * 9)), d, 2.6), x = q[0]; return [x, y, -0.074 - 0.046 * SM(0, 0.75, v) + 0.020 * (1 - (x / w) * (x / w)) * -0.3 + 0.030 * (x / w) * (x / w) * (1 - v) + q[1]]; }, n(6, 12, 22), n(2, 5, 9), { slot: HAIR, g: [1, 5, 5], w: (x, y) => [1, 0.35 + 0.65 * SM(1.40, 1.55, y), 0], shade: (x, y) => 0.55 + 0.45 * SM(1.32, 1.5, y) });
    F.ball([0, HY + 0.104, HZ - 0.092], [0.036, 0.033, 0.034], n(5, 9, 14), n(3, 6, 9), { slot: HAIR, g: [1, 7, 7], w: onHead }); F.ball([0, HY - 0.030, HZ - 0.112], [0.030, 0.026, 0.024], n(5, 9, 14), n(3, 6, 9), { slot: HAIR, g: [1, 9, 9], w: onHead });
    F.skin((a, v) => { const t = v, y = HY + 0.062 + 0.030 * Math.sin(t * 2.2) - 0.235 * t * t, z = HZ - 0.094 - 0.052 * Math.sin(Math.min(1, t * 1.6) * 1.57), r = 0.008 + 0.018 * bell(t, 0.45, 0.32) - 0.006 * SM(0.85, 1, t), q = sup(a, r * 1.1, r, 2); return [q[0], y + q[1] * (1 - t) * 0.7, z + q[1] * (0.3 + 0.7 * t)]; }, n(5, 8, 12), n(4, 7, 12), { slot: HAIR, g: [1, 8, 8], w: (x, y) => [1, 0.5 + 0.5 * SM(1.45, 1.6, y), 0] });
    // on the head: a cap and its peak, a hard hat, a knitted hat
    const dome = (y0, T, top, o) => F.skin((a, v) => { const y = lerp(y0, 0.1374, 1 - Math.pow(1 - v, 1.4)); return headAt(a, y, T + top * SM(0.05, 0.13, y) + (o.more ? o.more(a, y, v) : 0), true); }, n(9, 16, 28), n(3, 6, 10), Object.assign({ w: onHead, fem: headFem, out: [0, HY, 0] }, o));
    const peak = (y0, T, len, half, o, dip = 0.016) => { F.skin((a, v) => { const u = (a - Math.PI / 2) / half, p = headAt(a, y0, T - 0.004, true), k = v * len * (1 - 0.42 * u * u); return [p[0] * (1 + 0.10 * v), p[1] - dip * v * v - 0.014 * u * u * v, p[2] + k]; }, n(4, 8, 14), n(1, 3, 5), Object.assign({ arc: [Math.PI / 2 - half, Math.PI / 2 + half], w: onHead, out: [0, HY - 0.4, 0.05] }, o)); };
    dome(0.040, 0.012, 0.010, { slot: TRIM, g: [1, 10, 10] }); peak(0.046, 0.013, 0.076, 1.05, { slot: TRIM, g: [1, 10, 10], shade: () => 0.85 });
    dome(0.036, 0.021, 0.012, { slot: TRIM, g: [1, 11, 11], more: (a, y) => 0.004 * bell(Math.cos(a), 0, 0.16) * SM(0.07, 0.11, y) }); peak(0.040, 0.021, 0.038, 1.2, { slot: TRIM, g: [1, 11, 11] }, 0.010); F.skin((a, v) => headAt(a, 0.036 + 0.004 * v, 0.018 + 0.013 * Math.sin(v * Math.PI), true), n(9, 16, 28), 2, { slot: TRIM, g: [1, 11, 11], w: onHead, out: [0, HY, 0] });
    dome(0.020, 0.013, 0.016, { slot: TRIM, g: [1, 12, 12], more: a => q > 1 ? 0.0011 * Math.sin(a * 46) : 0 }); F.skin((a, v) => headAt(a, 0.016 + 0.040 * v, 0.014 + 0.009 * Math.sin(Math.pow(v, 0.7) * Math.PI) + (q > 1 ? 0.0011 * Math.sin(a * 46) : 0), true), n(9, 16, 60), n(2, 3, 5), { slot: TRIM, g: [1, 12, 12], w: onHead, out: [0, HY, 0], shade: () => 0.86 });
    // jackets: 2 a hoodie, 3 a short jacket worn open, 4 a long coat, 5 a padded one, 6 a work vest
    const wrap = (y0, y1, T, gap, o) => F.skin((a, v) => { const y = lerp(y0, y1, v), h = Math.PI / 2 + gap(y), t = (a - Math.PI / 2) / TAU, u = h + (TAU - 2 * (h - Math.PI / 2)) * t, e = Math.min(t, 1 - t), b = Math.max(y, 0.90), low = Math.max(0, 0.90 - y); return (p => [p[0] * (1 + low * 0.28), y, p[2] * (1 + low * 0.50)])(bodyAt(u, b, T * (0.35 + 0.65 * SM(0, 0.05, e)))); }, n(10, 20, 36), n(3, 6, 11), Object.assign({ arc: [Math.PI / 2, Math.PI / 2 + TAU], slot: TOP, w: chest, fem: bodyFem, out: [0, (y0 + y1) / 2, 0], shade: (x, y, z, a, v) => 0.9 + 0.1 * SM(0, 0.1, v) }, o));
    wrap(0.84, 1.452, 0.016, y => 0.30 + 0.42 * SM(1.12, 1.44, y), { g: [2, 3, 3], limb: 5, w: (x, y) => [0.45 * (1 - SM(0.82, 0.98, y)), SM(0.92, 1.1, y), 0] }); wrap(0.58, 1.452, 0.018, y => 0.24 + 0.40 * SM(1.14, 1.44, y), { g: [2, 4, 4], limb: 5, w: (x, y) => [0.62 * (1 - SM(0.72, 0.98, y)), SM(0.92, 1.1, y), 0] }); wrap(0.92, 1.440, 0.014, y => 0.16 + 0.5 * SM(1.12, 1.44, y), { g: [2, 6, 6] });
    if (q) for (const g of [3, 4]) {
      F.skin((a, v) => { const t = (a - Math.PI / 2) / TAU, u = Math.PI / 2 + 0.62 + (TAU - 1.24) * t, y = lerp(1.452, 1.488, Math.sin(v * Math.PI * 0.62) / Math.sin(1.95)) - 0.020 * SM(0.6, 1, v), p = bodyAt(u, 1.452, 0.010 + 0.020 * SM(0.45, 1, v)); return [p[0], y, p[2]]; }, n(6, 14, 24), n(2, 3, 5), { arc: [Math.PI / 2, Math.PI / 2 + TAU], slot: TOP, g: [2, g, g], w: chest, out: [0, 1.45, 0], shade: () => 0.88 });
      both(m => F.skin((a, v) => { const t = a, y = lerp(1.452, 1.17, v), g0 = 0.30 + 0.42 * SM(1.12, 1.44, y), w = 0.40 * Math.sin(Math.min(1, v * 1.5 + 0.25) * 1.57) * (1 - SM(0.35, 1, v)) + 0.02, p = bodyAt(Math.PI / 2 - m * (g0 + w * t - 0.02), y, 0.024 - 0.004 * t); return p; }, n(1, 2, 4), n(2, 4, 7), { arc: [0, 1], slot: TOP, g: [2, g, g], w: chest, fem: bodyFem, out: [0, 1.3, -0.3], shade: () => 0.80 }));
    }
    F.skin((a, v) => { const t = (a - Math.PI / 2) / TAU, u = Math.PI / 2 + 0.50 + (TAU - 1.0) * t, bk = Math.max(0, -Math.sin(u)), r = 0.017 + 0.024 * bk, c = [Math.cos(u) * (0.074 + 0.012 * bk), 1.462 - 0.022 * bk, -0.006 + Math.sin(u) * (0.070 + 0.034 * bk)], b = v * TAU, o = [Math.cos(u), Math.sin(u)], e = Math.min(t, 1 - t), k = SM(-0.02, 0.10, e); return [c[0] + o[0] * Math.cos(b) * r * k, c[1] + Math.sin(b) * r * 0.85 * k, c[2] + o[1] * Math.cos(b) * r * k]; }, n(6, 14, 24), n(4, 6, 9), { arc: [Math.PI / 2, Math.PI / 2 + TAU], slot: TOP, g: [2, 2, 2], w: chest, shade: (x, y, z, a, v) => 0.80 + 0.2 * Math.sin(v * Math.PI) });
    F.skin((a, v) => { const y = lerp(1.44, 1.512, v), q = sup(a, 0.076 - 0.004 * v, 0.074 - 0.004 * v, 2); return [q[0], y, -0.006 + 0.006 * v + q[1]]; }, n(7, 14, 22), n(1, 2, 4), { slot: TOP, g: [2, 5, 5], w: chest, shade: () => 0.92 });
    if (q) { F.skin((a, v) => bodyAt(Math.PI / 2 + (a - 0.5) * 1.5 * (1 - 0.32 * v), lerp(0.985, 1.13, v), 0.017), n(3, 6, 10), 3, { arc: [0, 1], slot: TOP, g: [2, 2, 2], w: chest, fem: bodyFem, out: [0, 1.05, -0.3], shade: (x, y, z, a, v) => 0.84 + 0.1 * SM(0, 0.2, Math.min(a, 1 - a)) }); for (const m of [1, -1]) F.skin((a, v) => { const q = sup(a, 0.0032, 0.0032, 2), y = lerp(1.448, 1.30, v), p = bodyAt(Math.PI / 2 - m * (0.36 - 0.1 * v), y, 0.012); return [p[0] + q[0], y, p[2] + q[1]]; }, 4, 3, { slot: LIGHT, g: [2, 2, 2], w: chest, fem: bodyFem }); }
    // carried: 1 a backpack, 2 a bag on the shoulder, 3 an officer's belt, badge and radio
    F.skin((a, v) => { const t = v * 6, y = 1.04 + 0.40 * (t < 1 ? 0 : t > 5 ? 1 : (t - 1) / 4), s = t < 0.5 || t > 5.5 ? 0 : t < 1 ? 0.7 : t > 5 ? 0.72 : 1, w = 0.150 - 0.030 * SM(1.30, 1.44, y), d = 0.078 - 0.026 * SM(1.22, 1.44, y), q = sup(a, w * s, d * s, 3.6); return [q[0], y, -0.186 + 0.020 * SM(1.22, 1.44, y) + q[1]]; }, n(8, 14, 20), 0, { vs: [0, 0.10, 0.168, 0.3, 0.45, 0.6, 0.72, 0.833, 0.90, 1], slot: TRIM, g: [4, 1, 1], w: () => [1, 0, 0] });
    if (q) { F.skin((a, v) => { const t = v * 4, y = 1.075 + 0.17 * clamp((t - 1) / 2, 0, 1), s = t < 0.5 || t > 3.5 ? 0 : 1, q = sup(a, 0.108 * s, 0.026 * s, 4); return [q[0], y, -0.262 + q[1]]; }, n(6, 10, 14), 0, { vs: [0, 0.2, 0.25, 0.5, 0.75, 0.8, 1], slot: TRIM, g: [4, 1, 1], w: () => [1, 0, 0], shade: () => 0.82 });
      both(m => F.skin((a, v) => { const w = (a - 0.5) * 0.050, s = v, y = s < 0.45 ? lerp(1.36, 1.432, Math.sin(s / 0.45 * 1.57)) : 1.432 - 0.36 * Math.pow((s - 0.45) / 0.55, 1.4), ph = s < 0.45 ? lerp(-1.25, 0, s / 0.45) : Math.min(1, (s - 0.45) / 0.18), u = ph < 0 ? -Math.PI / 2 + m * lerp(0.95, 0.72, -ph) * 0.9 : Math.PI / 2 - m * lerp(0.95, 1.02, SM(0.6, 1, s)), p = bodyAt(u, Math.min(y, 1.452), 0.016), z = ph < 0 ? p[2] : lerp(-0.02, p[2], ph); return [m * (Math.abs(p[0]) * 0.92 + 0.004) + w * m * 0.9, y + (s < 0.62 ? 0.012 : 0), z]; }, n(1, 2, 3), n(4, 8, 14), { arc: [0, 1], slot: DARK, g: [4, 1, 1], w: () => [1, 0, 0], fem: bodyFem, out: [0, 1.25, 0] })); }
    F.box([-0.262, 0.985, -0.02], [0.045, 0.125, 0.150], { slot: TRIM, g: [4, 2, 2], w: () => [0.35, 0, 0] });
    if (q) both(m => F.skin((a, v) => { const t = v * Math.PI, y = 1.10 + 0.335 * Math.sin(t), x = -0.262 + 0.088 * Math.sin(t); return [x + (a - 0.5) * 0.010, y, -0.02 + Math.cos(t) * (0.115 - 0.04 * Math.sin(t)) + (a - 0.5) * 0.020 * m]; }, 1, n(4, 8, 14), { arc: [0, 1], slot: TRIM, g: [4, 2, 2], w: (x, y) => [SM(1.0, 1.3, y), 0, 0], shade: () => 0.8 }));
    F.skin((a, v) => bodyAt(a, lerp(0.985, 1.032, v), 0.010 + 0.004 * Math.sin(v * Math.PI)), n(8, 16, 28), 2, { slot: DARK, g: [4, 3, 3], w: chest, fem: bodyFem, out: [0, 1, 0] });
    { const K = (a, y, h, o) => { const p = bodyAt(a, y, 0.018 + h[2]), s = Math.cos(a), c = Math.sin(a); F.box(p, h, Object.assign({ g: [4, 3, 3], slot: DARK, w: chest, fem: bodyFem }, o), q => [q[0] * c + q[2] * s, q[1], q[2] * c - q[0] * s]); };
      K(0.06, 0.945, [0.030, 0.095, 0.022], {}); if (q) { K(Math.PI - 0.1, 0.995, [0.028, 0.055, 0.018], {}); K(Math.PI * 0.72, 0.998, [0.026, 0.038, 0.014], {}); K(Math.PI * 0.27, 0.998, [0.026, 0.038, 0.014], {}); K(-Math.PI * 0.3, 0.998, [0.030, 0.040, 0.016], {}); K(Math.PI * 0.5 + 0.50, 1.305, [0.021, 0.026, 0.002], { slot: METAL }); K(Math.PI * 0.5 - 0.62, 1.372, [0.020, 0.032, 0.012], {}); K(Math.PI * 0.5, 1.008, [0.028, 0.020, 0.003], { slot: METAL }); } }
    // face: headphones 1, glasses 2 and 3, a beard 3 and 4; in the right hand: a phone 1, a cup 2
    F.skin((a, v) => { const t = a, r = 0.100, x = Math.cos(t) * 0.092, y = Math.sin(t) * 0.152; return [x * (1 + v * 0.06), HY + 0.004 + y * (1 + v * 0.04), HZ - 0.006 + (v < 0.5 ? -0.012 : 0.012)]; }, n(6, 10, 18), 1, { arc: [0.15, Math.PI - 0.15], slot: DARK, g: [5, 1, 1], w: onHead, out: [0, HY, 0] }); both(m => F.box([m * 0.086, HY + 0.002, HZ - 0.010], [0.013, 0.034, 0.028], { slot: DARK, g: [5, 1, 1], w: onHead }));
    if (q) both(m => { F.skin((a, v) => { const x = m * (0.0315 + 0.0215 * (a - 0.5) * 2), y = 0.022 + 0.0165 * (v - 0.5) * 2; return [x, HY + y, HZ + 0.0865 - Math.abs(x) * 0.16 - (0.5 - Math.abs(v - 0.5)) * 0.001]; }, 3, 2, { arc: [0, 1], slot: DARK, g: [5, 2, 3], w: onHead, out: [0, HY, 0] }); F.skin((a, v) => [m * lerp(0.052, 0.078, Math.pow(v, 0.4)) + 0, HY + 0.026 - 0.004 * v + (a - 0.5) * 0.006, HZ + lerp(0.078, -0.010, v)], 1, 3, { arc: [0, 1], slot: DARK, g: [5, 2, 3], w: onHead, out: [0, HY, 0] }); });
    F.skin((a, v) => { const u = Math.PI / 2 + (a - 0.5) * 3.1, e = Math.min(a, 1 - a), y = lerp(-0.1115, -0.030 - 0.018 * SM(0.42, 0.2, Math.abs(a - 0.5)) * 0 + 0.022 * SM(0.25, 0.0, e), v), k = Math.min(SM(0, 0.12, e), SM(1, 0.72, v)); return headAt(u, y, -0.003 + 0.0085 * k, true); }, n(6, 14, 24), n(2, 5, 9), { arc: [0, 1], slot: HAIR, g: [5, 3, 4], w: onHead, out: [0, HY, 0], shade: (x, y, z, a, v) => Math.min(1, 0.02 + 2.2 * Math.min(a, 1 - a), 0.02 + (1 - v) * 1.1) });
    const R = (o = {}) => Object.assign({ limb: 3, w: hand, fem: armFem }, o); F.box([0.182, 0.775, 0.030], [0.0045, 0.076, 0.037], R({ slot: DARK, g: [6, 1, 1] })); F.skin((a, v) => { const y = lerp(0.72, 0.84, v), r = lerp(0.044, 0.030, v) * (v === 0 || v === 1 ? 1 : 1), q = sup(a, r, r, 2); return [0.168 + (y - 0.78) * 0 + q[0], 0.78 + q[1], 0.020 + (y - 0.78)]; }, n(6, 10, 14), 2, R({ slot: LIGHT, g: [6, 2, 2] }));
    return F.geom();
  }
  const GEO = []; const geo = q => GEO[q] || (GEO[q] = build(q));

  // ----------------------------------------------------------------------------- bending it, and coloring it
  const BEND = `
attribute vec4 aJ, aM, iA, iB, iC, iD, iE, iF; attribute vec4 aS; varying vec3 vMp, vMc, vMh; varying vec4 vMk;
vec3 mHex( float h ) { vec3 c = vec3( floor( h / 65536.0 ), mod( floor( h / 256.0 ), 256.0 ), mod( h, 256.0 ) ) / 255.0; return pow( c, vec3( 2.2 ) ); }
void mSw( inout vec3 p, inout vec3 n, vec3 o, float a ) { float c = cos( a ), s = sin( a ); p -= o; p.yz = vec2( p.y * c + p.z * s, p.z * c - p.y * s ); p += o; n.yz = vec2( n.y * c + n.z * s, n.z * c - n.y * s ); }   // forward and up
void mRa( inout vec3 p, inout vec3 n, vec3 o, float a ) { float c = cos( a ), s = sin( a ); p -= o; p.xy = vec2( p.x * c - p.y * s, p.y * c + p.x * s ); p += o; n.xy = vec2( n.x * c - n.y * s, n.y * c + n.x * s ); }   // out to the side
void mTu( inout vec3 p, inout vec3 n, vec3 o, float a ) { float c = cos( a ), s = sin( a ); p -= o; p.xz = vec2( p.x * c + p.z * s, p.z * c - p.x * s ); p += o; n.xz = vec2( n.x * c + n.z * s, n.z * c - n.x * s ); }   // round to the right
void manPose( inout vec3 p, inout vec3 n ) {
	float O = iF.z, hair = mod( O, 16.0 ), up = mod( floor( O / 16.0 ), 8.0 ), low = mod( floor( O / 128.0 ), 4.0 ), car = mod( floor( O / 512.0 ), 4.0 ), fac = mod( floor( O / 2048.0 ), 8.0 ), hnd = floor( O / 16384.0 ), g = aS.y, o = g < 1.5 ? hair : g < 2.5 ? up : g < 3.5 ? low : g < 4.5 ? car : g < 5.5 ? fac : hnd, s = aS.x, fem = floor( iF.w );
	vMp = p; vMk = vec4( s, up, fract( iF.w ), aM.w );
	if ( g > 0.5 && ( o < aS.z - 0.5 || o > aS.w + 0.5 ) ) { p = vec3( 0.0 ); vMc = vMh = vec3( 0.0 ); return; }
	if ( s > 7.5 && s < 8.5 ) s = up > 2.5 && up < 4.5 || up > 5.5 ? 5.0 : 1.0;
	vMc = s < 0.5 ? mHex( iE.x ) : s < 1.5 ? mHex( iE.y ) : s < 2.5 ? ( low > 2.5 ? mHex( iE.y ) : mHex( iE.z ) ) : s < 3.5 ? mHex( iE.w ) : s < 4.5 ? mHex( iF.x ) : s < 5.5 ? mHex( iF.y ) : s < 6.5 ? vec3( 0.012 ) : s < 7.5 ? vec3( 0.62, 0.61, 0.58 ) : vec3( 0.62, 0.48, 0.20 ); vMh = mHex( iE.w );
	p += aM.xyz * fem; if ( aS.x > 7.5 && aS.x < 8.5 && g < 0.5 && ( up > 2.5 && up < 4.5 || up > 5.5 ) ) p -= n * vec3( 0.007, 0.0, 0.007 ); if ( ( aS.x > 0.5 && aS.x < 1.5 || aS.x > 7.5 && aS.x < 8.5 ) && g < 2.5 ) p += n * ( up > 1.5 && up < 2.5 ? 0.009 : up > 4.5 && up < 5.5 ? 0.020 + 0.006 * cos( p.y * 105.0 ) : up > 2.5 && up < 4.5 && aJ.x > 2.5 ? 0.005 : 0.0 );
	float L = aJ.x, trunk = aJ.y, neck = aJ.z;
	if ( L > 0.5 && L < 2.5 ) { vec4 A = L < 1.5 ? iA : iB; float m = L < 1.5 ? 1.0 : -1.0; mSw( p, n, vec3( 0.0, 0.085, -0.015 ), A.z * aJ.w ); mSw( p, n, vec3( 0.0, 0.475, -0.006 ), -A.y * aJ.z ); mSw( p, n, vec3( 0.0, 0.90, 0.0 ), A.x * aJ.y ); mRa( p, n, vec3( m * 0.088, 0.90, 0.0 ), m * 0.035 * aJ.y ); trunk = neck = 0.0; }
	else if ( L > 2.5 && L < 4.5 ) { float r = L < 3.5 ? iC.x : iC.z, e = L < 3.5 ? iC.y : iC.w, w = L < 3.5 ? iA.w : iB.w, m = L < 3.5 ? 1.0 : -1.0; vec3 j = vec3( m * ( 0.176 - 0.016 * fem ), 1.395, -0.012 ); mSw( p, n, vec3( 0.0, 1.122, -0.008 ), e * aJ.z ); mRa( p, n, j, m * r * aJ.y ); mSw( p, n, j, w * aJ.y ); trunk = 1.0; neck = 0.0; }
	else if ( L > 4.5 ) { mSw( p, n, vec3( 0.0, 0.92, 0.0 ), mix( iB.x, iA.x, smoothstep( -0.09, 0.09, p.x ) ) * aJ.y ); trunk = aJ.z; neck = 0.0; }
	if ( neck > 0.0 ) { mSw( p, n, vec3( 0.0, 1.50, -0.01 ), -iD.w * neck ); mTu( p, n, vec3( 0.0, 1.5, 0.0 ), iD.z * neck ); }
	if ( trunk > 0.0 ) { mTu( p, n, vec3( 0.0 ), iD.y * trunk ); mSw( p, n, vec3( 0.0, 0.95, 0.0 ), -iD.x * trunk ); }
}
`;
  const mat = std({ color: 0xffffff, roughness: 0.85, side: THREE.DoubleSide }); mat.defines = Object.assign({}, mat.defines, { LAMP_DIR: '1.0' });
  mat.onBeforeCompile = sh => {
    withGU(sh); sh.uniforms.manN = { value: TX.noise };
    sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\n' + BEND).replace('#include <beginnormal_vertex>', 'vec3 objectNormal = vec3( normal ), mP = vec3( position ); manPose( mP, objectNormal );').replace('#include <begin_vertex>', 'vec3 transformed = mP;');
    sh.fragmentShader = sh.fragmentShader.replace('#include <common>', `#include <common>
uniform sampler2D manN; varying vec3 vMp, vMc, vMh; varying vec4 vMk; float mRough = 0.85;
float mOval( vec2 p, vec2 c, vec2 r ) { vec2 q = ( p - c ) / r; float w = length( fwidth( q ) ) * 0.7 + 0.12; return 1.0 - smoothstep( 1.0 - w, 1.0 + w, length( q ) ); }
float mLine( vec2 p, vec2 c, vec2 r ) { vec2 q = abs( p - c ); float x = q.x / r.x, h = r.y * sqrt( max( 0.0, 1.0 - x * x ) ), w = max( fwidth( p.y ), 1e-5 ); return clamp( ( h - q.y ) / w + 0.5, 0.0, 1.0 ) * clamp( 2.0 * h / w, 0.0, 1.0 ) * step( x, 1.0 ); }
float mFold( vec3 p, float s ) {
	if ( s > 2.5 && s < 3.5 ) return texture2D( manN, vec2( atan( p.x, p.z + 0.02 ) * 5.2, p.y * 0.9 ) ).r * 0.0016;
	float up = s < 1.5 || s > 7.0 ? 1.0 : 0.0, n = texture2D( manN, vec2( ( p.x + p.z ) * 0.42 + vMk.z, p.y * 0.55 ) ).r, x = abs( p.x );
	float h = n * 0.012 + texture2D( manN, vec2( ( p.x - p.z ) * 1.3 + vMk.z, p.y * 1.7 ) ).g * 0.0022;
	h += sin( p.y * 95.0 + p.x * 34.0 + n * 9.0 ) * 0.0013 * exp( - pow( ( p.y - ( up > 0.5 ? x > 0.17 ? 1.13 : 1.03 : 0.47 ) ) / 0.075, 2.0 ) );      // at the waist, in the elbow, behind the knee
	h += up * sin( ( p.y - 1.34 + ( x - 0.17 ) * 0.9 ) * 120.0 + n * 6.0 ) * 0.0014 * exp( - dot( vec2( x - 0.150, p.y - 1.30 ) / 0.075, vec2( x - 0.150, p.y - 1.30 ) / 0.075 ) );      // under the arms
	return h; }`)
      .replace('#include <color_fragment>', `
{ float s = vMk.x; vec3 c = vMc; vec4 nz = texture2D( manN, vec2( vMp.x + vMp.z, vMp.y ) * 1.7 + vMk.z * 7.0 );
	if ( s < 0.5 ) { mRough = 0.50; c *= 0.96 + 0.10 * ( nz.r - 0.5 );
		if ( vMp.y > 1.50 && vMp.z > 0.055 ) {                 // the face
			vec2 f = vec2( abs( vMp.x ), vMp.y - 1.62 ); float look = floor( vMk.z * 5.0 );
			c = mix( c, c * vec3( 1.10, 0.80, 0.76 ), 0.35 * exp( - dot( ( f - vec2( 0.040, -0.018 ) ) / 0.016, ( f - vec2( 0.040, -0.018 ) ) / 0.016 ) ) );
			vec2 e = f - vec2( 0.0305, 0.0215 ); e.y += e.x * e.x * 18.0; float eye = mOval( e, vec2( 0.0 ), vec2( 0.0142, 0.0064 ) );
			c = mix( c, c * 0.52, 0.55 * mOval( e, vec2( 0.0, 0.0012 ), vec2( 0.0185, 0.0105 ) ) ); c = mix( c, vec3( 0.36, 0.34, 0.32 ) * ( 0.55 + 0.45 * smoothstep( 0.0045, -0.002, e.y ) ), eye ); vec3 iris = look < 1.0 ? vec3( 0.10, 0.17, 0.24 ) : look < 2.0 ? vec3( 0.09, 0.13, 0.06 ) : vec3( 0.055, 0.026, 0.012 );
			c = mix( c, iris, eye * mOval( e, vec2( 0.0, 0.0004 ), vec2( 0.0060, 0.0062 ) ) ); c = mix( c, vec3( 0.004 ), eye * mOval( e, vec2( 0.0, 0.0004 ), vec2( 0.0027 ) ) ); c = mix( c, vec3( 0.02, 0.012, 0.01 ), 0.9 * mLine( e, vec2( 0.0004, 0.0062 ), vec2( 0.0158, 0.0017 ) ) );
			vec2 b = f - vec2( 0.0320, 0.0405 ); b.y += b.x * b.x * 14.0 + b.x * 0.05; c = mix( c, vMh * 0.55, 0.80 * mOval( b, vec2( 0.0 ), vec2( 0.0170, 0.0030 ) ) );
			vec2 l = f - vec2( 0.0, -0.0570 ); l.y -= f.x * f.x * ( 1.0 + 4.0 * fract( vMk.z * 17.0 ) ); c = mix( c, mix( c * vec3( 0.92, 0.50, 0.47 ), vec3( 0.42, 0.10, 0.10 ), 0.12 ), 0.75 * mOval( l, vec2( 0.0, -0.0008 ), vec2( 0.0235, 0.0082 ) ) ); c = mix( c, c * 0.25, 0.8 * mLine( l, vec2( 0.0 ), vec2( 0.0240, 0.0012 ) ) );
			c = mix( c, c * 0.35, 0.75 * mOval( f, vec2( 0.0072, -0.0285 ), vec2( 0.0036, 0.0022 ) ) ); mRough = mix( mRough, 0.12, eye );
		} }
	else if ( s < 1.5 || s > 7.5 && s < 8.5 ) { mRough = vMk.y > 4.5 && vMk.y < 5.5 ? 0.55 : 0.88; if ( vMk.y > 5.5 && s < 1.5 ) { float t = max( smoothstep( 0.022, 0.018, abs( vMp.y - 1.03 ) ), smoothstep( 0.020, 0.016, abs( abs( vMp.x ) - 0.095 ) ) * step( 1.05, vMp.y ) ); c = mix( c, vec3( 0.62 ), t ); mRough = mix( 0.8, 0.35, t ); } c *= 0.94 + 0.16 * ( nz.g - 0.4 ); }
	else if ( s < 2.5 ) { mRough = 0.90; c *= 0.90 + 0.24 * ( nz.r - 0.3 ); }
	else if ( s < 3.5 ) { mRough = 0.52; float a = atan( vMp.x, vMp.z + 0.02 ), st = texture2D( manN, vec2( a * 3.4, vMp.y * 0.7 ) ).g; if ( vMk.w < 0.05 + 0.24 * texture2D( manN, vec2( a * 2.3 + vMp.y * 0.6, 0.37 ) ).r ) discard; c *= ( 0.66 + 0.62 * st ) * ( 0.62 + 0.38 * smoothstep( 0.0, 0.6, vMk.w ) ); }
	else if ( s < 4.5 ) mRough = 0.50; else if ( s < 5.5 ) mRough = 0.62; else if ( s < 6.5 ) mRough = 0.28; else if ( s < 7.5 ) mRough = 0.6; else mRough = 0.3;
	diffuseColor.rgb = c * ( s > 2.5 && s < 3.5 ? 1.0 : vMk.w ); }`)
      .replace('#include <normal_fragment_begin>', '#include <normal_fragment_begin>\nif ( ! gl_FrontFacing ) { vec3 nn = normalize( vNormal ); if ( abs( dot( nn, normalize( vViewPosition ) ) ) < 0.4 ) normal = nn; else diffuseColor.rgb *= 0.4; }')
      .replace('#include <roughnessmap_fragment>', 'float roughnessFactor = mRough;').replace('#include <metalnessmap_fragment>', 'float metalnessFactor = vMk.x > 8.5 ? 0.9 : 0.0;')
      .replace('#include <normal_fragment_maps>', `
{ float s = vMk.x; if ( s > 0.5 && s < 3.5 || s > 7.5 && s < 8.5 ) {   // folds in the cloth, strands in the hair
	vec3 ox = dFdx( vMp ), oy = dFdy( vMp ), q = - vViewPosition, dx = dFdx( q ), dy = dFdy( q ); float st = s > 2.5 ? 0.004 : 0.009, kx = max( 1.0, st / max( length( ox ), 1e-6 ) ), ky = max( 1.0, st / max( length( oy ), 1e-6 ) ), h0 = mFold( vMp, s ), hx = ( mFold( vMp + ox * kx, s ) - h0 ) / kx, hy = ( mFold( vMp + oy * ky, s ) - h0 ) / ky;
	vec3 r1x = cross( dy, normal ), r2x = cross( normal, dx ); float dt = dot( dx, r1x ), fw = clamp( 1.6 - ( length( ox ) + length( oy ) ) * 80.0, 0.0, 1.0 ) * smoothstep( 0.05, 0.40, abs( dot( normalize( vViewPosition ), normal ) ) );
	vec3 gr = sign( dt ) * ( hx * r1x + hy * r2x ); float lg = length( gr ), mx = abs( dt ) * 0.55; if ( lg > mx ) gr *= mx / lg; normal = normalize( abs( dt ) * normal - gr * fw ); } }`);
  };
  mat.customProgramCacheKey = () => 'people';
  const depth = new THREE.MeshDepthMaterial({ depthPacking: THREE.RGBADepthPacking, side: THREE.DoubleSide }); depth.onBeforeCompile = sh => { sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\n' + BEND).replace('#include <begin_vertex>', 'vec3 transformed = vec3( position ), mN = vec3( 0.0, 1.0, 0.0 ); manPose( transformed, mN );'); }; depth.customProgramCacheKey = () => 'peopleD';

  // ----------------------------------------------------------------------------- what they wear
  // o.v: 24 numbers for the graphics card: [right leg: hip, knee, ankle; right arm], [left leg, left arm], [right arm out, elbow, left arm out, elbow], [lean, twist, head turned, head down], [skin, top, trousers, hair], [shoes, second color, choices, figure]
  const KNOWN = {};               // (the people of the story, by their colors: 86_story.js)
  function know(look, d) { KNOWN[look.slice(0, 5).join()] = d; LOOKS.push(look.slice()); } const LOOKS = [];
  const luck = s => mulberry(Math.floor(hashStr(s) * 4294967296))();      // (hashStr by itself hardly differs between 'x12' and 'x13')
  const pickOf = (seed, k, list) => list[Math.floor(luck(k + seed) * list.length * 0.99999)];
  function dress(look, seed) {    // -> { f: a woman, hair, up, low, car, face, hand, trim, build }
    const s = String(seed), k = KNOWN[look.slice(0, 5).join()], long = !!look[5], f = k && k.f !== undefined ? k.f : luck('f' + s) < 0.5 ? 1 : 0, cold = luck('c' + s);
    const d = { f, hair: f ? pickOf(s, 'h', ['bob', 'long', 'long', 'bun', 'pony', 'tied', 'long', 'beanie', 'bob']) : pickOf(s, 'h', ['short', 'short', 'short', 'crop', 'slick', 'curly', 'bald', 'cap', 'beanie']), up: long ? (cold < 0.24 ? 1 : cold < 0.50 ? 2 : cold < 0.74 ? 3 : cold < 0.86 ? 4 : 5) : 0, low: luck('l' + s) < (f ? 0.72 : long ? 1 : 0.62) ? 0 : f ? (luck('m' + s) < 0.75 ? 2 : 3) : 1,
      car: luck('b' + s) < 0.22 ? 1 : f && luck('d' + s) < 0.38 ? 2 : 0, face: luck('g' + s) < 0.16 ? 2 : !f && luck('g' + s) < 0.40 ? 4 : luck('g' + s) < 0.48 ? 1 : 0, hand: luck('p' + s) < 0.14 ? 1 : luck('p' + s) < 0.24 ? 2 : 0, trim: pickOf(s, 't', [0xe6e2d8, 0x23262b, 0x9c1f24, 0x2f3b55, 0x4a4038, 0xc9a227, 0xf2f2f0, 0x2e6f7a, 0x6f7378]), build: 0.94 + 0.14 * luck('w' + s) };
    d.known = !!k; return Object.assign(d, k || {});
  }
  function wear(v, look, d, seed) {
    v[16] = look[2]; v[17] = look[0]; v[18] = look[1]; v[19] = look[3]; v[20] = look[4]; v[21] = d.trim; v[22] = HAIRS[d.hair] + 16 * d.up + 128 * d.low + 512 * d.car + 2048 * d.face + 16384 * d.hand; v[23] = d.f + 0.02 + 0.96 * hashStr('e' + seed); v.who = PEOPLE.on ? PEOPLE.who(look, d, seed) : null;      // (who: 49_people_cast.js)
  }

  // ----------------------------------------------------------------------------- how they hold themselves. Each gives back how far the soles are above where they would be standing straight
  const H1 = 0.425, H2 = 0.390, sole = (h, k) => 0.90 - H1 * Math.cos(h) - H2 * Math.cos(h - k) - 0.085;
  function set(v, i, h, k, a) { v[i] = h; v[i + 1] = k; v[i + 2] = a; return sole(h, k); }
  function stride(v, ph, amp, run, o) {      // ph: how far through a pair of steps; amp: how long they are; o: what they wear
    let low = 1;
    for (const i of [0, 4]) {
      const f = ph + (i ? Math.PI : 0), s = Math.sin(f), c = Math.cos(f), sw = Math.pow(Math.max(0, Math.cos(f + 0.55)), 1.3), hip = amp * s + (run ? 0.22 : 0.05), knee = (run ? 0.30 : 0.07) + (run ? 0.30 + 1.9 * amp : 1.75 * amp) * sw, pitch = (run ? 0.05 : 0.30) * SM(0.55, 1, s) - (run ? 0.9 : 0.75) * SM(0.45, 1, -s) - 0.35 * sw;
      low = Math.min(low, set(v, i, hip, knee, clamp(pitch - hip + knee, -0.65, 0.5))); v[i + 3] = (run ? -0.25 - 0.65 * amp : -amp * 0.92) * s + (run ? -0.20 : 0.02);
    }
    v[8] = v[10] = run ? 0.16 : 0.11; v[9] = (run ? 1.50 : 0.24) + 0.30 * Math.max(0, v[3]); v[11] = (run ? 1.50 : 0.24) + 0.30 * Math.max(0, v[7]); v[12] = run ? 0.05 + 0.24 * amp : 0.045; v[13] = (run ? 0.16 : 0.085) * Math.sin(ph); v[14] = -v[13]; v[15] = run ? -0.12 : 0.02; if (o) holding(v, o, !run); return run ? 0.09 * amp * Math.pow(Math.sin(ph), 2) - 0.035 : -low;      // (between one foot and the other, someone running is off the ground)
  }
  function stand(v, seed, t, o, wave) {      // standing about: each in a way of their own, breathing, looking round
    const s = hashStr('s' + seed), q = Math.sin(t * 0.23 + s * 40) * 0.5 + 0.5, w = SM(0.35, 0.65, q) * 2 - 1, hr = 0.03 + 0.05 * Math.max(0, w), hl = 0.03 + 0.05 * Math.max(0, -w); const a = set(v, 0, hr, 0.05 + 0.20 * Math.max(0, w), 0), b = set(v, 4, hl, 0.05 + 0.20 * Math.max(0, -w), 0); v[2] = v[1] - v[0]; v[6] = v[5] - v[4];
    const br = Math.sin(t * 1.5 + s * 9) * 0.012; v[3] = 0.02 + br; v[7] = 0.02 + br; v[8] = 0.13; v[10] = 0.13; v[9] = 0.22; v[11] = 0.20; if (s < 0.30) { v[8] = v[10] = 0.24; v[3] = v[7] = -0.22; v[9] = v[11] = 0.95; } else if (s < 0.42) { v[10] = 0.75; v[7] = -0.35; v[11] = 1.75; }      // (hands in the pockets, a hand on the hip)
    v[12] = 0.015 + br * 0.8; v[13] = 0.05 * w; v[14] = Math.sin(t * 0.4 + seed) * 0.5; v[15] = 0.03; if (o) holding(v, o, true); if (wave) { v[8] = 2.72 + 0.10 * Math.sin(t * 9 + seed); v[9] = 0.35 + 0.35 * Math.sin(t * 9 + seed); v[3] = 0.15; v[15] = -0.06; } return -Math.min(a, b);
  }
  function holding(v, o, calm) { if (!calm) return; if (o.hand === 1) { v[3] = 0.40 + v[3] * 0.12; v[8] = 0.05; v[9] = 1.78; v[15] = 0.36; v[14] *= 0.2; } else if (o.hand === 2) { v[3] = 0.14 + v[3] * 0.15; v[8] = 0.09; v[9] = 1.44; } if (o.car === 2) { v[7] = 0.05 + v[7] * 0.3; v[10] = 0.30; v[11] = 0.35; } }
  function limp(v, ax, fl, up, wv) {         // thrown through the air, or lying where they came down (70_traffic.js: fallen). ax: sideways; fl: how much they are still flung about; up: how much they are down
    for (const k of [0, 1]) { const i = k * 4, sd = k ? -1 : 1, s1 = Math.sin(wv + k * 2.1), s2 = Math.sin(wv * 0.83 + k * 1.3); v[i] = (ax ? 0.35 : 0.9) * s2 * fl + 0.25 * (k ? 0.6 : 0.2) * (1 - fl) * up; v[i + 1] = 0.25 + 0.55 * fl * (0.5 + 0.5 * s1) + 0.45 * (k ? 1 : 0.1) * (1 - fl) * up; v[i + 2] = -0.3; v[i + 3] = (1.1 + 1.0 * s1) * fl + 0.3 * (1 - fl) * up * sd; v[8 + k * 2] = (0.7 + 0.5 * s1) * fl + 0.95 * (1 - fl) * up; v[9 + k * 2] = 0.3 + 0.5 * (0.5 + 0.5 * s2); }
    v[12] = -0.12 * fl; v[13] = 0.15 * Math.sin(wv * 0.7) * fl; v[14] = 0.5 * (1 - fl) * up; v[15] = 0.1;
  }
  // Whoever is close by and in the picture (o.near: Crowd.update) moves as the player's own figure does: feet that stay where they stand, weight that goes from one leg to the other (AVATAR.MOVE, 49_avatar_move.js). It is too much work for a whole town: the others keep to the numbers here
  const STANCE = ['relaxed', 'relaxed', 'relaxed', 'pockets', 'pockets', 'crossed', 'hip', 'behind'], GAITS = ['easy', 'easy', 'easy', 'brisk', 'bouncy', 'swagger'], GAITF = ['easy', 'easy', 'brisk', 'graceful', 'graceful', 'bouncy'];
  function lively(o, dt, t, w) {
    const live = o.near && PEOPLE.on && AVATAR.MOVE; if (!live) { if (o.fig) o.fig.off = true; return false; } const e = o.m.elements, h = Math.atan2(e[8], e[10]), who = o.v.who, f = who && who.f; let F = o.fig;
    if (!F || !F.own) F = o.fig = { v: new Float32Array(48), own: true, off: true, c: { gait: pickOf(w.seed, 'gait', f ? GAITF : GAITS), stance: pickOf(w.seed, 'stance', STANCE) } }; if (F.off) { F.off = false; F.go = undefined; F.ph = o.ph || 0; F.h = h; } F.tall = Math.hypot(e[4], e[5], e[6]) || 1; F.room = who && who.room || 0; F.wide = who && who.wide || 0; F.pouch = !!(who && who.pouch);
    let turn = h - F.h; if (turn > Math.PI) turn -= TAU; if (turn < -Math.PI) turn += TAU; F.h = h; AVATAR.MOVE.step(F, dt, t, { on: w.on, v: w.v, run: w.run, back: w.back, wave: w.wave, seed: typeof w.seed === 'number' ? w.seed : Math.floor(luck(w.seed) * 1e4), turn: dt > 1e-4 ? clamp(turn / dt, -4, 4) : 0 }); o.ph = F.ph; o.go = undefined; if (who && who.smile) F.v[23] = who.smile;
    if (w.fit && !(w.run && w.on) && !w.wave) { const v = F.v, a = v[14]; holding(v, w.fit, true); if (w.fit.hand) { v[14] = lerp(a, v[14], 0.6); v[18] = w.fit.hand === 1 ? 0.26 : 0.46; v[24] = w.fit.hand === 1 ? -1.25 : -0.12; v[26] = 0; v[28] = w.fit.hand === 1 ? 0.45 : 0.10; } if (w.fit.car === 2) { v[19] = 0.35; v[29] = 0; } } return true;
  }
  const A1 = new Float32Array(24), A2 = new Float32Array(24);
  function move(o, dt, t, w) { return lively(o, dt, t, w) ? 0 : simply(o, dt, t, w); }
  function simply(o, dt, t, w) {      // one of a Crowd, one step on. w: { on: moving, v: how fast, run, back, wave, seed, fit } -> how far up the figure is from where it would stand
    if (o.go === undefined) { o.go = w.on ? 1 : 0; o.rn = w.run ? 1 : 0; o.v0 = w.v; } const e = Math.min(1, dt * 7); o.go += ((w.on ? 1 : 0) - o.go) * e; o.rn += ((w.run ? 1 : 0) - o.rn) * e; if (w.on) o.v0 += (w.v - o.v0) * e;
    const V = o.v, go = o.go < 0.02 ? 0 : o.go > 0.98 ? 1 : o.go, rn = o.rn < 0.02 ? 0 : o.rn > 0.98 ? 1 : o.rn, amp = clamp(0.27 + 0.11 * o.v0, 0.2, 0.52), room = o.v.who && o.v.who.room, am2 = Math.min(clamp(0.36 + 0.05 * o.v0, 0.42, 0.72), room ? room - 0.22 : 1); let y = 0;      // (in a skirt they run with shorter, quicker steps: AVATAR.MOVE.room)
    if (w.on) o.ph = (o.ph || 0) + (w.back ? -1 : 1) * dt * lerp(Math.PI * w.v / (1.63 * Math.sin(amp)), Math.PI * (2.2 + 0.14 * w.v) * (room ? 1 + 0.36 * AVATAR.MOVE.tight(room) : 1), rn);
    if (go < 1) y = stand(V, w.seed, t, w.fit, w.wave && go < 0.5);
    if (go > 0) { let y1 = 0; const S = go < 1 ? A1 : V; if (rn < 1) y1 = stride(S, o.ph, amp, false, w.fit); if (rn > 0) { const R = rn < 1 ? A2 : S, y2 = stride(R, o.ph, am2, true, w.fit); if (rn < 1) { for (let i = 0; i < 16; i++) S[i] += (R[i] - S[i]) * rn; y1 += (y2 - y1) * rn; } else y1 = y2; } if (go < 1) { for (let i = 0; i < 16; i++) V[i] += (S[i] - V[i]) * go; y += (y1 - y) * go; } else y = y1; }
    return y;
  }
  // the same by the numbers alone, for those who only stand (v.of: whose they are)
  const about = (v, seed, t, o, wave) => { const m = v.of; if (m && m.near) { const F = m.fig, dt = F && F.t ? clamp(t - F.t, 0, 0.1) : 0.016; if (lively(m, dt, t, { on: false, v: 0, wave: !!wave, seed, fit: o })) { m.fig.t = t; return 0; } } else if (m && m.fig) m.fig.off = true; return stand(v, seed, t, o, wave); };
  const thrown = (v, ...a) => { if (v.of && v.of.fig) v.of.fig.off = true; limp(v, ...a); };
  return { geo, mat, depth, move, dress, wear, know, stride, stand: about, limp: thrown, luck, knownLooks: () => LOOKS, HAIRS, kit: { Fig, sup, tab, bell, body, bodyAt, bodyFem, skull, headAt, headFem, leg, shin, arm, bare, HL, HB, HLG, HY, HZ } };      // (kit: the shapes of the body and the head at rest, which the player's own figure is made from as well: 49_avatar.js)
})();

// ----------------------------------------------------------------------------- everybody in one place
const manSpot = (() => { const c = mkCanvas(64, 64), g = c.getContext('2d'), gr = g.createRadialGradient(32, 32, 2, 32, 32, 31); gr.addColorStop(0, 'rgba(0,0,0,0.85)'); gr.addColorStop(0.45, 'rgba(0,0,0,0.42)'); gr.addColorStop(1, 'rgba(0,0,0,0)'); g.fillStyle = gr; g.fillRect(0, 0, 64, 64); return new THREE.MeshBasicMaterial({ map: new THREE.CanvasTexture(c), transparent: true, depthWrite: false, opacity: 0.55, polygonOffset: true, polygonOffsetFactor: -3, polygonOffsetUnits: -3 }); })();      // (the dark under their feet)
class Crowd {
  constructor(parent, o) { this.parent = parent; this.o = o; this.list = [];      // (o: as PDRAW.Draw takes it)
    this.sets = {}; this.fr = new THREE.Frustum(); this.pm = new THREE.Matrix4(); this.inv = new THREE.Matrix4(); if (PEOPLE.on) this.draw; else this.set('q0', MAN.geo(0), MAN.mat, true); this.set('d', carFlat, manSpot, false, { order: 2 }); }      // (one of each material from the start, so that their shaders are asked for together with all the others)
  get draw() { return this.dr || (this.dr = new PDRAW.Draw(this.parent, this.o)); }
  add() { const o = { on: false, m: new THREE.Matrix4(), v: new Float32Array(24), y: 0, flat: false, near: false }; o.v.of = o; this.list.push(o); return o; }      // m: where they stand and which way they face; v: 24 numbers (MAN); y: the ground under them; flat: lying down. If they are there: who: somebody of PEOPLE's; fig: { v: 48 numbers, hip }: a pose in all the numbers of 49_avatar.js (AVATAR.MOVE); inside: behind the glass of a car; room: in a room, where the sun throws no shadow of them; d: how far they are from the camera
  set(key, geo, mat, k, o = {}) { const s = this.sets[key] || (this.sets[key] = { geo, mat, k, o, n: 0, cap: 0, mesh: null }); if (!s.cap) this.grow(s, o.cap || 16); return s; }
  grow(s, cap) {
    const g = new THREE.BufferGeometry(), was = s.mesh; for (const k in s.geo.attributes) g.setAttribute(k, s.geo.attributes[k]); g.setIndex(s.geo.index); const m = new THREE.InstancedMesh(g, s.mat, cap); m.instanceMatrix = new THREE.InstancedBufferAttribute(new Float32Array(cap * 16), 16).setUsage(THREE.DynamicDrawUsage); let V = null;
    if (s.k) { V = new THREE.InstancedInterleavedBuffer(new Float32Array(cap * 24), 24, 1); V.setUsage(THREE.DynamicDrawUsage); ['iA', 'iB', 'iC', 'iD', 'iE', 'iF'].forEach((n, i) => g.setAttribute(n, new THREE.InterleavedBufferAttribute(V, 4, i * 4))); }
    if (was) { m.instanceMatrix.array.set(s.M.array); if (V) V.array.set(s.V.array); this.parent.remove(was); was.dispose(); } m.frustumCulled = false; m.castShadow = !!s.o.cast; m.receiveShadow = !!s.k && !s.o.cast; m.renderOrder = s.o.order || 0; if (s.k) m.customDepthMaterial = MAN.depth; s.M = m.instanceMatrix; s.V = V; s.cap = cap; s.mesh = m; this.parent.add(m);
  }
  put(s, e, v) { if (s.n >= s.cap) this.grow(s, s.cap * 2); s.M.array.set(e, s.n * 16); if (v) s.V.array.set(v, s.n * 24); s.n++; }
  at() { const P = this.parent; P.updateWorldMatrix(true, false); return P.matrixWorld.elements; }      // where the place they are in is, and how it is turned: the roads out of town are moved about, a room stands as its house does
  update(cam = camera) {
    if (!PEOPLE.on) return this.simple(cam); cam.updateMatrixWorld(); this.fr.setFromProjectionMatrix(this.pm.multiplyMatrices(cam.projectionMatrix, this.inv.copy(cam.matrixWorld).invert())); const D = this.draw, pl = this.fr.planes, k = Math.tan(cam.fov * D2R / 2) / 0.60 * (POST.Q.level < 2 ? 1.6 : 1), W = this.at(), spots = this.set('d', carFlat, manSpot, false, { order: 2 }); const now = performance.now(); let drawn = 0; spots.n = 0; D.begin();      // (o.born, o.gone: when somebody was made who was not there before, or began to leave for good: they come and go dot by dot, within a second)
    for (const o of this.list) {
      if (!o.on) continue; const e = o.m.elements, a = e[12], b = o.y + 0.95, c = e[14], x = W[0] * a + W[4] * b + W[8] * c + W[12], y = W[1] * a + W[5] * b + W[9] * c + W[13], z = W[2] * a + W[6] * b + W[10] * c + W[14], d = Math.hypot(x - cam.position.x, y - cam.position.y, z - cam.position.z); o.d = d; if (d > 260 / Math.min(k, 1)) continue; let seen = true; for (let i = 0; i < 6; i++) { const p = pl[i]; if (x * p.normal.x + y * p.normal.y + z * p.normal.z + p.constant < -1.3) { seen = ALSO.fr && d < 45 ? ALSO.sees(x, y, z, 1.3) : false; break; } }
      const back = o.room && !seen && d < 9, dark = d < 42 && (seen || d < 24) && !o.inside && !o.room;      // (back: in a room, behind the camera: a mirror may show them)
      o.near = (seen && d < 40 || d < 8) && !o.flat; o.seen = seen; if (!seen && !dark && !back) continue; const w = o.who || o.v.who; if (!w || !PEOPLE.ready(w)) continue; const f = d * k; PEOPLE.close(w, seen ? f : 99); const q = back ? 2 : f < (o.inside ? 3.4 : 4.5) ? 0 : f < 12 ? 1 : f < 32 ? 2 : f < 90 ? 3 : 4, far = this.far && !o.inside && f > (o.afar ? this.far - 1.5 : this.far) ? PEOPLE.afar(w) : null, i = D.row(e, o.fig && !o.fig.off ? o.fig.v : o.v, w, o.fig && !o.fig.off && o.fig.hip), age = o.gone ? 1 - (now - o.gone) / 700 : o.born ? (now - o.born) / 900 : 1; if (age >= 1) o.born = 0; if (age <= 0) continue; if (dark && age > 0.6) { const S = d > 5 ? PEOPLE.shade(w) : null; if (S) D.cast(S, 0, i); else for (const R of w.lots) D.cast(R, Math.max(2, q), i); } if (!seen && !back) continue; drawn++; let fade = age < 1 ? Math.max(0.03, age) : 0;
      if (this.far) { if (!!far !== !!o.afar) { o.afar = !!far; o.melt = o.d0 ? now : 0; } o.d0 = 1; const m = o.melt ? (now - o.melt) / 450 : 1, B = far || m < 1 && w.afar; if (m >= 1) o.melt = 0; else fade = Math.max(0.03, m); if (B && (far || m < 1)) for (const R of B.lots) D.put(R, f < 60 ? 0 : 1, i, far ? fade : -fade); if (far && m >= 1) continue; if (far) fade = -fade; }      // (far: from so many meters on they are one plain figure; the one melts into the other, each has the dots the other leaves out)
      for (const R of w.lots) if (!(R.low && o.inside)) D.put(R, R.hair && q === 2 && f < 20 ? 1 : q, i, fade);
      if (d < 60 && !o.inside && (!o.room || o.spot && d > 4) && age > 0.6) { const s = o.flat ? 1.5 : 0.62; _cv.makeScale(s, 1, s).setPosition(e[12], o.y + 0.014, e[14]); this.put(spots, _cv.elements); }
    }
    D.end(); const s = spots; s.mesh.count = s.n; s.mesh.visible = s.n > 0; if (s.n) { s.M.updateRange.count = s.n * 16; s.M.needsUpdate = true; } this.drawn = drawn;
  }
  simple(cam) {      // the one figure for everybody, where there is no WebGL 2
    cam.updateMatrixWorld(); this.fr.setFromProjectionMatrix(this.pm.multiplyMatrices(cam.projectionMatrix, this.inv.copy(cam.matrixWorld).invert())); const pl = this.fr.planes, k = Math.tan(cam.fov * D2R / 2) / 0.60 * (POST.Q.level < 2 ? 1.6 : 1); for (const q in this.sets) this.sets[q].n = 0; let drawn = 0; const px = this.parent.position.x, pz = this.parent.position.z;      // (px, pz: where the place they are in is: the roads out of town are moved about)
    for (const o of this.list) {
      if (!o.on) continue; const e = o.m.elements, x = px - e[12], y = o.y + 0.95, z = pz + e[14], d = Math.hypot(x - cam.position.x, y - cam.position.y, z - cam.position.z); if (d > 260 / Math.min(k, 1)) continue; let seen = true; for (let i = 0; i < 6; i++) { const p = pl[i]; if (x * p.normal.x + y * p.normal.y + z * p.normal.z + p.constant < -1.3) { seen = false; break; } }
      if (d < 95 && (seen || d < 24)) this.put(this.set('s', MAN.geo(0), SHADE_ONLY, true, { cast: true }), e, o.v); if (!seen) continue; drawn++; const f = d * k, q = f < 9 ? 2 : f < 34 ? 1 : 0; this.put(this.set('q' + q, MAN.geo(q), MAN.mat, true), e, o.v);
      if (d < 60) { const w = o.flat ? 1.5 : 0.62; _cv.makeScale(w, 1, w).setPosition(e[12], o.y + 0.014, e[14]); this.put(this.set('d', carFlat, manSpot, false, { order: 2 }), _cv.elements); }
    }
    for (const q in this.sets) { const s = this.sets[q], m = s.mesh; m.count = s.n; m.visible = s.n > 0; if (!s.n) continue; s.M.updateRange.count = s.n * 16; s.M.needsUpdate = true; if (s.V) { s.V.updateRange.count = s.n * 24; s.V.needsUpdate = true; } }
    this.drawn = drawn;
  }
}
