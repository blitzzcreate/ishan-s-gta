// =====================================================================================
// Street furniture and scenery: where the trees, lamps, traffic signs, signals, benches, bins, bike racks, fountains, pavilion, piers, boats, fences
// and parked cars stand, and what of it a car runs into or knocks down (what each looks like: 49_furniture.js, 43_flora.js)
// =====================================================================================
const OBST = [];                               // static obstacles for the player's car: {x,z,r}
const BRK = [];                                // those of them that a car can knock down (56_wreck.js): each is noted on its obstacle as .brk, with what kind of thing it is and where its parts are kept
const HALOS = [], POOLS = { halo: null };     // the glow round each street lamp (the light it throws on the ground: LMAP, 24_light.js)
PAINT.as('paint'); METAL.as('steel');         // (what the buildings left them set to)
function nearestRoadDir(x, z, maxd = 40) { for (let d = 1.5; d <= maxd; d += 1.5) for (let a = 0; a < 360; a += 22.5) { const f = fwd(a); if (onRoad(x + f[0] * d, z + f[1] * d)) return a; } return 180; }

// ----------------------------------------------------------------------------- trees
// (what they look like: 43_flora.js)
{
  const r = mulberry(606), near = (x, z) => x > D.bbox[0] - 22 && x < D.bbox[2] + 22 && z > D.bbox[1] - 22 && z < D.bbox[3] + 22;   // (near: where a car can get to)
  const inRoad = (x, z) => { if (!onRoad(x, z)) return false; for (let a = 0; a < 8; a++) if (!onRoad(x + Math.sin(a * 0.7854) * 0.7, z + Math.cos(a * 0.7854) * 0.7)) return false; return true; };   // out in the roadway (the map has a tree or two there, which nothing can be asked to run into): not one that stands at the very edge of it
  // Street furniture that the map has out in a roadway (where a road is drawn a little wider than it is, it swallows what stands at its curb): onto the sidewalk
  // beside it, the nearest place that is not road and not inside a building. Only where the town asks for it (15_towninfo.js: curbside), so that the towns
  // whose streets were gone over by hand stay exactly as they are. (A lamp in the middle of a parking lot has nowhere near to go, and stays.)
  if (INFO.curbside) {
    const flat = D.buildings.map(b => { const p = b.pts, q = []; let x0 = 1e9, x1 = -1e9, z0 = 1e9, z1 = -1e9; for (let i = 0; i + 1 < p.length; i += 2) { q.push([p[i], p[i + 1]]); x0 = Math.min(x0, p[i]); x1 = Math.max(x1, p[i]); z0 = Math.min(z0, p[i + 1]); z1 = Math.max(z1, p[i + 1]); } return { q, x0, x1, z0, z1 }; });
    const inside = (x, z) => flat.some(b => x > b.x0 && x < b.x1 && z > b.z0 && z < b.z1 && inPoly(x, z, b.q));
    const out = (x, z) => {
      if (!inRoad(x, z)) return null;
      for (let d = 0.5; d <= 6; d += 0.5) for (let a = 0; a < 16; a++) { const ux = Math.sin(a * 0.3927), uz = Math.cos(a * 0.3927), cx = x + ux * (d + 0.55), cz = z + uz * (d + 0.55); if (!onRoad(x + ux * d, z + uz * d) && !onRoad(cx, cz) && !onRoad(cx + ux * 0.5, cz + uz * 0.5) && !inside(cx, cz)) return [cx, cz]; }
      return null;
    };
    const move = (o, i, k) => { const q = out(o[i], o[k]); if (q) { o[i] = +q[0].toFixed(2); o[k] = +q[1].toFixed(2); } };
    for (const o of D.lamps) move(o, 0, 1); for (const o of D.benches) move(o, 0, 1); for (const o of D.bins) move(o, 0, 1); for (const o of D.racks) move(o, 0, 1);
    for (const o of D.misc) if (o[0] !== 'hump') move(o, 1, 2); for (const o of D.art) move(o, 'x', 'z'); for (const o of D.busstops) move(o, 'x', 'z');
  }
  const all = [];
  for (const [i, t] of D.trees.entries()) {
    if (long()) yield;
    const [x, z, kind, sc] = t, rot = r() * 6.283, gc = col(FLORA.GREEN[kind][Math.floor(r() * FLORA.GREEN[kind].length)]), k = SQUARE && kind === 2 && SQUARE.strings(x, z) ? FLORA.by[hashStr(x + 'w' + z) < 0.5 ? 'bare' : 'bare2'] : FLORA.pick(kind, x, z), gone = TAKEN(x, z) || kind === 3 && ART.on(TOWN_ID, x, z, 0.8, 3) || ART.gone(TOWN_ID, 'tree ' + i), stand = (w, H) => { if (kind === 1) w = Math.min(w, Math.max(w * 0.45, (ART.room(TOWN_ID, x, z) - 1.4) / 0.225)); const it = { x, z, k, c: FLORA.tintOf(k, gc), m: mtx(x, CURB, z, rot, w, H, w) }; if (!gone) all.push(it); return it; }, shade = (r1, k1) => { if (!gone) LMAP.tree(x, z, r1, k1); };      // (gone: it would stand on a road out of town, or on its land, or be a bush in a work of art, or that work takes its place. Its random numbers are drawn all the same, so that every other tree stays as it is. A fir close to a work grows slimmer: its boughs, a good fifth of its width to each side, end before it)
    // every tree with a trunk is something to run into (a round obstacle where the trunk is), and something that a car going fast enough breaks off and brings down.
    // (soft: these trees were never something the cars of the traffic steered round, and they still are not, so that the police drive as they always have:
    // one off the lanes goes through a small street tree and brings it down, 70_traffic.js; a big fir it still passes through as it did)
    const solid = (H, rr) => { const it = stand(H, H), at = markAt(), lit = SQUARE && !gone && kind === 2 && SQUARE.lights(x, z, it); if (gone || (kind !== 0 && (!near(x, z) || inRoad(x, z)))) return; const ob = { x, z, r: rr, soft: kind !== 0 }; OBST.push(ob); BRK.push(ob.brk = { ob, kind: 'tree' + kind, x, z, y: CURB, H, out: null, tree: it }); if (lit) { ob.brk.parts = markOf(at); ob.brk.faces = []; } };
    if (kind === 0) { const H = (9 + r() * 4) * sc; solid(H, 0.4); shade(H * 0.65, 0.5); }
    else if (kind === 1) { const H = (19 + r() * 7) * sc; solid(H, 0.45); shade(H * 0.24, 0.55); }
    else if (kind === 2) { const H = (6.2 + r() * 2.2) * sc; solid(H, 0.22); shade(H * 0.54, 0.4); }
    else { const s = (0.9 + r() * 0.8) * sc; stand(s * 1.2, s); }
  }
  all.push(...SIDEWALK.green, ...FRONTS.green, ...(SQUARE ? SQUARE.green : []), ...(HALLS ? HALLS.green : [])); FLORA.plant(all, SQ, world);      // (and what grows in the pots and hedges before the shops: 49_sidewalk.js; and on their walls: 41_fronts.js)
}

