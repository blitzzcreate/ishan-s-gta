// =====================================================================================
// The fronts of this town's places, standing in the street: each is made in a space of its own (38_frontkit.js) and laid into one batch with all others in its square of the map, so that a street of them costs two draw calls: what gives
// them their shape, seen from afar, and the small things on them, near by. The door is in there too, shut. When a room opens behind it (87_inside_front.js) its triangles are blanked and a door that moves takes its place:
//   o.leaf(on)      the shut door of an opening, there or not
// =====================================================================================
const FRONTS = (() => {
  // What gathers where a wall meets the sidewalk: soot and old rain, darkest in the corner, with tongues that reach out over the slabs; less where feet pass, before the door. One strip along each front, all of one picture
  const GRIME = (() => {
    const c = mkCanvas(1024, 128), g = c.getContext('2d'), r = mulberry(77), d = g.createImageData(1024, 128), N = 96, a = Array.from({ length: N + 1 }, () => r()), b = Array.from({ length: 65 }, () => r()), at = (L, x) => { const i = Math.floor(x), f = x - i, n = L.length - 1, s = f * f * (3 - 2 * f); return lerp(L[i % n], L[(i + 1) % n], s); };
    for (let x = 0; x < 1024; x++) { const reach = 0.24 + 0.50 * at(a, x / 1024 * N) * at(b, x / 1024 * 64) + 0.12 * at(b, x / 1024 * 16); for (let y = 0; y < 128; y++) { const v = y / 128, k = (x + y * 1024) * 4, n = 0.78 + 0.44 * r(), s = Math.exp(-v * 11) * 0.60 + clamp(1 - v / reach, 0, 1) ** 1.3 * 0.62; d.data[k] = 34; d.data[k + 1] = 29; d.data[k + 2] = 23; d.data[k + 3] = 255 * clamp(s * n, 0, 0.8); } } g.putImageData(d, 0, 0); return c;
  })(), dirt = new QB();
  // The light that lamps on a front throw on the wall beside them and on the ground below, after dark: laid over both as light added to what is there. Left half of the picture: the scallop a shaded lamp draws on a wall; right half: a pool
  const SHINE = (() => {
    const c = mkCanvas(256, 128), g = c.getContext('2d'), d = g.createImageData(256, 128); for (let y = 0; y < 128; y++) for (let x = 0; x < 256; x++) { const k = (x + y * 256) * 4; let v; if (x < 128) { const u = (x - 63.5) / 64, h = (y + 0.5) / 128, w = 0.10 + 0.62 * Math.pow(h, 0.62); v = clamp(1 - Math.abs(u) / w, 0, 1); v = v * v * (3 - 2 * v) * Math.exp(-h * 2.6) * clamp(h * 30, 0, 1) * (1 - h) * 1.25; } else { const q = Math.hypot(x - 191.5, y - 63.5) / 63; v = clamp(1 - q, 0, 1); v = v * v * (0.55 + 0.45 * v); } d.data[k] = d.data[k + 1] = d.data[k + 2] = 255 * clamp(v, 0, 1); d.data[k + 3] = 255; } g.putImageData(d, 0, 0); return c;
  })(), shine = new QB();
  const CELL = 56, cells = new Map(), T4 = new Float32Array(3), ball = new THREE.SphereGeometry(1, 7, 5), disc = new THREE.CircleGeometry(1, 12); let tris = 0; const made = [];
  // what a batch is made of, the way the graphics card wants it: places in meters, the rest in small whole numbers
  class Part {
    constructor() { this.n = 0; this.t = 0; this.L = []; }
    add(P, o, tag) { if (P.p.length) { this.L.push([P, o, tag, this.t]); this.n += P.p.length / 3; this.t += P.i.length; } }
    geom() {
      const n = this.n, pos = new Float32Array(n * 3), nor = new Int8Array(n * 4), col = new Uint16Array(n * 4), mt = new Uint8Array(n * 4), ix = n < 65536 ? new Uint16Array(this.t) : new Uint32Array(this.t); let v = 0, t = 0; const lo = [1e9, 1e9, 1e9], hi = [-1e9, -1e9, -1e9];
      for (const [P, o] of this.L) {
        const h = o.h * D2R, s = Math.sin(h), k = Math.cos(h), W = FRONTKIT.WALL, p = P.p.a, q = P.n.a, c = P.c.a, m = new Uint8Array(P.m.a.buffer), N = P.p.length / 3, turned = new Map();
        for (let i = 0; i < N; i++) {
          const a = i * 3, x = p[a], y = p[a + 1], z = p[a + 2] - W, X = o.x - k * x + s * z, Y = o.up + y, Z = o.z + s * x + k * z, j = (v + i) * 3, e = (v + i) * 4; pos[j] = X; pos[j + 1] = Y; pos[j + 2] = Z; if (X < lo[0]) lo[0] = X; if (Y < lo[1]) lo[1] = Y; if (Z < lo[2]) lo[2] = Z; if (X > hi[0]) hi[0] = X; if (Y > hi[1]) hi[1] = Y; if (Z > hi[2]) hi[2] = Z;
          nor[e] = (-k * q[a] + s * q[a + 2]) * 127; nor[e + 1] = q[a + 1] * 127; nor[e + 2] = (s * q[a] + k * q[a + 2]) * 127; col[e] = c[a] * 65535; col[e + 1] = c[a + 1] * 65535; col[e + 2] = c[a + 2] * 65535; mt[e] = m[i * 4]; mt[e + 1] = m[i * 4 + 1]; mt[e + 2] = m[i * 4 + 2];
          const g = m[i * 4 + 3]; if (g && m[i * 4] > 31) mt[e + 3] = Math.min(255, g + Math.round(o.up / 0.02)); else if (g) { let w = turned.get(g); if (w === undefined) { const r = (g - 1) / 253 * Math.PI, u = Math.sin(r), d = Math.cos(r); w = 1 + Math.round((((Math.atan2(-k * u + s * d, s * u + k * d) / Math.PI) % 1 + 1) % 1) * 253); turned.set(g, w); } mt[e + 3] = w; }      // (which way the grain runs; on a wall's surface: how high the edge is that the rain comes off, in fiftieths of a meter)
        }
        const I = P.i.a, M = P.i.length; for (let i = 0; i < M; i += 3) { ix[t + i] = v + I[i]; ix[t + i + 1] = v + I[i + 2]; ix[t + i + 2] = v + I[i + 1]; } v += N; t += M;      // (the town is told in mirrored coordinates: every triangle goes round the other way)
      }
      const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(pos, 3)); g.setAttribute('normal', new THREE.BufferAttribute(nor, 4, true)); g.setAttribute('color', new THREE.InterleavedBufferAttribute(new THREE.InterleavedBuffer(col, 4), 3, 0, true)); g.setAttribute('mt', new THREE.BufferAttribute(mt, 4)); g.setIndex(new THREE.BufferAttribute(ix, 1));
      g.boundingBox = new THREE.Box3(new THREE.Vector3(...lo), new THREE.Vector3(...hi)); g.boundingSphere = g.boundingBox.getBoundingSphere(new THREE.Sphere()); return g;
    }
  }
  function* build(list) {
    for (const o of list) {
      if (!o.look) continue; if (long()) yield; const S = new PB('paint'), F = new PB('paint'), DS1 = new PB('paint'), DF = new PB('paint'), G = new PB('glass'), X = { see: G, wire: [], glow: [] }, f = o.room.front, [p, e] = f.door; try { FRONTKIT.front(o, S, F, X); if (o.look.two) o.bars.panes.push(...FRONTKIT.leaf(o, S, F, o.look.p0, true)); FRONTKIT.leaf(o, DS1, DF, f.hinge !== 'l' ? e : p); } catch (x) { console.error('The front of ' + o.id, x); continue; }
      const key = Math.floor(o.x / CELL) + ',' + Math.floor(o.z / CELL), c = cells.get(key) || cells.set(key, { S: new Part(), F: new Part(), doors: [] }).get(key); c.S.add(S, o); c.F.add(F, o); const d = { o, at: [] }; for (const [K, P] of [['S', DS1], ['F', DF]]) { d.at.push([K, c[K].t, P.i.length]); c[K].add(P, o); } c.doors.push(d); tris += (S.i.length + F.i.length + DS1.i.length + DF.i.length) / 3;
      { const y = -o.up + (o.up > 0.1 ? CURB : 0) + 0.004, W1 = FRONTKIT.WALL, h1 = o.h * D2R, s1 = Math.sin(h1), k1 = Math.cos(h1), q = (x, z) => [o.x - k1 * x + s1 * (z - W1), o.up + y, o.z + s1 * x + k1 * (z - W1)], [x0, x1] = o.span, d0 = o.look.p0, d1 = e, w = 0.62, u = hashStr(o.id + 'grime'); for (const [a, b, m] of [[x0 - 0.1, d0, 1], [d0, d1, 0.4], [d1, x1 + 0.1, 1]]) dirt.quadUp(q(a, W1 + w * m), q(b, W1 + w * m), q(b, W1), q(a, W1), [u + a / 4, 0, u + b / 4, 1]); }
      const h = o.h * D2R, s = Math.sin(h), k = Math.cos(h), at = (x, y, z) => [o.x - k * x + s * (z - FRONTKIT.WALL), o.up + y, o.z + s * x + k * (z - FRONTKIT.WALL)];
      if (G.p.length) { SEE.as('glass'); const P = G.p.a, I = G.i.a, C3 = G.c.a, V = i => at(P[i * 3], P[i * 3 + 1], P[i * 3 + 2]); for (let i = 0; i < G.i.length; i += 6) SEE.quad(V(I[i]), V(I[i + 1]), V(I[i + 2]), V(I[i + 5] === I[i + 2] ? I[i + 4] : I[i + 5]), new THREE.Color(C3[I[i] * 3], C3[I[i] * 3 + 1], C3[I[i] * 3 + 2])); }
      for (const [L, r] of X.wire) THREAD.wire(L.map(q => at(...q)), r, WIRE, 3, 0.2);
      // what glows: discs that shine down or up, bulbs, upright glasses. A lamp on a wall lights the ground before it as well
      const wall = FRONTKIT.WALL + 0.052, ground = (o.up > 0.1 ? CURB : 0) - o.up + 0.008, nw = [s, 0, k], up = (x, y0, y1, w, uv) => shine.quad(at(x - w, y0, wall), at(x + w, y0, wall), at(x + w, y1, wall), at(x - w, y1, wall), uv, nw), pool = (x, z, r) => shine.quadUp(at(x - r, ground, z + r), at(x + r, ground, z + r), at(x + r, ground, z - r), at(x - r, ground, z - r), [0.502, 0, 0.998, 1]);
      for (const [x, y, z, r, kind, tall] of X.glow) { if (z < 0.5) { if (kind === 0) { up(x, y - 1.7, y + 0.02, 0.62, [0.004, 0, 0.496, 1]); pool(x, z + 0.25, 0.7); } else if (kind === 2) up(x, y + 1.1, y - 0.02, 0.5, [0.004, 0, 0.496, 1]); else if (kind === 1 || kind === 3) { up(x, y - 1.0 + (tall || 0) / 2, y + 1.0 + (tall || 0) / 2, 1.0, [0.502, 0, 0.998, 1]); pool(x, z + 0.4, 0.9); } } else if (kind === 0) pool(x, z, 1.25); const q = at(x, y, z); if (kind === 0 || kind === 2) { const m = new THREE.Matrix4().makeRotationX(kind ? -Math.PI / 2 : Math.PI / 2).scale(new THREE.Vector3(r, r, r)).setPosition(q[0], q[1], q[2]); GLOW.add(disc, m, WARM); } else if (kind === 1) GLOW.add(ball, new THREE.Matrix4().makeScale(r, r, r).setPosition(q[0], q[1], q[2]), WARM); else GLOW.cyl(q[0], q[1], q[2], r, tall, WARM); }
    }
  }
  const WIRE = col(0x141516), WARM = col(0xffe0b0);
  let grimeMat = null; function mesh() {
    if (shine.count) { const m = new THREE.MeshBasicMaterial({ ...ADDED, map: texFrom(SHINE), color: 0x000000, polygonOffset: true, polygonOffsetFactor: -3, polygonOffsetUnits: -3 }), q = shine.mesh(m, { sq: SQ, cell: 96, far: 150, cast: false, receive: false, order: 2 }); NIGHT.hooks.push(t => { const n = t.night; m.color.setRGB(1.0, 0.70, 0.40).multiplyScalar(n >= 1 ? 0.30 : n > 0 ? 0.13 : 0); m.visible = n > 0; }); }
    if (dirt.count) dirt.mesh(grimeMat, { sq: SQ, cell: 96, far: 90, cast: false, order: 1 });
    for (const c of cells.values()) {
      const M = {}; for (const [k, far] of [['S', 330], ['F', 60]]) { if (!c[k].n) continue; const g = c[k].geom(), m = new THREE.Mesh(g, mat); m.castShadow = m.receiveShadow = true; if (k === 'F') SMALL.push(m); world.add(m); SQ.part(m, far); M[k] = m; made.push(m); }
      for (const { o, at } of c.doors) o.leaf = on => { for (const [k, a, n] of at) { const I = M[k] && M[k].geometry.index; if (!I || !n) continue; const keep = o['_' + k]; if (on === !keep) continue; if (on) { I.array.set(keep, a); o['_' + k] = null; } else { o['_' + k] = I.array.slice(a, a + n); I.array.fill(I.array[a], a, a + n); } const R = I.updateRange, e = Math.max(a + n, R.count < 0 ? 0 : R.offset + R.count); R.offset = R.count < 0 ? a : Math.min(a, R.offset); R.count = e - R.offset; I.needsUpdate = true; } };
      c.S = c.F = null;
    }
  }
  if (OPENINGS.length) { const m = std({ map: texFrom(GRIME, { repeat: true }), transparent: true, depthWrite: false, roughness: 0.95, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2, blending: THREE.CustomBlending, blendEquation: THREE.AddEquation, blendSrc: THREE.SrcAlphaFactor, blendDst: THREE.OneMinusSrcAlphaFactor, blendSrcAlpha: THREE.ZeroFactor, blendDstAlpha: THREE.OneFactor }); grimeMat = m; } const mat = solidMat(); return { build, mesh, made, get tris() { return tris; } };
})();
yield* FRONTS.build([...OPENINGS, ...NAMELESS]); yield; FRONTS.mesh();
