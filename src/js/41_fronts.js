// =====================================================================================
// The fronts of this town's places, standing in the street: each is made in a space of its own (38_frontkit.js) and laid into one batch with all others in its square of the map, so that a street of them costs very few draw calls:
//   S  what gives them their shape, their lamps too, in squares of 200 m, seen from afar; and of all that, only what hangs out over the sidewalk throws a shadow (a stand-in for the shadow maps)
//   N  within 40 m: the glass of canopies, wires, the light that lamps throw
//   F  the small things, within 45 m and only for somebody on foot or in a car that hardly moves: nobody else can see them
// None of it is made while the town is being built. It comes when the town is on screen, the nearest first, a few fronts a picture (step), and goes again when one has left it behind. The door is in there too, shut. When a room
// opens behind it (87_inside_front.js) its triangles are blanked and a door that moves takes its place:
//   o.leaf(on)      the shut door of an opening, there or not
// =====================================================================================
const FRONTS = (() => {
  const sets = { S: [200, new Map()], N: [100, new Map()], F: [64, new Map()] }, ball = new THREE.SphereGeometry(1, 7, 5), disc = new THREE.CircleGeometry(1, 12); let tris = 0; const made = [];
  // what a batch is made of, the way the graphics card wants it: places in meters, the rest in small whole numbers
  class Part {
    constructor() { this.n = 0; this.t = 0; this.L = []; }
    add(P, o, over) { if (P.p.length) { this.L.push([P, o, over, this.t]); this.n += P.p.length / 3; this.t += P.i.length; } }
    // over: [from, to] in the list of triangles: what hangs out over the sidewalk. shade(): these alone, for the shadow maps, out of the same corners
    shade(g) { const L = this.L.filter(q => q[2] && q[2][1] > q[2][0]), n = L.reduce((s, q) => s + q[2][1] - q[2][0], 0), I = g.index.array, ix = new I.constructor(n); if (!n) return null; let j = 0, lo = [1e9, 1e9, 1e9], hi = [-1e9, -1e9, -1e9]; const P = g.attributes.position.array; for (const q of L) { const s = I.subarray(q[3] + q[2][0], q[3] + q[2][1]); ix.set(s, j); j += s.length; for (const i of s) for (let k = 0; k < 3; k++) { const v = P[i * 3 + k]; if (v < lo[k]) lo[k] = v; if (v > hi[k]) hi[k] = v; } }
      const h = new THREE.BufferGeometry(); h.setAttribute('position', g.attributes.position); h.setIndex(new THREE.BufferAttribute(ix, 1)); h.boundingBox = new THREE.Box3(new THREE.Vector3(...lo), new THREE.Vector3(...hi)); h.boundingSphere = h.boundingBox.getBoundingSphere(new THREE.Sphere()); return h; }
    // all of it as one shape, a front at a time (long rows of shops come to 50,000 corners)
    *geom() {
      const n = this.n, pos = new Float32Array(n * 3), nor = new Int8Array(n * 4), col = new Uint16Array(n * 4), mt = new Uint8Array(n * 4), ix = n < 65536 ? new Uint16Array(this.t) : new Uint32Array(this.t); let v = 0, t = 0; const lo = [1e9, 1e9, 1e9], hi = [-1e9, -1e9, -1e9];
      for (const [P, o] of this.L) {
        const h = o.h * D2R, s = Math.sin(h), k = Math.cos(h), W = FRONTKIT.WALL, p = P.p.a, q = P.n.a, c = P.c.a, m = new Uint8Array(P.m.a.buffer), N = P.p.length / 3, turned = new Map(), way = h => Math.round(((h / 360 + 0.5) % 1 + 1) % 1 * 254 - 127) || 1, ahead = way(o.h), behind = way(o.h + 180);      // (which way the front and the back of it look, for the strips along its edges)
        for (let i = 0; i < N; i++) {
          const a = i * 3, x = p[a], y = p[a + 1], z = p[a + 2] - W, X = o.x - k * x + s * z, Y = o.up + y, Z = o.z + s * x + k * z, j = (v + i) * 3, e = (v + i) * 4; pos[j] = X; pos[j + 1] = Y; pos[j + 2] = Z; if (X < lo[0]) lo[0] = X; if (Y < lo[1]) lo[1] = Y; if (Z < lo[2]) lo[2] = Z; if (X > hi[0]) hi[0] = X; if (Y > hi[1]) hi[1] = Y; if (Z > hi[2]) hi[2] = Z;
          const u = q[a], w = q[a + 1], d = q[a + 2], l2 = u * u + w * w + d * d, f = l2 < 0.5 ? 127 / Math.sqrt(l2) : 127; nor[e] = (-k * u + s * d) * f; nor[e + 1] = w * f; nor[e + 2] = (s * u + k * d) * f; nor[e + 3] = l2 > 0.5 ? 0 : l2 < 0.3 ? ahead : behind; col[e] = c[a] * 65535; col[e + 1] = c[a + 1] * 65535; col[e + 2] = c[a + 2] * 65535; mt[e] = m[i * 4]; mt[e + 1] = m[i * 4 + 1]; mt[e + 2] = m[i * 4 + 2];
          const g = m[i * 4 + 3]; if (g && m[i * 4] > 31) mt[e + 3] = Math.min(255, g + Math.round(o.up / 0.02)); else if (g) { let w = turned.get(g); if (w === undefined) { const r = (g - 1) / 253 * Math.PI, u = Math.sin(r), d = Math.cos(r); w = 1 + Math.round((((Math.atan2(-k * u + s * d, s * u + k * d) / Math.PI) % 1 + 1) % 1) * 253); turned.set(g, w); } mt[e + 3] = w; }      // (which way the grain runs; on a wall's surface: how high the edge is that the rain comes off, in fiftieths of a meter)
        }
        const I = P.i.a, M = P.i.length; for (let i = 0; i < M; i += 3) { ix[t + i] = v + I[i]; ix[t + i + 1] = v + I[i + 2]; ix[t + i + 2] = v + I[i + 1]; } v += N; t += M; yield;      // (the town is told in mirrored coordinates: every triangle goes round the other way)
      }
      const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(pos, 3)); g.setAttribute('normal', new THREE.BufferAttribute(nor, 4, true)); g.setAttribute('rim', g.attributes.normal); g.setAttribute('color', new THREE.InterleavedBufferAttribute(new THREE.InterleavedBuffer(col, 4), 3, 0, true)); g.setAttribute('mt', new THREE.BufferAttribute(mt, 4)); g.setIndex(new THREE.BufferAttribute(ix, 1));
      g.boundingBox = new THREE.Box3(new THREE.Vector3(...lo), new THREE.Vector3(...hi)); g.boundingSphere = g.boundingBox.getBoundingSphere(new THREE.Sphere()); return g;
    }
  }
  // Papers taped to the glass of the smaller places: a few together, near the door or at the far end, a little crooked. What they say goes with what is sold there
  const TALK = { all: [4, 6, 7, 9, 11, 12, 14, 15, 17], shop: [20, 22, 23, 0, 21, 4, 7], bar: [1, 2, 5, 13, 1, 0], food: [3, 16, 0, 1, 17, 4], cafe: [8, 0, 5, 12, 4, 15], fast: [10, 0, 3, 17] };
  function papers(o, at, n, paper) {
    const q = o.look, K = FRONTKIT.PAPER, r = mulberry(Math.floor(hashStr(o.id + 'papers') * 1e9)); if (!o.poi && q.door.panes[0]) { const D = o.bars.door, c = (D.x0 + D.x1) / 2, y = 1.42, w = 0.085, h = 0.128, z = FRONTKIT.ZC + 0.004; paper.quad(at(c - w, y - h, z), at(c + w, y - h, z), at(c + w, y + h, z), at(c - w, y + h, z), K.at(r() < 0.6 ? 18 : 19), n); }      // (a shop nobody can enter tells its hours on the door; the others have their own: 87_inside_front.js)
    const am = o.poi && o.poi.am || '', fine = q.make === 'glass' || !am && q.make !== 'paint' && q.make !== 'steel'; let dear = o.like && o.like.eat && o.like.eat.dear || 2, m = fine || dear > 2 ? (r() < 0.25 ? 1 : 0) : am ? [0, 1, 1, 2, 3, 4, 6][Math.floor(r() * (dear > 1 ? 5 : 7))] : r() < 0.6 ? 1 + Math.floor(r() * 3) : 0; if (!m || q.lace) return;
    const own = TALK[/bar|pub/.test(am) ? 'bar' : /cafe|ice/.test(am) ? 'cafe' : am === 'fast_food' ? 'fast' : am ? 'food' : 'shop'], used = new Set(), sides = q.side1.flatMap(g => g.panes), main = o.bars.panes.filter(v => v[2] < q.p0 - 0.02), L = (sides.length ? sides : main).filter(v => v[2] - v[0] > 0.34 && v[1] < 1.45 && v[3] > 1.45).sort((a, b) => Math.abs(a[0] - q.p0) - Math.abs(b[0] - q.p0)); if (!L.length) return;
    const v = r() < 0.6 ? L[0] : L[L.length - 1], left = r() < 0.5, w0 = 0.215, room = Math.max(1, Math.min(3, Math.floor((v[2] - v[0] - 0.08) / (w0 + 0.03)))), y1 = Math.min(v[3] - 0.05, 1.70 + 0.16 * r()); let x = 0, y = y1, col = 0, low = y1;
    while (m-- > 0) { let i, tries = 0; do i = r() < 0.6 ? own[Math.floor(r() * own.length)] : TALK.all[Math.floor(r() * TALK.all.length)]; while (used.has(i) && ++tries < 9); if (used.has(i)) break; used.add(i); const w = w0 * (r() < 0.25 && !col ? 1.22 : 1), h = w / K.w; if (col >= room || x + w > v[2] - v[0] - 0.08) { col = 0; x = 0; y = low - 0.03; } if (y - h < v[1] + 0.04) break; const c = (left ? v[0] + 0.05 + x + w / 2 : v[2] - 0.05 - x - w / 2), d = y - h / 2 - 0.02 * r(), a = (r() - 0.5) * 0.05, C2 = Math.cos(a), S2 = Math.sin(a), P = (e, f) => at(c + e * w / 2 * C2 - f * h / 2 * S2, d + e * w / 2 * S2 + f * h / 2 * C2, FRONTKIT.ZC + 0.004); paper.quad(P(-1, -1), P(1, -1), P(1, 1), P(-1, 1), K.at(i), n); x += w + 0.03; low = Math.min(low, y - h); col++; }
  }
  // From the plan of a front (x to the right, y up, z toward the street) to the town
  const placer = o => { const h = o.h * D2R, s = Math.sin(h), k = Math.cos(h); return (x, y, z) => [o.x - k * x + s * (z - FRONTKIT.WALL), o.up + y, o.z + s * x + k * (z - FRONTKIT.WALL)]; }, facing_ = o => [Math.sin(o.h * D2R), 0, Math.cos(o.h * D2R)];
  // While the town is being built: only which fronts stand in which square
  function place(list) {
    for (const o of list) {
      if (!o.look) continue; const w = Math.max(-o.span[0], o.span[1]), L = []; for (const k in sets) { const [W, by] = sets[k], key = Math.floor(o.x / W) + ',' + Math.floor(o.z / W), c = by.get(key) || by.set(key, { k, list: [], doors: [], x0: 1e9, z0: 1e9, x1: -1e9, z1: -1e9, made: [], main: null, on: 0, job: null }).get(key); c.list.push(o); c.x0 = Math.min(c.x0, o.x - w); c.x1 = Math.max(c.x1, o.x + w); c.z0 = Math.min(c.z0, o.z - w); c.z1 = Math.max(c.z1, o.z + w); if (k !== 'N') L.push(c); }
      o.leaf = on => { o.ajar = !on; for (const c of L) shut(c, o, on); }; if (o.look.boxes || o.look.ivy) grow(o);
    }
  }
  // What grows on a front, for the gardener (50_props.js): boxes of flowers under its windows, ivy on its wall
  const green = []; function grow(o) {
    const q = o.look, B = typeof FLORA !== 'undefined' && FLORA.by || {}, r = mulberry(Math.floor(hashStr(o.id + 'grow') * 1e9)), at = placer(o), put = (k, x, y, z, s = 1, w = 1) => { const p = at(x, y, z), c = col(FLORA.GREEN[3][Math.floor(r() * FLORA.GREEN[3].length)]); green.push({ x: p[0], z: p[2], k: B[k], c: FLORA.tintOf ? FLORA.tintOf(B[k], c) : c, m: mtx(p[0], p[1], p[2], o.h * D2R, w * s, s, s) }); };
    if (q.boxes && B.box !== undefined) for (const [a, b] of [[o.room.front.glass[0], q.p0 - 0.15], ...o.wings]) { const L = b - a - 0.24, n = Math.round(L); if (n > 0 && L > 0.8) for (let i = 0; i < n; i++) put('box', a + 0.12 + L * (i + 0.5) / n, q.sill - 0.24, FRONTKIT.WALL + 0.005, 1, L / n); }
    if (q.ivy && B.ivy !== undefined) { const holes = [[o.room.front.glass[0], o.room.front.glass[1]], ...o.wings].map(v => [v[0] - 0.1, v[1] + 0.1]), top = q.gf + 1.2 * q.ivy; for (let x = o.span[0] - 0.4; x < o.span[1] + 0.4; x += 0.72) for (let y = -0.05; y < top; y += 0.74) { const X = x + 0.2 * r(), Y = y + 0.15 * r(), f = 1 - Math.max(0, y - top * 0.55) / top; if (r() > 0.55 * f + 0.35 * q.ivy || Y < o.cut[2] - o.up - 0.15 && holes.some(v => X > v[0] - 0.42 && X < v[1] + 0.42) || q.upper && Y < q.top + q.upper + 0.1 && X > o.span[0] + 0.3 && X < o.span[1] - 0.3) continue; put('ivy', X, Y, FRONTKIT.WALL + 0.02, 0.9 + 0.3 * r()); } }
  }
  // Panes of canopies, wires, and the light that lamps on a front throw on the wall beside them and on the ground after dark: from the plan of one front into the batches of its square
  function lights(o, G, X, { see, wire, shine }) {
    const at = placer(o), nw = facing_(o);
    if (G.p.length) { const P = G.p.a, I = G.i.a, C3 = G.c.a, V = i => at(P[i * 3], P[i * 3 + 1], P[i * 3 + 2]); for (let i = 0; i < G.i.length; i += 6) see.quad(V(I[i]), V(I[i + 1]), V(I[i + 2]), V(I[i + 5] === I[i + 2] ? I[i + 4] : I[i + 5]), new THREE.Color(C3[I[i] * 3], C3[I[i] * 3 + 1], C3[I[i] * 3 + 2])); }
    for (const [L, r] of X.wire) wire.wire(L.map(q => at(...q)), r, WIRE, 3, 0.2);
    // a lamp on a wall lights the ground before it as well
    const wall = FRONTKIT.WALL + 0.052, ground = (o.up > 0.1 ? CURB : 0) - o.up + 0.008, up = (x, y0, y1, w, uv) => shine.quad(at(x - w, y0, wall), at(x + w, y0, wall), at(x + w, y1, wall), at(x - w, y1, wall), uv, nw), pool = (x, z, r) => shine.quadUp(at(x - r, ground, z + r), at(x + r, ground, z + r), at(x + r, ground, z - r), at(x - r, ground, z - r), [0.502, 0, 0.998, 1]);
    for (const [x, y, z, r, kind, tall] of X.glow) { if (z < 0.5) { if (kind === 0) { up(x, y - 1.7, y + 0.02, 0.62, [0.004, 0, 0.496, 1]); pool(x, z + 0.25, 0.7); } else if (kind === 2) up(x, y + 1.1, y - 0.02, 0.5, [0.004, 0, 0.496, 1]); else if (kind === 1 || kind === 3) { up(x, y - 1.0 + (tall || 0) / 2, y + 1.0 + (tall || 0) / 2, 1.0, [0.502, 0, 0.998, 1]); pool(x, z + 0.4, 0.9); } } else if (kind === 0) pool(x, z, 1.25); }
    // the swan-neck lamps over its name (40_buildings.js) light the board and the wall round it
    const S = o.sign; if (S && S.lamps) { const z = FRONTKIT.WALL + S.push + 0.012, m = (S.x - o.x) * o.dx + (S.z - o.z) * o.dz; for (const [e, y] of S.lamps) { const x = m + e, t = y - o.up + 0.05; shine.quad(at(x - 0.95, t - 1.7, z), at(x + 0.95, t - 1.7, z), at(x + 0.95, t, z), at(x - 0.95, t, z), [0.004, 0, 0.496, 1], nw); } }
  }
  // What glows, made of the kind that is its own light after dark (solidMat): discs that shine down or up, bulbs, upright glasses
  function glow(X, S) { S.as('lamp'); for (const [x, y, z, r, kind, tall] of X.glow) if (kind === 0 || kind === 2) S.add(disc, new THREE.Matrix4().makeRotationX(kind ? -Math.PI / 2 : Math.PI / 2).scale(new THREE.Vector3(r, r, r)).setPosition(x, y, z), WARM); else if (kind === 1) S.add(ball, new THREE.Matrix4().makeScale(r, r, r).setPosition(x, y, z), WARM); else S.cyl(x, y, z, r, tall, WARM); }
  // The three passes over the fronts of one square (step gives each its time). First: as they are seen from afar
  const PASS = {
    *S(c) {
      const { NONE } = FRONTKIT, P = new Part(); for (const o of c.list) {
        const S = new PB('paint'), D1 = new PB('paint'), X = { see: new PB('glass'), wire: [], glow: [], over: null }, f = o.room.front, [p, e] = f.door; FRONTKIT.front(o, S, NONE, X); glow(X, S); if (o.look.two) { const L = FRONTKIT.leaf(o, S, NONE, o.look.p0, true); if (!o.look.fixed) { o.look.fixed = 1; o.bars.panes.push(...L); } } FRONTKIT.leaf(o, D1, NONE, f.hinge !== 'l' ? e : p); P.add(S, o, X.over); c.doors.push([o, P.t, D1.i.length]); P.add(D1, o); yield;
      }
      const g = yield* P.geom(), h = P.shade(g); c.main = show(c, g, mat, { far: 330 }); if (h) { const m = show(c, h, SHADE_ONLY, { far: 330 }); m.castShadow = true; SQ.parts[SQ.parts.length - 1].cast = true; } tris += P.t / 3;
    },
    // Then what only somebody near by can see of them: the glass of canopies, wires, the light of lamps on wall and walk
    *N(c) {
      const { NONE } = FRONTKIT, B = { see: new PB('glass'), wire: new PB('wire'), shine: new QB() }; for (const o of c.list) { const X = { see: new PB('glass'), wire: [], glow: [] }; FRONTKIT.front(o, NONE, NONE, X); lights(o, X.see, X, B); yield; }
      const M = lit(); if (B.see.p.length) show(c, B.see.geom(true), M.see, { far: 40 }); if (B.wire.p.length) show(c, B.wire.geom(true), M.wire, { far: 40, order: 1 }); if (B.shine.count) show(c, B.shine.geom(), M.shine, { far: 40, order: 2, dark: 1 });
    },
    // And the small things on them: beads of rubber, hinges, handles, seams, weeds, the papers on the glass, the dirt at the foot of the wall
    *F(c) {
      const { NONE } = FRONTKIT, P = new Part(), paper = new QB(), dirt = new QB(); for (const o of c.list) {
        const F = new PB('paint'), D1 = new PB('paint'), f = o.room.front, [p, e] = f.door, at = placer(o); FRONTKIT.front(o, NONE, F, deaf()); if (o.look.two) FRONTKIT.leaf(o, NONE, F, o.look.p0, true); FRONTKIT.leaf(o, NONE, D1, f.hinge !== 'l' ? e : p); papers(o, at, facing_(o), paper);
        P.add(F, o); c.doors.push([o, P.t, D1.i.length]); P.add(D1, o); const g = (o.up > 0.1 ? CURB : 0) - o.up + 0.004, W = FRONTKIT.WALL, [x0, x1] = o.span, w = 0.62, u = hashStr(o.id + 'grime'); for (const [a, b, m] of [[x0 - 0.1, o.look.p0, 1], [o.look.p0, e, 0.4], [e, x1 + 0.1, 1]]) dirt.quadUp(at(a, g, W + w * m), at(b, g, W + w * m), at(b, g, W), at(a, g, W), [u + a / 4, 0, u + b / 4, 1]), dirt.quadUp(at(a, g, W), at(b, g, W), at(b, g, W - 0.11), at(a, g, W - 0.11), [u + a / 4, m > 0.5 ? 0.985 : 0.90, u + b / 4, m > 0.5 ? 0.995 : 0.94]);      // (the second: what lies in front of a window's foot, which stands back a little)
        yield;
      }
      for (const q of [FRONTKIT.PAPER, FRONTKIT.GRIME]) yield* q.bits(); if (!small_) for (const t of [FRONTKIT.PAPER.tex, FRONTKIT.GRIME()]) { renderer.initTexture(t); yield; }      // (their pictures, a piece at a time, the first time)
      const M = smalls(); if (P.n) c.main = show(c, yield* P.geom(), mat, { far: 45 }); if (paper.count) show(c, paper.geom(), M.paper, { far: 45 }); if (dirt.count) show(c, dirt.geom(), M.dirt, { far: 45, order: 1 });
    }
  };
  const deaf = () => { const n = { push() { } }; return { see: FRONTKIT.NONE, wire: n, glow: n }; };
  // (none of it is sorted into the picture that shiny things mirror, 21_around.js, but the whole fronts themselves)
  function show(c, g, m, o) { if (!g.boundingBox) { g.computeBoundingBox(); g.computeBoundingSphere(); } const q = new THREE.Mesh(g, m); q.receiveShadow = !o.dark; q.castShadow = false; q.renderOrder = o.order || 0; if (m !== mat || c.k !== 'S') q.userData.around = 1; world.add(q); SQ.part(q, c.k === 'F' && !slow ? -1e9 : o.far); made.push(q); c.made.push(q); return q; }
  function away(c) { for (const m of c.made) { world.remove(m); m.geometry.dispose(); let i = made.indexOf(m); if (i >= 0) made.splice(i, 1); i = SQ.parts.findIndex(q => q.m === m); if (i >= 0) SQ.parts.splice(i, 1); } c.made = []; c.doors = []; c.main = null; c.on = 0; }
  // what panes, wires, papers, dirt and the light of lamps are made of
  let small_ = null, light_ = null; function smalls() {
    if (small_) return small_; const paper = std({ map: FRONTKIT.PAPER.tex, emissiveMap: FRONTKIT.PAPER.tex, emissive: 0xffffff, emissiveIntensity: 0, roughness: 0.85, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 }), lit = t => { paper.emissiveIntensity = t.night >= 1 ? 0.16 : t.night > 0 ? 0.07 : 0; }; NIGHT.hooks.push(lit); lit(TOD);      // (after dark the light of the room comes through them a little)
    return small_ = { paper, dirt: std({ map: FRONTKIT.GRIME(), transparent: true, depthWrite: false, roughness: 0.95, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2, blending: THREE.CustomBlending, blendEquation: THREE.AddEquation, blendSrc: THREE.SrcAlphaFactor, blendDst: THREE.OneMinusSrcAlphaFactor, blendSrcAlpha: THREE.ZeroFactor, blendDstAlpha: THREE.OneFactor }) };
  }
  function lit() {
    if (light_) return light_;
    // (light on a wall makes what is there brighter, boards, bricks and all: it is multiplied in, not laid over like a fog)
    const shine = new THREE.MeshBasicMaterial({ ...ADDED, blendSrc: THREE.DstColorFactor, color: 0x000000, polygonOffset: true, polygonOffsetFactor: -3, polygonOffsetUnits: -3 }), glare = t => { const n = t.night; if (n > 0 && !shine.map) { shine.map = FRONTKIT.SHINE(); shine.needsUpdate = true; } shine.color.setRGB(1.0, 0.70, 0.40).multiplyScalar(n >= 1 ? 9 : n > 0 ? 1.2 : 0); shine.visible = n > 0; }; NIGHT.hooks.push(glare); glare(TOD);      // (its picture is only made when it gets dark for the first time)
    return light_ = { shine, see: solidMat({ see: true }), wire: wireMat() };
  }
  // Called before every picture of the town: makes what is wanted next, the nearest first, and no more of it in one go than a picture has time for; more where the player has just been put down. rush: all of it now
  const eye = [NaN, NaN], off = c => Math.hypot(Math.max(c.x0 - eye[0], 0, eye[0] - c.x1), Math.max(c.z0 - eye[1], 0, eye[1] - c.z1)), HOW = { S: [330, 60, 0, 320], N: [40, 36, 12, 160], F: [45, 36, 25, 160] };      // HOW: seen up to (m), made that much sooner, after what is farther off by less than this, let go of so much farther off
  let all = null, idle = 0, slow = true; const walks = () => typeof AFOOT === 'undefined' || AFOOT || !!TEST.eye || Math.abs(P.v) < (slow ? 4 : 3);      // (below some 12 km/h)
  function step(cam, rush) {
    if (!all) return; const x = -cam.position.x, z = cam.position.z, put = !(Math.hypot(x - eye[0], z - eye[1]) < 60), w = !!rush || walks(); if (w !== slow) { slow = w; idle = 0; for (const c of all) if (c.k === 'F' && c.on) for (const p of SQ.parts) if (c.made.includes(p.m)) p.far = w ? HOW.F[0] : -1e9; }
    if (!put && !rush && idle > 0) { idle--; return; } eye[0] = x; eye[1] = z; const K = [0.45, 0.6, 0.75, 0.9, 1][clamp(POST.Q.level, 0, 4)], t0 = performance.now(), test = !!window.TEST && !!(TEST.hide || TEST.eye), most = test ? 150 : put ? 30 : 3; for (; ;) {
      let c = null, best = 1e9; for (const q of all) { const d = off(q), [r, m, l, g] = HOW[q.k]; if (q.on) { if (d > r * K + g) away(q); } else if (d < r * K + m && d + l < best && (slow || q.k !== 'F')) { best = d + l; c = q; } }
      if (!c) { idle = test ? 0 : 12; return; } if (!c.job) { c.doors = []; c.job = PASS[c.k](c); } try { while (!c.job.next().done) if (!rush && performance.now() - t0 > most) return; } catch (e) { console.error('Fronts at ' + Math.round(c.x0) + ', ' + Math.round(c.z0), e); } c.job = null; c.on = 1; for (const o of c.list) { o['_' + c.k] = null; if (o.ajar) shut(c, o, false); } if (!rush && performance.now() - t0 > most) return;
    }
  }
  // the shut door of one front, taken out of its mesh or put back
  function shut(c, o, on) { const I = c.main && c.main.geometry.index, k = '_' + c.k; if (I) for (const [q, a, n] of c.doors) { if (q !== o || !n) continue; const keep = o[k]; if (on === !keep) continue; if (on) { I.array.set(keep, a); o[k] = null; } else { o[k] = I.array.slice(a, a + n); I.array.fill(I.array[a], a, a + n); } const R = I.updateRange, e = Math.max(a + n, R.count < 0 ? 0 : R.offset + R.count); R.offset = R.count < 0 ? a : Math.min(a, R.offset); R.count = e - R.offset; I.needsUpdate = true; } }
  const WIRE = col(0x141516), WARM = col(0xffe0b0);
  function start() {
    all = Object.values(sets).flatMap(q => [...q[1].values()]);
    const was = SQ.update; SQ.update = function (cam, ...a) { step(cam); return was.call(this, cam, ...a); }; SQ.rush = cam => step(cam, true);      // (rush, for tests: everything near by at once)
  }
  const mat = solidMat(); return { place, start, made, step, green, SQ, get tris() { return tris; } };
})();
FRONTS.place([...OPENINGS, ...NAMELESS]); FRONTS.start();
