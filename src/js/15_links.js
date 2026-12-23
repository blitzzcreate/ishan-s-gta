// =====================================================================================
// The roads between the towns. Each is a line of its own, from the edge of one town's map to the edge of the other's: Central Way
// up over the hill and under I-405 to Redmond Way, and SR 520 from Redmond to Bellevue. A town that a road leads out of has the
// whole of it: to the car, the traffic and the police it is part of the town's streets (22_towncore.js, 70_traffic.js). Somewhere
// along it, where neither town can be seen, the town is changed for the other one and everything on the road moves over with the
// car (88_roads.js), so that nothing shows. What stands along the roads is in 88_roadside.js.
//   along a road: s meters from the end it begins at, d meters to the right of its middle line. Its own x and z begin where it does
//   LINKS.all        the roads themselves: at(s, d, o) a point of one, find(x, z, o) the nearest s and d to a point
//   LINKS.of(town)   the ones that lead out of a town, each with ox, oz: where in the town's own meters it begins; to: the town it leads to; goal: a point the
//                    way there goes over, just past the spot where the towns are changed
//   LINKS.here       the same for the town being played; LINKS.y(x, z): how high the road is there (0 in town)
//   LINKS.me         where the player's car is on one of them (null while it is in town): { q, s, d }
//   L.span(s)        how far out on either side the land of the road reaches (what stands on it is built with the road, not with a town); LINKS.kept(town, x, z): whether a point of a town lies on such land
// =====================================================================================
const LINKS = (() => {
  const DS = 2, CELL = 8, FAR = 150, sm = t => t * t * (3 - 2 * t);
  // the value that goes with s, from a list of [s, value, value...]: it glides from each to the next
  const glide = (L, s, j = 1) => { if (s <= L[0][0]) return L[0][j]; for (let i = 1; i < L.length; i++) if (s <= L[i][0]) { const a = L[i - 1], b = L[i]; return a[j] + (b[j] - a[j]) * sm((s - a[0]) / (b[0] - a[0])); } return L[L.length - 1][j]; };
  const ramp = (L, s) => { if (s <= L[0][0]) return L[0][1]; for (let i = 1; i < L.length; i++) if (s <= L[i][0]) { const a = L[i - 1], b = L[i]; return a[1] + (b[1] - a[1]) * (s - a[0]) / (b[0] - a[0]); } return L[L.length - 1][1]; };
  // ends: the town, the point where the road begins (the middle of the street, 15 m past the map), the street it carries on from, which end of that street, what it is by, if anything,
  //       and the spot the places of Grand Thief Auto VII are laid out from (86_city.js; it never changes, because saved games count on where those places are)
  // limit: where the player is told which town this is, coming into the first of them and into the second
  // head: [s, compass heading]; steep: [s, how steep], climbing where it is above 0 (what goes down is stretched so that both ends come out level with their towns)
  // wide: [s, from the middle to the left curb, to the right curb]; edge: the same to where a car is stopped: a rail or a wall; mid: [s, middle, half the width] of what stands between the two directions, from the first s to the last
  // lanes: the one the traffic keeps to each way, [s, d]; join: from where to where each of them runs, between the last street of the one town and the first of the other; ms: how fast the traffic goes (miles an hour); posted: [from s, the speed limit there]; names: [from s, the street's name there]; lamps: [from s, to s, how far apart, on which side: 0 both in turn, 2 the middle]; glow: other light on the road at night, as under a bridge: [s, d, how far it reaches along the road, and across];
  // cuts: [side (1 right, -1 left), s, half as wide as it is, 1: a street, 0: a driveway or a path], where something opens off the road: the curb is let down there and no rail runs across
  // swap: where one town is changed for the other; span: [s, how far the land on either side reaches that belongs to the road and not to a town]
  // views: { a town: [s, from which heading, to which] }: the way one looks out over the road's own land from near the swap. The two towns do not have the same hills there, so neither has any (34_outskirts.js)
  const DEF = [
    { id: 'hill', name: 'NE 85th St', len: 660, ends: [['kirkland', 371.0, 75.93, 'Central Way', 'east', '', 371.0, 76.0], ['redmond', -525.8, 6.96, 'Redmond Way', 'west', '', -525.8, 6.9]], limit: [150, 480],
      head: [[0, 71.87], [30, 71.87], [150, 95], [330, 50], [500, 67.69], [660, 67.69]], steep: [[0, 0], [52, 0.066], [160, 0.066], [200, 0.018], [262, 0.018], [288, 0.052], [322, 0.052], [388, -0.042], [408, -0.058], [540, -0.058], [612, -0.03], [628, -0.012], [642, 0], [660, 0]],
      wide: [[0, 3.75, 3.75], [40, 3.75, 3.75], [104, 8.7, 8.7], [660, 8.7, 8.7]], edge: [[0, 7.4, 7.4], [40, 6.4, 6.4], [104, 11.3, 11.3], [640, 11.3, 11.3], [660, 12.6, 12.6]], mid: null,
      lanes: [[1, [[0, 1.65], [44, 1.65], [104, 6.6], [660, 6.6]]], [-1, [[0, -1.65], [44, -1.65], [104, -6.6], [660, -6.6]]]], join: { 1: [20.4, 620.9], [-1]: [620.9, 20.4] }, ms: 35, posted: [[0, 25], [56, 35], [612, 30]], names: [[0, 'Central Way'], [150, 'NE 85th St'], [470, 'Redmond Way']], cuts: [[-1, 96, 2.6, 0], [-1, 122, 2.6, 0], [1, 132, 2.6, 0], [1, 154, 2.6, 0], [1, 172, 5, 1], [-1, 276, 5, 1], [-1, 326, 3.5, 0], [1, 356, 5, 1], [-1, 398, 5.5, 1], [1, 604, 2.75, 0], [-1, 609.4, 2.75, 0]], lamps: [[48, 190, 34, 0], [276, 640, 34, 0]], swap: 292, span: [[0, 8], [22, 9], [48, 28], [80, 40], [150, 110], [230, 120], [350, 120], [560, 104], [604, 40], [612, 14], [660, 13]],
      views: { kirkland: [296, 47, 60], redmond: [288, 236, 272] } },
    { id: 'sr520', name: 'SR 520', len: 700, ends: [['redmond', 408.7, -273.0, '166th Ave NE', 'south', 'Downtown Redmond Station', 408.7, -273.0], ['bellevue', 640.0, 75.0, 'NE 6th St', 'east', 'Bellevue Downtown Station', 640.0, 75.0]], limit: [196, 470],
      head: [[0, 180], [130, 180], [340, 244], [440, 244], [580, 272], [700, 272]], steep: [[0, 0], [96, 0], [132, 0.036], [190, 0.036], [235, 0.004], [330, 0.004], [370, -0.02], [440, -0.02], [500, 0], [630, 0], [662, -0.045], [694, -0.03], [700, 0]],
      wide: [[0, 3.75, 3.75], [114, 3.75, 3.75], [196, 11.5, 11.5], [600, 11.5, 11.5], [664, 9.6, 9.8], [700, 9.6, 9.8]], edge: [[0, 7.4, 7.4], [114, 7.4, 7.4], [196, 12.0, 12.0], [600, 12.0, 12.0], [664, 12.4, 12.6], [700, 12.4, 12.6]], mid: [[172, 0, 0.75], [600, 0, 0.75], [664, -1.5, 0.6], [690, -1.5, 0.55]],
      lanes: [[1, [[0, 1.65], [118, 1.65], [196, 7.35], [600, 7.35], [690, 7.7], [700, 7.7]]], [-1, [[0, -1.65], [118, -1.65], [196, -7.35], [600, -7.35], [664, -7.41], [700, -7.41]]]], join: { 1: [139.7, 692.8], [-1]: [657, 139.7] }, ms: 48, posted: [[0, 25], [214, 50], [624, 30]], names: [[0, '166th Ave NE'], [150, 'SR 520'], [600, 'NE 6th St']], cuts: [], lamps: [[30, 150, 34, 0], [208, 272, 50, 2], [330, 480, 50, 2], [512, 690, 52, 2]], glow: [[296, -8, 10, 12], [296, 8, 10, 12]], line: -233.2, swap: 318, span: [[0, 9], [100, 12], [190, 40], [330, 70], [480, 40], [560, 16], [700, 14]] }
  ];
  // land in a town that belongs to something out here, though no road out of the town goes over it: [x0, z0, x1, z1]. in Redmond what the train rides past (52_railway.js), and the piece of Bellevue's railway that is seen from SR 520 before the towns are exchanged (88_skyline.js); in Bellevue I-405, which runs in a cut east of downtown (88_side_sr520.js)
  // (a fifth number: the town's ground is cut out there: 30_ground.js), and beside it where the streets that cross it come up to their bridges
  const KEEP = { redmond: [[463, -372, 562, -282], [430, -512, 474, -430]], bellevue: [[722, -334, 800, 498, 1], [692, 266, 722, 302], [800, 264, 866, 302], [656, -138, 722, -97], [800, -140, 866, -97], [700, -340, 722, -312], [800, -352, 862, -326], [660, 482, 722, 522], [800, 480, 866, 516]] };
  // its lamps stand in the middle of it: [x, z, the heading of one of their two arms]
  const LIT = { bellevue: [-300, -244, -188, -62, -10, 116, 172, 228, 334, 390, 446].map(z => [761, z, 90]) };
  function make(q) {
    const N = Math.round(q.len / DS), S = N * DS, X = new Float64Array(N + 1), Z = new Float64Array(N + 1), H = new Float64Array(N + 1), K = new Float64Array(N + 1), Y = new Float64Array(N + 1), G = new Float64Array(N + 1);
    for (let i = 0; i <= N; i++) { H[i] = glide(q.head, i * DS) * D2R; if (i) for (let k = 0; k < 8; k++) { const h = glide(q.head, (i - 1 + (k + 0.5) / 8) * DS) * D2R; X[i] += Math.sin(h) * DS / 8; Z[i] += Math.cos(h) * DS / 8; } if (i) { X[i] += X[i - 1]; Z[i] += Z[i - 1]; } }
    for (let i = 0; i <= N; i++) K[i] = (H[Math.min(N, i + 1)] - H[Math.max(0, i - 1)]) / ((Math.min(N, i + 1) - Math.max(0, i - 1)) * DS);
    let up = 0, dn = 0; for (let i = 0; i < N * 8; i++) { const g = ramp(q.steep, (i + 0.5) * DS / 8) * DS / 8; if (g > 0) up += g; else dn -= g; }
    const st = s => { const g = ramp(q.steep, s); return g < 0 ? g * up / dn : g; }; for (let i = 0; i <= N; i++) { G[i] = st(i * DS); if (i) { let y = Y[i - 1]; for (let k = 0; k < 8; k++) y += st((i - 1 + (k + 0.5) / 8) * DS) * DS / 8; Y[i] = y; } }
    const col = (L, j) => { const a = new Float64Array(N + 1); for (let i = 0; i <= N; i++) a[i] = glide(L, i * DS, j); return a; }, WL = col(q.wide, 1), WR = col(q.wide, 2), EL = col(q.edge, 1), ER = col(q.edge, 2), m0 = q.mid ? q.mid[0][0] : 1e9, m1 = q.mid ? q.mid[q.mid.length - 1][0] : -1e9, MC = q.mid ? col(q.mid, 1) : null, MH = q.mid ? col(q.mid, 2) : null;
    // for each square within FAR meters of the line, the sample that is nearest to it
    let x0 = 1e9, x1 = -1e9, z0 = 1e9, z1 = -1e9; for (let i = 0; i <= N; i++) { x0 = Math.min(x0, X[i]); x1 = Math.max(x1, X[i]); z0 = Math.min(z0, Z[i]); z1 = Math.max(z1, Z[i]); } x0 -= FAR; z0 -= FAR; x1 += FAR; z1 += FAR;
    const gw = Math.ceil((x1 - x0) / CELL), gh = Math.ceil((z1 - z0) / CELL), near = new Int16Array(gw * gh).fill(-1); for (let k = 0; k < gh; k++) for (let i = 0; i < gw; i++) { const x = x0 + (i + 0.5) * CELL, z = z0 + (k + 0.5) * CELL; let b = FAR * FAR, bi = -1; for (let n = 0; n <= N; n += 4) { const u = X[n] - x, v = Z[n] - z, d = u * u + v * v; if (d < b) { b = d; bi = n; } } near[k * gw + i] = bi; }
    const ST = []; const mix = (A, s) => { const u = clamp(s / DS, 0, N), i = Math.min(N - 1, Math.floor(u)), t = u - i; return A[i] + (A[i + 1] - A[i]) * t; };
    const L = {
      id: q.id, name: q.name, S, N, DS, X, Z, H, K, Y, G, WL, WR, EL, ER, MC, MH, m0, m1, ends: q.ends, names: q.names, limit: q.limit, cuts: q.cuts, views: q.views || {}, line: q.line, swap: q.swap, ms: q.ms, join: q.join, glow: q.glow || [], box: [x0 + FAR, z0 + FAR, x1 - FAR, z1 - FAR],
      y: s => mix(Y, s), g: s => mix(G, s), h: s => mix(H, s), wl: s => mix(WL, s), wr: s => mix(WR, s), el: s => mix(EL, s), er: s => mix(ER, s), mc: s => mix(MC, s), mh: s => mix(MH, s), hasMid: s => s >= m0 && s <= m1, span: s => glide(q.span, s),
      // s, d -> o: x, z, the heading there (radians) and the height
      at(s, d, o = {}) { const u = clamp(s / DS, 0, N), i = Math.min(N - 1, Math.floor(u)), t = u - i, h = H[i] + (H[i + 1] - H[i]) * t, e = (s - clamp(s, 0, S)), f0 = Math.sin(h), f1 = Math.cos(h); o.x = X[i] + (X[i + 1] - X[i]) * t + f1 * d + f0 * e; o.z = Z[i] + (Z[i + 1] - Z[i]) * t - f0 * d + f1 * e; o.h = h; o.y = Y[i] + (Y[i + 1] - Y[i]) * t; return o; },
      // x, z -> o: s, d (null: farther off than anything of the road's). s runs past the ends, below 0 and above S
      find(x, z, o = {}) {
        const a = Math.floor((x - x0) / CELL), b = Math.floor((z - z0) / CELL); if (a < 0 || b < 0 || a >= gw || b >= gh) return null; const n = near[b * gw + a]; if (n < 0) return null; let s = n * DS, d = 0;
        for (let k = 0; k < 4; k++) { const u = clamp(s / DS, 0, N), i = Math.min(N - 1, Math.floor(u)), t = u - i, h = H[i] + (H[i + 1] - H[i]) * t, f0 = Math.sin(h), f1 = Math.cos(h), e = s - u * DS, dx = x - (X[i] + (X[i + 1] - X[i]) * t + f0 * e), dz = z - (Z[i] + (Z[i + 1] - Z[i]) * t + f1 * e); d = dx * f1 - dz * f0; const v = dx * f0 + dz * f1, c = 1 - (K[i] + (K[i + 1] - K[i]) * t) * d; s += v / Math.max(0.3, c); if (Math.abs(v) < 0.002) break; }
        o.s = s; o.d = d; return o;
      },
      nameAt(s) { return L.street(s).name; }, street(s) { let n = 0, p = 0; q.names.forEach((a, i) => { if (s >= a[0]) n = i; }); q.posted.forEach((a, i) => { if (s >= a[0]) p = i; }); const k = n * 8 + p; return ST[k] || (ST[k] = { name: q.names[n][1], ms: q.posted[p][1], hw: 'primary', link: L }); }, lane: dir => { const l = q.lanes.find(a => a[0] === dir)[1]; return s => glide(l, s); }
    };
    // the street lamps: s, d of the post, a: which way its arm reaches (1: to the right), warm: the color of its light. In the middle of the road they have two arms
    L.lamps = []; for (const [a, b, step, how] of q.lamps) for (let s = a, i = 0; s <= b; s += step, i++) { const warm = hashStr(q.id + s) < 0.72; if (how === 2) { const d = mix(MC, s); L.lamps.push({ s, d, a: 1, warm, two: true }, { s, d, a: -1, warm, two: true }); } else L.lamps.push(i % 2 ? { s, d: -mix(EL, s) - 0.45, a: 1, warm } : { s, d: mix(ER, s) + 0.45, a: -1, warm }); }
    // how far a point is inside the ground a car can be on, in meters: below 0 in a rail, a wall or what divides the road
    L.room = (s, d) => { let e = Math.min(d + mix(EL, s), mix(ER, s) - d); if (s >= m0 && s <= m1) e = Math.min(e, Math.max(Math.abs(d - mix(MC, s)) - mix(MH, s), m0 - s, s - m1)); return e; };
    L.paved = (s, d) => d > -mix(WL, s) && d < mix(WR, s) && !(s >= m0 && s <= m1 && Math.abs(d - mix(MC, s)) < mix(MH, s));
    return L;
  }
  const all = TEST.nogate ? [] : DEF.map(make), sets = {}, EDGEW = 1.25;
  function of(town) {
    if (sets[town]) return sets[town]; const l = sets[town] = [];
    for (const L of all) L.ends.forEach((e, k) => { if (e[0] !== town) return; const ox = k ? e[1] - L.X[L.N] : e[1], oz = k ? e[2] - L.Z[L.N] : e[2], g = L.at(k ? L.swap - 16 : L.swap + 16, L.lane(k ? -1 : 1)(L.swap)); l.push({ L, end: k, ox, oz, to: L.ends[1 - k][0], gx: e[1], gz: e[2], gh: k ? L.H[L.N] / D2R + 180 : L.H[0] / D2R, road: e[3], way: e[4], by: e[5], x: e[6], z: e[7], goal: { x: g.x + ox, z: g.z + oz }, box: [L.box[0] + ox - 16, L.box[1] + oz - 16, L.box[2] + ox + 16, L.box[3] + oz + 16] }); }); return l;
  }
  // how far out of town a point of a road is, for whoever comes from the town q is seen from; and where the way to the next town goes over into it
  const out = (q, s) => q.end ? q.L.S - s : s, mid = q => q.end ? q.L.S - q.L.swap : q.L.swap;
  // the road out of town that a point lies on (null: none), as far as the rail on either side of it -> { q: the road as this town has it, s, d }. One and the same thing is handed out each time
  const hit = { q: null, s: 0, d: 0 };
  function on(set, x, z, more = EDGEW) {
    for (const q of set) { const b = q.box; if (x < b[0] || x > b[2] || z < b[1] || z > b[3]) continue; const L = q.L; if (!L.find(x - q.ox, z - q.oz, hit) || hit.s < 0 || hit.s > L.S || hit.d < -L.el(hit.s) - more || hit.d > L.er(hit.s) + more) continue; hit.q = q; return hit; }
    return null;
  }
  const car = { q: null, s: 0, d: 0 };
  const U = {
    DS, all, of, on, out, mid, here: [], cur: null, me: null, use(town) { U.here = of(town); U.cur = town; U.me = null; },
    track(x, z) { const h = U.here.length ? on(U.here, x, z, 2) : null; if (h) { car.q = h.q; car.s = h.s; car.d = h.d; } return U.me = h ? car : null; },      // (each step of the player's car: 60_car.js)
    ride(x, z) { if (!U.me) return 0; const h = on(U.here, x, z, 45); return h ? h.q.L.y(h.s) : 0; },      // how high the road is under the player's car, and round it for the camera: past the rails too
    // how high the road is at a point of the town being played, and how steep it is along a heading (radians)
    y(x, z) { if (!U.here.length) return 0; const h = on(U.here, x, z, 6); return h ? h.q.L.y(h.s) : 0; },
    slope(x, z, h) { if (!U.here.length) return 0; const a = on(U.here, x, z, 6); return a ? a.q.L.g(a.s) * Math.cos(h - a.q.L.h(a.s)) : 0; },
    // where two towns are in the picture at once (88_skyline.js), the houses and woods around them are those of the one north of a line, and of the other south of it: its z in a town's meters (null: there is none)
    parted(town) { for (const q of of(town)) if (q.L.line !== undefined) return q.L.line + q.oz; return null; },
    // whether a point of a town lies within r meters of what is built along a road out of it (nothing of the town's own is put there)
    near(town, x, z, r) { for (const q of of(town)) { const b = q.box; if (x < b[0] - r || x > b[2] + r || z < b[1] - r || z > b[3] + r || !q.L.find(x - q.ox, z - q.oz, hit)) continue; if (hit.s > -2 && hit.s < q.L.S + 2 && Math.abs(hit.d) < r) return true; } return false; },
    // whether a point of a town lies on land that is not the town's: that of a road out of it, or of the freeway. The town puts nothing of its own there. r: nor within r meters of it
    kept(town, x, z, r = 0) {
      if (!all.length) return false; for (const b of KEEP[town] || []) if (x > b[0] - r && x < b[2] + r && z > b[1] - r && z < b[3] + r) return true;
      for (const q of of(town)) { const b = q.box, m = 100 + r; if (x < b[0] - m || x > b[2] + m || z < b[1] - m || z > b[3] + m || !q.L.find(x - q.ox, z - q.oz, hit)) continue; if (hit.s > -2 && hit.s < q.L.S + 2 && Math.abs(hit.d) < q.L.span(hit.s) + r) return true; }
      return false;
    },
    keep: town => all.length ? KEEP[town] || [] : [],      // (of these, the pieces that no road goes over)
    lit: town => all.length ? LIT[town] || [] : [],      // street lamps on such land (24_light.js puts their light on the ground)
    byId: id => all.find(l => l.id === id)
  };
  return U;
})();
// The trail that crosses Redmond Way at the foot of the hill: its middle to the north and to the south, from the edge of the road on, in the meters of Redmond; down: how long its ramp up to the road is; end: so far on it is lost in the woods (29_ends.js, 88_ends.js)
const TRAIL = [{ P: [[-577.315, -0.989], [-577.91, 2.27], [-577.32, 9.6]], side: -1, down: 10.8 }, { P: [[-572.84, -25.53], [-571.51, -32.81], [-572.57, -41.39], [-576.4, -52.96], [-588.85, -81.49]], side: 1, down: 17, end: 47 }];
