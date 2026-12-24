// =====================================================================================
// Grand Thief Auto VII: what the police bring when the stars run high. (86_city.js calls update each step while there are stars, and asks sees.)
//   Four stars: roadblocks. Two of their cars across the road ahead of the player's car, lights going. They do not move: it is round them, over the sidewalk.
//   Five stars: a helicopter as well. Its light comes after the player, and while it is on them they are seen, whatever stands in the way on the ground. The
//   light is slower than a fast car, so it can be got out from under; once it has lost the player it searches where it last had them, slowly, until somebody on
//   the ground sees them again. It goes along the road to the next town with them.
// =====================================================================================
const HEAVY = (() => {
  let X = null, blkT = 5, H = null, HELI = null, heliT = 0, snd = null, t = 0; const BLOCKS = [], D2 = Math.PI / 180, VL = 21, V_SEARCH = 8, EYE = 15, rnd = window.TEST ? mulberry(606) : Math.random;
  const far = (x, z) => Math.hypot(x - P.x, z - P.z), speed = () => Math.hypot(P.v, P.kl);
  // ---- roadblocks
  function ahead() {               // a place on a street the player's car is likely to come to: 140 to 230 m off, within 30 degrees of the way it is going, and not by a block that stands already
    const f0 = Math.sin(P.h), f1 = Math.cos(P.h); let b = null, bs = 0.866;
    for (const q of SIDE.kit.roads()) { const dx = q.x - P.x, dz = q.z - P.z, d = Math.hypot(dx, dz); if (d < 140 || d > 230) continue; const c = (dx * f0 + dz * f1) / d; if (c > bs && !BLOCKS.some(k => Math.hypot(k.x - q.x, k.z - q.z) < 120)) { bs = c; b = q; } }
    return b;
  }
  function block(q) {              // two cars nose to tail across the street at q (which is on one of its lanes: the middle of the street is to the left of it)
    const h = q.h * D2, lx = -Math.cos(h), lz = Math.sin(h), B = { x: q.x, z: q.z, t: 0, cars: [] };
    for (const o of [-0.6, 4]) { const x = q.x + lx * o, z = q.z + lz * o, c = SIDE.kit.prop('sedan', COP_BLACK, false, true); c.set(x, z, h + Math.PI / 2); c.cop = copDress(c.g, c.cg, c.g, c.car); B.cars.push({ c, s: SIDE.kit.solid(x, z, h + Math.PI / 2) }); }
    BLOCKS.push(B);
  }
  function unblock(B) { for (const q of B.cars) { q.c.drop(); q.s.drop(); } const i = BLOCKS.indexOf(B); if (i >= 0) BLOCKS.splice(i, 1); }
  function blocks(dt, stars, met) {
    for (let i = BLOCKS.length - 1; i >= 0; i--) { const B = BLOCKS[i], d = far(B.x, B.z); B.t += dt; if (d > 320 || (B.t > 75 && d > 70)) { unblock(B); continue; } B.cars.forEach((q, k) => copStrobe(q.c.cop, (Math.floor(t * 3) + k) % 2 + 1, d < 80, -1, d)); }   // (one that has been left behind, or has stood long enough, is cleared away)
    if (stars < 4 || !met || AFOOT || speed() < 7 || BLOCKS.length >= 2 || (blkT -= dt) > 0) return; blkT = 3;   // (if there is nowhere for one now, it is looked at again soon)
    const q = ahead(); if (!q) return; block(q); blkT = 20 - 4 * (stars - 4) + 6 * rnd(); X.say('They are blocking the road ahead', 2.2, true);
  }
  // ---- the helicopter
  function chop(vol) {             // the beat of its rotor: low, and no louder than it is near
    if (!snd) { if (!AUD.on || vol <= 0) return; try { const ctx = AUD.ctx, s = ctx.createBufferSource(), f = ctx.createBiquadFilter(), g = ctx.createGain(), l = ctx.createOscillator(), lg = ctx.createGain(), out = ctx.createGain(); s.buffer = AUD.nb; s.loop = true; f.type = 'lowpass'; f.frequency.value = 170; g.gain.value = 0.5; l.type = 'sine'; l.frequency.value = 11; lg.gain.value = 0.5; l.connect(lg); lg.connect(g.gain); out.gain.value = 0; s.connect(f); f.connect(g); g.connect(out); out.connect(AUD.master); s.start(); l.start(); snd = out; } catch (e) { snd = null; return; } }
    try { snd.gain.setTargetAtTime(vol, AUD.ctx.currentTime, 0.25); } catch (e) { }
  }
  function ready() {               // it is a lot to build: that is done while the screen is black, on the way into these streets, and it is drawn once there, so that no chase stalls on it
    if (HELI) return; HELI = heliModel(); const v = new THREE.Vector3(0, 0, -20).applyMatrix4(camera.matrixWorld), o = [HELI.G, HELI.cone]; HELI.G.position.set(-v.x, v.y, v.z); for (const q of o) world.add(q); HELI.lamp(0, 0, -v.x, v.z, 7, false); POST.render(scene, camera); HELI.off(); for (const q of o) { q.visible = false; world.remove(q); }
  }
  function away(wait) { if (!H) return; H.off(); for (const o of [H.G, H.cone]) { o.visible = false; if (o.parent) o.parent.remove(o); } H = null; heliT = wait; chop(0); }
  function air(dt, stars, met, ground) {
    if (!H) {                      // none up: with five stars, and the player seen, one comes
      if (stars < 5 || !met) { heliT = Math.min(heliT, 4); return; } if ((heliT -= dt) > 0) return;
      H = HELI; const G = X.group(), a = rnd() * 6.283; for (const o of [H.G, H.cone]) { o.visible = true; G.add(o); }
      Object.assign(H, { x: P.x + Math.sin(a) * 240, z: P.z + Math.cos(a) * 240, y: 62, h: a + Math.PI, lx: P.x + Math.sin(a) * 215, lz: P.z + Math.cos(a) * 215, kx: P.x, kz: P.z, on: false, lost: 0, out: 0, age: 0 }); X.say('A helicopter is on its way', 2.2, true); return;
    }
    H.age += dt; if (stars < 5 && !H.out) H.out = 0.01;
    if (H.out) {                   // done here: it climbs away, and is gone
      H.out += dt; const dx = H.x - P.x, dz = H.z - P.z, d = Math.hypot(dx, dz) || 1; H.x += dx / d * 34 * dt; H.z += dz / d * 34 * dt; H.y += 7 * dt; H.lx = H.x; H.lz = H.z; H.on = false; if (H.out > 7) { away(30); return; }
    } else {
      const roof = AFOOT && !!FOOT.room, knows = !roof && far(H.lx, H.lz) < EYE || ground;      // (whoever has gone into a store or a home is under its roof)
      if (knows) { H.kx = P.x; H.kz = P.z; }   // where it makes for: the player, while it has them or is told where they are; else round where it last had them
      const tx = knows ? P.x : H.kx + Math.sin(H.age * 0.5) * 18, tz = knows ? P.z : H.kz + Math.cos(H.age * 0.5) * 18, dx = tx - H.lx, dz = tz - H.lz, d = Math.hypot(dx, dz), st = Math.min(d, (knows ? VL : V_SEARCH) * dt);
      if (d > 0.01) { H.lx += dx / d * st; H.lz += dz / d * st; let dh = Math.atan2(dx, dz) - H.h; while (dh > Math.PI) dh -= 2 * Math.PI; while (dh < -Math.PI) dh += 2 * Math.PI; H.h += dh * Math.min(1, dt * 1.5); }
      const on = !roof && far(H.lx, H.lz) < EYE; if (on && !H.on) { X.say('The helicopter has its light on you', 2.2, true); chime([233, 196]); } H.on = on; H.lost = on || ground ? 0 : H.lost + dt; if (H.lost > 45) H.out = 0.01;   // (three quarters of a minute with nobody seeing them: it gives up)
      const bx = H.lx - Math.sin(H.h) * 24, bz = H.lz - Math.cos(H.h) * 24, k = Math.min(1, dt * 1.3); H.x += (bx - H.x) * k; H.z += (bz - H.z) * k; H.y += (38 + LINKS.y(H.lx, H.lz) + Math.sin(H.age * 0.9) * 1.2 - H.y) * Math.min(1, dt * 0.8);
    }
    H.G.position.set(H.x, H.y, H.z); H.G.rotation.set(0.12, H.h, 0); H.rotor.rotation.y += dt * 26;
    H.lamp(t, dt, H.lx, H.lz, 7, H.on, LINKS.y(H.lx, H.lz)); chop(0.085 * clamp(1 - Math.hypot(far(H.x, H.z), H.y) / 260, 0, 1));
  }
  function stop(why) {             // the chase is over, or has left for another town: the street is cleared of it
    for (const B of BLOCKS.slice()) unblock(B); blkT = 5; away(why === 'town' ? 25 : 0);
  }
  function cross(over) {           // half way along the road to the next town (88_roads.js): nothing blocks a street of that one yet, and the helicopter is over the car as it was
    for (const B of BLOCKS.slice()) unblock(B); blkT = 5; if (!H) return; for (const k of ['x', 'lx', 'kx']) H[k] += over.dx; for (const k of ['z', 'lz', 'kz']) H[k] += over.dz; const G = X.group(); for (const o of [H.G, H.cone]) G.add(o); H.G.position.set(H.x, H.y, H.z);
  }
  return { plug: x => { X = x; ready(); }, stop, cross, call: () => { if (H && !H.out) H.out = 0.01; },      // (call: called off, it climbs away)
    sees: () => !!H && H.on, up: () => !!H && !H.out,
    update(dt, stars, met, ground) { t += dt; blocks(dt, stars, met); air(dt, stars, met, ground); },
    pins(put) { for (const B of BLOCKS) put(B.x, B.z, '', '#3b6cff', false, 7); if (H) put(H.lx, H.lz, '', '#bfe3ff', false, 8); },
    state: () => ({ blocks: BLOCKS.map(B => [Math.round(B.x), Math.round(B.z)]), heli: H ? (H.out ? 'out' : H.on ? 'on' : 'up') : '', light: H ? [+H.lx.toFixed(1), +H.lz.toFixed(1)] : null, at: H ? [+H.x.toFixed(1), +H.y.toFixed(1), +H.z.toFixed(1)] : null }) };
})();
