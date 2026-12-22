// =====================================================================================
// The towns. Each one is built by makeTownInner() (the town files, wrapped by the build) into a group of its own, the first time
// it is wanted: the town the game starts in and the towns its gates lead to as the page loads, any other the first time the car
// goes through a gate to it (the screen is white just then, and says so: 88_warp.js). One is in play at a time; the others are
// kept out of sight with their traffic standing still. useTown() switches: it shows the town,
// hands its things (streets, traffic, maps and so on) to the rest of the game through TOWN_APPLY(), and tells the modules that
// keep something of their own for each town (the guidance, the full map).
// =====================================================================================
const TOWNS = {}, TOWN_HOOKS = [], TOWN_MADE = [];     // TOWN_HOOKS: called with (town, the one before) once the town in play has changed; TOWN_MADE: with a town built after the game began
function makeTown(id) {
  const w0 = world, d0 = D, w = new THREE.Group(); w.scale.x = -1; w.visible = false; scene.add(w);
  world = w; D = TOWN_DATA[id];                           // helpers that add to "the world" while a town is being built must mean this one
  const t0 = performance.now();
  try { const x = makeTownInner(D, id, w); (window.BUILT || (window.BUILT = {}))[id] = Math.round(performance.now() - t0); TOWNS[id] = { id, D, world: w, x }; } finally { world = w0; D = d0; }
  for (const f of TOWN_MADE) f(TOWNS[id]); return TOWNS[id];
}
function useTown(id) {
  const t = TOWNS[id] || makeTown(id), was = TOWN; if (was === t) return t;
  if (was) was.world.visible = false;
  TOWN = t; D = t.D; world = t.world; TOWN_APPLY(t.x); world.visible = MODE !== 'race';
  if (was && hero && hero.root.parent === was.world) world.add(hero.root);
  if (was) for (const f of TOWN_HOOKS) f(t, was);
  return t;
}
const townName = () => TOWN_NAME;      // 'Kirkland', 'Redmond'
{ const first = TEST.town && TOWN_DATA[TEST.town] ? TEST.town : 'kirkland'; makeTown(first); for (const g of TOWN_INFO[first].gates || []) if (TOWN_DATA[g.to] && !TOWNS[g.to]) makeTown(g.to); useTown(first); }      // (the towns its gates lead to show in those gates from the start)
resetPlayer(); setRide({});
