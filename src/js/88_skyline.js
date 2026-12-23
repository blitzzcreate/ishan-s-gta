// =====================================================================================
// Redmond and Bellevue at once. The towns are exchanged in the middle of the woods along SR 520 (88_roads.js), but from there the road already runs straight at the
// freeway, and over its bridge, between the last trees, the towers can be seen; and behind the player, over the noise wall, some of Redmond. So on the stretch in the
// middle both are drawn: the one that is being played as always, and the other one from afar, at the place where it is going to be: its buildings, trees and lamps, the
// railway, the hills behind it. Not its ground, because that is as flat as the other's and from so low nobody can tell, and of what moves only the train. Of the woods
// and hills around them each keeps the half on its own side, and on the other side the ground is drawn as the other town has it. So the exchange itself changes nothing that is in sight.
// Where the stretch begins and ends (FROM, TO) the other town comes and goes while nothing of it shows.
//   FARTOWN.id               the town that is drawn from afar, or null
//   VEIL.add(k, plants, crests)   a road's woods and banks, which hide what lies behind them: k as ROADSIDE.part hands it out; plants as FLORA.plant takes them; crests: lines along the banks, [[x, y, z] or null, ...] each
// =====================================================================================
// What cannot be seen of a town for the trees is not drawn (10_core.js: Squares.veil). Round the camera the view is parted into a degree each way, and each of these upward into steps. Every tree near by
// covers some of that, about as wide as its crown; where the crowns stand DEEP deep, or a bank is in the way, nothing shows through. What lies farther off than all of these trees, and in no direction reaches above where the view is closed, is hidden.
const VEIL = (() => {
  const NA = 360, NE = 24, E0 = -0.05, DE = 0.025, DEEP = 3, REACH = 160, DA = 2 * Math.PI / NA, dep = new Float32Array(NA * NE), shut = new Uint8Array(NA), roads = []; let cx = 1e9, cy = 0, cz = 0, on = false, deep = 0;      // E0, DE: slopes (height by distance)
  function add(k, list, crests = []) {
    const T = [], B = [1e9, 1e9, -1e9, -1e9], P = [];
    for (const { k: q, m: { elements: e } } of list) {      // -> where it stands, how far its crown reaches to the side, its height, the middle of the crown and half of its height as parts of that (or 0: it tapers to a point)
      const W = Math.hypot(e[0], e[1], e[2]), H = Math.hypot(e[4], e[5], e[6]), c = q.crown; if (q.lod || H < 0.9) continue; T.push(e[12], e[13], e[14], ...(q.size > 2 ? [1.05 * W, 1.1 * H, 0.5, 9] : c.x < 0.45 ? [c.y * 1.13 * W, H, 0, 0] : [c.y * 0.86 * W, H, c.x, c.z])); B[0] = Math.min(B[0], e[12]); B[1] = Math.min(B[1], e[14]); B[2] = Math.max(B[2], e[12]); B[3] = Math.max(B[3], e[14]);
    }
    for (const l of crests) for (let i = 1; i < l.length; i++) if (l[i - 1] && l[i]) P.push(...l[i - 1], ...l[i]); roads.push({ k, B, T: new Float32Array(T), P: new Float32Array(P) });
  }
  const cover = (i, j) => { while (shut[i] < NE && dep[i * NE + shut[i]] >= DEEP) shut[i]++; };
  function look(cam) {            // -> whether anything is closed from where the camera is
    const p = cam.position; if (Math.abs(p.x - cx) + Math.abs(p.y - cy) + Math.abs(p.z - cz) < 1.2) return on; cx = p.x; cy = p.y; cz = p.z; on = false; deep = 0; dep.fill(0); shut.fill(0);
    for (const { k, B, T, P } of roads) {
      const g = k.G, x = g.position.x - cx, z = cz - g.position.z; if (!g.visible || !g.parent.visible || x < B[0] - 60 || x > B[2] + 60 || z < B[1] - 60 || z > B[3] + 60) continue;      // (the camera in the road's own meters)
      for (let i = 0; i < P.length; i += 6) { const ax = P[i] - x, az = P[i + 2] - z, bx = P[i + 3] - x, bz = P[i + 5] - z, da = Math.hypot(ax, az), db = Math.hypot(bx, bz); if (da > REACH || db > REACH) continue; const n = Math.min(NE, Math.floor((Math.min((P[i + 1] - cy) / da, (P[i + 4] - cy) / db) - E0) / DE)); if (n < 1) continue; let a = Math.atan2(ax, az) / DA + NA, b = Math.atan2(bx, bz) / DA + NA; if (a - b > NA / 2) b += NA; if (b - a > NA / 2) a += NA; for (let c = Math.ceil(Math.min(a, b)); c <= Math.max(a, b); c++) { const q = c % NA; for (let j = shut[q]; j < n; j++) dep[q * NE + j] = DEEP; cover(q); } }
      for (let far = 0; far < 2; far++) for (let i = 0; i < T.length; i += 7) {      // (the near ones first: behind them hardly any of the others still count)
        const dx = T[i] - x, dz = T[i + 2] - z, d2 = dx * dx + dz * dz; if (d2 < 12 || d2 > REACH * REACH || (d2 > 2000) !== !!far) continue; const d = Math.sqrt(d2), y0 = T[i + 1], R = T[i + 3], H = T[i + 4], cm = T[i + 5], ch = T[i + 6], j1 = Math.min(NE - 1, Math.floor(((y0 + H - cy) / d - E0) / DE)); if (j1 < 0) continue;
        const a = Math.atan2(dx, dz) / DA + NA, w = Math.asin(Math.min(1, R / d)) / DA, i0 = Math.floor(a - w), i1 = Math.floor(a + w); let need = false; for (let c = i0; c <= i1 && !need; c++) need = shut[c % NA] <= j1; if (!need) continue;
        for (let j = Math.max(0, Math.floor(((y0 - cy) / d - E0) / DE)); j <= j1; j++) { const t = (cy + (E0 + (j + 0.5) * DE) * d - y0) / H, u = ch ? 1 - ((t - cm) / ch) ** 2 : t > 0.06 && t < 1 ? (1 - 0.95 * t) ** 2 : 0; if (u <= 0 || t < 0) continue; const v = Math.sqrt(Math.min(1, u)) * w, lo = a - v, hi = a + v; for (let c = Math.floor(lo); c < hi; c++) dep[(c % NA) * NE + j] += Math.min(hi, c + 1) - Math.max(lo, c); }
        for (let c = i0; c <= i1; c++) cover(c % NA);
      }
    }
    deep = 0; for (let i = 0; i < NA; i++) { if (shut[i]) on = true; if (shut[i] >= 6) deep++; } return on;
  }
  function hides(x, z, r, top) {
    const dx = cx - x, dz = z - cz, d = Math.hypot(dx, dz); if (d - r < REACH) return false; const n = Math.ceil(((top - cy) / (top > cy ? d - r : d + r) - E0) / DE), a = Math.atan2(dx, dz) / DA + NA, w = Math.asin(r / d) / DA;
    if (n > NE) return false; for (let c = Math.floor(a - w); c <= a + w; c++) { const q = shut[c % NA]; if (!q || q < n) return false; } return true;
  }
  return Squares.veil = { add, look, hides, get deep() { return deep > 0.8 * NA; }, get closed() { return deep / NA; } };
})();

