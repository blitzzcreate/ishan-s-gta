// =====================================================================================
// How a room is drawn: its surfaces, the light that was worked out for it beforehand, what shines and what mirrors in it.
//
// A room comes as a pack (53_pack.js). Its light is told three times over, for its lamps, for a sky of brightness 1 outside its windows and for a sun of brightness 1: as a picture that lies
// over everything in it (the light map), and on a grid of points in the air, for whatever moves (what arrives there on each of the six sides of a small cube). What the hour of the day and the
// place in the town make of these three is put together once, into one light map and one grid. In each dot this light is bent by the relief of the surface, the sun comes in through the panes, and
// the room is mirrored by means of a small picture of it all round, taken from its middle.
//
//   INTERIOR.load('cafe')            -> promise of a pack with all that it needs. INTERIOR.drop(pack)
//   INTERIOR.build(pack, { look, name, seed, place })      -> a room: .G to be put into the scene (turned and moved, never mirrored or scaled), .ready (a promise: it can be drawn without a hitch), .free()
//       .part(name)                  something in it that turns or slides: an Object3D whose origin is the hinge
//       .prop(name)                  one more copy of a thing. All copies of it are drawn at once. .copy(id), .near(name, x, y): one that is there already. .hold(copy, object3D): it goes along with that
//       .loose(name)                 one by itself, with meshes of its own (named after what they are made of), for what is eaten or handled close to the eye
//       .show(slot, texture)         puts a picture on a slot. .panes([...]): the glass the sun comes through
//                                    window: true: a room nobody goes into, seen through its glass only: its light half as fine, always in the few pieces that a room is drawn in from afar: a third of the memory. shut: true: no daylight comes in
//   INTERIOR.volume(room or null, hall)    the room whose light falls on everything in it that is not its own: people, the player, food. hall: the outer room that it opens on, if there is one: the same for whatever is in that
//   INTERIOR.photograph(name, look, { slot, eyes, far, y, see: [x0, x1], top, plane })    a room as one sees it from before its open front, for the panes of all those that are not there themselves: five pictures of the plane that lies plane meters
//                                    behind the front, from x0 to x1 and top high, taken by eyes far meters before it. -> a promise of true. INTERIOR.SHOTS: { value: the array, five layers a slot; k: what the square of a color in it is to be multiplied by, W, H, slots }
//   INTERIOR.sees('N1.2')            whether that part of the hall is seen from where the eye is just now (its meshes say which arm they belong to: m.arm; pack.arms: [{ id, box, sees, mid }]). True for all while there is no hall
//   INTERIOR.eye(k), .view(o)        how far the eye has got used to the room (0 street, 1 room); what POST.render is to be told
//   INTERIOR.frame(dt, camera)       once a picture, before it is drawn
//   INTERIOR.shade(array, n)         the soft shadows of people: eight numbers each (from x, y, z, how thick, to x, y, z, how dark)
//   INTERIOR.art[name] = (g, w, h, look, rnd) => ...       paints a picture for the walls
// Lengths in a room: x right, y up, z toward the street (0, 0, 0: on the floor, in the middle of the front, on its inner side).
// =====================================================================================
const INTERIOR = (() => {
  const on = PACKS.on && POST.on, art = {}, all = new Set(), V3 = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), V4 = (x = 0, y = 0, z = 0, w = 0) => new THREE.Vector4(x, y, z, w), lin = c => { const q = C(c); return [q.r, q.g, q.b]; };
  if (!on) return { on, art, load: () => Promise.reject(new Error('no rooms here')), drop() { }, build: () => null, volume() { }, eye() { }, view: o => o, frame() { }, shade() { } };

  // ----------------------------------------------------------------------------- strengths
  // The numbers of the light maps are Blender's, where a room lit as rooms are lit looks right as it is. lamps: what brings them to those of the streets. By day a street is far brighter than any room; in the evening a lit
  // room is the brightest thing in it. gain: how much more light the eye takes in once it is used to the room (at night less: the street outside goes dark). Both together make the same picture inside at every hour, that of
  // Blender's own pictures of the room ("AgX, medium high contrast"), for which the rest is there: stops, con, sat, split, bloom, vig are the picture's settings (12_render.js). dull: a street's picture is set to stronger colors than a room's; from out there those of the room are held back by this. sky, sun: how much of the light outside gets in
  const NPAL = 24, NCAP = 24, CUBE = 256, plain = [[1, 1, 1], [1, 1, 1]], hourOf = (lamps, look, o) => Object.assign({ lamps, look, sky: 1, sun: 1, stops: 1.2, con: 1, sat: 0.9, bloom: 0.045, vig: 0.17, split: plain, dull: 0.78, most: 1.8, deep: 0 }, o);
  const HOURS = { day: hourOf(0.85, 1.23, { sky: 2.8, sun: 1.3 }), sunset: hourOf(2.0, 1.85, { sky: 1.8, sun: 1, bloom: 0.055, deep: 0.1 }), night: hourOf(2.6, 2.05, { bloom: 0.065, vig: 0.2, dull: 1, most: 1.25, deep: 0.22 }) }, gainOf = h => h.look / h.lamps / Math.max(renderer.toneMappingExposure, 0.1), CALM = 0.4, LEVEL = 0.25;      // (CALM: how far an eye goes in taking the light of a room's lamps for white: warm lamps make cream walls, not orange ones. LEVEL: what a white card in the middle of a room is to give off, about; a room with weaker lamps is lifted toward it, though not all the way: it stays the darker one, and at night no more than by a quarter: its corners are meant to be dark. deep: how much harder and darker the picture of a brightly lit room gets when it is dark out, so that its lamps make pools of light in the evening as well)
  const hour = () => HOURS[todName] || HOURS.day;
  // The picture of a hall is not that of a small room, soft and pale: it goes from black to white, in the colors of the street, and with less of a glow, since half of its roof is glass. broad: how much of that there is just now, 0 to 1
  const HALLS = { day: { stops: 1.15, con: 1.28, sat: 1.10, bloom: 0.012, vig: 0.12, ao: 0.85, split: [[0.99, 0.995, 1.015], [1.01, 1.0, 0.99]] }, sunset: { stops: 1.15, con: 1.24, sat: 1.12, bloom: 0.02, vig: 0.15, ao: 0.8, split: [[0.99, 0.99, 1.01], [1.01, 1.0, 0.985]] }, night: { stops: 1.15, con: 1.2, sat: 1.15, bloom: 0.03, vig: 0.17, ao: 0.75, split: [[1.0, 0.99, 1.0], [1.01, 1.0, 0.985]] } }; let broad = 0, shop = 0;      // (shop: in one of its stores, which look the same at every hour)

  // ----------------------------------------------------------------------------- what the shaders share
  const HEAD = `precision highp float; precision highp int; precision highp sampler3D;
uniform mat4 uRoomI;                                          // from the scene into the room
uniform vec3 uBox0, uBox1;                                    // the room, from corner to corner
`;
  // the grid: six blocks one behind the other, for the six sides (+x -x +y -y +z -z)
  const GRID = `
uniform sampler3D tG; uniform vec3 uGA, uGB, uGN;             // where its first point is, one over the way from point to point, how many there are
vec3 six( vec3 g, float f ) { return textureLod( tG, vec3( g.xy, ( f + g.z ) / 6.0 ), 0.0 ).rgb; }
vec3 inGrid( vec3 p ) { return ( clamp( ( p - uGA ) * uGB, vec3( 0.0 ), uGN - 1.0 ) + 0.5 ) / uGN; }
vec3 arrives( vec3 p, vec3 n ) { vec3 g = inGrid( p ), q = n * n; return q.x * six( g, n.x > 0.0 ? 0.0 : 1.0 ) + q.y * six( g, n.y > 0.0 ? 2.0 : 3.0 ) + q.z * six( g, n.z > 0.0 ? 4.0 : 5.0 ); }
`;
  // what is mirrored: the picture of the room all round, looked up where the mirrored ray meets the walls
  const ROUND = `
uniform samplerCube tR; uniform vec4 uRC;                     // xyz: from where it was taken; w: how strong (0 while it is being taken)
vec3 mirrored( vec3 p, vec3 r, float rough ) {
 vec3 a = ( uBox1 - p ) / r, b = ( uBox0 - p ) / r, t = max( a, b ); float k = max( min( min( t.x, t.y ), t.z ), 0.0 );
 return textureLod( tR, p + r * k - uRC.xyz, 6.0 * sqrt( clamp( rough, 0.0, 1.0 ) ) * 0.92 ).rgb * uRC.w;
}
vec2 brdf( float nv, float rough ) { vec4 r = rough * vec4( -1.0, -0.0275, -0.572, 0.022 ) + vec4( 1.0, 0.0425, 1.04, -0.04 ); float a = min( r.x * r.x, exp2( -9.28 * nv ) ) * r.x + r.y; return vec2( -1.04, 1.04 ) * a + r.zw; }
`;
  // the sun, through one of the panes: along the ray toward it. The farther away the frame, the softer its shadow. Whether the street before that pane lies in the sun is asked of the sun's own shadow map
  const SUN = `
uniform vec3 uSD, uSC; uniform vec4 uPane[ ${NPANE * 2} ]; uniform int uPanes; uniform sampler2D tS0, tS1; uniform mat4 uSM0, uSM1, uRoomM; uniform vec4 uSB;
float unpack( vec4 v ) { return dot( v, vec4( 0.99609375 / 16777216.0, 0.99609375 / 65536.0, 0.99609375 / 256.0, 0.99609375 ) ); }
float lit4( sampler2D m, vec2 uv, float z, float size ) { vec2 p = uv * size - 0.5, b = floor( p ), f = p - b; vec4 s; for ( int i = 0; i < 4; i ++ ) s[ i ] = step( z, unpack( texelFetch( m, ivec2( b ) + ivec2( i & 1, i >> 1 ), 0 ) ) ); return mix( mix( s.x, s.y, f.x ), mix( s.z, s.w, f.x ), f.y ); }
float street( vec3 q, float w ) {                               // w: how far apart the readings lie (m)
 vec4 v = uRoomM * vec4( q, 1.0 ); vec3 a = ( uSM0 * v ).xyz; vec2 e = abs( a.xy - 0.5 ); float s = 0.0;
 if ( max( e.x, e.y ) < 0.48 ) { float z = a.z + uSB.x; if ( z > 1.0 ) return 1.0; float d = w * uSB.z; for ( int i = 0; i < 5; i ++ ) { float an = float( i ) * 2.4; s += lit4( tS0, a.xy + d * sqrt( float( i ) / 5.0 ) * vec2( cos( an ), sin( an ) ), z, uSB.w ); } return s * 0.2; }
 a = ( uSM1 * v ).xyz; e = abs( a.xy - 0.5 ); float z = a.z + uSB.y; return max( e.x, e.y ) < 0.49 && z < 1.0 ? lit4( tS1, a.xy, z, uSB.w ) : 1.0;
}
${PANES_GLSL}
float sunIn( vec3 p ) { vec3 q; float w, c = panes( p, uSD, q, w ); return c > 0.0 ? c * street( q + uSD * 0.45, w ) : 0.0; }
`;
  // what stands in the room throws its shadow in the sun as well: a picture of the room as the sun sees it, taken once for each time of day (uS2: into it; uSh: whether there is one, how much is allowed for, how many dots it is wide). People are told by their capsules
  const SHADE = `
uniform highp sampler2D tSh; uniform mat4 uS2; uniform vec4 uSh;
float furniture( vec3 p ) {
 if ( uSh.x < 0.5 ) return 1.0; vec3 a = ( uS2 * vec4( p, 1.0 ) ).xyz; if ( min( a.x, a.y ) < 0.0 || max( max( a.x, a.y ), a.z ) > 1.0 ) return 1.0; vec2 q = a.xy * uSh.z - 0.5, b = floor( q ), f = q - b; float s = 0.0, z = a.z - uSh.y;
 vec4 x = vec4( 1.0 - f.x, 1.0, 1.0, f.x ), y = vec4( 1.0 - f.y, 1.0, 1.0, f.y ); for ( int j = 0; j < 4; j ++ ) for ( int i = 0; i < 4; i ++ ) s += x[ i ] * y[ j ] * step( z, texelFetch( tSh, clamp( ivec2( b ) + ivec2( i - 1, j - 1 ), ivec2( 0 ), ivec2( int( uSh.z ) - 1 ) ), 0 ).r ); return s / 9.0;
}
`;
  // The room's lamps one by one, for what a map of light cannot tell: their glint on varnish, tiles and glass, and which way relief throws its shade. Which of them matter in a place is written on a plan of the
  // floor in squares of half a meter: eight numbers for each. uLampP: where, and how large it is; uLampD: which way it looks, and how wide (the cosine of its edge; below -1: all round); uLampC: its light at
  // one meter, and how soft its edge is
  const NLAMP = 32, BEAMS = `
uniform vec4 uLampP[ ${NLAMP} ], uLampD[ ${NLAMP} ], uLampC[ ${NLAMP} ], uLi; uniform float uLeast; uniform int uBeams; uniform highp sampler2D tLi;      // uLeast: what gives less than this does not count; uBeams: how many fours of lamps are looked at (none on a slow machine); uLi: the corner of the plan, one over the width of a square, how many rows
ivec4 near4( vec3 p, int j ) { ivec2 s = textureSize( tLi, 0 ), c = ivec2( clamp( floor( ( p.xz - uLi.xy ) * uLi.z ), vec2( 0.0 ), vec2( float( s.x - 1 ), uLi.w - 1.0 ) ) ); return ivec4( texelFetch( tLi, ivec2( c.x, c.y + j * int( uLi.w ) ), 0 ) * 255.0 + 0.5 ); }
float beam( int q, vec3 p, out vec3 l, out float d ) { l = uLampP[ q ].xyz - p; d = length( l ); l /= d; return ( uLampD[ q ].w < -1.0 ? 1.0 : smoothstep( uLampD[ q ].w, uLampD[ q ].w + uLampC[ q ].w, - dot( l, uLampD[ q ].xyz ) ) ) / max( d * d, 0.02 ); }
// their glints on a surface that is so rough; and how much of their light falls on it as it lies (dN) and as its relief stands (dn)
vec3 glints( vec3 p, vec3 N, vec3 n, vec3 V, float rough, vec3 F, out float dN, out float dn ) {
 vec3 s = vec3( 0.0 ); dN = dn = 0.0; float soft = 0.85 * ( 1.0 - smoothstep( 0.40, 0.80, rough ) ), a0 = max( rough * rough, 0.0025 ), nv = max( dot( n, V ), 0.04 );
 for ( int j = 0; j < uBeams; j ++ ) { ivec4 L = near4( p, j ); for ( int i = 0; i < 4; i ++ ) {
  int q = L[ i ]; if ( q >= ${NLAMP} ) return s; vec3 l; float d, b = beam( q, p, l, d ); if ( b <= 0.0 ) continue; float y = dot( uLampC[ q ].rgb, vec3( 0.2126, 0.7152, 0.0722 ) ) * b, nl = dot( n, l ), in1 = smoothstep( uLeast, uLeast * 3.0, y ); if ( in1 <= 0.0 ) continue; b *= in1; y *= in1; dN += y * max( dot( N, l ), 0.0 ); if ( nl <= 0.0 ) continue; dn += y * nl; if ( rough > 0.8 ) continue;
  float a = min( a0 + min( uLampP[ q ].w / d * 0.5, 0.3 ), 1.0 ), a2 = a * a; vec3 H = normalize( V + l ); float nh = max( dot( n, H ), 0.0 ), e = nh * nh * ( a2 - 1.0 ) + 1.0, k = 0.5 / max( nl * sqrt( nv * nv * ( 1.0 - a2 ) + a2 ) + nv * sqrt( nl * nl * ( 1.0 - a2 ) + a2 ), 1e-4 );
  s += uLampC[ q ].rgb * ( soft * b * nl * min( a2 / ( e * e ) * k, 2000.0 ) * a0 * a0 / a2 ) * ( F + ( 1.0 - F ) * pow( 1.0 - max( dot( V, H ), 0.0 ), 5.0 ) );
 } } return s;
}
`;
  const VERT = HEAD + `
uniform mat4 modelMatrix, viewMatrix, projectionMatrix; uniform vec3 cameraPosition, uAt, uUV; uniform float uStep; uniform vec4 uPA[ ${NPAL} ], uPB[ ${NPAL} ], uPC[ ${NPAL} ];
in vec4 aP; in vec2 aN, aU, aL; in vec4 aA, aB, aC, aT, aK;      // a corner; and for each copy: three rows that put it into the room, its tile of the light map (or, below 0, where else its light is), its color
out vec3 vP, vN, vV, vC; out vec4 vU; flat out vec4 vM, vS; flat out int vT;
void main() {
 int mi = int( mod( aP.w, 256.0 ) + 0.5 ); float tone = floor( aP.w / 256.0 ) / 255.0; vec4 q = vec4( uAt + uStep * aP.xyz, 1.0 ), A = uPA[ mi ], B = uPB[ mi ], K = uPC[ mi ];
 vec3 n = vec3( aN, 1.0 - abs( aN.x ) - abs( aN.y ) ); if ( n.z < 0.0 ) n.xy = ( 1.0 - abs( n.yx ) ) * vec2( n.x < 0.0 ? -1.0 : 1.0, n.y < 0.0 ? -1.0 : 1.0 );
 vec4 w = modelMatrix * vec4( dot( aA, q ), dot( aB, q ), dot( aC, q ), 1.0 ); vP = ( uRoomI * w ).xyz; vN = mat3( uRoomI ) * ( mat3( modelMatrix ) * vec3( dot( aA.xyz, n ), dot( aB.xyz, n ), dot( aC.xyz, n ) ) );
 vV = ( uRoomI * vec4( cameraPosition, 1.0 ) ).xyz - vP; vU = vec4( ( uUV.xy + uUV.z * aU ) * B.w, aT.z > 0.0 ? aT.xy + aL * aT.zw : vec2( 0.0 ) ); vT = aT.z > 0.0 ? -1 : int( - aT.x - 0.5 );
 vC = A.rgb * mix( vec3( 1.0 ), aK.rgb, K.z ) * ( B.z > 0.0 ? 1.0 : tone ); vM = vec4( A.a, B.x, B.y, B.z * tone ); vS = K; gl_Position = A.a < 0.0 ? vec4( 2.0, 2.0, 2.0, 1.0 ) : projectionMatrix * ( viewMatrix * w );      // (below 0: the shape of a flame. Flames are alive here: living)
}`;
  // ----------------------------------------------------------------------------- everything that light does not go through
  // vM: roughness, metal, lacquer, its own light. vS: relief, what sort it is (1 cloth, 2 leaves, 3 lamp shades and wax), -, only the relief of the picture
  const FRAG = HEAD + GRID + ROUND + SUN + SHADE + BEAMS + `
uniform sampler2D tC, tN, tL, tK, tNoise; uniform vec4 uHas; uniform vec3 uOutC, uOut0, uOut1, uOut2; uniform vec3 uGlowK; uniform float uExpo, uTime, uDull, uMirs, uTake, uSeen; uniform vec4 uCap[ ${NCAP * 2} ]; uniform int uCaps;      // uHas: whether there is a picture of its color, of its relief, holes in it; w: how it goes into the picture's own mirrors
in vec3 vP, vN, vV, vC; in vec4 vU; flat in vec4 vM, vS; flat in int vT; layout( location = 0 ) out vec4 o;
vec3 cube( vec3 n ) { vec3 q = n * n; return q.x * texelFetch( tK, ivec2( n.x > 0.0 ? 0 : 1, vT - 1 ), 0 ).rgb + q.y * texelFetch( tK, ivec2( n.y > 0.0 ? 2 : 3, vT - 1 ), 0 ).rgb + q.z * texelFetch( tK, ivec2( n.z > 0.0 ? 4 : 5, vT - 1 ), 0 ).rgb; }
float lum( vec3 c ) { return dot( c, vec3( 0.2126, 0.7152, 0.0722 ) ); }
vec3 knee( vec3 c, float most ) { return c * most / ( most + lum( c ) * uSeen ); }      // (as an eye that looks at a lamp shade sees it: bright, but not without a form. uSeen: the exposure of the picture; most: how bright it gets in it at the utmost)
// people standing by: how much of the light round about they keep off
float people( vec3 p, vec3 n ) {
 float s = 1.0; for ( int i = 0; i < uCaps; i ++ ) { vec4 a = uCap[ i * 2 ], b = uCap[ i * 2 + 1 ]; vec3 e = b.xyz - a.xyz, f = p - a.xyz; vec3 d = a.xyz + e * clamp( dot( f, e ) / max( dot( e, e ), 1e-5 ), 0.0, 1.0 ) - p; float l = dot( d, d ), r = a.w * a.w; if ( l > r * 60.0 ) continue;
  s *= 1.0 - b.w * r / max( l, r ) * ( 0.22 + 0.70 * max( dot( n, d ) / sqrt( max( l, 1e-6 ) ), 0.0 ) ) * smoothstep( 60.0, 20.0, l / r ); } return s;
}
// and of the sun: a capsule in the way of the ray toward it. The farther away it is, the softer its shadow
float standing( vec3 p, vec3 s ) {
 float o = 1.0; for ( int i = 0; i < uCaps; i ++ ) { vec4 a = uCap[ i * 2 ], b = uCap[ i * 2 + 1 ]; vec3 d = b.xyz - a.xyz, r = a.xyz - p; float dd = dot( d, d ), ds = dot( d, s ), rd = dot( r, d ), rs = dot( r, s ), k = max( dd - ds * ds, 1e-5 ), u = clamp( ( ds * rs - rd ) / k, 0.0, 1.0 ), v = max( rs + ds * u, 0.0 ); vec3 q = r + d * u - s * v; float l = length( q ), e = 0.012 + v * 0.010; if ( v > 0.0 ) o *= smoothstep( a.w - e, a.w + e, l ); } return o;
}
void main() {
 vec4 t = uHas.x > 0.5 ? texture( tC, vU.xy ) : vec4( 1.0 ); if ( uHas.z > 0.5 && t.a < 0.5 ) discard;
 vec3 c = vC * ( vS.w > 0.5 ? vec3( 1.0 ) : t.rgb ), N = normalize( gl_FrontFacing ? vN : - vN ), V = normalize( vV ), n = N; float rough = vM.x, metal = vM.y, sort = vS.y;
 if ( vM.w > 0.0 && uHas.x < 0.5 ) { if ( uTake > 0.5 ) { ivec4 L = near4( vP, 0 ); for ( int i = 0; i < 4; i ++ ) if ( L[ i ] < ${NLAMP} && distance( uLampP[ L[ i ] ].xyz, vP ) < 0.13 ) c *= 0.12; } o = vec4( min( arrives( vP, N ) * 0.6 * uExpo + knee( c * vM.w * uGlowK * ( sort > 2.5 ? 1.0 : 0.62 + 0.38 * clamp( dot( N, V ), 0.0, 1.0 ) ), sort > 2.5 ? 3.0 : 4.5 ) * uExpo, vec3( 48.0 ) ), 1.0 ); return; }      // it shines by itself, and is white glass when it is switched off (a picture that shines, a lit board or a paper lamp, is lit as well: below)
 if ( uHas.y > 0.5 ) {                                        // the relief: how the picture lies on the surface is told by how both change from dot to dot
  vec3 m = texture( tN, vU.xy ).rgb; rough *= uHas.y > 1.5 ? t.a : m.z; vec2 b = ( m.xy * 2.0 - 1.0 ) * vS.x; vec3 q0 = dFdx( vP ), q1 = dFdy( vP ); vec2 s0 = dFdx( vU.xy ), s1 = dFdy( vU.xy ); vec3 T = cross( q1, N ) * s0.x + cross( N, q0 ) * s1.x, B = cross( q1, N ) * s0.y + cross( N, q0 ) * s1.y; float d = max( dot( T, T ), dot( B, B ) );
  if ( d > 0.0 ) n = normalize( ( T * b.x + B * b.y ) * inversesqrt( d ) + N * sqrt( max( 1.0 - dot( b, b ), 0.05 ) ) );
 }
 if ( vT != 0 ) {                                              // finer than any picture: a grain, so that close by nothing looks like a photograph blown up; and the traces that hands and cloths leave on what shines
  vec3 a = abs( N ); vec2 m = a.y > a.x && a.y > a.z ? vP.xz : a.x > a.z ? vP.zy : vP.xy; vec4 k = texture( tNoise, m * 2.7 ), w = texture( tNoise, m * 0.7 + 0.31 ); float g = k.a - 0.5;
  c *= 1.0 + g * 0.09 * ( 1.0 - metal ); rough *= 1.0 + g * 0.22; rough += smoothstep( 0.42, 0.78, w.g * 0.62 + k.r * 0.38 ) * 0.11 * ( 1.0 - smoothstep( 0.22, 0.5, rough ) );
 }
 float nv = dot( n, V ); if ( nv < 0.04 ) { n = normalize( n + V * ( 0.04 - nv ) ); nv = 0.04; }
 { vec3 g = max( abs( dFdx( N ) ), abs( dFdy( N ) ) ); rough = clamp( max( rough, 0.045 ) + min( max( max( g.x, g.y ), g.z ), 0.35 ), 0.0, 1.0 ); }
 vec3 F = mix( vec3( 0.04 ), c, metal ), spark = vec3( 0.0 ); float dN = 0.0, dn = 0.0; if ( ! ( vT == 0 && vP.z > uBox1.z + 0.12 ) ) spark = glints( vP, N, vM.z > 0.0 ? N : n, V, vM.z > 0.0 ? 0.10 : rough, vM.z > 0.0 ? vec3( 0.04 ) : F, dN, dn );
 // the light that arrives: from the map, or from the grid (or, for a small thing, from its own six sides). It is bent by the relief the way the light in the air there differs between the two directions
 vec3 g = inGrid( vP ), q = N * N, X = six( g, N.x > 0.0 ? 0.0 : 1.0 ), Y = six( g, N.y > 0.0 ? 2.0 : 3.0 ), Z = six( g, N.z > 0.0 ? 4.0 : 5.0 ), air = q.x * X + q.y * Y + q.z * Z, E;
 if ( vT < 0 ) { E = texture( tL, vU.zw ).rgb; if ( uHas.y > 0.5 ) { vec3 w = max( n * sign( N ), 0.0 ); w *= w; E *= mix( clamp( lum( w.x * X + w.y * Y + w.z * Z ) / max( lum( air ), 1e-5 ), 0.25, 2.5 ), clamp( dn / max( dN, 1e-5 ), 0.15, 2.5 ), clamp( dN / max( lum( E ), 1e-5 ), 0.0, 0.85 ) ); } }
 else E = vT == 0 ? arrives( vP, n ) : cube( n );
 bool gone = vT == 0 && vP.z > uBox1.z + 0.12; if ( gone ) E = n.y > 0.0 ? mix( uOut1, uOut2, n.y ) : mix( uOut1, uOut0, - n.y );      // (something carried out into the street: what comes from above, from the side and from below)
 float open = clamp( lum( E ) / max( lum( air ), 1e-5 ), 0.08, 1.15 );                   // how much of what is mirrored gets here at all: about as much as of the light
 if ( uCaps > 0 ) { float s = people( vP, N ); E *= s; open *= s; }
 vec3 sun = vec3( 0.0 ); float ns = dot( n, uSD ); if ( gone ) { open = 0.6; if ( ns > 0.0 && uOutC.r > 0.0 ) sun = uOutC * street( vP + N * 0.02, 0.02 ); } else if ( uSC.r + uSC.g > 0.0 && ( ns > 0.0 || sort > 1.5 ) ) { sun = uSC * sunIn( vP + N * 0.004 ); if ( sun.r > 0.0 ) { sun *= furniture( vP + N * 0.012 ); if ( uCaps > 0 ) sun *= standing( vP, uSD ); } }
 vec3 D = c * ( 1.0 - metal ), L = E + sun * max( ns, 0.0 ), back = vec3( 0.0 );
 if ( sort > 1.5 ) back = ( arrives( vP, - n ) + sun * max( - ns, 0.0 ) * 0.8 ) * ( sort > 2.5 ? vec3( 1.0, 0.86, 0.66 ) : vec3( 1.0, 1.1, 0.42 ) ) * 0.45;      // leaves, shades: light from the other side comes through
 vec3 h = D * ( L + back ); vec2 ab = brdf( nv, rough ); vec3 r = reflect( - V, n ); r = normalize( mix( r, n, rough * rough ) );
 vec3 M = gone ? mix( uOut0, uOut2, smoothstep( -0.3, 0.5, r.y ) ) : mirrored( vP, r, rough ) * open; M = mix( M, E, smoothstep( 0.12, 0.65, rough ) * 0.85 ); vec3 S = M * ( F * ab.x + ab.y ), G = spark * min( open, 1.0 ) * ( 1.0 - uTake );      // (the rougher it is, the more what it mirrors is simply the light that arrives there: brushed steel in a white kitchen is not to look like the dining room. S: what it mirrors; G: the glints of lamps and sun)
 if ( sort > 0.5 && sort < 1.5 ) { float rim = pow( 1.0 - nv, 3.0 ); h += D * L * rim * 0.55 + lum( L ) * rim * 0.035; S *= 0.35; }      // cloth: the fibers along its edge catch the light
 if ( sun.r > 0.0 && ns > 0.0 ) { vec3 H = normalize( V + uSD ); float a = max( rough * rough, 0.004 ), a2 = a * a, nh = max( dot( n, H ), 0.0 ), d = nh * nh * ( a2 - 1.0 ) + 1.0, k = 0.5 / max( ns * sqrt( nv * nv * ( 1.0 - a2 ) + a2 ) + nv * sqrt( ns * ns * ( 1.0 - a2 ) + a2 ), 1e-4 ); G += sun * ns * min( a2 / ( d * d ) * k, 60.0 ) * ( F + ( 1.0 - F ) * pow( 1.0 - max( dot( V, H ), 0.0 ), 5.0 ) ); }
 if ( vM.z > 0.0 ) { vec2 e = brdf( max( dot( N, V ), 0.04 ), 0.08 ); float f = ( 0.04 * e.x + e.y ) * vM.z; h *= 1.0 - f; S = S * ( 1.0 - f ) + mirrored( vP, reflect( - V, N ), 0.08 ) * open * f; }      // lacquer: a second, smooth skin on top
 float even = vM.x; if ( uHas.y > 1.5 ) even *= texture( tC, vU.xy, 5.0 ).a; else if ( uHas.y > 0.5 ) even *= texture( tN, vU.xy, 5.0 ).z; float shiny = uMirs * uHas.w * smoothstep( 0.94, 0.985, N.y ) * ( 1.0 - smoothstep( 0.10, 0.75, vM.z > 0.0 ? 0.12 : even ) );      // a floor, a table top: what they mirror is found in the picture itself, and put in there (12_render.js), where that is done
 h += S * ( 1.0 - shiny ) + G + ( vM.w > 0.0 ? knee( c * vM.w * uGlowK, 3.0 ) : vec3( 0.0 ) ); h = mix( vec3( lum( h ) ), h, uDull ); o = vec4( min( h * uExpo, vec3( 48.0 ) ), 1.0 - shiny );      // (uDull: HOURS)
}`;
  // ----------------------------------------------------------------------------- glass: hardly there but for what it mirrors, and for its edges, where one looks through a lot of it. What it lets through is told by the
  // alpha, what it adds by the color. vM.x: how rough (frosted); vS.y: 1 a flat pane, which has no such edges
  const PANE = HEAD + GRID + ROUND + SUN + BEAMS + `
uniform float uExpo; uniform vec3 uGlowK; float lum( vec3 c ) { return dot( c, vec3( 0.2126, 0.7152, 0.0722 ) ); } in vec3 vP, vN, vV, vC; in vec4 vU; flat in vec4 vM, vS; flat in int vT; layout( location = 0 ) out vec4 o;
void main() {
 vec3 N = normalize( gl_FrontFacing ? vN : - vN ), V = normalize( vV ), C = clamp( vC, 0.0, 1.0 ); float nv = clamp( dot( N, V ), 0.02, 1.0 ), rough = clamp( vM.x, 0.02, 1.0 ), e = 1.0 - nv, F = 0.04 + 0.96 * pow( e, 5.0 ), flatly = max( vS.y, 1.0 - smoothstep( 5.0, 16.0, length( fwidth( vN ) ) / max( length( fwidth( vP ) ), 1e-5 ) ) ), misty = smoothstep( 0.08, 0.6, rough ); F = mix( F, min( F, 0.20 ), flatly );      // (flatly: a pane or a case, not a tumbler, by how sharply it is bent: 1 over its radius. Seen from the side a pane is a mirror; but what it mirrors here is a blurred picture, and much of that lies on what is behind it like a veil)
 vec3 R = mirrored( vP, reflect( - V, N ), rough ), E = arrives( vP, N ), B = arrives( vP, - N ), T = pow( C, vec3( mix( 0.5 + 0.9 * e, 1.0, flatly ) ) ); float dye = 1.0 - max( C.r, max( C.g, C.b ) ) + ( max( C.r, max( C.g, C.b ) ) - min( C.r, min( C.g, C.b ) ) ); dye = max( dye - 0.12, 0.0 ) / 0.88; float edge = ( 1.0 - flatly ) * smoothstep( 0.45, 1.0, e );
 float sun = 0.0; if ( uSC.r + uSC.g > 0.0 ) { vec3 H = normalize( V + uSD ); float nh = max( dot( N, H ), 0.0 ), a = max( rough * rough, 0.0025 ), d = nh * nh * ( a * a - 1.0 ) + 1.0; if ( nh > 0.9 ) sun = min( a * a / ( d * d ) * 0.08, 40.0 ) * sunIn( vP ); }
 float dN, dn; vec3 w = fwidth( N ), spark = glints( vP, N, N, V, clamp( rough + max( max( w.x, w.y ), w.z ) * 0.5, 0.03, 1.0 ), vec3( 0.04 ), dN, dn );
 vec3 behind = mirrored( vP, refract( - V, N, 0.80 ), max( rough, 0.10 ) ), milk = E * 0.55 + B * 0.45; milk *= T * min( 1.0, 1.1 * lum( uGlowK ) / max( lum( milk ), 1e-5 ) );      // (no more than a white card in good light: right beside a lamp the air is full of light, and glass still is not)

 float hides = clamp( edge * 0.36 + dye * 0.62 + misty * 0.72, 0.0, 0.96 ); vec3 body = mix( behind * T * ( 0.72 + 0.28 * nv ), milk, max( misty, dye * 0.35 ) ) * hides;
 o = vec4( min( ( R * F * mix( 1.0, 1.35, flatly ) + body * ( 1.0 - F ) + uSC * sun + spark ) * uExpo, vec3( 48.0 ) ), 1.0 - ( 1.0 - hides ) * ( 1.0 - F ) );
}`;

  // ----------------------------------------------------------------------------- a mirror: the room as it is seen from behind the glass (uOn 1), or, for all but the one that is looked at, out of the picture of the room all round
  const GLASSY = HEAD + ROUND + `
uniform sampler2D tM; uniform mat4 uMM; uniform vec2 uMV; uniform float uOn, uExpo, uRound, uArch, uThin; uniform vec2 uWH; in vec3 vP, vN, vV, vC; in vec4 vU; flat in vec4 vM, vS; flat in int vT; layout( location = 0 ) out vec4 o;
void main() {
 vec3 N = normalize( vN ), V = normalize( vV ); if ( uThin > 0.5 ) { float F = 0.04 + 0.96 * pow( 1.0 - clamp( dot( N, V ), 0.0, 1.0 ), 5.0 ); vec4 m = uMM * vec4( vP, 1.0 ); vec3 w = uOn > 0.5 ? texture( tM, clamp( m.xy / m.w, vec2( 0.0005 ), uMV ) ).rgb : mirrored( vP, reflect( - V, N ), 0.02 ) * uExpo; o = vec4( min( w * 2.0 * F / ( 1.0 + F ), vec3( 48.0 ) ), 0.0 ); return; }      // (the glass of a window: what it mirrors comes on top of what is seen through it)
 vec2 q = min( vU.xy, 1.0 - vU.xy ) * uWH, rd = vU.xy * 2.0 - 1.0; float e = min( q.x, q.y ); if ( uRound > 0.5 ) { float l = length( rd ); if ( l > 1.0 ) discard; e = ( 1.0 - l ) * uWH.x * 0.5; } bool arch = uArch > 0.0 && vU.y * uWH.y > uWH.y - uArch; vec2 ad = vec2( rd.x, 1.0 - ( 1.0 - vU.y ) * uWH.y / max( uArch, 1e-3 ) ); if ( arch ) { float l = length( ad ); if ( l > 1.0 ) discard; e = ( 1.0 - l ) * min( uWH.x * 0.5, uArch ); } float bev = 1.0 - smoothstep( 0.0165, 0.0185, e ); vec3 c;      // (its edge is ground at a slant, a finger wide, and shows something a little to the side)
 vec2 sl = uRound > 0.5 ? - rd / max( length( rd ), 1e-3 ) : arch ? - ad / max( length( ad ), 1e-3 ) : q.x < q.y ? vec2( vU.x < 0.5 ? 1.0 : -1.0, 0.0 ) : vec2( 0.0, vU.y < 0.5 ? 1.0 : -1.0 );
 if ( uOn > 0.5 ) { vec4 m = uMM * vec4( vP, 1.0 ); vec2 u = m.xy / m.w + sl * bev * 0.035 * uMV; c = texture( tM, clamp( u, vec2( 0.0005 ), uMV ) ).rgb; } else c = mirrored( vP, normalize( reflect( - V, N ) + ( cross( vec3( 0.0, 1.0, 0.0 ), N ) * sl.x + vec3( 0.0, sl.y, 0.0 ) ) * bev * 0.12 ), 0.0 ) * uExpo;
 c *= vec3( 0.90, 0.925, 0.915 ); float line = smoothstep( 0.0025, 0.0, abs( e - 0.0175 ) ); c = c * ( 1.0 - 0.25 * line ) + 0.012 * bev; o = vec4( min( c, vec3( 48.0 ) ), 1.0 );
}`;

  // ----------------------------------------------------------------------------- numbers and pictures on their way to the graphics card
  const half = (() => { const f = new Float32Array(1), i = new Int32Array(f.buffer); return v => { f[0] = v; const x = i[0], s = x >> 16 & 0x8000, e = (x >> 23 & 255) - 112, m = x >> 13 & 1023; return e <= 0 ? s : e > 30 ? s | 0x7bff : s | e << 10 | m; }; })();
  const tiny = (r, g, b, a) => { const t = new THREE.DataTexture(new Uint8Array([r, g, b, a]), 1, 1, THREE.RGBAFormat); t.needsUpdate = true; return t; }, WHITE = tiny(255, 255, 255, 255), GREY = tiny(128, 128, 255, 255), EVEN = tiny(128, 128, 128, 255), DULL = tiny(112, 106, 98, 255), NOLAMP = tiny(255, 255, 255, 255);      // (the last: the light of a room whose light has not been worked out yet)
  const soft = (t, o = {}) => Object.assign(t, { generateMipmaps: false, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter, needsUpdate: true }, o);
  const box3 = (a, nx, ny, nz) => { const t = new THREE.DataTexture3D(a, nx, ny, nz); t.format = THREE.RGBAFormat; t.type = THREE.HalfFloatType; return soft(t, { unpackAlignment: 1 }); }, NOGRID = box3(new Uint16Array(4 * 6).fill(half(0.3)), 1, 1, 6);
  function picture(bm, srgb) {
    const t = new THREE.Texture(bm); Object.assign(t, { flipY: false, wrapS: THREE.RepeatWrapping, wrapT: THREE.RepeatWrapping, minFilter: THREE.LinearMipmapLinearFilter, anisotropy: Math.min(8, MAXANISO), needsUpdate: true }); if (srgb) t.internalFormat = 'SRGB8_ALPHA8'; t.onUpdate = () => { if (bm.close) bm.close(); t.onUpdate = null; }; return t;
  }
  const tex = (pack, i, srgb) => { if (i === undefined || i === null || !pack.pics[i]) return null; const T = pack.tx || (pack.tx = [], (pack.gone = pack.gone || []).push(() => { for (const t of pack.tx) if (t) t.dispose(); pack.tx = null; }), pack.tx); return T[i] || (T[i] = picture(pack.pics[i], srgb)); };

  // the two pictures of a surface -> [color, relief, whether they are pressed]. Shared by all who use the pack; made when they are first wanted
  function pair(host, c, n, holes) {
    const k = c + ' ' + n, old = host.pairs && host.pairs.get(k); if (old) return old; const A = tex(host, c, true), B = tex(host, n, false); if (!PRESS || holes || !A || !B || host.pics[c].width !== host.pics[n].width || host.pics[c].height !== host.pics[n].height) return { a: { value: A }, b: { value: B }, on: false };
    const T = host.pairs || (host.pairs = new Map(), host.gone.push(() => { for (const q of host.pairs.values()) if (q.on) { q.a.value.dispose(); q.b.value.dispose(); } host.pairs = null; }), host.pairs), [w, h] = [host.pics[c].width, host.pics[c].height]; let q; T.set(k, q = { a: { value: A }, b: { value: B }, on: false, wait: null });      // (wait: who has to be told when they are pressed: only numbers of theirs, or a room that has long gone would be kept by them)
    if ((w & w - 1) || (h & h - 1) || w < 16 || h < 16 || w > 1024 || h > 1024) return q; q.wait = [];
    job(() => { if (host.tx) renderer.initTexture(A); }); job(() => { if (host.tx) renderer.initTexture(B); }); let X = null; for (const k of [0, 1]) { job(() => { if (!host.tx) return; if (!X) X = [0, 1].map(k => PRESS.begin(k, A, B, w, h)); X[k].step(0); }); job(() => { if (host.tx && X) X[k].step(1); }); job(() => { if (host.tx && X) for (let l = 2; l < X[k].n; l++) X[k].step(l); }); }
    job(() => { if (!host.tx || !X) return; q.a.value = X[0].done(); q.b.value = X[1].done(); q.on = true; for (const has of q.wait) has.y = 2; q.wait = null; A.dispose(); B.dispose(); host.tx[c] = host.tx[n] = null; }); return q;
  }

  // work that has to be done here is done in small pieces, a few of them for each picture
  const jobs = []; const job = (f, room) => { jobs.push({ f, room }); }; function work(ms) { if (jobs.length && asked && !asked.ready()) return; if (jobs.length && asked) asked.take(); const t = performance.now(); while (jobs.length && performance.now() - t < ms) { const j = jobs.shift(); if (j.room && j.room.dead) continue; if (j.f() === 'wait') { jobs.unshift(j); return; } } }

  // ----------------------------------------------------------------------------- shapes. The corners are shared by all rooms a thing stands in; its copies are a room's own
  const SHARE = ['aP', 'aN', 'aU', 'aL'];
  function corners(m) { if (m.at4) return m.at4; const a = (x, n, nrm) => new THREE.BufferAttribute(x, n, nrm); return m.at4 = { n: 0, aP: a(m.P, 4), aN: a(m.N, 2, true), aU: a(m.U, 2), aL: a(m.L || new Uint16Array(m.n * 2), 2, true), index: a(m.I, 1) }; }
  function shape(m, inst) { const g = new THREE.InstancedBufferGeometry(), c = corners(m); g.of = c; g.lone = inst === ONE; c.n++; for (const k of SHARE) g.setAttribute(k, c[k]); g.setIndex(c.index); for (const k in inst) g.setAttribute(k, inst[k]); return g; }
  function letGo(g) { if (g.of && --g.of.n > 0) { for (const k of SHARE) g.deleteAttribute(k); g.setIndex(null); } if (g.lone) for (const k in ONE) g.deleteAttribute(k); if (g.heap) for (const k of ['aA', 'aB', 'aC']) g.deleteAttribute(k); g.dispose(); }      // (the graphics card keeps the corners as long as there is somebody who uses them)
  const rows = (n) => ({ aA: new THREE.InstancedBufferAttribute(new Float32Array(n * 4), 4), aB: new THREE.InstancedBufferAttribute(new Float32Array(n * 4), 4), aC: new THREE.InstancedBufferAttribute(new Float32Array(n * 4), 4), aT: new THREE.InstancedBufferAttribute(new Float32Array(n * 4), 4), aK: new THREE.InstancedBufferAttribute(new Uint8Array(n * 4).fill(255), 4, true) });
  const setRow = (I, i, e) => { I.aA.array.set([e[0], e[4], e[8], e[12]], i * 4); I.aB.array.set([e[1], e[5], e[9], e[13]], i * 4); I.aC.array.set([e[2], e[6], e[10], e[14]], i * 4); for (const k of ['aA', 'aB', 'aC']) I[k].needsUpdate = true; };
  const ONE = rows(1); setRow(ONE, 0, new THREE.Matrix4().elements); ONE.aT.array.set([0, 0, 1, 1]);
  const placed = c => { const m = new THREE.Matrix4(); if (c.m) return m.set(...c.m, 0, 0, 0, 1); const a = (180 - c.h) * D2R, s = c.s || 1; return m.makeRotationY(a).scale(_v.set(s, s, s)).setPosition(...c.at); };

  // ----------------------------------------------------------------------------- what things are made of
  const SORT = { cloth: 1, leaf: 2, shade: 3, wax: 3 }, sortOf = q => SORT[q.sort] || (/^(cloth|linen|velvet|fabric|wool|cotton|felt|carpet|rug|curtain)/.test(q.lib || q.name || '') ? 1 : 0);
  // one entry of a pack's list of materials, as a look wants it. A slot may name others to follow: 'front|wood' is the front of the bar, and goes with the wood where a look says nothing of it
  function dressed(q, look) { const k = look && q.slot && q.slot.split('|').find(k => look[k] !== undefined); if (!k) return q; const w = look[k]; return typeof w === 'string' ? Object.assign({}, q, { color: w }) : Object.assign({}, q, { size: 1 }, w, { color: w.color || w.tint || '#ffffff' }); }
  const lettersOnly = (q, l) => q.show === 'name' ? !(l && l.nameBack) : !!(q.show && l && l[q.show] && l[q.show].text !== undefined && !l[q.show].back);      // (words without a ground: only the letters are drawn)
  const paneLike = q => q.pane || /pane|window/.test(q.name || ''), dense = (U, two) => new THREE.RawShaderMaterial({ glslVersion: THREE.GLSL3, uniforms: U, vertexShader: VERT, fragmentShader: FRAG, side: two ? THREE.DoubleSide : THREE.FrontSide });
  const clear = U => new THREE.RawShaderMaterial({ glslVersion: THREE.GLSL3, uniforms: U, vertexShader: VERT, fragmentShader: PANE, transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: THREE.CustomBlending, blendEquation: THREE.AddEquation, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor, blendSrcAlpha: THREE.ZeroFactor, blendDstAlpha: THREE.OneFactor });
  // the shade under a plate or a glass: a ring that lies on the table round its foot, as dark as each of its corners says (its tone: 1 none)
  const shade = U => new THREE.RawShaderMaterial({ glslVersion: THREE.GLSL3, uniforms: U, vertexShader: VERT.replace('A.a < 0.0 ?', 'A.a < 0.0 || aK.w < 0.5 ?'), fragmentShader: 'precision highp float; in vec3 vC; layout( location = 0 ) out vec4 o; void main() { o = vec4( 0.0, 0.0, 0.0, clamp( 1.0 - vC.r, 0.0, 1.0 ) ); }', transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -4, blending: THREE.CustomBlending, blendEquation: THREE.AddEquation, blendSrc: THREE.SrcAlphaFactor, blendDst: THREE.OneMinusSrcAlphaFactor, blendSrcAlpha: THREE.ZeroFactor, blendDstAlpha: THREE.OneFactor });
  function solid(R, pack, m, mats) {
    const L = m.m.map(i => dressed(mats[i], R.look)), q = L[0], A = new Float32Array(NPAL * 4), B = new Float32Array(NPAL * 4), K = new Float32Array(NPAL * 4), from = q.lib ? R.with['mat_' + q.lib] || pack.with && pack.with['mat_' + q.lib] : null, own = q.own !== undefined && pack.own ? pack.own[q.own] : null, src = from || (own ? Object.assign({ pics: pack.pics }, own) : null), host = from || pack;
    L.forEach((w, i) => { if (i >= NPAL) return; const lost = w.lib && !from; A.set([...lin(w.color || '#ffffff'), w.flame ? -1 : w.rough === undefined ? (w.glass ? 0 : lost ? 0.6 : 1) : w.rough], i * 4); B.set([w.metal === undefined ? (from && from.metal) || 0 : w.metal, w.coat || 0, w.glow || 0, 1 / (w.size || (from && from.size) || 1)], i * 4); K.set([w.bump === undefined ? 1 : w.bump, sortOf(w) || (from ? sortOf(from) : 0), w.slot === 'tint' ? 1 : 0, w.flat ? 1 : 0], i * 4); if (w.slot === 'sky') (R.skies || (R.skies = [])).push([A, B, i * 4]); });      // (slot sky: a window that is only told by what shines through it. It follows the hour: relight)
    const P = src && !q.show ? pair(host, src.color, src.nr, q.cut) : null, tC = q.show ? R.slot(q.show, q.w, q.h, q.glow) : P && P.a.value, tN = P && P.b.value, U = Object.assign({ uAt: { value: V3(...m.at) }, uStep: { value: m.step }, uUV: { value: V3(...(m.uvat || [0, 0]), m.uvstep || 0) }, uPA: { value: A }, uPB: { value: B }, uPC: { value: K } }, R.U);
    if (q.contact) return shade(U); if (q.glass) { K[1] = paneLike(q) ? 1 : 0; return clear(U); }
    const has = V4(tC ? 1 : 0, tN ? P.on ? 2 : 1 : 0, q.cut || lettersOnly(q, R.look) ? 1 : 0, 1); if (tN && P.wait) P.wait.push(has); if (q.show) U.uGlowK = R.glowS; Object.assign(U, { tC: q.show ? R.slots.get(q.show) : tC ? P.a : { value: WHITE }, tN: tN ? P.b : { value: GREY }, uHas: { value: has } }); return dense(U, L.some(w => w.two));
  }

  // ---- What of a room stands in the street: a front of its own (parts that are called front, door, door_l, door_r). It has the same surfaces, but it is lit and shadowed like everything else out there, and throws a shadow.
  // aS: roughness, metal, relief, its own light
  // After dark the lamps on such a front light its wall, its name and its door. They are not told in the pack, but they are what glows there: every bulb by itself, strings of small ones a few together, a lit board by how large it is.
  // uFl: where they are (in the scene), uFc: the light of each at one meter
  const NOUT = 12, NOLAMPS = { uFl: { value: new Float32Array(NOUT * 4) }, uFc: { value: new Float32Array(NOUT * 3) }, uFn: { value: 0 } };
  function bulbs(R, m, P, C, S) {      // what glows in one mesh: triangles that lie within a hand of each other are one lamp
    const I = m.I, by = new Map(), [px, py, pz] = m.pivot || [0, 0, 0]; for (let i = 0; i + 2 < I.length; i += 3) {
      const a = I[i], b = I[i + 1], c = I[i + 2], g = Math.min(S[a * 4 + 3], S[b * 4 + 3], S[c * 4 + 3]); if (g < 0.3) continue; const e = [0, 1, 2].map(k => P[b * 3 + k] - P[a * 3 + k]), f = [0, 1, 2].map(k => P[c * 3 + k] - P[a * 3 + k]), A = Math.hypot(e[1] * f[2] - e[2] * f[1], e[2] * f[0] - e[0] * f[2], e[0] * f[1] - e[1] * f[0]) / 2; if (A < 1e-9) continue;
      const q = [0, 1, 2].map(k => (P[a * 3 + k] + P[b * 3 + k] + P[c * 3 + k]) / 3 + [px, py, pz][k]), k = q.map(v => Math.round(v / 0.16)).join(), o = by.get(k) || by.set(k, { p: [0, 0, 0], a: 0, g: 0, c: [0, 0, 0] }).get(k); o.a += A; o.g = Math.max(o.g, g); for (let k = 0; k < 3; k++) { o.p[k] += q[k] * A; o.c[k] += C[a * 3 + k] * A; } }
    for (const o of by.values()) { const y = Math.max(0.2126 * o.c[0] + 0.7152 * o.c[1] + 0.0722 * o.c[2], 1e-9), w = o.g > 1.9 && o.a < 0.12 ? (o.a < 0.004 ? 0.004 : 0.11) : Math.min(o.a / 2, 0.3) * o.g / Math.PI; (R.bulbs || (R.bulbs = [])).push({ p: o.p.map(v => v / o.a), w, c: o.c.map(v => Math.min(v / y, 3)) }); }
  }
  function lampsOut(R) {      // (a front never moves: they are counted once)
    const u = R.outlit; if (!u) return; if (!R.lampsAt) { const L = R.lampsAt = []; for (const b of (R.bulbs || []).sort((p, q) => q.w - p.w)) { const near = L.find(o => Math.hypot(...o.p.map((v, k) => v - b.p[k])) < (b.w < 0.05 ? 1.6 : 0.3)); if (!near) { L.push({ p: b.p.slice(), w: b.w, c: b.c.slice(), most: b.w < 0.05 ? 0.12 : 0.3 }); continue; } const s = near.w + b.w; for (let k = 0; k < 3; k++) { near.p[k] = (near.p[k] * near.w + b.p[k] * b.w) / s; near.c[k] = (near.c[k] * near.w + b.c[k] * b.w) / s; } near.w = s; } for (const o of L) o.w = Math.min(o.w, o.most); L.sort((p, q) => q.w - p.w); L.length = Math.min(L.length, NOUT); }
    const k = todName === 'night' ? 1 : todName === 'sunset' ? 0.5 : 0; u.uFn.value = k ? R.lampsAt.length : 0; R.lampsAt.forEach((o, i) => { const q = V3(...o.p).applyMatrix4(R.G.matrixWorld); u.uFl.value.set([q.x, q.y, q.z, 0.02], i * 4); u.uFc.value.set(o.c.map(v => v * o.w * k), i * 3); });
  }
  const OUTER = /^(front|door|door_[lr])$/;
  function outer(R, pack, m) {
    const L = m.m.map(i => dressed(pack.mats[i], R.look)), q = L[0], from = q.lib ? R.with['mat_' + q.lib] : null, own = q.own !== undefined && pack.own ? pack.own[q.own] : null, src = from || (own ? Object.assign({ pics: pack.pics }, own) : null), n = m.n, n1 = 1 / (m.N.BYTES_PER_ELEMENT === 1 ? 127 : 32767), P = new Float32Array(n * 3), N = new Float32Array(n * 3), U = new Float32Array(n * 2), C = new Float32Array(n * 3), S = new Float32Array(n * 4), [ux, uy] = m.uvat || [0, 0], us = m.uvstep || 0;
    const pal = L.map(w => ({ c: lin(w.color || '#ffffff'), r: w.rough === undefined ? (w.lib && !from ? 0.6 : 1) : w.rough, m: w.metal === undefined ? (from && from.metal) || 0 : w.metal, b: w.bump === undefined ? 1 : w.bump, g: w.glow || 0, s: 1 / (w.size || (from && from.size) || 1) }));
    for (let j = 0; j < n; j++) {
      const w = m.P[j * 4 + 3], k = pal[w & 255] || pal[0], t = (w >> 8) / 255, a = m.N[j * 2] * n1, b = m.N[j * 2 + 1] * n1, h = 1 - Math.abs(a) - Math.abs(b), x = h < 0 ? (1 - Math.abs(b)) * (a < 0 ? -1 : 1) : a, y = h < 0 ? (1 - Math.abs(a)) * (b < 0 ? -1 : 1) : b, l = 1 / Math.hypot(x, y, h);
      for (let c = 0; c < 3; c++) { P[j * 3 + c] = m.at[c] + m.step * m.P[j * 4 + c]; C[j * 3 + c] = k.c[c] * (k.g ? 1 : t); } N.set([x * l, y * l, h * l], j * 3); U.set([(ux + us * m.U[j * 2]) * k.s, (uy + us * m.U[j * 2 + 1]) * k.s], j * 2); S.set([k.r, k.m, k.b, k.g * t], j * 4);
    }
    if (R.street) { if (!R.outlit) R.outlit = { uFl: { value: new Float32Array(NOUT * 4) }, uFc: { value: new Float32Array(NOUT * 3) }, uFn: { value: 0 } }; if (pal.some(k => k.g >= 0.3)) bulbs(R, m, P, C, S); }
    const g = new THREE.BufferGeometry(), at = (k, a, c) => g.setAttribute(k, new THREE.BufferAttribute(a, c)); at('position', P, 3); at('normal', N, 3); at('uv', U, 2); at('color', C, 3); at('aS', S, 4); g.setIndex(new THREE.BufferAttribute(m.I, 1)); g.computeBoundingSphere(); let f;
    if (q.glass) f = std({ color: 0x000000, roughness: Math.max(q.rough || 0, 0.04), metalness: 0, transparent: true, opacity: 0.08, depthWrite: false, side: THREE.DoubleSide });
    else {
      const p = src && !q.show ? pair(from || pack, src.color, src.nr, q.cut) : null, tC = q.show ? (R.slot(q.show, q.w, q.h, q.glow), R.slots.get(q.show)) : p && p.a.value ? p.a : null, has = V4(tC ? 1 : 0, p && p.b.value ? p.on ? 2 : 1 : 0, q.cut || lettersOnly(q, R.look) ? 1 : 0, 0); if (p && p.wait) p.wait.push(has);
      f = std({ vertexColors: true, roughness: 1, metalness: 1, side: L.some(w => w.two) ? THREE.DoubleSide : THREE.FrontSide }); const Q = { tFc: tC || { value: WHITE }, tFn: p && p.b.value ? p.b : { value: GREY }, uFh: { value: has }, uFg: q.show ? R.glowS : R.U.uGlowK };
      f.onBeforeCompile = sh => {
        withGU(sh); Object.assign(sh.uniforms, Q, R.outlit || NOLAMPS); sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nattribute vec4 aS; varying vec4 vFs; varying vec2 vFu; varying vec3 vFw;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvFs = aS; vFu = uv; vFw = ( modelMatrix * vec4( position, 1.0 ) ).xyz;');
        sh.fragmentShader = sh.fragmentShader.replace('#include <common>', '#include <common>\nuniform sampler2D tFc, tFn; uniform vec4 uFh; uniform vec3 uFg; varying vec4 vFs; varying vec2 vFu; uniform vec4 uFl[ ' + NOUT + ' ]; uniform vec3 uFc[ ' + NOUT + ' ]; uniform int uFn; varying vec3 vFw; vec4 gFt = vec4( 1.0 ); vec3 gFm = vec3( 0.5, 0.5, 1.0 );')
          .replace('#include <color_fragment>', '#include <color_fragment>\nif ( uFh.x > 0.5 ) { gFt = texture2D( tFc, vFu ); if ( uFh.z > 0.5 && gFt.a < 0.5 ) discard; diffuseColor.rgb *= gFt.rgb; }').replace('#include <roughnessmap_fragment>', 'float roughnessFactor = vFs.x; if ( uFh.y > 0.5 ) { gFm = texture2D( tFn, vFu ).rgb; roughnessFactor *= uFh.y > 1.5 ? gFt.a : gFm.z; }').replace('#include <metalnessmap_fragment>', 'float metalnessFactor = vFs.y;')
          .replace('#include <normal_fragment_maps>', `if ( uFh.y > 0.5 ) { vec2 b = ( gFm.xy * 2.0 - 1.0 ) * vFs.z; vec3 q0 = - dFdx( vViewPosition ), q1 = - dFdy( vViewPosition ); vec2 s0 = dFdx( vFu ), s1 = dFdy( vFu ); vec3 T = cross( q1, normal ) * s0.x + cross( normal, q0 ) * s1.x, B = cross( q1, normal ) * s0.y + cross( normal, q0 ) * s1.y; float d = max( dot( T, T ), dot( B, B ) ); if ( d > 0.0 ) normal = normalize( ( T * b.x + B * b.y ) * inversesqrt( d ) + normal * sqrt( max( 1.0 - dot( b, b ), 0.05 ) ) ); }`)
          .replace('#include <emissivemap_fragment>', `totalEmissiveRadiance += diffuseColor.rgb * vFs.w * uFg;
 if ( uFn > 0 ) { vec3 n1 = inverseTransformDirection( normal, viewMatrix ), sum = vec3( 0.0 ); for ( int i = 0; i < ${NOUT}; i ++ ) { if ( i >= uFn ) break; vec3 d = uFl[ i ].xyz - vFw; float dd = dot( d, d ), len = sqrt( dd ); sum += uFc[ i ] * max( dot( n1, d ) / len, 0.0 ) / max( dd, uFl[ i ].w ) * smoothstep( 5.0, 2.5, len ); } totalEmissiveRadiance += diffuseColor.rgb * ( 1.0 - 0.7 * metalnessFactor ) * min( sum, vec3( 2.0 ) ); }`);
      }; f.customProgramCacheKey = () => 'front of its own';
    }
    const o = new THREE.Mesh(g, f); o.name = q.glass ? 'glass' : q.name || 'front'; o.userData.glass = !!q.glass; o.castShadow = !q.glass && g.boundingSphere.radius > 0.6; o.receiveShadow = true; if (q.glass) o.renderOrder = 6; (R.outer || (R.outer = [])).push(o); return o;
  }

  // What throws its shadow is one piece: all of it that stands still, without its colors. Of the doors, which move, only the shadow close by is drawn
  function shadeOf(R) {
    const L = (R.outer || []).filter(q => q.castShadow && q.parent && q.parent.name === 'front'); for (const q of R.outer || []) if (q.castShadow && !L.includes(q)) SMALL.push(q); if (L.length < 2) return; let n = 0, k = 0; for (const q of L) { n += q.geometry.attributes.position.count; k += q.geometry.index.count; }
    const P = new Float32Array(n * 3), I = new Uint32Array(k), g = new THREE.BufferGeometry(); n = k = 0; for (const q of L) { const p = q.geometry.attributes.position, x = q.geometry.index; P.set(p.array, n * 3); for (let i = 0; i < x.count; i++) I[k + i] = x.array[i] + n; n += p.count; k += x.count; q.castShadow = false; }
    g.setAttribute('position', new THREE.BufferAttribute(P, 3)); g.setIndex(new THREE.BufferAttribute(I, 1)); g.computeBoundingSphere(); const m = R.shade1 = new THREE.Mesh(g, SHADE_ONLY); m.castShadow = true; m.name = 'shade'; L[0].parent.add(m);
  }

  // ---- Small things of plain paint or glass are laid together, corner by corner where each copy stands, into a few meshes: every one by itself would be a call of its own for the graphics card, and a café has more than a
  // hundred of them. Only what carries no picture can be: what differs then is a color for each corner (aK) and what it is like (the palette). What somebody wants by itself later on is taken out again (Many.apart)
  const plainly = q => q.lib === undefined && q.own === undefined && !q.show && !q.cut && !q.contact, NEAT = 5000;
  class Heap {
    constructor(R, glass, two, small) { Object.assign(this, { R, glass, two, small, n: 0, t: 0, L: [], pal: new Map(), size: 0, A: new Float32Array(NPAL * 4), B: new Float32Array(NPAL * 4), K: new Float32Array(NPAL * 4), box: new THREE.Box3() }); }
    // what the entries of a mesh's palette are here: [[index, its color, whether a copy's own color goes on it]...], or null if they do not fit in any more
    fits(L) {
      const o = L.map(w => { const a = [w.flame ? -1 : Math.round((w.rough === undefined ? (this.glass ? 0 : 1) : w.rough) * 25) / 25, Math.round((w.metal || 0) * 20) / 20, Math.round((w.coat || 0) * 10) / 10, w.glow ? +w.glow.toPrecision(2) : 0, this.glass ? paneLike(w) ? 1 : 0 : sortOf(w)]; return [a.join(), a, w]; }), more = new Set(o.map(q => q[0]).filter(k => !this.pal.has(k))); if (this.pal.size + more.size > NPAL) return null;
      return o.map(([k, a, w]) => { let i = this.pal.get(k); if (i === undefined) { i = this.pal.size; this.pal.set(k, i); this.A.set([1, 1, 1, a[0]], i * 4); this.B.set([a[1], a[2], a[3], 1], i * 4); this.K.set([1, a[4], 1, 0], i * 4); } return [i, lin(w.color || '#ffffff'), w.slot === 'tint']; });
    }
    add(m, map, c, box) { const e = placed(c).elements, s = { heap: this, m, map, c, e, v: this.n, i: this.t, out: false }; this.n += m.n; this.t += m.I.length; this.L.push(s); this.box.union(box.clone().applyMatrix4(_m.fromArray(e))); return s; }
    // the work, in pieces
    fill() {
      let some = [], k = 0; const go = L => job(() => { if (!this.P) { const n = this.n; this.P = new Float32Array(n * 4); this.N = new Int16Array(n * 2); this.U = new Uint16Array(n * 2); this.T = new Int16Array(n * 4); this.C = new Uint16Array(n * 4); this.I = n > 65535 ? new Uint32Array(this.t) : new Uint16Array(this.t); } for (const s of L) if (!s.out) this.lay(s); }, this.R);
      for (const s of this.L) { some.push(s); if ((k += s.m.n) > NEAT) { go(some); some = []; k = 0; } } if (some.length) go(some); job(() => this.make(), this.R);
    }
    lay({ m, map, c, e, v, i }) {
      const { P, N, U, T, C, I } = this, [ax, ay, az] = m.at, st = m.step, n1 = 1 / (m.N.BYTES_PER_ELEMENT === 1 ? 127 : 32767), t = litBy(this.R, c), tile = t[2] > 0, own = c.tint ? lin(c.tint) : null, col = map.map(([, a, z]) => a.map((x, j) => Math.round((z && own ? x * own[j] : x) * 65535)));
      for (let j = 0, p = v * 4, q = v * 2; j < m.n; j++, p += 4, q += 2) {
        const x = ax + st * m.P[j * 4], y = ay + st * m.P[j * 4 + 1], z = az + st * m.P[j * 4 + 2], w = m.P[j * 4 + 3], mi = w & 255, k = map[mi] || map[0], K = col[mi] || col[0]; P[p] = e[0] * x + e[4] * y + e[8] * z + e[12]; P[p + 1] = e[1] * x + e[5] * y + e[9] * z + e[13]; P[p + 2] = e[2] * x + e[6] * y + e[10] * z + e[14]; P[p + 3] = k[0] + (w - mi);
        let a = m.N[j * 2] * n1, b = m.N[j * 2 + 1] * n1; const h = 1 - Math.abs(a) - Math.abs(b); if (h < 0) { const o = a; a = (1 - Math.abs(b)) * (o < 0 ? -1 : 1); b = (1 - Math.abs(o)) * (b < 0 ? -1 : 1); } let X = e[0] * a + e[4] * b + e[8] * h, Y = e[1] * a + e[5] * b + e[9] * h, Z = e[2] * a + e[6] * b + e[10] * h; const l = 1 / (Math.abs(X) + Math.abs(Y) + Math.abs(Z) || 1); X *= l; Y *= l; if (Z < 0) { const o = X; X = (1 - Math.abs(Y)) * (o < 0 ? -1 : 1); Y = (1 - Math.abs(o)) * (Y < 0 ? -1 : 1); } N[q] = X * 32767; N[q + 1] = Y * 32767;
        if (tile) { T[p + 2] = T[p + 3] = 1; if (m.L) { U[q] = (t[0] + m.L[j * 2] / 65535 * t[2]) * 65535 + 0.5; U[q + 1] = (t[1] + m.L[j * 2 + 1] / 65535 * t[3]) * 65535 + 0.5; } else { U[q] = t[0] * 65535; U[q + 1] = t[1] * 65535; } } else T[p] = t[0]; if (m.C) { C[p] = K[0] * m.C[j * 3]; C[p + 1] = K[1] * m.C[j * 3 + 1]; C[p + 2] = K[2] * m.C[j * 3 + 2]; } else { C[p] = K[0]; C[p + 1] = K[1]; C[p + 2] = K[2]; } C[p + 3] = 65535;
      }
      for (let j = 0; j < m.I.length; j++) I[i + j] = m.I[j] + v;
    }
    make() {
      const g = new THREE.InstancedBufferGeometry(), a = (k, x, n, u) => g.setAttribute(k, new THREE.BufferAttribute(x, n, u)); a('aP', this.P, 4); a('aN', this.N, 2, true); a('aL', this.U, 2, true); a('aT', this.T, 4); a('aK', this.C, 4, true); for (const k of ['aA', 'aB', 'aC']) g.setAttribute(k, ONE[k]); g.setIndex(new THREE.BufferAttribute(this.I, 1)); g.instanceCount = 1; g.heap = true; this.sphere = g.boundingSphere = this.box.getBoundingSphere(new THREE.Sphere());
      const U = Object.assign({ uAt: { value: V3() }, uStep: { value: 1 }, uUV: { value: V3() }, uPA: { value: this.A }, uPB: { value: this.B }, uPC: { value: this.K } }, this.R.U), q = this.mesh = new THREE.Mesh(g, this.glass ? clear(U) : dense(Object.assign(U, { tC: { value: WHITE }, tN: { value: GREY }, uHas: { value: V4(0, 0, 0, 1) } }), this.two)); q.name = 'laid together'; q.layers.enable(LAYER); q.matrixAutoUpdate = false; if (this.glass) q.renderOrder = 3; q.from = { at: [0, 0, 0], step: 1 }; this.R.own.push(q); this.R.G.add(q); this.P = this.N = this.U = this.T = this.C = null;
      if (this.far) { q.visible = false; this.R.own.pop(); this.R.far.push(this); for (const k of ['aP', 'aN', 'aL', 'aT', 'aK']) g.attributes[k].onUpload(function () { this.array = null; }); g.index.onUpload(function () { this.array = null; }); }      // (nobody takes anything out of it again: the graphics card has it, that will do)
    }
    without(s) { if (s.out) return; s.out = true; if (this.mesh) { const x = this.mesh.geometry.index; x.array.fill(0, s.i, s.i + s.m.I.length); x.needsUpdate = true; } }
    frame(eye, hole, far) { if (!this.mesh || !this.small) return; if (far) { this.mesh.visible = false; return; } const s = this.sphere, near = this.size >= 0.0042 * (s.center.distanceTo(eye) - s.radius); if (!hole) this.mesh.visible = near; else if (!near) this.mesh.visible = false; }
  }
  // which of a room's things go into them: -> for each thing's name the meshes of it that do, each with where its copies went
  function together(R, by) {
    const H = R.heaps = [], out = new Map(); for (const [n, list] of by) {
      const T = R.thing(n); if (!T || list.some(c => c.id)) continue; const small = T.box.getBoundingSphere(_s).radius; for (const m of T.meshes) {
        const L = m.m.map(i => dressed(T.mats[i], R.look)), glass = !!L[0].glass; if (list.length === 1 ? m.n > 20000 : m.n * list.length > 8000) continue; if (!L.every(q => plainly(q) && !!q.glass === glass)) continue; const two = !glass && L.some(q => q.two), tiny = small < 0.1; let h = null, map = null;
        for (const q of H) if (q.glass === glass && q.two === two && q.small === tiny && (map = q.fits(L))) { h = q; break; } if (!h) { H.push(h = new Heap(R, glass, two, tiny)); map = h.fits(L); if (!map) { H.pop(); continue; } } h.size = Math.max(h.size, small); let o = out.get(n); if (!o) out.set(n, o = new Map()); o.set(m, list.map(c => h.add(m, map, c, T.box)));
      }
    }
    for (const h of H) h.fill(); return out;
  }
  // ---- From some meters before its front a room is a lit picture behind panes: nobody tells a cup from its saucer there. Then it is drawn in a few pieces instead of a hundred: the largest of its surfaces as they are, what is laid
  // together already, and all the rest laid together as well, in plain paint of the same color and in the same light, the larger things first and as many as there is room for (MOST corners). Made when the room is there;
  // shown while the eye is outside and more than AFAR meters from it
  const AFAR = 6, MOST = 110000, SHELL = { m: [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0], lm: [0, 0, 1, 1] }, times = (a, b) => { const p = lin(a), q = lin(b); return '#' + new THREE.Color(p[0] * q[0], p[1] * q[1], p[2] * q[2]).convertLinearToSRGB().getHexString(); };
  const plainly2 = (R, pack, w) => { const f = w.lib ? R.with['mat_' + w.lib] || pack.with && pack.with['mat_' + w.lib] : null, own = w.own !== undefined && pack.own ? pack.own[w.own] : null, avg = f && f.avg || own && own.avg || (w.printed ? '' : w.show ? w.glow ? '#5d6b5a' : '#a39c90' : own ? '#9a9186' : ''); return { color: avg ? times(w.color || '#ffffff', avg) : w.color, rough: Math.round((w.rough === undefined ? f || own ? 0.6 : 1 : w.rough) * 5) / 5, metal: (w.metal === undefined ? f && f.metal || 0 : w.metal) > 0.5 ? 1 : 0, glow: w.glow ? +(w.glow * (w.show ? 0.4 : 1)).toPrecision(1) : 0, flame: w.flame, slot: w.slot === 'tint' ? 'tint' : undefined }; };
  const areaOf = m => { let a = 0; const P = m.P, I = m.I, s = m.step; for (let i = 0; i < I.length; i += 3) { const p = I[i] * 4, q = I[i + 1] * 4, r = I[i + 2] * 4, ux = P[q] - P[p], uy = P[q + 1] - P[p + 1], uz = P[q + 2] - P[p + 2], vx = P[r] - P[p], vy = P[r + 1] - P[p + 1], vz = P[r + 2] - P[p + 2]; a += Math.hypot(uy * vz - uz * vy, uz * vx - ux * vz, ux * vy - uy * vx); } return a * s * s / 2; };
  const cutOut = (R, n) => { const T = R.thing(n); return !!T && T.box.getBoundingSphere(_s).radius > 0.3 && T.meshes.some(m => m.m.some(i => dressed(T.mats[i], R.look).cut)); };      // (leaves cannot be laid together with the rest)
  // Books, boxes of toys, calendars, phones: their faces are printed, all on a few sheets that are the same in every store (st_covers, st_boxes: 53_interior_goods.js). From afar nobody reads them, but a wall of books is a wall of colors: each corner takes the color its
  // face has on the sheet, read from a small copy of it
  const SHEETS = new Map(), sheetOf = kind => { let q = SHEETS.get(kind); if (q || !/^st_/.test(kind || '') || !art[kind]) return q || null; const W = 256, H = Math.round(W * (art[kind].tall || 1)), c = mkCanvas(W, H), g = c.getContext('2d', { willReadFrequently: true }); q = { W, H, px: null, done: false, ready: null }; SHEETS.set(kind, q); q.ready = Promise.resolve().then(() => art[kind](g, W, H, {}, mulberry(1))).then(() => { const p = g.getImageData(0, 0, W, H).data; q.px = new Float32Array(W * H * 3); for (let i = 0; i < W * H; i++) for (let k = 0; k < 3; k++) q.px[i * 3 + k] = Math.pow(p[i * 4 + k] / 255, 2.2); }).catch(() => { }).then(() => { q.done = true; }); return q; };
  function hues(m, L) {      // of each corner how red, green and blue it is, or null if nothing of it is printed
    const S = L.map(w => w.show ? sheetOf(w.show) : null); if (m.C || !m.U || !S.some(q => q && q.px)) return m.C || null; const C = new Float32Array(m.n * 3), N = new Uint16Array(m.n), [u0, v0] = m.uvat || [0, 0], us = m.uvstep || 0, U = m.U, I = m.I;
    for (let i = 0; i < I.length; i += 3) { const q = S[m.P[I[i] * 4 + 3] & 255]; if (!q || !q.px) continue; const c = [0, 0, 0]; for (let a = 1; a < 6; a++) for (let b = 1; b < 7 - a; b++) { const d = 7 - a - b, u = u0 + us * (a * U[I[i] * 2] + b * U[I[i + 1] * 2] + d * U[I[i + 2] * 2]) / 7, v = v0 + us * (a * U[I[i] * 2 + 1] + b * U[I[i + 1] * 2 + 1] + d * U[I[i + 2] * 2 + 1]) / 7, o = (clamp(Math.floor((1 - v) * q.H), 0, q.H - 1) * q.W + clamp(Math.floor(u * q.W), 0, q.W - 1)) * 3; for (let k = 0; k < 3; k++) c[k] += q.px[o + k] / 15; }      // (fifteen spots of the face)
      for (let e = 0; e < 3; e++) { const j = I[i + e]; N[j]++; for (let k = 0; k < 3; k++) C[j * 3 + k] += c[k]; } }
    for (let j = 0; j < m.n; j++) for (let k = 0; k < 3; k++) C[j * 3 + k] = N[j] ? C[j * 3 + k] / N[j] : 1; return m.C = C;
  }
  // a shape with fewer corners: all that lie in the same little cube, look the same way and are made of the same become one in their middle, and what has no surface left goes. cell: how large a cube (m)
  function coarse(m, cell) {
    const n = m.n, P = m.P, N = m.N, L = m.L, n1 = 1 / (N.BYTES_PER_ELEMENT === 1 ? 127 : 32767), c = cell / m.step, own = new Map(), to = new Uint32Array(n), S = [], D = m.C ? [] : null, thin = 0.002 / m.step; let k = 0;      // (D: their printed color is that of one of them, the outermost: all of them together would be gray, and the pages would show through the covers)
    for (let i = 0; i < n; i++) {
      const p = i * 4, x = P[p], y = P[p + 1], z = P[p + 2]; let a = N[i * 2] * n1, b = N[i * 2 + 1] * n1; const h = 1 - Math.abs(a) - Math.abs(b); if (h < 0) { const o = a; a = (1 - Math.abs(b)) * (o < 0 ? -1 : 1); b = (1 - Math.abs(o)) * (b < 0 ? -1 : 1); } const A = Math.abs(a), B = Math.abs(b), H = Math.abs(h), side = A > B && A > H ? a < 0 ? 0 : 1 : B > H ? b < 0 ? 2 : 3 : h < 0 ? 4 : 5;
      const key = ((Math.floor(x / c) + 512 & 1023) * 1048576 + (Math.floor(y / c) + 512 & 1023) * 1024 + (Math.floor(z / c) + 512 & 1023)) * 6 + side + (P[p + 3] & 255) * 6442450944; let j = own.get(key); if (j === undefined) { own.set(key, j = k++); S.push(0, 0, 0, 0, 0, 0, 0, 0, 0, P[p + 3]); if (D) D.push(0, 0, 0, -1e9); } to[i] = j; if (D) { const o = j * 4, t = [-x, x, -y, y, -z, z][side]; if (t > D[o + 3] + thin) { for (let q = 0; q < 3; q++) D[o + q] = m.C[i * 3 + q]; D[o + 3] = t; } } const o = j * 10; S[o]++; S[o + 1] += x; S[o + 2] += y; S[o + 3] += z; S[o + 4] += a; S[o + 5] += b; S[o + 6] += h; if (L) { S[o + 7] += L[i * 2]; S[o + 8] += L[i * 2 + 1]; }
    }
    if (k > n * 0.75) return m; const Q = new P.constructor(k * 4), M = new Int16Array(k * 2), U = L ? new Uint16Array(k * 2) : null, I = [];
    for (let j = 0; j < k; j++) { const o = j * 10, q = 1 / S[o]; Q[j * 4] = Math.round(S[o + 1] * q); Q[j * 4 + 1] = Math.round(S[o + 2] * q); Q[j * 4 + 2] = Math.round(S[o + 3] * q); Q[j * 4 + 3] = S[o + 9]; let a = S[o + 4], b = S[o + 5], h = S[o + 6]; const l = 1 / (Math.abs(a) + Math.abs(b) + Math.abs(h) || 1); a *= l; b *= l; if (h < 0) { const e = a; a = (1 - Math.abs(b)) * (e < 0 ? -1 : 1); b = (1 - Math.abs(e)) * (b < 0 ? -1 : 1); } M[j * 2] = a * 32767; M[j * 2 + 1] = b * 32767; if (U) { U[j * 2] = S[o + 7] * q; U[j * 2 + 1] = S[o + 8] * q; } }
    for (let i = 0; i < m.I.length; i += 3) { const a = to[m.I[i]], b = to[m.I[i + 1]], d = to[m.I[i + 2]]; if (a !== b && b !== d && a !== d) I.push(a, b, d); } return { n: k, P: Q, N: M, L: U, C: D && Float32Array.from({ length: k * 3 }, (_, i) => D[Math.floor(i / 3) * 4 + i % 3]), I, at: m.at, step: m.step, m: m.m, box: m.box };
  }
  function afar(R, by, laid) {
    const stay = R.stay = new Set(), all = [], big = [], pack = R.pack; R.far = []; for (const h of R.heaps) if (!h.small && !h.glass && h.mesh) stay.add(h.mesh);
    const told = w => !!w.show || /^ads_/.test(w.lib || '');      // (something to read or look at: a board the game writes, or a poster from one of the sheets of advertisements)
    for (const q of R.own) { if (!q.mats || q.material.transparent) continue; const r = q.geometry.boundingSphere.radius, L = q.mats.map(w => dressed(w, R.look)), pic = L[0].lib !== undefined || L[0].own !== undefined || !!L[0].show; if (q.parent !== R.G) { if (r > 0.4) stay.add(q); continue; } const e = { m: q.from, L, pack, to: [SHELL], box: new THREE.Box3(V3(...q.from.box.slice(0, 3)), V3(...q.from.box.slice(3))), size: r + 9 }; if (pic && (r > 0.6 || told(L[0]) && r > 0.4)) big.push([areaOf(q.from), q, e, told(L[0])]); else all.push(e); }
    big.sort((a, b) => b[0] - a[0]); let n = 0; const few = [], pics = [], hold = (q, show) => { stay.add(q); const s = q.geometry.boundingSphere; if (show && s.radius < 1.3) pics.push(s.center); }; for (const [a, q, e, show] of big) if (show ? a > 0.8 : a > 1.5 && n < 8) { hold(q, show); if (!show) n++; } else if (show && a > 0.35) few.push([a * (e.L[0].glow ? 3 : 1) / (AFAR + Math.max(0, -q.geometry.boundingSphere.center.z)) ** 2, q, e]); else all.push(e);
    few.sort((a, b) => b[0] - a[0]).forEach(([, q, e], i) => { if (i < 6) hold(q, true); else all.push(e); });      // (of the small pictures the six that are seen largest from the glass, screens before prints)
    for (const [k, list] of by) { const T = R.thing(k); if (!T) continue; const doll = k.startsWith('doll_'), size = T.box.getBoundingSphere(_s).radius + (doll ? 1 : 0), set = R.sets.get(k), had = laid.get(k);      // (mannequins before anything else: they are what one looks at from the street, and none may stand there half dressed)
      for (const m of T.meshes) { if (had && had.has(m)) continue; const L = m.m.map(i => dressed(T.mats[i], R.look)); if (L[0].glass || L[0].contact) continue; if (L.some(w => w.cut)) { if (size > 0.3 && set) stay.add(set.meshes[set.of.indexOf(m)]); continue; } if (size > 0.05) all.push({ m, own: m, L, pack: T.pack, to: list, box: T.box, size, doll }); } }
    all.sort((a, b) => b.size - a.size); const many = all.reduce((s, e) => s + e.to.length, 0) > 500, most = MOST * (R.window || many ? 1.45 : 1), full = all.reduce((s, e) => s + e.m.n * e.to.length, 0);      // (a store full of clothes has some hundred things of that size)
    const sheets = [...new Set(all.flatMap(e => e.own ? e.L.map(w => w.show && sheetOf(w.show)).filter(Boolean) : []))], dye = () => { for (const e of all) if (e.own && hues(e.m, e.L)) e.L = e.L.map(w => w.show && sheetOf(w.show) ? Object.assign({}, w, { printed: true }) : w); };
    if (sheets.every(q => q.done)) { if (sheets.length) job(dye, R); lay(); } else if (R.window) { job(() => sheets.some(q => !q.done) ? 'wait' : dye(), R); lay(); } else Promise.all(sheets.map(q => q.ready)).then(() => { if (!R.dead) { job(dye, R); lay(); } });      // (the small copies of the sheets are painted once, the first time somebody asks for them)
    function lay() {
      if (full > most * 0.8) for (const e of all) { const m = e.m; if (e.size < 9 && m.n > 300) job(() => { e.m = m.far || (m.far = coarse(m, clamp(e.size / 14, 0.010, 0.030))); }, R); if (e.size < 9 && !e.doll && m.n > 24) job(() => { e.back = m.back || (m.back = e.size < 0.3 ? coarse(m, clamp(e.size / 4, 0.015, 0.060)) : coarse(m, clamp(e.size / 9, 0.030, 0.050))); }, R); }      // (kept with the pack, for the next room of it. back: as it is seen from ten meters away; not the mannequins, or their skin would come through what they wear)
      job(() => {
        // What there is room for. The larger things (60 cm across and more) first, a kind with all its copies or not at all; then the small ones, copy by copy, from the glass to the back: the shelves next to the window are full, and what has to be left out is far off. From DEPTH behind
        // the glass on, which is as far as it has to be, all of it is in a coarser shape; what carries a picture that stays keeps its own, or its board would come out before the picture. It is chosen first and laid together after that, kind by kind, because one mesh has room for NPAL finishes only
        const F = pack.front && pack.front.sides, off = (x, y, [ax, ay], [bx, by]) => { const ux = bx - ax, uy = by - ay, t = clamp(((x - ax) * ux + (y - ay) * uy) / (ux * ux + uy * uy || 1), 0, 1); return Math.hypot(x - ax - ux * t, y - ay - uy * t); }, told = new Map(), some = [], need = all.reduce((s, e) => s + e.m.n * e.to.length, 0); let left = most;
        // of each copy: how far behind the glass it stands (of the nearest side that is open), and whether it carries a picture
        const where = e => { const b = e.box.getBoundingSphere(new THREE.Sphere()); return e.to.map(c => { if (c === SHELL) return [0, false]; const m = placed(c), x = m.elements[12], y = -m.elements[14], s = _s.copy(b).applyMatrix4(m); return [F ? Math.min(...F.map(q => off(x, y, q.a, q.b))) : y, pics.some(p => s.center.distanceTo(p) < s.radius + 0.1 && e.box.distanceToPoint(_v.copy(p).applyMatrix4(_m.copy(m).invert())) < 0.06)]; }); };
        for (const e of all) if (!told.has(e.to)) told.set(e.to, where(e)); const shape = (e, [d, pic], k) => pic ? e.own : d > k && e.back || e.m, DEPTH = [1e9, 12, 8, 5].find(k => all.reduce((s, e) => s + told.get(e.to).reduce((t, q) => t + shape(e, q, k).n, 0), 0) <= most) || 3.5;
        for (const e of all) {
          const D = told.get(e.to), as = D.map(q => shape(e, q, DEPTH)); if (e.size < 0.3) { e.to.forEach((c, i) => some.push([D[i][0], e, c, as[i]])); e.to = []; e.as = []; continue; }
          const k = as.reduce((s, m) => s + m.n, 0); if (k > left) e.to = []; else left -= k; e.as = as;
        }
        some.sort((a, b) => a[0] - b[0]); for (const [, e, c, m] of some) if (m.n <= left) { left -= m.n; e.to.push(c); e.as.push(m); }
        const H = []; for (const e of all) { if (!e.to.length) continue; const L = e.L.map(w => plainly2(R, e.pack, w)); let h = H[H.length - 1], map = h && h.fits(L); if (!map) { H.push(h = new Heap(R, false, true, false)); h.far = true; map = h.fits(L); if (!map) { H.pop(); continue; } } e.to.forEach((c, i) => h.add(e.as[i], map, c, e.box)); }
        R.farCorners = [full, need, most - left]; for (const h of H) h.fill(); job(() => { R.afar = true; }, R);
      }, R);
    }
  }
  // near or far: what is seen of it
  function step(R, far) { R.isFar = far; for (const h of R.far) h.mesh.visible = far; for (const s of R.sets.values()) { s.off = undefined; if (far) for (const q of s.meshes) q.visible = R.stay.has(q); } for (const q of R.own) q.visible = !far || R.stay.has(q); for (const m of R.mirrors) if (!m.thin) m.mesh.visible = !far || R.window; for (const q of R.alive) q.visible = !far; }

  // ----------------------------------------------------------------------------- the light of the hour, put together from its parts
  const MIX = FSQ.mat(`
uniform sampler2D tA, tB, tE, tF, tG2, tH2; uniform vec3 uA, uB, uC2;
vec3 one( sampler2D c, sampler2D f ) { vec3 v = texture2D( f, vU ).rgb * ( 255.0 / 128.0 ); return texture2D( c, vU ).rgb * v * v; }
void main() { gl_FragColor = vec4( one( tA, tB ) * uA + one( tE, tF ) * uB + one( tG2, tH2 ) * uC2, 1.0 ); }`, { tA: { value: null }, tB: { value: null }, tE: { value: null }, tF: { value: null }, tG2: { value: null }, tH2: { value: null }, uA: { value: V3() }, uB: { value: V3() }, uC2: { value: V3() } });
  const BLACK = tiny(0, 0, 0, 255), hf = (a, w, h) => { const n = w * h, o = new Uint16Array(n * 4); for (let i = 0; i < n; i++) { o[i * 4] = a[i * 3]; o[i * 4 + 1] = a[i * 3 + 1]; o[i * 4 + 2] = a[i * 3 + 2]; o[i * 4 + 3] = 15360; } return soft(new THREE.DataTexture(o, w, h, THREE.RGBAFormat, THREE.HalfFloatType)); };

  // How much of the sun that would come in is not kept out by what stands in the street (a house opposite, a tree, an awning): read here and there on the panes, twice a second, without waiting for the graphics card
  const PEEPS = ['uSD', 'uPane', 'uPanes', 'tS0', 'tS1', 'uSM0', 'uSM1', 'uRoomM', 'uSB'], PEEP = new THREE.RawShaderMaterial({ glslVersion: THREE.GLSL3, depthTest: false, depthWrite: false, blending: THREE.NoBlending, uniforms: Object.fromEntries(PEEPS.map(k => [k, { value: null }])), vertexShader: 'in vec3 position; void main() { gl_Position = vec4( position.xy, 0.0, 1.0 ); }', fragmentShader: HEAD + SUN + `
layout( location = 0 ) out vec4 o; void main() { float s = 0.0, n = 0.0; for ( int i = 0; i < uPanes; i ++ ) { vec4 a = uPane[ i * 2 ], b = uPane[ i * 2 + 1 ]; vec2 d = a.zw - a.xy; float k = max( dot( uSD.xz, vec2( d.y, - d.x ) ), 0.0 ) * ( b.y - b.x ); if ( k <= 0.0 ) continue;
 for ( int j = 0; j < 12; j ++ ) { float u = ( float( j ) + 0.5 ) / 12.0, v = fract( float( j ) * 0.618 + 0.3 ); s += k * street( vec3( a.x + d.x * u, mix( b.x, b.y, v ), a.y + d.y * u ) + uSD * 0.45, 0.12 ); n += k; } } o = vec4( n > 0.0 ? s / n : 0.0, 0.0, 0.0, 1.0 ); }` });
  const peepRT = new THREE.WebGLRenderTarget(1, 1, { type: THREE.UnsignedByteType, format: THREE.RGBAFormat, minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter, generateMipmaps: false, depthBuffer: false }), gl = renderer.getContext(), peep = { R: null, sync: null, buf: null, px: new Uint8Array(4), t: 0 };
  function peepAt(R) {
    if (!peep.buf) { peep.buf = gl.createBuffer(); gl.bindBuffer(gl.PIXEL_PACK_BUFFER, peep.buf); gl.bufferData(gl.PIXEL_PACK_BUFFER, 4, gl.STREAM_READ); gl.bindBuffer(gl.PIXEL_PACK_BUFFER, null); }
    const rt0 = renderer.getRenderTarget(); for (const k of PEEPS) PEEP.uniforms[k].value = R.U[k].value; FSQ.draw(PEEP, peepRT); renderer.setRenderTarget(peepRT); gl.bindBuffer(gl.PIXEL_PACK_BUFFER, peep.buf); gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, 0); gl.bindBuffer(gl.PIXEL_PACK_BUFFER, null); renderer.setRenderTarget(rt0); peep.sync = gl.fenceSync(gl.SYNC_GPU_COMMANDS_COMPLETE, 0); gl.flush(); peep.R = R;
  }
  function peeping(dt) {
    if (peep.sync) { if (gl.getSyncParameter(peep.sync, gl.SYNC_STATUS) !== gl.SIGNALED) return; gl.deleteSync(peep.sync); peep.sync = null; gl.bindBuffer(gl.PIXEL_PACK_BUFFER, peep.buf); gl.getBufferSubData(gl.PIXEL_PACK_BUFFER, 0, peep.px); gl.bindBuffer(gl.PIXEL_PACK_BUFFER, null); const R = peep.R, k = peep.px[0] / 255; if (R && !R.dead) { R.seen = todName; const d = k - R.lit; if (Math.abs(d) > 0.03) { R.lit = k; relight(R); if (Math.abs(R.taken - k) > 0.25) round(R); } } return; }
    if ((peep.t -= dt) > 0) return; peep.t = 0.4; const L = [...all].filter(R => R.light && R.U.uSC.value.r > 0 && !(R.pack.light.sets.sun2 && R.pack.panes === undefined)); if (L.length) peepAt(L[(L.indexOf(peep.R) + 1) % L.length]);
  }

  // what comes from the sky and the street from each side: what a white wall there that looks that way gives off. It is read from the picture that shiny things in the streets mirror
  const SIDES = 8, around = new Float32Array(SIDES * 3 * 4); let aroundOf = null, askRT = null, askMat = null;
  function sides() {
    const env = scene.environment; if (!env || aroundOf === env) return; aroundOf = env; if (!askRT) askRT = new THREE.WebGLRenderTarget(SIDES, 3, { type: THREE.FloatType, format: THREE.RGBAFormat, minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter, generateMipmaps: false, depthBuffer: false });
    if (!askMat) askMat = FSQ.mat(`#define ENVMAP_TYPE_CUBE_UV\n#define PI 3.14159265\nvec4 envMapTexelToLinear( vec4 v ) { return RGBEToLinear( v ); }\n#include <cube_uv_reflection_fragment>\nuniform sampler2D tE; void main() { float a = floor( gl_FragCoord.x ) / ${SIDES}.0 * 6.2831853, y = ( floor( gl_FragCoord.y ) - 1.0 ) * 0.9; gl_FragColor = vec4( textureCubeUV( tE, normalize( vec3( sin( a ), y, cos( a ) ) ), y == 0.0 ? 1.0 : 0.6 ).rgb, 1.0 ); }`, { tE: { value: null } });
    askMat.uniforms.tE.value = env; FSQ.draw(askMat, askRT); renderer.readRenderTargetPixels(askRT, 0, 0, SIDES, 3, around);
  }
  const from = (x, z, row = 1) => { const a = ((Math.atan2(x, z) / 6.2831853) % 1 + 1) % 1 * SIDES, i = Math.floor(a), f = a - i, k = j => (row * SIDES + (i + j) % SIDES) * 4; return [0, 1, 2].map(c => lerp(around[k(0) + c], around[k(1) + c], f)); }, above = () => [0, 1, 2].map(c => { let v = 0; for (let i = 0; i < SIDES; i++) v += around[(2 * SIDES + i) * 4 + c] / SIDES; return v; });      // (above: what comes down through a skylight)

  // ----------------------------------------------------------------------------- the picture of the room all round, for whatever shines: taken from the middle, then blurred step by step for rougher and rougher surfaces
  const cubeRT = depthBuffer => { const t = new THREE.WebGLCubeRenderTarget(CUBE, { type: THREE.HalfFloatType, format: THREE.RGBAFormat, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter, magFilter: THREE.LinearFilter, depthBuffer }); t.texture.generateMipmaps = true; return t; };
  const LOOK = 'vec3 look( vec2 u, float f ) { u = u * 2.0 - 1.0; return f < 0.5 ? vec3( 1.0, - u.y, - u.x ) : f < 1.5 ? vec3( -1.0, - u.y, u.x ) : f < 2.5 ? vec3( u.x, 1.0, u.y ) : f < 3.5 ? vec3( u.x, -1.0, - u.y ) : f < 4.5 ? vec3( u.x, - u.y, 1.0 ) : vec3( - u.x, - u.y, -1.0 ); }';
  // What a hall's picture shows where the hall itself has nothing: the stores along it, which are not part of it, and over one's head the sky behind the glass of the roof
  const BACK = FSQ.mat('uniform float uF; uniform vec3 uSky, uShop; ' + LOOK + ' void main() { gl_FragColor = vec4( mix( uShop, uSky, smoothstep( 0.40, 0.55, normalize( look( vU, uF ) ).y ) ), 1.0 ); }', { uF: { value: 0 }, uSky: { value: V3() }, uShop: { value: V3() } });
  // What a store in a hall has where it is open: the hall, as its own picture all round (uC: from where it was taken, u0 to u1: how far it reaches) shows it from the store's door (uP). uD: from a place in the picture that is being drawn to the way it looks there
  const BEYOND = FSQ.mat('uniform samplerCube tH; uniform mat4 uD; uniform vec3 uP, uC, u0, u1; void main() { vec4 a = uD * vec4( vU * 2.0 - 1.0, 1.0, 1.0 ); vec3 r = normalize( a.xyz / a.w ), t = max( ( u1 - uP ) / r, ( u0 - uP ) / r ); gl_FragColor = vec4( textureLod( tH, uP + r * max( min( min( t.x, t.y ), t.z ), 0.0 ) - uC, 1.0 ).rgb, 1.0 ); }', { tH: { value: null }, uD: { value: new THREE.Matrix4() }, uP: { value: V3() }, uC: { value: V3() }, u0: { value: V3() }, u1: { value: V3() } });
  function beyond(R, c, A, i) {      // -> whether there is a hall with such a picture
    const H = R.shut && !R.model && [...all].find(q => q.pack.arms && q.eyeBox && q.U.uRC.value.w > 0); if (!H) return false; const u = BEYOND.uniforms, rc = H.U.uRC.value; u.tH.value = H.U.tR.value; u.uC.value.set(rc.x, rc.y, rc.z); u.u0.value.copy(H.eyeBox[0]); u.u1.value.copy(H.eyeBox[1]);
    u.uD.value.multiplyMatrices(H.inv, c.matrixWorld).setPosition(0, 0, 0).multiply(c.projectionMatrixInverse); u.uP.value.set(0, 1.6, 0).applyMatrix4(R.G.matrixWorld).applyMatrix4(H.inv).clamp(u.u0.value, u.u1.value).lerp(u.uC.value, 0.2); FSQ.draw(BEYOND, A, i); return true;      // (a little way out of the door: at the very wall one half of the ways would lead nowhere)
  }
  const BLUR = FSQ.mat(`
uniform samplerCube tA; uniform float uR, uF, uL; const float PI = 3.14159265;
${LOOK}
void main() {
 vec3 N = normalize( look( vU, uF ) ); if ( uR < 0.01 ) { gl_FragColor = vec4( min( textureLod( tA, N, 0.0 ).rgb, vec3( 60.0 ) ), 1.0 ); return; }
 vec3 T = normalize( abs( N.y ) < 0.9 ? cross( vec3( 0.0, 1.0, 0.0 ), N ) : cross( vec3( 1.0, 0.0, 0.0 ), N ) ), B = cross( N, T ), s = vec3( 0.0 ); float a = uR * uR, w = 0.0, turn = fract( 52.98 * fract( dot( gl_FragCoord.xy, vec2( 0.0671, 0.00584 ) ) ) );
 for ( int i = 0; i < 48; i ++ ) {
  float u = ( float( i ) + 0.5 ) / 48.0, ph = ( float( i ) * 0.61803399 + turn * 0.0 ) * 6.2831853, ct = sqrt( ( 1.0 - u ) / ( 1.0 + ( a * a - 1.0 ) * u ) ), st = sqrt( 1.0 - ct * ct ); vec3 H = T * st * cos( ph ) + B * st * sin( ph ) + N * ct, L = reflect( - N, H ); float nl = dot( N, L ); if ( nl <= 0.0 ) continue;
  float d = ct * ct * ( a * a - 1.0 ) + 1.0, pdf = a * a / ( PI * d * d ) * 0.25, lod = 0.5 * log2( 6.0 * ${CUBE}.0 * ${CUBE}.0 / ( 48.0 * 4.0 * PI * pdf + 1e-4 ) ) + 0.7; s += min( textureLod( tA, L, clamp( lod, 0.0, uL ) ).rgb, vec3( 60.0 ) ) * nl; w += nl;
 }
 gl_FragColor = vec4( s / max( w, 1e-4 ), 1.0 );
}`, { tA: { value: null }, uR: { value: 0 }, uF: { value: 0 }, uL: { value: 6 } });
  const LAYER = 6; for (const l of [sunLight, sunFar, hemi]) l.layers.enable(LAYER); const NOCUBE = cubeRT(false), NLOD = 7;      // (what belongs to the rooms themselves is on this layer as well: only that is taken)

  // ----------------------------------------------------------------------------- a room
  const _m = new THREE.Matrix4(), _s = new THREE.Sphere();
  class Copy extends THREE.Object3D {      // one of many: where it is may be changed at any time
    constructor(set, i) { super(); this.set = set; this.i = i; this.to = null; this.gone = false; this.was = new Float32Array(16); this.seen = true; }
    show(yes) { this.visible = yes; return this; }
    tint(c) { this.set.tint(this.i, c); return this; }
    lift(yes) { const K = this.set.I.aK; K.array[this.i * 4 + 3] = yes ? 0 : 255; K.needsUpdate = true; return this; }      // (what somebody holds throws no soft shade on a table)
    place(e) { _m.fromArray(e).decompose(this.position, this.quaternion, this.scale); return this; }
    free() { this.visible = false; this.gone = true; }
  }
  // from the street a room is seen through the opening of its front only: the four planes from the eye through its edges
  const HOLE = [0, 1, 2, 3].map(() => new THREE.Plane()), hidden = (H, s) => H.some(p => p.distanceToPoint(s.center) < -s.radius);
  function holeOf(R, e) {
    const f = R.pack.front; if (!f || R.pack.panes || e.z < 0.35) return null; const [a, b] = f.glass, t = f.head, c = (x, y) => new THREE.Vector3(x, y, 0), side = (P, p, q, x, y) => { P.setFromCoplanarPoints(e, p, q); if (P.distanceToPoint(c(x, y)) < 0) P.negate(); }, mx = (a + b) / 2, my = t / 2;
    side(HOLE[0], c(a - 0.1, -0.1), c(a - 0.1, t + 0.1), mx, my); side(HOLE[1], c(b + 0.1, -0.1), c(b + 0.1, t + 0.1), mx, my); side(HOLE[2], c(a, t + 0.1), c(b, t + 0.1), mx, my); side(HOLE[3], c(a, -0.1), c(b, -0.1), mx, my); return HOLE;
  }
  const litBy = (R, c) => c.lm && !c.swapped ? c.lm : c.cube !== undefined && !c.swapped && R.cubes ? [-1 - c.cube - 1, 0, 0, 0] : [-1, 0, 0, 0];      // where a copy finds its light
  class Many {      // all copies of one thing in a room
    constructor(R, name, list, spare = 0, laid = null) {      // laid: which of its meshes are laid together with other things' (Heap), and where
      this.R = R; this.name = name; this.n = this.first = list.length; this.room = Math.max(4, this.n + spare); this.I = rows(this.room); this.meshes = []; this.of = []; this.laid = laid; this.live = new Map(); this.free = []; const T = R.thing(name); this.T = T;
      list.forEach((c, i) => { setRow(this.I, i, placed(c).elements); this.I.aT.array.set(litBy(R, c), i * 4); if (c.tint) this.tint(i, c.tint); }); if (T) this.make();
    }
    make() { for (const m of this.T.meshes) if (!this.laid || !this.laid.has(m)) this.add(m); this.bound(); }
    add(m) { const g = shape(m, this.I), q = new THREE.Mesh(g, solid(this.R, this.T.pack, m, this.T.mats)); g.instanceCount = this.n; q.name = this.name; q.layers.enable(LAYER); q.matrixAutoUpdate = false; if (q.material.transparent) q.renderOrder = q.material.polygonOffset ? 1 : 3; q.visible = !this.R.isFar; this.meshes.push(q); this.of.push(m); this.R.G.add(q); }
    apart() { const L = this.laid; if (!L) return; this.laid = null; for (const [m, at] of L) { for (const s of at) s.heap.without(s); this.add(m); } this.off = undefined; this.bound(); }
    bound() { const b = new THREE.Box3(), c = new THREE.Box3(), M = this.T && this.T.box; if (!M) return; for (let i = 0; i < this.n; i++) b.union(c.copy(M).applyMatrix4(this.matrix(i, _m))); const s = this.sphere = b.getBoundingSphere(new THREE.Sphere()); this.size = M.getBoundingSphere(new THREE.Sphere()).radius; for (const q of this.meshes) q.geometry.boundingSphere = s; }
    matrix(i, m) { const A = this.I.aA.array, B = this.I.aB.array, K = this.I.aC.array, j = i * 4; return m.set(A[j], A[j + 1], A[j + 2], A[j + 3], B[j], B[j + 1], B[j + 2], B[j + 3], K[j], K[j + 1], K[j + 2], K[j + 3], 0, 0, 0, 1); }
    tint(i, c) { const q = lin(c); this.I.aK.array.set([q[0] * 255, q[1] * 255, q[2] * 255], i * 4); this.I.aK.needsUpdate = true; }
    copy(i) { this.apart(); let c = this.live.get(i); if (!c) { c = new Copy(this, i); c.place(this.matrix(i, _m).elements); c.updateMatrix(); c.was.set(c.matrix.elements); this.live.set(i, c); } return c; }
    more() {
      this.apart(); let i = this.free.pop(); if (i === undefined) { if (this.n === this.room) this.grow(); i = this.n++; for (const q of this.meshes) q.geometry.instanceCount = this.n; } this.I.aT.array.set([-1, 0, 0, 0], i * 4); this.I.aT.needsUpdate = true; this.I.aK.array.fill(255, i * 4, i * 4 + 4); this.I.aK.needsUpdate = true; setRow(this.I, i, _m.identity().elements); this.live.delete(i); const c = this.copy(i); c.was[0] = 9; return c;
    }
    grow() { const o = this.I; this.room *= 2; this.I = rows(this.room); for (const k in o) this.I[k].array.set(o[k].array); for (const q of this.meshes) { const g = shape(this.of[this.meshes.indexOf(q)], this.I); g.instanceCount = this.n; g.boundingSphere = q.geometry.boundingSphere; letGo(q.geometry); q.geometry = g; } }
    frame(eye, hole, far) {
      if (this.sphere && !far) { const s = this.sphere, off = this.size < 0.0042 * (s.center.distanceTo(eye) - s.radius) || !!hole && hidden(hole, s); if (off !== this.off) { this.off = off; for (const q of this.meshes) q.visible = !off; } } if (!this.live.size) return;      // (what would be smaller than a few dots is left out: cutlery seen from across the street; and from out there, what cannot be seen through the opening of the front)
      let moved = false; for (const [i, c] of this.live) {
        if (c.to) { c.to.updateWorldMatrix(true, false); _m.multiplyMatrices(this.R.inv, c.to.matrixWorld); if (c.off) _m.multiply(c.off); } else { c.updateMatrix(); _m.copy(c.matrix); } if (!c.visible) _m.makeScale(0, 0, 0); const e = _m.elements; let same = true; for (let k = 0; k < 16; k++) if (e[k] !== c.was[k]) { same = false; break; }
        if (!same) { if (this.I.aT.array[i * 4 + 2] > 0 || this.I.aT.array[i * 4] < -1.5) { this.I.aT.array.set([-1, 0, 0, 0], i * 4); this.I.aT.needsUpdate = true; } c.was.set(e); setRow(this.I, i, e); moved = true; } if (c.gone) { this.live.delete(i); this.free.push(i); }
      } if (moved) this.bound();
    }
    drop() { for (const q of this.meshes) { this.R.G.remove(q); letGo(q.geometry); q.material.dispose(); } }
  }
  // the light of the street, for whatever of these things stands in it (a front's own chairs and boards, what somebody carries out): the sun, and what comes from below, from the side and from above. It is the same for all of them
  const OUT = { uOutC: { value: V3() }, uOut0: { value: V3() }, uOut1: { value: V3() }, uOut2: { value: V3() } };
  // what all materials of a room share
  const common = (R, G) => ({
    uRoomI: { value: R.inv }, uRoomM: { value: G.matrixWorld }, uBox0: { value: R.box[0] }, uBox1: { value: R.street ? V3(0, 0, -1e6) : R.box[1] }, tL: { value: DULL }, tK: { value: BLACK }, tG: { value: NOGRID }, uGA: { value: V3() }, uGB: { value: V3(1, 1, 1) }, uGN: { value: V3(1, 1, 1) }, tR: { value: NOCUBE.texture }, uRC: { value: V4(0, 1.5, -R.d / 2, 0) },
    uSD: { value: V3(0, 1, 0) }, uSC: { value: new THREE.Color(0, 0, 0) }, uPane: { value: new Float32Array(NPANE * 8) }, uPanes: { value: 0 }, tS0: { get value() { return sunLight.shadow.map ? sunLight.shadow.map.texture : WHITE; } }, tS1: { get value() { return sunFar.shadow.map ? sunFar.shadow.map.texture : WHITE; } }, uSM0: { value: sunLight.shadow.matrix }, uSM1: { value: sunFar.shadow.matrix }, uSB: { value: V4() },
    uExpo: GU.uExpo, uGlowK: { value: V3(1, 1, 1) }, uTime: GU.uTime, uDull: DULLED, uMirs: MIRS, uTake: TAKE, uSeen: SEEN, uLampP: { value: new Float32Array(NLAMP * 4) }, uLampD: { value: new Float32Array(NLAMP * 4) }, uLampC: { value: new Float32Array(NLAMP * 4) }, uLi: { value: V4(0, 0, 1, 1) }, uLeast: { value: 0 }, uBeams: BEAMED, tLi: { value: NOLAMP }, tNoise: { value: TX.noise }, uCap: CAPS, uCaps: { value: 0 }, tSh: { value: WHITE }, uS2: { value: new THREE.Matrix4() }, uSh: { value: V4() }, uOutC: OUT.uOutC, uOut0: OUT.uOut0, uOut1: OUT.uOut1, uOut2: OUT.uOut2
  });
  // ---- A place may have a look of its own (o.look, an object: LIKENESS makes them). `of`: which of the room's looks lies under it, if any; then come colors and surfaces for its slots, `swap` (another prop in place of one; '': none
  // at all), `more` ([[prop, x, y, z, h, scale, tint], ...], lit out of the air), `lamps` (how strong they are: 1 as they were worked out) and `warm` (a color their light goes through). What it needs beyond the room, load fetches
  const wants = l => { if (!l || typeof l !== 'object') return []; const L = new Set(); for (const k in l.swap || {}) if (l.swap[k]) L.add('prop_' + l.swap[k]); for (const q of l.more || []) L.add('prop_' + q[0]); for (const k in l) if (l[k] && l[k].lib) L.add('mat_' + l[k].lib); return [...L].filter(PACKS.has); };
  // what a store sells is laid out by the page (87_stocked.js): those things are fetched as soon as it is known where the room has a place for them
  const goodsOf = (p, look) => typeof STOCKED === 'undefined' ? [] : STOCKED.wants(look && look.stocked || p.name, p).map(n => 'prop_' + n);
  const load = (name, look) => Promise.all([PACKS.get('room_' + name), ...wants(look).map(n => PACKS.get(n).catch(() => null))]).then(L => Promise.all(goodsOf(L[0], look).map(n => PACKS.get(n).catch(() => null))).then(() => L[0])), drop = (p, look) => { PACKS.drop('room_' + p.name); for (const n of [...wants(look), ...goodsOf(p, look)]) PACKS.drop(n); };
  const through = w => { const c = lin(w).map(v => Math.pow(Math.max(v, 0.02), 1 - CALM)), y = 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]; return c.map(v => v / y); };      // (a color and nothing else: as bright as before; and an eye takes some of it for white)
  // the soft shadow under a thing that was not there when the light was worked out
  const UNDER = new THREE.RawShaderMaterial({ glslVersion: THREE.GLSL3, transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -1, polygonOffsetUnits: -2, blending: THREE.CustomBlending, blendEquation: THREE.AddEquation, blendSrc: THREE.SrcAlphaFactor, blendDst: THREE.OneMinusSrcAlphaFactor, blendSrcAlpha: THREE.ZeroFactor, blendDstAlpha: THREE.OneFactor,
    vertexShader: 'uniform mat4 modelMatrix, viewMatrix, projectionMatrix; in vec3 position, aE; out vec3 vE; void main() { vE = aE; gl_Position = projectionMatrix * ( viewMatrix * ( modelMatrix * vec4( position, 1.0 ) ) ); }', fragmentShader: 'precision highp float; in vec3 vE; layout( location = 0 ) out vec4 o; void main() { float a = 1.0 - smoothstep( 0.0, 1.0, length( max( abs( vE.xy ) - 0.4, 0.0 ) ) / 0.6 ); o = vec4( 0.0, 0.0, 0.0, a * a * vE.z ); }' });
  function under(R, L) {
    const P = [], E = [], I = []; for (const [c, b] of L) { const e = placed(c), n = P.length / 3, w = Math.min(b.max.x - b.min.x, b.max.z - b.min.z), g = 0.06 + w * 0.12, k = clamp(0.62 - (b.max.y - b.min.y) * 0.08, 0.35, 0.6); for (const [x, z] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) { const p = V3(x < 0 ? b.min.x - g : b.max.x + g, b.min.y + 0.004, z < 0 ? b.min.z - g : b.max.z + g).applyMatrix4(e); P.push(p.x, p.y, p.z); E.push(x, z, k); } I.push(n, n + 2, n + 1, n, n + 3, n + 2); }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('aE', new THREE.Float32BufferAttribute(E, 3)); g.setIndex(I); const m = new THREE.Mesh(g, UNDER); m.name = 'under'; m.layers.enable(LAYER); m.renderOrder = 1; m.matrixAutoUpdate = false; R.G.add(m); R.alive.push(m);
  }
  function build(pack, o = {}) {
    PLACES.turned(pack.panes, pack.d);
    const R = { pack, G: new THREE.Group(), name: pack.name, inv: new THREE.Matrix4(), dead: false, sets: new Map(), parts: new Map(), looks: pack.looks || [], w: pack.w, d: pack.d, h: pack.h, box: [V3(-pack.w / 2, 0, -pack.d), V3(pack.w / 2, pack.h, pack.outline && !pack.arms ? Math.max(0, -Math.min(...pack.outline.map(p => p[1]))) : 0)], things: new Map(), own: [], shut: !!o.shut, model: !!o.model, window: !!o.window, street: /_front$/.test(pack.name), lit: 1, taken: 1, tod: null, on: 1, adapt: 1, glowS: { value: V3(1, 1, 1) } }; all.add(R);
    R.on = o.lamps === undefined ? 1 : clamp(o.lamps, 0, 1); const own = o.look && typeof o.look === 'object' ? o.look : null, lk = own ? own.of : o.look || 0, base = lk === undefined ? null : typeof lk === 'string' ? R.looks.find(l => l.id === lk) : R.looks[lk % Math.max(1, R.looks.length)]; R.look = own ? Object.assign({}, base, own, { swap: Object.assign({}, base && base.swap, own.swap) }) : base; R.with = Object.create(pack.with || null); /* (it looks through to what the pack has: dishes and cups are put in there later) */ for (const n of [...wants(R.look), ...goodsOf(pack, own)]) { const q = PACKS.kept.get(n); if (q && q.o) R.with[n] = q.o; } { const l = R.look || {}, k = R.strong = l.lamps > 0 ? clamp(l.lamps, 0.2, 2) : 1; R.shine = l.warm ? through(l.warm).map(v => v * k) : [k, k, k]; } const swap = R.look && R.look.swap || {}, G = R.G, L = pack.light || null, gr = L && L.grid; R.cubes = !!(L && L.sets.lamps.cubes);
    // what all its materials share
    if (pack.arms && pack.box) { const [x0, y0, x1, y1] = pack.box; R.box = [V3(x0, -8, -y1), V3(x1, pack.h, -y0)]; }      // (a hall lies round its own middle)
    const u = R.U = common(R, G);
    R.kept = []; R.beams = []; if (gr) { u.uGA.value.set(...gr.at); u.uGB.value.set(...gr.step.map(v => 1 / v)); u.uGN.value.set(...gr.n); }
    R.thing = name => { let T = R.things.get(name); if (T !== undefined) return T; const q = pack.made && pack.made[name], p = q ? pack : R.with['prop_' + name] || pack.with && pack.with['prop_' + name], s = q || p; T = null; if (s) { const b = new THREE.Box3(); for (const m of s.meshes) b.union(new THREE.Box3(V3(...m.box.slice(0, 3)), V3(...m.box.slice(3)))); T = { name, meshes: s.meshes, mats: s.mats, pack: p, box: b, meta: s }; } R.things.set(name, T); return T; };
    // the pictures the game draws itself. One slot may be in many places; whoever changes it changes all
    R.slots = new Map(); R.slot = (kind, w = 1, h = 1, glow = 0) => { let q = R.slots.get(kind); if (!q) { q = { value: DULL }; R.slots.set(kind, q); job(() => { if (q.value !== DULL) return; if (kind === 'screen') { q.value = TV.tex; R.tv = true; return; } const c = printed(R, kind, w, h, o, glow, q) || paint(R, kind, w, h, Object.assign({ glow }, o)); if (!c) return; const t = lettering(c); R.kept.push(t); q.value = t; renderer.initTexture(t); if (c.later) { R.late = (R.late || 0) + 1; c.later.then(() => { if (!R.dead) t.needsUpdate = true; }, () => { }).then(() => { if (!--R.late && R.painted) R.painted(); }); } }, R); } return q.value; };      // (late: how many are still being painted; painted: what comes after the last of them)
    // the shell and what was built into it
    // (o.front: the same front stands there already, built from a pack of its own, or is not wanted: false)
    if (o.front) R.bars = o.front; if (pack.arms) R.arms = new Map(); const armG = m => { let g = R.arms.get(m.arm); if (!g) { g = new THREE.Group(); g.name = m.arm; g.matrixAutoUpdate = false; R.arms.set(m.arm, g); G.add(g); } return g; }, hinge = m => { let p = R.parts.get(m.part); if (!p) { p = new THREE.Group(); p.name = m.part; p.position.set(...m.pivot); R.parts.set(m.part, p); G.add(p); } return p; };
    for (const m of pack.meshes || []) job(() => {
      if (OUTER.test(m.part || '')) { if (o.front === undefined) hinge(m).add(outer(R, pack, m)); return; }
      const g = shape(m, ONE), mat = solid(R, pack, m, pack.mats), q = new THREE.Mesh(g, mat), a = V3(...m.box.slice(0, 3)), b = V3(...m.box.slice(3)); g.instanceCount = 1; g.boundingSphere = new THREE.Box3(a, b).getBoundingSphere(new THREE.Sphere()); q.layers.enable(LAYER); q.name = pack.mats[m.m[0]].name || 'shell'; if (mat.transparent) q.renderOrder = 3; q.mats = m.m.map(i => pack.mats[i]); q.from = m;
      if (m.part) hinge(m).add(q); else { q.matrixAutoUpdate = false; (m.arm && R.arms ? armG(m) : G).add(q); } R.own.push(q);
    }, R);
    if (o.front === undefined) job(() => shadeOf(R), R);
    // what stands in it
    const by = new Map(), put = (n, c) => (by.get(n) || by.set(n, []).get(n)).push(c); (pack.copies || []).forEach((c, i) => { let n = pack.props[c.p]; if (swap[n] === '') return; if (swap[n] && R.with['prop_' + swap[n]]) { n = swap[n]; c = Object.assign({}, c, { swapped: true }); } c.i = i; put(n, c); }); R.ids = new Map();
    if (R.look && R.look.more) { const L = []; R.solid = (pack.solid || []).slice(); for (const [n, x, y, z = 0, h = 0, s = 1, tint] of R.look.more) { const T = R.thing(n), c = { at: [x, z, -y], h, s, tint, swapped: true }; if (!T) continue; put(n, c); L.push([c, T.box]); for (const b of T.meta.solid || []) R.solid.push({ x, y, z, h, box: b.map(v => v * s) }); } if (L.length) job(() => under(R, L), R); }
    const stock = goodsOf(pack, own).length ? STOCKED.lay(own && own.stocked || pack.name, pack, n => { const T = R.thing(n), b = T && T.box; return b ? [b.max.x - b.min.x, b.max.z - b.min.z, b.max.y - b.min.y] : null; }) : null; if (stock) for (const [n, x, y, z, h, s, tint, id] of stock.things) if (R.thing(n)) put(n, { at: [x, z, -y], h, s, tint, id, swapped: true });
    const laid = R.window ? (R.heaps = [], new Map()) : together(R, by);
    for (const [n, list] of by) { list.forEach((c, i) => { if (c.id) R.ids.set(c.id, [n, i]); }); if (R.window && !cutOut(R, n)) continue; job(() => { R.sets.set(n, new Many(R, n, list, 0, laid.get(n))); }, R); }
    Object.assign(R, {
      part: name => R.parts.get(name) || null,
      prop(name) { let s = R.sets.get(name); if (!s) { s = new Many(R, name, [], 8); R.sets.set(name, s); } return s.T ? s.more() : null; },
      copy(id) { const q = R.ids.get(id), s = q && R.sets.get(q[0]); return s ? s.copy(q[1]) : null; },
      // a place that is laid from the start (copies whose id begins with set_: x_wildginger.py, x_lamar.py) goes where somebody gets a plate of their own. x, y: the middle of that plate
      unlay(x, y) { let b = null, d = 0.3; for (const c of pack.copies || []) if (c.id && c.id.startsWith('set_')) { const e = Math.hypot(c.at[0] - x, -c.at[2] - y); if (e < d) { d = e; b = c; } } const q = b && R.copy(b.id); if (q) q.show(false); },
      // what stands on a table from the start, within r of a spot (x, y; z: how high its top is) -> [[the piece, to be moved or hidden, its name], ...]
      onTop(x, y, z, r) { const L = []; for (const s of R.sets.values()) for (let i = 0, A = s.I.aA.array, B = s.I.aB.array, K = s.I.aC.array; i < s.first; i++) { const j = i * 4 + 3; if (Math.abs(B[j] - z) < 0.05 && Math.hypot(A[j] - x, -K[j] - y) < r) L.push([s, i]); } return L.map(([s, i]) => [s.copy(i), s.name]); },
      near(name, x, y) { const s = R.sets.get(name); let b = -1, d = 1e9; if (s) for (let i = 0; i < s.n; i++) { const e = Math.hypot(s.I.aA.array[i * 4 + 3] - x, -s.I.aC.array[i * 4 + 3] - y); if (e < d) { d = e; b = i; } } return b < 0 ? null : s.copy(b); },
      hold(c, to, off) { c.to = to || null; c.off = off || null; if (!to) c.place(c.was); },
      // the light switch: k 0 to 1, as often as one likes. What shines by itself (a screen, a candle) stays. The eye gets used to what light is left: view()
      lamps(k) { k = clamp(k, 0, 1); if (k === R.on) return; R.on = k; R.stale = true; R.calm = 0.35; },
      show(kind, t) { const q = R.slots.get(kind); if (q) { q.value = t; q.first = false; } else R.slots.set(kind, { value: t }); },
      loose: name => { const T = R.thing(name); return T ? loose(T) : null; },
      panes(list) { if (R.shut) return; const A = u.uPane.value; let n = 0; for (const q of list) if (n < NPANE && !q.quad) {      // (quad: a pane in a roof, whose sun lies in the light map)
          const p = Array.isArray(q) ? { a: [q[2], 0], b: [q[0], 0], z0: q[1], z1: q[3], k: q[4] } : q; A.set([p.a[0], -p.a[1], p.b[0], -p.b[1], p.z0, p.z1, p.k === undefined ? 0.88 : p.k, 0], n++ * 8); } u.uPanes.value = n; if (R.mirrors) windows(R); },
free() {
        if (R.dead) return; R.dead = true; all.delete(R); if (now === R || hall === R) volume(now === R ? null : now, hall === R ? null : hall); if (eyeIn === R) eyeIn = null; BOTH.let(R); if (loan && loan.H === R) loan = null; if (peep.R === R) peep.R = null; if (mirOf && R.mirrors.includes(mirOf)) mirOf = null; if (G.parent) G.parent.remove(G); const L = [...R.kept.map(t => () => t.dispose()), ...R.own.map(q => () => { letGo(q.geometry); q.material.dispose(); }), ...(R.outer || []).map(q => () => { const i = SMALL.indexOf(q); if (i >= 0) SMALL.splice(i, 1); q.geometry.dispose(); q.material.dispose(); }), ...(R.shade1 ? [() => R.shade1.geometry.dispose()] : []), ...[...R.sets.values()].map(q => () => q.drop()), ...(R.far || []).map(h => () => { letGo(h.mesh.geometry); h.mesh.material.dispose(); }), ...R.mirrors.map(q => () => { q.mesh.geometry.dispose(); q.mesh.material.dispose(); }), ...R.alive.map(q => () => { q.geometry.dispose(); if (q.material !== UNDER) q.material.dispose(); })]; for (const f of L) job(f);
      }
    });
    const f = pack.front; R.panes(pack.panes || (f ? (([a, b], [p, q]) => [[a, f.sill, p, f.head], [p, 0.08, q, f.head], [q, f.sill, b, f.head]].filter(r => r[2] - r[0] > 0.05).map(r => [r[0] + 0.04, r[1] + 0.03, r[2] - 0.04, r[3] - 0.04]))(f.glass, f.door) : []));
    // a thing may bring a mirror's glass or flames along (told in its own space: x right, y back, z up)
    const more = []; for (const [n, list] of by) { const T = R.thing(n), M = T && T.meta; if (!M || !M.flame && !M.mirror) continue; for (const c of list) { const e = placed(c), at = q => V3(q[0], q[2], -q[1]).applyMatrix4(e); if (M.flame) for (const q of Array.isArray(M.flame[0]) ? M.flame : [M.flame]) { const p = at(q); more.push({ kind: 'flame', x: p.x, y: -p.z, z: p.y, gas: /stove|wok|burner/.test(n) }); } if (M.mirror) { const p = at(M.mirror), d = V3(0, 0, 1).transformDirection(e); more.push({ kind: 'mirror', x: p.x, y: -p.z, z: p.y, h: 180 - Math.atan2(d.x, d.z) / D2R, w: M.mirror[3], hh: M.mirror[4], arch: M.arch || 0, round: /round|oval/.test(n), own: true }); } } }
    const marks = R.marks = (pack.marks || []).map(m => stock && m.kind === 'rack' && stock.holds[m.id] ? Object.assign({}, m, { holds: stock.holds[m.id] }) : m).concat(more); R.mirrors = marks.filter(m => m.kind === 'mirror' && (m.own || !more.some(q => q.kind === 'mirror' && Math.hypot(q.x - m.x, q.y - m.y, q.z - m.z) < 0.4))).map(m => glassOn(R, m)); windows(R); living(R); if (R.look && R.look.lamps === 0 && o.lamps === undefined) R.on = 0; if (L) { job(() => lampsOf(R), R); job(() => packLight(pack, L), R); job(() => { lightParts(R, L); }, R); } if (R.window) job(() => { afar(R, by, laid); for (const q of R.own.slice()) if (!R.stay.has(q) && !R.far.some(h => h.mesh === q) && !q.material.transparent) { R.own.splice(R.own.indexOf(q), 1); q.parent.remove(q); letGo(q.geometry); q.material.dispose(); } }, R);
    R.ready = new Promise(ok => { job(() => { warm(R, ok); }, R); }); if (!R.window && pack.front && !/_front$/.test(pack.name) && (stock || (pack.copies || []).length > 5) && !(o.place && o.place.bare) && o.far !== false) R.ready.then(() => { if (!R.dead) job(() => afar(R, by, laid), R); }); return R;
  }
  // the lamps of a room, for BEAMS. (Blender's strength: so many watts of light for so many lumens, ten times that in the kit; a spot is as bright inside its cone as a bulb of four times its light)
  function lampsOf(R) {
    const L = R.beams = []; if (R.pack.arms) return;      // (a hall has some eight hundred, none of them close to anybody: what they do is in its light, and what shines there mirrors the picture all round)
    for (const l of R.pack.lamps || []) {
      const p = l.kind === 'panel', wd = l.w || 0.3, dd = l.d || 0.3; if (p && Math.max(wd, dd) > 0.7) continue; const c = l.color || [1, 0.75, 0.45], y = 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2], spot = l.kind === 'spot', W = (l.lm || 800) / 683 / y * (spot ? 4 : 1) * 10, I = p ? W / Math.PI / Math.PI : W / 4 / Math.PI / Math.PI, at = V3(...l.at), to = l.aim ? V3(...l.aim).sub(at).normalize() : V3(0, -1, 0);
      const co = p ? 0 : spot ? Math.cos(Math.min(l.deg || (l.aim ? 60 : 110), 178) / 2 * D2R) : -2; L.push({ at, to, co, soft: p ? 1 : spot ? Math.max((1 - co) * (l.soft === undefined ? 0.35 : l.soft), 0.02) : 1, r: p ? Math.min(wd, dd) / 2 : l.r || 0.03, c: c.map(v => v * I), y: y * I });
    }
    L.sort((a, b) => b.y - a.y); L.length = Math.min(L.length, NLAMP); if (!L.length) return; const u = R.U, nx = Math.ceil(R.w / 0.5), nz = Math.ceil(R.d / 0.5), a = new Uint8Array(nx * nz * 8).fill(255);
    L.forEach((l, i) => { u.uLampP.value.set([l.at.x, l.at.y, l.at.z, l.r], i * 4); u.uLampD.value.set([l.to.x, l.to.y, l.to.z, l.co], i * 4); u.uLampC.value.set([...l.c, l.soft], i * 4); });
    // how much each of them gives at most in each square; and the least that counts, so that there are never more than eight (a lamp fades out before it is left out, or the squares would show on the floor)
    const T = [], top9 = [], best = new Float32Array(L.length), Y = [0.02, 0.8, 1.6, 2.4], O = [0.5, 0.5, 0, 0, 1, 0, 0, 1, 1, 1]; for (let z = 0; z < nz; z++) for (let x = 0; x < nx; x++) {
      for (let i = 0; i < L.length; i++) { const l = L[i], all = l.co < -1; let s = 0; for (let o = 0; o < 10; o += 2) { const dx = (x + O[o]) * 0.5 - R.w / 2 - l.at.x, dz = (z + O[o + 1]) * 0.5 - R.d - l.at.z; for (let k = 0; k < 4; k++) { const dy = Y[k] - l.at.y, d2 = Math.max(dx * dx + dy * dy + dz * dz, 0.05), v = l.y / d2; if (v <= s) continue; const c = all ? 1 : smooth01(l.co - 0.05, l.co + l.soft, (dx * l.to.x + dy * l.to.y + dz * l.to.z) / Math.sqrt(d2)); if (v * c > s) s = v * c; } } best[i] = s; }
      const w = []; for (let i = 0; i < L.length; i++) if (best[i] > 0.006) w.push([best[i], i]); w.sort((p, q) => q[0] - p[0]); T.push(w); if (w[8]) top9.push(w[8][0]);
    }
    R.least = Math.max(0.006, ...top9); T.forEach((w, k) => { const x = k % nx, z = Math.floor(k / nx); for (let i = 0; i < Math.min(w.length, 8) && w[i][0] > R.least; i++) a[((z + (i >> 2) * nz) * nx + x) * 4 + (i & 3)] = w[i][1]; });
    const t = new THREE.DataTexture(a, nx, nz * 2, THREE.RGBAFormat, THREE.UnsignedByteType); t.minFilter = t.magFilter = THREE.NearestFilter; t.generateMipmaps = false; t.needsUpdate = true; R.kept.push(t); u.tLi.value = t; u.uLi.value.set(-R.w / 2, -R.d, 2, nz);
    // the same as one picture of plain numbers, for people and whatever else is not of the room (uRoomT, 12_render.js)
    const W = Math.max(NLAMP, nx), A = new Float32Array(W * (3 + nz * 2) * 4), t2 = R.lampT = new THREE.DataTexture(A, W, 3 + nz * 2, THREE.RGBAFormat, THREE.FloatType); L.forEach((l, i) => { A.set([l.at.x, l.at.y, l.at.z, l.r], i * 4); A.set([l.to.x, l.to.y, l.to.z, l.co], (W + i) * 4); A.set([...l.c, l.soft], (W * 2 + i) * 4); });
    for (let z = 0; z < nz * 2; z++) for (let x = 0; x < W; x++) for (let c = 0; c < 4; c++) A[((3 + z) * W + x) * 4 + c] = a[(z * nx + Math.min(x, nx - 1)) * 4 + c]; t2.minFilter = t2.magFilter = THREE.NearestFilter; t2.generateMipmaps = false; t2.needsUpdate = true; R.kept.push(t2);
  }
  const DULLED = { value: 1 }, MIRS = { value: 0 }, TAKE = { value: 0 }, SEEN = { value: 1 }, BEAMED = { value: 2 }, CAPS = { value: new Float32Array(NCAP * 8) }; let caps = 0, now = null, hall = null, eyeIn = null;      // now: the room everything takes its light from; hall: the outer one; eyeIn: the one of the two that the eye is in
  // ---- one thing by itself, with meshes of its own. What is in it that flows (a drink) has its corners in meters, four numbers to each (x, y, z and one to leave alone), so that its level can be moved
  // It may be carried out of the room, into another or into the street: it takes the light of wherever it is (WIDE follows the room of INTERIOR.volume; outside the light of the street does)
  function loose(T) {
    const R = WIDE, own = 'prop_' + T.name, held = T.pack.kind === 'prop' && PACKS.kept.has(own); if (held) PACKS.get(own); const G = new THREE.Group(), I = rows(1); setRow(I, 0, _m.identity().elements); I.aT.array.set([-1, 0, 0, 0]); G.name = T.name;
    for (const m of T.meshes) {
      const mat = T.mats[m.m[0]], wet = mat.liquid || /liquid|drink|soup|broth|foam/.test(mat.name || ''), g = shape(m, I), q = new THREE.Mesh(g, solid(R, T.pack, m, T.mats)); g.instanceCount = 1; q.name = mat.name || ''; q.layers.enable(LAYER); if (q.material.transparent) q.renderOrder = q.material.polygonOffset ? 1 : 3;
      if (wet) { const P = new Float32Array(m.n * 4); for (let i = 0; i < P.length; i++) P[i] = i % 4 === 3 ? m.P[i] : m.at[i % 4] + m.step * m.P[i]; g.setAttribute('aP', new THREE.BufferAttribute(P, 4)); q.material.uniforms.uAt.value = V3(); q.material.uniforms.uStep.value = 1; }
      g.boundingSphere = new THREE.Box3(V3(...m.box.slice(0, 3)), V3(...m.box.slice(3))).getBoundingSphere(new THREE.Sphere()); q.pieces = m.pieces; G.add(q);
    }
    G.eat = k => { for (const q of G.children) if (q.pieces) { let n = 0; q.pieces.forEach((p, i) => { if (i === 0 || i > k) n = Math.max(n, i); }); const L = q.pieces.filter((p, i) => i === 0 || i > k); q.eaten(L); } };
    for (const q of G.children) if (q.pieces) { const all = q.geometry.index; q.eaten = L => { const a = []; for (const [s, n] of L) for (let i = s; i < s + n; i++) a.push(all.array[i]); q.geometry.setIndex(new THREE.BufferAttribute(new Uint16Array(a), 1)); q.visible = a.length > 0; }; }
    G.free = () => { if (G.parent) G.parent.remove(G); for (const q of G.children) { const g = q.geometry; if (q.pieces) g.index = null; letGo(g); q.material.dispose(); } if (held) PACKS.drop(own); wides--; }; wides++; return G;
  }

  const WIDE = { inv: new THREE.Matrix4(), box: [V3(), V3(0, 0, -1e6)], d: 0, look: null, with: {}, pack: { with: {} }, U: null, slots: new Map(), slot: () => DULL, glowS: { value: V3(1, 1, 1) } }; WIDE.U = common(WIDE, new THREE.Object3D());
  const FOLLOW = ['uRoomI', 'uRoomM', 'uBox0', 'uBox1', 'tG', 'uGA', 'uGB', 'uGN', 'tR', 'uRC', 'uSD', 'uSC', 'uPane', 'uPanes', 'uGlowK', 'tSh', 'uS2', 'uSh', 'uCaps', 'uLampP', 'uLampD', 'uLampC', 'uLi', 'tLi', 'uLeast']; WIDE.keep = {}; for (const k of FOLLOW) WIDE.keep[k] = WIDE.U[k].value;
  let wides = 0; function follow(R) {
    const f = R && R.up ? R.U : null, u = WIDE.U; WIDE.keep.uSD.copy(sunDir); for (const k of FOLLOW) u[k].value = f ? f[k].value : WIDE.keep[k]; u.uSB.value.set(sunLight.shadow.bias * 2, sunFar.shadow.bias, 1 / (2 * SHADOW_R[0]), sunLight.shadow.mapSize.x);
  }
  function outdoors() {
    const c = GU.uSunC.value; OUT.uOutC.value.set(c.r, c.g, c.b); sides(); ['uOut0', 'uOut1', 'uOut2'].forEach((k, r) => { const v = OUT[k].value.set(0, 0, 0); for (let i = r * SIDES; i < (r + 1) * SIDES; i++) v.add(_t.set(around[i * 4], around[i * 4 + 1], around[i * 4 + 2])); v.multiplyScalar(1 / SIDES); if (todName === 'night') v.add(_t.set(0.12, 0.085, 0.05)); });      // (at night some of the street lamps' light)
  }

  // ----------------------------------------------------------------------------- pictures the game draws itself
  const lettering = c => { const t = new THREE.CanvasTexture(c); t.internalFormat = 'SRGB8_ALPHA8'; t.minFilter = THREE.LinearMipmapLinearFilter; t.anisotropy = Math.min(16, MAXANISO); return t; };
  // the letters a place writes its name in. Fonts that most computers have, the next best where one is missing
  const LETTERS = [['600', 'Georgia, "Times New Roman", serif', 0.02], ['700', '"Overpass", "Futura", "Century Gothic", sans-serif', 0.10, 1], ['italic 600', '"Palatino Linotype", Palatino, "Book Antiqua", serif', 0], ['300', '"Gill Sans", "Gill Sans MT", "Trebuchet MS", sans-serif', 0.16, 1], ['700', '"Rockwell", "Courier New", serif', 0.02], ['400', '"Didot", "Bodoni MT", "Playfair Display", Georgia, serif', 0.05, 1], ['italic 700', '"Brush Script MT", "Segoe Script", "Snell Roundhand", cursive', 0]];
  const light = c => { const q = typeof c === 'string' ? c : c && (c.tint || c.color); if (!q) return 0.6; const [r, g, b] = lin(q); return 0.2 * r + 0.7 * g + 0.1 * b; };
  // what is printed (menus, boards, a name in the lettering of the house) is PRINT's work (87_print.js), where it knows the place. Its fonts have to arrive first: until then a quiet card hangs there
  const later = f => { try { return f(); } catch (e) { return null; } };      // (what is only read further down in the page)
  function printed(R, kind, w, h, o, glow, q) {
    const T = later(() => PRINT), M = T && o.poi && later(() => KITCHEN.menu(o.poi)), l = R.look || {}, name = kind === 'name', lit = /^(screen|board)(\d+|_vita)$/.exec(kind), Z = lit && later(() => SCREENS), poi = /_vita$/.test(kind) && later(() => KITCHEN.second(o.place || {}, { id: 'vita' })) || o.poi; if (!M || lit && !Z || !(name ? l.letters === undefined : lit || /^(menu|board|list)/.test(kind))) return null; const dots = Math.min(name ? 420 : lit ? 620 : 900, 2000 / Math.max(w, h));      // (screen0, board0 and so on: the boards over the counters of the mall, 87_screens.js: a card told on several of them; _vita: the second counter of a store with two)
    const draw = () => {
      if (lit) return Z.draw(poi, +lit[2] || 0, +lit[2] >= 0 && new Set((R.pack && R.pack.mats || []).map(m => m.show || '').filter(s => s.startsWith(lit[1]) && +s.slice(lit[1].length) >= 0 && s !== lit[1])).size || 1, w, h, dots); if (!name) return T.slot(/^(menu|board|list)/.exec(kind)[0], poi, w, h, dots, l.boardBack && kind.startsWith('board') ? { back: l.boardBack, ink: l.boardInk || '#2a2521' } : null); const W = Math.round(w * dots), H = Math.round(h * dots), c = mkCanvas(W, H), g = c.getContext('2d'); if (l.nameBack) { g.fillStyle = l.nameBack; g.fillRect(0, 0, W, H); }
      const t = l.nameText || M.short || o.name, ff = px => T.FACES[l.nameFace] ? T.font(l.nameFace, px) : T.face(M.style, 'name', px); let px = H * 0.70; g.font = ff(px); const wide = g.measureText(t).width; if (wide > W * 0.94) { px *= W * 0.94 / wide; g.font = ff(px); } g.fillStyle = l.nameInk || (glow ? '#ffedd0' : light(l.wall) > 0.35 && !l.nameBack ? '#2a2521' : '#f3ead9'); g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(t, W / 2, H * 0.53); return c;
    };
    const go = () => job(() => { if (!q.first) return; const c = draw(); if (!c) return; const t = lettering(c); R.kept.push(t); q.first = false; q.value = t; renderer.initTexture(t); }, R); (lit ? Z.ready(poi) : name && T.FACES[l.nameFace] ? T.load(l.nameFace) : T.fonts(M)).then(go, go); const c = mkCanvas(8, 8), g = c.getContext('2d'); if (!name || l.nameBack) { g.fillStyle = name ? l.nameBack : lit ? '#8f8c86' : kind.startsWith('menu') ? '#f4efe4' : '#25282a'; g.fillRect(0, 0, 8, 8); } q.first = true; return c;
  }
  function paint(R, kind, w, h, o) {
    const l = R.look || {}, seed = Math.floor(hashStr((o.name || R.name) + '|' + (o.seed || 0)) * 4e9), rnd = mulberry(seed ^ Math.floor(hashStr(kind) * 1e9)), dots = (m, d) => Math.round(clamp(m * d, 32, 2048));
    if (kind === 'name') {
      const d = Math.min(420, 1500 / w), W = dots(w, d), H = dots(h, d), c = mkCanvas(W, H), g = c.getContext('2d'), f = LETTERS[l.letters === undefined ? Math.floor(rnd() * LETTERS.length) : l.letters], t = (f[3] ? String(o.name || '').toUpperCase() : String(o.name || '')); if (l.nameBack) { g.fillStyle = l.nameBack; g.fillRect(0, 0, W, H); }
      let s = H * 0.72; const set = () => { g.font = f[0] + ' ' + s + 'px ' + f[1]; }; set(); const gap = () => s * f[2], long = () => [...t].reduce((a, q) => a + g.measureText(q).width + gap(), -gap()); const L = long(); if (L > W * 0.94) { s *= W * 0.94 / L; set(); } g.fillStyle = l.nameInk || (o.glow ? '#ffedd0' : light(l.wall) > 0.35 && !l.nameBack ? '#2a2521' : '#f3ead9'); g.textBaseline = 'middle'; let x = (W - long()) / 2;
      if (f[2]) for (const q of t) { g.fillText(q, x, H * 0.52); x += g.measureText(q).width + gap(); } else g.fillText(t, x, H * 0.52); return c;
    }
    const v = l[kind], a = v && typeof v === 'object' ? art[v.art || 'words'] : art[v] || art[l.art && l.art[kind]] || art[kind], d = Math.min(900, (a && a.dots || 1100) / Math.max(w, h)), W = dots(w, d), H = dots(h, d), c = mkCanvas(W, H), g = c.getContext('2d'); if (a) { const p = a(g, W, H, l, rnd, v || {}); if (p && p.then) c.later = p; return c; }
    // no picture asked for by name: a quiet one, bands and arcs in the room's own colors
    const own = [l.wall, l.wall2, l.wood, l.seat, l.panel, l.cloth].map(q => typeof q === 'string' ? q : q && q.tint).filter(Boolean), tone = i => own.length ? own[i % own.length] : ['#c9b79c', '#7c8a80', '#a4573c', '#2f3d45', '#e2d6bf'][i % 5]; g.fillStyle = '#ece5d8'; g.fillRect(0, 0, W, H);
    if (/^(menu|board|list|screen)/.test(kind)) { g.fillStyle = kind === 'menu' ? '#f4efe4' : '#25282a'; g.fillRect(0, 0, W, H); g.fillStyle = kind === 'menu' ? '#3a342c' : '#e9e4d8'; for (let y = H * 0.16; y < H * 0.9; y += H * 0.075) { const x = W * 0.09, n = W * (0.3 + 0.3 * rnd()); g.fillRect(x, y, n, H * 0.018); g.fillRect(W * 0.84, y, W * 0.07, H * 0.018); } return c; }
    for (let i = 0; i < 5; i++) { g.fillStyle = tone(i); g.globalAlpha = 0.85; g.beginPath(); const r = Math.min(W, H) * (0.12 + 0.26 * rnd()), x = W * (0.15 + 0.7 * rnd()), y = H * (0.2 + 0.6 * rnd()); if (rnd() < 0.5) g.arc(x, y, r, rnd() < 0.5 ? Math.PI : 0, 6.2832); else g.rect(x - r, y - r * 0.4, r * 2, r * 0.8); g.fill(); } g.globalAlpha = 1; return c;
  }

  // ----------------------------------------------------------------------------- small things that live: candle flames, steam over cups and pots, turning fans
  // Upright pictures that turn toward the eye. aQ: where its foot is and how wide it is (m); aS: how high, a number of its own, what it is (0 a flame, 1 steam, 2 a ring of gas flames)
  const WISPV = HEAD + `
uniform mat4 modelMatrix, viewMatrix, projectionMatrix; uniform vec3 cameraPosition; in vec3 position; in vec4 aQ, aS; out vec2 vT; flat out vec4 vS; out vec3 vP;
void main() { vec3 e = ( uRoomI * vec4( cameraPosition, 1.0 ) ).xyz - aQ.xyz, r = normalize( vec3( e.z, 0.0, - e.x ) + 1e-5 ); vT = position.xy; vS = aS; vP = aQ.xyz + r * position.x * aQ.w * 0.5 + vec3( 0.0, position.y * aS.x, 0.0 ) + normalize( vec3( e.x, 0.0, e.z ) + 1e-5 ) * 0.012 * step( aS.z, 0.5 ); gl_Position = projectionMatrix * ( viewMatrix * ( modelMatrix * vec4( vP, 1.0 ) ) ); }`;
  const WISPF = HEAD + GRID + `
uniform vec3 uGlowK; uniform float uExpo, uTime; uniform sampler2D tNoise; in vec2 vT; flat in vec4 vS; in vec3 vP; layout( location = 0 ) out vec4 o;
void main() {
 float x = vT.x, y = vT.y, s = vS.y * 61.7;
 if ( vS.z < 0.5 ) {                                          // a flame: blue and thin at the wick, a dark heart, then yellow-white up to its tip; it leans and stretches a little all the time
  float t = uTime * 1.3 + s, w = ( sin( t * 3.1 ) + sin( t * 7.7 + 1.3 ) * 0.6 + sin( t * 13.0 ) * 0.25 ) * 0.10, k = 0.80 + 0.07 * sin( t * 5.3 ) + 0.05 * sin( t * 11.9 + 2.0 ), v = y / k; x = x * 2.2 - w * v * v; float r = 0.62 * sqrt( clamp( v * 5.0, 0.0, 1.0 ) ) * pow( clamp( 1.0 - v, 0.0, 1.0 ), 0.62 ) * 1.15, d = abs( x ) / max( r, 1e-3 ), in1 = smoothstep( 1.0, 0.55, d ) * step( 0.0, v ) * step( v, 1.0 );
  float heart = exp( - pow( ( v - 0.12 ) / 0.12, 2.0 ) ) * ( 1.0 - d * 0.6 ); vec3 c = mix( vec3( 1.0, 0.52, 0.13 ), vec3( 1.0, 0.80, 0.46 ), smoothstep( 1.0, 0.1, d ) ) * ( 1.0 - 0.75 * heart ) * smoothstep( 0.02, 0.30, v ) * 9.0 + vec3( 0.10, 0.20, 0.9 ) * smoothstep( 0.22, 0.02, v ) * 0.7;
  float halo = exp( - ( vT.x * vT.x * 5.0 + ( y - 0.45 ) * ( y - 0.45 ) * 7.0 ) ) * smoothstep( 1.0, 0.55, max( abs( vT.x ), abs( y - 0.5 ) * 2.0 ) ) * 0.10; o = vec4( ( c * in1 + vec3( 1.0, 0.55, 0.2 ) * halo ) * uGlowK * uExpo, 0.0 ); return;
 }
 if ( vS.z > 1.5 ) {                                          // gas: a ring of small blue tongues, seen from the side
  float a = 0.0; vec3 c = vec3( 0.0 ); for ( int i = 0; i < 14; i ++ ) { float ph = float( i ) / 14.0 * 6.2831853, px = cos( ph ) * 0.80, py = 0.16 + sin( ph ) * 0.10, l = 0.55 + 0.10 * sin( uTime * 9.0 + float( i ) * 2.4 + s ), v = ( y - py ) / l, w = 0.085 * sqrt( clamp( v * 6.0, 0.0, 1.0 ) ) * pow( clamp( 1.0 - v, 0.0, 1.0 ), 0.8 ), k = smoothstep( w, w * 0.3, abs( x - px ) ) * step( 0.0, v ) * step( v, 1.0 ); c += mix( vec3( 0.10, 0.28, 1.0 ), vec3( 0.35, 0.55, 1.0 ), smoothstep( 0.25, 0.0, v ) ) * k * ( 1.0 - 0.5 * v ); } o = vec4( c * 1.1 * uGlowK * uExpo, 0.0 ); return;
 }
 float t = uTime * 0.16 + s; vec2 u = vec2( x * 0.32 + s, y * 0.55 - t ); float a = texture( tNoise, u * 0.42 ).r, b = texture( tNoise, vec2( x * 0.5 - s, y * 0.8 - t * 1.7 ) * 0.5 + a * 0.35 ).g;      // steam: threads that rise, widen and are gone
 x += ( a - 0.5 ) * 1.3 * y; float wd = 0.22 + 0.62 * y, m = smoothstep( wd, wd * 0.2, abs( x ) ) * smoothstep( 0.0, 0.10, y ) * pow( 1.0 - y, 1.4 ), k = m * smoothstep( 0.30, 0.72, b * 0.65 + a * 0.5 ) * 0.42 * vS.w; o = vec4( arrives( vP, vec3( 0.0, 1.0, 0.0 ) ) * 0.9 * k * uExpo, k );
}`;
  function wisps(R, L) {
    const n = L.length, g = new THREE.InstancedBufferGeometry(), Q = new Float32Array(n * 4), S = new Float32Array(n * 4), b = new THREE.Box3(); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array([-1, 0, 0, 1, 0, 0, 1, 1, 0, -1, 1, 0]), 3)); g.setIndex([0, 1, 2, 0, 2, 3]);
    L.forEach((m, i) => { const st = m.kind === 'steam', w = m.w || m.r * 2 || (st ? 0.16 : m.gas ? 0.17 : 0.055), h = m.hh || (st ? 0.30 : m.gas ? 0.05 : 0.055); Q.set([m.x, m.z, -m.y, w], i * 4); S.set([h, (i * 0.37 + hashStr(m.x + ',' + m.y)) % 1, st ? 1 : m.gas ? 2 : 0, m.k === undefined ? 1 : m.k], i * 4); b.expandByPoint(V3(m.x - w, m.z, -m.y - w)); b.expandByPoint(V3(m.x + w, m.z + h, -m.y + w)); });
    g.setAttribute('aQ', new THREE.InstancedBufferAttribute(Q, 4)); g.setAttribute('aS', new THREE.InstancedBufferAttribute(S, 4)); g.instanceCount = n; g.boundingSphere = b.getBoundingSphere(new THREE.Sphere());
    const q = new THREE.Mesh(g, new THREE.RawShaderMaterial({ glslVersion: THREE.GLSL3, uniforms: Object.assign({}, R.U, { uGlowK: R.glowS }), vertexShader: WISPV, fragmentShader: WISPF, transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: THREE.CustomBlending, blendEquation: THREE.AddEquation, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor, blendSrcAlpha: THREE.ZeroFactor, blendDstAlpha: THREE.OneFactor })); q.matrixAutoUpdate = false; q.renderOrder = 5; q.layers.enable(LAYER); q.name = 'wisps'; R.G.add(q); return q;
  }
  function living(R) { const L = R.marks.filter(m => m.kind === 'flame' || m.kind === 'steam'); R.alive = L.length ? [wisps(R, L)] : []; R.fans = R.marks.filter(m => m.kind === 'fan' && m.part); }

  // ----------------------------------------------------------------------------- screens on the wall: a match is on (slot "screen", if nobody puts something else there). Drawn ten times a second, and only while somebody can see it
  const TV = (() => {
    let c = null, g = null, t = null, at = 0, next = 0; const W = 512, H = 288, r = mulberry(9), men = Array.from({ length: 22 }, (_, i) => ({ s: i < 11 ? 0 : 1, x: (i % 11) / 11 * 90 + 6 + r() * 8, y: 6 + r() * 52, p: r() * 60, q: 0.6 + r() * 0.8 }));
    // a camera high up at the side line, which follows the ball: meters on the pitch (105 x 68) -> dots
    function draw() {
      const ball = [52 + 40 * Math.sin(at * 0.21) + 7 * Math.sin(at * 0.9), 34 + 22 * Math.sin(at * 0.33 + 1)], cx = clamp(ball[0], 26, 79), z = (x, y) => { const d = 58 + (68 - y) * 0.95, k = 560 / d; return [W / 2 + (x - cx) * k, H * 0.20 + (118 - 1.0 * d) * -1.0 + (1 / d - 1 / 122) * 26500, k]; }, L = (...p) => { g.beginPath(); p.forEach(([x, y], i) => { const q = z(x, y); i ? g.lineTo(q[0], q[1]) : g.moveTo(q[0], q[1]); }); g.stroke(); };
      g.fillStyle = '#1c2430'; g.fillRect(0, 0, W, H); for (let y = 0; y < 5; y++) for (let x = 0; x < 86; x++) { const k = hashStr(x * 7 + y * 131 + Math.floor(cx)) ; g.fillStyle = ['#39414e', '#5b4a48', '#7d7467', '#2b3340', '#8a3f3b'][Math.floor(k * 5)]; g.fillRect(x * 6 + (k - 0.5) * 3, y * 7 + 2, 4, 6); }
      const top = z(0, 70)[1]; g.fillStyle = '#e8e8e4'; g.fillRect(0, top - 9, W, 9); for (let i = 0; i < 7; i++) { g.fillStyle = ['#274b7a', '#a23b2e', '#e8e8e4', '#2f6b4a'][i % 4]; g.fillRect(((i * 90 - cx * 9) % 630 + 630) % 630 - 60, top - 8, 84, 7); }
      for (let i = -2; i < 24; i++) { const a = z(i * 5.25, 70), b = z(i * 5.25 + 5.25, 70), e = z(i * 5.25 + 5.25, -4), f = z(i * 5.25, -4); g.fillStyle = i & 1 ? '#3f7a35' : '#478540'; g.beginPath(); g.moveTo(a[0], a[1]); g.lineTo(b[0] + 1, b[1]); g.lineTo(e[0] + 1, e[1]); g.lineTo(f[0], f[1]); g.fill(); }
      g.strokeStyle = 'rgba(240,244,236,0.8)'; g.lineWidth = 1.6; L([0, 0], [105, 0], [105, 68], [0, 68], [0, 0]); L([52.5, 0], [52.5, 68]); L([0, 14], [16.5, 14], [16.5, 54], [0, 54]); L([105, 14], [88.5, 14], [88.5, 54], [105, 54]); L(...Array.from({ length: 25 }, (_, i) => [52.5 + 9.15 * Math.cos(i / 24 * 6.2832), 34 + 9.15 * Math.sin(i / 24 * 6.2832)]));
      const P = men.map(m => { const k = 0.35, x = m.x + (ball[0] - 52) * k * (m.x > 8 && m.x < 98 ? 1 : 0.1) + 4 * Math.sin(at * 0.5 * m.q + m.p), y = m.y + (ball[1] - 34) * 0.25 + 3 * Math.cos(at * 0.6 * m.q + m.p * 2); return [x, y, m]; }).sort((a, b) => b[1] - a[1]);
      for (const [x, y, m] of P) { const q = z(x, y), k = q[2] / 9, s = Math.sin(at * 9 * m.q + m.p) * 2.2 * k; g.fillStyle = 'rgba(10,30,10,0.35)'; g.beginPath(); g.ellipse(q[0] + 4 * k, q[1], 7 * k, 2 * k, 0, 0, 7); g.fill(); g.strokeStyle = m.s ? '#f2f2ee' : '#20304e'; g.lineWidth = 2.2 * k; g.beginPath(); g.moveTo(q[0] + s, q[1]); g.lineTo(q[0], q[1] - 8 * k); g.lineTo(q[0] - s, q[1]); g.stroke(); g.fillStyle = m.s ? '#f2f2ee' : '#c0392b'; g.fillRect(q[0] - 2.6 * k, q[1] - 15 * k, 5.2 * k, 8 * k); g.fillStyle = '#a57a5a'; g.beginPath(); g.arc(q[0], q[1] - 17 * k, 1.9 * k, 0, 7); g.fill(); }
      { const q = z(ball[0] + 1.2 * Math.sin(at * 3), ball[1]); g.fillStyle = '#fff'; g.beginPath(); g.arc(q[0], q[1] - 2, 2.1, 0, 7); g.fill(); }
      g.fillStyle = 'rgba(14,18,26,0.88)'; g.fillRect(18, 14, 132, 20); g.fillStyle = '#c0392b'; g.fillRect(18, 14, 4, 20); g.fillStyle = '#f4f4f0'; g.font = '700 12px "Overpass", sans-serif'; g.textBaseline = 'middle'; const s = Math.floor(at + 2460); g.fillText('EAST  1 - 1  WEST', 28, 25); g.fillStyle = '#e8c15a'; g.fillText(Math.floor(s / 60) + ':' + String(s % 60).padStart(2, '0'), 154, 25);
    }
    return { get tex() { if (!t) { c = mkCanvas(W, H); g = c.getContext('2d'); draw(); t = new THREE.CanvasTexture(c); t.internalFormat = 'SRGB8_ALPHA8'; t.minFilter = THREE.LinearFilter; t.generateMipmaps = false; } return t; }, step(dt) { if (!t) return; at += dt; if ((next -= dt) > 0) return; next = 0.1; draw(); t.needsUpdate = true; } };
  })();

  // ----------------------------------------------------------------------------- mirrors. The one that is seen largest is drawn: the room as it is seen by an eye behind the glass, at most one for each picture
  let mirRT = null, mirBlank = null; const mcam = new THREE.PerspectiveCamera(), _p = V3(), _n = V3(), _e = V3(), _t = V3(), _o = V3(), _pl = new THREE.Plane(), _c4 = V4(), _q = V4();
  function glassOn(R, m) {      // (m.rects: a window of several panes; the corners of each, from the middle of all)
    const w = m.w || 0.6, hh = m.hh || 1.2, g = new THREE.InstancedBufferGeometry(), a = (180 - m.h) * D2R, I = rows(1), L = m.rects || [[-w / 2, -hh / 2, w / 2, hh / 2]], P = [], U0 = [], ix = []; L.forEach(([x0, y0, x1, y1], i) => { for (const [x, y] of [[x0, y0], [x1, y0], [x1, y1], [x0, y1]]) { P.push(x, y, m.thin ? 0 : 0.004, 65280); U0.push(x / w + 0.5, y / hh + 0.5); } ix.push(i * 4, i * 4 + 1, i * 4 + 2, i * 4, i * 4 + 2, i * 4 + 3); }); const n = L.length * 4;
    g.setAttribute('aP', new THREE.BufferAttribute(new Float32Array(P), 4)); g.setAttribute('aN', new THREE.BufferAttribute(new Int16Array(n * 2), 2, true)); g.setAttribute('aU', new THREE.BufferAttribute(new Float32Array(U0), 2)); g.setAttribute('aL', new THREE.BufferAttribute(new Uint16Array(n * 2), 2, true)); g.setIndex(ix);
    setRow(I, 0, _m.makeRotationY(a).setPosition(m.x, m.z, -m.y).elements); I.aT.array.set([-1, 0, 0, 0]); for (const k in I) g.setAttribute(k, I[k]); g.instanceCount = 1; g.boundingSphere = new THREE.Sphere(V3(m.x, m.z, -m.y), Math.hypot(w, hh) / 2);
    const A = new Float32Array(NPAL * 4).fill(1), B = new Float32Array(NPAL * 4).fill(0); B[3] = 1; const U = Object.assign({ uAt: { value: V3() }, uStep: { value: 1 }, uUV: { value: V3(0, 0, 1) }, uPA: { value: A }, uPB: { value: B }, uPC: { value: new Float32Array(NPAL * 4) }, tM: { value: BLACK }, uMM: { value: new THREE.Matrix4() }, uMV: { value: new THREE.Vector2(1, 1) }, uOn: { value: 0 }, uThin: { value: m.thin ? 1 : 0 }, uRound: { value: m.round ? 1 : 0 }, uArch: { value: m.arch || 0 }, uWH: { value: new THREE.Vector2(w, hh) } }, R.U), add = m.thin ? { transparent: true, depthWrite: false, blending: THREE.CustomBlending, blendEquation: THREE.AddEquation, blendSrc: THREE.OneFactor, blendDst: THREE.OneFactor, blendSrcAlpha: THREE.ZeroFactor, blendDstAlpha: THREE.OneFactor } : {}, mesh = new THREE.Mesh(g, new THREE.RawShaderMaterial(Object.assign({ glslVersion: THREE.GLSL3, uniforms: U, vertexShader: VERT, fragmentShader: GLASSY }, add)));
    mesh.matrixAutoUpdate = false; mesh.name = m.thin ? 'window' : 'mirror'; mesh.layers.enable(LAYER); if (m.thin) mesh.renderOrder = 4; R.G.add(mesh); return { mesh, U, at: V3(m.x, m.z, -m.y), n: V3(Math.sin(a), 0, Math.cos(a)), w, hh, on: true, thin: !!m.thin };
  }
  // When it is darker out than in, the glass of a window shows the room as well, a twelfth of it and more at a slant: the panes that lie in one plane are one such mirror, seen from within only. (The glass of a door is left out:
  // it swings)
  function windows(R) {
    for (const m of R.mirrors) if (m.thin) { R.G.remove(m.mesh); m.mesh.geometry.dispose(); m.mesh.material.dispose(); } R.mirrors = R.mirrors.filter(m => !m.thin); const A = R.U.uPane.value, G = new Map(), dr = !R.pack.panes && R.pack.front && R.pack.front.door;
    for (let i = 0; i < R.U.uPanes.value; i++) { const [ax, az, bx, bz, y0, y1] = A.subarray(i * 8, i * 8 + 6), l = Math.hypot(bx - ax, bz - az); if (l < 0.12 || dr && Math.min(ax, bx) > dr[0] - 0.12 && Math.max(ax, bx) < dr[1] + 0.12) continue; const nx = (az - bz) / l, nz = (bx - ax) / l, off = nx * ax + nz * az, k = Math.round(Math.atan2(nx, nz) * 20) + '|' + Math.round(off * 20); (G.get(k) || G.set(k, []).get(k)).push([nx, nz, off, ax * nz - az * nx, bx * nz - bz * nx, y0, y1]); }
    for (const L of G.values()) { const [nx, nz, off] = L[0], lo = Math.min(...L.map(q => Math.min(q[3], q[4]))), hi = Math.max(...L.map(q => Math.max(q[3], q[4]))), y0 = Math.min(...L.map(q => q[5])), y1 = Math.max(...L.map(q => q[6])), c = (lo + hi) / 2, y = (y0 + y1) / 2; R.mirrors.push(glassOn(R, { thin: true, x: nx * off + nz * c, z: y, y: -(nz * off - nx * c), h: 180 - Math.atan2(nx, nz) / D2R, w: hi - lo, hh: y1 - y0, rects: L.map(q => [Math.min(q[3], q[4]) - c, q[5] - y, Math.max(q[3], q[4]) - c, q[6] - y]) })); }
  }
  // how many dots a mirror takes up in the picture: no more than that are drawn of what it shows (and half as many each way in the faint glass of a window)
  let mirOf = null, mirOdd = 0; const _v4 = V4(), _pv = new THREE.Matrix4();
  function covers(R, m, cam, right) {
    const s = POST.state(), W = s.w || innerWidth, H = s.h || innerHeight; _pv.multiplyMatrices(cam.projectionMatrix, _pv.copy(cam.matrixWorld).invert()).multiply(R.G.matrixWorld); let x0 = 1e9, y0 = 1e9, x1 = -1e9, y1 = -1e9, near = false;
    for (const [a, b] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) { _v4.set(m.at.x + right.x * a * m.w / 2, m.at.y + b * m.hh / 2, m.at.z + right.z * a * m.w / 2, 1).applyMatrix4(_pv); if (_v4.w < 0.05) { near = true; break; } const x = _v4.x / _v4.w, y = _v4.y / _v4.w; x0 = Math.min(x0, x); x1 = Math.max(x1, x); y0 = Math.min(y0, y); y1 = Math.max(y1, y); }
    let w = near ? W * 1.2 : (x1 - x0) / 2 * W, h = near ? H * 1.2 : (y1 - y0) / 2 * H; const most = 6.5e5, k = Math.min(1, Math.sqrt(most / Math.max(w * h, 1))) * (m.thin ? 0.5 : 1); return [clamp(Math.round(w * k), 48, mirRT.width), clamp(Math.round(h * k), 48, mirRT.height)];
  }
  // the room for a moment as it is drawn from afar
  function simply(R, f) { if (!R.afar) { f(); return; } const L = [], put = (q, v) => { L.push(q, q.visible); q.visible = v; }; for (const h of R.far) put(h.mesh, true); for (const s of R.sets.values()) for (const q of s.meshes) put(q, R.stay.has(q)); for (const q of R.own) put(q, R.stay.has(q)); for (const q of R.alive) put(q, false); f(); for (let i = L.length - 2; i >= 0; i -= 2) L[i].visible = L[i + 1]; }
  function reflect(R, cam) {
    let best = null, most = 0; _e.setFromMatrixPosition(cam.matrixWorld).applyMatrix4(R.inv); cam.getWorldDirection(_t).transformDirection(R.inv);
    for (const m of R.mirrors) { m.U.uOn.value = 0; if (!m.on || !m.mesh.visible || m.thin && POST.Q.level < 3) continue; _o.subVectors(_e, m.at); const d = _o.dot(m.n), l = _o.length(); if (d < 0.02 || l > (m.thin ? 14 : 9)) continue; _p.copy(_o).multiplyScalar(-1 / l); const c = _p.dot(_t); if (c < 0.1 && l > Math.max(m.w, m.hh)) continue; const s = m.w * m.hh * d / (l * l * l) * (0.2 + Math.max(c, 0)) * (m.thin ? 0.12 : 1); if (s > most) { most = s; best = m; } } if (!best || most < (best.thin ? 0.0015 : 0.004)) return;
    if (best.thin && mirOf === best && (mirOdd ^= 1)) { best.U.uOn.value = 1; return; }      // (the picture of the time before does once more)
    const [lw, lh] = [1024, 1024], q = POST.Q.level; if (!mirRT || mirRT.q !== q) { mirOf = null; if (mirRT) { if (mirRT.depthTexture) mirRT.depthTexture.dispose(); mirRT.dispose(); } const k = q > 2 ? 1 : q > 0 ? 0.7 : 0.5; mirRT = POST.canvas(Math.round(lw * k), Math.round(lh * k)); mirRT.q = q; }
    // the eye behind the glass sees out through it as through a window: the four corners of the glass give the picture's edges
    const m = best, right = _p.set(m.n.z, 0, -m.n.x), d = _o.subVectors(_e, m.at).dot(m.n), ex = _o.dot(right), ey = _o.y, near = Math.max(d, 0.02), k = near / d; mcam.matrixAutoUpdate = false; const [mw, mh] = covers(R, m, cam, right); const at = V3().copy(_e).addScaledVector(m.n, -2 * d);      // (looking along the mirror's normal, out into the room)
    const M = new THREE.Matrix4().makeBasis(V3().copy(right).negate(), V3(0, 1, 0), V3().copy(m.n).negate()); M.setPosition(at); mcam.matrixWorld.multiplyMatrices(R.G.matrixWorld, M); mcam.matrixWorldInverse.copy(mcam.matrixWorld).invert(); mcam.matrix.copy(mcam.matrixWorld);
    const l = (-m.w / 2 + ex) * k, r = (m.w / 2 + ex) * k, b = (-m.hh / 2 - ey) * k, t = (m.hh / 2 - ey) * k; mcam.projectionMatrix.makePerspective(l, r, t, b, near, 60); mcam.projectionMatrixInverse.copy(mcam.projectionMatrix).invert(); mcam.layers.set(LAYER);
    const rt0 = renderer.getRenderTarget(), au = renderer.shadowMap.autoUpdate, bg = scene.background; m.mesh.visible = false; renderer.shadowMap.autoUpdate = false; m.U.tM.value = BLACK; mirRT.viewport.set(0, 0, mw, mh); const see = () => outside(R, GU.uExpo.value, () => { renderer.setRenderTarget(mirRT); renderer.render(scene, mcam); renderer.setRenderTarget(rt0); }); if (m.thin) simply(R, see); else see(); mirOf = m; mirOdd = 0; const sx = mw / mirRT.width, sy = mh / mirRT.height; m.U.uMV.value.set(sx - 0.5 / mirRT.width, sy - 0.5 / mirRT.height); renderer.shadowMap.autoUpdate = au; scene.background = bg; m.mesh.visible = true;
    m.U.tM.value = mirRT.texture; m.U.uOn.value = 1; m.U.uMM.value.set(0.5 * sx, 0, 0, 0.5 * sx, 0, 0.5 * sy, 0, 0.5 * sy, 0, 0, 0.5, 0.5, 0, 0, 0, 1).multiply(mcam.projectionMatrix).multiply(new THREE.Matrix4().copy(M).invert());
  }
  // a light map as it comes ready made from the worker: three numbers with a common exponent to a dot (RGB9_E5)
  function nine(a, w, h) {
    const t = gl.createTexture(), o = new THREE.Texture(), S = renderer.state, P = (k, v) => gl.texParameteri(gl.TEXTURE_2D, k, v); S.activeTexture(gl.TEXTURE0); S.bindTexture(gl.TEXTURE_2D, t); gl.pixelStorei(gl.UNPACK_ALIGNMENT, 4); gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, false); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, false); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGB9_E5, w, h, 0, gl.RGB, gl.UNSIGNED_INT_5_9_9_9_REV, a); P(gl.TEXTURE_MIN_FILTER, gl.LINEAR); P(gl.TEXTURE_MAG_FILTER, gl.LINEAR); P(gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE); P(gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE); S.unbindTexture(); renderer.properties.get(o).__webglTexture = t; o.addEventListener('dispose', () => gl.deleteTexture(t)); return o;
  }
  // the light in the air, all sets of it on the finest net that one of them has (that of the lamps), as plain numbers: P.net, P.air[set]
  function airOf(P, S, L) {
    const N = P.net = S.lamps.net || L.grid, [nx, ny, nz] = N.n, n = nx * ny * nz; P.air = {}; for (const k in S) {
      const q = S[k], a = q.grid; if (!a) continue; const g = q.net || L.grid, o = P.air[k] = new Float32Array(n * 18), t = q.top / 65025; if (g === N || a.length === o.length) { for (let i = 0; i < o.length; i++) o[i] = a[i] * a[i] * t; continue; }
      const [mx, my, mz] = g.n, at = (i, c, m) => { const v = clamp((N.at[c] + i * N.step[c] - g.at[c]) / g.step[c], 0, m - 1), b = Math.min(Math.floor(v), Math.max(m - 2, 0)); return [b, Math.min(b + 1, m - 1), v - b]; };
      for (let z = 0, i = 0; z < nz; z++) for (let y = 0; y < ny; y++) for (let x = 0; x < nx; x++, i += 18) { const X = at(x, 0, mx), Y = at(y, 1, my), Z = at(z, 2, mz); for (let e = 0; e < 8; e++) { const w = (e & 1 ? X[2] : 1 - X[2]) * (e & 2 ? Y[2] : 1 - Y[2]) * (e & 4 ? Z[2] : 1 - Z[2]) * t; if (w <= 0) continue; const j = (X[e & 1] + mx * (Y[e >> 1 & 1] + my * Z[e >> 2])) * 18; for (let c = 0; c < 18; c++) o[i + c] += a[j + c] * a[j + c] * w; } }
    }
  }
  // In the stores of a mall the eye goes further, as a camera does that is set for each of them: whatever color their lamps and their wood throw on a white wall, it is a warm white in the end, red to blue no more than WARM, but for a seventh of what goes beyond that.
  // c: what arrives at a white card in there, by its brightness -> what each color of the lamps is to be multiplied by. (Light in a color of its own, magenta or green, is meant so and stays)
  const WARM = 1.18; function purer(c, warm = WARM) { const r = c[0] / c[2], l = Math.log(r), most = r > 1 ? Math.log(warm) : -Math.log(0.95), p = Math.min(1, most / Math.max(Math.abs(l), 1e-4)); return c.map(v => Math.pow(v, -0.85 * (1 - p))); }
  function packLight(P, L) {
    const S = L.sets; if (!P.light0) {      // (the parts belong to the pack: rooms of the same kind next to one another share them)
      const pic = i => { const t = picture(P.pics[i], false); t.generateMipmaps = false; t.minFilter = THREE.LinearFilter; t.wrapS = t.wrapT = THREE.ClampToEdgeWrapping; return t; }; P.light0 = {}; for (const k in S) P.light0[k] = { c: S[k].map ? nine(S[k].map, L.w, L.h) : hf(S[k].c, L.cw, L.ch), f: S[k].map || S[k].f === undefined || S[k].f === null ? EVEN : pic(S[k].f), s: S[k] };
      (P.gone = P.gone || []).push(() => { for (const k in P.light0) { P.light0[k].c.dispose(); if (P.light0[k].f !== EVEN) P.light0[k].f.dispose(); } P.light0 = null; });
      airOf(P, S, L); const G = S.lamps.grid, m = [0, 0, 0], [nx, ny] = P.net.n; let c = 0; if (G) for (let i = 0; i < G.length; i++) { const y = Math.floor(i / 18 / nx) % ny; if (y === 0 || y === ny - 1) continue; m[i % 3] += G[i] * G[i]; c++; } const l = 0.2126 * m[0] + 0.7152 * m[1] + 0.0722 * m[2]; P.level = c ? l * 3 / c / 65025 * S.lamps.top : 0; P.day = {}; for (const k in S) if (k !== 'lamps' && S[k].grid) { let s = 0; for (const v of S[k].grid) s += v * v; P.day[k] = s / S[k].grid.length / 65025 * S[k].top; } if (P.arms && G) { let n = 0; for (let i = 0; i < G.length; i += 18) if (G[i] || G[i + 6] || G[i + 9]) n++; const f = Math.max(n * 18 / G.length, 0.01); P.level /= f; for (const k in P.day) P.day[k] /= f; }      // (most of a hall's net lies outside of it)
      P.tone = l > 0 ? m.map(v => Math.pow(l / Math.max(v, l * 0.05), CALM)) : [1, 1, 1]; P.pure = l > 0 ? purer(m.map(v => Math.max(v / l, 0.05))) : [1, 1, 1]; if (P.arms && l > 0) P.fair = purer(m.map(v => v / l), 1.05);      // (fair: how the lamps of a hall look beside daylight)
    }
  }
  function lightParts(R, L) {
    const S = L.sets, P = R.pack; packLight(P, L); R.light = P.light0; R.tone = R.shut ? P.pure : P.tone; R.level = P.level;
    R.map = new THREE.WebGLRenderTarget(R.window ? L.w >> 1 : L.w, R.window ? L.h >> 1 : L.h, { type: THREE.HalfFloatType, format: THREE.RGBAFormat, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter, generateMipmaps: false, depthBuffer: false }); R.kept.push(R.map); R.U.tL.value = R.map.texture;
    const g = P.net; if (g && S.lamps.grid) { R.U.uGA.value.set(...g.at); R.U.uGB.value.set(...g.step.map(v => 1 / v)); R.U.uGN.value.set(...g.n); R.gridA = new Uint16Array(g.n[0] * g.n[1] * g.n[2] * 24); R.kept.push(R.U.tG.value = box3(R.gridA, g.n[0], g.n[1], g.n[2] * 6)); } const m = S.lamps.cubes ? S.lamps.cubes.length / 18 : 0; if (m) { R.cubeA = new Uint16Array(m * 24); const t = new THREE.DataTexture(R.cubeA, 6, m, THREE.RGBAFormat, THREE.HalfFloatType); t.minFilter = t.magFilter = THREE.NearestFilter; t.generateMipmaps = false; R.kept.push(R.U.tK.value = t); } relight(R);
  }
  // how strong each of the parts is here and now: -> { lamps, sky, sun }, each three numbers
  function strengths(R) {
    const e = R.G.matrixWorld.elements, x = e[8], z = e[10], h = hour(), night = todName === 'night', up = !!R.pack.arms, s = up ? above() : from(x, z), S = R.pack.light.sets, sd = R.U.uSD.value, dir = S.sun && S.sun.dir || R.pack.light.sun && R.pack.light.sun.dir; let k = 0;      // (the front looks along +z of the room)
    if (up) { const q = ROOF[todName] || ROOF.day, c = GU.uSunC.value; return { lamps: (R.tone || [1, 1, 1]).map((v, i) => v * R.power * R.on * R.shine[i]), sky: s.map(v => v * q.sky), sun: [c.r * q.sun, c.g * q.sun, c.b * q.sun], which: 'sun' }; }
    const want = todName === 'sunset' && S.sun2 ? 'sun2' : 'sun', other = !!S.sun2; if (other) k = 1; else { const a = Math.max(sd.z, 0), b = dir ? Math.max(dir[2], 0.2) : 0.7; k = a / b; } k *= R.lit * h.sun; const c = GU.uSunC.value;
    if (R.shut) return { lamps: (R.tone || [1, 1, 1]).map((v, i) => v * R.power * R.on * R.shine[i]), sky: [0, 0, 0], sun: [0, 0, 0], which: want };      // (a room without a window to the street)
    return { lamps: (R.tone || [1, 1, 1]).map((v, i) => v * R.power * R.on * R.shine[i]), sky: s.map(v => v * h.sky), sun: [c.r * k, c.g * k, c.b * k], which: want };
  }
  // A hall lies under its skylights: by day there is far more light in it than its lamps give. The eye takes it as bright as BRIGHT says (1: as any room by lamplight). The stores along it have nothing but their lamps; as strong as those are, they look from out there as bright as STORES says, and whoever goes in gets used to them
  const BRIGHT = { day: 3.2, sunset: 1.9, night: 2.2 }, STORES = { day: 0.8, sunset: 0.75, night: 0.7 }; let shine = 1;
  // The stores of a mall have no window to the day, and all of them are lit brightly: whatever the lamps of one were worked out to give, it is brought to SHOP, nearly all the way (one that is to be darker says so in its look: lamps). In there white is nearly white at every hour
  const SHOP = 1;
  // How strong what comes in through a roof is, against what is in the street. By day there is much of the sky and little of the sun, as under a bright haze: the sky falls straight down on the floors, the sun reaches the upper walks alone and would light the roof from below. The lamps count as much as in the evening, or the walks of level 1 lie in the dark; a low sun does not get in
  const ROOF = { day: { lamps: 1.05, sky: 6, sun: 0.3 }, sunset: { lamps: 1, sky: 1, sun: 0 }, night: { lamps: 1, sky: 1, sun: 0 } };
  function relight(R) {
    if (R.pack.arms && R.pack.fair) R.tone = R.pack.tone.map((v, i) => lerp(v, R.pack.fair[i], todName === 'day' ? 1 : todName === 'sunset' ? 0.4 : 0));
    sides(); const hr = hour(); R.power = (R.model ? 1 : hr.lamps * (R.shut ? shine : R.pack.arms ? (ROOF[todName] || ROOF.day).lamps : 1)) * (!R.level || R.pack.arms ? 1 : R.shut ? clamp(Math.pow(SHOP / R.level, 0.8), 0.5, 6) : clamp(Math.pow(LEVEL / (R.level * R.strong), 0.6), 0.85, hr.most)); R.G.updateWorldMatrix(true, false); R.inv.copy(R.G.matrixWorld).invert(); R.U.uSD.value.copy(sunDir).transformDirection(R.inv); R.tod = todName; R.U.uGlowK.value.set(...(R.tone || [1, 1, 1]).map((v, i) => v * R.shine[i])).multiplyScalar(R.power * R.on); R.glowS.value.set(1, 1, 1).multiplyScalar(R.power); lampsOut(R); if (!R.light) return; const p = strengths(R), l = R.light, sun = l[p.which] || l.sun, w = MIX.uniforms; R.p = p; R.beams.forEach((l, i) => { for (let c = 0; c < 3; c++) { const v = R.U.uLampC.value[i * 4 + c] = l.c[c] * p.lamps[c]; R.lampT.image.data[(R.lampT.image.width * 2 + i) * 4 + c] = v; } }); if (R.lampT) R.lampT.needsUpdate = true; R.U.uLeast.value = Math.max((R.least || 0) * R.power * R.on, 1e-5); { const g = v => 0.2126 * v[0] + 0.7152 * v[1] + 0.0722 * v[2], day = g(p.sky) * (R.pack.day.sky || 0) + g(p.sun) * (R.pack.day[p.which] || 0), all = (R.level || 0.1) * R.strong * R.power; R.adapt = clamp(Math.pow((all + day) / Math.max(all * R.on + day, 1e-4), 0.88), 1, todName === 'night' ? 1.8 : 3.6); if (R.pack.arms) { const over = (all + day) / (LEVEL * hr.lamps); R.adapt = clamp((BRIGHT[todName] || 1) / over, 0.08, 6); shine = clamp((STORES[todName] || 1) / R.adapt, 0.3, 5); } else if (R.shut && !R.model) R.adapt = 2.2 / hr.look / shine; R.shone = shine; }
    if (R.skies) { const c = above(), l = Math.max(0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2], 1e-5), k = R.U.uGlowK.value; for (const [A, B, o] of R.skies) { for (let i = 0; i < 3; i++) A[o + i] = c[i] / l; B[o + 2] = l * 1.3 / Math.max(k.y, 1e-3); } }
    const q = (a, b, x) => { a.value = x ? x.c : BLACK; b.value = x ? x.f : BLACK; }; q(w.tA, w.tB, l.lamps); q(w.tE, w.tF, l.sky); q(w.tG2, w.tH2, sun); w.uA.value.set(...p.lamps); w.uB.value.set(...p.sky); w.uC2.value.set(...p.sun); FSQ.draw(MIX, R.map);
    const T = [[l.lamps, p.lamps], [l.sky, p.sky], [sun, p.sun]].filter(t => t[0] && t[0].s.top), lay = (key, out, n, at) => { const f = T.filter(t => t[0].s[key]); for (let i = 0; i < n; i++) for (let s = 0; s < 6; s++) { const o = at(i, s) * 4; for (let c = 0; c < 3; c++) { let v = 0; for (const [a, k] of f) { const b = a.s[key][i * 18 + s * 3 + c] / 255; v += a.s.top * b * b * k[c]; } out[o + c] = half(v); } out[o + 3] = 15360; } };
    if (R.gridA) { const A = R.pack.air, K = [[A.lamps, p.lamps], [A.sky, p.sky], [A[p.which] || A.sun, p.sun]].filter(q => q[0]), N = R.gridA.length / 24; if (R.pack.arms && !R.cover) { const C = R.cover = new Uint8Array(N); for (let i = 0; i < N; i++) for (const [a] of K) for (let j = i * 18; j < i * 18 + 18 && !C[i]; j++) if (a[j] > 0) C[i] = 1; }      // (a hall: where no light at all is told, one is out of the house)
    const lum = R.cover ? R.lum || (R.lum = new Float32Array(N)) : null; let far = 0, n = 0; for (let i = 0; i < N; i++) { if (lum) { if (!R.cover[i]) continue; let v = 0; for (const [a, k] of K) for (let j = i * 18, e = j + 18; j < e; j += 3) v += a[j] * k[0] * 0.2126 + a[j + 1] * k[1] * 0.7152 + a[j + 2] * k[2] * 0.0722; far += Math.log(lum[i] = v / 6 + 1e-5); n++; } for (let s = 0; s < 6; s++) { const o = (s * N + i) * 4, j = i * 18 + s * 3; for (let c = 0; c < 3; c++) { let v = 0; for (const [a, k] of K) v += a[j + c] * k[c]; R.gridA[o + c] = half(v); } R.gridA[o + 3] = 15360; } } if (n) R.mean = Math.exp(far / n); R.U.tG.value.needsUpdate = true; R.netV = (R.netV || 0) + 1; } if (R.cubeA) { lay('cubes', R.cubeA, R.cubeA.length / 24, (i, s) => i * 6 + s); R.U.tK.value.needsUpdate = true; }
  }
  // In a hall it depends on where one looks. A light meter goes out along twelve lines of sight, through the light in the air, until the house ends: where there is less than in the hall as a whole the eye opens, where there is more it closes, not all the way -> how far
  const lineOf = V3(), eyeOf = V3(), spotOf = V3(), eyeM = new THREE.Matrix4(), WAYS = [2.5, 6, 13, 27]; function metered(R, cam) {
    if (!R.lum || !R.mean) return 1; const A = R.U.uGA.value, B = R.U.uGB.value, N = R.U.uGN.value, ty = Math.tan(cam.fov * D2R / 2), tx = ty * cam.aspect; eyeM.multiplyMatrices(R.inv, cam.matrixWorld); eyeOf.setFromMatrixPosition(eyeM); let s = 0, n = 0;
    for (const v of [-0.6, 0, 0.6]) for (const u of [-0.75, -0.25, 0.25, 0.75]) { lineOf.set(u * tx, v * ty, -1).normalize().transformDirection(eyeM); for (const w of WAYS) { spotOf.copy(eyeOf).addScaledVector(lineOf, w); const x = Math.round((spotOf.x - A.x) * B.x), y = Math.round((spotOf.y - A.y) * B.y), z = Math.round((spotOf.z - A.z) * B.z); if (x < 0 || y < 0 || z < 0 || x >= N.x || y >= N.y || z >= N.z) break; const l = R.lum[x + N.x * (y + N.y * z)]; if (!(l > 0)) break; s += Math.log(l); n++; } }
    return n < 4 ? 1 : clamp(Math.pow(R.mean / Math.exp(s / n), 0.6), 0.45, 2.2);
  }
  // what is seen through the windows where only the room itself is drawn: plain light, as bright as the street is on that side
  // (a store in a hall: not the street, which is black at night, but a warm gray as bright as the hall is meant to look from in there. A model stands by itself, at any hour)
  const within = R => { const k = 0.45 * LEVEL * (BRIGHT[todName] || 1) / (STORES[todName] || 1) * (R.model ? 1 : hour().lamps * shine); return [k * 1.06, k, k * 0.9]; };
  function outside(R, k, draw) { const mi = MIRS.value; MIRS.value = 0; const c = renderer.getClearColor(new THREE.Color()), a = renderer.getClearAlpha(), e = R.G.matrixWorld.elements, s = R.shut ? within(R) : from(e[8], e[10]); renderer.setClearColor(new THREE.Color(s[0] * k, s[1] * k, s[2] * k), 1); draw(); renderer.setClearColor(c, a); MIRS.value = mi; }
  // the room as the sun sees it: only how far off everything is
  const DEEP = new THREE.RawShaderMaterial({ glslVersion: THREE.GLSL3, side: THREE.DoubleSide, colorWrite: false, uniforms: { uAt: { value: V3() }, uStep: { value: 1 } }, vertexShader: `precision highp float; uniform mat4 modelViewMatrix, projectionMatrix; uniform vec3 uAt; uniform float uStep; in vec4 aP, aA, aB, aC; void main() { vec4 q = vec4( uAt + uStep * aP.xyz, 1.0 ); gl_Position = projectionMatrix * ( modelViewMatrix * vec4( dot( aA, q ), dot( aB, q ), dot( aC, q ), 1.0 ) ); }`, fragmentShader: 'precision highp float; layout( location = 0 ) out vec4 o; void main() { o = vec4( 1.0 ); }' }), BARS = new THREE.RawShaderMaterial({ glslVersion: THREE.GLSL3, side: THREE.DoubleSide, colorWrite: false, vertexShader: 'uniform mat4 modelViewMatrix, projectionMatrix; in vec3 position; void main() { gl_Position = projectionMatrix * ( modelViewMatrix * vec4( position, 1.0 ) ); }', fragmentShader: 'precision highp float; layout( location = 0 ) out vec4 o; void main() { o = vec4( 1.0 ); }' }), sunCam = new THREE.OrthographicCamera(), SHN = 1024;
  // from where the picture all round is taken: the free place nearest to the middle, at the height of the eyes
  function midOf(R) {
    const B = (R.pack.solid || []).filter(s => s.box && (s.z || 0) + (s.box[4] === undefined ? 1 : s.box[4]) > 1.25), y = Math.min(1.65, R.h * 0.5), L = []; for (let x = -R.w / 2 + 0.75; x <= R.w / 2 - 0.7; x += 0.25) for (let z = 0.9; z <= R.d - 0.7; z += 0.25) L.push([x, z, Math.hypot(x, (z - R.d * 0.48) * 0.8)]); L.sort((a, b) => a[2] - b[2]);
    for (const [x, z] of L) if (!B.some(s => { const a = (180 - s.h) * D2R, dx = x - s.x, dy = z - s.y, u = dx * Math.cos(a) + dy * Math.sin(a), v = -dx * Math.sin(a) + dy * Math.cos(a); return u > s.box[0] - 0.35 && u < s.box[2] + 0.35 && v > s.box[1] - 0.35 && v < s.box[3] + 0.35; })) return V3(x, y, -z); return V3(0, y, -R.d / 2);
  }
  // all of the room, also what is left out just now because it could not be seen
  function whole(R, f) { const L = []; for (const s of R.sets.values()) for (const q of s.meshes) L.push(q); for (const q of R.own) L.push(q); if (R.window) for (const h of R.far || []) L.push(h.mesh); const was = L.map(q => q.visible); for (const q of L) q.visible = true; f(); L.forEach((q, i) => { q.visible = was[i]; }); }
  const bare = R => R.street || !R.light && !R.own.length && !R.sets.size;      // (nothing but a front that stands in the street, with what belongs to it)
  function shades(R) { if (!bare(R)) whole(R, () => shades1(R)); }
  function shades1(R) {
    const u = R.U, sd = u.uSD.value; u.uSh.value.x = 0; if (u.uSC.value.r <= 0 || !u.uPanes.value || R.shut) return;
    if (!R.shRT) { const t = R.shRT = new THREE.WebGLRenderTarget(SHN, SHN, { type: THREE.UnsignedByteType, format: THREE.RGBAFormat, minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter, generateMipmaps: false, depthBuffer: true, stencilBuffer: false }), d = t.depthTexture = new THREE.DepthTexture(SHN, SHN, THREE.UnsignedIntType); d.minFilter = d.magFilter = THREE.NearestFilter; R.kept.push(t, d); }
    // it covers what the sun can get at through the panes: those four corners each, followed down to the floor
    const X = V3().crossVectors(Math.abs(sd.y) > 0.95 ? V3(1, 0, 0) : V3(0, 1, 0), sd).normalize(), Y = V3().crossVectors(sd, X), lo = V3(1e9, 1e9, 1e9), hi = V3(-1e9, -1e9, -1e9), P = u.uPane.value, see = p => { const q = V3(p.dot(X), p.dot(Y), p.dot(sd)); lo.min(q); hi.max(q); };
    for (let i = 0; i < u.uPanes.value; i++) for (const k of [0, 2]) for (const y of [P[i * 8 + 4], P[i * 8 + 5]]) { const p = V3(P[i * 8 + k], y, P[i * 8 + k + 1]); see(p); const far = Math.min(sd.y > 0.02 ? y / sd.y : 1e9, R.w + R.d); see(p.addScaledVector(sd, -far)); }
    const c = sunCam; c.left = lo.x - 0.05; c.right = hi.x + 0.05; c.bottom = lo.y - 0.05; c.top = hi.y + 0.05; c.near = 0; const up = (R.bars || R).outer ? 0.3 : 0.02; c.far = hi.z - lo.z + 1 + up; c.updateProjectionMatrix(); const M = new THREE.Matrix4().makeBasis(X, Y, sd).setPosition(V3().addScaledVector(sd, hi.z + up)); c.matrixAutoUpdate = false; c.matrix.multiplyMatrices(R.G.matrixWorld, M); c.matrixWorld.copy(c.matrix); c.layers.set(LAYER);
    const L = []; for (const s of R.sets.values()) if (s.T) s.meshes.forEach((q, i) => { if (!q.material.transparent) L.push([q, s.of[i]]); }); for (const q of R.own) if (!q.material.transparent && !q.flatly) L.push([q, q.from]); const was = L.map(([q]) => [q.material, q.onBeforeRender]), hid = []; R.G.traverse(q => { if (q.isMesh && !L.some(l => l[0] === q) && q.visible) { q.visible = false; hid.push(q); } }); const F = R.bars && !R.bars.dead ? R.bars : R, bars = (F.outer || []).filter(q => !q.userData.glass), kept = bars.map(q => [q.material, q.layers.mask, q.visible, q.castShadow]); for (const q of bars) { q.material = BARS; q.layers.enable(LAYER); q.visible = true; }
    for (const [q, m] of L) { q.material = DEEP; q.onBeforeRender = () => { DEEP.uniforms.uAt.value.set(...m.at); DEEP.uniforms.uStep.value = m.step; DEEP.uniformsNeedUpdate = true; }; } const rt0 = renderer.getRenderTarget(), au = renderer.shadowMap.autoUpdate, v = R.G.visible; R.G.visible = true; renderer.shadowMap.autoUpdate = false; renderer.setRenderTarget(R.shRT); renderer.clear(); renderer.render(R.G, c); if (bars.length && F !== R) { const v2 = F.G.visible, ac = renderer.autoClear; F.G.visible = true; F.G.updateWorldMatrix(true, true); renderer.autoClear = false; renderer.render(F.G, c); renderer.autoClear = ac; F.G.visible = v2; } renderer.setRenderTarget(rt0); renderer.shadowMap.autoUpdate = au; R.G.visible = v; bars.forEach((q, i) => { q.material = kept[i][0]; q.layers.mask = kept[i][1]; q.visible = kept[i][2]; });
    L.forEach(([q], i) => { q.material = was[i][0]; q.onBeforeRender = was[i][1]; }); for (const q of hid) q.visible = true;
    u.uS2.value.set(0.5, 0, 0, 0.5, 0, 0.5, 0, 0.5, 0, 0, 0.5, 0.5, 0, 0, 0, 1).multiply(c.projectionMatrix).multiply(M.clone().invert()); u.tSh.value = R.shRT.depthTexture; u.uSh.value.set(1, 0.02 / c.far, SHN, 0);
  }
  const eyeCube = new THREE.CubeCamera(0.12, 40, NOCUBE);
  // the window as the room's picture shows it: the light of the street, from the ground up to the sky
  let RAW = null; function round(R, then) {      // (RAW: as it is taken, for all rooms, one after the other)
    if (!R.cube) { if (!RAW) RAW = cubeRT(true); R.cube = [RAW, cubeRT(false)]; R.kept.push(R.cube[1]); } if (R.arms && !R.arm) { armOf(R, _e.setFromMatrixPosition(camera.matrixWorld).applyMatrix4(R.inv)); R.calm = 0; } const [A, B] = R.cube, arm = R.arm, mid = arm && arm.mid ? V3(arm.mid[0], arm.mid[2], -arm.mid[1]) : R.mid || (R.mid = midOf(R));      // (a hall: from the middle of the arm the eye is in, or nearest to as long as it is still outside, and it is taken anew in the next one. To look for the middle of all of it would take half a second)
    for (let i = 0; i < 6; i++) job(() => {
      const c = eyeCube.children[i], rt0 = renderer.getRenderTarget(), au = renderer.shadowMap.autoUpdate, w = R.U.uRC.value.w, vis = R.G.visible, e = GU.uExpo.value; eyeCube.position.copy(mid).applyMatrix4(R.G.matrixWorld); eyeCube.quaternion.setFromRotationMatrix(R.G.matrixWorld); eyeCube.updateMatrixWorld(true); c.layers.set(LAYER); R.U.uRC.value.w = 0; GU.uExpo.value = 1; R.G.visible = true; renderer.shadowMap.autoUpdate = false;
      A.texture.generateMipmaps = i === 5; TAKE.value = 1; if ((arm ? 120 : 40) !== c.far) { c.far = arm ? 120 : 40; c.updateProjectionMatrix(); } if (arm) { const k = LEVEL * hour().lamps * shine * 0.6; BACK.uniforms.uSky.value.set(...above()); BACK.uniforms.uShop.value.set(k * 1.06, k, k * 0.86); BACK.uniforms.uF.value = i; FSQ.draw(BACK, A, i); }
      whole(R, () => outside(R, 1, () => { const ac = renderer.autoClear, back = arm || beyond(R, c, A, i); renderer.setRenderTarget(A, i); if (back) { renderer.clearDepth(); renderer.autoClear = false; } else renderer.clear(); renderer.render(R.G, c); renderer.autoClear = ac; renderer.setRenderTarget(rt0); })); TAKE.value = 0; renderer.shadowMap.autoUpdate = au; GU.uExpo.value = e; R.U.uRC.value.w = w; R.G.visible = vis;
    }, R);
    job(() => { blur(A, B); R.U.tR.value = B.texture; R.U.uRC.value.set(mid.x, mid.y, mid.z, 1); if (arm) { R.eyeBox = [V3(arm.box[0], arm.box[2], -arm.box[4]), V3(arm.box[3], arm.box[5], -arm.box[1])]; R.U.uBox0.value = R.eyeBox[0]; R.U.uBox1.value = R.eyeBox[1]; } R.taken = R.lit; if (then) then(); }, R);
  }
  function blur(A, B) { const rt0 = renderer.getRenderTarget(); BLUR.uniforms.tA.value = A.texture; for (let l = 0; l < NLOD; l++) for (let f = 0; f < 6; f++) { const s = CUBE >> l; B.viewport.set(0, 0, s, s); BLUR.uniforms.uR.value = Math.pow(l / 6 / 0.92, 2); BLUR.uniforms.uF.value = f; B.texture.generateMipmaps = l === 0 && f === 0; FSQ.draw(BLUR, B, f, l); } B.texture.generateMipmaps = false; renderer.setRenderTarget(rt0); }
  // The shaders of all this are asked for a little after the game has begun, all at once, and the graphics driver takes its time over them while the game goes on
  let asked = null, clock = 0;
  function shaders() {
    if (asked) return asked; const sc = new THREE.Scene(), T = { v: 1, w: 1, d: 1, h: 1, name: 'none', pics: [], with: {}, mats: [{ color: '#ffffff' }, { glass: 1, rough: 0 }, { contact: 1 }], meshes: [], marks: [{ kind: 'mirror', x: 0, y: 0, z: 0, h: 0 }, { kind: 'flame', x: 0, y: 0, z: 0 }] }, R = build(T); all.delete(R); R.dead = true;
    const g = R.mirrors[0].mesh.geometry, one = { m: [0], at: [0, 0, 0], step: 1 }; for (const m of [solid(R, T, one, T.mats), solid(R, T, { m: [1], at: [0, 0, 0], step: 1 }, T.mats), solid(R, T, { m: [2], at: [0, 0, 0], step: 1 }, T.mats)]) sc.add(new THREE.Mesh(g, m)); sc.add(R.mirrors[0].mesh, R.alive[0], new THREE.Mesh(g, DEEP), new THREE.Mesh(g, BARS), new THREE.Mesh(g, UNDER)); sc.traverse(q => { q.frustumCulled = false; }); if (!dark) dark = POST.canvas(8, 8);
    const a = AHEAD.ask(sc, dcam, dark), b = FSQ.ask([MIX, BLUR, BACK, BEYOND, PEEP], peepRT); return asked = { ready: () => a.ready() && b.ready(), take: () => { a.take(); b.take(); asked.ready = () => true; asked.take = () => { }; } };
  }
  // everything of it is drawn once where nobody sees it, piece by piece: then all of it is on the graphics card
  let dark = null; const dcam = new THREE.PerspectiveCamera(60, 1, 0.1, 100);
  function warm(R, ok) {
    if (!dark) dark = POST.canvas(8, 8); const L = []; R.G.traverse(q => { if (q.isMesh && !(R.outer && R.outer.includes(q))) L.push(q); });
    if (R.outer) { let a = null; const sc = new THREE.Scene(); job(() => { if (!a) { sc.environment = scene.environment; sc.fog = scene.fog; scene.traverseVisible(q => { if (q.isLight) sc.children.push(q); }); for (const q of R.outer) { const m = new THREE.Mesh(q.geometry, q.material); m.receiveShadow = true; m.frustumCulled = false; sc.add(m); } a = AHEAD.ask(sc, dcam, dark); } if (!a.ready()) return 'wait'; a.take(); }, R); job(() => { const rt0 = renderer.getRenderTarget(), au = renderer.shadowMap.autoUpdate; renderer.shadowMap.autoUpdate = false; renderer.setRenderTarget(dark); renderer.render(sc, dcam); renderer.setRenderTarget(rt0); renderer.shadowMap.autoUpdate = au; }, R); }
    job(() => shades(R), R); for (const q of L) job(() => { const rt0 = renderer.getRenderTarget(), v = R.G.visible, fc = q.frustumCulled, au = renderer.shadowMap.autoUpdate; q.updateWorldMatrix(true, false); q.frustumCulled = false; renderer.shadowMap.autoUpdate = false; renderer.setRenderTarget(dark); renderer.render(q, dcam); renderer.setRenderTarget(rt0); renderer.shadowMap.autoUpdate = au; q.frustumCulled = fc; R.G.visible = v; }, R);
    const end = () => job(() => { if (bare(R)) { R.up = true; ok(R); return; } round(R, () => { R.up = true; ok(R); }); }, R); job(() => { if (!(R.late > 0)) { end(); return; } R.painted = () => { R.painted = null; end(); }; setTimeout(() => { if (R.painted) R.painted(); }, 4000); }, R);      // (it waits until its pictures are painted; the rooms behind it in the line do not)
  }

  // ----------------------------------------------------------------------------- the light in a room, for everything else that is in it (the switch is in 12_render.js)
  function volume(R, H) { now = R || null; hall = H && H !== R ? H : null; if (!now) GU.uRoomE.value.w = 0; if (!hall) GU.uHallA.value.w = 0; if (!now && !hall) GU.uEyeE.value.w = 0; }
  // A room and the hall it opens on have one volume for the light of both, since there is no place left for a texture more: the hall's lies in front, the room's behind it. Each is handed over when it has changed
  const BOTH = (() => {
    const gl = renderer.getContext(), DEEP6 = 48 * 6, most = on ? gl.getParameter(gl.MAX_3D_TEXTURE_SIZE) : 0, hallAt = new THREE.Vector4(), roomAt = new THREE.Vector4(); let t = null, of = null, ofV = 0, room = null, roomV = 0, W = 0, H = 0, D = 0;
    const hand = (R, z) => { const n = R.U.uGN.value, S = renderer.state; S.activeTexture(gl.TEXTURE0); S.bindTexture(gl.TEXTURE_3D, renderer.properties.get(t).__webglTexture); gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, false); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, false); gl.pixelStorei(gl.UNPACK_ALIGNMENT, 4); gl.texSubImage3D(gl.TEXTURE_3D, 0, 0, 0, z, n.x, n.y, n.z * 6, gl.RGBA, gl.HALF_FLOAT, R.gridA); S.unbindTexture(); return [n.x / W, n.y / H, z / D, n.z * 6 / D]; };
    const drop = () => { if (t) t.dispose(); t = of = room = null; };
    return {
      get t() { return t; }, hall: hallAt, room: roomAt, let(R) { if (of === R) drop(); else if (room === R) room = null; },
      with(H1, R) {      // -> whether there is such a volume (else the hall gives no light: a card that takes no texture so deep)
        if (!H1.gridA) return false; const n = H1.U.uGN.value; if (of !== H1) {
          drop(); W = Math.max(n.x, 48); H = Math.max(n.y, 12); D = n.z * 6 + DEEP6; if (Math.max(W, H, D) > most) return false; const g = gl.createTexture(), S = renderer.state; S.activeTexture(gl.TEXTURE0); S.bindTexture(gl.TEXTURE_3D, g); gl.texStorage3D(gl.TEXTURE_3D, 1, gl.RGBA16F, W, H, D);
          for (const [k, v] of [[gl.TEXTURE_MIN_FILTER, gl.LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_R, gl.CLAMP_TO_EDGE]]) gl.texParameteri(gl.TEXTURE_3D, k, v); S.unbindTexture(); t = new THREE.DataTexture3D(null, W, H, D); t.version = 0; renderer.properties.get(t).__webglTexture = g; t.addEventListener('dispose', () => gl.deleteTexture(g)); of = H1; ofV = 0;
        }
        if (ofV !== H1.netV) { hallAt.set(...hand(H1, 0)); ofV = H1.netV; } if (R && R.gridA) { const m = R.U.uGN.value; if (m.x > W || m.y > H || m.z * 6 > DEEP6) return true; if (room !== R || roomV !== R.netV) { roomAt.set(...hand(R, n.z * 6)); room = R; roomV = R.netV; } } return true;
      }, has: R => !!t && room === R,
      // only so much of the hall's net has changed: from the cell [x0, y0, z0] to [x1, y1, z1]
      part(H1, [x0, y0, z0, x1, y1, z1]) {
        if (!t || of !== H1 || ofV !== H1.netV) return; const n = H1.U.uGN.value, dx = x1 - x0 + 1, dy = y1 - y0 + 1, dz = z1 - z0 + 1, S = renderer.state, a = new Uint16Array(dx * dy * dz * 4); S.activeTexture(gl.TEXTURE0); S.bindTexture(gl.TEXTURE_3D, renderer.properties.get(t).__webglTexture); gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, false); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, false); gl.pixelStorei(gl.UNPACK_ALIGNMENT, 4);
        for (let s = 0; s < 6; s++) { for (let z = 0; z < dz; z++) for (let y = 0; y < dy; y++) { const o = ((s * n.z + z0 + z) * n.y + y0 + y) * n.x + x0; a.set(H1.gridA.subarray(o * 4, (o + dx) * 4), (z * dy + y) * dx * 4); } gl.texSubImage3D(gl.TEXTURE_3D, 0, x0, y0, s * n.z + z0, dx, dy, dz, gl.RGBA, gl.HALF_FLOAT, a); } S.unbindTexture();
      }
    };
  })(), ALONE = new THREE.Vector4(1, 1, 0, 1);
  // Of all the stores that are open along a hall only one can tell its light to the people in it (now), and the hall's net ends a few steps behind the fronts. Whoever stands farther back in another store would be lit by the street, which is black at night. So the light in the
  // air of every open store is written into the hall's net, into those of its cells that are empty, and one cell farther than its walls, so that nobody at a shelf stands on the edge of it
  let loan = null, numbers = 0; const _qa = V3(), _ua = V3(); function lend(H) {
    if (!H.cover || !H.gridA) return; if (!loan || loan.H !== H) loan = { H, v: 0, cells: [] }; const L = []; let v = 1; for (const R of all) if (R.shut && !R.model && R.up && R.p && R.pack.air && R.G.parent) { L.push(R); v = (v * 31 + (R.no || (R.no = ++numbers)) * 17 + (R.netV || 0)) % 999983; } if (v === loan.v) return; loan.v = v;
    const n = H.U.uGN.value, A = H.U.uGA.value, B = H.U.uGB.value, N = H.cover.length, G = H.gridA, b = [1e9, 1e9, 1e9, -1, -1, -1], best = new Map(), M = new THREE.Matrix4(), mark = i => { const x = i % n.x, y = Math.floor(i / n.x) % n.y, z = Math.floor(i / n.x / n.y); [x, y, z].forEach((v, k) => { b[k] = Math.min(b[k], v); b[k + 3] = Math.max(b[k + 3], v); }); };
    for (const i of loan.cells) { for (let s = 0; s < 6; s++) G.fill(0, (s * N + i) * 4, (s * N + i) * 4 + 4); mark(i); }
    for (const R of L) {      // which cells: each belongs to the store that is nearest to it
      M.multiplyMatrices(H.inv, R.G.matrixWorld); const [lo, hi] = R.box, Q = new THREE.Box3(); for (const x of [lo.x, hi.x]) for (const y of [0, R.h]) for (const z of [lo.z, hi.z]) Q.expandByPoint(_qa.set(x, y, z).applyMatrix4(M)); M.invert(); const from = k => clamp(Math.floor((Q.min.getComponent(k) - A.getComponent(k)) * B.getComponent(k)) - 1, 0, n.getComponent(k) - 1), to = k => clamp(Math.ceil((Q.max.getComponent(k) - A.getComponent(k)) * B.getComponent(k)) + 1, 0, n.getComponent(k) - 1);
      for (let z = from(2); z <= to(2); z++) for (let y = from(1); y <= to(1); y++) for (let x = from(0); x <= to(0); x++) { const i = x + n.x * (y + n.y * z); if (H.cover[i]) continue; _qa.set(A.x + x / B.x, A.y + y / B.y, A.z + z / B.z).applyMatrix4(M); const d = Math.hypot(Math.max(lo.x - _qa.x, _qa.x - hi.x, 0), Math.max(lo.z - _qa.z, _qa.z - hi.z, 0)) * B.x + Math.max(-0.3 - _qa.y, _qa.y - R.h, 0) * B.y; if (d > 1.05) continue; const w = best.get(i); if (!w || d < w[1]) best.set(i, [R, d, _qa.x, _qa.y, _qa.z]); }
    }
    loan.cells = [...best.keys()]; for (const [i, [R, , qx, qy, qz]] of best) {      // what arrives there from each of the six sides: from the store's net, whose axes may be turned against the hall's
      const g = R.pack.net, a = R.pack.air.lamps, k = R.p.lamps, six = new Float32Array(18); let sum = 0; const at = [qx, qy, qz].map((v, e) => { const w = clamp((v - g.at[e]) / g.step[e], 0, g.n[e] - 1), f = Math.min(Math.floor(w), Math.max(g.n[e] - 2, 0)); return [f, Math.min(f + 1, g.n[e] - 1), w - f]; });
      for (let e = 0; e < 8; e++) { const w = (e & 1 ? at[0][2] : 1 - at[0][2]) * (e & 2 ? at[1][2] : 1 - at[1][2]) * (e & 4 ? at[2][2] : 1 - at[2][2]), j = (at[0][e & 1] + g.n[0] * (at[1][e >> 1 & 1] + g.n[1] * at[2][e >> 2])) * 18; let l = 0; for (let c = 0; c < 18; c++) l += a[j + c]; if (w <= 0 || !(l > 0)) continue; sum += w; for (let c = 0; c < 18; c++) six[c] += w * a[j + c]; }
      M.multiplyMatrices(R.inv, H.G.matrixWorld); for (let s = 0; s < 6; s++) { _ua.set(0, 0, 0).setComponent(s >> 1, s & 1 ? -1 : 1).transformDirection(M); const o = (s * N + i) * 4; for (let c = 0; c < 3; c++) { let v = 0; for (let e = 0; e < 3; e++) { const d = _ua.getComponent(e); v += d * d * six[(e * 2 + (d > 0 ? 0 : 1)) * 3 + c]; } G[o + c] = half(sum > 0 ? v / sum * k[c] : 0); } G[o + 3] = 15360; } mark(i);
    }
    if (b[3] >= 0) BOTH.part(H, b);
  }
  function around1(R) {      // (once a picture: where the room is, where the hall, and what the light in them is by now)
    const four = (a, b, w = 0) => a.value.set(b.x, b.y, b.z, w), there = q => !!q && q.up && !!q.G.parent, on = there(R), two = there(hall) && BOTH.with(hall, on ? R : null), E = eyeIn;
    if (on && !(two && !BOTH.has(R))) {
      const u = R.U; GU.uRoomE.value.copy(u.uRC.value); GU.uRoomE.value.w = 1; GU.uRoomG.value = two ? BOTH.t : u.tG.value; GU.uRoomQ.value.copy(two ? BOTH.room : ALONE); GU.uRoomI.value.copy(R.inv); GU.uRoomM.value.copy(R.G.matrixWorld);
      four(GU.uRoomA, u.uGA.value); four(GU.uRoomB, u.uGB.value); four(GU.uRoomN, u.uGN.value, R.mirrors.some(m => m.thin && m.mesh.visible) ? 1 : 0); four(GU.uRoom0, R.box[0]); four(GU.uRoom1, R.box[1]); GU.uRoomS.value.copy(u.uSD.value); GU.uPane.value = u.uPane.value; GU.uPanes.value = u.uPanes.value; const cut = R.pack.front && R.pack.front.cut || []; for (let i = 0; i < 3; i++) GU.uRoomK.value.set(cut[i] ? [cut[i][0], -cut[i][1], cut[i][2]] : [0, 0, 1], i * 3);
    } else GU.uRoomE.value.w = 0;
    if (two) { const u = hall.U; GU.uRoomG.value = BOTH.t; GU.uHallI.value.copy(hall.inv); GU.uHallM.value.copy(hall.G.matrixWorld); four(GU.uHallA, u.uGA.value, 1); four(GU.uHallB, u.uGB.value); four(GU.uHallN, u.uGN.value); GU.uHallQ.value.copy(BOTH.hall); } else GU.uHallA.value.w = 0;
    if (there(E)) { const u = E.U, b = E.eyeBox || E.box; GU.uEyeI.value.copy(E.inv); GU.uEyeE.value.copy(u.uRC.value); GU.uEyeE.value.w = 1; four(GU.uEye0, b[0], E === hall ? 1 : 0); four(GU.uEye1, b[1]); GU.uRoomC.value = u.tR.value; GU.uRoomT.value = E.lampT || null; GU.uRoomL.value.set(-E.w / 2, -E.d, 2, E.lampT ? Math.max(BEAMED.value, 1) : 0); } else GU.uEyeE.value.w = 0;
  }
  // A hall is cut into arms, and each arm into levels. The eye is in one of them, and only what can be seen from there is drawn (pack.arms: sees, from the plan). A little beyond their edges the eye still counts as in the arm it was in
  function armOf(R, e) { const L = R.pack.arms, inn = (a, m) => e.x > a.box[0] - m && e.x < a.box[3] + m && -e.z > a.box[1] - m && -e.z < a.box[4] + m && e.y > a.box[2] - m && e.y < a.box[5] + m; if (R.arm && inn(R.arm, 0.4)) return; let best = null, bd = 1e9; for (const a of L) { if (inn(a, 0)) { best = a; break; } const d = Math.max(a.box[0] - e.x, e.x - a.box[3], 0) + Math.max(a.box[1] + e.z, -e.z - a.box[4], 0) + 3 * Math.max(a.box[2] - e.y, e.y - a.box[5], 0); if (d < bd) { bd = d; best = a; } } if (best === R.arm) return; R.arm = best; R.seesNow = new Set([best.id, ...(best.sees || [])]); R.calm = 0.15; for (const [id, g] of R.arms) g.visible = R.seesNow.has(id) || !L.some(a => a.id === id); }
  const sees = id => !hall || !hall.seesNow || hall.seesNow.has(id);

  // ----------------------------------------------------------------------------- pictures of rooms that are not there. Taken out of sight, in the room's own look, by the lamps alone, one room after the other, a piece a frame; then the room goes again
  const SHOTS = { value: null, k: { value: 1 }, W: 640, H: 256, slots: 48, eyes: [-5, -2.4, 0, 2.4, 5], most: 1.6 };      // (most: what is brighter than this is as bright as this. The stores of a mall are all as bright as SHOP says, so the picture of one is as bright as the store itself, which one day stands in its place)
  let turn = Promise.resolve(), big = null, print = null, shots = null, looks = 0;
  const NEG = FSQ.mat('uniform sampler2D tA; uniform vec2 uE; uniform float uMost; void main() { vec3 c = vec3( 0.0 ); for ( int i = 0; i < 4; i ++ ) c += min( texture2D( tA, vU + ( vec2( float( i / 2 ), mod( float( i ), 2.0 ) ) - 0.5 ) * uE ).rgb, vec3( uMost * 1.5 ) ); vec2 p = gl_FragCoord.xy; float d = fract( 52.9829189 * fract( dot( p, vec2( 0.06711056, 0.00583715 ) ) ) ) - 0.5; gl_FragColor = vec4( clamp( sqrt( min( c / ( 4.0 * uMost ), vec3( 1.0 ) ) ) + d * vec3( 0.030, 0.015, 0.030 ), 0.0, 1.0 ), 1.0 ); }', { tA: { value: null }, uE: { value: new THREE.Vector2() }, uMost: { value: SHOTS.most } });
  // (what the next one needs is fetched while the one before it is still being taken)
  const photograph = (name, look, o) => { const pack = load(name, look); pack.catch(() => { }); return turn = turn.then(() => shoot(pack, look, o)).catch(e => { console.error(e); return false; }); };
  // when nobody will look at them any more (the hall has gone): all of them are given back
  const forget = () => { turn = turn.then(() => { if (!shots) return; const gl = renderer.getContext(), t = shots.t; SHOTS.value.dispose(); if (gl.isTexture(t)) gl.deleteTexture(t); big.dispose(); print.dispose(); SHOTS.value = shots = big = print = null; }); };
  async function shoot(coming, look, o) {
    const pack = await coming; let R = null;
    try {
      R = build(pack, { look, name: o.name || '', seed: o.seed || 1, place: o.place, far: false, shut: true, model: true }); R.G.visible = false; await R.ready; const W = SHOTS.W, H = SHOTS.H, two = PRESS ? 1 : 0.5;
      if (!shots) { shots = PRESS ? PRESS.stack(7, W, SHOTS.slots * 5, H, 5) : raw(W / 2, H / 2, SHOTS.slots * 5); SHOTS.value = shots.done({ wrapS: THREE.ClampToEdgeWrapping, wrapT: THREE.ClampToEdgeWrapping, anisotropy: 4 }); }
      if (!big) { big = new THREE.WebGLRenderTarget(W * 2, H * 2, { type: THREE.HalfFloatType, format: THREE.RGBAFormat, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter, generateMipmaps: false, depthBuffer: true, stencilBuffer: false }); print = new THREE.WebGLRenderTarget(W * two, H * two, { type: THREE.UnsignedByteType, format: THREE.RGBAFormat, minFilter: THREE.LinearMipmapLinearFilter, magFilter: THREE.LinearFilter, generateMipmaps: true, depthBuffer: false }); print.texture.generateMipmaps = true; }
      const see = o.see || [-pack.w / 2 + 0.2, pack.w / 2 - 0.2], top = o.top || 3.2, plane = o.plane || 0, far = o.far || 3.5, y = o.y || 1.6, mid = (see[0] + see[1]) / 2, eyes = o.eyes || SHOTS.eyes, c = new THREE.PerspectiveCamera();
      // (all the steps are told at once: as many of them as there is time for go into one picture of the game, but no more than two looks at the room itself, which are work for the graphics card)
      let bad = null; const step = f => job(() => { if (bad) return; try { return f(); } catch (e) { bad = e; } }); NEG.uniforms.uMost.value = o.most || SHOTS.most; NEG.uniforms.uE.value.set(1 / (W * 2), 1 / (H * 2));
      for (const i of [2, 0, 1, 3, 4]) {
        step(() => {
          if (looks >= 2) return 'wait'; looks++; const x = mid + eyes[i], n = far + plane, rt0 = renderer.getRenderTarget(), au = renderer.shadowMap.autoUpdate, e = GU.uExpo.value, mi = MIRS.value, se = SEEN.value, du = DULLED.value, cl = renderer.getClearColor(new THREE.Color()), ca = renderer.getClearAlpha(); R.G.updateMatrixWorld(true); c.matrixAutoUpdate = false; c.matrix.makeTranslation(x, y, far).premultiply(R.G.matrixWorld); c.matrixWorld.copy(c.matrix); c.matrixWorldInverse.copy(c.matrix).invert(); c.updateMatrixWorld = () => { };
          c.projectionMatrix.makePerspective(see[0] - x, see[1] - x, top - y, -y, n, n + pack.d + 4); c.projectionMatrixInverse.copy(c.projectionMatrix).invert(); c.layers.set(LAYER); GU.uExpo.value = 1; MIRS.value = 0; SEEN.value = 1; DULLED.value = 1; renderer.shadowMap.autoUpdate = false; R.G.visible = true;
          whole(R, () => { renderer.setRenderTarget(big); renderer.setClearColor(0x000000, 1); renderer.clear(); renderer.render(R.G, c); }); renderer.setRenderTarget(rt0); renderer.setClearColor(cl, ca); GU.uExpo.value = e; MIRS.value = mi; SEEN.value = se; DULLED.value = du; renderer.shadowMap.autoUpdate = au; R.G.visible = false;
        });
        step(() => { NEG.uniforms.tA.value = big.texture; FSQ.draw(NEG, print); }); const layer = o.slot * 5 + i; if (!PRESS) { step(() => { shots.lay(print, layer); }); continue; }
        let q = null; step(() => { q = PRESS.begin(7, print.texture, print.texture, W, H, { t: shots.t, layer, n: shots.n }); }); for (let l = 0; l < shots.n; l++) step(() => { q.step(l); });
      }
      await new Promise((ok, no) => job(() => { if (bad) no(bad); else ok(); }));
    } finally { if (R) R.free(); drop(pack, look); } return true;
  }
  // where nothing can be pressed: half as fine, as it is
  function raw(W, H, n) { const gl = renderer.getContext(), S = renderer.state, t = gl.createTexture(), o = new THREE.DataTexture2DArray(null, W, H, n), two = gl.TEXTURE_2D_ARRAY; o.version = 0; S.activeTexture(gl.TEXTURE0); S.bindTexture(two, t); gl.texStorage3D(two, 1, gl.RGBA8, W, H, n); for (const [k, v] of [[gl.TEXTURE_MIN_FILTER, gl.LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE]]) gl.texParameteri(two, k, v); S.unbindTexture(); return { t, done() { renderer.properties.get(o).__webglTexture = t; return o; }, lay(rt, i) { const rt0 = renderer.getRenderTarget(); renderer.setRenderTarget(rt); S.activeTexture(gl.TEXTURE0); S.bindTexture(two, t); gl.copyTexSubImage3D(two, 0, 0, 0, i, 0, 0, W, H); S.unbindTexture(); renderer.setRenderTarget(rt0); } }; }

  // ----------------------------------------------------------------------------- once a picture
  let used = 0, adapt = 1; const V = {}, deep = h => h.deep * (eyeIn && eyeIn.level && !eyeIn.shut ? smooth01(0.15, 0.35, eyeIn.level * eyeIn.strong) : 0);
  const load0 = $('load') || document.body;      // (not while the player is waiting for the street)
  function frame(dt, cam) {
    if (!asked && (load0.dataset.done && (clock += dt) > 1 || jobs.length) && PACKS.names().length) shaders(); looks = 0; work(window.TEST ? 30 : 4); for (const R of all) {
      if (!R.up && !R.light) continue; R.G.updateWorldMatrix(true, false); R.inv.copy(R.G.matrixWorld).invert(); R.U.uSD.value.copy(sunDir).transformDirection(R.inv); const c = GU.uSunC.value; if (R.U.uSD.value.z > 0.01 || R.pack.panes) R.U.uSC.value.copy(c); else R.U.uSC.value.setRGB(0, 0, 0);
      const sh = sunLight.shadow; R.U.uSB.value.set(sh.bias * 2, sunFar.shadow.bias, 1 / (2 * SHADOW_R[0]), sh.mapSize.x); R.U.uCaps.value = R === now || R === hall ? caps : 0; if (R.G.visible) { _e.setFromMatrixPosition(cam.matrixWorld).applyMatrix4(R.inv); if (R === now) (R.eyeAt || (R.eyeAt = V3())).copy(_e); if (R.arms) armOf(R, _e); const H = holeOf(R, _e), away = Math.hypot(Math.max(0, Math.abs(_e.x) - R.w / 2), Math.max(0, _e.z - R.box[1].z, -R.d - _e.z)), far = !!R.afar && (R.window || away > (R.isFar ? AFAR - 0.8 : AFAR)); if (far !== !!R.isFar) step(R, far); for (const s of R.sets.values()) s.frame(_e, H, far); if (H !== R.seenBy) { R.seenBy = H; if (!H) for (const q of R.own) q.visible = !far || R.stay.has(q); } if (H) for (const q of R.own) if (!q.material.transparent && q.geometry.boundingSphere && (!far || R.stay.has(q))) q.visible = !(q.parent === R.G && hidden(H, q.geometry.boundingSphere)); for (const h of R.heaps) h.frame(_e, H, far); for (const m of R.mirrors) if (m.thin) m.mesh.visible = todName !== 'day' && _e.z < 0.3; for (const f of R.fans) { const p = R.parts.get(f.part); if (p) p.rotation.y = (p.rotation.y + dt * (f.speed || 9)) % 6.2831853; } } if (R.up && R.tod !== todName) { relight(R); if (!bare(R)) { shades(R); round(R); } } else if (R.up && (R.stale || R.shut && !R.model && R.shone !== shine)) { R.stale = false; relight(R); } else if (R.calm > 0 && (R.calm -= dt) <= 0) round(R);
    }
    SHOTS.k.value = SHOTS.most * hour().lamps * (hall ? shine : 1); eyeIn = !hall ? now : now && now.eyeAt && now.eyeAt.x > now.box[0].x - 0.1 && now.eyeAt.x < now.box[1].x + 0.1 && now.eyeAt.z > now.box[0].z - 0.1 && now.eyeAt.z < now.box[1].z && now.eyeAt.y > -0.2 && now.eyeAt.y < now.box[1].y + 0.2 ? now : hall; const E = eyeIn;
    for (const q of [now, hall]) if (q && q.tv && q.up && q.G.visible) { TV.step(dt); break; } { const a = E ? E.adapt * (E.seated || 1) * (E === hall ? metered(E, cam) : 1) : 1; adapt += (a - adapt) * Math.min(1, dt * (a > adapt ? 1.6 : 4)); const w = hall && E && (E === hall || E.shut) ? 1 : 0, k = Math.min(1, used > 0.02 ? dt * 3 : 1); broad += (w - broad) * k; shop += ((w && E !== hall ? 1 : 0) - shop) * k; GU.uHaze.value.w = broad * used; sky.material.uniforms.uIn.value = todName === 'night' ? broad * used : 0; } peeping(dt); if (wides || all.size) outdoors(); if (wides) follow(E); if (E) { if (hall && hall.up) lend(hall); around1(now); if (E.up && E.mirrors.length && used > 0) reflect(E, cam); }
  }
  function view(o = {}) {
    BEAMED.value = [0, 1, 2][Math.min(POST.Q.level, 2)]; SEEN.value = renderer.toneMappingExposure * Math.pow(gainOf(hour()) * adapt * (1 - 0.75 * deep(hour())), used); MIRS.value = POST.Q.ssr && (GU.uRoomE.value.w > 0 || GU.uHallA.value.w > 0) ? 1 : 0;
    if (used <= 0) return o; const h = hour(), W = HALLS[todName] || HALLS.day, D = HALLS.day, B = q => { const v = h[q] === undefined ? 0.55 : h[q]; return broad ? lerp(v, lerp(W[q], D[q], shop), broad) : v; }, g = o.grade || POST.grade, k = used, L = (a, b) => lerp(a, b, k), s = g.split || [[1, 1, 1], [1, 1, 1]]; Object.assign(V, o); const q = V.grade && V.grade !== g ? V.grade : {}; q.stops = L(g.stops || 1, B('stops') + deep(h)); q.con = L(g.con, B('con')); q.sat = L(g.sat, B('sat')); q.bloom = L(g.bloom, B('bloom')); q.vig = L(g.vig, B('vig')); q.shaft = L(g.shaft, 0); q.dark = L(g.dark || 0, 0); q.ao = L(g.ao, B('ao')); q.tint = g.tint; q.lift = g.lift; q.split = [0, 1].map(i => [0, 1, 2].map(c => L(s[i][c], lerp(h.split[i][c], lerp(W.split[i][c], D.split[i][c], shop), broad))));
    return Object.assign({}, o, { grade: q, gain: (o.gain || 1) * Math.pow(gainOf(h) * adapt * (1 - 0.75 * deep(h)), k), near: k > 0.5 ? [12, 0.16, 0.02] : o.near, floor: k > 0.5 ? -1 : o.floor });
  }
  return { on, art, all, jobs, load, drop, build, volume, sees, photograph, forget, SHOTS, eye: k => { used = clamp(k, 0, 1); DULLED.value = lerp(hour().dull, 1, used); }, view, frame, shade(a, n) { caps = Math.min(n, NCAP); CAPS.value.set(a.subarray ? a.subarray(0, caps * 8) : a.slice(0, caps * 8)); }, relight, mirrored: o => { o.traverse(q => q.layers.enable(LAYER)); return o; }, LAYER, HOURS, BRIGHT, STORES, HALLS, ROOF, from, sides, get now() { return now; }, get inside() { return used > 0.98; } };
})();
