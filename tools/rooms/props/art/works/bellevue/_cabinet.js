// Cabinets of the traffic signals, wrapped in printed film (no work of its own): the large one (1.15 x 0.68 x 1.65 m: hood, door, small police door, slits, handle, socket box, lifting eyes) and the small one beside it (0.65 x 0.55 x 1.35 m), and their concrete block.
// Their pictures come from _brushes.py, which lays the four sides and the lid of a cabinet on one sheet in the same way as sheet() does here. const { large, small, block } = require('./works/bellevue/_cabinet.js')
const F = 0.50, G = 0.012, Q = 0.6;      // sides and back, the gap between them, the lid: how much smaller they lie on the sheet than the front
const sheet = (w, d, h) => { const W = w + G + 2 * (d * F + G) + w * F, a = w + G, b = a + d * F + G, c = b + d * F + G; return { front: (x, y) => [x / W, y / h], left: (x, y) => [(a + x * F) / W, y * F / h], right: (x, y) => [(b + x * F) / W, y * F / h], back: (x, y) => [(c + x * F) / W, y * F / h], top: (x, y) => [(a + x * Q) / W, (h * F + G + y * Q) / h] }; };
// a level piece of a side: map: which side of the sheet, x0..x1, y0..y1 in its own meters (x from its left edge as one stands before it), at(x, y): where that is in the room
const piece = (s, map, x0, y0, x1, y1, at) => { const a = map(x0, y0), b = map(x1, y1); s.face(at(x0, y0), at(x1, y0), at(x1, y1), at(x0, y1), a[0], a[1], b[0], b[1]); };
// four corners with a spot of the sheet for each
const four = (s, P, U) => { const [a, b, , d] = P, x = [b[0] - a[0], b[1] - a[1], b[2] - a[2]], y = [d[0] - a[0], d[1] - a[1], d[2] - a[2]], n = [x[1] * y[2] - x[2] * y[1], x[2] * y[0] - x[0] * y[2], x[0] * y[1] - x[1] * y[0]], l = Math.hypot(...n) || 1, m = n.map(v => v / l); s.quad(...P.map((q, i) => s.v(q, m, U[i][0], U[i][1]))); };
// a plate that stands out by t before a side, with its edges broken by e
const plate = (s, map, x0, y0, x1, y1, at, t, e) => {
  piece(s, map, x0 + e, y0 + e, x1 - e, y1 - e, (x, y) => at(x, y, t)); const E = [[x0, y0, x1, y0], [x1, y0, x1, y1], [x1, y1, x0, y1], [x0, y1, x0, y0]], inn = (x, y) => [x === x0 ? x + e : x - e, y === y0 ? y + e : y - e];
  for (const [a, b, c, d] of E) { const p = inn(a, b), q = inn(c, d), m = map(p[0], p[1]), n = map(q[0], q[1]); four(s, [at(a, b, 0), at(c, d, 0), at(q[0], q[1], t), at(p[0], p[1], t)], [m, n, n, m]); }
};
const quiet = (s, c, r, k) => s.paint(c, k ? { r, k } : { r });
// the steel tab with an eye by which a crane lifts the cabinet: on its side, reaching over the lid
const eye = (s, x, y, z, side, c) => { quiet(s, c, 0.4); const N = 6, w = 0.036, y0 = y - 0.17, y1 = y + 0.085, out = [[-w, y0], [w, y0], [w, y1 - 0.03], [w * 0.5, y1], [-w * 0.5, y1], [-w, y1 - 0.03]], hole = Array.from({ length: N }, (_, i) => { const a = (-120 + i * 60) * Math.PI / 180; return [Math.cos(a) * 0.017, y + 0.045 + Math.sin(a) * 0.022]; }); for (const f of [1, -1]) { const n = [side * f, 0, 0], X = x + side * (0.004 + 0.004 * f), v = p => s.v([X, p[1], z + p[0]], n, 0, 0), a = out.map(v), b = hole.map(v); for (let i = 0; i < N; i++) { const j = (i + 1) % N, q = [a[i], a[j], b[j], b[i]]; side * f < 0 ? s.quad(...q) : s.quad(q[3], q[2], q[1], q[0]); } }
  for (let i = 1; i < 5; i++) { const p = out[i], q = out[i + 1] || out[0], g = [[x, p[1], z + p[0]], [x, q[1], z + q[0]], [x + side * 0.008, q[1], z + q[0]], [x + side * 0.008, p[1], z + p[0]]]; side > 0 ? s.face(g[1], g[0], g[3], g[2]) : s.face(g[0], g[1], g[2], g[3]); } };
