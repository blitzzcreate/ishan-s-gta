// =====================================================================================
// Grand Thief Auto VII, on the side: money to be made between the steps of the story. (86_city.js lends this file what is its own: LEND there, X here.)
//   Gigs, asked for over the phone: fares for Maya, breakdowns to tow in for Leo, guests' cars to park for Ines at the tower in Bellevue. One run after
//   another until the player calls it a day or one goes wrong; each run in a row is longer and better paid.
//   Street races: a rival waits at an R in each town. Money goes on it. The rival's run is driven by a see-through car, and beating it brings a harder one.
//   Things that happen in the street: a getaway to stop for the sergeant, somebody broken down who wants a lift, a stranger who wants to race.
//   Voss's people: now and then they shut one of the player's businesses, and their cars have to be rammed off it before it makes anything again.
//   A job of the player's own, planned with Vince over the phone: where, how in, with whom, in what, how out. What it is worth changes with each.
// One piece of work at a time (JOB), and one thing happening (EV). Nobody in here is real, and no place of business either.
// =====================================================================================
const SIDE = (() => {
  let X = null, JOB = null, EV = null, evT = 120, tickT = 0, bobT = 0, bumpT = 0, newsT = 0, spent = null, spentT = 0; const ROADS = {}, FIXED = {}, MK = [], D2 = Math.PI / 180, rnd = window.TEST ? mulberry(4711) : Math.random;   // (rnd: its own dice, so that the streets' are thrown as they always were)
  const COL = { taxi: '#e0a100', tow: '#d9622b', valet: '#7c5cd6', race: '#e8443a', ev: '#12a3a8', heist: '#0f8a5f' };
  // a gig: who gives it out, the step of the story that opens it, what the phone says of it, and why it cannot be begun just now (or '')
  const inCar = () => AFOOT ? 'You need a car for that' : X.cur().cop ? 'Not in a police car' : X.cur().cond <= 0 ? 'Not in a wreck' : '';
  const GIGS = {
    taxi: { who: 'Maya', after: 'rush', name: 'Drive fares', text: 'People to pick up and take where they are going. Quick and smooth earns the tip.', no: inCar },
    tow: { who: 'Leo', after: 'showoff', name: 'Take a tow job', text: 'A breakdown to hook up and bring in to his garage. Keep it under 45.', no: inCar },
    valet: { who: 'Ines', after: 'name', name: 'The valet stand', text: 'Teo’s old job, at the tower in Bellevue: guests’ cars, parked without a mark on them.', no: () => TOWN.id !== 'bellevue' ? 'The stand is at the tower in Bellevue' : '' },
  };
  // the rivals: [id, name, the car they drive, its color, how they look]; what can be put on a race with them, for each of their three runs; and how fast each
  // run is, in meters a second over the whole of it. STRANGER: what a stranger in the street will race for, and how fast they are
  const RIVALS = { kirkland: [['jun', 'Jun', 'hatch', 0x4aa8ff, [0x4aa8ff, 0x23262b, 0xd9a47e, 0x1b1512, 0xe8e6e0, 0]], ['rosa', 'Rosa', 'sedan', 0xc8102e, [0xc8102e, 0x2b2f36, 0xb97f57, 0x2e2018, 0x1a1a1c, 1]]],
    redmond: [['tariq', 'Tariq', 'coupe', 0xf2c21a, [0xf2c21a, 0x23262b, 0x8d5a3b, 0x1b1512, 0x1a1a1c, 1]], ['bea', 'Bea', 'pickup', 0x1f6b3a, [0x1f6b3a, 0x4a4038, 0xf0c9a8, 0x7a3b1e, 0x3a2a20, 0]]],
    bellevue: [['soren', 'Soren', 'wedge', 0xf3f3ee, [0xf3f3ee, 0x1c1c1e, 0xf0c9a8, 0xbfc5cc, 0x101114, 1]], ['mila', 'Mila', 'coupe', 0x5b2a9d, [0x5b2a9d, 0x23262b, 0xc98f62, 0x1b1512, 0xe8e6e0, 1]]] };
  const STAKES = { kirkland: [[200, 600], [500, 1500], [1200, 3500]], redmond: [[500, 1500], [1200, 3500], [2500, 7500]], bellevue: [[1000, 3000], [2500, 7500], [5000, 15000]] };
  const PACE = { kirkland: [7.4, 8.6, 9.8], redmond: [9.5, 11.3, 13], bellevue: [10.6, 12.2, 14.2] }, STRANGER = { kirkland: [150, 7.2], redmond: [400, 9.2], bellevue: [900, 10.2] };   // (set by the story's own timed laps: what their clocks ask for at the least, for two stars and for three)

  // ---- small things
  const speed = () => Math.hypot(P.v, P.kl), stopped = () => !AFOOT && speed() < 0.8, far = (x, z) => Math.hypot(x - P.x, z - P.z), feet = m => Math.max(10, Math.round(m * 3.281 / 10) * 10) + ' ft';
  const clockText = t => Math.floor(t / 60) + ':' + String(Math.floor(t % 60)).padStart(2, '0'), turn = a => ((a + 180) % 360 + 360) % 360 - 180, mph = () => Math.round(speed() * 2.237);
  function roads() {               // places on the named streets of the town in play, one every forty meters or so: where a fare can wait, a car can stand, a race can turn
    const id = TOWN.id; if (ROADS[id]) return ROADS[id]; const bb = D.bbox, out = [];
    for (const L of TRAF.lanes) { if (!L.e.name || L.s1 - L.s0 < 30) continue; for (let s = L.s0 + 14; s < L.s1 - 8; s += 40) { const p = pointAt(L.pts, L.cum, s); if (p[0] > bb[0] + 28 && p[0] < bb[2] - 28 && p[1] > bb[1] + 28 && p[1] < bb[3] - 28 && onRoad(p[0], p[1]) && LINKS.here.every(q => Math.hypot(q.x - p[0], q.z - p[1]) > 75)) out.push({ x: p[0], z: p[1], h: p[2], name: L.e.name }); } }
    return ROADS[id] = out;
  }
  function pick(from, lo, hi, avoid, dice = rnd) {   // one of them between lo and hi meters, as the crow flies, from a point, and well away from those in avoid ([x, z, how far away: 70 m unless said]); failing that, the one nearest to that far off
    const R = roads(), ok = R.filter(q => { const d = Math.hypot(q.x - from[0], q.z - from[1]); return d >= lo && d <= hi && !(avoid || []).some(a => Math.hypot(q.x - a[0], q.z - a[1]) < (a[2] || 70)); });
    if (ok.length) return ok[Math.floor(dice() * ok.length)];
    let b = R[0], bd = 1e9; for (const q of R) { const d = Math.abs(Math.hypot(q.x - from[0], q.z - from[1]) - (lo + hi) / 2); if (d < bd) { bd = d; b = q; } } return b;
  }
  // ---- what is put in the street for all this, each with a drop() that takes it away again (from the town it was put in, whichever is in play by then)
  function mark(x, z, text, bg, r = 3, y = 3.3, size = 1.5) {   // a ring on the ground and a letter over it
    const G = X.group(), gy = LINKS.y(x, z), m = { x, z, text, bg, y: y + gy, ring: X.ring(G, x, z, r, bg), icon: X.icon(G, x, z, text, bg, y + gy, size), drop() { for (const o of [m.ring, m.icon]) if (o.parent) o.parent.remove(o); m.ring.geometry.dispose(); m.ring.material.dispose(); m.icon.material.dispose(); const i = MK.indexOf(m); if (i >= 0) MK.splice(i, 1); } };
    MK.push(m); return m;          // (gy: on a road out of town the ground is as high as the road is)
  }
  function prop(body, color, ghost, manned) {   // a car with nobody in it (or somebody: manned), to stand somewhere or be moved about (ghost: see-through, the car a rival's run is shown by)
    const cg = carGeometry(body, 1), gh = ghost ? carGhost(body, C(color)) : null, g = gh ? gh.g : new THREE.Group(), F = FLEET; g.rotation.order = 'YXZ'; X.group().add(g); const car = gh ? null : F.add({ type: body, color, g, empty: !manned });
    return { g, cg, car, x: 0, z: 0, h: 0, hl: (cg.zF - cg.zR) / 2, set(x, z, h) { this.x = x; this.z = z; this.h = h; WAYS.stand(g, x, z, h); }, drop() { if (g.parent) g.parent.remove(g); if (car) F.drop(car); if (gh) gh.m.dispose(); } };
  }
  function solid(x, z, h) { const c = X.park(x, z, h), T = TOWNS[TOWN.id].x; c.drop = () => { for (const o of c.ob) T.ogDrop(o); const i = T.TRAF.blocks.indexOf(c.b); if (i >= 0) T.TRAF.blocks.splice(i, 1); }; return c; }   // something for a car to run into, and for the traffic to stop for, where a car of this file's stands
  function figure(c, look, wave) { const T = TOWNS[TOWN.id].x, p = PEDS.cast({ x: c.x, z: c.z, h: c.h, look, sp: 2.6, wave: !!wave }), a = p ? p.act : null; return { p, a, live: () => !!p && p.act === a && a.on, drop() { if (p && p.act === a && a.on) T.PEDS.uncast(p); } }; }   // somebody standing in the street
  function bay(q) { const m = MARKS.bay(2.4, 5, COL.valet); m.position.set(q.x, 0.05, q.z); m.rotation.y = q.h * D2; X.group().add(m); return { drop() { if (m.parent) m.parent.remove(m); m.geometry.dispose(); m.material.dispose(); } }; }   // the place a guest's car is to stand, painted on the road
  const LEFT = [];                 // cars of this file's that have been left standing out on a road: they go once nobody is looking
  const uncam = o => { if (o.cam) { o.cam.o.d = o.cam.d; o.cam.o.h = o.cam.h; o.cam = null; } };   // the camera back where it sits behind this car as a rule (towing, it is higher and further back, to see over what is on the bar)
  const scrap = o => { uncam(o); for (const k of ['mk', 'who', 'car', 'sol', 'ghost', 'bay']) if (o[k]) { o[k].drop(); o[k] = null; } };
  const go = (name, q) => { NAV.go({ name, x: q.x, z: q.z, h: q.h || 0, quiet: true, tgt: null }); X.noGps(); const st = NAV.state(); return st.state === 'go' && st.len > 5 ? st.len : far(q.x, q.z) * 1.35; };   // the arrows on the road, to a place -> how far it is by road
  // where somebody waits at the curb beside a place on the road (and where they make for when they are let out there), and the door of the player's car on their side of it
  function curbAt(q) {
    const cs = PEDS.curbside(q.x, q.z), h = q.h * D2; let bx = q.x + Math.cos(h) * 4.4, bz = q.z - Math.sin(h) * 4.4; if (cs && Math.hypot(cs.x - q.x, cs.z - q.z) > 1.2) { bx = cs.x; bz = cs.z; }
    const d = Math.hypot(q.x - bx, q.z - bz) || 1, ux = (q.x - bx) / d, uz = (q.z - bz) / d; let s = 0; while (s < d - 0.5 && !onRoad(bx + ux * s, bz + uz * s)) s += 0.25; s = Math.max(0, s - 0.75);
    return { x: bx + ux * s, z: bz + uz * s, h: Math.atan2(ux, uz), away: [bx - ux * 2.8, bz - uz * 2.8] };
  }
  const doorAt = (x, z) => { const side = ((x - P.x) * Math.cos(P.h) - (z - P.z) * Math.sin(P.h)) >= 0 ? 1 : -1, f0 = Math.sin(P.h), f1 = Math.cos(P.h), lat = side * (hero.hb.w + 0.42), fore = -0.28 * hero.hb.l; return [P.x + f0 * fore + f1 * lat, P.z + f1 * fore - f0 * lat]; };
  function alight(J, at) {         // whoever was aboard gets out at the door on the curb's side, and walks off
    const c = curbAt(at), d = doorAt(c.x, c.z), p = PEDS.cast({ x: d[0], z: d[1], h: P.h, look: J.look, sp: 3.2 }); thump(2.2);
    if (p) { const a = p.act; a.bye = true; a.to = c.away; a.then = q => PEDS.uncast(q); X.later(15, () => { if (p.act === a && a.on) PEDS.uncast(p); }); }
  }
  const best = (k, n) => { const s = X.S().side; if (n > (s['b_' + k] || 0)) s['b_' + k] = n; }, streak = n => 1 + 0.08 * Math.min(n, 12), five = n => Math.round(n / 5) * 5;

  // =====================================================================================
  // The gigs
  // =====================================================================================
  function start(k) {              // from the phone
    if (JOB) return; JOB = { kind: k, n: 0, earned: 0, out: 0, bumps: 0 };
    if (k === 'taxi') { fare(JOB); X.say('On the clock for Maya', 2); } else if (k === 'tow') { breakdown(JOB); X.say('Leo has a breakdown for you', 2); }
  }
  function fare(J) {               // the next fare: somebody waiting at the curb a few blocks off
    const k = Math.min(J.n, 8), a = pick([P.x, P.z], 140 + 18 * k, 300 + 35 * k);
    Object.assign(J, { ph: 'pick', a, b: null, t: 0, bumps: 0, wait: 0, told: false, scared: 0, look: X.looks[Math.floor(rnd() * X.looks.length)] }); J.who = figure(curbAt(a), J.look, true); J.mk = mark(a.x, a.z, 'F', COL.taxi); go('Fare, ' + a.name, a);
  }
  function breakdown(J) {          // the next breakdown: a car standing dead at the side of the road
    const k = Math.min(J.n, 8), g = X.layout().spray, a = pick([P.x, P.z], 170 + 22 * k, 360 + 45 * k, [[g.x, g.z, 170]]), h = a.h * D2, x = a.x + Math.cos(h) * 1.3, z = a.z - Math.sin(h) * 1.3;   // (not on Leo's doorstep: it is to be towed some way)
    Object.assign(J, { ph: 'pick', a, t: 0, bumps: 0, drops: 0, hook: 0, fast: 0, par: 0 }); J.car = prop(CAR_TYPES[Math.floor(rnd() * 4)], CAR_COLORS[Math.floor(rnd() * CAR_COLORS.length)]); J.car.set(x, z, h); J.sol = solid(x, z, h); J.mk = mark(x, z, 'B', COL.tow, 3.4, 3.7); go('Breakdown, ' + a.name, a);
  }
  function valetGo() {             // (the screen is black) into the next guest's car: from the stand out to a bay, and the time after that from a bay back to the stand
    const V = FIXED[TOWN.id].stand, J = JOB && JOB.kind === 'valet' ? JOB : (JOB = { kind: 'valet', n: 0, earned: 0, out: 0, bumps: 0 }), k = Math.min(J.n, 8), outward = J.n % 2 === 0;
    const q = pick([V.x, V.z], 150 + 25 * k, 330 + 45 * k), bh = q.h * D2, B = { x: q.x + Math.cos(bh) * 0.5, z: q.z - Math.sin(bh) * 0.5, h: q.h, name: q.name }, S0 = { x: V.x, z: V.z, h: V.h, name: 'the stand' }, from = outward ? S0 : B, to = outward ? B : S0;
    TRAF.clear(from.x, from.z, 10); X.drive({ ti: Math.floor(rnd() * 4), pi: Math.floor(rnd() * CAR_COLORS.length), x: from.x, z: from.z, h: from.h * D2, cop: false, v: 0 }, 'lent');
    Object.assign(J, { ph: 'run', to, t: 0, hold: 0, bumps: 0, out: 0, off: '' }); J.mk = mark(to.x, to.z, 'P', COL.valet, 2.9, 3.3); J.bay = bay(to); J.len = go(outward ? 'A bay on ' + q.name : 'The valet stand', to); J.par = J.len / 8.5 + 14;
    X.say(outward ? 'Park it in the bay on ' + q.name : 'Bring it back to the stand', 2.4);
  }
  function valetBack(msg) {        // a guest's car is done with, for better (msg '') or worse: the screen goes black, and the player is at the stand again on foot
    const J = JOB, V = FIXED[TOWN.id].stand; J.ph = 'back';
    const q = X.cur().cond, amt = msg ? 0 : five((90 + 0.3 * J.len) * streak(J.n) * (1 + 0.4 * clamp((J.par * 1.4 - J.t) / (J.par * 0.6), 0, 1)) * clamp(1 - (1 - q) * 4, 0, 1) * Math.max(0.3, 1 - 0.15 * J.bumps) * (1 + 0.05 * X.over('Maya')));
    if (!X.fade(() => { const c = curbAt(V); X.unlend(c.x, c.z, c.h); scrap(J); NAV.clear(); if (msg) { X.trust('Ines', -1); end(msg); return; } X.pay(amt, 'Guest ' + (J.n + 1)); J.earned += amt; J.n++; best('valet', J.n); X.bump('gigs'); if (J.n % 2 === 0) X.trust('Ines', 1); J.ph = 'idle'; })) J.ph = 'run';   // (the screen was already on its way to black for something else: once more in a moment)
  }
  const RUN = {
    taxi(dt) {
      const J = JOB, k = Math.min(J.n, 8); if (AFOOT) { if ((J.out += dt) > (J.ph === 'ride' ? 5 : 30)) end(J.ph === 'ride' ? 'You walked off and left your fare in the car' : ''); return; } J.out = 0;
      if (X.cur().cop) { end('Nobody hails a police car'); return; } if (X.cur().cond <= 0) { end('The car is finished, and so is the shift'); return; }
      if (J.ph === 'pick') {
        const w = J.who; if (w.p && w.live() && w.p.kn) { end('That was your fare'); return; }
        if (!w.live() || (J.wait += dt) > 150) { scrap(J); if (J.one) end(''); else fare(J); return; }   // (they have gone, or got tired of waiting: another)
        if (far(J.a.x, J.a.z) < 15 && stopped()) {
          if (X.stars()) { if (!J.told) { J.told = true; X.hint('Nobody gets into a car the police are after'); } return; }
          const d = doorAt(w.p.x, w.p.z); w.a.wave = false;
          if (Math.hypot(w.p.x - d[0], w.p.z - d[1]) < 0.7) {   // aboard: where to?
            w.drop(); J.who = null; thump(2.2); J.mk.drop(); const b = pick([J.a.x, J.a.z], 260 + 45 * k, 520 + 90 * k, [[J.a.x, J.a.z]]); J.b = b; J.len = go(b.name, b); J.par = J.len / (9 + 0.3 * k) + 8; J.ph = 'ride'; J.t = 0; J.bumps = 0; J.mk = mark(b.x, b.z, 'D', COL.taxi); X.say('To ' + b.name, 2);
          } else w.a.to = d;
        }
        return;
      }
      J.t += dt; if (X.stars() && !J.scared) { J.scared = 0.01; X.say('Your fare wants out. Pull over', 2.4, true); }
      if (J.scared) { if (stopped() || (J.scared += dt) > 25) { if (stopped()) alight(J, J.b); end('Your fare ran for it: no fare, no tip'); } return; }
      if (J.t > J.par * 2.4 + 20) { end('Your fare gave up on you'); return; }
      if (far(J.b.x, J.b.z) < 10 && stopped()) {
        alight(J, J.b); const base = (60 + 0.4 * J.len) * streak(J.n) * (1 + 0.05 * X.over('Maya')), tip = base * 0.5 * clamp((J.par * 1.5 - J.t) / (J.par * 0.7), 0, 1) * Math.max(0, 1 - 0.25 * J.bumps), amt = five(base + tip);
        X.pay(amt, J.one ? 'A lift' : 'Fare ' + (J.n + 1)); J.earned += amt; J.n++; J.mk.drop(); J.mk = null; X.bump('gigs'); if (J.one) { end(''); return; } best('taxi', J.n); if (J.n % 3 === 0) X.trust('Maya', 1); fare(J);
      }
    },
    tow(dt) {
      const J = JOB, c = J.car; if (AFOOT) { if ((J.out += dt) > 30) end(''); return; } J.out = 0; if (X.cur().cond <= 0) { end('The car is finished, and so is the shift'); return; }
      if (J.ph === 'pick') {
        if (far(c.x, c.z) < 9.5 && stopped()) { if ((J.hook += dt) > 1.6) { J.sol.drop(); J.sol = null; J.mk.drop(); const g = X.layout().spray, len = go('Leo’s garage', g); if (!J.par) { J.len = len; J.par = len / 8 + 12; } J.ph = 'haul'; J.mk = mark(g.x, g.z, 'L', COL.tow, 3.6, 3.9); X.say('Hooked up. Under 45, or it comes off', 2.6); chime([523, 659]); const b = hero.hb.l + c.hl + 1.5; c.set(P.x - Math.sin(P.h) * b, P.z - Math.cos(P.h) * b, P.h); J.cam = { o: hero.chase, d: hero.chase.d, h: hero.chase.h }; hero.chase.d += 6; hero.chase.h += 1.9; } } else J.hook = Math.min(J.hook, 0);   // (hooked, it is behind the player's car, whichever side of it they pulled up on)
        return;
      }
      J.t += dt; const f0 = Math.sin(P.h), f1 = Math.cos(P.h), hx = P.x - f0 * (hero.hb.l + 0.7), hz = P.z - f1 * (hero.hb.l + 0.7), d = Math.hypot(hx - c.x, hz - c.z) || 1, ux = (hx - c.x) / d, uz = (hz - c.z) / d, L = c.hl + 0.8; c.set(hx - ux * L, hz - uz * L, Math.atan2(ux, uz));   // on the bar: its nose follows the back of the player's car
      J.fast = speed() > 20.6 ? J.fast + dt : Math.max(0, J.fast - dt * 2);
      if (J.fast > 2.2) { uncam(J); J.drops++; J.fast = 0; J.ph = 'pick'; J.hook = -1.5; J.sol = solid(c.x, c.z, c.h); J.mk.drop(); J.mk = mark(c.x, c.z, 'B', COL.tow, 3.4, 3.7); go('The car that came off', { x: c.x, z: c.z }); X.say('It came off the hook. Go back for it', 2.4, true); chime([196]); return; }
      const g = X.layout().spray; if (far(g.x, g.z) < 10 && stopped()) {
        const amt = five((150 + 0.45 * J.len) * streak(J.n) * Math.max(0.4, 1 - 0.12 * J.bumps - 0.2 * J.drops) * (J.t < J.par ? 1.3 : 1) * (1 + 0.05 * X.over('Maya')));
        X.pay(amt, 'Tow ' + (J.n + 1)); J.earned += amt; J.n++; best('tow', J.n); X.bump('gigs'); if (J.n % 2 === 0) X.trust('Leo', 1); scrap(J); breakdown(J);
      }
    },
    valet(dt) {
      const J = JOB, V = FIXED[TOWN.id] && FIXED[TOWN.id].stand; if (!V) { end(''); return; }
      if (J.ph === 'idle') { if (!AFOOT || far(V.x, V.z) > 70) end(''); return; }   // between cars, on foot at the stand: walking off, or getting into a car, is the end of the shift
      if (J.ph !== 'run') return;                                                    // (the screen is going black)
      J.t += dt; if (AFOOT) { if ((J.out += dt) > 6) valetBack('You left a guest’s car standing in the street'); return; } J.out = 0;
      if (X.stars()) { valetBack('The police followed a guest’s car to the door'); return; } if (X.cur().cond < 0.72) { valetBack('The guest saw what you did to it'); return; }
      const to = J.to, d = far(to.x, to.z), dh = Math.abs(turn(P.h / D2 - to.h)); J.off = '';
      if (stopped() && d < 7) { if (d < 1.9 && dh < 20) { if ((J.hold += dt) > 0.7) valetBack(''); } else { J.hold = 0; J.off = d >= 1.9 ? feet(d) + ' from the middle of the bay' : 'Straighten it up'; } } else J.hold = 0;
    },
    race(dt) {
      const J = JOB, R = J.R; J.t += dt;
      if (J.t < 0) { keys.hand = true; const n = Math.ceil(-J.t); if (n !== J.cd && n <= 3) { J.cd = n; X.say(String(n), 0.9); chime([440]); } return; }   // on the line, the handbrake held
      if (J.cd) { J.cd = 0; keys.hand = false; X.say('Go', 1); chime([880]); }
      if (AFOOT) { if ((J.out += dt) > 3) end('You got out. ' + R.name + ' keeps the ' + X.money(J.stake)); return; } J.out = 0; if (X.cur().cond <= 0) { end('Wrecked. ' + R.name + ' keeps the ' + X.money(J.stake)); return; }
      const s = tapeAt(J, J.t), g = pointAt(J.route.pts, J.route.cum, s), gh = g[2] * D2, off = 3 * clamp(1 - s / 40, 0, 1); J.ghost.set(g[0] - Math.cos(gh) * off, g[1] + Math.sin(gh) * off, gh);   // (it sets off beside the player's car, and takes the line once it is clear of it)
      const c = J.cps[J.i], left = NAV.left(); J.gap = (J.route.at[J.i] - (left === null ? far(c.x, c.z) : left) - s) / (J.route.len / J.T);
      if (far(c.x, c.z) < 14) {
        J.i++; chime([784, 988]); J.mk.drop(); J.mk = null;
        if (J.i >= J.cps.length) {   // home first
          const s0 = X.S().side, key = 'r_' + R.id; if (!R.passing && J.tier >= (s0[key] || 0)) s0[key] = Math.min(3, J.tier + 1); X.pay(2 * J.stake, 'Race won'); X.trust('Leo', 1); X.bump('races'); R.coolT = 20; end(R.name + ' pays up: ' + X.money(J.stake) + ' of theirs, and yours back', true); return;
        }
        const nx = J.cps[J.i]; J.mk = mark(nx.x, nx.z, J.i === J.cps.length - 1 ? '★' : String(J.i + 1), COL.race, 6, 3.6, 1.7); go(J.i === J.cps.length - 1 ? 'The finish' : 'Checkpoint ' + (J.i + 1), nx);
      } else if (J.t >= J.T) { R.coolT = 20; end(R.name + ' got there first, and keeps the ' + X.money(J.stake)); }
    },
  };
  // =====================================================================================
  // A job of the player's own. HEISTS: what there is to take in each town, what it is worth, and the stars it is worth to the police. PLAN: the ways of doing
  // it, each [id, name, what it means, ...]: how in (what share comes out, seconds inside), with whom (their share), in what (what share it holds), how out
  // (what that costs beforehand). Then: drive to the place and stop (go); wait there with the engine running while they are inside (work); take them aboard,
  // and lose whatever police that brought (run). It pays once the stars are gone. Caught, or walked away from, it pays nothing
  // =====================================================================================
  const HEISTS = { kirkland: ['The jeweler’s back room', 6000, 3], redmond: ['The payroll office', 14000, 4], bellevue: ['The auction house', 30000, 5] }, PL = { how: 'loud', crew: 'solo', car: 'own', out: 'lose' };
  const PLAN = {
    how: [['loud', 'Loud: in at the front', 'The alarm goes as they go in. Twenty seconds inside, and all of it comes out.', 1, 20], ['quiet', 'Quiet: the back door, after hours', 'Thirty-five seconds inside. Nobody knows until they are coming out, and it is a star less. A fifth less comes out.', 0.8, 35], ['inside', 'Inside: Ines knows who is away', 'Her list costs $1,500. Twenty-five seconds, two stars less, a tenth less comes out.', 0.9, 25]],
    crew: [['solo', 'Nobody else', 'All of it is yours.', 0], ['dana', 'Dana, as the decoy', 'One police car fewer, and the rest slower to join. A fifth is hers.', 0.2], ['nora', 'Nora, on the roads', 'Nobody follows you down the first road you take out of town. 15% is hers.', 0.15], ['both', 'Dana and Nora', 'Both of them, for 35% between them.', 0.35]],
    car: [['own', 'Your own car', 'The one you know.', 1], ['van', 'The crew’s van', 'It holds more: three tenths more comes out. It is also a van.', 1.3]],
    out: [['lose', 'Lose them yourself', 'It costs nothing.', 0], ['switch', 'A fresh car, a few streets off', '$1,200. Stop beside it and you are in it, and two stars are gone.', 1200], ['door', 'Leo keeps his door open', '$800. Drive in at his garage and they have lost you, watching or not.', 800]],
  };
  const DECOY = { fewer: 1, slow: 6 }, HEADS = { how: 'How in', crew: 'With whom', car: 'In what', out: 'How out' }, planOf = (g, id) => PLAN[g].find(q => q[0] === (id || PL[g]));
  const heistOpen = () => X.did('bigone') && X.S().flags.offers !== 'diaz', planner = () => X.S().flags.vend === 'run', takeOf = () => five(HEISTS[TOWN.id][1] * planOf('how')[3] * planOf('car')[3] * (1 - planOf('crew')[3]) * (planner() ? 1.25 : 1));   // (planner: Vince has handed the planning over, after the ending: a quarter more, and again twice as soon)
  function plan() {                // from the phone: the plan, a choice in each of four things, and what it would come to
    X.panel({ kick: 'Vince · a job of your own', title: HEISTS[TOWN.id][0], verb: 'Do it', rows: () => {
      const s = X.S(), out = [], wait = X.asked() === 'heists' ? 0 : Math.ceil((s.ph.t_heist || 0) - s.played), cant = { inside: X.did('ines') ? '' : 'You know nobody who keeps such a list yet', dana: X.did('loop') ? '' : 'You have not met her', nora: X.did('road') ? '' : 'You have not met her', both: X.did('loop') && X.did('road') ? '' : 'You have not met them both', door: X.layout().spray ? '' : 'Leo has no garage in this town' };
      for (const g in PLAN) PLAN[g].forEach((q, k) => out.push({ id: g + '_' + q[0], head: k ? '' : HEADS[g], pic: dot(PL[g] === q[0]), name: q[1], text: q[2], tag: PL[g] === q[0] ? 'chosen' : '', verb: 'Choose', no: cant[q[0]] || '', stay: true, go: () => { PL[g] = q[0]; } }));
      for (const g in PLAN) if (cant[PL[g]]) PL[g] = PLAN[g][0][0];   // (a way that is not open cannot stay chosen)
      const fee = planOf('out')[3] + (PL.how === 'inside' ? 1500 : 0);
      out.push({ id: 'go', head: 'The job', who: 'Vince', name: 'Do it: ' + HEISTS[TOWN.id][0].charAt(0).toLowerCase() + HEISTS[TOWN.id][0].slice(1), text: 'About ' + X.money(takeOf()) + ' to you, once the police have lost you. It is worth ' + ['', 'one star', 'two stars', 'three stars', 'four stars', 'five stars'][Math.max(1, HEISTS[TOWN.id][2] - (PL.how === 'quiet' ? 1 : PL.how === 'inside' ? 2 : 0))] + ' to them.', tag: fee ? X.money(fee) : 'no outlay', fee,
        no: X.lvl('Vince') < 2 ? 'Vince does not trust you with a crew yet: ' + X.lvl('Vince') + ' of 5, and this takes 2' : wait > 0 ? 'Not twice in one night. Again in ' + clockText(wait) : X.stars() ? 'Not with the police after you' : inCar(), go: heist }); return out; } });
  }
  const dot = on => '<svg viewBox="0 0 96 96" role="img" aria-label="' + (on ? 'Chosen' : 'Not chosen') + '"><circle cx="48" cy="48" r="30" fill="none" stroke="' + (on ? '#ff5fa8' : 'rgba(255,255,255,.35)') + '" stroke-width="7"/>' + (on ? '<circle cx="48" cy="48" r="16" fill="#ff5fa8"/>' : '') + '</svg>';
  function heist() {               // the plan is made (and what it cost beforehand is paid): to the place
    const F = FIXED[TOWN.id], s = X.S(), how = planOf('how'), a = F.job || (F.job = pick([X.layout().home.x, X.layout().home.z], 260, 520, F.rivals.map(r => [r.x, r.z]), mulberry(31 + TOWN.id.length)));
    s.ph.t_heist = Math.round(s.played + (planner() ? 300 : 600)); JOB = { kind: 'heist', ph: 'go', n: 0, earned: 0, out: 0, bumps: 0, a, plan: Object.assign({}, PL), take: takeOf(), heat: HEISTS[TOWN.id][2], secs: how[4], t: 0, told: false, name: HEISTS[TOWN.id][0] };
    JOB.mk = mark(a.x, a.z, 'X', COL.heist, 3.4, 3.6, 1.6); go(JOB.name, a); X.say('Vince: “They will be at the door. Pull up and wait.”', 2.8);
  }
  RUN.heist = dt => {
    const J = JOB, pl = J.plan; if (!AFOOT && X.cur().cond <= 0) { end('The car is finished, and so is the job'); return; }
    if (AFOOT) { if ((J.out += dt) > (J.ph === 'go' ? 45 : 14)) end(J.ph === 'go' ? '' : 'You walked off and left them to it'); return; } J.out = 0;
    if (J.ph === 'go') {
      if (far(J.a.x, J.a.z) > 10 || !stopped()) return; if (X.stars()) { if (!J.told) { J.told = true; X.hint('Not with the police behind you'); } return; }
      J.ph = 'work'; J.t = J.secs; J.told = false; NAV.clear(); J.mk.drop(); J.mk = mark(J.a.x, J.a.z, 'X', COL.heist, 5.5, 3.6, 1.6); X.say('They are inside. Keep the engine running', 2.6); if (pl.how === 'loud') X.crime(J.heat, 'The alarm is going');
      if (pl.car === 'van') { const h = J.a.h * D2; J.car = prop('van', 0xf2f2f0); J.car.set(J.a.x + Math.sin(h) * 8 + Math.cos(h) * 1.3, J.a.z + Math.cos(h) * 8 - Math.sin(h) * 1.3, h); J.sol = solid(J.car.x, J.car.z, h); }
      return;
    }
    if (J.ph === 'work') {
      if ((J.t -= dt) > 0) return; if (far(J.a.x, J.a.z) > 14 || !stopped()) { if (!J.told) { J.told = true; X.say('They are out, and waiting at the door', 2.4, true); } return; }
      const run = () => {         // aboard: now the police know (if they did not already), and it is a matter of losing them
        J.ph = 'run'; J.t = 0; thump(2.6); J.mk.drop(); J.mk = null; if (pl.how !== 'loud') X.crime(Math.max(1, J.heat - (pl.how === 'quiet' ? 1 : 2)), 'Somebody saw them come out'); if (pl.crew === 'nora' || pl.crew === 'both') X.S().ph.gate = 1;
        if (pl.out === 'switch') { const q = pick([P.x, P.z], 170, 280), h = q.h * D2, x = q.x + Math.cos(h) * 1.3, z = q.z - Math.sin(h) * 1.3; J.sw = { x, z, h, ti: Math.floor(rnd() * 4), pi: Math.floor(rnd() * CAR_COLORS.length) }; J.car = prop(CAR_TYPES[J.sw.ti], CAR_COLORS[J.sw.pi]); J.car.set(x, z, h); J.sol = solid(x, z, h); J.mk = mark(x, z, 'S', COL.heist, 3.2, 3.5, 1.4); go('The fresh car, ' + q.name, q); }
        X.say(pl.out === 'door' ? 'They are in. Leo’s door is open' : pl.out === 'switch' ? 'They are in. Make for the fresh car' : 'They are in. Lose the police', 2.6);
      };
      if (pl.car !== 'van') { run(); return; } const c = J.car; J.ph = 'load';   // into the van, which is what they have loaded: the player's own car stays where it stands
      if (!X.fade(() => { J.sol.drop(); J.sol = null; c.drop(); J.car = null; X.drive({ body: 'van', ti: 0, pi: 0, x: c.x, z: c.z, h: c.h, cop: false, v: 0 }, 'lent'); run(); })) J.ph = 'work';
      return;
    }
    if (J.ph !== 'run') return; J.t += dt;
    if (J.sw && far(J.sw.x, J.sw.z) < 8 && stopped()) { const w = J.sw; J.sw = null; J.ph = 'load'; if (!X.fade(() => { scrap(J); NAV.clear(); X.drive({ ti: w.ti, pi: w.pi, x: w.x, z: w.z, h: w.h, cop: false, v: 0 }, 'lent'); X.shed(2); J.ph = 'run'; X.say(X.stars() ? 'A fresh car. They are still looking for the other one' : 'A fresh car, and nobody is looking for it', 2.6); })) { J.sw = w; J.ph = 'run'; } return; }
    if (!X.stars() && J.t > 1.5) { const s = X.S(); delete s.ph.gate; X.pay(J.take, 'The job'); J.earned = J.take; X.trust('Vince', 4); X.trust('Diaz', -3); X.bump('heists'); end('Clean away. ' + X.money(J.take) + ' is yours', true); }
  };
  function end(msg, good) {        // whatever is on is over: nothing of it is left in the street, and what it came to is said
    const J = JOB; if (!J) return; JOB = null; scrap(J); if (J.junk) for (const o of J.junk) o.drop(); if (J.kind === 'race') keys.hand = false; NAV.clear(); evT = 90 + 80 * rnd();
    if (J.kind === 'heist' && !good) { delete X.S().ph.gate; if (J.ph !== 'go') X.trust('Vince', -2); }   // (a job that went wrong after it was begun: Vince remembers)
    const sum = J.kind !== 'race' && J.kind !== 'heist' && !J.one && J.n ? (J.kind === 'taxi' ? J.n + (J.n === 1 ? ' fare' : ' fares') : J.kind === 'tow' ? J.n + (J.n === 1 ? ' tow' : ' tows') : J.n + (J.n === 1 ? ' car' : ' cars')) + ', ' + X.money(J.earned) : '';
    if (msg) { X.say(msg, 3, !good); if (sum) X.hint('That shift: ' + sum); } else if (sum) X.say('Shift over: ' + sum, 3);
  }

  // =====================================================================================
  // Street races. The way round is the rival's own, the same every time for each of their runs: from where they stand through a few checkpoints. Their car is
  // shown see-through (it cannot be run into), driven to a tape: slower through the corners, and the whole way in the time their pace makes of it
  // =====================================================================================
  function chain(start, cps) {     // the way from a start through each checkpoint in turn, as one line: its points, how far along it each lies, and where on it each checkpoint is
    const keep = [P.x, P.z, P.h], pts = [], at = []; let x = start.x, z = start.z, h = start.h * D2;
    for (const c of cps) { Object.assign(P, { x, z, h }); const R = NAV.plan({ name: '', x: c.x, z: c.z, h: 0, tgt: null, quiet: true }); if (R) { for (const p of R.pts) pts.push(p); x = R.end.x; z = R.end.z; h = R.end.hd * D2; } else { pts.push([x, z], [c.x, c.z]); x = c.x; z = c.z; } at.push(pts.length - 1); }
    Object.assign(P, { x: keep[0], z: keep[1], h: keep[2] }); const cum = cumLen(pts); return { pts, cum, len: cum[cum.length - 1], at: at.map(i => cum[i]) };
  }
  function tape(route, T) {        // when the rival's car is where: a time for every four meters of the way
    const n = Math.max(2, Math.ceil(route.len / 4)), tt = [0]; let h0 = null, slow = 0;
    for (let i = 1; i <= n; i++) { const a = pointAt(route.pts, route.cum, (i - 1) / n * route.len), b = pointAt(route.pts, route.cum, i / n * route.len), h = Math.atan2(b[0] - a[0], b[1] - a[1]), dh = h0 === null ? 0 : Math.abs(turn((h - h0) / D2)) * D2; h0 = h; slow = Math.max(slow * 0.8, Math.min(1, dh / 0.35)); tt.push(tt[i - 1] + (1 + 1.1 * slow) * (i < 7 ? 1.7 - 0.1 * i : 1)); }
    const k = T / tt[n]; for (let i = 0; i <= n; i++) tt[i] *= k; return { tt, n, i: 0 };
  }
  function tapeAt(J, t) { const q = J.tape, tt = q.tt, n = q.n; if (t >= tt[n]) return J.route.len; let i = q.i; while (i < n - 1 && tt[i + 1] < t) i++; while (i > 0 && tt[i] > t) i--; q.i = i; return (i + (t - tt[i]) / (tt[i + 1] - tt[i] || 1)) / n * J.route.len; }
  function raceStart(r, tier, stake) {   // the money is down: to the line (a rival's: the screen goes black, and the player's car is on it; a stranger's: where the two of them are)
    const dice = mulberry(r.seed + tier * 7919), here = !!r.passing, cps = here ? [r.to] : [], st = here ? { x: P.x, z: P.z, h: P.h / D2 } : r; let from = st;
    if (!here) for (let k = 0; k < 3 + tier; k++) { const c = pick([from.x, from.z], 230, 430, cps.map(q => [q.x, q.z]).concat([[st.x, st.z]]), dice); cps.push(c); from = c; }
    const begin = () => {
      if (!here) { TRAF.clear(r.x, r.z, 16); X.seat(r.x, r.z, r.h * D2); if (r.who) { r.who.drop(); r.who = null; } } const route = chain(st, cps), T = route.len / (here ? STRANGER[TOWN.id][1] : PACE[TOWN.id][tier]) + 3;
      JOB = { kind: 'race', R: r, tier, stake, cps, i: 0, t: -3.4, cd: 0, out: 0, n: 0, earned: 0, gap: 0, route, T, tape: tape(route, T), ghost: prop(r.body, r.color, true) }; JOB.ghost.set(st.x, st.z, st.h * D2);
      JOB.mk = mark(cps[0].x, cps[0].z, cps.length === 1 ? '★' : '1', COL.race, 6, 3.6, 1.7); go(cps.length === 1 ? 'The finish' : 'Checkpoint 1', cps[0]);
    };
    if (here) begin(); else X.fade(begin);
  }
  const disc = r => '<svg viewBox="0 0 96 96" role="img" aria-label="' + r.name + '"><circle cx="48" cy="48" r="48" fill="#' + r.color.toString(16).padStart(6, '0') + '"/><circle cx="48" cy="48" r="34" fill="#0c1017"/><text x="48" y="64" font-size="44" font-weight="900" text-anchor="middle" fill="#fff" font-family="system-ui,sans-serif">' + r.name[0] + '</text></svg>';
  function ask(r) {                // E at a rival: what to put on it
    const beat = X.S().side['r_' + r.id] || 0, tier = Math.min(2, beat), st = STAKES[TOWN.id][tier], n = 3 + tier;
    X.panel({ kick: 'Street race · ' + r.st, title: r.name, verb: 'Race', rows: () => st.map((amt, k) => ({ id: 'race' + k, pic: disc(r), name: X.money(amt) + ' on it', tag: 'wins ' + X.money(2 * amt), fee: amt, no: '', go: () => raceStart(r, tier, amt),
      text: (beat >= 3 ? 'Their best run, again. ' : 'Run ' + (tier + 1) + ' of 3. ') + n + ' checkpoints. Get to the last one before the see-through car does, and it comes back doubled.' })) });
  }

  // =====================================================================================
  // What stands in each town for all this: the rivals at their cars, and in Bellevue the valet stand. Each is put up once the story has opened it. Their cars
  // are solid only while these streets are being played: stop() takes that away again, and here it is put back
  // =====================================================================================
  function fixed(dt) {
    const id = TOWN.id, L = X.layout(); if (!L) return; let F = FIXED[id];
    if (!F) {
      F = FIXED[id] = { rivals: [], stand: null }; const seeds = [[L.home.x, L.home.z]].concat([L.spray, L.chop].filter(Boolean).map(q => [q.x, q.z]), L.fronts.map(q => [q.x, q.z])), R = roads();
      (RIVALS[id] || []).forEach((r, k) => {   // each as far as can be from the places the town has already, and from the other
        let b = null, bd = -1; for (const q of R) { let d = 1e9; for (const s of seeds) d = Math.min(d, Math.hypot(q.x - s[0], q.z - s[1])); if (d > bd) { bd = d; b = q; } } if (!b) return; seeds.push([b.x, b.z]);
        F.rivals.push({ id: r[0], name: r[1], body: r[2], color: r[3], look: r[4], seed: 1000 * (k + 1) + id.length, x: b.x, z: b.z, h: b.h, st: b.name, up: false, car: null, sol: null, mk: null, who: null, coolT: 0 });
      });
      if (id === 'bellevue' && L.top) { const c = NAV.curb({ name: '', x: L.top.x, z: L.top.z, h: 0, tgt: null, quiet: true }); if (c) F.stand = { x: c.x, z: c.z, h: c.hd, mk: null }; }
    }
    const open = X.did('showoff'), racing = !!JOB && JOB.kind === 'race';
    for (const r of F.rivals) {
      if (!open) continue; const h = r.h * D2, cx = r.x + Math.cos(h) * 2.4, cz = r.z - Math.sin(h) * 2.4; r.coolT = Math.max(0, r.coolT - dt);
      if (!r.up) { r.up = true; r.car = prop(r.body, r.color, false, true); r.car.set(cx, cz, h); r.mk = mark(r.x, r.z, 'R', COL.race, 3.2, 3.5, 1.6); } if (!r.sol) r.sol = solid(cx, cz, h);
      const d = far(r.x, r.z), live = r.who && r.who.live(); if (d < 130 && !live && !racing) r.who = figure(curbAt(r), r.look, false); else if (live && d > 170) { r.who.drop(); r.who = null; }
    }
    if (F.stand && !F.stand.mk && X.did('name')) F.stand.mk = mark(F.stand.x, F.stand.z, 'V', COL.valet, 3.2, 3.5, 1.6);
    // what has been opened is said, once each (n_ and its name is kept), and not all at once
    if ((newsT -= dt) <= 0 && !JOB && !X.stars()) { const s = X.S().side, k = ['taxi', 'tow', 'race', 'heist', 'valet'].find(q => !s['n_' + q] && (q === 'heist' ? heistOpen() : X.did(q === 'race' ? 'showoff' : GIGS[q].after))); if (k) { s['n_' + k] = 1; newsT = 7; chime([659, 880]); toast(k === 'race' ? 'Street racers are out: pull up at an R on the map and put money on it' : k === 'heist' ? 'New on the phone (P): Vince · plan a job of your own' : 'New on the phone (P): ' + GIGS[k].who + ' · ' + GIGS[k].name.toLowerCase(), '#12798a', 5); } }
  }

  // =====================================================================================
  // Things that happen. Every couple of minutes at the wheel with nothing else on, one of: a getaway car running through town, to be rammed to a stop for the
  // sergeant; somebody broken down who wants a lift (one fare, with a good tip); a stranger alongside who wants to race to somewhere for money (E takes it up)
  // =====================================================================================
  function evEnd(msg) { const E = EV; if (!E) return; EV = null; scrap(E); if (E.c && TRAF.cars.indexOf(E.c) >= 0) { TRAF.flash(null); TRAF.keep(E.c, false); E.c.pace = E.pace; } if (msg) X.hint(msg); evT = 110 + 90 * rnd(); }
  function events(dt) {
    const E = EV;
    if (E) {
      E.t -= dt; const at = (200 - E.t) % 0.9, pulse = at < 0.13 || (at > 0.26 && at < 0.39) ? 1 : 0;
      if (E.kind === 'getaway') { if (TRAF.cars.indexOf(E.c) < 0 || E.t <= 0) evEnd(E.t <= 0 ? 'The getaway car is gone' : ''); else TRAF.blink(pulse, 1); }
      else if (E.kind === 'lift') {
        if (E.t <= 0 || far(E.a.x, E.a.z) > 450 || !E.who.live()) evEnd('');
        else if (!JOB && far(E.a.x, E.a.z) < 15 && stopped() && !X.stars() && !X.cur().cop) { EV = null; JOB = { kind: 'taxi', one: true, n: 0, earned: 0, out: 0, bumps: 0, ph: 'pick', a: E.a, b: null, t: 0, wait: 0, told: false, scared: 0, look: E.look, who: E.who, mk: E.mk, junk: [E.car, E.sol] }; evT = 110 + 90 * rnd(); }
      } else if (E.kind === 'dare') { if (E.t <= 0 || JOB || AFOOT || X.stars()) evEnd(''); else if (E.c && TRAF.cars.indexOf(E.c) >= 0) TRAF.blink(pulse, 1); }
      return;
    }
    const want = X.asked() === 'getaways', badge = X.S().flags.dend === 'badge';   // (after the ending. The story is asking for getaway cars: they come four times as soon, and nothing else does. On the sergeant's books: things happen half as soon again, getaways more than the rest, and they pay double)
    if (JOB || AFOOT || X.stars() || WAYS.astray() || (evT -= dt * (want ? 4 : badge ? 1.5 : 1)) > 0) return; evT = 25;   // (if nothing can be made to happen now, it is looked at again in a while)
    const can = ['lift']; if (X.did('lights')) can.push('getaway'); if (badge) can.push('getaway', 'getaway'); if (X.did('showoff') && X.own()) can.push('dare'); const k = window.TEST && TEST.sideEv ? TEST.sideEv : want ? 'getaway' : can[Math.floor(rnd() * can.length)];
    const cars = TRAF.cars.filter(c => !c.cop && !c.ch && !c.kn && !c.free && !c.keep && c.halt <= 0);
    if (k === 'getaway') {
      const pool = cars.filter(c => TRAF.keeps(c) && far(c.x, c.z) > 70 && far(c.x, c.z) < 240); if (!pool.length) return; const c = pool[Math.floor(rnd() * pool.length)];
      EV = { kind: 'getaway', c, t: 75, pace: c.pace, pay: (350 + 150 * Math.min(9, X.chapter())) * (badge ? 2 : 1) }; TRAF.keep(c, true); TRAF.flash(c); c.pace = 1.45; toast('Sergeant Diaz: a getaway car is running through ' + TOWN_INFO[TOWN.id].name + '. Ram it to a stop (! on the map)', '#12798a', 5); chime([659, 880]);
    } else if (k === 'lift') {
      const a = pick([P.x, P.z], 120, 260), h = a.h * D2, x = a.x + Math.cos(h) * 1.3 + Math.sin(h) * 6, z = a.z - Math.sin(h) * 1.3 + Math.cos(h) * 6, look = X.looks[Math.floor(rnd() * X.looks.length)];
      EV = { kind: 'lift', a, t: 110, look, who: figure(curbAt(a), look, true), mk: mark(a.x, a.z, '?', COL.ev), car: prop(CAR_TYPES[Math.floor(rnd() * 4)], CAR_COLORS[Math.floor(rnd() * CAR_COLORS.length)]), sol: solid(x, z, h) }; EV.car.set(x, z, h);
      toast('Somebody has broken down on ' + a.name + ' and wants a lift (? on the map)', '#12798a', 5); chime([659, 880]);
    } else if (k === 'dare') {
      const c = cars.filter(q => far(q.x, q.z) < 45).sort((a, b) => far(a.x, a.z) - far(b.x, b.z))[0], to = pick([P.x, P.z], 380, 620), S0 = STRANGER[TOWN.id];
      EV = { kind: 'dare', t: 14, c: c || null, pace: c ? c.pace : 1, to, stake: S0[0], r: { id: 'x', name: 'The stranger', passing: true, seed: Math.floor(rnd() * 1e6), body: c ? CAR_TYPES[c.ti] : 'sedan', color: c ? CAR_COLORS[c.pi] : 0x9aa3ad, coolT: 0 } }; if (c) TRAF.flash(c);
      toast('A driver beside you is flashing their lights: they want to race', '#12798a', 4); chime([659, 880]);
    }
  }
  // =====================================================================================
  // Voss's people. Once the story has got to him, every so often one of the player's businesses is shut by a crew of his: their cars stand outside it, and it
  // makes nothing until they are run off. That is done by ramming: each of their cars gives up after a good knock or a few lighter ones. A man on the door
  // (86_city.js, UPS) makes a business half as likely to be the one they pick, and brings a car fewer. ph.t_hit: when, in time played, they come next
  // =====================================================================================
  let TURF = null;   // the crew outside the business that is shut, while the player is in its town: { id, f, n, cars: [{ car, sol, mk, hp }], men: [figure], done }
  const SUIT = [0x1f2937, 0x1f2937, 0xd9a47e, 0x1b1512, 0x101114, 1], townOf = id => id.split('_')[1]; MAN.know(SUIT, { f: 0, hair: 'slick', up: 3, low: 0, car: 0, face: 2, hand: 0, trim: 0xf2f2f0, build: 1.08 });
  function turfDrop() { const T = TURF; if (!T) return; TURF = null; for (const q of T.cars) scrap(q); for (const m of T.men) m.drop(); }
  function turf() {
    const s = X.S(), id = Object.keys(s.shut)[0];
    if (id && !X.voss()) { X.reopen(id); turfDrop(); toast('Voss’s people have gone from the ' + X.frontName(id) + '. It is open again', '#12798a', 5); return; }   // (the ledger has gone where it finishes him, with one of them still shut: they are nobody's people now)
    if (!id) {                     // nothing is shut: when it is time, and nothing else is going on, they come for one
      if (TURF && !TURF.done) turfDrop(); const mine = X.fronts(); if (!X.voss() || !mine.length) return; const want = X.asked() === 'turf'; if (!s.ph.t_hit || (want && s.ph.t_hit > s.played + 80)) s.ph.t_hit = Math.round(s.played + (want ? 40 + 30 * rnd() : 420 + 240 * rnd()));   // (want: the story, after the ending, is asking for them: within a minute or so, and to this town if there is a business of the player's here)
      if (s.played < s.ph.t_hit || JOB || EV || X.stars()) return;
      const pool = []; for (const k of mine) { pool.push(k); if (!X.biz(k, 'dr')) pool.push(k); } const here = want ? pool.filter(k => townOf(k) === TOWN.id) : [], from = here.length ? here : pool, hit = from[Math.floor(rnd() * from.length)]; delete s.ph.t_hit; s.shut[hit] = Math.max(1, Math.round(s.played)); X.redress();
      toast('Maya: Voss’s people have shut the ' + X.frontName(hit) + (townOf(hit) !== TOWN.id ? ' in ' + TOWN_INFO[townOf(hit)].name : '') + '. It makes nothing until you run them off', '#8a3324', 6); chime([330, 262]); return;
    }
    if (townOf(id) !== TOWN.id) { if (TURF) turfDrop(); return; }
    if (!TURF) {                   // the crew, outside it: their cars along the street, and two of them at the door
      const f = X.layout().fronts.find(q => q.id === id); if (!f) return; let c = null;   // the nearest bit of street to its door, looking outward: the cars stand there, along the curb
      for (let d = 2.5; d <= 20 && !c; d += 2.5) for (let a = 0; a < 12 && !c; a++) { const x = f.x + Math.sin(a * 0.5236) * (d + 1.6), z = f.z + Math.cos(a * 0.5236) * (d + 1.6); if (onRoad(f.x + Math.sin(a * 0.5236) * d, f.z + Math.cos(a * 0.5236) * d) && onRoad(x, z)) c = { x, z, h: a * 0.5236 + Math.PI / 2 }; }
      if (!c) { const q = NAV.curb({ name: '', x: f.x, z: f.z, h: 0, tgt: null, quiet: true }); if (!q) return; c = { x: q.x, z: q.z, h: q.hd * D2 }; }
      const h = c.h, n = Math.max(1, (TOWN.id === 'kirkland' ? 2 : 3) - X.biz(id, 'dr')); TURF = { id, f, n, cars: [], men: [], done: false };
      for (let k = 0; k < n; k++) { const o = (k - (n - 1) / 2) * 6.6, x = c.x + Math.sin(h) * o, z = c.z + Math.cos(h) * o, q = { hp: 12, car: prop('sedan', 0x16181c), sol: solid(x, z, h), mk: mark(x, z, '!', '#d92d20', 2.4, 3.2, 1.1) }; q.car.set(x, z, h); TURF.cars.push(q); }
      for (let k = 0; k < 2; k++) TURF.men.push(figure({ x: f.x + (k ? 1.1 : -1.1), z: f.z + (k ? 0.5 : -0.5), h: Math.atan2(c.x - f.x, c.z - f.z) }, SUIT, false));
    }
    const T = TURF; if (T.done || T.cars.some(q => q.hp > 0)) return;
    T.done = true; X.reopen(id); X.pay(five((200 + 0.02 * T.f.cost) * (s.flags.xend === 'hold' ? 2 : 1)), 'What they left behind'); X.trust('Maya', 2); X.bump('turf'); X.say('They are gone. The ' + T.f.name + ' is open again', 3); chime([523, 659, 784, 1047]);   // run off
    for (const m of T.men) if (m.live()) { m.a.bye = true; m.a.to = [m.p.x + Math.sin(m.p.h + 2.6) * 30, m.p.z + Math.cos(m.p.h + 2.6) * 30]; m.a.then = q => PEDS.uncast(q); m.p.sp = 4.2; }
    X.later(20, () => { if (TURF === T) turfDrop(); });
  }
  // (the car's own hooks, 60_car.js; each passes on to whoever had the hook before) The getaway car, rammed: it stops, and that is no hit and run. Every knock while a gig is on is counted. And a knock on one of Voss's cars goes to running it off
  const strike0 = onStrike; onStrike = (sp, car, blow) => {
    if (EV && EV.kind === 'getaway' && car === EV.c) { if (blow && sp > 3) { const E = EV; evEnd(''); car.halt = 14; spent = car; spentT = 8; X.pay(E.pay, 'Getaway stopped'); X.trust('Diaz', 3); X.trust('Vince', -1); X.bump('getaways'); X.say('Stopped. The sergeant’s people have it from here', 2.6); } if (strike0) strike0(sp, car, false); return; }
    if (car === spent && spentT > 0) { if (strike0) strike0(sp, car, false); return; }   // (the getaway car that was just stopped: a second bump as the two come to rest is no hit and run either)
    if (strike0) strike0(sp, car, blow);
  };
  const crash0 = onCrash; onCrash = (kind, power, dist0, px, pz, vx, vz) => {
    if (JOB && dist0 === 0 && kind !== 'brush' && power > 1.8 && bumpT <= 0) { JOB.bumps++; bumpT = 1; }
    if (TURF && !TURF.done && dist0 === 0 && power > 1.5) { const q = TURF.cars.find(c => c.hp > 0 && Math.hypot(px - c.car.x, pz - c.car.z) < 3.6);
      if (q) { q.hp -= power; SMOKE.burst(q.car.x, q.car.z, 0, 0, 1); if (q.hp <= 0) { q.mk.drop(); q.mk = null; q.car.g.rotation.z = 0.08; const left = TURF.cars.filter(c => c.hp > 0).length; chime([262, 196]); if (left) X.say('That one is finished. ' + left + ' to go', 2); } } }
    if (crash0) crash0(kind, power, dist0, px, pz, vx, vz);
  };

  // =====================================================================================
  // What 86_city.js asks of this file
  // =====================================================================================
  function update(dt) {            // each step on the streets
    if (spentT > 0 && (spentT -= dt) <= 0) spent = null;
    bobT += dt; bumpT -= dt; const b = Math.sin(bobT * 2.2) * 0.16; for (const m of MK) m.icon.position.y = m.y + b;
    for (let i = LEFT.length - 1; i >= 0; i--) if (TRAF.unseen(LEFT[i].car)) { scrap(LEFT[i]); LEFT.splice(i, 1); }
    if ((tickT -= dt) <= 0) { tickT = 0.5; fixed(0.5); turf(); }
    if (JOB) RUN[JOB.kind](dt); events(dt);
  }
  function near() {                // what E would do here, if it is one of this file's -> it, or null
    const F = FIXED[TOWN.id]; if (!F) return null; const slow = AFOOT || speed() < 3;
    if (EV && EV.kind === 'dare' && !JOB) return { k: 'dare' };
    if (!JOB && slow) for (const r of F.rivals) if (r.up && far(r.x, r.z) < (AFOOT ? 5 : 7.5)) return { k: 'rival', r };
    if (F.stand && F.stand.mk && slow && far(F.stand.x, F.stand.z) < (AFOOT ? 5 : 7.5) && (!JOB || (JOB.kind === 'valet' && JOB.ph === 'idle'))) return { k: 'stand' };
    return null;
  }
  function words(q) {              // ... said in a few words -> [text, can it be done]
    if (X.stars()) return ['Lose the police first', false];
    if (q.k === 'dare') return EV && EV.kind === 'dare' ? ['Race the stranger to ' + EV.to.name + ' · ' + X.money(EV.stake) + ' on it', X.S().cash >= EV.stake] : ['', false];   // (gone already: they drove on)
    if (q.k === 'rival') return AFOOT ? [q.r.name + ' races people who bring a car', false] : X.cur().cop ? [q.r.name + ' does not race the police', false] : X.cur().cond <= 0 ? ['Not in a wreck', false] : q.r.coolT > 0 ? [q.r.name + ' needs a minute', false] : ['Race ' + q.r.name + ', for money', true];
    return !AFOOT ? ['The valet stand: get out to take a shift', false] : ['Park the next guest’s car', true];
  }
  function act(q) {                // ... and doing it
    if (q.k === 'dare') { const E = EV; if (!E || E.kind !== 'dare') return; const c = E.c; EV = null; if (c && TRAF.cars.indexOf(c) >= 0) { TRAF.flash(null); TRAF.take(c); } X.pay(-E.stake, 'On the race'); E.r.to = E.to; raceStart(E.r, 0, E.stake); }
    else if (q.k === 'rival') ask(q.r);
    else X.fade(valetGo);
  }
  function pins(put) {             // on the maps: put(x, z, letter, color, held at the rim when off the little map, size)
    const F = FIXED[TOWN.id], J = JOB, E = EV; if (F) { for (const r of F.rivals) if (r.up) put(r.x, r.z, 'R', COL.race, false, 11); if (F.stand && F.stand.mk) put(F.stand.x, F.stand.z, 'V', COL.valet, false, 11); }
    if (J) { if (J.mk) put(J.mk.x, J.mk.z, J.mk.text, J.mk.bg, true, 13); if (J.ghost) put(J.ghost.x, J.ghost.z, '', COL.race, true, 7); }
    if (E) { if (E.mk) put(E.mk.x, E.mk.z, E.mk.text, E.mk.bg, true, 12); if (E.kind === 'getaway') put(E.c.x, E.c.z, '!', COL.ev, true, 12); }
    if (TURF) for (const q of TURF.cars) if (q.hp > 0) put(q.car.x, q.car.z, '!', '#d92d20', true, 9);
  }
  function spots(add) { const F = FIXED[TOWN.id]; if (!F) return; for (const r of F.rivals) if (r.up) add('Race: ' + r.name, 'A rival, on ' + r.st + '. Money goes on it', r.x, r.z); if (F.stand && F.stand.mk) add('Valet stand', 'Ines’s guests’ cars, to park', F.stand.x, F.stand.z); }   // on the full map's list
  const keys3 = () => X && X.did('showoff') ? [[COL.race, 'Rival to race'], [COL.taxi, 'Fare'], [COL.tow, 'Tow'], [COL.valet, 'Valet']] : [];   // ... and its key
  function line() {                // the heading while something is on -> [what it says, how full the bar under it is, the short of it for when the police have the heading], or null
    const J = JOB, E = EV;
    if (!J) { if (E && E.kind === 'getaway') return ['Getaway car · ram it to a stop · ' + Math.ceil(E.t) + ' s', clamp(E.t / 75, 0, 1)]; if (!TURF || TURF.done) return null; const left = TURF.cars.filter(q => q.hp > 0).length; return ['The ' + TURF.f.name + ' is shut · ram Voss’s cars off it · ' + left + ' to go', 1 - left / TURF.n]; }
    if (J.kind === 'taxi') return J.ph === 'pick' ? [(J.one ? 'A lift' : 'Fare ' + (J.n + 1)) + ' · waiting on ' + J.a.name + ' · ' + feet(far(J.a.x, J.a.z)), 0] : [(J.one ? 'A lift' : 'Fare ' + (J.n + 1)) + ' · to ' + J.b.name + ' · ' + clockText(J.t) + (J.bumps ? ' · ' + J.bumps + (J.bumps === 1 ? ' knock' : ' knocks') : ''), clamp((J.par * 1.5 - J.t) / (J.par * 0.7), 0, 1) * Math.max(0, 1 - 0.25 * J.bumps)];
    if (J.kind === 'tow') return J.ph === 'pick' ? ['Tow ' + (J.n + 1) + ' · ' + (J.hook > 0 ? 'hooking up' : (J.drops ? 'the car that came off' : 'breakdown on ' + J.a.name) + ' · ' + feet(far(J.car.x, J.car.z)) + ' · stop beside it'), clamp(J.hook / 1.6, 0, 1)] : ['Tow ' + (J.n + 1) + ' · to Leo’s garage · ' + mph() + ' mph, under 45 · ' + clockText(J.t), clamp(1 - J.t / J.par, 0, 1)];
    if (J.kind === 'heist') return J.ph === 'go' ? ['The job · ' + J.name.charAt(0).toLowerCase() + J.name.slice(1) + ' · ' + feet(far(J.a.x, J.a.z)) + ' · pull up and stop', 0] : J.ph === 'work' ? [J.t > 0 ? 'They are inside · ' + Math.ceil(J.t) + ' s · stay at the door' : 'They are out · pull up at the door', clamp(1 - J.t / J.secs, 0, 1), J.t > 0 ? 'Inside: ' + Math.ceil(J.t) + ' s' : 'They are out: back to the door'] : ['The job · ' + X.money(J.take) + ' aboard · ' + (J.sw ? 'the fresh car is at the S' : J.plan.out === 'door' && X.stars() && X.layout().spray ? 'Leo’s door is open (P)' : 'lose the police'), 0, X.money(J.take) + ' aboard' + (J.sw ? ', the fresh car is at the S' : J.plan.out === 'door' && X.layout().spray ? ', Leo’s door is open (P)' : '')];
    if (J.kind === 'valet') return J.ph === 'run' ? ['Guest ' + (J.n + 1) + ' · ' + (J.off || 'to ' + (J.to.name === 'the stand' ? 'the stand' : 'the bay on ' + J.to.name)) + ' · ' + clockText(J.t), clamp((J.par * 1.4 - J.t) / (J.par * 0.6), 0, 1)] : ['Valet · ' + J.n + (J.n === 1 ? ' car' : ' cars') + ' parked · E at the stand for the next', 0];
    return J.t < 0 ? ['Race · ' + J.R.name + ' · ' + J.cps.length + (J.cps.length === 1 ? ' checkpoint' : ' checkpoints'), 0] : ['Race · ' + J.R.name + ' · ' + (J.i === J.cps.length - 1 ? 'the finish' : 'checkpoint ' + (J.i + 1) + ' of ' + J.cps.length) + ' · ' + Math.abs(J.gap).toFixed(1) + ' s ' + (J.gap >= 0 ? 'ahead' : 'behind'), clamp(J.t / J.T, 0, 1), 'Race: ' + Math.abs(J.gap).toFixed(1) + ' s ' + (J.gap >= 0 ? 'ahead' : 'behind')];
  }
  function calls() {               // the phone's rows for work: what is on, to be called off; and each gig the story has opened
    const out = [], J = JOB, sid = Object.keys(X.S().shut)[0];
    if (sid) out.push({ id: 'shut', who: 'Maya', name: 'The ' + X.frontName(sid) + ' is shut', text: 'Voss’s people are outside it' + (townOf(sid) !== TOWN.id ? ', in ' + TOWN_INFO[townOf(sid)].name : '') + '. Ram their cars off it, and it is yours again.', tag: '', verb: 'Arrows to it', no: townOf(sid) !== TOWN.id ? 'It is in ' + TOWN_INFO[townOf(sid)].name : J ? 'One thing at a time' : '', go: () => { const f = X.layout().fronts.find(q => q.id === sid); if (f) go('The ' + f.name, f); } });
    if (J) out.push({ id: 'stop', who: J.kind === 'race' ? null : J.kind === 'heist' ? 'Vince' : GIGS[J.kind].who, pic: J.kind === 'race' ? disc(J.R) : '', name: J.kind === 'race' ? 'Give up the race' : J.kind === 'heist' ? 'Call the job off' : 'Call it a day', text: J.kind === 'race' ? 'The money stays with ' + J.R.name + '.' : J.kind === 'heist' ? 'Nothing comes of it, and what it cost beforehand is spent.' : 'So far: ' + X.money(J.earned) + '.', tag: '', no: J.ph === 'back' || J.ph === 'load' ? 'In a moment' : '', go: () => { if (J.kind === 'valet' && J.ph === 'run') valetBack('You handed the keys back'); else end(J.kind === 'race' ? 'You gave it up. ' + J.R.name + ' keeps the ' + X.money(J.stake) : J.kind === 'heist' ? 'The job is off' : ''); } });
    if (heistOpen()) out.push({ id: 'plan', who: 'Vince', name: 'Plan a job of your own', text: HEISTS[TOWN.id][0] + ', here in ' + TOWN_INFO[TOWN.id].name + ': how in, with whom, in what, and how out.', tag: 'up to ' + X.money(five(HEISTS[TOWN.id][1] * 1.3 * (planner() ? 1.25 : 1))), no: J ? 'One thing at a time' : '', go: plan });
    for (const k in GIGS) { const g = GIGS[k]; if (!X.did(g.after)) continue; const b = X.S().side['b_' + k] || 0; out.push({ id: k, who: g.who, name: g.name, text: g.text + (b ? ' Your best: ' + b + ' in a row.' : ''), tag: 'work', no: J ? 'One thing at a time' : X.stars() ? 'Not with the police after you' : g.no(), go: () => { if (k === 'valet') { const V = FIXED[TOWN.id] && FIXED[TOWN.id].stand; if (V) { go('The valet stand', V); X.hint('Walk up to the V at the tower, and press E'); } } else start(k); } }); }
    return out;
  }
  // The road out of town (88_roads.js, leaving). What is on that stays in town, for the warning on the way out ('' when the road is as good as any street: with the crew of a job aboard it is the way to
  // lose the police); and the end of it, when the player drives on regardless
  function local() {
    const J = JOB; if (!J) return ''; const f = J.kind === 'taxi' ? (J.ph === 'pick' ? 'Your fare' : J.b.name) : J.kind === 'tow' ? (J.ph === 'pick' ? 'The breakdown' : 'Leo’s garage') : J.kind === 'race' ? 'The race' : J.kind === 'valet' ? (J.ph !== 'run' ? '' : J.to.name === 'the stand' ? 'The stand' : 'The bay') : J.ph === 'go' || J.ph === 'work' ? 'The job' : ''; return f;
  }
  function strayed() {
    const J = JOB; if (!J) return; if (J.kind === 'valet') { valetBack('You took a guest’s car out of town'); return; }
    if (J.kind === 'tow' && J.ph === 'haul') { const c = J.car; J.car = null; LEFT.push({ car: c, sol: solid(c.x, c.z, c.h) }); }      // (the car that was on the bar stays where it came off)
    end(J.kind === 'taxi' ? (J.ph === 'ride' ? 'Your fare has had enough of the scenic route' : 'Your fare found another ride') : J.kind === 'tow' ? (J.ph === 'haul' ? 'Leo’s people have to fetch that one themselves' : 'Somebody else towed it') : J.kind === 'race' ? 'You left the race. ' + J.R.name + ' keeps the ' + X.money(J.stake) : 'The job is off');
  }
  function stop(why, over) {       // from 86_city.js: caught, or the streets are being left (for the menu, a job, another town). Nothing of this file's is left standing in anyone's way (a guest's car driven off to another town is held against the player). over: along the road, with the crew of a job aboard: that goes on
    for (const o of LEFT.splice(0)) scrap(o);
    if (JOB && why === 'town' && over && JOB.kind === 'heist' && JOB.ph === 'run') { scrap(JOB); JOB.sw = null; }
    else if (JOB) { const J = JOB; if (J.kind === 'valet' && X.cur().lent) { JOB = null; scrap(J); NAV.clear(); if (why === 'town') X.trust('Ines', -2); } else end(why === 'busted' ? (J.kind === 'race' ? J.R.name + ' keeps the ' + X.money(J.stake) : '') : ''); }
    if (EV) evEnd(''); if (why === 'busted') return; turfDrop();
    for (const id in FIXED) for (const r of FIXED[id].rivals) { if (r.sol) { r.sol.drop(); r.sol = null; } if (r.who) { r.who.drop(); r.who = null; } }
  }
  return { plug: x => { X = x; JOB = null; EV = null; spent = null; spentT = 0; evT = 100 + 60 * rnd(); tickT = 0; newsT = 6; }, busy: () => !!JOB, kit: { roads, prop, solid }, ease: () => JOB && JOB.kind === 'heist' && JOB.ph === 'run' && (JOB.plan.crew === 'dana' || JOB.plan.crew === 'both') ? DECOY : null, door: () => !!JOB && JOB.kind === 'heist' && JOB.ph === 'run' && JOB.plan.out === 'door', update, near, words, act, pins, spots, keys: keys3, line, calls, stop, local, strayed, goal: () => EV && EV.kind === 'getaway' ? { name: 'The getaway car', x: EV.c.x, z: EV.c.z } : null, state: () => JOB ? JOB.kind + ':' + (JOB.ph || (JOB.t < 0 ? 'line' : 'run')) + ':' + JOB.n : EV ? 'ev:' + EV.kind : TURF ? 'turf:' + TURF.cars.filter(q => q.hp > 0).length : '', peek: () => ({ JOB, EV, TURF, FIXED: FIXED[TOWN.id] }) };   // (kit: what 86_heat.js borrows to put the police's own things in the street. peek: for the test scenarios, which have to know where to drive to)
})();
