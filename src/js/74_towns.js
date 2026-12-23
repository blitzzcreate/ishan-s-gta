// =====================================================================================
// The towns. Each one is built by makeTownInner() (the town files, wrapped by the build) into a group of its own: the town the game
// starts in as the page loads, the others piece by piece behind the loading screen (90_main.js), so that the drive from one to the
// next never has to wait for anything. One is in play at a time; the others are
// kept out of sight with their traffic standing still. useTown() switches: it shows the town,
// hands its things (streets, traffic, maps and so on) to the rest of the game through TOWN_APPLY(), and tells the modules that
// keep something of their own for each town (the guidance, the full map).
// =====================================================================================
const TOWNS = {}, TOWN_HOOKS = [], TOWN_MADE = [];     // TOWN_HOOKS: called with (town, the one before, over) once the town in play has changed (over: the car is on the road between the two, see 88_roads.js; else it has been put down somewhere new); TOWN_MADE: with a town built after the game began
const WORK = {};                  // the towns that are half built: for each its group, and how far makeTownInner() has got with it
const LOST = {}, noTown = id => !TOWN_DATA[id] || !!LOST[id];      // the towns that could not be built, and what went wrong. The game goes on without them: the ways there stay closed (86_city.js: barred)
function buildTown(id) {          // one more piece of a town (22_towncore.js says what a piece is) -> whether there is nothing left to do
  let k = WORK[id]; if (!k && (TOWNS[id] || LOST[id])) return true;
  if (!k) { const w = new THREE.Group(); w.scale.x = -1; w.visible = false; scene.add(w); k = WORK[id] = { w, ms: 0, it: makeTownInner(TOWN_DATA[id], id, w), then: TOWN_MADE.slice() }; }
  const w0 = world, d0 = D, t0 = performance.now();
  try {
    if (k.it) { world = k.w; D = TOWN_DATA[id]; const r = k.it.next(); if (r.done) { k.it = null; TOWNS[id] = { id, D, world: k.w, x: r.value }; } }      // (helpers that add to "the world" while a town is being built must mean this one)
    else if (k.then.length) k.then.shift()(TOWNS[id]);
  } catch (e) { LOST[id] = e; delete WORK[id]; delete TOWNS[id]; scene.remove(k.w); k.w.traverse(o => { if (o.geometry) o.geometry.dispose(); }); console.error('The town ' + id + ' could not be built', e); return true; }
  finally { world = w0; D = d0; k.ms += performance.now() - t0; }
  if (k.it || k.then.length) return false; delete WORK[id]; (window.BUILT || (window.BUILT = {}))[id] = Math.round(k.ms); return true;
}
function makeTown(id) { while (!buildTown(id)); if (LOST[id]) throw LOST[id]; return TOWNS[id]; }
function useTown(id, over) {
  const t = TOWNS[id] || makeTown(id), was = TOWN; if (was === t) return t;
  if (was) was.world.visible = false;
  TOWN = t; D = t.D; world = t.world; TOWN_APPLY(t.x); LINKS.use(id); world.visible = MODE !== 'race';
  if (was && hero && hero.root.parent === was.world && !(AFOOT && FOOT.stays())) world.add(hero.root);      // (the car goes along, but for one that was left standing by somebody who goes on foot, or by train)
  if (was) for (const f of TOWN_HOOKS) f(t, was, over);
  return t;
}
const townName = () => TOWN_NAME;      // 'Kirkland', 'Redmond'
useTown(TEST.town && TOWN_DATA[TEST.town] ? TEST.town : 'kirkland');
resetPlayer(); setRide({});
