// ----------------------------------------------------------------------------- this town's map picture, street lookup and stop lines (used by the HUD, the maps and the guidance)
const MAPIMG = (() => {
  const pad = 90, s = 2, x0 = D.bbox[0] - pad, z1 = D.bbox[3] + pad, w = Math.ceil((D.bbox[2] - D.bbox[0] + 2 * pad) * s), h = Math.ceil((D.bbox[3] - D.bbox[1] + 2 * pad) * s);
  const c = mkCanvas(w, h), g = c.getContext('2d'), X = x => (x - x0) * s, Y = z => (z1 - z) * s;
  const fill = (polys, colr) => { g.fillStyle = colr; for (const rings of polys || []) { g.beginPath(); for (const r of rings) { for (let i = 0; i < r.length; i += 2) i ? g.lineTo(X(r[i]), Y(r[i + 1])) : g.moveTo(X(r[i]), Y(r[i + 1])); g.closePath(); } g.fill('evenodd'); } };
  g.fillStyle = '#dde2d3'; g.fillRect(0, 0, w, h); fill(D.lake, '#8ec0e2');
  for (const k of ['park', 'lawn', 'median']) fill(D.surf[k], '#b9d8a4'); fill(D.surf.sand, '#efe2b8'); for (const k of ['pave', 'walk', 'paverwalk', 'brick', 'curb', 'island']) fill(D.surf[k], '#ece9e0');
  fill(D.road.lot, '#cdd1d6'); for (const k of ['asphalt', 'gutter', 'paver']) fill(D.road[k], '#ffffff');
  const shape = (P, colr) => { g.fillStyle = g.strokeStyle = colr; g.lineWidth = 1; g.beginPath(); P.forEach((p, i) => i ? g.lineTo(X(p[0]), Y(p[1])) : g.moveTo(X(p[0]), Y(p[1]))); g.closePath(); g.fill(); g.stroke(); };
  for (const H of ENDS.holes) shape(H, '#dde2d3'); for (const f of ENDS.fills) shape(f.P, f.kind === 'walk' || f.kind === 'curb' ? '#ece9e0' : '#dde2d3');      // (where a road out of town begins, the ground is not what the map says: 29_ends.js)
  if (D.rail) {     // the railway: its station halls, the platform, and each track as a ticked line
    const R = D.rail, path = q => { g.beginPath(); for (let i = 0; i < q.length; i += 2) i ? g.lineTo(X(q[i]), Y(q[i + 1])) : g.moveTo(X(q[i]), Y(q[i + 1])); };
    g.fillStyle = '#d3e3ea'; g.strokeStyle = '#9db3bd'; g.lineWidth = 1; for (const hl of R.halls) { path(hl); g.closePath(); g.fill(); g.stroke(); }
    g.lineJoin = 'round'; for (const t of R.tracks) { path(t); g.strokeStyle = '#7d8590'; g.lineWidth = 5; g.setLineDash([]); g.stroke(); g.strokeStyle = '#f4f5f6'; g.lineWidth = 2.2; g.setLineDash([9, 9]); g.stroke(); } g.setLineDash([]);
    g.fillStyle = '#86b9df'; g.strokeStyle = '#3f86b8'; g.lineWidth = 1.5; path(R.platform); g.closePath(); g.fill(); g.stroke();
  }
  g.fillStyle = '#c8b8a4'; g.strokeStyle = '#a39280'; g.lineWidth = 1; for (const b of BLD) { g.beginPath(); b.P.forEach((p, i) => i ? g.lineTo(X(p[0]), Y(p[1])) : g.moveTo(X(p[0]), Y(p[1]))); g.closePath(); g.fill(); g.stroke(); }
  // toward its rim, past the edge of the town, the picture goes over into open land (the lake does not)
  g.beginPath(); g.rect(0, 0, w, h); for (const rings of D.lake || []) for (const r of rings) { for (let i = 0; i < r.length; i += 2) i ? g.lineTo(X(r[i]), Y(r[i + 1])) : g.moveTo(X(r[i]), Y(r[i + 1])); g.closePath(); } g.clip('evenodd');
  const f = (pad - 36) * s; for (const [a, b, u, v] of [[0, 0, f, 0], [w, 0, w - f, 0], [0, 0, 0, f], [0, h, 0, h - f]]) { const q = g.createLinearGradient(a, b, u, v); q.addColorStop(0, 'rgba(221,226,211,1)'); q.addColorStop(1, 'rgba(221,226,211,0)'); g.fillStyle = q; g.fillRect(0, 0, w, h); }
  return { c, s, X, Y, x0, z1 };
})();
const ROADS = D.roads.map(r => { const P_ = pairs(r.pts); let x0 = 1e9, x1 = -1e9, z0 = 1e9, z1 = -1e9; for (const p of P_) { x0 = Math.min(x0, p[0]); x1 = Math.max(x1, p[0]); z0 = Math.min(z0, p[1]); z1 = Math.max(z1, p[1]); } return Object.assign({ P: P_, x0: x0 - 8, x1: x1 + 8, z0: z0 - 8, z1: z1 + 8 }, r); });
function roadAtPoint(x, z) {      // the street under a point -> { r: the street (of the map data, or one of the roads out of town), h: which way it runs there }, or null
  const l = LK.length ? LINKS.on(LK, x, z, 0) : null; if (l && LINKS.out(l.q, l.s) > 12) {      // (where something stands between the two directions, each side is a one-way street)
    const L = l.q.L, r = L.street(l.s), two = L.hasMid(l.s), h = L.h(l.s) / D2R + (two && l.d < L.mc(l.s) ? 180 : 0); return { r: two ? r.half || (r.half = Object.assign({}, r, { oneway: true })) : r, h: (h % 360 + 360) % 360 };
  }
  let best = null, bd = 1e9;
  for (const r of ROADS) {
    if (x < r.x0 || x > r.x1 || z < r.z0 || z > r.z1) continue;
    for (let i = 0; i + 1 < r.P.length; i++) { const a = r.P[i], b = r.P[i + 1], dx = b[0] - a[0], dz = b[1] - a[1], L2 = dx * dx + dz * dz || 1, t = clamp(((x - a[0]) * dx + (z - a[1]) * dz) / L2, 0, 1), d = Math.hypot(x - a[0] - dx * t, z - a[1] - dz * t) - (r.hw === 'service' ? 0 : 1.2); if (d < bd && d < r.half + 1.0) { bd = d; best = { r, h: hdgOf(a, b) }; } }
  }
  return best;
}
const STOPS = D.stoplines.map((s, i) => Object.assign({ i, done: false, stopped: false }, s)).filter(s => !TAKEN(s.x, s.z));      // (not those of a street that now runs on as a road to the next town)
LMAP.bake();   // everything that throws light or shade on the ground stands by now
