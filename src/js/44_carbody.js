// =====================================================================================
// The shapes of the cars: the one being driven, the traffic, the parked ones, the police
// and the rivals on the circuit. A body is worked out from a few smooth lines (CAR_SPEC):
// its outline from above, the lines of its sides, nose and tail, the skin of its hood and
// its roof. A panel is a piece of such a skin cut up as finely as it needs to be, so a car
// two blocks away and the one being driven have the same shape and catch the light the
// same way. Lamps, grilles, shut lines and trim are laid on the skins; what they and the
// wheels are made of is in 45_carparts.js.
// Local axes: +z forward, +x right, +y up. Only the right half is worked out; the left is
// its mirror image. How finely (q): -1 far off, 0 parked, 1 in the traffic, 2 the player's.
// =====================================================================================
// W: how wide; wr, ar: wheel and wheel arch; axF, axR: the axles; top, bot: the hood line and the bottom line, [z, y] from the tail to the nose;
// cabin: foot of the rear glass, roof (rear, front), foot of the windscreen; doors: where the shut lines are. These also say how a car handles and
// what it bumps into (60_car.js), so they stay as they are. st: what a type looks like, over what all of them have in common (CAR_STYLE)
const CAR_SPEC = {
  sedan: {
    W: 1.82, wr: 0.335, ar: 0.42, axF: 1.42, axR: -1.33,
    top: [[-2.3, 0.87], [-2.2, 0.99], [-1.6, 1.03], [0.8, 1.0], [1.75, 0.9], [2.18, 0.79], [2.3, 0.69]],
    bot: [[-2.3, 0.33], [-2.0, 0.25], [2.05, 0.215], [2.3, 0.235]],
    cabin: [[-1.62, 1.0], [-1.0, 1.43], [0.1, 1.45], [0.85, 1.0]], pillars: [-0.32], doors: [0.84, -0.32, -1.1], bowW: 0.11, bowB: 0.07,
    st: {}
  },
  suv: {
    W: 1.9, wr: 0.37, ar: 0.46, axF: 1.45, axR: -1.38, rp: 0.11,
    top: [[-2.33, 1.0], [-2.25, 1.1], [0.95, 1.1], [1.85, 1.02], [2.22, 0.92], [2.33, 0.82]],
    bot: [[-2.33, 0.41], [-2.05, 0.31], [2.08, 0.28], [2.33, 0.31]],
    cabin: [[-2.22, 1.1], [-2.0, 1.7], [0.2, 1.72], [0.98, 1.1]], pillars: [-0.25, -1.3], doors: [0.9, -0.25, -1.12], bowW: 0.1, bowB: 0.03,
    st: { flare: 0.03, gap: 0.075, nose: [0.85, 2.9, 3.6], tail: [0.55, 3.2, 3.4], bl: [0.5, 3.2, 3.4], pc: [1.94, 2.24] }
  },
  hatch: {
    W: 1.76, wr: 0.32, ar: 0.4, axF: 1.28, axR: -1.22,
    top: [[-2.03, 0.88], [-1.94, 0.98], [0.72, 0.98], [1.6, 0.88], [1.94, 0.77], [2.04, 0.68]],
    bot: [[-2.03, 0.33], [-1.78, 0.25], [1.82, 0.22], [2.04, 0.24]],
    cabin: [[-1.92, 0.98], [-1.5, 1.44], [0.02, 1.46], [0.76, 0.98]], pillars: [-0.3, -1.05], doors: [0.78, -0.3, -1.0], bowW: 0.1, bowB: 0.05,
    st: { nose: [0.9, 2.5, 3.2], tail: [0.55, 2.8, 3.0], bl: [0.5, 2.8, 3.0], pc: [1.80, 2.32] }
  },
  pickup: {
    W: 1.95, wr: 0.39, ar: 0.48, axF: 1.75, axR: -1.55, rp: 0.09, crown: 0.012,
    top: [[-2.65, 1.06], [-2.6, 1.12], [1.2, 1.12], [2.1, 1.06], [2.52, 0.96], [2.65, 0.85]],
    bot: [[-2.65, 0.5], [-2.35, 0.38], [2.4, 0.34], [2.65, 0.38]],
    cabin: [[-0.6, 1.12], [-0.48, 1.76], [0.55, 1.78], [1.22, 1.12]], pillars: [0.05], doors: [1.1, 0.05], bowW: 0.09, bowB: 0.02, bed: [-2.5, -0.72],
    st: { flare: 0.03, gap: 0.085, nose: [0.7, 3.6, 4.2], tail: [0.35, 4.5, 4.5], bl: [0.22, 5, 4], pc: [1.93, 2.24] }
  },
  // bodies only the garage uses (the traffic keeps to the four above)
  coupe: {      // low two-door with a long fastback
    W: 1.86, wr: 0.34, ar: 0.425, axF: 1.38, axR: -1.32,
    top: [[-2.25, 0.86], [-2.14, 0.95], [-1.5, 0.99], [0.75, 0.95], [1.7, 0.86], [2.13, 0.75], [2.25, 0.66]],
    bot: [[-2.25, 0.33], [-1.95, 0.22], [2.0, 0.19], [2.25, 0.21]],
    cabin: [[-1.72, 0.97], [-0.62, 1.3], [0.08, 1.32], [0.78, 0.95]], pillars: [-0.45], doors: [0.78, -0.45], bowW: 0.12, bowB: 0.09, tumb: 0.4,
    st: { flare: 0.034, pc: [1.72, 2.30] }
  },
  wagon: {      // a sedan's nose with the roof carried to the tail
    W: 1.84, wr: 0.335, ar: 0.42, axF: 1.45, axR: -1.38,
    top: [[-2.35, 0.9], [-2.27, 1.0], [0.82, 1.0], [1.78, 0.9], [2.22, 0.79], [2.35, 0.69]],
    bot: [[-2.35, 0.34], [-2.05, 0.25], [2.1, 0.215], [2.35, 0.235]],
    cabin: [[-2.26, 1.0], [-1.86, 1.45], [0.12, 1.47], [0.88, 1.0]], pillars: [-0.3, -1.25], doors: [0.86, -0.3, -1.08], bowW: 0.11, bowB: 0.04,
    st: { tail: [0.6, 2.9, 3.2], bl: [0.55, 2.9, 3.2], pc: [1.88, 2.32] }
  },
  van: {        // tall one-box with a short nose
    W: 1.94, wr: 0.345, ar: 0.435, axF: 1.6, axR: -1.45, rp: 0.1, crown: 0.015,
    top: [[-2.4, 1.08], [-2.33, 1.16], [1.45, 1.16], [2.05, 1.06], [2.3, 0.94], [2.4, 0.84]],
    bot: [[-2.4, 0.4], [-2.1, 0.3], [2.15, 0.27], [2.4, 0.29]],
    cabin: [[-2.32, 1.16], [-2.16, 1.9], [0.75, 1.92], [1.5, 1.16]], pillars: [0.2, -1.1], doors: [1.4, 0.2, -1.1], bowW: 0.08, bowB: 0.02, tumb: 0.2,
    st: { nose: [0.75, 2.9, 3.4], tail: [0.4, 3.8, 4.2], bl: [0.36, 3.8, 4.2], pc: [1.93, 2.28] }
  },
  offroad: {    // short, square and high off the ground
    W: 1.9, wr: 0.42, ar: 0.55, axF: 1.32, axR: -1.3, rp: 0.06, crown: 0.01, ww: 0.29,
    top: [[-2.15, 1.1], [-2.1, 1.16], [0.7, 1.16], [0.8, 1.13], [2.0, 1.1], [2.12, 1.04], [2.15, 0.92]],
    bot: [[-2.15, 0.62], [-1.95, 0.5], [1.95, 0.5], [2.15, 0.58]],
    cabin: [[-2.08, 1.16], [-2.0, 1.86], [0.35, 1.86], [0.72, 1.16]], pillars: [-0.35, -1.25], doors: [0.66, -0.35], bowW: 0.03, bowB: 0.01, tumb: 0.12,
    st: { flare: 0.05, gap: 0.10, nose: [0.4, 5, 5], tail: [0.3, 5, 5], ws: [0.2, 5, 4], bl: [0.24, 5, 5], pa: [0.72, 0.84], pc: [1.93, 2.26] }
  },
  wedge: {      // low and wide, the cabin pushed forward
    W: 1.98, wr: 0.335, ar: 0.4, axF: 1.4, axR: -1.3, rp: 0.16, crown: 0.02, sit: -0.07,
    top: [[-2.25, 0.86], [-2.16, 0.94], [-1.2, 0.97], [0.2, 0.93], [0.95, 0.89], [1.4, 0.85], [1.9, 0.72], [2.17, 0.6], [2.25, 0.53]],
    bot: [[-2.25, 0.3], [-1.98, 0.19], [2.0, 0.16], [2.25, 0.17]],
    cabin: [[-1.25, 0.97], [-0.55, 1.19], [0.15, 1.2], [1.0, 0.89]], pillars: [-0.5], doors: [0.95, -0.45], bowW: 0.14, bowB: 0.08, tumb: 0.5,
    st: { flare: 0.045, nose: [1.15, 2.2, 3.0], pc: [1.70, 2.30] }
  },
  mini: {       // a city car: short, upright, a wheel at each corner
    W: 1.66, wr: 0.29, ar: 0.335, axF: 1.12, axR: -1.08,
    top: [[-1.65, 0.9], [-1.58, 0.98], [0.75, 0.98], [1.3, 0.9], [1.57, 0.79], [1.65, 0.7]],
    bot: [[-1.65, 0.33], [-1.45, 0.25], [1.45, 0.23], [1.65, 0.26]],
    cabin: [[-1.57, 0.98], [-1.3, 1.5], [0.25, 1.52], [0.85, 0.98]], pillars: [-0.2], doors: [0.8, -0.2], bowW: 0.09, bowB: 0.03, tumb: 0.3,
    st: { gap: 0.05, flare: 0.026, nose: [0.7, 2.5, 3.0], tail: [0.5, 2.7, 3.0], bl: [0.45, 2.7, 3.0], pc: [1.82, 2.32] }
  }
};
const CAR_TYPES = ['sedan', 'suv', 'hatch', 'pickup'];
const CAR_COLORS = [0xf2f2f0, 0x1a1b1d, 0xb9bcc0, 0x6f7378, 0x2a4b7c, 0x9c1f24, 0x2f4a3a, 0xc7b99a, 0x1d2b45, 0xa35a2a];
const CAR_STYLE = {
  flare: 0.022, gap: 0.062,                                   // how far the wheel arches stand out, and the gap between arch and tire
  nose: [1.0, 2.5, 3.2], tail: [0.75, 2.8, 3.0],              // the curved ends of the outline from above: how long, and the two powers of the curve (2: an ellipse; more: squarer)
  drop: [0.055, 0.035], level: [0.72, 0.85], hood: [0.58, 0.40, 0.013],   // how far the hood and the tail fall away toward their edges; how level their front and rear edges run; the raised middle of the hood: half as wide as this at the windscreen, at the nose, and how high
  // how far the sides, the nose and the tail lie inside the outline: [how far up, how far in]. The sides have a crease in them (KT), ck: how high it runs at the front axle and at the rear one
  ps: [[0, 0.080], [0.045, 0.042], [0.11, 0.014], [0.17, 0.013], [0.34, 0.026], [0.52, 0.024], [0.68, 0], [0.74, 0.003], [1, 0.034]], ck: [0.64, 0.71],
  pf: [[0, 0.11], [0.06, 0.06], [0.14, 0.022], [0.30, 0], [0.42, 0.002], [0.55, 0.014], [0.75, 0.03], [1, 0.055]],
  pr: [[0, 0.13], [0.06, 0.075], [0.13, 0.026], [0.22, 0.004], [0.32, 0], [0.45, 0.002], [0.485, 0.008], [0.515, 0.028], [0.55, 0.036], [0.76, 0.030], [0.88, 0.018], [0.95, 0.012], [1, 0.014]],
  rim: [[0.055, 0.075], [0.035, 0.032], [0.03, 0.04]],        // how the edges are rounded over at the top, at the nose, the sides and the tail: how far down, how far in
  sill: 0.075, ws: [0.45, 2.2, 3.6], bl: [0.42, 2.4, 3.4], crown: 0.035,    // how far in from the outline the glass stands; windscreen and rear glass from above, as nose and tail
  pa: [0.69, 0.79], pc: [1.92, 2.28],                         // where, going round the cabin (0: the middle of the windscreen, 1 to 2: the side, 3: the middle of the rear glass), the pillars stand
  foot: 0.03
};
const smooth01 = (a, b, x) => { const t = clamp((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); };

// monotone cubic through [z, y] points (no overshoot), and plain linear interpolation
function pchip(P) {
  const n = P.length, d = [], m = [];
  for (let i = 0; i < n - 1; i++) d.push((P[i + 1][1] - P[i][1]) / (P[i + 1][0] - P[i][0]));
  m[0] = d[0]; m[n - 1] = d[n - 2];
  for (let i = 1; i < n - 1; i++) m[i] = d[i - 1] * d[i] <= 0 ? 0 : 2 * d[i - 1] * d[i] / (d[i - 1] + d[i]);
  return z => {
    if (z <= P[0][0]) return P[0][1]; if (z >= P[n - 1][0]) return P[n - 1][1];
    let i = 0; while (z > P[i + 1][0]) i++;
    const h = P[i + 1][0] - P[i][0], t = (z - P[i][0]) / h, t2 = t * t, t3 = t2 * t;
    return (2 * t3 - 3 * t2 + 1) * P[i][1] + (t3 - 2 * t2 + t) * h * m[i] + (-2 * t3 + 3 * t2) * P[i + 1][1] + (t3 - t2) * h * m[i + 1];
  };
}
function plin(P) {
  const n = P.length;
  return z => { if (z <= P[0][0]) return P[0][1]; if (z >= P[n - 1][0]) return P[n - 1][1]; let i = 0; while (z > P[i + 1][0]) i++; return P[i][1] + (P[i + 1][1] - P[i][1]) * (z - P[i][0]) / (P[i + 1][0] - P[i][0]); };
}

const V3 = {                     // points and directions as [x, y, z]
  sub: (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]], mad: (a, b, k) => [a[0] + b[0] * k, a[1] + b[1] * k, a[2] + b[2] * k], dot: (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2],
  cross: (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]], unit: a => { const l = Math.hypot(a[0], a[1], a[2]) || 1; return [a[0] / l, a[1] / l, a[2] / l]; }, mix: (a, b, t) => [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t]
};
// which way a skin faces at (u, v): fn gives its points. eu, ev: how far to either side to look
const skinNormal = (fn, u, v, eu = 0.004, ev = 0.004) => V3.unit(V3.cross(V3.sub(fn(u + eu, v), fn(u - eu, v)), V3.sub(fn(u, v + ev), fn(u, v - ev))));

