// =====================================================================================
// Procedural car bodies shared by the player's car, traffic and parked cars.
// Each body is lofted: a side profile (top and bottom lines) is swept through rounded
// cross-sections, so panels are curved and smooth-shaded, and the cabin is a second loft
// with raked, bowed glass. Local axes: +z forward, +x right, +y up.
// Quality 0 = parked cars, 1 = traffic, 2 = the player's car.
// =====================================================================================
const CAR_SPEC = {
  sedan: {
    W: 1.82, wr: 0.335, ar: 0.42, axF: 1.42, axR: -1.33,
    top: [[-2.3, 0.87], [-2.2, 0.99], [-1.6, 1.03], [0.8, 1.0], [1.75, 0.9], [2.18, 0.79], [2.3, 0.69]],
    bot: [[-2.3, 0.37], [-2.0, 0.25], [2.05, 0.23], [2.3, 0.34]],
    cabin: [[-1.62, 1.0], [-1.0, 1.43], [0.1, 1.45], [0.85, 1.0]], pillars: [-0.32], doors: [0.84, -0.32, -1.1], bowW: 0.11, bowB: 0.07
  },
  suv: {
    W: 1.9, wr: 0.37, ar: 0.46, axF: 1.45, axR: -1.38, rp: 0.11,
    top: [[-2.33, 1.0], [-2.25, 1.1], [0.95, 1.1], [1.85, 1.02], [2.22, 0.92], [2.33, 0.82]],
    bot: [[-2.33, 0.43], [-2.05, 0.31], [2.08, 0.29], [2.33, 0.4]],
    cabin: [[-2.22, 1.1], [-2.0, 1.7], [0.2, 1.72], [0.98, 1.1]], pillars: [-0.25, -1.3], doors: [0.9, -0.25, -1.12], bowW: 0.1, bowB: 0.03
  },
  hatch: {
    W: 1.76, wr: 0.32, ar: 0.4, axF: 1.28, axR: -1.22,
    top: [[-2.03, 0.88], [-1.94, 0.98], [0.72, 0.98], [1.6, 0.88], [1.94, 0.77], [2.04, 0.68]],
    bot: [[-2.03, 0.36], [-1.78, 0.25], [1.82, 0.23], [2.04, 0.34]],
    cabin: [[-1.92, 0.98], [-1.5, 1.44], [0.02, 1.46], [0.76, 0.98]], pillars: [-0.3, -1.05], doors: [0.78, -0.3, -1.0], bowW: 0.1, bowB: 0.05
  },
  pickup: {
    W: 1.95, wr: 0.39, ar: 0.48, axF: 1.75, axR: -1.55, rp: 0.09, crown: 0.012,
    top: [[-2.65, 1.06], [-2.6, 1.12], [1.2, 1.12], [2.1, 1.06], [2.52, 0.96], [2.65, 0.85]],
    bot: [[-2.65, 0.5], [-2.35, 0.38], [2.4, 0.34], [2.65, 0.44]],
    cabin: [[-0.6, 1.12], [-0.48, 1.76], [0.55, 1.78], [1.22, 1.12]], pillars: [0.05], doors: [1.1, 0.05], bowW: 0.09, bowB: 0.02, bed: [-2.5, -0.72]
  },
  // bodies only the garage uses (the traffic keeps to the four above)
  coupe: {      // low two-door with a long fastback
    W: 1.86, wr: 0.34, ar: 0.425, axF: 1.38, axR: -1.32,
    top: [[-2.25, 0.86], [-2.14, 0.95], [-1.5, 0.99], [0.75, 0.95], [1.7, 0.86], [2.13, 0.75], [2.25, 0.66]],
    bot: [[-2.25, 0.35], [-1.95, 0.22], [2.0, 0.2], [2.25, 0.31]],
    cabin: [[-1.72, 0.97], [-0.62, 1.3], [0.08, 1.32], [0.78, 0.95]], pillars: [-0.45], doors: [0.78, -0.45], bowW: 0.12, bowB: 0.09, tumb: 0.4
  },
  wagon: {      // a sedan's nose with the roof carried to the tail
    W: 1.84, wr: 0.335, ar: 0.42, axF: 1.45, axR: -1.38,
    top: [[-2.35, 0.9], [-2.27, 1.0], [0.82, 1.0], [1.78, 0.9], [2.22, 0.79], [2.35, 0.69]],
    bot: [[-2.35, 0.37], [-2.05, 0.25], [2.1, 0.23], [2.35, 0.34]],
    cabin: [[-2.26, 1.0], [-1.86, 1.45], [0.12, 1.47], [0.88, 1.0]], pillars: [-0.3, -1.25], doors: [0.86, -0.3, -1.08], bowW: 0.11, bowB: 0.04
  },
  van: {        // tall one-box with a short nose
    W: 1.94, wr: 0.345, ar: 0.435, axF: 1.6, axR: -1.45, rp: 0.1, crown: 0.015,
    top: [[-2.4, 1.08], [-2.33, 1.16], [1.45, 1.16], [2.05, 1.06], [2.3, 0.94], [2.4, 0.84]],
    bot: [[-2.4, 0.42], [-2.1, 0.3], [2.15, 0.28], [2.4, 0.38]],
    cabin: [[-2.32, 1.16], [-2.16, 1.9], [0.75, 1.92], [1.5, 1.16]], pillars: [0.2, -1.1], doors: [1.4, 0.2, -1.1], bowW: 0.08, bowB: 0.02, tumb: 0.2
  },
  offroad: {    // short, square and high off the ground
    W: 1.9, wr: 0.42, ar: 0.55, axF: 1.32, axR: -1.3, rp: 0.06, crown: 0.01, ww: 0.29,
    top: [[-2.15, 1.1], [-2.1, 1.16], [0.7, 1.16], [0.8, 1.13], [2.0, 1.1], [2.12, 1.04], [2.15, 0.92]],
    bot: [[-2.15, 0.62], [-1.95, 0.5], [1.95, 0.5], [2.15, 0.6]],
    cabin: [[-2.08, 1.16], [-2.0, 1.86], [0.35, 1.86], [0.72, 1.16]], pillars: [-0.35, -1.25], doors: [0.66, -0.35], bowW: 0.03, bowB: 0.01, tumb: 0.12
  },
  wedge: {      // low and wide, the cabin pushed forward
    W: 1.98, wr: 0.335, ar: 0.4, axF: 1.4, axR: -1.3, rp: 0.16, crown: 0.02, sit: -0.07,
    top: [[-2.25, 0.86], [-2.16, 0.94], [-1.2, 0.97], [0.2, 0.93], [0.95, 0.89], [1.4, 0.85], [1.9, 0.72], [2.17, 0.6], [2.25, 0.53]],
    bot: [[-2.25, 0.33], [-1.98, 0.19], [2.0, 0.17], [2.25, 0.27]],
    cabin: [[-1.25, 0.97], [-0.55, 1.19], [0.15, 1.2], [1.0, 0.89]], pillars: [-0.5], doors: [0.95, -0.45], bowW: 0.14, bowB: 0.08, tumb: 0.5
  },
  mini: {       // a city car: short, upright, a wheel at each corner
    W: 1.66, wr: 0.29, ar: 0.335, axF: 1.12, axR: -1.08,
    top: [[-1.65, 0.9], [-1.58, 0.98], [0.75, 0.98], [1.3, 0.9], [1.57, 0.79], [1.65, 0.7]],
    bot: [[-1.65, 0.36], [-1.45, 0.25], [1.45, 0.23], [1.65, 0.33]],
    cabin: [[-1.57, 0.98], [-1.3, 1.5], [0.25, 1.52], [0.85, 0.98]], pillars: [-0.2], doors: [0.8, -0.2], bowW: 0.09, bowB: 0.03, tumb: 0.3
  }
};
const CAR_TYPES = ['sedan', 'suv', 'hatch', 'pickup'];
const CAR_COLORS = [0xf2f2f0, 0x1a1b1d, 0xb9bcc0, 0x6f7378, 0x2a4b7c, 0x9c1f24, 0x2f4a3a, 0xc7b99a, 0x1d2b45, 0xa35a2a];
const CAR_Q = [
  { ns: 1, nc: 0, nt: 1, na: 5, dz: 0.8, ends: [0, 0.05, 0.13], gs: 0, gc: 0, gt: 1, gr: 1, gdz: 0.9, ws: 10 },
  { ns: 2, nc: 1, nt: 2, na: 9, dz: 0.34, ends: [0, 0.025, 0.07, 0.13], gs: 1, gc: 1, gt: 2, gr: 2, gdz: 0.45, ws: 16 },
  { ns: 4, nc: 3, nt: 3, na: 18, dz: 0.13, ends: [0, 0.012, 0.035, 0.07, 0.105, 0.14], gs: 2, gc: 2, gt: 4, gr: 5, gdz: 0.16, ws: 24 }
];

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

