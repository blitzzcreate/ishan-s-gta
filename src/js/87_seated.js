// =====================================================================================
// The player on a seat: the way to it, sitting down, sitting there, getting up again, and the camera meanwhile. How a figure holds itself is in MANNERS (87_manners.js). What there is to do on the seat is somebody
// else's business: eating out (87_dine.js), the sofa at home (87_dwell.js).
//   SEATED.mark(place, mark)     a seat of a room (INSIDE), in the meters of the town: { place, mark, x, z, up (the floor), h (radians), high, sort, at: [x, z] where one stands before sitting down, table }
//   SEATED.sit(seat, o)          go there and sit down -> whether that can be done. o: then() once they sit; before(next): what there is to do first, standing beside the chair (put down what one carries), next() goes on;
//                                stand: { top, edge, plate: [x, z] } nobody sits down: they stand there, at a counter (tote() -> what they hold, for MANNERS.tote), or, with { y, z } too (MANNERS.seat), at a high table, their hands on it; pose(F, dt, t): the hands and all that, every frame, after the seat's own pose; mood() -> { mood, look, talk } for MANNERS.sit;
//                                low() -> how much further down their eyes go (radians: at a plate); shot() -> a camera of one's own while it gives one back: { x, y, z, lx, ly, lz, fov } (town meters); back: where the first camera is instead ({ a, b, d, side, y, z, fov }); keys(code, e) -> whether that key was one of theirs; gone(): they have got up; views: which cameras there are
//   SEATED.up(then)              get up. SEATED.drop(): off the seat at once, whatever is going on
//   SEATED.on(), SEATED.state    '' 'walk' 'before' 'down' 'sit' 'up'
//   SEATED.pt(x, y, z)           a point as whoever sits there sees it (x to their right, y up from the seat, z ahead) -> [x, y, z] in the town (y: height)
//   SEATED.glide(secs)           the camera goes over to whatever is wanted next in so many seconds, from where it is now
//   SEATED.side                  on which side of them the camera is not: 1 to their right (there is room for whoever serves), -1 to their left
//   SEATED.view                  { k: 0 over the shoulder (or from above or from behind, where there is no room for that), 1 their own eyes, 2 from across the table, 3 low over the plate, toward whoever sits opposite, a, b: turned by hand, zoom }
//   SEATED.update(dt), SEATED.cam(dt)      each step, and once a picture
// =====================================================================================
const SEATED = (() => {
  const TAU = Math.PI * 2, wrap = a => { while (a > Math.PI) a -= TAU; while (a < -Math.PI) a += TAU; return a; }, ease = u => u * u * (3 - 2 * u), poses = () => typeof MANNERS !== 'undefined' && MANNERS;
  const S = { state: '', seat: null, o: {}, u: 0, t: 0, at: null, mix: 0, from: new Float32Array(48), chair: null, home: null, then: null };
  const F = () => FOOT.fig, tall = () => FOOT.fig.tall || 1;

  // ----------------------------------------------------------------------------- seats
  function mark(p, m) {
    const floor = p.hall && m.z !== undefined ? FOOT.feet - p.up : 0, on = q => floor && q && q.z !== undefined ? Object.assign({}, q, { z: q.z - floor, own: q }) : q;      // (in a hall with several levels heights are told from its lowest floor: they are taken from the one the player stands on)
    const w = p.toWorld(m.x, m.y), T = m.table !== undefined ? on(p.marks('table').find(t => t.id === m.table) || shelf(p, m)) : null, h = p.heading(m.h || 0), a = m.at ? p.toWorld(m.at[0], m.at[1]) : [w[0] + Math.sin(h) * 0.45, w[1] + Math.cos(h) * 0.45]; m = on(m);
    return { place: p, mark: m, floor, x: w[0], z: w[1], up: w[2] + floor, h, high: m.z === undefined ? 0.45 : m.z, sort: m.sort || 'chair', at: [a[0], a[1]], table: T };
  }
  // a bar or a sill has no mark of its own as a table: then it is the piece of it before the stool, as high as the nearest thing one could eat from
  function shelf(p, m) { const a = (m.h || 0) * D2R, q = m.plate || [m.x + Math.sin(a) * 0.42, m.y + Math.cos(a) * 0.42], o = p.marks('order').concat(p.marks('table')).map(t => [Math.hypot(t.x - q[0], t.y - q[1]), t.z]).filter(t => t[1] > m.z + 0.15 && t[1] < m.z + 0.45).sort((x, y) => x[0] - y[0])[0]; return { kind: 'table', bar: true, id: m.table, x: q[0], y: q[1], z: m.top || (o && o[0] < 6 ? o[1] : m.z + 0.30), w: 0.60, d: 0.40, h: m.h || 0 }; }
  const pt = (x, y, z, s = S.seat) => { const c = Math.cos(s.h), n = Math.sin(s.h); return [s.x + c * x + n * z, s.up + s.high + y, s.z - n * x + c * z]; };
  // the chair itself, if the room lets go of it: the nearest thing one sits on
  const CHAIR = /chair|stool/; function chairOf(s) { const r = s.place && s.place.room, near = r && r.near; if (!near || !/chair|stool/.test(s.sort)) return null; let b = null, bd = 0.35; for (const n of r.pack ? r.pack.props || [] : []) { if (!CHAIR.test(n)) continue; const c = near.call(r, n, s.mark.x, s.mark.y); if (!c) continue; const d = Math.hypot(c.position.x - s.mark.x, -c.position.z - s.mark.y); if (d < bd) { bd = d; b = c; } } return b; }

  // ----------------------------------------------------------------------------- sitting down and getting up
  function sit(seat, o = {}) {
    if (S.state || !poses() || !AFOOT || FOOT.ME.down) return false; Object.assign(S, { state: 'walk', seat, o, u: 0, at: o.stand ? Object.assign({ high: 0, tall: tall() }, o.stand) : MANNERS.seat(seat.mark, seat.table, tall()), chair: o.stand ? null : chairOf(seat), then: null, where: null }); S.home = S.chair ? S.chair.position.clone() : null; if (!o.stand && typeof GUESTS !== 'undefined' && GUESTS && GUESTS.keep) GUESTS.keep(seat.mark.own || seat.mark, true);
    FOOT.hold(true); view.k = Math.min(view.k, (o.views || (o.stand ? 3 : 4)) - 1); view.a = view.b = 0; view.zoom = 1; grab(); choose(); if (view.k === 2 && !o.stand) { S.state = 'sit'; if (close([0, 0.79, 0.09])) view.k = 0; S.state = 'walk'; d1 = 1; } glide(o.slow || 1.9);      // (the view of the last seat stays, unless there is no room for it here)
    const s = Math.sin(seat.h), c = Math.cos(seat.h), dx = P.x - seat.x, dz = P.z - seat.z, side = dx * c - dz * s, ahead = dx * s + dz * c, as = (seat.at[0] - seat.x) * c - (seat.at[1] - seat.z) * s, way = []; if (!o.stand && side * as < 0 && Math.abs(side) > 0.2) { const b = -0.75; way.push([seat.x + c * side + s * Math.min(ahead, b), seat.z - s * side + c * Math.min(ahead, b)], [seat.x + c * as * 1.1 + s * b, seat.z - s * as * 1.1 + c * b]); }      // (from the other side: round the back of the chair)
    way.push([seat.at[0], seat.at[1]]); const w0 = o.stand ? null : MANNERS.way(seat.mark, 0), down = () => { if (S.state !== 'walk' && S.state !== 'before') return; S.state = 'down'; S.u = 0; FOOT.ME.sits = true; keep(); }; S.long = o.stand ? 1 : MANNERS.long(seat.mark);
    FOOT.lead(way, { h: w0 && seat.place ? seat.place.heading(w0[3]) : seat.h, v: 1.25, then: () => { if (S.state !== 'walk') return; if (o.stand) { S.state = 'sit'; FOOT.ME.sits = true; keep(); const then = () => { if (S.state === 'sit' && o.then) o.then(); }; if (o.before) o.before(then); else then(); } else if (o.before) { S.state = 'before'; o.before(down); } else down(); } }); return true;
  }
  function keep() { S.from.set(F().v); S.mix = 1; }      // the pose they come from: the new one takes over from it softly
  // Where they stand once they are up: beside the seat, as ever; and where somebody stands there by now, or the others and the chairs leave no way on from it, the nearest spot of this room that is free and has one (FOOT.loosen looks from where the player is)
  function spot(s) {
    const R = FOOT.room; if (!R || !s.place || R.place !== s.place) return; const x = P.x, z = P.z; P.x = s.at[0]; P.z = s.at[1]; const q = FOOT.loosen(); P.x = x; P.z = z; if (q) { s.at = [q[0], q[1]]; s.mark = Object.assign({}, s.mark, { at: s.place.toRoom(q[0], q[1]), own: s.mark.own || s.mark }); }
  }
  function up(then) { if (S.state === 'walk' || S.o.stand) { drop(); if (then) then(); return true; } if (S.state !== 'sit') return false; S.then = then || null; spot(S.seat); S.state = 'up'; S.u = 1; keep(); if (S.o.rise) S.o.rise(); glide(1.1); return true; }
  function put(u, dt) {            // on the way between standing and sitting: where the figure is, and the chair with it
    const s = S.seat, p = s.place, f = F(), w = MANNERS.settle(f, u, s.mark, S.at, dt, S.t, { mood: 'easy' }), q = p ? p.toWorld(w[0], w[1]) : [w[0], w[1]]; soften(f); f.at(q[0], s.up + w[2], q[1], p ? p.heading(w[3]) : w[3]); f.show(true); S.where = [q[0], q[1]]; if (S.chair && w[4] !== undefined) { const h = (s.mark.h || 0) * D2R; S.chair.position.set(S.home.x - Math.sin(h) * w[4], S.home.y, S.home.z + Math.cos(h) * w[4]); }
  }
  function soften(f) { if (S.mix <= 0) return; const k = ease(S.mix); for (let i = 0; i < 48; i++) if (i !== 16) f.v[i] += (S.from[i] - f.v[i]) * k; }
  // whoever sits under the lamp over a table gets used to how bright its top is: the picture is a third of a stop darker then (53_interior.js)
  function dims(on) { const R = S.seat && S.seat.place && S.seat.place.room; if (R) R.seated = on && S.seat.table && !S.o.stand ? (todName === 'day' ? 0.92 : 0.8) : 1; }
  function over() { dims(false); if (S.chair && S.home) S.chair.position.copy(S.home); const s = S.seat; if (s && !S.o.stand && typeof GUESTS !== 'undefined' && GUESTS && GUESTS.keep) GUESTS.keep(s.mark.own || s.mark, false); bare(0); const o = S.o; if (o.stand) { F().look = null; FOOT.view.a = s.h; FOOT.view.still = 0.5; camInit = false; } S.state = ''; S.seat = S.chair = null; S.o = {}; FOOT.ME.sits = false; FOOT.hold(false); letGo(); if (o.gone) o.gone(); }
  function drop() { if (!S.state) return; const s = S.seat, was = S.state, a = AFOOT && s && was !== 'walk' && was !== 'before' && !S.o.stand; if (a) { spot(s); P.x = s.at[0]; P.z = s.at[1]; P.h = s.h; } F().hip = null; F().go = undefined; over(); if (a) FOOT.stay && FOOT.stay(); }
  function update(dt) {
    if (!S.state) return; if (!AFOOT || !S.seat || (S.seat.place && S.seat.place.state !== undefined && S.seat.place.state !== 'open')) { drop(); return; }
    S.t += dt; const s = S.seat, f = F(); FOOT.dress(); S.mix = Math.max(0, S.mix - dt / 0.35);
    if (S.state === 'down') { S.u = Math.min(1, S.u + dt / S.long); put(S.u, dt); P.x = s.x; P.z = s.z; P.h = s.h; if (S.u >= 1) { S.state = 'sit'; keep(); dims(true); if (view.k === 2 && close()) { view.k = 0; d1 = 1; glide(0.8); } if (S.o.then) S.o.then(); } }
    else if (S.state === 'up') { S.u = Math.max(0, S.u - dt / (S.long * 0.82)); put(S.u, dt); if (S.u <= 0) { const then = S.then; P.x = s.at[0]; P.z = s.at[1]; P.h = s.h; FOOT.ME.way = s.h; F().hip = null; f.go = undefined; FOOT.view.a = s.h; FOOT.view.still = 0.5; camInit = false; over(); const q = FOOT.free(P.x, P.z) ? null : FOOT.loosen(); if (q) FOOT.lead([[q[0], q[1]]], { v: 1.1, then: then || undefined }); else if (then) then(); } }      // (somebody has come there in the meantime: one step aside)
    else if (S.state === 'sit' && S.o.stand) { const m = S.o.mood ? S.o.mood() : null; f.look = m && m.look || S.at.y !== undefined && MANNERS.state(f).see || null; f.move(dt, S.t, { seed: 7 }); if (m && m.talk) MANNERS.speak(f, S.t, m.talk); MANNERS.tote(f, dt, S.t, S.o.tote ? S.o.tote() : {}); if (S.o.pose) S.o.pose(f, dt, S.t); soften(f); f.at(s.x, s.up, s.z, s.h); f.show(true); P.x = s.x; P.z = s.z; P.h = s.h; }
    else if (S.state === 'sit') { MANNERS.sit(f, dt, S.t, S.at, Object.assign({ mood: 'easy' }, S.o.mood ? S.o.mood() : null)); if (S.o.pose) S.o.pose(f, dt, S.t); soften(f); f.at(s.x, s.up + s.high, s.z, s.h); f.show(true); P.x = s.x; P.z = s.z; P.h = s.h; }
  }

  // ----------------------------------------------------------------------------- the camera
  const view = { k: 0, a: 0, b: 0, zoom: 1, drag: null, still: 0 }, NAMES = ['over the shoulder', 'your own eyes', 'across the table', 'low over the plate'], BASES = [[{ a: -1.02, b: -0.44, d: 1.12, side: 0.12, y: 0.74, z: 0.16, fov: 50 }, { a: 0, b: -0.34, fov: 64 }, { a: 0.34, b: -0.22, d: 1.42, y: 0.56, z: 0.14, fov: 37 }], [{ a: -0.62, b: -0.20, d: 1.55, side: 0.22, y: 1.42, z: 0.20, fov: 50 }, { a: 0, b: -0.22, fov: 64 }, { a: 0.62, b: -0.12, d: 1.55, y: 1.38, z: 0.10, fov: 38 }]], ABOVE = { a: -0.65, b: -1.15, d: 1.22, side: 0.17, y: 0.60, z: 0.19, fov: 52 }, BEHIND = { a: -0.55, b: -0.50, d: 1.12, side: 0.12, y: 0.74, z: 0.16, fov: 50 }, base = k => k === 0 && S.o.back ? S.o.back : k === 0 && S.spare ? S.spare : BASES[S.o.stand ? 1 : 0][k];      // (seated, and standing at a counter; back: from somewhere else behind them. ABOVE: down on them and their plate, past their head when it bows over it; and no farther back than the bench, behind which there are slats. BEHIND: past their shoulder again, but from farther behind, between them and whoever sits next to them)
  const now = { x: 0, y: 0, z: 0, lx: 0, ly: 0, lz: 0, fov: 50 }, old = Object.assign({}, now), KEYS = Object.keys(now); let blend = 1, span = 1, own = false, d1 = 1;
  function grab() { const c = camera, v = new THREE.Vector3(); c.getWorldDirection(v); Object.assign(now, { x: -c.position.x, y: c.position.y, z: c.position.z, lx: -(c.position.x + v.x * 1.2), ly: c.position.y + v.y * 1.2, lz: c.position.z + v.z * 1.2, fov: c.fov }); d1 = 1; own = true; }      // from where the camera is when somebody sits down
  function letGo() { own = false; }
  function glide(secs) { Object.assign(old, now); blend = 0; span = Math.max(0.01, secs); }
  const passes = (x, y, z) => { const r = FOOT.room; return !r || !r.passes || r.passes(x, y, z) === 1; };
  // the same for the look down from above. A room keeps the camera as far up from somebody who sits as from one who stands, and may tell of a bench as one box from the floor to the top of its back, with whoever sits on it inside: over the head of a neighbor, and over their own bench, it is free
  const overhead = (x, y, z) => {
    if (passes(x, y, z)) return true; const r = FOOT.room, s = S.seat, h = y - s.up; if (h < s.high + 0.86 || h > 1.95 || !passes(x, s.up + 1.97, z)) return false;
    const on = (k, x, z) => { const dx = x - k.x, dz = z - k.z; return Math.abs(dx * k.c - dz * k.s) < k.u + 0.12 && Math.abs(dx * k.s + dz * k.c) < k.v + 0.12; }; return !!r.bodies && r.bodies().some(q => q[2] > 0.23 && Math.hypot(q[0] - x, q[1] - z) < q[2] + 0.12) || !!r.blocks && r.blocks.some(k => on(k, s.x, s.z) && on(k, x, z));
  };
  function boom(p, dx, dy, dz, want, ok = passes) { let far = want; for (let d = 0.35; d <= want + 0.12; d += 0.1) if (!ok(p[0] - dx * d, p[1] - dy * d, p[2] - dz * d)) { far = Math.max(0.3, d - 0.14); break; } return far; }      // how far back from a point the camera can go
  function shot(dt) {              // where the camera is wanted: what the scene asks for, else the view that is chosen, turned as the player has turned it
    const q = S.o.shot && S.state === 'sit' ? S.o.shot(dt) : null; if (q) return q; const s = S.seat, B = base(Math.min(view.k, 2)), k = tall(), m1 = view.k === 1 ? 1 : flip, low = view.k === 1 && S.o.low ? S.o.low() : 0; bow += (low - bow) * (1 - Math.exp(-dt * 2.5)); const a = s.h + B.a * m1 + view.a + (view.k === 2 ? Math.PI : 0), b = clamp(B.b + view.b + (view.k === 1 ? bow : 0), -1.25, 0.9), cb = Math.cos(b), d = [Math.sin(a) * cb, Math.sin(b), Math.cos(a) * cb];
    if (view.k === 1 && S.state === 'sit') { const e = MANNERS.eyes(F()), p = pt(e[0], e[1], e[2] + 0.035); return { x: p[0], y: p[1], z: p[2], lx: p[0] + d[0], ly: p[1] + d[1], lz: p[2] + d[2], fov: B.fov / Math.sqrt(view.zoom) }; }
    if (view.k === 3) {      // beside the plate, on the side of the hand that rests, a hand's breadth over the table: the plate in front, the other side of the table and the room behind it
      const A = S.at, p = A.plate || [0, 0.45], y = (A.top || 0.74) - (A.high || 0), n = passes(...pt(p[0] - 0.42, y + 0.215, p[1] - 0.29)) ? -1 : 1, e = pt(p[0] + 0.33 * n, y + 0.215, p[1] - 0.29), t = pt(p[0] - 0.13 * n, y + 0.03, p[1] + 0.62), g = Math.atan2(t[0] - e[0], t[2] - e[2]) + view.a, h = clamp(Math.atan2(t[1] - e[1], Math.hypot(t[0] - e[0], t[2] - e[2])) + view.b, -1.1, 0.6), ch = Math.cos(h); return { x: e[0], y: e[1], z: e[2], lx: e[0] + Math.sin(g) * ch, ly: e[1] + Math.sin(h), lz: e[2] + Math.cos(g) * ch, fov: 57 / Math.sqrt(view.zoom) };
    }
    const r = [Math.cos(a), -Math.sin(a)], c = around(pt(0, (B.y || 0.8) * k, B.z || 0)), p = [c[0] + r[0] * (B.side || 0) * m1, c[1], c[2] + r[1] * (B.side || 0) * m1], want = (B.d || 1) / view.zoom, far = boom(p, d[0], d[1], d[2], want, B === ABOVE ? overhead : passes); d1 += (far / want - d1) * (far / want < d1 ? 1 - Math.exp(-dt * 14) : 1 - Math.exp(-dt * 3)); const m = want * d1, lift = 0.35 * clamp((0.8 - m) / 0.5, 0, 1);
    return { x: p[0] - d[0] * m, y: p[1] - d[1] * m + lift, z: p[2] - d[2] * m, lx: p[0] + d[0] * 0.4, ly: p[1] + d[1] * 0.4, lz: p[2] + d[2] * 0.4, fov: B.fov };
  }
  // what the camera goes round: them, while they are still on the way; then the seat
  function around(c) { if (S.state === 'sit') return c; const w = S.state === 'walk' || S.state === 'before' ? [P.x, P.z] : S.where || [P.x, P.z], u = S.state === 'down' || S.state === 'up' ? ease(clamp(S.u * 1.15 - 0.15, 0, 1)) : 0, y = S.seat.up + 1.36 * tall(); return [lerp(w[0], c[0], u), lerp(y, c[1], u), lerp(w[1], c[2], u)]; }
  // through their own eyes, or with the camera close behind them, the head is not in the picture, only its shadow
  // to which side of them there is more room for the camera (a wall on their right: then it stands on their left). Where it would come so close over that shoulder that their head has to be taken out of the picture, it is the other side; and with somebody's head on
  // one side and the wall, or another head, on the other, it looks down on them and their table from above. Where something hangs over them (the lanterns over the bar at a window), it looks from behind, between two heads
  let flip = 1, bow = 0; function choose() {
    const s = S.seat, k = tall(), free = (B, m, turn = 0, side = 0) => { const a = s.h + B.a * m + turn, cb = Math.cos(B.b), c = pt(0, B.y * k, B.z || 0), e = side * m; return boom([c[0] + Math.cos(a) * e, c[1], c[2] - Math.sin(a) * e], Math.sin(a) * cb, Math.sin(B.b), Math.cos(a) * cb, B.d, B === ABOVE ? overhead : passes) / B.d; };
    const all = m => free(base(0), m) + free(base(2), m, Math.PI), fits = (B, m, least) => free(B, m, 0, B.side) > least; S.spare = null; flip = all(-1) > all(1) + 0.08 ? -1 : 1; if (S.o.stand || fits(base(0), flip, 0.64)) return;
    if (fits(base(0), -flip, 0.64)) flip = -flip; else if (s.table) for (const B of [ABOVE, BEHIND]) for (const m of [flip, -flip]) if (fits(B, m, 0.8)) { flip = m; S.spare = B; return; }
  }
  let bared = 0; function bare(k) { if (k === bared) return; bared = k; if (F().bare) F().bare(k); }
  function cam(dt) {
    if (!own || !S.state) return false; if (view.still > 0) view.still -= dt; const w = shot(dt); blend = Math.min(1, blend + dt / span); const k = ease(blend); for (const q of KEYS) now[q] = blend >= 1 ? w[q] : lerp(old[q], w[q], k);
    camera.up.set(0, 1, 0); camera.position.set(-now.x, now.y, now.z); camera.lookAt(-now.lx, now.ly, now.lz); if (Math.abs(camera.fov - now.fov) > 0.02) { camera.fov = now.fov; camera.updateProjectionMatrix(); } camera.near = 0.03; if (camera.near !== camera._n) { camera._n = camera.near; camera.updateProjectionMatrix(); }
    camPos.copy(camera.position); GU.uSee.value.set(0, 0, 0, 0); if (S.state !== 'walk') { const e = MANNERS.eyes(F()), w = S.state === 'sit' || !S.where ? null : S.where, p = w ? [w[0], S.seat.up + 1.62 - 0.4 * S.u, w[1]] : pt(e[0], e[1], e[2] - 0.07); bare(clamp((0.70 - Math.hypot(p[0] - now.x, p[1] - now.y, p[2] - now.z)) / 0.16, 0, 1)); } else bare(0); return true;
  }

  // ----------------------------------------------------------------------------- keys and mouse
  // (from across the table only where there is room for it: at a bar before a window, or before a kitchen, the camera would hang so close before their face that the head has to go: then the next view comes at once)
  const close = (e = MANNERS.eyes(F())) => { const w = shot(9), p = pt(e[0], e[1], e[2] - 0.07); return Math.hypot(p[0] - w.x, p[1] - w.y, p[2] - w.z) < 0.70; };
  function next() { const n = Math.min(S.o.stand ? 3 : 4, S.o.views || 4); view.a = view.b = 0; view.zoom = 1; do { view.k = (view.k + 1) % n; d1 = 1; } while (view.k === 2 && S.state === 'sit' && close()); d1 = 1; glide(0.8); return NAMES[view.k]; }
  const THROUGH = new Set(['KeyT', 'KeyZ', 'KeyB', 'KeyH']);      // (the time of day, the sound, the traffic, the help: as ever)
  function key(e) {                // -> whether it is dealt with
    if (!S.state) return false; const c = e.code; if (THROUGH.has(c)) return false; if (S.o.keys && !e.repeat && S.o.keys(c, e)) return true; if (e.repeat) return true;
    if (c === 'KeyC') next(); else if (c === 'KeyF' || c === 'Escape' || (c === 'KeyE' && !S.o.keys)) up(); return true;
  }
  const mine = e => S.state && own && MODE === 'drive' && !(e.target.closest && e.target.closest('button,a,input'));
  addEventListener('pointerdown', e => { if (!mine(e)) return; if (S.o.down && S.o.down(e)) return; view.drag = { x: e.clientX, y: e.clientY }; document.body.classList.add('looking'); });
  addEventListener('pointermove', e => { if (!S.state) return; if (S.o.move) S.o.move(e); const g = view.drag; if (!g) return; const k = camera.fov * D2R / innerHeight * 1.6; view.a = clamp(view.a + (e.clientX - g.x) * k * (view.k === 1 ? -1 : -1) * -1, -2.6, 2.6); view.b = clamp(view.b - (e.clientY - g.y) * k, -0.85, 1.1); g.x = e.clientX; g.y = e.clientY; view.still = 3; });
  addEventListener('wheel', e => { if (!mine(e)) return; view.zoom = clamp(view.zoom * Math.exp(-clamp(e.deltaY, -120, 120) * 0.0014), 0.7, 2.2); }, { passive: true });
  for (const n of ['pointerup', 'pointercancel', 'blur']) addEventListener(n, () => { if (view.drag) { view.drag = null; document.body.classList.remove('looking'); } });
  if (typeof INSIDE !== 'undefined' && INSIDE) INSIDE.on('close', p => { if (S.state && S.seat.place === p) drop(); });
  return { mark, sit, up, drop, pt, glide, view, update, cam, key, next, NAMES, on: () => !!S.state, get state() { return S.state; }, get seat() { return S.seat; }, get at() { return S.at; }, get now() { return now; }, get side() { return -flip; }, S };
})();
