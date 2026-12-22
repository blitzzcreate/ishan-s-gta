// =====================================================================================
// The player's car: body, interior and lights are built for whichever car the garage
// has picked, in the chosen paint; handling; cameras
// =====================================================================================
const CARS = {     // the bodies a car can be built on; each drives a little differently (kg: how heavy it is, which matters in a crash; gk: the two low, wide ones hold the street better at speed than the rest)
  sedan: { name: 'Sedan', blurb: 'Balanced and easy to place on the road.', acc: 4.5, vmax: 31, steer: 0.62, kg: 1500 },
  mini: { name: 'City car', blurb: 'Tiny, eager and turns on a dime.', acc: 5.0, vmax: 27, steer: 0.74, kg: 1050 },
  hatch: { name: 'Hatchback', blurb: 'Small, light and quick to turn.', acc: 4.9, vmax: 29, steer: 0.7, kg: 1250 },
  coupe: { name: 'Coupe', blurb: 'Low, quick and happiest in a corner.', acc: 5.0, vmax: 32.5, steer: 0.64, kg: 1450, gk: 1.06 },
  wedge: { name: 'Sports car', blurb: 'Wide, low and the fastest of the lot.', acc: 5.3, vmax: 33.5, steer: 0.6, kg: 1400, gk: 1.14 },
  wagon: { name: 'Wagon', blurb: 'A sedan with room for everything.', acc: 4.3, vmax: 30.5, steer: 0.6, kg: 1600 },
  suv: { name: 'SUV', blurb: 'Sits tall, with a view over the traffic.', acc: 4.0, vmax: 30, steer: 0.57, kg: 1950 },
  offroad: { name: '4x4', blurb: 'Square, high off the ground, big tires.', acc: 4.1, vmax: 28, steer: 0.58, kg: 2100 },
  pickup: { name: 'Pickup', blurb: 'Long, steady and hard to miss.', acc: 3.7, vmax: 28, steer: 0.52, kg: 2250 },
  van: { name: 'Van', blurb: 'Tall, roomy and in no hurry.', acc: 3.6, vmax: 27.5, steer: 0.5, kg: 2150 }
};
const carWord = b => { const n = CARS[b].name; return /^[A-Z0-9]+$|\d/.test(n) ? n : n.toLowerCase(); };   // a body's name in the middle of a sentence: "sedan", "city car", but "SUV" and "4x4"
// Engines. Each body comes with one (ENGINE_OF); the car the player builds can have any of the four. The engine decides the top speed outright (top, mph),
// whatever the body: flat out on a straight street that is what the car settles at, with the air (STREET.drag) holding it there. It also sets the pull:
// acc, how hard it pulls a 1500 kg car from rest (m/s/s), less for a heavier car and more for a lighter one. And it decides how it sounds (80_hud.js):
// cyl, how many cylinders; idle and red, its speed at rest and flat out (rpm); cross, a V8's uneven beat
const ENGINES = {
  // (ra: the pull it had before, which the race circuit keeps. gov: geared for this much over its top speed and held there by a governor, so that the V4 can
  // reach 60 briskly when 60 is all it does. 0 to 60, in the heaviest body: V4 under 7 s, V6 under 5, V8 under 4, V10 under 3)
  v4: { name: 'V4', blurb: 'a buzzy turbo four, whistle and all', top: 60, acc: 7.9, ra: 3.7, gov: 1.25, cyl: 4, idle: 850, red: 6500, cross: 0 },
  v6: { name: 'V6', blurb: 'a smooth, metallic howl', top: 90, acc: 9.5, ra: 4.6, cyl: 6, idle: 800, red: 7600, cross: 0 },
  v8: { name: 'V8', blurb: 'a deep, lumpy burble', top: 120, acc: 10.5, ra: 5.8, cyl: 8, idle: 650, red: 7300, cross: 1 },
  v10: { name: 'V10', blurb: 'a high, hard shriek', top: 150, acc: 13.1, ra: 7.2, cyl: 10, idle: 1000, red: 8700, cross: 0 }
};
const ENGINE_OF = { sedan: 'v6', mini: 'v4', hatch: 'v4', coupe: 'v8', wedge: 'v10', wagon: 'v6', suv: 'v6', offroad: 'v8', pickup: 'v8', van: 'v6' };
const V10_BODY = { coupe: 1, wedge: 1 };   // in Grand Thief Auto VII a V10 goes into these two bodies and no other (86_city.js, Leo's garage)
const STREET_DRAG = 0.0005;     // the air, on the street: a car flat out loses 0.22 + this x v^2 m/s/s (updatePlayer)
// Parts (ups): what has been fitted to the car beyond its body and engine, each 0 (as it came), 1 or 2. Only the car of Grand Thief Auto VII has any (86_city.js):
// tires give grip (gk times the street's, on top of what the body has of its own), brakes stop it sooner (bk), a braced frame takes less off the car in a crash (ak times the damage).
const PART_K = { tires: [1, 1.08, 1.16], brakes: [1, 1.2, 1.35], frame: [1, 0.75, 0.5] };
function tuneOf(R) {             // how a car drives: its body (weight, grip, steering), with its engine's pull and top speed
  const b = CARS[R.car], ek = ENGINES[R.engine] ? R.engine : ENGINE_OF[R.car], e = ENGINES[ek], w = Math.sqrt(1500 / b.kg), acc = e.acc * w, top = e.top / 2.237, gt = top * (e.gov || 1), u = R.ups || {};
  // geared so that, flat out, the pull left at its top speed is just what the air takes: acc (1 - (top / vmax)^1.5) = 0.22 + drag top^2 (with a governor, for the speed it is geared for)
  const vmax = gt / Math.pow(1 - (0.22 + STREET_DRAG * gt * gt) / acc, 2 / 3);
  // on the race circuit the car keeps the numbers it had before (86_race.js has its own power, air and rivals, balanced on them)
  const e0 = ENGINE_OF[R.car], rdv = { v4: 0, v6: 2.5, v8: 5, v10: 7.5 };
  return Object.assign({}, b, { vmax, acc, top, gov: e.gov ? top : 0, engine: ek, rvmax: b.vmax + rdv[ek] - rdv[e0], racc: e.ra * w, gk: (b.gk || 1) * PART_K.tires[u.tires || 0], bk: PART_K.brakes[u.brakes || 0], ak: PART_K.frame[u.frame || 0] });
}
const carBars = t => [clamp((t.top - 18) / 50, 0.06, 1), clamp((t.acc - 5) / 11, 0.06, 1), clamp((t.steer - 0.46) / 0.3, 0.06, 1)];   // top speed, pick-up, agility, each 0 to 1
// The lineup: one car on each body, each with its own paint, plate and extras, under the names and in the order their owner gave them.
// id is what gets saved, so it stays put whatever a car is called.
// kit: roof (a second color), stripes, wing (1 lip, 2 full), rack, load (box, board, kayak), bars (bull bar and roof lamps), spare, snorkel, splitter, rims
const ROSTER = [
  { id: 'market', name: 'Patilmobile', car: 'sedan', color: 0xff5fa8, finish: 'gloss', plate: 'PATIL', kit: {}, line: 'The pink sedan this all started with. Good at everything.' },
  { id: 'yarrow', name: 'Neil CARa', car: 'mini', color: 0x8ccf2f, finish: 'gloss', plate: 'NEILCARA', kit: { roof: 0xf3f3ee, stripes: 0xf3f3ee }, line: 'A city car that fits anywhere and turns on a dime.' },
  { id: 'juanita', name: 'Aaryan Glidani', car: 'hatch', color: 0x4aa8ff, finish: 'gloss', plate: 'GLIDANI', kit: { rack: 1, load: 'board' }, line: 'A hatchback with a board on the roof, ready for the beach.' },
  { id: 'houghton', name: 'T-Ringer', car: 'wagon', color: 0xf3f3ee, finish: 'metallic', plate: 'T RINGER', kit: { rack: 1, load: 'box' }, line: 'A wagon with a roof box and room for everyone.' },
  { id: 'rosehill', name: 'Rose', car: 'coupe', color: 0xc8102e, finish: 'gloss', plate: 'ROSE', kit: { stripes: 0xf3f3ee, wing: 1 }, line: 'A red coupe with stripes. Quick, and happiest in a corner.' },
  { id: 'skyway', name: 'Skyway', car: 'wedge', color: 0x5b2a9d, finish: 'metallic', plate: 'SKYWAY', kit: { wing: 2, splitter: 1, rims: 0x1d1e21 }, line: 'Low, wide and winged. The fastest car in the garage.' },
  { id: 'finnhill', name: 'Marymoovin', car: 'suv', color: 0x1f6b3a, finish: 'metallic', plate: 'MARYMOOV', kit: { rack: 1, load: 'kayak' }, line: 'An SUV that sits tall, with a kayak for the lake.' },
  { id: 'totem', name: 'Lemoovin James', car: 'pickup', color: 0xf26a1b, finish: 'gloss', plate: 'LEMOOVIN', kit: { bars: 1 }, line: 'A long pickup with a bull bar and roof lamps. Hard to miss.' },
  { id: 'bridle', name: 'B-Trail', car: 'offroad', color: 0xb9a57c, finish: 'matte', plate: 'B TRAIL', kit: { spare: 1, rack: 1, snorkel: 1, rims: 0x1d1e21 }, line: 'A square 4x4 on big tires, with the spare on the back.' },
  { id: 'norkirk', name: 'The "CP"', car: 'van', color: 0xf2c21a, finish: 'gloss', plate: 'THE CP', kit: { roof: 0xf3f3ee, rack: 1 }, line: 'A van in two colors. Roomy, and in no hurry.' }
];
const PAINTS = [['Hot pink', 0xff5fa8], ['Cherry red', 0xc8102e], ['Sunset orange', 0xf26a1b], ['Sunflower', 0xf2c21a], ['Lime', 0x8ccf2f], ['Forest green', 0x1f6b3a], ['Teal', 0x119c9c], ['Sky blue', 0x4aa8ff], ['Royal blue', 0x1c3fae], ['Deep purple', 0x5b2a9d], ['Pearl white', 0xf3f3ee], ['Silver', 0xaeb4ba], ['Graphite', 0x3a3e44], ['Midnight black', 0x101114]];
const FINISHES = { gloss: { name: 'Gloss', metalness: 0.5, roughness: 0.28, clearcoat: 1, clearcoatRoughness: 0.05 }, metallic: { name: 'Metallic', metalness: 0.92, roughness: 0.36, clearcoat: 1, clearcoatRoughness: 0.12 }, matte: { name: 'Matte', metalness: 0.12, roughness: 0.84, clearcoat: 0, clearcoatRoughness: 0.6 } };
const RIDE = { id: ROSTER[0].id, car: ROSTER[0].car, color: ROSTER[0].color, finish: ROSTER[0].finish, plate: ROSTER[0].plate, kit: {} };   // what the player is driving: the first car in the lineup until another is picked
const P = { x: 0, z: 0, h: 0, v: 0, steer: 0, pitch: 0, roll: 0, accel: 0, spin: 0, bump: 0, odo: 0, sy: 0, svy: 0, sp: 0, svp: 0, sr: 0, svr: 0, gy: 0, ct: 0, cj: 0, cjv: 0, kl: 0, kw: 0, pin: 0, pinT: 0, pinS: 0, pinX: 0, pinZ: 0, pinB: false, pinK: 0, pinN: -1, stepN: 0, holdT: 0, holdX: 0, holdZ: 0, dr: 0, skid: 0, lock: false };   // dr: how far the nose is turned in from the way the car is going (a slide: rad, to the right); skid: how hard the tires are sliding (0 to 1); lock: the handbrake has the rear wheels locked   // kl, kw: sliding sideways and spinning after a crash   // put at the town's START once there is a town (74_towns.js)
const keys = { up: false, down: false, left: false, right: false, hand: false, run: false };   // (run: Shift, for hurrying on foot)
let AFOOT = false;   // out of the car and on foot (the Eastside, 86_city.js). P is then where the player stands and which way they face, and the car stays where it was left
let PATROL = true;   // free driving: a police car now and then among the traffic (70_traffic.js spawn). Off while a Manhunt or a Pursuit is on
const DYN = [];                                      // moving obstacles (traffic, people): {x,z,r}
const plateText = t => String(t || '').toUpperCase().replace(/[^A-Z0-9 ]/g, '').replace(/\s+/g, ' ').trim().slice(0, 8);
const carName = t => Array.from(String(t || '').replace(/[\u0000-\u001f\u007f]/g, ' ').replace(/\s+/g, ' ').trim()).slice(0, 24).join('').trim();   // a name for the car the player builds: anything at all, up to twenty-four characters
function drawPlate(g, text) {
  g.fillStyle = '#f6f6f2'; g.fillRect(0, 0, 256, 128); g.strokeStyle = '#1b3a6b'; g.lineWidth = 5; g.strokeRect(5, 5, 246, 118);
  g.fillStyle = '#c9d8ea'; g.beginPath(); g.moveTo(8, 96); g.lineTo(70, 52); g.lineTo(104, 76); g.lineTo(142, 40); g.lineTo(190, 80); g.lineTo(248, 60); g.lineTo(248, 120); g.lineTo(8, 120); g.fill();
  g.fillStyle = '#1b3a6b'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.font = 'bold 60px system-ui,sans-serif'; g.fillText(text, 128, 70, 226); g.font = 'bold 15px system-ui,sans-serif'; g.fillText('WASHINGTON', 128, 19); g.font = '12px system-ui,sans-serif'; g.fillText('EVERGREEN STATE', 128, 112);
}
let hero = null;
function paintLike(m, R) {       // a paint material in a ride's color and finish
  const f = FINISHES[R.finish] || FINISHES.gloss; m.color.copy(C(R.color)); m.metalness = f.metalness; m.roughness = f.roughness; m.clearcoat = f.clearcoat; m.clearcoatRoughness = f.clearcoatRoughness;
}
function buildCar(R, show) {     // a whole car for a ride: the one being driven, or (show) one standing in the garage
  const cg = carGeometry(R.car, 2), s = cg.spec, S = cg.S, hw = s.W / 2, cb = s.cabin, own = { geo: [], mat: [] }, K = R.kit || {};
  const oy = cb[3][1] - 1.0 + (s.sit || 0), oz = S.zg1 - 0.85;   // where this cabin sits compared with the sedan the interior was laid out for
  const root = new THREE.Group(), body = new THREE.Group(); root.add(body);
  const keep = m => { own.mat.push(m); return m; }, mine = g => { own.geo.push(g); return g; };
  const paintMat = keep(new THREE.MeshPhysicalMaterial({ envMapIntensity: 1.35 })); paintLike(paintMat, R);
  const add = (g, m, cast = true, parent = body) => { const o = new THREE.Mesh(g, m); o.castShadow = cast; o.receiveShadow = true; parent.add(o); return o; };
  add(cg.paint, paintMat); add(cg.detail, carDetailMat);
  const glassMat = keep(new THREE.MeshPhysicalMaterial({ color: C(0x1c262e), metalness: 0.9, roughness: 0.05, transparent: true, opacity: 0.74, envMapIntensity: 1.5, depthWrite: false }));
  const glass = add(cg.glass, glassMat, false); glass.renderOrder = 6;
  const ao = new THREE.Mesh(mine(carAOGeo(cg)), carAOMat); ao.renderOrder = 2; root.add(ao);
  // exterior trim: handles, wipers, fog lamps, grille bars, aerial, exhaust, boot seam and badge
  const hd = new PB(), dk = col(0x17181a), chrome = col(0xc9ccd0), gw = 2 * (cg.hl.x - cg.hl.w / 2) - 0.07;
  for (const [x, y, z] of cg.handles) for (const sx of [-1, 1]) hd.box(sx * (x + 0.006), y, z, 0.022, 0.03, 0.16, 0, chrome);
  for (const sx of [-1, 1]) { hd.box(sx * 0.4, S.topY(S.zg1 - 0.05, 0.4) + 0.022, S.zg1 - 0.05, 0.52, 0.018, 0.025, sx * 0.1, dk); hd.box(sx * (cg.hl.x + 0.02), cg.plateF.y + 0.05, cg.zF + 0.002, 0.16, 0.05, 0.03, 0, col(0xdfe3e6)); }
  hd.box(0, Math.max(cb[1][1], cb[2][1]) + 0.062, (cb[1][0] + cb[2][0]) / 2 - 0.25, 0.05, 0.07, 0.2, 0, dk); for (let k = 0; k < 4; k++) hd.box(0, cg.hl.y - 0.03 + k * 0.02, cg.zF + 0.004, gw, 0.006, 0.012, 0, chrome);
  hd.add(G.cyl, mtx(-0.5, S.yB(cg.zR) - 0.035, cg.zR + 0.075, 0, 0.032, 0.17, 0.032, Math.PI / 2), col(0x7d8085));
  hd.box(0, cg.tl.y + cg.tl.h / 2 + 0.045, cg.zR - 0.001, 2 * cg.tl.x + cg.tl.w - 0.06, 0.007, 0.012, 0, dk); hd.box(0, cg.plateR.y + 0.205, cg.zR - 0.004, 0.09, 0.03, 0.012, 0, chrome);
  add(mine(hd.geom()), carDetailMat);
  // interior: floor, door trims, dash, console, seats, bulkheads, mirror
  const it = new PB(), i1 = col(0x24262a), i2 = col(0x3a3d42), seat = col(0x4a4038), fy = S.yB(0) + 0.09, zA = cg.zc1 - 0.02, zB = cg.zc0 + 0.34, top = 0.97 + oy, fA = Math.max(zA - 0.2, s.bot[1][0]), fB = Math.min(zB + 0.1, s.bot[2][0]);
  it.box(0, fy, (fA + fB) / 2, s.W - 0.28, 0.08, fB - fA, 0, i1); for (const sx of [-1, 1]) it.box(sx * (hw - 0.13), (fy + top) / 2, (zA + zB) / 2, 0.07, top - fy, zB - zA, 0, i2);
  it.box(0, 0.72 + oy, 0.92 + oz, s.W - 0.3, 0.48, 0.1, 0, i1); it.box(0, 0.9 + oy, 0.68 + oz, s.W - 0.32, 0.16, 0.42, 0, i1, -0.1); it.box(-0.37, 0.985 + oy, 0.6 + oz, 0.36, 0.09, 0.22, 0, i2, -0.25);
  it.box(0, 0.52 + oy, 0.05 + oz, 0.22, 0.3, 1.1, 0, i2);
  for (const sx of [-0.37, 0.37]) { it.box(sx, 0.52 + oy, -0.05 + oz, 0.5, 0.14, 0.52, 0, seat); it.box(sx, 0.86 + oy, -0.32 + oz, 0.48, 0.62, 0.13, 0, seat, -0.2); it.box(sx, 1.2 + oy, -0.39 + oz, 0.26, 0.2, 0.1, 0, seat, -0.2); }
  if (cg.zc1 < -1.4 + oz) {                         // room for a back seat, with a shelf or load cover behind it
    it.box(0, 0.52 + oy, -0.98 + oz, s.W - 0.42, 0.14, 0.5, 0, seat); it.box(0, 0.84 + oy, -1.24 + oz, s.W - 0.42, 0.56, 0.13, 0, seat, -0.25);
    const z0 = cg.zc1 + 0.02, z1 = -1.3 + oz; if (z1 - z0 > 0.1) it.box(0, 0.98 + oy, (z0 + z1) / 2, s.W - 0.34, 0.06, z1 - z0, 0, i1);
  }
  const ry = cb[2][1] - 0.08, rz = cb[2][0] + (cb[3][0] - cb[2][0]) * 0.08 / (cb[2][1] - cb[3][1]) + 0.01;
  it.box(0, ry, rz, 0.17, 0.05, 0.03, 0, dk); it.box(0, 0.66 + oy, cg.zc1 + 0.06, s.W - 0.3, 0.7, 0.08, 0, i1); it.box(0, 0.62 + oy, cg.zc0 - 0.02, s.W - 0.3, 0.66, 0.06, 0, i1);
  it.add(G.cyl, mtx(-0.37, 0.93 + oy, 0.62 + oz, 0, 0.022, 0.32, 0.022, Math.PI / 2 - 0.44), i2);
  const trimMat = keep(std({ vertexColors: true, roughness: 0.9 })); add(mine(it.geom()), trimMat, false); add(cg.inner, trimMat, false);
  const swPivot = new THREE.Group(); swPivot.position.set(-0.37, 0.96 + oy, 0.47 + oz); swPivot.rotation.x = 0.44; body.add(swPivot);
  const swGeo = new PB(); swGeo.add(new THREE.TorusGeometry(0.175, 0.019, 8, 22).toNonIndexed(), new THREE.Matrix4(), i1); swGeo.box(0, 0, 0, 0.34, 0.035, 0.02, 0, i2); swGeo.box(0, -0.085, 0, 0.035, 0.17, 0.02, 0, i2); swGeo.add(G.cyl, mtx(0, 0, 0, 0, 0.05, 0.03, 0.05, Math.PI / 2), i2);
  const sw = add(mine(swGeo.geom()), keep(std({ vertexColors: true, roughness: 0.7 })), false, swPivot);
  // number plates and the instrument cluster
  const pc = mkCanvas(256, 128), pg = pc.getContext('2d'); drawPlate(pg, R.plate); const plateTex = texFrom(pc);
  const plq = new QB(); plq.sign(0, cg.plateR.y, cg.zR, 180, 0.31, 0.155, [0, 0, 1, 1], 0.012); plq.sign(0, cg.plateF.y, cg.zF, 0, 0.31, 0.155, [0, 0, 1, 1], 0.012);
  add(mine(plq.geom()), keep(std({ map: plateTex, roughness: 0.5 })), false);
  const cc = mkCanvas(256, 96), cgx = cc.getContext('2d'), clusterTex = texFrom(cc); const clq = new QB(); clq.sign(-0.37, 0.99 + oy, 0.66 + oz, 180, 0.3, 0.1125, [0, 0, 1, 1]);
  add(mine(clq.geom()), keep(new THREE.MeshBasicMaterial({ map: clusterTex, toneMapped: false })), false);
  // lights
  const hlMat = keep(std({ color: 0xffffff, emissive: 0xfff1d0, emissiveIntensity: 0, roughness: 0.2 })), tlMat = keep(std({ color: 0x8c1010, emissive: 0xff1616, emissiveIntensity: 0, roughness: 0.3 })), rvMat = keep(std({ color: 0xe8e8e8, emissive: 0xffffff, emissiveIntensity: 0, roughness: 0.3 }));
  const lg = (w, h, d) => mine(new THREE.BoxGeometry(w, h, d));
  const H = cg.hl, T = cg.tl;
  for (const sx of [-1, 1]) { const a = add(lg(H.w - 0.08, H.h, 0.03), hlMat, false); a.position.set(sx * (H.x - 0.04), H.y, cg.zF + 0.002); const b = add(lg(T.w - 0.09, T.h, 0.03), tlMat, false); b.position.set(sx * (T.x + 0.045), T.y, cg.zR - 0.002); const c = add(lg(0.08, T.h, 0.03), rvMat, false); c.position.set(sx * (T.x - T.w / 2 + 0.04), T.y, cg.zR - 0.002); }
  const spot = show ? null : new THREE.SpotLight(0xfff0d6, 0, 70, 0.62, 0.55, 1.4); if (spot) { spot.position.set(0, 0.8, cg.zF); spot.target.position.set(0, -0.6, cg.zF + 24); root.add(spot); root.add(spot.target); }   // a car on show lights nothing but itself
  const beam = show ? null : new THREE.Mesh(mine(new THREE.PlaneGeometry(11, 30).rotateX(Math.PI / 2)), keep(new THREE.MeshBasicMaterial({ side: THREE.DoubleSide, map: (() => { const c = mkCanvas(128, 256), g = c.getContext('2d'); g.save(); g.translate(64, 256); g.scale(1, 3.9); const gr = g.createRadialGradient(0, 0, 2, 0, 0, 62); gr.addColorStop(0, 'rgba(255,244,220,0.5)'); gr.addColorStop(0.45, 'rgba(255,244,220,0.2)'); gr.addColorStop(1, 'rgba(255,244,220,0)'); g.fillStyle = gr; g.fillRect(-64, -66, 128, 66); g.restore(); return new THREE.CanvasTexture(c); })(), transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, fog: false })));
  if (beam) { beam.position.set(0, 0.2, cg.zF + 15); beam.visible = false; beam.renderOrder = 4; root.add(beam); }
  // wheels
  const ww = s.ww || 0.235, wg = mine((() => { const pb = new PB(), r = s.wr, cy = taper(1, 1, 22), dark = K.rims !== undefined; pb.add(cy, mtx(0, 0, 0, 0, r, ww, r, 0, Math.PI / 2), col(0x121212)); pb.add(cy, mtx(0, 0, 0, 0, r * 0.64, ww + 0.011, r * 0.64, 0, Math.PI / 2), col(dark ? K.rims : 0xc6cacf)); for (let k = 0; k < 5; k++) { const a = k * Math.PI * 2 / 5; pb.box(0, Math.cos(a) * r * 0.36, Math.sin(a) * r * 0.36, ww + 0.017, r * 0.52, 0.045, 0, col(dark ? 0x5a5e65 : 0x2b2d31), a); } pb.add(cy, mtx(0, 0, 0, 0, r * 0.16, ww + 0.025, r * 0.16, 0, Math.PI / 2), col(0x9da2a8)); return pb.geom(); })());
  const wheels = cg.wheels.map(([x, z]) => { const piv = new THREE.Group(); piv.position.set(x, s.wr, z); root.add(piv); const m = add(wg, carDetailMat, true, piv); return { piv, m, front: z > 0 }; });
  // extras some cars carry: a roof in a second color, stripes, a spoiler, a rack and what rides on it, a bull bar and roof lamps, a spare, a snorkel
  const kp = new PB(), pp = new PB(), white = col(0xffffff), steel = col(0x9aa0a6), zr0 = cb[1][0], zr1 = cb[2][0];
  const { roofAt, roofY } = carRoof(cg);   // the roof skin as the cabin loft draws it (46_police.js)
  let roofMat = null, stripeMat = null; const stp = new PB();
  if (K.roof !== undefined) { roofMat = keep(new THREE.MeshPhysicalMaterial({ envMapIntensity: 1.35 })); paintLike(roofMat, { color: K.roof, finish: 'gloss' }); add(cg.roof, roofMat, false); }
  if (K.stripes !== undefined) {   // a pair of stripes over the hood, the roof and the tail
    const sc = white, up = [0, 1, 0], run = (z0, z1, yf) => {
      if (z1 - z0 < 0.12) return; const n = Math.ceil((z1 - z0) / 0.07);
      for (const sx of [-1, 1]) for (let i = 0; i < n; i++) { const za = z0 + (z1 - z0) * i / n, zb = z0 + (z1 - z0) * (i + 1) / n, xa = sx * 0.045, xb = sx * 0.21, A = [xa, yf(za, xa) + 0.005, za], B = [xb, yf(za, xb) + 0.005, za], Cc = [xb, yf(zb, xb) + 0.005, zb], D = [xa, yf(zb, xa) + 0.005, zb]; pbTri(stp, A, B, Cc, up, up, up, sc); pbTri(stp, A, Cc, D, up, up, up, sc); }
    };
    run(S.zg1 + 0.08, cg.zF - 0.04, S.topY); run(cg.zR + 0.04, S.zg0 - 0.05, S.topY); run(zr0 + 0.03, zr1 - 0.03, roofY);
    if (stp.p.length) { stripeMat = keep(std({ color: K.stripes, roughness: 0.45, metalness: 0.3 })); add(mine(stp.geom()), stripeMat, false); }   // a material of their own, so their color can change without a new car
  }
  if (K.wing) {
    const zt = cg.zR + (K.wing > 1 ? 0.32 : 0.09), yt = S.topY(zt, 0), w = 2 * S.W(zt) - 0.14;
    if (K.wing > 1) { for (const sx of [-1, 1]) { kp.box(sx * 0.5, yt + 0.1, zt, 0.035, 0.26, 0.14, 0, dk); kp.box(sx * (w / 2 + 0.012), yt + 0.25, zt - 0.03, 0.025, 0.14, 0.38, 0, dk); } pp.box(0, yt + 0.245, zt - 0.03, w, 0.03, 0.32, 0, white, 0.1); }
    else pp.box(0, yt + 0.03, zt, w - 0.12, 0.045, 0.17, 0, white, 0.3);
  }
  if (K.splitter) kp.box(0, S.yB(cg.zF) + 0.02, cg.zF - 0.04, 2 * S.W(cg.zF - 0.2) - 0.06, 0.03, 0.22, 0, dk);
  if (K.rack) {
    const za = zr0 + 0.14, zb = zr1 - 0.12, zm = (za + zb) / 2, len = zb - za, hx = Math.min(roofAt(za).xe, roofAt(zb).xe) - 0.07, yr = Math.max(roofY(za, hx), roofY(zm, hx), roofY(zb, hx)) + 0.06, ry = yr + 0.045;
    for (const sx of [-1, 1]) { kp.box(sx * hx, yr, zm, 0.035, 0.03, len, 0, dk); for (const f of [0.04, 0.5, 0.96]) kp.box(sx * hx, yr - 0.035, za + len * f, 0.03, 0.06, 0.08, 0, dk); }
    for (const f of [0.2, 0.8]) kp.box(0, yr + 0.028, za + len * f, 2 * hx + 0.1, 0.026, 0.055, 0, steel);
    if (K.load === 'box') { const L = Math.min(1.75, len * 0.92), c1 = col(0x202226); kp.box(0, ry + 0.14, zm - 0.04, 0.8, 0.26, L, 0, c1); kp.box(0, ry + 0.29, zm - 0.07, 0.66, 0.06, L - 0.24, 0, c1); kp.box(0, ry + 0.13, zm + L / 2 - 0.02, 0.74, 0.17, 0.3, 0, c1, 0.45); kp.box(0, ry + 0.2, zm - 0.04, 0.812, 0.012, L - 0.06, 0, steel); }
    if (K.load === 'board') { const c1 = col(0xf4efe2), zc = zm - 0.1; kp.box(0, ry + 0.045, zc, 0.52, 0.065, 1.25, 0, c1); kp.box(0, ry + 0.065, zc + 0.82, 0.38, 0.055, 0.5, 0, c1, -0.1); kp.box(0, ry + 0.045, zc - 0.8, 0.4, 0.06, 0.42, 0, c1); kp.box(0, ry + 0.082, zc, 0.09, 0.012, 1.9, 0, col(0xff5fa8)); kp.box(0, ry + 0.12, zc - 0.86, 0.02, 0.1, 0.16, 0, dk); }
    if (K.load === 'kayak') { const c1 = col(0xd8321e), zc = zm + 0.4; kp.box(0, ry + 0.15, zc, 0.56, 0.28, 1.5, 0, c1); for (const sg of [-1, 1]) { kp.box(0, ry + 0.16, zc + sg * 1.1, 0.4, 0.22, 0.75, 0, c1); kp.box(0, ry + 0.18, zc + sg * 1.62, 0.22, 0.15, 0.36, 0, c1); } kp.box(0, ry + 0.295, zc, 0.36, 0.02, 0.7, 0, dk); }
  }
  if (K.bars) {                    // a bull bar round the plate, and four lamps on the roof that come on with the headlights
    const zb = cg.zF + 0.1, y0 = S.yB(cg.zF) + 0.03, yh = cg.hl.y + 0.15, wf = S.W(cg.zF - 0.15) - 0.05;
    for (const sx of [-1, 1]) { kp.box(sx * (0.2 + (wf - 0.2) / 2), y0 + 0.07, zb - 0.03, wf - 0.2, 0.13, 0.11, 0, dk); kp.box(sx * 0.37, (y0 + yh) / 2 + 0.03, zb, 0.05, yh - y0 - 0.02, 0.05, 0, dk); }
    kp.box(0, yh, zb, 0.79, 0.05, 0.05, 0, dk); kp.box(0, (y0 + yh) / 2 + 0.075, zb, 0.74, 0.035, 0.04, 0, dk);
    const zl = zr1 - 0.2, yl = roofY(zl, 0.4) + 0.05; kp.box(0, yl, zl, 1.12, 0.03, 0.06, 0, dk); for (const sx of [-1, 1]) kp.box(sx * 0.5, yl - 0.03, zl, 0.04, 0.05, 0.05, 0, dk);
    for (const x of [-0.39, -0.13, 0.13, 0.39]) { kp.box(x, yl + 0.075, zl - 0.005, 0.21, 0.12, 0.08, 0, dk); const f = add(lg(0.16, 0.085, 0.02), hlMat, false); f.position.set(x, yl + 0.075, zl + 0.04); }
  }
  if (K.spare) { const ys = Math.max(cg.plateR.y + 0.205 + s.wr, S.yB(cg.zR) + s.wr + 0.1), sp = add(wg, carDetailMat); sp.rotation.y = Math.PI / 2; sp.position.set(0.1, ys, cg.zR - ww / 2 - 0.035); kp.box(0.1, ys, cg.zR - 0.02, 0.22, 0.22, 0.06, 0, dk); }
  if (K.snorkel) { const dz = cb[2][0] - cb[3][0], dy = cb[2][1] - cb[3][1], x = S.W(S.zg1) - 0.03; kp.box(x, cb[3][1] + dy / 2 + 0.06, S.zg1 + dz / 2 + 0.03, 0.07, Math.hypot(dz, dy) + 0.1, 0.07, 0, dk, Math.atan2(dz, dy)); kp.box(x, cb[2][1] + 0.1, cb[2][0] + 0.05, 0.09, 0.11, 0.14, 0, dk); kp.box(x - 0.02, cb[3][1], S.zg1 + 0.22, 0.05, 0.07, 0.4, 0, dk); }
  if (kp.p.length) add(mine(kp.geom()), carDetailMat); if (pp.p.length) add(mine(pp.geom()), paintMat);
  const cop = K.cop ? copDress(body, cg, root) : null;   // police dress: white doors and roof, a push bar and a light bar (46_police.js); its lamps are worked by whoever is using it
  const me = { root, body, wheels, sw, beam, cop, paintMat, roofMat, stripeMat, tlMat, rvMat, cgx, clusterTex, plateTex, plateG: pg, plateText: R.plate, spec: s, cg, tune: tuneOf(R), tailBase: 0, own,
    hb: { w: hw - 0.07, l: (cg.zF - cg.zR) / 2 - 0.13 }, base: s.axF - s.axR, eye: { x: -0.37, y: 1.235 + oy, z: -0.16 + oz }, chase: { d: 7.4 + (cg.zF - cg.zR - 4.6) * 0.9, h: 2.75 + oy * 0.8 } };
  me.lights = n => { hlMat.emissiveIntensity = n > 0 ? 4.5 : 0.0; me.tailBase = n > 0 ? 0.9 : 0; if (show) { tlMat.emissiveIntensity = me.tailBase; return; } spot.intensity = n >= 1 ? 2.6 : n > 0 ? 1.1 : 0; beam.visible = n > 0; beam.material.opacity = n >= 1 ? 1 : 0.3; };
  if (show) me.lights(0); else { me.hook = t => me.lights(MODE === 'garage' ? 1 : NIGHT.sleep ? 0 : t.night); NIGHT.hooks.push(me.hook); me.lights(TOD.night); }
  return me;
}
function dropHero(h) {           // take a car out of the world and free what only it used
  if (h.root.parent) h.root.parent.remove(h.root); const i = NIGHT.hooks.indexOf(h.hook); if (i >= 0) NIGHT.hooks.splice(i, 1);
  for (const g of h.own.geo) g.dispose(); for (const m of h.own.mat) { if (m.map) m.map.dispose(); m.dispose(); } h.clusterTex.dispose();
}
const kitShape = k => { const o = Object.assign({}, k || {}); if (o.roof !== undefined) o.roof = 1; if (o.stripes !== undefined) o.stripes = 1; return JSON.stringify(o); };   // the extras without their colors: when only a color differs the car need not be rebuilt
function tintKit(m, K) { if (m.roofMat && K.roof !== undefined) paintLike(m.roofMat, { color: K.roof, finish: 'gloss' }); if (m.stripeMat && K.stripes !== undefined) m.stripeMat.color.copy(C(K.stripes)); }
function setRide(o) {            // change the car: its body or extras (a new car is built), or just its paint, finish or plate
  if (o.engine !== undefined && !ENGINES[o.engine]) o.engine = null;   // (null: the one the body comes with)
  const swap = !hero || hero.dressed || (o.car && o.car !== RIDE.car) || (o.kit !== undefined && kitShape(o.kit) !== kitShape(RIDE.kit)); Object.assign(RIDE, o); if (!RIDE.kit) RIDE.kit = {}; RIDE.plate = plateText(RIDE.plate) || 'KRK 2026';
  if (swap) { const parent = hero ? hero.root.parent : world, old = hero, pos = old ? old.root.position.clone() : null, rot = old ? old.root.rotation.y : 0; hero = buildCar(RIDE); if (old) { hero.root.position.copy(pos); hero.root.rotation.y = rot; dropHero(old); } (parent || world).add(hero.root); HUD_CLUSTER = -1; }
  else {
    hero.tune = tuneOf(RIDE); paintLike(hero.paintMat, RIDE); tintKit(hero, RIDE.kit); if (hero.plateText !== RIDE.plate) { hero.plateText = RIDE.plate; drawPlate(hero.plateG, RIDE.plate); hero.plateTex.needsUpdate = true; }
  }
}
function heroDress(R) {          // the car in play built to another spec for a while (the police car of a Manhunt), or, with nothing, back to the player's own. RIDE is not touched
  if (!hero || (!R && !hero.dressed)) return; const old = hero, parent = old.root.parent, pos = old.root.position.clone(), rot = old.root.rotation.y;
  hero = buildCar(R || RIDE); hero.dressed = !!R; hero.root.position.copy(pos); hero.root.rotation.y = rot; dropHero(old); (parent || world).add(hero.root); HUD_CLUSTER = -1;
}
function copRide() {             // the player's own car as a police car: the same body, wheels and plate in black, with the dress in place of whatever it carried on its roof
  const K = RIDE.kit || {}, kit = { cop: 1 }; for (const k of ['rims', 'spare', 'snorkel', 'splitter', 'wing']) if (K[k] !== undefined) kit[k] = K[k];
  return { id: RIDE.id, car: RIDE.car, color: COP_BLACK, finish: 'gloss', plate: RIDE.plate, kit };
}
let HUD_CLUSTER = -1;            // last speed drawn on the dash, reset when the car is swapped
// (the first car is built in 74_towns.js, once there is a town to stand it in)

