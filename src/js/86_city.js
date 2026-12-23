// =====================================================================================
// The Eastside: the three towns as one open city to make a name in. It is the free drive with the rules taken off: the player can get out of
// the car (F) and walk, and get into any other car, parked or stopped in the traffic. There is money in it: wallets, cash machines, cars sold to
// a chop shop, packages left lying about, an armored car, and the story's jobs, which are handed out on the street (86_mission.js). Whatever is
// seen brings the police, one to five stars' worth: more cars for every star, and officers on foot when the player is. Out of their sight for long
// enough and they give up; caught, and it costs bail and the car. The game starts in a plain four-cylinder hatchback, and money is what moves the
// player up from it: Leo's garage sells engines, other cars and parts, more of them with each chapter, and the jobs are driven in the player's own car.
// Money also buys a place to stay in each town and businesses that pay while the game is played. The roads to Redmond and to Bellevue open as the
// story gets there.
//
// Out of the car, P (60_car.js) is where the player stands: the traffic, the police, the maps and the camera all go by P, and so they all follow
// the player on foot without knowing the difference. The car is left where it stood, with something solid in its place; the figure that walks is
// one of the people a game can put on the street (PEDS.cast, 70_traffic.js), moved from here.
// =====================================================================================
const CITY = (() => {
  const el = { tm: $('cyTm'), k: $('cyK'), cash: $('cyCash'), stars: $('cyStars'), line: $('cyLine'), bar: $('cyBar'), msg: $('cyMsg'), pops: $('cyPops'), ask: $('cyAsk'), heat: $('cyHeat'),
    card: $('cyCard'), cK: $('cyCK'), cT: $('cyCT'), cQ: $('cyCQ'), cL: $('cyCL'), cGo: $('cyCGo'), cGoT: $('cyCGoT'), btn: $('hEast'), btnK: $('hEastK'), btnD: $('hEastD') };
  const rnd = window.TEST ? mulberry(77) : Math.random, S = () => STORE.d.city, money = n => (n < 0 ? '-$' : '$') + Math.abs(Math.round(n)).toLocaleString('en-US');
  const wrap = a => { while (a > Math.PI) a -= 2 * Math.PI; while (a < -Math.PI) a += 2 * Math.PI; return a; }, dist = (x0, z0, x1, z1) => Math.hypot(x1 - x0, z1 - z0);

  // ---- what there is, and what it costs. (The businesses are made up; none of them is a real one.)
  const RANKS = [[0, 'Nobody'], [1000, 'Hustler'], [5000, 'Wheelman'], [15000, 'Player'], [40000, 'Shot caller'], [100000, 'Boss'], [250000, 'Kingpin']];
  const HOMES = { kirkland: { at: [-62, 24], name: 'Room on Lake Ave W', cost: 0 }, redmond: { at: [422, 122], name: 'Redmond loft', cost: 6000 }, bellevue: { at: [-360, -508], name: 'Old Main walk-up', cost: 20000 } };
  const FRONTS = { kirkland: [['Coin Laundry', 1500, 60], ['Boat Rental', 4000, 160]], redmond: [['Storage Units', 8000, 320], ['Arcade', 14000, 560]], bellevue: [['Car Wash', 25000, 1000], ['Night Club', 40000, 1600]] };   // name, price, what it pays a minute
  const TOP = { town: 'bellevue', name: 'The Penthouse', cost: 75000 }, N_ATM = { kirkland: 6, redmond: 8, bellevue: 10 }, N_PACK = 10, PACK_PAY = 500, CAP_MIN = 10;   // (a business holds at most ten minutes' takings)
  const CAR_PRICE = [520, 900, 420, 760];                                  // what the chop shop pays for each body in the traffic, in good order: sedan, SUV, hatchback, pickup
  const NEED = [0, 1, 2, 3, 4, 6], HEAT = [1, 0.78, 0.84, 0.9, 0.96, 1.02], PIN_S = [0, 4, 3.5, 3, 2.5, 2], JOB_PAY = i => 1000 + 550 * i, STAR_PAY = [0, 0.6, 0.8, 1];
  // The police drive as hard as the car they are after is driven (70_traffic.js), but only up to what their own cars can do, and that goes by the stars: this many
  // m/s (45, 56, 72, 92 and 116 mph). The four-cylinder the game starts with cannot outrun any of them on speed alone; each engine above it leaves one more star behind.
  const COP_TOP = [0, 20, 25, 32, 41, 52];
  // ---- the player's own car, and what Leo's garage (P on the map) sells for it. The game starts with a hatchback with the four in it. Everything else is bought, and
  // comes on sale chapter by chapter: [price, the chapter (counted from 0) it is first for sale in]. What has been bought is kept in own: e_ an engine, c_ a car
  // (its body), u_ a part and its step. Engines and bodies can be swapped between the ones owned for nothing; parts stay on whatever is driven.
  // A part: [name, price, chapter, what it does (60_car.js, PART_K), what Leo has to say about it]. One thing does not go with everything: the V10 fits the coupe
  // and the sports car only (60_car.js, V10_BODY), which is what those two cost their money for, besides holding the road better than the rest.
  const SHOP_ENG = { v4: [0, 0], v6: [2500, 0], v8: [12000, 2], v10: [38000, 6] };
  const SHOP_BODY = { hatch: [0, 0], mini: [1200, 0], sedan: [2500, 1], wagon: [3000, 1], van: [4000, 2], suv: [5500, 2], pickup: [6500, 2], offroad: [7500, 3], coupe: [12000, 4], wedge: [28000, 6] };
  const SHOP_PART = { tires: [['Sport tires', 900, 0, 'More grip in every corner.', 'Rubber that holds on. You’ll feel it in the first corner.'], ['Track tires', 4500, 4, 'All the grip a street will give.', 'Barely legal, and worth it in every corner you take.']],
    brakes: [['Sport brakes', 1200, 1, 'Stops in a sixth less road.', 'Going fast is the engine. Getting there is the brakes.'], ['Race brakes', 5000, 5, 'Stops in a quarter less road.', 'These stop the car before you’ve finished deciding to.']],
    frame: [['Braced frame', 2000, 1, 'A crash takes a quarter less off the car.', 'Steel where it counts. The car forgives you more.'], ['Roll cage', 7500, 6, 'A crash takes half as much off the car.', 'A cage. The way you drive, I wouldn’t call it an extra.']] };
  const RESPRAY = 250;
  const LOOK_ME = [0xff5fa8, 0x23262b, 0xd9a47e, 0x2e2018, 0xe8e6e0, 1], LOOK_COP = [0x1b2740, 0x141a28, 0xd9a47e, 0x1b1512, 0x101114, 1];   // a pink hoodie for the player; dark blue for an officer
  const FACES = {}; for (const k in SAGA.CAST) FACES[k] = SAGA.CAST[k].look;   // whoever has a job, or something to say, stands on the street with it (86_story.js: the cast)
  { // what else they wear (49_people.js). f: a woman; up: 0 a T-shirt, 1 long sleeves, 2 a hoodie, 3 a jacket, 4 a coat, 6 a work vest; carry: 3 an officer's belt; face: 1 headphones, 2 dark glasses, 4 a beard; trim: a cap, or the shirt under a jacket
    const all = { low: 0, car: 0, face: 0, hand: 0, f: 0, build: 1 }, on = (look, o) => MAN.know(look, Object.assign({}, all, o)), A = { You: { up: 2 }, Teo: { up: 2 }, Leo: { up: 1, trim: 0x2f4a6b, face: 4, build: 1.06 }, Maya: { f: 1, up: 0, face: 1 }, Vince: { up: 3, trim: 0x17171a, build: 1.08 }, Diaz: { f: 1, up: 1, car: 3 }, Nora: { f: 1, up: 6, trim: 0xf4f4ee }, Dana: { f: 1, up: 3, trim: 0xe6e2d8 }, Marco: { up: 1, build: 0.97 }, Ines: { f: 1, up: 3, trim: 0xf2f2f0 }, Voss: { up: 4, trim: 0xf2f2f0 } };
    for (const k in SAGA.CAST) on(SAGA.CAST[k].look, Object.assign({ hair: SAGA.CAST[k].hair }, A[k])); on(LOOK_COP, { hair: 'short', up: 1, car: 3, face: 2, build: 1.05 });
  }
  const LOOKS = [[0x2a4b7c, 0x23262b, 0xf0c9a8, 0x4a3323, 0x1a1a1c, 1], [0xc9a227, 0x4a4038, 0x8d5a3b, 0x1b1512, 0xe8e6e0, 0], [0x2f4a3a, 0x6b6f76, 0xd9a47e, 0x8b8b88, 0x3a2a20, 1], [0x9c1f24, 0x1c1c1e, 0xb97f57, 0x2e2018, 0x1a1a1c, 0]];   // drivers who are put out of their cars

  // ---- the story: one path through the three towns (86_story.js has it, with everything that is said). Its steps are jobs (j: one of 86_mission.js, driven, taken
  // from whoever stands on the street with it), talks (kind 'talk': somebody to go and see, or a call; some end in a choice, and some choices cost money) and
  // things to do on the streets themselves (t, with a kind that says what is counted: pockets: wallets lifted; atms: cash machines opened; sold: cars sold to a
  // chop shop; vans: couriers opened; lose: the police lost with min stars or more; packs: hidden packages found;
  // fronts: businesses owned; towns: towns with a business owned in them; home: the home in town bought; top: the Penthouse; and after the ending, from
  // 86_side.js, getaways: getaway cars stopped; turf: crews of Voss's run off; heists: jobs of the player's own done; managers: businesses with a manager).
  // One at a time, in this order. The story is ten chapters until the ledger has gone to somebody; from then on there is an eleventh, which SAGA.tail puts
  // on the end of it.
  const STORY = SAGA.STORY;
  const JOBI = {}; MISSION.LIST.forEach((m, i) => { JOBI[m.id] = i; });

  // ---- state
  let on = false, sub = 'off', clock = 0, stars = 0, lostT = 0, chaseT = 0, joinT = 0, pin = 0, near = 1e9, ramN = 0, msgT = 0, saveT = 0, heatK = -1, gps = -1, lookT = 0, cut = null, pend = [], came = 0, todo = null, seenT = 0, sightT = 0, inSight = false, ground = false, met = false, beatI = -2, callT = 0, roadT = 0, told = false, roadsOpen = null, jobAgain = false, wrapT = 0;   // inSight: one of them can see the player now; met: one has, since the stars came; seenT: for how long in all
  const ME = { p: null, v: 0, hero: null, hb: null, tune: null, act: null, down: false, hold: 0 }, N = { car: null, act: null, hint: '' }, COPS = [], LATER = [], LAY = {}, GRP = {}, shown = {};
  let CAR = null, SPARE = null, CUR = { own: true, ride: null, cond: 1, hot: 0, cop: false, ti: 0 }, nocar = false, VAN = null;
  // CAR: where the car in use stands while the player is out of it; SPARE: the car before that, still standing where it was left; nocar: there is none (it has been sold)

  const rank = () => { let r = RANKS[0]; for (const q of RANKS) if (S().earned >= q[0]) r = q; return r; };
  const partLvl = k => S().own['u_' + k + '2'] ? 2 : S().own['u_' + k + '1'] ? 1 : 0;
  const myRide = () => { const c = S().car; return { id: 'story', car: c.body, engine: c.eng, color: c.color, finish: c.finish, plate: STORE.d.plate, kit: {}, ups: { tires: partLvl('tires'), brakes: partLvl('brakes'), frame: partLvl('frame') } }; };   // the car as it is now: what 60_car.js builds and tunes
  const carText = () => CARS[S().car.body].name + ', ' + ENGINES[S().car.eng].name, engOK = need => !need || ENGINES[S().car.eng].top >= ENGINES[need].top;
  const fits = (b, e) => e !== 'v10' || !!V10_BODY[b], bestEng = b => Object.keys(SHOP_ENG).filter(e => owned('e_' + e) && fits(b, e)).pop();   // does this engine go into this body (the V10 into two of them only), and the biggest engine owned that does
  let GAR = null;                  // the car the garage had picked (the other games' car), kept while this game has the player in its own
  const owned = id => !!S().own[id], open = town => town === 'kirkland' || STORY.some(b => b.opens === town && beatDone(b)) || !!S().flags['gate_' + town] || owned('home_' + town) || !!(window.TEST && TEST.cityOpen);   // the road to a town is open once the step of the story that opens it is done (or it was open in a game saved before there was such a step)
  const opensAt = town => { const b = STORY.find(q => q.opens === town); return b ? chOf(b) : 0; };   // the chapter (counted from 0) the story opens it in
  const opensIn = town => { const c = opensAt(town); return chapterNow() >= c ? 'later in this chapter' : 'in chapter ' + (c + 1) + ', ' + MISSION.CHAPTERS[c]; };   // ... as said to the player
  // where the story stands: the step that is up (the first one not done), and its chapter
  const jobOf = b => MISSION.LIST[JOBI[b.j]], beatDone = b => b.j ? MISSION.stars(b.j) > 0 : !!S().tasks[b.t], chOf = b => b.j ? jobOf(b).ch : b.ch;
  const beatAt = () => { SAGA.tail(S().flags.offers); for (let i = 0; i < STORY.length; i++) if (!beatDone(STORY[i])) return i; return -1; }, beat = () => STORY[beatAt()] || null, chapterNow = () => { const b = beat(); return b ? chOf(b) : MISSION.CHAPTERS.length; };
  const reach = () => { let c = chapterNow(); for (const b of STORY) if (beatDone(b)) c = Math.max(c, chOf(b)); return c; };   // the furthest chapter this game has been in, for what is on sale: a game saved before the story grew has gone back to the first step it has not done, and keeps the shelves it had
  const roam = () => on && sub === 'roam';
  // what has been chosen along the way (kept by the name of the step it was chosen at), what has been bought from the people of the story (People, on the story map), and what those do
  const F = () => S().flags, did = id => { const b = STORY.find(q => (q.j || q.t) === id); return !!b && beatDone(b); }, perk = id => owned('p_' + id);
  const fenceK = () => perk('fence') ? 1.3 : 1, topCost = () => F().offers === 'diaz' ? 40000 : TOP.cost, cleared = () => perk('lawyer') || F().offers === 'diaz';   // cleared: being caught costs nothing
  const STAKE = { a: 1000, b: 5000, c: 10000 }, CREW = { dana: { fewer: 1, slow: 8 }, nora: { shut: 1 }, both: { fewer: 1, slow: 8, shut: 1 } };   // what can be put on the hood against Marco; what hired help does to the police in a getaway (86_mission.js, eased)
  const crew = id => !on ? null : id === 'bigone' ? CREW[F().crewone] || null : id === 'lastjob' ? CREW[F().crewtwo] || null : null;
  // ---- trust (86_story.js has the table): what each of the people of the story thinks of the player, from 0 to 100, in levels of twenty. It is worked out from
  // what has been done: their jobs and how well each was driven, the steps had with them, what was chosen, what was bought of them. tr is the little that is
  // kept on top of that, either way, for how the player carries on in the streets (20 at the most). over: how many levels above the nth
  const trustOf = who => {
    const T = SAGA.TRUST[who], s = S(), f = s.flags, p = SAGA.CAST[who].perk; let n = T.base + (s.tr[who] || 0) + (p && perk(p.id) ? 6 : 0);
    for (const b of STORY) { if (!beatDone(b)) continue; if (b.j) { if (jobOf(b).boss === who) n += T.job[0] + T.job[1] * MISSION.stars(b.j); } else { if (b.boss === who) n += T.step; const w = SAGA.SWAY[b.t]; if (w && w[f[b.t]]) n += w[f[b.t]][who] || 0; } }
    return clamp(Math.round(n), 0, 100);
  };
  const lvl = who => Math.floor(trustOf(who) / 20), over = (who, n = 2) => Math.max(0, lvl(who) - n);
  const leo = p => Math.round(p * (1 - 0.05 * over('Leo')) / 10) * 10;   // a price at Leo's garage, as they are for this player
  const bailOf = cash => Math.round(Math.min(2500, cash * 0.12) * (1 - 0.2 * over('Diaz')) / 10) * 10, capMin = () => (perk('books') ? 15 : CAP_MIN) + over('Maya');   // what being caught costs; how many minutes of takings a business holds
  const jobNote = m => {            // a line more on a job's card, for what was arranged beforehand
    if (!on || MISSION.stars(m.id)) return ''; const k = crew(m.id), f = F(), owed = m.id === 'sweep' && f.bail === 'favor', out = [];
    if (owed) out.push('This is the night’s work you owe the sergeant. It pays nothing.'); if (m.id === 'slip' && STAKE[f.marco]) out.push('There is ' + money(STAKE[f.marco]) + ' of yours on the hood. Beat the clock and twice that comes back. Miss it, and it is Marco’s.');
    if (k && k.fewer) out.push('Dana is out there in a car like yours, drawing them off.'); if (k && k.shut) out.push('Nora’s crews close the road behind you each time you leave a town.'); if (S().lien > 0 && !owed) out.push('Half of what it pays goes to Nora, until the road is paid for.');
    return out.join(' ');
  };
  let fading = false; const fadeTo = f => { if (fading) return; fading = true; FX.fade(() => { fading = false; f(); }); };   // through black. (While the screen is on its way there nothing else is begun: a second press of E would pay twice)

  // =====================================================================================
  // Where things are in each town. Nothing of this is in the map data: the places are chosen from the streets and sidewalks the town has, the same
  // every time, and spread out so that no two of them are next door to each other.
  // =====================================================================================
  const RING4 = [[0.6, 0], [-0.6, 0], [0, 0.6], [0, -0.6]];
  function standable(x, z) {       // room for a person, or for something that stands on the sidewalk
    if (!onGroundS(x, z) || buildingAt(x, z)) return false; for (const q of RING4) if (!onGroundS(x + q[0], z + q[1])) return false;
    const gx = Math.floor(x / 6), gz = Math.floor(z / 6); for (let i = gx - 1; i <= gx + 1; i++) for (let k = gz - 1; k <= gz + 1; k++) { const l = OGRID.get(i + ',' + k); if (l) for (const o of l) if (Math.hypot(o.x - x, o.z - z) < o.r + 0.9) return false; }
    return true;
  }
  function spread(cands, k, seeds, minD) {      // k of them, each as far as can be from those already taken and from the seeds
    const out = [], pts = seeds.slice(), pool = cands.slice();
    for (let n = 0; n < k && pool.length; n++) {
      let bi = -1, bd = -1; for (let i = 0; i < pool.length; i++) { let d = 1e9; for (const q of pts) d = Math.min(d, Math.hypot(pool[i].x - q[0], pool[i].z - q[1])); if (d > bd) { bd = d; bi = i; } }
      if (bd < minD) break; const c = pool.splice(bi, 1)[0]; out.push(c); pts.push([c.x, c.z]);
    }
    return out;
  }
  const streetOf = (x, z) => { const ra = roadAtPoint(x, z); return ra && ra.r.name ? ra.r.name : ''; };
  function layout() {              // for the town in play, the first time it is wanted
    const id = TOWN.id; if (LAY[id]) return LAY[id];
    const bb = D.bbox, outs = LINKS.of(id).map(q => [q.x, q.z]), inside = (x, z, m) => x > bb[0] + m && x < bb[2] - m && z > bb[1] + m && z < bb[3] - m, gfar = (x, z, m) => outs.every(g => Math.hypot(x - g[0], z - g[1]) > m);
    const road = []; for (const L of TRAF.lanes) { if (L.s1 - L.s0 < 40 || !L.e.name) continue; const p = pointAt(L.pts, L.cum, (L.s0 + L.s1) / 2); if (inside(p[0], p[1], 30) && gfar(p[0], p[1], 90) && onRoad(p[0], p[1])) road.push({ x: p[0], z: p[1], h: p[2], quiet: !L.major && (L.e.lanes || 2) <= 2, name: L.e.name }); }
    const toRoad = (x, z, R) => { for (let d = 2.5; d <= R; d += 2.5) for (let a = 0; a < 12; a++) { const qx = x + Math.sin(a * 0.5236) * d, qz = z + Math.cos(a * 0.5236) * d; if (onRoad(qx, qz)) return [qx, qz, d]; } return null; };   // the nearest bit of road, looking outward
    const street = [], hidden = [];
    for (const e of D.foot.edges) {
      if (e.k) continue; const Q = pairs(e.pts), cum = cumLen(Q), len = cum[cum.length - 1]; if (len < 7) continue; const p = pointAt(Q, cum, len / 2), x = p[0], z = p[1];
      if (!inside(x, z, 18) || !gfar(x, z, 60) || onRoad(x, z) || !standable(x, z)) continue; const nr = toRoad(x, z, 17.5);
      if (nr && nr[2] <= 7.5) street.push({ x, z, rx: nr[0], rz: nr[1] }); else if (!nr) hidden.push({ x, z });
    }
    const nearest = (list, at) => { let b = null, bd = 1e9; for (const q of list) { const d = Math.hypot(q.x - at[0], q.z - at[1]); if (d < bd) { bd = d; b = q; } } return b; };
    const curb = (x, z) => { const c = NAV.curb({ name: '', x, z, h: 0, tgt: null, quiet: true }); return c ? [c.x, c.z, c.hd] : [x, z, 0]; };
    const H = HOMES[id], hs = nearest(street, H.at) || { x: H.at[0], z: H.at[1], rx: H.at[0], rz: H.at[1] }, hc = curb(hs.rx, hs.rz);
    const home = { id: 'home_' + id, kind: 'home', x: hs.x, z: hs.z, name: H.name, cost: H.cost, cx: hc[0], cz: hc[1], ch: hc[2] };
    const seeds = [[START.x, START.z], [home.x, home.z]].concat(outs), quiet = road.filter(q => q.quiet), drive = spread(quiet.length >= 6 ? quiet : road, 2, seeds, 50);
    const spray = drive[0] ? Object.assign({ kind: 'spray' }, drive[0]) : null, chop = drive[1] ? Object.assign({ kind: 'chop' }, drive[1]) : null; for (const q of drive) seeds.push([q.x, q.z]);
    const fr = spread(street, 2 + (TOP.town === id ? 1 : 0), seeds, 40), fronts = FRONTS[id].map((f, i) => fr[i] ? { id: 'f' + i + '_' + id, kind: 'front', x: fr[i].x, z: fr[i].z, name: f[0], cost: f[1], rate: f[2] } : null).filter(Boolean);
    const top = TOP.town === id && fr[2] ? { id: 'top', kind: 'top', x: fr[2].x, z: fr[2].z, name: TOP.name, cost: TOP.cost } : null; for (const q of fr) seeds.push([q.x, q.z]);
    const left = street.filter(q => !fr.includes(q) && q !== hs), atms = spread(left, N_ATM[id] || 6, [[home.x, home.z]].concat(fr.map(q => [q.x, q.z])), 35).map(q => ({ kind: 'atm', x: q.x, z: q.z, h: Math.atan2(q.rx - q.x, q.rz - q.z), t: 0 }));
    const pool = hidden.length >= N_PACK ? hidden : hidden.concat(left.filter(q => !atms.some(a => a.x === q.x && a.z === q.z))), packs = ([30, 20, 12, 5].map(d => spread(pool, N_PACK, [[START.x, START.z]], d)).find(a => a.length >= N_PACK) || spread(pool, N_PACK, [[START.x, START.z]], 0)).map((q, i) => ({ kind: 'pack', i, x: q.x, z: q.z }));   // (as spread out as ten of them can be)
    for (const q of [home].concat(fronts, top ? [top] : [])) q.st = streetOf(q.x, q.z) || (toRoad(q.x, q.z, 17.5) ? streetOf(...toRoad(q.x, q.z, 17.5)) : '');
    if (spray) spray.st = spray.name; if (chop) chop.st = chop.name;
    return LAY[id] = { id, home, spray, chop, fronts, top, atms, packs, job: null };
  }

  // ---- how they look in the street: a ring on the ground and a badge in the air; a cash machine is a thing that stands there
  const badge = MARKS.badge;       // (75_marks.js: how all of this looks)
  const COLORS = { home: '#2563eb', spray: '#1aa7c9', chop: '#e0762a', front: '#c9a227', sale: '#6b7280', top: '#8a5bd6', job: '#ff3d95', again: '#a2678f', atm: '#1f9d55', pack: '#ffd23d', van: '#ffd23d' };
  const LETTER = { home: 'H', spray: 'P', chop: 'C', front: '$', top: '★', atm: '$' };
  function icon(G, x, z, text, bg, y = 3.1, size = 1.5) { const s = MARKS.sprite(badge(text, bg), size * 1.15); s.position.set(x, y, z); G.add(s); return s; }
  function ring(G, x, z, r, hex) { const m = MARKS.ring(r, hex, (a, b) => (onRoad(x + a, z + b) ? 0 : CURB) + LINKS.y(x + a, z + b)); m.position.set(x, 0.05, z); G.add(m); return m; }
  const packGlow = MARKS.column(0.34, 6, 0xffd23d, { a: 0.3 });
  function build() {               // everything the Eastside puts in the town in play, in a group of its own (kept out of sight in every other game)
    const L = layout(), id = L.id; if (GRP[id]) return GRP[id]; const G = new THREE.Group(); G.visible = false; world.add(G); const mk = [];
    const spot = (q, r, text, bg) => { q.ring = ring(G, q.x, q.z, r, bg); q.icon = icon(G, q.x, q.z, text, bg); mk.push(q); };
    spot(L.home, 1.7, LETTER.home, COLORS.home); if (L.spray) spot(L.spray, 3.3, LETTER.spray, COLORS.spray); if (L.chop) spot(L.chop, 3.3, LETTER.chop, COLORS.chop);
    for (const f of L.fronts) spot(f, 1.7, LETTER.front, COLORS.front); if (L.top) spot(L.top, 1.7, LETTER.top, COLORS.top);
    for (const a of L.atms) {
      const { g, scr } = MARKS.cash(); g.position.set(a.x, CURB, a.z); g.rotation.y = a.h; G.add(g);
      a.scr = scr; a.ob = { x: a.x, z: a.z, r: 0.5 }; a.icon = icon(G, a.x, a.z, LETTER.atm, COLORS.atm, 2.55, 0.8);
    }
    for (const p of L.packs) { const m = MARKS.parcel(), gl = packGlow.clone(); m.position.set(p.x, CURB + 0.55, p.z); gl.position.y = -0.3; m.add(gl); G.add(m); p.mesh = m; }
    return GRP[id] = { G, mk, shownIn: false };
  }
  function dress() {               // the look of each place as things stand: bought or for sale, a machine out of order, a package already found, the job that is up
    const L = LAY[TOWN.id], g = GRP[TOWN.id]; if (!L || !g) return; const s = S(), got = s.packs[L.id] || 0;
    const tint = (q, text, bg) => { q.icon.material.map = badge(text, bg); q.ring.material.color.set(bg); };
    tint(L.home, LETTER.home, owned(L.home.id) ? COLORS.home : COLORS.sale); for (const f of L.fronts) tint(f, LETTER.front, frontCol(f)); if (L.top) tint(L.top, LETTER.top, owned('top') ? COLORS.top : COLORS.sale);
    for (const p of L.packs) p.mesh.visible = !(got >> p.i & 1);
    for (const a of L.atms) { const live = a.t <= clock; a.scr.material = MARKS.screens()[live ? 'on' : 'off']; a.icon.visible = live; }
    // The story's job, if the one that is up starts in this town: a letter over the place, and whoever has it standing at the curb. And one of the jobs done before, to do again
    const b = beat(), j = b && b.j && jobOf(b).town === L.id ? JOBI[b.j] : -1; mark(L, g, 'job', j, COLORS.job, 3.3, 3.4, 1.7);
    const old = MISSION.LIST.map((q, i) => i).filter(i => { const q = MISSION.LIST[i]; if (q.town !== L.id || i === j || !MISSION.stars(q.id)) return false; const at = MISSION.where(i); return !L.job || dist(at[0], at[1], L.job.x, L.job.z) > 14; });
    mark(L, g, 'again', old.length ? old[S().rep % old.length] : -1, COLORS.again, 2.4, 3, 1.25); if (L.job && sub !== 'job') stand(L.job);
    meetMark(L, g); if (L.meet && sub !== 'job') stand(L.meet);
  }
  const meetSpot = b => { const a = b.at, L = LAY[a[0]]; return typeof a[1] === 'number' ? [a[1], a[2], a[3] || 0] : a[1] === 'spray' && L && L.spray ? [L.spray.x, L.spray.z, 0] : a[1] === 'home' && L ? [L.home.cx, L.home.cz, L.home.ch] : MISSION.spot(a[1]); };   // where a talk is had, in its own town: [x, z, compass heading]
  function meetMark(L, g) {        // the mark for a talk that is had in person (L.meet), where the one that is up is to be had; or none
    const b = beat(), want = b && b.kind === 'talk' && b.at && b.at[0] === L.id ? b : null, was = L.meet; if ((was ? was.b : null) === want) return;
    if (was) { g.G.remove(was.ring); g.G.remove(was.icon); if (was.p && was.p.act === was.pa) PEDS.uncast(was.p); L.meet = null; } if (!want) return;
    const at = meetSpot(want), q = { kind: 'meet', b: want, x: at[0], z: at[1], h: at[2] || 0, name: want.name, boss: want.boss, p: null, pa: null }; q.ring = ring(g.G, q.x, q.z, 3.3, COLORS.job); q.icon = icon(g.G, q.x, q.z, want.boss[0], COLORS.job, 3.4, 1.7); L.meet = q;
  }
  function mark(L, g, key, i, bg, r, y, sc) {   // the marker for a job (L.job: the story's; L.again: one to do again) is put where job i starts, or taken away (i < 0)
    const was = L[key]; if ((was ? was.i : -1) === i) return; if (was) { g.G.remove(was.ring); g.G.remove(was.icon); if (was.p && was.p.act === was.pa) PEDS.uncast(was.p); L[key] = null; } if (i < 0) return;
    const m = MISSION.LIST[i], at = MISSION.where(i), q = { kind: 'job', i, x: at[0], z: at[1], h: at[2] || 0, y, name: m.name, boss: m.boss, again: key === 'again', p: null, pa: null }; q.ring = ring(g.G, q.x, q.z, r, bg); q.icon = icon(g.G, q.x, q.z, m.boss[0], bg, y, sc); L[key] = q;
  }
  function stand(q) {              // whoever has the job is there with it: on the sidewalk beside the place, at the curb, facing the street
    if (q.p && q.p.act === q.pa && q.pa.on) return; const cs = PEDS.curbside(q.x, q.z), h = q.h * D2R; let bx = q.x + Math.cos(h) * 4.4, bz = q.z - Math.sin(h) * 4.4; if (cs && dist(cs.x, cs.z, q.x, q.z) > 1.2) { bx = cs.x; bz = cs.z; }
    const d = dist(q.x, q.z, bx, bz) || 1, ux = (q.x - bx) / d, uz = (q.z - bz) / d; let k = 0; while (k < d - 0.5 && !onRoad(bx + ux * k, bz + uz * k)) k += 0.25; k = Math.max(0, k - 0.75);
    q.p = PEDS.cast({ x: bx + ux * k, z: bz + uz * k, h: Math.atan2(ux, uz), look: FACES[q.boss] || FACES.Vince, sp: 2 }); q.pa = q.p ? q.p.act : null;
  }
  const unstand = (id, X) => { for (const k of ['job', 'again', 'meet']) { const q = LAY[id] && LAY[id][k]; if (q && q.p) { if (q.p.act === q.pa) X.PEDS.uncast(q.p); q.p = q.pa = null; } } };   // off the street again (X: the town's own things)

  // =====================================================================================
  // On foot
  // =====================================================================================
  function footFree(x, z) {        // can someone stand here: ground under them, and not inside a post, a tree trunk, a parked car or a car of the traffic
    if (!onGroundS(x, z) || !onGroundS(x + 0.28, z) || !onGroundS(x - 0.28, z) || !onGroundS(x, z + 0.28) || !onGroundS(x, z - 0.28)) return false;
    const gx = Math.floor(x / 6), gz = Math.floor(z / 6);
    for (let i = gx - 1; i <= gx + 1; i++) for (let k = gz - 1; k <= gz + 1; k++) { const l = OGRID.get(i + ',' + k); if (!l) continue; for (const o of l) { if (o.brk && o.brk.out) continue; const rr = (o.pk || o.left ? o.r : Math.min(o.r, 0.45)) + 0.27, dx = o.x - x, dz = o.z - z; if (dx * dx + dz * dz < rr * rr) return false; } }
    for (const o of DYN) { if (!o.car) continue; const dx = o.x - x, dz = o.z - z, rr = o.r + 0.22; if (dx * dx + dz * dz < rr * rr) return false; }
    return true;
  }
  function beside(x, z, h, w) {    // somewhere to stand beside a car: by the driver's door, else by the other one, else behind it or in front
    const s = Math.sin(h), c = Math.cos(h); for (const q of [[-(w + 0.75), 0.25], [w + 0.75, 0.25], [-(w + 0.75), -1.2], [w + 0.75, -1.2], [0, -3.3], [0, 3.3]]) { const px = x + c * q[0] + s * q[1], pz = z - s * q[0] + c * q[1]; if (footFree(px, pz)) return [px, pz]; }
    return [x - c * (w + 0.75), z + s * (w + 0.75)];
  }
  function toFoot(x, z, h) {       // the player is out, standing here. To the traffic they are from now on the size and weight of a person
    ME.hero = hero; ME.hb = hero.hb; ME.tune = hero.tune; hero.hb = { w: 0.28, l: 0.3 }; hero.tune = Object.assign({}, ME.tune, { kg: 85 });
    AFOOT = true; Object.assign(P, { x, z, h, v: 0, steer: 0, kl: 0, kw: 0, dr: 0, skid: 0, lock: false, pitch: 0, roll: 0, bump: 0 }); ME.v = 0; ME.down = false; ME.act = null; STREET.hold = false;
    ME.p = PEDS.cast({ x, z, h, look: LOOK_ME, sc: 1.03, sp: 0 }); if (ME.p) { ME.p.act.pup = true; ME.p.act.mv = 0; }
    document.body.classList.add('afoot'); for (const k of ['up', 'down', 'left', 'right', 'hand', 'run']) keys[k] = false;
  }
  function offFoot() {             // and in a car again (or off the street altogether)
    if (!AFOOT) return; if (ME.p) PEDS.uncast(ME.p); ME.p = null; AFOOT = false; ME.hero.hb = ME.hb; ME.hero.tune = ME.tune; ME.hero = null; ME.act = null; ME.down = false; document.body.classList.remove('afoot'); keys.run = false;
  }
  function walk(dt) { onFoot(dt); LINKS.track(P.x, P.z); }      // one step of the player on foot (60_car.js, updatePlayer), and whether they are on a road out of town
  function onFoot(dt) {            // up and down walk, left and right turn, Shift runs
    const p = ME.p;
    if (p && p.kn && p.kn < 5) { P.x = p.x; P.z = p.z; P.v = P.kl = P.kw = 0; ME.v = 0; if (!ME.down) { ME.down = true; ME.act = null; felled(); } return; }   // knocked down: they go where the fall takes them, until they are up again
    if (ME.down) { ME.down = false; if (p) P.h = p.h; }
    if (P.kl || P.kw || Math.abs(P.v - ME.v) > 2.5) {      // a car has driven into what it takes for the player's car: that is the player, and down they go
      const s = Math.sin(P.h), c = Math.cos(P.h), vx = s * P.v + c * P.kl, vz = c * P.v - s * P.kl; P.kl = P.kw = 0; P.v = ME.v;
      if (p && Math.hypot(vx, vz) > 1.5 && PEDS.knock(p, vx, vz, P.x - vx * 0.15, P.z - vz * 0.15, Math.atan2(vx, vz))) return;
    }
    const busy = !!ME.act, turn = (keys.right ? 1 : 0) - (keys.left ? 1 : 0), go = busy ? 0 : keys.up ? 1 : keys.down ? -0.55 : 0, top = keys.run && go > 0 ? 6.4 : 2.9;
    if (!busy) P.h += turn * 2.9 * dt; ME.v += clamp(go * top - ME.v, -24 * dt, 15 * dt);
    const st = ME.v * dt, s = Math.sin(P.h), c = Math.cos(P.h), nx = P.x + s * st, nz = P.z + c * st, stuck = st !== 0 && !footFree(P.x, P.z);   // (stuck: put down somewhere there is no room; any step that is on the ground gets them out of it)
    if (st !== 0 && WAYS.tooFar(nx, nz)) ME.v = 0;      // (it is a drive, not a walk: 88_roads.js)
    else if (st !== 0) { if (footFree(nx, nz) || (stuck && onGroundS(nx, nz))) { P.x = nx; P.z = nz; } else if (footFree(nx, P.z)) { P.x = nx; ME.v *= 0.9; } else if (footFree(P.x, nz)) { P.z = nz; ME.v *= 0.9; } else ME.v = 0; }
    P.v = ME.v; if (p) { p.x = P.x; p.z = P.z; p.h = P.h; p.sp = Math.abs(ME.v); p.act.mv = Math.abs(ME.v); }
  }
  function cam(dt) {               // the camera behind the player on foot (60_car.js, updateCamera): nearer and lower than behind a car
    camH += wrap(P.h - camH) * (camInit ? Math.min(1, dt * 5) : 1);
    const hx = Math.sin(camH), hz = Math.cos(camH); let d = 5.6; for (let k = 0; k < 5; k++) { if (!buildingAt(P.x - hx * d, P.z - hz * d)) break; d -= 0.95; }
    const gy = LINKS.y(P.x, P.z);  // (on the road over the hill, as high as that is)
    camT.set(-(P.x - hx * d), 2.75 + gy, P.z - hz * d); camPos.lerp(camT, camInit ? Math.min(1, dt * 6.5) : 1); camera.up.set(0, 1, 0); camera.position.copy(camPos); camera.lookAt(-(P.x + hx * 3.2), 1.45 + gy, P.z + hz * 3.2); camera.near = 0.2;
    if (Math.abs(camera.fov - 56) > 0.05) { camera.fov += (56 - camera.fov) * Math.min(1, dt * 3); camera.updateProjectionMatrix(); } if (camera.near !== camera._n) { camera._n = camera.near; camera.updateProjectionMatrix(); } camInit = true;
  }

  // =====================================================================================
  // Cars: the one in use, where it stands while the player is out of it, the one before it, and taking another
  // =====================================================================================
  const ROW3 = [-1.25, 0, 1.25];
  function park(x, z, h) {         // something solid where a car has been left: three round parts, as a parked car has, and a note for the traffic to stop for
    const f0 = Math.sin(h), f1 = Math.cos(h), ob = ROW3.map(o => ({ x: x + f0 * o, z: z + f1 * o, r: 1.0, left: true })), b = { x, z }; for (const o of ob) ogAdd(o); TRAF.blocks.push(b); return { x, z, h, ob, b };
  }
  function unpark(c) { for (const o of c.ob) ogDrop(o); const i = TRAF.blocks.indexOf(c.b); if (i >= 0) TRAF.blocks.splice(i, 1); }
  const unhook = h => { const i = NIGHT.hooks.indexOf(h.hook); if (i >= 0) NIGHT.hooks.splice(i, 1); h.lights(0); }, rehook = h => { if (NIGHT.hooks.indexOf(h.hook) < 0) NIGHT.hooks.push(h.hook); h.lights(TOD.night); };
  function seat(x, z, h) { Object.assign(P, { x, z, h, v: 0, steer: 0, kl: 0, kw: 0, pin: 0, pinT: 0, pinS: 0, pinB: false, pinK: 0, holdT: 0, dr: 0, skid: 0 }); LINKS.track(x, z); WAYS.stand(hero.root, x, z, h); hero.root.visible = true; nocar = false; STREET.hold = CUR.cond <= 0; pin = 0; }
  function getOut() {              // F in a car
    if (Math.hypot(P.v, P.kl) > 2.2) { hint('Stop the car first'); return; }
    const at = beside(P.x, P.z, P.h, hero.hb.w), x = P.x, z = P.z, h = P.h; CAR = park(x, z, h); hero.lights(0); toFoot(at[0], at[1], h); chime([392]);
  }
  function getIn() {               // F on foot, by the car that was left: back into it
    const c = CAR; if (!c) return; unpark(c); CAR = null; offFoot(); seat(c.x, c.z, c.h); hero.lights(TOD.night); chime([523]);
    if (CUR.cond <= 0) hint('This one is finished. Find another car');
  }
  // By train to the other town (88_ride.js; in the other games too, where the player is always in the car). board: the player is on the train (and word of what they did, if it has not got to the police yet, is too late); P is where their car stands, or where they stood if they have none. alight: put down in the
  // town the train has come to, the car at the curb at x, z, h, and the player in it or beside it as they were
  let rode = null;
  function board() { const c = CAR; rode = { foot: AFOOT }; for (let i = LATER.length - 1; i >= 0; i--) if (LATER[i].crime) LATER.splice(i, 1); if (c) { unpark(c); CAR = null; P.x = c.x; P.z = c.z; P.h = c.h; } offFoot(); P.v = P.kl = P.kw = 0; hero.lights(0); }
  function alight(x, z, h) {
    const foot = !!rode && rode.foot; rode = null; if (nocar) { toFoot(x, z, h); camInit = false; return; }
    seat(x, z, h); if (foot) { const w = hero.hb.w + 0.95, cx = x + Math.cos(h) * w, cz = z - Math.sin(h) * w, at = footFree(cx, cz) ? [cx, cz] : beside(x, z, h, hero.hb.w); CAR = park(x, z, h); hero.lights(0); toFoot(at[0], at[1], h); } else hero.lights(TOD.night); camInit = false;
  }
  function dropSpare() { if (!SPARE) return; unpark(SPARE); dropHero(SPARE.car); if (SPARE.own) hint('Your own car is back at your place'); SPARE = null; }
  function shelve() {              // the car in use, standing where it was left, becomes the one before: it stays there, and another can be built in its place
    const c = CAR; CAR = null; if (!c) return false; if (SPARE) dropSpare(); unhook(hero); SPARE = Object.assign({ car: hero, own: CUR.own, ride: CUR.ride, cond: CUR.cond, cop: CUR.cop, ti: CUR.ti }, c); return true;
  }
  function newHero(ride) {         // a car built for the player that is not the one from the garage (ride), or that one (null), in place of the one in use
    if (hero === ME.hero) offFoot();
    if (shelve()) { hero = buildCar(ride || RIDE); hero.dressed = !!ride; world.add(hero.root); HUD_CLUSTER = -1; }   // (the old one stays in the street as it is)
    else { heroDress(ride); hero.root.visible = true; }                             // (there was none standing anywhere: it is simply replaced)
  }
  const PLATE = () => { const A = 'ABCDEFGHJKLMNPRSTUVWXYZ'; let s = ''; for (let i = 0; i < 3; i++) s += A[Math.floor(rnd() * A.length)]; return s + ' ' + String(1000 + Math.floor(rnd() * 9000)); };
  function drive(L, how) {         // into a car that has just been taken from the street (L: what it was and where it stood, from TRAF.take)
    if (how === 'lent' && !AFOOT && !nocar && !CAR) { CAR = park(P.x, P.z, P.h); hero.lights(0); }   // (handed a car while at the wheel of another: that one is left standing where it is)
    const ride = { id: 'taken', car: L.body || CAR_TYPES[L.ti], color: L.cop ? COP_BLACK : CAR_COLORS[L.pi], finish: 'gloss', plate: PLATE(), kit: L.cop ? { cop: 1 } : {} };
    offFoot(); newHero(ride); CUR = { own: false, ride, cond: L.cop || how === 'lent' ? 1 : 0.72 + rnd() * 0.28, hot: how === 'lent' ? 0 : 75, cop: !!L.cop, ti: L.ti, lent: how === 'lent' }; seat(L.x, L.z, L.h); P.v = Math.min(L.v || 0, 3); if (how === 'lent') { chime([523]); return; } S().st.cars++; chime([330, 523]);
    if (L.cop) crime(3, 'You took a police car'); else if (how === 'jack') { if (rnd() < 0.75 || copNear(80)) crime(1, 'Reported: car taken by force'); }
    else if (copNear(70) || (seenBy(16) && rnd() < 0.5)) crime(1, 'Seen breaking into a car');
  }
  function unlend(x, z, h) {       // the car that was lent is handed back: the player is on foot again, here, with no car in use (their own, if they left one standing, is where it was)
    if (!CUR.lent) return; if (CAR) { unpark(CAR); CAR = null; } offFoot(); hero.root.visible = false; hero.lights(0); nocar = true; CUR = { own: false, ride: null, cond: 1, hot: 0, cop: false, ti: 0 }; STREET.hold = false; toFoot(x, z, h);
  }
  function useSpare() {            // into the car before this one, which is still standing where it was left
    const sp = SPARE; if (!sp) return; SPARE = null; const mine = CAR, cur = Object.assign({}, CUR), old = hero; offFoot();
    for (const o of sp.ob) ogDrop(o); { const i = TRAF.blocks.indexOf(sp.b); if (i >= 0) TRAF.blocks.splice(i, 1); }
    if (mine) { CAR = null; unhook(old); SPARE = Object.assign({ car: old, own: cur.own, ride: cur.ride, cond: cur.cond, cop: cur.cop, ti: cur.ti }, mine); } else dropHero(old);
    hero = sp.car; rehook(hero); HUD_CLUSTER = -1; CUR = { own: sp.own, ride: sp.ride, cond: sp.cond, hot: 0, cop: sp.cop, ti: sp.ti }; seat(sp.x, sp.z, sp.h); chime([523]);
  }
  function fetchOwn(at) {          // the player's own car is brought round: to their place, where it stands at the curb, or to wherever at says ([x, z, heading])
    const h = LAY[TOWN.id].home, x = at ? at[0] : h.cx, z = at ? at[1] : h.cz, r = at ? at[2] : h.ch * D2R; if (SPARE && SPARE.own) dropSpareQuiet(); if (CUR.own && !nocar) { if (CAR) { unpark(CAR); CAR = park(x, z, r); WAYS.stand(hero.root, x, z, r); CUR.cond = 1; } return; }
    const was = AFOOT ? [P.x, P.z, P.h] : null; if (!was) return;
    if (nocar) { hero.dressed = true; heroDress(null); hero.root.visible = true; nocar = false; } else { if (SPARE) dropSpareQuiet(); unhook(hero); SPARE = Object.assign({ car: hero, own: false, ride: CUR.ride, cond: CUR.cond, cop: CUR.cop, ti: CUR.ti }, CAR); CAR = null; hero = buildCar(RIDE); hero.dressed = false; world.add(hero.root); HUD_CLUSTER = -1; }
    // (the player stays on foot: the figure's size was lent to the car that is now the spare, and the new one borrows it in turn)
    if (ME.hero !== hero) { if (ME.hero) { ME.hero.hb = ME.hb; ME.hero.tune = ME.tune; } ME.hero = hero; ME.hb = hero.hb; ME.tune = hero.tune; hero.hb = { w: 0.28, l: 0.3 }; hero.tune = Object.assign({}, ME.tune, { kg: 85 }); }
    CUR = { own: true, ride: null, cond: 1, hot: 0, cop: false, ti: 0 }; CAR = park(x, z, r); WAYS.stand(hero.root, x, z, r); hero.root.visible = true; hero.lights(0);
  }
  function curbBy(x, z) {          // a place on the street nearest a point, clear of the cars the player has left standing -> [x, z, heading]
    const m = LINKS.here.length ? LINKS.on(LINKS.here, x, z, 2) : null, c = m ? null : NAV.curb({ name: '', x, z, h: 0, tgt: null, quiet: true }); let at = c ? [c.x, c.z, c.hd * D2R] : [x, z, P.h];
    if (m) { const L = m.q.L, d = m.d < 0 ? -1 : 1, s = clamp(m.s + d * 7, 4, L.S - 4), p = L.at(s, d * ((d > 0 ? L.wr(s) : L.wl(s)) - 1.15)); at = [p.x + m.q.ox, p.z + m.q.oz, p.h + (d < 0 ? Math.PI : 0)]; }      // (out on a road between towns: at the edge of the lanes on this side of it, a little way along)
    const s = Math.sin(at[2]), k = Math.cos(at[2]);
    for (let n = 0; n < 4 && [CAR, SPARE].some(q => q && dist(q.x, q.z, at[0], at[1]) < 6); n++) at = [at[0] + s * 6.5, at[1] + k * 6.5, at[2]];
    return at;
  }
  function dropSpareQuiet() { if (!SPARE) return; unpark(SPARE); dropHero(SPARE.car); SPARE = null; }
  function rodDist(px, pz, x, z, h, half) { const s = Math.sin(h), c = Math.cos(h), t = clamp((px - x) * s + (pz - z) * c, -half, half); return Math.hypot(px - x - s * t, pz - z - c * t); }   // how far a point is from the middle line of a car

  // =====================================================================================
  // Messages and money
  // =====================================================================================
  const esc = t => String(t).replace(/[&<>]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;' })[c]), feet = m => Math.max(10, Math.round(m * 3.281 / 10) * 10) + ' ft';
  function say(text, secs, warn) { el.msg.textContent = text; el.msg.classList.toggle('warn', !!warn); el.msg.classList.add('show'); msgT = secs; }
  function hint(text) { toast(text, '#39424e', 2.6); }
  function pop(text, bad) { const sp = document.createElement('span'); sp.textContent = text; if (bad) sp.className = 'bad'; el.pops.appendChild(sp); while (el.pops.childNodes.length > 4) el.pops.removeChild(el.pops.firstChild); setTimeout(() => { if (sp.parentNode) sp.parentNode.removeChild(sp); }, 2700); }
  const later = (secs, f, crime) => LATER.push({ t: secs, f, crime });   // (crime: it is word of one on its way to the police)
  let dirty = false; const saveSoon = () => { dirty = true; };
  function pay(n, why) {           // money in (or, with a minus, out): counted, shown, and what it may have opened said
    n = Math.round(n); if (!n) return; const s = S(), r0 = rank(); s.cash = Math.max(0, s.cash + n); if (n > 0) s.earned += n; pop((n > 0 ? '+' : '-') + money(Math.abs(n)) + (why ? '  ' + why : ''), n < 0); if (n > 0) chime([1047, 1319]);
    const r1 = rank(); if (r1 !== r0) later(1.3, () => { say(r1[1], 2.2); chime([523, 659, 784, 1047]); });
    saveSoon();
  }
  function spend(n, what) { const s = S(); if (s.cash < n) { hint('You need ' + money(n - s.cash) + ' more'); chime([196]); return false; } s.cash -= n; pop('-' + money(n) + (what ? '  ' + what : ''), true); saveSoon(); return true; }
  function trust(who, n) {         // word of something done on the streets gets to one of them: a little more of their trust, or less (never more than 20 either way)
    const t = S().tr, v = clamp((t[who] || 0) + n, -20, 20); if (v) t[who] = v; else delete t[who]; saveSoon();
  }
  let LV = null, lvT = 0, mendT = 0;
  function trustTick(dt) {         // a level of somebody's trust gained or lost is said, one at a time; and what was lost on the streets comes back, a point every three minutes
    if ((mendT += dt) > 180) { mendT = 0; const t = S().tr; for (const k in t) if (t[k] < 0) trust(k, 1); }
    if ((lvT -= dt) > 0) return; lvT = 1; if (!LV) { LV = {}; for (const w in SAGA.TRUST) LV[w] = lvl(w); return; }
    for (const w in SAGA.TRUST) { const n = lvl(w), was = LV[w]; if (n === was) continue; LV[w] = n; const g = SAGA.TRUST[w].gives.find(q => q[0] === n);
      toast(SAGA.CAST[w].name + (n > was ? ' trusts you more' : ' trusts you less') + ' · ' + n + ' of 5' + (n > was && g ? ' · ' + g[1] : ''), n > was ? '#1f7a4d' : '#8a3324', 5); if (n > was) chime([659, 784]); return; }
  }
  // What can be done to a business once it is owned (biz keeps how far each has gone): st, staff: it earns more; sf, a safe: it holds more; dr, a man on the door:
  // Voss's people come for it less often, and fewer of them (86_side.js). k: what each step costs, as a share of what the business cost
  const UPS = [{ id: 'st', k: [0.5, 1], name: ['Hire a manager', 'Open a second shift'], text: ['It earns a quarter more.', 'It earns half as much again as it did to begin with.'] },
    { id: 'sf', k: [0.3, 0.6], name: ['Put in a safe', 'Put in a vault'], text: ['It holds five minutes more of takings.', 'It holds ten minutes more than it did to begin with.'] },
    { id: 'dr', k: [0.4], name: ['Put a man on the door'], text: ['Voss’s people come for it half as often, and in one car fewer.'] }];
  const biz = (id, k) => (S().biz[id] || {})[k] || 0, capOf = f => capMin() + 5 * biz(f.id, 'sf'), shutNow = f => !!S().shut[f.id];
  const rateOf = f => f.rate * (1 + 0.25 * biz(f.id, 'st')) * (perk('books') ? 1.25 : 1) * (F().offers === 'vince' ? 1.5 : 1);   // what a business pays a minute: more with staff, with its books kept, and in the towns Vince runs
  const due = f => { const s = S(); return owned(f.id) ? Math.floor(Math.min(capOf(f), Math.max(0, (s.shut[f.id] || s.played) - (s.due[f.id] || 0)) / 60) * rateOf(f)) : 0; };   // (one that is shut has made nothing since)
  const frontCol = f => !owned(f.id) ? COLORS.sale : shutNow(f) ? '#d92d20' : COLORS.front;
  function reopen(id) { const s = S(), t = s.shut[id]; if (!t) return; s.due[id] = (s.due[id] || 0) + (s.played - t); delete s.shut[id]; dress(); STORE.save(); }   // a business that was shut is open again: the time it was shut does not count

  // =====================================================================================
  // The law. Stars, and the police that go with them
  // =====================================================================================
  const copNear = r => { for (const c of TRAF.cars) if (c.cop && Math.abs(c.x - P.x) < r && Math.abs(c.z - P.z) < r && Math.hypot(c.x - P.x, c.z - P.z) < r) return true; return COPS.some(o => dist(o.p.x, o.p.z, P.x, P.z) < r); };
  const seenBy = r => PEDS.list.some(p => !p.act && !p.kn && Math.abs(p.x - P.x) < r && Math.abs(p.z - P.z) < r && Math.hypot(p.x - P.x, p.z - P.z) < r);
  function crime(n, why) {         // something the player did was seen: at least n stars from now on
    if (!roam()) return; const was = stars; stars = clamp(Math.max(stars, n), 0, 5); lostT = 0; if (stars === was) return;
    if (!was) { TRAF.ground.make(); TRAF.chase.hold = false; joinT = 0; chaseT = 0; pin = 0; ramN = 0; seenT = 0; sightT = 0; inSight = ground = false; met = false; }
    say(why || 'Wanted', 1.7, true); chime(stars >= 3 ? [196, 233, 196, 233] : [196, 233]); if (stars > S().st.top) { S().st.top = stars; saveSoon(); }
  }
  function police(first) {         // one more police car turns on the player: by choice one that is out of sight, and not right on top of them (as in a Pursuit, 86_chase.js)
    const far = c => Math.hypot(c.x - P.x, c.z - P.z), rest = TRAF.cars.filter(c => !c.ch && c.halt <= 0 && !c.keep && TRAF.comes(c)); if (!rest.length) return false; const lo = first ? (AFOOT ? 60 : 120) : 55, near1 = (a, b) => far(a) - far(b);
    if (first) { const by = rest.filter(c => c.cop && far(c) < 90).sort(near1)[0]; if (by) { TRAF.pursue(by); return true; } }   // (a patrol car that is right there saw it happen)
    let pool = rest.filter(c => far(c) > lo && (c.cop || TRAF.unseen(c))).sort(near1), c = pool.length ? pool[Math.floor(rnd() * Math.min(3, pool.length))] : TRAF.cars.length < TRAF.busy().keep + 6 ? TRAF.addUnseen(8) : null;
    if (!c) { pool = rest.filter(q => far(q) > lo * 0.6).sort(near1); c = pool.length ? pool[0] : rest.sort((a, b) => far(b) - far(a))[0]; }
    TRAF.pursue(c); return true;
  }
  function standDown() {           // the police go back to what they were doing, and their officers off the street
    HEAVY.stop(); if (TRAF.chase.n) TRAF.calm(); TRAF.chase.hold = false; TRAF.chase.cap = 0; for (const o of COPS) { PEDS.uncast(o.p); if (o.c) o.c.out = false; } COPS.length = 0; SIREN.set(0); pend = []; pin = 0; lostT = 0; chaseT = 0; if (heatK) { heatK = 0; el.heat.style.opacity = 0; }
  }
  function shed(k) { const n = stars; standDown(); stars = Math.max(0, n - k); joinT = 3; }   // k stars' worth of them are drawn off, and whoever is left has to find the player again
  function evaded() {              // out of their sight for long enough. It only pays when there was somebody to get away from
    const n = stars, real = met && seenT > 3; standDown(); stars = 0; bump('lose', n); if (!real) { say('Nobody came looking', 1.9); return; } S().st.evaded++; if (n >= 3) trust('Vince', 1); say('You lost them', 1.9); chime([523, 659, 784]); pay(100 * n * n, 'Lost the police');
  }
  function busted() {              // caught: the game stops where it is, and a card says what it has cost
    if (sub !== 'roam') return; SIDE.stop('busted'); sub = 'busted'; TRAF.chase.hold = true; SIREN.set(0); for (const k in keys) keys[k] = false; keys.hand = true; ME.act = null;
    const s = S(), call = !cleared() && !!s.ph.law, free = cleared() || call, bail = free ? 0 : bailOf(s.cash), lost = !CUR.own && !nocar && !free, n = stars; s.cash -= bail; s.st.busted++; if (call) delete s.ph.law; trust('Diaz', -2); trust('Vince', -1); STORE.save();
    document.body.classList.add('citied', 'cine'); say('Busted', 2.2, true); chime([330, 262, 196]); thump(12); todo = { t: 2.1, f: () => card('busted', { bail, lost, n, free, call }) };
  }
  function officers(dt) {          // out of their cars after a player on foot; back to them when there is nobody to run after
    if (AFOOT && stars) for (const c of TRAF.cars) {
      if (!c.ch || c.out || c.kn || Math.abs(c.x - P.x) > 22 || Math.abs(c.z - P.z) > 22) { c.outT = 0; continue; } if (c.v < 9 && Math.hypot(c.x - P.x, c.z - P.z) < 15) c.halt = Math.max(c.halt, 0.5);   // (close to someone on foot it pulls up, rather than trail along behind them)
      if (c.v > 0.8) { c.outT = 0; continue; } if (COPS.length >= Math.min(4, stars + 1) || (c.outT = (c.outT || 0) + dt) < 1.3) continue;   // (pulled up near the player for a moment: then the door opens)
      const lx = c.x - Math.cos(c.h) * 1.35, lz = c.z + Math.sin(c.h) * 1.35, p = PEDS.cast({ x: lx, z: lz, h: c.h, look: LOOK_COP, sc: 1.05, sp: 5.5 }); if (!p) break; p.act.gnd = true; c.out = true; COPS.push({ p, c, back: 0 });
    }
    for (let i = COPS.length - 1; i >= 0; i--) {
      const o = COPS[i], p = o.p, d = dist(p.x, p.z, P.x, P.z); if (o.from) { o.c = o.from.car || null; if (o.c) o.c.out = true; o.from = null; }      // (he has come over to this town with his car, which was put down here a moment after him)
      if (AFOOT && stars && d < 70) { o.back = 0; p.sp = searching() ? 3.3 : 4.8 + 0.2 * stars; p.act.to = [P.x, P.z]; if (o.c && TRAF.cars.indexOf(o.c) >= 0) o.c.halt = Math.max(o.c.halt, 0.4);   /* (their car waits where they left it) */ if (d < 1.25 && !p.kn && !(window.TEST && TEST.chGod)) { busted(); return; } }
      else { const c = o.c, live = c && TRAF.cars.indexOf(c) >= 0, tx = live ? c.x - Math.cos(c.h) * 1.35 : p.x, tz = live ? c.z + Math.sin(c.h) * 1.35 : p.z; o.back += dt; p.sp = 3.2; p.act.to = [tx, tz];
        if (!live || o.back > 9 || dist(p.x, p.z, tx, tz) < 0.9) { PEDS.uncast(p); if (live) c.out = false; COPS.splice(i, 1); } }
    }
  }
  let downT = 0, leftBail = 0;
  // Being seen. One of them has the player in view when it is right on top of them, or within a block with no building in between. Out of everyone's view the
  // police only look for them: they come on more slowly, and when it has lasted long enough they give up. (Before the first of them has found the player at
  // all they are on their way to a call, at full speed, and it takes longer to be forgotten.)
  function sighted() {
    const far = AFOOT ? 55 : LINKS.me ? 170 : 95, close = AFOOT ? 12 : 22,      // (on the road between two towns there is nothing to get out of sight behind)
       see = (x, z) => { const dx = P.x - x, dz = P.z - z, d = Math.hypot(dx, dz); if (d < close) return true; if (d > far) return false; for (let s = 4; s < d - 3; s += 3) if (buildingAt(x + dx * s / d, z + dz * s / d)) return false; return true; };
    for (const c of TRAF.cars) if (c.ch && Math.abs(c.x - P.x) < far && Math.abs(c.z - P.z) < far && see(c.x, c.z)) return true; for (const o of COPS) if (see(o.p.x, o.p.z)) return true; return false;
  }
  const searching = () => met && lostT > 2.5, loseAfter = () => (met ? 8 + 3 * stars : 20 + 4 * stars) * (perk('radio') ? 0.67 : 1);
  function law(dt) {               // every step while there are stars: who is near, who joins, whether the player has got away or been caught
    let n = 0; near = 1e9; for (const c of TRAF.cars) if (c.ch) { n++; const d = Math.hypot(c.x - P.x, c.z - P.z); if (d < near) near = d; } for (const o of COPS) near = Math.min(near, dist(o.p.x, o.p.z, P.x, P.z));
    if ((sightT -= dt) <= 0) { sightT = 0.2; ground = sighted(); } HEAVY.update(dt, stars, met, ground); inSight = ground || HEAVY.sees();   // (seen from the street, or from the air: 86_heat.js, which also blocks the road ahead when the stars run high)
    if (inSight) { lostT = 0; chaseT += dt; seenT += dt; met = true; } else lostT += dt;
    TRAF.chase.heat = HEAT[stars] * (searching() ? 0.6 : 1); TRAF.chase.cap = COP_TOP[stars];
    if (WAYS.next(pend, dt) && !came++) { say('They are on the road behind you', 1.6, true); chime([330, 247]); }   // (those that were still in the last town when the player left it come up the road one by one, as in a Pursuit)
    const ez = SIDE.ease();    // (hired help, on a job of the player's own: one car fewer, and the rest slower to join)
    if (!AFOOT && n) {             // Nora's crews, at work behind the player on the way out of town: asked for over the phone (nobody follows, on the ground or in the air, and it is a while before anybody in the next town is sent. Out of sight until then, and nobody is), or as she does it for her friends (one of them still gets by)
      if (S().ph.gate) { if (WAYS.seal(0)) { delete S().ph.gate; joinT = 6; HEAVY.call(); say('Nora’s crews shut the road behind you', 2.4); chime([523, 659]); } } else if (n > 1 && perk('pass') && WAYS.seal(1)) say('Nora’s crews have closed the road', 1.8);
    }
    if (n + pend.length < NEED[stars] - (ez ? ez.fewer : 0) && lostT < 5 && !WAYS.cut() && (joinT -= dt) <= 0) { police(n === 0); joinT = (n === 0 ? 1.2 : Math.max(2.5, 7.5 - stars)) + (ez ? ez.slow : 0); }
    if (lostT > loseAfter()) { evaded(); return; }
    if (chaseT > 30 + 15 * stars && stars < 5) { chaseT = 0; crime(stars + 1, 'They want you badly now'); }   // (the longer they have the player in view, the more of them come)
    if (window.TEST && TEST.chGod) pin = 0;
    else if (!AFOOT) {             // in a car: caught when one of them has it pinned, up against it and all but standing still, for a few seconds in all (fewer the more stars there are)
      const w = hero.hb.w, l = hero.hb.l, sn = Math.sin(P.h), cs = Math.cos(P.h), slow = Math.hypot(P.v, P.kl) < 3; let touch = false;
      for (const o of DYN) { if (!o.car || !o.car.ch) continue; const q = clamp((o.x - P.x) * sn + (o.z - P.z) * cs, -0.62 * l, 0.62 * l); if (Math.hypot(o.x - P.x - sn * q, o.z - P.z - cs * q) < o.r + w + 0.45) { touch = true; break; } }
      pin = touch && slow ? pin + dt : Math.max(0, pin - dt * 0.6); if (pin > PIN_S[stars]) { busted(); return; }
    } else { pin = 0; downT = ME.down && near < 10 ? downT + dt : 0; if (downT > 1.3) { busted(); return; } }   // on foot: an officer's hand on them (officers), or knocked down with the police standing over them
    SIREN.set(near < 300 ? Math.round((0.016 + 0.1 * Math.pow(1 - near / 300, 2)) * 200) / 200 : 0, near < 38);
    const hk = Math.round(clamp(1 - (near - 6) / 30, 0, 1) * 20) / 20; if (hk !== heatK) { heatK = hk; el.heat.style.opacity = hk * 0.8; }
  }
  // ---- what counts as a crime when it is seen. (The car's own hooks, 60_car.js; each passes on to whoever had the hook before)
  function felled() { if (stars && near < 12) downT = 0.4; }                         // knocked off their feet
  const strike1 = onStrike; onStrike = (speed, car, blow) => {                      // the player's car has run into a car of the traffic
    if (roam() && !AFOOT) {
      if (VAN && car === VAN.c) vanHit(speed, blow);
      else if (car.cop && blow) { ramN++; crime(Math.max(stars, Math.min(4, Math.max(2, stars + (ramN % 4 === 0 ? 1 : 0)))), 'You hit a police car'); }
      else if (blow && speed > 5 && (copNear(60) || rnd() < 0.2)) crime(1, 'Hit and run');
    }
    if (strike1) strike1(speed, car, blow);
  };
  const fell1 = onFell; onFell = b => { if (roam() && !AFOOT && copNear(60)) crime(1, 'Wrecking the street'); if (fell1) fell1(b); };
  const crash1 = onCrash; onCrash = (kind, power, dist0, px, pz, vx, vz) => {
    if (roam() && !AFOOT && dist0 === 0) {
      if (kind === 'ped') { crime(Math.min(3, Math.max(1, stars + 1)), 'You ran someone down'); trust('Diaz', -1); trust('Vince', -1); }
      else if (kind !== 'brush' && power > 2.4 && !(window.TEST && TEST.misGod)) { CUR.cond = Math.max(0, CUR.cond - clamp((power - 2.4) * 0.011, 0.004, 0.15) * (CUR.own ? hero.tune.ak : 1)); if (CUR.cond <= 0 && !STREET.hold) { STREET.hold = true; say('Wrecked', 1.8, true); hint('This one is finished. Get out (F) and find another'); } }
    }
    if (crash1) crash1(kind, power, dist0, px, pz, vx, vz);
  };

  // =====================================================================================
  // What is in reach, and doing it. F is for cars; E is for everything else
  // =====================================================================================
  function look() {
    N.car = null; N.act = null; const L = LAY[TOWN.id]; if (!L || ME.down || ME.act) return; const x = P.x, z = P.z, at = (q, r) => !!q && Math.abs(q.x - x) < r && Math.abs(q.z - z) < r && Math.hypot(q.x - x, q.z - z) < r;
    if (AFOOT) {
      let bd = 2.45, pick = null;
      if (CAR && !nocar) { const d = rodDist(x, z, CAR.x, CAR.z, CAR.h, 1.5); if (d < bd) { bd = d; pick = { k: 'mine' }; } }
      if (SPARE) { const d = rodDist(x, z, SPARE.x, SPARE.z, SPARE.h, 1.5); if (d < bd) { bd = d; pick = { k: 'spare' }; } }
      if (pick && bd < 1.95) bd = 0;                    // at the door of a car they left standing, that is the car F means, whatever has pulled up alongside
      const gx = Math.floor(x / 6), gz = Math.floor(z / 6);
      for (let i = gx - 1; i <= gx + 1; i++) for (let k = gz - 1; k <= gz + 1; k++) { const l = OGRID.get(i + ',' + k); if (l) for (const o of l) if (o.pk && !o.pk.out) { const d = rodDist(x, z, o.pk.x, o.pk.z, o.pk.h * D2R, 1.5); if (d < bd) { bd = d; pick = { k: 'pk', pk: o.pk }; } } }
      for (const c of TRAF.cars) { if (Math.abs(c.x - x) > 7 || Math.abs(c.z - z) > 7 || c.kn === 1 || c.v > 4.5 || (VAN && c === VAN.c)) continue; const d = rodDist(x, z, c.x, c.z, c.h, 1.5); if (d < bd) { bd = d; pick = { k: 'traf', c }; } }
      for (const c of TRAF.loose) { if (Math.abs(c.x - x) > 7 || Math.abs(c.z - z) > 7 || c.kn === 1) continue; const d = rodDist(x, z, c.x, c.z, c.h, 1.5); if (d < bd) { bd = d; pick = { k: 'traf', c }; } }
      N.car = pick;
      const jb = [L.meet, L.job, L.again].find(q => q && (at(q, 4.2) || (q.p && q.p.act === q.pa && dist(q.p.x, q.p.z, x, z) < 2.6)));
      if (jb) N.act = { k: jb.kind, q: jb };
      else if (at(L.home, 2.4)) N.act = { k: 'home', q: L.home };
      else if (L.top && at(L.top, 2.4)) N.act = { k: 'top', q: L.top };
      else { for (const f of L.fronts) if (at(f, 2.4)) N.act = { k: 'front', q: f }; if (!N.act) for (const a of L.atms) if (a.t <= clock && at(a, 1.9)) N.act = { k: 'atm', q: a }; }
      if (!N.act && at(L.spray, 3.4)) N.act = { k: 'spray', q: L.spray };
      if (!N.act && at(L.chop, 3.4)) N.act = { k: 'chop', q: L.chop };
      if (!N.act) { const q = SIDE.near(); if (q) N.act = { k: 'side', q }; }
      if (!N.act) { let bp = null, pd = 1.45; for (const p of PEDS.list) { if (p.act || p.kn || (p.picked || 0) > clock || Math.abs(p.x - x) > 2 || Math.abs(p.z - z) > 2) continue; const d = Math.hypot(p.x - x, p.z - z); if (d < pd) { pd = d; bp = p; } } if (bp) N.act = { k: 'ped', q: bp }; }
    } else if (Math.hypot(P.v, P.kl) < 3) {
      const jb = [L.meet, L.job, L.again].find(q => at(q, 4.6)); if (jb) N.act = { k: jb.kind, q: jb }; else if (at(L.spray, 4)) N.act = { k: 'spray', q: L.spray }; else if (at(L.chop, 4)) N.act = { k: 'chop', q: L.chop };
    }
    if (!AFOOT && !N.act) { const q = SIDE.near(); if (q) N.act = { k: 'side', q }; }
  }
  const sprayCost = () => leo(200 + 150 * stars), chopPrice = () => Math.round(CAR_PRICE[CUR.ti] * (0.3 + 0.7 * CUR.cond) * fenceK() * (1 + 0.05 * over('Vince')) / 10) * 10;
  function words(a) {              // what E would do, said in a few words -> [text, can it be done]
    const q = a.q; if (a.k === 'side') return SIDE.words(q);
    if (a.k === 'meet') return stars ? ['Lose the police first', false] : ['Talk to ' + SAGA.CAST[q.boss].name, true];
    if (a.k === 'job') return stars ? ['Lose the police before you take a job', false] : q.again ? [q.boss + ': ' + q.name + ' again · ' + '★'.repeat(MISSION.stars(MISSION.LIST[q.i].id)) + ' so far · pays ' + money(JOB_PAY(q.i) * 0.2), true] : ['Talk to ' + q.boss + ': ' + q.name + ' · up to ' + money(JOB_PAY(q.i)), true];
    if (a.k === 'atm') return ['Open the cash machine', true];
    if (a.k === 'ped') return ['Lift a wallet', true];
    if (a.k === 'home') return !owned(q.id) ? ['Buy the ' + q.name + ' · ' + money(q.cost), true] : S().cars.length || keepable(q) ? ['Home: your garage', true] : (!CUR.own || nocar || !CAR || dist(CAR.x, CAR.z, q.cx, q.cz) > 45) ? ['Have your own car brought round', true] : ['Home: ' + q.name + '. Your game is saved here', false];
    if (a.k === 'front') return !owned(q.id) ? ['Buy the ' + q.name + ' · ' + money(q.cost) + ' · pays ' + money(rateOf(q)) + ' a minute', true] : shutNow(q) ? ['The ' + q.name + ' is shut. Voss’s people are outside: ram their cars off it', false] : ['The ' + q.name + ': ' + (due(q) >= 1 ? money(due(q)) + ' in the till, and ' : '') + 'ways to make it earn more', true];
    if (a.k === 'top') { const b = beat(); return owned('top') ? ['The Penthouse is yours', false] : b && b.kind !== 'top' ? ['The Penthouse is not for sale to you yet. See the story through', false] : ['Buy ' + q.name + ' · ' + money(topCost()), true]; }
    if (a.k === 'spray') return !stars ? ['Leo’s garage: engines, cars, parts and paint', true] : AFOOT ? ['Leo cannot make them forget you without a car to paint', false] : SIDE.door() ? ['Leo has the door open: in, and they have lost you', true] : inSight || copNear(30) ? ['Not with the police watching', false] : ['New paint, repairs and a clean record · ' + money(sprayCost()), true];
    if (a.k === 'chop') return stars ? ['Lose the police first', false] : AFOOT || CUR.own ? ['Bring a car that is not yours, and they will buy it', false] : CUR.cop ? ['Nobody will touch a police car', false] : CUR.lent ? ['That one is not yours to sell', false] : ['Sell this car · ' + money(chopPrice()), true];   // (a car to sell is one that is not the player's own)
    return ['', false];
  }
  function carWords(c) { return c.k === 'mine' ? (CUR.own ? 'Get into your car' : 'Get back in') : c.k === 'spare' ? (SPARE.own ? 'Get into your own car' : 'Get into this car') : c.k === 'pk' ? 'Break into this car' : c.c.cop ? 'Take the police car' : c.c.pk ? 'Take this car' : 'Pull the driver out'; }
  function ask() {                 // the prompts at the foot of the screen
    let h = '';
    if (ME.act) h = '<p>' + esc(ME.act.text) + '<span class="do"><i id="cyDo"></i></span></p>';
    else if (roam() && !ME.down) {
      if (N.car) h += '<p><kbd>F</kbd>' + esc(carWords(N.car)) + '</p>'; else if (!AFOOT && Math.hypot(P.v, P.kl) < 0.6 && (CUR.cond <= 0 || N.act)) h += '<p><kbd>F</kbd>Get out</p>';
      if (N.act) { const w = words(N.act); h += '<p' + (w[1] ? '' : ' class="no"') + '>' + (w[1] ? '<kbd>E</kbd>' : '') + esc(w[0]) + '</p>'; }
    }
    if (h !== shown.ask) { el.ask.innerHTML = h; shown.ask = h; } if (ME.act) { const b = document.getElementById('cyDo'); if (b) b.style.width = Math.round(clamp(ME.act.t / ME.act.T, 0, 1) * 100) + '%'; }
  }
  const act = (text, T, done, keep, tick) => { ME.act = { text, T, t: 0, done, keep, tick }; ME.v = 0; };   // something that takes a moment, standing still (keep: still worth finishing? asked each step; tick: done each step meanwhile)
  function enterCar(c) {
    if (c.k === 'mine') getIn(); else if (c.k === 'spare') useSpare();
    else if (c.k === 'pk') { const pk = c.pk; act('Breaking in', 1.5, () => { const L = TRAF.takePk(pk); if (L) drive(L, 'pk'); }, () => !pk.out); }
    else {
      const k = c.c, cop = !!k.cop, was = !!k.pk, L = TRAF.take(k); if (!L) return;
      if (!was && !cop) { const p = PEDS.cast({ x: L.x - Math.cos(L.h) * 1.4, z: L.z + Math.sin(L.h) * 1.4, h: L.h + Math.PI, look: LOOKS[Math.floor(rnd() * LOOKS.length)], sp: 4.4 }); if (p) { p.act.gnd = true; const a = L.h + Math.PI + (rnd() - 0.5); p.act.to = [L.x + Math.sin(a) * 34 - Math.cos(L.h) * 6, L.z + Math.cos(a) * 34 + Math.sin(L.h) * 6]; p.act.then = q => PEDS.uncast(q); later(9, () => { if (p.act.on && !p.act.pup) PEDS.uncast(p); }); } }   // whoever was driving it is out on the street, and off
      for (let i = COPS.length - 1; i >= 0; i--) if (COPS[i].c === k) COPS[i].c = null;
      drive(L, was ? 'pk' : 'jack');
    }
  }
  function doAct(a) {
    const q = a.q, s = S(), w = words(a); if (!w[1]) { if (w[0]) hint(w[0]); return; }
    if (a.k === 'meet') talkOpen(q.b, 'world');
    else if (a.k === 'side') SIDE.act(q);
    else if (a.k === 'job') startJob(q.i, q.again);
    else if (a.k === 'atm') act('Opening the cash machine', 3.4, () => { q.t = clock + 300; s.st.atms++; bump('atms'); dress(); pay((240 + Math.floor(rnd() * 27) * 10) * fenceK(), 'Cash machine'); const n = Math.min(3, Math.max(1, stars + 1)); later(1.4, () => crime(n, 'The alarm went off'), true); });
    else if (a.k === 'ped') act('Lifting a wallet', 0.75, () => {
      if (q.kn || Math.hypot(q.x - P.x, q.z - P.z) > 2.2) { hint('They got away from you'); return; } q.picked = clock + 300; s.st.pockets++; bump('pockets'); pay((15 + Math.floor(rnd() * 14) * 5) * fenceK(), 'Wallet');
      if (rnd() < 0.4) { const sp0 = q.sp; q.sp = 3.3; later(7, () => { q.sp = sp0; }); hint('They felt that'); const seen = copNear(70); if (seen || rnd() < 0.55) later(seen ? 0.6 : 3.5, () => crime(1, 'Reported: a pickpocket'), true); }
    }, null, (() => { const ox = P.x - q.x, oz = P.z - q.z; return () => { const x = q.x + ox, z = q.z + oz; if (!q.kn && footFree(x, z)) { P.x = x; P.z = z; } }; })());   // (the hand stays with them while they walk on)
    else if (a.k === 'home') { if (!owned(q.id)) { if (spend(q.cost, q.name)) { s.own[q.id] = 1; dress(); say('Yours', 1.8); chime([523, 659, 784]); STORE.save(); } } else if (s.cars.length || keepable(q)) garageOpen(null, 0, q); else { fetchOwn(); hint('Your car is at the curb'); chime([523, 659]); STORE.save(); } }
    else if (a.k === 'front') { if (!owned(q.id)) { if (spend(q.cost, q.name)) { s.own[q.id] = 1; s.due[q.id] = s.played; dress(); say('Yours', 1.8); chime([523, 659, 784]); STORE.save(); } } else bizOpen(q); }
    else if (a.k === 'top') { if (spend(topCost(), q.name)) { s.own.top = 1; dress(); STORE.save(); chime([523, 659, 784, 1047]); todo = { t: 1.2, f: () => card('top') }; } }
    else if (a.k === 'spray') { if (!stars) { shopOpen('world'); return; } const cost = SIDE.door() ? 0 : sprayCost(); if (cost && !spend(cost, 'Leo’s garage')) return; fadeTo(() => {   // (the police forget a car that comes out another color. The player's own keeps its paint: it is the plates that Leo changes)
      CUR.cond = 1; CUR.hot = 0; STREET.hold = false; if (!CUR.own && !CUR.cop) { let c; do { c = CAR_COLORS[Math.floor(rnd() * CAR_COLORS.length)]; } while (c === CUR.ride.color); CUR.ride.color = c; paintLike(hero.paintMat, CUR.ride); }
      const n = stars; standDown(); stars = 0; say('Clean', 1.8); bump('lose', n); chime([659, 784, 1047]); }); }
    else if (a.k === 'chop') { const v = chopPrice(); fadeTo(() => { const at = beside(P.x, P.z, P.h, hero.hb.w), h = P.h; hero.root.visible = false; hero.lights(0); nocar = true; CAR = null; STREET.hold = false; toFoot(at[0], at[1], h); s.st.sold++; bump('sold'); trust('Vince', 1); pay(v, 'Car sold'); }); }
  }
  function collect(f) { const d = due(f); if (d < 1) return; S().due[f.id] = S().played; pay(d, f.name); }

  // =====================================================================================
  // Cards: the first word, what being caught has cost, and the last word
  // =====================================================================================
  function card(kind, o) {
    cut = { kind, o }; const s = S(), list = []; el.card.classList.toggle('bad', kind === 'busted');
    if (kind === 'intro') {
      el.cK.textContent = 'Grand Thief Auto VII · Kirkland, Redmond, Bellevue'; el.cT.textContent = 'Nobody, with a car'; el.cGoT.textContent = 'Hit the streets';
      el.cQ.textContent = 'Your brother Teo is missing, and you are here to find out why. All you have of his is this hatchback and his old room on Lake Ave W. The people he worked for will not tell a stranger anything, so work for them too. Start with Maya: she has a delivery for you.';
      list.push('It is one story, in ten chapters: jobs from whoever is standing at a pink letter on the map, a word with someone who wants to see you, and things to do on the streets in between. After each one the story map comes back up to show how far you have got and what is next. J brings it up any time, and G points the arrows at the next thing.',
        'F gets you out of the car, and into any other: your own, a parked one, or one stopped in the traffic. On foot, Shift runs.', 'E does whatever the prompt at the foot of the screen says: talk to someone with a job, lift a wallet, open a cash machine, buy a place.',
        'What is seen brings the police, one star at a time. Put a building between you and them until the stars go out, or drive in at Leo’s garage (P on the map) unseen.',
        'Money is what moves you up. Leo’s garage sells engines, other cars and parts, more of them with every chapter: the jobs are driven in your own car, the later ones want more engine than you start with, and the police only get faster. It also buys the places marked $, which pay you while you play, a door of your own in each town, and people: what they know, what they can do for you, and now and then their silence. Some of what the story asks for has a price on it.');
    } else if (kind === 'busted') {
      el.cK.textContent = 'Wanted, ' + o.n + (o.n === 1 ? ' star' : ' stars'); el.cT.textContent = 'Busted'; el.cGoT.textContent = 'Walk out';
      el.cQ.textContent = (o.call ? 'The lawyer Ines keeps on call had you out before the ink was dry. No bail, and nothing goes to the pound. That was the one call: ring her again for the next.' : o.free ? (perk('lawyer') ? 'Ines had you out before the ink was dry. No bail, and nothing goes to the pound.' : 'The sergeant’s name still opens that door. No bail, and nothing goes to the pound.') : o.bail ? 'Bail came to ' + money(o.bail) + '.' : 'They found nothing in your pockets worth keeping.') + (o.lost ? ' The car you were in has gone to the pound.' : '');
      list.push('You are let out at your own door, with your own car at the curb.', 'Next time: break their line of sight and stay out of it, or get to Leo’s garage before they box you in. A faster engine leaves more of them behind.');
    } else {
      el.cK.textContent = 'Grand Thief Auto VII'; el.cT.textContent = 'It is all yours'; el.cGoT.textContent = 'Carry on';
      el.cQ.textContent = 'From a room on Lake Ave W to the top floor in Bellevue. There is nobody left on this side of the lake to ask who you are.';
      list.push(money(s.earned) + ' earned in ' + Math.max(1, Math.round(s.played / 60)) + ' minutes on the street.', s.st.cars + ' cars taken, ' + s.st.sold + ' sold, ' + s.st.atms + ' cash machines opened, ' + s.st.pockets + ' wallets lifted.', 'Lost the police ' + s.st.evaded + ' times and was caught ' + s.st.busted + '. Most stars at once: ' + s.st.top + '.', 'The streets stay open: there are still jobs, packages and takings to collect.');
    }
    el.cL.textContent = ''; for (const t of list) { const li = document.createElement('li'); li.textContent = t; el.cL.appendChild(li); }
    el.card.scrollTop = 0; el.card.classList.add('show'); document.body.classList.add('citied'); document.body.classList.remove('cine'); el.msg.classList.remove('show'); el.cGo.focus({ preventScroll: true });
  }
  function cardGo() {
    if (!cut) return; audioKick(); const k = cut.kind; cut = null; if (k === 'busted') respawn(); if (k === 'intro') { S().seen = 1; STORE.save(); }
    el.card.classList.remove('show'); document.body.classList.remove('citied', 'cine'); sub = 'roam'; keys.hand = false; for (const q in shown) delete shown[q];
  }
  function cardKey(e) {            // the keys while a card is up, or on its way (or the story map is): Enter, Space or Esc go on
    if (e.repeat) return; const enter = e.code === 'Enter' || e.code === 'NumpadEnter' || e.code === 'Space'; if (!enter && e.code !== 'Escape') return;
    if (cut) { if (enter && e.target && e.target.tagName === 'BUTTON') return; cardGo(); } else if (todo) todo.t = 0; else if (sub === 'wrap') wrapT = Math.min(wrapT, 0); e.preventDefault();
  }
  el.cGo.addEventListener('click', cardGo);

  // =====================================================================================
  // Coming and going: into the Eastside and out of it, from town to town, and to a job and back
  // =====================================================================================
  let moving = false, jobOn = false;
  function show(yes, id = TOWN.id) {   // a town's things into its streets, or out of them: the group, and what of it is solid
    const g = GRP[id]; if (!g) return; g.G.visible = yes; if (yes === g.shownIn) return; g.shownIn = yes; const X = TOWNS[id].x; for (const a of LAY[id].atms) { if (yes) X.ogAdd(a.ob); else X.ogDrop(a.ob); }
  }
  function clearCars() {           // nothing of the player's left standing anywhere: they are in their own car, wherever P is
    offFoot(); if (CAR) { unpark(CAR); CAR = null; } dropSpareQuiet(); heroDress(null); hero.root.visible = true; rehook(hero); nocar = false; CUR = { own: true, ride: null, cond: 1, hot: 0, cop: false, ti: 0 }; STREET.hold = false;
  }
  function travel(id) { moving = true; show(false); NAV.close(); BIGMAP.close(); useTown(id); moving = false; build(); show(true); dress(); S().town = id; WAYS.bars(true); }
  function respawn() {             // let out at the player's own door in this town (or the nearest town they have one in), their own car at the curb
    standDown(); stars = 0; vanOff(); clearCars(); let id = TOWN.id; if (!owned('home_' + id)) id = ['kirkland', 'redmond', 'bellevue'].find(t => TOWN_DATA[t] && owned('home_' + t)) || 'kirkland'; if (id !== TOWN.id) travel(id);
    const h = LAY[TOWN.id].home, hr = h.ch * D2R; TRAF.clear(h.cx, h.cz, 12); seat(h.cx, h.cz, hr); CAR = park(h.cx, h.cz, hr); hero.lights(0); toFoot(h.x, h.z, Math.atan2(h.cx - h.x, h.cz - h.z)); camInit = false; TRAF.chase.hold = false;
  }
  function begin() {               // onto the streets (the screen is black)
    if (MODE !== 'drive') return; if (HUNT.on()) HUNT.quit(); if (CHASE.on()) CHASE.quit(); if (MISSION.on()) MISSION.quit(); PATROL = true;
    carry(); const s = S(); on = true; sub = 'roam'; fading = false; LV = null; lvT = 0; SIDE.plug(LEND); HEAVY.plug(LEND); leftBail = 0; beatI = -2; told = false; roadsOpen = null; roadT = 0; jobAgain = false; wrapT = 0; clock = 0; stars = 0; lostT = chaseT = joinT = pin = 0; gps = -1; cut = null; todo = null; LATER.length = 0; ME.act = null; VAN = null; vanT = 35; pend = [];
    const id = TOWN_DATA[s.town] && open(s.town) ? s.town : 'kirkland'; if (id !== TOWN.id) { moving = true; NAV.close(); BIGMAP.close(); useTown(id); moving = false; }
    build(); for (const k in LAY) for (const a of LAY[k].atms) a.t = 0; for (const k in GRP) show(false, k); show(true); dress();
    const h = LAY[id].home, at = s.pos && s.pos.length === 3 && onRoad(s.pos[0], s.pos[1]) ? s.pos : [h.cx, h.cz, h.ch];
    CAR = null; SPARE = null; ME.hero = null; AFOOT = false; clearCars();
    if (!GAR) GAR = Object.assign({}, RIDE, { engine: RIDE.engine || null, kit: Object.assign({}, RIDE.kit), ups: null }); setRide(myRide());   // (this game has a car of its own: the one the garage picked waits for the other games)
    seat(at[0], at[1], at[2] * D2R); TRAF.clear(P.x, P.z, 12); camInit = false; NAV.clear(); NAV.hush(false);
    if (LINKS.me && barred(LINKS.me.q)) WAYS.toTown(); WAYS.bars(true); document.body.classList.add('city'); $('bHome').firstChild.textContent = 'Save and leave'; for (const k in shown) delete shown[k]; hud(); homeText(); toggleHelp(false);   // (the keys are on H: the list is a long one)
    if (!s.seen && !(window.TEST && TEST.cityQuiet)) { sub = 'intro'; card('intro'); }
  }
  function ready(id) { const was = TOWN.id; if (noTown(id) || (LAY[id] && GRP[id])) return; if (id !== was) useTown(id); build(); if (id !== was) useTown(was); }      // everything the Eastside puts in a town, made before anybody goes there (behind the loading screen, 89_ready.js: with nothing going on in the street yet)
  function enter() { audioKick(); fadeTo(() => { HOME.toDrive(); begin(); }); }
  function leave() {               // out of the Eastside: what is worth keeping is written down, and the street is left as any other game expects to find it
    if (!on) return; const s = S(); let pos = null; leftBail = 0; if (PH.open) phShut(); SIDE.stop('left'); if (sub === 'roam' && stars && met && !cleared()) { if (s.ph.law) delete s.ph.law; else { leftBail = bailOf(s.cash); s.cash -= leftBail; } }   // (walking away from a chase costs what being caught costs)
    if (sub === 'roam' && !stars) { if (!AFOOT && CUR.own) pos = [P.x, P.z, P.h / D2R]; else if (AFOOT && CAR && CUR.own && !nocar) pos = [CAR.x, CAR.z, CAR.h / D2R]; }
    if (pos && !onRoad(pos[0], pos[1])) pos = null; s.pos = pos ? pos.map(v => +v.toFixed(1)) : null; s.town = TOWN.id;
    standDown(); stars = 0; vanOff(); clearCars(); if (GAR) { setRide(GAR); GAR = null; } for (const id in LAY) if (TOWNS[id]) unstand(id, TOWNS[id].x); const h = LAY[TOWN.id] ? LAY[TOWN.id].home : null, at = pos || (h ? [h.cx, h.cz, h.ch] : [START.x, START.z, START.h]); seat(at[0], at[1], at[2] * D2R);
    for (const id in GRP) show(false, id); on = false; sub = 'off'; fading = false; cut = null; todo = null; LATER.length = 0; if (SM.open) smHide(); if (SH.open) { SH.open = false; SH.cb = null; SH.el.classList.remove('show'); } if (TK.open) { TK.open = false; TK.b = null; TK.el.classList.remove('show'); document.body.classList.remove('cine'); } if (FK.open) { FK.open = false; FK.el.classList.remove('show'); } if (SG.open) { SG.open = false; SG.el.classList.remove('show'); } RES = null; el.card.classList.remove('show'); el.msg.classList.remove('show'); el.heat.style.opacity = 0; el.pops.textContent = '';
    WAYS.bars(true); document.body.classList.remove('city', 'citied', 'afoot'); NAV.clear(); keys.hand = false; $('bHome').firstChild.textContent = 'Home'; STORE.save(); homeText();
  }
  // Half way to the next town (88_roads.js). What the player has left standing in the last one is gone, but for what stands beside the road; the police who are on the road by then are
  // after them still, and the nearest of the others come up it behind the car, as in a Pursuit. (By train, with no over, nobody comes after them.)
  TOWN_HOOKS.push((town, was, over) => {
    if (!on || moving || sub === 'job') return; const led = ahead && sub === 'roam', held = sub === 'busted';      // (held: caught, and the car still sliding)
    SIDE.stop('town', over); if (!over) HEAVY.stop('town'); show(false, was.id); if (SPARE) { const c = SPARE; for (const o of c.ob) was.x.ogDrop(o); const i = was.x.TRAF.blocks.indexOf(c.b); if (i >= 0) was.x.TRAF.blocks.splice(i, 1); if (over && (l => l && l.q === over.q)(LINKS.on([over.q], c.x, c.z, 2))) { Object.assign(c, park(c.x + over.dx, c.z + over.dz, c.h)); c.car.root.position.x += over.dx; c.car.root.position.z += over.dz; world.add(c.car.root); } else { dropHero(c.car); SPARE = null; } }
    for (const o of COPS.splice(0)) {      // (an officer who is out of his car just there, after somebody who has only this moment got into one, comes over as well)
      const p = o.p, at = [p.x, p.z, p.h]; was.x.PEDS.uncast(p); if (!over || !stars || !LINKS.on([over.q], at[0], at[1], 4)) continue;
      const n = PEDS.cast({ x: at[0] + over.dx, z: at[1] + over.dz, h: at[2], look: LOOK_COP, sc: 1.05, sp: 5.5 }); if (n) { n.act.gnd = true; COPS.push({ p: n, c: null, from: over.cars.find(a => a.was === o.c) || null, back: o.back }); }
    }
    unstand(was.id, was.x); if (VAN) { was.x.TRAF.keep(VAN.c, false); vanGone(); }
    if (stars && !held && over && over.shut === undefined && (S().ph.gate || perk('pass'))) {      // (what was asked of Nora, or what she does for her friends, if there was no chance for the truck on the way)
      const n = was.x.TRAF.chase.n + pend.length + over.cars.filter(c => c.ch).length;
      if (S().ph.gate) { if (n) { WAYS.shed(over, 0); delete S().ph.gate; HEAVY.call(); say('Nora’s crews shut the road behind you', 2.4); } } else if (n > 1) { WAYS.shed(over, 1); say('Nora’s crews have closed the road', 1.8); }
    }
    if (held) { pend = []; was.x.TRAF.calm(); TRAF.ground.make(); TRAF.chase.hold = true; }
    else if (stars) { pend = WAYS.tail(pend, Math.min(perk('pass') ? 1 : 4, stars + 1), was, over); TRAF.ground.make(); TRAF.chase.hold = false; TRAF.chase.heat = HEAT[stars]; TRAF.chase.cap = COP_TOP[stars]; was.x.TRAF.chase.cap = 0; } else { pend = []; was.x.TRAF.calm(); } came = 0; if (!over) lostT = 0; else if (over.shut === 0) joinT = 6;
    build(); show(true); if (over) HEAVY.cross(over); dress(); S().town = town.id; gps = -1; ahead = false; saveSoon(); if (led) { const t = storyGoal(); if (t) { gps = 0; arrows(t); } }      // (the arrows that led to this town go on to where they were for)
  });
  // ---- the story's jobs, taken on the street (86_mission.js). The Eastside steps aside while one is played, and is there again when it is over
  function startJob(i, again) { if (!roam()) return; SIDE.stop('job'); sub = 'job'; jobOn = false; jobAgain = !!again; ME.act = null; fadeTo(() => { standDown(); stars = 0; vanOff(); clearCars(); seat(P.x, P.z, P.h); unstand(TOWN.id, TOWNS[TOWN.id].x); show(false); document.body.classList.remove('city', 'afoot'); el.msg.classList.remove('show'); MISSION.begin(i, true); }); }
  function jobLost(id) {           // from 86_mission.js: the job in hand has gone wrong (or was walked away from with its clock running). Money that was riding on it is gone -> what its card says of that, or ''
    if (!on) return ''; const f = F(), amt = id === 'slip' && !MISSION.stars(id) ? STAKE[f.marco] : 0; if (!amt) return ''; f.marco = 'lost'; STORE.save(); return 'Marco keeps the ' + money(amt) + ' that was on the hood.';
  }
  function jobOver() {             // (asked by the job when its card is done with, or when it is left: back to the streets, where the car is)
    if (!on || sub !== 'job') return false; const q = MISSION.state(), gone = q.state === 'run' ? jobLost(q.id) : ''; fadeTo(() => { MISSION.quit(); resume(); if (gone) toast(gone, '#39424e', 6); }); return true;
  }
  function resume() {
    sub = 'roam'; jobOn = false; if (jobAgain) { S().rep++; jobAgain = false; } build(); for (const id in GRP) show(false, id); show(true); dress(); CAR = null; SPARE = null; nocar = false; CUR = { own: true, ride: null, cond: 1, hot: 0, cop: false, ti: 0 }; hero.root.visible = true; STREET.hold = false; keys.hand = false;
    if (LINKS.me && barred(LINKS.me.q)) WAYS.toTown(); WAYS.bars(true);      // (the job had the use of a road that is closed again now: the car is put back where the streets begin)
    document.body.classList.add('city'); S().town = TOWN.id; camInit = false; gps = -1; vanT = 40; for (const k in shown) delete shown[k]; $('bHome').firstChild.textContent = 'Save and leave'; saveSoon();
  }
  let lastCut = 0;                 // what Nora took of the job just paid
  function jobPay(i, n, first) {   // a job has been passed with n stars: what it pays (a fifth of that for one done before)
    const m = MISSION.LIST[i], s = S(), f = s.flags; let amt = Math.round(JOB_PAY(i) * STAR_PAY[n] * (first ? 1 : 0.2) / 10) * 10; lastCut = 0;
    if (first && m.id === 'sweep' && f.bail === 'favor') amt = 0;               // (the night's work owed to the sergeant)
    if (first && m.id === 'slip' && STAKE[f.marco]) amt += 2 * STAKE[f.marco];   // (what was put on the hood, and Marco's to match it)
    if (s.lien > 0 && amt > 0) { lastCut = Math.min(s.lien, Math.round(amt / 20) * 10); s.lien -= lastCut; amt -= lastCut; }   // (the road to Redmond, opened on account: half of each job until Nora has had what she asked)
    s.cash += amt; s.earned += amt; s.st.jobs++; STORE.save(); return amt;
  }
  // ---- the roads out of town (88_roads.js): one that leads to a town the story has not got to yet is closed, but for a job that goes there
  const barred = q => noTown(q.to) || (on && !open(q.to) && !MISSION.leads(q));      // (noTown: one that could not be built, 74_towns.js)
  const shutText = q => 'The road to ' + TOWN_INFO[q.to].name + (noTown(q.to) ? ' is closed today' : ' is closed for roadworks. The story opens it ' + opensIn(q.to));

  // =====================================================================================
  // The cash courier: one car in the town at a time carries money. Ram it open and bags fall out of it, to be picked up; that is worth three stars
  // =====================================================================================
  let vanT = 35;
  function vanGone() { if (!VAN) return; if (VAN.tag.parent) VAN.tag.parent.remove(VAN.tag); for (const b of VAN.bags) if (b.m.parent) b.m.parent.remove(b.m); VAN = null; vanT = 150; }
  function vanOff() { if (VAN && TRAF.cars.indexOf(VAN.c) >= 0) { TRAF.keep(VAN.c, false); VAN.c.halt = 0; } vanGone(); vanT = 35; }
  function vanHit(speed, blow) {
    const V = VAN; if (!V || V.open || !blow || speed < 3) return; V.hp -= speed; crime(3, 'You hit the cash courier');
    if (V.hp > 0) { hint('The courier is holding together. Hit it again'); return; }
    V.open = true; V.t = 45; const c = V.c, G = GRP[TOWN.id].G, n = 4 + Math.floor(rnd() * 2); c.halt = 60; S().st.vans++; bump('vans'); say('It is open', 1.6); chime([784, 988, 1175]);
    for (let i = 0; i < n; i++) { const a = c.h + Math.PI + (rnd() - 0.5) * 2.6, d = 5 + rnd() * 6, m = MARKS.bag(); let x = c.x + Math.sin(a) * d, z = c.z + Math.cos(a) * d; if (!onGroundS(x, z)) { x = c.x; z = c.z; } m.position.set(x, (onRoad(x, z) ? 0 : CURB) + 0.2 + LINKS.y(x, z), z); m.rotation.y = rnd() * 3; G.add(m); V.bags.push({ x, z, m, pay: 400 + Math.floor(rnd() * 6) * 100 }); }
  }
  function vanTick(dt) {
    if (!VAN) {
      if ((vanT -= dt) > 0) return; vanT = 12; const far = c => Math.hypot(c.x - P.x, c.z - P.z), pool = TRAF.cars.filter(c => !c.cop && !c.ch && !c.kn && !c.free && !c.keep && c.halt <= 0 && TRAF.keeps(c) && far(c) > 110 && onGround(c.x, c.z) && TRAF.unseen(c)); if (!pool.length) return;   // (a car that is in town already: one still on its way in down a long road would be a $ nobody could find for a minute)
      const c = pool.find(q => q.ti === 1) || pool[0], tag = MARKS.sprite(badge('$', COLORS.van), 1.7); tag.position.set(0, 3.4, 0); c.g.add(tag); TRAF.keep(c, true);
      VAN = { c, hp: 20, open: false, t: 0, bags: [], tag }; hint('A cash courier is out ($ on the map). Ram it open'); return;
    }
    const V = VAN; if (TRAF.cars.indexOf(V.c) < 0) { vanGone(); return; }
    if (V.open) {
      V.c.halt = Math.max(V.c.halt, 1); V.t -= dt; const r = AFOOT ? 1.6 : 2.8;
      for (let i = V.bags.length - 1; i >= 0; i--) { const b = V.bags[i]; b.m.rotation.y += dt * 2; if (Math.abs(b.x - P.x) < r && Math.abs(b.z - P.z) < r && Math.hypot(b.x - P.x, b.z - P.z) < r) { b.m.parent.remove(b.m); V.bags.splice(i, 1); pay(b.pay * fenceK(), 'Courier bag'); } }
      if (!V.bags.length || V.t <= 0) { TRAF.keep(V.c, false); V.c.halt = 0; vanGone(); }
    }
  }

  // =====================================================================================
  // Each step: packages, takings, a car that is known to be stolen, and the look of things
  // =====================================================================================
  let hotT = 0, dressT = 0, bobT = 0;
  function things(dt) {
    const L = LAY[TOWN.id], g = GRP[TOWN.id], s = S(); if (!L || !g) return; const x = P.x, z = P.z, r = AFOOT ? 1.6 : 2.7, got = s.packs[L.id] || 0;
    for (const p of L.packs) { if (got >> p.i & 1) continue; p.mesh.rotation.y += dt * 1.6; if (Math.abs(p.x - x) < r && Math.abs(p.z - z) < r && Math.hypot(p.x - x, p.z - z) < r) { s.packs[L.id] = got | (1 << p.i); p.mesh.visible = false; let n = 0; for (const k in s.packs) for (let b = 0; b < N_PACK; b++) if (s.packs[k] >> b & 1) n++; pay(PACK_PAY, 'Package ' + n + ' of ' + N_PACK * Object.keys(TOWN_DATA).length); chime([880, 1109, 1319]); break; } }
    if (AFOOT) for (const f of L.fronts) if (owned(f.id) && !shutNow(f) && due(f) >= 20 && Math.abs(f.x - x) < 2.4 && Math.abs(f.z - z) < 2.4) collect(f);
    if (!AFOOT && !CUR.own && CUR.hot > 0) { CUR.hot -= dt; if ((hotT -= dt) <= 0) { hotT = 0.5; if (!stars) for (const c of TRAF.cars) if (c.cop && Math.abs(c.x - x) < 24 && Math.abs(c.z - z) < 24) { crime(1, 'They ran the plate'); break; } } }
    if ((dressT -= dt) <= 0) { dressT = 1; let ch = false; for (const a of L.atms) { const live = a.t <= clock; if (live !== a.icon.visible) ch = true; } if (ch) dress(); if (L.job) stand(L.job); }
    bobT += dt; const b = Math.sin(bobT * 2.2) * 0.16, o = 0.6 + 0.3 * Math.sin(bobT * 3.1); for (const q of g.mk) { q.icon.position.y = 3.1 + b; q.ring.material.opacity = o; } for (const q of [L.job, L.again]) if (q) { q.icon.position.y = q.y + b; q.ring.material.opacity = o; }
    vanTick(dt);
  }
  // =====================================================================================
  // The story, step by step. A job waits on the street for the player to come and take it. Something to do on the streets is asked for on the story map
  // (further down), which says what is wanted. From then on it is counted, and when it is done (and the police have been lost) it pays. After every step,
  // job or not, the story map comes up again to show what was done and what is next.
  // =====================================================================================
  const fronts = () => Object.keys(S().own).filter(k => k[0] === 'f'), need = b => b.n || 1, counted = b => b.kind !== 'fronts' && b.kind !== 'towns' && b.kind !== 'managers' && b.kind !== 'home' && b.kind !== 'top' && b.kind !== 'packs' && b.kind !== 'talk';   // (counted: as it is done, from when it is asked for. The rest is a state of things, which may be so already; a talk is neither)
  const packsFound = () => { let n = 0; const p = S().packs; for (const k in p) for (let i = 0; i < N_PACK; i++) if (p[k] >> i & 1) n++; return n; };
  function count(b) {              // how far along a thing to do is
    if (b.kind === 'packs') return packsFound(); if (b.kind === 'talk') return 0;
    if (b.kind === 'fronts') return fronts().length; if (b.kind === 'towns') return new Set(fronts().map(k => k.split('_')[1])).size; if (b.kind === 'managers') return fronts().filter(k => biz(k, 'st')).length; if (b.kind === 'home') return owned('home_' + b.town) ? 1 : 0; if (b.kind === 'top') return owned('top') ? 1 : 0;
    const t = S().task; return t && t.id === b.t ? t.n : 0;
  }
  function bump(kind, v) {         // something the story may be waiting for has just been done (v: with how many stars, for the police lost)
    const b = beat(), t = S().task; if (!b || !b.t || !t || t.id !== b.t || b.kind !== kind || (b.min && v < b.min) || t.n >= need(b)) return; t.n++; saveSoon(); if (t.n < need(b)) hint(b.name + ': ' + t.n + ' of ' + need(b));
  }
  function taskDone(b) {           // what the story asked for on the streets has been done: it pays, the car is brought to a stand between the black bars, and then the story map comes up to show it
    const s = S(); s.tasks[b.t] = 1; s.task = null; s.st.jobs++; if (b.pay) pay(b.pay, b.name); STORE.save();
    RES = { kind: 'task', n: STORY.indexOf(b), name: b.name, pay: b.pay || 0, sum: b.pay ? 'It paid ' + money(b.pay) + ', on top of whatever you made doing it.' : '', quote: b.done, who: b.from };
    sub = 'wrap'; wrapT = 1.9; ME.act = null; ME.v = 0; for (const k of ['up', 'down', 'left', 'right', 'run']) keys[k] = false; keys.hand = true; NAV.clear(); document.body.classList.add('cine'); say('Done: ' + b.name, 1.9); chime([784, 988, 1175, 1568]);
  }
  function settle() {              // a step that asks for something the player has already (a business, a home) is done as it comes up -> those steps
    const out = []; let b; while ((b = beat()) && b.t && !counted(b) && count(b) >= need(b)) { const s = S(); s.tasks[b.t] = 1; s.task = null; s.st.jobs++; if (b.pay) pay(b.pay, b.name); out.push(b); } if (out.length) STORE.save(); return out;
  }
  function storyTick(dt) {
    const i = beatAt(), b = STORY[i] || null, s = S();
    if (i !== beatI) { callT = beatI === -2 ? 3 : 5; beatI = i; told = false; dress(); }   // the story has moved on (or the streets have just been come into): where the next job is, is said after a moment
    if ((roadT -= dt) <= 0) { roadT = 1; const og = ['redmond', 'bellevue'].filter(t => TOWN_DATA[t] && open(t)); if (roadsOpen) for (const t of og) if (roadsOpen.indexOf(t) < 0) toast('The road to ' + TOWN_INFO[t].name + ' is open', '#12798a', 4.5); roadsOpen = og; }
    if (!b) return;
    if (b.j) { if (!told && !stars && (callT -= dt) <= 0) { told = true; const m = jobOf(b); hint(m.boss + ' has a job for you' + (m.town !== TOWN.id ? ' in ' + TOWN_INFO[m.town].name + '. G for the way there' : '. ' + m.boss[0] + ' on the map, G for the arrows')); chime([659, 880]); } return; }
    if (b.kind === 'talk') { if (!told && !stars && (callT -= dt) <= 0) { told = true; const who = SAGA.CAST[b.boss].name; hint(!b.at ? who + ' is calling. J for the story map' : who + ' wants a word' + (b.at[0] !== TOWN.id ? ' in ' + TOWN_INFO[b.at[0]].name + '. G for the way there' : '. ' + b.boss[0] + ' on the map, G for the arrows')); chime([659, 880]); } return; }
    if (!s.task || s.task.id !== b.t) { s.task = { id: b.t, n: 0 }; saveSoon(); hint(b.boss + ': ' + b.name + '. J for the story map'); }   // (asked for on the story map as a rule: this is for whoever came in another way)
    if (count(b) >= need(b) && !stars && !todo && !cut && !ME.down && !fading && !LATER.some(q => q.crime)) taskDone(b);   // (not while word of it is still on its way: an alarm that has yet to go off, say)
  }
  function storyLine() {           // what the heading says is next
    const b = beat(); if (!b) return rank()[1] + ' · the story is done, the streets are yours';
    if (b.j) { const m = jobOf(b); return m.boss + ' has a job for you' + (m.town !== TOWN.id ? ' in ' + TOWN_INFO[m.town].name + ' · G for the way' : ' · ' + m.boss[0] + ' on the map'); }
    if (b.kind === 'talk') return b.name + ': ' + b.line + (!b.at ? ' · J for the story map' : b.at[0] !== TOWN.id ? ' · in ' + TOWN_INFO[b.at[0]].name + ', G for the way' : ' · ' + b.boss[0] + ' on the map');
    const t = S().task; if (!t || t.id !== b.t) return b.boss + ' has something for you'; const n = need(b), c = Math.min(n, count(b));
    return c >= n ? b.name + ': done' : b.name + ': ' + b.line + (n > 1 ? ' · ' + c + ' of ' + n : '');
  }
  function storyGoal() {           // where the story sends the player next, as a place for the arrows -> { name, x, z }, or null when there is no one place. For one in another town that is the road there
    const L = LAY[TOWN.id], b = beat(), t = S().task; if (!b) return null;
    const away = (town, name, p) => p ? { name, town, x: p[0], z: p[1] } : { name: name + ', in ' + TOWN_INFO[town].name, town }, T = id => LAY[id] || {};      // (p: where it is there. If that is not known, the arrows lead to the town)
    if (b.j) { const m = jobOf(b); return L.job ? { name: 'Job from ' + m.boss, x: L.job.x, z: L.job.z } : away(m.town, 'Job from ' + m.boss, jobSpot(m)); }
    if (b.kind === 'talk') return !b.at ? null : L.meet ? { name: SAGA.CAST[b.boss].name, x: L.meet.x, z: L.meet.z } : away(b.at[0], SAGA.CAST[b.boss].name, LAY[b.at[0]] && meetSpot(b));
    if (!t || t.id !== b.t) return null;
    if (b.kind === 'packs') { const got = S().packs[L.id] || 0; let best = null, bd = 1e9; for (const p of L.packs) if (!(got >> p.i & 1)) { const d = dist(p.x, p.z, P.x, P.z); if (d < bd) { bd = d; best = p; } } return best ? { name: 'One of Teo’s boxes', x: best.x, z: best.z } : null; }
    if (b.kind === 'atms') { let best = null, bd = 1e9; for (const a of L.atms) if (a.t <= clock) { const d = dist(a.x, a.z, P.x, P.z); if (d < bd) { bd = d; best = a; } } return best ? { name: 'Cash machine', x: best.x, z: best.z } : null; }
    if (b.kind === 'sold') return L.chop ? { name: 'Chop shop', x: L.chop.x, z: L.chop.z } : null; if (b.kind === 'lose') return L.spray ? { name: 'Leo’s garage', x: L.spray.x, z: L.spray.z } : null;
    if (b.kind === 'vans') return VAN ? { name: 'Cash courier', x: VAN.c.x, z: VAN.c.z } : null;
    if (b.kind === 'fronts' || b.kind === 'towns') {
      const f = L.fronts.find(q => !owned(q.id)), bare = id => !fronts().some(k => k.split('_')[1] === id); if (b.kind === 'fronts' || bare(L.id)) return f ? { name: f.name + ' (for sale)', x: f.x, z: f.z } : null;
      const id = ['kirkland', 'redmond', 'bellevue'].find(q => TOWN_DATA[q] && bare(q)); const q = id && (T(id).fronts || []).find(q => !owned(q.id)); return id ? away(id, 'A business to buy', q && [q.x, q.z]) : null;
    }
    if (b.kind === 'home') return b.town === L.id ? { name: L.home.name, x: L.home.cx, z: L.home.cz } : away(b.town, HOMES[b.town].name, T(b.town).home && [T(b.town).home.cx, T(b.town).home.cz]);
    if (b.kind === 'getaways') return SIDE.goal();
    if (b.kind === 'turf') { const id = Object.keys(S().shut)[0], f = id ? L.fronts.find(q => q.id === id) : null; return f ? { name: 'Voss’s people, at the ' + f.name, x: f.x, z: f.z } : id ? away(id.split('_')[1], 'Voss’s people', frontAt(id)) : null; }
    if (b.kind === 'managers') { const bare = k => !biz(k, 'st'), f = L.fronts.find(q => owned(q.id) && bare(q.id)), k = f ? '' : fronts().find(bare); return f ? { name: f.name, x: f.x, z: f.z } : k ? away(k.split('_')[1], 'One of your businesses', frontAt(k)) : null; }
    if (b.kind === 'top') return L.top ? { name: L.top.name, x: L.top.x, z: L.top.z } : away(TOP.town, TOP.name, T(TOP.town).top && [T(TOP.town).top.x, T(TOP.town).top.z]);
    return null;
  }
  const frontAt = id => { const f = ((LAY[id.split('_')[1]] || {}).fronts || []).find(q => q.id === id); return f && [f.x, f.z]; };      // where a business is, in its own town
  // ---- G: the arrows on the road point at what the story wants next, then at the next place of one kind, then the next kind, then nothing
  let ahead = false;               // the arrows lead to another town just now
  function arrows(t) {
    ahead = !!t.town && t.town !== TOWN.id; const was = NAV.dest(); if (was && was.town === TOWN.id && Math.hypot(was.x - t.x, was.z - t.z) < 1 && NAV.state().state === 'go') return;      // (they lead there as it is: they have come along from the last town)
    NAV.go(Object.assign({ h: 0, quiet: true, tgt: null }, t));
  }
  function nextGps() {
    const L = LAY[TOWN.id], list = [], g0 = storyGoal(), add = t => { if (!list.some(q => q.x === t.x && q.z === t.z)) list.push(t); }; if (g0) list.push(g0);
    add({ name: owned(L.home.id) ? 'Home' : L.home.name + ' (for sale)', x: L.home.cx, z: L.home.cz }); if (L.spray) add({ name: 'Leo’s garage', x: L.spray.x, z: L.spray.z }); if (L.chop) add({ name: 'Chop shop', x: L.chop.x, z: L.chop.z });
    for (const f of L.fronts) if (!owned(f.id)) { add({ name: f.name + ' (for sale)', x: f.x, z: f.z }); break; }
    gps = gps + 1; if (gps >= list.length) { gps = -1; ahead = false; NAV.clear(); hint('Arrows off'); return; } const t = list[gps]; arrows(t); hint('Arrows to: ' + t.name + (ahead && t.x !== undefined ? ', in ' + TOWN_INFO[t.town].name : ''));
  }
  function hud() {
    const s = S(), cash = money(s.cash), cool = stars > 0 && searching(), st = stars + (cool ? 'c' : '');
    if (cash !== shown.cash) { el.cash.textContent = cash; shown.cash = cash; }
    if (st !== shown.st) { shown.st = st; el.stars.innerHTML = '<i>' + '★'.repeat(stars) + '</i>' + '★'.repeat(5 - stars); el.stars.classList.toggle('cool', cool); el.stars.setAttribute('aria-label', stars ? 'Wanted: ' + stars + ' of 5 stars' : 'Not wanted'); el.tm.classList.toggle('hot', cool); }
    let line, w = 0;
    if (stars) { const n = TRAF.chase.n; if (pin > 0.25) line = 'They have you pinned. Get moving'; else if (cool) { line = 'Out of their sight. Stay out of it' + (HEAVY.up() ? ' · the helicopter is still looking' : ''); w = clamp(lostT / loseAfter(), 0, 1); } else line = (HEAVY.sees() ? 'In the helicopter’s light · ' : '') + (!met ? 'Police on the way' : n ? (n === 1 ? 'One police car' : n + ' police cars') : 'Police on the way') + (COPS.length ? ' and ' + (COPS.length === 1 ? 'an officer' : COPS.length + ' officers') + ' on foot' : '') + (near < 400 ? ' · ' + feet(near) : ''); }
    if (stars) { const sd = SIDE.line(); if (sd && sd[2]) line = sd[2] + ' · ' + line; }   // (work on the side that is still on with the police about: the short of it first)
    else { const b = beat(), t = s.task; line = (!AFOOT && CUR.cond < 0.995 ? (CUR.cond <= 0 ? 'Car wrecked · ' : 'Car ' + Math.round(CUR.cond * 100) + '% · ') : '') + storyLine(); if (b && b.t && t && t.id === b.t && need(b) > 1) w = clamp(count(b) / need(b), 0, 1); const sd = SIDE.line(); if (sd) { line = sd[0]; w = sd[1]; } }   // (work on the side, while it is on, has the heading)
    if (line !== shown.line) { el.line.textContent = line; shown.line = line; } const ws = Math.round(w * 100); if (ws !== shown.w) { el.bar.style.width = ws + '%'; shown.w = ws; }
    const kk = TOWN_INFO[TOWN.id].name + ' · ' + rank()[1]; if (kk !== shown.k) { el.k.textContent = kk; shown.k = kk; }
  }
  function update(dt) {
    if (!on || MODE !== 'drive') return;
    if (msgT > 0 && (msgT -= dt) <= 0) el.msg.classList.remove('show');
    if (todo && (todo.t -= dt) <= 0) { const f = todo.f; todo = null; f(); }
    if (sub === 'job') { if (MISSION.on()) jobOn = true; else if (jobOn) resume(); return; }
    if (sub === 'wrap') { if ((wrapT -= dt) <= 0 && (AFOOT || Math.hypot(P.v, P.kl) < 1.5 || wrapT < -3)) smOpen('done'); return; }   // (a step of the story done on the streets: the map, once the car is standing)
    if (sub !== 'roam') return;
    clock += dt; S().played += dt;
    for (let i = LATER.length - 1; i >= 0; i--) if ((LATER[i].t -= dt) <= 0) { const f = LATER[i].f; LATER.splice(i, 1); f(); if (sub !== 'roam') return; }
    if (ME.act) { const a = ME.act; if (ME.down || (a.keep && !a.keep())) ME.act = null; else { if (a.tick) a.tick(); if ((a.t += dt) >= a.T) { ME.act = null; a.done(); if (sub !== 'roam') return; } } }
    if ((lookT -= dt) <= 0) { lookT = 0.08; look(); }
    if (stars) { law(dt); if (sub !== 'roam') return; } officers(dt); if (sub !== 'roam') return;
    things(dt); if (sub !== 'roam') return; SIDE.update(dt); if (sub !== 'roam') return; storyTick(dt); if (sub !== 'roam') return; trustTick(dt); if (dirty && (saveT += dt) > 4) { saveT = 0; dirty = false; STORE.save(); }
    hud(); ask();
  }
  function key(e) {                // the Eastside's own keys -> true if this was one of them
    const c = e.code; if (fading) return true;
    if (c === 'KeyF') { if (ME.act || ME.down) return true; if (AFOOT) { look(); if (N.car) enterCar(N.car); else hint(nocar ? 'No car in reach. Take one' : 'No car in reach'); } else getOut(); lookT = 0; return true; }
    if (c === 'KeyE') { if (ME.act || ME.down) return true; look(); if (N.act) doAct(N.act); else hint(AFOOT ? 'Nothing to do here' : 'Nothing to do here. F gets you out of the car'); lookT = 0; return true; }
    if (c === 'KeyG') { if (SIDE.busy()) hint('The arrows are on the work in hand'); else nextGps(); return true; }
    if (c === 'Tab') { BIGMAP.open(); return true; }
    if (c === 'KeyJ') { if (ME.act || ME.down) return true; if (stars) hint('Not with the police after you'); else if (!AFOOT && Math.hypot(P.v, P.kl) > 1.5) hint('Stop the car to look at the story map'); else { sub = 'map'; ME.v = 0; for (const k of ['up', 'down', 'left', 'right', 'run']) keys[k] = false; keys.hand = true; smOpen('peek'); } return true; }
    if (c === 'KeyR') { hint('There is no going back to the start here. Esc saves and leaves'); return true; }
    if (c === 'KeyP') { if (!ME.act && !ME.down) phOpen(null); return true; }
    if (c === 'KeyN') { hint('Not in Grand Thief Auto VII'); return true; }
    if (c === 'KeyC' && AFOOT) return true;
    return false;                  // (the camera, the time of day, traffic, sound, the maps and Esc work as they always do)
  }
  // ---- on the maps
  function mini(g, W, cy, k) {     // the little map: what is near, and the job and the player's place held at the rim when they are off it
    if (!roam()) return; const L = LAY[TOWN.id]; if (!L) return; const c = Math.cos(P.h), s = Math.sin(P.h), lim = W / 2 - 18;
    const put = (wx, wz, text, bg, rim, r = 14) => {
      const dx = (MAPIMG.X(wx) - MAPIMG.X(P.x)) * k, dy = (MAPIMG.Y(wz) - MAPIMG.Y(P.z)) * k; let x = W / 2 + dx * c + dy * s, y = cy - dx * s + dy * c; const ox = x - W / 2, oy = y - W / 2, d = Math.hypot(ox, oy); if (d > lim) { if (!rim) return; x = W / 2 + ox / d * lim; y = W / 2 + oy / d * lim; }
      g.fillStyle = bg; g.strokeStyle = '#fff'; g.lineWidth = 2.5; g.beginPath(); g.arc(x, y, r, 0, 6.283); g.fill(); g.stroke(); if (text) { g.fillStyle = '#fff'; g.font = '900 ' + Math.round(r * 1.25) + 'px system-ui,sans-serif'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(text, x, y + 1); }
    };
    for (const a of L.atms) if (a.t <= clock) put(a.x, a.z, '', COLORS.atm, false, 6);
    for (const f of L.fronts) put(f.x, f.z, '$', frontCol(f), shutNow(f)); if (L.top) put(L.top.x, L.top.z, '★', owned('top') ? COLORS.top : COLORS.sale, false);
    if (L.spray) put(L.spray.x, L.spray.z, 'P', COLORS.spray, stars > 0); if (L.chop) put(L.chop.x, L.chop.z, 'C', COLORS.chop, false);
    put(L.home.x, L.home.z, 'H', owned(L.home.id) ? COLORS.home : COLORS.sale, owned(L.home.id)); if (L.again) put(L.again.x, L.again.z, L.again.boss[0], COLORS.again, false, 11); if (L.job) put(L.job.x, L.job.z, L.job.boss[0], COLORS.job, true, 15); if (L.meet) put(L.meet.x, L.meet.z, L.meet.boss[0], COLORS.job, true, 15);
    if (VAN) put(VAN.c.x, VAN.c.z, '$', COLORS.van, !VAN.open, 11); if (AFOOT && CAR && !nocar) put(CAR.x, CAR.z, '', '#ff3d95', true, 7); if (SPARE) put(SPARE.x, SPARE.z, '', SPARE.own ? '#ff3d95' : '#9aa3ad', SPARE.own, 7);
    SIDE.pins(put); HEAVY.pins(put); for (const q of TRAF.cars) if (q.ch) put(q.x, q.z, '', '#ff3b2f', true, 8); for (const o of COPS) put(o.p.x, o.p.z, '', '#3b6cff', false, 5);
  }
  function map(g, X, Y, FONT) {    // the full map and the one beside the road
    if (!roam()) return; const L = LAY[TOWN.id]; if (!L) return;
    const put = (wx, wz, text, bg, r = 9) => { const x = X(wx), y = Y(wz); g.fillStyle = bg; g.strokeStyle = '#fff'; g.lineWidth = 2; g.beginPath(); g.arc(x, y, r, 0, 6.283); g.fill(); g.stroke(); if (text) { g.fillStyle = '#fff'; g.font = '800 ' + Math.round(r * 1.3) + 'px' + (FONT || ' system-ui,sans-serif'); g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(text, x, y + 0.5); } };
    for (const a of L.atms) if (a.t <= clock) put(a.x, a.z, '', COLORS.atm, 4);
    for (const f of L.fronts) put(f.x, f.z, '$', frontCol(f)); if (L.top) put(L.top.x, L.top.z, '★', owned('top') ? COLORS.top : COLORS.sale);
    if (L.spray) put(L.spray.x, L.spray.z, 'P', COLORS.spray); if (L.chop) put(L.chop.x, L.chop.z, 'C', COLORS.chop); put(L.home.x, L.home.z, 'H', owned(L.home.id) ? COLORS.home : COLORS.sale);
    if (L.again) put(L.again.x, L.again.z, L.again.boss[0], COLORS.again, 8); if (L.job) put(L.job.x, L.job.z, L.job.boss[0], COLORS.job, 11); if (L.meet) put(L.meet.x, L.meet.z, L.meet.boss[0], COLORS.job, 11); if (VAN) put(VAN.c.x, VAN.c.z, '$', COLORS.van, 7); if (AFOOT && CAR && !nocar) put(CAR.x, CAR.z, '', '#ff3d95', 5); if (SPARE) put(SPARE.x, SPARE.z, '', SPARE.own ? '#ff3d95' : '#9aa3ad', 5); SIDE.pins((x, z, text, bg, rim, r) => put(x, z, text, bg, r ? Math.round(r * 0.72) : 9));
  }
  // What can be picked on the full map (85_bigmap.js): each of them a place the arrows on the road can lead to. And the key to the colors
  function spots() {
    const L = LAY[TOWN.id], out = []; if (!roam() || !L) return out; const add = (name, sub, x, z) => out.push({ name, sub, x, z, h: 0, quiet: true, tgt: null, far: null, air: Math.hypot(x - P.x, z - P.z) });
    add(owned(L.home.id) ? 'Home' : L.home.name, owned(L.home.id) ? 'Your place. Your own car can be brought round here' : 'For sale at ' + money(L.home.cost), L.home.cx, L.home.cz);
    if (L.spray) add('Leo’s garage', 'Engines, cars, parts and paint. With the police after you: new paint, and they forget you', L.spray.x, L.spray.z); if (L.chop) add('Chop shop', 'Buys cars that are not yours', L.chop.x, L.chop.z);
    for (const f of L.fronts) add(f.name, shutNow(f) ? 'Yours, and shut by Voss’s people. Ram their cars off it' : owned(f.id) ? 'Yours. It pays ' + money(rateOf(f)) + ' a minute' : 'For sale at ' + money(f.cost) + '. Pays ' + money(f.rate) + ' a minute', f.x, f.z);
    if (L.top) add(L.top.name, owned('top') ? 'Yours' : 'For sale at ' + money(topCost()), L.top.x, L.top.z); if (L.job) add('Job from ' + L.job.boss, L.job.name + ', up to ' + money(JOB_PAY(L.job.i)), L.job.x, L.job.z); if (L.meet) add(SAGA.CAST[L.meet.boss].name, L.meet.name + ': a word in person', L.meet.x, L.meet.z); if (L.again) add(L.again.boss + ', once more', L.again.name + ', done before. Pays ' + money(JOB_PAY(L.again.i) * 0.2), L.again.x, L.again.z);
    SIDE.spots(add); return out;
  }
  const mapKeys = () => [[COLORS.home, 'Home'], [COLORS.job, 'Job, or a word'], [COLORS.again, 'Job again'], [COLORS.spray, 'Leo’s garage'], [COLORS.chop, 'Chop shop'], [COLORS.front, 'Yours'], [COLORS.sale, 'For sale'], [COLORS.atm, 'Cash machine']].concat(SIDE.keys());
  // ---- on the home screen
  function homeText() {            // what the Eastside's button on the menu says: the money, and how far along the story is
    carry(); const s = S(), i = beatAt(), n = STORY.filter(beatDone).length; el.btnK.textContent = money(s.cash);
    el.btnD.textContent = leftBail ? 'You left with the police on you. That cost ' + money(leftBail) : !s.seen ? 'Find your missing brother: one story across three towns' : i < 0 ? rank()[1] + '. The story is done, and the streets are still yours' : 'Chapter ' + (chOf(STORY[i]) + 1) + ', ' + MISSION.CHAPTERS[chOf(STORY[i])] + ' · ' + n + ' of ' + STORY.length + ' done';
  }
  // =====================================================================================
  // The story map: where Grand Thief Auto VII is played from. It comes up when the menu's button is clicked, and again after every step of the story (a job that
  // went well, or something done on the streets), to show how far the story has come: the three towns as they lie, drawn from their map data, with the jobs on
  // them; beside them what has just been done and what is next; along the bottom the whole story, step by step. What is next is read here: when it is something
  // to do on the streets, going on from the map is what asks for it. J brings the map up from the streets at any time.
  // =====================================================================================
  let RES = null;                  // what has just been done, for the map to show: { kind: 'job' | 'task', n: its place in the story, name, stars, first, pay, sum, quote, who }
  const SM = { el: $('stMap'), cv: $('stC'), side: $('stSide'), track: $('stTrack'), open: false, mode: '', sel: 0, t0: 0, raf: 0, size: '', font: 'system-ui, sans-serif', lay: {}, pins: [], nodes: [], fresh: [], also: [], fromN: 0, cash: [0, 0], cashShown: -1, opened: [], seenRoads: null, you: null };
  const TOWNS3 = ['kirkland', 'redmond', 'bellevue'], BOARD = { kirkland: [0.245, 0.30, 0.42, 0.42], redmond: [0.75, 0.29, 0.48, 0.42], bellevue: [0.445, 0.775, 0.38, 0.42] };   // each town on the board: its middle, and the most room it may take (shares of the board's width and height). Kirkland on the lake, Redmond to the east of it, Bellevue to the south
  const ease = k => k * k * (3 - 2 * k), rrect = (g, x, y, w, h, r) => { g.beginPath(); g.moveTo(x + r, y); g.arcTo(x + w, y, x + w, y + h, r); g.arcTo(x + w, y + h, x, y + h, r); g.arcTo(x, y + h, x, y, r); g.arcTo(x, y, x + w, y, r); g.closePath(); };
  function jobSpot(m) {            // where a job is taken, in its own town: [x, z]
    const at = m.at; if (Array.isArray(at)) return [at[0], at[1]];
    const D0 = TOWN_DATA[m.town], p = typeof at === 'string' && D0 && D0.pois ? D0.pois.find(q => q.name === at) : null; if (p) return [p.x, p.z];
    const st = TOWN_INFO[m.town].start; return [st.x, st.z];
  }
  function tile(id, W, H, dpr) {   // a town, drawn once from its map data for a board of this size -> { c: the picture, w, h, X, Y: from the town's meters to the picture }
    const D0 = TOWN_DATA[id], bb = D0.bbox, mg = 20, b = [bb[0] - mg, bb[1] - mg, bb[2] + mg, bb[3] + mg], B = BOARD[id], s = Math.min(B[2] * W / (b[2] - b[0]), B[3] * H / (b[3] - b[1])), w = (b[2] - b[0]) * s, h = (b[3] - b[1]) * s;
    const c = document.createElement('canvas'), g = c.getContext('2d'), X = x => (x - b[0]) * s, Y = z => (b[3] - z) * s; c.width = Math.ceil(w * dpr); c.height = Math.ceil(h * dpr); g.scale(dpr, dpr);
    const flat = q => { for (let i = 0; i < q.length; i += 2) i ? g.lineTo(X(q[i]), Y(q[i + 1])) : g.moveTo(X(q[i]), Y(q[i + 1])); }, fill = (polys, col) => { g.fillStyle = col; for (const rings of polys || []) { g.beginPath(); for (const r of rings) { flat(r); g.closePath(); } g.fill('evenodd'); } };
    rrect(g, 0, 0, w, h, 14); g.fillStyle = '#111a27'; g.fill(); g.save(); g.clip();
    fill(D0.lake, '#0f3a63'); if (D0.surf) { fill(D0.surf.park, '#153423'); fill(D0.surf.sand, '#3a3526'); }
    g.fillStyle = '#1e2839'; for (const q of D0.buildings || []) { g.beginPath(); flat(q.pts); g.closePath(); g.fill(); }
    g.lineCap = g.lineJoin = 'round';
    if (D0.rail) { g.strokeStyle = '#5f6b86'; g.lineWidth = 1.2; g.setLineDash([5, 4]); for (const t of D0.rail.tracks) { g.beginPath(); flat(t); g.stroke(); } g.setLineDash([]); }
    const cls = r => /^(primary|secondary|trunk|motorway)/.test(r.hw) ? 2 : r.hw === 'service' ? 0 : 1, k = clamp(s / 0.33, 0.8, 1.5);     // the roads: back streets faint, the main ones bright
    for (const [n, lw, col] of [[0, 0.7, 'rgba(150,166,194,.26)'], [1, 1.15, 'rgba(186,198,220,.5)'], [2, 1.9, 'rgba(236,241,250,.86)']]) { g.strokeStyle = col; g.lineWidth = lw * k; g.beginPath(); for (const r of D0.roads) if (cls(r) === n) flat(r.pts); g.stroke(); }
    g.restore(); rrect(g, 0.5, 0.5, w - 1, h - 1, 14); g.strokeStyle = 'rgba(255,255,255,.16)'; g.lineWidth = 1; g.stroke();
    return { c, w, h, X, Y };
  }
  function smLayout(W, H, dpr) {   // the towns, each drawn and put in its place on the board
    SM.lay = {}; for (const id of TOWNS3) { if (!TOWN_DATA[id]) continue; const t = tile(id, W, H, dpr), x = Math.round(BOARD[id][0] * W - t.w / 2), y = Math.round(BOARD[id][1] * H - t.h / 2); SM.lay[id] = { c: t.c, x, y, w: t.w, h: t.h, X: q => x + t.X(q), Y: q => y + t.Y(q) }; }
  }
  function smPins() {              // where the steps of the story are on the board: jobs where they are taken, and the places the story sends the player to buy. (The rest is done anywhere on the streets.) Several at one spot are set round it, so that each can be seen
    const out = []; STORY.forEach((b, n) => {
      let id = null, p = null; if (b.j) { const m = jobOf(b); id = m.town; p = jobSpot(m); } else if (b.kind === 'home') { id = b.town; p = HOMES[id].at; } else if (b.kind === 'top' && LAY[TOP.town] && LAY[TOP.town].top) { id = TOP.town; p = [LAY[id].top.x, LAY[id].top.z]; }
      else if (b.kind === 'talk' && b.at) { id = b.at[0]; const a = b.at[1], D0 = TOWN_DATA[id], poi = typeof a === 'string' && D0 && D0.pois ? D0.pois.find(q => q.name === a) : null; p = typeof a === 'number' ? [a, b.at[2]] : a === 'spray' && LAY[id] && LAY[id].spray ? [LAY[id].spray.x, LAY[id].spray.z] : poi ? [poi.x, poi.z] : HOMES[id].at; }
      if (id && TOWN_DATA[id]) out.push({ n, b, id, x: p[0], z: p[1], dx: 0, dy: 0 });
    });
    for (const q of out) { const same = out.filter(o => o.id === q.id && Math.hypot(o.x - q.x, o.z - q.z) < 25); if (same.length > 1 && same[0] === q) same.forEach((o, k) => { const a = k / same.length * 6.283 - 1.571; o.dx = Math.cos(a) * 9; o.dy = Math.sin(a) * 9; }); }
    return out;
  }
  function smDraw() {              // the board, many times a second while the map is up: some of it moves
    if (!SM.open) return; SM.raf = requestAnimationFrame(smDraw);
    const cv = SM.cv, W = cv.clientWidth, H = cv.clientHeight, dpr = Math.min(2, window.devicePixelRatio || 1); if (W < 80 || H < 80) return;
    const size = W + 'x' + H + '@' + dpr; if (size !== SM.size) { SM.size = size; cv.width = Math.round(W * dpr); cv.height = Math.round(H * dpr); smLayout(W, H, dpr); }
    const g = cv.getContext('2d'), t = (performance.now() - SM.t0) / 1000, at = beatAt(), FONT = SM.font, SANS = 'system-ui, sans-serif'; g.setTransform(dpr, 0, 0, dpr, 0, 0); g.clearRect(0, 0, W, H); g.lineCap = g.lineJoin = 'round';
    const pill = (cx, cy, text, bg, fg, edge, a, maxW) => { g.save(); g.globalAlpha = a === undefined ? 1 : a; g.font = '800 11px ' + SANS; if (maxW) text = text.find(q => g.measureText(q).width + 22 <= maxW) || text[text.length - 1]; const tw = g.measureText(text).width + 22; rrect(g, cx - tw / 2, cy - 11, tw, 22, 11); g.fillStyle = bg; g.fill(); g.strokeStyle = edge; g.lineWidth = 1.2; g.stroke(); g.fillStyle = fg; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(text, cx, cy + 0.5); g.restore(); };   // (maxW: text is a list, longest first, and the first that fits is used)
    const tag = (x, y, text, bg, fg) => {  // a label over a place on the board, with a point down to it
      g.font = '700 12px ' + SANS; const tw = g.measureText(text).width + 18, up = y - 46 > 0, bx = clamp(x - tw / 2, 5, W - tw - 5), by = up ? y - 43 : y + 21;
      g.beginPath(); g.moveTo(x - 6, up ? by + 21 : by + 1); g.lineTo(x, up ? by + 30 : by - 8); g.lineTo(x + 6, up ? by + 21 : by + 1); g.closePath(); g.fillStyle = bg; g.fill(); rrect(g, bx, by, tw, 22, 7); g.fill(); g.fillStyle = fg; g.textAlign = 'left'; g.textBaseline = 'middle'; g.fillText(text, bx + 9, by + 11.5);
    };
    // the lie of the land: a grid of dots, and Lake Washington down the west side
    g.fillStyle = 'rgba(255,255,255,.045)'; for (let y = 14; y < H; y += 26) for (let x = 14; x < W; x += 26) g.fillRect(x, y, 1.5, 1.5);
    { const sh = [[0.036, 0], [0.05, 0.2], [0.07, 0.4], [0.1, 0.56], [0.13, 0.72], [0.115, 0.88], [0.14, 1]]; g.beginPath(); g.moveTo(-2, -2); g.lineTo(sh[0][0] * W, -2);
      for (let i = 1; i < sh.length; i++) { const a = sh[i - 1], b = sh[i], my = (a[1] + b[1]) / 2 * H; g.bezierCurveTo(a[0] * W, my, b[0] * W, my, b[0] * W, b[1] * H + (i === sh.length - 1 ? 2 : 0)); } g.lineTo(-2, H + 2); g.closePath();
      const gr = g.createLinearGradient(0, 0, W * 0.14, 0); gr.addColorStop(0, '#0b2a4a'); gr.addColorStop(1, '#0f3a63'); g.fillStyle = gr; g.fill(); g.strokeStyle = 'rgba(140,190,235,.38)'; g.lineWidth = 1.2; g.stroke();
      g.save(); g.translate(W * 0.045, H * 0.8); g.rotate(-Math.PI / 2); g.fillStyle = 'rgba(170,205,240,.5)'; g.font = '700 10px ' + SANS; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('L A K E   W A S H I N G T O N', 0, 0); g.restore(); }
    // the roads between the towns, from the edge of the one to the edge of the other: alive when both ends are open
    const gp = (id, q) => { const L = SM.lay[id]; return [clamp(L.X(q.gx), L.x + 3, L.x + L.w - 3), clamp(L.Y(q.gz), L.y + 3, L.y + L.h - 3)]; };
    for (const id of TOWNS3) { if (!SM.lay[id]) continue; for (const q of LINKS.of(id)) { if (q.end || !SM.lay[q.to]) continue; const back = LINKS.of(q.to).find(o => o.L === q.L);
      const A = gp(id, q), B = gp(q.to, back), d = Math.hypot(B[0] - A[0], B[1] - A[1]) * 0.42, ha = q.gh * D2R, hb = back.gh * D2R, live = open(id) && open(q.to);
      g.beginPath(); g.moveTo(A[0], A[1]); g.bezierCurveTo(A[0] + Math.sin(ha) * d, A[1] - Math.cos(ha) * d, B[0] + Math.sin(hb) * d, B[1] - Math.cos(hb) * d, B[0], B[1]);
      g.strokeStyle = live ? 'rgba(130,170,255,.17)' : 'rgba(255,255,255,.05)'; g.lineWidth = 7; g.stroke(); g.setLineDash([7, 7]); g.lineDashOffset = live ? -t * 16 : 0; g.strokeStyle = live ? 'rgba(235,240,250,.78)' : 'rgba(255,255,255,.22)'; g.lineWidth = 1.8; g.stroke(); g.setLineDash([]);
      for (const E of [A, B]) { g.save(); g.translate(E[0], E[1]); g.rotate(Math.PI / 4); g.fillStyle = live ? '#fff' : '#6b7486'; g.fillRect(-3.5, -3.5, 7, 7); g.restore(); } } }
    // the towns: dim while the road there is closed, lit as it opens; the one where the next step is has a pink edge
    const b0 = STORY[at] || null, pin0 = SM.pins.find(q => q.n === at) || null, nextTown = !b0 ? '' : pin0 ? pin0.id : b0.kind === 'top' ? TOP.town : SM.you.id;
    for (const id of TOWNS3) { const L = SM.lay[id]; if (!L) continue; const isOpen = open(id), fresh = SM.opened.indexOf(id) >= 0, k = fresh ? ease(clamp((t - 1.5) / 0.9, 0, 1)) : 1;
      g.globalAlpha = isOpen ? 0.3 + 0.7 * k : 0.3; g.drawImage(L.c, L.x, L.y, L.w, L.h); g.globalAlpha = 1;
      if (id === nextTown && isOpen) { rrect(g, L.x - 1.5, L.y - 1.5, L.w + 3, L.h + 3, 15); g.strokeStyle = 'rgba(255,61,149,' + (0.6 + 0.3 * Math.sin(t * 3)).toFixed(2) + ')'; g.lineWidth = 2; g.stroke(); }
      const jobs = STORY.filter(q => q.j && jobOf(q).town === id), nd = jobs.filter(beatDone).length, name = TOWN_INFO[id].name; g.textAlign = 'left'; g.textBaseline = 'alphabetic'; g.font = '800 16px ' + FONT; g.fillStyle = isOpen ? '#fff' : 'rgba(255,255,255,.5)'; g.fillText(name, L.x + 3, L.y - 8);
      const nw = g.measureText(name).width, news = fresh && isOpen && t > 1.5 && t < 7 ? clamp((t - 1.5) / 0.4, 0, 1) * clamp((7 - t) / 0.6, 0, 1) : 0;   // (a town that has just opened says so beside its name for a while, where no mark on the town is in the way)
      g.font = '600 11.5px ' + SANS; g.fillStyle = 'rgba(255,255,255,' + (0.55 * (1 - news)).toFixed(2) + ')'; g.fillText(isOpen ? nd + ' of ' + jobs.length + ' jobs done' : (chapterNow() >= opensAt(id) ? 'road opens later in this chapter' : 'road closed until chapter ' + (opensAt(id) + 1)), L.x + nw + 13, L.y - 8);
      if (news) pill(L.x + nw + 13 + 44, L.y - 13, 'NOW OPEN', '#ffd23d', '#1a1400', '#fff', news);
      if (!isOpen) pill(L.x + L.w / 2, L.y + L.h / 2, 'LOCKED', '#0b0e14', 'rgba(255,255,255,.78)', 'rgba(255,255,255,.4)');
    }
    // the steps that have a place: done, or still to come
    const proj = q => { const L = SM.lay[q.id]; return [L.X(q.x), L.Y(q.z)]; };
    for (const pass of [0, 1]) for (const q of SM.pins) { if (!SM.lay[q.id]) continue; const done = beatDone(q.b); if ((done ? 1 : 0) !== pass || q.n === at || q.n === SM.sel) continue; const p = proj(q), x = p[0] + q.dx, y = p[1] + q.dy; g.globalAlpha = open(q.id) ? 1 : 0.45;
      g.beginPath(); if (q.b.j) g.arc(x, y, done ? 4.6 : 3.6, 0, 6.283); else g.rect(x - 4, y - 4, 8, 8); g.fillStyle = done ? '#59b07a' : '#0b0e14'; g.fill(); g.lineWidth = 1.4; g.strokeStyle = done ? '#0b0e14' : '#8792a8'; g.stroke(); } g.globalAlpha = 1;
    for (const q of SM.pins) if (SM.fresh.indexOf(q.n) >= 0 && SM.lay[q.id]) { const p = proj(q); for (const d of [0.5, 0.95]) { const k = (t - d) / 1.2; if (k > 0 && k < 1) { g.beginPath(); g.arc(p[0] + q.dx, p[1] + q.dy, 5 + 24 * k, 0, 6.283); g.strokeStyle = 'rgba(123,224,162,' + (1 - k).toFixed(2) + ')'; g.lineWidth = 2; g.stroke(); } } }   // (what has just been done: rings going out from it)
    // where the player is
    { const L = SM.lay[SM.you.id]; if (L) { const x = clamp(L.X(SM.you.x), L.x + 7, L.x + L.w - 7), y = clamp(L.Y(SM.you.z), L.y + 8, L.y + L.h - 7); g.beginPath(); g.moveTo(x, y - 7.5); g.lineTo(x + 6, y + 5.5); g.lineTo(x, y + 2.4); g.lineTo(x - 6, y + 5.5); g.closePath(); g.fillStyle = '#fff'; g.fill(); g.lineWidth = 1.5; g.strokeStyle = '#0b0e14'; g.stroke(); } }
    // the step that is picked out, and on top of everything the one that is next
    const mark = (q, col, edge, text, fg, pulse) => { const p = proj(q), x = p[0], y = p[1]; if (pulse) { const k = (t * 0.8) % 1; g.beginPath(); g.arc(x, y, 8 + 14 * k, 0, 6.283); g.strokeStyle = 'rgba(255,61,149,' + (0.9 * (1 - k)).toFixed(2) + ')'; g.lineWidth = 2; g.stroke(); }
      g.beginPath(); if (q.b.j) g.arc(x, y, 7.5, 0, 6.283); else g.rect(x - 7, y - 7, 14, 14); g.fillStyle = col; g.fill(); g.lineWidth = 2; g.strokeStyle = edge; g.stroke(); tag(x, y - 2, text, col === '#0b0e14' ? '#fff' : col, fg); };
    const name = b => b.j ? jobOf(b).name : b.name, selPin = SM.sel !== at ? SM.pins.find(q => q.n === SM.sel) : null;
    if (selPin && SM.lay[selPin.id]) { const done = beatDone(selPin.b); mark(selPin, done ? '#59b07a' : '#0b0e14', '#fff', (SM.sel + 1) + ' · ' + name(selPin.b), '#0b0e14', false); }
    if (b0 && SM.fresh.length && t < 1.3) { /* (the pink mark waits for the step before it to turn green) */ }
    else if (pin0 && SM.lay[pin0.id]) mark(pin0, '#ff3d95', '#fff', 'NEXT · ' + name(b0), '#fff', true);
    else if (b0 && SM.lay[nextTown]) { const L = SM.lay[nextTown]; const nm = 'NEXT · ' + name(b0).toUpperCase(); pill(L.x + L.w / 2, L.y + 19, b0.kind === 'top' ? [nm] : b0.kind === 'talk' ? [nm + ' · A CALL', nm] : [nm + ' · ANYWHERE ON THE STREETS', nm + ' · ANYWHERE', nm], '#ff3d95', '#fff', '#fff', 1, L.w - 12); }
    // the key, and the money counting up to what the step just done has paid
    { const x = W - 128, y = H - 98; g.font = '600 11.5px ' + SANS; g.textAlign = 'left'; g.textBaseline = 'middle'; const row = (i, text) => { g.fillStyle = 'rgba(255,255,255,.72)'; g.fillText(text, x + 20, y + i * 19 + 0.5); return y + i * 19; };
      let yy = row(0, 'Next'); g.beginPath(); g.arc(x + 6, yy, 5, 0, 6.283); g.fillStyle = '#ff3d95'; g.fill(); g.lineWidth = 1.5; g.strokeStyle = '#fff'; g.stroke();
      yy = row(1, 'Done'); g.beginPath(); g.arc(x + 6, yy, 4.6, 0, 6.283); g.fillStyle = '#59b07a'; g.fill();
      yy = row(2, 'To come'); g.beginPath(); g.arc(x + 6, yy, 3.8, 0, 6.283); g.fillStyle = '#0b0e14'; g.fill(); g.lineWidth = 1.4; g.strokeStyle = '#8792a8'; g.stroke();
      yy = row(3, 'You'); g.beginPath(); g.moveTo(x + 6, yy - 6); g.lineTo(x + 11, yy + 4.5); g.lineTo(x + 6, yy + 2); g.lineTo(x + 1, yy + 4.5); g.closePath(); g.fillStyle = '#fff'; g.fill();
      yy = row(4, 'Road'); g.setLineDash([4, 4]); g.beginPath(); g.moveTo(x - 2, yy); g.lineTo(x + 14, yy); g.strokeStyle = 'rgba(235,240,250,.78)'; g.lineWidth = 1.8; g.stroke(); g.setLineDash([]); }
    if (SM.cash[0] !== SM.cash[1]) { const k = ease(clamp((t - 0.7) / 1.1, 0, 1)), v = k >= 1 ? SM.cash[1] : Math.round(lerp(SM.cash[0], SM.cash[1], k) / 5) * 5; if (v !== SM.cashShown) { SM.cashShown = v; $('stCash').textContent = money(v); } }
  }
  function smHead() {              // the heading: the chapter the story is in, how much of it is done (the bar runs up from where it was), the money and the name made so far
    const at = beatAt(), n = STORY.filter(beatDone).length, b = STORY[at] || null, bar = $('stBar');
    $('stT').textContent = b ? 'Chapter ' + (chOf(b) + 1) + ' · ' + MISSION.CHAPTERS[chOf(b)] : 'The story is done'; $('stN').textContent = n; $('stOf').textContent = STORY.length; $('stRank').textContent = rank()[1] + ' · ' + carText().replace(',', ''); $('stCash').textContent = money(SM.cash[0]); SM.cashShown = SM.cash[0]; $('stAimT').textContent = aimNow();
    bar.style.transition = 'none'; bar.style.width = (SM.fromN / STORY.length * 100).toFixed(1) + '%'; void bar.offsetWidth; if (SM.fromN !== n) bar.style.transition = 'width .9s .75s cubic-bezier(.3,.7,.2,1)'; bar.style.width = (n / STORY.length * 100).toFixed(1) + '%';
  }
  function smTrack() {             // the whole story along the bottom: a step each, by chapter. Round ones are jobs, square ones are done on the streets, and the ones stood on a corner are talks
    const T = SM.track, at = beatAt(); T.textContent = ''; SM.nodes = []; let ch = -1, box = null;
    STORY.forEach((b, n) => {
      const c = chOf(b); if (c !== ch) { ch = c; const w = document.createElement('div'), p = document.createElement('p'); w.className = 'ch' + (at >= 0 && chOf(STORY[at]) === c ? ' cur' : ''); p.textContent = (c + 1) + ' · ' + MISSION.CHAPTERS[c]; box = document.createElement('div'); box.className = 'ns'; w.append(p, box); T.appendChild(w); }
      const done = beatDone(b), q = document.createElement('button'), num = document.createElement('b'), st = document.createElement('i'), name = b.j ? jobOf(b).name : b.name;
      q.type = 'button'; q.className = 'n' + (b.j ? '' : b.kind === 'talk' ? ' s' : ' t') + (done ? ' done' : n === at ? ' now' : '') + (SM.fresh.indexOf(n) >= 0 ? ' new' : '') + (n === SM.sel ? ' sel' : ''); q.title = name; q.setAttribute('aria-label', (n + 1) + ', ' + name + (done ? ', done' : n === at ? ', next' : ''));
      if (b.kind === 'talk') { const sp = document.createElement('span'); sp.textContent = n + 1; num.appendChild(sp); } else num.textContent = n + 1; st.textContent = done && b.j ? '★'.repeat(MISSION.stars(b.j)) : ''; q.append(num, st); q.addEventListener('click', () => smSelect(n)); box.appendChild(q); SM.nodes.push(q);
    });
  }
  function smSide() {              // beside the board: what has just been done (and what whoever asked for it says to that), and under it the step that is picked out, which to begin with is the next one
    const A = SM.side, at = beatAt(), mk = (tag, cls, text) => { const e = document.createElement(tag); if (cls) e.className = cls; if (text !== undefined) e.textContent = text; return e; };
    const short = text => { const q = mk('p', 'so'); q.append(mk('b', '', 'In short'), text); return q; };   // (what a talk came to, in plain words)
    const quote = (text, who) => { const q = mk('p', 'quote', '“' + text + '”'); q.appendChild(mk('cite', '', who)); return q; }, stars = n => { const p = mk('p', 'st'); for (let k = 0; k < 3; k++) p.appendChild(mk(k < n ? 'b' : 'i', '', '★')); return p; };
    A.textContent = '';
    const tight = !!RES || SM.also.length > 0, brief = !(RES && RES.so);   // (with something just done to show there is less room for what is next: its small print is left for the streets, and after a talk, which is summed up at more length, so is what its giver says of it)
    if (RES) { const sec = mk('section', 'res'), top = mk('div', 'top'); top.appendChild(mk('h3', '', RES.name)); if (RES.kind === 'job') top.appendChild(stars(RES.stars)); sec.append(mk('p', 'kick', RES.kind === 'job' ? 'Mission passed' : RES.talk ? 'The story' : 'Done on the streets'), top); if (RES.sum) sec.appendChild(mk('p', 'sum', RES.sum)); if (RES.so) sec.appendChild(short(RES.so)); else if (RES.quote) sec.appendChild(quote(RES.quote, RES.who)); if (RES.tale) sec.appendChild(mk('p', 'tale', RES.tale)); A.appendChild(sec); }
    for (const q of SM.also) { const sec = mk('section', 'res'); sec.append(mk('p', 'kick', 'Done already'), mk('h3', '', q.name), mk('p', 'sum', 'You had it before ' + q.boss + ' could ask.' + (q.pay ? ' It paid ' + money(q.pay) + ' all the same.' : ''))); A.appendChild(sec); }
    const n = SM.sel, b = STORY[n];
    if (!b) {                      // (the story is done, and no step of it is picked out: what it all came to)
      const jobs = STORY.filter(q => q.j), got = jobs.reduce((a, q) => a + MISSION.stars(q.j), 0), max = jobs.length * 3, sec = mk('section', 'next');
      sec.append(mk('p', 'kick', 'The story is done'), mk('h3', '', 'It is all yours'), mk('p', 'meta', money(S().earned) + ' made in all · ' + got + ' of ' + max + ' stars on the jobs'),
        mk('p', 'sum', got < max ? 'The streets stay open. Any boss will have a job done again, at the muted letters, for a fifth of the pay: there are ' + (max - got) + ' stars still to be had.' : 'Three stars on every job, too. There is nothing left to prove on this side of the lake.'));
      A.appendChild(sec); return;
    }
    const m = b.j ? jobOf(b) : null, done = beatDone(b), next = n === at, sec = mk('section', next ? 'next' : '');
    sec.append(mk('p', 'kick', (done ? 'Done · ' : next ? 'Next · ' : 'To come · ') + 'Chapter ' + (chOf(b) + 1) + ', ' + MISSION.CHAPTERS[chOf(b)]), mk('h3', '', (n + 1) + '. ' + (m ? m.name : b.name)));
    const talk = b.kind === 'talk', who = talk ? SAGA.CAST[b.boss].name : '';
    sec.appendChild(mk('p', 'meta', m ? 'A job from ' + m.from + ' · ' + TOWN_INFO[m.town].name + ' · ' + m.kind : talk ? (b.at ? 'A word with ' + who + ' · in person, in ' + TOWN_INFO[b.at[0]].name : 'A call from ' + who) : 'On the streets · a call from ' + b.from));
    if (m && done) { sec.append(stars(MISSION.stars(m.id)), mk('p', 'sum', m.boss + ' will have it done again, at the muted ' + m.boss[0] + ' in ' + TOWN_INFO[m.town].name + ', for a fifth of the pay.')); }
    else if (m) { const lk = lacks(m); if (brief) sec.appendChild(quote(m.brief, m.from)); if (next) sec.appendChild(mk('p', 'sum', m.boss + ' is standing at the pink ' + m.boss[0] + ' in ' + TOWN_INFO[m.town].name + '. Pull up or walk up, and press E.')); if (lk) sec.appendChild(mk('p', 'needs', lk[0] + ': Leo’s garage (G).')); sec.appendChild(mk('p', 'pay', 'Pays up to ' + money(JOB_PAY(JOBI[b.j])))); }
    else if (done) { if (b.so) sec.appendChild(short(inWords(b.so))); else if (b.done) sec.appendChild(quote(b.done, b.from)); const o = talk ? (optsOf(b) || []).find(q => q.id === F()[b.t]) : null; sec.appendChild(mk('p', 'sum', o ? 'You chose: ' + o.label.charAt(0).toLowerCase() + o.label.slice(1) + '.' : b.pay ? 'It paid ' + money(b.pay) + '.' : 'Done.')); }
    else if (next) {
      if (brief) sec.appendChild(quote(b.brief, b.from)); const ul = mk('ul'), t = S().task, c = t && t.id === b.t ? Math.min(need(b), count(b)) : 0; for (const x of tight ? [b.goal] : [b.goal].concat(b.expect || [])) ul.appendChild(mk('li', '', x)); sec.appendChild(ul);
      const os = talk ? optsOf(b) : null, most = os ? Math.max(0, ...os.map(q => q.cost || q.show || 0)) : 0, least = os ? Math.min(...os.map(q => q.cost || q.show || 0)) : 0; if (most) sec.appendChild(mk('p', 'needs', least ? 'Bring ' + money(least) + (most > least ? ', or as much as ' + money(most) : '') + '. You have ' + money(S().cash) + '.' : 'Money can change how this goes: up to ' + money(most) + '. You have ' + money(S().cash) + '.'));
      if (c && need(b) > 1) sec.appendChild(mk('p', 'sum', 'So far: ' + c + ' of ' + need(b) + '.')); if (b.pay) sec.appendChild(mk('p', 'pay', 'Pays ' + money(b.pay) + ', on top of whatever you make doing it'));
    } else sec.appendChild(mk('p', 'sum', (talk ? who : b.boss) + ' will ' + (talk && b.at ? 'send for you' : 'call') + ' when the story gets there.'));
    A.appendChild(sec);
    const after = tight || done ? [] : STORY.slice(n + 1, n + 4); if (after.length) { const s2 = mk('section', 'after'), ol = mk('ol'); s2.appendChild(mk('p', 'kick', 'After that')); after.forEach((q, k) => { const li = mk('li', '', q.j ? jobOf(q).name : q.name); li.value = n + 2 + k; li.appendChild(mk('small', '', q.j ? 'Job from ' + jobOf(q).boss + ' · ' + TOWN_INFO[jobOf(q).town].name : q.kind === 'talk' ? (q.at ? 'A word with ' + SAGA.CAST[q.boss].name + ' · ' + TOWN_INFO[q.at[0]].name : 'A call from ' + SAGA.CAST[q.boss].name) : 'On the streets · ' + q.boss + ' calls')); ol.appendChild(li); }); s2.appendChild(ol); A.appendChild(s2); }
  }
  function smSelect(n) { SM.sel = n; SM.nodes.forEach((q, k) => q.classList.toggle('sel', k === n)); smSide(); const q = SM.nodes[n]; if (q) q.scrollIntoView({ block: 'nearest', inline: 'nearest' }); }
  function smOpen(mode) {          // mode: 'menu' (from the menu's button, before the streets), 'won' (a job has gone well), 'done' (something has been done on the streets), 'peek' (J, from the streets)
    if (SM.open) return; carry(); const also = settle(), s = S(), n = STORY.filter(beatDone).length, og = TOWNS3.filter(t => t !== 'kirkland' && TOWN_DATA[t] && open(t)), at = beatAt(), b = STORY[at] || null;
    SM.also = also; SM.fresh = (RES && RES.first !== false ? [RES.n] : []).concat(also.map(q => STORY.indexOf(q))); SM.fromN = n - SM.fresh.length;   // the steps that turn green as the map comes up
    SM.cash = [s.cash - (RES ? RES.pay || 0 : 0) - also.reduce((a, q) => a + (q.pay || 0), 0), s.cash]; SM.opened = SM.seenRoads ? og.filter(t => SM.seenRoads.indexOf(t) < 0) : []; SM.seenRoads = og;
    SM.you = on ? { id: TOWN.id, x: P.x, z: P.z } : (() => { const id = TOWN_DATA[s.town] && open(s.town) ? s.town : 'kirkland', p = s.pos && s.town === id ? s.pos : HOMES[id].at; return { id, x: p[0], z: p[1] }; })();
    SM.mode = mode; SM.open = true; SM.sel = at; SM.t0 = performance.now(); SM.size = ''; SM.pins = smPins(); SM.font = getComputedStyle(document.documentElement).getPropertyValue('--display') || SM.font;
    smHead(); smTrack(); smSide(); smTease(); $('stFolk').classList.toggle('new', folkNews() > (s.folk || 0));
    const call = !!b && b.kind === 'talk' && !b.at;   // (a call is taken here, on the map)
    $('stGoT').textContent = call ? (s.seen || at > 0 ? 'Take the call' : 'Start') : mode === 'peek' ? 'Back to the streets' : b && b.kind === 'talk' ? 'On my way' : b && b.t && (!s.task || s.task.id !== b.t) ? 'On it' : !s.seen ? 'Start' : mode === 'menu' ? 'Carry on' : 'Back to the streets'; $('stAgain').style.display = mode === 'won' ? '' : 'none'; $('stBack').style.display = mode === 'menu' ? '' : 'none';
    SM.el.classList.toggle('fresh', !!RES || also.length > 0); SM.el.classList.add('show'); document.body.classList.remove('cine'); el.msg.classList.remove('show'); cancelAnimationFrame(SM.raf); SM.raf = requestAnimationFrame(smDraw);
    $('stGo').focus({ preventScroll: true }); const q = SM.nodes[SM.sel]; if (q) q.scrollIntoView({ block: 'nearest', inline: 'center' });
    const ch = chapterNow(); if (ch + 1 > (s.told || 0)) { s.told = ch + 1; STORE.save(); if (!(window.TEST && TEST.cityQuiet)) sagaOpen(); }   // a chapter the map has not been shown in before: the story so far, first
  }
  function smHide() { SM.open = false; cancelAnimationFrame(SM.raf); SM.el.classList.remove('show', 'fresh'); RES = null; }
  function smGo(leave) {           // the map's own button: on with it (leave: Esc, which goes on without taking a call). What is next has been read here, so if it is something to do on the streets it is asked for from now on
    if (!SM.open) return; audioKick(); const mode = SM.mode, b = beat(), s = S(); if (leave !== true && b && b.kind === 'talk' && !b.at) { talkOpen(b, 'map'); return; }
    if (mode !== 'peek' && b && b.t && b.kind !== 'talk' && (!s.task || s.task.id !== b.t)) { s.task = { id: b.t, n: 0 }; STORE.save(); } smHide();
    if (mode === 'menu') enter(); else if (mode === 'won') { MISSION.quit(); resume(); } else { sub = 'roam'; keys.hand = false; document.body.classList.remove('cine'); for (const q in shown) delete shown[q]; }
  }
  function smAgain() { if (!SM.open || SM.mode !== 'won') return; audioKick(); smHide(); MISSION.again(); }   // the job just done, once more
  function smBack() { if (!SM.open) return; if (SM.mode !== 'menu') { smGo(true); return; } smHide(); homeText(); el.btn.focus({ preventScroll: true }); }   // (back at the menu: its button says how things stand now, after a call taken or something bought on the map)
  function smKey(e) {              // the keys while the map is up
    const c = e.code, enter = c === 'Enter' || c === 'NumpadEnter' || c === 'Space';
    if (enter) { if (e.target && e.target.tagName === 'BUTTON' && (e.target.id === 'stAgain' || e.target.id === 'stBack' || e.target.id === 'stGar' || e.target.id === 'stFolk' || e.target.id === 'stSaga')) return; e.preventDefault(); if (!e.repeat) smGo(); }
    else if (c === 'Escape' || (c === 'KeyJ' && SM.mode === 'peek')) { e.preventDefault(); if (!e.repeat) smBack(); }
    else if (c === 'KeyR') { e.preventDefault(); if (!e.repeat) smAgain(); }
    else if (c === 'KeyG') { e.preventDefault(); if (!e.repeat) shopOpen('map'); }
    else if (c === 'KeyP') { e.preventDefault(); if (!e.repeat) folkOpen(); }
    else if (c === 'KeyS') { e.preventDefault(); if (!e.repeat) sagaOpen(); }
    else if (c === 'ArrowLeft' || c === 'ArrowRight' || c === 'KeyA' || c === 'KeyD') { e.preventDefault(); const back = c === 'ArrowLeft' || c === 'KeyA'; smSelect(SM.sel < 0 ? (back ? STORY.length - 1 : 0) : clamp(SM.sel + (back ? -1 : 1), 0, STORY.length - 1)); }
    else if (c === 'Tab') e.preventDefault();
  }
  function passed(o) {             // from 86_mission.js: the job in hand has gone well. The map comes up with how it went (the job is cleared away behind it when the map is left)
    if (!on || sub !== 'job') return; const m = MISSION.LIST[o.i];
    if (lastCut) o.sum += ' Nora took ' + money(lastCut) + ' of it for the road' + (S().lien > 0 ? ', and has ' + money(S().lien) + ' still to come.' : ', and that is the road paid for.');
    if (o.first && m.id === 'slip' && STAKE[F().marco]) o.sum += ' That is with the ' + money(2 * STAKE[F().marco]) + ' off the hood.';
    if (o.first && !o.pay && m.id === 'sweep' && F().bail === 'favor') o.sum += ' It paid nothing: that was the night you owed the sergeant.';
    RES = Object.assign({ kind: 'job', n: STORY.findIndex(q => q.j === m.id), name: m.name }, o); smOpen('won');
  }
  function smPinAt(e) {            // the step whose mark on the board is under the pointer -> its place in the story, or -1
    const r = SM.cv.getBoundingClientRect(), mx = e.clientX - r.left, my = e.clientY - r.top, at = beatAt(); let best = -1, bd = 12;
    for (const q of SM.pins) { const L = SM.lay[q.id]; if (!L) continue; const big = q.n === at || q.n === SM.sel, d = Math.hypot(L.X(q.x) + (big ? 0 : q.dx) - mx, L.Y(q.z) + (big ? 0 : q.dy) - my) - (big ? 4 : 0); if (d < bd) { bd = d; best = q.n; } }
    return best;
  }
  // =====================================================================================
  // A talk: a step of the story that is somebody speaking (86_story.js has the words). In person it is begun with E at whoever stands at the pink letter; a call
  // is taken on the story map. A line at a time, Enter for the next (Esc: on to the end of what is being said). Some end in a choice, and some choices cost
  // money: Esc there leaves it for later, and the step stays where it is. What is chosen is kept, by the name of the step, for the story to go by.
  // =====================================================================================
  const TK = { el: $('gTalk'), open: false, b: null, from: '', lines: [], i: 0, opts: null, sel: 0, pick: false, opt: null, tail: false };   // pick: the choice is up; opt: what was chosen; tail: what is said after that
  const optsOf = b => b.opts ? (typeof b.opts === 'function' ? b.opts(F()) : b.opts) : null, shy = o => !!o.needs && lvl(o.needs[0]) < o.needs[1], canPay = o => !shy(o) && S().cash >= (o.cost || o.show || 0);   // (shy: whoever it rests on does not trust the player that far yet)
  function talkOpen(b, from) {     // from: 'world' (at whoever it is, on the street) or 'map' (a call, taken on the story map)
    if (TK.open || !b) return; audioKick(); Object.assign(TK, { open: true, b, from, lines: (typeof b.scene === 'function' ? b.scene(F()) : b.scene).slice(), i: 0, opts: optsOf(b), sel: 0, pick: false, opt: null, tail: false });
    if (from === 'world') { sub = 'talk'; ME.v = 0; ME.act = null; for (const k in keys) keys[k] = false; keys.hand = true; el.msg.classList.remove('show'); document.body.classList.add('cine'); }   // (between the black bars, with the dials put away)
    $('gtK').innerHTML = 'Chapter ' + (b.ch + 1) + ' · ' + esc(MISSION.CHAPTERS[b.ch]) + ' · <b>' + esc(b.name) + '</b>'; TK.el.classList.toggle('over', from === 'map'); talkDraw(); TK.el.classList.add('show'); $('gtGo').focus({ preventScroll: true });
  }
  function talkDraw() {
    const s = S(), box = $('gtBox'), O = $('gtO'), ln = TK.lines[Math.min(TK.i, TK.lines.length - 1)], who = ln[0], c = SAGA.CAST[who], last = TK.i >= TK.lines.length - 1; O.textContent = '';
    box.className = 'box' + (who === 'You' ? ' you' : !who ? ' seen' : ''); void box.offsetWidth; box.classList.add('in');
    $('gtPic').innerHTML = who ? SAGA.face(who) : ''; $('gtN').textContent = c ? c.name : ''; $('gtR').textContent = c ? c.role : ''; $('gtS').textContent = ln[1];
    if (TK.pick) TK.opts.forEach((o, k) => {
      const b = document.createElement('button'), can = canPay(o), amt = o.cost || o.show || 0, t = document.createElement('b'), em = document.createElement('em'), sm = document.createElement('small'); b.type = 'button'; b.className = (k === TK.sel ? 'sel' : '') + (can ? '' : ' no');
      t.textContent = o.label; em.textContent = shy(o) ? 'not yet' : o.cost ? money(o.cost) : o.show ? 'needs ' + money(o.show) : o.gain ? '+' + money(o.gain) : 'no charge'; em.className = o.gain ? 'in' : amt ? '' : 'free'; sm.textContent = can ? (o.note || '') : shy(o) ? SAGA.CAST[o.needs[0]].name + ' does not trust you that far yet: ' + lvl(o.needs[0]) + ' of 5, and this takes ' + o.needs[1] + '. Esc leaves it for another day' : 'You are ' + money(amt - s.cash) + ' short'; b.append(t, em); if (sm.textContent) b.appendChild(sm);
      b.addEventListener('click', () => { if (k === TK.sel) talkGo(); else { TK.sel = k; talkDraw(); } }); O.appendChild(b);
    });
    const o = TK.pick ? TK.opts[TK.sel] : null; $('gtGo').disabled = !!o && !canPay(o);
    $('gtGoT').textContent = o ? (shy(o) ? 'Not yet' : !canPay(o) ? 'Not enough' : o.cost ? 'Pay ' + money(o.cost) : 'Choose') : last && (TK.tail || !TK.opts) ? 'Done' : 'Go on';
    $('gtSkipT').textContent = TK.pick ? 'Not now' : 'Skip'; $('gtSkip').style.display = TK.pick || !last ? '' : 'none';
    $('gtCash').textContent = TK.pick && TK.opts.some(q => q.cost || q.show || q.gain) ? 'You have ' + money(s.cash) : ''; $('gtTip').textContent = TK.pick && TK.opts.length > 1 ? 'Up and down to choose' : '';
  }
  function talkGo() {              // Enter, or the button: the next line; after the last one the choice, if there is one; at the choice, what is picked out
    if (!TK.open) return; const b = TK.b, s = S();
    if (TK.pick) {
      const o = TK.opts[TK.sel]; if (!canPay(o)) { chime([196]); return; } if (o.cost) s.cash -= o.cost; if (o.gain) { s.cash += o.gain; s.earned += o.gain; } chime(o.gain ? [1047, 1319] : o.cost ? [523, 392] : [523, 659]);
      Object.assign(TK, { opt: o, pick: false, tail: true, lines: (o.say || []).concat(b.after || []), i: 0 }); if (TK.lines.length) talkDraw(); else talkEnd(true); return;
    }
    if (TK.i < TK.lines.length - 1) { TK.i++; talkDraw(); } else if (TK.opts && !TK.tail) { TK.pick = true; TK.sel = Math.max(0, TK.opts.findIndex(canPay)); talkDraw(); } else talkEnd(true);
  }
  function talkSkip() {            // Esc: on to the end of what is being said; at a choice, away without choosing
    if (!TK.open) return; if (TK.pick) talkEnd(false); else if (TK.i < TK.lines.length - 1) { TK.i = TK.lines.length - 1; talkDraw(); } else talkGo();
  }
  function talkEnd(done) {         // it is over: had (the step is done, and the story map shows it), or left for later
    const b = TK.b, o = TK.opt, from = TK.from, s = S(); TK.open = false; TK.b = null; TK.el.classList.remove('show');
    if (!done) { if (from === 'world') { sub = 'roam'; keys.hand = false; document.body.classList.remove('cine'); for (const q in shown) delete shown[q]; } else $('stGo').focus({ preventScroll: true }); return; }
    s.tasks[b.t] = 1; s.task = null; s.st.jobs++; if (o) s.flags[b.t] = o.id; if (b.t === 'road' && o && o.id === 'lien') s.lien = 4500; STORE.save();
    const res = { kind: 'task', talk: true, n: STORY.indexOf(b), name: b.name, pay: o ? (o.gain || 0) - (o.cost || 0) : 0, quote: b.done, who: b.from, so: inWords(b.so), sum: !o ? '' : o.label + (o.label.indexOf('$') >= 0 ? '' : o.cost ? ', for ' + money(o.cost) : o.gain ? ', for ' + money(o.gain) : '') + '.' + (o.note ? ' ' + o.note + '.' : '') };
    if (from === 'map') { const mode = SM.mode; smHide(); RES = res; smOpen(mode); } else { RES = res; smOpen('done'); }
  }
  function talkKey(e) {            // the keys while somebody is speaking
    const c = e.code;
    if (c === 'Enter' || c === 'NumpadEnter' || c === 'Space') { if (e.target && e.target.tagName === 'BUTTON' && e.target.id === 'gtSkip') return; e.preventDefault(); if (!e.repeat) talkGo(); }
    else if (c === 'Escape') { e.preventDefault(); if (!e.repeat) talkSkip(); }
    else if (TK.pick && (c === 'ArrowUp' || c === 'KeyW' || c === 'ArrowDown' || c === 'KeyS')) { e.preventDefault(); TK.sel = clamp(TK.sel + (c === 'ArrowUp' || c === 'KeyW' ? -1 : 1), 0, TK.opts.length - 1); talkDraw(); }
    else if (c === 'Tab') e.preventDefault();
  }
  $('gtGo').addEventListener('click', talkGo); $('gtSkip').addEventListener('click', talkSkip);
  // ---- the people of the story (P on the story map): what is known of each so far, a line more with every step that tells something about them, and for some
  // of them something that money buys (p_ and its name, in what is owned)
  const FK = { el: $('gFolk'), open: false };
  const fileOf = c => (c.file || []).filter(q => q[0] === null || did(q[0])), perkOpen = c => !!c.perk && did(c.perk.after);
  const folkNews = () => { let n = 0; for (const k in SAGA.CAST) n += fileOf(SAGA.CAST[k]).length + (perkOpen(SAGA.CAST[k]) ? 1 : 0) + (SAGA.TRUST[k] && fileOf(SAGA.CAST[k]).length ? lvl(k) : 0); return n; };   // how much there is to read and to buy: more than when the page was last looked at puts a dot on its button
  function folkDraw() {
    const s = S(), G = $('gfG'), mk = (tag, cls, text) => { const e = document.createElement(tag); if (cls) e.className = cls; if (text !== undefined) e.textContent = text; return e; }; G.textContent = ''; $('gfCash').textContent = money(s.cash);
    for (const k in SAGA.CAST) {
      const c = SAGA.CAST[k], file = fileOf(c); if (k === 'You' || !file.length) continue; const a = mk('article'), pic = mk('div', 'pic'), ul = mk('ul', 'file'); pic.innerHTML = SAGA.face(k);
      file.forEach((q, i) => ul.appendChild(mk('li', i === file.length - 1 && i > 0 ? 'new' : '', q[1]))); a.append(pic, mk('h3', '', c.name), mk('p', 'role', c.role), ul);
      if (SAGA.TRUST[k]) { const n = lvl(k), row = mk('p', 'tr'), gv = mk('ul', 'gv'); for (let i = 0; i < 5; i++) row.appendChild(mk('i', i < n ? 'on' : '')); row.appendChild(mk('span', '', 'Trust · ' + n + ' of 5')); row.setAttribute('aria-label', 'Trust: ' + n + ' of 5');
        for (const g of SAGA.TRUST[k].gives) { const li = mk('li', n >= g[0] ? 'got' : '', g[1]); li.insertBefore(mk('b', '', String(g[0])), li.firstChild); gv.appendChild(li); } a.append(row, gv); }
      if (perkOpen(c)) { const p = c.perk, own = perk(p.id), box = mk('div', 'perk' + (own ? ' own' : '')), btn = mk('button', '', own ? 'Yours' : money(p.price)); btn.type = 'button'; btn.disabled = own || s.cash < p.price; btn.setAttribute('aria-label', p.name + (own ? ', yours' : ', ' + money(p.price))); btn.addEventListener('click', () => folkBuy(p)); box.append(mk('b', '', p.name), btn, mk('small', '', p.text)); a.appendChild(box); }
      G.appendChild(a);
    }
  }
  function folkBuy(p) { const s = S(); if (!FK.open || perk(p.id) || s.cash < p.price) { chime([196]); return; } s.cash -= p.price; s.own['p_' + p.id] = 1; chime([523, 659, 784]); STORE.save(); folkDraw(); $('gfBack').focus({ preventScroll: true }); }
  function folkOpen() { if (FK.open) return; audioKick(); FK.open = true; S().folk = folkNews(); folkDraw(); FK.el.classList.add('show'); $('gfG').scrollTop = 0; $('gfBack').focus({ preventScroll: true }); }
  function folkShut() { if (!FK.open) return; FK.open = false; FK.el.classList.remove('show'); STORE.save(); if (SM.open) { const c = S().cash; SM.cash = [c, c]; SM.cashShown = c; $('stCash').textContent = money(c); $('stFolk').classList.remove('new'); smSide(); $('stFolk').focus({ preventScroll: true }); } }
  function folkKey(e) { if (e.code === 'Escape' || e.code === 'KeyP') { e.preventDefault(); if (!e.repeat) folkShut(); } }   // (Tab and Enter are the browser's own: from button to button, and the one that has the focus)
  $('gfBack').addEventListener('click', folkShut); $('stFolk').addEventListener('click', folkOpen);
  // ---- the story so far, in plain words: what the player is after now, and what has happened, a chapter at a time. It comes up by itself the first time the story
  // map is shown in a chapter (so: at the very start, with where the story begins), and S on the map brings it back
  const SG = { el: $('gSaga'), open: false }, inWords = t => typeof t === 'function' ? t(F()) : t;   // (some of it turns on what was chosen)
  const aimNow = () => { const ch = chapterNow(); if (ch >= SAGA.ARC.length) return SAGA.DONE; let t = ''; for (const q of SAGA.ARC[ch].aim) if (q[0] === null || did(q[0])) t = q[1]; return t; };   // what the player is after, as far as the story has got
  function sagaDraw() {            // the chapter just finished (at the very start: where the story begins), then what the player is after now, then everything before that, in order
    const A = SAGA.ARC, ch = Math.min(A.length, chapterNow()), over = ch === A.length, G = $('gaG'), mk = (tag, cls, text) => { const e = document.createElement(tag); if (cls) e.className = cls; if (text !== undefined) e.textContent = text; return e; };
    const add = (kick, name, text) => { const a = mk('article'); a.append(mk('p', 'kick', kick), mk('h3', '', name), mk('p', 'txt', text)); G.appendChild(a); };
    $('gaT').textContent = !ch ? 'The story' : over ? 'The whole story' : 'The story so far'; $('gaAt').textContent = over ? 'All ' + A.length + ' chapters' : 'Chapter ' + (ch + 1) + ' of ' + A.length + ' · ' + SAGA.CHAPTERS[ch];
    $('gaLK').textContent = !ch ? 'Before the story' : (over ? 'How it ended' : 'What just happened') + ' · Chapter ' + ch; $('gaLT').textContent = ch ? SAGA.CHAPTERS[ch - 1] : 'Eight months ago'; $('gaLast').textContent = ch ? inWords(A[ch - 1].so) : SAGA.BEFORE;
    $('gaNK').textContent = over ? 'Now' : 'What you are after now'; $('gaNow').textContent = aimNow(); G.textContent = ''; if (!ch) return;
    G.appendChild(mk('p', 'kick', 'Earlier')); add('Before the story', 'Eight months ago', SAGA.BEFORE); for (let k = 0; k < ch - 1; k++) add('Chapter ' + (k + 1), SAGA.CHAPTERS[k], inWords(A[k].so));
  }
  function sagaOpen() { if (SG.open) return; audioKick(); SG.open = true; sagaDraw(); SG.el.classList.add('show'); $('gaG').scrollTop = 0; $('gaBack').focus({ preventScroll: true }); }
  function sagaShut() { if (!SG.open) return; SG.open = false; SG.el.classList.remove('show'); if (SM.open) $('stGo').focus({ preventScroll: true }); }
  function sagaKey(e) { const c = e.code; if (c === 'Enter' || c === 'NumpadEnter' || c === 'Space' || c === 'Escape' || c === 'KeyS') { e.preventDefault(); if (!e.repeat) sagaShut(); } }
  $('gaBack').addEventListener('click', sagaShut); $('stSaga').addEventListener('click', sagaOpen);
  // =====================================================================================
  // The phone (P on the streets). The people met so far, and what each of them will do for the player, for a fee: Leo brings the car round, Dana draws the
  // police off, Nora's crews shut a road, Ines keeps a lawyer on call. The street stands still while it is out (90_main.js asks held). A favor: who does it;
  // min: the trust it takes (each level above that takes a tenth off the fee, to three tenths at the most); after: the step of the story at which they are
  // met; cool: how long, in seconds played, before it can be asked again; no(): why it cannot be asked just now, or ''; go(): doing it. ph keeps what has
  // been asked for and is still to come (gate, law), and when each favor can be asked again (t_ and its name).
  // =====================================================================================
  const PH = { el: $('gPhone'), open: false, sel: 0, rows: [], spec: null };   // spec: what it is showing: { kick, title, verb, rows(), none }. The phone itself is one such list (PHONE); 86_side.js has others (a rival's stakes)
  const CALLS = [
    { who: 'Leo', id: 'car', min: 1, after: 'open', cool: 120, fee: () => 300, name: 'Bring my car round', text: 'Your own car, looked over, on the street nearest you.',
      no: () => stars ? 'Not with the police after you' : !AFOOT ? (CUR.own ? 'You are sitting in it' : 'Get out of this one first') : CUR.own && CAR && !nocar && dist(CAR.x, CAR.z, P.x, P.z) < 40 ? 'Your car is right here' : '',
      go: () => fadeTo(() => { fetchOwn(curbBy(P.x, P.z)); hint('Leo left your car on the street beside you'); chime([523, 659]); }) },
    { who: 'Dana', id: 'decoy', min: 2, after: 'loop', cool: 240, fee: () => 400 * Math.max(1, stars), name: 'Draw them off', text: 'She takes two stars’ worth of police with her.',
      no: () => stars ? '' : 'Nobody is after you', go: () => { shed(2); say(stars ? 'Dana took most of them with her' : 'Dana has them. You are clear', 2.2); chime([523, 659, 784]); } },
    { who: 'Nora', id: 'gate', min: 2, after: 'road', cool: 0, fee: () => 1500, name: 'Shut the road behind me', text: 'The next time you leave town with the police after you, the road closes behind you. None of them follows.',
      no: () => S().ph.gate ? 'Her crews are standing by' : '', go: () => { S().ph.gate = 1; say('Nora’s crews are standing by on the roads out of town', 2.2); chime([523, 659]); } },
    { who: 'Ines', id: 'law', min: 1, after: 'ines', cool: 0, fee: () => 2500, name: 'A lawyer on call', text: 'The next time you are caught there is no bail, and nothing goes to the pound.',
      no: () => cleared() ? 'You are covered already' : S().ph.law ? 'One is on call already' : '', go: () => { S().ph.law = 1; say('A lawyer is on call', 2.2); chime([523, 659]); } },
  ];
  // A row: { id, who (whose picture, of the cast) or pic (one of its own), name, text, tag (what stands at its right: a price, as a rule), fee (taken when it is
  // asked), no (why it cannot be asked just now, or ''), go() }
  function callRows() {            // every favor of the people met so far, with what it costs this player and why it cannot be asked just now
    const s = S(), out = [];
    for (const c of CALLS) {
      if (!did(c.after)) continue; const fee = Math.round(c.fee() * (1 - 0.1 * Math.min(3, over(c.who, c.min))) / 10) * 10, wait = Math.ceil((s.ph['t_' + c.id] || 0) - s.played), lv = lvl(c.who);
      if (c.id === 'car' && s.cars.length) { const no = lv < c.min ? 'Leo does not trust you that far yet' : c.no() || (wait > 0 ? 'Again in ' + Math.floor(wait / 60) + ':' + String(wait % 60).padStart(2, '0') : ''); out.push({ id: 'car', who: 'Leo', name: 'Bring one of my cars round', text: 'Whichever you say, looked over, on the street nearest you.', tag: money(fee), no, go: () => garageOpen(curbBy(P.x, P.z), fee, null) }); continue; }   // (more than one car: which, is asked next, and paid for then)
      out.push({ id: c.id, who: c.who, name: c.name, text: c.text, fee, tag: money(fee), go: () => { if (c.cool) s.ph['t_' + c.id] = Math.round(s.played + c.cool); trust(c.who, 1); c.go(); },
        no: lv < c.min ? SAGA.CAST[c.who].name + ' does not trust you that far yet: ' + lv + ' of 5, and this takes ' + c.min : c.no() || (wait > 0 ? 'Again in ' + Math.floor(wait / 60) + ':' + String(wait % 60).padStart(2, '0') : '') });
    }
    return out;
  }
  const PHONE = { kick: 'Phone', title: 'Who to call', verb: 'Call', none: 'Nobody to call yet. The people you meet end up in here.', rows: () => SIDE.calls().concat(callRows()) };
  function phDraw() {
    const R = $('phR'), s = S(), rows = PH.rows = PH.spec.rows(), mk = (tag, cls, text) => { const e = document.createElement(tag); if (cls) e.className = cls; if (text !== undefined) e.textContent = text; return e; };
    for (const q of rows) if (!q.no && q.fee && s.cash < q.fee) q.no = 'You are ' + money(q.fee - s.cash) + ' short';
    PH.sel = clamp(PH.sel, 0, Math.max(0, rows.length - 1)); R.textContent = ''; $('phCash').textContent = money(s.cash); $('phK').textContent = PH.spec.kick; $('phT').textContent = PH.spec.title; $('phBackT').textContent = PH.spec === PHONE ? 'Put it away' : 'Not now';
    rows.forEach((q, k) => { const b = mk('button', 'row' + (k === PH.sel ? ' sel' : '') + (q.no ? ' no' : '')), pic = mk('span', 'pic'); b.type = 'button'; pic.innerHTML = q.who ? SAGA.face(q.who) : q.pic || '';
      if (q.head) R.appendChild(mk('p', 'head', q.head)); b.append(pic, mk('b', '', q.name), mk('span', 'fee', q.tag || ''), mk('small', '', (q.who ? SAGA.CAST[q.who].name + ' · ' : '') + (q.no || q.text))); b.addEventListener('click', () => { if (k === PH.sel) phGo(); else { PH.sel = k; phDraw(); } }); R.appendChild(b); if (k === PH.sel) b.scrollIntoView({ block: 'nearest' }); });
    if (!rows.length) R.appendChild(mk('p', 'none', PH.spec.none || ''));
    const q = rows[PH.sel]; $('phGo').disabled = !q || !!q.no; $('phGoT').textContent = !q || q.no ? 'Not now' : (q.verb || PH.spec.verb || 'Go') + (q.fee ? ' · ' + money(q.fee) : '');
  }
  function phGo() {                // Enter, or the button: what is picked out is asked for, and paid for if it has a price
    const q = PH.rows[PH.sel], s = S(); if (!PH.open || !q || q.no || s.cash < (q.fee || 0)) { chime([196]); return; }
    if (q.fee) { s.cash -= q.fee; pop('-' + money(q.fee) + '  ' + (q.who || q.name), true); } if (q.stay) { q.go(); STORE.save(); phDraw(); return; } phShut(); q.go(); STORE.save();   // (stay: the list is still wanted afterwards)
  }
  function phOpen(spec) { if (PH.open || !roam()) return; audioKick(); PH.open = true; PH.spec = spec || PHONE; PH.sel = 0; phDraw(); PH.sel = Math.max(0, PH.rows.findIndex(q => !q.no)); phDraw(); PH.el.classList.add('show'); $('phGo').focus({ preventScroll: true }); }
  function phShut() { if (!PH.open) return; PH.open = false; PH.el.classList.remove('show'); for (const q in shown) delete shown[q]; }
  function phKey(e) {              // the keys while the phone is out
    const c = e.code;
    if (c === 'Escape' || c === 'KeyP') { e.preventDefault(); if (!e.repeat) phShut(); }
    else if (c === 'Enter' || c === 'NumpadEnter' || c === 'Space') { if (e.target && e.target.tagName === 'BUTTON' && e.target.id === 'phBack') return; e.preventDefault(); if (!e.repeat) phGo(); }
    else if (c === 'ArrowUp' || c === 'KeyW' || c === 'ArrowDown' || c === 'KeyS') { e.preventDefault(); PH.sel = clamp(PH.sel + (c === 'ArrowUp' || c === 'KeyW' ? -1 : 1), 0, Math.max(0, PH.rows.length - 1)); phDraw(); }
    else if (c === 'Tab') e.preventDefault();
  }
  // ---- a business that is owned: its takings, and what money can still do for it
  const coin = '<svg viewBox="0 0 96 96" role="img" aria-label="Business"><circle cx="48" cy="48" r="48" fill="#c9a227"/><text x="48" y="67" font-size="54" font-weight="900" text-anchor="middle" fill="#fff" font-family="system-ui,sans-serif">$</text></svg>';
  function bizOpen(f) {
    phOpen({ kick: 'Yours · ' + TOWN_INFO[TOWN.id].name, title: f.name, verb: 'Pay', rows: () => {
      const s = S(), d = due(f), makes = 'It makes ' + money(rateOf(f)) + ' a minute, and holds ' + capOf(f) + ' minutes of it.', out = [{ id: 'take', pic: coin, name: 'Collect the takings', text: makes, tag: money(d), verb: 'Collect', no: d < 1 ? 'Nothing in the till yet. ' + makes : '', stay: true, go: () => collect(f) }];
      for (const u of UPS) { const lv = biz(f.id, u.id), max = lv >= u.k.length, cost = max ? 0 : Math.round(f.cost * u.k[lv] / 50) * 50;
        out.push({ id: u.id, pic: coin, name: u.name[max ? lv - 1 : lv], text: (max ? 'Done. ' : '') + u.text[max ? lv - 1 : lv], tag: max ? 'done' : money(cost), fee: cost, no: max ? 'Done already' : '', stay: true, go: () => { (s.biz[f.id] = s.biz[f.id] || {})[u.id] = lv + 1; chime([523, 659, 784]); } }); }
      return out; } });
  }
  // ---- the player's cars. One is in use (car, which is what Leo's garage works on); the rest stand in the garage (cars), as many as there is room for (room:
  // two to begin with; more is bought). Any of them can be brought round: to the curb at home (E there), or to wherever the player is (the phone, for Leo's
  // fee). A car taken from the street can be kept, at home: Leo makes it the player's own, body and all, for a part of what that body costs new
  const ROOM = [0, 0, 3000, 8000, 15000], carName = c => CARS[c.body].name + ' · ' + ENGINES[c.eng].name, paintName = c => (PAINTS.find(q => q[1] === c.color) || ['Its own color'])[0], rideOf = c => ({ car: c.body, color: c.color, kit: {} });
  const keepable = h => AFOOT && !!CAR && !nocar && !CUR.own && !CUR.cop && !CUR.lent && dist(CAR.x, CAR.z, h.cx, h.cz) < 45;   // a car from the street, standing outside the player's door
  function garageOpen(at, fee, home) {   // at: where the car picked out is brought ([x, z, heading]; null: the curb at home); fee: what that costs; home: the home it was opened at (else it is the phone)
    const bring = i => { const s = S(); if (i >= 0) { const c = s.cars[i]; s.cars[i] = s.car; s.car = c; refit(); } if (fee) { s.ph.t_car = Math.round(s.played + 120); trust('Leo', 1); }
      if (at) fadeTo(() => { fetchOwn(at); hint('Leo left your car on the street beside you'); chime([523, 659]); }); else { fetchOwn(); hint('Your car is at the curb'); chime([523, 659]); } };
    phOpen({ kick: 'Leo keeps them for you', title: 'Your cars', verb: 'Bring it', rows: () => {
      const s = S(), full = s.cars.length + 1 >= s.room, here = !at && CUR.own && !nocar && !!CAR && dist(CAR.x, CAR.z, home.cx, home.cz) < 45, hot = stars ? 'Not with the police after you' : '';
      const out = [{ id: 'car0', pic: GARAGE.icon(rideOf(s.car)), name: carName(s.car), text: paintName(s.car) + '. The one in use: what Leo’s garage works on.', tag: fee ? money(fee) : here ? 'here' : 'in use', fee, no: hot || (here ? 'It is at the curb already' : ''), go: () => bring(-1) }];
      s.cars.forEach((c, i) => out.push({ id: 'car' + (i + 1), pic: GARAGE.icon(rideOf(c)), name: carName(c), text: paintName(c) + '. In the garage.', tag: fee ? money(fee) : 'garage', fee, no: hot, go: () => bring(i) }));
      if (home && keepable(home)) { const b = CAR_TYPES[CUR.ti], cost = Math.max(200, Math.round(SHOP_BODY[b][0] * 0.4 / 50) * 50);
        out.push({ id: 'keep', pic: GARAGE.icon({ car: b, color: CUR.ride.color, kit: {} }), name: 'Keep the ' + carWord(b) + ' outside', text: 'Leo makes it yours: new plates, the biggest engine you own that fits, and a place in the garage.', tag: money(cost), fee: cost, verb: 'Keep it', no: hot || (full ? 'No room in the garage' : ''), stay: true,
          go: () => { s.own['c_' + b] = 1; s.cars.push({ body: b, eng: bestEng(b), color: CUR.ride.color, finish: 'gloss' }); unpark(CAR); CAR = null; hero.root.visible = false; hero.lights(0); nocar = true; CUR = { own: false, ride: null, cond: 1, hot: 0, cop: false, ti: 0 }; STREET.hold = false; chime([523, 659, 784]); } }); }
      if (home) out.push({ id: 'copy', pic: GARAGE.icon(rideOf(s.car)), name: 'Build another like the one in use', text: 'A second car, the same to begin with. Leo’s garage changes whichever is in use.', tag: 'free', verb: 'Build it', no: full ? 'No room in the garage' : '', stay: true, go: () => { s.cars.push(Object.assign({}, s.car)); chime([523, 659]); } });
      if (home && s.room < ROOM.length) out.push({ id: 'room', pic: coin, name: 'Room for ' + ['', '', 'a third', 'a fourth', 'a fifth'][s.room] + ' car', text: 'Leo clears a space. You have room for ' + s.room + '.', tag: money(ROOM[s.room]), fee: ROOM[s.room], verb: 'Pay', no: '', stay: true, go: () => { s.room++; chime([523, 659, 784]); } });
      if (home && full) s.cars.forEach((c, i) => out.push({ id: 'drop' + (i + 1), pic: GARAGE.icon(rideOf(c)), name: 'Let the ' + carName(c) + ' go', text: 'Out of the garage, to make room. Its body and engine stay yours to fit again.', tag: '', verb: 'Let it go', no: '', stay: true, go: () => { s.cars.splice(i, 1); chime([392]); } }));
      return out; } });
  }
  $('phGo').addEventListener('click', phGo); $('phBack').addEventListener('click', phShut);
  // ---- a game saved before the story grew keeps what it had got to: the talks that now come before that are taken as had, at no charge, and the roads it had been down stay open
  function carry() {
    const s = S(); if (window.TEST && TEST.cityQuiet && !s.tasks.open) s.tasks.open = 1;   // (a test that wants the streets without the opening call)
    if (s.sv === 2) return; s.sv = 2; let last = -1; STORY.forEach((b, i) => { if (beatDone(b)) last = i; });
    const DEF = { road: 'paid', crewone: 'solo', bail: 'cash', marco: 'none', ines: 'free', crewtwo: 'solo' };
    for (let i = 0; i < last; i++) { const b = STORY[i]; if (b.kind === 'talk' && b.t !== 'offers' && !s.tasks[b.t]) { s.tasks[b.t] = 1; if (DEF[b.t]) s.flags[b.t] = DEF[b.t]; } }   // (all but the last choice, which is theirs to make when they get to it)
    const WAS = { redmond: [20000, 'laundry'], bellevue: [75000, 'bigone'] };   // (how a road used to open: that much earned in all, or the story as it was at that town's chapter)
    for (const t in WAS) if (s.town === t || s.earned >= WAS[t][0] || did(WAS[t][1]) || STORY.some(b => b.j && jobOf(b).town === t && beatDone(b))) s.flags['gate_' + t] = 1;
    STORE.save();
  }
  // =====================================================================================
  // Leo's garage: where the money goes into the car. It is reached from the story map (G), from Leo's door on the street (the P on the map: E there, with nobody
  // after the car), and from the card of a job that asks for more engine than the car has. Four shelves: engines, cars (their bodies), parts and paint. What is
  // on them comes on sale chapter by chapter; what has been bought stays bought, and engines and bodies are swapped among those owned for nothing. On the left
  // the car as it would be with whatever is picked out, and what that would do to it; Leo has a word to say about each thing.
  // =====================================================================================
  const SH = { el: $('gShop'), tabs: $('gsTabs'), rows: $('gsRows'), open: false, from: '', tab: 0, sel: 0, items: [], cur: null, cb: null, btns: [], seen: 9 }, SH_TABS = ['Engines', 'Cars', 'Parts', 'Paint'];
  const LEO = { v4: 'Four cylinders and a turbo that whistles. It got you here. It won’t get you much further.', v6: 'Six cylinders. It’ll see the far side of 70, and nobody I know hands a job to anything less.', v8: 'Eight. This is what Redmond and Bellevue want to hear coming.', v10: 'Ten cylinders and no manners at all. Nothing in three towns stays with it.',
    color: 'Fresh paint. It won’t make it any faster, whatever anybody tells you.', finish: 'Same color, another finish. It’s your money.',
    hatch: 'Light, and quick to turn. It folds if you lean it on anything.', mini: 'Fits where nothing else does and turns inside its own shadow. Don’t hit anything in it.', sedan: 'Four doors and no surprises. It does everything well enough.', wagon: 'A sedan with a long roof. It carries the crew and whatever the crew is carrying.',
    van: 'Slow, tall and built like a wall. People get out of its way.', suv: 'Sits high and shrugs things off. You see the trouble coming over the roofs.', pickup: 'The heaviest thing I sell. It doesn’t go round traffic so much as through it.', offroad: 'A box on big tires. It treats a curb as a suggestion.',
    coupe: 'Low and wide, so it holds on in a corner. And there’s room under the hood for ten cylinders.', wedge: 'Lower, wider, and it sticks like nothing else here. This and the coupe are the only two I can get a V10 into. This is the one you want.' };
  const z60 = t => { let v = 0, n = 0; while (v < 26.8 && n < 4800) { v = Math.min(t.gov || 1e9, v + (t.acc * (1 - Math.pow(Math.min(1, v / t.vmax), 1.5)) - 0.22 - STREET_DRAG * v * v) / 240); n++; } return n / 240; };   // 0 to 60 mph, flat out on a level street (60_car.js, stepPlayer), in seconds
  // what a car can do, for the bars: [what, how much of the bar, in words, the number the two are compared by]
  function carStats(R) {
    const t = tuneOf(R), z = z60(t), top = ENGINES[t.engine].top, h = clamp(0.3 + 0.25 * (t.steer - 0.5) / 0.24 + 0.45 * (t.gk - 1) / 0.32, 0.04, 1), bk = clamp(t.bk - 0.45, 0.04, 1), st = clamp((t.kg / t.ak - 600) / 4000, 0.04, 1);
    return [['Top speed', top / 160, top + ' mph', top], ['0 to 60', clamp((8 - z) / 6.2, 0.04, 1), z.toFixed(1) + ' s', -z], ['Handling', h, (h * 10).toFixed(1), h], ['Brakes', bk, t.bk > 1.3 ? 'Race' : t.bk > 1.1 ? 'Sport' : 'Stock', t.bk], ['Strength', st, t.kg.toLocaleString('en-US') + ' kg' + (t.ak < 0.6 ? ', caged' : t.ak < 1 ? ', braced' : ''), st]];
  }
  const shopAll = () => { const out = []; for (const e in SHOP_ENG) if (SHOP_ENG[e][0]) out.push({ id: 'e_' + e, name: 'the ' + ENGINES[e].name, price: SHOP_ENG[e][0], ch: SHOP_ENG[e][1] }); for (const b in SHOP_BODY) if (SHOP_BODY[b][0]) out.push({ id: 'c_' + b, name: 'the ' + carWord(b), price: SHOP_BODY[b][0], ch: SHOP_BODY[b][1] }); for (const p in SHOP_PART) SHOP_PART[p].forEach((q, i) => out.push({ id: 'u_' + p + (i + 1), name: q[0].toLowerCase(), price: q[1], ch: q[2] })); return out; };   // everything with a price on it
  function shItems(tab) {          // what is on a shelf, and how each thing stands: 'on' in use, 'own' bought but not in use, 'buy' for sale and within reach, 'short' for sale and out of reach, 'lock' not for sale before a later chapter, 'wait' a second step before the first
    const s = S(), ch = reach(), c = s.car, out = [], st = (id, on, price, chap, wait) => on ? 'on' : id && owned(id) ? 'own' : chap > ch ? 'lock' : wait ? 'wait' : s.cash >= price ? 'buy' : 'short';
    if (tab === 0) for (const e in SHOP_ENG) { const price = leo(SHOP_ENG[e][0]), chap = SHOP_ENG[e][1], E = ENGINES[e]; out.push({ k: 'eng', v: e, id: 'e_' + e, name: E.top + ' mph', ic: E.name, sub: E.blurb.charAt(0).toUpperCase() + E.blurb.slice(1) + (e === 'v10' ? ' · coupe and sports car only' : ''), price, ch: chap, state: c.eng !== e && chap <= ch && !fits(c.body, e) ? 'nofit' : st('e_' + e, c.eng === e, price, chap) }); }
    else if (tab === 1) for (const b in SHOP_BODY) { const price = leo(SHOP_BODY[b][0]), chap = SHOP_BODY[b][1], B = CARS[b]; out.push({ k: 'body', v: b, id: 'c_' + b, name: B.name, sub: B.kg.toLocaleString('en-US') + ' kg · ' + B.blurb, price, ch: chap, state: st('c_' + b, c.body === b, price, chap) }); }
    else if (tab === 2) for (const p in SHOP_PART) SHOP_PART[p].forEach((q, i) => { const lv = partLvl(p); out.push({ k: 'part', v: p, lvl: i + 1, id: 'u_' + p + (i + 1), name: q[0], ic: i ? 'II' : 'I', sub: q[3], price: leo(q[1]), ch: q[2], state: lv > i ? 'on' : st('', false, leo(q[1]), q[2], lv < i) }); });
    else { const rs = leo(RESPRAY); for (const [name, col] of PAINTS) out.push({ k: 'color', v: col, name, price: rs, state: c.color === col ? 'on' : s.cash >= rs ? 'buy' : 'short' }); for (const f in FINISHES) out.push({ k: 'finish', v: f, name: FINISHES[f].name, price: rs, state: c.finish === f ? 'on' : s.cash >= rs ? 'buy' : 'short' }); }
    return out;
  }
  const shTry = it => { const R = myRide(); if (it && it.state !== 'on' && it.state !== 'nofit') { if (it.k === 'eng') R.engine = it.v; else if (it.k === 'body') { R.car = it.v; if (!fits(it.v, R.engine)) R.engine = bestEng(it.v); } else if (it.k === 'part') R.ups[it.v] = it.lvl; else if (it.k === 'color') R.color = it.v; else R.finish = it.v; } return R; };   // the car as it would be with this
  // the car in use can be put right here: a taken one gets new paint with it (and is no longer known to the police), the player's own is simply mended
  const fixWhat = () => SH.from !== 'world' || !on || AFOOT || nocar ? '' : !CUR.own && !CUR.cop && (CUR.cond < 0.995 || CUR.hot > 0) ? 'New paint and repairs' : CUR.cond < 0.995 ? 'Repairs' : '';
  function shDraw() {              // the whole screen again: the shelf, the car as it would be with what is picked out, and what the button would do
    const s = S(), c = s.car, ch = reach(), items = SH.items = shItems(SH.tab); SH.sel = clamp(SH.sel, 0, items.length - 1);
    const it = items[SH.sel], R1 = shTry(it), A = carStats(myRide()), B = carStats(R1), mk = (tag, cls, text) => { const e = document.createElement(tag); if (cls) e.className = cls; if (text !== undefined) e.textContent = text; return e; };
    const tagOf = q => q.state === 'on' ? (q.k === 'body' ? 'Driving' : q.k === 'color' || q.k === 'finish' ? 'On it' : 'Fitted') : q.state === 'own' ? 'Yours' : q.state === 'lock' ? 'Chapter ' + (q.ch + 1) : q.state === 'wait' ? 'After step I' : q.state === 'nofit' ? 'No fit' : money(q.price);
    $('gsT').textContent = CARS[c.body].name + ' · ' + ENGINES[c.eng].name; $('gsCash').textContent = money(s.cash);
    const fresh = shopAll().filter(q => q.ch > SH.seen && q.ch <= ch && !owned(q.id)).map(q => q.id);   // (what has come on sale since the garage was last looked round)
    SH.btns.forEach((q, k) => { q.setAttribute('aria-selected', String(k === SH.tab)); q.classList.toggle('new', k < 3 && fresh.some(id => id[0] === 'ecu'[k])); });
    const W = SH.rows; W.textContent = ''; W.className = 'rows' + (SH.tab === 3 ? ' paint' : '');
    const pick = k => { if (k === SH.sel) shAct(); else { SH.sel = k; shDraw(); } };
    if (SH.tab === 3) {
      const cols = mk('div', 'sws'), fins = mk('div', 'sws');
      items.forEach((q, k) => { const b = mk('button', (q.k === 'color' ? 'sw' : 'fin') + (k === SH.sel ? ' sel' : '') + (q.state === 'on' ? ' on' : ''), q.k === 'color' ? undefined : q.name); b.type = 'button'; b.title = q.name; b.setAttribute('aria-label', q.name + (q.state === 'on' ? ', on the car' : '')); if (q.k === 'color') b.style.background = '#' + q.v.toString(16).padStart(6, '0'); b.addEventListener('click', () => pick(k)); (q.k === 'color' ? cols : fins).appendChild(b); });
      W.append(mk('h4', '', 'Color'), cols, mk('h4', '', 'Finish'), fins, mk('p', '', 'A respray is ' + money(leo(RESPRAY)) + ', whichever you pick. With the police after you it is a different job: drive in at Leo’s door (P on the map) with nobody watching.'));
    } else items.forEach((q, k) => {
      const b = mk('button', 'row ' + q.state + (k === SH.sel ? ' sel' : '')), ic = mk('span', 'ic' + (q.ic ? ' t' : ''), q.ic), mid = mk('span'), nm = mk('b', '', q.name);
      b.type = 'button'; if (!q.ic) ic.innerHTML = GARAGE.icon({ car: q.v, color: c.color, kit: {} }); if (fresh.indexOf(q.id) >= 0) nm.appendChild(mk('em', '', 'new'));
      mid.append(nm, mk('small', '', q.sub)); b.append(ic, mid, mk('span', 'tag ' + q.state, tagOf(q))); b.addEventListener('click', () => pick(k)); W.appendChild(b); if (k === SH.sel) SH.cur = b;
    });
    if (SH.cur && SH.tab !== 3) SH.cur.scrollIntoView({ block: 'nearest' });
    $('gsPic').innerHTML = GARAGE.icon(R1, true);
    // what it would do
    const D = $('gsBars'), diff = []; D.textContent = '';
    A.forEach((a, k) => { const b = B[k], bar = mk('dd', 'bar'), lo = Math.min(a[1], b[1]), up = b[3] > a[3] + 1e-6, down = b[3] < a[3] - 1e-6, i = mk('i'), u = mk('u', down ? 'less' : ''); i.style.width = (lo * 100).toFixed(1) + '%'; u.style.left = (lo * 100).toFixed(1) + '%'; u.style.width = (Math.abs(b[1] - a[1]) * 100).toFixed(1) + '%'; bar.append(i, u);
      D.append(mk('dt', '', a[0]), bar, mk('dd', 'val' + (up ? ' up' : down ? ' down' : ''), b[2])); if (up || down) diff.push(a[0].toLowerCase() + (k === 1 ? ' in ' : ' ') + b[2].toLowerCase()); });
    const st = it.state, what = it.k === 'eng' ? 'the ' + ENGINES[it.v].name : it.k === 'body' ? 'the ' + carWord(it.v) : it.k === 'part' ? it.name.toLowerCase() : it.name.toLowerCase() + (it.k === 'color' ? ' paint' : ' finish');
    $('gsWhat').textContent = st === 'nofit' ? 'The ' + ENGINES[it.v].name + ' does not fit the ' + carWord(c.body) + '.' : st === 'on' ? 'As it stands: ' + carText() + ', ' + PAINTS.reduce((a, q) => q[1] === c.color ? q[0].toLowerCase() : a, 'its own color') + (c.finish !== 'gloss' ? ', ' + c.finish : '') + '.' : 'With ' + what + (it.k === 'part' ? ': ' + it.sub.charAt(0).toLowerCase() + it.sub.slice(1) : diff.length ? ': ' + diff.join(', ') + '.' : '.') + (it.k === 'body' && R1.engine !== c.eng ? ' The ' + ENGINES[c.eng].name + ' will not go in: it gets the ' + ENGINES[R1.engine].name + '.' : '');
    // Leo
    const base = it.k === 'eng' || it.k === 'body' ? LEO[it.v] : it.k === 'part' ? SHOP_PART[it.v][it.lvl - 1][4] : LEO[it.k];
    const line = st === 'nofit' ? 'Ten cylinders won’t go under the hood of a ' + carWord(c.body) + '. Bring me the coupe or the sports car, and we’ll talk.' : st === 'lock' ? 'Not on my shelf before chapter ' + (it.ch + 1) + ', ' + MISSION.CHAPTERS[it.ch] + '.' : st === 'wait' ? 'One step at a time. The ' + SHOP_PART[it.v][0][0].toLowerCase() + ' first.' : st === 'short' ? base + ' Come back with ' + money(it.price - s.cash) + ' more.' : st === 'own' ? base + ' It’s yours already: swapping costs nothing.' : st === 'on' && it.k !== 'eng' && it.k !== 'body' ? (it.k === 'part' ? 'Already on the car. ' + base : 'That’s what’s on it now.') : base;
    const Q = $('gsSay'); Q.textContent = '“' + line + '”'; Q.appendChild(mk('cite', '', 'Leo, mechanic'));
    // the buttons
    const go = $('gsGo'), can = st === 'buy' || st === 'own', fx = fixWhat(); go.disabled = !can;
    $('gsGoT').textContent = st === 'own' ? (it.k === 'body' ? 'Drive it' : 'Fit it') : st === 'on' ? tagOf(it) : st === 'lock' ? 'Chapter ' + (it.ch + 1) : st === 'wait' ? 'After step I' : st === 'nofit' ? 'Does not fit' : (it.k === 'color' || it.k === 'finish' ? 'Respray · ' : 'Buy · ') + money(it.price);
    $('gsFix').style.display = fx ? '' : 'none'; if (fx) { $('gsFixT').textContent = fx + ' · ' + money(sprayCost()); $('gsFix').disabled = s.cash < sprayCost(); }
  }
  function shAct() {               // Enter, or the button: buy what is picked out (and put it on the car), or fit what is owned already
    const it = SH.items[SH.sel], s = S(); if (!SH.open || !it) return; const st = it.state;
    if (st !== 'buy' && st !== 'own') { chime([196]); return; }
    if (st === 'buy') { if (s.cash < it.price) return; s.cash -= it.price; if (it.id) s.own[it.id] = 1; chime([523, 659, 784]); const cb = $('gsCash'); cb.classList.remove('spent'); void cb.offsetWidth; cb.classList.add('spent'); } else chime([523, 659]);
    if (it.k === 'eng') { s.car.eng = it.v; engineRev(it.v); } else if (it.k === 'body') { s.car.body = it.v; if (!fits(it.v, s.car.eng)) s.car.eng = bestEng(it.v); } else if (it.k === 'color') s.car.color = it.v; else if (it.k === 'finish') s.car.finish = it.v;
    STORE.save(); refit(); shDraw();
  }
  function shFix() {               // R, or its button: the car in use put right (and a taken one given another color)
    const s = S(), n = sprayCost(); if (!SH.open || !fixWhat()) return; if (s.cash < n) { chime([196]); return; }
    s.cash -= n; CUR.cond = 1; CUR.hot = 0; STREET.hold = false; if (!CUR.own && !CUR.cop) { let c; do { c = CAR_COLORS[Math.floor(rnd() * CAR_COLORS.length)]; } while (c === CUR.ride.color); CUR.ride.color = c; paintLike(hero.paintMat, CUR.ride); }
    chime([659, 784, 1047]); STORE.save(); shDraw();
  }
  function shTab(k) { SH.tab = (k + SH_TABS.length) % SH_TABS.length; const it = shItems(SH.tab); SH.sel = Math.max(0, it.findIndex(q => SH.tab === 2 ? q.state !== 'on' : q.state === 'on')); shDraw(); }   // another shelf: it opens on what the car has (the parts: on the first it has not)
  function refit() {               // what has just been bought or fitted, on the player's own car wherever it stands
    const R = myRide(); if (!on) return;
    if (sub === 'job' || (CUR.own && !nocar)) {   // it is the car in use: being driven, or standing where the player got out of it (in a job it always is)
      const foot = AFOOT && ME.hero === hero; if (foot) { hero.hb = ME.hb; hero.tune = ME.tune; }   // (on foot the car has lent the figure its place in the sums: it has its own size back for the change, and lends it again)
      setRide(R);
      if (foot) { ME.hero = hero; ME.hb = hero.hb; ME.tune = hero.tune; hero.hb = { w: 0.28, l: 0.3 }; hero.tune = Object.assign({}, ME.tune, { kg: 85 }); hero.lights(0); }
    } else {                       // the player is in some other car, or has none: the plans change, and so does the car itself if it is standing somewhere as the one before this
      Object.assign(RIDE, R);
      if (SPARE && SPARE.own) { const old = SPARE.car, c = buildCar(RIDE); c.root.position.copy(old.root.position); c.root.rotation.y = old.root.rotation.y; (old.root.parent || world).add(c.root); dropHero(old); unhook(c); SPARE.car = c; }
    }
  }
  function shopOpen(from, cb) {   // from: 'map' (the story map), 'world' (at Leo's door), 'job' (the card of a job that wants more car)
    if (SH.open) return; audioKick(); const s = S(), b = beat(), m = b && b.j ? jobOf(b) : null;
    SH.open = true; SH.from = from; SH.cb = cb || null; SH.tab = 0; $('gsK').textContent = 'Leo’s garage' + (over('Leo') ? ' · ' + 5 * over('Leo') + '% off, for you' : ''); $('gsTip').textContent = 'Left and right change the shelf, up and down what is on it';
    SH.seen = s.shop; s.shop = Math.min(9, Math.max(s.shop, reach())); SH.sel = Object.keys(SHOP_ENG).indexOf(m && !engOK(m.need) ? m.need : s.car.eng);   // (the garage opens on the engines: on the one the next job wants, if the car has not got it)
    if (from === 'world') { sub = 'shop'; ME.v = 0; for (const k in keys) keys[k] = false; keys.hand = true; }
    shDraw(); SH.el.classList.add('show'); $('gsGo').focus({ preventScroll: true });
  }
  function shopShut() {
    if (!SH.open) return; SH.open = false; SH.el.classList.remove('show'); const cb = SH.cb, from = SH.from; SH.cb = null; STORE.save();
    if (from === 'world') { sub = 'roam'; keys.hand = false; for (const q in shown) delete shown[q]; }
    if (SM.open) { const c = S().cash; SM.cash = [c, c]; SM.cashShown = c; $('stCash').textContent = money(c); $('stRank').textContent = rank()[1] + ' · ' + carText().replace(',', ''); smSide(); smTease(); $('stGar').focus({ preventScroll: true }); }   // (back on the story map: its money and what it says of the car are brought up to date)
    if (cb) cb();
  }
  function shKey(e) {              // the keys while the garage is up
    const c = e.code, T = SH_TABS.length;
    if (c === 'Escape' || (c === 'KeyG' && SH.from === 'map')) { e.preventDefault(); if (!e.repeat) shopShut(); }
    else if (c === 'Enter' || c === 'NumpadEnter' || c === 'Space') { if (e.target && e.target.tagName === 'BUTTON' && (e.target.id === 'gsBack' || e.target.id === 'gsFix')) return; e.preventDefault(); if (!e.repeat) shAct(); }
    else if (c === 'Tab') { e.preventDefault(); if (!e.repeat) shTab(SH.tab + (e.shiftKey ? T - 1 : 1)); }
    else if (c === 'ArrowLeft' || c === 'KeyA') { e.preventDefault(); shTab(SH.tab + T - 1); }
    else if (c === 'ArrowRight' || c === 'KeyD') { e.preventDefault(); shTab(SH.tab + 1); }
    else if (c === 'ArrowUp' || c === 'KeyW') { e.preventDefault(); SH.sel = Math.max(0, SH.sel - 1); shDraw(); }
    else if (c === 'ArrowDown' || c === 'KeyS') { e.preventDefault(); SH.sel = Math.min(SH.items.length - 1, SH.sel + 1); shDraw(); }
    else if (c === 'KeyR') { e.preventDefault(); if (!e.repeat) shFix(); }
  }
  SH_TABS.forEach((name, k) => { const b = document.createElement('button'); b.type = 'button'; b.setAttribute('role', 'tab'); b.textContent = name; b.addEventListener('click', () => shTab(k)); SH.tabs.appendChild(b); SH.btns.push(b); });
  $('gsGo').addEventListener('click', shAct); $('gsFix').addEventListener('click', shFix); $('gsBack').addEventListener('click', shopShut);
  // What a job asks of the car that the car has not got -> [the short of it, the long of it], or null. (86_mission.js puts it on the job's card, and the story map beside the job)
  function lacks(m) {
    if (engOK(m.need)) return null; const s = S(), E = ENGINES[m.need], have = Object.keys(SHOP_ENG).find(e => owned('e_' + e) && ENGINES[e].top >= E.top), price = leo(SHOP_ENG[m.need][0]);
    return ['Needs a ' + E.name + ' or better', 'Your ' + carWord(s.car.body) + ' has the ' + ENGINES[s.car.eng].name + ' in it. ' + (have ? 'You own a ' + ENGINES[have].name + ': Leo fits it for nothing.' : 'Leo has the ' + E.name + ' for ' + money(price) + (s.cash < price ? ', and you are ' + money(price - s.cash) + ' short. There is money on the streets.' : '.'))];
  }
  function smTease() {             // on the story map, beside the garage's button: the most pressing thing money could do for the car just now
    const s = S(), ch = reach(), b = beat(), m = b && b.j ? jobOf(b) : null, T = $('stGarT'), fresh = shopAll().filter(q => q.ch > s.shop && q.ch <= ch && !owned(q.id)), lk = m ? lacks(m) : null;
    let text = '', cls = '';
    if (lk) { const have = Object.keys(SHOP_ENG).some(e => owned('e_' + e) && ENGINES[e].top >= ENGINES[m.need].top), price = leo(SHOP_ENG[m.need][0]); text = m.name + ' needs a ' + ENGINES[m.need].name + (have ? ': yours is on the shelf' : ' · ' + money(price) + (s.cash < price ? ', ' + money(price - s.cash) + ' to go' : '')); cls = 'want'; }
    else if (fresh.length) { text = 'New at Leo’s: ' + fresh.slice(0, 4).map(q => q.name.replace(/^the /, '')).join(', ') + (fresh.length > 4 ? ' and more' : ''); cls = 'fresh'; }
    else { const all = Object.keys(SHOP_ENG), nx = all[all.indexOf(all.filter(e => owned('e_' + e)).pop()) + 1]; if (nx) text = SHOP_ENG[nx][1] > ch ? 'The ' + ENGINES[nx].name + ' comes on sale in chapter ' + (SHOP_ENG[nx][1] + 1) : 'Next engine: the ' + ENGINES[nx].name + ' · ' + money(leo(SHOP_ENG[nx][0])) + (!fits(s.car.body, nx) ? ' · it goes in the coupe or the sports car' : s.cash >= leo(SHOP_ENG[nx][0]) ? ', and you have it' : ''); }   // (otherwise, what there is to save up for)
    T.textContent = text; T.className = 'gar' + (cls ? ' ' + cls : ''); $('stGar').classList.toggle('new', !!lk || fresh.length > 0);
  }
  SM.cv.addEventListener('click', e => { const n = smPinAt(e); if (n >= 0) smSelect(n); }); SM.cv.addEventListener('mousemove', e => { SM.cv.style.cursor = smPinAt(e) >= 0 ? 'pointer' : ''; });
  $('stGo').addEventListener('click', smGo); $('stAgain').addEventListener('click', smAgain); $('stBack').addEventListener('click', smBack); $('stGar').addEventListener('click', () => shopOpen('map'));
  el.btn.addEventListener('click', () => smOpen('menu'));
  // what 86_side.js (work on the side) is lent of all this
  const LEND = { S, money, pay, hint, say, later, trust, over, lvl, did, bump, crime, shed, open, drive, unlend, seat, park, ring, icon, panel: phOpen, looks: LOOKS, stars: () => stars, cur: () => CUR, own: () => CUR.own && !nocar, chapter: () => chapterNow(), layout: () => LAY[TOWN.id], group: () => GRP[TOWN.id].G, biz, reopen, fronts: () => fronts(), frontName: id => { const p = id.split('_'); return FRONTS[p[1]][+p[0].slice(1)][0]; }, voss: () => did('paytwo') && F().offers !== 'diaz' && F().offers !== 'vince' && F().xend !== 'diaz', asked: () => { const b = beat(), t = S().task; return b && b.t && t && t.id === b.t ? b.kind : ''; }, redress: () => dress(),
    noGps: () => { gps = -1; ahead = false; }, fade: f => { if (fading) return false; fadeTo(f); return true; } };   // (fade: through black, if the screen is not on its way there already -> whether it is now)
  return { passed, barred, ready, board, alight, opensIn, wanted: () => on && stars > 0, working: () => on && SIDE.busy(), held: () => PH.open, mapOpen: () => SM.open || SH.open || TK.open || FK.open || SG.open || PH.open, covered: () => SM.open, mapKey: e => { if (PH.open) phKey(e); else if (TK.open) talkKey(e); else if (SG.open) sagaKey(e); else if (FK.open) folkKey(e); else if (SH.open) shKey(e); else smKey(e); }, crew, jobNote, jobLost, lacks: m => on ? lacks(m) : null, garage: cb => shopOpen('job', cb), enter, begin, leave, update, walk, cam, key, cardKey, mini, map, shutText, job: startJob, jobOver, jobPay, homeText, ranRed: () => { if (roam() && !stars && copNear(40)) crime(1, 'A patrol car saw you run the light'); }, cash: () => money(S().cash), on: () => on, roam, fading: () => fading, done: () => on && (!!cut || sub === 'busted' || sub === 'wrap'),
    spots, mapKeys, crime, pay, layout: () => LAY[TOWN.id], STORY, SHOP: { eng: SHOP_ENG, body: SHOP_BODY, part: SHOP_PART }, state: () => ({ on, sub, shop: SH.open ? SH.from + ':' + SH_TABS[SH.tab] + ':' + SH.sel : '', ride: S().car.body + '/' + S().car.eng + '/' + partLvl('tires') + partLvl('brakes') + partLvl('frame'), talk: TK.open ? TK.b.t + ':' + (TK.pick ? 'pick' : TK.tail ? 'tail' : 'say') + ':' + TK.i + '/' + TK.lines.length : '', folk: FK.open, saga: SG.open, side: SIDE.state(), heat: HEAVY.state(), phone: PH.open ? PH.rows.map(q => q.id + ':' + (q.fee || 0) + ':' + (q.no ? 'no' : 'ok')).join(' ') || 'none' : '', lv: Object.keys(SAGA.TRUST).map(w => w + lvl(w)).join(' '), meet: LAY[TOWN.id] && LAY[TOWN.id].meet ? [LAY[TOWN.id].meet.x, LAY[TOWN.id].meet.z] : null, map: SM.open ? SM.mode : '', res: RES ? RES.kind + ':' + RES.name : '', beat: beatAt(), ch: chapterNow(), task: S().task ? S().task.id + ':' + S().task.n : '', line: storyLine(), town: TOWN.id, afoot: AFOOT, stars, cash: S().cash, earned: S().earned, near: Math.round(near), lostT: +lostT.toFixed(1), pin: +pin.toFixed(2), police: TRAF.chase.n, cops: COPS.length, seen: inSight, met, seenT: +seenT.toFixed(1), car: nocar ? 'none' : CUR.own ? 'own' : CUR.cop ? 'police' : 'taken', cond: +CUR.cond.toFixed(2), parked: !!CAR, carAt: CAR ? [CAR.x, CAR.z, CAR.h] : null, spare: SPARE ? (SPARE.own ? 'own' : 'taken') : '', act: ME.act ? ME.act.text : '', down: ME.down, reach: N.car ? N.car.k : '', shown: Object.keys(GRP).filter(k => GRP[k].G.visible).join('+'), can: N.act ? N.act.k : '', cut: cut ? cut.kind : '', van: VAN ? (VAN.open ? 'open' : 'out') : '', bags: VAN ? VAN.bags.map(b => [b.x, b.z]) : [], x: +P.x.toFixed(1), z: +P.z.toFixed(1) }) };
})();
