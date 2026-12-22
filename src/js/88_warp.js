// =====================================================================================
// Travelling between the towns. Each town has a gate or two (73_gate.js). Driving into one: the screen floods with light, there
// is a second or so in a tunnel of streaking light while the towns change places, and the car rolls out of the gate at the far
// end (the one in that town that leads back) at the speed it went in. The skin of each gate shows the town on its far side: that
// town is drawn now and then, from its own gate, into a small picture (a town not yet built shows as plain light: it is built the
// first time the car goes through to it).
// =====================================================================================
const WARP = (() => {
  if (Object.keys(TOWN_DATA).length < 2) return { step() { }, frame() { }, flying: () => false, fly() { }, busy: () => false, skip() { }, warmUp() { }, mini() { }, map() { }, inGate: () => 0, state: () => ({ phase: 0 }) };
  const ov = document.createElement('div'); ov.id = 'warp'; document.body.appendChild(ov);
  // ---- the view through the gate
  const flt = renderer.capabilities.isWebGL2 ? !!renderer.extensions.get('EXT_color_buffer_float') : !!renderer.extensions.get('EXT_color_buffer_half_float');
  const SEEN = [], seen = i => SEEN[i] || (SEEN[i] = { rt: new THREE.WebGLRenderTarget(512, 288, { type: flt ? THREE.HalfFloatType : THREE.UnsignedByteType, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter, generateMipmaps: false }), at: -1e9, tod: '' });   // the picture in each gate of the town in play, by the gate's place in the town's list
  const back = (g, from) => { const there = TOWNS[g.to]; return (there && (there.x.GATES.find(q => q.to === from) || there.x.GATES[0])) || null; };   // the gate at the far end of g: the one in that town that leads back here
  const warm = new THREE.WebGLRenderTarget(64, 36), pcam = new THREE.PerspectiveCamera(64, 16 / 9, 0.4, 3000);
  let snaps = 0; const warmed = new Set();
  function draw(there, target) {   // the other town, drawn from pcam into a picture: this town is put out of sight for it, and so are the name tags that float in the scene
    const here = TOWN, auto = renderer.shadowMap.autoUpdate, rt0 = renderer.getRenderTarget(), tags = scene.children.filter(o => o.isSprite && o.visible);
    here.world.visible = false; there.world.visible = true; for (const o of tags) o.visible = false; there.x.cullTown(pcam); renderer.shadowMap.autoUpdate = false;
    renderer.setRenderTarget(target); renderer.render(scene, pcam); renderer.setRenderTarget(rt0);
    renderer.shadowMap.autoUpdate = auto; there.world.visible = false; here.world.visible = true; for (const o of tags) o.visible = true;
  }
  function snapshot(t, g, i) {
    const there = TOWNS[g.to], g2 = back(g, TOWN.id); if (!g2) return;
    pcam.position.set(-(g2.x - g2.f[0] * 1.2), 2.6, g2.z - g2.f[1] * 1.2); pcam.up.set(0, 1, 0); pcam.lookAt(-(g2.x - g2.f[0] * 80), 2.6, g2.z - g2.f[1] * 80); pcam.updateMatrixWorld();
    const s = seen(i); draw(there, s.rt); g.show(s.rt.texture, true); s.at = t; s.tod = todName; snaps++;
  }
  function warmUp() {              // while the loading screen is still up: each of the other towns drawn once, all of it, from high above and very small, so that the first look through a gate (and the first minute there) does not stall on it
    for (const id in TOWNS) {
      const there = TOWNS[id]; if (there === TOWN || warmed.has(id)) continue; warmed.add(id); const b = there.D.bbox, cx = (b[0] + b[2]) / 2, cz = (b[1] + b[3]) / 2;
      try { pcam.position.set(-cx, 950, cz); pcam.up.set(0, 0, 1); pcam.lookAt(-cx, 0, cz); pcam.updateMatrixWorld(); draw(there, warm); } catch (e) { }
    }
  }
  // ---- the tunnel between: one rectangle over the whole screen, all of it done in the shader
  const tun = new THREE.ShaderMaterial({
    depthTest: false, depthWrite: false, uniforms: { uT: { value: 0 }, uP: { value: 0 }, uA: { value: 1.6 } },
    vertexShader: 'varying vec2 vU; void main(){ vU = uv; gl_Position = vec4(position.xy, 0.0, 1.0); }',
    fragmentShader: `
      uniform float uT, uP, uA; varying vec2 vU;
      float hsh(vec2 p){ return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
      void main(){
        vec2 p = (vU - 0.5) * vec2(uA, 1.0); float r = length(p) + 1e-4, a = atan(p.y, p.x), z = 0.32 / (r + 0.03), sp = uT * 5.0;
        float s1 = sin(a * 9.0 + z * 2.1 - sp * 3.0), s2 = sin(a * 17.0 - z * 3.3 - sp * 4.1 + 1.7), s3 = sin(a * 5.0 + z * 0.9 - sp * 1.3 + 4.0);
        float streak = pow(max(0.0, s1 * 0.5 + s2 * 0.35 + s3 * 0.35), 2.2) * 2.4;
        float ai = floor((a + 3.14159265) / 6.2831853 * 120.0), dash = fract(hsh(vec2(ai, 3.1)) + z * 0.55 - sp * (0.5 + hsh(vec2(ai, 9.7)))), star = smoothstep(0.9, 1.0, dash) * step(0.55, hsh(vec2(ai, 5.3)));
        float rings = pow(0.5 + 0.5 * sin(z * 3.2 - sp * 2.4), 6.0);
        vec3 cyan = vec3(0.1, 0.86, 1.0), pink = vec3(1.0, 0.25, 0.62), blue = vec3(0.12, 0.2, 0.75);
        vec3 c = blue * 0.16 + mix(cyan, pink, 0.5 + 0.5 * sin(a * 2.0 + uT * 1.3 + z * 0.4)) * (streak + rings * 0.5) + vec3(0.9, 1.0, 1.0) * star * 1.4;
        c *= smoothstep(0.02, 0.3, r) * (0.55 + 0.45 * smoothstep(1.1, 0.2, r));
        c += vec3(0.85, 0.97, 1.0) * (0.05 / (r * r * 9.0 + 0.012));                     // the light at the far end
        float white = (1.0 - smoothstep(0.0, 0.14, uP)) + smoothstep(0.8, 1.0, uP) + smoothstep(0.62, 1.0, uP) * (0.02 / (r * r + 0.02));
        gl_FragColor = vec4(mix(c, vec3(1.0), clamp(white, 0.0, 1.0)), 1.0);
      }`
  });
  const tscene = new THREE.Scene(), tcam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1); { const q = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), tun); q.frustumCulled = false; tscene.add(q); }
  function sound() {
    if (!AUD.on || !AUD.ctx) return;
    try {
      const c = AUD.ctx, t0 = c.currentTime, o = c.createOscillator(), g = c.createGain(), lp = c.createBiquadFilter(), o2 = c.createOscillator(), g2 = c.createGain();
      o.type = 'sawtooth'; o.frequency.setValueAtTime(70, t0); o.frequency.exponentialRampToValueAtTime(880, t0 + 0.55); o.frequency.exponentialRampToValueAtTime(130, t0 + 2.0);
      lp.type = 'lowpass'; lp.frequency.setValueAtTime(300, t0); lp.frequency.exponentialRampToValueAtTime(3600, t0 + 0.55); lp.frequency.exponentialRampToValueAtTime(420, t0 + 2.0);
      g.gain.setValueAtTime(0.0001, t0); g.gain.exponentialRampToValueAtTime(0.2, t0 + 0.25); g.gain.exponentialRampToValueAtTime(0.0001, t0 + 2.2); o.connect(lp); lp.connect(g); g.connect(AUD.master); o.start(t0); o.stop(t0 + 2.3);
      o2.type = 'sine'; o2.frequency.setValueAtTime(1100, t0); o2.frequency.exponentialRampToValueAtTime(2300, t0 + 1.5); g2.gain.setValueAtTime(0.0001, t0); g2.gain.exponentialRampToValueAtTime(0.05, t0 + 0.4); g2.gain.exponentialRampToValueAtTime(0.0001, t0 + 1.8); o2.connect(g2); g2.connect(AUD.master); o2.start(t0); o2.stop(t0 + 1.9);
    } catch (e) { }
  }
  // ---- going through
  const IN = 0.22, FLY = 1.25, OUT = 0.85;
  let phase = 0, pt = 0, prevS = [], v0 = 0, shutT = -99, trips = 0, via = null, inG = 0;      // via: the gate the car is going into; inG: the one it last came out of (its place in this town's list)
  TOWN_HOOKS.push(() => { prevS = []; for (const s of SEEN) if (s) s.at = -1e9; });
  function go(g) { via = g; phase = 1; pt = 0; v0 = clamp(Math.abs(P.v), 9, 17); document.body.classList.add('warp'); NAV.close(); BIGMAP.close(); sound(); }
  function arrive() {              // the towns change places, and the car is put down just inside the far gate, heading into town
    const from = TOWN.id; HUNT.quit(); useTown(via.to); const g = GATES.find(q => q.to === from) || GATES[0]; inG = Math.max(0, GATES.indexOf(g)); trips++;
    P.x = g.x - g.f[0] * 7 - g.r[0] * g.lane; P.z = g.z - g.f[1] * 7 - g.r[1] * g.lane; P.h = ((g.h + 180) % 360) * D2R; P.v = v0; P.steer = 0; camInit = false; prevS = [];
    TRAF.clear(P.x, P.z, 24);
    phase = 2; pt = 0; tun.uniforms.uA.value = innerWidth / innerHeight;
    try { updateCamera(0.016); cullTown(); const rt0 = renderer.getRenderTarget(); renderer.setRenderTarget(warm); renderer.render(scene, camera); renderer.setRenderTarget(rt0); } catch (e) { }   // the new town drawn once out of sight, so that its first frame on screen does not stall
    warmed.add(TOWN.id); warmUp();      // (and any town that was built just now, for its gate here)
  }
  function landed() { phase = 3; pt = 0; ov.style.opacity = 1; document.body.classList.remove('warp'); toast('Welcome to ' + townName(), '#12798a', 3.2); chime([523, 784, 1047]); HUD.lookT = 0; }
  function step(t) {               // each step of the town: has the car gone into a gate?
    if (MODE !== 'drive') return;
    for (let i = 0; i < GATES.length; i++) {
      const g = GATES[i], dx = P.x - g.x, dz = P.z - g.z, lat = dx * g.r[0] + dz * g.r[1]; let s = dx * g.f[0] + dz * g.f[1]; const was = prevS[i];
      if (phase === 0 && was !== undefined && was < -1.7 && s >= -1.7 && Math.abs(lat) < g.a - 0.6) {
        if (HUNT.on() || MISSION.shut(g) || CITY.shut(g)) {          /* shut: the car is turned back, as from a wall (a mission opens the gate it sends the car through) */
          P.x -= g.f[0] * (s + 1.75); P.z -= g.f[1] * (s + 1.75); P.v *= -0.3; s = -1.75;
          if (t - shutT > 4) { toast(CITY.shut(g) ? CITY.shutText(g) : MISSION.on() ? 'The gate is shut during a job' : 'The gate is shut while a Manhunt is on', '#3a4a5c', 3); shutT = t; }
        } else go(g);
      }
      prevS[i] = s;
    }
    if (phase === 1) P.v = Math.max(P.v, 9);
  }
  function frame(t, raw) {         // each frame the town is on screen: the gates' own motion, the picture in the nearest of them, and the light flooding in or draining away
    const hunt = HUNT.on(); let bi = -1, bd = 300;
    for (let i = 0; i < GATES.length; i++) { const g = GATES[i]; g.update(t, hunt || MISSION.shut(g) || CITY.shut(g)); const d = Math.hypot(P.x - g.x, P.z - g.z), s = seen(i); if (d < bd && (t - s.at > 10 || s.tod !== todName)) { bd = d; bi = i; } }
    if (bi >= 0 && phase === 0 && MODE === 'drive') snapshot(t, GATES[bi], bi);
    if (phase === 1) {
      pt += raw; ov.style.opacity = Math.min(1, pt / IN).toFixed(3);
      if (pt >= IN) { if (!TOWNS[via.to] && !ov.firstChild) { const s = document.createElement('span'); s.textContent = 'Building downtown ' + TOWN_INFO[via.to].name + '…'; ov.appendChild(s); return; }   /* a town nobody has been to yet is built now: the light says so, for the second or two it takes (one frame for the words to show) */ arrive(); ov.textContent = ''; }
    }
    else if (phase === 3) { pt += raw; ov.style.opacity = Math.max(0, 1 - pt / OUT).toFixed(3); if (pt >= OUT) { phase = 0; ov.style.opacity = 0; } }
  }
  function fly(raw) {              // between the towns: only the tunnel is drawn
    pt += raw; if (TEST.warpHold) pt = FLY * TEST.warpHold; tun.uniforms.uT.value += raw; tun.uniforms.uP.value = Math.min(1, pt / FLY); ov.style.opacity = 0; renderer.render(tscene, tcam); if (pt >= FLY) landed();
  }
  function skip() { if (phase === 1) arrive(); if (phase === 2) landed(); phase = 0; ov.style.opacity = 0; ov.textContent = ''; document.body.classList.remove('warp'); }   // straight to the far side (tests)
  const dot = (g, x, y, k) => { g.lineWidth = 3.2 * k; g.strokeStyle = '#19c3d6'; g.fillStyle = '#ff3d95'; g.beginPath(); g.arc(x, y, 7 * k, 0, 6.283); g.stroke(); g.beginPath(); g.arc(x, y, 2.8 * k, 0, 6.283); g.fill(); };
  function mini(g) { for (const q of GATES) dot(g, MAPIMG.X(q.x), MAPIMG.Y(q.z), 1.5); }      // drawn in map-image coordinates
  function map(g, X, Y, font) {    // on the full map, with where it leads
    for (const q of GATES) {
      const x = X(q.x), y = Y(q.z), name = 'Gate to ' + TOWN_INFO[q.to].name; dot(g, x, y, 1); g.font = '700 12' + font; g.textBaseline = 'middle'; const w = g.measureText(name).width, left = x + 14 + w > X(D.bbox[2]) + 20; g.textAlign = left ? 'right' : 'left';
      g.strokeStyle = 'rgba(255,255,255,.95)'; g.lineWidth = 3.4; g.strokeText(name, x + (left ? -13 : 13), y); g.fillStyle = '#0d7d8c'; g.fillText(name, x + (left ? -13 : 13), y);
    }
  }
  const nearS = () => { let b = null, bd = 1e9; GATES.forEach((g, i) => { const d = Math.hypot(P.x - g.x, P.z - g.z); if (d < bd && prevS[i] !== undefined) { bd = d; b = +prevS[i].toFixed(1); } }); return b; };
  return { step, frame, fly, skip, warmUp, mini, map, inGate: () => inG, flying: () => phase === 2 && MODE === 'drive', busy: () => phase !== 0, state: () => ({ phase, town: TOWN.id, trips, snaps, s: nearS(), gate: inG }) };
})();

function restartHome() {          // R: back to the start on Market St in Kirkland, from wherever the car is, Redmond included
  if (MISSION.on()) { MISSION.again(); return; }   // (on a mission R starts the mission again)
  if (TOWN.id !== 'kirkland') { HUNT.quit(); NAV.close(); BIGMAP.close(); useTown('kirkland'); toast('Back on Market St', '#12798a', 2.2); }
  resetPlayer(); TRAF.clear(START.x, START.z, 24); WRECK.restoreAll();   // (and whatever has been knocked down is standing again)
}