const handle = (s, x, y, z, long) => { s.on('steel_satin'); s.box(x - 0.012, y - 0.065, z, x + 0.012, y + 0.065, z + 0.007, 0, 1, '-z'); s.rod([[x, y + 0.035, z + 0.004], [x, y + 0.035, z + 0.040], [x + 0.004, y - 0.03, z + 0.052], [x + 0.006, y - long, z + 0.052]], [0.010, 0.010, 0.009, 0.008], 4); };
const socket = (s, x, y, z) => { quiet(s, '#6f7574', 0.6); s.box(x - 0.045, y - 0.058, z, x + 0.045, y + 0.070, z + 0.020, 0, 1, '-z'); if (!s.l) { quiet(s, '#8b9190', 0.5); s.box(x - 0.038, y - 0.066, z + 0.020, x + 0.038, y + 0.048, z + 0.036, 0, 1, '-z'); } };

// the body of a cabinet, its middle at x, its foot at y, its front to +z. part: its picture; lid: how high the hood is, over: how far it stands out
const body = (s, part, x, y, z, [w, d, h], lid, over) => {
  const S = sheet(w, d, h), L = x - w / 2, R = x + w / 2, f = z + d / 2, b = z - d / 2, hl = h - lid, at = { front: (e = 0) => (u, v, t = 0) => [L + u, y + v, f + e + t], left: (e = 0) => (u, v, t = 0) => [L - e - t, y + v, b + u], right: (e = 0) => (u, v, t = 0) => [R + e + t, y + v, f - u], back: (e = 0) => (u, v, t = 0) => [R - u, y + v, b - e - t] }; s.picture({ part, r: 0.36 });
  const long = { front: w, back: w, left: d, right: d }; if (s.l > 1) { for (const k in at) piece(s, S[k], 0, 0, long[k], h, at[k]()); piece(s, S.top, 0, 0, w, d, (u, v) => [L + u, y + h, f - v]); return { S, at, L, R, f, b }; }
  for (const k in at) piece(s, S[k], 0, 0, long[k], hl + 0.01, at[k]());
  const o = over, lean = 0.010, k = [[L - o, f + o], [R + o, f + o], [R + o, b - o], [L - o, b - o]], t = [[L - o + lean, f + o - lean], [R + o - lean, f + o - lean], [R + o - lean, b - o + lean], [L - o + lean, b - o + lean]], P = (q, v) => [q[0], y + v, q[1]];
  [['front', 0, 1], ['right', 1, 2], ['back', 2, 3], ['left', 3, 0]].forEach(([n, i, j]) => { const a = S[n](0, hl), c = S[n](long[n], h); s.face(P(k[i], hl), P(k[j], hl), P(t[j], h), P(t[i], h), a[0], a[1], c[0], c[1]); });
  { const a = S.top(0, 0), c = S.top(w, d); s.face(P(t[0], h), P(t[1], h), P(t[2], h), P(t[3], h), a[0], a[1], c[0], c[1]); }
  if (!s.l) { quiet(s, '#23262a', 0.8); const q = [[L, f], [R, f], [R, b], [L, b]]; for (let i = 0; i < 4; i++) { const j = (i + 1) % 4; if (i !== 2) s.face(P(q[i], hl), P(q[j], hl), P(k[j], hl), P(k[i], hl)); } s.picture({ part, r: 0.36 }); }
  return { S, at, L, R, f, b };
};
const BIG = [1.15, 0.68, 1.65], LITTLE = [0.65, 0.55, 1.35];
// the large one. o: { eyes: ['#...', '#...'] the colors of its lifting eyes at the left and at the right (left out: none), eyeAt: [z, z]; turned: its doors look to the back }
const large = (s, part, x, y, z = 0, o = {}) => {
  const { S, at, L, R, f, b } = body(s, part, x, y, z, BIG, 0.15, 0.030); if (s.l > 1) return; const n = o.turned ? 'back' : 'front', side = (s, g) => o.turned ? s.at(x, 0, z, 180, g) : s.at(x, 0, z, 0, g);
  if (!s.l) { plate(s, S[n], 0.008, 0.21, 1.142, 1.475, at[n](), 0.020, 0.006); plate(s, S[n], 0.385, 1.115, 0.785, 1.325, at[n](0.020), 0.009, 0.004); }
  side(s, s => { if (!s.l) handle(s, -0.485, y + 0.82, 0.36, 0.20); socket(s, 0.39, y + 0.555, s.l ? 0.34 : 0.36); });
  if (!s.l && o.eyes) { const q = o.eyeAt || [0.10, -0.16]; o.eyes[0] && eye(s, L - 0.032, y + 1.65, z + q[0], -1, o.eyes[0]); o.eyes[1] && eye(s, R + 0.032, y + 1.65, z + q[1], 1, o.eyes[1]); }
};
// the small one. o: { vent: 'left' | 'right' | 0: on which side its slits are; handle: 0: none }
const small = (s, part, x, y, z = 0, o = {}) => {
  const { S, at, L, R, f } = body(s, part, x, y, z, LITTLE, 0.040, 0.028); if (s.l) return; plate(s, S.front, 0.030, 0.075, 0.642, 1.235, at.front(), 0.018, 0.006); o.handle !== 0 && handle(s, L + 0.545, y + 0.80, f + 0.018, 0.19); if (o.vent === 0) return; const v = o.vent || 'left', u = v === 'left' ? 0.375 : 0.055; s.picture({ part, r: 0.36 }); plate(s, S[v], u, 0.99, u + 0.12, 1.21, at[v](), 0.012, 0.004);
};
// the concrete block, its sides slanting: w wide and d deep at its foot, h high, over: how much smaller at its top on each side. Close by its long sides are a little uneven in tone from the upper edge down: where the rain runs off
const block = (s, w, d, h, over = 0.12, x = 0, z = 0) => {
  const a = w / 2, k = d / 2, e = s.l ? 0 : 0.014, A = [[-a, k], [a, k], [a, -k], [-a, -k]], B = A.map(([p, q]) => [p - Math.sign(p) * over, q - Math.sign(q) * over]), C = B.map(([p, q]) => [p - Math.sign(p) * e, q - Math.sign(q) * e]), P = (q, y) => [x + q[0], y, z + q[1]], mid = (p, q, t) => [p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t], old = s.tone;
  s.paint('#827f78', { r: 0.95, skin: 'concrete', c2: '#6c6962', much: 0.18, m: 0.8 }); const four_ = (P4, u0, u1, v0, v1, T) => { const n = V3(P4), I = P4.map((q, i) => { s.tone = T[i]; return s.v(q, n, [u0, u1, u1, u0][i], [v0, v0, v1, v1][i]); }); s.quad(...I); };
  for (let i = 0; i < 4; i++) { const j = (i + 1) % 4, l = i % 2 ? d : w, n = s.l || i % 2 ? 1 : Math.max(2, Math.round(w / 0.7)), T = Array.from({ length: n + 1 }, (_, m) => s.l ? 0.5 : [0.48, 0.38, 0.46, 0.34, 0.42, 0.40, 0.50, 0.36][(m * 3 + i) % 8]); for (let m = 0; m < n; m++) { const p = m / n, q = (m + 1) / n; four_([P(mid(A[i], A[j], p), 0), P(mid(A[i], A[j], q), 0), P(mid(B[i], B[j], q), h - e), P(mid(B[i], B[j], p), h - e)], l * p, l * q, 0, h, [0.44, 0.44, T[m + 1], T[m]]); } if (e) four_([P(B[i], h - e), P(B[j], h - e), P(C[j], h), P(C[i], h)], 0, l, h, h + 0.02, [0.55, 0.55, 0.62, 0.62]); }
  four_([P(C[0], h), P(C[1], h), P(C[2], h), P(C[3], h)], 0, w, 0, d, [0.5, 0.5, 0.5, 0.5]); s.tone = old;
};
const V3 = P => { const x = [0, 1, 2].map(i => P[1][i] - P[0][i]), y = [0, 1, 2].map(i => P[3][i] - P[0][i]), n = [x[1] * y[2] - x[2] * y[1], x[2] * y[0] - x[0] * y[2], x[0] * y[1] - x[1] * y[0]], l = Math.hypot(...n) || 1; return n.map(v => v / l); };
module.exports = { sheet, large, small, block, eye, handle, socket, plate, piece, BIG, LITTLE };
