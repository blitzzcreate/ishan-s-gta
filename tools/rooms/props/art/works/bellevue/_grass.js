// A blade of grass, a strap of a leaf: it rises from x, y, z, bends over toward the angle a (radians) and hangs; l: how far it reaches, h: how high it rises, w: half its width, tp: where its highest point is (0.5: its tip is back at the ground, 0.9: it stands), n: pieces, lo, hi: how dark it is at its foot, how light at its tip. Seen from both sides (one: 1 only from above).
// const blade = require('./works/bellevue/_grass.js')
const blade = (s, x, y, z, a, l, h, w, tp = 0.6, n = 3, lo = 0.12, hi = 0.85, one = 0) => {
  const c = Math.cos(a), S = Math.sin(a), at = t => [l * t ** 1.12, h * (2 * t / tp - (t / tp) ** 2)], R = [];
  for (let k = 0; k <= n; k++) { const t = k / n, [d, u] = at(t), p = at(Math.min(1, t + 0.05)), q = at(Math.max(0, t - 0.05)), e = p[0] - q[0], f = p[1] - q[1], L = Math.hypot(e, f) || 1; R.push({ p: [x + c * d, y + u, z + S * d], n: [-c * f / L, e / L, -S * f / L], w: w * (k === n ? 0 : 1 - 0.45 * t * t), t }); }
  for (const m of one ? [1] : [1, -1]) { const G = R.map(q => { s.tone = lo + (hi - lo) * Math.min(1, q.t * 1.5); const v = q.n.map(k => k * m), put = e => s.v([q.p[0] - S * q.w * e, q.p[1], q.p[2] + c * q.w * e], v, e, q.t); return q.w ? [put(-1), put(1)] : [put(0)]; });
    for (let k = 0; k < n; k++) { const [i, j] = G[k], [o, u] = G[k + 1]; if (u === undefined) m > 0 ? s.I.push(i, j, o) : s.I.push(j, i, o); else m > 0 ? s.quad(i, j, u, o) : s.quad(j, i, o, u); } }
  s.tone = 0.5; return s;
};
if (typeof module !== 'undefined') module.exports = blade;
