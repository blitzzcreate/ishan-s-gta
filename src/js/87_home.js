// =====================================================================================
// Home screen and saved choices. The street keeps running behind the menu while a slow
// camera circles the car.
// =====================================================================================
const STORE = (() => {          // kept in this browser only; everything still works if storage is unavailable
  const KEY = 'kirkland-drive-1', d = { pick: 'market', car: 'sedan', color: 0xff5fa8, finish: 'gloss', plate: 'KRK 2026', name: '', kit: null, accent: 0xf3f3ee, me: null, looks: [null, null, null, null, null, null], wares: [], foot: 0, inside: 0, traffic: 'medium', ate: {}, hunt: { most: 0, runs: 0, time: 0, miles: 0, far: 0 }, chase: { best: 0, most: 0, runs: 0, miles: 0, far: 0 }, missions: {}, city: { cash: 0, earned: 0, town: 'kirkland', pos: null, own: { home_kirkland: 1, c_hatch: 1, e_v4: 1 }, car: { body: 'hatch', eng: 'v4', color: 0xaeb4ba, finish: 'gloss' }, shop: -1, flags: {}, lien: 0, folk: 0, told: 0, sv: 0, tr: {}, ph: {}, side: {}, biz: {}, shut: {}, cars: [], room: 2, due: {}, packs: {}, tasks: {}, task: null, rep: 0, played: 0, seen: 0, st: { busted: 0, evaded: 0, cars: 0, sold: 0, atms: 0, pockets: 0, vans: 0, jobs: 0, top: 0 } }, race: { best: 0, n: 0, v: RACE.VERSION, laps: 3, lvl: 1, solo: false, ghosts: [], fin: {} } };   // fin: best finish at each level; solo: racing yourself; ghost: your best lap on tape
  const miles = (j, o) => { for (const k of ['miles', 'far']) if (typeof j[k] === 'number' && j[k] >= 0 && j[k] < 1e6) o[k] = j[k]; };   // miles driven in all the games of a kind, and the most in one
  function load() {
    try {
      const j = JSON.parse(localStorage.getItem(KEY) || 'null'); if (!j || typeof j !== 'object') return;
      if (CARS[j.car]) d.car = j.car; if (Number.isInteger(j.color) && j.color >= 0 && j.color <= 0xffffff) d.color = j.color; if (FINISHES[j.finish]) d.finish = j.finish; if (typeof j.plate === 'string') d.plate = plateText(j.plate) || d.plate; if (typeof j.name === 'string') d.name = carName(j.name);
      if (j.kit && typeof j.kit === 'object' && !Array.isArray(j.kit)) d.kit = j.kit; if (Number.isInteger(j.accent) && j.accent >= 0 && j.accent <= 0xffffff) d.accent = j.accent;   // the extras on the car built here and their second color; the garage keeps only the choices it knows
      // pick: the car from the lineup that is in use, or 'own' for the one built here (car, color, finish and plate above). A car built before there was a lineup is kept as that one.
      if (j.pick === 'own' || ROSTER.some(r => r.id === j.pick)) d.pick = j.pick; else if (d.car !== 'sedan' || d.color !== 0xff5fa8 || d.finish !== 'gloss' || d.plate !== 'KRK 2026' || d.name || d.kit) d.pick = 'own';
      if (typeof j.traffic === 'string' && Object.prototype.hasOwnProperty.call(TRAFFIC, j.traffic)) d.traffic = j.traffic;   // how busy the streets are: light, medium or rush
      if (j.me && typeof j.me === 'object' && !Array.isArray(j.me)) { AVATAR.wear(j.me); d.me = AVATAR.me; }      // the player's character (49_avatar.js): only what is known there is kept
      if (Array.isArray(j.looks)) d.looks = d.looks.map((_, i) => { const o = j.looks[i]; return o && typeof o === 'object' && !Array.isArray(o) ? AVATAR.clean(o) : null; });      // and the looks kept in the garage (86_closet.js)
      d.wares = WARES.clean(j.wares);      // the clothes bought in the stores: [[which, in which of its colors], ...] (87_wares.js)
      if (Number.isInteger(j.foot) && j.foot >= 0 && j.foot < 100) d.foot = j.foot;      // how often the keys for walking have been shown (86_foot.js)
      if (Number.isInteger(j.inside) && j.inside >= 0 && j.inside < 100) d.inside = j.inside;      // and how often the player has been told of the view for rooms (87_inside.js)
      if (j.ate && typeof j.ate === 'object' && !Array.isArray(j.ate)) for (const k of Object.keys(j.ate).slice(0, 400)) if (/^(kirkland|redmond|bellevue)\/.{1,80}$/.test(k) && Number.isInteger(j.ate[k]) && j.ate[k] > 0 && j.ate[k] < 1e5) d.ate[k] = j.ate[k];      // where the player has eaten, and how often (87_dine.js)
      const hu = j.hunt; if (hu && typeof hu === 'object') { if (Number.isInteger(hu.most) && hu.most >= 0 && hu.most <= HUNT.LEVELS.length) d.hunt.most = hu.most; if (Number.isInteger(hu.runs) && hu.runs >= 0 && hu.runs < 1e6) d.hunt.runs = hu.runs; if (Number.isInteger(hu.time) && hu.time > 0 && hu.time < 36000) d.hunt.time = hu.time; miles(hu, d.hunt); }   // Manhunt: the most cars caught in one hunt, hunts won outright, and the quickest of those in seconds
      const cs = j.chase; if (cs && typeof cs === 'object') { if (Number.isInteger(cs.best) && cs.best >= 0 && cs.best < 36000) d.chase.best = cs.best; if (Number.isInteger(cs.most) && cs.most >= 0 && cs.most < 1000) d.chase.most = cs.most; if (Number.isInteger(cs.runs) && cs.runs >= 0 && cs.runs < 1e6) d.chase.runs = cs.runs; miles(cs, d.chase); }   // Pursuit: the longest run in seconds, the most cars after you at once, and how many runs
      const ms = j.missions; if (ms && typeof ms === 'object') for (const m of MISSION.LIST) { const o = ms[m.id]; if (o && typeof o === 'object' && Number.isInteger(o.s) && o.s >= 1 && o.s <= 3 && typeof o.v === 'number' && o.v >= 0 && o.v < 36000) d.missions[m.id] = { s: o.s, v: o.v }; }   // missions: for each one finished, its stars and its best result
      const cy = j.city; if (cy && typeof cy === 'object') {   // the Eastside: money, what has been bought and found, and where the player left off
        const c = d.city, num = (v, hi) => typeof v === 'number' && isFinite(v) && v >= 0 && v <= hi; if (num(cy.cash, 1e9)) c.cash = Math.round(cy.cash); if (num(cy.earned, 1e9)) c.earned = Math.round(cy.earned); if (num(cy.played, 1e8)) c.played = cy.played; c.seen = cy.seen ? 1 : 0;
        if (typeof cy.town === 'string' && Object.prototype.hasOwnProperty.call(TOWN_INFO, cy.town)) c.town = cy.town; if (Array.isArray(cy.pos) && cy.pos.length === 3 && cy.pos.every(v => typeof v === 'number' && isFinite(v) && Math.abs(v) < 5000)) c.pos = cy.pos.slice();
        if (cy.own && typeof cy.own === 'object') for (const k of Object.keys(cy.own).slice(0, 80)) if (/^(home|f\d)_[a-z]+$|^top$|^[cep]_[a-z0-9]{2,8}$|^u_[a-z]{3,8}[12]$/.test(k) && cy.own[k]) c.own[k] = 1; c.own.home_kirkland = c.own.c_hatch = c.own.e_v4 = 1;
        // the player's own car in this game: the body and the engine in use (each one of those owned), its paint, and the chapter Leo's garage was last looked round in.
        // A game saved before the car had to be earned gets the engine its story has since come to need (86_mission.js, need), so that nobody is sent back for it
        const k = cy.car; if (k && typeof k === 'object') { if (CARS[k.body] && c.own['c_' + k.body]) c.car.body = k.body; if (ENGINES[k.eng] && c.own['e_' + k.eng]) c.car.eng = k.eng; if (Number.isInteger(k.color) && k.color >= 0 && k.color <= 0xffffff) c.car.color = k.color; if (FINISHES[k.finish]) c.car.finish = k.finish; }
        else { if (d.missions.showoff) { c.own.e_v6 = 1; c.car.eng = 'v6'; } if (d.missions.crosstown) { c.own.e_v8 = 1; c.car.eng = 'v8'; } }
        if (c.car.eng === 'v10' && !V10_BODY[c.car.body]) c.car.eng = ['v8', 'v6', 'v4'].find(e => c.own['e_' + e]);   // (the V10 goes into two bodies only)
        if (Number.isInteger(cy.shop) && cy.shop >= -1 && cy.shop <= 9) c.shop = cy.shop;
        // the story: what was chosen in its talks (by the name of the step), what is still owed for the road to Redmond, how much of the People page has been read, and whether the game was saved since the story grew (sv; 86_city.js, carry)
        if (cy.flags && typeof cy.flags === 'object') for (const k of Object.keys(cy.flags).slice(0, 40)) if (/^[a-z_]{2,16}$/.test(k) && (cy.flags[k] === 1 || (typeof cy.flags[k] === 'string' && /^[a-z]{1,8}$/.test(cy.flags[k])))) c.flags[k] = cy.flags[k];
        if (num(cy.lien, 1e6)) c.lien = Math.round(cy.lien); if (Number.isInteger(cy.folk) && cy.folk >= 0 && cy.folk < 1000) c.folk = cy.folk; if (Number.isInteger(cy.told) && cy.told >= 0 && cy.told <= 12) c.told = cy.told; if (cy.sv === 2) c.sv = 2;
        // trust: the little that is kept of it, for how the player carries on in the streets (the rest is worked out); the phone: what has been asked for, and when each favor can be asked again
        if (cy.tr && typeof cy.tr === 'object') for (const k of Object.keys(cy.tr).slice(0, 12)) if (Object.prototype.hasOwnProperty.call(SAGA.TRUST, k) && Number.isInteger(cy.tr[k]) && cy.tr[k] && Math.abs(cy.tr[k]) <= 20) c.tr[k] = cy.tr[k];
        if (cy.ph && typeof cy.ph === 'object') for (const k of Object.keys(cy.ph).slice(0, 24)) if (/^[a-z_]{2,12}$/.test(k) && num(cy.ph[k], 1e8)) c.ph[k] = Math.round(cy.ph[k]);
        if (cy.side && typeof cy.side === 'object') for (const k of Object.keys(cy.side).slice(0, 40)) if (/^[a-z]_[a-z]{2,8}$/.test(k) && Number.isInteger(cy.side[k]) && cy.side[k] >= 0 && cy.side[k] < 1e6) c.side[k] = cy.side[k];   // work on the side (86_side.js): the rivals' runs beaten (r_ and a name), the best run of each gig (b_)
        // the businesses: what has been done to each (staff, a safe: two steps each; a man on the door: one), and the one that is shut, with when (in time played) it was shut
        if (cy.biz && typeof cy.biz === 'object') for (const k of Object.keys(cy.biz).slice(0, 12)) { const q = cy.biz[k]; if (/^f\d_[a-z]+$/.test(k) && c.own[k] && q && typeof q === 'object') { const o = {}; for (const u of ['st', 'sf', 'dr']) if (Number.isInteger(q[u]) && q[u] >= 1 && q[u] <= (u === 'dr' ? 1 : 2)) o[u] = q[u]; c.biz[k] = o; } }
        if (cy.shut && typeof cy.shut === 'object') for (const k of Object.keys(cy.shut).slice(0, 2)) if (/^f\d_[a-z]+$/.test(k) && c.own[k] && num(cy.shut[k], 1e8) && cy.shut[k] > 0) c.shut[k] = cy.shut[k];
        // the garage: how many cars there is room for, and those that stand in it (each a body and an engine that are owned, and that go together)
        if (Number.isInteger(cy.room) && cy.room >= 2 && cy.room <= 5) c.room = cy.room;
        if (Array.isArray(cy.cars)) for (const q of cy.cars.slice(0, c.room - 1)) if (q && typeof q === 'object' && CARS[q.body] && c.own['c_' + q.body] && ENGINES[q.eng] && c.own['e_' + q.eng] && (q.eng !== 'v10' || V10_BODY[q.body]) && Number.isInteger(q.color) && q.color >= 0 && q.color <= 0xffffff && FINISHES[q.finish]) c.cars.push({ body: q.body, eng: q.eng, color: q.color, finish: q.finish });
        if (cy.due && typeof cy.due === 'object') for (const k of Object.keys(cy.due).slice(0, 40)) if (/^f\d_[a-z]+$/.test(k) && num(cy.due[k], 1e8)) c.due[k] = cy.due[k];
        if (cy.tasks && typeof cy.tasks === 'object') for (const k of Object.keys(cy.tasks).slice(0, 40)) if (/^[a-z]{2,12}$/.test(k) && cy.tasks[k]) c.tasks[k] = 1;   // the story: what has been done on the streets for it, the one that is being done (and how far along it is), and whose turn it is among the jobs that can be done again
        if (cy.task && typeof cy.task === 'object' && typeof cy.task.id === 'string' && /^[a-z]{2,12}$/.test(cy.task.id) && Number.isInteger(cy.task.n) && cy.task.n >= 0 && cy.task.n < 1000) c.task = { id: cy.task.id, n: cy.task.n }; if (Number.isInteger(cy.rep) && cy.rep >= 0 && cy.rep < 1e6) c.rep = cy.rep;
        if (cy.packs && typeof cy.packs === 'object') for (const k of Object.keys(cy.packs)) if (Object.prototype.hasOwnProperty.call(TOWN_INFO, k) && Number.isInteger(cy.packs[k]) && cy.packs[k] >= 0 && cy.packs[k] < 4096) c.packs[k] = cy.packs[k];
        if (cy.st && typeof cy.st === 'object') for (const k of Object.keys(c.st)) if (Number.isInteger(cy.st[k]) && cy.st[k] >= 0 && cy.st[k] < 1e7) c.st[k] = cy.st[k];
      }
      const q = j.race; if (q && typeof q === 'object' && q.v === RACE.VERSION) { /* records from an earlier layout of the track don't carry over */ if (typeof q.best === 'number' && q.best > 20 && q.best < 3600) d.race.best = q.best; if (Number.isInteger(q.n) && q.n >= 0) d.race.n = q.n; if (Number.isInteger(q.laps) && q.laps >= 1 && q.laps <= 3) d.race.laps = q.laps; if (Number.isInteger(q.lvl) && q.lvl >= 0 && q.lvl <= 2) d.race.lvl = q.lvl; if (typeof q.solo === 'boolean') d.race.solo = q.solo;
        const tape = gh => gh && typeof gh === 'object' && typeof gh.t === 'number' && gh.t > 20 && gh.t < 300 && CARS[gh.car] && Number.isInteger(gh.c) && gh.c >= 0 && gh.c <= 0xffffff && Array.isArray(gh.p) && gh.p.length >= 60 && gh.p.length <= 9100 && gh.p.length % 3 === 0 && gh.p.every(Number.isFinite);
        d.race.ghosts = (Array.isArray(q.ghosts) ? q.ghosts : q.ghost ? [q.ghost] : []).filter(tape).map(gh => ({ t: gh.t, car: gh.car, c: gh.c, p: gh.p.map(Math.round) })).sort((a, b) => a.t - b.t).slice(0, 3);   // the three best laps on tape, quickest first (a save from when only one was kept has it as q.ghost)
        const ok = v => Number.isInteger(v) && v >= 1 && v <= 6; if (q.fin && typeof q.fin === 'object') { for (const k of [0, 1, 2]) if (ok(q.fin[k])) d.race.fin[k] = q.fin[k]; } else if (ok(q.pos)) d.race.fin[1] = q.pos; }   // a finish saved before there were levels was at today's Medium
    } catch (e) { }
  }
  let wiped = false;
  function save() { if (wiped) return; try { localStorage.setItem(KEY, JSON.stringify(d)); } catch (e) { } }
  function wipe() { wiped = true; try { localStorage.removeItem(KEY); indexedDB.deleteDatabase('kirkland-drive-pictures'); } catch (e) { } location.reload(); }   // the whole game back to the very beginning: nothing kept, and the page starts over
  return { d, load, save, wipe };
})();

