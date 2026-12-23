// =====================================================================================
// Ground: road surface, curbs, sidewalks, land cover, shoreline, markings, decals
// =====================================================================================
const DS = THREE.DoubleSide;
// The land beyond the mapped streets, out to where the haze takes it: woods, and suburbs whose streets and roofs are drawn by the shader (nobody gets there, but it is seen from the air and down long streets)
const FAR_GLSL = `
{
 vec2 p = vGP.xz, e = abs( p - uBox.xy ) - uBox.zw; float out1 = max( e.x, e.y ), px = max( length( dFdx( p ) ), length( dFdy( p ) ) ); vec4 n0 = texture2D( tNoise, p * 0.00046 + 0.21 ), n1 = texture2D( tNoise, p * 0.0031 + 0.6 ), cr = texture2D( tNoise, p * 0.0066 ), cs = texture2D( tNoise, ( p + uSunV.xz * 2.6 ) * 0.0066 );
 float wood = smoothstep( 0.49, 0.55, n0.r * 0.7 + n1.r * 0.3 ), crown = smoothstep( 0.62, 0.30, cr.b ), lit = clamp( 0.62 + ( cs.b - cr.b ) * 1.5, 0.25, 1.3 );
 vec3 leaf = mix( vec3( 0.020, 0.037, 0.014 ), vec3( 0.046, 0.064, 0.020 ), n1.g ) * lit, yard = diffuseColor.rgb * mix( 0.8, 1.1, n1.r );
 // suburbs: blocks of 96 by 64 m, two rows of houses in each
 vec2 q = p + ( n0.gb - 0.5 ) * 70.0, b = vec2( 96.0, 64.0 ), bi = floor( q / b ), r = q - bi * b; float road = max( step( r.x, 7.0 ), step( r.y, 7.0 ) );
 vec2 hc = ( r - vec2( 7.0 ) ) / vec2( 14.83, 28.5 ), hi = floor( hc ), hf = ( fract( hc ) - 0.5 ) * vec2( 14.83, 28.5 ); vec2 hk = bi * vec2( 6.0, 2.0 ) + hi; vec3 hr = vec3( fract( sin( dot( hk, vec2( 12.9898, 78.233 ) ) ) * 43758.5453 ), fract( sin( dot( hk, vec2( 39.346, 11.135 ) ) ) * 23421.631 ), fract( sin( dot( hk, vec2( 73.156, 52.235 ) ) ) * 14375.59 ) );
 vec2 hs1 = vec2( 4.4 + 1.2 * hr.y, 5.0 + 2.0 * hr.z ), hp = hf + vec2( 0.0, ( hi.y < 0.5 ? 1.0 : -1.0 ) * 3.0 ); float house = step( abs( hp.x ), hs1.x ) * step( abs( hp.y ), hs1.y ) * ( 1.0 - road ) * step( 0.06, hr.x ) * step( 0.0, max( abs( p.x - uHomes.x ) - uHomes.z, abs( p.y - uHomes.y ) - uHomes.w ) ), shade = step( abs( hp.x + uSunV.x * 4.0 ), hs1.x ) * step( abs( hp.y + uSunV.z * 4.0 ), hs1.y ) * ( 1.0 - house ) * ( 1.0 - road );
 vec3 roof = mix( vec3( 0.055, 0.052, 0.052 ), hr.z > 0.6 ? vec3( 0.12, 0.085, 0.065 ) : vec3( 0.16, 0.16, 0.165 ), hr.y ) * ( 0.75 + 0.5 * step( 0.0, hp.x * uSunV.x ) );
 vec3 town = mix( yard, vec3( 0.075, 0.076, 0.08 ), road ); town *= 1.0 - 0.55 * shade; town = mix( town, roof, house ); float tr = crown * step( 0.42, cr.r + n1.g * 0.15 ) * ( 1.0 - house * 0.6 ) * ( 1.0 - road * 0.5 ); town = mix( town, leaf, tr );
 vec3 avg = mix( yard * 0.5 + vec3( 0.035, 0.036, 0.036 ), leaf, 0.45 ); town = mix( town, avg, smoothstep( 2.5, 9.0, px ) );
 vec3 woods = mix( leaf * 0.35, leaf, crown ); vec2 hq = abs( p - uHomes.xy ) - uHomes.zw + 300.0; float near1 = smoothstep( 4.0, 70.0, max( hq.x, hq.y ) + ( n1.r - 0.5 ) * 50.0 ); vec3 land = mix( town, woods, wood ); diffuseColor.rgb = mix( diffuseColor.rgb, land, near1 );
 if ( uLampK.x > 0.0 ) {      // after dark: street lamps, and here and there a lit window
  vec2 l = vec2( mod( q.x, 32.0 ) - 16.0, r.y - 2.0 ); float rad = 5.0, g = exp( - dot( l, l ) / ( 2.0 * rad * rad ) ); vec2 l2 = vec2( r.x - 2.0, mod( q.y, 32.0 ) - 16.0 ); g = mix( g + exp( - dot( l2, l2 ) / ( 2.0 * rad * rad ) ), 0.02, smoothstep( 0.8, 3.5, px ) );      // (from farther off only the lamps themselves are seen: 34_outskirts.js)
  float w = house * step( 0.45, hr.x ) * ( 1.0 - smoothstep( 1.5, 6.0, px ) ); totalEmissiveRadiance += uLampK.x * near1 * ( 1.0 - wood ) * ( vec3( 1.0, 0.62, 0.30 ) * g * 0.30 * ( 1.0 - 0.6 * tr ) + vec3( 1.0, 0.76, 0.42 ) * w * 0.05 );
 }
}`;
const boxU = { value: new THREE.Vector4(-(D.bbox[0] + D.bbox[2]) / 2, (D.bbox[1] + D.bbox[3]) / 2, (D.bbox[2] - D.bbox[0]) / 2, (D.bbox[3] - D.bbox[1]) / 2) };
const homesU = { value: new THREE.Vector4(0, 0, 1, 1) };      // where the houses are real (34_outskirts.js: middle, half size), so that none are drawn on the ground
const MT = {
  asphalt: surfMat('asphalt', { color: 0xdcdce0, far: 0.55, wet: 1, side: DS }), lot: surfMat('asphalt', { color: 0xfffbf4, far: 0.7, wet: 0.9, side: DS }),
  gutter: surfMat('concrete', { color: 0xaeaca4, far: 0.6, wet: 1.15, side: DS }), paverRoad: surfMat('paver', { color: 0xcf9d86, turn: false, far: 0.4, wet: 0.9, side: DS }),
  curb: surfMat('concrete', { color: 0xe4e2da, far: 0.5, wet: 0.45, side: DS }), walk: surfMat('concrete', { color: 0xd9d5cb, far: 0.6, wet: 0.55, side: DS }),
  paverwalk: surfMat('paver', { color: 0xd9b7a2, turn: false, far: 0.45, wet: 0.55, side: DS }), pave: surfMat('paver', { color: 0xc9c5ba, turn: false, far: 0.5, wet: 0.55, side: DS }),
  gravel: surfMat('gravel', { far: 0.4, side: DS }), sand: surfMat('sand', { far: 0.35, side: DS }), dirt: surfMat('dirt', { far: 0.7, wet: 0.95, side: DS }),
  lawn: surfMat('grass', { color: 0xf2fae0, far: 0.5, tint2: 0xf2e6b0, side: DS }), park: surfMat('grass', { color: 0xe2efd0, far: 0.6, tint2: 0xeadfa8, side: DS }),
  grass: surfMat('grass', { color: 0xd8e2c0, far: 0.7, tint2: 0xe6d69c, side: DS }), median: surfMat('grass', { color: 0xcfdcb8, far: 0.7, tint2: 0xdccf96, side: DS }),
  far: surfMat('grass', { color: 0xc4d2ac, far: 0.7, tint2: 0xd8c890, side: DS, extra: FAR_GLSL, pars: 'uniform vec4 uBox, uHomes; uniform vec3 uSunV;' }), hill: surfMat('grass', { color: 0xc4d2ac, far: 0.7, tint2: 0xd8c890, up: false, side: DS, extra: FAR_GLSL, pars: 'uniform vec4 uBox, uHomes; uniform vec3 uSunV;' }),
  island: surfMat('concrete', { color: 0xcfccc3, far: 0.5, wet: 0.5, side: DS }), scrub: surfMat('dirt', { color: 0xb09a80, far: 0.7, tint2: 0x93a06a, side: DS }),
  rock: surfMat('rock', { up: false, turn: false, far: 0.4, side: DS }), curbFace: surfMat('concrete', { color: 0xc9c6bd, up: false, turn: false, far: 0.6, side: DS })
};
for (const m of [MT.far, MT.hill]) { m.userData.surf.uBox = boxU; m.userData.surf.uHomes = homesU; }
addFlat(D.road.asphalt, 0, MT.asphalt, 1 / 2.7); addFlat(D.road.lot, 0, MT.lot, 1 / 2.7); addFlat(D.road.gutter, 0, MT.gutter, 1 / 3.2); addFlat(D.road.paver, 0, MT.paverRoad, 1 / 1.7);
{
  const S = D.surf, uv = { curb: 1 / 3.2, island: 1 / 3.2, walk: 1 / 3.2, paverwalk: 1 / 1.7, pave: 1 / 4.8, gravel: 1 / 2, sand: 1 / 3, dirt: 1 / 3, lawn: 1 / 2.6, park: 1 / 2.6, grass: 1 / 2.6, median: 1 / 2.6, scrub: 1 / 3 };
  for (const k in uv) addFlat(S[k], CURB, MT[k], uv[k]);
  addFlat(D.far, CURB, MT.far, 1 / 2.6);
}
// round: the upper edge turns over into the top (its normals do), so that a curb catches the light along its lip
function wallLines(lines, y0, y1, mat, uvs, round) {
  const qb = new QB();
  for (const fl of lines) { const P = pairs(fl); let s = 0; for (let i = 0; i + 1 < P.length; i++) { const L = Math.hypot(P[i + 1][0] - P[i][0], P[i + 1][1] - P[i][1]); qb.wall(P[i], P[i + 1], y0, y1, [s * uvs, y0 * uvs, (s + L) * uvs, y1 * uvs]); s += L; } }
  if (round) for (let i = 0; i < qb.p.length; i += 3) if (qb.p[i + 1] > (y0 + y1) / 2) { const n = qb.n, l = Math.hypot(1, round); n[i] /= l; n[i + 1] = round / l; n[i + 2] /= l; }
  return qb.mesh(mat);
}
wallLines(D.curbLines, -0.03, CURB, MT.curbFace, 1 / 3.2, 1.6);
wallLines(D.shoreLines, -2.2, CURB, MT.rock, 1 / 4, 0.8);
// beach sloping into the water
for (const ring of D.beachSlope) {
  const contour = [], ys = []; for (let i = 0; i < ring.length; i += 3) { contour.push(new THREE.Vector2(ring[i], ring[i + 1])); ys.push(ring[i + 2]); }
  const faces = THREE.ShapeUtils.triangulateShape(contour, []), pos = [], uv = [], idx = [];
  contour.forEach((v, i) => { pos.push(v.x, ys[i] === undefined ? -1 : ys[i], v.y); uv.push(v.x / 3, v.y / 3); }); for (const f of faces) idx.push(f[0], f[1], f[2]);
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); g.setIndex(idx); g.computeVertexNormals();
  const m = new THREE.Mesh(g, MT.sand); m.receiveShadow = true; world.add(m);
}