// smooth-shaded indexed mesh: triangles carry a class tag and are emitted into batches by class
class SM {
  constructor() { this.v = []; this.t = []; }
  vert(x, y, z) { this.v.push(x, y, z); return this.v.length / 3 - 1; }
  tri(a, b, c, cls) { this.t.push(a, b, c, cls); }
  quad(a, b, c, d, cls) { this.t.push(a, b, c, cls, a, c, d, cls); }
  finish() {   // area-weighted vertex normals over every triangle, hidden ones included
    const v = this.v, n = this.n = new Float32Array(v.length), t = this.t;
    for (let i = 0; i < t.length; i += 4) {
      const a = t[i] * 3, b = t[i + 1] * 3, c = t[i + 2] * 3;
      const ux = v[b] - v[a], uy = v[b + 1] - v[a + 1], uz = v[b + 2] - v[a + 2], wx = v[c] - v[a], wy = v[c + 1] - v[a + 1], wz = v[c + 2] - v[a + 2];
      const nx = uy * wz - uz * wy, ny = uz * wx - ux * wz, nz = ux * wy - uy * wx;
      n[a] += nx; n[a + 1] += ny; n[a + 2] += nz; n[b] += nx; n[b + 1] += ny; n[b + 2] += nz; n[c] += nx; n[c + 1] += ny; n[c + 2] += nz;
    }
    for (let i = 0; i < n.length; i += 3) { const l = Math.hypot(n[i], n[i + 1], n[i + 2]) || 1; n[i] /= l; n[i + 1] /= l; n[i + 2] /= l; }
    return this;
  }
  emit(cls, pb, colr, o = {}) {
    const v = this.v, n = this.n, t = this.t, s = o.flip ? -1 : 1, push = o.push || 0;
    for (let i = 0; i < t.length; i += 4) {
      if (t[i + 3] !== cls) continue;
      const a = t[i] * 3, b = t[o.flip ? i + 2 : i + 1] * 3, c = t[o.flip ? i + 1 : i + 2] * 3;
      const ux = v[b] - v[a], uy = v[b + 1] - v[a + 1], uz = v[b + 2] - v[a + 2], wx = v[c] - v[a], wy = v[c + 1] - v[a + 1], wz = v[c + 2] - v[a + 2];
      if (Math.hypot(uy * wz - uz * wy, uz * wx - ux * wz, ux * wy - uy * wx) < 1e-9) continue;
      for (const k of [a, b, c]) { pb.p.push(v[k] + n[k] * push, v[k + 1] + n[k + 1] * push, v[k + 2] + n[k + 2] * push); pb.n.push(n[k] * s, n[k + 1] * s, n[k + 2] * s); pb.c.push(colr.r, colr.g, colr.b); }
    }
  }
}
// triangle with explicit vertex normals; the winding is fixed up to agree with them
function pbTri(pb, a, b, c, na, nb, nc, colr) {
  const ux = b[0] - a[0], uy = b[1] - a[1], uz = b[2] - a[2], vx = c[0] - a[0], vy = c[1] - a[1], vz = c[2] - a[2];
  const gx = uy * vz - uz * vy, gy = uz * vx - ux * vz, gz = ux * vy - uy * vx;
  if (gx * (na[0] + nb[0] + nc[0]) + gy * (na[1] + nb[1] + nc[1]) + gz * (na[2] + nb[2] + nc[2]) < 0) { let q = b; b = c; c = q; q = nb; nb = nc; nc = q; }
  for (const [p, n] of [[a, na], [b, nb], [c, nc]]) { pb.p.push(p[0], p[1], p[2]); pb.n.push(n[0], n[1], n[2]); pb.c.push(colr.r, colr.g, colr.b); }
}

