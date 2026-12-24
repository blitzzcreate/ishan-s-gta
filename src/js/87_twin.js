// =====================================================================================
// The outside of the true copies (37_twins.js). It is no part of the town's walls but comes in a small pack of its own (room_x_<place>_front.bin), and it stands as long as the player is in that town, to be seen from the other end of
// the street, by car as well. While the room itself is not there a photograph of it hangs behind the glass, as behind that of every other place; where
// none has been taken, what its pack has for that (part 'back': its walls, floor and lamps, plain and shining), and where there is none either, the photograph of a room like it. When somebody comes near, INSIDE puts the room behind this front, and the doors in it are the ones that open.
//   TWIN.there(o)        -> a promise of what stands there for one of PLACES' openings: { F: its parts (INTERIOR.build), Q: glass and doors (SHOPFRONT.build) }, or null
//   TWIN.room(o, yes)    the room behind it has come, or goes
//   TWIN.step()          each step of the street: one more is fetched; TWIN.frame() before each picture
// =====================================================================================
const TWIN = (() => {
  const host = new THREE.Group(), have = new Map(), SEE = 420; scene.add(host); let town = null, busy = false;      // SEE: from how far off (m)
  const rest = o => (o.room.front.stand && !CITY.wanted() ? -o.room.front.stand * D2R / 1.48 : 0);      // (doors that stand open all day)
  // ---- The photograph (BEHIND, 42_facade.js: the same as on the flat panes of the other places): one sheet for each side that has glass, a hand behind its panes. aB: where the middle of that side is, which picture, and where the middle of the picture is (that of the room, when it was taken in this very one)
  const HAND = 0.16; let paper = null; const sheetMat = () => { if (paper) return paper; const m = paper = std({ color: 0x000000, roughness: 1 }); m.envMapIntensity = 0; m.onBeforeCompile = sh => {
    withGU(sh); const { tWin, tWinR, uWin } = FACADE.U; Object.assign(sh.uniforms, { tWin, tWinR, uWin }); sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nattribute vec3 aB; varying vec3 vB, vBp, vBe;').replace('#include <begin_vertex>', '#include <begin_vertex>\n vB = aB; vBp = position; vBe = ( cameraPosition - modelMatrix[ 3 ].xyz ) * mat3( modelMatrix );');
    sh.fragmentShader = sh.fragmentShader.replace('#include <common>', '#include <common>\nuniform sampler2D tWin, tWinR; uniform vec4 uWin; varying vec3 vB, vBp, vBe;\n' + FACADE.BEHIND).replace('#include <emissivemap_fragment>', `
 if ( uWin.x > 0.5 ) { vec3 d = vBp - vBe; vec2 par = d.xy / max( - d.z, 0.02 ), q = vBp.xy - par * ${HAND}; totalEmissiveRadiance += behind( vec2( q.x - vB.z, q.y - 0.02 ), par, ( vB.x - vBe.x ) / max( vBe.z, 0.1 ), vB.y, length( fwidth( vBp.xy ) ) * 0.5 ) * 0.86; }`);
  }; m.customProgramCacheKey = () => 'behind a copy'; return m; };
  function sheets(p, Q, R) {
    const w = PLACES.shot(p.o), own = !!(WINDOWS.rooms || {})[p.kind]; if (!w) return []; return (Q.sides || []).filter(S => S.span[1] > S.span[0]).map(S => { const x0 = S.span[0] - 0.3, x1 = S.span[1] + 0.3, y1 = Math.min(S.top + 0.15, R.h), g = new THREE.BufferGeometry(), a = (n, v, k) => g.setAttribute(n, new THREE.Float32BufferAttribute(v, k)); a('position', [x0, 0, -HAND, x1, 0, -HAND, x1, y1, -HAND, x0, y1, -HAND], 3); a('normal', [0, 0, 1, 0, 0, 1, 0, 0, 1, 0, 0, 1], 3); const m0 = (x0 + x1) / 2, b = [m0, w.row, own && S.n.z > 0.99 ? 0 : m0]; a('aB', [...b, ...b, ...b, ...b], 3); g.setIndex([0, 1, 2, 0, 2, 3]); const m = new THREE.Mesh(g, sheetMat()); S.G.add(m); return m; });      // (Q frees it with the rest: 87_inside_front.js)
  }
  if (POST.on && !TEST.nogate && WINDOWS.rooms) { const m = new THREE.Mesh(new THREE.PlaneGeometry(0.1, 0.1), sheetMat()); m.visible = false; scene.add(m); }      // (its shader is asked for with those of the streets, behind the loading screen)
  function put(p) {
    const q = { p, F: null, Q: null, pack: null, back: [], room: false, gone: false }, name = p.kind + '_front'; have.set(p.o, q); busy = true;
    q.ready = (async () => {
      await PACKS.come('room_' + name); if (q.gone || !PACKS.has('room_' + name)) return null; const pack = await INTERIOR.load(name); if (q.gone) { INTERIOR.drop(pack); return null; } q.pack = pack;
      const F = q.F = INTERIOR.build(pack, { look: 0, name: p.name, poi: p.poi, place: p }); F.G.position.set(-p.x0, p.up, p.z0); F.G.rotation.set(0, -p.h, 0); F.G.visible = false; host.add(F.G); F.G.updateMatrixWorld(true); if (F.ready) await F.ready; if (q.gone) return null;
      const R = p.o.room, Q = q.Q = SHOPFRONT.build(p.o, R.front, { G: F.G, w: R.w, d: R.d, h: R.h, outline: R.outline, look: F.look, part: n => F.part(n) }); Q.G.position.copy(F.G.position); Q.G.rotation.copy(F.G.rotation); Q.G.visible = false; host.add(Q.G); await Q.ready; if (q.gone) return null; Q.set(rest(p.o)); const own = F.part('back'), taken = (WINDOWS.rooms || {})[p.kind]; q.back = own && !taken ? [own] : sheets(p, Q, R); if (own && taken) own.visible = false; for (const m of q.back) m.visible = !q.room; q.on = true; return q;
    })().catch(e => { console.error('The front of ' + p.name + ' could not be made', e); return null; }).finally(() => { busy = false; });
    return q;
  }
  function clear() { for (const q of have.values()) { q.gone = true; if (q.Q) q.Q.free(); if (q.F) { host.remove(q.F.G); q.F.free(); } if (q.pack) INTERIOR.drop(q.pack); } have.clear(); }
  function step() { if (town !== TOWN.id) { clear(); town = TOWN.id; } if (busy || !INSIDE.can) return; const p = INSIDE.of(town).find(p => p.o.twin && !have.has(p.o)); if (p) put(p); }
  function frame() { host.visible = world.visible && (MODE === 'drive' || MODE === 'home'); for (const q of have.values()) if (q.on) { const s = Math.hypot(q.p.x0 + camera.position.x, q.p.z0 - camera.position.z) < SEE; q.F.G.visible = s; q.Q.G.visible = s; } }
  function there(o) { if (town !== TOWN.id) { clear(); town = TOWN.id; } let q = have.get(o); if (!q) { const p = INSIDE.can && INSIDE.of(town).find(p => p.o === o); if (p) q = put(p); } return q ? q.ready : Promise.resolve(null); }      // (somebody may stand at the door before its turn has come: then it is fetched at once)
  return { step, frame, there, front: o => { const q = have.get(o); return q && q.on ? q.F : null; }, room(o, yes) { const q = have.get(o); if (!q) return; q.room = yes; for (const m of q.back) m.visible = !yes; if (!yes && q.Q) q.Q.set(rest(o)); } };
})();
