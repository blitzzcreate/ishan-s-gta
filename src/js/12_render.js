// =====================================================================================
// How a picture is made. Every scene is drawn in light, not in screen colors: into a target of its own that can hold a lamp many
// times brighter than a white wall. What the eye and a camera do is then added over it: soft shade where things meet, the street
// mirrored in damp asphalt and water, glow around lights, shafts from a low sun, and last a film curve down to what a screen can
// show. Where the graphics card cannot do that (no WebGL 2, or no float targets) the scene is drawn straight to the screen.
// Also here: the changes to three.js's own shaders that every material shares (haze, the sun's two shadow maps, street light).
// =====================================================================================

// ----------------------------------------------------------------------------- what every material can read (one set of values for all of them)
const GU = {
  uExpo: { value: 1 }, uGlow: { value: 1.5 },                            // the exposure in use; how bright a self-lit thing (toneMapped: false) is
  uSkyLo: { value: null }, uHaze: { value: new THREE.Vector4(0, 60, 1, 0) },   // the sky near the horizon, which is what haze looks like; x: how thick, y: how fast it thins with height (m), z: the most it covers, w: 1 where there is none of it (in the hall of a mall: 53_interior.js)
  uTownMap: { value: null }, uTownBox: { value: new THREE.Vector4(0, 0, 1, 1) }, uLampK: { value: new THREE.Vector4(0, 0, 0, 0) },   // the town from above: street light (rgb) and how much sky is open (a); x: lamps, y: how strongly closed-in ground is shaded, z: on the circuit (86_circuit.js) the map tells how high its road is instead of how open the sky is, this times its alpha
  uHeadP: { value: new THREE.Vector4(0, 0, 0, 0) }, uHeadD: { value: new THREE.Vector4(0, 0, 1, 0) },   // the player's headlamps: where (w: how bright) and which way
  uSpotP: { value: new THREE.Vector4(0, 0, 0, 0) }, uSpotD: { value: new THREE.Vector4(0, -1, 0, 0.2) },   // the police helicopter's searchlight (86_heli.js): where (w: how bright), which way (w: how wide, for each meter along it)
  uPx: { value: new THREE.Vector3(960, 540, 0.5) },                     // half the size of the picture in dots; half of the thinnest line that is drawn in it (thinLine, 14_surfaces.js)
  uSee: { value: new THREE.Vector4(0, 0, 0, 0) },                       // what the camera follows (w: 1 while it does): leaves that hang between the two are left out (43_flora.js)
  uCut: { value: 0.02 },                                               // cut-out edges (coverMat, 18_solid.js): what covers less of a dot than this is not drawn at all
  uLitG: LIT, uTime: { value: 0 }, uWet: { value: 0.4 }, uSunV: { value: new THREE.Vector3(0, 1, 0) }, uSunC: { value: new THREE.Color(1, 1, 1) }
};
// The room the player is in or near (INTERIOR.volume, 53_interior.js), for everything in it that is not a part of it: people, food, whatever is carried. Its light on a grid of points in the air, its picture all round,
// where it stands, the panes the sun comes through. uRoomE: from where the picture was taken; w: 0 while there is no room, which is nearly always, and then all of this costs next to nothing.
// uHall: the outer room, if rooms open on one (the hall of a mall): the same for everything that is in it and in none of its rooms. The light of both lies in one volume, one above the other: uRoomQ, uHallQ say where (scale x, scale y, first layer, how many)
// uEye: the one of the two that the eye is in: its box, where its picture all round was taken from (uEye0.w: 1 the hall). A spot in the other one mirrors what its own light in the air says
const ROOMY = renderer.capabilities.isWebGL2 && HDR_OK, NPANE = 14;
if (ROOMY) {
  const t = new THREE.DataTexture3D(new Uint8Array(4), 1, 1, 1); t.format = THREE.RGBAFormat; t.type = THREE.UnsignedByteType; t.unpackAlignment = 1; t.needsUpdate = true; const v = () => ({ value: new THREE.Vector4() });
  Object.assign(GU, { uRoomG: { value: t }, uRoomC: { value: null }, uRoomI: { value: new THREE.Matrix4() }, uRoomM: { value: new THREE.Matrix4() }, uRoomA: v(), uRoomB: v(), uRoomN: v(), uRoom0: v(), uRoom1: v(), uRoomE: v(), uRoomL: v(), uRoomT: { value: null }, uRoomS: { value: new THREE.Vector3(0, 1, 0) }, uRoomK: { value: new Float32Array(9) }, uRoomQ: { value: new THREE.Vector4(1, 1, 0, 1) }, uHallI: { value: new THREE.Matrix4() }, uHallM: { value: new THREE.Matrix4() }, uHallA: v(), uHallB: v(), uHallN: v(), uHallQ: v(), uEyeI: { value: new THREE.Matrix4() }, uEye0: v(), uEye1: v(), uEyeE: v(), uPane: { value: new Float32Array(NPANE * 8) }, uPanes: { value: 0 } });
}
// The street about the player as shiny things in it mirror it (AROUND, 21_around.js). uStO: from where each side of the picture was taken; uStK: how strongly it shows, how far from there it still holds (m), -, 1 while it is being drawn
const STREETY = renderer.capabilities.isWebGL2 && HDR_OK; if (STREETY) Object.assign(GU, { uStC: { value: null }, uStO: { value: new Float32Array(18) }, uStK: { value: new THREE.Vector4(0, 60, 0, 0) } });
// whether the sun (toward s) gets to p through one of a room's panes, and where in it (q), with the soft edge that a frame's shadow has: the farther away the frame, the softer (w: how wide, m). A pane is two points on the
// floor plan, left and right as seen from inside, then how low and how high it goes, and how much of the light it lets through
const PANES_GLSL = `
float paneEdge( float v, float a, float b, float w ) { return clamp( ( v - a ) / w + 0.5, 0.0, 1.0 ) * clamp( ( b - v ) / w + 0.5, 0.0, 1.0 ); }
float panes( vec3 p, vec3 s, out vec3 q, out float w ) {
 q = p; w = 0.0; for ( int i = 0; i < uPanes; i ++ ) {
  vec4 a = uPane[ i * 2 ], b = uPane[ i * 2 + 1 ]; vec2 d = a.zw - a.xy, m = vec2( d.y, - d.x ); float k = dot( s.xz, m ); if ( k < 1e-3 ) continue; float t = dot( a.xy - p.xz, m ) / k; if ( t < 0.0 ) continue;
  vec3 h = p + s * t; float L = length( d ), u = dot( h.xz - a.xy, d ) / L, e = max( t * 0.0093, 0.004 ), c = paneEdge( u, 0.0, L, e ) * paneEdge( h.y, b.x, b.y, e ); if ( c > 0.002 ) { q = h; w = e; return c * b.z; }
 }
 return 0.0;
}
`;
THREE.Material.prototype.onBeforeCompile = function (sh) { for (const k in GU) if (!(k in sh.uniforms)) sh.uniforms[k] = GU[k]; };
// Light added to what is behind it: how mirrorlike that is (which the target's own alpha says, see below) stays as it was. ADDED1: the color as it is, not times its opacity
const ADDED = { transparent: true, depthWrite: false, blending: THREE.CustomBlending, blendEquation: THREE.AddEquation, blendSrc: THREE.SrcAlphaFactor, blendDst: THREE.OneFactor, blendSrcAlpha: THREE.ZeroFactor, blendDstAlpha: THREE.OneFactor }, ADDED1 = Object.assign({}, ADDED, { blendSrc: THREE.OneFactor });
// for a material with an onBeforeCompile of its own. outdoors: it is never to be found in a room (streets, walls, trees, cars), so its shader need not know about rooms
const withGU = (sh, outdoors) => { for (const k in GU) sh.uniforms[k] = GU[k]; if (outdoors) sh.fragmentShader = '#define OUTDOORS\n' + sh.fragmentShader; };

