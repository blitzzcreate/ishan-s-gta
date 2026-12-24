// =====================================================================================
// People before the places: somebody who waits at the door with a phone, two who stand under the awning and talk, people who look into a shop window or read the menu beside a door, guests at the tables on the sidewalk.
// They are the people of the rooms (GUESTS.Room, GUESTS.One, MANNERS) in the space of the place they belong to, whether its room is there just now or not; out here y is below 0. They are drawn with the people of the street, in its light
// and with its shadows. How many there are goes by the kind of place and the time of day.
//   OUTDOORS.step(dt)         before the cars are moved: whoever is near is in the way of the player's car like everybody on the street (DYN), steps aside if it comes at them, and goes down if it hits them
//   OUTDOORS.update(dt), OUTDOORS.frame()
//   OUTDOORS.near(x, z)       [[x, z], ...]: those within a few steps of a point of the town, for the player on foot
//   OUTDOORS.count()          how many are about
// For show: there is nobody where TEST.nogate is set.
// =====================================================================================
const OUTDOORS = (() => {
  const none = { step() { }, update() { }, frame() { }, near: () => [], count: () => 0, stoops: new Map(), clear() { } }; if (TEST.nogate || !PEOPLE.on || !GUESTS || !GUESTS.Room) return none;
  const { Room, thing, hour } = GUESTS, COME = 78, GO = 108, MOST = 15, pick = (r, L) => L[Math.min(L.length - 1, Math.floor(r() * L.length))], wrap = d => ((d % 360) + 540) % 360 - 180;
  const ALL = new Map(), DOWN = [], FIELD = [[-90, -45], [90, -45], [90, 0], [-90, 0]];
  // how likely one finds somebody who waits, two who talk, somebody at the window: [by day, at sunset, at night]
  const LIFE = { cafe: [[0.35, 0.30, 0.08], [0.45, 0.40, 0.10], [0.22, 0.20, 0.05]], food: [[0.25, 0.45, 0.25], [0.28, 0.50, 0.30], [0.28, 0.40, 0.14]], pub: [[0.18, 0.45, 0.50], [0.22, 0.55, 0.62], [0.05, 0.10, 0.05]], scoop: [[0.30, 0.40, 0.18], [0.50, 0.60, 0.25], [0.30, 0.35, 0.10]], shop: [[0.20, 0.16, 0.02], [0.22, 0.24, 0.06], [0.62, 0.62, 0.22]] };
  const group = k => /boutique|street|shop|levi|people/.test(k) ? 'shop' : /cafe|coffee|bakery|zoka|ladro|thruline/.test(k) ? 'cafe' : /scoop|gelato|sirena/.test(k) ? 'scoop' : /pub|bar|palmers|matador/.test(k) ? 'pub' : 'food', count = () => { let n = 0; for (const S of ALL.values()) n += S.folk.length; return n; };
  const where = o => { const e = o.c.m.elements; return [e[12], e[14]]; };

  // the place as it is from the sidewalk: nothing of its room, what stands before it
  function before(p) {
    const f = (p.room || p.o.room).front, G = new THREE.Group(), M = (typeof SIDEWALK !== 'undefined' && SIDEWALK && SIDEWALK.marks ? SIDEWALK.marks(p) : null) || []; G.position.set(-p.x0, p.up, p.z0); G.rotation.set(0, -p.h, 0); scene.add(G); G.updateMatrixWorld(true);
    return { id: p.id + ' outside', name: p.name + ' (outside)', poi: p.poi, kind: p.kind, G, front: { }, gate: p.gate, room: { w: 180, d: 1, front: f, solid: M.solid || M.filter(m => m.box || m.wall), outline: FIELD }, marks: k => M.filter(m => !k || m.kind === k), toWorld: (x, y, z) => p.toWorld(x, y, z), toRoom: (x, z) => p.toRoom(x, z), heading: h => p.heading(h), prop: () => null, part: () => null, door() { } };
  }
  class Stoop extends Room {
    constructor(p) { const q = before(p); super(q, { out: true, up: p.up, crowd: typeof FLEET !== 'undefined' && FLEET && FLEET.crowd || null }); this.of = p; const g = q.room.front.glass; this.glass = [g[0] + 0.35, g[1] - 0.35]; this.half = (q.room.front.door[1] - q.room.front.door[0]) / 2;
      // a bench by the wall has no table: whoever sits there just sits, two together if there is room
      for (const s of this.seats) if (!s.tab && !s.used) { s.used = true; const n = this.seats.find(o => !o.tab && !o.used && Math.hypot(o.x - s.x, o.y - s.y) < 0.95); if (n) n.used = true; this.tables.push({ t: { x: s.x, y: s.y, z: s.z }, bare: true, id: 'bench', x: s.x, y: s.y, z: s.z, party: null, seats: n ? [s, n] : [s] }); }
      this.nextT = 12 + 40 * this.r(); }
    inside() { if (!AFOOT || INSIDE.at) return false; const [x, z] = this.of.toWorld(...this.door); return Math.abs(x - P.x) + Math.abs(z - P.z) < 22; }      // (whether the player is about)
    // whether somebody can stand there: on the sidewalk, clear of trees, posts, tables and people, and not where people walk
    fits(x, y) {
      const [gx, gz] = this.of.toWorld(x, y); if (!onGround(gx, gz) || onRoad(gx, gz) || this.solid.gap(x, y) < 0.24 || this.p.marks('over').some(m => Math.hypot(m.x - x, m.y - y) < m.r + 0.2)) return false;      // (over: a basket of flowers that hangs there at the height of a head)
      const i = Math.floor(gx / 6), k = Math.floor(gz / 6); for (let a = -1; a <= 1; a++) for (let b = -1; b <= 1; b++) for (const o of OGRID.get((i + a) + ',' + (k + b)) || []) if (Math.hypot(o.x - gx, o.z - gz) < o.r + 0.32) return false;
      const c = PEDS.curbside(gx, gz); if (c && Math.hypot(c.x - gx, c.z - gz) < 0.6) return false; for (const p of PEDS.actors()) if (p.act.on && Math.hypot(p.x - gx, p.z - gz) < 1.3) return false; for (const S of ALL.values()) for (const o of S.folk) { const q = where(o); if (Math.hypot(q[0] - gx, q[1] - gz) < 0.75) return false; } return true;
    }
    // a spot for each of those who are to stand there: [x, y, h]
    spotsFor(what) {
      const r = this.r, W = -this.wall, u0 = this.half, marks = this.p.marks('idle').filter(m => m.role === 'stand'); for (let n = 0; n < 9; n++) {
        if (what === 'waiting') { const m = marks.length && r() < 0.5 ? pick(r, marks) : null, side = r() < 0.5 ? -1 : 1, q = m ? [m.x, m.y, m.h] : [...this.gated(side * (u0 + 0.50 + 0.7 * r()), W - 0.36 - 0.2 * r()), 180 + 80 * (r() - 0.5) - side * 15]; if (this.fits(q[0], q[1])) return [q]; }
        else if (what === 'talking') { const m = marks.length && r() < 0.7 ? pick(r, marks) : null, side = r() < 0.5 ? -1 : 1, a = m ? [m.x, m.y] : this.gated(side * (u0 + 0.7 + 2.6 * r()), W - 0.62 - 0.5 * r()), d = 0.80 + 0.18 * r(), t = 90 + 50 * (r() - 0.5), b = [a[0] + Math.sin(t * D2R) * d, a[1] + Math.cos(t * D2R) * d]; if (Math.abs(this.off(...b)[0]) > u0 + 0.45 && this.fits(...a) && this.fits(...b)) return [[...a, t + 22 * (r() < 0.5 ? 1 : 0.2)], [...b, t + 180 - 22 * (r() < 0.5 ? 1 : 0.2)]]; }
        else { const x = lerp(this.glass[0], this.glass[1], r()), y = W - 0.72 - 0.35 * r(), two = r() < 0.38, d = r() < 0.5 ? 0.62 : -0.62; if (Math.abs(this.off(x, y)[0]) < u0 + 0.35 || !this.fits(x, y)) continue; const A = [x, y, 24 * (r() - 0.5)]; if (two && x + d > this.glass[0] - 0.4 && x + d < this.glass[1] + 0.4 && this.fits(x + d, y - 0.05)) return [A, [x + d, y - 0.05, d > 0 ? -16 : 16]]; return [A]; }
      } return null;
    }
    // somebody who does that: there already, or on their way along the sidewalk (walk)
    * begin(what, walk) {
      if (count() >= MOST) return false; const S = this.spotsFor(what); if (!S) return false; const r = this.r, W = walk ? this.walks.filter(w => !this.seen([...this.gated(w.side * w.len, w.v), 1])) : []; if (walk && !W.length) return false; const w = walk ? pick(r, W) : null;
      const L = []; for (const q of S) { const o = this.add({ alone: S.length < 2, out: true }); if (o) { o.c.on = false; L.push(o); } yield; } if (!L.length) return false; if (L[1]) { L[0].mate = L[1]; L[1].mate = L[0]; } let ready = 0;
      L.forEach((o, i) => { o.c.on = true; const q = S[i], start = () => { if (++ready === L.length) this[what](L[0], L[1]); }; o.has = {}; if (!w) { o.x = q[0]; o.y = q[1]; o.h = q[2]; o.z = this.ground(o); o.lie(); start(); return; } [o.x, o.y] = this.gated(w.side * (w.len - 0.8 * i), w.v - 0.15 * i); o.h = this.toDoor(w.side); o.z = this.ground(o); const u = this.off(q[0], q[1])[0]; const a = this.gated(u + w.side * 0.5, w.v), b = [q[0], q[1]]; o.way(this.solid.clear(a, b) ? [a, b] : [a, ...this.solid.round(a, b)], start); o.path.h = q[2]; o.lie(); }); return true;
    }
    ground(o) { const [gx, gz] = this.of.toWorld(o.x, o.y); return (onRoad(gx, gz) ? 0 : CURB) + LINKS.y(gx, gz) - this.up; }
    * filling() {
      const r = this.r, L = LIFE[group(this.kind)], h = hour(); if (!this.p.poi) return; if (far(this.of) < 34 && this.seen([...this.door, 1.2])) { this.quick = 2; this.nextT = 1 + 2 * r(); return; }      // (nobody comes out of nothing before somebody's eyes, say when a car stops there: they come along the sidewalk)
      for (const T of this.tables) if (count() < MOST + 8 && r() < (T.bare ? [0.35, 0.3, 0.08] : [0.55, 0.6, 0.18])[h]) yield * this.party(T, Math.min(T.seats.length, r() < 0.25 ? 1 : r() < 0.85 ? 2 : 3));
      for (const [i, k] of ['waiting', 'talking', 'looking'].entries()) if (r() < L[i][h]) yield * this.begin(k, false);
    }
    come() { const r = this.r, L = LIFE[group(this.kind)], h = hour(), free = this.tables.filter(T => !T.party && T.seats.every(s => !s.who)); if (free.length && r() < 0.5 && count() < MOST + 8) return super.come(); const k = r() < 0.4 ? 0 : r() < 0.6 ? 1 : 2; return r() < L[k][h] * 1.4 && !this.folk.some(o => o.what === k) ? this.todo.push(this.begin(['waiting', 'talking', 'looking'][k], true)) : 0; }
    // ---- what stands on the tables and who brings it comes from the room inside, while it is there; else it is something plain, seen from afar
    get room() { const R = GUESTS.rooms.get(this.of); return R && R.real ? R : null; }
    dish(m) { const R = this.room, t = R && m.prop ? R.dish(m) : null; if (t) return t; const o = thing(this, m.ours); if (o) { o.prop = m.prop; o.plain = true; } return o; }
    size(name, sort) { const R = this.room; return R ? R.size(name, sort) : super.size(name, sort); }
    job(j) { const R = this.room; return !!R && R.job(j); } get lib() { return this.room || this; }
    better() {      // (the plain ones give way to the real ones as soon as those are there, and come back when they are gone)
      for (const P of this.parties) for (const o of P.L) if (o.how === 'sit' && o.has) for (const k of ['drink', 'dish']) { const t = o.has[k], m = o.meal && o.meal[k]; if (!t || !m || !t.at3 || o.hold[1] === t || o.hold[-1] === t || o.bit) continue; if (!t.gone && !(t.plain && this.room && m.prop)) continue; const n = t.now, u = n && this.room ? thing(this.room, n) : this.dish(m); if (!u || u.plain && t.plain) { if (u) u.free(); continue; } u.prop = m.prop; u.now = n; u.turn3 = t.turn3; u.at3 = t.at3; u.at(t.at3[0], t.at3[1], t.at3[2], o.h + 180 + (t.turn3 || 0)); t.free(); o.has[k] = u; }
    }
    update(dt) { super.update(dt); if (this.tables.length && (this.betterT = (this.betterT || 0) - dt) < 0) { this.betterT = 0.9; this.better(); } }
    // (nothing to eat and drink where there is no table)
    * party(T, n, seat) { const P0 = this.parties.length, k = yield * super.party(T, n, seat); if (T.bare) for (const P of this.parties.slice(P0)) this.plain(P, 'after'); return k; }
    begun(P) { if (P.T.bare) this.plain(P, 'after'); else super.begun(P); }
    plain(P, phase) { for (const o of P.L) { P.clear(o); o.meal = { drink: null, dish: null, how: null }; if (o.hold[1] && o.hold[1].mine) o.grab(1, null); } P.asked = P.brought = true; P.go(phase, this.r()); P.left = 60 + 160 * this.r(); }
    into(side, v, s) { const u = this.off(s.at[0], s.at[1])[0]; return [this.gated(u + side * 0.6, v)]; }      // (to a table out here nobody goes through the door)
    exit(o, side) {
      const W = this.walks; o.do = null; o.talk = 0; o.see = null; o.mate = null; if (o.party) o.party.clear(o); if (!W.length) { this.vanish(o); return; } const w = W.find(q => q.side === side) || pick(this.r, W), u = this.off(o.x, o.y)[0], on = u * w.side; for (const m of [1, -1]) if (o.hold[m] && o.hold[m].mine && o.hold[m].name === 'phone' && this.r() < 0.6) { o.hold[m].free(); o.hold[m] = null; o.tote(); }
      o.go(this.gated(u + w.side * 0.7, w.v), undefined, () => o.way([this.gated(w.side * Math.max(w.len, on + 1.5), w.v)], () => this.vanish(o)));
    }
    // ---- waiting, with the phone; now and then a look up and down the street
    waiting(o) {
      const r = o.r, t = thing(this, 'phone'), down = () => o.to([0.05, 1.22 * o.tall, 0.30]); o.what = 0; if (t) { t.mine = true; o.hold[1] = t; o.tote(); } let left = 4 + 10 * r(), up = false, spot = null; o.see = down; o.stays = 70 + 200 * r();
      o.do = dt => { if (o.how !== 'stand') return; if ((left -= dt) < 0) { up = !up; left = up ? 1.2 + 2.4 * r() : 5 + 14 * r(); const a = (o.h + (r() < 0.5 ? -1 : 1) * (25 + 40 * r())) * D2R; spot = [o.x + Math.sin(a) * 14, o.y + Math.cos(a) * 14, 1.5]; o.see = up ? () => this.new() || spot : down; } if ((o.stays -= dt) < 0) this.exit(o); };
    }
    // ---- two who talk: turns of it, a laugh, a silence
    talking(a, b) {
      a.what = 1; if (!b) { this.waiting(a); return; } b.what = 1; const r = this.r, L = [a, b]; let t = 0, who = null, gone = false; a.stays = 60 + 220 * r();
      a.do = dt => {
        if (gone) return; if (b.gone || (a.stays -= dt) < 0) { gone = true; const s = r() < 0.5 ? -1 : 1; for (const o of L) if (!o.gone) { o.smile = 0; this.exit(o, s); } return; }
        if ((t -= dt) < 0) { const q = r(), laugh = q < 0.15 && who; who = laugh ? null : q < 0.86 ? (who === a ? b : who === b ? a : pick(r, L)) : null; t = laugh ? 1.5 + 1.6 * r() : who ? 1.8 + 6.5 * r() * r() : 1 + 2.5 * r(); for (const o of L) { o.talk = o === who ? 0.85 : 0; o.smile = laugh ? 0.75 : 0; } }
        for (const o of L) if ((o.eye = (o.eye || 0) - dt) < 0) { const m = o === a ? b : a, q = o.r(); o.eye = 1 + 3.2 * o.r(); if (o.glance > 0 && this.newT > 0) { o.glance = 0; o.see = () => this.new() || m.face(); } else if (q < (o.talk ? 0.72 : 0.86)) o.see = () => m.gone ? null : m.face(); else { const s = (o.h + 90 * (o.r() - 0.5)) * D2R; o.see = [o.x + Math.sin(s) * 9, o.y + Math.cos(s) * 9, 0.7 + o.r()]; } }
      };
    }
    // ---- before a window: one thing after the other, a step to the side, on
    looking(a, b) {
      a.what = 2; const r = this.r, L = b ? [a, b] : [a]; let n = 1 + Math.floor(3 * r()), stay = 6 + 14 * r(), busy = false; if (b) b.what = 2;
      const eye = o => { const x = o.x + (o.r() - 0.5) * 1.8, z = 0.65 + 1.1 * o.r(); return [clamp(x, this.glass[0], this.glass[1]), 0.5 + 0.6 * o.r(), z]; };
      a.do = dt => {
        if (busy) return; for (const o of L) if ((o.eye = (o.eye || 0) - dt) < 0) { o.eye = 1.1 + 2.8 * o.r(); const m = o.mate; if (m && !m.gone && o.r() < 0.28) { o.see = () => m.gone ? null : m.face(); o.talk = o.r() < 0.6 ? 0.75 : 0; } else { o.talk = m && o.r() < 0.3 ? 0.7 : 0; o.see = eye(o); } }
        if ((stay -= dt) > 0) return; const d = (r() < 0.5 ? -1 : 1) * (0.9 + 0.9 * r()), S = L.map(o => [o.x + d, o.y]), ok = n-- > 0 && S.every(q => q[0] > this.glass[0] && q[0] < this.glass[1] && Math.abs(this.off(...q)[0]) > this.half + 0.35 && this.solid.gap(...q) > 0.24);
        for (const o of L) o.talk = 0; if (!ok) { busy = true; const s = r() < 0.5 ? -1 : 1; for (const o of L) if (!o.gone) this.exit(o, s); return; } busy = true; stay = 6 + 16 * r(); let there = 0; L.forEach((o, i) => o.go(S[i], 24 * (r() - 0.5), () => { if (++there === L.length) busy = false; }));
      };
    }
    // ---- a car comes at them: out of its way, whatever they were doing; and on
    dodge(o, dx, dz) {
      if (o.rush || o.gone) return; const [gx, gz] = where(o), ok = k => { const x = gx + dx * k, z = gz + dz * k; return onGround(x, z) && !onRoad(x, z); }, k = ok(1.7) ? 1.7 : ok(1) ? 1 : ok(-1.7) ? -1.7 : 0; o.rush = 2.7; o.do = null; o.talk = 0; o.smile = 0; const m = o.mate; o.mate = null; if (m) m.mate = null;
      const [x, y] = this.of.toRoom(gx + dx * k, gz + dz * k); o.see = () => this.player(); o.up(() => { o.way([[x, y]], () => { o.rush = 0; o.wait(1.6 + 1.5 * o.r(), () => this.exit(o)); }); });
    }
  }

  // ----------------------------------------------------------------------------- hit by a car: somebody of the street's own takes over (PEDS.cast), who can be thrown and get up again
  function fall(o) {
    const [x, z] = where(o), p = PEDS.cast({ x, z, h: o.R.of.heading(o.h), look: [o.w.top || 0x333333, o.w.legs || 0x222222, o.w.skin || 0xd9a47e, o.w.hair || 0x222222, o.w.shoes || 0x222222, 1], sc: o.tall, sp: 1.25, tag: 'outside' }); if (!p) return null; p.man.who = o.w; p.fit = Object.assign({}, p.fit, { f: o.w.f ? 1 : 0, build: 1 }); DOWN.push({ p, a: p.act, t: 0, hit: false });
    if (o.party) { o.party.clear(o); const L = o.party.L; if (L.includes(o)) L.splice(L.indexOf(o), 1); if (!L.length) o.R.gone(o.party); o.party = null; } if (o.mate) o.mate.mate = null; o.leave(); return p;
  }
  function getUp(dt) {
    for (const q of DOWN.slice()) {
      const { p, a } = q, end = () => { DOWN.splice(DOWN.indexOf(q), 1); }; if (p.act !== a) { end(); continue; } if (p.kn) { q.hit = true; continue; } q.t += dt; if (!q.hit) continue; if (!q.sent) { q.sent = true; const c = PEDS.curbside(p.x, p.z), f = Math.sin(p.h) >= 0 ? 1 : -1; a.to = c ? [c.x, c.z] : null; a.then = () => { const e = c && c.e, d = e ? pointAt(e.pts, e.cum, clamp(c.s + f * 60, 0, e.len)) : null; if (d) a.to = [d[0], d[1]]; }; }
      if (q.t > 6 && (Math.hypot(p.x - P.x, p.z - P.z) > 70 || q.t > 60)) { PEDS.uncast(p); p.man.who = null; end(); }
    }
  }

  // ----------------------------------------------------------------------------- the whole
  let wait = 0, town = null; const far = p => { const [x, z] = p.at0 || (p.at0 = p.toWorld((p.o.room.front.door[0] + p.o.room.front.door[1]) / 2, 0)); return Math.hypot(x + camera.position.x, z - camera.position.z); };      // (from where one looks: the scene's x runs the other way)
  const safe = (S, f) => { try { f(); } catch (e) { console.error('The people before ' + S.of.name + ' have been sent home', e); shut(S); S.of.stoop = -1; } };
  function shut(S) { ALL.delete(S.of); try { S.free(); } catch (e) { } scene.remove(S.p.G); }
  function clear() { for (const S of [...ALL.values()]) shut(S); for (const q of DOWN) q.p.man.who = null; DOWN.length = 0; }
  function look() {
    for (const S of [...ALL.values()]) if (far(S.of) > GO) shut(S); const L = INSIDE.of(TOWN.id).filter(p => p.stoop !== -1 && !ALL.has(p) && far(p) < COME).sort((a, b) => far(a) - far(b)), p = L[0]; if (p && GUESTS.left > 0) GUESTS.spend(() => { let S = null; try { S = new Stoop(p); } catch (e) { console.error(e); p.stoop = -1; return; } ALL.set(p, S); safe(S, () => S.fill()); });
  }
  TOWN_HOOKS.push(() => clear());
  return {
    stoops: ALL, count, clear, near(x, z) { const L = []; for (const S of ALL.values()) for (const o of S.folk) { const q = where(o); if (Math.abs(q[0] - x) < 3 && Math.abs(q[1] - z) < 3) L.push(q); } return L; },
    step(dt) {
      if (!ALL.size && !DOWN.length) return; getUp(dt); const s = Math.sin(P.h), c = Math.cos(P.h), v = P.v, drives = !AFOOT && Math.abs(v) > 1.9; for (const S of ALL.values()) { if (far(S.of) > 60) continue; for (const o of S.folk) {
        const [x, z] = where(o), dx = x - P.x, dz = z - P.z; if (Math.abs(dx) > 45 || Math.abs(dz) > 45) continue; if (!o.px) o.px = { kn: 0, imm: 0, x, z, swap: () => fall(o) }; o.px.x = x; o.px.z = z; DYN.push({ x, z, r: 0.42, ped: true, p: o.px });
        if (drives) { const on = (dx * s + dz * c) * Math.sign(v), lat = dx * c - dz * s; if (on > 0 && on < 3.2 + Math.abs(v) * 0.85 && Math.abs(lat) < 1.75) S.dodge(o, c * (lat >= 0 ? 1 : -1), -s * (lat >= 0 ? 1 : -1)); }
      } }
    },
    update(dt) {
      const on = world.visible && MODE !== 'race' && MODE !== 'garage'; if (TOWN !== town) { clear(); town = TOWN; wait = 0; } if (!on) { if (ALL.size) clear(); return; } if ((wait -= dt) < 0) { wait = 0.15; look(); }
      for (const S of [...ALL.values()]) safe(S, () => S.update(dt));
    },
    frame() { }, now() { for (let n = 0; n < 40; n++) { const k = ALL.size; for (const p of INSIDE.of(TOWN.id)) if (p.stoop !== -1 && !ALL.has(p) && far(p) < COME) { const S = new Stoop(p); ALL.set(p, S); S.fill(); } for (const S of ALL.values()) { S.all(); for (const o of S.folk) o.c.born = 0; } if (ALL.size === k) break; } }
  };
})();
