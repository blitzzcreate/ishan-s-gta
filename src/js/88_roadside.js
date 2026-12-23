// =====================================================================================
// What stands along the roads between the towns (15_links.js has the roads themselves, 88_roads.js what happens on them). Each road has a group of its
// own that belongs to neither town: it is drawn with whichever of its two towns is being played, moved to where that town has it, so that at the spot
// where the one town is changed for the other nothing on the road changes. The roads themselves are in 88_roadway.js; what is to be seen from them is
// in 88_side_hill.js and 88_side_sr520.js.
//   ROADSIDE.part(id, fn)    fn(k) builds something for a road, in the road's own meters (x and z from the point where it begins). k: { L: the road, G: its group,
//                            sq: its squares (for culling), fine: smaller ones for what grows (so that few trees are drawn in all their detail), of(town): a group that shows only while that town is being played, tick(f): f(dt, t) each frame it is on screen,
//                            view(f): f(camera) before each picture of it (for squares of one's own) }
//   ROADSIDE.build()         one more part is built (behind the loading screen: 90_main.js) -> whether there are more
//   ROADSIDE.show(town)      the roads that lead out of a town are put where it has them, and the others away
//   ROADSIDE.away()          all of it is out of sight until the next update() (during the race on the circuit)
// =====================================================================================
const ROADSIDE = (() => {
  const R = {}, parts = [], ALL = new THREE.Group(); let shown = null; scene.add(ALL);
  for (const L of LINKS.all) { const G = new THREE.Group(); G.scale.x = -1; G.visible = false; ALL.add(G); const k = R[L.id] = { L, G, sq: new Squares(60, G), fine: new Squares(20, G), ticks: [], views: [], only: {}, tick(f) { k.ticks.push(f); }, view(f) { k.views.push(f); }, of(town) { let g = k.only[town]; if (!g) { g = k.only[town] = new THREE.Group(); g.visible = false; G.add(g); } return g; } }; }
  function part(id, fn) { if (R[id]) parts.push([id, fn]); }
  const last = Object.keys(R);      // the roads that have yet to be closed: one at a time, when all their parts are built
  function build() { const p = parts.shift(); if (p) p[1](R[p[0]]); else if (last.length) ROADKIT.done(R[last.shift()]); return !(LINKS.built = !(parts.length + last.length)); }
  function show(town) { shown = town; const here = LINKS.of(town); for (const id in R) { const k = R[id], q = here.find(q => q.L.id === id); k.G.visible = !!q; if (!q) continue; k.G.position.set(-q.ox, 0, q.oz); for (const t in k.only) k.only[t].visible = t === town; } }
  TOWN_HOOKS.push(t => show(t.id));
  function cull(cam) { for (const id in R) if (R[id].G.visible) { R[id].sq.update(cam || camera); R[id].fine.update(cam || camera); for (const f of R[id].views) f(cam || camera); } }
  function update(dt, t) { ALL.visible = true; for (const id in R) if (R[id].G.visible) for (const f of R[id].ticks) f(dt, t); }
  // ---- (stand-ins, until the real ones are built)
  const box = (q, s, world, h, c) => { const L = q.L, p = L.at(s, 0), m = new THREE.Mesh(new THREE.BoxGeometry(L.el(s) + L.er(s) + 0.6, h, 0.6), new THREE.MeshStandardMaterial({ color: c })), g = new THREE.Group(); m.position.y = h / 2; g.add(m); g.position.set(p.x + q.ox, p.y, p.z + q.oz); g.rotation.y = p.h; world.add(g); return g; };
  const barrier = (q, s, world) => box(q, s, world, 1.1, 0xd9622b), truck = (q, s, world) => box(q, s, world, 2.6, 0xe0a100);
  return { part, build, show, cull, update, away() { ALL.visible = false; }, barrier, truck, at: id => R[id], get shown() { return shown; } };
})();
