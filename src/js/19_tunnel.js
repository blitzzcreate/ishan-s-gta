// =====================================================================================
// The tunnel of light between the towns, worked out for each line of sight: an elliptical tube with rings of light running away down
// it, lit panels, sparks, and a wet black road that mirrors them all. The skin of every gate looks into it (73_gate.js), and the car
// flies through it on the way (88_warp.js).
// =====================================================================================
const TUNNEL_GLSL = `
float tBlur = 0.0, tRing = 2.6;       // at speed: how far a ring is drawn out along the way it goes (in rings, to either side); how bright the rings are
float tHash( float n ) { return fract( sin( n * 12.9898 ) * 43758.5453 ); }
float tHash( vec2 p ) { return fract( sin( dot( p, vec2( 127.1, 311.7 ) ) ) * 43758.5453 ); }
// how far from p along d the wall is. R: half the width and half the height of the tube, which runs along z
float tWall( vec3 p, vec3 d, vec2 R ) { vec2 a = p.xy / R, b = d.xy / R; float A = dot( b, b ) + 1e-6, B = dot( a, b ), C = dot( a, a ) - 1.0; return ( - B + sqrt( max( B * B - A * C, 0.0 ) ) ) / A; }
// a line half as wide as h at a distance x from its middle, as much of it as a dot 2w across covers
float tLine( float x, float h, float w ) { return clamp( ( h - x ) / ( 2.0 * w ) + 0.5, 0.0, 1.0 ) * min( 1.0, h / w ); }
const vec3 T_CYAN = vec3( 0.02, 0.60, 1.0 ), T_PINK = vec3( 1.0, 0.045, 0.40 ), T_VIOLET = vec3( 0.22, 0.10, 1.0 );
vec3 tTone( float h ) { return h < 0.5 ? T_CYAN : h < 0.82 ? T_PINK : T_VIOLET; }
// the light at h on the wall. t: how many rings have gone by; w: how much of the wall's length a dot takes in there
vec3 tLight( vec3 h, vec2 R, float t, float w ) {
 float a = atan( h.y / R.y, h.x / R.x ) / 6.2831853 + 0.5, S = 2.7, u = h.z / S - t, n = floor( u + 0.5 ), x = abs( u - n ) * S, far = exp( - h.z * 0.030 ); vec3 tone = tTone( tHash( n * 1.7 + 3.0 ) ), c = vec3( 0.0 );
 c += tone * ( tRing * tLine( x, 0.055, w + tBlur * S ) + 0.16 * exp( - x * 2.4 ) ) + vec3( 0.21 * tRing ) * tLine( x, 0.022, w + tBlur * S );                                    // a ring, whiter in its middle
 float k = floor( u ), v = fract( u ), m = 30.0, ai = floor( a * m ), af = fract( a * m ), q = tHash( vec2( ai, mod( k, 57.0 ) ) ), in0 = smoothstep( 0.05, 0.09, af ) * smoothstep( 0.95, 0.91, af ) * smoothstep( 0.07 - tBlur, 0.10 + tBlur, v ) * smoothstep( 0.93 + tBlur, 0.90 - tBlur, v );
 vec3 pt = tTone( tHash( q * 57.0 ) ); c += pt * in0 * ( 0.014 + 0.36 * smoothstep( 0.86, 1.0, q ) + 0.05 * smoothstep( 0.6, 0.9, q ) );         // the panels between two rings, a few of them lit
 float b = floor( a * 96.0 ), g = tHash( b + 0.5 ), s = fract( g * 7.0 + h.z * 0.045 - t * ( 0.35 + 0.5 * g ) ), y = abs( fract( a * 96.0 ) - 0.5 ); c += mix( vec3( 0.7, 0.95, 1.0 ), tone, 0.35 ) * step( 0.62, g ) * smoothstep( 0.89, 0.975, s ) * smoothstep( 1.0, 0.98, s ) * smoothstep( 0.42, 0.1, y ) * 1.5;      // sparks
 return ( c + vec3( 0.004, 0.007, 0.016 ) ) * far + T_CYAN * 0.10 * ( 1.0 - far );
}
// What is seen from p along d. fy: the height of the road; L: where the tube ends. If the end of it is what is seen, k says how much of it comes back (less by way of the wet road) and e where on it
vec3 tunnel( vec3 p, vec3 d, vec2 R, float fy, float L, float t, out float k, out vec3 e ) {
 float tw = tWall( p, d, R ), tf = d.y < - 1e-4 ? ( fy - p.y ) / d.y : 1e6, te = ( L - p.z ) / max( d.z, 1e-3 ), go = 0.0, w; vec3 c = vec3( 0.0 ); k = 1.0;
 if ( tf < tw && tf < te ) {
  vec3 h = p + d * tf; go = tf; w = 0.0012 * go; float ax = abs( h.x ), far = exp( - h.z * 0.03 ), dash = smoothstep( 0.55, 0.45, abs( fract( h.z / 5.4 - t * 0.5 ) - 0.5 ) * 2.0 );
  c += ( T_CYAN * 1.7 * tLine( abs( ax - R.x * 0.80 ), 0.05, w ) + vec3( 0.55, 0.6, 0.65 ) * tLine( abs( ax ), 0.06, w ) * dash + vec3( 0.006, 0.008, 0.011 ) ) * far;
  k = 0.10 + 0.72 * pow( 1.0 - abs( d.y ), 5.0 ); p = h; d.y = - d.y; tw = tWall( p, d, R ); te = ( L - p.z ) / max( d.z, 1e-3 );
 }
 if ( te < tw ) { e = p + d * te; return c; }
 e = p + d * tw; w = 0.0011 * ( go + tw ) * ( go + tw ) / min( R.x, R.y ) + 0.003; c += tLight( e, R, t, w ) * k; k = 0.0; return c;
}`;
