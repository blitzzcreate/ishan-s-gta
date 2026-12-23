// =====================================================================================
// The stations of the 2 Line for somebody on foot: in through the hall, up to the platform, and onto the train (88_ride.js) when it stands there with its doors open. What a station is made of,
// and what of it can be walked on, comes from 52_railway.js (RAIL.foot); being on foot from 86_foot.js. Here is what goes on in it: when the next train comes and what the boards say of it,
// the people who get on and off, the moving stairs that carry whoever stands on them, the lifts, and what can be done where the player stands.
//   PLATFORM.clear(ax, ay, az, bx, by, bz)   how far from a toward b nothing solid of the station is in the way of the camera: 0 to 1 (86_foot.js)
//   PLATFORM.step(dt, t)                     each step of the street
//   PLATFORM.at()                            where in the station the player is: { on: the platform (its number in RAIL.foot.plats) or -1, in: whether they are inside }, or null
//   PLATFORM.name()                          the station's name while the player is in it, or null
//   PLATFORM.exit(pid, s)                    which way from a place along the track the nearest stairs down are: 1 or -1 along it
// =====================================================================================
const PLATFORM = (() => {
  const FAR = 330, SOON = 13, given = {}, me = { on: -1, in: false, near: false, was: -1, rise: 0, y: 0 }, wrap = a => { while (a > Math.PI) a -= 2 * Math.PI; while (a < -Math.PI) a += 2 * Math.PI; return a; };      // FAR: from how far off nobody sees a train come out of nothing; SOON: the least anybody waits, seconds

  // ----------------------------------------------------------------------------- floors and walls are handed on as soon as a town stands
  function give(t) {
    const R = t.x.RAIL; if (!R || !R.foot || given[t.id]) return; const F = R.foot; given[t.id] = 1; let b = null; for (const f of F.floors) { FOOT.floor({ town: t.id, box: f.box, y: f.y, ground: f.ground }); b = b ? [Math.min(b[0], f.box[0]), Math.min(b[1], f.box[1]), Math.max(b[2], f.box[2]), Math.max(b[3], f.box[3])] : f.box.slice(); }
    for (const w of F.walls) FOOT.wall({ town: t.id, a: w.a, b: w.b, y0: w.y0, y1: w.y1 }); F.box = b; F.hard = F.walls.filter(w => !w.thin);
  }
  for (const id in TOWNS) give(TOWNS[id]); TOWN_MADE.push(give);
  const here = () => RAIL && RAIL.foot && RAIL.foot.box ? RAIL.foot : null, close = (F, x, z, d) => x > F.box[0] - d && x < F.box[2] + d && z > F.box[1] - d && z < F.box[3] + d, num = v => typeof v === 'number';

  function clear(ax, ay, az, bx, by, bz) {
    const F = here(); if (!F || !close(F, ax, az, 8)) return 1; let k = 1; const dx = bx - ax, dy = by - ay, dz = bz - az;
    for (const w of F.hard) { const ex = w.b[0] - w.a[0], ez = w.b[1] - w.a[1], D = dx * ez - dz * ex; if (Math.abs(D) < 1e-9) continue; const gx = w.a[0] - ax, gz = w.a[1] - az, t = (gx * ez - gz * ex) / D, u = (gx * dz - gz * dx) / D; if (t < 0 || t >= k || u < 0 || u > 1) continue; const y = ay + dy * t; if (y > w.y0 && y < w.y1) k = t; }
    const n = Math.max(1, Math.ceil(Math.hypot(dx, dy, dz) / 0.15)); for (let i = 1; i <= n; i++) { const t = i / n; if (t > k) break; const x = ax + dx * t, y = ay + dy * t, z = az + dz * t; for (const s of F.slabs) { if (num(s.y0) && (y < s.y0 - 0.1 || y > s.y1 + 0.1)) continue; if (!inPoly(x, z, s.P) || s.holes.some(h => inPoly(x, z, h))) continue; if (y > (num(s.y0) ? s.y0 : s.y0(x, z)) - 0.1 && y < (num(s.y1) ? s.y1 : s.y1(x, z)) + 0.1) return Math.min(k, (i - 1) / n); } }
    return k;
  }

  // ----------------------------------------------------------------------------- where the player is, and what they can see
  function look() {
    const F = here(); me.F = F; me.on = -1; me.in = me.near = false; if (!F || !AFOOT || MODE !== 'drive') return; me.near = close(F, P.x, P.z, 60); if (!close(F, P.x, P.z, 3)) return; const y = FOOT.feet;
    me.on = F.plats.findIndex(p => inPoly(P.x, P.z, p.P) && Math.abs(p.y(P.x, P.z) - y) < 1.0); me.in = me.on >= 0 || FOOT.up > 0.3 || F.halls.some(h => inPoly(P.x, P.z, h));
  }
  // whether the camera has a place on the line in the picture (from lower than the platforms, inside, nothing of the line can be seen)
  const V = new THREE.Vector3(); function seen(x, y, z) { if (me.in && me.on < 0 && camera.position.y < Math.min(...me.F.plats.map(p => p.y(P.x, P.z))) + 0.2) return false; V.set(-x, y + 1.8, z); if (V.distanceTo(camera.position) > FAR) return false; V.project(camera); return V.z > -1 && V.z < 1 && Math.abs(V.x) < 1.15 && Math.abs(V.y) < 1.4; }
  const track = pid => TOWN.id === 'bellevue' ? (pid === 1 ? 1 : 0) : 1, goes = pid => TOWN.id === 'bellevue' && pid === 1 ? 'seattle' : 'there';      // from which track the next train is to go, by the platform somebody waits on (in Bellevue the second one has the trains to Seattle)
  const other = () => { const S = LRT.STOPS[TOWN.id]; return S ? TOWN_INFO[S.to].name : ''; };

  // ----------------------------------------------------------------------------- the timetable. Without anybody on foot the trains come and go by themselves (52_railway.js). For somebody who comes up the stairs one is on its way
  const drop = (R, k, T) => { const left = T < 16.8 ? 0.625 * T * T : 176.4 + 21 * (T - 16.8), way = TOWN.id === 'bellevue' && k === 0 ? 1 : -1, q = R.at(k, R.stop(k) - way * left, 2); return [q.x, q.y, q.z]; };
  function call(R, k) { const s = R.soonest(k); if (s) { R.call(k, me.on < 0 ? s + 4 : s); return; } for (const T of me.on < 0 ? [18] : [SOON, 16, 19, 22, 25]) if (T === 25 || !seen(...drop(R, k, T))) { R.call(k, T); return; } }
  function time() {
    const R = RAIL, t = R.train; if (t.state === 'lent' || !me.in) return; const up = me.on >= 0 || (FOOT.up > 1.0 && me.rise > 0.3), pid = me.on >= 0 ? me.on : nearUp(); if (!up) { if (t.state === 'away' && t.t < 3) R.away(3); return; }      // (down in the hall: it is held back a little, so as not to go just before they are up. rise: whether they are on their way up)
    const k = track(pid), q = R.at(t.k, t.s, 2), hid = !seen(q.x, q.y, q.z); if (t.state === 'away') { call(R, k); return; } const mine = TOWN.id === 'redmond' || t.k === k;
    if (t.state === 'in' && hid && (!mine || (!t.due && t.t > 22))) call(R, k); else if (t.state === 'in' && t.t > 0 && mine && !t.due) { const left = Math.abs(R.stop(t.k) - t.s), T = left < 176.4 ? Math.sqrt(left / 0.625) : 16.8 + (left - 176.4) / 21; if (T > 1) R.call(t.k, T); }
    else if (t.state === 'wait' && !mine) { if (t.t > 5) R.go(5); } else if (t.state === 'out' && hid && (me.on < 0 || Math.abs(t.s - R.stop(t.k)) > 60)) call(R, k);
  }
  const nearUp = () => { let b = 0, bd = 1e9; for (const u of me.F.ups) { const d = Math.hypot(u.hi[0] - P.x, u.hi[2] - P.z); if (d < bd) { bd = d; b = u.pid; } } return b ? b - 1 : 0; };      // which platform the way up leads to that the player is on
  const secs = v => { const s = Math.max(1, Math.ceil(v)); return s < 60 ? s + ' s' : Math.round(s / 60) + ' min'; };
  // when the next train goes from a platform: { t: seconds until it stands there, here: it stands there with its doors open (t: until they shut) } or null if that cannot be told yet
  function next(pid) { const t = RAIL.train, k = track(pid); if (TOWN.id === 'bellevue' && t.k !== k) return null; return t.state === 'in' ? { t: t.t, k: t.k } : t.state === 'wait' ? { t: Math.max(0, t.t - 1.6), here: true, k: t.k } : null; }
  let boardT = 0; function boards(dt) {
    if ((boardT -= dt) > 0) return; boardT = 0.2; const F = here(); if (!F || Math.hypot(camera.position.x + (F.box[0] + F.box[2]) / 2, camera.position.z - (F.box[1] + F.box[3]) / 2) > 190) return;
    for (const id in F.live) { const pid = +id ? +id - 1 : 0, to = goes(pid) === 'seattle' ? 'Seattle' : other(), n = RAIL.train.state === 'lent' ? null : next(pid); F.live[id].say([[to, !n ? '1 min' : n.here ? (n.t > 0 ? 'Boarding' : 'Leaving') : n.t < 3.5 ? 'Arriving' : secs(n.t), !!n && (n.here || n.t < 3.5)], [to, n && n.here ? '8 min' : '9 min']]); }
  }

  // ----------------------------------------------------------------------------- carried along: the moving stairs, and the lifts
  function carry(dt) {
    if (!me.F || !me.in || FOOT.ME.hold) return; for (const e of me.F.steps) { const [r, f] = e.Q.at(P.x, P.z); if (Math.abs(r) > 0.6 || f < 1.3 || f > e.Q.len - 0.9 || Math.abs(e.y(f) - FOOT.feet) > 0.6) continue; FOOT.carry(Math.sin(e.Q.ry) * e.fast * e.slope * dt, Math.cos(e.Q.ry) * e.fast * e.slope * dt); return; }
  }
  const lift = () => { if (!me.F || !me.in) return null; for (const l of me.F.lifts) for (const [a, b, up] of [[l.lo, l.hi, true], [l.hi, l.lo, false]]) if (Math.abs(a[1] - FOOT.feet) < 0.6 && Math.hypot(a[0] - P.x, a[2] - P.z) < 1.35) return { to: b, up }; return null; };
  function rideLift(l) { if (FOOT.ME.hold) return; FOOT.hold(true); LRT.chimes('lift'); FX.fade(() => { FOOT.hold(false); if (!AFOOT || MODE !== 'drive') return; const q = l.to; FOOT.put(q[0], q[2], q[3], q[1] - CURB); }); }

  // ----------------------------------------------------------------------------- getting on
  function door() {                // the open door the player stands at, if any: { x, z, y, h, s, k, d: how far off it is, side: how far to one side of it }
    if (me.on < 0) return null; const t = RAIL.train; if (t.state !== 'wait' || t.open < 0.55 || (TOWN.id === 'bellevue' && t.k !== me.on)) return null; if (TOWN.id === 'bellevue' && me.on === 1) return null;
    let best = null; for (const d of RAIL.doors(t.k, t.s)) { const dx = P.x - d.x, dz = P.z - d.z, f = -(dx * Math.sin(d.h) + dz * Math.cos(d.h)), r = dx * Math.cos(d.h) - dz * Math.sin(d.h), l = Math.hypot(dx, dz); if (f < -0.5 || (best && best.d < l)) continue; best = Object.assign(d, { k: t.k, d: l, f, side: r }); } return best;
  }
  function enter(d) { if (LRT.on() || !d || LRT.why()) return; const t = RAIL.train; if (t.state !== 'wait') return; LRT.begin(TOWN.id, { k: t.k, s: t.s, door: d }); }
  function walkIn() {              // straight on through an open door
    if (me.on < 0 || FOOT.ME.hold || LRT.on()) return; const d = door(); if (!d || d.d > 2.2) return; if (RAIL.train.t < 2.4 && d.d < 1.6) RAIL.linger(2.4);      // (nobody has the door shut in their face)
    if (d.f < 0.82 && Math.abs(d.side) < 0.62 && (keys.up || keys.down || keys.left || keys.right) && Math.cos(wrap(P.h - d.h)) > 0.6 && !LRT.why()) enter(d);
  }

  // what can be done, or what there is to know, where the player stands
  FOOT.offer(() => {
    const S = LRT.STOPS[TOWN.id]; if (!AFOOT || !S || !RAIL || MODE !== 'drive' || LRT.on() || !me.F || !me.near) return null; const to = other(), l = lift(); if (l) return { key: 'E', text: l.up ? 'Take the elevator up to the platform' : 'Take the elevator down to the street', go: () => rideLift(l) };
    if (me.on >= 0) {
      if (goes(me.on) === 'seattle') return { no: true, text: 'Trains to Seattle only. For ' + to + ', go down and across the hall' }; const no = LRT.why(); if (no) return { no: true, text: no }; const n = next(me.on), d = door();
      if (d && d.d < 2.9) return { key: 'E', text: 'Get on the train to ' + to, go: () => enter(door()) }; return { no: true, text: !n ? 'The 2 Line to ' + to + ', in a minute' : n.here ? 'The train to ' + to + ' is here. It leaves in ' + secs(n.t) : n.t < 3.5 ? 'The 2 Line to ' + to + ' is coming in' : 'The 2 Line to ' + to + ', in ' + secs(n.t) };
    }
    if (FOOT.up > 0.6) return null; const q = LRT.stops(TOWN.id)[0]; if (me.in) return { no: true, text: TOWN.id === 'bellevue' ? 'Go through the hall and up to the platform for ' + to : 'Go up to the platform: the 2 Line to ' + to };
    return Math.min(...me.F.doors.map(d => Math.hypot(d.x - P.x, d.z - P.z))) < 5 || Math.hypot(P.x - q.x, P.z - q.z) < 5 ? { no: true, text: S.name + '. Walk in: the 2 Line to ' + to + ' leaves upstairs' } : null;
  });

  // ----------------------------------------------------------------------------- the people on the platforms: some get on, a few get off and go down the stairs
  const WALKERS = []; let served = ''; const be = (f, yes) => { f.gone = !yes; f.o.on = yes && !f.hid; };      // gone: not there at all; hid: only not drawn, being right before the camera
  function send(f, path, how) { f.act = { path, i: 0, v: 1.25 + 0.35 * hashStr('fw' + f.seed), wait: how.wait || 0, gone: !!how.gone, home: !!how.home }; f.o.v0 = 0; f.o.go = 0; f.px = path[0][0]; f.py = path[0][1]; f.pz = path[0][2]; if (how.from) be(f, true); else { f.px = f.x; f.pz = f.z; f.py = f.y; } f.ph = f.h; WALKERS.push(f); }
  let now = 0; function serve(k, s) {      // the doors of a train that stands at s on track k are open (once for each train)
      const F = here(), t = now; if (!F || !F.folk.length) return; served = TOWN.id + k + Math.round(s); const D = RAIL.doors(k, s), pid = TOWN.id === 'bellevue' ? k + 1 : 0, C1 = F.folk.filter(f => f.pid === pid && !f.act && !f.gone && !f.extra); let n = 0;
      for (const f of C1) { const d = D.reduce((a, b) => Math.hypot(b.x - f.x, b.z - f.z) < Math.hypot(a.x - f.x, a.z - f.z) ? b : a), far = Math.hypot(d.x - f.x, d.z - f.z); if (far > 13 || hashStr('on' + f.seed + Math.round(t)) > 0.62 || n > 4) continue; const s = Math.sin(d.h), c = Math.cos(d.h), y = f.y; n++; send(f, [[d.x - s * 1.5, y, d.z - c * 1.5], [d.x - s * 0.2, y, d.z - c * 0.2], [d.x + s * 1.5, y + 0.06, d.z + c * 1.5]], { wait: 0.4 + 1.6 * hashStr('w' + f.seed), gone: true }); }
      const ex = F.folk.filter(f => f.extra && f.pid === pid && !f.act), ups = F.ups.filter(u => u.pid === pid); ex.slice(0, 3 + Math.floor(hashStr('of' + Math.round(t)) * 3)).forEach((f, i) => { const d = D[(i * 3 + 1) % D.length], u = ups.reduce((a, b) => Math.hypot(b.hi[0] - d.x, b.hi[2] - d.z) < Math.hypot(a.hi[0] - d.x, a.hi[2] - d.z) ? b : a), s = Math.sin(d.h), c = Math.cos(d.h), y = f.y, down = [], n1 = 12, off = (i % 3 - 1) * 0.45; for (let j = 0; j <= n1; j++) { const e = u.Q.len * (1 - j / n1), q = u.Q.P(off, 0, e); down.push([q[0], u.y(e), q[2]]); } const k = -1.7 - 0.35 * (i % 2); send(f, [[d.x + s * 1.4, y, d.z + c * 1.4], [d.x + s * k, y, d.z + c * k], [u.hi[0] - s * 0, u.hi[1], u.hi[2]], ...down, [u.lo[0], u.lo[1], u.lo[2]], ...(u.out || [])], { from: true, wait: 0.2 + i * 0.7, gone: true }); });
  }
  function people(dt, t) {
    now = t; const F = here(); if (!F || !F.folk.length) return; const tr = RAIL.train; if (tr.state === 'out') served = ''; else if (tr.state === 'wait' && tr.open > 0.8 && served !== TOWN.id + tr.k + Math.round(tr.s) && close(F, -camera.position.x, camera.position.z, 60)) serve(tr.k, tr.s);
    for (let i = WALKERS.length - 1; i >= 0; i--) {
      const f = WALKERS[i], a = f.act, q = a.path[a.i], ox = P.x - f.px, oz = P.z - f.pz, od = AFOOT && !LRT.on() && Math.abs(FOOT.feet - f.py) < 1 ? Math.hypot(ox, oz) : 9; let v = 0;
      if (od < 0.55 && od > 1e-3) { f.px -= ox / od * (0.55 - od) * Math.min(1, dt * 9); f.pz -= oz / od * (0.55 - od) * Math.min(1, dt * 9); }      // (they step aside for the player, and wait behind them for a moment)
      if (a.wait > 0) a.wait -= dt; else if (od < 0.95 && ox * Math.sin(f.ph) + oz * Math.cos(f.ph) > 0.2 && (a.held = (a.held || 0) + dt) < 2.5) v = 0; else if (q) { let left = a.v * dt; v = a.v; while (left > 0 && a.i < a.path.length) { const w = a.path[a.i], dx = w[0] - f.px, dz = w[2] - f.pz, l = Math.hypot(dx, dz); if (l < 1e-3) { a.i++; continue; } const st = Math.min(left, l); f.px += dx / l * st; f.pz += dz / l * st; f.py += (w[1] - f.py) * st / l; f.ph += wrap(Math.atan2(dx, dz) - f.ph) * Math.min(1, dt * 7); left -= st; if (st >= l - 1e-6) a.i++; } }
      const lf = MAN.move(f.o, dt, t, { on: v > 0, v, run: false, back: false, wave: false, seed: f.seed, fit: f.fit }); f.o.m.copy(mtx(f.px, f.py + lf, f.pz, f.ph)); f.o.y = f.py;
      if (od > 1.6) a.held = 0; if (a.i >= a.path.length) { WALKERS.splice(i, 1); be(f, false); f.act = { rest: true }; }
    }
    // whoever is gone is back in their place, or in wait for the next train to step out of, as soon as nobody looks
    for (const f of F.folk) if (f.act && f.act.rest && tr.state !== 'wait') { if (f.extra) { f.act = null; continue; } if (!seen(f.x, f.y, f.z) || Math.hypot(f.x + camera.position.x, f.z - camera.position.z) > 90) { be(f, true); f.o.y = f.y; f.act = null; } }
    // the player and somebody who stands there do not stand in one another; and nobody is drawn right before the camera
    const cx = -camera.position.x, cy = camera.position.y, cz = camera.position.z; for (const f of F.folk) { if (f.gone) continue; const x = f.act ? f.px : f.x, z = f.act ? f.pz : f.z, y = f.act ? f.py : f.y, c = Math.hypot(cx - x, cz - z), hid = Math.abs(cy - y - 1) < 1.4 && c < (f.hid ? 1.25 : 1.0); if (hid !== !!f.hid) { f.hid = hid; f.o.on = !hid; } if (me.on < 0 || FOOT.ME.hold || f.act) continue; const dx = P.x - x, dz = P.z - z, d = Math.hypot(dx, dz); if (d < 0.52 && d > 1e-3) FOOT.carry(dx / d * (0.52 - d), dz / d * (0.52 - d)); }
  }

  // nobody stands in the picture: whoever is between the camera and the door is somewhere else for now
  function room(Q) { const F = here(); if (F) for (const f of F.folk) if (!f.act && !f.gone && Q.some((a, i) => { const b = Q[Math.min(i + 1, Q.length - 1)], ex = b[0] - a[0], ez = b[2] - a[2], u = clamp(((f.x - a[0]) * ex + (f.z - a[2]) * ez) / (ex * ex + ez * ez || 1), 0, 1); return Math.hypot(a[0] + ex * u - f.x, a[2] + ez * u - f.z) < 1.35; })) { be(f, false); f.act = { rest: true }; } }

  // ----------------------------------------------------------------------------- what is heard, and what the voice says
  const el = document.createElement('p'); el.id = 'pa'; document.body.appendChild(el); let said = '', sayT = 0, told = {};
  const say = (s, secs1 = 4) => { sayT = secs1; if (s !== said) { said = s; el.textContent = '\u201c' + s + '\u201d'; } el.classList.add('on'); };
  function voice(dt) {
    if (sayT > 0 && (sayT -= dt) <= 0) el.classList.remove('on'); const t = RAIL.train, key = TOWN.id + t.k; if (told.key !== key + t.state) { told = { key: key + t.state }; if (t.state === 'wait' && me.near) LRT.chimes('open'); }
    const on = me.on >= 0 && (TOWN.id === 'redmond' || t.k === me.on), to = goes(me.on) === 'seattle' ? 'Seattle' : other(); if (on && t.state === 'in' && t.t < 8.5 && !told.in) { told.in = 1; say('The train to ' + to + ' is arriving. Please stand behind the yellow line.', 5); LRT.chimes('bell'); }
    if (t.state === 'wait' && t.t < 3.0 && !told.shut) { told.shut = 1; if (me.near) LRT.chimes('shut'); if (on) say('The doors are closing.', 2.6); }
    const q = RAIL.at(t.k, t.s, 2), d = t.state === 'in' || t.state === 'out' ? Math.max(3, Math.hypot(q.x + camera.position.x, q.z - camera.position.z) - 24) : 1e9; LRT.pass(t.v, d);
  }

  function step(dt, t) { if (LRT.on()) { if (sayT > 0) { sayT = 0; el.classList.remove('on'); } people(dt, t); boards(dt); return; } look(); { const y = AFOOT ? FOOT.feet : 0; me.rise += (clamp((y - me.y) / Math.max(dt, 1e-3) * 3, -1, 1) - me.rise) * Math.min(1, dt * 3); me.y = y; } if (!me.F) { if (sayT > 0) { sayT = 0; el.classList.remove('on'); } return; } if (me.near) time(); boards(dt); people(dt, t); voice(dt); carry(dt); walkIn(); me.was = me.on; }
  const exit = (pid, s, R = RAIL) => { let b = 1, bd = 1e9; for (const u of R.foot.ups) { if (u.pid && u.pid !== pid + 1) continue; const d = u.s - s; if (Math.abs(d) < bd) { bd = Math.abs(d); b = d < 0 ? -1 : 1; } } return b; };
  const name = () => me.F && me.in && AFOOT && !LRT.on() ? LRT.STOPS[TOWN.id].name : null;      // for the sign with the street's name (80_hud.js): on the platform and in the hall there is no street
  return { clear, step, room, serve, name, at: () => (look(), me.F ? { on: me.on, in: me.in, near: me.near } : null), exit, next, door, enter, say, give, state: () => { look(); const t = RAIL ? RAIL.train : null; return { on: me.on, in: me.in, near: me.near, train: t && { state: t.state, k: t.k, s: +t.s.toFixed(1), v: +t.v.toFixed(1), t: +t.t.toFixed(1), open: +t.open.toFixed(2) }, walkers: WALKERS.length, said }; } };
})();
