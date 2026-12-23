// =====================================================================================
// Trees and bushes. The leaves are painted here (twigs of maple and lime, boughs of fir, cherry blossom, rhododendron); each tree has a
// trunk, limbs that reach out to clumps of leaves, and those leaves on small cut-out cards that are lit as one rounded mass, let the sun
// through and stir in the wind. Seen from a block away it is a lighter model of itself, and from farther off a picture of itself, taken
// from eight sides and from two heights when the game starts. Every kind stands on the ground, one unit tall (a bush: about one).
// =====================================================================================
const FLORA = (() => {
  // ----------------------------------------------------------------------------- painted leaves: eight cells of 512, once in color and once as the way each leaf is turned
  const CELL = { maple: 0, lime: 1, fir: 2, cedar: 3, rhodo: 4, blossom: 5, fern: 6, grass: 7 }, K = BAKE;
  const [leafTex, leafNor] = (() => {
    const c = mkCanvas(2048 * K, 1024 * K), cn = mkCanvas(2048 * K, 1024 * K), g = c.getContext('2d'), gn = cn.getContext('2d'), r = mulberry(5150), both = [g, gn];
    const cell = (i, fn) => { for (const q of both) { q.setTransform(K, 0, 0, K, 0, 0); q.save(); q.beginPath(); q.rect((i % 4) * 512, (i >> 2) * 512, 512, 512); q.clip(); q.translate((i % 4) * 512, (i >> 2) * 512); q.lineCap = 'round'; } fn(); for (const q of both) q.restore(); };
    const nrm = (x, y) => { const z = Math.sqrt(Math.max(0.05, 1 - x * x - y * y)); return `rgb(${Math.round(127.5 + 127.5 * x)},${Math.round(127.5 + 127.5 * y)},${Math.round(127.5 + 127.5 * z)})`; }, hsl = (h, s, l) => `hsl(${h},${s}%,${l}%)`;
    const line = (pts, w, col, tilt = 0) => { for (const q of both) { q.strokeStyle = q === g ? col : nrm(tilt, 0.1); q.lineWidth = w; q.beginPath(); q.moveTo(pts[0][0], pts[0][1]); if (pts.length === 3) q.quadraticCurveTo(pts[1][0], pts[1][1], pts[2][0], pts[2][1]); else for (let i = 1; i < pts.length; i++) q.lineTo(pts[i][0], pts[i][1]); q.stroke(); } };
    const LOBE = [[0, 0.65], [27, 0.33], [40, 0.42], [55, 0.60], [70, 0.40], [86, 0.29], [104, 0.38], [118, 0.42], [150, 0.22]].map(q => [Math.sin(q[0] * D2R) * q[1], -0.36 - Math.cos(q[0] * D2R) * q[1]]);
    // one leaf, from its stalk at (x, y) pointing along a (0: up): its two halves are turned a little away from each other
    function leaf(x, y, a, L, W, lobed, h, s, l) {
      const tx = (r() - 0.5) * 0.7, ty = (r() - 0.5) * 0.7, half = (q, sd) => { q.beginPath(); q.moveTo(0, 0); if (lobed) { for (let i = LOBE.length - 1; i >= 0; i--) q.lineTo(LOBE[i][0] * L * sd, LOBE[i][1] * L); } else { q.bezierCurveTo(sd * W * 0.9, -L * 0.12, sd * W * 0.75, -L * 0.72, 0, -L); } q.closePath(); q.fill(); };
      for (const q of both) { q.save(); q.translate(x, y); q.rotate(a); }
      g.globalAlpha = 0.33; g.fillStyle = '#10180a'; g.save(); g.translate(2.5, 4); half(g, 1); half(g, -1); g.restore(); g.globalAlpha = 1;
      for (const sd of [-1, 1]) { const px = Math.cos(a) * sd, py = -Math.sin(a) * sd; gn.fillStyle = nrm(clamp(px * 0.34 + tx, -0.85, 0.85), clamp(py * 0.34 + ty, -0.85, 0.85)); const gr = g.createLinearGradient(0, 0, 0, -L); gr.addColorStop(0, hsl(h, s, (l - 9 + sd * 2.5))); gr.addColorStop(0.6, hsl(h - 3, s, l + sd * 2.5)); gr.addColorStop(1, hsl(h - 8, s * 0.9, l + 5 + sd * 2.5)); g.fillStyle = gr; half(g, sd); half(gn, sd); }
      g.strokeStyle = hsl(h - 14, s * 0.7, Math.min(94, l + 15)); g.globalAlpha = 0.6; g.lineWidth = Math.max(0.8, L * 0.022); g.beginPath(); g.moveTo(0, 0); g.lineTo(0, -L * 0.93); if (lobed) for (const k of [3, 7]) for (const sd of [-1, 1]) { g.moveTo(0, -L * 0.3); g.lineTo(LOBE[k][0] * L * sd * 0.86, LOBE[k][1] * L * 0.9); } g.stroke(); if (!lobed) { g.lineWidth *= 0.55; g.globalAlpha = 0.35; g.beginPath(); for (let k = 1; k < 5; k++) for (const sd of [-1, 1]) { g.moveTo(0, -L * k * 0.17); g.lineTo(sd * W * 0.52, -L * (k * 0.17 + 0.17)); } g.stroke(); }
      g.globalAlpha = 1; for (const q of both) q.restore();
    }
    // a twig that comes in at the bottom and divides, with leaves along its side shoots -> where leaves may sit: [x, y, which way the shoot runs, how far out]
    function shoots(n, reach) { const out = []; line([[256, 512], [262, 300], [250, 78]], 7, '#6b5a48'); for (let k = 0; k < n; k++) { const t = 0.05 + 0.86 * k / (n - 1), sd = k % 2 ? 1 : -1, a = sd * (0.62 + 0.42 * r()), L = reach * (1 - 0.5 * t) * (0.82 + 0.36 * r()), x = 257 - 6 * t, y = 508 - t * 425, ex = x + Math.sin(a) * L, ey = y - Math.cos(a) * L; line([[x, y], [x + Math.sin(a) * L * 0.55 + sd * 8, y - Math.cos(a) * L * 0.42], [ex, ey]], 3.4, '#72604c'); for (const q of [0.3, 0.5, 0.7, 0.87, 1]) out.push([x + (ex - x) * q, y + (ey - y) * q, a, q]); } out.push([250, 78, 0, 1], [252, 120, 0.2, 0.9]); return out; }
    cell(CELL.maple, () => { const st = shoots(12, 236), n = 92; for (let i = 0; i < n; i++) { const s = st[Math.floor(r() * st.length)], f = i / n; leaf(clamp(s[0] + (r() - 0.5) * 46, 44, 468), clamp(s[1] + (r() - 0.5) * 46, 62, 500), s[2] + (r() - 0.5) * 2.1, 46 + r() * 26, 0, true, 78 + r() * 26, 24 + r() * 14, 50 + f * 24 + (r() - 0.5) * 10); } });
    cell(CELL.lime, () => { const st = shoots(13, 232), n = 128; for (let i = 0; i < n; i++) { const s = st[Math.floor(r() * st.length)], f = i / n, L = 38 + r() * 24; leaf(clamp(s[0] + (r() - 0.5) * 44, 40, 472), clamp(s[1] + (r() - 0.5) * 44, 52, 502), s[2] + (r() - 0.5) * 1.9, L, L * 0.52, false, 74 + r() * 24, 26 + r() * 14, 50 + f * 26 + (r() - 0.5) * 10); } });
    // a shoot with its needles, set close, shorter toward the tip; h, s, l0, l1: their color at its foot and at its tip
    function needles(x, y, a, L, nl, h, sa, l0, l1) { const n = Math.max(3, Math.floor(L / 2.3)); for (let i = 0; i < n; i++) { const t = i / n, px = x + Math.sin(a) * L * t, py = y - Math.cos(a) * L * t; for (const sd of [-1, 1]) { const b = a + sd * (0.7 + r() * 0.45), q = nl * (0.7 + 0.6 * r()) * (1 - 0.4 * t), ex = px + Math.sin(b) * q, ey = py - Math.cos(b) * q; line([[px, py], [ex, ey]], 1.5 + r() * 0.9, hsl(h + r() * 16, sa + r() * 8, lerp(l0, l1, t) + (r() - 0.5) * 12), clamp(sd * Math.cos(a) * 0.45 + (r() - 0.5) * 0.4, -0.8, 0.8)); } } }
    // a bough: ribs to both sides of its stem that bend toward its tip, each with short shoots of its own and air between it and the next
    const bough = (n, reach, back, bend, rib, nl, h, sa) => {
      line([[256, 512], [256, 46]], 6, '#5b4a3a'); for (let k = 0; k < n; k++) {
        const t = k / n, sd = k % 2 ? 1 : -1, y0 = 506 - t * 446, L = (reach * Math.pow(1 - t, 0.82) * Math.min(1, 0.70 + t * 2) + 24) * (0.76 + 0.36 * r()), a0 = sd * (back - 0.3 * t + (r() - 0.5) * 0.18); let x = 256, y = y0, a = a0; const m = Math.max(2, Math.round(L / 13)), st = L / m;
        for (let j = 0; j < m; j++) { const u = j / m, nx = x + Math.sin(a) * st, ny = y - Math.cos(a) * st; line([[x, y], [nx, ny]], 2.6 - 1.6 * u, '#5e4d3a'); needles(x, y, a, st, nl, h, sa, 34 + 16 * u, 38 + 18 * u); if (j) for (const q of [-1, 1]) needles(x, y, a + q * (0.72 + r() * 0.25), (rib * (1 - 0.65 * u) + 5) * (0.75 + 0.5 * r()), nl * 0.92, h, sa, 32 + 14 * u, 44 + 20 * u); x = nx; y = ny; a -= sd * bend; }
      } needles(256, 200, 0, 172, nl * 1.1, h, sa, 40, 66); for (const q of [-1, 1]) for (let j = 0; j < 7; j++) needles(256, 210 - j * 24, q * 0.75, 26 - j * 2.5, nl, h, sa, 40, 62);
    };
    cell(CELL.fir, () => bough(21, 232, 1.16, 0.022, 17, 7.5, 104, 14)); cell(CELL.cedar, () => bough(23, 214, 0.95, -0.012, 21, 5.5, 86, 19));
    cell(CELL.rhodo, () => { for (let i = 0; i < 26; i++) { const f = i / 26, a0 = r() * 6.28, rad = 158 * Math.sqrt(r()) * (1 - 0.25 * f), x = 256 + Math.cos(a0) * rad, y = 256 + Math.sin(a0) * rad, n = 8 + Math.floor(r() * 4), p = r() * 6.28; for (let k = 0; k < n; k++) leaf(x, y, p + k / n * 6.283 + (r() - 0.5) * 0.3, 58 + r() * 28, 21 + r() * 7, false, 92 + r() * 20, 24 + r() * 12, 40 + f * 30 + (r() - 0.5) * 8); } });
    cell(CELL.blossom, () => {
      const st = shoots(12, 228); for (let i = 0; i < 14; i++) { const s = st[Math.floor(r() * st.length)]; leaf(s[0], s[1], s[2] + (r() - 0.5) * 2, 34 + r() * 12, 13, false, 40 + r() * 30, 30, 48); }
      const flower = (x, y, R, l) => { const p = r() * 6.28, tx = (r() - 0.5) * 0.8, ty = (r() - 0.5) * 0.8, h = 338 + r() * 10; g.globalAlpha = 0.25; g.fillStyle = '#5a2038'; g.beginPath(); g.arc(x + 1.5, y + 3, R * 0.95, 0, 7); g.fill(); g.globalAlpha = 1; for (let k = 0; k < 5; k++) { const a = p + k * 1.2566, px = x + Math.cos(a) * R * 0.52, py = y + Math.sin(a) * R * 0.52; for (const q of both) { q.fillStyle = q === g ? hsl(h, 46, l + (r() - 0.5) * 5) : nrm(clamp(Math.cos(a) * 0.4 + tx, -0.8, 0.8), clamp(-Math.sin(a) * 0.4 + ty, -0.8, 0.8)); q.beginPath(); q.ellipse(px, py, R * 0.56, R * 0.43, a, 0, 7); q.fill(); } } g.fillStyle = hsl(338, 48, l - 24); g.beginPath(); g.arc(x, y, R * 0.2, 0, 7); g.fill(); };
      for (let i = 0; i < 300; i++) { const s = st[Math.floor(r() * st.length)], a = r() * 6.28, d = 34 * Math.sqrt(r()), f = i / 300; flower(clamp(s[0] + Math.cos(a) * d, 26, 486), clamp(s[1] + Math.sin(a) * d, 26, 490), 11 + r() * 6, 80 + f * 12); }
    });
    cell(CELL.fern, () => { for (let i = 0; i < 17; i++) { const f = i / 17, a = (r() - 0.5) * 2.5, L = 300 + r() * 150, bx = 256 + (r() - 0.5) * 40, mx = bx + Math.sin(a) * L * 0.4, my = 508 - Math.cos(a * 0.6) * L * 0.75, ex = bx + Math.sin(a) * L * 0.86, ey = 508 - Math.cos(a) * L * 0.72, P2 = t => [(1 - t) * (1 - t) * bx + 2 * t * (1 - t) * mx + t * t * ex, (1 - t) * (1 - t) * 508 + 2 * t * (1 - t) * my + t * t * ey]; line([[bx, 508], [mx, my], [ex, ey]], 2.6, '#6d7a44'); for (let k = 3; k < 30; k++) { const t = k / 30, p = P2(t), q = P2(t + 0.02), d = Math.atan2(q[0] - p[0], -(q[1] - p[1])), l = 46 * Math.sin(Math.PI * Math.pow(t, 0.7)) + 8; for (const sd of [-1, 1]) leaf(p[0], p[1], d + sd * 1.15, l * (0.85 + r() * 0.3), 5, false, 82 + r() * 18, 32, 42 + f * 24); } } });
    cell(CELL.grass, () => { for (let i = 0; i < 230; i++) { const f = i / 230, x = 256 + (r() - 0.5) * 330 * (0.4 + 0.6 * r()), a = (x - 256) / 330 * 0.9 + (r() - 0.5) * 0.5, L = 220 + r() * 260, ex = clamp(x + Math.sin(a) * L * 0.75, 8, 504), ey = 512 - L * Math.cos(a) * 0.96; line([[x, 512], [x + Math.sin(a) * L * 0.2, 512 - L * 0.6], [ex, ey]], 3.4 + r() * 2.6, hsl(68 + r() * 26, 30 + r() * 14, 40 + f * 30), clamp((r() - 0.5) * 1.2, -0.8, 0.8)); if (i % 5 === 0) for (let k = 0; k < 7; k++) line([[ex, ey + k * 7], [ex + (k % 2 ? 6 : -6), ey + k * 7 - 7]], 4, hsl(48, 34, 62 + r() * 14)); } });
    const t = texFrom(c, { aniso: 4 }), n = texFrom(cn, { aniso: 2, srgb: false }); return [t, n];
  })();
  const uvOf = i => [(i % 4) / 4 + 0.002, 1 - ((i >> 2) + 1) / 2 + 0.004, (i % 4 + 1) / 4 - 0.002, 1 - (i >> 2) / 2 - 0.004];

  // ----------------------------------------------------------------------------- building them
  // ax: how much light gets to a corner (0..1), its own shade of color, whether it is leaf (255) or bark (0), how far it moves in the wind
  const add = (a, b, k = 1) => [a[0] + b[0] * k, a[1] + b[1] * k, a[2] + b[2] * k], sub = (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]], nor = v => { const l = Math.hypot(v[0], v[1], v[2]) || 1; return [v[0] / l, v[1] / l, v[2] / l]; }, crs = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]], dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2], mix = (a, b, t) => [lerp(a[0], b[0], t), lerp(a[1], b[1], t), lerp(a[2], b[2], t)];
  class TG {
    constructor() { this.P = []; this.N = []; this.U = []; this.A = []; this.I = []; }
    v(p, n, u, w, ao, tv, lf, sw) { this.P.push(p[0], p[1], p[2]); this.N.push(n[0], n[1], n[2]); this.U.push(u, w); this.A.push(clamp(ao, 0, 1) * 255, clamp(tv, 0, 1) * 255, lf, clamp(sw, 0, 1) * 255); return this.P.length / 3 - 1; }
    // a card about p, turned to face f, its twig pointing along g; nf, af: the normal and the light at a corner
    card(p, f, g, w, h, cell, nf, af, tv, sw, off = 0.5) { const x = nor(crs(g, f)), y = nor(crs(f, x)), [u0, v0_, u1, v1_] = uvOf(cell), q = [[-0.5, -off, u0, v0_], [0.5, -off, u1, v0_], [0.5, 1 - off, u1, v1_], [-0.5, 1 - off, u0, v1_]].map(s => { const c = add(add(p, x, s[0] * w), y, s[1] * h); return this.v(c, nf(c), s[2], s[3], af(c), tv, 255, sw(c)); }); this.I.push(q[0], q[1], q[2], q[0], q[2], q[3]); }
    // a tapering limb along a line of points; tv: the shade of its bark
    limb(pts, rad, sides, tv, ao, sw) {
      let u = null, last = null, len = 0; for (let i = 0; i < pts.length; i++) {
        const t = nor(sub(pts[Math.min(pts.length - 1, i + 1)], pts[Math.max(0, i - 1)])); if (!u) u = Math.abs(t[1]) > 0.9 ? [1, 0, 0] : [0, 1, 0]; u = nor(add(u, t, -dot(u, t))); const w = crs(t, u), ring = []; if (i) len += Math.hypot(...sub(pts[i], pts[i - 1]));
        for (let j = 0; j <= sides; j++) { const a = j / sides * 6.2831853, n = add([u[0] * Math.cos(a), u[1] * Math.cos(a), u[2] * Math.cos(a)], w, Math.sin(a)); ring.push(this.v(add(pts[i], n, rad[i]), n, j / sides * Math.max(1, Math.round(rad[0] * 60)), len * 2.8, ao(pts[i]), tv, 0, sw(pts[i]))); }
        if (last) for (let j = 0; j < sides; j++) this.I.push(last[j], last[j + 1], ring[j + 1], last[j], ring[j + 1], ring[j]); last = ring;
      }
    }
    // the foot of a trunk, torn off: in the ground until the tree is knocked over (56_wreck.js)
    torn(rad, sides) {
      const n = sides * 2, h = (j, k) => hashStr(k + ':' + (j % n)), dir = j => [Math.cos(j / n * 6.2831853), -Math.sin(j / n * 6.2831853)], at = (j, k, y, nk) => { const d = dir(j); return this.v([d[0] * rad * k, y * rad, d[1] * rad * k], nor([d[0] * nk, -1, d[1] * nk]), j / n, k, 0.9, 1, 0, 0); };
      const O = [], M = [], Z = []; for (let i = 0; i <= n; i++) { const e = i / 2, a = Math.floor(e) % sides, b = (a + 1) % sides, q = i % 2 ? Math.cos(Math.PI / sides) : 1; O.push(at(i, q, 0, 0.25)); M.push(at(i, 0.72 * q, -0.05 - 0.09 * h(i, 'm'), 0.1)); Z.push(at(i, 0, -0.10, 0)); }
      for (let i = 0; i < n; i++) for (const [A, B] of [[O, M], [M, Z]]) this.I.push(A[i], B[i], B[i + 1], A[i], B[i + 1], A[i + 1]);
      for (let k = 0; k < 7; k++) { const i = (3 + k * (k % 2 ? 1 : 2)) % n, w = 0.05 + 0.05 * h(k, 'w'), r0 = 0.62 + 0.30 * h(k, 'r'), L = 0.22 + 0.42 * h(k, 'l'), d = dir(i + h(k, 'a')), P = [[d[0] * r0 - d[1] * w, 0.02, d[1] * r0 + d[0] * w], [d[0] * r0 + d[1] * w, 0.02, d[1] * r0 - d[0] * w], [d[0] * (r0 + 0.06), -L, d[1] * (r0 + 0.06)]], q = P.map((p, u) => this.v(p.map(v => v * rad), nor([d[0], -0.3, d[1]]), 0.3 + u * 0.1, 0.55 + 0.2 * h(k, 'c'), 0.95, 1, 0, 0)); this.I.push(q[0], q[1], q[2]); }      // (splinters)
    }
    geom() { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(this.P, 3)); g.setAttribute('normal', new THREE.BufferAttribute(new Int8Array(this.N.map(v => Math.round(v * 127))), 3, true)); g.setAttribute('uv', new THREE.Float32BufferAttribute(this.U, 2)); g.setAttribute('ax', new THREE.BufferAttribute(new Uint8Array(this.A), 4, true)); g.setIndex(this.I); return g; }
  }
  const bez = (a, b, c, n) => { const o = []; for (let i = 0; i <= n; i++) { const t = i / n; o.push(mix(mix(a, b, t), mix(b, c, t), t)); } return o; };
  // A leafy tree. o: tr: how thick its trunk is, f0, f1: between which heights it forks, cy, R, V: the middle of its crown, how wide and how high that is (half), limbs, clumps, cr: how big a clump is beside the crown,
  // card: how big a card of leaves is, n: how many to a clump, cell, bark. It is grown from the same random numbers at every level of detail (lod 0: close to, 1: a block away)
  function leafy(o, seed, lod) {
    const r = mulberry(seed), t = new TG(), C = [0, o.cy, 0], lean = [(r() - 0.5) * 0.05, (r() - 0.5) * 0.05], at = y => [lean[0] * Math.pow(y / 0.5, 1.7), y, lean[1] * Math.pow(y / 0.5, 1.7)], q = p => [p[0] / o.R, (p[1] - o.cy) / o.V, p[2] / o.R], deep = p => { const e = q(p); return Math.hypot(e[0], e[1], e[2]); };
    const wao = p => 0.42 + 0.58 * clamp(1 - (p[1] - o.f0) / 0.18, 0, 1), sw = p => clamp((p[1] - 0.15) * 0.8 + Math.hypot(p[0], p[2]) * 0.8, 0, 1), wsw = p => p[1] < 0.2 ? 0 : sw(p) * 0.9, thick = y => o.tr * (y < 0.04 ? 1.55 - y * 13 : 1.03 - y * 0.95);
    t.limb((lod ? [0, o.f1, o.cy + o.V * 0.4] : [0, 0.02, 0.06, o.f0 * 0.6, o.f0, o.f1, o.cy, o.cy + o.V * 0.45]).map(at), (lod ? [0, o.f1, 1] : [0, 0.02, 0.06, o.f0 * 0.6, o.f0, o.f1, o.cy, 1]).map(y => Math.max(o.tr * 0.16, y === 1 ? 0 : thick(y) * (y > o.f1 ? 0.6 : 1))), lod ? 4 : 9, o.bark, wao, wsw); if (!lod) t.torn(thick(0), 9);
    const limbs = []; for (let i = 0; i < o.limbs; i++) { const a = i * 2.39996 + r() * 0.5, y = lerp(o.f0, o.f1, i / o.limbs), k = 0.5 + 0.16 * r(), e = [Math.cos(a) * o.R * k, o.cy + o.V * (lerp(-0.42, 0.45, ((i * 0.618) % 1)) + 0.1 * r()), Math.sin(a) * o.R * k], b = at(y), pts = bez(b, [b[0] + (e[0] - b[0]) * 0.55, lerp(b[1], e[1], 0.30), b[2] + (e[2] - b[2]) * 0.55], e, lod ? 1 : 4), w = thick(y) * 0.52; limbs.push(pts); t.limb(pts, pts.map((_, j) => w * (1 - 0.72 * j / (pts.length - 1))), lod ? 3 : 6, o.bark, wao, wsw); }
    limbs.push([at(o.cy), at(o.cy + o.V * 0.45)]); const n = o.clumps;
    for (let i = 0; i < n; i++) {
      const u = 1 - 2 * (i + 0.5) / n, a = i * 2.39996 + r() * 0.7, s = Math.sqrt(1 - u * u), k = 0.66 + 0.16 * r(), d = [Math.cos(a) * s, u, Math.sin(a) * s], sk = o.shape ? o.shape(u) : 1, c = [d[0] * o.R * k * sk, o.cy + d[1] * o.V * k * 1.02, d[2] * o.R * k * sk], rc = o.cr * (0.82 + 0.4 * r()); if (u < o.low) { r(); continue; }
      if (!lod) { let best = null, bd = 9; for (const L of limbs) for (let j = Math.floor(L.length / 2); j < L.length; j++) { const e = Math.hypot(...sub(L[j], c)); if (e < bd) { bd = e; best = L[j]; } } t.limb(bez(best, add(mix(best, c, 0.5), [0, -0.012, 0]), c, 2), [o.tr * 0.2, o.tr * 0.13, o.tr * 0.06], 4, o.bark, wao, sw); }
      const outw = nor([d[0] * 0.9, d[1] * 0.75 + 0.18, d[2] * 0.9]), m = lod ? o.n1 : o.n;
      for (let j = 0; j < m; j++) {
        const z = 1 - 1.5 * (j + 0.5) / m, b = j * 2.39996 + r() * 1.2, h = Math.sqrt(Math.max(0, 1 - z * z)), X = nor(crs(outw, Math.abs(outw[1]) > 0.9 ? [1, 0, 0] : [0, 1, 0])), Y = crs(outw, X), e = add(add([outw[0] * z, outw[1] * z, outw[2] * z], X, Math.cos(b) * h), Y, Math.sin(b) * h), p = add(c, e, rc * (0.62 + 0.42 * r())), f = nor([e[0] + (r() - 0.5) * 0.9, e[1] + (r() - 0.5) * 0.9 + 0.1, e[2] + (r() - 0.5) * 0.9]), gr = nor([e[0] * 0.5 + (r() - 0.5) * 1.6, (r() - 0.62) * 1.6, e[2] * 0.5 + (r() - 0.5) * 1.6]), size = (lod ? o.card1 : o.card) * (0.8 + 0.45 * r()), tv = 0.5 + (r() - 0.5) * 0.7 + (d[1] * 0.12);
        const nf = v => nor(add(add([f[0] * 0.18, f[1] * 0.18, f[2] * 0.18], nor(sub(v, c)), 0.52), nor(q(v)), 0.62)), af = v => (0.30 + 0.70 * clamp((deep(v) - 0.38) / 0.62, 0, 1)) * (0.66 + 0.34 * clamp((v[1] - o.cy + o.V) / (1.5 * o.V), 0, 1)) * (0.62 + 0.38 * clamp(0.55 + dot(sub(v, c), outw) / rc * 0.55, 0, 1)); t.card(p, f, gr, size, size, o.cells ? o.cells[j % o.cells.length] : o.cell, nf, af, tv, sw);
      }
    }
    return t.geom();
  }
  // A conifer: boughs in a spiral up the trunk, the longest a little above the foot, drooping and turned up again at their tips, each with a hanging fringe
  function conifer(o, seed, lod) {
    const r = mulberry(seed), t = new TG(), sw = p => clamp((p[1] - 0.2) * 0.5 + Math.hypot(p[0], p[2]) * 1.2, 0, 1), n = lod ? 70 : 196; t.limb((lod ? [0, 0.98] : [0, 0.02, 0.1, 0.4, 0.75, 0.985]).map(y => [0, y, 0]), (lod ? [o.tr, 0.001] : [o.tr * 1.5, o.tr * 1.1, o.tr, o.tr * 0.68, o.tr * 0.3, 0.001]), lod ? 4 : 8, o.bark, p => 0.30 + 0.5 * clamp(1 - p[1] / 0.12, 0, 1), () => 0); if (!lod) t.torn(o.tr * 1.5, 8);
    for (let i = 0; i < n; i++) {
      const f = 1 - Math.pow(1 - (i + 0.5) / n, 0.62), y = lerp(o.y0, 0.965, f) + (r() - 0.5) * 0.02, R = (o.R * Math.pow(1 - f, o.pow) * (0.78 + 0.22 * Math.min(1, f / 0.12)) + 0.017), a = i * 2.39996 + (r() - 0.5) * 0.7, dx = Math.cos(a), dz = Math.sin(a), L = R * (0.72 + 0.46 * r()), w = L * (lod ? 1.15 : 0.98) + 0.014, S = [-dz, 0, dx], roll = (r() - 0.5) * 0.7, tv = 0.5 + (r() - 0.5) * 0.8, cell = r() < o.mix ? CELL.cedar : CELL.fir;
      const up = lerp(o.up, 0.95, Math.pow(f, 1.6)), dr = o.droop * lerp(1, 0.12, f), P = u => [dx * L * u, y + L * (up * u - (up * 0.6 + dr) * u * u + dr * 0.42 * u * u * u), dz * L * u], rows = lod ? [0, 1.05] : [0, 0.5, 1.05], [u0, v0_, u1, v1_] = uvOf(cell), ix = [], ao0 = 0.62 + 0.38 * f;
      for (const u of rows) { const c = P(u), nn = nor([dx * (0.45 + u * 0.75), 0.8 - u * 0.25, dz * (0.45 + u * 0.75)]), ao = (0.20 + 0.80 * Math.pow(u / 1.05, 0.85)) * ao0; for (const q of [-0.5, 0.5]) ix.push(t.v([c[0] + S[0] * w * q, c[1] + roll * w * q - Math.abs(q) * w * 0.22, c[2] + S[2] * w * q], nor(add(nn, S, q * 1.1)), q < 0 ? u0 : u1, lerp(v0_, v1_, u / 1.05), ao, tv, 255, sw(c))); }
      for (let j = 0; j < rows.length - 1; j++) t.I.push(ix[j * 2], ix[j * 2 + 1], ix[j * 2 + 3], ix[j * 2], ix[j * 2 + 3], ix[j * 2 + 2]);
      if (f < 0.93) { const h = L * o.hang * (lod ? 1.25 : 1), A = P(0.08), B = P(1.0), nn = nor([S[0] * 0.5 + dx * 0.7, 0.3, S[2] * 0.5 + dz * 0.7]), k4 = [[A, 0.04, 0.5, 0.05], [B, 0.04, 0.5, 0.95], [B, -h * 0.62, u1, 0.95], [A, -h, u1, 0.05]].map((q, j) => t.v([q[0][0], q[0][1] + (j < 2 ? q[1] * L : q[1]), q[0][2]], nn, j < 2 ? (u0 + u1) / 2 : u1, lerp(v0_, v1_, q[3]), (j === 1 || j === 2 ? 0.82 : 0.24) * (j > 1 ? 0.82 : 1) * ao0, tv, 255, sw(q[0]))); t.I.push(k4[0], k4[1], k4[2], k4[0], k4[2], k4[3]); }
    }
    for (let j = 0; j < (lod ? 2 : 3); j++) { const a = j * 1.05, n1 = [Math.sin(a), 0.4, -Math.cos(a)]; t.card([0, 0.955, 0], nor([Math.sin(a), 0.05, -Math.cos(a)]), [0, 1, 0], 0.032, 0.1, CELL.fir, () => nor(n1), () => 0.95, 0.6, () => 0.4); }      // the leader
    return t.geom();
  }
  function shrub(cells, seed, n, size) {      // a rounded bush, 1.15 high and 1.35 out to each side
    const r = mulberry(seed), t = new TG(), H = [[0, 0.52, 0, 0.98, 0.6], [0.62, 0.40, 0.2, 0.66, 0.5], [-0.5, 0.42, -0.36, 0.68, 0.52], [0.1, 0.36, -0.66, 0.6, 0.42], [-0.2, 0.34, 0.68, 0.58, 0.40]], sw = p => clamp(p[1] * 0.25, 0, 1);
    for (let i = 0; i < n; i++) { const h = H[i % 5 < 2 ? 0 : 1 + i % 4], u = 1 - 1.55 * r(), a = r() * 6.283, s = Math.sqrt(1 - u * u), d = [Math.cos(a) * s, u, Math.sin(a) * s], p = [h[0] + d[0] * h[3] * 0.86, Math.max(0.12, h[1] + d[1] * h[4] * 0.9), h[2] + d[2] * h[3] * 0.86], f = nor([d[0] + (r() - 0.5) * 0.8, d[1] + (r() - 0.5) * 0.8 + 0.15, d[2] + (r() - 0.5) * 0.8]), k = size * (0.8 + 0.4 * r());
      t.card(p, f, nor([(r() - 0.5), 1, (r() - 0.5)]), k, k, cells[i % cells.length], v => nor([v[0] * 0.8, v[1] * 1.1 - 0.1, v[2] * 0.8]), v => 0.30 + 0.70 * clamp(v[1] / 0.95, 0, 1) * clamp(0.5 + Math.hypot(v[0], v[2]) * 0.5, 0, 1), 0.5 + (r() - 0.5) * 0.7, sw); }
    return t.geom();
  }
  // A plant whose leaves all come up from one spot, the outer ones leaning out: a fern, a clump of tall grass
  function clump(cell, seed, n, w, h, in1, out1, cup) {
    const r = mulberry(seed), t = new TG();
    for (let i = 0; i < n; i++) { const a = i * 2.39996 + r() * 0.6, l = lerp(in1, out1, i / Math.max(1, n - 1)) + (r() - 0.5) * 0.16, x = Math.cos(a), z = Math.sin(a), k = 0.84 + 0.32 * r();
      t.card([x * 0.03, -0.02, z * 0.03], nor([x * Math.cos(l), -Math.sin(l), z * Math.cos(l)]), nor([x * Math.sin(l), Math.cos(l), z * Math.sin(l)]), w * k, h * k, cell, v => nor([v[0] * cup, 0.7, v[2] * cup]), v => 0.22 + 0.78 * clamp(v[1] / (h * 0.62), 0, 1), 0.5 + (r() - 0.5) * 0.7, v => clamp(v[1] * 0.7, 0, 1), 0); }
    return t.geom();
  }
  const maple = { tr: 0.0235, f0: 0.25, f1: 0.42, cy: 0.62, R: 0.43, V: 0.385, limbs: 7, clumps: 34, low: -0.72, cr: 0.135, card: 0.135, card1: 0.235, n: 17, n1: 4, cell: CELL.maple, bark: 0.45 };
  const oak = Object.assign({}, maple, { cy: 0.60, R: 0.47, V: 0.36, limbs: 8, clumps: 38, tr: 0.027, bark: 0.3, cr: 0.125 }), lime = { tr: 0.0175, f0: 0.27, f1: 0.45, cy: 0.645, R: 0.285, V: 0.36, limbs: 7, clumps: 27, low: -0.8, cr: 0.115, card: 0.135, card1: 0.215, n: 15, n1: 4, cell: CELL.lime, bark: 0.4, shape: u => u > 0 ? 1 - 0.28 * u * u : 1 + 0.06 * u };
  const pear = Object.assign({}, lime, { R: 0.23, V: 0.375, cy: 0.63, clumps: 25, shape: u => u > 0 ? 1 - 0.55 * u : 1 + 0.12 * u }), cherry = Object.assign({}, lime, { f0: 0.22, f1: 0.34, cy: 0.63, R: 0.37, V: 0.30, limbs: 8, clumps: 30, low: -0.45, cr: 0.115, card: 0.15, n: 13, cells: [CELL.blossom, CELL.blossom, CELL.blossom, CELL.blossom, CELL.blossom, CELL.lime], bark: 0.12, tr: 0.021, shape: u => u > 0 ? 1.05 : 1 + 0.35 * u });
  const fir = { tr: 0.0155, y0: 0.10, R: 0.19, pow: 0.86, up: 0.16, droop: 0.72, hang: 0.34, mix: 0.12, bark: 0.35 }, cedar = { tr: 0.0165, y0: 0.05, R: 0.165, pow: 0.74, up: 0.22, droop: 1.15, hang: 0.52, mix: 0.92, bark: 0.6 }, spire = { tr: 0.013, y0: 0.05, R: 0.135, pow: 0.9, up: 0.28, droop: 0.6, hang: 0.36, mix: 0.05, bark: 0.4 };
  // [name, close to, a block away, the square its picture is taken in: how wide, and the height of its middle; its crown as one rounded body]
  const KINDS = [
    ['maple', () => leafy(maple, 11, 0), () => leafy(maple, 11, 1), 1.10, 0.52, [0.62, 0.46, 0.41]], ['oak', () => leafy(oak, 23, 0), () => leafy(oak, 23, 1), 1.16, 0.52, [0.60, 0.50, 0.39]], ['lime', () => leafy(lime, 31, 0), () => leafy(lime, 31, 1), 1.06, 0.52, [0.645, 0.31, 0.38]], ['pear', () => leafy(pear, 47, 0), () => leafy(pear, 47, 1), 1.06, 0.52, [0.63, 0.25, 0.39]], ['cherry', () => leafy(cherry, 53, 0), () => leafy(cherry, 53, 1), 1.02, 0.50, [0.63, 0.40, 0.33]],
    ['fir', () => conifer(fir, 61, 0), () => conifer(fir, 61, 1), 1.04, 0.51, [0.42, 0.17, 0.60]], ['cedar', () => conifer(cedar, 67, 0), () => conifer(cedar, 67, 1), 1.04, 0.51, [0.42, 0.145, 0.60]], ['spire', () => conifer(spire, 71, 0), () => conifer(spire, 71, 1), 1.04, 0.51, [0.42, 0.12, 0.60]],
    ['shrub', () => shrub([CELL.rhodo], 83, 64, 0.62), () => shrub([CELL.rhodo], 83, 14, 1.05), 3.1, 0.55, [0.5, 1.4, 0.7]], ['bloom', () => shrub([CELL.rhodo, CELL.rhodo, CELL.blossom], 89, 64, 0.6), () => shrub([CELL.rhodo, CELL.rhodo, CELL.blossom], 89, 15, 1.0), 3.1, 0.55, [0.5, 1.4, 0.7]],
    ['fern', () => clump(CELL.fern, 97, 9, 0.92, 0.86, 0.32, 1.12, 1.1), () => clump(CELL.fern, 97, 4, 1.25, 0.86, 0.5, 0.95, 1.1), 1.9, 0.40, [0.30, 0.7, 0.45], [14, 46, 110]], ['tuft', () => clump(CELL.grass, 101, 8, 0.80, 0.98, 0.04, 0.46, 0.7), () => clump(CELL.grass, 101, 3, 0.95, 0.98, 0.1, 0.34, 0.7), 1.6, 0.52, [0.40, 0.45, 0.55], [14, 46, 110]]
  ].map((k, i) => ({ i, lod: k[6], name: k[0], full: k[1](), lite: k[2](), size: k[3], mid: k[4], crown: new THREE.Vector3(...k[5]), edge: k[5][0] < 0.45 ? new THREE.Vector2(-0.01, 0.07) : new THREE.Vector2(0.05, 0.26) })), by = {}; for (const k of KINDS) by[k.name] = k;

  // ----------------------------------------------------------------------------- what they are drawn with
  const GLSL_WIND = `
 #ifdef USE_INSTANCING
 { float ph = instanceMatrix[ 3 ].x * 0.37 + instanceMatrix[ 3 ].z * 0.23, sw = ax.w * ax.w; vec2 wv = vec2( sin( uTime * 1.15 + ph ) + 0.5 * sin( uTime * 2.3 + ph * 1.7 ), sin( uTime * 0.9 + ph * 1.3 ) ); transformed.xz += wv * sw * 0.0075; transformed += normal * ( sin( uTime * 4.3 + position.x * 61.0 + position.y * 43.0 + ph ) * ax.z * 0.0016 * ax.w ); }
 #endif`;
  // The sun reaches a leaf through the crown it hangs in: the crown is taken for a rounded body, uCrown: the height of its middle, how wide, how high (half). What other things
  // throw their shadow on it is looked up where the ray comes out, so that a tree is not speckled by its own cards; vThru: how far the ray has come through the leaves
  const GLSL_CROWN = p => `
#if defined( USE_SHADOWMAP ) && defined( USE_INSTANCING ) && NUM_DIR_LIGHT_SHADOWS == 2
 { vec3 cc = ( modelMatrix * instanceMatrix * vec4( 0.0, uCrown.x, 0.0, 1.0 ) ).xyz, tr = normalize( ( modelMatrix * vec4( instanceMatrix[ 1 ].xyz, 0.0 ) ).xyz ), pw = ${p}, qw = pw - cc; vec2 rr = 1.0 / vec2( uCrown.y * length( instanceMatrix[ 0 ].xyz ), uCrown.z * length( instanceMatrix[ 1 ].xyz ) );
  vec3 e = qw * rr.x + tr * ( dot( qw, tr ) * ( rr.y - rr.x ) ), d = uSunV * rr.x + tr * ( dot( uSunV, tr ) * ( rr.y - rr.x ) );      // (tr: the way its trunk points, which is not up once it lies on the ground)
  float a = dot( d, d ), b = dot( e, d ), c = dot( e, e ) - 1.0, h = b * b - a * c, q = sqrt( max( h, 0.0 ) ), t = h > 0.0 ? max( 0.0, ( q - b ) / a ) : 0.0; vThru = h > 0.0 && q > b ? ( c > 0.0 ? 2.0 * q : q - b ) / sqrt( a ) : 0.0;
  vec4 wp = vec4( pw + uSunV * ( t + 0.3 ), 1.0 ); vDirectionalShadowCoord[ 0 ] = directionalShadowMatrix[ 0 ] * wp; vDirectionalShadowCoord[ 1 ] = directionalShadowMatrix[ 1 ] * wp; }
#endif`;
  const GLSL_LEAF = `
vec4 leafAt( sampler2D m, vec2 uv, out float a ) { vec4 t = texture2D( m, uv ); vec2 e = uv * vec2( ${(2048 * K).toFixed(1)}, ${(1024 * K).toFixed(1)} ); float lod = max( 0.0, 0.5 * log2( max( dot( dFdx( e ), dFdx( e ) ), dot( dFdy( e ), dFdy( e ) ) ) ) ), k = t.a * ( 1.0 + 0.16 * min( lod, 6.0 ) ); a = clamp( ( k - 0.42 ) / max( fwidth( k ) * 0.9, 0.06 ) + 0.5, 0.0, 1.0 ); t.rgb /= max( t.a, 0.04 ); return t; }`;
  const UB = { tLeafN: { value: leafNor }, tBark: { value: TX.bark.map } };
  const barkGLSL = 'vec3 barkC( vec2 uv, float k ) { if ( k > 0.9 ) { float q = uv.y * 21.0 + 0.5 * sin( uv.x * 12.6 ) + 0.3 * sin( uv.x * 31.4 + 1.0 ), w = clamp( fwidth( q ) * 1.4, 0.0, 1.0 ), c = abs( fract( uv.x * 7.0 + 0.06 * sin( uv.y * 9.0 ) ) - 0.5 ) * uv.y; vec3 b = mix( vec3( 0.46, 0.26, 0.13 ), vec3( 0.66, 0.47, 0.27 ), smoothstep( 0.45, 0.62, uv.y ) ); return b * ( 1.0 - 0.34 * mix( smoothstep( 0.35, 0.95, fract( q ) ), 0.4, w ) ) * ( 1.0 - 0.55 * smoothstep( 0.022, 0.004, c ) * smoothstep( 0.9, 0.5, uv.y ) ) * mix( vec3( 1.0 ), vec3( 0.32, 0.26, 0.22 ), smoothstep( 0.90, 0.95, uv.y ) ); }      /* (where the trunk broke: growth rings, a few cracks, the bark around it) */ vec3 b = mix( vec3( 0.44 ), texture2D( tBark, uv ).rgb, 0.78 ); return b * b * mix( mix( vec3( 0.36, 0.25, 0.22 ), vec3( 0.78, 0.72, 0.64 ), smoothstep( 0.0, 0.4, k ) ), vec3( 0.92, 0.70, 0.55 ), smoothstep( 0.45, 0.7, k ) ); }';
  function leafMat(k) {
   const mat = coverMat(std({ map: leafTex, roughness: 0.62, side: THREE.DoubleSide })), U = { uCrown: { value: k.crown }, uEdge: { value: k.edge } };
   mat.onBeforeCompile = sh => {
    withGU(sh, true); Object.assign(sh.uniforms, UB, U); const V = 'varying vec4 vAx; varying float vThru; varying vec3 vSee; uniform vec4 uSee;\n';
    sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nattribute vec4 ax; uniform float uTime; uniform vec3 uSunV, uCrown;\n' + V).replace('#include <begin_vertex>', '#include <begin_vertex>\n vAx = ax; vThru = 0.0; vSee = ( viewMatrix * vec4( uSee.xyz, 1.0 ) ).xyz;\n#ifdef USE_INSTANCING\n if ( ax.z < 0.5 && ax.y < 0.95 ) vUv *= max( 1.0, floor( length( instanceMatrix[ 1 ].xyz ) / 6.5 + 0.5 ) );\n#endif' + GLSL_WIND).replace('#include <shadowmap_vertex>', '#include <shadowmap_vertex>' + GLSL_CROWN('worldPosition.xyz'));
    sh.fragmentShader = '#define LEAF_LIGHT ( vAx.z * ( 0.45 + 0.55 * vAx.x ) )\n#define OPEN_K 0.3\n#define SUN_K\n#define LAMP_DIR 1.0\n' + sh.fragmentShader.replace('#include <common>', '#include <common>\n' + V + 'uniform sampler2D tLeafN, tBark; uniform vec2 uEdge; float gSunK = 1.0;\n' + GLSL_LEAF + barkGLSL)
      .replace('#include <map_fragment>', ' float leafA = 1.0; if ( vAx.z > 0.5 ) { vec4 t = leafAt( map, vUv, leafA ); diffuseColor.rgb = t.rgb * t.rgb * ( 0.80 + 0.42 * vAx.y ); } else diffuseColor.rgb = barkC( vUv, vAx.y ); if ( vAx.z > 0.5 ) leafA *= smoothstep( uEdge.x, uEdge.y, abs( dot( normalize( cross( dFdx( vViewPosition ), dFdy( vViewPosition ) ) ), normalize( vViewPosition ) ) ) );\n { vec3 q = - vViewPosition; float d = length( q ), c2 = max( dot( vSee, vSee ), 0.01 ), t = dot( q, vSee ) / c2, k = 1.0 - max( vAx.z > 0.5 ? smoothstep( 2.4, 1.2, d ) : uSee.w * smoothstep( 1.8, 1.1, d ), uSee.w * step( c2, 256.0 ) * step( 0.0, t ) * step( t, 0.95 ) * smoothstep( 1.25, 0.75, length( q - vSee * t ) / ( mix( 0.8, 2.0, t ) * ( vAx.z > 0.5 ? 1.0 : 0.5 ) ) ) ); leafA *= uCut > 0.1 ? step( fract( 52.9829189 * fract( dot( gl_FragCoord.xy, vec2( 0.06711056, 0.00583715 ) ) ) ), k ) : k; }      /* (nothing hangs right in front of the camera, or between it and what it follows) */\n diffuseColor.a = leafA; gSunK = exp( - 0.85 * max( vThru - 0.15, 0.0 ) );')
      .replace('#include <color_fragment>', '#ifdef USE_COLOR\n if ( vAx.z > 0.5 ) diffuseColor.rgb *= vColor; else diffuseColor.rgb *= 0.55;\n#endif')
      .replace('#include <roughnessmap_fragment>', 'float roughnessFactor = vAx.z > 0.5 ? roughness : 0.92;')
      .replace('#include <normal_fragment_begin>', 'vec3 normal = normalize( vNormal ); vec3 geometryNormal = normal; if ( vAx.z > 0.5 ) { vec3 t = texture2D( tLeafN, vUv ).xyz * 2.0 - 1.0; vec3 qa = dFdx( - vViewPosition ), qb = dFdy( - vViewPosition ); vec2 sa = dFdx( vUv ), sb = dFdy( vUv ); vec3 T = normalize( qa * sb.y - qb * sa.y ), B = normalize( qb * sa.x - qa * sb.x ); normal = normalize( normal + ( T * t.x + B * t.y ) * 0.55 * smoothstep( 0.0, 0.3, dot( t, t ) ) ); }')
      .replace('#include <aomap_fragment>', '#include <aomap_fragment>\n reflectedLight.indirectDiffuse *= vAx.x; reflectedLight.indirectSpecular *= vAx.x * vAx.x * 0.45; reflectedLight.directDiffuse *= 0.35 + 0.65 * vAx.x; reflectedLight.directSpecular *= 0.3 * vAx.x;');
   };
   mat.customProgramCacheKey = () => 'tree'; return mat;
  }
  const depth = new THREE.MeshDepthMaterial({ depthPacking: THREE.RGBADepthPacking, map: leafTex, alphaTest: 0.4, side: THREE.DoubleSide });
  depth.onBeforeCompile = sh => { sh.uniforms.uTime = GU.uTime; sh.vertexShader = 'attribute vec4 ax; uniform float uTime; varying float vLf;\n' + sh.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\n vLf = ax.z;' + GLSL_WIND.replace(/normal \*/, 'vec3( 0.7, 0.2, 0.7 ) *')); sh.fragmentShader = 'varying float vLf;\n' + sh.fragmentShader.replace('#include <alphatest_fragment>', ' if ( vLf > 0.5 && diffuseColor.a < 0.38 ) discard;'); }; depth.customProgramCacheKey = () => 'treedepth';

  // ----------------------------------------------------------------------------- pictures of them for far away: color and cover in one, the way the surface faces and the light it gets in the other
  const NA = 8, EL = [6, 48], CP = Math.max(32, Math.round(128 * K)), COLS = 2, RW = Math.ceil(KINDS.length / COLS) * EL.length, AW = NA * COLS * CP, AH = RW * CP;
  const far = (() => {
    const opt = { depthBuffer: false, stencilBuffer: false, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter, magFilter: THREE.LinearFilter }, out = [new THREE.WebGLRenderTarget(AW, AH, opt), new THREE.WebGLRenderTarget(AW, AH, opt)], big = new THREE.WebGLRenderTarget(AW * 2, AH * 2, { minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter, generateMipmaps: false }), s = new THREE.Scene(), cam = new THREE.OrthographicCamera(-0.5, 0.5, 0.5, -0.5, 0.01, 20), cc = new THREE.Color(), ca = renderer.getClearAlpha(), rt0 = renderer.getRenderTarget(), ac = renderer.autoClear; renderer.getClearColor(cc);
    [0, 1].forEach(pass => {
      const m = new THREE.ShaderMaterial({ side: THREE.DoubleSide, toneMapped: false, extensions: { derivatives: true }, uniforms: { map: { value: leafTex }, tBark: UB.tBark }, vertexShader: 'attribute vec4 ax; varying vec4 vAx; varying vec2 vUv; varying vec3 vN; void main() { vAx = ax; vUv = uv; vN = normal; gl_Position = projectionMatrix * modelViewMatrix * vec4( position, 1.0 ); }',
        fragmentShader: 'uniform sampler2D map, tBark; varying vec4 vAx; varying vec2 vUv; varying vec3 vN;\n' + GLSL_LEAF + barkGLSL + `\nvoid main() { float a = 1.0; vec3 c; if ( vAx.z > 0.5 ) { vec4 t = leafAt( map, vUv, a ); c = t.rgb * ( 0.90 + 0.20 * vAx.y ); if ( a < 0.5 ) discard; } else c = sqrt( barkC( vUv, vAx.y ) ) * 0.75; ${pass ? 'gl_FragColor = vec4( normalize( vN ) * 0.5 + 0.5, vAx.x );' : 'gl_FragColor = vec4( min( c, 1.0 ), 1.0 );'} }` });
      renderer.setRenderTarget(big); renderer.setClearColor(0x000000, 0); renderer.autoClear = false; renderer.clear();
      for (const k of KINDS) { const me = new THREE.Mesh(k.full, m); me.frustumCulled = false; s.add(me); cam.left = cam.bottom = -k.size / 2; cam.right = cam.top = k.size / 2; cam.updateProjectionMatrix();
        for (let e = 0; e < EL.length; e++) for (let a = 0; a < NA; a++) { const el = EL[e] * D2R, az = a / NA * 6.2831853, x = ((k.i % COLS) * NA + a) * CP * 2, y = (Math.floor(k.i / COLS) * EL.length + e) * CP * 2; cam.position.set(Math.sin(az) * Math.cos(el) * 8, k.mid + Math.sin(el) * 8, Math.cos(az) * Math.cos(el) * 8); cam.lookAt(0, k.mid, 0); big.viewport.set(x, y, CP * 2, CP * 2); big.scissor.set(x, y, CP * 2, CP * 2); big.scissorTest = true; renderer.setRenderTarget(big); renderer.render(s, cam); }
        s.remove(me); }
      big.scissorTest = false; big.viewport.set(0, 0, AW * 2, AH * 2); big.scissor.set(0, 0, AW * 2, AH * 2);
      const q = FSQ.mat('uniform sampler2D tA; uniform vec2 uE; void main() { gl_FragColor = ( texture2D( tA, vU + uE * vec2( 0.25, 0.25 ) ) + texture2D( tA, vU + uE * vec2( -0.25, 0.25 ) ) + texture2D( tA, vU + uE * vec2( 0.25, -0.25 ) ) + texture2D( tA, vU + uE * vec2( -0.25, -0.25 ) ) ) * 0.25; }', { tA: { value: big.texture }, uE: { value: new THREE.Vector2(1 / AW, 1 / AH) } }); FSQ.draw(q, out[pass]); q.dispose(); m.dispose();
    });
    big.dispose(); renderer.setClearColor(cc, ca); renderer.autoClear = ac; renderer.setRenderTarget(rt0); return out.map(o => o.texture);
  })();
  const quad = new THREE.PlaneGeometry(1, 1), UF = { tFar: { value: far[0] }, tFarN: { value: far[1] } };
  function farMat(k) {
    const m = coverMat(std({ roughness: 0.85, side: THREE.DoubleSide })), U = { uKind: { value: new THREE.Vector4(k.i % COLS, Math.floor(k.i / COLS), k.size, k.mid) }, uCrown: { value: k.crown } };
    m.onBeforeCompile = sh => {
      withGU(sh, true); Object.assign(sh.uniforms, UF, U); const V = 'varying vec2 vFU; varying vec3 vX; varying vec3 vY; varying vec3 vZ; varying float vThru;\n';
      sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nuniform vec4 uKind; uniform vec3 uSunV, uCrown;\n' + V).replace('#include <begin_vertex>', `
 vec3 transformed = vec3( 0.0 ); vThru = 0.0;
 #ifdef USE_INSTANCING
 {
  vec3 cx = instanceMatrix[ 0 ].xyz, cy = instanceMatrix[ 1 ].xyz, cz = instanceMatrix[ 2 ].xyz; float sx = max( length( cx ), 1e-4 ), sy = max( length( cy ), 1e-4 ); vec3 ex = cx / sx, ez = cz / max( length( cz ), 1e-4 );
  vec3 mid = instanceMatrix[ 3 ].xyz + vec3( 0.0, uKind.w * sy, 0.0 ), eye = vec3( ( cameraPosition.x - modelMatrix[ 3 ][ 0 ] ) * modelMatrix[ 0 ][ 0 ], cameraPosition.y - modelMatrix[ 3 ][ 1 ], cameraPosition.z - modelMatrix[ 3 ][ 2 ] ) - mid, d = normalize( eye ), l = vec3( dot( ex, d ), d.y, dot( ez, d ) );      // (modelMatrix: a town is mirrored, a road between towns moved as well)
  float a = floor( atan( l.x, l.z ) / 6.2831853 * ${NA}.0 + 0.5 ), e = step( 0.44, d.y ); a = mod( a + ${NA}.0, ${NA}.0 ); vec3 R = normalize( vec3( d.z, 0.0, - d.x ) ), T = cross( d, R );
  vec3 o = ( R * position.x * sx + T * position.y * sy ) * uKind.z; transformed = vec3( dot( ex, o ) / sx, ( o.y + uKind.w * sy ) / sy, dot( ez, o ) / sx );
  vFU = vec2( ( uKind.x * ${NA}.0 + a + 0.02 + 0.96 * ( position.x + 0.5 ) ) / ${(NA * COLS).toFixed(1)}, ( uKind.y * ${EL.length}.0 + e + 0.02 + 0.96 * ( position.y + 0.5 ) ) / ${RW.toFixed(1)} ); vX = normalMatrix * ex; vY = normalMatrix * vec3( 0.0, 1.0, 0.0 ); vZ = normalMatrix * ez;
 }
 #endif`).replace('#include <shadowmap_vertex>', '#include <shadowmap_vertex>' + GLSL_CROWN('vec3( cc.x, worldPosition.y, cc.z )'));      // (the shade that falls on it: one reading for each height)
      sh.fragmentShader = '#define LEAF_LIGHT 0.6\n#define OPEN_K 0.3\n' + sh.fragmentShader.replace('#include <common>', '#include <common>\nuniform sampler2D tFar, tFarN;\n' + V + 'float gAO = 1.0; vec4 gN4;')
        .replace('#include <map_fragment>', ' vec4 t = texture2D( tFar, vFU ); gN4 = texture2D( tFarN, vFU ); if ( t.a < 0.02 ) discard; diffuseColor.a = clamp( ( t.a - 0.42 ) / max( fwidth( t.a ) * 0.9, 0.12 ) + 0.5, 0.0, 1.0 ); t.rgb /= t.a; gAO = gN4.a / t.a; diffuseColor.rgb = t.rgb * t.rgb;')
        .replace('#include <normal_fragment_begin>', 'vec3 nq = gN4.xyz / t.a * 2.0 - 1.0; vec3 normal = normalize( normalize( vX ) * nq.x + normalize( vY ) * nq.y + normalize( vZ ) * nq.z ); vec3 geometryNormal = normal;')
        .replace('#include <aomap_fragment>', '#include <aomap_fragment>\n reflectedLight.indirectDiffuse *= gAO; reflectedLight.indirectSpecular *= 0.0; reflectedLight.directDiffuse *= 0.30 + 0.62 * gAO; reflectedLight.directSpecular *= 0.0;');
    };
    m.customProgramCacheKey = () => 'treefar'; return m;
  }
  for (const k of KINDS) { k.mat = leafMat(k); k.farMat = farMat(k); }
  // Puts trees where they belong. list: [{ x, z, k, c, m }] (k: one of KINDS, c: its color, m: where it stands, how tall), sq: the Squares that draw no more than can be seen from where the camera is
  const FULL = 34, LITE = 120, SHADE = 105;
  function plant(list, sq, parent, away) {        // (away: nobody gets near them)
    const of = new Map(); for (const it of list) (of.get(it.k) || of.set(it.k, []).get(it.k)).push(it);
    for (const [k, inst] of of) {
      const far1 = k.lod || (k.size > 2 ? [24, 80, 240] : [FULL, LITE, 1e9]), set = (geo, m, far, near, shade) => { const o = new THREE.InstancedMesh(geo, m, inst.length); o.receiveShadow = !shade; o.castShadow = !!shade; if (shade) o.customDepthMaterial = depth; parent.add(o); sq.add([o], inst, shade ? null : o, far, near); };
      if (away) { set(k.lite, k.mat, 70); set(quad, k.farMat, k.size > 2 ? 260 : 1e9, 70); continue; }
      set(k.full, k.mat, far1[0]); set(k.lite, k.mat, far1[1], far1[0]); set(quad, k.farMat, far1[2], far1[1]); set(k.lite, SHADE_ONLY, k.lod ? 40 : SHADE, undefined, true);
    }
  }
  // Their colors, by the kinds the map knows: broad leaves, conifers, street trees, bushes
  const GREEN = [[0x7c9448, 0x879c50, 0x6b8640, 0x929f4c, 0x748a4a], [0x6b7c60, 0x5e7058, 0x748468, 0x647566], [0x8ba652, 0x93ad5a, 0x7d984a, 0xa0a953], [0x6f8c50, 0x7a9458, 0x64804a]];
  // which of them stands at (x, z): cherries come in whole rows
  const pick = (kind, x, z) => { const h = hashStr(x.toFixed(1) + ',' + z.toFixed(1)), q = hashStr(Math.floor(x / 70) + ':' + Math.floor(z / 70)); return kind === 0 ? (h < 0.55 ? by.maple : by.oak) : kind === 1 ? (h < 0.45 ? by.fir : h < 0.75 ? by.cedar : by.spire) : kind === 2 ? (q < 0.24 ? by.cherry : q < 0.62 ? by.lime : h < 0.5 ? by.pear : by.lime) : h < 0.72 ? by.shrub : by.bloom; };
  const tintOf = (k, c) => k.name === 'cherry' ? CHERRY[Math.floor(hashStr(c.getHexString()) * 3)] : c, CHERRY = [0xffe4ec, 0xffd3e0, 0xfff1f3].map(h => C(h));
  return { KINDS, by, plant, depth, quad, GREEN, pick, tintOf, CELL, uvOf, leafTex, leafNor, GLSL_LEAF, far };
})();
