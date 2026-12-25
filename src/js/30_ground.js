// =====================================================================================
// Ground: road surface, curbs, sidewalks, land cover, shoreline, markings, decals
// =====================================================================================
const DS = THREE.DoubleSide;
// ---- ground that is not the town's. HOLES: pieces of land, each a convex outline [[x, z], ...], that something else covers from edge to edge: the freeway's cut (15_links.js: KEEP), and what lies where the
// roads out of town begin (29_ends.js). Whatever is drawn flat on the ground is cut out there, exactly along the outline, so that nothing lies double and nothing of the town's hangs over it. cutOut(geometry) does that for one mesh
const HOLES = LINKS.keep(TOWN_ID).filter(b => b[4]).map(b => [[b[0], b[1]], [b[2], b[1]], [b[2], b[3]], [b[0], b[3]]]).concat(ENDS.holes), GROUND0 = world.children.length;
function cutOut(g, holes = HOLES) {
  if (!holes.length || !g || !g.attributes.position) return;
  const box = holes.map(H => { const X = H.map(p => p[0]), Z = H.map(p => p[1]); return [Math.min(...X), Math.min(...Z), Math.max(...X), Math.max(...Z), H.reduce((s, p, i) => { const q = H[(i + 1) % H.length]; return s + p[0] * q[1] - q[0] * p[1]; }, 0) > 0 ? 1 : -1]; });
  const names = Object.keys(g.attributes), P = g.attributes.position, n0 = P.count, ix = g.index ? g.index.array : null, nt = (ix ? ix.length : n0) / 3, keep = [], more = {}; let n1 = n0; for (const k of names) more[k] = [];
  // a piece of a triangle: corners [x, z, and how much of each of the triangle's own three corners is in it]. One side of the line from a to b (side > 0: the outer side of a hole) is cut off it
  const half = (Q, a, b, sd, side) => { const out = [], D = Q.map(p => ((b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])) * -sd * side); Q.forEach((p, i) => { const j = (i + 1) % Q.length, d = D[i], e = D[j]; if (d >= 0) out.push(p); if ((d > 0 && e < 0) || (d < 0 && e > 0)) { const t = d / (d - e), q = Q[j]; out.push(p.map((v, m) => v + (q[m] - v) * t)); } }); return out; };
  const size = Q => { let s = 0; for (let i = 2; i < Q.length; i++) { const [a, b, c] = [Q[0], Q[i - 1], Q[i]]; s += Math.abs((b[2] - a[2]) * (c[3] - a[3]) - (c[2] - a[2]) * (b[3] - a[3])); } return s; };      // (as a share of the triangle: so it holds for upright ones too)
  for (let t = 0; t < nt; t++) {
    const I = [0, 1, 2].map(k => ix ? ix[t * 3 + k] : t * 3 + k), x = I.map(i => P.getX(i)), z = I.map(i => P.getZ(i)), x0 = Math.min(...x), x1 = Math.max(...x), z0 = Math.min(...z), z1 = Math.max(...z); let Q = null;
    holes.forEach((H, h) => {
      const b = box[h]; if (x1 <= b[0] || x0 >= b[2] || z1 <= b[1] || z0 >= b[3]) return; const was = Q || [[[x[0], z[0], 1, 0, 0], [x[1], z[1], 0, 1, 0], [x[2], z[2], 0, 0, 1]]], now = []; let any = false;
      for (const q of was) { let rest = q; const out = []; for (let i = 0; i < H.length && rest.length > 2; i++) { const a = H[i], c = H[(i + 1) % H.length], o = half(rest, a, c, b[4], 1); if (o.length > 2 && size(o) > 1e-7) out.push(o); rest = half(rest, a, c, b[4], -1); } if (rest.length > 2 && size(rest) > 1e-7) { any = true; now.push(...out); } else now.push(q); }
      if (any) Q = now;
    });
    if (!Q) { keep.push(I[0], I[1], I[2]); continue; }
    for (const q of Q) { for (const c of q) for (const k of names) { const A = g.attributes[k]; for (let m = 0; m < A.itemSize; m++) more[k].push(A.array[I[0] * A.itemSize + m] * c[2] + A.array[I[1] * A.itemSize + m] * c[3] + A.array[I[2] * A.itemSize + m] * c[4]); } for (let i = 2; i < q.length; i++) keep.push(n1, n1 + i - 1, n1 + i); n1 += q.length; }
  }
  if (n1 === n0 && keep.length === nt * 3) return; for (const k of names) { const A = g.attributes[k], T = new A.array.constructor(A.array.length + more[k].length); T.set(A.array); T.set(more[k], A.array.length); g.setAttribute(k, new THREE.BufferAttribute(T, A.itemSize, A.normalized)); }
  g.setIndex(n1 > 65535 ? new THREE.Uint32BufferAttribute(keep, 1) : new THREE.Uint16BufferAttribute(keep, 1)); g.boundingSphere = g.boundingBox = null;
}
// The land beyond the mapped streets, out to where the haze takes it: woods, and suburbs whose streets and roofs are drawn by the shader (nobody gets there, but it is seen from the air and down long streets)
// (the line between two towns wanders a little; by the southern one's meters, so that it is the same line for both)
const FAR_PLACE = 'if ( uSide.w != 0.0 ) { float lx = vGP.x + ( uSide.w < 0.0 ? uSide.x : 0.0 ); if ( ( vGP.z - uSide.z + 9.0 * sin( lx * 0.047 ) + 6.0 * sin( lx * 0.113 + 1.7 ) + 2.5 * sin( lx * 0.31 ) ) * uSide.w > 0.0 ) { gq.xz += uSide.xy; gu += vec2( - uSide.x, uSide.y ) / 2.6; } }';
const FAR_GLSL = `
{
 vec2 p = gq.xz; vec4 hb = gq.z == vGP.z ? uHomes : uHomes2; float px = max( length( dFdx( vGP.xz ) ), length( dFdy( vGP.xz ) ) ); vec4 n0 = texture2D( tNoise, p * 0.00046 + 0.21 ), n1 = texture2D( tNoise, p * 0.0031 + 0.6 ), cr = texture2D( tNoise, p * 0.0066 ), cs = texture2D( tNoise, ( p + uSunV.xz * 2.6 ) * 0.0066 );
 float wood = smoothstep( 0.49, 0.55, n0.r * 0.7 + n1.r * 0.3 ), crown = smoothstep( 0.62, 0.30, cr.b ), lit = clamp( 0.62 + ( cs.b - cr.b ) * 1.5, 0.25, 1.3 );
 vec3 leaf = mix( vec3( 0.020, 0.037, 0.014 ), vec3( 0.046, 0.064, 0.020 ), n1.g ) * lit, yard = diffuseColor.rgb * mix( 0.8, 1.1, n1.r );
 // suburbs: blocks of 96 by 64 m, two rows of houses in each
 vec2 q = p + ( n0.gb - 0.5 ) * 70.0, b = vec2( 96.0, 64.0 ), bi = floor( q / b ), r = q - bi * b; float road = max( step( r.x, 7.0 ), step( r.y, 7.0 ) );
 vec2 hc = ( r - vec2( 7.0 ) ) / vec2( 14.83, 28.5 ), hi = floor( hc ), hf = ( fract( hc ) - 0.5 ) * vec2( 14.83, 28.5 ); vec2 hk = bi * vec2( 6.0, 2.0 ) + hi; vec3 hr = vec3( fract( sin( dot( hk, vec2( 12.9898, 78.233 ) ) ) * 43758.5453 ), fract( sin( dot( hk, vec2( 39.346, 11.135 ) ) ) * 23421.631 ), fract( sin( dot( hk, vec2( 73.156, 52.235 ) ) ) * 14375.59 ) );
 vec2 hs1 = vec2( 4.4 + 1.2 * hr.y, 5.0 + 2.0 * hr.z ), hp = hf + vec2( 0.0, ( hi.y < 0.5 ? 1.0 : -1.0 ) * 3.0 ); float house = step( abs( hp.x ), hs1.x ) * step( abs( hp.y ), hs1.y ) * ( 1.0 - road ) * step( 0.06, hr.x ) * step( 0.0, max( abs( p.x - hb.x ) - hb.z, abs( p.y - hb.y ) - hb.w ) ), shade = step( abs( hp.x + uSunV.x * 4.0 ), hs1.x ) * step( abs( hp.y + uSunV.z * 4.0 ), hs1.y ) * ( 1.0 - house ) * ( 1.0 - road );
 vec3 roof = mix( vec3( 0.055, 0.052, 0.052 ), hr.z > 0.6 ? vec3( 0.12, 0.085, 0.065 ) : vec3( 0.16, 0.16, 0.165 ), hr.y ) * ( 0.75 + 0.5 * step( 0.0, hp.x * uSunV.x ) );
 vec3 town = mix( yard, vec3( 0.075, 0.076, 0.08 ), road ); town *= 1.0 - 0.55 * shade; town = mix( town, roof, house ); float tr = crown * step( 0.42, cr.r + n1.g * 0.15 ) * ( 1.0 - house * 0.6 ) * ( 1.0 - road * 0.5 ); town = mix( town, leaf, tr );
 vec3 avg = mix( yard * 0.5 + vec3( 0.035, 0.036, 0.036 ), leaf, 0.45 ); town = mix( town, avg, smoothstep( 2.5, 9.0, px ) );
 vec3 woods = mix( leaf * 0.35, leaf, crown ); vec2 hq = abs( p - hb.xy ) - hb.zw + 300.0; float near1 = smoothstep( 4.0, 70.0, max( hq.x, hq.y ) + ( n1.r - 0.5 ) * 50.0 ); vec3 land = mix( town, woods, wood ); diffuseColor.rgb = mix( diffuseColor.rgb, land, near1 );
 if ( uLampK.x > 0.0 ) {      // after dark: street lamps, and here and there a lit window
  vec2 l = vec2( mod( q.x, 32.0 ) - 16.0, r.y - 2.0 ); float rad = 5.0, g = exp( - dot( l, l ) / ( 2.0 * rad * rad ) ); vec2 l2 = vec2( r.x - 2.0, mod( q.y, 32.0 ) - 16.0 ); g = mix( g + exp( - dot( l2, l2 ) / ( 2.0 * rad * rad ) ), 0.02, smoothstep( 0.8, 3.5, px ) );      // (from farther off only the lamps themselves are seen: 34_outskirts.js)
  float w = house * step( 0.45, hr.x ) * ( 1.0 - smoothstep( 1.5, 6.0, px ) ); totalEmissiveRadiance += uLampK.x * near1 * ( 1.0 - wood ) * ( vec3( 1.0, 0.62, 0.30 ) * g * 0.30 * ( 1.0 - 0.6 * tr ) + vec3( 1.0, 0.76, 0.42 ) * w * 0.05 );
 }
}`;
const sideU = { value: new THREE.Vector4(0, 0, 0, 0) }, homes2U = { value: new THREE.Vector4(0, 0, 1, 1) };      // while two towns are in the picture (88_skyline.js): beyond the line between them this town's ground has the pattern of the other one. xy: from this town's place to the other's, z: the line, w: on which side of it (0: only this town)
const homesU = { value: new THREE.Vector4(0, 0, 1, 1) };      // where the houses are real (34_outskirts.js: middle, half size), so that none are drawn on the ground
// Slabs of cast concrete, two feet by one, laid like bricks with a joint as wide as a finger is thick, no two of quite the same gray
const SLABS = `{ vec2 z = vec2( 0.61, 0.305 ), sq = vGP.xz / z; sq.x += mod( floor( sq.y ), 2.0 ) * 0.5; vec2 si = floor( sq ), sf = ( 0.5 - abs( fract( sq ) - 0.5 ) ) * z; float sw = max( fwidth( vGP.x ), fwidth( vGP.z ) ) * 0.5 + 1e-4; vec3 h = fract( vec3( si.xyx ) * vec3( 0.1031, 0.1030, 0.0973 ) ); h += dot( h, h.yzx + 33.33 ); h = fract( ( h.xxy + h.yzz ) * h.zyx );
  vec2 sj = clamp( ( min( sf + sw, 0.0045 ) - max( sf - sw, - 0.0045 ) ) / ( 2.0 * sw ), 0.0, 1.0 ); diffuseColor.rgb *= mix( vec3( 1.0 ), ( 0.86 + 0.24 * h.x ) * mix( vec3( 1.035, 1.0, 0.95 ), vec3( 0.97, 1.0, 1.03 ), h.y ), clamp( 0.25 / sw - 0.2, 0.0, 1.0 ) ) * ( 1.0 - 0.62 * ( 1.0 - ( 1.0 - sj.x ) * ( 1.0 - sj.y ) ) ); }`;
