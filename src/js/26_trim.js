// =====================================================================================
// The solid parts of buildings: copings, cornices and string courses, pilasters, awnings and canopies, balconies, bays that stand
// out from the wall, the fins, crowns and masts of towers, pitched roofs with eaves and gutters, and what stands on flat roofs.
// Only for the eye: none of it is in anybody's way (what a car runs into is the outline on the map).
// =====================================================================================
const TRIM = new PB('paint'), FINE = new PB('paint'), SEE = new PB('glass'), THREAD = new PB('wire');       // what gives a building its shape; the small things on it, not drawn from far off; what can be seen through (balcony rails); wires and ropes
const TRIMC = [0xe9e5da, 0x2f3236, 0xd2c8b4, 0x4a5256, 0xf1efe8, 0x57483a].map(h => col(h)), shade = (c, k) => { const q = c.clone(); q.r = Math.min(1, q.r * k); q.g = Math.min(1, q.g * k); q.b = Math.min(1, q.b * k); return q; };
const wallOf = (P, i) => { const a = P[i], c = P[(i + 1) % P.length], L = Math.hypot(c[0] - a[0], c[1] - a[1]) || 1, dx = (c[0] - a[0]) / L, dz = (c[1] - a[1]) / L; return { a, c, L, dx, dz, nx: dz, nz: -dx, ry: Math.atan2(dz, -dx), at: (s, o = 0) => [a[0] + dx * s + dz * o, a[1] + dz * s - dx * o] }; };      // at(s, o): the spot s meters along the wall and o meters out from it
// the top of a wall that stands up round a flat roof: a metal cap with a drip edge, and its inner face
function coping(P, yRoof, yTop, c, inner, out = 0.06, deep = 0.3) { TRIM.as('pmetal').ring(P, [[0, yTop - 0.02], [out, yTop - 0.02], [out, yTop + 0.09], [-deep, yTop + 0.11]], c); TRIM.as('paint', 0.85).ring(P, [[-deep, yTop + 0.11], [-deep, yRoof]], inner); }
const up_ = (prof, y) => prof.map(q => [q[0], q[1] + y]);
function trims(b, tint, st) {
  const P = b.P, n = P.length, hs = k => hashStr(b.id + k), base = b.y0 || 0, gf = base + Math.min(b.gf, b.h - base), top = b.h + 0.5, s = b.style, on = i => st[i], street = st.some(q => q), dk = shade(tint, 0.62), noted = b.mans !== undefined || b.corn !== undefined || b.eave !== undefined || b.ff;
  const tc = s === 'brick' ? TRIMC[hs('c') < 0.6 ? 2 : 1] : TRIMC[Math.floor(hs('c') * TRIMC.length)], lv = Math.max(1, b.lv), up = lv > 1 ? (b.h - gf) / (lv - 1) : 0;
  coping(P, b.h + 0.02, top, s === 'brick' && hs('k') < 0.6 ? TRIMC[2] : hs('k') < 0.5 ? TRIMC[1] : TRIMC[0], shade(tint, 0.8));
  if (!noted) {
    if (s === 'brick') {
      TRIM.as('brick').ring(P, up_([[0, -0.66], [0.05, -0.62], [0.05, -0.46], [0.11, -0.42], [0.11, -0.28], [0.18, -0.24], [0.18, -0.03], [0.05, -0.02]], top), shade(tint, 0.9));
      for (let i = 0; i < n; i++) if (st[i]) { const w = wallOf(P, i); FINE.as('brick'); for (let q = 0.3; q < w.L - 0.2; q += 0.42) { const p = w.at(q, 0.09); FINE.box(p[0], top - 0.54, p[1], 0.15, 0.17, 0.12, w.ry, shade(tint, 0.8)); } }      // a row of dentils
    } else if (s === 'store' && hs('x') < 0.45) {
      TRIM.as('paint').ring(P, up_([[0, -0.52], [0.05, -0.50], [0.05, -0.38], [0.13, -0.31], [0.20, -0.20], [0.33, -0.15], [0.33, -0.03], [0.05, -0.02]], top), tc, on);
      for (let i = 0; i < n; i++) if (st[i]) { const w = wallOf(P, i), k = Math.max(2, Math.round(w.L / 1.3)); FINE.as('paint'); for (let q = 0; q <= k; q++) { const p = w.at(0.15 + (w.L - 0.3) * q / k, 0.1); FINE.box(p[0], top - 0.36, p[1], 0.11, 0.36, 0.2, w.ry, tc); } }                       // brackets
    } else if (s === 'store' || s === 'office' || s === 'concrete') { if (hs('x') < 0.8) TRIM.as('pmetal').ring(P, up_([[0, -0.30], [0.05, -0.30], [0.05, -0.02]], top), tc); }
    else TRIM.as('paint').ring(P, up_([[0, -0.20], [0.27, -0.15], [0.27, -0.03], [0.05, -0.02]], top), tc);
  }
  if (b.mans !== undefined) TRIM.as('seam').ring(P, up_([[0, 0], [0.52, 0.02], [0.52, 0.16], [0.10, b.mh || 1.5], [0, b.mh || 1.5]], b.h + 0.66 - (b.mh || 1.5)), col(b.mans));
  if (b.corn !== undefined) TRIM.as('paint').ring(P, up_([[0, -0.5], [0.07, -0.46], [0.07, -0.34], [0.20, -0.24], [0.26, -0.14], [0.42, -0.10], [0.42, 0], [0, 0.02]], b.h + 0.68), col(b.corn));
  if (b.eave !== undefined) TRIM.as('paint').ring(P, up_([[0, -0.3], [1.15, -0.24], [1.15, 0], [0, 0.03]], b.h + 0.7), col(b.eave));
  if (b.cb !== undefined && !MODERN[s]) TRIM.as('brick').ring(P, [[0.06, 0], [0.06, 0.92], [0, 0.98]], clay(b.cb));
  if (street && !base && lv > 1 && /store|brick|mixed|condo|apt_old/.test(s)) TRIM.as(s === 'brick' ? 'stone' : 'paint').ring(P, up_([[0, -0.07], [0.09, -0.03], [0.14, 0.04], [0.14, 0.11], [0, 0.17]], gf), tc, on);
  if (s === 'brick') for (let f = 2; f < lv; f++) TRIM.as('stone').ring(P, up_([[0, -0.05], [0.045, -0.04], [0.045, 0.07], [0, 0.10]], gf + up * (f - 1)), TRIMC[2], on);
  // the street floor: a pier between each pair of shop fronts, and a painted band over them that the names hang on
  const shops = !base && /store|brick|mixed|mall|wood/.test(s) && b.gf <= 6.5, band = hs('f') < 0.55 && b.aw === undefined, bc = col([0x24323a, 0x3a2a24, 0xe6e0d2, 0x1f3a34, 0x2a2c30, 0x54483c][Math.floor(hs('g') * 6)]); if (shops && band && s !== 'mall') b.band = 0.05;      // (how far that band stands out: letters without a board are fixed to it, 40_buildings.js)
  for (let i = 0; i < n; i++) {
    const w = wallOf(P, i); if (w.L < 2.3) continue;
    if (st[i]) {
      if (!shops) continue; const nb = Math.max(1, Math.round(w.L / STYLE[s][1])), pc = s === 'brick' ? shade(tint, 0.92) : s === 'wood' ? dk : hs('p') < 0.5 ? shade(tint, 1.06) : tc, h = gf * 0.80;
      if (band && s !== 'mall') TRIM.as('paint').ring(P, up_([[0, 0], [0.05, 0.02], [0.05, gf * 0.17], [0, gf * 0.17 + 0.03]], gf * 0.805), bc, q => q === i);
      TRIM.as(s === 'brick' ? 'brick' : s === 'wood' ? 'wood' : 'paint'); for (let j = 0; j <= nb; j++) { const e = j === 0 ? 0.17 : j === nb ? w.L - 0.17 : w.L * j / nb, p = w.at(e, 0.055); if (inOpening(b, i, e, 0.2)) continue; TRIM.box(p[0], h / 2, p[1], 0.3, h, 0.13, w.ry, pc); }
      FINE.as('stone'); for (let j = 0; j <= nb; j++) { const e = j === 0 ? 0.17 : j === nb ? w.L - 0.17 : w.L * j / nb, p = w.at(e, 0.07); if (inOpening(b, i, e, 0.2)) continue; FINE.box(p[0], 0.24, p[1], 0.38, 0.48, 0.19, w.ry, TRIMC[2]); FINE.box(p[0], h + 0.04, p[1], 0.38, 0.14, 0.19, w.ry, pc); }
    } else if (w.L > 5 && hs('d' + i) < 0.5) {      // a rainwater pipe down a wall at the back, and now and then the box where the current comes in
      const p = w.at(0.35, 0.07), q = [p[0], p[1]]; FINE.as('pmetal').pipe([[q[0], top - 0.35, q[1]], [q[0], base + 0.35, q[1]], [q[0] + w.nx * 0.16, base + 0.14, q[1] + w.nz * 0.16]], 0.045, hs('k') < 0.5 ? TRIMC[1] : TRIMC[3], 5); FINE.box(q[0], top - 0.32, q[1], 0.2, 0.22, 0.16, w.ry, TRIMC[3]);
      if (!base && hs('e' + i) < 0.4) { const m = w.at(1.2, 0.1); FINE.box(m[0], 1.45, m[1], 0.5, 0.8, 0.2, w.ry, col(0x8f9598)); FINE.box(m[0], 2.6, m[1], 0.05, 1.5, 0.05, w.ry, col(0x8f9598)); }
    }
  }
}
// A cloth awning over a shop window: strips of cloth sewn side by side (every second one white, on some), a scalloped edge hanging down in front, a bar and two arms that hold it out
function awning(x, z, nx, nz, w, yT, c, dp = 1.15, stripe) {      // stripe: the color of every second strip; null: none; left out: white on some
 
  const rx = nz, rz = -nx, yB = yT - 0.46, n = Math.max(4, Math.round(w / 0.3)), st = stripe !== undefined ? !!stripe : hashStr(x.toFixed(1) + z.toFixed(1)) < 0.4, wt = stripe || col(0xf0ece0), pt = (s, t, dy = 0) => [x + rx * (s - 0.5) * w + nx * (0.05 + dp * t), lerp(yT, yB, t) + dy, z + rz * (s - 0.5) * w + nz * (0.05 + dp * t)]; TRIM.as('cloth');
  for (let i = 0; i < n; i++) { const k = st && i % 2 ? wt : c, a = i / n, e = (i + 1) / n; TRIM.quad(pt(a, 0), pt(e, 0), pt(e, 1), pt(a, 1), k); TRIM.quad(pt(a, 1), pt(e, 1), pt(e, 1, -0.17), pt(a, 1, -0.17), k); const m = [a + (e - a) * 0.25, a + (e - a) * 0.75]; TRIM.quad(pt(a, 1, -0.17), pt(e, 1, -0.17), pt(m[1], 1, -0.235), pt(m[0], 1, -0.235), k); }
  for (const s of [0, 1]) { TRIM.tri(pt(s, 0), pt(s, 1), pt(s, 0, yB - yT), c); }
  FINE.as('steel').pipe([pt(0, 1, -0.03), pt(1, 1, -0.03)], 0.016, TRIMC[3], 4); for (const s of [0.02, 0.98]) FINE.pipe([pt(s, 0, yB - yT - 0.03), pt(s, 1, -0.03)], 0.014, TRIMC[3], 4);
}
// A flat metal canopy over the pavement: a rim round it, lamps set in its underside, rods that hold it from the wall
function canopy(w, s0, s1, y, dp, c, rods = true) {
  const L = s1 - s0, m = w.at((s0 + s1) / 2, dp / 2), f = w.at((s0 + s1) / 2, dp); TRIM.as('pmetal').box(m[0], y, m[1], L, 0.06, dp, w.ry, shade(c, 1.25)); TRIM.box(f[0], y + 0.02, f[1], L + 0.08, 0.2, 0.07, w.ry, c); for (const s of [s0, s1]) { const p = w.at(s, dp / 2); TRIM.box(p[0], y + 0.02, p[1], 0.07, 0.2, dp, w.ry, c); }
  const k = Math.max(1, Math.round(L / 2.1)); for (let i = 0; i < k; i++) { const p = w.at(s0 + (i + 0.5) * L / k, dp * 0.55); GLOW.box(p[0], y - 0.035, p[1], 0.15, 0.015, 0.15, w.ry, col(0xffe9c8)); }
  if (rods) { const q = Math.max(2, Math.round(L / 3.4)); FINE.as('steel'); for (let i = 0; i < q; i++) { const s = s0 + 0.4 + (L - 0.8) * i / (q - 1), a = w.at(s, 0.02), e = w.at(s, dp - 0.12); FINE.pipe([[a[0], y + 1.05, a[1]], [e[0], y + 0.1, e[1]]], 0.014, TRIMC[3], 4); } }
}
// A balcony that stands out from the wall: its floor, a rail of glass or of bars round three sides, a handrail and posts. s: where along the wall its middle is; o: how far out the wall stands there
function balcony(w, s, o, y, wd, dp, c, rc, bars) {
  const m = w.at(s, o + dp / 2), f = w.at(s, o + dp - 0.04); TRIM.as('conc').box(m[0], y, m[1], wd, 0.17, dp, w.ry, c); const y0 = y + 0.13, y1 = y + 1.02, P = (q, k, h) => { const p = w.at(s + q * (wd / 2 - 0.04), o + k); return [p[0], h, p[1]]; };
  SEE.as(bars ? 'bars' : 'glass'); const sc = bars ? rc : shade(rc, 1.0), e = dp - 0.04; for (const [a, b] of [[[-1, e], [1, e]], [[-1, 0], [-1, e]], [[1, 0], [1, e]]]) SEE.quad(P(a[0], a[1], y0), P(b[0], b[1], y0), P(b[0], b[1], y1), P(a[0], a[1], y1), sc);
  FINE.as('pmetal').box(f[0], y1 + 0.02, f[1], wd - 0.02, 0.05, 0.06, w.ry, rc); for (const q of [-1, 1]) { const p = w.at(s + q * (wd / 2 - 0.04), o + e / 2), g = w.at(s + q * (wd / 2 - 0.04), o + e); FINE.box(p[0], y1 + 0.02, p[1], 0.06, 0.05, e, w.ry, rc); FINE.box(g[0], (y + y1) / 2, g[1], 0.05, y1 - y, 0.05, w.ry, rc); }
}
// ---- on flat roofs
function rooftop(b, r, tint, lv) {
  const P = b.P, ry = b.rect[4] * D2R, y = b.h + 0.02, free = (x, z, m) => { if (!inPoly(x, z, P)) return false; for (let q = 0; q < 8; q++) if (!inPoly(x + Math.cos(q * 0.785) * m, z + Math.sin(q * 0.785) * m, P)) return false; return true; };
  const u = [Math.sin(ry), Math.cos(ry)], v = [Math.cos(ry), -Math.sin(ry)], off = (x, z, a, c) => [x + v[0] * a + u[0] * c, z + v[1] * a + u[1] * c], put = [], clear = (x, z, m) => put.every(q => Math.hypot(q[0] - x, q[1] - z) > q[2] + m), spot = m => { for (let k = 0; k < 24; k++) { const x = lerp(b.x0, b.x1, r()), z = lerp(b.z0, b.z1, r()); if (free(x, z, m) && clear(x, z, m)) { put.push([x, z, m]); return [x, z]; } } return null; };
  const lt = col(0xa9aeb0), md = col(0x878c8f), dk = col(0x3a3d40), wide = Math.min(b.rect[2], b.rect[3]);
  if (lv >= 3 && b.area > 260) { const p = spot(3.6); if (p) { TRIM.as('paint', 0.85).box(p[0], y + 1.35, p[1], 4.0, 2.7, 3.2, ry, shade(tint, 0.95)); TRIM.as('pmetal').rbox(p[0], y + 2.76, p[1], 4.4, 0.14, 3.6, ry, TRIMC[3], 0.02); const d = off(p[0], p[1], 0.7, 1.62); TRIM.box(d[0], y + 1.05, d[1], 0.95, 2.1, 0.06, ry, col(0x5c6165)); } }      // the head of the stairs
  const units = b.area < 160 ? 1 : clamp(Math.floor(b.area / 420) + 1, 1, 7);
  for (let k = 0; k < units; k++) {
    const w = 1.7 + r() * 1.7, d = 1.3 + r() * 1.0, h = 1.0 + r() * 0.7, p = spot(Math.min(2.4, wide * 0.3)); if (!p) continue; const [x, z] = p, c = r() < 0.5 ? lt : md;
    TRIM.as('conc').box(x, y + 0.09, z, w - 0.2, 0.18, d - 0.2, ry, md); TRIM.as('pmetal').rbox(x, y + 0.18 + h / 2, z, w, h, d, ry, c, 0.03); TRIM.as('ribs'); for (const sd of [-1, 1]) { const q = off(x, z, -w * 0.18, sd * (d / 2 + 0.008)); TRIM.box(q[0], y + 0.2 + h * 0.48, q[1], w * 0.5, h * 0.66, 0.02, ry, shade(c, 0.55)); }
    const fans = w > 2.5 ? 2 : 1; for (let f = 0; f < fans; f++) { const q = off(x, z, (f - (fans - 1) / 2) * 1.05 + w * 0.1, 0); TRIM.as('pmetal').turn(q[0], y + 0.18 + h, q[1], [[0.46, 0], [0.42, 0.16], [0.38, 0.16], [0.36, 0.04]], c, 12); TRIM.as('matte').turn(q[0], y + 0.2 + h, q[1], [[0.37, 0.03], [0, 0.06]], dk, 12); }
    if (r() < 0.6) { const s = r() < 0.5 ? -1 : 1, L = 1.6 + r() * 2.4, q = off(x, z, s * (w / 2 + L / 2), 0); if (inPoly(q[0], q[1], P)) { TRIM.as('steel').box(q[0], y + 0.55, q[1], L, 0.42, 0.55, ry, lt); const e = off(x, z, s * (w / 2 + L - 0.2), 0); TRIM.box(e[0], y + 0.2, e[1], 0.42, 0.4, 0.55, ry, lt); } }      // a duct
  }
  for (let k = 0, m = clamp(Math.floor(b.area / 260), 1, 8); k < m; k++) { const p = spot(0.7); if (!p) continue; const q = r(); if (q < 0.45) FINE.as('steel').turn(p[0], y, p[1], [[0.16, 0], [0.16, 0.34], [0.34, 0.36], [0.30, 0.50], [0.10, 0.60], [0, 0.61]], lt, 10); else if (q < 0.75) FINE.as('matte').turn(p[0], y, p[1], [[0.055, 0], [0.055, 0.7], [0.04, 0.7]], dk, 6);
    else { TRIM.as('paint').box(p[0], y + 0.14, p[1], 1.3, 0.28, 1.3, ry, TRIMC[0]); TRIM.as('gloss', 0.08); const a = [-1, 1, 1, -1].map((s, i) => off(p[0], p[1], s * 0.6, (i < 2 ? -1 : 1) * 0.6)), t = [p[0], y + 0.62, p[1]]; for (let i = 0; i < 4; i++) { const e = a[i], g = a[(i + 1) % 4]; TRIM.tri([e[0], y + 0.28, e[1]], [g[0], y + 0.28, g[1]], t, col(0x6f8896)); } } }      // vents and skylights
  if (b.area > 420 && lv < 9 && hashStr(b.id + 'sun') < 0.3) for (let k = 0; k < 3; k++) {       // solar panels in rows, leaning to the south
    const p = spot(5.2); if (!p) continue; for (let i = -2; i <= 2; i++) { const z = p[1] + i * 1.75, L = 8.4; TRIM.as('gloss', 0.12).box(p[0], y + 0.5, z, L, 0.045, 1.05, 0, col(0x0f1830), 0.42); FINE.as('pmetal'); for (let j = 0; j <= 7; j++) FINE.box(p[0] - L / 2 + L * j / 7, y + 0.505, z, 0.035, 0.05, 1.07, 0, lt, 0.42); for (const j of [-3.6, 0, 3.6]) FINE.box(p[0] + j, y + 0.36, z + 0.42, 0.05, 0.72, 0.05, 0, lt); }
  }
}
// ---- the head of a tower
function crown(b, wall, glass) {
  const P = b.P, base = b.y0 || 0, H = b.h, tall = H - base, hs = k => hashStr((b.part || b.id) + k), top = H + 1.1; coping(P, H + 0.02, top, TRIMC[hs('k') < 0.6 ? 3 : 0], shade(wall, 0.8), 0.09, 0.4);
  if (b.eave !== undefined) TRIM.as('pmetal').ring(P, up_([[0, -0.34], [1.5, -0.24], [1.5, 0], [0, 0.04]], H + 1.22), col(b.eave));
  if (b.crown !== 'none' && b.area > 350 && tall > 24) {     // the plant on the roof, behind a louvered screen set in from the edge
    const [cx, cz, lng, sht, ang] = b.rect, hh = b.crown === 'tall' ? 9 : 4.6, u = fwd(ang), v = rightOf(ang), a = lng * 0.27, c = sht * 0.27, Q = [[-1, -1], [-1, 1], [1, 1], [1, -1]].map(s => [cx + u[0] * a * s[0] + v[0] * c * s[1], cz + u[1] * a * s[0] + v[1] * c * s[1]]); let ar = 0; for (let i = 0; i < 4; i++) { const p = Q[i], q = Q[(i + 1) % 4]; ar += p[0] * q[1] - q[0] * p[1]; } if (ar > 0) Q.reverse();
    for (let i = 0; i < 4; i++) { const w = wallOf(Q, i), nb = Math.max(1, Math.round(w.L / 3.1)); for (let j = 0; j < nb; j++) fq(w.at(w.L * j / nb), w.at(w.L * (j + 1) / nb), H, H + hh, FAC.names.tw_x, wall); }
    coping(Q, H, H + hh, TRIMC[3], shade(wall, 0.6), 0.08, 0.25); TRIM.as('matte').quad(...Q.map(q => [q[0], H + hh * 0.45, q[1]]), col(0x5a5d60));
    for (const s of [-0.5, 0.5]) { const x = cx + u[0] * a * s, z = cz + u[1] * a * s, k = Math.min(2.6, c * 0.6); TRIM.as('pmetal').turn(x, H + hh * 0.45, z, [[k, 0], [k, hh * 0.42], [k * 0.86, hh * 0.44], [k * 0.8, hh * 0.3], [0, hh * 0.3]], col(0x8d9296), 16); }
  }
  const red = col(0xff1f10); if (tall > 55) for (const p of P.filter((_, i) => i % Math.max(1, Math.round(P.length / 4)) === 0)) { TRIM.as('steel').box(p[0], top + 0.35, p[1], 0.06, 0.6, 0.06, 0, TRIMC[3]); GLOW.sph(p[0], top + 0.75, p[1], 0.16, red); }      // red lamps for aircraft
  if (H > 100) { const [cx, cz] = b.rect, y = H + (b.crown === 'none' ? 0 : b.crown === 'tall' ? 9 : 4.6), h = 8 + hs('m') * 12; TRIM.as('steel').pipe([[cx, y, cz], [cx, y + h * 0.5, cz], [cx, y + h, cz]], [0.22, 0.13, 0.05], TRIMC[0], 8); GLOW.sph(cx, y + h + 0.1, cz, 0.2, red); GLOW.sph(cx, y + h * 0.5, cz, 0.18, red); }
  if (tall > 40 && hs('led') < 0.42) { const c = [0xfff0d6, 0xbfe6ff, 0x5fe8ff, 0xff5fae, 0xfff0d6][Math.floor(hs('col') * 5)]; GLOW.ring(P, up_([[0.10, -0.42], [0.13, -0.40], [0.13, -0.26], [0.10, -0.24]], top), col(c)); if (hs('l2') < 0.4 && b.crown !== 'none') GLOW.ring(P, up_([[0.10, 0], [0.13, 0.02], [0.13, 0.12], [0.10, 0.14]], base + Math.min(b.gf, tall) + 0.3), col(c)); }     // a line of light round the top, after dark
}
// ---- a pitched roof with some thickness to it: eaves, soffits, gutters, boards up the gables, a ridge, a chimney
function gableRoof(b, r, tint, gq) {
  const [cx, cz, lng, sht, ang] = b.rect, u = fwd(ang), v = rightOf(ang), oh = 0.55, ha = lng / 2 + oh, hw = sht / 2 + oh, ey = b.h, rise = sht * 0.3, sl = rise / (sht / 2), ye = ey - sl * oh, ry = ey + rise, th = 0.17, wt = hashStr(b.id + 'w') < 0.75 ? col(0xefece4) : TRIMC[1], rad = ang * D2R;
  const pt = (su, sv, y) => [cx + u[0] * ha * su + v[0] * hw * sv, y, cz + u[1] * ha * su + v[1] * hw * sv];
  for (const sv of [1, -1]) {
    gq.quadUp(pt(-1, sv, ye + th), pt(1, sv, ye + th), pt(1, 0, ry + th), pt(-1, 0, ry + th), [0, 0, lng / 3, Math.hypot(hw, ry - ye) / 3]); TRIM.as('paint').quad(pt(-1, sv, ye), pt(1, sv, ye), pt(1, 0, ry), pt(-1, 0, ry), shade(wt, 0.85));
    const g = pt(0, sv, ye + th - 0.08), gx = g[0] + v[0] * sv * 0.05, gz = g[2] + v[1] * sv * 0.05; TRIM.as('pmetal').box(gx, g[1], gz, 0.13, 0.13, ha * 2, rad, wt);                                     // the gutter
    for (const su of [1, -1]) { TRIM.as('paint').quad(pt(su, sv, ye - 0.06), pt(su, 0, ry - 0.06), pt(su, 0, ry + th + 0.02), pt(su, sv, ye + th + 0.02), wt); const d = [cx + u[0] * (lng / 2 - 0.1) * su + v[0] * (sht / 2 + 0.06) * sv, cz + u[1] * (lng / 2 - 0.1) * su + v[1] * (sht / 2 + 0.06) * sv]; if ((su > 0) === (sv > 0)) FINE.as('pmetal').pipe([[gx + u[0] * (lng / 2 - 0.1) * su, ye + 0.05, gz + u[1] * (lng / 2 - 0.1) * su], [d[0], ye - 0.35, d[1]], [d[0], 0.2, d[1]]], 0.04, wt, 5); }
  }
  for (const sv of [1, -1]) TRIM.as('matte').quad(pt(-1, 0, ry + th + 0.03), pt(1, 0, ry + th + 0.03), [pt(1, sv * 0.16 / hw, 0)[0], ry + th + 0.03 - sl * 0.16, pt(1, sv * 0.16 / hw, 0)[2]], [pt(-1, sv * 0.16 / hw, 0)[0], ry + th + 0.03 - sl * 0.16, pt(-1, sv * 0.16 / hw, 0)[2]], shade(col(0x6a6c70), 0.8));
  for (const su of [1, -1]) {      // the wall goes on up to the ridge, with a louvered vent in it
    const e = (sv, k = 0) => [cx + u[0] * (lng / 2 + k) * su + v[0] * sht / 2 * sv, cz + u[1] * (lng / 2 + k) * su + v[1] * sht / 2 * sv], A = e(-1), B = e(1), out = (B[1] - A[1]) * u[0] * su - (B[0] - A[0]) * u[1] * su > 0; facB.gable(out ? A : B, out ? B : A, ey, ry, FAC.names[STYLE[b.style][0]], tint);
    if (sht > 6) { const p = [cx + u[0] * (lng / 2 + 0.03) * su, cz + u[1] * (lng / 2 + 0.03) * su]; TRIM.as('paint').rbox(p[0], ey + rise * 0.42, p[1], 0.8, 0.95, 0.07, rad, wt, 0.015); TRIM.as('ribs').box(p[0], ey + rise * 0.42, p[1], 0.6, 0.75, 0.09, rad, shade(wt, 0.7)); }
  }
  if (r() < 0.6 && lng > 7) { const x = cx + u[0] * lng * 0.2 + v[0] * 0.5, z = cz + u[1] * lng * 0.2 + v[1] * 0.5; TRIM.as('brick').box(x, (ey + ry + 1.0) / 2, z, 0.62, ry + 1.0 - ey, 0.86, rad, col(0x8a5a48)); TRIM.as('stone').rbox(x, ry + 1.04, z, 0.78, 0.12, 1.02, rad, TRIMC[2], 0.02); for (const s of [-0.2, 0.2]) TRIM.as('matte').turn(x + u[0] * s, ry + 1.08, z + u[1] * s, [[0.11, 0], [0.09, 0.26], [0.11, 0.3], [0.07, 0.3]], col(0xa5684c), 8); }
}
// ---- doors: a step, a lamp each side, and over a house's front door a little roof on brackets
const DOORS = [];                  // where they are: [x, z] (nothing is planted there: 32_meadow.js)
function doorway(name, pa, pb, b) {
  DOORS.push([(pa[0] + pb[0]) / 2, (pa[1] + pb[1]) / 2]); if ((b.open || []).some(o => Math.hypot((pa[0] + pb[0]) / 2 - o.x, (pa[1] + pb[1]) / 2 - o.z) < o.hw + 1.6)) return;      // (a front of its own took the place of that one)
  const L = Math.hypot(pb[0] - pa[0], pb[1] - pa[1]), w = wallOf([pa, pb], 0), m = L / 2, sc = (s, y) => { const p = w.at(s, 0.02), q = w.at(s, 0.1); FINE.as('pmetal').box(p[0], y, p[1], 0.1, 0.22, 0.05, w.ry, TRIMC[1]); FINE.turn(q[0], y - 0.1, q[1], [[0.05, 0], [0.075, 0.03], [0.075, 0.05]], TRIMC[1], 8); FINE.turn(q[0], y + 0.12, q[1], [[0.09, 0], [0.02, 0.07], [0, 0.08]], TRIMC[1], 8); GLOW.cyl(q[0], y - 0.05, q[1], 0.055, 0.17, col(0xffe0b0)); };
  if (name === 'hs_door' || name === 'hall_door') {
    const p = w.at(m, 0.45); TRIM.as('conc').rbox(p[0], 0.09, p[1], 1.9, 0.18, 0.95, w.ry, col(0xb5b1a8), 0.025); sc(m + 0.95, 1.95);
    if (name === 'hs_door') { const y = 2.55, e = (s, o, h) => { const q = w.at(m + s, o); return [q[0], h, q[1]]; }, rc = col(0x5f6164), wt = col(0xefece4); TRIM.as('matte'); for (const s of [-1, 1]) { TRIM.quad(e(s * 1.05, 0, y), e(s * 1.05, 0.95, y), e(0, 0.95, y + 0.52), e(0, 0, y + 0.52), rc); } TRIM.as('paint'); for (const s of [-1, 1]) { TRIM.quad(e(s * 1.05, 0.95, y - 0.12), e(s * 1.05, 0.95, y + 0.03), e(0, 0.95, y + 0.55), e(0, 0.95, y + 0.36), wt); TRIM.pipe([e(s * 0.85, 0.05, y - 0.75), e(s * 0.85, 0.45, y - 0.5), e(s * 0.85, 0.85, y - 0.02)], 0.035, wt, 4); } TRIM.box(...e(0, 0.47, y - 0.05), 2.0, 0.07, 0.95, w.ry, wt); }
  } else if (name === 'cg_lobby') { canopy(w, m - Math.min(1.6, L * 0.42), m + Math.min(1.6, L * 0.42), 3.0 > b.gf * 0.74 ? b.gf * 0.76 : 3.0, 1.25, TRIMC[1]); sc(m - Math.min(1.35, L * 0.4), 2.0); sc(m + Math.min(1.35, L * 0.4), 2.0); }
  else if (name === 'og_door') canopy(w, m - 2.3, m + 2.3, Math.min(b.gf * 0.80, 3.9), 2.2, TRIMC[1]);
}
