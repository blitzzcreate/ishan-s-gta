// =====================================================================================
// One town. This file and the ones after it, up to 73_gate.js, are run once for each town, inside makeTownInner(D, TOWN_ID, world):
// D is the town's map data, TOWN_ID its name ('kirkland', 'redmond') and world the group all of its scenery goes in.
// =====================================================================================
const INFO = TOWN_INFO[TOWN_ID], TOWN_NAME = INFO.name;
const START = Object.assign({}, INFO.start, (TOWN_ID === (TEST.town || 'kirkland') && TEST.start) || {});   // where the car is put down
// ----------------------------------------------------------------------------- drivable-surface mask (rasterised road polygons)
const MASK = (() => {
  const pad = 70, s = 4, x0 = D.bbox[0] - pad, z0 = D.bbox[1] - pad, w = Math.ceil((D.bbox[2] - D.bbox[0] + 2 * pad) * s), h = Math.ceil((D.bbox[3] - D.bbox[1] + 2 * pad) * s);
  const c = mkCanvas(w, h), g = c.getContext('2d'); g.fillStyle = '#fff';
  for (const k of ['asphalt', 'gutter', 'paver', 'lot']) for (const rings of D.road[k]) { g.beginPath(); for (const r of rings) { for (let i = 0; i < r.length; i += 2) { const X = (r[i] - x0) * s, Y = (r[i + 1] - z0) * s; i ? g.lineTo(X, Y) : g.moveTo(X, Y); } g.closePath(); } g.fill('evenodd'); }
  const img = g.getImageData(0, 0, w, h).data, m = new Uint8Array(w * h); for (let i = 0; i < w * h; i++) m[i] = img[i * 4 + 3] > 127 ? 1 : 0;
  return { x0, z0, s, w, h, m };
})();
function onRoad(x, z) { const i = Math.floor((x - MASK.x0) * MASK.s), k = Math.floor((z - MASK.z0) * MASK.s); return i >= 0 && k >= 0 && i < MASK.w && k < MASK.h && MASK.m[k * MASK.w + i] === 1; }
// GROUND: everywhere a car can physically be. The streets, and over the curb the sidewalks, plazas, lawns and parks; not inside a building and not in the water
const GROUND = (() => {
  const { x0, z0, s, w, h } = MASK, c = mkCanvas(w, h), g = c.getContext('2d'), ring = rings => { g.beginPath(); for (const r of rings) { for (let i = 0; i < r.length; i += 2) { const X = (r[i] - x0) * s, Y = (r[i + 1] - z0) * s; i ? g.lineTo(X, Y) : g.moveTo(X, Y); } g.closePath(); } };
  g.fillStyle = '#fff'; g.fillRect(0, 0, w, h); g.globalCompositeOperation = 'destination-out';
  for (const rings of (D.lake || [])) { ring(rings); g.fill('evenodd'); } for (const b of D.buildings) { ring([b.pts]); g.fill(); }
  for (const r of ((D.rail && D.rail.solid) || [])) { ring([r]); g.fill(); }      // (a railway too low to drive under)
  const img = g.getImageData(0, 0, w, h).data, m = new Uint8Array(w * h); for (let i = 0; i < w * h; i++) m[i] = MASK.m[i] ? 255 : img[i * 4 + 3];   // how much of each quarter-meter square is ground, 0 to 255 (a street always counts: a bridge is ground)
  return m;
})();
function onGround(x, z) { const i = Math.floor((x - MASK.x0) * MASK.s), k = Math.floor((z - MASK.z0) * MASK.s); return i >= 0 && k >= 0 && i < MASK.w && k < MASK.h && GROUND[k * MASK.w + i] > 127; }
// The same read between the squares. By whole squares the edge of a slanting wall is a row of quarter-meter steps, and a car sliding along it catches on every one;
// read this way a straight wall is straight (to a few centimeters), and the way the ground falls off across it tells which way the wall faces. For the player's car.
function groundS(x, z) {       // -> 0 (none of it ground) to 255
  const u = (x - MASK.x0) * MASK.s - 0.5, v = (z - MASK.z0) * MASK.s - 0.5, i = Math.floor(u), k = Math.floor(v), W = MASK.w; if (i < 0 || k < 0 || i >= W - 1 || k >= MASK.h - 1) return 0;
  const a = u - i, b = v - k, o = k * W + i; return (GROUND[o] * (1 - a) + GROUND[o + 1] * a) * (1 - b) + (GROUND[o + W] * (1 - a) + GROUND[o + W + 1] * a) * b;
}
const onGroundS = (x, z) => groundS(x, z) > 127.5;
const BLD = D.buildings.map(b => { const pts = pairs(b.pts); let x0 = 1e9, x1 = -1e9, z0 = 1e9, z1 = -1e9; for (const p of pts) { x0 = Math.min(x0, p[0]); x1 = Math.max(x1, p[0]); z0 = Math.min(z0, p[1]); z1 = Math.max(z1, p[1]); } return Object.assign({}, b, { P: pts, x0, x1, z0, z1 }); });
function buildingAt(x, z) { for (const b of BLD) if (x >= b.x0 && x <= b.x1 && z >= b.z0 && z <= b.z1 && inPoly(x, z, b.P)) return b; return null; }
if (D.lake && D.lake.length) addFlat(D.lake, WATER_Y, waterMat, 1 / 26);   // open water: a polygon mesh (no water under the land), with moving ripples and sky reflection
const SQ = new Squares(48);        // this town's trees and street furniture, in blocks by map square
const FLEET = new Fleet(world);    // and its cars, all but the player's (48_carfleet.js)
const CROWD = new Crowd(world);    // and its people (49_people.js)
function cullTown(cam) { SQ.update(cam || camera); FLEET.update(cam || camera); CROWD.update(cam || camera); MEADOW.update(cam || camera); OUTER.update(cam || camera); LMAP.use(); }   // before this town is drawn (from the game's camera, or from another)
const townStats = () => ({ inst: SQ.drawn + ' of ' + SQ.all, squares: [...SQ.sq.values()].filter(q => q.on).length + ' of ' + SQ.sq.size });