// ----------------------------------------------------------------------------- collisions
// OGRID (the town's posts, trees and other fixed things, in 6 m squares) and EDGE (how far the car may go) are the town's: 55_towncoll.js
// The car as round things meet it. Something fixed and narrow (a post, a sign, a tree) meets a box with rounded corners, which is what a car is: flat across the nose
// and tail, so that a trunk met square stops it dead and one met off to a side swings it round, where a rounder shape let it glance by with a corner of the body
// passing through the trunk. The core of that is the box drawn in by RC all round, the skin RC thick. Another car (in the traffic or parked) and a person meet it
// as a rod along its middle with a skin as thick as the car is wide: round ends, which let it work its way out from among other cars.
// coreDist: how far o's middle is from the core of the car standing at x, z (heading sines s, c); the nearest point of the core is left in COREX, COREZ and the
// thickness of the skin over it in SKIN.
const RC = 0.3; let COREX = 0, COREZ = 0, SKIN = 0;
function coreDist(o, x, z, s, c) {
  const dx = o.x - x, dz = o.z - z, l = hero.hb.l, w = hero.hb.w;
  if (o.pk || o.car || o.ped || o.rod) { const L = 0.62 * l, t = clamp(dx * s + dz * c, -L, L); COREX = x + s * t; COREZ = z + c * t; SKIN = w; }
  else { const t = clamp(dx * s + dz * c, RC - l, l - RC), u = clamp(dx * c - dz * s, RC - w, w - RC); COREX = x + s * t + c * u; COREZ = z + c * t - s * u; SKIN = RC; }
  return Math.hypot(o.x - COREX, o.z - COREZ);
}
let HIT = null, HITX = 0, HITZ = 0;   // the thing the last test ran into, if it was a thing (a car, a person, a post, a parked car), and the middle of the part of the car that met it
function carBlocked(x, z, h, soft) { // -> '' | 'curb' | 'edge' | 'hit' | 'dyn' | 'ped'. soft: only what cannot be touched at all is looked for (walls, the edge of the map, people); round things such as posts and cars are let be (mayGo)
  const s = Math.sin(h), c = Math.cos(h); HIT = null;
  const w = hero.hb.w, l = hero.hb.l;
  for (const [lx, lz] of [[w, l], [-w, l], [w, -l], [-w, -l], [0, l + 0.12], [0, -l - 0.12], [w + 0.04, 0], [-w - 0.04, 0]]) { const wx = x + c * lx + s * lz, wz = z - s * lx + c * lz; if (wx < EDGE[0] || wx > EDGE[2] || wz < EDGE[1] || wz > EDGE[3]) return 'edge'; if (!onGroundS(wx, wz)) return 'curb'; }   // ('curb': a wall or the water's edge. The curbs themselves the car drives over)
  // round things (posts, trees, parked cars, the cars of the traffic, people): by its core and skin (coreDist)
  const i0 = Math.floor((x - l - 3) / 6), i1 = Math.floor((x + l + 3) / 6), k0 = Math.floor((z - l - 3) / 6), k1 = Math.floor((z + l + 3) / 6);
  if (!soft) for (let i = i0; i <= i1; i++) for (let k = k0; k <= k1; k++) { const g = OGRID.get(i + ',' + k); if (g) for (const o of g) if (coreDist(o, x, z, s, c) < o.r + SKIN + 0.06) { HIT = o; HITX = COREX; HITZ = COREZ; return 'hit'; } }
  for (const o of DYN) { if (soft && !o.ped) continue; if (coreDist(o, x, z, s, c) < o.r + SKIN + 0.06) { HIT = o; HITX = COREX; HITZ = COREZ; return o.ped ? 'ped' : 'dyn'; } }
  return '';
}
// How near the car (its core and skin: carBlocked) would be, at x, z, h, to the round things about (posts, trees, parked cars, the cars of the traffic): the smallest gap, less than
// nothing if they would be in one another. (carBlocked calls it a hit a little before they touch: a gap under 6 cm.) The nearest of them is left in GAP, with the point of the car's core it is nearest to.
const GAP = { o: null, x: 0, z: 0 };
function roundGap(x, z, h) {
  const s = Math.sin(h), c = Math.cos(h), l = hero.hb.l, i0 = Math.floor((x - l - 3) / 6), i1 = Math.floor((x + l + 3) / 6), k0 = Math.floor((z - l - 3) / 6), k1 = Math.floor((z + l + 3) / 6); let g = 9; GAP.o = null;
  for (let i = i0; i <= i1; i++) for (let k = k0; k <= k1; k++) { const q = OGRID.get(i + ',' + k); if (q) for (const o of q) { const d = coreDist(o, x, z, s, c) - o.r - SKIN; if (d < g) { g = d; GAP.o = o; GAP.x = COREX; GAP.z = COREZ; } } }
  for (const o of DYN) if (!o.ped) { const d = coreDist(o, x, z, s, c) - o.r - SKIN; if (d < g) { g = d; GAP.o = o; GAP.x = COREX; GAP.z = COREZ; } }
  return g;
}
// May the car, in a crash or up against something, be moved to x, z, h? Yes if nothing is in its way there. And yes if all that is in its way is something round that
// it would only be touching, not in: a car standing against another can pull away along it, and one sliding down the side of another goes on sliding. If things have
// been shoved into one another it may still move, so long as that takes it no deeper. (Without this a car that was merely touching another could not move at all
// until it had gathered speed enough to be thrown clear.)
function mayGo(c, x, z, h) {
  if (!carBlocked(x, z, h)) return true; if (carBlocked(x, z, h, true)) return false;
  const g = roundGap(x, z, h); return g >= 0 || g >= roundGap(c.x, c.z, c.h);
}
// The car has run into something, and what is left of its speed runs along the thing, or should. It goes on that way if it can. If it cannot (the sums have put the
// thing a little wrong, or it is a corner, or a slanting wall, whose edge is a row of small steps), the way it is going is turned away from the thing a little at a
// time until a way is open, and it slides that way, with what the turning costs it scrubbed off. -> false if no way is open: it is hard against the thing
const SLIDE_A = [0.1, 0.2, 0.35, 0.55, 0.8, 1.1];
function slideOn(c, ux, uz, dt) {
  const sh = Math.sin(c.h), ch = Math.cos(c.h), vx = sh * c.v + ch * c.kl, vz = ch * c.v - sh * c.kl;
  if (mayGo(c, c.x + vx * dt, c.z + vz * dt, c.h)) { c.x += vx * dt; c.z += vz * dt; return true; }
  if (vx * vx + vz * vz < 0.0025) return false;
  const sg = vx * uz - vz * ux >= 0 ? 1 : -1;
  for (const sd of [sg, -sg]) for (const a of SLIDE_A) {
    const cs = Math.cos(a), sn = Math.sin(a) * sd, wx = (vx * cs - vz * sn) * cs, wz = (vx * sn + vz * cs) * cs;
    if (mayGo(c, c.x + wx * dt, c.z + wz * dt, c.h)) { c.x += wx * dt; c.z += wz * dt; c.v = wx * sh + wz * ch; c.kl = clamp(wx * ch - wz * sh, -10, 10); return true; }
  }
  return false;
}
let onBump = null, onEdge = null, onPed = null, onStrike = null, onCurb = null, onSkid = null, onFell = null;   // onFell(thing): the player's car has knocked down a lamp, a sign, a bin or a tree   // onStrike(speed, car): the car drove into one of the cars in the traffic
let onRammed = null, onCrash = null;   // onRammed(car): one of the cars in the traffic drove into the player's car. onCrash(kind, power, dist, x, z, vx, vz): something has crashed, to be heard and seen (80_hud.js)