// ----------------------------------------------------------------------------- the skins of a body
const CARSHAPE = new Map(), CAR_KT = 0.68;
function carShape(s) {
  if (CARSHAPE.has(s)) return CARSHAPE.get(s);
  const st = Object.assign({}, CAR_STYLE, s.st), c = s.cabin, hw = s.W / 2, w = hw - st.flare, zR = s.top[0][0], zF = s.top[s.top.length - 1][0], tumb = s.tumb || 0.36;
  const yT = pchip(s.top), botF = plin(s.bot), AX = [s.axF, s.axR], wr = s.wr * 1.045, ra = wr + st.gap - 0.012, ya = wr + 0.004, [zg0, zr0, zr1, zg1] = c.map(p => p[0]), yBase = z => c[0][1] + (c[3][1] - c[0][1]) * (z - zg0) / (zg1 - zg0);

  // ---- the outline from above at its widest, by distance along it from the middle of the nose round the right side to the middle of the tail
  const H = 0.01, raw = [], K = 240, end = (i, z0, q, d) => { const a = i / K * Math.PI / 2; raw.push([w * Math.pow(Math.sin(a), 2 / q[1]), z0 - d * q[0] + d * q[0] * Math.pow(Math.max(0, Math.cos(a)), 2 / q[2])]); };
  for (let i = 0; i <= K; i++) end(i, zF, st.nose, 1); for (let i = K; i >= 0; i--) end(i, zR, st.tail, -1);
  const cum = [0]; for (let i = 1; i < raw.length; i++) cum.push(cum[i - 1] + Math.hypot(raw[i][0] - raw[i - 1][0], raw[i][1] - raw[i - 1][1]));
  const len = cum[cum.length - 1], n = Math.round(len / H), h = len / n, OX = new Float32Array(n + 1), OZ = new Float32Array(n + 1), NX = new Float32Array(n + 1), NZ = new Float32Array(n + 1);
  for (let i = 0, j = 0; i <= n; i++) { const d = i * h; while (j < cum.length - 2 && cum[j + 1] < d) j++; const f = (d - cum[j]) / (cum[j + 1] - cum[j] || 1); OX[i] = raw[j][0] + (raw[j + 1][0] - raw[j][0]) * f; OZ[i] = raw[j][1] + (raw[j + 1][1] - raw[j][1]) * f; }
  const px = i => i < 0 ? -OX[-i] : i > n ? -OX[2 * n - i] : OX[i], pz = i => i < 0 ? OZ[-i] : i > n ? OZ[2 * n - i] : OZ[i];
  for (let i = 0; i <= n; i++) { let x = 0, z = 0; for (const k of [2, 4, 6]) { const a = px(i + k) - px(i - k), b = pz(i + k) - pz(i - k), l = Math.hypot(a, b); x -= b / l; z += a / l; } const l = Math.hypot(x, z); NX[i] = x / l; NZ[i] = z / l; }
  const plan = d => {              // -> [x, z, and which way is out]
    let g = 1; if (d < 0) { d = -d; g = -1; } else if (d > len) { d = 2 * len - d; g = -1; }
    const q = d / h, i = Math.min(n - 1, q | 0), f = q - i, x = NX[i] + (NX[i + 1] - NX[i]) * f, z = NZ[i] + (NZ[i + 1] - NZ[i]) * f, l = Math.hypot(x, z); return [g * (OX[i] + (OX[i + 1] - OX[i]) * f), OZ[i] + (OZ[i + 1] - OZ[i]) * f, g * x / l, z / l];
  };
  const find = (A, v, a, b, up) => { while (b - a > 1) { const m = a + b >> 1; if (A[m] < v === up) a = m; else b = m; } const f = (v - A[a]) / (A[b] - A[a] || 1); return (a + clamp(f, 0, 1)) * h; }, mid = Math.round(n / 2);
  const atZ = z => find(OZ, z, 0, n, false), atX = x => find(OX, x, 0, mid, true), atXR = x => find(OX, x, mid, n, false);      // how far along it is at a z (going round), and at an x on the nose or the tail

  // ---- the top skin: the hood, the tail, and the ledge the windows stand on
  const isF = z => smooth01(zg1 - 0.22, zg1 + 0.12, z), isR = z => smooth01(zg0 + 0.2, zg0 - 0.06, z);
  const edgeY = z => { const f = isF(z), r = isR(z) * (1 - f), y = yT(z); return f * (y - st.drop[0]) + r * (y - st.drop[1]) + (1 - f - r) * (yBase(z) - 0.012); };
  const ENDS = [0, 1].map(k => { const t = new Float32Array(41); for (let i = 0; i <= 40; i++) { const x = w * 0.9 * i / 40; t[i] = plan(k ? atXR(x) : atX(x))[1]; } return t; }), endZ = (k, x) => { const q = Math.min(39.999, Math.abs(x) / (w * 0.9) * 40), i = q | 0; return ENDS[k][i] + (ENDS[k][i + 1] - ENDS[k][i]) * (q - i); };
  const level = (x, z) => { if (z > zg1) { const e = endZ(0, x), u = clamp((z - zg1) / (e - zg1), 0, 1.2); return z + (zF - e) * st.level[0] * u * u; } if (z < zg0) { const e = endZ(1, x), u = clamp((z - zg0) / Math.min(-0.05, e - zg0), 0, 1.2); return z + (zR - e) * st.level[1] * u * u; } return z; };
  const deck = (x, z) => {
    z = level(x, z); const y = yT(z), a = Math.abs(x), f = isF(z); let v = y + (edgeY(z) - y) * Math.pow(Math.min(1.1, a / w), 2.6);
    if (f > 0 && st.hood) { const u = clamp((z - zg1) / (zF - zg1), 0, 1), k = lerp(st.hood[0], st.hood[1], u); v += f * st.hood[2] * (1 - smooth01(k - 0.045, k + 0.03, a)) * smooth01(1.0, 0.70, u); } return v;
  };
  const deckN = (x, z) => { const e = 0.004; return V3.unit([(deck(x - e, z) - deck(x + e, z)) / (2 * e), 1, (deck(x, z - e) - deck(x, z + e)) / (2 * e)]); };

  // ---- the hull: sides, nose and tail. s: how far along the outline; t: how far up, 0 at the bottom, 1 where it would meet the top skin if the edge between them were sharp
  const split = P => { const k = P.findIndex(q => q[0] === CAR_KT); if (k < 0) return pchip(P); const a = pchip(P.slice(0, k + 1)), b = pchip(P.slice(k)); return t => t < CAR_KT ? a(t) : b(t); };
  const pf = pchip(st.pf), pr = pchip(st.pr), ps = split(st.ps), gam = z => Math.log(CAR_KT) / Math.log(lerp(st.ck[1], st.ck[0], clamp((z - s.axR) / (s.axF - s.axR), -0.3, 1.3)));
  const isN = o => smooth01(0.28, 0.85, o[3]), isT = o => smooth01(0.28, 0.85, -o[3]);
  const inset = (o, t) => { const a = isN(o), b = isT(o), m = 1 - a - b; return (a > 0 ? a * pf(t) : 0) + (b > 0 ? b * pr(t) : 0) + (m > 0 ? m * ps(Math.pow(Math.max(0, t), gam(o[1]))) : 0); };
  const bulge = (o, y) => { let q = 0; for (const ax of AX) q = Math.max(q, 1 - smooth01(ra, ra + 0.17, Math.hypot(o[1] - ax, y - ya))); return q * st.flare * (1 - 0.8 * Math.max(isN(o), isT(o))); };
  const memo = new Map();
  const col = d => {               // what is the same all the way up at one place along the outline
    let k = memo.get(d); if (k) return k; const o = plan(d), a = isN(o), b = isT(o), m = 1 - a - b, R = st.rim, rh = a * R[0][0] + m * R[1][0] + b * R[2][0], re = a * R[0][1] + m * R[1][1] + b * R[2][1];
    const q = inset(o, 1), yt = deck(o[0] - o[2] * q, o[1] - o[3] * q), yb = Math.min(botF(o[1]), yt - 0.1), B = [o[0] - o[2] * (q + re), 0, o[1] - o[3] * (q + re)]; B[1] = deck(B[0], B[2]);
    k = { o, yb, yt, tA: 1 - rh / (yt - yb), B, side: m }; memo.set(d, k); return k;
  };
  const hull = (d, t) => { const k = col(d), o = k.o, y = k.yb + (k.yt - k.yb) * t, q = inset(o, t) - bulge(o, y); return [o[0] - o[2] * q, y, o[1] - o[3] * q]; };
  const skin = (d, u) => {         // the hull and the edge above it as one: u up to 1 on the hull, 1 to 2 over the edge
    const k = col(d); if (u <= 1) return hull(d, u * k.tA);
    const b = Math.min(u, 2.2) - 1, A = hull(d, k.tA), M = hull(d, 1), a = (1 - b) * (1 - b), e = 2 * b * (1 - b), f = b * b; return [a * A[0] + e * M[0] + f * k.B[0], a * A[1] + e * M[1] + f * k.B[1], a * A[2] + e * M[2] + f * k.B[2]];
  };
  const skinN = (d, u) => u >= 1.999 ? deckN(col(d).B[0], col(d).B[2]) : skinNormal(skin, d, u, 0.006, 0.006);
  const lip = d => { const o = plan(d); for (const ax of AX) { const z = Math.abs(o[1] - ax); if (z < ra) return ya + Math.sqrt(ra * ra - z * z); } return -1; };      // the edge of a wheel arch
  const uOf = (d, y) => { const k = col(d); return clamp((y - k.yb) / (k.yt - k.yb) / k.tA, 0, 1); };
  const low = d => { const y = lip(d); return y < 0 ? 0 : uOf(d, y); };
  const row = (d, t) => { const k = col(d); return Math.min(1, Math.pow(t, lerp(1, 1 / gam(k.o[1]), k.side)) / k.tA); };       // how far up a line of the profile runs here (the crease rises toward the tail)
  const sweep = (d, q) => { const B = col(d).B; return [B[0] * (1 - q), 0, B[2]]; };
  const deckAt = (d, q) => { const p = sweep(d, q); p[1] = deck(p[0], p[2]); return p; };                 // the top skin, from its edge straight across to the middle

  // ---- the cabin, the same way: p goes round it, y up
  const wb = w - st.sill, roofH = Math.max(c[1][1], c[2][1]) - Math.min(c[0][1], c[3][1]);
  const lineF = y => { const f = (y - c[3][1]) / (c[2][1] - c[3][1]); return c[3][0] + (c[2][0] - c[3][0]) * f + 0.06 * f * (1 - f); }, lineR = y => { const f = (y - c[0][1]) / (c[1][1] - c[0][1]); return c[0][0] + (c[1][0] - c[0][0]) * f - 0.05 * f * (1 - f); };
  const half = (z, y) => { const q = y - yBase(z); return wb - tumb * q * (0.82 + 0.22 * q / roofH); };
  const cab = (p, y) => {
    let g = 1, z, k = 1; if (p < 0) { p = -p; g = -1; } else if (p > 3) { p = 6 - p; g = -1; } const a = lineF(y), b = lineR(y), m = (a - b) * 0.42, lf = Math.min(st.ws[0], m), lr = Math.min(st.bl[0], m);
    if (p < 1) { const r = p * Math.PI / 2; k = Math.pow(Math.sin(r), 2 / st.ws[1]); z = a - lf + lf * Math.pow(Math.cos(r), 2 / st.ws[2]); } else if (p <= 2) z = lerp(a - lf, b + lr, p - 1); else { const r = (3 - p) * Math.PI / 2; k = Math.pow(Math.sin(r), 2 / st.bl[1]); z = b + lr - lr * Math.pow(Math.cos(r), 2 / st.bl[2]); }
    return [g * k * half(z, y), y, z];
  };
  const xe = wb - tumb * roofH, crown = s.crown === undefined ? st.crown : s.crown + 0.012;
  const roof = (x, z) => { const u = (z - zr0) / (zr1 - zr0); return c[1][1] + (c[2][1] - c[1][1]) * u + 0.072 * u * (1 - u) + crown * (1 - x * x / (xe * xe)); };
  const roofN = (x, z) => { const e = 0.004; return V3.unit([(roof(x - e, z) - roof(x + e, z)) / (2 * e), 1, (roof(x, z - e) - roof(x, z + e)) / (2 * e)]); };
  const memoC = new Map();
  const cap = p => {               // where the wall of the cabin would meet the roof, and how the edge there is rounded
    let k = memoC.get(p); if (k) return k; let y = c[2][1]; for (let i = 0; i < 9; i++) { const q = cab(p, y); y = lerp(y, roof(q[0], q[2]), 0.7); }
    const a = cab(p + 0.004, y), b = cab(p - 0.004, y), C0 = cab(p, y), l = Math.hypot(a[0] - b[0], a[2] - b[2]) || 1, nx = (b[2] - a[2]) / l, nz = (a[0] - b[0]) / l;   // out, seen from above
    const f = smooth01(0.3, 0.9, Math.abs(nz)), hh = lerp(0.062, 0.045, f), e = lerp(0.085, 0.13, f), B = [C0[0] - nx * e, 0, C0[2] - nz * e]; B[1] = roof(B[0], B[2]);
    const z0 = cab(p, c[3][1])[2]; k = { y, yA: y - hh, y0: yBase(z0) - 0.035, yb: yBase(z0), C: C0, B, nx, nz }; memoC.set(p, k); return k;
  };
  const wall = (p, v) => {         // v: 0 at the foot, 1 where the edge of the roof begins, 2 on the roof
    const k = cap(p); if (v <= 1) { const y = lerp(k.y0, k.yA, v), q = cab(p, y); if (st.foot) { const m = foot(p) * st.foot * Math.exp(-(y - k.yb) / 0.04); if (m > 1e-4) { q[0] += k.nx * m; q[2] += k.nz * m; } } return q; }
    const b = Math.min(v, 2.2) - 1, A = cab(p, k.yA), a = (1 - b) * (1 - b), e = 2 * b * (1 - b), f = b * b; return [a * A[0] + e * k.C[0] + f * k.B[0], a * A[1] + e * k.C[1] + f * k.B[1], a * A[2] + e * k.C[2] + f * k.B[2]];
  };
  const foot = p => smooth01(st.pc[0] + 0.01, st.pc[0] + 0.10, p) * smooth01(st.pc[1] - 0.01, st.pc[1] - 0.10, p);       // the rear pillars flow out into the tail
  const wallN = (p, v) => v >= 1.999 ? roofN(cap(p).B[0], cap(p).B[2]) : skinNormal(wall, p, v, 0.006, 0.01);
  const roofAt = (p, q) => { const B = cap(p).B, x = B[0] * (1 - q); return [x, roof(x, B[2]), B[2]]; };
  const vOf = (p, y) => { const k = cap(p); return clamp((y - k.y0) / (k.yA - k.y0), 0, 1); };
  const pOf = (z, y) => { const a = lineF(y), b = lineR(y), m = (a - b) * 0.42, lf = Math.min(st.ws[0], m), lr = Math.min(st.bl[0], m); return clamp(1 + (a - lf - z) / (a - lf - b - lr), 1, 2); };   // on the side

  const glassZ = x => { let a = 0, b = 1.3; x = Math.abs(x); for (let i = 0; i < 14; i++) { const m = (a + b) / 2; if (cab(m, c[3][1])[0] < x) a = m; else b = m; } return cab(a, c[3][1])[2]; };
  const glassX = z => { const y = yBase(z), F = lineF(y), R = lineR(y), m = (F - R) * 0.42, lf = Math.min(st.ws[0], m), lr = Math.min(st.bl[0], m); let k = 1; if (z >= F || z <= R) return 0; if (z > F - lf) k = Math.pow(1 - Math.pow((z - F + lf) / lf, st.ws[2]), 1 / st.ws[1]); else if (z < R + lr) k = Math.pow(1 - Math.pow((R + lr - z) / lr, st.bl[2]), 1 / st.bl[1]); return k * half(z, y); };      // half as wide as the glass stands apart, at z
  const S = { s, st, glassZ, glassX, hw, w, wr, zR, zF, zg0, zr0, zr1, zg1, zc0: zg1 - s.bowW - 0.03, zc1: zg0 + s.bowB + 0.03, ra, ya, yT, botF, len, plan, atZ, atX, atXR, deck, deckN, deckAt, hull, skin, skinN, col, lip, low, uOf, row, isF, isR, yBase, cab, cap, wall, wallN, roof, roofN, roofAt, vOf, pOf, lineF, lineR, xe, half };
  S.yB = z => Math.max(botF(z), lip(atZ(z)));                                  // the bottom edge
  S.W = z => { const u = z > 0 ? clamp((z - 0.3 * zF) / (0.7 * zF), 0, 1) : clamp((z - 0.3 * zR) / (0.7 * zR), 0, 1); return hw - (z > 0 ? 0.05 : 0.035) * u * u; };      // half as wide as the car is, for what is fitted to it: the wheels stand by it
  S.sec = z => { const k = col(atZ(z)); return { yb: S.yB(z), yt: yT(z), w: S.W(z) }; };
  S.sideX = (z, y) => { const d = atZ(z), k = col(d); return hull(d, clamp((y - k.yb) / (k.yt - k.yb), 0, 1))[0]; };
  S.topY = (z, x) => deck(x, z);
  CARSHAPE.set(s, S); return S;
}

