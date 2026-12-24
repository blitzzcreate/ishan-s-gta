// =====================================================================================
// What is set out on the sidewalk before a place, as it is in life (37_likeness.js: front.walk): tables and chairs, umbrellas, railings, pots with plants, flowers, hedges, benches, folding boards, heaters, flags. All of it is for show:
// a car goes through it. Who walks goes round it (solid), and people sit down at the tables (marks). It is built into the batches the town is drawn with; what is green goes among the bushes (SIDEWALK.green, planted in 50_props.js).
// Nothing is put where it is in somebody's way: not before a door, not on a road, not on the line people walk along, not on a tree, a lamp or a bench that stands there already.
//   SIDEWALK.marks(place) -> in the space of that place (87_inside.js: x to the right as seen from the street, y into the house and so below 0 out here, z up from its floor; headings: 0 into the house, 90 right, 180 to the street):
//       { kind: 'table', id, x, y, z: its top, r }, { kind: 'seat', x, y, z, h, table, sort, at: where one stands before sitting down }, { kind: 'idle', role: 'stand', x, y, h }, { kind: 'way', pts: from the door to the tables };
//       .solid: [{ box: [x0, y0, x1, y1, z1], x, y, h, z }]. null where nothing is set out
// =====================================================================================
const SIDEWALK = (() => {
  let Y = CURB; const green = [], hue = h => col(PLACES.hex(h)), black = col(0x1b1c1e), steel = col(0xa9adb0), soil = col(0x241c16), teak = col(0x9a7448), rope = col(0xd9d2bf), white = col(0xf0efe9), WAY = 0.4, LANE = 1.25;      // (Y: how high the ground is where something is being put. WAY: how far everything stays from the line people walk along; LANE: how wide a way is left to them)
  // a spot, turned: A(to its right, up, ahead) -> a point of the town
  const spot = (x, z, a) => { const s = Math.sin(a), c = Math.cos(a), A = (u, y, v) => [x + c * u + s * v, Y + y, z - s * u + c * v]; A.ry = a; A.x = x; A.z = z; return A; };
  const box = (B, A, u, y, v, w, h, d, c, rx) => { const q = A(u, y, v); B.box(q[0], q[1], q[2], w, h, d, A.ry, c, rx || 0); }, rbox = (B, A, u, y, v, w, h, d, c, e) => { const q = A(u, y, v); B.rbox(q[0], q[1], q[2], w, h, d, A.ry, c, e); };
  const like = c => { const m = Math.max(c.r, c.g, c.b), n = Math.min(c.r, c.g, c.b); return c.r >= c.g && c.g > c.b && (m - n) / (m + 0.001) > 0.35 && m < 0.75 ? 'wood' : m > 0.6 && m - n < 0.12 ? 'gloss' : 'pmetal'; };      // (what a thing of that color is most likely made of)
  // whole pots with what grows in them, and hedges, with photographed leaves, where 43_flora.js has them: set down at A, looking ahead (false: there is none of that name)
  const ready = (name, A, y = 0, long = 1) => { const k = FLORA.by[name]; if (!k) return false; green.push({ x: A.x, z: A.z, k, c: FLORA.tintOf ? FLORA.tintOf(k, col(FLORA.GREEN[3][Math.floor(hashStr(A.x.toFixed(1) + A.z.toFixed(1)) * FLORA.GREEN[3].length)])) : white, m: mtx(A.x, Y + y, A.z, A.ry, long, 1, 1) }); return true; };
  const plant = (name, x, y, z, wide, high, c, turn = 0) => green.push({ x, z, k: FLORA.by[name], c: col(c), m: mtx(x, Y + y, z, turn, wide, high, wide) });

  // ----------------------------------------------------------------------------- chairs. Each stands at A and looks ahead; its seat is 0.45 high
  const legs = (A, c, r, a, b, y, back = 0.03) => { for (const u of [-1, 1]) for (const v of [-1, 1]) PAINT.pipe([A(u * a, 0, v * a - (v < 0 ? back : 0)), A(u * b, y, v * b)], r, c, 4); };
  const CHAIR = {
    metal(A, c) {      // pressed sheet steel, as on every other terrace
      PAINT.as('pmetal', 0.32); rbox(PAINT, A, 0, 0.447, 0, 0.37, 0.024, 0.37, c, 0.011); legs(A, c, 0.0145, 0.205, 0.155, 0.44); FINE.as('pmetal', 0.32); for (const v of [-0.17, 0.17]) FINE.pipe([A(-0.178, 0.2, v), A(0.178, 0.2, v)], 0.008, c, 4);
      PAINT.pipe([A(-0.17, 0.44, -0.16), A(-0.176, 0.66, -0.2), A(-0.156, 0.8, -0.226), A(-0.09, 0.848, -0.234), A(0.09, 0.848, -0.234), A(0.156, 0.8, -0.226), A(0.176, 0.66, -0.2), A(0.17, 0.44, -0.16)], 0.0125, c, 5); PAINT.quad(A(-0.06, 0.455, -0.166), A(0.06, 0.455, -0.166), A(0.068, 0.845, -0.234), A(-0.068, 0.845, -0.234), c);
    },
    slat(A, c) {      // a folding chair of thin boards
      const k = like(c); PAINT.as(k); for (let i = 0; i < 5; i++) box(PAINT, A, 0, 0.445, 0.16 - i * 0.082, 0.41, 0.016, 0.062, c); for (const y of [0.64, 0.73, 0.82]) box(PAINT, A, 0, y, -0.2 - (y - 0.6) * 0.2, 0.4, 0.062, 0.014, c, -0.2); PAINT.as('pmetal');
      const m = k === 'wood' ? c : black; for (const u of [-0.195, 0.195]) { PAINT.pipe([A(u, 0, 0.2), A(u, 0.45, -0.13), A(u, 0.87, -0.265)], 0.0125, m, 4); PAINT.pipe([A(u * 0.92, 0, -0.22), A(u * 0.92, 0.44, 0.17)], 0.0125, m, 4); }
    },
    wicker(A, c) {      // a woven tub on four short legs
      PAINT.as('cloth', 0.8); const P = (a, r, y) => A(Math.sin(a) * r, y, -Math.cos(a) * r * 0.96 + 0.02), row = (y, r, k) => Array.from({ length: 13 }, (_, i) => { const a = (i / 12 - 0.5) * 4.3; return P(a, r, y + k * (0.5 + 0.5 * Math.cos(a * 0.72))); }); PAINT.sheet([row(0.2, 0.24, 0), row(0.44, 0.275, 0), row(0.62, 0.3, 0.12), row(0.655, 0.312, 0.16)], c, A(0, 0.45, 0.02)); PAINT.sheet([row(0.655, 0.312, 0.16), row(0.64, 0.285, 0.15), row(0.45, 0.25, 0)], c, A(0, 1.6, 0));
      PAINT.turn(A.x, Y + 0.4, A.z, [[0.245, 0], [0.262, 0.03], [0.24, 0.062], [0, 0.07]], c, 14); PAINT.as('pmetal'); legs(A, black, 0.012, 0.19, 0.18, 0.4, 0);
    },
    bistro(A, c, c2) {      // bent cane, seat and back woven in two colors
      PAINT.as('cloth', 0.7).turn(A.x, Y + 0.435, A.z, [[0.19, 0], [0.205, 0.012], [0.2, 0.03], [0, 0.026]], c, 16); const cane = col(0x9a6a3c); PAINT.as('wood', 0.5); for (const u of [-1, 1]) PAINT.pipe([A(u * 0.17, 0, 0.18), A(u * 0.155, 0.44, 0.14)], 0.013, cane, 5);
      PAINT.pipe([A(-0.2, 0, -0.22), A(-0.175, 0.45, -0.16), A(-0.19, 0.7, -0.22), A(-0.13, 0.87, -0.255), A(0, 0.91, -0.262), A(0.13, 0.87, -0.255), A(0.19, 0.7, -0.22), A(0.175, 0.45, -0.16), A(0.2, 0, -0.22)], 0.013, cane, 5); PAINT.as('cloth', 0.7);
      for (let i = 0; i < 4; i++) for (let j = 0; j < 5; j++) { const q = (a, b) => { const y = 0.56 + a * 0.075, w = a > 3.2 ? 0.115 : 0.165; return A((b / 5 - 0.5) * 2 * w, y, -0.196 - (y - 0.56) * 0.2); }; PAINT.quad(q(i, j), q(i, j + 1), q(i + 1, j + 1), q(i + 1, j), (i + j) & 1 ? c : c2 || white); }
    },
    wire(A, c) {      // bent wire with arms
      FINE.as('pmetal', 0.3).turn(A.x, Y + 0.44, A.z, [[0.2, 0], [0.21, 0.008], [0.2, 0.016], [0, 0.012]], c, 16); legs(A, c, 0.009, 0.2, 0.165, 0.44, 0); const P = (a, y, r) => A(Math.sin(a) * r, y, -Math.cos(a) * r);
      PAINT.as('pmetal', 0.3); PAINT.pipe(Array.from({ length: 11 }, (_, i) => { const a = (i / 10 - 0.5) * 4.2; return P(a, 0.66 + 0.16 * Math.cos(a * 0.74), 0.265); }), 0.009, c, 4); for (let i = 0; i < 9; i++) { const a = (i / 8 - 0.5) * 3.9; FINE.pipe([P(a, 0.45, 0.2), P(a, 0.66 + 0.16 * Math.cos(a * 0.74), 0.265)], 0.0042, c, 3); }
    },
    shell(A, c) {      // one piece of molded plastic
      PAINT.as('gloss', 0.34); const S = [[0.2, 0.425], [0.12, 0.452], [-0.02, 0.442], [-0.14, 0.45], [-0.185, 0.52], [-0.215, 0.66], [-0.245, 0.82]], W = [0.19, 0.215, 0.22, 0.215, 0.215, 0.215, 0.17]; PAINT.sheet(S.map(([v, y], i) => Array.from({ length: 7 }, (_, j) => { const u = j / 3 - 1, e = Math.pow(Math.abs(u), 2.4); return A(u * W[i], y + (i < 4 ? e * 0.035 : 0), v + (i > 3 ? e * 0.05 : 0)); })), c, A(0, 1.1, 0.5)); PAINT.as('pmetal'); legs(A, col(0x8f9396), 0.011, 0.205, 0.13, 0.43);
    },
    garden(A, c) {      // a garden chair with a high back of upright slats and broad arms
      const k = like(c) === 'wood' ? 'wood' : 'matte'; PAINT.as(k, 0.5); for (let i = 0; i < 5; i++) box(PAINT, A, 0, 0.36 + i * 0.012, -0.18 + i * 0.098, 0.5, 0.02, 0.084, c, -0.08); for (let i = 0; i < 5; i++) { const u = (i - 2) * 0.094, t = 0.98 - Math.abs(i - 2) * 0.035; PAINT.quad(A(u - 0.04, 0.34, -0.2), A(u + 0.04, 0.34, -0.2), A(u * 1.14 + 0.044, t, -0.44), A(u * 1.14 - 0.044, t, -0.44), c); }
      for (const u of [-0.29, 0.29]) { box(PAINT, A, u, 0.575, 0.0, 0.115, 0.022, 0.66, c); box(PAINT, A, u * 0.94, 0.28, 0.24, 0.03, 0.57, 0.08, c); PAINT.pipe([A(u * 0.9, 0.57, -0.22), A(u * 0.9, 0, -0.5)], 0.024, c, 4); } box(PAINT, A, 0, 0.78, -0.375, 0.46, 0.05, 0.02, c, -0.33);
    },
    mesh(A, c) {      // iron with a net of flattened wire
      SEE.as('mesh').quad(A(-0.2, 0.445, -0.18), A(0.2, 0.445, -0.18), A(0.2, 0.45, 0.2), A(-0.2, 0.45, 0.2), c); SEE.quad(A(-0.2, 0.47, -0.19), A(0.2, 0.47, -0.19), A(0.19, 0.86, -0.27), A(-0.19, 0.86, -0.27), c); PAINT.as('pmetal', 0.4); PAINT.pipe([A(-0.2, 0.45, 0.2), A(0.2, 0.45, 0.2)], 0.01, c, 4);
      for (const u of [-0.2, 0.2]) { PAINT.pipe([A(u, 0, 0.22), A(u, 0.45, 0.2), A(u, 0.46, -0.18), A(u * 0.96, 0.87, -0.272)], 0.0115, c, 4); PAINT.pipe([A(u, 0, -0.25), A(u, 0.45, -0.16)], 0.0115, c, 4); FINE.as('pmetal', 0.4).pipe([A(u * 1.08, 0.45, 0.16), A(u * 1.12, 0.65, 0.17), A(u * 1.12, 0.665, -0.2)], 0.01, c, 4); } PAINT.pipe([A(-0.192, 0.87, -0.272), A(0.192, 0.87, -0.272)], 0.0115, c, 4);
    },
    high(A, c) { PAINT.as('pmetal', 0.34); rbox(PAINT, A, 0, 0.745, 0, 0.33, 0.026, 0.33, c, 0.012); legs(A, c, 0.0145, 0.215, 0.14, 0.74, 0); FINE.as('pmetal', 0.34); for (const [a, b, d, e] of [[-1, -1, 1, -1], [1, -1, 1, 1], [1, 1, -1, 1], [-1, 1, -1, -1]]) FINE.pipe([A(a * 0.19, 0.27, b * 0.19), A(d * 0.19, 0.27, e * 0.19)], 0.009, c, 4); }
  };

  // ----------------------------------------------------------------------------- tables, umbrellas
  function table(A, sort, c) {
    const k = like(c), hi = sort === 'high' ? 0.33 : 0, round = sort !== 'slat' && sort !== 'wicker' && sort !== 'shell'; PAINT.as('pmetal', 0.4);
    if (round) { PAINT.turn(A.x, Y, A.z, [[0.23, 0], [0.23, 0.014], [0.05, 0.045], [0.03, 0.07], [0.03, 0.69 + hi], [0.11, 0.712 + hi]], black, 12); PAINT.as(k); if (sort === 'mesh') SEE.as('mesh').add(lathe([[0.36, 0], [0, 0.001]], 20), mtx(A.x, Y + 0.738, A.z), c); else PAINT.turn(A.x, Y + 0.712 + hi, A.z, [[0.335, 0], [0.35, 0.008], [0.35, 0.022], [0.342, 0.03], [0, 0.03]], c, 24); if (sort === 'mesh') PAINT.turn(A.x, Y + 0.722, A.z, [[0.35, 0], [0.366, 0.006], [0.366, 0.018], [0.35, 0.02]], c, 20); return; }
    for (const [u, v] of [[-1, 0], [1, 0], [0, -1], [0, 1]]) PAINT.pipe([A(u * 0.27, 0.012, v * 0.27), A(u * 0.03, 0.05, v * 0.03)], 0.016, black, 4); const q = A(0, 0, 0); PAINT.cyl(q[0], Y + 0.04, q[2], 0.03, 0.67, black); PAINT.as(k); if (sort === 'slat' && k === 'wood') for (let i = 0; i < 6; i++) box(PAINT, A, 0, 0.727, (i - 2.5) * 0.115, 0.68, 0.024, 0.108, c); else rbox(PAINT, A, 0, 0.727, 0, 0.7, 0.028, 0.7, c, 0.01);
  }
  // eight strips of cloth, each hollow between its ribs, with an edge that hangs down
  function umbrella(x, z, c, c2, a, R) {
    const n = 8, top = 2.56, edge = 2.08, V = (k, u) => { const t = a + k / n * 6.2831853, m = Math.cos((k % 1) * 6.2831853) * 0.5 + 0.5, r = R * u * (1 - 0.035 * (1 - m) * u), y = lerp(top, edge, Math.pow(u, 1.25)) - (1 - m) * 0.045 * u; return [x + Math.sin(t) * r, Y + y, z + Math.cos(t) * r]; };
    PAINT.as('cloth'); for (let k = 0; k < n; k++) { const w = c2 && k & 1 ? c2 : c, rows = [0.03, 0.36, 0.7, 1].map(u => [0, 0.25, 0.5, 0.75, 1].map(e => V(k + e, u))); PAINT.sheet(rows, w, [x, Y + 1.2, z]); const L = rows[3]; for (let j = 0; j < 4; j++) { const d = q => [x + (q[0] - x) * 1.012, q[1] - 0.15, z + (q[2] - z) * 1.012]; PAINT.quad(L[j], L[j + 1], d(L[j + 1]), d(L[j]), w); } }
    PAINT.as('wood', 0.5).cyl(x, Y + 0.05, z, 0.021, top - 0.03, teak); PAINT.sph(x, Y + top + 0.05, z, 0.032, teak); FINE.as('wood'); for (let k = 0; k < n; k++) FINE.pipe([V(k, 0.98), V(k, 0.06)].map(q => [q[0], q[1] - 0.012, q[2]]), 0.0075, teak, 4); for (let k = 0; k < n; k++) { const q = V(k, 0.5); FINE.pipe([[q[0], q[1] - 0.02, q[2]], [x, Y + 1.86, z]], 0.006, teak, 3); } FINE.turn(x, Y + 1.82, z, [[0.034, 0], [0.04, 0.02], [0.034, 0.07]], teak, 8);
    PAINT.as('conc').turn(x, Y, z, [[0.27, 0], [0.27, 0.045], [0.2, 0.07], [0.05, 0.085], [0.04, 0.2], [0.028, 0.21]], col(0x4a4c4e), 16);
  }

  // ----------------------------------------------------------------------------- pots and what grows in them
  const POT = {      // [half as wide at the foot, ...]: what is turned; up: how high the soil lies, r: how wide it is there
    tall: { p: [[0.13, 0], [0.135, 0.01], [0.188, 0.63], [0.2, 0.64], [0.2, 0.69], [0.172, 0.69], [0.168, 0.62], [0, 0.62]], up: 0.62, r: 0.17, k: 'pmetal' }, bowl: { p: [[0.15, 0], [0.235, 0.1], [0.268, 0.24], [0.258, 0.36], [0.282, 0.38], [0.282, 0.42], [0.24, 0.42], [0.236, 0.36], [0, 0.36]], up: 0.36, r: 0.235, k: 'gloss' },
    clay: { p: [[0.13, 0], [0.182, 0.27], [0.206, 0.272], [0.21, 0.36], [0.182, 0.36], [0.176, 0.31], [0, 0.31]], up: 0.31, r: 0.176, k: 'matte' }, stone: { p: [[0.2, 0], [0.22, 0.05], [0.15, 0.1], [0.17, 0.15], [0.3, 0.34], [0.335, 0.45], [0.335, 0.5], [0.285, 0.5], [0.275, 0.44], [0, 0.44]], up: 0.44, r: 0.275, k: 'stone' },
    box: { w: 0.46, h: 0.5, d: 0.46, up: 0.45, r: 0.2 }, trough: { w: 1.05, h: 0.42, d: 0.36, up: 0.37, r: 0.16 }
  };
  const LEAF = [0x6f8c50, 0x7a9458, 0x64804a, 0x5c7a48];
  // blossoms over a bush: small open cups of cloth, each looking outward
  function blossoms(x, y, z, wide, high, c, n, r) {
    FINE.as('cloth', 0.8); for (let i = 0; i < n; i++) { const a = i * 2.39996 + r() * 0.5, u = 0.25 + 0.72 * r(), s = Math.sqrt(1 - u * u) * 0.94, q = [x + Math.sin(a) * s * wide, Y + y + u * high, z + Math.cos(a) * s * wide], N = [Math.sin(a) * s, u, Math.cos(a) * s], w = 0.024 + 0.012 * r(), t = [Math.cos(a), 0, -Math.sin(a)], b = [N[1] * t[2] - N[2] * t[1], N[2] * t[0] - N[0] * t[2], N[0] * t[1] - N[1] * t[0]], k = 0.86 + 0.28 * r(), h = shade(c, k), P = (e, f, o) => [q[0] + t[0] * e * w + b[0] * f * w + N[0] * o, q[1] + t[1] * e * w + b[1] * f * w + N[1] * o, q[2] + t[2] * e * w + b[2] * f * w + N[2] * o];
      for (let j = 0; j < 5; j++) { const g = j * 1.2566 + a, g2 = g + 1.2566; FINE.tri(P(0, 0, 0), P(Math.cos(g) * 1.25, Math.sin(g) * 1.25, 0.012), P(Math.cos(g2) * 1.25, Math.sin(g2) * 1.25, 0.012), h); } }
  }
  function grows(what, x, y, z, R, flower, r) {
    const leaf = LEAF[Math.floor(r() * LEAF.length)], t = r() * 6.283; if (what === 'cone') plant('spire', x, y - 0.06, z, 1.35 + 0.2 * r(), 0.95 + 0.25 * r(), 0x5e7058, t); else if (what === 'tree') plant('pear', x, y - 0.03, z, 1.5, 1.75, 0x8a9a72, t); else if (what === 'grass') plant('tuft', x, y, z, 0.62, 0.72, flower || 0xa79a5e, t); else if (what === 'spike') plant('tuft', x, y, z, 0.62, 0.7, 0x6f8a58, t); else if (what === 'fern') plant('fern', x, y, z, 0.5, 0.55, 0x7a9a55, t);
    else { const w = R * (what === 'ball' ? 1.35 : 1.5), h = what === 'ball' ? w * 1.9 : what === 'flowers' ? 0.27 : 0.36 + 0.08 * r(); plant('shrub', x, y - 0.03, z, w / 1.35, h / 1.1, leaf, t); if (what === 'flowers') blossoms(x, y - 0.02, z, w * 1.1, h * 1.08, flower, 34, r); }
  }
  function pot(A, c, shape, what, flower, r) {
    const dim = c.r + c.g + c.b < 0.25, clay = shape === 'clay' && (!what || what === 'shrub'), name = clay ? 'pot' : shape === 'trough' && dim && what !== 'flowers' ? 'trough' : shape === 'box' && dim && (what === 'ball' || what === 'shrub') ? 'cube' : (shape === 'stone' || shape === 'bowl' && !dim && c.b > c.r * 0.7) && what === 'flowers' ? 'tub' : shape === 'tall' && dim && what === 'cone' ? 'cone' : (shape === 'tall' || shape === 'box') && dim && what === 'tree' ? 'standard' : ''; if (name && ready(name, A)) return;
    const q = POT[shape] || POT.bowl; if (q.p) { PAINT.as(q.k).turn(A.x, Y, A.z, q.p, c, 18); PAINT.as('matte').turn(A.x, Y + q.up, A.z, [[q.r, -0.01], [0, 0]], soil, 14); grows(what, A.x, q.up, A.z, q.r, flower, r); return; }
    const k = like(c); PAINT.as(k); if (k === 'wood') for (let i = 0; i < 4; i++) rbox(PAINT, A, 0, 0.02 + (i + 0.5) * (q.h - 0.02) / 4, 0, q.w, (q.h - 0.02) / 4 - 0.008, q.d, c, 0.008); else rbox(PAINT, A, 0, q.h / 2, 0, q.w, q.h, q.d, c, 0.015); PAINT.as('matte'); box(PAINT, A, 0, q.h + 0.002, 0, q.w - 0.05, 0.006, q.d - 0.05, soil);
    const n = q.w > 0.8 ? 3 : 1; for (let i = 0; i < n; i++) { const p = A(n > 1 ? (i - 1) * 0.33 : 0, 0, 0); grows(what, p[0], q.up, p[2], n > 1 ? 0.19 : 0.21, flower, r); }
  }

  // ----------------------------------------------------------------------------- single things
  const THING = {
    // a folding board, to be read by those who come along the sidewalk. What is written on it: 87_inside_sign.js for who comes near (SGN.list); where that is not there, a few words in chalk
    board(A, c, o) {
      for (const f of [-1, 1]) {
        const q = (u, y, k) => A(u, y, f * (0.25 * (1 - y / 1.02) + k)), sheet = (u0, u1, y0, y1, k, w) => PAINT.quad(q(u0, y0, k), q(u1, y0, k), q(u1, y1, k), q(u0, y1, k), w); PAINT.as('matte', 0.9); sheet(-0.27, 0.27, 0.10, 0.93, 0.004, c); PAINT.as('wood', 0.6); for (const [u0, u1, y0, y1] of [[-0.31, -0.26, 0, 1.0], [0.26, 0.31, 0, 1.0], [-0.26, 0.26, 0.06, 0.11], [-0.26, 0.26, 0.92, 1.0]]) { sheet(u0, u1, y0, y1, 0.016, teak); sheet(u0, u1, y0, y1, -0.004, teak); }
        for (const u of [-0.31, 0.31]) PAINT.quad(q(u, 0, -0.004), q(u, 0, 0.016), q(u, 1, 0.016), q(u, 1, -0.004), teak); if (SGN.list) continue;
        const t = SGN.text(words(o), { px: 40, face: 'caveat', fg: c.r + c.g + c.b > 1.6 ? '#26282a' : '#f3f0e4', bare: true, sub: 0.8 }); if (!t) continue; const w = Math.min(0.46, 0.56 * t.aspect), h = w / t.aspect, y0 = 0.54 - h / 2; SGN.qb.quad(q(f * w / 2, y0, 0.01), q(-f * w / 2, y0, 0.01), q(-f * w / 2, y0 + h, 0.01), q(f * w / 2, y0 + h, 0.01), t.uv, [Math.sin(A.ry) * f, 0.24, Math.cos(A.ry) * f]);
      }
      if (SGN.list) SGN.list.push({ kind: 'easel', x: A.x, z: A.z, h: ((A.ry / D2R) % 360 + 360) % 360, y: Y, p: o.poi, near: 17 });
    },
    heater(A) { PAINT.as('steel', 0.3).turn(A.x, Y, A.z, [[0.23, 0], [0.23, 0.05], [0.205, 0.08], [0.205, 0.56], [0.06, 0.62], [0.034, 0.64], [0.034, 1.93], [0.085, 1.95], [0.1, 2.14], [0.1, 2.16]], steel, 16); PAINT.turn(A.x, Y + 2.2, A.z, [[0.41, 0], [0.4, 0.02], [0.2, 0.085], [0, 0.11]], steel, 20); PAINT.pipe([A(0, 2.14, 0), A(0, 2.29, 0)], 0.016, steel, 5); GLOW.turn(A.x, Y + 1.98, A.z, [[0.088, 0], [0.098, 0.15]], col(0xff7a3a), 12); },
    barrel(A) { const c = col(0x7a5230), P = [[0.235, 0], [0.285, 0.22], [0.302, 0.44], [0.285, 0.66], [0.235, 0.88], [0.215, 0.88], [0.215, 0.86], [0, 0.86]]; PAINT.as('wood', 0.6).turn(A.x, Y, A.z, P, c, 20); PAINT.as('pmetal', 0.5); for (const [y, r] of [[0.05, 0.249], [0.2, 0.284], [0.62, 0.293], [0.79, 0.262]]) PAINT.turn(A.x, Y + y, A.z, [[r, 0], [r + 0.004, 0], [r + 0.004, 0.045], [r, 0.045]], col(0x3a3b3d), 20); },
    keg(A) { PAINT.as('steel', 0.28).turn(A.x, Y, A.z, [[0.19, 0], [0.205, 0.01], [0.205, 0.05], [0.19, 0.07], [0.2, 0.12], [0.206, 0.2], [0.198, 0.22], [0.206, 0.24], [0.206, 0.36], [0.198, 0.38], [0.206, 0.4], [0.2, 0.48], [0.19, 0.53], [0.205, 0.55], [0.205, 0.59], [0.18, 0.59], [0.17, 0.54], [0.04, 0.55], [0, 0.56]], steel, 20); },
    bench(A, how) {
      if (how === 'plank') { PAINT.as('wood', 0.7); rbox(PAINT, A, 0, 0.45, 0, 1.6, 0.07, 0.38, col(0x7a5a3c), 0.012); for (const u of [-0.55, 0.55]) rbox(PAINT, A, u, 0.21, 0, 0.12, 0.42, 0.32, col(0x6a4c34), 0.012); return; }
      const c = how === 'green' ? col(0x2f6a48) : how === 'orange' ? col(0xc96a3a) : teak; PAINT.as('wood', 0.6); for (let k = 0; k < 5; k++) box(PAINT, A, 0, 0.445, 0.2 - k * 0.092, 1.5, 0.026, 0.072, c); for (let k = 0; k < 4; k++) box(PAINT, A, 0, 0.56 + k * 0.095, -0.215 - k * 0.026, 1.5, 0.072, 0.022, c, -0.26); PAINT.as('pmetal', 0.5);
      for (const u of [-0.68, 0.68]) { PAINT.pipe([A(u, 0, 0.23), A(u, 0.42, 0.2), A(u, 0.42, -0.16), A(u, 0.9, -0.33)], 0.019, black, 5); PAINT.pipe([A(u, 0, -0.29), A(u, 0.42, -0.15)], 0.019, black, 5); PAINT.pipe([A(u, 0.42, 0.19), A(u, 0.64, 0.2), A(u, 0.655, -0.24)], 0.016, black, 5); }
    },
    form(A, c) {      // a tailor's dummy with a coat on
      PAINT.as('wood', 0.5).turn(A.x, Y, A.z, [[0.2, 0], [0.2, 0.02], [0.03, 0.05], [0.02, 0.08], [0.02, 0.9]], black, 12); PAINT.as('cloth'); PAINT.loft([[0, 1.02, 0, 0.13, 0.1, 0], [0, 1.14, 0, 0.125, 0.09, 0], [0, 1.3, 0, 0.16, 0.115, 0], [0, 1.43, 0, 0.17, 0.1, 0], [0, 1.5, 0, 0.1, 0.065, 0], [0, 1.56, 0, 0.05, 0.05, 0], [0, 1.62, 0, 0.045, 0.045, 0], [0, 1.625, 0, 0, 0, 0]].map(q => { const p = A(q[0], q[1], q[2]); return [p[0], p[1], p[2], q[3], q[4], q[5]]; }), col(0xe2d8c6), 14, 0);
      PAINT.loft([[0, 0.5, 0, 0.235, 0.17, 0], [0, 0.8, 0, 0.205, 0.15, 0], [0, 1.1, 0, 0.165, 0.125, 0], [0, 1.32, 0, 0.19, 0.135, 0], [0, 1.45, 0, 0.19, 0.115, 0], [0, 1.52, 0, 0.11, 0.08, 0]].map(q => { const p = A(q[0], q[1], q[2]); return [p[0], p[1], p[2], q[3], q[4], q[5]]; }), c, 16, 0);
    },
    basket(A, y, c, r) { if (ready('basket', A, y + 0.5)) return; const q = A(0, 0, 0); PAINT.as('matte').turn(q[0], Y + y, q[2], [[0, 0], [0.1, 0.02], [0.17, 0.1], [0.19, 0.17], [0.175, 0.17], [0, 0.15]], col(0x3a2c20), 14); plant('shrub', q[0], y + 0.09, q[2], 0.2, 0.26, LEAF[0], r() * 6); blossoms(q[0], y + 0.06, q[2], 0.31, 0.31, c, 44, r); FINE.as('pmetal'); for (let k = 0; k < 3; k++) { const a = k * 2.0944; FINE.pipe([[q[0] + Math.sin(a) * 0.18, Y + y + 0.17, q[2] + Math.cos(a) * 0.18], [q[0], Y + y + 0.52, q[2]]], 0.004, black, 3); } }
  };
  // what is chalked on a board: the dish of the house, or what a shop has to say
  function words(o) { const e = o.like && o.like.eat || {}, L = (e.menu || []).concat(e.known || []).filter(s => s[0] !== '='), m = L.find(s => s[0] === '!') || L[0], n = m && m.split('|')[1]; if (!n) return ['come on in', 'we are open']; const w = n.trim(), i = w.length > 13 ? w.lastIndexOf(' ', 14) : -1; return i > 0 ? ['today', w.slice(0, i), w.slice(i + 1)] : ['today', w]; }

  // flags: painted once, on the sheet of the town's banners (CLOTH, 49_furniture.js)
  let FLAGS = null; const FW = 132, FH = 80; function flags() {
    const g = CLOTH.g, names = ['uk', 'eng', 'sco', 'us'], at = CLOTH.at(FW, FH * 4 + 12); FLAGS = {}; const cross = (x, y, w, c) => { g.fillStyle = c; g.fillRect(x, y + FH / 2 - w / 2, FW, w); g.fillRect(x + FW / 2 - w / 2, y, w, FH); }, dia = (x, y, w, c) => { g.save(); g.beginPath(); g.rect(x, y, FW, FH); g.clip(); g.strokeStyle = c; g.lineWidth = w; for (const [a, b] of [[0, FH], [FH, 0]]) { g.beginPath(); g.moveTo(x - 8, y + a + (a ? 5 : -5)); g.lineTo(x + FW + 8, y + b + (b ? 5 : -5)); g.stroke(); } g.restore(); };
    names.forEach((n, i) => { const x = at[0], y = at[1] + i * (FH + 4); if (n === 'uk') { g.fillStyle = '#1b2f6b'; g.fillRect(x, y, FW, FH); dia(x, y, 17, '#f2f1ec'); dia(x, y, 6, '#b8202e'); cross(x, y, 27, '#f2f1ec'); cross(x, y, 16, '#b8202e'); } else if (n === 'eng') { g.fillStyle = '#f2f1ec'; g.fillRect(x, y, FW, FH); cross(x, y, 16, '#b8202e'); } else if (n === 'sco') { g.fillStyle = '#2f5fa8'; g.fillRect(x, y, FW, FH); dia(x, y, 15, '#f2f1ec'); }
      else { for (let k = 0; k < 13; k++) { g.fillStyle = k % 2 ? '#f2f1ec' : '#a8202e'; g.fillRect(x, y + k * FH / 13, FW, FH / 13 + 0.6); } g.fillStyle = '#23305c'; g.fillRect(x, y, FW * 0.4, FH * 7 / 13); g.fillStyle = '#f2f1ec'; for (let a = 0; a < 9; a++) for (let b = 0; b < 6 - (a & 1); b++) { g.beginPath(); g.arc(x + 5 + b * 8.8 + (a & 1) * 4.4, y + 4 + a * 4.5, 1.2, 0, 6.283); g.fill(); } }
      FLAGS[n] = CLOTH.uv([x, y], FW, FH); });
  }
  // on a pole that slants out from the wall at A (which looks away from it), y up; the cloth hangs from the upper half of the pole in slack folds
  function flag(A, y, name, r) {
    if (!FLAGS) flags(); const uv = FLAGS[name] || FLAGS.uk, P = t => [0, y + t * 0.78, 0.05 + t * 1.05], a = A(...P(0)), b = A(...P(1.42)); FINE.as('wood', 0.5).pipe([a, b], 0.013, col(0xd9d2c0), 6); FINE.sph(b[0], b[1], b[2], 0.026, col(0xc9a24a)); FINE.as('pmetal'); box(FINE, A, 0, y, 0.03, 0.07, 0.12, 0.05, black);
    const n = 7, ph = r() * 6, pt = (i, k) => { const t = 0.62 + i / n * 0.78, q = P(t), s = i / n; return A(Math.sin(s * 7 + ph) * 0.045 * k, q[1] - k * (0.56 + 0.06 * Math.sin(s * 5 + ph)), q[2] - k * 0.05); }; for (let i = 0; i < n; i++) { const L = [pt(i, 1), pt(i + 1, 1), pt(i + 1, 0), pt(i, 0)], u = [lerp(uv[0], uv[2], i / n), uv[1], lerp(uv[0], uv[2], (i + 1) / n), uv[3]], nx = Math.cos(A.ry), nz = -Math.sin(A.ry); CLOTH.qb.quad(L[0], L[1], L[2], L[3], u, [nx, 0, nz]); CLOTH.qb.quad(L[1], L[0], L[3], L[2], [u[2], u[1], u[0], u[3]], [-nx, 0, -nz]); }
  }

  // a string of bulbs from p to q ([x, y, z] each), hanging through by sag in the middle, a bulb every `every` meters
  function string(p, q, sag, every) {
    const L = Math.hypot(q[0] - p[0], q[2] - p[2]), n = Math.max(2, Math.round(L / every)), at = t => [lerp(p[0], q[0], t), lerp(p[1], q[1], t) - sag * 4 * t * (1 - t), lerp(p[2], q[2], t)]; THREAD.wire(Array.from({ length: 11 }, (_, i) => at(i / 10)), 0.0045, black);
    for (let i = 1; i < n; i++) { const v = at(i / n); GLOW.add(lathe([[0, 0], [0.024, 0.018], [0.03, 0.04], [0.014, 0.075]], 6), mtx(v[0], v[1] - 0.1, v[2]), col(0xffd9a0)); FINE.as('rubber').add(lathe([[0.014, 0], [0.014, 0.035]], 5), mtx(v[0], v[1] - 0.03, v[2]), black); }
  }
  // Over Park Lane in Kirkland hang such strings from house to house, to and fro
  function lane(name, step) {
    for (const R of D.roads) if (R.name === name) { const P = pairs(R.pts), cum = cumLen(P), ends = []; for (let k = 0, s = step / 2; s < cum[cum.length - 1]; s += step / 2, k++) {
      const [x, z, h] = pointAt(P, cum, s), f = fwd(h + (k & 1 ? 90 : -90)); let q = null; for (let d = 3; d < 15 && !q; d += 0.25) { const b = buildingAt(x + f[0] * d, z + f[1] * d); if (b) q = [x + f[0] * (d - 0.2), Y + Math.min(5.6, (b.h || 6) - 0.35), z + f[1] * (d - 0.2)]; } ends.push(q); }
      for (let i = 0; i + 1 < ends.length; i++) if (ends[i] && ends[i + 1]) string(ends[i], ends[i + 1], 0.55, 0.8); }
  }

  // a railing from p to q ([x, z] each)
  function rail(p, q, sort, c, name, c2) {
    const L = Math.hypot(q[0] - p[0], q[1] - p[1]); if (L < 0.25) return; const n = Math.max(1, Math.round(L / 1.5)), a = Math.atan2(q[0] - p[0], q[1] - p[1]), at = (t, y) => [lerp(p[0], q[0], t), Y + y, lerp(p[1], q[1], t)], run = (y, r, k = 6, B = PAINT) => B.pipe([at(0, y), at(1, y)], r, c, k), posts = (w, h, col_, kind) => { PAINT.as(kind || 'pmetal'); for (let i = 0; i <= n; i++) { const s = at(i / n, h / 2); PAINT.box(s[0], s[1], s[2], w, h, w, a, col_ || c); } };
    if (sort === 'wood') { posts(0.09, 1.02, null, 'wood'); for (const y of [0.2, 0.42, 0.64]) { const m = at(0.5, y); PAINT.box(m[0], m[1], m[2], 0.024, 0.15, L, a, c); } const m = at(0.5, 1.03); PAINT.box(m[0], m[1], m[2], 0.13, 0.034, L + 0.1, a, shade(c, 0.9)); }
    else if (sort === 'cloth') { posts(0.035, 0.98, black); for (let i = 0; i <= n; i++) { const s = at(i / n, 0); PAINT.turn(s[0], Y, s[2], [[0.17, 0], [0.17, 0.02], [0.03, 0.035]], black, 12); } PAINT.as('cloth'); for (let i = 0; i < n; i++) { const e = 0.03 / L, u = i / n + e, v = (i + 1) / n - e; PAINT.quad(at(u, 0.14), at(v, 0.14), at(v, 0.95), at(u, 0.95), c); }
      const t = name && SGN.text(name, { px: 44, face: 'montL', fg: '#ffffff', bare: true }); if (t && L > 1.2) for (let i = 0; i < n; i++) { const w = Math.min(0.62, L / n * 0.6), h = w / t.aspect, m = at((i + 0.5) / n, 0.56 - h / 2), hd = a / D2R + 90; for (const f of [hd, hd + 180]) SGN.qb.sign(m[0], m[1], m[2], (f + 720) % 360, w, h, t.uv, 0.012); } }
    else if (sort === 'rope') { posts(0.075, 0.98, c, 'wood'); PAINT.as('cloth'); for (let i = 0; i < n; i++) for (const y of [0.86, 0.5]) PAINT.pipe(Array.from({ length: 6 }, (_, k) => { const u = k / 5, s = at((i + u) / n, y - 0.13 * 4 * u * (1 - u)); return s; }), 0.014, c2 || rope, 5); }
    else if (sort === 'steel') { posts(0.045, 1.0); PAINT.as('steel', 0.3); run(1.0, 0.021); for (const y of [0.22, 0.42, 0.62, 0.82]) run(y, 0.008, 4, FINE.as('steel', 0.3)); }
    else { posts(sort === 'white' ? 0.09 : 0.042, 1.02, null, sort === 'white' ? 'paint' : 'pmetal'); PAINT.as(sort === 'white' ? 'paint' : 'pmetal'); for (const y of [0.12, 0.98]) { const m = at(0.5, y); PAINT.box(m[0], m[1], m[2], sort === 'white' ? 0.06 : 0.034, sort === 'white' ? 0.05 : 0.022, L, a, c); } SEE.as('bars').quad(at(0, 0.12), at(1, 0.12), at(1, 0.98), at(0, 0.98), c); }
  }
  // a row of clipped bushes from p to q
  function hedge(p, q, r, high) {
    if (FLORA.by.hedge) { const l = Math.hypot(q[0] - p[0], q[1] - p[1]), m = Math.max(1, Math.round(l)), a = Math.atan2(q[0] - p[0], q[1] - p[1]) - Math.PI / 2; for (let i = 0; i < m; i++) { const t = (i + 0.5) / m, A = spot(lerp(p[0], q[0], t), lerp(p[1], q[1], t), a); ready('hedge', A, high < 0.7 ? -0.25 : -0.1, l / m); } return; }
    const L = Math.hypot(q[0] - p[0], q[1] - p[1]), n = Math.max(1, Math.round(L / 0.46)), a = Math.atan2(q[0] - p[0], q[1] - p[1]); PAINT.as('matte').box((p[0] + q[0]) / 2, Y + high * 0.36, (p[1] + q[1]) / 2, 0.3, high * 0.72, L, a, col(0x26331d)); for (let i = 0; i < n; i++) { const t = (i + 0.5) / n; plant('shrub', lerp(p[0], q[0], t), -0.03, lerp(p[1], q[1], t), 0.26, high / 1.12 * (0.97 + 0.06 * r()), LEAF[Math.floor(r() * 4)], r() * 6.28); } }
  function grass(p, q, r) { const L = Math.hypot(q[0] - p[0], q[1] - p[1]), n = Math.max(1, Math.round(L / 0.5)); for (let i = 0; i < n; i++) { const t = (i + 0.5) / n; plant('tuft', lerp(p[0], q[0], t) + (r() - 0.5) * 0.1, -0.02, lerp(p[1], q[1], t) + (r() - 0.5) * 0.1, 0.72 + 0.2 * r(), 0.8 + 0.25 * r(), r() < 0.5 ? 0xb0a266 : 0x93995a, r() * 6.28); } }

  // ----------------------------------------------------------------------------- what is in the way already
  const STAND = [], LINES = [], TAKEN_ = []; const there = (x, z, r) => STAND.push([x, z, r]);
  for (const t of D.trees) there(t[0], t[1], t[2] === 3 ? 0.8 : 0.45); for (const l of D.lamps) there(l[0], l[1], 0.4); for (const b of D.benches) there(b[0], b[1], 1.0); for (const b of D.bins) there(b[0], b[1], 0.45); for (const b of D.racks) there(b[0], b[1], 1.1); for (const m of D.misc) there(m[1], m[2], m[0] === 'table' ? 1.4 : 0.5); for (const s of D.signs) there(s.x, s.z, 0.25);
  for (const s of D.signals) for (const q of (s.heads || []).concat(s.peds || [])) there(q.x, q.z, 0.4); for (const k of D.kiosks) there(k.x, k.z, 0.9); for (const a of D.art) there(a.x, a.z, 1.7); for (const w of ART.of(TOWN_ID)) if (!w.wall && !w.flat) for (const p of w.at) there(p[0], p[1], w.round ? Math.max(...w.round.map(b => Math.hypot(Math.max(-b[0], b[2]), Math.max(-b[1], b[3])))) + 0.5 : 0.9); for (const f of D.fountains) there(f.x, f.z, f.r + 0.4); for (const b of D.busstops) there(b.x, b.z, b.shelter ? 2.6 : 1.4);
  ART.ways(D, TOWN_ID, (x, z) => onGround(x, z) && !onRoad(x, z));      // (first the lines are led round what stands in their way: 55_art.js. The joints in the pavement have been drawn by then, 30_ground.js)
  for (const e of D.foot.edges) for (let i = 0; i + 3 < e.pts.length; i += 2) LINES.push([e.pts[i], e.pts[i + 1], e.pts[i + 2], e.pts[i + 3]]);
  const CARS = []; for (const e of D.graph.edges) for (let i = 0; i + 3 < e.pts.length; i += 2) CARS.push([e.pts[i], e.pts[i + 1], e.pts[i + 2], e.pts[i + 3]]);
  const away = (x, z, [a, b, c, d]) => { const ex = c - a, ez = d - b, t = clamp(((x - a) * ex + (z - b) * ez) / (ex * ex + ez * ez || 1), 0, 1); return Math.hypot(x - a - ex * t, z - b - ez * t); };
  for (const o of [...OPENINGS, ...NAMELESS]) { const f = o.room.front.door, m = (f[0] + f[1]) / 2, h = o.h * D2R; for (const d of [0.7, 1.9]) STAND.push([o.x - Math.cos(h) * m + Math.sin(h) * d, o.z + Math.sin(h) * m + Math.cos(h) * d, 0.95, o]); }      // (the ways in to all doors)
  // What a copied house has standing before it comes with it (its front: 87_twin.js), at the very spots where it stands in life
  const KIND = [['table', /table/], ['seat', /chair|stool|bench/], ['board', /fold|board/], ['pot', /plant|tub|conifer|pot/]], brought = o => (o.twin && o.room.front.things || []).map(([n, x, , z, h, s]) => ({ n, x, d: z - o.room.front.wall, h, s, sort: (KIND.find(k => k[1].test(n)) || [''])[0] }));
  for (const o of OPENINGS) { const h = o.h * D2R; for (const q of brought(o)) STAND.push([o.x - Math.cos(h) * q.x + Math.sin(h) * q.d, o.z + Math.sin(h) * q.x + Math.cos(h) * q.d, 0.4, o]); }

  // ----------------------------------------------------------------------------- setting it all out before one place
  function set(o) {
    // what is known to stand there; where the map only says that one can sit outside, a few plain tables; and before one in four of the places to eat a board
    const F = o.like && o.like.front || {}, hs = hashStr(o.id), L = (F.walk || (o.poi && o.poi.os && TOWN_ID !== 'kirkland' ? [['tables', hs < 0.5 ? 'metal' : 'slat', hs < 0.5 ? '#2a2c2e' : '#8a6240', '#8a6240', 3]] : [])).slice(); if (o.poi && o.poi.am && !o.mute && !L.some(q => q[0] === 'board') && hs * 7 % 1 < 0.25) L.push(['board', '#1d1e1f']);
    const own = brought(o), has = k => own.some(q => q.sort === k && q.d > 0); if (own.length) for (let i = L.length; i--;) if (has('seat') && /^(tables|chairs|bench|umbrella|rail|boxes|heater|bulbs)$/.test(L[i][0]) || has('board') && L[i][0] === 'board' || has('pot') && L[i][0] === 'pots') L.splice(i, 1); if (!L.length && !own.length) return;      // (of what it has before its front there is no second set of ours; what stands round the corner does not count)
    const h = o.h * D2R, s = Math.sin(h), c = Math.cos(h), W = (x, d) => [o.x - c * x + s * d, o.z + s * x + c * d], r = mulberry(Math.floor(hashStr(o.id + 'walk') * 1e9)), R = o.room.front, dm = (R.door[0] + R.door[1]) / 2, half = (R.door[1] - R.door[0]) / 2 + 0.7, P = o.b.P, a0 = P[o.i], b0 = P[(o.i + 1) % P.length], len = Math.hypot(b0[0] - a0[0], b0[1] - a0[1]), span = o.span || [-o.hw, o.hw], T = R.wall, awn = o.awn && o.awn.out || o.twin && R.awn || (F.awning ? 1.15 : 0);      // (awn: how far its awning reaches out; a copied house says it itself)
    // how far to both sides it may reach: not past the end of the wall, half the way to a neighbor's window, and not before that front at all
    let x0 = Math.max(0.1 - o.s, span[0] - 1.6), x1 = Math.min(len - o.s - 0.1, span[1] + 1.6); for (const q of o.b.open || []) if (q !== o && q.i === o.i) { const v = q.span || [-q.hw, q.hw]; if (q.s > o.s) x1 = Math.min(x1, (o.hw + q.s - q.hw - o.s) / 2, q.s + v[0] - o.s - 0.1); else x0 = Math.max(x0, (q.s + q.hw - o.s - o.hw) / 2, q.s + v[1] - o.s + 0.1); }
    const S = STAND.filter(q => q[3] !== o && Math.abs(q[0] - o.x) < 15 && Math.abs(q[1] - o.z) < 15).concat(TAKEN_.filter(q => Math.abs(q[0] - o.x) < 15 && Math.abs(q[1] - o.z) < 15)), near = q => Math.min(q[0], q[2]) < o.x + 13 && Math.max(q[0], q[2]) > o.x - 13 && Math.min(q[1], q[3]) < o.z + 13 && Math.max(q[1], q[3]) > o.z - 13, H = BLD.filter(b => near([b.x0, b.z0, b.x1, b.z1])), E = LINES.filter(near), V = CARS.filter(near), K = D.cars.filter(q => Math.abs(q[0] - o.x) < 13 && Math.abs(q[1] - o.z) < 13);
    const free = (x, d, w, thin) => {      // whether something as wide as w has room there. thin: it may stand close to the lane
      if (d - w < 0.03 || x - w < x0 || x + w > x1 || Math.abs(x - dm) < half + w && d - w < 2.4) return false; const [gx, gz] = W(x, d);
      // (where the map lets the paving of a parking lot or of a street shared with cars run right up to the wall, what stands close to it stands on that, if no car comes there)
      let road = 0; for (const [ax, ad] of [[0, 0], [w, 0], [-w, 0], [0, w], [0, -w]]) { const [px, pz] = W(x + ax, d + ad); if (onRoad(px, pz)) road++; if (H.some(b => px > b.x0 && px < b.x1 && pz > b.z0 && pz < b.z1 && inPoly(px, pz, b.P))) return false; }
      if (road && (road < 5 || d + w > 2.1 || V.some(q => away(gx, gz, q) < 1.9 + w) || K.some(q => Math.hypot(q[0] - gx, q[1] - gz) < 2.5 + w))) return false;
      if (S.some(q => Math.hypot(q[0] - gx, q[1] - gz) < q[2] + w) || E.some(q => away(gx, gz, q) < (thin ? 0.25 : WAY) + w)) return false;
      // people get past: between it and the edge of the sidewalk, or between it and the wall
      return !!road || d - w > LANE || !E.some(q => away(gx, gz, q) < 3) || [0.3, 0.8, LANE].every(e => !onRoad(...W(x, d + w + e)));
    }, take = (x, d, w) => { const q = W(x, d), e = [q[0], q[1], w]; S.push(e); TAKEN_.push(e); };
    const M = [], solid = [], up = o.up - CURB, mark = (kind, x, d, z, hd, more) => M.push(Object.assign({ kind, x, y: -(T + d), z: z - up + Y - CURB, h: hd }, more)), block = (x, d, w, e, z) => solid.push({ box: [x - w, -(T + d + e), x + w, -(T + d - e), z - up], x: 0, y: 0, h: 180, z: 0 });
    const got = k => L.find(q => q[0] === k), A = (x, d, turn = 0) => { const q = W(x, d); Y = onRoad(q[0], q[1]) ? 0 : CURB; return spot(q[0], q[1], h + turn); }, sides = [[dm + half, x1, 1], [dm - half, x0, -1]].sort((p, q) => Math.abs(q[1] - q[0]) - Math.abs(p[1] - p[0]));      // (the wider side first)

    const by = (x, d, L2, any) => { const q = L2.map(([a, b]) => [x + a, d + b]).find(([a, b]) => { const p = W(a, b); return (any || b > 0.22) && onRoad(p[0], p[1]) === onRoad(...W(x, d)) && !H.some(v => inPoly(p[0], p[1], v.P)); }) || [x, d + 0.3]; return [q[0], -(T + q[1])]; };      // (where one stands before sitting down: beside the seat, on the first side of it where there is sidewalk)
    if (o.awn && o.awn.posts) for (const [x, d] of o.awn.posts) { S.push([...W(x, d), 0.14]); block(x, d, 0.09, 0.09, 2.3); }      // (the posts of a canopy: 41_fronts.js)
    // what it brings itself: nobody walks through that, and people sit down there
    for (const q of own.sort((a, b) => (b.sort === 'table') - (a.sort === 'table'))) {
      const { x, d } = q; A(x, d); take(x, d, 0.36); if (q.sort === 'table') { q.id = 'b' + M.length; mark('table', x, d, 0.742, 0, { id: q.id, r: 0.35 }); block(x, d, 0.33, 0.33, 0.74); continue; } if (q.sort !== 'seat') { block(x, d, 0.24, 0.24, 0.9); continue; }
      const t = own.find(p => p.id && Math.hypot(p.x - x, p.d - d) < 1), a = q.h * D2R, u = [Math.sin(a), -Math.cos(a)], v = [-u[1], u[0]], E2 = (p, l) => [p[0] * l, p[1] * l]; mark('seat', x, d, /garden/.test(q.n) ? 0.4 : 0.46, (q.h % 360 + 360) % 360, { table: t ? t.id : null, sort: 'chair', at: by(x, d, t ? [E2(v, 0.5), E2(v, -0.5), E2(u, -0.55)] : [E2(u, 0.55), E2(v, 0.55), E2(v, -0.55)], true) }); block(x, d, 0.22, 0.24, 0.85);
    }
    // tables, row by row, each with a chair at both ends along the wall
    const tb = got('tables'), um = got('umbrella'), rl = got('rail'), set_ = []; if (tb) {
      const [, sort, chair, top, most] = tb, big = sort === 'picnic', cc = hue(chair), ct = hue(top || chair), c2 = sort === 'bistro' ? white : null, deep = Array.from({ length: rl || um || most > 4 ? 17 : 7 }, (_, i) => 1.95 + i * 0.2), rows = [0.66, 0.46, ...deep];      // (0.46: where the sidewalk is narrow, close up to the wall; the others: farther out, some of them beyond the line people walk along)
      for (const d of um && !awn ? [1.55, 3.6, ...rows] : rows) for (let k = 0; k < 5 && set_.length < most; k++) for (const [e, end, sg] of sides) {
        const x = e + sg * ((big ? 1.05 : 1.0) + k * (big ? 2.3 : 2.2)); if (set_.length >= most || (end - x) * sg < 0.95) continue; const dd = big ? Math.max(d, 1.0) : d; if (set_.some(q => Math.abs(q[0] - x) < 1.9 && Math.abs(q[1] - dd) < (big ? 2.1 : 1.35))) continue;
        if (big ? !(free(x - 0.4, dd, 0.62) && free(x + 0.4, dd, 0.62)) : !(free(x - 0.62, dd, 0.34) && free(x + 0.62, dd, 0.34) && free(x, dd, 0.36))) continue; const id = 's' + set_.length, turn = (r() - 0.5) * 0.12, B = A(x, dd, turn); set_.push([x, dd]); take(x - 0.6, dd, 0.38); take(x + 0.6, dd, 0.38); take(x, dd, 0.4);
        if (big) { FUR.table(B.x, B.z, o.h); block(x, dd, 0.9, 0.38, 0.75); mark('table', x, dd, 0.75, 0, { id, w: 1.7, d: 0.7 }); for (const [sx, sd, hd] of [[-0.4, 0.62, 0], [0.4, 0.62, 0], [-0.4, -0.62, 180], [0.4, -0.62, 180]]) mark('seat', x + sx, dd + sd, 0.45, hd, { table: id, sort: 'bench', at: by(x + sx, dd + sd, [[0, Math.sign(sd) * 0.45], [Math.sign(sx) * 0.75, 0], [0, -Math.sign(sd) * 0.45]]) }); continue; }
        table(B, sort, ct); const hi = sort === 'high'; mark('table', x, dd, hi ? 1.07 : 0.742, 0, { id, r: 0.35 }); block(x, dd, 0.33, 0.33, hi ? 1.07 : 0.74);
        for (const e2 of [-1, 1]) { const cx = x + e2 * (hi ? 0.52 : 0.6), cd = dd + (r() - 0.5) * 0.07, C = A(cx, cd, 0), f = [c * e2, -s * e2], a = Math.atan2(f[0], f[1]) + (r() - 0.5) * 0.16; (CHAIR[sort] || CHAIR.metal)(spot(C.x, C.z, a), cc, c2); mark('seat', cx, cd, hi ? 0.76 : sort === 'garden' ? 0.4 : 0.46, e2 < 0 ? 90 : 270, { table: id, sort: hi ? 'stool' : 'chair', at: by(cx, cd, [[0, 0.5], [0, -0.5], [e2 * 0.5, 0]]) }); block(cx, cd, 0.2, 0.2, hi ? 0.76 : 0.85); }
      }
      if (set_.length) { const far = Math.max(...set_.map(q => q[1])); for (const q of sides) { const Q = set_.filter(t => (t[0] - dm) * q[2] > 0); if (Q.length) M.push({ kind: 'way', x: 0, y: 0, z: 0, h: 0, pts: [[dm, -(T + 0.8)], [dm, -(T + Math.max(1.3, Q[0][1] + 0.65))], [Q[Q.length - 1][0], -(T + Math.max(1.3, Q[Q.length - 1][1] + 0.65))]] }); } o.terrace = far; }
    }
    // an umbrella over every table that is out from under the awning
    if (um) { const cu = hue(um[1]), cv = um[2] ? hue(um[2]) : null; let k = 0; for (const [x, d] of set_) { const R0 = Math.min(1.3, d - (awn ? awn - 0.15 : 0.12)); if (R0 < 0.95 || !((x - R0 > x0 - 0.9) && (x + R0 < x1 + 0.9))) continue; const q = W(x, d); umbrella(q[0], q[1], cv && cv !== cu && k++ & 1 ? cv : cu, null, h + r() * 0.8, R0); } }
    // the railing round them, with a way through before the door; flower boxes along it
    let edge = null; if (rl && set_.length) {
      const c0 = hue(rl[2] || '#1b1c1e'), far = Math.max(...set_.map(q => q[1])) + (tb[1] === 'picnic' ? 1.05 : 0.72), bx = got('boxes'), name = F.sign && F.sign.text; edge = far;
      for (const [e, , sg] of sides) { const Q = set_.filter(t => (t[0] - dm) * sg > 0); if (!Q.length) continue; const out = Math.max(...Q.map(q => (q[0] - dm) * sg)) + 1.2, xa = dm + sg * out, xb = e; let from = null; const N = Math.max(2, Math.round(Math.abs(xa - xb) / 0.5)), ok = Array.from({ length: N + 1 }, (_, i) => free(lerp(xb, xa, i / N) + (i ? 0 : sg * 0.06) - (i === N ? sg * 0.02 : 0), far, 0.05));
        for (let i = 0; i <= N; i++) { if (ok[i] && from === null) from = i; if ((!ok[i] || i === N) && from !== null) { const to = ok[i] ? i : i - 1; if (to > from) { const p = lerp(xb, xa, from / N), q = lerp(xb, xa, to / N); rail(W(p, far), W(q, far), rl[1], c0, name, rl[3] && hue(rl[3])); (o.rails || (o.rails = [])).push([p, q]); solid.push({ box: [Math.min(p, q), -(T + far + 0.05), Math.max(p, q), -(T + far - 0.05), 1 - up], x: 0, y: 0, h: 180, z: 0 }); if (bx) { const n = Math.floor(Math.abs(q - p) / 1.12); for (let j = 0; j < n; j++) { const u = lerp(p, q, (j + 0.5) / n); boxOf(A(u, far + 0.27), bx, r); } } } from = null; } }
        let d = far - 0.06; while (d > 0.2 && free(xa - sg * 0.02, d, 0.05, 1)) d -= 0.2; const in_ = d <= 0.2 ? 0.08 : d + 0.25; if (far - in_ > 0.5) { rail(W(xa, far), W(xa, in_), rl[1], c0, null, rl[3] && hue(rl[3])); solid.push({ box: [xa - 0.05, -(T + far), xa + 0.05, -(T + in_), 1 - up], x: 0, y: 0, h: 180, z: 0 }); } }      // (its short sides, from the outer edge in, as far as nobody walks there)
    }
    // chairs against the wall, all looking at the street
    const ch = got('chairs'); if (ch) for (let k = 0, n = 0; k < 8 && n < ch[3]; k++) for (const [e, end, sg] of sides) { const w = ch[1] === 'garden' ? 0.74 : 0.6, x = e + sg * (0.4 + k * w); if (n >= ch[3] || (end - x) * sg < 0.35 || !free(x, 0.52, 0.32)) continue; n++; take(x, 0.52, 0.3); const B = A(x, 0.56, (r() - 0.5) * 0.12); CHAIR[ch[1]](B, hue(ch[2])); mark('seat', x, 0.56, ch[1] === 'garden' ? 0.4 : 0.46, 180, { table: null, sort: 'chair', at: [x, -(T + 1.1)] }); block(x, 0.52, 0.26, 0.28, 0.85); }
    const be = got('bench'); if (be) for (const [e, , sg] of sides) { const x = e + sg * 1.0; if (free(x - 0.45, 0.42, 0.32) && free(x + 0.45, 0.42, 0.32)) { take(x - 0.45, 0.42, 0.36); take(x + 0.45, 0.42, 0.36); THING.bench(A(x, 0.44), be[1]); block(x, 0.42, 0.76, 0.24, 0.8); for (const u of [-0.42, 0.42]) mark('seat', x + u, 0.46, 0.46, 180, { table: null, sort: 'bench', at: [x + u, -(T + 1.0)] }); break; } }
    // pots: one or two by the door, more of them along the windows
    for (const p of L) if (p[0] === 'pots') {
      const [, c1, shape, what, fl, n] = p, w = shape === 'trough' ? 0.55 : shape === 'stone' ? 0.33 : 0.28, X = []; if (n <= 2) for (const [e, , sg] of [...sides].reverse()) X.push(e + sg * (w + 0.02), e + sg * (w + 0.8)); else for (let k = 0; k < n + 2; k++) for (const [e, , sg] of sides) X.push(e + sg * (w + 0.05 + k * (w * 2 + (n > 4 ? 0.25 : 0.7))));
      let m = 0; const Q = n <= 2 ? [X[0], X[2], X[1], X[3]] : X; for (const x of Q) { if (m >= n) break; const d = (shape === 'trough' ? [0.3, 0.24] : [w + 0.1, w + 0.02]).find(d => shape === 'trough' ? free(x - 0.33, d, 0.2, 1) && free(x + 0.33, d, 0.2, 1) : free(x, d, w * 0.86, 1)); if (!d) continue; m++; take(x, d, w); if (shape === 'trough') { take(x - 0.35, d, 0.2); take(x + 0.35, d, 0.2); } pot(A(x, d), hue(c1), shape, what, fl ? hue(fl) : null, r); block(x, d, shape === 'trough' ? 0.52 : 0.22, 0.2, 0.7); }
    }
    const beside = (w, L2) => { for (const [e, , sg] of sides) for (const d of L2) { const x = e + sg * (w + 0.12); if (free(x, d, w)) { take(x, d, w); block(x, d, w * 0.8, w * 0.8, 0.95); return [x, d, sg]; } } return null; };      // beside the way to the door, as far out as asked for
    const bo = got('board'); if (bo) { const q = beside(0.32, [1.75, 1.45, 1.15, 0.8, 0.5]); if (q) THING.board(A(q[0], q[1], Math.PI / 2 + (r() - 0.5) * 0.3), hue(bo[1]), o); }
    if (got('barrel')) { const q = beside(0.32, [0.42]); if (q) THING.barrel(A(q[0], q[1])); } if (got('keg')) { const q = beside(0.24, [0.36]); if (q) THING.keg(A(q[0], q[1])); } if (got('heater')) { let q = null; for (const [x, d] of set_) for (const e of [-1.35, 1.35]) if (!q && d - 0.42 > awn && free(x + e, d + 0.1, 0.28)) q = [x + e, d + 0.1]; if (q) { take(q[0], q[1], 0.3); THING.heater(A(q[0], q[1])); block(q[0], q[1], 0.2, 0.2, 2); } }
    if (got('forms')) for (const cf of [0x2f3a4a, 0x8a5a4a]) { const q = beside(0.27, [0.45, 1.05]); if (q) THING.form(A(q[0], q[1]), col(cf)); }
    // bushes and grass: along the railing or the outer edge of the tables, else under the windows
    for (const k of ['hedge', 'grass']) if (got(k)) for (const [e, end, sg] of sides) { const d = edge ? edge + 0.36 : set_.length ? null : 0.42; if (d === null) continue; let from = null; const N = Math.floor(Math.abs(end - e) / 0.5); for (let i = 0; i <= N; i++) { const ok = i < N && free(e + sg * (i * 0.5 + 0.3), d, 0.24, 1); if (ok && from === null) from = i; if (!ok && from !== null) { if (i - from > 1) { const p = e + sg * (from * 0.5 + 0.08), q = e + sg * (i * 0.5 + 0.02); (k === 'hedge' ? hedge : grass)(W(p, d), W(q, d), r, edge ? 0.72 : 0.6); solid.push({ box: [Math.min(p, q), -(T + d + 0.25), Math.max(p, q), -(T + d - 0.25), 0.6 - up], x: 0, y: 0, h: 180, z: 0 }); for (let u = from; u < i; u++) take(e + sg * (u * 0.5 + 0.3), d, 0.25); } from = null; } } }
    const ba = got('baskets'); if (ba) for (const sg of [-1, 1]) { const x = dm + sg * (half + 0.45); if (x > x0 && x < x1) { const d = awn ? Math.min(0.8, awn - 0.25) : 0.42, y = awn && o.awn ? Math.max(1.95, o.awn.y - o.awn.drop - 0.62) : 2.12; THING.basket(A(x, d), y, hue(ba[1]), r); M.push({ kind: 'over', x, y: -(T + d), z: y - 0.45, h: 0, r: 0.36 }); if (!awn) { const B = A(x, 0); FINE.as('pmetal').pipe([B(0, y + 0.3, 0.02), B(0, y + 0.56, 0.1), B(0, y + 0.6, 0.42), B(0, y + 0.52, 0.42)], 0.011, black, 5); } } }
    const fg = got('flags'); if (fg) { const n = fg.length - 1, y = Math.min(3.05, Math.max(2.5, (o.top || 2.7) - 0.05)); for (let k = 0; k < n; k++) { const x = lerp(Math.max(x0, span[0]) + 0.35, Math.min(x1, span[1]) - 0.35, n > 1 ? k / (n - 1) : 0); flag(A(x, 0), y, fg[k + 1], r); } }
    // bulbs on strings, from the wall to two thin posts out by the railing
    if (got('bulbs') && awn && o.rails) for (const [p, q] of o.rails) { PAINT.as('wood', 0.6); for (const x of [p, q]) { const v = W(x, edge); PAINT.box(v[0], Y + 1.15, v[1], 0.07, 2.3, 0.07, h, teak); } const a = W(p, edge), b = W(q, edge); string([a[0], Y + 2.26, a[1]], [b[0], Y + 2.26, b[1]], 0.16, 0.42); }      // (where an awning is in the way: along the railing)
    if (got('bulbs') && set_.length && !awn) { const far = edge || Math.max(...set_.map(q => q[1])) + 0.75, a = Math.min(...set_.map(q => q[0])) - 1.1, b = Math.max(...set_.map(q => q[0])) + 1.1, ends = [a, b].filter(x => free(x, far, 0.04, 1)); if (ends.length === 2) { PAINT.as('pmetal'); for (const x of ends) { const q = W(x, far); PAINT.cyl(q[0], Y, q[1], 0.028, 2.85, black); } const line = (p, q) => string(p, q, 0.34, 0.5), B = (x, d, y) => { const q = W(x, d); return [q[0], Y + y, q[1]]; }; line(B(a, 0.05, 3.0), B(a, far, 2.8)); line(B(b, 0.05, 3.0), B(b, far, 2.8)); line(B(a, far, 2.8), B(b, far, 2.8)); line(B(a, 0.05, 3.0), B(b, far, 2.8)); } }
    // where somebody may stand about: beside the door, not in anybody's way
    for (const [e, , sg] of sides) { const x = e + sg * 0.35; if (free(x, 0.55, 0.26, 1)) { mark('idle', x, 0.55, 0, 180, { role: 'stand' }); break; } }
    if (M.length || solid.length) { for (const m of M) if (m.kind === 'idle') m.z = 0; M.solid = solid; o.side = M; }
  }
  // a box of flowers, of raw boards: petunias in two colors
  function boxOf(A, b, r) { if (FLORA.by.box) { for (const u of [-0.5, 0.5]) { const q = A(u, 0, -0.24); ready('box', spot(q[0], q[2], A.ry), 0.78); } return; } PAINT.as('wood', 0.8); for (const y of [0.1, 0.3]) rbox(PAINT, A, 0, y, 0, 1.06, 0.19, 0.3, col(0x9a7a54), 0.008); for (let i = 0; i < 4; i++) { const p = A((i - 1.5) * 0.26, 0, 0); plant('shrub', p[0], 0.34, p[2], 0.15, 0.24, LEAF[i], r() * 6); blossoms(p[0], 0.34, p[2], 0.23, 0.29, hue(b[1 + (b[2] ? i & 1 : 0)]), 26, r); } }
  // The places that nobody can go into have their things before them all the same. What the setting out has to know of a front is made up for them: the name's spot on the wall is the middle of it, and its door
  function shut() {
    const by = new Map(BLD.map(b => [b.id, b])), have = new Set([...OPENINGS, ...NAMELESS].map(o => o.poi)), L = []; for (const p of SHOWN) {
      if (p.lv >= 1 || have.has(p)) continue; const like = PLACES.like(TOWN_ID, p), b = by.get(p.b); if (!b || SQUARE && SQUARE.mute(b) || !(like && like.front && like.front.walk || p.os && TOWN_ID !== 'kirkland')) continue;
      const P = b.P; let best = null; P.forEach((a, i) => { const e = P[(i + 1) % P.length], l = Math.hypot(e[0] - a[0], e[1] - a[1]); if (l < 2.4) return; const dx = (e[0] - a[0]) / l, dz = (e[1] - a[1]) / l, h = (Math.atan2(dz, -dx) / D2R + 360) % 360, s = (p.x - a[0]) * dx + (p.z - a[1]) * dz, d = Math.abs((p.x - a[0]) * dz - (p.z - a[1]) * dx); if (angDiff(h, p.h) < 30 && s > -0.5 && s < l + 0.5 && d < 1.5 && (!best || d < best.d)) best = { i, s: clamp(s, 0.6, l - 0.6), h, d, a, dx, dz }; });
      if (!best) continue; const { i, s, h, a, dx, dz } = best; L.push({ id: p.name + '@' + Math.round(p.x) + ',' + Math.round(p.z), poi: p, like, b, i, s, h, hw: 2.4, x: a[0] + dx * s, z: a[1] + dz * s, up: CURB + 0.02, top: 3, room: { front: { door: [-0.5, 0.5], wall: 0.24 } } });
    } return L;
  }
  return { set, shut, lane, green, marks: p => p && p.o && p.o.side || null, chair: () => null };
})();
// before some of the shops that nobody goes into (NAMELESS) a pair of pots or a bench, by chance, always the same
for (const o of NAMELESS) {
  const F = o.like.front || {}; if (F.walk) continue; const h = hashStr(o.id + 'set'), of = (k, L) => L[Math.floor(hashStr(o.id + k) * L.length)]; if (h > 0.34) continue;
  const pots = n => ['pots', of('c', ['#2a2c2e', '#7a4a34', '#b9b2a4', '#3a4a52', '#4a4038']), of('s', ['tall', 'box', 'clay', 'bowl', 'low']), of('p', ['cone', 'ball', 'shrub', 'grass', 'fern', 'flowers']), of('f', ['#c8389a', '#d8402f', '#e8b23a', '#f3f0ea']), n];
  o.like = { front: { ...F, walk: h < 0.19 ? [pots(2)] : h < 0.28 ? [['bench', of('b', ['plank', 'iron', 'slat'])]] : [['bench', of('b', ['plank', 'iron', 'slat'])], pots(1)] } };
}
for (const o of [...OPENINGS, ...NAMELESS, ...SIDEWALK.shut()]) { if (long()) yield; try { SIDEWALK.set(o); } catch (e) { console.error(e); } }
if (TOWN_ID === 'kirkland') SIDEWALK.lane('Park Ln', 11);
