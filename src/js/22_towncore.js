// =====================================================================================
// One town. This file and the ones after it, up to 72_townmap.js, are run once for each town, inside makeTownInner(D, TOWN_ID, world):
// D is the town's map data, TOWN_ID its name ('kirkland', 'redmond') and world the group all of its scenery goes in.
// A town is built in pieces, so that the loading screen stays alive meanwhile (89_ready.js). A `yield` ends a piece: there is one after each of these
// files (tools/build.py puts it there), and more inside the files that take long. In a long loop: if (long()) yield;
// =====================================================================================
const INFO = TOWN_INFO[TOWN_ID], TOWN_NAME = INFO.name;
let pieceT = 0; const long = () => { const t = performance.now(); if (t - pieceT < 60) return false; pieceT = t; return true; };      // whether it is time to end a piece
const READ = { willReadFrequently: true }; function* readBack(c, f) {      // the dots of a big canvas, a strip at a time, and then it is let go of. f: gets the bytes of a strip, the number of its first dot, and the dots as whole numbers (the topmost eight bits: how solid)
  const g = c.getContext('2d'), w = c.width, h = c.height, n = Math.ceil(3e6 / w); for (let y = 0; y < h; y += n) { yield; const a = g.getImageData(0, y, w, Math.min(n, h - y)).data; f(a, y * w, new Uint32Array(a.buffer, a.byteOffset, a.length >> 2)); } c.width = c.height = 0; yield;
}
const START = Object.assign({}, INFO.start, (TOWN_ID === (TEST.town || 'kirkland') && TEST.start) || {});   // where the car is put down
// ----------------------------------------------------------------------------- drivable-surface mask (rasterised road polygons)
const MASK = yield* (function* () {
  const pad = 70, s = 4, x0 = D.bbox[0] - pad, z0 = D.bbox[1] - pad, w = Math.ceil((D.bbox[2] - D.bbox[0] + 2 * pad) * s), h = Math.ceil((D.bbox[3] - D.bbox[1] + 2 * pad) * s);
  const c = mkCanvas(w, h), g = c.getContext('2d', READ); g.fillStyle = '#fff';
  for (const k of ['asphalt', 'gutter', 'paver', 'lot']) for (const rings of D.road[k]) { g.beginPath(); for (const r of rings) { for (let i = 0; i < r.length; i += 2) { const X = (r[i] - x0) * s, Y = (r[i + 1] - z0) * s; i ? g.lineTo(X, Y) : g.moveTo(X, Y); } g.closePath(); } g.fill('evenodd'); }
  const m = new Uint8Array(w * h); yield* readBack(c, (a, o, u) => { for (let i = 0; i < u.length; i++) m[o++] = u[i] >>> 31; });      // (more solid than not)
  return { x0, z0, s, w, h, m };
})();
// The roads out of town (15_links.js) are part of its ground, from rail to rail: along them the road itself says what is street and what a car can stand on.
// LK: those roads, from 55_towncoll.js on (what is drawn and set out before that goes by the map alone). Inside the edge of the map there is no wall beside them, only the town
let LK = []; const linkHit = (x, z) => { if (!LK.length) return null; const l = LINKS.on(LK, x, z); if (!l) return null; l.in = x > EDGE[0] && x < EDGE[2] && z > EDGE[1] && z < EDGE[3]; return l.in && l.q.L.room(l.s, l.d) <= 0 ? null : l; };
function onRoad(x, z) { const l = linkHit(x, z); if (l) return l.q.L.paved(l.s, l.d); const i = Math.floor((x - MASK.x0) * MASK.s), k = Math.floor((z - MASK.z0) * MASK.s); return i >= 0 && k >= 0 && i < MASK.w && k < MASK.h && MASK.m[k * MASK.w + i] === 1; }
// GROUND: everywhere a car can physically be. The streets, and over the curb the sidewalks, plazas, lawns and parks; not inside a building and not in the water
const GROUND = yield* (function* () {
  const { x0, z0, s, w, h } = MASK, c = mkCanvas(w, h), g = c.getContext('2d', READ), ring = rings => { g.beginPath(); for (const r of rings) { for (let i = 0; i < r.length; i += 2) { const X = (r[i] - x0) * s, Y = (r[i + 1] - z0) * s; i ? g.lineTo(X, Y) : g.moveTo(X, Y); } g.closePath(); } };
  g.fillStyle = '#fff'; g.fillRect(0, 0, w, h); g.globalCompositeOperation = 'destination-out';
  for (const rings of (D.lake || [])) { ring(rings); g.fill('evenodd'); } for (const b of D.buildings) { ring([b.pts]); g.fill(); }
  for (const r of ((D.rail && D.rail.solid) || [])) { ring([r]); g.fill(); }      // (a railway too low to drive under)
  const m = new Uint8Array(w * h); yield* readBack(c, (a, o, u) => { const M = MASK.m; for (let i = 0; i < u.length; i++, o++) m[o] = M[o] ? 255 : u[i] >>> 24; });   // how much of each quarter-meter square is ground, 0 to 255 (a street always counts: a bridge is ground)
  return m;
})();
function onGround(x, z) { const l = linkHit(x, z); if (l) return l.q.L.room(l.s, l.d) > 0; const i = Math.floor((x - MASK.x0) * MASK.s), k = Math.floor((z - MASK.z0) * MASK.s); return i >= 0 && k >= 0 && i < MASK.w && k < MASK.h && GROUND[k * MASK.w + i] > 127; }
// The same read between the squares. By whole squares the edge of a slanting wall is a row of quarter-meter steps, and a car sliding along it catches on every one;
// read this way a straight wall is straight (to a few centimeters), and the way the ground falls off across it tells which way the wall faces. For the player's car.
function groundS(x, z) {       // -> 0 (none of it ground) to 255
  const l = linkHit(x, z); if (l) return l.in ? 255 : 255 * clamp(0.5 + l.q.L.room(l.s, l.d) * 2.8, 0, 1);
  const u = (x - MASK.x0) * MASK.s - 0.5, v = (z - MASK.z0) * MASK.s - 0.5, i = Math.floor(u), k = Math.floor(v), W = MASK.w; if (i < 0 || k < 0 || i >= W - 1 || k >= MASK.h - 1) return 0;
  const a = u - i, b = v - k, o = k * W + i; return (GROUND[o] * (1 - a) + GROUND[o + 1] * a) * (1 - b) + (GROUND[o + W] * (1 - a) + GROUND[o + W + 1] * a) * b;
}
const onGroundS = (x, z) => groundS(x, z) > 127.5;
const BLD = D.buildings.map(b => { const pts = pairs(b.pts); let x0 = 1e9, x1 = -1e9, z0 = 1e9, z1 = -1e9; for (const p of pts) { x0 = Math.min(x0, p[0]); x1 = Math.max(x1, p[0]); z0 = Math.min(z0, p[1]); z1 = Math.max(z1, p[1]); } return Object.assign({}, b, { P: pts, x0, x1, z0, z1 }); });
function buildingAt(x, z) { for (const b of BLD) if (x >= b.x0 && x <= b.x1 && z >= b.z0 && z <= b.z1 && inPoly(x, z, b.P)) return b; return null; }
// Meydenbauer Bay and the big lake behind it begin past the southwest corner of Bellevue's map. Nobody gets there, but whoever looks out of a tower sees them (87_dwell.js): a hole in the plain out there (30_ground.js), with water in it;
// hills, woods and houses keep off it (34_outskirts.js)
const FAR_LAKE = TOWN_ID === 'bellevue' ? [[[-2598, 2560, -1880, 2560, -1790, 2140, -1620, 1760, -1505, 1430, -1555, 1120, -1420, 860, -1330, 560, -1385, 290, -1300, 40, -1345, -190, -1420, -345, -1385, -470, -1240, -530, -1120, -486, -1010, -462, -930, -470, -884, -520, -905, -590, -966, -668, -1050, -760, -1165, -905, -1240, -1060, -1330, -1210, -1405, -1430, -1378, -1690, -1452, -2110, -1408, -2560, -2598, -2560]]] : [];
if (FAR_LAKE.length) addFlat(FAR_LAKE, WATER_Y, waterMat, 1 / 26);
if (D.lake && D.lake.length) addFlat(D.lake, WATER_Y, waterMat, 1 / 26);   // open water: a polygon mesh (no water under the land), with moving ripples and sky reflection
// Where the town puts nothing of its own: on the land of the roads that lead out of it, or of the freeway (15_links.js: kept), and, given t, beside its railway, whose trains run on past the
// map. r: nor within r meters of such land; t: nor within t meters (24 at most) of the middle of a track
const TAKEN = (() => {
  if (!LINKS.all.length) return () => false; const by = new Map(), W = 24, key = (a, b) => a + ',' + b;
  for (const f of (D.rail && D.rail.tracks) || []) { const P = pairs(f), cum = cumLen(P); for (let s = 0; s <= cum[cum.length - 1]; s += 2) { const p = pointAt(P, cum, s), k = key(Math.floor(p[0] / W), Math.floor(p[1] / W)); (by.get(k) || by.set(k, []).get(k)).push(p); } }
  const track = (x, z, t) => { const a = Math.floor(x / W), b = Math.floor(z / W); for (let i = -1; i < 2; i++) for (let k = -1; k < 2; k++) for (const p of by.get(key(a + i, b + k)) || []) if (Math.hypot(p[0] - x, p[1] - z) < t) return true; return false; };
  return (x, z, r = 0, t = 0) => (t > 0 && track(x, z, t)) || LINKS.kept(TOWN_ID, x, z, r);
})();
const SQ = Object.assign(new Squares(48, world), { town: true });        // this town's trees and street furniture, in blocks by map square
const FLEET = new Fleet(world);    // and its cars, all but the player's (48_carfleet.js)
const CROWD = new Crowd(world);    // and its people (49_people.js)
FLEET.crowd = CROWD;               // (some of them sit in the cars)
function cullTown(cam) { SQ.hide = null; SQ.update(cam || camera); FLEET.update(cam || camera); CROWD.update(cam || camera); MEADOW.update(cam || camera); OUTER.update(cam || camera); LMAP.use(); }   // before this town is drawn (from the game's camera, or from another)
function cullFar(cam, hide = null) { SQ.hide = hide; SQ.update(cam); OUTER.update(cam); for (const q of [...FLEET.sets.values(), ...Object.values(CROWD.sets)]) q.mesh.visible = false; }      // the same for a town that is only looked at from the road that leads to it (88_skyline.js): without its people and cars, and without what hide names (10_core.js: Squares)
const townStats = () => ({ inst: SQ.drawn + ' of ' + SQ.all, squares: [...SQ.sq.values()].filter(q => q.on).length + ' of ' + SQ.sq.size });