// ----------------------------------------------------------------------------- cutting the skins up
// da, dl: a new column after turning this much (rad), or after this far (m); na: columns over a wheel arch; T: the lines up the hull; R: steps over its edge; hd: across the hood;
// C: columns round the cabin (windscreen, pillar, side, pillar, rear glass); G: rows of glass; E: steps over the edge of the roof; X: across the roof; ws: round a wheel
const CAR_CUT = {
  '-1': { da: 0.50, dl: 1.6, na: 3, T: [0, 0.10, 0.68, 1], R: 1, hd: 1, C: [2, 1, 1, 1, 2], G: 1, E: 1, X: 1, ws: 8, pn: 1 },
  0: { da: 0.40, dl: 0.62, na: 4, T: [0, 0.10, 0.34, 0.68, 1], R: 2, hd: 2, C: [3, 1, 2, 2, 3], G: 1, E: 1, X: 2, ws: 10, pn: 2 },
  1: { da: 0.23, dl: 0.32, na: 9, T: [0, 0.05, 0.10, 0.20, 0.42, 0.60, 0.68, 0.74, 1], R: 3, hd: 3, C: [5, 2, 4, 3, 5], G: 3, E: 2, X: 3, ws: 22, pn: 4 },
  2: { da: 0.085, dl: 0.12, na: 20, T: [0, 0.025, 0.05, 0.075, 0.10, 0.13, 0.17, 0.22, 0.28, 0.34, 0.40, 0.46, 0.50, 0.535, 0.57, 0.61, 0.65, 0.673, 0.68, 0.687, 0.72, 0.77, 0.83, 0.90, 0.95, 1], R: 6, hd: 7, C: [14, 5, 12, 9, 14], G: 7, E: 5, X: 7, ws: 36, pn: 14 }
};
const _WHITE = new THREE.Color(1, 1, 1);
// one triangle and its mirror image; a corner is [point, normal, color]. Which way round it goes is worked out from the normals
function carTri(pb, a, b, c, one) {
  const u = V3.sub(b[0], a[0]), v = V3.sub(c[0], a[0]), g = V3.cross(u, v); if (g[0] * g[0] + g[1] * g[1] + g[2] * g[2] < 1e-13) return;
  if (g[0] * (a[1][0] + b[1][0] + c[1][0]) + g[1] * (a[1][1] + b[1][1] + c[1][1]) + g[2] * (a[1][2] + b[1][2] + c[1][2]) < 0) { const q = b; b = c; c = q; }
  for (const x of one ? [one] : [1, -1]) { let o = 0; for (const q of x > 0 ? [a, b, c] : [a, c, b]) o = pb.corner(x * q[0][0], q[0][1], q[0][2], x * q[1][0], q[1][1], q[1][2], q[2]); pb.face(o - 2, o - 1, o); }
}
// a piece of a skin: fn(u, v) and which way it faces, nor(u, v), cut along the lines us and vs (a v may depend on u). o: push (how far out), flip (seen from behind), one (1 or -1: that side only), hue(u, v, i, j)
function carSheet(pb, fn, nor, us, vs, c, o = {}) {
  const G = us.map((u, i) => vs.map((q, j) => { const v = typeof q === 'function' ? q(u) : q, N = nor(u, v), P = fn(u, v); return [o.push ? V3.mad(P, N, o.push) : P, o.flip ? [-N[0], -N[1], -N[2]] : N, o.hue ? o.hue(u, v, i, j) : c]; }));
  for (let i = 0; i + 1 < us.length; i++) for (let j = 0; j + 1 < vs.length; j++) { const a = G[i][j], b = G[i + 1][j], d = G[i + 1][j + 1], e = G[i][j + 1]; carTri(pb, a, b, d, o.one); carTri(pb, a, d, e, o.one); }
}
// a strip laid along a line on a skin: path [[u, v], ...]; w: how wide; round: how far its edges turn away from the light, as those of a bead do
function carStrip(pb, fn, nor, path, w, c, o = {}) {
  const P = path.map(q => fn(q[0], q[1])), N = path.map(q => nor(q[0], q[1])), n = P.length, r = o.round || 0, L = o.lift === undefined ? 0.002 : o.lift, A = [], B = [];
  for (let i = 0; i < n; i++) {
    const T = V3.unit(V3.sub(P[o.loop ? (i + 1) % n : Math.min(n - 1, i + 1)], P[o.loop ? (i + n - 1) % n : Math.max(0, i - 1)])), S = V3.unit(V3.cross(N[i], T)), k = (typeof w === 'function' ? w(i / (n - 1)) : w) / 2, Q = V3.mad(P[i], N[i], L);
    A.push([V3.mad(Q, S, k), V3.unit(V3.mad(N[i], S, r)), c]); B.push([V3.mad(Q, S, -k), V3.unit(V3.mad(N[i], S, -r)), c]);
  }
  for (let i = 0; i + 1 < n + (o.loop ? 1 : 0); i++) { const j = (i + 1) % n; carTri(pb, A[i], B[i], B[j], o.one); carTri(pb, A[i], B[j], A[j], o.one); }
}
const carSpan = (a, b, n) => Array.from({ length: n + 1 }, (_, i) => a + (b - a) * i / n);

