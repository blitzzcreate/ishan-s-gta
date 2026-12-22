// =====================================================================================
// Racing. Cascade Skyway is a made-up near-future circuit on a map of its own: a deck
// that leaves a stadium island, climbs over the water on piers, crests, dips and banks
// through its corners, with strips of light for kerbs and walls. One, two or three laps against
// five named rivals at sunset, as quick as the level picked before the start. It lives in its own group and is only built the first time it is
// used; the town is hidden while a race is on.
// =====================================================================================
const RACE = (() => {
  const NAME = 'Cascade Skyway', VERSION = 2, HW = 6.5, SH = 9.6, DK = 10.05, DS = 2;   // half the road, where the walls stand, the edge of the deck
  const AL = 12.5, AB = 12.5, VT = 43.5, ACC = 8.6;       // what the rivals can do: cornering and braking (m/s²), top speed (m/s), pick-up
  // the middle of the track, clockwise, starting at the finish line (x east, z north, meters)
  const CPTS = [[60, -170], [-50, -170], [-150, -170], [-240, -150], [-285, -85], [-272, -5], [-226, 48], [-220, 112], [-234, 166], [-192, 214], [-112, 226], [-30, 196], [60, 214], [160, 236],
    [250, 215], [285, 150], [250, 95], [160, 80], [80, 95], [25, 60], [35, 5], [95, -15], [190, -10], [265, -35], [295, -100], [270, -155], [215, -172], [140, -170]];
  // how high the road is, by distance round the lap: flat past the pits, a climb through the esses, a crest and a dip over the water, a hill at the hairpin, and back down
  const HP = [[0, 0], [400, 0], [760, 15], [840, 16.5], [960, 9.5], [1090, 13.5], [1350, 7], [1470, 7], [1575, 10.5], [1680, 6], [1830, 2.5], [2040, 0]];
  const ME = 'Patil', DRIVERS = [['Aaryan', 7, 'hatch', 0xc8102e], ['Tristan', 12, 'sedan', 0x1c3fae], ['Neil', 23, 'sedan', 0xf2c21a], ['Ananya', 34, 'hatch', 0x8ccf2f], ['Nikki', 51, 'suv', 0xf3f3ee]];   // name, number, car, paint
  const PACES = [0.945, 0.93, 0.915, 0.9, 0.885];        // how much of the ideal speed each rival finds, front of the grid to back; dealt out afresh every race
  // how good the other drivers are: their pace, how close the slowest is to the quickest, how much they ease off when well ahead of you, how hard they chase when well behind,
  // how quickly they get away at the start. Easy can be won by a careful first-timer; Difficult takes a clean race close to what the car can do.
  const LEVELS = [{ name: 'Easy', note: 'They brake early and leave you room', pace: 0.9, pack: 1, slack: 0.12, hurry: 0.02, react: 0.45 }, { name: 'Medium', note: 'A fair fight', pace: 1, pack: 1, slack: 0.07, hurry: 0.05, react: 0.1 }, { name: 'Difficult', note: 'Quick, and they do not wait for you', pace: 1.015, pack: 0.4, slack: 0.03, hurry: 0.06, react: 0.03 }];
  const wrapA = a => { while (a > Math.PI) a -= 2 * Math.PI; while (a < -Math.PI) a += 2 * Math.PI; return a; };
  const isle = (x, z, k) => Math.pow(Math.abs(x / (360 * k)), 4) + Math.pow(Math.abs((z + 150) / (115 * k)), 4) < 1;   // the stadium island the start straight sits on
  const root = new THREE.Group(); root.scale.x = -1; root.visible = false; scene.add(root);   // mirrored like the town, so the cars look the same in both

  // ----------------------------------------------------------------------------- the line of the track
  // A closed curve through the points, re-sampled every two meters: position, heading, the unit vector to the right, how tightly it turns,
  // how high it is (Y), how steeply it climbs (G) and how much it leans into the corner (B, rise per meter to the right).
  const T = (() => {
    const n = CPTS.length, fine = [], cr = (a, b, c, d, t) => 0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t * t * t);
    for (let i = 0; i < n; i++) { const p0 = CPTS[(i + n - 1) % n], p1 = CPTS[i], p2 = CPTS[(i + 1) % n], p3 = CPTS[(i + 2) % n]; for (let j = 0; j < 40; j++) fine.push([cr(p0[0], p1[0], p2[0], p3[0], j / 40), cr(p0[1], p1[1], p2[1], p3[1], j / 40)]); }
    const m = fine.length, cum = [0]; for (let i = 0; i < m; i++) { const a = fine[i], b = fine[(i + 1) % m]; cum.push(cum[i] + Math.hypot(b[0] - a[0], b[1] - a[1])); }
    const L = cum[m], N = Math.round(L / DS), ds = L / N, F = () => new Float64Array(N), X = F(), Z = F(), H = F(), K = F(), RX = F(), RZ = F(), RL = F(), VP = F(), VQ = F(), G = F();
    for (let i = 0, j = 0; i < N; i++) { const s = i * ds; while (cum[j + 1] < s) j++; const a = fine[j], b = fine[(j + 1) % m], t = (s - cum[j]) / Math.max(1e-9, cum[j + 1] - cum[j]); X[i] = a[0] + (b[0] - a[0]) * t; Z[i] = a[1] + (b[1] - a[1]) * t; }
    for (let i = 0; i < N; i++) { const a = (i + N - 1) % N, b = (i + 1) % N; H[i] = Math.atan2(X[b] - X[a], Z[b] - Z[a]); RX[i] = Math.cos(H[i]); RZ[i] = -Math.sin(H[i]); }
    for (let i = 0; i < N; i++) K[i] = wrapA(H[(i + 1) % N] - H[(i + N - 1) % N]) / (2 * ds);      // positive = turning right
    const smooth = (A, w) => { const o = F(); for (let i = 0; i < N; i++) { let s = 0; for (let k = -w; k <= w; k++) s += A[(i + k + N) % N]; o[i] = s / (2 * w + 1); } return o; };
    const KS = smooth(smooth(K, 12), 12), KE = smooth(K, 5);
    let Y = F(), B = F();
    for (let i = 0; i < N; i++) { const s = i * ds; let k = HP.length - 1; while (k > 0 && HP[k][0] > s) k--; const a = HP[k], b = HP[k + 1] || [L, HP[0][1]], t = (s - a[0]) / (b[0] - a[0]); Y[i] = a[1] + (b[1] - a[1]) * t * t * (3 - 2 * t); }
    Y = smooth(smooth(Y, 4), 4); for (let i = 0; i < N; i++) { if (Y[i] < 0.02) Y[i] = 0; G[i] = 0; }
    for (let i = 0; i < N; i++) G[i] = (Y[(i + 1) % N] - Y[(i + N - 1) % N]) / (2 * ds);
    for (let i = 0; i < N; i++) B[i] = -clamp(KS[i] * 8.5, -0.2, 0.2) * clamp(Y[i] / 3, 0, 1);       // the inside of a corner sits lower; none of it down on the island
    B = smooth(B, 4);
    // the line the rivals drive (pulled to the inside of each corner) and the speed that line allows, with braking distances worked backwards
    const prof = (V, top, lat, brk) => { for (let i = 0; i < N; i++) V[i] = Math.min(top, Math.sqrt(lat / Math.max(Math.abs(KE[i]) * 0.8, 1e-5))); for (let pass = 0; pass < 2; pass++) for (let i = N - 1; i >= 0; i--) { const j = (i + 1) % N; V[i] = Math.min(V[i], Math.sqrt(V[j] * V[j] + 2 * brk * ds)); } };
    for (let i = 0; i < N; i++) RL[i] = clamp(KS[i] * 320, -(HW - 1.9), HW - 1.9);
    prof(VP, VT, AL, AB); prof(VQ, 46, 12.2, 13);          // VQ: what the test driver aims for in the player's car
    // corners get kerbs; the outside wall of the tight ones gets arrows (ARW: +1 on the right wall, -1 on the left); LAND: down on the island
    const ZONE = new Int8Array(N), ARW = new Int8Array(N), LAND = new Uint8Array(N);
    for (let i = 0; i < N; i++) if (Math.abs(KS[i]) > 1 / 190) for (let k = -7; k <= 7; k++) ZONE[(i + k + N) % N] = KS[i] > 0 ? 1 : -1;
    for (let i = 0; i < N; i++) if (Math.abs(KS[i]) > 1 / 72) for (let k = -12; k <= 6; k++) ARW[(i + k + N) % N] = KS[i] > 0 ? -1 : 1;
    for (let i = 0; i < N; i++) LAND[i] = Y[i] < 0.3 && isle(X[i], Z[i], 0.95) ? 1 : 0;
    return { N, L, ds, X, Z, H, K, KS, RX, RZ, RL, VP, VQ, Y, G, B, ZONE, ARW, LAND };
  })();
  const { N, L, ds } = T, tmp = { x: 0, y: 0, z: 0, h: 0, g: 0, b: 0 }, loc = { i: 0, s: 0, d: 0, h: 0, y: 0, g: 0, b: 0 }, loc2 = { i: 0, s: 0, d: 0, h: 0, y: 0, g: 0, b: 0 };
  function at(s, d, o) {          // the point s meters round the lap and d meters right of the middle, with its height, grade and lean
    s = ((s % L) + L) % L; const f = s / ds, i = Math.floor(f) % N, j = (i + 1) % N, t = f - Math.floor(f), h = T.H[i] + wrapA(T.H[j] - T.H[i]) * t;
    o.x = T.X[i] + (T.X[j] - T.X[i]) * t + Math.cos(h) * d; o.z = T.Z[i] + (T.Z[j] - T.Z[i]) * t - Math.sin(h) * d; o.h = h;
    o.b = T.B[i] + (T.B[j] - T.B[i]) * t; o.g = T.G[i] + (T.G[j] - T.G[i]) * t; o.y = T.Y[i] + (T.Y[j] - T.Y[i]) * t + o.b * d; return o;
  }
  function locate(x, z, hint, o) { // where a point is on the track: nearest sample, distance round the lap, distance right of the middle, and the road there
    let bi = -1, bd = 1e18; const X = T.X, Z = T.Z;
    if (hint >= 0) for (let k = -30; k <= 30; k++) { const i = (hint + k + N) % N, d = (x - X[i]) * (x - X[i]) + (z - Z[i]) * (z - Z[i]); if (d < bd) { bd = d; bi = i; } }
    if (bi < 0 || bd > 3600) { bd = 1e18; for (let i = 0; i < N; i++) { const d = (x - X[i]) * (x - X[i]) + (z - Z[i]) * (z - Z[i]); if (d < bd) { bd = d; bi = i; } } }
    let i0 = bi, i1 = (bi + 1) % N, t = ((x - X[i0]) * (X[i1] - X[i0]) + (z - Z[i0]) * (Z[i1] - Z[i0])) / (ds * ds);
    if (t < 0) { i1 = bi; i0 = (bi + N - 1) % N; t = ((x - X[i0]) * (X[i1] - X[i0]) + (z - Z[i0]) * (Z[i1] - Z[i0])) / (ds * ds); }
    t = clamp(t, 0, 1); const cx = X[i0] + (X[i1] - X[i0]) * t, cz = Z[i0] + (Z[i1] - Z[i0]) * t, h = T.H[i0] + wrapA(T.H[i1] - T.H[i0]) * t;
    o.i = bi; o.s = (i0 + t) * ds; o.d = (x - cx) * Math.cos(h) - (z - cz) * Math.sin(h); o.h = h;
    o.b = T.B[i0] + (T.B[i1] - T.B[i0]) * t; o.g = T.G[i0] + (T.G[i1] - T.G[i0]) * t; o.y = T.Y[i0] + (T.Y[i1] - T.Y[i0]) * t + o.b * o.d; return o;
  }
  const slotS = k => -(9 + 8.5 * k), slotD = k => k % 2 ? 2.4 : -2.4;   // the starting grid, two by two behind the line

  // ----------------------------------------------------------------------------- building the place
  let built = false, lamps = [], rivals = [], mpath = null, mfit = null, glowOf = null, underGeo = null, underTex = null, heroGlow = null;
  function build() {
    built = true;
    const { X, Z, H, RX, RZ, ZONE, ARW, Y, B, LAND } = T, r = mulberry(5150);
    const p3 = (i, d, dy = 0) => { i = ((i % N) + N) % N; return [X[i] + RX[i] * d, Y[i] + B[i] * d + dy, Z[i] + RZ[i] * d]; };
    const P3 = (s, d, dy) => { at(s, d, tmp); return [tmp.x, tmp.y + dy, tmp.z]; };
    const put = (g, mat, o = {}) => { const m = new THREE.Mesh(g, mat); m.receiveShadow = o.receive !== false; m.castShadow = !!o.cast; if (o.order) m.renderOrder = o.order; root.add(m); return m; };
    const geo = (pos, uv, idx) => { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); g.setIndex(idx); g.computeVertexNormals(); return g; };
    function strip(d0, d1, dy, uvs, i0 = 0, i1 = N) {   // a ribbon between two distances from the middle of the track, following its height and lean
      const pos = [], uv = [], idx = [];
      for (let i = i0; i <= i1; i++) {
        const a = p3(i, d0, dy), b = p3(i, d1, dy), k = (i - i0) * 2; pos.push(a[0], a[1], a[2], b[0], b[1], b[2]);
        if (uvs) uv.push(a[0] * uvs, a[2] * uvs, b[0] * uvs, b[2] * uvs); else uv.push(0, i / N * 61, 1, i / N * 61);
        if (i > i0) idx.push(k - 2, k - 1, k, k - 1, k + 1, k);
      }
      return geo(pos, uv, idx);
    }
    const runs = test => { const o = []; for (let i = 0; i < N;) { if (!test(i)) { i++; continue; } let j = i; while (j < N && test(j)) j++; o.push([i, Math.min(j, N)]); i = j; } return o; };
    const offs = k => ({ polygonOffset: true, polygonOffsetFactor: -k, polygonOffsetUnits: -k });
    const tarmac = std(Object.assign({ map: TX.asphalt, color: 0xb2b2bb, roughness: 0.6, side: DS, emissiveMap: TX.asphalt, emissive: 0xffffff, emissiveIntensity: 0 }, offs(1)));
    const edgeMat = std(Object.assign({ map: TX.asphalt, color: 0x74767f, roughness: 0.7, side: DS }, offs(1))), turf = std({ map: TX.grass, color: 0xb9d4a6, side: DS }), under = std({ color: 0x2a2e35, roughness: 0.8, side: DS });
    const pave = std(Object.assign({ map: TX.concrete, color: 0xdedbd3, roughness: 0.85, side: DS }, offs(1))), shore = std({ color: 0x33403a, roughness: 1, side: DS });
    const led = new THREE.MeshBasicMaterial(Object.assign({ vertexColors: true, side: DS }, offs(3)));       // light set into the road: lines, kerbs, the grid
    const solid = std({ vertexColors: true, roughness: 0.6, metalness: 0.2, side: DS }), carbon = std({ vertexColors: true, roughness: 0.3, metalness: 0.72, side: DS, envMapIntensity: 1.2 });
    const glowC = std({ color: 0x06181b, emissive: 0x35e6ff, emissiveIntensity: 2, roughness: 0.4, side: DS }), glowP = std({ color: 0x1b0612, emissive: 0xff3d95, emissiveIntensity: 2, roughness: 0.4, side: DS }), glowW = std({ color: 0x1a1712, emissive: 0xfff0dc, emissiveIntensity: 2, roughness: 0.4, side: DS });
    const white = col(0xf4f4f0), black = col(0x15161a), pinkL = col(0xff3d95), cyanL = col(0x8fefff), iceL = col(0xe6f6ff), graphite = col(0x23272d), comp = col(0xd7dadd), conc = col(0xc9ccce), dark = col(0x25282d);
    const gc = new PB(), gp = new PB(), gw = new PB(), wb = new PB(), sb = new PB(), lp = new PB();   // cyan, pink and warm light; dark gloss; matt structure; light in the road

    // ---- water, the stadium island, a park island inside the lap, and the far shore
    addFlat([[[-6000, -6000, 6000, -6000, 6000, 6000, -6000, 6000]]], -1.6, waterMat, 1 / 26, root);
    const oval = (cx, cz, ax, az, e, n, k = 1) => { const o = []; for (let j = 0; j < n; j++) { const a = j / n * 6.2832, c = Math.cos(a), s = Math.sin(a); o.push(cx + Math.sign(c) * Math.pow(Math.abs(c), 2 / e) * ax * k, cz + Math.sign(s) * Math.pow(Math.abs(s), 2 / e) * az * k); } return o; };
    const island = (ring, walk) => {
      addFlat([[ring]], 0, turf, 1 / 6, root); const n = ring.length / 2;
      for (let j = 0; j < n; j++) { const k = (j + 1) % n; sb.quad([ring[j * 2], -1.9, ring[j * 2 + 1]], [ring[k * 2], -1.9, ring[k * 2 + 1]], [ring[k * 2], 0.02, ring[k * 2 + 1]], [ring[j * 2], 0.02, ring[j * 2 + 1]], conc); }
      if (walk) { const pos = [], uv = [], idx = []; for (let j = 0; j <= n; j++) { const k = j % n, a = [walk[0][k * 2], walk[0][k * 2 + 1]], b = [walk[1][k * 2], walk[1][k * 2 + 1]]; pos.push(a[0], 0.03, a[1], b[0], 0.03, b[1]); uv.push(a[0] / 3.2, a[1] / 3.2, b[0] / 3.2, b[1] / 3.2); if (j) idx.push(j * 2 - 2, j * 2 - 1, j * 2, j * 2 - 1, j * 2 + 1, j * 2); if (j < n && j % 3 === 0) { sb.cyl(a[0], 0, a[1], 0.07, 0.9, dark); gw.box(a[0], 0.95, a[1], 0.2, 0.1, 0.2, 0, white); } } put(geo(pos, uv, idx), pave); }
    };
    island(oval(0, -150, 360, 115, 4, 96), [oval(0, -150, 360, 115, 4, 96, 0.988), oval(0, -150, 360, 115, 4, 96, 0.962)]); island(oval(-95, 25, 80, 58, 2.4, 56));
    { const out = [], hole = []; for (let j = 0; j < 48; j++) { const a = j / 48 * 6.2832; out.push(Math.cos(a) * 3400, Math.sin(a) * 3400); } for (let j = 0; j < 72; j++) { const a = j / 72 * 6.2832, q = 610 + 46 * Math.sin(a * 3 + 0.6) + 28 * Math.sin(a * 7); hole.push(Math.cos(a) * q, 20 + Math.sin(a) * q); } addFlat([[out, hole]], -0.5, shore, 1 / 9, root); }

    // ---- a skyline across the water: glass towers with lit windows, lights at the tops, a few with a line of light up one corner
    const fac = (() => {
      const c = mkCanvas(256, 256), e = mkCanvas(256, 256), g = c.getContext('2d'), ge = e.getContext('2d'), q = mulberry(77), cw = 256 / 12, rh = 256 / 24; g.fillStyle = '#131a22'; g.fillRect(0, 0, 256, 256); ge.fillStyle = '#000'; ge.fillRect(0, 0, 256, 256);
      for (let row = 0; row < 24; row++) for (let cl = 0; cl < 12; cl++) { const x = cl * cw + 2.5, y = row * rh + 2.5, lit = q(); g.fillStyle = q() < 0.5 ? '#22303c' : '#2a3a48'; g.fillRect(x, y, cw - 5, rh - 5); if (lit < 0.2) { ge.globalAlpha = 0.45 + q() * 0.55; ge.fillStyle = lit < 0.14 ? 'rgb(255,216,160)' : 'rgb(196,228,255)'; ge.fillRect(x, y, cw - 5, rh - 5); } }
      return { map: texFrom(c, { repeat: true }), emi: texFrom(e, { repeat: true }) };
    })();
    const towerMats = [0xffffff, 0xf2cfa6, 0xcfdcea].map((tint, k) => std({ map: fac.map, color: tint, emissiveMap: fac.emi, emissive: 0xffffff, emissiveIntensity: 0.7, roughness: k === 2 ? 0.45 : 0.22, metalness: k === 2 ? 0.4 : 0.8, envMapIntensity: 1.3, side: DS })), tws = [new QB(), new QB(), new QB()], tops = [];
    const block = (tq, x, z, w, d, y0, y1, rot) => {      // four glass walls and a roof
      const c = Math.cos(rot), s = Math.sin(rot), q = [[-w / 2, -d / 2], [w / 2, -d / 2], [w / 2, d / 2], [-w / 2, d / 2]].map(p => [x + p[0] * c - p[1] * s, z + p[0] * s + p[1] * c]);
      for (let k = 0; k < 4; k++) { const a = q[k], b = q[(k + 1) % 4], len = Math.hypot(b[0] - a[0], b[1] - a[1]); tq.wall(a, b, y0, y1, [0, y0 / 60, len / 30, y1 / 60]); }
      tq.quadUp([q[0][0], y1, q[0][1]], [q[1][0], y1, q[1][1]], [q[2][0], y1, q[2][1]], [q[3][0], y1, q[3][1]], [0.001, 0.001, 0.004, 0.004]); return q;
    };
    const tower = (x, z, w, d, hgt, rot, neon, kind) => {  // tall ones step in near the top; the tallest carry a mast
      const tq = tws[kind % 3], step = hgt > 110 ? hgt * (0.66 + r() * 0.12) : hgt, q = block(tq, x, z, w, d, -2, step, rot);
      if (step < hgt) { block(tq, x, z, w * 0.62, d * 0.62, step, hgt, rot); if (hgt > 240) { sb.box(x, hgt + 22, z, 1.6, 44, 1.6, rot, dark); tops.push(x, hgt + 45, z); } else tops.push(x, hgt + 4, z); }
      if (neon) (neon > 1 ? gp : gc).box(q[0][0], step * 0.5, q[0][1], 1.4, step * 0.96, 1.4, rot, white);
    };
    for (let k = 0; k < 118; k++) { const a = r() * 6.2832, rad = 690 + r() * r() * 540, big = k < 7; tower(Math.cos(a) * rad, 20 + Math.sin(a) * rad, (big ? 36 : 24) + r() * 34, 22 + r() * 28, big ? 280 + r() * 120 : 46 + Math.pow(r(), 2.2) * 240, r() * 1.57, r() < 0.3 ? (r() < 0.5 ? 1 : 2) : 0, Math.floor(r() * 3)); }
    for (let k = 0; k < 70; k++) { const a = r() * 6.2832, rad = 668 + r() * 120; tower(Math.cos(a) * rad, 20 + Math.sin(a) * rad, 40 + r() * 60, 26 + r() * 30, 14 + r() * 30, r() * 1.57, 0, Math.floor(r() * 3)); }   // lower blocks along the waterfront
    tower(-170, -246, 48, 18, 34, 0, 1, 0); tower(40, -250, 64, 16, 24, 0, 0, 2); tower(236, -244, 40, 20, 46, 0, 2, 1);      // and a few behind the grandstand
    tws.forEach((tq, k) => tq.mesh(towerMats[k], { parent: root, cast: false }));

    // ---- the road: tarmac, a darker edge out to the walls, lines and kerbs made of light, the checkered line and the grid
    put(strip(-HW, HW, 0.03, 1 / 7), tarmac); put(strip(HW, SH, 0.03, 1 / 7), edgeMat); put(strip(-SH, -HW, 0.03, 1 / 7), edgeMat);
    for (let i = 0; i < N; i++) for (const sd of [-1, 1]) {
      lp.quad(p3(i, sd * (HW - 0.4), 0.05), p3(i, sd * (HW - 0.22), 0.05), p3(i + 1, sd * (HW - 0.22), 0.05), p3(i + 1, sd * (HW - 0.4), 0.05), iceL);
      if (ZONE[i]) lp.quad(p3(i, sd * (HW - 0.1), 0.055), p3(i, sd * (HW + 1.15), 0.055), p3(i + 1, sd * (HW + 1.15), 0.055), p3(i + 1, sd * (HW - 0.1), 0.055), i % 2 ? pinkL : iceL);
    }
    for (let a = 0; a < 2; a++) for (let b = 0; b < 20; b++) { const d0 = -HW + b * 0.65, s0 = -0.65 + a * 0.65; lp.quad(P3(s0, d0, 0.055), P3(s0, d0 + 0.65, 0.055), P3(s0 + 0.65, d0 + 0.65, 0.055), P3(s0 + 0.65, d0, 0.055), (a + b) % 2 ? black : white); }
    for (let k = 0; k < 6; k++) { const s = slotS(k) + 2.5, d = slotD(k), y = 0.055; lp.quad(P3(s, d - 1.35, y), P3(s, d + 1.35, y), P3(s + 0.16, d + 1.35, y), P3(s + 0.16, d - 1.35, y), cyanL); for (const e of [-1.35, 1.2]) lp.quad(P3(s - 1.3, d + e, y), P3(s - 1.3, d + e + 0.15, y), P3(s, d + e + 0.15, y), P3(s, d + e, y), cyanL); }
    put(lp.geom(), led, { receive: false });

    // ---- walls with a strip of light along them (cyan on the left, pink on the right); where the road leaves the ground, the side and underside of the deck, and piers
    const up = i => !LAND[((i % N) + N) % N];
    for (let i = 0; i < N; i++) for (const sd of [-1, 1]) {
      const a = p3(i, sd * SH), b = p3(i + 1, sd * SH), a2 = p3(i, sd * DK), b2 = p3(i + 1, sd * DK), e = up(i) || up(i + 1), ya = e ? a2[1] - 1.3 : 0, yb = e ? b2[1] - 1.3 : 0, gl = sd < 0 ? gc : gp, a1 = p3(i, sd * (SH - 0.03)), b1 = p3(i + 1, sd * (SH - 0.03));
      wb.quad(a, b, [b[0], b[1] + 0.95, b[2]], [a[0], a[1] + 0.95, a[2]], graphite); wb.quad([a[0], a[1] + 0.95, a[2]], [b[0], b[1] + 0.95, b[2]], [b2[0], b2[1] + 0.95, b2[2]], [a2[0], a2[1] + 0.95, a2[2]], graphite);
      gl.quad([a1[0], a1[1] + 0.66, a1[2]], [b1[0], b1[1] + 0.66, b1[2]], [b1[0], b1[1] + 0.82, b1[2]], [a1[0], a1[1] + 0.82, a1[2]], white);
      sb.quad([a2[0], ya, a2[2]], [b2[0], yb, b2[2]], [b2[0], b2[1] + 0.95, b2[2]], [a2[0], a2[1] + 0.95, a2[2]], comp);
      if (e) { const o = sd * 0.03; gw.quad([a2[0] + RX[i] * o, ya, a2[2] + RZ[i] * o], [b2[0] + RX[(i + 1) % N] * o, yb, b2[2] + RZ[(i + 1) % N] * o], [b2[0] + RX[(i + 1) % N] * o, yb + 0.16, b2[2] + RZ[(i + 1) % N] * o], [a2[0] + RX[i] * o, ya + 0.16, a2[2] + RZ[i] * o], white); }
    }
    for (const [i0, i1] of runs(up)) put(strip(-DK, DK, -1.3, 1 / 7, i0, i1), under, { cast: true });
    for (let i = 0; i < N; i += 14) if (Y[i] > 2.4) { sb.box(X[i], (Y[i] - 1.3 - 1.9) / 2, Z[i], 2.3, Y[i] - 1.3 + 1.9, 3.8, H[i], conc); sb.box(X[i], Y[i] - 1.3 - 0.6, Z[i], DK * 2 - 2.6, 1.2, 2.6, H[i], conc); }

    // ---- ribs of light over three stretches, and two great rings the road passes through
    const rib = (s, glow) => {
      at(s, 0, tmp); const h = tmp.h, x0 = tmp.x, z0 = tmp.z, y0 = tmp.y, bk = tmp.b, R = SH + 0.55, n = 14, pts = [];
      for (let k = 0; k <= n; k++) { const a = Math.PI * k / n, d = -R * Math.cos(a); pts.push([d, y0 + bk * d + 0.95 + 7.6 * Math.pow(Math.sin(a), 0.8)]); }
      for (let k = 0; k < n; k++) {
        const d0 = pts[k][0], ya = pts[k][1], d1 = pts[k + 1][0], yb = pts[k + 1][1], len = Math.hypot(d1 - d0, yb - ya), rz = Math.atan2(yb - ya, d1 - d0); let dm = (d0 + d1) / 2, ym = (ya + yb) / 2;
        wb.box(x0 + Math.cos(h) * dm, ym, z0 - Math.sin(h) * dm, len + 0.14, 0.42, 0.8, h, graphite, 0, rz);
        let nx = -(yb - ya) / len, ny = (d1 - d0) / len; if (-dm * nx + (y0 + 3.5 - ym) * ny < 0) { nx = -nx; ny = -ny; } dm += nx * 0.27; ym += ny * 0.27;
        glow.box(x0 + Math.cos(h) * dm, ym, z0 - Math.sin(h) * dm, len, 0.07, 0.24, h, white, 0, rz);
      }
    };
    for (const [s0, s1, gap, glow] of [[900, 1092, 16, gc], [1150, 1345, 15, gp], [1696, 1806, 18, gc]]) for (let s = s0; s <= s1; s += gap) rib(s, glow);
    const ringMat = std({ color: 0x1c2026, roughness: 0.3, metalness: 0.8 });
    for (const [s, glow] of [[840, glowC], [1410, glowP]]) { at(s, 0, tmp); for (const [rad, tube, mat] of [[13.4, 0.8, ringMat], [12.52, 0.13, glow]]) { const m = new THREE.Mesh(new THREE.TorusGeometry(rad, tube, 10, 80), mat); m.position.set(tmp.x, tmp.y + 6.6, tmp.z); m.rotation.y = tmp.h; m.castShadow = mat === ringMat; root.add(m); } }

    // ---- signs: one sheet for the banner, the boards, the corner arrows, the braking distances, the numbers on the rivals' roofs and the big screen
    const sheet = (() => {
      const c = mkCanvas(1024, 1024), g = c.getContext('2d'); g.textAlign = 'center'; g.textBaseline = 'middle';
      g.fillStyle = '#e02a80'; g.fillRect(0, 0, 1024, 128); for (const x0 of [0, 896]) for (let i = 0; i < 4; i++) for (let j = 0; j < 4; j++) { g.fillStyle = (i + j) % 2 ? '#15161a' : '#fff'; g.fillRect(x0 + i * 32, j * 32, 32, 32); }
      g.fillStyle = '#fff'; g.font = '900 84px system-ui,sans-serif'; g.fillText('CASCADE SKYWAY', 512, 68, 730);
      [['CASCADE', '#0b0f14', '#ff5fa8'], ['SKYWAY', '#0b0f14', '#5ff0ff'], ['KRK 2026', '#f3f3ee', '#1c3fae'], ['EAT OUT', '#119c9c', '#fff']].forEach((a, k) => { const x = (k % 2) * 512, y = 128 + Math.floor(k / 2) * 102; g.fillStyle = a[1]; g.fillRect(x, y, 512, 102); g.fillStyle = a[2]; g.font = '900 72px system-ui,sans-serif'; g.fillText(a[0], x + 256, y + 56, 460); });
      g.fillStyle = '#090c11'; g.fillRect(0, 332, 512, 256); g.fillStyle = '#5ff0ff'; for (let k = 0; k < 3; k++) { const x = 34 + k * 160; g.beginPath(); g.moveTo(x, 352); g.lineTo(x + 66, 352); g.lineTo(x + 140, 460); g.lineTo(x + 66, 568); g.lineTo(x, 568); g.lineTo(x + 74, 460); g.closePath(); g.fill(); }
      ['150', '100', '50'].forEach((t, k) => { const x = 512 + k * 168; g.fillStyle = '#090c11'; g.fillRect(x, 332, 160, 160); g.strokeStyle = '#5ff0ff'; g.lineWidth = 7; g.strokeRect(x + 5, 337, 150, 150); g.fillStyle = '#eafcff'; g.font = '900 80px system-ui,sans-serif'; g.fillText(t, x + 80, 416, 128); });
      DRIVERS.forEach((d, k) => { const x = k * 128; g.fillStyle = '#f6f6f2'; g.beginPath(); g.arc(x + 64, 664, 60, 0, 6.2832); g.fill(); g.fillStyle = '#15161a'; g.font = '900 74px system-ui,sans-serif'; g.fillText(String(d[1]), x + 64, 669, 96); });
      g.fillStyle = '#080b10'; g.fillRect(0, 740, 832, 260); g.strokeStyle = '#5ff0ff'; g.lineWidth = 5; g.strokeRect(14, 754, 804, 232); g.fillStyle = '#fff'; g.font = '900 120px system-ui,sans-serif'; g.fillText('CASCADE', 416, 836, 720); g.fillStyle = '#ff5fa8'; g.font = '900 88px system-ui,sans-serif'; g.fillText('SKYWAY', 416, 934, 720);
      return texFrom(c, { aniso: 8 });
    })();
    const uv = (x, y, w, h, flip) => flip ? [(x + w) / 1024, 1 - (y + h) / 1024, x / 1024, 1 - y / 1024] : [x / 1024, 1 - (y + h) / 1024, (x + w) / 1024, 1 - y / 1024];
    const litMat = std({ map: sheet, alphaTest: 0.5, roughness: 0.55, side: DS, emissiveMap: sheet, emissive: 0xffffff, emissiveIntensity: 0.5 }), lg = new QB();
    const banner = (s, y, push) => { at(s, 0, tmp); const h = tmp.h, hd = h / D2R, x0 = tmp.x, z0 = tmp.z, yy = tmp.y + y; for (let k = -0.5; k <= 0.5; k++) for (const f of [0, 180]) lg.sign(x0 + Math.cos(h) * k * 9.4, yy, z0 - Math.sin(h) * k * 9.4, hd + f, 9.4, 1.18, uv(0, 0, 1024, 128), push); };
    for (let i = 0; i < N; i++) {
      if (ARW[i] && i % 5 === 0) { const q = p3(i, ARW[i] * (SH - 0.04), 1.0); lg.sign(q[0], q[1], q[2], H[i] / D2R - 90 * ARW[i], 3.0, 1.5, uv(0, 332, 512, 256, ARW[i] > 0), 0.02); }
      if (ARW[i] && !ARW[(i + N - 1) % N]) [150, 100, 50].forEach((m, k) => { at((i + 12) * ds - m - 10, ARW[i] * (SH - 0.3), tmp); lg.sign(tmp.x, tmp.y + 1.0, tmp.z, tmp.h / D2R + 180, 1.2, 1.2, uv(512 + k * 168, 332, 160, 160), 0.02); });
      if (i % 26 === 13) for (const sd of [-1, 1]) { let clear = true; for (let k = -6; k <= 6; k++) if (ARW[(i + k + N) % N]) clear = false; if (!clear || (sd > 0 && (i < 56 || i > N - 46))) continue; const a = Math.floor(r() * 4), q = p3(i, sd * (SH - 0.04), 1.0); lg.sign(q[0], q[1], q[2], H[i] / D2R - 90 * sd, 7.2, 1.44, uv((a % 2) * 512, 128 + Math.floor(a / 2) * 102, 512, 102), 0.02); }
    }

    // ---- the start: a gantry over the line with the five lights, seen from the grid
    {
      at(0, 0, tmp); const h = tmp.h, x0 = tmp.x, z0 = tmp.z, span = SH + 0.9, bx = x0 - Math.sin(h) * 0.62, bz = z0 - Math.cos(h) * 0.62;
      for (const sd of [-1, 1]) { at(0, sd * span, tmp); wb.box(tmp.x, 3.9, tmp.z, 0.8, 7.8, 0.8, h, graphite); gc.box(tmp.x - Math.sin(h) * 0.42, 3.9, tmp.z - Math.cos(h) * 0.42, 0.12, 7.4, 0.05, h, white); }
      wb.box(x0, 7.0, z0, span * 2 + 0.8, 1.5, 0.9, h, graphite); banner(0, 6.42, 0.47); gw.box(x0, 6.2, z0, span * 2 - 0.4, 0.06, 0.5, h, white); wb.box(bx, 5.35, bz, 6.0, 1.05, 0.3, h, black);
      const lg0 = new THREE.SphereGeometry(0.36, 14, 10);
      for (let k = 0; k < 5; k++) { const m = new THREE.Mesh(lg0, new THREE.MeshStandardMaterial({ color: C(0x3a0b0e), emissive: C(0xff1a1a), emissiveIntensity: 0, roughness: 0.4 })); m.position.set(bx + Math.cos(h) * (k - 2) * 1.1 - Math.sin(h) * 0.12, 5.35, bz - Math.sin(h) * (k - 2) * 1.1 - Math.cos(h) * 0.12); root.add(m); lamps.push(m); }
    }
    // ---- main grandstand on the outside of the start straight, with people in it; a big screen at the end of the straight
    {
      at(20, 0, tmp); const h = tmp.h, len = 180, rows = 9, base = SH + 4, tops2 = [0xe02a80, 0xf3f3ee, 0x3b4046], crowd = [], tint = [], heads = [], skin = [], skins = [0xf1c9a5, 0xd9a47a, 0xb07c52, 0x7a5236, 0xe8b891, 0x5c3d28], togs = [0xd9d9d4, 0x30343a, 0x9c1f24, 0x2a4b7c, 0xe8c84a, 0x3e7d4a, 0xff5fa8, 0xf2f2f0, 0x6a4a8c, 0xd0763a, 0x86b8de, 0x202226];
      for (let k = 0; k < rows; k++) {
        const d = -(base + 0.75 + k * 1.5), top = 1.0 + k * 0.5; at(20, d, tmp); sb.box(tmp.x, top / 2, tmp.z, 1.5, top, len, h, conc);
        for (let b = 0; b < 6; b++) { at(20 - len / 2 + 15 + b * 30, d + 0.1, tmp); sb.box(tmp.x, top + 0.05, tmp.z, 1.0, 0.1, 29.2, h, col(tops2[b % 3])); }
        for (let a = -len / 2 + 0.6; a < len / 2 - 0.6; a += 0.6) if (r() < 0.62) { at(20 + a, d + 0.05 + (r() - 0.5) * 0.2, tmp); const tall = 0.52 + r() * 0.14; crowd.push(mtx(tmp.x, top + 0.1 + tall / 2, tmp.z, h + (r() - 0.5) * 0.5, 0.4, tall, 0.26, 0, (r() - 0.5) * 0.16)); heads.push(mtx(tmp.x, top + 0.1 + tall + 0.1, tmp.z, r() * 6.283, 1, 1.1, 1)); tint.push(col(togs[Math.floor(r() * togs.length)])); skin.push(col(skins[Math.floor(r() * skins.length)])); }
      }
      const back = -(base + rows * 1.5 + 0.3); at(20, back, tmp); wb.box(tmp.x, 5.3, tmp.z, 0.5, 10.6, len, h, graphite);
      at(20, -(base + 7.4), tmp); wb.box(tmp.x, 10.8, tmp.z, 13.4, 0.36, len + 2, h, graphite); at(20, -(base + 0.9), tmp); gp.box(tmp.x, 10.6, tmp.z, 0.16, 0.1, len + 1, h, white); at(20, -(base + 3.2), tmp); gw.box(tmp.x, 10.58, tmp.z, 0.4, 0.06, len - 6, h, white);
      for (let a = -len / 2; a <= len / 2; a += 30) { at(20 + a, back + 0.6, tmp); wb.box(tmp.x, 5.3, tmp.z, 0.5, 10.6, 0.5, h, graphite); }
      const im = new THREE.InstancedMesh(G.box, std({ roughness: 0.9 }), crowd.length), hm = new THREE.InstancedMesh(new THREE.IcosahedronGeometry(0.115, 1), std({ roughness: 0.8 }), heads.length);
      crowd.forEach((m, i) => { im.setMatrixAt(i, m); im.setColorAt(i, tint[i]); hm.setMatrixAt(i, heads[i]); hm.setColorAt(i, skin[i]); }); for (const o of [im, hm]) { o.frustumCulled = false; o.receiveShadow = true; root.add(o); }
      at(236, -(SH + 15), tmp); const sx = tmp.x, sz = tmp.z, sh = tmp.h; for (const e of [-9, 9]) wb.box(sx + Math.cos(sh) * e, 3, sz - Math.sin(sh) * e, 0.6, 6, 0.6, sh, graphite); wb.box(sx, 9.3, sz, 23, 7.4, 0.5, sh, black); lg.sign(sx, 5.8, sz, sh / D2R + 180, 22.4, 7.0, uv(0, 740, 832, 260), 0.27);
    }
    // ---- pit building and its apron on the inside, with a control tower
    {
      at(10, 0, tmp); const h = tmp.h, len = 170, d0 = SH + 6.4, dc = d0 + 5; at(10, dc, tmp); sb.box(tmp.x, 3.1, tmp.z, 10, 6.2, len, h, comp); wb.box(tmp.x, 6.4, tmp.z, 11.6, 0.36, len + 2, h, graphite);
      for (let k = 0; k < 14; k++) { at(10 - len / 2 + 6.1 + k * 12.14, d0 - 0.04, tmp); wb.box(tmp.x, 1.85, tmp.z, 0.12, 3.7, 8.8, h, k % 3 === 1 ? black : graphite); }
      at(10, d0 - 0.06, tmp); gp.box(tmp.x, 4.25, tmp.z, 0.1, 0.16, len, h, white); wb.box(tmp.x, 5.35, tmp.z, 0.14, 1.0, len - 4, h, col(0x27425a)); gw.box(tmp.x, 3.95, tmp.z, 0.16, 0.08, len - 2, h, white);
      at(10 - len / 2 - 8, dc, tmp); sb.box(tmp.x, 8, tmp.z, 10, 16, 10, h, comp); wb.box(tmp.x, 13.2, tmp.z, 10.3, 3.0, 10.3, h, col(0x27425a)); gc.box(tmp.x, 16.1, tmp.z, 10.4, 0.14, 10.4, h, white);
      put(strip(DK, d0, 0.03, 1 / 7, N - 40, N + 50), pave);
    }
    // ---- light spilled on the road by the walls, a wider wash for the night, and all the batches
    const fadeT = (() => { const c = mkCanvas(64, 4), g = c.getContext('2d'), gr = g.createLinearGradient(0, 0, 64, 0); gr.addColorStop(0, 'rgba(255,255,255,0.95)'); gr.addColorStop(0.35, 'rgba(255,255,255,0.34)'); gr.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = gr; g.fillRect(0, 0, 64, 4); return new THREE.CanvasTexture(c); })();
    const bell = (() => { const c = mkCanvas(64, 64), g = c.getContext('2d'), im = g.createImageData(64, 64); for (let y = 0; y < 64; y++) for (let x = 0; x < 64; x++) { const u = (x + 0.5) / 32 - 1, a = Math.pow(Math.max(0, 1 - u * u), 1.4) * (0.72 + 0.28 * Math.cos((y + 0.5) / 64 * 6.2832)), k = (y * 64 + x) * 4; im.data[k] = im.data[k + 1] = im.data[k + 2] = 255; im.data[k + 3] = Math.round(a * 255); } g.putImageData(im, 0, 0); const t = new THREE.CanvasTexture(c); t.wrapT = THREE.RepeatWrapping; return t; })();
    const dot = (() => { const c = mkCanvas(64, 64), g = c.getContext('2d'), gr = g.createRadialGradient(32, 32, 0, 32, 32, 32); gr.addColorStop(0, 'rgba(255,255,255,0.95)'); gr.addColorStop(0.25, 'rgba(255,255,255,0.5)'); gr.addColorStop(0.6, 'rgba(255,255,255,0.13)'); gr.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = gr; g.fillRect(0, 0, 64, 64); return new THREE.CanvasTexture(c); })();
    const add = (map, color) => new THREE.MeshBasicMaterial(Object.assign({ map, color, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, fog: false, side: DS }, offs(4)));
    const washC = add(fadeT, 0x35e6ff), washP = add(fadeT, 0xff3d95), washW = add(bell, 0xffe2b8);
    put(strip(-SH, -(SH - 3.6), 0.07, 0), washC, { receive: false, order: 3 }); put(strip(SH, SH - 3.6, 0.07, 0), washP, { receive: false, order: 3 }); const wash = put(strip(-(HW + 2), HW + 2, 0.065, 0), washW, { receive: false, order: 3 });
    const tg = new THREE.BufferGeometry(); tg.setAttribute('position', new THREE.Float32BufferAttribute(tops, 3));
    const beacons = new THREE.Points(tg, new THREE.PointsMaterial({ map: dot, size: 9, sizeAttenuation: true, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, fog: false, color: 0xff4a3a })); beacons.frustumCulled = false; root.add(beacons);
    lg.mesh(litMat, { parent: root, cast: false }); sb.mesh(solid, { parent: root }); wb.mesh(carbon, { parent: root }); for (const [b, m] of [[gc, glowC], [gp, glowP], [gw, glowW]]) b.mesh(m, { parent: root, cast: false, receive: false });

    // ---- trees on the two islands, clear of the road and the buildings; a light mast in the park
    {
      const far = (x, z) => { let b = 1e18; for (let i = 0; i < N; i += 2) { const d = (x - X[i]) * (x - X[i]) + (z - Z[i]) * (z - Z[i]); if (d < b) b = d; } return Math.sqrt(b); };
      const taken = (x, z) => (z < -180 && z > -212 && x > -85 && x < 165) || (z > -155 && z < -137 && x > -45 && x < 165) || (z < -232 && z > -262 && ((x > -200 && x < -140) || (x > 0 && x < 80) || (x > 210 && x < 262)));   // the stand, the pits, the blocks behind
      const park = (x, z) => Math.pow(Math.abs((x + 95) / 74), 2.4) + Math.pow(Math.abs((z - 25) / 52), 2.4) < 1;
      const Bq = { c0: [], t0: [], k0: [], c1: [], t1: [], k1: [], c2: [], t2: [], k2: [], c3: [], t3: [], k3: [] };
      const plant = (x, z, kind, sc, dist) => {
        const rot = r() * 6.283, gcl = col(TREES.GREEN[kind][Math.floor(r() * TREES.GREEN[kind].length)]), slot = kind + (dist < 90 ? 0 : 2);
        if (kind === 0) { const Hh = (9 + r() * 4) * sc, cw = Hh * 0.34; Bq['c' + slot].push(mtx(x, Hh * 0.66, z, rot, cw * 1.05, cw * 0.95, cw * 1.05)); Bq['t' + slot].push(mtx(x, 0, z, rot, 0.26 * sc, Hh * 0.5, 0.26 * sc)); }
        else { const Hh = (19 + r() * 7) * sc; Bq['c' + slot].push(mtx(x, 0, z, rot, Hh * 0.36, Hh, Hh * 0.36)); Bq['t' + slot].push(mtx(x, 0, z, rot, 0.38 * sc, Hh * 0.3, 0.38 * sc)); }
        Bq['k' + slot].push(gcl);
      };
      for (let k = 0, tries = 0; k < 150 && tries < 3000; tries++) { const x = -350 + r() * 700, z = -262 + r() * 226; if (!isle(x, z, 0.93) || taken(x, z)) continue; const d = far(x, z); if (d < SH + 8) continue; k++; plant(x, z, r() < 0.7 ? 1 : 0, 0.62 + r() * 0.42, d); }
      for (let k = 0, tries = 0; k < 46 && tries < 900; tries++) { const x = -175 + r() * 160, z = -35 + r() * 120; if (!park(x, z) || Math.hypot(x + 95, z - 25) < 9) continue; k++; plant(x, z, r() < 0.6 ? 1 : 0, 0.6 + r() * 0.4, far(x, z)); }
      [[0, TREES.crownD, TREES.trunkG, true], [1, TREES.crownC, TREES.trunkG, true], [2, TREES.loD, TREES.loTrunk, false], [3, TREES.loC, TREES.loTrunk, false]].forEach(([k, crown, trunk, shade]) => {
        const cs = Bq['c' + k], ts = Bq['t' + k]; if (!cs.length) return;
        const cm = new THREE.InstancedMesh(crown, TREES.leafMat, cs.length); cs.forEach((m, i) => { cm.setMatrixAt(i, m); cm.setColorAt(i, Bq['k' + k][i]); }); cm.castShadow = shade; cm.customDepthMaterial = TREES.leafDepth; cm.receiveShadow = false; cm.frustumCulled = false; root.add(cm);
        const tm = new THREE.InstancedMesh(trunk, TREES.barkMat, ts.length); ts.forEach((m, i) => tm.setMatrixAt(i, m)); tm.castShadow = shade; tm.frustumCulled = false; root.add(tm);
      });
      const mast = new PB(); mast.cyl(-95, 0, 25, 0.5, 34, graphite, 0.16); mast.mesh(carbon, { parent: root }); const halo = new THREE.Mesh(new THREE.TorusGeometry(2.6, 0.12, 8, 40).rotateX(Math.PI / 2), glowC); halo.position.set(-95, 30, 25); root.add(halo);
    }

    // ---- the rivals: traffic-grade cars in bright paint with lights, a number on the roof and a glow underneath
    const headMat = std({ color: 0xffffff, emissive: 0xfff1d0, emissiveIntensity: 0, roughness: 0.2 }), tailMat = std({ color: 0x8c1010, emissive: 0xff1616, emissiveIntensity: 0, roughness: 0.3 }), numMat = std({ map: sheet, alphaTest: 0.5, roughness: 0.5, side: DS });
    const beamMat = new THREE.MeshBasicMaterial({ side: DS, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, fog: false, opacity: 0.4, map: (() => { const c = mkCanvas(64, 128), g = c.getContext('2d'); g.save(); g.translate(32, 128); g.scale(1, 3.9); const gr = g.createRadialGradient(0, 0, 1, 0, 0, 31); gr.addColorStop(0, 'rgba(255,244,220,0.5)'); gr.addColorStop(0.45, 'rgba(255,244,220,0.2)'); gr.addColorStop(1, 'rgba(255,244,220,0)'); g.fillStyle = gr; g.fillRect(-32, -33, 64, 33); g.restore(); return new THREE.CanvasTexture(c); })() });
    underTex = (() => { const c = mkCanvas(64, 128), g = c.getContext('2d'); g.save(); g.translate(32, 64); g.scale(1, 2); const gr = g.createRadialGradient(0, 0, 4, 0, 0, 31); gr.addColorStop(0, 'rgba(255,255,255,0.0)'); gr.addColorStop(0.5, 'rgba(255,255,255,0.55)'); gr.addColorStop(0.72, 'rgba(255,255,255,0.3)'); gr.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = gr; g.fillRect(-32, -32, 64, 64); g.restore(); return new THREE.CanvasTexture(c); })();
    underGeo = new THREE.PlaneGeometry(4.0, 7.0).rotateX(-Math.PI / 2); glowOf = hex => add(underTex, hex);
    const beamGeo = new THREE.PlaneGeometry(7, 17).rotateX(Math.PI / 2), unit = new THREE.BoxGeometry(1, 1, 1), beams = [];
    DRIVERS.forEach((d, k) => {
      const cg = carGeometry(d[2], 1), g = new THREE.Group(), paint = std({ color: d[3], roughness: 0.3, metalness: 0.55, envMapIntensity: 1.25 }); g.rotation.order = 'YXZ';
      const a = new THREE.Mesh(cg.paint, paint), b = new THREE.Mesh(cg.low, carDetailMat), gl = new THREE.Mesh(cg.glass, carGlassMat), ao = new THREE.Mesh(carAOGeo(cg), carAOMat); a.castShadow = b.castShadow = true; a.receiveShadow = b.receiveShadow = gl.receiveShadow = true; ao.renderOrder = 2; g.add(a); g.add(b); g.add(gl); g.add(ao);
      for (const sx of [-1, 1]) { const hl = new THREE.Mesh(unit, headMat); hl.scale.set(cg.hl.w - 0.08, cg.hl.h, 0.03); hl.position.set(sx * (cg.hl.x - 0.04), cg.hl.y, cg.zF + 0.004); g.add(hl); const tl = new THREE.Mesh(unit, tailMat); tl.scale.set(cg.tl.w - 0.04, cg.tl.h, 0.03); tl.position.set(sx * cg.tl.x, cg.tl.y, cg.zR - 0.004); g.add(tl); }
      const bm = new THREE.Mesh(beamGeo, beamMat); bm.position.set(0, 0.17, cg.zF + 8.6); bm.renderOrder = 4; g.add(bm); beams.push(bm);
      const glow = new THREE.Mesh(underGeo, glowOf(d[3])); glow.position.set(0, 0.05, (cg.zF + cg.zR) / 2); glow.renderOrder = 3; g.add(glow);
      const zc = (cg.zc0 + cg.zc1) / 2, q = new QB(); q.decal(0, zc, 0, 0.8, 0.8, uv(k * 128, 600, 128, 128), cg.S.topY(zc, 0) + 0.016); g.add(new THREE.Mesh(q.geom(), numMat));
      root.add(g); rivals.push({ name: d[0], num: d[1], tint: d[3], paint, glow, pace: PACES[k], slot: k, g, hl: (cg.zF - cg.zR) / 2, s: 0, d: 0, v: 0, vd: 0, lane: 0, react: 0, fin: 0, x: 0, y: 0, z: 0, h: 0, me: false, rk: -1, tagOp: -1, tagRk: -1 });
    });

    // ---- what changes with the time of day: how hard the lights are working
    const night = t => {
      const n = t.night, k = n >= 1 ? 1 : n > 0 ? 0.66 : 0.2; lightK = k;
      glowC.emissiveIntensity = glowP.emissiveIntensity = n >= 1 ? 1.45 : n > 0 ? 2.1 : 1.0; glowW.emissiveIntensity = n >= 1 ? 1.3 : n > 0 ? 1.9 : 0.8; led.color.setScalar(n >= 1 ? 0.92 : n > 0 ? 1.06 : 0.9);   /* set against the exposure of each time of day, so the colors stay colors */
      washC.opacity = washP.opacity = 0.62 * k; wash.visible = n >= 1; washW.opacity = 0.3;   // (these three were once swallowed by a comment on the line above, which left the whole road washed white at every time of day)
      tarmac.emissiveIntensity = n >= 1 ? 0.07 : 0; litMat.emissiveIntensity = 0.25 + 0.85 * k; for (const m of towerMats) m.emissiveIntensity = n >= 1 ? 1.3 : n > 0 ? 0.95 : 0.05; beacons.visible = n > 0;
      headMat.emissiveIntensity = n > 0 ? 4.5 : 0; tailMat.emissiveIntensity = n > 0 ? 1.7 : 0; for (const b of beams) b.visible = n > 0; beamMat.opacity = n >= 1 ? 0.42 : 0.16;
      for (const c of rivals) c.glow.material.opacity = 0.85 * k; if (heroGlow) heroGlow.material.opacity = 0.85 * k;
    };
    NIGHT.hooks.push(night); night(TOD);

    // ---- the little map (the whole lap, north up), the standings and the name tags
    { let x0 = 1e9, x1 = -1e9, z0 = 1e9, z1 = -1e9; for (let i = 0; i < N; i++) { x0 = Math.min(x0, X[i]); x1 = Math.max(x1, X[i]); z0 = Math.min(z0, Z[i]); z1 = Math.max(z1, Z[i]); }
      const k = 2 * 170 / Math.hypot(x1 - x0, z1 - z0), cx = (x0 + x1) / 2, cz = (z0 + z1) / 2; mfit = { k, X: x => 184 + (x - cx) * k, Y: z => 184 - (z - cz) * k };
      mpath = new Path2D(); for (let i = 0; i <= N; i += 2) { const j = i % N; i ? mpath.lineTo(mfit.X(X[j]), mfit.Y(Z[j])) : mpath.moveTo(mfit.X(X[j]), mfit.Y(Z[j])); } mpath.closePath(); }
    for (const c of [me, ...rivals]) { const li = mk('li', c.me ? 'you' : ''); li.appendChild(mk('span', 'n', '')); c.chip = li.appendChild(mk('i')); li.appendChild(mk('span', 'who', c.name)); c.gapEl = li.appendChild(mk('span', 'g', '')); c.row = li; el.tower.appendChild(li); }
    for (const c of rivals) { const t = mk('span'); c.tagPos = t.appendChild(mk('b', '', '')); c.tagChip = t.appendChild(mk('i')); t.appendChild(document.createTextNode(c.name)); c.tag = t; el.tags.appendChild(t); }
    // racing yourself: a tag for each ghost, and a row for each in the list on the left (its lap time, and how far ahead of it or behind you are)
    for (let k = 0; k < GN; k++) {
      const tag = mk('span', 'ghost'); tag.appendChild(mk('i')).style.background = MEDAL_CSS[k]; tag.appendChild(mk('b', '', GNAME[k])); const tx = tag.appendChild(document.createTextNode('')); el.tags.appendChild(tag);
      const li = mk('li', 'gh'); li.appendChild(mk('span', 'n', k + 1)); li.appendChild(mk('i')).style.background = MEDAL_CSS[k]; const who = li.appendChild(mk('span', 'who', '')), gap = li.appendChild(mk('span', 'g', '')); li.style.transform = 'translateY(' + k * 27 + 'px)'; li.style.display = 'none'; el.tower.appendChild(li);
      gui.push({ tag, tx, li, who, gap, op: -1, z: 0, t: '', g: '', cls: 'g' });
    }
  }

  // ----------------------------------------------------------------------------- the race
  const mk = (tag, cls, text) => { const e = document.createElement(tag); if (cls) e.className = cls; if (text !== undefined) e.textContent = text; return e; };
  const el = { pos: $('rPos'), of: $('rOf'), lap: $('rLap'), lapN: $('rLapN'), endK: $('rEndK'), time: $('rTime'), best: $('rBest'), lights: $('rLights'), msg: $('rMsg'), end: $('rEnd'), endT: $('rEndT'), endS: $('rEndS'), rows: $('rRows'), again: $('rAgain'), tower: $('rTower'), tags: $('rTags') };
  const ORD = n => n + (n % 10 === 1 && n !== 11 ? 'st' : n % 10 === 2 && n !== 12 ? 'nd' : n % 10 === 3 && n !== 13 ? 'rd' : 'th');
  const fmt = t => { const m = Math.floor(t / 60), s = t - m * 60; return m + ':' + (s < 10 ? '0' : '') + s.toFixed(2); };
  const me = { name: ME, me: true, prog: 0, sl: 0, i: 0, d: 0, v: 0, y: 0, lap: 0, lapT0: 0, best: 0, fin: 0, wrong: 0, rk: -1 }, last = {}, v3 = new THREE.Vector3();
  let laps = 3, lvl = 1, state = 'off', clock = 0, raceT = 0, goAt = 0, lit = -1, doneT = 0, msgT = 0, towerT = 0, finalAt = 0, lightsOff = 0, lightK = 0.66, saved = null, todBefore = null, hooks = { finish: null }, order = [];
  // Racing yourself: no rivals on the track. Every lap is taped as it is driven (where the car was, ten times a second, from one crossing of the line to the next), and
  // the three quickest laps on tape are driven again by see-through cars, the ghosts, which all set off as you cross the line. A lap quick enough takes its place among
  // the three, and the slowest of them is forgotten. The glow under each says which lap it is: gold for the best, then silver, then bronze.
  const GDT = 0.1, GMAX = 300, GN = 3, GNAME = ['Best', '2nd', '3rd'], MEDAL = [0xffcf4a, 0xd4dde8, 0xe58a4e], MEDAL_CSS = ['#ffcf4a', '#d4dde8', '#e58a4e'], GOPA = [0.6, 0.5, 0.42], pv = { x: 0, z: 0, h: 0, t: 0 }, gui = [];
  const signed = q => (q < 0 ? '\u2212' : '+') + Math.abs(q).toFixed(2);
  let solo = false, ghosts = [], gcars = [], tape = null, gapT = 0, gapS = '', gapUp = false, best0 = 0, lapTimes = [], lapGhost = [];
  const gTime = (g, k) => k < g.n - 1 ? k * GDT : g.t;       // when each point on a tape was reached: every tenth of a second, and the last one as the line was crossed
  function ghostOf(o) {           // a lap as it is kept (whole numbers: 5 cm, thousandths of a radian) made ready to be driven again
    if (!o || !Array.isArray(o.p) || !(o.t > 0)) return null; const n = Math.floor(o.p.length / 3); if (n < 20) return null;
    const g = { t: o.t, car: CAR_SPEC[o.car] ? o.car : 'sedan', color: o.c, n, X: new Float32Array(n), Z: new Float32Array(n), H: new Float32Array(n), S: new Float32Array(n), src: o }; let i = -1, sl = 0, sum = 0;
    for (let k = 0; k < n; k++) { g.X[k] = o.p[3 * k] / 20; g.Z[k] = o.p[3 * k + 1] / 20; g.H[k] = o.p[3 * k + 2] / 1000; locate(g.X[k], g.Z[k], i, loc2); i = loc2.i; if (k) { let d = loc2.s - sl; if (d > L / 2) d -= L; else if (d < -L / 2) d += L; if (d > 0) sum += d; } sl = loc2.s; g.S[k] = sum; }
    const f = L / (sum || L); for (let k = 0; k < n; k++) g.S[k] *= f;      // how far round the lap it had got at each point, from nothing at the line to the whole lap
    return g;
  }
  function ghostAt(g, t, o) {     // where the ghost is t seconds into its lap
    const k = clamp(Math.floor(t / GDT), 0, g.n - 2), t0 = k * GDT, f = clamp((t - t0) / Math.max(1e-4, gTime(g, k + 1) - t0), 0, 1);
    o.x = g.X[k] + (g.X[k + 1] - g.X[k]) * f; o.z = g.Z[k] + (g.Z[k + 1] - g.Z[k]) * f; o.h = g.H[k] + wrapA(g.H[k + 1] - g.H[k]) * f; return o;
  }
  function ghostDrop(c) { root.remove(c.g); c.m.dispose(); c.glow.material.dispose(); }
  function ghostClear() { for (const c of gcars) ghostDrop(c); gcars = []; for (const u of gui) { u.li.style.display = 'none'; if (u.op !== 0) { u.tag.style.opacity = 0; u.op = 0; } } }
  function ghostCar(gh) {         // a see-through car in the shape and the color of the car that set the lap
    const cg = carGeometry(gh.car, 1), g = new THREE.Group(), tint = C(gh.color).lerp(new THREE.Color(1, 1, 1), 0.45), m = new THREE.MeshStandardMaterial({ color: tint, emissive: tint.clone().multiplyScalar(0.32), roughness: 0.35, metalness: 0.1, transparent: true, opacity: 0, depthWrite: false });
    for (const geo of [cg.paint, cg.low, cg.glass]) { const o = new THREE.Mesh(geo, m); o.renderOrder = 5; g.add(o); }
    const glow = new THREE.Mesh(underGeo, glowOf(0xffffff)); glow.position.set(0, 0.05, (cg.zF + cg.zR) / 2); glow.renderOrder = 3; g.add(glow);
    g.rotation.order = 'YXZ'; g.visible = false; root.add(g); return { g, m, glow, base: tint, car: gh.car, color: gh.color, i: -1, a: 0, k: 0, gap: null, p: { x: 0, y: 0, z: 0, h: 0 } };
  }
  function ghostCars() {          // a car for each lap kept, the quickest first (one already built in the same shape and color is used again), and their times in the list
    if (!solo) { ghostClear(); return; } const old = gcars; gcars = [];
    ghosts.forEach((gh, k) => { const j = old.findIndex(c => c && c.car === gh.car && c.color === gh.color), c = j >= 0 ? old[j] : ghostCar(gh); if (j >= 0) old[j] = null; c.i = -1; c.a = 0; c.k = 0; c.gap = null; c.g.visible = false; const md = C(MEDAL[k]); c.glow.material.color.copy(md); c.m.color.copy(c.base).lerp(md, 0.55); c.m.emissive.copy(md).multiplyScalar(0.42); gcars.push(c); });   /* which lap it is shows in the car itself as well as in the glow under it: three ghosts in the same car would otherwise look alike */
    for (const c of old) if (c) ghostDrop(c);
    gui.forEach((u, k) => { const gh = ghosts[k], s = gh ? fmt(gh.t) : ''; u.li.style.display = gh ? '' : 'none'; if (s !== u.t) { u.t = s; u.who.textContent = s; u.tx.nodeValue = s ? ' ' + s : ''; } if (!gh && u.op !== 0) { u.tag.style.opacity = 0; u.op = 0; } });
  }
  function taping(x, z, h, t) {   // add the tenths of a second that have passed since the last step, on the way to (x, z, h) at lap time t
    const t0 = pv.t - me.lapT0; while (tape.n * GDT <= t && tape.n < GMAX / GDT + 2) { const f = clamp((tape.n * GDT - t0) / Math.max(1e-6, t - t0), 0, 1); tape.p.push(Math.round((pv.x + (x - pv.x) * f) * 20), Math.round((pv.z + (z - pv.z) * f) * 20), Math.round((pv.h + wrapA(h - pv.h) * f) * 1000)); tape.n++; }
  }
  // Reset ghosts: forgets every lap on tape, so the next lap driven is the new best. It asks once more first, since it can't be undone.
  const wipeT = {};
  function wipe(b) {
    clearTimeout(wipeT[b.id]); const back = () => { b.classList.remove('sure'); b.disabled = false; b.firstChild.textContent = 'Reset ghosts'; };
    if (!b.classList.contains('sure')) { if (!ghosts.length) { b.firstChild.textContent = 'No ghosts yet'; wipeT[b.id] = setTimeout(back, 1800); return; } b.classList.add('sure'); b.firstChild.textContent = (ghosts.length === 1 ? 'Clear the ghost' : 'Clear all ' + ghosts.length + ' ghosts') + '? Press again'; wipeT[b.id] = setTimeout(back, 3500); return; }
    STORE.d.race.ghosts = []; STORE.save(); ghosts = []; ghostCars(); best0 = 0; gapS = ''; gapT = 0; for (let k = 0; k < lapGhost.length; k++) lapGhost[k] = null; hud();
    b.classList.remove('sure'); b.disabled = true; b.firstChild.textContent = 'Ghosts cleared'; say('Ghosts cleared', 1.4); wipeT[b.id] = setTimeout(back, 2500);
  }
  function ghostStep(dt) {        // every ghost's lap starts when yours does; past its own finish each runs on for a moment and fades away
    const on = solo && state === 'go' && me.lap >= 1, tl = raceT - me.lapT0, sp = clamp(me.prog - (me.lap - 1) * L, 0, L);
    for (let k = 0; k < gcars.length; k++) {
      const c = gcars[k], gh = ghosts[k], p = c.p; let a = 0;
      if (on && gh) {
        let tg = tl; if (tg > gh.t) { a = 1 - (tg - gh.t) / 1.4; tg -= gh.t; } else a = 1;
        if (a > 0) { ghostAt(gh, tg, p); locate(p.x, p.z, c.i, loc2); c.i = loc2.i; p.y = loc2.y; const rel = wrapA(p.h - loc2.h), cs = Math.cos(rel), sn = Math.sin(rel); c.g.position.set(p.x, loc2.y, p.z); c.g.rotation.set(-Math.atan(loc2.g * cs + loc2.b * sn), p.h, Math.atan(loc2.b * cs - loc2.g * sn)); }
        // how far ahead of it or behind: your time to this point on the lap against its time to the same point
        const S = gh.S; while (c.k < gh.n - 2 && S[c.k + 1] < sp) c.k++; while (c.k > 0 && S[c.k] > sp) c.k--;
        const t0 = gTime(gh, c.k); c.gap = tl - (t0 + (gTime(gh, c.k + 1) - t0) * clamp((sp - S[c.k]) / Math.max(1e-3, S[c.k + 1] - S[c.k]), 0, 1));
      } else c.gap = null;
      c.a += (Math.max(0, a) - c.a) * Math.min(1, dt * 9);
      const v = c.a * clamp((Math.hypot(-p.x - camera.position.x, p.z - camera.position.z) - 2.5) / 4, 0, 1);    // right on top of the camera it would fill the screen
      c.g.visible = v > 0.02; c.m.opacity = GOPA[k] * v; c.glow.material.opacity = Math.min(1, 1.25 * lightK) * v;
    }
    // the readouts change five times a second: against the best lap in the corner, against each of the three in the list
    const lead = gcars.length ? gcars[0].gap : null;
    if (lead === null) { gapS = ''; gapT = 0; } else { gapT -= dt; if (gapT > 0) return; gapT = 0.2; gapUp = lead < 0; gapS = signed(lead); }
    gui.forEach((u, k) => { const q = lead !== null && gcars[k] ? gcars[k].gap : null, s = q === null ? '' : signed(q), cls = s ? (q < 0 ? 'g up' : 'g down') : 'g'; if (s !== u.g) { u.g = s; u.gap.textContent = s; } if (cls !== u.cls) { u.cls = cls; u.gap.className = cls; } });
  }
  // the car on the circuit: twice the power, far less drag, racing grip; walls and rivals to run into; hills to climb; held on the grid until the lights go out
  const RR = { k: 2, drag: 0.0016, brake: 17, grip: 14.5, hold: true, solid: null, off: null,
    slope(c) { return T.G[me.i] * Math.cos(wrapA(c.h - T.H[me.i])); },
    height(x, z) { return locate(x, z, me.i, loc2).y; },
    pose(c, r) {                  // sit the car on the road: its height, nose up or down with the grade, leaning with the banking
      locate(c.x, c.z, me.i, loc); const rel = wrapA(c.h - loc.h), cs = Math.cos(rel), sn = Math.sin(rel); me.y = loc.y;
      r.position.set(c.x, loc.y, c.z); r.rotation.set(-Math.atan(loc.g * cs + loc.b * sn), c.h, Math.atan(loc.b * cs - loc.g * sn));
    },
    move(c, nx, nz, nh, dt) {      // keep the car between the walls, sliding along them, and off the rivals
      locate(nx, nz, me.i, loc); const rel = wrapA(nh - loc.h), lim = SH - (Math.abs(Math.sin(rel)) * hero.hb.l + Math.abs(Math.cos(rel)) * hero.hb.w + 0.2);
      if (Math.abs(loc.d) > lim) {
        const sgn = Math.sign(loc.d), over = Math.abs(loc.d) - lim, vn = c.v * Math.sin(rel) * sgn; nx -= Math.cos(loc.h) * over * sgn; nz += Math.sin(loc.h) * over * sgn;
        if (vn > 0) { if (c.v > 0) nh += clamp(wrapA((Math.cos(rel) >= 0 ? loc.h : loc.h + Math.PI) - nh), -6.5 * dt, 6.5 * dt); c.v *= 1 - Math.min(0.6, (1.8 * vn + 0.7) * dt); if (vn > 2.5) { c.bump = Math.min(1, vn / 10); if (onBump) onBump(vn, 'wall'); } }
      }
      const fx = Math.sin(nh), fz = Math.cos(nh), l1 = hero.hb.l * 0.55;
      if (!solo) for (const o of rivals) {
        if ((o.x - nx) * (o.x - nx) + (o.z - nz) * (o.z - nz) > 64) continue; const ox = Math.sin(o.h), oz = Math.cos(o.h), l2 = o.hl * 0.55;
        for (const a of [-1, 1]) for (const b of [-1, 1]) {
          const dx = nx + fx * l1 * a - (o.x + ox * l2 * b), dz = nz + fz * l1 * a - (o.z + oz * l2 * b), dist = Math.hypot(dx, dz); if (dist >= 1.95 || dist < 1e-3) continue;
          const ux = dx / dist, uz = dz / dist, close = -((c.v * fx - o.v * ox) * ux + (c.v * fz - o.v * oz) * uz); nx += ux * (1.95 - dist); nz += uz * (1.95 - dist);
          if (close > 0.3) { c.v += 0.6 * close * (ux * fx + uz * fz); o.v += 0.4 * close * Math.max(0, -(ux * ox + uz * oz)); if (close > 3) { c.bump = Math.min(1, close / 10); if (onBump) onBump(close, 'car'); } }
        }
      }
      c.x = nx; c.z = nz; c.h = nh;
    } };
  function say(text, secs, warn) { el.msg.textContent = text; el.msg.classList.toggle('warn', !!warn); el.msg.classList.add('show'); msgT = secs; }
  function showLights(n) { [...el.lights.children].forEach((e, k) => e.classList.toggle('on', k < n)); lamps.forEach((m, k) => { m.material.emissiveIntensity = k < n ? 5 : 0; }); }
  function place(c) { at(c.s, c.d, tmp); c.x = tmp.x; c.y = tmp.y; c.z = tmp.z; c.h = tmp.h + Math.atan2(c.vd, Math.max(5, c.v)); c.g.position.set(c.x, c.y, c.z); c.g.rotation.set(-Math.atan(tmp.g), c.h, Math.atan(tmp.b)); }
  const cssOf = hex => '#' + hex.toString(16).padStart(6, '0');
  function grid() {               // everyone back on the grid with the lights about to start
    state = 'grid'; clock = 0; raceT = 0; doneT = 0; lit = -1; finalAt = 0; lightsOff = 0; goAt = 5.5 + Math.random() * 0.9; RR.hold = true; el.end.classList.remove('show'); el.lights.classList.remove('show'); el.msg.classList.remove('show'); document.body.classList.remove('raced'); showLights(0);
    const deal = PACES.map((p, k) => [window.TEST ? k : Math.random(), k]).sort((a, b) => a[0] - b[0]).map(q => q[1]);   // who is quick today; the quickest starts at the front
    rivals.forEach((c, k) => { c.slot = deal[k]; c.pace = (PACES[0] - (PACES[0] - PACES[c.slot]) * LEVELS[lvl].pack) * (1 - 0.01 * (3 - laps));   /* a short race leaves less time to come through from the back, so the field gives up a percent a lap */ c.s = slotS(c.slot); c.d = slotD(c.slot); c.lane = c.d * 0.55; c.v = c.vd = 0; c.fin = 0; c.react = LEVELS[lvl].react + Math.random() * 0.3; const hex = c.tint === RIDE.color ? 0xf26a1b : c.tint; c.paint.color.copy(C(hex)); c.glow.material.color.copy(C(hex)); c.css = cssOf(hex); c.chip.style.background = c.tagChip.style.background = c.css; place(c); });
    order = solo ? [me] : [...rivals].sort((a, b) => a.slot - b.slot).concat(me); el.lapN.textContent = '/' + laps; me.chip.style.background = cssOf(RIDE.color); if (heroGlow) heroGlow.material.color.copy(C(RIDE.color));
    document.body.classList.toggle('solo', solo); $('rPosL').textContent = solo ? 'Vs best' : 'Position'; el.tower.setAttribute('aria-label', solo ? 'Your best laps' : 'Running order'); for (const c of rivals) c.g.visible = !solo;
    const kept = STORE.d.race.ghosts || []; ghosts = kept.map(o => ghosts.find(g => g.src === o) || ghostOf(o)).filter(Boolean).slice(0, GN); if (ghosts.length !== kept.length) STORE.d.race.ghosts = ghosts.map(g => g.src);   // a tape that cannot be driven again is forgotten
    ghostCars(); tape = null; lapTimes = []; lapGhost = []; gapS = ''; gapT = 0; best0 = ghosts.length ? ghosts[0].t : 0;
    const k = rivals.length, s0 = solo ? -130 : slotS(k), d0 = solo ? 0 : slotD(k); at(s0, d0, tmp);     /* alone, the run to the line is longer, so the first lap is nearly a flying one */ Object.assign(P, { x: tmp.x, z: tmp.z, h: tmp.h, v: 0, steer: 0, pitch: 0, roll: 0, accel: 0, bump: 0 });
    Object.assign(me, { prog: s0, sl: ((s0 % L) + L) % L, d: d0, v: 0, y: 0, lap: 0, lapT0: 0, best: 0, fin: 0, wrong: 0 }); me.i = Math.floor(me.sl / ds) % N;
    hero.root.position.set(P.x, 0, P.z); hero.root.rotation.set(0, P.h, 0); camInit = false; for (const q in last) delete last[q]; towerT = 0;
    // the camera starts beyond the line looking back down the grid, then flies to the driver's view
    at(solo ? s0 + 34 : 30, -6, tmp); camera.position.set(-tmp.x, 4.4, tmp.z); at(solo ? s0 - 8 : -24, 0, tmp); camera.up.set(0, 1, 0); camera.lookAt(-tmp.x, 0.8, tmp.z); camera.fov = 44; camera.updateProjectionMatrix(); FX.glide(2.8);
    pv.x = P.x; pv.z = P.z; pv.h = P.h; pv.t = 0; hud(); if (!solo) standings();
  }
  const timeLabels = () => { $('bTod').firstChild.textContent = $('hTime').textContent = 'Time: ' + todName; };
  function enter() {
    if (!built) build(); if (window.TEST) { if (TEST.laps) laps = TEST.laps; if (TEST.lvl !== undefined) lvl = TEST.lvl; if (TEST.lv) Object.assign(LEVELS[lvl], TEST.lv); if (TEST.solo !== undefined) solo = !!TEST.solo; }
    saved = { x: P.x, z: P.z, h: P.h }; todBefore = todName; if (!(window.TEST && TEST.tod) && todName !== 'sunset') { setTOD('sunset'); timeLabels(); }   // the race is run at sunset; T still changes it
    world.visible = false; root.visible = true; root.add(hero.root); hero.root.rotation.order = 'YXZ'; RULES = RR; speedoDial(120);
    heroGlow = new THREE.Mesh(underGeo, glowOf(RIDE.color)); heroGlow.position.set(0, 0.05, (hero.cg.zF + hero.cg.zR) / 2); heroGlow.renderOrder = 3; heroGlow.material.opacity = 0.85 * lightK; hero.root.add(heroGlow);
    grid();
  }
  function exit() {
    state = 'off'; RULES = STREET; RR.hold = true; root.visible = false; world.visible = true; ghostClear(); tape = null; document.body.classList.remove('solo'); if (heroGlow) { if (heroGlow.parent) heroGlow.parent.remove(heroGlow); heroGlow.material.dispose(); heroGlow = null; }
    world.add(hero.root); hero.root.rotation.order = 'XYZ'; speedoDial(120); el.end.classList.remove('show'); el.msg.classList.remove('show'); el.lights.classList.remove('show'); document.body.classList.remove('raced');
    if (todBefore && todName !== todBefore) { setTOD(todBefore); timeLabels(); } hero.hook(TOD);
    if (saved) Object.assign(P, saved, { v: 0, steer: 0, pitch: 0, roll: 0, accel: 0, bump: 0 }); hero.root.position.set(P.x, 0, P.z); hero.root.rotation.set(0, P.h, 0); hero.body.rotation.set(0, 0, 0); camInit = false;
  }
  function rival(c, dt) {         // one rival for one step: pick a speed and a place across the track, mind the others
    const i = Math.floor((((c.s % L) + L) % L) / ds) % N, gapMe = c.s - me.prog;
    const LV = LEVELS[lvl]; let vt = T.VP[i] * c.pace * LV.pace * (gapMe > 40 ? 1 - Math.min(LV.slack, (gapMe - 40) / 1500) : gapMe < -40 ? 1 + Math.min(LV.hurry, (-gapMe - 40) / 1500) : 1);   // a little slack when well ahead of the player, a little hurry when well behind
    if (state === 'grid' || raceT < c.react) vt = 0; if (c.fin) vt = Math.min(vt, 15);
    let dT = T.RL[i] * 0.85 + c.lane * (1 - Math.min(1, Math.abs(T.RL[i]) / 3)); const reach = Math.max(11, c.v * 0.75), room = HW - 1.25;
    for (const o of order) {
      if (o === c) continue; const gap = (o.me ? o.prog : o.s) - c.s, od = o.d, ov = o.v; if (gap < -4.8 || gap > reach) continue;
      if (gap < 4.8) { if (Math.abs(od - c.d) < 2.25) dT = clamp(c.d + (c.d >= od ? 1.6 : -1.6), -room, room); continue; }      // alongside: move apart
      if (Math.abs(od - c.d) > 2.3 && Math.abs(od - dT) > 2.3) continue;                                                    // not in the way
      if (ov < c.v - 0.3 || gap < 8) { const side = od > 0 ? -1 : 1, a = od + side * 2.75, b = od - side * 2.75; if (Math.abs(a) <= room) dT = a; else if (Math.abs(b) <= room) dT = b; }
      if (Math.abs(od - c.d) < 2.1) vt = Math.min(vt, Math.max(0, ov + (gap - 7) * 0.9));                                  // still behind it: hold the gap
    }
    c.v = Math.max(0, c.v + (c.v < vt ? Math.min(ACC * (1 - Math.pow(c.v / 62, 1.5)) - 9.81 * T.G[i], (vt - c.v) / dt) : Math.max(-AB * 1.1, (vt - c.v) / dt)) * dt);   // hills cost them speed too
    const stepD = clamp(dT - c.d, -(1.2 + c.v * 0.075) * dt, (1.2 + c.v * 0.075) * dt); c.d += stepD; c.vd = lerp(c.vd, stepD / Math.max(dt, 1e-3), Math.min(1, dt * 6));
    c.s += c.v * dt / Math.max(0.6, 1 - T.K[i] * c.d); if (!c.fin && c.s >= laps * L) c.fin = raceT; place(c);
  }
  function update(dt) {           // before the player's car moves: the lights, then the rivals
    clock += dt;
    if (state === 'grid') {
      if (clock > 1.0) el.lights.classList.add('show');
      const n = clamp(Math.floor((clock - 1.7) / 0.75) + 1, 0, 5); if (n !== lit) { lit = n; showLights(n); if (n) chime([523]); }
      if (clock >= goAt) { state = 'go'; RR.hold = false; raceT = 0; showLights(0); say('GO!', 1.1); chime([880, 1175]); lightsOff = clock + 0.9; }
    } else { raceT += dt; if (lightsOff && clock >= lightsOff) { lightsOff = 0; el.lights.classList.remove('show'); } if (state === 'done') { doneT += dt; if (doneT > 1.2) RR.hold = true; } }   // the clock keeps running for the cars still out there
    if (hero.beam.visible && hero.beam.material.opacity > 0.45) hero.beam.material.opacity = 0.45;   // among all the other lights the headlight pool on the road is gentler than in town
    if (window.TEST && TEST.auto && state === 'go') auto();
    if (!solo) for (const c of rivals) rival(c, dt);
  }
  function after(dt) {            // after the player's car has moved: where it is on the lap, laps, the order, the finish
    locate(P.x, P.z, me.i, loc); let dsr = loc.s - me.sl; if (dsr > L / 2) dsr -= L; else if (dsr < -L / 2) dsr += L;
    me.prog += dsr; me.sl = loc.s; me.i = loc.i; me.d = loc.d; me.v = P.v * Math.cos(wrapA(P.h - loc.h));
    if (state === 'go') {
      const lap = Math.floor(me.prog / L) + 1;
      if (lap > me.lap) {
        // the line was crossed somewhere inside this step: work out when and where, so lap times and the tape are true to the hundredth
        const f = dsr > 1e-6 ? clamp(((lap - 1) * L - (me.prog - dsr)) / dsr, 0, 1) : 1, tc = raceT - dt * (1 - f), cx = pv.x + (P.x - pv.x) * f, cz = pv.z + (P.z - pv.z) * f, ch = pv.h + wrapA(P.h - pv.h) * f;
        if (me.lap >= 1) {
          const lt = tc - me.lapT0; let rank = -1; if (!me.best || lt < me.best) me.best = lt; lapTimes.push(lt); lapGhost.push(null);
          if (tape && lt < GMAX) {
            taping(cx, cz, ch, lt); tape.p.push(Math.round(cx * 20), Math.round(cz * 20), Math.round(ch * 1000));
            const j = ghosts.findIndex(g => lt < g.t - 0.0005), slot = j < 0 ? ghosts.length : j;      // where this lap comes among the best on tape
            if (slot < GN) { const g = ghostOf({ t: +lt.toFixed(3), car: RIDE.car, c: RIDE.color, p: tape.p }); if (g) { ghosts.splice(slot, 0, g); if (ghosts.length > GN) ghosts.length = GN; STORE.d.race.ghosts = ghosts.map(q => q.src); STORE.save(); rank = slot; lapGhost[lapGhost.length - 1] = g; ghostCars(); } }   // quick enough: it is one of the ghosts from now on, and the slowest of them is forgotten
          }
          if (lap <= laps) { say(!solo ? fmt(lt) : rank === 0 ? 'New best ' + fmt(lt) : rank > 0 ? fmt(lt) + '  ' + GNAME[rank] + ' best' : fmt(lt) + (ghosts.length ? '  +' + (lt - ghosts[0].t).toFixed(2) : ''), 2.2); chime(solo && rank >= 0 ? [784, 988, 1319] : [784, 988]); }
        }
        me.lap = lap; me.lapT0 = tc; for (const c of gcars) c.k = 0; gapT = 0; tape = lap <= laps ? { n: 1, p: [Math.round(cx * 20), Math.round(cz * 20), Math.round(ch * 1000)] } : null; pv.x = cx; pv.z = cz; pv.h = ch; pv.t = tc;
        if (lap > laps) finish(); else if (lap === laps && laps > 1) finalAt = raceT + 2.3;   /* said once the lap time has had its moment; on the race clock, so a restart can never leave it hanging */
      }
      if (finalAt && raceT >= finalAt) { finalAt = 0; if (state === 'go') say('Final lap', 1.8); }
      if (tape && state === 'go') taping(P.x, P.z, P.h, raceT - me.lapT0);
      if (me.v < -3 && Math.abs(P.v) > 4) { me.wrong += dt; if (me.wrong > 1.1) say('Wrong way', 0.4, true); } else me.wrong = 0;
    }
    pv.x = P.x; pv.z = P.z; pv.h = P.h; pv.t = raceT;
    order = solo ? [me] : [me, ...rivals].sort((a, b) => (a.fin || 1e9) - (b.fin || 1e9) || (b.me ? b.prog : b.s) - (a.me ? a.prog : a.s));
    for (const c of rivals) c.g.visible = !solo && (camMode !== 0 || Math.hypot(-c.x - camera.position.x, c.z - camera.position.z) > 5.4);   // one sitting right on the chase camera would fill the screen
    ghostStep(dt);
    if (msgT > 0) { msgT -= dt; if (msgT <= 0) el.msg.classList.remove('show'); }
    hud(); if (!solo) { towerT -= dt; if (towerT <= 0) { towerT = 0.2; standings(); } }
  }
  function hud() {
    const lap = clamp(me.lap, 1, laps); let pos, of, cls = '', ts, bs;
    if (solo) {                   // alone: the lap being driven, the best lap on tape, and how far ahead of it or behind
      pos = gapS || '\u2013'; of = ''; cls = gapS ? (gapUp ? 'up' : 'down') : ''; ts = fmt(state === 'done' ? me.best || 0 : state === 'go' && me.lap >= 1 ? raceT - me.lapT0 : 0);
      bs = ghosts.length ? 'Best ' + fmt(ghosts[0].t) : 'No ghosts yet. Your first lap makes one';
    } else { const bt = me.best || (STORE.d.race && STORE.d.race.best) || 0; pos = Math.max(1, order.indexOf(me) + 1); of = '/' + (rivals.length + 1); ts = fmt(state === 'grid' ? 0 : state === 'done' ? me.fin : raceT); bs = bt ? 'Best lap ' + fmt(bt) : NAME; }
    if (pos !== last.pos || of !== last.of || cls !== last.cls) { el.pos.textContent = pos; el.of.textContent = of; el.pos.className = cls; last.pos = pos; last.of = of; last.cls = cls; }
    if (lap !== last.lap) { el.lap.textContent = lap; last.lap = lap; }
    if (ts !== last.t) { el.time.textContent = ts; last.t = ts; }
    if (bs !== last.b) { el.best.textContent = bs; last.b = bs; }
  }
  function standings() {          // the running order down the left: place, car color, name, and how far behind the leader
    const lead = order[0], lp = lead.me ? lead.prog : lead.s;
    order.forEach((c, k) => {
      if (c.rk !== k) { c.rk = k; c.row.style.transform = 'translateY(' + k * 27 + 'px)'; c.row.firstChild.textContent = k + 1; }
      const gap = state === 'grid' ? '' : k === 0 ? 'Leader' : c.fin && lead.fin ? '+' + (c.fin - lead.fin).toFixed(1) : '+' + ((lp - (c.me ? c.prog : c.s)) / Math.max(15, c.me ? Math.abs(P.v) : c.v)).toFixed(1);
      if (gap !== c.gapS) { c.gapS = gap; c.gapEl.textContent = gap; }
    });
  }
  function tags() {               // a name over each rival in view, with its place; called once the camera is set for the frame
    camera.updateMatrixWorld(); const w = innerWidth, h = innerHeight;
    for (const c of rivals) {
      v3.set(-c.x, c.y + 1.85, c.z); const dist = v3.distanceTo(camera.position); v3.project(camera);
      const op = state !== 'off' && state !== 'done' && c.g.visible && v3.z > -1 && v3.z < 1 && dist > 5 && dist < 150 ? +clamp((150 - dist) / 55, 0, 1).toFixed(2) : 0;
      if (op > 0) { c.tag.style.transform = 'translate(' + ((v3.x * 0.5 + 0.5) * w).toFixed(1) + 'px,' + ((-v3.y * 0.5 + 0.5) * h).toFixed(1) + 'px) translate(-50%,-100%)'; const zi = 200 - Math.round(dist); if (zi !== c.tagZ) { c.tagZ = zi; c.tag.style.zIndex = zi; } }
      if (op !== c.tagOp) { c.tag.style.opacity = op; c.tagOp = op; } if (c.tagRk !== c.rk) { c.tagRk = c.rk; c.tagPos.textContent = 'P' + (c.rk + 1); }
    }
    // and one over each ghost. Ghosts often run close together, so from the nearest one outwards each tag is lifted clear of the ones already placed
    const seen = [];
    for (let k = 0; k < gui.length; k++) { const c = gcars[k], u = gui[k]; u.o = 0; if (!c || !c.g.visible || state !== 'go') continue; v3.set(-c.p.x, c.p.y + 1.85, c.p.z); const dist = v3.distanceTo(camera.position); v3.project(camera); if (v3.z > -1 && v3.z < 1 && dist > 4 && dist < 170) { u.o = +(c.a * clamp((170 - dist) / 60, 0, 1)).toFixed(2); u.x = (v3.x * 0.5 + 0.5) * w; u.y = (-v3.y * 0.5 + 0.5) * h; u.dist = dist; if (u.o > 0) seen.push(u); } }
    seen.sort((a, b) => a.dist - b.dist); seen.forEach((u, n) => { for (let m = 0; m < n; m++) if (Math.abs(seen[m].x - u.x) < 124 && Math.abs(seen[m].y - u.y) < 22) { u.y = seen[m].y - 22; m = -1; } u.tag.style.transform = 'translate(' + u.x.toFixed(1) + 'px,' + u.y.toFixed(1) + 'px) translate(-50%,-100%)'; const zi = 200 - Math.round(u.dist); if (zi !== u.z) { u.z = zi; u.tag.style.zIndex = zi; } });
    for (const u of gui) if (u.o !== u.op) { u.tag.style.opacity = u.o; u.op = u.o; }
  }
  function finishSolo() {
    state = 'done'; doneT = 0; me.fin = raceT; const rec = STORE.d.race, best = Math.min(...lapTimes), top = ghosts[0];
    const ranks = lapGhost.map(g => g ? ghosts.indexOf(g) : -1), inn = ranks.filter(r => r >= 0), lead = inn.includes(0), r1 = inn.length ? Math.min(...inn) : -1;   // which of this race's laps are among the three best now
    if (me.best && (!rec.best || me.best < rec.best)) rec.best = +me.best.toFixed(3); rec.n = (rec.n || 0) + 1; rec.v = VERSION; STORE.save();
    el.endK.textContent = NAME + ' \u00b7 Against yourself'; el.endT.textContent = lead ? 'New best lap' : r1 > 0 ? 'A new ghost' : 'The ghosts stay ahead';
    el.endS.textContent = (lead ? fmt(top.t) + (best0 ? ', ' + (best0 - top.t).toFixed(2) + ' quicker than your old best' : '') + '. That lap leads the ghosts now.'
      : r1 > 0 ? fmt(ghosts[r1].t) + ' is your ' + GNAME[r1] + ' best lap now, so it is one of the ghosts.'
      : 'Your best this time was ' + fmt(best) + (top ? ', ' + (best - top.t).toFixed(2) + ' off your best lap' + (ghosts.length >= GN ? ' and ' + (best - ghosts[GN - 1].t).toFixed(2) + ' short of the top three' : '') : '') + '.')
      + (ghosts.length > 1 ? ' Your ' + (ghosts.length === 2 ? 'two' : 'three') + ' best: ' + ghosts.map(g => fmt(g.t)).join(', ') + '.' : '');
    el.rows.innerHTML = ''; lapTimes.forEach((t, k) => { const li = document.createElement('li'), r = ranks[k]; if (t === best) li.className = 'you'; for (const [cls, text] of [['n', k + 1], ['who', 'Lap ' + (k + 1) + (r === 0 ? ', your new best' : r > 0 ? ', now your ' + GNAME[r] + ' best' : '')], ['t', fmt(t)]]) { const sp = document.createElement('span'); sp.className = cls; sp.textContent = text; li.appendChild(sp); } el.rows.appendChild(li); });
    el.end.classList.add('show'); document.body.classList.add('raced'); chime(inn.length ? [784, 988, 1175, 1568] : [659, 784, 988]); FX.glide(1.4); if (hooks.finish) hooks.finish(0);
    el.again.focus({ preventScroll: true });
  }
  function finish() {
    if (solo) { finishSolo(); return; }
    state = 'done'; doneT = 0; me.fin = raceT; const rows = [me, ...rivals].map(c => ({ c, t: c.fin || raceT + (laps * L - c.s) / Math.max(14, (c.s - slotS(0)) / Math.max(raceT, 1)) })).sort((a, b) => a.t - b.t), pos = rows.findIndex(q => q.c === me) + 1;
    const rec = STORE.d.race, fresh = me.best && (!rec.best || me.best < rec.best); if (fresh) rec.best = +me.best.toFixed(3); if (!rec.fin[lvl] || pos < rec.fin[lvl]) rec.fin[lvl] = pos; rec.n = (rec.n || 0) + 1; rec.v = VERSION; STORE.save();   // best finish is kept for each level
    el.endT.textContent = pos === 1 ? 'You won' : ORD(pos) + ' place'; el.endK.textContent = NAME + ' · ' + LEVELS[lvl].name; el.endS.textContent = fmt(me.fin) + ' for ' + laps + (laps === 1 ? ' lap' : ' laps') + (me.best ? '. Best lap ' + fmt(me.best) + (fresh ? ', a new record' : '') : '') + '.';
    el.rows.innerHTML = ''; rows.forEach((q, k) => { const li = document.createElement('li'); if (q.c === me) li.className = 'you'; for (const [cls, text] of [['n', k + 1], ['who', q.c === me ? ME : q.c.name + ' #' + q.c.num], ['t', fmt(q.t)]]) { const sp = document.createElement('span'); sp.className = cls; sp.textContent = text; li.appendChild(sp); } el.rows.appendChild(li); });
    el.end.classList.add('show'); document.body.classList.add('raced'); chime(pos === 1 ? [784, 988, 1175, 1568] : [659, 784, 988]); FX.glide(1.4); if (hooks.finish) hooks.finish(pos);
    el.again.focus({ preventScroll: true });
  }
  function rescue() {             // back to the middle of the track where the car is, pointing the right way
    if (state !== 'go') return; const i = me.i; Object.assign(P, { x: T.X[i], z: T.Z[i], h: T.H[i], v: 0, steer: 0 }); camInit = false; say('Back on track', 1);
  }
  function auto() {               // test driver: aims at a point ahead on the racing line and brakes for the corners
    const j = (me.i + Math.max(5, Math.round((7 + Math.abs(P.v) * 0.4) / ds))) % N, err = wrapA(Math.atan2(T.X[j] + T.RX[j] * T.RL[j] * 0.8 - P.x, T.Z[j] + T.RZ[j] * T.RL[j] * 0.8 - P.z) - P.h), vt = T.VQ[me.i] * (TEST.auto === true ? 1 : TEST.auto);
    keys.left = err < -0.025; keys.right = err > 0.025; keys.up = P.v < vt - 0.4; keys.down = P.v > vt + 1.2;
  }
  function mini() {               // the whole lap with everyone on it
    const g = miniG; g.setTransform(1, 0, 0, 1, 0, 0); g.fillStyle = '#16212b'; g.fillRect(0, 0, 368, 368); if (!mpath) return;
    g.lineJoin = g.lineCap = 'round'; g.strokeStyle = 'rgba(190,240,255,.92)'; g.lineWidth = 12; g.stroke(mpath); g.strokeStyle = '#272b33'; g.lineWidth = 8; g.stroke(mpath);
    at(0, 0, tmp); g.save(); g.translate(mfit.X(tmp.x), mfit.Y(tmp.z)); g.rotate(tmp.h); g.fillStyle = '#fff'; g.fillRect(-10, -2, 20, 4); g.restore();
    if (!solo) for (const c of rivals) { g.fillStyle = c.css; g.strokeStyle = '#0e1116'; g.lineWidth = 2; g.beginPath(); g.arc(mfit.X(c.x), mfit.Y(c.z), 6.5, 0, 6.2832); g.fill(); g.stroke(); }
    for (let k = gcars.length - 1; k >= 0; k--) { const c = gcars[k]; if (c.g.visible && c.a > 0.05) { g.globalAlpha = c.a; g.fillStyle = MEDAL_CSS[k]; g.strokeStyle = '#0e1116'; g.lineWidth = 2; g.beginPath(); g.arc(mfit.X(c.p.x), mfit.Y(c.p.z), 6.5, 0, 6.2832); g.fill(); g.stroke(); } } g.globalAlpha = 1;   // the ghosts, the best lap drawn last so it is on top
    g.fillStyle = '#ff3d95'; g.strokeStyle = '#fff'; g.lineWidth = 3.5; g.beginPath(); g.arc(mfit.X(P.x), mfit.Y(P.z), 8.5, 0, 6.2832); g.fill(); g.stroke();
  }
  // Before a race: how many laps, whether to race the others or yourself, and (only against the others) how good they are. One question at a time; a number answers it, Esc goes back.
  const setup = (() => {
    const box = $('rSetup'), title = $('rsT'), stepEl = $('rsStep'), opts = $('rsOpts'), back = $('rsBack');
    const STEPS = [{ q: 'How many laps?', items: [['1 lap', 'A sprint, about a minute'], ['2 laps', 'About two minutes'], ['3 laps', 'The full race, about three minutes']] },
      { q: 'Opponents or yourself?', items: [['Opponents', DRIVERS.slice(0, -1).map(d => d[0]).join(', ') + ' and ' + DRIVERS[DRIVERS.length - 1][0]], ['Yourself', 'Just you and the ghosts of your three best laps']] }, { q: 'How good are the other drivers?', items: LEVELS.map(l => [l.name, l.note]) }];
    let step = -1, then = null, from = null, pick = [2, 0, 1];   // the answers so far (laps, who, level); nothing changes until they are all in
    function show(k) {
      step = k; const S = STEPS[k]; title.textContent = S.q; stepEl.textContent = k === 2 ? 'Last question' : 'Question ' + (k + 1);   /* no total: racing yourself is two questions, racing the others three */ back.firstChild.textContent = k ? 'Back' : 'Cancel'; opts.textContent = '';
      S.items.forEach((it, j) => { const b = mk('button', j === pick[k] ? 'was' : ''); b.type = 'button'; b.appendChild(mk('span', 't', it[0])); b.appendChild(mk('span', 'd', it[1])); b.appendChild(mk('kbd', '', String(j + 1))); b.addEventListener('click', () => choose(j)); opts.appendChild(b); });
      box.classList.remove('hide'); const b = opts.children[pick[k]]; if (b) b.focus({ preventScroll: true });
    }
    function close(ok) { box.classList.add('hide'); step = -1; const f = from; from = null; if (!ok) { then = null; if (f && f.focus) f.focus({ preventScroll: true }); } }
    function choose(j) {
      if (step < 0) return; audioKick(); pick[step] = j; if (step === 0 || (step === 1 && j === 0)) { show(step + 1); return; }   // alone there is nobody to grade, so that question is skipped and the level last chosen is kept for next time
      const f = then; then = null; close(true); laps = pick[0] + 1; solo = pick[1] === 1; if (!solo) lvl = pick[2]; const rec = STORE.d.race; rec.laps = laps; rec.lvl = lvl; rec.solo = solo; STORE.save(); if (f) f();
    }
    function key(e) {
      const held = e.repeat && !/^Arrow|^Tab/.test(e.code);        // a key held down answers one question, not both
      if (held) { if (/Enter|Space|Escape|^(Digit|Numpad)[1-3]$/.test(e.code)) e.preventDefault(); return; }
      if (e.code === 'Escape') { if (step > 0) show(step - 1); else close(false); }
      else if (/^(Digit|Numpad)[1-3]$/.test(e.code)) { const j = +e.code.slice(-1) - 1; if (j < STEPS[step].items.length) choose(j); }
      else if (e.code === 'Tab') { const B = [back, ...opts.children], i = B.indexOf(document.activeElement); B[i < 0 ? 1 + pick[step] : (i + (e.shiftKey ? B.length - 1 : 1)) % B.length].focus({ preventScroll: true }); }   // Tab stays inside the box
      else if (e.code === 'ArrowDown' || e.code === 'ArrowUp') { const B = [...opts.children], i = B.indexOf(document.activeElement); B[(i + (e.code === 'ArrowDown' ? 1 : B.length - 1) + (i < 0 && e.code === 'ArrowUp' ? 1 : 0)) % B.length].focus({ preventScroll: true }); }
      else return; e.preventDefault();
    }
    back.addEventListener('click', () => { if (step > 0) show(step - 1); else close(false); }); box.addEventListener('pointerdown', e => { if (e.target === box) close(false); });
    return { key, isOpen: () => step >= 0, open(fn) { const rec = STORE.d.race; pick = [clamp(rec.laps || 3, 1, 3) - 1, rec.solo ? 1 : 0, clamp(rec.lvl === undefined ? 1 : rec.lvl, 0, 2)]; then = fn; from = document.activeElement; show(0); } };
  })();
  function key(e) {
    audioKick();
    if (KEYMAP[e.code]) { keys[KEYMAP[e.code]] = true; e.preventDefault(); return; }
    if (e.repeat) return; const enter = e.code === 'Enter' || e.code === 'NumpadEnter';
    if (e.code === 'Escape') HOME.set('home');
    else if (state === 'done') { if (!enter || (e.target && e.target.tagName === 'BUTTON')) return; grid(); }
    else if (e.code === 'KeyC') nextCam(); else if (e.code === 'KeyR') rescue(); else if (e.code === 'KeyT') nextTod(); else if (e.code === 'KeyZ') toggleSound(); else return;
    e.preventDefault();
  }
  el.again.addEventListener('click', () => { audioKick(); grid(); }); $('rOpts').addEventListener('click', () => setup.open(grid)); for (const id of ['rWipe', 'bWipe']) $(id).addEventListener('click', () => wipe($(id))); $('rHome').addEventListener('click', () => HOME.set('home')); $('bTrack').addEventListener('click', rescue);
  return { NAME, VERSION, LEVELS, ask: setup.open, asking: setup.isOpen, askKey: setup.key, enter, exit, update, after, mini, tags, key, restart: grid, fmt, ORD, hooks, done: () => state === 'done', track: T, at,
    state: () => ({ state, t: +raceT.toFixed(2), lap: me.lap, pos: order.indexOf(me) + 1, prog: +me.prog.toFixed(0), d: +me.d.toFixed(1), v: +P.v.toFixed(1), y: +me.y.toFixed(1), best: +me.best.toFixed(2), fin: +me.fin.toFixed(2), rivals: rivals.map(c => Math.round(c.s) + (c.fin ? '*' : '')), solo, ghost: ghosts.length ? ghosts[0].t : 0, ghosts: ghosts.map(g => g.t), gcar: gcars.map(c => c.car).join(','), gshow: gcars.map(c => +c.a.toFixed(2)), gpos: gcars.map(c => c.g.visible ? [+c.p.x.toFixed(1), +c.p.z.toFixed(1)] : null), gap: gapS, gaps: gcars.map(c => c.gap === null ? null : +c.gap.toFixed(2)), tape: tape ? tape.n : 0, lapTimes: lapTimes.map(t => +t.toFixed(3)) }) };
})();
