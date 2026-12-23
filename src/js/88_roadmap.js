// =====================================================================================
// The roads between the towns, and the stations, on the maps: the little round one (80_hud.js), the half map and the full one (85_bigmap.js).
// Each road is drawn once, with the land on either side of it, as a picture in its own meters. Both of the towns it joins lay the same picture
// down, so nothing on a map moves when the one is changed for the other on the way (88_roads.js).
//   mini(g)                      the roads out of this town, in the coordinates of its map picture (72_townmap.js); pins(g, W, cy, k): what stands upright on the little map
//   land(g, X, Y, k)             the same on the larger maps (X, Y: from meters to their pixels; k: pixels to the meter), and the edge of the next town where a road comes into it
//   names()                      the names along the roads, as the maps have those of the town's streets
//   signs(g, X, Y, FONT, k, box, clear) where each road leads, where it leaves the picture (box: left, top, right, bottom; clear: [[x, y, r], ...], what its words are not to lie on) -> where on it each of these stands: [{ x, y, to, no: closed, tx, ty, w: its words }]
//   station(g, x, y, r)          the sign of a station
//   make()                       one more of these pictures is made (behind the loading screen) -> whether there are more
// =====================================================================================
const ROADMAP = (() => {
  const K = 2, PAD = 130, NEAR = 230;      // pixels to the meter, as on the towns' own pictures; how much land on either side is drawn; how much of the next town can be seen (m)
  const COL = { land: '#dde2d3', walk: '#ece9e0', road: '#ffffff', fast: '#fbe7ad', edge: '#e0c675', mid: '#c6cac2', to: '#12798a', toText: '#0d7d8c', shut: '#c2541b', shutText: '#a8430f', train: '#0f74b8' };
  const PIC = {}, FAR = {};
  const picture = (w, h) => { const c = document.createElement('canvas'); c.width = Math.ceil(w); c.height = Math.ceil(h); return c; };

  // ---- a road and its land, in its own meters
  function pic(L) {
    if (PIC[L.id]) return PIC[L.id]; const b = L.box, x0 = b[0] - PAD, z1 = b[3] + PAD, c = picture((b[2] - b[0] + 2 * PAD) * K, (b[3] - b[1] + 2 * PAD) * K), g = c.getContext('2d'), X = x => (x - x0) * K, Y = z => (z1 - z) * K, o = {};
    const strip = (a, e, lo, hi) => { g.beginPath(); for (let s = a; s <= e; s += 2) { L.at(s, lo(clamp(s, 0, L.S)), o); if (s === a) g.moveTo(X(o.x), Y(o.z)); else g.lineTo(X(o.x), Y(o.z)); } for (let s = e; s >= a; s -= 2) { L.at(s, hi(clamp(s, 0, L.S)), o); g.lineTo(X(o.x), Y(o.z)); } g.closePath(); };
    const path = q => { g.beginPath(); for (let i = 0; i < q.length; i += 2) i ? g.lineTo(X(q[i]), Y(q[i + 1])) : g.moveTo(X(q[i]), Y(q[i + 1])); };
    strip(0, L.S, s => -L.span(s), s => L.span(s)); g.fillStyle = COL.land; g.fill();
    strip(-1, L.S + 1, s => -L.el(s) - 0.9, s => L.er(s) + 0.9); g.fillStyle = COL.walk; g.fill(); strip(-1.5, L.S + 1.5, s => -L.wl(s), s => L.wr(s)); g.fillStyle = COL.road; g.fill();
    if (L.MC) { const a = Math.ceil(L.m0 / 2) * 2; strip(a, L.m1, s => L.mc(s) - L.mh(s), s => L.mc(s) + L.mh(s)); g.fillStyle = COL.mid; g.fill(); }
    // the railway where it goes on past the edge of a town, from where the town's own picture begins to fade
    L.ends.forEach((e, k) => {
      const T = TOWN_DATA[e[0]]; if (!T || !T.rail) return; const ox = e[1] - (k ? L.X[L.N] : 0), oz = e[2] - (k ? L.Z[L.N] : 0), bb = T.bbox;
      g.save(); g.beginPath(); g.rect(0, 0, c.width, c.height); g.rect(X(bb[0] - 36 - ox), Y(bb[3] + 36 - oz), (bb[2] - bb[0] + 72) * K, (bb[3] - bb[1] + 72) * K); g.clip('evenodd'); g.lineJoin = 'round';
      for (const t of T.rail.tracks) { path(t.map((v, i) => v - (i & 1 ? oz : ox))); g.strokeStyle = '#7d8590'; g.lineWidth = 5; g.setLineDash([]); g.stroke(); g.strokeStyle = '#f4f5f6'; g.lineWidth = 2.2; g.setLineDash([9, 9]); g.stroke(); } g.restore();
    });
    return PIC[L.id] = { c, x0, z1, w: c.width / K, h: c.height / K };
  }
  // ---- the next town, as much of it as lies round the place where the road comes into it: its own map picture, fading out toward the rim (null: it has not been built yet)
  function far(q) {
    const T = TOWNS[q.to], key = q.to + q.L.id; if (!T || FAR[key]) return FAR[key] || null; const e = LINKS.of(q.to).find(a => a.L === q.L), m = T.x.MAPIMG, c = picture(NEAR * 2 * K, NEAR * 2 * K), g = c.getContext('2d'), R = NEAR * K;
    g.drawImage(m.c, R - m.X(e.gx), R - m.Y(e.gz)); g.globalCompositeOperation = 'destination-in'; const f = g.createRadialGradient(R, R, R * 0.62, R, R, R); f.addColorStop(0, 'rgba(0,0,0,1)'); f.addColorStop(1, 'rgba(0,0,0,0)'); g.fillStyle = f; g.fillRect(0, 0, 2 * R, 2 * R); return FAR[key] = c;
  }

  function make() { for (const L of LINKS.all) if (!PIC[L.id]) { pic(L); return true; } for (const id in TOWNS) for (const q of LINKS.of(id)) if (TOWNS[q.to] && !FAR[q.to + q.L.id]) { far(q); return true; } return false; }

  // ---- what stands across a road that is closed, as the maps show it: a striped board from one side to the other
  function board(g, q, s, X, Y, k, least) {
    const L = q.L, a = L.at(s, -L.el(s)), b = L.at(s, L.er(s)), x = X(a.x + q.ox), y = Y(a.z + q.oz), x1 = X(b.x + q.ox), y1 = Y(b.z + q.oz), w = Math.max(least, 2.6 * k); g.save(); g.lineCap = 'butt';
    for (const [c, l, d] of [['#fff', w + 0.6 * least, []], [COL.shut, w, []], ['#fff', w * 0.62, [w * 0.8, w * 0.8]]]) { g.strokeStyle = c; g.lineWidth = l; g.setLineDash(d); g.beginPath(); g.moveTo(x, y); g.lineTo(x1, y1); g.stroke(); } g.restore();
  }
  const shut = q => CITY.barred(q);
  const boards = (g, X, Y, k, least) => { for (const b of WAYS.blocks()) { const q = LINKS.here.find(q => q.L === b.q.L); if (q) board(g, q, b.s, X, Y, k, least); } };

  // ---- the little map
  function mini(g) {
    const m = MAPIMG; for (const q of LINKS.here) { const b = q.box; if (P.x < b[0] - 180 || P.x > b[2] + 180 || P.z < b[1] - 180 || P.z > b[3] + 180) continue; const p = pic(q.L); g.drawImage(p.c, m.X(p.x0 + q.ox), m.Y(p.z1 + q.oz)); }
    boards(g, m.X, m.Y, m.s, 5);
  }
  // ---- the larger maps
  function land(g, X, Y, k) {
    for (const q of LINKS.here) {
      const L = q.L, p = pic(L), c = far(q); if (c) { const e = q.end ? 0 : L.N; g.drawImage(c, X(L.X[e] + q.ox - NEAR), Y(L.Z[e] + q.oz + NEAR), NEAR * 2 * k, NEAR * 2 * k); }
      g.drawImage(p.c, X(p.x0 + q.ox), Y(p.z1 + q.oz), p.w * k, p.h * k);
    }
    boards(g, X, Y, k, 5);
  }
  // a name to each part of a road, once every few hundred meters
  const NAMES = {};
  function names() {
    if (NAMES[TOWN.id]) return NAMES[TOWN.id]; const out = NAMES[TOWN.id] = [];
    for (const q of LINKS.here) q.L.names.forEach(([a, name], i) => { const b = i + 1 < q.L.names.length ? q.L.names[i + 1][0] : q.L.S, n = Math.max(1, Math.round((b - a) / 260)), len = (b - a) / n; for (let k = 0; k < n; k++) { const p = q.L.at(a + (k + 0.5) * len, 0); out.push({ name, x: p.x + q.ox, z: p.z + q.oz, h: p.h / D2R, len, out: LINKS.out(q, a + (k + 0.5) * len) }); } });
    return out;
  }
  // where a road leaves the picture: an arrow the way it goes, and where to. Out on a road, both ways are shown, the one back as well
  function signs(g, X, Y, FONT, k, box, clear) {
    const at = [], me = LINKS.me, seen = (q, n, m = 12) => { const x = X(q.L.X[n] + q.ox), y = Y(q.L.Z[n] + q.oz); return x > box[0] + m && x < box[2] - m && y > box[1] + m && y < box[3] - m; };
    for (const q of LINKS.here) for (const back of [false, true]) {
      const L = q.L, st = (q.end ? -1 : 1) * (back ? -1 : 1), stop = st > 0 ? L.N : 0; let i = q.end ? L.N : 0; if (me && me.q === q) i = Math.round(me.s / L.DS); else if (back) continue; if (!seen(q, i, 2)) continue;
      while (i !== stop && seen(q, i + st)) i += st; if (back && i === stop) continue; const x = X(L.X[i] + q.ox), y = Y(L.Z[i] + q.oz), no = !back && shut(q), to = L.ends[st > 0 ? 1 : 0][0], text = 'To ' + TOWN_INFO[to].name + (no ? ', closed' : '');
      g.save(); g.translate(x, y); if (no) { g.fillStyle = '#c62828'; g.strokeStyle = '#fff'; g.lineWidth = 2.4; g.beginPath(); g.arc(0, 0, 8.5, 0, 6.2832); g.stroke(); g.fill(); g.fillStyle = '#fff'; g.fillRect(-5, -1.7, 10, 3.4); }
      else { g.rotate(L.h(i * L.DS) + (st > 0 ? 0 : Math.PI)); g.fillStyle = COL.to; g.strokeStyle = '#fff'; g.lineWidth = 2.6; g.beginPath(); g.moveTo(0, -11); g.lineTo(8.5, 5.5); g.lineTo(0, 2); g.lineTo(-8.5, 5.5); g.closePath(); g.stroke(); g.fill(); } g.restore();
      g.font = '700 12' + FONT; g.textBaseline = 'middle'; g.textAlign = 'center'; const w = g.measureText(text).width, tx = clamp(x, box[0] + w / 2 + 8, box[2] - w / 2 - 8), row = v => clamp(y + v, box[1] + 12, box[3] - 12), up = y > (box[1] + box[3]) / 2 ? -22 : 22, free = v => clear.every(q => Math.abs(q[0] - tx) > w / 2 + q[2] || Math.abs(q[1] - row(v)) > 6 + q[2]), ty = row(free(up) || !free(-up) ? up : -up);
      g.lineJoin = 'round'; g.strokeStyle = 'rgba(255,255,255,.95)'; g.lineWidth = 3.6; g.strokeText(text, tx, ty); g.fillStyle = no ? COL.shutText : COL.toText; g.fillText(text, tx, ty); at.push({ x, y, to, no, tx, ty, w });
    }
    return at;
  }

  // ---- the stations
  function station(g, x, y, r) {       // a train from the front, white on the blue of the signs in the street (88_ride.js)
    const rr = (a, b, w, h, q) => { g.beginPath(); g.moveTo(a + q, b); g.arcTo(a + w, b, a + w, b + h, q); g.arcTo(a + w, b + h, a, b + h, q); g.arcTo(a, b + h, a, b, q); g.arcTo(a, b, a + w, b, q); g.closePath(); };
    g.save(); g.translate(x, y); g.fillStyle = COL.train; g.strokeStyle = '#fff'; g.lineWidth = r * 0.17; rr(-r, -r, 2 * r, 2 * r, r * 0.46); g.fill(); g.stroke();
    g.fillStyle = '#fff'; rr(-r * 0.5, -r * 0.68, r, r * 1.02, r * 0.26); g.fill(); g.fillStyle = COL.train; rr(-r * 0.35, -r * 0.46, r * 0.7, r * 0.36, r * 0.1); g.fill();
    for (const s of [-1, 1]) { g.beginPath(); g.arc(s * r * 0.25, r * 0.12, r * 0.095, 0, 6.2832); g.fill(); } g.strokeStyle = '#fff'; g.lineWidth = r * 0.13; g.lineCap = 'round'; for (const s of [-1, 1]) { g.beginPath(); g.moveTo(s * r * 0.26, r * 0.42); g.lineTo(s * r * 0.44, r * 0.68); g.stroke(); } g.restore();
  }
  // where the town's station is: the middle of its platform, and its name
  const STATION = {};
  function stationOf(id) {
    if (id in STATION) return STATION[id]; const R = TOWN_DATA[id] && TOWN_DATA[id].rail; if (!R || !R.name) return STATION[id] = null;
    const q = R.platform; let x = 0, z = 0; for (let i = 0; i < q.length; i += 2) { x += q[i]; z += q[i + 1]; } return STATION[id] = { name: R.name + ' Station', x: x / q.length * 2, z: z / q.length * 2 };
  }
  function pins(g, W, cy, k) {
    const q = stationOf(TOWN.id); if (!q) return; const c = Math.cos(P.h), s = Math.sin(P.h), dx = (MAPIMG.X(q.x) - MAPIMG.X(P.x)) * k, dy = (MAPIMG.Y(q.z) - MAPIMG.Y(P.z)) * k, x = W / 2 + dx * c + dy * s, y = cy - dx * s + dy * c; if (Math.hypot(x - W / 2, y - W / 2) < W / 2 - 12) station(g, x, y, 14);
  }
  return { mini, pins, land, names, signs, station, stationOf, make };
})();