function carColumns(S, Q, extra) {   // where the hull is cut from the bottom up: close together where it turns, evenly round the wheel arches
  const out = [0], cut = [S.s.axF, S.s.axR].map(ax => [S.atZ(ax + S.ra), S.atZ(ax - S.ra), ax]); let acc = 0, o = S.plan(0);
  for (let d = 0.01; d < S.len - 0.02; d += 0.01) { const q = S.plan(d); acc += 0.01 / Q.dl + Math.acos(clamp(o[2] * q[2] + o[3] * q[3], -1, 1)) / Q.da; o = q; if (acc >= 1) { out.push(d); acc = 0; } }
  out.push(S.len); const far = (d, g) => !cut.some(a => d > a[0] - g && d < a[1] + g), all = out.filter(d => far(d, Q.dl * 0.35));
  for (const [a, b, ax] of cut) { all.push(a - 0.001, a + 0.001, b - 0.001, b + 0.001); for (let k = 1; k < Q.na; k++) all.push(S.atZ(ax + S.ra * Math.cos(Math.PI * k / Q.na))); }
  const ex = extra.filter(e => e !== undefined); for (let i = all.length - 1; i >= 0; i--) if (all[i] > 0 && all[i] < S.len && far(all[i], 0.002) && ex.some(e => Math.abs(all[i] - e) < 0.02)) all.splice(i, 1); all.push(...ex);
  return all.sort((a, b) => a - b).filter((d, i, A) => !i || d - A[i - 1] > 1e-5);
}

