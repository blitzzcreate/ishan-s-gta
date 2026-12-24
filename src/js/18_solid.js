// =====================================================================================
// One material for the solid things of a town: painted and bare metal, wood, concrete, stone, cloth, rubber, railings, panes. Each corner
// of a merged batch (PB, 10_core.js) says what it is made of (KIND), and the pattern is worked out from where on the thing a dot lies:
// grain along a plank, zinc on a lamp post, the weave of an awning with the sun coming through it.
// =====================================================================================
{
  const K = THREE.ShaderChunk;       // (cloth lets light through as leaves do, but in its own color)
  K.lights_fragment_begin = K.lights_fragment_begin.replace('#ifdef LEAF_LIGHT', '#ifndef THRU_TINT\n	#define THRU_TINT vec3( 1.25, 1.35, 0.55 )\n	#endif\n	#ifdef LEAF_LIGHT').replace('* material.diffuseColor * vec3( 1.25, 1.35, 0.55 )', '* material.diffuseColor * THRU_TINT');
}
// Edges cut out by how much of a dot they cover, not dot by dot: the target's four samples are filled to match, so that thin things stay thin and quiet
// far off. (The target's own alpha says how mirrorlike a surface is, 12_render.js: these leave it at 1, which is not at all.)
function coverMat(m) {
  m.defines = Object.assign({}, m.defines, { COVER: '' }); if (SAMPLES > 1 && !TEST.plain) { m.alphaToCoverage = true; m.alphaTest = 0.02; m.blending = THREE.CustomBlending; m.blendEquation = THREE.AddEquation; m.blendSrc = THREE.OneFactor; m.blendDst = THREE.ZeroFactor; m.blendSrcAlpha = THREE.OneFactor; m.blendDstAlpha = THREE.OneMinusSrcAlphaFactor; }
  else { m.alphaTest = 0.45; GU.uCut.value = 0.45; }
  return m;
}
// Wires and ropes (PB.wire). Further off they are made thicker and as much fainter, so that they neither break up nor shimmer (thinLine does the same for lines on the ground: 14_surfaces.js)
function wireMat() {
  const m = std({ vertexColors: true, roughness: 0.5, metalness: 1, ...OVER, depthWrite: true });
  m.onBeforeCompile = sh => {
    withGU(sh); sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nattribute vec4 mt; uniform vec3 uPx; varying vec2 vThin;').replace('#include <begin_vertex>', '#include <begin_vertex>\n { float r = mt.y * 0.001, q = uPx.z * max( - ( modelViewMatrix * vec4( position, 1.0 ) ).z, 0.0 ) / ( projectionMatrix[ 1 ][ 1 ] * uPx.y ); vThin = vec2( max( q / max( r, 1e-4 ), 1.0 ), mt.z / 255.0 ); transformed += normal * max( q - r, 0.0 ); }');
    sh.fragmentShader = sh.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec2 vThin;').replace('#include <color_fragment>', '#include <color_fragment>\n diffuseColor.a /= vThin.x;').replace('#include <metalnessmap_fragment>', '#include <metalnessmap_fragment>\n metalnessFactor *= vThin.y;');
  }; m.customProgramCacheKey = () => 'wire'; return m;
}
// An edge narrower than a dot (a rounded corner of a frame, 3 mm) is met by one or two of the dot's four samples, but worked out at the dot's middle, which lies beside it: the way it faces then comes out beyond both of its ends, turned
// away from the eye, and mirrors the whole sky: white sparks along every edge. CENTROID keeps it on the edge itself.
const CENTROID = renderer.capabilities.isWebGL2 ? 'centroid ' : '';
// rim (only on batches that have it, 41_fronts.js: the normal, and in its fourth number which way the face looks whose rounded edge this is): once a dot of the picture is wider than the edge, the edge takes the light like that face,
// or it would break up into dashes.
// lamps shine when it gets dark, and come on with all others (LIT, 10_core.js)
const LAMPS = { value: 0 }, LIGHTS = { value: 1.35 }, SPOTS = { value: new THREE.Vector3(0.54, 0.49, 0.42) }; NIGHT.hooks.push(t => { LAMPS.value = t.night >= 1 ? 3.6 : t.night > 0 ? 1.8 : 0; });
// lit (only on batches that have it, 38_mallfront.js): how much light a corner gets from the small lamps of a show window, which are too many and too near to be lamps of their own; SPOTS: their color
// o: std() options, and see: whether it has kinds in it that can be seen through (bars, glass, mesh); indoor: neither rain nor dirt nor years come near it
function solidMat(o = {}) {
  const q = Object.assign({}, o), see = q.see, age = q.indoor ? 0 : 1; delete q.see; delete q.indoor; const m = std(Object.assign({ vertexColors: true, side: THREE.DoubleSide }, q)); if (see) { coverMat(m).defines.SOFT = ''; const how = Object.assign({}, m), f = ms => { m.transparent = !ms; m.depthWrite = ms; m.alphaToCoverage = ms; m.blending = ms ? how.blending : THREE.NormalBlending; }; SOFT.push(f); f(m.alphaToCoverage && GU.uCut.value < 0.1); }      // (without samples to fill it is mixed with what is behind it, which is why nothing solid belongs in the same batch)
  const U = Object.assign({ uAge: { value: age }, uLampS: LAMPS, uLightS: LIGHTS, uSpotS: SPOTS, uLitS: LIT, tNoise: { value: TX.noise }, tConcM: { value: TX.concrete.map }, tConcN: { value: TX.concrete.nra } }, WALL.U);
  m.onBeforeCompile = sh => {
    withGU(sh); Object.assign(sh.uniforms, U); const V = 'varying vec3 vOP; ' + CENTROID + 'varying vec3 vON; varying vec4 vMt; varying float vLit;\n', turn = s => s.replace('varying vec3 vNormal;', CENTROID + 'varying vec3 vNormal;');
    sh.vertexShader = turn(sh.vertexShader).replace('#include <common>', '#include <common>\nattribute vec4 mt, rim; attribute float lit; uniform vec3 uPx;\n' + V).replace('#include <beginnormal_vertex>', '#include <beginnormal_vertex>\n if ( rim.w != 0.0 && dot( rim.xyz, rim.xyz ) > 0.5 ) { float q = max( - ( modelViewMatrix * vec4( position, 1.0 ) ).z, 0.0 ) / ( projectionMatrix[ 1 ][ 1 ] * uPx.y ); objectNormal = mix( objectNormal, vec3( sin( rim.w * PI ), 0.0, cos( rim.w * PI ) ), 0.9 * smoothstep( 0.0012, 0.0055, q ) ); }').replace('#include <begin_vertex>', '#include <begin_vertex>\n vOP = position; vON = normal; vMt = mt; vLit = lit;');
    sh.fragmentShader = '#define LEAF_LIGHT sThru\n#define THRU_TINT vec3( 1.0 )\n' + turn(sh.fragmentShader).replace('#include <common>', '#include <common>\n' + V + 'uniform sampler2D tNoise, tConcM, tConcN; uniform float uWet, uAge, uLampS, uLightS, uTime; uniform vec3 uSpotS; uniform vec4 uLitS; float sThru = 0.0, sRo = 0.5, sMe = 0.0; vec2 sB = vec2( 0.0 ), sU;\nfloat sbar( float x, float T, float a, float w ) { float h = max( w, 1e-4 ) * 0.5, p = x + h, q = x - h; return clamp( ( floor( p / T ) * a + min( mod( p, T ), a ) - floor( q / T ) * a - min( mod( q, T ), a ) ) / ( 2.0 * h ), 0.0, 1.0 ); }\n' + WALL.GLSL)
      .replace('#include <color_fragment>', `
#include <color_fragment>
{
 vec3 an = abs( vON ); float kd = floor( vMt.x + 0.5 ), kw = 0.0;
 if ( kd > 31.5 ) { kw = kd - 32.0; kd = kw < 3.5 ? 10.0 : kw > 18.5 ? ( kw < 20.5 ? 2.0 : 0.0 ) : kw < 4.5 || kw > 17.5 ? 3.0 : kw < 6.5 ? 0.0 : kw < 9.5 ? 4.0 : kw > 10.5 && kw < 14.5 ? 2.0 : kw > 16.5 ? 12.0 : 0.0; }                       // (a wall's surface: until the photographs are there, the nearest of the others)
 float, ax = vMt.w; sRo = vMt.y / 255.0; sMe = vMt.z / 255.0; vec3 c = diffuseColor.rgb; float cv = 1.0;
 sU = an.y > max( an.x, an.z ) ? vOP.xz : an.x > an.z ? vOP.zy : vOP.xy; vec4 na = texture2D( tNoise, sU * 0.17 + 0.3 ), nb = texture2D( tNoise, sU * 1.3 ); float w = length( fwidth( vOP ) ) * 0.5 + 1e-4;
 if ( kd < 0.5 ) { c *= 0.90 + 0.16 * na.r + 0.06 * nb.g; sRo = clamp( sRo + ( na.g - 0.5 ) * 0.30 * step( 0.15, sRo ), 0.04, 1.0 ); }
 else if ( kd < 1.5 ) { vec4 z = texture2D( tNoise, sU * 4.1 ); c *= 0.86 + 0.10 * z.b + 0.18 * na.r; sRo = clamp( sRo + ( z.b - 0.5 ) * 0.14, 0.1, 1.0 ); }                          // zinc
 else if ( kd < 2.5 ) {                                                                                                                                                             // wood
  float a = ( ax - 1.0 ) / 253.0 * PI; vec3 dir = ax < 0.5 ? vec3( 0.0, 1.0, 0.0 ) : vec3( sin( a ), 0.0, cos( a ) ); float al = dot( vOP, dir ), ac = dot( vOP, cross( normalize( vON ), dir ) );
  float g = texture2D( tNoise, vec2( al * 0.30, ac * 6.0 ) ).r, f = texture2D( tNoise, vec2( al * 0.8 + 0.5, ac * 24.0 ) ).g; c *= 0.50 + 0.62 * g + 0.38 * f; sRo = clamp( sRo + ( g - 0.5 ) * 0.3, 0.2, 1.0 ); }
 else if ( kd < 3.5 ) { vec4 a = texture2D( tConcM, sU / 3.1 ); c *= 0.62 + 0.75 * a.r; sB = ( texture2D( tConcN, sU / 3.1 ).xy * 2.0 - 1.0 ) * 0.8; }                                     // concrete
 else if ( kd < 4.5 ) { float g = texture2D( tNoise, sU * 5.0 ).b, f = texture2D( tNoise, sU * 13.0 ).a; c *= 0.62 + 0.42 * g + 0.34 * f; }                                            // stone
 else if ( kd < 5.5 ) { vec2 t = sin( sU * 1400.0 ); float k = clamp( 0.0012 / w, 0.0, 1.0 ); c *= ( 0.92 + 0.14 * na.r ) * ( 1.0 + 0.10 * k * t.x * t.y ); sThru = 0.55; }                 // cloth
 else if ( kd < 6.5 ) c *= 0.85 + 0.25 * na.g;                                                                                                                                      // rubber
 else if ( kd < 7.5 || kd > 10.5 && kd < 11.5 ) {                                                                                                                                    // bars of a railing; wire mesh
  vec3 T = normalize( cross( vec3( 0.0, 1.0, 0.0 ), vON ) ); float s = dot( vOP, T ); if ( kd < 7.5 ) cv = sbar( s - 0.046, 0.11, 0.018, fwidth( s ) * 1.3 );      // (sbar: exactly how much of a dot the bars cover, however many of them fall into it)
  else { vec2 u = vec2( s + vOP.y, s - vOP.y ), fu = fwidth( u ) * mix( 1.2, 2.0, smoothstep( 0.012, 0.035, fwidth( s ) ) ); cv = 1.0 - ( 1.0 - sbar( u.x - 0.04, 0.085, 0.0055, fu.x ) ) * ( 1.0 - sbar( u.y - 0.04, 0.085, 0.0055, fu.y ) ); }
  #ifdef COVER
  if ( uCut < 0.1 && cv < 0.95 ) cv = clamp( cv + ( fract( 52.9829189 * fract( dot( gl_FragCoord.xy, vec2( 0.06711056, 0.00583715 ) ) ) ) - 0.5 ) * 0.24, 0.0, 1.0 );      // (four samples can only show quarters: what lies between is spread over neighbouring dots)
  #endif
 }
 else if ( kd < 8.5 ) { c = c * 0.10 + 0.05; sMe = 1.0; cv = 0.46; }                                                                                                                       // a pane
 else if ( kd > 22.5 ) {
  if ( kd < 23.5 ) totalEmissiveRadiance += c * vec3( 1.0, 0.79, 0.48 ) * uLampS * smoothstep( 0.0, 18.0, uLitS.z - distance( vec2( - vOP.x, vOP.z ), uLitS.xy ) );                                          // a lamp
  else if ( kd < 24.5 ) { vec2 u = sU * 0.42 + na.rg * 0.55; float v = texture2D( tNoise, u ).r, f = texture2D( tNoise, u * 3.1 + 0.4 ).g; c *= 0.93 + 0.10 * na.b; c = mix( c, dot( c, vec3( 0.333 ) ) < 0.06 ? vec3( 0.42, 0.40, 0.36 ) : c * vec3( 0.52, 0.53, 0.55 ), 0.75 * smoothstep( 0.05, 0.0, abs( v - 0.5 ) ) * smoothstep( 0.25, 0.7, na.a ) + 0.30 * smoothstep( 0.035, 0.0, abs( f - 0.5 ) ) ); }          // marble
  else if ( kd < 25.5 ) { float g = texture2D( tNoise, sU * 3.7 ).g, h = texture2D( tNoise, sU * 6.1 + 0.31 ).b, k = clamp( 0.012 / w, 0.0, 1.0 ); c *= mix( 1.0, 0.92 + 0.34 * smoothstep( 0.60, 0.66, g ) - 0.42 * smoothstep( 0.62, 0.68, h ), k ); }                        // terrazzo
  else if ( kd < 26.5 ) totalEmissiveRadiance += c * uLightS;                                                                                                                                      // a sheet with light behind it
  else if ( kd < 27.5 ) { vec4 z = texture2D( tNoise, sU * 2.6 ); c *= 0.35 + 1.1 * z.g * ( 0.5 + z.b ); sB = ( z.rg - 0.5 ) * 1.6; }                                                              // leaves on a wall
  else { float t = uTime * 0.22; vec3 a = 0.5 + 0.5 * sin( vec3( 0.0, 1.7, 3.1 ) + t + vOP.y * 0.9 + 0.8 * sin( vOP.x * 0.6 - t * 0.7 ) + vOP.z * 0.5 ); totalEmissiveRadiance += c * ( 0.35 + 0.9 * a ) * uLightS; c *= 0.05; }      // a screen
 }
 else if ( kd > 20.5 ) { c *= 0.85; cv = 0.30 + 0.45 * texture2D( tNoise, sU * vec2( 9.0, 2.2 ) ).g; sThru = 0.8; }                                                                         // water in the air
 else if ( kd < 9.5 || kd > 11.5 ) {                                                                                                                                                 // sheet metal: standing seams 0.42 m apart, or narrow ribs
  float a = ( ax - 1.0 ) / 253.0 * PI, s = an.y > 0.96 || ax > 0.5 ? dot( vOP, ax < 0.5 ? vec3( 1.0, 0.0, 0.0 ) : vec3( sin( a ), 0.0, cos( a ) ) ) : dot( vOP, normalize( cross( vec3( 0.0, 1.0, 0.0 ), vON ) ) ), p = kd < 9.5 ? 0.42 : 0.13, f = fract( s / p ) - 0.5, k = clamp( p * 0.12 / w, 0.0, 1.0 );
  c *= ( 0.90 + 0.18 * na.r ) * ( kd < 9.5 ? 1.0 - 0.42 * k * smoothstep( 0.10, 0.03, abs( f + 0.06 ) ) + 0.25 * k * smoothstep( 0.05, 0.0, abs( f - 0.03 ) ) : 1.0 + 0.30 * k * sin( f * 6.2831853 ) ); }
 else { vec2 u = sU / vec2( 0.203, 0.0677 ); float row = floor( u.y ); u.x += mod( row, 2.0 ) * 0.5; vec2 e = min( fract( u ), 1.0 - fract( u ) ) * vec2( 0.203, 0.0677 ); float k = clamp( 0.012 / w, 0.0, 1.0 ), g = fract( sin( dot( floor( u ), vec2( 12.9898, 78.233 ) ) ) * 43758.5 ); c *= mix( 0.9, mix( 1.35, 0.72 + 0.42 * g, smoothstep( 0.002, 0.007, min( e.x, e.y ) ) ), k ) * ( 0.8 + 0.4 * nb.r ); }      // brick
 #if __VERSION__ >= 300
 if ( kw > 0.5 ) {
  vec3 tw = an.y > 0.94 ? vec3( 1.0, 0.0, 0.0 ) : normalize( cross( vec3( 0.0, 1.0, 0.0 ), vON ) ); vec2 mw = an.y > 0.94 ? vOP.xz : vec2( dot( vOP, tw ), vOP.y ), mx = dFdx( mw ), my = dFdy( mw );
  if ( uSkinK > 0.0 ) { vec3 c1, n1; float r1_, m1_; skinAt( kw, mw, mx, my, max( length( mx ), length( my ) ) * 0.5 + 1e-4, diffuseColor.rgb, seedOf( diffuseColor.rgb ), c1, n1, r1_, m1_ ); c1 = mix( c1, wearAt( c1, mw, mx, my, an.y > 0.94 ? 9.0 : vOP.y, ax > 0.5 && an.y < 0.5 ? max( ( ax - 1.0 ) * 0.02 - vOP.y, 0.0 ) : 9.0, 0.7 ), uAge ); c = mix( c, c1, uSkinK ); sRo = mix( sRo, r1_, uSkinK ); sMe = mix( sMe, m1_, uSkinK ); sU = mw; sB = n1.xy * uSkinK; }
  else sU = mw;
 }
 #endif
 if ( kw < 0.5 && ( kd < 7.5 || kd > 8.5 ) ) c *= 1.0 - 0.28 * uAge * smoothstep( 0.24, 0.32, vMt.y / 255.0 ) * exp( - max( vOP.y, 0.0 ) * 3.2 ) * ( 0.4 + 0.9 * nb.r );                                                                                 // dust and splashes near the ground
 if ( vON.y > 0.7 && kd < 6.5 ) { float dm = uAge * uWet * ( 0.4 + 0.8 * na.g ); sRo = mix( sRo, min( sRo, 0.25 ), dm * 0.7 ); c *= 1.0 - 0.18 * dm; }                                                  // what lies flat is wet
 diffuseColor.rgb = c; diffuseColor.a *= cv; totalEmissiveRadiance += c * uSpotS * vLit * ( 1.0 - 0.6 * sMe );
}`)
      .replace('#include <roughnessmap_fragment>', 'float roughnessFactor = sRo;').replace('#include <metalnessmap_fragment>', 'float metalnessFactor = sMe;')
      .replace('#include <normal_fragment_maps>', ' if ( dot( sB, sB ) > 1e-6 ) { vec3 qa = dFdx( - vViewPosition ), qb = dFdy( - vViewPosition ); vec2 sa = dFdx( sU ), sb = dFdy( sU ); vec3 T = qa * sb.y - qb * sa.y, B = qb * sa.x - qa * sb.x; float tl = length( T ), bl = length( B ); if ( tl > 1e-12 && bl > 1e-12 ) normal = normalize( normal + T * ( sB.x / tl ) + B * ( sB.y / bl ) ); }');
  };
  m.customProgramCacheKey = () => 'solid' + (see ? '+see' : '') + (o.emissive !== undefined ? '+em' : ''); return m;
}