// ----------------------------------------------------------------------------- body shape
function carShape(s) {
  const hw = s.W / 2, zR = s.top[0][0], zF = s.top[s.top.length - 1][0], yT = pchip(s.top), botF = plin(s.bot), Rp = s.rp || 0.13, cr = s.crown === undefined ? 0.03 : s.crown;
  const c = s.cabin, zg0 = c[0][0], zr0 = c[1][0], zr1 = c[2][0], zg1 = c[3][0], zc0 = zg1 - s.bowW - 0.03, zc1 = zg0 + s.bowB + 0.03;
  const arch = z => { let y = 0; for (const ax of [s.axF, s.axR]) { const d = z - ax; if (Math.abs(d) < s.ar) y = Math.max(y, 0.34 + Math.sqrt(s.ar * s.ar - d * d) * 0.98); } return y; };
  const yB = z => Math.max(botF(z), arch(z));
  const W = z => {   // half width: slight plan taper to nose and tail, rounded corners at the ends
    const u = z > 0 ? clamp((z - 0.3 * zF) / (0.7 * zF), 0, 1) : clamp((z - 0.3 * zR) / (0.7 * zR), 0, 1); let w = hw - (z > 0 ? 0.05 : 0.035) * u * u;
    const d = Math.min(z - zR, zF - z); if (d < Rp) w -= Rp - Math.sqrt(Math.max(0, Rp * Rp - (Rp - d) * (Rp - d)));
    return w;
  };
  const sec = z => { const w = W(z), yb = yB(z), yt = Math.max(yT(z), yb + 0.09), k = Math.min(1, (yt - yb) / 0.3), rb = 0.03 * k, rsy = 0.055 * k; return { w, yb, yt, rb, y0: yb + rb, ys: yt - rsy, xe: w - 0.085 }; };
  const xsOf = (w, u) => w - (u < 0.55 ? 0.022 * Math.pow((0.55 - u) / 0.55, 2) : 0.016 * Math.pow((u - 0.55) / 0.45, 2));
  const inBed = z => !!s.bed && z >= s.bed[0] - 1e-6 && z <= s.bed[1] + 1e-6;
  const iG = Q => 6 + Q.ns + Q.nc;            // index of the first point inboard of the glass line
  const ring = (z, Q) => {                    // half ring: bottom centre, up the right side, to top centre
    const { w, yb, yt, y0, ys, xe, rb } = sec(z), xs = u => xsOf(w, u), ytop = x => yt + cr * (1 - (x / xe) * (x / xe));
    const yband = clamp(botF(z) + 0.13, y0 + 0.003, ys - 0.02), ub = (yband - y0) / (ys - y0), bed = inBed(z), fl = yt - 0.42;
    const P = [[0, yb], [w - rb - 0.02, yb], [xs(0), y0], [xs(ub), yband]];
    for (let i = 1; i <= Q.ns; i++) { const u = ub + (1 - ub) * i / (Q.ns + 1); P.push([xs(u), y0 + (ys - y0) * u]); }
    P.push([xs(1), ys]);
    for (let i = 1; i <= Q.nc; i++) { const a = Math.PI / 2 * i / (Q.nc + 1); P.push([xe + (xs(1) - xe) * Math.cos(a), ys + (yt - ys) * Math.sin(a)]); }
    P.push([xe, yt]); const xg = w - 0.125; P.push([xg, bed ? yt : ytop(xg)]);
    for (let i = Q.nt; i >= 1; i--) { const x = bed && i === Q.nt ? xg - 0.012 : xg * i / (Q.nt + 1); P.push([x, bed ? fl : ytop(x)]); }
    P.push([0, bed ? fl : yt + cr]);
    return P;
  };
  const stations = Q => {
    const Z = new Set(), add = z => { if (z > zR - 1e-6 && z < zF + 1e-6) Z.add(Math.round(z * 1000) / 1000); };
    for (const d of Q.ends) { add(zR + d); add(zF - d); }
    for (const ax of [s.axF, s.axR]) for (let k = 0; k <= Q.na; k++) add(ax + s.ar * Math.cos(Math.PI * k / Q.na));
    add(zc0); add(zc1); add(zg1 + 0.05);
    if (s.bed) { add(s.bed[0] - 0.004); add(s.bed[0]); add(s.bed[1]); add(s.bed[1] + 0.004); }
    const a = [...Z].sort((p, q) => p - q), out = [a[0]];
    for (let i = 1; i < a.length; i++) { const gap = a[i] - a[i - 1], n = Math.max(1, Math.ceil(gap / Q.dz - 1e-6)); for (let k = 1; k <= n; k++) out.push(a[i - 1] + gap * k / n); }
    return out;
  };
  const segClass = (a, zm, Q) => {            // a = half-ring segment index, zm = mid z of the strip
    if (a <= 1) return 'dark'; if (a === 2) return 'trim';
    const g = iG(Q);
    if (a >= g - 1 && zm > zc0 && zm < zg1 + 0.05) return 'trim';                        // cowl under the wipers
    if (a < g) return 'paint';
    if (zm > zc1 && zm < zc0) return 'hid';                                             // under the cabin
    if (s.bed && zm > s.bed[0] - 0.004 && zm < s.bed[1] + 0.004) return 'trim';         // pickup bed liner
    return 'paint';
  };
  const sideX = (z, y) => { const q = sec(z); return xsOf(q.w, clamp((y - q.y0) / (q.ys - q.y0), 0, 1)); };
  const topY = (z, x) => { const q = sec(z); return q.yt + cr * (1 - Math.pow(Math.min(1, Math.abs(x) / q.xe), 2)); };
  return { s, hw, zR, zF, yT, yB, botF, W, sec, ring, stations, segClass, sideX, topY, iG, zg0, zr0, zr1, zg1, zc0, zc1 };
}