yield;
// ----------------------------------------------------------------------------- street lamps
const steel = col(0x8c9196), black = col(0x1b1c1e), footing = col(0xa9a69d);
const foot = (x, z, r) => { if (onRoad(x, z) || onRoad(x + r, z) || onRoad(x - r, z) || onRoad(x, z + r) || onRoad(x, z - r)) PAINT.as('conc').turn(x, 0, z, [[r + 0.012, 0], [r, CURB - 0.022], [r - 0.018, CURB - 0.004], [0, CURB - 0.004]], footing, 14); };      // what stands out on the asphalt, past the edge of the sidewalk, stands on a block of concrete as high as the curb
const HUNG = [];      // (flower baskets on lamps)
for (const l of D.lamps) {      // (l: x, z, heading, 0 a tall one or 1 a lantern, 1, and for some [color, how much taller]: a lamp as it stands there in life, with no banner and no flowers)
  foot(l[0], l[1], 0.30);
  const [x, z, h, type] = l, f = fwd(h), ry = h * D2R, at = markAt(), cloth = CLOTH.qb.p.length, h0 = HALOS.length, hs = hashStr('lp' + x.toFixed(0) + z.toFixed(0)); let lm = 0, hang = null;   // (at, cloth, h0: where its parts begin in what they are drawn with)
  if (type === 0) {
    FUR.tall(x, z, h); if (SQUARE) SQUARE.flake(x, z, h); HALOS.push(x + f[0] * 2.6, 8.9, z + f[1] * 2.6); lm = LMAP.lamp(x + f[0] * 2.6, z + f[1] * 2.6, h, 0);
    if (hs < 0.4 && !l[5] && BLD.some(b => x > b.x0 - 16 && x < b.x1 + 16 && z > b.z0 - 16 && z < b.z1 + 16)) FUR.banner(x, z, h + 180, CURB + 3.3, 0.09);
  } else { FUR.short(x, z, l[5]); HALOS.push(x, CURB + 3.8 * (l[5] ? l[5][1] : 1), z); lm = LMAP.lamp(x, z, h, 1); if (l[5]) ; else if (hs < 0.5) FUR.banner(x, z, nearestRoadDir(x, z, 12) + 180, CURB + 1.95, 0.06); else hang = FUR.baskets(x, z, nearestRoadDir(x, z, 12)); }
  const ob = { x, z, r: 0.25 }; OBST.push(ob);
  BRK.push(ob.brk = { ob, kind: type === 0 ? 'lampT' : 'lampS', x, z, y: CURB, H: type === 0 ? 9 : 4.2, out: null, arm: type === 0 ? ry : null, parts: markOf(at), faces: [[CLOTH.qb, cloth, CLOTH.qb.p.length]], halo: [h0, HALOS.length], lm, hang }); if (hang) HUNG.push(...hang);
}
FLORA.plant(HUNG, SQ, world);

