// =====================================================================================
// Where the roads out of town begin (15_links.js has them, 88_roadway.js builds them). The town's map knows nothing of them: on it a street ends blind there, with a driveway or a path
// where now a road climbs away. Here is what of that is taken out, and the ground that is put there instead: lawns, bits of sidewalk that lead from the town's to the road's, curbs, grassy
// banks up to the road's edge. It is worked out here, before the ground is built, and laid by mend() once it is (30_ground.js). What grows on it is here too (plants);
// what stands on it (fences, signs, posts, tubs, the bus shelter) is in 88_ends.js. With no road out of town there is nothing in it at all.
//   holes          outlines, each convex, [[x, z], ...], in which nothing of the town's own is drawn on the ground
//   fills          new flat ground: { kind: one of MT's (30_ground.js), P: its outline, convex }; what comes later in the list lies in place of what comes before
//   paved          the ramps of a trail, seen from above
//   reach(q, s, g) how far from the middle of the road q, on its side g, the ground is not the town's: the road alone where it begins, farther on the land beside it too
//   each(step, f)  f(x, z, y) for spots at most `step` meters apart wherever a bank or a ramp has been put on the town's ground: y meters above it
//   gone(x, z)     whether that spot is no longer what the map says
//   plants()       what grows on the new ground, for FLORA.plant
//   things         what stands there that a town has everywhere: [the name FUR has for it (49_furniture.js), what it is told], or ['grate', x, z] round a tree
//   path(e)        what is left to walk on of a footpath of the map: [{ pts, a, b }, ...] (a, b: whether it still reaches its two ends), or null: all of it
// =====================================================================================
const ENDS = (() => {
  const Q = {}; for (const q of LINKS.of(TOWN_ID)) Q[q.L.id] = q; const { hill, sr520 } = Q, holes = [], fills = [], banks = [], curbs = [], caps = [], strips = [];
  if (!hill && !sr520) return { holes, fills, paved: [], reach: (q, s) => q.L.span(s), each() { }, mend() { }, plants: () => [], things: [], gone: () => false, path: () => null };
  const sm = (a, b, x) => { const t = clamp((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); }, edge = (q, s, g) => (g > 0 ? q.L.er(s) : q.L.el(s)) + 0.9;      // edge: how far out what belongs to the road reaches
  const at = (q, s, d) => { const p = q.L.at(s, d, {}); return [p.x + q.ox, p.z + q.oz]; }, tmp = {}, lies = (q, x, z) => q.L.find(x - q.ox, z - q.oz, tmp);
  // the road itself, from where it takes over from the street (there the street's ground reaches a hair under it) to where it is well above the ground
  const strip = (q, a, b) => { const T = [a]; for (let s = Math.floor(a / 2) * 2 + 2; s < b - 0.1; s += 2) T.push(s); T.push(b); for (let i = 0; i + 1 < T.length; i++) strips.push([[T[i], -1], [T[i], 1], [T[i + 1], 1], [T[i + 1], -1]].map(p => at(q, p[0], p[1] * (edge(q, p[0], p[1]) - 0.01)))); };
  const fill = (kind, ...P) => fills.push({ kind, P });
  // a curb along P, its face on that line; g: the lawn is to the right (1) or to the left (-1) of it
  const curb = (g, ...P) => { const B = offsetLine(P, 0.17 * g); for (let i = 0; i + 1 < P.length; i++) fill('curb', P[i], P[i + 1], B[i + 1], B[i]); curbs.push(P.flat()); };
  // a bank of grass from the road's edge down to the ground, on its side g. w(s, high): how wide; k(s): how much of its height is left, where it goes down into the land of 88_side_*.js; kind: which grass
  const bank = (q, g, a, b, w, k = () => 1, kind = 'bank') => banks.push({ q, g, a, b, w, k, kind });
  const FOOT = 0.06, high = (B, s, e) => { const h = B.q.L.y(s), t = clamp(e / B.w(s, h), 0, 1); return lerp(-0.25, lerp(h + CURB - 0.03, FOOT, 0.35 * t + 0.65 * t * t * (3 - 2 * t)), B.k(s)); }, wide = (s, h) => 4.2 * h + 0.4;

  if (TOWN_ID === 'kirkland' && hill) {
    // Central Way ended in a circle of asphalt from which a driveway led round behind the last building; two bare squares of paving lay beside it. The squares are lawns now, and the driveway ends behind the building.
    // The sidewalks come over to the road's own, which begin there
    const S = (s, d) => at(hill, s, d); strip(hill, 2.02, 70); for (const g of [-1, 1]) bank(hill, g, 2, 62, wide, s => sm(61, 55, s));
    fill('grass', [386.5, 84.3], [380.5, 100.72], [380.5, 127.4], [428.75, 141.1], [437.2, 108.5], [437.2, 96]); curb(1, [380.5, 100.82], [380.5, 112.94]);
    fill('grass', [381.2, 3.71], [437.2, 2.62], [445, 2.62], [445, 66.6], [381.2, 66.6]); fill('grass', [438, -0.4], [445, -0.4], [445, 66.6], [438, 66.6]); fill('grass', [381.2, 66.6], [445, 66.6], [445, 98], [437, 96], [381.2, 78.5]);
    fill('grass', S(2, 8), S(2, 11.95), S(10, 11.95), S(10, 8)); fill('walk', S(-5.2, 8.95), S(-1.6, 3.93), S(2.02, 3.93), S(2.02, 8.95)); fill('grass', S(2.02, 8.28), S(2.02, 11.95), S(-3.2, 11.95), S(-3.2, 11.2)); fill('walk', S(-0.4, -10.25), S(-5.2, -10.25), S(-1.6, -3.88), S(2.1, -3.88), S(2.1, -8.27));
  }
  if (TOWN_ID === 'redmond' && hill) {
    // Redmond Way: a trail crossed it beyond its end. It still does, up a ramp on either side (88_ends.js builds the ramps and paints the crossing); the old path is taken out below them
    const S = (s, d) => at(hill, s, d), out = s => sm(588, 595, s); strip(hill, 586, 639.98); bank(hill, -1, 586, 640, wide, out); bank(hill, 1, 586, 604, wide, out); bank(hill, 1, 604, 640, wide, out, 'bankPark');
    fill('walk', S(639.9, 8.86), S(639.9, 12.2), S(660, 11.12), S(658.6, 8.86));
    for (const [a, b, c, d] of [[-572.9, -25.2, -571.45, -33.4], [-571.45, -32.2, -572.8, -42.2]]) { const l = Math.hypot(c - a, d - b), x = (d - b) / l * 2.1, z = -(c - a) / l * 2.1; fill('grass', [a - x, b - z], [a + x, b + z], [c + x, d + z], [c - x, d - z]); }
    fill('grass', [-575.35, -2], [-575.0, 9.6], [-579.9, 9.6], [-580.1, -2]);
  }
  if (TOWN_ID === 'redmond' && sr520) {
    // 166th Ave NE ran on over an empty plain of paving south of the last buildings. Next to the last one there is a square now (its trees, benches and bicycles: things), and beyond it a meadow with the trees that stood there
    strip(sr520, 96.02, 150); for (const g of [-1, 1]) bank(sr520, g, 96, 150, wide, s => sm(149, 143, s), 'bankFar');
    fill('far', [416.35, -352], [646, -352], [646, -418.7], [416.35, -418.7]); fill('far', [452, -318], [588, -318], [646, -345], [646, -352], [452, -352]); fill('far', [400.7, -387.5], [330, -387.5], [330, -418.7], [400.7, -418.7]); fill('far', [330, -387.5], [290, -371], [225, -345], [60, -345], [60, -418.7], [330, -418.7]);
  }
  if (TOWN_ID === 'bellevue' && sr520) {
    // NE 6th St: the parking lot beside it gives up its first row to a bank with a curb round it, and the footpath that crossed the end of the street ends at the lot
    const room = s => { const p = at(sr520, s, edge(sr520, s, 1)); return 91.5 - 0.0066 * (p[0] - 641) - 0.47 - p[1]; }, thin = s => sm(624, 634, s), out = s => sm(622, 628, s);      // room: from the road to the curb round the bank
    strip(sr520, 618, 698.98); bank(sr520, -1, 622, 698, (s, h) => lerp(1.5, Math.min(5.0, 4.2 * h + 0.4), thin(s)), out); bank(sr520, 1, 622, 698, (s, h) => lerp(1.5, Math.min(Math.max(1.4, room(s)), 4.2 * h + 0.6), thin(s)), out);
    fill('grass', [712.5, 62], [712.5, 37.5], [721.6, 37.5], [721.6, 62]); fill('grass', [700.4, 95.6], [716, 95.6], [719, 84.4], [704.5, 84.4]); fill('grass', [640.4, 61.8], [640.4, 60.9], [659, 60.9], [659, 61.3]);
    fill('grass', [641.2, 84.99], [641.2, 90.3], [641.6, 91.15], [642.5, 91.5], [702.2, 91.1], [705.8, 84.6]); fill('walk', [641.2, 84.99], [641.2, 88.6], [641.75, 88.6], [641.75, 84.99]); curb(1, [641.2, 85.97], [641.2, 90.3], [641.6, 91.15], [642.5, 91.5], [702.05, 91.1]);
    fill('walk', [623.5, 86.27], [624.3, 88.5], [629.55, 85.88], [629, 85.47]); fill('walk', [629, 85.47], [629.55, 85.88], [641.3, 85.8], [641.3, 84.98]); fill('walk', [699.79, 95.2], [698.8, 97.0], [709.2, 97.6], [710.3, 95.2]);
    { const P = []; for (let i = 0; i <= 10; i++) { const a = Math.PI * i / 10; P.push(at(sr520, 699.02 - 0.66 * Math.sin(a), -1.575 + 0.625 * Math.cos(a))); } caps.push(P); curbs.push(P.flat()); }      // (the street's median ends in a round nose of concrete, on the road's own asphalt)
  }
  holes.push(...strips, ...fills.map(f => f.P));

  // the ramps of the trail: seen from above, and how high they are above the town's ground, s meters from the road and e from their middle
  const RAMPS = TOWN_ID === 'redmond' && hill ? TRAIL.map(T => { const cum = cumLen(T.P), h = hill.L.y(lies(hill, T.P[0][0], T.P[0][1]).s); return { P: T.P, cum, len: Math.min(T.end || T.down, cum[cum.length - 1]), y: (s, e) => { const t = clamp(s / T.down, 0, 1); return h * (1 - 0.4 * t - 0.6 * t * t * (3 - 2 * t)) - 0.03 - Math.max(0, Math.abs(e) - 2.15) / 3; } }; }) : [], paved = RAMPS.map(T => [...offsetLine(T.P, 1.7), ...offsetLine(T.P, -1.7).reverse()]);

  // ----------------------------------------------------------------------------- laid once the town's own ground is there, with what 30_ground.js has to lay it with -> the meshes that are flat ground
  function mend() {
    const flat = [], joint = lineMat({ color: 0x57544d, roughness: 1 });
    fills.forEach((f, i) => { const m = addFlat([[f.P.flat()]], CURB, MT[f.kind], UV[f.kind]); cutOut(m.geometry, strips.concat(fills.slice(i + 1).map(q => q.P))); flat.push(m); });
    for (const P of caps) flat.push(addFlat([[P.flat()]], CURB, MT.curb, UV.curb)); if (curbs.length) flat.push(wallLines(curbs, -0.03, CURB, MT.curbFace, 1 / 3.2, 1.6));
    for (const B of banks) { const rows = []; for (let s = B.a; s <= B.b; s += 2) { const w = B.w(s, B.q.L.y(s)); rows.push([0, 0.05, 0.13, 0.23, 0.34, 0.46, 0.58, 0.7, 0.81, 0.91, 1].map(t => { const p = at(B.q, s, B.g * (edge(B.q, s, B.g) + w * t)); return [p[0], high(B, s, w * t), p[1]]; })); } addSlope(rows, MT[B.kind], UV.grass); }
    // slabs of new sidewalk have their joints, a meter and a half apart, as the town's do. across: the line through (x, z) at the angle a, as far as it is inside P
    const J = new Ribbon(), across = (P, x, z, a) => { const c = Math.cos(a), s = Math.sin(a), T = []; P.forEach((p, i) => { const q = P[(i + 1) % P.length], d = (p[0] - x) * s - (p[1] - z) * c, e = (q[0] - x) * s - (q[1] - z) * c; if ((d < 0) !== (e < 0)) T.push(lerp((p[0] - x) * c + (p[1] - z) * s, (q[0] - x) * c + (q[1] - z) * s, d / (d - e))); }); if (T.length === 2 && Math.abs(T[0] - T[1]) > 0.3) J.seg([x + c * T[0], z + s * T[0]], [x + c * T[1], z + s * T[1]], 0.022, CURB + 0.004); };
    for (const f of fills) if (f.kind === 'walk') { const [, a, b] = f.P, h = Math.atan2(b[1] - a[1], b[0] - a[0]); for (let i = -10; i <= 10; i++) { across(f.P, b[0] + Math.cos(h) * 1.52 * i, b[1] + Math.sin(h) * 1.52 * i, h + Math.PI / 2); across(f.P, b[0] - Math.sin(h) * 1.52 * (i + 0.01), b[1] + Math.cos(h) * 1.52 * (i + 0.01), h); } }
    const j = J.mesh(joint, -1); if (j) { cutOut(j.geometry, strips); flat.push(j); }
    return flat.filter(Boolean);
  }

  // ----------------------------------------------------------------------------- what grows on it: drifts of bushes, ferns and tall grass on the banks, hedges, thickets, a tree here and there
  const HEDGES = [], THICK = [], TUBS = [], SQUARE = [], things = [];      // tubs: what grows in the planters along 166th Ave (88_ends.js); hedges: [height, [x, z], ...]; thickets: [x, z, how far round, how many]
  if (TOWN_ID === 'kirkland' && hill) { HEDGES.push([0.78, [386.9, 86.4], [381.5, 101.4], [381.45, 126.4]]); }
  if (TOWN_ID === 'redmond' && hill) THICK.push([-566.5, -31, 1.8, 6], [-572.8, 5.2, 1.7, 6], [-582.4, 4.2, 1.7, 5]);
  if (TOWN_ID === 'redmond' && sr520) {
    for (let s = 12; s < 94; s += 5.1) for (const o of [-0.72, -0.24, 0.24, 0.72]) { const p = at(sr520, s + o, 7.86); TUBS.push([p[0], p[1], 0.44, 0.27, 0.44]); }
    for (const [x, z] of [[421.4, -326], [421.4, -333], [421.4, -340], [421.4, -347], [437.4, -325], [437.4, -332], [437.4, -339], [437.4, -346], [446.4, -329], [446.4, -336], [446.4, -343]]) { SQUARE.push([x, z]); things.push(['grate', x, z]); }
    for (const z of [-328.5, -335.5, -342.5]) { things.push(['bench', 435.2, z, 270, 1], ['bench', 423.7, z - 1, 90, 1]); for (let i = 0; i < 9; i++) TUBS.push([437.4 + (i % 3 - 1) * 0.5, z + (Math.floor(i / 3) - 1) * 0.5, 0.48, 0.30, 0.5]); }
    things.push(['bin', 435.0, -331.2], ['bin', 423.6, -346.2], ['recycle', 435.0, -331.95, 270]); for (let i = 0; i < 6; i++) { const x = 427 + i * 0.8; things.push(['rack', x, -314.3, 0]); if (i !== 1 && i !== 4) things.push(['bike', x + 0.13, -314.3, i % 2 * 180, (i * 0.37 + 0.11) % 1]); }
    THICK.push([419, -353.6, 1.6, 5], [427, -353.8, 2, 7], [436, -353.7, 2, 7], [445, -353.8, 2, 7], [453.6, -347, 1.8, 6], [453.8, -338, 2, 6], [453.7, -328, 2, 6]);
  }
  function plants() {
    const out = [], r = mulberry(4100 + TOWN_ID.length * 7), F = FLORA.by, TINT = { fern: [0x6c8446, 0x5f763c, 0x768c50], tuft: [0x6c6846, 0x59633c, 0x726c4c], shrub: [0x4f6636, 0x5a7040, 0x465c32], bloom: [0x566c38, 0x5c7240], hedge: [0x43552f, 0x3b4c2b, 0x4a5a31] }, ramp = (x, z, m) => RAMPS.some(T => { for (let s = 0; s < T.len; s++) { const p = pointAt(T.P, T.cum, s); if (Math.hypot(p[0] - x, p[1] - z) < m) return true; } return false; });
    const put = (x, z, y, name, w, h) => out.push({ x, z, k: F[name], c: col(TINT[name][Math.floor(r() * TINT[name].length)]), m: mtx(x, y - 0.03, z, r() * 6.283, w, h, w) }), some = (x, z, y, q) => { const v = 0.8 + 0.45 * r(); if (q < 0.36) put(x, z, y, 'fern', v, v); else if (q < 0.60) put(x, z, y, 'shrub', v * 0.42, v * 0.6); else if (q < 0.74) put(x, z, y, 'bloom', v * 0.44, v * 0.66); else put(x, z, y, 'tuft', v * 0.85, v * 0.9); };
    for (const B of banks) for (let s = B.a + 3; s < B.b - 1; s += 1.05) for (let e = 0.9; e < 8; e += 1.05) {
      const S = s + (r() - 0.5) * 0.9, E = e + (r() - 0.5) * 0.7, w = B.w(S, B.q.L.y(S)), a = r(); if (E > w - 0.5 || B.k(S) < 0.98) continue; const p = at(B.q, S, B.g * (edge(B.q, S, B.g) + E)), n = hashStr(Math.floor(p[0] / 5) + ',' + Math.floor(p[1] / 5) + 'bank'); if (a > (n < 0.38 ? 0.12 : 0.66) || ramp(p[0], p[1], 3.2)) continue; some(p[0], p[1], high(B, S, E), (n * 7.3) % 1 * 0.6 + r() * 0.4);
    }
    for (const [h, ...P] of HEDGES) { const cum = cumLen(P); for (let s = 0.5; s < cum[cum.length - 1]; s += 0.97) { const p = pointAt(P, cum, s); out.push({ x: p[0], z: p[1], k: F.hedge, c: col(TINT.hedge[0]), m: mtx(p[0], CURB - 0.03, p[1], (p[2] + 90) * D2R, 1, h / 0.9, 1) }); } }
    for (const [x, z, y, w, h] of TUBS) put(x, z, CURB + y, r() < 0.8 ? 'shrub' : 'bloom', w, h * (0.9 + 0.25 * r()));
    for (const [x, z] of SQUARE) { const H = 6.4 + 1.6 * r(), w = H * 0.98, g = FLORA.GREEN[2]; out.push({ x, z, k: F.lime, c: col(g[Math.floor(r() * g.length)]), m: mtx(x, CURB - 0.05, z, r() * 6.283, w, H, w) }); }
    for (const [x, z, R, n] of THICK) for (let i = 0; i < n; i++) { const a = r() * 6.283, d = R * Math.sqrt(r()); some(x + Math.cos(a) * d, z + Math.sin(a) * d, CURB, r()); }
    return out;
  }

  // ----------------------------------------------------------------------------- asked by what grows, stands and walks there
  const OWN = { kirkland: { hill: [0, 48] }, redmond: { hill: [605, 660], sr520: [0, 136] }, bellevue: { sr520: [653, 700] } }[TOWN_ID] || {}, reach = (q, s, g) => { const o = OWN[q.L.id]; return o && s >= o[0] && s <= o[1] ? edge(q, s, g) : q.L.span(s); };
  function each(step, f) {
    const k = step * 0.7; for (const B of banks) for (let s = B.a; s <= B.b; s += k) for (let e = -1.2, w = B.w(s, B.q.L.y(s)); e <= w; e += k) { const p = at(B.q, s, B.g * (edge(B.q, s, B.g) + e)); f(p[0], p[1], high(B, s, e) - CURB); }
    for (const T of RAMPS) for (let s = 0; s < T.len; s += k) { const p = pointAt(T.P, T.cum, s), r = rightOf(p[2]); for (let e = -6; e <= 6; e += k) f(p[0] + r[0] * e, p[1] + r[1] * e, T.y(s, e)); }
  }
  const box = P => [Math.min(...P.map(p => p[0])), Math.min(...P.map(p => p[1])), Math.max(...P.map(p => p[0])), Math.max(...P.map(p => p[1]))], BOX = new Map(holes.map(H => [H, box(H)])), within = (H, x, z) => { const b = BOX.get(H); return x > b[0] && x < b[2] && z > b[1] && z < b[3] && inPoly(x, z, H); };
  const gone = (x, z) => holes.some(H => within(H, x, z));
  function shut(x, z) {      // nobody walks there: on the asphalt of the road, on a lawn that was a path, or where the ground is not as flat as the map has it
    for (const id in Q) {
      const q = Q[id], o = lies(q, x, z); if (!o || o.s < 1 || o.s > q.L.S - 1) continue; const L = q.L, y = L.y(o.s), d = Math.abs(o.d), g = o.d < 0 ? -1 : 1;
      if (d < edge(q, o.s, g) - 0.2) return d < (g > 0 ? L.wr(o.s) : L.wl(o.s)) && (y > 0.01 || strips.some(H => within(H, x, z))); if (d < L.span(o.s) && y > 0.12) return true;
    }
    let f = null; for (const q of fills) if (within(q.P, x, z)) f = q; return !!f && f.kind !== 'walk';
  }
  function path(e) {
    if (e.k) return null; const P = pairs(e.pts), cum = cumLen(P), L = cum[cum.length - 1], n = Math.max(1, Math.ceil(L / 0.5)), no = []; for (let i = 0; i <= n; i++) { const p = pointAt(P, cum, L * i / n); no.push(shut(p[0], p[1])); } if (!no.includes(true)) return null;
    const list = []; for (let a = 0; a <= n; a++) { if (no[a]) continue; let b = a; while (b < n && !no[b + 1]) b++; const s0 = L * a / n, s1 = L * b / n; if (s1 - s0 > 10) list.push({ pts: [pointAt(P, cum, s0).slice(0, 2), ...P.filter((p, i) => cum[i] > s0 + 0.01 && cum[i] < s1 - 0.01), pointAt(P, cum, s1).slice(0, 2)], a: a === 0, b: b === n }); a = b; } return list;
  }
  return { holes, fills, paved, strips, banks, reach, each, mend, plants, things, gone, path };
})();
