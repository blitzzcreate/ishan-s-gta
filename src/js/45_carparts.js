// =====================================================================================
// What goes on a car's body (44_carbody.js) and under it: lamps, grille, shut lines, trim, mirrors, seats,
// wheels. And what a car is made of: one material for the paint, the glass, the lamps and the tires of a
// whole car, so that a car in the traffic is drawn in one go.
// =====================================================================================
// Faces. Distances round the nose are in parts of the way from its middle to the front wheel arch, those round the tail the same way to the rear one;
// t is how far up the body (0 to 1). lamp, tail: from d[0] to d[1], between the lines lo and hi ([along, t], ...), k: which kind of lamp (LAMP in the shader below).
// mouth: openings: t from, to; D: [how far up it, half as wide as this], ...; or d: two of them side by side, from, to. k: what is in it (0 mesh, 1 bars across, 2 bars upright, 3 closed); frame: a bright rim.
// bar: a strip of light across the tail between the lamps, t from, to. plate: how far up the number plate is, front and rear. lines: how far up the lid or the tailgate opens
const CAR_FACE = {
  sedan: {
    lamp: { d: [0.40, 0.95], lo: [[0, 0.65], [0.3, 0.60], [1, 0.71]], hi: [[0, 0.74], [0.35, 0.80], [1, 0.865]], k: 0 }, tail: { d: [0.30, 0.93], lo: [[0, 0.70], [0.45, 0.63], [1, 0.64]], hi: [[0, 0.83], [0.5, 0.855], [1, 0.80]], k: 0 }, bar: [0.775, 0.83],
    mouth: [{ t: [0.12, 0.80], D: [[0, 0.24], [0.42, 0.345], [1, 0.30]], k: 1, frame: 1 }, { t: [0.10, 0.40], d: [0.56, 0.86], k: 0, cut: 0.12 }], plate: [0.38, 0.645], lid: 0.54, pipes: 1
  },
  suv: {
    lamp: { d: [0.42, 0.96], lo: [[0, 0.70], [0.4, 0.68], [1, 0.74]], hi: [[0, 0.83], [0.4, 0.86], [1, 0.90]], k: 0 }, tail: { d: [0.46, 0.94], lo: [[0, 0.70], [0.5, 0.62], [1, 0.62]], hi: [[0, 0.80], [0.5, 0.86], [1, 0.84]], k: 0 }, bar: [0.735, 0.79],
    mouth: [{ t: [0.42, 0.86], D: [[0, 0.34], [0.5, 0.39], [1, 0.37]], k: 1, frame: 1 }, { t: [0.09, 0.30], D: [[0, 0.52], [1, 0.58]], k: 0 }], plate: [0.36, 0.62], lid: 0.53, clad: 1, pipes: 1
  },
  hatch: {
    lamp: { d: [0.40, 0.96], lo: [[0, 0.68], [0.3, 0.63], [1, 0.70]], hi: [[0, 0.76], [0.4, 0.83], [1, 0.88]], k: 0 }, tail: { d: [0.44, 0.94], lo: [[0, 0.64], [0.5, 0.58], [1, 0.62]], hi: [[0, 0.80], [0.5, 0.88], [1, 0.84]], k: 1 },
    mouth: [{ t: [0.69, 0.755], D: [[0, 0.40], [1, 0.40]], k: 3 }, { t: [0.09, 0.48], D: [[0, 0.56], [0.6, 0.50], [1, 0.38]], k: 0 }], plate: [0.30, 0.67], lid: 0.55, pipes: 0
  },
  pickup: {
    lamp: { d: [0.50, 0.95], lo: [[0, 0.52], [0.6, 0.52], [1, 0.60]], hi: [[0, 0.82], [0.5, 0.84], [1, 0.86]], k: 2 }, tail: { d: [0.66, 0.90], lo: [[0, 0.50], [1, 0.50]], hi: [[0, 0.93], [1, 0.93]], k: 2 },
    mouth: [{ t: [0.44, 0.86], D: [[0, 0.44], [0.5, 0.47], [1, 0.46]], k: 1, frame: 1 }, { t: [0.10, 0.27], D: [[0, 0.42], [1, 0.46]], k: 0 }], plate: [0.345, 0.27], lid: 0.45, bright: 1, clad: 1, pipes: 0
  },
  coupe: {
    lamp: { d: [0.42, 0.97], lo: [[0, 0.70], [0.3, 0.655], [1, 0.75]], hi: [[0, 0.76], [0.4, 0.82], [1, 0.87]], k: 0 }, tail: { d: [0.20, 0.93], lo: [[0, 0.735], [0.5, 0.71], [1, 0.72]], hi: [[0, 0.80], [0.6, 0.85], [1, 0.81]], k: 0 }, bar: [0.735, 0.80],
    mouth: [{ t: [0.09, 0.56], D: [[0, 0.34], [0.35, 0.46], [1, 0.32]], k: 0, frame: 0 }, { t: [0.10, 0.46], d: [0.62, 0.88], k: 0, cut: 0.16 }], plate: [0.30, 0.38], lid: 0.56, pipes: 2
  },
  wagon: {
    lamp: { d: [0.42, 0.95], lo: [[0, 0.66], [0.3, 0.62], [1, 0.72]], hi: [[0, 0.77], [0.35, 0.82], [1, 0.87]], k: 0 }, tail: { d: [0.40, 0.94], lo: [[0, 0.66], [0.5, 0.60], [1, 0.62]], hi: [[0, 0.80], [0.5, 0.86], [1, 0.82]], k: 0 }, bar: [0.74, 0.79],
    mouth: [{ t: [0.46, 0.80], D: [[0, 0.30], [0.5, 0.37], [1, 0.35]], k: 2, frame: 1 }, { t: [0.09, 0.34], D: [[0, 0.56], [1, 0.50]], k: 0 }], plate: [0.40, 0.64], lid: 0.54, pipes: 1
  },
  van: {
    lamp: { d: [0.46, 0.98], lo: [[0, 0.66], [0.4, 0.64], [1, 0.78]], hi: [[0, 0.78], [0.4, 0.88], [1, 0.95]], k: 0 }, tail: { d: [0.62, 0.92], lo: [[0, 0.50], [1, 0.52]], hi: [[0, 0.96], [1, 0.95]], k: 2 },
    mouth: [{ t: [0.60, 0.78], D: [[0, 0.42], [1, 0.42]], k: 1 }, { t: [0.09, 0.38], D: [[0, 0.60], [1, 0.54]], k: 0 }], plate: [0.45, 0.62], lid: 0.50, pipes: 0
  },
  offroad: {
    round: { d: 0.60, t: 0.70, r: 0.098 }, tail: { d: [0.66, 0.86], lo: [[0, 0.42], [1, 0.42]], hi: [[0, 0.80], [1, 0.80]], k: 2 },
    mouth: [{ t: [0.44, 0.92], D: [[0, 0.74], [1, 0.74]], k: 3 }, { t: [0.52, 0.86], D: [[0, 0.42], [1, 0.42]], k: 2, over: 1 }], plate: [0.22, 0.30], lid: 0.24, clad: 1, bumper: 1, pipes: 0
  },
  wedge: {
    lamp: { d: [0.44, 0.98], lo: [[0, 0.68], [0.4, 0.66], [1, 0.80]], hi: [[0, 0.72], [0.4, 0.80], [1, 0.88]], k: 0 }, tail: { d: [0.10, 0.92], lo: [[0, 0.755], [0.5, 0.735], [1, 0.75]], hi: [[0, 0.80], [0.6, 0.83], [1, 0.80]], k: 0 }, bar: [0.755, 0.80],
    mouth: [{ t: [0.09, 0.40], D: [[0, 0.40], [1, 0.34]], k: 0 }, { t: [0.09, 0.56], d: [0.52, 0.90], k: 0, cut: 0.22 }], plate: [0.46, 0.40], lid: 0.60, pipes: 2, vents: 1
  },
  mini: {
    round: { d: 0.74, t: 0.70, r: 0.088 }, tail: { d: [0.50, 0.90], lo: [[0, 0.56], [1, 0.58]], hi: [[0, 0.86], [1, 0.86]], k: 1 },
    mouth: [{ t: [0.52, 0.68], D: [[0, 0.40], [0.5, 0.46], [1, 0.42]], k: 0, frame: 1 }, { t: [0.09, 0.36], D: [[0, 0.58], [1, 0.52]], k: 0 }], plate: [0.42, 0.68], lid: 0.55, pipes: 0
  }
};
const CAR_GREY = { chrome: 0xd6d9dc, rim: 0xb9bec4, rimDark: 0x2c2e32 };

