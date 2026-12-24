// =====================================================================================
// Behind the loading screen. The page comes up with one town built. The others are made here, a piece to a frame, and with them the roads that join them and the train. Then
// each of these is drawn once, all of it, very small and out of sight: the first time a thing is drawn it has to be handed to the graphics card, and the game would stop for
// that just when the car got there. The screen says what is being done, and the car on its little road gets on as the work does.
//   READY.add(say, ms, f)   a job: what the screen says meanwhile, about how long it takes, and a piece of the work, which is called until it gives back true ('wait': not again in this frame)
//   READY.show(G, first)    a piece of work like that: draws all there is in a group (G: a function that gives it; first: what has to be done before)
//   READY.later(f)          a piece of work the game need not wait for (f(ms): goes on with it for so long, gives back true when it is through): done while the screen has to wait for the graphics card or stays up on purpose, and what is
//                           left then after the start, a little in each picture (READY.rest(ms))
//   READY.quietly(from)     -> f(ms) for later(): asks for the programs of a group that is in no picture yet, one after the other without anybody waiting, and then draws all of it once where nobody sees it
//   READY.last(f), first(f) the same as later(f) (first: before all others that wait there), but after the garage's (90_main.js), and only while nobody is on the way: READY.rest(ms, true)
//   READY.step(now, early)  does as much as fits into a frame -> whether the game can begin (as ready() says). early: only what needs nothing drawn, while the graphics driver is still busy with the first picture
// =====================================================================================
const READY = (() => {
  const T0 = window.LOAD_T0 || 0, HOLD = window.TEST ? (TEST.hold || 0) : 6000, FRAME = 40, START = 0.3;      // HOLD (ms): the screen stays up at least this long, on purpose; FRAME (ms): work for one frame; START: how far the car on the bar has come by the time the page is up (10_hud.css takes it there)
  const load = $('load'), line = load.querySelector('.steps'), car = load.querySelector('.bar i'), jobs = [], cars = [], spare = [], end = []; let all = 0, done = 0, part = 0, before = 0, said = '', at = -1;      // before: how many of the jobs can be done before there is a picture
  for (const t in CARS) for (const q of [-1, 0, 1]) cars.push(() => carLean(carWith(t, q, false).geo));      // (every shape of car the streets may need, made before the first one comes round a corner)
  function add(say, ms, f) { jobs.push({ say, ms, f }); all += ms; }
  const later = f => { spare.push(f); }, last = f => { end.push(f); }, first = f => { end.unshift(f); }; function rest(ms, idle) { const t = performance.now(), L = idle ? end : spare; while (L.length && performance.now() - t < ms) { let r = true; try { r = L[0](ms - (performance.now() - t)); } catch (e) { console.error(e); } if (r === true) L.shift(); else break; } }
  function say(text) {             // the line on the screen -> whether it is a new one
    if (text === said) return false; said = text; for (const o of line.children) o.className = 'off'; while (line.children.length > 1) line.firstChild.remove(); const s = document.createElement('span'); s.textContent = text; line.appendChild(s); return true;
  }
  function drive(k) {              // the car on the bar, k of the way
    if (at < 0) { const m = getComputedStyle(car).transform; car.style.animation = 'none'; car.style.transform = m; car.getBoundingClientRect(); car.style.transition = 'transform .8s ease-out'; }      // (from wherever it is by now)
    const x = Math.round(4 + 200 * k); if (x > at) car.style.transform = 'translateX(' + (at = x) + 'px)';
  }
  const due = () => HOLD ? (performance.now() - T0) / HOLD : 1, ready = () => !jobs.length && due() >= 1;
  function step(now, early) {
    const t = performance.now();
    while (jobs.length && !(early && before < 1)) {
      const j = jobs[0]; if (say(j.say)) break;      // (the words are on the screen before the work they are about begins)
      let r = true; try { r = j.f(now); } catch (e) { console.error(e); }      // (what cannot be done is left out: it is no reason not to begin)
      if (r === true) { jobs.shift(); before--; done += j.ms; part = 0; } else part += (1 - part) * 0.12; if (r === 'wait') rest(FRAME - (performance.now() - t)); if (r === 'wait' || performance.now() - t > FRAME) break;
    }
    if (ready()) return true; if (!jobs.length || early && before < 1) rest(FRAME - (performance.now() - t)); drive(Math.min(all ? START + (1 - START) * (done + (jobs.length ? jobs[0].ms * part : 0)) / all : 1, Math.max(START, due()))); return false;
  }
  function open() { while (cars.length) cars.pop()(); Row.spare.length = 0; if (small) { if (small.depthTexture) small.depthTexture.dispose(); small.dispose(); } load.dataset.done = 1; car.style.transform = 'translateX(230px)'; load.style.opacity = 0; setTimeout(() => { load.style.display = 'none'; }, 750); }

  // ---- things drawn for the first time: a few at a go, onto a picture nobody sees. What is hidden just now is drawn as well (some things show only from close by, others only from far away)
  let small = null; const eye = new THREE.PerspectiveCamera(64, 16 / 9, 0.4, 7000); eye.layers.enableAll(); const mid = new THREE.Vector3(), cast = new Set();
  const shade = o => o.castShadow ? (o.customDepthMaterial ? o.customDepthMaterial.uuid : '') + (o.isInstancedMesh ? ' many ' : ' one ') + [].concat(o.material).map(m => m.side).join() : '';      // (what kind of shadow it throws: each kind has a program of its own)
  const look = (x, y, z, up) => { eye.position.set(x, y + up, z); eye.up.set(0, 0, 1); eye.lookAt(x, y, z); eye.updateMatrixWorld(); };
  // The graphics card is given no more than it gets done meanwhile: a mark goes in behind each lot. late(n): whether more than n of these lots are still being drawn (a mark that never comes back is given up after a while)
  const gl = renderer.getContext(), marks = [], mark = () => { if (gl.fenceSync) { marks.push([gl.fenceSync(gl.SYNC_GPU_COMMANDS_COMPLETE, 0), performance.now()]); gl.flush(); } else gl.finish(); };
  const late = n => { while (marks.length && (gl.getSyncParameter(marks[0][0], gl.SYNC_STATUS) === gl.SIGNALED || performance.now() - marks[0][1] > 15000)) gl.deleteSync(marks.shift()[0]); return marks.length > n; };
  function quietly(from) {
    let L = null, now = null, D = null, n = 0; const one = new THREE.Scene(); one.autoUpdate = false; return ms => {
      const t = performance.now(); if (!POST.on || !AHEAD.many) return true; do {
        if (!L) {
          const G = from(), had = new Set(); if (!G) return true; L = []; G.traverse(o => { for (const m of Array.isArray(o.material) ? o.material : o.material ? [o.material] : []) { const k = m.uuid + (o.isInstancedMesh ? o.instanceColor ? ' colors' : ' many' : '') + (o.castShadow ? ' ' + (o.customDepthMaterial ? o.customDepthMaterial.uuid : 'plain') : ''); if (had.has(k)) continue; had.add(k); L.push([o, m]); } });
          one.environment = scene.environment; one.fog = scene.fog; scene.traverseVisible(q => { if (q.isLight) one.children.push(q); }); n = one.children.length;
        }
        if (now) { if (!now.ready()) return false; now.take(); one.children.length = n; now = null; }
        if (L.length) { const [o, m] = L.shift(), q = o.isInstancedMesh ? new THREE.InstancedMesh(o.geometry, m, 1) : o.isSprite ? new THREE.Sprite(m) : o.isPoints ? new THREE.Points(o.geometry, m) : o.isLine ? new THREE.Line(o.geometry, m) : new THREE.Mesh(o.geometry, m); if (o.isInstancedMesh && o.instanceColor) q.instanceColor = o.instanceColor; q.castShadow = o.castShadow; if (o.customDepthMaterial) q.customDepthMaterial = o.customDepthMaterial; one.children.push(q); now = POST.ahead(one, camera); continue; }
        if (!D) D = show(from, null, 8, 3); if (D() === true) { L = D = null; return true; } return false;
      } while (performance.now() - t < ms); return false;
    };
  }
  function show(from, first, most = 40, long = FRAME * 0.7) {      // (most: so many things in one go; long: so long)
    let G = null, L = null, i = 0; return () => {
      if (late(2)) return 'wait'; const t = performance.now(), was = [], put = (o, v) => { was.push(o, o.visible); o.visible = v; }, rt0 = renderer.getRenderTarget(), sm = renderer.shadowMap, au = sm.autoUpdate, au2 = scene.autoUpdate;
      if (!L) { G = from(); if (!G) return true; if (first) first(); L = []; G.traverse(o => { if (o.isSprite || (o.material && o.geometry)) L.push(o); }); }
      const loose = !G.parent; if (loose) scene.add(G); for (let a = G; a.parent; a = a.parent) for (const o of a.parent.children) if (!o.isLight) put(o, o === a); G.traverse(o => { if (o !== G) put(o, !o.material); }); if (!i) G.updateMatrixWorld(true);
      try {
        AHEAD.due(scene); sm.autoUpdate = scene.autoUpdate = false; renderer.setRenderTarget(small || (small = POST.canvas(64, 36)));
        while (i < L.length) {
          const some = [], turn = (o, v) => { o.visible = v; for (let q = o.parent; q && q !== G; q = q.parent) if (q.material) q.visible = v; }; let n = 0, sh = false;
          while (i < L.length && some.length < most && n < 1.5e5) {
            const o = L[i++], g = o.geometry, k = shade(o); if (k && !cast.has(k)) { cast.add(k); sh = true; } if (g && g.attributes.position) n += g.attributes.position.count;
            some.push([o, o.frustumCulled, o.count]); o.frustumCulled = false; if (o.isInstancedMesh) o.count = Math.min(o.count, 1); turn(o, true);
          }
          const o = some[0][0]; if (o.geometry && !o.geometry.boundingSphere) o.geometry.computeBoundingSphere(); mid.copy(o.geometry ? o.geometry.boundingSphere.center : _v.set(0, 0, 0)).applyMatrix4(o.matrixWorld); look(mid.x, mid.y, mid.z, 900); sm.needsUpdate = sh; renderer.render(scene, eye);
          for (const [o, f, m] of some) { o.frustumCulled = f; if (o.isInstancedMesh) o.count = m; turn(o, false); } if (performance.now() - t > long) break;
        }
      } catch (e) { console.error(e); i = L.length; }
      mark(); renderer.setRenderTarget(rt0); sm.autoUpdate = au; scene.autoUpdate = au2; for (let k = was.length - 2; k >= 0; k -= 2) was[k].visible = was[k + 1]; if (loose) scene.remove(G); return i >= L.length;
    };
  }

  // ---- all there is to do on a player's page. draw: one picture of the street, for finding out how much this machine can draw
  function plan(draw) {
    const T = id => TOWN_INFO[id].name, here = TOWN.id, others = Object.keys(TOWN_DATA).filter(id => !TOWNS[id]), towns = others.concat(here), Q = towns.slice(), Q2 = towns.slice(), TRAIN = [() => typeof CABIN !== 'undefined' && CABIN.G, () => typeof COUNTRY !== 'undefined' && COUNTRY.G]; let made = null, ms = 0, last = 0, n = 0;
    CARFOLK.ready(); later(DRIVER.make); for (const id of others) add('Building the streets of ' + T(id) + '…', 1500, () => buildTown(id));
    add('Paving the roads between them…', 700, () => { let more = true; try { more = ROADSIDE.build(); } catch (e) { console.error(e); } if (!more) ROADSIDE.show(here); return !more; });      // (a part that fails is left out)
    add('Putting the 2 Line on its rails…', 600, () => !LRT.make());
    add('Planting the trees…', 60, () => FLORA.ready.done && (PLACES.lettered || !!window.TEST && !TEST.warm) || 'wait');      // (their leaves are photographs, which come after the script, as the letters on the signs do)
    add('Planting the trees…', 150, () => FLORA.settle());
    for (const id of towns) add('Opening the shops…', 50, () => { if (TOWNS[id]) CITY.ready(id); return true; });      // (the places the story has in each town)
    FOOT.fig.root.userData.later = AHEAD.many; later(ms => { if (!AVATAR.soon(AVATAR.me, 0, ms)) return false; FOOT.dress(); return true; });      // (the player's own figure, for when they get out of the car. Who does so before it is there has it made at once)
    add('Drawing the map…', 200, () => { if (Q2.length) { const t = TOWNS[Q2.pop()]; if (t) { BIGMAP.labelsOf(t); NAV.lots(t); } return false; } return !ROADMAP.make(); });
    add('Filling the sidewalks…', 200, () => PEOPLE.work(true)); before = jobs.length;      // (everybody there is by now: their faces, clothes and hair, as far as they have been made: 49_people_atelier.js)
    // (what the ride brings along, the inside of the train and the country it goes through, waits until the game has begun: nobody gets there within the first minute. Where the graphics driver makes one program after the other and everybody waits for it, it is made here)
    const LATE = AHEAD.many; let apart = [];
    add('Switching on the lights…', 1000, () => { if (!made) { if (!LATE) apart = TRAIN.map(f => f()).filter(G => G && !G.parent); for (const G of apart) scene.add(G); made = POST.ahead(scene, camera); } if (!made.ready()) return 'wait'; AHEAD.due(scene); for (const G of apart) scene.remove(G); return true; });
    if (!window.TEST) add('Cleaning the windshield…', 900, () => { const a = performance.now(), more = PACE.trial(draw); ms += performance.now() - a; return !more || ms > 3000 || 'wait'; });      // (how fine the picture can be here. What is drawn from now on is drawn that way)
    for (const id of towns) add('Putting up the signs…', 600, show(() => TOWNS[id] && TOWNS[id].world, () => { const b = TOWNS[id].D.bbox; look(-(b[0] + b[2]) / 2, 0, (b[1] + b[3]) / 2, 950); TOWNS[id].x.cullTown(eye); }));
    for (const L of LINKS.all) add('Putting up the signs…', 300, show(() => ROADSIDE.at(L.id).G));
    for (const f of TRAIN) if (LATE) end.push(quietly(f)); else add('Putting the 2 Line on its rails…', 200, show(f));
    add('Parking the cars…', 300, () => { if (cars.length) cars.pop()(); return !cars.length; }); add('Parking the cars…', 200, () => { const t = TOWNS[Q.pop()]; if (t) t.x.TRAF.ground.make(); return !Q.length; });      // (the open ground of each town: cars that leave the lanes need it)
    add('Filling the sidewalks…', 200, () => PEOPLE.work());      // (and the rest of them)
    add('Warming up the engine…', 300, () => !late(0) || 'wait');
    if (!window.TEST) add('Warming up the engine…', 400, now => { if (last) PACE.idle((now - last) / 1000); last = now; return ++n > 25 || 'wait'; });
  }
  return { get left() { return [spare.length, end.length]; }, later, last, first, rest, quietly, add, show, step, ready, open, plan };
})();
