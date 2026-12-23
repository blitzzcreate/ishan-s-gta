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
  const picture = () => { const o = { type: flt ? THREE.HalfFloatType : THREE.UnsignedByteType, format: THREE.RGBAFormat, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter, generateMipmaps: false }; if (!(SAMPLES > 1 && flt) || TEST.plain) return new THREE.WebGLRenderTarget(896, 504, o); const t = new THREE.WebGLMultisampleRenderTarget(896, 504, o); t.samples = Math.min(4, SAMPLES); return t; };      // (as smooth at the edges as the picture it is seen in)
  const SEEN = [], seen = i => SEEN[i] || (SEEN[i] = { rt: picture(), at: -1e9, tod: '' });   // the picture in each gate of the town in play, by the gate's place in the town's list
  const back = (g, from) => { const there = TOWNS[g.to]; return (there && (there.x.GATES.find(q => q.to === from) || there.x.GATES[0])) || null; };   // the gate at the far end of g: the one in that town that leads back here
  const warm = new THREE.WebGLRenderTarget(64, 36), pcam = new THREE.PerspectiveCamera(64, 16 / 9, 0.4, 7000);
  let snaps = 0; const warmed = new Set();
  function draw(there, target) {   // the other town, drawn from pcam into a picture: this town is put out of sight for it, and so are the name tags that float in the scene
    const here = TOWN, auto = renderer.shadowMap.autoUpdate, rt0 = renderer.getRenderTarget(), tags = scene.children.filter(o => o.isSprite && o.visible);
    here.world.visible = false; there.world.visible = true; for (const o of tags) o.visible = false; there.x.cullTown(pcam); renderer.shadowMap.autoUpdate = false; const skyAt = [sky, backdrop].map(o => o.position.clone()); sky.position.copy(pcam.position); backdrop.position.x = pcam.position.x; backdrop.position.z = pcam.position.z;
    renderer.setRenderTarget(target); renderer.render(scene, pcam); renderer.setRenderTarget(rt0);
    [sky, backdrop].forEach((o, i) => o.position.copy(skyAt[i])); renderer.shadowMap.autoUpdate = auto; there.world.visible = false; here.world.visible = true; for (const o of tags) o.visible = true;
  }
  const gateView = g => { pcam.position.set(-(g.x - g.f[0] * 1.2), 2.6, g.z - g.f[1] * 1.2); pcam.up.set(0, 1, 0); pcam.lookAt(-(g.x - g.f[0] * 80), 2.6, g.z - g.f[1] * 80); pcam.updateMatrixWorld(); };      // where a gate's picture is taken from: just inside it, looking into its town
  function snapshot(t, g, i) {
    const there = TOWNS[g.to], g2 = back(g, TOWN.id); if (!g2) return;
    gateView(g2); const s = seen(i); draw(there, s.rt); g.show(s.rt.texture, true); s.at = t; s.tod = todName; snaps++;
  }
  function warmUp() {              // while the loading screen is still up: each of the other towns drawn once, all of it, from high above and very small, so that the first look through a gate (and the first minute there) does not stall on it
    for (const id in TOWNS) {
      const there = TOWNS[id]; if (there === TOWN || warmed.has(id)) continue; warmed.add(id); const b = there.D.bbox, cx = (b[0] + b[2]) / 2, cz = (b[1] + b[3]) / 2;
      try { pcam.position.set(-cx, 950, cz); pcam.up.set(0, 0, 1); pcam.lookAt(-cx, 0, cz); pcam.updateMatrixWorld(); draw(there, warm); } catch (e) { }
    }
  }
  // ---- the tunnel between: one rectangle over the whole screen, all of it done in the shader: the tunnel seen in the gates (19_tunnel.js), from a car's height, at speed
  const tun = new THREE.ShaderMaterial({
    depthTest: false, depthWrite: false, toneMapped: false, uniforms: { uT: { value: 0 }, uP: { value: 0 }, uA: { value: 1.6 }, tFar: { value: null }, uFar: { value: 0 }, uPlain: { value: 0 } },
    vertexShader: 'varying vec2 vU; void main(){ vU = uv; gl_Position = vec4(position.xy, 0.0, 1.0); }',
    fragmentShader: `
uniform float uT, uP, uA, uFar, uPlain; uniform sampler2D tFar; varying vec2 vU;
${TUNNEL_GLSL}
void main() {
 vec2 q = ( vU - 0.5 ) * vec2( uA, 1.0 ), R = vec2( 7.2, 5.0 ); float r = length( q ), sw = sin( uT * 1.9 ) * 0.10, L = 7.0 + 92.0 * pow( 1.0 - uP, 1.7 ), k; vec3 e, d = normalize( vec3( ( q.x * cos( sw ) - q.y * sin( sw ) ) * 1.5, ( q.x * sin( sw ) + q.y * cos( sw ) ) * 1.5 + 0.02, 1.0 ) ); tBlur = 0.09; tRing = 11.0;
 vec3 c = tunnel( vec3( 0.0, - 0.7, 0.0 ), d, R, - 2.4, L, - uT * 9.0, k, e ) * vec3( 0.85, 0.9, 1.0 );
 // the far end: the town that is waiting there, brighter than all this, and its light down the tube and along the wet road
 vec2 f = e.xy / R; vec3 far = vec3( 0.55, 0.86, 1.0 ) * ( 0.9 + 1.4 * exp( - dot( f, f ) * 3.0 ) ); if ( uFar > 0.0 ) far = mix( far, min( texture2D( tFar, 0.5 + f * vec2( 0.38, 0.47 ) ).rgb, 6.0 ) * 1.25 + 0.03, uFar );
 c += k * far * ( k < 1.0 ? 0.55 : 1.0 ) * smoothstep( 1.0, 0.94, dot( f, f ) );
 float a = 5.0 / L / 1.5, g = max( r - a * 0.9, 0.0 ); c += vec3( 0.16, 0.55, 1.0 ) * ( 0.05 + 0.10 * uP ) * exp( - g * ( 9.0 - 5.0 * uP ) ) * ( k > 0.0 ? 0.15 : 1.0 );
 { float y = - q.y - a * 0.3; if ( y > 0.0 ) c += vec3( 0.45, 0.78, 1.0 ) * 0.16 * exp( - pow( q.x / ( a * 0.8 + y * 0.16 ), 2.0 ) ) * exp( - y * 5.0 ); }
 c *= 1.0 - 0.5 * smoothstep( 0.35, 1.1, r );
 float white = 1.0 - smoothstep( 0.0, 0.16, uP ) + smoothstep( 0.84, 1.0, uP ); c = mix( c, vec3( 14.0 ), clamp( white, 0.0, 1.0 ) * clamp( white, 0.0, 1.0 ) );
 if ( uPlain > 0.5 ) c = 1.0 - exp( - c * 1.25 );
 gl_FragColor = vec4( c, 1.0 );
 #include <encodings_fragment>
}`
  });
  const LOOK = { con: 1.22, sat: 1.18, tint: new THREE.Vector3(1, 1, 1), lift: new THREE.Vector3(0, 0, 0), bloom: 0.16, vig: 0.30, ao: 0, shaft: 0 };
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
    const from = TOWN.id, i0 = Math.max(0, GATES.indexOf(via)), was = SEEN[i0], shown = !!(was && was.at > -1e8 && was.tod === todName); HUNT.quit(); useTown(via.to); const g = GATES.find(q => q.to === from) || GATES[0]; inG = Math.max(0, GATES.indexOf(g)); trips++;
    P.x = g.x - g.f[0] * 7 - g.r[0] * g.lane; P.z = g.z - g.f[1] * 7 - g.r[1] * g.lane; P.h = ((g.h + 180) % 360) * D2R; P.v = v0; P.steer = 0; camInit = false; prevS = [];
    TRAF.clear(P.x, P.z, 24);
    phase = 2; pt = 0; tun.uniforms.uA.value = innerWidth / innerHeight;
    try { const s = seen(i0); if (!shown) { gateView(g); draw(TOWN, s.rt); } tun.uniforms.tFar.value = s.rt.texture; tun.uniforms.uFar.value = 1; } catch (e) { tun.uniforms.uFar.value = 0; }      // (what is at the end of the tunnel: the picture that was in the gate, or one made now if there was none)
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
    pt += raw; if (TEST.warpHold) pt = FLY * TEST.warpHold; tun.uniforms.uT.value += raw; tun.uniforms.uP.value = Math.min(1, pt / FLY); ov.style.opacity = 0; tun.uniforms.uPlain.value = POST.on ? 0 : 1; POST.render(tscene, tcam, { ao: 0, grade: LOOK }); if (pt >= FLY) landed();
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
