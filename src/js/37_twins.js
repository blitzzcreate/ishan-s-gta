// =====================================================================================
// True copies. Some places are not only like the real one of their name but built after photographs of it, inside and out (tools/rooms/rooms/x_*.py). Such a copy brings its whole house front along: wall, piers, windows, sign and
// roof edge, and it stands where the real one does. ROOM_OWN (read out of the packs by tools/build.py) says in which building, and which stretches of its walls are the copy's own. There the town builds nothing of its own
// (40_buildings.js); what stands there instead is put up by 87_twin.js, and the room behind it by 87_inside.js.
//   TWINS.of(town)   -> [{ kind: 'x_zoka', name, b: the building, cut: [[wall, from, to, how high], ...] }, ...]: wall: which side of its outline (from point i to i + 1); from, to: along it from its left end as seen from the street (m);
//                       how high: from the ground (99: up to the roof)
// =====================================================================================
const TWINS = (() => {
  const known = {}, on = !TEST.nogate && !TEST.noinside && !!renderer.capabilities.isWebGL2;      // (where no rooms can be drawn, the town keeps its own walls)
  function of(town) {
    if (known[town]) return known[town]; const D = TOWN_DATA[town], L = known[town] = []; if (!on || !D) return L; const ids = new Set(D.buildings.map(b => String(b.id)));
    for (const p of D.pois) { const l = LIKENESS.of(town, p), k = l && l.room, f = k && ROOM_OWN[k] && ROOM_OWN[k].front; if (f && f.own && f.at && f.cuts && ids.has(String(f.at.b)) && !L.some(q => q.kind === k)) L.push({ kind: k, name: p.name, b: String(f.at.b), at: f.at, cut: f.cuts }); }
    return L;
  }
  return { of };
})();