function carBody(S, Q) {
  const m = new SM(), Z = S.stations(Q), N = Z.length, rings = Z.map(z => S.ring(z, Q)), K = rings[0].length, M = 2 * K - 2;
  for (let i = 0; i < N; i++) for (let j = 0; j < M; j++) { const k = j < K ? j : M - j, p = rings[i][k]; m.vert(j < K ? p[0] : -p[0], p[1], Z[i]); }
  const id = (i, j) => i * M + ((j % M) + M) % M, half = j => j < K - 1 ? j : M - 1 - j;
  for (let i = 0; i < N - 1; i++) { const zm = (Z[i] + Z[i + 1]) / 2; for (let j = 0; j < M; j++) m.quad(id(i, j), id(i, j + 1), id(i + 1, j + 1), id(i + 1, j), S.segClass(half(j), zm, Q)); }
  for (let k = 0; k < K - 1; k++) {           // flat end caps, as horizontal strips so the lower band runs straight across
    const cls = k <= 1 ? 'dark' : k === 2 ? 'trim' : 'paint';
    m.tri(id(0, k), id(0, M - k), id(0, M - k - 1), cls); m.tri(id(0, k), id(0, M - k - 1), id(0, k + 1), cls);
    m.tri(id(N - 1, k), id(N - 1, M - k - 1), id(N - 1, M - k), cls); m.tri(id(N - 1, k), id(N - 1, k + 1), id(N - 1, M - k - 1), cls);
  }
  return m.finish();
}

