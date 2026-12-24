// =====================================================================================
// What walls are made of, for the walls themselves (42_facade.js) and for the solid things on them (18_solid.js): brick, stucco, stone, boards, panels, concrete, each laid in its real size. The surfaces are photographs
// (tools/walls, 13_skins.js) that come with the page, but after the game has begun; until then what is drawn is worked out (uSkinK: 0 not there yet, 1 there). They are near gray: the color is the wall's own.
// Bricks, slabs and boards are single ones cut out of a photograph, and every one that is laid takes one of them, now and then turned round, so that no piece of wall comes up twice.
//   WALL.of: the number of each sort. WALL.GLSL: void skinAt( sort, m: meters along the wall and up from the ground, dx, dy: how m changes from dot to dot, w: half a dot in meters, tint, seed, out color, out normal (x along the wall, y up), out roughness, out metalness )
// =====================================================================================
const WALL = (() => {
  const L = ['', 'brick', 'painted', 'long', 'block', 'stucco', 'float', 'ledge', 'lime', 'granite', 'tile', 'boards', 'battens', 'shingle', 'cedar', 'panel', 'metal', 'ribs', 'conc', 'bead', 'slat', 'uptile', 'stave'], of = {}; L.forEach((n, i) => { of[n] = i; }); const at = n => SKINS.LIST.indexOf(n).toFixed(1);
  Object.assign(of, { longbrick: of.long, shingles: of.shingle, concrete: of.conc, limestone: of.lime, stone: of.ledge });
  const GLSL = `
#if __VERSION__ >= 300
uniform mediump sampler2DArray tSkinC, tSkinN; uniform float uSkinK; uniform float uSkinS[ ${SKINS.LIST.length} ];
float wh( vec2 p ) { vec3 q = fract( vec3( p.xyx ) * vec3( 0.1031, 0.1030, 0.0973 ) ); q += dot( q, q.yzx + 33.33 ); return fract( ( q.x + q.y ) * q.z ); }
vec2 wh2( vec2 p ) { vec3 q = fract( vec3( p.xyx ) * vec3( 0.1031, 0.1030, 0.0973 ) ); q += dot( q, q.yzx + 33.33 ); return fract( ( q.xx + q.yz ) * q.zy ); }
float wcov( float x, float a, float b, float w ) { return clamp( ( min( x + w, b ) - max( x - w, a ) ) / ( 2.0 * w ), 0.0, 1.0 ); }
// a stripe from lo to hi in every t meters: how much of a dot it covers, also where many of them fall into one
float per( float x, float lo, float hi, float t, float w ) { x -= floor( x / t ) * t; return mix( wcov( x, lo, hi, w ) + wcov( x - t, lo, hi, w ) + wcov( x + t, lo, hi, w ), ( hi - lo ) / t, smoothstep( 0.22 * t, 0.5 * t, w ) ); }
float wline( float x, float t, float h, float w ) { return per( x + h, 0.0, 2.0 * h, t, w ); }
vec4 skC( float l, vec2 u, vec2 a, vec2 b ) { vec4 t = textureGrad( tSkinC, vec3( u, l ), a, b ); t.rgb *= 2.7778; return t; }
float gAfar = 0.0;      // 1: so far off that nothing is left of the relief: then it isn't looked up
vec2 skN( float l, vec2 u, vec2 a, vec2 b ) { return gAfar > 0.5 ? vec2( 0.0 ) : textureGrad( tSkinN, vec3( u, l ), a, b ).xy * 2.0 - 1.0; }
// what goes with a whole wall (which bond, which mortar) is told by its color, so that it is the same on every floor of a house and on the piers before it
float seedOf( vec3 c ) { return fract( dot( floor( sqrt( max( c, 0.0 ) ) * 255.0 + 0.02 ), vec3( 0.1731, 0.3177, 0.5313 ) ) ); }
float gBond = 1.0;      // 0: bricks one over the other, not moved by half a brick from course to course
void skinAt( float ty, vec2 m, vec2 dx, vec2 dy, float w, vec3 tint, float seed, out vec3 c, out vec3 n, out float ro, out float me ) {
 gAfar = step( 0.045, w ); n = vec3( 0.0, 0.0, 1.0 ); me = 0.0; ro = 0.88; c = tint; vec4 t; vec2 u, a, b, q, id, f; float s = 1.0;
 if ( ty < 3.5 ) {                          // bricks: 8 by 2 2/3 inches with their joint, or 12 inches long; every course moved by half a brick (long ones: by a third)
  vec2 z = ty > 2.5 ? vec2( 0.2985, 0.0677 ) : vec2( 0.2032, 0.0677 ); q = m / z; float row = floor( q.y ); q.x += gBond * ( ty > 2.5 ? row * 0.3333 : mod( row, 2.0 ) * 0.5 ); id = floor( q ); f = q - id; vec2 h = wh2( id + seed * 61.0 ), g = wh2( id.yx * 1.7 + 11.0 );
  if ( g.x > 0.5 ) { f.x = 1.0 - f.x; s = - 1.0; } u = ( floor( h * vec2( 4.0, 12.0 ) ) + f ) / vec2( 4.0, 12.0 ); a = dx / z / vec2( 4.0, 12.0 ); b = dy / z / vec2( 4.0, 12.0 ); t = skC( ${at('brick')}, u, a, b ); n.xy = skN( ${at('brick')}, u, a, b ) * vec2( s, 1.0 );
  float k = clamp( 0.05 / w - 0.35, 0.0, 1.0 ), v = 1.0 + ( g.y - 0.5 ) * 0.34 * k; vec3 hue = mix( vec3( 1.05, 0.985, 0.94 ), vec3( 0.95, 1.0, 1.06 ), fract( g.y * 7.3 ) );
  if ( ty > 1.5 && ty < 2.5 ) { c = tint * mix( 0.90, 1.0, t.a ) * mix( vec3( 1.0 ), vec3( dot( t.rgb, vec3( 0.333 ) ) ), 0.22 ) * ( 1.0 + ( g.y - 0.5 ) * 0.05 * k ); n.xy *= 0.85; ro = 0.62; }
  else { float mo = fract( seed * 5.7 ); vec3 joint = mo < 0.45 ? vec3( 0.36, 0.345, 0.315 ) : mo < 0.75 ? vec3( 0.42, 0.375, 0.30 ) : vec3( 0.17, 0.165, 0.16 ); c = mix( joint * t.rgb, tint * mix( vec3( 1.0 ), t.rgb, 0.85 ) * v * mix( vec3( 1.0 ), hue, k ), t.a ); ro = mix( 0.95, 0.80, t.a ); } }
 else if ( ty < 4.5 ) {                     // blocks of concrete, 16 by 8 inches
  vec2 z = vec2( 0.4064, 0.2032 ); q = m / z; q.x += mod( floor( q.y ), 2.0 ) * 0.5; id = floor( q ); f = ( 0.5 - abs( fract( q ) - 0.5 ) ) * z; vec2 h = wh2( id + seed * 31.0 ); u = m / 0.8 + h; t = skC( ${at('stucco')}, u, dx / 0.8, dy / 0.8 ); n.xy = skN( ${at('stucco')}, u, dx / 0.8, dy / 0.8 ) * 1.4;
  float j = 1.0 - ( 1.0 - wline( q.x * z.x, z.x, 0.005, w ) ) * ( 1.0 - wline( m.y, z.y, 0.005, w ) ); c = tint * t.rgb * ( 0.93 + 0.14 * h.x ) * mix( 1.0, 0.80, j ); vec2 e = fract( q ) - 0.5; n.xy += sign( e ) * vec2( wcov( f.x, 0.0, 0.007, w ), wcov( f.y, 0.0, 0.007, w ) ) * - 0.5 * clamp( 0.004 / w, 0.0, 1.0 ); ro = 0.93; }
 else if ( ty < 6.5 ) {                     // stucco: with sand in it, or rubbed with a float. A big wall has seams in it, and a trowel leaves it slightly wavy
  float l = ty < 5.5 ? ${at('stucco')} : ${at('float')}, z = uSkinS[ int( l ) ]; u = m / z; t = skC( l, u, dx / z, dy / z ); n.xy = skN( l, u, dx / z, dy / z ); c = tint * mix( vec3( 1.0 ), t.rgb, 0.9 ); n.xy += ( texture2D( tNoise, m * 0.11 ).rg - 0.5 ) * 0.07; ro = 0.92;
  float jt = seed < 0.62 ? 3.6576 : 2.7432, jx = wline( m.x, jt, 0.007, w ), jy = wline( m.y - 0.72, 3.35, 0.007, w ), jn = 1.0 - ( 1.0 - jx ) * ( 1.0 - jy ), jk = clamp( 0.007 / w, 0.0, 1.0 ); c *= 1.0 - 0.52 * jn; n.y -= 0.5 * wline( m.y - 0.72 + 0.008, 3.35, 0.004, w ) * jk; n.x += 0.4 * wline( m.x + 0.009, jt, 0.004, w ) * jk; }      // (joints let into it every nine or twelve feet, and at every floor)
 else if ( ty < 7.5 ) {                     // ledge stone: panels of 24 by 6 inches, each another piece of the photograph
  vec2 z = vec2( 0.6096, 0.1524 ); q = m / z; q.x += wh( vec2( floor( q.y ), seed * 17.0 ) ); id = floor( q ); f = ( 0.5 - abs( fract( q ) - 0.5 ) ) * z; vec2 h = wh2( id + seed * 13.0 ); u = fract( q ) * z / 1.5 + h; a = dx / 1.5; b = dy / 1.5; t = skC( ${at('ledge')}, u, a, b ); n.xy = skN( ${at('ledge')}, u, a, b );
  c = tint * t.rgb * ( 0.86 + 0.28 * wh( id + 5.0 ) ) * mix( 1.0, 0.45, max( wline( q.x * z.x, z.x, 0.003, w ), wline( m.y, z.y, 0.003, w ) ) ); ro = 0.86; }
 else if ( ty < 8.5 ) {                     // slabs of limestone, 32 by 16 inches
  vec2 z = vec2( 0.8128, 0.4064 ); q = m / z; q.x += mod( floor( q.y ), 2.0 ) * 0.5; id = floor( q ); f = q - id; vec2 h = wh2( id + seed * 23.0 ); u = ( floor( h * vec2( 5.0, 10.0 ) ) + f ) / vec2( 5.0, 10.0 ); a = dx / z / vec2( 5.0, 10.0 ); b = dy / z / vec2( 5.0, 10.0 ); t = skC( ${at('lime')}, u, a, b ); n.xy = skN( ${at('lime')}, u, a, b );
  c = tint * t.rgb * ( 0.94 + 0.12 * fract( h.x * 17.0 ) ); ro = 0.72; }
 else if ( ty < 9.5 ) {                     // polished granite, 36 by 24 inches
  vec2 z = vec2( 0.9144, 0.6096 ); q = m / z; id = floor( q ); f = ( 0.5 - abs( fract( q ) - 0.5 ) ) * z; vec2 h = wh2( id + seed * 19.0 ); float g = uSkinS[ int( ${at('granite')} ) ]; u = m / g + h; t = skC( ${at('granite')}, u, dx / g, dy / g ); float j = max( wline( m.x, z.x, 0.002, w ), wline( m.y, z.y, 0.002, w ) );
  c = tint * t.rgb * ( 0.92 + 0.16 * h.y ) * mix( 1.0, 0.35, j ); n.xy = ( h - 0.5 ) * 0.006; ro = mix( 0.22, 0.8, j ); }
 else if ( ty < 10.5 ) {                    // glazed tiles, 8 by 4 inches, one over the other
  vec2 z = vec2( 0.2032, 0.1016 ); q = m / z; id = floor( q ); f = ( 0.5 - abs( fract( q ) - 0.5 ) ) * z; vec2 h = wh2( id + seed * 29.0 ); float j = 1.0 - ( 1.0 - wline( m.x, z.x, 0.0016, w ) ) * ( 1.0 - wline( m.y, z.y, 0.0016, w ) ); vec4 z4 = texture2D( tNoise, m * 1.9 + h );
  c = mix( tint * ( 0.84 + 0.32 * h.x ) * ( 0.86 + 0.26 * z4.g ), vec3( 0.42, 0.40, 0.37 ), j ); n.xy = ( ( h - 0.5 ) * 0.035 + ( texture2D( tNoise, m * 0.9 + h.yx ).rg - 0.5 ) * 0.10 ) * ( 1.0 - j ) - sign( fract( q ) - 0.5 ) * vec2( wcov( f.x, 0.0, 0.005, w ), wcov( f.y, 0.0, 0.005, w ) ) * - 0.28 * clamp( 0.004 / w, 0.0, 1.0 ); ro = mix( 0.13, 0.9, j ); }
 else if ( ty < 11.5 ) {                    // boards lapped over each other, painted: each stands out a finger's breadth over the one below and throws a line of shade on it
  float e = fract( seed * 3.1 ) < 0.5 ? 0.178 : 0.127, y = m.y / e, r = floor( y ), g = y - r, h = wh( vec2( r, seed * 41.0 ) ), z = uSkinS[ int( ${at('grain')} ) ]; u = vec2( m.x + h * 7.3, m.y + h * 3.1 ) / z; t = skC( ${at('grain')}, u, dx / z, dy / z ); n.xy = skN( ${at('grain')}, u, dx / z, dy / z ) * 0.8; float k = clamp( 0.03 / w, 0.0, 1.0 );
  float shade = per( m.y, e - 0.011, e, e, w ), edge = per( m.y, 0.0, 0.007, e, w ), butt = wline( m.x + h * 3.66, 3.66, 0.0016, w ); c = tint * t.rgb * ( 0.965 + 0.07 * h ) * ( 1.0 - 0.62 * shade ) * ( 1.0 - 0.30 * edge * k ) * ( 1.0 - 0.6 * butt ); n.y += 0.07 - edge * 0.55 * k; ro = 0.58; }
 else if ( ty < 12.5 ) {                    // upright boards with narrow ones over their seams
  float e = 0.305, x = m.x / e, r = floor( x + 0.5 ), g = ( x - r ) * e, h = wh( vec2( r, seed * 43.0 ) ), z = uSkinS[ int( ${at('grain')} ) ]; u = vec2( m.y + h * 5.1, m.x + h * 2.3 ) / z; t = skC( ${at('grain')}, u, dx.yx / z, dy.yx / z ); n.xy = skN( ${at('grain')}, u, dx.yx / z, dy.yx / z ).yx * 0.8; float k = clamp( 0.03 / w, 0.0, 1.0 ), bat = wcov( g, - 0.024, 0.024, w ), side = wcov( abs( g ), 0.019, 0.026, w ), sh = wcov( abs( g ), 0.024, 0.036, w );
  c = tint * t.rgb * ( 0.965 + 0.07 * h ) * ( 1.0 - 0.34 * sh * k ) * ( 1.0 + 0.03 * bat ); n.x += sign( g ) * side * 0.8 * k; ro = 0.60; }
 else if ( ty < 13.5 ) {                    // shingles of cedar, five inches to the weather, no two of a width
  float e = 0.14, y = m.y / e, r = floor( y ), g = y - r; float x = m.x / 0.155 + wh( vec2( r, seed * 47.0 ) ) * 9.0, i = floor( x ), l = i + 0.35 * wh( vec2( i, r ) ), l2 = i + 1.0 + 0.35 * wh( vec2( i + 1.0, r ) ); if ( x < l ) { l2 = l; i -= 1.0; l = i + 0.35 * wh( vec2( i, r ) ); } vec2 h = wh2( vec2( i, r ) + seed * 53.0 ); float gx = min( x - l, l2 - x ) * 0.155;
  u = vec2( ( floor( h.x * 10.0 ) + 0.12 + 0.70 * fract( ( x - l ) * 0.8 ) ) / 10.0, m.y / 1.13 + h.y ); a = vec2( dx.x * 0.7, dx.y ) / 1.13; b = vec2( dy.x * 0.7, dy.y ) / 1.13; t = skC( ${at('cedar')}, u, a, b ); n.xy = skN( ${at('cedar')}, u, a, b ); float k = clamp( 0.03 / w, 0.0, 1.0 ), jag = 0.010 * ( h.y - 0.5 ) * k, shade = per( m.y, e - 0.012 + jag, e, e, w ), gap = mix( wcov( gx, - 0.002, 0.002, w ), 0.022, smoothstep( 0.03, 0.07, w ) );
  c = tint * mix( vec3( 1.0 ), t.rgb, 0.8 ) * mix( 1.0, 0.74 + 0.52 * h.x, k ) * ( 1.0 - 0.66 * shade ) * ( 1.0 - 0.7 * gap ); n.y += 0.08 - wcov( g * e, 0.0, 0.007, w ) * 0.5 * k; ro = 0.86; }
 else if ( ty < 14.5 ) {                    // cedar, stained: tongue and groove, lying (or standing, where the seed says so)
  bool up = fract( seed * 9.1 ) < 0.35; vec2 p = up ? m : m.yx, px = up ? dx : dx.yx, py = up ? dy : dy.yx; float x = p.x / 0.113, r = floor( x ); vec2 h = wh2( vec2( r, seed * 59.0 ) ); float len = floor( p.y / 3.0 + h.y ); h = wh2( vec2( r + len * 13.0, seed * 59.0 ) ); u = vec2( ( floor( h.x * 10.0 ) + ( x - r ) ) / 10.0, p.y / 1.13 + h.y ); a = px / 1.13; b = py / 1.13; t = skC( ${at('cedar')}, u, a, b ); n.xy = skN( ${at('cedar')}, u, a, b ) * 1.2; if ( ! up ) n.xy = n.yx;
  c = tint * t.rgb * mix( 1.0, 0.78 + 0.44 * h.y, clamp( 0.05 / w, 0.0, 1.0 ) ) * ( 1.0 - 0.5 * wline( p.y + h.y * 3.0, 3.0, 0.0012, w ) ); ro = 0.55; }
 else if ( ty < 16.5 ) {                    // panels: of cement board, painted, four feet by ten, or of sheet metal, larger and smoother; dark open joints between them
  bool mt = ty > 15.5; vec2 z = mt ? vec2( 1.52, 0.76 ) : fract( seed * 6.7 ) < 0.5 ? vec2( 1.2192, 3.048 ) : vec2( 2.438, 0.6096 ); q = m / z; id = floor( q ); f = ( 0.5 - abs( fract( q ) - 0.5 ) ) * z; vec2 h = wh2( id + seed * 37.0 ); float jw = mt ? 0.007 : 0.005, j = 1.0 - ( 1.0 - wline( m.x, z.x, jw, w ) ) * ( 1.0 - wline( m.y, z.y, jw, w ) ), g = uSkinS[ int( ${at('stucco')} ) ];
  if ( mt ) { n.xy = ( h - 0.5 ) * 0.014 + ( texture2D( tNoise, m * 0.23 + h ).rg - 0.5 ) * 0.045; c = tint * ( 0.965 + 0.07 * h.x ); ro = 0.36; me = 0.25; } else { t = skC( ${at('stucco')}, m / g + h, dx / g, dy / g ); n.xy = skN( ${at('stucco')}, m / g + h, dx / g, dy / g ) * 0.22; c = tint * mix( vec3( 1.0 ), t.rgb, 0.35 ) * ( 0.96 + 0.08 * h.x ); ro = 0.66; }
  c *= 1.0 - 0.80 * j; ro = mix( ro, 0.9, j ); me *= 1.0 - j; }
 else if ( ty < 17.5 ) {                    // corrugated sheet
  float p = fract( seed * 8.3 ) < 0.6 ? 0.0678 : 0.0339 * 5.0, x = m.x / p, k = clamp( p * 0.22 / w - 0.3, 0.0, 1.0 ), g = sin( x * 6.2831853 ), sq = p > 0.1 ? clamp( g * 3.0, - 1.0, 1.0 ) : g; n.x = cos( x * 6.2831853 ) * ( p > 0.1 ? 1.2 * smoothstep( 0.5, 0.0, abs( g ) ) : 0.75 ) * k; float sheet = floor( m.x / 0.914 ); c = tint * ( 1.0 + 0.16 * sq * k ) * ( 0.95 + 0.10 * wh( vec2( sheet, floor( m.y / 2.44 ) ) + seed ) ) * ( 1.0 - 0.45 * wline( m.y, 2.44, 0.002, w ) ); ro = 0.38 + 0.12 * texture2D( tNoise, m * 0.7 ).g; me = 0.55; }
 else if ( ty > 18.5 ) {
  if ( ty < 20.5 ) {                        // narrow upright boards, painted, with a groove between them (3 1/2 or 5 1/2 inches); or thin laths side by side with the dark behind them
   bool lath = ty > 19.5; float e = lath ? 0.045 : fract( seed * 3.1 ) < 0.5 ? 0.089 : 0.14, r = floor( m.x / e ), g = m.x - r * e, h = wh( vec2( r, seed * 43.0 ) ), z = uSkinS[ int( ${at('grain')} ) ], k = clamp( 0.02 / w, 0.0, 1.0 ); u = vec2( m.y + h * 5.1, m.x + h * 2.3 ) / z; t = skC( ${at('grain')}, u, dx.yx / z, dy.yx / z ); n.xy = skN( ${at('grain')}, u, dx.yx / z, dy.yx / z ).yx * 0.5;
   if ( lath ) { c = tint * t.rgb * ( 0.88 + 0.24 * h * k + 0.12 * ( 1.0 - k ) ) * mix( 0.22, 1.0, per( m.x, 0.0, 0.032, e, w ) ); n.x += ( wcov( g, 0.025, 0.032, w ) - wcov( g, 0.0, 0.007, w ) ) * 0.6 * k; }
   else { c = tint * t.rgb * ( 0.975 + 0.05 * h ) * ( 1.0 - 0.6 * wline( m.x, e, 0.0022, w ) ); n.x += ( wcov( g, e - 0.006, e, w ) - wcov( g, 0.0, 0.006, w ) ) * 0.5 * k; }
   ro = 0.5; }
  else {                                    // glazed tiles set upright, one over the other: 4 by 12 inches; or 2 inches wide and rounded like flutes, their joints nearly of their own color
   bool st = ty > 21.5; vec2 z = st ? vec2( 0.0508, 0.3048 ) : vec2( 0.1016, 0.3048 ); q = m / z; id = floor( q ); f = fract( q ); vec2 h = wh2( id + seed * 29.0 ); float k = clamp( 0.012 / w, 0.0, 1.0 ), j = 1.0 - ( 1.0 - wline( m.x, z.x, 0.0014, w ) ) * ( 1.0 - wline( m.y, z.y, 0.0014, w ) );
   c = mix( tint * ( 1.0 + ( h.x - 0.5 ) * ( st ? 0.16 : 0.30 ) * k ), mix( vec3( 0.42, 0.40, 0.37 ), tint * 0.55, st ? 1.0 : 0.5 ), j ); n.xy = ( h - 0.5 ) * 0.03 * k; if ( st ) n.x += ( f.x * 2.0 - 1.0 ) * 0.55 * k; ro = mix( st ? 0.34 : 0.15, 0.9, j ); }
 }
 else { float z = uSkinS[ int( ${at('concrete')} ) ]; u = m / z + vec2( seed * 3.0, 0.0 ); t = skC( ${at('concrete')}, u, dx / z, dy / z ); n.xy = skN( ${at('concrete')}, u, dx / z, dy / z ); c = tint * t.rgb; ro = 0.84; }      // concrete, cast in smooth forms
 n.z = sqrt( max( 1.0 - dot( n.xy, n.xy ), 0.04 ) );
}
// what the years leave on it. up: how high over the ground; under: how far below an edge the rain comes off (a coping, a sill), 9 if none is near; k: how readily this surface takes the dirt
vec3 wearAt( vec3 c, vec2 m, vec2 dx, vec2 dy, float up, float under, float k ) {
 vec3 a = textureGrad( tSkinC, vec3( m / vec2( 5.0, 7.5 ), ${at('weather')} ), dx / vec2( 5.0, 7.5 ), dy / vec2( 5.0, 7.5 ) ).rgb, b = textureGrad( tSkinC, vec3( m.yx / 13.7 + 0.37, ${at('weather')} ), dx.yx / 13.7, dy.yx / 13.7 ).rgb; a = pow( a, vec3( 0.4545 ) ) * 1.2; b = pow( b, vec3( 0.4545 ) ) * 1.2;
 float run = clamp( 1.0 - a.r, 0.0, 1.0 ), drip = exp( - max( under, 0.0 ) * 1.1 ) * smoothstep( 0.02, 0.30, run + 0.10 ), foot = exp( - max( up - 0.05, 0.0 ) * 2.6 ) * ( 0.45 + 0.9 * ( 1.0 - b.b ) );
 c *= mix( vec3( 1.0 ), vec3( 0.93, 0.925, 0.90 ) * ( 0.62 + 0.42 * a.g ), 0.55 * k ) * mix( 1.0, 0.30 + 0.75 * b.g, 0.30 * k ); return c * ( 1.0 - k * ( 0.55 * run * ( 0.35 + 1.4 * drip ) ) ) * mix( vec3( 1.0 ), vec3( 0.52, 0.49, 0.44 ), clamp( foot, 0.0, 1.0 ) * 0.62 * k ); }
#endif
`;
  // the same for solid things (PB.as('w_brick')): laid from where they stand in the town, so that the courses of a wall go on round a pier. The numbers after 32 in KIND
  const RO = { painted: 0.62, stucco: 0.92, float: 0.92, granite: 0.25, tile: 0.14, boards: 0.58, battens: 0.6, cedar: 0.55, panel: 0.66, metal: 0.36, ribs: 0.42, bead: 0.5, slat: 0.5, uptile: 0.15, stave: 0.34 }; L.forEach((n, i) => { if (n) KIND['w_' + n] = [32 + i, RO[n] || 0.85, 0]; });
  return { L, of, GLSL, U: SKINS.U, no: n => of[n] || 0 };
})();
