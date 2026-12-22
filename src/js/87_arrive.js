// =====================================================================================
// Arriving. The camera comes in over the lake while the town's lights come on, the car
// wakes up as the camera reaches it, and only then does the menu build itself. Also the
// moves between the menu, the garage and the driver's seat.
// =====================================================================================
const FX = (() => {
  const calm = !!(window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches);
  const cfg = window.TEST ? TEST.fx : {};          // test pages switch screens at once unless they ask for the effects
  const live = !!cfg && !calm, intro = live && (!window.TEST || cfg.intro !== undefined);
  const S = u => u * u * u * (u * (6 * u - 15) + 10), sat = v => Math.min(1, Math.max(0, v)), win = (t, a, b) => S(sat((t - a) / (b - a)));
  const T = 5.2, WAKE = T - 1.3, SHOW = T - 0.75;    // seconds: the whole flight, the car's lights, the menu
  const SWEEP = 1.46, FAR = 338, HIGH = 125;         // where the flight starts, measured from the menu's own camera: bearing, distance, height
  const fadeEl = $('fade'), look = new THREE.Vector3(), gp = new THREE.Vector3(), gq = new THREE.Quaternion();
  let t = -1, frozen = false, shown = !intro, ready = false, held = false, fadeFn = null, flares = null, gf = 50, gDur = 0, gT = 0, gt = 9;

  // ----------------------------------------------------------------------------- the flight in
  function flareTex() {
    const c = mkCanvas(256, 64), g = c.getContext('2d');
    let gr = g.createRadialGradient(128, 32, 0, 128, 32, 30); gr.addColorStop(0, 'rgba(255,255,255,1)'); gr.addColorStop(0.3, 'rgba(255,244,220,0.55)'); gr.addColorStop(1, 'rgba(255,244,220,0)'); g.fillStyle = gr; g.fillRect(0, 0, 256, 64);
    gr = g.createLinearGradient(0, 0, 256, 0); gr.addColorStop(0, 'rgba(255,236,200,0)'); gr.addColorStop(0.5, 'rgba(255,236,200,1)'); gr.addColorStop(1, 'rgba(255,236,200,0)'); g.fillStyle = gr;
    g.globalAlpha = 0.16; g.fillRect(0, 25, 256, 14); g.globalAlpha = 0.3; g.fillRect(0, 29, 256, 6); g.globalAlpha = 0.5; g.fillRect(0, 31, 256, 2);
    return new THREE.CanvasTexture(c);
  }
  function lights(tt) {           // how far the ring of lights has spread, and whether the car has woken up
    LIT.value.z = tt < 0.7 ? -80 : tt < 3.0 ? -80 + 950 * Math.pow((tt - 0.7) / 2.3, 1.7) : 1e6;
    const w = tt - WAKE, on = w >= 0.26 || (w >= 0 && w < 0.1);     // one blink, then on for good
    if (NIGHT.sleep === on) { NIGHT.sleep = !on; hero.hook(TOD); }
    if (flares) { const f = w - 0.26, k = f < 0 ? 0 : f < 0.1 ? f / 0.1 : Math.exp(-(f - 0.1) * 3.6), wd = 0.6 + 5.2 * k; for (const s of flares) s.scale.set(wd, wd / 4, 1); flares[0].material.opacity = Math.min(1, k * 1.15); }
  }
  function reveal() { shown = true; document.body.classList.remove('intro'); HOME.focus(); }
  function done() {               // everything in its resting state, whether the flight finished or was skipped
    t = -1; frozen = false; LIT.value.z = 1e6; if (NIGHT.sleep) { NIGHT.sleep = false; hero.hook(TOD); }
    if (flares) { for (const s of flares) if (s.parent) s.parent.remove(s); flares[0].material.map.dispose(); flares[0].material.dispose(); flares = null; }
    if (!shown) reveal();
  }
  function begin() {              // the first frames are drawn and the loading screen is clearing
    ready = true; if (!intro || MODE !== 'home') { done(); return; }
    frozen = typeof cfg.intro === 'number'; t = frozen ? cfg.intro : 0;
    const m = new THREE.SpriteMaterial({ map: flareTex(), blending: THREE.AdditiveBlending, transparent: true, depthWrite: false, fog: false, opacity: 0, color: 0xfff1dc });
    flares = [-1, 1].map(sx => { const s = new THREE.Sprite(m); s.position.set(sx * (hero.cg.hl.x - 0.04), hero.cg.hl.y, hero.cg.zF + 0.08); s.scale.set(0.01, 0.01, 1); hero.root.add(s); return s; });
  }
  const busy = () => t >= 0 && !shown;
  function skip() { try { audioKick(); } catch (e) { } fade(done); }

  // ----------------------------------------------------------------------------- moves between screens
  function fade(fn) {             // dip to black, change what is on screen, come back
    if (!live || !ready) { fn(); return; }
    if (fadeFn) { fadeFn = fn; return; }
    fadeFn = fn; fadeEl.classList.add('on');
    setTimeout(() => { const f = fadeFn; fadeFn = null; gDur = 0; try { f(); } finally { requestAnimationFrame(() => requestAnimationFrame(() => fadeEl.classList.remove('on'))); } }, 240);
  }
  function glide(d) {             // the next street view is reached by a short flight from wherever the camera is now
    if (!live || !ready) return; gp.copy(camera.position); gq.copy(camera.quaternion); gf = camera.fov; gT = 0; gDur = d || 0.9;
  }
  function cam(dt) {              // called once the street camera has been placed for this frame
    if (t >= 0 && MODE !== 'home') done();
    if (t >= 0) {
      if (!frozen) t += dt;
      const cx = -P.x, cz = P.z, hp = HOME.cam.pos, dx = hp.x - cx, dz = hp.z - cz, r1 = Math.hypot(dx, dz), e = win(t, 0, T);
      const r = r1 + (FAR - r1) * (1 - e), a = Math.atan2(dx, dz) + SWEEP * (1 - e);
      camera.position.set(cx + Math.sin(a) * r, hp.y + (HIGH - hp.y) * (1 - e), cz + Math.cos(a) * r);
      look.set(cx - 9, 8, cz + 38).lerp(HOME.cam.tgt, win(t, T * 0.22, T));
      camera.up.set(0, 1, 0); camera.lookAt(look); camera.fov = 46 + ((innerWidth < innerHeight ? 52 : 33) - 46) * (1 - win(t, T * 0.3, T)); camera.updateProjectionMatrix();
      lights(t); if (!shown && t >= SHOW) reveal(); if (t >= T + 1.3) done();
    } else if (gDur) {
      gT += dt; const k = 1 - S(sat(gT / gDur)); if (k <= 0) { gDur = 0; return; }
      camera.position.lerp(gp, k); camera.quaternion.slerp(gq, k); camera.fov += (gf - camera.fov) * k; camera.updateProjectionMatrix();
    }
  }
  function garageIn() { gt = live && ready ? 0 : 9; }
  function garage(dt) { if (gt < 0.9) { gt += dt; renderer.toneMappingExposure = 0.95 * (0.2 + 0.8 * S(sat(gt / 0.9))); } }   // the garage lights come up

  // any key or a tap skips the flight; nothing else happens on that press
  window.addEventListener('keydown', e => {
    if (e.ctrlKey || e.metaKey || e.altKey) return;
    if (fadeFn || (held && e.repeat)) { e.stopImmediatePropagation(); e.preventDefault(); return; }
    if (!busy() || /^(Shift|Control|Alt|Meta|CapsLock|Tab|F\d+)$/.test(e.key)) return;
    e.stopImmediatePropagation(); e.preventDefault(); held = true; skip();
  }, true);
  window.addEventListener('keyup', () => { held = false; }, true);
  window.addEventListener('pointerdown', () => { if (busy() && !fadeFn) skip(); }, true);

  if (intro) {                    // dark and letterboxed from the very first frame, behind the loading screen
    document.body.classList.add('intro'); LIT.value.set(-P.x, P.z, -80, 170); NIGHT.sleep = true;
  }
  return { live, begin, cam, busy, fade, glide, garage, garageIn, settle: () => { if (t >= 0) done(); }, flying: () => t >= 0, spin: () => t < 0 ? 1 : win(t, T - 1.7, T),
    state: () => ({ t: +t.toFixed(2), shown, sleep: NIGHT.sleep, lit: Math.round(LIT.value.z), bars: document.body.classList.contains('intro'), glide: gDur > 0, fading: !!fadeFn }) };
})();