function carCabin(S, Q) {
  const s = S.s, c = s.cabin, { zg0, zr0, zr1, zg1 } = S, tumb = s.tumb || 0.36, m = new SM();
  const yBase = z => c[0][1] + (c[3][1] - c[0][1]) * (z - zg0) / (zg1 - zg0), rows = [];
  const row = (z, yAbs) => rows.push({ z, y0: yBase(z), H: Math.max(0, yAbs - yBase(z)), b: z <= zr0 ? s.bowB : z >= zr1 ? -s.bowW : s.bowB + (-s.bowW - s.bowB) * (z - zr0) / (zr1 - zr0) });
  for (let i = 0; i <= Q.gr; i++) { const t = i / (Q.gr + 1); row(zg0 + (zr0 - zg0) * t, c[0][1] + (c[1][1] - c[0][1]) * t); }
  const zs = new Set([zr0, zr1]); for (const p of s.pillars) for (const d of [-0.05, 0.05]) if (p + d > zr0 + 0.06 && p + d < zr1 - 0.06) zs.add(Math.round((p + d) * 1000) / 1000);
  const za = [...zs].sort((p, q) => p - q), zl = [za[0]]; for (let i = 1; i < za.length; i++) { const gap = za[i] - za[i - 1], n = Math.max(1, Math.ceil(gap / Q.gdz - 1e-6)); for (let k = 1; k <= n; k++) zl.push(za[i - 1] + gap * k / n); }
  for (const z of zl) { const u = (z - zr0) / (zr1 - zr0); row(z, c[1][1] + (c[2][1] - c[1][1]) * u + 0.018 * 4 * u * (1 - u)); }
  for (let i = 1; i <= Q.gr + 1; i++) { const t = i / (Q.gr + 1); row(zr1 + (zg1 - zr1) * t, c[2][1] + (c[3][1] - c[2][1]) * t); }
  const gST = 2 + Q.gs, gE = 3 + Q.gs + Q.gc, K = gE + Q.gt + 2, M = 2 * K - 1;
  for (const r of rows) {
    const wb = S.W(r.z) - 0.085, H = r.H, rail = Math.min(0.045, H * 0.5), Hs = H - rail, xt = wb - tumb * Hs, xe = wb - tumb * H - Math.min(0.075, H * 0.6), cg = Math.min(0.035, H * 0.15);
    const P = [[wb, r.y0 - 0.06], [wb, r.y0]];
    for (let i = 1; i <= Q.gs; i++) { const f = i / (Q.gs + 1); P.push([wb - tumb * Hs * f, r.y0 + Hs * f]); }
    P.push([xt, r.y0 + Hs]);
    for (let i = 1; i <= Q.gc; i++) { const a = Math.PI / 2 * i / (Q.gc + 1); P.push([xe + (xt - xe) * Math.cos(a), r.y0 + Hs + rail * Math.sin(a)]); }
    P.push([xe, r.y0 + H]);
    for (let i = Q.gt; i >= 1; i--) { const f = i / (Q.gt + 1); P.push([xe * f, r.y0 + H + cg * (1 - f * f)]); }
    P.push([0, r.y0 + H + cg]);
    for (let j = 0; j < M; j++) { const k = j < K ? j : M - 1 - j, p = P[k], f = p[0] / wb; m.vert(j < K ? p[0] : -p[0], p[1], r.z + r.b * f * f); }
  }
  const id = (i, j) => i * M + j, half = j => j < K - 1 ? j : M - 2 - j;
  for (let i = 0; i < rows.length - 1; i++) {
    const z0 = rows[i].z, z1 = rows[i + 1].z, zm = (z0 + z1) / 2, rear = z1 <= zr0 + 1e-6, front = z0 >= zr1 - 1e-6, pil = !rear && !front && s.pillars.some(p => Math.abs(zm - p) < 0.05);
    for (let j = 0; j < M - 1; j++) {
      const a = half(j), cls = a === 0 ? 'skirt' : a < gST ? (rear || pil ? 'paint' : 'glass') : a < gE ? 'paint' : (rear || front ? 'glass' : 'paint');
      m.quad(id(i, j), id(i, j + 1), id(i + 1, j + 1), id(i + 1, j), cls);
    }
  }
  return m.finish();
}