// ----------------------------------------------------------------------------- crashes
// For the length of a blow, whatever is in it is a flat rigid body: where its middle is (x, z), how fast it is going (vx, vz), how fast it is turning (w: clockwise seen
// from above, as a heading grows), how heavy it is (m) and how unwilling to be turned (I). crashSolve() works out the blow between two of them that meet at a point
// (or between one and something that does not move: B null) and leaves both going as they would after it: they part along the line of the blow at a fraction of the
// speed they met at (cars crumple, so the harder the blow the smaller the fraction), and where they scrape past each other the rubbing drags at both. A blow off to
// one side of a body's middle also turns it. -> how hard the blow was (0: they were not closing at more than vmin)
function crashSolve(A, B, px, pz, nx, nz, mu, vmin, soft, cc) {   // cc: car into car (further down)   // (nx, nz): the line of the blow, from B toward A. soft: closing more slowly than this the car is leaning on the thing, not hitting it: no bounce, and nothing to keep it from sliding along
  const ax = pz - A.z, az = -(px - A.x);           // a point of a turning body goes w times this way (heading grows clockwise: north turns toward east)
  let vx = A.vx + A.w * ax, vz = A.vz + A.w * az, bx = 0, bz = 0, imB = 0, iiB = 0;
  if (B) { bx = pz - B.z; bz = -(px - B.x); vx -= B.vx + B.w * bx; vz -= B.vz + B.w * bz; imB = 1 / B.m; iiB = 1 / B.I; }
  const vn = vx * nx + vz * nz; crashSolve.vn = vn; if (vn > -(vmin || 0) || vn >= 0) return 0;
  let e = cc ? 0.16 + 0.34 * Math.exp(vn / 7) : 0.1 + 0.3 * Math.exp(vn / 5); if (soft && vn > -soft) { e = 0; mu = 0; }
  // (Car into car, the cars come apart a little livelier, and a blow off to one side of a car swings it round harder: the way it goes in the games people like to
  // crash in, where both cars are thrown about. The momentum the two have between them is the same either way.)
  const iA = cc ? 1.7 / A.I : 1 / A.I, iB = cc ? 1.7 * iiB : iiB;
  const an = ax * nx + az * nz, bn = bx * nx + bz * nz, j = -(1 + e) * vn / (1 / A.m + imB + an * an * iA + bn * bn * iB);
  const tx = -nz, tz = nx, vt = vx * tx + vz * tz, at = ax * tx + az * tz, bt = bx * tx + bz * tz, jt = clamp(-vt / (1 / A.m + imB + at * at * iA + bt * bt * iB), -mu * j, mu * j);
  const Jx = j * nx + jt * tx, Jz = j * nz + jt * tz;
  A.vx += Jx / A.m; A.vz += Jz / A.m; A.w += (ax * Jx + az * Jz) * iA;
  if (B) { B.vx -= Jx / B.m; B.vz -= Jz / B.m; B.w -= (bx * Jx + bz * Jz) * iB; }
  return j;
}
const GYR = 2.2;                 // a car's weight, for turning it, sits about a meter and a half from its middle (I = m * GYR)
function heroBody(x = P.x, z = P.z) { const s = Math.sin(P.h), c = Math.cos(P.h), m = hero.tune.kg || 1500; return { x, z, vx: s * P.v + c * P.kl, vz: c * P.v - s * P.kl, w: P.kw, m, I: m * GYR }; }
function heroTake(b) {           // the player's car after a blow: how fast it now goes along itself and across, how it spins, and what that does to the body on its springs and to the picture
  const s = Math.sin(P.h), c = Math.cos(P.h), v1 = b.vx * s + b.vz * c, l1 = b.vx * c - b.vz * s, dv = v1 - P.v, dl = l1 - P.kl, k = Math.hypot(dv, dl);
  P.v = v1; P.kl = clamp(l1, -10, 10); P.kw = clamp(b.w, -3.4, 3.4);
  P.svp += clamp(-dv * 0.34, -2.8, 2.8); P.svr += clamp(dl * 0.36, -2.6, 2.6); P.svy += Math.min(0.9, k * 0.07); P.cjv += clamp(-dv * 0.16, -1.7, 1.7); P.bump = Math.min(1, P.bump + k / 5);
  return k;
}
function wallContact(x, z, h) {  // the car at this place is in a wall, the water or over the edge of the map: where it touches (the middle of the parts of it that do) and which way out is -> [x, z, nx, nz]
  const s = Math.sin(h), c = Math.cos(h), w = hero.hb.w, l = hero.hb.l; let sx = 0, sz = 0, n = 0, ux = 0, uz = 0, gx = 0, gz = 0;
  for (const [lx, lz] of [[w, l], [-w, l], [w, -l], [-w, -l], [0, l + 0.12], [0, -l - 0.12], [w + 0.04, 0], [-w - 0.04, 0]]) {
    const wx = x + c * lx + s * lz, wz = z - s * lx + c * lz;
    if (wx < EDGE[0]) ux += 1; else if (wx > EDGE[2]) ux -= 1; else if (wz < EDGE[1]) uz += 1; else if (wz > EDGE[3]) uz -= 1; else if (onGroundS(wx, wz)) continue;
    else { gx += groundS(wx + 0.3, wz) - groundS(wx - 0.3, wz); gz += groundS(wx, wz + 0.3) - groundS(wx, wz - 0.3); }   // (the way the ground rises across the wall there: out of it)
    sx += wx; sz += wz; n++;
  }
  if (!n) return [x + s * l, z + c * l, -s, -c]; const px = sx / n, pz = sz / n;
  if (!ux && !uz) { ux = gx; uz = gz; if (Math.hypot(ux, uz) < 12) { ux = uz = 0; for (let a = 0; a < 32; a++) { const dx = Math.cos(a * 0.19635), dz = Math.sin(a * 0.19635); for (const r of [0.35, 0.7, 1.05, 1.4]) if (onGroundS(px + dx * r, pz + dz * r)) { ux += dx; uz += dz; } } } }   // (too deep in to tell that way: toward the open ground round the point)
  let d = Math.hypot(ux, uz); if (d < 0.5) { ux = x - px; uz = z - pz; d = Math.hypot(ux, uz) || 1; }
  return [px, pz, ux / d, uz / d];
}
function pedGap(x, z, h, o) { const s = Math.sin(h), c = Math.cos(h), L = 0.62 * hero.hb.l, t = clamp((o.x - x) * s + (o.z - z) * c, -L, L); return Math.hypot(o.x - x - s * t, o.z - z - c * t); }   // how near someone is to the middle line of the car
// Hard against something with the wheels turned and the engine pulling (or, backing, pushing): the turned wheels drag that end of the car round, slowly, as they
// would. So a car nose-first against a wall can be worked round and away with the steering, not only by backing off. drive: 1 forward, -1 backing, 0 neither
function pivot(c, drive, dt) {
  if (!drive || Math.abs(c.v) > 1.5 || Math.abs(c.steer) < 0.02) return;
  const th = c.h + drive * clamp(c.steer / hero.tune.steer, -1, 1) * 0.7 * dt, s = Math.sin(th) * drive, k = Math.cos(th) * drive;
  for (const g of [0, 0.75, 1.5, 2.8]) { const d = g * dt; if (mayGo(c, c.x - s * d, c.z - k * d, th)) { c.x -= s * d; c.z -= k * d; c.h = th; return; } }   // (giving a little ground as it turns: the corner that is against the thing has to swing round it)
}
// Wedged: something hard against its nose and something else against its tail, so that it can go neither forward nor back, and cannot turn for want of room to
// give. A real car is worked out of that by inches. Here, while a pedal is held and it is getting nowhere, it is let slip sideways, slowly, toward whichever side
// has room, until it can move again. (Only when both ways are shut: nose-first against a wall with the way back open, it stays where it is until it is backed off.)
// And if there is no room on either side: shut in among parked cars, or between parked cars and a wall. A parked car at rest gives only to a blow, and a car shut
// in has no run to strike one with. So the parked cars it is touching (and any others left standing about after a crash) are knocked a little way off it, again
// and again, for as long as the pedal is held: it shoulders its way out. (shoulder)
function runClear(c, fx, fz, far) { let d = 0; while (d < far && mayGo(c, c.x + fx * (d + 0.1), c.z + fz * (d + 0.1), c.h)) d += 0.1; return d; }   // how far it could go in a straight line that way
function shoulder(c) {
  const s = Math.sin(c.h), k = Math.cos(c.h), l = hero.hb.l, cars = [], at = [], i0 = Math.floor((c.x - l - 3) / 6), i1 = Math.floor((c.x + l + 3) / 6), k0 = Math.floor((c.z - l - 3) / 6), k1 = Math.floor((c.z + l + 3) / 6);
  for (let i = i0; i <= i1; i++) for (let j = k0; j <= k1; j++) { const g = OGRID.get(i + ',' + j); if (g) for (const o of g) if (o.pk && !cars.includes(o.pk) && coreDist(o, c.x, c.z, s, k) < o.r + SKIN + 0.15) { cars.push(o.pk); at.push(o.x, o.z); } }
  for (let i = 0; i < cars.length; i++) cars[i] = TRAF.wake(cars[i]);                     // one still in its place is one that can be moved from now on (or null: too many are out of their places already)
  for (const o of DYN) { const car = o.car; if (!car || car.kn === 1 || car.kn === 3 || !(car.pk || car.kn) || cars.includes(car)) continue; if (coreDist(o, c.x, c.z, s, k) < o.r + SKIN + 0.15) { cars.push(car); at.push(o.x, o.z); } }   // and the ones already loose, or left where a crash put them (not a car that is being driven)
  let any = false;
  for (let i = 0; i < cars.length; i++) {
    const car = cars[i]; if (!car) continue; const o = { x: at[i * 2], z: at[i * 2 + 1], car }; coreDist(o, c.x, c.z, s, k);
    const d = Math.hypot(o.x - COREX, o.z - COREZ) || 1, ux = (o.x - COREX) / d, uz = (o.z - COREZ) / d, B = TRAF.body(car), rx = o.x - B.x, rz = o.z - B.z;
    B.vx = ux * 1.6; B.vz = uz * 1.6; B.w = clamp((rz * ux - rx * uz) * 0.7, -0.7, 0.7); TRAF.knock(car, B); any = true;   // off it, at a walking pace, turning as a car pushed at one end turns
  }
  if (any && onCrash) onCrash('car', 1.4, 0);
}
function unwedge(c, dt, slow) {   // slow: what it is against is a car with a driver, which may well move off by itself: it is given longer first
  if (c.pinN === c.stepN) return; c.pinN = c.stepN;   // (once a step, whoever asks)
  if (!c.pin || (c.x - c.pinX) * (c.x - c.pinX) + (c.z - c.pinZ) * (c.z - c.pinZ) > 1) { c.pin = 0; c.pinX = c.x; c.pinZ = c.z; c.pinB = false; c.pinK = 0; }
  c.pin += dt; if (c.pin < (slow ? 2.5 : 0.6)) return;
  const f0 = Math.sin(c.h), f1 = Math.cos(c.h);
  if ((c.pinT -= dt) <= 0) { c.pinT = 0.3; c.pinS = 0; c.pinB = runClear(c, f0, f1, 1) < 1 && runClear(c, -f0, -f1, 1) < 1; if (c.pinB) { const a = runClear(c, f1, -f0, 1.5), b = runClear(c, -f1, f0, 1.5); if (a > 0.05 || b > 0.05) c.pinS = a >= b ? 1 : -1; } }   // (looked into three times a second: shut in both ways? and if so which side, if either, has room)
  if (c.pinS) { const d = 0.7 * dt * c.pinS; if (mayGo(c, c.x + f1 * d, c.z - f0 * d, c.h)) { c.x += f1 * d; c.z -= f0 * d; } else c.pinT = 0; }
  else if (c.pinB && c.pin > 0.9 && (c.pinK -= dt) <= 0) { c.pinK = 0.35; shoulder(c); }
}
// The player's car could not go where it was about to: it has run into something. What it hit decides what happens next.
function crashInto(c, hit, nx, nz, nh, yaw, dt, dk, drive) {   // dk: the part of the turn to nh that the speed has been re-reckoned for (a slide: updatePlayer)
  let o = HIT; const speed = Math.hypot(c.v, c.kl), sh = Math.sin(c.h), ch = Math.cos(c.h), mvx = sh * c.v + ch * c.kl, mvz = ch * c.v - sh * c.kl;
  if (TEST.crashlog && TEST.crashlog-- > 0) console.log('CRASHLOG ' + hit + (o ? (o.car ? ' car#' + o.car.id + (o.car.pk ? ' (was parked)' : '') + ' kn ' + o.car.kn : o.pk ? ' parked' : o.ped ? ' ped kn ' + o.p.kn : ' r=' + o.r) : '') + ' at ' + nx.toFixed(1) + ',' + nz.toFixed(1) + ' v ' + c.v.toFixed(1) + ' kl ' + c.kl.toFixed(1));
  if (hit === 'edge' && onEdge) onEdge();
  if (hit === 'ped') {             // a person. At more than a walking pace they are knocked off their feet and thrown (70_traffic.js); slower than that the car stops for them
    if (speed > 1.6 && o.p && PEDS.knock(o.p, mvx, mvz, c.x, c.z, c.h)) {
      const k = clamp(speed / 14, 0, 1); c.v *= 0.975 - 0.035 * k; c.bump = Math.min(1, c.bump + 0.22 + 0.3 * k); c.svp += 0.1 + 0.22 * k; c.cjv -= 0.25 + 0.4 * k; if (onCrash) onCrash('ped', speed, 0);
      o.r = -9; if (!carBlocked(nx, nz, nh)) { c.x = nx; c.z = nz; c.h = nh; }   // (and the car carries on, if nothing else is in its way)
    } else {
      const r0 = o.r; o.r = -9; const free = !carBlocked(nx, nz, nh); o.r = r0;   // nothing but them in the way?
      if (free && pedGap(nx, nz, nh, o) > pedGap(c.x, c.z, c.h, o)) { c.x = nx; c.z = nz; c.h = nh; }   // then the car may back away from them, or pull away alongside: that is no harm (and someone lying against its bumper must not hold it there until they get up)
      else { const going = c.v !== 0 || c.kl !== 0; c.v = 0; c.kl = 0; if (going && onPed) onPed(); }   // (standing still with someone walking past is nothing to be told about)
    }
    return;
  }
  // The heading first: it turns as it was about to if it can. If it cannot, the speed, which has already been reckoned for the new heading, is put back as it was.
  if (mayGo(c, c.x, c.z, nh)) c.h = nh; else if (dk) { const cd = Math.cos(dk), sd = Math.sin(dk), v1 = c.v * cd - c.kl * sd; c.kl = c.kl * cd + c.v * sd; c.v = v1; }
  const fs = Math.sin(c.h), fc = Math.cos(c.h), ax = c.x + (fs * c.v + fc * c.kl) * dt, az = c.z + (fc * c.v - fs * c.kl) * dt;   // where it is trying to be
  if (mayGo(c, ax, az, c.h)) { c.x = ax; c.z = az; return; }                    // nothing is in its way after all: it was only the turning that was, or it is brushing past something round, near enough to touch and no nearer. That is no crash
  hit = carBlocked(ax, az, c.h); if (hit === 'ped' || !hit) { c.v = 0; c.kl = 0; return; }
  let B = null, car = null, brk = null, px, pz, ux, uz, kind = 'wall';
  if (hit === 'dyn' || hit === 'hit') {   // something round: a part of a car, a post, a tree. Of all the round things there it is the one it would be deepest in that counts; the blow runs from its middle to the middle of the part of this car that met it
    roundGap(ax, az, c.h); o = GAP.o; const d = Math.hypot(GAP.x - o.x, GAP.z - o.z) || 1; ux = (GAP.x - o.x) / d; uz = (GAP.z - o.z) / d; px = o.x + ux * o.r; pz = o.z + uz * o.r; kind = o.r > 0.6 ? 'car' : 'post';
    if (o.car) car = o.car;
    else if (o.pk) { const A = heroBody(ax, az), cs = -((A.vx + A.w * (pz - az)) * ux + (A.vz - A.w * (px - ax)) * uz); car = cs > 1.3 || (drive && cs > 0.02) ? TRAF.wake(o.pk) : null; }   // a parked car: hit hard enough, it is shoved out of its place; and leaned on under power, it can be pushed
    else if (o.brk) { if (o.brk.tree) kind = 'tree'; const A = heroBody(ax, az), cs = -((A.vx + A.w * (pz - az)) * ux + (A.vz - A.w * (px - ax)) * uz); if (cs >= WRECK.need(o.brk, hero.tune.kg, hero.tune.top) && WRECK.room()) brk = o; }   // a lamp, a sign post, a tree: hit hard enough, it breaks off and goes over (56_wreck.js)
    if (car) B = TRAF.body(car);
  } else { const q = wallContact(ax, az, c.h); px = q[0]; pz = q[1]; ux = q[2]; uz = q[3]; }
  const A = heroBody(ax, az);
  if (B) {                         // another car
    const b0 = { vx: B.vx, vz: B.vz, w: B.w }, a0 = { vx: A.vx, vz: A.vz, w: A.w }; let j = crashSolve(A, B, px, pz, ux, uz, 0.45, 1, 0, true); const blow = j > 0; let push = false;
    if (blow) { const k = heroTake(A); TRAF.knock(car, B); if (onCrash) onCrash('car', Math.max(k, j / B.m), 0, px, pz, (A.vx + B.vx) / 2, (A.vz + B.vz) / 2); }
    else if (crashSolve.vn < 0 && (car.kn || (drive && (c.v > 0) === (drive > 0)))) {   // leaning on it at a crawl: a car standing loose, or any car with the pedal down, is pushed. The two go on together at the speed their weights
      j = crashSolve(A, B, px, pz, ux, uz, 0.2, 0, 1.01); if (j > 0) { heroTake(A); TRAF.knock(car, B); push = true; }   // share (the other's tires drag at it as it goes: 70_traffic.js, slide), so it takes power, and a heavy car takes more
    }
    else if (crashSolve.vn < 0) { Object.assign(A, a0); Object.assign(B, b0, { m: 1e9, I: 1e12 }); j = crashSolve(A, B, px, pz, ux, uz, 0.2, 0, 0.6); if (j > 0) heroTake(A); }   // hardly a touch: the car gives way, the other goes on as it was
    if (speed > 2.2 && !car.pk && onStrike) onStrike(speed, car, blow);   // (blow: it was a blow, not a touch or a scrape along its side)
    // After a blow it goes on with what speed that has left it, if the other car is not still in its way (it will be out of it in a moment). Touching the other car, or
    // sliding along it, it goes on as far as it may (mayGo), round it if need be (slideOn); hard against it, its speed is gone
    if (blow) { const tx = c.x + (fs * c.v + fc * c.kl) * dt, tz = c.z + (fc * c.v - fs * c.kl) * dt; if (mayGo(c, tx, tz, c.h)) { c.x = tx; c.z = tz; } }
    else if (push) {
      const vx = fs * c.v + fc * c.kl, vz = fc * c.v - fs * c.kl, sp = Math.hypot(vx, vz), into = sp > 0.05 ? -(vx * ux + vz * uz) / sp : 0, tx = c.x + vx * dt, tz = c.z + vz * dt;
      if (mayGo(c, tx, tz, c.h)) { c.x = tx; c.z = tz; }
      else if (into < 0.7 || !TRAF.canGo(car, dt)) { if (!slideOn(c, ux, uz, dt)) { c.v *= 0.4; c.kl *= 0.4; c.kw *= 0.4; if (drive) unwedge(c, dt, false); } pivot(c, drive, dt); }   // (leaning on it at a slant: it slides along it as before; and if that car is itself up against something, the two are stuck, as against a wall)
    }   // (pushing, it follows the other car as that gives way, a step behind. If that car is itself up against something, the two are stuck: as against a wall)
    else { if (!slideOn(c, ux, uz, dt)) { c.v *= 0.4; c.kl *= 0.4; c.kw *= 0.4; if (drive) unwedge(c, dt, !car.pk && !car.kn); } pivot(c, drive, dt); }
    return;
  }
  if (brk) {                       // it breaks: it takes its share of the car's speed (a sign post next to none, a big tree most of it) and is out of the way; the car goes on with what it has left
    const W = WRECK.body(brk), jb = crashSolve(A, W, px, pz, ux, uz, 0.15, 0);
    if (jb > 0 && WRECK.fell(brk, W.vx, W.vz)) { const k = heroTake(A); if (onFell) onFell(brk); if (onCrash) onCrash(brk.brk.tree ? 'wood' : brk.brk.kind === 'bin' ? 'post' : 'snap', Math.max(k, 2.6), 0, px, pz, A.vx * 0.5, A.vz * 0.5); const tx = c.x + (fs * c.v + fc * c.kl) * dt, tz = c.z + (fc * c.v - fs * c.kl) * dt; if (mayGo(c, tx, tz, c.h)) { c.x = tx; c.z = tz; } return; }
  }
  const j = crashSolve(A, null, px, pz, ux, uz, 0.42, 0, 0.6);   // something that does not give: a wall, a tree, a post, the edge of the map
  if (j > 0) { const k = heroTake(A); if (k > 1.3 && onCrash) onCrash(kind, k, 0, px, pz, A.vx * 0.5, A.vz * 0.5); }
  // what is left of its speed runs along the thing: it goes on that way, sliding off it if need be. With no way open it is hard against the thing, and its speed is gone
  // (it must not be left to build up on the dial while the car stands)
  if (!slideOn(c, ux, uz, dt)) { c.v *= 0.4; c.kl *= 0.4; c.kw *= 0.4; if (drive) unwedge(c, dt); }
  pivot(c, drive, dt);
}
// What the car is driving on. The town uses STREET, which is flat. The race circuit swaps in its own: more power and grip, its
// own walls and rivals to run into (move), hills (slope: the grade the car is climbing; pose: sit the car on the road; height: how
// high the road is at a point, for the cameras), and a hold for the start lights.
const STREET = { k: 1, drag: STREET_DRAG, brake: 10.5, grip: 8.5, hold: false, off: null, move: null, slope: null, pose: null, height: null, solid: (x, z) => buildingAt(x, z) };
let RULES = STREET;
function resetPlayer() { Object.assign(P, { x: START.x, z: START.z, h: START.h * D2R, v: 0, steer: 0, kl: 0, kw: 0, pin: 0, pinT: 0, pinS: 0, pinB: false, pinK: 0, holdT: 0, dr: 0, skid: 0 }); camInit = false; }
// ---- curbs. The streets lie CURB lower than everything beside them, and the car goes up and down that step one wheel at a time: each wheel stands on
// the street or on what is over the curb, the body sits on its four wheels through springs that are soft enough to be thrown about, and every wheel that
// meets the step at speed is a blow: the body is kicked, the car loses speed, the picture shakes and there is a thud (onCurb). Nothing about it is smooth.
function curbStrike(c, lx, lz, up, sp, lay) {   // one wheel meets a curb (up) or drops off one, at this speed. lay: what it has met is not a curb but something knocked down and lying there (56_wreck.js)
  const k = clamp(sp / 12, 0, 1), f = lz > 0 ? 1 : -1, sd = lx > 0 ? 1 : -1, u = up ? 1 : -1, m = lay ? lay.s.kick : 1;
  c.svy += u * (up ? 0.35 + 0.55 * k : 0.22 + 0.4 * k) * m;       // thrown up, or let drop
  c.svp -= f * u * (0.22 + 0.5 * k) * m;                          // a front wheel going up throws the nose up, a rear wheel the tail
  c.svr += sd * u * (0.16 + 0.36 * k) * m;                        // and the side it is on
  c.v *= 1 - (lay ? lay.s.cost * (0.4 + 0.6 * k) : up ? 0.022 + 0.04 * k : 0.007 + 0.014 * k);   // a curb taken at speed costs about a fifth of it, all four wheels told (a sign post next to nothing, the trunk of a big tree a third)
  c.bump = Math.min(1, c.bump + (up ? 0.35 + 0.4 * k : 0.25 + 0.3 * k) * m);
  c.cjv += u * (0.45 + 0.9 * k) * Math.min(m, 1.5);               // the camera is knocked too
  if (up && f > 0 && c.v > 0 && !lay) { const d = -sd * 0.012 * k; if (!carBlocked(c.x, c.z, c.h + d)) c.h += d; }   // one front wheel into a curb pushes the nose away from it (both at once cancel)
  if (onCurb) onCurb(sp, up);
  if (lay) { const g = c.v < 0 ? -1 : 1; WRECK.ranOver(lay, Math.sin(c.h) * g, Math.cos(c.h) * g, sp); }
}
function curbs(c, dt) {
  const W = hero.wheels, s = Math.sin(c.h), co = Math.cos(c.h), sp = Math.abs(c.v), wr = hero.spec.wr, h = Math.min(dt, 1 / 30);
  const tele = !c.curbed || Math.hypot(c.x - c.cx, c.z - c.cz) > 2.5; c.cx = c.x; c.cz = c.z; c.curbed = true; c.ct += dt;   // put down somewhere new (the start, the far side of the gate): no blow for that
  let yF = 0, yR = 0, yL = 0, yT = 0, xw = 0.75;
  for (const w of W) {
    const lx = w.piv.position.x, lz = w.piv.position.z, wx = c.x + co * lx + s * lz, wz = c.z - s * lx + co * lz, lie = tele || w.g === undefined ? WRECK.over(wx, wz) : WRECK.over(wx, wz, w.wx, w.wz), g = (onRoad(wx, wz) ? 0 : CURB) + lie; w.wx = wx; w.wz = wz;   // (lie: a pole or a trunk that has been knocked down lies under it)
    if (tele || w.g === undefined) { w.g = w.y = g; w.t = -1; }
    else if (g !== w.g) { const up = g > w.g; w.g = g; if (sp > 0.5 && c.ct - w.t > 0.15) { w.t = c.ct; curbStrike(c, lx, lz, up, sp, up && lie ? WRECK.under() : null); } }   // (a wheel running along the very edge of a curb does not rattle)
    const rate = Math.max(0.7, sp * 0.6); w.y += clamp(g - w.y, -rate * dt, rate * dt);   // the wheel is up the step within a hand's width of road
    if (lz > 0) yF += w.y / 2; else yR += w.y / 2; if (lx > 0) yT += w.y / 2; else yL += w.y / 2; xw = Math.abs(lx);
  }
  const ty = (yF + yR) / 2, tp = -Math.atan2(yF - yR, hero.base), tr = Math.atan2(yT - yL, 2 * xw);   // where the body would rest on these wheels
  if (tele) { c.sy = ty; c.sp = tp; c.sr = tr; c.svy = c.svp = c.svr = c.cj = c.cjv = 0; }
  c.svy += ((ty - c.sy) * 230 - c.svy * 9.5) * h; c.sy += c.svy * h;
  c.svp += ((tp - c.sp) * 180 - c.svp * 9) * h; c.sp += c.svp * h;
  c.svr += ((tr - c.sr) * 200 - c.svr * 11) * h; c.sr += c.svr * h;
  const dy = c.sy - ty; if (dy > 0.1) { c.sy = ty + 0.1; if (c.svy > 0) c.svy *= -0.3; } else if (dy < -0.085) { c.sy = ty - 0.085; if (c.svy < 0) c.svy *= -0.3; }   // the springs have only so much travel
  c.sp = clamp(c.sp, -0.17, 0.17); c.sr = clamp(c.sr, -0.13, 0.13);
  c.cjv += (-c.cj * 900 - c.cjv * 21) * h; c.cj = clamp(c.cj + c.cjv * h, -0.09, 0.09);   // (a short hard spring: the knock is over in a third of a second)
  c.gy = ty; for (const w of W) w.piv.position.y = wr + w.y - ty;
}
// At speed the car is moved in steps of no more than 0.3 m, so that it cannot step clean over a post in one go (a car at 100 mph covers 1.5 m in a 30th of a second)
function updatePlayer(dt) { if (AFOOT) { CITY.walk(dt); return; } const n = Math.min(8, Math.max(1, Math.ceil(Math.hypot(P.v, P.kl) * dt / 0.3))); for (let i = 0; i < n; i++) stepPlayer(dt / n); }
function stepPlayer(dt) {
  P.stepN++;
  const c = P, R = RULES, v0 = c.v, tune = hero.tune, street = R === STREET, VMAX = (street ? tune.vmax : tune.rvmax || tune.vmax) * R.k, VREV = -7, up = keys.up && !R.hold, down = keys.down && !R.hold, hand = keys.hand || R.hold; let a = 0;
  const off = R.off ? R.off() : 0;                 // 0 on the road, 1 on grass, 2 in gravel
  if (up) a += c.v < -0.3 ? 10 : (street ? tune.acc : tune.racc || tune.acc) * R.k * (off ? 0.55 : 1) * (1 - Math.pow(clamp(c.v / VMAX, 0, 1), 1.5));
  if (down) a -= c.v > 0.3 ? (street ? R.brake * tune.bk : R.brake) : (c.v > VREV ? 2.8 : 0);
  if (Math.abs(c.v) > 0.02) a -= Math.sign(c.v) * (0.22 + R.drag * c.v * c.v + ((up || down) ? 0 : 0.95) + (off ? (off > 1 ? 7.5 : 3.2) * Math.min(1, Math.abs(c.v) / 6) : 0));
  if (hand && Math.abs(c.v) > 0.02) { const hb = 12 - 3 * Math.min(1, Math.abs(c.dr) / 0.4), sp = Math.hypot(c.v, c.kl); a -= Math.sign(c.v) * hb * Math.abs(c.v) / sp; if (c.kl && street) c.kl -= Math.sign(c.kl) * Math.min(Math.abs(c.kl), hb * Math.abs(c.kl) / sp * dt); }   // (locked rear wheels drag against the way the car is going, sideways too if it is sliding; and they stop a car going straight harder than one going sideways)
  if (R.slope && Math.abs(c.v) > 0.5) a -= 9.81 * R.slope(c);          // climbing costs speed, a descent gives it back
  let nv = c.v + a * dt;
  if (((!up && !down) || hand) && c.v !== 0 && Math.sign(nv) !== Math.sign(c.v)) nv = 0;
  if (!up && !down && Math.abs(nv) < 0.03) nv = 0;
  c.v = clamp(nv, VREV, street && tune.gov ? Math.min(VMAX, tune.gov) : VMAX);
  // Steering that knows how fast the car is going, as in a racing sim: the faster, the less lock the wheel gives and the slower it gets there, so that at speed
  // full lock asks the tires for about what they can hold and the car carves the turn instead of stepping out. And the faster, the more the car sits down on the
  // road (a little downforce): more grip. Below about 30 mph nothing changes; the circuit keeps its own handling.
  const sin = (keys.right ? 1 : 0) - (keys.left ? 1 : 0), av = Math.abs(c.v), hs = street && !hand ? clamp((av - 12) / 20, 0, 1) : 0;
  const grip = (off ? R.grip * 0.6 : R.grip) * (street ? (1 + 1.0 * clamp((av - 15) / 25, 0, 1)) * tune.gk : 1);
  let maxS = tune.steer / (1 + Math.pow(av / 11, 2)); if (hs) maxS = Math.min(maxS, maxS * (1 - hs) + hs * Math.atan(hero.base * grip * (1.35 - 0.1 * hs) / Math.max(1, av * av)));   // (full lock at speed asks for 1.35 times the grip at 27 mph, falling to 1.25 times by 72 mph: all the grip there is, short of a slide)
  c.steer += (sin * maxS - c.steer) * Math.min(1, dt * (sin ? 4.2 : 7));
  const yawD = c.v / hero.base * Math.tan(c.steer); let yaw = yawD; const alat = c.v * yaw, gp = hand && street && Math.abs(c.v) > 6 ? grip * 0.8 : grip; if (Math.abs(alat) > gp) yaw *= gp / Math.abs(alat);   // yawD: the turn the wheel asks for; yaw: as much of it as the tires can give (with the rear wheels locked at speed, the front ones alone: less)
  let turn = yaw * dt, slid = 0;  // steering: the car and the way it is going turn together
  if (R.move) c.kl = c.kw = c.dr = 0;    // (a circuit has its own walls and rivals, and its own way with them: move)
  else if (c.kw || c.v <= 2 || Math.abs(c.kl) > 1.4 * c.v) {   // spinning, or going sideways or hardly at all
    if (c.kl || c.kw) {           // a crash has left it sliding or spinning. It keeps going the way it was thrown while it turns under that: spun by the blow (kw), and swung round by its tires to point the way it is going (as a car sliding at an angle is, so long as it is still going forward)
      const al = c.v > 1 ? 1.7 * Math.sin(2 * Math.atan2(c.kl, c.v)) : 0, dk = (c.kw + al) * dt, cd = Math.cos(dk), sd = Math.sin(dk), v1 = c.v * cd + c.kl * sd;
      c.kl = c.kl * cd - c.v * sd; c.v = v1; turn += dk; slid = dk;
      c.kl -= Math.sign(c.kl) * Math.min(Math.abs(c.kl), (hand ? 11 : 8.5) * dt); c.kw -= Math.sign(c.kw) * Math.min(Math.abs(c.kw), (3.5 + 1.6 * Math.abs(c.kw)) * dt);   // meanwhile the tires scrub the sideways speed and the spin off, within a second or so
    }
  } else {
    // ---- Past the limit of its tires. The wheel can ask for a tighter turn than the tires will give (yawD against yaw), and the handbrake can lock the rear wheels in
    // the middle of one. The car still goes round the widest line its tires allow, but its tail steps out: the nose turns in further than the car is going, by an
    // angle (dr) that grows with how far past the limit it is asked to go, and no further: about 18 degrees for the wheel alone, 37 for a handbrake turn at speed.
    // So it slides, and scrubs speed off, and never spins. Let go, and what is left of the slide is shared out: the tires bite and bring the car round to where its
    // nose points (as far as they have grip to spare: it turns a little extra), and the nose comes back the rest of the way. Steering against the slide ends it sooner.
    const sp = Math.hypot(c.v, c.kl), D0 = -Math.atan2(c.kl, c.v), lockS = Math.abs(c.steer) / Math.max(maxS, 1e-3), sg = Math.sign(c.steer), need = Math.abs(yawD) * sp / grip, lim = (down && c.v > 0.3 ? 1.05 : 1.3) + 0.25 * hs;   // need: what the wheel asks, in units of the grip there is. (Braking in a turn unsettles the tail sooner)
    let Dt = 0;
    if (hand && lockS > 0.25 && sp > 6) Dt = sg * 0.65 * clamp((sp - 5) / 9, 0, 1) * Math.min(1, lockS * 1.5);
    else if (need > lim) Dt = sg * Math.min(0.32, 0.26 * (need - lim)) * (off ? 1.3 : 1);
    if (Dt || D0) {
      const build = Dt * D0 >= 0 && Math.abs(Dt) > Math.abs(D0), rate = build ? (hand ? 3.4 : 2.4) : 2.8 + (c.steer * D0 < 0 ? 2.5 * Math.min(1, lockS) : 0);
      let dD = (Dt - D0) * (1 - Math.exp(-rate * dt)), dv = 0; if (Math.abs(Dt - D0) < 0.004) dD = Dt - D0;
      if (!build) dv = Math.sign(dD) * Math.min(Math.abs(dD) * 0.6, Math.max(0, grip - Math.abs(yaw * c.v)) / sp * dt);   // the way it is going comes round toward the nose, by what grip the turn itself leaves over
      const D1 = D0 + dD, s1 = hand ? sp : Math.max(0, sp - grip * Math.sin(Math.abs(D1)) * 0.85 * dt);   // (sliding tires hold the car back: the handbrake's own drag is reckoned above)
      c.v = s1 * Math.cos(D1); c.kl = -s1 * Math.sin(D1); turn += dD - dv; slid = dD - dv;
    }
  }
  c.dr = !R.move && c.v > 2 ? -Math.atan2(c.kl, c.v) : 0;
  const nh = c.h + turn, sn = Math.sin(nh), cs = Math.cos(nh), nx = c.x + (sn * c.v + cs * c.kl) * dt, nz = c.z + (cs * c.v - sn * c.kl) * dt;
  const hit = R.move ? (R.move(c, nx, nz, nh, dt), '') : carBlocked(nx, nz, nh);
  if (R.move) { }
  else if (!hit) { c.x = nx; c.z = nz; c.h = nh; if (c.pin && (c.x - c.pinX) * (c.x - c.pinX) + (c.z - c.pinZ) * (c.z - c.pinZ) > 1) c.pin = 0; }   // (held no longer once it has got a meter away from where it was held: not as soon as it moves, or a car with a hand's width of room to rock in would never count as held)
  else crashInto(c, hit, nx, nz, nh, yaw, dt, slid, (up ? 1 : 0) - (down ? 1 : 0));
  // Held by inches: a pedal down for more than a second and the car still within a meter of where it was. With a hand's width of room it is never quite stopped
  // against anything for long, so the test above for being wedged does not see it; this one does, and it is treated the same (unwedge: only if it is shut in both ways)
  if (up !== down && !R.pose) { if ((c.x - c.holdX) * (c.x - c.holdX) + (c.z - c.holdZ) * (c.z - c.holdZ) > 1) { c.holdT = 0; c.holdX = c.x; c.holdZ = c.z; } else if ((c.holdT += dt) > 1.2) unwedge(c, dt); } else { c.holdT = 0; c.holdX = c.x; c.holdZ = c.z; }
  c.odo += Math.hypot(c.v, c.kl) * dt; c.accel = lerp(c.accel, (c.v - v0) / Math.max(dt, 1e-3), Math.min(1, dt * 8));
  c.pitch += (clamp(-c.accel * 0.0055, -0.035, 0.045) - c.pitch) * Math.min(1, dt * 6);
  c.roll += (clamp(c.v * yaw * 0.0085, -0.06, 0.06) - c.roll) * Math.min(1, dt * 5);
  c.spin += c.v * dt / hero.spec.wr; c.bump = Math.max(0, c.bump - dt * 3);
  const r = hero.root;
  if (R.pose) { R.pose(c, r); if (c.curbed) { c.curbed = false; c.sy = c.svy = c.sp = c.svp = c.sr = c.svr = c.gy = c.cj = c.cjv = 0; for (const w of hero.wheels) { w.piv.position.y = hero.spec.wr; w.g = undefined; } } }   // (a circuit has no curbs to climb)
  else { curbs(c, dt); r.position.set(c.x, c.gy, c.z); r.rotation.y = c.h; }
  hero.body.rotation.x = c.pitch + c.sp; hero.body.rotation.z = c.roll + c.sr; hero.body.position.y = -Math.abs(c.roll) * 0.25 + c.sy - c.gy;
  for (const w of hero.wheels) { w.m.rotation.x = c.spin; if (w.front) w.piv.rotation.y = c.steer; }
  hero.sw.rotation.z = -c.steer * 7;
  { const sp = Math.hypot(c.v, c.kl); c.lock = street && hand && sp > 3; c.skid = street ? Math.max(clamp((Math.abs(c.kl) - 1.2) / 4.5, 0, 1), c.lock ? clamp(sp / 16, 0.35, 1) : 0) : 0; if (onSkid) onSkid(c, sp); }   // how hard the tires are sliding: sideways, or locked by the handbrake (80_hud.js: the marks they leave, and the noise)
  const braking = hand || (down && c.v > 0.3) || (up && c.v < -0.3);
  hero.tlMat.emissiveIntensity = braking ? 4.2 : hero.tailBase; hero.rvMat.emissiveIntensity = c.v < -0.2 ? 3 : 0;
}

