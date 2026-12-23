// =====================================================================================
// Police dress for a car: white doors and roof over black paint, POLICE on the doors, a
// push bar, and a bar of lights on the roof whose red and blue halves flash in turn.
// Worn by the cars that come after the player's car in a Pursuit (70_traffic.js) and by
// the player's own car in a Manhunt (60_car.js, 86_hunt.js). The lettering is plain: no
// real force's badge, crest or colors are copied. (How the dress is shaped: copShape, 48_carfleet.js.)
// =====================================================================================
const COP_BLACK = 0x0b0c0e, COP_ADD = { ...ADDED, fog: false };
const copGlowTex = (() => { const N = 128, c = mkCanvas(N, N), g = c.getContext('2d'), im = g.createImageData(N, N), d = im.data; for (let i = 0; i < N * N; i++) { const r = Math.min(1, Math.hypot((i % N + 0.5) / N * 2 - 1, (Math.floor(i / N) + 0.5) / N * 2 - 1)), k = 1 - r; d[i * 4] = d[i * 4 + 1] = d[i * 4 + 2] = 255; d[i * 4 + 3] = 255 * k * k * (0.55 * Math.exp(-r * 5) + 0.45 * Math.exp(-r * r * 90)); } g.putImageData(im, 0, 0); return new THREE.CanvasTexture(c); })();       // a light seen through air: bright in the middle, fading to nothing with no edge
// The glare of a lamp is something in the eye, not in the street: it is drawn as if it stood a little nearer than its lamp, and thins out toward the ground where the road would cut it off with a hard edge
function glareMat(m) {
  m.onBeforeCompile = sh => {
    withGU(sh); sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nvarying float vGy;').replace('gl_Position = projectionMatrix * mvPosition;', `gl_Position = projectionMatrix * mvPosition; vGy = modelMatrix[ 3 ].y + dot( rotatedPosition, normalize( modelViewMatrix[ 1 ].xyz ).xy );      // (three.js hands a sprite neither the view matrix nor where the camera is: which way is up is told by the car it hangs on)
 { vec4 q = projectionMatrix * vec4( 0.0, 0.0, min( mvPosition.z + 1.2, - 0.3 ), 1.0 ); gl_Position.z = q.z / q.w * gl_Position.w; }`);
    sh.fragmentShader = sh.fragmentShader.replace('#include <common>', '#include <common>\nvarying float vGy;').replace('vec4 diffuseColor = vec4( diffuse, opacity );', 'vec4 diffuseColor = vec4( diffuse, opacity * smoothstep( 0.0, 0.55, vGy ) );');
  };
  m.customProgramCacheKey = () => 'glare'; return m;
}
const COP_HUES = [0xff1a0a, 0x2a62ff];   // the red side and the blue side
const copGlareMat = COP_HUES.map(hex => { const m = glareMat(new THREE.SpriteMaterial({ ...ADDED, map: copGlowTex, color: hex, fog: false })); m.toneMapped = false; return m; });   // (kept out of the tone mapping, which turns a bright red to orange)
// the light a bar throws on the road is the one large thing here, so it never flashes: it turns from red to blue and back, in steps too small to see
const COP_WASH = 16, copPoolMat = Array.from({ length: COP_WASH }, (_, i) => { const m = new THREE.MeshBasicMaterial({ map: copGlowTex, color: new THREE.Color(COP_HUES[0]).lerp(new THREE.Color(COP_HUES[1]), i / (COP_WASH - 1)), opacity: 0.4 }); Object.assign(m, COP_ADD); m.toneMapped = false; return m; });
NIGHT.hooks.push(t => { const n = t.night; for (const m of copPoolMat) m.opacity = n >= 1 ? 0.30 : n > 0 ? 0.12 : 0.05; for (const m of copGlareMat) m.opacity = n >= 1 ? 1 : n > 0 ? 0.85 : 0.7; });   // by day the road hardly shows it
const copLampMat = [0xff3a26, 0x4d86ff].map(hex => { const m = new THREE.MeshBasicMaterial({ color: hex, fog: false }); m.toneMapped = false; return m; });   // a lens of the light bar while it is lit
const copPoolGeo = new THREE.PlaneGeometry(22, 22).rotateX(-Math.PI / 2);

// the dress put on a car: g is the group that carries the body (and gp the one that lies flat on the road, where they differ). by: the car as its Fleet keeps it (48_carfleet.js), which
// then draws it in black with the dress worked in; the player's own car is built with it (60_car.js). Three things show which side of the bar is lit: the lens itself, a glare over it
// that carries a long way, and its light on the road
function copDress(g, cg, gp = g, by = null) {
  const b = carWith(cg.type, cg.q, true).bar, lamp = new THREE.Mesh(roundBox(1, 1, 1, 0.2), copLampMat[0]), glare = new THREE.Sprite(copGlareMat[0]), pool = new THREE.Mesh(copPoolGeo, copPoolMat[0]); let was = null; if (by) { was = by.color; by.cop = true; by.hue.copy(C(COP_BLACK)); }
  lamp.scale.set(b.w + 0.008, 0.066, 0.268); lamp.position.set(-b.x, b.y, b.z); lamp.visible = false;
  glare.scale.set(2.9, 2.9, 1); glare.position.set(-b.x, b.y + 0.05, b.z); glare.renderOrder = 6; glare.visible = false; pool.position.set(0, 0.03, 0.4); pool.renderOrder = 4; pool.visible = false;
  g.add(lamp); g.add(glare); gp.add(pool); return { by, was, lamp, glare, pool, bar: b, st: 0, near: true, wash: -1, gs: 2.9, gp };
}
// st: 0 dark, 1 the red side lit, 2 the blue side. near: close enough for the lens itself to be worth drawing. wash: the step of the road light's color (-1: none).
// d: how far the camera is: close up the glare is drawn smaller, so that what flashes never takes up much of the picture
function copStrobe(k, st, near, wash = -1, d = 99) {
  if (wash !== k.wash) { k.wash = wash; k.pool.visible = wash >= 0; if (wash >= 0) k.pool.material = copPoolMat[wash]; }
  const gs = clamp(d * 0.16, 0.8, 2.9); if (Math.abs(gs - k.gs) > 0.04) { k.gs = gs; k.glare.scale.set(gs, gs, 1); }
  if (st === k.st && near === k.near) return; k.st = st; k.near = near; const on = st > 0;
  k.glare.visible = on; k.lamp.visible = on && near;
  if (on) { const i = st - 1, x = (i ? 1 : -1) * k.bar.x; k.glare.material = copGlareMat[i]; k.glare.position.x = x; k.lamp.material = copLampMat[i]; k.lamp.position.x = x; }
}
function copStrip(g, k) { if (k.by) { k.by.cop = false; carTint(k.by, k.was); } g.remove(k.lamp); g.remove(k.glare); k.gp.remove(k.pool); }
// which side is lit at a time: each side gives two quick flashes, then the other. ph (0 to 1) puts cars out of step with each other.
// Someone who has asked their system for less motion gets the two sides taking slow turns instead, with no flashes
const COP_CALM = !!(TEST.copcalm || (window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches)), COP_HZ = COP_CALM ? 0.5 : 1.1;
const copState = (t, ph) => { if (TEST.copst !== undefined) return TEST.copst; const u = (t * COP_HZ + ph) % 1, v = (u % 0.5) * 2; return COP_CALM || v < 0.3 || (v > 0.44 && v < 0.74) ? (u < 0.5 ? 1 : 2) : 0; };
const copWash = (t, ph) => TEST.copst ? (TEST.copst - 1) * (COP_WASH - 1) : Math.round((0.5 - 0.5 * Math.sin(2 * Math.PI * (t * COP_HZ + ph))) * (COP_WASH - 1));   // red in the middle of the red side's turn, blue in the middle of the blue side's