{
  const K = THREE.ShaderChunk;
  // ---- haze: distance fades into the color of the sky behind, thinner higher up. Mixed in before the exposure (three.js does it last, over the finished color)
  K.fog_pars_vertex = '#ifdef USE_FOG\n varying float fogDepth;\n varying vec3 vFogV;\n#endif';
  K.fog_vertex = '#ifdef USE_FOG\n fogDepth = - mvPosition.z;\n vFogV = mvPosition.xyz;\n#endif';
  K.fog_pars_fragment = `
#define SELF_LIT
uniform float uGlow;
#ifdef USE_FOG
 uniform vec3 fogColor; uniform float fogNear; uniform float fogFar; uniform float uExpo;
 uniform sampler2D uSkyLo; uniform vec4 uHaze;
 varying float fogDepth; varying vec3 vFogV;
 vec3 haze( vec3 c ) {
  float d = length( vFogV ); vec3 w = vFogV * mat3( viewMatrix ) / max( d, 1e-3 );
  float h0 = max( cameraPosition.y, 0.0 ), dy = w.y * d, k = dy / uHaze.y;                       // the haze met on the way: it thins with height
  float t = uHaze.x * d * exp( - h0 / uHaze.y ) * ( abs( k ) > 1e-3 ? ( 1.0 - exp( - k ) ) / k : 1.0 );
  float f = min( 1.0 - exp( - t ), uHaze.z ) * ( 1.0 - uHaze.w );
  vec3 s = texture2D( uSkyLo, vec2( atan( w.x, w.z ) * 0.15915494 + 0.5, max( w.y, 0.0 ) * 0.5 + 0.06 ) ).rgb;
  #ifndef TONE_MAPPING
   s *= uExpo;
  #endif
  return mix( c, s, f );
 }
#endif`;
  K.fog_fragment = '';
  K.alphatest_fragment = '#ifdef ALPHATEST\n #if defined( SOFT )\n if ( diffuseColor.a < 0.02 ) discard;\n #elif defined( COVER )\n if ( diffuseColor.a < uCut ) discard;\n #else\n if ( diffuseColor.a < ALPHATEST ) discard;\n #endif\n#endif';
  K.alphamap_pars_fragment += '\n#ifdef COVER\n uniform float uCut;\n#endif';
  K.tonemapping_fragment = `
#ifdef USE_FOG
 gl_FragColor.rgb = haze( gl_FragColor.rgb );
#endif
#ifdef TONE_MAPPING
 gl_FragColor.rgb = toneMapping( gl_FragColor.rgb );
#elif defined( SELF_LIT )
 gl_FragColor.rgb *= uGlow;            // a thing that is its own light (a signal, a lit sign): the same at every exposure, and bright enough to glow
#endif`;
  K.tonemapping_pars_fragment = K.tonemapping_pars_fragment.replace('vec3 CustomToneMapping( vec3 color ) { return color; }', 'vec3 CustomToneMapping( vec3 color ) { return min( color * toneMappingExposure, vec3( 48.0 ) ); }');

  // ---- the sun is two lights as far as three.js knows: one with a fine shadow map close round the car, one with a coarse one for the rest. They are one light here
  K.shadowmap_pars_fragment = K.shadowmap_pars_fragment.replace(/#endif\s*$/, `
 // sixteen readings on a grid, the outer ones weighted by how much of them is covered: an even soft edge without steps
 float shadowSoft( sampler2D m, vec2 size, vec3 c ) {
  vec2 p = c.xy * size - 0.5, b = floor( p ), f = p - b, t = 1.0 / size; float s = 0.0;
  vec4 wx = vec4( 1.0 - f.x, 1.0, 1.0, f.x ), wy = vec4( 1.0 - f.y, 1.0, 1.0, f.y );
  for ( int j = 0; j < 4; j ++ ) for ( int i = 0; i < 4; i ++ ) s += wx[ i ] * wy[ j ] * texture2DCompare( m, ( b + vec2( float( i ) - 0.5, float( j ) - 0.5 ) ) * t, c.z );
  return s / 9.0;
 }
 #if NUM_DIR_LIGHT_SHADOWS == 2
 float sunShadow() {
  vec3 a = vDirectionalShadowCoord[ 0 ].xyz, b = vDirectionalShadowCoord[ 1 ].xyz; a.z += directionalLightShadows[ 0 ].shadowBias; b.z += directionalLightShadows[ 1 ].shadowBias;
  vec2 ea = abs( a.xy - 0.5 ), eb = abs( b.xy - 0.5 ); float k = smoothstep( 0.43, 0.49, max( ea.x, ea.y ) ), s = 1.0;
  if ( k < 1.0 && a.z < 1.0 ) s = shadowSoft( directionalShadowMap[ 0 ], directionalLightShadows[ 0 ].shadowMapSize, a ); else k = 1.0;
  if ( k > 0.0 ) { float o = smoothstep( 0.42, 0.495, max( eb.x, eb.y ) ), q = 1.0; if ( o < 1.0 && b.z < 1.0 ) q = mix( shadowSoft( directionalShadowMap[ 1 ], directionalLightShadows[ 1 ].shadowMapSize, b ), 1.0, o ); s = mix( s, q, k ); }
  return s;
 }
 #if defined( STANDARD ) && defined( ROOMY )
 uniform mat4 directionalShadowMatrix[ NUM_DIR_LIGHT_SHADOWS ];
 float roomSun( vec3 p ) {                 // in a room it comes through the panes, where the street before them lies in the sun
  vec3 q; float w, c = panes( p, uRoomS, q, w ); if ( c <= 0.0 ) return 0.0; vec4 v = uRoomM * vec4( q + uRoomS * 0.45, 1.0 ); vec3 a = ( directionalShadowMatrix[ 0 ] * v ).xyz, b = ( directionalShadowMatrix[ 1 ] * v ).xyz; a.z += directionalLightShadows[ 0 ].shadowBias; b.z += directionalLightShadows[ 1 ].shadowBias; vec2 ea = abs( a.xy - 0.5 ), eb = abs( b.xy - 0.5 );
  return c * ( max( ea.x, ea.y ) < 0.48 ? a.z < 1.0 ? shadowSoft( directionalShadowMap[ 0 ], directionalLightShadows[ 0 ].shadowMapSize, a ) : 1.0 : max( eb.x, eb.y ) < 0.49 && b.z < 1.0 ? shadowSoft( directionalShadowMap[ 1 ], directionalLightShadows[ 1 ].shadowMapSize, b ) : 1.0 );
 }
 #endif
 #endif
#endif`);
  if (ROOMY) K.lights_physical_pars_fragment += `
#ifndef OUTDOORS
#define ROOMY
#define ROOM_KEY 0.8
uniform highp sampler3D uRoomG; uniform samplerCube uRoomC; uniform mat4 uRoomI, uRoomM, uHallI, uHallM; uniform vec4 uRoomA, uRoomB, uRoomN, uRoom0, uRoom1, uRoomE, uRoomQ, uHallA, uHallB, uHallN, uHallQ, uEye0, uEye1, uEyeE, uPane[ ${NPANE * 2} ]; uniform vec3 uRoomS, uRoomK[ 3 ]; uniform int uPanes;      // uRoomK: upright planes that cut a corner off the room: inside where x * its x + z * its y < its z
float gRoom = 0.0; vec3 gRP = vec3( 0.0 );          // how much this spot belongs to a room at all (it changes over within the doorway), and where in the room it is
float gHall = 0.0; vec3 gHP = vec3( 0.0 );          // how much of that is the hall's, and where in the hall it is
${PANES_GLSL}
// what arrives on each of the six sides of a small cube there (+x -x +y -y +z -z: six blocks of the grid, one behind the other)
vec3 roomSix( vec3 g, float f, vec4 q ) { return textureLod( uRoomG, vec3( g.xy * q.xy, q.z + ( f + g.z ) / 6.0 * q.w ), 0.0 ).rgb; }
vec3 roomGrid( vec3 p, vec4 a, vec4 b, vec4 n ) { return ( clamp( ( p - a.xyz ) * b.xyz, vec3( 0.0 ), n.xyz - 1.0 ) + 0.5 ) / n.xyz; }
// how much of a hall there is at a spot: 1 where one can stand in it and in the rooms along it, 0 outside of the house (the fourth number of its light)
float hallAt( vec3 p ) { vec3 o = ( p - uHallA.xyz ) * uHallB.xyz; if ( any( lessThan( o, vec3( -0.5, -1.2, -0.5 ) ) ) || any( greaterThan( o, uHallN.xyz - 0.5 ) ) ) return 0.0; vec3 g = roomGrid( p, uHallA, uHallB, uHallN ); return smoothstep( 0.35, 0.65, textureLod( uRoomG, vec3( g.xy * uHallQ.xy, uHallQ.z + g.z / 6.0 * uHallQ.w ), 0.0 ).a ); }
// the lamps of the room, and which of them count in each square of its floor (53_interior.js: lampsOf). In rows: where each is, which way it looks and how wide, its light and how soft its edge is; then the squares
uniform highp sampler2D uRoomT; uniform vec4 uRoomL;      // uRoomL: the corner of the squares, one over their width; w: how many fours of lamps are looked at in each square (0: there are none)
ivec4 roomNear( vec3 p, int j ) { ivec2 s = textureSize( uRoomT, 0 ); int n = ( s.y - 3 ) / 2; ivec2 c = clamp( ivec2( floor( ( p.xz - uRoomL.xy ) * uRoomL.z ) ), ivec2( 0 ), ivec2( s.x, n ) - 1 ); return ivec4( texelFetch( uRoomT, ivec2( c.x, 3 + j * n + c.y ), 0 ) + 0.5 ); }
vec3 roomLamp( int q, vec3 p, out vec3 l, out float wide ) { vec4 P = texelFetch( uRoomT, ivec2( q, 0 ), 0 ), D = texelFetch( uRoomT, ivec2( q, 1 ), 0 ), C = texelFetch( uRoomT, ivec2( q, 2 ), 0 ); l = P.xyz - p; float d = max( length( l ), 0.05 ); l /= d; wide = min( P.w / d * 0.5, 0.5 ); return C.rgb * ( D.w < -1.0 ? 1.0 : smoothstep( D.w, D.w + C.w, - dot( l, D.xyz ) ) ) / max( d * d, 0.06 ); }      // (wide: how large the lamp looks from there)
// what is mirrored: the picture of the room all round, looked up where the ray meets the walls
vec3 roomMirror( vec3 p, vec3 r, float rough ) { vec3 t = max( ( uEye1.xyz - p ) / r, ( uEye0.xyz - p ) / r ); return textureLod( uRoomC, p + r * max( min( min( t.x, t.y ), t.z ), 0.0 ) - uEyeE.xyz, 5.5 * sqrt( clamp( rough, 0.0, 1.0 ) ) ).rgb; }
// what comes from the side d (in the axes of that net)
vec3 roomFrom( vec3 g, vec3 d, vec4 q ) { vec3 k = d * d; return k.x * roomSix( g, d.x > 0.0 ? 0.0 : 1.0, q ) + k.y * roomSix( g, d.y > 0.0 ? 2.0 : 3.0, q ) + k.z * roomSix( g, d.z > 0.0 ? 4.0 : 5.0, q ); }
// r: in the scene. In the room that the eye is not in there is no such picture: what comes from that side is what its light in the air says
vec3 roomShine( vec3 r, float rough ) {
 bool h = uEye0.w > 0.5; float w = h ? gHall : gRoom - gHall, o = gRoom - w; vec3 s = vec3( 0.0 ); if ( w > 0.0 ) s = roomMirror( h ? gHP : gRP, r * mat3( h ? uHallM : uRoomM ), rough ) * w;
 if ( o > 0.0 ) s += o * roomFrom( h ? roomGrid( gRP, uRoomA, uRoomB, uRoomN ) : roomGrid( gHP, uHallA, uHallB, uHallN ), r * mat3( h ? uRoomM : uHallM ), h ? uRoomQ : uHallQ ); return s;
}
#endif
`;
  // What of the street a ray from p toward r meets. a: how much of that is covered; the rest is sky. A first guess at how far the ray goes, then twice as far as the picture says that something stands there
  if (STREETY) K.lights_physical_pars_fragment += `
#ifndef LONE
#define AROUND
uniform samplerCube uStC; uniform vec3 uStO[ 6 ]; uniform vec4 uStK; float gAr = 0.0;      // gAr: how much of what is mirrored here comes from that picture
int stSide( vec3 v ) { vec3 a = abs( v ); return a.x >= a.y && a.x >= a.z ? ( v.x > 0.0 ? 0 : 1 ) : a.y >= a.z ? ( v.y > 0.0 ? 2 : 3 ) : ( v.z > 0.0 ? 4 : 5 ); }
vec4 stMirror( vec3 p, vec3 r, float rough ) {
	vec3 q = r; float d = 16.0; for ( int i = 0; i < 3; i ++ ) {
		vec3 o = p - uStO[ stSide( q ) ]; q = o + r * d; float a = textureLod( uStC, q, 2.0 ).a, D = a < 0.5 ? 50.0 : a > 0.995 ? 16.0 : 10.0 / max( 2.0 * a - 1.0, 0.02 ) - 10.0, b = dot( o, r ); d = max( sqrt( max( b * b - dot( o, o ) + D * D, 0.0 ) ) - b, 0.4 );
	}
	vec4 s = textureLod( uStC, p - uStO[ stSide( q ) ] + r * d, max( log2( max( rough * rough * 230.0, 1.0 ) ) + uStK.z, 0.0 ) ); s.a = min( s.a * 1.45, 1.0 ); s.rgb = min( s.rgb, vec3( 12.0 ) ); return s;
}
#endif
`;
  K.lights_physical_pars_fragment += `
uniform sampler2D uTownMap; uniform vec4 uTownBox; uniform vec4 uLampK; uniform vec4 uHeadP; uniform vec4 uHeadD; uniform vec4 uSpotP; uniform vec4 uSpotD; uniform vec4 uLitG;
float gOpen = 1.0;              // how much of the sky is open over this spot
// the ring of light that spreads when the town's lamps come on (LIT, 10_core.js)
float lampsOn( vec3 p ) { float f = 0.5 + 0.5 * sin( p.x * 0.043 + 2.0 * sin( p.z * 0.029 ) ) * cos( p.z * 0.047 + 1.7 * sin( p.x * 0.021 ) ); return smoothstep( 0.0, 18.0, uLitG.z - distance( p.xz, uLitG.xy ) - uLitG.w * f ); }
float townL( vec2 p ) { return dot( texture2D( uTownMap, ( p - uTownBox.xy ) * uTownBox.zw ).rgb, vec3( 0.333 ) ); }
`;
  // a normal that has been bent past the edge of what can be seen would make a sharp bright dot: it goes no further than the edge
  K.lights_fragment_begin = K.lights_fragment_begin
    .replace(/(geometry\.viewDir = [^\n]*\n)/, '$1\n#ifndef LEAF_LIGHT\n{ float nv = dot( geometry.normal, geometry.viewDir ); if ( nv < 0.04 ) geometry.normal = normalize( geometry.normal + geometry.viewDir * ( 0.04 - nv ) ); }\n#endif\n')
    .replace('#if ( NUM_DIR_LIGHTS > 0 ) && defined( RE_Direct )', `
#if defined( STANDARD ) && defined( ROOMY )
	if ( uRoomE.w > 0.0 ) { gRP = ( uRoomI * vec4( cameraPosition - vViewPosition * mat3( viewMatrix ), 1.0 ) ).xyz; vec3 rb = min( gRP - uRoom0.xyz, uRoom1.xyz - gRP ); gRoom = step( 0.0, min( rb.x, rb.y ) ) * step( 0.0, gRP.z - uRoom0.z ) * smoothstep( - 0.35, 0.15, uRoom1.z - gRP.z ); for ( int i = 0; i < 3; i ++ ) gRoom *= smoothstep( - 0.35, 0.15, uRoomK[ i ].z - dot( gRP.xz, uRoomK[ i ].xy ) ); }
	if ( uHallA.w > 0.0 && gRoom < 1.0 ) { gHP = ( uHallI * vec4( cameraPosition - vViewPosition * mat3( viewMatrix ), 1.0 ) ).xyz; gHall = ( 1.0 - gRoom ) * hallAt( gHP ); gRoom += gHall; }
#endif
#if defined( USE_SHADOWMAP ) && NUM_DIR_LIGHT_SHADOWS == 2 && defined( RE_Direct )
	getDirectionalDirectLightIrradiance( directionalLights[ 0 ], geometry, directLight );
	float sunIn = 1.0;
	#if defined( STANDARD ) && defined( ROOMY )
	if ( gRoom < 1.0 && receiveShadow ) sunIn = sunShadow();
	if ( gRoom > 0.0 ) sunIn = mix( sunIn, gRoom > gHall ? roomSun( gRP ) * ( gRoom - gHall ) / gRoom : 0.0, gRoom );
	#else
	if ( receiveShadow ) sunIn = sunShadow();
	#endif
	#ifdef SUN_K
	sunIn *= gSunK;       // (a surface that works out shadows of its own: 42_facade.js, 43_flora.js)
	#endif
	#ifdef LEAF_LIGHT
	// a leaf is thin: some of the sun on its far side comes through, greener and warmer than what it reflects
	{ float thr = pow( clamp( dot( geometry.viewDir, - normalize( directLight.direction + geometry.normal * 0.35 ) ), 0.0, 1.0 ), 3.0 ) * 0.85 + 0.22 * clamp( 0.5 - 0.5 * dot( geometry.normal, directLight.direction ), 0.0, 1.0 );
	  reflectedLight.directDiffuse += directLight.color * sunIn * thr * LEAF_LIGHT * material.diffuseColor * vec3( 1.25, 1.35, 0.55 ); }
	#endif
	directLight.color *= sunIn;
	RE_Direct( directLight, geometry, material, reflectedLight );
#elif ( NUM_DIR_LIGHTS > 0 ) && defined( RE_Direct )`)
    .replace(/#if defined\( RE_IndirectSpecular \)\s+vec3 radiance = vec3\( 0\.0 \);/, m => `
#if defined( STANDARD ) && defined( RE_IndirectDiffuse )
	vec3 wPos = cameraPosition - vViewPosition * mat3( viewMatrix ), wNor = inverseTransformDirection( normal, viewMatrix );
	float skyOpen = 1.0;
	if ( uLampK.x + uLampK.y > 0.0 ) {
		vec4 tm = texture2D( uTownMap, ( wPos.xz + wNor.xz * 1.1 - uTownBox.xy ) * uTownBox.zw );
		float lpY = wPos.y, lpK = 1.0; if ( uLampK.z > 0.0 ) { lpY -= tm.a * uLampK.z; lpK = smoothstep( - 1.0, - 0.1, lpY ); }
		else { lpY -= max( tm.a - 1.0, 0.0 ); skyOpen = mix( 1.0, mix( min( tm.a, 1.0 ), 1.0, smoothstep( 1.0, 26.0, lpY ) ), uLampK.y ); }      // (above 1: a road over a hill, and how high it is there: 24_light.js)
		#ifdef OPEN_K
		skyOpen = mix( 1.0, skyOpen, OPEN_K );       // (leaves: most of the shade noted there is their own)
		#endif
		#ifdef ROOMY
		skyOpen = mix( skyOpen, 1.0, gRoom ); lpK *= 1.0 - gRoom;
		#endif
		gOpen = skyOpen;
		if ( uLampK.x > 0.0 ) {
			vec3 lp = tm.rgb * ( uLampK.x * lampsOn( wPos ) * ( 1.0 + 0.05 * clamp( lpY, 0.0, 6.0 ) ) * ( 1.0 - 0.92 * smoothstep( 4.0, 12.0, lpY ) ) * lpK );
			#ifdef OPEN_K
			lp *= 0.42;                              // (and most of the lamp's light is caught by the leaves in front)
			#endif
			#ifdef LAMP_DIR
			if ( uLampK.z <= 0.0 ) {             // cars, people, trees: which way the lamp stands is told by which way its light grows stronger. A lit side, a dark side, and the lamp mirrored in the paint
				float la = townL( wPos.xz + vec2( 1.6, 0.0 ) ), lb = townL( wPos.xz - vec2( 1.6, 0.0 ) ), lc = townL( wPos.xz + vec2( 0.0, 1.6 ) ), le = townL( wPos.xz - vec2( 0.0, 1.6 ) );
				vec3 ld = normalize( vec3( ( la - lb ) * 20.0, 4.4 * ( la + lb + lc + le ) + 1e-4, ( lc - le ) * 20.0 ) ); lp *= LAMP_DIR;
				#ifdef CLEARCOAT
				lp = mix( lp, vec3( dot( lp, vec3( 0.4, 0.4, 0.2 ) ) ), 0.55 );      // (paint keeps its own color under a yellow lamp, as it does to an eye that is used to the light)
				#endif
				irradiance += lp * max( 0.05, 0.22 + 0.26 * wNor.y ) * PI; directLight.direction = normalize( ( viewMatrix * vec4( ld, 0.0 ) ).xyz ); directLight.visible = true; directLight.color = lp * ( 0.52 / max( ld.y, 0.4 ) );
				#ifdef CLEARCOAT
				float ccr = material.clearcoatRoughness; material.clearcoatRoughness = max( ccr, 0.17 );       // (a lamp is no pinprick)
				#endif
				RE_Direct( directLight, geometry, material, reflectedLight );
				#ifdef CLEARCOAT
				material.clearcoatRoughness = ccr;
				#endif
			} else
			#endif
			irradiance += lp * max( 0.06, 0.30 + 0.70 * wNor.y ) * PI;
		}
	}
	if ( uHeadP.w > 0.0 ) {
		vec3 hv = uHeadP.xyz - wPos; float hd = length( hv ), hz = dot( - hv, uHeadD.xyz );
		if ( hz > 0.0 && hd < 90.0 ) {
			vec3 hdir = hv / hd; float side = length( ( - hv - uHeadD.xyz * hz ).xz ) / hz, up = ( - hv.y ) / hz - uHeadD.y;   // how far off to the side, and how far above the lamps, seen from them
			float beam = exp( - side * side * 9.0 ) * smoothstep( 0.055, - 0.03, up ) * ( 0.35 + 0.65 * smoothstep( - 0.42, - 0.02, up ) ) + 0.10 * exp( - side * side * 2.2 ) * smoothstep( 0.9, 0.0, abs( up ) );
			directLight.direction = normalize( ( viewMatrix * vec4( hdir, 0.0 ) ).xyz ); directLight.visible = true;
			float hfar = 1.0 - smoothstep( 55.0, 90.0, hd ); vec3 hcol = vec3( 1.0, 0.95, 0.86 ) * uHeadP.w * beam * hfar;
			directLight.color = hcol * 1200.0 / ( 110.0 + hd * hd );
			irradiance += hcol * ( 8.0 * PI / ( 0.35 + 1.1 * dot( material.diffuseColor, vec3( 1.0 ) ) ) ) * max( wNor.y, 0.0 ) * exp( - hd * 0.050 ) * smoothstep( 0.4, 5.0, hd );      // (light that only grazes the road would hardly show on it: it is given more than its share, dark asphalt more so than pale concrete)
			RE_Direct( directLight, geometry, material, reflectedLight );
		}
	}
	if ( uSpotP.w > 0.0 ) {
		vec3 hv = uSpotP.xyz - wPos; float hz = max( - dot( hv, uSpotD.xyz ), 0.01 ), hr = length( hv + uSpotD.xyz * hz ) / ( hz * uSpotD.w );
		if ( hr < 1.08 ) { directLight.direction = normalize( ( viewMatrix * vec4( hv, 0.0 ) ).xyz ); directLight.visible = true; directLight.color = vec3( 0.80, 0.91, 1.0 ) * uSpotP.w * smoothstep( 1.06, 0.90, hr ) * ( 0.72 + 0.28 * smoothstep( 0.9, 0.1, hr ) ); RE_Direct( directLight, geometry, material, reflectedLight ); }
	}
#endif
` + m);
  // In a room: the lamps close by, then what else arrives on the six sides there, in part as one light from where most of it comes, the rest from all round. What is mirrored is the room
  if (ROOMY && window.TEST) for (const t of ['iblIrradiance += getLightProbeIndirectIrradiance( geometry, maxMipLevel );', '\tradiance += getLightProbeIndirectRadiance( geometry.viewDir, geometry.normal, material.specularRoughness, maxMipLevel );']) if (!K.lights_fragment_maps.includes(t)) console.error('12_render: not in this three.js: ' + t);
  if (ROOMY) K.lights_fragment_maps = '#ifdef ROOMY\n' + K.lights_fragment_maps
    .replace('iblIrradiance += getLightProbeIndirectIrradiance( geometry, maxMipLevel );', `
		if ( gRoom < 1.0 ) iblIrradiance += getLightProbeIndirectIrradiance( geometry, maxMipLevel ) * ( 1.0 - gRoom );
		if ( gRoom > 0.0 ) {      // (in the room, or in the hall alone; in the doorway what the hall gives is mixed into the light of the room, side by side)
			bool rh = gRoom - gHall <= 0.0; mat3 rM = mat3( rh ? uHallM : uRoomM ); vec4 rQ = rh ? uHallQ : uRoomQ; vec3 rP = rh ? gHP : gRP;
			vec3 rg = rh ? roomGrid( rP, uHallA, uHallB, uHallN ) : roomGrid( rP, uRoomA, uRoomB, uRoomN ), ra = roomSix( rg, 0.0, rQ ), rb = roomSix( rg, 1.0, rQ ), rc = roomSix( rg, 2.0, rQ ), rd = roomSix( rg, 3.0, rQ ), re = roomSix( rg, 4.0, rQ ), rf = roomSix( rg, 5.0, rQ ), rw = vec3( 0.3, 0.6, 0.1 ), rn = inverseTransformDirection( geometry.normal, viewMatrix ) * rM;
			if ( ! rh && gHall > 0.0 ) { mat3 rt = transpose( mat3( uHallM ) ) * rM; vec3 hg = roomGrid( gHP, uHallA, uHallB, uHallN ); float hk = gHall / gRoom; ra = mix( ra, roomFrom( hg, rt[ 0 ], uHallQ ), hk ); rb = mix( rb, roomFrom( hg, - rt[ 0 ], uHallQ ), hk ); rc = mix( rc, roomFrom( hg, rt[ 1 ], uHallQ ), hk ); rd = mix( rd, roomFrom( hg, - rt[ 1 ], uHallQ ), hk ); re = mix( re, roomFrom( hg, rt[ 2 ], uHallQ ), hk ); rf = mix( rf, roomFrom( hg, - rt[ 2 ], uHallQ ), hk ); }      // (times its own turn back: from the scene into the room)
			vec3 rq = rn * rn, rs = step( 0.0, rn );
			#if defined( RE_Direct )
			// the lamps close by, one by one: only a lamp that stands somewhere gives skin its shine and its pores. None gives more than what the net says arrives there from its side at all (something may stand between)
			if ( uRoomL.w > 0.5 && rh == ( uEye0.w > 0.5 ) ) {
				vec3 r1a = ra, r1b = rb, r1c = rc, r1d = rd, r1e = re, r1f = rf; float rsum = dot( ra + rb + rc + rd + re + rf, rw ), ro = material.specularRoughness;
				for ( int j = 0; j < int( uRoomL.w ); j ++ ) { ivec4 ril = roomNear( rP, j ); for ( int i = 0; i < 4; i ++ ) {
					if ( ril[ i ] > 200 ) break; vec3 ll; float lw; vec3 lc = roomLamp( ril[ i ], rP, ll, lw ); float ly = dot( lc, rw ); if ( ly <= 1e-4 ) continue;
					vec3 lq = ll * ll, lh = step( 0.0, ll ); float all = min( dot( lq.x * mix( r1b, r1a, lh.x ) + lq.y * mix( r1d, r1c, lh.y ) + lq.z * mix( r1f, r1e, lh.z ), rw ) / dot( lq, abs( ll ) ), ly ), part = smoothstep( 0.05, 0.15, all / rsum ); if ( part <= 0.0 ) continue; lc *= all / ly * part;      // (what gives little stays in the rest: so none of them is seen to come and go)
					ra = max( ra - lc * max( ll.x, 0.0 ), r1a * 0.2 ); rb = max( rb - lc * max( - ll.x, 0.0 ), r1b * 0.2 ); rc = max( rc - lc * max( ll.y, 0.0 ), r1c * 0.2 ); rd = max( rd - lc * max( - ll.y, 0.0 ), r1d * 0.2 ); re = max( re - lc * max( ll.z, 0.0 ), r1e * 0.2 ); rf = max( rf - lc * max( - ll.z, 0.0 ), r1f * 0.2 );
					directLight.direction = normalize( ( viewMatrix * vec4( rM * ll, 0.0 ) ).xyz ); directLight.visible = true; directLight.color = lc * gRoom; material.specularRoughness = sqrt( min( ro * ro + lw, 1.0 ) ); RE_Direct( directLight, geometry, material, reflectedLight );
				} }
				material.specularRoughness = ro;
			}
			#endif
			// what is left: the part of it that comes from one side more than from the other, a window mostly, is taken as one more light in that direction
			vec3 rl = vec3( dot( ra - rb, rw ), dot( rc - rd, rw ), dot( re - rf, rw ) ); float rk = length( rl );
			vec3 ri = rq.x * mix( rb, ra, rs.x ) + rq.y * mix( rd, rc, rs.y ) + rq.z * mix( rf, re, rs.z );
			#if defined( RE_Direct )
			if ( rk > 1e-4 ) {
				vec3 ld = rl / rk, lh = step( 0.0, ld ), lq = abs( ld ), lc = ( lq.x * mix( rb, ra, lh.x ) + lq.y * mix( rd, rc, lh.y ) + lq.z * mix( rf, re, lh.z ) ) / ( lq.x + lq.y + lq.z ); lc *= rk * ROOM_KEY / max( dot( lc, rw ), 1e-4 );
				vec3 lo = lc * ( rq.x * max( rn.x * ld.x, 0.0 ) / max( abs( rn.x ), 1e-3 ) + rq.y * max( rn.y * ld.y, 0.0 ) / max( abs( rn.y ), 1e-3 ) + rq.z * max( rn.z * ld.z, 0.0 ) / max( abs( rn.z ), 1e-3 ) ); ri = max( ri - lo, ri * 0.12 );      // (what that light gives is not to be counted twice)
				directLight.direction = normalize( ( viewMatrix * vec4( rM * ld, 0.0 ) ).xyz ); directLight.visible = true; directLight.color = lc * gRoom; RE_Direct( directLight, geometry, material, reflectedLight );
			}
			#endif
			iblIrradiance += ri * PI * gRoom;
		}`)
    .replace('radiance += getLightProbeIndirectRadiance( geometry.viewDir, geometry.normal, material.specularRoughness, maxMipLevel );', `
	if ( gRoom < 1.0 ) radiance += getLightProbeIndirectRadiance( geometry.viewDir, geometry.normal, material.specularRoughness, maxMipLevel ) * ( 1.0 - gRoom );
	if ( gRoom > 0.0 ) { vec3 rr = reflect( - geometry.viewDir, geometry.normal ); rr = inverseTransformDirection( normalize( mix( rr, geometry.normal, material.specularRoughness * material.specularRoughness ) ), viewMatrix ); radiance += roomShine( rr, material.specularRoughness ); }`)
    .replace('clearcoatRadiance += getLightProbeIndirectRadiance( geometry.viewDir, geometry.clearcoatNormal, material.clearcoatRoughness, maxMipLevel );', `
		if ( gRoom < 1.0 ) clearcoatRadiance += getLightProbeIndirectRadiance( geometry.viewDir, geometry.clearcoatNormal, material.clearcoatRoughness, maxMipLevel ) * ( 1.0 - gRoom );
		if ( gRoom > 0.0 ) clearcoatRadiance += roomShine( inverseTransformDirection( reflect( - geometry.viewDir, geometry.clearcoatNormal ), viewMatrix ), material.clearcoatRoughness );`) + '\n#else\n' + K.lights_fragment_maps + '\n#endif\n';
  if (STREETY) {
    K.lights_fragment_maps += `
#if defined( AROUND ) && defined( STANDARD ) && defined( USE_ENVMAP ) && defined( RE_IndirectSpecular ) && ! defined( LEAF_LIGHT )
	if ( uStK.x > 0.0 && material.specularRoughness < 0.62 ) {
		vec3 sp = cameraPosition - vViewPosition * mat3( viewMatrix ); gAr = uStK.x * smoothstep( uStK.y, uStK.y * 0.6, distance( sp.xz, uStO[ 0 ].xz ) ) * smoothstep( 0.62, 0.45, material.specularRoughness );
		#ifdef ROOMY
		gAr *= 1.0 - gRoom;
		#endif
		if ( gAr > 0.0 ) {
			vec4 s = stMirror( sp, inverseTransformDirection( reflect( - geometry.viewDir, geometry.normal ), viewMatrix ), material.specularRoughness ); radiance = radiance * ( 1.0 - s.a * gAr ) + s.rgb * gAr;
			#ifdef CLEARCOAT
			s = stMirror( sp, inverseTransformDirection( reflect( - geometry.viewDir, geometry.clearcoatNormal ), viewMatrix ), material.clearcoatRoughness ); clearcoatRadiance = clearcoatRadiance * ( 1.0 - s.a * gAr ) + s.rgb * gAr;
			#endif
		}
	}
#endif`;
    K.dithering_fragment += '\n#if defined( AROUND ) && defined( STANDARD )\n if ( uStK.w > 0.5 ) gl_FragColor.a = 0.5 + 0.5 / ( 1.0 + length( vViewPosition ) * 0.1 );\n#endif';
  }
  // ambient light and what is mirrored reach less into ground that is closed in
  K.lights_fragment_end += `
#if defined( STANDARD ) && defined( RE_IndirectDiffuse )
	reflectedLight.indirectDiffuse *= skyOpen; reflectedLight.indirectSpecular *= mix( skyOpen, 1.0, 0.35 );
#endif`;
}

// ----------------------------------------------------------------------------- making shader programs
// three.js asks the graphics driver for one program, waits until it is there, and asks for the next. A driver can work on several at a time, and on some machines each takes a good part of a
// second, so where many are needed at once all of them are asked for before the first is waited for.
const AHEAD = (() => {
  const gl = renderer.getContext(), ext = gl.getExtension('KHR_parallel_shader_compile'), open = []; let List = null, asking = false;
  // the shadows of a scene are drawn with programs of their own, one for each kind of thing that throws one: whatever turns its corners by itself, one or many of it, the sides that count. three.js would ask for each of them when it comes to it, and wait
  const PLAIN = { 0: THREE.BackSide, 1: THREE.FrontSide, 2: THREE.DoubleSide }, plain = new Map(), box = new THREE.BufferGeometry(), dark = new THREE.WebGLRenderTarget(4, 4);
  function shades(sc) {
    const S = new THREE.Scene(), K = new Map(), T = []; sc.traverseVisible(q => { if (q.isLight) S.children.push(q); }); if (!S.children.some(l => l.castShadow)) return T;
    sc.traverse(o => { if (!o.castShadow || !o.isMesh) return; for (const m of Array.isArray(o.material) ? o.material : [o.material]) { if (!m) continue; const side = m.shadowSide !== null ? m.shadowSide : PLAIN[m.side], many = o.isInstancedMesh ? o.instanceColor ? 2 : 1 : 0, c = o.customDepthMaterial, k = (c ? c.uuid : 'plain') + side + many; if (!K.has(k)) K.set(k, [c, side, many]); } });
    for (const [c, side, many] of K.values()) { let m = c; if (!m) { m = plain.get(side); if (!m) plain.set(side, m = new THREE.MeshDepthMaterial({ depthPacking: THREE.RGBADepthPacking })); } m.side = side; const q = many ? new THREE.InstancedMesh(box, m, 1) : new THREE.Mesh(box, m); if (many > 1) q.instanceColor = new THREE.InstancedBufferAttribute(new Float32Array(3), 3); S.children[S.children.length] = q; renderer.compile(S, eye); S.children.pop(); T.push(m); }
    return T;
  }
  const eye = new THREE.Camera();
  // everything that is in a scene (what is out of sight in it, too), drawn into a target of this kind -> { ready(): whether it could be drawn without waiting, take(): wait for what is not there yet }
  // (what is marked userData.later is left out: nobody sees it yet, and its programs are asked for by themselves)
  function ask(sc, cam, target) {
    const late = []; sc.traverse(o => { if (o.userData.later && o.parent) late.push([o.parent, o.parent.children.indexOf(o), o]); }); for (const [p, , o] of late.slice().reverse()) p.children.splice(p.children.indexOf(o), 1);
    const had = new Set(renderer.info.programs), rt0 = renderer.getRenderTarget(), check = renderer.debug.checkShaderErrors; renderer.debug.checkShaderErrors = false; asking = true; gl.getProgramParameter = () => 0;      // (which programs have no uniforms, says this, so three.js finds nothing to wait for)
    let T = []; try { renderer.setRenderTarget(target); renderer.compile(sc, cam); if (renderer.shadowMap.enabled) { renderer.setRenderTarget(dark); T = shades(sc); } } finally { delete gl.getProgramParameter; asking = false; renderer.debug.checkShaderErrors = check; renderer.setRenderTarget(rt0); for (const [p, i, o] of late) p.children.splice(i, 0, o); }
    const L = renderer.info.programs.filter(p => !had.has(p)); for (const p of L) { const u = p.getUniforms(), get = p.getUniforms; List = u.constructor; p.getUniforms = () => { if (asking) return u; p.getUniforms = get; const q = new List(gl, p.program); u.seq = q.seq; u.map = q.map; if (!gl.getProgramParameter(p.program, gl.LINK_STATUS)) complain(p); return u; }; }
    const o = { sc, n: L.length, ready: () => !ext || L.every(p => !p.program || gl.getProgramParameter(p.program, ext.COMPLETION_STATUS_KHR)), take() {
      const i = open.indexOf(o); if (i < 0) return; open.splice(i, 1); if (!List) return; const own = m => { const k = renderer.properties.get(m); if (k.currentProgram) k.uniformsList = List.seqWithValue(k.currentProgram.getUniforms().seq, k.uniforms); }; for (const m of T) own(m); sc.traverse(q => { for (const m of Array.isArray(q.material) ? q.material : q.material ? [q.material] : []) own(m); });
    } }; open.push(o); return o;
  }
  function complain(p) { for (const s of [p.vertexShader, p.fragmentShader]) { const t = gl.getShaderInfoLog(s); if (t) console.error('THREE.WebGLProgram: shader error: ' + t + gl.getShaderSource(s).split('\n').map((l, i) => (i + 1) + ': ' + l).join('\n')); } if (!gl.getProgramInfoLog(p.program)) return; console.error('THREE.WebGLProgram: ' + gl.getProgramInfoLog(p.program)); }
  // (a test says so when a program wants more pictures at once than every graphics card can give it)
  const told = new WeakSet(); function units() { for (const p of renderer.info.programs) if (p.program && !told.has(p)) { told.add(p); let n = 0; const u = gl.getProgramParameter(p.program, gl.ACTIVE_UNIFORMS), N = []; for (let i = 0; i < u; i++) { const a = gl.getActiveUniform(p.program, i); if ([gl.SAMPLER_2D, gl.SAMPLER_CUBE, gl.SAMPLER_3D, gl.SAMPLER_2D_ARRAY, gl.SAMPLER_2D_SHADOW].includes(a.type)) { n += a.size; N.push(a.name); } } if (n > 16) console.error('12_render: ' + n + ' pictures in one shader, more than the 16 there may be (' + p.name + '): ' + N.join(' ')); } }
  return { many: !!ext, units, ask, due: sc => { for (const o of open.slice()) if (o.sc === sc) o.take(); }, tidy: () => { for (const o of open.slice()) if (o.ready()) o.take(); }, open };
})();

// A picture that has grown by a few pieces (a canvas, or an array of numbers): only those go to the graphics card, not all of it again. L: [[x, y, w, h], ...] in dots, counted from the top of a canvas, from the first row of an array
const RENEW = (() => {
  const gl = renderer.getContext(); let c = null, g = null;
  return (tex, L) => {
    const q = renderer.properties.get(tex), im = tex.image, S = renderer.state; if (!renderer.capabilities.isWebGL2 || !q.__webglTexture || q.__version !== tex.version) { tex.needsUpdate = true; return; }
    S.activeTexture(gl.TEXTURE0); S.bindTexture(gl.TEXTURE_2D, q.__webglTexture); gl.pixelStorei(gl.UNPACK_ALIGNMENT, tex.unpackAlignment); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, tex.premultiplyAlpha);
    for (let [x, y, w, h] of L) {
      x = Math.max(0, Math.floor(x)); y = Math.max(0, Math.floor(y)); w = Math.min(im.width - x, Math.ceil(w)); h = Math.min(im.height - y, Math.ceil(h)); if (w < 1 || h < 1) continue;
      if (im.data) { const part = new Uint8Array(w * h * 4); for (let j = 0; j < h; j++) { const at = ((y + j) * im.width + x) * 4; part.set(im.data.subarray(at, at + w * 4), j * w * 4); } gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, false); gl.texSubImage2D(gl.TEXTURE_2D, 0, x, y, w, h, gl.RGBA, gl.UNSIGNED_BYTE, part); continue; }
      if (!c) { c = mkCanvas(w, h); g = c.getContext('2d', { willReadFrequently: true }); } if (c.width < w || c.height < h) { c.width = Math.max(c.width, w); c.height = Math.max(c.height, h); } g.globalCompositeOperation = 'copy'; g.drawImage(im, x, y, w, h, 0, 0, w, h);
      gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, tex.flipY); gl.texSubImage2D(gl.TEXTURE_2D, 0, x, tex.flipY ? im.height - y - h : y, gl.RGBA, gl.UNSIGNED_BYTE, c.width === w && c.height === h ? c : g.getImageData(0, 0, w, h));
    }
    if (tex.generateMipmaps) gl.generateMipmap(gl.TEXTURE_2D); S.unbindTexture();
  };
})();