// ----------------------------------------------------------------------------- painted markings
class Ribbon {
  constructor() { this.p = []; this.u = []; this.i = []; this.o = []; this.n = 0; }
  seg(a, b, w, y, v0, v1) {        // v0, v1: for a ribbon that shows a picture (0..1 across): how far along it this piece begins and ends
    const dx = b[0] - a[0], dz = b[1] - a[1], L = Math.hypot(dx, dz); if (L < 1e-4) return; if (L > 45 && v0 === undefined) { const n = Math.ceil(L / 30), q = k => [a[0] + dx * k / n, a[1] + dz * k / n]; for (let k = 0; k < n; k++) this.seg(q(k), q(k + 1), w, y); return; } const nx = dz / L * w / 2, nz = -dx / L * w / 2, k = this.n, Q = [[a[0] - nx, a[1] - nz], [a[0] + nx, a[1] + nz], [b[0] + nx, b[1] + nz], [b[0] - nx, b[1] - nz]];
    Q.forEach((q, i) => { this.p.push(q[0], y, q[1]); if (v0 === undefined) this.u.push(q[0] * 0.5, q[1] * 0.5); else this.u.push(i === 0 || i === 3 ? 0 : 1, i < 2 ? v0 : v1); const s = i === 0 || i === 3 ? -1 : 1; this.o.push(nx * s, nz * s); });
    this.i.push(k, k + 1, k + 2, k, k + 2, k + 3); this.n += 4;
  }
  line(P, w, y, dash, gap) {
    if (!dash) { for (let i = 0; i + 1 < P.length; i++) this.seg(P[i], P[i + 1], w, y); return; }
    const cum = cumLen(P), L = cum[cum.length - 1];
    for (let s = 0; s < L; s += dash + gap) { const e = Math.min(L, s + dash); let prev = pointAt(P, cum, s); for (let i = 1; i < cum.length - 1; i++) if (cum[i] > s && cum[i] < e) { this.seg(prev, P[i], w, y); prev = P[i]; } this.seg(prev, pointAt(P, cum, e), w, y); }
  }
  mesh(mat, order) { if (!this.n) return null; const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(this.p, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(this.u, 2)); g.setAttribute('rb', new THREE.Float32BufferAttribute(this.o, 2)); g.setIndex(this.n > 65535 ? new THREE.Uint32BufferAttribute(this.i, 1) : new THREE.Uint16BufferAttribute(this.i, 1)); g.computeVertexNormals(); const m = new THREE.Mesh(g, mat); m.receiveShadow = true; if (order) m.renderOrder = order; world.add(m); return m; }
}
// ---- what traffic leaves on a road: a dark line of oil down the middle of each lane, tracks where the wheels run, and cracks that have been sealed with tar
{
  const O = new Ribbon(), K = new Ribbon(), r = mulberry(2718), off = (a, b) => ({ polygonOffset: true, polygonOffsetFactor: a, polygonOffsetUnits: b, side: DS });
  for (const e of D.graph.edges) {
    if (!(e.lw > 0)) continue; const P = pairs(e.pts), cum = cumLen(P), L = cum[cum.length - 1], cb = e.cb === undefined ? e.c0 : e.cb, lat = [];
    for (let k = 0; k < (e.oneway ? e.lanes : e.lf); k++) lat.push(e.c0 + (k + 0.5) * e.lw); if (!e.oneway) for (let k = 0; k < e.lb; k++) lat.push(cb - (k + 0.5) * e.lw);
    for (const o of lat) { const Q = offsetLine(P, o); let s = r() * 9; for (let i = 0; i + 1 < Q.length; i++) { const l = Math.hypot(Q[i + 1][0] - Q[i][0], Q[i + 1][1] - Q[i][1]); O.seg(Q[i], Q[i + 1], Math.min(e.lw, 3.1), 0.005, s / 9, (s + l) / 9); s += l; } }
    for (let s = 6 + r() * 25; s < L - 4; s += 9 + r() * 34) {
      let q = pointAt(P, cum, s), a = r() < 0.55 ? (r() < 0.5 ? 90 : -90) + (r() - 0.5) * 30 : (r() - 0.5) * 20, x = q[0] + rightOf(q[2])[0] * (r() - 0.5) * (e.left + e.right - 2), z = q[1] + rightOf(q[2])[1] * (r() - 0.5) * (e.left + e.right - 2), w = 0.035 + r() * 0.05;
      const n = 5 + Math.floor(r() * 9); for (let i = 0; i < n; i++) { a += (r() - 0.5) * 34; const f = fwd(q[2] + a), l = 0.28 + r() * 0.4, x1 = x + f[0] * l, z1 = z + f[1] * l; if (!onRoad(x1, z1)) break; K.seg([x, z], [x1, z1], w, 0.007); x = x1; z = z1; }
    }
  }
  O.mesh(std(Object.assign({ map: TX.lane, color: 0x050505, transparent: true, opacity: 0.5, depthWrite: false, roughness: 0.7 }, off(-1, -1))), 1);
  K.mesh(lineMat({ color: 0x0f0f11, roughness: 0.42, polygonOffsetUnits: -1 }), -2);
}
MT.paintW = paintMat(0xf2f2ec); MT.paintY = paintMat(0xe0a512);
{
  const W = new Ribbon(), Y = new Ribbon(), y = 0.012;
  for (const l of D.marks.yc) Y.line(pairs(l), 0.11, y);
  for (const l of D.marks.ye) Y.line(pairs(l), 0.12, y);
  for (const l of D.marks.yd || []) Y.line(pairs(l), 0.11, y, 3.05, 9.15);   // the broken yellow line inside a shared turning lane
  for (const l of D.marks.ws) W.line(pairs(l), 0.15, y);
  for (const l of D.marks.wd) W.line(pairs(l), 0.12, y, 3.05, 9.15);
  for (const s of D.stopbars) W.seg([s[0], s[1]], [s[2], s[3]], 0.5, y);
  for (const s of D.stallLines) W.seg([s[0], s[1]], [s[2], s[3]], 0.1, y);
  for (const x of D.xwalks) {
    const a = x.a, b = x.b, L = Math.hypot(b[0] - a[0], b[1] - a[1]); if (L < 1) continue; const cx = (b[0] - a[0]) / L, cz = (b[1] - a[1]) / L, px = cz, pz = -cx;
    if (x.style === 'zebra') for (let t = 0.6; t < L - 0.3; t += 1.25) { const mx = a[0] + cx * t, mz = a[1] + cz * t; W.seg([mx - px * 1.5, mz - pz * 1.5], [mx + px * 1.5, mz + pz * 1.5], 0.62, y); }
    else for (const o of [-1.5, 1.5]) W.seg([a[0] + px * o, a[1] + pz * o], [b[0] + px * o, b[1] + pz * o], 0.3, y);
  }
  W.mesh(MT.paintW, -1); Y.mesh(MT.paintY, -1);      // (before the traffic's dirt, which lies on it)
  // sidewalk joints, and along the back of each the crack where it meets what is behind it
  const J = new Ribbon();
  for (const e of D.foot.edges) {
    if (e.k !== 0 || e.s !== 0) continue; const P = pairs(e.pts), cum = cumLen(P), L = cum[cum.length - 1], w = (e.w || 2.2) - 0.25;
    for (let s = 0.75; s < L; s += 1.52) { const q = pointAt(P, cum, s); if (onRoad(q[0], q[1])) continue; const r = rightOf(q[2]); J.seg([q[0] - r[0] * w / 2, q[1] - r[1] * w / 2], [q[0] + r[0] * w / 2, q[1] + r[1] * w / 2], 0.022, CURB + 0.004); }
  }
  J.mesh(lineMat({ color: 0x57544d, roughness: 1 }), -1);
}

