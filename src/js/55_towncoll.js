// ----------------------------------------------------------------------------- what the player's car can run into in this town
const OGRID = new Map(); for (const o of OBST) { const k = Math.floor(o.x / 6) + ',' + Math.floor(o.z / 6); (OGRID.get(k) || OGRID.set(k, []).get(k)).push(o); }
const ogKey = o => Math.floor(o.x / 6) + ',' + Math.floor(o.z / 6);
function ogDrop(o) { const l = OGRID.get(ogKey(o)); if (l) { const i = l.indexOf(o); if (i >= 0) l.splice(i, 1); } }   // an obstacle that is no longer there (a parked car that has been shoved out of its place)
function ogAdd(o) { const k = ogKey(o); (OGRID.get(k) || OGRID.set(k, []).get(k)).push(o); }                           // or is there again
const EDGE = [D.bbox[0] - 24, D.bbox[1] - 24, D.bbox[2] + 24, D.bbox[3] + 24];
LK = LINKS.of(TOWN_ID);      // and past the edge the ground goes on along the roads to the next towns (22_towncore.js)