// ----------------------------------------------------------------------------- drawing over the whole target
const FSQ = (() => {
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute([-1, -1, 0, 3, -1, 0, -1, 3, 0], 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute([0, 0, 2, 0, 0, 2], 2));
  const m = new THREE.Mesh(g, null), s = new THREE.Scene(), c = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1); m.frustumCulled = false; s.add(m);
  const mat = (frag, uniforms, o = {}) => new THREE.ShaderMaterial(Object.assign({ uniforms, vertexShader: 'varying vec2 vU;\nvoid main() { vU = uv; gl_Position = vec4( position.xy, 0.0, 1.0 ); }', fragmentShader: 'varying vec2 vU;\n' + frag, depthTest: false, depthWrite: false, toneMapped: false, blending: THREE.NoBlending }, o));
  function draw(material, target, side = 0, level = 0) {      // (side, level: which of a cube's six pictures, and which of its sizes)
    const rt0 = renderer.getRenderTarget(), au = renderer.shadowMap.autoUpdate; renderer.shadowMap.autoUpdate = false; m.material = material;
    renderer.setRenderTarget(target, side, level); renderer.render(s, c); renderer.setRenderTarget(rt0); renderer.shadowMap.autoUpdate = au;
  }
  const ask = (L, target) => { const sc = new THREE.Scene(); for (const q of L) sc.add(new THREE.Mesh(g, q)); return AHEAD.ask(sc, c, target); };      // the programs for these: AHEAD
  return { mat, draw, ask, all: (L, target) => ask(L, target).take() };
})();

