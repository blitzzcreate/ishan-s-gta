// =====================================================================================
// The country between the stations, as it is seen from the train: from one covered stretch to the next the two tracks of the 2 Line run beside SR 520,
// under the bridge of NE 40th St. On the way to Bellevue the freeway is on the right, with its traffic, its ramps and the woods behind them; on the way
// to Redmond the same land is ridden through from the other end, and then the right-hand window looks over the second track at the bicycle trail, the
// lawns and the offices beyond. It lies far from both towns and is shown only while the train is in it (88_ride.js, which also builds the covered
// stretches at its ends). All of it is for show.
//   COUNTRY.make() builds it (G is null until then); show(on); at(s) -> { x, y, z, h }: the track in the meters of G, s from 0 to len the way the
//   train goes, y the top of the rails, h radians; update(dt, t): the traffic, and what of it is drawn
//   In here s: meters along the track toward Bellevue, d: meters to the right of it (g: to the left), up: above the top of the rails
// =====================================================================================
const COUNTRY = (() => {
  if (!SR520) return null; const { sm, row, Field, kit, done, face, panels, CONC, PALE, DARK, STEEL } = SR520, K = ROADKIT, F = FLORA.by;
  const LEN = 190, PAIR = -5.6, LOW = -1.6, ROAD = 21.5, RIM = 37.6, ST = 104, TOP = 7.8, LID = 8.4;      // the length of the ride; the other track; how low the freeway lies, its middle and its far edge; where the street crosses, and how high; how high the land lies over the covered stretches
  // ----------------------------------------------------------------------------- the line: straight at both ends, a wide bend to the right between them, and farther out, where only the freeway goes on, it bends away behind the woods
  const S0 = -460, N = 1120, X = new Float64Array(N + 1), Z = new Float64Array(N + 1), A = new Float64Array(N + 1);
  {
    const bend = s => (sm(28, 60, s) - sm(130, 162, s)) / 1250 + (sm(225, 300, s) - sm(560, 640, s)) / 400 + (1 - sm(-130, -50, s)) / 800, o = -S0; A[o] = 235 * D2R;
    for (let i = o; i < N; i++) { A[i + 1] = A[i] + bend(i + 0.5 + S0); const a = (A[i] + A[i + 1]) / 2; X[i + 1] = X[i] + Math.sin(a); Z[i + 1] = Z[i] + Math.cos(a); }
    for (let i = o; i > 0; i--) { A[i - 1] = A[i] - bend(i - 0.5 + S0); const a = (A[i] + A[i - 1]) / 2; X[i - 1] = X[i] - Math.sin(a); Z[i - 1] = Z[i] - Math.cos(a); }
  }
  const read = (T, s) => { const u = clamp(s - S0, 0, N - 1e-6), i = Math.floor(u); return T[i] + (T[i + 1] - T[i]) * (u - i); }, hd = s => read(A, s);
  const pt = (s, d, up = 0) => { const a = hd(s); return [read(X, s) + Math.cos(a) * d, up, read(Z, s) - Math.sin(a) * d]; }, of = (v, s) => typeof v === 'function' ? v(s) : v;
  const line = (s0, s1, d, up, step = 4) => { const n = Math.max(1, Math.round((s1 - s0) / step)), P = []; for (let i = 0; i <= n; i++) { const s = s0 + (s1 - s0) * i / n; P.push(pt(s, of(d, s), of(up, s))); } return P; };
  let back = false, made = null, k = null; const ticks = [];
  const at = s => { const u = back ? LEN - s : s, p = pt(u, 0); return { x: p[0], y: 0, z: p[2], h: hd(u) + (back ? Math.PI : 0) }; };

  const flat = new Map(), paved = (line, o) => K.band(k.G, line, o).forEach((m, i) => { if (!m) return; m.castShadow = false; const of = i ? m.material : 'deck'; if (flat.has(of)) flat.get(of).push(m); else flat.set(of, [m]); });      // (the roads are of one asphalt, all of them)
  // One mesh of several that are made of the same stuff: each of them is a trip to the graphics card
  function join([m, ...more]) {
    if (!more.length) return; const A = [m, ...more].map(q => q.geometry), one = A[1].attributes.position === A[0].attributes.position, g = new THREE.BufferGeometry(), ix = []; let n = 0; for (const a of A) { for (const i of a.index.array) ix.push(i + n); if (!one) n += a.attributes.position.count; }
    for (const name in A[0].attributes) { const a = A[0].attributes[name]; if (one) { g.setAttribute(name, a); continue; } const v = new Float32Array(n * a.itemSize); let at = 0; for (const q of A) { v.set(q.attributes[name].array, at); at += q.attributes[name].array.length; } g.setAttribute(name, new THREE.BufferAttribute(v, a.itemSize)); }
    g.setIndex(ix); m.geometry = g; for (const q of more) q.parent.remove(q);
  }

  // ----------------------------------------------------------------------------- how high the land lies
  const far = s => Math.abs(s - ST), rc = s => 41.5 + 16.5 * sm(196, 36, far(s)), ry = s => LOW + (TOP - LOW) * sm(194, 14, far(s));      // the ramps: their middle, and how high they are there
  const rough = (s, d, w = 0.0137) => TX.at(s * w + 0.3, d * w + 0.1, 0) - 0.5, fill = s => Math.max(0, far(s) - 8.4) / 1.85;
  const BROW = [[-999, 1], [18, 1], [21, 0.678], [44.5, 0], [999, 0]], brow = s => row(BROW, Math.min(s, LEN - s))[1];      // 1 over the covered stretches; beside their mouths the land is a little lower than the walls there
  const street = d => d < -18 ? Math.max(TOP + 0.055 * (d + 18), 1.2 + 0.05 * Math.max(0, -d - 150)) : d > 40 ? TOP + 0.028 * (d - 40) : TOP;
  const along = (y, s, d) => { const m = street(d) - 0.1, f = fill(s); return clamp(y, m - f, m + f); };      // (the street lies on a bank, and farther on in a cut)
  function right(s, d) {
    const a = rc(s) - 4.0, b = rc(s) + 4.6, w = a - RIM, y0 = LOW - 0.10, y1 = ry(s) - 0.10; let y;
    if (d < a) { const t = w < 0.3 ? 0 : (d - RIM) / w; y = y0 - 0.4 * clamp(w / 9, 0, 1) * sm(0, 0.10, t) * sm(0.34, 0.12, t) + (y1 - y0) * sm(0.08, 0.98, t); }
    else if (d < b) y = y1;
    else { const e = d - b, top = LOW + 7.6 + 4.5 * sm(24, 80, e) + 44 * sm(70, 330, e) * (1 + 1.1 * rough(s, d, 0.0031)) + 3.2 * rough(s, d) * sm(8, 26, e); y = lerp(y1, top, sm(0.5, 24, e)); }
    return d > RIM + 1.9 ? along(y, s, d) : y;
  }
  const TRAIL = s => 14 + 15 * (sm(74, 34, s) + sm(LEN - 58, LEN - 32, s));      // the bicycle trail goes round the banks at the ends
  function lawn(s, g) {
    let y = -0.62 - 0.36 * sm(9.6, 10.6, g) * sm(12.2, 11.2, g) + 0.18 * sm(11.4, 12.3, g) + 1.75 * sm(17.5, 32, g) + 0.9 * rough(s, g) * (sm(17, 23, g) - sm(27, 32, g) * sm(48, 43, g)) + 30 * sm(135, 360, g) * (1 + rough(s, g, 0.0031));
    if (g > 18.95) y = along(y, s, -g); const b = brow(s); return b > 0 ? Math.max(y, lerp(y, LID + 1.2 * rough(s, g, 0.03), b * sm(36, 11, g))) : y;
  }
  const left = (s, g) => { const e = Math.abs(g - TRAIL(s)); return e < 3.4 ? lerp(lawn(s, g), lawn(s, TRAIL(s)), sm(3.4, 2.1, e)) : lawn(s, g); };
  const land = (s, d) => d > 0 ? right(s, d) : left(s, -d), on = (s, d, up = 0) => pt(s, d, land(s, d) + up);

  // ----------------------------------------------------------------------------- the ground
  const CAMPUS = [], taken = [];      // what is built upon: [s, d, half as long, half as wide]; and where no tree comes: the same
  const wood = (s, d) => { const g = -d; return d > 0 ? sm(5, 12, d - rc(s) - 4.6) * (1 - sm(24, 12, far(s)) * sm(150, 110, d)) : Math.max(sm(118, 140, g), brow(s) * sm(9, 12, g) * sm(34, 26, g) * 0.8); };
  function ground() {
    const S = []; for (let s = -400; s < 640; s += s > 50 && s < 158 ? 3 : s > -40 && s < 250 ? 5 : 11) S.push(s); const RT = [0, 0.05, 0.13, 0.23, 0.35, 0.49, 0.63, 0.77, 0.89, 1], RW = [-0.3, 0.3, 1.0, 1.88], RE = [0, 0.6, 1.8, 3.6, 6, 9, 12.5, 17, 22, 28, 36, 46, 58, 74, 95, 122, 155, 195, 245, 300], LG = [8.9, 9.6, 10.3, 11, 11.7, 12.4, 14, 15.8, 17, 18.93, 18.97, 20.5, 23, 26, 29.5, 33, 37, 42, 48, 56, 66, 78, 92, 108, 125, 145, 170, 200, 240, 290, 350];
    const R = new Field(), L = R, M = R, cell = (s, d, gravel, dry) => [...on(s, d), wood(s, d), gravel, dry];
    R.add(S.map(s => { const a = rc(s) - 4.0, w = Math.max(0, a - RIM), b = a + 8.6; return RW.map(e => cell(s, RIM + Math.min(w, e), sm(1.5, 0.3, e), 0.5)).concat(RT.map(t => cell(s, RIM + (w < 1.92 ? w : lerp(1.92, w, t)), 0, 0.5))).concat(RE.map((e, i) => cell(s, b + e, i < 2 ? 0.6 : 0, 0.3))); }));
    L.add(S.map(s => LG.map(g => cell(s, -(g + (TRAIL(s) - 14) * clamp((g - 9.6) / 2.8, 0, 1) * clamp((48 - g) / 31, 0, 1)), sm(10.2, 9.3, g) * sm(0.05, 0, brow(s)), 0.2 + 0.5 * sm(20, 10, g)))));
    // the bed of the two tracks, and the strip between them and the freeway: gravel; over the covered stretches grass
    const T = []; for (let s = 18; s <= LEN - 18; s += 4) T.push(s); const bed = [[-9.0, -0.62], [-8.1, -0.30], [-7.7, -0.19], [-3.5, -0.19], [-2.8, -0.28], [-2.1, -0.19], [2.1, -0.19], [2.45, -0.26], [3.15, -0.62], [5.3, -0.62]]; M.add(T.map(s => bed.map((q, i) => { const b = brow(s), g = i < 8 ? 1 : sm(0.06, 0, b); return [...pt(s, q[0], i > 7 ? lerp(q[1], LID, b) : q[1]), 0, i < 9 ? g : 0.62 * g, 0.5]; })));
    for (const [a, b] of [[-400, 21.4], [LEN - 21.4, 636]]) { const Q = S.filter(s => s > a && s < b); if (a > 0) Q.unshift(a); else Q.push(b); M.add(Q.map(s => [-9, -5, -1, 3, 5.3].map(d => [...pt(s, d, LID + (d < 5 ? 0.9 * rough(s, d, 0.04) : -0.2)), 0.35, 0, 0.3]))); }
    R.mesh(k.G, false);
  }

  // ----------------------------------------------------------------------------- the railway: rails on ties of concrete, masts beside each track with the wire on their arms, a duct for cables, a wall toward the freeway
  function railway(q) {
    const S = q.S, D = q.D, base = line(-8, LEN + 8, 0, 0, 4), box = (b, s, d, y, w, h, l, c, dh = 0) => { const p = pt(s, d, y); b.box(p[0], p[1], p[2], w, h, l, hd(s) + dh, c); }, W0 = 42, head = col(0xb7babc), web = col(0x5d4436), tie = col(0xa39e94);
    for (const d of [0, PAIR]) {
      S.as('conc'); for (let s = 12; s < LEN - 11; s += 0.75) box(S, s, d, -0.225, 2.5, 0.10, 0.25, tie);
      for (const g of [-0.7175, 0.7175]) { S.as('paint', 0.8); K.sweep(S, base, [[g - 0.07, -0.172], [g - 0.012, -0.14], [g - 0.012, -0.045], [g - 0.036, -0.035], [g - 0.036, -0.006]], web, { d, from: 20, to: LEN - 4 }); K.sweep(S, base, [[g + 0.036, -0.006], [g + 0.036, -0.035], [g + 0.012, -0.045], [g + 0.012, -0.14], [g + 0.07, -0.172]], web, { d, from: 20, to: LEN - 4 }); S.as('steel', 0.22); K.sweep(S, base, [[g - 0.036, -0.006], [g - 0.026, 0], [g + 0.026, 0], [g + 0.036, -0.006]], head, { d, from: 20, to: LEN - 4 }); }
    }
    D.as('rubber'); for (let s = 19; s < LEN - 18; s += 0.75) for (const g of [-0.7175, 0.7175]) box(D, s, PAIR + g, -0.155, 0.34, 0.035, 0.16, DARK);
    // the mouths of its own covered stretches beside the player's, and the walls that hold the banks back from it
    for (const [s, w] of [[21.4, 1], [LEN - 21.4, -1]]) {
      S.as('conc'); const T = line(s, s - w * 26, 0, 0, 4), dark = col(0x57544d); K.sweep(S, w > 0 ? T.slice().reverse() : T, [[-3.2, -0.3], [-3.2, 6.1], [-8.3, 6.1], [-8.3, -0.3]], dark); box(S, s - w * 25.9, -5.75, 2.9, 5.4, 6.8, 0.2, col(0x050505));
      box(S, s - w * 0.3, -8.62, 4.0, 0.66, 9.4, 0.7, CONC); box(S, s - w * 0.3, -2.98, 4.0, 0.46, 9.4, 0.7, CONC); box(S, s - w * 0.3, -5.8, 7.4, 6.3, 2.6, 0.7, CONC); box(S, s - w * 0.26, -5.8, 8.78, 6.5, 0.24, 0.9, PALE);
      const T2 = line(s, s + w * 23, 0, 0, 3), T3 = w > 0 ? T2 : T2.slice().reverse(), s3 = Math.min(s, s + w * 23), up = u => -0.24 + 9.02 * brow(u + s3); K.sweep(S, T3, [[-0.34, -9], [-0.34, 0], [0, 0], [0, -9]], CONC, { d: -8.62, most: 3, up, ends: true }); K.sweep(S, T3, [[-0.42, -0.1], [-0.42, 0.08], [0.06, 0.08], [0.06, -0.1]], PALE, { d: -8.62, most: 3, loop: true, up, ends: true });
    }
    // the wires
    const wy = 5.3, gray = col(0x59636a), dark = col(0x25282c), W = K.kit(k).W, MASTS = [[50, 86, 122], [36, 68, 118, 150]];
    [[0, 3.05, -1], [PAIR, PAIR - 3.05, 1]].forEach(([d, m, way], i) => {
      for (const s of MASTS[i]) {
        const p = pt(s, m), h = hd(s), P = (a, y) => pt(s, m + way * a, y); S.as('conc'); S.rbox(p[0], -0.62, p[2], 0.72, 0.62, 0.72, h, CONC, 0.03); S.as('pmetal', 0.42); S.rbox(p[0], -0.28, p[2], 0.44, 0.06, 0.44, h, dark, 0.012); S.turn(p[0], 0, p[2], [[0.15, -0.26], [0.14, 0.1], [0.085, wy + 1.75], [0.05, wy + 1.80], [0, wy + 1.80]], gray, 12);
        const e = 3.05; W.wire([P(0.10, wy + 0.42), P(e - 0.05, wy + 1.10)], 0.030, gray, 6, 0.35); W.wire([P(0.10, wy + 1.55), P(e + 0.12, wy + 1.13)], 0.022, gray, 6, 0.35); W.wire([P(0.12, wy + 0.50), P(e - 0.42, wy + 0.30), P(e, wy + 0.03)], 0.018, gray, 5, 0.35); D.as('gloss', 0.3); for (const y of [0.42, 1.55]) { const c = P(0.26, wy + y + (y < 1 ? 0.10 : -0.045)); D.sph(c[0], c[1], c[2], 0.06, col(0x6b2b22)); }
      }
      const U = MASTS[i], sag = s => { let a = 0, b = LEN; for (const u of U) { if (u <= s) a = Math.max(a, u); else b = Math.min(b, u); } const t = (s - a) / (b - a); return 1.114 - 3.2 * t * (1 - t) * Math.min(1, (b - a) / 42) * (b - a) / 42; }; W.wire(line(20, LEN - 20, d, wy + 0.015, 10), 0.016, dark); W.wire(line(20, LEN - 20, d, s => wy + sag(s), 5), 0.014, dark); for (let s = 25; s < LEN - 22; s += 6) W.wire([pt(s, d, wy), pt(s, d, wy + sag(s))], 0.006, dark);
    });
    // beside them: a duct with lids, a signal, cabinets, the wall that keeps cars and trains apart
    S.as('conc'); for (let s = 24; s < LEN - 24; s += 1.0) if (brow(s) < 0.02) S.rbox(...pt(s, 4.15, -0.56), 0.46, 0.14, 0.975, hd(s), hashStr('lid' + s) < 0.5 ? CONC : PALE, 0.012);
    K.sweep(S.as('conc'), line(0, LEN, 0, 0, 4), [[5.24, -2.6], [5.24, 0.30], [5.19, 0.32], [5.19, 0.44], [5.65, 0.44], [5.65, 0.32], [5.60, 0.30], [5.60, -2.6]], CONC, { from: W0, to: LEN - W0 });
    for (const [a, b] of [[0, W0], [LEN - W0, LEN]]) { K.sweep(S, line(0, LEN, 0, 0, 3), [[5.24, -13], [5.24, 0.30], [5.60, 0.30], [5.60, -13]], CONC, { from: a, to: b, most: 3, up: s => Math.max(0.12, -0.32 + 9.02 * brow(s)) }); K.sweep(S, line(0, LEN, 0, 0, 3), [[5.14, 0.28], [5.14, 0.46], [5.70, 0.46], [5.70, 0.28]], PALE, { from: a, to: b, most: 3, loop: true, ends: true, up: s => Math.max(0.12, -0.32 + 9.02 * brow(s)) }); }
    for (const [a, b] of [[-330, 0], [LEN, 618]]) { for (let s = a; s < b; s += 4) { const A = pt(s, 5.6), B = pt(Math.min(b, s + 4), 5.6); face(q, [A[0], A[2]], [B[0], B[2]], LOW - 0.3, LID + 0.35, LID + 0.35, Math.floor(s / 4) % 3 === 1); } K.sweep(S, line(a, b, 0, 0, 6), [[5.10, 0], [5.10, 0.22], [5.72, 0.22], [5.72, 0]], PALE, { loop: true, up: LID + 0.3 }); }
    for (let s = W0 + 3; s < LEN - W0; s += 6) box(S, s, 5.42, 0.37, 0.475, 0.16, 0.025, DARK); D.as('pmetal'); const top = () => 0.44; for (let s = W0 + 0.4; s <= LEN - W0; s += 2.7) { const p = pt(s, 5.42, top(s)); D.box(p[0], p[1] + 0.26, p[2], 0.045, 0.54, 0.07, hd(s), STEEL); } for (const y of [0.28, 0.52]) D.pipe(line(W0 + 0.4, LEN - W0 - 0.4, 5.42, top() + y, 5.4), y > 0.4 ? 0.026 : 0.018, STEEL, 6);
    for (const [s, d, w, h, l, c] of [[71, 4.35, 0.62, 1.45, 1.1, 0x9aa39b], [72.4, 4.35, 0.62, 1.15, 0.8, 0x8c9590], [128, -9.3, 0.62, 1.5, 1.2, 0x9aa39b]]) { box(S.as('conc'), s, d, -0.56, w + 0.3, 0.2, l + 0.3, CONC); const p = pt(s, d, -0.46 + h / 2); S.as('paint', 0.5).rbox(p[0], p[1], p[2], w, h, l, hd(s), col(c), 0.03); box(D.as('pmetal'), s, d - w / 2 - 0.006, -0.46 + h * 0.5, 0.012, h * 0.86, 0.015, DARK); }
    { const p = pt(76.5, 3.6, -0.6), h = hd(76.5); S.as('pmetal').cyl(p[0], p[1], p[2], 0.055, 3.5, gray); S.rbox(p[0], p[1] + 3.35, p[2], 0.30, 0.95, 0.20, h, dark, 0.04); for (const [y, c] of [[3.62, 0x3a0a08], [3.35, 0x3a2c06], [3.08, 0x18ff70]]) { const f = pt(76.38, 3.6, y - 0.6); q.E.add(G.cyl, mtx(f[0], f[1], f[2], h, 0.075, 0.03, 0.075, Math.PI / 2), col(c)); } }
    // a fence of mesh between the tracks and the trail
    const P = (s, h) => pt(s, -9.45, -0.66 + h); for (let s = 44; s <= LEN - 44; s += 3) D.cyl(...P(s, 0), 0.03, 1.55, STEEL); for (let s = 44; s < LEN - 44; s += 6) { const e = Math.min(LEN - 44, s + 6); q.V.as('mesh').quad(P(s, 0.05), P(e, 0.05), P(e, 1.5), P(s, 1.5), STEEL); } D.pipe(line(44, LEN - 44, -9.45, 0.86, 6), 0.021, STEEL, 5);
  }

  // ----------------------------------------------------------------------------- the freeway: three lanes each way, a barrier between them with lamps on it, ramps on the far side, signs, traffic
  const HW = line(-330, 618, ROAD, LOW), hs = s => { const w = K.way(HW), u = clamp((s + 330) / 948 * (HW.length - 1), 0, HW.length - 1.001), i = Math.floor(u); return w.S[i] + (w.S[i + 1] - w.S[i]) * (u - i); };
  function freeway() {
    const G = k.G, dash = [3.05, 9.15], marks = []; for (const g of [-1, 1]) { marks.push({ d: 2.3 * g, w: 0.15, c: 'yellow' }, { d: 13.1 * g, w: 0.15 }, { d: 9.5 * g, w: 0.12, dash }); for (const e of [5.76, 6.04]) marks.push({ d: e * g, w: 0.10 }); }
    paved(HW, { left: ROAD - 5.6, right: RIM - ROAD, surf: 'asphalt', marks, wear: [4.1, 7.7, 11.3, -4.1, -7.7, -11.3] }); K.wall(k, HW, { kind: 'single', joint: 7.3 });
    const off = line(-330, 96.8, rc, s => ry(s) + 0.02), up = line(111.2, 618, rc, s => ry(s) + 0.02), edge = [{ d: -2.05, w: 0.12, c: 'yellow' }, { d: 2.2, w: 0.12 }]; for (const R of [off, up]) { paved(R, { left: 3.9, right: 4.2, surf: 'asphalt', marks: edge, wear: [0] }); }
    const W = K.way(off); K.rail(k, K.beside(off, 4.0), { from: 262, to: W.len - 14, ends: ['turn', 'turn'] }); K.rail(k, K.beside(off, -3.75), { from: 318, to: W.len - 16, side: -1, ends: ['turn', 'turn'] }); K.rail(k, K.beside(up, -3.75), { from: 12, to: 112, side: -1, ends: ['turn', 'turn'] });
    for (const s of [-216, -172, -128, -84, -40, 4, 48, 84, 130, 174, 218, 262, 306, 350, 394, 438]) { const p = pt(s, ROAD, LOW + 1.05); K.lamp(k, p[0], p[1], p[2], hd(s) / D2R + 90, { two: true, H: 11.2, arm: 3.1, pool: -1.03 }); for (const d of [-9, 9]) { const g = pt(s, ROAD + d, LOW + 0.04); K.kit(k).pools.push([g[0], g[1], g[2], hd(s) / D2R, 16, 26]); } }
    for (const s of [-30, 14, 58, 150, 196, 240]) { const p = pt(s, rc(s) + 4.9, ry(s) - 0.1); K.lamp(k, p[0], p[1], p[2], hd(s) / D2R - 90, { H: 9, pool: 0.1 }); }
    // green signs; those that say 520 are the very ones of the road into Bellevue (88_roadway.js), and take no room on the sheet of signs
    const a = K.art, dots = 48; K.gantry(k, HW, hs(66), { a: 0, b: 15.0, room: 5.7, up: 0.0, boards: [{ art: a.guide([[{ sr: 520, s: 56 }, { t: 'WEST', cap: 30 }], { t: 'Seattle', cap: 36 }, { a: 180, s: 40 }], 3.4, 2.5), d: 5.9, dir: 1 }, { art: a.guide(['148th Ave NE', { t: '1/2 MILE', cap: 25 }], 4.1, 1.7, { dots }), d: 11.4, dir: 1 }] });
    K.gantry(k, HW, hs(152), { a: 0, b: -14.6, room: 5.7, boards: [{ art: a.guide([[{ sr: 520, s: 56 }, { t: 'EAST', cap: 30 }], { t: 'Redmond', cap: 36 }], 3.4, 2.0), d: -5.9, dir: -1 }, { art: a.guide(['NE 51st St', { t: '3/4 MILE', cap: 25 }], 3.7, 1.7, { dots }), d: -11.0, dir: -1 }] });
    K.gantry(k, HW, hs(322), { a: 0, b: 21.5, room: 5.7, boards: [{ art: a.guide([[{ i: 405, s: 62 }], 'Bellevue', 'Everett'], 3.9, 2.7, { dots }), d: 10.6, dir: 1 }, { art: a.guide([[{ sr: 520, s: 62 }, { t: 'WEST', cap: 27 }], 'Seattle'], 3.9, 2.0, { dots }), d: 5.2, dir: 1 }] });
    K.post(k, HW, hs(118), 14.9, 1, a.speed(50), { up: 0 }); K.post(k, HW, hs(40), 14.9, 1, a.guide([[{ t: 'EXIT', cap: 24 }, { a: 45, s: 44 }]], 1.7, 1.2, { dots }), { up: 0, posts: 2 });
    K.flow(k, HW, { lanes: [4.1, 7.7, 11.3], v: 28, gap: 41, seed: 3 }); K.flow(k, HW, { lanes: [-4.1, -7.7, -11.3], v: 28, gap: 47, seed: 8 }); K.flow(k, line(-330, 618, rc, s => ry(s) + 0.02), { lanes: [0.05], v: 15.5, gap: 74, seed: 5 });
  }

  // ----------------------------------------------------------------------------- the bridge of NE 40th St: girders on two rows of columns, walls at its ends that come down with the banks, a fence along its edges, lamps under it
  const GIRDER = [[-0.29, 0], [0.29, 0], [0.29, -0.10], [0.09, -0.20], [0.09, -0.86], [0.30, -0.98], [0.30, -1.12], [-0.30, -1.12], [-0.30, -0.98], [-0.09, -0.86], [-0.09, -0.20], [-0.29, -0.10]];
  function bridge(q) {
    const S = q.S, D = q.D, a = -18.9, b = RIM + 1.9, half = 5.2, l = 7.4, cross = (d0, d1, step = 4) => { const n = Math.max(1, Math.round((d1 - d0) / step)), P = []; for (let i = 0; i <= n; i++) { const d = lerp(d0, d1, i / n); P.push(pt(ST, d, street(d))); } return P; }, B = cross(a, b), all = cross(-170, 190), h = hd(ST);
    paved(all, { left: half, right: half, surf: 'asphalt', marks: [{ d: -0.14, w: 0.11, c: 'yellow' }, { d: 0.14, w: 0.11, c: 'yellow' }, { d: 3.7, w: 0.11 }, { d: -3.7, w: 0.11 }], wear: [1.9, -1.9] });
    K.sweep(S.as('conc'), B, [[-l, -0.34], [-l, 0.15], [-half - 0.02, 0.15], [-half, 0.10], [-half, -0.05], [half, -0.05], [half, 0.10], [half + 0.02, 0.15], [l, 0.15], [l, -0.34]], PALE, { loop: true, ends: true });
    for (const g of [-1, 1]) for (const [d0, d1] of [[-170, a], [b, 53.5], [63, 190]]) K.sweep(S, cross(d0, d1), [[half, -0.05], [half, 0.10], [half + 0.02, 0.15], [l - 0.2, 0.15], [l - 0.1, -0.3]], PALE, { side: g, ends: true });
    const n = 7, L = K.way(B).len; for (let i = 0; i < n; i++) K.sweep(S, B, GIRDER, CONC, { loop: true, from: 0.6, to: L - 0.6, d: -l + 0.7 + (2 * l - 1.4) * i / (n - 1), up: -0.34 });
    // what it stands on
    const bent = (d, foot) => { const top = TOP - 1.46, c = pt(ST, d, top - 0.55); S.as('conc').rbox(c[0], c[1], c[2], 1.15, 1.08, 2 * l - 0.5, h, CONC, 0.06); for (const u of [-5.2, 0, 5.2]) { const p = pt(ST, d); S.turn(p[0] + Math.sin(h) * u, foot, p[2] + Math.cos(h) * u, [[0.48, 0], [0.48, top - 1.05 - foot]], CONC, 20); } }; bent(4.55, -0.9); bent(ROAD, LOW - 0.3);
    for (const [d, g] of [[a, 1], [b, -1]]) {      // g: which way it looks: to the right or to the left of the track
      const w = pt(ST, d - g * 0.48, (TOP - 2) / 2); S.as('conc').rbox(w[0], w[1], w[2], 0.9, TOP + 1.6, 2 * l + 0.6, h, CONC, 0.04); const low = d < 0 ? -1.2 : LOW - 0.4, wall = (v0, v1, y0, y1) => { const at = v => { const A = pt(ST + v, d + g * 0.02); return [A[0], A[2]]; }; if (g > 0) face(q, at(v0), at(v1), low, y0, y1, false, 0); else face(q, at(v1), at(v0), low, y1, y0, false, 0); };
      const hi = v => Math.abs(v) < l + 0.4 ? TOP - 1.42 : Math.max(low + 1.5, TOP + 0.55 - Math.max(0, Math.abs(v) - 8.4) / 1.85); for (let v = -24; v < 24; v += 4) wall(v, v + 4, hi(v + 0.01), hi(v + 3.99));
      for (const s of [-1, 1]) { const P = [8, 12, 16, 20, 24].map(v => { const A = pt(ST + v * s, d - g * 0.10); return [A[0], hi(v) + 0.05, A[2]]; }); K.sweep(S.as('conc'), P, [[-0.24, -0.1], [-0.24, 0.10], [0.24, 0.10], [0.24, -0.1]], PALE, { loop: true, ends: true }); const c = pt(ST + s * (l + 0.55), d - g * 0.35); S.rbox(c[0], (TOP + low) / 2 + 0.6, c[2], 0.95, TOP - low + 1.2, 0.6, h, CONC, 0.05); }
    }
    // its edges
    for (const s of [-1, 1]) {
      K.sweep(S.as('conc'), B, [[-0.26, 0.10], [-0.26, 0.96], [0, 0.96], [0, -0.42], [-0.26, -0.42]], CONC, { d: s * l, side: s, ends: true }); K.sweep(S, B, [[-0.31, 0.95], [-0.31, 1.05], [0.06, 1.05], [0.06, 0.95]], PALE, { d: s * l, side: s, ends: true, loop: true });
      const m = Math.ceil(L / 4), P = i => K.spot(B, L * i / m, s * (l + 0.02)); for (let i = 0; i < m; i++) { const u = P(i), v = P(i + 1), e = s > 0 ? [[u[0], u[2]], [v[0], v[2]]] : [[v[0], v[2]], [u[0], u[2]]]; face(q, e[0], e[1], TOP - 0.44, TOP + 0.95, TOP + 0.95, i % 3 === 1); }
      const M = Math.round(L / 3), Q = (i, y) => K.spot(B, L * i / M, s * (l - 0.13), y).slice(0, 3); for (let i = 0; i <= M; i++) { const p = Q(i, 1.05); D.as('pmetal').cyl(p[0], p[1], p[2], 0.028, 1.22, STEEL); } q.V.as('mesh').quad(Q(0, 1.06), Q(M, 1.06), Q(M, 2.24), Q(0, 2.24), STEEL); D.pipe([Q(0, 2.26), Q(M, 2.26)], 0.024, STEEL, 5);
      for (const d of [-13.8, 0.6, 11, 15.4, 27.6, 32]) { const p = pt(ST, d, TOP - 1.56), x = p[0] + Math.sin(h) * s * 4.7, z = p[2] + Math.cos(h) * s * 4.7; D.as('pmetal', 0.4).rbox(x, p[1], z, 0.34, 0.16, 0.5, h, DARK, 0.03); q.E.box(x, p[1] - 0.09, z, 0.26, 0.025, 0.42, h, col(0xffe9c4)); if (s > 0) K.kit(k).pools.push([p[0], (d < -9 ? left(ST, 14) : d < 5 ? -0.17 : LOW) + 0.07, p[2], h / D2R, 6.5, 11]); }
    }
    { const p = K.board && pt(ST, 27, TOP - 0.18), f = hd(ST); K.board(k, p[0] - Math.sin(f) * (l + 0.12), p[1], p[2] - Math.cos(f) * (l + 0.12), f / D2R + 180, K.art.blade('NE 40th St'), { w: 3.4, bare: true }); }
    // where the ramps meet the street: signals on long arms
    for (const [s, d, g] of [[ST - 8.6, 53, 1], [ST + 8.6, 63.4, -1]]) { const p = pt(s, d, TOP + 0.05), E = (u, y) => pt(s, d + g * u, TOP + y); S.as('pmetal').turn(p[0], p[1], p[2], [[0.17, 0], [0.15, 0.1], [0.10, 6.3], [0, 6.35]], col(0x59636a), 12); D.as('pmetal').pipe([E(0, 5.9), E(3, 6.15), E(8.6, 6.3)], [0.09, 0.075, 0.05], col(0x59636a), 8); for (const u of [4.4, 8.1]) { const c = E(u, 5.75); S.as('pmetal').rbox(c[0], c[1], c[2], 0.34, 1.02, 0.24, h, col(0x1b1d1f), 0.03); for (const [y, t] of [[0.32, 0x2c0806], [0, 0x2c2206], [-0.32, 0x20ff88]]) for (const e of [-1, 1]) q.E.add(G.cyl, mtx(c[0] + Math.sin(h) * 0.125 * e, c[1] + y, c[2] + Math.cos(h) * 0.125 * e, h, 0.10, 0.02, 0.10, Math.PI / 2), col(t)); } }
    K.flow(k, all, { lanes: [1.9, -1.9], v: 11.5, gap: 62, seed: 40 }); taken.push([ST, -60, 9, 46], [ST, 110, 9, 70]);
  }

  // ----------------------------------------------------------------------------- offices: bands of windows between panels, a ground floor of glass, a stair tower, on the roof a screen before the machines
  function office(q, W, s0, s1, d0, d1, floors, tint, seed) {
    const r = mulberry(seed), n = FACADE.names, y0 = land((s0 + s1) / 2, (d0 + d1) / 2) + 0.12, H = 4.05, top = y0 + H * floors, S = q.S, D = q.D, wall = col(tint), mid = (s0 + s1) / 2, h0 = hd(mid), o0 = pt(mid, 0), Q = (s, d, y = 0) => [o0[0] + Math.sin(h0) * (s - mid) + Math.cos(h0) * d, y, o0[2] + Math.cos(h0) * (s - mid) - Math.sin(h0) * d], P = (s, d) => { const p = Q(s, d); return [p[0], p[2]]; }; CAMPUS.push([mid, (d0 + d1) / 2, (s1 - s0) / 2 + 3, (d1 - d0) / 2 + 3]);
    const ring = (a0, a1, b0, b1, y, h, kind, tc = wall) => { const C4 = [[a0, b1], [a1, b1], [a1, b0], [a0, b0]]; for (let i = 0; i < 4; i++) { const u = C4[i], v = C4[(i + 1) % 4], L = Math.hypot(v[0] - u[0], v[1] - u[1]), m = Math.max(1, Math.round(L / 3.5)); for (let j = 0; j < m; j++) W.quad(P(lerp(u[0], v[0], j / m), lerp(u[1], v[1], j / m)), P(lerp(u[0], v[0], (j + 1) / m), lerp(u[1], v[1], (j + 1) / m)), y, y + h, typeof kind === 'function' ? kind(i, j, m) : kind, tc); } };
    ring(s0, s1, d0, d1, y0 - 1.6, 1.6, n.concBlank); const door = Math.floor(r() * 4) + 3; ring(s0, s1, d0, d1, y0, H, (i, j) => (i === (d0 < 0 ? 0 : 2)) && j === door ? n.og_door : n.og_glass);
    for (let f = 1; f < floors; f++) { const lit = r() < 0.8; ring(s0, s1, d0, d1, y0 + H * f, H, () => { const a = r(); return n['of_r' + (lit && a < 0.62 ? 1 + Math.floor(a / 0.21) : 0)]; }); } ring(s0, s1, d0, d1, top, 0.9, n.panelBlank);
    const box = (b, s, d, y, w, h, l, c) => { const p = Q(s, d, y); b.box(p[0], p[1], p[2], w, h, l, h0, c); }, w = d1 - d0, ln = s1 - s0, dc = (d0 + d1) / 2; box(S.as('matte'), mid, dc, top + 0.55, w, 0.3, ln, col(0x8f8d88)); for (const [a, e, u, v] of [[mid, d0, 0.34, ln + 0.34], [mid, d1, 0.34, ln + 0.34], [s0, dc, w + 0.34, 0.34], [s1, dc, w + 0.34, 0.34]]) box(S.as('pmetal'), a, e, top + 0.95, u, 0.12, v, col(0xd5d7d6));
    // fins that keep the sun out, over each band of windows on the long sides; the canopy at the door
    for (let f = 1; f < floors; f++) for (const e of [d0 - 0.28, d1 + 0.28]) box(D.as('pmetal'), mid, e, y0 + H * f + 3.28, 0.56, 0.07, ln - 0.6, col(0xb9bec0)); const face1 = d0 < 0 ? d1 : d0, o = d0 < 0 ? 1 : -1, m = Math.max(1, Math.round(ln / 3.5)), cs = d0 < 0 ? s0 + ln * (door + 0.5) / m : s1 - ln * (door + 0.5) / m; box(S.as('pmetal'), cs, face1 + o * 1.5, y0 + 3.3, 3.2, 0.18, 6.4, col(0x44505a)); for (const u of [-2.8, 2.8]) { const p = Q(cs + u, face1 + o * 2.7, y0); D.as('steel').cyl(p[0], p[1], p[2], 0.06, 3.25, STEEL); }
    const a0 = mid - ln * 0.16, a1 = mid + ln * 0.20; ring(a0, a1, dc - w * 0.24, dc + w * 0.24, top + 0.6, 3.0, (i, j) => j % 3 === 1 ? n.tw_x : n.panelBlank, col(0xaeb3b4)); box(S.as('matte'), (a0 + a1) / 2, dc, top + 3.6, w * 0.48, 0.1, a1 - a0, col(0x7d7c79));
  }
  function campus(q) {
    const W = new FACADE.Walls(1400); office(q, W, 26, 82, -74, -50, 4, 0xe4ded2, 11); office(q, W, 131, 190, -72, -49, 5, 0xd3d8da, 12); office(q, W, -52, 6, -96, -66, 5, 0xcfc7ba, 13); office(q, W, 38, 100, -128, -102, 7, 0xd9dcdd, 14); office(q, W, 132, 196, -134, -106, 6, 0xc9b9a8, 15); office(q, W, 214, 268, -92, -64, 4, 0xe2e0da, 16);
    office(q, W, 26, 78, 80, 102, 4, 0xd8d6cf, 21); office(q, W, 132, 180, 84, 108, 5, 0xc7cdd0, 22); W.mesh(k.G);
    // the trail with its line; the drive in front of the offices, cars parked along it, lamps
    const flat = (g, y) => s => Math.max(left(s, g), y); paved(line(-60, 260, s => -TRAIL(s), s => left(s, TRAIL(s)) + 0.05), { left: 1.8, right: 1.8, surf: 'asphalt', marks: [{ d: 0, w: 0.10, c: 'yellow', dash: [1.2, 3.6] }] });
    for (const [a, b] of [[-70, 81], [127, 280]]) { const Y = s => left(s, 38) + 0.05; paved(line(a, b, -36.5, Y), { left: 5.6, right: 3.4, surf: 'asphalt', marks: [{ d: 0, w: 0.10, c: 'yellow', dash: [3, 6] }] }); q.S.as('conc'); for (const [e, sd] of [[-33.1, 1], [-42.1, -1]]) K.sweep(q.S, line(a, b, e, Y), [[0, -0.2], [0, 0.13], [0.03, 0.15], [1.7, 0.15], [1.8, -0.2]], PALE, { side: sd, ends: true }); }
    for (const s of [34, 56, 78, 126, 146, 166]) { const g = TRAIL(s) + 2.5, p = pt(s, -g, left(s, g) - 0.03); K.lamp(k, p[0], p[1], p[2], hd(s) / D2R + 90, { H: 4.6, arm: 0.95, pool: 0.10 }); }
    const r = mulberry(4404), fleet = k.fleet; for (const [a, b] of [[8, 78], [130, 232]]) for (let s = a; s < b; s += 6.1) if (r() < 0.72) { const p = pt(s, -41.0, left(s, 38) + 0.05); fleet.add({ type: CAR_TYPES[[0, 1, 2, 0, 1][Math.floor(r() * 5)]], color: CAR_COLORS[Math.floor(r() * CAR_COLORS.length)], m: mtx(p[0], p[1], p[2], hd(s) + (r() - 0.5) * 0.03), seed: r(), empty: true }); }
    for (const s of [-20, 12, 44, 74, 134, 166, 198, 230]) { const p = pt(s, -31.0, left(s, 31)); K.lamp(k, p[0], p[1], p[2], hd(s) / D2R - 90, { H: 6.4, arm: 1.7, pool: 0.05 }); }
    // walls that keep the noise from the houses, up on the bank along the freeway
    for (const [a, b] of [[-330, -118], [318, 600]]) { const P = []; for (let s = a; s <= b; s += 4) { const d = rc(s) + 13, p = pt(s, d); P.push([p[0], p[2], land(s, d), 3.9 * (0.6 + 0.4 * sm(a, a + 12, s) * sm(b, b - 12, s))]); } panels(q, P, 1); taken.push([(a + b) / 2, rc((a + b) / 2) + 13, (b - a) / 2, 2.6]); }
  }

  // ----------------------------------------------------------------------------- people on the trail: some walk, one runs, two ride bicycles
  function trail() {
    const root = new THREE.Group(); root.position.set(k.G.position.x, 0, -k.G.position.z); k.G.add(root); const ox = -k.G.position.x, oz = k.G.position.z, crowd = new Crowd(root), folk = [];      // (a Crowd reckons from the middle of the scene)
    const spot = (s, e) => { const g = TRAIL(s) - e, p = pt(s, -g, left(s, g) + 0.065), a = pt(s - 1, -TRAIL(s - 1)), b = pt(s + 1, -TRAIL(s + 1)); return [p[0] + ox, p[1], p[2] + oz, Math.atan2(b[0] - a[0], b[2] - a[2])]; };
    const who = (s0, e, v, look, seed, o = {}) => { const c = crowd.add(), fit = MAN.dress(look, seed); if (fit.up === 4 && (o.run || o.bike)) fit.up = 2; MAN.wear(c.v, look, fit, seed); c.on = true; folk.push(Object.assign({ c, s0, e, v, seed, fit }, o)); };
    who(66, 0.75, 1.35, [0x2f5f8a, 0x2b2f38, 0xc98e66, 0x2a1c14, 0xe8e6e0, 1], 'ta'); who(65.3, 0.05, 1.35, [0xb9483f, 0x4a5568, 0xf0c6a0, 0x6a4426, 0x23252a, 1], 'tb'); who(128, -0.8, -1.25, [0x6f7f55, 0x33363d, 0x8c5a3c, 0x14100e, 0xd9d4c8, 1], 'tc'); who(146, -0.7, -1.4, [0xe2c04a, 0x20242b, 0xe3b48c, 0x3a2a1c, 0x30343a, 0], 'td'); who(96, 0.9, 3.1, [0x3f8f7a, 0x17191d, 0xd9a679, 0x1d1613, 0xf06a3a, 0], 'te', { run: true });
    // a bicycle, standing at the origin and pointing north
    const bike = paint => {
      const b = new PB('rubber'), R = 0.335, blk = col(0x141414), st = col(0x9a9fa3), hoop = (f, r) => Array.from({ length: 25 }, (_, i) => { const a = i / 24 * 6.2831853; return [0, R + r * Math.sin(a), f + r * Math.cos(a)]; }), P = [0, 0.28, -0.06], Q = [0, 0.80, -0.22], H = [0, 0.86, 0.34], L = [0, 0.70, 0.40];
      for (const f of [0.52, -0.50]) { b.as('rubber').pipe(hoop(f, R - 0.012), 0.015, blk, 5); b.as('steel').pipe(hoop(f, R - 0.035), 0.008, st, 4); for (let i = 0; i < 9; i++) { const a = i * 0.349; b.pipe([[0, R + 0.29 * Math.sin(a), f + 0.29 * Math.cos(a)], [0, R - 0.29 * Math.sin(a), f - 0.29 * Math.cos(a)]], 0.0022, st, 3); } }
      b.as('gloss'); for (const [u, v, r] of [[P, Q, 0.015], [Q, H, 0.015], [P, L, 0.018], [P, [0, R, -0.50], 0.010], [Q, [0, R, -0.50], 0.009], [H, L, 0.018], [L, [0, R, 0.52], 0.012]]) b.pipe([u, v], r, col(paint), 6);
      b.as('matte'); b.pipe([Q, [0, 0.93, -0.262]], 0.012, blk, 5); b.rbox(0, 0.95, -0.27, 0.14, 0.05, 0.26, 0, blk, 0.02); b.pipe([H, [0, 0.99, 0.32]], 0.012, blk, 5); b.pipe([[-0.28, 1.0, 0.24], [-0.08, 1.0, 0.34], [0.08, 1.0, 0.34], [0.28, 1.0, 0.24]], 0.013, blk, 5); b.as('pmetal').cyl(0.03, 0.27, -0.06, 0.03, 0.02, st); return b.mesh(solidMat(), { parent: root, cast: true });
    };
    const ride = (s0, e, v, look, seed, paint) => { who(s0, e, v, look, seed, { bike: bike(paint) }); }; ride(104, -0.85, -6.4, [0xd8572e, 0x1a1c20, 0xc98e66, 0x2a1c14, 0xf0efe9, 1], 'tr', 0x2e6da4); ride(40, 0.85, 7.1, [0x3d6fb0, 0x23262c, 0xf0c6a0, 0x8a5a30, 0x202226, 1], 'ts', 0xc23a30);
    const leg = (V, i, a) => { const y = 0.28 + 0.165 * Math.cos(a) + 0.10 - 0.98, z = -0.06 + 0.165 * Math.sin(a) + 0.20, d = Math.min(0.812, Math.hypot(y, z)), h = Math.atan2(z, -y) + Math.acos(clamp((0.425 * 0.425 + d * d - 0.39 * 0.39) / (0.85 * d), -1, 1)), n = Math.PI - Math.acos(clamp((0.425 * 0.425 + 0.39 * 0.39 - d * d) / (2 * 0.425 * 0.39), -1, 1)); V[i] = h; V[i + 1] = n; V[i + 2] = n - h - 0.12; };
    ticks.push((dt, t) => {
      for (const f of folk) {
        const s = ((f.s0 + f.v * t + 60) % 310 + 310) % 310 - 60, p = spot(s, f.e), h = p[3] + (f.v < 0 ? Math.PI : 0), V = f.c.v; let y = 0;
        if (f.bike) { const a = t * Math.abs(f.v) * 1.15 + f.s0; leg(V, 0, a); leg(V, 4, a + Math.PI); V[3] = V[7] = 1.12; V[8] = V[10] = 0.10; V[9] = V[11] = 0.22; V[12] = 0.62; V[13] = 0.04 * Math.sin(a); V[14] = 0; V[15] = -0.42; y = 0.08; f.bike.position.set(p[0], p[1], p[2]); f.bike.rotation.y = h; } else y = MAN.move(f.c, dt, t, { on: true, v: Math.abs(f.v), run: !!f.run, seed: f.seed, fit: f.fit });
        f.c.y = p[1]; f.c.m.copy(mtx(p[0], p[1] + y, p[2], h));
      } crowd.update(camera);
    });
  }

  // ----------------------------------------------------------------------------- what grows: firs and maples behind the ramps, rows of trees before the offices, bushes and long grass
  const FEW = { cedar: 'fir', cherry: 'lime', pear: 'lime', bloom: 'shrub' };      // (each kind takes four trips to the graphics card: these are kinds enough)
  function growth() {
    const near = [], away = [], r = mulberry(5205), clear = (s, d, m) => { for (const Q of [CAMPUS, taken]) for (const q of Q) if (Math.abs(s - q[0]) < q[2] + m && Math.abs(d - q[1]) < q[3] + m) return false; return true; };
    const put = (list, s, d, kd, c, w, h, sink = 0.05) => { const p = on(s, d, -sink); list.push({ x: p[0], z: p[2], k: kd, c, m: mtx(p[0], p[1], p[2], r() * 6.283, w, h, w) }); };
    const tree = (list, s, d, kind, H) => { const p = pt(s, d), g = FLORA.GREEN[kind], kd = FLORA.pick(kind, p[0], p[2]); put(list, s, d, F[FEW[kd.name] || kd.name], col(g[Math.floor(r() * g.length)]).clone().multiplyScalar(0.74 + 0.24 * r()), H * (0.88 + 0.26 * r()), H, 0.2); };
    // on the right: from the ramps back, thick at first, then the hill
    for (let s = -330; s < 634; s += 5.4) for (let e = 6, w = 5.4; e < 285; e += w) {
      w = e < 50 ? 5.4 : e < 120 ? 8.5 : 13; if (w > 6 && Math.floor((s + 330) / 5.4 + 0.5) % (w > 10 ? 3 : 2)) continue; const S = s + (r() - 0.5) * w * 0.9, E = e + (r() - 0.5) * w * 0.9, a = r(), b = r(), h = r(), d = rc(S) + 4.6 + E, m = rough(S, d, 0.011) + 0.5, open = S > -20 && S < 215 && E < 60 ? 0.45 : 1; if (a > (0.25 + 0.95 * sm(0.38, 0.56, m)) * open || !clear(S, d, 3)) continue;
      const fir = b < (E < 13 ? 0.42 : 0.70); tree(S > -70 && S < 270 && E < 62 ? near : away, S, d, fir ? 1 : 0, (fir ? 15 + 13 * h : 9 + 7 * h) * (E < 11 ? 0.72 : 1));
    }
    // on the left: over the covered stretches, between the offices, and the hill behind them
    for (let s = -330; s < 634; s += 5.6) for (let g = 11, w = 5.6; g < 330; g += w) {
      w = g < 132 ? 5.6 : 14; if (w > 6 && Math.floor((s + 330) / 5.6 + 0.5) % 3) continue; const S = s + (r() - 0.5) * w * 0.9, D = g + (r() - 0.5) * w * 0.9, a = r(), b = r(), h = r(), t = wood(S, -D), lawn = g > 74 && g < 132 || S < -58 || S > 275 ? 0.42 : 0; if (a > Math.max(t * 0.85, lawn) || !clear(S, -D, 3.2) || D < 10 || Math.abs(D - TRAIL(S)) < 3.6 || Math.abs(D - 37.6) < 8.4 && (S > -72 && S < 282)) continue;
      const fir = b < 0.62; tree(S > -60 && S < 260 && D < 90 ? near : away, S, -D, fir ? 1 : 0, fir ? 13 + 13 * h : 8 + 6 * h);
    }
    for (const [a, b] of [[45, 80], [128, 147]]) for (let s = a; s <= b; s += 11.5) { const S = s + (r() - 0.5) * 2, g = 20.6 + r() * 1.6, H = 7.6 + 2.2 * r(); if (Math.abs(g - TRAIL(S)) > 3.4) tree(near, S, -g, 0, H); } for (const [a, b] of [[-60, 78], [130, 270]]) for (let s = a; s <= b; s += 12.8) if (clear(s, -45.6, -2)) tree(near, s, -45.6, 2, 6.8 + 1.6 * r());
    for (const [s, g, H] of [[60, 27, 21], [64.5, 29.6, 17], [56, 25.4, 14.5], [140, 26, 19], [144, 28.6, 23], [150, 26.4, 16], [84, 26, 15]]) if (clear(s, -g, 0) && Math.abs(g - TRAIL(s)) > 3.6) tree(near, s, -g, 1, H);
    // bushes along the edges of the woods and on the banks; long grass by the tracks and in the ditches
    const bush = (s, d, z) => put(near, s, d, F.shrub, col(FLORA.GREEN[3][Math.floor(r() * 3)]).clone().multiplyScalar(0.75 + 0.3 * r()), z * (0.95 + 0.5 * r()), z), tuft = (s, d, z) => put(near, s, d, F.tuft, col([0x4c5633, 0x5c583c, 0x465230, 0x625e44][Math.floor(r() * 4)]), z * (1.2 + 0.7 * r()), z, 0.02);
    for (let s = -40; s < 240; s += 2.1) for (let i = 0; i < 9; i++) { const S = s + (r() - 0.5) * 2, a = r(), b = r(), u = r(), w = rc(S) - 4 - RIM, n = rough(S, i * 9, 0.03) + 0.5; if (i < 4) { if (w < 5 || far(S) < 25 && i < 4) continue; const d = RIM + 2.2 + (w - 3.4) * u; if (a < 0.62 * sm(0.42, 0.60, n)) bush(S, d, 0.6 + 0.9 * b); else if (a > 0.72) tuft(S, d, 0.3 + 0.35 * b); } else if (i < 6) { const d = rc(S) + 6.4 + 5 * u; if (a < 0.7 && clear(S, d, 0.5)) bush(S, d, 0.8 + 1.1 * b); } else { const g = i < 8 ? 9.9 + 2.0 * u : 18.9 + 8 * u; if (S > 40 && S < LEN - 40 && a < (i < 8 ? 0.8 : 0.24) && (far(S) > 21 || g < 18)) (i < 8 || a < 0.10 ? tuft : bush)(S, -g, i < 8 ? 0.26 + 0.34 * b : 0.6 + 0.5 * b); } }
    for (let s = 44; s < LEN - 44; s += 1.1) if (r() < 0.32) { const p = pt(s, 3.35 + 1.75 * r(), -0.63), z = 0.14 + 0.24 * r(); near.push({ x: p[0], z: p[2], k: F.tuft, c: col([0x57583a, 0x6a6246][r() < 0.5 ? 0 : 1]), m: mtx(p[0], p[1], p[2], r() * 6.283, z * 1.3, z, z * 1.3) }); }
    for (const [a, b] of [[22, 43], [LEN - 43, LEN - 22]]) for (let s = a; s < b; s += 0.9) for (const [d0, d1] of [[3.75, 4.85], [-9.8, -14], [-13, -22]]) { const d = lerp(d0, d1, r()), z = d > 0 ? 0.3 + 0.2 * r() : 0.35 + 0.45 * r(); if (r() < (d > 0 ? 0.62 : 0.35) && Math.abs(-d - TRAIL(s)) > 2.6) { const p = d > 0 ? pt(s, d, lerp(-0.62, LID, brow(s)) - 0.12) : on(s, d, -0.1); near.push({ x: p[0], z: p[2], k: F.shrub, c: col(FLORA.GREEN[3][Math.floor(r() * 3)]).clone().multiplyScalar(0.52 + 0.24 * r()), m: mtx(p[0], p[1], p[2], r() * 6.283, z * 1.7, z, z * 1.7) }); } }
    FLORA.plant(near, k.sq, k.G); FLORA.plant(away, k.sq, k.G, true);
  }

  function make() {
    if (made) return; const g = new THREE.Group(); g.scale.x = -1; g.position.set(-3600, 0, -2600); g.visible = false; k = { G: g, sq: new Squares(70, g), tick: f => ticks.push(f), cell: 1400 }; const kk = K.kit(k), q = Object.assign(kit(), { S: kk.S, D: kk.D, V: kk.V, E: kk.E });
    ground(); railway(q); freeway(); bridge(q); campus(q); trail(); growth(); K.done(k); const F = new Squares(70, g); done({ G: g, sq: F }, Object.assign(kit(), { F: q.F })); join(F.parts.map(p => p.m)); for (const L of flat.values()) join(L); scene.add(g); made = g;
  }
  return {
    get G() { return made; }, len: LEN, at, make,
    show(on) { back = on && TOWN.id === 'bellevue'; made.visible = on; },      // (from Bellevue the train comes in at the other end)
    update(dt, t) { for (const f of ticks) f(dt, t); k.sq.update(camera, 45); }
  };
})();
