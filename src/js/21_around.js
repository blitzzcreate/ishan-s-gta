// =====================================================================================
// AROUND: the street as shiny things in it see it. A picture all round of the real houses, shops, cars and trees near the player, six sides of a cube, drawn small and one side at a time while the game goes on. Every pane, car and
// wet road mirrors it (12_render.js: around), in place of nothing but sky. In its fourth number it keeps how far away everything is, so that a window mirrors the house that stands across from it, and not what one would see from
// where the picture was taken. Where nothing stands it is empty, and the sky shows as before. Off on the two lowest levels.
//   AROUND.frame()  once a picture, before it is drawn     AROUND.but(object, ...)  what is never to be seen in it: the player's own car
// =====================================================================================
const AROUND = (() => {
  const on = renderer.capabilities.isWebGL2 && HDR_OK && !TEST.noaround, LAY = 9, S = 256, FAR = 95; if (!on) return { on, frame() { }, but() { }, again() { } };
  const cube = (s, d) => { const t = new THREE.WebGLCubeRenderTarget(s, { type: THREE.HalfFloatType, format: THREE.RGBAFormat, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter, magFilter: THREE.LinearFilter, depthBuffer: d }); t.texture.generateMipmaps = true; return t; };
  const NONE = cube(4, false), rig = new THREE.CubeCamera(0.4, FAR, NONE), O = GU.uStO.value, K = GU.uStK.value, at = new THREE.Vector3(1e9, 0, 0), _c = new THREE.Color(), not = new Set([sky, backdrop]), ORDER = [0, 4, 1, 5, 0, 4, 1, 5, 2, 0, 4, 1, 5, 0, 4, 1, 5, 3]; GU.uStC.value = NONE.texture;
  for (const c of rig.children) c.layers.set(LAY); for (const l of [sunLight, sunFar, hemi]) l.layers.enable(LAY); let rt = null, n = 0, k = 0, have = 0, tick = 0, walk = null, seen = '', busy = false;
  // it shows in the street only, not in the garage or on a portrait: every one of those is a scene of its own
  const before = scene.onBeforeRender; scene.onBeforeRender = (...a) => { before(...a); if (!busy) K.x = k; }; scene.onAfterRender = () => { if (!busy) K.x = 0; };
  // What is to be seen in it is on a layer of its own. Left out: what is small or has very many corners (leaves, grass, crowds), and lights that are only drawn on. Whatever is new in the scene is sorted a little at a time
  const wants = m => { if (!m.isMesh || !m.geometry || !m.material) return false; const g = m.geometry, q = Array.isArray(m.material) ? m.material[0] : m.material, i = g.index ? g.index.count : g.attributes.position ? g.attributes.position.count : 0; if (!i || m.name === 'laid together' || m.name === 'window' || q.isShaderMaterial && !q.lights && !(q.isRawShaderMaterial && !q.transparent && i < 60000 && (m.layers.mask & 64))) return false;      // (64: what is part of a room behind its front, 53_interior.js: the walls of it)
    if (q.blending === THREE.AdditiveBlending || q.colorWrite === false) return false; return i / 3 * (m.isInstancedMesh ? Math.min(m.instanceMatrix.count, 40) : 1) < 60000; };
  function sort() {
    if (!walk || !walk.length) { if (tick % 90) return; walk = [scene]; } for (let i = 0; i < 160 && walk.length; i++) { const o = walk.pop(); if (not.has(o)) continue; if (o.isMesh && !o.userData.around) { o.userData.around = 1; if (wants(o)) { o.layers.enable(LAY); const q = o.material; if (q.customProgramCacheKey && /^facade/.test(q.customProgramCacheKey())) panes.push(o); } } for (const c of o.children) walk.push(c); }
  }
  // whether there are any windows within 40 m: below the best level it is only drawn where there are
  const panes = [], _s = new THREE.Sphere(); let glass = true; function look(x, y, z) { glass = false; for (const o of panes) { if (!o.parent || !o.visible) continue; if (!o.geometry.boundingSphere) o.geometry.computeBoundingSphere(); _s.copy(o.geometry.boundingSphere).applyMatrix4(o.matrixWorld); if (Math.hypot(_s.center.x - x, _s.center.y - y, _s.center.z - z) < _s.radius + 40) { glass = true; return; } } }
  function side(i, x, y, z) {
    const c = rig.children[i], r0 = renderer.getRenderTarget(), au = renderer.shadowMap.autoUpdate, su = scene.autoUpdate, ex = renderer.toneMappingExposure, ca = renderer.getClearAlpha(), hid = [], see = GU.uSee.value.w, ux = GU.uExpo ? GU.uExpo.value : 1, me = AFOOT ? FOOT.fig && FOOT.fig.root : hero && hero.root; renderer.getClearColor(_c); if (me && me.visible) { me.visible = false; hid.push(me); } for (const o of not) if (o.visible) { o.visible = false; hid.push(o); }
    c.position.set(x, y, z); c.updateMatrixWorld(true); O.set([x, y, z], i * 3); renderer.shadowMap.autoUpdate = scene.autoUpdate = false; renderer.toneMappingExposure = 1; if (GU.uExpo) GU.uExpo.value = 1; GU.uStC.value = NONE.texture; GU.uSee.value.w = 0; busy = true; K.x = 0; K.w = 1; renderer.setClearColor(0x000000, 0);
    renderer.setRenderTarget(rt, i); renderer.clear(); renderer.render(scene, c); renderer.setRenderTarget(r0); renderer.setClearColor(_c, ca); renderer.toneMappingExposure = ex; if (GU.uExpo) GU.uExpo.value = ux; renderer.shadowMap.autoUpdate = au; scene.autoUpdate = su; GU.uStC.value = rt.texture; GU.uSee.value.w = see; busy = false; K.w = 0; for (const o of hid) o.visible = true;
  }
  function frame() {
    tick++; const lv = POST.on ? POST.Q.level : 0; if (lv < 2 || !world.visible) { k = have = 0; return; } sort(); if (tick % (5 - lv) || INTERIOR.inside) return;      // (from within a room it is not renewed)
   
    const free = !!TEST.eye, x = free ? camera.position.x : -P.x, z = free ? camera.position.z : P.z, y = (free ? camera.position.y : P.y || 0) + (free ? 0 : 1.6), far = Math.hypot(x - at.x, z - at.z); if (!rt) rt = cube(S, true); const town = TOWN ? TOWN.id : ''; if (far > 25 || seen !== town) { have = 0; seen = town; } at.set(x, y, z); if (tick % 24 < 5 - lv) look(x, y, z); if (lv < 4 && !glass) { have = 0; k = Math.max(0, k - 0.06); return; }      // (somewhere else all of a sudden: begin anew)
    if (have < 6) { side(have++, x, y, z); k = 0; return; } k = Math.min(1, k + 0.06); K.set(0, 60, Math.log2(S / 256), 0); side(ORDER[n = (n + 1) % ORDER.length], x, y, z);
  }
  return { on, frame, but: (...L) => { for (const o of L) not.add(o); }, again: () => { have = 0; }, get rt() { return rt; }, LAY };
})();
