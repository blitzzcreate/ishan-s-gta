// ----------------------------------------------------------------------------- this town's map picture, street lookup and stop lines (used by the HUD, the maps and the guidance)
const MAPIMG = (() => {
  const pad = 90, s = 2, x0 = D.bbox[0] - pad, z1 = D.bbox[3] + pad, w = Math.ceil((D.bbox[2] - D.bbox[0] + 2 * pad) * s), h = Math.ceil((D.bbox[3] - D.bbox[1] + 2 * pad) * s);
  const c = mkCanvas(w, h), g = c.getContext('2d'), X = x => (x - x0) * s, Y = z => (z1 - z) * s;
  const fill = (polys, colr) => { g.fillStyle = colr; for (const rings of polys || []) { g.beginPath(); for (const r of rings) { for (let i = 0; i < r.length; i += 2) i ? g.lineTo(X(r[i]), Y(r[i + 1])) : g.moveTo(X(r[i]), Y(r[i + 1])); g.closePath(); } g.fill('evenodd'); } };
  g.fillStyle = '#dde2d3'; g.fillRect(0, 0, w, h); fill(D.lake, '#8ec0e2');
  for (const k of ['park', 'lawn', 'median']) fill(D.surf[k], '#b9d8a4'); fill(D.surf.sand, '#efe2b8'); for (const k of ['pave', 'walk', 'paverwalk', 'curb', 'island']) fill(D.surf[k], '#ece9e0');
  fill(D.road.lot, '#cdd1d6'); for (const k of ['asphalt', 'gutter', 'paver']) fill(D.road[k], '#ffffff');
  if (D.rail) {     // the railway: its station halls, the platform, and each track as a ticked line
    const R = D.rail, path = q => { g.beginPath(); for (let i = 0; i < q.length; i += 2) i ? g.lineTo(X(q[i]), Y(q[i + 1])) : g.moveTo(X(q[i]), Y(q[i + 1])); };
    g.fillStyle = '#d3e3ea'; g.strokeStyle = '#9db3bd'; g.lineWidth = 1; for (const hl of R.halls) { path(hl); g.closePath(); g.fill(); g.stroke(); }
    g.lineJoin = 'round'; for (const t of R.tracks) { path(t); g.strokeStyle = '#7d8590'; g.lineWidth = 5; g.setLineDash([]); g.stroke(); g.strokeStyle = '#f4f5f6'; g.lineWidth = 2.2; g.setLineDash([9, 9]); g.stroke(); } g.setLineDash([]);
    g.fillStyle = '#b9a6e0'; g.strokeStyle = '#7d68b3'; g.lineWidth = 1.5; path(R.platform); g.closePath(); g.fill(); g.stroke();
  }
  g.fillStyle = '#c8b8a4'; g.strokeStyle = '#a39280'; g.lineWidth = 1; for (const b of BLD) { g.beginPath(); b.P.forEach((p, i) => i ? g.lineTo(X(p[0]), Y(p[1])) : g.moveTo(X(p[0]), Y(p[1]))); g.closePath(); g.fill(); g.stroke(); }
  return { c, s, X, Y };
})();
const ROADS = D.roads.map(r => { const P_ = pairs(r.pts); let x0 = 1e9, x1 = -1e9, z0 = 1e9, z1 = -1e9; for (const p of P_) { x0 = Math.min(x0, p[0]); x1 = Math.max(x1, p[0]); z0 = Math.min(z0, p[1]); z1 = Math.max(z1, p[1]); } return Object.assign({ P: P_, x0: x0 - 8, x1: x1 + 8, z0: z0 - 8, z1: z1 + 8 }, r); });
function roadAtPoint(x, z) {
  let best = null, bd = 1e9;
  for (const r of ROADS) {
    if (x < r.x0 || x > r.x1 || z < r.z0 || z > r.z1) continue;
    for (let i = 0; i + 1 < r.P.length; i++) { const a = r.P[i], b = r.P[i + 1], dx = b[0] - a[0], dz = b[1] - a[1], L2 = dx * dx + dz * dz || 1, t = clamp(((x - a[0]) * dx + (z - a[1]) * dz) / L2, 0, 1), d = Math.hypot(x - a[0] - dx * t, z - a[1] - dz * t) - (r.hw === 'service' ? 0 : 1.2); if (d < bd && d < r.half + 1.0) { bd = d; best = { r, h: hdgOf(a, b) }; } }
  }
  return best;
}
const STOPS = D.stoplines.map((s, i) => Object.assign({ i, done: false, stopped: false }, s));
