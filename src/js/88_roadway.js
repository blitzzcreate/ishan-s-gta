// =====================================================================================
// The two roads between the towns themselves: NE 85th St over the hill and SR 520, from the seam with the one town's streets to the seam with the other's. 15_links.js says how they run, how wide and
// how high they are, 88_roadkit.js has what they are made with. Here is what lies on them (asphalt, paint, curbs, sidewalks, shoulders, the bridge deck) and what stands on them (the median, rails, walls,
// lamps, signs). All of it is in the road's own group (88_roadside.js), so that none of it changes where the one town is changed for the other. It is for show only: where a car is stopped is up to L.room.
//   What belongs to the road is the strip from d = -(el + 0.9) to er + 0.9. Beside it the ground is to join at L.y + CURB; what stands there is in 88_side_hill.js, 88_side_sr520.js and 88_ends.js
// =====================================================================================
{
  const K = ROADKIT, { spot } = K, UP = [0, 1, 0], R0 = 3, HI = CURB, ease = (a, b, s) => { const t = clamp((s - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); }, mix = (a, b, t) => a + (b - a) * t;
  const WALK = 0xd9d5cb, TOP = 0xe4e2da, FACE = 0xc9c6bd, PAN = 0xaeaca4, GRIT = 0x857f72, EARTH = 0x6b6358;

  // ----------------------------------------------------------------------------- the ground, as strips along the road
  // One mesh. Its corners are given as s, d of the road and up above it; q: four numbers for the shader
  class Ground {
    constructor(L, per) { this.L = L; this.per = per; this.p = []; this.n = []; this.u = []; this.q = []; this.c = []; this.i = []; this.k = 0; }
    // n: its normal: to the right, up, along the road; along: it stands, and is so many meters along the face it is on (whose picture runs that way and up: it has to change from one end to the other, or the bumps of the surface divide by nothing and glitter)
    pt(s, d, up, n, q, c, along) {
      const o = this.L.at(s, d, {}), g = this.L.g(s), f0 = Math.sin(o.h), f1 = Math.cos(o.h), a = n[2] - g * n[1], x = f1 * n[0] + f0 * a, z = f1 * a - f0 * n[0], l = Math.hypot(x, n[1], z) || 1, e = 1 / this.per;
      this.p.push(o.x, o.y + up, o.z); this.n.push(x / l, n[1] / l, z / l); if (along !== undefined) this.u.push(along * e, up * e); else this.u.push(o.x * e, o.z * e); this.q.push(...q); const h = col(c); this.c.push(h.r, h.g, h.b); return this.k++;
    }
    quad(a, b, c, d) {      // four corners in order around it; which way round it has to be turned is up to their normal
      const P = this.p, N = this.n, v = (i, j) => P[i * 3 + j], w = (a, b, c) => { const x1 = v(b, 0) - v(a, 0), y1 = v(b, 1) - v(a, 1), z1 = v(b, 2) - v(a, 2), x2 = v(c, 0) - v(a, 0), y2 = v(c, 1) - v(a, 1), z2 = v(c, 2) - v(a, 2); return (y1 * z2 - z1 * y2) * N[a * 3] + (z1 * x2 - x1 * z2) * N[a * 3 + 1] + (x1 * y2 - y1 * x2) * N[a * 3 + 2]; };
      for (const [e, f, g] of [[a, b, c], [a, c, d]]) { const t = w(e, f, g); if (Math.abs(t) < 1e-7) continue; if (t > 0) this.i.push(e, f, g); else this.i.push(e, g, f); }
    }
    // from the line f to the line g (each s -> [how far out, up]) at the places T along the road; sd: the side of the road (1 right, -1 left: there "out" is to the left). w: s -> where the curb is; kind: 0 plain, 1 a curb or a gutter, 2 a sidewalk
    strip(T, sd, w, f, g, color, kind) {
      let last = null; const R = T.map(s => { const a = f(s), b = g(s), x = b[0] - a[0], y = b[1] - a[1]; return { s, a, b, x, y, l: Math.hypot(x, y) }; }), wide = q => q && q.l >= 0.004;
      R.forEach((q, m) => {      // (where it narrows to nothing it ends in a point)
        const r = wide(q) ? q : wide(R[m - 1]) ? R[m - 1] : wide(R[m + 1]) ? R[m + 1] : null; if (!r) { last = null; return; } const { s, a, b } = q, n = [-sd * r.y / r.l, r.x / r.l, 0], c = typeof color === 'function' ? color(s) : color, e = w(s), along = Math.abs(r.x) < Math.abs(r.y) ? s : undefined;
        const i = this.pt(s, sd * a[0], a[1], n, [a[0] - e, s, kind, 0], c, along), j = this.pt(s, sd * b[0], b[1], n, [b[0] - e, s, kind, 0], c, along); if (last !== null) this.quad(last, last + 1, j, i); last = i;
      });
    }
    mesh(parent, mat) { if (!this.i.length) return null; const g = new THREE.BufferGeometry(); for (const [k, a, n] of [['position', this.p, 3], ['normal', this.n, 3], ['uv', this.u, 2], ['aRd', this.q, 4], ['color', this.c, 3]]) g.setAttribute(k, new THREE.Float32BufferAttribute(a, n)); g.setIndex(this.i); const m = new THREE.Mesh(g, mat); m.receiveShadow = true; parent.add(m); return m; }
  }
  // Concrete beside the road: joints every 1.52 m in a sidewalk and every 3.05 m in a curb, no two slabs quite alike, dirt where the water runs
  const edgeMat = (() => { let m = null; return () => m || (m = surfMat('concrete', { vertexColors: true, up: false, far: 0.6, wet: 0.75, vpars: 'attribute vec4 aRd; varying vec4 vRd;', vert: 'vRd = aRd;', pars: 'varying vec4 vRd; float cln( float x, float h, float w ) { return clamp( ( h - abs( x ) ) / w + 0.5, 0.0, 1.0 ) * min( 1.0, 2.0 * h / w ); }', extra: `
 { float wu = vRd.x, ws = vRd.y, wk = vRd.z, fs = fwidth( ws ) + 1e-4, fu = fwidth( wu ) + 1e-4; vec4 k1 = texture2D( tNoise, vec2( wu * 0.21 + 0.3, ws * 0.013 ) ), k2 = texture2D( tNoise, vec2( wu * 0.9, ws * 0.09 ) );
 if ( wk > 0.5 ) { float ev = wk > 1.5 ? 1.52 : 3.05, jt = cln( ( fract( ws / ev + 0.5 ) - 0.5 ) * ev, 0.009, fs ), cu = wk > 1.5 ? floor( ( wu - 1.6 ) / 1.52 ) : 0.0, hh = fract( sin( floor( ws / ev ) * 12.9898 + cu * 78.233 ) * 43758.5453 ); if ( wk > 1.5 ) jt = max( jt, cln( ( fract( ( wu - 1.6 ) / 1.52 + 0.5 ) - 0.5 ) * 1.52, 0.008, fu ) ); diffuseColor.rgb *= ( 0.90 + 0.15 * hh ) * ( 1.0 - 0.62 * jt ); }
 diffuseColor.rgb *= 0.86 + 0.28 * k1.g; diffuseColor.rgb *= 1.0 - 0.22 * smoothstep( 0.52, 0.72, k2.r ) * step( 0.1, wu ); if ( wu < 0.03 ) diffuseColor.rgb *= 1.0 - 0.34 * smoothstep( -0.42, 0.0, wu ) * ( 0.35 + 0.65 * k1.r ); }` })); })();
  const bySide = (sd, a) => Array.isArray(a) ? a[sd > 0 ? 1 : 0] : a;

  // The ground of a road. o: from, to: its seams; w: [s -> where the curb or the edge of the asphalt is on the left, on the right]; pan: s -> how wide the gutter is; high: s -> how high the curb is, as a part of CURB; grit: s -> whether what lies beside
  // the asphalt is the paved slope under a guard rail and not a sidewalk; decks: [[from, to, 'asphalt' or 'concrete', whether it reaches as far as the walls]]; gaps: stretches without anything beside the asphalt; rumble, slab: 88_roadkit.js
  function lay(k, o) {
    const L = k.L, E = new Ground(L, 3.2), A = new Ground(L, 2.7), C = new Ground(L, 2.7), more = [], cuts = L.cuts, white = new K.Tape(), wf = sd => bySide(sd, o.w), ef = sd => s => (sd > 0 ? L.er(s) : L.el(s)) + 0.9;
    for (const [, c, a, street] of cuts) for (const q of street ? [a, a + R0] : [a, a + 1.2]) more.push(c - q, c + q); more.push(...o.more || []);
    const cut = (a, b) => { const T = [a, b]; for (let s = Math.ceil((a + 0.2) / 2) * 2; s < b - 0.2; s += 2) T.push(s); for (const s of more) if (s > a + 0.01 && s < b - 0.01) T.push(s); return [...new Set(T)].sort((p, q) => p - q); };
    const out = (sd, wall) => s => wall ? (sd > 0 ? L.er(s) : L.el(s)) + 0.02 : wf(sd)(s) - o.pan(s);
    for (const [a, b, surf, wall] of o.decks) { const D = surf === 'concrete' ? C : A; let last = null; for (const s of cut(a, b)) { const l = out(-1, wall)(s), r = out(1, wall)(s), i = D.pt(s, -l, 0, UP, [-l, s, 0, l + r], 0xffffff); D.pt(s, r, 0, UP, [r, s, l + r, 0], 0xffffff); if (last !== null) D.quad(last, last + 1, i + 1, i); last = i; } }
    for (const sd of [1, -1]) {
      const w = wf(sd), e = ef(sd), mine = cuts.filter(q => q[0] === sd), drive = mine.filter(q => !q[3]), street = mine.filter(q => q[3]), walk = s => o.grit(s) ? GRIT : WALK, kind = 2;
      const h = s => { let v = o.high(s); for (const [, c, a] of drive) v = Math.min(v, clamp((Math.abs(s - c) - a) / 1.2, 0, 1) * 0.86 + 0.14); return v * HI; };      // (let down to 2 cm at a driveway)
      for (const [a, b] of K.pieces(o.from, o.to, (o.gaps || []).map(q => [(q[0] + q[1]) / 2, (q[1] - q[0]) / 2]))) { const T = cut(a, b); E.strip(T, sd, w, s => [w(s) - o.pan(s), 0], s => [w(s), 0], PAN, 1); }
      for (const [a, b] of K.pieces(o.from, o.to, (o.gaps || []).map(q => [(q[0] + q[1]) / 2, (q[1] - q[0]) / 2]).concat(street.map(q => [q[1], q[2] + R0])))) {
        const T = cut(a, b), m = s => Math.min(w(s) + 1.6, e(s) - 0.3); E.strip(T, sd, w, s => [w(s), -0.03 * Math.min(1, h(s) * 20)], s => [w(s), h(s)], FACE, 1); E.strip(T, sd, w, s => [w(s), h(s)], s => [w(s) + 0.17, h(s) + 0.002], s => o.grit(s) ? GRIT : TOP, 1);
        for (const [p, q] of split(T, o.grit)) { const kn = o.grit((T[p] + T[q]) / 2) ? 0 : kind, Q = T.slice(p, q + 1); E.strip(Q, sd, w, s => [w(s) + 0.17, h(s) + 0.002], s => [m(s), HI], walk, kn); E.strip(Q, sd, w, s => [m(s), HI], s => [e(s), HI], walk, kn); }
        E.strip(T, sd, w, s => [e(s), HI], s => [e(s), -0.35], EARTH, 0); for (const [s, f] of [[a, -1], [b, 1]]) if (s > o.from + 0.1 && s < o.to - 0.1 && !street.some(q => Math.abs(Math.abs(s - q[1]) - q[2] - R0) < 0.1)) { const I = [[w(s), -0.35], [w(s), h(s)], [e(s), HI], [e(s), -0.35]].map(p => E.pt(s, sd * p[0], p[1], [0, 0, f], [1, s, 0, 0], PAN, p[0])); E.quad(...I); }
      }
      for (const [, c, a] of street) corner(L, E, A, white, sd, c, a, w(c), e(c));
    }
    for (const q of E.dots || []) K.kit(k).T.quadUp(q[0], q[1], q[2], q[3], DECAL.uv(14, q[4], 0, q[4] + 0.25, 0.42)); if (o.also) o.also(E, cut);
    const all = [A.mesh(k.G, K.roadMat('asphalt', { rumble: o.rumble })), E.mesh(k.G, edgeMat())]; if (C.k) all.push(C.mesh(k.G, K.roadMat('concrete', { slab: o.slab }))); return { white, all };
  }
  // the pieces of a list of places over which something stays true or stays false
  function split(T, f) { const out = []; let a = 0; for (let i = 1; i < T.length; i++) { const v = !!f((T[i - 1] + T[i]) / 2), n = i + 1 < T.length ? !!f((T[i] + T[i + 1]) / 2) : !v; if (n !== v) { out.push([a, i]); a = i; } } return out; }
  // Where a side street opens: the curb turns the corner on either side, let down with a ramp for the crossing, and the asphalt goes on to the end of the strip
  function corner(L, E, A, white, sd, c, a, w, e) {
    const wd = w + R0, rise = d => 0.02 * clamp((d - w) / (e - w), 0, 1), TH = []; for (let i = 0; i <= 14; i++) TH.push(i / 14 * Math.PI / 2);
    const low = t => { const u = t / D2R; return HI * (0.14 + 0.86 * Math.max(clamp((52 - u) / 12, 0, 1), clamp((u - 82) / 9, 0, 1))); };
    for (const dir of [1, -1]) {
      const sc = c - dir * (a + R0), at = (t, q) => [sc + dir * q * Math.sin(t), sd * (wd - q * Math.cos(t))], rings = [[R0, () => -0.03, FACE, 1], [R0, low, TOP, 1], [R0 - 0.17, t => low(t) + 0.002, WALK, 2], [R0 - 1.5, () => HI, WALK, 2], [0.01, () => HI]];
      for (let j = 0; j < 4; j++) { const [q0, h0, color, kind] = rings[j], [q1, h1] = rings[j + 1]; let last = null; for (const t of TH) { const u0 = h0(t), u1 = h1(t), m = j ? clamp((u1 - u0) / (q0 - q1), 0, 0.3) : 0, n = j ? [-sd * Math.cos(t) * m, 1, dir * Math.sin(t) * m] : [-sd * Math.cos(t), 0, dir * Math.sin(t)], P = at(t, q0), Q = at(t, q1), along = j ? undefined : sc + dir * t * R0, i = E.pt(P[0], P[1], u0, n, [Math.abs(P[1]) - w, P[0], kind, 0], color, along); E.pt(Q[0], Q[1], u1, n, [Math.abs(Q[1]) - w, Q[0], kind, 0], color, along); if (last !== null) E.quad(last, last + 1, i + 1, i); last = i; } }
      const s1 = sc + dir * R0, T = [Math.min(sc, s1), Math.max(sc, s1)], W = () => w; E.strip(T, sd, W, () => [wd, HI], () => [e, HI], WALK, 2); E.strip(T, sd, W, () => [e, HI], () => [e, -0.35], EARTH, 0);
      E.quad(...[[wd, -0.03], [wd, HI], [e, HI], [e, -0.03]].map(p => E.pt(s1, sd * p[0], p[1], [0, 0, dir], [0, s1, 0, 0], FACE, p[0])));
      const kt = (t, q) => { const P = at(t, q), u = low(t); return spot(L, P[0], P[1], u + (HI - u) * clamp((R0 - 0.17 - q) / 1.33, 0, 1) + 0.008).slice(0, 3); }; E.dots = E.dots || []; const TT = [56, 62, 68, 74, 80].map(v => v * D2R); for (let i = 0; i < 4; i++) E.dots.push([kt(TT[i], R0 - 0.24), kt(TT[i + 1], R0 - 0.24), kt(TT[i + 1], R0 - 0.86), kt(TT[i], R0 - 0.86), i / 4]);
    }
    let last = null; const S = [...TH.map(t => [c - a - R0 + R0 * Math.sin(t), wd - R0 * Math.cos(t)]), [c - a, e], [c, e], [c + a, e], ...TH.slice().reverse().map(t => [c + a + R0 - R0 * Math.sin(t), wd - R0 * Math.cos(t)])];
    for (const [s, d] of S) { const i = A.pt(s, sd * w, 0, UP, [sd * w, s, 3, 3], 0xffffff); A.pt(s, sd * d, rise(d), UP, [sd * d, s, 3, 3], 0xffffff); if (last !== null) A.quad(last, last + 1, i + 1, i); last = i; }
    for (let s = c - a + 0.65; s < c + a - 0.4; s += 1.05) white.seg(spot(L, s, sd * (w + 0.95), rise(w + 0.95) + 0.012), spot(L, s, sd * (w + 3.05), rise(w + 3.05) + 0.012), 0.5);
  }

  // ----------------------------------------------------------------------------- what lies on it
  const axis = L => K.along(L, 0, L.S, 0, { step: 2 }), Y = 0.012, HOLE = DECAL.uv(10), PATCH = DECAL.uv(12);
  // a picture whose width runs along the road
  const flatOn = (k, L, s, d, long, wide, uv, up) => { const P = (i, j) => spot(L, s + i * long / 2, d + j * wide / 2, up).slice(0, 3); K.kit(k).T.quadUp(P(1, -1), P(-1, -1), P(-1, 1), P(1, 1), uv); };
  // Years of traffic and weather: cracks and seams sealed with tar, places dug up and filled again, covers, drains at the curb. o: from, to, seed; lanes: [s -> the middle of a lane, or null]; seams: [[d, how much of the way], ...]; drain: (side, s) -> how far out the drains are
  function age(k, ax, T, o) {
    const L = k.L, r = mulberry(o.seed), wide = s => [-L.wl(s) + 0.7, L.wr(s) - 0.7], any = s => { const w = wide(s); return w[0] + r() * (w[1] - w[0]); }, ok = (s, d) => s > o.from + 0.3 && s < o.to - 0.3 && d > wide(s)[0] && d < wide(s)[1] && L.paved(s, d), up = 0.007, lane = s => { const l = o.lanes.map(f => f(s)).filter(d => d !== null); return l.length ? l[Math.floor(r() * l.length)] : null; };
    for (let s = o.from + 5 + r() * 12; s < o.to - 4; s += 7 + r() * 23) {
      let x = s, d = any(s), a = (r() < 0.55 ? (r() < 0.5 ? 90 : -90) + (r() - 0.5) * 30 : (r() - 0.5) * 20) * D2R; const w = 0.035 + r() * 0.05, n = 5 + Math.floor(r() * 12);
      for (let i = 0; i < n; i++) { a += (r() - 0.5) * 34 * D2R; const l = 0.28 + r() * 0.4, s1 = x + Math.cos(a) * l, d1 = d + Math.sin(a) * l; if (!ok(x, d) || !ok(s1, d1)) break; T.tar.seg(spot(L, x, d, up), spot(L, s1, d1, up), w); x = s1; d = d1; }
    }
    for (const [d, much] of o.seams || []) for (let s = o.from + r() * 30; s < o.to - 8;) { const l = 8 + r() * 34, e = Math.min(o.to - 1, s + l), p = r() * 9; if (r() < much) T.tar.add(ax, u => (typeof d === 'function' ? d(u) : d) + 0.035 * Math.sin(u * 0.9 + p) + 0.02 * Math.sin(u * 2.3 + p * 3), 0.05, { from: s, to: e, lift: up }); s = e + 1 + r() * 8; }
    for (let s = o.from + 14 + r() * 40; s < o.to - 10; s += 45 + r() * 70) { const d = lane(s); if (d !== null) K.mark(k, L, s, d + (r() - 0.5) * 0.6, 1.2 + r() * 1.3, 1.6 + r() * 3.4, PATCH, r() < 0.5, 0.009); }
    for (let s = o.from + 20 + r() * 30; s < o.to - 8; s += 44 + r() * 60) { const d = lane(s); if (o.holes !== false && d !== null) K.mark(k, L, s, d + (r() - 0.5) * 1.2, 0.78, 0.78, HOLE, false, 0.011); }
    if (o.drain) for (const sd of [1, -1]) for (let s = o.from + 12 + r() * 30; s < o.to - 6; s += 48 + r() * 26) if (!L.cuts.some(q => q[0] === sd && Math.abs(q[1] - s) < q[2] + R0 + 1)) flatOn(k, L, s, sd * o.drain(sd, s), 0.9, 0.48, DECAL.uv(11, 0, 0.22, 1, 0.78), 0.012);
    for (const s of [o.from, o.to]) { const w = [-L.wl(s) + 0.43, L.wr(s) - 0.43], n = 12; let p = spot(L, s, w[0], up); for (let i = 1; i <= n; i++) { const q = spot(L, s + (i < n ? (r() - 0.5) * 0.06 : 0), w[0] + (w[1] - w[0]) * i / n, up); T.tar.seg(p, q, 0.07); p = q; } }      // (where the paving meets that of the town)
  }
  const tapes = white => ({ white: white || new K.Tape(), yellow: new K.Tape(), tar: new K.Tape(), wear: new K.Tape() });
  const paint = (k, T) => { T.tar.mesh(k.G, K.tar(), -2); T.white.mesh(k.G, K.paint('white'), -1); T.yellow.mesh(k.G, K.paint('yellow'), -1); T.wear.mesh(k.G, K.wear(), 1); };
  const BEND = [[-0.55, 0], [-0.35, 0], [-0.35, 2.93], [0.47, 4.06], [0.726, 3.87], [1.14, 5.12], [0.054, 4.37], [0.31, 4.18], [-0.55, 3.06]], bend = (T, L, s, d, dir) => T.poly(BEND.map(p => spot(L, s + dir * p[1], d + dir * p[0], Y).slice(0, 3)));      // the arrow that sends a lane over to the right
  const DASH = [3.05, 9.15], DOTS = [0.9, 2.75], LEFT = DECAL.uv(1, 0.22, 0, 0.78, 1), AHEAD1 = DECAL.uv(0, 0.22, 0, 0.78, 1);

  // ----------------------------------------------------------------------------- what stands on it
  const edgeOf = (L, sd) => s => sd > 0 ? L.er(s) : L.el(s);
  function lamps(k, foot) { const L = k.L; for (const q of L.lamps) { if (q.two && q.a < 0) continue; const [x, y, z, h] = spot(L, q.s, q.d, q.two ? foot : HI); K.lamp(k, x, y, z, h / D2R + 90 * q.a, q.two ? { two: true, H: 9.1 - foot } : {}); } }
  const signs = k => (s, sd, dir, art, o) => K.post(k, k.L, s, sd * (edgeOf(k.L, sd)(s) + 0.6), dir, art, o);
  const way = deg => K.print('way' + deg, 0.53, 0.38, 230, (g, W, H) => { K.ink.plate(g, W, H, K.ink.WHITE, K.ink.BLACK, 1.2, 3.5, 1.1); K.ink.arrow(g, W / 2, H / 2, 27, deg, K.ink.BLACK); });
  const to405 = (dir, city, a) => K.art.guide([[{ i: 405, s: 52 }, { t: dir, cap: 28 }], { t: city, cap: 32 }, { a, s: 42 }], 3.0, 2.3);

  // ----------------------------------------------------------------------------- NE 85th St: two lanes out of Kirkland, then two each way with a turning lane between them
  ROADSIDE.part('hill', k => {
    const L = k.L, A = 2, B = 640, ax = axis(L), { white } = lay(k, { from: A, to: B, w: [s => L.wl(s), s => L.wr(s)], pan: () => 0.43, high: () => 1, grit: () => false, decks: [[A, B, 'asphalt']] }), T = tapes(white), trail = [1, -1].map(sd => L.cuts.find(q => q[0] === sd && q[1] > 590)[1]), cross = d => trail[0] + (trail[1] - trail[0]) * (0.5 - d / 24.4), big = L.cuts.filter(q => q[3]).map(q => [q[1], q[2] + 2]).concat([[cross(0), 2.35]]);      // (cross: where the trail goes over the road, whose stripes are in 88_ends.js. The lines stop short of it)
    const mid = s => 0.135 + 1.615 * ease(46, 100, s), line = s => L.wr(s) - 3.75;
    for (const sd of [1, -1]) {
      for (const [a, b] of K.pieces(A, B, big)) { T.yellow.add(ax, s => sd * mid(s), 0.12, { from: a, to: b, lift: Y }); if (b > 101) T.yellow.add(ax, sd * 1.49, 0.11, { from: Math.max(a, 101), to: b, dash: DASH, phase: a > 101 ? 3 : 0, lift: Y }); }
      const c = cross(sd * 4.95); T.white.add(ax, s => sd * line(s), 0.12, { from: sd > 0 ? 104 : 120, to: c - 2, dash: DASH, lift: Y }); T.white.add(ax, s => sd * line(s), 0.12, { from: c + 2, to: B, dash: DASH, phase: sd > 0 ? 6 : 4, lift: Y });
      for (const d of [2.25, 3.0, 3.75, 4.35, 5.55, 6.3, 7.05, 7.8]) { const s = c - sd * 8.2; T.white.poly([[-0.25, 0.4], [0.25, 0.4], [0, -0.4]].map(p => spot(L, s + sd * p[1], sd * (d + p[0]), Y).slice(0, 3))); }      // teeth: wait here for those on the trail
      T.wear.add(ax, L.lane(sd), 3, { from: A, to: B, lift: 0.005, pic: 9 }); T.wear.add(ax, sd * 3.35, s => 3 * ease(sd > 0 ? 86 : 98, sd > 0 ? 104 : 126, s) + 0.01, { from: sd > 0 ? 86 : 98, to: B, lift: 0.005, pic: 9 });
    }
    T.white.add(ax, line, 0.12, { from: 80, to: 104, dash: DOTS, lift: Y }); for (let s = 67; s < 97; s += 3.7) { const h = mid(s) - 0.12; T.yellow.seg(spot(L, s - h, -h, Y), spot(L, s + h, h, Y), 0.3); }
    for (const s of [160, 134]) bend(T.white, L, s, -3.3, -1); for (const s of [112, 196, 253, 303, 334, 374, 428, 486, 540, 584]) { K.mark(k, L, s, 0, 1.45, 2.9, LEFT); K.mark(k, L, s + 7.6, 0, 1.45, 2.9, LEFT, true); }
    age(k, ax, T, { from: A, to: B, seed: 8501, lanes: [L.lane(1), L.lane(-1), s => s > 112 ? 3.35 : null, s => s > 130 ? -3.35 : null], seams: [[s => line(s) + 0.3, 0.4], [s => -line(s) - 0.25, 0.45], [s => mid(s) + 0.35, 0.3]], drain: (sd, s) => (sd > 0 ? L.wr(s) : L.wl(s)) - 0.33 }); paint(k, T);
  });
  ROADSIDE.part('hill', k => {
    const L = k.L, S = signs(k), art = K.art, line = (sd, a, b) => K.along(L, a, b, s => sd * (edgeOf(L, sd)(s) + 0.1), { step: 2, up: HI }); lamps(k);
    for (const sd of [1, -1]) {
      const gaps = L.cuts.filter(q => q[0] === sd).map(q => [q[1], q[2] + 0.35]); for (const [a, b] of K.pieces(sd > 0 ? 7.6 : 14.2, 440, sd > 0 ? gaps.concat([[118, 4]]) : gaps)) K.fence(k, line(sd, a, b));      // (it begins where the town ends and cars are held by the road: 29_ends.js; at 118 it is open for the bus stop: 88_side_hill.js)
      for (const [a, b] of K.pieces(441, 638, gaps)) K.rail(k, line(sd, a, b), { side: sd, wood: true });
      K.studs(k, L, s => sd * (L.wr(s) - 3.75), { from: 122, to: 636, back: sd < 0 }); K.studs(k, L, sd * 1.62, { from: 110, to: 636, color: 'yellow', both: true });
    }
    S(56, 1, 1, art.speed(35)); S(56, -1, -1, art.speed(25)); S(106, 1, 1, art.route(405, 'JCT')); S(161, 1, 1, [way(90), art.route(405, 'SOUTH')]); S(262, 1, 1, [way(-90), art.route(405, 'NORTH')]); S(322, 1, 1, art.speed(35)); S(375, 1, 1, [art.plate('6%', { w: 0.61, h: 0.46, bg: K.ink.YELLOW, cap: 13 }), art.warn('hill')]);
    S(480, 1, 1, art.city('Redmond', '73,256')); S(524, 1, 1, art.speed(35)); S(614, 1, 1, art.speed(30)); S(618, -1, -1, art.speed(35)); S(456, -1, -1, art.route(405, 'JCT')); S(288, -1, -1, [way(90), art.route(405, 'NORTH')]); S(262, -1, -1, [way(-90), art.route(405, 'SOUTH')]);
    S(200, -1, -1, [art.plate('6%', { w: 0.61, h: 0.46, bg: K.ink.YELLOW, cap: 13 }), art.warn('hill')]); S(184, -1, -1, art.warn('left')); S(150, -1, -1, art.city('Kirkland', '92,175'));
    K.gantry(k, L, 136, { a: L.er(136) + 0.65, reach: 1.2, up: HI, boards: [{ art: to405('SOUTH', 'Renton', 45), d: 7.0, dir: 1 }, { art: to405('NORTH', 'Everett', -45), d: 3.1, dir: 1 }] }); K.gantry(k, L, 316, { a: -L.el(316) - 0.65, reach: -1.2, up: HI, boards: [{ art: to405('NORTH', 'Everett', 45), d: -7.0, dir: -1 }, { art: to405('SOUTH', 'Renton', -45), d: -3.1, dir: -1 }] });
    for (const [s, sd, name] of [[347.2, 1, '124th Ave NE'], [407.4, -1, '128th Ave NE']]) { const [x, y, z, h] = spot(L, s, sd * (L.er(s) + 0.35), HI); K.blades(k, x, y, z, [['NE 85th St', h / D2R], [name, h / D2R + 90]]); }
  });

  // ----------------------------------------------------------------------------- SR 520: 166th Ave NE widens into a freeway with a wall down its middle; past the bridge over I-405 it is NE 6th St
  ROADSIDE.part('sr520', k => {
    const L = k.L, A = 96, B = 699, ax = axis(L), in1 = s => 1 - ease(A, 112, s), end = s => ease(678, B, s), { white } = lay(k, {
      from: A, to: B, w: [s => L.wl(s) + 0.06 * in1(s) + 0.12 * end(s), s => L.wr(s) - 0.06 * in1(s) + 0.05 * end(s)], pan: s => 0.43 * (1 - ease(126, 134, s) + ease(622, 630, s)), high: s => s < 300 ? clamp((129.5 - s) / 3, 0, 1) : clamp((s - 621) / 3, 0, 1), grit: s => s > 129.5 && s < 500, more: [126.5, 129.5, 621, 624],
      decks: [[A, 500, 'asphalt'], [500, 503, 'asphalt', 1], [503, 617, 'concrete', 1], [617, 620, 'asphalt', 1], [620, B, 'asphalt']], gaps: [[500, 620]], rumble: [10.3, 10.3, 206, 494], slab: [2000, 2000, -1000],
      also: (E, cut) => { const w = s => L.mh(s) - 0.44; E.strip(cut(175.4, 686.6), 1, () => 0, s => [L.mc(s) - w(s), 0.96], s => [L.mc(s) + w(s), 0.96], EARTH, 0); }
    }), T = tapes(white), go = ease;
    // the edge of the lanes toward the middle, the line between the lanes and the edge toward the shoulder: right of the middle for those who drive to Bellevue, left of it for the others
    const yr = s => s < 300 ? mix(mix(0.06, 0.135, ease(A, 110, s)), 1.95, go(118, 176, s)) : mix(1.95, -0.38, go(600, 692, s)), yl = s => s < 300 ? mix(mix(-0.20, -0.135, ease(A, 110, s)), -1.95, go(118, 176, s)) : mix(-1.95, -2.80, go(600, 692, s)), er = s => L.lane(1)(s) + 1.8, el = s => L.lane(-1)(s) - 1.8, lr = s => s < 300 ? er(s) - 3.6 : mix(5.55, 6.10, go(600, 692, s)), ll = s => s < 300 ? el(s) + 3.6 : mix(-5.55, -5.96, go(600, 692, s)), n3 = s => mix((yr(s) + lr(s)) / 2, 2.79, go(668, 692, s));
    T.yellow.add(ax, yr, 0.12, { from: A, to: B, lift: Y }); T.yellow.add(ax, yl, 0.12, { from: A, to: B, lift: Y }); for (let s = 134; s < 169; s += 4.2) { const h = yr(s) - 0.12; T.yellow.seg(spot(L, s - h, -h, Y), spot(L, s + h, h, Y), 0.35); }
    T.white.add(ax, er, 0.13, { from: 126, to: 648, lift: Y }); T.white.add(ax, el, 0.13, { from: 126, to: 640, lift: Y }); T.white.add(ax, lr, 0.12, { from: 160, to: 196, dash: DOTS, lift: Y }); T.white.add(ax, lr, 0.12, { from: 196, to: B, dash: DASH, lift: Y }); T.white.add(ax, ll, 0.12, { from: 216, to: B, dash: DASH, lift: Y });
    T.white.add(ax, n3, 0.12, { from: 654, to: 674, dash: DOTS, lift: Y }); T.white.add(ax, n3, 0.12, { from: 676, to: B, dash: DASH, lift: Y }); for (const s of [264, 238]) bend(T.white, L, s, -3.75, -1);
    const inner = sd => s => sd < 0 ? (yl(s) + ll(s)) / 2 : ((s < 654 ? yr(s) : n3(s)) + lr(s)) / 2; for (const sd of [1, -1]) { T.wear.add(ax, L.lane(sd), 3.05, { from: A, to: B, lift: 0.005, pic: 9 }); T.wear.add(ax, inner(sd), s => 3.05 * ease(sd > 0 ? 166 : 176, sd > 0 ? 192 : 212, s) + 0.01, { from: sd > 0 ? 166 : 176, to: B, lift: 0.005, pic: 9 }); }
    for (const s of [668]) { K.mark(k, L, s, 7.6, 1.45, 2.9, AHEAD1); K.mark(k, L, s, 4.4, 1.45, 2.9, AHEAD1); }
    for (const [a, b, seed] of [[A, 500, 5201], [620, B, 5202]]) age(k, ax, T, { from: a, to: b, seed, lanes: [L.lane(1), L.lane(-1), s => s > 200 ? inner(1)(s) : null, s => s > 216 ? inner(-1)(s) : null], seams: [[s => er(s) + 0.25, 0.5], [s => el(s) - 0.25, 0.5], [s => lr(s) + 0.2, 0.25], [s => ll(s) - 0.2, 0.25]], holes: a > 600, drain: (sd, s) => (sd > 0 ? L.wr(s) : L.wl(s)) - 0.33 });
    // the joints of the bridge: a seal of rubber between two edges of steel
    for (const s of [503, 560, 617]) { const e = [-L.el(s), L.er(s)], b = K.kit(k); T.tar.seg(spot(L, s, e[0], Y), spot(L, s, e[1], Y), 0.09); for (const j of [-0.075, 0.075]) for (const [a, c] of [[e[0], L.mc(s) - L.mh(s)], [L.mc(s) + L.mh(s), e[1]]]) { const p = spot(L, s + j, (a + c) / 2, 0.002); b.D.as('steel', 0.45).box(p[0], p[1], p[2], c - a, 0.02, 0.06, p[3], col(0x777b7d)); } }
    paint(k, T);
  });
  ROADSIDE.part('sr520', k => {
    const L = k.L, S = signs(k), art = K.art, b = K.kit(k), line = (sd, a, e, d = 0, up = 0, step = 3) => K.along(L, a, e, s => sd * (edgeOf(L, sd)(s) + d), { step, up }); lamps(k, 0.96);
    for (const sd of [1, -1]) {
      K.fence(k, line(sd, 96.6, 129.4, 0.1, HI, 2)); K.fence(k, line(sd, 621, 692.6, 0.1, HI, 2)); K.rail(k, line(sd, 130.6, 499.5), { side: sd, ends: [sd > 0 ? 'head' : 'turn', 'none'] }); K.wall(k, line(sd, 500, 620), { kind: 'parapet', side: sd, ends: true, joint: 8 });
      K.fence(k, line(sd, 500.6, 619.4, 0.30), { base: 0.81, h: 0.36, gap: 2.4, rails: [0.33], color: 0x82888b }); for (const s of [499.7, 620.3]) { const p = spot(L, s, sd * (edgeOf(L, sd)(s) + 0.24), 0.42); b.S.as('conc').rbox(p[0], p[1], p[2], 0.50, 1.16, 0.62, p[3], col(0xbdb9ae), 0.03); }
      K.wall(k, K.along(L, 175.4, 686.6, s => L.mc(s) + sd * L.mh(s), { step: 3 }), { kind: 'half', side: -sd, ends: true, joint: 6 }); for (let s = 182; s < 684; s += 18) { const p = spot(L, s, L.mc(s) + sd * (L.mh(s) - 0.11), 0.93); K.eye(k, p[0], p[1], p[2], p[3] / D2R, 'yellow', true); }
      K.studs(k, L, s => sd * 5.55, { from: sd > 0 ? 200 : 216, to: 598, back: sd < 0 }); K.studs(k, L, s => sd * 9.3, { from: 200, to: 598, step: 24.4, back: sd < 0 });
    }
    // what takes a car's blow at either end of the wall in the middle: a row of steel boxes that fold up, a striped nose in front, and a sign over it
    for (const [s, f] of [[172, 1], [690, -1]]) {
      const w = L.mh(s) * 2 - 0.12, at = (u, up, d = 0) => spot(L, s + f * u, L.mc(clamp(s + f * u, 172, 690)) + d, up); for (let i = 0; i < 4; i++) { const p = at(0.86 + i * 0.76, 0.43); b.S.as('steel', 0.5).rbox(p[0], p[1], p[2], w - 0.10 + i * 0.03, 0.72, 0.70, p[3], col(i % 2 ? 0x8e9396 : 0x9ca1a4), 0.03); for (const y of [0.25, 0.60]) { const q = at(0.86 + i * 0.76, y); b.D.as('steel', 0.4).box(q[0], q[1], q[2], w - 0.02 + i * 0.03, 0.12, 0.74, p[3], col(0xa7acae)); } }
      const n = at(0.24, 0.45), m = at(0.03, 0.12); b.S.as('gloss').rbox(n[0], n[1], n[2], w - 0.12, 0.80, 0.42, n[3], col(0xe0a21a), 0.12); K.board(k, m[0], m[1], m[2], n[3] / D2R + (f > 0 ? 180 : 0), art.stripes(1, 0.62, 0.62), { bare: true, w: Math.min(0.66, w - 0.3) }); K.post(k, L, s + f * 3.9, L.mc(s + f * 3.9), f, [art.keep()], { up: 0.96, y: 0.62, turn: 0 });
    }
    const west = art.guide([[{ sr: 520, s: 56 }, { t: 'WEST', cap: 30 }], { t: 'Seattle', cap: 36 }, { a: 180, s: 40 }], 3.4, 2.5), east = art.guide([[{ sr: 520, s: 56 }, { t: 'EAST', cap: 30 }], { t: 'Redmond', cap: 36 }], 3.4, 2.0), sixth = art.guide([{ t: 'NE 6th St', cap: 34 }, { t: 'Transit Center', cap: 30 }, { a: 180, s: 40 }], 3.8, 2.5);
    K.gantry(k, L, 236, { a: -13, b: 13, up: HI, boards: [{ art: west, d: 3.7, dir: 1 }, { art: sixth, d: 7.9, dir: 1 }, { art: art.guide([{ t: '166th Ave NE', cap: 34 }, { t: 'Downtown Redmond', cap: 30 }], 4.6, 1.7), d: -6.0, dir: -1 }] });
    K.gantry(k, L, 446, { a: -13, b: 13, up: HI, boards: [{ art: sixth, d: 2.9, dir: 1 }, { art: art.guide([[{ i: 405, s: 54 }, { t: 'NORTH', cap: 28 }], { t: 'Everett', cap: 34 }], 3.0, 2.0), d: 6.6, dir: 1 }, { art: art.guide([[{ i: 405, s: 54 }, { t: 'SOUTH', cap: 28 }], { t: 'Bellevue', cap: 32 }, { t: 'Renton', cap: 32 }], 3.0, 2.5), d: 9.9, dir: 1 }, { art: east, d: -5.6, dir: -1 }] });
    K.gantry(k, L, 372, { a: 13, reach: 3.2, up: HI, boards: [{ art: art.led(['I-405 S   8 MIN', 'SEATTLE  14 MIN']), d: 6.4, dir: 1 }] }); K.gantry(k, L, 642, { a: -L.el(642) - 0.6, reach: -3.0, up: HI, boards: [{ art: east, d: -6.3, dir: -1 }] });
    const on = art.plate(['FREEWAY', 'ENTRANCE'], { w: 0.76, h: 0.42, bg: K.ink.GREEN, c: K.ink.WHITE, cap: 9.5 }), no = art.plate(['PEDESTRIANS', 'BICYCLES', 'PROHIBITED'], { w: 0.76, h: 0.61, cap: 8 });
    S(108, 1, 1, [art.route(520, 'WEST'), on]); S(134, 1, 1, no); S(152, 1, 1, art.warn('divided')); S(214, 1, 1, art.speed(50)); S(262, 1, 1, art.mile(9)); S(405, 1, 1, art.speed(50)); S(470, 1, 1, art.city('Bellevue', '151,854')); S(626, 1, 1, art.speed(30)); S(650, 1, 1, art.warn('signal'));
    S(676, -1, -1, [art.route(520, 'EAST'), on]); S(660, -1, -1, no); S(628, -1, -1, art.speed(50)); S(480, -1, -1, art.mile(8)); S(400, -1, -1, art.speed(50)); S(278, -1, -1, art.warn('left')); S(214, -1, -1, art.speed(25)); S(205, -1, -1, art.warn('undivided')); S(196, -1, -1, art.city('Redmond', '73,256'));
  });
}
