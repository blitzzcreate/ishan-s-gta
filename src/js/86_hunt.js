// =====================================================================================
// Manhunt: a game for the town, played at night. One car in the traffic starts flashing
// its lights; drive into it before its time is up and the next car starts to flash, a
// little harder to find than the last. Catch all eight and the hunt is won. Drive into
// any other moving car and it is lost. Running out of time on any car loses the hunt too.
// The count-in before the first car says so on screen.
// =====================================================================================
const HUNT = (() => {
  // The ladder, easy to hard. For each car: seconds to catch it; how near and how far away it may be when picked (m, as the crow flies); what the little map
  // gives away ('on' all the time, 'blink' only while its lights are lit, 'ping' for a moment every so many seconds, 'once' at the start, 'off' never); whether the
  // distance is shown; seconds between its bursts of flashes; how big the glare of its lights is; and what the player is told (where: with the compass direction it was in when it started to flash).
  const LEVELS = [
    { secs: 45, near: 40, far: 120, map: 'on', feet: true, per: 0.9, glare: 1, tip: 'Ram the flashing car' },
    { secs: 40, near: 60, far: 150, map: 'on', feet: true, per: 0.9, glare: 1, tip: 'A little farther away' },
    { secs: 36, near: 75, far: 180, map: 'on', feet: false, per: 1.0, glare: 0.95, tip: 'No distance this time' },
    { secs: 33, near: 90, far: 210, map: 'blink', feet: false, per: 1.1, glare: 0.9, tip: 'The map only blinks now' },
    { secs: 30, near: 100, far: 235, map: 'ping', ping: 3, feet: false, per: 1.3, glare: 0.85, tip: 'The map pings every 3 seconds' },
    { secs: 28, near: 110, far: 255, map: 'ping', ping: 5, feet: false, per: 1.6, glare: 0.8, tip: 'Fewer pings, slower flashes' },
    { secs: 26, near: 120, far: 275, map: 'once', feet: false, per: 2.0, glare: 0.75, tip: 'One ping, then you are on your own' },
    { secs: 25, near: 130, far: 300, map: 'off', feet: false, per: 2.4, glare: 0.7, where: true, tip: 'No map. Head ' }   // with nothing at all to go on the last car was a matter of luck: it says which way to set off, once
  ], CARS_IN = LEVELS.length, RULES_TEXT = 'You are the police. Ram the car that flashes its lights. Hit any other moving car, or run out of time, and the hunt is over.';
  const el = { t: $('mhT'), l: $('mhL'), bar: $('mhBar'), n: $('mhN'), tm: $('mhTm'), msg: $('mhMsg'), end: $('mhEnd'), endT: $('mhEndT'), endS: $('mhEndS'), again: $('mhAgain'), home: $('mhHome'), btn: $('bHunt') };
  const rnd = window.TEST ? mulberry(TEST.huntseed || 77) : Math.random, shown = {};
  const COMPASS = ['north', 'north-east', 'east', 'south-east', 'south', 'south-west', 'west', 'north-west'];
  let state = 'off', t = 0, round = 0, level = 0, clock = 0, grace = 0, way = '', LV = LEVELS[0], target = null, last = null, spared = null, todBefore = null, msgT = 0, pulse = 0, beep = 0;   // level: cars caught so far in this hunt; round: cars that have flashed
  let copT = 0;                   // the clock the player's light bar flashes by
  const far = c => Math.hypot(c.x - P.x, c.z - P.z), labels = () => { $('bTod').firstChild.textContent = $('hTime').textContent = 'Time: ' + todName; };
  function say(text, secs, warn) { el.msg.textContent = text; el.msg.classList.toggle('warn', !!warn); el.msg.classList.add('show'); msgT = secs; }
  function pick() {               // one of the cars out there: not the last one, not right on top of you, and near enough to reach in time if you hurry
    const stays = TRAF.keeps;     // not on its last stretch of road before the edge of the map: from then on it is steered to stay in town
    const all = TRAF.cars.filter(c => c !== last && c.halt <= 0 && !c.cop && !c.kn && !c.free && stays(c)),   /* (not a police car left over from a Pursuit, nor a car that is getting over a crash) */ mid = (LV.near + LV.far) / 2; let pool = all.filter(c => far(c) > LV.near && far(c) < LV.far);
    if (!pool.length) pool = all.sort((a, b) => Math.abs(far(a) - mid) - Math.abs(far(b) - mid)).slice(0, 3);
    return pool.length ? pool[Math.floor(rnd() * pool.length)] : null;
  }
  function next() {               // another car starts to flash
    LV = LEVELS[Math.min(level, CARS_IN - 1)]; target = pick(); if (!target) { state = 'gap'; t = 1; return; }      // nobody about: look again in a second
    round++; last = target; TRAF.flash(target); state = 'hunt'; t = LV.secs; beep = 0; way = LV.where ? COMPASS[Math.round(Math.atan2(target.x - P.x, target.z - P.z) / (Math.PI / 4) + 8) % 8] : '';   /* east is +x and north is +z */ chime([988, 1319]); say('Car ' + (level + 1), 1.4);
  }
  function start() {
    if (MODE !== 'drive' || LRT.on()) return; FOOT.end(); if (WAYS.astray()) { FX.fade(() => { if (MODE === 'drive') { WAYS.toTown(); start(); } }); return; }      // (out on the road to the next town: it begins where the streets do)
    if (CHASE.on()) CHASE.quit(); if (MISSION.on()) MISSION.quit(); PATROL = false;   /* one game at a time */ if (state !== 'off') quit(true); else todBefore = todName;   // a second hunt straight after the first still remembers what time of day it was before
    if (todName !== 'night') setTOD('night'); labels(); NAV.hush(true); TRAF.hooks.gone = gone;                        // the hunt is always at night; the time of day comes back afterwards
    document.body.classList.add('hunt'); document.body.classList.remove('hunted'); el.end.classList.remove('show'); el.btn.firstChild.textContent = 'End hunt'; keys.hand = false;
    if (!hero.cop) heroDress(copRide());   // for the length of the hunt the player's car is a police car: the same car in black and white, with a light bar and a siren
    state = 'ready'; odoStart(); t = STORE.d.hunt.most ? 3.5 : 6; round = 0;   /* the count-in spells out the rules: long enough to read them the first time, shorter once a car has been caught */ level = window.TEST && TEST.huntlevel || 0; clock = 0; grace = 0; LV = LEVELS[0]; target = null; last = null; spared = null; pulse = 0; say('Manhunt', 1.5); hud();
  }
  function quit(again) {          // out of the game: the lights and the time of day go back to how they were
    if (state === 'off') return; bank(); TRAF.flash(null); state = 'off'; if (!again) PATROL = true; target = null; pulse = 0; SIREN.set(0);
    document.body.classList.remove('hunt', 'hunted'); el.end.classList.remove('show'); el.msg.classList.remove('show'); el.btn.firstChild.textContent = 'Manhunt'; if (MODE === 'drive') keys.hand = false;
    if (again) return; heroDress(null); NAV.hush(false); if (todBefore && todName !== todBefore) setTOD(todBefore); todBefore = null; labels();   // (the player's car is its own again)
  }
  // ---- miles: what the odometer has run up since the game began, and the totals kept with the records
  let od0 = 0, odEnd = -1, banked = true;
  const milesNow = () => ((odEnd >= 0 ? odEnd : P.odo) - od0) / 1609.344, miText = m => (m < 1 ? m.toFixed(2) : m < 10 ? m.toFixed(1) : Math.round(m).toString()), mileWord = m => miText(m) + (miText(m) === '1.0' ? ' mile' : ' miles');   // (hundredths under a mile, so the count is seen to move)
  function bank() { if (banked) return 0; banked = true; odEnd = P.odo; const m = milesNow(), s = STORE.d.hunt; s.miles += m; if (m > s.far) s.far = m; STORE.save(); return m; }   // the miles of this game go into the totals, once
  function odoStart() { od0 = P.odo; odEnd = -1; banked = false; }
  const clockText = v => Math.floor(v / 60) + ':' + String(Math.floor(v % 60)).padStart(2, '0');
  function over(won, why) {       // the hunt is decided: every car caught, the wrong car hit, or the time ran out (why = 'time')
    const s = STORE.d.hunt, quick = won && (!s.time || Math.floor(clock) < s.time), more = level > s.most; TRAF.flash(null); state = won ? 'won' : 'lost'; target = null; pulse = 0; SIREN.set(0); keys.hand = true; for (const k of ['up', 'down', 'left', 'right']) keys[k] = false;
    const had = s.far, mi = bank(), farthest = had > 0 && mi > had && mi >= 0.1; if (more) s.most = level; if (won) { s.runs++; if (quick) s.time = Math.floor(clock); } STORE.save();
    el.endT.textContent = won ? 'Manhunt won' : why === 'time' ? 'Out of time' : why === 'left' ? 'You left town' : 'Wrong car';
    el.endS.textContent = won ? 'All ' + CARS_IN + ' cars caught in ' + clockText(clock) + (quick && s.runs > 1 ? ', your quickest hunt yet.' : '.')
      : (why === 'time' ? 'The flashing car got away, so the hunt is over.' : why === 'left' ? 'The flashing cars are all back in ' + townName() + ', so the hunt is over.' : 'That one was not flashing, so the hunt is over.') + ' You caught ' + level + ' of ' + CARS_IN + (more && level ? ', your best yet.' : s.most > level ? '. Your best is ' + s.most + '.' : '.')
    el.endS.textContent += ' You drove ' + mileWord(mi) + (farthest ? ', the farthest yet' : '') + ', and ' + mileWord(s.miles) + ' on Manhunts in all.';
    el.end.classList.add('show'); document.body.classList.add('hunted'); chime(won ? [784, 988, 1175, 1568] : [330, 262, 196]); hud();
    el.again.focus({ preventScroll: true });
  }
  function caught(car) {          // the flashing car has been run into: on to the next one, which is harder to find
    level++; car.halt = 5; spared = car; TRAF.flash(null); target = null; pulse = 0; if (level >= CARS_IN) { over(true); return; }
    state = 'gap'; t = 2.6; grace = 3; chime([784, 988, 1319]); say('Got it', 1.5);
  }
  onStrike = (speed, car, blow) => {   // the car ran into one of the cars in the traffic: was it the right one? (blow: it was a real blow. The flashing car is caught by any touch at speed; another car has to have been hit, not brushed against or pulled away from, for the hunt to be lost)
    if (state !== 'hunt' && state !== 'gap') return; if (state === 'hunt' && car === target) { caught(car); return; }
    if (!blow || car === spared || car.halt > 0 || grace > 0) return; car.halt = 5; over(false);     // the car just caught is out of the game: bumping it again on the way past does not count
  };
  onRammed = car => { if (state === 'hunt' && car === target) caught(car); };   // the flashing car drove into the player's car: that stops it just as well. (Any other car that does is that car's own doing)
  TOWN_HOOKS.push((town, was, over) => { if (!over || (state !== 'won' && state !== 'lost')) quit(); });   // a hunt does not follow the car to another town (over: one that is decided keeps its card up, if the car is still sliding along the road to the next town)
  const gone = c => { if (state === 'hunt' && c === target) { target = null; state = 'gap'; t = 0.8; say('It left town', 1.2, true); } };   // told by the traffic of the town the hunt is in (start)
  function update(dt) {
    if (state === 'off') return; if (msgT > 0) { msgT -= dt; if (msgT <= 0) el.msg.classList.remove('show'); }
    copT += dt; if (hero.cop) copStrobe(hero.cop, copState(copT, 0), true, copWash(copT, 0), 0.6 * Math.hypot(P.x + camera.position.x, P.z - camera.position.z));   // the player's light bar flashes for as long as the hunt is on, the result included
    if (state === 'won' || state === 'lost') return; t -= dt; if (state !== 'ready') clock += dt; if (grace > 0) grace -= dt;
    SIREN.set(state === 'hunt' ? 0.05 : state === 'gap' ? 0.03 : 0, state === 'hunt' && !!target && far(target) < 28);   // and its siren sounds while a car is being hunted: a wail, and a yelp once it is close behind it
    if (state === 'ready' || state === 'gap') { if (t <= 0) next(); }
    else if (t <= 0) { over(false, 'time'); return; }   // time is up: the hunt is lost
    else {
      const late = t < 4, per = late ? Math.min(0.4, LV.per) : LV.per, at = (LV.secs - t) % per; pulse = late ? (at < per / 2 ? 1 : 0) : (at < 0.13 || (at > 0.26 && at < 0.39) ? 1 : 0); if (TEST.huntpulse) pulse = 1; TRAF.blink(pulse, LV.glare);   // two quick flashes and a pause, the pause longer on the harder cars; faster as time runs out
      const sec = Math.ceil(t); if (sec <= 5 && sec !== beep) { beep = sec; chime([sec <= 2 ? 880 : 660]); }
    }
    hud();
  }
  function hud() {
    const hunting = state === 'hunt' && target, ts = hunting ? Math.max(0, t).toFixed(1) : state === 'ready' ? String(Math.max(1, Math.ceil(t))) : '–';
    const ls = hunting ? LV.tip + way + (LV.feet ? ' \u00b7 ' + Math.round(far(target) * 3.281 / 10) * 10 + ' ft' : '') : state === 'ready' ? RULES_TEXT : level && grace > 0 ? 'Got it. The next one is harder to find' : 'Waiting for the next car', ns = state === 'ready' ? 'Manhunt' : 'Car ' + Math.min(CARS_IN, level + 1) + ' of ' + CARS_IN + ' \u00b7 ' + miText(milesNow()) + ' mi', w = hunting ? Math.round(clamp(t / LV.secs, 0, 1) * 100) : 0, warn = hunting && t < 4;
    if (ts !== shown.t) { el.t.textContent = ts; shown.t = ts; } if (ls !== shown.l) { el.l.textContent = ls; shown.l = ls; } if (ns !== shown.n) { el.n.textContent = ns; shown.n = ns; }
    if (w !== shown.w) { el.bar.style.width = w + '%'; shown.w = w; } if (warn !== shown.warn) { el.tm.classList.toggle('warn', warn); shown.warn = warn; } const rules = state === 'ready'; if (rules !== shown.rules) { el.tm.classList.toggle('rules', rules); shown.rules = rules; }
  }
  const onMap = () => { const since = LV.secs - t, m = LV.map; return !(m === 'off' || (m === 'blink' && !pulse) || (m === 'ping' && since % LV.ping > 0.7) || (m === 'once' && since > 2.5)); };   // the harder the car, the less the little map gives away
  function mini(g, W, cy, k) {    // the flashing car on the little map, held at the rim when it is off it
    if (state !== 'hunt' || !target || !onMap()) return; const m = LV.map;
    const dx = (MAPIMG.X(target.x) - MAPIMG.X(P.x)) * k, dy = (MAPIMG.Y(target.z) - MAPIMG.Y(P.z)) * k, c = Math.cos(P.h), s = Math.sin(P.h);
    let x = W / 2 + dx * c + dy * s, y = cy - dx * s + dy * c; const ox = x - W / 2, oy = y - W / 2, r = Math.hypot(ox, oy), lim = W / 2 - 24; if (r > lim) { x = W / 2 + ox / r * lim; y = W / 2 + oy / r * lim; }
    const lit = pulse || m === 'ping' || m === 'once', rad = lit ? 15 : 11; if (lit) { g.fillStyle = 'rgba(255,214,61,.35)'; g.beginPath(); g.arc(x, y, rad + 11, 0, 6.283); g.fill(); }
    g.fillStyle = lit ? '#fff6c2' : '#ffd23d'; g.strokeStyle = '#15181d'; g.lineWidth = 3.5; g.beginPath(); g.arc(x, y, rad, 0, 6.283); g.fill(); g.stroke();
  }
  function key(e) {               // with the result on screen: Enter hunts again, Esc goes home
    if (e.repeat) return; const enter = e.code === 'Enter' || e.code === 'NumpadEnter';
    if (e.code === 'Escape') HOME.set('home'); else if (enter) { if (e.target && e.target.tagName === 'BUTTON') return; start(); } else if (e.code === 'KeyN') start(); else return; e.preventDefault();
  }
  el.again.addEventListener('click', () => { audioKick(); start(); }); el.home.addEventListener('click', () => HOME.set('home')); el.btn.addEventListener('click', () => { if (state === 'off') start(); else quit(); });
  return { start, quit, update, mini, key, strayed: () => { if (state !== 'off' && state !== 'won' && state !== 'lost') over(false, 'left'); }, on: () => state !== 'off', done: () => state === 'won' || state === 'lost', LEVELS,
    state: () => ({ state, t: +t.toFixed(2), round, level, clock: +clock.toFixed(1), map: LV.map, spared: spared ? spared.id : 0, onMap: state === 'hunt' && !!target && onMap(), secs: LV.secs, pulse, target: target ? { id: target.id, x: +target.x.toFixed(1), z: +target.z.toFixed(1), h: +target.h.toFixed(2), v: +target.v.toFixed(1), d: Math.round(far(target)) } : null, tod: todName }), peek: () => target };
})();