// ----------------------------------------------------------------------------- arrows, symbols, covers, stains (the pictures: 16_decals.js)
const DEC = { uv: DECAL.uv, qb: new QB() };
MT.decal = std({ map: DECAL.map, normalMap: DECAL.nrm, roughnessMap: DECAL.orm, metalnessMap: DECAL.orm, roughness: 1, metalness: 1, transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -3, polygonOffsetUnits: -3 });
{
  const q = DEC.qb, y = 0.014, r = mulberry(404);
  const AK = { 'through': 0, 'left': 1, 'right': 2, 'left+through': 3, 'through+left': 3, 'through+right': 4, 'right+through': 4, 'left+right': 5, 'right+left': 5, 'slight_left': 1, 'slight_right': 2 };
  for (const a of D.arrows) { const k = AK[a[3]]; if (k === undefined) continue; q.decal(a[0], a[1], a[2], 1.45, 2.9, DEC.uv(k, 0.22, 0, 0.78, 1), y); }
  for (const b of D.bikes) q.decal(b[0], b[1], b[2], 1.15, 2.3, DEC.uv(b[3] ? 7 : 6, 0.25, 0, 0.75, 1), y);
  for (const a of D.ada) q.decal(a[0], a[1], a[2], 1.5, 1.5, DEC.uv(8), y);
  for (const a of D.ev) q.decal(a[0], a[1], a[2], 2.0, 2.0, DEC.uv(9), y);
  for (const t of D.ramps) if (t[3]) { const f = fwd(t[2]); q.decal(t[0] + f[0] * 0.5, t[1] + f[1] * 0.5, t[2], 1.5, 0.62, DEC.uv(14, 0, 0, 1, 0.42), CURB + 0.008); }
  // manholes, patches along streets; drains at curbs; oil stains in stalls
  for (const e of D.graph.edges) {
    const P = pairs(e.pts), cum = cumLen(P), L = cum[cum.length - 1];
    for (let s = 20 + r() * 40; s < L - 10; s += 55 + r() * 80) { const p = pointAt(P, cum, s), rt = rightOf(p[2]), lat = (r() - 0.5) * (e.left + e.right - 3); const x = p[0] + rt[0] * lat, z = p[1] + rt[1] * lat; if (onRoad(x, z)) q.decal(x, z, p[2] + (r() - 0.5) * 4, 1.2 + r() * 1.6, 1.6 + r() * 3, DEC.uv(12), y - 0.005); }
    for (let s = 12 + r() * 30; s < L - 8; s += 38 + r() * 50) { const p = pointAt(P, cum, s), rt = rightOf(p[2]), lat = (r() - 0.5) * (e.left + e.right - 2.5); const x = p[0] + rt[0] * lat, z = p[1] + rt[1] * lat; if (onRoad(x, z)) q.decal(x, z, r() * 360, 0.78, 0.78, DEC.uv(10), y - 0.002); }
  }
  for (const fl of D.curbLines) {
    const P = pairs(fl), cum = cumLen(P), L = cum[cum.length - 1];
    for (let s = 18 + r() * 30; s < L - 5; s += 60 + r() * 40) {
      const p = pointAt(P, cum, s), rt = rightOf(p[2]); if (p[0] < D.bbox[0] - 20 || p[0] > D.bbox[2] + 20 || p[1] < D.bbox[1] - 20 || p[1] > D.bbox[3] + 20) continue;
      for (const sd of [1, -1]) { const x = p[0] + rt[0] * sd * 0.32, z = p[1] + rt[1] * sd * 0.32; if (onRoad(x, z) && !onRoad(p[0] - rt[0] * sd * 0.4, p[1] - rt[1] * sd * 0.4)) { q.decal(x, z, p[2], 0.9, 0.48, DEC.uv(11, 0, 0.22, 1, 0.78), y); break; } }
    }
  }
  for (const s of D.stalls) if (r() < 0.4) { const f = fwd(s[2]); const o = (r() - 0.3) * 1.2; q.decal(s[0] + f[0] * o, s[1] + f[1] * o, r() * 360, 0.9 + r() * 0.9, 0.9 + r() * 0.9, DEC.uv(13), y - 0.006); }
}