// ----------------------------------------------------------------------------- the picture
const SOFT = [];                  // told whenever the target changes whether it has samples to fill: glass, bars and wire are mixed in instead where it has none (18_solid.js)
const POST = (() => {
  const gl = renderer.getContext(), on = HDR_OK && !TEST.plain, MAXPIX = 3.7e6;
  const Q = { level: TEST.quality !== undefined ? TEST.quality : 4, scale: 1, msaa: 4, ao: true, ssr: true, shafts: true };   // what is switched on: see set()
  const grade = { con: 1.0, sat: 1.0, tint: new THREE.Vector3(1, 1, 1), lift: new THREE.Vector3(0, 0, 0), bloom: 0.07, vig: 0.24, ao: 1.0, shaft: 0, dark: 0, split: null };
  let W = 0, H = 0, T = null, dirty = true; const size = new THREE.Vector2();
  const rt = (w, h, o = {}) => new THREE.WebGLRenderTarget(Math.max(1, w | 0), Math.max(1, h | 0), Object.assign({ type: THREE.HalfFloatType, format: THREE.RGBAFormat, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter, generateMipmaps: false, depthBuffer: false, stencilBuffer: false }, o));
  function drop() { if (!T) return; for (const k in T) { const v = T[k]; if (Array.isArray(v)) v.forEach(q => q.dispose()); else if (v && v.dispose) { if (v.depthTexture) v.depthTexture.dispose(); v.dispose(); } } T = null; }
  // the target the street is drawn into, or another of the same kind: a graphics driver gets things ready for one kind of target at a time
  function canvas(w, h) {
    const samples = Q.msaa > 1 ? Math.min(Q.msaa, SAMPLES) : 0; if (!on) { const t = new THREE.WebGLRenderTarget(w, h); t.texture.encoding = renderer.outputEncoding; return t; }      // (without the effects it is the page itself)
    const t = samples > 1 ? new THREE.WebGLMultisampleRenderTarget(w, h, { type: THREE.HalfFloatType, format: THREE.RGBAFormat, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter, generateMipmaps: false, depthBuffer: true, stencilBuffer: false }) : rt(w, h, { depthBuffer: true }); if (samples > 1) t.samples = samples;
    t.depthTexture = new THREE.DepthTexture(w, h, THREE.UnsignedIntType); t.depthTexture.minFilter = t.depthTexture.magFilter = THREE.NearestFilter; return t;
  }
  function targets() {
    renderer.getDrawingBufferSize(size); const s = Math.min(1, Math.sqrt(MAXPIX / (size.x * size.y)), Q.scale), w = Math.max(16, Math.round(size.x * s)), h = Math.max(16, Math.round(size.y * s));
    if (T && !dirty && w === W && h === H) return; drop(); dirty = false; W = w; H = h; T = {};
    const samples = Q.msaa > 1 ? Math.min(Q.msaa, SAMPLES) : 0; GU.uCut.value = samples > 1 ? 0.02 : 0.45; GU.uPx.value.set(w / 2, h / 2, samples > 1 ? 0.5 : 0.56); for (const f of SOFT) f(samples > 1);
    T.main = canvas(w, h);
    if (Q.ao) { T.ao = rt(w / 2, h / 2); T.ao2 = rt(w / 2, h / 2); }
    if (Q.ssr) { T.ssr = rt(w / 2, h / 2); T.ssr2 = rt(w / 2, h / 2); }
    T.down = []; T.up = []; let bw = w / 2, bh = h / 2; for (let i = 0; i < 6 && bh > 6; i++) { T.down.push(rt(bw, bh)); T.up.push(rt(bw, bh)); bw /= 2; bh /= 2; }
    if (Q.shafts) { T.sh = rt(w / 4, h / 4); T.sh2 = rt(w / 4, h / 4); }
    T.ldr = rt(w, h, { type: THREE.UnsignedByteType });
  }
  const DEPTH = `
uniform sampler2D tD; uniform mat4 uPI; uniform vec2 uNF;
float ign( vec2 p ) { return fract( 52.9829189 * fract( dot( p, vec2( 0.06711056, 0.00583715 ) ) ) ); }
float linZ( float z ) { return uNF.x * uNF.y / ( uNF.y - z * ( uNF.y - uNF.x ) ); }                                  // a depth reading as meters in front of the camera
vec3 at( vec2 uv ) { float z = textureLod( tD, uv, 0.0 ).r; vec4 p = uPI * vec4( uv * 2.0 - 1.0, z * 2.0 - 1.0, 1.0 ); return p.xyz / p.w; }
`;
  const dU = () => ({ tD: { value: null }, uPI: { value: new THREE.Matrix4() }, uNF: { value: new THREE.Vector2() } });

  // ---- soft shade where surfaces meet, from the depth picture: how much of the space around a point is filled
  const mAO = FSQ.mat(DEPTH + `
uniform vec2 uE; uniform float uK, uA;
void main() {
 vec2 c = ( floor( vU / uE + 0.25 ) + 0.5 ) * uE;            // (the middle of a dot of the depth picture: this one is half its size, and halfway between two dots which of them is read is a matter of rounding)
 float z0 = textureLod( tD, c, 0.0 ).r; if ( z0 >= 1.0 ) { gl_FragColor = vec4( 1.0, 1e4, 0.0, 1.0 ); return; }
 vec3 p = at( c ), r = at( c + vec2( uE.x, 0.0 ) ) - p, l = p - at( c - vec2( uE.x, 0.0 ) ), u = at( c + vec2( 0.0, uE.y ) ) - p, d = p - at( c - vec2( 0.0, uE.y ) );
 vec3 n = normalize( cross( abs( r.z ) < abs( l.z ) ? r : l, abs( u.z ) < abs( d.z ) ? u : d ) );
 float D = - p.z, a = ign( gl_FragCoord.xy ) * 6.2831853, occ = 0.0, wide = 0.0;
 for ( int i = 0; i < 14; i ++ ) {
  float t = ( float( i ) + 0.5 ) / 14.0, R = i < 8 ? 0.55 : 2.6, k = i < 8 ? t * 1.75 : ( t - 0.5714 ) * 2.33, ang = a + float( i ) * 2.39996;
  float px = clamp( R * uK / D, 0.004, 0.22 ) * k; vec3 v = at( ( floor( clamp( c + vec2( cos( ang ) / uA, sin( ang ) ) * px, vec2( 0.001 ), vec2( 0.999 ) ) / uE ) + 0.5 ) * uE ) - p; float vv = dot( v, v ), vn = dot( v, n ) - 0.012 - 0.0011 * D;
  float f = max( 1.0 - vv / ( R * R ), 0.0 ), q = f * f * max( vn, 0.0 ) / ( sqrt( vv ) + 0.02 );
  if ( i < 8 ) occ += q; else wide += q;
 }
 float s = 1.0 - clamp( occ / 8.0 * 2.6 + wide / 6.0 * 1.35, 0.0, 0.94 );
 gl_FragColor = vec4( mix( s, 1.0, smoothstep( 90.0, 220.0, D ) ), D, 0.0, 1.0 );
}`, Object.assign(dU(), { uE: { value: new THREE.Vector2() }, uK: { value: 1 }, uA: { value: 1 } }));
  const mBlur = FSQ.mat(`
uniform sampler2D tA; uniform vec2 uS;
void main() {
 vec4 c = texture2D( tA, vU ); float s = c.r, w = 1.0;
 for ( int i = 1; i < 4; i ++ ) { float g = exp( - float( i * i ) * 0.16 ); for ( int k = 0; k < 2; k ++ ) { vec4 q = texture2D( tA, vU + uS * float( k == 0 ? i : - i ) ); float e = g * exp( - abs( q.g - c.g ) / ( 0.05 + c.g * 0.02 ) ); s += q.r * e; w += e; } }
 gl_FragColor = vec4( s / w, c.g, 0.0, 1.0 );
}`, { tA: { value: null }, uS: { value: new THREE.Vector2() } });

  // ---- what wet asphalt, water and a polished floor mirror: followed through the picture itself. A surface says how much it mirrors in the picture's alpha (1 - a)
  const mSSR = FSQ.mat(DEPTH + `
uniform sampler2D tC, tN; uniform mat4 uVI, uV, uP; uniform vec3 uCam, uNear; uniform float uT, uFloor, uTop;      // uNear: how far a mirrored ray is followed (m), how thick things are taken to be (m), and how much more for each meter away: in a room all of it is less
float hsh( vec2 p ) { return fract( sin( dot( p, vec2( 127.1, 311.7 ) ) ) * 43758.5453 ); }
void main() {
 gl_FragColor = vec4( 0.0 ); float m = 1.0 - texture2D( tC, vU ).a; if ( m < 0.02 ) return;
 vec2 c0 = ( floor( vU * vec2( textureSize( tD, 0 ) ) + 0.25 ) + 0.5 ) / vec2( textureSize( tD, 0 ) );
 float z0 = textureLod( tD, c0, 0.0 ).r; if ( z0 >= 1.0 ) return;
 vec3 p = at( c0 ), w = ( uVI * vec4( p, 1.0 ) ).xyz, V = normalize( w - uCam ); float D = - p.z, water = step( w.y, -0.3 ), j = ign( gl_FragCoord.xy + 3.7 );
 vec2 r1 = vec2( hsh( gl_FragCoord.xy ), hsh( gl_FragCoord.yx + 7.3 ) ) - 0.5; vec3 N;
 if ( water > 0.5 ) { vec2 q = vec2( w.x, w.z ) / 26.0; vec3 a = texture2D( tN, q * 2.3 + uT * vec2( 0.011, 0.005 ) ).xyz + texture2D( tN, q * 0.9 - uT * vec2( 0.004, 0.008 ) ).xyz - 1.0; vec2 b = texture2D( tN, q.yx * 6.1 + uT * vec2( 0.034, -0.026 ) ).yx * 2.0 - 1.0; N = normalize( vec3( a.x * 0.40 + b.x * 0.22 / ( 1.0 + D * 0.035 ), 1.0, a.y * 0.40 + b.y * 0.22 / ( 1.0 + D * 0.035 ) ) ); }
 else { float s = 0.045 * uFloor; if ( uFloor < 0.0 ) { float ro = 0.75 - 0.65 * ( 0.5 - sin( asin( 1.0 - 2.0 * m ) / 3.0 ) ); s = min( 1.8 * ro * ro, 0.42 ); r1 *= sqrt( hsh( gl_FragCoord.yx + 31.7 ) ) * 1.4; } N = normalize( vec3( r1.x * s, 1.0, r1.y * s ) ); }      // (uFloor below 0: indoors. A varnished floor mirrors what touches it sharply and what is farther off more and more softly, by how rough it is, which its share in the mirror picture tells)
 vec3 R = reflect( V, N ); R.y = water > 0.5 ? abs( R.y ) + 0.006 : max( R.y, 0.015 );      // (what a wave throws down onto the next one comes up again off that)
 R = normalize( R ); vec3 rv = mat3( uV ) * R;
 float far = min( uNear.x, rv.z > 0.0 ? ( D - uNF.x * 1.5 ) / rv.z : uNear.x ); if ( far < 0.05 ) return;
 vec4 a0 = uP * vec4( p + rv * 0.02, 1.0 ), a1 = uP * vec4( p + rv * far, 1.0 ); vec3 s0 = a0.xyz / a0.w * 0.5 + 0.5, s1 = a1.xyz / a1.w * 0.5 + 0.5, ds = s1 - s0;
 float cl = 1.0; if ( ds.x > 0.0 ) cl = min( cl, ( 1.0 - s0.x ) / ds.x ); else if ( ds.x < 0.0 ) cl = min( cl, - s0.x / ds.x ); if ( ds.y > 0.0 ) cl = min( cl, ( 1.0 - s0.y ) / ds.y ); else if ( ds.y < 0.0 ) cl = min( cl, - s0.y / ds.y ); ds *= cl;
 float hit = 0.0, t = 0.0, tp = 0.0; const float N0 = 30.0;
 for ( float i = 0.0; i < N0; i += 1.0 ) {
  float u = ( i + j ) / N0; tp = t; t = u * ( 0.35 + 0.65 * u ); vec3 s = s0 + ds * t; float zs = linZ( textureLod( tD, s.xy, 0.0 ).r ), zr = linZ( s.z );
  if ( zr > zs + 0.02 && zr - zs < uNear.y + zr * uNear.z ) { hit = 1.0; break; }
 }
 if ( hit < 0.5 ) {                    // over open water what stands far away is mirrored too, a city or hills: looked up where it would be if it were most of a mile off
  if ( water < 0.5 ) return; vec4 q = uP * vec4( p + rv * 900.0, 1.0 ); if ( q.w <= 0.0 ) return; vec2 h = q.xy / q.w * 0.5 + 0.5, e = smoothstep( vec2( 0.0 ), vec2( 0.07, 0.03 ), h ) * smoothstep( vec2( 0.0 ), vec2( 0.05 ), 1.0 - h ); float zh = textureLod( tD, h, 0.0 ).r; if ( e.x * e.y <= 0.0 || zh >= 1.0 || linZ( zh ) < 130.0 ) return;
  gl_FragColor = vec4( min( texture2D( tC, h ).rgb, vec3( 12.0 ) ), 1.0 ) * ( e.x * e.y ); return;
 }
 float lo = tp, hi = t; for ( int k = 0; k < 5; k ++ ) { float mid = ( lo + hi ) * 0.5; vec3 s = s0 + ds * mid; if ( linZ( s.z ) > linZ( textureLod( tD, s.xy, 0.0 ).r ) + 0.02 ) hi = mid; else lo = mid; }
 vec2 h = ( s0 + ds * hi ).xy; float zh = textureLod( tD, h, 0.0 ).r; if ( zh >= 1.0 || ( uVI * vec4( at( h ), 1.0 ) ).y > uTop ) return;
 vec2 e = smoothstep( vec2( 0.0 ), vec2( 0.07 ), h ) * smoothstep( vec2( 0.0 ), vec2( 0.05 ), 1.0 - h );
 gl_FragColor = vec4( min( texture2D( tC, h ).rgb, vec3( 12.0 ) ), 1.0 ) * ( e.x * e.y );
}`, Object.assign(dU(), { tC: { value: null }, tN: { value: null }, uVI: { value: new THREE.Matrix4() }, uV: { value: new THREE.Matrix4() }, uP: { value: new THREE.Matrix4() }, uCam: { value: new THREE.Vector3() }, uT: { value: 0 }, uFloor: { value: 1 }, uTop: { value: 1e6 }, uNear: { value: new THREE.Vector3(160, 1, 0.09) } }));
  // rough ground draws a mirrored light out into a streak: the mirror picture is smeared, more down than across
  const mSmear = FSQ.mat(`
uniform sampler2D tA; uniform vec2 uS;
void main() { vec4 s = texture2D( tA, vU ); float w = 1.0; for ( int i = 1; i < 6; i ++ ) { float g = exp( - float( i * i ) * 0.09 ); s += ( texture2D( tA, vU + uS * float( i ) ) + texture2D( tA, vU - uS * float( i ) ) ) * g; w += 2.0 * g; } gl_FragColor = s / w; }`, { tA: { value: null }, uS: { value: new THREE.Vector2() } });

  // ---- glow: the picture made smaller step by step, then added back up
  const mDown = FSQ.mat(`
uniform sampler2D tA; uniform vec2 uE; uniform float uFirst;
vec3 q( vec2 o ) { vec3 c = texture2D( tA, vU + o * uE ).rgb; float l = c.r + c.g + c.b; return isnan( l ) || isinf( l ) ? vec3( 0.0 ) : min( c, vec3( 30.0 ) ); }      // (a dot that came out as no number at all must not spread)
float k( vec3 c ) { return mix( 1.0, 1.0 / ( 1.0 + max( c.r, max( c.g, c.b ) ) ), uFirst ); }
void main() {
 vec3 a = q( vec2( -1.0, -1.0 ) ), b = q( vec2( 1.0, -1.0 ) ), c = q( vec2( -1.0, 1.0 ) ), d = q( vec2( 1.0, 1.0 ) ), e = q( vec2( 0.0 ) );
 vec3 f = q( vec2( -2.0, 0.0 ) ), g = q( vec2( 2.0, 0.0 ) ), h = q( vec2( 0.0, -2.0 ) ), i = q( vec2( 0.0, 2.0 ) );
 float ka = k( a ), kb = k( b ), kc = k( c ), kd = k( d ), ke = k( e ), kf = k( f ), kg = k( g ), kh = k( h ), ki = k( i );     // (a single very bright dot must not flicker: its weight is held down)
 vec3 s = ( a * ka + b * kb + c * kc + d * kd ) * 0.16 + e * ke * 0.12 + ( f * kf + g * kg + h * kh + i * ki ) * 0.06; float w = ( ka + kb + kc + kd ) * 0.16 + ke * 0.12 + ( kf + kg + kh + ki ) * 0.06;
 gl_FragColor = vec4( max( s / w, vec3( 0.0 ) ), 1.0 );
}`, { tA: { value: null }, uE: { value: new THREE.Vector2() }, uFirst: { value: 0 } });
  const mUp = FSQ.mat(`
uniform sampler2D tA, tB; uniform vec2 uE; uniform float uW;
void main() {
 vec3 s = texture2D( tB, vU ).rgb * 4.0; vec2 e = uE;
 s += ( texture2D( tB, vU + vec2( e.x, 0.0 ) ).rgb + texture2D( tB, vU - vec2( e.x, 0.0 ) ).rgb + texture2D( tB, vU + vec2( 0.0, e.y ) ).rgb + texture2D( tB, vU - vec2( 0.0, e.y ) ).rgb ) * 2.0;
 s += texture2D( tB, vU + e ).rgb + texture2D( tB, vU - e ).rgb + texture2D( tB, vU + vec2( e.x, - e.y ) ).rgb + texture2D( tB, vU + vec2( - e.x, e.y ) ).rgb;
 gl_FragColor = vec4( texture2D( tA, vU ).rgb + s / 16.0 * uW, 1.0 );
}`, { tA: { value: null }, tB: { value: null }, uE: { value: new THREE.Vector2() }, uW: { value: 1 } });

  // ---- shafts of light: the bright sky near the sun, drawn out away from it past whatever stands in front
  const mSky = FSQ.mat(`
uniform sampler2D tA, tD; uniform vec2 uSun; uniform float uA;
void main() { float z = textureLod( tD, vU, 0.0 ).r; vec2 d = ( vU - uSun ) * vec2( uA, 1.0 ); vec3 c = z >= 1.0 ? min( texture2D( tA, vU ).rgb, vec3( 6.0 ) ) : vec3( 0.0 ); gl_FragColor = vec4( c * exp( - dot( d, d ) * 5.0 ), 1.0 ); }`, { tA: { value: null }, tD: { value: null }, uSun: { value: new THREE.Vector2() }, uA: { value: 1 } });
  const mShaft = FSQ.mat(`
uniform sampler2D tA; uniform vec2 uSun; uniform float uL;
float ign( vec2 p ) { return fract( 52.9829189 * fract( dot( p, vec2( 0.06711056, 0.00583715 ) ) ) ); }
void main() { vec2 d = ( uSun - vU ) * uL / 14.0, p = vU + d * ign( gl_FragCoord.xy ); vec3 s = vec3( 0.0 ); float w = 0.0; for ( int i = 0; i < 14; i ++ ) { float g = 1.0 - float( i ) / 20.0; s += texture2D( tA, p ).rgb * g; w += g; p += d; } gl_FragColor = vec4( s / w, 1.0 ); }`, { tA: { value: null }, uSun: { value: new THREE.Vector2() }, uL: { value: 1 } });

  // ---- all of it put together, and down to screen colors
  const FILM = `
uniform float uCon, uSat, uStops;            // uStops: contrast in stops about a middle gray, before the curve
vec3 film( vec3 c ) {                    // AgX (Troy Sobotka's film curve, the fit three.js and Filament use), with a little of its contrast given back: bright colors go toward white instead of turning into flat primaries
 c = mat3( 0.6274, 0.0691, 0.0164, 0.3293, 0.9195, 0.0880, 0.0433, 0.0113, 0.8956 ) * c;
 c = mat3( 0.856627153315983, 0.137318972929847, 0.11189821299995, 0.0951212405381588, 0.761241990602591, 0.0767994186031903, 0.0482516061458583, 0.101439036467562, 0.811302368396859 ) * c;
 c = clamp( ( ( log2( max( c, 1e-10 ) ) + 2.47393 ) * uStops + 10.0 ) / 16.5, 0.0, 1.0 ); vec3 x2 = c * c, x4 = x2 * x2;
 c = 15.5 * x4 * x2 - 40.14 * x4 * c + 31.96 * x4 - 6.868 * x2 * c + 0.4298 * x2 + 0.1191 * c - 0.00232;
 float l; c = pow( max( c, 0.0 ), vec3( uCon ) ); l = dot( c, vec3( 0.2126, 0.7152, 0.0722 ) ); c = max( l + ( c - l ) * uSat, 0.0 );
 c = mat3( 1.1271005818144368, -0.1413297634984383, -0.14132976349843826, -0.11060664309660323, 1.157823702216272, -0.11060664309660294, -0.016493938717834573, -0.016493938717834257, 1.2519364065950405 ) * c;
 c = pow( max( c, 0.0 ), vec3( 2.2 ) );
 return clamp( mat3( 1.6605, -0.1246, -0.0182, -0.5876, 1.1329, -0.1006, -0.0728, -0.0083, 1.1187 ) * c, 0.0, 1.0 );
}
vec3 screen( vec3 c ) { c = film( c ); return mix( 12.92 * c, 1.055 * pow( c, vec3( 1.0 / 2.4 ) ) - 0.055, step( 0.0031308, c ) ); }
`;
  const mFinal = FSQ.mat(DEPTH + FILM + (ROOMY ? '#define ROOMY\nuniform mat4 uEyeI; uniform vec4 uEyeE, uEye0, uEye1; uniform samplerCube uRoomC; uniform float uExpo;' : '') + `
uniform sampler2D tC, tAO, tS, tB, tH; uniform vec2 uE; uniform mat4 uVI; uniform vec3 uCam, uTint, uLift, uShC, uCool, uWarm; uniform float uBloom, uVig, uAO, uUseAO, uUseS, uUseH, uT, uA, uBN, uDark;
void main() {
 vec4 c0 = texture2D( tC, vU ); { float l = c0.r + c0.g + c0.b + c0.a; if ( isnan( l ) || isinf( l ) ) c0 = vec4( texture2D( tB, vU ).rgb * uBN, 1.0 ); } vec3 c = c0.rgb; float z = textureLod( tD, vU, 0.0 ).r;
 if ( z < 1.0 ) {
  float D = linZ( z ), open = 1.0;
  if ( uUseAO > 0.5 ) {                  // the shade picture is half size: of the four readings round a point, those at its own distance count
   vec2 g = vU / uE - 0.5, b = floor( g ), f = g - b; float s = 0.0, w = 0.0;
   for ( int j = 0; j < 2; j ++ ) for ( int i = 0; i < 2; i ++ ) { vec4 q = texture2D( tAO, ( b + vec2( float( i ), float( j ) ) + 0.5 ) * uE ); float k = ( i == 0 ? 1.0 - f.x : f.x ) * ( j == 0 ? 1.0 - f.y : f.y ) * exp( - abs( q.g - D ) / ( 0.04 + D * 0.015 ) ) + 1e-4; s += q.r * k; w += k; }
   float ao = pow( s / w, uAO ), l = dot( c, vec3( 0.3, 0.6, 0.1 ) ); ao = mix( ao, 1.0, smoothstep( 0.5, 2.4, l ) * 0.8 );   // (a lit window or a sunlit wall is not dimmed by it)
   open = ao * ao; c *= mix( vec3( ao ), vec3( 1.0 ), clamp( ( 1.0 - ao ) * c * 0.6, 0.0, 1.0 ) );
  }
  float m = 1.0 - c0.a;
  if ( uUseS > 0.5 && m > 0.01 ) {
   vec4 s = texture2D( tS, vU ); vec4 vp = uPI * vec4( vU * 2.0 - 1.0, z * 2.0 - 1.0, 1.0 ); vec3 w = ( uVI * vec4( vp.xyz / vp.w, 1.0 ) ).xyz, V = normalize( uCam - w ); float nv = clamp( V.y, 0.0, 1.0 );
   #ifdef ROOMY
   vec3 rp = ( uEyeI * vec4( w, 1.0 ) ).xyz; if ( uEyeE.w > 0.0 && all( greaterThan( rp, uEye0.xyz - 0.02 ) ) && all( lessThan( rp, uEye1.xyz + 0.02 ) ) ) {      // in a room: where the ray did not meet anything in the picture, the picture of the room all round is what it mirrors. How rough the surface is is told by how much of a mirror it says it is
    { float ro = 0.75 - 0.65 * ( 0.5 - sin( asin( 1.0 - 2.0 * m ) / 3.0 ) ); vec4 r = ro * vec4( -1.0, -0.0275, -0.572, 0.022 ) + vec4( 1.0, 0.0425, 1.04, -0.04 ); float a = min( r.x * r.x, exp2( -9.28 * max( nv, 0.04 ) ) ) * r.x + r.y, f = 0.04 * ( -1.04 * a + r.z ) + 1.04 * a + r.w;
     vec3 R = reflect( ( uEyeI * vec4( - V, 0.0 ) ).xyz, vec3( 0.0, 1.0, 0.0 ) ), t = max( ( uEye1.xyz - rp ) / R, ( uEye0.xyz - rp ) / R ), was = textureLod( uRoomC, rp + R * max( min( min( t.x, t.y ), t.z ), 0.0 ) - uEyeE.xyz, 5.5 * sqrt( ro ) ).rgb * uExpo; float k = clamp( s.a, 0.0, 1.0 ); c += mix( was * open, s.rgb / max( s.a, 1e-3 ), k ) * f * m; }
   } else
   #endif
   { float F = 0.035 + 0.965 * pow( 1.0 - nv, 5.0 ); F = clamp( F * 1.25, 0.0, 0.92 ) * m; if ( s.a > 0.003 ) c = mix( c, s.rgb / s.a, F * clamp( s.a, 0.0, 1.0 ) ); }
  }
 }
 if ( uUseH > 0.5 ) c += texture2D( tH, vU ).rgb * uShC;
 c = mix( c, texture2D( tB, vU ).rgb * uBN, uBloom );
 vec2 q = ( vU - 0.5 ) * vec2( min( uA, 1.9 ), 1.0 ); c *= 1.0 - uVig * smoothstep( 0.22, 1.15, length( q ) ); c = max( c * uTint + uLift, 0.0 );
 if ( uDark > 0.0 ) { float l = dot( c, vec3( 0.2126, 0.7152, 0.0722 ) ); c = mix( c, l * vec3( 0.74, 0.98, 1.50 ), uDark * ( 1.0 - smoothstep( 0.004, 0.20, l ) ) ); }      // (the eye hardly sees color where there is little light, and what it sees is bluish)
 c = screen( c ); c = min( c * mix( uCool, uWarm, smoothstep( 0.08, 0.62, dot( c, vec3( 0.2126, 0.7152, 0.0722 ) ) ) ), 1.0 );      // (what is dark a little cooler, what is bright a little warmer)
 c += ( ign( gl_FragCoord.xy + fract( uT ) * 61.0 ) - 0.5 ) / 255.0;
 gl_FragColor = vec4( c, dot( c, vec3( 0.299, 0.587, 0.114 ) ) );
}`, Object.assign(dU(), { tC: { value: null }, tAO: { value: null }, tS: { value: null }, tB: { value: null }, tH: { value: null }, uE: { value: new THREE.Vector2() }, uVI: { value: new THREE.Matrix4() }, uCam: { value: new THREE.Vector3() }, uTint: { value: new THREE.Vector3(1, 1, 1) }, uLift: { value: grade.lift }, uShC: { value: new THREE.Vector3() }, uCool: { value: new THREE.Vector3(1, 1, 1) }, uWarm: { value: new THREE.Vector3(1, 1, 1) }, uBloom: { value: 0.07 }, uCon: { value: 1 }, uSat: { value: 1 }, uStops: { value: 1 }, uVig: { value: 0.2 }, uAO: { value: 1 }, uUseAO: { value: 0 }, uUseS: { value: 0 }, uUseH: { value: 0 }, uT: { value: 0 }, uA: { value: 1.7 }, uBN: { value: 1 }, uDark: { value: 0 } }, ROOMY ? { uEyeI: GU.uEyeI, uEyeE: GU.uEyeE, uEye0: GU.uEye0, uEye1: GU.uEye1, uRoomC: GU.uRoomC, uExpo: GU.uExpo } : {}));
  // ---- a lens that is wide open, for a portrait: what lies behind the one it is sharp on goes soft, and its lights spread out into discs. It is done with the finished picture: what is far enough behind is gathered at half size (with nothing of whoever stands in front in it), spread out, and put back
  const LENS = DEPTH + `
uniform sampler2D tA; uniform vec2 uF;                       // uF: from how far away on it is not sharp any more (m), how wide the lens is open (m, for a picture that shows one meter at one meter)
float wide( vec2 uv ) { return uF.y * max( 1.0 / uF.x - 1.0 / linZ( textureLod( tD, uv, 0.0 ).r ), 0.0 ); }      // how far a point there is spread out, for a picture that is one high
vec3 open( vec3 c ) { c *= c; return c / ( 1.06 - max( c.r, max( c.g, c.b ) ) ); }      // (back to something like light, where a lamp is many times brighter than a wall)
vec3 shut( vec3 c ) { return sqrt( c * 1.06 / ( 1.0 + max( c.r, max( c.g, c.b ) ) ) ); }
`;
  const lU = o => Object.assign(dU(), { tA: { value: null }, uF: { value: new THREE.Vector2() } }, o);
  const mBack = FSQ.mat(LENS + 'uniform vec2 uE; void main() { vec4 s = vec4( 0.0 ); for ( int i = 0; i < 4; i ++ ) { vec2 p = vU + ( vec2( float( i / 2 ), mod( float( i ), 2.0 ) ) - 0.5 ) * uE; if ( wide( p ) > 0.0 ) s += vec4( open( texture2D( tA, p ).rgb ), 1.0 ); } gl_FragColor = s * 0.25; }', lU({ uE: { value: new THREE.Vector2() } }));
  const mLens = FSQ.mat(LENS + `
uniform vec2 uE;
void main() {
 float R = wide( vU ); for ( int i = 0; i < 8; i ++ ) { float a = float( i ) * 0.7854; R = max( R, wide( vU + vec2( cos( a ), sin( a ) ) * uE * 3.0 ) ); }      // (right at the outline of whoever stands in front: what is behind goes on under it)
 if ( R * 0.5 < uE.y * 0.4 ) { gl_FragColor = vec4( 0.0 ); return; } R = min( R, 0.16 ) * 0.5; vec4 s = vec4( 0.0 ); float l = max( log2( R / uE.y * 0.36 ), 0.0 );
 for ( int i = 0; i < 56; i ++ ) { float r = sqrt( ( float( i ) + 0.5 ) / 56.0 ) * R, a = float( i ) * 2.39996; s += textureLod( tA, vU + vec2( cos( a ) * uE.x / uE.y, sin( a ) ) * r, l ); }
 s.a = max( s.a, 1e-3 ); gl_FragColor = vec4( s.rgb / s.a, 1.0 ) * step( 0.02, s.a );
}`, lU({ uE: { value: new THREE.Vector2() } }));
  const mSoft = FSQ.mat(LENS + 'uniform sampler2D tB; uniform float uH, uA, uDim; void main() { vec4 a = texture2D( tB, vU ); float d = wide( vU ) * uH, k = smoothstep( 0.8, 3.0, d ); if ( k > 0.0 ) { vec4 b = texture2D( tA, vU ) * 2.0; for ( int i = 0; i < 4; i ++ ) b += texture2D( tA, vU + ( vec2( float( i / 2 ), mod( float( i ), 2.0 ) ) - 0.5 ) * 6.0 / vec2( uH * uA, uH ) ); b /= max( b.a, 1e-3 ); a.rgb = mix( a.rgb, shut( b.rgb ) * mix( 1.0, uDim, smoothstep( 2.0, 7.0, d ) * ( 1.0 - smoothstep( 0.5, 2.4, max( b.r, max( b.g, b.b ) ) ) ) ), k ); } gl_FragColor = vec4( a.rgb, dot( a.rgb, vec3( 0.299, 0.587, 0.114 ) ) ); }', lU({ tB: { value: null }, uH: { value: 720 }, uA: { value: 1.7 }, uDim: { value: 1 } }));
  function lens(cam, depth, f) {   // T.ldr with the background out of focus -> the target that has it
    if (!T.far) { T.far = rt(W / 2, H / 2, { generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter }); T.far2 = rt(W / 2, H / 2); T.ldr2 = rt(W, H, { type: THREE.UnsignedByteType }); }
    const s = f[1] * cam.projectionMatrix.elements[5] * 0.5; for (const m of [mBack, mLens, mSoft]) { same(m, cam, depth); m.uniforms.uF.value.set(f[0], s); }
    mBack.uniforms.tA.value = T.ldr.texture; mBack.uniforms.uE.value.set(1 / W, 1 / H); FSQ.draw(mBack, T.far); mLens.uniforms.tA.value = T.far.texture; mLens.uniforms.uE.value.set(1 / T.far.width, 1 / T.far.height); FSQ.draw(mLens, T.far2);
    mSoft.uniforms.tA.value = T.far2.texture; mSoft.uniforms.tB.value = T.ldr.texture; mSoft.uniforms.uH.value = H; mSoft.uniforms.uA.value = W / H; mSoft.uniforms.uDim.value = f[2] === undefined ? 1 : f[2]; FSQ.draw(mSoft, T.ldr2); return T.ldr2;
  }
  // ---- and to the screen: edges that are still stepped are smoothed along their own direction (after Timothy Lottes's FXAA). uS: where the picture is coarser than the screen it is drawn up to it, and goes soft; what stands out from its neighbors then stands out a little more, but never more than the brightest or darkest of them
  const mScreen = FSQ.mat(`
uniform sampler2D tA; uniform vec2 uE; uniform float uS;
void main() {
 vec4 m = texture2D( tA, vU ); float a = texture2D( tA, vU + vec2( -1.0, -1.0 ) * uE ).a, b = texture2D( tA, vU + vec2( 1.0, -1.0 ) * uE ).a, c = texture2D( tA, vU + vec2( -1.0, 1.0 ) * uE ).a, d = texture2D( tA, vU + uE ).a;
 float lo = min( m.a, min( min( a, b ), min( c, d ) ) ), hi = max( m.a, max( max( a, b ), max( c, d ) ) );
 float up = uS > 0.0 ? clamp( m.a + uS * ( m.a - ( a + b + c + d ) * 0.25 ), lo, hi ) / max( m.a, 0.004 ) : 1.0;
 if ( hi - lo < max( 0.045, hi * 0.11 ) ) { gl_FragColor = vec4( m.rgb * up, 1.0 ); return; }
 vec2 g = vec2( - ( ( a + b ) - ( c + d ) ), ( a + c ) - ( b + d ) ); float r = max( ( a + b + c + d ) * 0.03125, 0.0078125 ), k = 1.0 / ( min( abs( g.x ), abs( g.y ) ) + r ); g = clamp( g * k, vec2( -8.0 ), vec2( 8.0 ) ) * uE;
 vec4 s = 0.5 * ( texture2D( tA, vU + g * ( 1.0 / 3.0 - 0.5 ) ) + texture2D( tA, vU + g * ( 2.0 / 3.0 - 0.5 ) ) ), l = s * 0.5 + 0.25 * ( texture2D( tA, vU - g * 0.5 ) + texture2D( tA, vU + g * 0.5 ) );
 gl_FragColor = vec4( l.a < lo || l.a > hi ? s.rgb : l.rgb, 1.0 );
}`, { tA: { value: null }, uE: { value: new THREE.Vector2() }, uS: { value: 0 } });

  const _v = new THREE.Vector3(), _d = new THREE.Vector3(), sunAt = new THREE.Vector3(); let clock = 0;
  const same = (m, cam, depth) => { const u = m.uniforms; u.tD.value = depth; if (u.uPI) { u.uPI.value.copy(cam.projectionMatrixInverse); u.uNF.value.set(cam.near, cam.far); } };
  // o.focus: [from how far away on things are out of focus, how wide the lens is open (both in m), how bright what is far behind stays], or nothing; o.sun: direction to a low sun whose light makes shafts (scene space); o.floor: how rough the mirroring ground is; o.top: what stands higher than this is not mirrored here (the ground's own shader does it); o.grade: another set of picture settings than the street's; o.gain: more light in the whole picture
  function render(sc, cam, o = {}) {
    renderer.info.reset(); GU.uExpo.value = renderer.toneMappingExposure; clock += 0.37;
    if (!on) { renderer.setRenderTarget(null); renderer.render(sc, cam); return; }
    const g = o.grade || grade;
    targets(); if (AHEAD.open.length) { AHEAD.due(sc); if (passes) passes.take(); } renderer.setRenderTarget(T.main); renderer.render(sc, cam); if (window.TEST && !(nth++ % 10)) AHEAD.units();
    const depth = T.main.depthTexture, U = mFinal.uniforms;
    if (Q.ao) {
      same(mAO, cam, depth); mAO.uniforms.uE.value.set(1 / W, 1 / H); mAO.uniforms.uK.value = cam.projectionMatrix.elements[5] * 0.5; mAO.uniforms.uA.value = W / H; FSQ.draw(mAO, T.ao);
      mBlur.uniforms.tA.value = T.ao.texture; mBlur.uniforms.uS.value.set(1 / T.ao.width, 0); FSQ.draw(mBlur, T.ao2); mBlur.uniforms.tA.value = T.ao2.texture; mBlur.uniforms.uS.value.set(0, 1 / T.ao.height); FSQ.draw(mBlur, T.ao);
      U.tAO.value = T.ao.texture; U.uE.value.set(1 / T.ao.width, 1 / T.ao.height);
    }
    if (Q.ssr) {
      const s = mSSR.uniforms; same(mSSR, cam, depth); s.tC.value = T.main.texture; s.tN.value = TX.waterN; s.uVI.value.copy(cam.matrixWorld); s.uV.value.copy(cam.matrixWorldInverse); s.uP.value.copy(cam.projectionMatrix); s.uCam.value.setFromMatrixPosition(cam.matrixWorld); s.uT.value = GU.uTime.value; s.uFloor.value = o.floor === undefined ? 1 : o.floor; s.uTop.value = o.top || 1e6; s.uNear.value.set(...(o.near || [160, 1, 0.09]));
      FSQ.draw(mSSR, T.ssr); mSmear.uniforms.tA.value = T.ssr.texture; mSmear.uniforms.uS.value.set(0, (o.floor < 0 ? 1.6 : 1.5) / T.ssr.height); FSQ.draw(mSmear, T.ssr2); mSmear.uniforms.tA.value = T.ssr2.texture; mSmear.uniforms.uS.value.set((o.floor < 0 ? 1.6 : 0.45) / T.ssr.width, 0); FSQ.draw(mSmear, T.ssr);
      U.tS.value = T.ssr.texture;
    }
    let src = T.main; T.down.forEach((d, i) => { mDown.uniforms.tA.value = src.texture; mDown.uniforms.uE.value.set(1 / src.width, 1 / src.height); mDown.uniforms.uFirst.value = i ? 0 : 1; FSQ.draw(mDown, d); src = d; });
    let up = T.down[T.down.length - 1]; for (let i = T.down.length - 2; i >= 0; i--) { mUp.uniforms.tA.value = T.down[i].texture; mUp.uniforms.tB.value = up.texture; mUp.uniforms.uE.value.set(1 / up.width, 1 / up.height); mUp.uniforms.uW.value = 0.92; FSQ.draw(mUp, T.up[i]); up = T.up[i]; }
    let n = 0; for (let i = 0; i < T.down.length; i++) n += Math.pow(0.92, i); U.tB.value = up.texture; U.uBN.value = 1 / n; U.uBloom.value = g.bloom;   // (the glow is a sum over sizes: uBN brings it back to an average)
    let sh = 0;
    if (Q.shafts && o.sun && g.shaft > 0) {
      sunAt.copy(o.sun).multiplyScalar(4000).add(_v.setFromMatrixPosition(cam.matrixWorld)); cam.getWorldDirection(_d); const f = _d.dot(o.sun);
      if (f > 0.05) { sunAt.project(cam); const sx = sunAt.x * 0.5 + 0.5, sy = sunAt.y * 0.5 + 0.5, off = Math.max(Math.abs(sx - 0.5), Math.abs(sy - 0.5)) - 0.5; sh = clamp(1 - off / 0.6, 0, 1) * clamp((f - 0.05) * 4, 0, 1);
        if (sh > 0) { mSky.uniforms.tA.value = T.main.texture; mSky.uniforms.tD.value = depth; mSky.uniforms.uSun.value.set(sx, sy); mSky.uniforms.uA.value = W / H; FSQ.draw(mSky, T.sh); mShaft.uniforms.uSun.value.set(sx, sy); mShaft.uniforms.tA.value = T.sh.texture; mShaft.uniforms.uL.value = 0.62; FSQ.draw(mShaft, T.sh2); mShaft.uniforms.tA.value = T.sh2.texture; mShaft.uniforms.uL.value = 0.09; FSQ.draw(mShaft, T.sh); } }
    }
    same(mFinal, cam, depth); U.tC.value = T.main.texture; U.uVI.value.copy(cam.matrixWorld); U.uCam.value.setFromMatrixPosition(cam.matrixWorld); U.uUseAO.value = Q.ao ? 1 : 0; U.uUseS.value = Q.ssr ? 1 : 0; U.uUseH.value = sh > 0 ? 1 : 0; if (sh > 0) { U.tH.value = T.sh.texture; U.uShC.value.setScalar(g.shaft * sh); }
    U.uCon.value = g.con; U.uSat.value = g.sat; U.uStops.value = g.stops || 1; U.uVig.value = g.vig; U.uTint.value.set(...(g.tint.isColor ? [g.tint.r, g.tint.g, g.tint.b] : [g.tint.x, g.tint.y, g.tint.z])).multiplyScalar(o.gain || 1); U.uLift.value = g.lift; const sp = g.split || [[1, 1, 1], [1, 1, 1]]; U.uCool.value.set(...sp[0]); U.uWarm.value.set(...sp[1]); U.uDark.value = g.dark || 0; U.uAO.value = g.ao * (o.ao === undefined ? 1 : o.ao); U.uT.value = clock; U.uA.value = W / H; FSQ.draw(mFinal, T.ldr);
    let last = T.ldr; if (o.focus && o.focus[1] > 0 && Q.ao) last = lens(cam, depth, o.focus); else if (T.far) for (const n of ['far', 'far2', 'ldr2']) { T[n].dispose(); delete T[n]; }
    mScreen.uniforms.tA.value = last.texture; mScreen.uniforms.uE.value.set(1 / W, 1 / H); mScreen.uniforms.uS.value = 1.2 * clamp((size.x / W - 1.15) / 0.5, 0, 1); FSQ.draw(mScreen, null); renderer.setRenderTarget(null);      // (what is drawn after this without a target of its own goes to the screen)
  }
  // the programs for a scene, asked for before it is first drawn (AHEAD); with those of the passes over the picture the first time
  let passes = null, nth = 1;
  function ahead(sc, cam) { if (!on) return { ready: () => true, take() { } }; targets(); if (!passes) passes = FSQ.ask([mAO, mBlur, mSSR, mSmear, mDown, mUp, mSky, mShaft, mFinal, mBack, mLens, mSoft, mScreen], T.ldr); const o = AHEAD.ask(sc, cam, T.main); return { ready: () => passes.ready() && o.ready(), take: () => { passes.take(); o.take(); } }; }
  // a small picture of something with nothing behind it, for a menu: a canvas with the background left clear
  let mSnap = null;
  function snapTo(sc, cam, A, B, g) {      // drawn into A, and from there brought down to screen colors in B
    if (!mSnap) mSnap = FSQ.mat(FILM + 'uniform sampler2D tA; void main() { vec4 c = texture2D( tA, vU ); float a = clamp( c.a, 0.0, 1.0 ); gl_FragColor = vec4( screen( max( c.rgb / max( a, 0.002 ), 0.0 ) ), a ); }', { tA: { value: null }, uCon: { value: 1 }, uSat: { value: 1 }, uStops: { value: 1 } });
    AHEAD.due(sc); const rt0 = renderer.getRenderTarget(), a0 = renderer.getClearAlpha(), c0 = renderer.getClearColor(new THREE.Color()), cut = GU.uCut.value, bg = sc.background;
    GU.uCut.value = A.samples ? 0.02 : 0.45; GU.uExpo.value = renderer.toneMappingExposure; sc.background = null; renderer.setClearColor(0x000000, 0); renderer.setRenderTarget(A); renderer.render(sc, cam);
    mSnap.uniforms.tA.value = A.texture; mSnap.uniforms.uCon.value = g.con; mSnap.uniforms.uSat.value = g.sat; mSnap.uniforms.uStops.value = g.stops || 1; FSQ.draw(mSnap, B);
    sc.background = bg; renderer.setClearColor(c0, a0); renderer.setRenderTarget(rt0); GU.uCut.value = cut;
  }
  function snapRT(w, h) {
    const ms = on && SAMPLES > 1, o = { type: on ? THREE.HalfFloatType : THREE.UnsignedByteType, format: THREE.RGBAFormat, generateMipmaps: false, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter, stencilBuffer: false, depthBuffer: true }, A = ms ? new THREE.WebGLMultisampleRenderTarget(w, h, o) : new THREE.WebGLRenderTarget(w, h, o); A.samples = ms ? SAMPLES : 0;
    if (on) { const d = A.depthTexture = new THREE.DepthTexture(w, h, THREE.UnsignedIntType); d.minFilter = d.magFilter = THREE.NearestFilter; A.addEventListener('dispose', () => d.dispose()); }      // (or its depth has 16 bits only, and thin layers of cloth show through one another)
    return [A, rt(w, h, { type: THREE.UnsignedByteType })];
  }
  function sheet(px, w, h) { const c = mkCanvas(w, h), x = c.getContext('2d'), im = x.createImageData(w, h); for (let y = 0; y < h; y++) im.data.set(px.subarray((h - 1 - y) * w * 4, (h - y) * w * 4), y * w * 4); x.putImageData(im, 0, 0); return c; }
  function snap(sc, cam, w, h, g = grade) { const [A, B] = snapRT(w, h), px = new Uint8Array(w * h * 4); snapTo(sc, cam, A, B, g); renderer.readRenderTargetPixels(B, 0, 0, w, h, px); A.dispose(); B.dispose(); return sheet(px, w, h); }
  // the same for a lot of them, one after the other, without the page ever waiting for the graphics card. take(...) draws one, got() gives it back once it has arrived (a canvas; null until then)
  function booth() {
    let S = null, sync = null, buf = null, px = null; const drop = () => { if (S) { S[0].dispose(); S[1].dispose(); S = null; } if (sync) { gl.deleteSync(sync); sync = null; } if (buf) { gl.deleteBuffer(buf); buf = null; } };
    return {
      busy: () => !!sync,
      take(sc, cam, w, h, g = grade) {
        if (!S || S[0].width !== w || S[0].height !== h) { drop(); S = snapRT(w, h); px = new Uint8Array(w * h * 4); buf = gl.createBuffer(); gl.bindBuffer(gl.PIXEL_PACK_BUFFER, buf); gl.bufferData(gl.PIXEL_PACK_BUFFER, px.length, gl.STREAM_READ); gl.bindBuffer(gl.PIXEL_PACK_BUFFER, null); }
        snapTo(sc, cam, S[0], S[1], g); const rt0 = renderer.getRenderTarget(); renderer.setRenderTarget(S[1]); gl.bindBuffer(gl.PIXEL_PACK_BUFFER, buf); gl.readPixels(0, 0, w, h, gl.RGBA, gl.UNSIGNED_BYTE, 0); gl.bindBuffer(gl.PIXEL_PACK_BUFFER, null); renderer.setRenderTarget(rt0); sync = gl.fenceSync(gl.SYNC_GPU_COMMANDS_COMPLETE, 0); gl.flush();
      },
      got() {
        if (!sync || gl.getSyncParameter(sync, gl.SYNC_STATUS) !== gl.SIGNALED) return null; gl.deleteSync(sync); sync = null;
        gl.bindBuffer(gl.PIXEL_PACK_BUFFER, buf); gl.getBufferSubData(gl.PIXEL_PACK_BUFFER, 0, px); gl.bindBuffer(gl.PIXEL_PACK_BUFFER, null); return sheet(px, S[0].width, S[0].height);
      },
      drop
    };
  }
  function set(level) {            // 4: everything; each step down leaves out what costs the most for what it shows
    Q.level = level = clamp(level, 0, 4); const L = [{ scale: 0.6, msaa: 0, ao: false, ssr: false, shafts: false }, { scale: 0.7, msaa: 0, ao: true, ssr: false, shafts: false }, { scale: 0.8, msaa: 2, ao: true, ssr: false, shafts: true }, { scale: 0.85, msaa: 4, ao: true, ssr: true, shafts: true }, { scale: 1, msaa: 4, ao: true, ssr: true, shafts: true }][level];
    Object.assign(Q, L); dirty = true;
  }
  set(Q.level); renderer.info.autoReset = false;
  if (on) renderer.toneMapping = THREE.CustomToneMapping;
  return { on, Q, grade, render, ahead, snap, booth, set, canvas, tune: o => { Object.assign(Q, o); dirty = true; }, state: () => ({ on, w: W, h: H, level: Q.level, msaa: Q.msaa }) };
})();