const CARGEO = {};
function carGeometry(type, q = 0) {
  const key = type + q; if (CARGEO[key]) return CARGEO[key];
  const s = CAR_SPEC[type], S = carShape(s), st = S.st, Q = CAR_CUT[q], full = q === 2, white = _WHITE;
  // all of it is one piece, whose corners say what they are made of (KIND, 10_core.js; the shader is in 45_carparts.js). The player's car has its glass, and its roof for a second color, on their own
  const one = new PB('body'), pane = full ? new PB('pane') : one, roofP = full ? new PB('body') : null, on = (kind, rough) => (kind === 'pane' ? pane : one).as(kind, rough);

  // ---- the body
  const fine = q > 0, dF = S.atZ(fine ? S.zg1 + 0.006 : S.zg1 - 0.30), dR = S.atZ(fine ? S.zg0 - 0.006 : S.zg0 + 0.30), bed = s.bed, dB = bed ? [S.atZ(bed[1]), S.atZ(bed[0])] : [];
  const near = fine ? [0.010, 0.026, 0.055, 0.10, 0.17, 0.27] : [], U = carColumns(S, Q, [dF, dR, ...dB].concat(near.map(e => S.atZ(S.zg1 - e)), bed ? [] : near.map(e => S.atZ(S.zg0 + e))));
  const rows = Q.T.map(t => t >= 1 ? () => 1 : d => Math.max(S.low(d), S.row(d, t))), jt = Q.T.indexOf(0.10); for (let i = 1; i <= Q.R; i++) rows.push(() => 1 + i / Q.R);
  const dark = col(0x070808), trim = col(0x121315);
  carSheet(on('matte', 0.6), S.skin, S.skinN, U, rows.slice(0, jt + 1), trim); const side = [one.i.length]; carSheet(on('body'), S.skin, S.skinN, U, rows.slice(jt), white); side.push(one.i.length);
  const inU = (a, b) => U.filter(d => d >= a - 1e-6 && d <= b + 1e-6), dn = (d, u) => { const p = S.deckAt(d, u); return S.deckN(p[0], p[2]); };
  const hoodX = k => d => { const B = S.col(d).B, z = B[2], u = clamp((z - S.zg1) / (S.zF - S.zg1), 0, 1); return clamp(1 - (lerp(st.hood[0], st.hood[1], u) + k) / Math.max(B[0], 0.01), 0, 1); };
  const across = full ? [0, d => hoodX(0.03)(d) * 0.5, hoodX(0.03), hoodX(0.005), hoodX(-0.02), hoodX(-0.045), d => lerp(hoodX(-0.045)(d), 1, 0.3), d => lerp(hoodX(-0.045)(d), 1, 0.65), 1] : q === 1 ? [0, hoodX(0.03), hoodX(-0.03), 1] : [0, 1];
  carSheet(on('body'), S.deckAt, dn, inU(0, dF), across, white);
  const ledge = m => d => clamp(m / Math.max(0.05, S.col(d).B[0]), 0, 1), shelf = fine ? d => { const B = S.col(d).B; return clamp(1 - Math.max(0, S.glassX(B[2]) - 0.022) / Math.max(0.05, B[0]), 0, 1); } : ledge(st.sill + 0.03);      // (shelf: as far as the foot of the glass, and just under it)
  if (bed) {
    carSheet(on('body'), S.deckAt, dn, inU(dF, dR), [0, shelf], white); carSheet(on('body'), S.deckAt, dn, inU(dR, dB[0]), [0, 1], white); carSheet(on('body'), S.deckAt, dn, inU(dB[0], dB[1]), [0, ledge(0.075)], white); carSheet(on('body'), S.deckAt, dn, inU(dB[1], S.len), [0, 1], white);
    const y1 = S.yT(-1.6), fl = y1 - 0.46, xw = d => S.col(d).B[0] - 0.075, inn = on('matte', 0.75), c = col(0x1a1b1d), wallIn = (d, v) => [xw(d) - 0.012 * v, lerp(S.deckAt(d, 0)[1], fl, v), S.col(d).B[2]];
    carSheet(inn, wallIn, () => [-1, 0, 0], inU(dB[0], dB[1]), full ? carSpan(0, 1, 4) : [0, 1], c); const zA = bed[1], zB = bed[0], xf = xw(dB[0]) - 0.012;
    for (const [z, f] of [[zA, -1], [zB, 1]]) carSheet(inn, (u, v) => [u, lerp(fl, S.deck(u, z), v), z], () => [0, 0, f], [0, xf * 0.5, xf], [0, 1], c); carSheet(inn, (u, v) => [u, fl, v], () => [0, 1, 0], [0, xf], [zB, zA], c);
    if (q > 0) for (let x = 0.06; x < xf; x += 0.13) inn.box(x, fl + 0.006, (zA + zB) / 2, 0.055, 0.012, zA - zB - 0.02, 0, c), inn.box(-x, fl + 0.006, (zA + zB) / 2, 0.055, 0.012, zA - zB - 0.02, 0, c);
    if (q > 0) for (const x of [-1, 1]) for (const z of [-0.98, -1.55, -2.12]) { inn.box(x * (xf - 0.02), y1 - 0.24, z, 0.04, 0.42, 0.05, 0, c); }     // (ribs of the bed; the wheels' boxes)
    for (const x of [-1, 1]) inn.box(x * (xf - 0.10), fl + 0.11, s.axR, 0.22, 0.22, 0.86, 0, c);
  } else { carSheet(on('body'), S.deckAt, dn, inU(dF, dR), [0, shelf], white); carSheet(on('body'), S.deckAt, dn, inU(dR, S.len), full ? carSpan(0, 1, 6) : q === 1 ? [0, 0.4, 1] : [0, 1], white); }
  // the wheel arches' inside, and the car's underside
  for (const ax of [s.axF, s.axR]) {
    const nA = Math.max(4, Q.na + 2), A = carSpan(-0.3, Math.PI + 0.3, nA), P = a => { const z = ax + S.ra * Math.min(1, Math.max(-1, Math.cos(a) * (Math.sin(a) < 0 ? 9 : 1))); return [z, Math.max(S.ya + S.ra * Math.sin(a), S.col(S.atZ(z)).yb + 0.004)]; }, X = a => { const [z, y] = P(a), d = S.atZ(clamp(z, ax - S.ra + 0.003, ax + S.ra - 0.003)); return S.skin(d, S.uOf(d, Math.max(y, S.col(d).yb)))[0]; };
    if (q >= 0) carSheet(on('matte', 0.95), (a, v) => { const [z, y] = P(a), x = X(a); return [v < 0.5 ? x - 0.05 * v : x - 0.34, y, z]; }, a => { const [z, y] = P(a), l = Math.hypot(z - ax, y - S.ya) || 1; return [0, -(y - S.ya) / l, -(z - ax) / l]; }, A, [0, 1], dark);
    carSheet(on('matte', 0.95), (a, v) => { const [z, y] = P(a); return [S.w - 0.34, lerp(y, Math.max(S.ya, S.col(S.atZ(ax)).yb + 0.004), v), lerp(z, ax, v)]; }, () => [1, 0, 0], A, [0, 1], dark);
  }
  carSheet(on('matte', 0.95), (d, v) => { const l = S.lip(d), p = S.skin(d, 0), x = l > 0 ? Math.min(p[0], S.w - 0.34) : p[0]; return [x * (1 - v), p[1] + 0.015 * v, p[2]]; }, () => [0, -1, 0], U, [0, 1], dark);

  // ---- the cabin
  const [pa0, pa1] = st.pa, [pc0, pc1] = st.pc, n5 = Q.C, ps = [[0, pa0], [pa0, pa1], [pa1, pc0], [pc0, pc1], [pc1, 3]].map((r, i) => carSpan(r[0], r[1], n5[i])), rim = carSpan(1, 2, Q.E), vb = p => S.vOf(p, S.cap(p).yb + 0.012), vt = 0.965;
  const glassRows = carSpan(0, 1, Q.G).map(f => p => lerp(vb(p), vt, f)), wall = (b, list, vs, o, c = white) => carSheet(b, S.wall, S.wallN, list, vs, c, o);
  const low = s.cabin[2][1] - (s.cabin[3][1] + 0.235 + (s.sit || 0)) < 0.17;        // a roof so close over the driver's eyes that its lining has to be thin, or it would hide the road
  const cabin = (b, o, c = white, thin) => {        // what is painted of it: pillars, the edge of the roof, the roof (thin: nothing below the top of the windscreen)
    wall(b, ps[1], [0].concat(glassRows), o, c); wall(b, ps[3], [0].concat(glassRows), o, c); const P = [].concat(ps[0], ps[1].slice(1), ps[2].slice(1), ps[3].slice(1), ps[4].slice(1));
    if (thin) { wall(b, ps[0], rim, o, c); wall(b, P.slice(ps[0].length - 1), [vt, ...rim], o, c); } else wall(b, P, [vt, ...rim], o, c); carSheet(b, S.roofAt, (p, v) => { const x = S.roofAt(p, v); return S.roofN(x[0], x[2]); }, P, carSpan(0, 1, Q.X), c, o);
  };
  const top = [one.i.length]; cabin(on('body')); top.push(one.i.length); const inP = [ps[0], ps[2], ps[4]];
  for (const P of inP) { wall(on('matte', 0.5), P, [0, vb], {}, dark); const b = on('pane'); if (q <= 0) b.mk = (b.mk | 255 << 16) >>> 0; wall(b, P, glassRows, { push: full ? -0.004 : -0.002 }, white); }      // (far off, panes one cannot see through)
  if (full) { cabin(on('cloth'), { flip: true, push: low ? -0.006 : -0.02 }, col(0x8c867c), low); cabin(roofP, { push: 0.0035 }); }

  const kit = { type, s, S, st, q, Q, low, full, on, U, ps, vb, vt, one, white, dark, trim }, g = Object.assign({ spec: s, S, q, Q, U, type, side, top, zF: S.zF, zR: S.zR, zc0: S.zc0, zc1: S.zc1 }, carParts(kit));      // lamps, trim, wheels (45_carparts.js)
  const hubs = (geo, from) => { const P = geo.attributes.position.array, H = new Float32Array(P.length); for (let i = from; i < P.length; i += 3) { H[i] = Math.sign(P[i]) * g.wx; H[i + 1] = S.wr; H[i + 2] = P[i + 2] > 0 ? s.axF : s.axR; } geo.setAttribute('hub', new THREE.BufferAttribute(H, 3)); return geo; };
  g.all = hubs(one.geom(), full ? 1e9 : g.hub0); if (full) { g.glass = hubs(pane.geom(), 1e9); g.roof = hubs(roofP.geom(), 1e9); }
  g.tris = (one.i.length + (full ? pane.i.length : 0)) / 3; return CARGEO[key] = g;
}
