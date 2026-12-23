// =====================================================================================
// Navigation: choose a place to eat, then follow arrows painted on the road to it.
// Routes run over the lane graph the traffic uses, so they respect one-way streets and
// turn restrictions. Places, their types and cuisines come from the map export.
//   NAV.go({ name, x, z, h, ... })   arrows to a place. town: the town it is in, when that is not the one being played (the way there goes over the roads between the towns,
//                    and carries on when the town changes on the way); with no x and z it is that town itself, and ends where its streets begin. rail: the way goes by
//                    the 2 Line, so the arrows lead to the station here, and on from the other one after the ride. quiet: nothing is said on arriving. bare: no pin, no ring
// =====================================================================================
const NAV = (() => {
  let lanes = TRAF.lanes, conn = TRAF.connector;   // the streets are those of the town in play (retown)
  const nice = s => { s = s.replace(/_/g, ' '); return s.charAt(0).toUpperCase() + s.slice(1); };
  const TYPE = { restaurant: 'Restaurant', fast_food: 'Quick bite', cafe: 'Café', ice_cream: 'Ice cream', bar: 'Bar', pub: 'Pub', hookah_lounge: 'Lounge' };
  const norm = s => s.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase();
  const ALSO = { sushi: 'japanese', gelato: 'ice cream dessert', coffee_shop: 'coffee', bubble_tea: 'boba', sandwich: 'sandwiches subs', kebab: 'kabob' };
  const placesOf = (D, town) => D.pois.filter(p => p.k === 'food' || p.k === 'cafe' || p.k === 'bar').map(p => {
    const cu = (p.cu || '').split(';').filter(Boolean), sub = cu.length ? nice(cu[0]) : (TYPE[p.am] || 'Food and drink');
    const key = norm([p.name, sub, cu.join(' ').replace(/_/g, ' '), cu.map(c => ALSO[c] || '').join(' '), (p.am || '').replace(/_/g, ' '), p.am === 'cafe' && !cu.length ? 'coffee' : '', p.am === 'ice_cream' ? 'dessert' : '', p.k === 'bar' ? 'bar pub drinks' : p.k === 'food' ? 'restaurant' : ''].join(' ')).replace(/[^a-z0-9 ]+/g, ' ');
    return { name: p.name, id: town === 'kirkland' ? p.name : town + '/' + p.name, town, k: p.k, sub, key, words: key.split(/\s+/).filter(Boolean), x: p.x, z: p.z, h: p.h, tgt: null, far: null, air: 0 };
  });
  let places = TOWN.places = placesOf(D, TOWN.id);
  const GROUPS = [['food', 'Restaurants'], ['cafe', 'Coffee, tea and dessert'], ['bar', 'Bars and pubs'], ['away', 'Other towns']];
  const fmt = m => { const ft = m * 3.281; return ft < 500 ? Math.max(10, Math.round(ft / 10) * 10) + ' ft' : Math.max(0.1, m / 1609.34).toFixed(1) + ' mi'; };
  const feet = m => { const ft = Math.max(10, Math.round(m * 3.281 / 10) * 10); return ft < 2640 ? ft.toLocaleString('en-US') + ' ft' : (m / 1609.34).toFixed(1) + ' mi'; };   // finer steps for the list
  const el = { nav: $('nav'), i: $('navI'), a: $('navA'), b: $('navB'), pick: $('pick'), list: $('pickL'), x: $('pickX'), q: $('pickQ'), c: $('pickC'), n: $('pickN') };
  const ICON = {
    up: '<path d="M12 20V5"/><path d="M6 11l6-6 6 6"/>',
    right: '<path d="M7 20v-7a4 4 0 0 1 4-4h8"/><path d="M15 5l4 4-4 4"/>',
    left: '<path d="M17 20v-7a4 4 0 0 0-4-4H5"/><path d="M9 5L5 9l4 4"/>',
    uturn: '<path d="M7 20V10a5 5 0 0 1 10 0v5"/><path d="M13.5 11.5L17 15l3.5-3.5"/>',
    pin: '<path d="M12 21s-6-5.2-6-10a6 6 0 0 1 12 0c0 4.8-6 10-6 10z"/><circle cx="12" cy="11" r="2.2"/>',
    train: '<rect x="6" y="3" width="12" height="14" rx="3.5"/><path d="M6 11h12M9 14h.01M15 14h.01M9 17l-2.5 4M15 17l2.5 4"/>'
  };

  // ----------------------------------------------------------------------------- routing
  function onLane(L, x, z) {   // closest point of a lane's centre line: distance, position along it, heading there
    let bd = 1e9, bs = 0, bh = 0; const Q = L.pts;
    for (let i = 0; i + 1 < Q.length; i++) { const a = Q[i], b = Q[i + 1], dx = b[0] - a[0], dz = b[1] - a[1], L2 = dx * dx + dz * dz || 1, t = clamp(((x - a[0]) * dx + (z - a[1]) * dz) / L2, 0, 1), d = Math.hypot(x - a[0] - dx * t, z - a[1] - dz * t); if (d < bd) { bd = d; bs = L.cum[i] + Math.sqrt(L2) * t; bh = hdgOf(a, b); } }
    return { d: bd, s: bs, hd: bh };
  }
  function targets(pl) {       // places on nearby streets where you could pull up, with a cost for the far kerb
    if (pl.tgt) return pl.tgt; const all = [];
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
  function planIn(pl, S = starts()) {      // in the streets of one town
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
    if (pts.length < 2) pts.push([tg.x, tg.z], [tg.x + 0.1, tg.z]);
    if (pl.train) {      // to a station: off the lane at the end, right up to the sign at the curb, on whichever side of the street that is
      for (let cut = 9; pts.length > 1 && cut > 0;) { const a = pts[pts.length - 1], b = pts[pts.length - 2], d = Math.hypot(a[0] - b[0], a[1] - b[1]); if (d > cut) { pts[pts.length - 1] = [lerp(a[0], b[0], cut / d), lerp(a[1], b[1], cut / d)]; break; } if (pts.length === 2) break; pts.pop(); cut -= d; }
      pts.push([pl.x, pl.z]);
    }
    const cum = cumLen(pts);
    return { pts, cum, len: cum[cum.length - 1], turns, end: pl.train ? Object.assign({}, tg, { x: pl.x, z: pl.z }) : tg, opp: st.opp, marks: [] };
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
    const e = last.R.end, cum = cumLen(pts); return { pts, cum, len: cum[cum.length - 1], turns, end: Object.assign({}, e, { x: e.x - last.dx, z: e.z - last.dz }), opp: legs[0].R.opp, marks: [], at, legs };
  }

  // ----------------------------------------------------------------------------- things drawn in the world
  const BLUE = C(0x1fb4ff);
  const flat = { transparent: true, depthWrite: false, toneMapped: false, polygonOffset: true, polygonOffsetFactor: -6, polygonOffsetUnits: -6 };
  const arrowMat = new THREE.MeshBasicMaterial(Object.assign({ map: MARKS.arrow, color: BLUE, vertexColors: true }, flat));
  const ring = MARKS.ring(1.95, 0xff3d95); ring.material.opacity = 0.9; ring.visible = false; world.add(ring);
  const pin = MARKS.pin(0xff3d95), beam = pin.beam; pin.visible = false; world.add(pin);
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
    const qb = new QB(); for (let s = 5; s < R.len - 2.5; s += 5.2) { const p = pointAt(R.pts, R.cum, s); qb.decal(p[0], p[1], p[2], 2.5, 3.5, [0, 0, 1, 1], 0.05); R.marks.push(s); }
    if (R.marks.length) { const g = qb.geom(), v = g.attributes.position; if (LINKS.here.length) for (let i = 0; i < v.count; i++) v.setY(i, v.getY(i) + rise(R, v.getX(i), v.getZ(i), R.marks[Math.floor(i / 6)])); g.setAttribute('color', new THREE.Float32BufferAttribute(new Float32Array(R.marks.length * 18).fill(1), 3)); mesh = new THREE.Mesh(g, arrowMat); mesh.renderOrder = 3; mesh.frustumCulled = false; world.add(mesh); }
    upto(R);
  }

  // ----------------------------------------------------------------------------- guidance
  let floor = 0, dest = null, stop = null, route = null, state = 'idle', prog = 0, top = 0, seg = 0, offT = 0, planT = 0, tick = 0, isOpen = false, shown = {}, tag = '';      // dest: where the player is going; stop: where the arrows lead just now, which is the same place, or the station on the way to it
  const turnText = t => { const a = Math.abs(t.ang), w = t.ang > 0 ? 'right' : 'left'; return (a > 135 ? 'make a U-turn' : a > 55 ? 'turn ' + w : 'bear ' + w) + (t.name && t.name !== t.from ? ' onto ' + t.name : ''); };
  const cap = s => s.charAt(0).toUpperCase() + s.slice(1);
  function banner(icon, a, b, done) {
    if (shown.i !== icon) { el.i.innerHTML = ICON[icon]; shown.i = icon; } if (shown.a !== a) { el.a.textContent = a; shown.a = a; } if (shown.b !== b) { el.b.textContent = b; shown.b = b; }
    el.nav.classList.add('on'); el.nav.classList.toggle('done', !!done);
  }
  // by train: the sign at the curb of the station on this side of it (88_ride.js), wherever the way there begins
  function stopOn(pl) {
    if (!pl.rail || pl.town === TOWN.id) return pl; const Q = roads(pl.town) || [], i = Q.findIndex(q => q.by); if (i < 0) return pl; const id = i ? Q[i - 1].to : TOWN.id, s = LRT.stops(id)[0]; return s ? { name: s.name, town: id, x: s.x, z: s.z, h: s.h, tgt: null, train: Q[i].to } : pl;
  }
  const here = () => !!dest && stop.town === TOWN.id && stop.x !== undefined && !stop.bare;
  const full = pl => pl.name + (pl.town !== TOWN.id && pl.x !== undefined && !pl.bare ? ', ' + TOWN_INFO[pl.town].name : '');
  function place() {            // the pin, its name and the ring, where the arrows lead: once that is in the town being played (but for a station, which has a sign of its own in the street: 88_ride.js)
    const on = here(), pl = stop; if (on) {
      const f = fwd(pl.h); floor = LINKS.y(pl.x, pl.z); pin.position.set(pl.x + f[0] * 1.3, floor + 5.6, pl.z + f[1] * 1.3); if (tag !== pl.name) setLabel(tag = pl.name); label.position.set(-pin.position.x, floor + 9.2, pin.position.z);
      if (route) { const e = route.end, y = LINKS.y(e.x, e.z); ring.position.set(e.x, y + 0.05, e.z); tilt.set(LINKS.y(e.x - 1, e.z) - LINKS.y(e.x + 1, e.z), 2, LINKS.y(e.x, e.z - 1) - LINKS.y(e.x, e.z + 1)).normalize(); ring.quaternion.setFromUnitVectors(up3, tilt); }
    }
    pin.visible = on && !hushed && !stop.train; if (label) label.visible = pin.visible; ring.visible = pin.visible && !!route; if (mesh) mesh.visible = !hushed;
  }
  function go(pl, again) {
    if (!pl.town) pl.town = TOWN.id; dest = pl; stop = stopOn(pl); clearRoute(); const R = plan(stop); planT = 1.5; prog = top = seg = 0; offT = 0; state = R ? 'go' : 'free';
    if (R) { route = R; paint(R); } if (!again) { tag = ''; chime([660, 880]); } place(); tick = 0;
  }
  function arrive() {
    if (stop.x === undefined) { clear(); return; }      // (it was only the town: here it is)
    if (stop !== dest) { state = 'station'; planT = 1; clearRoute(); place(); banner('train', 'Take the 2 Line to ' + TOWN_INFO[stop.train].name, 'Stop at the blue sign and press E'); return; }
    const f = [Math.sin(P.h), Math.cos(P.h)], dx = dest.x - P.x, dz = dest.z - P.z, walk = Math.hypot(dx, dz), side = f[0] * dz - f[1] * dx > 0 ? 'left' : 'right';
    state = 'arrived'; clearRoute(); if (dest.quiet) { el.nav.classList.remove('on', 'done'); shown = {}; return; }   // (a stop on a mission: the mission says what comes next)
    banner('pin', 'You’ve arrived at ' + dest.name, walk > 24 ? 'It’s about ' + fmt(walk) + ' away on foot. Look for the pink pin.' : 'It’s on your ' + side + '. Press E to pick another place.', true);
    toast('You’ve arrived at ' + dest.name, '#1f8a4c', 3.2); chime([784, 988, 1175]);
  }
  function project() {         // closest point of the route near where the car last was
    const R = route, n = R.pts.length; let bd = 1e9, bs = prog, bi = seg, i1 = seg; while (i1 < n - 1 && R.cum[i1] < R.cum[seg] + 70) i1++;
    for (let i = Math.max(0, seg - 4); i < Math.min(n - 1, i1 + 1); i++) { const a = R.pts[i], b = R.pts[i + 1], dx = b[0] - a[0], dz = b[1] - a[1], L2 = dx * dx + dz * dz || 1, t = clamp(((P.x - a[0]) * dx + (P.z - a[1]) * dz) / L2, 0, 1), d = Math.hypot(P.x - a[0] - dx * t, P.z - a[1] - dz * t); if (d < bd) { bd = d; bs = R.cum[i] + Math.sqrt(L2) * t; bi = i; } }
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
    const by = 5.6 + Math.sin(t * 2.2) * 0.35; pin.position.y = by + floor; pin.rotation.y = t * 1.3; beam.scale.y = by; beam.position.y = -by / 2; if (label) label.position.y = by + floor + 3.7;
    if (state === 'arrived') return;
    planT -= dt; tick -= dt;
    if (state === 'station') { if (planT <= 0) { planT = 1; if (Math.hypot(stop.x - P.x, stop.z - P.z) > 70) go(dest, true); } return; }      // (driven off again: back to it)
    if (dest.x === undefined && dest.town === TOWN.id && !LINKS.me) { clear(); return; }      // (it was only the town: here it is)
    if (state === 'free') {    // no drivable route from here: point at the pin and keep trying
      const on = here(), d = on ? Math.hypot(stop.x - P.x, stop.z - P.z) : 0; if (on && d < 16) { arrive(); return; }
      if (planT <= 0) { go(dest, true); if (state !== 'free') return; planT = 2; }
      if (tick <= 0) { tick = 0.25; const no = !on && stop.town !== TOWN.id && !roads(stop.town); banner('pin', on ? 'Head for the pink pin' : no ? 'The road to ' + TOWN_INFO[stop.town].name + ' is closed' : 'Make for the road out of town', full(stop) + (on ? ' · about ' + fmt(d) : '')); }
      return;
    }
    const R = route, q = project(); prog = q.s; seg = q.i; top = Math.max(top, prog);
    offT = q.d > 14 && (top > 3 || q.d > 50) ? offT + dt : 0;   // not counted while still driving up to the first arrow
    if ((offT > 1.2 || top - prog > 25) && planT <= 0) { go(dest, true); return; }
    if (R.len - prog < 7 || Math.hypot(P.x - R.end.x, P.z - R.end.z) < 8) { arrive(); return; }
    // arrows: hide the ones already passed, and run a pulse along the rest toward the destination
    if (mesh) {
      let first = 0; while (first < R.n && R.marks[first] < prog + 3.5) first++;
      mesh.geometry.setDrawRange(first * 6, (R.n - first) * 6);
      const ca = mesh.geometry.attributes.color, arr = ca.array, last = Math.min(R.n, first + 60);
      for (let i = first; i < last; i++) { const b = 0.6 + 0.4 * Math.max(0, Math.sin(t * 5.5 - i * 0.75)); for (let k = i * 18; k < i * 18 + 18; k++) arr[k] = b; }
      ca.needsUpdate = true;
    }
    ring.scale.setScalar(1 + 0.1 * Math.sin(t * 4));
    if (tick <= 0) {
      tick = 0.2; const rem = R.len - prog, line = full(stop) + ' · ' + fmt(rem), hd = P.h / D2R, ph = pointAt(R.pts, R.cum, prog)[2]; let nt = null;
      for (const tr of R.turns) if (tr.s > prog - 1 && Math.abs(tr.ang) >= 28) { nt = tr; break; }
      if (R.opp && angDiff(hd, ph) > 100) banner('uturn', 'Turn around when it’s safe', line);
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
    el.n.textContent = !toks.length ? places.length + ' places, nearest first' : !hit.length ? 'No matches' : loose ? 'Closest matches, nearest first' : hit.length + (hit.length === 1 ? ' match' : ' matches, nearest first');
    if (!hit.length) { const d = document.createElement('div'); d.className = 'none'; d.textContent = 'Nothing on this map matches “' + typed + '”. Try a name or a kind of food, like pizza, sushi or coffee.'; el.list.appendChild(d); return; }
    for (const [k, title] of GROUPS) {
      const L = hit.filter(p => p.k === k).sort(order); if (!L.length) continue;
      const h = document.createElement('h3'); h.textContent = title; el.list.appendChild(h);
      for (const pl of L) {
        const b = document.createElement('button'), n = document.createElement('span'), nb = document.createElement('b'), ns = document.createElement('small'), d = document.createElement('span');
        b.type = 'button'; n.className = 'n'; d.className = 'd'; nb.textContent = pl.name; ns.textContent = pl.sub; d.textContent = pl.far !== null ? feet(pl.far) : pl.k === 'away' ? '' : 'about ' + feet(pl.air);
        n.appendChild(nb); n.appendChild(ns); b.appendChild(n); b.appendChild(d); b.addEventListener('click', () => choose(pl)); el.list.appendChild(b); rows.push(b);
      }
    }
    el.list.scrollTop = 0;
  }
  // the other towns, for the list: each of the ways there, by road and by train
  let AWAY = []; function away() {
    const out = []; for (const id in TOWN_DATA) {
      const Q = id === TOWN.id ? null : roads(id); if (!Q) continue; const i = Q.findIndex(q => q.by), T = TOWN_INFO[id].name, put = (sub, rail) => out.push({ name: T, id: 'town/' + id + (rail ? '/rail' : ''), town: id, k: 'away', sub, rail, key: norm(T + ' ' + sub + ' downtown town' + (rail ? ' light rail link station' : ' road drive')), h: 0, tgt: null, far: null, air: 0 });
      if (i >= 0) { const s = LRT.stops(i ? Q[i - 1].to : TOWN.id)[0]; if (s) put('The 2 Line from ' + s.name + (Q.length > i + 1 ? ', then ' + Q[i + 1].L.name : ''), true); } put(Q.map((q, n) => (n ? 'then ' : '') + q.L.name).join(', ').replace(/^/, 'By road: '), false);
    }
    for (const p of out) { p.words = p.key.split(/\s+/); const R = plan(stopOn(p)); p.far = R ? R.len : null; } return out;
  }
  function measure() {          // driving distance from the car, as it stands now, to every place
    const S = starts(), sp = S.length ? spread(S) : null;
    for (const pl of places) { const bt = sp ? best(S, sp, pl) : null; pl.far = bt ? bt.rc.m : null; pl.air = Math.hypot(pl.x - P.x, pl.z - P.z); }
  }
  function open() {             // distances are measured afresh from wherever the car is right now
    if (isOpen) return; isOpen = true; for (const k in keys) keys[k] = false; keys.hand = true;
    measure(); AWAY = away(); el.q.value = ''; render(); el.pick.classList.remove('hide');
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
  return { get places() { return places; }, lots, clear, spot, stop: () => stop, away, curb: pl => targets(pl)[0] || null, open, close, move, key, update, mini, miniPin, go, measure, trace, feet, fmt, hush, dest: () => dest, left: () => route ? route.len - prog : null, endSide: right => { if (route) route.end = Object.assign({}, route.end, { right: !!right }); }, arrived: () => state === 'arrived', find: t => { el.q.value = t; render(); return rows.map(b => b.textContent); }, at: s => route ? pointAt(route.pts, route.cum, s < 0 ? route.len + s : s) : null, isOpen: () => isOpen, goName: n => { const p = places.find(q => q.name === n); if (p) go(p); return !!p; }, state: () => ({ state, len: route ? route.len : 0, prog, turns: route ? route.turns.length : 0, marks: route ? route.marks.length : 0 }), plan, reachAll: () => { const S = starts(), sp = S.length ? spread(S) : null; return places.map(pl => { const bt = sp ? best(S, sp, pl) : null; return [pl.name, bt ? Math.round(bt.rc.m) : -1, Math.round(targets(pl)[0].d)]; }); } };
})();
