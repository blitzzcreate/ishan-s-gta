// =====================================================================================
// The solid parts of buildings: copings, cornices and string courses, pilasters, awnings and canopies, balconies, bays that stand
// out from the wall, the fins, crowns and masts of towers, pitched roofs with eaves and gutters, and what stands on flat roofs.
// Only for the eye: none of it is in anybody's way (what a car runs into is the outline on the map).
// =====================================================================================
const TRIM = new PB('paint'), FINE = new PB('paint'), SEE = new PB('glass'), THREAD = new PB('wire');       // what gives a building its shape; the small things on it, not drawn from far off; what can be seen through (balcony rails); wires and ropes
// Light that lamps throw on the wall they hang on, after dark: soft pictures of it laid over the wall, all of a town in one batch. WASH.put(x, y, z: the middle of the picture on the wall, h: where the wall looks (degrees), wide, high, the light's color times that of the
// wall, sort: 0 a lamp that shines up and down, 1 one set into the underside of something above, 2 one that hangs before a sign or a board)
function PATCHES(cols, draw, look, o) {      // cols: how many pictures lie side by side on its sheet, each twice as high as wide
  const P = [], U = [], K = [], I = []; let m = null;
  function sheet() {
    const N = 96, c = mkCanvas(N * cols, N * 2), g = c.getContext('2d'), d = g.createImageData(N * cols, N * 2), D = d.data; for (let k = 0; k < cols; k++) for (let j = 0; j < N * 2; j++) for (let i = 0; i < N; i++) { const q = draw(k, (i + 0.5) / N * 2 - 1, 1 - (j + 0.5) / N), o = (j * N * cols + k * N + i) * 4; for (let e = 0; e < 3; e++) D[o + e] = clamp(Math.pow(Math.max(0, q[e] === undefined ? q : q[e]), 1 / 2.2), 0, 1) * 255; D[o + 3] = 255; }
    g.putImageData(d, 0, 0); return texFrom(c, { aniso: 4 });
  }
  return { put(x, y, z, h, w, hh, c, sort) { const n = fwd(h), r = [-Math.cos(h * D2R), Math.sin(h * D2R)], o = P.length / 3; for (const [s, t] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) { P.push(x + r[0] * s * w / 2 + n[0] * 0.012, y + t * hh / 2, z + r[1] * s * w / 2 + n[1] * 0.012); U.push((sort + 0.02 + 0.96 * (s + 1) / 2) / cols, 0.01 + 0.98 * (t + 1) / 2); K.push(c.r, c.g, c.b); } I.push(o, o + 2, o + 1, o, o + 3, o + 2); },
    mesh() { if (!I.length) return; const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(U, 2)); g.setAttribute('color', new THREE.Float32BufferAttribute(K, 3)); g.setIndex(I);
      m = new THREE.MeshBasicMaterial({ transparent: true, depthWrite: false, map: sheet(), vertexColors: true, fog: false, side: THREE.DoubleSide, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2, ...look }); if (look.blendDst === THREE.SrcColorFactor) { m.onBeforeCompile = sh => { sh.fragmentShader = sh.fragmentShader.replace('#include <tonemapping_fragment>', ''); }; m.customProgramCacheKey = () => 'stain'; }      // (what the wall is multiplied with has nothing to do with the exposure)
      bySquare(g, m, { sq: SQ, cell: 192, cast: false, receive: false, dull: true, ...o }); return m; } };
}
const WASH = PATCHES(3, (k, u, v) => {
  let q; if (k === 0) { const r = Math.abs(v) + 0.012, a = u / (r * 0.95 + 0.05); q = Math.exp(-a * a * 2.4) * 0.030 / (r * r * 0.9 + 0.030) * (1 - Math.abs(v)); } else if (k === 1) { const t = (1 - v) / 2, w = 0.10 + 0.95 * Math.sqrt(t), a = u / w; q = Math.exp(-Math.pow(Math.abs(a), 3) * 1.6) * Math.min(1, t * 9) * Math.pow(1 - t, 1.3); } else { const r = Math.hypot(u, (v - 0.25) * 1.05); q = Math.pow(Math.max(0, 1 - r), 1.7) * 1.1; }
  return q * Math.min(1, (1 - Math.abs(u)) * 6, (1 - Math.abs(v)) * 8);
}, ADDED1, { far: 200, order: 3 });
// What water leaves on a wall, below a hole in the parapet, a pipe that drips, an iron bracket: the wall behind it gets darker by it. sort: 0 a broad dark run, 1 a few thin ones, 2 rust
const STAIN = PATCHES(3, (k, u, v) => {
  const t = (1 - v) / 2, n = (f, s) => { const x = u * f + s, i = Math.floor(x), g = x - i, h = j => Math.abs(Math.sin(j * 127.1 + s * 311.7) * 43758.5453) % 1; return lerp(h(i), h(i + 1), g * g * (3 - 2 * g)); }, run = n(7, k * 5 + 1) * 0.6 + n(17, k * 3 + 2) * 0.4, len = 0.25 + 0.75 * n(9, k + 7), edge = Math.pow(Math.max(0, 1 - Math.abs(u) / (k === 0 ? 0.55 + 0.45 * t : 0.9)), 0.7), a = edge * clamp((len - t) / 0.35 + 0.35, 0, 1) * Math.pow(1 - t, 0.6) * (k === 1 ? clamp((run - 0.45) * 4, 0, 1) : 0.35 + 0.65 * run) * Math.min(1, t * 30) * (k === 0 ? 0.62 : k === 1 ? 0.5 : 0.6);
  return k === 2 ? [1 - a * 0.55, 1 - a * 0.80, 1 - a * 0.95] : [1 - a * 0.94, 1 - a * 0.95, 1 - a];
}, { blending: THREE.CustomBlending, blendEquation: THREE.AddEquation, blendSrc: THREE.ZeroFactor, blendDst: THREE.SrcColorFactor, blendSrcAlpha: THREE.ZeroFactor, blendDstAlpha: THREE.OneFactor }, { far: 90, order: 1 }), PLAIN1 = new THREE.Color(1, 1, 1);
const WARM = [1.0, 0.74, 0.44], lit = (c, k = 1) => new THREE.Color((c.r + 0.03) * WARM[0] * k, (c.g + 0.03) * WARM[1] * k, (c.b + 0.03) * WARM[2] * k);
const TRIMC = [0xe9e5da, 0x2f3236, 0xd2c8b4, 0x4a5256, 0xf1efe8, 0x57483a].map(h => col(h)), shade = (c, k) => { const q = c.clone(); q.r = Math.min(1, q.r * k); q.g = Math.min(1, q.g * k); q.b = Math.min(1, q.b * k); return q; };
const wallOf = (P, i) => { const a = P[i], c = P[(i + 1) % P.length], L = Math.hypot(c[0] - a[0], c[1] - a[1]) || 1, dx = (c[0] - a[0]) / L, dz = (c[1] - a[1]) / L; return { a, c, L, dx, dz, nx: dz, nz: -dx, ry: Math.atan2(dz, -dx), at: (s, o = 0) => [a[0] + dx * s + dz * o, a[1] + dz * s - dx * o] }; };      // at(s, o): the spot s meters along the wall and o meters out from it
// the top of a wall that stands up round a flat roof: a metal cap with a drip edge, and its inner face
function coping(P, yRoof, yTop, c, inner, out = 0.06, deep = 0.3) { TRIM.as('pmetal').ring(P, [[0, yTop - 0.02], [out, yTop - 0.02], [out, yTop + 0.09], [-deep, yTop + 0.11]], c); TRIM.as('paint', 0.85).ring(P, [[-deep, yTop + 0.11], [-deep, yRoof]], inner); }
const up_ = (prof, y) => prof.map(q => [q[0], q[1] + y]);
function trims(b, tint, st) {
  const P = b.P, n = P.length, hs = k => hashStr(b.id + k), base = b.y0 || 0, gf = base + Math.min(b.gf, b.h - base), top = b.h + 0.5, s = b.style, on = i => st[i], street = st.some(q => q), dk = shade(tint, 0.62), noted = b.mans !== undefined || b.corn !== undefined || b.eave !== undefined || b.ff;
  // H: what is known of it from a photograph (36_houses.js); mat: what its wall is made of
  const H = b.hs && b.hs.f && loud(b.hs.f[1]) ? Object.assign({}, b.hs, { f: null }) : b.hs || {}, known = H.w && H.w[0] !== 'glass', mat = known ? 'w_' + H.w[0] : s === 'brick' ? 'brick' : 'paint', masonry = known ? /brick|painted|long|block/.test(H.w[0]) : s === 'brick', cc = H.c ? C(H.c[1]) : null, tc = cc || (s === 'brick' ? TRIMC[hs('c') < 0.6 ? 2 : 1] : TRIMC[Math.floor(hs('c') * TRIMC.length)]), lv = Math.max(1, b.lv), up = lv > 1 ? (b.h - gf) / (lv - 1) : 0;
  coping(P, b.h + 0.02, top, cc || (s === 'brick' && hs('k') < 0.6 ? TRIMC[2] : hs('k') < 0.5 ? TRIMC[1] : TRIMC[0]), shade(tint, 0.8));
  if (H.w && !noted) {
    if (H.c && H.c[0] === 'd') TRIM.as('paint').ring(P, up_([[0, -0.46], [0.07, -0.43], [0.07, -0.30], [0.16, -0.22], [0.30, -0.17], [0.52, -0.13], [0.52, 0.01], [0.05, 0.03]], top), cc);
    else if (H.c && H.c[0] === 'm') TRIM.as('pmetal').ring(P, up_([[0, -0.36], [0.06, -0.36], [0.06, -0.02]], top), cc);
    else if (H.c && H.c[0] === 's') {      // a brick top that stands out in steps, higher over the middle of the front
      TRIM.as(mat).ring(P, up_([[0, -0.62], [0.045, -0.60], [0.045, -0.42], [0.09, -0.40], [0.09, -0.06], [0.05, -0.02]], top), tint); for (let i = 0; i < n; i++) if (st[i]) { const w = wallOf(P, i); if (w.L < 7) continue; const k = Math.max(1, Math.round(w.L / 16)); for (let q = 0; q < k; q++) { const m = w.L * (q + 0.5) / k, e = w.L / k; for (const [wd, h0, h1] of [[e * 0.46, 0, 0.36], [e * 0.26, 0.36, 0.72]]) { const p = w.at(m, -0.12); TRIM.as(mat).box(p[0], top + (h0 + h1) / 2, p[1], wd, h1 - h0, 0.3, w.ry, tint); TRIM.as('pmetal').box(p[0], top + h1 + 0.03, p[1], wd + 0.06, 0.06, 0.38, w.ry, cc); } } }
    }
  } else if (!noted) {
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
  if (b.cb !== undefined && !MODERN[s] && !H.f) TRIM.as('w_brick').ring(P, [[0.06, 0], [0.06, 0.92], [0, 0.98]], clay(b.cb));
  if (street && !b.row && !base && lv > 1 && (H.w ? !!H.l || masonry : /store|brick|mixed|condo|apt_old/.test(s))) TRIM.as(masonry ? 'stone' : 'paint').ring(P, up_([[0, -0.07], [0.09, -0.03], [0.14, 0.04], [0.14, 0.11], [0, 0.17]], gf), tc, on);
  if (masonry && !(H.w && lv > 3)) for (let f = 2; f < lv; f++) TRIM.as('stone').ring(P, up_([[0, -0.05], [0.045, -0.04], [0.045, 0.07], [0, 0.10]], gf + up * (f - 1)), TRIMC[2], on);
  // the street floor: a pier between each pair of shop fronts, and a painted band over them that the names hang on
  const shops = !base && (H.e ? H.e === 's' && H.g !== 'c' : /store|brick|mixed|mall|wood/.test(s)) && b.gf <= 6.5, band = !H.w && !b.row && !b.open && hs('f') < 0.55 && b.aw === undefined, bc = col([0x24323a, 0x3a2a24, 0xe6e0d2, 0x1f3a34, 0x2a2c30, 0x54483c][Math.floor(hs('g') * 6)]); if (shops && band && s !== 'mall') b.band = 0.05;      // (how far that band stands out: letters without a board are fixed to it, 40_buildings.js)
  for (let i = 0; i < n; i++) {
    const w = wallOf(P, i); if (w.L < 2.3) continue;
    if (st[i]) {
      if (!shops) continue; const nb = Math.max(1, Math.round(w.L / STYLE[s][1])), pw = H.p && H.p[0] !== 'glass' ? clamp(H.p[2], 0.16, 1.2) : 0.3, pk = H.p && H.p[0] !== 'glass' ? 'w_' + H.p[0] : mat, pc = H.p ? C(H.p[1]) : H.w ? tint : s === 'brick' ? shade(tint, 0.92) : s === 'wood' ? dk : hs('p') < 0.5 ? shade(tint, 1.06) : tc, h = gf * 0.80;
      if (band && s !== 'mall') TRIM.as('paint').ring(P, up_([[0, 0], [0.05, 0.02], [0.05, gf * 0.17], [0, gf * 0.17 + 0.03]], gf * 0.805), bc, q => q === i);
      for (let j = 0; j <= nb; j++) { const e = j === 0 ? pw / 2 + 0.02 : j === nb ? w.L - pw / 2 - 0.02 : w.L * j / nb, p = w.at(e, 0.055); if (inOpening(b, i, e, pw / 2 + 0.05)) continue; const q = pieceAt(b, i, clamp(e, 0.1, w.L - 0.1)); TRIM.as(q ? 'w_' + WALL.L[q.k] : !H.w && s === 'wood' ? 'wood' : pk).box(p[0], h / 2, p[1], pw, h, 0.13, w.ry, q ? q.c : pc); }
      for (let j = 0; j <= nb; j++) { const e = j === 0 ? pw / 2 + 0.02 : j === nb ? w.L - pw / 2 - 0.02 : w.L * j / nb, p = w.at(e, 0.07); if (inOpening(b, i, e, pw / 2 + 0.05)) continue; const q = pieceAt(b, i, clamp(e, 0.1, w.L - 0.1)); if (H.f || !H.w && !q) FINE.as(H.f ? 'w_' + H.f[0] : 'stone').box(p[0], (H.f ? H.f[2] : 0.48) / 2, p[1], pw + 0.08, H.f ? H.f[2] : 0.48, 0.19, w.ry, H.f ? C(H.f[1]) : TRIMC[2]); if (!H.w && !q) FINE.as(s === 'brick' ? 'brick' : 'paint').box(p[0], h + 0.04, p[1], 0.38, 0.14, 0.19, w.ry, pc); }
    } else if (w.L > 5 && hs('d' + i) < 0.5) {      // a rainwater pipe down a wall at the back, and now and then the box where the current comes in
      const p = w.at(0.35, 0.07), q = [p[0], p[1]]; FINE.as('pmetal').pipe([[q[0], top - 0.35, q[1]], [q[0], base + 0.35, q[1]], [q[0] + w.nx * 0.16, base + 0.14, q[1] + w.nz * 0.16]], 0.045, hs('k') < 0.5 ? TRIMC[1] : TRIMC[3], 5); FINE.box(q[0], top - 0.32, q[1], 0.2, 0.22, 0.16, w.ry, TRIMC[3]);
      if (!base && hs('e' + i) < 0.4) { const m = w.at(1.2, 0.1); FINE.box(m[0], 1.45, m[1], 0.5, 0.8, 0.2, w.ry, col(0x8f9598)); FINE.box(m[0], 2.6, m[1], 0.05, 1.5, 0.05, w.ry, col(0x8f9598)); }
    }
  }
}
// A gable over the front from s0 to s1 along the wall w: boards up to the ridge, a window in it, and a roof that runs back from there into the flat one behind. t: { k, c } what the wall is made of, top: where the gable begins, d: how far it stands out, roof: the color of its shingles
function gableFront(w, s0, s1, t, top, d, roof) {
  const m = (s0 + s1) / 2, wd = s1 - s0, rise = clamp(wd * 0.42, 1.6, 4.6), sort = WALL.L[t.k] || 'boards', at = (s, o, y) => { const p = w.at(s, o); return [p[0], y, p[1]]; }, k = rise / (wd / 2), eo = 0.45, rc = col(roof), wt = t.c.g < 0.12 ? shade(t.c, 1.5) : col(0xece7da), back = -7;
  TRIM.as('w_' + sort).tri(at(s0, d, top), at(s1, d, top), at(m, d, top + rise), t.c);
  for (const sd of [-1, 1]) {      // two slopes, the boards along their edges, and the boards under them
    const e = m + sd * (wd / 2 + eo), ye = top - k * eo, A = at(e, d + 0.5, ye), B = at(m, d + 0.5, top + rise), C1 = at(m, back, top + rise), D1 = at(e, back, ye), up = p => [p[0], p[1] + 0.13, p[2]]; TRIM.as('w_shingle'); if (sd > 0) TRIM.quad(up(A), up(D1), up(C1), up(B), rc); else TRIM.quad(up(B), up(C1), up(D1), up(A), rc);
    TRIM.as('paint', 0.6); if (sd > 0) TRIM.quad(B, C1, D1, A, shade(wt, 0.8)); else TRIM.quad(A, D1, C1, B, shade(wt, 0.8)); const low = p => [p[0], p[1] - 0.12, p[2]]; if (sd > 0) TRIM.quad(low(B), low(A), up(A), up(B), wt); else TRIM.quad(low(A), low(B), up(B), up(A), wt);
  }
  const wy = top + rise * 0.36, ww = clamp(wd * 0.2, 1.0, 2.4), c = w.at(m, d + 0.03), g = w.at(m, d + 0.045); TRIM.as('paint', 0.55).box(c[0], wy, c[1], ww + 0.24, 0.94, 0.06, w.ry, wt); TRIM.as('gloss', 0.08).box(g[0], wy, g[1], ww, 0.7, 0.05, w.ry, col(0x11161b)); FINE.as('paint', 0.55); const n = Math.max(2, Math.round(ww / 0.5)); for (let i = 1; i < n; i++) { const p = w.at(m - ww / 2 + ww * i / n, d + 0.074); FINE.box(p[0], wy, p[1], 0.03, 0.7, 0.02, w.ry, wt); } { const p = w.at(m, d + 0.074); FINE.box(p[0], wy, p[1], ww, 0.03, 0.02, w.ry, wt); }
}
// The top of one shop's piece of a wall (pieces, 40_buildings.js), which is what tells one old house in a row from the next: bricks laid out in steps with teeth under them, a dark cornice, a frieze of framed panels on a front of boards, a molding, or no more than a sheet of
// metal. w: the wall, q: the piece, t: { k, c } what it is made of up there, top: how high, d: how far it stands out
function crownOf(w, q, t, top, d) {
  const name = q.p.name, h = hashStr(name + 'crown'), sort = WALL.L[t.k] || 'stucco', wd = q.s1 - q.s0, m = (q.s0 + q.s1) / 2, dark = t.c.g < 0.12, P = [w.at(q.s0, d), w.at(q.s1, d), w.at(q.s1, -0.35), w.at(q.s0, -0.35)], ring = (prof, c) => TRIM.ring(P, up_(prof, top), c, k => k !== 2), cream = col([0xe9e4d6, 0xf0ede4, 0xd9d2c0][Math.floor(h * 97) % 3]), black = col([0x1d1f21, 0x26221f, 0x2b2e31][Math.floor(h * 53) % 3]);
  const cap = (c, ro = 0.42) => { const e = w.at(m, (d - 0.26) / 2); TRIM.as('pmetal', ro).box(e[0], top + 0.04, e[1], wd + 0.04, 0.10, d + 0.34, w.ry, c); }, tin = hashStr(name + 'cap') < 0.45 ? col(0x9da3a5) : t.c.g > 0.3 ? shade(t.c, 0.66) : TRIMC[1];
  if (/brick|painted|long/.test(sort)) {
    if (h < 0.42) {      // a cornice of dark metal (or painted wood) over a band of bricks that stand out
      const c = h < 0.32 ? black : cream; TRIM.as('w_' + sort).ring(P, up_([[0, -1.02], [0.045, -1.00], [0.045, -0.80], [0, -0.78]], top), shade(t.c, 0.94), k => k !== 2); TRIM.as('pmetal', 0.45); ring([[0, -0.56], [0.05, -0.54], [0.05, -0.40], [0.14, -0.33], [0.17, -0.20], [0.31, -0.13], [0.33, 0.02], [0.28, 0.07], [-0.3, 0.09]], c);
      if (h < 0.26) { FINE.as('pmetal', 0.45); for (let s = q.s0 + 0.18; s < q.s1 - 0.1; s += 0.3) { const p = w.at(s, d + 0.10); FINE.box(p[0], top - 0.30, p[1], 0.10, 0.12, 0.11, w.ry, c); } }
    } else if (h < 0.80) {      // corbelled bricks, with teeth
      TRIM.as('w_' + sort).ring(P, up_([[0, -0.62], [0.035, -0.61], [0.035, -0.44], [0.07, -0.43], [0.07, -0.02]], top), shade(t.c, 0.96), k => k !== 2); FINE.as('w_' + sort); for (let s = q.s0 + 0.2; s < q.s1 - 0.12; s += 0.407) { const p = w.at(s, d + 0.075); FINE.box(p[0], top - 0.36, p[1], 0.2, 0.135, 0.075, w.ry, shade(t.c, 0.9)); } cap(tin);
    } else { TRIM.as('w_' + sort).ring(P, up_([[0, -0.50], [0.03, -0.49], [0.03, -0.29], [0, -0.28]], top), shade(t.c, 0.92), k => k !== 2); cap(tin); }
  } else if (/boards|battens|shingle|cedar/.test(sort)) {
    const wc = sort === 'cedar' || dark ? shade(t.c, 0.72) : h < 0.62 ? cream : shade(t.c, 0.8), pw = 0.13, g = t.c; TRIM.as('paint', 0.55);
    for (const s of [q.s0 + pw / 2, q.s1 - pw / 2]) { const p = w.at(s, d + 0.012), y0 = q.yj || 3; TRIM.box(p[0], (y0 + top) / 2, p[1], pw, top - y0, 0.05, w.ry, wc); }      // boards up the corners
    if (h < 0.55 && wd > 3) {      // a frieze: a row of panels in frames
      const y0 = top - 0.86, n = Math.max(3, Math.round(wd / 1.15)), rail = (y, hh) => { const p = w.at(m, d + 0.016); TRIM.box(p[0], y, p[1], wd - 0.02, hh, 0.06, w.ry, wc); }; { const p = w.at(m, d + 0.004); TRIM.as('matte').box(p[0], y0 + 0.36, p[1], wd - 0.1, 0.66, 0.03, w.ry, shade(g, 0.86)); } TRIM.as('paint', 0.55); rail(y0, 0.11); rail(y0 + 0.50, 0.075); rail(top - 0.10, 0.14); for (let k = 1; k < n; k++) { const p = w.at(q.s0 + wd * k / n, d + 0.016); TRIM.box(p[0], top - 0.45, p[1], 0.095, 0.8, 0.055, w.ry, wc); }
      TRIM.as('paint', 0.55); ring([[0, -0.06], [0.07, -0.03], [0.12, 0.05], [0.12, 0.10], [-0.3, 0.12]], wc);
    } else { TRIM.as('paint', 0.55); ring([[0, -0.30], [0.035, -0.30], [0.035, -0.10], [0.09, -0.05], [0.14, 0.04], [0.14, 0.09], [-0.3, 0.11]], wc); }
  } else if (/stucco|float|lime/.test(sort) && h < 0.62) {
    const c = h < 0.2 ? shade(t.c, 1.12) : h < 0.42 ? shade(t.c, 0.82) : t.c; if (h < 0.42) { TRIM.as('w_float'); ring([[0, -0.52], [0.05, -0.50], [0.05, -0.32], [0.12, -0.25], [0.12, -0.12], [0.20, -0.06], [0.20, 0.05], [-0.3, 0.08]], c); } else { TRIM.as('w_' + sort); ring([[0, -0.78], [0.05, -0.77], [0.05, -0.02]], t.c); cap(tin); }
  } else cap(tin, 0.36);
}
// What hangs on the walls of any street and nobody notices until it is missing: rain pipes with their heads, lamps, louvers, a camera, a bell, conduits, the red caps the fire brigade couples its hoses to, meters round the corner. seed: a stream of its own
function fittings(b, st, tint) {
  if (b.y0 || b.shell) return; const P = b.P, H = b.hs || {}, r = mulberry(Math.floor(hashStr(b.id + 'fit') * 1e9)), top = b.h + 0.4, flat = b.roof !== 'gable', low = b.lv < 4, gf = Math.min(b.gf, b.h), al = TRIMC[r() < 0.6 ? 1 : 3], zinc = col(0x8b9092), hdg = w => Math.atan2(w.nx, w.nz) / D2R;
  const jut = (i, s) => (pieceAt(b, i, s) || {}).jut || 0, at1 = (i, s) => { const q = pieceAt(b, i, s) || pieceAt(b, i, s - 0.3) || pieceAt(b, i, s + 0.3); return q ? q.c : H.w && vivid(H.w[1]) > 0.2 ? zinc : tint; }, win = b.win || [], solid = (w, s, hw) => { const p = w.at(s); return !win.some(q => Math.hypot(q[0] - p[0], q[1] - p[1]) < q[2] + hw); }, clear = (i, w, s, hw) => s > hw && s < w.L - hw && !inOpening(b, i, s, hw) && solid(w, s, hw), plate = (w, s, y, wd, h, d, c, k = 'pmetal', out = 0) => { const p = w.at(s, d / 2 + 0.004 + out); FINE.as(k).box(p[0], y, p[1], wd, h, d, w.ry, c); };
  let hose = false; for (let i = 0; i < P.length; i++) {
    const w = wallOf(P, i); if (w.L < 3) continue; const street = st[i], pcs = pieces(b, i), hd = hdg(w), up = (i, s) => jut(i, s) || Math.max(jut(i, s - 0.3), jut(i, s + 0.3)), stain = (s, y, wd, h, sort, out = 0) => { const p = w.at(s, out); STAIN.put(p[0], y - h / 2, p[1], hd, wd, h, PLAIN1, sort); };
    // water: a hole in the parapet with a box under it and a pipe down to the ground, at the ends of a wall and where one shop's piece of it meets the next. Beside some of them a second hole, a little higher, for the day the first is stopped up, and what has run out of it on the wall
    if (low && flat) { const n1 = P.length, along = j => { const q = wallOf(P, (j + n1) % n1); return q.nx * w.nx + q.nz * w.nz > 0.8; }, bend = [along(i - 1), along(i + 1)], at = [0.17, w.L - 0.17, ...pcs.slice(1).map(q => q.s0)], n = Math.floor(w.L / 14); if (!pcs.length) for (let k = 1; k <= n; k++) at.push(w.L * k / (n + 1)); at.forEach((s, k) => {
      const go = r(), e = r(), f = r(); if (bend[k] || inOpening(b, i, s, 0.07) || !solid(w, s, 0.06) || go > (k > 1 ? 0.6 : k ? 0.2 : 0.55)) return; const c = e < 0.4 ? shade(at1(i, s), 0.86) : e < 0.7 ? al : zinc, o = up(i, s), y0 = top - 0.62, p = w.at(s, 0.055 + o); FINE.as('pmetal').box(p[0], (y0 + 0.28) / 2, p[1], 0.085, y0 - 0.28, 0.07, w.ry, c); plate(w, s, y0 + 0.09, 0.25, 0.23, 0.17, c, 'pmetal', o); plate(w, s, y0 + 0.215, 0.29, 0.03, 0.2, c, 'pmetal', o);
      for (let y = 1.1; y < y0; y += 2.1) plate(w, s, y, 0.13, 0.035, 0.085 + o, c); const g = w.at(s, 0.13 + o); FINE.box(g[0], 0.24, g[1], 0.085, 0.07, 0.17, w.ry, c, 0.45); stain(s, 0.62, 0.5, 0.6, 0);
      if (f < 0.55) { const q = s + (s < w.L / 2 ? 0.62 : -0.62), oq = jut(i, q); if (solid(w, q, 0) || top > gf + 0.9) { plate(w, q, top - 0.28, 0.32, 0.15, 0.03, c, 'pmetal', oq); plate(w, q, top - 0.28, 0.25, 0.09, 0.036, TRIMC[1], 'matte', oq); stain(q, top - 0.35, 0.62, Math.min(2.6, top - gf + 0.4), 0, oq); } }
    }); }
    if (flat && b.lv < 2 && top - gf > 1.3) for (let s = 1.6 + r() * 5; s < w.L - 1.2; s += 5 + r() * 9) { const k = r(), o = jut(i, s), y = lerp(gf + 0.75, top - 0.55, r());      // over the shop windows: a small hood over a pipe through the wall, a louver, a cable, a bracket somebody left
      if (k < 0.22) { plate(w, s, y, 0.26, 0.24, 0.13, zinc, 'pmetal', o); stain(s, y - 0.1, 0.34, 1.0, 1, o); } else if (k < 0.42) { plate(w, s, y, 0.66, 0.36, 0.03, shade(at1(i, s), 0.72), 'ribs', o); } else if (k < 0.60) { plate(w, s, y + 0.2, 0.12, 0.06, 0.1, TRIMC[1], 'pmetal', o); stain(s, y + 0.15, 0.2, 1.1, 2, o); } }
    if (street) {
      // a cable along the wall, from box to box
      if (r() < 0.45 && low && pcs.length < 9) { const y = Math.min(gf + 0.5, top - 0.5), q = pcs.length ? pcs[Math.floor(r() * pcs.length)] : { s0: 0.6, s1: Math.min(w.L - 0.6, 9) }, o = q.jut || 0, s0 = q.s0 + 0.28, s1 = q.s1 - 0.28; if (s1 - s0 > 1.5 && b.lv < 2) { const m = w.at((s0 + s1) / 2, 0.012 + o); FINE.as('rubber').box(m[0], y + 0.42, m[1], s1 - s0, 0.018, 0.018, w.ry, TRIMC[1]); plate(w, s0, y + 0.34, 0.2, 0.26, 0.1, zinc, 'pmetal', o); plate(w, s0, (y + 0.21 + top) / 2 + 0.13, 0.03, Math.max(0.1, top - y - 0.47), 0.03, zinc, 'pmetal', o); } }
      // a lamp on the wall beside some of the doors and between some of the shops: light up and down
      const shop = H.e === 's' || /store|brick|mixed/.test(b.style), n = Math.max(1, Math.round(w.L / (shop ? 7.4 : 9))); if (r() < (H.i ? 1 : 0.5)) { const sort = r(); for (let k = 0; k <= n; k++) { const s = clamp(w.L * k / n, 0.4, w.L - 0.4), y = Math.min(2.55, gf * 0.7), p = w.at(s, 0.13); if (!clear(i, w, s, 0.12)) continue;
        if (sort < 0.6) { FINE.as('pmetal').cyl(p[0], y - 0.16, p[1], 0.055, 0.32, al); plate(w, s, y, 0.09, 0.12, 0.08, al); GLOW.cyl(p[0], y + 0.161, p[1], 0.044, 0.004, col(0xffe2b4)); GLOW.cyl(p[0], y - 0.166, p[1], 0.044, 0.004, col(0xffe2b4)); }
        else { const at = (o, h) => { const q = w.at(s, o); return [q[0], h, q[1]]; }, g = w.at(s, 0.17); plate(w, s, y + 0.1, 0.11, 0.16, 0.02, al); FINE.pipe([at(0.02, y + 0.14), at(0.12, y + 0.17), at(0.17, y + 0.10)], 0.012, al, 5); FINE.turn(g[0], y - 0.03, g[1], [[0.10, 0], [0.085, 0.03], [0.03, 0.11], [0.02, 0.13]], al, 10); GLOW.sph(g[0], y - 0.01, g[1], 0.036, col(0xffe2b4)); }
        const e = w.at(s, 0), q = pieceAt(b, i, s); WASH.put(e[0], sort < 0.6 ? y : y - 0.55, e[1], hd, 1.5, sort < 0.6 ? 3.0 : 1.7, lit(q ? q.c : tint, sort < 0.6 ? 2.6 : 1.8), sort < 0.6 ? 0 : 2); LMAP.glow(...w.at(s, 0.9), 1.7, 1.7, 0, [1.0, 0.78, 0.5], 0.34); } }
      if (r() < 0.5) { const s = r() < 0.5 ? 0.42 : w.L - 0.42, y = Math.min(gf - 0.4, 3.4), p = w.at(s, 0.17); if (clear(i, w, s, 0.1)) { plate(w, s, y, 0.09, 0.09, 0.05, TRIMC[0]); FINE.as('pmetal').box(p[0], y - 0.02, p[1], 0.07, 0.07, 0.2, w.ry, TRIMC[0], 0.25); } }
      if (!hose && b.area > 700) for (const s of [0.95, w.L - 0.95, 0.4]) if (!hose && clear(i, w, s, 0.26)) { hose = true; const red = col(0x8f1a14), br = col(0x9a7a3e), hy = Math.atan2(w.nx, w.nz), on = (s, y, o, tilt = 0) => { const p = w.at(s, o); return new THREE.Matrix4().makeRotationFromEuler(new THREE.Euler(Math.PI / 2 + tilt, hy, 0, 'YXZ')).setPosition(p[0], y, p[1]); };      // where the fire brigade couples its hoses: two mouths of brass with red lids on short chains, and the bell above them
        FINE.as('steel', 0.4).add(lathe([[0.17, 0], [0.17, 0.008], [0.15, 0.014], [0, 0.014]], 22), on(s, 0.8, 0.002), br); for (const e of [-0.095, 0.095]) { FINE.as('steel', 0.35).add(lathe([[0.045, 0], [0.045, 0.07], [0.052, 0.075], [0.052, 0.1], [0, 0.1]], 14), on(s + e, 0.8, 0.01, 0.25), br); FINE.as('gloss', 0.35).add(lathe([[0.056, 0], [0.058, 0.02], [0.05, 0.03], [0, 0.032]], 14), on(s + e, 0.775, 0.108, 0.25), red); }
        FINE.as('gloss', 0.3).add(lathe([[0.115, 0], [0.12, 0.02], [0.1, 0.05], [0.03, 0.062], [0, 0.064]], 20), on(s, 2.35, 0.03), red); FINE.as('pmetal').box(...(p => [p[0], 2.35, p[1]])(w.at(s, 0.015)), 0.09, 0.09, 0.03, w.ry, TRIMC[1]); }
    } else if (w.L > 6) {      // round the back: meters, a cabinet, a door light, pipes
      if (r() < 0.45) { const s = 1 + r() * (w.L - 2), n = 1 + Math.floor(r() * 4); if (clear(i, w, s + n * 0.17, n * 0.17 + 0.1)) { for (let k = 0; k < n; k++) { const e = s + k * 0.34; plate(w, e, 1.45, 0.24, 0.42, 0.13, col(0x9a9ea0)); const g = w.at(e, 0.15); FINE.as('gloss').cyl(g[0], 1.44, g[1], 0.07, 0.11, col(0xb7bcbd)); } plate(w, s + n * 0.17 - 0.17, 2.4, 0.05, 1.5, 0.05, col(0x9a9ea0)); plate(w, s + n * 0.17 - 0.17, 0.72, 0.05, 1.2, 0.05, col(0x9a9ea0)); } }
      if (r() < 0.5) { const s = 1 + r() * (w.L - 2), y = Math.min(gf, b.h) * 0.74; if (clear(i, w, s, 0.25)) { plate(w, s, y, 0.44, 0.4, 0.12, col(0xb3b6b6), 'ribs'); stain(s, y - 0.2, 0.5, 1.1, 1); } }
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
    if (r() < 0.6) { const s = r() < 0.5 ? -1 : 1, L = 1.6 + r() * 2.4, q = off(x, z, s * (w / 2 + L / 2), 0); const e = off(x, z, s * (w / 2 + L - 0.2), 0); if (free(e[0], e[1], 0.9)) { TRIM.as('steel').box(q[0], y + 0.55, q[1], L, 0.42, 0.55, ry, lt); TRIM.box(e[0], y + 0.2, e[1], 0.42, 0.4, 0.55, ry, lt); } }      // a duct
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
  const [cx, cz, lng, sht, ang] = b.rect, u = fwd(ang), v = rightOf(ang), oh = 0.55, ha = lng / 2 + oh, hw = sht / 2 + oh, ey = b.h, rise = b.hip ? Math.min(sht * 0.3, 4.2) : sht * 0.3, sl = rise / (sht / 2), ye = ey - sl * oh, ry = ey + rise, th = 0.17, wt = hashStr(b.id + 'w') < 0.75 ? col(0xefece4) : TRIMC[1], rad = ang * D2R;
  const pt = (su, sv, y) => [cx + u[0] * ha * su + v[0] * hw * sv, y, cz + u[1] * ha * su + v[1] * hw * sv];
  if (b.hip) {      // all four sides slope in, and what is left of the ridge is as long as the house is longer than it is wide
    const k = Math.max(0.001, 1 - hw / ha), fascia = shade(wt, 0.95); for (const sv of [1, -1]) gq.quadUp(pt(-1, sv, ye + th), pt(1, sv, ye + th), pt(k, 0, ry + th), pt(-k, 0, ry + th), [0, 0, lng / 3, Math.hypot(hw, ry - ye) / 3]); for (const su of [1, -1]) gq.quadUp(pt(su, -1, ye + th), pt(su, 1, ye + th), pt(su * k, 0.001, ry + th), pt(su * k, -0.001, ry + th), [0, 0, sht / 3, Math.hypot(hw, ry - ye) / 3]);
    TRIM.as('paint').quad(pt(-1, -1, ye), pt(1, -1, ye), pt(1, 1, ye), pt(-1, 1, ye), shade(wt, 0.85)); for (const sv of [1, -1]) { const g = pt(0, sv, ye + th / 2), e = pt(sv, 0, ye + th / 2); TRIM.as('pmetal').box(g[0], g[1], g[2], 0.12, th + 0.06, ha * 2 + 0.12, rad, fascia); TRIM.box(e[0], e[1], e[2], hw * 2 + 0.12, th + 0.06, 0.12, rad, fascia); }
    for (const su of [1, -1]) for (const sv of [1, -1]) { const p = pt(su * (1 - 0.8 / ha), sv * (1 - 0.8 / hw), 0); if (!inPoly(p[0], p[2], b.P) && !onRoad(p[0], p[2])) { TRIM.as('w_brick').box(p[0], ye / 2, p[2], 0.5, ye, 0.5, rad, tint); } }
    return;
  }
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
