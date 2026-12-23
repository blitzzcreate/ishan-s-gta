// =====================================================================================
// The start straight of the circuit: the grandstand under its hanging roof with everybody in it, the pits across the road with their
// garages open, the race control tower, and the big screen beyond the first corner. Built once by 86_race.js; see 86_circuit.js.
// =====================================================================================

// ----------------------------------------------------------------------------- spectators
// One figure that sits or stands: each corner of it knows where it is in both, and the graphics card moves it from one to the other. A wave
// runs along the stand now and then, some of them clap or throw up their arms, and every head follows the player's car.
//   SPECT.block(list, parent)    list: [{ x, y, z, h, k (size), top, leg, skin, hair, seed, fan (0..1: over 0.86 they stand), f (1 long hair, 2 a cap; +4: on the other side of the road; +8: looks at nothing), along (where, along the stand) }]
const SPECT = (() => {
  const TOP = 1, SKIN = 0, LEG = 2, HAIR = 3, SHOE = 4, U = { uLook: { value: 0 }, uWaveT: { value: 0 }, uCheer: { value: 0.35 }, uNear: { value: new THREE.Vector4(0, 0, 0, -1) } };
  function build(q) {
    const p = [], n = [], st = [], s = [], ix = [], ns = (a, b, c) => [a, b, c][q];
    // a tube through the points A (sitting) and B (standing); R: [half wide, half deep] at each; w: [arm: -1 left, 1 right; head; group: 1 long hair, 2 a cap]
    const tube = (A, B, R, seg, slot, w = [0, 0, 0], lid = true) => {
      const at = p.length / 3, m = A.length, dir = (L, i) => V3.unit(V3.sub(L[Math.min(m - 1, i + 1)], L[Math.max(0, i - 1)])), fr = (L, i) => { const t = dir(L, i), u = V3.unit(Math.abs(t[0]) > 0.9 ? V3.cross(t, [0, 1, 0]) : V3.cross([1, 0, 0], t)); return [V3.unit(V3.cross(t, u)), u]; };
      for (let i = 0; i < m; i++) { const f = fr(A, i), g = fr(B, i); for (let j = 0; j < seg; j++) { const a = (j + 0.5) / seg * 6.2832, c = Math.cos(a), e = Math.sin(a), P = (L, F) => V3.mad(V3.mad(L[i], F[0], c * R[i][0]), F[1], e * R[i][1]), N = V3.unit(V3.mad(V3.mad([0, 0, 0], f[0], c / Math.max(R[i][0], 0.01)), f[1], e / Math.max(R[i][1], 0.01))); p.push(...P(A, f)); st.push(...P(B, g)); n.push(...N); s.push(slot, w[0], w[1], w[2]); } }
      for (let i = 0; i + 1 < m; i++) for (let j = 0; j < seg; j++) { const a = at + i * seg + j, b = at + i * seg + (j + 1) % seg, c = a + seg, d = b + seg; ix.push(a, b, c, b, d, c); }
      if (lid) for (const [i, sg] of [[0, -1], [m - 1, 1]]) if (R[i][0] > 0.03) { const c = p.length / 3, d = dir(A, i); p.push(...A[i]); st.push(...B[i]); n.push(d[0] * sg, d[1] * sg, d[2] * sg); s.push(slot, w[0], w[1], w[2]); for (let j = 0; j < seg; j++) { const a = at + i * seg + j, b = at + i * seg + (j + 1) % seg; ix.push(...(sg > 0 ? [a, b, c] : [b, a, c])); } }
    };
    const U1 = 0.42, up = L => L.map(v => [v[0], v[1] + U1, v[2] + 0.04]), V = (L, R, seg, slot, w, lid) => tube(L, up(L), R, seg, slot, w, lid), done = () => { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(n, 3)); g.setAttribute('aStand', new THREE.Float32BufferAttribute(st, 3)); g.setAttribute('aS', new THREE.Float32BufferAttribute(s, 4)); g.setIndex(ix); g.tris = ix.length / 3; return g; };
    if (q < 0) {      // far away: hardly more than a doll
      V([[0, 0.43, 0], [0, 1.06, -0.01]], [[0.175, 0.13], [0.15, 0.09]], 3, TOP, [0, 0, 0], false); V([[0, 1.09, 0.02], [0, 1.22, 0.012], [0, 1.32, 0]], [[0.05, 0.06], [0.08, 0.097], [0.045, 0.055]], 4, SKIN, [0, 1, 0], false); V([[0, 1.20, -0.03], [0, 1.35, -0.006]], [[0.088, 0.088], [0.045, 0.055]], 4, HAIR, [0, 1, 0]);
      for (const m of [1, -1]) V([[m * 0.18, 1.02, -0.01], [m * 0.26, 0.76, 0.045], [m * 0.10, 0.605, 0.31]], [[0.055, 0.055], [0.045, 0.047], [0.034, 0.03]], 3, TOP, [m, 0, 0], false); tube([[0, 0.5, -0.02], [0, 0.5, 0.43], [0, 0.06, 0.42]], [[0, 0.93, 0.03], [0, 0.48, 0.035], [0, 0.06, 0.015]], [[0.18, 0.09], [0.16, 0.07], [0.13, 0.05]], 3, LEG, [0, 0, 0], false); return done();
    }
    // trunk, neck, head, hair
    V(q ? [[0, 0.43, 0], [0, 0.60, 0.005], [0, 0.82, 0.0], [0, 1.00, -0.012], [0, 1.075, -0.014]] : [[0, 0.43, 0], [0, 0.95, 0], [0, 1.07, -0.01]], q ? [[0.168, 0.125], [0.150, 0.108], [0.180, 0.118], [0.200, 0.098], [0.085, 0.066]] : [[0.165, 0.12], [0.195, 0.11], [0.09, 0.07]], ns(5, 7, 10), TOP);
    if (q) V([[0, 1.05, -0.006], [0, 1.16, 0.006]], [[0.055, 0.056], [0.050, 0.052]], ns(4, 5, 7), SKIN, [0, 0.6, 0], false);
    V(q > 1 ? [[0, 1.115, 0.022], [0, 1.150, 0.022], [0, 1.215, 0.012], [0, 1.280, 0.006], [0, 1.325, 0.000]] : [[0, 1.12, 0.02], [0, 1.22, 0.012], [0, 1.32, 0]], q > 1 ? [[0.034, 0.050], [0.062, 0.078], [0.076, 0.094], [0.072, 0.090], [0.036, 0.046]] : [[0.045, 0.06], [0.077, 0.095], [0.045, 0.055]], ns(5, 6, 9), SKIN, [0, 1, 0]);
    V(q > 1 ? [[0, 1.205, -0.030], [0, 1.255, -0.012], [0, 1.315, -0.006], [0, 1.350, -0.006]] : [[0, 1.21, -0.025], [0, 1.30, -0.01], [0, 1.35, -0.006]], q > 1 ? [[0.080, 0.078], [0.085, 0.094], [0.068, 0.080], [0.022, 0.030]] : [[0.080, 0.080], [0.080, 0.092], [0.03, 0.04]], ns(5, 6, 9), HAIR, [0, 1, 0]);
    if (q) { V([[0, 1.00, -0.080], [0, 1.12, -0.066], [0, 1.24, -0.030]], [[0.085, 0.034], [0.094, 0.052], [0.080, 0.070]], ns(4, 5, 8), HAIR, [0, 0.7, 1]); V([[0, 1.262, 0.030], [0, 1.268, 0.125]], [[0.074, 0.010], [0.052, 0.006]], 4, TOP, [0, 1, 2]); }
    // arms on the lap, legs over the edge of the seat; standing, all of it hangs straight
    for (const m of [1, -1]) {
      V(q ? [[m * 0.175, 1.03, -0.012], [m * 0.232, 0.93, 0.0], [m * 0.262, 0.76, 0.045]] : [[m * 0.18, 1.02, -0.01], [m * 0.26, 0.76, 0.045]], q ? [[0.050, 0.055], [0.052, 0.056], [0.042, 0.044]] : [[0.055, 0.055], [0.045, 0.045]], ns(3, 4, 6), TOP, [m, 0, 0], q > 0);
      V(q > 1 ? [[m * 0.262, 0.77, 0.040], [m * 0.205, 0.665, 0.165], [m * 0.110, 0.610, 0.285], [m * 0.085, 0.600, 0.325]] : [[m * 0.262, 0.77, 0.04], [m * 0.10, 0.605, 0.31]], q > 1 ? [[0.038, 0.040], [0.034, 0.036], [0.026, 0.028], [0.036, 0.018]] : [[0.038, 0.04], [0.030, 0.026]], ns(3, 4, 6), SKIN, [m, 0, 0], q > 0);
      const A = [[m * 0.085, 0.500, -0.02], [m * 0.100, 0.520, 0.24], [m * 0.110, 0.495, 0.42], [m * 0.108, 0.420, 0.455], [m * 0.105, 0.06, 0.42]], B = [[m * 0.085, 0.93, 0.03], [m * 0.095, 0.70, 0.035], [m * 0.098, 0.50, 0.035], [m * 0.098, 0.44, 0.03], [m * 0.098, 0.06, 0.015]], W = [[0.086, 0.090], [0.082, 0.086], [0.064, 0.066], [0.058, 0.062], [0.040, 0.044]], pick = L => q ? L : [L[0], L[2], L[4]];
      tube(pick(A), pick(B), pick(W), ns(3, 4, 7), LEG, [0, 0, 0], false); if (q) tube([[m * 0.106, 0.035, 0.36], [m * 0.112, 0.035, 0.57]], [[m * 0.098, 0.035, -0.05], [m * 0.108, 0.035, 0.16]], [[0.042, 0.040], [0.044, 0.030]], 4, SHOE);
    }
    return done();
  }
  const mat = std({ color: 0xffffff, roughness: 0.86, side: THREE.DoubleSide });
  mat.onBeforeCompile = sh => {
    withGU(sh, true); Object.assign(sh.uniforms, U);
    sh.vertexShader = sh.vertexShader.replace('#include <common>', `#include <common>
attribute vec3 aStand; attribute vec4 aS, iC, iD; varying vec4 vS; varying vec3 vCl, vSp; uniform float uTime, uLook, uWaveT, uCheer; uniform vec4 uNear;
vec3 pHex( float h ) { vec3 c = vec3( floor( h / 65536.0 ), mod( floor( h / 256.0 ), 256.0 ), mod( h, 256.0 ) ) / 255.0; return pow( c, vec3( 2.2 ) ); }
void pose( inout vec3 p, inout vec3 n ) {
 float sd = iD.x, fan = iD.y, long1 = mod( iD.z, 4.0 ), way = floor( iD.z / 4.0 ), along = iD.w, g = aS.w; vS = vec4( aS.x, sd, 0.0, 0.0 ); vSp = p;
 vCl = aS.x < 0.5 ? pHex( iC.z ) : aS.x < 1.5 ? pHex( iC.x ) : aS.x < 2.5 ? pHex( iC.y ) : aS.x < 3.5 ? pHex( iC.w ) : vec3( 0.05, 0.05, 0.06 );
 if ( g > 0.5 && ( g < 1.5 ? long1 != 1.0 : long1 != 2.0 ) ) { p = vec3( 0.0, 0.5, 0.0 ); return; }
 if ( distance( instanceMatrix[ 3 ].xyz, uNear.xyz ) < uNear.w ) { p = vec3( 0.0, 0.5, 0.0 ); return; }      // (a real person is in this seat now: people, below)
 // the wave: it sets out from one end every so often
 float w = uWaveT * 21.0 - along, wv = smoothstep( 0.0, 5.0, w ) * smoothstep( 15.0, 8.0, w ), stand = step( 0.86, fan ), ex = step( 1.0 - uCheer * 0.55, fract( fan * 7.31 ) ), t = uTime * ( 0.8 + 0.5 * fract( sd * 5.1 ) ) + sd * 40.0;
 float up = max( wv, stand ), jump = max( wv * 0.8, ex * stand ) * abs( sin( t * 3.4 ) ) * 0.05; p = mix( p, aStand, up );
 if ( aS.y != 0.0 ) {          // arms: thrown up in the wave and by those who cheer; clapping
  vec3 o = vec3( aS.y * 0.18, 1.02 + 0.42 * up, -0.01 + 0.04 * up ); float a = max( wv * 2.5, ex * ( 2.2 + 0.35 * sin( t * 6.0 + aS.y ) ) ), c = 0.0; if ( ex < 0.5 && fract( sd * 13.7 ) < 0.4 * uCheer + 0.12 ) { a = max( a, 0.55 ); c = ( 0.5 + 0.5 * sin( t * 13.0 ) ) * 0.10; }
  float ca = cos( a ), sa = sin( a ); p -= o; p.yz = vec2( p.y * ca + p.z * sa, p.z * ca - p.y * sa ); n.yz = vec2( n.y * ca + n.z * sa, n.z * ca - n.y * sa ); p += o; p.x += aS.y * ( c - 0.02 + 0.05 * step( 1.5, a ) ); }
 // heads follow the car
 if ( aS.z > 0.0 ) { float a = ( way < 0.5 ? - 1.0 : way < 1.5 ? 1.0 : 0.0 ) * clamp( atan( uLook - along, 15.0 ), - 1.15, 1.15 ) * ( 0.55 + 0.45 * fract( sd * 3.3 ) ) * aS.z + ( fract( sd * 9.7 ) - 0.5 ) * 0.5, c = cos( a ), s = sin( a ); p.xz = vec2( p.x * c + p.z * s, p.z * c - p.x * s ); n.xz = vec2( n.x * c + n.z * s, n.z * c - n.x * s ); }
 float ln = 0.05 * sin( t * 0.7 ) * ( 1.0 - up ); p.z += ln * max( p.y - 0.5, 0.0 ); p.x += 0.03 * sin( t * 0.5 + 2.0 ) * max( p.y - 0.5, 0.0 ); p.y += jump;
}`).replace('#include <beginnormal_vertex>', 'vec3 objectNormal = vec3( normal ), sPo = vec3( position ); pose( sPo, objectNormal );').replace('#include <begin_vertex>', 'vec3 transformed = sPo;');
    sh.fragmentShader = sh.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec4 vS; varying vec3 vCl, vSp;').replace('#include <color_fragment>', `
{ vec3 c = vCl; float s = vS.x; if ( s < 0.5 && vSp.y > 1.10 && vSp.z > 0.05 ) { vec2 f = vec2( abs( vSp.x ), vSp.y - 1.215 ); float w = fwidth( vSp.y ) + 0.004; c *= 1.0 - 0.62 * smoothstep( 0.011 + w, 0.006, length( ( f - vec2( 0.028, 0.012 ) ) * vec2( 0.62, 1.0 ) ) ) - 0.30 * smoothstep( 0.010 + w, 0.003, length( ( f - vec2( 0.0, -0.046 ) ) * vec2( 0.42, 1.0 ) ) ); }
 if ( s > 0.5 && s < 1.5 && fract( vS.y * 17.3 ) < 0.34 ) c = mix( c, vec3( 0.55 ), 0.7 * step( abs( vSp.y - 0.86 ), 0.045 ) );      // a stripe across the chest
 c *= 0.62 + 0.38 * smoothstep( 0.30, 0.95, vSp.y ); diffuseColor.rgb = c; }`).replace('#include <roughnessmap_fragment>', 'float roughnessFactor = vS.x < 0.5 ? 0.55 : 0.88;')
      .replace('#include <normal_fragment_begin>', '#include <normal_fragment_begin>\nif ( ! gl_FrontFacing ) { vec3 nn = normalize( vNormal ); if ( abs( dot( nn, normalize( vViewPosition ) ) ) < 0.4 ) normal = nn; else diffuseColor.rgb *= 0.4; }');
  };
  mat.customProgramCacheKey = () => 'spectators';
  const GEO = {}, geo = q => GEO[q] || (GEO[q] = build(q));
  // ---- Whoever is near enough to be looked at is a real person (PEOPLE, 49_people_cast.js), dressed in what has been made for the town already, in the same seat and the same colors. They sit, clap, cheer, get up for the wave and turn after the cars by the same numbers as the figures above
  const ALL = [], NEAR = [], SM = smooth01, fract = x => x - Math.floor(x), _p = new THREE.Matrix4(), _q = new THREE.Matrix4(), _d = new THREE.Vector3(); let troupe = null, cast = null, T = 0, turn = 0;
  function somebody(o) {
    if (!cast) { cast = { 0: [], 1: [], 2: [] }; for (const w of PEOPLE.extras(p => !/dress|midi|pleated|mini|workvest|longcoat|hat . hard|thing . [46]/.test(p))) { const p = w.parts.join('/'); cast[/hat/.test(p) ? 2 : w.f ? 1 : 0].push([w, C(w.skin).g]); } for (const k in cast) if (!cast[k].length) cast[k] = cast[0].concat(cast[1], cast[2]); }
    const kind = o.f % 4, g = C(o.skin).g, L = cast[kind].slice().sort((a, b) => Math.abs(a[1] - g) - Math.abs(b[1] - g)), w = L[Math.floor(o.seed * Math.min(L.length, 7) * 0.999)][0], hair = kind === 2 ? [0x1c1511, 0x4a3324, 0x9a9a98, 0x2d2018][Math.floor(o.fan * 3.99)] : o.hair;
    return { F: { v: new Float32Array(48), hip: new THREE.Matrix4(), c: { smile: 0.4 }, tall: 1 }, m: new THREE.Matrix4(), at: -1, w: PEOPLE.twin(w, null, Object.assign({ top: o.top, legs: o.leg, hair, beard: hair, tips: C(hair).multiplyScalar(1.22).convertLinearToSRGB().getHex() }, kind === 2 ? { trim: o.hair } : {})) };
  }
  function hold(o, t) {
    const n = o.who, F = n.F, v = F.v, sd = o.seed, way = Math.floor(o.f / 4), at = U.uWaveT.value * 21 - o.along, wave = SM(0, 5, at) * (1 - SM(8, 15, at)), on = o.fan > 0.86 ? 1 : 0, ex = fract(o.fan * 7.31) > 1 - U.uCheer.value * 0.55 ? 1 : 0, s = t * (0.8 + 0.5 * fract(sd * 5.1)) + sd * 40, up = Math.max(wave, on), clap = !ex && fract(sd * 13.7) < 0.4 * U.uCheer.value + 0.12;
    if (up < 1) AVATAR.MOVE.sit(F, 'bench', t, { seed: 3 + Math.floor(sd * 9000), high: 0.42 }); else { v.fill(0); F.hip.identity(); AVATAR.face.live(F, 0.033, t); }
    if (up > 0) { const k = 1 - up, E = F.hip.elements; for (let i = 0; i < 48; i++) if (i < 22 || i > 23 && i < 30 || i > 31) v[i] *= k; for (let i = 0; i < 16; i++) E[i] = E[i] * k + (i % 5 ? 0 : up); v[8] += 0.09 * up; v[10] += 0.09 * up; v[9] += 0.18 * up; v[11] += 0.18 * up; v[18] += 0.25 * up; v[19] += 0.25 * up; v[13] += 0.05 * Math.sin(s * 0.5) * up; }
    const h = Math.max(Math.min(1, wave * 1.3), ex); if (h > 0) for (const m of [0, 1]) { const a = 3 + m * 4, b = 8 + m * 2; v[a] = lerp(v[a], 2.55 + 0.30 * Math.sin(s * 6 + m * 2), h); v[b] = lerp(v[b], 0.28, h); v[b + 1] = lerp(v[b + 1], 0.45 + 0.2 * Math.sin(s * 5 + m), h); v[24 + m] = lerp(v[24 + m], 0.2, h); v[26 + m] *= 1 - h; v[28 + m] *= 1 - h; v[18 + m] = lerp(v[18 + m], fract(sd * 31.7) < 0.5 ? 0.92 : 0.10, h); }
    else if (clap) { const c = 0.5 + 0.5 * Math.sin(s * 13); for (const m of [0, 1]) { const a = 3 + m * 4, b = 8 + m * 2; v[a] = 0.62; v[b] = -0.02 + 0.10 * c; v[b + 1] = 1.72; v[24 + m] = 0.1; v[26 + m] = 0; v[28 + m] = 0.40 - 0.16 * c; v[18 + m] = 0.06; } }
    if (way < 2) v[14] = (way ? 1 : -1) * clamp(Math.atan2(U.uLook.value - o.along, 15), -1.15, 1.15) * (0.55 + 0.45 * fract(sd * 3.3)) + (fract(sd * 9.7) - 0.5) * 0.4; v[23] = 0.30 + 0.5 * Math.max(h, on);
    const y = o.y + 0.42 * (1 - up) + Math.max(wave * 0.8, ex * on) * Math.abs(Math.sin(s * 3.4)) * 0.05; n.m.copy(_p.makeTranslation(o.x + Math.sin(o.h) * 0.035 * (1 - up), y, o.z + Math.cos(o.h) * 0.035 * (1 - up))).multiply(_q.makeRotationY(o.h)).multiply(_q.makeScale(o.k, o.k, o.k));
  }
  function people(cam, dt) {
    const Q = POST.Q.level, most = PEOPLE.on ? [0, 0, 70, 110, 150][Q] : 0, f = Math.tan(cam.fov * D2R / 2) / 0.60, x = -cam.position.x, y = cam.position.y, z = cam.position.z; let R = 26 / f; NEAR.length = 0; T += dt; turn++;
    if (most) for (const b of ALL) if (Math.hypot(b.x - x, b.y - y, b.z - z) - b.R < R) for (const o of b.list) { const d = o.d = Math.hypot(o.x - x, o.y - y, o.z - z); if (d < R) NEAR.push(o); }
    if (NEAR.length > most) { NEAR.sort((a, b) => a.d - b.d); R = NEAR[most].d; NEAR.length = most; } U.uNear.value.set(x, y, z, most ? R : -1); if (!NEAR.length && !troupe) return;
    if (!troupe) troupe = new PDRAW.Draw(ALL[0].parent, { cast: false, max: 160 }); cam.getWorldDirection(_d); troupe.begin();
    for (let i = 0; i < NEAR.length; i++) { const o = NEAR[i]; if (o.d > 3 && (x - o.x) * _d.x + (o.y - y) * _d.y + (o.z - z) * _d.z < o.d * 0.25) continue; const n = o.who || (o.who = somebody(o)); if (n.at < 0 || turn - n.at > 1) { hold(o, T); n.at = turn; }      // (every other picture: there are many of them)
      const q = o.d * f < 11 ? 1 : 2, r = troupe.row(n.m.elements, n.F.v, n.w, n.F.hip); for (const L of n.w.lots) troupe.put(L, q, r); }
    troupe.end();
  }
  // one part of the stand: a mesh for each of four distances, of which one is shown
  function block(list, parent) {
    const N = list.length, M = new THREE.InstancedBufferAttribute(new Float32Array(N * 16), 16), iC = new THREE.InstancedBufferAttribute(new Float32Array(N * 4), 4), iD = new THREE.InstancedBufferAttribute(new Float32Array(N * 4), 4), box = new THREE.Box3(), v = new THREE.Vector3();
    list.forEach((o, i) => { mtx(o.x, o.y, o.z, o.h, o.k, o.k, o.k).toArray(M.array, i * 16); iC.array.set([o.top, o.leg, o.skin, o.hair], i * 4); iD.array.set([o.seed, o.fan, o.f, o.along], i * 4); box.expandByPoint(v.set(o.x, o.y, o.z)); }); box.expandByScalar(1.2); const sp = box.getBoundingSphere(new THREE.Sphere());
    const lod = [2, 1, 0, -1].map(q => { const g = new THREE.BufferGeometry(), b = geo(q); for (const k in b.attributes) g.setAttribute(k, b.attributes[k]); g.setIndex(b.index); g.setAttribute('iC', iC); g.setAttribute('iD', iD); g.boundingSphere = sp; g.boundingBox = box; const m = new THREE.InstancedMesh(g, mat, N); m.instanceMatrix = M; m.receiveShadow = true; m.visible = false; parent.add(m); return m; });
    const b = { lod, list, parent, x: sp.center.x, y: sp.center.y, z: sp.center.z, r: (box.max.x - box.min.x) / 2, R: sp.radius }; ALL.push(b); return b;
  }
  const show = (blocks, cam) => { const f = Math.tan(cam.fov * D2R / 2) / 0.60, K = [0.35, 0.5, 0.7, 0.9, 1][POST.Q.level]; for (const b of blocks) { const d = Math.max(0, Math.hypot(-b.x - cam.position.x, b.y - cam.position.y, b.z - cam.position.z) - b.r * 0.6) * f / K, q = d < 20 ? 0 : d < 44 ? 1 : d < 88 ? 2 : 3; b.lod.forEach((m, k) => { m.visible = k === q; }); } };
  return { block, show, people, near: NEAR, geo, mat, U };
})();

// ----------------------------------------------------------------------------- flags that move in the wind: list of [x, y (its upper corner at the pole), z, heading, width, height, color]
function flagMesh(list, parent) {
  const g = new THREE.PlaneGeometry(1, 1, 9, 4).translate(0.5, -0.5, 0), m = std({ color: 0xffffff, roughness: 0.85, side: THREE.DoubleSide }), im = new THREE.InstancedMesh(g, m, list.length);
  m.onBeforeCompile = sh => { withGU(sh); sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nuniform float uTime; varying vec2 vFl;').replace('#include <beginnormal_vertex>', 'vec3 objectNormal = vec3( normal ); float fs = instanceMatrix[3][0] * 0.7 + instanceMatrix[3][2] * 0.9, fa = position.x * 7.0 - uTime * 6.5 + fs, fw = position.x * ( 0.16 + 0.05 * sin( uTime * 0.7 + fs ) ); objectNormal = normalize( vec3( - fw * 7.0 * cos( fa ), 0.12 * sin( fa * 0.7 ), 1.0 ) ); vFl = position.xy;').replace('#include <begin_vertex>', 'vec3 transformed = position; transformed.z += fw * sin( fa + position.y * 1.4 ); transformed.y -= position.x * position.x * 0.10; transformed.x *= 0.96;');
    sh.fragmentShader = '#define LEAF_LIGHT 0.7\n#define THRU_TINT vec3( 1.0 )\n' + sh.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec2 vFl;').replace('#include <color_fragment>', '#include <color_fragment>\n{ float a = abs( vFl.y + 0.5 ); diffuseColor.rgb = mix( diffuseColor.rgb, vec3( 0.80 ), smoothstep( 0.105, 0.095, a ) * step( 0.0, vFl.x ) ); }'); };
  m.customProgramCacheKey = () => 'flags'; list.forEach((f, i) => { im.setMatrixAt(i, mtx(f[0], f[1], f[2], f[3], f[4], f[5], f[4])); im.setColorAt(i, C(f[6])); }); im.frustumCulled = false; im.castShadow = false; im.receiveShadow = true; parent.add(im); return im;
}

function circuitStands(K) {
  const { root, at, SH, DK, S, D, V, E, LG, glow, mode, tmp, sheet, board } = K, uv = sheet.uv, r = mulberry(5152), flags = [];
  const frame = s0 => { at(s0, 0, tmp); const { x, z, h } = tmp, f = [Math.sin(h), Math.cos(h)], e = [Math.cos(h), -Math.sin(h)]; return { h, P: (a, d, y) => [x + f[0] * a + e[0] * d, y, z + f[1] * a + e[1] * d] }; };      // a: along the road from s0, d: to the right of it
  const white = col(0xe6e8ea), pale = col(0xc9cdd2), conc = col(0xb9bcbf), dark = col(0x262a31), graph = col(0x3a3f48), glassC = col(0x9fc3cf), pinkP = col(0xe02a80), tint = (c, k) => c.clone().multiplyScalar(k);
  const face = (b, q, a0, a1, d0, d1, y0, y1, c) => b.quad(q(a0, d0, y0), q(a1, d1, y0), q(a1, d1, y1), q(a0, d0, y1), c);

  // ============================================================================= the grandstand, on the left
  const GS = frame(20), g = (a, u, y) => GS.P(a, -u, y), HL = 90, U0 = 14.5, TD = 0.86, RS = 0.43, Y0 = 1.45, NR = 13, SEC = 15, AIS = 0.62, hs = GS.h + Math.PI / 2;      // u: how far from the middle of the road; hs: the way the seats face
  const rowU = k => U0 + k * TD, rowY = k => Y0 + k * RS, UB = rowU(NR), YB = rowY(NR);
  {
    const bx = (b, a0, a1, u0, u1, y0, y1, c) => { const p = g((a0 + a1) / 2, (u0 + u1) / 2, (y0 + y1) / 2); b.box(p[0], p[1], p[2], u1 - u0, y1 - y0, a1 - a0, GS.h, c); };
    S.as('conc', 0.85); for (let k = 0; k < NR; k++) { const o = 1 - 0.028 * k; for (let a = -HL; a < HL; a += 30) { face(S, g, a, a + 30, rowU(k), rowU(k), k ? rowY(k - 1) : 0, rowY(k), tint(conc, 0.62 * o)); S.quad(g(a, rowU(k), rowY(k)), g(a + 30, rowU(k), rowY(k)), g(a + 30, rowU(k + 1), rowY(k)), g(a, rowU(k + 1), rowY(k)), tint(conc, 0.70 * o)); } }
    for (const e of [-HL, HL]) { for (let k = 0; k < NR; k++) S.quad(g(e, rowU(k), 0), g(e, rowU(k + 1), 0), g(e, rowU(k + 1), rowY(k)), g(e, rowU(k), rowY(k)), conc); V.as('glass'); V.quad(g(e, U0, Y0 + 0.2), g(e, UB, YB + 0.2), g(e, UB, YB + 1.25), g(e, U0, Y0 + 1.25), glassC); S.as('steel').pipe([g(e, U0, Y0 + 1.27), g(e, UB, YB + 1.27)], 0.035, pale, 6); S.as('conc', 0.85); }
    // the walkway in front with its parapet: boards on its face, a line of light along the top
    bx(S, -HL, HL, 12.75, U0, 0.75, 1.0, tint(conc, 0.8)); S.as('paint', 0.5); bx(S, -HL, HL, 12.62, 12.78, 0, 1.96, dark); mode(1); E.ax = 20; E.quad(g(-HL, 12.60, 1.90), g(HL, 12.60, 1.90), g(HL, 12.60, 1.98), g(-HL, 12.60, 1.98), neon('pink', 1.15)); mode(0); E.ax = 0; glow.line(0, 60, -12.6, 1.94, NEON.pink, 0.12, 5);
    for (let k = 0; k < 40; k++) { const p = g(-HL + 2.25 + k * 4.5, 12.60, 0.98), n = [0, 1, 2, 3][(k * 7 + (k >> 2)) % 4]; LG.sign(p[0], p[1], p[2], hs / D2R, 4.44, 0.86, uv((n % 2) * 512, 128 + (n >> 1) * 102, 512, 102), 0.02); }
    // stairs between the blocks, a yellow edge on every other step; a rail down the middle
    const yel = col(0xd9a514); for (let j = 0; j <= 12; j++) { const a = clamp(-HL + j * SEC, -HL + AIS, HL - AIS); S.as('conc', 0.8); for (let k = 1; k < NR; k++) { bx(S, a - AIS, a + AIS, rowU(k) - 0.43, rowU(k), rowY(k - 1), rowY(k - 1) + RS / 2, tint(conc, 0.85)); S.quad(g(a - AIS, rowU(k), rowY(k) + 0.004), g(a + AIS, rowU(k), rowY(k) + 0.004), g(a + AIS, rowU(k) + 0.05, rowY(k) + 0.004), g(a - AIS, rowU(k) + 0.05, rowY(k) + 0.004), yel); } S.as('steel', 0.4); for (const [k0, k1] of [[1, 5], [6, 12]]) { S.pipe([g(a, rowU(k0), rowY(k0)), g(a, rowU(k0), rowY(k0) + 0.92), g(a, rowU(k1), rowY(k1) + 0.92), g(a, rowU(k1), rowY(k1))], 0.026, pale, 5); } }
  }
  // ---- seats and who is in them
  {
    const seatC = [0xe8327f, 0xf0f1f2, 0x4a505b], empt = [], blocks = [], skins = [0xf1c9a5, 0xd9a47a, 0xb07c52, 0x7a5236, 0xe8b891, 0x5c3d28], togs = [0xe9e6de, 0x2b3038, 0xa8232b, 0x2a4b7c, 0xe8c84a, 0x3e7d4a, 0xff5fa8, 0xf2f2f0, 0x6a4a8c, 0xd0763a, 0x86b8de, 0x1c1e22, 0xff3d95, 0x35c6e0, 0xf6f6f4, 0xc9b79a], legs = [0x2a3346, 0x3a4250, 0x1f2126, 0x6d6250, 0x4b5a72, 0x8a8478], hairs = [0x1c1511, 0x2d2018, 0x4a3324, 0x6e4c2e, 0xa57b45, 0x9a9a98, 0x15120f, 0x7a3b22];
    const pick = L => L[Math.floor(r() * L.length)]; D.as('gloss', 0.45);
    for (let j = 0; j < 12; j++) {
      const list = [], a0 = -HL + j * SEC + AIS + 0.06, n = Math.floor((SEC - 2 * AIS - 0.12) / 0.505);
      for (let k = 0; k < NR; k++) {
        const c = col(seatC[(j + (k > 8 ? 1 : 0)) % 3]), p = g(a0 + n * 0.505 / 2, rowU(k) + 0.62, rowY(k) + 0.36); D.box(p[0], p[1], p[2], 0.10, 0.08, n * 0.505, GS.h, tint(graph, 0.8)); D.quad(g(a0, rowU(k) + 0.71, rowY(k) + 0.40), g(a0 + n * 0.505, rowU(k) + 0.71, rowY(k) + 0.40), g(a0 + n * 0.505, rowU(k) + 0.78, rowY(k) + 0.80), g(a0, rowU(k) + 0.78, rowY(k) + 0.80), tint(c, 0.8));
        for (let i = 0; i < n; i++) {
          const a = a0 + (i + 0.5) * 0.505; if (r() > 0.68 - 0.10 * Math.abs(j - 5.5) / 5.5) { const q = g(a, rowU(k) + 0.60, rowY(k)); empt.push({ m: mtx(q[0], q[1], q[2], hs), x: q[0], z: q[2], c }); continue; }
          const q = g(a + (r() - 0.5) * 0.06, rowU(k) + 0.56, rowY(k)), f = r() < 0.46 ? 1 : r() < 0.42 ? 2 : 0; list.push({ x: q[0], y: q[1], z: q[2], h: hs + (r() - 0.5) * 0.36, k: 0.93 + r() * 0.13, top: r() < 0.16 ? 0xff4d9b : pick(togs), leg: pick(legs), skin: pick(skins), hair: f === 2 ? pick([0xff4d9b, 0xf2f2f0, 0x1c1e22, 0x1f6fb0]) : pick(hairs), seed: r(), fan: r(), f, along: a });
          if (r() < 0.012) flags.push([q[0], q[1] + 2.1 + r() * 0.5, q[2], GS.h + (r() - 0.5), 0.85, 0.55, pick([0xff2f8b, 0x14b8d8, 0xf4f4f2, 0xffd34d])]);
        }
      }
      blocks.push(SPECT.block(list, root));
    }
    // an empty seat: tipped up
    const sb = new PB('gloss'), w = C(0xffffff); sb.rbox(0, 0.62, -0.13, 0.44, 0.40, 0.045, 0, w, 0.02, -0.16); sb.rbox(0, 0.555, -0.045, 0.42, 0.32, 0.05, 0, w, 0.02, -0.42); sb.box(0, 0.30, -0.10, 0.05, 0.30, 0.05, 0, C(0x4a4e55)); const sm = new THREE.InstancedMesh(sb.geom(), K.solid, empt.length); sm.castShadow = false; sm.receiveShadow = true; root.add(sm); K.RSQ.add([sm], empt, sm, 95);
    K.stand = blocks; K.ticks.push((cam, look, dt) => { SPECT.U.uLook.value = look; SPECT.show(blocks, cam); SPECT.people(cam, dt); });
  }
  // ---- behind the last row: boxes with a glass front; the back of the stand
  const W = new FACADE.Walls(60), kd = FACADE.names, wt = C(0xd9dce0); K.walls = W;
  {
    const p2 = (a, u) => { const q = g(a, u, 0); return [q[0], q[2]]; }; for (let a = -HL + 3; a < HL - 3; a += 4) W.quad(p2(a, UB + 2.2), p2(a + 4, UB + 2.2), YB + 0.05, YB + 3.35, kd.og_glass, wt);
    S.as('conc', 0.8); const bx = (a0, a1, u0, u1, y0, y1, c) => { const p = g((a0 + a1) / 2, (u0 + u1) / 2, (y0 + y1) / 2); S.box(p[0], p[1], p[2], u1 - u0, y1 - y0, a1 - a0, GS.h, c); }; bx(-HL, HL, UB, UB + 5.2, YB - 0.35, YB, tint(conc, 0.75)); S.as('paint', 0.45); bx(-HL + 2.9, HL - 2.9, UB + 2.0, UB + 5.2, YB + 3.35, YB + 3.75, white); for (const e of [-1, 1]) bx(e * (HL - 2.8) - 0.12, e * (HL - 2.8) + 0.12, UB + 2.1, UB + 5.2, YB, YB + 3.4, white);
    mode(0); E.quad(g(-HL + 3, UB + 1.98, YB + 3.42), g(HL - 3, UB + 1.98, YB + 3.42), g(HL - 3, UB + 1.98, YB + 3.50), g(-HL + 3, UB + 1.98, YB + 3.50), neon('warm', 0.95)); S.as('ribs', 0.5); for (let a = -HL; a < HL; a += 15) face(S, g, a, a + 15, UB + 5.2, UB + 5.2, 0.9, YB + 3.7, a % 30 ? graph : tint(graph, 1.25)); V.as('bars'); V.quad(g(-HL, UB + 0.06, YB), g(HL, UB + 0.06, YB), g(HL, UB + 0.06, YB + 1.0), g(-HL, UB + 0.06, YB + 1.0), pale);
  }
  // ---- the roof: hung from masts at the back over the whole stand, a pale skin over steel ribs, light under it
  {
    const UM = UB + 4.6, st = col(0xdfe2e6), top = [[UM + 1.6, 13.55], [UM - 2.6, 13.85], [UM - 8, 13.70], [UM - 14, 13.10], [12.0, 12.62]], bot = [[11.9, 12.40], [UM - 14, 12.70], [UM - 8, 13.28], [UM - 2.6, 13.42], [UM + 1.6, 13.2]], skin = col(0xeceae4), under = col(0xd8d5cf);
    for (let a = -HL - 2; a < HL + 2; a += 7.6667) for (const [L, c, k] of [[top, skin, 'paint'], [bot, under, 'cloth']]) { S.as(k, 0.55); const b = Math.min(a + 7.6667, HL + 2); S.sheet([L.map(q => g(a, q[0], q[1])), L.map(q => g(b, q[0], q[1]))], c, i => g(i ? b : a, 21, L === top ? 11 : 15.5)); }
    for (const e of [-HL - 2, HL + 2]) { const n = 5; S.as('paint', 0.5); for (let k = 0; k + 1 < n; k++) S.quad(g(e, top[k][0], top[k][1]), g(e, top[k + 1][0], top[k + 1][1]), g(e, bot[n - 2 - k][0], bot[n - 2 - k][1]), g(e, bot[n - 1 - k][0], bot[n - 1 - k][1]), skin); }
    S.as('paint', 0.35); { const P = [[12.0, 12.62], [11.72, 12.58], [11.66, 12.46], [11.9, 12.40]]; S.sheet([P.map(q => g(-HL - 2, q[0], q[1])), P.map(q => g(HL + 2, q[0], q[1]))], skin, i => g(i ? HL + 2 : -HL - 2, 12.4, 12.5)); } mode(1); E.ax = 90; E.quad(g(-HL - 2, 11.64, 12.47), g(HL + 2, 11.64, 12.47), g(HL + 2, 11.66, 12.58), g(-HL - 2, 11.66, 12.58), neon('pink', 1.25)); E.ax = 0; mode(0);
    for (let j = 0; j <= 12; j++) {
      const a = -HL + j * SEC, rib = bot.map((q, k) => [q[0], q[1] - [0.10, 0.34, 0.62, 0.80, 0.70][k]]); S.as('pmetal', 0.4); for (const e of [-0.09, 0.09]) for (let k = 0; k < 4; k++) S.quad(g(a + e, bot[k][0], bot[k][1]), g(a + e, bot[k + 1][0], bot[k + 1][1]), g(a + e, rib[k + 1][0], rib[k + 1][1]), g(a + e, rib[k][0], rib[k][1]), st); for (let k = 0; k < 4; k++) S.quad(g(a - 0.17, rib[k][0], rib[k][1]), g(a + 0.17, rib[k][0], rib[k][1]), g(a + 0.17, rib[k + 1][0], rib[k + 1][1]), g(a - 0.17, rib[k + 1][0], rib[k + 1][1]), st);
      S.pipe([g(a, UM, 0), g(a, UM, 13.2), g(a, UM + 0.35, 19.6)], [0.30, 0.27, 0.10], st, 9); S.pipe([g(a, UM, 8.2), g(a, UM - 5.4, 12.85)], 0.13, st, 7); for (const [u, y] of [[UM - 7.5, 13.72], [UM - 13.4, 13.2]]) S.pipe([g(a, UM + 0.33, 19.2), g(a, u, y)], 0.045, st, 5); S.pipe([g(a, UM + 0.33, 19.2), g(a, UM + 4.2, 0.2)], 0.05, st, 5); S.as('conc').rbox(...g(a, UM + 4.2, 0.25), 1.0, 0.5, 1.0, GS.h, conc, 0.05);
      E.as('paint', 2 / 255); E.ax = j * 40 & 255; E.add(G.sph, mtx(...g(a, UM + 0.36, 19.75), 0, 0.12, 0.12, 0.12), neon('red', 1.6)); E.ax = 0; mode(0); if (j % 2 === 0) flags.push([...g(a, UM + 0.35, 19.4), GS.h + Math.PI, 2.6, 1.6, [0xff2f8b, 0x14b8d8, 0xf4f4f2][(j / 2) % 3]]);
      if (j < 12) for (const [u, y, c, k] of [[14.2, 12.55, 'white', 1.35], [18.6, 13.02, 'warm', 0.9], [23.2, 13.32, 'warm', 0.8]]) for (const o of [3.75, 11.25]) { S.as('matte').box(...g(a + o, u, y), 0.42, 0.12, 2.3, GS.h, dark); E.quad(g(a + o - 1.05, u - 0.15, y - 0.068), g(a + o + 1.05, u - 0.15, y - 0.068), g(a + o + 1.05, u + 0.15, y - 0.068), g(a + o - 1.05, u + 0.15, y - 0.068), neon(c, k)); }
      if (j < 12) { const p = g(a + 7.5, 20, 0); glow.spot(p[0], p[2], 9.5, 13, GS.h / D2R + 90, NEON.warm, 0.40); const q = g(a + 7.5, 3, 0); glow.spot(q[0], q[2], 12, 15, GS.h / D2R + 90, NEON.white, 0.26); }
    }
    for (const u of [16.3, 20.8, 25.4]) S.as('pmetal', 0.4).pipe([g(-HL - 1.5, u, 12.55 + (u - 12) * 0.055), g(HL + 1.5, u, 12.55 + (u - 12) * 0.055)], 0.055, st, 6);
    for (let j = 1; j < 12; j += 2) { const p = g(-HL + j * SEC + 7.5, 13.0, 11.6); S.as('matte'); for (let k = 0; k < 4; k++) S.rbox(p[0], p[1] - k * 0.34, p[2] - 0.05 * k, 0.9, 0.30, 0.5, hs, dark, 0.04, 0.12 * k); }      // loudspeakers hung at the front edge
  }

  // ============================================================================= the pits, on the right
  const Pt = frame(10), p = Pt.P, PL = 85, D0 = 18.4, DB = 9.6, BAY = 2 * PL / 14, hp = Pt.h - Math.PI / 2;      // d: how far right of the middle of the road; hp: the way the garages look
  const crowd = new Crowd(root), folk = [], person = (x, y, z, h, look, seed, wave) => { const o = crowd.add(), fit = MAN.dress(look, seed); MAN.wear(o.v, look, fit, seed); o.on = true; o.y = y; folk.push({ o, x, y, z, h, seed, fit, wave }); };
  const teams = [[0xe02a80, 'PATIL'], [0xc8102e, 'AARYAN'], [0x1c3fae, 'TRISTAN'], [0xf2c21a, 'NEIL'], [0x8ccf2f, 'ANANYA'], [0xf3f3ee, 'NIKKI']], tc = k => teams[k % 6][0];
  // names over the garages
  const pit = (() => { const c = mkCanvas(1024, 512), x = c.getContext('2d'); x.textAlign = 'center'; x.textBaseline = 'middle'; teams.forEach(([h, n], k) => { const X = (k % 2) * 512, Y = (k >> 1) * 96, css = '#' + h.toString(16).padStart(6, '0'), lt = h === 0xf3f3ee || h === 0xf2c21a || h === 0x8ccf2f; x.fillStyle = css; x.fillRect(X, Y, 512, 96); x.fillStyle = 'rgba(0,0,0,.18)'; x.beginPath(); x.moveTo(X + 360, Y); x.lineTo(X + 512, Y); x.lineTo(X + 512, Y + 96); x.lineTo(X + 310, Y + 96); x.fill(); x.fillStyle = lt ? '#14161a' : '#fff'; x.font = '900 66px Overpass, "Helvetica Neue", Arial, sans-serif'; x.fillText(n, X + 200, Y + 53, 330); x.fillText([6, 7, 12, 23, 34, 51][k], X + 440, Y + 53, 110); });
    x.fillStyle = '#05070b'; x.fillRect(0, 288, 1024, 224); for (let k = 0; k < 4; k++) { const X = k * 256, q = mulberry(k + 3); x.strokeStyle = ['#ff3d95', '#35e6ff', '#ffd34d', '#7dff9a'][k]; x.lineWidth = 3; x.beginPath(); for (let i = 0; i <= 30; i++) x.lineTo(X + 14 + i * 7.6, 400 - q() * 34 - 26 * Math.sin(i * 0.4 + k)); x.stroke(); x.fillStyle = 'rgba(255,255,255,.75)'; for (let i = 0; i < 6; i++) { x.fillRect(X + 14, 300 + i * 10, 40 + q() * 60, 4); x.fillRect(X + 150, 440 + i * 10, 30 + q() * 60, 4); } x.fillStyle = x.strokeStyle; for (let i = 0; i < 8; i++) x.fillRect(X + 16 + i * 14, 500 - q() * 52, 9, 60); x.fillStyle = '#05070b'; x.fillRect(X, 503, 256, 9); } return texFrom(c, { aniso: 8 }); })();
  const PQ = new QB(), pu = (x, y, w, h) => [x / 1024, 1 - (y + h) / 512, (x + w) / 1024, 1 - y / 512], pm = std({ map: pit, emissiveMap: pit, emissive: 0xffffff, emissiveIntensity: 0.7, roughness: 0.4, side: THREE.DoubleSide }), fh = hp / D2R; K.nights.push(t => { pm.emissiveIntensity = t.night >= 1 ? 0.55 : t.night > 0 ? 0.62 : 0.35; });
  const bx = (a0, a1, d0, d1, y0, y1, c, b = S) => { const q = p((a0 + a1) / 2, (d0 + d1) / 2, (y0 + y1) / 2); b.box(q[0], q[1], q[2], d1 - d0, y1 - y0, a1 - a0, Pt.h, c); };
  {
    // the lane: its own asphalt, a wide painted line by the garages, boxes for each car
    const lane = new QB(), pt = [], L0 = -150, L1 = 118; for (let a = L0; a < L1; a += 10) { const q = [p(a, DK, 0.03), p(a, D0 + 0.1, 0.03), p(a + 10, D0 + 0.1, 0.03), p(a + 10, DK, 0.03)]; lane.quadUp(q[0], q[1], q[2], q[3], [0, 0, 1, 1]); const n = lane.u.length; for (let k = 0; k < 4; k++) { lane.u[n - 8 + k * 2] = lane.p[(n / 2 - 4 + k) * 3] / 5; lane.u[n - 7 + k * 2] = lane.p[(n / 2 - 4 + k) * 3 + 2] / 5; } }
    lane.mesh(surfMat('asphalt', { color: 0x8d9097, far: 0.4, wet: 0.7, side: THREE.DoubleSide, polygonOffset: true, polygonOffsetFactor: -1, polygonOffsetUnits: -1 }), { parent: root });
    const line = (a0, a1, d0, d1, c, y = 0.045) => S.quad(p(a0, d0, y), p(a0, d1, y), p(a1, d1, y), p(a1, d0, y), c), wl = col(0xd9dadb); S.as('paint', 0.6); line(-PL - 40, PL + 20, 13.55, 13.70, wl); line(-PL - 40, PL + 20, DK + 0.5, DK + 0.62, wl);
    for (let j = 0; j < 14; j++) { const a = -PL + (j + 0.5) * BAY, c = col(tc(j)); for (const [a0, a1, d0, d1] of [[a - 3.1, a + 3.1, 14.0, 14.12], [a - 3.1, a - 2.98, 14.0, 17.4], [a + 2.98, a + 3.1, 14.0, 17.4]]) line(a0, a1, d0, d1, wl, 0.046); line(a - 2.9, a + 2.9, 16.9, 17.35, c, 0.047); for (const e of [-1.5, 1.5]) line(a + e - 0.32, a + e + 0.32, 14.5, 16.4, col(0x2a2d32), 0.0465); }
  }
  // ---- fourteen garages, open to the lane, each with its team's things in it
  for (let j = 0; j < 14; j++) {
    const a0 = -PL + j * BAY, a1 = a0 + BAY, a = (a0 + a1) / 2, w = 5.25, c = col(tc(j)), D1 = D0 + DB, wallC = col(0xeceded), flo = col(0xa9adb2);
    D.as('gloss', 0.28); D.quad(p(a0, D0, 0.06), p(a0, D1, 0.06), p(a1, D1, 0.06), p(a1, D0, 0.06), flo); D.quad(p(a - 1.5, D0, 0.064), p(a - 1.5, D1, 0.064), p(a - 1.2, D1, 0.064), p(a - 1.2, D0, 0.064), c); D.quad(p(a + 1.2, D0, 0.064), p(a + 1.2, D1, 0.064), p(a + 1.5, D1, 0.064), p(a + 1.5, D0, 0.064), c);
    D.as('paint', 0.5); D.quad(p(a0 + 0.12, D0, 0), p(a0 + 0.12, D1, 0), p(a0 + 0.12, D1, 4.3), p(a0 + 0.12, D0, 4.3), tint(wallC, 0.82)); D.quad(p(a1 - 0.12, D0, 0), p(a1 - 0.12, D1, 0), p(a1 - 0.12, D1, 4.3), p(a1 - 0.12, D0, 4.3), tint(wallC, 0.82)); D.quad(p(a0, D1, 0), p(a1, D1, 0), p(a1, D1, 4.3), p(a0, D1, 4.3), tint(wallC, 0.75)); D.quad(p(a0, D0, 4.3), p(a1, D0, 4.3), p(a1, D1, 4.3), p(a0, D1, 4.3), col(0x3a3e45));
    D.quad(p(a - 4.2, D1 - 0.03, 1.2), p(a + 4.2, D1 - 0.03, 1.2), p(a + 4.2, D1 - 0.03, 3.6), p(a - 4.2, D1 - 0.03, 3.6), c); { const q = p(a, D1 - 0.05, 1.75), k = j % 6; PQ.sign(q[0], q[1], q[2], fh, 7.6, 1.42, pu((k % 2) * 512, (k >> 1) * 96, 512, 96), 0.02); }
    for (const [s, e] of [[a0 + 0.13, 1], [a1 - 0.13, -1]]) {      // side walls: darker below, a stripe, a board; lockers along one of them
      const Q = (o, d0, d1, y0, y1, k) => D.quad(p(s + e * o, d0, y0), p(s + e * o, d1, y0), p(s + e * o, d1, y1), p(s + e * o, d0, y1), k); D.as('paint', 0.45); Q(0.004, D0 + 0.3, D1, 0, 1.12, col(0x4a4f58)); Q(0.006, D0 + 0.3, D1, 1.12, 1.30, c); { const q = p(s + e * 0.02, D0 + 4.6, 2.05), n = (j * 2 + (e > 0 ? 0 : 1)) % 4; LG.sign(q[0], q[1], q[2], Pt.h / D2R + (e > 0 ? 0 : 180), 5.4, 1.08, uv((n % 2) * 512, 128 + (n >> 1) * 102, 512, 102), 0.03); }
      if ((j & 1) === (e > 0 ? 1 : 0)) for (let k = 0; k < 4; k++) { const q = p(s + e * 0.34, D0 + 4.2 + k * 1.02, 1.0); D.as('pmetal', 0.4).rbox(q[0], q[1], q[2], 0.98, 1.95, 0.6, Pt.h, k % 2 ? col(0x5a606a) : col(0x6a717c), 0.02); D.as('gloss', 0.3); Q(0.645, D0 + 3.74 + k * 1.02, D0 + 4.66 + k * 1.02, 1.55, 1.72, c); }
    }
    mode(0); for (const [x0, x1, y0, y1] of [[-4.2, 4.2, 1.6, 1.72], [-4.2, 4.2, 6.6, 6.72], [-4.2, -4.08, 1.6, 6.72], [4.08, 4.2, 1.6, 6.72], [-1.5, -1.38, 1.6, 6.72], [1.38, 1.5, 1.6, 6.72]]) E.quad(p(a + x0, D0 + y0, 4.26), p(a + x1, D0 + y0, 4.26), p(a + x1, D0 + y1, 4.26), p(a + x0, D0 + y1, 4.26), neon('white', 1.35));      // tubes on the ceiling
    { const q = p(a, D0 + 1.0, 0); glow.spot(q[0], q[2], 7, 8.5, Pt.h / D2R + 90, NEON.white, 1.7); }
    // the frame of the opening, a header with the team's name, the arm that hangs over the car
    D.as('pmetal', 0.35); for (const e of [-1, 1]) bx(a + e * w - (e < 0 ? 0.82 : 0), a + e * w + (e > 0 ? 0.82 : 0), D0 - 0.10, D0 + 0.30, 0, 4.95, dark); bx(a0, a1, D0 - 0.10, D0 + 0.30, 3.95, 4.95, dark); for (const e of [-1, 1]) E.quad(p(a + e * (w + 0.06), D0 - 0.12, 0.2), p(a + e * (w + 0.14), D0 - 0.12, 0.2), p(a + e * (w + 0.14), D0 - 0.12, 3.9), p(a + e * (w + 0.06), D0 - 0.12, 3.9), new THREE.Color(c.r, c.g, c.b).multiplyScalar(1.1)); { const q = p(a, D0 - 0.12, 4.03), k = j % 6; PQ.sign(q[0], q[1], q[2], fh, 4.6, 0.86, pu((k % 2) * 512, (k >> 1) * 96, 512, 96), 0.02); }
    D.as('pmetal', 0.4); D.pipe([p(a + 3.9, D0 - 0.1, 4.55), p(a + 3.9, D0 - 3.9, 4.55)], 0.09, white, 7); D.pipe([p(a + 3.9, D0 - 0.1, 4.95), p(a + 3.9, D0 - 2.6, 4.58)], 0.03, white, 5); D.as('rubber'); for (const d of [1.6, 3.6]) D.pipe([p(a + 3.9, D0 - d, 4.5), p(a + 3.8, D0 - d, 2.9), p(a + 3.6, D0 - d - 0.1, 2.3)], 0.025, col(0x15171a), 5); D.as('paint'); D.rbox(...p(a + 3.9, D0 - 3.95, 4.32), 0.34, 0.5, 0.62, Pt.h, c, 0.04);
    // benches, tool chests, tires on racks
    D.as('gloss', 0.35); for (const [x, d] of [[-3.9, 8.7], [-2.7, 8.7], [3.9, 8.7]]) { D.rbox(...p(a + x, D0 + d, 0.60), 0.62, 0.96, 1.1, Pt.h, c, 0.03); D.as('pmetal'); for (let k = 0; k < 5; k++) D.box(...p(a + x, D0 + d - 0.325, 0.25 + k * 0.17), 0.012, 0.014, 0.92, Pt.h, dark); D.as('gloss', 0.35); } D.as('wood').box(...p(a + 2.4, D0 + 8.8, 0.95), 0.7, 0.07, 2.0, Pt.h, col(0xb98a52)); D.as('pmetal'); for (const e of [-0.9, 0.9]) D.box(...p(a + 2.4 + e, D0 + 8.8, 0.47), 0.6, 0.9, 0.06, Pt.h, dark);
    for (let k = 0; k < 3; k++) for (let i = 0; i < 4; i++) { const e = j & 1 ? 1 : -1, q = p(a + e * (w - 0.55), D0 + 1.6 + k * 0.78, 0.18 + i * 0.27); D.as('rubber').add(TYRE, mtx(q[0], q[1], q[2], 0, 1, 1, 1), col(0x1b1d20)); D.as('paint').add(G.cyl6, mtx(q[0], q[1], q[2], 0, 0.19, 0.20, 0.19), k === 1 ? c : col(0xbfc3c8)); }
    for (let k = 0; k < 3; k++) { const q = p(a - 0.9 + k * 0.62, D1 - 1.5, 1.35); D.as('matte').rbox(q[0], q[1], q[2], 0.58, 0.36, 0.05, hp, dark, 0.02); PQ.sign(q[0], q[1] - 0.15, q[2], fh, 0.52, 0.30, pu(((k + j) % 4) * 256, 288, 256, 224), 0.03); } D.as('pmetal').box(...p(a - 0.28, D1 - 1.45, 1.05), 0.5, 0.06, 2.1, Pt.h, dark); D.box(...p(a - 0.28, D1 - 1.35, 0.52), 0.12, 1.0, 1.7, Pt.h, dark);
    // a car in most of them, nose to the lane; people at work
    if (j % 3 !== 2) { const q = p(a, D0 + 4.4, 0.07); K.fleet.add({ type: ['sedan', 'coupe', 'hatch', 'sports', 'sedan', 'suv'][j % 6] in CAR_SPEC ? ['sedan', 'coupe', 'hatch', 'sports', 'sedan', 'suv'][j % 6] : 'sedan', color: tc(j), m: mtx(q[0], q[1], q[2], hp), empty: true }); }
    const look = [tc(j), 0x23262c, [0xf1c9a5, 0xb07c52, 0xd9a47a, 0x7a5236][j % 4], [0x1c1511, 0x4a3324, 0x2d2018][j % 3], 0x15171a, tc(j)]; for (let k = 0; k < (j % 2 ? 2 : 3); k++) { const u = r(), v = r(), q = p(a - 3.4 + 6.8 * u, k === 0 ? D0 - 0.9 - v * 1.6 : D0 + 1.4 + v * 5.6, k === 0 ? 0.04 : 0.06); person(q[0], q[1], q[2], k === 0 ? hp + (v - 0.5) * 1.2 : hp + r() * 6.28, look, 700 + j * 5 + k, false); }
  }
  // ---- over the garages: a balcony with a glass rail, a long lounge behind glass, a roof people can stand on
  {
    const D1 = D0 + DB, p2 = (a, d) => { const q = p(a, d, 0); return [q[0], q[2]]; }, n = 42, st = 2 * PL / n; S.as('paint', 0.42); bx(-PL - 0.4, PL + 0.4, D0 - 2.0, D1, 4.95, 5.27, white); bx(-PL - 0.8, PL + 0.8, D0 - 2.7, D1 + 0.6, 8.75, 9.08, white);
    for (let k = 0; k < n; k++) { W.quad(p2(-PL + (k + 1) * st, D0 + 0.5), p2(-PL + k * st, D0 + 0.5), 5.27, 8.75, k % 6 === 2 ? kd.og_door : kd.og_glass, wt); W.quad(p2(-PL + k * st, D1), p2(-PL + (k + 1) * st, D1), 0, 4.95, k % 6 === 4 ? kd.co_door : kd.panelBlank, C(0xc9cdd2)); W.quad(p2(-PL + k * st, D1), p2(-PL + (k + 1) * st, D1), 4.95, 8.75, kd['of_r' + k % 4], C(0xd5d8dc)); }
    for (const e of [-1, 1]) { S.as('ribs', 0.5); face(S, p, e * PL, e * PL, D0 - 0.1, D1, 0, 8.75, graph); S.as('pmetal', 0.4); for (const d of [D0 - 1.7, D0 + 0.5]) S.pipe([p(e * (PL - 0.3), d, 5.2), p(e * (PL - 0.3), d, 8.8)], 0.07, pale, 6); }
    mode(1); E.ax = 60; E.quad(p(-PL - 0.4, D0 - 2.02, 5.00), p(PL + 0.4, D0 - 2.02, 5.00), p(PL + 0.4, D0 - 2.02, 5.10), p(-PL - 0.4, D0 - 2.02, 5.10), neon('pink', 1.2)); E.quad(p(-PL - 0.8, D0 - 2.72, 8.82), p(PL + 0.8, D0 - 2.72, 8.82), p(PL + 0.8, D0 - 2.72, 8.90), p(-PL - 0.8, D0 - 2.72, 8.90), neon('cyan', 1.1)); E.ax = 0; mode(0);
    for (let k = 0; k < 28; k++) { const a = -PL + 3 + k * 6.07; E.quad(p(a - 1.0, D0 - 1.3, 8.735), p(a + 1.0, D0 - 1.3, 8.735), p(a + 1.0, D0 - 1.12, 8.735), p(a - 1.0, D0 - 1.12, 8.735), neon('warm', 1.0)); S.as('pmetal', 0.4); if (k % 2 === 0) S.pipe([p(a, D0 - 1.85, 5.2), p(a, D0 - 1.85, 8.8)], 0.05, pale, 6); }
    for (const [y, d] of [[5.27, D0 - 1.92], [9.08, D0 - 2.55]]) { V.as('glass'); V.quad(p(-PL, d, y + 0.06), p(PL, d, y + 0.06), p(PL, d, y + 1.0), p(-PL, d, y + 1.0), glassC); S.as('steel', 0.35).pipe([p(-PL, d, y + 1.04), p(PL, d, y + 1.04)], 0.03, pale, 6); for (let a = -PL; a <= PL; a += 2.43) S.box(...p(a, d, y + 0.52), 0.04, 1.02, 0.05, Pt.h, pale); }
    // on the roof: parasols and planters, machines at the back, flags along the edge
    for (let k = 0; k < 13; k++) { const a = -PL + 9 + k * 12.6, q = p(a, D0 + 1.2 + (k % 2) * 1.6, 9.08); S.as('pmetal').cyl(q[0], q[1], q[2], 0.03, 2.3, pale); S.as('cloth').turn(q[0], q[1] + 2.0, q[2], [[1.55, 0], [0.8, 0.34], [0.05, 0.58], [0, 0.6]], k % 2 ? col(0xf1efe9) : pinkP, 8); S.as('wood').cyl(q[0], q[1] + 0.68, q[2], 0.5, 0.05, col(0xa8794a)); S.as('pmetal'); for (let i = 0; i < 3; i++) { const b = i * 2.1 + k; S.cyl(q[0] + Math.sin(b) * 0.95, q[1], q[2] + Math.cos(b) * 0.95, 0.19, 0.46, dark); } S.as('conc').rbox(...p(a + 6.3, D0 - 1.7, 9.36), 0.6, 0.56, 3.2, Pt.h, pale, 0.04); K.shrubs.push([...p(a + 5.2, D0 - 1.7, 9.55), 0.9], [...p(a + 6.4, D0 - 1.7, 9.55), 1.0], [...p(a + 7.5, D0 - 1.7, 9.55), 0.85]); S.as('ribs', 0.5).rbox(...p(a + 2, D1 - 2.0, 9.75), 2.0, 1.3, 3.4, Pt.h, col(0x9aa0a7), 0.05); S.as('matte').cyl(...p(a + 1.2, D1 - 2.0, 10.4), 0.55, 0.16, dark); S.cyl(...p(a + 2.8, D1 - 2.0, 10.4), 0.55, 0.16, dark); }
    for (let k = 0; k < 14; k++) { const q = p(-PL + 6 + k * 12.15, D0 - 2.4, 9.08); S.as('pmetal', 0.3).cyl(q[0], q[1], q[2], 0.045, 6.4, white, 0.025); flags.push([q[0], q[1] + 6.3, q[2], Pt.h + Math.PI, 2.3, 1.35, [0xff2f8b, 0xf4f4f2, 0x14b8d8][k % 3]]); }
    const up = []; for (let k = 0; k < 90; k++) { const roof = r() < 0.4, a = -PL + 2 + r() * (2 * PL - 4), q = p(a, roof ? D0 - 2.1 + r() * 0.3 : D0 - 1.6 + r() * 0.3, roof ? 9.08 : 5.27); up.push({ x: q[0], y: q[1], z: q[2], h: hp + (r() - 0.5) * 0.5, k: 0.94 + r() * 0.12, top: [0xf2f2f0, 0x23262b, 0x2a4b7c, 0xe02a80, 0x8a8478, 0xd9d2c2][Math.floor(r() * 6)], leg: [0x23262c, 0x3a4250, 0x6d6250][Math.floor(r() * 3)], skin: [0xf1c9a5, 0xd9a47a, 0xb07c52, 0x7a5236][Math.floor(r() * 4)], hair: [0x1c1511, 0x4a3324, 0xa57b45, 0x9a9a98][Math.floor(r() * 4)], seed: r(), fan: 0.88 + 0.12 * r(), f: r() < 0.5 ? 5 : 4, along: a - 10 }); }
    const list = [0, 1, 2, 3].map(k => SPECT.block(up.filter(q => Math.floor((q.along + PL) / (PL / 2)) === k), root)); K.ticks.push(cam => SPECT.show(list, cam));
  }
  // ---- where the teams sit by the track: a counter with screens under a little roof
  for (let k = 0; k < 6; k++) {
    const a = -PL + 16 + k * 27.5, c = col(tc(k)), q = (x, d, y) => p(a + x, d, y); S.as('paint', 0.4); S.rbox(...q(0, 11.35, 0.62), 1.0, 1.2, 4.6, Pt.h, dark, 0.05); S.rbox(...q(0, 11.35, 0.62), 1.04, 0.22, 4.64, Pt.h, c, 0.03); S.rbox(...q(0, 11.6, 2.72), 2.1, 0.14, 5.2, Pt.h, c, 0.05); S.as('pmetal'); for (const e of [-2.3, 2.3]) S.pipe([q(e, 11.0, 1.2), q(e, 11.0, 2.7)], 0.05, pale, 6);
    for (let i = 0; i < 5; i++) { const s = q(-1.8 + i * 0.9, 11.15, 1.62); S.as('matte').rbox(s[0], s[1], s[2], 0.80, 0.50, 0.06, hp + Math.PI, dark, 0.02); PQ.sign(s[0], s[1] - 0.21, s[2], fh + 180, 0.74, 0.42, pu(((i + k) % 4) * 256, 288, 256, 224), 0.034); }
    for (let i = 0; i < 4; i++) { const s = q(-1.6 + i * 1.07, 12.35, 0); S.as('pmetal').cyl(s[0], 0.03, s[2], 0.035, 0.74, pale); S.as('cloth').rbox(s[0], 0.80, s[2], 0.36, 0.08, 0.36, Pt.h, dark, 0.03); if (i !== k % 4) { const l = [tc(k), 0x23262c, [0xf1c9a5, 0xb07c52, 0xe8b891][i % 3], 0x2d2018, 0x15171a, tc(k)]; person(s[0] + (Pt.h ? 0 : 0), 0.03, s[2] + 0.45 * Math.cos(Pt.h + Math.PI / 2), hp + (r() - 0.5) * 0.5, l, 900 + k * 7 + i, false); } }
    E.quad(q(-2.4, 10.54, 2.66), q(2.4, 10.54, 2.66), q(2.4, 10.54, 2.72), q(-2.4, 10.54, 2.72), neon('white', 1.1));
  }
  for (let k = 0; k < K.posts.length; k++) { const q = K.posts[k]; person(q.x, q.y, q.z, q.h, [0xff6a1a, 0xf2f2f0, [0xf1c9a5, 0xb07c52][k % 2], 0x2d2018, 0x23262b, 0xff6a1a], 1100 + k, false); }
  // ---- race control: a tower with a glass room on top that leans out over the grid
  {
    const T0 = frame(10 - PL - 9.5), q = T0.P, dc = D0 + 5.0, pr = (R0, R1, y0, y1, n = 8) => { const A = [], B = []; for (let k = 0; k <= n; k++) { const t = k / n * 6.2832 + Math.PI / n; A.push(q(Math.cos(t) * R0, dc + Math.sin(t) * R0, y0)); B.push(q(Math.cos(t) * R1, dc + Math.sin(t) * R1, y1)); } return [A, B]; }, wall = (b, L, c) => { for (let k = 0; k + 1 < L[0].length; k++) b.quad(L[0][k], L[0][k + 1], L[1][k + 1], L[1][k], c); }, lid = (b, L, c, m) => { for (let k = 0; k + 1 < L.length; k++) b.tri(L[k], L[k + 1], m, c); };
    S.as('conc', 0.75); wall(S, pr(3.7, 3.3, 0, 13.4), white); S.as('ribs', 0.4); wall(S, pr(3.76, 3.36, 0.6, 13.2, 8).map((L, i) => L), pale); S.as('paint', 0.4); wall(S, pr(3.3, 6.3, 13.2, 14.4), dark); S.as('gloss', 0.03); for (let y = 0; y < 2; y++) wall(S, pr(6.3 + y * 0.32, 6.62 + y * 0.32, 14.4 + y * 1.55, 15.95 + y * 1.55, 24), col(0x121c26));
    S.as('pmetal', 0.35); { const L = pr(6.32, 6.98, 14.38, 17.52, 24); for (let k = 0; k < 24; k++) S.pipe([L[0][k], L[1][k]], 0.05, pale, 5); for (const y of [14.4, 15.95, 17.5]) { const M = pr(6.33 + (y - 14.4) * 0.21, 0, y, 0, 24)[0]; S.pipe(M, 0.055, pale, 5); } } S.as('paint', 0.4); wall(S, pr(7.5, 7.7, 17.5, 17.95), white); lid(S, pr(7.7, 1, 17.95, 1)[0], white, q(0, dc, 18.35)); lid(S, pr(7.5, 1, 17.5, 1)[0], pale, q(0, dc, 17.5));
    mode(1); E.ax = 120; wall(E, pr(7.62, 7.66, 17.66, 17.80), neon('cyan', 1.2)); wall(E, pr(6.35, 6.38, 14.24, 14.34), neon('pink', 1.1)); E.ax = 0; mode(0); { const L = pr(5.9, 5.9, 17.42, 17.42, 12)[0]; for (let k = 0; k < 12; k++) E.add(G.box, mtx(...L[k], 0, 0.5, 0.04, 0.5), neon('warm', 1.1)); }
    S.as('pmetal'); S.pipe([q(0, dc, 18.2), q(0, dc, 27)], [0.13, 0.04], pale, 7); for (const [y, l] of [[21, 1.1], [22.6, 0.8], [24.2, 0.5]]) S.pipe([q(-l, dc, y), q(l, dc, y)], 0.03, pale, 5); S.as('paint').turn(...q(2.6, dc + 1.5, 18.3), [[0.6, 0], [0.75, 0.5], [0.55, 1.0], [0, 1.2]], white, 14); E.as('paint', 2 / 255); E.add(G.sph, mtx(...q(0, dc, 27.1), 0, 0.14, 0.14, 0.14), neon('red', 1.7)); mode(0);
    for (const [e, u] of [[-1, 0], [1, 180]]) { const c = q(e * 3.62, dc, 7.6), hh = T0.h / D2R + (e > 0 ? 0 : 180); LG.sign(c[0], c[1], c[2], hh, 5.0, 1.56, uv(0, 740, 832, 260), 0.12); }
  }
  // ---- the big screen past the first corner, on a frame of steel
  {
    const B = frame(236), q = (a, d, y) => B.P(a, -(SH + 15) + d, y), h = B.h, sg = q(0, 0, 6.1); S.as('matte').rbox(...q(0, 0, 9.55), 23.4, 7.6, 0.7, h, dark, 0.08); LG.sign(sg[0], sg[1], sg[2], h / D2R + 180, 22.4, 7.0, uv(0, 740, 832, 260), 0.38); mode(0); for (const [x0, x1, y0, y1] of [[-11.5, 11.5, 5.88, 5.98], [-11.5, 11.5, 13.22, 13.32], [-11.5, -11.4, 5.88, 13.32], [11.4, 11.5, 5.88, 13.32]]) E.quad(q(-0.4, x0, y0), q(-0.4, x1, y0), q(-0.4, x1, y1), q(-0.4, x0, y1), neon('cyan', 1.1));
    S.as('pmetal', 0.4); for (const e of [-8.5, 0, 8.5]) { for (const a of [0.2, 1.9]) S.pipe([q(a, e, 0), q(a, e, 13)], 0.14, pale, 7); for (let k = 0; k < 6; k++) S.pipe([q(k & 1 ? 1.9 : 0.2, e, 0.4 + k * 2.1), q(k & 1 ? 0.2 : 1.9, e, 2.5 + k * 2.1)], 0.06, pale, 5); S.as('conc').rbox(...q(1.0, e, 0.3), 1.4, 0.6, 3.0, h, conc, 0.05); S.as('pmetal', 0.4); }
  }
  PQ.mesh(pm, { sq: K.RSQ, parent: root, cell: 90, cast: false, far: 260 }); W.mesh(root); K.flags = (K.flags || []).concat(flags);
  K.crowd = crowd; for (const f of folk) f.o.m.copy(mtx(f.x, f.y + MAN.stand(f.o.v, f.seed, 0, f.fit), f.z, f.h)); let T1 = 0; K.ticks.push((cam, look, dt) => { T1 += dt; for (const f of folk) { if (Math.hypot(-f.x - cam.position.x, f.z - cam.position.z) > 90) continue; const y = MAN.stand(f.o.v, f.seed, T1, f.fit); f.o.m.elements[13] = f.y + y; } crowd.update(cam); });
}
const TYRE = lathe([[0.19, -0.115], [0.28, -0.12], [0.325, -0.09], [0.335, 0], [0.325, 0.09], [0.28, 0.12], [0.19, 0.115]], 16);
