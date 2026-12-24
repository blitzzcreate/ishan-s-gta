// =====================================================================================
// The names on the street as one sees them from close by. Far off a name is flat writing on one large sheet for the whole town (hangSign, 40_buildings.js). Whoever comes within a few houses of it sees it as it was made: letters cut from metal
// or acrylic that stand off the wall and throw a shadow on it, boxes of sheet metal with a face that shines after dark, boards with a molding and lamps over them, tubes of neon, gold leaf on a pane, small signs on an arm over the sidewalk.
//   SIGNWORK.update(dt)      builds those the camera has come near to, a millisecond's work for each picture, and puts them away again behind it
// The letters are the very ones the flat writing is made of: each is written on a canvas once, its outline is followed, and that is cut out as a body wherever it is needed again, in any size.
// =====================================================================================
const SIGNWORK = (() => {
  const R = 150, KEEP = Math.cos(38 * D2R), NEAR = 46, FAR = 60, MOST = 8, WALK = 3.3;      // MOST: so many at a time; WALK: whoever drives by faster than that (m/s) only gets the flat ones; R: how many dots the size of a letter is, on the canvas it is cut from; KEEP: an edge that turns by less than that is round; NEAR, FAR: from how near on (m) a sign is a real one, and until how far
  // The outlines of what is written on a canvas (a few rows of dots at a time), as closed lines with the ink on their right, going by the page (y down): where they run between two dots is told by how dark each of the two is
  function* trace(A, W, H) {
    const next = new Map(), at = (x, y) => x < 0 || y < 0 || x >= W || y >= H ? 0 : A[(y * W + x) * 4 + 3], N = W + 1, e = (x, y, up) => ((y + 1) * (N + 1) + x + 1) * 2 + up, T = 127.5;
    for (let y = -1; y < H; y++) { if (y % 32 === 31) yield; for (let x = -1, a = 0, d = 0; x < W; x++) {
      const b = at(x + 1, y), c = at(x + 1, y + 1), k = (a > T ? 8 : 0) | (b > T ? 4 : 0) | (c > T ? 2 : 0) | (d > T ? 1 : 0);
      if (k && k < 15) {
        const t = e(x, y, 0), l = e(x, y, 1), r = e(x + 1, y, 1), u = e(x, y + 1, 0), mid = a + b + c + d > 4 * T;
        if (k === 1) next.set(l, u); else if (k === 2) next.set(u, r); else if (k === 3) next.set(l, r); else if (k === 4) next.set(r, t); else if (k === 6) next.set(u, t); else if (k === 7) next.set(l, t); else if (k === 8) next.set(t, l); else if (k === 9) next.set(t, u); else if (k === 11) next.set(t, r); else if (k === 12) next.set(r, l); else if (k === 13) next.set(r, u); else if (k === 14) next.set(u, l);
        else if (k === 5) { if (mid) { next.set(l, t); next.set(r, u); } else { next.set(r, t); next.set(l, u); } } else if (mid) { next.set(t, r); next.set(u, l); } else { next.set(t, l); next.set(u, r); }
      }
      a = b; d = c;
    } }
    yield;
    const spot = i => { const up = i & 1, q = i >> 1, y = Math.floor(q / (N + 1)) - 1, x = q % (N + 1) - 1, a = at(x, y), b = up ? at(x, y + 1) : at(x + 1, y), t = (T - a) / (b - a); return up ? [x, y + t] : [x + t, y]; }, out = [];
    while (next.size) { const s = next.keys().next().value, L = []; let q = s; do { const n = next.get(q); next.delete(q); L.push(spot(q)); q = n; } while (q !== s && q !== undefined); if (L.length > 5) out.push(L); }
    return out;
  }
  // no more corners than it takes to stay that near to the line
  function thin(L, near) {
    const n = L.length, keep = new Uint8Array(n); let far = 0, fd = 0; for (let i = 1; i < n; i++) { const d = Math.hypot(L[i][0] - L[0][0], L[i][1] - L[0][1]); if (d > fd) { fd = d; far = i; } } keep[0] = keep[far] = 1; const todo = [[0, far], [far, n]];
    while (todo.length) { const [a, b] = todo.pop(), p = L[a], q = L[b % n], dx = q[0] - p[0], dy = q[1] - p[1], l = Math.hypot(dx, dy) || 1; let m = 0, md = near; for (let i = a + 1; i < b; i++) { const d = Math.abs((L[i][0] - p[0]) * dy - (L[i][1] - p[1]) * dx) / l; if (d > md) { md = d; m = i; } } if (m) { keep[m] = 1; todo.push([a, m], [m, b]); } }
    return L.filter((q, i) => keep[i]);
  }
  // Corners that are sharp on the letter come out blunt on a canvas: where two long edges meet over a very short one they are drawn on until they meet
  function crisp(L) {
    const out = L.slice(); for (let i = 0; i < out.length && out.length > 4; i++) {
      const n = out.length, a = out[(i + n - 1) % n], b = out[i], c = out[(i + 1) % n], d = out[(i + 2) % n], ux = b[0] - a[0], uy = b[1] - a[1], vx = d[0] - c[0], vy = d[1] - c[1], lu = Math.hypot(ux, uy), lv = Math.hypot(vx, vy), s = Math.hypot(c[0] - b[0], c[1] - b[1]); if (s > 3 || lu < 2.5 || lv < 2.5) continue;
      const k = ux * vy - uy * vx; if (Math.abs(k) < 0.5 * lu * lv) continue; const e = ((c[0] - b[0]) * vy - (c[1] - b[1]) * vx) / k, x = b[0] + ux * e, y = b[1] + uy * e; if (e < 0 || Math.hypot(x - b[0], y - b[1]) > 3 || Math.hypot(x - c[0], y - c[1]) > 3) continue;
      out[i] = [x, y]; out.splice((i + 1) % n, 1); if (i + 1 >= n) i--;
    } return out;
  }
  const area = L => { let s = 0; L.forEach((p, i) => { const q = L[(i + 1) % L.length]; s += p[0] * q[1] - q[0] * p[1]; }); return s / 2; };
  const holdsIt = (L, p) => { let c = false; for (let i = 0, j = L.length - 1; i < L.length; j = i++) { const a = L[i], b = L[j]; if (a[1] > p[1] !== b[1] > p[1] && p[0] < (b[0] - a[0]) * (p[1] - a[1]) / (b[1] - a[1]) + a[0]) c = !c; } return c; };
  // A line of corners (m, y up, the ink on its left) -> for each of them the way out of the ink on both sides of it: one and the same where the edge is round
  function edges(L) {
    const n = L.length, D = L.map((p, i) => { const q = L[(i + 1) % n], x = q[0] - p[0], y = q[1] - p[1], l = Math.hypot(x, y) || 1; return [y / l, -x / l]; });
    return L.map((p, i) => { const a = D[(i + n - 1) % n], b = D[i], c = a[0] * b[0] + a[1] * b[1], x = a[0] + b[0], y = a[1] + b[1], l = Math.hypot(x, y) || 1, m = [x / l, y / l], k = Math.min(2, 1 / Math.max(0.3, Math.sqrt(Math.max(0, (1 + c) / 2)))); return { p, a: c > KEEP ? m : a, b: c > KEEP ? m : b, m: [m[0] * k, m[1] * k] }; });      // (m: where the edge comes to lie when it is moved in by one)
  }
  const HAIR = { playfair: 0.026, playfairI: 0.02, cormorant: 0.028, cormorantI: 0.024, didone: 0.018, engraved: 0.026, limel: 0.026, uncial: 0.03, josefin: 0.055, montL: 0.06, caveat: 0.05, dancing: 0.035, slab: 0.05, josefinB: 0.085, mont: 0.12, inter: 0.115, anton: 0.12, round: 0.12 }, bevel = (r, most) => Math.min(most, (HAIR[r.f] || 0.09) * r.em * 0.32);      // how thin the thinnest strokes of a lettering are (parts of its size): so much less can be taken off its edges
  // ---- letters, each of them cut once. In parts of its size, from where it begins on the line it stands on: [{ L: its outline and the holes in it, each as edges(), T: triangles over all of them }, ...]
  const cut = new Map(), JOIN = { pacifico: 1, dancing: 1, caveat: 1 }; let board = null;
  const canvas = (w, h) => { if (!board) { board = mkCanvas(1024, 512); board.g = board.getContext('2d', { willReadFrequently: true }); } if (board.width < w || board.height < h) { board.width = Math.max(board.width, w); board.height = Math.max(board.height, h); } else board.g.clearRect(0, 0, w, h); return board.g; };
  function shapesOf(P) {      // closed lines, the ink on their left -> shapes with their holes
    const outer = P.filter(L => area(L) > 0).map(L => ({ L: [L] })); for (const L of P) if (area(L) < 0) { const o = outer.filter(q => holdsIt(q.L[0], L[0])).sort((a, b) => area(a.L[0]) - area(b.L[0]))[0]; if (o) o.L.push(L); }
    return outer.map(q => { const V = q.L.map(L => L.map(p => new THREE.Vector2(p[0], p[1]))), all = V.flat(), T = []; for (const t of THREE.ShapeUtils.triangulateShape(V[0].slice(), V.slice(1).map(v => v.slice()))) { const [a, b, c] = t.map(i => all[i]), s = (b.x - a.x) * (c.y - a.y) - (c.x - a.x) * (b.y - a.y); if (s > 0) T.push(t[0], t[1], t[2]); else if (s < 0) T.push(t[0], t[2], t[1]); } return { L: q.L.map(edges), T }; });
  }
  function* letter(f, s) {
    const key = f + '|' + s; if (cut.has(key)) return cut.get(key); const font = PRINT.letters(f, R); let g = canvas(8, 8); g.font = font; g.textBaseline = 'alphabetic'; g.textAlign = 'left'; const m = g.measureText(s), l = Math.ceil(m.actualBoundingBoxLeft) + 2, up = Math.ceil(m.actualBoundingBoxAscent) + 2, W = l + Math.ceil(m.actualBoundingBoxRight) + 2, H = up + Math.ceil(m.actualBoundingBoxDescent) + 2; if (W < 5 || H < 5) { cut.set(key, []); return []; }
    g = canvas(W, H); g.font = font; g.textBaseline = 'alphabetic'; g.textAlign = 'left'; g.fillStyle = '#000'; g.fillText(s, l, up); const A = g.getImageData(0, 0, W, H).data; yield; const L = (yield* trace(A, W, H)).filter(q => Math.abs(area(q)) > 12).map(q => crisp(thin(q, 0.36))).filter(q => q.length > 2).map(q => q.map(p => [(p[0] + 0.5 - l) / R, (up - p[1] - 0.5) / R]).reverse()); yield;
    const S = shapesOf(L); S.bones = null; cut.set(key, S); return S;
  }
  // The middle of the strokes, as lines: the way a glass tube goes. The ink is taken away from all sides, a layer at a time, until there is only a line left of it
  const tubes = new Map(), SMALL = 72;
  function* bones(f, s) {
    const key = f + '|' + s; if (tubes.has(key)) return tubes.get(key); const font = PRINT.letters(f, SMALL); let g = canvas(8, 8); g.font = font; const m = g.measureText(s), l = Math.ceil(m.actualBoundingBoxLeft) + 3, up = Math.ceil(m.actualBoundingBoxAscent) + 3, W = l + Math.ceil(m.actualBoundingBoxRight) + 3, H = up + Math.ceil(m.actualBoundingBoxDescent) + 3; g = canvas(W, H); g.font = font; g.textBaseline = 'alphabetic'; g.textAlign = 'left'; g.fillStyle = '#000'; g.fillText(s, l, up);
    const A = g.getImageData(0, 0, W, H).data, on = new Uint8Array(W * H), N = [-W, -W + 1, 1, W + 1, W, W - 1, -1, -W - 1]; let ink = 0, L = []; for (let i = 0; i < W * H; i++) if (A[i * 4 + 3] > 120) { on[i] = 1; ink++; L.push(i); } yield;
    for (let some = true, n = 0; some; n++) { some = false; for (const k of [0, 1]) { const off = []; for (const i of L) { const p = N.map(d => on[i + d]), b = p[0] + p[1] + p[2] + p[3] + p[4] + p[5] + p[6] + p[7]; if (b < 2 || b > 6) continue; let a = 0; for (let j = 0; j < 8; j++) if (!p[j] && p[(j + 1) % 8]) a++; if (a !== 1 || (k ? p[0] & p[2] & p[6] || p[0] & p[4] & p[6] : p[0] & p[2] & p[4] || p[2] & p[4] & p[6])) continue; off.push(i); } for (const i of off) on[i] = 0; if (off.length) { some = true; L = L.filter(i => on[i]); } } if (n % 3 === 2) yield; }
    // the line as steps from dot to dot, those across a corner only where there is no way round it; then from one end or fork to the next
    const wide = ink / Math.max(1, L.length), next = i => { const o = []; for (let j = 0; j < 8; j += 2) if (on[i + N[j]]) o.push(i + N[j]); for (let j = 1; j < 8; j += 2) if (on[i + N[j]] && !on[i + N[j - 1]] && !on[i + N[(j + 1) % 8]]) o.push(i + N[j]); return o; }, link = new Map(L.map(i => [i, next(i)])), used = new Set(), out = [], id = (a, b) => a < b ? a + ',' + b : b + ',' + a;
    const walk = (a, b) => { const P = [a, b]; used.add(id(a, b)); while (link.get(P[P.length - 1]).length === 2) { const c = P[P.length - 1], n = link.get(c).find(q => q !== P[P.length - 2]); if (n === undefined || used.has(id(c, n))) break; used.add(id(c, n)); P.push(n); } return P; };
    for (const [i, n] of link) if (n.length !== 2) for (const j of n) if (!used.has(id(i, j))) { const P = walk(i, j), e = P[P.length - 1], a = n.length === 1, b = link.get(e).length === 1; if ((a !== b) && P.length < wide * 0.75) continue; out.push([P, a, b]); } for (const [i, n] of link) if (n.length === 2 && !used.has(id(i, n[0]))) out.push([walk(i, n[0]), false, false]); yield;
    const res = out.map(([P, a, b]) => { let Q = P.map(i => [i % W, Math.floor(i / W)]); const shut = P[0] === P[P.length - 1] && P.length > 6, n = Q.length, k = Math.min(4, Math.floor(n / 5)); Q = Q.map((q, i) => { let x = 0, y = 0, c = 0; const d = shut ? k : Math.min(k, i, n - 1 - i); for (let j = -d; j <= d; j++) { const v = Q[shut ? (i + j + n - 1) % (n - 1) : i + j]; x += v[0]; y += v[1]; c++; } return [x / c, y / c]; }); const more = (u, v) => { const d = Math.hypot(u[0] - v[0], u[1] - v[1]) || 1, e = wide * 0.3; return [u[0] + (u[0] - v[0]) / d * e, u[1] + (u[1] - v[1]) / d * e]; }; if (a && n > 4) Q[0] = more(Q[0], Q[3]); if (b && n > 4) Q[n - 1] = more(Q[n - 1], Q[n - 4]);
      const T = [Q[0]]; let was = 0; for (let i = 1; i < n; i++) if (i === n - 1 || Math.hypot(Q[i][0] - Q[was][0], Q[i][1] - Q[was][1]) > 2.6) { T.push(Q[i]); was = i; } return T.map(q => [(q[0] + 0.5 - l) / SMALL, (up - q[1] - 0.5) / SMALL]); }).filter(q => q.length > 1); res.wide = wide / SMALL; tubes.set(key, res); return res;
  }
  // a line cut into the pieces that are cast in one: whole words of a script, whose letters run into each other, else single letters -> [[piece, where it begins (m)], ...]
  function pieces(r) {
    const g = canvas(8, 8); g.font = PRINT.letters(r.f, R); const px = R / r.em; if (r.k) return SIGNS.spots(g, r, px).filter(q => q[0] !== ' '); const all = JOIN[r.f] ? r.s.match(/\S+|\s+/g) : r.s.match(/ffi|ffl|ff|fi|fl|./gu), W = g.measureText(r.s).width, out = []; let was = ''; for (const c of all) { was += c; if (c.trim()) out.push([c, r.x + (g.measureText(was).width - g.measureText(c).width - W / 2) / px]); } return out;
  }

  // ---- what a sign is built from: bodies of one color each, whose corners also tell what they are made of (KIND, 18_solid.js) and how they shine after dark
  class Work extends PB {
    constructor() { super('gloss'); this.s = new Row(Uint32Array); this.how = 0; }
    shine(c, k, always) { this.how = c && k ? (Math.round(Math.pow(c.r, 1 / 2.2) * 255) | Math.round(Math.pow(c.g, 1 / 2.2) * 255) << 8 | Math.round(Math.pow(c.b, 1 / 2.2) * 255) << 16 | (Math.min(127, Math.round(k / 8 * 127)) | (always ? 128 : 0)) << 24) >>> 0 : 0; return this; }      // k: how strongly (1: as bright as a sheet of paper in the sun); always: a tube, which is on by day too
    corner(x, y, z, u, v, w, c) { const i = this.s.more(1); this.s.a[i] = this.how; return super.corner(x, y, z, u, v, w, c); }
    put(P, N, n, I, t, m, c) { super.put(P, N, n, I, t, m, c); const i = this.s.more(n); this.s.a.fill(this.how, i, i + n); }
    geom() { const g = super.geom(true); g.setAttribute('sh', new THREE.BufferAttribute(new Uint8Array(this.s.a.buffer.slice(0, this.s.length * 4)), 4, true)); return g; }
    // shapes as bodies from z0 to z1. X, Y, em: where they go and how large; o: { side, face: colors; bevel: [how far in, how deep] of the edge in front; trim: its color; fk, sk: what face and sides are made of [kind, roughness]; glow: [color, strength] of the face, rim: of the sides; flat: no sides; T: [cos, sin] turned about the upright }
    solid(S, X, Y, em, z0, z1, o) {
      const [bi, bd] = o.bevel || [0, 0], turn = o.turn || 0, tx = o.at || 0, spin = o.spin, V = (x, y, z, u, v, w, c) => { if (spin !== undefined) { const a = y - spin, b = u; y = spin - x; x = a; u = v; v = -b; } return turn ? this.corner(z * turn, y, tx - x * turn, w * turn, v, -u * turn, c) : this.corner(x, y, z, u, v, w, c); };
      for (const q of S) {
        if (!o.flat) { const z2 = z1 - bd; this.as(...(o.sk || ['pmetal', 0.42])); this.shine(...(o.rim || [null, 0])); for (const E of q.L) { const n = E.length; for (let i = 0; i < n; i++) {
          const u = E[i], v = E[(i + 1) % n], ax = X + u.p[0] * em, ay = Y + u.p[1] * em, bx = X + v.p[0] * em, by = Y + v.p[1] * em; let k = V(ax, ay, z0, u.b[0], u.b[1], 0, o.side); V(bx, by, z0, v.a[0], v.a[1], 0, o.side); V(bx, by, z2, v.a[0], v.a[1], 0, o.side); V(ax, ay, z2, u.b[0], u.b[1], 0, o.side); this.face(k, k + 1, k + 2); this.face(k, k + 2, k + 3);
          if (bi) { const w = bi / Math.hypot(bi, bd), h = bd / Math.hypot(bi, bd), c = o.trim || o.side; k = V(ax, ay, z2, u.b[0] * h, u.b[1] * h, w, c); V(bx, by, z2, v.a[0] * h, v.a[1] * h, w, c); V(bx - v.m[0] * bi, by - v.m[1] * bi, z1, v.a[0] * h, v.a[1] * h, w, c); V(ax - u.m[0] * bi, ay - u.m[1] * bi, z1, u.b[0] * h, u.b[1] * h, w, c); this.face(k, k + 1, k + 2); this.face(k, k + 2, k + 3); }
        } } }
        const zf = o.flat ? z0 : z1 - (o.sunk || 0), k = this.p.length / 3; this.as(...(o.fk || ['gloss', 0.36])); this.shine(...(o.glow || [null, 0])); for (const E of q.L) for (const e of E) V(X + e.p[0] * em - e.m[0] * bi, Y + e.p[1] * em - e.m[1] * bi, zf, 0, 0, 1, o.face); for (let i = 0; i < q.T.length; i += 3) this.face(k + q.T[i], k + q.T[i + 1], k + q.T[i + 2]);
      }
      this.shine(null, 0);
    }
  }
  const outline = (form, w, h, r = 0.014) => {      // the shape of a board: a line round it, the board on its left
    const x = w / 2, y = h / 2, P = [], arc = (cx, cy, rad, a0, a1, n) => { for (let i = 0; i <= n; i++) { const a = lerp(a0, a1, i / n); P.push([cx + Math.cos(a) * rad, cy + Math.sin(a) * rad]); } }, Q = Math.PI / 2;
    if (form === 'disc' || form === 'oval') { for (let i = 0; i < 48; i++) { const a = i / 48 * Math.PI * 2; P.push([Math.cos(a) * x, Math.sin(a) * y]); } return P; }
    if (form === 'notch') { const n = Math.min(0.16 * h + 0.02, 0.09); arc(x, -y, n, Math.PI, Q, 6); arc(x, y, n, 3 * Q, 2 * Q, 6); arc(-x, y, n, 0, -Q, 6); arc(-x, -y, n, Q, 0, 6); return P; }
    if (form === 'arch') { const s = h * 0.30, rad = (x * x + s * s) / (2 * s), a = Math.asin(Math.min(1, x / rad)); P.push([-x, -y], [x, -y]); for (let i = 0; i <= 20; i++) { const b = lerp(a, -a, i / 20); P.push([Math.sin(b) * rad, y + s - rad + Math.cos(b) * rad]); } return P; }
    arc(x - r, y - r, r, 0, Q, 3); arc(-x + r, y - r, r, Q, 2 * Q, 3); arc(-x + r, -y + r, r, 2 * Q, 3 * Q, 3); arc(x - r, -y + r, r, 3 * Q, 4 * Q, 3); return P; };
  const plates = new Map(), plate = (form, w, h, a = 0, b) => { const key = [form, w.toFixed(3), h.toFixed(3), a, b].join(); let S = plates.get(key); if (!S) { const inn = k => outline(form, w - 2 * k, h - 2 * k, Math.max(0.003, 0.014 - k)); S = shapesOf(b === undefined ? [inn(a)] : [inn(a), inn(b).reverse()]); if (plates.size > 200) plates.clear(); plates.set(key, S); } return S; };      // a: made smaller all round by that; b: with a hole in it that leaves a rim up to there

  // ---- the light of it: what it throws on the wall behind it, or lamps on the board under them. One material draws both; the soft picture round the letters is the writing on the town's sheet, looked at out of focus
  const G2 = { uSignL: { value: 0 }, uSignT: { value: 0.35 } };
  function lightMat(tex) {
    const m = new THREE.MeshBasicMaterial({ ...ADDED, side: THREE.DoubleSide }); m.onBeforeCompile = sh => {
      withGU(sh); sh.uniforms.uInk = { value: tex }; sh.uniforms.uSignL = G2.uSignL; sh.uniforms.uSignT = G2.uSignT; sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nattribute vec4 aR, aC; attribute vec3 aU; varying vec4 vR, vC; varying vec3 vU;').replace('#include <begin_vertex>', '#include <begin_vertex>\n vR = aR; vC = aC; vU = aU;');
      sh.fragmentShader = sh.fragmentShader.replace('#include <common>', '#include <common>\nuniform sampler2D uInk; uniform float uSignL, uSignT; varying vec4 vR, vC; varying vec3 vU;\nfloat inkAt( vec2 u ) { vec2 q = clamp( u, vR.xy, vR.zw ); vec3 k = texture2D( uInk, q, 2.0 ).rgb; vec2 o = abs( u - q ); return step( o.x + o.y, 1e-6 ) * ( vC.a < 0.3 ? k.r : vC.a < 0.55 ? k.g : k.b ); }').replace('#include <color_fragment>', `#include <color_fragment>
 float g = 0.0; if ( vC.a > 0.8 ) { vec2 p = vU.xy; float d = max( p.y, 0.0 ); g = exp( - p.x * p.x / ( 0.06 + d * d * 0.55 ) ) / ( 0.35 + d * d * 2.6 ) * smoothstep( -0.02, 0.05, p.y ) * smoothstep( 0.0, 0.02, vR.w < -5.0 ? vR.z - length( vR.xy ) : min( min( vR.x, vR.y ), min( vR.z, vR.w ) ) ) * 0.62; }
 else { float w = 0.0; float a = 0.7 + 6.2832 * fract( 52.9829189 * fract( dot( gl_FragCoord.xy, vec2( 0.06711056, 0.00583715 ) ) ) ); for ( int i = 0; i < 22; i ++ ) { float r = sqrt( ( float( i ) + 0.5 ) / 22.0 ), t = a + float( i ) * 2.39996; vec2 o = vec2( cos( t ), sin( t ) ) * r; float k = 1.0 - r * 0.8; g += k * inkAt( vU.xy + o * vec2( vU.z, vU.z * 2.0 ) ); w += k; } g = pow( g / w, 0.9 ) * 1.5; }
 diffuseColor = vec4( pow( vC.rgb, vec3( 2.2 ) ) * g * uSignL, 1.0 );`);
    }; m.customProgramCacheKey = () => 'namesglow'; return m;
  }
  const lights = new WeakMap(), lightOf = sg => { let m = lights.get(sg); if (!m) lights.set(sg, m = lightMat(sg.tex)); return m; };
  // several geometries of the same kind, one after the other
  function join(L) {
    const g = new THREE.BufferGeometry(); let n = 0, m = 0; for (const q of L) { n += q.attributes.position.count; m += q.index.count; } if (!L.length) { g.setAttribute('position', new THREE.Float32BufferAttribute([], 3)); g.setIndex([]); return g; }
    for (const k in L[0].attributes) { const a = L[0].attributes[k], A = new a.array.constructor(n * a.itemSize); let o = 0; for (const q of L) { const b = q.attributes[k].array; A.set(b.length > q.attributes[k].count * a.itemSize ? b.subarray(0, q.attributes[k].count * a.itemSize) : b, o); o += q.attributes[k].count * a.itemSize; } g.setAttribute(k, new THREE.BufferAttribute(A, a.itemSize, a.normalized)); }
    const I = new Uint32Array(m); let o = 0, b = 0; for (const q of L) { const x = q.index; for (let i = 0; i < x.count; i++) I[o + i] = x.array[i] + b; o += x.count; b += q.attributes.position.count; } g.setIndex(new THREE.BufferAttribute(I, 1)); return g;
  }
  class Light {      // quads of light at z: [x0, y0, x1, y1], what each corner has to know
    constructor() { this.p = []; this.r = []; this.c = []; this.u = []; }
    quad(x0, y0, x1, y1, z, c, kind, at) { for (const [x, y] of [[x0, y0], [x1, y0], [x1, y1], [x0, y0], [x1, y1], [x0, y1]]) { const q = at(x, y); this.p.push(...(this.turn ? [z * this.turn, y, this.tx - x * this.turn] : [x, y, z])); this.u.push(...q[0]); this.r.push(...q[1]); this.c.push(Math.pow(c.r, 1 / 2.2), Math.pow(c.g, 1 / 2.2), Math.pow(c.b, 1 / 2.2), kind); } }
    mesh(sg, to) { if (!this.p.length) return null; const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(this.p, 3)); g.setAttribute('aR', new THREE.Float32BufferAttribute(this.r, 4)); g.setAttribute('aC', new THREE.Float32BufferAttribute(this.c, 4)); g.setAttribute('aU', new THREE.Float32BufferAttribute(this.u, 3)); const m = new THREE.Mesh(g, lightOf(sg)); m.renderOrder = 2; m.castShadow = m.receiveShadow = false; to.add(m); return m; }
  }
  let mat = null, dusk = -1; const solid = () => mat || (mat = (() => {      // as all solid things of a town (18_solid.js), and what shines of them
    const m = solidMat(), f = m.onBeforeCompile; m.onBeforeCompile = sh => { f(sh); Object.assign(sh.uniforms, G2); sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nattribute vec4 sh; varying vec4 vSh;').replace('#include <begin_vertex>', '#include <begin_vertex>\n vSh = sh;');
      sh.fragmentShader = sh.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec4 vSh; uniform float uSignL, uSignT;').replace('#include <emissivemap_fragment>', '#include <emissivemap_fragment>\n { float a = vSh.a * 255.0, t = step( 127.5, a ); totalEmissiveRadiance += pow( vSh.rgb, vec3( 2.2 ) ) * ( a - 128.0 * t ) * 0.063 * mix( uSignL * ( max( diffuseColor.r, max( diffuseColor.g, diffuseColor.b ) ) < 0.036 ? smoothstep( 0.5, 0.75, uSignL ) : 1.0 ), uSignT, t ); }'); }; m.customProgramCacheKey = () => 'names'; return m; })());

  const lean = (S, i) => !i ? S : S.map(q => ({ L: q.L.map(E => edges(E.map(e => [e.p[0] + e.p[1] * i, e.p[1]]))), T: q.T }));      // (letters that lean over)
  const grow = (S, d, whole) => { const out = q => q.L.map(E => E.map(e => [e.p[0] + e.m[0] * d, e.p[1] + e.m[1] * d])); return whole ? S.flatMap(q => shapesOf([out(q)[0]])) : S.map(q => ({ L: out(q).map(edges), T: q.T })); };      // (a shape that follows a letter, larger all round by d; whole: without its holes)
  // ---- one sign after the other: s, as noted by hangSign() (40_buildings.js). Its space: x to the right as one reads it, y up from the ground, z out of the wall
  const tint = (c, k) => new THREE.Color(Math.min(1, c.r * k), Math.min(1, c.g * k), Math.min(1, c.b * k)), WARM = C(0xffe2b4);
  const DRAW = { easel, case: glazed, open }; function make(s, sg) { return s.kind ? DRAW[s.kind](s) : name(s, sg); }
  const paper = (c, o) => { const t = texFrom(c, { aniso: 8 }), m = std(Object.assign({ map: t, roughness: 0.86 }, o)); if (o && o.emissive) m.emissiveMap = t; return m; }, sheetOf = (G, w, h, m, put) => { const q = new THREE.Mesh(new THREE.PlaneGeometry(w, h), m); put(q); q.receiveShadow = true; G.add(q); return q; };
  // What there is today, in chalk, on both sides of a folding board (its wood stands there already: 40_buildings.js). A place that sells no food says something else
  const WORDS = { beauty: ['Walk-ins welcome', 'Cuts · Color · Care'], shop: ['Come on in', 'Something new every week'], fitness: ['First class free', 'All levels'], office: ['Open today', 'Ask us'], health: ['New patients welcome', 'Call or walk in'], bank: ['Open today', ''] };
  function* lettering(p) { let ok = !p.am; if (!ok) PRINT.fonts(p).then(() => { ok = true; }, () => { ok = true; }); do yield; while (!ok); }      // (until the letters of its card have come)
  function* easel(s) {
    const G = new THREE.Group(), p = s.p; let c; yield* lettering(p); if (p.am) c = PRINT.slot('list', p, 0.5, 0.78, 900); else { c = mkCanvas(450, 700); const g = c.getContext('2d'), q = SIGNS.of(TOWN.id, p, 0) || { text: p.name, face: 'slab', h: 0.3 }, [a, b] = WORDS[p.k] || WORDS.shop; g.fillStyle = '#24282a'; g.fillRect(0, 0, 450, 700); g.fillStyle = '#f3efe4'; const L = SIGNS.lay(Object.assign({}, q, { color: '#f3efe4', subColor: '#f3efe4', beside: null }), 1.0, 0.6, undefined); SIGNS.ink(g, L.L, Math.min(400 / L.w, 170 / L.h), 225, 170); g.font = PRINT.letters('caveat', 58); g.textAlign = 'center'; g.fillStyle = '#ffd98a'; g.fillText(a, 225, 400, 410); g.fillStyle = '#cfe3ea'; g.font = PRINT.letters('caveat', 42); g.fillText(b, 225, 490, 410); g.strokeStyle = '#f3efe4'; g.lineWidth = 3; g.beginPath(); g.moveTo(90, 300); g.quadraticCurveTo(225, 285, 360, 302); g.stroke(); }
    yield; if (!c) return G; const m = paper(c), lean = Math.atan2(0.25, 1.02); for (const f of [0, 1]) sheetOf(G, 0.52, 0.81, m, q => { q.rotation.set(-lean, f * Math.PI, 0, 'YXZ'); const y = 0.515, d = (0.25 * (1 - y / 1.02) + 0.0075) * (f ? -1 : 1); q.position.set(0, s.y + y, d); }); return G;
  }
  // four letters of neon in a ring, in the window of a shop one cannot go into
  function* open(s) {
    const two = hashStr(s.p.name + 'tube') < 0.6 ? ['#ff3a26', '#2f7bff'] : ['#ff3a26', '#ff3a26'], G = yield* tube('OPEN', two[0], 0.105), B = new Work(), c = C(PLACES.hex(two[1])), P = []; for (let i = 0; i <= 40; i++) { const a = i / 40 * 6.2832; P.push([Math.sign(Math.sin(a)) * Math.pow(Math.abs(Math.sin(a)), 0.6) * 0.30, Math.sign(Math.cos(a)) * Math.pow(Math.abs(Math.cos(a)), 0.6) * 0.125, 0.004]); } B.shine(c, 5, true).as('gloss', 0.2).pipe(P, 0.0045, c.clone().lerp(C(0xffffff), 0.4), 6); B.shine(null, 0);
    for (const x of [-0.2, 0.2]) B.as('steel', 0.4).pipe([[x, 0.12, -0.008], [x, 0.62, -0.008]], 0.0015, C(0x55585a), 3); const m = new THREE.Mesh(B.geom(), solid()); m.castShadow = false; G.add(m); G.position.set(0, s.y, s.out + 0.025); const H = new THREE.Group(); H.add(G); return H;
  }
  // the card behind glass
  function* glazed(s) {
    const G = new THREE.Group(), B = new Work(), w = 0.36, h = 0.50, z = s.out, k = C(hashStr(s.p.name + 'case') < 0.6 ? 0x26231f : 0x8a6a3c), y = s.y; B.as('pmetal', 0.4); for (const [a, b, c, d] of [[-w / 2, -h / 2, -w / 2 + 0.028, h / 2], [w / 2 - 0.028, -h / 2, w / 2, h / 2], [-w / 2 + 0.028, h / 2 - 0.032, w / 2 - 0.028, h / 2], [-w / 2 + 0.028, -h / 2, w / 2 - 0.028, -h / 2 + 0.028]]) B.rbox((a + c) / 2, y + (b + d) / 2, z + 0.03, c - a, d - b, 0.06, 0, k, 0.003); B.box(0, y, z + 0.006, w - 0.05, h - 0.05, 0.008, 0, C(0x2a2826)); B.shine(WARM, 2.2).as('gloss', 0.4).box(0, y + h / 2 - 0.036, z + 0.044, w - 0.09, 0.006, 0.012, 0, C(0xf4f0e6)); B.shine(null, 0); yield* lettering(s.p);
    const c = PRINT.slot('menu', s.p, 0.27, 0.40, 1100); yield; const m = new THREE.Mesh(B.geom(), solid()); m.castShadow = false; m.receiveShadow = true; G.add(m); if (c) { const q = paper(c, { emissive: new THREE.Color(1, 1, 1), emissiveIntensity: 0 }); q.lamp = 0.34; q.emissiveIntensity = G2.uSignL.value * q.lamp; sheetOf(G, 0.27, 0.40, q, v => v.position.set(0, y - 0.004, z + 0.012)); }
    const g = SHOPFRONT.mats.casePane || (SHOPFRONT.mats.casePane = std({ color: 0x0c0d0e, roughness: 0.05, metalness: 1, ...ADDED, opacity: 0.5 })); sheetOf(G, w - 0.05, h - 0.05, g, v => { v.position.set(0, y, z + 0.052); v.renderOrder = 7; }); return G;
  }
  function* name(s, sg) {
    const q = s.q, B = new Work(), LET = [new Work(), new Work()], T = new Light(), G = new THREE.Group(), hs = k => hashStr(q.text + k), ink = C(PLACES.hex(q.color)), bg = q.board ? C(PLACES.hex(q.board)) : null, edge = q.edge ? C(PLACES.hex(q.edge)) : null, lit = q.lit, cap = s.L.cap, shapes = [], blade = q.make === 'blade', form = q.make === 'round' ? q.form === 'oval' ? 'oval' : 'disc' : q.form || '';
    for (const r of s.L.L) for (const [c, x] of pieces(r)) shapes.push([lean(yield* letter(r.f, c), r.i), r.i ? x - r.i * r.em * 0.35 : x, r, c]);
    const y0 = s.y, spin = s.tall ? { spin: y0 } : {}, all = function* (z0, z1, o, more, whole, to) { for (const [g, x, r] of shapes) { (to || LET[r.m ? 1 : 0]).solid(more ? grow(g, more / r.em, whole) : g, x, y0 + r.y, r.em, z0, z1, Object.assign(o(r, C(PLACES.hex(r.c))), spin)); yield; } };      // (spin: written from top to bottom)
    const metal = c => { const m = Math.max(c.r, c.g, c.b), n = Math.min(c.r, c.g, c.b); return m > 0.12 && m - n < 0.28 && c.r > c.b * 1.6 ? ['chrome', 0.3] : null; };      // (gold and brass are metal; all other colors paint)
    if (s.single) {
      let z = s.base;
      if (q.make === 'glass' && metal(ink)) yield* all((s.glass !== undefined ? s.glass : -0.115) + 0.0025, 0, () => ({ flat: 1, face: C(0x2a1c0c), fk: ['gloss', 0.4] }), 0.012 * cap / 0.3);      // (gold leaf has a dark line round it)
      if (q.make === 'glass' || q.make === 'awning' || q.make === 'valance') { const zf = q.make === 'glass' ? (s.glass !== undefined ? s.glass + 0.004 : s.front ? 0.131 - s.front.room.front.wall : 0.012) : z + 0.014; yield* all(zf, zf, (r, c) => ({ flat: 1, face: c, fk: q.make === 'glass' ? metal(c) || ['gloss', 0.3] : ['cloth', 0.9], glow: [c, q.make === 'glass' ? 0.35 : 0.12] })); }
      else if (q.make === 'neon') { yield* neon(z + 0.05, false); }
      else if (lit === 'halo') { const zl = z + 0.034; yield* all(zl, zl + 0.045, (r, c) => ({ side: tint(c, 0.8), face: c, bevel: [bevel(r, 0.0022), 0.0022], fk: metal(c) || ['pmetal', 0.36], sk: metal(c) || ['pmetal', 0.42], glow: s.hall ? [c, 0.3] : undefined })); yield; halo(z + 0.004, q.halo ? C(PLACES.hex(q.halo)) : WARM, 0.105 * Math.max(1, cap / 0.36), 1.15); }
      else if (lit === 'face') {      // a hand deep: sides of sheet metal, a rim round a face of acrylic (night: out of doors one that is black by day is white when its light is on, which is when it is really dark)
        const night = !s.hall && Math.max(ink.r, ink.g, ink.b) < 0.03 ? C(0xf0ece2) : null;
        if (q.back) { const c = C(PLACES.hex(q.back)); yield* all(z + 0.002, z + 0.022, () => ({ side: tint(c, 0.8), face: c, fk: ['gloss', 0.4], glow: [c, 0.8] }), clamp(0.12 * cap, 0.02, 0.06), true, B); z += 0.02; }
        const deep = q.deep || (s.stand ? clamp(cap * 0.32, 0.08, 0.17) : clamp(cap * 0.2, 0.05, 0.11)), side = edge || (hs('side') < (s.stand ? 0.8 : 0.5) ? C(0x1f1f20) : hs('side') < 0.75 ? C(0xe8e8e4) : tint(ink, 0.75)), rail = !s.stand && hs('rail') < 0.35 && cap > 0.24 && !q.known ? 0.09 : 0, z1 = z + 0.004 + rail; if (rail) { const wall = s.b && (s.b.wallC || s.b.tint) || C(0x9a9a98); for (const r of s.L.L) B.as('pmetal', 0.5).rbox(r.x, y0 + r.y + r.em * 0.33, z + rail / 2, r.w + 0.04, Math.min(0.16, cap * 0.5), rail, 0, tint(wall, 0.92), 0.004); }
        yield* all(z1, z1 + deep, (r, c) => ({ side, trim: side, face: c, bevel: [bevel(r, 0.011), 0.004], sunk: 0.003, fk: ['gloss', 0.34], glow: [night || c, 1.35] })); yield; if (s.stand) B.as('pmetal', 0.45).box(0, y0 - s.L.h / 2 + 0.006, z1 + deep / 2, s.L.w + 0.06, 0.012, deep, 0, side); else halo(z + 0.004, night || ink, 0.16 * Math.max(1, cap / 0.36), 0.28);
      } else { const deep = q.num ? 0.012 : clamp(cap * 0.08, 0.018, 0.035), zl = z + (q.num ? 0.014 : 0.022); yield* all(zl, zl + deep, (r, c) => ({ side: edge || tint(c, 0.7), face: c, bevel: [bevel(r, 0.0018), 0.0018], fk: metal(c) || ['pmetal', 0.4], sk: metal(c) || ['pmetal', 0.45] })); for (const [g, x, r, c] of shapes) for (const e of g.slice(0, 1)) for (const i of [0, Math.floor(e.L[0].length / 2)]) { const v = e.L[0][i]; LET[r.m ? 1 : 0].as('steel', 0.4).box(x + (v.p[0] - v.m[0] * 0.05) * r.em, y0 + r.y + (v.p[1] - v.m[1] * 0.05) * r.em, z + 0.012, 0.007, 0.007, 0.026, 0, C(0x9a9c9e)); } }
    } else {
      const w = s.w + 0.036, h = s.hh + 0.036, body = edge || tint(bg, 0.55 + 0.25 * s.hs), faceZ = z => ({ side: body, face: bg, fk: ['gloss', 0.42], sk: ['pmetal', 0.45] });
      for (const side of blade ? [1, -1] : [0]) {
        const tr = side ? { turn: side, at: s.reach } : {}; T.turn = side; T.tx = s.reach; let zb = side ? 0.0 : 0.006, z1 = side ? 0.0265 : Math.max(s.push - 0.004, 0.02); const P = (S2, za, zc, o) => B.solid(S2, 0, y0, 1, za, zc, Object.assign(o, tr)), put = (za, zc, o) => all(za, zc, (r, c) => Object.assign(o(r, c), tr));
        if (q.make === 'box' || lit === 'box') {      // a case of sheet metal, a frame that holds the pane, and light behind it
          P(plate(form, w, h), zb, z1 - 0.004, { side: body, face: bg, fk: ['gloss', 0.3], sk: ['pmetal', 0.42], glow: [bg, 0.62] }); P(plate(form, w + 0.008, h + 0.008, 0, side ? 0.016 : 0.026), z1 - 0.02, z1 + 0.005, { side: body, face: body, bevel: [0.003, 0.003], fk: ['pmetal', 0.42] }); yield* put(z1 - 0.0035, z1 - 0.0004, (r, c) => ({ side: c, face: c, glow: [c, 0.95] })); yield;
        } else {
          const carved = !side && hs('rim') < 0.62 && !q.border, line = q.border || hs('line') < 0.4; P(plate(form, w, h), zb, z1, { side: body, face: bg, bevel: [0.005, 0.005], fk: ['gloss', 0.46], sk: ['gloss', 0.5] });
          if (carved && form !== 'disc' && form !== 'oval') P(plate(form, w + 0.012, h + 0.012, 0, 0.034), z1 - 0.012, z1 + 0.014, { side: body, face: tint(bg, bg.r + bg.g + bg.b < 0.5 ? 1.5 : 0.82), bevel: [0.008, 0.008], trim: tint(bg, 0.8), fk: ['gloss', 0.44], sk: ['gloss', 0.5] }); else if (form === 'disc' || form === 'oval') P(plate(form, w + 0.01, h + 0.01, 0, 0.026), z1 - 0.01, z1 + 0.012, { side: edge || body, face: edge || ink, bevel: [0.005, 0.005], fk: ['gloss', 0.4] });
          if (line && form !== 'disc' && form !== 'oval') { const c = q.border ? C(PLACES.hex(q.border)) : ink, a = carved ? 0.052 : 0.03; LET[0].solid(plate(form, w, h, a, a + 0.009), 0, y0, 1, z1 - 0.001, z1 + 0.0055, Object.assign({ side: c, face: c, fk: metal(c) || ['gloss', 0.4] }, tr)); } yield;
          if (q.make === 'neon') { yield* neon(z1 + 0.04, tr); }
          else if (lit === 'face') { yield* put(z1, z1 + 0.035, (r, c) => ({ side: tint(c, 0.7), trim: tint(c, 0.8), face: c, bevel: [bevel(r, 0.004), 0.003], glow: [c, 1.3], sk: ['pmetal', 0.42] })); halo(z1 + 0.002, ink, 0.09, 0.22, side); }
          else if (lit === 'halo') { yield* put(z1 + 0.018, z1 + 0.036, (r, c) => ({ side: tint(c, 0.75), face: c, bevel: [bevel(r, 0.002), 0.002], fk: metal(c) || ['pmetal', 0.36], sk: metal(c) || ['pmetal', 0.42] })); halo(z1 + 0.002, WARM, 0.07, 1.0, side); }
          else { const d = clamp(cap * 0.05, 0.006, 0.02); yield* put(z1 - 0.001, z1 + (side ? 0.003 : d), (r, c) => ({ side: edge && !side ? edge : tint(c, 0.62), face: c, bevel: [bevel(r, 0.003), 0.002], fk: metal(c) || ['gloss', 0.4], sk: ['gloss', 0.45], glow: lit === 'lamps' ? [c, 0.42] : [null, 0] })); }
          if (s.lamps && !side) for (const [x, y, z] of s.lamps) { const top = y0 + h / 2, c2 = new THREE.Color(bg.r * WARM.r, bg.g * WARM.g, bg.b * WARM.b); T.quad(-w / 2, y0 - h / 2, w / 2, y0 + h / 2, z1 + 0.003, c2, 1, (X, Y) => [[X - x, top - Y, 0], q.make === 'round' ? [X, Y - y0, w / 2 + 0.01, -10] : [X + w / 2 + 0.02, w / 2 - X + 0.02, Y - y0 + h / 2 + 0.02, y0 + h / 2 - Y + 0.02]]); }
        }
        yield;
      }
      if (s.hung) for (const k of [-0.42, 0.42]) B.as('steel', 0.4).pipe([[w * k, y0 + h / 2 - 0.01, 0.015], [w * k, y0 + h / 2 + 0.08, 0.015]], 0.004, C(0x5a5c5e), 5);
      if (blade) {      // what holds it: two rods from the canopy over it; an arm of wrought iron with a scroll under it, from which it hangs; or, where the letters are plain ones, two flat arms it is bolted to
        const b = C(hs('iron') < 0.8 ? 0x1d1e20 : 0x4a4d50), top = y0 + s.hh / 2, yb = top + 0.12, end = s.reach + s.w / 2; if (s.soffit) { B.as('pmetal', 0.5); for (const k of [-0.36, 0.36]) { const z = s.reach + s.w * k; B.pipe([[0, s.soffit, z], [0, top + 0.004, z]], 0.006, b, 6); B.turn(0, s.soffit - 0.012, z, [[0.03, 0], [0.03, 0.012]], b, 12); } } else if (/playfair|cormorant|engraved|slab|dancing|pacifico|limel|didone|caveat/.test(q.face)) {
          B.as('pmetal', 0.5); B.rbox(0, yb - 0.10, 0.008, 0.045, 0.34, 0.016, 0, b, 0.003); B.pipe([[0, yb, 0.01], [0, yb, end + 0.05]], 0.0125, b, 8); B.turn(0, yb - 0.022, end + 0.07, [[0, 0], [0.018, 0.006], [0.024, 0.022], [0.018, 0.038], [0, 0.046]], b, 12);
          const P = []; for (let i = 0; i <= 34; i++) { const a = i / 34 * 9.6, r = 0.105 * Math.pow(1 - i / 34, 0.8) + 0.012; P.push([0, yb - 0.125 + Math.cos(a) * r, 0.135 - Math.sin(a) * r]); } B.pipe(P, 0.0075, b, 6); B.pipe([[0, yb - 0.25, 0.014], [0, yb - 0.235, 0.07], [0, yb - 0.20, 0.20], [0, yb - 0.10, 0.30], [0, yb - 0.012, 0.36]], 0.0085, b, 6);
          for (const k of [-0.36, 0.36]) { const z = s.reach + s.w * k; B.turn(0, yb - 0.018, z, [[0.0185, 0], [0.0185, 0.036]], b, 10); B.pipe([[0, yb - 0.018, z], [0, top + 0.012, z]], 0.0048, b, 5); }
        } else { B.as('pmetal', 0.42); B.rbox(0, y0, 0.006, 0.07, s.hh * 0.86, 0.012, 0, b, 0.002); for (const y of [y0 + s.hh * 0.32, y0 - s.hh * 0.32]) B.rbox(0, y, (s.reach - s.w / 2) / 2 + 0.01, 0.012, 0.045, s.reach - s.w / 2 + 0.02, 0, b, 0.002); }
      }
    }
    yield; T.turn = 0; const L1 = []; for (const P of [B, LET[1], LET[0]]) { L1.push(P.p.length ? P.geom() : null); yield; }      // (all of it one mesh, drawn up to where it is needed: body, name, small lines)
    { const m = new THREE.Mesh(join(L1.filter(g => g)), solid()); let n = 0; G.ends = L1.map(g => (n += g ? g.index.count : 0)); m.castShadow = false; m.receiveShadow = true; m.geometry.computeBoundingSphere(); m.geometry.setDrawRange(0, G.ends[0]); m.visible = G.ends[0] > 0; G.add(m); G.one = m; G.shown = [false, false]; }
    // from how near on the letters are bodies: where their thinnest strokes are more than a dot wide (m, for a picture 900 dots high that takes in 60 degrees)
    const near1 = k => { let d = 99; for (const r of s.L.L) if ((r.m ? 1 : 0) === k) d = Math.min(d, clamp(560 * (HAIR[r.f] || 0.09) * r.em, 8, NEAR)); return d; }; G.at = [near1(0), near1(1)]; if (!s.single && !blade && s.base) G.position.z = s.base; if (s.tilt) { const C1 = Math.cos(s.tilt), S1 = Math.sin(s.tilt); G.matrixAutoUpdate = false; G.matrix.set(1, 0, 0, 0, 0, C1, S1, s.y - s.y * C1 - s.base * S1, 0, -S1, C1, s.base + s.y * S1 - s.base * C1, 0, 0, 0, 1); } if (T.p.length) G.glow = T; return G;

    // the light behind and round the letters on what is behind them. far: how far it reaches (m)
    function halo(z, c, far, k, side) { if (s.hall) return; const a = s.uv, W = s.cw, H = s.ch, sx = (a[2] - a[0]) / W, sy = (a[3] - a[1]) / H, pg = a.ink[7] / 255; T.quad(-W / 2 - far, y0 - H / 2 - far, W / 2 + far, y0 + H / 2 + far, z, tint(c, k), pg < 0.25 ? 0.2 : pg < 0.75 ? 0.5 : 0.7, (X, Y) => [[a[0] + (X + W / 2) * sx, a[1] + (Y - y0 + H / 2) * sy, far * sx], a.slice(0, 4)]); }
    function* neon(z, tr) {      // glass tubes along the strokes, on small stands; letters with broad strokes have a tray of painted metal behind them
      const heavy = /limel|slab|anton|mont|round|alfa/.test(q.face); if (heavy) yield* all(z - 0.028, z - 0.016, (r, c) => ({ side: tint(c, 0.25), face: tint(c, 0.16), bevel: [0.002, 0.002], fk: ['gloss', 0.5], sk: ['gloss', 0.5] })); yield;
      for (const [g, x, r, c] of shapes) { const L = yield* bones(r.f, c), col1 = C(PLACES.hex(r.c)), rad = clamp(L.wide * r.em * 0.16, 0.0052, 0.0085); for (const P of L) { const Q = P.map(p => [x + p[0] * r.em, y0 + r.y + p[1] * r.em, z]), B = LET[r.m ? 1 : 0]; B.as('gloss', 0.18).shine(col1, 5.5, true); B.pipe(Q, rad, col1.clone().lerp(C(0xffffff), 0.45), 7); B.shine(null, 0); for (const e of [Q[0], Q[Q.length - 1]]) B.as('gloss', 0.5).box(e[0], e[1], z - 0.018, 0.008, 0.008, 0.034, 0, C(0x202022)); } yield; }
      halo(z - (tr ? 0.036 : 0.044), ink, 0.2, 0.9);
    }
  }

  // a word in neon, to hang in a window: round 0, 0, its capitals h high
  function* tube(text, color, h) {
    const B = new Work(), c = C(PLACES.hex(color)), L = SIGNS.lay({ text, face: 'montL', color, h, k: 0.1 }, 9, 9), G = new THREE.Group(); let x0 = 0, x1 = 0; for (const r of L.L) for (const [s, x] of pieces(r)) { const P = yield* bones(r.f, s); for (const q of P) { B.as('gloss', 0.18).shine(c, 5.5, true); B.pipe(q.map(v => [x + v[0] * r.em, r.y + v[1] * r.em, 0]), 0.0045, c.clone().lerp(C(0xffffff), 0.45), 6); B.shine(null, 0); } yield; }
    for (const y of [L.h / 2 + 0.03, -L.h / 2 - 0.03]) B.as('gloss', 0.3).box(0, y, -0.012, L.w + 0.06, 0.008, 0.006, 0, C(0x101112)); const m = new THREE.Mesh(B.geom(), solid()); m.castShadow = false; G.add(m); G.w = L.w; return G;
  }

  // ---- which of them are there: those near the camera, the nearest first, one being built at a time
  const near = new Map(); let fresh = false, tick = 0, sheet = null, it = null, who = null, wait = 0, last = [0, 0], speed = 0, on = true, asleep = false;
  const touch = (a, from, n) => { const u = a.updateRange; if (u.count > 0) { const e = Math.max(u.offset + u.count, from + n); u.offset = Math.min(u.offset, from); u.count = e - u.offset; } else { u.offset = from; u.count = n; } a.needsUpdate = true; };
  function flat(s, show, part) {      // the flat writing, taken away where the real letters stand, and put back. part: only the name (1) or the small lines (0)
    for (const q of s.quads) { const m = q[0].made; if (!m || part !== undefined && q[3] !== part) continue; const a = m.geometry.attributes.position, o = q[1] * 3, n = (q[4] || 6) * 3; if (show) { if (!q[2]) continue; a.array.set(q[2], o); q[2] = null; } else { if (q[2]) continue; q[2] = a.array.slice(o, o + n); for (let i = 3; i < n; i++) a.array[o + i] = a.array[o + i % 3]; } touch(a, o, n); } }
  // letters as bodies or flat, by how large they are seen: by how far off they are, and from how far aside
  function parts(cx, cy, cz) {
    const k = renderer.domElement.height / 900 * 0.57735 / Math.tan(camera.fov * D2R / 2); for (const [s, H] of near) { const G = H.children[0]; if (!G || !G.at) continue; const f = fwd(s.h + (s.q.make === 'blade' ? 90 : 0)), l = Math.hypot(s.x - cx, s.y - cy, s.z - cz), d = l / k / Math.pow(clamp(Math.abs((cx - s.x) * f[0] + (cz - s.z) * f[1]) / (l || 1), 0.25, 1), 0.7); for (const p of [0, 1]) { const on = d < G.at[p] * (G.shown[p] ? 1.1 : 1); if (on !== G.shown[p]) { G.shown[p] = on; flat(s, !on, p); } } if (G.shown[0] && !G.shown[1]) { G.shown[1] = true; flat(s, false, 1); } const n = G.ends[G.shown[0] ? 2 : G.shown[1] ? 1 : 0]; G.one.geometry.setDrawRange(0, n); G.one.visible = n > 0; } }
  // What they throw on the walls after dark, all of them in one mesh: made anew whenever another one comes or goes
  let glow = null, glows = '', count = 0; function glowing(sg) {
    const L = G2.uSignL.value > 0 && !asleep ? [...near].filter(([, H]) => H.children[0] && H.children[0].glow) : [], key = L.map(([s]) => s.no || (s.no = ++count)).join(); if (key === glows) return; glows = key; if (glow) { glow.geometry.dispose(); if (glow.parent) glow.parent.remove(glow); glow = null; } if (!L.length) return;
    const A = new Light(), v = new THREE.Vector3(), M = new THREE.Matrix4(); for (const [, H] of L) { const G = H.children[0], T = G.glow; if (G.matrixAutoUpdate) G.updateMatrix(); M.multiplyMatrices(H.matrix, G.matrix); for (let i = 0; i < T.p.length; i += 3) { v.set(T.p[i], T.p[i + 1], T.p[i + 2]).applyMatrix4(M); A.p.push(v.x, v.y, v.z); } for (const k of ['r', 'c', 'u']) for (const q of T[k]) A[k].push(q); } glow = A.mesh(sg, sg.world || TOWN.world);
  }
  const drop = s => { const G = near.get(s); near.delete(s); if (s.quads && !s.off) flat(s, true); if (G) { G.traverse(m => { if (m.geometry) m.geometry.dispose(); if (m.material && m.material.map) { m.material.map.dispose(); m.material.dispose(); } }); if (G.parent) G.parent.remove(G); } }, clear = () => { for (const s of [...near.keys()]) drop(s); it = who = null; if (glow) { glow.geometry.dispose(); if (glow.parent) glow.parent.remove(glow); glow = null; } glows = ''; };
  function choose(L, cx, cz, cy) {
    const far = [...near.keys()].filter(s => Math.hypot(s.x - cx, s.z - cz) > (s.near ? s.near + 5 : FAR)); for (const s of far) drop(s); if (it || !on || asleep) return; let best = null, bd = NEAR * (POST.Q.level < 2 ? 0.6 : 1); if (near.size >= MOST) { let w = null, wd = 0; for (const s of near.keys()) { const d = Math.hypot(s.x - cx, s.z - cz); if (d > wd) { wd = d; w = s; } } bd = Math.min(bd, wd - 6); if (bd < 0) return; best = w; }
    const full = best; best = null; for (const s of L) { if (near.has(s) || s.bad || s.front && s.front.twin || s.hall && Math.abs(s.y - cy) > 4) continue; const x = cx - s.x, z = cz - s.z, d = Math.hypot(x, z); if (d > bd || s.near && d > s.near) continue; const n = fwd(s.h); if (x * n[0] + z * n[1] < -0.5 && (s.kind ? s.kind !== 'easel' : s.q.make !== 'blade')) continue; bd = d; best = s; } if (!best) return; if (full && near.size >= MOST) drop(full); who = best; it = make(best, sheet);
  }
  function update(dt) {
    if (dusk !== level()) tune(); if (!PLACES.lettered || !TOWN || MODE === 'race') return; const inn = SIGNS.halls && SIGNS.halls.length && typeof INSIDE !== 'undefined' && INSIDE.within, sg = inn && (inn.hall || inn.mall) ? SIGNS.halls[0] : TOWN.x.SGN; if (!sg.lit.made) return; if (sg !== sheet) { clear(); sheet = sg; } const cx = -camera.position.x, cz = camera.position.z, cy = camera.position.y - (sg.up || 0); speed = lerp(speed, Math.hypot(cx - last[0], cz - last[1]) / Math.max(dt, 1e-3), 0.1); last = [cx, cz];      // (in the hall of a mall those of the hall: 38_mallsigns.js)
    { const fast = !(typeof AFOOT !== 'undefined' && AFOOT) && speed > (asleep ? WALK * 0.8 : WALK); if (fast !== asleep) { asleep = fast; if (fast) it = who = null; for (const [s, H] of near) { H.visible = !fast; const G = H.children[0]; if (fast && G && G.shown) { G.shown = [false, false]; if (s.quads && !s.off) flat(s, true); } } fresh = true; } }      // (from a car that is driving they are only flat)
    if (!it && (wait -= dt) <= 0) { wait = near.size < 6 ? 0.05 : 0.2; choose(sg.list, cx, cz, cy); if (!sg.hall) for (const s of sg.copies || (sg.copies = sg.list.filter(s => s.front && s.front.twin && s.quads))) { const q = s.front.theirs, there = !!(q && !q.gone && q.G.visible); if (there !== !!s.off) { s.off = there; flat(s, !there); } } }      // (a front made after a real one brings its own name: the flat one goes as long as that is there)
    if ((tick -= dt) <= 0 || fresh) { tick = 0.12; fresh = false; if (!asleep) parts(cx, cy, cz); glowing(sg); }
    if (it) { const t0 = performance.now(); try { do { const r = it.next(); if (r.done) { const g = r.value, s = who, n = fwd(s.h), G = new THREE.Group(); it = who = null; G.add(g); G.matrixAutoUpdate = false; if (s.hall) sheet.place(s, G.matrix); else G.matrix.set(-n[1], 0, n[0], s.x, 0, 1, 0, 0, n[0], 0, n[1], s.z, 0, 0, 0, 1); (sheet.world || TOWN.world).add(G); G.updateMatrixWorld(true); near.set(s, G); fresh = true; break; } } while (performance.now() - t0 < 0.7); } catch (e) { console.error('sign', who && (who.q ? who.q.text : who.kind), e); if (who) who.bad = 1; it = who = null; } }
  }
  const level = () => sheet && sheet.hall ? 0.99 : NIGHT.level;      // (in a hall they are lit all day)
  function tune() { const k = dusk = level(); G2.uSignL.value = k >= 1 ? 1 : k > 0.9 ? 0.75 : k > 0 ? 0.45 : 0; G2.uSignT.value = k >= 1 ? 1 : k > 0 ? 0.8 : 0.34; fresh = true; for (const G of near.values()) { G.traverse(m => { if (m.material && m.material.lamp) m.material.emissiveIntensity = G2.uSignL.value * m.material.lamp; }); } }
  // the lettering of the places comes with the page, but after the game: when it is there, the flat signs that had to wait for it are written (SGN.again, 40_buildings.js)
  if (!TEST.nogate) {
    const come = () => Promise.all(Object.keys(SIGNS.FACE).map(k => PRINT.load(k).catch(() => { }))).then(() => { PLACES.lettered = true; for (const id in TOWNS) TOWNS[id].x.SGN.again(); });
    TOWN_MADE.push(T => T.x.SGN.again()); setTimeout(come);
  }
  // the shaders are asked for with those of the streets, behind the loading screen
  if (POST.on && !TEST.nogate) { const g = new THREE.Group(), B = new Work(), T = new Light(); B.box(0, 0, 0, 0.1, 0.1, 0.1, 0, C(0xffffff)); const m = new THREE.Mesh(B.geom(), solid()); m.castShadow = m.receiveShadow = true; g.add(m); T.quad(0, 0, 0.1, 0.1, 0, C(0xffffff), 1, () => [[0, 0, 0], [0, 0, 0, 0]]); T.mesh({ tex: texFrom(mkCanvas(4, 4)) }, g); g.visible = false; scene.add(g); }
  return { update, make, tube, forget() { cut.clear(); tubes.clear(); plates.clear(); }, clear, leave(sg) { if (sheet === sg) { clear(); sheet = null; } }, near, tune, parts, letter, bones, trace, thin, set: v => { on = v; if (!v) clear(); }, state: () => ({ near: near.size, cut: cut.size, building: !!it, asleep, speed: +speed.toFixed(1) }) };
})();
