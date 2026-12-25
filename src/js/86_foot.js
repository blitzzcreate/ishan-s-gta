// =====================================================================================
// On foot. In every game that has the streets to itself (free driving and Grand Thief Auto VII) the player can get out of the car with F, walk about, and get in again.
// Out of the car, P (60_car.js) is where the player stands: the traffic, the police, the maps and the camera all go by P, and so they all follow the player without knowing the
// difference. The car is left where it stood, with something solid in its place. What is seen walking is the player's own figure (fig: 49_avatar.js). What the traffic reckons with is
// one of the people a game can put on the street (ME.p: PEDS.cast, 70_traffic.js), moved from here and never drawn; when a car knocks that one down, the figure takes over its place and pose.
//   FOOT.on()                      whether the player is on foot (AFOOT)
//   FOOT.fig                       their figure in the street, dressed as AVATAR.me, in the group of the town in play
//   FOOT.out(), FOOT.in()          free driving: out of the car (or a word on why not), and into it again if it is in reach -> whether that was done. (The Eastside has its own: 86_city.js)
//   FOOT.end(how)                  free driving: in the car again, whatever is going on (another game begins): where it stands or, when that is a long way off, at the curb near the player. 'drop': whoever asks puts it down
//   FOOT.put(x, z, h, up)          stand here, in the town in play, facing h (radians), so far above the street
//   FOOT.board(), FOOT.alight(o)   onto a train: the player is off the street (the car stays where it was left; on the Eastside it goes along); and off it, in whatever town is in play by then: o: { x, z, h, up }
//   FOOT.up                        how far above the street the player is. More than FOOT.HIGH and nothing in the street takes any notice of them (FOOT.above())
//   FOOT.car()                     where their car stands: { town, x, z, h }, or null (they are in it, or have none)
//   FOOT.floor({ town, box: [x0, z0, x1, z1], y(x, z), ground })      a floor that is not the street: how high it is at a point of the box (meters, the street of a town being 0), or null where there is none.
//                                  Whoever is on foot steps onto any that is up to STEP higher or lower than where they stand, the highest of them, also where the street has no ground. ground: what it sounds like (TREAD)
//   FOOT.wall({ town, a: [x, z], b: [x, z], y0, y1 })      something that cannot be walked through, from y0 to y1
//   FOOT.site({ town, up, top, box: [x0, z0, x1, z1], y(x, z, feet), ground, walls, blocks, bodies(), holds(x, z), opens(x, z), passes(x, y, z), wide, about(x, z) })      a room that comes and goes (87_inside.js), with a floor (y) and what stands in it: walls: [{ a, b, y0, y1 }, ...],
//                                  blocks: [{ x, z, s, c, u, v, y0, y1 }, ...]: boxes, turned by the angle whose sine and cosine are s and c, half as wide and deep as u and v; bodies(): [[x, z, radius], ...]: whoever stands about in it. holds: whether a spot is in it;
//                                  passes: whether a camera could be at a point: 0 no, 1 yes, in there, 2 yes, out in the street. -> the same, with free(): it is gone. FOOT.room: the one the player is in.
//                                  It counts for whoever stands about as high as its floor (up). A hall of several levels (87_mall.js) reaches up to top, and its y goes by how high somebody stands already; wide: other rooms stand in it, and whoever is in one of those
//                                  is in that one; about: { walls, blocks }: those near a point, where it has very many (off: a wall that is not there just now)
//   FOOT.offer(f)                  something to do close by: f() -> { key: 'E', text, no, go() } or null. It is shown at the foot of the screen and done on its key (no: it is only said, and the key does nothing)
//   FOOT.push = 0..1               how far their right hand is up to push a door; FOOT.hint(html, seconds): a line about the keys, if there is none just now
//   FOOT.hold(yes)                 the player does not walk, and the camera is somebody else's
//   FOOT.hands = f(fig, dt)        what they do with their hands while they stand or walk (a cup, a bag): called when the pose for it is made; null: nothing. FOOT.ME.sits = true: the figure is somebody else's altogether (87_dine.js: at a table)
//   FOOT.carry(dx, dz)             they are moved along by so much, if there is room
//   FOOT.lead([[x, z], ...], { h, v, then })      they walk along these points by themselves, whatever stands there (into a fitting room, up to a chair, to a bed), turn to h (radians) at the end, and then() is called. v: how fast (m/s); lead(null): no farther
// The rest is for the Eastside: ME (who walks), start and stop, free (room to stand), beside, park and unpark.
// =====================================================================================
const FOOT = (() => {
  const TAU = Math.PI * 2, wrap = a => { while (a > Math.PI) a -= TAU; while (a < -Math.PI) a += TAU; return a; }, ease = u => u * u * (3 - 2 * u);
  const WALK = 2.1, RUN = 6.4, SOFT = TEST.nogate ? [15, 24] : [8.5, 12.5], STEP = 0.45, WIDE = 0.28, HIGH = 1.2;      // m/s; how quickly they get going and stop, m/s/s; how high a step is taken in the stride; half the width of somebody; from how high up they are out of the way of the street
  const ME = { p: null, v: 0, hero: null, hb: null, tune: null, act: null, down: false, hold: false, real: 0, way: 0, side: 1, turn: 0, climb: 0, with: null };      // hero, hb, tune: the car, and its own size and weight, which it lends the figure meanwhile; act: something that takes a moment, done standing still (86_city.js); real: how fast they get on, walls and all; way: where they are going; side: which way round a post they last went; turn, climb: how fast they turn, and how steep it is under them
  const fig = new AVATAR.Figure(world); fig.show(false); let stale = true; AVATAR.hooks.push(() => { stale = true; });
  const dress = () => { if (stale) { stale = false; fig.dress(ME.with ? Object.assign({}, AVATAR.me, ME.with) : AVATAR.me); if (INTERIOR.on) INTERIOR.mirrored(fig.root); } };      // (ME.with: what they carry for a while and do not own: a paper bag, 87_wares.js. And they are seen in the mirrors of rooms)
  let car = null, riding = false, up = 0, feet = 0, onto = null, room = null, T = 0;      // car: free driving: where the car stands while the player is out of it; riding: they are on a train; feet: how high their soles are; onto: the floor they are on (null: the street); room: the room they are in (site)

  // ----------------------------------------------------------------------------- where somebody can stand
  const FLOORS = {}, WALLS = {}, SITES = [], add = (L, o) => { (L[o.town] || (L[o.town] = [])).push(o); return o; };
  const street = (x, z) => (onRoad(x, z) ? 0 : CURB) + LINKS.y(x, z);
  // the things about that are in the way of a person: posts, tree trunks, whoever stands about for the story, and cars, parked or in the traffic, each a rod along its middle, so that one walks along the side of it -> NEAR: x, z, how near one gets, and half the rod (x, z), ...
  const NEAR = [], MET = []; function carNear(c, x, z, h, r) { if (MET.includes(c)) return; MET.push(c); NEAR.push(x, z, r, Math.sin(h) * 1.25, Math.cos(h) * 1.25); }
  function near(x, z) {
    NEAR.length = MET.length = 0; const gx = Math.floor(x / 6), gz = Math.floor(z / 6);
    for (let i = gx - 1; i <= gx + 1; i++) for (let k = gz - 1; k <= gz + 1; k++) { const l = OGRID.get(i + ',' + k); if (l) for (const o of l) { if (o.brk && o.brk.out) continue; if (o.pk) carNear(o.pk, o.pk.x, o.pk.z, o.pk.h * D2R, o.r + 0.27); else if (o.left) carNear(o.left, o.left.x, o.left.z, o.left.h, o.r + 0.27); else NEAR.push(o.x, o.z, Math.min(o.r, 0.45) + 0.27, 0, 0); } }
    for (const o of DYN) if (o.car) carNear(o.car, o.car.x, o.car.z, o.car.h, o.r + 0.22); if (!TEST.nogate) for (const p of PEDS.actors()) if (p.act.on && !p.act.pup && !p.act.to && !p.kn) NEAR.push(p.x, p.z, 0.5, 0, 0); for (const q of OUTDOORS.near(P.x, P.z)) NEAR.push(q[0], q[1], 0.36, 0, 0);
  }
  let DX = 0, DZ = 0; const offIt = (i, x, z) => { DX = x - NEAR[i]; DZ = z - NEAR[i + 1]; const a = NEAR[i + 3], b = NEAR[i + 4]; if (a || b) { const u = clamp((DX * a + DZ * b) / (a * a + b * b), -1, 1); DX -= a * u; DZ -= b * u; } return Math.hypot(DX, DZ); };      // how far a point is from one of them (DX, DZ: which way)
  function clear(x, z) { near(x, z); for (let i = 0; i < NEAR.length; i += 5) if (offIt(i, x, z) < NEAR[i + 2]) return false; return true; }
  // what there is to stand on at a point for somebody whose soles are at y: the highest floor within a step of that, or the street -> whether there is any (FY: how high it is, FL: the floor, null: the street)
  let FL = null, FY = 0; function sole(x, z, y) {
    FL = null; const F = FLOORS[TOWN.id]; if (F) for (const f of F) { const b = f.box; if (x < b[0] || x > b[2] || z < b[1] || z > b[3]) continue; const q = f.y(x, z); if (q === null || q === undefined || q < y - STEP || q > y + STEP) continue; if (!FL || q > FY) { FL = f; FY = q; } }
    for (const S of SITES) { if (S.town !== TOWN.id || out4(S.box, x, z)) continue; const q = S.y(x, z, y); if (q === null || q < y - STEP || q > y + STEP) continue; if (!FL || q > FY) { FL = S; FY = q; } }
    if (!onGroundS(x, z)) return !!FL; const s = street(x, z); if (((!F && !FL) || Math.abs(s - y) <= STEP) && (!FL || s > FY)) { FL = null; FY = s; return true; } return !!FL;
  }
  const out4 = (b, x, z) => x < b[0] || x > b[2] || z < b[1] || z > b[3];
  const blockAt = (b, x, z) => { const dx = x - b.x, dz = z - b.z, p = dx * b.c - dz * b.s, q = dx * b.s + dz * b.c, e = Math.abs(p) - b.u, f = Math.abs(q) - b.v; let m = 0, n = 0, d; if (e <= 0 && f <= 0) { if (e > f) m = p < 0 ? -1 : 1; else n = q < 0 ? -1 : 1; d = Math.max(e, f); } else { m = Math.max(e, 0) * (p < 0 ? -1 : 1); n = Math.max(f, 0) * (q < 0 ? -1 : 1); d = Math.hypot(m, n); m /= d; n /= d; } WX = m * b.c + n * b.s; WZ = n * b.c - m * b.s; return d; }, slim = (b, y) => b.y1 - y < 1.05 ? 0.17 : 0.25;      // how far a point is from a box (less than 0: in it), WX, WZ: which way is out of it; how near one gets to it: what is lower than the elbows is passed closer by
  const wallAt = (w, x, z) => { const bx = w.b[0] - w.a[0], bz = w.b[1] - w.a[1], u = clamp(((x - w.a[0]) * bx + (z - w.a[1]) * bz) / (bx * bx + bz * bz || 1), 0, 1); WX = x - w.a[0] - bx * u; WZ = z - w.a[1] - bz * u; WU = u; return Math.hypot(WX, WZ); }, holds = (w, y) => y + 1.7 > w.y0 && y + 0.3 < w.y1; let WX = 0, WZ = 0, WU = 0;      // how far a point is from a wall (WX, WZ: which way; WU: how far along it, 0 and 1 being its ends); whether it holds back somebody whose soles are at y
  // The walls near a spot (within a meter of its square), by squares of 8 m: there are many hundreds in a town, and whoever looks for a way asks thousands of times. Sorted anew when some have been added
  const NONE1 = [], NETS = {}, sorted = id => { const W = WALLS[id]; let G = NETS[id]; if (!G || G.n !== W.length) { G = NETS[id] = { n: W.length, m: new Map() }; for (const w of W) for (let i = Math.floor((Math.min(w.a[0], w.b[0]) - 1) / 8); i <= Math.floor((Math.max(w.a[0], w.b[0]) + 1) / 8); i++) for (let k = Math.floor((Math.min(w.a[1], w.b[1]) - 1) / 8); k <= Math.floor((Math.max(w.a[1], w.b[1]) + 1) / 8); k++) { const q = i * 4096 + k; (G.m.get(q) || G.m.set(q, []).get(q)).push(w); } } return G.m; }, wallsBy = (x, z) => WALLS[TOWN.id] ? sorted(TOWN.id).get(Math.floor(x / 8) * 4096 + Math.floor(z / 8)) || NONE1 : null;
  // is there room to stand here for somebody whose soles are at y -> NEXT how high they would be, NOW the floor they would be on (null: the street)
  const level = (S, h) => S.top ? h > S.up - 1 && h < S.top : Math.abs(S.up - h) <= 1;      // whether a room is there for somebody whose soles are at h
  let NEXT = 0, NOW = null; function free(x, z, y = feet) {
    if (!sole(x, z, y)) return false; const h = FY, f = FL; if (!sole(x + WIDE, z, h) || !sole(x - WIDE, z, h) || !sole(x, z + WIDE, h) || !sole(x, z - WIDE, h)) return false; NEXT = h; NOW = f;
    const W = wallsBy(x, z); if (W) for (const w of W) if (holds(w, h) && wallAt(w, x, z) < WIDE - 0.001) return false;
    let inn = false; for (const S of SITES) { if (S.town !== TOWN.id || out4(S.box, x, z) || !level(S, h)) continue; if (S.shut && S.shut(x, z)) return false; const A = S.about ? S.about(x, z) : S; for (const w of A.walls) if (!w.off && holds(w, h) && wallAt(w, x, z) < (w.r || WIDE) - 0.001) return false; for (const b of A.blocks) if (holds(b, h) && blockAt(b, x, z) < slim(b, h) - 0.001) return false; for (const b of S.bodies()) if (Math.hypot(b[0] - x, b[1] - z) < b[2] + 0.2) return false; if ((S.opens || S.holds)(x, z)) inn = true; }
    return inn || (f && h - street(x, z) > HIGH) || clear(x, z);
  }
  // the nearest place with room for them: away from a wall straight off it, off a post to its side -> whether there is one (OUT); BUMP: it was only a post or a tree that was in the way
  const OUT = [0, 0], RING = [[0, 0], [WIDE, 0], [-WIDE, 0], [0, WIDE], [0, -WIDE]]; let BUMP = false; function squeeze(x, z, y) {
    BUMP = false; for (let n = 0; n < 9; n++) {
      if (free(x, z, y)) { OUT[0] = x; OUT[1] = z; return true; } let mx = 0, mz = 0, flat = n > 1; const W = wallsBy(x, z), h = sole(x, z, y) ? FY : y;
      if (W) for (const w of W) { if (!holds(w, h)) continue; const d = wallAt(w, x, z); if (d < WIDE && d > 1e-5) { mx += WX / d * (WIDE - d + 0.002); mz += WZ / d * (WIDE - d + 0.002); if (WU > 0 && WU < 1) flat = true; } }      // (the end of a wall is as good as a post)
      let inn = false; for (const S of SITES) { if (S.town !== TOWN.id || out4(S.box, x, z) || !level(S, h)) continue; if ((S.opens || S.holds)(x, z)) inn = true; const A = S.about ? S.about(x, z) : S;
        for (const w of A.walls) { if (w.off || !holds(w, h)) continue; const d = wallAt(w, x, z), r = w.r || WIDE; if (d < r && d > 1e-5) { mx += WX / d * (r - d + 0.002); mz += WZ / d * (r - d + 0.002); if (WU > 0 && WU < 1) flat = true; } }
        for (const b of A.blocks) { if (!holds(b, h)) continue; const w = slim(b, h), d = blockAt(b, x, z); if (d < w) { mx += WX * (w - d + 0.002); mz += WZ * (w - d + 0.002); if (Math.max(b.u, b.v) > 0.5) flat = true; } }
        for (const b of S.bodies()) { const dx = x - b[0], dz = z - b[1], d = Math.hypot(dx, dz) || 1e-3, q = b[2] + 0.2 - d; if (q > 0) { mx += dx / d * (q + 0.003); mz += dz / d * (q + 0.003); } } }
      for (const [a, b] of RING) if (!sole(x + a, z + b, h)) { flat = true; const px = x + a, pz = z + b, gx = groundS(px + 0.3, pz) - groundS(px - 0.3, pz), gz = groundS(px, pz + 0.3) - groundS(px, pz - 0.3), g = Math.hypot(gx, gz); if (g > 10) { mx += gx / g * 0.035; mz += gz / g * 0.035; } else { mx -= a * 0.2; mz -= b * 0.2; } }      // (the way the ground rises across a wall there is the way out of it)
      BUMP = !flat; if (!inn && h - street(x, z) < HIGH) { near(x, z); for (let i = 0; i < NEAR.length; i += 5) { const d = offIt(i, x, z) || 1e-3, q = NEAR[i + 2] - d; if (q > 0) { mx += DX / d * (q + 0.003); mz += DZ / d * (q + 0.003); if (NEAR[i + 2] > 0.8) BUMP = false; } } }      // (a car is as good as a wall)
      const m = Math.hypot(mx, mz); if (!m) return false; const k = Math.min(1, 0.3 / m); x += mx * k; z += mz * k;
    } return false;
  }
  // Whether somebody stands in a gap that has no way out, wherever that is (between tubs, behind a kiosk, in a corner full of people): over what is free round them, in steps of STEPS meters, one gets to fewer than OPEN spots. -> the nearest spot from where one gets on: [x, z, how high], or null: they do not
  function loosen() {
    const STEPS = 0.15, OPEN = 300, S = room, no = new Set(), at = (x, z) => Math.round(x / STEPS) * 1e6 + Math.round(z / STEPS), ask = SITES.filter(s => s.town === TOWN.id && !out4(s.box, P.x, P.z)).map(s => [s, s.bodies]); for (const [s, f] of ask) { const L = f.call(s); s.bodies = () => L; }      // (nobody moves while this is reckoned out: who is where is asked once. no: spots that are known to lead nowhere)
    const wide = (x0, z0, y0) => { if (!free(x0, z0, y0)) return false; const seen = new Set([0]), Q = [[0, 0, NEXT]]; for (let q = 0; q < Q.length && Q.length < OPEN; q++) { const [i, k, y] = Q[q]; for (const [a, b] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) { const n = (i + a) * 4096 + k + b; if (seen.has(n)) continue; seen.add(n); if (free(x0 + (i + a) * STEPS, z0 + (k + b) * STEPS, y)) Q.push([i + a, k + b, NEXT]); } } if (Q.length >= OPEN) return true; for (const [i, k] of Q) no.add(at(x0 + i * STEPS, z0 + k * STEPS)); return false; };
    try {
      if (wide(P.x, P.z, feet)) return null; for (let r = STEPS; r < 5; r += STEPS) for (let n = Math.max(8, Math.ceil(r * 14)), i = 0; i < n; i++) { const x = P.x + Math.sin(i / n * TAU) * r, z = P.z + Math.cos(i / n * TAU) * r; if (S && !S.holds(x, z) || no.has(at(x, z)) || !free(x, z, feet)) continue; const y = NEXT; if (wide(x, z, feet)) return [x, z, y]; } return null;
    } finally { for (const [s, f] of ask) s.bodies = f; }
  }
  // the same for what does not move, with more meters to spare: for a way that is looked out beforehand (76_nav.js: skirt)
  function roomAt(x, z, more = 0) {
    const w = WIDE + more; if (!onGroundS(x, z) || !onGroundS(x + w, z) || !onGroundS(x - w, z) || !onGroundS(x, z + w) || !onGroundS(x, z - w)) return false; const gx = Math.floor(x / 6), gz = Math.floor(z / 6), W = TEST.nogate ? null : wallsBy(x, z), y = street(x, z), k = WIDE + more * 0.5;
    if (W) for (const q of W) if (Math.min(q.a[0], q.b[0]) - x < k && x - Math.max(q.a[0], q.b[0]) < k && Math.min(q.a[1], q.b[1]) - z < k && z - Math.max(q.a[1], q.b[1]) < k && holds(q, y) && wallAt(q, x, z) < k) return false;
    for (let i = gx - 1; i <= gx + 1; i++) for (let k = gz - 1; k <= gz + 1; k++) { const l = OGRID.get(i + ',' + k); if (l) for (const o of l) { if (Math.abs(o.x - x) > 3 || Math.abs(o.z - z) > 3 || (o.brk && o.brk.out)) continue; const c = o.pk || o.left; if (c ? rod(x, z, c.x, c.z, o.pk ? c.h * D2R : c.h, 1.25) < 1.27 + more : Math.hypot(o.x - x, o.z - z) < Math.min(o.r, 0.45) + 0.27 + more * 0.5) return false; } } return true;
  }
  // In a room there may be spots where somebody could stand and that no way leads to: the strip inside a counter that is only an outline, the gap behind a shelf. Whoever is pushed in there does not get out again. So all of that counts as filled up (S.shut), and S.back(x, z) is the nearest spot
  // with a way out, for whoever stands in one after all. It is reckoned out once, when the room comes, on a grid (GRID, m; coarser in the largest of them): where a body has no room (2), or only one slimmer by half a square (1, so that no way is missed that is just wide enough); from there, over all that is left, from the ways in.
  // p: turns the town's meters into the room's and back; from: [[x, y], ...] in the room's; O: its outline, or [x0, y0, x1, y1] -> how much of it was shut (square meters), and where: spots(), [[x, y], ...]
  function pockets(S, p, from, O) {
    const R = O.length === 4 && typeof O[0] === 'number' ? [[O[0], O[1]], [O[2], O[1]], [O[2], O[3]], [O[0], O[3]]] : O; let x0 = 1e9, y0 = 1e9, x1 = -1e9, y1 = -1e9; for (const [x, y] of R) { x0 = Math.min(x0, x); x1 = Math.max(x1, x); y0 = Math.min(y0, y); y1 = Math.max(y1, y); }
    const GRID = (x1 - x0) * (y1 - y0) > 250 ? 0.09 : 0.06, w = Math.ceil((x1 - x0) / GRID), h = Math.ceil((y1 - y0) / GRID), A = new Uint8Array(w * h).fill(2), cell = (x, y) => { const i = Math.floor((x - x0) / GRID), k = Math.floor((y - y0) / GRID); return i < 0 || k < 0 || i >= w || k >= h ? -1 : k * w + i; }, mid = n => p.toWorld(x0 + (n % w + 0.5) * GRID, y0 + (Math.floor(n / w) + 0.5) * GRID);
    for (let k = 0; k < h; k++) { const y = y0 + (k + 0.5) * GRID, X = []; for (let i = 0, j = R.length - 1; i < R.length; j = i++) { const a = R[i], b = R[j]; if ((a[1] > y) !== (b[1] > y)) X.push(a[0] + (b[0] - a[0]) * (y - a[1]) / (b[1] - a[1])); } X.sort((a, b) => a - b); for (let q = 0; q + 1 < X.length; q += 2) for (let i = Math.max(0, Math.ceil((X[q] - x0) / GRID - 0.5)), e = Math.min(w - 1, Math.floor((X[q + 1] - x0) / GRID - 0.5)); i <= e; i++) A[k * w + i] = 0; }
    // (each wall and each box, turned into the room's own measure, over the squares near it; m: how a square lies to it -> how far it is off)
    const print = (a, b, c, d, r, off) => { const i0 = Math.max(0, Math.floor((a - r - x0) / GRID)), i1 = Math.min(w - 1, Math.floor((c + r - x0) / GRID)), k1 = Math.min(h - 1, Math.floor((d + r - y0) / GRID)); for (let k = Math.max(0, Math.floor((b - r - y0) / GRID)); k <= k1; k++) for (let i = i0, n = k * w + i0; i <= i1; i++, n++) { if (A[n] === 2) continue; const e = off(x0 + (i + 0.5) * GRID, y0 + (k + 0.5) * GRID); if (e < r - GRID / 2) A[n] = 2; else if (e < r) A[n] = 1; } };
    for (const q of S.walls) if (holds(q, S.up)) { const [ax, ay] = p.toRoom(q.a[0], q.a[1]), [bx, by] = p.toRoom(q.b[0], q.b[1]), ux = bx - ax, uy = by - ay, l = ux * ux + uy * uy || 1; print(Math.min(ax, bx), Math.min(ay, by), Math.max(ax, bx), Math.max(ay, by), q.r || WIDE, (x, y) => { const t = clamp(((x - ax) * ux + (y - ay) * uy) / l, 0, 1), m = x - ax - ux * t, n = y - ay - uy * t; return Math.sqrt(m * m + n * n); }); }
    for (const q of S.blocks) if (holds(q, S.up)) { const [cx, cy] = p.toRoom(q.x, q.z), [ex, ey] = p.toRoom(q.x + q.c, q.z - q.s), ux = ex - cx, uy = ey - cy, X = Math.abs(ux) * q.u + Math.abs(uy) * q.v, Y = Math.abs(uy) * q.u + Math.abs(ux) * q.v; print(cx - X, cy - Y, cx + X, cy + Y, slim(q, S.up), (x, y) => { const m = Math.abs((x - cx) * ux + (y - cy) * uy) - q.u, n = Math.abs((y - cy) * ux - (x - cx) * uy) - q.v; return m <= 0 && n <= 0 ? Math.max(m, n) : Math.sqrt(Math.max(m, 0) ** 2 + Math.max(n, 0) ** 2); }); }
    const Q = new Int32Array(w * h); let m = 0; const on = n => { if (A[n] < 2) { A[n] |= 8; Q[m++] = n; } }; for (const [x, y] of from) { const n = cell(x, y); if (n >= 0) on(n); } if (!m) return null;      // (no way in that anybody fits through: a counter)
    for (let q = 0; q < m; q++) { const n = Q[q], i = n % w, L = i > 0 && A[n - 1] !== 2, R = i < w - 1 && A[n + 1] !== 2, U = n >= w && A[n - w] !== 2, V = n + w < A.length && A[n + w] !== 2; if (L) { on(n - 1); if (U) on(n - w - 1); if (V) on(n + w - 1); } if (R) { on(n + 1); if (U) on(n - w + 1); if (V) on(n + w + 1); } if (U) on(n - w); if (V) on(n + w); }
    let cut = 0; for (let n = 0; n < A.length; n++) if (A[n] === 0) cut++; if (!cut) return null;
    S.shut = (x, z) => { const q = p.toRoom(x, z), n = cell(q[0], q[1]); return n >= 0 && A[n] === 0; };
    S.back = (x, z) => { const [a, b] = p.toRoom(x, z); let best = null, bd = 1e9; for (let q = 0; q < m; q++) { const n = Q[q]; if (A[n] !== 8) continue; const d = Math.hypot(x0 + (n % w + 0.5) * GRID - a, y0 + (Math.floor(n / w) + 0.5) * GRID - b); if (d < bd) { bd = d; best = n; } } return best === null ? null : mid(best); };
    return { area: cut * GRID * GRID, grid: GRID, spots() { const L = []; for (let n = 0; n < A.length; n++) if (A[n] === 0) L.push([x0 + (n % w + 0.5) * GRID, y0 + (Math.floor(n / w) + 0.5) * GRID]); return L; } };
  }
  // where the line from the one point to the other goes through a wall that stands on the street (wall): [x, z], or null
  function across(x0, z0, x1, z1) {
    if (TEST.nogate || !WALLS[TOWN.id]) return null; const near = Math.abs(x1 - x0) + Math.abs(z1 - z0) < 8, W = !near ? WALLS[TOWN.id] : Math.floor(x0 / 8) === Math.floor(x1 / 8) && Math.floor(z0 / 8) === Math.floor(z1 / 8) ? wallsBy(x0, z0) : [...new Set([...wallsBy(x0, z0), ...wallsBy(x1, z1), ...wallsBy(x0, z1), ...wallsBy(x1, z0)])]; for (const w of W) { const [ax, az] = w.a, [bx, bz] = w.b; if (Math.max(ax, bx) < Math.min(x0, x1) || Math.min(ax, bx) > Math.max(x0, x1) || Math.max(az, bz) < Math.min(z0, z1) || Math.min(az, bz) > Math.max(z0, z1)) continue; const D = (x1 - x0) * (bz - az) - (z1 - z0) * (bx - ax); if (Math.abs(D) < 1e-9) continue; const t = ((ax - x0) * (bz - az) - (az - z0) * (bx - ax)) / D, u = ((ax - x0) * (z1 - z0) - (az - z0) * (x1 - x0)) / D; if (t > 0 && t < 1 && u >= 0 && u <= 1) { const x = lerp(x0, x1, t), z = lerp(z0, z1, t); if (holds(w, street(x, z))) return [x, z]; } } return null;
  }
  function beside(x, z, h, w) {    // somewhere to stand beside a car: by the driver's door, else by the other one, else behind it or in front
    const s = Math.sin(h), c = Math.cos(h), y = street(x, z); for (const q of [[-(w + 0.75), 0.25], [w + 0.75, 0.25], [-(w + 0.75), -1.2], [w + 0.75, -1.2], [0, -3.3], [0, 3.3]]) { const px = x + c * q[0] + s * q[1], pz = z - s * q[0] + c * q[1]; if (free(px, pz, y)) return [px, pz]; }
    for (let r = 1.6; r < 6; r += 0.4) for (let a = 0; a < 16; a++) { const px = x + Math.sin(h - 1.571 + a * 0.3927) * r, pz = z + Math.cos(h - 1.571 + a * 0.3927) * r; if (free(px, pz, y)) return [px, pz]; }      // (hemmed in: wherever there is room round about)
    return [x - c * (w + 0.75), z + s * (w + 0.75)];
  }

  // ----------------------------------------------------------------------------- out of the car and on foot, and the other way round
  const dark = h => { const i = NIGHT.hooks.indexOf(h.hook); if (i >= 0) NIGHT.hooks.splice(i, 1); h.lights(0); h.lamp.z = h.lamp.w = 0; }, lit = h => { if (NIGHT.hooks.indexOf(h.hook) < 0) NIGHT.hooks.push(h.hook); };      // (a car nobody is in keeps its lamps off, whatever the time of day turns to)
  function lend() { ME.hero = hero; ME.hb = hero.hb; ME.tune = hero.tune; hero.hb = { w: WIDE, l: 0.3 }; hero.tune = Object.assign({}, ME.tune, { kg: 85 }); dark(hero); }      // to the traffic the player is from now on the size and weight of a person
  function unlend() { if (!ME.hero) return; ME.hero.hb = ME.hb; ME.hero.tune = ME.tune; lit(ME.hero); ME.hero = null; }
  function swapped(f) { if (!AFOOT || ME.hero !== hero) return f(); unlend(); f(); lend(); if (car) stand(car); }      // the car is changed for another, or the engine in it is, while the player is out of it (60_car.js): it has its own size back for that, and the new one is lent in its turn
  function relend() { const h = ME.hero; if (h) { h.hb = ME.hb; h.tune = ME.tune; } ME.hero = null; lend(); }      // the car in use is another one now
  function cast() { ME.p = PEDS.cast({ x: P.x, z: P.z, h: P.h, look: AVATAR.plain(), sc: 1.03, sp: 0 }); if (ME.p) { ME.p.act.pup = true; ME.p.act.mv = 0; ME.p.man.on = false; } }
  function start(x, z, h, u = 0) {      // the player is out, standing here
    led = null; if (!AFOOT) lend(); else if (ME.p) PEDS.uncast(ME.p); ME.p = null; riding = false;
    AFOOT = true; Object.assign(P, { x, z, h, v: 0, steer: 0, kl: 0, kw: 0, dr: 0, skid: 0, lock: false, pitch: 0, roll: 0, bump: 0 }); ME.v = ME.real = ME.turn = ME.climb = 0; ME.way = h; ME.down = ME.hold = ME.sits = false; ME.act = null; STREET.hold = false;
    feet = street(x, z) + u; onto = null; up = 0; if (sole(x, z, feet)) { onto = FL; feet = FY; up = onto ? Math.max(0, feet - street(x, z)) : 0; } cast();
    document.body.classList.add('afoot'); for (const k of ['up', 'down', 'left', 'right', 'hand', 'run']) keys[k] = false;
    camLabel(); view.a = h; view.b = LOOK0; view.still = 0; view.drag = null; world.add(fig.root); fig.go = undefined; mix = 0; leave.t = 1; fig.show(true); figure(0);
  }
  function stop() {                // and in a car again (or off the street altogether)
    if (!AFOOT) return; if (ME.p) PEDS.uncast(ME.p); ME.p = null; AFOOT = riding = false; unlend(); ME.act = null; ME.down = ME.hold = ME.sits = false; onto = room = null; up = 0; led = null; document.body.classList.remove('afoot', 'looking'); view.drag = null; keys.run = false; fig.show(false); spot.visible = false; prompts(''); how(''); camLabel();
  }
  TOWN_HOOKS.push((town, was) => { if (!AFOOT) return; if (ME.p) was.x.PEDS.uncast(ME.p); ME.p = null; world.add(fig.root); });      // (whoever has brought them to another town puts them down there: put, alight)
  function site(o) { SITES.push(o); o.free = () => { const i = SITES.indexOf(o); if (i >= 0) SITES.splice(i, 1); if (room === o) room = null; if (onto === o) onto = null; if (NOW === o) NOW = null; if (FL === o) FL = null; if (gate === o) gate = null; }; return o; }
  const inside = () => { room = null; if (AFOOT && !riding) for (const S of SITES) if (S.town === TOWN.id && (!room || room.wide) && level(S, feet) && !out4(S.box, P.x, P.z) && S.holds(P.x, P.z)) room = S; };
  function put(x, z, h, u = 0) { start(x, z, h, u); inside(); LINKS.track(x, z); camInit = false; }
  function board() { if (riding) return; if (CITY.on()) { riding = true; CITY.board(); return; } if (!AFOOT) return; riding = ME.hold = true; ME.v = ME.real = P.v = 0; if (ME.p) PEDS.uncast(ME.p); ME.p = null; fig.show(false); spot.visible = false; prompts(''); how(''); }
  function alight(o) { riding = false; if (CITY.on()) { const c = LRT.STOPS[TOWN.id].car; CITY.alight(c[0], c[1], c[2] * D2R, o); } else put(o.x, o.z, o.h, o.up || 0); }

  // ----------------------------------------------------------------------------- the car, where it was left
  const ROW3 = [-1.25, 0, 1.25];
  function park(x, z, h) {         // something solid where a car has been left: three round parts, as a parked car has, and a note for the traffic to stop for
    const f0 = Math.sin(h), f1 = Math.cos(h), ob = ROW3.map(o => ({ x: x + f0 * o, z: z + f1 * o, r: 1.0, left: null })), b = { x, z, car: true }; for (const o of ob) { o.left = b; ogAdd(o); } b.h = h; TRAF.blocks.push(b); return { town: TOWN.id, x, z, h, ob, b };
  }
  function unpark(c) { const X = TOWNS[c.town || TOWN.id].x; for (const o of c.ob) X.ogDrop(o); const i = X.TRAF.blocks.indexOf(c.b); if (i >= 0) X.TRAF.blocks.splice(i, 1); }
  function stand(c) {              // it stands there: in its own town, as high as the street is and tipped as it is
    const g = hero.root, w = TOWNS[c.town].world, q = LINKS.on(LINKS.of(c.town), c.x, c.z, 2); if (g.parent !== w) w.add(g); if (g.rotation.order !== 'YXZ') g.rotation.order = 'YXZ'; let y = 0, a = 0, b = 0; if (q) { const L = q.q.L, k = L.g(q.s), d = c.h - L.h(q.s); y = L.y(q.s); a = -Math.atan(k * Math.cos(d)); b = -Math.atan(k * Math.sin(d)); } g.position.set(c.x, y, c.z); g.rotation.set(a, c.h, b); g.visible = true;
  }
  function seat(x, z, h) {         // free driving: the player at the wheel, the car standing here
    Object.assign(P, { x, z, h, v: 0, steer: 0, kl: 0, kw: 0, pin: 0, pinT: 0, pinS: 0, pinB: false, pinK: 0, holdT: 0, dr: 0, skid: 0 }); if (hero.root.parent !== world) world.add(hero.root); LINKS.track(x, z); WAYS.stand(hero.root, x, z, h); hero.root.visible = true; hero.lights(TOD.night);
  }
  const rod = (px, pz, x, z, h, half) => { const s = Math.sin(h), c = Math.cos(h), t = clamp((px - x) * s + (pz - z) * c, -half, half); return Math.hypot(px - x - s * t, pz - z - c * t); };      // how far a point is from the middle line of a car
  const mine = () => !!car && car.town === TOWN.id && up < HIGH && !room && rod(P.x, P.z, car.x, car.z, car.h, 1.5) < 2.45, away = () => car ? car.town === TOWN.id ? Math.hypot(car.x - P.x, car.z - P.z) : Infinity : 0;      // whether it is in reach; how far off it is
  const barred = () => MISSION.on() ? 'Finish the job first' : HUNT.on() ? 'Not during a Manhunt. N ends it' : CHASE.on() ? 'Not during a Pursuit. P ends it' : Math.hypot(P.v, P.kl) > 2.2 ? 'Stop the car first' : '';      // why there is no getting out just now
  function out() {
    if (AFOOT || MODE !== 'drive' || CITY.on() || LRT.on()) return false; const no = barred(); if (no) { say(no); return false; }
    const x = P.x, z = P.z, h = P.h, at = beside(x, z, h, hero.hb.w); FX.glide(0.8); car = park(x, z, h); start(at[0], at[1], h); from(x, z, h); door(); told(); return true;
  }
  function getIn() {
    if (!AFOOT || CITY.on() || ME.down || ME.hold || !mine()) return false; const c = car; FX.glide(0.8); into(c); unpark(c); car = null; stop(); seat(c.x, c.z, c.h); camInit = false; door(); return true;
  }
  function end(how) {
    if (!AFOOT || CITY.on()) return false; const c = car; let at = c && c.town === TOWN.id && away() < 60 ? [c.x, c.z, c.h] : null; if (!at && how !== 'drop') { at = curb(P.x, P.z); TRAF.clear(at[0], at[1], 10); }
    if (c) unpark(c); car = null; stop(); if (hero.root.parent !== world) world.add(hero.root); hero.root.visible = true; if (how === 'drop') hero.lights(TOD.night); else seat(at[0], at[1], at[2]); camInit = false; return true;
  }
  function fetch() {               // the car is brought round, to the curb nearest to where the player is
    if (!AFOOT || CITY.on() || ME.down || ME.hold) return; FX.fade(() => {
      if (!AFOOT || CITY.on()) return; const at = curb(P.x, P.z); if (car) unpark(car); TRAF.clear(at[0], at[1], 9); car = park(at[0], at[1], at[2]); stand(car); hero.lights(0); toast('Your car is at the curb' + whereTo(), '#12798a', 3.2); chime([523, 659]);
    });
  }
  const dist = m => { const f = m * 3.281; return f < 500 ? Math.max(10, Math.round(f / 10) * 10) + ' ft' : Math.max(0.1, m / 1609.34).toFixed(1) + ' mi'; };
  // on the maps, in free driving: the car that was left. (The Eastside marks its cars itself: 86_city.js)
  function sign(g, x, y, r) { g.fillStyle = '#ff3d95'; g.strokeStyle = '#fff'; g.lineWidth = r * 0.2; g.beginPath(); g.arc(x, y, r, 0, 6.283); g.fill(); g.stroke(); g.fillStyle = '#fff'; const k = r / 12; g.beginPath(); g.moveTo(x - 7.5 * k, y + 3.2 * k); g.lineTo(x - 7.5 * k, y); g.lineTo(x - 5 * k, y - 0.6 * k); g.lineTo(x - 3.2 * k, y - 4 * k); g.lineTo(x + 2.4 * k, y - 4 * k); g.lineTo(x + 4.6 * k, y - 0.6 * k); g.lineTo(x + 7.5 * k, y + 0.2 * k); g.lineTo(x + 7.5 * k, y + 3.2 * k); g.closePath(); g.fill(); for (const d of [-4, 4]) { g.beginPath(); g.arc(x + d * k, y + 3.4 * k, 1.9 * k, 0, 6.283); g.fill(); g.strokeStyle = '#ff3d95'; g.lineWidth = 0.9 * k; g.stroke(); } }
  const marked = () => AFOOT && !!car && car.town === TOWN.id;
  function mini(g, W, cy, k) {     // held at the rim when it is off the little map
    if (!marked()) return; const c = Math.cos(P.h), s = Math.sin(P.h), dx = (MAPIMG.X(car.x) - MAPIMG.X(P.x)) * k, dy = (MAPIMG.Y(car.z) - MAPIMG.Y(P.z)) * k; let x = W / 2 + dx * c + dy * s, y = cy - dx * s + dy * c; const ox = x - W / 2, oy = y - W / 2, d = Math.hypot(ox, oy), lim = W / 2 - 24; if (d > lim) { x = W / 2 + ox / d * lim; y = W / 2 + oy / d * lim; } sign(g, x, y, 15);
  }
  function map(g, X, Y) { if (marked()) sign(g, X(car.x), Y(car.z), 10); }
  function whereTo() { const a = wrap(Math.atan2(car.x - P.x, car.z - P.z) - view.a), b = Math.abs(a); return ', ' + dist(away()) + (b < 0.6 ? ' ahead of you' : b > 2.5 ? ' behind you' : a > 0 ? ' to your right' : ' to your left'); }
  // a place for the car at the edge of a street, as near as can be to a point: along the lanes round about, as far over to the right as the street goes, where nothing stands and others get by -> [x, z, heading]
  function curb(x, z) {
    const was = hero.hb, m = LINKS.here.length ? LINKS.on(LINKS.here, x, z, 2) : null; if (m) { const L = m.q.L, d = m.d < 0 ? -1 : 1, on = m.s + d * 7, s = clamp(LINKS.out(m.q, on) > LINKS.mid(m.q) - 9 ? m.s - d * 7 : on, 4, L.S - 4), p = L.at(s, d * ((d > 0 ? L.wr(s) : L.wl(s)) - 1.15)); return [p.x + m.q.ox, p.z + m.q.oz, p.h + (d < 0 ? Math.PI : 0)]; }      // (out on a road between towns: at the edge of the lanes on this side of it, a little way along, but never past the middle, where nobody goes on foot: 88_roads.js)
    let best = null, bd = 1e9; try {
      hero.hb = ME.hero === hero ? ME.hb : was; const w = hero.hb.w + 0.22, l = hero.hb.l;
      for (const R of [130, 700]) { for (const L of TRAF.lanes) {
        const b = L.bb; if (L.link || x < b[0] - R || x > b[2] + R || z < b[1] - R || z > b[3] + R) continue;
        for (let s = L.s0 + 6; s < L.s1 - 9; s += 3) {
          const p = pointAt(L.pts, L.cum, s), h = p[2] * D2R, f0 = Math.sin(h), f1 = Math.cos(h); if (Math.hypot(p[0] - x, p[1] - z) > bd + 4) continue; let o = 0; while (o < 4 && [-l, 0, l].every(q => onRoad(p[0] + f0 * q + f1 * (o + 0.2 + w), p[1] + f1 * q - f0 * (o + 0.2 + w)))) o += 0.2;
          const px = p[0] + f1 * o, pz = p[1] - f0 * o, d = Math.hypot(px - x, pz - z), far = d + (L.e.hw === 'primary' ? 6 : 0) + ([-l, 0, l].every(q => onRoad(px + f0 * q - f1 * 3.3, pz + f1 * q + f0 * 3.3)) ? 0 : 45); if (far < bd && d > 2.6 && !carBlocked(px, pz, h)) { bd = far; best = [px, pz, h]; }
        } } if (best) return best; }
    } finally { hero.hb = was; }
    const c = NAV.curb({ name: '', x, z, h: 0, tgt: null, quiet: true }); return c ? [c.x, c.z, c.hd * D2R] : [x, z, P.h];
  }

  // ----------------------------------------------------------------------------- walking
  function walk(dt) { T += dt; if (riding) return; if (!ME.p) cast(); onFoot(dt); LINKS.track(P.x, P.z); inside(); figure(dt); }      // one step of the player on foot (60_car.js, updatePlayer), and whether they are on a road out of town
  function onFoot(dt) {            // W A S D go where the camera looks, Shift runs
    const p = ME.p, h0 = P.h;
    if (p && p.kn && p.kn < 5) { P.x = p.x; P.z = p.z; P.v = P.kl = P.kw = 0; ME.v = ME.real = 0; feet = street(P.x, P.z); onto = null; up = 0; if (!ME.down) { ME.down = true; ME.act = null; if (CITY.on()) CITY.felled(); } return; }   // knocked down: they go where the fall takes them, until they are up again
    if (ME.down) { ME.down = false; if (p) P.h = ME.way = p.h; }
    if (P.kl || P.kw || Math.abs(P.v - ME.v) > 2.5) {      // a car has driven into what it takes for the player's car: that is the player, and down they go
      const s = Math.sin(P.h), c = Math.cos(P.h), vx = s * P.v + c * P.kl, vz = c * P.v - s * P.kl; P.kl = P.kw = 0; P.v = ME.v;
      if (p && up < HIGH && Math.hypot(vx, vz) > 1.5 && PEDS.knock(p, vx, vz, P.x - vx * 0.15, P.z - vz * 0.15, Math.atan2(vx, vz))) return;
    }
    if (led) { leading(dt); return; }
    const ix = (keys.right ? 1 : 0) - (keys.left ? 1 : 0), iz = (keys.up ? 1 : 0) - (keys.down ? 1 : 0), go = !ME.act && !ME.hold && (ix || iz) ? keys.run ? RUN : WALK : 0, eyes = VIEW[view.k].eyes;
    if (go) { const want = view.a + (ix ? Math.atan2(ix, iz) : iz < 0 ? Math.PI : 0), d = wrap(want - ME.way); ME.way = d ? wrap(ME.way + d * (1 - Math.exp(-dt * (eyes ? 18 : ME.v > 4 ? 9 : 12)))) : want; ME.v += clamp(go * clamp(0.3 + 0.8 * Math.cos(d), 0, 1) - ME.v, -SOFT[1] * dt, SOFT[0] * dt); }
    else ME.v += clamp(-ME.v, -SOFT[1] * dt, 0);
    if (eyes) P.h = ME.act ? P.h : wrap(view.a); else if (go) P.h = ME.way;
    const st = ME.v * dt; let got = 0; const y0 = feet; if (st > 0) { const n = Math.max(1, Math.ceil(st / 0.25)); for (let i = 0; i < n; i++) got += pace(st / n); if (!got) ME.v = 0; } ME.real += (got / dt - ME.real) * Math.min(1, dt * 14); if (!st && ME.real < 0.05) ME.real = 0;
    ME.turn += (wrap(P.h - h0) / dt - ME.turn) * Math.min(1, dt * 10); ME.climb += ((got > 0.01 ? clamp((feet - y0) / got, -0.8, 0.8) : 0) - ME.climb) * Math.min(1, dt * 7);
    P.v = ME.v; if (p) { p.x = P.x; p.z = P.z; p.h = P.h; p.sp = ME.v; p.act.mv = ME.v; }
  }
  let led = null; function lead(pts, o = {}) { led = pts && pts.length ? { L: pts.map(q => q.slice()), i: 0, h: o.h, v: o.v || 1.35, then: o.then } : null; ME.act = pts ? ME.act : null; if (!led) ME.v = ME.real = 0; else ME.way = P.h; }
  function leading(dt) {           // one step of a walk they do not steer themselves
    const l = led, n = l.L.length, x0 = P.x, z0 = P.z, h0 = P.h; let d = 0, q = null; while (l.i < n) { q = l.L[l.i]; d = Math.hypot(q[0] - P.x, q[1] - P.z); if (d > (l.i < n - 1 ? 0.2 : 0.015)) break; l.i++; }
    if (l.i < n) { const a = wrap(Math.atan2(q[0] - P.x, q[1] - P.z) - ME.way), want = Math.min(l.v * clamp(0.2 + 0.9 * Math.cos(a), 0.06, 1), l.i < n - 1 ? 9 : 0.12 + d * 3.2); if (d > 0.1) ME.way = wrap(ME.way + a * (1 - Math.exp(-dt * 10))); P.h = ME.way; ME.v += clamp(want - ME.v, -SOFT[1] * dt, SOFT[0] * dt); const st = Math.min(d, ME.v * dt); P.x += (q[0] - P.x) / d * st; P.z += (q[1] - P.z) / d * st; }
    else { const a = l.h === undefined ? 0 : wrap(l.h - P.h); ME.v = Math.max(0, ME.v - SOFT[1] * dt); if (Math.abs(a) > 0.02) P.h = ME.way = wrap(P.h + clamp(a * Math.min(1, dt * 9), -4.2 * dt, 4.2 * dt)); else { led = null; ME.v = 0; } }
    if (sole(P.x, P.z, feet)) { onto = FL; feet = FY; up = onto ? Math.max(0, feet - street(P.x, P.z)) : 0; } ME.real += (Math.hypot(P.x - x0, P.z - z0) / dt - ME.real) * Math.min(1, dt * 14); ME.turn += (wrap(P.h - h0) / dt - ME.turn) * Math.min(1, dt * 10); ME.climb = 0; P.v = ME.v; const p = ME.p; if (p) { p.x = P.x; p.z = P.z; p.h = P.h; p.sp = ME.v; p.act.mv = ME.v; }
    if (!led) { ME.real = 0; if (l.then) l.then(); }
  }
  function pace(st) {              // one stride, or as much of it as there is a way for: straight on; along the wall that is in the way; round a post -> how far that was
    const s = Math.sin(ME.way), c = Math.cos(ME.way), x0 = P.x, z0 = P.z, go = (x, z) => { if (WAYS.tooFar(x, z)) return 0; P.x = x; P.z = z; onto = NOW; feet = NEXT; up = onto ? Math.max(0, feet - street(x, z)) : 0; return Math.hypot(x - x0, z - z0); };      // (it is a drive, not a walk: 88_roads.js)
    if (free(x0 + s * st, z0 + c * st)) return go(x0 + s * st, z0 + c * st);
    if (squeeze(x0 + s * st, z0 + c * st, feet) && (OUT[0] - x0) * s + (OUT[1] - z0) * c > st * 0.1 && Math.hypot(OUT[0] - x0, OUT[1] - z0) < st * 1.6) return go(OUT[0], OUT[1]);
    for (const q of [1, -1]) {      // the end of a thin wall, or a corner taken too close: half a step aside and there is a way on
      const m = q * ME.side, ax = x0 + c * m * 0.42, az = z0 - s * m * 0.42; if (!BUMP && free(ax, az) && free(ax + s * 0.55, az + c * 0.55) && squeeze(x0 + c * m * st * 0.8 + s * st * 0.1, z0 - s * m * st * 0.8 + c * st * 0.1, feet) && Math.hypot(OUT[0] - x0, OUT[1] - z0) > st * 0.3) { ME.side = m; return go(OUT[0], OUT[1]); }
    }
    if (BUMP) for (const q of [1, -1]) { const a = ME.way + q * ME.side; if (squeeze(x0 + Math.sin(a) * st * 0.8, z0 + Math.cos(a) * st * 0.8, feet) && Math.hypot(OUT[0] - x0, OUT[1] - z0) > st * 0.3) { if (q < 0) ME.side = -ME.side; return go(OUT[0], OUT[1]); } }
    if (!free(x0, z0) && sole(x0 + s * st, z0 + c * st, feet)) { NEXT = FY; NOW = FL; return go(x0 + s * st, z0 + c * st); } return 0;      // (put down somewhere there is no room: any step that is on the ground gets them out of it)
  }

  function carry(dx, dz) { if (AFOOT && !ME.hold && !riding && free(P.x + dx, P.z + dz)) { P.x += dx; P.z += dz; onto = NOW; feet = NEXT; up = onto ? Math.max(0, feet - street(P.x, P.z)) : 0; } }      // moved along by what they stand on (88_platform.js: the moving stairs)

  // ----------------------------------------------------------------------------- the figure
  const KEEP = new Float32Array(fig.v.length), leave = { x: 0, z: 0, h: 0, t: 1 }, SEAT = new Float32Array(fig.v.length), enter = { on: false, car: null, x: 0, y: 0, z: 0, h: 0, t: 0 }, spot = new THREE.Mesh(carFlat, manSpot); spot.renderOrder = 2; spot.visible = false; world.add(spot); let mix = 0, tall = 0, treads = 0;      // KEEP, mix: the pose they are getting up from; leave: the seat they have just got out of; enter: on their way into it (they are in the car already as far as the game goes); SEAT: how they sit in it; tall: how high the figure stands just now (a curb is stepped up, not jumped); spot: the dark under their feet
  // Out of the seat and into it: the figure gets up on its way through the door, or sits down. By how much its knees are bent it stands lower
  const seatAt = (o, x, z, h, side) => { const s = Math.sin(h), c = Math.cos(h); o.x = x + c * 0.42 * side - s * 0.15; o.z = z - s * 0.42 * side - c * 0.15; o.h = h + 0.35 * side; }, bentBy = () => { const v = fig.v, f = i => 0.815 - 0.425 * Math.cos(v[i]) - 0.390 * Math.cos(v[i] - v[i + 1]); return Math.min(f(0), f(4)); };
  function sitting(k) { const d = bentBy(); for (let i = 0; i < SEAT.length; i++) if (i !== 16) fig.v[i] += (SEAT[i] - fig.v[i]) * k; return Math.max(0, bentBy() - d) * (fig.tall || 1); }
  const sideOf = (x, z, h) => (P.x - x) * Math.cos(h) - (P.z - z) * Math.sin(h) > 0 ? 1 : -1;
  function from(x, z, h) { fig.sit('wheel', T, {}); SEAT.set(fig.v); seatAt(leave, x, z, h, sideOf(x, z, h)); leave.t = 0; figure(0); }
  function into(c) { fig.sit('wheel', T, {}); SEAT.set(fig.v); seatAt(enter, c.x, c.z, c.h, sideOf(c.x, c.z, c.h)); Object.assign(enter, { on: true, car: hero, x0: P.x, z0: P.z, h0: P.h, y: tall, t: 0 }); }      // (called before the player is in the car: P is still where they stand)
  function entering(dt) {
    if (!enter.on) return; enter.t += dt / 0.42; if (enter.t >= 1 || AFOOT || hero !== enter.car || MODE !== 'drive' || Math.abs(P.v) > 1.2 || camMode === 1) { enter.on = false; if (!AFOOT) { fig.show(false); spot.visible = false; } return; }
    const k = ease(enter.t), x = lerp(enter.x0, enter.x, k), z = lerp(enter.z0, enter.z, k); fig.show(true); fig.move(dt, T += dt, { on: k < 0.8, v: 1.2 * (1 - k), seed: 7 }); const d = sitting(k * k); fig.at(x, enter.y - d, z, enter.h0 + wrap(enter.h - enter.h0) * k);
  }
  // Knocked down. In the air they are thrown about like anybody else (70_traffic.js: fallen). On the ground they lie as somebody with bones does, face down, on their back or on their side, always with some part of them on the ground and none in it, and they get up by way of a crouch.
  // A pose: [right hip, knee, ankle, arm forward], [the same on the left], [right arm out, elbow, left arm out, elbow], [lean, twist, head turned, head down]
  const FACE = [0.04, 0.22, -0.6, 0.0, 0.10, 0.62, -0.6, 0.0, 1.0, 0.10, 0.65, 0.12, 0.0, 0.0, 0.75, -0.08], BACK = [0.05, 0.14, -0.35, -0.08, 0.42, 0.95, 0.10, -0.06, 0.95, 0.12, 0.50, 0.14, 0.02, 0.0, 0.55, 0.05], CROUCH = [1.62, 2.20, 0.58, 0.95, 1.86, 2.38, 0.52, 0.85, 0.16, 0.22, 0.20, 0.30, 0.80, 0.0, 0.0, -0.30];
  const UP = [1.15, -0.42, 0.40, 0.72, 1.20, 0.05], LOW = [1.45, 0.06, 0.75, 0.18, 0.42, -0.35], sideways = m => { const L = [], A = m > 0 ? UP : LOW, B = m > 0 ? LOW : UP; L.push(A[3], A[4], A[5], A[0], B[3], B[4], B[5], B[0], A[1], A[2], B[1], B[2], 0.10, 0.0, 0.0, 0.10); return L; }, RIGHTUP = sideways(1), LEFTUP = sideways(-1);      // on their side: the arm and the leg that are on top come forward and down onto the ground, the others lie stretched out before them
  const pt = [0, 0, 0], swing = (y, z, a) => { const c = Math.cos(a), s = Math.sin(a); pt[1] = y * c + z * s; pt[2] = z * c - y * s; };
  function lowest(v, th, ax) {     // the lowest part of a figure that holds itself like that and is turned over by th about its middle (forward, or ax: sideways): how high that is, seen from the middle
    const c = Math.cos(th), s = Math.sin(th); let lo = 9; const see = (x, y, z, r) => { y -= 0.95; lo = Math.min(lo, (ax ? x * s + y * c : y * c - z * s) - r); }, cl = Math.cos(v[12]), sl = Math.sin(v[12]);
    for (const m of [1, -1]) {
      const i = m > 0 ? 0 : 4, h = v[i], k = h - v[i + 1], a = k + v[i + 2], x = m * 0.09, ky = 0.90 - 0.425 * Math.cos(h), kz = 0.425 * Math.sin(h), ay = ky - 0.39 * Math.cos(k), az = kz + 0.39 * Math.sin(k); see(x, 0.93, 0, 0.115); see(x, ky, kz, 0.06);
      for (const q of [-0.05, 0.16]) { swing(-0.085, q, a); see(x, ay + pt[1], az + pt[2], 0); }      // heel and toes
      const r = v[m > 0 ? 8 : 10], e = v[m > 0 ? 9 : 11], w = v[i + 3], sy = 0.445, X = m * (v[16] || 0.176); for (const [l, f, q] of [[0, 0, 0.075], [0.274, 0, 0.05], [0.274, 0.40, 0.03]]) { const y = -l - f * Math.cos(e), z = f * Math.sin(e); swing(y * Math.cos(r), z, w); const x1 = X - m * y * Math.sin(r), y1 = pt[1] + sy, z1 = pt[2]; see(x1, 0.95 + y1 * cl - z1 * sl, z1 * cl + y1 * sl, q); }      // shoulder, elbow, hand
    } see(0, 0.95 + 0.67 * cl, 0.67 * sl + 0.01, 0.105); see(0, 0.95 + 0.25 * cl, 0.25 * sl, 0.12); return lo;
  }
  function fallen(p, dt) {
    fig.like(p.man); const K = p.k, v = fig.v, s = fig.tall || 1; if (p.kn === 1) { lying = 0; return; } const L = K.ax ? Math.sin(K.th0 && p.kn === 4 ? K.th0 : K.th) > 0 ? RIGHTUP : LEFTUP : Math.sin(K.th0 && p.kn === 4 ? K.th0 : K.th) > 0 ? FACE : BACK;
    lying = Math.min(1, lying + dt / 0.22); let th = K.th; const u = p.kn === 4 ? clamp(K.t, 0, 1) : 0, a = ease(clamp(u / 0.55, 0, 1)), b = ease(clamp((u - 0.45) / 0.55, 0, 1)); if (u) th = K.th0 * (1 - ease(clamp(u / 0.62, 0, 1)));
    for (let i = 0; i < 16; i++) { const q = L[i] + (CROUCH[i] - L[i]) * a; v[i] += (q * (1 - b) + (i === 9 || i === 11 ? 0.2 : 0) * b - v[i]) * (u ? 1 : lying); } v[18] = v[19] = 0.35 * (1 - a) + 0.1;
    const g = street(P.x, P.z), y = g - lowest(v, th, K.ax) * s; fig.root.matrix.copy(mtx(P.x, lying < 1 && !u ? lerp(Math.max(K.y, y), y, lying) : y, P.z, K.psi, s, s, s, K.ax ? 0 : th, K.ax ? th : 0)).multiply(MIDDLE); fig.root.matrixWorldNeedsUpdate = true; fig.pose();
  }
  let hands = null, push = 0, lying = 0; const MIDDLE = new THREE.Matrix4().makeTranslation(0, -0.95, 0);      // lying: how far they have come to rest
  function figure(dt) {
    const p = ME.p, on = fig.root.visible; dress(); if (MODE !== 'drive') ghost(false); if (fig.root.parent !== world) world.add(fig.root); if (spot.parent !== world) world.add(spot);
    if (p && p.kn && p.kn < 5) { fallen(p, dt); KEEP.set(fig.v); mix = 1; tall = street(P.x, P.z); spot.position.set(P.x, tall + 0.014, P.z); spot.scale.set(1.5, 1, 1.5); spot.visible = on; return; }
    if (ME.sits) { spot.visible = false; tall = feet; return; } const v = ME.real; fig.move(Math.max(dt, 1e-4), T, { on: v > 0.25, v, run: v > (keys.run ? 2.3 : 2.9), turn: ME.turn, climb: ME.climb, seed: 7 });
    if (mix > 0) { mix = Math.max(0, mix - dt / 0.35); const k = ease(mix); for (let i = 0; i < KEEP.length; i++) if (i !== 16) fig.v[i] += (KEEP[i] - fig.v[i]) * k; }
    if (hands) hands(fig, dt);
    if (push > 0.01) { const V = fig.v, k = push * push * (3 - 2 * push); V[3] += (0.98 - V[3]) * k; V[8] += (0.10 - V[8]) * k; V[9] += (0.62 - V[9]) * k; }      // (a hand to the door: 87_inside.js)
    tall = Math.abs(feet - tall) > 1 || !dt ? feet : tall + (feet - tall) * (1 - Math.exp(-dt * 16)); let x = P.x, z = P.z, h = P.h, low = 0;
    if (leave.t < 1) { leave.t = Math.min(1, leave.t + dt / 0.55); const k = 1 - ease(leave.t); x += (leave.x - x) * k; z += (leave.z - z) * k; h += wrap(leave.h - h) * k; low = sitting(Math.sqrt(k) * k); }
    fig.at(x, tall - low, z, h); spot.position.set(x, tall + 0.014, z); spot.scale.set(0.62, 1, 0.62); spot.visible = on && view.d > 0.5;
    const n = fig.tread !== undefined ? fig.tread : Math.floor(((fig.ph || 0) - 1.3) / Math.PI); if (n !== treads) { treads = n; if (v > 0.6 && dt) tread(onto ? onto.ground || 'stone' : onRoad(P.x, P.z) ? 'road' : onGrass(P.x, P.z) ? 'grass' : 'stone', v); }
  }

  // ----------------------------------------------------------------------------- the camera: behind them, nearer, or through their eyes. It looks along a (a heading) and up by b
  const LOOK0 = -0.14, VIEW = [{ name: 'far', d: 4.7, side: 0, fov: 52 }, { name: 'close', d: 2.6, side: 0.38, fov: 56 }, { name: 'eyes', d: 0, side: 0, fov: 68, eyes: true }], CLOSE = [{ d: 2.5, side: 0.42, fov: 62 }, { d: 1.6, side: 0.36, fov: 64 }, { d: 0, side: 0, fov: 74 }];      // (CLOSE: the same in a room, where there is no space for more: nearer, over the shoulder, with a wider lens)
  const view = { k: 0, in: 0, zoom: 1, a: 0, b: LOOK0, d: 4.7, side: 0, push: 0, tilt: 0, still: 0, drag: null, x: 0, y: 0, z: 0 };      // k: which of them; in: how far it has gone over to what suits a room; zoom: nearer or farther than it is by itself (the wheel of the mouse); d: how far off it is just now; still: how long it keeps where the player has turned it; push: how far it has moved over, away from a wall beside it; tilt: how much farther down (or up) it looks on stairs; x, y, z: the point it turns about
  let own = null; const inWall = (x, y, z) => { const b = buildingAt(x, z); return !!b && b.h > y - 0.3 && (b !== own || !onGround(x, z)); };      // (own: the building they are under, in a passage or a drive-through)
  let gate = null;                 // the room the player is in, or one whose door they are close to: through an open door the camera comes after them, in and out
  // whether the camera could be at a point: in that room, or in the hall it stands in, or from the hall in one of the rooms along it (1), in none of them (0), or out in the street (2)
  const passes = (x, y, z) => { const q = gate.passes(x, y, z); if (q === 1 || !SITES.some(S => S.wide)) return q; let r = q; for (const S of SITES) if (S !== gate && S.town === TOWN.id && !out4(S.box, x, z)) { const o = S.passes(x, y, z); if (o === 1) return 1; if (S.wide) r = o; } return r; };
  const cars = []; function boom(x, y, z, s, c, sb, cb, want) {      // how far back from x, y, z the camera can go before it is in a wall, in a car, in the ground or behind something of a station
    let far = want; own = buildingAt(P.x, P.z);
    for (let d = 0.2; d <= want + 0.2; d += gate ? 0.1 : 0.2) { const px = x - s * cb * d, pz = z - c * cb * d, py = y - sb * d; if (gate) { const q = passes(px, py, pz); if (q === 1) continue; if (!q && room) { far = d - 0.2; break; } } if (py < street(px, pz) + 0.2 || py > lidAt(px, pz) - 0.25 || inWall(px, py, pz)) { far = d - 0.32; break; } }
    if (PLATFORM.clear && !room) far = Math.min(far, Math.max(0, want * PLATFORM.clear(x, y, z, x - s * cb * want, y - sb * want, z - c * cb * want) - 0.12));
    cars.length = 0; if (up < HIGH && !room) { const gx = Math.floor(x / 6), gz = Math.floor(z / 6), put = (q, h) => { if (!cars.some(o => o[0] === q)) cars.push([q, q.x, q.z, Math.sin(h), Math.cos(h)]); }; for (let i = gx - 1; i <= gx + 1; i++) for (let k = gz - 1; k <= gz + 1; k++) { const l = OGRID.get(i + ',' + k); if (l) for (const o of l) if (o.pk) put(o.pk, o.pk.h * D2R); else if (o.left) put(o.left, o.left.h); } for (const o of DYN) if (o.car && Math.abs(o.x - x) < 8 && Math.abs(o.z - z) < 8) put(o.car, o.car.h); }
    const hit = (px, pz) => cars.some(([, qx, qz, a, b]) => Math.abs((px - qx) * a + (pz - qz) * b) < 2.5 && Math.abs((px - qx) * b - (pz - qz) * a) < 1.12);
    while (cars.length && far > 0.3) { const px = x - s * cb * far, pz = z - c * cb * far; if (y - sb * far - LINKS.y(px, pz) > 1.9 || !hit(px, pz)) break; far -= 0.15; }      // (over a car it may stand, but not in one)
    return Math.max(room ? 0.12 : 0.3, far);
  }
  function cam(dt) {
    if (ME.hold) return; gate = room || (up < HIGH && SITES.find(S => S.town === TOWN.id && S.mid && Math.hypot(S.mid[0] - P.x, S.mid[1] - P.z) < 6)) || null; const inn = room ? room.wide ? 0.4 : 1 : 0; const deep = gate && gate.mid ? gate.deep(-camPos.x, camPos.z) : 9, shy = room ? deep < 0.9 : deep > -0.5 && deep < 6; if (turnK) { view.a = wrap(view.a + turnK * 1.9 * dt); view.still = 0.5; } const V0 = VIEW[view.k], C1 = CLOSE[view.k], jump = !camInit, k = r => jump ? 1 : 1 - Math.exp(-dt * r), size = fig.tall || 1; view.in = Math.abs(inn - view.in) < 0.01 ? inn : view.in + (inn - view.in) * k(2.6); const V = view.in ? { eyes: V0.eyes, d: lerp(V0.d, C1.d, view.in), side: lerp(V0.side, C1.side, view.in), fov: lerp(V0.fov, C1.fov, view.in) } : V0;
    if (view.still > 0) view.still -= dt; else if (!V.eyes && !view.drag && ME.real > 0.4) view.a = wrap(view.a + Math.sin(wrap(ME.way - view.a)) * 1.35 * Math.min(1, ME.real / 2.6) * dt);      // it swings round behind whoever walks on, and leaves alone somebody who comes towards it
    if (jump || Math.hypot(P.x - view.x, P.z - view.z) > 6) { view.x = P.x; view.z = P.z; view.y = tall; } view.x += (P.x - view.x) * k(V.eyes ? 40 : 14); view.z += (P.z - view.z) * k(V.eyes ? 40 : 14); view.y += (tall - view.y) * k(10); view.side += ((shy ? 0 : V.side) - view.side) * k(shy ? 10 : 6);      // (in a doorway it keeps to the middle)
   
    { const g = V.eyes || view.drag || view.still > 0 ? 0 : clamp(ME.climb, -0.7, 0.7) * Math.cos(ME.way - view.a); view.tilt += (g * (g < 0 ? 0.45 : 0.22) - view.tilt) * k(2.2); }      // down a flight of stairs it looks down them, from higher up; and up them on the way up
    const s = Math.sin(view.a), c = Math.cos(view.a), sb = Math.sin(view.b + view.tilt), cb = Math.cos(view.b + view.tilt), y = view.y + (V.eyes ? 1.615 : 1.56) * size; let x = view.x, z = view.z; if (view.side > 0.02) { let q = view.side; while (q > 0.05 && (room ? !passes(x + c * (q + 0.2), y, z - s * (q + 0.2)) : !onGround(x + c * (q + 0.25), z - s * (q + 0.25)) && up < HIGH)) q -= 0.08; x += c * q; z -= s * q; }      // (over the right shoulder, where there is no wall)
    let bob = 0; if (V.eyes && view.d < 0.45) { view.d = 0; x = view.x + s * 0.07; z = view.z + c * 0.07; const n = 0.006 * Math.min(ME.real, 5), ph = fig.ph || 0; bob = -n * Math.cos(2 * ph); x += c * n * 0.7 * Math.sin(ph); z -= s * n * 0.7 * Math.sin(ph); } else { const far = V.eyes ? 0.3 : boom(x, y, z, s, c, sb, cb, V.d * view.zoom); view.d = jump || room && far < view.d && !V.eyes ? far : far < view.d ? view.d + (far - view.d) * k(V.eyes ? 9 : 26) : view.d + (far - view.d) * k(4.5); }
    { let q = 0; if (!V.eyes && (up < HIGH || room && SITES.some(S => S.wide))) { const cx = x - s * cb * view.d, cy = y - sb * view.d, cz = z - c * cb * view.d, at = m => room ? !passes(cx + c * m, cy, cz - s * m) : inWall(cx + c * m, cy, cz - s * m), w = room ? 0.28 : 0.55, thru = gate && !room && passes(cx, cy, cz) === 1, R = !thru && at(w), L = !thru && at(-w); if (R && !L) while (q > -0.75 && at(w + q)) q -= 0.1; else if (L && !R) while (q < 0.75 && at(q - w)) q += 0.1; } view.push += (q - view.push) * k(8); x += c * view.push; z -= s * view.push; }      // (half a meter clear of the wall beside it, with all that stands out from one)
    const over = V.eyes ? 0 : 0.55 * clamp((1.5 - view.d) / 1.1, 0, 1), b1 = view.b + view.tilt - 0.55 * over, s1 = Math.sin(b1), c1 = Math.cos(b1);      // (with a wall close behind them it rises a little, and looks down past their head)
    camera.up.set(0, 1, 0); camera.position.set(-(x - s * cb * view.d), y + bob + over - sb * view.d, z - c * cb * view.d); camera.lookAt(camera.position.x - s * c1, camera.position.y + s1, camera.position.z + c * c1); camPos.copy(camera.position); camH = view.a; ghost(V.eyes && view.d < 0.55);
    if (Math.abs(camera.fov - V.fov) > 0.05) { camera.fov += (V.fov - camera.fov) * k(5); camera.updateProjectionMatrix(); } camera.near = 0.1; if (camera.near !== camera._n) { camera._n = camera.near; camera.updateProjectionMatrix(); } GU.uSee.value.set(-P.x, tall + 1.1, P.z, 1); camInit = true;
  }
  let turnK = 0;                   // through their eyes there is nothing for the camera to swing round behind: there the left and right arrows turn the head, for whoever plays without a mouse
  addEventListener('keyup', e => { if (e.code === 'ArrowLeft' || e.code === 'ArrowRight') turnK = 0; }); addEventListener('blur', () => { turnK = 0; });
  let ghosted = false; function ghost(yes) { if (yes === ghosted) return; ghosted = yes; for (const k in fig.mesh) fig.mesh[k].material = yes ? SHADE_ONLY : fig.mats[k]; }      // seen from inside, there is only their shadow
  const whole = f => { const g = ghosted; if (g) ghost(false); f(); if (g) ghost(true); };      // for a picture that is not taken through their own eyes (a mirror) they are all there
  const name = () => VIEW[view.k].name;
  function nextView() { view.zoom = 1; view.k = (view.k + 1) % VIEW.length; if (VIEW[view.k].eyes) view.b = Math.max(view.b, -0.1); else if (view.k === 0) { view.b = LOOK0; view.d = Math.max(view.d, 0.6); } }
  const onStreet = e => AFOOT && !ME.hold && MODE === 'drive' && !(e.target.closest && e.target.closest('button,a,input,#mini,#half,#map,#pick,#help,.cut,#gPhone'));
  addEventListener('pointerdown', e => { if (!onStreet(e)) return; view.drag = { x: e.clientX, y: e.clientY }; document.body.classList.add('looking'); });
  addEventListener('pointermove', e => { const g = view.drag; if (!g) return; const k = camera.fov * D2R / innerHeight * 1.7, V = VIEW[view.k]; view.a = wrap(view.a + (e.clientX - g.x) * k); view.b = clamp(view.b - (e.clientY - g.y) * k, V.eyes ? -1.2 : -1.0, V.eyes ? 1.1 : 0.42); g.x = e.clientX; g.y = e.clientY; view.still = 2.4; });
  addEventListener('wheel', e => { if (!onStreet(e)) return; view.zoom = clamp(view.zoom * Math.exp(clamp(e.deltaY, -120, 120) * 0.0016), 0.5, 1.7); }, { passive: true });
  for (const n of ['pointerup', 'pointercancel', 'blur']) addEventListener(n, () => { view.drag = null; document.body.classList.remove('looking'); });

  // ----------------------------------------------------------------------------- what is heard
  const noise = (type, f, q, g0, dur, at = 0) => { const c = AUD.ctx, t = c.currentTime + at, s = c.createBufferSource(), b = c.createBiquadFilter(), g = c.createGain(); s.buffer = AUD.nb; b.type = type; b.frequency.value = f; b.Q.value = q; g.gain.setValueAtTime(0.0001, t); g.gain.exponentialRampToValueAtTime(g0, t + 0.006); g.gain.exponentialRampToValueAtTime(0.0008, t + dur); s.connect(b); b.connect(g); g.connect(AUD.master); s.start(t, Math.random() * 1.6); s.stop(t + dur + 0.02); };
  const TREAD = { road: [[760, 0.7, 0.42, 0.075], [165, 0.8, 1.1, 0.10]], stone: [[1350, 0.9, 0.42, 0.065], [205, 0.8, 1.1, 0.09]], tile: [[1900, 1.4, 0.40, 0.05], [260, 0.9, 0.9, 0.07]], wood: [[620, 1.6, 0.42, 0.06], [128, 1.0, 1.5, 0.12]], grass: [[2300, 0.5, 0.17, 0.15], [270, 0.7, 0.42, 0.12]], metal: [[1500, 7, 1.0, 0.16], [340, 4, 1.3, 0.18]] };      // what a sole makes on each kind of ground: [pitch, how narrow, how loud, how long]
  function tread(kind, v) { if (!AUD.on) return; try { const k = clamp(0.45 + v * 0.11, 0.5, 1.15), w = 0.9 + Math.random() * 0.2; for (const [f, q, g, d] of TREAD[kind] || TREAD.stone) noise('bandpass', f * w, q, g * k, d); } catch (e) { } }
  // a driver who has waited long enough for whoever stands in the road: a short one, and then longer ones. Only one of them at a time
  let hornT = 0; function honk(c) {
    if (T < hornT || T < (c.hkT || 0)) return; c.hkN = T - (c.hkT || 0) > 20 ? 1 : (c.hkN || 0) + 1; c.hkT = T + 3.2 + 2.6 * hashStr('h' + c.id + c.hkN); hornT = T + 1.1; if (!AUD.on) return;
    try { const a = AUD.ctx, t = a.currentTime, d = Math.hypot(c.x - P.x, c.z - P.z), k = 0.16 / (1 + d * d / 200), f = 330 + 120 * hashStr('horn' + c.id), len = c.hkN < 2 ? 0.22 : 0.45 + 0.35 * hashStr('l' + c.id + c.hkN), lp = a.createBiquadFilter(), g = a.createGain(); lp.type = 'lowpass'; lp.frequency.value = 2400 - Math.min(1700, d * 40); lp.connect(g); g.connect(AUD.master); g.gain.setValueAtTime(0.0001, t);
      for (const [q, w] of c.hkN < 2 ? [[0, 0.12], [0.2, len]] : [[0, len]]) { g.gain.setTargetAtTime(k, t + q, 0.012); g.gain.setTargetAtTime(0.0001, t + q + w, 0.03); } for (const m of [1, 1.26]) { const o = a.createOscillator(); o.type = 'sawtooth'; o.frequency.value = f * m; o.connect(lp); o.start(t); o.stop(t + len + 0.6); } } catch (e) { }
  }
  function door() {                // the handle, and the door falling shut
    if (!AUD.on) return; try { noise('bandpass', 2100, 3, 0.45, 0.06); noise('bandpass', 1400, 4, 0.30, 0.05, 0.07); noise('lowpass', 190, 0.9, 3.2, 0.26, 0.36); noise('bandpass', 780, 1.0, 0.75, 0.10, 0.36); noise('bandpass', 2500, 4, 0.30, 0.06, 0.40); } catch (e) { }
  }

  // ----------------------------------------------------------------------------- what can be done here, at the foot of the screen
  const el = document.createElement('div'); el.id = 'foot'; el.innerHTML = '<p class="how"></p><div class="ask"></div>'; document.body.appendChild(el); const elAsk = el.querySelector('.ask'), elHow = el.querySelector('.how'), OFFERS = [], esc = t => String(t).replace(/[&<>]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;' })[c]);
  let shown = '', howT = 0, lookT = 0, now = [], still = 0;
  const line = o => '<p' + (o.no ? ' class="no"' : '') + '>' + (o.no ? '' : '<kbd>' + esc(o.key) + '</kbd>') + esc(o.text) + '</p>', say = t => toast(t, '#39424e', 2.6);
  function prompts(h) { if (h !== shown) { shown = h; elAsk.innerHTML = h; } }
  function how(h, secs = 0) { howT = secs; if (h) elHow.innerHTML = h; elHow.classList.toggle('on', !!h); }
  function told() { const n = STORE.d.foot || 0; if (n >= 3) return; STORE.d.foot = n + 1; STORE.save(); how('<kbd>W A S D</kbd>walk<kbd>Shift</kbd>run<kbd>Drag</kbd>look around<kbd>C</kbd>camera<kbd>F</kbd>car', 9); }      // the keys, the first few times
  function offers() {              // what there is to do: of two on the same key the one that can be done
    const out = []; if (MODE === 'drive' && !ME.act && !ME.down && !ME.hold) for (const f of OFFERS) { const o = f(); if (!o) continue; const i = o.no ? -1 : out.findIndex(q => q.key === o.key && !q.no); if (i < 0) out.push(o); } return out;
  }
  function carLine() {             // free driving: what F does just now
    if (!AFOOT) return still > 0.8 && still < 9 && (STORE.d.foot || 0) < 3 && !barred() ? { key: 'F', text: 'Get out and walk' } : null; if (!car || ME.down) return null; if (mine()) return { key: 'F', text: 'Get into your car' };
    if (now.length || up > HIGH || room) return null; const d = away(); return d > 45 ? { key: 'F', text: 'Have your car brought to the curb here · ' + (d < Infinity ? 'it is ' + dist(d) + ' away' : 'it is in ' + TOWN_INFO[car.town].name) } : null;
  }
  function update(dt) {            // each step of the street
    entering(dt);
    if (howT > 0 && (howT -= dt) <= 0) how(''); if ((lookT -= dt) > 0) return; lookT = 0.1; still = !AFOOT && Math.hypot(P.v, P.kl) < 0.3 ? still + 0.1 : 0; now = offers(); if (CITY.on() || MODE !== 'drive' || ME.hold) { prompts(''); return; }
    const c = NAV.isOpen() || BIGMAP.isOpen() ? null : carLine(); prompts((c ? line(c) : '') + now.map(line).join(''));
  }
  function key(e) {                // -> whether it was one for somebody on foot, or for getting out
    const c = e.code; if (AFOOT && VIEW[view.k].eyes && (c === 'ArrowLeft' || c === 'ArrowRight')) { turnK = c === 'ArrowLeft' ? -1 : 1; return true; } if (e.repeat || (ME.hold && AFOOT)) return AFOOT && c === 'KeyC';
    now = offers(); const O = now.filter(q => c === 'Key' + q.key), o = O.find(q => !q.no); if (O.length) { if (o) o.go(); lookT = 0; return true; }
    if (c === 'KeyC' && AFOOT) { nextCam(); return true; } if (CITY.on()) return false;
    if (c === 'KeyF') { lookT = 0; if (!AFOOT) { out(); return true; } if (ME.down || getIn()) return true; if (room) say('Go outside first'); else if (away() > 45) fetch(); else say('Your car is ' + whereTo().slice(2)); return true; }
    return false;
  }

  return { on: () => AFOOT, fig, dress, ME, HIGH, STEP, get up() { return up; }, get feet() { return feet; }, above: () => AFOOT && (up > HIGH || !!room), get room() { return room; }, site, riding: () => riding, floor: f => add(FLOORS, f), wall: w => add(WALLS, w), offer: f => { OFFERS.push(f); return f; }, carry, hold: yes => { ME.hold = !!yes; ME.v = ME.real = 0; if (yes) ghost(false); },
    lead, get led() { return !!led; }, get hands() { return hands; }, set hands(f) { hands = f || null; }, get push() { return push; }, set push(k) { push = k; }, noise, hint: (h, secs) => { if (howT <= 0) how(h, secs); }, out, in: getIn, end, fetch, put, board, alight, car: () => CITY.on() ? CITY.car() : car ? { town: car.town, x: car.x, z: car.z, h: car.h } : null, stays: () => AFOOT && !!car, curb, start, stop, from, into, seated: () => !AFOOT && !enter.on, free, roomAt, across, pockets, loosen, beside, park, unpark, stand, swapped, relend, rod, walk, cam, figure, update, key, name, whole, nextView, mini, map, asks: () => now.map(line).join(''), told, door, tread, honk, view, street,
    state: () => ({ on: AFOOT, x: +P.x.toFixed(2), z: +P.z.toFixed(2), h: +P.h.toFixed(3), v: +ME.v.toFixed(2), real: +ME.real.toFixed(2), up: +up.toFixed(2), feet: +feet.toFixed(2), down: ME.down, act: ME.act ? ME.act.text : '', hold: ME.hold, car: car ? [car.town, +car.x.toFixed(1), +car.z.toFixed(1), +car.h.toFixed(2)] : null, view: VIEW[view.k].name, a: +view.a.toFixed(3), b: +view.b.toFixed(3), d: +view.d.toFixed(2), ask: elAsk.textContent, how: elHow.classList.contains('on') }) };
})();
