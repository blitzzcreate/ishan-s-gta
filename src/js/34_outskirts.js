// =====================================================================================
// The land around the town. Nobody gets there, but it is seen: at the end of a street, over the roofs, from the air. The map's own ground stops a
// few blocks out. From there streets of houses go on for a while on the lots that the ground's shader draws (30_ground.js: FAR_GLSL), and behind them
// wooded hills rise to the horizon. Everything here stands well outside the ground a car can reach, so none of it is in anybody's way.
// =====================================================================================
const OUTER = (() => {
  const E = [1e9, 1e9, -1e9, -1e9]; for (const p of D.surf.grass) for (let i = 0; i < p[0].length; i += 2) { E[0] = Math.min(E[0], p[0][i]); E[1] = Math.min(E[1], p[0][i + 1]); E[2] = Math.max(E[2], p[0][i]); E[3] = Math.max(E[3], p[0][i + 1]); }      // as far as the map goes
  const HOMES = 300, B = D.bbox, nz = (x, z, s, o, c = 0) => TX.at(-x * s + o, z * s + o, c), outE = (x, z) => Math.hypot(Math.max(E[0] - x, x - E[2], 0), Math.max(E[1] - z, z - E[3], 0)), outB = (x, z) => Math.max(B[0] - x, x - B[2], B[1] - z, z - B[3]);      // (nz: the noise the shader reads, in the shader's own coordinates: scene x = -east)
  homesU.value.set(-(E[0] + E[2]) / 2, (E[1] + E[3]) / 2, (E[2] - E[0]) / 2 + HOMES, (E[3] - E[1]) / 2 + HOMES);
  // ----------------------------------------------------------------------------- land and water, 20 m to a dot, softened: hills keep back from the shore
  const LS = 20, LN = 280, land = new Float32Array(LN * LN), sm = (a, b, x) => { const t = clamp((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); };
  {
    const c = mkCanvas(LN, LN), g = c.getContext('2d'); g.fillStyle = '#fff'; g.fillRect(0, 0, LN, LN); g.globalCompositeOperation = 'destination-out'; for (const rings of D.lake || []) { g.beginPath(); for (const r of rings) { for (let i = 0; i < r.length; i += 2) { const X = r[i] / LS + LN / 2, Y = r[i + 1] / LS + LN / 2; i ? g.lineTo(X, Y) : g.moveTo(X, Y); } g.closePath(); } g.fill('evenodd'); }
    const a = g.getImageData(0, 0, LN, LN).data; for (let i = 0; i < LN * LN; i++) land[i] = a[i * 4 + 3] / 255; const t = new Float32Array(LN);
    for (let pass = 0; pass < 2; pass++) for (const [s, u] of [[1, LN], [LN, 1]]) for (let k = 0; k < LN; k++) { for (let i = 0; i < LN; i++) { let v = 0; for (let e = -4; e <= 4; e++) v += land[k * u + clamp(i + e, 0, LN - 1) * s]; t[i] = v / 9; } for (let i = 0; i < LN; i++) land[k * u + i * s] = t[i]; }
  }
  const landAt = (x, z) => { const u = clamp(x / LS + LN / 2 - 0.5, 0, LN - 1.001), v = clamp(z / LS + LN / 2 - 0.5, 0, LN - 1.001), i = Math.floor(u), k = Math.floor(v), a = u - i, b = v - k, o = k * LN + i; return (land[o] * (1 - a) + land[o + 1] * a) * (1 - b) + (land[o + LN] * (1 - a) + land[o + LN + 1] * a) * b; };
  // ----------------------------------------------------------------------------- the hills
  const GS = 52, GN = 101, hs = new Float32Array(GN * GN), hill = (x, z) => sm(30, 1000, outE(x, z)) * sm(0.62, 1, landAt(x, z)) * sm(2600, 2150, Math.max(Math.abs(x), Math.abs(z))) * Math.max(0, nz(x, z, 0.00029, 0.31) * 0.78 + nz(x, z, 0.0011, 0.77) * 0.22 - 0.27) * 215;
  for (let k = 0; k < GN; k++) for (let i = 0; i < GN; i++) hs[k * GN + i] = hill((i - 50) * GS, (k - 50) * GS);
  const high = (x, z) => { const u = clamp(x / GS + 50, 0, GN - 1.001), v = clamp(z / GS + 50, 0, GN - 1.001), i = Math.floor(u), k = Math.floor(v), a = u - i, b = v - k, o = k * GN + i; return Math.max(0, (a + b < 1 ? hs[o] + (hs[o + 1] - hs[o]) * a + (hs[o + GN] - hs[o]) * b : hs[o + GN + 1] + (hs[o + GN] - hs[o + GN + 1]) * (1 - a) + (hs[o + 1] - hs[o + GN + 1]) * (1 - b)) - 0.6); };      // (as the two triangles of its square have it)
  {
    const p = [], n = [], u = [], ix = []; for (let k = 0; k < GN; k++) for (let i = 0; i < GN; i++) { const x = (i - 50) * GS, z = (k - 50) * GS, h = (a, b) => hs[clamp(k + b, 0, GN - 1) * GN + clamp(i + a, 0, GN - 1)], gx = (h(1, 0) - h(-1, 0)) / (2 * GS), gz = (h(0, 1) - h(0, -1)) / (2 * GS), l = Math.hypot(gx, 1, gz); p.push(x, CURB + h(0, 0) - 0.6, z); n.push(-gx / l, 1 / l, -gz / l); u.push(x / 2.6, z / 2.6); }
    for (let k = 0; k + 1 < GN; k++) for (let i = 0; i + 1 < GN; i++) { const o = k * GN + i; if (Math.max(hs[o], hs[o + 1], hs[o + GN], hs[o + GN + 1]) > 0.5) ix.push(o, o + GN, o + 1, o + 1, o + GN, o + GN + 1); }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(n, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(u, 2)); g.setIndex(ix); const m = new THREE.Mesh(g, MT.hill); m.receiveShadow = false; world.add(m);
    // and flat ground, or water, from where the map's plain ends to the foot of what is painted on the horizon (20_environment.js: backdrop)
    const far = new QB(), sea = new QB(), at = (a, r) => { const s = Math.sin(a), c = Math.cos(a), k = r || 2598 / Math.max(Math.abs(s), Math.abs(c)); return [s * k, c * k]; };
    for (let i = 0; i < 128; i++) { const a = i / 128 * 6.2831853, b = (i + 1) / 128 * 6.2831853, A = at(a), Bb = at(b), Q = [A, Bb, at(b, 5400), at(a, 5400)], wet = landAt(...at((a + b) / 2).map(v => v * 0.97)) < 0.5, y = wet ? WATER_Y : CURB; (wet ? sea : far).quadUp(...Q.map(q => [q[0], y, q[1]]), [0, 0, 1, 1]); }
    for (const [q, s] of [[far, 1 / 2.6], [sea, 1 / 26]]) for (let i = 0, k = 0; i < q.p.length; i += 3, k += 2) { q.u[k] = q.p[i] * s; q.u[k + 1] = q.p[i + 2] * s; } far.mesh(MT.far); sea.mesh(waterMat);
  }
  // ----------------------------------------------------------------------------- houses: a gabled block of one or two floors, a garage built onto its front
  const SQO = new Squares(160), walls = new FACADE.Walls(430), N = FACADE.names, OUT = new PB('paint'), ROOF = new PB('matte'), RC = [0x3f4044, 0x55453a, 0x3c453f, 0x5a5b5e, 0x4a3b34].map(h => col(h)), drive = new QB(), trees = [], white = col(0xefece4), WIN = [N.sd_w0, N.sd_w1, N.sd_w2, N.sd_w3, N.hs_win, N.sidingBlank]; let homes = 0;
  function block(at, s0, s1, t0, t1, y, lv, tint, r, door, skip) {      // from s0 to s1 across its front, from t0 to t1 back to front; door: which bay of the front has it; skip: the part of the front that is built over
    const C4 = [[s1, t1], [s0, t1], [s0, t0], [s1, t0]]; for (let i = 0; i < 4; i++) { const p = C4[i], q = C4[(i + 1) % 4], L = Math.hypot(q[0] - p[0], q[1] - p[1]), nb = Math.max(1, Math.round(L / 3.2)); for (let j = 0; j < nb; j++) { const A = [lerp(p[0], q[0], j / nb), lerp(p[1], q[1], j / nb)], Bq = [lerp(p[0], q[0], (j + 1) / nb), lerp(p[1], q[1], (j + 1) / nb)], ms = (A[0] + Bq[0]) / 2; for (let f = 0; f < lv; f++) { const over = !i && !f && skip && ms > skip[0] && ms < skip[1], k = r(); walls.quad(at(...A), at(...Bq), y + 2.85 * f, y + 2.85 * (f + 1), over ? N.sidingBlank : !i && !f && j === door ? N.hs_door : WIN[Math.floor(k * (i % 2 ? 9 : 6)) % 6 | 0], tint); } } }
    const m = at((s0 + s1) / 2, (t0 + t1) / 2); return m;
  }
  function gable(at, s0, s1, t0, t1, y, rise, tint, qb, along, rad) {      // along: the ridge runs across the front, or front to back
    const o = 0.45, a0 = along ? s0 : t0, a1 = along ? s1 : t1, b0 = along ? t0 : s0, b1 = along ? t1 : s1, mid = (b0 + b1) / 2, half = (b1 - b0) / 2, sl = rise / half, P3 = (a, b, h) => { const p = along ? at(a, b) : at(b, a); return [p[0], h, p[1]]; }, ye = y - sl * o + 0.14, yr = y + rise + 0.14;
    for (const sd of [-1, 1]) { const e = mid + sd * (half + o); { const A = P3(a0 - o, e, ye), Bq = P3(a1 + o, e, ye), Cq = P3(a1 + o, mid, yr), Dq = P3(a0 - o, mid, yr), up = (Bq[2] - A[2]) * (Cq[0] - A[0]) - (Bq[0] - A[0]) * (Cq[2] - A[2]) > 0; if (up) ROOF.quad(A, Bq, Cq, Dq, qb); else ROOF.quad(A, Dq, Cq, Bq, qb); } const g = P3((a0 + a1) / 2, e, ye - 0.09), L = a1 - a0 + 2 * o; OUT.as('paint'); if (along) OUT.box(g[0], g[1], g[2], L, 0.17, 0.09, rad, white); else OUT.box(g[0], g[1], g[2], 0.09, 0.17, L, rad, white); }
    for (const [a, sw] of along ? [[a0, 1], [a1, 0]] : [[a1, 0], [a0, 1]]) { let p = along ? at(a, sw ? t1 : t0) : at(sw ? s0 : s1, a), q = along ? at(a, sw ? t0 : t1) : at(sw ? s1 : s0, a); walls.gable(p, q, y, y + rise, N.sidingBlank, tint); }
  }
  function villa(x, z, hd, r) {
    const y = CURB + high(x, z), f = fwd(hd), q = rightOf(hd), rad = hd * D2R, sd = r() < 0.5 ? 1 : -1, at = (s, t) => [x + q[0] * s * sd + f[0] * t, z + q[1] * s * sd + f[1] * t], lv = r() < 0.62 ? 2 : 1, W = 4.9 + r() * 1.3, T = 3.9 + r() * 0.8, tint = col(PAL.house[Math.floor(r() * PAL.house.length)]), qb = RC[Math.floor(r() * 5)], top = y + 2.85 * lv, w0 = W - 5.9, flip = sd < 0; homes++;
    const face = flip ? (s, t) => at(-s, t) : at, S = (a, b) => flip ? [-b, -a] : [a, b], [bs0, bs1] = S(-W, W), [gs0, gs1] = S(w0, W);      // (the walls have to be gone round the same way whichever side the garage is on)
    block(face, bs0, bs1, -T, T, y, lv, tint, r, flip ? 0 : Math.max(1, Math.round(2 * W / 3.2)) - 1, [gs0, gs1]); gable(face, bs0, bs1, -T, T, top, T * (0.62 + 0.2 * r()), tint, qb, true, rad);
    block(face, gs0, gs1, T, T + 3.4, y, 1, tint, r, -1, [gs0, gs1]); gable(face, gs0, gs1, T, T + 3.4, y + 2.85, 1.9, tint, qb, false, rad);
    const g = at(W - 2.95, T + 3.42); OUT.as('ribs').box(g[0], y + 1.1, g[1], 4.7, 2.2, 0.08, rad, white); OUT.as('conc').box(...(c => [c[0], y - 0.6, c[1]])(at(0, 0)), W * 2 + 0.12, 1.5, T * 2 + 0.12, rad, col(0x9b988f)); if (r() < 0.55) { const c = at(-W * 0.45, -T * 0.3); OUT.as('brick').box(c[0], top + 1.7, c[1], 0.7, 3.4, 0.9, rad, col(0x8a5a48)); }
    if (y < CURB + 0.05) { const a = at(W - 5.3, T + 3.4), b = at(W - 0.6, T + 3.4), c = at(W - 0.6, T + 9.6), d = at(W - 5.3, T + 9.6); drive.quadUp(...[a, b, c, d].map(p => [p[0], CURB + 0.02, p[1]]), [0, 0, 1.5, 2]); }
    for (let i = 0; i < 3; i++) if (r() < 0.62) { const p = at((r() - 0.5) * 2 * W, i ? -T - 3.5 - r() * 5 : T + 4.6 + r() * 2.5), c = r() < (i ? 0.55 : 0.1), h = c ? 11 + r() * 13 : 5.5 + r() * 6; if (free(p[0], p[1], 1)) tree(p[0], p[1], c ? 1 : i ? 0 : 2, h, r); }
    for (let i = 0; i < 2; i++) { const p = at(-W * (0.2 + 0.6 * r()), T + 0.9), k = FLORA.by[r() < 0.6 ? 'shrub' : 'bloom'], s = 0.6 + 0.3 * r(); trees.push({ x: p[0], z: p[1], k, c: col(FLORA.GREEN[3][Math.floor(r() * 3)]), m: mtx(p[0], y, p[1], r() * 6.28, s, s * 1.1, s) }); }
  }
  function tree(x, z, kind, H, r) { const k = FLORA.pick(kind, x, z), g = FLORA.GREEN[kind], w = H * (0.88 + 0.26 * r()); trees.push({ x, z, k, c: k.name === 'cherry' ? FLORA.tintOf(k, col(g[0])) : col(g[Math.floor(r() * g.length)]).clone().multiplyScalar(0.72 + 0.22 * r()), m: mtx(x, CURB + high(x, z) - 0.15, z, r() * 6.283, w, H, w) }); }
  // what the map itself has out here, 1 m to a dot: where something may stand
  const MW = Math.ceil(E[2] - E[0]), MH = Math.ceil(E[3] - E[1]), open = (() => {
    const c = mkCanvas(MW, MH), g = c.getContext('2d'), fill = list => { for (const rings of list || []) { g.beginPath(); for (const r of rings) { for (let i = 0; i < r.length; i += 2) { const X = r[i] - E[0], Y = r[i + 1] - E[1]; i ? g.lineTo(X, Y) : g.moveTo(X, Y); } g.closePath(); } g.fill('evenodd'); } };
    g.fillStyle = '#fff'; fill(D.surf.grass); fill(D.surf.park); g.globalCompositeOperation = 'destination-out'; for (const k in D.road) fill(D.road[k]); for (const b of BLD) fill([[b.pts]]); for (const k of ['walk', 'pave', 'paverwalk', 'curb']) fill(D.surf[k]);
    const a = g.getImageData(0, 0, MW, MH).data, m = new Uint8Array(MW * MH); for (let i = 0; i < m.length; i++) m[i] = a[i * 4 + 3] > 200 ? 1 : 0; for (const t of D.trees) { const X = Math.floor(t[0] - E[0]), Y = Math.floor(t[1] - E[1]); for (let k = -2; k < 3; k++) for (let i = -2; i < 3; i++) if (X + i >= 0 && Y + k >= 0 && X + i < MW && Y + k < MH) m[(Y + k) * MW + X + i] = 0; } return m;
  })();
  const free = (x, z, q) => { if (outB(x, z) < 74) return false; for (let k = -q; k <= q; k += q) for (let i = -q; i <= q; i += q) { const X = Math.floor(x + i - E[0]), Y = Math.floor(z + k - E[1]); if (X < 0 || Y < 0 || X >= MW || Y >= MH) { if (landAt(x + i, z + k) < 0.7) return false; } else if (!open[Y * MW + X]) return false; } return true; };
  const claim = (x, z, q) => { for (let k = -q; k <= q; k++) for (let i = -q; i <= q; i++) { const X = Math.floor(x + i - E[0]), Y = Math.floor(z + k - E[1]); if (X >= 0 && Y >= 0 && X < MW && Y < MH) open[Y * MW + X] = 0; } };
  {      // along the map's own streets, past the edge of town
    const r = mulberry(5521); for (const e of D.graph.edges) { const P = pairs(e.pts), cum = cumLen(P), L = cum[cum.length - 1]; for (let s = 12 + r() * 8; s < L - 8; s += 19 + r() * 6) { const p = pointAt(P, cum, s), n = rightOf(p[2]); for (const sd of [-1, 1]) { const o = (sd > 0 ? e.right : e.left) + 14.5 + r() * 2, x = p[0] + n[0] * sd * o, z = p[1] + n[1] * sd * o; if (r() > 0.86 || outB(x, z) < 86 || outE(x, z) > 0 || !free(x, z, 7)) continue; villa(x, z, p[2] + (sd > 0 ? -90 : 90), r); claim(x, z, 10); } } }
  }
  const wood = (x, z) => nz(x, z, 0.00046, 0.21) * 0.7 + nz(x, z, 0.0031, 0.6) * 0.3;
  // the shader draws blocks of 96 by 64 m, bent a little
  const bend = (qx, qz) => { let x = qx, z = qz; for (let i = 0; i < 6; i++) { const a = TX.at(x * 0.00046 + 0.21, z * 0.00046 + 0.21, 1), b = TX.at(x * 0.00046 + 0.21, z * 0.00046 + 0.21, 2); x = qx - (a - 0.5) * 70; z = qz - (b - 0.5) * 70; } return [-x, z]; };      // (scene coordinates in, the town's out)
  {      // on its lots
    for (let k = Math.floor((E[1] - HOMES) / 64) - 1; k * 64 < E[3] + HOMES + 64; k++) for (let i = Math.floor((-E[2] - HOMES) / 96) - 1; i * 96 < -E[0] + HOMES + 96; i++) for (let j = 0; j < 12; j++) {
      const row = j > 5 ? 1 : 0, qx = i * 96 + 7 + (j % 6 + 0.5) * 14.83, qz = k * 64 + 7 + (row + 0.5) * 28.5 + (row ? 3 : -3), [x, z] = bend(qx, qz), d = outE(x, z); if (d < 9 || d > HOMES || wood(x, z) > 0.515 || landAt(x, z) < 0.93 || high(x, z) > 26) continue; const r = mulberry(Math.floor(hashStr(i + ',' + k + ',' + j) * 1e9)); if (r() < 0.07) continue;
      const [x1, z1] = bend(qx, qz + (row ? 6 : -6)); villa(x, z, Math.atan2(x1 - x, z1 - z) / D2R, r);
    }
  }
  {      // woods: close by every tree there is, farther off the taller ones
    const r = mulberry(8123); for (const [step, d0, d1, H0, H1] of [[10, 6, 170, 13, 17], [17, 170, 480, 17, 15], [31, 480, 1700, 23, 15]]) for (let z = Math.max(-2500, E[1] - d1); z < Math.min(2500, E[3] + d1); z += step) for (let x = Math.max(-2500, E[0] - d1); x < Math.min(2500, E[2] + d1); x += step) {
      if (x > E[0] + 20 && x < E[2] - 20 && z > E[1] + 20 && z < E[3] - 20) { x = E[2] - 20; continue; } const X = x + (r() - 0.5) * step * 0.9, Z = z + (r() - 0.5) * step * 0.9, d = outE(X, Z), a = r(), h = r(), t = r(); if (d < d0 || d >= d1 || (wood(X, Z) < 0.505 + 0.03 * a && (d < HOMES + 20 || t > 0.2)) || landAt(X, Z) < 0.72) continue; tree(X, Z, a < 0.72 ? 1 : 0, (H0 + h * H1) * (a < 0.72 ? 1 : 0.72), r);
    }
  }
  {      // after dark each street lamp out there is a point of light, and here and there a window
    const p = [], c = [], r = mulberry(4417), put = (q, y, hue, k) => { const [x, z] = bend(q[0], q[1]); if (outE(x, z) < 8 || wood(x, z) > 0.52 || landAt(x, z) < 0.9) return; p.push(x, CURB + high(x, z) + y, z); k *= 0.7 + 0.6 * r(); c.push(hue[0] * k, hue[1] * k, hue[2] * k); };
    for (let k = -40; k < 40; k++) for (let i = -27; i < 27; i++) { const X = i * 96, Z = k * 64; for (const [a, b] of [[16, 2], [48, 2], [80, 2], [2, 16], [2, 48]]) put([X + a, Z + b], 6.4, r() < 0.7 ? [1, 0.66, 0.36] : [0.86, 0.92, 1], 1); if (Math.abs(X) < 1700 && Math.abs(Z) < 1700) for (let j = 0; j < 4; j++) put([X + 9 + r() * 84, Z + 12 + r() * 48], 1.8 + 2.6 * Math.round(r()), [1, 0.72, 0.42], 0.34); }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3)); g.setAttribute('aC', new THREE.Float32BufferAttribute(c, 3)); const U = { uPx: { value: 500 }, uLampK: GU.uLampK, uHaze: GU.uHaze, uTime: GU.uTime, uGlow: GU.uGlow }, view = new THREE.Vector4();
    const m = new THREE.Points(g, new THREE.ShaderMaterial({ ...ADDED1, uniforms: U, toneMapped: false,
      vertexShader: 'attribute vec3 aC; varying vec3 vC; uniform vec4 uLampK, uHaze; uniform float uPx, uTime, uGlow; void main() { vec4 q = modelViewMatrix * vec4( position, 1.0 ); float d = length( q.xyz ), s = uPx * projectionMatrix[1][1] * 1.5 / d; gl_Position = projectionMatrix * q; gl_PointSize = clamp( s, 2.2, 14.0 ); vC = aC * uLampK.x * uGlow * min( 1.5, 0.12 + 420.0 / d ) * exp( - d * uHaze.x * 0.7 ) * ( 0.85 + 0.15 * sin( uTime * ( 4.0 + 5.0 * fract( position.x ) ) + position.z ) ); }',
      fragmentShader: 'varying vec3 vC; void main() { vec2 q = gl_PointCoord - 0.5; gl_FragColor = vec4( vC * max( exp( - dot( q, q ) * 15.0 ) - 0.024, 0.0 ), 0.0 ); }' }));
    m.onBeforeRender = R => { U.uPx.value = R.getCurrentViewport(view).w / 2; }; m.frustumCulled = false; m.visible = false; m.renderOrder = 3; NIGHT.hooks.push(t => { m.visible = t.night > 0; }); world.add(m);
  }
  walls.mesh(world); { const m = solidMat(); OUT.mesh(m, { sq: SQO, cell: 320, far: 330 }); ROOF.mesh(m, { sq: SQO, cell: 430 }); }
  drive.mesh(surfMat('concrete', { color: 0xc6c2b8, far: 0.6, wet: 0.4, side: DS, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -4 })); FLORA.plant(trees, SQO, world, true);
  return { update: cam => SQO.update(cam, 110, 100), homes, trees: trees.length, high };
})();
