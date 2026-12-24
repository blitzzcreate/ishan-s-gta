// =====================================================================================
// What is made straight from the real body (49_human.js): the skin that shows, and the clothes that are cut from it. Two more things a Kit (49_avatar.js) can do:
//   K.flesh(parts, o)       skin into the figure. parts: names of HUMAN.PARTS, or 'arm', 'hand', 'leg', 'foot' for both sides; o: { from, to: only between these heights; see(x, y, z) -> whether it shows }
//                           A face is left out when all of it is hidden, so skin goes on a little way under a sleeve or a hem. The trunk is a tailor's dummy: of it only the neckline and the waist can show
//   K.wrap(o)               a close-fitting piece of clothing cut out of the body's own faces, so that shoulders, seat and crotch are in one piece and bend with the body. It is handed back, not put into the figure:
//                             { at: [{ p, n, part, m, w, a, y, s, t }], T: [i, j, k, ...], E: [[i, j, ...], ...] }: its points (at rest; which way they face; which part and side; [limb, three weights]; how far round
//                             the limb, a quarter turn is straight ahead; how high; s, t: the same in meters, s from the middle of the front both ways), its triangles, and its rims as closed lines. K.put(at, T, ...) puts it
//                           o: { parts: as for flesh, and 'neck', 'trunk'; or skin: 'tights' | 'skirt' for the looser shapes; m: 1 | -1 one side only; from, to: heights, or (x, z, part, m) -> height; cut(x, y, z, part, m): cloth
//                             is where this is above 0 (all three cut straight through the faces, to a clean edge); off: how far out, meters or (x, y, z, part, m) -> meters; smooth (0 to 1): how much of the hollows of the
//                             body the cloth bridges; least: it is never closer to the skin than this; fine: every face made four, rounded; both: hips and legs hang on both legs at once (trousers in one piece) }
//   K.hem(m, o)             gives such a piece a thickness at its rims: turned round and up inside. o: { thick, up, loops: which of m.E }
//   K.S.P (K.pos), FLESH.facing(K.S), FLESH.bones(i, y, o)     every point of the body, which way it faces, and how it hangs on the joints (aJ of the shader), by the number of the point
// Skin and clothes have to bend in the same way or one comes through the other: that is why hips, knees and elbows go by the height at rest here, as in WEIGHTS of 49_avatar.js, and only shoulders,
// neck, wrists and ankles by the body's own weights.
// =====================================================================================
const FLESH = (() => {
  const SM = smooth01, H = HUMAN, ID = {}, ID0 = {}; H.PARTS.forEach((p, i) => { ID[p] = ID0[p] = i; }); for (const p of ['arm', 'hand', 'leg', 'foot']) ID[p] = [ID[p + 'R'], ID[p + 'L']];
  const FROM = [], TO = []; H.part.forEach((p, f) => { if (FROM[p] === undefined) FROM[p] = f; TO[p] = f + 1; });      // where the faces of each part lie in the list (they are sorted by part)
  function normals(P, D = H) {
    const N = new Float32Array(P.length), Q = D.quads, rv = D.rv; for (let q = 0; q < Q.length; q += 4) { const a = rv[Q[q]] * 3, b = rv[Q[q + 1]] * 3, c = rv[Q[q + 2]] * 3, d = rv[Q[q + 3]] * 3, ux = P[c] - P[a], uy = P[c + 1] - P[a + 1], uz = P[c + 2] - P[a + 2], vx = P[d] - P[b], vy = P[d + 1] - P[b + 1], vz = P[d + 2] - P[b + 2], x = uz * vy - uy * vz, y = ux * vz - uz * vx, z = uy * vx - ux * vy; for (const i of [a, b, c, d]) { N[i] += x; N[i + 1] += y; N[i + 2] += z; } }
    for (let i = 0; i < N.length; i += 3) { const l = Math.hypot(N[i], N[i + 1], N[i + 2]) || 1; N[i] /= l; N[i + 1] /= l; N[i + 2] /= l; } return N;
  }
  // where a finer part ends, its edge faces as the whole body does there: neck and chest would meet in a crease
  const rimmed = (N, rim, F) => { for (let q = 0; q < rim.length; q += 3) { const i = rim[q] * 3, a = rim[q + 1] * 3, b = rim[q + 2] * 3, x = F[a] + F[b], y = F[a + 1] + F[b + 1], z = F[a + 2] + F[b + 2], l = Math.hypot(x, y, z) || 1; N[i] = x / l; N[i + 1] = y / l; N[i + 2] = z / l; } return N; };
  const facing = S => S.key === facing.key ? facing.N : (facing.key = S.key, facing.N = normals(S.P));
  // [limb, three weights] of a point of the body that is now at this height
  function bonesOf(D, i, y, o, nape) {
    const L = D.limb[i], w0 = D.w[i * 3], w1 = D.w[i * 3 + 1], w2 = D.w[i * 3 + 2]; if (L > 2) { o[0] = L; o[1] = w0; o[2] = y < 1.20 ? 1 - SM(1.075, 1.165, y) : nape && y > 1.30 ? -nape[i] : 0; o[3] = w2; return o; }
    if (L > 0 && y < 0.95) { o[0] = L; o[1] = 1 - SM(0.80, 0.95, y); o[2] = 1 - SM(0.42, 0.53, y); o[3] = w2; return o; } o[0] = 0; o[1] = SM(0.92, 1.10, y); o[2] = L ? 0 : nape && y > 1.30 ? nape[i] : w1; o[3] = 0; return o;
  }
  const NAPE = Float32Array.from(H.nape, (x, i) => H.limb[i] > 2 ? x / 255 : H.limb[i] ? 0 : H.w[i * 3 + 1]), bones = (i, y, o) => bonesOf(H, i, y, o, NAPE);      // (between neck and shoulder a point goes with both: BEND)
  // the head, which is seen from close by, comes from a finer mesh (HUMAN.fine). Each such set with the places of its faces, and what its points do by themselves: a finger that bends, or a shut eye and a smile (aA, aB of the shader)
  const FINE = [['head', 'neck', 'lids', 'lips']], SETS = new Map(); function setOf(name, fine) {
    const names = fine && FINE.find(l => l.includes(name)), key = names ? names.join() : ''; let s = SETS.get(key); if (s) return s; const D = names ? HUMAN.fine(names) : H, from = [], to = [], a = new Float32Array(D.n * 3), b = new Float32Array(D.n * 3); D.part.forEach((p, f) => { if (from[p] === undefined) from[p] = f; to[p] = f + 1; });
    for (const [m, o] of [[D.moves.mouthOpen, a], [D.moves.blink, a], [D.moves.smile, b]]) if (m) m.i.forEach((i, j) => { for (let k = 0; k < 3; k++) o[i * 3 + k] = m.d[j * 3 + k]; }); if (D === H) for (let i = 0; i < H.n; i++) if (H.fing[i]) { a[i * 3] = H.fing[i]; a[i * 3 + 1] = H.fingW[i * 3]; a[i * 3 + 2] = H.fingW[i * 3 + 1]; b[i * 3] = H.fingW[i * 3 + 2]; b[i * 3 + 1] = b[i * 3 + 2] = 0; }
    let nape = NAPE, on = D; if (D !== H) {      // a point between others hangs on the joints as all of those do together, not only those of its own limb: neck, right arm, left arm
      const q = new Float32Array(H.n * 3); for (let i = 0; i < H.n; i++) { q[i * 3] = NAPE[i]; if (H.limb[i] > 2) q[i * 3 + H.limb[i] - 2] = H.w[i * 3]; } const r = D.points(q); nape = new Float32Array(D.n); on = { limb: Uint8Array.from(D.limb), w: Float32Array.from(D.w) }; for (let i = 0; i < D.n; i++) { nape[i] = r[i * 3]; const R = r[i * 3 + 1], L = r[i * 3 + 2], m = Math.max(R, L); if (m > 0.0015) { on.limb[i] = R > L ? 3 : 4; on.w[i * 3] = m; on.w[i * 3 + 1] = on.w[i * 3 + 2] = 0; } else if (on.limb[i] > 2) on.limb[i] = 0; } }
    const edge = new Map(); if (D !== H && D.rim) { const first = new Map(); D.rv.forEach((v, d) => { if (!first.has(v)) first.set(v, d); }); for (let q = 0; q < D.rim.length; q += 3) { const [i, c, d] = D.rim.subarray ? D.rim.subarray(q, q + 3) : D.rim.slice(q, q + 3); if (c !== d) edge.set(c < d ? c * 65536 + d : d * 65536 + c, first.get(i)); } }      // (the points in the middle of its open edges, by the two of the whole they lie between)
    s = { D, on, from, to, a, b, nape, edge, key: '', P: null, N: null }; SETS.set(key, s); return s;
  }
  const J = [0, 0, 0, 0], LAID = AVATAR.loose(new Map()), PICK = new Int32Array(65536);
  // parts: one call for all of it makes one piece: K.flesh([['head'], ['arm', { to: 1.2 }], ...])
  function flesh(parts, o) {
    const S = this._S, list = Array.isArray(parts) && Array.isArray(parts[0]) ? parts : [[parts, o]], used = []; if (this.note) this.note.all = true; let n = 0, h1 = 7, h2 = 11;
    for (const [names, q = {}] of list) { const lo = q.from === undefined ? -9 : q.from, hi = q.to === undefined ? 9 : q.to, see = q.see; for (const name of [].concat(names)) for (const id of [].concat(ID[name])) {
      const s = setOf(H.PARTS[id], !this.coarse), D = s.D; if (s.key !== S.key) { s.key = S.key; s.P = D === H ? S.P : D.points(S.P); s.N = null; } let u = used.indexOf(s); if (u < 0) u = used.push(s) - 1; const P = s.P, Q = D.quads, rv = D.rv;
      for (let f = s.from[id], e = f * 4; f < s.to[id]; f++, e += 4) { let on = false; for (let k = 0; k < 4 && !on; k++) { const b = rv[Q[e + k]] * 3, y = P[b + 1]; on = y >= lo && y <= hi && (!see || see(P[b], y, P[b + 2])); } if (on) { const v = u * 32768 + f; PICK[n++] = v; h1 = Math.imul(h1 ^ v, 16777619); h2 = Math.imul(h2 + v, 2654435761) ^ h2 >>> 13; } } } }
    if (!n) return; const key = [n, h1, h2, used.length, this.coarse ? 1 : 0].join(); let L = LAID.get(key); if (L) LAID.delete(key); else {      // which points it takes and which faces they make: the same as long as the same faces show
      const NEW = used.map(s => new Int32Array(s.D.rv.length).fill(-1)), id = [], of = [], mix = [], more = [], q = [0, 0, 0, 0]; let ix = new Uint32Array(n * 6); for (let i = 0; i < n; i++) { const u = PICK[i] >> 15, f = PICK[i] & 32767, s = used[u], D = s.D, P = D === H ? H.rest : s.P; for (let k = 0; k < 4; k++) { const d = D.quads[f * 4 + k]; let j = NEW[u][d]; if (j < 0) { j = NEW[u][d] = id.length; id.push(d); of.push(u); } q[k] = j; }
        if (D === H) {      // a face beside a finer part takes that part's points on the edge they share: otherwise a hair's breadth opens between the two when the body bends
          const ring = []; let first = -1; for (let k = 0; k < 4; k++) { const c = H.quads[f * 4 + k], d = H.quads[f * 4 + (k + 1) % 4], a = H.rv[c], b = H.rv[d], e = a < b ? a * 65536 + b : b * 65536 + a; ring.push(q[k]); used.forEach((s, w) => { const i = s.edge.get(e); if (i === undefined) return; if (first < 0) first = ring.length; mix.push(id.length, c, d); ring.push(id.length); id.push(i); of.push(w); }); }
          if (first >= 0) { const m = ring.length, g = k => ring[(first + k) % m]; for (let k = 1, at = i * 6; k < m - 1; k++) { const t = [g(0), g(k + 1), g(k)]; if (k < 3) { ix.set(t, at); at += 3; } else more.push(...t); } continue; } }
        const at = k => D.rv[D.quads[f * 4 + k]] * 3, far = (a, b) => (P[a] - P[b]) ** 2 + (P[a + 1] - P[b + 1]) ** 2 + (P[a + 2] - P[b + 2]) ** 2; ix.set(far(at(0), at(2)) <= far(at(1), at(3)) ? [q[0], q[2], q[1], q[0], q[3], q[2]] : [q[0], q[3], q[1], q[1], q[3], q[2]], i * 6); }      // (split along the shorter way across)
      if (more.length) { const a = new Uint32Array(ix.length + more.length); a.set(ix); a.set(more, ix.length); ix = a; }
      const m = id.length; L = { mix, id: Uint16Array.from(id), of: Uint8Array.from(of), ix, a: new Float32Array(m * 3), b: new Float32Array(m * 3), pic: new Float32Array(m), sets: used.map(s => s.D), set: of.map(u => used[u].D) }; for (let i = 0; i < m; i++) { const s = used[of[i]], v = s.D.rv[id[i]] * 3; for (let k = 0; k < 3; k++) { L.a[i * 3 + k] = s.a[v + k]; L.b[i * 3 + k] = s.b[v + k]; } L.pic[i] = s.D.pic[id[i]]; } for (let q = 0; q < mix.length; q += 3) L.pic[mix[q]] = H.pic[mix[q + 1]];
    } LAID.set(key, L); if (LAID.size > 12) LAID.delete(LAID.keys().next().value);
    const m = L.id.length, p = new Float32Array(m * 3), N = new Float32Array(m * 3), j = new Float32Array(m * 4), uv = new Float32Array(m * 2); for (const s of used) if (!s.N) s.N = s.D === H ? facing(S) : rimmed(normals(s.P, s.D), s.D.rim, facing(S));
    for (let i = 0; i < m; i++) { const s = used[L.of[i]], D = s.D, d = L.id[i], v = D.rv[d], b = v * 3, e = i * 3, P = s.P, F = s.N; p[e] = P[b]; p[e + 1] = P[b + 1]; p[e + 2] = P[b + 2]; N[e] = F[b]; N[e + 1] = F[b + 1]; N[e + 2] = F[b + 2]; uv[i * 2] = D.uv[d * 2]; uv[i * 2 + 1] = D.uv[d * 2 + 1]; bonesOf(s.on, v, P[b + 1], J, s.nape); j.set(J, i * 4); }
    for (let q = 0; q < L.mix.length; q += 3) for (let k = 0; k < 2; k++) uv[L.mix[q] * 2 + k] = (H.uv[L.mix[q + 1] * 2 + k] + H.uv[L.mix[q + 2] * 2 + k]) / 2;
    this.buf.skin.kept.push({ p, n: N, j, uv, pic: L.pic, a: L.a, b: L.b, id: L.id, set: L.set, ix: L.ix });
  }

  // ----------------------------------------------------------------------------- clothes
  // the faces of a region with its points numbered anew, once for each choice of parts; fine: with a point on every edge and in every face
  const REGION = new Map(), BQ = Uint16Array.from(H.quads, d => H.rv[d]), PM = H.PARTS.map(p => /^(arm|hand|leg|foot)[RL]$/.test(p) ? [p.slice(0, -1), p.endsWith('R') ? 1 : -1] : [p, 0]);
  function region(o) {
    const names = o.skin ? [o.skin] : [].concat(o.parts || ['trunk', 'arm']), key = names.join() + (o.fine ? '+' : '') + (o.m || ''); let r = REGION.get(key); if (r) return r;
    const src = o.skin ? H[o.skin] : BQ, faces = []; if (o.skin) for (let f = 0; f < src.length / 4; f++) faces.push(f); else for (const n of names) for (const id of [].concat(ID[n])) for (let f = FROM[id]; f < TO[id]; f++) faces.push(f);
    if (!o.skin && names.includes('trunk') && !names.includes('leg')) for (const id of ID.leg) for (let f = FROM[id]; f < TO[id]; f++) if (H.rest[BQ[f * 4] * 3 + 1] > 0.74) faces.push(f);      // (a hem may be lower than what is called trunk)
    const id = new Map(), ids = [], part = [], F = [], local = (v, p) => { let i = id.get(v); if (i === undefined) { i = ids.length; id.set(v, i); ids.push(v); part.push(p); } return i; }, guess = v => { const L = H.limb[v], q = H.w[v * 3]; return L > 2 && q > 0.35 ? (L === 3 ? 'armR' : 'armL') : L > 0 && L < 3 && q > 0.45 ? (L === 1 ? 'legR' : 'legL') : 'trunk'; };
    for (const f of faces) { const q = [0, 1, 2, 3].map(k => src[f * 4 + k]); if (o.m && q.every(v => H.rest[v * 3] * o.m < -0.004)) continue; F.push(q.map(v => local(v, o.skin ? guess(v) : H.PARTS[H.part[f]]))); }
    const n0 = ids.length, mix = []; let Q = F; if (o.fine) { const E = new Map(), mid = (a, b) => { const k = a < b ? a * 65536 + b : b * 65536 + a; let i = E.get(k); if (i === undefined) { i = n0 + mix.length; E.set(k, i); mix.push([a, b]); } return i; }; Q = []; for (const [a, b, c, d] of F) { const e = mid(a, b), f = mid(b, c), g = mid(c, d), h = mid(d, a), m = n0 + mix.length; mix.push([a, b, c, d, e, f, g, h]); Q.push([a, e, m, h], [e, b, f, m], [m, f, c, g], [h, m, g, d]); } }
    const near = ids.map(() => []); for (const q of F) for (let k = 0; k < 4; k++) { const a = q[k], b = q[(k + 1) % 4]; if (!near[a].includes(b)) near[a].push(b); if (!near[b].includes(a)) near[b].push(a); }
    const P0 = part.map(p => PM[ID0[p]]); for (const m of mix) P0.push(P0[m[0]][0] === 'trunk' ? P0[m[1]] : P0[m[0]]); const at = new Uint32Array(n0 + 1); near.forEach((l, i) => { at[i + 1] = at[i] + l.length; }); r = { ids, part: P0, n0, mix, Q, F, at, by: Uint32Array.from([].concat(...near)) }; REGION.set(key, r); return r;
  }
  // which way each point faces, from the faces round it
  function face(X, Q, n) {
    const N = new Float32Array(n * 3); for (const [i, j, k, l] of Q) { const a = i * 3, b = j * 3, c = k * 3, d = l * 3, ux = X[c] - X[a], uy = X[c + 1] - X[a + 1], uz = X[c + 2] - X[a + 2], vx = X[d] - X[b], vy = X[d + 1] - X[b + 1], vz = X[d + 2] - X[b + 2], x = uz * vy - uy * vz, y = ux * vz - uz * vx, z = uy * vx - ux * vy; for (const q of [a, b, c, d]) { N[q] += x; N[q + 1] += y; N[q + 2] += z; } }
    for (let i = 0; i < N.length; i += 3) { const l = Math.hypot(N[i], N[i + 1], N[i + 2]) || 1; N[i] /= l; N[i + 1] /= l; N[i + 2] /= l; } return N;
  }
  // under clothes the trunk is a tailor's dummy: no small forms. Smoothed in and out by turns, so that it does not get thinner
  function dummy(X, R, n0) {
    const M = R.soft || (R.soft = Float32Array.from({ length: n0 }, (_, i) => { const v = R.ids[i] * 3, x = Math.abs(H.rest[v]), y = H.rest[v + 1]; return R.part[i][0] === 'trunk' || R.part[i][0] === 'leg' && y > 0.80 ? SM(0.80, 0.86, y) * SM(1.44, 1.38, y) * SM(0.185, 0.150, x) : 0; })), Y = new Float32Array(n0 * 3);
    for (let s = 0; s < 22; s++) { const k = s & 1 ? -0.62 : 0.60; Y.set(X.subarray(0, n0 * 3)); for (let i = 0; i < n0; i++) { const w = M[i] * k; if (!w) continue; const e = R.at[i + 1], c = e - R.at[i]; let x = 0, y = 0, z = 0; for (let q = R.at[i]; q < e; q++) { const j = R.by[q] * 3; x += Y[j]; y += Y[j + 1]; z += Y[j + 2]; } const a = i * 3; X[a] += (x / c - Y[a]) * w; X[a + 1] += (y / c - Y[a + 1]) * w; X[a + 2] += (z / c - Y[a + 2]) * w; } }
  }
  // the middle of a limb at each height, which its angle is measured from
  function middle(S) {
    if (middle.key === S.key) return middle.C; const at = n => HUMAN.at(n, S.P), arm = m => { const s = m > 0 ? 'R' : 'L', a = at('upperarm01.' + s + '.head'), b = at('lowerarm01.' + s + '.head'), c = at('wrist.' + s + '.head'); return y => y > 1.122 ? [lerp(b[0], a[0], (y - 1.122) / 0.273), lerp(b[2], a[2], (y - 1.122) / 0.273)] : [lerp(c[0], b[0], (y - 0.868) / 0.254), lerp(c[2], b[2], (y - 0.868) / 0.254)]; };
    const leg = m => { const C = Array.from({ length: 10 }, (_, j) => { let x = 0, z = 0; for (let i = 0; i < 12; i++) { const p = S.shin(m, i / 12 * 6.283185, 0.06 + j * 0.08); x += p[0] / 12; z += p[2] / 12; } return [x, z]; }); return y => { const f = clamp((y - 0.06) / 0.08, 0, 8.999), i = Math.floor(f); return [lerp(C[i][0], C[i + 1][0], f - i), lerp(C[i][1], C[i + 1][1], f - i)]; }; };
    const A = { 1: arm(1), '-1': arm(-1) }, L = { 1: leg(1), '-1': leg(-1) }; middle.key = S.key; return middle.C = (part, m, y) => part === 'arm' || part === 'hand' ? A[m](y) : part === 'leg' || part === 'foot' ? L[m](y) : [0, -0.010];
  }
  const WIDE = { arm: 0.0477, hand: 0.0477, leg: 0.0796, foot: 0.0796 };      // (how many meters a whole turn is taken for: 30 cm round an arm, 50 round a leg, 1 m round the trunk)
  function wrap(o) {
    if (o.fine && this.coarse) o = Object.assign({}, o, { fine: false }); const S = this._S, P = S.P, NB = facing(S), R = region(o), n0 = R.n0, n = n0 + R.mix.length, X = new Float32Array(n * 3), sm = o.smooth === undefined ? 0.5 : o.smooth, least = o.least === undefined ? 0.002 : o.least, offF = typeof o.off === 'function' ? o.off : null, off0 = offF ? 0 : o.off === undefined ? 0.004 : o.off, PA = R.part; if (this.note) this.note.low = true;
    for (let i = 0; i < n0; i++) for (let k = 0; k < 3; k++) X[i * 3 + k] = P[R.ids[i] * 3 + k];
    // drawn tight it leaves the hollows and lies on what stands out: every point goes to the middle of those round it, a number of times, and back out where that took it into the body
    dummy(X, R, n0); const skin = X.slice(0, n0 * 3); let Y = X.slice(0, n0 * 3); for (let s = Math.round(sm * 26); s > 0; s--) { Y.set(X.subarray(0, n0 * 3)); for (let i = 0; i < n0; i++) {
      const e = R.at[i + 1], c = e - R.at[i]; if (c < 3) continue; let x = 0, y = 0, z = 0; for (let q = R.at[i]; q < e; q++) { const j = R.by[q] * 3; x += Y[j]; y += Y[j + 1]; z += Y[j + 2]; } const b = R.ids[i] * 3, a = i * 3; let qx = lerp(Y[a], x / c, 0.6), qy = lerp(Y[a + 1], y / c, 0.6), qz = lerp(Y[a + 2], z / c, 0.6);
      const d = (qx - skin[a]) * NB[b] + (qy - skin[a + 1]) * NB[b + 1] + (qz - skin[a + 2]) * NB[b + 2]; if (d < 0) { qx -= NB[b] * d; qy -= NB[b + 1] * d; qz -= NB[b + 2] * d; } X[a] = qx; X[a + 1] = qy; X[a + 2] = qz; } }
    const N0 = face(X, R.F, n0); for (let i = 0; i < n0; i++) { const a = i * 3, b = R.ids[i] * 3, e = offF ? offF(X[a], X[a + 1], X[a + 2], PA[i][0], PA[i][1]) : off0; let x = X[a] + N0[a] * e, y = X[a + 1] + N0[a + 1] * e, z = X[a + 2] + N0[a + 2] * e; const d = (x - skin[a]) * NB[b] + (y - skin[a + 1]) * NB[b + 1] + (z - skin[a + 2]) * NB[b + 2]; if (d < least) { x += NB[b] * (least - d); y += NB[b + 1] * (least - d); z += NB[b + 2] * (least - d); } X[a] = x; X[a + 1] = y; X[a + 2] = z; }
    // the points between: on the curve that leaves both ends the way they face; they hang on the joints as the points round them do
    const W = new Float32Array(n * 3), LB = new Uint8Array(n); for (let i = 0; i < n0; i++) { LB[i] = H.limb[R.ids[i]]; for (let k = 0; k < 3; k++) W[i * 3 + k] = H.w[R.ids[i] * 3 + k]; if (LB[i] > 2 && X[i * 3 + 1] > 1.30) W[i * 3 + 1] = NAPE[R.ids[i]]; }
    if (o.fine) { const N1 = face(X, R.F, n0); R.mix.forEach((m, q) => {
      const c = (n0 + q) * 3; if (m.length === 2) { const a = m[0] * 3, b = m[1] * 3, x = X[b] - X[a], y = X[b + 1] - X[a + 1], z = X[b + 2] - X[a + 2], da = x * N1[a] + y * N1[a + 1] + z * N1[a + 2], db = x * N1[b] + y * N1[b + 1] + z * N1[b + 2], h = da > db ? 0.02 : 0.125; for (let k = 0; k < 3; k++) X[c + k] = (X[a + k] + X[b + k]) / 2 - (N1[a + k] * da - N1[b + k] * db) * h; }      // (it may bulge out between two points, but hardly dip in: the skin under it is flat there)
      else for (let k = 0; k < 3; k++) X[c + k] = (X[m[4] * 3 + k] + X[m[5] * 3 + k] + X[m[6] * 3 + k] + X[m[7] * 3 + k]) / 2 - (X[m[0] * 3 + k] + X[m[1] * 3 + k] + X[m[2] * 3 + k] + X[m[3] * 3 + k]) / 4;
      const l = m.length === 2 ? 2 : 4; let L = 0; for (let j = 0; j < l; j++) L = Math.max(L, LB[m[j]]); LB[n0 + q] = L; for (let j = 0; j < l; j++) for (let k = 0; k < 3; k++) if (LB[m[j]] === L || k === 1 && X[c + 1] > 1.30) W[c + k] += W[m[j] * 3 + k] / l; }); }
    // the cut
    const N = face(X, R.Q, n), fromF = typeof o.from === 'function' ? o.from : null, toF = typeof o.to === 'function' ? o.to : null, cut = (x, y, z, p) => { let c = 9; if (o.from !== undefined) c = Math.min(c, y - (fromF ? fromF(x, z, p[0], p[1]) : o.from)); if (o.to !== undefined) c = Math.min(c, (toF ? toF(x, z, p[0], p[1]) : o.to) - y); if (o.cut) c = Math.min(c, o.cut(x, y, z, p[0], p[1])); return c; };
    const V = new Float32Array(n); for (let i = 0; i < n; i++) { const v = cut(X[i * 3], X[i * 3 + 1], X[i * 3 + 2], PA[i]); V[i] = Math.abs(v) < 1e-6 ? 1e-6 : v; } const at = [], T = [], NEW = new Int32Array(n).fill(-1), MID = middle(S);
    const point = (p, nn, L, w, pm, id) => {
      const y = p[1], part = pm[0], m = pm[1] || (p[0] < 0 ? -1 : 1), arm = part === 'arm' || part === 'hand' || L > 2 && w[0] > 0.004 && y > 1.1; let b; if (arm) b = [L > 2 ? L : m > 0 ? 3 : 4, w[0], y < 1.20 ? 1 - SM(1.075, 1.165, y) : y > 1.30 ? -w[1] : 0, w[2]];
      else if (part === 'leg' || part === 'foot' || y < 0.97) b = o.both || part === 'trunk' ? [5, 1 - SM(0.80, 0.95, y), lerp(m > 0 ? 1 : 0, SM(-0.085, 0.085, p[0]), SM(0.70, 0.84, y)), 1 - SM(0.42, 0.53, y)] : [m > 0 ? 1 : 2, 1 - SM(0.80, 0.95, y), 1 - SM(0.42, 0.53, y), L > 0 && L < 3 ? w[2] : 0]; else b = [0, SM(0.92, 1.10, y), L ? 0 : w[1], 0];
      const c = MID(part, m, y), an = Math.atan2(p[2] - c[1], p[0] - c[0]), q = { p, n: nn, part, m: pm[1], w: b, a: an < 0 ? an + Math.PI * 2 : an, y, v: 0, s: Math.abs((an - Math.PI / 2 + Math.PI * 3) % (Math.PI * 2) - Math.PI) * (WIDE[part] || 0.1592), t: y, g: undefined, inside: false }; if (arm && id >= 0 && H.fing[id]) { const g = id * 3; q.g = [H.fing[id], H.fingW[g], H.fingW[g + 1], H.fingW[g + 2], 0, 0]; } at.push(q); return at.length - 1;
    };
    const whole = i => { if (NEW[i] < 0) { const a = i * 3; NEW[i] = point([X[a], X[a + 1], X[a + 2]], [N[a], N[a + 1], N[a + 2]], LB[i], [W[a], W[a + 1], W[a + 2]], PA[i], i < n0 ? R.ids[i] : R.mix[i - n0].length === 2 ? R.ids[R.mix[i - n0][0]] : R.ids[R.mix[i - n0][2]]); } return NEW[i]; };
    const EDGE = new Map(), between = (i, j) => {
      if (i > j) { const t = i; i = j; j = t; } const key = i * n + j; let q = EDGE.get(key); if (q !== undefined) return q; const a = i * 3, b = j * 3, pm = V[i] > V[j] ? PA[i] : PA[j], P1 = t => [lerp(X[a], X[b], t), lerp(X[a + 1], X[b + 1], t), lerp(X[a + 2], X[b + 2], t)]; let t = V[i] / (V[i] - V[j]), p = P1(t);
      if (o.cut || fromF || toF) for (let s = 0, lo = 0, hi = 1, vl = V[i], vh = V[j]; s < 3; s++) { const v = cut(p[0], p[1], p[2], pm); if (Math.abs(v) < 1e-4) break; if (v > 0 === vl > 0) { lo = t; vl = v; } else { hi = t; vh = v; } t = lerp(lo, hi, clamp(vl / (vl - vh), 0.05, 0.95)); p = P1(t); }
      const L = Math.max(LB[i], LB[j]), both = p[1] > 1.30, w = [0, 1, 2].map(k => lerp(LB[i] === L || k === 1 && both ? W[a + k] : 0, LB[j] === L || k === 1 && both ? W[b + k] : 0, t)); q = point(p, V3.unit([lerp(N[a], N[b], t), lerp(N[a + 1], N[b + 1], t), lerp(N[a + 2], N[b + 2], t)]), L, w, pm, i < n0 ? R.ids[i] : j < n0 ? R.ids[j] : -1); EDGE.set(key, q); return q;
    };
    const tri = (i, j, k) => { const s = (V[i] > 0) + (V[j] > 0) + (V[k] > 0); if (!s) return; if (s === 3) { T.push(whole(i), whole(j), whole(k)); return; } const I = [i, j, k], out = []; for (let e = 0; e < 3; e++) { const u = I[e], v = I[(e + 1) % 3]; if (V[u] > 0) out.push(whole(u)); if (V[u] > 0 !== V[v] > 0) out.push(between(u, v)); } for (let e = 1; e + 1 < out.length; e++) T.push(out[0], out[e], out[e + 1]); };
    const far = (i, j) => (X[i * 3] - X[j * 3]) ** 2 + (X[i * 3 + 1] - X[j * 3 + 1]) ** 2 + (X[i * 3 + 2] - X[j * 3 + 2]) ** 2; for (const [a, b, c, d] of R.Q) if (far(a, c) <= far(b, d)) { tri(a, c, b); tri(a, d, c); } else { tri(a, d, b); tri(b, d, c); }
    return { at, T, E: rims(T) };
  }
  // the open edges of a net of triangles, as closed lines, each in the order in which its triangles go round
  function rims(T) {
    const N = 1048576, have = new Set(), next = new Map(), E = []; for (let i = 0; i < T.length; i += 3) for (let k = 0; k < 3; k++) have.add(T[i + k] * N + T[i + (k + 1) % 3]); for (const e of have) { const a = Math.floor(e / N), b = e % N; if (!have.has(b * N + a)) { if (next.has(a)) next.get(a).push(b); else next.set(a, [b]); } }
    for (const a of [...next.keys()]) while (next.get(a).length) { const L = [a]; let b = next.get(a).pop(); while (b !== a && next.get(b) && next.get(b).length) { L.push(b); b = next.get(b).pop(); } if (L.length > 2) E.push(L); } return E.sort((a, b) => b.length - a.length);
  }
  function hem(m, o = {}) {
    const th = o.thick === undefined ? 0.0022 : o.thick, up = o.up === undefined ? 0.014 : o.up, at = m.at; for (const L of o.loops || m.E) {
      const n = L.length, rows = [[], [], []]; for (let i = 0; i < n; i++) {
        const q = at[L[i]], t = V3.unit(V3.sub(at[L[(i + 1) % n]].p, at[L[(i + n - 1) % n]].p)), out = V3.unit(V3.cross(t, q.n)), mk = (p, nn, inside) => { at.push(Object.assign({}, q, { p, n: nn, inside })); return at.length - 1; }, r = V3.mad(V3.mad(q.p, q.n, -th * 0.5), out, th * 0.45), s = V3.mad(q.p, q.n, -th);
        rows[0].push(mk(r, V3.unit(V3.mad(out, q.n, 0.8)), false)); rows[1].push(mk(s, V3.unit(V3.mad(out, q.n, -0.6)), false)); rows[2].push(mk(V3.mad(s, out, -up), [-q.n[0], -q.n[1], -q.n[2]], true)); }
      let was = L; for (const R of rows) { for (let i = 0; i < n; i++) { const j = (i + 1) % n; m.T.push(was[i], R[i], was[j], was[j], R[i], R[j]); } was = R; }
    } return m;
  }
  Object.assign(AVATAR.Kit.prototype, { flesh, wrap, hem }); Object.defineProperty(AVATAR.Kit.prototype, 'pos', { get() { return this.S.P; } }); return { rims, region, ID, FROM, TO, normals, facing, bones };
})();