yield;
// ----------------------------------------------------------------------------- traffic sign faces
const TS = (() => {
  const cell = i => [(i % 4) * 256, Math.floor(i / 4) * 256], [tex, backTex] = once('traffic signs', () => {      // (their faces are the same in every town)
  const c = mkCanvas(2048, 2048), g = c.getContext('2d'); g.scale(2, 2);
  const T = (i, fn) => { const [ox, oy] = cell(i); g.save(); g.translate(ox, oy); fn(); g.restore(); };
  const rrect = (x, y, w, h, r) => { g.beginPath(); g.moveTo(x + r, y); g.arcTo(x + w, y, x + w, y + h, r); g.arcTo(x + w, y + h, x, y + h, r); g.arcTo(x, y + h, x, y, r); g.arcTo(x, y, x + w, y, r); g.closePath(); };
  const txt = (s, x, y, px, colr = '#111', w) => { g.fillStyle = colr; g.font = `bold ${px}px system-ui,-apple-system,Segoe UI,sans-serif`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(s, x, y, w); };
  T(0, () => { const oct = rad => { g.beginPath(); for (let k = 0; k < 8; k++) { const a = Math.PI / 8 + k * Math.PI / 4; g.lineTo(128 + rad * Math.cos(a), 128 + rad * Math.sin(a)); } g.closePath(); }; g.fillStyle = '#f5f5f0'; oct(126); g.fill(); g.fillStyle = '#b5121b'; oct(116); g.fill(); txt('STOP', 128, 132, 84, '#fff', 190); });
  const speed = (i, v) => T(i, () => { g.fillStyle = '#f7f7f2'; rrect(28, 4, 200, 248, 12); g.fill(); g.strokeStyle = '#111'; g.lineWidth = 6; rrect(36, 12, 184, 232, 8); g.stroke(); txt('SPEED', 128, 50, 44); txt('LIMIT', 128, 96, 44); txt(String(v), 128, 180, 122); });
  speed(1, 20); speed(2, 25); speed(3, 30); speed(4, 35); speed(12, 15);
  T(5, () => { g.fillStyle = '#f7f7f2'; rrect(28, 4, 200, 248, 12); g.fill(); g.strokeStyle = '#111'; g.lineWidth = 6; rrect(36, 12, 184, 232, 8); g.stroke(); g.save(); g.translate(128, 100); g.scale(1.25, 1.25); g.strokeStyle = '#111'; g.lineWidth = 6; g.lineCap = 'round'; g.lineJoin = 'round'; g.beginPath(); g.arc(-30, 0, 22, 0, 6.283); g.stroke(); g.beginPath(); g.arc(32, 0, 22, 0, 6.283); g.stroke(); g.beginPath(); g.moveTo(-30, 0); g.lineTo(-4, 0); g.lineTo(-14, -36); g.lineTo(20, -36); g.lineTo(-4, 0); g.moveTo(-30, 0); g.lineTo(-14, -36); g.moveTo(20, -36); g.lineTo(32, 0); g.moveTo(20, -36); g.lineTo(16, -48); g.lineTo(28, -50); g.moveTo(-22, -40); g.lineTo(-6, -40); g.stroke(); g.restore(); txt('BIKE', 128, 172, 46); txt('LANE', 128, 218, 46); });
  T(6, () => { g.save(); g.translate(128, 128); g.rotate(Math.PI / 4); g.fillStyle = '#d7e21f'; rrect(-88, -88, 176, 176, 10); g.fill(); g.strokeStyle = '#111'; g.lineWidth = 5; rrect(-80, -80, 160, 160, 7); g.stroke(); g.restore();
    g.fillStyle = '#111'; g.beginPath(); g.arc(134, 74, 13, 0, 6.283); g.fill(); g.strokeStyle = '#111'; g.lineWidth = 13; g.lineCap = 'round'; g.lineJoin = 'round'; g.beginPath(); g.moveTo(130, 96); g.lineTo(124, 142); g.lineTo(100, 186); g.moveTo(124, 142); g.lineTo(150, 164); g.lineTo(156, 190); g.stroke(); g.lineWidth = 10; g.beginPath(); g.moveTo(128, 104); g.lineTo(100, 126); g.moveTo(130, 104); g.lineTo(158, 124); g.stroke(); });
  T(7, () => { g.fillStyle = '#d7e21f'; rrect(28, 68, 200, 120, 10); g.fill(); g.strokeStyle = '#111'; g.lineWidth = 5; rrect(35, 75, 186, 106, 7); g.stroke(); g.lineWidth = 20; g.lineCap = 'butt'; g.beginPath(); g.moveTo(178, 96); g.lineTo(104, 148); g.stroke(); g.fillStyle = '#111'; g.beginPath(); g.moveTo(74, 168); g.lineTo(96, 118); g.lineTo(128, 164); g.closePath(); g.fill(); });
  T(8, () => { g.fillStyle = '#f7f7f2'; rrect(6, 6, 244, 244, 14); g.fill(); g.fillStyle = '#b5121b'; g.beginPath(); g.arc(128, 128, 104, 0, 6.283); g.fill(); g.fillStyle = '#fff'; g.fillRect(48, 110, 160, 36); txt('DO NOT', 128, 74, 34, '#fff'); txt('ENTER', 128, 184, 34, '#fff'); });
  T(9, () => { g.fillStyle = '#111'; rrect(4, 84, 248, 88, 8); g.fill(); g.fillStyle = '#f7f7f2'; g.beginPath(); g.moveTo(16, 112); g.lineTo(190, 112); g.lineTo(190, 96); g.lineTo(242, 128); g.lineTo(190, 160); g.lineTo(190, 144); g.lineTo(16, 144); g.closePath(); g.fill(); txt('ONE WAY', 104, 129, 30, '#111'); });
  T(10, () => { g.fillStyle = '#f7f7f2'; rrect(44, 4, 168, 248, 12); g.fill(); g.fillStyle = '#0b3d91'; rrect(54, 14, 148, 120, 8); g.fill(); g.fillStyle = '#fff'; rrect(78, 36, 100, 66, 10); g.fill(); g.fillStyle = '#0b3d91'; g.fillRect(86, 46, 84, 26); g.beginPath(); g.arc(98, 104, 9, 0, 6.283); g.arc(158, 104, 9, 0, 6.283); g.fill(); txt('BUS', 128, 164, 44, '#0b3d91'); txt('STOP', 128, 212, 44, '#0b3d91'); });
  T(11, () => { g.fillStyle = '#f7f7f2'; rrect(44, 4, 168, 248, 12); g.fill(); g.strokeStyle = '#1b7a2f'; g.lineWidth = 6; rrect(52, 12, 152, 232, 8); g.stroke(); txt('P', 128, 92, 150, '#1b7a2f'); txt('PUBLIC', 128, 182, 34, '#1b7a2f'); txt('PARKING', 128, 220, 34, '#1b7a2f'); });
  // pedestrian signal symbols: 13 hand, 14 walking person; 15 round lamp lens
  T(13, () => { g.fillStyle = '#ff7a1a'; g.beginPath(); g.moveTo(84, 232); g.lineTo(84, 150); g.lineTo(60, 112); g.lineTo(74, 100); g.lineTo(96, 126); g.lineTo(96, 44); g.lineTo(114, 44); g.lineTo(114, 110); g.lineTo(120, 110); g.lineTo(120, 28); g.lineTo(138, 28); g.lineTo(138, 110); g.lineTo(144, 110); g.lineTo(144, 40); g.lineTo(162, 40); g.lineTo(162, 116); g.lineTo(168, 116); g.lineTo(168, 66); g.lineTo(186, 66); g.lineTo(186, 170); g.lineTo(172, 232); g.closePath(); g.fill(); });
  T(14, () => { g.fillStyle = '#f4f8ff'; g.beginPath(); g.arc(140, 46, 20, 0, 6.283); g.fill(); g.strokeStyle = '#f4f8ff'; g.lineWidth = 22; g.lineCap = 'round'; g.lineJoin = 'round'; g.beginPath(); g.moveTo(134, 82); g.lineTo(124, 150); g.lineTo(86, 226); g.moveTo(124, 150); g.lineTo(164, 186); g.lineTo(174, 230); g.stroke(); g.lineWidth = 16; g.beginPath(); g.moveTo(130, 92); g.lineTo(88, 128); g.moveTo(134, 92); g.lineTo(178, 124); g.stroke(); });
  T(15, () => { const gr = g.createRadialGradient(128, 128, 0, 128, 128, 124); gr.addColorStop(0, 'rgba(255,255,255,1)'); gr.addColorStop(0.72, 'rgba(255,255,255,1)'); gr.addColorStop(0.8, 'rgba(255,255,255,0.35)'); gr.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = gr; g.fillRect(0, 0, 256, 256); g.globalCompositeOperation = 'source-atop'; g.fillStyle = 'rgba(0,0,0,0.30)'; g.fillRect(0, 0, 256, 256); g.fillStyle = '#fff'; for (let y = 0; y < 17; y++) for (let x = 0; x < 16; x++) { g.beginPath(); g.arc(12 + x * 15.6 + (y % 2) * 7.8, 6 + y * 15, 5.2, 0, 6.283); g.fill(); } g.globalCompositeOperation = 'source-over'; });      // (a lens full of small lamps)
  const back = mkCanvas(1024, 1024), gb = back.getContext('2d'); gb.drawImage(c, 0, 0, 1024, 1024); gb.globalCompositeOperation = 'source-in'; gb.fillStyle = '#8f9498'; gb.fillRect(0, 0, 1024, 1024);
  const L = [texFrom(c), texFrom(back)]; if (PRESS) PRESS.LIST.push(...L); return L; });
  const uv = (i, fx0 = 0, fy0 = 0, fx1 = 1, fy1 = 1) => { const [ox, oy] = cell(i); return [(ox + fx0 * 256 + 0.5) / 1024, 1 - (oy + fy1 * 256 - 0.5) / 1024, (ox + fx1 * 256 - 0.5) / 1024, 1 - (oy + fy0 * 256 + 0.5) / 1024]; };
  const mat = std({ map: tex, alphaTest: 0.5, roughness: 0.55, emissiveMap: tex, emissive: new THREE.Color(1, 1, 1), emissiveIntensity: 0 });
  return { tex, uv, mat, backMat: std({ map: backTex, alphaTest: 0.5, roughness: 0.5, metalness: 0.6 }), qb: new QB(), back: new QB() };
})();
NIGHT.hooks.push(t => { TS.mat.emissiveIntensity = t.night >= 1 ? 0.22 : 0; }); litWave(TS.mat);
function signFace(x, z, trafficH, y, w, hh, uv, lateral = 0) {
  const face = (trafficH + 180) % 360, r = rightOf(trafficH); const px = x + r[0] * lateral, pz = z + r[1] * lateral;
  TS.qb.sign(px, y, pz, face, w, hh, uv, 0.035); TS.back.sign(px, y, pz, trafficH, w, hh, [uv[2], uv[1], uv[0], uv[3]], 0.03);
}
const post = FUR.post;
{
  const SPD = { 15: 12, 20: 1, 25: 2, 30: 3, 35: 4 };
  for (const s of D.signs) {
    if (TAKEN(s.x, s.z)) continue; foot(s.x, s.z, 0.15);
    const x = s.x, z = s.z, h = s.h, at = markAt(), t0 = TS.qb.p.length, t1 = TS.back.p.length;
    if (s.t === 'stop') { post(x, z, 3.0); signFace(x, z, h, CURB + 2.15, 0.76, 0.76, TS.uv(0)); }
    else if (s.t === 'speed') { post(x, z, 3.0); signFace(x, z, h, CURB + 2.1, 0.61, 0.76, TS.uv(SPD[s.txt] || 2, 0.1, 0, 0.9, 1)); }
    else if (s.t === 'bike') { post(x, z, 3.0); signFace(x, z, h, CURB + 2.1, 0.61, 0.76, TS.uv(5, 0.1, 0, 0.9, 1)); }
    else if (s.t === 'dne') { post(x, z, 3.0); signFace(x, z, h, CURB + 2.1, 0.76, 0.76, TS.uv(8)); }
    else if (s.t === 'oneway') { post(x, z, 3.0); signFace(x, z, h, CURB + 2.35, 0.92, 0.33, TS.uv(9, 0, 0.32, 1, 0.68)); }
    else if (s.t === 'ped') {
      post(x, z, 3.3); signFace(x, z, h, CURB + 2.2, 0.95, 0.95, TS.uv(6)); signFace(x, z, h, CURB + 1.72, 0.6, 0.36, TS.uv(7, 0.1, 0.26, 0.9, 0.74));
      if (s.flag) { // crosswalk flag holder (Kirkland's take-a-flag crossings)
        const f = fwd((h + 180) % 360); PAINT.as('paint').cyl(x + f[0] * 0.09, CURB + 1.05, z + f[1] * 0.09, 0.055, 0.34, col(0xf2f2ee));
        for (let k = 0; k < 3; k++) { const a = (h + 180 + (k - 1) * 28) * D2R, bx = x + f[0] * 0.09, bz = z + f[1] * 0.09, tx = bx + Math.sin(a) * 0.16, tz = bz + Math.cos(a) * 0.16; PAINT.box((bx + tx) / 2, CURB + 1.55, (bz + tz) / 2, 0.012, 0.56, 0.012, 0, col(0xd8c9a0), 0.0, (k - 1) * 0.22); PAINT.tri([tx, CURB + 1.84, tz], [tx, CURB + 1.6, tz], [tx + Math.sin(a + 1.3) * 0.26, CURB + 1.72, tz + Math.cos(a + 1.3) * 0.26], col(0xff7a12)); }
      }
    }
    const ob = { x, z, r: 0.2 }; OBST.push(ob);
    BRK.push(ob.brk = { ob, kind: 'sign', x, z, y: CURB, H: 3, out: null, face: h * D2R, parts: markOf(at), faces: [[TS.qb, t0, TS.qb.p.length], [TS.back, t1, TS.back.p.length]] });
  }
  for (const b of D.blades) {
    foot(b.x, b.z, 0.15);
    const at = markAt(), t0 = SGN.qb.p.length, ob = { x: b.x, z: b.z, r: 0.2 };
    METAL.as('steel').turn(b.x, CURB, b.z, [[0.06, 0], [0.06, 0.16], [0.038, 0.17], [0.038, 3.25], [0.05, 3.26], [0, 3.31]], steel, 8); OBST.push(ob);
    b.names.forEach(([name, brg], i) => { const t = SGN.text(name, { px: 50, bg: '#1f6b3a', fg: '#ffffff', border: '#ffffff', bw: 3, round: 6, pad: 22 }); if (!t) return; const hh = 0.2, w = Math.min(1.3, hh * t.aspect), y = CURB + 2.72 + i * 0.25; SGN.qb.sign(b.x, y, b.z, (brg + 90) % 360, w, hh, t.uv, 0.012); SGN.qb.sign(b.x, y, b.z, (brg + 270) % 360, w, hh, t.uv, 0.012); });
    BRK.push(ob.brk = { ob, kind: 'sign', x: b.x, z: b.z, y: CURB, H: 3.25, out: null, face: b.names.length ? (b.names[0][1] + 90) * D2R : 0, parts: markOf(at), faces: [[SGN.qb, t0, SGN.qb.p.length]] });
  }
}