const HOME = (() => {
  const el = { drive: $('hDrive'), race: $('hRaceD'), hunt: $('hHuntD'), chase: $('hChaseD'), ride: $('hRide'), time: $('hTime'), snd: $('hSound') }, driveD = el.drive.querySelector('.d');
  let ang = 0.75;
  function labels() {           // the chips here and the buttons in the driving view always say the same thing
    const t = 'Time: ' + todName, s = 'Sound: ' + (AUD.want ? 'on' : 'off'); el.time.textContent = t; $('bTod').firstChild.textContent = t; el.snd.textContent = s; $('bSnd').firstChild.textContent = s;
  }
  function refresh() {
    const d = NAV.dest(), going = d && !NAV.arrived();
    el.drive.querySelector('.t').textContent = AFOOT ? 'Walk on' : 'Drive'; driveD.textContent = going ? 'Carry on to ' + d.name : AFOOT ? 'On foot. F at your car gets you back into it' : 'Explore the town, by car or on foot. Press E to find a restaurant';
    el.ride.textContent = GARAGE.rideText() + '. Change your car or your character'; const rec = STORE.d.race;
    const top = [2, 1, 0].find(k => rec.fin[k]);     // the hardest level with a finish to its name
    el.race.textContent = rec.best ? 'Best lap ' + RACE.fmt(rec.best) + (top !== undefined ? '. ' + RACE.ORD(rec.fin[top]) + ' on ' + RACE.LEVELS[top].name : '') : RACE.NAME + ', against five rivals or your own ghosts';
    const hu = STORE.d.hunt, all = HUNT.LEVELS.length; el.hunt.textContent = 'Manhunt: ' + (hu.runs ? 'All ' + all + ' caught' + (hu.runs > 1 ? ' ' + hu.runs + ' times' : '') + (hu.time ? '. Quickest hunt ' + Math.floor(hu.time / 60) + ':' + String(hu.time % 60).padStart(2, '0') : '') : hu.most ? 'Your best: ' + hu.most + ' of ' + all + ' cars caught' : 'ram the car that flashes its lights');
    const cs = STORE.d.chase; el.chase.textContent = cs.best ? 'Pursuit: longest run ' + CHASE.clockText(cs.best) + (cs.most > 1 ? ', ' + cs.most + ' police cars' : '') : 'Pursuit: the police come after you';
    CITY.homeText(); labels(); townText();
  }
  function apply(m) {
    if (m !== 'home') FX.settle(); if (m !== 'drive') BIGMAP.half(false);
    if (m !== 'home') sides(false); if (m !== 'drive') { HUNT.quit(); CHASE.quit(); MISSION.quit(); CITY.leave(); } menuShut();   // a hunt or a pursuit does not outlive the drive it was started in
    if (MODE === 'race' && m !== 'race') RACE.exit();
    if (MODE === 'garage' && m !== 'garage') { GARAGE.exit(); renderer.toneMappingExposure = TOD.exposure; }
    if (NAV.isOpen()) NAV.close(); if (BIGMAP.isOpen()) BIGMAP.close();
    vr = 0; MODE = m; document.body.dataset.mode = m; for (const k in keys) keys[k] = false; keys.hand = m !== 'drive' && m !== 'race';
    const a = document.activeElement; if (a && a.blur) a.blur();
    if (m === 'garage') { GARAGE.enter(); renderer.toneMappingExposure = 0.86; FX.garageIn(); }
    if (m === 'home') { refresh(); el.drive.focus({ preventScroll: true }); }
    if (m === 'drive') camInit = false;
    if (m === 'race') RACE.enter();
  }
  function set(m, then) {       // switch between the home screen, the garage and driving: a fade for the garage, a short flight otherwise
    if (m === MODE && document.body.dataset.mode === m) { if (then) then(); return; }
    const go = () => { apply(m); if (then) then(); if (m === 'garage') POST.ahead(GARAGE.scene, GARAGE.camera); else if (m === 'race') POST.ahead(scene, camera); };      // (what has not been drawn before: its shaders are asked for all at once, 12_render.js)
    if (m === 'garage' || MODE === 'garage' || m === 'race' || MODE === 'race') FX.fade(go); else { FX.glide(); go(); }
  }
  function focus() { if (MODE === 'home') el.drive.focus({ preventScroll: true }); }
  function drive() { audioKick(); if (MODE === 'garage') FOOT.end(); set('drive'); }   // straight onto the streets: the restaurant search is there on E when it is wanted
  function garage() { audioKick(); set('garage'); }
  function race() { audioKick(); RACE.ask(() => set('race')); }   // laps and level first, then the track
  const cvr = $('hCvR'), sideEl = $('hSide');
  function sides(open) {        // Cops vs Robbers asks which side you are on: the cop plays Manhunt, the robber Pursuit
    sideEl.classList.toggle('open', open); $('hCvRD').textContent = open ? 'Which side are you on?' : 'After dark. Play as the cop or the robber'; cvr.setAttribute('aria-expanded', open ? 'true' : 'false'); if (open) $('hHunt').focus({ preventScroll: true });
  }
  function hunt() { sides(false); audioKick(); set('drive', () => HUNT.start()); }
  function chase() { sides(false); audioKick(); set('drive', () => CHASE.start()); }
  function map() { audioKick(); BIGMAP.open(); }
  const cpos = new THREE.Vector3(), ctgt = new THREE.Vector3(), up = new THREE.Vector3(0, 1, 0), side = new THREE.Vector3();
  // where the camera would do best: how far out it can stand on this side of the car (inside of a post, a tree or a wall that is in its way), and how high (over cars that stand or drive there)
  function room(R0) {
    let r = R0, y = 1.32 + 0.30 * Math.sin(ang * 0.7); if (!world.visible) return [r, y]; if (AFOOT && FOOT.room) { let q = 0.7; while (q < R0 && FOOT.room.passes(P.x - Math.sin(ang) * (q + 0.3), FOOT.feet + 1.4, P.z + Math.cos(ang) * (q + 0.3))) q += 0.1; return [q, 1.4]; }      // (in a room: as far off as its walls let it)
    const gx = Math.floor(P.x / 6), gz = Math.floor(P.z / 6), at = q => [P.x - Math.sin(ang) * q, P.z + Math.cos(ang) * q];
    for (let i = gx - 2; i <= gx + 2; i++) for (let k = gz - 2; k <= gz + 2; k++) { const l = OGRID.get(i + ',' + k); if (l) for (const o of l) {
      const dx = P.x - o.x, dz = o.z - P.z, d = Math.hypot(dx, dz); if (o.pk) { const [x, z] = at(r); y = Math.max(y, lerp(2.3, 1.0, clamp((Math.hypot(o.x - x, o.z - z) - 1.6) / 2.2, 0, 1))); continue; }
      const c = d - Math.min(o.r, 0.5) - (AFOOT ? 0.4 : 1.0); if (c < (AFOOT ? 1.5 : 3.8) || c > R0) continue; let a = Math.atan2(dx, dz) - ang; a -= Math.round(a / 6.2831853) * 6.2831853; r = Math.min(r, lerp(c, R0, smooth01(0.16, 0.55, Math.abs(a)))); } }
    while (r > (AFOOT ? 1.8 : 4.2) && buildingAt(...at(r + 0.7))) r -= 0.4; const [x, z] = at(r); for (const c of TRAF.cars) y = Math.max(y, lerp(2.3, 1.0, clamp((Math.hypot(c.x - x, c.z - z) - 2.6) / 3, 0, 1))); return [r, y];
  }
  let vr = 0, vy = 0, sway = 0;      // (vr 0: go there at once)
  function view(dt) {           // a slow circle round the car, low and close, which is kept clear of the menu
    if (!vr && !AFOOT && DRIVER.from() !== null) ang = DRIVER.from();      // (it begins where the player is seen best, who stands by the car: 61_driver.js)
    GU.uSee.value.w = 0; const m = LINKS.me, tall = innerWidth <= 680 || innerWidth / innerHeight < 0.9, cx = -P.x, cz = P.z, R0 = AFOOT ? 3.7 : hero.chase.d, [r, y] = room(R0 + (tall ? 2.6 : 0)), fresh = !vr; if (vr) { const k = Math.min(1, dt * 1.6); vr += (r - vr) * k; vy += (y - vy) * k; } else { vr = r; vy = y; }
    if (m && LINKS.out(m.q, m.s) > 6) {      // left on a road out of town there is no room to go right round it: the camera stays on the open side, over the other lanes, and swings to and fro
      const h = m.q.L.h(m.s), side = m.d > 0 ? -1 : 1; if (fresh) sway = 0.6; sway += dt * 0.11; const to = Math.atan2(-side * Math.cos(h), -side * Math.sin(h)) + 1.15 * Math.sin(sway); let a = to - ang; a -= Math.round(a / 6.2831853) * 6.2831853; ang += fresh ? a : a * Math.min(1, dt * 1.6);
    } else ang += dt * 0.11;
    const x = cx + Math.sin(ang) * vr, z = cz + Math.cos(ang) * vr, g = AFOOT ? FOOT.feet : LINKS.ride(P.x, P.z); cpos.set(x, Math.max(g + vy + (tall ? 0.6 : 0), LINKS.ride(-x, z) + 0.8), z); ctgt.set(cx, g + (AFOOT ? 0.98 : 0.80), cz);
    side.subVectors(ctgt, cpos).cross(up).normalize(); if (tall) ctgt.y -= 1.55; else ctgt.addScaledVector(side, (AFOOT ? -1.05 : -2.05) * vr / R0 * Math.min(1, innerWidth / innerHeight / 1.6));
    camera.up.set(0, 1, 0); camera.position.copy(cpos); camera.lookAt(ctgt); camera.near = 0.2; camera.fov = tall ? 46 : 40; camera.updateProjectionMatrix();
  }
  function key(e) {             // keys on the home screen and in the garage
    const t = e.target, field = t && t.tagName === 'INPUT', onBtn = t && t.tagName === 'BUTTON', enter = e.code === 'Enter' || e.code === 'NumpadEnter'; let used = true;
    audioKick();
    if (MODE === 'home') {
      if (e.code === 'Escape' && sideEl.classList.contains('open')) { sides(false); cvr.focus({ preventScroll: true }); }
      else if (enter || e.code === 'Space') { if (onBtn) return; drive(); }
      else if (e.code === 'ArrowDown' || e.code === 'ArrowUp') { const B = [...document.querySelectorAll('#home .menu button, #home .chips button')].filter(b => b.offsetParent), i = B.indexOf(document.activeElement); B[clamp(i + (e.code === 'ArrowDown' ? 1 : -1), 0, B.length - 1)].focus(); }
      else if (e.code === 'KeyG') garage(); else if (e.code === 'KeyR') race(); else if (e.code === 'KeyN') hunt(); else if (e.code === 'KeyP') chase(); else if (e.code === 'KeyF') map();
      else if (e.code === 'KeyT') { nextTod(); labels(); } else if (e.code === 'KeyB') nextTraffic(); else if (e.code === 'KeyZ') { toggleSound(); labels(); } else used = false;
    } else if (CLOSET.on()) used = CLOSET.key(e);      // (the character's side of the garage)
    else {
      const card = onBtn && t.closest('#gRoster') ? t.dataset.id : '';                    // a car in the lineup has the focus
      if (e.code === 'Escape') { if (field) t.blur(); else if (!GARAGE.back()) set('home'); }
      else if (field) { if (enter) t.blur(); else used = false; }
      else if (enter) { if (card && card !== 'own') { GARAGE.pickId(card); drive(); } else if (onBtn) return; else drive(); }   // Enter on a car takes it out; on anything else it presses that
      else if (e.code === 'ArrowRight' || e.code === 'ArrowLeft') GARAGE.step(e.code === 'ArrowRight' ? 1 : -1);
      else if ((e.code === 'ArrowDown' || e.code === 'ArrowUp') && GARAGE.view() === 'lineup') { const k = GARAGE.sel() + (e.code === 'ArrowDown' ? 3 : -3); if (k >= 0 && k < GARAGE.slots.length) GARAGE.step(k - GARAGE.sel()); }   // the cards are three to a row
      else used = false;
    }
    if (used) e.preventDefault();
  }
  el.drive.addEventListener('click', drive); $('hRace').addEventListener('click', race); cvr.addEventListener('click', () => { audioKick(); sides(!sideEl.classList.contains('open')); }); $('hHunt').addEventListener('click', hunt); $('hChase').addEventListener('click', chase); $('hGarage').addEventListener('click', garage); $('hMap').addEventListener('click', map);
  el.time.addEventListener('click', () => { audioKick(); nextTod(); labels(); }); el.snd.addEventListener('click', () => { toggleSound(); labels(); }); $('hTraf').addEventListener('click', () => { audioKick(); nextTraffic(); }); $('hCredits').addEventListener('click', () => $('credits').showModal()); $('credits').addEventListener('keydown', e => e.stopPropagation());      // (its keys are its own: Enter would start the game)
 
  $('gBack').addEventListener('click', () => { if (!GARAGE.back()) set('home'); }); $('gDrive').addEventListener('click', drive); $('bHome').addEventListener('click', () => { if (MISSION.on()) MISSION.out(); else set('home'); });   // (on a job the button says Streets, and goes back to them)
  let saveT = 0; const saveSoon = () => { if (window.TEST) { STORE.save(); return; } clearTimeout(saveT); saveT = setTimeout(() => { saveT = 0; STORE.save(); }, 300); };   // a color scale being dragged changes the car every frame; writing it down can wait until the hand stops
  GARAGE.onChange = () => { Object.assign(STORE.d, GARAGE.state()); saveSoon(); }; AVATAR.hooks.push(c => { STORE.d.me = c; saveSoon(); });
  { const b = $('hReset'); let armT = 0;   // reset: a first click asks, a second within four seconds does it
    b.addEventListener('click', () => { if (armT) { clearTimeout(armT); STORE.wipe(); return; } b.classList.add('arm'); b.textContent = 'Erase everything? Click again'; armT = setTimeout(() => { armT = 0; b.classList.remove('arm'); b.textContent = 'Reset game'; }, 4000); }); }
  addEventListener('pagehide', () => { if (saveT) { clearTimeout(saveT); saveT = 0; STORE.save(); } });
  function townText() {         // the sign post, the title and the words about the other towns belong to the town on show, or to the road the car was left on
    const I = TOWN_INFO[TOWN.id], m = LINKS.me && LINKS.out(LINKS.me.q, LINKS.me.s) > 30 ? LINKS.me : null, name = m ? m.q.L.nameAt(m.s) : '', cut = /\d$/.test(name) ? name.length : name.lastIndexOf(' '), signs = m ? [[name.slice(0, cut), name.slice(cut + 1).toUpperCase()], ['To ' + TOWN_INFO[m.q.to].name, '']] : I.signs;
    $('homeT').textContent = m ? 'On ' + name : 'Downtown ' + I.name; $('homeG').textContent = I.away; $('helpG').textContent = I.ways;
    document.querySelectorAll('#home .signs .blade').forEach((b, i) => { const s = signs[i]; if (!s) return; b.textContent = s[0] + ' '; const sm = document.createElement('small'); sm.textContent = s[1]; b.appendChild(sm); });
  }
  townText(); TOWN_HOOKS.push(townText);
  if (window.TEST && TEST.seed) { try { localStorage.setItem('kirkland-drive-1', JSON.stringify(TEST.seed)); } catch (e) { } }
  if (!window.TEST || TEST.store) { STORE.load(); GARAGE.restore(STORE.d); }
  setTraffic(TEST.traffic || STORE.d.traffic, true);   // the streets are as busy as they were left last time
  if (TEST.ride) setRide(TEST.ride);
  GARAGE.refresh(); refresh();
  set(window.TEST ? (TEST.home ? 'home' : TEST.garage ? 'garage' : TEST.race ? 'race' : 'drive') : 'home');
  return { set, view, key, refresh, labels, drive, garage, race, focus, toDrive: () => apply('drive'), cam: { pos: cpos, tgt: ctgt, fov: () => camera.fov } };
})();
