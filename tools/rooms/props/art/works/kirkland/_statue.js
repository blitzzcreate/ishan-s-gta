// What the statues of Kirkland share. In a work: const K = require(ART + '/works/kirkland/_statue.js')(s, { noise, body, line })
const statue = (s, { noise, body, line, mulberry }) => {
  const clamp = v => Math.max(0, Math.min(1, v));
  // the skin of a body, lighter where hands and weather rub it (up: more or less of it at a place), in patches that run into each other
  const skin = (b, cell, { up = () => 0, much = 0.5, f = 3.2, seed = 0, open } = {}) => { const n0 = s.M.length; s.flesh(b, cell, { open }); shade(n0, { up, much, f, seed }); };
  const shade = (n0, { up = () => 0, much = 0.5, f = 3.2, seed = 0 } = {}) => { for (let i = n0; i < s.M.length; i++) { const p = [s.P[i * 3], s.P[i * 3 + 1], s.P[i * 3 + 2]]; s.B[i] = clamp(0.5 + much * (0.7 * noise(p[0] * f + 9 + seed, p[1] * f, p[2] * f) + 0.5 * noise(p[0] * f * 2.7, p[1] * f * 2.7 + 3 + seed, p[2] * f * 2.7)) + up(p)); } };
  // limbs: close by they melt into the body, farther off they are plain rods (coarse skin would lose them)
  const limbs = (b, L, k) => { if (s.l === 0) for (const [p, r] of L) b.chain(p, r, k); return () => { if (s.l) { const n = s.l > 1 ? 3 : 5; plain(() => { for (const [p, r] of L) s.rod(p, r.map(v => v * 1.04), n); }); } }; };
  // a smooth rod whose thickness is told by a function of the way along it
  const vine = (P, r, n = 8, steps = 4) => { const T = line(P, [steps, Math.max(1, steps >> 1), 1][s.l]); const k = [n, Math.max(4, n - 3), 3][s.l]; plain(() => s.rod(T, T.map((_, i) => Math.max(0.003, r(i / (T.length - 1)))), k)); };
  // the point p laid on the skin of a body (out: so far above it), and a thin line drawn on it: a mouth, a lid, a seam
  const onto = (b, p, out = 0) => { for (let k = 0; k < 6; k++) { const e = 0.004, g = [0, 1, 2].map(a => { const q = p.slice(), r = p.slice(); q[a] += e; r[a] -= e; return b.dist(q) - b.dist(r); }), l = Math.hypot(...g) || 1, d = b.dist(p) - out; p = p.map((v, a) => v - g[a] / l * d); } return p; };
  const draw = (b, P, r, { out = 0, n = 4, steps = 5 } = {}) => { const L = line(P, steps).map(p => onto(b, p, out)); s.rod(L, Array.isArray(r) ? r : L.map((_, i) => r * (i && i < L.length - 1 ? 1 : 0.4)), n); };
  // a small round thing: an eye, a button, a berry
  const bead = (p, r, n = 8) => s.at(p[0], p[1], p[2], 0, s => { const k = Math.max(3, n >> 1); s.lathe(Array.from({ length: k + 1 }, (_, i) => { const a = -Math.PI / 2 + Math.PI * i / k; return [Math.max(0, Math.cos(a) * r), Math.sin(a) * r]; }), n); });
  // what f builds is not made coarser by the bench: for the plain shapes seen from far off, which say themselves how plain they are
  const plain = f => { const l = s.l; s.l = 0; f(); s.l = l; };
  // strokes of a tool or a finger left on the skin of a body: n of them, begun somewhere between the corners lo and hi, running along dir(p), r thick, but only rise of it stands out of the skin
  const strokes = (b, n, { seed = 1, lo, hi, dir, len = [0.08, 0.22], r = [0.011, 0.018], rise = 0.005, bend = 0.25, n: sides = 3 }) => { if (s.l) return; const R = mulberry(seed * 977), q = (a, c) => a + (c - a) * R(); for (let i = 0; i < n; i++) { const p = onto(b, [0, 1, 2].map(k => q(lo[k], hi[k]))), d = dir(p), l = Math.hypot(...d), L = q(...len) / 2, w = [q(-1, 1), q(-1, 1), q(-1, 1)].map(v => v * L * bend); const P = [p.map((v, k) => v - d[k] / l * L + w[k]), p, p.map((v, k) => v + d[k] / l * L + w[k])]; (k => draw(b, P, k, { out: rise - k, n: sides, steps: 1 }))(q(...r)); } };
  return { strokes, plain, skin, shade, limbs, vine, clamp, onto, draw, bead };
};
if (typeof module !== "undefined") module.exports = statue;