function carParts(K) {
  const { type, s, S, st, q, Q, full, on, U, vb, vt, dark, trim } = K, F = CAR_FACE[type], aF = S.atZ(s.axF + S.ra), aR = S.len - S.atZ(s.axR - S.ra), nF = v => v * aF, nR = v => S.len - v * aR, far = q <= 0;
  const LAY = full ? [0.0022, 0.0038, 0.0055, 0.007] : q === 1 ? [0.006, 0.009, 0.011, 0.013] : [0.011, 0.015, 0.018, 0.021], G0 = q < 0 ? null : 1;
  const uT = (d, t) => { const k = S.col(d); return t <= k.tA ? t / k.tA : 1 + (t - k.tA) / (1 - k.tA) * 0.9; }, skT = (d, t) => S.skin(d, uT(d, t)), skN = (d, t) => S.skinN(d, uT(d, t)), yOf = (d, t) => { const k = S.col(d); return k.yb + (k.yt - k.yb) * t; }, tOf = (d, y) => { const k = S.col(d); return (y - k.yb) / (k.yt - k.yb); };
  const deckP = (x, z) => [x, S.deck(x, z), z], deckN = (x, z) => S.deckN(x, z);
  // a patch on the hull. map(f, v) -> [d, t]; data: three numbers for the shader that hold for the whole of it; hue: what its corners carry instead of a color
  const patch = (kind, map, us, vs, lift, data, hue, one) => { const b = on(kind), P = (f, v) => { const m = map(f, v); return skT(m[0], m[1]); }, N = (f, v) => { const m = map(f, v); return skN(m[0], m[1]); }; if (data) { b.mk = (KIND[kind][0] | data[0] << 8 | data[1] << 16) >>> 0; b.ax = data[2]; } carSheet(b, P, N, us, vs, K.white, { push: lift, hue, one }); b.ax = 0; };
  const line = (path, w, o = {}) => { if (G0) carStrip(on(o.kind || 'matte', o.rough), o.P || skT, o.N || skN, path, w, o.c || K.gap, Object.assign({ lift: LAY[o.lay === undefined ? 0 : o.lay] }, o)); };
  K.gap = col(0x030303); const chrome = col(CAR_GREY.chrome), n1 = (a, b, c) => full ? c : q === 1 ? b : a, seq = (a, b, n) => carSpan(a, b, n), out = {};
  const ring = (map, n) => [].concat(seq(0, 1, n).map(f => map(f, 0)), seq(0, 1, n1(1, 2, 5)).slice(1).map(v => map(1, v)), seq(1, 0, n).slice(1).map(f => map(f, 1)), seq(1, 0, n1(1, 2, 5)).slice(1, -1).map(v => map(0, v)));
  const both = f => { f(1); f(-1); };

  // ---- lamps
  const lamp = (kind, L, at) => {
    const lo = pchip(L.lo), hi = pchip(L.hi), d0 = at(L.d[0]), d1 = at(L.d[1]), map = (f, v) => [d0 + (d1 - d0) * f, lerp(lo(f), hi(f), v)], w = Math.abs(d1 - d0), hue = (f, v) => { const m = map(f, 0), k = map(f, 1); return { r: f, g: v, b: Math.max(0.01, yOf(k[0], k[1]) - yOf(m[0], m[1])) }; };
    const nf = n1(3, 6, 18), md = map(0.62, 0)[0], cr = CAR_KT_T(S, md), kv = (cr - lo(0.62)) / (hi(0.62) - lo(0.62)), vs = seq(0, 1, n1(1, 2, 5)).filter(v => v === 0 || v === 1 || Math.abs(v - kv) > 0.09); if (kv > 0.06 && kv < 0.94) vs.push(kv); vs.sort((a, b) => a - b); patch(kind, map, seq(0, 1, nf), vs, LAY[1], [L.k, 0, Math.min(255, Math.round(w * 100))], hue); if (q > 0) line(ring(map, nf), full ? 0.007 : 0.012, { loop: true, lay: 2, c: K.gap, kind: 'gloss', round: 0.4 });
    const m = map(0.35, 0.5), p = skT(m[0], m[1]), a = map(0.35, 0), b = map(0.35, 1); return { x: p[0], y: p[1], z: p[2], w: w * 0.7, h: yOf(b[0], b[1]) - yOf(a[0], a[1]) };
  };
  const disc = R => {            // a round lamp, standing a little out of the body
    const d = nF(R.d), P0 = skT(d, R.t), y = P0[1], r = R.r, z = P0[2], b = on('gloss'), n = n1(8, 14, 32), A = seq(0, Math.PI * 2, n), zf = Math.max(z, skT(nF(R.d) - r, R.t)[2]) + 0.012, map = (a, v) => [P0[0] + Math.sin(a) * r * v, y + Math.cos(a) * r * v, zf];
    const bz = on(q > 0 ? 'chrome' : 'gloss', 0.15); carSheet(bz, (a, v) => { const k = v < 0.5 ? 1.10 : 1.0, p = map(a, k); p[2] = v < 0.5 ? zf - 0.055 : zf + 0.004; return p; }, a => V3.unit([Math.sin(a), Math.cos(a), 0.5]), A, [0, 1], chrome);
    const hd = on('head'); hd.mk = (KIND.head[0] | 3 << 8) >>> 0; hd.ax = Math.round(r * 200); carSheet(hd, (a, v) => { const p = map(a, v); p[2] -= 0.004 - 0.010 * (1 - v * v); return p; }, (a, v) => V3.unit([Math.sin(a) * v * 0.35, Math.cos(a) * v * 0.35, 1]), A, [0, 1], K.white, { hue: (a, v) => ({ r: 0.5 + 0.5 * Math.sin(a) * v, g: 0.5 + 0.5 * Math.cos(a) * v, b: r * 2 }) }); hd.ax = 0;
    return { x: P0[0], y, z: zf, w: r * 2, h: r * 2 };
  };

  // ---- openings: grilles and ducts
  for (const M of F.mouth) {
    if (q < 0 && M !== F.mouth[0]) continue; let map, us; const [t0, t1] = M.t;
    if (M.D) { const D = pchip(M.D); map = (f, v) => [nF(D(v)) * f, lerp(t0, t1, v)]; us = seq(0, 1, n1(2, 4, 12)); } else map = (f, v) => [nF(lerp(M.d[0] + (1 - v) * 0.04, M.d[1] - v * (M.cut || 0), f)), lerp(t0, t1, v)], us = seq(0, 1, n1(1, 3, 6));
    const vs = seq(0, 1, n1(2, 3, 9)), hue = (f, v) => { const m = map(f, v); return { r: m[0], g: yOf(m[0], m[1]) - yOf(m[0], t0), b: v }; }, hh = yOf(nF(0.2), t1) - yOf(nF(0.2), t0);
    patch('grille', map, us, vs, LAY[M.over ? 1 : 0], [M.k, M.frame ? 1 : 0, Math.min(255, Math.round(hh * 200))], hue);
    if (q > 0) { const e = [].concat(vs.map(v => map(1, v)), M.D ? us.slice().reverse().slice(1).map(f => map(f, 1)) : us.slice().reverse().slice(1).map(f => map(f, 1)).concat(vs.slice().reverse().slice(1).map(v => map(0, v)))), lowEdge = us.map(f => map(f, 0)); const path = M.frame ? lowEdge.concat(e.slice(1)) : lowEdge.concat(e.slice(1)); line(path, M.frame ? (full ? 0.016 : 0.022) : full ? 0.010 : 0.016, { lay: 2, kind: M.frame ? 'chrome' : 'gloss', rough: M.frame ? 0.16 : 0.3, c: M.frame ? chrome : col(0x0a0a0b), round: 0.9 }); }
  }
  out.hl = F.round ? disc(Object.assign({}, F.round)) : lamp('head', F.lamp, nF); out.tl = lamp('tail', F.tail, nR);
  if (F.bar) { const d = nR(F.tail.d[0] + 0.004), map = (f, v) => [lerp(S.len, d, f), lerp(F.bar[0], F.bar[1], v)]; patch('tail', map, seq(0, 1, n1(1, 2, 8)), seq(0, 1, n1(1, 1, 3)), LAY[1], [3, 0, Math.min(255, Math.round((S.len - d) * 100))], (f, v) => ({ r: f, g: v, b: yOf(S.len, F.bar[1]) - yOf(S.len, F.bar[0]) })); }
  {                              // the brake light over the rear glass, a strip on the edge of the roof
    const v0 = vt - 0.012, v1 = vt + 0.012, y = 0.02; if (!far && !s.bed) { const b = on('tail'); b.mk = (KIND.tail[0] | 4 << 8) >>> 0; b.ax = 30; carSheet(b, (f, v) => S.wall(3 - 0.34 * f, lerp(v0, v1, v) - 0.035), (f, v) => S.wallN(3 - 0.34 * f, vt), seq(0, 1, n1(1, 2, 6)), [0, 1], K.white, { push: LAY[1], hue: (f, v) => ({ r: f, g: v, b: y }) }); b.ax = 0; }
  }
  // ---- number plates
  const plate = (dir, t) => { const d = dir > 0 ? 0 : S.len, y = yOf(d, t), z = skT(d, t)[2] + dir * (full ? 0.012 : 0.018); if (!full) { const b = on('plate'), w = 0.155, h = 0.0775, c = (x, v) => ({ r: 0.5 - dir * x / 0.31, g: 0.5 + v / 0.155, b: 0 }), N = [0, 0, dir], P = (x, v) => [[x, y + v, z], N, c(x, v)]; b.ax = 0; carTri(b, P(-w, -h), P(w, -h), P(w, h), 1); carTri(b, P(-w, -h), P(w, h), P(-w, h), 1); } return { y, z }; };
  out.plateF = plate(1, F.plate[0]); out.plateR = plate(-1, F.plate[1]);
  if (q > 0) for (const [p, dir] of [[out.plateF, 1], [out.plateR, -1]]) on('matte', 0.5).rbox(0, p.y, p.z - dir * 0.010, 0.325, 0.170, 0.012, 0, col(0x0b0b0c), 0.004);

  // ---- shut lines
  const gw = full ? 0.0052 : 0.010, hoodD = S.atZ(S.zg1 + 0.05), skU = S.skin, skUN = S.skinN, lineU = (path, w) => line(path, w || gw, { P: skU, N: skUN, lay: 0 });
  if (q > 0) {
    const nz = nF(0.86), hoodE = d => d > nz ? 1.72 : lerp(1.10, 1.72, smooth01(nF(0.30), nz, d)); lineU(U.filter(d => d <= hoodD).map(d => [d, hoodE(d)]));                                   // the hood
    const T0 = 0.985, sill = 0.112; s.doors.forEach((z, i) => {
      const front = i === 0, rear = i === s.doors.length - 1 && i > 0, path = []; for (const t of full ? carSpan(sill, T0, 24) : carSpan(sill, T0, 6)) { let zz = z; if (front) zz -= 0.05 * Math.pow(1 - t, 2); if (rear) zz += 0.10 * Math.pow(1 - t, 1.6); const d = S.atZ(zz), y = yOf(d, t), l = S.lip(d); if (l > 0 && y < l + 0.004) continue; path.push([d, t]); } if (path.length > 1) line(path, gw); });
    if (!s.bed || true) { const a = S.atZ(s.doors[0] - 0.05), b = S.atZ(s.doors[s.doors.length - 1] + 0.10), path = U.filter(d => d > a && d < b).map(d => [d, sill]); if (path.length > 1) line(path, gw); }
    // bumpers: from the wheel arch to the lamp
    const cut = (sg, ax, n, t0, t1) => { const d0 = S.atZ(ax + sg * (S.ra * 0.86)), d1 = n; const ys = S.ya + S.ra * 0.52; const p = seq(0, 1, n1(1, 3, 8)).map(f => { const d = lerp(d0, d1, f); return [d, lerp(tOf(d0, ys + 0.02), t1, Math.pow(f, 0.8))]; }); line(p, gw); };
    if (!F.round) cut(1, s.axF, nF(F.lamp.d[1] - 0.02), 0, pchip(F.lamp.lo)(0.96)); cut(-1, s.axR, nR(F.tail.d[1] - 0.02), 0, pchip(F.tail.lo)(0.96));
    // the lid of the trunk, or the tailgate: down beside the plate, across under it
    const dl = nR(Math.max(F.tail.d[0] + 0.10, 0.44)), v = F.lid + 0.02, up = seq(v, 0.97, n1(1, 3, 10)).map(t => [dl, t]); line(up.concat([]), gw); line(U.filter(d => d > dl + 0.02).concat([dl]).sort((a, b) => a - b).map(d => [d, v]), gw);
    if (!s.bed && S.zg0 - S.zR > 0.35) lineU(U.filter(d => d >= S.atZ(S.zg0 - 0.02) && d <= dl).map(d => [d, 1.75]).concat([[dl, 1.0]]));
    else if (!s.bed) lineU([[dl, 1.0], [dl, 1.5], [dl, 2.0]]);
    // the flap over the filler
    if (full) { const z = s.axR + S.ra * 0.10, y = S.ya + S.ra + 0.085, d = S.atZ(z), r = 0.062, p = []; for (let i = 0; i < 20; i++) { const a = i / 20 * Math.PI * 2, e = 2 / 3.2, cx = Math.sign(Math.cos(a)) * Math.pow(Math.abs(Math.cos(a)), e), sy = Math.sign(Math.sin(a)) * Math.pow(Math.abs(Math.sin(a)), e); const dd = d + cx * r * 1.05; p.push([dd, tOf(dd, y + sy * r)]); } if (p.every(a => a[1] < 0.96)) line(p, 0.004, { loop: true, one: -1 }); }
  }

  // ---- the side windows: the pillars between them, and the strips round them
  const [pa0, pa1] = st.pa, [pc0, pc1] = st.pc, B = K.blk || col(0x0b0c0d), pAt = (z, v) => { let p = 1.5; for (let i = 0; i < 3; i++) { const k = S.cap(p); p = S.pOf(z, lerp(k.y0, k.yA, v)); } return p; };
  if (!full || true) for (const z of s.pillars) { const w = 0.05, us = seq(-1, 1, 2), vs = seq(0, 1, n1(1, 2, 5)), pz = v => lerp(z, z - 0.035, v), V = v => lerp(vb(pAt(z, 0.3)), vt, v); carSheet(on('gloss', 0.16), (u, v) => S.wall(pAt(pz(v) + u * w * (1 - 0.18 * v), V(v)), V(v)), (u, v) => S.wallN(pAt(pz(v), V(v)), V(v)), us, vs, B, { push: LAY[0] }); }
  if (q > 0) {
    const ps = seq(pa1, pc0, n1(2, 6, 18)), lift = LAY[1], bright = !!(F.mouth[0].frame && type !== 'mini'), tc = bright ? chrome : B, tk = bright ? 'chrome' : 'gloss';
    carStrip(on(tk, bright ? 0.18 : 0.3), S.wall, S.wallN, ps.map(p => [p, vb(p) - 0.004]), full ? 0.013 : 0.018, tc, { lift, round: 0.8 }); carStrip(on(bright && type !== 'suv' ? 'chrome' : 'gloss', 0.2), S.wall, S.wallN, ps.map(p => [p, vt + 0.004]), full ? 0.010 : 0.014, bright && type !== 'suv' ? chrome : B, { lift, round: 0.8 });
    for (const e of [[pa1, 0.012], [pc0, 0.012]]) carStrip(on('gloss', 0.3), S.wall, S.wallN, seq(vb(e[0]), vt, n1(1, 3, 8)).map(v => [e[0], v]), e[1], B, { lift: LAY[0], round: 0.5 });
    // a black border inside the edge of the windscreen and the rear glass
    for (const [a, b] of [[0, pa0], [pc1, 3]]) { const e = a === 0 ? b : a; carStrip(on('gloss', 0.12), S.wall, S.wallN, seq(vb(e) + 0.02, vt, n1(1, 3, 10)).map(v => [e + (a === 0 ? -0.022 : 0.022), v]), 0.03, B, { lift: LAY[0] * 0.5 }); const pp = seq(a, b, n1(2, 5, 14)); for (const [v, w] of [[0.03, 0.035], [-0.018, 0.035]]) carStrip(on('gloss', 0.12), S.wall, S.wallN, pp.map(p => [p, v > 0 ? vb(p) + v : vt + v]), w, B, { lift: LAY[0] * 0.5 }); }
  }

  // ---- mirrors, handles, wipers, aerial, exhausts
  if (q >= 0) {
    const p = pa1 + 0.10, k = S.cap(p), y = k.yb + 0.075, M = S.wall(p, S.vOf(p, k.yb + 0.03)), big = s.W > 1.89 && s.top[2][1] > 1 ? 1.18 : 1, a = 0.098 * big, b = 0.066 * big, c = 0.062, cx = M[0] + 0.135, cz = M[2] + 0.02, sp = (v, e) => Math.sign(v) * Math.pow(Math.abs(v), e), e1 = 0.75;
    const pod = k => (u, v) => { const ca = Math.cos(v), sa = Math.sin(v); return [cx + a * k * sp(ca, e1), y + b * k * sp(sa, 0.9) * sp(Math.sin(u), e1), cz + Math.max(-0.028, c * sp(sa, 0.9) * sp(Math.cos(u), e1) + 0.012 * (1 - ca))]; }, un = n1(6, 10, 26), vn = n1(3, 6, 16);
    const f = pod(1), cen = [cx, y, cz + 0.008], nor = (u, v) => { const n = skinNormal(f, u, clamp(v, 0.08, 3.06), 0.02, 0.02), P = f(u, v), o = V3.sub(P, cen); return V3.dot(n, o) < 0 ? [-n[0], -n[1], -n[2]] : n; };
    carSheet(on('body'), f, nor, seq(0, Math.PI * 2, un).map(u => u + 0.001), seq(0.0, Math.PI, vn), K.white); const g = on('chrome', 0.02), gl = col(0x9fb0bb), zg = cz - 0.0295, el = (u, v) => [cx + a * 0.86 * v * sp(Math.cos(u), 0.6), y + b * 0.82 * v * sp(Math.sin(u), 0.6), zg]; carSheet(g, el, () => V3.unit([-0.20, 0.13, -1]), seq(0, Math.PI * 2, n1(4, 8, 20)), [0, 1], gl);
    const sb = on('gloss', 0.4); both(sx => { const q0 = [sx * (M[0] - 0.02), y - 0.055, M[2] + 0.01], q1 = [sx * (cx - a * 0.55), y - 0.045, cz + 0.005]; sb.pipe([q0, [(q0[0] + q1[0]) / 2, y - 0.062, (q0[2] + q1[2]) / 2], q1], [0.024, 0.019, 0.016], B, n1(4, 5, 8)); });
    out.mirror = { x: cx, y, z: cz };
  }
  const hz = s.doors.slice(1).map(z => z + 0.16); if (s.doors.length === 3) hz[1] = s.doors[2] + 0.10; out.handles = [];
  for (const z of hz) {
    const d = S.atZ(z), t = Math.min(0.90, CAR_KT_T(S, d) + 0.085), P = skT(d, t); out.handles.push([P[0], P[1], P[2]]); if (q <= 0) continue; const L = 0.095, N = skN(d, t), up = (f, o) => { const dd = d - f * L; return V3.mad(skT(dd, t), skN(dd, t), o); }, pts = [up(-1, 0.0), up(-0.86, 0.018), up(-0.4, 0.026), up(0.4, 0.026), up(0.86, 0.018), up(1, 0.0)];
    const hb = on('body'), sx = pts.map(p => p); both(m => hb.pipe(sx.map(p => [m * p[0], p[1], p[2]]), [0.010, 0.012, 0.0125, 0.0125, 0.012, 0.010], K.white, n1(4, 4, 8))); if (full) { const cup = on('gloss', 0.5); carSheet(cup, (u, v) => { const dd = d + Math.cos(u) * 0.052 * v, tt = t + Math.sin(u) * 0.030 * v / (S.col(d).yt - S.col(d).yb); return skT(dd, tt); }, (u, v) => N, seq(0, Math.PI * 2, 16), [0, 1], col(0x101112), { push: 0.0012 }); }
  }
  if (q > 0) {
    const w = on('matte', 0.5), wl = [[0.10, 0.10, 0.62], [0.62, 0.10, 0.60]]; for (const [p0, , p1] of [[0.02, 0, 0.56], [-0.62, 0, -0.04]]) { const pt = seq(0, 1, n1(1, 3, 8)).map(f => { const p = lerp(p0, p1, f), v = vb(Math.abs(p)) + 0.035 + 0.10 * Math.sin(f * 1.3); return V3.mad(S.wall(p, v), S.wallN(p, v), full ? 0.012 : 0.016); }); w.pipe(pt, full ? 0.0055 : 0.008, col(0x0a0a0a), n1(3, 3, 5)); }
    if (type !== 'offroad' && type !== 'van') { const z0 = S.zr0 + 0.13, b = on('gloss', 0.22), fin = (u, v) => { const y = S.roof(0, z0), k = Math.pow(1 - u, 0.6), L = 0.085 * k + 0.012, zc = z0 - 0.055 * u; return [0.022 * Math.sin(v) * (0.25 + 0.75 * k), y - 0.008 + 0.062 * u, zc + L * Math.cos(v)]; }; carSheet(b, fin, (u, v) => V3.unit([Math.sin(v), 0.35, Math.cos(v) * 0.5]), seq(0, 1, n1(1, 2, 7)), seq(0, Math.PI, n1(3, 5, 14)), B); }
    const pr = F.pipes; if (pr) { const yb = S.col(S.len).yb, b = on('chrome', 0.16); for (const x of pr > 1 ? [0.36, 0.48] : [0.52]) both(m => { const n = n1(6, 10, 24), z = skT(S.atXR(x), 0.10)[2] + 0.012; const c = [m * x, yb + 0.022, 0], r = pr > 1 ? 0.040 : 0.034; const tube = (r0, r1, z0, z1, cc, kd, inn) => { const bb = on(kd[0], kd[1]); for (let i = 0; i < n; i++) { const A = i / n * 6.2832, D = (i + 1) / n * 6.2832, V = (a, rr, zz) => [[c[0] + Math.sin(a) * rr * (pr > 1 ? 1 : 1.35), c[1] + Math.cos(a) * rr, zz], inn ? [-Math.sin(a), -Math.cos(a), 0] : [Math.sin(a), Math.cos(a), 0], cc]; carTri(bb, V(A, r0, z0), V(D, r0, z0), V(D, r1, z1), 1); carTri(bb, V(A, r0, z0), V(D, r1, z1), V(A, r1, z1), 1); } }; tube(r, r, z - 0.03, z + 0.14, chrome, ['chrome', 0.16]); tube(r * 0.86, r * 0.86, z - 0.03, z + 0.12, col(0x050505), ['matte', 0.9], true); tube(r, r * 0.86, z - 0.03, z - 0.0301, chrome, ['chrome', 0.16]); const bb = on('matte', 0.9); const e = [c[0], c[1], z + 0.05]; for (let i = 0; i < n; i++) { const A = i / n * 6.2832, D = (i + 1) / n * 6.2832, V = a => [[c[0] + Math.sin(a) * r * 0.9 * (pr > 1 ? 1 : 1.35), c[1] + Math.cos(a) * r * 0.9, z + 0.05], [0, 0, -1], col(0x020202)]; carTri(bb, [e, [0, 0, -1], col(0x020202)], V(A), V(D), 1); } }); }
  }
  // ---- the lower tail: a dark panel with fins; reflectors. Cladding round the arches of the taller ones
  if (q >= 0) { const map = (f, v) => [lerp(S.len, nR(0.62 - 0.10 * v), f), lerp(0.0, F.pipes ? 0.20 : 0.15, v)]; patch('matte', map, seq(0, 1, n1(2, 3, 10)), seq(0, 1, n1(1, 2, 4)), LAY[0], null, () => trim); }
  if (q > 0) { const map = (f, v) => [nR(lerp(0.60, 0.80, f)), lerp(0.235, 0.275, v)]; patch('tail', map, seq(0, 1, 3), [0, 1], LAY[1], [5, 0, 20], (f, v) => ({ r: f, g: v, b: 0.02 })); if (!F.bright) { const m2 = (f, v) => [nF(lerp(0.0, 0.92, f)), lerp(0.0, 0.055, v)]; patch('gloss', m2, seq(0, 1, n1(2, 5, 14)), [0, 1], LAY[2], null, () => B); } }
  if (F.clad && q >= 0) for (const ax of [s.axF, s.axR]) { const A = seq(-0.12, Math.PI + 0.12, Math.max(4, Q.na)), at = (a, r) => { const z = ax + r * Math.cos(a), y = Math.max(S.ya + r * Math.sin(a), S.col(S.atZ(z)).yb + 0.002), d = S.atZ(z); return [d, tOf(d, y)]; }; carSheet(on('matte', 0.62), (a, v) => { const m = at(a, S.ra + 0.002 + 0.060 * v); return skT(m[0], m[1]); }, (a, v) => { const m = at(a, S.ra + 0.03 + 0.03 * v); return skN(m[0], m[1]); }, A, [0, 0.5, 1], trim, { push: LAY[2] + 0.004 }); carSheet(on('matte', 0.62), (a, v) => { const m = at(a, S.ra + 0.062), P = skT(m[0], m[1]), N = skN(m[0], m[1]); return V3.mad(P, N, (LAY[2] + 0.004) * v); }, a => V3.unit([0.3, Math.sin(a), Math.cos(a)]), A, [0, 1], trim); }
  if (F.bumper) { const b = on('matte', 0.55), yF = yOf(0, 0.18), zF = S.zF + 0.055, yR = yOf(S.len, 0.10), zR = S.zR - 0.055, bc = col(0x17181a); for (const [y, z, sg] of [[yF, zF, 1], [yR, zR, -1]]) { b.rbox(0, y, z, s.W - 0.16, 0.15, 0.15, 0, bc, 0.03); both(m => { b.rbox(m * (s.W / 2 - 0.16), y + 0.012, z - sg * 0.085, 0.30, 0.17, 0.20, m * sg * 0.35, bc, 0.03); b.rbox(m * 0.34, y - 0.005, z + sg * 0.085, 0.035, 0.06, 0.05, 0, col(0xa01818), 0.01); }); } }
  if (F.vents && q > 0) { const z0 = S.zg0 + 0.02, b = on('matte', 0.7); for (let i = 0; i < 5; i++) { const z = lerp(S.zR + 0.22, S.zg0 - 0.06, i / 4), x = 0.46 - i * 0.012; b.rbox(0, S.deck(0, z) + 0.006, z, x * 2, 0.012, 0.075, 0, col(0x0a0a0b), 0.004, -0.18); } }
  if (type === 'suv' || type === 'wagon') { if (q > 0) { const bar = on('gloss', 0.3), c = B, x = S.xe - 0.075, zz = seq(S.zr0 + 0.16, S.zr1 - 0.14, n1(2, 4, 10)); both(m => { const L = zz.map((z, i) => { const e = Math.min(1, Math.min(i, zz.length - 1 - i) / (zz.length > 6 ? 1.6 : 1)); return [m * x, S.roof(x, z) + 0.002 + 0.026 * e, z]; }); bar.pipe(L, full ? 0.011 : 0.014, c, n1(3, 4, 8)); }); } }
  if (F.bright && q > 0) { const T = Q.T.filter(t => t >= 0.049 && t < 0.43).map(t => d => Math.max(S.low(d), S.row(d, t))), a = nF(0.97), b = nR(0.90); for (const L of [U.filter(d => d <= a), U.filter(d => d >= b)]) carSheet(on('chrome', 0.20), S.skin, S.skinN, L, T, chrome, { push: LAY[0] * 0.6 }); }      // bright bumpers, cut just as the body under them is

  // ---- the wheels, and what is inside
  const ww = s.ww || (s.W > 1.89 ? 0.245 : 0.225), wx = s.W / 2 - 0.012 - ww / 2; out.ww = ww; out.wheels = [[-wx, s.axF], [wx, s.axF], [-wx, s.axR], [wx, s.axR]];
  if (full) carInside(K, out); else { const pb = K.one, n0 = pb.i.length; carSeats(K, out); out.hub0 = pb.i.length * 3; for (const z of [s.axF, s.axR]) carWheel(on, s, q, { x: wx, z, ww, r: S.wr }); out.wx = wx; }
  return out;
}
const CAR_KT_T = (S, d) => { const u = S.row(d, CAR_KT), k = S.col(d); return u * k.tA; };      // how far up the crease in the side is, there

