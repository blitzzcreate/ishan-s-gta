// =====================================================================================
// What grows on open ground. Round the camera, blades of grass: short on lawns, longer on verges and waste land, with daisies here and there. They
// are placed on the graphics card from a map of where grass grows, so there are never more of them than can be seen. And ferns, tall grasses and
// low shrubs in the beds, on the medians and along the foot of walls. Nothing here is in anybody's way.
// =====================================================================================
const MEADOW = yield* (function* () {
  // ----------------------------------------------------------------------------- the map: two dots to a meter, one byte each: what grows there (top three bits) and how much of the dot it covers
  const { x0, z0 } = MASK, R = 2, W = MASK.w >> 1, H = MASK.h >> 1, S = D.surf, B = 4, BW = Math.ceil(W / R / B), BH = Math.ceil(H / R / B);
  const SORTS = [['far', D.far, 0.19], ['grass', S.grass, 0.095], ['park', S.park, 0.062], ['lawn', S.lawn, 0.052], ['median', S.median, 0.12], ['scrub', S.scrub, 0], ['dirt', S.dirt, 0]], FAR = 1, SCRUB = 6, DIRT = 7;      // (name, where, how tall)
  const G8 = new Uint8Array(W * H), any = new Uint8Array(BW * BH);
  {
    const c = mkCanvas(W, H), g = c.getContext('2d', READ);
    SORTS.forEach(([, list], i) => { g.fillStyle = `rgb(${(i + 1) * 36},0,0)`; for (const rings of list || []) { g.beginPath(); for (const r of rings) { for (let j = 0; j < r.length; j += 2) { const X = (r[j] - x0) * R, Y = (r[j + 1] - z0) * R; j ? g.lineTo(X, Y) : g.moveTo(X, Y); } g.closePath(); } g.fill('evenodd'); } });
    const ring = P => { g.beginPath(); P.forEach((p, i) => i ? g.lineTo((p[0] - x0) * R, (p[1] - z0) * R) : g.moveTo((p[0] - x0) * R, (p[1] - z0) * R)); g.closePath(); g.fill(); }, wipe = 'destination-out';
    for (const f of ENDS.fills) { const i = SORTS.findIndex(q => q[0] === f.kind); g.globalCompositeOperation = i < 0 ? wipe : 'source-over'; g.fillStyle = `rgb(${(i + 1) * 36},0,0)`; ring(f.P); }      // (what has been changed where they begin: 29_ends.js)
    g.globalCompositeOperation = wipe; for (const P of ENDS.paved) ring(P); for (const P of ART.floors(TOWN_ID)) ring(P);      /* (nor through the slab under a work of art: 55_art.js) */ for (const b of BLD) if (!((b.y0 || 0) > 0.5)) ring(b.P);      // (nor under a house, though the map may call its ground a lawn: one can walk into it, and blades would come up through its floor)
    if (D.rail) for (const P of [...D.rail.halls.map(pairs), ...(D.rail.houses ? [[[572.3, 63.6], [577.1, 63.6], [576.8, 65.6], [572.6, 65.6]], [[583.5, 54.2], [589.4, 54.2], [589.4, 57.6], [583.5, 57.6]], [[573, 35.8], [576.5, 35.8], [576.5, 38.4], [573, 38.4]]] : [])]) ring(P);      // (nor on the floor of a station, and on what is paved before its doors: 52_railway.js)
    for (const q of LINKS.of(TOWN_ID)) { const L = q.L; g.beginPath(); for (const sd of [-1, 1]) for (let i = 0; i <= L.N; i++) { const s = (sd < 0 ? i : L.N - i) * L.DS, p = L.at(s, sd * ENDS.reach(q, s, sd)), X = (p.x + q.ox - x0) * R, Y = (p.z + q.oz - z0) * R; i || sd > 0 ? g.lineTo(X, Y) : g.moveTo(X, Y); } g.closePath(); g.fill(); }      // (not on the land of the roads out of town: what grows there is theirs)
    yield* readBack(c, (a, o) => { for (let k = o / W, n = 0; n < a.length; k++) for (let i = 0; i < W; i++, n += 4) { const v = a[n + 3]; if (!v) continue; const s = clamp(Math.round(a[n] / 36), 1, 7); G8[k * W + i] = s << 5 | v >> 3; if (SORTS[s - 1][2]) any[(k / (R * B) | 0) * BW + (i / (R * B) | 0)] = 1; } });
  }
  const LIFT = new Map(); ENDS.each(1 / R, (x, z, y) => { const i = Math.floor((x - x0) * R), k = Math.floor((z - z0) * R), q = k * W + i; if (i >= 0 && k >= 0 && i < W && k < H) LIFT.set(q, Math.max(LIFT.get(q) || 0, clamp(Math.round(y * 100), 0, 255))); });      // how high the ground stands there above the town's, in centimeters, for the dots where it does (banks: 29_ends.js)
  const at = (x, z) => { const i = Math.floor((x - x0) * R), k = Math.floor((z - z0) * R); return i < 0 || k < 0 || i >= W || k >= H ? 0 : G8[k * W + i]; }, kindAt = (x, z) => { const b = at(x, z); return (b & 31) > 27 ? b >> 5 : 0; }, green = k => k > FAR && k < SCRUB;
  // the piece of it round the camera, for the graphics card: how tall, how much of the dot, how wild, how high the ground is
  const N = 192, win = new Uint8Array(N * N * 4), tex = new THREE.DataTexture(win, N, N, THREE.RGBAFormat); tex.minFilter = tex.magFilter = THREE.LinearFilter; let wi = 1e9, wk = 1e9;
  const LUT = new Uint8Array(256 * 3); for (let b = 0; b < 256; b++) { const s = b >> 5, c = (b & 31) / 31; if (!s) continue; const h = SORTS[s - 1][2]; if (!h) continue; LUT[b * 3] = Math.round(h * 1000 * c); LUT[b * 3 + 1] = Math.round(255 * c); LUT[b * 3 + 2] = Math.round(255 * c * clamp((h - 0.05) / 0.08, 0, 1)); }
  const U = { tGrow: { value: tex }, tNoise: { value: TX.noise }, tGrass: { value: TX.grass.map }, uGrow: { value: new THREE.Vector4(0, 0, R / N, 0) }, uCar: { value: new THREE.Vector4() } };
  function shift(x, z) {
    const i0 = Math.round((x - x0) * R / 16) * 16 - N / 2, k0 = Math.round((z - z0) * R / 16) * 16 - N / 2; if (Math.abs(i0 - wi) < 20 && Math.abs(k0 - wk) < 20) return; wi = i0; wk = k0; win.fill(0);
    for (let k = Math.max(0, -k0); k < N && k + k0 < H; k++) for (let i = Math.max(0, -i0), q = (k + k0) * W + i0 + i, o = (k * N + i) * 4; i < N && i + i0 < W; i++, q++, o += 4) { const b = G8[q] * 3; win[o] = LUT[b]; win[o + 1] = LUT[b + 1]; win[o + 2] = LUT[b + 2]; if (LIFT.size) win[o + 3] = LIFT.get(q) || 0; }
    tex.needsUpdate = true; U.uGrow.value.x = x0 + i0 / R; U.uGrow.value.y = z0 + k0 / R;
  }
  // ----------------------------------------------------------------------------- the blades of one square, four meters wide (and turned about from one square to the next)
  // position: where the blade is rooted (0..1, 0..1) and how far up it this corner is (2 or more: a daisy); bl: the way it leans, which side of it, its size, its shade
  function patch(n, rows, seed, daisies) {
    const r = mulberry(seed), p = [], b = [], ix = []; let base = 0, cx = 0, cz = 0;
    for (let i = 0; i < n; i++) {
      if (i % 6 === 0) { cx = r(); cz = r(); } const x = (cx + (r() - 0.5) * 0.045 + 1) % 1, z = (cz + (r() - 0.5) * 0.045 + 1) % 1, a = r() * 255, s = r() * 255, k = r() * 255;
      for (let j = 0; j < rows; j++) for (const sd of [0, 255]) { p.push(x, j / rows, z); b.push(a, sd, s, k); } p.push(x, 1, z); b.push(a, 127.5, s, k);
      for (let j = 0; j + 1 < rows; j++) { const q = base + j * 2; ix.push(q, q + 1, q + 3, q, q + 3, q + 2); } const q = base + rows * 2 - 2; ix.push(q, q + 1, q + 2); base += rows * 2 + 1;
    }
    for (let i = 0; i < daisies; i++) { const x = r(), z = r(), a = r() * 255, s = r() * 255, k = r() * 255; for (const [sd, t] of [[0, 2], [255, 2], [255, 3], [0, 3]]) { p.push(x, t, z); b.push(a, sd, s, k); } ix.push(base, base + 1, base + 2, base, base + 2, base + 3); base += 4; }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3)); g.setAttribute('bl', new THREE.BufferAttribute(new Uint8Array(b), 4, true)); g.setIndex(base > 65535 ? new THREE.Uint32BufferAttribute(ix, 1) : new THREE.Uint16BufferAttribute(ix, 1)); return g;
  }
  const GLSL = `
 {
  vec2 o = instanceMatrix[ 3 ].xz, bi = floor( o * 0.25 ), bh = fract( sin( vec2( dot( bi, vec2( 12.9898, 78.233 ) ), dot( bi, vec2( 39.346, 11.135 ) ) ) ) * vec2( 43758.5453, 23421.631 ) ), q = bh.x > 0.5 ? position.zx : position.xz;
  q = ( fract( q + bh ) - 0.5 ) * 4.0; vec2 gp = o + q; float y0 = instanceMatrix[ 3 ].y, t = position.y; vec4 gw = texture2D( tGrow, ( gp - uGrow.xy ) * uGrow.z );
  float up = gw.a * 2.55; y0 += up; vec3 ey = vec3( - cameraPosition.x, cameraPosition.y, cameraPosition.z ) - vec3( gp.x, y0, gp.y ); float d = length( ey ), wild = gw.b / max( gw.g, 0.02 );
  vec2 sp = vec2( - gp.x, gp.y ); vec4 n0 = texture2D( tNoise, gp * 0.043 ), f0 = texture2D( tNoise, sp * 0.0061 ), f1 = texture2D( tNoise, sp.yx * 0.031 + 0.4 ); bool daisy = t > 1.5;
  float ht = gw.r / max( gw.g, 0.02 ) * 0.255 * ( 0.5 + 0.85 * bl.z ) * mix( 1.0, 0.35 + 1.9 * n0.r * f1.g * 1.6, wild ) * step( 0.54 + 0.3 * bl.z * wild, gw.g ) * ( 1.0 - smoothstep( uFade.x, uFade.y, d ) );
  vec2 cr = gp - uCar.xy; cr = vec2( cr.x * uCar.w - cr.y * uCar.z, cr.x * uCar.z + cr.y * uCar.w ); if ( abs( cr.x ) < 0.98 && abs( cr.y ) < 2.35 ) ht *= 0.3;                       // (under the car it is pressed down)
  if ( daisy && ( n0.b + f1.g * 0.5 > 0.52 || wild > 0.9 ) ) ht = 0.0; if ( ht < 0.010 ) t = 0.0;
  float a = bl.x * 6.2831853, side = bl.y * 2.0 - 1.0, px = 2.0 * d * uFade.w / projectionMatrix[ 1 ][ 1 ], lean = 0.22 + 0.62 * bl.w + 0.25 * wild, gust = ( sin( uTime * 1.6 + gp.x * 0.33 + gp.y * 0.21 ) + 0.6 * sin( uTime * 3.3 + gp.x * 1.1 - gp.y * 0.7 + bl.x * 3.0 ) ) * 0.11;
  vec2 dr = vec2( cos( a ), sin( a ) ), sd = normalize( vec2( ey.z, - ey.x ) + 1e-5 ), pd = vec2( - dr.y, dr.x ); pd *= dot( pd, sd ) < 0.0 ? -1.0 : 1.0; sd = normalize( sd + pd * 0.5 );
  if ( daisy ) {
   float rr = max( 0.013 + 0.007 * bl.z, px * 0.5 ) * step( 0.010, ht ) * smoothstep( 15.0, 7.0, d ); vec3 X = vec3( sd.x, 0.0, sd.y ), Y = normalize( cross( ey, X ) ); Y *= Y.y < 0.0 ? -1.0 : 1.0; vFl = vec3( side, t * 2.0 - 5.0, 1.0 + smoothstep( 6.0, 2.5, d ) );
   gP = vec3( q.x, up + ht * 1.25 + 0.012, q.y ) + ( X * side + Y * vFl.y ) * rr; gN2 = vec3( 0.0, 1.0, 0.0 ); vGr = vec4( vec3( 0.60, 0.60, 0.57 ), 1.0 );
  } else {
   float wd = max( ( 0.0026 + 0.0022 * bl.z + 0.0016 * wild ) * uFade.z, px * 0.55 ) * ( 1.0 - 0.3 * t ) * step( 0.010, ht ); vec2 off = ( dr * lean * t * t + vec2( 0.8, 0.6 ) * gust * t * t ) * ht;
   gP = vec3( q.x + off.x + sd.x * wd * side, up + ht * t * ( 1.0 - 0.25 * lean * t ), q.y + off.y + sd.y * wd * side ); gN2 = normalize( vec3( dr.x * 0.42, 1.0, dr.y * 0.42 ) ); vFl = vec3( 0.0 );
   vec3 c = texture2D( tGrass, gp / 2.6 ).rgb; c = mix( vec3( 0.108, 0.140, 0.030 ), c * c, 0.35 ); c *= 1.0 + 0.6 * ( ( f0.r - 0.5 ) * 1.1 + ( f1.g - 0.5 ) * 0.55 ); c *= mix( vec3( 0.86, 0.95, 0.70 ), vec3( 0.80, 0.72, 0.42 ), smoothstep( 0.45, 0.72, f0.g * 0.5 + f1.r * 0.5 ) );
   c *= mix( 0.80, 1.62, t ) * ( 0.80 + 0.5 * bl.w ); c = mix( c, vec3( 0.26, 0.21, 0.10 ), step( 0.90 - 0.14 * wild, bl.w ) * step( 0.5, bl.z ) * 0.75 * t ); vGr = vec4( c, mix( 0.34, 1.0, t ) );
  }
 }`;
  function blades(fade) {
    const m = std({ roughness: 0.62, side: THREE.DoubleSide }), u = Object.assign({ uFade: { value: fade } }, U);
    m.onBeforeCompile = sh => {
      withGU(sh, true); Object.assign(sh.uniforms, u);
      sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nattribute vec4 bl; uniform sampler2D tGrow, tNoise, tGrass; uniform vec4 uGrow, uFade, uCar; uniform float uTime; varying vec4 vGr; varying vec3 vFl; vec3 gP, gN2;').replace('#include <beginnormal_vertex>', GLSL + '\nvec3 objectNormal = gN2;').replace('#include <begin_vertex>', 'vec3 transformed = gP;');
      sh.fragmentShader = '#define LEAF_LIGHT ( 0.55 * vGr.a )\n#define OPEN_K 0.8\n' + sh.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec4 vGr; varying vec3 vFl;')
        .replace('#include <map_fragment>', 'diffuseColor.rgb = vGr.rgb; if ( vFl.z > 0.5 ) { float rd = length( vFl.xy ), leaf = abs( fract( atan( vFl.y, vFl.x ) * 2.0690 ) - 0.5 ) * 2.0; if ( rd > 1.0 - ( vFl.z - 1.0 ) * ( 0.16 + 0.55 * pow( leaf, 3.0 ) ) ) discard; diffuseColor.rgb = mix( vec3( 0.62, 0.36, 0.03 ), vGr.rgb * ( 0.78 + 0.22 * smoothstep( 0.3, 0.8, rd ) ), smoothstep( 0.30, 0.36, rd ) ); }')
        .replace('#include <normal_fragment_begin>', 'vec3 normal = normalize( vNormal ); vec3 geometryNormal = normal;')
        .replace('#include <aomap_fragment>', '#include <aomap_fragment>\n reflectedLight.indirectDiffuse *= vGr.a; reflectedLight.directDiffuse *= 0.4 + 0.6 * vGr.a; reflectedLight.indirectSpecular *= 0.12; reflectedLight.directSpecular *= 0.22 * vGr.a;');
    };
    m.customProgramCacheKey = () => 'blade'; return m;
  }
  const NEARN = 72, FARN = 280, fadeA = new THREE.Vector4(), fadeB = new THREE.Vector4(), mk = (geo, fade, n) => { const m = new THREE.InstancedMesh(geo, blades(fade), n), I = new THREE.Matrix4(); for (let i = 0; i < n; i++) m.setMatrixAt(i, I); m.instanceMatrix.setUsage(THREE.DynamicDrawUsage); m.frustumCulled = false; m.receiveShadow = true; m.visible = false; world.add(m); return m; };
  const wide = mk(patch(1500, 1, 3131, 26), fadeA, FARN), close = mk(patch(4200, 2, 1717, 0), fadeB, NEARN), sp = new THREE.Sphere(new THREE.Vector3(), 3.1);
  const REACH = [0, 0, 18, 26, 34], NEAR = [0, 0, 0, 8, 11];      // how far they are drawn, by the level of quality (12_render.js): all of them, and the many fine ones close by
  function update(cam) {
    const lv = clamp(POST.Q.level, 0, 4), far = REACH[lv], near = NEAR[lv], cx = -cam.position.x, cy = cam.position.y, cz = cam.position.z; wide.visible = close.visible = false; if (!far || cy > far * 0.8) return;
    shift(cx, cz); const s = Math.sin(P.h), c = Math.cos(P.h), px = 1 / Math.max(300, POST.state().h || 900); U.uCar.value.set(P.x, P.z, s, c); fadeA.set(far * 0.62, far, 1.9, px); fadeB.set(near * 0.6, near, 1, px); let a = 0, b = 0;
    for (let k = Math.max(0, Math.floor((cz - far - z0) / B)); k < BH && z0 + k * B < cz + far; k++) for (let i = Math.max(0, Math.floor((cx - far - x0) / B)); i < BW && x0 + i * B < cx + far; i++) {
      if (!any[k * BW + i]) continue; const x = x0 + (i + 0.5) * B, z = z0 + (k + 0.5) * B, d = Math.hypot(x - cx, z - cz, cy); if (d > far + 2.9) continue; sp.center.set(-x, CURB, z); if (!SQ.fr.intersectsSphere(sp)) continue;
      if (a < FARN) { const A = wide.instanceMatrix.array; A[a * 16 + 12] = x; A[a * 16 + 13] = CURB; A[a++ * 16 + 14] = z; } if (near && d < near + 2.9 && b < NEARN) { const A = close.instanceMatrix.array; A[b * 16 + 12] = x; A[b * 16 + 13] = CURB; A[b++ * 16 + 14] = z; }
    }
    wide.count = a; close.count = b; wide.visible = a > 0; close.visible = b > 0; if (a) wide.instanceMatrix.needsUpdate = true; if (b) close.instanceMatrix.needsUpdate = true;
  }

  // ----------------------------------------------------------------------------- beds, medians, vacant lots, and along the foot of walls
  yield; const all = [], r = mulberry(7321), F = FLORA.by, TINT = { fern: [0x6c8446, 0x5f763c, 0x768c50], tuft: [0x6c6846, 0x59633c, 0x726c4c], shrub: [0x4f6636, 0x5a7040, 0x465c32], bloom: [0x566c38, 0x5c7240], hedge: [0x43552f, 0x3b4c2b, 0x4a5a31] }, near = (x, z, L, q) => L.some(p => Math.abs(p[0] - x) < q && Math.abs(p[1] - z) < q), PTS = D.trees.map(t => [t[0], t[1]]);
  const trunk = new Map(); for (const p of PTS) { const k = Math.floor(p[0] / 8) + ',' + Math.floor(p[1] / 8); (trunk.get(k) || trunk.set(k, []).get(k)).push(p); } const byTree = (x, z) => { for (let i = -1; i < 2; i++) for (let k = -1; k < 2; k++) if (near(x, z, trunk.get((Math.floor(x / 8) + i) + ',' + (Math.floor(z / 8) + k)) || [], 0.55)) return true; return false; };
  const plant = (x, z, name, w, h) => { const k = F[name], t = TINT[name]; all.push({ x, z, k, c: col(t[Math.floor(r() * t.length)]), m: mtx(x, CURB - 0.02, z, r() * 6.283, w, h, w) }); };
  const some = (x, z, clumps) => { const q = hashStr(Math.floor(x / clumps) + ',' + Math.floor(z / clumps) + 'bed'), v = 0.8 + 0.45 * r(); if (q < 0.34) plant(x, z, 'fern', v, v); else if (q < 0.62) plant(x, z, 'tuft', v * 0.85, v * 0.9); else if (q < 0.84) plant(x, z, 'shrub', v * 0.40, v * 0.62); else plant(x, z, 'bloom', v * 0.42, v * 0.66); };
  const inside = (x, z) => x > D.bbox[0] - 30 && x < D.bbox[2] + 30 && z > D.bbox[1] - 30 && z < D.bbox[3] + 30;
  for (const [name, list, step, share] of [['scrub', S.scrub, 1.25, 0.62], ['median', S.median, 1.5, 0.5], ['dirt', S.dirt, 2.6, 0.16]]) for (const rings of list || []) {
    if (long()) yield; let a = 1e9, b = -1e9, c = 1e9, d = -1e9; const Q = rings[0]; for (let i = 0; i < Q.length; i += 2) { a = Math.min(a, Q[i]); b = Math.max(b, Q[i]); c = Math.min(c, Q[i + 1]); d = Math.max(d, Q[i + 1]); } const want = SORTS.findIndex(s => s[0] === name) + 1;
    for (let z = c + step / 2; z < d; z += step) for (let x = a + step / 2; x < b; x += step) { const X = x + (r() - 0.5) * step * 0.8, Z = z + (r() - 0.5) * step * 0.8, q = r(); if (q > share || !inside(X, Z) || kindAt(X, Z) !== want || byTree(X, Z)) continue; if (name === 'dirt') plant(X, Z, 'tuft', 0.4 + 0.5 * r(), 0.3 + 0.5 * r()); else some(X, Z, 5); }
  }
  // along a wall with grass at its foot: a clipped hedge, ferns and rhododendrons, or tall grasses, wall by wall; never across a door
  for (const b of BLD) {
    if (long()) yield; if (!inside((b.x0 + b.x1) / 2, (b.z0 + b.z1) / 2) || (b.y0 || 0) > 0.5) continue; const n = b.P.length, doors = DOORS.filter(q => q[0] > b.x0 - 3 && q[0] < b.x1 + 3 && q[1] > b.z0 - 3 && q[1] < b.z1 + 3), mood = hashStr(b.id + 'bed'); if (mood < 0.22) continue;
    for (let i = 0; i < n; i++) {
      const p = b.P[i], q = b.P[(i + 1) % n], L = Math.hypot(q[0] - p[0], q[1] - p[1]); if (L < 2.4) continue; const dx = (q[0] - p[0]) / L, dz = (q[1] - p[1]) / L, h = hashStr(b.id + 'w' + i); if (h < 0.3) continue;
      const sd = green(kindAt(p[0] + dx * L / 2 + dz * 1.1, p[1] + dz * L / 2 - dx * 1.1)) ? 1 : green(kindAt(p[0] + dx * L / 2 - dz * 1.1, p[1] + dz * L / 2 + dx * 1.1)) ? -1 : 0; if (!sd) continue; const kind = mood < 0.5 ? 0 : h < 0.7 ? 1 : 2, step = kind ? 1.25 : 0.92;
      for (let s = 0.7; s < L - 0.6; s += step * (kind ? 0.8 + 0.5 * r() : 1)) {
        const o = kind ? 0.62 + 0.25 * r() : 0.62, x = p[0] + dx * s + dz * o * sd, z = p[1] + dz * s - dx * o * sd, v = 0.85 + 0.35 * r(), u = r(); if (!green(kindAt(x, z)) || !green(kindAt(x + dz * sd * 0.8, z - dx * sd * 0.8)) || near(x, z, doors, 1.7) || byTree(x, z)) continue;
        if (!kind) all.push({ x, z, k: F.hedge, c: col(TINT.hedge[Math.floor(mood * 9) % 3]), m: mtx(x, CURB - 0.02, z, Math.atan2(dz * sd, -dx * sd), 0.95, 0.76, 1) }); else if (kind === 1) { if (u < 0.45) plant(x, z, 'fern', v, v); else if (u < 0.8) plant(x, z, 'shrub', v * 0.44, v * 0.72); else plant(x, z, 'bloom', v * 0.46, v * 0.8); } else plant(x, z, 'tuft', v * 0.85, v * 0.95);
      }
    }
  }
  // the feet of the street trees: a grate of cast iron where the map has one, elsewhere by turns, block by block, a grate or a bed as wide as the sidewalk leaves room for (43_flora.js), square to the curb, and no bed where a lamp or a bench would stand in it; and round most of them a few leaves that have fallen
  yield; const POSTS = [...D.lamps, ...D.bins, ...D.racks, ...D.benches].map(q => [q[0], q[1]]).concat(D.signs.map(q => [q.x, q.z])); for (const [i, [x, z, kind, , , grate]] of D.trees.entries()) {
    if (long()) yield; if (kind !== 2 || ART.gone(TOWN_ID, 'tree ' + i) || !inside(x, z) || onRoad(x, z) || green(kindAt(x, z))) continue; const a0 = nearestRoadDir(x, z, 4), far = (u, v, m) => { let d = 0.1; while (d < m && !onRoad(x + u * d, z + v * d)) d += 0.05; return d; }, to = a => { const f = fwd(a), d = far(f[0], f[1], 5); return [f[0] * d, f[1] * d, d]; }, p = to(a0 - 20), q = to(a0 + 20), side = p[2] < 4.9 && q[2] < 4.9, h = side ? Math.atan2(-(q[1] - p[1]), q[0] - p[0]) + Math.PI * (Math.cos(Math.atan2(-(q[1] - p[1]), q[0] - p[0]) - a0 * D2R) < 0) : a0 * D2R;
    const f = [Math.sin(h), Math.cos(h)], w = far(f[0], f[1], 0.75) - 0.06, b = hashStr(Math.floor(x / 70) + 'foot' + Math.floor(z / 70)), c = col(TINT.hedge[Math.floor(b * 9) % 3]), fell = hashStr(x + 'fall' + z); if (fell < 0.7) { const g = 0.75 + 0.5 * fell; all.push({ x, z, k: F.litter, c, m: mtx(x, CURB, z, fell * 40, g, 1, g) }); } if (w < 0.28) continue;
    if ((grate || b < 0.45 || near(x, z, POSTS, 1.25)) && w > 0.46) { const s = Math.min(1, w / 0.625); all.push({ x, z, k: F.grate, c, m: mtx(x, CURB, z, h, s, 1, s) }); } else { const l = onRoad(x + f[1] * 0.95, z - f[0] * 0.95) || onRoad(x - f[1] * 0.95, z + f[0] * 0.95) ? 0.62 : 1; all.push({ x, z, k: F.bed, c, m: mtx(x, CURB - 0.01, z, h, l, 1, Math.min(1, w / 0.55)) }); }
  }
  yield; FLORA.plant([...all.filter(q => !TAKEN(q.x, q.z) && !ENDS.gone(q.x, q.z) && !ART.on(TOWN_ID, q.x, q.z, 0.7, 3)), ...ENDS.plants(), ...ART.plants(TOWN_ID).filter(q => F[q.k]).map(q => ({ x: q.x, z: q.z, k: F[q.k], c: col(q.c), m: mtx(q.x, CURB - 0.02 + q.y, q.z, q.turn, q.wide, q.high, q.wide, q.lean) }))], SQ, world);      // (the last: what grows in the beds that belong to a work of art, 55_art.js)
  return { update, kindAt, onGrass: (x, z) => green(kindAt(x, z)), count: all.length };
})();
const onGrass = MEADOW.onGrass;         // whether grass grows at a point: a tire that slides there leaves a rut, not rubber (78_effects.js)
