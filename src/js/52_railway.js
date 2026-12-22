// =====================================================================================
// The light railway, in a town that has one: two tracks on a viaduct, a station with its platforms and canopy (at the end of the
// line with a platform between the tracks, or one the line runs through with a platform on each side), and a train that comes in,
// waits and goes on. Also the walkways that cross a street from one building to the next. Also the open roofs on posts (carports, the
// canopy of a filling station, a park pavilion). The shapes are generic; where things stand comes from the map export.
// =====================================================================================
let updateRail = () => { };
{
  const conc = col(0xb7b4ab), concD = col(0x9a978f), concL = col(0xcfccc3), steel = col(0x4b5058), dark = col(0x23262b), white = col(0xf1f3f4);
  const CB = new PB(), MB = new PB(), GB = new PB();      // concrete, metal, glass
  const DSm = THREE.DoubleSide, glassMat = std({ color: 0xa9cbdc, transparent: true, opacity: 0.32, roughness: 0.08, metalness: 0.3, side: DSm, depthWrite: false, envMapIntensity: 1.4 });
  const lampMat = std({ color: 0xffffff, emissive: 0xfff0d8, emissiveIntensity: 0, roughness: 0.4 }), LB = new PB();
  // a path carried over a road: two riveted plate girders, a deck between them, an abutment at each end (the old railway bridge the trail uses)
  for (const br of (D.bridges || [])) {
    const Q = pairs(br.pts), a = Q[0], c = Q[Q.length - 1], L = Math.hypot(c[0] - a[0], c[1] - a[1]), hd = Math.atan2(c[0] - a[0], c[1] - a[1]), dx = (c[0] - a[0]) / L, dz = (c[1] - a[1]) / L, rx = dz, rz = -dx, mx = (a[0] + c[0]) / 2, mz = (a[1] + c[1]) / 2, H = br.h, w = br.w, grey = col(0x8f979c);
    if (br.k) {      // a walkway from one building to the next, a floor up: a deck with a steel edge, and where it is covered glass walls under a flat roof (it springs from the buildings: nothing stands in the street)
      for (let i = 0; i + 1 < Q.length; i++) {
        const p = Q[i], q = Q[i + 1], l = Math.hypot(q[0] - p[0], q[1] - p[1]); if (l < 0.5) continue; const h2 = Math.atan2(q[0] - p[0], q[1] - p[1]), ux = (q[0] - p[0]) / l, uz = (q[1] - p[1]) / l, vx = uz, vz = -ux, x = (p[0] + q[0]) / 2, z = (p[1] + q[1]) / 2, ll = l + 0.3;
        CB.box(x, H - 0.3, z, w, 0.6, ll, h2, concL); MB.box(x, H - 0.3, z, w + 0.16, 0.34, ll, h2, steel);
        if (br.k === 'sky') { for (const sd of [-1, 1]) { GB.box(x + vx * sd * w / 2, H + 1.45, z + vz * sd * w / 2, 0.05, 2.9, ll, h2, white); for (let t = 1.2; t < l; t += 2.4) MB.box(p[0] + ux * t + vx * sd * w / 2, H + 1.45, p[1] + uz * t + vz * sd * w / 2, 0.09, 2.9, 0.09, h2, steel); } MB.box(x, H + 3.02, z, w + 0.4, 0.24, ll, h2, col(0xc9cdd0)); LB.box(x, H + 2.86, z, 0.3, 0.05, Math.max(1, l - 2), h2, white); }
        else for (const sd of [-1, 1]) { MB.box(x + vx * sd * w / 2, H + 1.1, z + vz * sd * w / 2, 0.06, 0.06, ll, h2, steel); GB.box(x + vx * sd * w / 2, H + 0.55, z + vz * sd * w / 2, 0.04, 1.05, ll, h2, white); }
      }
      continue;
    }
    CB.box(mx, H + 0.2, mz, w, 0.4, L, hd, concD);
    for (const sd of [-1, 1]) { MB.box(mx + rx * sd * (w / 2 + 0.12), H + 0.75, mz + rz * sd * (w / 2 + 0.12), 0.24, 2.1, L, hd, grey); for (let s = 1.5; s < L - 1; s += 3) MB.box(a[0] + dx * s + rx * sd * (w / 2 + 0.27), H + 0.75, a[1] + dz * s + rz * sd * (w / 2 + 0.27), 0.08, 2.0, 0.14, hd, grey); }
    for (const e of [a, c]) { const sg = e === a ? 1 : -1, ex = e[0] + dx * sg * 1.2, ez = e[1] + dz * sg * 1.2; CB.box(ex, H / 2, ez, w + 2.4, H, 2.4, hd, conc); for (const sd of [-1, 0, 1]) OBST.push({ x: ex + rx * sd * (w / 2), z: ez + rz * sd * (w / 2), r: 1.5 }); }
  }
  const along = (tr, s0, s1, step, fy) => {                // stations along a track: position, heading, the unit vector to the right, and how far above the line's own level it is there (fy)
    const out = [], n = Math.max(1, Math.ceil((s1 - s0) / step));
    for (let i = 0; i <= n; i++) { const s = s0 + (s1 - s0) * i / n, a = pointAt(tr.P, tr.cum, Math.max(0, s - 2.5)), b = pointAt(tr.P, tr.cum, Math.min(tr.len, s + 2.5)), p = pointAt(tr.P, tr.cum, s), h = hdgOf(a, b), r = rightOf(h); out.push({ s, x: p[0], z: p[1], h, rx: r[0], rz: r[1], y: fy ? fy(s) : 0 }); }
    return out;
  };
  const sweep = (pb, st, prof, colr, closed) => {          // pull a cross-section ([across, height] points) along the stations
    for (let i = 0; i + 1 < st.length; i++) { const A = st[i], B = st[i + 1]; for (let k = 0; k < prof.length - (closed ? 0 : 1); k++) { const p = prof[k], q = prof[(k + 1) % prof.length]; pb.quad([A.x + A.rx * p[0], p[1] + A.y, A.z + A.rz * p[0]], [B.x + B.rx * p[0], p[1] + B.y, B.z + B.rz * p[0]], [B.x + B.rx * q[0], q[1] + B.y, B.z + B.rz * q[0]], [A.x + A.rx * q[0], q[1] + A.y, A.z + A.rz * q[0]], colr); } }
  };
  const skirt = (pb, ring, y0, y1, colr) => { for (let i = 0; i < ring.length; i++) { const a = ring[i], b = ring[(i + 1) % ring.length]; pb.quad([a[0], y0, a[1]], [b[0], y0, b[1]], [b[0], y1, b[1]], [a[0], y1, a[1]], colr); } };

  // ----------------------------------------------------------------------------- open roofs on posts
  for (const c of D.canopies || []) {
    if (c.k === 'transit') {      // a bus station's canopy: a low hipped roof of dark timber on two rows of stout round columns
      const Q = pairs(c.pts), e1 = [Q[1][0] - Q[0][0], Q[1][1] - Q[0][1]], e2 = [Q[2][0] - Q[1][0], Q[2][1] - Q[1][1]], l1 = Math.hypot(e1[0], e1[1]), l2 = Math.hypot(e2[0], e2[1]), u = l1 >= l2 ? [e1[0] / l1, e1[1] / l1] : [e2[0] / l2, e2[1] / l2], v = [u[1], -u[0]], L = Math.max(l1, l2), W = Math.min(l1, l2);
      let cx = 0, cz = 0; for (const p of Q) { cx += p[0] / Q.length; cz += p[1] / Q.length; }
      const eave = CURB + c.h, ridge = eave + 1.5, hl = L / 2 + 0.8, hw = W / 2 + 0.8, rl = Math.max(0.5, L / 2 - W / 2), pt = (su, sv, y) => [cx + u[0] * su + v[0] * sv, y, cz + u[1] * su + v[1] * sv], brown = col(0x4a3426), soff = col(0x7a5a3c);
      CB.quad(pt(-hl, hw, eave), pt(hl, hw, eave), pt(rl, 0, ridge), pt(-rl, 0, ridge), brown); CB.quad(pt(hl, -hw, eave), pt(-hl, -hw, eave), pt(-rl, 0, ridge), pt(rl, 0, ridge), brown);
      CB.tri(pt(hl, hw, eave), pt(hl, -hw, eave), pt(rl, 0, ridge), brown); CB.tri(pt(-hl, -hw, eave), pt(-hl, hw, eave), pt(-rl, 0, ridge), brown);
      CB.quad(pt(-hl, -hw, eave - 0.03), pt(hl, -hw, eave - 0.03), pt(hl, hw, eave - 0.03), pt(-hl, hw, eave - 0.03), soff);
      const nc = Math.max(1, Math.round((L - 2.4) / 6)); for (let k = 0; k <= nc; k++) for (const sd of [-1, 1]) { const p = pt(-L / 2 + 1.2 + (L - 2.4) * k / nc, sd * (W / 2 - 0.9), 0); CB.cyl(p[0], CURB, p[2], 0.34, c.h, concL); OBST.push({ x: p[0], z: p[2], r: 0.5 }); }
      LB.box(cx, eave - 0.08, cz, 0.3, 0.05, Math.max(1, L - 4), Math.atan2(u[0], u[1]), white);
      continue;
    }
    const ring = pairs(c.pts), y = CURB + c.h, fuel = c.k === 'fuel', th = fuel ? 0.9 : c.k === 'carport' ? 0.16 : 0.26;
    const top = flatGeom([[c.pts]], y + th, 1 / 4), under = flatGeom([[c.pts]], y, 1 / 4), m = std({ color: fuel ? 0xf4f4f1 : c.k === 'carport' ? 0x8d9299 : 0xd9dcdf, roughness: 0.6, metalness: 0.15, side: DSm });
    for (const g of [top, under]) { const o = new THREE.Mesh(g, m); o.castShadow = true; o.receiveShadow = true; world.add(o); }
    let cx = 0, cz = 0; for (const p of ring) { cx += p[0]; cz += p[1]; } cx /= ring.length; cz /= ring.length;
    skirt(CB, ring, y, y + th, fuel ? white : concL); if (fuel) skirt(MB, ring.map(p => [cx + (p[0] - cx) * 1.004, cz + (p[1] - cz) * 1.004]), y + 0.28, y + 0.5, col(0x2a62b8));
    let last = null, n = 0;
    for (const p of ring) { if (last && Math.hypot(p[0] - last[0], p[1] - last[1]) < (fuel ? 9 : 4.5)) continue; if (n++ >= 12) break; last = p; const d = Math.hypot(cx - p[0], cz - p[1]) || 1, k = Math.min(fuel ? 3.2 : 0.5, d * 0.4), x = p[0] + (cx - p[0]) / d * k, z = p[1] + (cz - p[1]) / d * k; if (onRoad(x, z) && !fuel) continue; (fuel ? CB : MB).cyl(x, CURB, z, fuel ? 0.3 : 0.09, c.h, fuel ? white : steel); OBST.push({ x, z, r: fuel ? 0.5 : 0.25 }); }
    if (fuel) LB.box(cx, y - 0.03, cz, 2.2, 0.05, 2.2, 0, white);
  }

  // ----------------------------------------------------------------------------- the railway
  if (D.rail) {
    const R = D.rail, H = R.h, T = R.tracks.map(t => { const P = pairs(t), cum = cumLen(P); return { P, cum, len: cum[cum.length - 1] }; });
    const TOP = H - 0.22;        // top of the deck; the rails stand on it
    // A line that climbs (R.prof: [distance along a track, height of the rails] points): dH(s) is how far below or above the level H it is at s.
    const PROF = R.prof || null, Hat = s => { if (!PROF) return H; let i = 1; while (i < PROF.length - 1 && PROF[i][0] < s) i++; const a = PROF[i - 1], b = PROF[i]; return a[1] + (b[1] - a[1]) * clamp((s - a[0]) / Math.max(1e-6, b[0] - a[0]), 0, 1); }, dH = PROF ? s => Hat(s) - H : null;
    // the deck under each track: a slab with low walls on a box girder
    const deck = [[-2.2, TOP + 0.85], [-2.02, TOP + 0.85], [-2.02, TOP], [2.02, TOP], [2.02, TOP + 0.85], [2.2, TOP + 0.85], [2.2, TOP - 0.42], [1.45, TOP - 0.46], [0.85, TOP - 1.9], [-0.85, TOP - 1.9], [-1.45, TOP - 0.46], [-2.2, TOP - 0.42]];
    for (const tr of T) {
      const st = along(tr, 0, tr.len, 8, dH); sweep(CB, st, deck, conc, true);
      if (PROF) for (let i = 0; i + 1 < st.length; i++) { const a = st[i], b = st[i + 1]; if (Hat(a.s) > 4.7 && Hat(b.s) > 4.7) continue; for (const sd of [-1.5, 1.5]) CB.quad([a.x + a.rx * sd, -0.1, a.z + a.rz * sd], [b.x + b.rx * sd, -0.1, b.z + b.rz * sd], [b.x + b.rx * sd, TOP - 0.4 + b.y, b.z + b.rz * sd], [a.x + a.rx * sd, TOP - 0.4 + a.y, a.z + a.rz * sd], concD); }      // where the line is low it lies on a solid base
      for (const g of [-0.7175, 0.7175]) sweep(MB, st, [[g - 0.035, H - 0.2], [g - 0.035, H], [g + 0.035, H], [g + 0.035, H - 0.2]], col(0x6d7279), false);
      sweep(CB, st, [[-1.25, TOP + 0.02], [-1.25, TOP + 0.1], [1.25, TOP + 0.1], [1.25, TOP + 0.02]], concD, false);          // the track slab
      if (!R.side) { const e0 = st[0]; CB.box(e0.x, TOP + 0.6, e0.z, 2.6, 1.2, 0.9, e0.h * D2R, concD); MB.box(e0.x, TOP + 0.9, e0.z, 1.9, 0.5, 1.1, e0.h * D2R, col(0xb8322a)); }   // buffer stop (not where the line goes on into a tunnel)
    }
    // piers: a column with a cross beam the girders rest on
    for (const [x, z, h, w, hl] of R.piers) {
      const Hp = hl || H; CB.box(x, (Hp - 3.3) / 2, z, 2.1, Hp - 3.3, 1.5, h * D2R, concL); CB.box(x, Hp - 2.7, z, Math.max(4.6, w), 1.5, 1.9, h * D2R, concL);
      CB.box(x, 0.2, z, 2.9, 0.4, 2.3, h * D2R, concD); if (Math.abs(x) < D.bbox[2] + 60) OBST.push({ x, z, r: 1.35 });
    }
    // overhead line: poles between the tracks where they run close, arms over each, and the wire
    const A = T[0], B = T[1], near = s => { const p = pointAt(A.P, A.cum, s); let bd = 1e9, bq = null; for (let u = Math.max(0, s - 40); u <= Math.min(B.len, s + 40); u += 2) { const q = pointAt(B.P, B.cum, u), d = Math.hypot(q[0] - p[0], q[1] - p[1]); if (d < bd) { bd = d; bq = q; } } return { p, q: bq, d: bd }; };
    for (const tr of T) sweep(MB, along(tr, 0, tr.len, 16, dH), [[-0.025, H + 5.3], [0.025, H + 5.3], [0.025, H + 5.36], [-0.025, H + 5.36]], dark, true);
    // the platforms: one between the tracks, or one on each side of them
    const PLATS = (R.platforms || [R.platform]), platAll = [].concat(...PLATS.map(pairs)), PY = H + 0.36, sOf = p => { let bs = 0, bd = 1e9; for (let s = 0; s <= A.len; s += 2) { const q = pointAt(A.P, A.cum, s), d = Math.hypot(q[0] - p[0], q[1] - p[1]); if (d < bd) { bd = d; bs = s; } } return bs; }, sA = platAll.map(sOf), s0 = Math.min(...sA), s1 = Math.max(...sA);
    const sFine = p => { const c = sOf(p); let bs = c, bd = 1e9; for (let s = Math.max(0, c - 2); s <= Math.min(A.len, c + 2); s += 0.1) { const q = pointAt(A.P, A.cum, s), d = Math.hypot(q[0] - p[0], q[1] - p[1]); if (d < bd) { bd = d; bs = s; } } return bs; }, dyAt = PROF ? (x, z) => dH(sFine([x, z])) : () => 0;      // how far above the level H the line is abreast of a point
    for (let s = 30; s < A.len - 10; s += 42) { if (s > s0 - 12 && s < s1 + 12) continue; const n = near(s), mx = (n.p[0] + n.q[0]) / 2, mz = (n.p[1] + n.q[1]) / 2, h = n.p[2], two = n.d > 2 && n.d < 9, y = dH ? dH(s) : 0; if (!two && n.d >= 9) continue; MB.cyl(mx, TOP + y, mz, 0.13, 6.4, steel); MB.box(mx, H + 5.75 + y, mz, Math.max(4.4, n.d + 0.6), 0.1, 0.1, h * D2R, steel); }
    const platMat = std({ map: TX.concrete, color: 0xdedbd2, roughness: 0.85, side: DSm }), underMat = std({ color: 0xa9a69e, roughness: 0.95, side: DSm });
    const tilt = g => { if (PROF) { const q = g.attributes.position; for (let i = 0; i < q.count; i++) q.setY(i, q.getY(i) + dyAt(q.getX(i), q.getZ(i))); q.needsUpdate = true; g.computeVertexNormals(); } return g; };      // a flat piece laid on the slope of the line
    for (const ring of PLATS) {
      const pm = new THREE.Mesh(tilt(flatGeom([[ring]], PY, 1 / 3.2)), platMat); pm.receiveShadow = true; pm.castShadow = true; world.add(pm);
      if (!PROF) { const pu = new THREE.Mesh(flatGeom([[ring]], TOP - 0.42, 1 / 3.2), underMat); pu.castShadow = true; world.add(pu); skirt(CB, pairs(ring), TOP - 0.42, PY, concL); }
      else { const Q = pairs(ring), pu = new THREE.Mesh(tilt(flatGeom([[ring]], TOP - 0.42, 1 / 3.2)), underMat); pu.castShadow = true; world.add(pu);      // on a climbing line: its edge follows the slope, and where it is low it stands on the ground
        for (let i = 0; i < Q.length; i++) { const p = Q[i], q = Q[(i + 1) % Q.length], n = Math.max(1, Math.ceil(Math.hypot(q[0] - p[0], q[1] - p[1]) / 6)); for (let k = 0; k < n; k++) { const a = [lerp(p[0], q[0], k / n), lerp(p[1], q[1], k / n)], b = [lerp(p[0], q[0], (k + 1) / n), lerp(p[1], q[1], (k + 1) / n)], ya = dyAt(a[0], a[1]), yb = dyAt(b[0], b[1]), low = H + Math.min(ya, yb) < 4.7, la = low ? -0.1 : TOP - 0.42 + ya, lb = low ? -0.1 : TOP - 0.42 + yb; CB.quad([a[0], la, a[1]], [b[0], lb, b[1]], [b[0], PY + yb, b[1]], [a[0], PY + ya, a[1]], concL); } } }
    }
    // what stands on a platform, along its middle line (mid: points with the platform's width there; sides: which of its edges a track runs along):
    // the yellow strip along each such edge, the canopy on a row of columns, lamps, benches and the name boards
    const edge = new QB(), nb = new QB(), CY = PY + 4.7;
    const furnish = (mid, sides, half) => {
      for (const m of mid) m.y = PROF ? dH(m.s) : 0;
      for (let i = 0; i + 1 < mid.length; i++) for (const sd of sides) { const a = mid[i], b = mid[i + 1], ra = rightOf(a.h), rb = rightOf(b.h), o0 = sd * (a.w / 2 - 0.12), o1 = sd * (a.w / 2 - 0.72), p0 = sd * (b.w / 2 - 0.12), p1 = sd * (b.w / 2 - 0.72); edge.quadUp([a.x + ra[0] * o0, PY + 0.012 + a.y, a.z + ra[1] * o0], [b.x + rb[0] * p0, PY + 0.012 + b.y, b.z + rb[1] * p0], [b.x + rb[0] * p1, PY + 0.012 + b.y, b.z + rb[1] * p1], [a.x + ra[0] * o1, PY + 0.012 + a.y, a.z + ra[1] * o1], [0, 0, 1, 1]); }
      const c0 = Math.floor(mid.length * 0.1), c1 = Math.ceil(mid.length * 0.9);
      for (let i = c0; i + 1 < c1; i++) {
        const a = mid[i], b = mid[i + 1], ra = rightOf(a.h), rb = rightOf(b.h), wa = Math.min(half, a.w / 2 - 0.3), wb = Math.min(half, b.w / 2 - 0.3), ya = CY + a.y, yb = CY + b.y;
        for (const sd of [-1, 1]) GB.quad([a.x, ya - 0.5, a.z], [b.x, yb - 0.5, b.z], [b.x + rb[0] * wb * sd, yb + 0.45, b.z + rb[1] * wb * sd], [a.x + ra[0] * wa * sd, ya + 0.45, a.z + ra[1] * wa * sd], white);     // a butterfly roof of glass
        for (const sd of [-1, 1]) MB.quad([a.x + ra[0] * wa * sd, ya + 0.4, a.z + ra[1] * wa * sd], [b.x + rb[0] * wb * sd, yb + 0.4, b.z + rb[1] * wb * sd], [b.x + rb[0] * wb * sd, yb + 0.56, b.z + rb[1] * wb * sd], [a.x + ra[0] * wa * sd, ya + 0.56, a.z + ra[1] * wa * sd], steel);
        MB.quad([a.x - ra[0] * 0.14, ya - 0.62, a.z - ra[1] * 0.14], [b.x - rb[0] * 0.14, yb - 0.62, b.z - rb[1] * 0.14], [b.x + rb[0] * 0.14, yb - 0.62, b.z + rb[1] * 0.14], [a.x + ra[0] * 0.14, ya - 0.62, a.z + ra[1] * 0.14], steel);
        if ((i - c0) % 3 === 0) { MB.cyl(a.x, PY + a.y, a.z, 0.13, CY - 0.55 - PY, steel); MB.box(a.x, ya - 0.05, a.z, wa * 2, 0.1, 0.12, a.h * D2R, steel); LB.box(a.x, ya - 0.7, a.z, 0.16, 0.05, 2.4, a.h * D2R, white); }
        if ((i - c0) % 6 === 3) { MB.box(a.x, PY + 0.24 + a.y, a.z, 0.5, 0.48, 1.7, a.h * D2R, col(0x6b4a2f)); }      // a bench
      }
      // station name boards, hung under the canopy and facing both ways along the platform
      for (const f of [0.22, 0.5, 0.78]) { const a = mid[Math.round((mid.length - 1) * f)]; for (const sd of sides) { const r = rightOf(a.h), x = a.x + r[0] * sd * (a.w / 2 - 1.2), z = a.z + r[1] * sd * (a.w / 2 - 1.2); nb.sign(x, PY + 2.75 + a.y, z, a.h + 90 * sd, 4.4, 0.55, [0, 0, 1, 1], 0.02); nb.sign(x, PY + 2.75 + a.y, z, a.h - 90 * sd, 4.4, 0.55, [0, 0, 1, 1], 0.02); MB.cyl(x, PY + 3.3 + a.y, z, 0.03, CY - PY - 3.4, steel); } }
    };
    if (!R.side) { const mid = []; for (let s = s0 + 3; s <= s1 - 3; s += 3) { const n = near(s); mid.push({ s, x: (n.p[0] + n.q[0]) / 2, z: (n.p[1] + n.q[1]) / 2, h: n.p[2], w: n.d - 3.1 }); } furnish(mid, [-1, 1], 4.3); }
    else for (const ring of PLATS) {      // a platform beside the line: how far to one side of the first track it lies, from its corners
      const lat = pairs(ring).map(p => { const q = pointAt(A.P, A.cum, sOf(p)), r = rightOf(q[2]); return (p[0] - q[0]) * r[0] + (p[1] - q[1]) * r[1]; }), lo = Math.min(...lat), hi = Math.max(...lat), ctr = (lo + hi) / 2, w = hi - lo, mid = [], sx = pairs(ring).map(sOf), a0 = Math.min(...sx), a1 = Math.max(...sx);
      const tk = T.map(tr => { const q = pointAt(A.P, A.cum, (a0 + a1) / 2), r = rightOf(q[2]); let bd = 1e9, bl = 0; for (let u = 0; u <= tr.len; u += 2) { const p = pointAt(tr.P, tr.cum, u), d = Math.hypot(p[0] - q[0], p[1] - q[1]); if (d < bd) { bd = d; bl = (p[0] - q[0]) * r[0] + (p[1] - q[1]) * r[1]; } } return bl; }), nearT = tk.reduce((b, v) => Math.abs(v - ctr) < Math.abs(b - ctr) ? v : b, tk[0]);
      for (let s = a0 + 3; s <= a1 - 3; s += 3) { const q = pointAt(A.P, A.cum, s), r = rightOf(q[2]); mid.push({ s, x: q[0] + r[0] * ctr, z: q[1] + r[1] * ctr, h: q[2], w: w + 0.24 }); }
      furnish(mid, [nearT < ctr ? -1 : 1], Math.min(2.7, w / 2 + 0.5));
    }
    edge.mesh(std({ color: 0xe9c53a, roughness: 0.8 }), { receive: true });
    const nameTex = (() => { const c = mkCanvas(1024, 128), g = c.getContext('2d'); g.fillStyle = '#1b2733'; g.fillRect(0, 0, 1024, 128); g.fillStyle = '#f4f6f7'; g.font = '700 74px system-ui,-apple-system,"Segoe UI",sans-serif'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(R.name || TOWN_NAME, 512, 68, 980); return texFrom(c); })();
    nb.mesh(new THREE.MeshBasicMaterial({ map: nameTex, toneMapped: false }), { receive: false });
    // where the line goes into the station building: a dark mouth in its wall, in a concrete frame
    for (const [x, z, h] of (R.mouths || [])) { const f = fwd(h), ry = h * D2R, Hm = H + dyAt(x, z); MB.box(x + f[0] * 0.05, Hm + 2.4, z + f[1] * 0.05, 4.3, 5.4, 0.08, ry, col(0x0c0d0f)); CB.box(x + f[0] * 0.12, Hm + 5.25, z + f[1] * 0.12, 5.3, 0.5, 0.24, ry, concL); for (const sd of [-1, 1]) { const r = rightOf(h); CB.box(x + f[0] * 0.12 + r[0] * sd * 2.4, Hm + 2.4, z + f[1] * 0.12 + r[1] * sd * 2.4, 0.5, 5.4, 0.24, ry, concL); } }
    // the stair houses at the end of a platform: glass in a grid of light steel from the street to above the canopy, on a low stone base, under a flat roof
    for (const hs of (R.houses || [])) {
      const ring = pairs(hs.pts), top = hs.h, sil = col(0xc9cdd0); skirt(GB, ring, CURB + 0.9, top, white); skirt(CB, ring, CURB, CURB + 0.9, col(0xcdb893)); skirt(MB, ring, top, top + 0.4, sil);
      for (let y = CURB + 0.9 + 3.3; y < top - 1; y += 3.3) skirt(MB, ring.map(p => p), y - 0.06, y + 0.06, sil);
      for (let i = 0; i < ring.length; i++) { const a = ring[i], b = ring[(i + 1) % ring.length], L = Math.hypot(b[0] - a[0], b[1] - a[1]), n = Math.max(1, Math.round(L / 2.2)); for (let k = 0; k < n; k++) MB.cyl(a[0] + (b[0] - a[0]) * k / n, CURB, a[1] + (b[1] - a[1]) * k / n, 0.06, top - CURB, sil); }
      const roof = new THREE.Mesh(flatGeom([[hs.pts]], top + 0.4, 1 / 4), std({ color: 0xcfd3d6, roughness: 0.6, side: DSm })); roof.castShadow = true; world.add(roof);
      let cx = 0, cz = 0; for (const p of ring) { cx += p[0]; cz += p[1]; } cx /= ring.length; cz /= ring.length; CB.box(cx, (top - 1.5) / 2, cz, 2.2, top - 1.5, 2.2, 0, concD);      /* the lift shaft inside */
    }
    // the ways up: stairs and escalators from the street, lift towers, and the glass halls at each end
    for (const [x0, z0, x1, z1, conv] of R.stairs) {
      const h = hdgOf([x0, z0], [x1, z1]), L = Math.hypot(x1 - x0, z1 - z0), PYs = PY + dyAt(x1, z1), slope = Math.atan2(PYs - CURB, L), len = Math.hypot(L, PYs - CURB), w = conv ? 1.25 : 2.1, mx = (x0 + x1) / 2, mz = (z0 + z1) / 2, my = (PYs + CURB) / 2;
      CB.box(mx, my - 0.22, mz, w, 0.4, len, h * D2R, conv ? col(0x3a3d43) : concL, -slope); const r = rightOf(h);
      for (const sd of [-1, 1]) GB.box(mx + r[0] * sd * w / 2, my + 0.45, mz + r[1] * sd * w / 2, 0.04, 0.95, len, h * D2R, white, -slope);
      for (const u of [0.33, 0.66]) { const px = x0 + (x1 - x0) * u, pz = z0 + (z1 - z0) * u, py = CURB + (PYs - CURB) * u; CB.box(px, (py - 0.4) / 2, pz, 0.5, py - 0.4, 0.5, h * D2R, concL); OBST.push({ x: px, z: pz, r: 0.5 }); }
    }
    for (const [x, z] of R.lifts) { GB.box(x, (PY + 2.9) / 2, z, 2.5, PY + 2.9, 2.5, A.P.length ? pointAt(A.P, A.cum, s0)[2] * D2R : 0, white); MB.box(x, PY + 3.0, z, 2.7, 0.22, 2.7, pointAt(A.P, A.cum, s0)[2] * D2R, steel); CB.box(x, (PY + 2.9) / 2, z, 1.5, PY + 2.8, 1.5, pointAt(A.P, A.cum, s0)[2] * D2R, concD); OBST.push({ x, z, r: 1.5 }); }
    for (const hall of R.halls) {
      const ring = pairs(hall); let hx = 0, hz = 0; for (const p of ring) { hx += p[0]; hz += p[1]; } const hh = PROF ? Math.min(4.4, H + dyAt(hx / ring.length, hz / ring.length) - 2.9) : 4.4;      // (under a deck that is low there, the hall is lower)
      skirt(GB, ring, CURB, CURB + hh, white); skirt(MB, ring, CURB + hh, CURB + hh + 0.5, steel); skirt(MB, ring, CURB, CURB + 0.35, steel);
      const roof = new THREE.Mesh(flatGeom([[hall]], CURB + hh + 0.5, 1 / 4), std({ color: 0xcfd3d6, roughness: 0.6, side: DSm })); roof.castShadow = true; world.add(roof);
      for (let i = 0; i < ring.length; i++) { const a = ring[i], b = ring[(i + 1) % ring.length], L = Math.hypot(b[0] - a[0], b[1] - a[1]), n = Math.max(1, Math.round(L / 3)); for (let k = 0; k < n; k++) { const x = a[0] + (b[0] - a[0]) * k / n, z = a[1] + (b[1] - a[1]) * k / n; MB.cyl(x, CURB, z, 0.07, hh, steel); } }
    }
    CB.mesh(std({ vertexColors: true, roughness: 0.9, side: DSm })); MB.mesh(std({ vertexColors: true, roughness: 0.45, metalness: 0.55, side: DSm }));

    // ----------------------------------------------------------------------------- the train: two cars, each of two halves, on one track and then the other
    const HL = 14.3, W = 2.65, body = new PB(), win = new PB(), lite = new PB(), bw = col(0xf2f4f5), grey = col(0x8f959c), teal = col(0x14808c), blue = col(0x2463a8), blk = col(0x15181c);
    {   // half a car, nose at +z; heights are above the top of the rail
      const z0 = -HL / 2, z1 = HL / 2 - 2.3, zn = HL / 2;
      body.box(0, 1.98, (z0 + z1) / 2, W, 2.94, z1 - z0, 0, bw); body.box(0, 0.33, (z0 + zn) / 2 - 0.2, W - 0.1, 0.42, zn - z0 - 0.5, 0, grey); body.box(0, 3.6, (z0 + z1) / 2 - 1, W - 0.7, 0.34, z1 - z0 - 3, 0, grey);
      body.box(0, 2.95, (z0 + z1) / 2, W + 0.02, 0.16, z1 - z0, 0, teal); body.box(0, 0.62, (z0 + z1) / 2, W + 0.02, 0.1, z1 - z0, 0, blue);
      body.box(0, 1.2, (z1 + zn) / 2, W, 1.38, zn - z1, 0, bw); body.box(0, 0.62, zn - 0.05, W - 0.5, 0.5, 0.3, 0, blk);                                       // the nose below the windscreen, and the coupler
      const yb = 1.89, yt = 3.45, hw = W / 2, nw = hw - 0.22;
      win.quad([-nw, yb, zn], [nw, yb, zn], [hw - 0.1, yt, z1], [-hw + 0.1, yt, z1], blk);                                                                    // windscreen
      for (const sx of [-1, 1]) body.tri([sx * hw, yb, z1], [sx * nw, yb, zn], [sx * (hw - 0.1), yt, z1], bw);
      for (const sx of [-1, 1]) {
        const x = sx * (W / 2 + 0.012);
        win.box(x, 2.16, (z0 + z1) / 2 + 0.3, 0.02, 1.16, z1 - z0 - 1.4, 0, blk);                                                                               // the band of windows
        for (const dz of [-3.3, 3.1]) { body.box(sx * (W / 2 + 0.02), 1.75, dz, 0.03, 2.5, 1.5, 0, col(0xdfe3e6)); win.box(sx * (W / 2 + 0.04), 2.2, dz - 0.36, 0.02, 1.2, 0.56, 0, blk); win.box(sx * (W / 2 + 0.04), 2.2, dz + 0.36, 0.02, 1.2, 0.56, 0, blk); }
        lite.box(sx * 0.82, 1.2, zn + 0.01, 0.32, 0.16, 0.04, 0, white);
      }
      for (const bz of [-3.6, 3.4]) body.box(0, 0.24, bz, 2.3, 0.46, 2.5, 0, blk);
      body.box(0, 3.95, z0 + 3.2, 1.3, 0.08, 1.7, 0, blk); body.box(0, 4.35, z0 + 3.2, 1.5, 0.06, 0.3, 0, blk); for (const sx of [-0.45, 0.45]) body.box(sx, 4.15, z0 + 3.2, 0.05, 0.42, 0.05, 0, blk, 0.5);       // pantograph
    }
    const bodyG = body.geom(), winG = win.geom(), liteG = lite.geom(), bodyMat = std({ vertexColors: true, roughness: 0.42, metalness: 0.3 }), winMat = std({ vertexColors: true, roughness: 0.12, metalness: 0.65, emissive: 0xffe6b8, emissiveIntensity: 0 }), headMat = std({ color: 0xffffff, emissive: 0xfff6e4, emissiveIntensity: 1.6 });
    const halves = [-1, 1, -1, 1].map((dir, k) => { const g = new THREE.Group(); for (const [geo, m] of [[bodyG, bodyMat], [winG, winMat], [liteG, headMat]]) { const o = new THREE.Mesh(geo, m); o.castShadow = geo === bodyG; o.receiveShadow = geo === bodyG; g.add(o); } g.rotation.order = 'YXZ'; world.add(g); return { g, dir, off: (k - 1.5) * (HL + 0.12) }; });
    NIGHT.hooks.push(t => { winMat.emissiveIntensity = t.night > 0 ? 1.1 : 0.12; lampMat.emissiveIntensity = t.night > 0 ? 2.4 : 0; headMat.emissiveIntensity = t.night > 0 ? 3 : 1.6; });
    const LEN = 4 * HL + 0.4, VMAX = 15.5, ACC = 0.85, stopAt = tr => clamp((s0 + s1) / 2 + (tr === A ? 0 : 0), LEN / 2 + 6, tr.len - 10);
    const train = { k: 0, tr: A, s: A.len + 40, v: 0, state: 'away', t: 3 + (TEST.train || 0), d: -1, o: 1 };      // d: which way along the track it comes in (-1 from out of town), o: which way it leaves
    const place = () => {
      const tr = train.tr, shown = train.state !== 'away';
      for (const hf of halves) { const s = train.s + hf.off; hf.g.visible = shown && s < tr.len - 1 && s > 1; if (!hf.g.visible) continue; const a = pointAt(tr.P, tr.cum, Math.max(0, s - 4.5)), b = pointAt(tr.P, tr.cum, Math.min(tr.len, s + 4.5)), h = hdgOf(a, b); hf.g.position.set((a[0] + b[0]) / 2, PROF ? Hat(s) : H, (a[1] + b[1]) / 2); hf.g.rotation.y = (h + (hf.dir < 0 ? 180 : 0)) * D2R; if (PROF) hf.g.rotation.x = (hf.dir < 0 ? 1 : -1) * Math.atan((Hat(s + 3) - Hat(s - 3)) / 6); }
    };
    updateRail = (dt, t) => {
      const tr = train.tr, goal = stopAt(tr);
      if (train.state === 'away') { train.t -= dt; if (train.t <= 0) { train.k++; train.tr = train.k % 2 ? A : B; const way = R.dirs ? R.dirs[train.k % 2 ? 0 : 1] : 0; train.d = way > 0 ? 1 : -1; train.o = way < 0 ? -1 : 1;   /* (through a station each track is run one way: in from the country and on into the tunnel, or out of the tunnel and away) */ train.s = train.d < 0 ? train.tr.len + LEN / 2 + 2 : -LEN / 2 - 2; train.v = VMAX; train.state = 'in'; } }
      else if (train.state === 'in') { const left = (goal - train.s) * train.d, vOk = Math.sqrt(Math.max(0.02, 2 * ACC * left)); train.v = Math.min(VMAX, vOk); train.s += train.d * train.v * dt; if (left < 0.15) { train.s = goal; train.v = 0; train.state = 'wait'; train.t = 24; } }
      else if (train.state === 'wait') { train.t -= dt; if (train.t <= 0) { train.state = 'out'; if (MODE === 'drive' && Math.hypot(P.x - halves[1].g.position.x, P.z - halves[1].g.position.z) < 160) chime([1397, 1397]); } }
      else { train.v = Math.min(VMAX, train.v + ACC * dt); train.s += train.o * train.v * dt; if (train.o > 0 ? train.s > tr.len + LEN / 2 + 4 : train.s < -LEN / 2 - 4) { train.state = 'away'; train.t = 26; } }
      place();
    };
    place();
  }
  GB.mesh(glassMat, { cast: false, receive: false }); LB.mesh(lampMat, { cast: false, receive: false });
  if (!D.rail) { CB.mesh(std({ vertexColors: true, roughness: 0.9, side: DSm })); MB.mesh(std({ vertexColors: true, roughness: 0.45, metalness: 0.55, side: DSm })); NIGHT.hooks.push(t => { lampMat.emissiveIntensity = t.night > 0 ? 2.4 : 0; }); }
}