const MT = {
  asphalt: surfMat('asphalt', { color: 0xe9e8e6, far: 0.55, wet: 1, side: DS }), lot: surfMat('asphalt', { color: 0xfffbf4, far: 0.7, wet: 0.9, side: DS }),
  gutter: surfMat('concrete', { color: 0xaeaca4, far: 0.6, wet: 1.15, side: DS }), paverRoad: surfMat('paver', { color: 0xc4a08e, turn: false, far: 0.4, wet: 0.9, side: DS }),
  curb: surfMat('concrete', { color: 0xe4e2da, far: 0.5, wet: 0.45, side: DS }), walk: surfMat('concrete', { color: 0xd9d5cb, far: 0.6, wet: 0.55, side: DS }),
  brick: surfMat('paver', { color: 0xbe8a76, turn: false, far: 0.5, wet: 0.7, side: DS }),      // (the red sidewalks of Main Street in Old Bellevue)
  paverwalk: surfMat('paver', { color: 0xd9b7a2, turn: false, far: 0.45, wet: 0.55, side: DS }), pave: surfMat('concrete', { color: 0xd3cec3, far: 0.6, wet: 0.55, side: DS, extra: SLABS }),
  gravel: surfMat('gravel', { far: 0.4, side: DS }), sand: surfMat('sand', { far: 0.35, side: DS }), dirt: surfMat('dirt', { far: 0.7, wet: 0.95, side: DS }),
  lawn: surfMat('grass', { color: 0xf2fae0, far: 0.5, tint2: 0xf2e6b0, side: DS }), park: surfMat('grass', { color: 0xe2efd0, far: 0.6, tint2: 0xeadfa8, side: DS }),
  grass: surfMat('grass', { color: 0xd8e2c0, far: 0.7, tint2: 0xe6d69c, side: DS }), median: surfMat('grass', { color: 0xcfdcb8, far: 0.7, tint2: 0xdccf96, side: DS }),
  far: surfMat('grass', { local: true, color: 0xc4d2ac, far: 0.7, tint2: 0xd8c890, side: DS, extra: FAR_GLSL, pars: 'uniform vec4 uHomes, uHomes2, uSide; uniform vec3 uSunV;', place: FAR_PLACE }), hill: surfMat('grass', { local: true, color: 0xc4d2ac, far: 0.7, tint2: 0xd8c890, up: false, side: DS, extra: FAR_GLSL, pars: 'uniform vec4 uHomes, uHomes2, uSide; uniform vec3 uSunV;', place: FAR_PLACE }),
  bank: surfMat('grass', { local: true, color: 0xd8e2c0, far: 0.7, tint2: 0xe6d69c, up: false, side: DS }), bankPark: surfMat('grass', { local: true, color: 0xe2efd0, far: 0.6, tint2: 0xeadfa8, up: false, side: DS }), bankFar: surfMat('grass', { local: true, color: 0xc4d2ac, far: 0.7, tint2: 0xd8c890, up: false, side: DS }),      // (grass, park and far on a slope)
  island: surfMat('concrete', { color: 0xcfccc3, far: 0.5, wet: 0.5, side: DS }), scrub: surfMat('dirt', { color: 0xb09a80, far: 0.7, tint2: 0x93a06a, side: DS }),
  rock: surfMat('rock', { up: false, turn: false, far: 0.4, side: DS }), curbFace: surfMat('concrete', { color: 0xc9c6bd, up: false, turn: false, far: 0.6, side: DS })
};
for (const m of [MT.far, MT.hill]) Object.assign(m.userData.surf, { uHomes: homesU, uHomes2: homes2U, uSide: sideU });
addFlat(D.road.asphalt, 0, MT.asphalt, 1 / 2.7); addFlat(D.road.lot, 0, MT.lot, 1 / 2.7); addFlat(D.road.paver, 0, MT.paverRoad, 1 / 1.7);
{      // The gutters. A curb that is rounded may cut the corner of the gutter it stands in: under all that bend lies a strip of the same concrete, a finger's breadth lower, so that nobody looks into nothing there
  const g = flatGeom(D.road.gutter || [], 0, 1 / 3.2), at = g.attributes, p = [], I = [], n0 = at.position.count;
  for (const fl of D.curbLines) { const P = pairs(fl), way = i => Math.atan2(P[i + 1][0] - P[i][0], P[i + 1][1] - P[i][1]), bends = (a, b) => Math.abs(Math.atan2(Math.sin(a - b), Math.cos(a - b))) > 0.05; for (let i = 0; i + 1 < P.length; i++) {
    const [ax, az] = P[i], [bx, bz] = P[i + 1], L = Math.hypot(bx - ax, bz - az); if (L < 0.02 || !(i && bends(way(i), way(i - 1)) || i + 2 < P.length && bends(way(i), way(i + 1)))) continue;
    const dx = (bx - ax) / L, dz = (bz - az) / L, e = 0.3, w = 0.42, k = n0 + p.length / 3; for (const [x, z, s, o] of [[ax, az, -e, -w], [ax, az, -e, w], [bx, bz, e, w], [bx, bz, e, -w]]) p.push(x + dx * s + dz * o, -0.012, z + dz * s - dx * o); I.push(k, k + 1, k + 2, k, k + 2, k + 3); } }
  const join = (a, b) => { const o = new Float32Array(a.length + b.length); o.set(a); o.set(b, a.length); return o; }, m = p.length / 3, uv = [], nor = []; for (let i = 0; i < m; i++) { uv.push(p[i * 3] / 3.2, p[i * 3 + 2] / 3.2); nor.push(0, at.normal.array[1] < 0 ? -1 : 1, 0); }
  for (const [k, b, s] of [['position', p, 3], ['uv', uv, 2], ['normal', nor, 3]]) g.setAttribute(k, new THREE.BufferAttribute(join(at[k].array, b), s)); const all = [...g.index.array, ...I]; g.setIndex(n0 + m > 65535 ? new THREE.Uint32BufferAttribute(all, 1) : new THREE.Uint16BufferAttribute(all, 1)); const q = new THREE.Mesh(g, MT.gutter); q.receiveShadow = true; world.add(q);
}
yield;
const UV = { curb: 1 / 3.2, island: 1 / 3.2, walk: 1 / 3.2, paverwalk: 1 / 1.7, brick: 1 / 1.7, pave: 1 / 4.8, gravel: 1 / 2, sand: 1 / 3, dirt: 1 / 3, lawn: 1 / 2.6, park: 1 / 2.6, grass: 1 / 2.6, median: 1 / 2.6, scrub: 1 / 3, far: 1 / 2.6 };
// (behind the southwest doors of Bellevue Square steps go down, and one looks onto a floor that lies lower than the street: there is no pavement over that, 37_mall.js. Elsewhere under the house nobody sees it)
const UNDER = typeof MALL !== 'undefined' && MALL.on && TOWN_ID === MALL.TOWN ? [[-37.9, -58.4], [14, -58.4], [14, -48.6], [-37.9, -48.6]].map(q => MALL.toTown(...q)) : null; for (const k in UV) addFlat(k === 'pave' && UNDER ? D.surf[k].map(p => UNDER.every(q => inPoly(q[0], q[1], pairs(p[0]))) ? p.concat([UNDER.flat()]) : p) : k !== 'far' ? D.surf[k] : FAR_LAKE.length ? D.far.map((p, i) => i ? p : p.concat(FAR_LAKE.map(q => q[0]))) : D.far, CURB, MT[k], UV[k]);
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
  mesh(mat, order, near) { if (!this.n) return null; const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(this.p, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(this.u, 2)); g.setAttribute('rb', new THREE.Float32BufferAttribute(this.o, 2)); g.setIndex(this.n > 65535 ? new THREE.Uint32BufferAttribute(this.i, 1) : new THREE.Uint16BufferAttribute(this.i, 1)); g.computeVertexNormals(); if (near) { g.deleteAttribute('uv'); slim(g); return bySquare(g, mat, { sq: SQ, cell: 192, far: near, cast: false, order, dull: true }); } const m = new THREE.Mesh(g, mat); m.receiveShadow = true; if (order) m.renderOrder = order; world.add(m); return m; }      // (near: seen only from as near as that)
}
yield;
// ---- what traffic leaves on a road: a dark line of oil down the middle of each lane, tracks where the wheels run, and cracks that have been sealed with tar
{
  const O = new Ribbon(), K = new Ribbon(), r = mulberry(2718), bricks = (D.road.paver || []).map(R => R.map(pairs)), laid = (x, z) => bricks.some(R => R.length && inPoly(x, z, R[0]) && !R.slice(1).some(h => inPoly(x, z, h))),      // (laid: whether the road is of bricks there: they don't crack)
    off = (a, b) => ({ polygonOffset: true, polygonOffsetFactor: a, polygonOffsetUnits: b, side: DS });
  for (const e of D.graph.edges) {
    if (!(e.lw > 0)) continue; const P = pairs(e.pts), cum = cumLen(P), L = cum[cum.length - 1], cb = e.cb === undefined ? e.c0 : e.cb, lat = [];
    for (let k = 0; k < (e.oneway ? e.lanes : e.lf); k++) lat.push(e.c0 + (k + 0.5) * e.lw); if (!e.oneway) for (let k = 0; k < e.lb; k++) lat.push(cb - (k + 0.5) * e.lw);
    for (const o of lat) { const Q = offsetLine(P, o); let s = r() * 9; for (let i = 0; i + 1 < Q.length; i++) { const l = Math.hypot(Q[i + 1][0] - Q[i][0], Q[i + 1][1] - Q[i][1]); O.seg(Q[i], Q[i + 1], Math.min(e.lw, 3.1), 0.005, s / 9, (s + l) / 9); s += l; } }
    // One street was laid last year, the next has seen thirty winters (old: 0 to 1). Frost cracks a road across, from curb to curb, and along the seams between two lanes of paving; what was sealed is a black line of tar that wanders, now thin, now a hand wide, and forks
    const old = 0.3 + 0.7 * hashStr((e.name || '') + Math.round(P[0][0] / 220) + ':' + Math.round(P[0][1] / 220)), wide = e.left + e.right, crack = (x, z, h, long, turn, w) => {
      let a = 0, d = 0, wd = w; for (let g = 0; g < long;) { d = d * 0.7 + (r() - 0.5) * turn; a = clamp(a * 0.86 + d, -52, 52); wd = clamp(wd + (r() - 0.5) * 0.036, 0.018, 0.085); const f = fwd(h + a), l = 0.32 + r() * 0.5, x1 = x + f[0] * l, z1 = z + f[1] * l; if (!onRoad(x1, z1) || bricks.length && laid(x1, z1)) return; K.seg([x - f[0] * 0.012, z - f[1] * 0.012], [x1 + f[0] * 0.012, z1 + f[1] * 0.012], wd, 0.007); x = x1; z = z1; g += l; if (long > 3 && r() < 0.05) crack(x, z, h + a + (r() < 0.5 ? 1 : -1) * (35 + r() * 40), 0.6 + r() * 2, turn, wd * 0.7); }
    };
    const gap = lerp(34, 9, old) * (e.lw > 3.45 && wide > 17 ? 1.6 : 1); for (let s = 1 + r() * gap; s < L - 1; s += gap * (0.5 + r())) {
      const q = pointAt(P, cum, s), rt = rightOf(q[2]), k = r(), at = o => [q[0] + rt[0] * o, q[1] + rt[1] * o], w = 0.026 + r() * 0.04;
      if (k < 0.6) { const sd = r() < 0.5 ? 1 : -1, p = at(sd > 0 ? 0.25 - e.left : e.right - 0.25); crack(p[0], p[1], q[2] + sd * 90 + (r() - 0.5) * 16, wide * (r() < 0.5 ? 1 : 0.3 + r() * 0.5), 26, w); }
      else { const o = (k < 0.85 && lat.length > 1 ? (lat[Math.floor(r() * (lat.length - 1))] + e.lw / 2) : (r() - 0.5) * (wide - 2)) + (r() - 0.5) * 0.3, p = at(o); crack(p[0], p[1], q[2], 2 + r() * r() * 22, 15, w); }
    }
  }
  O.mesh(std(Object.assign({ map: TX.lane, color: 0x050505, transparent: true, opacity: 0.5, depthWrite: false, roughness: 0.7 }, off(-1, -1))), 1);
  K.mesh(lineMat({ color: 0x131315, roughness: 0.78, envMapIntensity: 0.5, polygonOffsetUnits: -1 }), -2, 120);
}
yield; MT.paintW = paintMat(0xf2f2ec); MT.paintY = paintMat(0xe0a512);
{
  const W = new Ribbon(), Y = new Ribbon(), y = 0.012;
  const left = l => ART.cut(TOWN_ID, pairs(l));      // (what is left of a line where somebody has painted a crosswalk: 55_art.js)
  for (const l of D.marks.yc) for (const P of left(l)) Y.line(P, 0.11, y);
  if (TOWN_ID === 'bellevue') { const P = BELSQ.drive.mid.map(q => BELSQ.at(...q)); for (const o of [-0.15, 0.15]) Y.line(P.map((p, i) => { const a = P[Math.max(0, i - 1)], b = P[Math.min(P.length - 1, i + 1)], l = Math.hypot(b[0] - a[0], b[1] - a[1]); return [p[0] + (b[1] - a[1]) / l * o, p[1] - (b[0] - a[0]) / l * o]; }), 0.1, y); }      // (the drive west of Bellevue Square, of which the map has no lines: 36_square.js)
  for (const l of D.marks.ye) for (const P of left(l)) Y.line(P, 0.12, y);
  for (const l of D.marks.yd || []) for (const P of left(l)) Y.line(P, 0.11, y, 3.05, 9.15);   // the broken yellow line inside a shared turning lane
  for (const l of D.marks.ws) for (const P of left(l)) W.line(P, 0.15, y);
  for (const l of D.marks.wd) for (const P of left(l)) W.line(P, 0.12, y, 3.05, 9.15);
  for (const s of D.stopbars) W.seg([s[0], s[1]], [s[2], s[3]], 0.5, y);
  for (const s of D.stallLines) W.seg([s[0], s[1]], [s[2], s[3]], 0.1, y);
  for (const [i, x] of D.xwalks.entries()) {
    if (ART.gone(TOWN_ID, 'xwalk ' + i)) continue;      // (one that somebody has painted: 55_art.js)
    const a = x.a, b = x.b, L = Math.hypot(b[0] - a[0], b[1] - a[1]); if (L < 1) continue; const cx = (b[0] - a[0]) / L, cz = (b[1] - a[1]) / L, px = cz, pz = -cx;
    if (x.style === 'zebra') for (let t = 0.6; t < L - 0.3; t += 1.25) { const mx = a[0] + cx * t, mz = a[1] + cz * t; W.seg([mx - px * 1.5, mz - pz * 1.5], [mx + px * 1.5, mz + pz * 1.5], 0.62, y); }
    else for (const o of [-1.5, 1.5]) W.seg([a[0] + px * o, a[1] + pz * o], [b[0] + px * o, b[1] + pz * o], 0.3, y);
  }
  W.mesh(MT.paintW, -1); Y.mesh(MT.paintY, -1);      // (before the traffic's dirt, which lies on it)
  // sidewalk joints, and along the back of each the crack where it meets what is behind it
  const J = new Ribbon(), OWN = ART.floors(TOWN_ID);      // (none on the floor that a work of art brings along: 55_art.js)
  for (const e of D.foot.edges) {
    if (e.k !== 0 || e.s !== 0) continue; const P = pairs(e.pts), cum = cumLen(P), L = cum[cum.length - 1], w = (e.w || 2.2) - 0.25;
    // (e.j: how far the concrete goes on to the right and to the left of the walk at each joint, in fifths of a meter: there the joints run on, and others along the street make slabs of it)
    let n = 0, was = null; for (let s = 0.75; s < L; s += 1.52, n += 2) {
      const q = pointAt(P, cum, s); if (onRoad(q[0], q[1]) || OWN.some(Q => inPoly(q[0], q[1], Q))) { was = null; continue; } const r = rightOf(q[2]), far = i => Math.max(w / 2, (parseInt(e.j && e.j[n + i] || '0', 36) || 0) / 5 - 0.03), at = (A, o) => [A.q[0] + A.r[0] * o, A.q[1] + A.r[1] * o], now = { q, r, a: far(0), b: far(1) };
      J.seg(at(now, -now.b), at(now, now.a), 0.022, CURB + 0.004); if (was) for (const [k, sd] of [['a', 1], ['b', -1]]) for (let o = w / 2 + 0.1; o < Math.min(was[k], now[k]) - 0.5; o += 1.52) J.seg(at(was, o * sd), at(now, o * sd), 0.022, CURB + 0.004); was = now;
    }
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
const GROUNDS = world.children.slice(GROUND0); for (const m of GROUNDS) { if (long()) yield; cutOut(m.geometry); }      // (all of it is in place: now what is not the town's comes out)
GROUNDS.push(...(ENDS.mend() || []));      // (and what is there instead goes in)
