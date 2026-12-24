// =====================================================================================
// Main loop
// =====================================================================================
setTOD(TEST.tod || 'sunset');                   // everything starts at sunset; T cycles on to night and day
HOME.labels();
if (TEST.keys) Object.assign(keys, TEST.keys);
if (TEST.noShadow) { renderer.shadowMap.enabled = false; sunLight.castShadow = sunFar.castShadow = sunFar.visible = false; }
if (TEST.hide) for (const id of ['tl', 'btns', 'help', 'mini', 'speedo', 'note', 'nav', 'race']) $(id).style.display = 'none';
if (TEST.dest) console.log('NAV go ' + NAV.goName(TEST.dest) + ' ' + JSON.stringify(NAV.state()));
if (TEST.reach) console.log('REACH ' + JSON.stringify(NAV.reachAll()));
if (TEST.snap !== undefined) { const q = NAV.at(TEST.snap); if (q) { P.x = q[0]; P.z = q[1]; P.h = q[2] * D2R; camInit = false; } }
if (TEST.cam) $('bCam').firstChild.textContent = 'Camera: ' + CAM_NAMES[camMode].toLowerCase();
{
  let last = performance.now(), simT = TEST.t0 || 0, frames = 0, miniTick = 0, opened = false;
  function step(dt) {
    if (CITY.held()) return;   // (the phone is out, 86_city.js: the street waits)
    simT += dt; if (MODE === 'race') { DEBRIS.clear(); SKID.clear(); SMOKE.clear(); RACE.update(dt); updatePlayer(dt); RACE.after(dt); return; }   // the circuit runs its own little world; the town waits
    if (LRT.on()) { LRT.step(dt, simT); return; }   // (on the train, 88_ride.js: the town goes on without the player)
    updateSignals(simT); DYN.length = 0;
    if (TEST.keysUntil && simT > TEST.keysUntil) { for (const k in keys) keys[k] = false; TEST.keysUntil = 0; }
    TRAF.update(dt, simT); PEDS.update(dt, simT); updateRail(dt, simT); updatePlayer(dt); PLATFORM.step(dt, simT); WRECK.update(dt); DEBRIS.update(dt); SKID.update(dt); SMOKE.update(dt); WAYS.step(dt); NAV.update(dt, simT); HUNT.update(dt); CHASE.update(dt); MISSION.update(dt); CITY.update(dt); FOOT.update(dt); INSIDE.update(dt); DWELL.update(dt); SEATED.update(dt); DINE.update(dt); ROOMTONE.update(dt);
  }
  function simLog() { let bad = 0, mv = 0, stuck = 0; for (const c of TRAF.cars) { if (!isFinite(c.x + c.z + c.v + c.s)) bad++; if (c.v > 0.5) mv++; if (c.stuck > 15) stuck++; } console.log('SIM t=' + simT.toFixed(0) + ' player=' + P.x.toFixed(1) + ',' + P.z.toFixed(1) + ' v=' + P.v.toFixed(1) + ' cars=' + TRAF.cars.length + ' moving=' + mv + ' longstuck=' + stuck + ' bad=' + bad + ' pedsOnRoad=' + PEDS.list.filter(p => p.road).length + ' pedsWaiting=' + PEDS.list.filter(p => p.hold).length + ' nav=' + JSON.stringify(NAV.state()) + ' | ' + $('navA').textContent + ' | ' + $('navB').textContent); }
  if (TEST.simSteps) { for (let i = 1; i <= TEST.simSteps; i++) { step(1 / 30); if (i % (TEST.logEvery || 300) === 0) simLog(); } }
  if (TEST.dump) { console.log('PEDS ' + PEDS.list.slice(0, 10).map(p => p.x.toFixed(1) + ',' + p.z.toFixed(1) + ',' + (p.h / D2R).toFixed(0)).join(' | ')); console.log('CARS ' + TRAF.cars.slice(0, 10).map(c => c.x.toFixed(1) + ',' + c.z.toFixed(1) + ',' + (c.h / D2R).toFixed(0)).join(' | ')); }
  let homeK = MODE === 'home' ? 1 : 0;      // (the street behind the menu is drawn a little brighter)
  // in the woods the picture is taken for the shade under the trees, which an eye gets used to within a second or so
  let woodK = 0; const woodP = new THREE.Vector3(1e9, 0, 0);
  function woods(dt) {
    const p = camera.position; let s = 0; if (world.visible && p.y < 20) for (const q of [[0, 0], [6, 0], [-6, 0], [0, 6], [0, -6]]) s += woodsAt(-p.x + q[0], p.z + q[1]) / 5;
    s = clamp((s - 0.24) / 0.3, 0, 1) * clamp((20 - p.y) / 10, 0, 1); woodK += (s - woodK) * (p.distanceTo(woodP) > 30 ? 1 : Math.min(1, dt * 1.5)); woodP.copy(p);
  }
  const draw = () => { AROUND.frame(); INSIDE.glass(); INSIDE.hide(); POST.render(scene, camera, INTERIOR.view({ sun: sunDir, gain: (1 + 0.32 * homeK) * (1 + 1.1 * woodK), focus: DINE.frame() })); INSIDE.show(); };
  // The town the car stands in is built by now. The rest is made behind the loading screen (89_ready.js), so that nothing on the way to another town has to wait (a test page has the roads and only the town it starts in: it builds another when the car gets there)
  if (window.TEST && !TEST.warm) { while (ROADSIDE.build()); ROADSIDE.show(TOWN.id); } else READY.plan(() => { updateEnv(0, simT, -P.x, P.z); draw(); });
  const made = POST.ahead(scene, camera);      // (what the graphics driver has to make ready: asked for all at once, and the page stays awake while it works)
  function picture(now) {
    if (!frames && !made.ready()) { READY.step(now, true); last = now; return; }      // (meanwhile the other towns get on)
    if (!opened && frames >= 3 && !READY.step(now)) { last = now; return; }
    const raw = (now - last) / 1000; last = now; const dt = Math.min(0.05, Math.max(0.001, raw)); frames++; LRT.rest(dt);
    if (MODE === 'garage') { INSIDE.away(); GARAGE.update(dt, now / 1000); FX.garage(dt); audioUpdate(); GU.uHeadP.value.w = 0; GU.uWet.value = 0; GU.uLampK.value.set(0, 0, 0, 0); POST.render(GARAGE.scene, GARAGE.camera, GARAGE.look); }
    else {
      step(dt); if (LRT.on()) LRT.frame(Math.min(0.1, Math.max(0.001, raw))); else { if (MODE === 'home' || (MODE === 'race' && RACE.done())) HOME.view(dt * FX.spin()); else updateCamera(dt); FX.cam(Math.min(0.1, Math.max(0.001, raw))); } if (MODE === 'race') RACE.tags();   // the flight in, and the ride on the train, keep real time on slow machines
      if (TEST.eye) { const e = TEST.eye; camera.position.set(-e[0], e[1], e[2]); camera.lookAt(-e[3], e[4], e[5]); camera.fov = e[6] || 40; camera.updateProjectionMatrix(); }
      const away = LRT.on(); updateEnv(dt, simT, away ? camera.position.x : -P.x, away ? camera.position.z : P.z); GU.uWet.value = TOD.wet;
      if (MODE === 'drive' && !away) { LRT.signs(dt); updateHUD(dt, simT); if ((miniTick++ & 1) === 0) drawMini(); }
      else if (MODE === 'race') { updateDash(dt); if ((miniTick++ & 1) === 0) RACE.mini(); }
      audioUpdate(); INSIDE.frame(raw); WARES.frame(raw); DWELL.frame(raw); if (opened || window.TEST) ART.frame(raw);
      if (BIGMAP.isOpen() && frames % 3 === 0) BIGMAP.draw();
      if (MODE === 'drive' && frames % 2 === 0) BIGMAP.halfDraw(); BIGMAP.halfView();
      if (world.visible) { cullTown(INSIDE.through()); ROADSIDE.update(Math.min(0.1, Math.max(0.001, raw)), simT); ROADSIDE.cull(); SIGNWORK.update(Math.min(0.1, Math.max(0.001, raw))); } else { GU.uLampK.value.set(0, 0, 0, 0); ROADSIDE.away(); if (!away) RACE.cull(); }
      headLight(); homeK += ((MODE === 'home' ? 1 : 0) - homeK) * Math.min(1, raw * 2.5); woods(raw); draw();
    }
    if (opened) READY.rest(3); if (opened && (MODE === 'home' || MODE === 'drive' && Math.abs(P.v) < 0.05) && (!window.TEST || TEST.warm) && GARAGE.ahead(raw)) READY.rest(3, true);      // (the shaders of the garage, one at a time: 86_garage.js)
    if (!opened && frames >= 2 && READY.ready()) { opened = true; READY.open(); FX.begin(); SKINS.load(); if (PRESS) for (const t of PRESS.LIST) READY.first(typeof t === 'function' ? t : PRESS.sheet(t)); if (window.TEST && TEST.pick) NAV.open(); if (TEST.hide) $('load').style.display = 'none'; }
    if (frames === 3 && TEST.find) for (const t of TEST.find) console.log('FIND ' + JSON.stringify(t) + ' -> ' + JSON.stringify(NAV.find(t)) + ' | ' + $('pickN').textContent);
    if (frames === 3 && TEST.type !== undefined) NAV.find(TEST.type);
    if (frames === 3 && TEST.bigmap) { BIGMAP.open(); if (typeof TEST.bigmap === 'string') BIGMAP.select(TEST.bigmap); console.log('BIGMAP open=' + BIGMAP.isOpen() + ' labels=' + JSON.stringify(BIGMAP.labels()) + ' canvas=' + $('mapC').width + 'x' + $('mapC').height + ' info=' + $('mapI').textContent); }
    if (TEST.css && frames === TEST.css) { for (const q of ['#home .signs', '#home h1', '#home .keys', '#home .chips']) { const e = document.querySelector(q), c = getComputedStyle(e), r = e.getBoundingClientRect(); console.log('CSS ' + q + ' display=' + c.display + ' opacity=' + c.opacity + ' anim=' + c.animationName + ' rect=' + Math.round(r.top) + '..' + Math.round(r.bottom) + ' inner=' + innerWidth + 'x' + innerHeight); } }
    if (TEST.probe && !TEST.probed && (TEST.probe === 'resize' ? frames === 3 : frames === TEST.probe)) {      // which parts of the HUD sit on top of each other at this window size: the town, a hunt, then the circuit
      TEST.probed = 1; const probe = () => {
      const Q = ['#blade', '#limit', '#note', '#nav', '#mini', '#speedo', '#help', '#hunt .tm', '#chase .tm', '#race .tl', '#race .tm', '#race .tw', '#race .lights', '#btns button'];
      const seen = e => { for (let p = e; p && p !== document.documentElement; p = p.parentElement) { const c = getComputedStyle(p); if (c.display === 'none' || c.visibility === 'hidden' || +c.opacity === 0) return false; } return true; };
      const look = tag => {
        for (const a of document.getAnimations()) { try { a.finish(); } catch (e) { } }
        const R = []; for (const q of Q) document.querySelectorAll(q).forEach(e => { const r = e.getBoundingClientRect(); if (r.width && r.height && seen(e)) R.push({ n: e.id ? '#' + e.id : q, l: r.left, t: r.top, r: r.right, b: r.bottom }); });
        const hits = []; for (let i = 0; i < R.length; i++) for (let j = i + 1; j < R.length; j++) { const a = R[i], b = R[j], w = Math.min(a.r, b.r) - Math.max(a.l, b.l), h = Math.min(a.b, b.b) - Math.max(a.t, b.t); if (w > 1 && h > 1) hits.push(a.n + ' x ' + b.n + ' ' + Math.round(w) + 'x' + Math.round(h)); }
        const off = R.filter(a => a.l < -1 || a.t < -1 || a.r > innerWidth + 1 || a.b > innerHeight + 1).map(a => a.n);
        console.log('PROBE ' + tag + ' ' + innerWidth + 'x' + innerHeight + '' + (TEST.probeAll ? ' | ' + R.map(a => a.n + '[' + [a.l, a.t, a.r, a.b].map(Math.round).join(',') + ']').join(' ') : ' | ' + R.length + ' parts') + ' | OVERLAPS: ' + (hits.join('; ') || 'none') + (off.length ? ' | OFF SCREEN: ' + off.join(', ') : ''));
      };
      const worst = () => { $('blade').textContent = 'Lakeshore Plaza Dr'; $('limit').classList.remove('none'); };
      worst(); $('note').textContent = 'Stop sign in 120 ft'; $('note').style.opacity = 1; $('nav').classList.add('on'); $('navA').textContent = 'Turn left on Lakeshore Plaza Dr'; $('navB').textContent = '350 ft · Hanuman Thai Cafe, 0.4 mi'; toggleHelp(false); look('town');
      toggleHelp(true); look('town with help'); toggleHelp(false); if ($('bMenu')) { $('bMenu').click(); look('town, menu ' + ($('btns').classList.contains('open') ? 'open' : 'not there')); if ($('btns').classList.contains('open')) $('bMenu').click(); }
      $('nav').classList.remove('on'); $('note').style.opacity = ''; HUNT.start(); for (let i = 0; i < 30; i++) step(1 / 30); worst(); look('hunt, count-in (' + HUNT.state().state + ')'); for (let i = 0; i < 200; i++) step(1 / 30); worst(); look('hunt (' + HUNT.state().state + ')'); HUNT.quit();
      CHASE.start(); for (let i = 0; i < 30; i++) step(1 / 30); worst(); look('pursuit, count-in (' + CHASE.state().state + ')'); for (let i = 0; i < 260; i++) step(1 / 30); worst(); look('pursuit (' + CHASE.state().state + ')'); CHASE.quit();
      HOME.set('race'); for (let i = 0; i < 100; i++) step(1 / 30); look('race, lights (' + RACE.state().state + ')'); for (let i = 0; i < 200; i++) step(1 / 30); look('race, running (' + RACE.state().state + ')');
      if ($('bMenu')) { $('bMenu').click(); look('race, menu ' + ($('btns').classList.contains('open') ? 'open' : 'not there')); if ($('btns').classList.contains('open')) $('bMenu').click(); }
      };
      if (TEST.probe === 'resize') addEventListener('resize', probe, { once: true }); else probe();   // a headless screenshot only takes the window to the size asked for at the very end, and says so with a resize
    }
    if (TEST.finish && frames === TEST.finish) for (const an of document.getAnimations()) { try { an.finish(); } catch (e) { } }   // (a picture taken by a headless browser catches the page's animations wherever they happen to be: they are run to their ends first)
    if (frames === 3 && TEST.mission !== undefined) { HOME.set('drive'); MISSION.begin(TEST.mission); }
    if (frames === 3 && TEST.menu) $('bMenu').click();
    if (frames === 3 && window.TEST_RUN) { void [onGround, onGroundS, groundS]; window.TEST_RUN(step); }   // a scenario written for one test run (tools/run.sh). (The names listed are the town's, kept in reach of such scenarios)
    if (frames === 3 && TEST.store) console.log('STORE ' + JSON.stringify(STORE.d) + ' ride=' + JSON.stringify(RIDE) + ' home=' + $('hRide').textContent + ' mode=' + MODE);
    if (frames === 3 && TEST.homesim) {
      const kd = (code, key) => window.dispatchEvent(new KeyboardEvent('keydown', { code, key: key || code, bubbles: true })), st = tag => console.log('HOMESIM ' + tag + ' mode=' + MODE + '/' + document.body.dataset.mode + ' picker=' + NAV.isOpen() + ' map=' + BIGMAP.isOpen() + ' hand=' + keys.hand + ' ride=' + RIDE.car + ',' + RIDE.color.toString(16) + ',' + RIDE.finish + ',' + RIDE.plate + ' id=' + RIDE.id + ' kit=' + Object.keys(RIDE.kit).join('+') + ' tune=' + hero.tune.acc + '/' + hero.tune.vmax + ' view=' + GARAGE.view() + '/' + GARAGE.sel() + ' card="' + $('gcKind').textContent + ' | ' + $('gcName').textContent + '" back=' + $('gBackT').textContent + ' heroIn=' + (hero.root.parent === world ? 'world' : 'elsewhere') + ' nav=' + NAV.state().state + '/' + (NAV.dest() ? NAV.dest().name : '-') + ' drive="' + document.querySelector('#hDrive .d').textContent + '" garage="' + $('hRide').textContent + '" exp=' + renderer.toneMappingExposure);
      st('start'); kd('KeyW'); st('W on home'); $('hGarage').click(); st('garage'); document.querySelector('#gRoster [data-id="skyway"]').click(); st('Skyway card'); kd('ArrowRight'); st('right: next in the row'); kd('ArrowDown'); st('down: a row of cards on'); kd('ArrowLeft'); kd('ArrowLeft'); st('left twice'); kd('ArrowUp'); kd('ArrowUp'); kd('ArrowUp'); st('up to the top row');
      document.querySelector('#gRoster [data-id="own"]').click(); st('Create your own'); document.querySelector('#gCars [data-car="suv"]').click(); st('suv'); document.querySelectorAll('#gPaints button')[6].click(); document.querySelector('#gFinish [data-f="matte"]').click(); st('teal matte');
      $('gPlate').value = 'eat out!!'; $('gPlate').dispatchEvent(new Event('input')); st('plate'); $('gOwnName').value = '  The   <b>Dinner</b> Wagon 3000 turbo  '; $('gOwnName').dispatchEvent(new Event('input')); st('named: own card reads "' + document.querySelector('#gRoster .own b').textContent + '"'); kd('ArrowRight'); st('right: next body'); kd('Escape'); st('esc: back to the lineup'); $('gcEdit').click(); st('Change it'); $('gBack').click(); st('Lineup button'); kd('ArrowLeft'); st('left: the van'); kd('ArrowRight'); st('right: own again'); kd('Escape'); st('esc to home');
      kd('KeyG'); st('G'); $('gDrive').click(); st('drive this car'); kd('Escape'); st('esc closes picker'); kd('KeyW'); st('W drives'); kd('Escape'); st('esc to home');
      kd('KeyS'); st('S does nothing now'); HOME.drive(); NAV.go(NAV.places[0]); st('picked a place'); $('bHome').click(); st('home button'); $('hDrive').click(); st('carry on'); kd('Escape'); kd('KeyF'); st('map from home'); kd('Escape'); st('map closed');
      $('hTime').click(); st('time'); $('hSound').click(); st('sound ' + $('hSound').textContent + '/' + $('bSnd').textContent + ' time ' + $('hTime').textContent + '/' + $('bTod').textContent);
      try { STORE.save(); console.log('HOMESIM stored=' + localStorage.getItem('kirkland-drive-1')); } catch (e) { console.log('HOMESIM storage unavailable: ' + e.message); }
    }
    if (TEST.animAt !== undefined && frames === (TEST.animFrame || 5)) for (const a of document.getAnimations()) { a.pause(); a.currentTime = TEST.animAt; }
    if (frames === 3 && TEST.racesim) { let lap = -9; for (let i = 1; i <= TEST.racesim * 30; i++) { step(1 / 30); const st = RACE.state(); if (st.lap !== lap || i % (TEST.racelog || 450) === 0 || st.state === 'done') { console.log('RACESIM t=' + (i / 30).toFixed(1) + ' ' + JSON.stringify(st)); lap = st.lap; if (st.state === 'done') { console.log('RACESIM result ' + $('rEndT').textContent + ' | ' + $('rEndS').textContent + ' | ' + [...$('rRows').children].map(li => li.textContent).join(' ; ') + ' | stored ' + JSON.stringify(STORE.d.race)); break; } } } }
    if (frames === 3 && TEST.asksim) {
      const st = tag => console.log('ASK ' + tag + ' | mode=' + MODE + ' open=' + RACE.asking() + ' q="' + $('rsT').textContent + '" ' + $('rsStep').textContent + ' opts=[' + [...$('rsOpts').children].map(b => (b.className ? '*' : '') + b.firstChild.textContent).join(', ') + '] back=' + $('rsBack').firstChild.textContent + ' focus=' + (document.activeElement && (document.activeElement.id || document.activeElement.textContent.slice(0, 12))) + ' race=' + RACE.state().state + ' lapN=' + $('rLapN').textContent + ' saved=' + JSON.stringify(STORE.d.race));
      const tg = () => document.activeElement && document.activeElement !== document.body ? document.activeElement : document.body, kd = code => tg().dispatchEvent(new KeyboardEvent('keydown', { code, key: code, bubbles: true, cancelable: true })), run = sec => { for (let i = 0; i < sec * 30; i++) step(1 / 30); };
      const kx = (code, o) => tg().dispatchEvent(new KeyboardEvent('keydown', Object.assign({ code, key: code, bubbles: true, cancelable: true }, o)));
      st('home'); kd('KeyR'); st('R'); kd('KeyG'); st('G while asking (ignored)'); kx('Tab'); st('Tab'); kx('Tab'); st('Tab'); kx('Tab'); st('Tab'); kx('Tab', { shiftKey: true }); st('Shift+Tab'); kx('Digit1', { repeat: true }); st('1 held down (ignored)'); kd('Escape'); st('Esc: cancelled'); $('hRace').click(); st('Race button'); kd('Digit2'); st('2'); kd('Escape'); st('Esc: back a question'); kd('ArrowDown'); st('arrow down'); kd('Digit1'); st('1: second question'); kd('Digit3'); st('3: only two answers, ignored'); kd('Digit1'); st('1 (opponents): third question'); kd('Escape'); st('Esc: back to who'); kd('Digit1'); kd('Digit3'); st('1, 3: off to the track against the others, Difficult');
      TEST.auto = true; run(85); console.log('ASK one lap done: ' + $('rEndK').textContent + ' | ' + $('rEndT').textContent + ' | ' + $('rEndS').textContent + ' | ' + [...$('rRows').children].map(li => li.textContent).join(' ; ') + ' | tower ' + [...$('rTower').children].map(li => li.children[2].textContent).join(','));
      $('rOpts').click(); st('Change the race'); kd('Digit2'); st('2 laps'); kd('Escape'); kd('Escape'); st('backed out: nothing changed'); $('rAgain').click(); st('race again'); run(2);
      $('rOpts').click(); st('Change the race'); $('rsOpts').children[2].click(); st('3 laps clicked'); $('rsOpts').children[1].click(); st('Yourself clicked: no third question, new race, solo=' + RACE.state().solo + ' body.solo=' + document.body.classList.contains('solo') + ' label=' + $('rPosL').textContent); run(8); st('8s on'); $('rHome').click(); st('home'); console.log('ASK home button reads: ' + $('hRaceD').textContent);
      $('hRace').click(); st('Race button again: 3 laps marked'); kd('Digit3'); st('3: Yourself marked'); kd('Digit1'); st('1 (opponents): the level last used is marked'); kd('Escape'); kd('Escape'); kd('Escape'); st('backed out');
    }
    if (frames === 3 && TEST.ask) { $('hRace').click(); for (let k = 1; k < TEST.ask; k++) document.activeElement.dispatchEvent(new KeyboardEvent('keydown', { code: k === 1 ? 'Digit2' : 'Digit1', key: k === 1 ? '2' : '1', bubbles: true, cancelable: true })); }
    if (frames === 3 && TEST.gsim) {
      const f = v => v.toFixed(2), row = tag => { const p = GARAGE.peek(); console.log('GSIM ' + tag + ' sel=' + GARAGE.sel() + ' | ' + p.map((q, i) => q && (q.k > 0.001 || Math.abs(q.x) < 7.5) ? i + ':' + f(q.x) + ',' + f(q.z) + (q.k > 0 ? ' k' + f(q.k) : '') + (q.lit ? '*' : '') + (q.on ? '' : ' hidden') : '').filter(Boolean).join('  ')); };
      const run = (sec, every, tag) => { for (let t = 0; t < sec - 1e-6; t += 1 / 60) { GARAGE.update(1 / 60, t); if (Math.round((t + 1 / 60) * 60) % Math.round(every * 60) === 0) row(tag + ' +' + f(t + 1 / 60)); } };
      row('open'); GARAGE.pickId('skyway'); run(1.2, 0.1, 'to Skyway'); GARAGE.step(1); run(0.9, 0.15, 'right'); GARAGE.step(1); GARAGE.step(1); GARAGE.step(1); run(1.2, 0.2, 'three quick rights'); GARAGE.pickId('own'); run(1.2, 0.3, 'own'); GARAGE.choose({ car: 'van' }); run(0.2, 0.2, 'own is now a van'); GARAGE.step(1); run(1.4, 0.35, 'right from the last wraps to the first');
      let worst = 9; GARAGE.pickId('market'); for (let n = 0; n < 40; n++) { GARAGE.step(n % 7 === 3 ? -1 : 1); for (let t = 0; t < 0.9; t += 1 / 60) { GARAGE.update(1 / 60, t); const p = GARAGE.peek().filter(q => q && q.on); for (let a = 0; a < p.length; a++) for (let b = a + 1; b < p.length; b++) worst = Math.min(worst, Math.hypot(p[a].x - p[b].x, p[a].z - p[b].z)); } }
      console.log('GSIM closest two cars ever came, center to center: ' + f(worst) + ' m');
    }
    if (frames === 3 && TEST.ghostsim) {
      const kept = () => (STORE.d.race.ghosts || []).map(g => g.t + ' ' + g.car + ' ' + g.p.length / 3 + 'pt').join(', ') || 'none';
      const st = tag => { const q = RACE.state(); console.log('GHOST ' + tag + ' | ' + q.state + ' lap=' + q.lap + ' t=' + q.t + ' ghosts=' + JSON.stringify(q.ghosts) + ' cars=' + q.gcar + ' show=' + JSON.stringify(q.gshow) + ' gaps=' + JSON.stringify(q.gaps) + ' at=' + JSON.stringify(q.gpos) + ' me=' + P.x.toFixed(1) + ',' + P.z.toFixed(1) + ' tape=' + q.tape + ' hud=[' + $('rPosL').textContent + ' ' + $('rPos').textContent + $('rOf').textContent + ($('rPos').className ? ' (' + $('rPos').className + ')' : '') + ' | ' + $('rTime').textContent + ' | ' + $('rBest').textContent + '] list=[' + [...$('rTower').querySelectorAll('li.gh')].filter(li => li.style.display !== 'none').map(li => li.textContent + (li.lastChild.className !== 'g' ? '(' + li.lastChild.className.slice(2) + ')' : '')).join(' ; ') + '] tags=[' + [...$('rTags').querySelectorAll('.ghost')].map(t => t.textContent + '@' + t.style.opacity).join(' ; ') + ']' + ($('rMsg').classList.contains('show') ? ' msg="' + $('rMsg').textContent + '"' : '')); };
      const run = (sec, every, tag) => { for (let i = 1; i <= sec * 30; i++) { step(1 / 30); updateCamera(1 / 30); RACE.tags(); if (i % Math.round(every * 30) === 0) st(tag + ' +' + (i / 30).toFixed(0) + 's'); if (RACE.state().state === 'done') break; } };
      const end = () => console.log('GHOST result: ' + $('rEndK').textContent + ' | ' + $('rEndT').textContent + ' | ' + $('rEndS').textContent + ' | ' + [...$('rRows').children].map(li => (li.className ? '*' : '') + li.textContent).join(' ; ') + ' | laps ' + JSON.stringify(RACE.state().lapTimes) + ' | kept: ' + kept() + ' | best lap on record ' + STORE.d.race.best);
      st('grid'); TEST.auto = 0.93; run(240, TEST.ghostsim, 'steady'); end();
      $('rAgain').click(); TEST.auto = true; run(240, TEST.ghostsim, 'quick'); end();
      $('rAgain').click(); TEST.auto = 0.9; run(240, TEST.ghostsim, 'slow'); end();
      $('rAgain').click(); TEST.auto = 0.97; run(240, TEST.ghostsim, 'middling'); end();
      try {
        STORE.save(); const was = STORE.d.race.ghosts, raw = localStorage.getItem('kirkland-drive-1'); STORE.d.race.ghosts = []; STORE.d.race.solo = false; STORE.load(); const now = STORE.d.race.ghosts;
        console.log('GHOST after a reload: ' + kept() + ' | same as kept: ' + (now.length === was.length && now.every((g, k) => g.t === was[k].t && g.p.length === was[k].p.length && g.p.every((v, i) => v === was[k].p[i]))) + ' solo=' + STORE.d.race.solo + ' saved size ' + raw.length + ' bytes');
        const j = JSON.parse(raw); j.race.ghost = j.race.ghosts[1]; delete j.race.ghosts; localStorage.setItem('kirkland-drive-1', JSON.stringify(j)); STORE.d.race.ghosts = []; STORE.load(); console.log('GHOST from a save made when one lap was kept: ' + kept());
        j.race.ghosts = [was[2], { t: 50, car: 'sedan', c: 1, p: [1, 2] }, was[0], null, was[1], was[0]]; localStorage.setItem('kirkland-drive-1', JSON.stringify(j)); STORE.d.race.ghosts = []; STORE.load(); console.log('GHOST from a save out of order, with a bad tape and too many: ' + kept());
        localStorage.setItem('kirkland-drive-1', raw); STORE.load(); HOME.set('home'); $('hRace').click(); document.activeElement.dispatchEvent(new KeyboardEvent('keydown', { code: 'Digit1', key: '1', bubbles: true, cancelable: true })); console.log('GHOST the question reads: ' + [...$('rsOpts').children].map(b => b.textContent).join(' ; ')); document.activeElement.dispatchEvent(new KeyboardEvent('keydown', { code: 'Escape', key: 'Escape', bubbles: true, cancelable: true }));
      } catch (e) { console.log('GHOST reload check failed: ' + e.message); }
    }
    if (frames === 3 && TEST.ghostshot) {            // three laps taped at three paces, then a slower run, so that all three ghosts are ahead and strung out when the picture is taken
      const paces = TEST.ghostpaces || [1, 1, 0.985, 0.97]; for (let i = 0; i < 400 * 30; i++) { const q = RACE.state(); if (q.state === 'done') break; TEST.auto = paces[Math.min(q.lap, paces.length - 1)]; step(1 / 30); }
      $('rAgain').click(); TEST.auto = TEST.ghostpace || 0.955; for (let i = 0; i < TEST.ghostshot * 30; i++) { step(1 / 30); updateCamera(1 / 30); } console.log('GHOSTSHOT ' + JSON.stringify(RACE.state()).slice(0, 700));
    }
    if (frames === 2 && TEST.hunt) { HUNT.start(); if (TEST.hunt > 1) for (let i = 0; i < TEST.hunt * 30; i++) step(1 / 30); }
    if (frames === 3 && TEST.huntshot) {            // a hunt under way with the flashing car a little way ahead, for a picture
      HUNT.start(); for (let i = 0; i < 100; i++) step(1 / 30); const D0 = TEST.huntshot, at = c => pointAt(c.lane.pts, c.lane.cum, c.s - D0);
      const ok = c => { if (!c || c.conn || c.s < c.lane.s0 + D0 + 6 || c.v < 3) return false; const q = at(c); return TRAF.cars.every(o => o === c || Math.hypot(o.x - q[0], o.z - q[1]) > D0 + 4) && !carBlocked(q[0], q[1], q[2] * D2R); };
      for (let i = 0; i < 2400 && !ok(HUNT.peek()); i++) step(1 / 30); const c = HUNT.peek(); if (ok(c)) { const q = at(c); Object.assign(P, { x: q[0], z: q[1], h: q[2] * D2R, v: c.v, steer: 0 }); camInit = false; step(1 / 30); }
      console.log('HUNTSHOT ' + JSON.stringify(HUNT.state()) + ' near me: ' + TRAF.cars.filter(o => Math.hypot(o.x - P.x, o.z - P.z) < 40).map(o => '#' + o.id + ' ' + Math.hypot(o.x - P.x, o.z - P.z).toFixed(0) + 'm v' + o.v.toFixed(1) + (o.conn ? ' turning' : '')).join(', '));
      const os = onStrike; onStrike = (sp, car, blow) => { console.log('HUNTSHOT struck #' + car.id + ' at ' + sp.toFixed(1) + ' m/s, target was ' + (HUNT.peek() ? '#' + HUNT.peek().id : 'none') + ', hunt state ' + HUNT.state().state + ' t=' + HUNT.state().t + ' frame ' + frames); os(sp, car, blow); };
    }
    if (frames === 3 && TEST.staysim) {             // follow cars that are made to flash and see whether any leaves the map
      let lost = 0, kept = 0, edge = 0; const r = mulberry(5);
      for (let n = 0; n < TEST.staysim; n++) { const pool = TRAF.cars.filter(TRAF.keeps), c = pool[Math.floor(r() * pool.length)]; TRAF.flash(c); let ok = true; for (let i = 0; i < 90 * 30; i++) { step(1 / 30); if (TRAF.cars.indexOf(c) < 0) { ok = false; break; } } if (ok) { kept++; edge = Math.max(edge, Math.hypot(c.x, c.z)); } else lost++; TRAF.flash(null); }
      console.log('STAY ' + kept + ' hunted cars stayed on the map for 90 s, ' + lost + ' left it; farthest from the middle ' + edge.toFixed(0) + ' m; cars on the road ' + TRAF.cars.length);
    }
    if (frames === 3 && TEST.huntsim) {
      const st = tag => { const q = HUNT.state(), fl = TRAF.flashing(); console.log('HUNT ' + tag + ' | ' + MODE + ' ' + q.state + ' t=' + q.t + ' car=' + q.round + ' target=' + (q.target ? '#' + q.target.id + ' ' + q.target.d + 'm away, going ' + q.target.v : '-') + ' flashing=' + (fl ? '#' + fl.id : '-') + ' me=' + P.x.toFixed(0) + ',' + P.z.toFixed(0) + ' v=' + P.v.toFixed(1) + ' hud=[' + $('mhN').textContent + ' | ' + $('mhT').textContent + ' | ' + $('mhL').textContent + ' | ' + $('mhBar').style.width + ']' + ($('mhMsg').classList.contains('show') ? ' msg="' + $('mhMsg').textContent + '"' : '') + ' body="' + document.body.className + '"' + ($('mhEnd').classList.contains('show') ? ' END ' + $('mhEndT').textContent + ': ' + $('mhEndS').textContent : '') + ' btn=' + $('bHunt').firstChild.textContent + ' ' + $('bTod').firstChild.textContent + ' hand=' + keys.hand + ' stats=' + JSON.stringify(STORE.d.hunt)); };
      const kd = code => window.dispatchEvent(new KeyboardEvent('keydown', { code, key: code, bubbles: true })), run = sec => { for (let i = 0; i < sec * 30; i++) step(1 / 30); };
      const spot0 = c => { if (c.free) return { x: c.x - Math.sin(c.h) * 10, z: c.z - Math.cos(c.h) * 10, h: c.h }; const q = pointAt(c.lane.pts, c.lane.cum, c.s - 10); return { x: q[0], z: q[1], h: q[2] * D2R }; };   // ten meters behind a car, in its own lane (or, if a crash has knocked it out of its lane, straight behind it)
      const spot = c => c ? spot0(c) : { x: P.x, z: P.z, h: P.h };
      const clear = c => { if (!c || c.conn || (!c.free && c.s < c.lane.s0 + 14) || c.x < D.bbox[0] || c.x > D.bbox[2] || c.z < D.bbox[1] || c.z > D.bbox[3]) return false;   /* (a car on the map: the player's car cannot follow one past its edge) */ const q = spot(c); return TRAF.cars.every(o => o === c || Math.hypot(o.x - q.x, o.z - q.z) > 11) && !carBlocked(q.x, q.z, q.h); };
      const aim = c => { const a = Math.atan2(c.x - P.x, c.z - P.z); let d = a - P.h; while (d > Math.PI) d -= 2 * Math.PI; while (d < -Math.PI) d += 2 * Math.PI; if (Math.hypot(c.x - P.x, c.z - P.z) > 3) P.h += clamp(d, -0.06, 0.06); };   // (the stand-in driver keeps its nose on the car it is after: streets bend)
      const ram = c => { const q = spot(c); Object.assign(P, { x: q.x, z: q.z, h: q.h, v: 14, steer: 0 }); keys.up = true; for (let i = 0; i < 120 && !HUNT.done(); i++) { aim(c); step(1 / 30); } keys.up = false; };
      const ram1 = (c, stop) => { const q = spot(c); Object.assign(P, { x: q.x, z: q.z, h: q.h, v: 14, steer: 0 }); keys.up = true; for (let i = 0; i < 60 && !stop(); i++) { aim(c); step(1 / 30); } keys.up = false; };
      const until = (f, max) => { for (let i = 0; i < max * 30 && !f(); i++) step(1 / 30); return f(); };
      st('driving at sunset'); kd('KeyN'); st('N: hunt starts'); run(3.2);
      for (let k = 0, tries = 0; !HUNT.done() && tries < 30; tries++, k = HUNT.state().level) {
        until(() => HUNT.state().state === 'hunt', 10); const q0 = HUNT.state(); let on = 0, lit = 0; for (let i = 0; i < 300; i++) { step(1 / 30); const q = HUNT.state(); if (q.onMap) on++; if (q.pulse) lit++; }   // ten seconds of watching the map and the lights
        until(() => HUNT.state().state === 'hunt' && clear(HUNT.peek()), 90); const c = HUNT.peek(), q = HUNT.state();
        console.log('HUNT car ' + (k + 1) + ': ' + q.secs + ' s, picked ' + (q0.target ? q0.target.d : '?') + ' m away, map ' + q.map + ' (on the map ' + Math.round(on / 3) + '% of the time, lights lit ' + Math.round(lit / 3) + '%), tip "' + $('mhL').textContent + '"'); const lv = q.level; ram1(c, () => HUNT.state().level > lv || HUNT.done()); st('rammed it');
        if (k === 0 && HUNT.state().level === 1) { ram1(c, () => false); run(6); ram1(c, () => false); st('knocked the same car twice more, now and six seconds on: neither counts'); }
      }
      st('all eight'); kd('Enter'); st('Enter: again'); run(3.2); for (let tries = 0; HUNT.state().level < 2 && tries < 12; tries++) { if (until(() => HUNT.state().state === 'hunt' && clear(HUNT.peek()), 90)) { const lv = HUNT.state().level; ram1(HUNT.peek(), () => HUNT.state().level > lv || HUNT.done()); run(4); } } st('two caught');
      let wrong = null; until(() => HUNT.state().state === 'hunt' && (wrong = TRAF.cars.find(c => c !== HUNT.peek() && c.id !== HUNT.state().spared && c.halt <= 0 && clear(c))), 60); const wq = wrong ? 'free ' + wrong.free + ' kn ' + wrong.kn + ' halt ' + wrong.halt.toFixed(1) + ' v ' + wrong.v.toFixed(1) + ' at ' + wrong.x.toFixed(0) + ',' + wrong.z.toFixed(0) : ''; if (wrong) ram(wrong); st('rammed car #' + (wrong ? wrong.id + ' (' + wq + '; now ' + Math.hypot(P.x - wrong.x, P.z - wrong.z).toFixed(1) + ' m from it, kn ' + wrong.kn + ')' : '?') + ' instead');
      $('mhAgain').click(); run(3.3); Object.assign(P, { x: START.x, z: START.z, h: START.h * D2R, v: 0 }); st('third hunt'); run(46); st('46 s on, parked: the first car got away'); kd('KeyT'); st('T (toast: ' + $('toast').textContent + ')');
      kd('KeyN'); st('N: hunt ended'); kd('Escape'); st('home'); console.log('HUNT home button: ' + $('hHuntD').textContent);
    }
    if (frames === 3 && TEST.ownsim) {              // the builder: the color scales, every extra, saving and loading
      const st = tag => console.log('OWN ' + tag + ' | color=' + GARAGE.own.color.toString(16) + ' scales=' + $('gHue').value + '/' + $('gSat').value + '/' + $('gLum').value + ' kit=' + JSON.stringify(GARAGE.own.kit) + ' ride=' + RIDE.color.toString(16) + ' ' + JSON.stringify(RIDE.kit) + ' second shown=' + $('gKit').classList.contains('two') + ' card="' + $('gcLine').textContent + '"');
      const slide = (id, v) => { const e = $(id); e.value = v; e.dispatchEvent(new Event('input')); }, tap = sel => document.querySelector(sel).click();
      tap('#gRoster [data-id="own"]'); st('builder open'); slide('gHue', 200); st('color scale to 200'); slide('gSat', 40); slide('gLum', 30); st('weaker and darker'); document.querySelectorAll('#gPaints button')[3].click(); st('a swatch: the scales follow');
      for (const k of ['stripes', 'roof', 'bars', 'spare', 'snorkel', 'splitter']) tap('#gKit .chips [data-k="' + k + '"]'); st('every switch on'); const h0 = hero, g0 = GARAGE.built(10), hx = m => m ? m.color.getHexString() : 'none'; slide('gHue2', 120); st('second color to green (cars rebuilt: ' + (hero !== h0 || GARAGE.built(10) !== g0) + '; wanted ' + C(RIDE.kit.roof).getHexString() + ', roofs ' + hx(hero.roofMat) + '/' + hx(g0.roofMat) + ', stripes ' + hx(hero.stripeMat) + '/' + hx(g0.stripeMat) + ')');
      tap('#gKit .second [aria-label="Black"]'); st('second color from a swatch (cars rebuilt: ' + (hero !== h0 || GARAGE.built(10) !== g0) + '; roofs ' + hx(hero.roofMat) + '/' + hx(g0.roofMat) + ')'); slide('gHue2', 120);
      for (const v of ['1', '2']) tap('#gKit [aria-label="Spoiler"] [data-v="' + v + '"]'); for (const v of ['rack', 'box', 'board', 'kayak']) tap('#gKit [aria-label="Roof"] [data-v="' + v + '"]'); for (const v of ['black', 'gold', 'white']) tap('#gKit [aria-label="Wheels"] [data-v="' + v + '"]'); st('wing, kayak, white wheels');
      for (const b of Object.keys(CARS)) GARAGE.choose({ car: b }); st('through every body with everything on');
      STORE.save(); const saved = JSON.parse(localStorage.getItem('kirkland-drive-1')); console.log('OWN saved kit=' + JSON.stringify(saved.kit) + ' accent=' + saved.accent.toString(16) + ' pick=' + saved.pick);
      localStorage.setItem('kirkland-drive-1', JSON.stringify(Object.assign(saved, { kit: { stripes: true, wing: 7, top: 'rocket', rims: 'gold', evil: '<b>' } }))); STORE.load(); GARAGE.restore(STORE.d); st('odd saved extras: only the known ones kept');
      tap('#gKit .chips [data-k="stripes"]'); tap('#gKit [aria-label="Wheels"] [data-v="silver"]'); st('all off again'); $('gDrive').click(); console.log('OWN driving: mode=' + MODE + ' car kit=' + JSON.stringify(RIDE.kit));
    }
    if (frames === 2 && TEST.gpick) { GARAGE.pickId(TEST.gpick); GARAGE.enter(); if (TEST.gview) GARAGE.show(TEST.gview); }
    if (frames === 3 && TEST.racekeys) {
      const st = tag => console.log('RACEKEYS ' + tag + ' | mode=' + MODE + '/' + document.body.dataset.mode + ' ' + JSON.stringify(RACE.state()).slice(0, 84) + ' P=' + P.x.toFixed(1) + ',' + P.z.toFixed(1) + ' v=' + P.v.toFixed(1) + ' car=' + (hero.root.parent === world ? 'town' : 'circuit') + ' town=' + world.visible + ' rules=' + (RULES === STREET ? 'street' : 'race') + ' dial=' + HUD.max + ' raced=' + document.body.classList.contains('raced') + ' end=' + $('rEnd').classList.contains('show') + ' cam=' + camMode + ' tod=' + todName + '/' + $('hTime').textContent + '/' + $('bTod').textContent + ' focus=' + (document.activeElement && document.activeElement.id) + ' home="' + $('hRaceD').textContent + '"');
      const tg = () => document.activeElement && document.activeElement !== document.body ? document.activeElement : document.body, kd = code => tg().dispatchEvent(new KeyboardEvent('keydown', { code, key: code, bubbles: true, cancelable: true })), ku = code => tg().dispatchEvent(new KeyboardEvent('keyup', { code, key: code, bubbles: true }));
      const run = sec => { for (let i = 0; i < sec * 30; i++) step(1 / 30); };
      st('home'); kd('KeyR'); kd('Digit3'); kd('Digit1'); kd('Digit2'); st('R, 3 laps, opponents, Medium: race'); kd('KeyW'); run(3); st('3s with W held'); run(5); st('8s'); ku('KeyW'); kd('KeyR'); st('R: back on track'); kd('KeyC'); st('C'); kd('KeyC'); kd('KeyC'); kd('KeyT'); st('T: ' + todName); kd('KeyT'); kd('KeyT'); kd('Escape'); st('Esc: home');
      $('hRace').click(); kd('Digit3'); kd('Digit1'); kd('Digit2'); st('race button, 3 laps, opponents, Medium'); TEST.auto = true; run(205); st('after a race'); kd('Enter'); st('Enter on the focused button'); $('rAgain').click(); st('race again'); run(8); st('8s on'); $('rHome').click(); st('home button'); kd('KeyG'); st('G: garage'); kd('Escape'); kd('Enter'); st('home, Enter: drive');
    }
    if (TEST.racefx && frames >= 3) {
      const st = tag => console.log('RACEFX f' + frames + ' ' + tag + ' | mode=' + MODE + ' ' + JSON.stringify(FX.state()) + ' race=' + RACE.state().state + ' P=' + P.x.toFixed(1) + ',' + P.z.toFixed(1) + ' town=' + world.visible + ' cam=' + camera.position.toArray().map(v => v.toFixed(0)).join(','));
      const kd = code => document.body.dispatchEvent(new KeyboardEvent('keydown', { code, key: code, bubbles: true, cancelable: true })), q = TEST.racefx;
      if (frames === 3) { st('home'); kd('KeyR'); kd('Digit3'); kd('Digit1'); kd('Digit2'); st('R, 3, 1, 2 pressed'); kd('KeyG'); st('G during the dip (ignored)'); TEST.racefx = { step: 1 }; }
      else if (q.step === 1 && MODE === 'race') { st('on the grid'); q.step = 2; q.f = frames; }
      else if (q.step === 2 && frames === q.f + 2) { st('two frames on'); kd('Escape'); st('Esc pressed'); q.step = 3; }
      else if (q.step === 3 && MODE === 'home') { st('home again'); q.step = 4; }
      else if (frames % 4 === 0 && q.step < 4) st('waiting, step ' + q.step);
    }
    if (frames === 3 && TEST.fxsim) {
      const st = tag => console.log('FXSIM ' + tag + ' ' + JSON.stringify(FX.state()) + ' mode=' + MODE + ' picker=' + NAV.isOpen() + ' cam=' + camera.position.toArray().map(v => v.toFixed(1)).join(',') + ' fov=' + camera.fov.toFixed(1) + ' exp=' + renderer.toneMappingExposure.toFixed(2) + ' hl=' + hero.beam.visible + ' col=' + getComputedStyle(document.querySelector('#home .col')).display + ' focus=' + (document.activeElement && document.activeElement.id));
      const run = sec => { for (let i = 0; i < Math.round(sec * 30); i++) { if (MODE === 'home') HOME.view(FX.spin() / 30); else updateCamera(1 / 30); FX.cam(1 / 30); } };
      const tg = () => document.activeElement || document.body, kd = (code, rep) => tg().dispatchEvent(new KeyboardEvent('keydown', { code, key: code, repeat: !!rep, bubbles: true, cancelable: true })), ku = code => tg().dispatchEvent(new KeyboardEvent('keyup', { code, key: code, bubbles: true }));
      if (TEST.fxsim === 'flight') { st('start'); for (const d of [0.5, 0.5, 0.5, 0.5, 1.0, 0.8, 0.2, 0.1, 0.1, 0.15, 0.3, 0.5, 0.6, 1.0, 1.0]) { run(d); st('+' + d); } }
      if (TEST.fxsim === 'skip') {
        st('start'); run(1.2); st('1.2s in'); kd('Enter'); st('Enter pressed'); kd('Enter', 1); st('Enter repeating');
        setTimeout(() => { st('after the dip'); kd('Enter', 1); st('held Enter still ignored'); ku('Enter'); kd('KeyG'); st('G pressed'); kd('Escape'); st('Esc during dip ignored');
          setTimeout(() => { st('garage'); run(0); $('gDrive').click(); st('drive this car clicked');
            setTimeout(() => { st('driving, picker'); kd('Escape'); st('picker closed'); run(0.3); st('0.3s on'); kd('Escape'); st('Esc: back home'); run(0.45); st('half way'); run(0.6); st('arrived');
              $('hDrive').click(); st('Drive clicked'); run(0.45); st('half way'); run(0.6); st('in the seat'); }, 500); }, 500); }, 500);
      }
    }
    if (frames === 3 && TEST.mapsim) {
      const kd = code => window.dispatchEvent(new KeyboardEvent('keydown', { code, key: code, bubbles: true })), st = tag => console.log('MAPSIM ' + tag + ' map=' + BIGMAP.isOpen() + ' picker=' + NAV.isOpen() + ' hand=' + keys.hand + ' go=' + !$('mapGo').hidden + ' info=' + $('mapI').textContent.slice(0, 70) + ' nav=' + NAV.state().state + '/' + (NAV.dest() ? NAV.dest().name : '-'));
      st('start'); $('mini').click(); st('mini click'); kd('KeyW'); st('W ignored'); kd('Escape'); st('esc'); kd('KeyF'); st('F'); kd('KeyE'); st('E ignored while map open'); kd('KeyF'); st('F again');
      $('mini').click(); const r = $('mapC').getBoundingClientRect(); $('mapC').dispatchEvent(new MouseEvent('click', { clientX: r.left + 5, clientY: r.top + 5, bubbles: true })); st('click empty map');
      BIGMAP.select('Kiwami'); st('select'); $('mapGo').click(); st('drive here'); $('mini').click(); st('reopen with route'); $('mapX').click(); st('x');
    }
    if (frames === 3 && TEST.keysim) {
      const kd = (code, key) => window.dispatchEvent(new KeyboardEvent('keydown', { code, key: key || code, bubbles: true })), st = tag => console.log('KEYSIM ' + tag + ' open=' + NAV.isOpen() + ' q=' + JSON.stringify($('pickQ').value) + ' focus=' + (document.activeElement.id || document.activeElement.textContent.slice(0, 22)) + ' count=' + $('pickN').textContent + ' nav=' + NAV.state().state + ' hand=' + keys.hand + ' up=' + keys.up);
      st('start'); kd('KeyE', 'e'); st('after E'); kd('KeyW', 'w'); st('after W'); NAV.find('thai'); kd('ArrowDown'); st('down'); kd('ArrowDown'); st('down2'); kd('ArrowUp'); kd('ArrowUp'); st('up2'); kd('Escape'); st('esc1'); kd('Escape'); st('esc2');
      kd('KeyE', 'e'); st('reopen'); NAV.find('zeeks'); $('pickQ').focus(); kd('Enter'); st('enter');
    }
    if (frames === 3 && TEST.click) { const b = document.querySelectorAll('#pickL button')[TEST.click - 1]; if (b) b.click(); console.log('CLICK ' + JSON.stringify(NAV.state()) + ' sound=' + AUD.on + ' pickerOpen=' + NAV.isOpen() + ' banner=' + $('navA').textContent + ' / ' + $('navB').textContent + ' label=' + $('bSnd').textContent); }
    if (frames === 4 && window.TEST) console.log('INFO calls=' + renderer.info.render.calls + ' tris=' + renderer.info.render.triangles + ' tex=' + renderer.info.memory.textures + ' geo=' + renderer.info.memory.geometries + ' cars=' + TRAF.cars.length + ' peds=' + PEDS.list.length + ' town=' + TOWN.id + ' trees+parked drawn=' + townStats().inst + ' squares=' + townStats().squares);
    if (opened && !window.TEST) PACE.frame(raw);
  }
  const told = new Set();
  function frame(now) {            // one picture after the other. Before the game has begun an error is the end of it, and the loading screen says so (00_loaderror.js); after that it is told, once, and the next picture comes all the same
    try { picture(now); } catch (e) { if (!opened) throw e; const s = String(e && e.stack || e).slice(0, 300); if (told.size < 20 && !told.has(s)) { told.add(s); setTimeout(() => { throw e; }); } }
    requestAnimationFrame(frame);
  }
  requestAnimationFrame(frame);
}

if (window.TEST_END) window.TEST_END();   // a hook for one-off test runs: the whole page has been set up by now
