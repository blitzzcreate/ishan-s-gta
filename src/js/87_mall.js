// =====================================================================================
// The hall of Bellevue Square, to be walked in (its plan: 37_mall.js). It is a room like those behind the shop doors, only that other rooms stand in it: it is fetched when somebody on foot comes near one of its entrances and stays as long as
// they are in it. Here is what is alive about it: the doors that slide aside by themselves, the escalators that carry, the elevators, what hangs behind the panes of the stores whose rooms are not there just now.
//   HALL.at                        its place (87_inside.js) while it stands there, or null. MALL.steps: how far the belts of the escalators have run (m)
//   HALL.site(p)                   what one walks on and into in there (FOOT.site)
//   HALL.step(dt)                  each step of the street; HALL.frame(dt) before a picture is drawn
//   HALL.goes(o, yes, shut)        a store's room has come (its way in is open; shut: a counter, where one stays outside), or is about to go
//   HALL.doors, HALL.lifts         [{ id, x, y, z, h, w, open }, ...]: every pair of sliding doors at the entrances, in the hall's meters, h: the way in (degrees), open: 0 to 1; [{ id, k, level, open }, ...]: the cabins of the elevators and on which level they stand
//                                  (whoever draws them asks for it)
//   HALL.inIt                      whether the player is in the hall or in one of its stores; HALL.out(x, z): where to put somebody who stands in there where there is no floor: [x, z, heading, how high]
//   HALL.map(g), HALL.names(g, W, cy, k)      its plan on the little map (80_hud.js)
//   HALL.sight()                   the glass through which the camera sees out into the town just now; HALL.seen(): whether it sees into the hall from out there
//   HALL.spot(x, z, y)             in which arm and on which level of it a point of the town lies: { arm, level }
// =====================================================================================
const HALL = (() => {
  const none = { at: null, inIt: false, step() { }, frame() { }, goes() { }, map() { }, names() { }, seen: () => false, sight: () => [], out: () => null, spot: () => null }; if (!MALL.on) return none;
  const { toTown, toHall, LEVELS, CLIMBS, LIFTS, UP } = MALL, NEAR = 45, FAR = 85, SPEED = 0.5, TREAD = 0.4, DROOM = 1.0, CO = Math.cos(Math.PI / 6);      // from how far off it is fetched, and let go again (m); how fast an escalator runs (m/s) and how deep a step is

  // ----------------------------------------------------------------------------- the entrances
  // Each is as wide as in the plan. In it go one or more pairs of sliding doors, each of which clears 2 m; gaps: where, from its middle to the right as one looks in
  const GATES = MALL.DOORS.filter(d => d.open).map(d => { const [x, z] = toTown(d.x, d.y), a = d.side * D2R, G = MALL.gates.find(g => g.id === d.id), n = G.pairs, wide = Math.min(2, d.w - 0.5); return { id: d.id, d, g: G, x, z, hx: d.x, hy: d.y, z0: d.z, w: d.w, ux: Math.cos(a), uy: -Math.sin(a), ix: Math.sin(a), iy: Math.cos(a), gaps: Array.from({ length: n }, (_, i) => { const m = (i - (n - 1) / 2) * 3.4; return { u: m, half: wide / 2, open: 0, walls: [] }; }) }; });      // (ux, uy: to the right, ix, iy: in; z0: how high its floor lies)
  const DOORS = GATES.flatMap(g => g.gaps.map((d, i) => ({ id: g.id + '.' + i, x: g.hx + g.ux * d.u, y: g.hy + g.uy * d.u, z: g.z0, h: g.d.side, w: 2.4, get open() { const k = d.open; return k * k * (3 - 2 * k); } }))), CABINS = LIFTS.flatMap(l => Array.from({ length: l.poly ? 2 : 1 }, (_, k) => ({ id: l.id, k, l, level: l.levels[k && l.levels.length > 1 ? 1 : 0], open: 0 })));
  const inGate = (g, a, b) => { const x = a - g.hx, y = b - g.hy; return [x * g.ux + y * g.uy, x * g.ix + y * g.iy]; }, nearest = () => { let b = null, bd = 1e9; for (const g of GATES) { const d = Math.hypot(g.x - P.x, g.z - P.z); if (d < bd) { bd = d; b = g; } } return [b, bd]; };

  const reach = g => g.g.reach;      // how far what belongs to an entrance reaches out before it
  // Landing, steps and rails belong to the street: they are there whether the hall is or not. (Else somebody who comes running would stand under the landing when it opens, and could not get up on it)
  for (const g of MALL.gates) if (g.rise > 0.05 || g.out > 0.2) {
    const [u0, u1] = g.span, C = [[u0, 0.1], [u1, 0.1], [u0, -g.reach - 0.7], [u1, -g.reach - 0.7]].map(([u, v]) => toTown(...g.to(u, v))), X = C.map(p => p[0]), Z = C.map(p => p[1]); FOOT.floor({ town: MALL.TOWN, ground: 'stone', box: [Math.min(...X), Math.min(...Z), Math.max(...X), Math.max(...Z)], y: (x, z) => { const q = MALL.before(...toHall(x, z)); return q === null ? null : UP + q; } });
    for (const L of g.sides) for (let i = 0; i + 1 < L.length; i++) FOOT.wall({ town: MALL.TOWN, a: toTown(...g.to(...L[i])), b: toTown(...g.to(...L[i + 1])), y0: g.up - g.rise - 0.2, y1: g.up + 0.9 });
  }

  // ----------------------------------------------------------------------------- what one walks on and into
  function site(p) {
    const up = p.up, CELL = 6, REACH = 7, grid = new Map(), EMPTY = { walls: [], blocks: [] }, R = p.room || {}, doors = new Map(), stores = new Map(); let x0 = 1e9, z0 = 1e9, x1 = -1e9, z1 = -1e9;
    const file = (o, k, a, b, c, d) => { for (let i = Math.floor((Math.min(a, c) - REACH) / CELL); i <= Math.floor((Math.max(a, c) + REACH) / CELL); i++) for (let j = Math.floor((Math.min(b, d) - REACH) / CELL); j <= Math.floor((Math.max(b, d) + REACH) / CELL); j++) { const q = i + ',' + j; (grid.get(q) || grid.set(q, { walls: [], blocks: [] }).get(q))[k].push(o); } x0 = Math.min(x0, a, c); x1 = Math.max(x1, a, c); z0 = Math.min(z0, b, d); z1 = Math.max(z1, b, d); };
    const wall = (a, b, z0, z1, more) => { const A = toTown(...a), B = toTown(...b), w = Object.assign({ a: A, b: B, y0: up + z0, y1: up + z1, off: false }, more); file(w, 'walls', ...A, ...B); return w; };
    for (const w of MALL.walls) {
      if (w.door && GATES.some(g => g.id === w.door)) continue; const q = wall(w.a, w.b, w.z0, w.z1, { thin: w.thin || 0 }); if (w.store) (stores.get(w.store) || stores.set(w.store, []).get(w.store)).push(q);
    }
    // what stands out into the walk before a store (38_mallmore.js)
    for (const o of MALL.fronts || []) for (const [u, v, d] of o.juts || []) { const at = (x, z) => MALL.from(o, x, z), z0 = o.z - 0.2, z1 = o.z + 2.6; wall(at(u, -d), at(v, -d), z0, z1); for (const e of [u, v]) wall(at(e, 0), at(e, -d), z0, z1); }
    // an entrance: what stands still of it, and before each pair of doors a wall that is there while they are shut
    for (const g of GATES) { const at = (u, v = 0) => [g.hx + g.ux * u + g.ix * v, g.hy + g.uy * u + g.iy * v]; const z = g.z0; let u = -g.w / 2; for (const q of g.gaps) { if (q.u - q.half - u > 0.05) wall(at(u), at(q.u - q.half), z - 0.2, z + 4); q.walls = [wall(at(q.u - q.half), at(q.u + q.half), z - 0.2, z + 4, { r: 0.2 })]; u = q.u + q.half; } if (g.w / 2 - u > 0.05) wall(at(u), at(g.w / 2), z - 0.2, z + 4); }
    // what the hall brings along (columns, cheeks of stairs), and what is set up in it (MALLTHINGS.solid: planters, benches, stands. h: where its front looks, which is +y in its own measure). (The ways through the hall go round all of it: 37_mall.js, standing)
    const box = (o, z0, z1) => { const q = toTown(o.x, o.y), e = Math.hypot(o.u, o.v), a = p.heading(Math.atan2(o.s, o.c) / D2R); file({ x: q[0], z: q[1], s: Math.sin(a), c: Math.cos(a), u: o.u, v: o.v, y0: up + z0, y1: up + z1 }, 'blocks', q[0] - e, q[1] - e, q[0] + e, q[1] + e); };
    if (typeof MALLTHINGS !== 'undefined') for (const s of MALLTHINGS.solid || []) box(MALL.boxOf(s.x, s.y, s.h, s.box), s.z, s.z + s.box[4]);
    for (const s of R.solid || []) {
      if (s.wall) { for (let i = 0; i + 1 < s.wall.length; i++) wall(s.wall[i], s.wall[i + 1], s.z0 || 0, s.z1 === undefined ? 4 : s.z1); continue; }
      const z = s.z === undefined ? s.z0 || 0 : s.z; box(MALL.boxOf(s.x || 0, s.y || 0, (s.h === undefined ? 180 : s.h) - 180, s.box), z, s.z1 === undefined ? z + s.box[4] : s.z1);
    }
    const about = (x, z) => grid.get(Math.floor(x / CELL) + ',' + Math.floor(z / CELL)) || EMPTY, step = MALL.before;
    const S = { town: MALL.TOWN, up, top: up + 13, wide: true, box: [x0 - 2, z0 - 2, x1 + 2, z1 + 2], ground: R.ground || 'tile', walls: [], blocks: [], about, place: p, stores, extra: [],
      get mid() { const g = nearest()[0]; return [g.x, g.z]; }, deep(x, z) { const [a, b] = toHall(x, z), g = nearest()[0], [u, v] = inGate(g, a, b); return Math.abs(u) < g.w ? v : 9; },
      y(x, z, y = up) { const [a, b] = toHall(x, z), q = MALL.floor(a, b, y - up); if (q !== null) return up + q; const s = step(a, b); return s !== null && Math.abs(up + s - y) < 0.6 ? up + s : null; },
      holds(x, z) { const [a, b] = toHall(x, z); return LEVELS.some(L => MALL.walk(a, b, L)); },
      opens(x, z) { return S.holds(x, z) || step(...toHall(x, z)) !== null; },
      bodies: () => (typeof MALLFOLK !== 'undefined' && MALLFOLK.bodies ? MALLFOLK.bodies(p) || [] : []).map(q => { const v = toTown(q.x, q.y); return [v[0], v[1], q.r]; }),
      passes(x, y, z) {      // (for the camera: under the ceiling of the level it is on, or up through an opening; not through walls, nor through what stands about)
        const [a, b] = toHall(x, z), h = y - up, on = LEVELS.filter(q => MALL.walk(a, b, q)); if (!on.length) { const s = step(a, b); return s !== null ? h > s + 0.12 && h < s + 3 ? 1 : 0 : LEVELS.some(q => inPoly(a, b, q.outer)) ? 0 : 2; }
        let L = null, f = 0; for (const q of on) { const z = MALL.lie(a, b, q); if (h > z) { L = q; f = z; } } if (!L || h - f > (L.n === 1 && !MALL.walk(a, b, LEVELS[1]) ? 4.3 : L.n > 1 ? 4.2 : 9)) return 0;      // (f: the floor of the level it is on. Over level 1 there may be an opening, up to the next ceiling)
        if (h - f < 0.12 && (L.n === 1 || MALL.ground(a, b, L))) return 0; const over = LEVELS[L.n]; if (over && MALL.ground(a, b, over) && h > MALL.lie(a, b, over) - DROOM) return 0; const A = about(x, z);
        for (const w of A.walls) { if (w.off || w.thin || y > w.y1 + 0.1 || y < w.y0 - 0.1) continue; const ux = w.b[0] - w.a[0], uz = w.b[1] - w.a[1], u = clamp(((x - w.a[0]) * ux + (z - w.a[1]) * uz) / (ux * ux + uz * uz || 1), 0, 1); if (Math.hypot(x - w.a[0] - ux * u, z - w.a[1] - uz * u) < 0.15) return 0; }
        for (const k of A.blocks) { if (y > k.y1 + 0.12 || y < k.y0 - 0.12) continue; const dx = x - k.x, dz = z - k.z; if (Math.abs(dx * k.c - dz * k.s) < k.u + 0.12 && Math.abs(dx * k.s + dz * k.c) < k.v + 0.12) return 0; }
        for (const q of S.bodies()) if (h - f < 1.95 && Math.hypot(q[0] - x, q[1] - z) < q[2] + 0.12) return 0; return 1;
      },
      // a store opens: of its front only the way in is let go. (Its room brings the posts beside that: 87_inside.js)
      goes(o, yes) {
        const f = o.front, W = stores.get(f.store) || [], G = MALL.waysIn(f, o.room.front, o.shift); for (const w of S.extra.filter(w => w.of === o)) { S.extra.splice(S.extra.indexOf(w), 1); for (const c of grid.values()) { const i = c.walls.indexOf(w); if (i >= 0) c.walls.splice(i, 1); } }
        for (const q of MALL.parts(f)) { const L = G.filter(g => g.f === q).sort((a, b) => a.u0 - b.u0); if (!L.length) continue; const m = toTown(q.x, q.y); for (const w of W) if (Math.abs(w.y0 - up + 1.2 - LEVELS[f.level - 1].z) < 0.1 && Math.hypot((w.a[0] + w.b[0]) / 2 - m[0], (w.a[1] + w.b[1]) / 2 - m[1]) < 0.6) w.off = yes;
          if (yes) { let u = q.span[0]; for (const g of [...L, null]) { const e = g ? g.u0 : q.span[1]; if (e - u > 0.05) S.extra.push(wall(MALL.from(q, u, 0), MALL.from(q, e, 0), q.z - 0.2, q.z + 4, { of: o })); if (g) u = g.u1; } } }
      } };
    return S;
  }

  // ----------------------------------------------------------------------------- coming and going
  let at = null, lost = false, fronts = null, names = null, lookT = 0, belt = 0, back = null; // inIt: the player is in the hall or in one of its stores. (On a threshold they may be in neither for a moment, and the hall must not go from under their feet: then it counts whether they are in the house and not before one of its entrances)
  const inIt = () => FOOT.room ? !!(FOOT.room.wide || FOOT.room.place && FOOT.room.place.o.hall) : AFOOT && !!at && at.state === 'open' && inHouse();
  const inHouse = () => { const [a, b] = toHall(P.x, P.z); return inPoly(a, b, MALL.BODY) && !GATES.some(g => { const [u, v] = inGate(g, a, b); return v < 0.15 && v > -reach(g) - 0.8 && Math.abs(u) < g.w / 2 + 0.4; }); };
  function seek() {
    const [, d] = nearest(), slow = AFOOT || Math.hypot(P.v, P.kl) < 1.6, here = INSIDE.can && TOWN.id === MALL.TOWN && MODE === 'drive' && !LRT.on() && (PACKS.has('room_mall') || !!window.TEST);
    if (at) { if (!inIt() && (!here || d > FAR || !AFOOT && !slow && d > 30)) { const p = at; let_go(); p.close(); } return; }
    if (here && slow && !lost && d < (AFOOT ? NEAR : 26)) come();
  }
  function come() {
    const p = at = INSIDE.open({ id: 'mall', name: 'Bellevue Square', room: 'mall', town: MALL.TOWN, x: MALL.x, z: MALL.z, h: MALL.h, up: UP, wide: true, site });
    p.ready.then(() => { if (at !== p) return; if (p.state !== 'open') { at = null; lost = true; return; }      // (it could not be made: not tried again and again)
      const G = p.side = new THREE.Group(); G.position.copy(p.G.position); G.rotation.copy(p.G.rotation); p.G.parent.add(G); MALL.stores(MALL.TOWN, TOWNS[MALL.TOWN].D); fronts = MALLKIT.hall(MALL.fronts, G); names = typeof SIGNS !== 'undefined' && SIGNS.hall ? SIGNS.hall(MALL.fronts, G) : null; panes = hang(G); seenOf.clear(); belts(G); for (const g of GATES) { const q = gateOf(g); if (q && q.leaf) q.leaf(false); } });
  }
  const gateOf = g => (MALL.gates || []).find(q => q.id === g.id);      // what of the outer wall stands in an entrance while the hall is not there (40_square.js)
  function let_go() { const p = at; at = null; if (fronts) fronts.free(); if (names) names.free(); if (panes) panes.free(); fronts = names = panes = null; for (const o of held.splice(0)) delete o.slot; if (INTERIOR.forget) INTERIOR.forget(); if (back) { back.geometry.dispose(); back = null; } if (p.side) { if (p.side.parent) p.side.parent.remove(p.side); p.side = null; } for (const g of GATES) { const q = gateOf(g); if (q && q.leaf) q.leaf(true); for (const d of g.gaps) d.open = 0; } }

  // ----------------------------------------------------------------------------- doors that open by themselves
  function doors(dt) {
    const S = at.site, shut = CITY.wanted() && !inIt(), folk = S.bodies(); for (const g of GATES) {
      const d = Math.hypot(g.x - P.x, g.z - P.z), far = d > 60 || shut && d < 14, by = (x, z) => { const [u, v] = inGate(g, ...toHall(x, z)); return v > -2.8 && v < 2.8 ? u : null; }, U = far ? [] : [AFOOT && Math.abs(FOOT.feet - at.up - g.z0) < 1 ? by(P.x, P.z) : null, ...folk.map(q => by(q[0], q[1]))].filter(u => u !== null);
      g.gaps.forEach((d, i) => { const want = U.some(u => Math.abs(u - d.u) < 1.9) ? 1 : 0; if (d.open !== want) { const was = d.open; d.open = clamp(d.open + (want ? dt / 0.6 : -dt / 1.0), 0, 1); if (!was || d.open === 1 && want) hiss(g, !!want); } for (const w of d.walls) w.off = d.open > 0.55; });
    }
  }
  function hiss(g, opens) { if (!AUD.on) return; const d = Math.hypot(g.x - P.x, g.z - P.z), k = 1 / (1 + d * d * 0.05); if (k < 0.06) return; try { FOOT.noise('bandpass', opens ? 900 : 700, 0.8, 0.22 * k, 0.5); FOOT.noise('lowpass', 240, 0.8, 0.5 * k, 0.4); if (!opens) FOOT.noise('lowpass', 170, 0.9, 0.8 * k, 0.14, 0.85); } catch (e) { } }

  // ----------------------------------------------------------------------------- escalators and elevators
  function carry(dt) {
    belt = (belt + SPEED * dt) % 1000; MALL.steps = belt; if (!AFOOT || !inIt() || FOOT.ME.hold) return; const [a, b] = toHall(P.x, P.z), z = FOOT.feet - at.up;
    for (const c of CLIMBS) { if (!c.goes || c.shut || z < c.z0 - 0.5 || z > c.z1 + 0.5) continue; const [r, f] = c.at(a, b); if (Math.abs(r) > 0.62 || f < 0.1 || f > c.len - 0.1 || Math.abs(c.z(f) - z) > 0.6) continue; const v = SPEED * dt * c.goes * (f > c.flat && f < c.len - c.flat ? CO : 1), p = toTown(...c.spot(r, f + v)); FOOT.carry(p[0] - P.x, p[1] - P.z); return; }
  }
  const lift = () => { if (!at || !AFOOT || !inIt() || FOOT.ME.hold) return null; const [a, b] = toHall(P.x, P.z), z = FOOT.feet - at.up; for (const l of LIFTS) for (let i = 0; i < l.levels.length; i++) { const n = l.levels[i], w = l.wait[n]; if (Math.abs(MALL.lie(w[0], w[1], LEVELS[n - 1]) - z) < 0.6 && Math.hypot(w[0] - a, w[1] - b) < 1.7) return { l, to: l.levels[(i + 1) % l.levels.length] }; } return null; };      // (from the topmost level it goes down to the first again)
  function ride(q) { FOOT.hold(true); LRT.chimes('lift'); FX.fade(() => { FOOT.hold(false); if (!at || !AFOOT || MODE !== 'drive') return; const w = q.l.wait[q.to], [x, z] = toTown(...w), a = Math.atan2(x - toTown(q.l.x, q.l.y)[0], z - toTown(q.l.x, q.l.y)[1]); FOOT.put(x, z, a, at.up + MALL.lie(w[0], w[1], LEVELS[q.to - 1]) - FOOT.street(x, z)); for (const c of CABINS) if (c.l === q.l && !c.k) { c.level = q.to; c.open = 1; } }); }
  // the cabin comes to where one waits for it, and its doors open
  function cabins(dt) { const q = lift(); for (const c of CABINS) { const me = q && q.l === c.l && !c.k, L = me ? MALL.levelAt(FOOT.feet - at.up).n : 0; if (me && c.level !== L) { if (c.open > 0) c.open = Math.max(0, c.open - dt / 0.9); else c.level += clamp(L - c.level, -dt * 0.35, dt * 0.35); continue; } c.open = clamp(c.open + (me ? dt / 0.9 : -dt / 1.2), 0, 1); } }
  FOOT.offer(() => { const q = lift(); return q ? { key: 'E', text: 'Take the elevator to level ' + q.to, go: () => ride(q) } : null; });
  FOOT.offer(() => { if (!AFOOT || !TOWN || TOWN.id !== MALL.TOWN || inIt()) return null; const [g, d] = nearest(); if (d > g.w / 2 + 2) return null; const [u, v] = inGate(g, ...toHall(P.x, P.z)); if (v > 0.3 || v < -2.2 || Math.abs(u) > g.w / 2) return null; if (!INSIDE.can) return { key: 'E', text: 'The mall needs ' + INSIDE.NEEDS, no: true }; if (at && at.state === 'open') return CITY.wanted() ? { key: 'E', text: 'Lose the police first', no: true } : null; return !lost && (at || PACKS.has('room_mall') || document.readyState === 'loading') ? { key: 'E', text: 'This door opens in a moment', no: true } : null; });

  // The steps: each a thing of its own, put where it is just now. All escalators run alike
  let steps = null, list = []; function belts(G) {
    if (steps) { G.add(steps); return; } const B = new PB('ribs'), w = 1.0, dark = col(0x3f4246), gray = col(0x7c8186), yellow = col(0xe0b23c); B.as('ribs', 0.4); B.box(0, -0.025, 0, w - 0.02, 0.05, TREAD, 0, gray); B.box(0, -0.135, -TREAD / 2 + 0.01, w - 0.02, 0.19, 0.02, 0, dark); B.as('paint'); B.box(0, 0.001, -TREAD / 2 + 0.025, w - 0.04, 0.003, 0.03, 0, yellow); for (const e of [-1, 1]) B.box(e * (w / 2 - 0.03), 0.001, 0, 0.03, 0.003, TREAD - 0.02, 0, yellow);
    list = []; for (const c of CLIMBS) if (c.moves && !c.shut) { const n = Math.ceil((2 * c.flat + (c.len - 2 * c.flat) / CO) / TREAD) + 1; for (let i = 0; i < n; i++) list.push([c, i]); }
    steps = new THREE.InstancedMesh(B.geom(true), solidMat({ indoor: 1 }), list.length); steps.frustumCulled = false; steps.castShadow = false; steps.receiveShadow = true; steps.instanceMatrix.setUsage(THREE.DynamicDrawUsage); G.add(steps);
  }
  const _s = new THREE.Matrix4(); function roll() {      // s: how far along the belt, which is flat, then slopes, then flat
    list.forEach(([c, i], k) => { const run = (c.len - 2 * c.flat) / CO, all = 2 * c.flat + run, s = i * TREAD + (c.goes > 0 ? belt % TREAD : TREAD - belt % TREAD) - TREAD / 2, f = s < c.flat ? s : s < c.flat + run ? c.flat + (s - c.flat) * CO : c.len - (all - s), [x, y] = c.spot(0, f), h = Math.atan2(c.ux, c.uy); if (f < 0 || f > c.len) _s.makeScale(0, 0, 0); else { _s.makeRotationY(Math.PI - h).setPosition(x, (c.z(f - 0.3) + 2 * c.z(f) + c.z(f + 0.3)) / 4, -y); } steps.setMatrixAt(k, _s); }); steps.instanceMatrix.needsUpdate = true;
  }

  // ----------------------------------------------------------------------------- the stores whose rooms are not there just now
  // Behind the front of each hangs a picture of its room, as behind the panes in the streets; but here one passes at arm's length, by ways in that stand wide open. So the game takes these pictures itself (INTERIOR.photograph): of the very
  // room, in the store's own look, by five eyes side by side before its front, and with each spot goes how far back it lies. So the line of sight is followed through the picture of the eye that stands nearest to it until it comes upon
  // something, at the latest on the walls, floor or ceiling of the room (it is a box): things stand in their place from near and from far, and when the room itself comes it looks no different. (In steps as wide as a spot of the depth, else the leg of a chair falls through; and what is found is looked up a
  // little farther in than its edge, for there the picture still shows what lies beside it.) What lies hidden behind something in that
  // picture is looked up in the one of the next eye (sure: whether it could be seen), and if it is not seen there either it is as what is seen beside it. SLOTS of them are kept, those of the stores nearest to the player; a store that has none yet shows the common picture of a room like its own (FACADE.BEHIND), in its colors. The picture hangs BACK
  // meters behind the line of the front, because the show window stands before it; the strip between the two goes on in the colors of its edge. What of the room stands in that strip (a bar along the glass, lanterns over it) is in the picture as well, and the line of sight is followed from AHEAD meters before it on
  // OFF, EYES: how far before the picture its eyes stand, and how far to the side of its middle. (They stand about as far off as whoever sees it, for nearer by the room itself comes; from closer up the depth of the room would be drawn much smaller, and so coarser)
  const BACK = 1.24, FROM = 0.03, AHEAD = BACK - 0.24 - FROM, TOP = 3.2, OFF = 12, EYES = [-13, -6.4, 0, 6.4, 13], EYE = { value: new THREE.Vector3() }; let panes = null; const DEEP = () => `texelFetch( ${PRESS ? 'tDeep' : 'tShot'}, ivec3( clamp( u, vec2( 0.004, 0.008 ), vec2( 0.996, 0.992 ) ) * vec2( ${INTERIOR.SHOTS.W / 2}.0, ${INTERIOR.SHOTS.H / 2}.0 ), int( L ) ), 0 ).${PRESS ? 'r' : 'a'}`, paneMat = (() => {      // (EYE: where the camera is that draws just now; three.js does not tell a plain material)
    let m = null; return () => { if (m) return m; const S = INTERIOR.SHOTS; m = new THREE.MeshBasicMaterial({ color: 0xffffff }); m.onBeforeCompile = sh => {
    withGU(sh); Object.assign(sh.uniforms, { cameraPosition: EYE, tWin: FACADE.U.tWin, tWinR: FACADE.U.tWinR, uWin: FACADE.U.uWin, tShot: { get value() { return S.value || NOSHOT; } }, tDeep: { get value() { return S.deep || NOSHOT; } }, uShotK: S.k }); const IO = 'varying vec3 vE, vT; varying vec4 vQ, vR; varying vec3 vS, vW;';
    sh.vertexShader = sh.vertexShader.replace('#include <common>', `#include <common>
attribute vec4 aP, aR; attribute vec3 aS, aT, aW, aO; attribute vec2 aH; ${IO}`).replace('#include <begin_vertex>', `#include <begin_vertex>
 { vec3 c = ( cameraPosition - modelMatrix[ 3 ].xyz ) * mat3( modelMatrix ) - aO; vQ = aP; vR = aR; vS = aS; vT = aT; vW = aW; vE = vec3( - aH.x * c.x - aH.y * c.z, c.y, - aH.y * c.x + aH.x * c.z - ${BACK} ); if ( aS.x < - 1.5 ) transformed = vec3( 0.0 ); }`);
    // vQ: the spot on the picture (to the right, up; z: 1 on the strip before it; w: how high up the picture goes); vE: the eye, as seen from there; vR: the room: from where to where it goes sideways, how deep behind the picture, how high; vS: which slot (-1: none yet), which common picture, where the middle of that is; vW: from where to where the picture goes, its middle
    sh.fragmentShader = sh.fragmentShader.replace('#include <common>', `#include <common>
uniform sampler2D tWin, tWinR; uniform vec4 uWin; uniform mediump sampler2DArray tShot, tDeep; uniform float uShotK; ${IO}
${FACADE.BEHIND}
float deep( vec2 u, float L ) { return ${DEEP()} * ( vR.z + ${AHEAD.toFixed(2)} ) - ${(AHEAD - 0.04).toFixed(2)}; }
vec4 shot( float i, vec2 p, vec2 d, float t, float lod, bool plain ) {
 vec2 e = vec2( vW.z + ( i < 0.5 ? ${EYES[0].toFixed(1)} : i < 1.5 ? ${EYES[1].toFixed(1)} : i < 2.5 ? ${EYES[2].toFixed(1)} : i < 3.5 ? ${EYES[3].toFixed(1)} : ${EYES[4].toFixed(1)} ), 1.6 ), o = vec2( vW.x, 0.0 ), s = 1.0 / vec2( vW.y - vW.x, vQ.w ), a = ( e + ( p - d * ${AHEAD.toFixed(2)} - e ) * ${(OFF / (OFF - AHEAD)).toFixed(6)} - o ) * s, b = ( e + ( p + d * t - e ) * ( ${OFF.toFixed(1)} / ( ${OFF.toFixed(1)} + t ) ) - o ) * s;
 float L = floor( vS.x * 5.0 + i + 0.5 ), w0 = ${(1 / (OFF - AHEAD)).toFixed(6)}, w1 = 1.0 / ( ${OFF.toFixed(1)} + t ), k0 = 0.0, at = 1.0, sure = 1.0; bool front = true;
 #define BEHIND( k ) ( 1.0 / mix( w0, w1, k ) - ${OFF.toFixed(1)} - deep( mix( a, b, k ), L ) )
 if ( ! plain ) { float far = length( ( b - a ) * vec2( ${S.W / 2}.0, ${S.H / 2}.0 ) ), n = ceil( clamp( far, 1.0, 48.0 ) ), beside = 1.0; for ( int j = 1; j < 49; j ++ ) { float k = min( float( j ) / n, 1.0 );
  if ( BEHIND( k ) < 0.0 ) { front = true; k0 = k; }
  else if ( front ) { float k1 = k; for ( int q = 0; q < 4; q ++ ) { float m = ( k0 + k1 ) * 0.5; if ( BEHIND( m ) < 0.0 ) k0 = m; else k1 = m; } if ( BEHIND( k1 ) < 0.3 ) { at = min( k1 + min( 0.05, 0.8 / max( far, 0.01 ) ), 1.0 ); break; } front = false; beside = max( k0 - 1.5 / max( far, 1.5 ), 0.0 ); }
  if ( k > 0.999 ) { if ( ! front ) { at = beside; sure = 0.02; } break; } } }
 vec3 c = textureLod( tShot, vec3( clamp( mix( a, b, at ), vec2( 0.004, 0.008 ), vec2( 0.996, 0.992 ) ), L ), lod ).rgb; return vec4( c * c * uShotK, sure ); }`)
      .replace('#include <map_fragment>', `
 { vec3 p = vec3( vQ.x, min( vQ.y, vQ.w - 0.01 ), 0.0 ), d = ( p - vec3( vE.xy, vE.z ) ) / max( - vE.z, 0.06 ); float w = length( fwidth( vQ.xy ) ) * 0.5, strip = step( 0.5, vQ.z ); if ( strip > 0.5 ) d = ( p - vE ) / max( - vE.z, 0.6 );
  if ( vS.x > - 0.5 ) { vec3 o = 1.0 / ( abs( d ) + 1e-4 ), f = vec3( d.x > 0.0 ? vR.y - p.x : p.x - vR.x, d.y > 0.0 ? vR.w - p.y : p.y, vR.z ) * vec3( o.xy, 1.0 ); float t = clamp( min( min( f.x, f.y ), f.z ), 0.0, vR.z ), x = p.x - d.x * ${OFF.toFixed(1)} - vW.z, lod = strip > 0.5 ? 3.0 : clamp( log2( w * 2.0 * ${S.W.toFixed(1)} / ( vW.y - vW.x ) ), 0.0, 4.0 ); bool plain = strip > 0.5 || lod > 2.6;
   float i = x < ${EYES[1].toFixed(1)} ? ( x - ${EYES[0].toFixed(1)} ) / ${(EYES[1] - EYES[0]).toFixed(1)} : x < 0.0 ? 1.0 + ( x - ${EYES[1].toFixed(1)} ) / ${(-EYES[1]).toFixed(1)} : x < ${EYES[3].toFixed(1)} ? 2.0 + x / ${EYES[3].toFixed(1)} : 3.0 + ( x - ${EYES[3].toFixed(1)} ) / ${(EYES[4] - EYES[3]).toFixed(1)}; i = clamp( i, 0.0, 3.999 ); float k = smoothstep( 0.34, 0.66, fract( i ) ); i = floor( i ); bool more = k > 0.5; if ( more ) k = 1.0 - k; vec4 c = shot( more ? i + 1.0 : i, p.xy, d.xy, t, lod, plain ); if ( k > 0.005 || c.a < 0.5 ) { vec4 q = shot( more ? i : i + 1.0, p.xy, d.xy, t, lod, plain ); float u = ( 1.0 - k ) * c.a, v = max( k, c.a < 0.5 ? 0.1 : 0.0 ) * q.a; c.rgb = ( c.rgb * u + q.rgb * v ) / ( u + v ); } diffuseColor.rgb = c.rgb; }
  else if ( uWin.x > 0.5 && vS.y > -0.5 ) diffuseColor.rgb = behind( vec2( p.x - vS.z, p.y - 0.02 ), d.xy, ( vW.z - vE.x ) / max( - vE.z, 0.1 ), vS.y, strip > 0.5 ? 0.3 : w ) * vT * uShotK * 0.135; else diffuseColor.rgb = vT * uShotK * 0.3; }`);      // (as bright as the photographs are, INTERIOR.SHOTS.k: from out here a store is no brighter than the hall by day)
  }; m.customProgramCacheKey = () => 'behind the fronts of a hall'; return m; }; })();
  const NOSHOT = new THREE.DataTexture2DArray(new Uint8Array(4), 1, 1, 1); NOSHOT.needsUpdate = true;
  // One mesh for each arm and level. What of it belongs to which store is noted, so that it can be changed when its picture has come, and taken away while its room is there
  // The common picture of a store: the one of its own kind of room, or of the kind that comes nearest to it. And how much of each color: as its walls and floor are to those in the picture (front.inside, front.floor: data/mall_stores.jsonl)
  const NEXT = { toys: 'street', large: 'street', shoes: 'street', tech: 'street', showroom: 'street', x_apple: 'street', books: 'cafe' }, common = o => { const R = WINDOWS.rooms || {}, k = [o.kind, o.front.sort, NEXT[o.front.sort], 'boutique'].find(k => R[k]), b = R[k + '2']; return b && hashStr(o.id + 'shot') < 0.5 ? b : R[k] || null; };
  function dyed(o, w) {
    const F = o.front.like && o.front.like.front || {}, I = F.inside || [], put = { wall: I[0], wall2: I[1] || I[0], panel: I[2] || I[1], floor: F.floor && F.floor.c }, SHARE = { wall: 0.44, wall2: 0.12, floor: 0.24, panel: 0.06 }, a = [0.12, 0.12, 0.12], b = [0.12, 0.12, 0.12]; if (!w || !w.slots) return [1, 1, 1];
    for (const s in SHARE) { const q = w.slots[s] && w.slots[s][1]; if (!q || typeof put[s] !== 'string') continue; const c = C(PLACES.hex(put[s])); [c.r, c.g, c.b].forEach((v, i) => { a[i] += SHARE[s] * v * 0.85; b[i] += SHARE[s] * q[i]; }); } return a.map((v, i) => clamp(v / b[i], 0.4, 1.9));
  }
  const NONE = typeof MALLINSIDE === 'undefined' ? -1 : -2;      // (a store that has no picture yet: the common one, or nothing, where 38_mallinside.js draws a room behind every front)
  const box = o => o.room || { w: o.front.span[1] - o.front.span[0], d: Math.max(3, o.front.depth || 8), h: 3.6 };      // (what room the picture stands for)
  const opens = o => { const q = o.front.look; return q && q.H ? clamp(Math.min(q.H, o.front.head || q.H), TOP, 4.4) : TOP; }, topOf = o => Math.min(opens(o), box(o).h);      // (how high the front is open, and how high up the picture goes: as far, else the sky would be seen over it, but not higher than the ceiling; over that the ceiling goes on)
  function hang(G) {
    const by = new Map(); for (const o of MALL.shops()) if (o.front.see && o.front.see[1] - o.front.see[0] > 0.3) (by.get(o.front.arm) || by.set(o.front.arm, []).get(o.front.arm)).push(o); const meshes = new Map(), at = new Map();
    for (const [arm, L] of by) {
      const A = { position: [], aP: [], aR: [], aS: [], aT: [], aW: [], aO: [], aH: [] }, I = []; for (const o of L) {
        const f = o.front, [a, b] = f.see, R = box(o), w = common(o), t = dyed(o, w), h = f.h * D2R, c = Math.cos(h), s = Math.sin(h), n0 = A.position.length / 3, mid = (a + b) / 2, up = topOf(o), H = Math.min(opens(o), f.look && f.look.H || TOP) + 0.05;
        const quad = P => { const n = A.position.length / 3; for (const [u, y, v, pu, py, strip] of P) { const [x, q] = MALL.from(f, u, v); A.position.push(x, f.z + y, -q); A.aP.push(pu, py, strip, up); A.aR.push(o.shift - R.w / 2, o.shift + R.w / 2, R.d - BACK + 0.24, R.h); A.aS.push(NONE, w ? w.row : -1, o.shift); A.aT.push(...t); A.aW.push(a, b, mid); A.aO.push(f.x, f.z, -f.y); A.aH.push(c, s); } I.push(n, n + 1, n + 2, n, n + 2, n + 3); };
        quad([[a, 0, BACK, a, 0, 0], [b, 0, BACK, b, 0, 0], [b, H, BACK, b, H, 0], [a, H, BACK, a, H, 0]]); const e = 0.03; quad([[a, 0.002, e, a, 0.02, 1], [b, 0.002, e, b, 0.02, 1], [b, 0.002, BACK, b, 0.02, 1], [a, 0.002, BACK, a, 0.02, 1]]); quad([[a, H, BACK, a, H, 1], [b, H, BACK, b, H, 1], [b, H, e, b, H, 1], [a, H, e, a, H, 1]]); quad([[a, 0, e, a, 0, 1], [a, 0, BACK, a, 0, 1], [a, H, BACK, a, H, 1], [a, H, e, a, H, 1]]); quad([[b, 0, BACK, b, 0, 1], [b, 0, e, b, 0, 1], [b, H, e, b, H, 1], [b, H, BACK, b, H, 1]]);
        at.set(o, { arm, from: n0, n: A.position.length / 3 - n0 });
      }
      const g = new THREE.BufferGeometry(); for (const k in A) g.setAttribute(k, new THREE.Float32BufferAttribute(A[k], k === 'position' || k === 'aS' || k === 'aT' || k === 'aW' || k === 'aO' ? 3 : k === 'aH' ? 2 : 4)); g.setIndex(I); g.computeBoundingSphere(); const m = new THREE.Mesh(g, paneMat()); m.name = 'panes ' + arm; m.matrixAutoUpdate = false; m.onBeforeRender = (r, s, cam) => { EYE.value.setFromMatrixPosition(cam.matrixWorld); }; G.add(m); meshes.set(arm, m);
    }
    const set = o => { const q = at.get(o), g = meshes.get(q.arm).geometry.attributes.aS; for (let i = q.from; i < q.from + q.n; i++) g.array[i * 3] = o.gone ? -2 : o.slot === undefined ? NONE : o.slot; g.needsUpdate = true; };
    return { set, show(arm, yes) { const m = meshes.get(arm); if (m) m.visible = yes; }, meshes, free() { for (const m of meshes.values()) { if (m.parent) m.parent.remove(m); m.geometry.dispose(); } } };
  }
  // Whose turn it is to be photographed (while no room is on its way, for that goes first): of the stores that have no picture yet, in the arms one sees, the nearest of those that are in view, counters a little sooner, as they stand wide open, and wide fronts too, as they fill the view; then those one would see if one
  // turned round. When all slots are taken, that one gives its own back that lies much farther off. (From one spot in the hall one sees into forty stores at most, turning round once)
  // (two at a time: what the second needs is fetched while the first is being taken; and the next one as soon as one is done)
  const held = []; let busy = 0; function shoot() {
    if (busy > 1 || !panes || !INTERIOR.photograph || INSIDE.of(MALL.TOWN).some(p => p.mall && p.state === 'coming')) return; const [a, b] = toHall(-camera.position.x, camera.position.z), z = camera.position.y - UP, D = camera.getWorldDirection(eye), [u, v] = toHall(MALL.x - D.x, MALL.z + D.z), off = o => Math.hypot(o.front.x - a, o.front.y - b) + 3 * Math.abs(o.front.z + 1.6 - z) - 1.5 * (o.front.see[1] - o.front.see[0]), want = o => { const f = o.front, x = f.x - a, y = f.y - b, h = f.h * D2R; return off(o) + (x * u + y * v > 0.6 * Math.hypot(x, y) * Math.hypot(u, v) ? 0 : 30) + (x * Math.sin(h) + y * Math.cos(h) < 1 ? 0 : 60) - (f.counter ? 10 : 0); }, L = MALL.stores().filter(o => o.slot === undefined && !o.taken && !o.gone && !o.missed && PACKS.has('room_' + o.kind) && (!INTERIOR.sees || INTERIOR.sees(o.front.arm))).filter(o => off(o) < 70).map(o => [want(o), o]).sort((p, q) => p[0] - q[0])[0]; if (!L) return;
    let slot = held.length; if (slot >= INTERIOR.SHOTS.slots) { const F = held.map((o, i) => [off(o), i]).sort((p, q) => q[0] - p[0])[0]; if (F[0] < off(L[1]) + 12) return; slot = F[1]; const was = held[slot]; delete was.slot; panes.set(was); } const o = L[1], f = o.front, p = panes; busy++; o.taken = true; held[slot] = o;
    INSIDE.dressed(o.place).then(look => INTERIOR.photograph(o.kind, look, { slot, see: [f.see[0] - o.shift, f.see[1] - o.shift], top: topOf(o), plane: BACK - 0.24, near: FROM, far: OFF - BACK + 0.24, eyes: EYES, deep: box(o).d - BACK + 0.24, y: 1.6, place: o.place, name: o.place.name, seed: Math.floor(hashStr(o.id) * 1e9) })).catch(e => { console.error(e); return false; }).then(ok => { busy--; o.taken = false; if (held[slot] === o) { if (ok) o.slot = slot; else o.missed = true; if (panes === p && p) p.set(o); } if (panes === p && at && at.state === 'open' && at.G.visible) shoot(); }); shoot();
  }

  // ----------------------------------------------------------------------------- once a step, once a picture
  function step(dt) { if ((lookT -= dt) <= 0) { lookT = 0.25; seek(); if (at && at.state === 'open' && at.G.visible) shoot(); } if (!at || at.state !== 'open' || !at.site) return; doors(dt); carry(dt); cabins(dt); }
  const seenOf = new Map(); function frame(dt) {
    const T = typeof MALLTHINGS === 'undefined' ? null : MALLTHINGS; if (!at || at.state !== 'open') { if (T) T.frame(null, dt); return; } const on = at.G.visible; if (T) { if (on || !T.state) T.frame(at, dt); else if (T.on) T.state.group.visible = false; }      // (they are made ready as soon as the hall is there)
    if (at.side) at.side.visible = on; if (!on) return;
    if (panes && INTERIOR.sees) for (const arm of panes.meshes.keys()) { const yes = !!INTERIOR.sees(arm); if (seenOf.get(arm) === yes) continue; seenOf.set(arm, yes); panes.show(arm, yes); if (fronts) fronts.show(arm, yes); if (names) names.show(arm, yes); }      // (what stands in an arm one does not see goes with it)
    if (fronts) fronts.step(camera); if (names) names.step(camera); if (steps && steps.parent) roll(); }
  const spot = (x, z, y) => { const [a, b] = toHall(x, z), L = MALL.levelAt(clamp(y - UP, 0, 11)); return { arm: MALL.armAt(a, b), level: L.n }; };
  // ----------------------------------------------------------------------------- what is seen of the street from in here, and of the hall from out there
  // From within, the town is drawn only as far as it can be seen through one of the glass doors: those on the level the camera is on, with no wall between
  const RIM = LEVELS.map(L => [L.outer, ...L.blocks].flatMap(P => P.map((a, i) => [a, P[(i + 1) % P.length]]))), GLASS = MALL.DOORS.filter(d => !d.store), eye = new THREE.Vector3(), look = new THREE.Frustum(), pm = new THREE.Matrix4(), ball = new THREE.Sphere();
  const open = (p, q, E) => { const dx = q[0] - p[0], dy = q[1] - p[1]; for (const [a, b] of E) { const ex = b[0] - a[0], ey = b[1] - a[1], D = dx * ey - dy * ex; if (Math.abs(D) < 1e-9) continue; const gx = a[0] - p[0], gy = a[1] - p[1], t = (gx * ey - gy * ex) / D, u = (gx * dy - gy * dx) / D; if (t > 0 && t < 0.995 && u >= 0 && u <= 1) return false; } return true; };
  function sight() {
    const [a, b] = toHall(-camera.position.x, camera.position.z), L = MALL.levelAt(clamp(camera.position.y - UP - 1.5, 0, 11)), out = []; for (const d of GLASS) {
      if (d.level !== L.n || Math.hypot(d.x - a, d.y - b) > 120) continue; const t = d.side * D2R, ix = Math.sin(t), iy = Math.cos(t); if ((a - d.x) * ix + (b - d.y) * iy < 0.05) continue; const P = [[d.x0, d.y0], [d.x1, d.y1]], at = u => [lerp(P[0][0], P[1][0], u) + ix * 0.1, lerp(P[0][1], P[1][1], u) + iy * 0.1]; if ([0.1, 0.5, 0.9].some(u => open([a, b], at(u), RIM[L.n - 1]))) out.push([P[0], P[1], d.z, d.z + 3.6]); }
    return out;
  }
  function seen() {
    camera.updateMatrixWorld(); look.setFromProjectionMatrix(pm.multiplyMatrices(camera.projectionMatrix, eye.setFromMatrixPosition(camera.matrixWorld) && camera.matrixWorldInverse.copy(camera.matrixWorld).invert())); const [a, b] = toHall(-camera.position.x, camera.position.z);
    return GATES.some(g => { const [, v] = inGate(g, a, b), d = Math.hypot(g.hx - a, g.hy - b); if (v > 0.2 || d > 70) return false; ball.center.set(-g.x, UP + 1.6, g.z); ball.radius = g.w / 2 + 1; return look.intersectsSphere(ball); });
  }
  // On the little map, for somebody in here: the level they are on, with its stores, openings, stairs and entrances, and the names of the stores close by
  const PLAN = MALL.plan || [], pages = [], level1 = () => MALL.levelAt(FOOT.feet - UP); function page(L) {
    if (pages[L.n]) return pages[L.n]; const way = (P, C) => { C.forEach((p, i) => (i ? P.lineTo(p[0], p[1]) : P.moveTo(p[0], p[1]))); P.closePath(); }, S = new Path2D(), W = new Path2D(), H = new Path2D(), E = new Path2D(), D1 = new Path2D(), Q = PLAN[L.n - 1] || { stores: {} }; for (const k in Q.stores) { const q = Q.stores[k], C = []; for (let i = 0; i < q.length; i += 2) C.push([q[i], q[i + 1]]); way(S, C); } way(W, L.outer); for (const b of L.blocks) way(W, b); for (const h of L.holes) way(H, h);
    for (const c of CLIMBS) if (!c.shut && (Math.abs(c.z0 - L.z) < 1.6 || Math.abs(c.z1 - L.z) < 1.6)) for (let f = 0.2; f < c.len; f += c.moves ? 0.8 : 0.6) { const a = c.spot(-c.w / 2, f), b = c.spot(c.w / 2, f); E.moveTo(...a); E.lineTo(...b); } for (const l of LIFTS) if (l.levels.includes(L.n)) E.rect(l.x - 1.1, l.y - 1.1, 2.2, 2.2); for (const d of MALL.DOORS) if (d.level === L.n && !d.store) { D1.moveTo(d.x0, d.y0); D1.lineTo(d.x1, d.y1); } return pages[L.n] = { S, W, H, E, D1 };
  }
  function map(g) {
    if (!at || !inIt()) return; const q = page(level1()), o = toTown(0, 0), a = toTown(1, 0), b = toTown(0, 1), X = MAPIMG.X, Y = MAPIMG.Y; g.save(); g.transform(X(a[0]) - X(o[0]), Y(a[1]) - Y(o[1]), X(b[0]) - X(o[0]), Y(b[1]) - Y(o[1]), X(o[0]), Y(o[1])); g.lineJoin = 'round';
    g.fillStyle = '#c9ccd0'; g.strokeStyle = '#f6f4ee'; g.lineWidth = 0.35; g.fill(q.S); g.fillStyle = '#fbf7ea'; g.fill(q.W, 'evenodd'); g.stroke(q.S); g.fillStyle = '#d3dce1'; g.strokeStyle = '#9fb0ba'; g.lineWidth = 0.25; g.fill(q.H); g.stroke(q.H); g.strokeStyle = '#6f7a84'; g.lineWidth = 0.3; g.stroke(q.E); g.strokeStyle = '#2f9e62'; g.lineWidth = 0.8; g.stroke(q.D1); g.restore();
  }
  function told(g, W, cy, k) {
    if (!at || !inIt()) return; const L = level1(), c = Math.cos(P.h), s = Math.sin(P.h); g.font = '600 13px system-ui,sans-serif'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.lineWidth = 3; g.strokeStyle = 'rgba(255,255,255,.85)'; g.fillStyle = '#2a3138'; g.lineJoin = 'round'; const done = [];
    for (const o of MALL.shops().filter(o => o.front.level === L.n).map(o => { const f = o.front, d = Math.min(5, f.depth / 2), [x, z] = toTown(...MALL.from(f, 0, d)); return [Math.hypot(x - P.x, z - P.z), o, x, z]; }).filter(q => q[0] < 34).sort((p, q) => p[0] - q[0])) { const dx = (MAPIMG.X(o[2]) - MAPIMG.X(P.x)) * k, dy = (MAPIMG.Y(o[3]) - MAPIMG.Y(P.z)) * k, x = W / 2 + dx * c + dy * s, y = cy - dx * s + dy * c, t = o[1].front.name.split(/ & |\u2019s |, /)[0].slice(0, 16), w = g.measureText(t).width; if (Math.hypot(x - W / 2, y - W / 2) > W / 2 - 24 || done.some(q => Math.abs(q[0] - x) < (q[2] + w) / 2 + 4 && Math.abs(q[1] - y) < 15)) continue; done.push([x, y, w]); g.strokeText(t, x, y); g.fillText(t, x, y); }
  }
  // whoever stands in the house where there is no floor: before the nearest store on their level, or, where no hall is any more, out by the nearest entrance -> [x, z, heading, how high above the street], or null (they are not in it)
  function out(x, z) {
    if (TOWN.id !== MALL.TOWN) return null; const [a, b] = toHall(x, z); if (!inPoly(a, b, MALL.BODY)) return null;
    if (at && at.state === 'open') { const y = FOOT.feet - UP, s = MALL.shops().map(o => [MALL.doorstep(o.front), o.front]).filter(([d]) => Math.abs(d[2] - y) < 2).sort(([p], [q]) => Math.hypot(p[0] - a, p[1] - b) - Math.hypot(q[0] - a, q[1] - b))[0]; if (s) { const [d, f] = s, [px, pz] = toTown(d[0], d[1]); return [px, pz, MALL.h + f.h * D2R, UP + d[2] - FOOT.street(px, pz)]; } }
    const g = GATES.slice().sort((p, q) => Math.hypot(p.hx - a, p.hy - b) - Math.hypot(q.hx - a, q.hy - b))[0], [px, pz] = toTown(g.hx - g.ix * 1.9, g.hy - g.iy * 1.9), [qx, qz] = toTown(g.hx - g.ix * 3, g.hy - g.iy * 3); return [px, pz, Math.atan2(qx - px, qz - pz)]; }
  return { get at() { return at && at.state === 'open' ? at : null; }, doors: DOORS, lifts: CABINS, get inIt() { return !!at && inIt(); }, GATES, site, step, frame, sight, seen, out, map, names: told, goes(o, yes, shut) { o.gone = yes; if (at && at.site && !(yes && shut)) at.site.goes(o, yes); if (panes) panes.set(o); }, spot, get fronts() { return fronts; } };
})();
