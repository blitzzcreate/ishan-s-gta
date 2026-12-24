// =====================================================================================
// Halls behind glass that one looks into from the street and does not enter: the lobby where the bridge over Bellevue Way arrives, the tall room of The Lodge, and the corner in Redmond whose two lowest floors stand back under the rest of the house. What is cut out of
// the walls of their houses for them (LIST, told as 37_twins.js tells it) is put back here: floor, walls, ceiling, bars, glass. The works of art that hang and stand in them: 55_art.js. What a car or a person runs into stays the outline of the house.
//   HALLS.cut(town)    [{ b: which house, cut: [[wall, from, to (m along it), up to which height], ...] }, ...]
//   HALLS.clad(b, i)   what the upper floors of a wall are made of, if it is something else than the rest of the house (it has no balconies then): { k: skin, c: its color, low: the color of the floor right over the street, if that is all glass }
//   HALLS.rubble(...)  a wall of field stone, stone by stone (40_square.js has it on the piers of The Lodge)
//   HALLS.build()      puts them there. HALLS.mesh(): when they are. HALLS.green: what grows before them, for 50_props.js
// =====================================================================================
const HALLS = TEST.nogate ? null : (() => {
  const LIST = {
    bellevue: [{ b: '161929514', cut: [[10, 0, 5.53, 99], [11, 0, 3.57, 99]] }, { b: '33106348', cut: [[3, 0.45, 9.75, 9.56]] }],
    redmond: [{ b: '1024338988', cut: [[4, 7.6, 13.22, 7.7], [5, 0, 8.0, 7.7]] }, { b: '533397114', cut: [[1, 0, 1.71, 99], [2, 0, 7.92, 99]] }]
  };
  const green = [], Y = CURB, hex = c => col(PLACES.hex(c)), dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
  // a flat piece of anything, seen from the side `out` points to
  const face = (B, L, c, out) => { let n = normalOf(L[0], L[1], L[2]); if (dot(n, out) < 0) { L = [...L].reverse(); n = n.map(v => -v); } B.flat(L, n, c); };
  // What stands inside (52_railway.js uses it too): a batch of its own, B, lit by the lamps of its hall, which is worked out here for each corner, a little by day and more at night. tone: the color of that light, if it is not as warm as in a lobby
  //   hall(amb, lamps)   whatever is put in from here on stands in a hall that is as light as amb without any lamp, and has these: [[x, y, z, how strong, how far it reaches], ...]
  //   sheet, level       flat pieces in squares of about so many meters (step), so that the light can change over them: a wall from corner a along u and up v, seen from the side `out` points to; a floor (up: 1) or a ceiling (-1) with any corners P, none of them turned inward
  //   mesh()             when all of it is there
  function inside(tone = [1, 1, 1]) {
    const B = new PB('matte'), SPAN = [], LIGHT = { value: new THREE.Vector3() }, on = t => LIGHT.value.set(...(t.night >= 1 ? [1.30, 1.00, 0.68] : t.night > 0 ? [0.86, 0.70, 0.52] : [0.66, 0.59, 0.49]).map((v, k) => v * tone[k]));
    return {
      B, hall(amb, lamps) { SPAN.push([B.p.length / 3, amb, lamps]); },
      sheet(a, u, v, c, out, step = 1.3) { const U = Math.max(1, Math.round(Math.hypot(...u) / step)), V = Math.max(1, Math.round(Math.hypot(...v) / step)), P = (i, k) => a.map((q, e) => q + u[e] * i / U + v[e] * k / V); for (let i = 0; i < U; i++) for (let k = 0; k < V; k++) face(B, [P(i, k), P(i + 1, k), P(i + 1, k + 1), P(i, k + 1)], c, out); },
      level(P, y, up, c, step = 1.3) {
        const xs = P.map(p => p[0]), zs = P.map(p => p[1]), x0 = Math.min(...xs), z0 = Math.min(...zs), U = Math.max(1, Math.round((Math.max(...xs) - x0) / step)), V = Math.max(1, Math.round((Math.max(...zs) - z0) / step)), du = (Math.max(...xs) - x0) / U, dv = (Math.max(...zs) - z0) / V, sg = polyArea(P) > 0 ? 1 : -1;
        for (let i = 0; i < U; i++) for (let k = 0; k < V; k++) {
          let Q = [[x0 + du * i, z0 + dv * k], [x0 + du * i, z0 + dv * (k + 1)], [x0 + du * (i + 1), z0 + dv * (k + 1)], [x0 + du * (i + 1), z0 + dv * k]]; for (let e = 0; e < P.length && Q.length; e++) { const a = P[e], b = P[(e + 1) % P.length], off = q => ((b[0] - a[0]) * (q[1] - a[1]) - (b[1] - a[1]) * (q[0] - a[0])) * sg, R = []; for (let j = 0; j < Q.length; j++) { const p = Q[j], q = Q[(j + 1) % Q.length], dp = off(p), dq = off(q); if (dp >= 0) R.push(p); if (dp >= 0 !== dq >= 0) { const t = dp / (dp - dq); R.push([p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t]); } } Q = R; }
          if (Q.length > 2 && Math.abs(polyArea(Q)) > 1e-3) { const L = Q.map(q => [q[0], y, q[1]]); B.flat(up > 0 ? L : L.reverse(), [0, up, 0], c); }
        }
      },
      mesh() {
        const n = B.p.length / 3; if (!n) return; const g = B.geom(true), P = B.p.a, N = B.n.a, lit = new Float32Array(n); SPAN.forEach(([i0, amb, lamps], k) => { const i1 = k + 1 < SPAN.length ? SPAN[k + 1][0] : n; for (let i = i0; i < i1; i++) { let s = amb; for (const [x, y, z, w, r] of lamps) { const d = [x - P[i * 3], y - P[i * 3 + 1], z - P[i * 3 + 2]], l = Math.hypot(...d) || 1, c = (d[0] * N[i * 3] + d[1] * N[i * 3 + 1] + d[2] * N[i * 3 + 2]) / l; if (c > 0) s += w * c / (1 + l * l / (r * r)); } lit[i] = s; } });
        g.setAttribute('lit', new THREE.BufferAttribute(lit, 1)); const mat = solidMat({ indoor: 1, envMapIntensity: 0.4 }), f = mat.onBeforeCompile;      // (only a part of the sky gets in there)
         mat.onBeforeCompile = sh => { f(sh); sh.uniforms.uSpotS = LIGHT; }; NIGHT.hooks.push(on); on(TOD); bySquare(slim(g), mat, { sq: SQ, cell: 192, far: 420 });
      }
    };
  }
  const ROOM = inside(), IN = ROOM.B, { sheet, level } = ROOM;
  // a slab with any corners: its top, its underside, its edges
  const slab = (P, y0, y1, top, c) => { level(P, y1, 1, top); level(P, y0, -1, c); const m = [0, 1].map(k => P.reduce((s, p) => s + p[k], 0) / P.length); P.forEach((a, i) => { const b = P[(i + 1) % P.length]; face(IN, [[a[0], y0, a[1]], [b[0], y0, b[1]], [b[0], y1, b[1]], [a[0], y1, a[1]]], c, [(a[0] + b[0]) / 2 - m[0], 0, (a[1] + b[1]) / 2 - m[1]]); }); };
  // a bar from one spot to another
  const bar = (B, a, b, w, h, c) => { const d = [b[0] - a[0], b[1] - a[1], b[2] - a[2]], l = Math.hypot(...d); B.box((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, (a[2] + b[2]) / 2, w, h, l, Math.atan2(d[0], d[2]), c, -Math.asin(clamp(d[1] / l, -1, 1))); };
  // glass between bars of steel along a line on the ground, seen from its left side (as the walls of a house are: wallOf). S: where its upright bars stand (m along it), R: how high its level ones lie, open(j, r): fields without a pane
  const glazed = (a, b, S, R, c, open, w = [0.10, 0.20]) => {
    const W = wallOf([a, b], 0), y0 = R[0], y1 = R[R.length - 1], V = (s, y) => { const p = W.at(s); return [p[0], Y + y, p[1]]; }; TRIM.as('pmetal', 0.42);
    for (const s of S) { const p = W.at(s, -0.05); TRIM.box(p[0], Y + (y0 + y1) / 2, p[1], w[0], y1 - y0, w[1], W.ry, c); } for (const y of R) { const p = W.at((S[0] + S[S.length - 1]) / 2, -0.05); TRIM.box(p[0], Y + y, p[1], S[S.length - 1] - S[0], w[0], w[1] * 0.8, W.ry, c); }
    SEE.as('glass'); for (let j = 0; j + 1 < S.length; j++) for (let r = 0; r + 1 < R.length; r++) if (!open || !open(j, r)) SEE.quad(V(S[j], R[r]), V(S[j], R[r + 1]), V(S[j + 1], R[r + 1]), V(S[j + 1], R[r]), col(0xd4dcda));
  };
  const split = (L, n) => Array.from({ length: n + 1 }, (_, i) => clamp(L * i / n, 0.06, L - 0.06));
  // a rail of glass along a line, with a round bar of steel over it
  const rail = (P, y, c) => { for (let i = 0; i + 1 < P.length; i++) { const a = P[i], b = P[i + 1]; SEE.as('glass').quad([a[0], y + 0.06, a[1]], [a[0], y + 1.02, a[1]], [b[0], y + 1.02, b[1]], [b[0], y + 0.06, b[1]], col(0xd4dcda)); IN.as('steel', 0.35).pipe([[a[0], y + 1.06, a[1]], [b[0], y + 1.06, b[1]]], 0.028, c, 6); } };
  // a passage in a wall that leads farther into the house: dark at its sides, light at its end, in a frame. a, b: its lower corners (so far before the wall that it covers it), out: where it looks
  const passage = (a, b, y0, y1, out, c, frame) => {
    const m = [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2], L = Math.hypot(b[0] - a[0], b[1] - a[1]), P = (t, y, o = 0.02) => [lerp(a[0], b[0], t) + out[0] * o, y, lerp(a[1], b[1], t) + out[2] * o]; IN.as('matte'); face(IN, [P(0, y0), P(1, y0), P(1, y1), P(0, y1)], shade(c, 0.45), out); IN.as('light'); face(IN, [P(0.2, y0 + 0.28, 0.03), P(0.8, y0 + 0.28, 0.03), P(0.8, y1 - 0.5, 0.03), P(0.2, y1 - 0.5, 0.03)], shade(c, 0.8), out);
    IN.as('pmetal', 0.4); for (const t of [0, 1]) bar(IN, P(t, y0, 0.05), P(t, y1 + 0.06, 0.05), 0.14, 0.14, frame); bar(IN, P(0, y1, 0.05), P(1, y1, 0.05), 0.14, 0.14, frame);
  };
  // field stone on a flat piece of wall, from corner a along u and up v, seen from the side `out` points to: every stone a piece with corners of its own that stands out a little from the mortar, no two courses level. size: how large they are on the average (m)
  const FIELD = ['#9a7760', '#b08d72', '#7d5f4c', '#8b7060', '#a27f66', '#86695a'];
  function rubble(B, a, u, v, out, size, seed) {
    const W = Math.hypot(...u), H = Math.hypot(...v), U = u.map(q => q / W), V = v.map(q => q / H), r = mulberry(seed), nx = Math.max(1, Math.round(W / size)), ny = Math.max(1, Math.round(H / size / 0.82)), S = [], at = (x, y, o) => a.map((q, e) => q + U[e] * x + V[e] * y + out[e] * o), back = dot([U[1] * V[2] - U[2] * V[1], U[2] * V[0] - U[0] * V[2], U[0] * V[1] - U[1] * V[0]], out) < 0;
    B.as('conc'); face(B, [at(0, 0, 0), at(W, 0, 0), at(W, H, 0), at(0, H, 0)], hex('#5d5048'), out); B.as('stone', 0.78); for (let j = -1; j <= ny; j++) for (let i = -1; i <= nx; i++) S.push([(i + 0.5 + (r() - 0.5) * 0.95 + (j & 1 ? 0.25 : -0.25)) * W / nx, (j + 0.5 + (r() - 0.5) * 0.95) * H / ny]);
    for (const p of S) {
      let Q = [[0, 0], [W, 0], [W, H], [0, H]]; for (const q of S) { const dx = q[0] - p[0], dy = q[1] - p[1], l = Math.hypot(dx, dy); if (q === p || l > size * 3 || !Q.length) continue; const m = (p[0] + q[0]) / 2 * dx + (p[1] + q[1]) / 2 * dy - 0.009 * l, off = k => m - k[0] * dx - k[1] * dy, R = []; for (let i = 0; i < Q.length; i++) { const e = Q[i], f = Q[(i + 1) % Q.length], de = off(e), df = off(f); if (de >= 0) R.push(e); if (de >= 0 !== df >= 0) R.push([lerp(e[0], f[0], de / (de - df)), lerp(e[1], f[1], de / (de - df))]); } Q = R; }
      if (Q.length < 3 || Math.abs(polyArea(Q)) < size * size * 0.03) continue; const h = 0.016 + 0.03 * r(), c = shade(sober(FIELD[Math.floor(r() * FIELD.length)]), 0.82 + 0.34 * r()), m = [0, 1].map(k => Q.reduce((s, q) => s + q[k], 0) / Q.length), I = Q.map(q => { const l = Math.hypot(q[0] - m[0], q[1] - m[1]) || 1, k = Math.max(0.6, 1 - 0.022 / l); return [m[0] + (q[0] - m[0]) * k, m[1] + (q[1] - m[1]) * k]; }), top = I.map(q => at(q[0], q[1], h));
      B.flat(back ? top.reverse() : top, out, c); Q.forEach((q, i) => { const k = (i + 1) % Q.length, f = Q[k], n = [q[1] - f[1], f[0] - q[0]], l = Math.hypot(...n) || 1; if (l > 0.02) face(B, [at(q[0], q[1], 0), at(f[0], f[1], 0), at(I[k][0], I[k][1], h), at(I[i][0], I[i][1], h)], c, U.map((e, j) => (e * -n[0] - V[j] * n[1]) / l * 0.8 + out[j] * 0.6)); });
    }
  }
  const lamp = (x, y, z, r = 0.16) => GLOW.turn(x, y, z, [[0, 0], [r, 0], [r, 0.02]], hex('#fff0d2'), 14);      // one set into a ceiling

  // ----------------------------------------------------------------------------- the lobby at Lincoln Square: glass from the sidewalk to over the roof where the bridge comes in, a landing behind it that leads along the wall to a gallery, two round columns
  function lobby() {
    ROOM.hall(0.30, [[-184.6, 14.0, 218.9, 1.0, 5], [-183.6, 14.0, 225.2, 0.9, 5], [-182.4, 13.6, 222.0, 0.8, 5], [-187.6, 13.9, 220.4, 0.7, 5], [-187.6, 13.9, 224.2, 0.7, 5], [-184.6, 14.0, 214.8, 0.9, 5], [-182.0, 5.9, 217.4, 0.55, 2.2], [-182.0, 5.9, 220.5, 0.55, 2.2], [-182.0, 5.9, 223.6, 0.55, 2.2], [-184.8, 5.9, 214.1, 0.5, 2.2], [-187.0, 0.7, 220.4, 0.35, 1.2], [-187.0, 0.7, 223.6, 0.35, 1.2], [-191.0, 23.6, 219.0, 0.9, 6], [-189.6, 16.0, 217.0, 0.5, 4], [-191.0, 16.0, 222.5, 0.5, 4], [-185.0, 23.6, 214.6, 0.8, 5]]);
    const F = [[-191.17, 224.20], [-189.71, 218.87], [-188.60, 215.48]], x0 = -188.6, x1 = -180.6, z0 = 213.0, z1 = 226.0, H = 14.2, top = Y + H, steel = hex('#8b9195'), wall = hex('#e6dcc6'), base = hex('#a8957a'), stone = hex('#bca78b'), white = hex('#dcdad4'), deck = hex('#c9c4ba');
    for (const P of [[F[0], F[1], F[2], [x0, 225.1]], [[x0, z0], [x1, z0], [x1, z1], [x0, z1]]]) { IN.as('marble', 0.15); level(P, Y + 0.02, 1, stone, 1.1); IN.as('matte'); level(P, top, -1, white, 1.6); }
    IN.as('matte'); sheet([x1, Y, z0], [0, 0, z1 - z0], [0, H, 0], wall, [-1, 0, 0]); sheet([x0, Y, z0], [x1 - x0, 0, 0], [0, H, 0], wall, [0, 0, 1]); sheet([x0, Y, z1], [x1 - x0, 0, 0], [0, H, 0], wall, [0, 0, -1]); sheet([F[0][0] + 0.12, Y, F[0][1] - 0.12], [x0 - F[0][0] - 0.12, 0, 225.1 - F[0][1] + 0.12], [0, H, 0], wall, [0.34, 0, -0.94]);
    IN.as('stone', 0.4); bar(IN, [x1 - 0.03, Y + 0.16, z0], [x1 - 0.03, Y + 0.16, z1], 0.05, 0.32, base); for (const z of [z0 + 0.03, z1 - 0.03]) bar(IN, [x0, Y + 0.16, z], [x1, Y + 0.16, z], 0.05, 0.32, base);
    // where the bridge arrives (6.2 m up), along the southern wall and across the back
    const y1 = Y + 6.21, y0 = y1 - 0.26; IN.as('stone', 0.5); for (const P of [[[-190.28, 221.2], [-189.66, 218.87], [-188.92, 216.6], [-187.0, 216.6], [-187.0, 221.2]], [[-188.88, 216.6], [-188.55, 215.5], [-188.55, z0], [-187.0, z0], [-187.0, 216.6]], [[-187.0, z0], [x1, z0], [x1, 215.0], [-187.0, 215.0]], [[-182.4, 215.0], [x1, 215.0], [x1, z1], [-182.4, z1]]]) slab(P, y0, y1, deck, white);
    rail([[-190.2, 221.12], [-187.08, 221.12], [-187.08, 215.08], [-182.48, 215.08], [-182.48, z1]], y1, steel);
    for (const [a, b] of [[217.0, 219.4], [221.6, 224.0]]) passage([x1, a], [x1, b], y1, y1 + 2.7, [-1, 0, 0], hex('#8a6f50'), hex('#3d342c')); passage([-186.2, z0], [-183.0, z0], Y + 0.02, Y + 3.0, [0, 0, 1], hex('#8a6f50'), hex('#3d342c')); passage([-186.0, z0], [-184.0, z0], y1, y1 + 2.7, [0, 0, 1], hex('#8a6f50'), hex('#3d342c'));
    IN.as('pmetal', 0.32); for (const z of [219.95, 224.05]) IN.turn(-186.55, Y, z, [[0.30, 0], ...[0.6, 1.4, 2.6, 4.2, 6.2, 8.6, 11.2].map(y => [0.30, y]), [0.30, H]], hex('#9a7a58'), 20); IN.as('matte'); for (const z of [219.95, 224.05]) IN.turn(-186.55, Y + 3.0, z, [[0.303, 0], [0.303, 0.012]], hex('#4a3a2b'), 20); IN.as('pmetal', 0.5); for (const z of [214.2, 216.9, 219.7, 225.1]) IN.box((x0 + x1) / 2 - 0.6, top - 0.2, z, 9.4, 0.4, 0.16, 0, steel);
    for (const [x, z] of [[-184.6, 215.5], [-184.6, 218.6], [-182.0, 220.6], [-182.0, 223.6], [-187.8, 222.2]]) lamp(x, top - 0.03, z); for (const z of [217.4, 220.5, 223.6]) lamp(-182.0, y0 - 0.02, z, 0.09);
    // The glass goes on past the roof of the brick house, 25 m in all (82 feet in life). Over the ceiling of the hall there is only a light wall close behind it; at the sides it begins at that roof
    const roof = 17.4, up = 24.5, R = [0.04, 3.0, 6.1, 9.76, 12.0, H, 16.8, 19.4, 21.95, up], RS = [roof, 19.4, 21.95, up], bar1 = [0.11, 0.24], E = [-181.0, 215.48], K = [-181.0, 222.2], L = [-188.34, 223.6]; glazed(F[0], F[1], split(5.53, 3), R, steel, (j, r) => j === 2 && r === 2, bar1); glazed(F[1], F[2], split(3.57, 2), R, steel, (j, r) => j === 0 && r === 2, bar1); glazed(F[2], E, split(7.6, 4), RS, steel, null, bar1); glazed(L, F[0], split(2.89, 2), RS, steel, null, bar1);
    IN.as('matte'); for (const [a, b, y] of [[F[0], F[1], H + 0.06], [F[1], F[2], H + 0.06], [F[2], E, roof], [L, F[0], roof]]) { const W = wallOf([a, b], 0), p = W.at(0, -0.9), q = W.at(W.L, -0.9); sheet([p[0], Y + y, p[1]], [q[0] - p[0], 0, q[1] - p[1]], [0, up - y, 0], wall, [W.nx, 0, W.nz]); const m = W.at(W.L / 2, -0.12); TRIM.as('pmetal', 0.42).box(m[0], Y + up + 0.30, m[1], W.L + 0.14, 0.62, 0.62, W.ry, steel); }
    TRIM.as('matte'); for (const P of [[F[0], F[1], F[2], E], [F[0], E, K, L]]) face(TRIM, P.map(p => [p[0], Y + up + 0.45, p[1]]), hex('#8f9294'), [0, 1, 0]); { const W = wallOf([E, K], 0); face(TRIM.as('w_panel'), [[E[0], Y + roof, E[1]], [K[0], Y + roof, K[1]], [K[0], Y + up + 0.6, K[1]], [E[0], Y + up + 0.6, E[1]]], hex('#b9b6ae'), [W.nx, 0, W.nz]); } for (const [a, b] of [[F[0], F[1]], [F[1], F[2]]]) LMAP.spill(a, b, [0.80, 0.64, 0.44]);
  }

  // ----------------------------------------------------------------------------- the hall of The Lodge (its porch of timber, the stone piers: 40_square.js): brick on one side, yellow plaster on the other, a ceiling of boards on beams, and at its far end the chimney of field stone with the fire
  function lodge() {
    const T = (x, y) => BELSQ.at(x, y), G = (x, y, z) => { const p = T(x, y); return [p[0], Y + z, p[1]]; }, co = Math.cos(BELSQ.h), si = Math.sin(BELSQ.h), D = (x, y, z) => [x * co + y * si, z, -x * si + y * co], m = 150.5, xf = 150.86, xb = 139.0, ya = 145.62, yb = 155.38, H = 11.0, wood = hex('#6f412b'), dark = hex('#35241b'), steel = hex('#3a3d40');
    const box = (B, x0, x1, y0, y1, z0, z1, c) => { const p = T((x0 + x1) / 2, (y0 + y1) / 2); B.box(p[0], Y + (z0 + z1) / 2, p[1], x1 - x0, z1 - z0, y1 - y0, BELSQ.h, c); }, wall = (x0, y0, dx, dy, z0, z1, c, out, step) => sheet(G(x0, y0, z0), D(dx, dy, 0), [0, z1 - z0, 0], c, out, step), at = (x, y, z, k, r) => { const p = G(x, y, z); return [p[0], p[1], p[2], k, r]; };
    ROOM.hall(0.20, [at(145.6, 148.6, 10.4, 0.9, 4), at(145.6, 152.4, 10.4, 0.9, 4), at(148.8, m, 10.4, 0.8, 4), at(143.6, 149.3, 10.2, 1.1, 3.4), at(143.6, 151.7, 10.2, 1.1, 3.4), at(149.8, 147.2, 7.4, 0.6, 1.8), at(149.8, 153.8, 7.4, 0.6, 1.8), at(146, 146.6, 5.6, 0.5, 2), at(146, 154.4, 5.6, 0.5, 2), at(142.9, m, 0.9, 0.5, 1.2)]);
    const R = [T(xf, ya), T(xf, yb), T(xb, yb), T(xb, ya)]; IN.as('wood', 0.32); IN.ax = 1 + Math.round((BELSQ.h / Math.PI + 1) % 1 * 253); level(R, Y + 0.02, 1, hex('#4e392b'), 1.2); IN.ax = 0; IN.as('w_boards'); level(R, Y + H, -1, wood, 1.4);
    IN.as('w_brick'); wall(xb, ya, xf - xb, 0, 0, H, sober('#8f4c38'), D(0, 1, 0)); IN.as('matte'); wall(xb, yb, xf - xb, 0, 0, H, hex('#d8b066'), D(0, -1, 0)); wall(xb, ya, 0, yb - ya, 0, H, hex('#7a5a43'), D(1, 0, 0));
    for (let x = xf - 1.5; x > xb + 0.4; x -= 2.2) box(IN.as('wood', 0.6), x - 0.17, x + 0.17, ya, yb, H - 0.52, H, dark); for (const y of [m - 1.6, m + 1.6]) box(IN.as('wood', 0.6), xb, xf, y - 0.12, y + 0.12, H - 0.30, H, dark);
    // what the side walls have: on the brick one lamps and a gallery's dark windows, on the yellow one a shop with its band of wood, over it an opening
    passage(T(141.2, yb), T(147.4, yb), Y + 0.02, Y + 3.1, D(0, -1, 0), hex('#a88a5e'), dark); box(IN.as('wood', 0.6), 141.0, 147.6, yb - 0.10, yb, 3.2, 4.1, wood); passage(T(143.0, yb), T(146.2, yb), Y + 5.6, Y + 8.0, D(0, -1, 0), hex('#c4b28c'), hex('#cdb27c')); for (const x of [142.2, 146.4]) { passage(T(x - 1.0, ya), T(x + 1.0, ya), Y + 5.4, Y + 8.2, D(0, 1, 0), hex('#6a5238'), dark); passage(T(x - 1.1, ya), T(x + 1.1, ya), Y + 0.02, Y + 3.0, D(0, 1, 0), hex('#8a6a46'), dark); }
    // the chimney
    const cx = 141.6, w = 2.15; rubble(IN, G(cx, m - w, 0), D(0, w * 2, 0), [0, H, 0], D(1, 0, 0), 0.46, 611); for (const s of [-1, 1]) rubble(IN, G(cx - 1.4, m + s * w, 0), D(1.4, 0, 0), [0, H, 0], D(0, s, 0), 0.46, 612 + s);
    IN.as('stone', 0.6); box(IN, cx, cx + 0.95, m - w, m + w, 0, 0.42, hex('#7d6c5b')); box(IN.as('pmetal', 0.4), cx, cx + 0.07, m - 1.05, m + 1.05, 0.42, 1.86, hex('#1b1a19')); box(IN.as('gloss', 0.12), cx + 0.06, cx + 0.085, m - 0.88, m + 0.88, 0.52, 1.66, hex('#120d0a')); box(IN.as('wood', 0.5), cx, cx + 0.35, m - 1.45, m + 1.45, 2.05, 2.50, hex('#2b1e17')); for (const y of [m - 0.5, m + 0.5]) box(IN, cx + 0.33, cx + 0.37, y - 0.03, y + 0.03, 2.05, 2.50, hex('#1d1511'));
    for (let i = 0; i < 7; i++) { const y = m - 0.6 + i * 0.2, h = 0.20 + 0.30 * hashStr('fire' + i), p = [G(cx + 0.095, y - 0.10, 0.60), G(cx + 0.095, y + 0.10, 0.60), G(cx + 0.095, y + 0.02, 0.60 + h)]; face(IN.as('light'), p, hex(i % 2 ? '#e08a2c' : '#c4501a'), D(1, 0, 0)); }
    for (const s of [-1, 1]) { const p = G(143.4, m + s * 2.3, 0); IN.as('pmetal', 0.4).turn(p[0], p[1], p[2], [[0.15, 0], [0.15, 0.03], [0.015, 0.05], [0.015, 1.4]], dark, 10); GLOW.turn(p[0], p[1] + 1.32, p[2], [[0.24, 0], [0.20, 0.36]], hex('#f6e6c4'), 16); box(IN.as('cloth'), 143.6, 146.0, m + s * 1.55 - 0.45, m + s * 1.55 + 0.45, 0.10, 0.44, hex('#5b3c2b')); box(IN, 143.6, 146.0, m + s * 1.92 - 0.12, m + s * 1.92 + 0.12, 0.44, 0.86, hex('#533626')); }
    // the glass between the piers of the porch: at the sides a roof of steel over the shop doors, higher up panes to the great beam; in the middle the door
    const V = [145.90, 147.02, 148.24, 149.28, 151.72, 152.76, 153.98, 155.08].map(y => T(150.88, y)), line = (a, b, S, R) => glazed(V[a], V[b], S, R, steel, null, [0.10, 0.16]); line(0, 2, split(Math.hypot(V[2][0] - V[0][0], V[2][1] - V[0][1]), 2), [0.04, 2.55, 3.1, 4.95, 9.36]); line(5, 7, split(Math.hypot(V[7][0] - V[5][0], V[7][1] - V[5][1]), 2), [0.04, 2.55, 3.1, 4.95, 9.36]); line(2, 5, [0.06, 1.04, 2.26, 3.48, 4.46], [0.04, 2.5, 4.3, 4.95, 9.36]);
    for (const y of [147.07, 153.92]) { box(TRIM.as('pmetal', 0.42), 150.9, 152.5, y - 1.25, y + 1.25, 2.96, 3.12, steel); for (const s of [-0.8, 0.8]) bar(TRIM, G(150.95, y + s, 4.95), G(152.3, y + s, 3.12), 0.04, 0.04, hex('#a9adad')); } for (const [a, b] of [[0, 2], [2, 5], [5, 7]]) LMAP.spill(V[a], V[b], [0.86, 0.60, 0.34]);
  }

  // ----------------------------------------------------------------------------- the pointed corner of Porch + Park in Redmond: two floors of glass 1.25 m behind the edge of the floors above, their underside, a low wall with grass in it, and the name of the house on the two dark walls at its ends
  function corner() {
    const tip = [-185.72, 116.25], A = [-180.10, 116.21], B = [-180.13, 110.53], a = [-180.10, 115.00], b = [-179.24, 111.40], I = [-182.74, 115.00], top = 7.7, N = FACADE.names, pale = hex('#cbc5be'), band = hex('#a49b95'), dark = hex('#36322f'), w1 = [a, I, b];
    facB.skin = WALL.no('panel'); facB.frame = 0; for (let i = 0; i < 2; i++) { const p = w1[i], q = w1[i + 1], n = i + 1, at = t => [lerp(p[0], q[0], t), lerp(p[1], q[1], t)]; for (let k = 0; k < n; k++) { facB.quad(at(k / n), at((k + 1) / n), 0, 3.95, N.sq_g22, band); facB.quad(at(k / n), at((k + 1) / n), 4.7, top, N.sq_g22, band); } facB.quad(p, q, 3.95, 4.7, N.plain, band); LMAP.spill(p, q, [0.70, 0.56, 0.40]); } facB.skin = 0;
    TRIM.as('matte'); const under = [[tip, A, a, I], [tip, I, b, B]]; for (const P of under) face(TRIM, P.map(p => [p[0], top - 0.004, p[1]]), pale, [0, -1, 0]);
    TRIM.as('pmetal', 0.42); for (const [p, q] of [[A, tip], [tip, B]]) { const W = wallOf([p, q], 0), m = W.at(W.L / 2, 0.02); TRIM.box(m[0], top + 0.05, m[1], W.L + 0.03, 0.18, 0.07, W.ry, hex('#4a3f3e')); }
    for (const [p, q] of [[A, a], [b, B]]) {      // (the name reads from the top down, one letter over the other)
      const W = wallOf([p, q], 0), h = (Math.atan2(W.nx, W.nz) / D2R + 360) % 360, f = fwd(h), m = [(p[0] + q[0]) / 2, (p[1] + q[1]) / 2]; face(TRIM.as('pmetal', 0.5), [[p[0], 0, p[1]], [q[0], 0, q[1]], [q[0], top, q[1]], [p[0], top, p[1]]], dark, [f[0], 0, f[1]]); [...'PORCH+PARK'].forEach((c, i) => { const t = SGN.text(c, { px: 60, bg: '#36322f', fg: '#c9a77c', bare: 1, face: 'mont' }); if (t) SGN.qb.sign(m[0], 6.45 - i * 0.55, m[1], h, 0.42 * t.aspect, 0.42, t.uv, 0.02); });
    }
    const wall = hex('#a59c90'), soil = hex('#3b3027'); for (const [p, q] of [[A, tip], [tip, B]]) { const W = wallOf([p, q], 0), m = W.at(W.L / 2, -0.14); TRIM.as('w_conc').box(m[0], (Y + 0.6) / 2, m[1], W.L, Y + 0.6, 0.28, W.ry, wall); const e = W.at(W.L / 2, -0.13); TRIM.as('conc').box(e[0], Y + 0.62, e[1], W.L + 0.02, 0.05, 0.34, W.ry, shade(wall, 1.12)); }
    TRIM.as('matte'); for (const P of under) face(TRIM, P.map(p => [p[0], Y + 0.46, p[1]]), soil, [0, 1, 0]); for (const [p, q] of [[A, tip], [tip, B]]) { const W = wallOf([p, q], 0); for (let s = p === A ? 0.4 : 1.6; s < W.L - (p === A ? 1.6 : 0.4); s += 0.44) { const g = hashStr('pp' + s.toFixed(2) + p[0]), c = W.at(s, -0.56 - 0.24 * g); green.push({ p: [c[0], Y + 0.44, c[1]], k: g < 0.72 ? 'tuft' : 'fern', w: 0.66 + 0.24 * g, h: 0.50 + 0.26 * hashStr('h' + g), t: g * 6.28 }); } }
    for (const [x, z] of [[-184.6, 115.45], [-182.2, 115.6], [-182.0, 113.2], [-180.6, 111.7]]) { lamp(x, top - 0.03, z, 0.08); LMAP.glow(x, z, 2.6, 2.6, 0, [1.0, 0.84, 0.62], 0.5); }
  }
  // ----------------------------------------------------------------------------- no hall, but a wall that a picture is painted on: the narrow side of 162 Ten in Redmond, of charcoal panels, one window over the other at its southern end, dark red between them
  function narrow() {
    const b = BLD.find(q => q.id === '533397114'), W = wallOf(b.P, 2), h = b.h + 0.6, gray = hex('#454954'), red = hex('#41202a'), N = FACADE.names, at = (s, e, y0, y1, k, c) => facB.quad(W.at(s), W.at(e), y0, y1, N[k], c), up = (b.h - b.gf) / (b.lv - 1); facB.skin = WALL.no('panel'); facB.frame = 0; { const V = wallOf(b.P, 1); facB.quad(V.at(0), V.at(V.L), 0, h, N.plain, gray); }
    const e = [4.72, 5.18, 7.56, W.L]; at(0, e[0], 0, h, 'plain', gray); at(e[0], e[3], 0, b.gf, 'plain', gray); for (let f = 1; f < b.lv; f++) { const y = b.gf + up * (f - 1), y0 = y + 0.34, y1 = y + up - 0.16; at(e[0], e[1], y, y + up, 'plain', red); at(e[2], e[3], y, y + up, 'plain', gray); at(e[1], e[2], y, y0, 'plain', red); at(e[1], e[2], y0, y1, 'sq_g23', gray); at(e[1], e[2], y1, y + up, 'plain', red); } at(e[0], e[3], b.h, h, 'plain', gray); facB.skin = 0;
    const m = W.at(W.L / 2, 0.20); TRIM.as('pmetal', 0.45).box(m[0], h + 0.10, m[1], W.L + 0.5, 0.20, 1.05, W.ry, hex('#33363d'));
  }
  const TIP = ['panel', '#7d6764', '#a49b95'], CLAD = { 1024338988: { 4: TIP, 5: TIP }, 533397114: { 1: ['panel', '#454954'], 2: ['panel', '#454954'], 3: ['boards', '#d6cfbe'] } }, BUILD = { bellevue: () => { lobby(); if (SQUARE) lodge(); }, redmond: () => { corner(); narrow(); } }, has = b => BLD.some(q => q.id === b);
  return {
    cut: town => LIST[town] || [], clad(b, i) { const q = CLAD[b.id] && CLAD[b.id][i]; return q ? { k: WALL.no(q[0]), c: sober(q[1]), low: q[2] ? sober(q[2]) : null } : null; },
    build() { if (BUILD[TOWN_ID] && (LIST[TOWN_ID] || []).every(q => has(q.b))) BUILD[TOWN_ID](); },
    get green() { return typeof FLORA === 'undefined' || !FLORA.by ? [] : green.map(g => { const k = FLORA.by[g.k], c = col(FLORA.GREEN[3][Math.floor(hashStr(g.k + g.t) * FLORA.GREEN[3].length)]); return { x: g.p[0], z: g.p[2], k, c: FLORA.tintOf ? FLORA.tintOf(k, c) : c, m: mtx(...g.p, g.t, g.w, g.h, g.w) }; }).filter(q => q.k); }, inside, rubble, mesh: () => ROOM.mesh()
  };
})();