const FARTOWN = (() => {
  const L = LINKS.byId('sr520'), FROM = 196, TO = 372; if (!L) return { id: null, set() { } };      // FROM: in Redmond, TO: in Bellevue (meters along the road)
  const Qb = LINKS.of('bellevue').find(q => q.L === L), Qr = LINKS.of('redmond').find(q => q.L === L), dx = Qr.ox - Qb.ox, dz = Qr.oz - Qb.oz;      // from Bellevue's meters to Redmond's
  const LINE = LINKS.parted('bellevue');      // (what lies south of this z is Bellevue's; north of it, Redmond's)
  let far = null, back = [], all = null;      // back: what was hidden of it; all: the group of the roads (88_roadside.js): what is in it goes out of sight with them, in the garage and at the race
  function set(id) {
    if (id === far) return; const B = TOWNS.bellevue, R = TOWNS.redmond; if (id && (!B || !R || TOWN.id === id)) return;
    if (far) { const T = TOWNS[far], w = T.world; for (const m of back) m.visible = true; scene.add(w); w.position.set(0, 0, 0); w.visible = TOWN === T; }
    far = id; if (id) { const T = TOWNS[id], w = T.world, k = T === B ? 1 : -1; back = T.x.GROUNDS.filter(m => m.visible); for (const m of back) m.visible = false; all.add(w); w.position.set(-dx * k, 0, dz * k); w.visible = true; T.x.cullFar(camera, T === B ? PAST : null); }
    B.x.RAIL.north = id === 'bellevue' ? NORTH : 1e9;
    B.x.OUTER.half(id ? -1 : 0, LINE); R.x.OUTER.half(id ? 1 : 0, LINE + dz); B.x.OUTER.beyond(id ? 1 : 0, LINE, R.x.OUTER, dx, dz); R.x.OUTER.beyond(id ? -1 : 0, LINE + dz, B.x.OUTER, -dx, -dz);
  }
  // From high up (the camera that looks straight down) the woods hide nothing. Then the other town is there from HIGH[0] on (in Redmond) and as far as HIGH[1] (in Bellevue): when it comes and goes the picture does not reach to anything of it.
  // Bellevue's railway runs on beside the road, by Bellevue's map right through Redmond. From Redmond it is drawn no farther north than NORTH (Bellevue's z), where it goes in under a thick stand of trees (88_side_sr520.js)
  const HIGH = [104, 640], NORTH = 262, PAST = q => q.z > NORTH && q.x > 900;
  const want = () => { const m = LINKS.me, up = camera.position.y > 60; return m && m.q === Qr && m.s > (up ? HIGH[0] : FROM) ? 'bellevue' : m && m.q === Qb && m.s < (up ? HIGH[1] : TO) ? 'redmond' : null; };
  ROADSIDE.part('sr520', k => { all = k.G.parent; k.tick((dt, t) => { set(want()); if (far) { const X = TOWNS[far].x; X.updateRail(dt, t); X.cullFar(camera, far === 'bellevue' ? PAST : null); } }); });
  TOWN_HOOKS.push((t, was, over) => set(over && over.q.L === L ? was.id : null));
  return { get id() { return far; }, set, FROM, TO };
})();
