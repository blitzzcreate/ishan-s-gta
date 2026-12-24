// =====================================================================================
// Going inside. The places of the towns that can be entered (37_places.js) have a flat picture of their front in the wall. When the player comes near on foot (or stands or creeps along there by car) the room behind it is
// fetched and put in its place, the real front with its door before it, and the flat one is taken out of the wall; when they are gone all of it is let go again.
//   INSIDE.at                      the place the player is in, or null
//   INSIDE.places                  all that can be entered, in all towns that stand; INSIDE.near: those whose room is there just now
//   INSIDE.on(what, f)             'open' (place): a room stands behind its glass; 'close': it is about to be taken away; 'enter' and 'leave': the player has come in, has gone out
//   INSIDE.open({ id, name, room, town, x, z, h, up, bare: true })     a room of somebody else's (87_dwell.js) -> its place, with ready (a promise) and close(). x, z, up: where its 0, 0, 0 is; h: the way into it (radians); bare: no front, nothing cut
// A place: { id, name, poi, kind, town, room, G, marks(kind), toWorld(x, y, z) -> [gx, gz, up], toRoom(gx, gz) -> [x, y], heading(h) -> what a heading in the room is in the town (radians), part(name), prop(name), door(yes), locked }
// The space of a room: x to the right as seen from the street, y into the room, z up, in meters from the middle of its front, on the floor. Headings in degrees: 0 into the room, 90 to the right, 180 to the street. In the scene the
// same axes are x, z and -y: the scene is a true right-handed world (its x is minus the x of the towns), so a room is only turned and moved into its place, never mirrored.
// =====================================================================================
const INSIDE = (() => {
  const FETCH = 38, DROP = 62, MORE = 20, BEHIND = 25, PACE = 3.4, STILL = 1.6, AHEAD = 1.5, most = () => !AFOOT ? 1 : POST.Q.level > 2 ? 3 : 2;      // m: from where on a room is fetched, from where on it is let go; how many are there at once
  // Rooms are for whoever walks. On foot there may be a second and a third one, but no farther off than MORE. For a car that stands, or all but stands (STILL, m/s), there is one, before its windows, and it stays while the car creeps (PACE: as fast
  // as one walks); for one that drives past there is none, not even begun: for that the panes have their pictures (42_facade.js). What is there when it drives off goes as soon as it lies BEHIND
  const EAR = { open: [], close: [], enter: [], leave: [] }, tell = (what, p) => { for (const f of EAR[what]) try { f(p); } catch (e) { console.error(e); } }, on = (what, f) => { EAR[what].push(f); return f; };
  let at = null, lookT = 0; const near = [], hosted = [];

  class Place {
    constructor(o) { Object.assign(this, { id: o.id, name: o.poi ? o.poi.name : o.name, poi: o.poi || null, kind: o.kind || o.room, wish: o.wish || null, town: o.town, o, bare: !!o.bare, room: null, G: null, front: null, site: null, state: 'far', locked: false });
      const f = o.room && o.room.front, t = o.poi ? f.wall : 0, h = o.poi ? o.h * D2R : o.h + Math.PI; this.s = Math.sin(h); this.c = Math.cos(h); this.h = h; this.x0 = o.x - this.s * t; this.z0 = o.z - this.c * t; this.up = o.up || 0; }
    toWorld(x, y, z = 0) { return [this.x0 - this.c * x - this.s * y, this.z0 + this.s * x - this.c * y, this.up + z]; }
    toRoom(gx, gz) { const a = gx - this.x0, b = gz - this.z0; return [this.s * b - this.c * a, -this.s * a - this.c * b]; }
    // Its door: the middle between the posts (x, y), which way it runs (ux, uy: to the right as seen from the street), half its width. Most lie in the front; one of a copied house may stand on a slant (front.gate)
    get gate() { const f = (this.room || this.o.room).front, g = f.gate, a = g ? g.a : [f.door[0], 0], b = g ? g.b : [f.door[1], 0], dx = b[0] - a[0], dy = b[1] - a[1], l = Math.hypot(dx, dy); return this._gate && this._gate.f === f ? this._gate : this._gate = { f, x: (a[0] + b[0]) / 2, y: (a[1] + b[1]) / 2, ux: dx / l, uy: dy / l, half: l / 2, t: f.wall }; }
    toDoor(gx, gz) { const g = this.gate, [x, y] = this.toRoom(gx, gz), a = x - g.x, b = y - g.y; return [a * g.ux + b * g.uy, b * g.ux - a * g.uy]; }      // u along it, v into the room: 0 on its inner side
    fromDoor(u, v, z) { const g = this.gate; return this.toWorld(g.x + u * g.ux - v * g.uy, g.y + u * g.uy + v * g.ux, z); }
    way() { const g = this.gate, a = this.fromDoor(0, 0.7), b = this.fromDoor(0, -g.t - 0.9); return [[a[0], a[1]], [b[0], b[1]]]; }      // just inside its door, and just outside
    get out() { return this.h - Math.atan2(this.gate.uy, this.gate.ux); }      // which way its door looks
    heading(h) { return this.h + Math.PI + h * D2R; }
    marks(kind) { const M = this.room ? this.room.marks : []; return kind ? M.filter(m => m.kind === kind) : M; }
    part(n) { return this.room && this.room.part ? this.room.part(n) : null; }
    prop(n) { return this.room && this.room.prop ? this.room.prop(n) : null; }
    door(yes) { if (this.front) this.front.hold = yes ? 1.2 : 0; }      // somebody who comes or goes holds it open (to be said again as long as they are in it)
  }
  const lists = {}, of = id => { if (lists[id]) return lists[id]; const t = TOWNS[id]; if (!t) return []; return lists[id] = (t.x.OPENINGS || []).map(o => new Place(Object.assign(o, { town: id }))); };

  // ----------------------------------------------------------------------------- a room of plain boxes, for where there is none yet: with marks of every kind, to try things out in
  function plain(name) {
    const R = PLACES.ROOM[name] || { w: 9, d: 12.5, h: 3.5, front: PLACES.FRONTS[0] }, { w, d, h, front } = R, M = [], S = [], B = {}, mark = (kind, x, y, z = 0, hd = 0, more) => M.push(Object.assign({ kind, x, y, z, h: hd }, more)), box = (c, ...q) => { (B[c] || (B[c] = [])).push(q); }, block = (x0, y0, x1, y1, z1) => S.push({ box: [x0, y0, x1, y1, z1], x: 0, y: 0, h: 180, z: 0 });
    const [a, b] = front.glass, W = w / 2; box('#8a6a4a', -W, 0, -0.02, W, d, 0); box('#ece8df', -W, 0, h, W, d, h + 0.02); box('#d9d2c2', -W - 0.02, 0, 0, -W, d, h); box('#d9d2c2', W, 0, 0, W + 0.02, d, h); box('#c9b9a0', -W, d, 0, W, d + 0.02, h); box('#d9d2c2', -W, -0.02, 0, a, 0, h); box('#d9d2c2', b, -0.02, 0, W, 0, h); box('#d9d2c2', a, -0.02, front.head, b, 0, h);
    S.push({ wall: [[front.door[1], 0], [W, 0], [W, d], [-W, d], [-W, 0], [front.door[0], 0]], z0: 0, z1: h }); const dm = (front.door[0] + front.door[1]) / 2, slim = w < 7, cy = d - 2.2;
    box('#4a3a30', -W + 0.9, cy, 0, W - 2.6, cy + 0.6, 1.05); block(-W + 0.9, cy, W - 2.6, cy + 0.6, 1.05); mark('order', 0, cy - 0.55, 1.05, 0, { at: [0, cy + 0.3] }); mark('stand', 0, cy + 1.1, 0, 180, { role: 'cashier' }); mark('stand', -1.2, cy + 1.1, 0, 180, { role: 'barista' }); mark('stand', dm - 1.3, 1.3, 0, 180, { role: 'host' }); mark('stand', -W + 0.7, cy - 1, 0, 90, { role: 'server' }); for (let n = 0; n < 3; n++) mark('idle', 0.1, cy - 1.4 - n * 0.8, 0, 0, { role: 'queue', n });
    let k = 0; for (const x of slim ? [-1.7] : [-2.6, 0.1]) for (let y = 1.7; y < cy - 1.6; y += 2.1) { const id = 't' + k++; box('#a07850', x - 0.4, y - 0.4, 0.7, x + 0.4, y + 0.4, 0.74); box('#2a2a2c', x - 0.03, y - 0.03, 0, x + 0.03, y + 0.03, 0.7); block(x - 0.4, y - 0.4, x + 0.4, y + 0.4, 0.74); mark('table', x, y, 0.74, 0, { id, w: 0.8, d: 0.8 });
      for (const q of [-1, 1]) { const sx = x + q * 0.68; box('#5a4a3c', sx - 0.21, y - 0.21, 0.42, sx + 0.21, y + 0.21, 0.46); box('#5a4a3c', sx + q * 0.19, y - 0.21, 0.46, sx + q * 0.22, y + 0.21, 0.85); for (const e of [-0.18, 0.18]) for (const f of [-0.18, 0.18]) box('#5a4a3c', sx + e - 0.015, y + f - 0.015, 0, sx + e + 0.015, y + f + 0.015, 0.42); block(sx - 0.21, y - 0.21, sx + 0.21, y + 0.21, 0.86); mark('seat', sx, y, 0.46, q < 0 ? 90 : 270, { table: id, sort: 'chair', at: [sx, y + 0.55], plate: [x + q * 0.2, y] }); } }
    mark('way', 0, 0, 0, 0, { pts: [[dm, -1.2], [dm, 0.9], [dm - 0.05, cy - 1], [0, cy - 0.9], [-W + 0.6, cy - 0.9], [-W + 0.6, 1.0], [dm, 0.9]] }); mark('mirror', W - 0.03, d * 0.55, 1.2, 270, { w: 0.8, hh: 1.8 }); box('#9fb0b8', W - 0.03, d * 0.55 - 0.4, 0.3, W, d * 0.55 + 0.4, 2.1);
    for (const [q, sort] of [[0.3, 'rail'], [0.42, 'shelf']]) { mark('rack', W - 0.3, d * q, 1.2, 90, { id: 'r' + sort, sort, w: 1.1 }); box('#777a7d', W - 0.5, d * q - 0.55, 1.3, W - 0.1, d * q + 0.55, 1.34); block(W - 0.55, d * q - 0.55, W, d * q + 0.55, 1.4); }
    mark('fit', W - 0.9, d - 0.9, 0, 180); mark('idle', W - 1.2, d * 0.36, 0, 90, { role: 'browse' }); mark('bed', -W + 1, d - 0.9, 0.5, 0); mark('sofa', -W + 0.5, 1, 0.42, 90); mark('tv', W - 0.05, 2, 1.4, 270, { w: 1.2, hh: 0.7 }); mark('fridge', W - 0.4, d - 0.4, 0, 180); mark('closet', -W + 0.4, d - 2.5, 0, 90); mark('desk', W - 0.5, d - 3, 0.74, 90); mark('exit', dm, 0.4, 0, 180); mark('flame', 0.1, 1.7, 0.8); mark('steam', 0, cy + 0.3, 1.1); mark('fan', 0, d / 2, h - 0.4); mark('screen', -W + 0.03, d / 2, 2, 90, { w: 1.2, hh: 0.7 });
    for (const x of [-2, 1.5]) for (const y of [2.5, 5.5, 8.5]) if (y < d) box('glow', x - 0.3, y - 0.05, h - 0.06, x + 0.3, y + 0.05, h - 0.03);
    const G = new THREE.Group(); for (const c in B) { const m = SHOPFRONT.boxes(B[c], c === 'glow' ? new THREE.MeshBasicMaterial({ color: 0xfff0d8 }) : std({ color: new THREE.Color(c).convertSRGBToLinear(), roughness: 0.85, emissive: new THREE.Color(c).convertSRGBToLinear().multiplyScalar(0.35) })); m.castShadow = false; m.receiveShadow = false; G.add(m); }
    return { name, w, d, h, front, marks: M, solid: S, G, plain: true, ready: Promise.resolve(), part: () => null, prop: () => null, free() { G.traverse(o => { if (o.geometry) { o.geometry.dispose(); o.material.dispose(); } }); } };
  }

  // ----------------------------------------------------------------------------- what one walks on and into
  const nearTo = (O, x, y) => { let d = 1e9; for (let i = 0, j = O.length - 1; i < O.length; j = i++) { const a = O[j], b = O[i], ux = b[0] - a[0], uy = b[1] - a[1], u = clamp(((x - a[0]) * ux + (y - a[1]) * uy) / (ux * ux + uy * uy || 1), 0, 1); d = Math.min(d, Math.hypot(x - a[0] - ux * u, y - a[1] - uy * u)); } return d; };      // how far it is to the edge of an outline
  function siteOf(p) {
    const R = p.room, W = R.w / 2, t = p.bare ? 0 : R.front.wall, g = p.bare ? null : p.gate, half = g ? g.half : 0, O = R.outline, walls = [], blocks = [], up = p.up, V = (x, y) => p.toWorld(x, y), D = 2.2; let x0 = 1e9, z0 = 1e9, x1 = -1e9, z1 = -1e9;
    for (const [x, y] of [[-W, -t - 0.8], [W, -t - 0.8], [W, R.d], [-W, R.d]]) { const q = V(x, y); x0 = Math.min(x0, q[0]); x1 = Math.max(x1, q[0]); z0 = Math.min(z0, q[1]); z1 = Math.max(z1, q[1]); }
    const wall = (a, b, y0, y1) => { const A = V(...a), B = V(...b); walls.push({ a: A, b: B, y0: up + y0, y1: up + y1 }); };
    // A door may stand back from the front, in a niche. That belongs to the street, though it lies within the walls of the house as the map has them: from the line of the front along the outline of the room to its door and out again; where there is no outline, as wide as the door
    let niche = null; if (g && g.y > 0.2 && Math.abs(g.uy) < 0.2) {
      const n = O ? O.length : 0, L = [], M = []; if (O) { let k = 0, bd = 1e9; O.forEach((a, i) => { const b = O[(i + 1) % n], ux = b[0] - a[0], uy = b[1] - a[1], u = clamp(((g.x - a[0]) * ux + (g.y - a[1]) * uy) / (ux * ux + uy * uy || 1), 0, 1), d = Math.hypot(g.x - a[0] - ux * u, g.y - a[1] - uy * u); if (d < bd) { bd = d; k = i; } }); for (let i = 0; i < n && !(L.length && L[0][1] < 0.06); i++) L.unshift(O[(k - i + n) % n]); for (let i = 1; i < n && !(M.length && M[M.length - 1][1] < 0.06); i++) M.push(O[(k + i) % n]); } else { const e = half + 0.1; L.push([g.x - e, 0], [g.x - e, g.y]); M.push([g.x + e, g.y], [g.x + e, 0]); }
      niche = [[L[0][0], -t - 0.5], ...L, ...M, [M[M.length - 1][0], -t - 0.5]]; }      // (and its floor half a meter out on the sidewalk, as before every door: y)
    for (const s of R.solid) {
      if (s.wall) { for (let i = 0; i + 1 < s.wall.length; i++) wall(s.wall[i], s.wall[i + 1], s.z0 || 0, s.z1 || R.h); continue; }
      const [ax, ay, bx, by, bz] = s.box, r = (180 - (s.h === undefined ? 180 : s.h)) * D2R, c = Math.cos(r), n = Math.sin(r), mx = (ax + bx) / 2, my = (ay + by) / 2, q = V((s.x || 0) + mx * c - my * n, (s.y || 0) + mx * n + my * c), a = p.heading(-r / D2R); blocks.push({ x: q[0], z: q[1], s: Math.sin(a), c: Math.cos(a), u: (bx - ax) / 2, v: (by - ay) / 2, y0: up + (s.z || 0), y1: up + (s.z || 0) + bz, hang: (s.z || 0) > 0.05 });
    }
    if (!p.bare) { const L = g.f.gate ? half + 0.35 : p.o.hw + 0.6 + g.x, M = g.f.gate ? half + 0.35 : p.o.hw + 0.6 - g.x, n = walls.length, Q = (u, v) => { const a = u, b = v; return [g.x + a * g.ux - b * g.uy, g.y + a * g.uy + b * g.ux]; }; wall(Q(-L, -t), Q(-half, -t), 0, 3); wall(Q(-half, -t), Q(-half, 0), 0, 3); wall(Q(half, 0), Q(half, -t), 0, 3); wall(Q(half, -t), Q(M, -t), 0, 3); for (const q of walls.slice(n)) q.r = 0.22; }      // (the front as one runs along it from outside, and round its corners into the door, where one makes oneself a little thinner)
    // what hangs from the ceiling, for the camera: lamps, plants, a fan. [x, z, radius, from, to]
    const hung = []; if (R.thing && R.pack) for (const c of R.pack.copies || []) { const T = R.thing(R.pack.props[c.p]); if (!T || !T.box) continue; const s = c.s || 1, at = c.m ? [c.m[3], c.m[7], c.m[11]] : c.at, lo = at[1] + T.box.min.y * s, hi = at[1] + T.box.max.y * s, r = Math.max(T.box.max.x - T.box.min.x, T.box.max.z - T.box.min.z) / 2 * s; if (lo < 1.25 || lo > 2.9 || r > 0.8 || r < 0.03) continue; const q = V(at[0], -at[2]); hung.push([q[0], q[1], r, up + Math.max(lo, 0), up + hi]); }
    const inside = (a, b, m) => O ? inPoly(a, b, O) || m > 0 && nearTo(O, a, b) < m : b > -m && b < R.d + m && a > -W - m && a < W + m;      // in the room, or no farther from it than m
    const S = { town: p.town, up, mid: p.bare ? null : V(g.x, g.y), deep: (x, z) => p.bare ? p.toRoom(x, z)[1] : p.toDoor(x, z)[1], box: [x0 - 0.5, z0 - 0.5, x1 + 0.5, z1 + 0.5], ground: R.ground || 'wood', walls, blocks, place: p, lock: null,
      y(x, z) { const [a, b] = p.toRoom(x, z); if (inside(a, b, 0.03) || niche && inPoly(a, b, niche)) return up; if (p.bare) return null; const [u, v] = p.toDoor(x, z); return v < 0.1 && v > -t - 0.5 && Math.abs(u) < half + 0.4 ? (v < -t && p.o && p.o.low ? up - CURB : up) : null; },      // (low: asphalt before the door: up it goes on its step)
      holds(x, z) { const [a, b] = p.toRoom(x, z); if (inside(a, b, 0.1)) return true; if (p.bare) return false; const [u, v] = p.toDoor(x, z); return v < 0.2 && v > -t * 0.6 && Math.abs(u) < half + 0.1; },
      opens(x, z) { if (S.holds(x, z)) return true; if (!niche) return false; const [a, b] = p.toRoom(x, z); return b > -t - 0.05 && inPoly(a, b, niche); },      // where one may walk though the map has a house there: the room, and the niche before its door
      bodies: all => (GUESTS && GUESTS.bodies && (all || at === p) ? GUESTS.bodies(p) || [] : []).map(q => { const v = V(q.x, q.y); return [v[0], v[1], q.r]; }),
      passes(x, y, z) {      // (for the camera: it keeps out of the walls, of what stands about and hangs down, and of people's heads; out into the street it goes through the door only)
        const [a, b] = p.toRoom(x, z), [u, v] = p.bare ? [9, 9] : p.toDoor(x, z), h = y - up, F = p.front, two = g && g.f.leaves > 1; if (F && F.turn && h < 2.3 && Math.abs(v) < 1.6 && Math.abs(u) < half + 1.4) for (const m of two ? [1, -1] : [g.f.hinge === 'l' ? 1 : -1]) { const f = Math.abs(F.turn) * 1.48, hx = -m * half, lx = m * Math.cos(f), ly = -Math.sign(F.turn) * Math.sin(f), q = clamp((u - hx) * lx + (v + t / 2) * ly, 0, two ? half : half * 2); if (Math.hypot(u - hx - lx * q, v + t / 2 - ly * q) < 0.13) return 0; }      // (nor does it look through the open door)
        if (niche && v < -0.1 && inPoly(a, b, niche)) return h > 0.15 && h < D + 0.25 ? 1 : 0;
        if (!p.bare && v < 0.14 && v > -t - 0.1 && Math.abs(u) < half + 0.2) return Math.abs(u) < half - 0.1 && h > 0.2 && h < D - 0.08 ? 1 : 0; if (!inside(a, b, 0)) return p.bare || inside(a, b, t + 0.1) || !O && b > -t - 0.1 ? 0 : 2; if ((O ? nearTo(O, a, b) < 0.16 : a < -W + 0.16 || a > W - 0.16 || b > R.d - 0.16 || b < 0.14) || h < 0.15 || h > R.h - 0.18) return 0;
        for (const k of blocks) { if (y > k.y1 + 0.12 || y < k.y0 - 0.12) continue; const dx = x - k.x, dz = z - k.z; if (Math.abs(dx * k.c - dz * k.s) < k.u + 0.12 && Math.abs(dx * k.s + dz * k.c) < k.v + 0.12) return 0; }
        for (const w of walls) { if (y > w.y1 + 0.1 || y < w.y0 - 0.1) continue; const ux = w.b[0] - w.a[0], uz = w.b[1] - w.a[1], u = clamp(((x - w.a[0]) * ux + (z - w.a[1]) * uz) / (ux * ux + uz * uz || 1), 0, 1); if (Math.hypot(x - w.a[0] - ux * u, z - w.a[1] - uz * u) < 0.14) return 0; }
        for (const q of hung) if (y > q[3] - 0.14 && y < q[4] + 0.1 && Math.hypot(q[0] - x, q[1] - z) < q[2] + 0.14) return 0;
        for (const q of S.bodies()) if (h < 1.95 && Math.hypot(q[0] - x, q[1] - z) < q[2] + 0.12) return 0; return 1;
      } };
    return FOOT.site(S);
  }

  // ----------------------------------------------------------------------------- coming and going
  const host = new THREE.Group(); scene.add(host);      // (it stands outside the towns' groups, which are mirrored)
  const pack = async p => { if (!INTERIOR.on) return null; const k = TEST.room || p.kind; await PACKS.come('room_' + k); return PACKS.has('room_' + k) ? INTERIOR.load(k, p.own || undefined) : null; };      // (TEST.room: the same one everywhere)
  // which of the looks a room can have it has here: one that suits the kitchen, and of those one by the name of the place
  function lookOf(q, p) { const L = q.looks || [], own = p.poi ? (p.poi.cu || '').split(';').concat(p.poi.am || '') : [], all = L.map((l, i) => i), fit = all.filter(i => (L[i].suits || []).some(s => own.includes(s))), from = fit.length ? fit : all; return from.length ? from[Math.floor(hashStr(p.name + 'look') * from.length)] : 0; }
  // and where it is known what it looks like in there, a look of its own (37_likeness.js) -> null: nothing known (or it did not fit in there and got another room)
  const ownLook = p => { if (!p.poi || p.kind !== p.wish || TEST.room && TEST.room !== p.kind) return null; try { return LIKENESS.look(p.town, p.poi, null) || null; } catch (e) { return null; } };
  async function put(p) {          // fetch it, build it, and when it can be drawn change it for the flat front
    p.state = 'coming'; const k = p.stamp = {}, still = () => p.stamp === k, own = p.own = ownLook(p);
    try {
      const q = await pack(p); if (!still()) { if (q) INTERIOR.drop(q, own || undefined); return; } p.pack = q; const twin = p.o.twin ? await TWIN.there(p.o) : null; if (!still()) return; if (p.o.twin && !twin) { p.state = 'none'; return; } const room = q ? INTERIOR.build(q, { front: twin ? twin.F : undefined, look: own || lookOf(q, p), name: p.name, seed: Math.floor(hashStr(p.id) * 1e9), place: p, poi: p.poi }) : window.TEST ? plain(p.kind) : null; if (!room) { p.state = 'none'; return; }
      if (q) for (const n of ['w', 'd', 'h', 'front', 'marks', 'solid', 'outline']) if (room[n] === undefined) room[n] = q[n]; p.room = room; const g = p.G = room.G; g.position.set(-p.x0, p.up, p.z0); g.rotation.set(0, -p.h, 0); g.visible = false; host.add(g);
      if (twin) { p.front = twin.Q; TWIN.room(p.o, true); }      // (the outside of a copied house stands there already: 87_twin.js)
      else if (!p.bare) { p.front = SHOPFRONT.build(p.o, room.front, room); p.front.G.position.copy(g.position); p.front.G.rotation.copy(g.rotation); p.front.G.visible = false; host.add(p.front.G); await p.front.ready; if (!still()) return; if (room.panes && !(q && q.panes)) room.panes(p.front.sun); if (room.front.stand && !CITY.wanted()) p.front.set(stands(room.front)); }
      if (room.ready) await room.ready; if (!still()) return; p.state = 'open'; if (p.o.leaf) p.o.leaf(false); if (p.o.flat) { const f = p.o.flat; FACADE.show(f[0], f[1], false); if (AROUND.on) { p.told = FACADE.one(f[0], f[1], true); p.told.layers.set(AROUND.LAY); p.told.userData.around = 1; } if (inPicture(p)) p.veil = { m: FACADE.one(f[0], f[1]), k: 1, to: 0 }; } p.site = siteOf(p); near.push(p); tell('open', p);
    } catch (e) { console.error('The room behind ' + p.name + ' could not be made', e); if (still()) { drop(p); p.state = 'none'; } }
  }
  // It goes as it came: the flat picture fades in over it. (Where nobody looks, at once)
  function part(p) { if (p.state !== 'open' || !p.o.flat || !inPicture(p)) { drop(p); return; } if (!p.veil) p.veil = { m: FACADE.one(p.o.flat[0], p.o.flat[1]), k: 0, to: 1 }; p.veil.to = 1; }
  function unveil(p) { const v = p.veil; if (!v) return; if (v.m.parent) v.m.parent.remove(v.m); v.m.geometry.dispose(); v.m.material.dispose(); p.veil = null; }
  function drop(p) {
    unveil(p); if (p.told) { if (p.told.parent) p.told.parent.remove(p.told); p.told.geometry.dispose(); p.told = null; } if (at === p) left(); const was = p.state; p.stamp = null; p.state = 'far'; const i = near.indexOf(p); if (i >= 0) near.splice(i, 1); if (was === 'open') tell('close', p);
    if (p.site) p.site.free(); p.site = null; if (p.front) { if (p.o.twin && TWIN.front(p.o)) TWIN.room(p.o, false); else p.front.free(); } p.front = null; if (p.o.leaf) p.o.leaf(true); if (p.o.flat) FACADE.show(p.o.flat[0], p.o.flat[1], true); if (p.room) { host.remove(p.room.G); p.room.free(); } if (p.pack) INTERIOR.drop(p.pack, p.own || undefined); p.pack = p.room = p.G = null; const h = hosted.indexOf(p); if (h >= 0) hosted.splice(h, 1);
  }
  function came(p) { at = p; tell('enter', p); const n = STORE.d.inside || 0; if (n < 3 && FOOT.name() !== 'eyes' && !p.bare) { STORE.d.inside = n + 1; STORE.save(); FOOT.hint('<kbd>C</kbd>look through your own eyes', 7); } }      // (there is no finer way to see a room)
  function left() { const p = at; at = null; tell('leave', p); }
  const flat = (a, b) => { const s = (p, o) => { const R = p.room || p.o.room, W = R.w / 2; return [[-W, 0], [W, 0], [W, R.d], [-W, R.d]].map(q => p.toWorld(...q)); }, A = s(a), B = s(b); for (const P of [A, B]) for (let i = 0; i < 2; i++) { const ux = P[i + 1][0] - P[i][0], uz = P[i + 1][1] - P[i][1], q = L => { let lo = 1e9, hi = -1e9; for (const v of L) { const d = v[0] * ux + v[1] * uz; lo = Math.min(lo, d); hi = Math.max(hi, d); } return [lo, hi]; }, x = q(A), y = q(B); if (x[1] <= y[0] + 0.01 || y[1] <= x[0] + 0.01) return false; } return true; };      // whether two rooms stand in one another: then only one of them can be there
  function look() {                // which rooms are wanted just now (behind the menu nothing changes)
    if (MODE === 'home') return;
    const L = of(TOWN.id), v = AFOOT ? 0 : Math.hypot(P.v, P.kl), slow = v < PACE, seek = can && MODE === 'drive' && !LRT.on(), far = p => { const [x, y] = p.toRoom(P.x, P.z), W = p.o.hw || 0; return at === p ? 0 : Math.hypot(Math.max(0, Math.abs(x) - W), y); };
    const dir = Math.sign(P.v) || 1, hx = Math.sin(P.h) * dir, hz = Math.cos(P.h) * dir, behind = p => (p.x0 - P.x) * hx + (p.z0 - P.z) * hz < 0;
    for (const p of L) p.off = far(p); for (const p of L) if (p.state !== 'far' && p.state !== 'none' && (!seek || p.off > DROP || !slow && (p.state === 'coming' && v > PACE * 1.4 || p.off > BEHIND && behind(p)))) drop(p);
    const have = L.filter(p => p.state === 'open' || p.state === 'coming').sort((a, b) => a.off - b.off); if (seek && AFOOT) have.forEach((p, i) => { if (i && p !== at && p.off > MORE + 7) part(p); }); if (!seek || !slow) return;
    // Rooms at the corner of a house may stand in one another: then only one of them can be there, and that is the one whose door is nearer to where the player will be in a moment (AHEAD, s; no
    // farther off than one gets by walking: whoever goes up to the one may pass close by the other). The one that is there already keeps a little lead. Nor does a second or third room come that would stand in the way of one with a nearer door
    const go = AFOOT ? Math.min(FOOT.ME.real * AHEAD, 3.2) : 0, gx = P.x + Math.sin(P.h) * go, gz = P.z + Math.cos(P.h) * go, door = p => { if (p === at) return -1; const w = p.way()[1]; return Math.hypot(w[0] - gx, w[1] - gz) - (p.state === 'far' ? 0 : 0.5); };
    const near2 = L.filter(p => p.off < FETCH && able(p) && (AFOOT || inPicture(p))).map(p => [p, door(p)]), free = near2.filter(([p, d]) => !near2.some(([q, e]) => e < d && flat(p, q))).map(q => q[0]).sort((a, b) => a.off - b.off), want = free.filter((p, i) => i < most() && (!i || p.off < MORE));
    if (v > STILL || have.some(p => p.state === 'coming')) return; const next = want.find(p => p.state === 'far'); if (!next) return;
    const block = have.filter(p => flat(p, next)); if (block.length) { for (const p of block) part(p); return; }
    for (const p of have) if (have.length >= most() && !want.includes(p) && (p.off > next.off + 4 || !AFOOT && !inPicture(p))) { part(p); return; } if (have.length < most()) put(next);
  }
  TOWN_HOOKS.push((t, was) => { for (const p of of(was.id)) if (p.state !== 'far') drop(p); for (const p of hosted.slice()) if (p.town === was.id) drop(p); });

  // ----------------------------------------------------------------------------- the door. It opens for whoever walks up to it, away from them, and falls shut behind them
  const wanted = () => CITY.wanted();
  // The door as it is heard: the latch and the air, the closer that brings it back, and in some shops a small bell over it
  const BELL = { cafe: 0.5, boutique: 0.6, trattoria: 0.4, spice: 0.3 };
  function hear(p, what) {
    if (!AUD.on) return; const m = p.toDoor(P.x, P.z), k = 1 / (1 + Math.hypot(m[0], m[1]) ** 2 * 0.06); if (k < 0.05) return;
    try {
      const N = FOOT.noise; if (what === 'open') { N('bandpass', 1900, 5, 0.22 * k, 0.035); N('bandpass', 950, 3, 0.20 * k, 0.05, 0.02); N('lowpass', 420, 0.7, 0.5 * k, 0.45, 0.05); if (hashStr(p.name + 'bell') < (BELL[p.kind] || 0)) { const a = AUD.ctx, t = a.currentTime; for (const [at, f, g] of [[0.10, 2350, 0.05], [0.10, 6210, 0.018], [0.25, 2350, 0.028], [0.43, 2350, 0.016]]) { const o = a.createOscillator(), v = a.createGain(); o.frequency.value = f * (1 + 0.04 * hashStr(p.name)); v.gain.setValueAtTime(0.0001, t + at); v.gain.exponentialRampToValueAtTime(g * k, t + at + 0.004); v.gain.exponentialRampToValueAtTime(0.0001, t + at + 0.9); o.connect(v); v.connect(AUD.master); o.start(t + at); o.stop(t + at + 1); } } }
      else { N('lowpass', 210, 0.9, 1.5 * k, 0.16); N('bandpass', 700, 1.2, 0.35 * k, 0.07); N('bandpass', 2300, 5, 0.18 * k, 0.04, 0.03); }
    } catch (e) { }
  }
  const stands = f => f.stand ? -f.stand * D2R / 1.48 : 0;      // (a door that stands open all day, so many degrees into the room)
  function bolt(p, shut) { if (shut === !!p.site.lock) return; const g = p.gate, S = p.site, t = p.room.front.wall / 2; if (shut) S.walls.push(S.lock = { a: p.fromDoor(-g.half, -t), b: p.fromDoor(g.half, -t), y0: p.up, y1: p.up + 3 }); else { S.walls.splice(S.walls.indexOf(S.lock), 1); S.lock = null; } }      // (while the police are after the player nobody lets them in)
  function doors(dt) {
    let hand = 0; for (const p of near) { const F = p.front; if (!F) continue; const f = p.room.front, g = p.gate, more = g.half - 0.5, face = p.out, [x, y] = p.toDoor(P.x, P.z), m = Math.max(0, Math.abs(x) - more), foot = AFOOT && Math.abs(FOOT.feet - p.up) < 1, inn = y > -f.wall / 2; p.locked = !inn && wanted(); if (f.leaves === 0) { bolt(p, p.locked); continue; }      // (a store that is open over its whole width has no door)
      if (foot && !p.locked && m < 1.15 && y > -2.1 && y < 1.9) { const v = FOOT.ME.real, a = P.h - face, to = (inn ? 1 : -1) * Math.cos(a) * v; if (F.turn !== 0 || Math.abs(y + f.wall / 2) < 1.1 || to > 0.4 || v > 0.4) F.hold = Math.max(F.hold, 0.25); if (Math.abs(F.turn) < 0.02 && F.hold > 0) F.dir = inn ? 1 : -1; }
      if (GUESTS && GUESTS.bodies && F.turn === 0 || F.hold < 0.3) for (const b of p.site.bodies(true)) { const [bx, by] = p.toDoor(b[0], b[1]); if (Math.abs(bx) < 0.9 + more && by > -1.5 && by < 1.4) { F.hold = Math.max(F.hold, 0.4); if (!F.turn) F.dir = by > -f.wall / 2 ? 1 : -1; } }      // (guests come and go)
      F.hold -= dt; const rest = p.locked ? 0 : stands(f), want = rest || (F.hold > 0 ? F.dir : 0), d = want - F.turn, r = want ? 3.4 : Math.abs(F.turn) > 0.12 ? 0.85 : 0.45; if (d) { const was = F.turn; F.set(Math.abs(d) < r * dt ? want : F.turn + Math.sign(d) * r * dt); if (!rest && !was && F.turn) hear(p, 'open'); else if (was && !F.turn) hear(p, 'shut'); }
      if (foot && !p.locked && m < 0.8 && F.turn) { const z = inn ? y + 0.1 : -y - f.wall + 0.1; if (Math.cos(P.h - face) * (inn ? 1 : -1) > 0.3 && FOOT.ME.real > 0.3) hand = Math.max(hand, clamp((1.35 - z) / 0.45, 0, 1) * clamp((z + 0.05) / 0.3, 0, 1)); }
      bolt(p, p.locked && Math.abs(F.turn) < 0.1);
    }
    FOOT.push += clamp(hand - FOOT.push, -dt * 4.5, dt * 5.5);
  }
  // Whoever stands in a building where no room is any more (which should not happen) is put out on the sidewalk, at the door they came in by
  let adrift = 0; function astray() { adrift = AFOOT && !FOOT.room && !FOOT.riding() && FOOT.up < FOOT.HIGH && !onGroundS(P.x, P.z) && !FOOT.free(P.x, P.z) ? adrift + 1 : 0; if (adrift < 4) return; adrift = 0; const p = of(TOWN.id).slice().sort((a, b) => Math.hypot(a.x0 - P.x, a.z0 - P.z) - Math.hypot(b.x0 - P.x, b.z0 - P.z))[0]; if (!p || Math.hypot(p.x0 - P.x, p.z0 - P.z) > 25) return; const [x, z] = p.way()[1]; FOOT.put(x, z, p.h); }
  function update(dt) {            // each step of the street
    SHOPFRONT.step(); if ((lookT -= dt) <= 0) { TWIN.step(); lookT = 0.25; look(); astray(); } doors(dt); const s = FOOT.room, p = s ? s.place : null; if (p !== at) { if (at) left(); if (p) came(p); } if (GUESTS) GUESTS.update(dt); if (typeof OUTDOORS !== 'undefined') OUTDOORS.update(dt);
  }
  // Before a picture is drawn. A room is drawn only where something of it can be seen: from within, or through its front when that is turned this way and in the picture. Whose light falls on people: the room the player is in, else the nearest.
  // The eye gets used to a room within a second or two, and to the street again
  let used = 0, within = null, gaze = 0; const fr = new THREE.Frustum(), pm = new THREE.Matrix4(), ball = new THREE.Sphere();      // within: the room the camera is in. gaze: 0 to 1, how far somebody in there has turned to what is out of the window (87_dwell.js)
  // whether its front is turned to the camera and in the picture
  const inPicture = p => { const R = p.room || p.o && p.o.room; if (p.bare || !R || !R.front) return false; const [x, y] = p.toRoom(-camera.position.x, camera.position.z), f = R.front, m = p.toWorld((f.glass[0] + f.glass[1]) / 2, 0, f.head / 2), P = f.own && (p.room ? p.room.pack && p.room.pack.panes : R.panes); look3();
    // (glass on more than one side: any of it that is turned to the camera. a, b: its left and right end as seen from inside)
    if (P) return P.some(q => { const dx = q.b[0] - q.a[0], dy = q.b[1] - q.a[1], l = Math.hypot(dx, dy); if (((y - q.a[1]) * dx - (x - q.a[0]) * dy) / l < 0.05) return false; const c = p.toWorld((q.a[0] + q.b[0]) / 2, (q.a[1] + q.b[1]) / 2, (q.z0 + q.z1) / 2); ball.center.set(-c[0], c[2], c[1]); ball.radius = Math.hypot(l, q.z1 - q.z0) / 2 + 0.4; return fr.intersectsSphere(ball); });
    if (y > -f.wall + 0.05) return false; ball.center.set(-m[0], m[2], m[1]); ball.radius = Math.hypot(f.glass[1] - f.glass[0], f.head) / 2 + 0.4; return fr.intersectsSphere(ball); }, look3 = () => { camera.updateMatrixWorld(); fr.setFromProjectionMatrix(pm.multiplyMatrices(camera.projectionMatrix, crop.copy(camera.matrixWorld).invert())); };
  const here = p => { const [x, y] = p.toRoom(-camera.position.x, camera.position.z), h = camera.position.y - p.up, R = p.room; return h > -0.1 && h < R.h && (R.outline ? inPoly(x, y, R.outline) || nearTo(R.outline, x, y) < 0.12 : y > -0.12 && y < R.d && Math.abs(x) < R.w / 2); };
  // the hours on a door, a card in the window, a handle: seen from where the room itself is drawn in a few pieces (53_interior.js: afar) they are left out
  function lettersOf(F, far) { F.isFar = far; F.G.traverse(m => { if (!m.isMesh) return; const g = m.geometry; if (!g.boundingSphere) g.computeBoundingSphere(); if (g.boundingSphere && g.boundingSphere.radius < 0.32) { if (far) m.layers.disable(0); else m.layers.enable(0); } }); }
  function frame(dt) {
    host.visible = world.visible && (MODE === 'drive' || MODE === 'home'); TWIN.frame(); within = null; if (host.visible) for (const p of near.slice()) {
      let see = here(p); if (see) within = p; else see = inPicture(p); p.G.visible = see; if (p.front && !p.o.twin) p.front.G.visible = see; if (see && p.front && !!p.room.isFar !== !!p.front.isFar) lettersOf(p.front, !!p.room.isFar);
      const v = p.veil; if (v) { v.k = see ? clamp(v.k + (v.to - v.k > 0 ? 1 : -1) * dt / 0.7, 0, 1) : v.to; v.m.material.opacity = v.k * v.k * (3 - 2 * v.k); if (v.k === v.to) { if (v.to) drop(p); else unveil(p); } }
    }
    const want = within && !within.room.plain ? 1 - gaze : 0; used += (want - used) * (1 - Math.exp(-dt * (want ? 1.9 : 2.6))); if (Math.abs(want - used) < 0.004) used = want; INTERIOR.eye(used);
    if (GUESTS) GUESTS.frame(dt, host.visible);
    const lit = !host.visible ? null : at || within || near.filter(p => !p.bare).sort((a, b) => a.off - b.off)[0]; INTERIOR.volume(lit && !lit.room.plain ? lit.room : null); FOOT.whole(() => INTERIOR.frame(dt, camera));
  }
  function away() { if (within || used) { within = null; used = 0; INTERIOR.eye(0); } INTERIOR.volume(null); INTERIOR.frame(0, camera); }      // (the garage has a scene of its own: nothing in there is lit by a room of the town)
  // the street in the window one walks up to (who drives by sees it in the picture all round: 21_around.js): when the picture has been sorted, and before it is drawn. By night there is more light behind the glass than before it, and it mirrors next to nothing
  function glass() {
    let p = null; if (AFOOT && !within && host.visible && MODE === 'drive' && !NIGHT.on) for (const q of near) if (q.front && q.G.visible && (!p || q.away < p.away)) { const [x, y] = q.toRoom(-camera.position.x, camera.position.z); q.away = Math.hypot(Math.max(0, Math.abs(x) - q.o.hw), y); if (!p || q.away < p.away) p = q; }
    const k = p ? clamp((14 - p.away) / 5, 0, 1) : 0; if (!k) { SHOPFRONT.mirror(null); return; } FOOT.whole(() => SHOPFRONT.mirror(p.front, k, about));
  }
  function about() {               // what can be told in a pane: what stands within 70 m and is large enough (21_around.js has sorted that), cars, and people
    const c = camera.position, big = 1 << AROUND.LAY, L = [sky, backdrop]; for (const m of world.children) { if (!m.visible || AROUND.on && m.isMesh && m.userData.around && !m.crowd && !(m.layers.mask & big)) continue; if (m.isMesh && m.frustumCulled && m.geometry.boundingSphere) { ball.copy(m.geometry.boundingSphere).applyMatrix4(m.matrixWorld); if (Math.hypot(ball.center.x - c.x, ball.center.z - c.z) - ball.radius > 70) continue; } if (m.isMesh) L.push(m); else if (Math.hypot(m.position.x + c.x, m.position.z - c.z) < 60 || m === FOOT.fig.root) m.traverse(q => { if (q.isMesh) L.push(q); }); } return L;
  }
  // From within, nothing of the town is seen but what is behind the panes. through: the camera to sort the town by: the game's own, or one that sees only so much. What is outside of that is not drawn: hide, and show again when the picture is done
  const peep = new THREE.PerspectiveCamera(), crop = new THREE.Matrix4(), gone = [], _c = new THREE.Vector4(); peep.updateMatrixWorld = () => { };
  function through() {
    if (!within) return camera; const p = within, L = (p.room.pack && p.room.pack.panes || []).map(q => [q.a, q.b, q.z0, q.z1]), g = p.bare ? null : p.gate; if (g) { if (!L.length) for (const q of p.front.sun) L.push([[q[0], 0], [q[2], 0], q[1], q[3]]); L.push([[g.x - g.half * g.ux, g.y - g.half * g.uy], [g.x + g.half * g.ux, g.y + g.half * g.uy], 0, 2.4]); } let x0 = 1, y0 = 1, x1 = -1, y1 = -1; pm.multiplyMatrices(camera.projectionMatrix, crop.copy(camera.matrixWorld).invert());
    const put = (x, y, w) => { const u = clamp(x / w, -1, 1), v = clamp(y / w, -1, 1); x0 = Math.min(x0, u); x1 = Math.max(x1, u); y0 = Math.min(y0, v); y1 = Math.max(y1, v); }, W0 = 0.05;
    for (const [a, b, z0, z1] of L) { const P = [[a, z0], [b, z0], [b, z1], [a, z1]].map(([v, z]) => { const w = p.toWorld(v[0], v[1], z); _c.set(-w[0], w[2], w[1], 1).applyMatrix4(pm); return [_c.x, _c.y, _c.w]; }); for (let i = 0; i < 4; i++) { const A = P[i], B = P[(i + 1) % 4]; if (A[2] > W0) put(...A); if ((A[2] > W0) !== (B[2] > W0)) { const t = (W0 - A[2]) / (B[2] - A[2]); put(lerp(A[0], B[0], t), lerp(A[1], B[1], t), W0); } } }
    const blind = x1 - x0 < 0.004 || y1 - y0 < 0.004, w = blind ? 0.002 : x1 - x0 + 0.04, h = blind ? 0.002 : y1 - y0 + 0.04, mx = blind ? 0 : (x0 + x1) / 2, my = blind ? 0 : (y0 + y1) / 2; crop.set(2 / w, 0, 0, -2 * mx / w, 0, 2 / h, 0, -2 * my / h, 0, 0, 1, 0, 0, 0, 0, 1);
    peep.position.copy(camera.position); peep.quaternion.copy(camera.quaternion); peep.fov = camera.fov; peep.matrixWorld.copy(camera.matrixWorld); peep.matrixWorldInverse.copy(camera.matrixWorldInverse); peep.projectionMatrix.multiplyMatrices(crop, camera.projectionMatrix); peep.projectionMatrixInverse.copy(peep.projectionMatrix).invert(); peep.blind = blind; return peep;
  }
  // With no window in the picture there is nothing of it to be drawn at all; the sun's shadow maps stay as they were, so that the light on the floor stays where it is (else they are made anew for every other picture: indoors nobody can tell)
  let alt = 0; const off = [];
  function hide() {
    if (!within) return; const blind = peep.blind, me = FOOT.fig.root, cx = camera.position.x, cz = camera.position.z; fr.setFromProjectionMatrix(pm.multiplyMatrices(peep.projectionMatrix, crop.copy(camera.matrixWorld).invert())); sunLight.shadow.autoUpdate = false; if (blind) sunFar.shadow.needsUpdate = false; else sunLight.shadow.needsUpdate = !!(alt ^= 1);
    for (const m of world.children) {
      if (!m.visible || m === me || m.position.x && Math.abs(m.position.x - P.x) < 1.5 && Math.abs(m.position.z - P.z) < 1.5) continue; if (!m.isMesh) {      // (the player, and the dark under their feet)
        ball.center.set(-m.position.x, m.position.y, m.position.z); ball.radius = 9; if (blind || (m.children.length && Math.hypot(ball.center.x, ball.center.z) > 1 && !fr.intersectsSphere(ball))) { m.visible = false; off.push(m); } continue; }
      if (m.layers.mask !== 1) continue; if (!blind) { if (!m.frustumCulled) continue; const g = m.geometry; if (!g.boundingSphere) g.computeBoundingSphere(); ball.copy(g.boundingSphere).applyMatrix4(m.matrixWorld); if (fr.intersectsSphere(ball) || m.castShadow && Math.hypot(ball.center.x - cx, ball.center.z - cz) < ball.radius + 40) continue; }
      m.layers.mask = 0; gone.push(m);
    }
  }
  function show() { for (const m of gone) m.layers.mask = 1; for (const m of off) m.visible = true; gone.length = off.length = 0; sunLight.shadow.autoUpdate = true; }
  function open(o) {               // a room of somebody else's
    const p = new Place(Object.assign({ kind: o.room }, o, { room: null })); p.kind = o.room; p.o = o; p.bare = o.bare !== false; hosted.push(p); p.close = () => drop(p); p.ready = put(p); return p;
  }
  // on the little map, for somebody on foot: a small door at every place near by that can be entered
  const HUE = { food: '#d9622b', cafe: '#8a5a34', bar: '#6b3fa0', shop: '#c2326a' };
  function mini(g, W, cy, k) {
    if (!AFOOT || !can) return; const c = Math.cos(P.h), s = Math.sin(P.h); for (const p of of(TOWN.id)) { if (!able(p)) continue; const m = p.at0 || (p.at0 = p.toWorld((p.o.room.front.door[0] + p.o.room.front.door[1]) / 2, 0)); if (Math.abs(m[0] - P.x) > 75 || Math.abs(m[1] - P.z) > 75) continue; const dx = (MAPIMG.X(m[0]) - MAPIMG.X(P.x)) * k, dy = (MAPIMG.Y(m[1]) - MAPIMG.Y(P.z)) * k, x = W / 2 + dx * c + dy * s, y = cy - dx * s + dy * c; if (Math.hypot(x - W / 2, y - W / 2) > W / 2 - 16) continue;
      g.fillStyle = '#fff'; g.beginPath(); g.arc(x, y, 9.5, 0, 6.283); g.fill(); g.fillStyle = HUE[p.poi.k] || '#1f7d86'; g.beginPath(); g.arc(x, y, 8, 0, 6.283); g.fill(); g.fillStyle = '#fff'; g.fillRect(x - 3.2, y - 5, 6.4, 10); g.fillStyle = HUE[p.poi.k] || '#1f7d86'; g.fillRect(x + 1, y - 0.6, 1.4, 1.6); }
  }
  // whether there are rooms at all on this computer (on a test page a plain one stands in where none has been made yet)
  const can = !TEST.nogate && !TEST.noinside && (INTERIOR.on || !!window.TEST), able = p => can && p.state !== 'none' && (!!window.TEST || PACKS.has('room_' + p.kind)), opens = poi => { const p = can && poi && Object.keys(TOWNS).flatMap(of).find(q => q.poi === poi); return !!p && able(p); };      // able: whether there is a room for this one
  FOOT.offer(() => { if (!AFOOT) return null; const p = near.find(p => p.locked && Math.abs(p.toDoor(P.x, P.z)[1]) < 1.6 && Math.abs(p.toDoor(P.x, P.z)[0]) < 1.4); return p ? { key: 'E', text: 'Lose the police first', no: true } : null; });
  // Somebody stands at a door whose room is still on its way: on a slow line the rooms come long after the streets, and one takes a second or two to build
  FOOT.offer(() => { if (!AFOOT || !can || !TOWN) return null; const p = of(TOWN.id).find(p => { if (p.bare || p.state !== 'coming' && (p.state !== 'far' || !able(p) && document.readyState !== 'loading')) return false; const [u, v] = p.toDoor(P.x, P.z); return v < 0.3 && v > -1.9 && Math.abs(u) < p.gate.half + 0.7; }); return p ? { key: 'E', text: 'This door opens in a moment', no: true } : null; });
  return { can, get at() { return at; }, get within() { return within; }, get used() { return used; }, get gaze() { return gaze; }, set gaze(k) { gaze = clamp(k, 0, 1); }, through, hide, show, glass, away, get places() { return Object.keys(TOWNS).flatMap(of); }, near, opens, mini, on, open, update, frame, of, state: () => ({ at: at && at.name, near: near.map(p => p.name + (p.off === undefined ? '' : ' ' + p.off.toFixed(0))), coming: of(TOWN.id).filter(p => p.state === 'coming').map(p => p.name) }) };
})();
