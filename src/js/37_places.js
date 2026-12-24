// =====================================================================================
// Which of the places in the towns can be entered: which room is behind the door of each, and where in its wall the front of it goes. Every restaurant, café and bar at street level, and the clothes
// stores. 40_buildings.js leaves the wall out there, SHOPFRONT (87_inside_front.js) builds the front and the door, INSIDE (87_inside.js) puts the room behind it when somebody comes near.
// A place whose room does not fit into its building, or whose door nobody could get to, stays the picture it was.
// =====================================================================================
const PLACES = (() => {
  // The fronts the rooms were made for (m; x to the right as seen from the street, 0 the middle of the opening): the panes from x to x, how high their sill and their head are, the door among them and the side it hangs on, how thick the wall is
  const WIDE = { glass: [-2.9, 2.9], sill: 0.45, head: 2.85, door: [1.45, 2.45], hinge: 'r', wall: 0.24 }, SLIM = { glass: [-2.2, 2.2], sill: 0.45, head: 2.85, door: [0.75, 1.75], hinge: 'r', wall: 0.24 }, LOW = Object.assign({}, WIDE, { sill: 0.15 });      // (LOW: a clothes store shows what it has from head to foot)
  // How a front is made (87_inside_front.js: MAKE) and in what color. Unless it is known what a place looks like (37_likeness.js), it gets one of those that such places have, by its name
  const FRAMES = [{ make: 'steel', c: 0x1c1e20 }, { make: 'bronze', c: 0x3b3128 }, { make: 'oak', c: 0x8a6240 }, { make: 'walnut', c: 0x4a3020 }, { make: 'paint', c: 0x1e3a2f }, { make: 'paint', c: 0x1d2c40 }, { make: 'paint', c: 0x5a1a1a }, { make: 'paint', c: 0xd9d2c0 }], MADE = { cafe: [2, 7, 4, 0, 5], trattoria: [3, 4, 6, 0], steak: [1, 3, 0], pub: [4, 6, 3, 5], izakaya: [3, 0, 2], lotus: [6, 0, 1, 3], spice: [5, 2, 6, 1], grill: [0, 1, 4], scoop: [7, 0, 5], boutique: [0, 1, 7, 3], street: [0, 1] };
  const hex = c => typeof c === 'string' ? parseInt(c.replace('#', ''), 16) : c, like = (town, p) => { try { return LIKENESS.of(town, p) || null; } catch (e) { return null; } };
  const frameOf = (kind, name, L) => { const m = MADE[kind] || [0], f = FRAMES[m[Math.floor(hashStr(name + 'frame') * m.length)]], k = L && L.front; return k && (k.make || k.color) ? { make: k.make || f.make, c: k.color ? hex(k.color) : f.c } : f; };
  // its own piece of the wall, beside and over the glass: { k: which plain kind of wall (42_facade.js), c }
  const WALL = { brick: 'brickBlank', boards: 'sidingBlank', panel: 'panelBlank', concrete: 'concBlank', stone: 'concBlank' }, wallOf = o => { const w = o.like && o.like.front && o.like.front.wall; return w ? { k: WALL[w.k] || 'plain', c: hex(w.c === undefined ? w : w.c) } : null; };
  // the flat picture of a front that hangs in the wall while nobody is near: 42_facade.js has one for each opening and each way of dividing the panes. The color of the frames is that of the piece of wall it is
  const FRONTS = [WIDE, SLIM, LOW], PANES = ['wide', 'grid', 'tall'], flatOf = (front, make) => 'in_' + FRONTS.indexOf(front) + '_' + (make === 'steel' ? 'grid' : make === 'tall' || make === 'fold' ? 'tall' : 'wide');
  // The rooms: how wide, deep and high, and which front they were made for
  const ROOM = {
    cafe: { w: 8.8, d: 13.4, h: 3.6, front: WIDE }, trattoria: { w: 9.2, d: 13.9, h: 3.7, front: WIDE }, steak: { w: 9.2, d: 13.6, h: 3.6, front: WIDE }, pub: { w: 8.9, d: 13.9, h: 3.5, front: WIDE },
    izakaya: { w: 9.2, d: 13, h: 3.45, front: WIDE }, lotus: { w: 9.5, d: 14, h: 3.6, front: WIDE }, spice: { w: 9, d: 12.5, h: 3.5, front: WIDE }, grill: { w: 9, d: 12, h: 3.7, front: WIDE }, scoop: { w: 6, d: 9, h: 3.3, front: SLIM },
    boutique: { w: 8.8, d: 12.4, h: 3.5, front: LOW }, street: { w: 9, d: 12.5, h: 3.6, front: LOW }
  };
  // A place whose real room was copied has one of its own, with an opening of its own (ROOM_OWN: read out of the packs by tools/build.py). front: besides what the others have, leaves: 2, posts: [x...], rails: [y...]: where the bars run; own: its frames and its door come with the room
  for (const k in ROOM_OWN) { const r = ROOM_OWN[k]; ROOM[k] = Object.assign({}, r, { front: Object.assign({}, WIDE, r.front) }); FRONTS.push(ROOM[k].front); }
  // By kitchen, the first that is named in it; what sells quickly over a counter has another room than what is brought to the table. Then by the kind of place, and a few by name, where the map says too little or the wrong thing
  const BY = [[/ice_cream|gelato|bubble_tea|juice|dessert|pretzel/, 'scoop'], [/burger|sandwich|chicken|hawaiian|salad|hot_dog/, 'grill'], [/sushi|japanese|ramen|korean/, 'izakaya'], [/chinese|taiwanese|vietnamese|thai|hot_pot|asian/, 'lotus'],
    [/indian|persian|pakistani|afghan|turkish|kebab|arab|mexican|latin|peruvian/, 'spice', 'grill'], [/pizza|mediterranean/, 'trattoria', 'grill'], [/italian|french|greek|spanish|tapas/, 'trattoria'], [/irish|british/, 'pub'], [/steak_house|seafood|american|fondue|breakfast|jewish/, 'steak']];
  const NAMED = { 'Momiji': 'izakaya', 'Niko Teriyaki': 'izakaya', 'Andiamo': 'trattoria', 'El Gaucho': 'steak', 'Cloud Food Court': 'lotus', 'City Soups': 'cafe', 'Letao': 'cafe', "Gilbert's on Main": 'cafe', 'Alanya Döner': 'spice', 'Sizzle and Crunch': 'lotus', 'Southern Glazer’s': null, "Southern Glazer's": null };
  const CLOTHES = {      // the map does not say what a shop sells
    boutique: ['American Bespoke', 'Clementine', 'Divalani', 'J. McLaughlin', "Ragamoffyn's", 'Seattle Thread Company', 'Minus Shop', 'Absolutely Fabulous Consignment Boutique', 'Ivy', 'LivSavvy', 'Styled With Claire', 'A Masquerade Costume', 'ABLAJ', 'Allen Edmonds', 'Anthropologie', 'Aritzia', 'Burberry', 'Canada Goose', 'Coach', 'Diva Lani', 'Free People', 'Gap', 'Hermès', 'Hugo Boss', 'Indochino', 'Jarbo', 'Kate Spade New York', 'La Ree', 'Madewell', 'Marine Layer', 'Max Mara', "Men's Wearhouse", 'Moncler', 'Nordstrom Rack', 'Prada', 'Rodd & Gunn', 'Suitsupply', 'Ted Baker', "Tod's", 'Tory Burch', 'UNTUCKit', 'Wolford', 'Trillium Custom Tailoring & Design', 'Forelsket'],
    street: ['Aloha Northwest', 'Alo', 'Beyond Yoga', 'Camper', 'Champs Sports', 'FP Movement', 'Foot Locker', 'Kids Foot Locker', 'Mephisto', 'Nike', 'The North Face', 'Title Nine', "Levi's", 'PacSun', 'American Eagle Outfitters', 'Buckle', 'Urbanity'] };
  const CLOTH = new Map(); for (const k in CLOTHES) for (const n of CLOTHES[k]) CLOTH.set(n, k);
  function roomOf(p) {
    if (p.lv) return null; const cloth = CLOTH.get(p.name); if (cloth && !p.am) return cloth; if (!p.am) return null; if (NAMED[p.name] !== undefined) return NAMED[p.name]; if (/bar|pub|lounge/.test(p.am)) return 'pub';
    const quick = p.am === 'fast_food', c = p.cu || ''; if (p.am === 'ice_cream') return 'scoop'; if (/coffee|bagel|donut|bakery|(^|;)(tea|cafe)/.test(c)) return 'cafe'; for (const [t, slow, fast] of BY) if (t.test(c)) return quick && fast ? fast : slow; return p.am === 'cafe' ? 'cafe' : quick ? 'grill' : 'steak';
  }
  const SMALLER = { trattoria: ['spice', 'grill'], lotus: ['izakaya', 'spice', 'grill'], steak: ['spice'], izakaya: ['spice', 'grill'], spice: ['grill'], pub: ['cafe'] }, LAST = 'scoop';      // where the building is too small for the room it should have: others that would do, and the smallest of all, before there is none

  // Where the fronts of a town go. D: its map, BLD: its buildings (P: the outline, outside on the right of each wall), paved: whether a spot is street
  // -> [{ poi, kind, room, b, i: the number of the wall, s: how far along it (m) the middle of the room is, lo, hi: the opening, to the left and right from there, hw: half its width, x, z: that spot, h: where the front looks, up: how high the floor is }, ...]
  const STEP = 0.25, REACH = 7, FAR = 16;      // a front is moved along its wall by no more than that from where its name is on the map (FAR: one with a room of its own, or that would find no place otherwise)
  function find(D, BLD, paved, town) {
    const by = new Map(BLD.map(b => [b.id, b])), walls = new Map(), list = [], out = [];
    for (const p of D.pois) {
      if (p.lv) continue; const b0 = by.get(p.b); if (!b0) continue; let best = null, bd = 2.5; for (const b of b0.shell ? BLD.filter(q => q.part === b0.id) : [b0]) if (!b.y0) b.P.forEach((a, i) => {      // (a building that is all parts: the wall is that of one of them)
         const c = b.P[(i + 1) % b.P.length], dx = c[0] - a[0], dz = c[1] - a[1], L = Math.hypot(dx, dz); if (L < 0.35) return; const h = Math.atan2(dz, -dx) / D2R; if (angDiff(h, p.h) > 40) return; const s = ((p.x - a[0]) * dx + (p.z - a[1]) * dz) / L, d = Math.hypot(p.x - a[0] - dx / L * clamp(s, 0, L), p.z - a[1] - dz / L * clamp(s, 0, L)); if (d < bd) { bd = d; best = { b, i, s: clamp(s, 0, L), L, a, dx: dx / L, dz: dz / L, h: (h + 360) % 360 }; } });
      if (!best) continue; const key = best.b.id + ':' + best.i, w = walls.get(key) || walls.set(key, Object.assign({ on: [], cut: [] }, best)).get(key), q = { p, s: best.s, w }; w.on.push(q); const L = like(town, p), kind = !L || L.room === undefined || L.room && !ROOM[L.room] ? roomOf(p) : L.room; if (kind) { q.kind = q.wish = kind; q.like = L; list.push(q); }
    }
    const stuff = new Map(), put = (x, z, r) => { const k = Math.floor(x / 8) + ',' + Math.floor(z / 8); (stuff.get(k) || stuff.set(k, []).get(k)).push([x, z, r]); };      // what stands about in the street (as the map has it: 50_props.js puts it there later)
    for (const t of D.trees) put(t[0], t[1], t[2] === 3 ? 0.5 : 0.3); for (const l of D.lamps) put(l[0], l[1], 0.25); for (const q of D.signs) put(q.x, q.z, 0.12); for (const q of D.benches) put(q[0], q[1], 0.7); for (const q of D.bins) put(q[0], q[1], 0.35); for (const q of D.racks) put(q[0], q[1], 0.7); for (const q of D.misc) if (q[0] !== 'hump') put(q[1], q[2], 0.4); for (const k of ['kiosks', 'busstops', 'art', 'freesigns', 'blades']) for (const q of D[k] || []) put(q.x, q.z, 0.4); for (const g of D.signals) for (const q of g.heads) put(q.x, q.z, 0.35);
    const inWay = (x0, z0, x1, z1, more) => { for (let i = Math.floor((Math.min(x0, x1) - 1) / 8); i <= Math.floor((Math.max(x0, x1) + 1) / 8); i++) for (let k = Math.floor((Math.min(z0, z1) - 1) / 8); k <= Math.floor((Math.max(z0, z1) + 1) / 8); k++) for (const [x, z, r] of stuff.get(i + ',' + k) || []) { const u = clamp(((x - x0) * (x1 - x0) + (z - z0) * (z1 - z0)) / ((x1 - x0) ** 2 + (z1 - z0) ** 2), 0, 1); if (Math.hypot(x - lerp(x0, x1, u), z - lerp(z0, z1, u)) < r + more) return true; } return false; };
    const at = (w, s, o) => [w.a[0] + w.dx * s + w.dz * o, w.a[1] + w.dz * s - w.dx * o];      // s along the wall, o out from it
    // the buildings about a wall, and what there is of walls behind it, near enough to run through a room there: seen from the wall, u along it, v into the building
    function round(w) {
      const x0 = Math.min(w.a[0], w.a[0] + w.dx * w.L) - 16, x1 = Math.max(w.a[0], w.a[0] + w.dx * w.L) + 16, z0 = Math.min(w.a[1], w.a[1] + w.dz * w.L) - 16, z1 = Math.max(w.a[1], w.a[1] + w.dz * w.L) + 16; w.near = BLD.filter(b => b.x0 < x1 && b.x1 > x0 && b.z0 < z1 && b.z1 > z0); w.seg = [];
      for (const b of w.near) if (!b.shell && (b.y0 || 0) < 4) { const P = b.P, n = P.length, Q = P.map(q => { const x = q[0] - w.a[0], z = q[1] - w.a[1]; return [x * w.dx + z * w.dz, z * w.dx - x * w.dz]; }); for (let i = 0; i < n; i++) { const a = Q[i], c = Q[(i + 1) % n]; if (Math.max(a[1], c[1]) > 0.3 && Math.min(a[1], c[1]) < 15 && Math.max(a[0], c[0]) > -5 && Math.min(a[0], c[0]) < w.L + 5) w.seg.push([a[0], a[1], c[0] - a[0], c[1] - a[1]]); } }
    }
    // whether a box of that size behind the wall is all inside the building: one spot of it is, and no wall runs through it, neither one of its own nor one of another building or part that stands in it
    function holds(w, s, W, d) {
      const c = at(w, s, -0.4); if (!inPoly(c[0], c[1], w.b.P)) return false; const u0 = s - W / 2, u1 = s + W / 2, v0 = 0.3, v1 = d + 0.45;
      for (const [a, b, p, q] of w.seg) { let t0 = 0, t1 = 1; if (Math.abs(p) < 1e-9) { if (a < u0 || a > u1) continue; } else { const e = (u0 - a) / p, f = (u1 - a) / p; t0 = Math.max(t0, Math.min(e, f)); t1 = Math.min(t1, Math.max(e, f)); } if (Math.abs(q) < 1e-9) { if (b < v0 || b > v1) continue; } else { const e = (v0 - b) / q, f = (v1 - b) / q; t0 = Math.max(t0, Math.min(e, f)); t1 = Math.min(t1, Math.max(e, f)); } if (t1 > t0 + 1e-6) return false; }
      return true;
    }
    // -> [[how far off, s, the wall], ...]. A single storey that is told lower than any shop is made as high as one
    const spots = (q, kind, w = q.w, s0 = q.s, far = 0) => { const R = ROOM[kind], hw = (R.front.glass[1] - R.front.glass[0]) / 2, res = [], b = w.b; if (w.L < hw * 2 + 0.7) return res; if ((b.lv || 1) < 2 && b.h < 3.95 && !b.shell && !(b.y0 > 0)) { b.h = 4.4; b.gf = 4.2; } if (Math.min(b.gf, b.h) < R.front.head + 0.2 || b.h < R.h + 0.2) return res; const dm = (R.front.door[0] + R.front.door[1]) / 2;
      if (!w.near) round(w);
      for (let k = 0; k <= 2 * (far || (ROOM_OWN[kind] ? FAR : REACH)) / STEP && res.length < 16; k++) {      // (outward from where the name is, a step to one side and a step to the other)
        const s = s0 + (k & 1 ? 1 : -1) * Math.ceil(k / 2) * STEP; if (s < hw + 0.35 || s > w.L - hw - 0.35 || w.on.some(o => o !== q && !o.kind && o.p.name !== q.p.name && Math.abs(o.s - s) < hw + 0.3) || far && w.cut.some(c => Math.abs(c.s - s) < c.hw + hw + 0.5) || !holds(w, s, R.w, R.d)) continue;
        const a = at(w, s + dm, 0.1), e = at(w, s + dm, 2.4); if (inWay(a[0], a[1], e[0], e[1], 0.42) || [0.6, 1.4, 2.2].some(o => { const c = at(w, s + dm, o); return w.near.some(x => c[0] > x.x0 && c[0] < x.x1 && c[1] > x.z0 && c[1] < x.z1 && inPoly(c[0], c[1], x.P)); })) continue; res.push([Math.abs(s - s0), s, w]);
      } return res.sort((x, y) => x[0] - y[0]); };
    const theWall = (b, i) => { const key = b.id + ':' + i; let w = walls.get(key); if (!w) { const a = b.P[i], c = b.P[(i + 1) % b.P.length], dx = c[0] - a[0], dz = c[1] - a[1], L = Math.hypot(dx, dz) || 1; walls.set(key, w = { on: [], cut: [], b, i, s: 0, L, a, dx: dx / L, dz: dz / L, h: (Math.atan2(dz, -dx) / D2R + 360) % 360 }); } return w; };
    // the walls of the same house round the corner from where its name is on the map: [[how far off, the wall, how far along it], ...]
    const besides = (q, far) => { const b0 = by.get(q.p.b), L = []; for (const b of b0.shell ? BLD.filter(x => x.part === b0.id) : [b0]) if (!b.y0) b.P.forEach((a, i) => { const c = b.P[(i + 1) % b.P.length], l = Math.hypot(c[0] - a[0], c[1] - a[1]); if (l < 5 || b === q.w.b && i === q.w.i) return; const w = theWall(b, i), s = clamp((q.p.x - a[0]) * w.dx + (q.p.z - a[1]) * w.dz, 0, l), d = Math.hypot(q.p.x - a[0] - w.dx * s, q.p.z - a[1] - w.dz * s); if (d < far && (far > 20 || angDiff(w.h, q.p.h) < 115)) L.push([d, w, s]); }); return L.sort((x, y) => x[0] - y[0]).slice(0, far > 20 ? 9 : 4); };
    // where it could go otherwise, when there is nothing for it where it should be: with a room much like its own, round the corner, farther along the wall, and at last with the smallest room of all
    const otherwise = (q, far) => { const eats = !/boutique|street/.test(q.wish), k0 = ROOM_OWN[q.wish] ? roomOf(q.p) : q.wish, kinds = [k0].concat(SMALLER[k0] || []).filter(k => ROOM[k]), A = [[0, q.w, q.s]].concat(besides(q, far)); for (const L of eats ? [kinds, [LAST]] : [kinds]) for (const [, w, s] of A) for (const k of L) { const S = spots(q, k, w, s, far); if (S.length) { q.kind = k; return S[0]; } } return null; };
    const told = q => { const f = ROOM_OWN[q.kind] && ROOM[q.kind].front.at, b = f && by.get(f.b); if (!b) return null; q.w = theWall(b, f.wall); q.told = 1; return [[0, f.s, q.w]]; };      // (a copied house stands where it stands: front.at = { b: which building, wall: which of its walls, s: how far along it the middle of the room is })
    for (const q of list) { q.at = told(q) || spots(q, q.kind); for (const k of ROOM_OWN[q.kind] ? [roomOf(q.p)].concat(SMALLER[roomOf(q.p)] || []) : SMALLER[q.kind] || []) if (!q.at.length && ROOM[k]) { const L = spots(q, k); if (L.length) { q.kind = k; q.at = L; } } }      // (own wall first)
    list.sort((a, b) => (b.told || 0) - (a.told || 0) || a.at.length - b.at.length || a.s - b.s);      // whoever has the least choice comes first
    const take = (q, [, s, w]) => {
      const R = ROOM[q.kind], hw = (R.front.glass[1] - R.front.glass[0]) / 2, c = at(w, s, 0), e = at(w, s + (R.front.door[0] + R.front.door[1]) / 2, 0.7), o = { id: q.p.name + '@' + Math.round(q.p.x) + ',' + Math.round(q.p.z), poi: q.p, kind: q.kind, wish: q.wish, room: R, b: w.b, i: w.i, s, hw, lo: R.front.glass[0], hi: R.front.glass[1], x: c[0], z: c[1], h: w.h, twin: !!q.told, up: (paved(e[0], e[1]) ? 0 : CURB) + 0.02, like: q.like, frame: frameOf(q.kind, q.p.name, q.like), dx: w.dx, dz: w.dz, a: w.a };
      o.top = o.up + R.front.head + 0.08; o.kindN = flatOf(R.front, o.frame.make); w.cut.push(o); out.push(o);
      if (o.twin) for (const [i, a, b] of R.front.cuts || []) theWall(w.b, i).cut.push({ s: (a + b) / 2, hw: (b - a) / 2 - 0.4 });      // (a copied house has more of the walls than its opening, and round the corner too: nobody else's front goes there. They are taken first)
    }, late = [];
    for (const q of list) { const R = ROOM[q.kind], hw = (R.front.glass[1] - R.front.glass[0]) / 2, got = q.told ? q.at[0] : q.at.find(([, s, w]) => !w.cut.some(c => Math.abs(c.s - s) < c.hw + hw + 0.5)); if (got) take(q, got); else late.push(q); }
    for (const far of [FAR, 60]) for (const q of late) if (!q.on) { const got = otherwise(q, far); if (got) { q.on = 1; take(q, got); } }      // (60: the shops inside of a mall, whose names all stand at its corners on the map)
    return out;
  }
  // Writing on a sign, the flat one on the wall (40_buildings.js) as well as what the letters of the real one are cut from (87_inside_sign.js). L: its lines; o: { x, y: the middle of the first, px: how large, sub: how large the others are beside it, k: how far apart the letters stand (parts of their size), most: how wide it may be, font: size -> font }
  function write(g, L, o) {
    g.textBaseline = 'middle'; let y = o.y; L.forEach((s, i) => {
      const px = o.px * (i ? o.sub || 0.5 : 1), gap = (o.k || 0) * px; g.font = o.font(px); const w = g.measureText(s).width + gap * (s.length - 1), q = Math.min(1, o.most / w); g.save(); g.translate(o.x, y); g.scale(q, 1); g.textAlign = 'center';
      if (!gap) g.fillText(s, 0, 0); else { g.textAlign = 'left'; [...s].forEach((c, j, A) => g.fillText(c, g.measureText(A.slice(0, j + 1).join('')).width - g.measureText(c).width + gap * j - w / 2, 0)); } g.restore(); y += o.px * (i ? (o.sub || 0.5) * 1.2 : 0.62 + (o.sub || 0.5) * 0.62);
    });
  }
  // How long a line is in letters that are still on their way (parts of its size), so that there is room for it when they come. By the kind of letter, and how wide that lettering runs
  const RUN = { playfair: 1.03, playfairI: 0.9, cormorant: 0.98, cormorantI: 0.9, josefin: 0.94, josefinB: 0.98, oswald: 0.72, caveat: 0.86, pacifico: 0.94, slab: 1.08, mincho: 1.02, mont: 1.14, montL: 1.08, inter: 1.06, round: 1.06, anton: 0.76, bebas: 0.74, didone: 1.0, engraved: 1.22, dancing: 0.86, limel: 1.06 }, wide = (s, face) => [...s].reduce((q, c) => q + (/[iljtfI1.,'’|!:· ]/.test(c) ? 0.29 : /[mwMW&]/.test(c) ? 0.86 : /[A-Z]/.test(c) ? 0.67 : 0.53), 0) * (RUN[face] || 1);
  // What the picture of a room behind a flat front (42_facade.js) is tinted with, so that it goes with the colors that place has: how much more or less light its walls, floor and the rest give back than those of the room the picture was taken in
  const SHARE = { wall: 0.34, wall2: 0.12, floor: 0.20, ceil: 0.10, panel: 0.07, wood: 0.08, front: 0.05, seat: 0.04 }, lin = h => { const c = C(hex(h)); return [c.r, c.g, c.b]; };
  // which picture of its room a place shows: of most rooms there are two, in other colors and with other guests
  // (a copy of a real one that has no picture of its own shows that of the room its kitchen would have)
  const shot = o => { const R = WINDOWS.rooms || {}, k = R[o.kind] || !ROOM_OWN[o.kind] || !o.poi ? o.kind : roomOf(o.poi) || 'cafe', b = R[k + '2']; return b && hashStr(o.id + 'shot') < 0.5 ? b : R[k] || null; };
  function tint(o) {
    const w = shot(o), l = o.like && o.like.look, a = [0, 0, 0], b = [0, 0, 0]; if (!w || !l || o.kind !== o.wish) return [1, 1, 1];
    for (const s in SHARE) { const q = w.slots[s]; if (!q) continue; const v = l[s], c = v === undefined ? q[1] : typeof v === 'string' ? lin(v).map((x, i) => x * q[0][i]) : lin(v.tint || v.color || '#ffffff').map((x, i) => x * ((v.lib ? WINDOWS.libs[v.lib] : q[0]) || q[0])[i]); for (let i = 0; i < 3; i++) { a[i] += SHARE[s] * c[i]; b[i] += SHARE[s] * q[1][i]; } }
    const warm = l.warm ? lin(l.warm) : [1, 1, 1], y = warm[0] * 0.2126 + warm[1] * 0.7152 + warm[2] * 0.0722, k = Math.sqrt(l.lamps || 1); return a.map((x, i) => clamp(x / Math.max(b[i], 1e-3) * lerp(1, warm[i] / y, 0.5) * k, 0.3, 2.4));
  }
  // the same opening, asked by whoever builds on that wall: whether something at the spot s along wall i of building b, half as wide as w, would be in it
  const inOpening = (b, i, s, w = 0) => (b.open || []).find(o => o.i === i && (o.span ? s > o.s + o.span[0] - w && s < o.s + o.span[1] + w : s > o.s + o.lo - w && s < o.s + o.hi + w)) || null;
  return { ROOM, FRONTS, PANES, hex, like, wallOf, roomOf, find, inOpening, tint, shot, write, wide, lettered: false };      // (lettered: whether the lettering of the places has come, 87_print.js)
})();
