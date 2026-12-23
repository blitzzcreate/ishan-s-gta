// =====================================================================================
// Interstate 405 east of downtown Bellevue: ten lanes in a cut, streets that cross it on bridges, what holds up the bridge of SR 520 (the road on it
// is in 88_roadside.js), signs, lamps and traffic. The light railway passes over it too, so it is looked down on from the train. It lies on land that
// Bellevue leaves to it (15_links.js: KEEP) and is there only while Bellevue is. Beyond the last bridge at either end it goes on for a while under the
// town's flat ground, where nobody sees it but through the opening of that bridge. All of it is for show: no car can get here.
//   Everything is told in Bellevue's own meters (at() makes the road's of them, in which the shapes are built). z: how far north; u: how far from the
//   middle of the freeway, on its west (g: -1) or its east side (1)
// =====================================================================================
(() => {
  if (!SR520) return; const { L, BV, CUT, sm, row, land, EDGE, WIDE, Field, kit, done, face, panels, CONC, PALE, STEEL } = SR520, K = ROADKIT, ON = [-1, 1];
  const [X0, Z0, X1, Z1] = CUT, CX = (X0 + X1) / 2, HALF = (X1 - X0) / 2, at = (x, y, z) => [x - BV.ox, y, z - BV.oz];
  const floor = z => row([[-900, -5.6], [Z0, -5.6], [-116, -5.5], [-10, -4.85], [45, -4.7], [92, -4.7], [150, -4.9], [283, -5.6], [Z1, -5.6], [900, -5.6]], z)[1];
  const mid = z => CX - Math.pow(Math.max(0, Z0 - 8 - z), 2) / 1800 + Math.pow(Math.max(0, z - Z1 - 8), 2) / 1800;      // (out of sight at its ends it bends away)
  const LINE = [], ZL = []; for (let z = Z0 - 280; z <= Z1 + 280; z += 8) { ZL.push(z); LINE.push(at(mid(z), floor(z), z)); }
  const W = K.way(LINE), sOf = z => { const u = clamp((z - ZL[0]) / 8, 0, ZL.length - 1.001), i = Math.floor(u); return W.S[i] + (W.S[i + 1] - W.S[i]) * (u - i); };

  // ----------------------------------------------------------------------------- the land: a ditch beside the shoulder, the slope, a strip along its top. Where SR 520 comes to the cut on a bank of its own, that goes over into the slope
  const o520 = {}; function bank(g, z) { if (z < 30 || z > 115) return -99; const o = L.find(CX + g * HALF - BV.ox, z - BV.oz, o520); if (!o) return -99; const sd = o.d < 0 ? -1 : 1, e = Math.abs(o.d) - EDGE(o.s, sd); return e > WIDE(o.s, sd) + 0.7 ? -99 : e < 0 ? L.y(o.s) - 0.5 : land(o.s, sd, e); }
  function lie(g, u, z, b = bank(g, z)) {
    const f = floor(z), t = clamp((u - 26.4) / 11, 0, 1); let y = u < 24.2 ? f - 0.08 : u < 26.4 ? f - 0.06 - 0.20 * sm(24.2, 25.3, u) + 0.12 * sm(25.4, 26.4, u) : f - 0.14 + (0.26 - f) * (0.35 * t * t * (3 - 2 * t) + 0.65 * t);
    y += (TX.at((CX + g * u) * 0.041, z * 0.041, 0) - 0.5) * 1.3 * Math.sin(Math.PI * t); if (u > 37.4) y = Math.max(y, 0.12) + (CURB - 0.12) * sm(37.4, HALF, u); y = Math.max(y, b - (HALF - u) / 1.55); return z < Z0 - 0.01 || z > Z1 + 0.01 ? Math.min(y, -0.4) : y;
  }
  const shade = (g, u, z) => sm(27.5, 30, u) * sm(0.50, 0.60, TX.at((CX + g * u) * 0.0135 + 0.4, z * 0.0135, 0)) * (1 - sm(75, 45, Math.abs(z - 62)));      // (how much of it lies under trees)
  function slopes() {
    const laid = [LAID520, ...STREETS.map(o => o.laid(CX - 37.7)), ...STREETS.map(o => o.laid(CX + 37.7))].map((q, i) => [...q, i ? i > STREETS.length ? 1 : -1 : 0]);      // (under the paving beneath the bridges it lies a little lower, so that nothing of it comes through)
    const F = new Field(), Z = []; for (let z = Z0 - 280; z < Z1 + 280;) { Z.push(z); const n = z + (z >= 34 && z < 108 || laid.some(q => z > q[0] - 4 && z < q[1] + 4) ? 2 : z > Z0 - 12 && z < Z1 + 12 ? 5 : 16); z = z < Z0 && n > Z0 ? Z0 : z < Z1 && n > Z1 ? Z1 : n; }
    for (const g of ON) F.add(Z.map(z => { const b = bank(g, z); return [22.8, 24.2, 25.3, 26.4, 27.6, 29.2, 31, 33, 35, 36.4, 37.4, HALF].map(u => { const low = u > 26.6 && u < 37.2 && laid.some(q => (!q[2] || q[2] === g) && z > q[0] + 0.3 && z < q[1] - 0.3) ? 0.42 : 0, p = at(mid(z) + g * u, lie(g, u, z, b) - low, z); return [...p, shade(g, u, z), sm(26.1, 25.0, u), 0.7]; }); })); return F;
  }

  // ----------------------------------------------------------------------------- the freeway itself
  function roadway(G, k4) {
    const Q = [4.2, 7.8, 11.4, 15.0, 18.6]; for (const g of ON) { const w = (a, b) => g > 0 ? { left: -a, right: b } : { left: b, right: -a }; K.band(G, LINE, Object.assign(w(2.3, 20.6), { surf: 'concrete', slab: [4.57, 3.6, 2.4 * g], wear: Q.map(d => d * g) })); K.band(G, LINE, Object.assign(w(20.55, 23.7), { surf: 'asphalt', lift: -0.012 })); }
    K.band(G, LINE, { left: 2.35, right: 2.35, surf: 'asphalt', lift: -0.012 }); const TW = new K.Tape(), TY = new K.Tape(), up = 0.014;
    for (const g of ON) {
      TY.add(LINE, 2.45 * g, 0.15, { lift: up }); TW.add(LINE, 20.35 * g, 0.15, { lift: up }); for (const d of [9.44, 9.76]) TW.add(LINE, d * g, 0.12, { lift: up }); for (const d of [6.0, 13.2, 16.8]) TW.add(LINE, d * g, 0.12, { dash: [3.05, 9.15], phase: d, lift: up });
      for (const d of [4.2, 7.8]) for (let s = 40 + d * 3; s < W.len - 40; s += 146) { const c = [[-1.85, 0], [0, 0.46], [1.85, 0], [0, -0.46]].map(q => K.spot(LINE, s + q[0], g * (d + q[1]), up).slice(0, 3)); c.forEach((p, i) => TW.seg(p, c[(i + 1) % 4], 0.17)); }
    }
    TW.mesh(G, K.paint('white'), -1); TY.mesh(G, K.paint('yellow'), -1); K.wall(k4, LINE, { kind: 'single', joint: 7.3 });
    for (const [x, z, h] of LINKS.lit('bellevue')) { const p = at(x, floor(z) + 1.03, z); K.lamp(k4, p[0], p[1], p[2], h, { two: true, H: 11.6, arm: 3.3 }); }
    // green signs over it
    const A = K.art, dots = 80; K.gantry(k4, LINE, sOf(166), { a: 0, b: 24.4, room: 5.6, boards: [{ art: A.guide([{ sr: 520, s: 62 }, 'Redmond', 'Seattle'], 3.7, 2.6, { tab: 'EXIT 14', dots }), d: 17.4, dir: 1 }, { art: A.guide([[{ i: 405, s: 62 }, { t: 'NORTH', cap: 27 }], 'Everett'], 3.9, 2.0, { dots }), d: 11.6, dir: 1 }, { art: A.guide([{ t: 'EXPRESS', cap: 27 }, { t: 'TOLL LANES', cap: 27 }], 3.3, 1.3, { dots }), d: 5.9, dir: 1 }] });
    K.gantry(k4, LINE, sOf(-46), { a: 0, b: -24.4, room: 5.6, boards: [{ art: A.guide([{ i: 90, s: 62 }, 'Spokane', 'Seattle'], 3.7, 2.6, { tab: 'EXIT 11', dots }), d: -17.4, dir: -1 }, { art: A.guide([[{ i: 405, s: 62 }, { t: 'SOUTH', cap: 27 }], 'Renton'], 3.9, 2.0, { dots }), d: -11.6, dir: -1 }] });
    for (const [z, g] of [[118, 1], [8, -1], [-200, 1], [350, -1]]) K.post(k4, LINE, sOf(z), g * 24.6, g, A.speed(60), { up: -0.1 });
  }

  // ----------------------------------------------------------------------------- bridges
  // concrete laid on the slope under a bridge, in panels
  function paving(q, g, z0, z1) {
    const n = Math.max(1, Math.round((z1 - z0) / 2.4)), U = [26.5, 28.7, 30.9, 33.1, 35.3, 37.3], n0 = [-g * 0.42, 0.9, 0], P = (u, z, d = 0) => at(CX + g * u, lie(g, u, z) + 0.05 - d, z), tri = (c, m, t) => { q.S.turned([c[0], m], [c[1], m], [c[2], m], t); q.S.turned([c[0], m], [c[2], m], [c[3], m], t); }; q.S.as('conc');
    for (let i = 0; i < n; i++) for (let j = 0; j + 1 < U.length; j++) { const a = z0 + (z1 - z0) * i / n + 0.012, b = z0 + (z1 - z0) * (i + 1) / n - 0.012, u = U[j] + 0.012, v = U[j + 1] - 0.012, t = CONC.clone().multiplyScalar(0.80 + 0.12 * hashStr(g + 'p' + i + ',' + j + z0)); tri([P(u, a), P(v, a), P(v, b), P(u, b)], n0, t); if (!j) tri([P(u, a, 0.6), P(u, a), P(u, b), P(u, b, 0.6)], [-g, 0, 0], t); for (const [e, z, m] of [[0, a, -1], [n - 1, b, 1]]) if (i === e) tri([P(u, z, 0.6), P(u, z), P(v, z), P(v, z, 0.6)], [0, 0, m], t); }
  }
  // a row of round columns under a beam, along the freeway at x, from z0 to z1; top: where the girders rest
  function bent(q, x, z0, z1, top, n) { const f = lie(x < CX ? -1 : 1, Math.abs(x - CX), (z0 + z1) / 2) - 0.4, p = at(x, top - 0.52, (z0 + z1) / 2); q.S.as('conc').rbox(p[0], p[1], p[2], 1.2, 1.02, z1 - z0, 0, CONC, 0.05); for (let i = 0; i < n; i++) { const c = at(x, 0, z0 + (z1 - z0) * (i + 0.5) / n); q.S.turn(c[0], f, c[2], [[0.5, 0], [0.5, top - 1.0 - f]], CONC, 18); } }
  const GIRDER = [[-0.29, 0], [0.29, 0], [0.29, -0.10], [0.09, -0.20], [0.09, -0.86], [0.30, -0.98], [0.30, -1.12], [-0.30, -1.12], [-0.30, -0.98], [-0.09, -0.86], [-0.09, -0.20], [-0.29, -0.10]];
  // a street over the freeway. o: z(x): its middle; half: from there to its curbs; walk: how wide the walk beside it is on the north side and on the south; T: how high it lies there; x0, x1: from where to where it is built (its ramps are the rest of it); marks: [[d, color, dash], ...]
  function street(q, F, TT, G, o) {
    const line = []; for (let x = o.x0; x <= o.x1; x += 3) line.push(at(x, x < X0 ? 0.02 + o.T * sm(o.x0, X0 - 5, x) : 0.18 + (o.T - 0.16) * (x > X1 ? sm(o.x1, X1 + 6, x) : 1), o.z(x)));
    const V = K.way(line), sAt = x => { let i = 0; while (i < V.n - 2 && line[i + 1][0] + BV.ox < x) i++; return V.S[i] + (V.S[i + 1] - V.S[i]) * clamp((x - BV.ox - line[i][0]) / (line[i + 1][0] - line[i][0]), 0, 1); }, h = o.half, l = h + o.walk[0], r = h + o.walk[1], a = sAt(X0 + 1.2), b = sAt(X1 - 1.2), e0 = sAt(X0 - 2.5), e1 = sAt(X1 + 2.5);
    q.S.as('conc'); K.sweep(q.S, line, [[-l, -0.34], [-l, 0.15], [-h - 0.02, 0.15], [-h, 0.10], [-h, -0.05], [h, -0.05], [h, 0.10], [h + 0.02, 0.15], [r, 0.15], [r, -0.34]], PALE, { loop: true }); K.band(G, line, { left: h, right: h, surf: 'asphalt', wear: o.lanes });
    for (const [d, c, dash] of o.marks) TT[c].add(line, d, 0.12, { dash, lift: 0.013 });
    const n = Math.max(3, Math.round((l + r) / 2.7)); for (let i = 0; i < n; i++) K.sweep(q.S, line, GIRDER, CONC, { loop: true, from: a, to: b, d: -l + 0.7 + (l + r - 1.4) * i / (n - 1), up: -0.34 });
    const zz = x => [o.z(x) - r + 0.3, o.z(x) + l - 0.3]; for (const u of [-25.7, 0, 25.7]) bent(q, CX + u, ...zz(CX + u), o.T - 1.44, Math.max(2, Math.round((l + r) / 5.6))); for (const g of ON) { const x = CX + g * 37.7, [s, t] = zz(x), p = at(x, (o.T - 2.4) / 2, (s + t) / 2); q.S.as('conc').rbox(p[0], p[1], p[2], 0.8, o.T + 1.7, t - s + 0.9, 0, CONC, 0.04); paving(q, g, ...o.laid(x)); }
    // its edges: a wall cast in ribs with a coping, and where there is a walk a fence of mesh on it
    for (const [d, sd] of [[-l, -1], [r, 1]]) {
      K.sweep(q.S.as('conc'), line, [[-0.26, 0.10], [-0.26, 0.96], [0, 0.96], [0, -0.42], [-0.26, -0.42]], CONC, { d, side: sd, from: e0, to: e1, ends: true }); K.sweep(q.S, line, [[-0.31, 0.95], [-0.31, 1.05], [0.06, 1.05], [0.06, 0.95]], PALE, { d, side: sd, from: e0 - 0.05, to: e1 + 0.05, ends: true, loop: true });
      const m = Math.ceil((e1 - e0) / 4), P = i => K.spot(line, e0 + (e1 - e0) * i / m, d + sd * 0.02); for (let i = 0; i < m; i++) { const A = P(i), B = P(i + 1), u = sd > 0 ? [[A[0], A[2]], [B[0], B[2]]] : [[B[0], B[2]], [A[0], A[2]]]; face(q, u[0], u[1], A[1] - 0.44, A[1] + 0.95, A[1] + 0.95); }
      if (o.walk[sd < 0 ? 0 : 1] > 1) { const N = Math.round((e1 - e0) / 3), Q = (i, y) => K.spot(line, e0 + (e1 - e0) * i / N, d - sd * 0.13, y).slice(0, 3); for (let i = 0; i <= N; i++) { const p = Q(i, 1.05); q.D.as('pmetal').cyl(p[0], p[1], p[2], 0.028, 1.22, STEEL); } q.V.as('mesh').quad(Q(0, 1.06), Q(N, 1.06), Q(N, 2.24), Q(0, 2.24), STEEL); q.D.pipe([Q(0, 2.26), Q(N, 2.26)], 0.024, STEEL, 5); }
    }
    // the banks that carry it up to its bridge
    for (const [xa, xb] of [[o.x0, X0 + 1.4], [X1 - 1.4, o.x1]]) for (const [d, sd] of [[-l, -1], [r, 1]]) { const R = []; for (let x = xa; ; x = Math.min(xb, x + 4)) { const s = sAt(x), H = Math.max(0.05, K.spot(line, s, 0)[1] + 0.04); R.push([[-0.1, 0.09], [0.5, 0.06], [0.7 + H * 1.1, -H * 0.42], [0.9 + H * 2.6, -H - 0.12]].map(c => { const p = K.spot(line, s, d + sd * c[0], c[1]); return [p[0], p[1], p[2], 0, 0, 0.5]; })); if (x >= xb) break; } F.add(R); }
  }
  // the way a street of the town goes on: through its last points (x, z), and then straight on east within l meters
  const on = (l, ...P) => x => { const n = P.length / 2 - 1; if (x > P[2 * n]) { const g = (P[2 * n + 1] - P[2 * n - 1]) / (P[2 * n] - P[2 * n - 2]), u = Math.min(x - P[2 * n], l); return P[2 * n + 1] + g * (u - u * u / (2 * l)); } let i = 0; while (i < n - 1 && P[2 * i + 2] < x) i++; return P[2 * i + 1] + (P[2 * i + 3] - P[2 * i + 1]) * (x - P[2 * i]) / (P[2 * i + 2] - P[2 * i]); };
  const D1 = [3.05, 9.15], STREETS = [      // NE 8th St and NE 4th St have a bridge for either direction; then NE 2nd St and NE 10th St, behind which the freeway is lost to sight. Their lines are where those of the town leave off
    { z: on(400, 609.54, 278.67, 701.63, 276.65), half: 3.75, walk: [0.75, 2.3], T: 0.95, x0: 678, x1: 861, lanes: [-1.6, 1.8], marks: [[-3.17, 'yellow'], [0, 'white', D1]] }, { z: on(400, 609.71, 292.14, 701.6, 290.53), half: 7.05, walk: [2.3, 0.75], T: 0.95, x0: 678, x1: 861, lanes: [-5.1, -1.7, 1.7, 5.0], marks: [[6.48, 'yellow'], [3.3, 'white', D1], [0, 'white', D1], [-3.3, 'white', D1]] },
    { z: on(400, 618.35, -123.53, 670.17, -124.34), half: 7.05, walk: [0.75, 2.3], T: 1.0, x0: 652, x1: 861, lanes: [-5.0, -1.7, 1.7, 5.1], marks: [[-6.48, 'yellow'], [-3.3, 'white', D1], [0, 'white', D1], [3.3, 'white', D1]] }, { z: on(400, 617, -108.58, 669.77, -108.65), half: 5.4, walk: [2.3, 0.75], T: 1.0, x0: 652, x1: 861, lanes: [-3.5, 0, 3.3], marks: [[4.83, 'yellow'], [1.65, 'white', D1], [-1.65, 'white', D1]] },
    { z: on(40, 664.06, -322.33, 706.78, -322.36, 710.94, -323.63, 714.48, -325.21, 717.11, -326.74), half: 3.75, walk: [2.2, 2.2], T: 1.1, x0: 690, x1: 855, lanes: [-1.8, 1.8], marks: [[-0.13, 'yellow'], [0.13, 'yellow']] }, { z: on(56, 615.05, 508.65, 650.79, 507.04, 676.1, 503.6), half: 10.35, walk: [2.4, 2.4], T: 1.1, x0: 652, x1: 861, lanes: [-8.4, -4.95, -1.65, 1.65, 4.95, 8.4], marks: [[3.17, 'yellow'], [3.43, 'yellow'], [0, 'white', D1], [-3.3, 'white', D1], [-6.6, 'white', D1], [6.6, 'white', D1]] }
  ];
  for (const o of STREETS) o.laid = x => [o.z(x) - o.half - o.walk[1] - 1, o.z(x) + o.half + o.walk[0] + 1]; const LAID520 = [40, 87];      // where the slope under a bridge is paved: from z to z
  // what carries SR 520 over it
  function under520(q) {
    const line = K.along(L, 536, 622, 0, { step: 3 }), V = K.way(line), S = x => { let a = 0, b = V.len; for (let i = 0; i < 24; i++) { const m = (a + b) / 2; if (V.at(m, {}).x + BV.ox > x) a = m; else b = m; } return a; }, a = S(X1 - 1.1), b = S(X0 + 1.1); q.S.as('conc');
    K.sweep(q.S, line, [[-12.36, -0.44], [-12.36, -0.10], [12.36, -0.10], [12.36, -0.44]], CONC, { loop: true, from: S(X1 + 2), to: S(X0 - 2), ends: true }); for (const d of [-11.2, -8, -4.8, -1.6, 1.6, 4.8, 8, 11.2]) K.sweep(q.S, line, GIRDER, CONC, { loop: true, from: a, to: b, d, up: -0.44 });
    for (const u of [-25.7, 0, 25.7]) { const p = V.at(S(CX + u), {}), z = p.z + BV.oz; bent(q, CX + u, z - 12.1, z + 12.1, p.y - 1.55, 4); }
    for (const g of ON) { const p = V.at(S(CX + g * 37.7), {}), c = at(CX + g * 37.7, (p.y - 2.6) / 2, p.z + BV.oz); q.S.as('conc').rbox(c[0], c[1], c[2], 0.8, p.y + 1.7, 25.4, 0, CONC, 0.04); paving(q, g, ...LAID520); }
  }

  // ----------------------------------------------------------------------------- what stands on its banks: a fence along the top, walls against the noise before the houses on the east side, trees and bushes
  const OPEN = STREETS.map(o => [o.z(CX), o.half + 4.2]).concat([[63.5, 25.5]]), free = (z, r) => OPEN.every(q => Math.abs(z - q[0]) > q[1] + r) && z > Z0 + 3 + r && z < Z1 - 3 - r;
  const WALLS = [[104, 258], [312, 470], [-92, 26]];
  function banks(q, parent, sq) {
    for (const g of ON) for (const [z0, z1] of K.pieces(Z0 + 6, Z1 - 12, OPEN.concat(g > 0 ? WALLS.map(w => [(w[0] + w[1]) / 2, (w[1] - w[0]) / 2 + 1]) : []))) {
      const n = Math.max(1, Math.round((z1 - z0) / 3)), P = (i, h) => { const z = z0 + (z1 - z0) * i / n; return at(CX + g * 38.2, CURB + h, z); }; for (let i = 0; i <= n; i++) { const p = P(i, -0.1); q.D.as('pmetal').cyl(p[0], p[1], p[2], 0.03, 1.95, STEEL); } for (let i = 0; i < n; i += 6) { const j = Math.min(n, i + 6); q.V.as('mesh').quad(P(i, 0.02), P(j, 0.02), P(j, 1.8), P(i, 1.8), STEEL); } q.D.pipe([P(0, 1.81), P(n, 1.81)], 0.021, STEEL, 5);
    }
    for (const [z0, z1] of WALLS) { const P = []; for (let z = z0; z <= z1; z += 4) { const p = at(CX + 38.1, CURB, z); P.push([p[0], p[2], p[1], 3.6 * (0.62 + 0.38 * sm(z0, z0 + 10, z) * sm(z1, z1 - 10, z))]); } panels(q, P, 1); }
    const list = [], r = mulberry(4050), put = (x, y, z, k, c, w, h) => { const p = at(x, y, z); list.push({ x: p[0], z: p[2], k, c, m: mtx(p[0], p[1], p[2], r() * 6.283, w, h, w) }); };
    for (const g of ON) for (let z = Z0 + 6; z < Z1 - 6; z += 4.6) for (let u = 28.6; u < 38; u += 4.4) {
      const Zq = z + (r() - 0.5) * 4, U = u + (r() - 0.5) * 3.6, a = r(), h = r(), e = r(), near = Math.abs(Zq - 62); if (!free(Zq, 2.5)) continue; const w = shade(g, Math.max(U, 30), Zq), y = lie(g, U, Zq), x = CX + g * U;
      if (near > 58 && a < 0.62 * w && U > 28.5 && U < 36.8) { const fir = e < 0.42, H = (fir ? 11 + 9 * h : 7.5 + 5.5 * h) * (0.6 + 0.4 * sm(58, 100, near)), gr = FLORA.GREEN[fir ? 1 : 0]; put(x, y - 0.25, Zq, FLORA.pick(fir ? 1 : 0, x, Zq), col(gr[Math.floor(r() * gr.length)]).clone().multiplyScalar(0.78 + 0.22 * r()), H * (0.9 + 0.24 * r()), H); }
      const n = TX.at(x * 0.027, Zq * 0.027 + 0.3, 1); for (let i = 0; i < 3; i++) { const Z2 = Zq + (r() - 0.5) * 4.4, U2 = clamp(U + (r() - 0.5) * 4, 27.2, 37.6), b = r(), v = 0.6 + 0.9 * r(), t = r(); if (!free(Z2, 1.2) || b > 0.10 + 0.75 * sm(0.46, 0.60, n)) continue; put(CX + g * U2, lie(g, U2, Z2) - 0.06, Z2, FLORA.by[t < 0.78 ? 'shrub' : t < 0.9 ? 'bloom' : 'tuft'], col(t < 0.9 ? FLORA.GREEN[3][Math.floor(r() * 3)] : 0x6c6846).clone().multiplyScalar(0.72 + 0.32 * r()), v * (1 + 0.5 * r()), v); }
    }
    FLORA.plant(list, sq, parent);
  }

  // ----------------------------------------------------------------------------- all of it stands in one group, which is taken away when the camera is far from it
  const near = () => { const x = -camera.position.x, z = camera.position.z; return Math.hypot(Math.max(X0 - x, x - X1, 0), Math.max(Z0 - z, z - Z1, 0)) < 640; }; let k4 = null;
  const behind = () => { const m = LINKS.me, V = Squares.veil; if (m && m.q.L.id === 'sr520' && m.s < 440 && camera.position.y < 10) return true; if (!V.look(camera)) return false; for (let z = Z0 + 50; z < Z1 + 50; z += 100) if (!V.hides(-CX, z, 66, 13)) return false; return true; };      // (all of it is out of sight behind the woods along SR 520: 88_skyline.js. From the road itself nothing of it shows before s 440)
  ROADSIDE.part('sr520', k => {
    const G = new THREE.Group(), ticks = []; k.of('bellevue').add(G); k4 = { G, sq: k.sq, fleet: new Fleet(k.G).glints(), tick: f => ticks.push(f) }; let on = null;
    k.tick((dt, t) => { const a = ROADSIDE.shown === 'bellevue' && near() && !behind(); if (a !== on) { on = G.visible = a; if (!a) for (const s of k4.fleet.sets.values()) s.mesh.visible = false; } if (a) for (const f of ticks) f(dt, t); });
    roadway(G, k4); K.flow(k4, LINE, { lanes: [4.2, 7.8, 11.4, 15.0, 18.6, -4.2, -7.8, -11.4, -15.0, -18.6], v: 27, gap: 56, seed: 405 }); K.done(k4);
  });
  ROADSIDE.part('sr520', k => { const G = k4.G, q = kit(), F = slopes(), TT = { white: new K.Tape(), yellow: new K.Tape() }; for (const o of STREETS) street(q, F, TT, G, o); under520(q); TT.white.mesh(G, K.paint('white'), -1); TT.yellow.mesh(G, K.paint('yellow'), -1); F.mesh(G, false); done(k, q, G); });
  ROADSIDE.part('sr520', k => { const q = kit(); banks(q, k4.G, k.fine); done(k, q, k4.G); });
})();