// -------------------------------------------------------------------------------------
// How much is drawn on this machine. STEPS goes from everything to very little: first the finishing touches go, then the picture gets coarser, and coarser than the dots of a plain screen (SHARP) only where it
// would be slow otherwise. Where to stand is found out behind the loading screen, by drawing the street a few times and timing it, and kept for the next visit. While the game is played it is watched: too slow, and
// it is one step less; but a step that made nothing faster is taken back, for then it is not the picture that holds things up. When it has gone well for a while it is one step more again.
//   PACE.choose()      the next of auto, best, fast -> its name (the home screen and the help have a button for it)
//   PACE.says()        what is being drawn, in words
// -------------------------------------------------------------------------------------
const PACE = (() => {
  const KEY = 'kirkland-drive-picture', gl = renderer.getContext(), px = new Uint8Array(4), GOAL = 0.020, SLOW = 0.040, full = pixelRatio;      // (s: what one picture may take, worked out and drawn; the two overlap in play. SLOW: from here on a coarse picture is better than a slow one)
  // [level of POST.set, dots of the picture for each dot of a plain screen, each way]
  const STEPS = [[4, 2], [3, 1.7], [3, 1.4], [2, 1.4], [2, 1.15], [2, 1], [1, 1], [1, 0.85], [0, 0.85], [0, 0.7], [0, 0.55]].map(([l, f]) => [l, Math.min(f, full)]).filter((q, i, L) => !i || q[0] !== L[i - 1][0] || q[1] !== L[i - 1][1]), LAST = STEPS.length - 1, SHARP = STEPS.findIndex(q => q[1] < 1) < 0 ? LAST : STEPS.findIndex(q => q[1] < 1) - 1;
  const NAMES = ['auto', 'best', 'fast'], fixed = { best: 0, fast: Math.min(SHARP + 1, LAST) };
  let at = 0, want = 'auto', wait = 1.5, limit = 0.025, good = 0, since = 99, fails = 0, rest = 0, blunt = 0, was = null, pace = 0, sum = 0, n = 0, best = 1e9, shade = 0; const T = [], calm = [], took = [];
  const name = (() => { try { const a = String(gl.getParameter(gl.RENDERER)), x = /webkit/i.test(a) && gl.getExtension('WEBGL_debug_renderer_info'); return x ? String(gl.getParameter(x.UNMASKED_RENDERER_WEBGL)) : a; } catch (e) { return ''; } })(), soft = /swiftshader|llvmpipe|software|basic render/i.test(name);      // (soft: the browser draws without the graphics card)
  function keep() { if (!window.TEST) try { localStorage.setItem(KEY, JSON.stringify({ name, full, at, want })); } catch (e) { } }
  function go(i) {
    at = clamp(i, 0, LAST); const [level, fine] = STEPS[at]; if (POST.on) { POST.set(level); POST.tune({ scale: fine / full }); } else { pixelRatio = Math.max(0.8, fine); renderer.setPixelRatio(pixelRatio); }      // (no WebGL 2: it draws straight to the page, and the page itself gets coarser)
  }
  function shades() {                    // the shadows of the last two steps are coarser as well
    if (!shade) shade = sunLight.shadow.mapSize.x; const s = at > LAST - 2 && LAST > 2 ? Math.min(1024, shade) : shade; if (sunLight.shadow.mapSize.x === s) return;
    for (const l of [sunLight, sunFar]) { l.shadow.mapSize.set(s, s); if (l.shadow.map) { l.shadow.map.dispose(); l.shadow.map = null; } l.shadow.needsUpdate = true; }
  }
  if (!window.TEST) {                    // where to begin: where it stood the last time, or a guess by the name of the graphics hardware
    let old = null; try { old = JSON.parse(localStorage.getItem(KEY) || 'null'); } catch (e) { } if (old && NAMES.includes(old.want)) want = old.want;
    if (!POST.on) POST.set(1); go(want !== 'auto' ? fixed[want] : old && old.name === name && old.full === full && old.at >= 0 && old.at <= LAST ? Math.round(old.at) : soft ? LAST : /mali|adreno|powervr|intel/i.test(name) ? Math.min(3, SHARP) : 0);
  }
  return {
    trial(draw) {                        // draws one picture and waits until it is finished, whatever the rate of the display; says whether there is more to find out
      shades(); if (want !== 'auto') return false; const a = performance.now(); draw(); gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, px); const t = (performance.now() - a) / 1000;
      if (n++ === 0) { sum = 0; return true; } sum += t; if (n % 2 === 0) return true; best = Math.min(best, sum / 2); sum = 0; if (n < 5 && best < GOAL * 3) return true;      // (the first at a step is not counted, it makes its room in memory; the others two by two, as the far shadows are only made for every other one)
      const q = took[at] = best, tried = was; n = 0; best = 1e9; was = null; const from = at; if (tried && q > tried.t * 0.95) { go(tried.at); keep(); return false; }      // (nothing gained by it: as below)
      if (q > (at >= SHARP ? SLOW : GOAL) && at < LAST) go(Math.min(at + (q > GOAL * 4 ? 4 : q > GOAL * 1.7 ? 2 : 1), at < SHARP && q < GOAL * 4 ? SHARP : LAST)); else if (at > 0 && took[at - 1] === undefined && q < GOAL * 0.8) go(at - 1);
      if (at !== from && took[at] === undefined) { if (at > from) was = { t: q, at: from }; return true; } keep(); return false;
    },
    idle(s) {                            // how fast pictures would come with nothing to draw: a browser that saves the battery asks for 30 a second, and leaving things out would gain nothing there
      if (calm.push(s) !== 24) return; calm.sort((a, b) => a - b); if (calm[12] > 0.028) limit = Math.min(0.06, calm[12] * 1.25);
    },
    frame(s) {                           // s: how long since the last picture
      shades(); if (wait > 0) { wait -= Math.min(s, 0.25); sum = 0; return; } T.push(s); sum += s; if (T.length < 60 && (sum < 1.5 || T.length < 10)) return;
      let t = 0; const m = Math.floor(T.length * 0.8); T.sort((a, b) => a - b); for (let i = 0; i < m; i++) t += T[i] / m; pace = t; since += sum; good += sum; rest -= sum; T.length = sum = 0; if (want !== 'auto') return;      // (the slowest are left out: a hitch while something new is made ready, or a pause with the page in the background)
      const tried = was; was = null; if (t <= limit) {
        if (t > Math.max(0.019, limit * 0.84)) good = 0; if (at > 0 && fails < 5 && good > 3 * Math.pow(3, fails)) { good = since = 0; wait = 1; go(at - 1); keep(); } return;
      }
      good = 0; if (tried && t > tried.t * 0.95) { rest = 30 * Math.pow(3, blunt++); wait = 1; go(tried.at); keep(); return; }      // (nothing gained: back to where it was, and leave it for a while)
      if (rest > 0 || at === LAST || at >= SHARP && t < SLOW) return; if (since < 25) fails++; since = 99; wait = 1; was = { t, at }; go(Math.min(at + (t > 0.05 ? 2 : 1), at < SHARP && t < SLOW ? SHARP : LAST)); keep();
    },
    choose() { want = NAMES[(NAMES.indexOf(want) + 1) % NAMES.length]; go(want === 'auto' ? Math.min(at, SHARP) : fixed[want]); good = fails = blunt = rest = 0; since = 99; was = null; wait = 1; keep(); return want; },
    get want() { return want; }, soft,
    says() { const p = POST.state(), g = soft ? 'without your graphics card' : (name.split(', ')[1] || name).replace(/^.*Renderer: |\((R|TM)\)/g, '').replace(/ (Direct3D|\(0x).*$/, '').trim(), w = POST.on ? p.w : Math.round(innerWidth * pixelRatio), h = POST.on ? p.h : Math.round(innerHeight * pixelRatio); return w + ' × ' + h + ', quality ' + (LAST - at + 1) + ' of ' + (LAST + 1) + (pace ? ', ' + Math.round(1 / pace) + ' fps' : '') + (g ? ', ' + g : ''); },
    state: () => ({ name, want, at, steps: STEPS, level: POST.on ? POST.Q.level : 0, ratio: pixelRatio, shadows: sunLight.shadow.mapSize.x, limit, fails, blunt, took: took.map(q => q && +(q * 1000).toFixed(1)) })
  };
})();
