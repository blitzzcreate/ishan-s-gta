// =====================================================================================
// Grand Thief Auto VII: what the police bring when the stars run high. (86_city.js calls update each step while there are stars, and asks sees.)
//   Four stars: roadblocks. Two of their cars across the road ahead of the player's car, lights going. They do not move: it is round them, over the sidewalk.
//   Five stars: a helicopter as well. Its light comes after the player, and while it is on them they are seen, whatever stands in the way on the ground. The
//   light is slower than a fast car, so it can be got out from under; once it has lost the player it searches where it last had them, slowly, until somebody on
//   the ground sees them again. It does not follow through a gate.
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
    for (const o of [-0.6, 4]) { const x = q.x + lx * o, z = q.z + lz * o, c = SIDE.kit.prop('sedan', COP_BLACK); c.set(x, z, h + Math.PI / 2); c.cop = copDress(c.g, c.cg); B.cars.push({ c, s: SIDE.kit.solid(x, z, h + Math.PI / 2) }); }
    BLOCKS.push(B);
  }
  function unblock(B) { for (const q of B.cars) { q.c.drop(); q.s.drop(); } const i = BLOCKS.indexOf(B); if (i >= 0) BLOCKS.splice(i, 1); }
  function blocks(dt, stars, met) {
    for (let i = BLOCKS.length - 1; i >= 0; i--) { const B = BLOCKS[i], d = far(B.x, B.z); B.t += dt; if (d > 320 || (B.t > 75 && d > 70)) { unblock(B); continue; } B.cars.forEach((q, k) => copStrobe(q.c.cop, (Math.floor(t * 3) + k) % 2 + 1, d < 80, -1, d)); }   // (one that has been left behind, or has stood long enough, is cleared away)
    if (stars < 4 || !met || AFOOT || speed() < 7 || BLOCKS.length >= 2 || (blkT -= dt) > 0) return; blkT = 3;   // (if there is nowhere for one now, it is looked at again soon)
    const q = ahead(); if (!q) return; block(q); blkT = 20 - 4 * (stars - 4) + 6 * rnd(); X.say('They are blocking the road ahead', 2.2, true);
  }
  // ---- the helicopter
  function make() {
    const G = new THREE.Group(), navy = new THREE.MeshStandardMaterial({ color: 0x16202e, roughness: 0.5, metalness: 0.4 }), white = new THREE.MeshStandardMaterial({ color: 0xe9edf2, roughness: 0.5 }), glass = new THREE.MeshStandardMaterial({ color: 0x0c1116, roughness: 0.1, metalness: 0.9 });
    const add = (geo, mat, x, y, z) => { const m = new THREE.Mesh(geo, mat); m.position.set(x, y, z); G.add(m); return m; }, beam = { color: 0xcfe6ff, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, toneMapped: false, fog: false };
    add(new THREE.SphereGeometry(1, 16, 12).scale(1.15, 1.1, 2.1), navy, 0, 0, 0); add(new THREE.SphereGeometry(1, 12, 10).scale(0.96, 0.8, 1), glass, 0, 0.14, 1.22); add(new THREE.BoxGeometry(2.34, 0.3, 2.3), white, 0, -0.3, -0.25);   // the body, its glass, and a band round it
    add(new THREE.BoxGeometry(0.26, 0.3, 4.2), navy, 0, 0.25, -3.7); add(new THREE.BoxGeometry(0.08, 1.2, 0.7), white, 0, 0.8, -5.5); add(new THREE.BoxGeometry(0.06, 1.3, 0.14), navy, 0.16, 0.8, -5.5);                                    // the tail, its fin, and the little rotor on it
    for (const sx of [-1, 1]) { add(new THREE.BoxGeometry(0.1, 0.1, 3.2), navy, sx * 0.95, -1.4, 0.1); for (const sz of [0.9, -0.7]) add(new THREE.BoxGeometry(0.08, 0.55, 0.08), navy, sx * 0.9, -1.12, sz); }                               // the skids
    const rotor = new THREE.Group(); rotor.position.set(0, 1.3, 0); rotor.add(new THREE.Mesh(new THREE.BoxGeometry(9.6, 0.05, 0.3), navy)); rotor.add(new THREE.Mesh(new THREE.BoxGeometry(0.3, 0.05, 9.6), navy)); G.add(rotor); add(new THREE.CylinderGeometry(0.1, 0.1, 0.4, 8), navy, 0, 1.1, 0);
    const cone = new THREE.Mesh(new THREE.ConeGeometry(1, 1, 20, 1, true).translate(0, -0.5, 0), new THREE.MeshBasicMaterial(Object.assign({ opacity: 0.1, side: THREE.DoubleSide }, beam))), pool = new THREE.Mesh(new THREE.CircleGeometry(1, 28).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial(Object.assign({ opacity: 0.28 }, beam)));   // its light: a cone down to the ground, and the pool it throws there
    cone.renderOrder = 5; pool.renderOrder = 4; G.rotation.order = 'YXZ'; return { G, rotor, cone, pool };
  }
  function chop(vol) {             // the beat of its rotor: low, and no louder than it is near
    if (!snd) { if (!AUD.on || vol <= 0) return; try { const ctx = AUD.ctx, s = ctx.createBufferSource(), f = ctx.createBiquadFilter(), g = ctx.createGain(), l = ctx.createOscillator(), lg = ctx.createGain(), out = ctx.createGain(); s.buffer = AUD.nb; s.loop = true; f.type = 'lowpass'; f.frequency.value = 170; g.gain.value = 0.5; l.type = 'sine'; l.frequency.value = 11; lg.gain.value = 0.5; l.connect(lg); lg.connect(g.gain); out.gain.value = 0; s.connect(f); f.connect(g); g.connect(out); out.connect(AUD.master); s.start(); l.start(); snd = out; } catch (e) { snd = null; return; } }
    try { snd.gain.setTargetAtTime(vol, AUD.ctx.currentTime, 0.25); } catch (e) { }
  }
  function away(wait) { if (!H) return; for (const o of [H.G, H.cone, H.pool]) { o.visible = false; if (o.parent) o.parent.remove(o); } H = null; heliT = wait; chop(0); }
  function air(dt, stars, met, ground) {
    if (!H) {                      // none up: with five stars, and the player seen, one comes
      if (stars < 5 || !met) { heliT = Math.min(heliT, 4); return; } if ((heliT -= dt) > 0) return;
      H = HELI || (HELI = make()); const G = X.group(), a = rnd() * 6.283; for (const o of [H.G, H.cone, H.pool]) { o.visible = true; G.add(o); }
      Object.assign(H, { x: P.x + Math.sin(a) * 240, z: P.z + Math.cos(a) * 240, y: 62, h: a + Math.PI, lx: P.x + Math.sin(a) * 215, lz: P.z + Math.cos(a) * 215, kx: P.x, kz: P.z, on: false, lost: 0, out: 0, age: 0 }); X.say('A helicopter is on its way', 2.2, true); return;
    }
    H.age += dt; if (stars < 5 && !H.out) H.out = 0.01;
    if (H.out) {                   // done here: it climbs away, and is gone
      H.out += dt; const dx = H.x - P.x, dz = H.z - P.z, d = Math.hypot(dx, dz) || 1; H.x += dx / d * 34 * dt; H.z += dz / d * 34 * dt; H.y += 7 * dt; H.lx = H.x; H.lz = H.z; H.on = false; if (H.out > 7) { away(30); return; }
    } else {
      const knows = far(H.lx, H.lz) < EYE || ground; if (knows) { H.kx = P.x; H.kz = P.z; }   // where it makes for: the player, while it has them or is told where they are; else round where it last had them
      const tx = knows ? P.x : H.kx + Math.sin(H.age * 0.5) * 18, tz = knows ? P.z : H.kz + Math.cos(H.age * 0.5) * 18, dx = tx - H.lx, dz = tz - H.lz, d = Math.hypot(dx, dz), st = Math.min(d, (knows ? VL : V_SEARCH) * dt);
      if (d > 0.01) { H.lx += dx / d * st; H.lz += dz / d * st; let dh = Math.atan2(dx, dz) - H.h; while (dh > Math.PI) dh -= 2 * Math.PI; while (dh < -Math.PI) dh += 2 * Math.PI; H.h += dh * Math.min(1, dt * 1.5); }
      const on = far(H.lx, H.lz) < EYE; if (on && !H.on) { X.say('The helicopter has its light on you', 2.2, true); chime([233, 196]); } H.on = on; H.lost = on || ground ? 0 : H.lost + dt; if (H.lost > 45) H.out = 0.01;   // (three quarters of a minute with nobody seeing them: it gives up)
      const bx = H.lx - Math.sin(H.h) * 24, bz = H.lz - Math.cos(H.h) * 24, k = Math.min(1, dt * 1.3); H.x += (bx - H.x) * k; H.z += (bz - H.z) * k; H.y += (38 + Math.sin(H.age * 0.9) * 1.2 - H.y) * Math.min(1, dt * 0.8);
    }
    H.G.position.set(H.x, H.y, H.z); H.G.rotation.set(0.12, H.h, 0); H.rotor.rotation.y += dt * 26;
    const vx = H.lx - H.x, vy = -H.y + 0.1, vz = H.lz - H.z, len = Math.hypot(vx, vy, vz) || 1; H.cone.position.set(H.x, H.y - 1, H.z); H.cone.scale.set(7, len, 7); H.cone.quaternion.setFromUnitVectors(DOWN, AIM.set(vx / len, vy / len, vz / len));
    H.pool.position.set(H.lx, 0.09, H.lz); H.pool.scale.set(7, 1, 7); H.pool.material.opacity = H.on ? 0.4 : 0.24; chop(0.085 * clamp(1 - Math.hypot(far(H.x, H.z), H.y) / 260, 0, 1));
  }
  const DOWN = new THREE.Vector3(0, -1, 0), AIM = new THREE.Vector3();
  function stop(why) {             // the chase is over, or has left for another town: the street is cleared of it
    for (const B of BLOCKS.slice()) unblock(B); blkT = 5; away(why === 'town' ? 25 : 0);
  }
  return { plug: x => { X = x; }, stop, sees: () => !!H && H.on, up: () => !!H && !H.out,
    update(dt, stars, met, ground) { t += dt; blocks(dt, stars, met); air(dt, stars, met, ground); },
    pins(put) { for (const B of BLOCKS) put(B.x, B.z, '', '#3b6cff', false, 7); if (H) put(H.lx, H.lz, '', '#bfe3ff', false, 8); },
    state: () => ({ blocks: BLOCKS.map(B => [Math.round(B.x), Math.round(B.z)]), heli: H ? (H.out ? 'out' : H.on ? 'on' : 'up') : '', light: H ? [+H.lx.toFixed(1), +H.lz.toFixed(1)] : null, at: H ? [+H.x.toFixed(1), +H.y.toFixed(1), +H.z.toFixed(1)] : null }) };
})();
