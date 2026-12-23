// =====================================================================================
// What some of the player's cars carry besides (a ride's kit, 60_car.js): stripes, a wing, a splitter, a rack with something on it, a bull bar with lamps on the
// roof, a spare wheel, a snorkel. All of it is shaped to the body it goes on (44_carbody.js) and drawn with the car's own material (45_carparts.js).
// =====================================================================================
// A smooth body that lies along the car, its middle at x = 0. R: the cuts across it, from its rear end forward: [[z, height of its widest line, half as wide, how high above that line, how low below it], ...]; e: how square its cuts are (1: round).
// -> where a point of its skin is and which way it faces (a: how far round, from the side up over the top), and how high its top is
function carPod(pb, R, c, e = 1, n = 9, m = 26) {
  const K = [1, 2, 3, 4].map(k => pchip(R.map(r => [r[0], r[k]]))), z0 = R[0][0], z1 = R[R.length - 1][0], sp = v => Math.sign(v) * Math.pow(Math.abs(v), e);
  const f = (a, z) => { const h = Math.sin(a); return [K[1](z) * sp(Math.cos(a)), K[0](z) + (h > 0 ? K[2](z) : K[3](z)) * sp(h), z]; }, nor = (a, z) => { const t = clamp(z, z0 + 0.012, z1 - 0.012); return skinNormal(f, clamp(a, -1.52, 1.52), t, 0.02, 0.006); };
  const V = []; for (let i = 0; i <= m; i++) { const t = i / m; V.push(lerp(z0, z1, 0.5 - 0.5 * Math.cos(Math.PI * t))); } carSheet(pb, f, nor, carSpan(-Math.PI / 2, Math.PI / 2, n * 2), V, c);
  return { f, nor, top: (x, z) => { const w = K[1](z); return K[0](z) + K[2](z) * Math.pow(Math.max(0, 1 - Math.pow(Math.min(1, Math.abs(x) / Math.max(w, 1e-3)), 2 / e)), e / 2); } };
}
// a pair of stripes over the hood, the roof and the tail, in a batch of its own, so that their color can change without a new car
function carStripes(cg, pb) {
  const S = cg.S, xs = [0.045, 0.085, 0.13, 0.17, 0.21], c = _WHITE, o = { push: 0.0036 }, edge = (x, rear) => { let a = rear ? S.len : 0, b = S.atZ(rear ? S.zR + 0.6 : S.zF - 0.9); for (let i = 0; i < 26; i++) { const m = (a + b) / 2; if (S.col(m).B[0] < x) a = m; else b = m; } return (a + b) / 2; };
  const run = (za, zb, y, N, n) => carSheet(pb, (x, v) => { const z = lerp(za(x), zb(x), v); return [x, y(x, z), z]; }, (x, v) => N(x, lerp(za(x), zb(x), v)), xs, carSpan(0, 1, n), c, o), over = r => carSheet(pb, (x, u) => S.skin(edge(x, r), u), (x, u) => S.skinN(edge(x, r), u), xs, [1.02, 1.2, 1.4, 1.6, 1.8, 2], c, o), end = r => { const m = xs.map(x => S.col(edge(x, r)).B[2]); return x => m[xs.indexOf(x)]; };
  run(() => S.zg1 + 0.11, end(false), S.deck, S.deckN, 16); over(false); run(() => S.zr0 + 0.04, () => S.zr1 - 0.045, S.roof, S.roofN, 14); if (!cg.spec.bed && S.zg0 - S.zR > 0.3) { run(end(true), () => S.zg0 - 0.05, S.deck, S.deckN, 10); over(true); }
}
function carKit(cg, K, pb) {   // everything else, into one batch
  const s = cg.spec, S = cg.S, dark = col(0x121316), steel = col(0x9aa0a6), on = (k, r) => pb.as(k, r), zr0 = S.zr0, zr1 = S.zr1;
  const across = (kind, r, c, P, w, n = 12) => carSheet(on(kind, r), P, (x, v) => { const q = skinNormal(P, clamp(x, 0.01, w - 0.02), clamp(v, 0.004, 0.996), 0.008, 0.02); return v < 0.5 === q[1] < 0 ? [-q[0], -q[1], -q[2]] : q; }, carSpan(0, w, n), carSpan(0, 1, 12), c);      // a lip or a blade that runs across the car: its upper side for v up to a half, then its lower side
  if (K.wing) {
    const deck = !s.bed && S.zg0 - S.zR > 0.34, tail = x => { const d = S.atXR(Math.min(x, S.w * 0.9)); return S.col(d).B[2]; };
    if (K.wing > 1) {              // a blade on two arms, with a plate at each end
      const zt = deck ? S.zR + 0.30 : zr0 + 0.10, yt = deck ? S.deck(0.46, zt) : S.roof(0.46, zt), h = deck ? 0.25 : 0.17, w = deck ? S.w - 0.07 : S.xe - 0.02, up = pchip([[0, 0], [0.03, 0.013], [0.14, 0.019], [0.4, 0.010], [0.75, 0.020], [1, 0.052]]), lo = pchip([[0, 0], [0.03, -0.010], [0.14, -0.018], [0.4, -0.022], [0.75, -0.002], [1, 0.045]]);
      across('body', 0.3, _WHITE, (x, v) => { const q = v < 0.5 ? 1 - v * 2 : v * 2 - 1, t = q * q * (3 - 2 * q) * 0.5 + q * 0.5; return [x, yt + h + (v < 0.5 ? up(t) : lo(t)) + 0.012 * (x / w) * (x / w), zt + 0.13 - 0.31 * t]; }, w, 6);
      for (const m of [-1, 1]) { on('gloss', 0.2).rbox(m * (w + 0.006), yt + h + 0.012, zt - 0.03, 0.013, 0.15, 0.36, 0, dark, 0.004); pb.rbox(m * 0.46, yt + h / 2, zt + 0.045, 0.020, h + 0.04, 0.115, 0, dark, 0.007, 0.16); on('matte', 0.5).rbox(m * 0.46, yt + 0.006, zt + 0.06, 0.055, 0.016, 0.17, 0, dark, 0.006); }
    } else if (deck) {             // a lip along the edge of the trunk
      const w = S.w * 0.86, B = pchip([[0, 0.20], [0.12, 0.13], [0.30, 0.045], [0.42, 0.004], [0.5, -0.010], [0.62, -0.004], [1, 0.03]]), U = pchip([[0, 0.001], [0.12, 0.012], [0.30, 0.042], [0.42, 0.057], [0.5, 0.055], [0.62, 0.030], [1, -0.004]]);
      across('body', 0.3, _WHITE, (x, v) => { const k = 1 - Math.pow(x / w, 7), z = tail(x) + B(v); return [x, S.deck(x, Math.max(z, tail(x))) + U(v) * k + (k < 0.02 ? -0.004 : 0), z]; }, w, 18);
    } else {                       // or over the rear window
      const w = S.xe * 0.90, B = pchip([[0, 0.13], [0.25, 0], [0.45, -0.17], [0.5, -0.185], [0.55, -0.17], [0.8, -0.05], [1, 0.03]]), U = pchip([[0, 0.001], [0.25, 0.013], [0.45, 0.010], [0.5, 0.004], [0.55, -0.004], [0.8, -0.022], [1, -0.03]]);
      across('body', 0.3, _WHITE, (x, v) => { const z = zr0 + B(v) + 0.10 * Math.pow(x / w, 4); return [x, S.roof(x, Math.max(z, zr0)) + U(v) - Math.max(0, zr0 - z) * 0.10, z]; }, w, 14);
    }
  }
  if (K.splitter) {                // a flat blade under the nose, held by two rods
    const d1 = S.atZ(s.axF + S.ra + 0.05), P = (d, e, y) => { const o = S.plan(d), p = S.skin(d, 0), g = e * smooth01(d1, d1 - 0.35, d); return [p[0] + o[2] * g, S.col(d).yb + y, p[2] + o[3] * g]; }, us = carSpan(0, d1, 22), b = on('gloss', 0.25);
    carSheet(b, (d, v) => P(d, lerp(-0.06, 0.075, v), 0.016), () => [0, 1, 0], us, [0, 1], dark); carSheet(b, (d, v) => P(d, lerp(-0.06, 0.075, v), 0.002), () => [0, -1, 0], us, [0, 1], dark); carSheet(b, (d, v) => P(d, 0.075, lerp(0.002, 0.016, v)), d => { const o = S.plan(d); return [o[2], 0, o[3]]; }, us, [0, 1], dark);
    for (const m of [-1, 1]) { const d = S.atX(0.34), a = P(d, 0.055, 0.014), e = S.skin(d, S.uOf(d, S.col(d).yb + 0.17)); on('steel', 0.25).pipe([[m * a[0], a[1], a[2]], [m * e[0], e[1], e[2] + 0.004]], 0.005, steel, 6); }
  }
  if (K.rack) {
    const za = zr0 + 0.14, zb = zr1 - 0.12, zm = (za + zb) / 2, len = zb - za, hx = S.xe - 0.075, railed = cg.type === 'suv' || cg.type === 'wagon', yr = Math.max(S.roof(hx, za), S.roof(hx, zm), S.roof(hx, zb)) + 0.05, ry = yr + 0.042, bars = [0.2, 0.8].map(f => za + len * f);
    if (!railed) for (const m of [-1, 1]) { on('gloss', 0.3).pipe(carSpan(0, 1, 8).map((f, i) => { const z = lerp(za, zb, f); return [m * hx, S.roof(hx, z) + (i === 0 || i === 8 ? 0.004 : 0.045), z]; }), 0.013, dark, 8); for (const f of [0.125, 0.5, 0.875]) { const z = lerp(za, zb, f), y = S.roof(hx, z); pb.rbox(m * hx, y + 0.02, z, 0.024, 0.044, 0.07, 0, dark, 0.008); } }
    for (const z of bars) { on('pmetal', 0.35).rbox(0, yr + 0.026, z, 2 * hx + 0.12, 0.020, 0.058, 0, col(0x2a2c30), 0.009); for (const m of [-1, 1]) { const y = S.roof(hx, z); on('gloss', 0.3).rbox(m * hx, (y + yr + 0.03) / 2, z, 0.044, yr + 0.05 - y, 0.075, 0, dark, 0.012); } }
    const strap = (q, r = 0.028) => { for (const z of bars) carStrip(on('cloth', 0.9), q.f, q.nor, carSpan(-0.3, Math.PI / 2, 10).map(a => [a, z]), r, col(0x16171a), { lift: 0.004 }); };
    if (K.load === 'box') {
      const L = Math.min(1.75, len * 0.96) / 2, zc = zm - 0.02, y = ry + 0.105, q = carPod(on('gloss', 0.24), [[-L, 0, 0, 0], [-L + 0.02, 0.24, 0.075, 0.05], [-L + 0.09, 0.355, 0.150, 0.080], [-L + 0.28, 0.40, 0.198, 0.092], [L * 0.2, 0.40, 0.205, 0.092], [L - 0.34, 0.375, 0.158, 0.088], [L - 0.12, 0.29, 0.082, 0.066], [L - 0.03, 0.17, 0.034, 0.034], [L, 0, 0, 0]].map(r => [zc + r[0], y, r[1], r[2], r[3]]), col(0x1a1c20), 0.42, 10, 34);
      carStrip(on('matte', 0.7), q.f, q.nor, carSpan(zc - L + 0.03, zc + L - 0.035, 30).map(z => [-0.02, z]), 0.007, col(0x050505), { lift: 0.0012 }); for (const z of [zc - L * 0.45, zc + L * 0.35]) carStrip(on('chrome', 0.3), q.f, q.nor, [[-0.10, z - 0.03], [-0.10, z + 0.03]], 0.014, steel, { lift: 0.003 }); carStrip(on('gloss', 0.4), q.f, q.nor, carSpan(zc - L * 0.5, zc + L * 0.62, 14).map(z => [0.62, z]), 0.010, col(0x3a3d43), { lift: 0.0012 });
    }
    if (K.load === 'board') {      // upside down, its fins up
      const zc = zm + 0.02, y = ry + 0.036, q = carPod(on('gloss', 0.3), [[-1.02, 0.012, 0, 0, 0], [-0.99, 0.011, 0.085, 0.012, 0.010], [-0.86, 0.008, 0.170, 0.026, 0.020], [-0.4, 0, 0.250, 0.034, 0.030], [0.2, 0, 0.265, 0.035, 0.031], [0.72, 0.014, 0.185, 0.028, 0.024], [1.0, 0.045, 0.080, 0.016, 0.014], [1.09, 0.062, 0, 0, 0]].map(r => [zc + r[0], y + r[1], r[2], r[3], r[4]]), col(0xf2ecdd), 1, 8, 40), pink = col(0xff5fa8);
      carSheet(on('gloss', 0.3), (x, z) => [x, q.top(x, z), z], () => [0, 1, 0], [0, 0.022], carSpan(zc - 0.98, zc + 1.03, 24), pink, { push: 0.0025 }); carSheet(on('gloss', 0.3), (x, z) => [x, q.top(x, z), z], (x, z) => q.nor(Math.acos(clamp(x / 0.26, 0, 1)), z), [0.05, 0.066], carSpan(zc - 0.92, zc + 0.94, 24), col(0x1f8f8f), { push: 0.0025 });
      const fin = (x, z, h) => { const g = (u, v) => [x + 0.006 * (1 - v) * Math.sin(Math.PI * Math.min(1, u * 1.2)), q.top(x, z) - 0.004 + h * v, z + 0.07 * h / 0.12 - 0.15 * h / 0.12 * u * (1 - 0.62 * v) - 0.085 * h / 0.12 * v * v]; carSheet(on('gloss', 0.3), g, () => [1, 0.1, 0], carSpan(0, 1, 5), carSpan(0, 1, 5), dark); if (x) carSheet(on('gloss', 0.3), (u, v) => { const p = g(u, v); return [2 * x - p[0], p[1], p[2]]; }, () => [-1, 0.1, 0], carSpan(0, 1, 5), carSpan(0, 1, 5), dark); };
      fin(0, zc - 0.86, 0.12); fin(0.10, zc - 0.70, 0.085); strap(q);
    }
    if (K.load === 'kayak') {
      const zc = zm + 0.34, y = ry + 0.155, hull = col(0xd2331c), q = carPod(on('gloss', 0.32), [[-1.68, 0.13, 0, 0, 0], [-1.63, 0.115, 0.030, 0.030, 0.045], [-1.35, 0.055, 0.130, 0.062, 0.105], [-0.75, 0.005, 0.262, 0.098, 0.150], [-0.1, 0, 0.300, 0.118, 0.155], [0.55, 0.005, 0.262, 0.110, 0.150], [1.20, 0.055, 0.130, 0.068, 0.110], [1.60, 0.130, 0.028, 0.032, 0.050], [1.66, 0.145, 0, 0, 0]].map(r => [zc + r[0], y + r[1], r[2], r[3], r[4]]), hull, 0.92, 10, 44), zk = zc - 0.12;
      carStrip(on('gloss', 0.4), q.f, q.nor, carSpan(zc - 1.6, zc + 1.58, 34).map(z => [0.02, z]), 0.014, col(0x141416), { lift: 0.003, round: 0.4 });
      const ell = (a, k) => { const x = Math.sin(a) * 0.185 * k, z = zk + Math.cos(a) * (Math.cos(a) > 0 ? 0.40 : 0.32) * k; return [x, z]; }; carSheet(on('matte', 0.95), (a, v) => { const p = ell(a, v); return [p[0], q.top(p[0], p[1]) + 0.004, p[1]]; }, () => [0, 1, 0], carSpan(0, Math.PI, 14), [0, 0.5, 1], col(0x070708)); const L = []; for (let i = 0; i <= 28; i++) { const p = ell(i / 28 * Math.PI * 2, 1.03); L.push([p[0], q.top(p[0], p[1]) + 0.014, p[1]]); } on('matte', 0.5).pipe(L, 0.013, dark, 7);
      on('rubber', 0.8).rbox(0, q.top(0, zk) + 0.030, zk - 0.20, 0.25, 0.13, 0.03, 0, col(0x1b1c1f), 0.012, -0.3); for (const [z, r] of [[zc - 0.85, 0.095], [zc + 0.85, 0.075]]) { on('matte', 0.6).turn(0, q.top(0, z) - 0.006, z, [[r + 0.012, 0], [r + 0.010, 0.013], [r, 0.016], [r * 0.6, 0.020], [0, 0.020]], dark, 20); }
      for (const m of [-1, 1]) for (const [a, b] of [[0.38, 0.52], [0.52, 0.66]]) on('cloth', 0.9).pipe([[m * 0.13, q.top(0.13, zc + a) + 0.005, zc + a], [-m * 0.10, q.top(0.10, zc + b) + 0.006, zc + b]], 0.004, dark, 5); strap(q, 0.034);
    }
  }
  if (K.bars) {                    // a bull bar round the plate, and four lamps on the roof that come on with the headlights
    const z = S.zF + 0.12, y0 = S.yB(S.zF) + 0.02, yh = cg.hl.y + 0.17, wf = S.W(S.zF - 0.15) - 0.05, b = on('gloss', 0.32), n = 12; b.pipe([[-0.36, y0, z - 0.05], [-0.37, y0 + 0.06, z], [-0.37, yh - 0.09, z + 0.005], [-0.345, yh - 0.025, z], [-0.28, yh, z - 0.005], [0.28, yh, z - 0.005], [0.345, yh - 0.025, z], [0.37, yh - 0.09, z + 0.005], [0.37, y0 + 0.06, z], [0.36, y0, z - 0.05]], 0.027, dark, n); b.pipe([[-0.36, (y0 + yh) / 2 + 0.05, z], [0.36, (y0 + yh) / 2 + 0.05, z]], 0.020, dark, n);
    for (const m of [-1, 1]) { b.pipe([[m * 0.365, y0 + 0.13, z], [m * (wf - 0.18), y0 + 0.13, z - 0.02], [m * (wf - 0.04), y0 + 0.145, z - 0.10], [m * (wf + 0.02), y0 + 0.17, z - 0.24]], 0.027, dark, n); b.pipe([[m * 0.365, yh - 0.12, z], [m * (wf - 0.20), yh - 0.13, z - 0.02], [m * (wf - 0.05), yh - 0.17, z - 0.09], [m * (wf - 0.01), y0 + 0.16, z - 0.12]], 0.016, dark, n); on('steel', 0.35).rbox(m * 0.37, y0 + 0.02, z - 0.10, 0.012, 0.13, 0.18, 0, dark, 0.004); }
    const zl = zr1 - 0.2, yl = S.roof(0.4, zl) + 0.055, r = 0.088; on('gloss', 0.32).pipe([[-0.60, S.roof(Math.min(0.60, S.xe - 0.05), zl) + 0.008, zl], [-0.565, yl - 0.008, zl], [-0.53, yl, zl], [0.53, yl, zl], [0.565, yl - 0.008, zl], [0.60, S.roof(Math.min(0.60, S.xe - 0.05), zl) + 0.008, zl]], 0.015, dark, 10); for (const m of [-1, 1]) pb.rbox(m * 0.26, (yl + S.roof(0.26, zl)) / 2, zl, 0.03, yl - S.roof(0.26, zl) + 0.01, 0.05, 0, dark, 0.008);
    for (const x of [-0.39, -0.13, 0.13, 0.39]) {
      const y = yl + 0.012 + r; on('gloss', 0.25).add(lathe([[0, -0.085], [0.040, -0.083], [0.068, -0.062], [r - 0.002, -0.018], [r, 0.012], [r - 0.006, 0.018], [r - 0.012, 0.010]], 24), mtx(x, y, zl, 0, 1, 1, 1, Math.PI / 2), dark); const hd = on('head'), V = (a, v) => [[x + Math.sin(a) * (r - 0.010) * v, y + Math.cos(a) * (r - 0.010) * v, zl + 0.011 + 0.006 * (1 - v * v)], V3.unit([Math.sin(a) * v * 0.3, Math.cos(a) * v * 0.3, 1]), { r: 0.5 + 0.5 * Math.sin(a) * v, g: 0.5 + 0.5 * Math.cos(a) * v, b: r * 2 }];
      hd.mk = (KIND.head[0] | 3 << 8) >>> 0; hd.ax = Math.round(r * 200); for (let i = 0; i < 24; i++) { const a = i / 24 * 6.2832, e = (i + 1) / 24 * 6.2832; carTri(hd, V(a, 0), V(a, 1), V(e, 1), 1); } hd.ax = 0;
    }
  }
  if (K.spare) { const y = Math.max(cg.plateR.y + 0.205 + S.wr, S.yB(cg.zR) + S.wr + 0.1); on('matte', 0.6).add(lathe([[0.13, 0], [0.13, 0.05], [0.09, 0.07], [0, 0.07]], 20), mtx(0.1, y, cg.zR - 0.055, 0, 1, 1, 1, Math.PI / 2), dark); for (const m of [-1, 1]) pb.rbox(0.1 + m * 0.10, y - 0.04, cg.zR - 0.01, 0.045, 0.34, 0.03, 0, dark, 0.008); }
  if (K.snorkel) {                 // up from the fender along the pillar of the windscreen, on the right side
    const p = (S.st.pa[0] + S.st.pa[1]) / 2, y1 = S.cap(p).y, y0 = S.yBase(S.zg1), L = [], zq = S.zg1 + 0.30, xq = S.deckAt(S.atZ(zq), 0)[0]; L.push([xq - 0.01, S.deck(xq, zq) - 0.05, zq + 0.02], [xq + 0.012, S.deck(xq, zq) + 0.012, zq - 0.05]);
    for (const f of [0.06, 0.3, 0.55, 0.8, 1.0]) { const v = S.vOf(p, lerp(y0, y1 - 0.05, f)), w = S.wall(p, v), m = S.wallN(p, Math.min(v, 1)); L.push([w[0] + m[0] * 0.048, w[1], w[2] + m[2] * 0.048 + 0.012]); } const e = L[L.length - 1]; L.push([e[0], y1 + 0.05, e[2] - 0.01]);
    on('matte', 0.6).pipe(L, L.map((q, i) => i < 2 ? 0.036 : 0.030), dark, 12); pb.rbox(e[0], y1 + 0.115, e[2] + 0.005, 0.086, 0.12, 0.125, 0, dark, 0.026); on('matte', 0.95); for (let k = 0; k < 4; k++) pb.box(e[0], y1 + 0.080 + k * 0.022, e[2] + 0.068, 0.062, 0.010, 0.004, 0, col(0x030303));
  }
}
const CARWHEEL = {};
function carWheels(cg, rim) {      // the wheels of a player's car, [right, left], and the brakes in them, { front right, front left, ... }
  const key = cg.type + (rim === undefined ? '' : '_' + rim); if (CARWHEEL[key]) return CARWHEEL[key]; const r = cg.S.wr, red = col(0xc2185b), brake = {};
  const w = [1, -1].map(sd => { const pb = new PB('tread'); carWheel((k, q) => pb.as(k, q), cg.spec, 2, { own: 1, ww: cg.ww, one: sd, r, rim }); return carLean(carHub(pb.geom())); });
  for (const f of [1, 0]) for (const sd of [1, -1]) { const pb = new PB('gloss'); carCaliper((k, q) => pb.as(k, q), r, cg.ww, !!f, sd, red); brake[f + ',' + sd] = carLean(carHub(pb.geom())); } return CARWHEEL[key] = { w, brake };
}