yield;
// ----------------------------------------------------------------------------- traffic signals
const SIG = { lamps: [], dots: null, cyc: { g: [16, 13], y: 3.6, ar: 1.6 } };
SIG.len = SIG.cyc.g[0] + SIG.cyc.g[1] + 2 * (SIG.cyc.y + SIG.cyc.ar);
function sigState(si, grp, t) { // -> 'G' | 'Y' | 'R'
  const c = SIG.cyc; let u = (t + si * 9.5) % SIG.len; const a = c.g[0] + c.y + c.ar;
  if (grp === 0) return u < c.g[0] ? 'G' : u < c.g[0] + c.y ? 'Y' : 'R';
  u -= a; return u < 0 ? 'R' : u < c.g[1] ? 'G' : u < c.g[1] + c.y ? 'Y' : 'R';
}
function sigGreenLeft(si, grp, t) { const c = SIG.cyc; let u = (t + si * 9.5) % SIG.len; if (grp === 1) u -= c.g[0] + c.y + c.ar; return (u >= 0 && u < c.g[grp]) ? c.g[grp] - u : 0; }
{
  // All the lenses of the town's signals, and the hands and walking people, are one mesh. Which lamp a corner of it belongs to is told by aSig; what each lamp shows now stands in a strip of dots, one to a lamp
  const V = new QB(), of = [], ON = { R: [0xff, 0x2a, 0x1e], Y: [0xff, 0xc2, 0x1a], G: [0x1d, 0xff, 0x8a] }, OFF = { R: [0x3a, 0x0d, 0x0a], Y: [0x3a, 0x2e, 0x08], G: [0x06, 0x30, 0x1c] };
  D.signals.forEach((s, si) => {
    const nr = {}, lens = (grp, c, x, y, z, h, size, uv, push) => { const k = grp + c; if (nr[k] === undefined) nr[k] = SIG.lamps.push({ si, grp, c, on: ON[c], off: OFF[c], was: -1 }) - 1; V.sign(x, y, z, h, size, size, uv, push); for (let i = 0; i < 6; i++) of.push(nr[k]); };
    const head = (x, y, z, h, grp) => { // h = heading of the traffic it controls
      const face = (h + 180) % 360; FUR.head(x, y, z, face); ['R', 'Y', 'G'].forEach((c, k) => lens(grp, c, x, y + 0.34 - k * 0.34 - 0.15, z, face, 0.30, TS.uv(15), 0.214));
    };
    for (const hd of s.heads) {
      const lf = rightOf((hd.h + 180) % 360); FUR.mast(hd.x, hd.z, (hd.h + 180) % 360, hd.arm, hd.offs); OBST.push({ x: hd.x, z: hd.z, r: 0.35 });
      for (const o of hd.offs) head(hd.x + lf[0] * o, CURB + 5.25, hd.z + lf[1] * o, hd.h, hd.grp);
      const f = fwd((hd.h + 180) % 360); head(hd.x + f[0] * 0.3, CURB + 3.1, hd.z + f[1] * 0.3, hd.h, hd.grp);
    }
    for (const p of s.peds) {      // the signals for people on foot
      FUR.walk(p.x, p.z, p.h); for (const st of ['H', 'W']) lens(p.grp, st, p.x, CURB + 2.28, p.z, p.h, 0.34, TS.uv(st === 'H' ? 13 : 14), 0.225);
      OBST.push({ x: p.x, z: p.z, r: 0.2 });
    }
  });
  if (V.count) {
    const n = SIG.lamps.length, t = SIG.dots = new THREE.DataTexture(new Uint8Array(n * 4), n, 1, THREE.RGBAFormat), mat = new THREE.MeshBasicMaterial({ map: TS.tex, transparent: true, alphaTest: 0.3, toneMapped: false }), m = V.mesh(mat, { receive: false }); m.geometry.setAttribute('aSig', new THREE.Float32BufferAttribute(of.map(i => (i + 0.5) / n), 1));
    mat.onBeforeCompile = sh => { withGU(sh); sh.uniforms.tSig = { value: t }; sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nattribute float aSig; uniform sampler2D tSig; varying vec4 vSig;').replace('#include <begin_vertex>', '#include <begin_vertex>\n vSig = texture2D( tSig, vec2( aSig, 0.5 ) );'); sh.fragmentShader = sh.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec4 vSig;').replace('#include <color_fragment>', '#include <color_fragment>\n diffuseColor *= vSig;'); }; mat.customProgramCacheKey = () => 'signal';
  }
}
function updateSignals(t) {
  if (!SIG.dots) return; const d = SIG.dots.image.data; let new1 = false;
  SIG.lamps.forEach((l, i) => {
    let on; if (l.on) on = sigState(l.si, l.grp, t) === l.c; else { const left = sigGreenLeft(l.si, l.grp, t), walk = left > 7, flash = left > 0 && left <= 7; on = l.c === 'W' ? walk : (!walk && (!flash || (t * 1.6) % 1 < 0.5)); }
    if (on === l.was) return; l.was = on; new1 = true; const c = l.on ? on ? l.on : l.off : [255, 255, 255]; d[i * 4] = c[0]; d[i * 4 + 1] = c[1]; d[i * 4 + 2] = c[2]; d[i * 4 + 3] = l.on || on ? 255 : 0;
  });
  if (new1) SIG.dots.needsUpdate = true;
}

yield;
// ----------------------------------------------------------------------------- benches, bins, racks and small items
{
  const stone = col(0xbdb7a9);
  for (const b of D.benches) { const [x, z, h, back] = b; FUR.bench(x, z, h, back); OBST.push({ x, z, r: 0.7 }); }
  for (const b of D.bins) { foot(b[0], b[1], 0.40); const at = markAt(), ob = { x: b[0], z: b[1], r: 0.35 }; FUR.bin(b[0], b[1]); OBST.push(ob); BRK.push(ob.brk = { ob, kind: 'bin', x: b[0], z: b[1], y: CURB, H: 0.93, out: null, parts: markOf(at), faces: [] }); }   // (a litter bin is knocked over by a car at little more than a walking pace)
  for (const [name, ...a] of ENDS.things) if (name === 'grate') DEC.qb.decal(a[0], a[1], 0, 1.3, 1.3, DEC.uv(15), CURB + 0.008); else FUR[name](...a);      // (on the squares where the roads out of town begin: nobody can drive there)
  for (const rk of D.racks) { const [x, z, h, cap] = rk, n = clamp(Math.ceil(cap / 2), 1, 5), r = rightOf(h); for (let k = 0; k < n; k++) { const o = (k - (n - 1) / 2) * 0.8, cx = x + r[0] * o, cz = z + r[1] * o, hs = hashStr('bk' + cx.toFixed(1) + cz.toFixed(1)); FUR.rack(cx, cz, h); if (hs < 0.42) FUR.bike(cx + r[0] * 0.13, cz + r[1] * 0.13, h + (hs < 0.2 ? 0 : 180), (hs * 97) % 1); } }
  for (const [i, m] of D.misc.entries()) {
    const [k, x, z, h] = m, L = ART.took(TOWN_ID, 'misc ' + i); if (L) { OBST.push(...L); continue; }      // (a work of art brings its own: 55_art.js)
    if (k === 'flag') FUR.flag(x, z); else if (FUR[k]) FUR[k](x, z, k === 'hydrant' ? nearestRoadDir(x, z, 12) : h);      // recycle, news, hydrant, table
    OBST.push({ x, z, r: 0.5 });
  }
  const took = k => { const L = ART.took(TOWN_ID, k); if (L) OBST.push(...L); return !!L; };      // (where a work of art stands as it is in life, the plain shape is not drawn, and what a car can run into has moved along with it: 55_art.js)
  for (const [i, a] of D.art.entries()) { if (took('art ' + i)) continue; const h = nearestRoadDir(a.x, a.z, 30), f = fwd(h); FUR.art(a.x, a.z, h, a.name); if (a.name) wallSign(a.x + f[0] * 0.476, a.z + f[1] * 0.476, h, CURB + 0.52, a.name, { hh: 0.13, maxW: 0.62, sty: ['#3a2e22', '#e8dcc0', 'bold', 'Georgia,serif'], px: 40, lit: false, thin: true }); OBST.push({ x: a.x, z: a.z, r: 0.8 }); }
  for (const [i, k] of D.kiosks.entries()) { if (took('kiosk ' + i)) continue; FUR.kiosk(k.x, k.z, k.h); const t = SGN.text([k.name || 'Directory', 'You are here'], { px: 44, bg: '#1f4d3a', fg: '#fff', sub: 0.55 }); if (t) { SGN.lit.sign(k.x, CURB + 1.75, k.z, k.h, 1.36, 1.36 / t.aspect, t.uv, 0.05); SGN.lit.sign(k.x, CURB + 1.75, k.z, (k.h + 180) % 360, 1.36, 1.36 / t.aspect, t.uv, 0.05); } OBST.push({ x: k.x, z: k.z, r: 0.9 }); }
  for (const b of D.busstops) { foot(b.x, b.z, 0.15); const at = markAt(), t0 = TS.qb.p.length, t1 = TS.back.p.length, t2 = SGN.qb.p.length; post(b.x, b.z, 3.0); const th = (b.h + 90) % 360; signFace(b.x, b.z, th, CURB + 2.2, 0.42, 0.62, TS.uv(10, 0.17, 0, 0.83, 1)); signFace(b.x, b.z, (th + 180) % 360, CURB + 2.2, 0.42, 0.62, TS.uv(10, 0.17, 0, 0.83, 1)); const t = SGN.text([b.route ? 'Route ' + b.route : 'Bus', b.name || ''], { px: 40, bg: '#f4f4f0', fg: '#0b3d91', sub: 0.5, border: '#0b3d91', bw: 3 }); if (t) { SGN.qb.sign(b.x, CURB + 1.72, b.z, (th + 180) % 360, 0.5, 0.5 / t.aspect, t.uv, 0.04); SGN.qb.sign(b.x, CURB + 1.72, b.z, th, 0.5, 0.5 / t.aspect, t.uv, 0.04); }
    // a bus stop's sign is a sign post like any other: something to run into, and to knock down. (soft: it was never something the traffic steered round, and still is not: 70_traffic.js)
    const ob = { x: b.x, z: b.z, r: 0.2, soft: true }; OBST.push(ob); BRK.push(ob.brk = { ob, kind: 'sign', x: b.x, z: b.z, y: CURB, H: 3, out: null, face: th * D2R, parts: markOf(at), faces: [[TS.qb, t0, TS.qb.p.length], [TS.back, t1, TS.back.p.length], [SGN.qb, t2, SGN.qb.p.length]] }); }
  for (const [i, fo] of D.fountains.entries()) { if (took('fountain ' + i)) continue; const r = clamp(fo.r, 1.2, 3.2); FUR.fountain(fo.x, fo.z, r); OBST.push({ x: fo.x, z: fo.z, r: r + 0.2 }); }
  for (const [i, mo] of D.monuments.entries()) { if (took('monument ' + i)) continue; const r = clamp(mo.r, 1.5, 4); FUR.monument(mo.x, mo.z, r); if (mo.name) { wallSign(mo.x, mo.z + 0.16, 0, CURB + 1.0, mo.name, { hh: 0.22, maxW: 1.5, sty: ['#3a2e22', '#e8dcc0', 'bold', 'Georgia,serif'], lit: false, push: 0.01 }); wallSign(mo.x, mo.z - 0.16, 180, CURB + 1.0, mo.name, { hh: 0.22, maxW: 1.5, sty: ['#3a2e22', '#e8dcc0', 'bold', 'Georgia,serif'], lit: false, push: 0.01, salt: 'b' }); } }
  OBST.push(...ART.more(TOWN_ID)); ART.lamps(TOWN_ID, (x, z, far, rgb, k) => LMAP.glow(x, z, far, far, 0, rgb, k));
  // Marina Park pavilion and other open shelters
  for (const s of D.shelters) {
    const P = pairs(s.pts), cx = s.x, cz = s.z, eave = CURB + (s.r > 3.4 ? 3.5 : 2.9), big = s.r > 6 && P.length > 5, R = Math.max(...P.map(p => Math.hypot(p[0] - cx, p[1] - cz))); FUR.shelter(cx, cz, P, eave, eave + (big ? 3.6 : clamp(R * 0.42, 0.7, 3.4)), big);
    for (const p of P) OBST.push({ x: p[0], z: p[1], r: 0.35 });
    if (s.name) { const h = nearestRoadDir(cx, cz, 60), f = fwd(h), R0 = s.r + 2.5; PAINT.as('wood').rbox(cx + f[0] * R0, CURB + 0.6, cz + f[1] * R0, 0.12, 1.2, 0.12, h * D2R, col(0x5a4127), 0.012); wallSign(cx + f[0] * R0, cz + f[1] * R0, h, CURB + 1.15, s.name, { hh: 0.3, maxW: 2.4, sty: ['#5a4127', '#f2e3c6', 'bold', 'Georgia,serif'], lit: false, push: 0.07 }); }
  }
  // park entrance signs near the road
  for (const p of D.parks) { const h = nearestRoadDir(p.x, p.z, 160); const f = fwd(h); let d = 0; while (d < 160 && !onRoad(p.x + f[0] * d, p.z + f[1] * d)) d += 1; let sx = p.x + f[0] * (d - 4.5), sz = p.z + f[1] * (d - 4.5); if (d >= 160 || onRoad(sx, sz) || buildingAt(sx, sz)) continue; if (ART.on(TOWN_ID, sx, sz, 3)) { const r = rightOf(h), o = [5, -5, 7, -7, 9, -9, 12, -12, 15, -15].find(o => { const x = sx + r[0] * o, z = sz + r[1] * o; return !ART.on(TOWN_ID, x, z, 3) && !onRoad(x, z) && onGround(x, z) && !buildingAt(x, z); }); if (o) { sx += r[0] * o; sz += r[1] * o; } }      // (not before a work of art: a few steps to the side)
    FUR.parkSign(sx, sz, h); wallSign(sx, sz, h, CURB + 1.05, p.name, { hh: 0.42, maxW: 2.3, sty: ['#4b3621', '#f2e3c6', 'bold', 'Georgia,serif'], lit: false, push: 0.06 }); wallSign(sx, sz, (h + 180) % 360, CURB + 1.05, p.name, { hh: 0.42, maxW: 2.3, sty: ['#4b3621', '#f2e3c6', 'bold', 'Georgia,serif'], lit: false, push: 0.06, salt: 'b' }); OBST.push({ x: sx, z: sz, r: 1.4 }); }
  // handrails and construction fencing
  METAL.as('steel');
  for (const fl of D.rails) { const P = pairs(fl); for (const sd of [-1, 1]) { const Q = offsetLine(P, sd * 1.0); for (const y of [0.94, 0.52]) METAL.pipe(Q.map(q => [q[0], CURB + y, q[1]]), y > 0.9 ? 0.024 : 0.015, steel, 6); for (let i = 0; i + 1 < Q.length; i++) { const L = Math.hypot(Q[i + 1][0] - Q[i][0], Q[i + 1][1] - Q[i][1]), n = Math.max(1, Math.round(L / 1.8)); for (let k = i ? 1 : 0; k <= n; k++) { const x = lerp(Q[i][0], Q[i + 1][0], k / n), z = lerp(Q[i][1], Q[i + 1][1], k / n); METAL.cyl(x, CURB, z, 0.021, 0.94, steel); } } } }
  // chain link round the building sites: heavier posts at the corners, a rail along the top, a wire along the foot
  for (const fl of D.fences) { const P = pairs(fl), wire = col(0x8d949c); P.push(P[0]); for (let i = 0; i + 1 < P.length; i++) { const [ax, az] = P[i], [bx, bz] = P[i + 1], n = Math.max(1, Math.round(Math.hypot(bx - ax, bz - az) / 3)), at = (k, y) => [lerp(ax, bx, k / n), CURB + y, lerp(az, bz, k / n)];
    for (let k = 0; k < n; k++) { const a = at(k, 0), r = k ? 0.027 : 0.042; METAL.turn(a[0], CURB, a[2], [[r, 0], [r, 2.03], [r + 0.008, 2.04], [r * 0.75, 2.08], [0, 2.10]], steel, k ? 7 : 9); SEE.as('mesh').quad(at(k, 0.03), at(k + 1, 0.03), at(k + 1, 1.99), at(k, 1.99), wire); }
    METAL.pipe([at(0, 2.0), at(n, 2.0)], 0.02, steel, 6); THREAD.wire([at(0, 0.07), at(n, 0.07)], 0.005, wire); } }
}

yield;
// ----------------------------------------------------------------------------- piers and boats
{
  const deck = new QB(), pile = col(0x57473a), beam = col(0x6a5542);
  for (const fl of D.piers) {
    const P = pairs(fl);
    for (let i = 0; i + 1 < P.length; i++) {
      const a = P[i], b = P[i + 1], L = Math.hypot(b[0] - a[0], b[1] - a[1]); if (L < 0.2) continue; const nx = (b[1] - a[1]) / L * 1.3, nz = -(b[0] - a[0]) / L * 1.3, ex = (b[0] - a[0]) / L * 1.3, ez = (b[1] - a[1]) / L * 1.3;
      deck.quadUp([a[0] - nx - ex * 0.5, 0.42, a[1] - nz - ez * 0.5], [a[0] + nx - ex * 0.5, 0.42, a[1] + nz - ez * 0.5], [b[0] + nx + ex * 0.5, 0.42, b[1] + nz + ez * 0.5], [b[0] - nx + ex * 0.5, 0.42, b[1] - nz + ez * 0.5], [0, 0, 2.6 / 2, L / 2]);
      const hd = hdgOf(a, b), ry = hd * D2R, mx = (a[0] + b[0]) / 2, mz = (a[1] + b[1]) / 2; PAINT.as('wood'); for (const sd of [-1, 1]) { PAINT.box(mx + nx * sd * 0.97, 0.27, mz + nz * sd * 0.97, 0.09, 0.26, L + 1.3, ry, beam); PAINT.box(mx + nx * sd * 0.90, 0.455, mz + nz * sd * 0.90, 0.13, 0.07, L + 1.2, ry, beam); }
      for (let d = 0.5; d < L; d += 4.5) { const x = lerp(a[0], b[0], d / L), z = lerp(a[1], b[1], d / L); PAINT.as('wood').box(x, 0.20, z, 2.5, 0.2, 0.16, ry, beam); for (const sd of [-1, 1]) { const px = x + nx * sd * 1.05, pz = z + nz * sd * 1.05; PAINT.as('wood').turn(px, -2.6, pz, [[0.15, 0], [0.145, 3.95], [0.10, 3.97]], pile, 9); FINE.as('paint').turn(px, 1.36, pz, [[0.155, 0], [0.155, 0.05], [0, 0.17]], col(0xe8e8e4), 9); FINE.as('steel').pipe([[x + nx * sd * 0.86 - ex * 0.2 + ex * 1.2, 0.53, z + nz * sd * 0.86 - ez * 0.2 + ez * 1.2], [x + nx * sd * 0.86 + ex * 1.12, 0.55, z + nz * sd * 0.86 + ez * 1.12], [x + nx * sd * 0.86 + ex * 0.96, 0.55, z + nz * sd * 0.86 + ez * 0.96], [x + nx * sd * 0.86 + ex * 0.88, 0.53, z + nz * sd * 0.86 + ez * 0.88]], 0.018, steel, 5); } }
    }
  }
  deck.mesh(surfMat('wood', { up: false, turn: false, far: 0.4, side: DS }), { cast: true });
  for (const bt of D.boats) FUR.boat(...bt);
}

// ----------------------------------------------------------------------------- parked cars
{
  const by = [[], [], [], []]; for (const c of D.cars) { const f = fwd(c[2]); if (![-2, 0, 2].some(o => ENDS.gone(c[0] + f[0] * o, c[1] + f[1] * o))) by[c[3]].push(c); }      // (gone: where a road out of town now takes the place of the lot: 29_ends.js)
  by.forEach((list, ti) => {
    for (const c of list) {         // each one is three round obstacles in a row, which know whose they are: a parked car that is run into hard is shoved out of its place (70_traffic.js: wake)
      const f = fwd(c[2]), pi = c[4] % CAR_COLORS.length, pk = { ti, pi, x: c[0], z: c[1], h: c[2], it: FLEET.add({ type: CAR_TYPES[ti], color: CAR_COLORS[pi], m: mtx(c[0], 0, c[1], c[2] * D2R), empty: true }), ob: [], out: null };
      for (const o of [-1.25, 0, 1.25]) { const ob = { x: c[0] + f[0] * o, z: c[1] + f[1] * o, r: 1.0, pk }; pk.ob.push(ob); OBST.push(ob); }
    }
  });
  if (SQUARE) for (const q of SQUARE.cars) FLEET.add({ type: CAR_TYPES[Math.floor(q.a * 4) % CAR_TYPES.length], color: CAR_COLORS[Math.floor(q.b * CAR_COLORS.length)], m: mtx(q.x, q.y, q.z, q.h * D2R), empty: true });      // (and those on the roofs of the garages of Bellevue Square: nobody gets up there)
}

yield;
// ----------------------------------------------------------------------------- finalize merged batches
// All that houses, street and railway are made of besides walls and ground, in as few batches as there are ways to draw it: each square of each of them is one thing more to be drawn, in the street, in both of the sun's shadow maps and in the street that windows mirror.
// This is done when the last of them is told: 51_roofs.js, RW.done. more: { solid, fine, see, wires, lamps: batches that go with these }. (far: from there on none of it can be made out any more; of lamps, by day, nothing is seen from far off)
function* merged(more = {}) {
  if (SQUARE) SQUARE.done();
  const put = (B, L) => { for (const b of L || []) B.take(b); return B; };
  put(TRIM, [PAINT, METAL, ...more.solid || []]).mesh(solidMat(), { sq: SQ, cell: 128, far: 560 }); yield; put(FINE, more.fine).mesh(solidMat(), { sq: SQ, far: 110, small: true, dull: true }); yield;
  put(SEE, more.see).mesh(solidMat({ see: true }), { sq: SQ, cell: 192, far: 340, cast: false, dull: true }); put(THREAD, more.wires).mesh(wireMat(), { sq: SQ, cell: 192, far: 170, cast: false, order: 1, dull: true });
  const n = SQ.parts.length; put(GLOW, more.lamps).mesh(glowMat, { sq: SQ, cell: 192, cast: false, far: 700 }); const P = SQ.parts.slice(n), seen = t => { for (const p of P) p.far = t.night > 0 ? 700 : 170; }; NIGHT.hooks.push(seen); seen(TOD);
}
const glowMat = std({ vertexColors: true, roughness: 0.35, emissive: 0xffe6b8, emissiveIntensity: 0, side: DS });     // lit in its own color; the red lamps on tall buildings breathe
glowMat.onBeforeCompile = sh => { withGU(sh); sh.fragmentShader = sh.fragmentShader.replace('#include <common>', '#include <common>\nuniform float uTime;').replace('#include <emissivemap_fragment>', '#include <emissivemap_fragment>\n totalEmissiveRadiance *= vColor * 1.12; if ( vColor.g < 0.05 && vColor.r > 0.8 ) totalEmissiveRadiance *= 0.25 + 2.0 * smoothstep( 0.2, 0.9, 0.5 + 0.5 * sin( uTime * 2.4 ) );'); }; glowMat.customProgramCacheKey = () => 'glow';
NIGHT.hooks.push(t => { glowMat.emissiveIntensity = t.night >= 1 ? 3.2 : t.night > 0 ? 1.6 : 0; }); litWave(glowMat, { flash: 1.3 });   // lamps strike bright, then settle
STAIN.mesh();
 { const m = WASH.mesh(); if (m) NIGHT.hooks.push(t => { const k = t.night >= 1 ? 0.62 : t.night > 0 ? 0.26 : 0; m.color.setScalar(k); m.visible = k > 0; }); }
TS.qb.mesh(TS.mat, { cast: true }); TS.back.mesh(TS.backMat, { cast: false });
{
  const tex = SGN.tex = texFrom(SGN.c, { aniso: 8, srgb: false }); if (!PLACES.lettered) hold(tex); SGN.qb.mesh(SGN.mat(tex, { roughness: 0.6 }), { cast: false, order: 7 }); CLOTH.qb.mesh(CLOTH.mat(), { cast: true });
  const lm = SGN.mat(tex, { roughness: 0.4, emissive: new THREE.Color(1, 1, 1), emissiveIntensity: 0 }); SGN.lit.mesh(lm, { cast: false, order: 7 });
  NIGHT.hooks.push(t => { lm.emissiveIntensity = t.night >= 1 ? 0.85 : t.night > 0 ? 0.35 : 0; }); litWave(lm);
  { const m = DEC.qb.mesh(MT.decal, { order: 2 }); if (m) cutOut(m.geometry); }
  const pc = mkCanvas(128, 128), g = pc.getContext('2d'), gr = g.createRadialGradient(64, 64, 0, 64, 64, 64); gr.addColorStop(0, 'rgba(255,255,255,0.9)'); gr.addColorStop(0.25, 'rgba(255,255,255,0.5)'); gr.addColorStop(0.6, 'rgba(255,255,255,0.14)'); gr.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = gr; g.fillRect(0, 0, 128, 128);
  const hg = new THREE.BufferGeometry(); hg.setAttribute('position', new THREE.Float32BufferAttribute(HALOS, 3));
  const halo = new THREE.Points(hg, new THREE.PointsMaterial({ ...ADDED, map: new THREE.CanvasTexture(pc), size: 1.7, sizeAttenuation: true, fog: false, color: 0xffe2b4 })); halo.visible = false; halo.frustumCulled = false; world.add(halo); litWave(halo.material, { alpha: true }); POOLS.halo = halo;   // (kept: a lamp that is knocked down goes dark, 56_wreck.js)
  NIGHT.hooks.push(t => { halo.visible = t.night > 0; halo.material.opacity = t.night >= 1 ? 0.42 : 0.2; });
}
