// The slanted corner of the house where Qdoba is, which looks straight at whoever drives in to Redmond from the rail bridge: a window as wide as the wall, six panes with one great print of a table full of food, a flat steel canopy on three rods, two flat lamps under it, the cornice that runs round. It is a house, nobody's art, measured from a
// photograph of the street. (What is printed on the window is our own painting, and so is the ring with the chili: see re_qdoba_corner.py. It goes on to the right in re_qdoba_wall.)
// Its own measure: x from the left end of the slant to the corner at 4.68, z out of the wall, y up.
const K = require('./works/redmond/_kit.js'), H = require('./works/redmond/_qdoba.js');
const LEN = 4.68, COS = 0.41453, SIN = 0.91004, X = [0.525, 2.462, 4.30], Y = [0.22, 0.892, 2.403, 3.48], put = (x, z) => { const a = x - H.WEST[0], b = z - H.WEST[1]; return [a * COS + b * SIN, -a * SIN + b * COS]; };
work('re_qdoba_corner', { at: [-309.586, 125.463, 229.07], own: 1, title: 'Qdoba on Redmond Way', by: 'the corner of a house', place: 'Redmond Way', plate: 0, car: [], round: [[0, -0.3, LEN, 0, 6]],
  lamps: [[1.573, 3.35, 0.55, '#ffe0b0', 0.42, 4.5], [3.453, 3.35, 0.55, '#ffe0b0', 0.42, 4.5], [2.4, 1.7, 1.3, '#f0b088', 0.30, 4.5]] }, s => {
  const l = s.l; H.wall(s, 0, LEN, H.TOP, 0, [X[0], Y[0], X[2], Y[3]]);
  // the short piece round the left corner, back to the wall of our map
  const T = put(...H.TURN), I = put(...H.IN); H.face(s, T, [0, 0], H.TOP); H.face(s, I, T, H.TOP);
  H.cornice(s, H.PATH, 0, 3, { put, ends: [1, 0] });
  // the print behind the six panes, lit from behind at night; over it the glass, which only gleams
  const z = -0.10, [x0, , x1] = X, y0 = Y[0], y1 = Y[3]; s.picture({ part: 'win', r: 0.22, glow: 0.6 }); for (let i = 0; i < 2; i++) for (let j = 0; j < 3; j++) { const u = x => (x - x0) / (x1 - x0), v = y => (y - y0) / (y1 - y0); s.face([X[i], Y[j], z], [X[i + 1], Y[j], z], [X[i + 1], Y[j + 1], z], [X[i], Y[j + 1], z], u(X[i]), v(Y[j]), u(X[i + 1]), v(Y[j + 1])); }
  H.frame(s, X, Y, { back: z, outer: 0.08, bar: 0.10, foot: 0.115 });
  H.canopy(s, 0, LEN, [0.155, 2.38, 4.58], { skew: [-0.40, 0.69], ends: [0, 1] }); s.at(T[0], 0, T[1], Math.atan2(T[1], -T[0]) / RAD, s => H.canopy(s, 0, 0.90, [], { skew: [0, 0.40], ends: [1, 0] }));      // (cut slanted at the corners; round the left one it goes on a little)
  // the low bright grass round the lantern, in the strip before Qdoba's wall: short blades that bow over, each way
  if (l < 2) { const Q = K.mulberry(41), n = l ? 130 : 620; for (let i = 0; i < n; i++) { const a = i * 2.39996, q = Math.sqrt((i + 0.5) / n), [x, z] = put(1.05 + Math.cos(a) * q * 2.80 + 0.05 * Q(), 5.38 + Math.sin(a) * q * 0.84), e = 6.283 * Q(), d = [Math.sin(e), Math.cos(e)], h = 0.24 + 0.18 * Q(), r = 0.10 + 0.16 * Q(), g = (l ? 0.022 : 0.0075) * (0.8 + 0.5 * Q()), p = (k, y, w) => [1, -1].map(m => [x + d[0] * r * k + d[1] * g * w * m, y, z + d[1] * r * k - d[0] * g * w * m]), up = [d[0] * 0.4, 0.9, d[1] * 0.4], v = p => s.v(p, up, 0, p[1]), A = p(0, 0.02, 1), B = p(0.55, h, 0.9), E = p(1.25, h * 0.62, 0);
    s.paint(['#d3e552', '#c2d843', '#e2ee6e', '#aecb3a'][i % 4], { r: 0.75 }); s.tone = 0.40 + 0.35 * Q(); const c = [v(A[0]), v(A[1]), v(B[1]), v(B[0])]; s.quad(...c); s.quad(c[3], c[2], c[1], c[0]); s.I.push(c[3], c[2], v(E[0])); } s.tone = 0.5; }
  // two flat lamps under it
  if (l < 2) for (const x of [1.573, 3.453]) { s.paint('#4a4843', { r: 0.5, k: 0.4 }); s.box(x - 0.19, 3.655, -0.002, x + 0.19, 3.775, 0.13, l ? 0 : 0.012, 0, '-z'); s.paint('#e6e0cf', { r: 0.3, glow: 3.2, night: 1 }); s.box(x - 0.165, 3.630, 0.012, x + 0.165, 3.662, 0.118, 0, 0, '+y-z'); }
});