// ----------------------------------------------------------------------------- wheels
// The right-hand wheel (and its mirror image, unless o.one says which side only), standing at o.x, o.z, or round the middle of itself (o.own). o.rim: its color. What does not turn with it, the brake's caliper, is left to carCaliper
function carWheel(on, s, q, o = {}) {
  const r = o.r, w = o.ww / 2, rs = r * (s.ww > 0.28 ? 0.60 : r > 0.36 ? 0.66 : 0.70), X = o.x || 0, Y = o.own ? 0 : r, Z = o.z || 0, seg = q < 0 ? 8 : q < 1 ? 10 : q < 2 ? 16 : 48, A = carSpan(0, Math.PI * 2, seg), full = q > 1;
  const rev = (kind, rough, prof, c) => {       // turned round the axle: prof [[across, how far from the middle, 1: an edge here], ...], from the inside over the tread to the outside
    const pb = on(kind, rough), n = prof.length, sn = []; for (let i = 0; i + 1 < n; i++) { const a = prof[i + 1][0] - prof[i][0], b = prof[i + 1][1] - prof[i][1], l = Math.hypot(a, b) || 1; sn.push([-b / l, a / l]); }
    const nor = (i, k) => { const m = sn[k], e = sn[i > k ? k + 1 : k - 1]; if (!e || prof[i][2]) return m; const a = m[0] + e[0], b = m[1] + e[1], l = Math.hypot(a, b) || 1; return [a / l, b / l]; }, V = (i, k, a) => { const N = nor(i, k), sa = Math.sin(a), ca = Math.cos(a), P = prof[i]; return [[X + P[0], Y + ca * P[1], Z + sa * P[1]], [N[0], N[1] * ca, N[1] * sa], c]; };
    for (let k = 0; k + 1 < n; k++) for (let j = 0; j < seg; j++) { const a = V(k, k, A[j]), b = V(k + 1, k, A[j]), d = V(k + 1, k, A[j + 1]), e = V(k, k, A[j + 1]); if (prof[k + 1][1] > 1e-4) carTri(pb, a, b, d, o.one); if (prof[k][1] > 1e-4) carTri(pb, a, d, e, o.one); }
  };
  const rub = col(0x0e0e0f), rimC = o.rim === undefined ? col(CAR_GREY.rim) : col(o.rim), inC = o.rim === undefined ? col(0x3c3f44) : col(0x141517), blk = col(0x040404), m = (r + rs) / 2;
  if (full) rev('tread', 0.86, [[-0.80 * w, rs, 1], [-0.97 * w, m], [-0.97 * w, r - 0.045], [-0.88 * w, r - 0.016], [-0.72 * w, r - 0.0035], [-0.3 * w, r], [0.3 * w, r], [0.72 * w, r - 0.0035], [0.88 * w, r - 0.016], [0.97 * w, r - 0.045], [w, m + 0.004], [0.965 * w, rs + 0.022], [0.90 * w, rs + 0.006, 1]], rub);
  else rev('tread', 0.86, q < 1 ? [[-0.85 * w, r, 1], [0.80 * w, r], [w, m + 0.02], [0.92 * w, rs, 1]] : [[-0.80 * w, rs, 1], [-0.95 * w, r - 0.03], [-0.72 * w, r], [0.72 * w, r], [0.96 * w, r - 0.03], [w, m], [0.92 * w, rs, 1]], rub);
  if (q < 1) { rev('matte', 0.8, [[0.92 * w, rs, 1], [0.5 * w, 0]], blk); }
  else if (!full) { rev('steel', 0.3, [[0.92 * w, rs, 1], [0.88 * w, rs - 0.018, 1], [0.1 * w, rs - 0.02, 1]], rimC); rev('matte', 0.8, [[0.1 * w, rs, 1], [0.05 * w, 0]], col(0x1c1d1f)); }
  else {
    rev('steel', 0.22, [[0.90 * w, rs + 0.006, 1], [0.925 * w, rs + 0.004, 1], [0.92 * w, rs - 0.006, 1], [0.84 * w, rs - 0.011]], rimC); rev('pmetal', 0.35, [[0.84 * w, rs - 0.011, 1], [0.60 * w, rs - 0.024], [-0.72 * w, rs - 0.030, 1]], inC);
    rev('matte', 0.9, [[-0.72 * w, rs, 1], [-0.70 * w, 0]], blk); rev('steel', 0.34, [[0.02 * w, rs * 0.72, 1], [0.06 * w, rs * 0.72, 1], [0.06 * w, 0.082, 1], [0.24 * w, 0.076, 1], [0.24 * w, 0]], col(0x8d9094));
    rev('gloss', 0.25, [[0.10 * w, 0.064], [0.66 * w, 0.060], [0.72 * w, 0.054, 1], [0.70 * w, 0.034, 1], [0.76 * w, 0.030, 1], [0.78 * w, 0.0]], o.rim === undefined ? rimC : inC);
  }
  // five pairs of spokes, a little hollow toward the middle
  const Rp = q < 1 ? 5 : 10, r0 = full ? 0.050 : 0.03, r1 = rs - (full ? 0.008 : 0.014), n = full ? 7 : 1, pf = on(q < 1 ? 'pmetal' : 'steel', 0.26), sideP = full ? on('gloss', 0.3) : null;
  const at = (k, u, side, back) => { const g = Math.floor(k / (Rp / 5)) * Math.PI * 0.4, h = Rp > 5 ? (k % 2 ? 1 : -1) * lerp(0.30, 0.165, u) : 0, R = lerp(r0, r1, u), hw = (full ? lerp(0.0125, 0.0145, u) * (1 - 0.35 * Math.sin(u * Math.PI)) : q < 1 ? lerp(0.030, 0.042, u) : 0.0155) * (back ? 1.35 : 1), x = w * (0.70 - 0.16 * Math.sin(u * Math.PI * 0.8) + 0.20 * u * u) - (back ? 0.026 : 0), a = g + h, ca = Math.cos(a), sa = Math.sin(a); return [X + (full ? x : 0.84 * w), Y + ca * R - sa * hw * side, Z + sa * R + ca * hw * side]; };
  const put = (kind, rough, a, b, c, d, N, cl) => { const pb = on(kind, rough); carTri(pb, [a, N, cl], [b, N, cl], [c, N, cl], o.one); carTri(pb, [a, N, cl], [c, N, cl], [d, N, cl], o.one); };
  for (let k = 0; k < Rp; k++) for (let i = 0; i < n; i++) {
    const u = i / n, v = (i + 1) / n, a = at(k, u, -1), b = at(k, v, -1), c = at(k, v, 1), d = at(k, u, 1), g = V3.cross(V3.sub(b, a), V3.sub(d, a)), N = V3.unit(g[0] < 0 ? [-g[0], -g[1], -g[2]] : g); put(q < 1 ? 'pmetal' : 'steel', 0.26, a, b, c, d, N, rimC);
    if (full) for (const sd of [-1, 1]) { const p = at(k, u, sd), p1 = at(k, v, sd), q0 = at(k, u, sd, 1), q1 = at(k, v, sd, 1), e = V3.unit(V3.sub(at(k, u, sd), at(k, u, -sd))); put('gloss', 0.3, p, p1, q1, q0, V3.unit([0.35, e[1], e[2]]), inC); }
  }
  if (full) { const nut = (a, rr) => { const c = [X + 0.705 * w, Y + Math.cos(a) * 0.043, Z + Math.sin(a) * 0.043]; for (let j = 0; j < 6; j++) { const p = t => [c[0] + 0.004, c[1] + Math.cos(t) * rr, c[2] + Math.sin(t) * rr], t0 = j / 6 * 6.2832, t1 = (j + 1) / 6 * 6.2832; carTri(on('chrome', 0.3), [[c[0] + 0.006, c[1], c[2]], [1, 0, 0], blk], [p(t0), [1, 0, 0], col(0x8a8d90)], [p(t1), [1, 0, 0], col(0x8a8d90)], o.one); } }; for (let k = 0; k < 5; k++) nut(k * Math.PI * 0.4 + 0.63, 0.0095); }
}
function carCaliper(on, r, ww, front, one, c) {      // the brake's caliper, which steers with its wheel but does not turn with it (round the middle of the wheel)
  const w = ww / 2, rs = r * 0.70, a0 = (front ? -1 : 1) * Math.PI / 2, n = 6, pb = on('gloss', 0.32), at = (f, R, x) => { const a = a0 + (f - 0.5) * 0.95; return [x, Math.cos(a) * R, Math.sin(a) * R]; }, R0 = rs * 0.44, R1 = rs * 0.80, x0 = -0.10 * w, x1 = 0.34 * w, q = (a, b, d, e, N) => { carTri(pb, [a, N, c], [b, N, c], [d, N, c], one); carTri(pb, [a, N, c], [d, N, c], [e, N, c], one); };
  for (let i = 0; i < n; i++) { const f = i / n, g = (i + 1) / n, m = at((f + g) / 2, 1, 0), O = [0, m[1], m[2]]; q(at(f, R0 + 0.012, x1), at(g, R0 + 0.012, x1), at(g, R1 - 0.012, x1), at(f, R1 - 0.012, x1), [1, 0, 0]); q(at(f, R1 - 0.012, x1), at(g, R1 - 0.012, x1), at(g, R1, x1 - 0.014), at(f, R1, x1 - 0.014), V3.unit([1, m[1], m[2]])); q(at(f, R1, x1 - 0.014), at(g, R1, x1 - 0.014), at(g, R1, x0), at(f, R1, x0), O); q(at(f, R0 + 0.012, x1), at(g, R0 + 0.012, x1), at(g, R0, x1 - 0.014), at(f, R0, x1 - 0.014), V3.unit([1, -m[1], -m[2]])); }
  for (const f of [0, 1]) { const N = V3.unit(V3.sub(at(f, 0.1, 0), at(1 - f, 0.1, 0))); q(at(f, R0, x0), at(f, R1, x0), at(f, R1, x1), at(f, R0, x1), N); }
}

