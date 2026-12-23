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
  const root = new THREE.Group(), RSQ = new Squares(60), RFLEET = new Fleet(root); RFLEET.race = true; root.scale.x = -1; root.visible = false; scene.add(root);   // mirrored like the town, so the cars look the same in both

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
  let built = false, site = null, lamps = [], rivals = [], mpath = null, mfit = null, glowOf = null, underGeo = null, underTex = null, heroGlow = null;
  function build() {
    built = true;
    const { X, Z } = T, sheet = circuitSheet(DRIVERS), uv = sheet.uv;
    site = circuitKit({ root, T, at, HW, SH, DK, RSQ, fleet: RFLEET, sheet, slotS, slotD }); circuitTrack(site); circuitStands(site); circuitLand(site, isle); site.done(); lamps = site.lamps;      // (86_circuit.js and the two files after it)
    const add = (map, color) => new THREE.MeshBasicMaterial({ ...ADDED, map, color, fog: false, side: THREE.DoubleSide, polygonOffset: true, polygonOffsetFactor: -4, polygonOffsetUnits: -4 });      // (light on the road: it leaves alone how much the road mirrors)

    // ---- the rivals: traffic-grade cars in bright paint with lights, a number on the roof and a glow underneath
    const numMat = std({ map: sheet.tex, alphaTest: 0.5, roughness: 0.5, side: THREE.DoubleSide });
    underTex = (() => { const w = 64, h = 112, c = mkCanvas(w, h), g = c.getContext('2d'), im = g.createImageData(w, h); for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) { const u = Math.max(0, Math.abs((x + 0.5) / w * 5.6 - 2.8) - 0.62), v = Math.max(0, Math.abs((y + 0.5) / h * 8.8 - 4.4) - 1.75), d = Math.hypot(u, v), k = (y * w + x) * 4; im.data[k] = im.data[k + 1] = im.data[k + 2] = 255; im.data[k + 3] = 255 * Math.exp(-d * d * 1.55) * clamp((2.18 - u) / 0.6, 0, 1) * clamp((2.6 - v) / 0.7, 0, 1); } g.putImageData(im, 0, 0); return new THREE.CanvasTexture(c); })();
    underGeo = new THREE.PlaneGeometry(5.6, 8.8).rotateX(-Math.PI / 2); glowOf = hex => add(underTex, hex);
    DRIVERS.forEach((d, k) => {
      const cg = carGeometry(d[2], 1), S = cg.S, g = new THREE.Group(); g.rotation.order = 'YXZ';
      const glow = new THREE.Mesh(underGeo, glowOf(d[3])); glow.position.set(0, 0.05, (cg.zF + cg.zR) / 2); glow.renderOrder = 3; g.add(glow);
      {                             // its number, laid over the roof
        const zc = (S.zr0 + S.zr1) / 2 - 0.05, w = Math.min(0.42, S.xe - 0.10), n = 6, q = new QB(), U = uv(k * 128, 600, 128, 128), P = (i, j) => { const x = lerp(-w, w, i / n), z = zc + lerp(-w, w, j / n); return [x, S.roof(x, z) + 0.006, z]; };
        for (let i = 0; i < n; i++) for (let j = 0; j < n; j++) q.quad(P(i, j), P(i + 1, j), P(i + 1, j + 1), P(i, j + 1), [lerp(U[0], U[2], i / n), lerp(U[1], U[3], j / n), lerp(U[0], U[2], (i + 1) / n), lerp(U[1], U[3], (j + 1) / n)], [0, 1, 0]); const m = new THREE.Mesh(q.geom(), numMat); m.receiveShadow = true; g.add(m);
      }
      root.add(g); rivals.push({ name: d[0], num: d[1], tint: d[3], glow, pace: PACES[k], slot: k, g, hl: (cg.zF - cg.zR) / 2, s: 0, d: 0, v: 0, vd: 0, lane: 0, react: 0, fin: 0, x: 0, y: 0, z: 0, h: 0, me: false, rk: -1, tagOp: -1, tagRk: -1 }); rivals[k].car = RFLEET.add({ type: d[2], color: d[3], g, src: rivals[k] });
    });

    // ---- what changes with the time of day: how hard the lights are working
    const night = t => {
      const n = t.night, k = n >= 1 ? 0.20 : n > 0 ? 0.34 : 0.12; lightK = k;
      for (const f of site.nights) f(t);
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
    const cg = carGeometry(gh.car, 1), tint = C(gh.color).lerp(new THREE.Color(1, 1, 1), 0.45), { g, m } = carGhost(gh.car, tint, tint.clone().multiplyScalar(0.32));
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
  function showLights(n) { [...el.lights.children].forEach((e, k) => e.classList.toggle('on', k < n)); lamps.forEach((m, k) => { m.material.emissiveIntensity = k < n ? 1.15 / renderer.toneMappingExposure : 0; for (const o of m.halos) o.visible = k < n; }); }
  function place(c) { at(c.s, c.d, tmp); c.x = tmp.x; c.y = tmp.y; c.z = tmp.z; c.h = tmp.h + Math.atan2(c.vd, Math.max(5, c.v)); c.g.position.set(c.x, c.y, c.z); c.g.rotation.set(-Math.atan(tmp.g), c.h, Math.atan(tmp.b)); }
  const cssOf = hex => '#' + hex.toString(16).padStart(6, '0');
  function grid() {               // everyone back on the grid with the lights about to start
    state = 'grid'; clock = 0; raceT = 0; doneT = 0; lit = -1; finalAt = 0; lightsOff = 0; goAt = 5.5 + Math.random() * 0.9; RR.hold = true; el.end.classList.remove('show'); el.lights.classList.remove('show'); el.msg.classList.remove('show'); document.body.classList.remove('raced'); showLights(0);
    const deal = PACES.map((p, k) => [window.TEST ? k : Math.random(), k]).sort((a, b) => a[0] - b[0]).map(q => q[1]);   // who is quick today; the quickest starts at the front
    rivals.forEach((c, k) => { c.slot = deal[k]; c.pace = (PACES[0] - (PACES[0] - PACES[c.slot]) * LEVELS[lvl].pack) * (1 - 0.01 * (3 - laps));   /* a short race leaves less time to come through from the back, so the field gives up a percent a lap */ c.s = slotS(c.slot); c.d = slotD(c.slot); c.lane = c.d * 0.55; c.v = c.vd = 0; c.fin = 0; c.react = LEVELS[lvl].react + Math.random() * 0.3; const hex = c.tint === RIDE.color ? 0xf26a1b : c.tint; carTint(c.car, hex); c.glow.material.color.copy(C(hex)); c.css = cssOf(hex); c.chip.style.background = c.tagChip.style.background = c.css; place(c); });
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
    FOOT.end(); if (!built) build(); if (window.TEST) { if (TEST.laps) laps = TEST.laps; if (TEST.lvl !== undefined) lvl = TEST.lvl; if (TEST.lv) Object.assign(LEVELS[lvl], TEST.lv); if (TEST.solo !== undefined) solo = !!TEST.solo; }
    saved = { x: P.x, z: P.z, h: P.h }; todBefore = todName; todSet = RACETODS; setTOD(window.TEST && TEST.tod ? todName : 'sunset'); timeLabels();   // the race is run at sunset; T still changes it
    world.visible = false; root.visible = true; root.add(hero.root); hero.root.rotation.order = 'YXZ'; RULES = RR; speedoDial(120);
    heroGlow = new THREE.Mesh(underGeo, glowOf(RIDE.color)); heroGlow.position.set(0, 0.05, (hero.cg.zF + hero.cg.zR) / 2); heroGlow.renderOrder = 3; heroGlow.material.opacity = 0.85 * lightK; hero.root.add(heroGlow);
    grid();
  }
  function exit() {
    state = 'off'; RULES = STREET; RR.hold = true; root.visible = false; world.visible = true; ghostClear(); tape = null; document.body.classList.remove('solo'); if (heroGlow) { if (heroGlow.parent) heroGlow.parent.remove(heroGlow); heroGlow.material.dispose(); heroGlow = null; }
    world.add(hero.root); hero.root.rotation.order = 'XYZ'; speedoDial(120); el.end.classList.remove('show'); el.msg.classList.remove('show'); el.lights.classList.remove('show'); document.body.classList.remove('raced');
    todSet = TODS; setTOD(todBefore || todName); timeLabels(); hero.hook(TOD);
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
    if (hero.beam.visible && hero.beam.power > 0.6) hero.beam.power = 0.6;   // among all the other lights the headlight pool on the road is gentler than in town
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
  // what is drawn of the place, and what moves in it by itself: the wheel, the airship, the people in the stand (they follow the car with their eyes, and cheer as it comes by)
  let tick = 0; function cull() {
    if (!root.visible) return; const t = GU.uTime.value, dt = clamp(t - tick, 0, 0.1), look = 40 - P.x, by = P.z < -150 && P.z > -190 && Math.abs(look) < 140 ? 1 : 0, U = SPECT.U; tick = t;
    U.uWaveT.value = t % 47 - 5; U.uCheer.value += ((by && state !== 'off' ? 0.85 : 0.35) - U.uCheer.value) * Math.min(1, dt * 0.8); RSQ.update(camera); RFLEET.update(camera); site.useLight(); for (const f of site.ticks) f(camera, look, dt);
  }
  return { NAME, VERSION, LEVELS, cull, ask: setup.open, asking: setup.isOpen, askKey: setup.key, enter, exit, update, after, mini, tags, key, restart: grid, fmt, ORD, hooks, done: () => state === 'done', track: T, at,
    state: () => ({ state, t: +raceT.toFixed(2), lap: me.lap, pos: order.indexOf(me) + 1, prog: +me.prog.toFixed(0), d: +me.d.toFixed(1), v: +P.v.toFixed(1), y: +me.y.toFixed(1), best: +me.best.toFixed(2), fin: +me.fin.toFixed(2), rivals: rivals.map(c => Math.round(c.s) + (c.fin ? '*' : '')), solo, ghost: ghosts.length ? ghosts[0].t : 0, ghosts: ghosts.map(g => g.t), gcar: gcars.map(c => c.car).join(','), gshow: gcars.map(c => +c.a.toFixed(2)), gpos: gcars.map(c => c.g.visible ? [+c.p.x.toFixed(1), +c.p.z.toFixed(1)] : null), gap: gapS, gaps: gcars.map(c => c.gap === null ? null : +c.gap.toFixed(2)), tape: tape ? tape.n : 0, lapTimes: lapTimes.map(t => +t.toFixed(3)) }) };
})();
