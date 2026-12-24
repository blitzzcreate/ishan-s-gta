// =====================================================================================
// The outside of the true copies (37_twins.js). It is no part of the town's walls but comes in a small pack of its own (room_x_<place>_front.bin), and it stands as long as the player is in that town, to be seen from the other end of
// the street, by car as well. While the room itself is not there it is dark behind the glass, or a picture of the room hangs there (part 'back'). When somebody comes near, INSIDE puts the room behind this front, and the doors in it are the ones that open.
//   TWIN.there(o)        -> a promise of what stands there for one of PLACES' openings: { F: its parts (INTERIOR.build), Q: glass and doors (SHOPFRONT.build) }, or null
//   TWIN.room(o, yes)    the room behind it has come, or goes
//   TWIN.step()          each step of the street: one more is fetched; TWIN.frame() before each picture
// =====================================================================================
const TWIN = (() => {
  const host = new THREE.Group(), have = new Map(), SEE = 420; scene.add(host); let town = null, busy = false;      // SEE: from how far off (m)
  const rest = o => (o.room.front.stand && !CITY.wanted() ? -o.room.front.stand * D2R / 1.48 : 0);      // (doors that stand open all day)
  function put(p) {
    const q = { p, F: null, Q: null, pack: null, back: null, room: false, gone: false }, name = p.kind + '_front'; have.set(p.o, q); busy = true;
    q.ready = (async () => {
      await PACKS.there; if (q.gone || !PACKS.has('room_' + name)) return null; const pack = await INTERIOR.load(name); if (q.gone) { INTERIOR.drop(pack); return null; } q.pack = pack;
      const F = q.F = INTERIOR.build(pack, { look: 0, name: p.name, poi: p.poi, place: p }); F.G.position.set(-p.x0, p.up, p.z0); F.G.rotation.set(0, -p.h, 0); F.G.visible = false; host.add(F.G); F.G.updateMatrixWorld(true); if (F.ready) await F.ready; if (q.gone) return null;
      const R = p.o.room, Q = q.Q = SHOPFRONT.build(p.o, R.front, { G: F.G, w: R.w, d: R.d, h: R.h, outline: R.outline, look: F.look, part: n => F.part(n) }); Q.G.position.copy(F.G.position); Q.G.rotation.copy(F.G.rotation); Q.G.visible = false; host.add(Q.G); await Q.ready; if (q.gone) return null; Q.set(rest(p.o)); q.back = F.part('back'); if (q.back) q.back.visible = !q.room; q.on = true; return q;
    })().catch(e => { console.error('The front of ' + p.name + ' could not be made', e); return null; }).finally(() => { busy = false; });
    return q;
  }
  function clear() { for (const q of have.values()) { q.gone = true; if (q.Q) q.Q.free(); if (q.F) { host.remove(q.F.G); q.F.free(); } if (q.pack) INTERIOR.drop(q.pack); } have.clear(); }
  function step() { if (town !== TOWN.id) { clear(); town = TOWN.id; } if (busy || !INSIDE.can) return; const p = INSIDE.of(town).find(p => p.o.twin && !have.has(p.o)); if (p) put(p); }
  function frame() { host.visible = world.visible && (MODE === 'drive' || MODE === 'home'); for (const q of have.values()) if (q.on) { const s = Math.hypot(q.p.x0 + camera.position.x, q.p.z0 - camera.position.z) < SEE; q.F.G.visible = s; q.Q.G.visible = s; } }
  function there(o) { if (town !== TOWN.id) { clear(); town = TOWN.id; } let q = have.get(o); if (!q) { const p = INSIDE.can && INSIDE.of(town).find(p => p.o === o); if (p) q = put(p); } return q ? q.ready : Promise.resolve(null); }      // (somebody may stand at the door before its turn has come: then it is fetched at once)
  return { step, frame, there, front: o => { const q = have.get(o); return q && q.on ? q.F : null; }, room(o, yes) { const q = have.get(o); if (!q) return; q.room = yes; if (q.back) q.back.visible = !yes; if (!yes && q.Q) q.Q.set(rest(o)); } };
})();
