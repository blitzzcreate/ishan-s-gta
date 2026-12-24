// =====================================================================================
// True copies. Some places are not only like the real one of their name but built after photographs of it, inside and out (tools/rooms/rooms/x_*.py). Such a copy brings its whole house front along: wall, piers, windows, sign and
// roof edge, and it stands where the real one does. ROOM_OWN (read out of the packs by tools/build.py) says in which building, and which stretches of its walls are the copy's own. There the town builds nothing of its own
// (40_buildings.js); what stands there instead is put up by 87_twin.js, and the room behind it by 87_inside.js.
//   TWINS.of(town)   -> [{ kind: 'x_zoka', name, b: the building, cut: [[wall, from, to, how high], ...] }, ...]: wall: which side of its outline (from point i to i + 1); from, to: along it from its left end as seen from the street (m);
//                       how high: from the ground (99: up to the roof)
//   TWINS.lit(o)     -> [[a, b], ...]: the sides of the copy in the opening o (37_places.js) that have windows, each from its left end to its right as seen from outside, in the town: there light falls out on the sidewalk
// =====================================================================================
// The shops of the mall all have their names at its corners on the map, so as long as nobody can go into it (37_mall.js) two copies are told here where they stand (front.at and front.cuts, as the packs of the others have them): on stretches of its wall where nobody else's name hangs
if (typeof MALL_DATA === 'undefined' || !MALL_DATA || TEST.noinside) { const SPOT = { x_levis: { b: '29234887', wall: 46, s: 11.3, x0: -4.56, x1: 4.56, top: 3.56 }, x_freepeople: { b: '29234887', wall: 27, s: 6.25, x0: -6.14, x1: 6.14, top: 4.4 } }; for (const k in SPOT) { const f = ROOM_OWN[k] && ROOM_OWN[k].front, q = SPOT[k]; if (f && !f.at) { f.at = { b: q.b, wall: q.wall, s: q.s }; f.cuts = [[q.wall, q.s + q.x0, q.s + q.x1, q.top]]; } } }
const TWINS = (() => {
  const known = {}, on = !TEST.nogate && !TEST.noinside && !!renderer.capabilities.isWebGL2;      // (where no rooms can be drawn, the town keeps its own walls)
  function of(town) {
    if (known[town]) return known[town]; const D = TOWN_DATA[town], L = known[town] = []; if (!on || !D) return L; const ids = new Set(D.buildings.map(b => String(b.id)));
    for (const p of D.pois) { const l = LIKENESS.of(town, p), k = l && l.room, f = k && ROOM_OWN[k] && ROOM_OWN[k].front; if (f && f.own && f.at && f.cuts && ids.has(String(f.at.b)) && !L.some(q => q.kind === k)) L.push({ kind: k, name: p.name, b: String(f.at.b), at: f.at, cut: f.cuts }); }
    return L;
  }
  function lit(o) {
    const R = o.room, T = R.front.wall || 0.24, h = o.h * D2R, s = Math.sin(h), c = Math.cos(h), at = (x, y) => [o.x - c * x - s * (y + T), o.z + s * x - c * (y + T)], S = []; for (const q of R.panes || []) {
      if (!q.a || q.z1 < 1.2) continue; let x = q.b[0] - q.a[0], y = q.b[1] - q.a[1]; const l = Math.hypot(x, y); if (l < 0.2) continue; x /= l; y /= l; if ((q.a[0] + q.b[0]) / 2 * y - ((q.a[1] + q.b[1]) / 2 - R.d / 2) * x < 0) { x = -x; y = -y; }
      const f = p => p[0] * x + p[1] * y, off = q.a[0] * y - q.a[1] * x, u = [f(q.a), f(q.b)].sort((a, b) => a - b), k = S.find(k => k.x * x + k.y * y > 0.99 && Math.abs(k.off - off) < 0.6); if (k) { k.u[0] = Math.min(k.u[0], u[0]); k.u[1] = Math.max(k.u[1], u[1]); } else S.push({ x, y, off, u }); }
    return S.map(k => k.u.map(u => at(k.x * u + k.y * k.off, k.y * u - k.x * k.off)));
  }
  return { of, lit };
})();
