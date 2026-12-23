// =====================================================================================
// On the road from one town to the next. What a car drives on out there is in 15_links.js, what stands beside it in 88_roadside.js. This is what
// happens on the way. Somewhere in the middle, where neither town can be seen, the one is changed for the other, and everything on the road (the
// player's car, the camera, the traffic, the police, smoke and skid marks) moves over with it, so that nothing shows. A road can also be closed:
// to a town the story has not got to yet, or behind the player by Nora's crews; and on a job or a hunt the player is told not to leave town.
//   TOWN_HOOKS are told of it with a third argument, over: { q, q2: the road as the town left and the town ahead have it, dx, dz: from the one's meters to the
//   other's, cars: the traffic that was on the road and comes along }. With no over the town has changed some other way: by train, or behind a black screen
//   tail and next: the police who come after the car along the road; seal: the road shut behind it; blocks: what stands across the roads, for the maps
// =====================================================================================
const WAYS = (() => {
  const LEFT = 120, AT = 15;       // LEFT: so far out of town (m), a job or a hunt that is in town is given up; AT: how far out the barriers of a closed road stand
  let trips = 0, due = null, t = 0, coverT = 0, farT = -99;      // due: the road the car is coming in by, until the player has been told where they are; coverT: how long the story map has covered the street; farT: when they were last told that it is too far to walk
  const heading = (q, s) => q.L.h(s) + (q.end ? Math.PI : 0);      // out of town, at s
  const here = () => { const m = LINKS.me; return m ? { q: m.q, s: m.s, out: LINKS.out(m.q, m.s) } : null; };
  const limit = q => q.end ? q.L.S - q.L.limit[1] : q.L.limit[0];      // how far out of a town the player is told, coming in, that this is it

  // ---- one town for the other
  function cross(q) {
    const q2 = LINKS.of(q.to).find(a => a.L === q.L), dx = q2.ox - q.ox, dz = q2.oz - q.oz, over = { q, q2, dx, dz, cars: TRAF.leave(q, dx, dz) }, r = hero.root.position, B = trucks.find(o => o.q === q); if (B && !B.old) over.shut = B.keep;
    P.x += dx; P.cx += dx; P.holdX += dx; P.pinX += dx; P.z += dz; P.cz += dz; P.holdZ += dz; P.pinZ += dz; r.x += dx; r.z += dz; for (const w of hero.wheels) { w.wx += dx; w.wz += dz; }
    for (const v of [camPos, camT, camera.position]) { v.x -= dx; v.z += dz; }
    DYN.length = 0;                // (where there was something to run into a moment ago, by the measure of the town that is left)
    trips++; due = q2; stray.why = ''; while (trucks.length) haul(0); useTown(q.to, over); TRAF.enter(q2, over.cars); LINKS.track(P.x, P.z); if (B) Object.assign(place(q2, B.s, B.keep), { t: B.t, old: true });      // (Nora's truck stands where it stood)
  }

  // ---- the police, when the player leaves town with them behind. Those who are on the road by then come over with the car just as they are (over.cars). Those who are still in the
  // streets leave them, and come along the road one at a time, the nearer they were the sooner: pend is the list of them, kept by whoever has the police out (86_chase.js, 86_city.js, 86_mission.js)
  function tail(pend, cap, was, over) {   // the town has changed: -> the new list. cap: how many come along in all, those on the road included. Nobody comes after the train, and nobody past Nora's truck
    if (!over) { was.x.TRAF.calm(); return []; } const n = Math.max(0, Math.min(cap, over.shut === undefined ? cap : over.shut) - over.cars.reduce((k, o) => k + (o.ch ? 1 : 0), 0));
    for (const o of pend) { const same = o.q.L === over.q.L; Object.assign(o, { q: over.q2, back: same && !o.back, lag: same ? Math.max(0.5, o.lag) : o.lag + 30 }); }      // (any that had not come up the last road yet: if the car has turned back on it they are ahead of it now, in the town they came from)
    const l = pend.concat(was.x.TRAF.follow(n, over)).sort((a, b) => a.lag - b.lag).slice(0, n); l.forEach((o, i) => { o.tries = 0; if (i) o.lag = Math.max(o.lag, l[i - 1].lag + 0.9); }); return l;
  }
  function shed(over, keep) {      // the towns change places, and only the nearest few of the police who are on the road go on with it (keep of them), for what Nora's crews do: the others are cars like any other from here on
    over.shut = keep; const d = o => Math.hypot(o.x - P.x, o.z - P.z); for (const o of over.cars.filter(o => o.ch).sort((a, b) => d(a) - d(b)).slice(keep)) o.ch = 0;
  }
  function next(pend, dt) {        // each step: -> the car, when one of them has come onto the road just now; else null
    if (!pend.length) return null; for (const o of pend) o.lag -= dt; const o = pend[0]; if (o.lag > 0) return null;
    const c = TRAF.come(o); if (c) { pend.shift(); return c; } if (++o.tries > 40) pend.shift(); else o.lag = 0.35; return null;      // (no room for it just now: again in a moment, and after a quarter of a minute it is let go)
  }

  // ---- a road that is closed. Barriers right across it (88_roadside.js), solid ones; nobody drives out past them, and nobody comes in. A road is only closed while nobody can see it done (now: the screen
  // is black, or the town has only just come), and it is opened then too, or behind the story map, or as soon as the camera has none of it in the picture
  const BARS = {}, trucks = [];
  function solid(X, list, on) { for (const o of list) { if (on) X.ogAdd(o); else X.ogDrop(o); } }
  const spans = (q, s, f) => [-q.L.el(s), 0, q.L.er(s)].some(d => { const p = q.L.at(s, d); return f(p.x + q.ox, p.z + q.oz, p.h / D2R); });      // whether f says yes to either end or the middle of what stands across a road at s
  function bars(now) {
    for (const q of LINKS.here) {
      const on = CITY.barred(q), key = TOWN.id + q.L.id; let b = BARS[key]; if (!b) { if (!on) continue; const s = q.end ? q.L.S - AT : AT; b = BARS[key] = { q, s, G: ROADSIDE.barrier(q, s, world), on: false, ob: across(q, s), told: -99, far: true }; b.G.visible = false; }
      if (b.on === on || (on && LINKS.me && LINKS.me.q === q && LINKS.out(q, LINKS.me.s) > AT - 4)) continue;      // (never shut between the player and the town)
      if (!now && (spans(q, b.s, (x, z, h) => !TRAF.unseen({ x, z, h: h * D2R })) || (on && TRAF.cars.some(c => LINKS.on([q], c.x, c.z, 4) && !TRAF.unseen(c))))) continue; b.on = on; b.far = true; b.G.visible = on; solid(TOWN.x, b.ob, on); TRAF.shut(q, on); if (on) TRAF.leave(q, 0, 0);
    }
  }
  function notice() {              // coming up to one: why it is there, and when it goes. (Said again only after the player has been away from it, or goes on trying)
    for (const q of LINKS.here) { const b = BARS[TOWN.id + q.L.id]; if (!b || !b.on) continue; const p = q.L.at(b.s, 0), d = Math.hypot(P.x - p.x - q.ox, P.z - p.z - q.oz); if (d > 80) b.far = true; else if (d < 40 && (b.far || (t - b.told > 20 && d < 14 && (keys.up || Math.abs(P.v) > 1)))) { b.far = false; b.told = t; toast(CITY.shutText(q), '#39424e', 5); } }
  }
  function across(q, s, truck) { const L = q.L, m = (L.wr(s) - L.wl(s)) / 2, out = []; for (let d = -L.el(s) - 0.4; d <= L.er(s) + 0.4; d += 1.3) { const p = L.at(s, d); out.push({ x: p.x + q.ox, z: p.z + q.oz, r: truck && Math.abs(d - m) < 4 ? 1.2 : 0.75 }); } return out; }      // (a truck is wider than a row of barrels)
  // closed behind the player: Nora's crews pull a truck right across the road. It is asked for each step that it is wanted, and done as soon as it can be: once the car is well out on the road with the police
  // behind it, on a piece of road behind it that the camera has not got in the picture and where nobody is just then. keep: how many of the police still come on, the nearest. The others are left behind it, and
  // those who are still in town stay there (cut) -> whether it has just been done
  function seal(keep) {
    const m = LINKS.me; if (!m || AFOOT) return false; const q = m.q, out = LINKS.out(q, m.s); if (trucks.some(B => B.q === q) || out < 60 || out > LINKS.mid(q) - 30 || Math.cos(P.h - heading(q, m.s)) * P.v < 5) return false;
    const from = c => { const r = LINKS.on(LINKS.here, c.x, c.z, 4); return r && r.q === q ? LINKS.out(q, r.s) : -1e9; }, gaps = TRAF.cars.filter(c => c.ch).map(c => out - from(c)).sort((a, b) => a - b), last = keep ? gaps[keep - 1] : 0, next = gaps.length > keep ? gaps[keep] : 1e9; if (!(last < 150)) return false;
    for (let k = Math.max(last + 12, 30); k < 200; k += 8) {
      if (k > next - 7 && out < LINKS.mid(q) - 90) return false;      // (those who are to be left behind are behind it: only when there is not much of the road left does one who is nearer than that just give up)
      const back = Math.round((out - k) / 8) * 8, s = q.end ? q.L.S - back : back; if (back < 22) return false; if (spans(q, s, TRAF.seen) || TRAF.cars.some(c => Math.abs(from(c) - back) < 7)) continue;
      place(q, s, keep); TRAF.thin(keep); return true;
    }
    return false;
  }
  function place(q, s, keep) {
    const L = q.L, X = TOWN.x, stop = [1, -1].map(dir => { const p = L.at(s, L.lane(dir)(s)); return { x: p.x + q.ox, z: p.z + q.oz }; }), B = { G: ROADSIDE.truck(q, s, world), ob: across(q, s, true), stop, X, t: 0, q, s, keep, old: false }; B.G.visible = true; solid(X, B.ob, true); for (const b of stop) X.TRAF.blocks.push(b); trucks.push(B); return B;
  }
  function haul(i) { const B = trucks[i]; solid(B.X, B.ob, false); for (const b of B.stop) { const k = B.X.TRAF.blocks.indexOf(b); if (k >= 0) B.X.TRAF.blocks.splice(k, 1); } B.G.visible = false; trucks.splice(i, 1); }      // off again (it is brought out again when the road is shut at the same place another time: 88_ends.js)
  const cut = () => !!LINKS.me && trucks.some(B => !B.old && B.q === LINKS.me.q);      // whether the road is shut between the player and the town that the police come from: nobody else turns on them just now
  const blocks = () => LINKS.here.map(q => BARS[TOWN.id + q.L.id]).filter(b => b && b.on).concat(trucks).map(b => ({ q: b.q, s: b.s }));      // all that stands across a road just now, for the maps

  // ---- what is in town and minds being left: a hunt, a job, work on the side. It is said on the way out, and after a while of going on regardless it is over
  const stray = { why: '', t: -99, low: 0 };
  function leaving(q, out, away) {
    const h = HUNT.on() && !HUNT.done(), j = !h && MISSION.shut(q), why = h ? 'The hunt' : j ? 'The job' : CITY.roam() ? SIDE.local() : '';
    if (!why) { stray.why = ''; return; } if (stray.why !== why) { stray.why = why; stray.t = -99; stray.low = out; } stray.low = Math.min(stray.low, out); if (!away || out < 24) return;
    if (t - stray.t > 7) { stray.t = t; toast(why + ' is in ' + townName() + '. Turn around', '#b26a00', 3); }
    if (out > LEFT && out > stray.low + 60) { stray.why = ''; (h ? HUNT : j ? MISSION : SIDE).strayed(); }      // (60: what is on may have begun out here)
  }
  const astray = () => !!LINKS.me && LINKS.out(LINKS.me.q, LINKS.me.s) > 24;
  function toTown() {              // the car is put down where the road begins, facing into town (the screen is black): a hunt starts from there, and a road that has been closed again is no place to be
    const m = LINKS.me; if (!m) return; const q = m.q, L = q.L, dir = q.end ? 1 : -1, s = q.end ? L.S - 6 : 6, p = L.at(s, L.lane(dir)(s)); Object.assign(P, { x: p.x + q.ox, z: p.z + q.oz, h: p.h + (dir < 0 ? Math.PI : 0), v: 0, steer: 0, kl: 0, kw: 0, dr: 0, skid: 0 }); LINKS.track(P.x, P.z); TRAF.clear(P.x, P.z, 14); stand(hero.root, P.x, P.z, P.h); camInit = false;
  }
  // on foot: nobody walks on past the middle, where the towns change places -> whether a step to x, z is not to be
  function tooFar(x, z) {
    const h = LINKS.here.length ? LINKS.on(LINKS.here, x, z, 2) : null; if (!h) return false; const q = h.q, out = LINKS.out(q, h.s); if (out < LINKS.mid(q) - 3) return false; const r = LINKS.on(LINKS.here, P.x, P.z, 2); if (r && LINKS.out(q, r.s) >= out) return false;
    if (t - farT > 6) { farT = t; toast('It is a long way to ' + TOWN_INFO[q.to].name + ' on foot. Take a car', '#39424e', 3); } return true;
  }
  function stand(g, x, z, h) {     // something with wheels, put down at x, z: as high as the road is there, and tipped as it is
    if (g.rotation.order !== 'YXZ') g.rotation.order = 'YXZ'; const m = LINKS.here.length ? LINKS.on(LINKS.here, x, z, 2) : null; let y = 0, a = 0, b = 0; if (m) { const L = m.q.L, k = L.g(m.s), d = h - L.h(m.s); y = L.y(m.s); a = -Math.atan(k * Math.cos(d)); b = -Math.atan(k * Math.sin(d)); } g.position.set(x, y, z); g.rotation.set(a, h, b);
  }

  // ---- each step of the town, once the car has moved
  function step(dt) {
    t += dt; if (!LINKS.here.length) return; const m = LINKS.me;
    coverT = CITY.covered() ? coverT + dt : 0; bars(coverT > 0.6); if (MODE === 'drive') notice();
    for (let i = trucks.length - 1; i >= 0; i--) { const B = trucks[i]; B.t += dt; if (B.t > 25 && (B.t > 120 || !spans(B.q, B.s, (x, z, h) => !TRAF.unseen({ x, z, h: h * D2R })))) haul(i); }
    if (MODE !== 'drive' || !m) { if (!m) { due = null; stray.why = ''; } return; }
    const q = m.q, out = LINKS.out(q, m.s), away = Math.cos(P.h - heading(q, m.s)) * P.v > 0.5;
    if (due) { if (due.L !== q.L || out < limit(q)) { due = null; if (!MISSION.on()) { toast('Welcome to ' + townName(), '#12798a', 3.2); chime([523, 784, 1047]); } } }      // (a job has its own word for it)
    if (AFOOT) return; leaving(q, out, away); if (out > LINKS.mid(q) + 4) cross(q);
  }
  TOWN_HOOKS.push((town, was, over) => { if (!over) { while (trucks.length) haul(0); due = null; } bars(true); });

  return { step, seal, shed, here, heading, tail, next, limit, AT, bars, blocks, cut, astray, toTown, tooFar, stand, inBy: () => due, state: () => ({ town: TOWN.id, trips, me: LINKS.me ? LINKS.me.q.L.id + ' ' + LINKS.me.s.toFixed(1) + ' ' + LINKS.me.d.toFixed(1) : null, due: !!due, bars: Object.keys(BARS).filter(k => BARS[k].on), trucks: trucks.map(B => B.q.L.id + ' ' + B.s.toFixed(0) + (B.old ? ' old' : '')) }) };
})();

function restartHome() {          // R: back to the start on Market St in Kirkland, from wherever the car is, the other towns included
  if (MISSION.on()) { MISSION.again(); return; }   // (on a mission R starts the mission again)
  FOOT.end('drop'); if (TOWN.id !== 'kirkland') { HUNT.quit(); NAV.close(); BIGMAP.close(); useTown('kirkland'); toast('Back on Market St', '#12798a', 2.2); }
  resetPlayer(); TRAF.clear(START.x, START.z, 24); WRECK.restoreAll();   // (and whatever has been knocked down is standing again)
}
