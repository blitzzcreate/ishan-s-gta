// =====================================================================================
// Ambient life: traffic that follows lanes, stop signs and signals; people on sidewalks
// (filler for realism — not real-world traffic data)
// =====================================================================================
const TRAF = (() => {
  const N = D.graph.nodes.slice(), E = D.graph.edges, lanes = [], cache = {};
  for (const n of N) if (n.deg === 1 && !n.exit && (n.x < D.bbox[0] || n.x > D.bbox[2] || n.z < D.bbox[1] || n.z > D.bbox[3])) n.exit = 1;   /* a street cut short just past the edge of the map carries on in the real town: traffic leaves there, it does not pull up and wait */
  E.forEach((e, ei) => {
    const P0 = pairs(e.pts);
    const mk = dir => {
      const lat = dir > 0 ? (e.oneway ? e.c0 + (e.lanes - 0.5) * e.lw : e.c0 + (e.lf - 0.5) * e.lw) : (e.cb === undefined ? e.c0 : e.cb) - (e.lb - 0.5) * e.lw;   // cb: where the lanes coming back end, when a turning lane lies between the two directions
      let pts = offsetLine(P0, lat); if (dir < 0) pts.reverse();
      const cum = cumLen(pts), len = cum[cum.length - 1], from = dir > 0 ? e.a : e.b, to = dir > 0 ? e.b : e.a;
      const rA = N[from].j ? N[from].r : 0, rB = N[to].j ? N[to].r : 0;
      const L = { idx: lanes.length, e, dir, pts, cum, len, from, to, s0: Math.min(rA, len * 0.4), s1: len - Math.min(rB, len * 0.4), cars: [], speed: (e.ms || 25) * 0.447, stop: null, sig: null, next: [], major: e.hw !== 'residential' };
      if (e.stopd && e.stopd[1] === dir) L.stop = clamp(e.stopd[0] - 1.0, L.s0 + 0.5, L.s1);
      const sg = dir > 0 ? e.sigb : e.siga; if (sg) L.sig = { si: sg[0], grp: sg[1], s: clamp(sg[2] - 0.8, L.s0 + 0.5, L.s1) };
      lanes.push(L);
    };
    mk(1); if (!e.oneway) mk(-1);
  });
  // The roads to the next towns (15_links.js): a lane each way, from where the town's own last street ends to where the first one of the other town begins. Both towns have these
  // lanes, the same point for point, so that a car on the road can go over from the one to the other when the towns change places (leave and enter, further down)
  for (const q of LK) {
    const K = q.L, e = { name: K.name, ms: K.ms, hw: 'primary', way: 'to ' + q.to, oneway: K.MC ? 1 : 0, lanes: 1, lf: 1, lb: 1, lw: 3.3, c0: 0 };
    for (const dir of [1, -1]) {
      const [a, b] = K.join[dir], n = Math.round(Math.abs(b - a) / 8), lat = K.lane(dir), pts = [], out = dir > 0 === !q.end; for (let i = 0; i <= n; i++) { const s = a + (b - a) * i / n, p = K.at(s, lat(s)); pts.push([p.x + q.ox, p.z + q.oz]); }
      const at = pts[out ? 0 : n], fp = pts[out ? n : 0]; let M = null, bd = 2.5; for (const L of lanes) { if (L.link) continue; const p = L.pts[out ? L.pts.length - 1 : 0], d = Math.hypot(p[0] - at[0], p[1] - at[1]); if (d < bd) { bd = d; M = L; } }      // the lane of the town's that it goes on from, or leads into
      if (!M) { console.error('No street of ' + TOWN_ID + ' meets ' + K.name); continue; } M.end = q; M.speed = Math.max(M.speed, 11.2); if (out) M.stop = null;
      const far = N.push({ x: fp[0], z: fp[1], deg: 1, exit: 1 }) - 1, cum = cumLen(pts); lanes.push({ idx: lanes.length, e, dir, pts, cum, len: cum[n], from: out ? M.to : far, to: out ? far : M.from, s0: 0, s1: cum[n], cars: [], speed: K.ms * 0.447, stop: null, sig: null, next: [], major: true, link: q, out });
    }
  }
  for (const L of lanes) for (const M of lanes) {
    if (M.from !== L.to || M.e === L.e) continue;
    if (D.graph.restr.some(r => r[3].indexOf('no_') === 0 && r[0] === L.e.way && r[1] === L.to && r[2] === M.e.way)) continue;
    L.next.push(M);
  }
  const inbound = {}; for (const L of lanes) (inbound[L.to] || (inbound[L.to] = [])).push(L);
  // for the cars that come after the player's car in a pursuit (further down): the lane the other way along the same street, the lanes that lead into each lane, and the box each lane lies in
  for (const L of lanes) { L.opp = null; L.prev = []; L.tg = false; L.near = false; L.seed = Infinity; L.sp = 0; L.pd = 0; L.ps = 0; L.pl = 0; let x0 = 1e9, z0 = 1e9, x1 = -1e9, z1 = -1e9; for (const p of L.pts) { if (p[0] < x0) x0 = p[0]; if (p[0] > x1) x1 = p[0]; if (p[1] < z0) z0 = p[1]; if (p[1] > z1) z1 = p[1]; } L.bb = [x0, z0, x1, z1]; }
  for (const L of lanes) { for (const M of L.next) M.prev.push(L); if (!L.e.oneway) L.opp = lanes.find(M => M.e === L.e && M.dir === -L.dir) || null; }
  const hasPred = new Set(); for (const L of lanes) for (const M of L.next) hasPred.add(M.idx);
  const entries = lanes.filter(L => !hasPred.has(L.idx) && L.len > 25 && L.next.length);
  function connector(A, B) {
    const key = A.idx + '_' + B.idx; if (cache[key]) return cache[key];
    const p0 = pointAt(A.pts, A.cum, A.s1), p2 = pointAt(B.pts, B.cum, B.s0), d0 = fwd(p0[2]), d2 = fwd(p2[2]), cx = d0[0] * d2[1] - d0[1] * d2[0]; let p1;
    if (Math.abs(cx) < 0.12) p1 = [(p0[0] + p2[0]) / 2, (p0[1] + p2[1]) / 2];
    else { const t = clamp(((p2[0] - p0[0]) * d2[1] - (p2[1] - p0[1]) * d2[0]) / cx, 0, 40); p1 = [p0[0] + d0[0] * t, p0[1] + d0[1] * t]; }
    const pts = []; for (let k = 0; k <= 10; k++) { const u = k / 10, a = (1 - u) * (1 - u), b = 2 * u * (1 - u), c = u * u; pts.push([a * p0[0] + b * p1[0] + c * p2[0], a * p0[1] + b * p1[1] + c * p2[1]]); }
    const cum = cumLen(pts); return cache[key] = { pts, cum, len: Math.max(0.05, cum[10]), turn: angDiff(p0[2], p2[2]) };
  }
  // One car at a time can be given lights that flash (the Manhunt game picks it), with glare that shows from any side. (All the lamps are drawn with the cars: 48_carfleet.js)
  const glare = [0xfff3d6, 0xfff3d6, 0xff3a2a, 0xff3a2a].map(hex => { const s = new THREE.Sprite(glareMat(new THREE.SpriteMaterial({ ...ADDED, map: copGlowTex, color: hex, fog: false, opacity: 0 }))); s.renderOrder = 6; return s; });
  let flashing = null;
  function flash(c) {             // hand the flashing lights to one car, or take them back with flash(null)
    if (flashing) { flashing.car.flash = -1; for (const s of glare) flashing.g.remove(s); }
    flashing = c && cars.indexOf(c) >= 0 ? c : null; if (!flashing) return;
    if (!c.conn && c.next && deep.get(c.next) < 3) c.next = staying(c.lane);   // if it was about to head out of town, it turns back in
    const cg = carGeometry(CAR_TYPES[c.ti], 1);
    glare.forEach((s, k) => { const sx = k % 2 ? 1 : -1; if (k < 2) s.position.set(sx * cg.hl.x, cg.hl.y, cg.hl.z + 0.06); else s.position.set(sx * cg.tl.x, cg.tl.y, cg.tl.z - 0.06); c.g.add(s); }); blink(0);
  }
  function blink(k, size = 1) {   // how bright the flashing car's lights are just now, 0 to 1, and how big their glare is
    if (flashing) flashing.car.flash = k;
    glare.forEach((s, i) => { s.material.opacity = k * (i < 2 ? 0.95 : 0.8); const d = (i < 2 ? 3.8 : 3.0) * (0.4 + 0.6 * k) * size; s.scale.set(d, d, 1); });
  }
  const cars = [], lock = {}, hooks = { gone: null }; let nextId = 1, spawnT = 0, roadT = 0; const r = mulberry(4242);
  // how many lanes a car can still drive through from each lane before the road runs off the map (capped at 6), so the car being hunted can be kept in town
  const deep = new Map(), town = new Map(); for (const L of lanes) { deep.set(L, 0); town.set(L, L.next.filter(M => !M.link)); }      // (town: the lanes that follow it, but for a road out of town)
  for (let k = 0; k < 7; k++) for (const L of lanes) { let b = 0; for (const M of town.get(L)) b = Math.max(b, deep.get(M)); deep.set(L, town.get(L).length ? Math.min(6, 1 + b) : 0); }
  function staying(L) {           // the next lane for the hunted car: one that keeps it on the map
    const ok = L.next.filter(M => deep.get(M) >= 3), pool = ok.length ? ok : L.next.filter(M => M.next.length); if (!pool.length) return pickNext(L);
    return pool[Math.floor(r() * pool.length)];
  }
  function pickNext(L) { if (!L.next.length) return null; let tot = 0; const w = L.next.map(M => { const k = (M.major ? 3 : 1) * (M.e.name === L.e.name ? 2 : 1) * (M.shut ? 0 : M.next.length || N[M.to].exit ? 1 : 0); tot += k; return k; }); let x = r() * tot; for (let i = 0; i < w.length; i++) { x -= w[i]; if (x <= 0) return L.next[i]; } return L.next[0]; }
  function spawn(L, s, v, look, more) {   // more: one of those there are on the roads between towns on top of the others (fill). look: { ti, pi, seed }, the body, paint and driver of a car that has to be the same one as before (it came with the player's car from another town)
    const ti = look ? look.ti : r() < 0.45 ? 0 : r() < 0.6 ? 1 : r() < 0.8 ? 2 : 3, pi = look ? look.pi : Math.floor(r() * CAR_COLORS.length), cg = carGeometry(CAR_TYPES[ti], 1), g = new THREE.Group(); g.rotation.order = 'YXZ';   /* (heading first, so that the car can also be tipped nose up or down: ride) */
    world.add(g);
    const c = { id: nextId++, lane: L, s, v, conn: null, cs: 0, next: null, wait: 0, cleared: false, g, hl: (cg.zF - cg.zR) / 2, pace: look ? 0.9 : 0.78 + r() * 0.2, x: 0, z: 0, h: 0, stuck: 0, lockN: -1, halt: 0, car: null,
      ti, pi, ch: 0, free: false, off: 0, offT: 0, side: 0, ox: 0, oz: 0, uT: 0, mT: 0, blk: 0, dg: 0, dgT: 0, fl: 0, pat: 0, thru: 0, lost: 0, jam: 0, ax: 0, az: 0, gMin: 1e9, home: null, cop: null, cph: 0, gy: 0, gp: 0, gvy: 0, gvp: 0, gF: -1, gR: -1, kn: 0, kvx: 0, kvz: 0, kw: 0, kt: 0, gr: 0, gvr: 0, rl: null, rv: 0, wT: 0, aim: null, hT: 0, hN: 0 };   // ch and the rest: for a car that is after the player's car (the pursuit, further down); kn and the rest: for one that has been in a crash (further down still)
    c.seed = look && look.seed || hashStr('t' + c.id); c.car = FLEET.add({ type: CAR_TYPES[ti], color: CAR_COLORS[pi], g, src: c, seed: c.seed }); L.cars.push(c); cars.push(c); place(c, true);
    // one car in every twenty on the streets is a police car on patrol (free driving only): it drives as any other, its light bar dark. It stays a police car
    if (more) c.more = c.keep = true;
    if (PATROL && !look && !more) { let n = 0; for (const o of cars) if (o.patrol) n++; if (n < Math.round((cars.length - extra()) / 20)) { c.patrol = true; c.cop = copDress(c.g, cg, c.g, c.car); } }
    return c;
  }
  // Where a car on its way is, d meters on (or back, d < 0) along the way it is going: its lane, the turn it is in or about to take, and the lane after that.
  function along(c, d) {
    if (c.conn) { const u = c.cs + d; if (u < 0 && c.pl) return pointAt(c.pl.pts, c.pl.cum, c.pl.s1 + u); if (u <= c.conn.len) return pointAt(c.conn.pts, c.conn.cum, u); return pointAt(c.lane.pts, c.lane.cum, c.s + d); }
    const L = c.lane, u = c.s + d; if (u <= L.s1 || !c.next) return pointAt(L.pts, L.cum, u);
    const con = connector(L, c.next), cu = u - L.s1; if (cu <= con.len) return pointAt(con.pts, con.cum, cu); return pointAt(c.next.pts, c.next.cum, c.next.s0 + cu - con.len);
  }
  // A driver does not follow the painted line corner for corner: the car runs a little inside the kinks of the line, its nose points along the way it is going over the
  // next few meters, and it swings round at the rate a car can, not at once. (place: where its body is drawn and stands; dt: how long since the last time)
  function place(c, snap, dt = 1 / 60) {
    const p = along(c, 0), a = along(c, -1.4), b = along(c, 1.4), q = along(c, -2.6), e = along(c, 2.6);
    c.x = (a[0] + 2 * p[0] + b[0]) / 4; c.z = (a[1] + 2 * p[1] + b[1]) / 4;
    let th = Math.hypot(e[0] - q[0], e[1] - q[1]) > 0.5 ? Math.atan2(e[0] - q[0], e[1] - q[1]) : p[2] * D2R, dh = th - c.h; while (dh > Math.PI) dh -= 2 * Math.PI; while (dh < -Math.PI) dh += 2 * Math.PI;
    if (c.yw) dh += c.yw; c.h = snap ? th : c.h + dh * (1 - Math.exp(-dt * 9));      // (yw: how far its nose is turned out of the lane while it goes round something: goRound)
    if (c.off || c.ox || c.oz) { const hr = c.h; c.x += Math.cos(hr) * c.off + c.ox; c.z += -Math.sin(hr) * c.off + c.oz; }   // pulled out to pass, or still sliding across to its lane (the pursuit)
    c.g.position.set(c.x, 0, c.z); c.g.rotation.y = c.h; if (c.gp || c.gy || c.gr) { c.gy = c.gp = c.gvy = c.gvp = c.gr = c.gvr = 0; c.g.rotation.x = c.g.rotation.z = 0; } c.gF = -1;   // (on a lane it is on the street, level)
    if (LK.length) { c.g.rotation.x = c.g.rotation.z = 0; raise(c); }
  }
  function raise(c) {             // but on the road to another town it is as high as the road is there, and tipped as the road is
    const l = LINKS.on(LK, c.x, c.z, 6); if (!l) return; const K = l.q.L, m = K.g(l.s), a = c.h - K.h(l.s); c.g.position.y += K.y(l.s); c.g.rotation.x -= Math.atan(m * Math.cos(a)); c.g.rotation.z -= Math.atan(m * Math.sin(a));
  }
  function ride(c, dt) {          // a car off the lanes goes up and down the curbs it crosses: each axle stands on the street or on what lies over the curb, and the body is thrown about as it goes
    const f0 = Math.sin(c.h), f1 = Math.cos(c.h), a = c.hl * 0.62, hF = onRoad(c.x + f0 * a, c.z + f1 * a) ? 0 : CURB, hR = onRoad(c.x - f0 * a, c.z - f1 * a) ? 0 : CURB, h = Math.min(dt, 1 / 30), k = clamp(c.v / 12, 0, 1);
    if (c.gF < 0) { c.gF = hF; c.gR = hR; }
    if (hF !== c.gF) { const u = hF > c.gF ? 1 : -1; c.gF = hF; if (c.v > 0.5) { c.gvy += u * (0.4 + 0.8 * k); c.gvp -= u * (0.25 + 0.65 * k); c.v *= 1 - (u > 0 ? 0.11 : 0.035) * k; } }   // the front wheels meet the step: the nose is thrown up (or drops), and it costs speed
    if (hR !== c.gR) { const u = hR > c.gR ? 1 : -1; c.gR = hR; if (c.v > 0.5) { c.gvy += u * (0.4 + 0.8 * k); c.gvp += u * (0.25 + 0.65 * k); c.v *= 1 - (u > 0 ? 0.11 : 0.035) * k; } }   // then the rear
    const ty = (hF + hR) / 2, tp = -Math.atan2(hF - hR, 2 * a);
    c.gvy += ((ty - c.gy) * 230 - c.gvy * 9.5) * h; c.gy = clamp(c.gy + c.gvy * h, ty - 0.03, ty + (c.kn === 1 ? 0.35 : 0.11)); c.gvp += ((tp - c.gp) * 180 - c.gvp * 9) * h; c.gp = clamp(c.gp + c.gvp * h, c.kn === 1 ? -0.26 : -0.17, c.kn === 1 ? 0.26 : 0.17);   // (thrown by a crash, it bucks and rolls further than going over a curb)
    c.g.position.y = c.gy; c.g.rotation.x = c.gp;
    if (c.gr || c.gvr) { c.gvr += (-c.gr * 200 - c.gvr * 11) * h; c.gr = clamp(c.gr + c.gvr * h, c.kn === 1 ? -0.3 : -0.14, c.kn === 1 ? 0.3 : 0.14); if (Math.abs(c.gr) < 2e-4 && Math.abs(c.gvr) < 2e-3) c.gr = c.gvr = 0; c.g.rotation.z = c.gr; }   // (and from side to side, when a crash has rocked it)
    if (LK.length) { c.g.rotation.z = c.gr; raise(c); }
  }
  function settle(c, dt) { c.off += clamp(c.offT - c.off, -3.5 * dt, 3.5 * dt); if (c.ox || c.oz) { const k = Math.exp(-dt * 5); c.ox *= k; c.oz *= k; if (Math.abs(c.ox) + Math.abs(c.oz) < 0.02) c.ox = c.oz = 0; } }
  function remove(c) { unmark(c); if (c === flashing) { flash(null); if (hooks.gone) hooks.gone(c); } const i = c.lane.cars.indexOf(c); if (i >= 0) c.lane.cars.splice(i, 1); const k = cars.indexOf(c); if (k >= 0) cars.splice(k, 1); world.remove(c.g); FLEET.drop(c.car); if (c.lockN >= 0 && lock[c.lockN] && lock[c.lockN].id === c.id) lock[c.lockN] = null; }
  const turnV = con => con.tv || (con.tv = clamp(Math.sqrt(2.8 * con.len / Math.max(0.2, con.turn * D2R)), 3.8, 13));   // how fast a turn can be taken: a sideways pull of 2.8 m/s/s at its radius
  const idm = (v, v0, gap, dv) => { const a = 2.3, b = 3.2, sStar = 2.0 + Math.max(0, v * 1.25 + v * dv / (2 * Math.sqrt(a * b))); return a * (1 - Math.pow(v / Math.max(v0, 0.1), 4) - Math.pow(sStar / Math.max(gap, 0.25), 2)); };
  let busy = 1;                   // how busy the streets are: 1 is medium, less is lighter, more is rush hour (setBusy, further down)
  const seedable = L => { if (L.link) return !L.shut; const m = pointAt(L.pts, L.cum, L.len / 2); return !(L.len < 45 || (!L.next.length && !N[L.to].exit) || m[0] < D.bbox[0] - 120 || m[0] > D.bbox[2] + 120 || m[1] < D.bbox[1] - 120 || m[1] > D.bbox[3] + 120); };
  function seed(x0, z0, rad) { for (const L of lanes) { // the cars on the streets to begin with: none within rad of a point
    if (!seedable(L)) continue; const pack = Math.max(1, busy), few = Math.min(1, busy);   // busier than medium: closer together; lighter: fewer of the places taken
    for (let s = L.s0 + 12 + r() * 60 / pack; s < L.s1 - 25; s += (55 + r() * 90) / pack) if (r() < (L.major ? 0.7 : 0.35) * few && Math.hypot(pointAt(L.pts, L.cum, s)[0] - x0, pointAt(L.pts, L.cum, s)[1] - z0) > rad) spawn(L, s, L.speed * 0.7);
  } }
  seed(START.x, START.z, 25);
  const away = cars.filter(c => c.lane.link).length;      // (how many of them are on the roads to other towns)
  const MEDIUM = (INFO.cars || clamp(cars.length - away, 20, 48)) + away, keepFor = f => TEST.cars !== undefined ? TEST.cars : Math.min(150, Math.round(MEDIUM * f)),   /* (never more than 150 cars in one town, for the sake of the frame rate) */ stat = { in: 0, out: 0, jam: 0 };   // stat: cars that have driven on, driven off, and been taken off after standing too long
  let KEEP = keepFor(1);          /* as cars drive off the map others drive on: at medium, about as many as the streets started with */
  // The roads to the next towns have traffic of their own on top of all that (c.more): about SPACE meters from one car to the next each way, unevenly. Where there are too few out there one more is put in, always where the camera cannot see it, so that a road
  // is full before the player comes to it and stays so. In town they drive like any other, and are taken away as soon as nobody can see them: the streets are no fuller for it. The police of a chase are not picked from among them (keep, comes)
  const SPACE = f => f < 1 ? 160 : f > 1 ? 60 : 90, roads = lanes.filter(L => L.link);      // light, rush hour, medium
  function extra() { let n = 0; if (LK.length) for (const c of cars) if (c.more) n++; return n; }      // how many of them there are
  const hidden = (x, z, h) => Math.hypot(x - P.x, z - P.z) > 100 && [0, 14, -14].every(e => unseen(x + Math.sin(h * D2R) * e, z + Math.cos(h * D2R) * e, h));      // (100 m: nor to be seen on the little map; 14: nor a moment later)
  function fill(L, at) {          // one more car on this lane, if there is a place for it -> whether there was. at: [x, z, r]: no nearer to this point than that, and no matter who sees it (a fresh start)
    const G = SPACE(busy); if (L.shut || L.cars.length > L.len / G) return false;
    for (let i = 0; i < 8; i++) {
      const s = 1 + r2() * (L.s1 - (L.jam ? 200 : 9)), v = L.speed * 0.85, a = Math.max(0, s - 2 * G), b = Math.min(L.s1, s + 2 * G); if (L.cars.filter(c => c.s > a && c.s < b).length + 0.5 > (b - a) / G) continue;
      if (L.cars.some(c => c.s > s ? c.s - s < Math.max(0.35 * G, 22 + (v * v - c.v * c.v) / 6) : s - c.s < Math.max(0.35 * G, 22 + (c.v * c.v - v * v) / 6))) continue;      // (room enough to the one in front to slow down for it, and to the one behind)
      const p = pointAt(L.pts, L.cum, s); if (at ? Math.hypot(p[0] - at[0], p[1] - at[1]) < at[2] : !hidden(p[0], p[1], p[2])) continue; spawn(L, s, v, null, true); return true;
    }
    return false;
  }
  function stock(at) { if (KEEP) for (const L of roads) for (let i = 0; i < 40 && fill(L, at); i++); }
  function clean() {              // one of them that is left over, once nobody can see it: in the streets of a town; standing in a line on the way into one, or about to, with two of them waiting there already; or one too many on a road (the traffic has been set to lighter)
    for (const L of roads) L.jam = !L.out && L.next[0].cars.filter(c => c.v < 4).length > 1;
    for (const c of cars) if (c.more && !c.ch && !c.free && !c.kn && c !== flashing) {
      const L = c.lane; if (L.link && (c.conn || !(c.stuck > 3 || (L.jam && c.s > L.s1 - 200) || L.cars.length > 1.35 * L.len / SPACE(busy) + 2))) continue; if (hidden(c.x, c.z, c.h / D2R)) { remove(c); return; }
    }
  }
  // The player on foot (86_foot.js), as a driver sees them: somebody in the road, or about to be where the car is going, or stepping onto a crossing
  const WALKER = { on: false, x: 0, z: 0, vx: 0, vz: 0, road: false, way: null, t: 0, idle: 0 };      // idle: how long they have been standing there (a car that has waited a while for somebody who does not go drives on: wGo); way: the crossing they are on, or at the end of and facing over: { a, b: its ends, u: how far along it they are, sig }
  function lookOut(dt) {           // once a step
    const W = WALKER; W.on = AFOOT && !TEST.nogate && !FOOT.above() && !FOOT.riding(); if (!W.on) return; W.x = P.x; W.z = P.z; const v = FOOT.ME.real; W.vx = Math.sin(P.h) * v; W.vz = Math.cos(P.h) * v; W.road = onRoad(P.x, P.z); if ((W.t -= dt) <= 0) { W.t = 0.15; W.way = PEDS.crossing(P.x, P.z, P.h, v); } W.idle = W.way && v < 0.3 ? W.idle + dt : 0;
  }
  // how far ahead of its middle, along the way it is going, the driver of c wants to stand for them (1e9: they are in nobody's way)
  function giveWay(c, sees) {
    const W = WALKER; if (Math.abs(W.x - c.x) > 48 || Math.abs(W.z - c.z) > 48) return 1e9; if (!W.idle) c.wGo = false; const w = W.way && !W.way.sig && !c.wGo && W.idle < 9 ? W.way : null; if (!w && !W.road) return 1e9;
    let stop = 1e9, best = 1e9, q = null, d0 = 0, x0 = c.x, z0 = c.z, over = -1, u = 0; const wx = w ? w.b[0] - w.a[0] : 0, wz = w ? w.b[1] - w.a[1] : 0;
    for (let d = 1.5; d < sees + 6; d += 2.2) {      // along its lane, round the bends of it: where it passes them, and where it goes over their crossing
      const p = along(c, d), m = Math.hypot(W.x - p[0], W.z - p[1]); if (m < best) { best = m; q = p; d0 = d; }
      if (w && over < 0) { const ex = p[0] - x0, ez = p[1] - z0, n = ex * wz - ez * wx; if (Math.abs(n) > 1e-4) { const ax = w.a[0] - x0, az = w.a[1] - z0, k = (ax * wz - az * wx) / n, v = (ax * ez - az * ex) / n; if (k >= 0 && k <= 1 && v > -0.05 && v < 1.05) { over = d - (d > 1.6 ? 2.2 : 1.5) * (1 - k); u = v; } } } x0 = p[0]; z0 = p[1];
    }
    if (W.road && q) {            // in its way, or there by the time it is
      const h = q[2] * D2R, s = Math.sin(h), k = Math.cos(h), ex = W.x - q[0], ez = W.z - q[1], fd = d0 + ex * s + ez * k, lat = ex * k - ez * s - (c.by && fd > 4 ? c.offT : c.off), lv = W.vx * k - W.vz * s, at = lat + lv * Math.min(2.4, fd / Math.max(c.v, 2.5)); if (fd > 0 && fd < sees && (Math.abs(lat) < 1.75 || Math.abs(at) < 1.5 || lat * at < 0)) stop = fd - 1.9;
    }
    if (over > c.hl + 0.5) {      // on a crossing with no signals, or about to go over it (not if they only stand there): it stops short of the lines, if it still can. gone: how far they still have to go to get to where it crosses their way: less than nothing, they are past
      const gone = (u - w.u) * Math.hypot(wx, wz) * w.dir, room = over - 1.7 - c.hl; if (gone > -1.9 && (gone < 7.5 || gone / 1.6 < over / Math.max(c.v, 3) + 1.5) && room > 0 && c.v * c.v / (2 * room) < (W.road ? 6 : 3.4)) stop = Math.min(stop, over - 1.7);
    } return stop;
  }
  // A car the player has got out of and left standing in the lane (blocks): the traffic behind it waits until there is room, then pulls out and goes round it. off: how far a car has moved over to the right of its line (to the left: less than nothing).
  // Where it stands is reckoned by the lane at that place, not from the coming car straight ahead: streets bend
  const WHERE = new WeakMap(); function whereOn(o, L) {      // -> how far along the lane it stands (s), how far to the right of its line (l), and the lane's own point and heading there; null: nowhere near it
    let m = WHERE.get(o); if (!m) WHERE.set(o, m = new Map()); let w = m.get(L); if (w === undefined) { const [s, d] = project(L, o.x, o.z); w = null; if (d < 5) { const p = pointAt(L.pts, L.cum, s), h = p[2] * D2R, f0 = Math.sin(h), f1 = Math.cos(h); w = { s, l: (o.x - p[0]) * f1 - (o.z - p[1]) * f0, x: p[0], z: p[1], f0, f1 }; } m.set(L, w); } return w;
  }
  function ahead(c, L, o) {        // how far on along its way it stands, and how far to the right of that -> AH.d, AH.l: whether it is on the way at all
    let w = whereOn(o, L); if (w && w.s > c.s - 9) { AH.d = w.s - c.s; AH.l = w.l; return true; } if (!c.next) return false; w = whereOn(o, c.next); if (!w || w.s < c.next.s0 - 2) return false; AH.d = (c.conn ? c.conn.len - c.cs : L.s1 - c.s + connector(L, c.next).len) + w.s - c.next.s0; AH.l = w.l; return true;
  }
  const AH = { d: 0, l: 0 }; function goRound(c, L, dt) {
    let b = c.by && blocks.includes(c.by) ? c.by : null; if (c.by && !(b && !c.conn && ahead(c, L, b) && AH.d > -(c.hl + 3.4) && AH.d < 60)) { c.by = null; c.offT = 0; b = null; }
    if (!b && !c.conn) for (const o of blocks) { const w = o.car && whereOn(o, L); if (!w || w.s - c.s < 4 || w.s - c.s > 34 || Math.abs(w.l) > 2.4 || w.s > L.s1 + 2) continue; const to = w.l - 2.45; if (roomFor(c, L, w, o, w.s - c.s, to)) { c.by = o; c.offT = to; break; } }
    if (c.by || Math.abs(c.off) > 0.01) { const r = Math.min(2, (c.v < 3 ? 0.85 : 0.42) * c.v), was = c.off; c.off += clamp(c.offT - c.off, -r * dt, r * dt); c.yw = c.v > 0.3 ? Math.atan2((c.off - was) / dt, Math.max(c.v, 1.5)) : 0; } else if (c.off) c.off = c.yw = 0; return c.by;
  }
  function roomFor(c, L, w, o, d, to) {      // is the street wide enough beside it, and nobody coming. (All of it by the lane where the car stands: w)
    for (const q of [-7, -3, 0, 3, 7]) { if (w.s + q < c.s + c.hl) continue; const p = pointAt(L.pts, L.cum, clamp(w.s + q, 0, L.len)), h = p[2] * D2R, k = to - 1.05; if (!onRoad(p[0] + Math.cos(h) * k, p[1] - Math.sin(h) * k)) return false; }
    const at = (x, z) => { AH.d = (x - w.x) * w.f0 + (z - w.z) * w.f1; AH.l = (x - w.x) * w.f1 - (z - w.z) * w.f0; }; for (const q of blocks) if (q !== o) { at(q.x, q.z); if (AH.d > -d && AH.d < 9 && Math.abs(AH.l - to) < 2.3) return false; }
    if (WALKER.on) { at(WALKER.x, WALKER.z); if (AH.d > -d && AH.d < 10 && Math.abs(AH.l - to) < 1.8) return false; }
    const T = (d + 15) / clamp(0.6 * c.v, 3, 4.5); for (const q of cars) { if (q === c || (q.lane === L && q.s < c.s && !q.conn)) continue; at(q.x, q.z); const v = q.v * (Math.sin(q.h) * w.f0 + Math.cos(q.h) * w.f1);
      if (L.opp && (q.lane === L.opp || q.next === L.opp) && AH.d > -4 && Math.hypot(q.x - o.x, q.z - o.z) < 20 + T * Math.max(q.v, q.lane === L.opp ? 0 : 5)) return false;
      if (Math.abs(AH.l - to) > 2.3 || AH.d < -d - 7) continue; if (AH.d < -d ? v > c.v : AH.d < 11 - Math.min(0, v) * T) return false; } return true;
  }
  function update(dt, t) {
    spawnT -= dt; frOk = false; lookOut(dt); const high = AFOOT && (WALKER.on || FOOT.above() || FOOT.riding()), pass = blocks.length > 0 && !TEST.nogate;      // (high: the player is on foot, so there is no car where they are: what the drivers do about them is in giveWay)
    if (spawnT <= 0 && cars.length - extra() < KEEP && entries.length) { spawnT = (0.7 + r()) / Math.max(1, busy); const L = entries[Math.floor(r() * entries.length)]; if (!L.shut && !L.cars.some(c => c.s < 22) && !(LINKS.me && inPic(L))) { spawn(L, 1, L.speed * 0.8); stat.in++; } }      // (while the player is out on a road between towns, nobody starts at the far end of it, or at the edge of the town ahead, where that is in the picture and not a long way off)
    if (roads.length && KEEP && (roadT -= dt) < 0) { roadT = 0.12; for (const L of roads) fill(L); clean(); }
    if (shifting) shift(dt); if (idle || !PATROL) stripUnseen(dt);   // (and in a Manhunt or a Pursuit the police cars on patrol, once out of sight)
    for (const k in lock) if (lock[k] && t - lock[k].t > 14) lock[k] = null;
    if (CH.n) chaseTick(dt, t);
    all = loose.length ? cars.concat(loose) : cars; if (loose.length) looseTick(dt);
    for (let i = cars.length - 1; i >= 0; i--) {
      const c = cars[i]; if (c.kn) { if (crashed(c, dt)) shown(c); continue; }                                    // in a crash, or getting over one (further down)
      if (c.ch) { if (c.free) chFree(c, dt, t); else chLane(c, dt, t); shown(c); continue; }   // after the player's car: driven by the pursuit's own rules (further down)
      if (c.free) { if (goHome(c, dt)) shown(c); continue; }                                                     // left off the lanes when a pursuit ended: on its way back to them
      const L = c.lane; let v0 = L.speed * c.pace, acc = 1e9; const front = c.s + c.hl; if (L.link) v0 = Math.min(v0, Math.sqrt(125 + 2.4 * (L.s1 - c.s)));      // (off the gas in good time before the next town)
      if (!c.next) c.next = c === flashing || c.keep ? staying(L) : pickNext(L);   // (picked while it is still in the turn before, so that it can slow in good time for the next one)
      const con = c.next && !c.conn ? connector(L, c.next) : null;
      if (c.conn && c.conn.turn > 12) v0 = Math.min(v0, turnV(c.conn) + 2.4 * clamp(c.cs / c.conn.len * 2 - 1, 0, 1));   // (through the turn at the speed it allows, picking up again as it straightens)
      let tb = 0; const cn = c.next ? connector(L, c.next) : null; if (cn && cn.turn > 12) { const vt = turnV(cn), d = Math.max(0.5, L.s1 - c.s - c.hl * 0.5); if (c.v > vt) { const need = (c.v * c.v - vt * vt) / (2 * d); if (need > 0.9) tb = -Math.min(4, need * 1.15); } }   // a turn ahead: it slows for it gently, beginning as soon as that would take more than a light touch of the brakes
      const obstacle = (gap, dv = c.v) => { acc = Math.min(acc, idm(c.v, v0, gap, dv)); };
      obstacle(1e8, 0); if (tb) acc = Math.min(acc, tb);
      // car ahead in this lane, or the last car in the lane we are heading for
      let lead = null; for (const o of L.cars) if (o !== c && o.s > c.s && (!lead || o.s < lead.s) && !(o.ch && Math.abs(o.off) > 1.5)) lead = o;   // (not a car in a pursuit that has pulled out to pass)
      if (lead) obstacle(lead.s - c.s - lead.hl - c.hl, c.v - lead.v);
      else if (!c.conn && c.next) { let l2 = null; for (const o of c.next.cars) if (!l2 || o.s < l2.s) l2 = o; if (l2) obstacle((L.s1 - c.s) + con.len + (l2.s - c.next.s0) - l2.hl - c.hl, c.v - l2.v); }
      if (!c.conn) {
        // stop signs, signals, and waiting for the junction to clear
        if (L.stop !== null && !c.cleared && c.s < L.stop + 1) {
          const gap = L.stop - front; obstacle(gap + 0.6);
          if (c.v < 0.3 && gap < 2.5) { c.wait += dt; if (c.wait > 1.2 && junctionFree(c, L)) c.cleared = true; }
        }
        if (L.sig && c.s < L.sig.s + 1) { const st = sigState(L.sig.si, L.sig.grp, t), gap = L.sig.s - front; if (st === 'R' || (st === 'Y' && gap > c.v * 1.1)) obstacle(gap + 0.6); }
        if (N[L.to].j && c.next) {
          const d = L.s1 - front, lk = lock[L.to]; let full = false;   // full: the street on the far side has no room for this car yet, so it waits short of the junction and does not stand in it
          if (!(lk && lk.id === c.id)) { let l2 = null; for (const o of c.next.cars) if (!l2 || o.s < l2.s) l2 = o; full = !!l2 && l2.v < 2 && (l2.s - c.next.s0) - l2.hl < 2 * c.hl + 2; }
          if ((lk && lk.id !== c.id) || full) obstacle(d + 0.4);
          else if (d < 3 && (L.stop === null || c.cleared) && !(L.sig && sigState(L.sig.si, L.sig.grp, t) === 'R')) { lock[L.to] = { id: c.id, t }; c.lockN = L.to; }
        }
        if (!c.next && !N[L.to].exit) obstacle(L.s1 - front + 3);
      }
      // anything else in the way: the player's car, people crossing, cars from other lanes
      const f = [Math.sin(c.h), Math.cos(c.h)], look = c.v * 1.6 + 7;
      const probe = (ox, oz, rad, ov) => { const dx = ox - c.x, dz = oz - c.z, fd = dx * f[0] + dz * f[1]; if (fd <= 0 || fd > look + rad) return; const lat = Math.abs(dx * f[1] - dz * f[0]); if (lat < 1.25 + rad * 0.7) obstacle(fd - c.hl - rad - 0.8, c.v - ov); };
      if (!high) probe(P.x, P.z, 1.9, Math.max(0, P.v * (Math.sin(P.h) * f[0] + Math.cos(P.h) * f[1])));
      for (const p of PEDS.list) if (p.road) probe(p.x, p.z, 0.6, 0);
      for (const o of loose) probe(o.x, o.z, 1.6, 0);   // (a parked car that has been shoved into the road)
      const by = pass || (c.off && !TEST.nogate) ? goRound(c, L, dt) : null; for (const o of blocks) {      // (and a car the player has got out of and left standing: 86_foot.js)
        if (!pass || !o.car) { probe(o.x, o.z, 1.6, 0); continue; } if (!ahead(c, L, o) || AH.d < 0) continue; const gap = AH.d - c.hl, left = Math.abs(c.offT - c.off);
        if (o !== by) { if (Math.abs(AH.l - c.off) < 2.35) obstacle(gap - 3.4); } else { if (left > 0.25) { v0 = Math.min(v0, 3.5 + 0.2 * Math.max(0, gap)); if (left / (c.v < 3 ? 0.85 : 0.42) > gap - 2.1) obstacle(gap - 2.4); } else v0 = Math.min(v0, 7); obstacle(1e8, 0); }
      }
      if (pass && L.opp && !c.conn) for (const o of L.opp.cars) {      // one that comes the other way round such a car has the street to itself until it is back in its own lane; and it does not begin while somebody is coming
        if (o !== c && (o.by || o.off < -0.5)) { const d = Math.min(o.by && ahead(c, L, o.by) ? AH.d - 11 : 1e9, (o.x - c.x) * f[0] + (o.z - c.z) * f[1] - o.hl - 3 + Math.min(0, o.off) * Math.max(o.v, 3) / 2); if (d > -3 && d < look + 14) obstacle(Math.max(0.3, d - c.hl), c.v); }
        else if (by && ahead(c, L, by) && AH.d > 4.5) { const d = (o.x - c.x) * f[0] + (o.z - c.z) * f[1]; if (d > 0 && d < 24 && Math.abs((o.x - c.x) * f[1] - (o.z - c.z) * f[0] + c.off - c.offT) < 1.9) obstacle(d - c.hl - o.hl - 1.5, c.v + o.v); }
      }
      if (pass && !by && AFOOT) { const shut = c.v < 0.3 && blocks.some(o => o.car && ahead(c, L, o) && AH.d > 0 && AH.d < 9 && Math.abs(AH.l) < 2.4); c.wB = shut ? (c.wB || 0) + dt : 0; if (c.wB > 5) FOOT.honk(c); }      // (somebody has left a car right there, and there is no way round it)
      if (WALKER.on) { const s = giveWay(c, look + 4); if (s < 1e9) { obstacle(s - c.hl); c.wP = c.v < 0.4 ? (c.wP || 0) + dt : 0; if (c.wP > 3.5 && WALKER.road) FOOT.honk(c); if (c.wP > 3 && WALKER.idle > 2.5) c.wGo = true; } else c.wP = 0; } else if (c.wP) c.wP = 0;
      for (const o of cars) if (o !== c && Math.abs(o.x - c.x) < 30 && Math.abs(o.z - c.z) < 30 && (o.free || (o.lane !== L && (o.conn || (c.conn && o.v > 0.5))))) probe(o.x, o.z, 1.6, 0);   // (free: a car in a pursuit that has left the lanes. A car in a junction does not stop for one standing in its own lane at the edge of it: that one is waiting for it, and in busy traffic the two would wait for each other)
      { const want = clamp(acc, -8, 2.4); c.ac = c.ac || 0; c.ac = want < -3.5 && want < c.ac ? want : c.ac + clamp(want - c.ac, -14 * dt, 3.5 * dt); if (c.v <= 0 && c.ac < 0) c.ac = Math.max(c.ac, -0.5); }   // the driver eases onto the pedals and off them again (a sudden need to stop is met at once)
      c.v = Math.max(0, c.v + c.ac * dt); if (c.halt > 0) { c.halt -= dt; c.v = 0; c.ac = 0; }   // a car that has just been run into stays where it stopped for a while
      if (c.v > 0.3 && Math.abs(P.x - c.x) < 9 && Math.abs(P.z - c.z) < 9 && meet(c, c.x + f[0] * c.v * dt, c.z + f[1] * c.v * dt, dt) === 2) { shown(c); continue; }   // it could not stop for the player's car (which cut in on it): a crash; or, at a crawl, it goes no faster than the car it has come up against (meet)
      const ds = c.v * dt;
      c.stuck = c.v < 0.15 && c.halt <= 0 ? c.stuck + dt : 0;
      if (c.conn) { c.cs += ds; c.s += ds; if (c.cs >= c.conn.len) { c.conn = null; c.s = Math.max(c.s, c.lane.s0); if (c.lockN >= 0 && lock[c.lockN] && lock[c.lockN].id === c.id) lock[c.lockN] = null; c.lockN = -1; } }
      else {
        c.s += ds;
        if (c.s >= L.s1) {
          if (!c.next) { remove(c); stat.out++; continue; }
          const k = L.cars.indexOf(c); if (k >= 0) L.cars.splice(k, 1);
          c.conn = con || connector(L, c.next); c.pl = L; c.cs = c.s - L.s1; c.lane = c.next; c.s = c.lane.s0 - (c.conn.len - c.cs); c.lane.cars.push(c); c.next = null; c.cleared = false; c.wait = 0;
        }
      }
      if (c.stuck > 40 && c !== flashing && !c.keep && (c.stuck > 100 || (Math.floor(c.stuck * 2) !== Math.floor((c.stuck - dt) * 2) && !seen(c.x, c.z, c.h / D2R)))) { remove(c); stat.jam++; continue; }   // a car that has stood for most of a minute is taken off the street, once the camera is not on it
      if (c.ox || c.oz || (c.off && TEST.nogate)) settle(c, dt);
      place(c, false, dt);
      for (const o of [-1.3, 0, 1.3]) DYN.push({ x: c.x + f[0] * o, z: c.z + f[1] * o, r: 1.0, v: c.v, car: c });
    }
  }
  // =====================================================================================
  // Pursuit (86_chase.js): cars that come after the player's car. Far off they keep to the lanes, but take whichever turn gets
  // them there soonest, run the signals, pull out past slower traffic and turn round in the road when that is quicker. Close by,
  // or when the car has left the streets for a car park, they leave the lanes and drive at it over any ground a car can drive on.
  // =====================================================================================
  const CH = { n: 0, hold: false, heat: 1, cap: 0, tail: Infinity, fT: 0, cell: -1, now: 0, wr: 60, wn: 0, did: { free: 0, lane: 0, turn: 0, moved: 0, thru: 0 } }, TUNE = Object.assign({ vb: 10.5, vs: 0.06, vm: 20, fk: 0.85, fa: 2.5, fmin: 9, fmax: 17, yaw: 5, lead: 0 }, TEST.ch || {});   // n: how many cars are after it; hold: they stop where they are (it has been caught); heat: how hard they drive; cap: the most they can do, m/s, whatever the car they are after can (0: no such limit. Grand Thief Auto VII sets one for each wanted star, so that a faster car is worth having); tail: how far the car is from the nearest lane, over open ground
  const T = new Float64Array(lanes.length), EE = new Float64Array(lanes.length), seenL = new Uint8Array(lanes.length);
  function project(L, x, z) {     // the nearest point of a lane's line to a point -> [how far along the lane, how far off it]
    let bd = 1e18, bs = 0; const p = L.pts, cu = L.cum;
    for (let i = 0; i + 1 < p.length; i++) { const ax = p[i][0], az = p[i][1], bx = p[i + 1][0] - ax, bz = p[i + 1][1] - az, l2 = bx * bx + bz * bz || 1, u = clamp(((x - ax) * bx + (z - az) * bz) / l2, 0, 1), dx = ax + bx * u - x, dz = az + bz * u - z, d = dx * dx + dz * dz; if (d < bd) { bd = d; bs = cu[i] + Math.sqrt(l2) * u; } }
    return [bs, Math.sqrt(bd)];
  }
  function nearOn(L, x, z, a, b) {   // the nearest point of the part of a lane that cars drive along (not the first a meters past the junction it leaves, nor the last b before the next) -> [how far along, how far off], or null if there is no such part
    const lo = L.s0 + a, hi = L.s1 - b; if (lo > hi) return null; const q = project(L, x, z); if (q[0] >= lo && q[0] <= hi) return q;
    const s = q[0] < lo ? lo : hi, p = pointAt(L.pts, L.cum, s); return [s, Math.hypot(p[0] - x, p[1] - z)];
  }
  function laneField() {          // how far it is to the player's car from the start of each lane (T) and from its end (EE): along the lanes, then off them at the best point and over open ground
    // (the open ground has to have been looked up first: flood). For each lane within reach, sp is the point along it from which the rest of the way over open ground is
    // shortest in all, and pd is how far that is. Lanes right beside the car also note how far along (ps) and to which side (pl) it is.
    T.fill(Infinity); seenL.fill(0); let tl = Infinity;
    for (const L of lanes) {
      L.tg = false; L.near = false; L.seed = Infinity; const b = L.bb; if (P.x < b[0] - 250 || P.x > b[2] + 250 || P.z < b[1] - 250 || P.z > b[3] + 250) continue;
      for (let s = L.s0, last = false; !last; s += 8) { if (s >= L.s1) { s = L.s1; last = true; } const p = pointAt(L.pts, L.cum, s), g = gAt(p[0], p[1]); if (g === Infinity) continue; if (g < tl) tl = g; const w = (s - L.s0) + g * 2 + 8; if (w < L.seed) { L.seed = w; L.sp = s; L.pd = g * 2 + 8; } }   // (ground off the lanes counts double: they keep to the streets unless the short cut is a good one)
      if (L.seed < Infinity) T[L.idx] = L.seed;
      if (P.x > b[0] - 8 && P.x < b[2] + 8 && P.z > b[1] - 8 && P.z < b[3] + 8) { const q = project(L, P.x, P.z); if (q[1] < 8) { const p = pointAt(L.pts, L.cum, q[0]), hr = p[2] * D2R; L.near = true; L.ps = q[0]; L.pl = (P.x - p[0]) * Math.cos(hr) - (P.z - p[1]) * Math.sin(hr); } }
    }
    CH.tail = tl;
    for (;;) { let u = -1, bu = Infinity; for (let i = 0; i < T.length; i++) if (!seenL[i] && T[i] < bu) { bu = T[i]; u = i; } if (u < 0) break; seenL[u] = 1; const M = lanes[u]; for (const K of M.prev) { const w = (K.s1 - K.s0) + connector(K, M).len + bu; if (w < T[K.idx]) T[K.idx] = w; } }
    for (const L of lanes) { let b = Infinity; for (const M of L.next) { const w = connector(L, M).len + T[M.idx]; if (w < b) b = w; } EE[L.idx] = b; L.tg = L.seed < Infinity && L.seed <= T[L.idx] + 0.01; }   // tg: from this lane the best thing is to leave it at sp
  }
  // ---- open ground, in 1 m squares: where the middle of a car can be, and how far each square is from the player's car
  // (GX, GZ: where the squares begin. They cover the map, gw0 by gh0 of them from gi0, gk0 on, and the roads to the next towns with it)
  const G = 1, RING = 0.9, gw0 = Math.ceil(MASK.w / MASK.s / G), gh0 = Math.ceil(MASK.h / MASK.s / G), BB = [MASK.x0, MASK.z0, MASK.x0 + gw0, MASK.z0 + gh0]; for (const q of LK) for (let i = 0; i < 2; i++) { BB[i] = Math.min(BB[i], BB[i] - Math.ceil(BB[i] - q.box[i])); BB[i + 2] = Math.max(BB[i + 2], BB[i + 2] + Math.ceil(q.box[i + 2] - BB[i + 2])); }
  const GX = BB[0], GZ = BB[1], gi0 = Math.round(MASK.x0 - GX), gk0 = Math.round(MASK.z0 - GZ), gw = Math.round(BB[2] - GX), gh = Math.round(BB[3] - GZ), wide = new Uint8Array(gw * gh), tight = new Uint8Array(gw * gh), gd = new Uint16Array(gw * gh), FARG = 65535, STEP = 10, DIAG = 14, LIM = 2400, DI = [1, -1, 0, 0, 1, 1, -1, -1], DK = [0, 0, 1, -1, 1, -1, 1, -1], BK = [];
  let gridMade = false, open = wide;   // wide: squares with room all round, which is where the cars keep to. tight: any square of road with nothing standing on it. That one is only used
  // when the player's car has got in somewhere the wide squares do not lead (a gap it can just squeeze through): wherever it can go, they can follow
  function makeGrid() {           // made behind the loading screen (74_towns.js), or the first time a pursuit comes to this town
    gridMade = true; const off = [0, 1, 2, 3, 4, 5, 6, 7].map(a => [Math.sin(a * 0.7854) * RING, Math.cos(a * 0.7854) * RING]);
    const look = (i, k) => { const x = GX + (i + 0.5) * G, z = GZ + (k + 0.5) * G; let ok = onGround(x, z); tight[k * gw + i] = ok ? 1 : 0; for (let a = 0; ok && a < 8; a++) ok = onGround(x + off[a][0], z + off[a][1]); /* (police cars go over curbs too: all ground counts, not only the streets) */ wide[k * gw + i] = ok ? 1 : 0; };
    // the squares on and close beside the roads out of town
    const by = new Uint8Array(gw * gh), road = [], p = {}; for (const q of LK) for (let s = -3; s <= q.L.S + 3; s += 0.5) for (let d = -q.L.el(s) - 3.5, e = q.L.er(s) + 3.5; d <= e; d += 0.5) { q.L.at(s, d, p); const i = Math.floor(p.x + q.ox - GX), k = Math.floor(p.z + q.oz - GZ), c = k * gw + i; if (i >= 0 && k >= 0 && i < gw && k < gh && !by[c]) { by[c] = 1; road.push(c); } }
    // Away from them the map of the ground can be asked directly: which of its dots a square and the eight places round it come to (-1: off the map), across and along
    const dots = (n, n0, at0, m0, m, j) => [0].concat(off.map(o => o[j])).map((o, a) => Int32Array.from({ length: n }, (_, i) => { const x = at0 + (n0 + i + 0.5) * G, d = Math.floor(((a ? x + o : x) - m0) * MASK.s); return d >= 0 && d < m ? d : -1; }));
    const DX = dots(gw0, gi0, GX, MASK.x0, MASK.w, 0), DZ = dots(gh0, gk0, GZ, MASK.z0, MASK.h, 1), W = MASK.w;
    for (let k = 0; k < gh0; k++) for (let i = 0, o = (gk0 + k) * gw + gi0; i < gw0; i++, o++) {
      if (by[o]) { look(gi0 + i, gk0 + k); continue; } let ok = true; for (let a = 0; ok && a < 9; a++) { const d = DX[a][i], e = DZ[a][k]; ok = d >= 0 && e >= 0 && GROUND[e * W + d] > 127; if (!a) tight[o] = ok ? 1 : 0; } wide[o] = ok ? 1 : 0;
    }
    for (const c of road) { const i = c % gw, k = (c - i) / gw; if ((i < gi0 || k < gk0 || i >= gi0 + gw0 || k >= gk0 + gh0) && LINKS.on(LK, GX + i + 0.5, GZ + k + 0.5, 0)) look(i, k); }      // (out past the edge of the map: every square with its middle on one)
    for (const o of OBST) { if (o.soft) continue; const rr = o.r + RING, i0 = Math.floor((o.x - rr - GX) / G), i1 = Math.floor((o.x + rr - GX) / G), k0 = Math.floor((o.z - rr - GZ) / G), k1 = Math.floor((o.z + rr - GZ) / G); for (let k = Math.max(0, k0); k <= Math.min(gh - 1, k1); k++) for (let i = Math.max(0, i0); i <= Math.min(gw - 1, i1); i++) { const d = Math.hypot(GX + (i + 0.5) * G - o.x, GZ + (k + 0.5) * G - o.z); if (d < rr) wide[k * gw + i] = 0; if (d < o.r + 0.7) tight[k * gw + i] = 0; } }
  }
  const cellOf = (x, z) => { const i = Math.floor((x - GX) / G), k = Math.floor((z - GZ) / G); return i < 0 || k < 0 || i >= gw || k >= gh ? -1 : k * gw + i; };
  function flood(grid) {          // distances are in tenths of a metre, out to 240 m; squares farther off (or cut off) keep FARG
    open = grid; gd.fill(FARG); const i0 = Math.floor((P.x - GX) / G), k0 = Math.floor((P.z - GZ) / G); let c0 = -1, bd = 1e9;
    for (let dk = -6; dk <= 6; dk++) for (let di = -6; di <= 6; di++) { const i = i0 + di, k = k0 + dk; if (i < 0 || k < 0 || i >= gw || k >= gh || !open[k * gw + i]) continue; const d = Math.hypot(GX + (i + 0.5) * G - P.x, GZ + (k + 0.5) * G - P.z); if (d < bd) { bd = d; c0 = k * gw + i; } }
    CH.cell = c0; if (c0 < 0) return;
    gd[c0] = 0; (BK[0] || (BK[0] = [])).push(c0); let d = 0, top = 0;
    while (d <= top) {
      const b = BK[d];
      if (b && b.length) {
        for (let q = 0; q < b.length; q++) {
          const c = b[q]; if (gd[c] !== d) continue; const i = c % gw, k = (c - i) / gw;
          for (let n = 0; n < 8; n++) { const ii = i + DI[n], kk = k + DK[n]; if (ii < 0 || kk < 0 || ii >= gw || kk >= gh) continue; const m = kk * gw + ii; if (!open[m]) continue; const diag = n > 3; if (diag && !(open[k * gw + ii] && open[kk * gw + i])) continue; const nd = d + (diag ? DIAG : STEP); if (nd < gd[m] && nd <= LIM) { gd[m] = nd; (BK[nd] || (BK[nd] = [])).push(m); if (nd > top) top = nd; } }
        }
        b.length = 0;
      }
      d++;
    }
  }
  function gAt(x, z) {            // meters to the player's car over open ground from here (Infinity: too far, or no way)
    const i = Math.floor((x - GX) / G), k = Math.floor((z - GZ) / G); if (i < 1 || k < 1 || i >= gw - 1 || k >= gh - 1) return Infinity; let v = gd[k * gw + i];
    if (v === FARG) { if (i < 2 || k < 2 || i >= gw - 2 || k >= gh - 2) return Infinity; for (let dk = -2; dk <= 2; dk++) for (let di = -2; di <= 2; di++) { const w = gd[(k + dk) * gw + i + di]; if (w < v) v = w; } if (v === FARG) return Infinity; v += 2 * STEP; }
    return v / 10;
  }
  function clearLine(x0, z0, x1, z1, grid = open) {   // is there a clear run from one point to another? (the first and last 2 m are not looked at: the cars themselves stand there)
    const dx = x1 - x0, dz = z1 - z0, len = Math.hypot(dx, dz); for (let s = 2; s < len - 2; s += 1) { const k = cellOf(x0 + dx * s / len, z0 + dz * s / len); if (k < 0 || !grid[k]) return false; } return true;
  }
  // ---- the way back to the street, for the cars a pursuit leaves standing on a lawn or in a square: how many squares each open square is from the nearest lane that leads somewhere.
  // It never changes, so it is worked out once, the first time a car needs it
  let hd = null;
  function makeHome() {
    hd = new Uint16Array(gw * gh).fill(FARG); const q = new Int32Array(gw * gh); let qa = 0, qb = 0;
    for (const L of lanes) { if (!L.next.length && !N[L.to].exit) continue; for (let u = L.s0; u <= L.s1; u += 1) { const p = pointAt(L.pts, L.cum, u), k = cellOf(p[0], p[1]); if (k >= 0 && wide[k] && hd[k]) { hd[k] = 0; q[qb++] = k; } } }
    while (qa < qb) { const c = q[qa++], i = c % gw, k = (c - i) / gw, d = hd[c] + 1; for (let n = 0; n < 8; n++) { const ii = i + DI[n], kk = k + DK[n]; if (ii < 0 || kk < 0 || ii >= gw || kk >= gh) continue; const m = kk * gw + ii; if (!wide[m] || hd[m] <= d) continue; if (n > 3 && !(wide[k * gw + ii] && wide[kk * gw + i])) continue; hd[m] = d; q[qb++] = m; } }
  }
  function homeward(x, z, steps) {   // a point a few squares nearer the street along the shortest way to it over open ground -> [x, z, squares still to go from there], or null if there is no way from here
    const i0 = Math.floor((x - GX) / G), k0 = Math.floor((z - GZ) / G); if (i0 < 2 || k0 < 2 || i0 >= gw - 2 || k0 >= gh - 2) return null; let c = k0 * gw + i0;
    if (hd[c] === FARG) { let b = FARG, bc = -1; for (let dk = -2; dk <= 2; dk++) for (let di = -2; di <= 2; di++) { const m = (k0 + dk) * gw + i0 + di; if (hd[m] < b) { b = hd[m]; bc = m; } } if (bc < 0) return null; c = bc; }
    let tx = GX + (c % gw + 0.5) * G, tz = GZ + (Math.floor(c / gw) + 0.5) * G;
    for (let st = 0; st < steps; st++) {
      const i = c % gw, k = (c - i) / gw; let b = hd[c], bc = -1;
      for (let n = 0; n < 8; n++) { const ii = i + DI[n], kk = k + DK[n]; if (ii < 0 || kk < 0 || ii >= gw || kk >= gh) continue; const m = kk * gw + ii; if (hd[m] >= b) continue; if (n > 3 && !(wide[k * gw + ii] && wide[kk * gw + i])) continue; b = hd[m]; bc = m; }
      if (bc < 0) break; const cx = GX + (bc % gw + 0.5) * G, cz = GZ + (Math.floor(bc / gw) + 0.5) * G; if (st > 3 && !clearLine(x, z, cx, cz, wide)) break; c = bc; tx = cx; tz = cz;
    }
    return [tx, tz, hd[c]];
  }
  function downhill(x, z, steps) {       // a point a few squares nearer the player's car along the shortest way over open ground -> [x, z], or null if there is no way from here
    const i0 = Math.floor((x - GX) / G), k0 = Math.floor((z - GZ) / G); if (i0 < 2 || k0 < 2 || i0 >= gw - 2 || k0 >= gh - 2) return null; let c = k0 * gw + i0;
    if (gd[c] === FARG) { let b = FARG, bc = -1; for (let dk = -2; dk <= 2; dk++) for (let di = -2; di <= 2; di++) { const m = (k0 + dk) * gw + i0 + di; if (gd[m] < b) { b = gd[m]; bc = m; } } if (bc < 0) return null; c = bc; }
    let tx = GX + (c % gw + 0.5) * G, tz = GZ + (Math.floor(c / gw) + 0.5) * G;
    for (let s = 0; s < steps; s++) {
      const i = c % gw, k = (c - i) / gw; let b = gd[c], bc = -1;
      for (let n = 0; n < 8; n++) { const ii = i + DI[n], kk = k + DK[n]; if (ii < 0 || kk < 0 || ii >= gw || kk >= gh) continue; const m = kk * gw + ii; if (gd[m] >= b) continue; if (n > 3 && !(open[k * gw + ii] && open[kk * gw + i])) continue; b = gd[m]; bc = m; }
      if (bc < 0) break; const cx = GX + (bc % gw + 0.5) * G, cz = GZ + (Math.floor(bc / gw) + 0.5) * G; if (s > 3 && !clearLine(x, z, cx, cz)) break; c = bc; tx = cx; tz = cz;
    }
    return [tx, tz];
  }
  function clearOf(x, z) {        // nothing standing at this point (a post, a tree, a parked car)
    const gx = Math.floor(x / 6), gz = Math.floor(z / 6);
    for (let i = gx - 1; i <= gx + 1; i++) for (let k = gz - 1; k <= gz + 1; k++) { const l = OGRID.get(i + ',' + k); if (l) for (const o of l) if (!o.soft && Math.hypot(o.x - x, o.z - z) < o.r + 0.7) return false; }   // (not the few things marked soft, which nothing here steers round: softAt)
    return true;
  }
  function softAt(x, z) {         // one of the things standing at this point that nothing here steers round (a tree that is not a big leafy one, a bus stop's sign) -> it
    const gx = Math.floor(x / 6), gz = Math.floor(z / 6);
    for (let i = gx - 1; i <= gx + 1; i++) for (let k = gz - 1; k <= gz + 1; k++) { const l = OGRID.get(i + ',' + k); if (l) for (const o of l) if (o.soft && Math.hypot(o.x - x, o.z - z) < o.r + 0.85) return o; }
    return null;
  }
  const side = (x, z, ax, az) => { const n = Math.hypot(ax, az) || 1, px = -az / n * 1.0, pz = ax / n * 1.0; return onGround(x + px, z + pz) && onGround(x - px, z - pz) && onGround(x + ax + px * 0.8, z + az + pz * 0.8) && onGround(x + ax - px * 0.8, z + az - pz * 0.8); };   // its flanks and the corners of its nose clear of walls and water (a curb used to keep cars that far off a wall; now nothing else does)
  const room = (x, z, ax, az) => onGround(x, z) && onGround(x + ax * 0.5, z + az * 0.5) && side(x, z, ax, az) && clearOf(x + ax, z + az) && clearOf(x, z) && !buildingAt(x + ax, z + az);   // room for a car off the lanes with its middle at x, z and its nose at +ax, +az: road under the middle and half way to the nose (the nose itself may hang over a curb while it turns in somewhere narrow, but not into a wall or anything standing)
  // ---- how they look: police cars (46_police.js). A car that joins the pursuit is painted black, gets white doors and a light bar, and flashes red and blue
  let idle = false, stripT = 0, stripI = 0;   // idle: some cars are still in police dress after a pursuit has been called off (lights out); they change back once nobody can see them
  function pursue(c) {            // this car turns on the player's car
    if (c.by || c.yw) { c.by = null; c.yw = 0; }
    if (c.ch || cars.indexOf(c) < 0) return; if (!gridMade) makeGrid(); if (c === flashing) flash(null);
    c.ch = 1; CH.n++; c.fl = ((c.id * 37) % 11) / 11 * 0.45; c.stuck = 0; c.wait = 0; c.mT = 1; c.uT = 0; c.pat = 0; c.thru = 0; c.lost = 0; c.jam = 0; c.home = null; if (c.lockN >= 0 && lock[c.lockN] && lock[c.lockN].id === c.id) lock[c.lockN] = null; c.lockN = -1;
    c.cph = (c.id * 0.37) % 1; if (!c.cop) c.cop = copDress(c.g, carGeometry(CAR_TYPES[c.ti], 1), c.g, c.car);
    CH.fT = 0;
  }
  function strip(c) { copStrip(c.g, c.cop); c.cop = null; c.patrol = false; }   // out of police dress, back into its own paint
  function unmark(c) {            // no longer after the player's car: its lights go out. It stays a police car while it can be seen
    if (!c.ch) return; c.ch = 0; CH.n--; if (!c.cop) return;
    if (!world.visible) strip(c); else { copStrobe(c.cop, 0, true); idle = true; }
  }
  function stripUnseen(dt) {      // a few of the idle police cars are looked at each quarter of a second: any that nobody can see becomes an ordinary car again
    stripT -= dt; if (stripT > 0) return; stripT = 0.25; let left = 0, looked = 0;
    for (let k = 0; k < cars.length; k++) { const c = cars[(stripI + k) % cars.length]; if (!c.cop || c.ch || (c.patrol && PATROL)) continue; if (looked < 6) { looked++; if (unseen(c.x, c.z, c.h / D2R)) { strip(c); continue; } } left++; }
    stripI = (stripI + 7) % Math.max(1, cars.length); idle = left > 0;
  }
  function giveUp(c) {            // one of them goes back to minding its own business. Off the lanes, it drives back to the nearest street (goHome), or is taken away if there is none within reach
    if (!c.ch) return; unmark(c); c.offT = 0; c.side = 0; c.halt = 0; c.thru = 0; if (c.kn) return;   /* (one that is in a crash gets over it in its own time: crashed) */ if (c.free && !rejoin(c, 5)) { c.home = homePoint(c); c.aim = null; c.hT = 0; c.hN = 99; c.wT = 0; c.jam = 0; c.mT = 0; c.blk = 0; if (!c.home) remove(c); }
  }
  function calm() { for (const c of cars.slice()) giveUp(c); CH.hold = false; CH.heat = 1; CH.cap = 0; }      // the pursuit is over
  function thin(keep) { for (const c of cars.filter(c => c.ch).sort((a, b) => nearP(a) - nearP(b)).slice(keep)) giveUp(c); }      // only the nearest few go on with it
  function homePoint(c) {         // the nearest point of a lane that leads somewhere (on into town, or out of it), within 70 m
    let bq = 70, out = null; for (const L of lanes) { const b = L.bb; if ((!L.next.length && !N[L.to].exit) || c.x < b[0] - bq || c.x > b[2] + bq || c.z < b[1] - bq || c.z > b[3] + bq) continue; const q = nearOn(L, c.x, c.z, 2, 5); if (q && q[1] < bq) { bq = q[1]; const p = pointAt(L.pts, L.cum, q[0]); out = [p[0], p[1]]; } }
    return out;
  }
  function goHome(c, dt) {        // a car that was off the lanes when the pursuit ended: gently back to the street -> false if it has been taken away instead (no way back)
    c.mT += dt; c.hT -= dt; if (c.hT <= 0 || !c.aim) { c.hT = 0.3; if (!hd) makeHome(); const w = homeward(c.x, c.z, 7); c.aim = w ? w : c.home; c.hN = w ? w[2] : -1; }   // where to make for: a little way along the way back, or (no way known from here) straight at the nearest street
    const dx = c.aim[0] - c.x, dz = c.aim[1] - c.z, d = Math.hypot(dx, dz), there = c.hN < 0 ? d < 4.5 : c.hN <= 3;
    if (there) { if (rejoin(c, 7, true, c.wT > 3)) { c.home = null; return true; } c.wT += dt; } else c.wT = 0;   // at the street: in as soon as there is a gap, and after three seconds of waiting into less than one
    if (c.mT > 16 || c.blk > 5) {   // it has found no way back yet: it is taken away, but not while anybody can see it go. Till then it stands where it is and goes on trying (after five minutes it goes regardless)
      if (c.mT > 300 || (Math.floor(c.mT * 2) !== Math.floor((c.mT - dt) * 2) && !seen(c.x, c.z, c.h / D2R))) { remove(c); return false; }
      if (c.blk > 5) { c.v = 0; c.blk = 3; }
    }
    let dh = Math.atan2(dx, dz) - c.h; while (dh > Math.PI) dh -= 2 * Math.PI; while (dh < -Math.PI) dh += 2 * Math.PI;
    const ad = Math.abs(dh), f0 = Math.sin(c.h), f1 = Math.cos(c.h); let vW = there && d < 4.5 ? 0 : ad > 1.3 ? 2.5 : ad > 0.6 ? 4.5 : 7;
    const vOwn = vW;
    if (c.thru <= 0) for (const o of all) { if (o === c) continue; const ox = o.x - c.x, oz = o.z - c.z; if (ox > 12 || ox < -12 || oz > 12 || oz < -12) continue; const fd = ox * f0 + oz * f1; if (fd > 0.5 && fd < 6 + c.v && Math.abs(ox * f1 - oz * f0) < 2) vW = Math.min(vW, Math.max(0, fd - c.hl - o.hl - 0.8) * 1.5); }   // waits for a car in its way
    for (const p of PEDS.list) { const px = p.x - c.x, pz = p.z - c.z; if (px > 12 || px < -12 || pz > 12 || pz < -12) continue; const fd = px * f0 + pz * f1; if (fd > 0 && fd < 5 + c.v && Math.abs(px * f1 - pz * f0) < 1.6) vW = Math.min(vW, c.thru > 0 ? 1.3 : Math.max(0, fd - c.hl - 1.5) * 1.6); }   // and for anyone on foot (past them at a crawl, if it has waited long enough)
    if (c.v < 0.3 && vOwn > 1 && vW < 0.5) { c.jam += dt; if (c.jam > 2.5) { c.jam = 0; c.thru = 2; } } else if (c.v > 1) c.jam = 0; if (c.thru > 0) c.thru -= dt;   // but not for ever: cars that stand waiting for each other push on through
    { const ox = P.x - c.x, oz = P.z - c.z, fd = ox * f0 + oz * f1, lat = ox * f1 - oz * f0; if (fd > 0.5 && fd < 7 + c.v && Math.abs(lat) < 2.2) { vW = Math.min(vW, Math.max(fd > c.hl + 4.2 ? 0.8 : 0, (fd - c.hl - 3.2) * 1.5)); dh += lat > 0 ? -0.9 : 0.9; } }   // the player's car in its way: it steers round it
    c.v = Math.max(0, c.v + clamp(vW - c.v, -9 * dt, 3 * dt)); const wmax = c.blk > 0.3 ? 1.2 : Math.max(c.v, 1.5) / 3.8; c.h += clamp(dh, -wmax * dt, wmax * dt);
    const s0 = Math.sin(c.h), s1 = Math.cos(c.h), st = c.v * dt, nx = c.x + s0 * st, nz = c.z + s1 * st, ax = s0 * (c.hl + 0.2), az = s1 * (c.hl + 0.2);
    if (room(nx, nz, ax, az)) { c.x = nx; c.z = nz; if (c.v > 0.5) c.blk = 0; else if (vW > 1) c.blk += dt; } else if (room(nx, c.z, ax, az)) c.x = nx; else if (room(c.x, nz, ax, az)) c.z = nz; else { c.v *= 0.6; c.blk += dt; }
    c.g.position.set(c.x, 0, c.z); c.g.rotation.y = c.h; ride(c, dt); return true;
  }
  function goFree(c) { CH.did.free++; const i = c.lane.cars.indexOf(c); if (i >= 0) c.lane.cars.splice(i, 1); c.free = true; c.conn = null; c.next = null; c.off = c.offT = 0; c.side = 0; c.ox = c.oz = 0; c.blk = 0; c.mT = 0; c.dg = 0; c.dgT = 0; c.gMin = 1e9; c.jam = 0; }
  function rejoin(c, lim, any, force) {  // back into a lane: the nearest one that runs the way the car is pointing (any: whichever way it runs) -> true if there was one within lim meters. force: even into a gap that is hardly one (a crowd of cars that has to get going again somehow)
    let best = null, bs = 0, bq = 1e9, bd = 0; const hd = c.h / D2R;
    for (const L of lanes) { const b = L.bb; if (c.x < b[0] - lim || c.x > b[2] + lim || c.z < b[1] - lim || c.z > b[3] + lim) continue; const q = nearOn(L, c.x, c.z, 1, 4); if (!q || q[1] > lim) continue; const dh = angDiff(pointAt(L.pts, L.cum, q[0])[2], hd); if (dh > 80 && lim < 10 && !any) continue; const sc = q[1] + dh * 0.06 + (L.next.length ? 0 : 25); let room = true; for (const o of L.cars) if (Math.abs(o.s - q[0]) < (force ? 3 : 6)) { room = false; break; } if (room && q[1] > 3 && !force) { const pp = pointAt(L.pts, L.cum, q[0]); for (const o of cars) if (o !== c && Math.abs(o.x - pp[0]) < 5 && Math.abs(o.z - pp[1]) < 5) { room = false; break; } } if (room && sc < bq) { bq = sc; best = L; bs = q[0]; bd = q[1]; } }   // (not into a gap another car is in)
    if (!best) return false; const p = pointAt(best.pts, best.cum, bs); CH.did.lane++;
    c.free = false; c.lane = best; c.s = bs; c.conn = null; c.cs = 0; c.next = null; c.cleared = false; c.wait = 0; c.stuck = 0; c.off = c.offT = 0; c.side = 0; c.mT = 0; c.uT = 2; best.cars.push(c);
    if (bd > 15) { c.ox = c.oz = 0; c.h = p[2] * D2R; } else { c.ox = c.x - p[0]; c.oz = c.z - p[1]; }      // from far off it is simply put there; from near by it slides across
    return true;
  }
  function uTurn(c, L, O, so) {   // round in the road: a loop from where the car is to a point on the lane coming back
    const p2 = pointAt(O.pts, O.cum, so), f2 = fwd(p2[2]), f0 = [Math.sin(c.h), Math.cos(c.h)], k = clamp(Math.hypot(p2[0] - c.x, p2[1] - c.z) * 0.8, 3.2, 7);
    const a = [c.x, c.z], b = [c.x + f0[0] * k, c.z + f0[1] * k], e = [p2[0] - f2[0] * k, p2[1] - f2[1] * k], pts = [];
    for (let i = 0; i <= 12; i++) { const u = i / 12, v = 1 - u, w0 = v * v * v, w1 = 3 * v * v * u, w2 = 3 * v * u * u, w3 = u * u * u; pts.push([w0 * a[0] + w1 * b[0] + w2 * e[0] + w3 * p2[0], w0 * a[1] + w1 * b[1] + w2 * e[1] + w3 * p2[1]]); }
    CH.did.turn++; const cum = cumLen(pts), len = Math.max(0.05, cum[12]), i = L.cars.indexOf(c); if (i >= 0) L.cars.splice(i, 1); O.cars.push(c);
    if (LK.length) c.pl = null;      // (it comes from nowhere but where it is: reckoned from the end of the street it was on before, it jumped, and by a long way on the long roads between the towns)
    c.lane = O; c.conn = { pts, cum, len, turn: 180 }; c.cs = 0; c.s = so - len; c.next = null; c.off = c.offT = 0; c.side = 0; c.ox = c.oz = 0; c.uT = 5;
  }
  function relocate(c) {          // on a street that only leads out of town: it is taken off it and comes back in by another road, well away from the player's car
    const away = K => { const p = pointAt(K.pts, K.cum, K.s0 + 1); return Math.hypot(p[0] - P.x, p[1] - P.z) > 150; }; let pool = entries.filter(K => T[K.idx] < Infinity && !K.shut && away(K) && !K.cars.some(o => o.s < 14)); if (!pool.length) pool = lanes.filter(K => T[K.idx] < Infinity && !K.link && away(K) && K.len > 30); if (LINKS.me) pool = pool.filter(K => { const p = pointAt(K.pts, K.cum, K.s0 + 1); return !seen(p[0], p[1], p[2]); }).sort((a, b) => T[a.idx] - T[b.idx]).slice(0, 1); if (!pool.length) return false;      // (with the car out on a road between towns: where the way to it is shortest)
    CH.did.moved++; const K = pool[Math.floor(r() * pool.length)], i = c.lane.cars.indexOf(c); if (i >= 0) c.lane.cars.splice(i, 1);
    c.free = false; c.lane = K; c.s = K.s0 + 1; c.conn = null; c.cs = 0; c.next = null; c.v = K.speed; c.off = c.offT = 0; c.side = 0; c.ox = c.oz = 0; c.mT = 0; c.uT = 2; c.lost = 0; K.cars.push(c); place(c, true); return true;
  }
  function passSide(L, s) {       // which side to pull out on to pass: left if there is road there, else right, else straight through
    for (const d of [-3.1, 2.6]) { let ok = true; for (const a of [2, 9, 16]) { const p = pointAt(L.pts, L.cum, Math.min(L.len, s + a)), hr = p[2] * D2R; if (!onRoad(p[0] + Math.cos(hr) * d, p[1] - Math.sin(hr) * d)) { ok = false; break; } } if (ok) return d; }
    return 0.01;
  }
  const idmC = (v, v0, gap, dv) => { const a = 4.2, b = 4.5, sStar = 1.6 + Math.max(0, v * 0.5 + v * dv / (2 * Math.sqrt(a * b))); return a * (1 - Math.pow(v / Math.max(v0, 0.1), 4) - Math.pow(sStar / Math.max(gap, 0.25), 2)); };
  function chLane(c, dt, t) {     // one of them, keeping to the lanes
    let L = c.lane; c.mT += dt;
    if (!CH.hold && c.mT > 0.8) { const g = gAt(c.x, c.z); if (g < 45 || (g < Infinity && !c.conn && L.tg && Math.abs(c.s - L.sp) < 6)) { goFree(c); chFree(c, dt, t); return; } }
    if (T[L.idx] === Infinity && EE[L.idx] === Infinity && !c.conn && (!L.opp || T[L.opp.idx] === Infinity) && !CH.hold) { c.lost += dt; if (c.lost > 2) { if (!L.link || unseen(c.x, c.z, c.h / D2R)) { if (relocate(c)) return; } else if (gAt(c.x, c.z) < Infinity) { goFree(c); chFree(c, dt, t); return; } } } else c.lost = 0;   // no way to the car from this street (on a road out of town, with the camera on it, it turns round where it is)
    const dP = Math.hypot(P.x - c.x, P.z - c.z); let v0 = CH.hold ? 0 : Math.min(CH.cap || 1e9, clamp(TUNE.vb + (dP - 30) * TUNE.vs, TUNE.vb, Math.max(TUNE.vm, 0.85 * hero.tune.top)) * CH.heat), acc = 1e9, slow = false;
    const obstacle = (gap, dv) => { acc = Math.min(acc, idmC(c.v, v0, gap, dv)); };
    if (!c.conn) {
      // which way at the end of this lane: the turn that gets there soonest (each car weighs the ways a little differently, so they do not all come the same way)
      let b = Infinity, b0 = Infinity, bn = null; for (const M of L.next) { const w0 = connector(L, M).len + T[M.idx], w = w0 * (1 + c.fl * (((c.id * 31 + M.idx * 17) % 97) / 97)); if (w0 < b0) b0 = w0; if (w < b) { b = w; bn = M; } }
      c.next = bn || c.next || (L.next.length ? staying(L) : null);
      // or round in the road, when the car is behind and the way round the block is much longer
      const O = L.opp; if (c.uT > 0) c.uT -= dt;
      if (O && c.uT <= 0 && !CH.hold && c.s > L.s0 + 4) {
        const so = clamp(O.len * (1 - c.s / L.len) + 4, O.s0 + 2, O.s1 - 3), here = L.tg && c.s <= L.sp + 2 ? (L.sp - c.s) + L.pd : (L.s1 - c.s) + b0, there = Math.min(O.seed < Infinity && so <= O.sp + 2 ? (O.sp - so) + O.pd : Infinity, (O.s1 - so) + EE[O.idx]);
        if (there + 25 < here || (!c.next && here === Infinity)) { let room = true; for (const o of O.cars) if (Math.abs(o.s - so) < 9) room = false; if (c.v > 6.5 || !room) v0 = Math.min(v0, room ? 5 : 2.5); else { uTurn(c, L, O, so); L = O; } }
      }
      if (!c.next && !c.conn) { obstacle(L.s1 - c.s - c.hl + 0.5, c.v); if (!O && c.v < 0.3 && c.s > L.s1 - c.hl - 2.5 && !CH.hold) { goFree(c); chFree(c, dt, t); return; } }   // the road ends here
    }
    const con = c.next && !c.conn ? connector(L, c.next) : null;
    if (c.conn) v0 = Math.min(v0, c.conn.turn > 120 ? 5.5 : c.conn.turn > 50 ? 7.5 : c.conn.turn > 20 ? 12 : v0);
    else if (con && con.turn > 20) { const vt = con.turn > 50 ? 8 : 12.5; if (c.v > vt && L.s1 - c.s < 4 + (c.v * c.v - vt * vt) / 11) v0 = Math.min(v0, vt); }
    obstacle(1e8, 0);
    // another of them ahead is followed; anything else in the lane is passed
    let lead = null; for (const o of L.cars) { if (o === c) continue; const ds = o.s - c.s; if (o.ch) { if (ds > 0 && (!lead || o.s < lead.s)) lead = o; } else if (ds > -7 && ds < 10 + c.v * 0.8) slow = true; }
    if (lead) obstacle(lead.s - c.s - lead.hl - c.hl, c.v - lead.v);
    else if (con) { let l2 = null; const d0 = (L.s1 - c.s) + con.len - c.next.s0; for (const o of c.next.cars) { if (o.ch) { if (!l2 || o.s < l2.s) l2 = o; } else if (d0 + o.s < 10 + c.v * 0.8) slow = true; } if (l2) obstacle(d0 + l2.s - l2.hl - c.hl, c.v - l2.v); }
    const f0 = Math.sin(c.h), f1 = Math.cos(c.h), look = c.v * 1.1 + 6;
    for (const p of PEDS.list) if (p.road) { const dx = p.x - c.x, dz = p.z - c.z, fd = dx * f0 + dz * f1; if (fd > 0 && fd < look + 0.6 && Math.abs(dx * f1 - dz * f0) < 1.7) obstacle(fd - c.hl - 1.4, c.v); }   // they do stop for people
    let held = false; if (c.thru > 0) c.thru -= dt;
    else for (const o of all) {     // a car in the way that is not in this lane: one that has left the lanes, or one standing or turning across a junction
      if (o === c || (!o.free && o.lane === L && !o.conn && !c.conn)) continue; const ox = o.x - c.x, oz = o.z - c.z; if (ox > 26 || ox < -26 || oz > 26 || oz < -26) continue; const fd = ox * f0 + oz * f1; if (fd <= 0 || fd > look + 2 || Math.abs(ox * f1 - oz * f0) > 1.9) continue;
      const ov = Math.max(0, o.v * (Math.sin(o.h) * f0 + Math.cos(o.h) * f1)); if (o.free || ov < 3 || o.conn || c.conn) { obstacle(fd - c.hl - o.hl - 0.7, c.v - ov); held = true; }
    }
    if (held && c.v < 1 && !CH.hold) { c.pat += dt; if (c.pat > 1.2) { c.pat = 0; if (gAt(c.x, c.z) < Infinity) { goFree(c); chFree(c, dt, t); return; } c.thru = 3; CH.did.thru++; } } else c.pat = 0;   // held up for more than a moment: off the lanes and round it, or (far from the car) on through
    if (slow && !c.side && !c.conn) c.side = passSide(L, c.s); else if (!slow && Math.abs(c.off) < 0.05) c.side = 0;
    c.offT = slow ? c.side : 0;
    if (L.near && !c.conn && L.ps - c.s > -2 && L.ps - c.s < 30 && Math.abs(L.pl) < 6) c.offT = clamp(L.pl, -5, 5);   // nearly on it: across the road to the side it is on
    c.v = Math.max(0, c.v + clamp(acc, -9, 4.4) * dt); if (c.halt > 0) { c.halt -= dt; c.v = 0; }
    if (c.v > 0.3 && RAMS() && Math.abs(P.x - c.x) < 9 && Math.abs(P.z - c.z) < 9 && meet(c, c.x + f0 * c.v * dt, c.z + f1 * c.v * dt, dt) === 2) return;   // into the player's car: a crash, or at least a touch (and either way the end of the pursuit)
    const ds = c.v * dt;
    if (c.conn) { c.cs += ds; c.s += ds; if (c.cs >= c.conn.len) { c.conn = null; c.s = Math.max(c.s, c.lane.s0); } }
    else { c.s += ds; if (c.s >= L.s1) { if (c.next) { const k = L.cars.indexOf(c); if (k >= 0) L.cars.splice(k, 1); c.conn = con || connector(L, c.next); c.pl = L; c.cs = c.s - L.s1; c.lane = c.next; c.s = c.lane.s0 - (c.conn.len - c.cs); c.lane.cars.push(c); c.next = null; } else c.s = L.s1; } }
    settle(c, dt); place(c, false, dt);
  }
  const inView = c => !!LINKS.me && seen(c.x, c.z, c.h / D2R);      // (the player's car is out on a road between towns, from where the camera looks back on the last streets: nobody is moved about there while it does)
  function chFree(c, dt, t) {     // one of them, off the lanes: straight at the car when there is a clear run at it, else the shortest way to it over open ground
    c.mT += dt; const dP = Math.hypot(P.x - c.x, P.z - c.z), g = gAt(c.x, c.z);
    if (!CH.hold && c.mT > 0.8) {   // back to the lanes when the car is well away along the streets, or cannot be reached from here
      if (g === Infinity) { if (rejoin(c, 12) || (c.mT > 4 && !inView(c) && rejoin(c, 500))) { chLane(c, dt, t); return; } }
      else if (g > 70 && g > c.gMin + 25 && c.mT > 2.5 && CH.tail < 12 && rejoin(c, 4.5)) { chLane(c, dt, t); return; }   // (only once the car has pulled away again: one that left the lanes to cut across to it stays off them)
    }
    if (g < c.gMin) c.gMin = g;
    let tx = P.x, tz = P.z, vCap = 99;
    if (dP < 34 && clearLine(c.x, c.z, P.x, P.z)) { const ld = clamp(dP / Math.max(8, c.v) * TUNE.lead, 0, 0.8), lx = P.x + Math.sin(P.h) * P.v * ld, lz = P.z + Math.cos(P.h) * P.v * ld; if (onRoad(lx, lz)) { tx = lx; tz = lz; } }   // aimed a little ahead of it
    else { const q = downhill(c.x, c.z, 10); if (q) { tx = q[0]; tz = q[1]; } }
    let want = Math.atan2(tx - c.x, tz - c.z); const f0 = Math.sin(c.h), f1 = Math.cos(c.h);
    for (const o of all) {          // another car in the way: slow for it and go round
      if (o === c) continue; const ox = o.x - c.x, oz = o.z - c.z; if (ox > 14 || ox < -14 || oz > 14 || oz < -14) continue; const fd = ox * f0 + oz * f1, lat = ox * f1 - oz * f0; if (fd < 0.5 || fd > 5 + c.v * 0.55 || Math.abs(lat) > 2.1) continue;
      const gap = fd - c.hl - o.hl - 0.5, ov = Math.max(0, o.v * (Math.sin(o.h) * f0 + Math.cos(o.h) * f1)); if (!(o.free && o.id > c.id && gap > 0.8)) vCap = Math.min(vCap, ov + Math.max(0, gap) * 1.7);   // of two that have left the lanes, the one with the higher number gives way
      if (c.dgT <= 0) { const ok = s => { const a = c.h + s * 0.7, k = cellOf(c.x + Math.sin(a) * 5, c.z + Math.cos(a) * 5); return k >= 0 && open[k] === 1; }; let sd = lat > 0 ? -1 : 1; if (!ok(sd)) sd = ok(-sd) ? -sd : 0; c.dg = sd; c.dgT = sd ? 1.1 : 0.3; }
    }
    let foot = false; for (const p of PEDS.list) {    // off the lanes too, they stop for people, on the road or (now that they go over curbs) off it, and steer round anyone who is standing in their way
      const dx = p.x - c.x, dz = p.z - c.z; if (dx > 24 || dx < -24 || dz > 24 || dz < -24) continue; const fd = dx * f0 + dz * f1, lat = dx * f1 - dz * f0; if (fd <= 0 || fd > 6 + c.v * 0.9 || Math.abs(lat) > 1.6) continue;
      vCap = Math.min(vCap, Math.max(0, fd - c.hl - 1.6) * 1.6); foot = true;
      if (c.dgT <= 0) { const ok = s => { const a = c.h + s * 0.7, k = cellOf(c.x + Math.sin(a) * 5, c.z + Math.cos(a) * 5); return k >= 0 && open[k] === 1; }; let sd = lat > 0 ? -1 : 1; if (!ok(sd)) sd = ok(-sd) ? -sd : 0; c.dg = sd; c.dgT = sd ? 1.1 : 0.3; }
    }
    if (c.dgT > 0) { c.dgT -= dt; want += c.dg * 0.6; } if (c.thru > 0) vCap = foot ? 1.3 : 99;   // (held up too long, it goes on through: past people at a crawl, so that nobody is knocked down)
    c.ax = tx; c.az = tz;
    let dh = want - c.h; while (dh > Math.PI) dh -= 2 * Math.PI; while (dh < -Math.PI) dh += 2 * Math.PI;
    const ad = Math.abs(dh), vTurn = ad > 1.3 ? 3.5 : ad > 0.7 ? 7 : ad > 0.3 ? 12 : 99, vGo = CH.hold ? 0 : Math.min(vTurn, CH.cap || 1e9, clamp(Math.abs(P.v) * TUNE.fk + TUNE.fa, TUNE.fmin, Math.max(TUNE.fmax, 0.95 * hero.tune.top)) * CH.heat), vW = Math.min(vGo, vCap);
    c.v = Math.max(0, c.v + clamp(vW - c.v, -10 * dt, 5 * dt)); if (c.halt > 0) { c.halt -= dt; c.v = 0; }
    const ux = (P.x - c.x) / (dP || 1), uz = (P.z - c.z) / (dP || 1), closing = c.v * (f0 * ux + f1 * uz) - P.v * (Math.sin(P.h) * ux + Math.cos(P.h) * uz);
    const wmax = c.blk > 0.3 ? 1.2 : Math.min(Math.max(c.v, 1.5) / 3.8, TUNE.yaw / Math.max(c.v, 1)) * (dP < 16 && closing > 14 ? 0.3 : 1); if (!CH.hold) c.h += clamp(dh, -wmax * dt, wmax * dt);   // closing fast on a car that is nearly on it, it holds its line: a late swerve gets out of its way
    const s0 = Math.sin(c.h), s1 = Math.cos(c.h), st = c.v * dt, nx = c.x + s0 * st, nz = c.z + s1 * st, ax = s0 * (c.hl + 0.2), az = s1 * (c.hl + 0.2);
    if (c.v < 0.3 && vGo > 1) { c.jam += dt; if (c.jam > 2.5) { c.jam = 0; c.thru = 2; CH.did.thru++; } } else if (c.v > 1.5) c.jam = 0; if (c.thru > 0) c.thru -= dt;   // standing in a jam of its own kind for a while: it pushes on through
    if (c.v > 0.3 && RAMS() && meet(c, nx, nz, dt)) return;   // into the player's car: a crash, or at least a touch (and either way the end of the pursuit)
    let shut = false; if (c.thru <= 0) for (const o of all) { if (o === c) continue; const ox = o.x - c.x, oz = o.z - c.z; if (ox > 3.4 || ox < -3.4 || oz > 3.4 || oz < -3.4) continue; const d1 = Math.hypot(o.x - nx, o.z - nz); if (d1 < 2.3 && d1 < Math.hypot(ox, oz)) { shut = true; break; } }   // never into another car
    if (!shut && c.v > 1) { const o = softAt(nx + s0 * 1.3, nz + s1 * 1.3); if (o && o.brk && !o.brk.out && WRECK.room()) { const W = WRECK.body(o), k = W.m / (KG[c.ti] + W.m), v = c.v; if (o.brk.kind !== 'tree1' && WRECK.fell(o, s0 * v * 0.9, s1 * v * 0.9)) { if (onCrash) onCrash(o.brk.tree ? 'wood' : 'snap', Math.max(2.6, v * 1.1 * k), nearP(c), o.x, o.z, s0 * v * 0.5, s1 * v * 0.5); } } }   // a small tree or a bus stop's sign in its way: it goes through it, and the thing comes down (56_wreck.js). Its speed is not touched: it drives as it always has
    if (shut) { c.v = 0; c.blk += dt * 0.4; }
    else if (room(nx, nz, ax, az)) { c.x = nx; c.z = nz; c.blk = 0; }
    else if (room(nx, c.z, ax, az)) { c.x = nx; c.v *= 0.92; c.blk = Math.max(0, c.blk - dt); }       // along the curb
    else if (room(c.x, nz, ax, az)) { c.z = nz; c.v *= 0.92; c.blk = Math.max(0, c.blk - dt); }
    else { c.v *= 0.6; c.blk += dt; if (c.blk > 3.5 && !CH.hold) { c.blk = 0; if (!inView(c) && rejoin(c, 500)) { place(c); return; } } }   // wedged: back to the streets
    c.g.position.set(c.x, 0, c.z); c.g.rotation.y = c.h; ride(c, dt);
  }
  function chaseTick(dt, t) {     // where the player's car is now, by the lanes and over open ground: looked up four times a second
    CH.fT -= dt;
    if (CH.fT <= 0) {
      CH.fT = 0.25; flood(wide); laneField(); if (CH.tail === Infinity) { flood(tight); laneField(); }   // no way to it from any street over the wide squares: try the tight ones
    }
    CH.now = t; CH.wr = clamp(CH.wr * (CH.wn > 8 ? 0.94 : CH.wn < 6 ? 1.05 : 1), 5, 70); CH.wn = 0;   // only the nearest few light the road: the distance that takes in six to eight of them
  }
  function shown(c) {             // one of them: its light bar flashing (the lens itself and its light on the road only when it is near), and where the player's car can run into it
    const d = Math.hypot(c.x + camera.position.x, c.z - camera.position.z);
    if (c.ch) { const road = d < CH.wr; if (road) CH.wn++; copStrobe(c.cop, copState(CH.now, c.cph), d < 45, road ? copWash(CH.now, c.cph) : -1, d); } else if (c.cop) copStrobe(c.cop, 0, false);   // (a car finding its way back to the road after a pursuit keeps its lights out)
    const f0 = Math.sin(c.h), f1 = Math.cos(c.h); for (const o of [-1.3, 0, 1.3]) DYN.push({ x: c.x + f0 * o, z: c.z + f1 * o, r: 1.0, v: c.v, car: c });
  }
  // ---- the towns change places while the player's car is on the road between them (88_roads.js): the cars on that road go over with it, each just as it is
  const STATE = ['v', 'h', 'pace', 'off', 'offT', 'side', 'ox', 'oz', 'uT', 'mT', 'blk', 'dg', 'dgT', 'fl', 'pat', 'thru', 'lost', 'jam', 'gMin', 'gy', 'gp', 'gr', 'gvy', 'gvp', 'gvr', 'gF', 'gR', 'kn', 'kvx', 'kvz', 'kw', 'kt', 'rv', 'wT', 'hN', 'ac', 'halt', 'stuck', 'patrol', 'more'];
  function leave(q, dx, dz) {     // the cars on this road out of town are taken off it -> all there is to know about each. dx, dz: from this town's meters to the other one's
    const out = [];
    for (const c of cars.slice()) {
      if (c.free ? !((l => l && l.q === q)(LINKS.on(LK, c.x, c.z, 4))) : c.lane.link !== q || c.conn) continue; const hr = Math.cos(c.h - q.L.h(q.L.find(c.x - q.ox, c.z - q.oz).s)) > 0 ? 1 : -1;
      const o = { was: c, dir: c.lane.link === q ? c.lane.dir : hr, s: c.s, x: c.x + dx, z: c.z + dz, free: c.free, ch: c.ch, cop: !!c.cop, cph: c.cph, look: { ti: c.ti, pi: c.pi, seed: c.seed }, st: {} }; for (const k of STATE) o.st[k] = c[k]; out.push(o); remove(c);
    }
    return out;
  }
  function enter(q, list) {       // and are put down on the same road of the other town, which is cleared of its own cars first (and so is the far end of it, where that town's streets begin, of those that would be in the picture all at once)
    frOk = false; for (const c of cars.slice()) if (c.lane.link === q || (LINKS.on([q], c.x, c.z, 4) && (c.free || seen(c.x, c.z, c.h / D2R)))) remove(c);
    for (const o of list) {
      const L = lanes.find(M => M.link === q && M.dir === o.dir); if (!L) continue; const c = o.car = spawn(L, clamp(o.s, 0, L.s1), o.st.v, o.look); if (o.ch) pursue(c); else if (o.cop) { c.cop = copDress(c.g, carGeometry(CAR_TYPES[c.ti], 1), c.g, c.car); idle = true; }
      if (o.free) goFree(c); for (const k of STATE) c[k] = o.st[k]; if (c.more) c.keep = true; c.cph = o.cph; if (o.free) { c.x = o.x; c.z = o.z; c.g.position.set(c.x, 0, c.z); c.g.rotation.y = c.h; ride(c, 0); if (!c.ch && !c.kn && !(c.home = homePoint(c))) remove(c); } else place(c, false, 0);
    }
    all = cars; CH.fT = 0;
  }
  function follow(cap, over) {    // the player's car has gone over to the next town (over: 88_roads.js, cross): the nearest of the cars after it that are not on the road yet come too, a little later (they leave these streets), the rest give up -> what each one looks like, and in how many seconds it comes into the road, the first of them first
    if (!over) { calm(); return []; } const q = over.q, x = P.x - over.dx, z = P.z - over.dz, out = LINKS.out(q, LINKS.mid(q)), list = cars.filter(c => c.ch).map(c => ({ c, d: Math.hypot(c.x - x, c.z - z) })).sort((a, b) => a.d - b.d).slice(0, Math.max(0, cap));
    const come = list.map(a => ({ ti: a.c.ti, pi: a.c.pi, seed: a.c.seed, q: over.q2, lag: 0.5 + Math.max(0, a.d - out) / 15 })); for (const a of list) remove(a.c); calm(); return spaced(come);
  }
  const spaced = l => { l.sort((a, b) => a.lag - b.lag); for (let i = 1; i < l.length; i++) l[i].lag = Math.max(l[i].lag, l[i - 1].lag + 0.9); return l; };
  function come(look) {           // one of those: it comes along the road the player's car came by, from its far end, which nobody in this half of it can see -> the car, or null while there is another just there
    const L = lanes.find(M => M.link === look.q && !!M.out === !!look.back); if (!L) return null; const p = L.pts[0]; let c = null;
    if (!L.cars.some(o => o.s < 9) && (!look.back || Math.hypot(p[0] - P.x, p[1] - P.z) > 200 || unseen(p[0], p[1], pointAt(L.pts, L.cum, 0)[2]))) c = spawn(L, 1, 15, look);
    else if (look.back) c = addUnseen(8, look);      // (back: the player's car has turned round and is coming home, and they had not left these streets yet: out onto the road to meet it, or, if it is too near for that, from round a corner somewhere)
    if (c) pursue(c); return c;
  }
  function shut(q, on) { for (const L of lanes) if (L.link === q || L.end === q) L.shut = !!on; }      // a road that is closed (88_roads.js): nobody drives out along it, and nobody comes in
  function reseed(x, z, rad = 70) {   // a fresh start: the streets are emptied and filled again, with nothing near this point
    for (const c of cars.slice()) remove(c); for (const c of loose.slice()) park(c); WRECK.restoreAll(); for (const k in lock) lock[k] = null; CH.hold = false; CH.heat = 1; CH.cap = 0; seed(x, z, rad); while (cars.length > 150) remove(cars[Math.floor(r2() * cars.length)]);   /* (never more than 150, as keepFor has it: in rush hour Bellevue alone would be given 400) */ stock([x, z, rad]); spawnT = 1;   // (and whatever has been knocked down is standing again)
  }
  // =====================================================================================
  // Crashes. A car that is run into (by the player's car, or by a car that a crash has sent sliding), or that runs into the player's car itself, leaves its
  // lane and is for a while a loose body: it slides and spins the way the blow sent it, on tires that scrub the speed off, bounces off walls, posts and
  // other cars (and sends those sliding in their turn), and rocks on its springs. When it has come to rest its driver takes a moment over it, then drives
  // it round and back into a lane and on. A parked car that is run into hard enough is shoved out of its place the same way; nobody drives that one
  // afterwards: it stays where it was left until nobody is looking, and is then found back in its place. The sums of a blow are crashSolve's (60_car.js).
  // kn: 1 sliding, 2 at rest (kt: for how much longer), 3 being driven back to a lane, 4 a parked car where it was shoved to, 5 no lane in reach.
  // =====================================================================================
  const KG = [1500, 1950, 1250, 2250];   // what each body weighs: sedan, SUV, hatchback, pickup
  const blocks = [];              // where the cars stand that the player has left (86_city.js): { x, z }
  const RAMS = () => !TEST.chGod || !!TEST.chRam;   // do the cars of a pursuit run into the player's car? (A test that cannot be caught has them pass through it, as they always did, unless it asks)
  const loose = []; let all = cars;   // loose: the parked cars that are out of their places. all: the cars of the traffic and those, together (everything on wheels that a car can run into, bar the player's)
  const body = c => { const k = c.kn === 1, m = KG[c.ti]; return { x: c.x, z: c.z, vx: k ? c.kvx : Math.sin(c.h) * c.v, vz: k ? c.kvz : Math.cos(c.h) * c.v, w: k ? c.kw : 0, m, I: m * GYR }; };
  const nearP = c => Math.hypot(c.x - P.x, c.z - P.z);
  function loosen(c) {            // off its lane: from here on it is moved as a body
    if (c.free) return; const i = c.lane.cars.indexOf(c); if (i >= 0) c.lane.cars.splice(i, 1);
    if (c.lockN >= 0 && lock[c.lockN] && lock[c.lockN].id === c.id) lock[c.lockN] = null; c.lockN = -1;
    c.free = true; c.conn = null; c.next = null; c.off = c.offT = 0; c.side = 0; c.ox = c.oz = 0; c.blk = 0; c.mT = 0; c.dg = 0; c.dgT = 0; c.gMin = 1e9; c.jam = 0; c.stuck = 0; c.wait = 0; c.cleared = false;
  }
  function knock(c, b) {          // a blow has left this car going as the body b says
    const k = c.kn === 1, vx0 = k ? c.kvx : Math.sin(c.h) * c.v, vz0 = k ? c.kvz : Math.cos(c.h) * c.v, f0 = Math.sin(c.h), f1 = Math.cos(c.h), dx = b.vx - vx0, dz = b.vz - vz0, df = dx * f0 + dz * f1, dl = dx * f1 - dz * f0;
    const hit = Math.hypot(df, dl), sp = hit > 2 ? (Math.abs(b.w) > 0.15 ? Math.sign(b.w) : r() < 0.5 ? -1 : 1) * Math.min(3.5, (hit - 2) * 0.3) * (0.6 + 0.4 * r()) : 0;   // how hard it was hit; and past a light knock a hard blow sets a car spinning more than the sums alone would (no blow lands quite square)
    if (!c.pk) loosen(c); c.kn = 1; c.kvx = b.vx; c.kvz = b.vz; c.kw = clamp(b.w + sp, -7, 7); c.kt = 0; c.rl = null; c.home = null; c.rv = 0; c.t = 0;
    c.gvp += clamp(-df * 0.5, -5, 5); c.gvr += clamp(dl * 0.55, -5.5, 5.5); c.gvy += Math.min(2.6, hit * 0.11);   // and its body is thrown about on its springs: nose down when it is stopped short, rolled over to one side when it is shoved sideways, bounced up by a big one   // and its body is thrown about on its springs: nose down when it is stopped short, over to one side when it is shoved sideways
  }
  // ---- what a sliding car runs into
  const TQ = { ax: 0, az: 0, bx: 0, bz: 0, d: 0 }, BH = { kind: '', px: 0, pz: 0, nx: 0, nz: 0, o: null }, PT6 = [[1, 1], [-1, 1], [1, -1], [-1, -1], [0, 1.05], [0, -1.05]], ROW = [-1.3, 0, 1.3];
  function touch(x, z, h) {       // would a car with its middle here be touching the player's car? -> TQ: the middles of the part of it (a) and of the part of the player's car (b) that meet; or null
    const dx = P.x - x, dz = P.z - z; if (dx > 6.5 || dx < -6.5 || dz > 6.5 || dz < -6.5 || !world.visible || (AFOOT && FOOT.above())) return null;
    const f0 = Math.sin(h), f1 = Math.cos(h), p0 = Math.sin(P.h), p1 = Math.cos(P.h), pl = hero.hb.l * 0.62; let bd = 1.0 + hero.hb.w + 0.06, hit = null;
    for (const o of ROW) { const ax = x + f0 * o, az = z + f1 * o, t = clamp((ax - P.x) * p0 + (az - P.z) * p1, -pl, pl), bx = P.x + p0 * t, bz = P.z + p1 * t, d = Math.hypot(ax - bx, az - bz); if (d < bd) { bd = d; TQ.ax = ax; TQ.az = az; TQ.bx = bx; TQ.bz = bz; TQ.d = d; hit = TQ; } }   // (the player's car is a rod along its middle with a skin: carBlocked, 60_car.js)
    return hit;
  }
  function bodyHit(c, x, z, h) {  // a sliding car with its middle here would be in something -> BH: what (a wall, a post, a parked car, a car, the player's car), where they touch and which way that pushes it back; or null
    const f0 = Math.sin(h), f1 = Math.cos(h), hl = c.hl - 0.12; let sx = 0, sz = 0, n = 0;
    for (const m of PT6) { const lx = m[0] * 0.85, lz = m[1] * hl, wx = x + f1 * lx + f0 * lz, wz = z - f0 * lx + f1 * lz; if (!onGround(wx, wz)) { sx += wx; sz += wz; n++; } }   // walls and the water's edge: by its corners, nose and tail
    if (n) {
      const px = sx / n, pz = sz / n; let ux = 0, uz = 0; for (let a = 0; a < 16; a++) { const dx = Math.cos(a * 0.3927), dz = Math.sin(a * 0.3927); for (const q of [0.4, 0.8, 1.3]) if (onGround(px + dx * q, pz + dz * q)) { ux += dx; uz += dz; } }
      let d = Math.hypot(ux, uz); if (d < 0.5) { ux = x - px; uz = z - pz; d = Math.hypot(ux, uz) || 1; } BH.kind = 'wall'; BH.px = px; BH.pz = pz; BH.nx = ux / d; BH.nz = uz / d; BH.o = null; return BH;
    }
    const i0 = Math.floor((x - 3.7) / 6), i1 = Math.floor((x + 3.7) / 6), k0 = Math.floor((z - 3.7) / 6), k1 = Math.floor((z + 3.7) / 6);       // posts, trees and parked cars: by its three round parts
    for (let i = i0; i <= i1; i++) for (let k = k0; k <= k1; k++) { const l = OGRID.get(i + ',' + k); if (!l) continue; for (const o of l) for (const a of ROW) { const cx = x + f0 * a, cz = z + f1 * a, d = Math.hypot(cx - o.x, cz - o.z); if (d < o.r + 0.95) { const e = d || 1; BH.kind = o.pk ? 'parked' : 'post'; BH.nx = (cx - o.x) / e; BH.nz = (cz - o.z) / e; BH.px = o.x + BH.nx * o.r; BH.pz = o.z + BH.nz * o.r; BH.o = o; return BH; } } }
    for (const o of all) {          // other cars
      if (o === c) continue; const dx = o.x - x, dz = o.z - z; if (dx > 6.6 || dx < -6.6 || dz > 6.6 || dz < -6.6) continue; const g0 = Math.sin(o.h), g1 = Math.cos(o.h);
      for (const a of ROW) { const cx = x + f0 * a, cz = z + f1 * a; for (const b of ROW) { const ox = o.x + g0 * b, oz = o.z + g1 * b, d = Math.hypot(cx - ox, cz - oz); if (d < 1.9) { const e = d || 1; BH.kind = 'car'; BH.nx = (cx - ox) / e; BH.nz = (cz - oz) / e; BH.px = ox + BH.nx * 0.95; BH.pz = oz + BH.nz * 0.95; BH.o = o; return BH; } } }
    }
    const q = touch(x, z, h); if (q) { const e = q.d || 1, pr = hero.hb.w + 0.06; BH.kind = 'player'; BH.nx = (q.ax - q.bx) / e; BH.nz = (q.az - q.bz) / e; BH.px = q.bx + BH.nx * pr; BH.pz = q.bz + BH.nz * pr; BH.o = null; return BH; }
    return null;
  }
  function ram(c, q) {            // a car of the traffic drives into the player's car (q: how they touch, from touch) -> true if it was a crash and both are thrown, false if it was no more than a touch
    const e = q.d || 1, ux = (q.ax - q.bx) / e, uz = (q.az - q.bz) / e, pr = hero.hb.w + 0.06, A = body(c), B = heroBody();
    const j = crashSolve(A, B, q.bx + ux * pr, q.bz + uz * pr, ux, uz, 0.45, 0.8, 0, true); if (!(j > 0)) return false;
    const k = heroTake(B); knock(c, A); if (onCrash) onCrash(AFOOT ? 'ped' : 'car', Math.max(k, j / A.m), 0, q.bx + ux * pr, q.bz + uz * pr, (A.vx + B.vx) / 2, (A.vz + B.vz) / 2); if (onRammed) onRammed(c); return true;
  }
  function meet(c, x, z, dt) {    // a car of the traffic, about to be at x, z, finds the player's car in its way -> 2: a crash, and both are thrown (ram); 1: no more than a touch, the two closing at a crawl or not at all: it keeps to the speed the player's car has along its way, so that it comes no nearer (for a police car that is as good as a catch); 0: not touching after all
    const q = touch(x, z, c.h); if (!q) return 0; if (ram(c, q)) return 2;
    const s = Math.sin(P.h), k = Math.cos(P.h), vx = s * P.v + k * P.kl, vz = k * P.v - s * P.kl;
    if (!touch(x - vx * dt, z - vz * dt, c.h)) return 0;   // (measured against where the player's car is about to be, not where it was a moment ago: at speed the difference is most of a meter, and a car coming up behind at the same speed is not touching yet)
    c.v = Math.min(c.v, Math.max(0, vx * Math.sin(c.h) + vz * Math.cos(c.h))); if (c.ch && onRammed) onRammed(c); return 1;
  }
  function slide(c, dt) {         // one step for a car that a crash has sent sliding -> false once it has come to rest
    const f0 = Math.sin(c.h), f1 = Math.cos(c.h); let vf = c.kvx * f0 + c.kvz * f1, vl = c.kvx * f1 - c.kvz * f0;
    const fast = clamp(Math.hypot(vf, vl) / 6, 0, 1); vf -= Math.sign(vf) * Math.min(Math.abs(vf), (c.pk ? 3.2 + 3.8 * fast : 2.2 + 2.8 * fast) * dt); vl -= Math.sign(vl) * Math.min(Math.abs(vl), (6 + 2.5 * fast) * dt);   // (pushed along at a crawl a car gives more easily: a parked one against its handbrake, one with a driver hardly at all; skidding, its tires scrub the speed off fast)   // the tires: across them a car scrubs its speed off fast; along them it rolls on, against the brakes (a parked car's wheels do not turn at all)
    c.kw -= Math.sign(c.kw) * Math.min(Math.abs(c.kw), (1.5 + 0.7 * Math.abs(c.kw)) * dt);
    c.kvx = vf * f0 + vl * f1; c.kvz = vf * f1 - vl * f0;
    const nh = c.h + c.kw * dt, nx = c.x + c.kvx * dt, nz = c.z + c.kvz * dt, q = bodyHit(c, nx, nz, nh);
    if (!q) { c.x = nx; c.z = nz; c.h = nh; }
    else {
      const A = body(c), vx0 = A.vx, vz0 = A.vz; A.x = nx; A.z = nz; let j = 0, o = q.o, kind = q.kind, B = null, apart = false;
      if (kind === 'parked') { const cs = -((A.vx + A.w * (q.pz - nz)) * q.nx + (A.vz - A.w * (q.px - nx)) * q.nz); o = cs > 1.6 ? wake(o.pk) : null; kind = o ? 'car' : 'post'; }   // a parked car, hit hard enough, is shoved along too
      if (kind === 'player') { B = heroBody(); j = crashSolve(A, B, q.px, q.pz, q.nx, q.nz, 0.45, 0.8, 0, true); if (j > 0) { const k = heroTake(B); if (onCrash) onCrash(AFOOT ? 'ped' : 'car', Math.max(k, j / A.m), 0, q.px, q.pz, (A.vx + B.vx) / 2, (A.vz + B.vz) / 2); if (onRammed) onRammed(c); } }
      else if (kind === 'car') { B = body(o); j = crashSolve(A, B, q.px, q.pz, q.nx, q.nz, 0.45, 1.2, 0, true); if (j > 0) { knock(o, B); if (onCrash) onCrash('car', j / Math.min(A.m, B.m), nearP(c), q.px, q.pz, (A.vx + B.vx) / 2, (A.vz + B.vz) / 2); } }
      if (B && !(j > 0)) { if (crashSolve.vn >= 0 || (kind === 'player' && vx0 * q.nx + vz0 * q.nz >= 0)) apart = true; else {   // (a car being pushed by the player's car is going away from it already: it goes on)
         B.m = 1e9; B.I = 1e12; j = crashSolve(A, B, q.px, q.pz, q.nx, q.nz, 0.25, 0); } }   // parting already; or too gentle a touch to send the other one anywhere, and this one gives way
      if (!B && q.o && q.o.brk && !q.o.brk.out) {   // a lamp, a sign post or a tree: a car sliding into it fast enough brings it down as the player's car would (56_wreck.js)
        const cs = -((A.vx + A.w * (q.pz - nz)) * q.nx + (A.vz - A.w * (q.px - nx)) * q.nz);
        if (cs >= WRECK.need(q.o.brk, A.m, 30) && WRECK.room()) { const W = WRECK.body(q.o); j = crashSolve(A, W, q.px, q.pz, q.nx, q.nz, 0.15, 0); if (j > 0 && WRECK.fell(q.o, W.vx, W.vz)) { B = W; apart = true; if (onCrash) onCrash(q.o.brk.tree ? 'wood' : q.o.brk.kind === 'bin' ? 'post' : 'snap', j / A.m, nearP(c), q.px, q.pz, A.vx * 0.5, A.vz * 0.5); } }
      }
      if (!B) { j = crashSolve(A, null, q.px, q.pz, q.nx, q.nz, 0.42, 0); if (j / A.m > 1.6 && onCrash) onCrash(q.o ? (q.o.pk ? 'car' : q.o.brk && q.o.brk.tree ? 'tree' : q.o.r < 0.6 ? 'post' : 'wall') : 'wall', j / A.m, nearP(c), q.px, q.pz, A.vx * 0.5, A.vz * 0.5); }
      c.kvx = A.vx; c.kvz = A.vz; c.kw = clamp(A.w, -7, 7);
      { const dx = A.vx - vx0, dz = A.vz - vz0, df = dx * f0 + dz * f1, dl = dx * f1 - dz * f0; c.gvp += clamp(-df * 0.3, -2.2, 2.2); c.gvr += clamp(dl * 0.3, -2, 2); }
      // what is left of its speed takes it along whatever it struck, if there is room that way
      const tx = c.x + c.kvx * dt, tz = c.z + c.kvz * dt; if (apart || !bodyHit(c, tx, tz, c.h)) { c.x = tx; c.z = tz; }
      const th = c.h + c.kw * dt; if (!bodyHit(c, c.x, c.z, th)) c.h = th; else c.kw *= -0.25;
    }
    c.v = Math.max(0, c.kvx * Math.sin(c.h) + c.kvz * Math.cos(c.h));
    return Math.hypot(c.kvx, c.kvz) > 0.25 || Math.abs(c.kw) > 0.12;
  }
  // ---- back into a lane
  function laneFor(c) {           // the lane a car that has been in a crash is driven back to: one near by, and by choice one that runs the way the car has been left pointing
    let best = null, bs = 0, bq = 1e9; const hd = c.h / D2R;
    for (const L of lanes) {
      if (!L.next.length && !N[L.to].exit) continue; const b = L.bb; if (c.x < b[0] - 14 || c.x > b[2] + 14 || c.z < b[1] - 14 || c.z > b[3] + 14) continue;
      const q = nearOn(L, c.x, c.z, 1, 6); if (!q || q[1] > 14) continue; const sc = q[1] + angDiff(pointAt(L.pts, L.cum, q[0])[2], hd) * 0.09; if (sc < bq) { bq = sc; best = L; bs = q[0]; }
    }
    return best ? { L: best, s: bs } : null;
  }
  function recover(c, dt) {       // the driver gets the car back into a lane: round to the way the lane runs and over to it (backing up to make the turn where there is no room), then in when there is a gap
    c.mT += dt; c.hT -= dt;
    if (c.hT <= 0 || !c.rl) {
      c.hT = 0.6; c.rl = laneFor(c);
      if (!c.rl) {                  // no lane within reach: the long way round over open ground (goHome), if the ground has been looked over; else it waits to be taken away when nobody is looking
        c.home = gridMade ? homePoint(c) : null; if (c.home) { c.kn = 0; c.aim = null; c.hT = 0; c.hN = 99; c.wT = 0; c.jam = 0; c.mT = 0; c.blk = 0; } else { c.kn = 5; c.mT = 0; c.v = 0; } return;
      }
    }
    const L = c.rl.L, q = nearOn(L, c.x, c.z, 1, 5) || [c.rl.s, 99], p = pointAt(L.pts, L.cum, q[0]); let dl = p[2] * D2R - c.h; while (dl > Math.PI) dl -= 2 * Math.PI; while (dl < -Math.PI) dl += 2 * Math.PI;
    if (q[1] < 1.5 && Math.abs(dl) < 0.5) { if (rejoin(c, 2.6, false, c.wT > 3)) { c.kn = 0; return; } c.wT += dt; c.v = Math.max(0, c.v - 6 * dt); return; }   // in line with the lane: in, as soon as there is a gap (and after three seconds into less than one)
    if (c.mT > 18) { if (rejoin(c, 15, true, true)) c.kn = 0; else { c.kn = 5; c.mT = 0; c.v = 0; } return; }   // it has not managed it: put there
    const a = pointAt(L.pts, L.cum, Math.min(L.s1 - 0.5, q[0] + 4.5 + q[1] * 1.3)); let dh = Math.atan2(a[0] - c.x, a[1] - c.z) - c.h; while (dh > Math.PI) dh -= 2 * Math.PI; while (dh < -Math.PI) dh += 2 * Math.PI;
    const back = c.rv > 0, dir = back ? -1 : 1, ad = Math.abs(dh), f0 = Math.sin(c.h), f1 = Math.cos(c.h); if (back) c.rv -= dt; let vW = back ? 2 : ad > 1.3 ? 2.2 : ad > 0.6 ? 3.4 : 5;
    if (c.thru <= 0) for (const o of all) { if (o === c) continue; const ox = o.x - c.x, oz = o.z - c.z; if (ox > 12 || ox < -12 || oz > 12 || oz < -12) continue; const fd = (ox * f0 + oz * f1) * dir; if (fd > 0.5 && fd < 6 + c.v && Math.abs(ox * f1 - oz * f0) < 2) vW = Math.min(vW, Math.max(0, fd - c.hl - o.hl - 0.8) * 1.5); }   // waits for a car in its way
    for (const p of PEDS.list) { const px = p.x - c.x, pz = p.z - c.z; if (px > 9 || px < -9 || pz > 9 || pz < -9) continue; const fd = (px * f0 + pz * f1) * dir; if (fd > 0 && fd < 5 + c.v && Math.abs(px * f1 - pz * f0) < 1.6) vW = Math.min(vW, c.thru > 0 ? 1.3 : Math.max(0, fd - c.hl - 1.5) * 1.6); }   // and for people
    if (c.v < 0.3 && vW < 0.5) { c.jam += dt; if (c.jam > 3) { c.jam = 0; c.thru = 2; } } else if (c.v > 1) c.jam = 0; if (c.thru > 0) c.thru -= dt;
    c.v = Math.max(0, c.v + clamp(vW - c.v, -9 * dt, 2.6 * dt)); const wmax = Math.max(c.v, 1) / 3.4; c.h += clamp(dh, -wmax * dt, wmax * dt);
    const s0 = Math.sin(c.h), s1 = Math.cos(c.h), st = c.v * dt * dir, nx = c.x + s0 * st, nz = c.z + s1 * st, ax = s0 * (c.hl + 0.2) * dir, az = s1 * (c.hl + 0.2) * dir;
    if (touch(nx, nz, c.h)) { c.v = 0; c.blk += dt; }                                    // never into the player's car
    else if (room(nx, nz, ax, az)) { c.x = nx; c.z = nz; c.blk = Math.max(0, c.blk - dt * 0.5); }
    else { c.v = 0; c.blk += dt; }
    if (c.blk > 0.9) { c.blk = 0; c.rv = back ? 0 : 1.4; }                               // no room to turn: it backs up a little and tries again
  }
  function crashed(c, dt) {       // one step for a car that has been in a crash -> false if it has been taken away
    if (c.halt > 0) c.halt -= dt;
    if (c.kn === 1) { if (!slide(c, dt)) { c.kn = 2; c.kt = c.ch ? 0.5 + r() * 0.6 : 1.2 + r() * 1.6; c.kvx = c.kvz = c.kw = 0; c.v = 0; } }   // at rest: its driver takes a moment (one who is after the player's car, not a long one)
    else if (c.kn === 2) { c.kt -= dt; if (c.kt <= 0 && c.halt <= 0) { if (c.ch) c.kn = 0; else { c.kn = 3; c.mT = 0; c.blk = 0; c.wT = 0; c.jam = 0; c.thru = 0; c.rl = null; c.hT = 0; c.rv = 0; } } }
    else if (c.kn === 3) recover(c, dt);
    else if (c.ch) c.kn = 0;        // (5) no lane in reach, but it has since joined a pursuit: that needs no lane
    else { c.mT += dt; if (Math.floor(c.mT * 2) !== Math.floor((c.mT - dt) * 2) && !seen(c.x, c.z, c.h / D2R)) { remove(c); return false; } }   // (5) no way back to a lane: it stands there until nobody is looking
    c.g.position.set(c.x, 0, c.z); c.g.rotation.y = c.h; ride(c, dt); return true;
  }
  // ---- parked cars that have been run into
  function wake(pk) {             // a parked car becomes a body that can be shoved -> it, or null if it stays put (enough of them are out of their places already)
    if (pk.out) return pk.out;
    if (loose.length >= 16) { let old = null; for (const c of loose) if (c.kn === 4 && (!old || c.t > old.t) && !seen(c.x, c.z, c.h / D2R)) old = c; if (!old) return null; park(old); }
    const cg = carGeometry(CAR_TYPES[pk.ti], 0), g = new THREE.Group(); g.rotation.order = 'YXZ'; world.add(g);
    const c = { id: -1 - loose.length, pk, g, x: pk.x, z: pk.z, h: pk.h * D2R, v: 0, ti: pk.ti, hl: (cg.zF - cg.zR) / 2, kn: 4, kvx: 0, kvz: 0, kw: 0, kt: 0, t: 0, halt: 0, free: true, ch: 0, conn: null, lane: null, gy: 0, gp: 0, gr: 0, gvy: 0, gvp: 0, gvr: 0, gF: -1, gR: -1 };
    pk.it.g = g; for (const o of pk.ob) ogDrop(o); pk.out = c; loose.push(c); g.position.set(c.x, 0, c.z); g.rotation.y = c.h;
    { const f0 = Math.sin(c.h), f1 = Math.cos(c.h); for (const o of ROW) DYN.push({ x: c.x + f0 * o, z: c.z + f1 * o, r: 1.0, v: 0, car: c }); }   // (in the way from this moment on, as it was a moment ago as a parked car)
    return c;
  }
  function park(c) {              // and is back in its place, as it was
    const pk = c.pk, i = loose.indexOf(c); if (i >= 0) loose.splice(i, 1); world.remove(c.g); pk.it.g = pk.it.px = null; for (const o of pk.ob) ogAdd(o); pk.out = null;
  }
  // The player drives off in one of them (86_city.js): it is gone from the street, and what is handed back says what it was and where it stood
  function takePk(pk) { if (pk.out) { if (pk.out.taken) return null; park(pk.out); } pk.it.off = true; for (const o of pk.ob) ogDrop(o); pk.out = { taken: true }; return { ti: pk.ti, pi: pk.pi, x: pk.x, z: pk.z, h: pk.h * D2R, cop: false, v: 0 }; }
  function take(c) { if (c.pk) { const pk = c.pk; park(c); return takePk(pk); } if (cars.indexOf(c) < 0) return null; const o = { ti: c.ti, pi: c.pi, x: c.x, z: c.z, h: c.h, cop: !!c.cop, v: c.v }; remove(c); return o; }
  TOWN_HOOKS.push((t, was) => { if (was && was.world === world) for (const c of loose.slice()) park(c); });   // when the player leaves this town, its parked cars are all found back in their places
  function looseTick(dt) {
    for (let i = loose.length - 1; i >= 0; i--) {
      const c = loose[i]; c.t += dt;
      if (c.kn === 1) { if (!slide(c, dt)) { c.kn = 4; c.t = 0; c.kvx = c.kvz = c.kw = 0; c.v = 0; } }
      else if (c.t > 6 && Math.floor(c.t * 2) !== Math.floor((c.t - dt) * 2) && unseen(c.x, c.z, c.h / D2R)) { park(c); continue; }
      c.g.position.set(c.x, 0, c.z); c.g.rotation.y = c.h; ride(c, dt);
      const f0 = Math.sin(c.h), f1 = Math.cos(c.h); for (const o of ROW) DYN.push({ x: c.x + f0 * o, z: c.z + f1 * o, r: 1.0, v: c.v, car: c });
    }
  }
  // =====================================================================================
  // How busy the streets are: light, medium or rush hour (the Traffic setting, 80_hud.js). It sets how many cars the town keeps on its streets.
  // When it changes while the town is on screen, cars are not seen to come or go: they are added and taken away a few a second, only where the
  // camera cannot see (outside the picture, far off in it, or behind buildings), and the rest of the difference drives on or off at the edge of the map.
  // =====================================================================================
  const FR = new THREE.Frustum(), FM = new THREE.Matrix4(), FS = new THREE.Sphere(new THREE.Vector3(), 4), r2 = mulberry(977); let shifting = false, shiftT = 0, shiftFor = 0, spots = null, frOk = false;
  function seen(x, z, h) {        // is a car at this point (heading h, in degrees) in the picture: in the camera's view, near enough to make out, and not wholly behind buildings? (Nor behind the woods beside the roads between towns: a car that far off is not even drawn then, 10_core.js: Squares.veil)
    if (!world.visible) return false;                                   // not the town in play (or the race is on)
    if (!frOk) { frOk = true; camera.updateMatrixWorld(); FR.setFromProjectionMatrix(FM.multiplyMatrices(camera.projectionMatrix, camera.matrixWorldInverse)); }   // the view, worked out once a step at most
    const cx = -camera.position.x, cz = camera.position.z, d = Math.hypot(x - cx, z - cz); FS.center.set(-x, 0.8 + LINKS.y(x, z), z); if (!FR.intersectsSphere(FS) || d > 450) return false; if (LK.length && d > 163 && Squares.veil && Squares.veil.look(camera) && Squares.veil.hides(-x, z, 3, LINKS.y(x, z) + 4)) return false; if (camera.position.y > 14) return true;   // (from high up, buildings hide nothing)
    const f = fwd(h); for (const k of [-2.6, 0, 2.6]) {                 // in view: hidden only if a building stands between the camera and all of the car
      const tx = x + f[0] * k, tz = z + f[1] * k, dx = tx - cx, dz = tz - cz, len = Math.hypot(dx, dz); let cut = false;
      for (let s = 6; s < len - 5; s += 3) if (buildingAt(cx + dx * s / len, cz + dz * s / len)) { cut = true; break; } if (!cut) return true;
    }
    return false;
  }
  const inPic = L => { const p = pointAt(L.pts, L.cum, 1); return Math.hypot(p[0] + camera.position.x, p[1] - camera.position.z) < 260 && seen(p[0], p[1], p[2]); };      // the beginning of this lane
  const unseen = (x, z, h) => !world.visible || (Math.hypot(x + camera.position.x, z - camera.position.z) > 55 && Math.hypot(x - P.x, z - P.z) > 55 && !seen(x, z, h));   // could a car come or go here without being seen to? Never near the player's car or the camera
  function addUnseen(tries, look) {   // one more car, somewhere on the streets that the camera cannot see -> the car, or null if the tries find no place for it
    if (!spots) spots = lanes.filter(seedable); if (!spots.length) return null;
    for (let k = 0; k < tries; k++) {
      const L = spots[Math.floor(r2() * spots.length)]; if (!L.major && r2() < 0.5) continue; const s = L.s0 + 12 + r2() * Math.max(0, L.s1 - L.s0 - 37); if (L.cars.some(c => Math.abs(c.s - s) < 24)) continue;
      const p = pointAt(L.pts, L.cum, s); if (!unseen(p[0], p[1], p[2]) || cars.some(c => Math.abs(c.x - p[0]) < 9 && Math.abs(c.z - p[1]) < 9)) continue;
      return spawn(L, s, L.speed * 0.6, look);
    }
    return null;
  }
  function shift(dt) {            // one car more or one fewer, where it cannot be seen, until there are as many as there should be
    shiftFor -= dt; shiftT -= dt; if (shiftT > 0) return; shiftT = 0.12;
    const n = cars.length - extra(), more = n < KEEP; if (n === KEEP || shiftFor <= 0) { shifting = false; return; }
    if (more) { if (!addUnseen(5) && !spots.length) shifting = false; }
    else { const i0 = Math.floor(r2() * cars.length); for (let k = 0; k < cars.length; k++) { const c = cars[(i0 + k) % cars.length]; if (c.ch || c.free || c === flashing || c.keep || !unseen(c.x, c.z, c.h / D2R)) continue; remove(c); break; } }
  }
  function setBusy(f, now) {      // now: all at once (nobody is looking: the game is starting, or this is not the town in play)
    if (f === busy) return; busy = f; KEEP = keepFor(f);
    if (now || !world.visible) { reseed(world.visible ? P.x : START.x, world.visible ? P.z : START.z, 25); for (let l; (l = roads.length ? cars.filter(c => !c.more) : cars).length > KEEP;) remove(l[Math.floor(r2() * l.length)]); shifting = false; }
    else { shifting = true; shiftT = 0; shiftFor = 45; }
  }
  function junctionFree(c, L) {
    const n = L.to; if (lock[n] && lock[n].id !== c.id) return false;
    for (const K of (inbound[n] || [])) { if (K === L || K.stop !== null) continue; for (const o of K.cars) if (!o.conn && o.v > 1.2 && K.s1 - o.s < Math.max(13, o.v * 3.4)) return false; }
    if (Math.hypot(P.x - N[n].x, P.z - N[n].z) < 16 && Math.abs(P.v) > 2 && !WALKER.on) return false;
    return true;
  }
  const comes = c => { if (c.more) return false; const q = c.lane.link; if (!q || !c.lane.out || !q.L.MC) return true; const m = LINKS.me, o = m && m.q === q && LINKS.out(q, m.s), a = LINKS.on([q], c.x, c.z, 4); return !!m && m.q === q && !!a && LINKS.out(q, a.s) < o - 8; };   // can this car come after the player's car from where it is? Not one that is on its way to the next town along a road with a wall down the middle, unless the player's car is ahead of it there
  stock([START.x, START.z, 25]);
  const keeps = c => !c.lane.link && deep.get(c.lane) >= 2;   // a car that can be kept in town from where it is now: its lane leads on, and the one after that does too
  return { update, cars, lanes, connector, flash, blink, hooks, keeps, comes, clear: (x, z, rad) => { for (const c of cars.slice()) if (Math.hypot(c.x - x, c.z - z) < rad) remove(c); for (const c of loose.slice()) if (Math.hypot(c.x - x, c.z - z) < rad + 6) park(c); }, flashing: () => flashing,
    pursue, calm, thin, leave, enter, follow, come, shut, reseed, addUnseen, body, knock, take, takePk, blocks, keep: (c, on) => { c.keep = !!on; if (on) c.more = false; if (on && !c.conn && c.next && deep.get(c.next) < 3) c.next = staying(c.lane); },   /* keep: this car stays in town (a mission has the player following it), and is one of the town's own from then on: those of the roads are taken away once nobody sees them (clean) */ canGo: (c, dt) => { const q = bodyHit(c, c.x + c.kvx * dt, c.z + c.kvz * dt, c.h); return !q || q.kind === 'player'; },  wake, loose, park, unseen: c => unseen(c.x, c.z, c.h / D2R), seen, setBusy, busy: () => ({ f: busy, keep: KEEP + extra(), medium: MEDIUM, n: cars.length, shifting, stat }), chase: CH, ground: { gAt, cellOf, open: () => wide, tight: () => tight, size: [gw, gh], org: [GX, GZ], make: () => { if (!gridMade) makeGrid(); }, lane: () => T } };
})();

