// =====================================================================================
// What one sees through the glass of a store in the mall while its room is not there: from across the hall, on the other sides of a corner store, at the ends of a wide front. Nothing of it is built. For each dot it is worked out where
// the line of sight meets the floor, the ceiling and the walls of a room behind the front, and what stands on the way: shelves, racks, tables, cases, in the colors of the store (front.inside, front.ceiling, front.floor: mall_stores.jsonl) and
// of its trade. Close by, the pictures place hangs up (87_mall.js) stand before it, and the room itself takes its place when it comes. All of it is one thing to draw.
//   MALLINSIDE.hall(list, G)      list: the fronts as MALLKIT.plan leaves them (38_mallfront.js); G: the group they hang in -> { step(): before a picture, free() }
//   front.within                  what is known of a store's inside: { kind: racks, shelves, cases, tables, food; lamps: spots, fields, rows; deep, high (m), light }
// =====================================================================================
const MALLINSIDE = (() => {
  const KINDS = { racks: 0, shelves: 1, cases: 2, tables: 3, food: 4 }, LAMPS = { spots: 0, fields: 1, rows: 2 };
  const OF = { fashion: 'racks', sport: 'racks', shoes: 'shelves', bags: 'shelves', jewelry: 'cases', watches: 'cases', glasses: 'shelves', beauty: 'shelves', service: 'tables', home: 'tables', books: 'shelves', toys: 'shelves', electronics: 'tables', phones: 'tables', sweets: 'shelves', food: 'food' };
  // vP: the spot on the pane, vE: the eye, both in the front's own measure: x to the right, y up from its floor, z how far behind the front line; vR: the room: x from, x to, how deep, how high; vK: kind, lamps, a number of its own, how light
  const GLSL = `
float ih( vec2 p ) { vec3 q = fract( vec3( p.xyx ) * vec3( 0.1031, 0.1030, 0.0973 ) ); q += dot( q, q.yzx + 33.33 ); return fract( ( q.x + q.y ) * q.z ); }
float ib( float x, float a, float b, float w ) { return clamp( ( min( x + w, b ) - max( x - w, a ) ) / ( 2.0 * w ), 0.0, 1.0 ); }
// the colors of what is sold: much of it dark, white or denim, some in the store's own color
vec3 ware( vec2 id ) {
 float a = ih( id + vK.z * 57.0 ), b = 0.55 + 0.75 * ih( id.yx * 1.7 + 5.0 ); vec3 c = a < 0.24 ? vec3( 0.62, 0.60, 0.56 ) : a < 0.44 ? vec3( 0.030, 0.032, 0.040 ) : a < 0.56 ? vec3( 0.060, 0.095, 0.17 ) : a < 0.68 ? cA : a < 0.78 ? vec3( 0.34, 0.24, 0.15 ) : a < 0.86 ? vec3( 0.12, 0.15, 0.09 ) : a < 0.93 ? vec3( 0.36, 0.09, 0.08 ) : cF; return c * b;
}
// a wall with what hangs and stands on it. p: along it and up; w: half a dot there, in meters
vec3 iwall( vec2 p, float w, float n ) {
 vec3 c = cW * ( 0.34 + 0.24 * smoothstep( 0.3, 2.7, p.y ) ); float B = vK.x > 1.5 && vK.x < 2.5 ? 1.9 : 1.5, x = p.x + vK.z * 9.0 + n * 3.3, b = floor( x / B ), f = x - b * B, t = ih( vec2( b, n + 3.0 ) ), in_ = ib( f, 0.06, B - 0.06, w ); vec3 g; float a = 0.0;
 if ( vK.x < 0.5 && t < 0.62 ) {                                  // clothes on two rails, one over the other
  float r = p.y < 1.36 ? 0.0 : 1.0, y0 = r < 0.5 ? 0.22 : 1.46, e = floor( x / 0.42 ), s = floor( x / 0.055 ); a = in_ * ib( p.y, y0 + 0.26 * ih( vec2( e, r ) ), y0 + 0.98, w ); g = ware( vec2( e, r + b * 3.0 ) ) * mix( 0.62 + 0.62 * ih( vec2( s, r ) ), 0.92, clamp( w / 0.03, 0.0, 1.0 ) );
 } else if ( vK.x < 1.5 && t < 0.80 || vK.x > 1.5 && t < 0.42 ) {  // shelves, a light board every fifteen inches
  float R = 0.40, r = floor( ( p.y - 0.18 ) / R ), h = p.y - 0.18 - r * R, W = 0.24 + 0.10 * ih( vec2( b, 7.0 ) ), i = floor( x / W ), u = x - i * W, k = ih( vec2( i, r + b * 5.0 ) ), on = step( -0.5, r ) * step( r, 5.5 ); a = in_ * on; g = cW * 0.30; float it = ib( u, 0.03, W - 0.03, w ) * ib( h, 0.0, 0.12 + 0.20 * k, w ) * step( 0.10, k );
  g = mix( g, mix( ware( vec2( i, r ) ), cW * 0.45, 0.25 ), it ); g = mix( g, cW * 0.80, ib( h, R - 0.03, R, w ) * 0.8 ); g *= 0.80 + 0.30 * smoothstep( 0.2, 2.4, p.y );
 } else if ( t < 0.90 ) {                                         // a picture, lit
  a = ib( f, 0.12, B - 0.12, w ) * ib( p.y, 0.45, 2.65, w ); vec2 q = vec2( f / B - 0.5, ( p.y - 1.55 ) / 2.2 ); float m = ih( vec2( b, 11.0 ) ); g = mix( cA, vec3( 0.55, 0.52, 0.48 ), m ) * ( 0.55 + 0.5 * m ) + 0.35 * smoothstep( 0.34, 0.10, length( ( q + vec2( 0.12 * m - 0.06, 0.08 ) ) * vec2( 1.7, 1.0 ) ) ) * vec3( 0.9, 0.72, 0.6 );
 }
 c = mix( c, g, a ); return c * ( 1.0 + 0.55 * exp( - 2.4 * abs( p.y - 2.75 ) ) * ( 0.6 + 0.4 * cos( x * 5.2 ) ) );
}
// what stands in the room, in rows one behind the other; each row is a flat thing that turns to nobody. -> its color and how much of the dot it covers
vec4 istand( vec2 p, float w, float n ) {
 if ( p.y > 1.95 || p.y < 0.0 ) return vec4( 0.0 ); float K = vK.x, P = K > 2.5 && K < 3.5 ? 3.3 : 2.7, x = p.x + vK.z * 13.0 + n * 1.37, i = floor( x / P ), u = x - i * P, r = ih( vec2( i, n * 5.0 + 1.0 ) ); vec3 c = vec3( 0.0 ); float a = 0.0, e;
 if ( K > 1.5 && K < 2.5 ) {                                      // cases: a body, over it lit glass with something shining in it
  if ( r > 0.80 ) return vec4( 0.0 ); a = ib( u, 0.12, P - 0.25, w ) * ib( p.y, 0.0, 0.99, w ); e = ih( vec2( floor( x / 0.07 ), n ) ); c = p.y < 0.62 ? cF * 0.55 : vec3( 0.52, 0.48, 0.41 ) * ( 0.72 + 0.42 * step( 0.72, e ) * clamp( 0.05 / w, 0.0, 1.0 ) ); c = mix( c, vec3( 0.75 ), ib( p.y, 0.95, 0.99, w ) );
 } else if ( K > 2.5 && K < 3.5 ) {                               // long tables with things on them
  float t = ib( p.y, 0.84, 0.91, w ) * ib( u, 0.15, P - 0.45, w ), l = ib( p.y, 0.0, 0.84, w ) * ( ib( u, 0.20, 0.29, w ) + ib( u, P - 0.59, P - 0.50, w ) ), m = floor( u / 0.46 ), v = u - m * 0.46; e = ih( vec2( m + i * 9.0, n ) ); float s = ib( p.y, 0.92, 1.02 + 0.22 * e, w ) * ib( v, 0.08, 0.36, w ) * ib( u, 0.3, P - 0.7, w ) * step( 0.25, e );
  c = cF * 0.80; a = clamp( t + l, 0.0, 1.0 ); c = mix( c, e > 0.62 ? vec3( 0.45, 0.55, 0.66 ) : ware( vec2( m, i ) ), s ); a = max( a, s );
 } else if ( K > 3.5 ) {                                          // a counter, and small tables before it
  if ( n > 1.5 ) { a = ib( p.y, 0.0, 1.08, w ); c = mix( mix( cF, vec3( 0.42, 0.36, 0.28 ), 0.5 ) * 0.6, vec3( 0.55 ), ib( p.y, 1.02, 1.08, w ) ); } else if ( r < 0.6 ) { a = max( ib( p.y, 0.72, 0.76, w ) * ib( u, 0.4, 1.2, w ), ib( u, 0.77, 0.83, w ) * ib( p.y, 0.0, 0.74, w ) ); a = max( a, ib( u, 1.45, 1.85, w ) * ib( p.y, 0.42, 0.88, w ) ); c = mix( cF, vec3( 0.42, 0.34, 0.24 ), 0.6 ) * 0.6; }
 } else if ( r < 0.44 && K < 0.5 ) {                              // a rack with clothes
  float g = floor( u / 0.36 ), s = floor( u / 0.05 ), y0 = 0.42 + 0.30 * ih( vec2( g + i * 7.0, n ) ), k = ib( u, 0.30, 2.0, w ); a = k * ib( p.y, y0, 1.42, w ); c = ware( vec2( g + i * 7.0, n + 2.0 ) ) * mix( 0.55 + 0.7 * ih( vec2( s, i ) ), 0.88, clamp( w / 0.03, 0.0, 1.0 ) );
  e = max( k * ib( p.y, 1.44, 1.47, w ), ( ib( u, 0.30, 0.33, w ) + ib( u, 1.97, 2.0, w ) ) * ib( p.y, 0.0, 1.47, w ) ); c = mix( c, vec3( 0.05 ), step( a, e ) * e ); a = max( a, e );
 } else if ( r < 0.80 ) {                                         // a table, on it piles
  float t = ib( p.y, 0.72, 0.78, w ) * ib( u, 0.25, 2.05, w ), l = ib( p.y, 0.0, 0.72, w ) * ( ib( u, 0.29, 0.35, w ) + ib( u, 1.95, 2.01, w ) ), m = floor( u / 0.34 ), v = u - m * 0.34; e = ih( vec2( m + i * 5.0, n + 1.0 ) ); float s = ib( p.y, 0.78, 0.84 + 0.30 * e, w ) * ib( v, 0.03, 0.31, w ) * ib( u, 0.34, 2.0, w ); c = cF * 0.75; a = clamp( t + l, 0.0, 1.0 ); c = mix( c, ware( vec2( m + i * 5.0, n ) ), s ); a = max( a, s );
 } else if ( K < 0.5 || r > 0.90 ) {                              // somebody of plaster, dressed, or somebody who looks around
  float q = abs( u - 1.2 ), hw = p.y < 0.92 ? 0.145 : p.y < 1.36 ? 0.155 + 0.04 * smoothstep( 0.95, 1.30, p.y ) : p.y < 1.60 ? mix( 0.195, 0.045, smoothstep( 1.36, 1.52, p.y ) ) : - 1.0; a = p.y < 1.60 ? ib( q, - 1.0, hw, w ) : 0.0; if ( p.y < 0.84 ) a *= 1.0 - ib( q, - 1.0, 0.02, w ); a = max( a, ib( q, 0.175, 0.235, w ) * ib( p.y, 0.82, 1.39, w ) ); float h = length( vec2( q, ( p.y - 1.68 ) * 0.78 ) ); a = max( a, smoothstep( 0.095 + w, 0.095 - w, h ) ); c = p.y < 0.92 && q < 0.16 ? ware( vec2( i, 3.0 ) ) * 0.8 : p.y < 1.50 ? ware( vec2( i, 4.0 ) ) : r < 0.90 ? vec3( 0.55 ) : p.y > 1.73 ? vec3( 0.045, 0.03, 0.02 ) : vec3( 0.42, 0.27, 0.19 ) * ( 0.45 + 0.75 * ih( vec2( i, 5.0 ) ) );
 }
 return vec4( c, a );
}
vec3 within( vec3 P, vec3 E, float px ) {
 vec3 d = normalize( P - E ), i = 1.0 / ( abs( d ) + 1e-5 ); float tb = ( vR.z - E.z ) * i.z, ty = ( d.y > 0.0 ? vR.w - E.y : E.y ) * i.y, tx = ( d.x > 0.0 ? vR.y - E.x : E.x - vR.x ) * i.x, t = min( tb, min( ty, tx ) ), w = px * t * 0.5 + 1e-4; vec3 q = E + d * t, c, l = vec3( 0.0 ), warm = vec3( 1.0, 0.93, 0.82 );
 if ( t == ty && d.y > 0.0 ) {                                    // the ceiling and its lamps
  vec2 u = q.xz + vec2( vK.z * 3.0, 0.4 ); c = cC * 0.34; float W = max( w * i.y * 0.6, w );
  if ( vK.y < 0.5 ) { vec2 g = vec2( 1.5, 1.7 ), f = ( fract( u / g ) - 0.5 ) * g; float r = 0.075, k = smoothstep( r + W, max( r - W, 0.0 ), length( f ) ) * min( 1.0, r * r * 4.0 / ( W * W + r * r ) + 0.12 ); l = warm * 3.2 * k; }
  else if ( vK.y < 1.5 ) { vec2 g = vec2( 3.2, 2.0 ), f = u - floor( u / g ) * g; float k = ib( f.x, 0.3, 2.9, w ) * ib( f.y, 0.7, 1.35, W ); l = vec3( 1.0, 0.98, 0.94 ) * 1.25 * k; c = cC * 0.46; }
  else { float f = u.x - floor( u.x / 1.9 ) * 1.9; l = warm * 1.5 * ib( f, 0.9, 1.0, w ); }
 } else if ( t == ty ) c = ( cG * ( 0.34 + 0.16 * exp( - q.z * 0.45 ) ) + 0.035 * cW ) * ( 0.92 + 0.16 * ih( floor( q.xz / vec2( 0.6, 1.2 ) ) ) * clamp( 0.3 / w, 0.0, 1.0 ) );
 else if ( t == tb ) c = iwall( q.xy, w, 0.0 ); else c = iwall( q.zy, w * 1.5, d.x > 0.0 ? 1.0 : 2.0 ) * 0.86;
 if ( vK.x > 3.5 && t == tb ) {      // (food: boards with the dishes on them over the counter)
  float b = floor( q.x / 1.3 ), f = q.x - b * 1.3, r = floor( q.y / 0.085 ), n = 0.18 + 0.30 * ih( vec2( b, r ) ), k = ib( f, 0.04, 1.26, w ) * ib( q.y, 1.95, 2.65, w ), s = ( ib( f, 0.12, 0.12 + n, w ) + ib( f, 1.02, 1.12, w ) ) * mix( ib( q.y - r * 0.085, 0.025, 0.055, w ), 0.35, clamp( w / 0.05, 0.0, 1.0 ) ) * ib( q.y, 2.0, 2.5, w ); vec3 m = mix( vec3( 0.045 ), vec3( 0.75, 0.70, 0.60 ), s ); c = mix( c, m, k ); l = m * k * 0.5; }
 float free_ = 1.0; vec3 s = vec3( 0.0 );
 for ( int k = 0; k < 3; k ++ ) { float n = float( k ), z = 2.1 + n * ( vR.z - 3.0 ) * 0.36, tk = ( z - E.z ) * i.z; if ( z > vR.z - 0.7 || tk > t || free_ < 0.03 ) break; vec3 h = E + d * tk; vec4 f = istand( h.xy, px * tk * 0.5 + 1e-4, n ); s += f.rgb * f.a * free_ * ( 0.80 - 0.10 * n ); free_ *= 1.0 - f.a; }
 return ( s + ( c + l ) * free_ ) * vK.w;
}`;
  const EYE = { value: new THREE.Vector3() };      // (three.js tells only its lit materials where the camera is, not a plain one like this: without it all that is behind the glass is drawn for an eye at the origin of the world, a flat picture for whoever passes by)
  const mat = () => {
    const m = new THREE.MeshBasicMaterial({ color: 0xffffff }), V = 'varying vec3 vP, vE, cW, cF, cA, cG, cC; varying vec4 vR, vK;'; m.onBeforeCompile = sh => {
      withGU(sh); sh.uniforms.cameraPosition = EYE; sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nattribute vec3 aP, aO, aW, aF, aA, aG, aC; attribute vec2 aH; attribute vec4 aR, aK; attribute float aOn; ' + V).replace('#include <begin_vertex>', `#include <begin_vertex>
 { vec3 c = ( cameraPosition - modelMatrix[ 3 ].xyz ) * mat3( modelMatrix ) - aO; vP = aP; vE = vec3( - aH.x * c.x - aH.y * c.z, c.y, aH.x * c.z - aH.y * c.x ); vR = aR; vK = aK; cW = aW; cF = aF; cA = aA; cG = aG; cC = aC; if ( aOn < 0.5 ) transformed = vec3( 0.0 ); }`);
      sh.fragmentShader = sh.fragmentShader.replace('#include <common>', '#include <common>\n' + V + GLSL).replace('#include <map_fragment>', ' diffuseColor.rgb = within( vP, vE, length( fwidth( normalize( vP - vE ) ) ) );');
    }; m.customProgramCacheKey = () => 'inside a store of the mall'; return m;
  };
  const BACK = 1.30, FEW = 0.004;      // how far behind the front line its back hangs; it stands so much wider than what place hangs up there, which is to win
  // what is behind one front: from where to where one can see in, and what kind of room it is
  function look(o) {
    const q = o.look, L = o.like && o.like.front || {}, w = L.within || {}, has = q && !q.small && q.kind !== 'shut' && o.kind !== 'vacant' && !(q.kind === 'counter' && !o.real && !o.housed) && ((q.R || []).some(r => r.k !== 'wall' && !r.m.k) || q.kind === 'counter' || o.own); if (!has) return null;
    const hs = k => hashStr((o.store || o.id) + k), dark = q.ceiling && FRONTKIT.lum(q.ceiling) < 0.2, lamps = LAMPS[w.lamps] === undefined ? dark || hs('lamps') < 0.7 ? 0 : 2 : LAMPS[w.lamps];
    return { kind: KINDS[w.kind || OF[o.trade] || 'racks'], lamps, deep: w.deep || clamp((o.depth || 9) * 0.8, 5.5, 13), high: w.high || Math.max(q.H + 0.35, dark ? 4.2 : 3.7), light: w.light || 0.62, seed: hs('within'), colors: [q.inside[0], q.inside[1], q.inside[2], q.floor.c, q.ceiling] };
  }
  // Where the store's own room (w) lies behind this front, the stand-in gives way when that is there; where it does not reach (the other sides of a corner store, a front wider than its room) it stays, or one would look through the house into the sky -> [[from, to, whether it gives way], ...]
  function reach(o, m, w) {
    const [x0, x1] = o.span, R = w && w.room; if (!R || !m) return [[x0, x1, 1]]; const F = R.front || {}, a = o.h * D2R, s = Math.sin(a), c = Math.cos(a), b = m.h * D2R, S = Math.sin(b), C = Math.cos(b), n = Math.max(1, Math.round((x1 - x0) / 0.1)), cuts = [];
    const inn = (x, y) => R.outline ? inPoly(x, y, R.outline) : y > 0 && y < R.d && Math.abs(x) < R.w / 2, at = u => { const x = o.x - c * u - s * 0.9 - m.x, y = o.y + s * u - c * 0.9 - m.y, p = S * y - C * x - (w.shift || 0), q = -S * x - C * y - (F.wall || 0.24); return inn(p, q); };
    for (let i = 0; i < n; i++) { const e = x0 + (x1 - x0) * (i + 1) / n, k = at(x0 + (x1 - x0) * (i + 0.5) / n) ? 1 : 0, l = cuts[cuts.length - 1]; if (l && l[2] === k) l[1] = e; else cuts.push([l ? l[1] : x0, e, k]); }
    if (!cuts.some(q => q[2])) return cuts; const out = []; for (const q of cuts) { const k = q[2] || q[1] - q[0] < 0.2 ? 1 : 0, l = out[out.length - 1]; if (l && l[2] === k) l[1] = q[1]; else out.push([q[0], q[1], k]); } return out;      // (what is left over beside a room and narrower than this lies behind the frame)
  }
  function hall(list, G) {
    const mains = new Map(); for (const o of list) if (o.at) mains.set((o.group || o.store) + '@' + o.level, o);      // (the side of each store that knows its room)
    const A = { position: [], aP: [], aO: [], aW: [], aF: [], aA: [], aG: [], aC: [], aH: [], aR: [], aK: [], aOn: [] }, I = [], parts = [];
    for (const o of list) {
      const q = o.look, W = look(o); if (!W) continue; const [X, Y, Z, rx, rz, fx, fz] = MALLKIT.frame(o), [x0, x1] = o.span, h = o.h * D2R, k = Math.cos(h), s = Math.sin(h), H = Math.min(q.H, o.head) + 0.06, main = o.main !== false || o.real, see = o.real || o.housed ? null : main && o.see && o.see[1] - o.see[0] > 0.3 ? o.see : null;
      // where the stand-in for its room is seen, this gives way when that is there; at both sides of it, it stays
      const cuts = see ? [[x0, see[0], 0], [see[0], see[1], 1], [see[1], x1, 0]].filter(c => c[1] - c[0] > 0.05) : o.real || o.housed ? (m => reach(o, m, m && m.at))(o.at ? o : mains.get((o.group || o.store) + '@' + o.level)) : [[x0, x1, 0]];
      for (const [a, b, goes] of cuts) {
        const at = A.position.length / 3, put = P => { const n = A.position.length / 3; for (const [x, y, z] of P) { A.position.push(X + rx * x - fx * z, Y + y, Z + rz * x - fz * z); A.aP.push(x, y, z); A.aO.push(X, Y, Z); W.colors.forEach((c, j) => A[['aW', 'aF', 'aA', 'aG', 'aC'][j]].push(c.r, c.g, c.b)); A.aH.push(k, s); A.aR.push(x0 - 0.3, x1 + 0.3, W.deep, W.high); A.aK.push(W.kind, W.lamps, W.seed, W.light); A.aOn.push(1); } I.push(n, n + 1, n + 2, n, n + 2, n + 3); }, u = a - FEW, v = b + FEW, y = -FEW, e = 0.10, d = BACK;
        put([[u, y, d], [v, y, d], [v, H, d], [u, H, d]]); put([[u, y, e], [v, y, e], [v, y, d], [u, y, d]]); put([[u, H, d], [v, H, d], [v, H, e], [u, H, e]]); put([[u, y, e], [u, y, d], [u, H, d], [u, H, e]]); put([[v, y, d], [v, y, e], [v, H, e], [v, H, d]]); if (goes) parts.push({ o, at, n: A.position.length / 3 - at, on: true });
      }
    }
    if (!I.length) return null; const g = new THREE.BufferGeometry(); for (const k in A) g.setAttribute(k, new THREE.Float32BufferAttribute(A[k], k === 'aH' ? 2 : k === 'aR' || k === 'aK' ? 4 : k === 'aOn' ? 1 : 3)); g.setIndex(I); g.computeBoundingSphere(); const m = new THREE.Mesh(g, mat()); m.name = 'inside the stores'; m.renderOrder = 1; m.onBeforeRender = (r, s, cam) => { EYE.value.setFromMatrixPosition(cam.matrixWorld); }; m.matrixAutoUpdate = false; G.add(m); m.updateMatrixWorld(true);
    const mainOf = new Map(); for (const o of list) if (o.at) mainOf.set((o.group || o.store) + '@' + o.level, o.at);      // (its place in the street's list, which knows when the room is there: 87_mall.js)
    const there = w => !!w && (w.gone || !!w.place && w.place.state === 'open');      // (a counter keeps one out, so it never says that one can go in: 87_inside.js. Its place is open all the same, and then its own room is what one sees)
    return { mesh: m, step() { let some = false; for (const p of parts) { const w = p.o.at || mainOf.get((p.o.group || p.o.store) + '@' + p.o.level), on = !there(w); if (on === p.on) continue; p.on = on; some = true; for (let i = p.at; i < p.at + p.n; i++) A.aOn[i] = g.attributes.aOn.array[i] = on ? 1 : 0; } if (some) g.attributes.aOn.needsUpdate = true; }, free() { if (m.parent) m.parent.remove(m); g.dispose(); m.material.dispose(); } };
  }
  return { hall, look, reach, GLSL, KINDS, LAMPS };
})();