// ----------------------------------------------------------------------------- cameras
let camMode = TEST.cam || 0, camInit = false, camH = P.h; const camPos = new THREE.Vector3(), camT = new THREE.Vector3();
const CAM_NAMES = ['Chase', 'Driver', 'Overhead'];
function updateCamera(dt) {
  if (AFOOT) { CITY.cam(dt); return; }
  let dh = P.h - 0.6 * P.dr - camH; while (dh > Math.PI) dh -= 2 * Math.PI; while (dh < -Math.PI) dh += 2 * Math.PI; camH += dh * (camInit ? Math.min(1, dt * 4.5) : 1);
  const sh = P.bump * 0.12 * Math.sin(performance.now() * 0.09), HT = RULES.height, gy = HT ? HT(P.x, P.z) : 0;   // gy: how high the road is under the car
  camera.up.set(0, 1, 0);
  if (camMode === 0) {
    const hx = Math.sin(camH), hz = Math.cos(camH); let dist = hero.chase.d + Math.abs(P.v) * 0.06;
    if (RULES.solid) for (let k = 0; k < 5; k++) { if (!RULES.solid(P.x - hx * dist, P.z - hz * dist)) break; dist -= 1.25; }
    const bx = P.x - hx * dist, bz = P.z - hz * dist, ax = P.x + Math.sin(P.h) * 5, az = P.z + Math.cos(P.h) * 5;
    camT.set(-bx, (HT ? Math.max(HT(bx, bz), gy - 1.5) : 0) + hero.chase.h + sh + P.sy, bz); camPos.lerp(camT, camInit ? Math.min(1, dt * 7) : 1); camera.position.copy(camPos); camera.position.y += P.cj;
    camera.lookAt(-ax, (HT ? HT(ax, az) : 0) + 1.2 + P.sy - P.sp * 3.5, az); camera.near = 0.2;   // (the picture nods with the car when a curb throws its nose up)
    const fov = 58 + Math.min(12, Math.abs(P.v) * 0.42); if (Math.abs(camera.fov - fov) > 0.05) { camera.fov += (fov - camera.fov) * Math.min(1, dt * 3); camera.updateProjectionMatrix(); }
  } else if (camMode === 1) {
    const s = Math.sin(P.h), c = Math.cos(P.h), lx = hero.eye.x, lz = hero.eye.z, ey = gy + hero.eye.y + sh - Math.abs(P.roll) * 0.2 + P.sy + P.cj * 1.3;
    const ex = P.x + c * lx + s * lz, ez = P.z - s * lx + c * lz, lh = P.h + P.steer * 0.55, tx = ex + Math.sin(lh) * 10, tz = ez + Math.cos(lh) * 10;
    camera.position.set(-ex, ey, ez); camera.lookAt(-tx, ey - 0.55 + P.pitch * 6 - P.sp * 5 + (HT ? HT(tx, tz) - gy : 0), tz); camera.near = 0.07;
    if (Math.abs(camera.fov - 72) > 0.05) { camera.fov = 72; camera.updateProjectionMatrix(); } camPos.copy(camera.position);
  } else {
    camera.up.set(0, 0, 1); camera.position.set(-P.x, 135 + gy, P.z); camera.lookAt(-P.x, gy, P.z); camera.near = 1;
    if (Math.abs(camera.fov - 50) > 0.05) { camera.fov = 50; camera.updateProjectionMatrix(); } camPos.copy(camera.position);
  }
  if (camera.near !== camera._n) { camera._n = camera.near; camera.updateProjectionMatrix(); }
  hero.body.visible = true; camInit = true;
}