// ----------------------------------------------------------------------------- inside
// Seats, dash and a dark tub: what is seen through the windows of a car that is not the player's
function carSeats(K, out) {
  const { s, S, q, on } = K, c = s.cabin, oy = c[3][1] - 1.0, oz = S.zg1 - 0.85; out.oy = oy; out.oz = oz; if (q < 1) return; const y0 = 0.42, y1 = S.yBase(0) - 0.01, x = S.w - 0.10, z0 = S.zg0 + 0.06, z1 = S.zg1 - 0.02, b = on('cloth'), k1 = col(0x0c0d0e), k2 = col(0x1d1c1b);
  const wallQ = (P, N) => { carTri(b, [P[0], N, k1], [P[1], N, k1], [P[2], N, k1]); carTri(b, [P[0], N, k1], [P[2], N, k1], [P[3], N, k1]); };
  wallQ([[x, y0, z0], [x, y0, z1], [x, y1, z1], [x, y1, z0]], [-1, 0, 0]); wallQ([[0, y0, z0], [x, y0, z0], [x, y1, z0], [0, y1, z0]], [0, 0, 1]); wallQ([[0, y0, z1], [x, y0, z1], [x, y1, z1], [0, y1, z1]], [0, 0, -1]); wallQ([[0, y0, z0], [x, y0, z0], [x, y0, z1], [0, y0, z1]], [0, 1, 0]);
  const P = K.ps.flat().filter((p, i, A) => !i || p > A[i - 1] + 1e-6); carSheet(on('cloth'), S.roofAt, () => [0, -1, 0], P, [0, 1], col(0x57534d), { push: 0.02 });
  b.box(0, y1 - 0.02, z1 - 0.20, x * 2, 0.10, 0.42, 0, k1, 0.1); for (const sx of [-0.37, 0.37]) { b.rbox(sx, 0.52 + oy, -0.05 + oz, 0.48, 0.16, 0.50, 0, k2, 0.05); b.rbox(sx, 0.86 + oy, -0.34 + oz, 0.46, 0.62, 0.13, 0, k2, 0.05, -0.2); b.rbox(sx, 1.21 + oy, -0.42 + oz, 0.25, 0.17, 0.09, 0, k2, 0.04, -0.2); }
  if (S.zc1 < -1.4 + oz) { b.rbox(0, 0.52 + oy, -0.98 + oz, s.W - 0.42, 0.16, 0.5, 0, k2, 0.05); b.rbox(0, 0.84 + oy, -1.24 + oz, s.W - 0.42, 0.56, 0.13, 0, k2, 0.05, -0.25); }
  const n = 12, sw = (r, a) => { const p = [-0.37 + Math.sin(a) * r, Math.cos(a) * r, 0], cs = Math.cos(0.44), sn = Math.sin(0.44); return [p[0], 0.96 + oy + p[1] * cs, 0.47 + oz + p[1] * sn]; }; on('gloss', 0.5).pipe(Array.from({ length: n + 1 }, (_, i) => sw(0.175, i / n * 6.2832)), 0.014, k1, 4);
}
// a cushion: a rounded block; tilt: leaning back. on(kind, rough): the batch it goes to
function carPad(on, kind, x, y, z, a, b, d, tilt, cl, o = {}) {
  const e = o.e || 0.32, n = o.n || 14, m = o.m || 8, ct = Math.cos(tilt), st = Math.sin(tilt), sp = (v, e) => Math.sign(v) * Math.pow(Math.abs(v), e), f = (u, v) => { const cv = sp(Math.cos(v), e), X = a * cv * sp(Math.cos(u), e), Y = b * sp(Math.sin(v), e), Z = d * cv * sp(Math.sin(u), e); return [x + X, y + Y * ct + Z * st, z - Y * st + Z * ct]; }, g = (u, v) => { const k = 2 - e, X = sp(Math.cos(v), k) * sp(Math.cos(u), k) / a, Y = sp(Math.sin(v), k) / b, Z = sp(Math.cos(v), k) * sp(Math.sin(u), k) / d; return V3.unit([X, Y * ct + Z * st, -Y * st + Z * ct]); };
  carSheet(on(kind, o.rough), f, g, carSpan(0, Math.PI * 2, n).map(u => u + 0.01), carSpan(-Math.PI / 2, Math.PI / 2, m), cl, { one: o.one });
}
// A front seat. y, z: the middle of its cushion; t: how far its back leans; one: 1 the right one, -1 the left one, or both
function carChair(on, y, z, t, one) {
  const x = 0.37, w = 0.255, seat = col(0x2a2624), inlay = col(0x4b433c), dark = col(0x101113), chrome = col(CAR_GREY.chrome), ct = Math.cos(t), st = Math.sin(t), B = (h, f) => [y + 0.075 + h * ct + f * st, z - 0.20 - h * st + f * ct], pad = (kind, x, y, z, a, b, d, tilt, cl, o) => carPad(on, kind, x, y, z, a, b, d, tilt, cl, Object.assign({ one }, o));
  pad('cloth', x, y, z + 0.02, w * 0.74, 0.075, 0.255, 0.07, inlay); for (const sx of [-1, 1]) { pad('cloth', x + sx * w * 0.83, y + 0.022, z + 0.01, w * 0.21, 0.082, 0.25, 0.07, seat, { n: 12, m: 6 }); const p = B(0.27, 0.030); pad('cloth', x + sx * w * 0.80, p[0], p[1], w * 0.21, 0.24, 0.070, t, seat, { n: 12, m: 7 }); }
  const m = B(0.29, 0), u = B(0.60, 0.010), g = B(0.52, 0); pad('cloth', x, m[0], m[1], w * 0.72, 0.29, 0.058, t, inlay); pad('cloth', x, g[0], g[1], w * 0.88, 0.075, 0.055, t, seat); pad('cloth', x, u[0] + 0.075, u[1] - 0.012, w * 0.52, 0.078, 0.046, t * 0.6, seat); for (const s1 of one ? [one] : [-1, 1]) for (const sx of [-1, 1]) on('chrome', 0.25).pipe([[s1 * (x + sx * w * 0.2), u[0] - 0.03, u[1]], [s1 * (x + sx * w * 0.2), u[0] + 0.03, u[1] - 0.008]], 0.006, chrome, 6);
  const k = B(0.28, -0.062); pad('matte', x, k[0], k[1], w * 0.70, 0.27, 0.018, t, dark, { n: 10, m: 6 });
}
// The player's: seats one could sit in, a dash with a long screen across it, a console, door cards, a mirror. Laid out for the sedan; oy, oz: where this cabin sits compared with that one
function carInside(K, out) {
  const { s, S, on, low } = K, c = s.cabin, oy = c[3][1] - 1.0 + (s.sit || 0), oz = S.zg1 - 0.85; out.oy = oy; out.oz = oz;
  const soft = col(0x1b1c1e), dark = col(0x101113), seat = col(0x2a2624), inlay = col(0x4b433c), pale = col(0x706d68), blk = col(0x060607), chrome = col(CAR_GREY.chrome), belt = S.yBase(0) - 0.02, fy = Math.max(S.botF(0) + 0.05, 0.26), zA = S.zg0 + 0.05, zB = 0.80 + oz, xw = S.w - 0.075, sp = (v, e) => Math.sign(v) * Math.pow(Math.abs(v), e);
  const pad = (...a) => carPad(on, ...a); out.fy = fy;
  // floor, the walls low down, the shelf behind the rear seats
  carSheet(on('cloth'), (u, v) => [xw * u, fy, lerp(zA, zB + 0.1, v)], () => [0, 1, 0], [0, 1], [0, 1], dark); carSheet(on('cloth'), (u, v) => [xw * u, lerp(fy, belt, v), zA], () => [0, 0, 1], [0, 1], [0, 1], dark); carSheet(on('cloth'), (u, v) => [xw * u, lerp(fy, belt, v), zB + 0.1], () => [0, 0, -1], [0, 1], [0, 1], dark);
  const zC = S.wall(S.st.pa[1], S.vOf(S.st.pa[1], belt + 0.03))[2] - 0.01, card = plin([[0, 0], [0.05, -0.012], [0.12, -0.030], [0.20, -0.022], [0.25, -0.075], [0.29, -0.095], [0.36, -0.090], [0.42, -0.040], [0.62, -0.026], [0.80, -0.055], [1, -0.030]]), vv = [0, 0.05, 0.12, 0.20, 0.25, 0.29, 0.36, 0.42, 0.62, 0.80, 1];
  const wallF = (z, v) => { const y = lerp(belt + 0.012, fy, v), d = S.atZ(clamp(z, S.zR + 0.5, S.zF - 0.5)); return [Math.min(xw, S.deckAt(d, 0)[0] - 0.055) + card(v), y, z]; }; carSheet(on('matte', 0.72), wallF, (z, v) => { const n = skinNormal(wallF, z, clamp(v, 0.02, 0.98), 0.01, 0.02); return n[0] > 0 ? [-n[0], -n[1], -n[2]] : n; }, carSpan(zA, zC, 8), vv, soft, { hue: (z, v) => v > 0.22 && v < 0.40 ? inlay : v > 0.4 ? dark : soft });
  for (const z of s.doors.slice(0, -1)) { const h = wallF(z - 0.55, 0.15); on('chrome', 0.2).rbox(h[0] - 0.012, h[1], h[2], 0.016, 0.022, 0.11, 0, chrome, 0.005); on('chrome', 0.2).rbox(-h[0] + 0.012, h[1], h[2], 0.016, 0.022, 0.11, 0, chrome, 0.005); }
  // a dark sill all the way round, from the glass inwards, over the paint that runs on under it
  { const P = K.ps.flat().filter((p, i, A) => !i || p > A[i - 1] + 1e-6), wd = p => p < 1 ? lerp(0.135, 0.11, smooth01(0.62, 0.96, p)) : p > 2 ? lerp(0.11, 0.24, smooth01(2.0, 2.5, p)) : 0.11; carSheet(on('matte', 0.72), (p, v) => { const k = S.cap(p), W = S.wall(p, K.vb(p)), g = 0.004 + wd(p) * v, x = Math.max(0, W[0] - k.nx * g), z = W[2] - k.nz * g; return [x, Math.max(S.deck(x, z), W[1] - 0.012) + 0.010, z]; }, () => [0, 1, 0], P, [0, 1], soft); }
  // the dash: across the car, one line from the windscreen over the top and down in front of the knees
  const D = [[0.820, 0.975], [0.760, 0.965], [0.690, 0.950], [0.610, 0.942], [0.565, 0.932], [0.548, 0.912], [0.556, 0.888], [0.585, 0.868], [0.600, 0.850], [0.588, 0.800], [0.600, 0.740], [0.660, 0.660], [0.800, 0.560]], dz = v => { const q = v * (D.length - 1), i = Math.min(D.length - 2, q | 0), f = q - i; return [lerp(D[i][0], D[i + 1][0], f), lerp(D[i][1], D[i + 1][1], f)]; };
  const dash = (x, v) => { const p = dz(v), e = Math.pow(Math.abs(x) / xw, 6); return [x, p[1] + oy, Math.min(p[0] + oz, S.glassZ(x) - 0.03 - 0.12 * v) - 0.02 * e]; }; carSheet(on('matte', 0.68), dash, (x, v) => { const n = skinNormal(dash, x, clamp(v, 0.03, 0.97), 0.01, 0.03); return n[2] > 0.5 && n[1] < 0.2 ? [-n[0], -n[1], -n[2]] : n[1] < -0.2 && n[2] > 0 ? [-n[0], -n[1], -n[2]] : v < 0.4 && n[1] < 0 ? [-n[0], -n[1], -n[2]] : n; }, carSpan(0, xw + 0.01, 9), carSpan(0, 1, 24), soft, { hue: (x, v) => v > 0.62 && v < 0.78 ? inlay : v > 0.78 ? dark : soft });
  { const y = 0.880 + oy, z = 0.560 + oz, g = on('gloss', 0.25); g.rbox(0, y, z, xw * 2 - 0.10, 0.030, 0.012, 0, blk, 0.004); on('chrome', 0.2).rbox(0, y - 0.018, z - 0.002, xw * 2 - 0.08, 0.004, 0.012, 0, chrome, 0.001); for (const x of [-0.64, -0.10, 0.10, 0.64]) { if (Math.abs(x) + 0.1 > xw) continue; on('gloss', 0.3).rbox(x, y, z - 0.004, 0.15, 0.024, 0.012, 0, col(0x0c0c0d), 0.003); for (let k = -3; k <= 3; k++) on('matte', 0.5).box(x + k * 0.020, y, z - 0.012, 0.0025, 0.022, 0.006, 0, col(0x2a2b2d)); } }
  // the screens: one long black panel, the instruments on its left, the map on its right (their pictures are laid on in buildCar, 60_car.js)
  on('gloss', 0.12).rbox(-0.205, 0.992 + oy, 0.677 + oz, 0.76, 0.142, 0.020, 0, blk, 0.007); on('matte', 0.6).rbox(-0.205, 0.940 + oy, 0.70 + oz, 0.40, 0.07, 0.06, 0, dark, 0.02);
  // the column, with its stalks; the pedals
  { const q0 = [-0.37, 0.90 + oy, 0.66 + oz], q1 = [-0.37, 0.95 + oy, 0.50 + oz]; on('matte', 0.6).pipe([q0, q1], [0.052, 0.044], dark, 12); for (const sx of [-1, 1]) on('gloss', 0.35).pipe([[q1[0], q1[1], q1[2] + 0.03], [q1[0] + sx * 0.10, q1[1] + 0.012, q1[2] + 0.025], [q1[0] + sx * 0.17, q1[1] + 0.024, q1[2] + 0.02]], [0.010, 0.0085, 0.010], blk, 6); for (const [x, w] of [[-0.40, 0.09], [-0.25, 0.055]]) on('steel', 0.4).rbox(x, fy + 0.13, 0.78 + oz, w, 0.10, 0.012, 0, col(0x55585c), 0.004, 0.5); }
  // between the seats: console, armrest, cup holders, selector
  { const top = pchip([[-0.55, 0.66], [-0.28, 0.67], [-0.10, 0.635], [0.20, 0.625], [0.44, 0.70], [0.60, 0.80]]), f = (u, z) => { const y = top(z) + oy, w = 0.105 + 0.02 * smooth01(0.3, 0.6, z), q = [[0, y], [w - 0.02, y - 0.002], [w, y - 0.022], [w + 0.008, y - 0.10], [w + 0.012, fy]], i = Math.min(3, Math.floor(u * 4)), r = u * 4 - i; return [lerp(q[i][0], q[i + 1][0], r), lerp(q[i][1], q[i + 1][1], r), z + oz]; }; carSheet(on('matte', 0.6), f, (u, z) => { const n = skinNormal(f, clamp(u, 0.04, 0.96), z, 0.03, 0.01), g = n[0] * 0.8 + n[1] < 0 ? -1 : 1; return [n[0] * g, n[1] * g, n[2] * g]; }, [0, 0.25, 0.375, 0.5, 0.75, 1], carSpan(-0.55, 0.60, 12), soft); carSheet(on('matte', 0.6), (u, v) => [0.112 * u, lerp(fy, 0.66 + oy, v), -0.55 + oz], () => [0, 0, -1], [0, 1], [0, 1], soft);
    on('gloss', 0.18).rbox(0, top(0.10) + oy + 0.002, 0.10 + oz, 0.15, 0.008, 0.36, 0, blk, 0.003, 0.02); pad('matte', 0, top(-0.40) + oy + 0.028, -0.41 + oz, 0.085, 0.028, 0.15, 0.03, seat, { one: 0 }); for (const x of [-0.036, 0.036]) { on('chrome', 0.2).turn(x, top(-0.02) + oy + 0.003, -0.02 + oz, [[0.034, 0], [0.037, 0.004], [0.034, 0.006]], chrome, 18); on('matte', 0.9).turn(x, top(-0.02) + oy + 0.0045, -0.02 + oz, [[0.033, 0], [0, 0.0005]], blk, 18); } pad('gloss', 0, top(0.18) + oy + 0.030, 0.185 + oz, 0.022, 0.028, 0.034, -0.2, blk, { rough: 0.2, n: 12, m: 6 }); on('chrome', 0.2).rbox(0, top(0.18) + oy + 0.010, 0.185 + oz, 0.052, 0.006, 0.075, 0, chrome, 0.002); }
  // seats
  carChair(on, 0.45 + oy, -0.05 + oz, 0.24, 1); out.chair = [K.one.i.length]; carChair(on, 0.45 + oy, -0.05 + oz, 0.24, -1); out.chair.push(K.one.i.length);      // (chair: which corners are the driver's. In the car being driven that one is set for whoever drives: 61_driver.js)
  if (S.zc1 < -1.4 + oz) { const z = -0.98 + oz; pad('cloth', 0.30, 0.47 + oy, z + 0.02, 0.29, 0.075, 0.25, 0.09, seat); pad('cloth', 0.30, 0.79 + oy, z - 0.27, 0.29, 0.30, 0.062, 0.36, seat); pad('cloth', 0.34, 0.80 + oy, z - 0.235, 0.19, 0.24, 0.045, 0.36, inlay); pad('cloth', 0.38, 1.12 + oy, z - 0.40, 0.125, 0.062, 0.040, 0.2, seat); const y = belt - 0.02; if (z - 0.44 - zA > 0.08) carSheet(on('cloth'), (u, v) => [xw * u, y + 0.02 * v, lerp(z - 0.38, zA - 0.02, v)], () => [0, 1, 0], [0, 1], [0, 1], dark); }
  else carSheet(on('cloth'), (u, v) => [xw * u, lerp(fy, belt + 0.02, v), Math.max(zA + 0.02, -0.50 + oz)], () => [0, 0, 1], [0, 1], [0, 1], dark);
  // the mirror, sun visors, a lamp over them
  { const y = c[2][1] - 0.115, z = S.lineF(y) - 0.085; out.eyeMirror = [0, y, z]; pad('gloss', 0, y, z, 0.118, 0.032, 0.020, 0.10, blk, { rough: 0.25, e: 0.6, n: 20, m: 8 }); const g = on('chrome', 0.02); carSheet(g, (u, v) => [0.106 * v * sp(Math.cos(u), 0.55), y + 0.025 * v * sp(Math.sin(u), 0.55), z - 0.0215], () => V3.unit([-0.16, 0.05, -1]), carSpan(0, Math.PI * 2, 20), [0, 1], col(0xa6b4be), { one: 1 }); on('matte', 0.6).pipe([[0, y + 0.01, z + 0.012], [0, y + 0.05, z + 0.035]], [0.012, 0.016], blk, 8); if (!low) for (const sx of [-1, 1]) on('cloth').rbox(sx * 0.31, S.roof(0.45, S.zr1 - 0.14) - 0.046, S.zr1 - 0.13, 0.38, 0.016, 0.15, 0, pale, 0.006, 0.02); const lh = low ? 0.018 : 0; on('matte', 0.6).rbox(0, S.roof(0, S.zr1 - 0.16) - 0.034 + lh, S.zr1 - 0.14, 0.17, 0.022, 0.20, 0, dark, 0.008); on('gloss', 0.2).rbox(0, S.roof(0, S.zr1 - 0.16) - 0.047 + lh, S.zr1 - 0.16, 0.09, 0.008, 0.035, 0, col(0xd8d4c8), 0.002); }
}
// The steering wheel, round its own middle, its face toward -z
function carSteering() {
  const pb = new PB('matte'), on = (k, r) => pb.as(k, r), hide = col(0x151515), blk = col(0x0a0a0b), chrome = col(CAR_GREY.chrome), P = []; const R = 0.182; for (let i = 0; i <= 40; i++) { const a = i / 40 * Math.PI * 2; let x = Math.sin(a) * R, y = Math.cos(a) * R; if (y < -0.145) y = -0.145 - (-(y) - 0.145) * 0.25; P.push([x, y, 0]); }
  on('matte', 0.55).pipe(P, 0.0165, hide, 12); for (const sx of [-1, 1]) { on('matte', 0.45).rbox(sx * 0.115, -0.004, 0.006, 0.125, 0.046, 0.022, 0, blk, 0.008, 0, sx * 0.05); on('chrome', 0.22).rbox(sx * 0.115, -0.026, -0.004, 0.115, 0.005, 0.008, 0, chrome, 0.002, 0, sx * 0.05); for (const y of [-0.012, 0.006]) on('gloss', 0.2).rbox(sx * 0.098, y, -0.007, 0.034, 0.012, 0.006, 0, col(0x24262a), 0.002); on('gloss', 0.3).rbox(sx * 0.150, 0.030, 0.026, 0.055, 0.075, 0.006, 0, col(0x303236), 0.003, 0, sx * 0.3); }
  on('matte', 0.45).rbox(0, -0.090, 0.006, 0.060, 0.105, 0.020, 0, blk, 0.007); on('chrome', 0.22).rbox(0, -0.095, -0.006, 0.020, 0.080, 0.004, 0, chrome, 0.001);
  { const n = 26, sp = (v, e) => Math.sign(v) * Math.pow(Math.abs(v), e), f = (u, v) => [0.072 * v * sp(Math.cos(u), 0.7), -0.006 + 0.056 * v * sp(Math.sin(u), 0.7), -0.022 + 0.030 * v * v * v]; carSheet(on('matte', 0.5), f, (u, v) => V3.unit([Math.cos(u) * v * v * 0.9, Math.sin(u) * v * v * 0.9, -1]), carSpan(0, Math.PI * 2, n), [0, 0.4, 0.7, 0.88, 1], hide, { one: 1 }); const g = (u, v) => [0.0155 * v * Math.cos(u), -0.004 + 0.0155 * v * Math.sin(u), -0.0245]; carSheet(on('chrome', 0.15), g, () => [0, 0, -1], carSpan(0, Math.PI * 2, 20), [0, 1], chrome, { one: 1 }); }
  const geo = pb.geom(); geo.setAttribute('hub', new THREE.BufferAttribute(new Float32Array(geo.attributes.position.array.length), 3)); return geo;
}

