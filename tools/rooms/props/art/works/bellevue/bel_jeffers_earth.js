// The large ball of Oliver Jeffers' pair in the meadow, as far from its small Moon as the true ones are for their size: a painted Earth in violet blue on a steel stand. (Our own version: same place, size, colors, brush and idea. Form and picture are ours: the ball hangs with the south up in a whole ring, this ring lies in a second, smaller one like an egg in its cup, and three legs wind once round each other and open like a hand to carry it, kin to the stand of our Moon; a hand wheel at the lower end of the axis turns it. A third of it is night with small lights, and one red pin says: here. No word stands on it.)
const { ball, band, legs, frame, add, crs, nor, dot } = require('./works/bellevue/_tellurion.js');
work('bel_jeffers_earth', { at: [285.4, 164.2, 180], title: 'The Moon, the Earth and Us (the Earth)', by: 'Oliver Jeffers, 2026', place: 'The Meadow, 110th Avenue NE', round: [[-0.72, -0.72, 0.72, 0.72, 1.4]] }, s => {
  const C = [0, 2.62, 0], R = 0.95, D = Math.PI / 180, A = [Math.cos(60 * D) * Math.sin(28 * D), -Math.sin(60 * D), Math.cos(60 * D) * Math.cos(28 * D)], M = frame(A)[0], e1 = nor(crs(M, A)), Rm = 1.0, H = nor([0.05, 1, 0.04]), Rh = 0.812, C0 = add(C, H, -0.66), steel = () => s.paint('#83858a', { r: 0.46, k: 0.7, skin: 'cast' });
  s.picture({ r: 0.55 }); ball(s, C, R, A, 9, 40, 21);      // (north is A, down and toward us; the picture's middle, 90 west, turned 9 degrees, so that home lies in front)
  // the red pin at 47.6 north, 122.2 west
  const [x0, e0] = frame(A), lo = (9 + 90 - 122.2) * D, la = 47.6 * D, h = add(add(x0.map(v => v * Math.cos(la) * Math.cos(lo)), e0, Math.cos(la) * Math.sin(lo)), A, Math.sin(la)), t = nor(add(h, [-0.25, 0.75, 0])), at = k => add(add(C, h, R - 0.004), t, k);
  s.paint('#c9ccd0', { r: 0.25, k: 0.9 }); s.rod([at(0), at(0.060)], 0.0035, 4); s.paint('#d8261a', { r: 0.25 }); s.rod([at(0.052), at(0.060), at(0.076), at(0.092), at(0.099)], [0.012, 0.022, 0.028, 0.021, 0.006], 9);
  steel(); band(s, C, M, Rm, 0.070, 0.022, 48); band(s, C0, H, Rh, 0.075, 0.024, 40);
  // the pivots, and two clamps that hold the upright ring in the lying one
  for (const k of [1, -1]) { s.rod([add(C, A, k * R * 0.985), add(C, A, k * (Rm + 0.050))], [0.040, 0.030], 8); s.rod([add(C, A, k * (R + 0.006)), add(C, A, k * (R + 0.028))], 0.075, 10); }
  for (let f = 0; f < 360; f++) { const at = t => add(e1.map(v => v * Math.cos(t * D)), A, Math.sin(t * D)), g = t => dot(at(t), H) * Rm + 0.66; if (g(f) * g(f + 1) <= 0) { const P = add(C, at(f + g(f) / (g(f) - g(f + 1))), Rm), u = nor(add(add(P, C0, -1), H, -dot(add(P, C0, -1), H))); s.rod([add(C0, u, 0.722), add(C0, u, 0.850)], 0.036, 8); s.rod([add(C0, u, 0.850), add(C0, u, 0.872)], 0.052, 6); } }
  // three legs: apart on the ground, together at the height of a hip, open again under the ball
  const [e, f] = frame(H), top = 2, turn = 120, ends = [0, 1, 2].map(k => { const a = (top + 120 * k) * D, g = [Math.cos(a), 0, Math.sin(a)], q = nor(add(e.map(v => v * dot(g, e)), f, dot(g, f))); return add(add(C0, q, Rh), H, -0.036); });
  legs(s, [[0.82, 0.020, 0], [0.50, 0.33, 4], [0.215, 0.72, 20], [0.075, 1.02, 46], [0.070, 1.19, 70], [0.200, 1.40, 96], [0.480, 1.60, 113], [0.720, 1.79, 119]], ends, [0.052, 0.050, 0.047, 0.044, 0.043, 0.041, 0.037, 0.032, 0.028], 6, 3, top - turn);
  for (let k = 0; k < 3; k++) { const a = (top - turn + 120 * k) * D, x = Math.cos(a) * 0.82, z = Math.sin(a) * 0.82; s.lathe([[0.135, 0], [0.135, 0.020], [0.060, 0.032], [0, 0.034]], 12, { x, z }); for (let i = 0; i < 3; i++) s.lathe([[0.014, 0.018], [0.014, 0.037], [0, 0.038]], 5, { x: x + 0.100 * Math.cos((60 + 120 * i) * D), z: z + 0.100 * Math.sin((60 + 120 * i) * D) }); }
  s.lathe([[0.112, 1.065], [0.126, 1.072], [0.126, 1.138], [0.112, 1.145]], 12);      // the clamp that holds them together
  // the hand wheel on the lower end of the axis, its rim worn bright, with a wooden knob
  const W = add(C, A, 1.215), r = 0.170, [p, q] = frame(A, [0, 1, 0]), on = (t, k = r) => add(add(W, p, k * Math.cos(t * D)), q, k * Math.sin(t * D)); s.rod([add(C, A, Rm + 0.045), add(W, A, 0.020)], 0.022, 8); s.rod([add(W, A, -0.022), add(W, A, 0.026)], 0.042, 8);
  for (const t of [20, 140, 260]) s.rod([W, on(t)], [0.013, 0.010], 5);
  s.paint('#a9abad', { r: 0.30, k: 0.85 }); s.rod(Array.from({ length: 19 }, (_, i) => on(i * 20)), 0.0145, 6);
  s.paint('#a5652a', { r: 0.42, skin: 'wood' }); const K = on(80); s.rod([K, add(K, A, 0.030), add(K, A, 0.062), add(K, A, 0.095), add(K, A, 0.106)], [0.010, 0.019, 0.024, 0.021, 0.008], 8);
});
