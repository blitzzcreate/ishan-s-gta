// =====================================================================================
// Pursuit: the other game for the town at night, and Manhunt turned round. The police
// come after you: two cars at first, then another every so often, sooner each time, until
// every car in town is a police car on your tail. Let one of them touch you and it is
// over: what counts is how long you last. The gates stay open: drive through one and
// the nearest cars come through after you, one by one, and that town's cars join in too.
// How the cars drive while they are after you is in 70_traffic.js; how a police car
// looks is in 46_police.js.
// =====================================================================================
const CHASE = (() => {
  const CG = Object.assign({ first: 8, each: 0.87, least: 2.8, lo: 60, start: 2 }, TEST.cg || {}), FIRST = CG.first, EACH = CG.each, LEAST = CG.least, CARRY = 14;   // seconds before the second car joins; each wait after that is this much of the one before, down to LEAST; how many cars at most follow through a gate
  const RULES_TEXT = 'Two police cars are coming for you, and more will join them until every car in town is after you. If one touches you, it is over. The gate stays open: they follow you through.';
  const el = { t: $('chT'), l: $('chL'), bar: $('chBar'), n: $('chN'), tm: $('chTm'), msg: $('chMsg'), end: $('chEnd'), endT: $('chEndT'), endS: $('chEndS'), again: $('chAgain'), home: $('chHome'), heat: $('chHeat'), btn: $('bChase') };
  const rnd = window.TEST ? mulberry(TEST.chaseseed || 31) : Math.random, shown = {};
  let state = 'off', t = 0, clock = 0, gap = FIRST, joinT = 0, most = 0, trips = 0, near = 1e9, pend = [], plan = 0, came = 0, todBefore = null, msgT = 0, allSaid = false, heatK = -1;   // pend: cars still on their way through the gate; plan: how many set off through it; came: how many are out
  const far = c => Math.hypot(c.x - P.x, c.z - P.z), labels = () => { $('bTod').firstChild.textContent = $('hTime').textContent = 'Time: ' + todName; };
  const clockText = v => Math.floor(v / 60) + ':' + String(Math.floor(v % 60)).padStart(2, '0'), count = n => n === 1 ? 'One police car' : n === 2 ? 'Two police cars' : n + ' police cars';
  function say(text, secs, warn) { el.msg.textContent = text; el.msg.classList.toggle('warn', !!warn); el.msg.classList.add('show'); msgT = secs; }
  function join(first) {          // one more police car comes after you. By choice it is a car out of your sight and not right on top of you, which changes into a police car
    // where you cannot see it happen (one left in police dress by an earlier run just puts its lights back on). If every other car is in view, a new one drives up from out of sight
    const rest = TRAF.cars.filter(c => !c.ch && c.halt <= 0); if (!rest.length) return false;
    const lo = first ? CG.lo : 45, near1 = (a, b) => far(a) - far(b), one = pool => pool[Math.floor(rnd() * Math.min(3, pool.length))];
    let pool = rest.filter(c => far(c) > lo && (c.cop || TRAF.unseen(c))).sort(near1), c = pool.length ? one(pool) : TRAF.cars.length < TRAF.busy().keep + 6 ? TRAF.addUnseen(8) : null;
    if (!c) { pool = rest.filter(q => far(q) > lo).sort(near1); c = pool.length ? one(pool) : rest.sort((a, b) => far(b) - far(a))[0]; }
    TRAF.pursue(c); return true;
  }
  // ---- miles: what the odometer has run up since the game began, and the totals kept with the records
  let od0 = 0, odEnd = -1, banked = true;
  const milesNow = () => ((odEnd >= 0 ? odEnd : P.odo) - od0) / 1609.344, miText = m => (m < 1 ? m.toFixed(2) : m < 10 ? m.toFixed(1) : Math.round(m).toString()), mileWord = m => miText(m) + (miText(m) === '1.0' ? ' mile' : ' miles');   // (hundredths under a mile, so the count is seen to move)
  function bank() { if (banked) return 0; banked = true; odEnd = P.odo; const m = milesNow(), s = STORE.d.chase; s.miles += m; if (m > s.far) s.far = m; STORE.save(); return m; }   // the miles of this game go into the totals, once
  function odoStart() { od0 = P.odo; odEnd = -1; banked = false; }
  let brakeT = 0;
  function start() {
    if (MODE !== 'drive' || WARP.busy()) return; if (HUNT.on()) HUNT.quit(); if (MISSION.on()) MISSION.quit(); PATROL = false;
    if (state !== 'off') quit(true); else todBefore = todName;         // a second run straight after the first still remembers what time of day it was before
    if (todName !== 'night') setTOD('night'); labels(); NAV.hush(true);   // always at night; the time of day comes back afterwards
    document.body.classList.add('chase'); document.body.classList.remove('chased'); el.end.classList.remove('show'); el.btn.firstChild.textContent = 'End pursuit'; keys.hand = false; TRAF.ground.make();
    state = 'ready'; t = STORE.d.chase.runs ? 3.5 : 8;   /* the count-in spells out the rules: long enough to read them the first time */ clock = 0; gap = FIRST; joinT = 0; most = 0; trips = 0; near = 1e9; pend = []; plan = came = 0; allSaid = false; say('Pursuit', 1.5); hud();
  }
  function quit(again) {          // out of the game: the cars go back to minding their own business, and the time of day to what it was
    if (state === 'off') return; bank(); TRAF.calm(); state = 'off'; if (!again) PATROL = true; pend = []; SIREN.set(0);
    document.body.classList.remove('chase', 'chased'); el.end.classList.remove('show'); el.msg.classList.remove('show'); el.btn.firstChild.textContent = 'Pursuit'; if (MODE === 'drive') keys.hand = false; heatK = -1; el.heat.style.opacity = 0;
    if (again) return; NAV.hush(false); if (todBefore && todName !== todBefore) setTOD(todBefore); todBefore = null; labels();
  }
  function over() {               // one of them has touched you
    const s = STORE.d.chase, secs = Math.floor(clock), n = TRAF.chase.n, best = secs > s.best; state = 'lost'; TRAF.chase.hold = true; SIREN.set(0); brakeT = 0.6; for (const k of ['up', 'down', 'left', 'right']) keys[k] = false; P.bump = 1; thump(16);   // (the car is not stopped dead: the crash that ended it is left to play out for a moment, then the handbrake goes on)
    const mi = bank(), farthest = mi >= s.far && s.runs > 0 && mi >= 0.1; s.runs++; if (best) s.best = secs; if (most > s.most) s.most = most; STORE.save();
    el.endT.textContent = 'Busted';
    el.endS.textContent = 'You lasted ' + clockText(clock) + (allSaid ? ', and by the end every car in town was after you' : ', with ' + count(n).toLowerCase() + ' after you') + (trips ? ' and ' + (trips === 1 ? 'one trip' : trips + ' trips') + ' through the gate' : '') + '.' + (best && s.runs > 1 ? ' Your longest run yet.' : s.best > secs ? ' Your longest is ' + clockText(s.best) + '.' : '') + ' You drove ' + mileWord(mi) + (farthest ? ', the farthest yet' : '') + ', and ' + mileWord(s.miles) + ' running from the police in all.';
    el.end.classList.add('show'); document.body.classList.add('chased'); chime([330, 262, 196]); hud(); el.again.focus({ preventScroll: true });
  }
  const strike0 = onStrike;       // driving into one of them counts as being caught, just like one of them driving into you
  onStrike = (speed, car, blow) => { if (state === 'run') { if (car.ch && !TEST.chGod) over(); } else if (state === 'off' && strike0) strike0(speed, car, blow); };
  const rammed0 = onRammed;       // (and so does one of them driving into you, at any speed: 70_traffic.js, ram)
  onRammed = car => { if (state === 'run') { if (car.ch && !TEST.chGod) over(); } else if (state === 'off' && rammed0) rammed0(car); };
  TOWN_HOOKS.push((town, was) => {   // through the gate. The nearest of them come too: they leave the streets of the town behind and drive out of the far gate one at a time, the nearer they were the sooner
    if (state === 'lost') { quit(); return; } if (state !== 'off') TRAF.ground.make();   // (the map of open ground in the new town is drawn up now, while the screen is white)
    if (state !== 'run') return;
    const left = pend.map(q => ({ ti: q.ti, pi: q.pi, lag: 4 + Math.max(0, q.lag) }));     // any that had not yet come out of the last gate turn round and come back
    pend = was.x.TRAF.follow(CARRY).map(q => ({ ti: q.ti, pi: q.pi, lag: 1.7 + q.lag / 15 })).concat(left).sort((a, b) => a.lag - b.lag).slice(0, CARRY);
    for (let i = 1; i < pend.length; i++) pend[i].lag = Math.max(pend[i].lag, pend[i - 1].lag + 0.9);
    trips++; plan = pend.length; came = 0; allSaid = false; near = 1e9; joinT = Math.max(joinT, 5);
  });
  function update(dt) {
    if (state === 'off') return; if (msgT > 0) { msgT -= dt; if (msgT <= 0) el.msg.classList.remove('show'); }
    if (state === 'lost') { if (brakeT > 0 && (brakeT -= dt) <= 0) keys.hand = true; return; }
    if (state === 'ready') { t -= dt; if (t <= 0) { state = 'run'; odoStart(); for (let k = 0; k < CG.start; k++) join(true); joinT = gap;   /* two from the off */ chime([196, 233]); say('Run', 1.2, true); } hud(); return; }
    const TR = TRAF, C = TR.chase; clock += dt; C.heat = 1.08 + 0.1 * Math.min(1, clock / 240);   // they drive a little harder the longer it goes on
    if (pend.length) {              // the next one out of the gate
      for (const q of pend) q.lag -= dt;
      if (pend[0].lag <= 0) { if (TR.come(pend[0], WARP.inGate())) { pend.shift(); if (!came++) { say(plan === 1 ? 'It came through after you' : plan + ' came through after you', 1.8, true); chime([330, 247]); } } else if ((pend[0].tries = (pend[0].tries || 0) + 1) > 40) pend.shift(); else pend[0].lag = 0.35; }   // the gateway is blocked: try again shortly (and give up on that one after a quarter of a minute)
    }
    joinT -= dt;
    if (joinT <= 0) {               // one more joins in
      if (join(false)) { gap = Math.max(LEAST, gap * EACH); const k = C.n; if (k > 1 && (k <= 5 || k % 5 === 0)) say(count(k) + ' after you', 1.2, true); chime([415, 330]); }
      joinT = gap;
    }
    if (!allSaid && C.n > 1 && !pend.length && !TR.cars.some(c => !c.ch)) { allSaid = true; say('Every car in town is after you', 2.4, true); chime([392, 330, 262, 196]); }
    if (C.n > most) most = C.n;
    if (!TEST.chGod && (!WARP.busy() || WARP.state().phase === 3)) {   // caught? (not while the car is on its way into the gate)
      const w = hero.hb.w, l = hero.hb.l, sn = Math.sin(P.h), cs = Math.cos(P.h);
      for (const o of DYN) { if (!o.car || !o.car.ch) continue; const t = clamp((o.x - P.x) * sn + (o.z - P.z) * cs, -0.62 * l, 0.62 * l); if (Math.hypot(o.x - P.x - sn * t, o.z - P.z - cs * t) < o.r + w + 0.12) { over(); return; } }   // (the car as a rod with a skin: carBlocked, 60_car.js)
    }
    near = 1e9; for (const c of TR.cars) if (c.ch) { const d = far(c); if (d < near) near = d; }
    SIREN.set(near < 300 ? Math.round((0.016 + 0.1 * Math.pow(1 - near / 300, 2)) * 200) / 200 : 0, near < 38);   // the siren of the nearest: louder as it closes, and yelping once it is right behind
    const hk = Math.round(clamp(1 - (near - 6) / 30, 0, 1) * 20) / 20; if (hk !== heatK) { heatK = hk; el.heat.style.opacity = hk; }   // the edge of the screen reddens as one closes in
    hud();
  }
  function hud() {
    const run = state === 'run', n = TRAF.chase.n, ts = run || state === 'lost' ? clockText(clock) : state === 'ready' ? String(Math.max(1, Math.ceil(t))) : '–';
    const ls = state === 'ready' ? RULES_TEXT : !n ? (pend.length ? 'They are coming through the gate' : 'Here it comes') : (allSaid ? 'Every car in town' : count(n)) + ' after you' + (near < 400 ? ' · nearest ' + Math.round(near * 3.281 / 10) * 10 + ' ft' : '');
    const w = run ? (allSaid ? 100 : Math.round(clamp(1 - joinT / gap, 0, 1) * 100)) : 0, warn = run && near < 22, rules = state === 'ready';
    const ns = run || state === 'lost' ? 'Pursuit \u00b7 ' + miText(milesNow()) + ' mi' : 'Pursuit'; if (ns !== shown.n) { el.n.textContent = ns; shown.n = ns; }
    if (ts !== shown.t) { el.t.textContent = ts; shown.t = ts; } if (ls !== shown.l) { el.l.textContent = ls; shown.l = ls; }
    if (w !== shown.w) { el.bar.style.width = w + '%'; shown.w = w; } if (warn !== shown.warn) { el.tm.classList.toggle('warn', warn); shown.warn = warn; } if (rules !== shown.rules) { el.tm.classList.toggle('rules', rules); shown.rules = rules; }
  }
  function mini(g, W, cy, k) {    // the cars that are after you on the little map, in red; those off it are held at the rim, so it shows where they are coming from
    if (state !== 'run' && state !== 'lost') return; const c = Math.cos(P.h), s = Math.sin(P.h), lim = W / 2 - 12;
    for (const q of TRAF.cars) {
      if (!q.ch) continue; const dx = (MAPIMG.X(q.x) - MAPIMG.X(P.x)) * k, dy = (MAPIMG.Y(q.z) - MAPIMG.Y(P.z)) * k; let x = W / 2 + dx * c + dy * s, y = cy - dx * s + dy * c;
      const ox = x - W / 2, oy = y - W / 2, r = Math.hypot(ox, oy), out = r > lim; if (out) { x = W / 2 + ox / r * lim; y = W / 2 + oy / r * lim; }
      g.fillStyle = '#ff3b2f'; g.strokeStyle = '#fff'; g.lineWidth = out ? 1.6 : 2.6; g.beginPath(); g.arc(x, y, out ? 5 : 7.5, 0, 6.283); g.fill(); g.stroke();
    }
  }
  function again() { FX.fade(() => { if (MODE !== 'drive') return; TRAF.reseed(P.x, P.z); start(); }); }   // a fresh start: the streets are emptied and filled again behind a dip to black
  function key(e) {               // with the result on screen: Enter runs again, Esc goes home
    if (e.repeat) return; const enter = e.code === 'Enter' || e.code === 'NumpadEnter';
    if (e.code === 'Escape') HOME.set('home'); else if (enter) { if (e.target && e.target.tagName === 'BUTTON') return; again(); } else if (e.code === 'KeyP') again(); else return; e.preventDefault();
  }
  el.again.addEventListener('click', () => { audioKick(); again(); }); el.home.addEventListener('click', () => HOME.set('home')); el.btn.addEventListener('click', () => { if (state === 'off') start(); else quit(); });
  return { start, quit, update, mini, key, on: () => state !== 'off', running: () => state === 'run', done: () => state === 'lost', clockText,
    state: () => ({ state, t: +t.toFixed(2), clock: +clock.toFixed(1), n: TRAF.chase.n, cars: TRAF.cars.length, free: TRAF.cars.filter(c => c.free).length, gap: +gap.toFixed(1), most, trips, pend: pend.length, near: Math.round(near), all: allSaid, town: TOWN.id, tod: todName }) };
})();