// ----------------------------------------------------------------------------- what a car is made of
// One material for all of a car. Each corner says what it is there (KIND): paint, which takes the color of the car and lies under a clear coat; glass; the lamps with what is behind their covers;
// grille, tires, plates, plain trim. o.hero: the player's car or one in the garage, whose lamps are set by m.lamp (head, tail, brake, reverse); all others are drawn many at a time (InstancedMesh), and
// carry in aState: how far the wheels have turned, how far they are steered, how bright the headlamps are (less than nothing: a car with nobody in it), and 1 + (1 when braking) + a number of their own between 0 and 1
const CAR_GLSL = `
uniform sampler2D tNoise, tPlates; uniform float uWet;
varying vec3 vOP, vON, vCol, vTint; varying vec4 vMt, vSt; varying vec2 vRel;
float cKd = 0.0, cRo = 0.5, cMe = 0.0, cCoat = 0.0, cSt = 1.0, cMir = 0.0; vec3 cEm = vec3( 0.0 ); vec2 cBump = vec2( 0.0 ); vec4 cLamp;
float h21( vec2 p ) { return fract( sin( dot( p, vec2( 12.9898, 78.233 ) ) ) * 43758.5453 ); }
float sdSeg( vec2 p, vec2 a, vec2 b ) { vec2 q = p - a, d = b - a; return length( q - d * clamp( dot( q, d ) / dot( d, d ), 0.0, 1.0 ) ); }
// the way to the eye, in the directions of a lamp or a grille: along it, up it, out of it
vec3 lampEye( vec2 q ) {
 vec3 P = - vViewPosition, a = dFdx( P ), b = dFdy( P ), N = normalize( vNormal ), V = normalize( vViewPosition ); vec2 s = dFdx( q ), t = dFdy( q ); vec3 T = a * t.y - b * s.y, B = b * s.x - a * t.x; float d = s.x * t.y - t.x * s.y; d = d < 0.0 ? - 1.0 : 1.0;
 return vec3( dot( V, normalize( T * d + 1e-9 ) ), dot( V, normalize( B * d + 1e-9 ) ), max( dot( V, N ), 0.12 ) );
}
void headLamp( vec2 uv, float h, float st, float wd, out vec3 c ) {
 vec2 s = vec2( wd, h ), q = uv * s; float w = length( fwidth( q ) ) * 0.6 + 1e-5, k = clamp( 0.012 / w, 0.0, 1.0 ); vec3 V = lampEye( q ); vec2 par = V.xy / V.z * k; float on = max( cLamp.x - 0.06, 0.0 ), day = clamp( cLamp.x * 20.0, 0.0, 1.0 );
 cRo = 0.25; cMe = 0.6; cCoat = 1.0;
 if ( st > 2.5 && st < 3.5 ) {                                                   // a round one: a reflector with a lens in the middle, a ring of light round it
  vec2 p = ( uv - 0.5 ) * wd; float r = length( p ), R = wd * 0.5; vec2 b = p - par * 0.045; float rb = length( b ); c = mix( vec3( 0.05 ), vec3( 0.55 ), smoothstep( R, R * 0.4, rb ) * ( 0.55 + 0.45 * sin( atan( b.y, b.x ) * 26.0 ) * k ) );
  float lens = smoothstep( R * 0.46 + w, R * 0.46 - w, length( p - par * 0.018 ) ); c = mix( c, vec3( 0.10, 0.11, 0.12 ), lens ); cMe = mix( 0.85, 0.2, lens ); float ring = smoothstep( 0.0065 + w, 0.0035, abs( r - R * 0.86 ) );
  cEm = vec3( 1.0, 0.93, 0.80 ) * on * ( 9.0 * smoothstep( R * 0.55, 0.0, rb ) + 1.3 * smoothstep( R, 0.0, r ) ) + vec3( 0.92, 0.96, 1.0 ) * day * 3.2 * ring; c = mix( c, vec3( 0.75 ), ring * 0.8 ); return;
 }
 vec2 b = q - par * 0.055; vec2 in2 = step( vec2( 0.0 ), b ) * step( b, s ); float back = in2.x * in2.y; c = mix( vec3( 0.10, 0.105, 0.11 ), vec3( 0.020, 0.021, 0.023 ) * ( 0.7 + 0.6 * ( 1.0 - smoothstep( 0.0012, 0.0030, w ) ) * step( 0.5, fract( b.x / 0.009 ) ) ), back );      // the housing: dark ribs at the back, paler sides
 float n = st > 1.5 ? 1.0 : 2.0, r = min( h * 0.36, 0.036 ), px = st > 1.5 ? 0.5 : 0.30; vec2 p = q - par * 0.028; float d = 1e3, id = 0.0;                                                                  // lenses, set back a little
 for ( float i = 0.0; i < 2.0; i += 1.0 ) { if ( i >= n ) break; vec2 o = vec2( wd * ( px + i * 0.27 ), h * 0.52 ); if ( st > 1.5 ) o.y = h * 0.66; float e = length( p - o ); if ( e < d ) { d = e; id = i; } }
 float lens = smoothstep( r + w, r - w, d ), rimL = smoothstep( 0.0035 + w, 0.0015, abs( d - r - 0.003 ) ); c = mix( c, mix( vec3( 0.03, 0.035, 0.045 ), vec3( 0.30, 0.33, 0.38 ), smoothstep( r, 0.0, d ) * 0.5 ), lens ); c = mix( c, vec3( 0.62 ), rimL ); cMe = mix( cMe, 0.1, lens );
 vec2 g = q - par * 0.010; float e = g.y - 0.013, bar = smoothstep( 0.0058 + w, 0.0040, abs( e ) ) * smoothstep( 0.0, 0.02, g.x ) * smoothstep( wd + 0.004, wd - 0.012, g.x ); if ( st > 1.5 ) { float f = min( min( abs( g.x - 0.016 ), abs( g.y - 0.016 ) ), abs( h - 0.016 - g.y ) ); bar = smoothstep( 0.0085 + w, 0.006, f ); }
 c = mix( c, vec3( 0.80, 0.82, 0.85 ), bar ); float am = smoothstep( wd * 0.90, wd * 0.96, q.x ) * back; c = mix( c, vec3( 0.55, 0.20, 0.02 ), am * 0.7 );
 cEm = vec3( 1.0, 0.94, 0.82 ) * on * ( 13.0 * smoothstep( r * 0.95, r * 0.15, d ) + 0.55 * back * exp( - d * 14.0 ) ) + vec3( 0.93, 0.965, 1.0 ) * ( day * 3.0 + on ) * bar + vec3( 1.0, 0.42, 0.05 ) * 0.5 * on * am;
}
void tailLamp( vec2 uv, float h, float st, float wd, out vec3 c ) {
 vec2 s = vec2( wd, h ), q = uv * s; float w = length( fwidth( q ) ) * 0.6 + 1e-5, k = clamp( 0.010 / w, 0.0, 1.0 ); cRo = 0.22; cMe = 0.0; cCoat = 1.0; float on = cLamp.y, br = cLamp.z; vec3 red = vec3( 1.0, 0.014, 0.012 );      // (as bright on the screen at noon as at midnight, and never so bright that the film curve turns it pink)
 #ifdef TONE_MAPPING
  red /= max( toneMappingExposure, 0.2 );
 #endif
 if ( st > 4.5 ) { c = vec3( 0.42, 0.015, 0.012 ) * ( 0.8 + 0.4 * ( 1.0 - smoothstep( 0.0010, 0.0028, w ) ) * step( 0.5, fract( q.x / 0.008 ) ) ); return; }                        // a reflector
 if ( st > 3.5 ) { c = vec3( 0.12, 0.006, 0.006 ); cEm = red * br * 0.75 * ( 0.75 + 0.25 * step( 0.35, fract( uv.x * 9.0 ) ) ); return; }      // the third brake light
 vec3 V = lampEye( q ); vec2 par = V.xy / V.z * k; c = vec3( 0.150, 0.006, 0.006 );
 if ( st > 2.5 ) { vec2 g = q - par * 0.008; float tube = smoothstep( h * 0.30 + w, h * 0.20, abs( g.y - h * 0.5 ) ); c = mix( c * 0.6, vec3( 0.42, 0.02, 0.02 ), tube ); cEm = red * tube * ( 0.55 * on + 0.30 * br ); return; }                                     // the strip across the lid
 vec2 b = q - par * 0.030, f = fract( b / 0.017 ) - 0.5; float kf = 1.0 - smoothstep( 0.0022, 0.0060, w ), cell = mix( 0.72, 1.0 - 0.75 * smoothstep( 0.32, 0.5, max( abs( f.x ), abs( f.y ) ) ), kf ), gl = mix( 0.78, 0.55 + 0.45 * h21( floor( b / 0.017 ) ), kf );
 vec2 in2 = step( vec2( 0.0 ), b ) * step( b, s ); float back = in2.x * in2.y; c = mix( vec3( 0.05, 0.003, 0.003 ), vec3( 0.20, 0.008, 0.008 ) * ( 0.55 + 0.9 * gl * cell ), back );
 vec2 g = q - par * 0.010; float e = min( min( g.x, wd - g.x ), min( g.y, h - g.y ) ), in3 = min( 0.014, h * 0.20 ), tube = smoothstep( 0.0065 + w, 0.0040, abs( e - in3 ) ), t2 = 0.0; if ( st > 0.5 ) t2 = smoothstep( 0.006 + w, 0.0035, abs( g.y - h * 0.5 ) ) * step( in3, e ); tube = max( tube, t2 ); c = mix( c, vec3( 0.55, 0.030, 0.028 ), tube );
 float zone = st > 1.5 ? step( h * 0.34, b.y ) * step( b.y, h * 0.96 ) : step( wd * 0.30, b.x ); float wht = st > 1.5 ? step( b.y, h * 0.27 ) * step( h * 0.07, b.y ) : step( b.x, wd * 0.17 ) * step( wd * 0.05, b.x ) * step( h * 0.24, b.y ) * step( b.y, h * 0.76 ); wht *= back * ( 1.0 - tube ); c = mix( c, vec3( 0.36, 0.34, 0.34 ) * ( 0.5 + 0.5 * cell ), wht * 0.85 );
 cEm = red * ( tube * ( 0.62 * on + 0.30 * br ) + back * zone * cell * gl * ( 0.10 * on + 0.80 * br ) ) + vec3( 1.0, 0.98, 0.94 ) * wht * cell * cLamp.w * 4.0;
}
vec3 grille( vec2 q, float st, float h, float fr ) {
 float w = length( fwidth( q ) ) * 0.6 + 1e-5, k = clamp( 0.010 / w, 0.0, 1.0 ); vec3 V = lampEye( q ); vec2 par = V.xy / V.z * k; vec2 b = q - par * 0.035; cRo = 0.35; cMe = 0.2; vec3 back = vec3( 0.0055 ) * ( 1.0 + 0.8 * ( 1.0 - smoothstep( 0.0016, 0.0042, w ) ) * step( 0.6, fract( b.y / 0.013 ) ) ), c;
 if ( st > 2.5 ) { cRo = 0.10; cCoat = 1.0; return vec3( 0.010 ); }                      // closed: a gloss black panel
 if ( st > 1.5 ) { float f = abs( fract( q.x / 0.052 + 0.5 ) - 0.5 ) * 0.052, bar = smoothstep( 0.0125 + w, 0.0125 - w, f ); k = 1.0 - smoothstep( 0.008, 0.020, w ); cMe = bar * 0.9; cRo = 0.2; return mix( back, fr > 0.5 ? vec3( 0.55 ) : vec3( 0.030 ), mix( 0.45, bar, k ) ); }
 if ( st > 0.5 ) { float p = max( h / 7.0, 0.030 ), f = fract( q.y / p ), bar = smoothstep( 0.62 - w / p, 0.62 + w / p, f ); k = 1.0 - smoothstep( p * 0.16, p * 0.42, w ); cBump.y = bar * ( f - 0.81 ) * 5.0 * k; cMe = bar * 0.9; cRo = 0.20; return mix( back, fr > 0.5 ? vec3( 0.46, 0.47, 0.48 ) : vec3( 0.045 ), mix( 0.36, bar, k ) ); }
 vec2 g = q / 0.021; g.x *= 1.1547; g.y += 0.5 * mod( floor( g.x ), 2.0 ); g = abs( fract( g ) - 0.5 ); float hx = abs( max( g.x * 1.5 + g.y, g.y * 2.0 ) - 1.0 ), bar = smoothstep( 0.24 + w * 40.0, 0.16, hx ); k = 1.0 - smoothstep( 0.0030, 0.0080, w ); cRo = 0.28; cMe = 0.3; return mix( back, vec3( 0.040 ), mix( 0.45, bar, k ) );
}`;
const PLATES = (() => {          // a sheet with sixteen number plates to pick from and, in its lower half, what stands on the side of a police car: a white field two meters by one with the word in the middle of it (46_police.js)
  const c = mkCanvas(1024, 1024), g = c.getContext('2d'), r = mulberry(4471), L = 'ABCEFGHJKLMNPRSTUVWXYZ', d = () => Math.floor(r() * 10), l = () => L[Math.floor(r() * L.length)]; g.textAlign = 'center'; g.textBaseline = 'middle';
  for (let i = 0; i < 16; i++) { const x = i % 4 * 256, y = (i >> 2) * 128; g.fillStyle = '#f4f4f0'; g.fillRect(x, y, 256, 128); g.fillStyle = '#c9d8ea'; g.beginPath(); [[8, 100], [68, 52], [104, 76], [140, 40], [192, 84], [248, 60], [248, 124], [8, 124]].forEach((q, k) => k ? g.lineTo(x + q[0], y + q[1]) : g.moveTo(x + q[0], y + q[1])); g.fill(); g.fillStyle = '#1b3a6b'; g.font = 'bold 54px system-ui,sans-serif'; g.fillText(l() + l() + l() + ' ' + d() + d() + d() + d(), x + 128, y + 72, 228); g.font = 'bold 17px system-ui,sans-serif'; g.fillText('WASHINGTON', x + 128, y + 18); }
  g.fillStyle = '#f0f0ed'; g.fillRect(0, 512, 1024, 512); g.fillStyle = '#0b0c0e'; g.font = '900 142px system-ui,"Segoe UI",Arial,sans-serif'; if ('letterSpacing' in g) g.letterSpacing = '9px'; g.fillText('POLICE', 516, 768, 610); g.fillStyle = '#1d3f8f'; g.fillRect(0, 872, 1024, 20); g.fillStyle = '#0b0c0e'; g.fillRect(0, 900, 1024, 7);
  return texFrom(c);
})();
function carMat(o = {}) {
  const hero = !!o.hero, glass = !!o.glass, m = new THREE.MeshPhysicalMaterial({ vertexColors: true, roughness: 0.30, metalness: 0.45, clearcoat: 1, clearcoatRoughness: 0.05, envMapIntensity: 1.15 }); m.lamp = { value: new THREE.Vector4(0, 0, 0, 0) };
  if (glass) { m.transparent = true; m.depthWrite = false; m.vertexColors = true; } else if (!hero) coverMat(m); m.defines = Object.assign({}, m.defines, { LAMP_DIR: '0.85' }, hero ? { HERO: '' } : {}, glass ? { GLASS: '' } : {});
  m.onBeforeCompile = sh => {
    withGU(sh, true); sh.uniforms.tNoise = { value: TX.noise }; sh.uniforms.tPlates = { value: PLATES }; sh.uniforms.uLamp = m.lamp;
    sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nattribute vec4 mt; attribute vec3 hub; attribute vec4 aState; varying vec3 vOP, vON, vCol, vTint; varying vec4 vMt, vSt; varying vec2 vRel;')
      .replace('#include <color_vertex>', `
vCol = color; vTint = vec3( 1.0 ); vSt = vec4( 0.0, 0.0, 0.0, 1.0 ); vMt = mt; vOP = position; vON = normal; vRel = position.yz - hub.yz;
#ifdef USE_INSTANCING_COLOR
 vTint = instanceColor;
#endif
#ifdef USE_INSTANCING
 vSt = aState; if ( vSt.w == 1.0 ) vSt.w = 1.01 + 0.98 * fract( sin( dot( instanceMatrix[ 3 ].xz, vec2( 12.9898, 78.233 ) ) ) * 43758.5453 );
#endif
#ifdef USE_COLOR
 vColor = vec3( 1.0 );
#endif`)
      .replace('#include <beginnormal_vertex>', '#include <beginnormal_vertex>\n float wS = sin( vSt.x ), wC = cos( vSt.x ), tS = sin( vSt.y ), tC = cos( vSt.y ); bool whl = hub.y > 0.0, str = whl && hub.z > 0.0;\n if ( whl ) objectNormal.yz = vec2( objectNormal.y * wC - objectNormal.z * wS, objectNormal.y * wS + objectNormal.z * wC ); if ( str ) objectNormal.xz = vec2( objectNormal.x * tC + objectNormal.z * tS, objectNormal.z * tC - objectNormal.x * tS );')
      .replace('#include <begin_vertex>', '#include <begin_vertex>\n if ( whl ) { vec3 r = transformed - hub; r.yz = vec2( r.y * wC - r.z * wS, r.y * wS + r.z * wC ); if ( str ) r.xz = vec2( r.x * tC + r.z * tS, r.z * tC - r.x * tS ); transformed = hub + r; }\n #ifdef USE_INSTANCING\n  if ( mt.x > 19.5 && ( vSt.z < 0.0 || mt.w > 3.5 && fract( vSt.w ) < 0.62 ) ) transformed = vec3( 0.0, 0.6, 0.0 );\n #endif');      // (nobody in the car, or nobody beside the driver: they are folded away to nothing)
    sh.fragmentShader = sh.fragmentShader.replace('#include <clearcoat_pars_fragment>', '#include <clearcoat_pars_fragment>\n#ifdef HERO\n uniform vec4 uLamp;\n#endif\n' + CAR_GLSL)
      .replace('#include <color_fragment>', `
{
 float kd = floor( vMt.x + 0.5 ), ax = vMt.w, w = length( fwidth( vOP ) ) * 0.5 + 1e-4, seed = fract( vSt.w ), cv = 1.0; cKd = kd; vec3 c = vCol; cRo = vMt.y / 255.0; cMe = vMt.z / 255.0; vec4 na = texture2D( tNoise, vOP.zy * 0.45 + vOP.x * 0.31 );
 #ifdef HERO
  cLamp = uLamp;
 #else
  cLamp = vec4( max( vSt.z, 0.0 ), clamp( vSt.z * 1.25, 0.0, 1.0 ), step( 2.0, vSt.w ), 0.0 );
 #endif
 if ( kd == 13.0 ) {                                                        // paint: the color of the car
  cRo = roughness; cMe = metalness; cCoat = 1.0; if ( ax < 0.5 ) c *= diffuse * vTint; else c = diffuse * vTint;
  #ifndef HERO
   cMe = mix( 0.12, 0.62, step( 0.45, seed ) ) * step( ax, 0.5 ); float dirt = ( 0.10 + 0.25 * seed ) * smoothstep( 0.75, 0.15, vOP.y ) * ( 0.4 + na.r ); c = mix( c, vec3( 0.16, 0.15, 0.13 ), dirt ); cRo += dirt; cCoat = 1.0 - 0.7 * dirt;
  #endif
  if ( ax > 0.5 ) {                                                          // a police car: its roof and pillars are white, and so are its doors, with the word on them (copPaint, 48_carfleet.js)
   float t = 0.52 + ( vCol.y - 0.25 ) * 200.0 / vMt.y, q = 1.0 - clamp( t, 0.0, 1.0 ), wh = ax > 1.5 ? 1.0 : smoothstep( - w, w, vCol.z - 0.10 * pow( q, 1.6 ) ) * smoothstep( - w, w, vMt.z * 0.01 - 0.05 * q * q - vCol.z ) * smoothstep( - w, w, t - 0.125 );
   vec3 sh = ax > 1.5 ? vec3( 0.92 ) : texture2D( tPlates, clamp( vCol.xy, vec2( 0.004 ), vec2( 0.996, 0.496 ) ) ).rgb; c = mix( c, sh * sh, wh ); cMe *= 1.0 - wh;
  }
  vec2 fl = texture2D( tNoise, ( abs( vON.y ) > 0.6 ? vOP.xz : abs( vON.x ) > 0.6 ? vOP.zy : vOP.xy ) * 34.0 ).ba - 0.5; cBump = fl * 0.13 * cMe * clamp( 0.0025 / w, 0.0, 1.0 );
 }
 #ifndef GLASS
 else if ( kd == 14.0 ) { float opq = step( 0.5, cMe ); c = vec3( 0.050, 0.056, 0.058 ); cMe = 1.0; cRo = 0.03; float f = pow( 1.0 - clamp( dot( normalize( vNormal ), normalize( vViewPosition ) ), 0.0, 1.0 ), 4.0 ); cv = mix( 0.52, 1.0, max( f, opq ) ); }
 #else
 else if ( kd == 14.0 ) { c = vec3( 0.045, 0.050, 0.052 ); cMe = 1.0; cRo = 0.03; }
 #endif
 else if ( kd == 15.0 ) headLamp( vCol.xy, vCol.z, vMt.y, ax * 0.01, c );
 else if ( kd == 16.0 ) tailLamp( vCol.xy, vCol.z, vMt.y, ax * 0.01, c );
 else if ( kd == 17.0 ) c = grille( vCol.xy, vMt.y, ax * 0.005, vMt.z );
 else if ( kd == 18.0 ) { float i = floor( seed * 15.99 ); vec2 pu = ( vCol.xy + vec2( mod( i, 4.0 ), 3.0 - floor( i / 4.0 ) ) ) * vec2( 0.25, 0.125 ) + vec2( 0.0, 0.5 ); c = texture2D( tPlates, pu ).rgb; c *= c; cMe = 0.0; cRo = 0.45; cEm = c * 0.25 * cLamp.y; }
 else if ( kd == 19.0 ) {                                                   // a tire: grooves round it, cuts across its shoulders, rings on its side
  float r = length( vRel ), a = atan( vRel.y, vRel.x ), k = clamp( 0.006 / w, 0.0, 1.0 ), xx = abs( vOP.x ), td = step( 0.6, abs( vON.y ) + abs( vON.z ) ); float g = 1.0; float s = fract( a * 11.459 ); 
  g -= td * k * 0.75 * ( 1.0 - smoothstep( 0.05, 0.12, abs( s - 0.5 + 0.15 * sin( vOP.x * 80.0 ) ) ) ) * step( 0.25, fract( vOP.x * 27.0 ) ); g -= td * k * 0.7 * step( 0.80, fract( vOP.x * 27.0 ) ); g += ( 1.0 - td ) * k * 0.45 * ( smoothstep( 0.0025, 0.0, abs( fract( r * 62.0 ) - 0.5 ) * 0.016 ) ); c *= max( g, 0.15 ) * ( 0.8 + 0.5 * na.r ); c = mix( c, vec3( 0.075, 0.070, 0.062 ), 0.22 * na.g ); cRo = 0.88 - 0.35 * uWet * na.g; }
 else if ( kd == 5.0 ) c *= 0.85 + 0.3 * na.r;
 else if ( kd == 20.0 ) {                                                   // somebody in it: clothes, skin, hair
  #ifndef HERO
   float a2 = ax, sd = seed; if ( ax > 3.5 ) { a2 -= 3.0; sd = fract( seed * 5.31 + 0.4 ); } vec3 cl = 0.5 + 0.5 * cos( 6.2832 * ( sd * 5.0 + vec3( 0.0, 0.33, 0.67 ) ) );
   c = a2 > 2.5 ? mix( vec3( 0.012, 0.010, 0.009 ), vec3( 0.26, 0.16, 0.07 ), pow( fract( sd * 13.7 ), 2.0 ) ) : a2 > 1.5 ? mix( vec3( 0.62, 0.40, 0.28 ), vec3( 0.13, 0.07, 0.045 ), fract( sd * 7.3 ) ) : mix( vec3( 0.02, 0.022, 0.03 ) + 0.10 * fract( sd * 3.1 ), 0.03 + 0.30 * cl * cl, step( 0.45, fract( sd * 9.7 ) ) );
  #endif
  c *= 0.85 + 0.3 * na.r; }
 else if ( kd == 0.0 && cRo < 0.45 ) { cCoat = 0.6; }
 cMir = step( 0.9, cMe ) * step( cKd, 0.5 ) * step( cRo, 0.05 ); cRo = mix( cRo, 0.17, cMir );      // (a mirror: the picture of the sky is too coarse to be shown sharp in it)
 diffuseColor.rgb = c; diffuseColor.a = opacity * cv;
}`)
      .replace('#include <roughnessmap_fragment>', 'float roughnessFactor = cRo;').replace('#include <metalnessmap_fragment>', 'float metalnessFactor = cMe;')
      .replace('#include <normal_fragment_maps>', ' if ( cKd == 13.0 ) normal = normalize( normal + vec3( cBump, 0.0 ) ); else if ( cBump.y != 0.0 ) normal = normalize( normal + ( viewMatrix * vec4( 0.0, cBump.y, 0.0, 0.0 ) ).xyz * 0.25 );')
      .replace('#include <clearcoat_normal_fragment_begin>', 'vec3 clearcoatNormal = geometryNormal;')
      .replace('#include <emissivemap_fragment>', 'totalEmissiveRadiance = cEm;')
      .replace('#include <lights_physical_fragment>', '#include <lights_physical_fragment>\n if ( cKd == 13.0 ) material.clearcoat *= cCoat; else { material.clearcoat = cCoat; material.clearcoatRoughness = 0.06; if ( cKd == 19.0 ) material.specularColor *= 0.35; }')
      // what stands along the street, mirrored in the body: it slides along the paint as the car drives by. How high it stands is told by how much sky is open there
      .replace('#include <lights_fragment_maps>', `#include <lights_fragment_maps>
#ifdef HERO
 if ( cKd == 5.0 || cKd == 0.0 && cMe < 0.5 ) { vec3 lw = vec3( 0.2126, 0.7152, 0.0722 ); iblIrradiance = mix( vec3( dot( iblIrradiance, lw ) ), iblIrradiance, 0.25 ); radiance = mix( vec3( dot( radiance, lw ) ), radiance, 0.35 ); }      // (what light gets in has been round the cabin first, and lost the green of the lawns outside)
#endif
{
 vec3 R = inverseTransformDirection( reflect( - geometry.viewDir, geometry.clearcoatNormal ), viewMatrix ); float hl = max( length( R.xz ), 0.02 ), D = 13.0; vec2 hp = wPos.xz + R.xz / hl * D; float hy = wPos.y + R.y / hl * D, cl = sqrt( clamp( 1.0 - gOpen, 0.0, 1.0 ) );
 vec4 nz = texture2D( tNoise, floor( hp / 5.0 ) * 0.137 ), ns = texture2D( tNoise, hp * 0.021 ); float top = 0.9 + 1.3 * ns.g + cl * ( 3.0 + 13.0 * nz.r ), k = smoothstep( top + 0.6, top - 0.6, hy ) * smoothstep( - 0.6, 0.3, hy ) * ( 0.45 + 0.55 * cl ) * ( 1.0 - cMir );
 vec3 hs = ( irradiance * RECIPROCAL_PI * 0.20 + iblIrradiance * RECIPROCAL_PI * 0.30 ) * ( 0.6 + 0.8 * ns.r ); radiance = mix( radiance, hs, k * 0.8 ); clearcoatRadiance = mix( clearcoatRadiance, hs, k * 0.9 );
}`)
      .replace('gl_FragColor = vec4( outgoingLight, diffuseColor.a );', glass ? `
 float gA = clamp( 0.50 + 0.5 * linearToRelativeLuminance( BRDF_Specular_GGX_Environment( geometry.viewDir, geometry.normal, material.specularColor, 0.05 ) ), 0.0, 1.0 ); gl_FragColor = vec4( outgoingLight / gA, gA );` : 'gl_FragColor = vec4( outgoingLight, diffuseColor.a );');
  };
  m.customProgramCacheKey = () => 'car' + (hero ? '+hero' : '') + (glass ? '+glass' : ''); return m;
}
const carPaintMat = carMat();
