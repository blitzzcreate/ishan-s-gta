// =====================================================================================
// Navigation: choose a place to eat, then follow arrows painted on the road to it.
// Routes run over the lane graph the traffic uses, so they respect one-way streets and
// turn restrictions. Places, their types and cuisines come from the map export.
//   NAV.go({ name, x, z, h, ... })   arrows to a place. town: the town it is in, when that is not the one being played (the way there goes over the roads between the towns,
//                    and carries on when the town changes on the way); with no x and z it is that town itself, and ends where its streets begin. rail: the way goes by
//                    the 2 Line, so the arrows lead to the station here, and on from the other one after the ride. quiet: nothing is said on arriving. bare: no pin, no ring.
//                    inside: a store of the mall (37_mall.js: MALL.stores): by car the way goes to the entrance that is best for it, on foot in through the door, along the walks and up the escalators. square: the mall itself (NAV.square), whichever entrance is nearest
// =====================================================================================
const NAV = (() => {
  let lanes = TRAF.lanes, conn = TRAF.connector;   // the streets are those of the town in play (retown)
  const nice = s => { s = s.replace(/_/g, ' '); return s.charAt(0).toUpperCase() + s.slice(1); };
  const TYPE = { restaurant: 'Restaurant', fast_food: 'Quick bite', cafe: 'Café', ice_cream: 'Ice cream', bar: 'Bar', pub: 'Pub', hookah_lounge: 'Lounge' };
  const norm = s => s.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase();
  const ALSO = { sushi: 'japanese', gelato: 'ice cream dessert', coffee_shop: 'coffee', bubble_tea: 'boba', sandwich: 'sandwiches subs', kebab: 'kabob' };
  // The clothes stores one can walk into are in the list as well (37_places.js), told by what they sell (37_likeness.js)
  const SELLS = { women: 'Women’s clothes', men: 'Men’s clothes', suits: 'Suits', denim: 'Denim', sport: 'Sportswear', outdoor: 'Outdoor clothes', sneakers: 'Sneakers', shoes: 'Shoes', bridal: 'Bridal wear', kids: 'Kids’ clothes', bags: 'Bags' };
  const storesOf = () => new Map((OPENINGS || []).map(o => [o.poi, PLACES.roomOf(o.poi)]).filter(q => q[1] === 'boutique' || q[1] === 'street'));
  // the stores inside the mall, each once, though a department store has a door on every level; two shops that are one store in there under both names
  const FEST = 'santa santas workshop christmas holiday lights reindeer snowflake', mallOf = (D, town) => { const had = new Set(), L = []; for (const o of MALL.shops(town, D)) { if (had.has(o.front.store)) continue; had.add(o.front.store); const p = o.poi, l = o.like, up = o.front.level > 1 ? ', level ' + o.front.level : ''; for (const name of [p.name, ...o.also]) {
    const cu = (p.cu || '').split(';').filter(Boolean), sub = p.am ? cu.length ? nice(cu[0]) : TYPE[p.am] || 'Food and drink' : o.front.store === 'snowflake_lane_factory' ? 'Santa’s workshop' : o.sells || SELLS[l && l.stock] || 'Clothes', key = norm([name, o.front.name, sub, 'bellevue square mall inside level ' + o.front.level, cu.join(' ').replace(/_/g, ' '), cu.map(c => ALSO[c] || '').join(' '), p.am ? p.k === 'food' ? 'restaurant' : 'coffee' : 'store shop', o.sells ? '' : 'clothes clothing fashion', o.front.store === 'snowflake_lane_factory' ? FEST : ''].join(' ')).replace(/[^a-z0-9 ]+/g, ' ');
    L.push({ name, id: town + '/' + name + '@mall', town, k: p.am ? p.k : 'shop', sub: sub + ' · Bellevue Square' + up, key, words: key.split(/\s+/).filter(Boolean), x: p.x, z: p.z, h: p.h, poi: p, inside: o, tgt: null, far: null, air: 0 }); } } return L; };
  // The mall itself, as one place: it is in the list of every town, under its own name
  let sq = null; const square = () => { if (sq || !MALL.on || !TOWN_DATA[MALL.TOWN]) return sq; const n = new Set(MALL.shops(MALL.TOWN, TOWN_DATA[MALL.TOWN]).map(o => o.front.store)).size, key = norm('bellevue square mall shopping center centre stores shops shop ' + (MALL.fest ? FEST : ''));
    return sq = { name: 'Bellevue Square', id: MALL.TOWN + '/Bellevue Square', town: MALL.TOWN, k: 'mall', sub: 'Shopping mall · ' + n + ' stores', key, words: key.split(/\s+/).filter(Boolean), x: MALL.x, z: MALL.z, h: 270, square: true, tgt: null, far: null, air: 0 }; };
  const placesOf = (D, town, stores = storesOf()) => D.pois.filter(p => (p.k === 'food' || p.k === 'cafe' || p.k === 'bar' || stores.has(p)) && MALL.keeps(p)).map(p => {
    if (stores.has(p)) { const l = PLACES.like(town, p), sub = SELLS[l && l.stock] || 'Clothes', key = norm(p.name + ' ' + sub + ' clothes clothing store shop fashion ' + (stores.get(p) === 'street' ? 'shoes sneakers sportswear' : 'boutique')).replace(/[^a-z0-9 ]+/g, ' '); return { name: p.name, id: town === 'kirkland' ? p.name : town + '/' + p.name, town, k: 'shop', sub, key, words: key.split(/\s+/).filter(Boolean), x: p.x, z: p.z, h: p.h, poi: p, tgt: null, far: null, air: 0 }; }
    const cu = (p.cu || '').split(';').filter(Boolean), sub = cu.length ? nice(cu[0]) : (TYPE[p.am] || 'Food and drink');
    const key = norm([p.name, sub, cu.join(' ').replace(/_/g, ' '), cu.map(c => ALSO[c] || '').join(' '), (p.am || '').replace(/_/g, ' '), p.am === 'cafe' && !cu.length ? 'coffee' : '', p.am === 'ice_cream' ? 'dessert' : '', p.k === 'bar' ? 'bar pub drinks' : p.k === 'food' ? 'restaurant' : ''].join(' ')).replace(/[^a-z0-9 ]+/g, ' ');
    return { name: p.name, id: town === 'kirkland' ? p.name : town + '/' + p.name, town, k: p.k, sub, key, words: key.split(/\s+/).filter(Boolean), x: p.x, z: p.z, h: p.h, poi: p, tgt: null, far: null, air: 0 };
  }).concat(mallOf(D, town), town === MALL.TOWN && square() ? [square()] : []);
  // the door of a place that can be entered (37_places.js) -> where it is and which way it looks, or null
  const doorOf = pl => { if (pl && pl.door) return pl.door; if (pl && pl.inside) { const o = pl.inside, { f, u0, u1 } = MALL.entry(o.front), a = MALL.from(f, (u0 + u1) / 2, 0), [x, z] = MALL.toTown(...a); return { x, z, h: o.h + f.h - o.front.h, y: o.up }; } const L = pl && pl.poi && TOWNS[pl.town || TOWN.id] && TOWNS[pl.town || TOWN.id].x.OPENINGS, o = L && L.find(q => q.poi === pl.poi); if (!o) return null; const f = o.room.front, g = f.gate || { a: [f.door[0], 0], b: [f.door[1], 0] }, x = (g.a[0] + g.b[0]) / 2, y = (g.a[1] + g.b[1]) / 2; return { x: o.x + o.dx * x - o.dz * y, z: o.z + o.dz * x + o.dx * y, h: o.h - Math.atan2(g.b[1] - g.a[1], g.b[0] - g.a[0]) / D2R }; };      // (a door on a slant: 87_inside.js, gate)
  TOWN_MADE.push(t => { if (t.id === MALL.TOWN) MALL.stores(t.id, t.D); }); TOWN_MADE.push(t => { if (t.id === MALL.TOWN) MALL.net(); });      // (behind the loading screen, a piece at a time)
  let places = TOWN.places = placesOf(D, TOWN.id);
  const GROUPS = [['mall', 'Shopping mall'], ['food', 'Restaurants'], ['cafe', 'Coffee, tea and dessert'], ['bar', 'Bars and pubs'], ['shop', MALL.on ? 'Stores' : 'Clothes stores'], ['home', 'Homes'], ['away', 'Other towns']];
  const fmt = m => { const ft = m * 3.281; return ft < 500 ? Math.max(10, Math.round(ft / 10) * 10) + ' ft' : Math.max(0.1, m / 1609.34).toFixed(1) + ' mi'; };
  const feet = m => { const ft = Math.max(10, Math.round(m * 3.281 / 10) * 10); return ft < 2640 ? ft.toLocaleString('en-US') + ' ft' : (m / 1609.34).toFixed(1) + ' mi'; };   // finer steps for the list
  const el = { nav: $('nav'), i: $('navI'), a: $('navA'), b: $('navB'), pick: $('pick'), list: $('pickL'), x: $('pickX'), q: $('pickQ'), c: $('pickC'), n: $('pickN') };
  const ICON = {
    up: '<path d="M12 20V5"/><path d="M6 11l6-6 6 6"/>',
    right: '<path d="M7 20v-7a4 4 0 0 1 4-4h8"/><path d="M15 5l4 4-4 4"/>',
    left: '<path d="M17 20v-7a4 4 0 0 0-4-4H5"/><path d="M9 5L5 9l4 4"/>',
    uturn: '<path d="M7 20V10a5 5 0 0 1 10 0v5"/><path d="M13.5 11.5L17 15l3.5-3.5"/>',
    fork: '<svg viewBox="0 0 24 24"><path d="M7 3v6a2.5 2.5 0 0 0 5 0V3M9.5 3v18M17 21V3c-2.2 1.2-3.2 4-3.2 7.500h3.200"/></svg>',
    pin: '<path d="M12 21s-6-5.2-6-10a6 6 0 0 1 12 0c0 4.8-6 10-6 10z"/><circle cx="12" cy="11" r="2.2"/>',
    train: '<rect x="6" y="3" width="12" height="14" rx="3.5"/><path d="M6 11h12M9 14h.01M15 14h.01M9 17l-2.5 4M15 17l2.5 4"/>'
  };

  // ----------------------------------------------------------------------------- routing
  function onLane(L, x, z) {   // closest point of a lane's centre line: distance, position along it, heading there
    let bd = 1e9, bs = 0, bh = 0; const Q = L.pts;
    for (let i = 0; i + 1 < Q.length; i++) { const a = Q[i], b = Q[i + 1], dx = b[0] - a[0], dz = b[1] - a[1], L2 = dx * dx + dz * dz || 1, t = clamp(((x - a[0]) * dx + (z - a[1]) * dz) / L2, 0, 1), d = Math.hypot(x - a[0] - dx * t, z - a[1] - dz * t); if (d < bd) { bd = d; bs = L.cum[i] + Math.sqrt(L2) * t; bh = hdgOf(a, b); } }
    return { d: bd, s: bs, hd: bh };
  }
  // An entrance of the mall lies on a drive that no traffic uses (lots, below): from the spot on it that is nearest to the entrance back along the drive to the streets, by up to three ways -> as targets, but with a tail: what is still to be driven after the street
  function ends(g, town) {
    if (g.tgt) return g.tgt; const N = lots(town), back = town.back || (town.back = (() => { const m = new Map(); for (const n of N) for (const o of n.to) (m.get(o) || m.set(o, []).get(o)).push(n); return m; })()), far = new Map(), next = new Map(), done = new Set(), out = []; let u = null, bd = 30, m = 0;
    for (const n of N) { const d = Math.hypot(n.x - g.x, n.z - g.z); if (d < bd) { bd = d; u = n; } } if (!u) return g.tgt = null; const last = u; far.set(u, 0);
    for (let left = 3; u && left && m < 700;) {
      done.add(u); const A = lanes.filter(L => u.x > L.bb[0] - 22 && u.x < L.bb[2] + 22 && u.z > L.bb[1] - 22 && u.z < L.bb[3] + 22).map(L => [L, onLane(L, u.x, u.z)]), E = new Set(A.filter(q => q[1].d < 7).map(q => q[0].e)), L = A.filter(q => q[1].d < 22 && E.has(q[0].e));
      if (L.length) { const tail = []; for (let n = u; n; n = next.get(n)) tail.push([n.x, n.z]); for (const [l, q] of L) { const p = pointAt(l.pts, l.cum, q.s); out.push({ L: l, s: clamp(q.s, l.s0, l.s1), x: p[0], z: p[1], hd: p[2], d: 0, right: true, pen: m + q.d, tail, off: m }); } left--; }
      else for (const n of back.get(u) || []) { const d = m + Math.hypot(u.x - n.x, u.z - n.z); if (!(far.get(n) <= d)) { far.set(n, d); next.set(n, u); } }
      u = null; m = 1e9; for (const [n, d] of far) if (d < m && !done.has(n)) { m = d; u = n; }
    }
    g.spot = last; return g.tgt = out.length ? out : null;
  }
  // the entrance for a store: the one from which one has the least to walk, all things considered (by car: a hundred meters more to drive are nothing against as many to walk)
  const walksOf = o => { if (!o.walks) { const L = MALL.shops(MALL.TOWN, TOWN_DATA[MALL.TOWN]), W = MALL.gates.map(g => { const [a, b] = MALL.toHall(g.x - Math.sin(g.h * D2R), g.z - Math.cos(g.h * D2R)); return MALL.far([a, b, 0], L); }); L.forEach((q, i) => { q.walks = W.map(w => w[i]); }); } return o.walks; };
  // (a department store may have more than one way in on a level: whichever is nearest then)
  const same = o => o.same || (o.same = MALL.shops().filter(q => q.front.store === o.front.store && q.front.level === o.front.level)), swap = (pl, q) => { if (q && pl.inside !== q) Object.assign(pl, { inside: q, x: q.poi.x, z: q.poi.z, h: q.poi.h }); }, gateOf = pl => MALL.gates.map((g, i) => Math.min(...same(pl.inside).map(q => walksOf(q)[i])));
  function byCar(pl) {         // -> the same place, but where one stops for it
    const T = TOWNS[pl.town]; if (!T) return pl;
    if (pl.square) { const L = MALL.gates.filter(g => pl.town === TOWN.id ? ends(g, T) : inTown(pl.town, () => ends(g, T))), m = L[0]; return m ? Object.assign({}, pl, { x: m.x, z: m.z, h: m.h, gates: L, store: pl, tgt: L.flatMap(g => g.tgt.map(t => Object.assign({}, t, { g, pen: t.pen + (g === m ? 0 : 60) }))) }) : pl; }      // (whichever entrance is nearest by road, but rather the main one, which is the first)
    const W = gateOf(pl), L = MALL.gates.map((g, i) => [g, W[i]]).filter(([g]) => pl.town === TOWN.id ? ends(g, T) : inTown(pl.town, () => ends(g, T))).sort((a, b) => a[1] - b[1]); if (!L.length) return pl; const g = L[0][0]; return Object.assign({}, pl, { x: g.x, z: g.z, h: g.h, y: undefined, gate: g, tgt: g.tgt, inside: null, store: pl });
  }
  function targets(pl) {       // places on nearby streets where you could pull up, with a cost for the far kerb
    if ((pl.inside || pl.square) && !pl.tgt) pl.tgt = byCar(pl).tgt; if (pl.tgt) return pl.tgt; const all = [];
    for (const L of lanes) {
      if (L.len < 12) continue; const q = onLane(L, pl.x, pl.z), s = clamp(q.s, Math.min(L.s0 + 1.5, L.len / 2), Math.max(L.s1 - 1.5, L.len / 2)), pt = pointAt(L.pts, L.cum, s);
      const f = fwd(pt[2]); all.push({ L, s, x: pt[0], z: pt[1], hd: pt[2], d: Math.hypot(pt[0] - pl.x, pt[1] - pl.z), right: f[0] * (pl.z - pt[1]) - f[1] * (pl.x - pt[0]) <= 0 });
    }
    all.sort((m, n) => m.d - n.d); const d0 = all.length ? all[0].d : 0;
    return pl.tgt = all.filter(t => t.d < d0 + 14).slice(0, 5).map(t => Object.assign(t, { pen: (t.d - d0) * 3 + (t.right ? 0 : 25) }));
  }
  function starts() {          // lanes under the car: the one it faces along, and the opposite one at a cost (turning round)
    const hd = P.h / D2R; let a = null, b = null;
    for (const L of lanes) { const q = onLane(L, P.x, P.z); if (q.d > 45) continue; const opp = angDiff(hd, q.hd) > 100, c = { L, s: q.s, d: q.d, opp, base: q.d * 1.5 + (opp ? 60 : 0) }; if (opp) { if (!b || q.d < b.d) b = c; } else if (!a || q.d < a.d) a = c; }
    const S = [a, b].filter(Boolean), d = Math.min(...S.map(c => c.d)), W = d > 15 ? ways(hd, S.length ? 4 : 25) : S; return W.length ? W : S;      // (d: no end of it with no lane at all)
  }
  // the driveways and parking lots of a town: points every few meters along all the roads there are, and to which of the others one can go on from each
  function lots(town) {
    if (town.ways) return town.ways; const N = [], by = new Map(), at = (x, z) => Math.floor(x / 4) * 4096 + Math.floor(z / 4);
    town.D.roads.forEach((r, k) => { let last = null; const put = (x, z) => { const n = { x, z, k, to: [] }, c = at(x, z); if (last) { last.to.push(n); if (!r.oneway) n.to.push(last); } N.push(last = n); (by.get(c) || by.set(c, []).get(c)).push(n); }, Q = pairs(r.pts); Q.forEach((p, i) => { const a = Q[i - 1], m = a ? Math.ceil(Math.hypot(p[0] - a[0], p[1] - a[1]) / 4) : 1; for (let j = 1; j < m; j++) put(lerp(a[0], p[0], j / m), lerp(a[1], p[1], j / m)); put(p[0], p[1]); }); });
    for (const n of N) for (let i = -1; i < 2; i++) for (let j = -1; j < 2; j++) for (const o of by.get(at(n.x + i * 4, n.z + j * 4)) || []) if (o.k !== n.k && Math.hypot(o.x - n.x, o.z - n.z) < 3) n.to.push(o); return town.ways = N;
  }
  // from one of them (not farther than r meters from its middle) with no street right there that the traffic uses: along it to the nearest such streets, by up to three ways out
  function ways(hd, r) {
    const out = [], far = new Map(), from = new Map(), done = new Set(); let u = null, bd = r, m = 0; for (const n of lots(TOWN)) { const d = Math.hypot(n.x - P.x, n.z - P.z); if (d < bd) { bd = d; u = n; } } far.set(u, 0);
    for (let left = 3; u && left && m < 500;) {
      done.add(u); const A = lanes.map(L => [L, onLane(L, u.x, u.z)]), E = new Set(A.filter(q => q[1].d < 7).map(q => q[0].e)), L = A.filter(q => q[1].d < 22 && E.has(q[0].e));      // (a street, and then its lanes both ways)
      if (L.length) { const lead = []; for (let n = u; n; n = from.get(n)) lead.unshift([n.x, n.z]); const opp = lead.length > 1 && angDiff(hd, hdgOf(lead[0], lead[1])) > 100; for (const [l, q] of L) out.push({ L: l, s: q.s, d: 0, opp, lead, off: m, base: m + q.d + (opp ? 60 : 0) }); left--; }
      else for (const n of u.to) { const d = m + Math.hypot(n.x - u.x, n.z - u.z); if (!(far.get(n) <= d)) { far.set(n, d); from.set(n, u); } }
      u = null; m = 1e9; for (const [n, d] of far) if (d < m && !done.has(n)) { m = d; u = n; }
    }
    return out;
  }
  function spread(S) {         // shortest driving distance from the car to the start of every lane
    const dist = new Float64Array(lanes.length).fill(1e9), prev = new Int32Array(lanes.length).fill(-99), done = new Uint8Array(lanes.length);
    const relax = (from, base, A) => { for (const M of A.next) { const c = conn(A, M), nd = base + c.len + (c.turn > 50 ? 6 : 0); if (nd < dist[M.idx]) { dist[M.idx] = nd; prev[M.idx] = from; } } };
    S.forEach((c, i) => relax(-1 - i, c.base + Math.max(0, c.L.s1 - c.s), c.L));
    for (;;) { let u = -1, bd = 1e9; for (let i = 0; i < lanes.length; i++) if (!done[i] && dist[i] < bd) { bd = dist[i]; u = i; } if (u < 0) break; done[u] = 1; const A = lanes[u]; relax(u, bd + Math.max(0, A.s1 - A.s0), A); }
    return { dist, prev };
  }
  function reach(S, sp, tg) {  // cost of driving to a stopping point, how the route begins, and the metres actually driven
    let cost = 1e9, direct = -1, m = 0;
    S.forEach((c, i) => { if (tg.L === c.L && tg.s > c.s - 1) { const k = c.base + Math.max(0, tg.s - c.s); if (k < cost) { cost = k; direct = i; m = k - c.base + (c.off || 0); } } });
    const via = sp.dist[tg.L.idx] + Math.max(0, tg.s - tg.L.s0);
    if (via < cost) { cost = via; direct = -1; let i = tg.L.idx; while (i >= 0) i = sp.prev[i]; m = i > -50 ? via - S[-1 - i].base + (S[-1 - i].off || 0) : via; }
    return { cost, direct, m };
  }
  function best(S, sp, pl) { let b = null; for (const tg of targets(pl)) { const rc = reach(S, sp, tg); if (rc.cost > 1e8) continue; const tot = rc.cost + tg.pen; if (!b || tot < b.tot) b = { tg, rc, tot }; } return b; }
  function slice(L, a, b) { const out = [pointAt(L.pts, L.cum, a)]; for (let i = 0; i < L.pts.length; i++) if (L.cum[i] > a + 0.05 && L.cum[i] < b - 0.05) out.push(L.pts[i]); out.push(pointAt(L.pts, L.cum, b)); return out; }
  // from the car straight to an entrance, if it stands on that drive already, or on a parking lot that hangs together with it
  function drive(g) {
    if (!g.spot || lanes.some(L => onLane(L, P.x, P.z).d < 8)) return null; let u = null, bd = 12; for (const n of lots(TOWN)) { const d = Math.hypot(n.x - P.x, n.z - P.z); if (d < bd) { bd = d; u = n; } } if (!u) return null; const far = new Map([[u, 0]]), from = new Map(), done = new Set(); let m = 0;
    while (u && u !== g.spot && m < 450) { done.add(u); for (const n of u.to) { const d = m + Math.hypot(n.x - u.x, n.z - u.z); if (!(far.get(n) <= d)) { far.set(n, d); from.set(n, u); } } u = null; m = 1e9; for (const [n, d] of far) if (d < m && !done.has(n)) { m = d; u = n; } } if (u !== g.spot) return null;
    const pts = [[P.x, P.z]]; for (let n = u, i = pts.length; n; n = from.get(n)) pts.splice(i, 0, [n.x, n.z]); if (pts.length < 3) return null; const cum = cumLen(pts), len = cum[cum.length - 1], n = pts.length, turns = []; for (let i = 1; i + 1 < n; i++) { const a = ((hdgOf(pts[i], pts[i + 1]) - hdgOf(pts[i - 1], pts[i]) + 540) % 360) - 180; if (Math.abs(a) > 35) turns.push({ s: cum[i], ang: a, name: '', from: '' }); }
    return { pts, cum, len, turns, end: { x: pts[n - 1][0], z: pts[n - 1][1], hd: hdgOf(pts[n - 2], pts[n - 1]), right: true }, opp: angDiff(P.h / D2R, hdgOf(pts[0], pts[2])) > 100, marks: [] };
  }
  function planIn(pl, S = starts()) {      // in the streets of one town
    if (pl.gate) { const R = drive(pl.gate); if (R) return R; } if (pl.gates) { let b = null; for (const g of pl.gates) { const R = drive(g); if (R && (!b || R.len < b.len)) { b = R; b.gate = g; } } if (b) return b; }
    if (!S.length) return null;
    const sp = spread(S), bt = best(S, sp, pl); if (!bt) return null;
    const tg = bt.tg, rc = bt.rc; let seq, st;
    if (rc.direct >= 0) { st = S[rc.direct]; seq = [st.L]; }
    else { seq = []; let i = tg.L.idx; for (; i >= 0; i = sp.prev[i]) seq.unshift(lanes[i]); if (i < -50) return null; st = S[-1 - i]; seq.unshift(st.L); }
    const pts = [], turns = []; let len = 0;
    const add = q => { for (const p of q) { const l = pts[pts.length - 1]; if (l) { const d = Math.hypot(p[0] - l[0], p[1] - l[1]); if (d < 0.05) continue; len += d; } pts.push([p[0], p[1]]); } };
    if (st.lead) { add(st.lead); const n = pts.length; turns.push({ s: len, ang: ((pointAt(st.L.pts, st.L.cum, st.s)[2] - (n > 1 ? hdgOf(pts[n - 2], pts[n - 1]) : P.h / D2R) + 540) % 360) - 180, name: st.L.e.name || '', from: '' }); }
    seq.forEach((L, k) => {
      const last = k === seq.length - 1, a = k === 0 ? Math.min(st.s, L.s1) : L.s0, b = last ? tg.s : L.s1;
      if (b > a + 0.05) add(slice(L, a, b));
      if (!last) { const M = seq[k + 1], c = conn(L, M), hA = pointAt(L.pts, L.cum, L.s1)[2], hB = pointAt(M.pts, M.cum, M.s0)[2]; turns.push({ s: len, ang: ((hB - hA + 540) % 360) - 180, name: M.e.name || '', from: L.e.name || '' }); add(c.pts); }
    });
    if (tg.tail) { const p = pts[pts.length - 1] || [tg.x, tg.z], q = tg.tail[0], r = tg.tail[1] || q; turns.push({ s: len, ang: ((hdgOf(q, r) - tg.hd + 540) % 360) - 180, name: 'the drive along the mall', from: '' }); add([q]); add(tg.tail); const e = pts[pts.length - 1], b = pts[pts.length - 2] || p; tg.end = { x: e[0], z: e[1], hd: hdgOf(b, e), right: true }; }      // (down the drive to an entrance)
    if (pts.length < 2) pts.push([tg.x, tg.z], [tg.x + 0.1, tg.z]);
    if (pl.train) {      // to a station: off the lane at the end, right up to the sign at the curb, on whichever side of the street that is
      for (let cut = 9; pts.length > 1 && cut > 0;) { const a = pts[pts.length - 1], b = pts[pts.length - 2], d = Math.hypot(a[0] - b[0], a[1] - b[1]); if (d > cut) { pts[pts.length - 1] = [lerp(a[0], b[0], cut / d), lerp(a[1], b[1], cut / d)]; break; } if (pts.length === 2) break; pts.pop(); cut -= d; }
      pts.push([pl.x, pl.z]);
    }
    const cum = cumLen(pts);
    return { pts, cum, len: cum[cum.length - 1], turns, end: pl.train ? Object.assign({}, tg, { x: pl.x, z: pl.z }) : tg.tail ? Object.assign({}, tg, tg.end) : tg, opp: st.opp, marks: [], gate: tg.g };
  }
  // ---- and from one town to another
  const inTown = (id, f) => { const a = lanes, b = conn, T = TOWNS[id].x.TRAF; lanes = T.lanes; conn = T.connector; try { return f(); } finally { lanes = a; conn = b; } };
  function roads(to) {         // the roads to drive to another town, one after the other (null: they are closed)
    const got = { [TOWN.id]: [] }, todo = [TOWN.id]; while (todo.length) { const a = todo.shift(); if (a === to) return got[a]; for (const q of LINKS.of(a)) if (!got[q.to] && !CITY.barred(q)) { got[q.to] = got[a].concat(q); todo.push(q.to); } } return null;
  }
  const other = q => LINKS.of(q.to).find(a => a.L === q.L);
  function onRoad(q, out) {    // the spot on a road just past where the towns are changed, on the lane out of this town, or into it: the same spot from either side
    const M = lanes.find(L => L.link === q && !!L.out === out); if (!M) return null; const [a, b] = q.L.join[M.dir], n = M.pts.length - 1, u = (q.L.swap + (out === !!q.end ? -16 : 16) - a) / (b - a) * n, i = Math.min(n - 1, Math.floor(u)), s = M.cum[i] + (M.cum[i + 1] - M.cum[i]) * (u - i), p = pointAt(M.pts, M.cum, s);
    return { L: M, s, x: p[0], z: p[1], hd: p[2], d: 0, right: true, pen: 0, opp: false, base: 0 };
  }
  const tip = g => { const p = pointAt(g.L.pts, g.L.cum, g.L.s1); return Object.assign({}, g, { s: g.L.s1, x: p[0], z: p[1], hd: p[2] }); };      // the end of that lane: where the streets begin
  // The whole way, in the meters of the town being played. Each leg of it is reckoned in the streets of its own town (id; dx, dz: from the meters used here to that town's own; s0: how
  // far along the way it begins); at: where the car leaves each road for the streets of the next town
  function plan(pl) {
    const to = pl.town || TOWN.id; if (to === TOWN.id) { if (pl.x !== undefined) return planIn(pl); const g = LINKS.me && onRoad(LINKS.me.q, false); return g && planIn({ tgt: [tip(g)] }); }      // (only the town, and the car is still out on the road into it: to the end of that)
    const Q = roads(to); if (!Q) return null; const legs = [], at = []; let S = starts(), id = TOWN.id, dx = 0, dz = 0, len = 0;
    for (const q of Q) {
      const R = inTown(id, () => { const g = onRoad(q, true); return g && planIn({ tgt: [g] }, S); }), q2 = other(q); if (!R) return null; legs.push({ R, dx, dz, id, s0: len }); if (!TOWNS[q.to]) { id = ''; break; }      // (a test page has not built that town yet: as far as the spot where it does)
      len += R.len; dx += q2.ox - q.ox; dz += q2.oz - q.oz; id = q.to; const g = inTown(id, () => onRoad(q2, false)); if (!g) return null; S = [g]; at.push({ s: len + g.L.s1 - g.s, town: id });
    }
    if (id) { const R = inTown(id, () => planIn(pl.x === undefined ? { tgt: [tip(S[0])] } : pl, S)); if (!R) return null; legs.push({ R, dx, dz, id, s0: len }); }
    const pts = [], turns = [], last = legs[legs.length - 1];
    legs.forEach((l, k) => { for (const t of l.R.turns) turns.push(Object.assign({}, t, { s: t.s + l.s0 })); l.R.pts.forEach((p, i) => { if (!k || i) pts.push([p[0] - l.dx, p[1] - l.dz]); }); });
    const e = last.R.end, cum = cumLen(pts); return { pts, cum, len: cum[cum.length - 1], turns, end: Object.assign({}, e, { x: e.x - last.dx, z: e.z - last.dz }), opp: legs[0].R.opp, marks: [], at, legs, gate: last.R.gate };
  }

  // ----------------------------------------------------------------------------- on foot
  // Along the sidewalks and over the crossings of the map, the same ones the town's people walk on, from where the player stands to the door. R.walk tells such a way from one for the car
  const walking = () => AFOOT && !FOOT.riding();
  function net(town) {         // the sidewalks that hang together (nearly all of them do)
    if (town.net) return town.net; const { FE, FN, adj } = town.x.PEDS.ways(), of = {}, find = a => { while (of[a] !== undefined) a = of[a]; return a; }, len = {}; for (const e of FE) { const a = find(String(e.a)), b = find(String(e.b)); if (a !== b) of[a] = b; }
    let top = '', n = 0; for (const e of FE) { const k = find(String(e.a)); len[k] = (len[k] || 0) + e.len; if (len[k] > n) { n = len[k]; top = k; } } return town.net = { E: FE.filter(e => find(String(e.a)) === top), FN, adj };
  }
  const cars1 = (x, z) => { const a = Math.floor(x / 6), b = Math.floor(z / 6); for (let i = a - 1; i <= a + 1; i++) for (let k = b - 1; k <= b + 1; k++) for (const o of OGRID.get(i + ',' + k) || []) if (o.pk && Math.hypot(o.x - x, o.z - z) < 1.3) return true; return false; };
  const open1 = (x0, z0, x1, z1, cars) => { const n = Math.ceil(Math.hypot(x1 - x0, z1 - z0) / 0.8); for (let i = 1; i < n; i++) { const x = lerp(x0, x1, i / n), z = lerp(z0, z1, i / n); if (!onGround(x, z) || (cars && cars1(x, z))) return false; } return true; };      // whether one can walk straight from the one point to the other (cars: and not through a parked car)
  function joinAt(N, x, z, most = 12) {   // the nearest point of a sidewalk that one can walk straight to (of the nearest `most`) -> { e, s, x, z, d }
    const L = []; for (const e of N.E) { if (e.wall || Math.abs(e.mid[0] - x) > e.len / 2 + 120 || Math.abs(e.mid[1] - z) > e.len / 2 + 120) continue; let b = null; for (let i = 0; i + 1 < e.pts.length; i++) { const p = e.pts[i], ex = e.pts[i + 1][0] - p[0], ez = e.pts[i + 1][1] - p[1], l2 = ex * ex + ez * ez || 1, u = clamp(((x - p[0]) * ex + (z - p[1]) * ez) / l2, 0, 1), px = p[0] + ex * u, pz = p[1] + ez * u, d = Math.hypot(px - x, pz - z) + (e.k ? 3 : 0); if (!b || d < b.d) b = { e, s: e.cum[i] + Math.sqrt(l2) * u, x: px, z: pz, d }; } if (b) L.push(b); }
    L.sort((a, b) => a.d - b.d); const near = L.slice(0, most); return near.find(q => open1(x, z, q.x, q.z, true)) || near.find(q => open1(x, z, q.x, q.z)) || L[0] || null;
  }
  // A door, or a spot somebody stands on, that no sidewalk leads straight to (in a yard, round a corner, behind a house): from there over whatever ground there is, in steps of half a meter, to the first sidewalk one comes to -> { b: the spot on it, as joinAt gives it, pts: the points from there to the door }, or null: farther than FAR m, or
  // nobody could stand before that door
  function hidden(N, x, z) {      // (kept for the next time: N.hid)
    const key = x.toFixed(2) + ',' + z.toFixed(2), H = N.hid || (N.hid = new Map()), old = H.get(key); if (old === null || old && N.E.includes(old.b.e)) return old; const q = hidden1(N, x, z); if (H.size > 300) H.clear(); H.set(key, q); return q;
  }
  function hidden1(N, x, z) {
    const G = 0.5, FAR = 90, n = Math.ceil(FAR / G), W = 2 * n + 1, id = (i, k) => (k + n) * W + i + n; if (!FOOT.roomAt(x, z, 0)) return null; const on = new Map();
    for (const e of N.E) { if (e.wall || e.k || Math.abs(e.mid[0] - x) > e.len / 2 + FAR || Math.abs(e.mid[1] - z) > e.len / 2 + FAR) continue; for (let s = 0; s <= e.len; s += 0.4) { const p = pointAt(e.pts, e.cum, s), i = Math.round((p[0] - x) / G), k = Math.round((p[1] - z) / G); if (Math.abs(i) <= n && Math.abs(k) <= n && !on.has(id(i, k))) on.set(id(i, k), [e, s, p[0], p[1]]); } }
    const from = new Int32Array(W * W).fill(-1), Q = [id(0, 0)]; from[Q[0]] = Q[0]; let hit = null; for (let q = 0; q < Q.length && !hit; q++) { const c = Q[q], i = c % W - n, k = Math.floor(c / W) - n; hit = on.get(c) && [c, on.get(c)]; if (hit) break; for (const [a, b] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) { if (Math.abs(i + a) > n || Math.abs(k + b) > n) continue; const m = id(i + a, k + b); if (from[m] >= 0) continue; from[m] = c; if (FOOT.roomAt(x + (i + a) * G, z + (k + b) * G, Math.hypot(i + a, k + b) < 4 ? 0 : 0.1)) Q.push(m); } }
    if (!hit) return null; const [e, s, px, pz] = hit[1], L = [[px, pz]]; for (let c = hit[0]; ; c = from[c]) { L.push([x + (c % W - n) * G, z + (Math.floor(c / W) - n) * G]); if (from[c] === c) break; } L[L.length - 1] = [x, z];
    const clear = (p, q) => { const l = Math.hypot(q[0] - p[0], q[1] - p[1]), m = Math.ceil(l / 0.2); for (let i = 1; i < m; i++) if (!FOOT.roomAt(lerp(p[0], q[0], i / m), lerp(p[1], q[1], i / m), 0.1)) return false; return true; }, out = [L[0]]; for (let i = 0; i < L.length - 1;) { let j = Math.min(L.length - 1, i + 60); while (j > i + 1 && !clear(L[i], L[j])) j--; out.push(L[j]); i = j; } return { b: { e, s, x: px, z: pz, d: 0 }, pts: out };
  }
  function heapOf() {          // what is nearest comes out first
    const H = []; return { get n() { return H.length; }, put(d, k) { let i = H.push([d, k]) - 1; while (i) { const j = (i - 1) >> 1; if (H[j][0] <= H[i][0]) break; [H[i], H[j]] = [H[j], H[i]]; i = j; } }, take() { const r = H[0], l = H.pop(); if (H.length) { H[0] = l; for (let i = 0; ;) { let j = i * 2 + 1; if (j >= H.length) break; if (j + 1 < H.length && H[j + 1][0] < H[j][0]) j++; if (H[i][0] <= H[j][0]) break; [H[i], H[j]] = [H[j], H[i]]; i = j; } } return r; } };
  }
  // The sidewalks of the map do not know what stands on them: cars parked right up to a shop, a tree, a bin. Where the way runs into something solid it is led round it, with a person's width to spare wherever there is that much. round: from a to b, looked for in steps of G meters (and at the middle of each, for the end of a thin wall)
  // -> the points in between, or null; near: if b cannot be reached, as near to it as one gets
  let tried = null; const round = (...q) => { if (!tried) return round1(...q); const k = JSON.stringify(q); let r = tried.get(k); if (r === undefined) tried.set(k, r = round1(...q)); return r && r.map(p => p.slice()); };      // (while one way is looked out again and again, planStreet, what was found for a piece of it is kept)
  function round1(a, b, more, G, near) {
    if (!near && ![[0, 0], [0.5, 0], [-0.5, 0], [0, 0.5], [0, -0.5], [0.36, 0.36], [-0.36, 0.36], [0.36, -0.36], [-0.36, -0.36]].some(([x, z]) => FOOT.roomAt(b[0] + x, b[1] + z, 0))) return null;      // (nobody could stand there)
    const R = 17, key = (i, k) => i * 2000 + k, ok = new Map(), cost = new Map(), from = new Map(), H = heapOf(), at = (i, k) => [a[0] + i * G, a[1] + k * G], len = Math.hypot(b[0] - a[0], b[1] - a[1]), ux = (b[0] - a[0]) / (len || 1), uz = (b[1] - a[1]) / (len || 1), left = p => Math.hypot(b[0] - p[0], b[1] - p[1]);
    const free = (i, k) => { const q = key(i * 2, k * 2); let v = ok.get(q); if (v === undefined) { const p = at(i, k), t = (p[0] - a[0]) * ux + (p[1] - a[1]) * uz, o = Math.abs((p[0] - a[0]) * uz - (p[1] - a[1]) * ux); v = t < -R || t > len + R || o > R ? 0 : FOOT.roomAt(p[0], p[1], Math.hypot(p[0] - a[0], p[1] - a[1]) < 1.3 || left(p) < 1 ? 0 : more) ? onRoad(p[0], p[1]) ? 2 : 1 : 0; ok.set(q, v); } return v; };
    cost.set(key(0, 0), 0); H.put(len, [0, 0]); let end = null, bd = 1e9, bi = null; for (let n = 0; H.n && n < 14000; n++) {
      const [, [i, k]] = H.take(), c = cost.get(key(i, k)), d = left(at(i, k)); if (d < bd) { bd = d; bi = [i, k]; } if (d < 0.55) { end = [i, k]; break; }
      for (let x = -1; x < 2; x++) for (let z = -1; z < 2; z++) { const v = (x || z) && free(i + x, k + z); if (!v || !free(i + x / 2, k + z / 2) || (x && z && !(free(i + x, k) && free(i, k + z)))) continue; const q = key(i + x, k + z), e = c + G * Math.hypot(x, z) * v; if (cost.has(q) && cost.get(q) <= e) continue; cost.set(q, e); from.set(q, [i, k]); H.put(e + left(at(i + x, k + z)), [i + x, k + z]); }
    }
    if (!end && near) end = bi; if (!end) return null; const L = []; for (let q = end; q; q = from.get(key(q[0], q[1]))) L.unshift(at(q[0], q[1])); if (bd < 0.55) L.push(b);
    const line = (p, q) => { const n = Math.ceil(Math.hypot(q[0] - p[0], q[1] - p[1]) / 0.16), both = onRoad(p[0], p[1]) && onRoad(q[0], q[1]); for (let i = 1; i < n; i++) { const x = lerp(p[0], q[0], i / n), z = lerp(p[1], q[1], i / n); if (!FOOT.roomAt(x, z, more) || (!both && onRoad(x, z))) return false; } return true; };
    const out = [L[0]]; for (let i = 0; i < L.length - 1;) { let j = Math.min(L.length - 1, i + 24); while (j > i + 1 && !line(L[i], L[j])) j--; out.push(L[j]); i = j; } return out;      // (the steps drawn straight again)
  }
  // whether a spot lies within four walls: over the ground round it one does not get far
  function boxed([x, z]) {
    const G = 0.5, seen = new Set([0]), Q = [[0, 0]]; for (let q = 0; q < Q.length && Q.length < 160; q++) { const [i, k] = Q[q]; for (const [a, b] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) { const n = (i + a) * 4096 + k + b; if (seen.has(n)) continue; seen.add(n); if (FOOT.roomAt(x + (i + a) * G, z + (k + b) * G, 0)) Q.push([i + a, k + b]); } } return Q.length < 160;
  }
  // Where a way leads through a wall: over more than `least` meters there is no ground, or a wall of a station or a porch stands across it -> [[x, z], ...], a spot in each
  function walls(pts, least = 0.75) {
    const out = []; let m = 0, q = null; const end = () => { if (m > least) out.push(q); m = 0; q = null; }; for (let i = 0; i + 1 < pts.length; i++) { const [x0, z0] = pts[i], [x1, z1] = pts[i + 1], l = Math.hypot(x1 - x0, z1 - z0), n = Math.max(1, Math.ceil(l / 0.25)); if (FOOT.across(x0, z0, x1, z1)) { end(); out.push(FOOT.across(x0, z0, x1, z1)); } for (let k = 0; k < n; k++) { const x = lerp(x0, x1, (k + 0.5) / n), z = lerp(z0, z1, (k + 0.5) / n); if (onGroundS(x, z)) end(); else { m += l / n; if (!q || m < 6) q = [x, z]; } } } end(); return out;
  }
  // The map has footways that lead through houses, by passages which are not there in the game. What of such a way nobody can pass becomes a piece of its own (wall), which counts for so much (WALL, m) that it is only taken where there is no other way at all. This is found out when a way would lead
  // there, and then remembered for the town (N). The people of the town and the traffic have the ways of the map as they were
  const WALL = 4000; function shut(N, used, spots) {
    let some = false; for (const [x, z] of spots) {
      let e = null, s = 0, bd = 0.6; for (const u of used) { if (u.wall || !N.E.includes(u)) continue; const o = onLane(u, x, z); if (o.d < bd) { bd = o.d; e = u; s = o.s; } } if (!e) continue;
      const solid = s => { const p = pointAt(e.pts, e.cum, clamp(s, 0, e.len)); return !onGroundS(p[0], p[1]); }; let a = s, b = s; for (let g = 0, t = s; t > 0 && g < 1.2; t -= 0.25) { if (solid(t)) { a = t; g = 0; } else g += 0.25; } for (let g = 0, t = s; t < e.len && g < 1.2; t += 0.25) { if (solid(t)) { b = t; g = 0; } else g += 0.25; }
      if (!N.own) { N.own = true; N.E = N.E.slice(); N.adj = Object.assign({}, N.adj); N.n = 0; } const at = [0, Math.max(0, a - 0.5), Math.min(e.len, b + 0.5), e.len], K = [String(e.a), at[1] < 0.3 ? String(e.a) : 'w' + N.n++, at[2] > e.len - 0.3 ? String(e.b) : 'w' + N.n++, String(e.b)], out = L => (L || []).filter(q => q !== e);
      N.E.splice(N.E.indexOf(e), 1); for (const k of [K[0], K[3]]) N.adj[k] = out(N.adj[k]); for (let i = 0; i < 3; i++) { if (K[i] === K[i + 1]) continue; const pts = [pointAt(e.pts, e.cum, at[i]).slice(0, 2)]; for (let k = 0; k < e.pts.length; k++) if (e.cum[k] > at[i] + 0.05 && e.cum[k] < at[i + 1] - 0.05) pts.push(e.pts[k]); pts.push(pointAt(e.pts, e.cum, at[i + 1]).slice(0, 2)); const cum = cumLen(pts), len = cum[cum.length - 1], p = { i: e.i, a: K[i], b: K[i + 1], pts, cum, len, k: e.k, sig: e.sig, mid: pointAt(pts, cum, len / 2), wall: i === 1 ? WALL : 0 }; N.E.push(p); (N.adj[p.a] || (N.adj[p.a] = [])).push(p); if (p.a !== p.b) (N.adj[p.b] || (N.adj[p.b] = [])).push(p); }
      some = true;
    } return some;
  }
  function skirt(pts) {
    const cum = cumLen(pts), len = cum[cum.length - 1], at = s => { const p = pointAt(pts, cum, clamp(s, 0, len)); return [p[0], p[1]]; }, bad = (s, more) => { const p = at(s); return !FOOT.roomAt(p[0], p[1], more); }, out = []; let done = 0, i = 0; const upto = s => { while (i < pts.length && cum[i] < s - 0.05) { if (cum[i] >= done) out.push(pts[i]); i++; } };
    for (let s = 0.4; s < len; s += 0.2) {
      if (s < done || !bad(s, 0.10)) continue; let a = Math.max(done, s - 1.2), b = s; while (a > done && a > s - 9 && bad(a, 0.28)) a = Math.max(done, a - 0.6); let gap = 0, over = false; while (b < len && gap < 1.2) { b += 0.4; if (!over && FOOT.across(...at(b - 0.4), ...at(b))) over = true; gap = bad(b, 0.28) ? 0 : gap + 0.4; if (b > s + 60) break; if (gap >= 1.2 && over && boxed(at(b))) gap = 0; }      // (behind the first side of a work of art one is in the middle of it, not past it)
      const last = b >= len, A = at(a), B = at(b), w = round(A, B, 0.28, 0.5, false) || round(A, B, 0.04, 0.25, last); if (!w) { if (!TEST.nogate && walls([A, ...pts.filter((_, i) => cum[i] > a && cum[i] < b), B]).length) s = Math.max(s, b - 0.2); continue; } upto(a); out.push(...w); done = b; if (last) return out;
    }
    upto(len + 1); return out;
  }
  function planStreet(pl, from) {      // along the streets, from where the player stands or from a door (from: [x, z])
    if ((pl.town || TOWN.id) !== TOWN.id || pl.x === undefined) return null; pl = Object.assign({}, pl, doorOf(pl)); const inn = from ? null : INSIDE.at && !INSIDE.at.bare ? INSIDE.at.way() : null, [px, pz] = from || (inn ? inn[1] : [P.x, P.z]), N = net(TOWN), f = fwd(pl.h || 0); let gx = pl.x, gz = pl.z; for (const d of pl.train || pl.tgt === null && pl.quiet ? [0, 1, 2] : [1.6, 2.4, 3.4, 0]) if (FOOT.free(pl.x + f[0] * d, pl.z + f[1] * d, FOOT.street(pl.x + f[0] * d, pl.z + f[1] * d))) { gx = pl.x + f[0] * d; gz = pl.z + f[1] * d; break; }
    let R = null, bad = 0; tried = new Map(); for (let n = 0, most = 12; n < 16; n++) { const Q = along1(pl, N, px, pz, gx, gz, inn, most); if (!Q) break; const W = TEST.nogate ? [] : walls(inn ? Q.pts.slice(2) : Q.pts); if (!R || most === 12 || W.length < bad) { R = Q; bad = W.length; } if (!W.length) break; if (!shut(N, Q.used, W)) { if (most > 12) break; most = 60; } } tried = null; if (R) { delete R.used; if (bad) short(R, inn ? 2 : 0); } return R;      // (where it leads through a wall: looked out again without that piece, and with other places to get onto the sidewalks)
  }
  // There is no other way there: it ends before the wall, which is as near as one gets
  function short(R, from) {
    let i = from, u = 0, m = 0, cut = null; for (; i + 1 < R.pts.length && !cut; i++) { const [x0, z0] = R.pts[i], [x1, z1] = R.pts[i + 1], l = Math.hypot(x1 - x0, z1 - z0), n = Math.max(1, Math.ceil(l / 0.25)), w = FOOT.across(x0, z0, x1, z1); if (w) { cut = [i, w]; break; } for (let k = 0; k < n; k++) { const x = lerp(x0, x1, (k + 0.5) / n), z = lerp(z0, z1, (k + 0.5) / n); if (onGroundS(x, z)) { m = 0; continue; } if (!m) u = [i, [x, z]]; m += l / n; if (m > 0.75) { cut = u; break; } } }
    if (!cut || cut[0] < 1 && Math.hypot(cut[1][0] - R.pts[0][0], cut[1][1] - R.pts[0][1]) < 3) return; const p = R.pts[cut[0]], d = Math.hypot(cut[1][0] - p[0], cut[1][1] - p[1]), k = Math.max(0, d - 0.7) / (d || 1), e = [lerp(p[0], cut[1][0], k), lerp(p[1], cut[1][1], k)]; R.pts.length = cut[0] + 1; if (d * k > 0.05) R.pts.push(e); if (R.pts.length < 2) return; R.cum = cumLen(R.pts); R.len = R.cum[R.cum.length - 1]; R.turns = R.turns.filter(t => t.s < R.len - 2); Object.assign(R.end, { x: e[0], z: e[1] });
  }
  function along1(pl, N, px, pz, gx, gz, inn, most) {
    let a = joinAt(N, px, pz, most), b = joinAt(N, gx, gz, most), lead = null, rest = null; const pts = [], turns = [], used = []; if (!a || !b) return null; if (!TEST.nogate && !open1(px, pz, a.x, a.z)) { const q = hidden(N, px, pz); if (q) { a = q.b; lead = q.pts.slice().reverse(); } } if (!open1(b.x, b.z, gx, gz)) { const q = TEST.nogate ? null : hidden(N, gx, gz); if (q) { b = q.b; rest = q.pts; } else { gx = b.x; gz = b.z; } } const add = q => { const l = pts[pts.length - 1]; if (!l || Math.hypot(q[0] - l[0], q[1] - l[1]) > 0.05) pts.push([q[0], q[1]]); }, over = [];
    const part = (e, s0, s1) => { used.push(e); if (e.k) over.push(pts.length ? pts[pts.length - 1] : null); const L = [pointAt(e.pts, e.cum, Math.min(s0, s1))]; for (let i = 0; i < e.pts.length; i++) if (e.cum[i] > Math.min(s0, s1) + 0.05 && e.cum[i] < Math.max(s0, s1) - 0.05) L.push(e.pts[i]); L.push(pointAt(e.pts, e.cum, Math.max(s0, s1))); if (s1 < s0) L.reverse(); L.forEach(add); };
    if (!inn) add([px, pz]); const near = Math.hypot(gx - px, gz - pz); if (inn) add([px, pz]); if (lead && !(near < 14 && open1(px, pz, gx, gz))) lead.forEach(add); if (near < 14 && open1(px, pz, gx, gz)) { }      // (straight to it)
    else if (a.e === b.e) part(a.e, a.s, b.s);
    else {                       // the shortest way from the one to the other (a crossing counts for a little more than it is long)
      const D0 = {}, from = {}, done = {}, H = heapOf(), put = (k, d, e, was) => { if (D0[k] <= d) return; D0[k] = d; from[k] = [e, was]; H.put(d, k); };
      put(String(a.e.a), a.s, null, null); put(String(a.e.b), a.e.len - a.s, null, null); let best = 1e9, end = null; while (H.n) { const [d, k] = H.take(); if (done[k]) continue; done[k] = 1; if (d >= best) break; for (const [n, l] of [[String(b.e.a), b.s], [String(b.e.b), b.e.len - b.s]]) if (k === n && d + l < best) { best = d + l; end = k; } for (const e of N.adj[k] || []) { const o = String(e.a) === k ? String(e.b) : String(e.a); put(o, d + e.len + (e.k ? 9 : 0) + (e.wall || 0), e, k); } }
      if (end === null) return null; const legs = []; for (let k = end; ;) { const [e, was] = from[k]; if (!e) { part(a.e, a.s, String(a.e.a) === k ? 0 : a.e.len); break; } legs.unshift([e, was]); k = was; } for (const [e, was] of legs) part(e, String(e.a) === was ? 0 : e.len, String(e.a) === was ? e.len : 0); part(b.e, String(b.e.a) === end ? 0 : b.e.len, b.s);
    }
    if (rest && !(near < 14 && open1(px, pz, gx, gz))) rest.forEach(add); add([gx, gz]); if (pts.length < 2) pts.push([gx + 0.1, gz]); { const w = skirt(pts); pts.length = 0; for (const p of w) add(p); if (pts.length < 2) pts.push([pts[0][0] + 0.1, pts[0][1]]); [gx, gz] = pts[pts.length - 1]; } if (inn) pts.unshift([P.x, P.z], inn[0]);      // (from inside: out by the door first)
    const cum = cumLen(pts), at = s => pointAt(pts, cum, clamp(s, 0, cum[cum.length - 1]));
    for (let i = 1; i + 1 < pts.length; i++) { const s = cum[i], p = at(s - 4), q = at(s + 4), ang = ((hdgOf(pts[i], q) - hdgOf(p, pts[i]) + 540) % 360) - 180; if (Math.abs(ang) > 40 && !(turns.length && s - turns[turns.length - 1].s < 7)) turns.push({ s, ang, name: alongside(at(s + 14)), from: '' }); }
    for (const o of over) if (o) { let i = -1, bd = 4; pts.forEach((p, k) => { const d = Math.hypot(p[0] - o[0], p[1] - o[1]); if (d < bd) { bd = d; i = k; } }); if (i >= 0) turns.push({ s: cum[i], ang: 0, cross: true, name: '', from: '' }); } turns.sort((m, n) => m.s - n.s);
    return { pts, cum, len: cum[cum.length - 1], turns, end: { x: gx, z: gz, hd: pl.h || 0, right: true }, opp: false, marks: [], walk: true, used };
  }
  // In the mall, into it and out of it. What is inside has a height at each of its points as well ([x, z, y]), and in place of a bend there may be something to do (say): a door, a stair, an escalator
  // (how one gets through an entrance: MALL.through, the last of its points inside, the first in the street)
  const within = T => { const p = T[T.length - 1], [a, b] = MALL.toHall(p[0], p[1]); return [a, b, 0]; }, longOf = R => R.reduce((s, p, i) => i ? s + Math.hypot(p[0] - R[i - 1][0], p[1] - R[i - 1][1]) : 0, 0), told = R => R.map(p => [...MALL.toTown(p[0], p[1]), MALL.UP + p[2]]);
  function planWalk(pl) {
    let o = pl.inside; const inn = HALL.inIt, S = pl.square; if (!o && !inn && !S || (pl.town || TOWN.id) !== TOWN.id || pl.x === undefined) return planStreet(pl);
    if (S && inn) return joined([{ pts: [[P.x, P.z, FOOT.feet], [P.x + 0.1, P.z, FOOT.feet]] }], pl);      // (they are there)
    if (S) { for (const g of MALL.gates.slice().sort((a, b) => Math.hypot(a.x - P.x, a.z - P.z) - Math.hypot(b.x - P.x, b.z - P.z)).slice(0, 3)) { const T = MALL.through(g, false, 4), e = T[0], A = planStreet({ x: e[0], z: e[1], h: g.h, tgt: null, quiet: true }), z = A && A.pts[A.pts.length - 1]; if (!A || Math.hypot(z[0] - e[0], z[1] - e[1]) > 12) continue; pl.door = { x: g.x, z: g.z, h: g.h }; return joined([A, { pts: T, into: T.length - 2 }], pl); } return null; }      // (through the nearest entrance and a few steps in)
    let here = null, lead = []; if (inn) { const at = INSIDE.at && INSIDE.at.mall ? INSIDE.at : null, w = at ? at.way() : [[P.x, P.z]], q = w[w.length - 1], [a, b] = MALL.toHall(q[0], q[1]); here = [a, b, at ? at.o.front.z : FOOT.feet - MALL.UP]; if (at) lead = [[P.x, P.z, at.up], [...w[0], at.up]]; }
    if (o && inn) { const [q, R] = same(o).map(q => [q, MALL.way(here, MALL.doorstep(q.front))]).filter(q => q[1]).sort((a, b) => longOf(a[1]) - longOf(b[1]))[0] || []; swap(pl, q); const door = doorOf(pl); return R && joined([{ pts: lead.concat(told(R)) }], pl, door); }
    if (o) {      // the entrance that makes the way shortest
      const W = gateOf(pl), G = MALL.gates.map((g, i) => [g, W[i] + 1.25 * Math.hypot(g.x - P.x, g.z - P.z)]).sort((a, b) => a[1] - b[1]); for (const [g] of G.slice(0, 3)) { const T = MALL.through(g), e = T[0], i = MALL.gates.indexOf(g), q = same(o).slice().sort((a, b) => walksOf(a)[i] - walksOf(b)[i])[0], A = planStreet({ x: e[0], z: e[1], h: g.h, tgt: null, quiet: true }), B = A && MALL.way(within(T), MALL.doorstep(q.front)); if (!B) continue; swap(pl, q); const z = A.pts[A.pts.length - 1]; if (Math.hypot(z[0] - e[0], z[1] - e[1]) < 12) return joined([A, { pts: [...T.slice(0, -1), ...told(B)], into: T.length - 2 }], pl, doorOf(pl)); } return null; }
    const G = MALL.gates.map(g => { const T = MALL.through(g, true), R = MALL.way(here, within([T[0]])); return R && [T, R, longOf(R) + 1.25 * Math.hypot(g.x - pl.x, g.z - pl.z)]; }).filter(Boolean).sort((a, b) => a[2] - b[2]); for (const [T, R] of G.slice(0, 3)) { const B = planStreet(pl, T[T.length - 1]); if (B) return joined([{ pts: lead.concat(told(R), T.slice(1)), out: T.length - 1 }, B], pl, null, B.end); } return null;
  }
  function joined(legs, pl, door, end) {
    const pts = [], turns = []; let len = 0; for (const l of legs) {
      const s0 = len, i0 = pts.length; for (const p of l.pts) { const q = pts[pts.length - 1]; if (q) { const d = Math.hypot(p[0] - q[0], p[1] - q[1]); if (d < 0.05 && !(p.length > 2 && q.length > 2 && Math.abs(p[2] - q[2]) > 0.05)) continue; len += d; } pts.push(p); } if (l.turns) { for (const t of l.turns) turns.push(Object.assign({}, t, { s: t.s + s0 })); continue; }
      const Q = pts.slice(i0), C = cumLen(Q), at = s => pointAt(Q, C, clamp(s, 0, C[C.length - 1])), gate = l.into ? l.into : l.out ? Q.length - l.out : -1; if (gate >= 0) turns.push({ s: s0 + Math.max(0, C[gate] - 1), ang: 0, say: l.into ? 'go in through the glass doors' : 'go out through the glass doors' });      // (into, out: which of the points, from the beginning or from the end, is the line of the doors)
      for (let i = l.into ? l.into + 1 : 1; i + 1 < (l.out ? gate : Q.length); i++) {
        const s = C[i], c = climbAt(Q[i], Q[i + 1]); if (c) { let j = i; for (let k = i; k + 1 < Q.length && k < j + 5; k++) { const d = climbAt(Q[k], Q[k + 1]); if (d && (d.of || d) === (c.of || c)) j = k + 1; } const up = Q[j][2] > Q[i][2]; turns.push({ s: s0 + s, ang: 0, say: 'take the ' + (c.goes ? 'escalator' : 'stairs') + (up ? ' up' : ' down') + ' to level ' + MALL.levelAt(Q[j][2] - MALL.UP).n }); i = j; continue; }      // (all flights of a stair, and the landings between them)
        const p = at(s - 3), q = at(s + 3), ang = ((hdgOf(Q[i], q) - hdgOf(p, Q[i]) + 540) % 360) - 180; if (Math.abs(ang) > 40 && !(turns.length && s0 + s - turns[turns.length - 1].s < 6)) turns.push({ s: s0 + s, ang, name: '', from: '' }); }
    }
    turns.sort((a, b) => a.s - b.s); const cum = cumLen(pts), e = pts[pts.length - 1]; return { pts, cum, len: cum[cum.length - 1], turns, end: end || { x: e[0], z: e[1], y: e[2], hd: pl.h || 0, right: true }, opp: false, marks: [], walk: true };
  }
  // whether a piece of such a way is on a stair or an escalator: which one
  const climbAt = (a, b) => { if (!(a.length > 2 && b.length > 2)) return null; const m = MALL.toHall((a[0] + b[0]) / 2, (a[1] + b[1]) / 2), z = (a[2] + b[2]) / 2 - MALL.UP; return MALL.CLIMBS.find(c => { if (c.shut || z < c.z0 - 0.3 || z > c.z1 + 0.3) return false; const [r, f] = c.at(...m); return Math.abs(r) < c.w / 2 && f > 0 && f < c.len; }) || null; };
  // how high a point of such a way lies, s along it, or null: on the street; and which stair it is on
  function high(R, s) { let i = 1; while (i < R.pts.length - 1 && R.cum[i] < s) i++; const a = R.pts[i - 1], b = R.pts[i]; return a.length > 2 && b.length > 2 ? { y: lerp(a[2], b[2], clamp((s - R.cum[i - 1]) / Math.max(R.cum[i] - R.cum[i - 1], 1e-6), 0, 1)), on: climbAt(a, b) } : null; }
  function alongside(q) {      // the street a piece of sidewalk runs along
    let b = '', bd = 15; for (const L of lanes) { if (!L.e.name || q[0] < L.bb[0] - 16 || q[0] > L.bb[2] + 16 || q[1] < L.bb[1] - 16 || q[1] > L.bb[3] + 16) continue; const o = onLane(L, q[0], q[1]); if (o.d < bd && Math.min(angDiff(o.hd, q[2]), 180 - angDiff(o.hd, q[2])) < 28) { bd = o.d; b = L.e.name; } } return b;
  }
  function tellWalk(R, line) { // what comes next, for somebody on foot
    let nt = null; for (const t of R.turns) if (t.s > prog - 1) { nt = t; break; } const rem = R.len - prog; if (!nt || nt.s - prog > 400) { banner('up', rem > 25 ? 'Keep going for ' + fmt(rem) : 'Just ahead', line); return; }
    const say = nt.say || (nt.cross ? 'cross the street' : turnText(nt).replace(' onto ', ' along ')), d = nt.s - prog; banner(nt.cross || nt.say ? 'up' : nt.ang > 0 ? 'right' : 'left', d > 7 ? 'In ' + fmt(d) + ', ' + say : cap(say), line);
  }

  // ----------------------------------------------------------------------------- things drawn in the world
  const BLUE = C(0x1fb4ff);
  const flat = { transparent: true, depthWrite: false, toneMapped: false, polygonOffset: true, polygonOffsetFactor: -6, polygonOffsetUnits: -6 };
  const arrowMat = new THREE.MeshBasicMaterial(Object.assign({ map: MARKS.arrow, color: BLUE, vertexColors: true }, flat));
  const ring = MARKS.ring(1.95, 0xff3d95); ring.material.opacity = 0.9; ring.visible = false; world.add(ring);
  const pin = MARKS.pin(0xff3d95), beam = pin.beam; pin.visible = false; world.add(pin); pin.userData.inner = ring.userData.inner = true;      // (inner: seen inside the mall as well, 87_inside.js)
  let label = null, mesh = null;
  function setLabel(text) {
    if (label) { scene.remove(label); label.material.map.dispose(); label.material.dispose(); }
    const c = mkCanvas(8, 96); let g = c.getContext('2d'); const font = '600 46px system-ui,-apple-system,"Segoe UI",sans-serif'; g.font = font; c.width = Math.ceil(Math.min(760, g.measureText(text).width + 56));
    g = c.getContext('2d'); g.font = font; g.fillStyle = 'rgba(14,18,24,.86)'; const w = c.width, r = 26; g.beginPath(); g.moveTo(r, 6); g.arcTo(w - 4, 6, w - 4, 90, r); g.arcTo(w - 4, 90, 4, 90, r); g.arcTo(4, 90, 4, 6, r); g.arcTo(4, 6, w - 4, 6, r); g.closePath(); g.fill();
    g.fillStyle = '#fff'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(text, w / 2, 50, w - 40);
    const t = new THREE.CanvasTexture(c); t.encoding = THREE.sRGBEncoding; t.minFilter = THREE.LinearFilter; t.generateMipmaps = false;
    label = new THREE.Sprite(new THREE.SpriteMaterial({ map: t, toneMapped: false, fog: false })); label.scale.set(w / 96 * 1.2, 1.2, 1); scene.add(label);
  }
  function clearRoute() { if (mesh) { mesh.parent.remove(mesh); mesh.geometry.dispose(); mesh = null; } ring.visible = false; route = null; }
  function rise(R, x, z, s) {  // how high the street is at a point of the way, s along it: on the roads between the towns it goes over a hill
    if (!R.legs) return LINKS.y(x, z); let l = R.legs[0]; for (const a of R.legs) if (s >= a.s0) l = a; const h = LINKS.on(LINKS.of(l.id), x + l.dx, z + l.dz, 6); return h ? h.q.L.y(h.s) : 0;
  }
  const upto = R => { const e = R.at && R.at.length ? R.at[0].s : 1e9; let n = R.marks.length; while (n && R.marks[n - 1] > e) n--; return R.n = n; };      // how many of the arrows there are to be seen: none in a town that is not there yet
  const up3 = new THREE.Vector3(0, 1, 0), tilt = new THREE.Vector3();
  function paint(R) {
    const qb = new QB(); if (R.walk) for (let s = 2.2; s < R.len - 1; s += 2.6) { const p = pointAt(R.pts, R.cum, s), q = high(R, s); if (q && q.on) continue; qb.decal(p[0], p[1], p[2], 1.15, 1.6, [0, 0, 1, 1], 0.05 + (q ? q.y : FOOT.street(p[0], p[1]))); R.marks.push(s); }      // (none on stairs and escalators)
    else for (let s = 5; s < R.len - 2.5; s += 5.2) { const p = pointAt(R.pts, R.cum, s); qb.decal(p[0], p[1], p[2], 2.5, 3.5, [0, 0, 1, 1], 0.05); R.marks.push(s); }
    if (R.marks.length) { const g = qb.geom(), v = g.attributes.position; if (LINKS.here.length && !R.walk) for (let i = 0; i < v.count; i++) v.setY(i, v.getY(i) + rise(R, v.getX(i), v.getZ(i), R.marks[Math.floor(i / 6)])); g.setAttribute('color', new THREE.Float32BufferAttribute(new Float32Array(R.marks.length * 18).fill(1), 3)); mesh = new THREE.Mesh(g, arrowMat); mesh.renderOrder = 3; mesh.frustumCulled = false; mesh.userData.inner = R.walk; world.add(mesh); }
    upto(R);
  }

  // ----------------------------------------------------------------------------- guidance
  let foot = false, floor = 0, tall = 5.6, dest = null, stop = null, route = null, state = 'idle', prog = 0, top = 0, seg = 0, offT = 0, planT = 0, tick = 0, isOpen = false, shown = {}, tag = '';      // foot: the way there is one for somebody on foot; dest: where the player is going; stop: where the arrows lead just now, which is the same place, or the station on the way to it
  const turnText = t => { const a = Math.abs(t.ang), w = t.ang > 0 ? 'right' : 'left'; return (a > 135 ? 'make a U-turn' : a > 55 ? 'turn ' + w : 'bear ' + w) + (t.name && t.name !== t.from ? ' onto ' + t.name : ''); };
  const cap = s => s.charAt(0).toUpperCase() + s.slice(1);
  function banner(icon, a, b, done) {
    if (shown.i !== icon) { el.i.innerHTML = ICON[icon]; shown.i = icon; } if (shown.a !== a) { el.a.textContent = a; shown.a = a; } if (shown.b !== b) { el.b.textContent = b; shown.b = b; }
    el.nav.classList.add('on'); el.nav.classList.toggle('done', !!done);
  }
  // by train: the sign at the curb of the station on this side of it (88_ride.js), wherever the way there begins
  function stopOn(pl) {
    if ((pl.inside || pl.square) && !walking()) return byCar(pl); if (!(pl.rail || pl.square) || pl.town === TOWN.id) return pl; const Q = roads(pl.town) || [], i = Q.findIndex(q => q.by); if (i < 0) return pl; const id = i ? Q[i - 1].to : TOWN.id, s = LRT.stops(id)[0], door = s && s.door && walking(); return s ? { name: s.name, town: id, x: door ? s.door[0] : s.x, z: door ? s.door[1] : s.z, h: s.h, tgt: null, train: Q[i].to } : pl;      // (on foot: to its door)
  }
  const here = () => !!dest && stop.town === TOWN.id && stop.x !== undefined && !stop.bare;
  const full = pl => pl.name + (pl.town !== TOWN.id && pl.x !== undefined && !pl.bare ? ', ' + TOWN_INFO[pl.town].name : '');
  function place() {            // the pin, its name and the ring, where the arrows lead: once that is in the town being played (but for a station, which has a sign of its own in the street: 88_ride.js)
    const on = here(), pl = stop && Object.assign({}, stop, foot ? doorOf(stop) : null); if (on) {
      const f = fwd(pl.h); tall = pl.y === undefined ? 5.6 : 2.9; floor = pl.y === undefined ? LINKS.y(pl.x, pl.z) : pl.y; pin.position.set(pl.x + f[0] * 1.3, floor + tall, pl.z + f[1] * 1.3); if (tag !== pl.name) setLabel(tag = pl.name); label.position.set(-pin.position.x, floor + tall + (tall < 4 ? 0.8 : 3.6), pin.position.z); { const k = tall < 4 ? 0.36 : 1.2; label.scale.set(label.scale.x / label.scale.y * k, k, 1); }
      if (route) { const e = route.end, y = e.y === undefined ? LINKS.y(e.x, e.z) : e.y; ring.position.set(e.x, y + 0.05, e.z); tilt.set(LINKS.y(e.x - 1, e.z) - LINKS.y(e.x + 1, e.z), 2, LINKS.y(e.x, e.z - 1) - LINKS.y(e.x, e.z + 1)).normalize(); ring.quaternion.setFromUnitVectors(up3, tilt); }
    }
    ring.scale.setScalar(1); pin.visible = on && !hushed && !stop.train; if (label) label.visible = pin.visible; ring.visible = pin.visible && !!route; if (mesh) mesh.visible = !hushed;
  }
  function go(pl, again) {
    if (!pl.town) pl.town = TOWN.id; dest = pl; stop = stopOn(pl); clearRoute(); const R = (foot = walking()) ? planWalk(stop) : plan(stop); if (R && R.gate) Object.assign(stop, { x: R.gate.x, z: R.gate.z, h: R.gate.h }); planT = 1.5; prog = top = seg = 0; offT = 0; state = R ? 'go' : 'free';
    if (R) { route = R; paint(R); } if (!again) { tag = ''; chime([660, 880]); } place(); tick = 0;
  }
  function arrive() {
    if (stop.x === undefined) { clear(); return; }      // (it was only the town: here it is)
    const shut = !INSIDE.can && 'Its stores need ' + INSIDE.NEEDS + '.'; if (dest.square && (stop === dest || stop.store)) { state = 'arrived'; clearRoute(); banner('pin', 'You’ve arrived at Bellevue Square', shut || (foot ? 'Three levels of stores. Press E to find one.' : 'F gets you out. The glass doors are right there.'), true); toast('You’ve arrived at Bellevue Square', '#1f8a4c', 3.2); chime([784, 988, 1175]); return; }
    if (stop.store) { const o = dest.inside; state = 'arrived'; clearRoute(); banner('pin', 'You’ve arrived at Bellevue Square', shut || dest.name + ' is inside' + (o.front.level > 1 ? ', on level ' + o.front.level : '') + '. F gets you out, then follow the arrows.', true); toast('You’ve arrived at Bellevue Square', '#1f8a4c', 3.2); chime([784, 988, 1175]); return; }
    if (stop !== dest) { state = 'station'; planT = 1; clearRoute(); place(); banner('train', 'Take the 2 Line to ' + TOWN_INFO[stop.train].name, foot ? 'In here, and up to the platform' : 'Stop at the blue sign and press E'); return; }
    const f = [Math.sin(P.h), Math.cos(P.h)], dx = dest.x - P.x, dz = dest.z - P.z, walk = Math.hypot(dx, dz), side = f[0] * dz - f[1] * dx > 0 ? 'left' : 'right';
    state = 'arrived'; clearRoute(); if (dest.quiet) { el.nav.classList.remove('on', 'done'); shown = {}; return; }   // (a stop on a mission: the mission says what comes next)
    const open = dest.door ? INSIDE.can : INSIDE.opens(dest.poi); if (open && foot && walk > 15) { banner('pin', 'This is as near as you get', dest.name + ' is about ' + fmt(walk) + ' away. Look for the pink pin.', true); chime([784, 988]); return; }      // (no way leads to its door: planStreet, short)
    if (open && foot) banner('pin', dest.name, dest.say || (dest.inside ? dest.inside.room && dest.inside.room.front.counter ? 'Order at the counter.' : 'It’s open. Walk right in.' : 'The door is open. Walk right in.'), true);
    else banner('pin', 'You’ve arrived at ' + dest.name, (walk > 24 ? 'It’s about ' + fmt(walk) + ' away on foot. ' : 'It’s on your ' + side + '. ') + (open ? 'F gets you out, the door is open.' : walk > 24 ? 'Look for the pink pin.' : 'Press E to pick another place.'), true);
    toast('You’ve arrived at ' + dest.name, '#1f8a4c', 3.2); chime([784, 988, 1175]);
  }
  function project() {         // closest point of the route near where the car last was
    const R = route, n = R.pts.length; let bd = 1e9, bs = prog, bi = seg, i1 = seg; while (i1 < n - 1 && R.cum[i1] < R.cum[seg] + 70) i1++;
    for (let i = Math.max(0, seg - 4); i < Math.min(n - 1, i1 + 1); i++) { const a = R.pts[i], b = R.pts[i + 1], dx = b[0] - a[0], dz = b[1] - a[1], L2 = dx * dx + dz * dz || 1, t = clamp(((P.x - a[0]) * dx + (P.z - a[1]) * dz) / L2, 0, 1), d = Math.hypot(P.x - a[0] - dx * t, P.z - a[1] - dz * t) + (a.length > 2 && b.length > 2 && Math.abs(lerp(a[2], b[2], t) - FOOT.feet) > 1.2 ? 20 : 0); if (d < bd) { bd = d; bs = R.cum[i] + Math.sqrt(L2) * t; bi = i; } }      // (on another level of the mall one is not on it)
    return { d: bd, s: bs, i: bi };
  }
  // Another town: its streets and its places. Somebody on the way to a place here, or beyond, is still on the way: with the car on the road between the two (over) the arrows, the line on
  // the maps and all that go on as they were, only counted in the meters of this town; else the way is looked for afresh from where the car has been put. A place in the town left behind is given up
  function retown(town, was, over) {
    close(); lanes = TRAF.lanes; conn = TRAF.connector; places = TOWN.places || (TOWN.places = placesOf(D, TOWN.id)); world.add(ring); world.add(pin); if (!dest) return;
    if (dest.town === was.id || (dest.town === town.id && dest.x === undefined && !over)) { clear(); return; } const R = route;
    if (over && R && R.at && R.at.length && R.at[0].town === town.id) {
      const x = over.dx, z = over.dz; for (const p of R.pts) { p[0] += x; p[1] += z; } R.end.x += x; R.end.z += z; for (const l of R.legs) { l.dx -= x; l.dz -= z; } R.at.shift(); upto(R); if (mesh) { mesh.position.x += x; mesh.position.z += z; world.add(mesh); }
    } else { clearRoute(); stop = stopOn(dest); state = 'free'; planT = tick = 0; }
    place();
  }
  function clear() { close(); clearRoute(); dest = stop = null; state = 'idle'; pin.visible = false; if (label) label.visible = false; el.nav.classList.remove('on', 'done'); shown = {}; }   // no destination any more
  let hushed = false;
  function hush(on) { hushed = !!on; place(); el.nav.style.display = hushed ? 'none' : ''; }      // put the guidance out of sight and out of mind while another game has the street, and bring it back afterwards
  function update(dt, t) {
    if (!dest || hushed) return;
    const by = tall + Math.sin(t * 2.2) * (tall < 4 ? 0.1 : 0.35); pin.position.y = by + floor; pin.rotation.y = t * 1.3; beam.scale.y = by; beam.position.y = -by / 2; if (label) label.position.y = by + floor + (tall < 4 ? 0.85 : 3.7);
    if (state === 'arrived') { if (walking() && !foot && !dest.quiet && Math.hypot(dest.x - P.x, dest.z - P.z) > 9) go(dest, true); return; }      // (parked, and out of the car: the rest of the way on foot)
    planT -= dt; tick -= dt; if (walking() !== foot) { go(dest, true); return; }      // (out of the car, or in it again: another way there)
    if (state === 'station') { if (planT <= 0) { planT = 1; if (Math.hypot(stop.x - P.x, stop.z - P.z) > 70) go(dest, true); } return; }      // (driven off again: back to it)
    if (dest.x === undefined && dest.town === TOWN.id && !LINKS.me) { clear(); return; }      // (it was only the town: here it is)
    if (state === 'free') {    // no drivable route from here: point at the pin and keep trying
      const on = here(), d = on ? Math.hypot(stop.x - P.x, stop.z - P.z) : 0; if (on && d < 16) { arrive(); return; }
      if (planT <= 0) { go(dest, true); if (state !== 'free') return; planT = 2; }
      if (tick <= 0) { tick = 0.25; const no = !on && stop.town !== TOWN.id && !roads(stop.town); banner('pin', on ? 'Head for the pink pin' : foot ? 'Too far to walk. Take a car' : no ? 'The road to ' + TOWN_INFO[stop.town].name + ' is closed' : 'Make for the road out of town', full(stop) + (on ? ' · about ' + fmt(d) : '')); }
      return;
    }
    const R = route, q = project(); prog = q.s; seg = q.i; top = Math.max(top, prog);
    offT = q.d > (R.walk ? 8 : 14) && (top > 3 || q.d > (R.walk ? 20 : 50)) ? offT + dt : 0;   // not counted while still driving up to the first arrow
    if ((offT > 1.2 || top - prog > 25) && planT <= 0) { go(dest, true); return; }
    if (R.walk ? Math.hypot(P.x - R.end.x, P.z - R.end.z) < 2.8 && !(R.end.y !== undefined && Math.abs(R.end.y - FOOT.feet) > 1.2) : R.len - prog < 7 || Math.hypot(P.x - R.end.x, P.z - R.end.z) < 8) { arrive(); return; }
    // arrows: hide the ones already passed, and run a pulse along the rest toward the destination
    if (mesh) {
      let first = 0; while (first < R.n && R.marks[first] < prog + (R.walk ? 1.4 : 3.5)) first++;
      mesh.geometry.setDrawRange(first * 6, (R.n - first) * 6);
      const ca = mesh.geometry.attributes.color, arr = ca.array, last = Math.min(R.n, first + 60);
      for (let i = first; i < last; i++) { const b = 0.6 + 0.4 * Math.max(0, Math.sin(t * 5.5 - i * 0.75)); for (let k = i * 18; k < i * 18 + 18; k++) arr[k] = b; }
      ca.needsUpdate = true;
    }
    ring.scale.setScalar((R.walk ? 0.5 : 1) * (1 + 0.1 * Math.sin(t * 4)));
    if (tick <= 0) {
      tick = 0.2; const rem = R.len - prog, line = full(stop) + ' · ' + fmt(rem), hd = P.h / D2R, ph = pointAt(R.pts, R.cum, prog)[2]; let nt = null;
      for (const tr of R.turns) if (tr.s > prog - 1 && Math.abs(tr.ang) >= 28) { nt = tr; break; }
      if (R.walk) tellWalk(R, line); else if (R.opp && angDiff(hd, ph) > 100) banner('uturn', 'Turn around when it’s safe', line);
      else if (nt) banner(Math.abs(nt.ang) > 135 ? 'uturn' : nt.ang > 0 ? 'right' : 'left', nt.s - prog > 14 ? 'In ' + fmt(nt.s - prog) + ', ' + turnText(nt) : cap(turnText(nt)), line);
      else banner('up', rem > 45 ? 'Keep going for ' + fmt(rem) : 'Just ahead on your ' + (R.end.right ? 'right' : 'left'), line);
    }
  }

  // ----------------------------------------------------------------------------- the picker
  let rows = [];                // the buttons on show, in order
  function lev(a, b) {          // edit distance, for forgiving a slip of the keys
    const m = a.length, n = b.length; let prev = []; for (let j = 0; j <= n; j++) prev[j] = j;
    for (let i = 1; i <= m; i++) { const cur = [i]; for (let j = 1; j <= n; j++) cur[j] = Math.min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (a[i - 1] === b[j - 1] ? 0 : 1)); prev = cur; }
    return prev[n];
  }
  const close1 = (t, w) => { const k = t.length >= 7 ? 2 : t.length >= 4 ? 1 : 0; if (!k) return false; for (const n of [t.length - 1, t.length, t.length + 1]) if (n > 1 && lev(t, w.slice(0, n)) <= k) return true; return false; };
  const order = (m, n) => (m.far === null ? 1e7 + m.air : m.far) - (n.far === null ? 1e7 + n.air : n.far);
  function choose(pl) { close(); audioKick(); if (innerWidth < 1000) toggleHelp(false); go(pl); }
  function render() {           // the list for whatever is typed in the search box, nearest first in each group
    const typed = el.q.value.trim(), toks = norm(typed).replace(/[^a-z0-9 ]+/g, ' ').split(/\s+/).filter(Boolean); el.c.hidden = !el.q.value;
    const all = places.concat(AWAY); let hit = all.filter(p => toks.every(t => p.key.includes(t))), loose = false;
    if (!hit.length && toks.length) { hit = all.filter(p => toks.every(t => p.words.some(w => w.includes(t) || close1(t, w)))); loose = hit.length > 0; }
    el.list.textContent = ''; rows = [];
    const [ate, of] = DINE.count(); el.n.textContent = !toks.length ? places.length + ' places, nearest first' + (ate ? ' · you have eaten at ' + ate + ' of ' + of : '') : !hit.length ? 'No matches' : loose ? 'Closest matches, nearest first' : hit.length + (hit.length === 1 ? ' match' : ' matches, nearest first');
    if (!hit.length) { const d = document.createElement('div'); d.className = 'none'; d.textContent = 'Nothing on this map matches “' + typed + '”. Try a name or a kind of food, like pizza, sushi or coffee.'; el.list.appendChild(d); return; }
    for (const [k, title] of GROUPS) {
      const L = hit.filter(p => p.k === k).sort(order); if (!L.length) continue;
      const h = document.createElement('h3'); h.textContent = title; el.list.appendChild(h);
      for (const pl of L) {
        const b = document.createElement('button'), n = document.createElement('span'), nb = document.createElement('b'), ns = document.createElement('small'), d = document.createElement('span');
        b.type = 'button'; n.className = 'n'; d.className = 'd'; nb.textContent = pl.name; ns.textContent = pl.sub + (pl.poi && INSIDE.opens(pl.poi) ? ' · open door' : ''); d.textContent = pl.far !== null ? feet(pl.far) : pl.k === 'away' ? '' : 'about ' + feet(pl.air);
        n.appendChild(nb); n.appendChild(ns); b.appendChild(n); const been = pl.poi ? DINE.been(pl.town, pl.name, pl.x, pl.z) : 0; if (been) { const m = document.createElement('span'); m.className = 'ate'; m.title = 'You have eaten here' + (been > 1 ? ' ' + been + ' times' : ''); m.innerHTML = ICON.fork; b.appendChild(m); } b.appendChild(d); b.addEventListener('click', () => choose(pl)); el.list.appendChild(b); rows.push(b);
      }
    }
    el.list.scrollTop = 0;
  }
  // the other towns, for the list: each of the ways there, by road and by train
  let AWAY = []; function away() {
    const out = []; for (const id in TOWN_DATA) {
      const Q = id === TOWN.id ? null : roads(id); if (!Q) continue; const i = Q.findIndex(q => q.by), T = TOWN_INFO[id].name, put = (sub, rail) => out.push({ name: T, id: 'town/' + id + (rail ? '/rail' : ''), town: id, k: 'away', sub, rail, key: norm(T + ' ' + sub + ' downtown town' + (rail ? ' light rail link station' : ' road drive')), h: 0, tgt: null, far: null, air: 0 });
      if (i >= 0) { const s = LRT.stops(i ? Q[i - 1].to : TOWN.id)[0]; if (s) put('The 2 Line from ' + s.name + (Q.length > i + 1 ? ', then ' + Q[i + 1].L.name : ''), true); } if (!walking()) put(Q.map((q, n) => (n ? 'then ' : '') + q.L.name).join(', ').replace(/^/, 'By road: '), false);
    }
    for (const p of out) { p.words = p.key.split(/\s+/); const s = stopOn(p), R = walking() ? planWalk(s) : plan(s); p.far = R ? R.len : null; } return out;
  }
  const beyond = () => { const p = TOWN.id === MALL.TOWN ? null : square(); if (!p || !roads(p.town)) return []; const s = stopOn(p), R = walking() ? planWalk(s) : plan(s); p.far = R ? R.len : null; p.air = 0; return walking() && !R ? [] : [p]; };      // the mall, from another town
  function measure() {          // driving distance from the car, as it stands now, to every place
    if (walking()) { for (const pl of places) { pl.far = null; pl.air = 1.25 * Math.hypot(pl.x - P.x, pl.z - P.z); } return; }      // (on foot: about how far, as the crow flies and a bit)
    const S = starts(), sp = S.length ? spread(S) : null;
    for (const pl of places) { const bt = sp ? best(S, sp, pl) : null; pl.far = bt ? bt.rc.m : null; pl.air = Math.hypot(pl.x - P.x, pl.z - P.z); }
  }
  function open() {             // distances are measured afresh from wherever the car is right now
    if (isOpen) return; isOpen = true; for (const k in keys) keys[k] = false; keys.hand = true;
    measure(); AWAY = beyond().concat(away()); el.q.value = ''; { const w = walking(); $('pickS').textContent = 'Pick one and follow the blue arrows on the ' + (w ? 'sidewalk.' : 'road.'); $('pickH').textContent = w ? 'On foot from here' : 'Drive from your car'; el.x.textContent = w ? 'Just walk around' : 'Just drive around'; } render(); el.pick.classList.remove('hide');
    el.q.focus({ preventScroll: true });
  }
  function close() { if (!isOpen) return; isOpen = false; keys.hand = MODE !== 'drive'; el.pick.classList.add('hide'); const a = document.activeElement; if (a && a.blur) a.blur(); }
  function move(d) { const B = [el.q, ...rows, el.x], i = B.indexOf(document.activeElement), n = B[clamp(i + d, 0, B.length - 1)] || B[0]; n.focus(); if (n !== el.q) n.scrollIntoView({ block: 'nearest' }); }
  function key(e) {             // keys while the list is open: type to search, arrows to move, Enter to go, Esc to back out
    const inQ = document.activeElement === el.q;
    if (e.code === 'Escape') { if (el.q.value) { el.q.value = ''; render(); el.q.focus(); } else { close(); audioKick(); } e.preventDefault(); }
    else if (e.code === 'ArrowDown' || e.code === 'ArrowUp') { move(e.code === 'ArrowDown' ? 1 : -1); e.preventDefault(); }
    else if (e.code === 'Enter' || e.code === 'NumpadEnter') { if (inQ) { if (rows[0]) rows[0].click(); e.preventDefault(); } }
    else if (!inQ && ((e.key && e.key.length === 1 && e.key !== ' ') || e.code === 'Backspace')) el.q.focus();
  }
  TOWN_HOOKS.push(retown);
  el.q.addEventListener('input', render);
  el.c.addEventListener('click', () => { el.q.value = ''; render(); el.q.focus(); });
  el.x.addEventListener('click', () => { close(); audioKick(); });
  el.pick.addEventListener('click', e => { if (e.target === el.pick) close(); });

  // ----------------------------------------------------------------------------- minimap overlay
  function trace(g, fx, fz) {   // lay the rest of the route into a canvas path, using the caller's map projection
    if (!route) return false; const p0 = pointAt(route.pts, route.cum, prog); g.beginPath(); g.moveTo(fx(p0[0]), fz(p0[1]));
    for (let i = 0; i < route.pts.length; i++) if (route.cum[i] > prog) g.lineTo(fx(route.pts[i][0]), fz(route.pts[i][1]));
    return true;
  }
  function mini(g) {           // drawn in map-image coordinates
    if (hushed) return;
    g.strokeStyle = '#1aa7f5'; g.lineWidth = 7; g.lineJoin = g.lineCap = 'round'; if (trace(g, MAPIMG.X, MAPIMG.Y)) g.stroke();
  }
  const spot = () => !dest || hushed ? null : here() ? stop : route ? route.end : null;      // where that is, in the meters of the town being played: a place in the next town too, once the way there is known
  function miniPin(g, W, cy, k) {   // the destination, held at the rim when it is off the little map
    const q = spot(); if (!q) return; const dx = (MAPIMG.X(q.x) - MAPIMG.X(P.x)) * k, dy = (MAPIMG.Y(q.z) - MAPIMG.Y(P.z)) * k, c = Math.cos(P.h), s = Math.sin(P.h);
    let x = W / 2 + dx * c + dy * s, y = cy - dx * s + dy * c; const ox = x - W / 2, oy = y - W / 2, r = Math.hypot(ox, oy), lim = W / 2 - 22; if (r > lim) { x = W / 2 + ox / r * lim; y = W / 2 + oy / r * lim; }
    g.fillStyle = '#ff3d95'; g.strokeStyle = '#fff'; g.lineWidth = 4; g.beginPath(); g.arc(x, y, r > lim ? 9 : 12, 0, 6.283); g.fill(); g.stroke(); g.fillStyle = '#fff'; g.beginPath(); g.arc(x, y, 3.5, 0, 6.283); g.fill();
  }
  return { get places() { return places; }, lots, clear, spot, stop: () => stop, away, curb: pl => targets(pl)[0] || null, open, close, move, key, update, mini, miniPin, go, measure, trace, feet, fmt, hush, dest: () => dest, left: () => route ? route.len - prog : null, endSide: right => { if (route) route.end = Object.assign({}, route.end, { right: !!right }); }, arrived: () => state === 'arrived', find: t => { el.q.value = t; render(); return rows.map(b => b.textContent); }, at: s => route ? pointAt(route.pts, route.cum, s < 0 ? route.len + s : s) : null, isOpen: () => isOpen, walk: planWalk, get square() { return square(); }, goName: n => { const p = places.find(q => q.name === n) || (square() && n === square().name ? square() : null); if (p) go(p); return !!p; }, state: () => ({ state, len: route ? route.len : 0, prog, turns: route ? route.turns.length : 0, marks: route ? route.marks.length : 0 }), plan, reachAll: () => { const S = starts(), sp = S.length ? spread(S) : null; return places.map(pl => { const bt = sp ? best(S, sp, pl) : null; return [pl.name, bt ? Math.round(bt.rc.m) : -1, Math.round(targets(pl)[0].d)]; }); } };
})();
