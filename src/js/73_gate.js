// =====================================================================================
// The gates to the other towns. A gate stands across the end of a road, where the map runs out: a ring of machined segments with
// light in the joints between them, rising out of two heavy footings; in it a skin of light through which a tunnel can be seen, with
// the town on the far side at its end (19_tunnel.js); chevrons on the road running into it, and the name of the place it leads to in
// standing letters above. Driving into it takes the car there (88_warp.js).
// =====================================================================================
const GATES = (TEST.nogate ? [] : INFO.gates || []).filter(I => TOWN_DATA[I.to]).map(I => {
  const f = fwd(I.h), r = rightOf(I.h), a = I.w + 2.0, b = 4.4 + a * 0.2, cy = b * 0.42, rho = 0.42 + a * 0.03, top = cy + b, ry = I.h * D2R;
  const at = (lat, y, out = 0) => [I.x + r[0] * lat + f[0] * out, y, I.z + r[1] * lat + f[1] * out];       // a point in the plane of the gate: across, up, and out along the road
  const grp = new THREE.Group(); world.add(grp);
  const S = new PB('pmetal'), E = new PB(), eu = [], gun = col(0x2a2f37), gun2 = col(0x3b424c), dark = col(0x14171b), steel = col(0x9aa2ab), conc = col(0xa9a69e), yellow = col(0xe0a81e), U = { uT: { value: 0 }, uOpen: { value: 1 } };      // solid parts; light set into them (eu: how far along the ring each corner of it is, and how far across the strip)

  // ---- the ring: an ellipse told by how far along it one is, from where it leaves the ground on the right to where it goes back in
  const th0 = Math.asin(clamp((-0.7 - cy) / b, -1, 1)), ARC = [[th0, 0]]; for (let i = 1, s = 0, p = null; i <= 480; i++) { const th = th0 + (Math.PI - 2 * th0) * i / 480, q = [a * Math.cos(th), b * Math.sin(th)]; p = p || [a * Math.cos(th0), b * Math.sin(th0)]; s += Math.hypot(q[0] - p[0], q[1] - p[1]); p = q; ARC.push([th, s]); }
  const LEN = ARC[480][1], thAt = s => { let lo = 0, hi = 480; s = clamp(s, 0, LEN); while (hi - lo > 1) { const m = (lo + hi) >> 1; if (ARC[m][1] <= s) lo = m; else hi = m; } return lerp(ARC[lo][0], ARC[hi][0], (s - ARC[lo][1]) / Math.max(1e-6, ARC[hi][1] - ARC[lo][1])); };
  const on = s => { const th = thAt(s); let n = Math.cos(th) / a, m = Math.sin(th) / b; const l = Math.hypot(n, m); n /= l; m /= l; const x = a * Math.cos(th), y = cy + b * Math.sin(th); return { p: (q, o) => at(x + n * q, y + m * q, o), d: (q, o) => [r[0] * n * q + f[0] * o, m * q, r[1] * n * q + f[1] * o], x, y, n, m }; };      // a place on it: p(how far out from its middle, how far along the road)
  function band(P, s0, s1, K, c, caps = true, k = 1) {      // a closed cross-section ([out from the middle, along the road], in parts of rho) drawn along it
    const Q = P.map(q => [q[0] * rho * k, q[1] * rho * k]), n = Q.length, sg = Q.reduce((e, q, i) => e + q[0] * Q[(i + 1) % n][1] - Q[(i + 1) % n][0] * q[1], 0) > 0 ? 1 : -1, N = Q.map((q, i) => { const w = Q[(i + 1) % n], l = Math.hypot(w[0] - q[0], w[1] - q[1]) || 1; return [(w[1] - q[1]) / l * sg, -(w[0] - q[0]) / l * sg]; }), st = []; for (let i = 0; i <= K; i++) st.push(on(lerp(s0, s1, i / K)));
    for (let i = 0; i < K; i++) for (let j = 0; j < n; j++) { const A = st[i], B = st[i + 1], q = Q[j], w = Q[(j + 1) % n], u = A.d(...N[j]), v = B.d(...N[j]); S.turned([A.p(...q), u], [B.p(...q), v], [B.p(...w), v], c); S.turned([A.p(...q), u], [B.p(...w), v], [A.p(...w), u], c); }
    if (caps) for (const e of [0, K]) { const A = st[e], B = st[e ? K - 1 : 1], z = A.p(0, 0), y = B.p(0, 0), l = Math.hypot(z[0] - y[0], z[1] - y[1], z[2] - y[2]), nn = z.map((v, i) => (v - y[i]) / l); for (const t of THREE.ShapeUtils.triangulateShape(Q.map(q => new THREE.Vector2(q[0], q[1])), [])) S.turned([A.p(...Q[t[0]]), nn], [A.p(...Q[t[1]]), nn], [A.p(...Q[t[2]]), nn], c); }
  }
  function strip(o0, q0, o1, q1, s0, s1, K, d) {      // a strip of light along it, from (q0, o0) to (q1, o1) of its cross-section, facing d
    for (let i = 0; i < K; i++) { const sA = lerp(s0, s1, i / K), sB = lerp(s0, s1, (i + 1) / K), A = on(sA), B = on(sB), V = [[A.p(q0 * rho, o0 * rho), A.d(...d)], [B.p(q0 * rho, o0 * rho), B.d(...d)], [B.p(q1 * rho, o1 * rho), B.d(...d)], [A.p(q1 * rho, o1 * rho), A.d(...d)]], W = [[sA, 0], [sB, 0], [sB, 1], [sA, 1]]; for (const T of [[0, 1, 2], [0, 2, 3]]) { E.turned(V[T[0]], V[T[1]], V[T[2]], C(0xffffff)); for (const k of T) eu.push(...W[k]); } }
  }
  // half of a segment's cross-section: the spine, a chamfer, the face with a groove in it for a line of light, and the lip of the channel that faces the road
  const half = [[1.0, 0.44], [0.84, 0.62], [0.44, 0.97], [0.12, 1.0], [-0.03, 1.0], [-0.05, 0.93], [-0.15, 0.93], [-0.17, 1.0], [-0.44, 1.0], [-0.80, 0.74], [-0.97, 0.60], [-0.97, 0.36], [-0.70, 0.30]], sec = half.concat(half.slice().reverse().map(q => [q[0], -q[1]]));
  const big = [[1.12, 0.52], [0.94, 0.74], [0.50, 1.10], [-0.48, 1.12], [-0.88, 0.80], [-1.04, 0.66], [-1.04, 0.40], [-0.76, 0.36]], sec2 = big.concat(big.slice().reverse().map(q => [q[0], -q[1]]));
  const n = Math.round(LEN / 1.42) | 1, L1 = LEN / n, gap = 0.045; S.as('pmetal', 0.34);
  for (let i = 0; i < n; i++) {
    const s0 = i * L1 + gap, s1 = (i + 1) * L1 - gap, odd = i % 2; S.as('pmetal', odd ? 0.30 : 0.40); band(sec, s0, s1, 3, odd ? gun2 : gun);
    for (const m of [-1, 1]) {      // on each face a plate, with screws, or a row of cooling fins
      const lo = [0.15, 0.80], up = [0.42, 0.42]; if (odd) { S.as('steel', 0.32); band([[0.40, m * 0.985], [0.36, m * 1.045], [0.20, m * 1.05], [0.17, m * 0.99]], s0 + 0.16, s1 - 0.16, 2, steel); band([[-0.25, m * 0.99], [-0.27, m * 1.045], [-0.42, m * 1.045], [-0.45, m * 0.98]], s0 + 0.16, s1 - 0.16, 2, gun2); }
      else for (let k = 0; k < 7; k++) { const s = lerp(s0 + 0.22, s1 - 0.22, k / 6); S.as('pmetal', 0.45); band([[0.43, m * 0.95], [0.40, m * 1.06], [0.18, m * 1.06], [0.15, m * 0.97]], s - 0.035, s + 0.035, 1, dark); }
      for (const s of [s0 + 0.09, s1 - 0.09]) for (const q of [0.30, -0.33]) { const A = on(s), c = A.p(q * rho, m * rho * 1.0), e = A.p(q * rho, m * (rho * 1.0 + 0.022)); S.as('steel', 0.25).pipe([c, e], 0.028, steel, 6); }
    }
  }
  band(sec, 0, LEN, 60, dark, false, 0.90);      // what holds them together, seen in the joints: with a thread of light over it
  for (let i = 1; i < n; i++) { const s = i * L1; for (const [q, w] of [[[0.95, 0.40], [0.95, -0.40]], [[0.92, 0.42], [0.40, 0.905]], [[0.92, -0.42], [0.40, -0.905]], [[0.40, 0.915], [-0.42, 0.915]], [[0.40, -0.915], [-0.42, -0.915]]]) { const A = on(s - 0.02), B = on(s + 0.02), N = [(q[0] + w[0]) / 2 + 0.15, (q[1] + w[1]) / 2], V = [A.p(q[0] * rho, q[1] * rho), B.p(q[0] * rho, q[1] * rho), B.p(w[0] * rho, w[1] * rho), A.p(w[0] * rho, w[1] * rho)].map(v => [v, A.d(...N)]); for (const T of [[0, 1, 2], [0, 2, 3]]) { E.turned(V[T[0]], V[T[1]], V[T[2]], C(0xffffff)); for (const k of T) eu.push(s, 0.5); } } }
  strip(-0.30, -0.71, 0.30, -0.71, 0, LEN, 72, [-1, 0]); for (const m of [-1, 1]) strip(m * 0.94, -0.05, m * 0.94, -0.15, 0, LEN, 72, [0, m]);
  for (let i = 0; i <= n; i += 4) { const s = clamp(i * L1, 0.5, LEN - 0.5); S.as('steel', 0.28); band(sec2, s - 0.15, s + 0.15, 1, steel); S.as('pmetal', 0.4); band(sec2, s - 0.21, s - 0.17, 1, dark, true, 0.97); band(sec2, s + 0.17, s + 0.21, 1, dark, true, 0.97); }      // clamps
  for (const o of [-0.26, -0.09, 0.12]) { const p = []; for (let i = 0; i <= 64; i++) p.push(on(lerp(0.4, LEN - 0.4, i / 64)).p(rho * 1.06, o * rho)); S.as('rubber', 0.6).pipe(p, o > 0 ? 0.055 : 0.035, dark, 7); }      // cables along its back

  // ---- the footings: a slab, a boot of steel round the foot of the ring, fins that stay it both ways along the road, a strut on the outside
  const x0 = a * Math.cos(Math.asin(clamp(-cy / b, -1, 1))), sLow = y => { let s = 0; while (s < LEN / 2 && on(s).y < y) s += 0.02; return s; }, sB = sLow(0.2), sT = sLow(1.75);
  for (const sd of [-1, 1]) {
    const B = (l, y, o) => at(sd * (x0 + l), y, o), W2 = rho * 2 + 1.5, D2 = rho * 2 + 2.4, rb = (w, h, d, l, y, o, c, e, rx, rz) => S.rbox(...B(l, y, o), w, h, d, ry, c, e, rx, rz), S0 = sd > 0 ? sB : LEN - sT, S1 = sd > 0 ? sT : LEN - sB; OBST.push({ x: B(0, 0, 0)[0], z: B(0, 0, 0)[2], r: rho + 1.1 });
    S.as('conc'); rb(W2, 0.46, D2, 0, 0.23, 0, conc, 0.07); rb(W2 - 0.5, 0.30, D2 - 0.5, 0, 0.56, 0, col(0x8f8c85), 0.05); S.as('pmetal', 0.42); band(sec2, S0, S1, 4, gun2, true, 1.10); S.as('steel', 0.3); band(sec2, sd > 0 ? S1 - 0.12 : S0, sd > 0 ? S1 : S0 + 0.12, 1, steel, true, 1.16);
    for (const m of [-1, 1]) for (const l of [-0.42, 0.42]) {      // the fins
      const o0 = rho * 0.95, o1 = D2 / 2 - 0.28, O = [[o0, 0.68], [o1, 0.68], [o1, 0.86], [lerp(o1, o0, 0.55), 1.30], [o0 + 0.14, 2.45], [o0, 2.45]], t = 0.09, lean = y => (on(sd > 0 ? sLow(y) : LEN - sLow(y)).x * sd - x0) * 0.9, V = O.map(q => [q[0], q[1], lean(q[1]) + l]); S.as('pmetal', 0.4);
      for (const q of THREE.ShapeUtils.triangulateShape(O.map(e => new THREE.Vector2(e[0], e[1])), [])) for (const e of [-1, 1]) S.turned(...q.map(k => [B(V[k][2] + e * t / 2, V[k][1], V[k][0] * m), [r[0] * e * sd, 0, r[1] * e * sd]]), gun); for (let i = 0; i < O.length; i++) { const p = V[i], q = V[(i + 1) % O.length], h = Math.hypot(q[0] - p[0], q[1] - p[1]) || 1, N = [f[0] * (q[1] - p[1]) / h * m, -(q[0] - p[0]) / h, f[1] * (q[1] - p[1]) / h * m], w = [B(p[2] - t / 2, p[1], p[0] * m), B(q[2] - t / 2, q[1], q[0] * m), B(q[2] + t / 2, q[1], q[0] * m), B(p[2] + t / 2, p[1], p[0] * m)].map(e => [e, N]); S.turned(w[0], w[1], w[2], steel); S.turned(w[0], w[2], w[3], steel); }
      S.as('steel', 0.3); for (const k of [0.25, 0.8]) { const c = B(l, 0.70, m * lerp(o0, o1, k)); S.cyl(c[0] + r[0] * 0.11, c[1], c[2] + r[1] * 0.11, 0.035, 0.07, steel); S.cyl(c[0] - r[0] * 0.11, c[1], c[2] - r[1] * 0.11, 0.035, 0.07, steel); }
    }
    for (let k = 0; k < 9; k++) { S.as('paint', 0.5); rb(0.02, 0.20, D2 / 9.4, -W2 / 2 - 0.006, 0.30, (k - 4) * D2 / 9.4, k % 2 ? yellow : dark, 0.004); for (const m of [-1, 1]) if (k < 7) rb(W2 / 7.5, 0.20, 0.02, (k - 3) * W2 / 7.5, 0.30, m * (D2 / 2 + 0.006), k % 2 ? dark : yellow, 0.004); }      // painted edges, for whoever drives by
    { const q = on(sd > 0 ? sLow(2.9) : LEN - sLow(2.9)), p0 = B(W2 / 2 - 0.28, 0.72, 0), p1 = q.p(rho * 0.9, 0), mid = p0.map((v, i) => lerp(v, p1[i], 0.55)); S.as('pmetal', 0.4).pipe([p0, mid], 0.10, gun2, 10); S.as('chrome').pipe([mid, p1], 0.055, steel, 10); for (const m of [-1, 1]) S.as('rubber').pipe([B(W2 / 2 - 0.5, 0.70, m * 0.34), B(W2 / 2 - 0.42, 1.2, m * 0.30), q.p(rho * 1.02, m * 0.16)], 0.045, dark, 6); }
    { S.as('gloss', 0.3); rb(0.62, 1.05, 0.34, 0.55, 1.22, -D2 / 2 + 0.52, gun2, 0.04); const c = B(0.55, 1.40, -D2 / 2 + 0.345), q = [[-0.22, -0.13], [0.22, -0.13], [0.22, 0.13], [-0.22, 0.13]].map(e => [[c[0] + r[0] * e[0], c[1] + e[1], c[2] + r[1] * e[0]], [-f[0], 0, -f[1]]]); for (const T of [[0, 1, 2], [0, 2, 3]]) { E.turned(q[T[0]], q[T[1]], q[T[2]], C(0xffffff)); for (const k of T) eu.push(k * 0.6, 0.5); } }
    for (const m of [-1, 1]) { const A = [B(-W2 / 2 + 0.34, 0.715, m * (D2 / 2 - 0.36)), B(W2 / 2 - 0.34, 0.715, m * (D2 / 2 - 0.36))], q = [[A[0], 0], [A[1], 0], [A[1], 0.05], [A[0], 0.05]].map(e => [[e[0][0] + f[0] * e[1], e[0][1], e[0][2] + f[1] * e[1]], [0, 1, 0]]); for (const T of [[0, 1, 2], [0, 2, 3]]) { E.turned(q[T[0]], q[T[1]], q[T[2]], C(0xffffff)); for (const k of T) eu.push(k, 0.5); } }
    LMAP.glow(B(-2.5, 0, -3)[0], B(-2.5, 0, -3)[2], 7, 5, I.h, [0.25, 0.72, 1.0], 0.55);
  }
  S.as('ribs', 0.45).ax = 1 + Math.round((((I.h / 180) % 1 + 1) % 1) * 253); { const c = at(0, 0.007, -0.55), w = 2 * x0 - rho * 2 - 1.5, m = mtx(c[0], c[1], c[2], ry, w, 0.014, 0.62); S.add(G.box, m, steel); } S.ax = 0;      // a grating across the road, right under the skin
  LMAP.glow(at(0, 0, -5)[0], at(0, 0, -5)[2], 12, a * 1.25, I.h, [0.55, 0.50, 1.0], 0.75);

  // ---- where it leads, in letters that stand on a beam over the crown (and the same from the far side, for whoever looks back)
  const dest = TOWN_INFO[I.to].name.toUpperCase(), FONT = 'Overpass,system-ui,-apple-system,"Segoe UI",sans-serif', nw = Math.min(a * 1.45, 12), nh = nw / 5, by = top + rho * 1.12 + 0.42, X = 1024, Y = 205;
  const written = (paint, w = X, h = Y) => { const c = mkCanvas(w, h), g = c.getContext('2d'); g.textAlign = 'center'; g.textBaseline = 'middle'; paint(g, w, h); return texFrom(c, { aniso: 8 }); }, font = (g, px, t, w) => { g.font = '800 ' + px + 'px ' + FONT; const m = g.measureText(t).width; if (m > w) g.font = '800 ' + (px * w / m) + 'px ' + FONT; };
  const body = written((g, w, h) => { font(g, 214, dest, w - 24); g.lineWidth = 10; g.lineJoin = 'round'; g.strokeStyle = g.fillStyle = '#fff'; g.fillText(dest, w / 2, h * 0.56); g.strokeText(dest, w / 2, h * 0.56); }), face = written((g, w, h) => { font(g, 214, dest, w - 24); g.fillStyle = '#fff'; g.fillText(dest, w / 2, h * 0.56); });
  const lb = new QB(), lf = new QB(); for (let k = -4; k <= 4; k++) lb.sign(...at(0, by + 0.10, k * 0.036), I.h + 180, nw, nh, [0, 0, 1, 1]); for (const h of [180, 0]) lf.sign(...at(0, by + 0.10), I.h + h, nw, nh, [0, 0, 1, 1], 0.152);
  const lbm = lb.mesh(coverMat(std({ map: body, color: 0x23272d, roughness: 0.4, metalness: 0.5, side: THREE.DoubleSide })), { parent: grp, cast: false }), nameMat = new THREE.MeshBasicMaterial({ map: face, color: 0xffffff, transparent: true, depthWrite: false, toneMapped: false, fog: false }), nameMesh = lf.mesh(nameMat, { parent: grp, receive: false }); nameMesh.renderOrder = 7; lbm.receiveShadow = false;
  { S.as('pmetal', 0.36); S.rbox(...at(0, by, 0), nw + 0.5, 0.20, 0.44, ry, gun2, 0.04); S.rbox(...at(0, by - 0.17, 0), nw * 0.46, 0.30, 0.34, ry, dark, 0.03); for (const e of [-0.40, -0.14, 0.14, 0.40]) { const x = e * nw, y = cy + b * Math.sqrt(Math.max(0, 1 - (x / a) * (x / a))) + rho * 0.8; S.pipe([at(x, y, 0), at(x, by, 0)], 0.075, gun, 10); for (const m of [-1, 1]) S.pipe([at(x + (e < 0 ? 0.5 : -0.5) * 0.6, y + 0.02, m * rho * 0.55), at(x, by - 0.05, m * 0.12)], 0.035, steel, 7); } }
  const sub = written((g, w, h) => { g.fillStyle = '#05070a'; g.fillRect(0, 0, w, h); g.font = '700 40px ' + FONT; g.fillStyle = '#ff8cc6'; g.fillText('»   DRIVE THROUGH   »', w / 2, h * 0.56, w - 40); }, 640, 64), sb = new QB(); for (const h of [180, 0]) sb.sign(...at(0, by - 0.31), I.h + h, 2.7, 0.27, [0, 0, 1, 1], 0.178); const subMat = new THREE.MeshBasicMaterial({ map: sub, toneMapped: false, fog: false }); sb.mesh(subMat, { parent: grp, receive: false });
  S.mesh(solidMat(), { parent: grp, cast: true });

  // ---- the light in the ring: pulses that run round it, blue going over into pink; red and breathing while the gate is shut
  const plus = { ...ADDED1, toneMapped: false, fog: false, side: THREE.DoubleSide };
  const eg = E.geom(); eg.setAttribute('uv', new THREE.Float32BufferAttribute(eu, 2)); const lights = new THREE.Mesh(eg, new THREE.ShaderMaterial({
    side: THREE.DoubleSide, fog: false, toneMapped: false, uniforms: Object.assign({ uL: { value: LEN } }, U), vertexShader: 'varying vec2 vS; void main() { vS = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4( position, 1.0 ); }',
    fragmentShader: `uniform float uT, uOpen, uL; varying vec2 vS;
void main() {
 float s = abs( vS.x - uL * 0.5 ), p = fract( s / 6.5 + uT * 0.55 ), k = 0.34 + 1.5 * pow( p, 5.0 ) * smoothstep( 1.0, 0.985, p ), m = 0.5 + 0.5 * sin( s * 0.42 - uT * 0.8 ); vec3 c = mix( vec3( 0.02, 0.62, 1.0 ), vec3( 1.0, 0.05, 0.42 ), smoothstep( 0.35, 0.75, m ) );
 c = c * k * 1.5 + vec3( 0.35, 0.45, 0.5 ) * pow( p, 12.0 ); c = mix( vec3( 1.0, 0.035, 0.012 ) * ( 0.35 + 0.65 * pow( 0.5 + 0.5 * sin( uT * 3.2 ), 2.0 ) ), c, uOpen ); gl_FragColor = vec4( c * ( 0.55 + 0.45 * smoothstep( 0.0, 0.3, vS.y ) * smoothstep( 1.0, 0.7, vS.y ) ), 1.0 );
 #include <encodings_fragment>
}` })); grp.add(lights);

  // ---- the skin: only the part of the ellipse above the road. What is seen in it is worked out along each line of sight from the eye
  const mp = [], mu = [], e = 0.97, thG = Math.asin(clamp((0.02 - cy) / (b * e), -1, 1)), K = 72, rim = [];
  for (let i = 0; i <= K; i++) { const th = thG + (Math.PI - 2 * thG) * i / K; rim.push([a * e * Math.cos(th), cy + b * e * Math.sin(th)]); }
  const push = (lat, y) => { const p = at(lat, y, 0); mp.push(p[0], p[1], p[2]); mu.push(lat / a, (y - cy) / b); }; for (let i = 0; i <= K; i++) { const p = rim[i], q = rim[(i + 1) % (K + 1)]; push(0, Math.max(cy, 1.2)); push(p[0], p[1]); push(q[0], q[1]); }
  const mg = new THREE.BufferGeometry(); mg.setAttribute('position', new THREE.Float32BufferAttribute(mp, 3)); mg.setAttribute('uv', new THREE.Float32BufferAttribute(mu, 2));
  const asp = a / b, TA = 16 / 9, skin = new THREE.ShaderMaterial({
    side: THREE.DoubleSide, fog: false, toneMapped: false,      /* the picture of the far town is in the measure of this one's already */
    uniforms: Object.assign({ uTex: { value: null }, uHas: { value: 0 }, uS: { value: new THREE.Vector2(asp < TA ? asp / TA : 1, asp < TA ? 1 : TA / asp) }, uAB: { value: new THREE.Vector3(a, b, cy) }, uO: { value: new THREE.Vector3(-I.x, cy, I.z) }, uR: { value: new THREE.Vector3(-r[0], 0, r[1]) }, uF: { value: new THREE.Vector3(-f[0], 0, f[1]) } }, U),
    vertexShader: 'varying vec2 vU; varying vec3 vE; uniform vec3 uO, uR, uF; void main() { vU = uv; vec3 q = cameraPosition - uO; vE = vec3( dot( q, uR ), q.y, dot( q, uF ) ); gl_Position = projectionMatrix * modelViewMatrix * vec4( position, 1.0 ); }',
    fragmentShader: `uniform float uT, uHas, uOpen; uniform sampler2D uTex; uniform vec2 uS; uniform vec3 uAB; varying vec2 vU; varying vec3 vE;
${TUNNEL_GLSL}
float nz( vec2 p ) { vec2 i = floor( p ), f = fract( p ); f = f * f * ( 3.0 - 2.0 * f ); return mix( mix( tHash( i ), tHash( i + vec2( 1.0, 0.0 ) ), f.x ), mix( tHash( i + vec2( 0.0, 1.0 ) ), tHash( i + 1.0 ), f.x ), f.y ); }
void main() {
 float rr = length( vU ) / 0.97, an = atan( vU.y, vU.x ), n1 = nz( vU * 4.0 + vec2( uT * 0.30, - uT * 0.21 ) ), n2 = nz( vU * 4.3 + vec2( 9.0 - uT * 0.23, uT * 0.27 ) ); vec2 R = uAB.xy * 0.985; vec3 p = vec3( vU * uAB.xy, 0.0 ), d = normalize( p - vE ), e; float k, L = 11.0;
 d = normalize( d + vec3( ( vec2( n1, n2 ) - 0.5 ) * 0.045 * ( 0.35 + rr * rr ), 0.0 ) ); vec3 c = tunnel( p, d, R, - uAB.z, L, uT * 0.75, k, e );
 vec2 q = e.xy / R, tc = 0.5 + vec2( q.x, q.y + ( uAB.z - 2.6 ) / uAB.y ) * 0.44 * uS; float in0 = length( q ); vec3 there = mix( vec3( 0.42, 0.85, 1.0 ) * ( 0.55 + 0.9 * exp( - in0 * in0 * 5.0 ) ) + vec3( 0.5, 0.08, 0.35 ) * n1 * 0.6, texture2D( uTex, clamp( tc, 0.003, 0.997 ) ).rgb, uHas );
 c += k * mix( there, vec3( 0.20, 0.75, 1.0 ) * 0.9, 0.55 * smoothstep( 0.80, 1.0, in0 ) );                                  // the far town, in a haze of light where the tunnel meets it
 float f0 = 1.0 - abs( n1 + 0.5 * nz( vU * 9.0 - uT * 0.4 ) - 0.75 ) * 2.0; vec3 tone = mix( T_CYAN, T_PINK, smoothstep( 0.3, 0.7, 0.5 + 0.5 * sin( an * 2.0 + uT * 0.7 ) ) ); c += tone * pow( max( f0, 0.0 ), 9.0 ) * ( 0.05 + 0.40 * rr * rr * rr );      // the film itself: threads of light drifting over it, more of them toward the ring
 float edge = rr + ( nz( vec2( an * 9.0, uT * 2.6 ) ) - 0.5 ) * 0.030; c += tone * ( 1.7 * smoothstep( 0.955, 0.995, edge ) + 0.30 * smoothstep( 0.80, 1.0, edge ) ) + vec3( 0.8 ) * smoothstep( 0.978, 1.0, edge );
 if ( uOpen < 0.995 ) {                                                                                                   // shut: a lattice of red across it, the tunnel dark behind
  vec2 H = vec2( 1.0, 1.7320508 ), g = p.xy / 0.62, u = mod( g, H ) - H * 0.5, v = mod( g - H * 0.5, H ) - H * 0.5, w = dot( u, u ) < dot( v, v ) ? u : v, id = g - w; w = abs( w ); float x = 0.5 - max( w.x, dot( w, vec2( 0.5, 0.8660254 ) ) ), pu = 0.5 + 0.5 * sin( uT * 3.2 - length( id ) * 0.35 );
  vec3 s = vec3( 1.0, 0.045, 0.018 ) * ( smoothstep( 0.07, 0.02, x ) * ( 0.30 + 0.55 * pu ) + 0.035 + 0.10 * pu * tHash( floor( id * 2.0 ) ) + 1.2 * smoothstep( 0.965, 1.0, rr ) ); c = mix( c * 0.10 + s, c, uOpen );
 }
 gl_FragColor = vec4( min( c, vec3( 24.0 ) ), 1.0 );
 #include <encodings_fragment>
}`
  });
  const membrane = new THREE.Mesh(mg, skin); membrane.frustumCulled = false; grp.add(membrane);

  // ---- its light on the road, and chevrons set into the lane that runs into it, each lighting up after the one before
  const soft = (() => { const c = mkCanvas(128, 128), g = c.getContext('2d'), gr = g.createRadialGradient(64, 64, 2, 64, 64, 62); gr.addColorStop(0, '#fff'); gr.addColorStop(0.4, '#575757'); gr.addColorStop(1, '#000'); g.fillStyle = '#000'; g.fillRect(0, 0, 128, 128); g.fillStyle = gr; g.fillRect(0, 0, 128, 128); return new THREE.CanvasTexture(c); })();
  const flatOn = Object.assign({ polygonOffset: true, polygonOffsetFactor: -4, polygonOffsetUnits: -4 }, plus), mixIn = 'gl_FragColor = vec4( c, 1.0 );\n#include <encodings_fragment>';
  const sq = new QB(); sq.decal(I.x, I.z, I.h, a * 2.3, 24, [0, 0, 1, 1], 0.045); const runL = 32, lw = Math.min(2.7, I.w * 0.62), aq = new QB(); aq.decal(I.x - f[0] * (runL / 2 + 2.2) + r[0] * I.w * 0.5, I.z - f[1] * (runL / 2 + 2.2) + r[1] * I.w * 0.5, I.h, lw, runL, [-lw / 2, 0, lw / 2, runL], 0.05);
  const roadM = body => new THREE.ShaderMaterial(Object.assign({ extensions: { derivatives: true }, uniforms: Object.assign({ uSoft: { value: soft }, uK: { value: 1 }, uW: { value: lw / 2 } }, U), vertexShader: 'varying vec2 vQ; void main() { vQ = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4( position, 1.0 ); }', fragmentShader: 'uniform float uT, uOpen, uK, uW; uniform sampler2D uSoft; varying vec2 vQ;\nvoid main() { vec3 c;\n' + body + '\n' + mixIn + '\n}' }, flatOn));
  const spillMat = roadM(' vec3 on = mix( vec3( 0.05, 0.50, 0.85 ), vec3( 0.75, 0.06, 0.42 ), 0.5 + 0.5 * sin( vQ.x * 5.0 - uT * 0.9 ) ); c = mix( vec3( 0.45, 0.02, 0.01 ), on, uOpen ) * texture2D( uSoft, vQ ).r * uK * ( 0.9 + 0.1 * sin( uT * 2.3 ) );'); grp.add(new THREE.Mesh(sq.geom(), spillMat));
  const arrowMat = roadM(` float v = vQ.y + abs( vQ.x ) * 0.85, T = 2.9, x = mod( v, T ), n = floor( v / T ), w = fwidth( v ) * 0.6 + 0.004, h = 0.17, l = clamp( ( h - abs( x - T * 0.5 ) ) / ( 2.0 * w ) + 0.5, 0.0, 1.0 ) * min( 1.0, h / w ), in0 = smoothstep( uW - 0.10, uW - 0.16, abs( vQ.x ) ), u = vQ.y / ${runL.toFixed(1)}, p = fract( n / 4.0 - uT * 0.9 );
 float ed = clamp( ( 0.035 - abs( abs( vQ.x ) - uW + 0.05 ) ) / ( 2.0 * fwidth( vQ.x ) + 0.002 ) + 0.5, 0.0, 1.0 ); c = mix( vec3( 0.03, 0.62, 1.0 ), vec3( 1.0, 0.07, 0.45 ), smoothstep( 0.35, 1.0, u ) ) * ( l * in0 * ( 0.30 + 1.6 * pow( 1.0 - p, 4.0 ) ) + ed * 0.6 ) * smoothstep( 0.0, 0.22, u ) * uOpen;`); grp.add(new THREE.Mesh(aq.geom(), arrowMat));
  // ---- sparks drawn in toward it
  const MN = 150, mpos = new Float32Array(MN * 3), mcol = new Float32Array(MN * 3), seed = mulberry(77 + I.h), motes = []; for (let i = 0; i < MN; i++) { motes.push({ lat: (seed() * 2 - 1) * a * 0.95, y: 0.3 + seed() * (top - 0.6), ph: seed(), sp: 0.3 + seed() * 0.7 }); const c = i % 3 ? [0.10, 0.62, 0.95] : [1.0, 0.16, 0.52]; mcol.set(c, i * 3); }
  const mgeo = new THREE.BufferGeometry(); mgeo.setAttribute('position', new THREE.BufferAttribute(mpos, 3)); mgeo.setAttribute('color', new THREE.BufferAttribute(mcol, 3));
  const moteMesh = new THREE.Points(mgeo, new THREE.PointsMaterial(Object.assign({ map: soft, size: 0.20, sizeAttenuation: true, vertexColors: true }, plus, { side: THREE.FrontSide }))); moteMesh.frustumCulled = false; grp.add(moteMesh);
  let open = 1;
  function update(t, shut) {      // every frame while this town is in play
    open += ((shut ? 0 : 1) - open) * 0.08; U.uT.value = t; U.uOpen.value = open; spillMat.uniforms.uK.value = NIGHT.on ? 0.42 : 0.24; const gl = 0.92 + 0.08 * Math.sin(t * 7.0) * Math.sin(t * 1.3); nameMat.color.setRGB(lerp(0.9, 0.42, open) * gl, lerp(0.05, 0.86, open) * gl, lerp(0.02, 0.98, open) * gl); subMat.color.setScalar(0.25 + 0.75 * open);
    for (let i = 0; i < MN; i++) { const m = motes[i], u = (m.ph + t * m.sp * 0.25) % 1, d = (1 - u) * 14, k = 1 - u * 0.72, w = 1 - u * u, p = at(m.lat * k + Math.sin(t * 1.3 + i) * 0.25 * w, cy + (m.y - cy) * k + Math.cos(t * 1.1 + i * 2.0) * 0.2 * w, -d - 0.25); mpos[i * 3] = p[0]; mpos[i * 3 + 1] = Math.max(0.1, p[1]); mpos[i * 3 + 2] = p[2]; }
    mgeo.attributes.position.needsUpdate = true; moteMesh.visible = open > 0.5;
    membrane.visible = (-camera.position.x - I.x) * f[0] + (camera.position.z - I.z) * f[1] < -0.2;      /* seen from outside the map (the camera trails the car on the way in) the ring is an open hoop */
  }
  return { x: I.x, z: I.z, h: I.h, f, r, a, b, cy, top, w: I.w, lane: I.lane, to: I.to, info: I, update, show: (tex, has) => { skin.uniforms.uTex.value = tex; skin.uniforms.uHas.value = has ? 1 : 0; }, group: grp };
});
LMAP.bake();      // (everything that throws light on this town's ground is in place now: 24_light.js)
