// =====================================================================================
// Which of the places in the towns can be entered: which room is behind the door of each, and where in its wall the front of it goes. Every restaurant, café and bar at street level, and the clothes
// stores. 40_buildings.js leaves the wall out there, SHOPFRONT (87_inside_front.js) builds the front and the door, INSIDE (87_inside.js) puts the room behind it when somebody comes near.
// A place whose room does not fit into its building, or whose door nobody could get to, stays the picture it was.
// =====================================================================================
const PLACES = (() => {
  // The fronts the rooms were made for (m; x to the right as seen from the street, 0 the middle of the opening): the panes from x to x, how high their sill and their head are, the door among them and the side it hangs on, how thick the wall is
  const WIDE = { glass: [-2.9, 2.9], sill: 0.45, head: 2.85, door: [1.45, 2.45], hinge: 'r', wall: 0.24 }, SLIM = { glass: [-2.2, 2.2], sill: 0.45, head: 2.85, door: [0.75, 1.75], hinge: 'r', wall: 0.24 }, LOW = Object.assign({}, WIDE, { sill: 0.15 });      // (LOW: a clothes store shows what it has from head to foot)
  // and the rooms: how wide, deep and high
  // What the frames are made of: painted steel, dark bronze, light and dark wood, and paint in a few colors that such fronts have. Which one a place has goes by what it is and by its name
  const FRAMES = [{ id: 'steel', c: 0x1c1e20 }, { id: 'bronze', c: 0x3b3128 }, { id: 'oak', c: 0x8a6240, wood: 1 }, { id: 'walnut', c: 0x4a3020, wood: 1 }, { id: 'green', c: 0x1e3a2f, paint: 1 }, { id: 'navy', c: 0x1d2c40, paint: 1 }, { id: 'red', c: 0x5a1a1a, paint: 1 }, { id: 'cream', c: 0xd9d2c0, paint: 1 }], MADE = { cafe: [2, 7, 4, 0, 5], trattoria: [3, 4, 6, 0], steak: [1, 3, 0], pub: [4, 6, 3, 5], izakaya: [3, 0, 2], lotus: [6, 0, 1, 3], spice: [5, 2, 6, 1], grill: [0, 1, 4], scoop: [7, 0, 5], boutique: [0, 1, 7, 3], street: [0, 1] };
  const frameOf = (kind, name) => { const m = MADE[kind] || [0]; return FRAMES[m[Math.floor(hashStr(name + 'frame') * m.length)]]; };
  const FRONTS = [WIDE, SLIM, LOW], flatOf = (front, frame) => 'in_' + FRONTS.indexOf(front) + '_' + frame.id;      // (the flat picture of a front that hangs in the wall while nobody is near: 42_facade.js has one for each front and frame)
  const ROOM = {
    cafe: { w: 9, d: 12.5, h: 3.5, front: WIDE }, trattoria: { w: 9.5, d: 13, h: 3.5, front: WIDE }, steak: { w: 9.5, d: 13, h: 3.6, front: WIDE }, pub: { w: 9.5, d: 13, h: 3.5, front: WIDE },
    izakaya: { w: 9, d: 12, h: 3.3, front: WIDE }, lotus: { w: 9.5, d: 13, h: 3.5, front: WIDE }, spice: { w: 9, d: 12.5, h: 3.4, front: WIDE }, grill: { w: 9, d: 12, h: 3.6, front: WIDE }, scoop: { w: 6, d: 9, h: 3.3, front: SLIM },
    boutique: { w: 8.8, d: 12.4, h: 3.5, front: LOW }, street: { w: 9, d: 12.5, h: 3.6, front: LOW }
  };
  // By kitchen, the first that is named in it; what sells quickly over a counter has another room than what is brought to the table. Then by the kind of place, and a few by name, where the map says too little or the wrong thing
  const BY = [[/ice_cream|gelato|bubble_tea|juice|dessert|pretzel/, 'scoop'], [/burger|sandwich|chicken|hawaiian|salad|hot_dog/, 'grill'], [/sushi|japanese|ramen|korean/, 'izakaya'], [/chinese|taiwanese|vietnamese|thai|hot_pot|asian/, 'lotus'],
    [/indian|persian|pakistani|afghan|turkish|kebab|arab|mexican|latin|peruvian/, 'spice', 'grill'], [/pizza|mediterranean/, 'trattoria', 'grill'], [/italian|french|greek|spanish|tapas/, 'trattoria'], [/irish|british/, 'pub'], [/steak_house|seafood|american|fondue|breakfast|jewish/, 'steak']];
  const NAMED = { 'Momiji': 'izakaya', 'Niko Teriyaki': 'izakaya', 'Andiamo': 'trattoria', 'El Gaucho': 'steak', 'Cloud Food Court': 'lotus', 'City Soups': 'cafe', 'Letao': 'cafe', "Gilbert's on Main": 'cafe', 'Alanya Döner': 'spice', 'Sizzle and Crunch': 'lotus' };
  const CLOTHES = {      // the map does not say what a shop sells
    boutique: ['Alesia', 'American Bespoke', 'Clementine', 'Divalani', 'J. McLaughlin', "Ragamoffyn's", 'Seattle Thread Company', 'Minus Shop', 'Absolutely Fabulous Consignment Boutique', 'The Remontant', 'Ivy', 'LivSavvy', 'Styled With Claire', 'Revelaré', 'Purewag', 'A Masquerade Costume', 'ABLAJ', 'Allen Edmonds', 'Anthropologie', 'Aritzia', 'Burberry', 'Canada Goose', 'Chanel', 'Coach', 'Diva Lani', 'Free People', 'Gap', 'Hermès', 'Holly Zhang', 'Hugo Boss', 'Indochino', 'Jarbo', 'Kate Spade New York', 'La Ree', 'Madewell', 'Marine Layer', 'Max Mara', "Men's Wearhouse", 'Moncler', 'Nordstrom Rack', 'Prada', 'Rodd & Gunn', 'Stile & Rail', 'Suitsupply', 'Ted Baker', "Tod's", 'Tory Burch', 'UNTUCKit', 'Wolford', 'Trillium Custom Tailoring & Design', 'Forelsket'],
    street: ['Aloha Northwest', 'Alo', 'Beyond Yoga', 'Camper', 'Champs Sports', 'FP Movement', 'Foot Locker', 'Kids Foot Locker', 'Mephisto', 'Nike', 'The North Face', 'Title Nine', "Levi's", 'PacSun', 'American Eagle Outfitters', 'Buckle', 'Urbanity'] };
  const CLOTH = new Map(); for (const k in CLOTHES) for (const n of CLOTHES[k]) CLOTH.set(n, k);
  function roomOf(p) {
    if (p.lv) return null; const cloth = CLOTH.get(p.name); if (cloth && !p.am) return cloth; if (!p.am) return null; if (NAMED[p.name]) return NAMED[p.name]; if (/bar|pub|lounge/.test(p.am)) return 'pub';
    const quick = p.am === 'fast_food', c = p.cu || ''; if (p.am === 'ice_cream') return 'scoop'; if (/coffee|bagel|donut|bakery|(^|;)(tea|cafe)/.test(c)) return 'cafe'; for (const [t, slow, fast] of BY) if (t.test(c)) return quick && fast ? fast : slow; return p.am === 'cafe' ? 'cafe' : quick ? 'grill' : 'steak';
  }
  const SMALLER = { cafe: 'scoop', grill: 'scoop' };      // where the building is too small for the room it should have

  // Where the fronts of a town go. D: its map, BLD: its buildings (P: the outline, outside on the right of each wall), paved: whether a spot is street
  // -> [{ poi, kind, room, b, i: the number of the wall, s: how far along it (m) the middle of the opening is, hw: half its width, x, z: that spot, h: where the front looks, up: how high the floor is }, ...]
  const STEP = 0.25, REACH = 7;      // a front is moved along its wall by no more than that from where its name is on the map
  function find(D, BLD, paved) {
    const by = new Map(BLD.map(b => [b.id, b])), walls = new Map(), list = [], out = [];
    for (const p of D.pois) {
      if (p.lv) continue; const b0 = by.get(p.b); if (!b0) continue; let best = null, bd = 2.5; for (const b of b0.shell ? BLD.filter(q => q.part === b0.id) : [b0]) if (!b.y0) b.P.forEach((a, i) => {      // (a building that is all parts: the wall is that of one of them)
         const c = b.P[(i + 1) % b.P.length], dx = c[0] - a[0], dz = c[1] - a[1], L = Math.hypot(dx, dz); if (L < 0.35) return; const h = Math.atan2(dz, -dx) / D2R; if (angDiff(h, p.h) > 40) return; const s = ((p.x - a[0]) * dx + (p.z - a[1]) * dz) / L, d = Math.hypot(p.x - a[0] - dx / L * clamp(s, 0, L), p.z - a[1] - dz / L * clamp(s, 0, L)); if (d < bd) { bd = d; best = { b, i, s: clamp(s, 0, L), L, a, dx: dx / L, dz: dz / L, h: (h + 360) % 360 }; } });
      if (!best) continue; const key = best.b.id + ':' + best.i, w = walls.get(key) || walls.set(key, Object.assign({ on: [], cut: [] }, best)).get(key), q = { p, s: best.s, w }; w.on.push(q); const kind = roomOf(p); if (kind) { q.kind = kind; list.push(q); }
    }
    const stuff = new Map(), put = (x, z, r) => { const k = Math.floor(x / 8) + ',' + Math.floor(z / 8); (stuff.get(k) || stuff.set(k, []).get(k)).push([x, z, r]); };      // what stands about in the street (as the map has it: 50_props.js puts it there later)
    for (const t of D.trees) put(t[0], t[1], t[2] === 3 ? 0.5 : 0.3); for (const l of D.lamps) put(l[0], l[1], 0.25); for (const q of D.signs) put(q.x, q.z, 0.12); for (const q of D.benches) put(q[0], q[1], 0.7); for (const q of D.bins) put(q[0], q[1], 0.35); for (const q of D.racks) put(q[0], q[1], 0.7); for (const q of D.misc) if (q[0] !== 'hump') put(q[1], q[2], 0.4); for (const k of ['kiosks', 'busstops', 'art', 'freesigns', 'blades']) for (const q of D[k] || []) put(q.x, q.z, 0.4); for (const g of D.signals) for (const q of g.heads) put(q.x, q.z, 0.35);
    const inWay = (x0, z0, x1, z1, more) => { for (let i = Math.floor((Math.min(x0, x1) - 1) / 8); i <= Math.floor((Math.max(x0, x1) + 1) / 8); i++) for (let k = Math.floor((Math.min(z0, z1) - 1) / 8); k <= Math.floor((Math.max(z0, z1) + 1) / 8); k++) for (const [x, z, r] of stuff.get(i + ',' + k) || []) { const u = clamp(((x - x0) * (x1 - x0) + (z - z0) * (z1 - z0)) / ((x1 - x0) ** 2 + (z1 - z0) ** 2), 0, 1); if (Math.hypot(x - lerp(x0, x1, u), z - lerp(z0, z1, u)) < r + more) return true; } return false; };
    const at = (w, s, o) => [w.a[0] + w.dx * s + w.dz * o, w.a[1] + w.dz * s - w.dx * o];      // s along the wall, o out from it
    // whether a box of that size behind the wall is all inside the building: its corners are, and no wall runs through it, neither one of its own nor one of another building or part that stands in it
    function holds(w, s, W, d) {
      const C4 = [at(w, s - W / 2, -0.3), at(w, s + W / 2, -0.3), at(w, s + W / 2, -d - 0.45), at(w, s - W / 2, -d - 0.45)]; if (!C4.every(c => inPoly(c[0], c[1], w.b.P))) return false; const X0 = Math.min(...C4.map(c => c[0])), X1 = Math.max(...C4.map(c => c[0])), Z0 = Math.min(...C4.map(c => c[1])), Z1 = Math.max(...C4.map(c => c[1]));
      for (const q of w.near) if (!q.shell && (q.y0 || 0) < 4 && q.x0 < X1 && q.x1 > X0 && q.z0 < Z1 && q.z1 > Z0) for (let i = 0, P = q.P, n = P.length; i < n; i++) { const a = P[i], c = P[(i + 1) % n]; let t0 = 0, t1 = 1; const u = q => (q[0] - w.a[0]) * w.dx + (q[1] - w.a[1]) * w.dz - s, v = q => -((q[0] - w.a[0]) * w.dz - (q[1] - w.a[1]) * w.dx), clip = (p0, dp, lo, hi) => { if (Math.abs(dp) < 1e-9) { if (p0 < lo || p0 > hi) t1 = -1; return; } let e = (lo - p0) / dp, f = (hi - p0) / dp; if (e > f) [e, f] = [f, e]; t0 = Math.max(t0, e); t1 = Math.min(t1, f); }; clip(u(a), u(c) - u(a), -W / 2, W / 2); clip(v(a), v(c) - v(a), 0.3, d + 0.45); if (t1 > t0 + 1e-6) return false; }
      return true;
    }
    const spots = (q, kind) => { const R = ROOM[kind], hw = (R.front.glass[1] - R.front.glass[0]) / 2, w = q.w, res = [], b = w.b, low = Math.min(b.gf, b.h); if (w.L < hw * 2 + 0.7 || low < R.front.head + 0.2 || b.h < R.h + 0.2) return res; const dm = (R.front.door[0] + R.front.door[1]) / 2;
      if (!w.near) { const x0 = Math.min(w.a[0], w.a[0] + w.dx * w.L) - 16, x1 = Math.max(w.a[0], w.a[0] + w.dx * w.L) + 16, z0 = Math.min(w.a[1], w.a[1] + w.dz * w.L) - 16, z1 = Math.max(w.a[1], w.a[1] + w.dz * w.L) + 16; w.near = BLD.filter(b => b.x0 < x1 && b.x1 > x0 && b.z0 < z1 && b.z1 > z0); }
      for (let k = 0; k <= 2 * REACH / STEP && res.length < 16; k++) {      // (outward from where the name is, a step to one side and a step to the other)
        const s = q.s + (k & 1 ? 1 : -1) * Math.ceil(k / 2) * STEP; if (s < hw + 0.35 || s > w.L - hw - 0.35 || w.on.some(o => o !== q && o.p.name !== q.p.name && Math.abs(o.s - s) < hw + 0.3) || !holds(w, s, R.w, R.d)) continue;
        const a = at(w, s + dm, 0.1), e = at(w, s + dm, 2.4); if (inWay(a[0], a[1], e[0], e[1], 0.42) || [0.6, 1.4, 2.2].some(o => { const c = at(w, s + dm, o); return w.near.some(x => c[0] > x.x0 && c[0] < x.x1 && c[1] > x.z0 && c[1] < x.z1 && inPoly(c[0], c[1], x.P)); })) continue; res.push([Math.abs(s - q.s), s]);
      } return res.sort((x, y) => x[0] - y[0]); };
    for (const q of list) { q.at = spots(q, q.kind); if (!q.at.length && SMALLER[q.kind]) { q.kind = SMALLER[q.kind]; q.at = spots(q, q.kind); } }
    list.sort((a, b) => a.at.length - b.at.length || a.s - b.s);      // whoever has the least choice comes first
    for (const q of list) {
      const R = ROOM[q.kind], hw = (R.front.glass[1] - R.front.glass[0]) / 2, w = q.w, got = q.at.find(([, s]) => !w.cut.some(c => Math.abs(c.s - s) < c.hw + hw + 0.5)); if (!got) continue;
      const s = got[1], c = at(w, s, 0), e = at(w, s + (R.front.door[0] + R.front.door[1]) / 2, 0.7), o = { id: q.p.name + '@' + Math.round(q.p.x) + ',' + Math.round(q.p.z), poi: q.p, kind: q.kind, room: R, b: w.b, i: w.i, s, hw, x: c[0], z: c[1], h: w.h, up: (paved(e[0], e[1]) ? 0 : CURB) + 0.02, frame: frameOf(q.kind, q.p.name), dx: w.dx, dz: w.dz, a: w.a };
      o.top = o.up + R.front.head + 0.08; o.kindN = flatOf(R.front, o.frame); w.cut.push(o); out.push(o);
    }
    return out;
  }
  // the same opening, asked by whoever builds on that wall: whether something at the spot s along wall i of building b, half as wide as w, would be in it
  const inOpening = (b, i, s, w = 0) => (b.open || []).find(o => o.i === i && Math.abs(o.s - s) < o.hw + w) || null;
  return { ROOM, FRAMES, FRONTS, flatOf, roomOf, find, inOpening };
})();