const PEDS = (() => {
  const floor = (x, z) => (onRoad(x, z) ? 0 : CURB) + LINKS.y(x, z);
  const FN = Object.create(D.foot.nodes), FE = []; D.foot.edges.forEach((e, i) => { for (const q of ENDS.path(e) || [{ pts: pairs(e.pts), a: true, b: true }]) { const pts = q.pts, cum = cumLen(pts), n = FE.length; if (!q.a) FN['a' + n] = pts[0]; if (!q.b) FN['b' + n] = pts[pts.length - 1]; FE.push({ i, a: q.a ? e.a : 'a' + n, b: q.b ? e.b : 'b' + n, pts, cum, len: cum[cum.length - 1], k: e.k, sig: e.sig, mid: pointAt(pts, cum, cum[cum.length - 1] / 2) }); } });      // (where a road out of town cuts a path off, what is left of it ends there: 29_ends.js)
  const adj = {}; for (const e of FE) { (adj[e.a] || (adj[e.a] = [])).push(e); (adj[e.b] || (adj[e.b] = [])).push(e); }
  const inside = p => p[0] > D.bbox[0] - 8 && p[0] < D.bbox[2] + 8 && p[1] > D.bbox[1] - 8 && p[1] < D.bbox[3] + 8;
  const walkable = FE.filter(e => !e.k && e.len > 6 && inside(e.mid));
  const COUNT = TEST.peds !== undefined ? TEST.peds : INFO.peds || 44, ACT = 12, r = mulberry(909), list = [];      // ACT: people a mission puts on the street (cast, further down), who are the last of the list
  const SH = [0x2a4b7c, 0x9c1f24, 0x2f4a3a, 0xe6e2d8, 0x1d1d1f, 0xc9a227, 0x6f7378, 0x7a3b69, 0x2e6f7a, 0xd8703a, 0xf2f2f0], PA = [0x23262b, 0x2f3b55, 0x4a4038, 0x6b6f76, 0x1c1c1e, 0x8a7a62], SK = [0xf0c9a8, 0xd9a47e, 0xb97f57, 0x8d5a3b, 0x6b432b, 0xf4d6bd];
  if (!walkable.length) return { list, update() { }, knock() { return false; }, ACT: 0, cast() { return null; }, uncast() { }, actors() { return []; }, curbside() { return null; }, crossing() { return null; }, ways: () => ({ FE: [], FN: {}, adj: {} }) };
  const HA = [0x1b1512, 0x2e2018, 0x4a3323, 0x6b4a2c, 0x9a7b4f, 0xc8b28a, 0x8b8b88, 0x26262a], SHOE = [0x1a1a1c, 0x3a2a20, 0xe8e6e0, 0x2a2f3a, 0x5a5a5e];
  // each has a figure in the crowd (49_people.js), dressed by the colors they are given: [shirt, trousers, skin, hair, shoes, long sleeves]
  function figure(p, L, seed) { p.man = p.man || CROWD.add(); p.fit = MAN.dress(L, seed); MAN.wear(p.man.v, L, p.fit, seed); p.man.on = true; p.man.go = undefined; }
  for (let i = 0; i < COUNT; i++) {
    const e = walkable[Math.floor(r() * walkable.length)], sc = 0.92 + r() * 0.16;
    const p = { e, dir: r() < 0.5 ? 1 : -1, s: r() * e.len, sp: 1.15 + r() * 0.45, ph: r() * 6, wait: 0, x: 0, z: 0, h: 0, road: false, sc, hold: 0, kn: 0, imm: 0, k: null }, L = [SH[Math.floor(r() * SH.length)], PA[Math.floor(r() * PA.length)], SK[Math.floor(r() * SK.length)], 0, 0, 0]; list.push(p);
    L[5] = r() < 0.5 ? 1 : 0; L[4] = SHOE[Math.floor(r() * SHOE.length)]; L[3] = HA[Math.floor(r() * HA.length)]; figure(p, L, TOWN_ID + i); p.man.ph = p.ph;
  }
  // People a mission puts on the street (86_mission.js): they stand where they are told and wave, walk or run to where they are sent, and can be taken off the
  // street (into a car, through a door). They are in the list with everyone else, so cars stop for them and one that is run into goes down like anyone.
  for (let k = 0; k < ACT; k++) list.push({ e: walkable[0], dir: 1, s: 0, sp: 1.5, ph: 0, wait: 0, x: 1e6, z: 1e6, h: 0, road: false, sc: 1, hold: 0, kn: 0, imm: 0, k: null, act: { on: false }, man: CROWD.add() });
  function cast(o) {              // someone new on the street: { x, z, h, look: [shirt, trousers, skin, hair, shoes, sleeves], sc, sp, wave } -> them, or null if all are out already
    const k = list.findIndex((p, i) => i >= COUNT && !p.act.on); if (k < 0) return null; const p = list[k], L = o.look || [0x23262b, 0x1c1c1e, 0xd9a47e, 0x1b1512, 0x1a1a1c, 1];
    figure(p, L, L.join()); p.man.ph = 0; Object.assign(p, { x: o.x, z: o.z, h: o.h || 0, sc: o.sc || 1, sp: o.sp || 1.5, ph: 0, kn: 0, imm: 0, k: null, road: false }); p.act = { on: true, to: null, then: null, face: o.h || 0, wave: !!o.wave, look: L, tag: o.tag }; return p;
  }
  function uncast(p) { for (let i = COUNT; i < list.length; i++) { const q = list[i]; if (p && q !== p) continue; q.act.on = false; q.act.to = q.act.then = null; q.x = q.z = 1e6; q.road = false; q.kn = 0; q.man.on = false; } }
  function curbside(x, z) { const w = wayBack(x, z); return w && Math.hypot(w.x - x, w.z - z) < 30 ? w : null; }      // the nearest point of a sidewalk to a point of the street, if there is one near by
  function mayCross(p, e, t) {
    if (e.sig) return sigGreenLeft(e.sig[0], e.sig[1], t) > e.len / p.sp * 0.7;
    if (p.wait > 7) return true;
    for (const o of DYN) if (!o.ped && (o.v === undefined || o.v > 1.5) && Math.hypot(o.x - e.mid[0], o.z - e.mid[1]) < 11) return false;
    if (Math.abs(P.v) > 1.5 && (!AFOOT || TEST.nogate) && Math.hypot(P.x - e.mid[0], P.z - e.mid[1]) < 13) return false;
    return true;
  }
  // the crossing somebody at x, z is on, or stands at the end of and looks over (or walks toward) -> { a, b: its ends, u: how far along it they are, dir: which way they are going over it, sig } or null
  const OVER = FE.filter(e => e.k); function crossing(x, z, h, v) {
    for (const e of OVER) { if (Math.abs(e.mid[0] - x) > e.len / 2 + 3 || Math.abs(e.mid[1] - z) > e.len / 2 + 3) continue; const a = e.pts[0], b = e.pts[e.pts.length - 1], ex = b[0] - a[0], ez = b[1] - a[1], l2 = ex * ex + ez * ez || 1, len = Math.sqrt(l2), u = ((x - a[0]) * ex + (z - a[1]) * ez) / l2, off = Math.abs((x - a[0]) * ez - (z - a[1]) * ex) / len; if (off > 2.1 || u * len < -1.6 || (u - 1) * len > 1.6) continue;
      const to = (Math.sin(h) * ex + Math.cos(h) * ez) / len, mid = onRoad(x, z), dir = to >= 0 ? 1 : -1; if (!mid && (Math.abs(to) < 0.5 || (dir > 0 ? u > 0.6 : u < 0.4))) continue; return { a, b, u, dir, sig: e.sig }; } return null;
  }
  // The player comes along the sidewalk on foot: whoever is in their way steps aside, to the side they are on already, and back again once they are by. ox, oz: how far from their own path they are just now
  function aside(p, dt) {
    const near = AFOOT && !FOOT.above() && Math.abs(p.x - P.x) < 3 && Math.abs(p.z - P.z) < 3; if (!near && !p.ox && !p.oz) return; let wx = 0, wz = 0, k = 0.9;
    if (near) { const v = FOOT.ME.real, s = Math.sin(P.h), c = Math.cos(P.h), dx = p.x + (p.ox || 0) - P.x, dz = p.z + (p.oz || 0) - P.z, d = Math.hypot(dx, dz) || 0.01, fd = (p.x - P.x) * s + (p.z - P.z) * c, lat = (p.x - P.x) * c - (p.z - P.z) * s; if (v > 0.4 && fd > -0.4 && Math.abs(lat) < 0.85) { const m = (lat >= 0 ? 1 : -1) * (0.85 - Math.abs(lat)); wx = c * m; wz = -s * m; k = 1.8; if (!onGround(p.x + wx, p.z + wz)) { wx *= -1; wz *= -1; } } if (d < 0.6) { const q = 0.6 - d; p.ox = (p.ox || 0) + dx / d * q; p.oz = (p.oz || 0) + dz / d * q; } }
    const ex = wx - (p.ox || 0), ez = wz - (p.oz || 0), e = Math.hypot(ex, ez), st = Math.min(e, k * dt); if (e < 0.01 && !wx && !wz) { p.ox = p.oz = 0; return; } p.ox = (p.ox || 0) + (e ? ex / e * st : 0); p.oz = (p.oz || 0) + (e ? ez / e * st : 0); if (onGround(p.x + p.ox, p.z + p.oz)) { p.x += p.ox; p.z += p.oz; } else p.ox = p.oz = 0;
  }
  // =====================================================================================
  // Knocked down. Someone a car runs into at more than a walking pace is thrown: off their feet and through the air the way the car was going (and off to the
  // side it caught them on), turning over as they go; down onto the ground and up off it again once or twice; then sliding to a stop. They lie there a few
  // seconds, get up, and walk to the nearest sidewalk and on. kn: 0 on their feet, 1 in the air, 2 sliding, 3 lying there, 4 getting up, 5 walking back.
  // =====================================================================================
  const ext = (th, ax) => { const c = Math.cos(th); return Math.abs(c) * (c > 0 ? 0.95 : 0.75) + Math.abs(Math.sin(th)) * (ax ? 0.2 : 0.13); };   // how far the lowest part of a figure turned over by th is below its middle (in meters, for someone of ordinary height)
  function knock(p, vx, vz, cx, cz, ch) {   // run into by a car going (vx, vz), with its middle at (cx, cz) and pointing ch -> false if they are out of its reach already (in the air, having just been hit)
    if (p.swap) { p = p.swap(); if (!p) return false; }      // (somebody before a place: 87_outdoors.js puts one of these in their stead)
    const sp = Math.hypot(vx, vz); if (p.imm > 0 || sp < 0.5) return false;
    const K = p.k || (p.k = { x: 0, y: 0, z: 0, vx: 0, vy: 0, vz: 0, th: 0, th0: 0, w: 0, ax: 0, psi: 0, t: 0, nb: 0, fl: 0, tx: 0, tz: 0, te: null, ts: 0 }), k = clamp(sp / 14, 0.12, 1);
    const r0 = Math.cos(ch), r1 = -Math.sin(ch), lat = (p.x - cx) * r0 + (p.z - cz) * r1, sd = lat >= 0 ? 1 : -1, down = p.kn >= 2 && p.kn <= 4;
    const out = (down ? 0.75 : 0.1 + 0.4 * Math.min(1, Math.abs(lat) / 0.8)) * sp * sd, on = down ? 0.75 : 0.99 + 0.12 * r();   // on ahead of the car, a little faster than it, and off to the side it caught them on (someone already on the ground is rolled out of its way)
    if (!p.kn || p.kn === 5) {      // on their feet: struck from in front or behind they go over backward or forward, from the side sideways, feet first either way
      const fd = (vx * Math.sin(p.h) + vz * Math.cos(p.h)) / sp, sw = (vx * Math.cos(p.h) - vz * Math.sin(p.h)) / sp;
      K.x = p.x; K.z = p.z; K.y = floor(p.x, p.z) + 0.95 * p.sc; K.th = 0; K.psi = p.h; K.ax = Math.abs(fd) > 0.7 ? 0 : 1;
      K.w = (K.ax ? (sw >= 0 ? 1 : -1) : (fd >= 0 ? -1 : 1)) * (2.6 + 6.5 * k) * (0.8 + 0.4 * r());
    } else K.w += (K.w >= 0 ? 1 : -1) * (1.5 + 3 * k);
    K.vx = vx * on + r0 * out; K.vz = vz * on + r1 * out; K.vy = down ? 1 + 1.2 * k : 1.3 + 2.3 * k; K.fl = 1; K.t = 0; K.nb = 0;
    p.kn = 1; p.imm = 0.45; p.hold = null; p.wait = 0; return true;
  }
  function wayBack(x, z) {        // the nearest point of a sidewalk (or, failing one near by, of a crossing) -> { e, s, x, z }
    let bd = 1e18, be = null, bs = 0, bx = x, bz = z;
    for (const e of FE) {
      if (Math.abs(e.mid[0] - x) > e.len / 2 + 45 || Math.abs(e.mid[1] - z) > e.len / 2 + 45 || !inside(e.mid)) continue; const Q = e.pts, cu = e.cum, pen = e.k ? 4 : 0;
      for (let i = 0; i + 1 < Q.length; i++) { const ax = Q[i][0], az = Q[i][1], ex = Q[i + 1][0] - ax, ez = Q[i + 1][1] - az, l2 = ex * ex + ez * ez || 1, u = clamp(((x - ax) * ex + (z - az) * ez) / l2, 0, 1), px = ax + ex * u, pz = az + ez * u, d = Math.hypot(px - x, pz - z) + pen; if (d < bd) { bd = d; be = e; bs = cu[i] + Math.sqrt(l2) * u; bx = px; bz = pz; } }
    }
    return be ? { e: be, s: bs, x: bx, z: bz } : null;
  }
  const MID = new THREE.Matrix4().makeTranslation(0, -0.95, 0);
  function fallen(p, i, dt, t) {  // one step for someone who has been knocked down (kn 1 to 4), and where every part of them is
    const K = p.k, sc = p.sc;
    if (p.kn <= 2) {
      const nx = K.x + K.vx * dt, nz = K.z + K.vz * dt; if (onGround(nx, nz)) { K.x = nx; K.z = nz; } else { K.vx *= -0.3; K.vz *= -0.3; }   // a wall, or the water's edge, stops them
      const g = floor(K.x, K.z) + ext(K.th, K.ax) * sc;
      if (p.kn === 1) {             // through the air
        K.vy -= 9.81 * dt; K.y += K.vy * dt; K.th += K.w * dt;
        if (K.y <= g) { K.y = g; if (K.vy < -1.6 && K.nb < 2) { K.nb++; K.vy *= -0.33; K.vx *= 0.58; K.vz *= 0.58; K.w *= 0.6; } else { p.kn = 2; K.vy = 0; } }   // down, and up off the ground again (twice at most)
      } else {                      // along the ground, coming to a stop flat on it
        const sp = Math.hypot(K.vx, K.vz), dec = Math.min(sp, 7.5 * dt); if (sp > 0) { K.vx -= K.vx / sp * dec; K.vz -= K.vz / sp * dec; }
        const flat = Math.round((K.th - Math.PI / 2) / Math.PI) * Math.PI + Math.PI / 2, d = flat - K.th; K.th += clamp(d, -7 * dt, 7 * dt); K.y = g; K.fl = Math.max(0, K.fl - dt * 2.5);
        if (sp < 0.15 && Math.abs(d) < 0.02) { p.kn = 3; K.t = p.act && p.act.pup ? 1 : 2.4 + r() * 2.4; K.vx = K.vz = 0; K.th = flat - Math.round(flat / (2 * Math.PI)) * 2 * Math.PI; K.fl = 0; }
      }
    } else if (p.kn === 3) { K.t -= dt; if (K.t <= 0) { p.kn = 4; K.t = 0; K.th0 = K.th; } }   // lying there
    else {                          // getting up: over 1.3 s, back onto their feet
      K.t += dt / 1.3; const u = Math.min(1, K.t), e = u * u * (3 - 2 * u); K.th = K.th0 * (1 - e); K.y = floor(K.x, K.z) + ext(K.th, K.ax) * sc;
      if (u >= 1) { const w = wayBack(K.x, K.z) || { e: p.e, s: clamp(p.s, 0, p.e.len), x: pointAt(p.e.pts, p.e.cum, clamp(p.s, 0, p.e.len))[0], z: pointAt(p.e.pts, p.e.cum, clamp(p.s, 0, p.e.len))[1] }; K.te = w.e; K.ts = w.s; K.tx = w.x; K.tz = w.z; p.kn = 5; p.x = K.x; p.z = K.z; p.h = K.psi; return false; }
    }
    p.x = K.x; p.z = K.z; p.road = onRoad(K.x, K.z);
    // the whole figure turned over by th about its middle (head over heels, or sideways), with its arms and legs thrown about while it is in the air
    const m = p.man, b = p.fit.build * sc, hy = sc * (p.fit.f ? 0.955 : 1); m.y = floor(K.x, K.z); m.flat = true; m.go = undefined;
    m.m.copy(mtx(K.x, K.y - 0.95 * (sc - hy) * Math.abs(Math.cos(K.th)), K.z, K.psi, b, hy, b, K.ax ? 0 : K.th, K.ax ? K.th : 0)).multiply(MID); MAN.limp(m.v, K.ax, K.fl, p.kn === 4 ? 1 - Math.min(1, K.t) : 1, t * 12 + i);
    return true;
  }
  const hot = [];                 // the round parts of the cars that could knock someone down this step: any that is sliding after a crash, or off the lanes and moving
  function update(dt, t) {
    hot.length = 0; for (const o of DYN) if (o.car && (o.car.kn === 1 || (o.car.free && o.v > 1.5))) hot.push(o);
    for (let i = 0; i < list.length; i++) {
      const p = list[i]; let moving = true; if (p.imm > 0) p.imm -= dt;
      if (hot.length && p.imm <= 0 && p.kn !== 1) for (const o of hot) {   // run into by one of those cars
        if (Math.abs(o.x - p.x) > 1.5 || Math.abs(o.z - p.z) > 1.5 || Math.hypot(o.x - p.x, o.z - p.z) > o.r + 0.4) continue; const c = o.car, kk = c.kn === 1, vx = kk ? c.kvx : Math.sin(c.h) * c.v, vz = kk ? c.kvz : Math.cos(c.h) * c.v, sp = Math.hypot(vx, vz);
        if (sp > 1.5 && knock(p, vx, vz, c.x, c.z, c.h)) { if (onCrash) onCrash('ped', sp, Math.hypot(p.x - P.x, p.z - P.z)); break; }
      }
      if (p.kn && p.kn < 5) { if (fallen(p, i, dt, t)) { if (p.kn !== 1 && p.imm <= 0 && Math.abs(p.x - P.x) < 45 && Math.abs(p.z - P.z) < 45) DYN.push({ x: p.x, z: p.z, r: 0.55, ped: true, p }); continue; } }   // (someone on the ground is still in the way of a car)
      if (p.act) {                  // someone a mission has put here: where they are sent, in a straight line (they are near the car, on open ground)
        const a = p.act; if (!a.on) { p.man.on = false; continue; } if (p.kn === 5) p.kn = 0; moving = false;
        if (a.pup) moving = a.mv > 0.25;   // the player, out of the car: put where the game has them each step (86_city.js), and only drawn here
        else if (a.to) {
          const dx = a.to[0] - p.x, dz = a.to[1] - p.z, d = Math.hypot(dx, dz), stp = p.sp * dt;
          if (d <= stp + 0.08) { p.x = a.to[0]; p.z = a.to[1]; a.to = null; if (a.then) { const f = a.then; a.then = null; f(p); } }
          else { const sx = dx / d * stp, sz = dz / d * stp; if (!a.gnd || onGround(p.x + sx, p.z + sz)) { p.x += sx; p.z += sz; } else if (onGround(p.x + sx, p.z)) p.x += sx; else if (onGround(p.x, p.z + sz)) p.z += sz;   /* (gnd: one who keeps out of walls, sliding along them: someone running after the player) */ let dh = Math.atan2(dx, dz) - p.h; while (dh > Math.PI) dh -= 2 * Math.PI; while (dh < -Math.PI) dh += 2 * Math.PI; p.h += dh * Math.min(1, dt * 9); moving = true; }
        } else { let dh = a.face - p.h; while (dh > Math.PI) dh -= 2 * Math.PI; while (dh < -Math.PI) dh += 2 * Math.PI; p.h += dh * Math.min(1, dt * 5); }
        if (!a.on) { p.man.on = false; continue; } p.road = onRoad(p.x, p.z) && !(a.pup && FOOT.above());
      } else if (p.kn === 5) {      // on their feet again: straight to the sidewalk, and on along it
        const K = p.k, dx = K.tx - p.x, dz = K.tz - p.z, d = Math.hypot(dx, dz), st = p.sp * dt;
        if (d <= st + 0.05) { p.kn = 0; p.e = K.te; p.s = K.ts; p.x = K.tx; p.z = K.tz; }
        else { p.x += dx / d * st; p.z += dz / d * st; let dh = Math.atan2(dx, dz) - p.h; while (dh > Math.PI) dh -= 2 * Math.PI; while (dh < -Math.PI) dh += 2 * Math.PI; p.h += dh * Math.min(1, dt * 6); }
      } else if (p.hold) { // waiting at the curb for a gap or the walk signal
        p.wait += dt; moving = false; if (mayCross(p, p.hold.e, t)) { p.e = p.hold.e; p.dir = p.hold.dir; p.s = p.dir > 0 ? 0 : p.e.len; p.hold = null; p.wait = 0; }
      } else {
        if (moving) p.s += p.dir * p.sp * dt;
        if (p.s < 0 || p.s > p.e.len) {
          const node = p.dir > 0 ? p.e.b : p.e.a, opts = (adj[node] || []).filter(e => e !== p.e);
          if (!opts.length) { p.dir = -p.dir; p.s = clamp(p.s, 0, p.e.len); }
          else {
            let tot = 0; const w = opts.map(e => { const far = e.a === node ? FN[e.b] : FN[e.a]; const k = (e.k ? 0.45 : 1) * (inside(far) ? 1 : 0.06); tot += k; return k; }); let x = r() * tot, ne = opts[0]; for (let k = 0; k < w.length; k++) { x -= w[k]; if (x <= 0) { ne = opts[k]; break; } }
            const nd = ne.a === node ? 1 : -1;
            if (ne.k && !mayCross(p, ne, t)) { p.hold = { e: ne, dir: nd }; p.s = clamp(p.s, 0, p.e.len); moving = false; }
            else { p.e = ne; p.dir = nd; p.s = nd > 0 ? 0 : ne.len; }
          }
        }
      }
      if (p.act) { }
      else if (p.kn === 5) p.road = onRoad(p.x, p.z);
      else { const q = pointAt(p.e.pts, p.e.cum, clamp(p.s, 0, p.e.len)); p.x = q[0]; p.z = q[1]; const th = (p.dir > 0 ? q[2] : q[2] + 180) * D2R; let dh = th - p.h; while (dh > Math.PI) dh -= 2 * Math.PI; while (dh < -Math.PI) dh += 2 * Math.PI; p.h += dh * Math.min(1, dt * 6); p.road = !!p.e.k && onRoad(p.x, p.z); if (!TEST.nogate) aside(p, dt); }
      const m = p.man, base = (p.road ? 0 : CURB) + (p.act ? LINKS.y(p.x, p.z) : 0), up = base - m.y, b = p.fit.build * p.sc, hy = p.sc * (p.fit.f ? 0.955 : 1); m.y = Math.abs(up) > 0.3 ? base : m.y + clamp(up, -1.4 * dt, 1.4 * dt); m.on = !(p.act && p.act.pup); m.flat = false;      // (up a curb, and down it. The player on foot is drawn as a figure of their own: 86_foot.js)
      const dy = MAN.move(m, dt, t, { on: moving, v: p.sp, run: !!p.act && moving && p.sp > 2.2, back: !!p.act && p.act.pup && P.v < 0, wave: !!p.act && p.act.wave && !moving, seed: i, fit: p.fit });      // (someone waiting to be picked up has an arm in the air)
      m.m.copy(mtx(p.x, m.y + dy * hy, p.z, p.h, b, hy, b));
      if ((p.road || (Math.abs(p.x - P.x) < 45 && Math.abs(p.z - P.z) < 45)) && !(p.act && p.act.pup && FOOT.above())) DYN.push({ x: p.x, z: p.z, r: 0.45, ped: true, p });   // in the way of the player's car, wherever it drives (and on the road, of everyone's)
    }
    if (typeof OUTDOORS !== 'undefined') OUTDOORS.step(dt);      // (and those who stand and sit before the places)
  }
  return { list, update, knock, ACT, cast, uncast, curbside, crossing, ways: () => ({ FE, FN, adj }), actors: () => list.slice(COUNT) };
})();