// wheel facing outward at (x, y, z); cheap versions have no inner face and paint the spokes as wedges
function carWheel(pb, x, y, z, r, wd, seg, q) {
  const sg = Math.sign(x), xo = x + sg * wd / 2, xi = x - sg * wd / 2, r1 = r * 0.67, r2 = r * 0.2, tire = col(0x101011), light = col(0xc2c6cc), shade = col(0x33363b), hub = col(0x8d9299);
  const P = (px, rad, a) => [px, y + rad * Math.sin(a), z + rad * Math.cos(a)], unit = v => { const l = Math.hypot(v[0], v[1], v[2]); return [v[0] / l, v[1] / l, v[2] / l]; };
  for (let k = 0; k < seg; k++) {
    const a0 = k / seg * Math.PI * 2, a1 = (k + 1) / seg * Math.PI * 2, s0 = Math.sin(a0), c0 = Math.cos(a0), s1 = Math.sin(a1), c1 = Math.cos(a1);
    const e0 = unit([sg * 0.55, s0, c0]), e1 = unit([sg * 0.55, s1, c1]), f0 = unit([sg, s0 * 0.25, c0 * 0.25]), f1 = unit([sg, s1 * 0.25, c1 * 0.25]), ax = [sg, 0, 0];
    pbTri(pb, P(xo, r, a0), P(xo, r, a1), P(xi, r, a1), e0, e1, [0, s1, c1], tire); pbTri(pb, P(xo, r, a0), P(xi, r, a1), P(xi, r, a0), e0, [0, s1, c1], [0, s0, c0], tire);
    pbTri(pb, P(xo, r, a0), P(xo, r, a1), P(xo, r1, a1), e0, e1, f1, tire); pbTri(pb, P(xo, r, a0), P(xo, r1, a1), P(xo, r1, a0), e0, f1, f0, tire);
    const spoke = seg % 2 === 0 ? k % 2 === 0 : k % 3 !== 2, rc = spoke ? light : shade, xd = xo - sg * 0.045, d0 = unit([sg, -s0 * 0.3, -c0 * 0.3]), d1 = unit([sg, -s1 * 0.3, -c1 * 0.3]);
    if (q === 0) pbTri(pb, P(xo - sg * 0.006, r1, a0), P(xo - sg * 0.006, r1, a1), [xd, y, z], d0, d1, ax, rc);
    else {
      pbTri(pb, P(xo - sg * 0.006, r1, a0), P(xo - sg * 0.006, r1, a1), P(xd, r2, a1), d0, d1, d1, rc); pbTri(pb, P(xo - sg * 0.006, r1, a0), P(xd, r2, a1), P(xd, r2, a0), d0, d1, d0, rc);
      pbTri(pb, P(xd + sg * 0.012, r2, a0), P(xd + sg * 0.012, r2, a1), [xd + sg * 0.02, y, z], f0, f1, ax, hub);
    }
    pbTri(pb, P(xi, r, a0), P(xi, r, a1), [xi, y, z], [-sg, 0, 0], [-sg, 0, 0], [-sg, 0, 0], tire);
  }
}

