// =====================================================================================
// SR 520 from Redmond to Bellevue: what is to be seen from it. The road runs through a wooded cut, under the bridge of 148th Ave NE (behind which the
// one town is changed for the other: 88_roads.js), and comes out of the trees in front of downtown Bellevue, where it crosses Interstate 405. The
// freeway lies in a cut of its own, on land that Bellevue leaves to it (15_links.js: KEEP), and is there only while Bellevue is. The road itself and
// what stands on it are in 88_roadside.js. A car cannot leave the road out here, so all of this is for show: nothing in it is solid.
//   land(s, g, e)            how high the ground lies s meters along the road, e meters out from its edge, on the left (g: -1) or the right (1) of it
//   k.sq, k.G, k.of(town)    see 88_roadside.js. Everything is told in the road's own meters
// =====================================================================================
const SR520 = (() => {
  const L = LINKS.byId('sr520'); if (!L) return null; const BV = LINKS.of('bellevue').find(q => q.L === L), CUT = LINKS.keep('bellevue').find(b => b[4]) || [722, 0, 800, 0];      // (BV: the road as Bellevue has it; CUT: the land of the freeway)
  const sm = (a, b, x) => { const t = clamp((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); }, ON = [-1, 1];
  const row = (T, s) => { let i = 1; while (i < T.length - 1 && T[i][0] < s) i++; const a = T[i - 1], b = T[i], t = sm(a[0], b[0], s); return a.map((v, j) => v + (b[j] - v) * t); };      // what a table [[s, value, value, ...], ...] has for s: it glides from line to line
  const EDGE = (s, g) => (g < 0 ? L.el(s) : L.er(s)) + 0.9, WIDE = (s, g) => L.span(s) - EDGE(s, g), at = (s, d, y) => { const o = L.at(s, d); return [o.x, y, o.z]; };
  // the banks: [s, how high the crest stands above the road, how far out it gets there, how far out the ground begins to go down to the town's]
  const BANK = {
    [-1]: [[134, 0, 4, 5], [168, 1.7, 6, 9], [205, 3.5, 7.5, 13], [240, 4.7, 8.5, 17], [300, 5.6, 9.5, 24], [430, 5.8, 9.5, 20], [470, 4.7, 8.5, 14], [508, 3.2, 6.5, 9], [530, 1.0, 4, 5], [544, 0, 3, 4], [700, 0, 3, 4]],
    1: [[134, 0, 4, 5], [168, 1.9, 6, 9], [205, 3.7, 7.5, 13], [240, 4.9, 8.5, 17], [300, 5.8, 9.5, 24], [420, 6.2, 9.5, 21], [452, 5.0, 8.5, 16], [482, 1.6, 8, 12], [504, 0.2, 8, 11], [700, 0, 3, 4]]
  };
  // the bridge over the road, square to it at s: how far along the road it reaches to either side of that, the height of its deck, where its walls stand (from the road's edge), and how far out its street stays level
  const OV = { s: 296, w: 7.4, top: 11.0, e: 1.5, far: 47 }, O = L.at(OV.s, 0), OF = [Math.sin(O.h), Math.cos(O.h)], OR = [OF[1], -OF[0]];
  const over = (u, y, v) => [O.x + OR[0] * u + OF[0] * v, y, O.z + OR[1] * u + OF[1] * v];      // u: to the right along its street; v: on toward Bellevue
  const ramp = (x, z) => { const dx = x - O.x, dz = z - O.z, u = Math.abs(dx * OR[0] + dz * OR[1]), v = Math.abs(dx * OF[0] + dz * OF[1]); return OV.top - 0.12 - Math.max(0, v - OV.w - 0.9) / 1.65 - Math.max(0, u - OV.far) / 1.9; };      // the bank that carries its street up to it
  const swell = (x, z) => (TX.at(x * 0.0137 + 0.3, z * 0.0137 + 0.1, 0) - 0.5) * 2.4 + (TX.at(x * 0.051, z * 0.051 + 0.4, 0) - 0.5) * 0.8;
  function land(s, g, e) {
    const w = WIDE(s, g), [, h, a, b0] = row(BANK[g], s), b = Math.min(b0, w * 0.55), p = L.at(s, g * (EDGE(s, g) + e)), near = sm(26, 14, Math.abs(s - OV.s));
    let y = L.y(s) + CURB + h * sm(2.8, a, e) - 0.28 * sm(0.9, 2.2, e) * sm(4.6, 2.8, e) * Math.min(1, h) * (1 - near); y += swell(p.x, p.z) * sm(4.5, 10, e) * clamp(h / 5, 0.1, 1);
    const up = ramp(p.x, p.z); if (up > y && e > OV.e) y += (up - y) * sm(OV.e + 0.1, OV.e + 0.7, e);
    const t = Math.max(0, (e - b) / Math.max(1, w - b)); y += (CURB - y) * (t < 1 ? t * t * (1.9 - 0.9 * t) : 1 + (t - 1) * 1.1);      // (it comes down onto the town's ground at a slope and goes on into it, so that the two never lie in one plane)
    return CURB - 0.1 + (y - CURB + 0.1) * sm(133, 146, s) * sm(655, 642, s);      // (where the road comes out of a street the land beside it belongs to 88_ends.js)
  }

  // ----------------------------------------------------------------------------- the ground: rough grass, under the trees needles, moss and litter, by the road a strip of gravel. Its pattern goes by the road's own meters, so
  // that it stays where it is when the towns are changed. ground (of each corner): how much it is woods, how much gravel, how dry the grass is
  const GROUND = surfMat('grass', { color: 0xcbd7b4, far: 0.75, tint2: 0xddd096, up: false, side: THREE.DoubleSide, vpars: 'attribute vec3 ground; varying vec3 vGr; varying vec3 vLP;', vert: 'vGr = ground; vLP = vec3( - position.x, position.y, position.z );',
    pars: 'varying vec3 vGr; varying vec3 vLP; uniform sampler2D tDirt, tDirtN, tGravel, tGravelN;\n#define vGP vLP', extra: `
 { vec4 a = texture2D( tNoise, vGP.xz * 0.083 ), b = texture2D( tNoise, vGP.zx * 0.41 + 0.2 ); vec2 du = gu * 0.87 + 0.31; float wd = smoothstep( 0.36, 0.64, vGr.x + ( a.r - 0.5 ) * 0.9 * step( 0.02, vGr.x ) + ( b.r - 0.5 ) * 0.35 * step( 0.02, vGr.x ) );
   diffuseColor.rgb *= mix( vec3( 1.0 ), vec3( 1.10, 0.98, 0.78 ), vGr.z * smoothstep( 0.35, 0.65, a.g * 0.5 + b.r * 0.5 ) );
   vec4 dm = texture2D( tDirt, du ), dn = texture2D( tDirtN, du ); vec3 lit = mapTexelToLinear( dm ).rgb * vec3( 0.62, 0.47, 0.32 ) * ( 0.72 + 0.6 * b.g ), moss = vec3( 0.040, 0.060, 0.017 ) * ( 0.55 + 1.0 * b.g ) * ( 0.7 + 0.6 * tA.a ); lit = mix( lit, moss, smoothstep( 0.46, 0.62, a.b * 0.35 + b.r * 0.65 ) );
   diffuseColor.rgb = mix( diffuseColor.rgb, lit, wd ); gNRA = mix( gNRA, dn, wd * 0.8 );
   float gr = smoothstep( 0.35, 0.65, vGr.y + ( b.r - 0.5 ) * 0.8 ); vec2 gq = vLP.xz * 0.47; vec3 st = mapTexelToLinear( texture2D( tGravel, gq ) ).rgb * vec3( 0.86, 0.84, 0.80 ); diffuseColor.rgb = mix( diffuseColor.rgb, st, gr ); gNRA = mix( gNRA, texture2D( tGravelN, gq ), gr ); }` });
  Object.assign(GROUND.userData.surf, { tDirt: { value: TX.dirt.map }, tDirtN: { value: TX.dirt.nra }, tGravel: { value: TX.gravel.map }, tGravelN: { value: TX.gravel.nra } });
  // how far a spot is under the trees: 0 in the open ... 1
  const woods = (s, g, e) => { const w = WIDE(s, g); return sm(4.5, 9, e) * sm(w - 1, w - 7, e) * sm(140, 166, s) * (g < 0 ? sm(538, 516, s) : sm(486, 456, s)); };
  // sheets of ground, drawn together. rows: each [[x, y, z, woods, gravel, dry], ...], all of the same length
  class Field {
    constructor() { this.p = []; this.u = []; this.a = []; this.i = []; this.n = 0; }
    add(rows) {
      const n = rows[0].length, o = this.n, id = (i, j) => o + i * n + j; let up = 0; for (const r of rows) for (const c of r) { this.p.push(c[0], c[1], c[2]); this.u.push(c[0] / 2.6, c[2] / 2.6); this.a.push(c[3] || 0, c[4] || 0, c[5] || 0); } this.n += rows.length * n;
      for (let i = 0; i + 1 < rows.length; i++) for (let j = 0; j + 1 < n; j++) { const a = rows[i][j], b = rows[i][j + 1], d = rows[i + 1][j + 1]; up += (b[2] - a[2]) * (d[0] - a[0]) - (b[0] - a[0]) * (d[2] - a[2]); }
      for (let i = 0; i + 1 < rows.length; i++) for (let j = 0; j + 1 < n; j++) { const a = id(i, j), b = id(i, j + 1), c = id(i + 1, j), d = id(i + 1, j + 1); if (up > 0) this.i.push(a, b, d, a, d, c); else this.i.push(a, d, b, a, c, d); }
    }
    mesh(parent, cast = true) { const G = new THREE.BufferGeometry(); G.setAttribute('position', new THREE.Float32BufferAttribute(this.p, 3)); G.setAttribute('uv', new THREE.Float32BufferAttribute(this.u, 2)); G.setAttribute('ground', new THREE.Float32BufferAttribute(this.a, 3)); G.setIndex(this.i); G.computeVertexNormals(); const m = new THREE.Mesh(G, GROUND); m.receiveShadow = true; m.castShadow = cast; parent.add(m); return m; }
  }
  // where, between s a and b, the line d meters beside the road comes to an x of Bellevue's
  const meets = (x, d, a, b) => { for (let i = 0; i < 26; i++) { const m = (a + b) / 2; if (L.at(m, d).x + BV.ox > x) a = m; else b = m; } return (a + b) / 2; };
  // the land from one s to the next. x0, x1: there it ends in a line at that x of Bellevue's (the edge of the freeway's cut, and goes down a little beyond it, so that no crack shows)
  function terrain(k, s0, s1, x0, x1) {
    const E = [0, 0.7, 1.45, OV.e + 0.25, OV.e + 0.8, 3.0, 3.9, 5, 6.3, 7.8, 9.5, 11.6, 14, 16.8, 20, 23.6, 27.6, 32, 37, 42.5, 48.5, 55, 62], S = []; for (let s = s0; s < s1; s += Math.abs(s - OV.s) < 24 ? 2 : 4) S.push(s); S.push(s1);
    for (const g of ON) {
      const F = new Field(), row = (at, dy) => { const s = at(g * (EDGE(at(0), g) + 4)), w = WIDE(s, g) + 0.7; return E.map(e0 => { const e = Math.min(e0, w), d = g * (EDGE(s, g) + e), t = at(d), q = L.at(t, d); return [q.x, land(t, g, e) + dy, q.z, woods(t, g, e), Math.max(sm(1.9, 0.5, e), sm(26, 12, Math.abs(t - OV.s)) * sm(3.4, 1.8, e)), sm(8, 2, e)]; }); }, rows = S.map(s => row(() => s, 0));
      if (x0) rows.unshift(row(d => meets(x0 + 0.5, d, s0 - 14, s0 + 8), -0.8), row(d => meets(x0, d, s0 - 14, s0 + 8), 0)); if (x1) rows.push(row(d => meets(x1, d, s1 - 8, s1 + 14), 0), row(d => meets(x1 - 0.5, d, s1 - 8, s1 + 14), -0.8)); F.add(rows); F.mesh(k.G);
    }
  }

  // ----------------------------------------------------------------------------- what grows on it
  const grows = [[], []], BACK = 26;      // (FLORA.plant takes them all at once at the end: the edges of the woods, and what stands behind those, farther than BACK from the road, where nobody comes near it and no shadow of it falls on the road)
  const plant = (x, y, z, k, c, W, H, a, e) => grows[e > BACK ? 1 : 0].push({ x, z, k, c, m: mtx(x, y, z, a, W, H, W) });
  function tree(x, y, z, kind, H, r, e) { const k = FLORA.pick(kind, x, z), g = FLORA.GREEN[kind]; plant(x, y - 0.2, z, k, col(g[Math.floor(r() * g.length)]).clone().multiplyScalar(0.74 + 0.24 * r()), H * (0.88 + 0.26 * r()), H, r() * 6.283, e); }
  // the light railway passes close by at Bellevue: nothing reaches into its way
  const TRACK = (() => { const q = BV, l = []; for (const t of TOWN_DATA.bellevue.rail.tracks) for (let i = 0; i + 3 < t.length; i += 2) l.push([t[i] - q.ox, t[i + 1] - q.oz, t[i + 2] - q.ox, t[i + 3] - q.oz]); return l; })();
  const rail = (x, z) => { let b = 1e9; for (const [x0, z0, x1, z1] of TRACK) { const dx = x1 - x0, dz = z1 - z0, t = clamp(((x - x0) * dx + (z - z0) * dz) / (dx * dx + dz * dz || 1), 0, 1); b = Math.min(b, Math.hypot(x0 + dx * t - x, z0 + dz * t - z)); } return b; };
  const TAKEN = [];      // where something else stands: [x, z, how far round it no tree comes]
  const clear = (x, z, r) => { for (const q of TAKEN) if (Math.hypot(q[0] - x, q[1] - z) < q[2] + r) return false; return true; };
  // offices among the trees on the right: [s, how far from the road's edge their front is, how long, how deep, floors, degrees they are turned from the road, wall]
  const OFFICES = [[366, 25, 46, 16.5, 4, 0, 0xd8d0c0], [268, 24.5, 26, 14, 3, 0, 0xb9a48c]].map(([s, e, w, t, lv, turn, tint]) => {
    const o = L.at(s, EDGE(s, 1) + e), h = o.h + turn * D2R, f = [Math.sin(h), Math.cos(h)], n = [f[1], -f[0]], at = (u, v) => [o.x + f[0] * u + n[0] * v, o.z + f[1] * u + n[1] * v]; for (let u = -w / 2 + 3; u <= w / 2 - 2.9; u += 5) TAKEN.push([...at(u, t / 2), t / 2 + 1.6]);
    return { s, e, w, t, lv, h, tint: col(tint), at, y: land(s, 1, e) + 0.25 };
  });
  const NOISE = [[-1, 5.4, 136, 236, 4.1], [1, 5.4, 131, 204, 3.9]];      // walls against the noise: side, how far from the road's edge, from s to s, how high
  const before = (s, g, e) => g > 0 && OFFICES.some(o => e < o.e && s > o.s - o.w / 2 - 4 - (o.e - e) * 1.7 && s < o.s + o.w / 2 + 4 + (o.e - e) * 0.9);      // (where one looks at them from the road only a few of the trees stand)
  const past = (s, g, r) => { let e = 0; for (const n of NOISE) if (n[0] === g && s > n[2] - r && s < n[3] + r) e = Math.max(e, n[1] + r); return e; };      // (how far from the road a tree has to stand whose crown reaches r to the side, so that it does not grow through a wall)
  function wood() {
    const r = mulberry(5200), thin = mulberry(5201), dense = (s, d) => 1 - (L.h(s + 2) - L.h(s - 2)) / 4 * d;      // (on the inside of the bend the lines across the road come together)
    for (const g of ON) {
      // trees: tall firs behind, broad-leaved ones and young firs along the edges
      for (let s = 141; s < 537; s += 4.4) for (let e = 6.6; e < 60; e += 4.4) {
        const S = s + (r() - 0.5) * 3.6, w = WIDE(S, g), E = e + (r() - 0.5) * 3.4, a = r(), b = r(), h = r(); if (E > w - 2 || E < 5.8 || b > dense(S, g * (EDGE(S, g) + E))) continue; const f = woods(S, g, Math.max(E, 7.5)); if (a > 0.25 + 0.75 * sm(0.05, 0.5, f) || f < 0.02) continue;
        const q = L.at(S, g * (EDGE(S, g) + E)), dx = q.x - O.x, dz = q.z - O.z, u = Math.abs(dx * OR[0] + dz * OR[1]), v = Math.abs(dx * OF[0] + dz * OF[1]), rim = Math.min(E - 5.8, w - E); if (u < OV.far + 1 && v < OV.w + (u < 30 ? 3.2 : 1.6)) continue; if (u < 24 && v < 13 && r() < 0.5) continue;
        const n = TX.at(q.x * 0.0091 + 0.2, q.z * 0.0091, 1), fir = r() < (rim < 3.5 ? 0.34 : 0.56 + 0.7 * (n - 0.35)), H = (fir ? 17 + 14 * h : 10 + 7.5 * h) * (rim < 3 ? 0.62 + 0.2 * h : 1) * (S < 175 || g > 0 && S > 468 || g < 0 && S > 505 ? 0.72 : 1), lr = rail(q.x, q.z); if (lr < 5 + H * 0.17 || !clear(q.x, q.z, 1 + H * 0.09)) continue; if (before(S, g, E) && thin() < 0.8) { r(); r(); r(); r(); continue; }      // (as many random numbers as a tree takes, so that all the others stay where they are)
        const E2 = past(S, g, H * (fir ? 0.24 : 0.44)); if (E < E2) { const p = L.at(S, g * (EDGE(S, g) + E2 + thin())); if (E2 < w - 2) tree(p.x, land(S, g, E2), p.z, fir ? 1 : 0, H, r, E2); else { r(); r(); r(); r(); } continue; }
        tree(q.x, land(S, g, E), q.z, fir ? 1 : 0, H, r, E);
      }
      // bushes: thick along the edge of the woods, thin inside them and on the open slopes
      for (let s = 139; s < 540; s += 2.3) for (let e = 3.2; e < 60; e += 2.3) {
        const S = s + (r() - 0.5) * 2.1, w = WIDE(S, g), E = e + (r() - 0.5) * 2.1, a = r(), b = r(); if (E > w - 0.6 || E < 3.0 || b > dense(S, g * (EDGE(S, g) + E))) continue; const f = woods(S, g, E), q = L.at(S, g * (EDGE(S, g) + E)), n = TX.at(q.x * 0.021, q.z * 0.021 + 0.7, 0);
        const rim = Math.max(sm(3.5, 0.5, Math.abs(E - 7)), sm(4, 0.5, Math.abs(E - w + 4))), p = E < 15 || rim > 0.2 ? 0.10 + 0.55 * rim * sm(0.35, 0.6, n) + 0.16 * f : 0.07 + 0.08 * f; if (a > p * (E < 5 ? 0.35 : 1)) continue;
        const dx = q.x - O.x, dz = q.z - O.z, u = Math.abs(dx * OR[0] + dz * OR[1]), v = Math.abs(dx * OF[0] + dz * OF[1]); if (u < OV.far + 2 && v < OV.w + 0.8 || rail(q.x, q.z) < 3.6 || !clear(q.x, q.z, 0.5)) continue; if (E < OV.e + 2 && v < 20) continue;
        const K = FLORA.by[r() < 0.8 ? 'shrub' : 'bloom'], z = (0.55 + 0.95 * r()) * (E < 5 ? 0.6 : 1), c = col(FLORA.GREEN[3][Math.floor(r() * 3)]).clone().multiplyScalar(0.75 + 0.3 * r()), w1 = z * (0.9 + 0.5 * r()), h1 = r() * 6.283; if (!NOISE.some(n => n[0] === g && S > n[2] - 2 && S < n[3] + 2 && Math.abs(E - n[1]) < 0.3 + w1 * 1.2)) plant(q.x, land(S, g, E) - 0.06, q.z, K, c, w1, z, h1, E);      // (no bush grows through the noise wall)
      }
      // ferns under the trees, tufts of long grass on the slope and in the ditch
      for (let s = 139; s < 541; s += 1.5) for (let e = 0.9; e < 24; e += 1.5) {
        const S = s + (r() - 0.5) * 1.5, w = WIDE(S, g), E = e + (r() - 0.5) * 1.5, a = r(), b = r(); if (E > w - 0.5 || E < 0.8) continue; const f = woods(S, g, E), q = L.at(S, g * (EDGE(S, g) + E)), n = TX.at(q.x * 0.033 + 0.5, q.z * 0.033, 0), dx = q.x - O.x, dz = q.z - O.z, u = Math.abs(dx * OR[0] + dz * OR[1]), v = Math.abs(dx * OF[0] + dz * OF[1]); if (u < OV.far && v < OV.w + 0.6 || E < OV.e + 1 && v < 20) continue;
        if (f > 0.35) { if (a > (0.20 + 0.5 * sm(0.42, 0.62, n)) * sm(24, 12, E)) continue; const z = 0.42 + 0.38 * r(); plant(q.x, land(S, g, E) - 0.03, q.z, FLORA.by.fern, col([0x7f9a55, 0x6f8c4a, 0x8aa35c][Math.floor(b * 3)]), z * (0.9 + 0.5 * r()), z, r() * 6.283); }
        else { if (a > 0.05 + 0.75 * sm(0.50, 0.66, n) * sm(10, 6, E)) continue; const z = (0.24 + 0.34 * r()) * (E < 2 ? 0.7 : 1); plant(q.x, land(S, g, E) - 0.02, q.z, FLORA.by.tuft, col([0x5f6a3c, 0x6c6846, 0x566238, 0x747050][Math.floor(b * 4)]), z * (1.2 + 0.7 * r()), z, r() * 6.283); }
      }
    }
  }

  // a thick stand of trees where Bellevue's railway goes out of the picture (88_skyline.js: NORTH), so that from above it is seen to run into the woods there
  function thicket() {
    const r = mulberry(5203), put = (x, z, fir, H) => { const o = L.find(x, z, {}), e = o ? Math.abs(o.d) - EDGE(o.s, -1) : 99; if (e > 20) tree(x, e < WIDE(o.s, -1) ? land(o.s, -1, e) : CURB, z, fir ? 1 : 0, H, r, 99); }; let n = 0;
    for (const [x0, z0, x1, z1] of TRACK) { const l = Math.hypot(x1 - x0, z1 - z0); for (let t = 0; t < l; t++) { const x = lerp(x0, x1, t / l), z = lerp(z0, z1, t / l), Z = z + BV.oz; if (Z < 238 || Z > 284 || ++n % 5) continue; put(x + (r() - 0.5) * 3, z + (r() - 0.5) * 2, false, 14.5 + 5 * r()); if (r() < 0.8) put(x + (r() < 0.5 ? -1 : 1) * (4 + 7 * r()), z + (r() - 0.5) * 8, r() < 0.75, 13 + 13 * r()); } }
  }

  // ----------------------------------------------------------------------------- what is built beside the road
  const CONC = col(0xb9b3a6), PALE = col(0xcbc6ba), DARK = col(0x3c4044), STEEL = col(0x8d9498), RAILC = col(0x4a5257);
  // S: concrete and the like; D: small things; V: what can be seen through; E: what lights up after dark; F: walls cast in a pattern
  const kit = () => ({ S: new PB('conc'), D: new PB('pmetal'), V: new PB('mesh'), E: new PB('paint'), F: [] });
  // concrete as it is cast along freeways here: ribs with their edges broken off, and on some panels firs in relief. One tile is two panels of 4 by 4 m, the ribs alone on the left, with trees on the right
  let CAST = null, LAMPS = null;
  const cast = () => CAST || (CAST = (() => {
    TX.surface('cast', 1024, 3.4, `
float fir( vec2 m, float x, float y, float H ) { float t = ( m.y - y ) / H, k = fract( t * 5.0 ), w = 0.27 * H * ( 1.02 - t ) * ( 1.0 - 0.42 * k ); return step( 0.0, t ) * step( t, 1.0 ) * smoothstep( 0.012, -0.012, abs( m.x - x ) - w ); }
void surf( vec2 u, out vec3 col, out float h, out float ro ) {
 vec2 m = u * vec2( 8.0, 4.0 ); float x = u.x * 104.0, i = floor( x ), f = x - i, e = m.y * 9.0 + 7.0 * hs( vec2( i, 3.0 ) ), c = mix( hs( vec2( i, floor( e ) ) ), hs( vec2( i, floor( e ) + 1.0 ) ), smoothstep( 0.35, 0.65, fract( e ) ) ), n = fb( u * 32.0, 32.0 ), g = hs( floor( u * 1024.0 ) );
 float rib = smoothstep( 0.02, 0.20, f ) * smoothstep( 0.98, 0.80, f ), fin = 0.16 + rib * ( 0.42 + 0.34 * c * ( 0.6 + 0.8 * n ) ), t = max( max( fir( m, 5.05, 0.42, 2.75 ), fir( m, 6.25, 0.42, 3.15 ) ), max( fir( m, 7.25, 0.42, 2.3 ), fir( m, 4.45, 0.42, 1.6 ) ) );
 float rim = max( smoothstep( 3.80, 3.84, m.y ), smoothstep( 0.24, 0.20, m.y ) ); h = mix( fin, 0.90 + 0.05 * n, max( t, rim ) );
 float st = fb( vec2( u.x * 48.0, u.y * 3.0 ), 48.0 ), v = 0.60 + ( n - 0.5 ) * 0.16 + ( g - 0.5 ) * 0.05 - 0.16 * smoothstep( 0.5, 0.85, st ) * ( 0.4 + 0.6 * u.y ) - 0.10 * smoothstep( 0.35, 0.0, u.y ) * n; v *= mix( 0.62 + 0.42 * smoothstep( 0.15, 0.6, h ), 1.06, max( t, rim ) );
 col = v * mix( vec3( 1.0, 0.965, 0.89 ), vec3( 0.97, 0.985, 0.90 ), t ); ro = 0.93 - 0.05 * t; }`, { aniso: 16 }); TX.make();
    return surfMat('cast', { color: 0xe6e0d2, up: false, turn: false, far: 0, side: THREE.DoubleSide });
  })());
  const lamps = () => { if (!LAMPS) { LAMPS = std({ vertexColors: true, roughness: 0.35, emissive: 0xffffff, emissiveIntensity: 0, side: THREE.DoubleSide }); LAMPS.onBeforeCompile = sh => { withGU(sh); sh.fragmentShader = sh.fragmentShader.replace('#include <emissivemap_fragment>', '#include <emissivemap_fragment>\n totalEmissiveRadiance *= vColor;'); }; LAMPS.customProgramCacheKey = () => 'sidelamp'; const f = t => { LAMPS.emissiveIntensity = t.night >= 1 ? 3.0 : t.night > 0 ? 1.5 : 0; }; NIGHT.hooks.push(f); f(TOD); } return LAMPS; };
  // one piece of such a wall, from a to b as seen from in front of it, [x, z] each; y0: its foot, ya, yb: its top at either end; firs: the panel with the trees; from: how far along the panel it begins (m)
  function face(q, a, b, y0, ya, yb, firs, from = 0) {
    const l = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1, n = [(b[1] - a[1]) / l, 0, -(b[0] - a[0]) / l], u0 = (firs ? 0.5 : 0) + from / 8, u1 = u0 + Math.min(l, 4 - from) / 8, V = (p, y, u) => [p[0], y, p[1], n[0], n[1], n[2], u, (y - y0) / 4], A = V(a, y0, u0), B = V(b, y0, u1), C2 = V(b, yb, u1), E = V(a, ya, u0); q.F.push(A, C2, B, A, E, C2);
  }
  function done(k, q, parent = k.G, far) {
    const o = more => Object.assign({ sq: k.sq, parent, cell: 80 }, more); q.S.mesh(solidMat(), o({ far })); q.D.mesh(solidMat(), o({ far: 190, small: true })); q.V.mesh(solidMat({ see: true }), o({ far: 260, cast: false })); q.E.mesh(lamps(), o({ cast: false, cell: 200 }));
    if (q.F.length) { const g = new THREE.BufferGeometry(); for (const [n, i, w] of [['position', 0, 3], ['normal', 3, 3], ['uv', 6, 2]]) { const a = new Float32Array(q.F.length * w); q.F.forEach((v, j) => { for (let e = 0; e < w; e++) a[j * w + e] = v[i + e]; }); g.setAttribute(n, new THREE.BufferAttribute(a, w)); } bySquare(g, cast(), o({ far })); }
  }
  const run = (q, P, r, c, seg = 6) => q.D.pipe(P, r, c, seg);

  // ---- walls that keep the noise from the houses: panels of 4 m between posts, stepping up with the ground. P: [[x, z, the ground there, how high the wall is], ...], g: 1 if the traffic is on the left of the way from each to the next, else -1
  function panels(q, P, g) {
    let last = 0; for (let i = 0; i + 1 < P.length; i++) {
      const a = P[i], b = P[i + 1], y0 = Math.min(a[2], b[2]) - 0.5, y1 = Math.max(a[2], b[2]) + (a[3] + b[3]) / 2, h = Math.atan2(b[0] - a[0], b[1] - a[1]), n = [Math.cos(h) * g, -Math.sin(h) * g], off = (p, w) => [p[0] + n[0] * w, p[1] + n[1] * w], m = [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2], l = Math.hypot(b[0] - a[0], b[1] - a[1]);
      const fa = off(a, -0.09), fb = off(b, -0.09), ra = off(a, 0.09), rb = off(b, 0.09), pine = i % 3 === 1; if (g > 0) { face(q, fb, fa, y0, y1, y1, pine); face(q, ra, rb, y0, y1, y1); } else { face(q, fa, fb, y0, y1, y1, pine); face(q, rb, ra, y0, y1, y1); }
      q.S.as('conc').rbox(m[0], y1 + 0.05, m[1], 0.30, 0.14, l + 0.02, h, PALE, 0.02); const post = (p, top) => { q.S.rbox(p[0], (y0 + top) / 2, p[1], 0.40, top - y0, 0.34, h, CONC, 0.025); q.S.rbox(p[0], top + 0.04, p[1], 0.50, 0.10, 0.44, h, PALE, 0.02); }; post(a, Math.max(y1, last || y1) + 0.14); last = y1; if (i + 2 === P.length) post(b, y1 + 0.14);
    }
  }
  function noiseWall(q, g, e, s0, s1, H) { const P = []; for (let s = s0; s < s1 + 3;) { const d = g * (EDGE(s, g) + e), p = L.at(s, d); P.push([p.x, p.z, land(s, g, e), H * (sm(s0 - 5, s0 + 9, s) * 0.45 + 0.55) * (1 - 0.45 * sm(s1 - 14, s1, s))]); s += 4.0 / Math.max(0.5, 1 - (L.h(s + 2) - L.h(s - 2)) / 4 * d); } panels(q, P, g); }

  // ---- the bridge of 148th Ave NE: two spans of girders on a row of columns between the two directions, walls at the sides that open out along the road, a fence along its edges
  function overpass(k) {
    const q = kit(), ry = O.h, yr = L.y(OV.s), T = OV.top, W = OV.w, under = T - 0.28 - 1.18, box = (b, u, y, v, wu, h, wv, c, e = 0.03) => { const p = over(u, y, v); b.rbox(p[0], p[1], p[2], wu, h, wv, ry, c, e); }, aw = EDGE(OV.s, 1) + OV.e, C3 = q.S.as('conc');
    // girders: a flange above and one below a thin web; plates across between them
    for (const g of ON) for (let i = 0; i < 6; i++) { const v = (i - 2.5) * 2.42, u = g * aw / 2, l = aw - 0.12; box(C3, u, under + 0.11, v, l, 0.22, 0.68, CONC); box(C3, u, under + 0.62, v, l, 0.86, 0.19, CONC, 0.02); box(C3, u, under + 1.08, v, l, 0.20, 1.02, CONC); if (i < 5) for (const e of [0.06, 0.36, 0.68, 0.94]) box(C3, g * aw * e, under + 0.66, v + 1.21, 0.24, 0.84, 2.2, CONC, 0.01); }
    box(C3, 0, T - 0.15, 0, 2 * aw + 1.1, 0.27, 2 * W + 0.5, CONC, 0.04);
    // the columns and the beam across their heads
    { const yc = under - 1.12; for (const v of [-4.5, 0, 4.5]) { const p = over(0, 0, v); C3.turn(p[0], yr - 0.3, p[2], [[0.52, 0], [0.52, yc - yr + 0.3 - 0.02]], CONC, 22); } const R = (v, a) => { const h = Math.abs(v) > 6.2 ? 0.62 : 1.12; return [[-0.56, 1.12], [0.56, 1.12], [0.56, 1.12 - h + 0.05], [0.51, 1.12 - h], [-0.51, 1.12 - h], [-0.56, 1.12 - h + 0.05]].map(e => over(e[0], yc + e[1], v)); }; const V = [-6.95, -6.2, -5.0, 5.0, 6.2, 6.95], h = v => sm(6.95, 5.0, Math.abs(v)); const ring = v => { const b = 0.52 * (1 - h(v)); return [[-0.56, 1.12], [0.56, 1.12], [0.56, b + 0.05], [0.51, b], [-0.51, b], [-0.56, b + 0.05]].map(e => over(e[0], yc + e[1], v)); };
      for (let i = 0; i + 1 < V.length; i++) { const a = ring(V[i]), b = ring(V[i + 1]); for (let j = 0; j < 6; j++) C3.quad(a[j], b[j], b[(j + 1) % 6], a[(j + 1) % 6], CONC); } for (const e of [0, 5]) { const a = ring(V[e]); for (let j = 1; j < 5; j++) C3.tri(a[0], a[j], a[j + 1], CONC); } for (let i = 0; i < 6; i++) box(q.D.as('rubber'), 0, under - 0.02, (i - 2.5) * 2.42, 0.9, 0.05, 0.5, DARK, 0.01); q.D.as('pmetal'); }
    // the walls at its ends and, along the road, those that hold the banks: they come down with them
    for (const g of ON) {
      const P = []; for (let v = -20; v <= 20.01; v += 2) { const s = OV.s + v / (1 - (L.h(OV.s + 2) - L.h(OV.s - 2)) / 4 * g * aw), p = L.at(s, g * (EDGE(s, g) + OV.e)), a = Math.abs(v); P.push({ p: [p.x, p.z], v, y: L.y(s) - 0.4, top: a < W + 0.5 ? T - 1.35 : Math.max(L.y(s) + 0.75, T + 0.12 - (a - W - 0.9) / 1.65), i: L.at(s, g * (EDGE(s, g) + OV.e + 0.42)) }); }
      for (let i = 0; i + 1 < P.length; i++) { const a = P[i], b = P[i + 1], y0 = Math.min(a.y, b.y), at2 = (((i - 10) % 2) + 2) % 2 * 2, n = g > 0; face(q, n ? b.p : a.p, n ? a.p : b.p, y0, n ? b.top : a.top, n ? a.top : b.top, false, n ? 2 - at2 : at2); const w = (p, y, e) => { const t = [p.i.x - p.p[0], p.i.z - p.p[1]]; return [p.p[0] + t[0] * e, y, p.p[1] + t[1] * e]; }; C3.as('conc'); const lo = -0.12, hi = 1.1, A = [w(a, a.top - 0.16, lo), w(a, a.top + 0.14, lo), w(a, a.top + 0.14, hi), w(a, a.top - 0.3, hi)], B = [w(b, b.top - 0.16, lo), w(b, b.top + 0.14, lo), w(b, b.top + 0.14, hi), w(b, b.top - 0.3, hi)]; for (let j = 0; j < 3; j++) C3.quad(A[j], B[j], B[j + 1], A[j + 1], PALE); C3.quad(A[0], B[0], w(b, b.top - 0.16, 0.1), w(a, a.top - 0.16, 0.1), PALE); }
      for (const v of [-W - 1.0, W + 1.0]) { const p = over(g * (aw + 0.2), 0, v); C3.rbox(p[0], (yr + T) / 2 + 0.3, p[2], 0.9, T - yr + 0.8, 0.55, ry, CONC, 0.05); }      // (where the one kind of wall meets the other)
      box(C3, g * (aw + 0.75), T - 0.75, 0, 0.7, 1.3, 2 * W + 1.4, CONC);
      // its street goes on between low walls and is lost among the trees
      for (const v of [-1, 1]) { const l = OV.far - aw - 4; box(C3, g * (aw + 0.4 + l / 2), T + 0.34, v * (W + 0.05), l, 0.95, 0.26, CONC, 0.03); }
    }
    // over the road: its edges are cast in the same pattern, with a coping, and carry a fence that leans in at the top
    for (const v of [-1, 1]) {
      const l = aw + 0.6, ve = v * (W + 0.12); box(C3, 0, T + 0.24, v * W, 2 * l, 1.28, 0.22, CONC, 0.02); box(C3, 0, T + 0.92, v * W, 2 * l, 0.12, 0.36, PALE); box(C3, 0, T - 0.46, v * W, 2 * l, 0.14, 0.34, PALE);
      const N = Math.ceil(2 * l / 4); for (let i = 0; i < N; i++) { const a = over(-l + 2 * l * i / N, 0, ve), b = over(-l + 2 * l * (i + 1) / N, 0, ve), y0 = T - 0.4; if (v > 0) face(q, [b[0], b[2]], [a[0], a[2]], y0, T + 0.86, T + 0.86); else face(q, [a[0], a[2]], [b[0], b[2]], y0, T + 0.86, T + 0.86); }
      const top = T + 0.96, up = u => [[u, top, v * W], [u, top + 1.75, v * W], [u, top + 2.1, v * (W - 0.12)], [u, top + 2.35, v * (W - 0.42)], [u, top + 2.45, v * (W - 0.75)]].map(p => over(...p)), n = 12; for (let i = 0; i <= n; i++) run(q, up(-l + 2 * l * i / n), 0.034, STEEL, 7); const A = up(-l), B = up(l); q.V.as('mesh'); for (let i = 0; i + 1 < 5; i++) q.V.quad(A[i], B[i], B[i + 1], A[i + 1], STEEL); for (const i of [0, 4]) run(q, [A[i], B[i]].map(p => [p[0], p[1] + (i ? 0 : 0.05), p[2]]), 0.024, STEEL, 5);
      // lamps under it, one over each lane's edge, for after dark
      for (const g of ON) for (const e of [0.34, 0.8]) { box(q.D.as('pmetal', 0.4), g * aw * e, under - 0.09, v * 4.84, 0.5, 0.16, 0.34, DARK, 0.03); const p = over(g * aw * e, under - 0.18, v * 4.84); q.E.box(p[0], p[1], p[2], 0.42, 0.025, 0.26, ry, col(0xffe9c4)); }
    }
    // the street itself: asphalt, walks on either side, a double yellow line
    q.S.as('matte', 0.92); box(q.S, 0, T - 0.02, 0, 2 * OV.far, 0.06, 10.2, col(0x4a4b4d), 0.01); for (const v of [-1, 1]) { q.S.as('conc'); box(q.S, 0, T + 0.05, v * 6.15, 2 * OV.far, 0.16, 2.1, PALE, 0.02); box(q.S.as('paint', 0.7), 0, T + 0.014, v * 0.12, 2 * OV.far, 0.006, 0.1, col(0xd8a52c), 0.001); box(q.S, 0, T + 0.014, v * 4.6, 2 * OV.far, 0.006, 0.1, col(0xe9e8e2), 0.001); }
    done(k, q);
    // a car goes over it now and then
    const cars = new Fleet(k.G).glints(), r = mulberry(148), list = []; for (let i = 0; i < 7; i++) { const g = new THREE.Group(), v = 11.5 + 2.2 * r(), dir = i % 2 ? 1 : -1; g.rotation.set(0, ry + dir * Math.PI / 2, 0, 'YXZ'); g.visible = false; list.push({ g, v, dir, at: r() * 400, gap: 330 + 160 * r(), car: cars.add({ type: CAR_TYPES[Math.floor(r() * 4)], color: CAR_COLORS[Math.floor(r() * CAR_COLORS.length)], g, src: { v }, seed: r() }) }); }
    k.tick(dt => { for (const c of list) { c.at = (c.at + c.v * dt) % c.gap; const u = c.at - OV.far + 2; c.g.visible = u < OV.far - 2; if (c.g.visible) { const p = over(u * c.dir, T + 0.01, -c.dir * 2.3); c.g.position.set(p[0], p[1], p[2]); } } cars.update(camera); });
  }

  // ---- the offices: bands of window between bands of wall, a lobby of glass, on the roof a screen round the machinery. Downhill, away from the road, their cellar stands out of the slope
  function offices(k) {
    const W = new FACADE.Walls(220), N = FACADE.names, q = kit(), r = mulberry(5270), white = col(0xffffff);
    for (const o of OFFICES) {
      const { w, t, lv, h, tint, at, y } = o, gf = 4.5, up = 3.95, top = y + gf + up * (lv - 1), C = [[w / 2, 0], [-w / 2, 0], [-w / 2, t], [w / 2, t]], bx = (b, u, Y, v, wu, H, wv, c, e = 0.03) => { const p = at(u, v); b.rbox(p[0], Y, p[1], wv, H, wu, h, c, e); }, blade = tint.clone().multiplyScalar(0.6);
      for (let i = 0; i < 4; i++) {
        const a = C[i], c = C[(i + 1) % 4], l = Math.hypot(c[0] - a[0], c[1] - a[1]), nb = Math.round(l / 3.1), P = j => at(a[0] + (c[0] - a[0]) * j / nb, a[1] + (c[1] - a[1]) * j / nb);
        for (let j = 0; j < nb; j++) {
          const A = P(j), B = P(j + 1), blind = i % 2 === 1 && (j === 0 || j === nb - 1); W.quad(A, B, y - 9, y - 0.3, N.concBlank, col(0xb9b3a6)); W.quad(A, B, y - 0.3, y + gf, blind ? N.panelBlank : N.og_glass, blind ? tint : white);
          for (let f = 1; f < lv; f++) W.quad(A, B, y + gf + up * (f - 1), y + gf + up * f, blind ? N.panelBlank : N['of_r' + (r() < 0.42 ? 1 + Math.floor(r() * 3) : 0)], tint); W.quad(A, B, top, top + 1.15, N.panelBlank, tint);
        }
        // blades over the windows, a coping on top, piers between the bays of the lobby
        const um = (a[0] + c[0]) / 2, vm = (a[1] + c[1]) / 2, X = i % 2 === 0, sg = i === 0 ? -1 : i === 2 ? 1 : 0, su = i === 1 ? -1 : i === 3 ? 1 : 0; q.S.as('pmetal', 0.5); for (let f = 0; f < lv; f++) bx(q.S, um + su * 0.16, y + gf + up * f - (f ? 0.72 : 0.12), vm + sg * 0.16, X ? l + 0.6 : 0.36, 0.07, X ? 0.36 : l + 0.6, blade, 0.01);
        q.S.as('conc'); bx(q.S, um - su * 0.1, top + 1.2, vm - sg * 0.1, X ? l + 0.16 : 0.42, 0.12, X ? 0.42 : l + 0.16, PALE); bx(q.S, um - su * 0.2, top + 0.6, vm - sg * 0.2, X ? l : 0.3, 1.1, X ? 0.3 : l, tint, 0.01); if (X) for (let j = 0; j <= nb; j += 2) bx(q.S, a[0] + (c[0] - a[0]) * clamp(j / nb, 0.012, 0.988), y + gf / 2 - 0.2, vm + sg * 0.1, 0.5, gf + 0.2, 0.4, tint);
      }
      bx(q.S.as('matte', 0.95), 0, top + 0.02, t / 2, w - 0.4, 0.1, t - 0.4, col(0x8d8b86), 0.01); bx(q.S.as('ribs'), w * 0.08, top + 1.7, t * 0.55, w * 0.46, 3.3, t * 0.42, col(0x9ba1a3), 0.02); for (let i = 0; i < 4; i++) { bx(q.D.as('pmetal', 0.6), -w * 0.3 + i * 2.6 - 2, top + 0.7, t * (0.3 + 0.35 * (i % 2)), 1.7, 1.3, 1.3, col(0xb4b8b9), 0.04); }
    }
    for (const m of W.mesh(k.G)) k.sq.part(m, 420); done(k, q);
  }

  ROADSIDE.part('sr520', k => { terrain(k, 134, 534, 0, CUT[2]); terrain(k, 624, 654, CUT[0], 0); });
  ROADSIDE.part('sr520', k => { overpass(k); });
  ROADSIDE.part('sr520', k => { offices(k); });
  ROADSIDE.part('sr520', k => { const q = kit(); for (const n of NOISE) noiseWall(q, ...n); done(k, q); });
  ROADSIDE.part('sr520', k => { wood(); thicket(); grows.forEach((l, i) => FLORA.plant(l, k.fine, k.G, i > 0));
    const C = []; for (const g of ON) for (const e of [7, 11, 16, 24, 34, 46]) { const l = []; for (let s = 146; s <= 534; s += 6) l.push(e > WIDE(s, g) - 1 ? null : (q => [q.x, land(s, g, e), q.z])(L.at(s, g * (EDGE(s, g) + e)))); C.push(l); } VEIL.add(k, grows.flat(), C); });
  return { L, BV, CUT, sm, row, land, EDGE, WIDE, meets, GROUND, Field, kit, done, face, panels, lamps, CONC, PALE, DARK, STEEL };      // (for 88_side_405.js)
})();