const CARGEO = {};
function carGeometry(type, q = 0) {
  const key = type + q; if (CARGEO[key]) return CARGEO[key];
  const s = CAR_SPEC[type], Q = CAR_Q[q], S = carShape(s), white = col(0xffffff), dark = col(0x0e0f10), trim = col(0x1c1d1f);
  const paint = new PB(), detail = new PB(), glass = new PB(), inner = new PB(), wh = new PB();
  const body = carBody(S, Q), cab = carCabin(S, Q);
  body.emit('paint', paint, white); body.emit('dark', detail, dark); body.emit('trim', detail, trim);
  cab.emit('paint', paint, white); cab.emit('skirt', paint, white); cab.emit('glass', glass, white);
  if (q === 2) cab.emit('paint', inner, col(0x6f6b64), { flip: true, push: -0.022 });
  const roof = new PB(); if (q === 2) cab.emit('paint', roof, white, { push: 0.004 });      // the cabin's painted parts again, a hair proud, for a roof in a second color
  // lamps, grille, plates
  const zF = S.zF, zR = S.zR, wF = S.W(zF), wR = S.W(zR), ytF = S.yT(zF), ybF = S.yB(zF), ytR = S.yT(zR), ybR = S.yB(zR);
  const hl = { x: wF - 0.25, y: ytF - 0.105, z: zF, w: 0.34, h: 0.11 }, tl = { x: wR - 0.26, y: ytR - 0.13, z: zR, w: 0.36, h: 0.13 };
  const plateF = { y: ybF + 0.02, z: zF }, plateR = { y: Math.min(ybR + 0.13, tl.y - tl.h / 2 - 0.17), z: zR };
  // parked cars get flat faces for these parts; closer cars get proud blocks with housings
  const slab = (x, y, z, w, h, d, c, f) => { if (q > 0) { detail.box(x, y, z, w, h, d, 0, c); return; } const zz = z + f * d / 2, n = [0, 0, f]; pbTri(detail, [x - w / 2, y - h / 2, zz], [x + w / 2, y - h / 2, zz], [x + w / 2, y + h / 2, zz], n, n, n, c); pbTri(detail, [x - w / 2, y - h / 2, zz], [x + w / 2, y + h / 2, zz], [x - w / 2, y + h / 2, zz], n, n, n, c); };
  for (const sx of [-1, 1]) {
    slab(sx * hl.x, hl.y, zF - 0.018, hl.w + 0.03, hl.h + 0.03, 0.04, col(0x101112), 1); slab(sx * (hl.x - 0.04), hl.y, zF - 0.014, hl.w - 0.08, hl.h, 0.05, col(0xe6ebef), 1); slab(sx * (hl.x + hl.w / 2 - 0.035), hl.y, zF - 0.014, 0.07, hl.h, 0.05, col(0xd9861c), 1);
    slab(sx * tl.x, tl.y, zR + 0.018, tl.w + 0.03, tl.h + 0.03, 0.04, col(0x101112), -1); slab(sx * (tl.x + 0.045), tl.y, zR + 0.014, tl.w - 0.09, tl.h, 0.05, col(0x9a1414), -1); slab(sx * (tl.x - tl.w / 2 + 0.04), tl.y, zR + 0.014, 0.08, tl.h, 0.05, col(0xd8d8d2), -1);
  }
  slab(0, hl.y, zF - 0.016, 2 * (hl.x - hl.w / 2) - 0.05, hl.h - 0.025, 0.04, col(0x0d0e0f), 1);
  slab(0, plateF.y + 0.0775, zF - 0.008, 0.31, 0.155, 0.03, col(0xe9e9e4), 1); slab(0, plateR.y + 0.0775, zR + 0.008, 0.31, 0.155, 0.03, col(0xe9e9e4), -1);
  // mirrors, door shut lines, handles
  const zm = S.zg1 - s.bowW - 0.07, ym = s.cabin[3][1] + 0.085;
  for (const sx of [-1, 1]) { const x = sx * (S.W(zm) + 0.07); paint.box(x, ym, zm, 0.16, 0.1, 0.075, 0, white); detail.box(x, ym, zm - 0.04, 0.13, 0.075, 0.006, 0, col(0x2b3138)); detail.box(sx * (S.W(zm) - 0.05), ym - 0.02, zm, 0.14, 0.04, 0.05, 0, trim); }
  const sideStrip = (pb, z, c, hwid = 0.006, lift = 0.003, n = q === 2 ? 10 : q === 1 ? 5 : 3) => {
    const k = S.sec(z); for (const sx of [-1, 1]) for (let i = 0; i < n; i++) {
      const ya = k.y0 + 0.01 + (k.ys - k.y0 - 0.012) * i / n, yb = k.y0 + 0.01 + (k.ys - k.y0 - 0.012) * (i + 1) / n, xa = sx * (S.sideX(z, ya) + lift), xb = sx * (S.sideX(z, yb) + lift), nn = [sx, 0, 0];
      pbTri(pb, [xa, ya, z + hwid], [xa, ya, z - hwid], [xb, yb, z - hwid], nn, nn, nn, c); pbTri(pb, [xa, ya, z + hwid], [xb, yb, z - hwid], [xb, yb, z + hwid], nn, nn, nn, c);
    }
  };
  for (const z of s.doors) sideStrip(detail, z, col(0x0b0b0c));
  const handles = []; for (let i = 1; i < s.doors.length; i++) { const z = s.doors[i] + 0.15, k = S.sec(z), y = k.ys - 0.075; handles.push([S.sideX(z, y), y, z]); }
  if (q === 1) for (const [x, y, z] of handles) for (const sx of [-1, 1]) detail.box(sx * (x + 0.004), y, z, 0.02, 0.028, 0.15, 0, col(0x1a1b1d));
  if (q === 0) for (const [x, y, z] of handles) for (const sx of [-1, 1]) { const n = [sx, 0, 0], X = sx * (x + 0.006), c = col(0x1a1b1d); pbTri(detail, [X, y - 0.014, z - 0.075], [X, y - 0.014, z + 0.075], [X, y + 0.014, z + 0.075], n, n, n, c); pbTri(detail, [X, y - 0.014, z - 0.075], [X, y + 0.014, z + 0.075], [X, y + 0.014, z - 0.075], n, n, n, c); }
  // wheels
  const wxF = S.W(s.axF) - 0.15, wxR = S.W(s.axR) - 0.15, wheels = [[-wxF, s.axF], [wxF, s.axF], [-wxR, s.axR], [wxR, s.axR]];
  for (const [x, z] of wheels) carWheel(wh, x, s.wr, z, s.wr, (s.ww || 0.235) - 0.01, Q.ws, q);
  const low = new PB(); low.p = detail.p.concat(wh.p); low.n = detail.n.concat(wh.n); low.c = detail.c.concat(wh.c);
  // coarse stand-in used only to cast the shadows of parked cars
  const px = new PB(), cb = s.cabin; let lowTop = 9; for (let z = zR + 0.15; z <= zF - 0.15; z += 0.1) lowTop = Math.min(lowTop, S.yT(z));
  px.box(0, (0.3 + lowTop - 0.03) / 2, (zF + zR) / 2, s.W - 0.14, lowTop - 0.33, zF - zR - 0.24, 0, white);
  if (!s.bed) px.box(0, (0.5 + cb[0][1] - 0.05) / 2, (zR + 0.2 + cb[3][0]) / 2, s.W - 0.2, cb[0][1] - 0.55, cb[3][0] - zR - 0.2, 0, white);
  px.box(0, (0.6 + cb[1][1] - 0.04) / 2, (cb[0][0] * 0.3 + cb[1][0] * 0.7 + cb[2][0] * 0.7 + cb[3][0] * 0.3) / 2, s.W - 0.52, cb[1][1] - 0.64, cb[2][0] * 0.7 + cb[3][0] * 0.3 - cb[0][0] * 0.3 - cb[1][0] * 0.7, 0, white);
  return CARGEO[key] = { spec: s, S, q, paint: paint.geom(), detail: detail.geom(), glass: glass.geom(), low: low.geom(), inner: q === 2 ? inner.geom() : null, roof: q === 2 ? roof.geom() : null, proxy: px.geom(), zF, zR, zc0: S.zc0, zc1: S.zc1, wheels, hl, tl, plateF, plateR, handles, sideStrip, tris: (paint.p.length + low.p.length + glass.p.length) / 9 };
}
const carPaintMat = std({ color: 0xffffff, roughness: 0.3, metalness: 0.55, envMapIntensity: 1.25 });
const carDetailMat = std({ vertexColors: true, roughness: 0.45, metalness: 0.35 });
const carGlassMat = std({ color: 0x0c1116, roughness: 0.06, metalness: 0.9, envMapIntensity: 1.25 });
// soft dark patch under each car where it meets the road
const carAOTex = (() => { const c = mkCanvas(64, 128), g = c.getContext('2d'), im = g.createImageData(64, 128), d = im.data; for (let y = 0; y < 128; y++) for (let x = 0; x < 64; x++) { const u = Math.abs(x / 63 - 0.5) * 2, v = Math.abs(y / 127 - 0.5) * 2, dx = Math.max(0, u - 0.5), dy = Math.max(0, v - 0.72), t = clamp(1 - Math.hypot(dx / 0.5, dy / 0.28), 0, 1), i = (y * 64 + x) * 4; d[i + 3] = 255 * t * t * (3 - 2 * t); } g.putImageData(im, 0, 0); return new THREE.CanvasTexture(c); })();
const carAOMat = new THREE.MeshBasicMaterial({ map: carAOTex, color: 0x000000, transparent: true, opacity: 0.62, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -4, polygonOffsetUnits: -4 });
function carAOGeo(cg) { return new THREE.PlaneGeometry(cg.spec.W + 0.5, cg.zF - cg.zR + 0.55).rotateX(-Math.PI / 2).translate(0, 0.012, (cg.zF + cg.zR) / 2); }
const carProxyMat = new THREE.MeshBasicMaterial({ colorWrite: false, depthWrite: false });
