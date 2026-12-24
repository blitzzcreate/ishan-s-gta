// =====================================================================================
// The inside of a train of the 2 Line, for the ride between Downtown Redmond and Bellevue Downtown (88_ride.js): seen from a window seat on the right, an arm's length
// from the glass. The player sits in the half of the car whose cab is behind them; ahead come a door, the joint in the middle and the other half, which is the same thing turned round.
//   CABIN.make()            built the first time, behind the loading screen
//   CABIN.G                 the car. Its own meters: +z the way it runs, +x to the right of that, y 0 the floor (0.42 above the rail). It is put into a town's `world` as a car's group is: position, rotation.y = heading (radians)
//   CABIN.eye               the seat: where the eyes are, which way they look to begin with (radians: 0 the way it runs, + to the right) and how far they can look round. CABIN.see(cam, yaw, pitch) puts a camera there
//   CABIN.dress({ to, seed }), CABIN.doors(k, side), CABIN.update(dt, { v, a, lean, dark, bend, lamp })
// Outdoors the light of the whole sky falls on everything; in here it comes in through the windows. So the materials have light of their own (LIGHT): two long bands of sky and ground, one along
// each side, and two rows of lamps in the ceiling, reckoned out for every dot, and the sun only where it finds a pane to come through.
// =====================================================================================
const CABIN = (() => {
  const G = new THREE.Group(), JOINT = 7.21, SIT = 5; G.rotation.order = 'YXZ'; let made = null;      // (SIT: the layer of what is mirrored in the window)
  const eye = { x: 0.80, y: 1.53, z: 0.50, yaw: 50 * D2R, pitch: -4 * D2R, look: [-100 * D2R, 165 * D2R, -30 * D2R, 48 * D2R], fov: 58 };
  const X = y => 1.235 - Math.max(0, y - 0.95) * 0.03, GX = y => 1.285 - (y - 1.10) * 0.0269;      // the lining of the wall, and the glass, both leaning in a little toward the top
  const WINS = [[-4.42, -2.88, -4.30, -3.02], [-1.36, 0.20, -1.26, 0.13], [0.20, 1.82, 0.27, 1.75], [1.82, 2.60, 1.89, 2.52], [4.12, 5.06, 4.22, 4.99], [5.06, 6.20, 5.13, 5.92]], DOORS = [3.36, -2.12], Y0 = 1.10, Y1 = 2.20;      // windows: from where to where the wall is theirs, and the opening
  const cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]], unit = a => { const l = Math.hypot(a[0], a[1], a[2]) || 1; return [a[0] / l, a[1] / l, a[2] / l]; };

  // ----------------------------------------------------------------------------- light
  const U = {
    uCabK: { value: new THREE.Vector4(1, 2, 2.2, 0) },      // how much of the daylight gets in (0: in a tunnel); how bright the lamps in the ceiling are; how much more is made of the daylight than there would be of it
    uCabP: { value: new THREE.Vector4(0, 7, 0, 0) }        // lamps that go past outside, in a tunnel: where along the car the nearest is, how far apart they are, how bright
  };
  const MOVES = `
attribute vec4 mv; uniform vec4 uCabH, uCabS;      // uCabH: doors open on the right, on the left; how far the car is bent at the joint; 1: this is the half the player sits in. uCabS: how far straps hang out of true, along the car and across it, how much they tremble, the time
vec3 cabMove( vec3 p ) {
 if ( mv.x < 0.5 ) return p;
 if ( mv.x < 1.5 ) { float k = mv.y > 0.0 ? uCabH.x : uCabH.y; p.x += mv.y * 0.075 * smoothstep( 0.0, 0.14, k ); p.z += mv.z * 0.63 * clamp( ( k - 0.07 ) / 0.93, 0.0, 1.0 ); }                 // a leaf of a door: out, then aside
 else if ( mv.x < 2.5 ) { float h = mv.y - p.y; vec2 a = uCabS.xy * ( 0.85 + 0.3 * fract( mv.z * 7.3 ) ) + uCabS.z * vec2( sin( uCabS.w * 5.1 + mv.z * 40.0 ), cos( uCabS.w * 4.3 + mv.z * 57.0 ) ); p.z += h * a.x; p.x += h * a.y; p.y += h * 0.5 * dot( a, a ); }      // a strap
 else if ( mv.x < 3.5 ) { float a = uCabH.z * mv.y, c = cos( a ), s = sin( a ); vec2 q = vec2( p.x, p.z - 7.21 ); p.xz = vec2( q.x * c + q.y * s, q.y * c - q.x * s + 7.21 ); }                       // the bellows
 else if ( uCabH.w < 0.5 ) p = vec3( 0.0, - 0.4, 7.21 );                                                                                                                                              // what is there only once
 return p;
}
`, SKIES = `
uniform sampler2D uSkyLo; varying vec3 vCP, vSkR, vSkL;
void cabSkies() { vec3 x = normalize( ( modelMatrix * vec4( 1.0, 0.0, 0.0, 0.0 ) ).xyz ); vSkR = texture2D( uSkyLo, vec2( atan( x.x, x.z ) * 0.15915494 + 0.5, 0.24 ) ).rgb; vSkL = texture2D( uSkyLo, vec2( atan( - x.x, - x.z ) * 0.15915494 + 0.5, 0.24 ) ).rgb; }
`, LIGHT = `
uniform vec4 uCabK, uCabP, uCabH; varying vec3 vCP, vSkR, vSkL; const vec3 CABLAMP = vec3( 1.0, 0.955, 0.875 );
float cBand( vec2 p, vec3 n, vec2 a, vec2 b ) {       // what a long strip from a to b (seen end on) sheds on a surface at p that faces n
 vec2 u = normalize( a - p ), v = normalize( b - p ), d = v - u, D = vec2( d.y, - d.x ); if ( dot( D, u + v ) < 0.0 ) D = - D;
 float e = dot( n.xy, D ) * 1.5708, l = dot( d, d ); return 0.5 * ( e + sqrt( e * e + 0.05 * l ) ) + abs( n.z ) * 0.5 * sqrt( l );
}
float cabHole( vec2 q, float s, float k ) {           // whether there is a pane at q (along the car, height). s: how softly it ends; k: how far the door is open
 float z = q.x, o = min( abs( z - 3.36 ), abs( z + 2.12 ) ), d;
 if ( o < 0.76 ) { vec2 g = abs( vec2( o - 0.35 - 0.63 * k, q.y - 1.215 ) ) - vec2( 0.225, 0.815 ) + 0.06; d = length( max( g, 0.0 ) ) + min( max( g.x, g.y ), 0.0 ) - 0.06; if ( k > 0.02 ) d = min( d, max( o - 0.63 * k, max( q.y - 2.08, 0.02 - q.y ) ) ); }
 else {
  vec2 w = z < -2.5 ? vec2( -3.66, 0.60 ) : z < 0.2 ? vec2( -0.565, 0.655 ) : z < 1.82 ? vec2( 1.01, 0.70 ) : z < 3.0 ? vec2( 2.205, 0.275 ) : z < 5.06 ? vec2( 4.605, 0.345 ) : vec2( 5.525, 0.355 );
  vec2 g = abs( vec2( z - w.x, q.y - 1.65 ) ) - vec2( w.y, 0.51 ) + 0.07; d = length( max( g, 0.0 ) ) + min( max( g.x, g.y ), 0.0 ) - 0.07; d = max( d, 0.020 - abs( q.y - 1.905 ) );
 }
 return smoothstep( s, - s, d );
}
float cabSun( vec3 p, vec3 s ) {                      // whether the sun gets to p through one of them
 float g = s.x > 0.0 ? 1.0 : - 1.0, t = ( 1.262 * g - p.x ) / ( abs( s.x ) < 1e-3 ? 1e-3 * g : s.x ); if ( t < 0.0 ) return uCabK.x; vec3 h = p + s * t;
 return h.y < 0.0 || h.y > 2.4 ? 0.0 : cabHole( h.zy, 0.004 + 0.007 * t, g > 0.0 ? uCabH.x : uCabH.y ) * 0.80 * uCabK.x;
}
vec3 cabE( vec3 p, vec3 n ) {                         // the light that falls on a surface
 float dr = max( smoothstep( 1.15, 0.55, abs( p.z - 3.36 ) ), smoothstep( 1.15, 0.55, abs( p.z + 2.12 ) ) ), lo = mix( 1.12, 0.42, dr ), q1 = 5.96 - p.z, q2 = p.z + 4.40;
 float w = 0.5 * ( q1 / sqrt( q1 * q1 + 1.4 ) + q2 / sqrt( q2 * q2 + 1.4 ) ) * 0.70 * mix( mix( 0.30, 1.0, smoothstep( 0.10, 1.15, p.y ) ), 1.0, dr ), yr = clamp( p.y + 0.20 * ( 1.30 - p.x ), lo, 2.20 ), yl = clamp( p.y + 0.20 * ( 1.30 + p.x ), lo, 2.20 );
 vec3 e = vSkR * ( cBand( p.xy, n, vec2( 1.30, yr ), vec2( 1.30, 2.20 ) ) + 0.30 * cBand( p.xy, n, vec2( 1.30, lo ), vec2( 1.30, yr ) ) ) + vSkL * ( cBand( p.xy, n, vec2( - 1.30, yl ), vec2( - 1.30, 2.20 ) ) + 0.30 * cBand( p.xy, n, vec2( - 1.30, lo ), vec2( - 1.30, yl ) ) );
 float up = smoothstep( 0.0, 1.2, p.y ); e = ( e * w + ( vSkR + vSkL ) * 0.105 * mix( 0.5, 1.0, up ) ) * uCabK.x * uCabK.z; e = mix( e, vec3( dot( e, vec3( 0.30, 0.55, 0.15 ) ) ), 0.45 );      // (white walls and gray floors take the blue out of it)
 e += CABLAMP * uCabK.y * ( ( cBand( p.xy, n, vec2( 0.50, 2.592 ), vec2( 0.64, 2.592 ) ) + cBand( p.xy, n, vec2( - 0.64, 2.592 ), vec2( - 0.50, 2.592 ) ) ) * mix( 0.45, 1.0, up ) + 0.052 * mix( 0.6, 1.0, up ) );
 if ( uCabP.z > 0.0 ) { float dz = mod( p.z - uCabP.x + uCabP.y * 0.5, uCabP.y ) - uCabP.y * 0.5; for ( int i = 0; i < 2; i ++ ) { vec3 l = vec3( ( i == 0 ? 2.3 : - 2.3 ) - p.x, 2.1 - p.y, - dz ); float q = dot( l, l ) + 0.2; e += vec3( 1.0, 0.80, 0.55 ) * uCabP.z * max( dot( n, l ) / sqrt( q ) * 0.8 + 0.2, 0.0 ) / q * mix( 0.25, 1.0, up ); } }
 return e;
}
vec3 cabR( vec3 p, vec3 r, float ro, vec3 amb ) {     // what is mirrored: walls, windows, ceiling, lamps. ro: how blurred; amb: about how bright a wall is
 float s = 0.012 + ro * ro * 0.75, g = r.x > 0.0 ? 1.0 : - 1.0, tx = max( ( 1.25 * g - p.x ) / ( abs( r.x ) < 1e-3 ? 1e-3 * g : r.x ), 0.0 ), ty = max( r.y > 0.0 ? ( 2.592 - p.y ) / max( r.y, 1e-3 ) : - p.y / min( r.y, - 1e-3 ), 0.0 );
 vec3 a = p + r * min( tx, 9.0 ), b = p + r * min( ty, 9.0 ); float sa = s * ( 0.3 + min( tx, 4.0 ) ), sb = s * ( 0.4 + min( ty, 4.0 ) );
 vec3 wl = mix( amb, ( g > 0.0 ? vSkR : vSkL ) * mix( 0.30, 1.0, smoothstep( - 0.10, 0.22, r.y ) ) * uCabK.x, cabHole( a.zy, sa, 0.0 ) ), cl = r.y > 0.0 ? mix( amb * 1.1, CABLAMP * uCabK.y, smoothstep( sb, - sb, abs( abs( b.x ) - 0.57 ) - 0.07 ) * 0.07 / ( 0.07 + sb * 0.8 ) ) : amb * 0.3;
 return mix( cl, wl, smoothstep( - 0.2 - s, 0.2 + s, ty - tx ) );
}
`, V0 = { value: new THREE.Vector4(0, 0, 0, 0) };
  // gives a material the light in here instead of the light outdoors. H: what one half of the car has for itself; moves: whether it has parts that move; more: something to do to its color
  function inside(m, H, moves, more = '', at = 'position') {
    const was = Object.prototype.hasOwnProperty.call(m, 'onBeforeCompile') ? m.onBeforeCompile : withGU, key = Object.prototype.hasOwnProperty.call(m, 'customProgramCacheKey') ? m.customProgramCacheKey() : 'std'; m.fog = false;
    m.onBeforeCompile = sh => {
      was(sh); Object.assign(sh.uniforms, U, H, { uWet: { value: 0 }, uHeadP: V0, uSpotP: V0, uLampK: V0, uSkyLo: GU.uSkyLo });
      sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\n#ifdef CAB_AT\nuniform mat4 uCabM;\n#endif\n' + (moves ? MOVES : '') + SKIES).replace('#include <project_vertex>', '#include <project_vertex>\n#ifdef USE_INSTANCING\n vCP = ( instanceMatrix * vec4( transformed, 1.0 ) ).xyz;\n#elif defined( CAB_AT )\n vCP = ( uCabM * vec4( transformed, 1.0 ) ).xyz;\n#else\n vCP = transformed;\n#endif\n cabSkies();');
      if (moves) sh.vertexShader = sh.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\n transformed = cabMove( transformed );');
      sh.fragmentShader = sh.fragmentShader.replace('#include <common>', '#include <common>\n#define SUN_K\nfloat gSunK = 1.0; uniform mat3 normalMatrix;\n' + LIGHT)
        .replace('#include <lights_physical_fragment>', '#include <lights_physical_fragment>\n vec3 cN = normalize( normal * normalMatrix ), cP = vCP;' + (at === 'both' ? ' if ( cP.z > 7.21 ) { cP = vec3( - cP.x, cP.y, 14.42 - cP.z ); cN.xz = - cN.xz; }' : '') + ' { vec3 s = directionalLights[ 0 ].direction * normalMatrix;' + (at === 'both' ? ' if ( vCP.z > 7.21 ) s.xz = - s.xz;' : '') + ' gSunK = cabSun( cP, s ); }')
        .replace('#include <lights_fragment_maps>', ' irradiance = vec3( 0.0 ); iblIrradiance = cabE( cP, cN ); { vec3 v = normalize( vViewPosition ) * normalMatrix;' + (at === 'both' ? ' if ( vCP.z > 7.21 ) v.xz = - v.xz;' : '') + ' radiance = cabR( cP, reflect( - v, cN ), material.specularRoughness, iblIrradiance * 0.13 ); } skyOpen = 1.0;');
      if (more) sh.fragmentShader = sh.fragmentShader.replace('float roughnessFactor = sRo;', more + '\nfloat roughnessFactor = sRo;');
    };
    m.customProgramCacheKey = () => 'cabin ' + key + (moves ? ' m' : '') + (more ? ' +' : ''); return m;
  }
  // patterns only found in here, for cloth and rubber that carry a number: 1 the weave of the seats, 2 flecks in the floor, 3 grooves, 4 little holes
  const WEAVE = `
{ float kd = floor( vMt.x + 0.5 ), id = floor( vMt.z + 0.5 ); if ( id > 0.5 && kd > 4.5 && kd < 6.5 ) {
 sMe = 0.0; sThru = 0.0; vec3 c = diffuseColor.rgb; float w = length( fwidth( sU ) );
 if ( id < 1.5 ) { vec2 u = sU / 0.034, i = floor( u ), f = fract( u ) - 0.5; float h = fract( sin( dot( i, vec2( 12.9898, 78.233 ) ) ) * 43758.5453 ), fw = w / 0.034 + 0.02, k = clamp( 0.020 / w, 0.0, 1.0 ); if ( h < 0.5 ) f.x = - f.x;
  float a = length( f - 0.5 ), b = length( f + 0.5 ), l = max( smoothstep( 0.105 + fw, 0.105 - fw, abs( a - 0.5 ) ), smoothstep( 0.105 + fw, 0.105 - fw, abs( b - 0.5 ) ) ), in1 = smoothstep( 0.39 + fw, 0.39 - fw, min( a, b ) ), dot1 = step( 0.80, fract( h * 17.0 ) ) * smoothstep( 0.13 + fw, 0.13 - fw, length( f ) );
  vec3 d = mix( c, c * vec3( 1.9, 1.75, 1.6 ) + vec3( 0.012, 0.030, 0.034 ), l ); d = mix( d, c * 0.45, in1 ); d = mix( d, vec3( 0.62, 0.25, 0.035 ), dot1 ); c = mix( c * 1.18, d, k ); c *= 0.90 + 0.20 * texture2D( tNoise, sU * 21.0 ).a; }
 else if ( id < 2.5 ) { vec2 u = sU / 0.0125, i = floor( u ); vec4 h = fract( sin( vec4( dot( i, vec2( 127.1, 311.7 ) ), dot( i, vec2( 269.5, 183.3 ) ), dot( i, vec2( 419.2, 371.9 ) ), dot( i, vec2( 93.7, 57.1 ) ) ) ) * 43758.5453 ); float r = length( ( fract( u ) - 0.3 - 0.4 * h.xy ) * vec2( 1.0, 0.7 + h.w ) ), m = smoothstep( 0.24, 0.12, r ) * step( 0.42, h.z ) * clamp( 0.007 / w, 0.0, 1.0 ); c = mix( c, h.z > 0.86 ? vec3( 0.42, 0.46, 0.48 ) : h.z > 0.70 ? c * 2.6 : c * 0.35, m * 0.75 ); vec4 q = texture2D( tNoise, sU * 0.31 ); c *= 0.86 + 0.28 * q.r; sRo = 0.42 + 0.30 * q.g; }
 else if ( id < 3.5 ) { float s = abs( vON.y ) > 0.7 ? vOP.x : vOP.y, k = clamp( 0.004 / w, 0.0, 1.0 ); c *= 1.0 - 0.55 * k * smoothstep( 0.30, 0.12, abs( fract( s / 0.0085 ) - 0.5 ) ); sRo = 0.6; }
 else { vec2 f = fract( sU / 0.010 ) - 0.5; c = mix( c * 0.72, c * ( 1.0 - 0.9 * smoothstep( 0.30, 0.20, length( f ) ) ), clamp( 0.004 / w, 0.0, 1.0 ) ); sRo = 0.55; }
 diffuseColor.rgb = c; } }`;

  // ----------------------------------------------------------------------------- what is printed: the map of the line, advertisements, notices
  const PW = 2048, PH = 1024, px = (x, y, w, h) => [x / PW, 1 - (y + h) / PH, (x + w) / PW, 1 - y / PH];
  const STOPS = ['Downtown Redmond', 'Marymoor Village', 'Redmond Technology', 'Overlake Village', 'BelRed', 'Spring District', 'Wilburton', 'Bellevue Downtown', 'East Main', 'South Bellevue', 'Mercer Island', 'Judkins Park', 'Chinatown / Int’l District'];
  const CARD = { map: px(0, 0, 1536, 354), ads: [0, 1, 2, 3].map(i => px(i * 512, 360, 512, 220)), rules: px(1540, 4, 500, 346), first: px(0, 590, 384, 96), out: px(0, 692, 384, 84), lean: px(392, 590, 128, 128), chair: px(528, 590, 256, 256), bike: px(792, 590, 128, 128), num: px(928, 590, 160, 72), help: px(1096, 590, 170, 256), fire: px(1274, 590, 96, 128), cam: px(1378, 590, 128, 128), open: px(1514, 590, 128, 128), glass: px(1650, 590, 190, 70), way: px(0, 784, 384, 96), tag: px(928, 668, 160, 50), hold: px(392, 726, 128, 128), poster: px(1650, 670, 230, 330), panel: px(1890, 590, 150, 200), seat: px(0, 886, 368, 138) };
  function print() {
    const c = mkCanvas(PW, PH), g = c.getContext('2d'), F = (w, s) => { g.font = w + ' ' + s + 'px Overpass,system-ui,sans-serif'; }, T = (s, x, y, max) => g.fillText(s, x, y, max), box = (x, y, w, h, f, r = 0) => { g.fillStyle = f; g.beginPath(); if (r) { g.moveTo(x + r, y); g.arcTo(x + w, y, x + w, y + h, r); g.arcTo(x + w, y + h, x, y + h, r); g.arcTo(x, y + h, x, y, r); g.arcTo(x, y, x + w, y, r); } else g.rect(x, y, w, h); g.fill(); }, dot = (x, y, r, f) => { g.fillStyle = f; g.beginPath(); g.arc(x, y, r, 0, 7); g.fill(); }, line = (P, w, f) => { g.strokeStyle = f; g.lineWidth = w; g.lineCap = g.lineJoin = 'round'; g.beginPath(); P.forEach((p, i) => i ? g.lineTo(p[0], p[1]) : g.moveTo(p[0], p[1])); g.stroke(); };
    g.textBaseline = 'middle'; const BLUE = '#0a6ebd', GREEN = '#2f9b4a', INK = '#1b2733';
    // the map over the doors
    box(0, 0, 1536, 354, '#f7f8f6'); box(0, 0, 1536, 62, '#12344d'); dot(44, 31, 22, BLUE); g.fillStyle = '#fff'; F(800, 32); g.textAlign = 'center'; T('2', 44, 33); g.textAlign = 'left'; F(800, 32); T('2 Line', 80, 33); F(500, 25); T('Downtown Redmond – Bellevue – Seattle – Lynnwood City Center', 210, 34, 900); g.textAlign = 'right'; F(500, 21); T('Every 8 to 10 minutes most of the day', 1510, 34);
    { const x0 = 62, dx = 109.5, y = 206; line([[x0, y], [x0 + 12 * dx, y]], 17, BLUE); line([[x0 + 12 * dx - 4, y - 17], [x0 + 12 * dx + 200, y - 17]], 12, GREEN); line([[x0 + 12 * dx, y], [x0 + 12 * dx + 200, y]], 17, BLUE); g.fillStyle = INK;
      STOPS.forEach((s, i) => { const x = x0 + i * dx, big = i === 0 || i === 7 || i === 12; if (i === 12) box(x - 13, y - 33, 26, 48, INK, 13); dot(x, y, big ? 16 : 12, INK); dot(x, y, big ? 11 : 8, '#fff'); if (i === 12) dot(x, y - 17, 8, '#fff'); g.fillStyle = INK; F(big ? 800 : 600, big ? 23 : 21); g.textAlign = 'left'; g.save(); g.translate(x - 4, y - 28 - (i === 12 ? 16 : 0)); g.rotate(-0.60); T(s, 0, 0, i === 12 ? 168 : 230); g.restore(); if (i === 2 || i === 9 || i === 10 || i === 1) { box(x - 13, y + 32, 26, 26, '#1f64a8', 5); g.fillStyle = '#fff'; F(800, 20); g.textAlign = 'center'; T('P', x, y + 46); } });
      g.fillStyle = INK; g.textAlign = 'right'; F(600, 20); T('to Lynnwood', 1524, y + 36); T('City Center ▸', 1524, y + 60); box(40, 300, 26, 26, '#1f64a8', 5); g.fillStyle = '#fff'; g.textAlign = 'center'; F(800, 20); T('P', 53, 314); g.fillStyle = '#4c5a66'; g.textAlign = 'left'; F(500, 19); T('Park and ride', 76, 314); line([[214, 313], [252, 313]], 10, GREEN); g.fillStyle = '#4c5a66'; T('1 Line, change at Chinatown / Int’l District', 266, 314); T('Trains run from about 5 a.m. to midnight. Stops are announced before the doors open.', 690, 314, 640); }
    // four advertisers there are not
    const ad = (i, bg, f) => { g.save(); g.translate(i * 512, 360); g.beginPath(); g.rect(0, 0, 512, 220); g.clip(); box(0, 0, 512, 220, bg); f(); g.restore(); };
    ad(0, '#f2c53d', () => { for (let k = 0; k < 46; k++) { const x = (k * 97) % 512, y = (k * 61) % 220; line([[x, y], [x - 5, y + 17]], 3, 'rgba(24,60,86,0.28)'); } g.fillStyle = '#183c56'; g.beginPath(); g.arc(420, 118, 66, Math.PI, 0); g.fill(); for (let k = 0; k < 4; k++) { g.beginPath(); g.fillStyle = '#f2c53d'; g.arc(371 + k * 33, 118, 16.5, Math.PI, 0); g.fill(); } line([[420, 100], [420, 182], [412, 192], [402, 184]], 6, '#183c56'); g.fillStyle = '#183c56'; g.textAlign = 'left'; F(800, 40); T('It isn’t raining.', 24, 58); T('It’s Tuesday.', 24, 104); F(700, 24); T('PUDDLEJUMP', 24, 164); F(500, 18); T('Coats for people who live here', 24, 190); });
    ad(1, '#24463a', () => { for (let k = 0; k < 9; k++) box(300 + k * 22, 46 + (k * 37 % 40), 18, 134 - (k * 37 % 40), ['#d9694a', '#e8d9b5', '#6fa08f', '#c9a23a', '#f0ece0', '#8d4a5a'][k % 6], 2); box(286, 180, 226, 8, '#c9b58c'); g.fillStyle = '#f0ece0'; g.textAlign = 'left'; F(800, 38); T('Read past', 24, 62); T('your stop.', 24, 104); F(700, 21); T('OWL & OTTER BOOKS', 24, 164); F(500, 17); T('Open late, near the tracks', 24, 189); });
    ad(2, '#e9eef2', () => { dot(404, 110, 74, '#d9694a'); dot(404, 110, 58, '#f3e2c4'); for (let k = 0; k < 7; k++) { const a = k * 0.9; dot(404 + 34 * Math.cos(a), 110 + 34 * Math.sin(a), 9, k % 2 ? '#a63d2a' : '#5b8f4e'); } g.fillStyle = '#7b2f22'; g.textAlign = 'left'; F(800, 38); T('Dinner is', 24, 60); T('two stops away.', 24, 102); F(700, 23); T('KETTLE MOON PIZZA', 24, 162); F(500, 17); T('Show this ad, get a free look', 24, 188); });
    ad(3, '#1c2f57', () => { g.fillStyle = '#29457e'; g.beginPath(); g.moveTo(250, 220); g.lineTo(350, 78); g.lineTo(392, 130); g.lineTo(440, 60); g.lineTo(540, 220); g.fill(); g.fillStyle = '#dfe8f5'; g.beginPath(); g.moveTo(440, 60); g.lineTo(418, 92); g.lineTo(436, 86); g.lineTo(450, 98); g.lineTo(464, 92); g.fill(); g.fillStyle = '#fff'; g.textAlign = 'left'; F(800, 36); T('You looked up.', 24, 60); T('Good.', 24, 102); F(700, 21); T('BRAMBLEWICK EYE CARE', 24, 164); F(500, 17); T('We like mountains too', 24, 189); });
    // how to behave
    box(1540, 4, 500, 346, '#f4f5f3', 6); box(1540, 4, 500, 54, '#12344d', 6); g.fillStyle = '#fff'; g.textAlign = 'left'; F(800, 28); T('Riding together', 1562, 33); g.fillStyle = INK; F(600, 23); ['Let people off first', 'Give up a seat to someone who needs it', 'Headphones, please', 'Bags off the seats, bikes on the hooks', 'Hold on: the train may stop suddenly'].forEach((s, i) => { dot(1574, 96 + i * 50, 9, BLUE); g.fillStyle = INK; T(s, 1598, 97 + i * 50, 430); });
    const man = (x, y, k, f) => { dot(x, y - 25 * k, 7 * k, f); line([[x, y - 14 * k], [x + 1 * k, y + 5 * k], [x + 17 * k, y + 5 * k], [x + 22 * k, y + 22 * k]], 6.5 * k, f); line([[x + 1 * k, y - 6 * k], [x + 13 * k, y - 6 * k]], 5 * k, f); g.strokeStyle = f; g.lineWidth = 5 * k; g.beginPath(); g.arc(x + 1 * k, y + 11 * k, 17 * k, 0.35, 4.1); g.stroke(); };      // (someone in a wheelchair)
    box(0, 590, 384, 96, '#1f64a8', 8); man(44, 642, 1.35, '#fff'); g.fillStyle = '#fff'; F(800, 32); g.textAlign = 'left'; T('Priority seating', 96, 626); F(500, 20); T('for older riders and people with disabilities', 96, 658, 276);
    box(0, 692, 384, 84, '#b3261e', 6); g.fillStyle = '#fff'; F(800, 29); T('EMERGENCY EXIT', 18, 720); F(600, 19); T('Pull red handle · Push window out', 18, 752);
    g.fillStyle = '#f0c020'; g.beginPath(); g.moveTo(456, 594); g.lineTo(518, 706); g.lineTo(394, 706); g.fill(); line([[456, 606], [508, 700], [404, 700], [456, 606]], 5, '#141414'); dot(446, 646, 7, '#141414'); line([[446, 656], [452, 680], [444, 694]], 7, '#141414'); line([[448, 662], [470, 654]], 6, '#141414'); line([[474, 640], [474, 694]], 5, '#141414');
    box(528, 590, 256, 256, '#1f64a8', 14); man(642, 728, 4.0, '#fff');
    box(792, 590, 128, 128, '#1f64a8', 8); g.strokeStyle = '#fff'; g.lineWidth = 6; for (const x of [828, 884]) { g.beginPath(); g.arc(x, 670, 19, 0, 7); g.stroke(); } line([[828, 670], [846, 634], [876, 634], [856, 670], [828, 670]], 5, '#fff'); line([[884, 670], [872, 624], [882, 620]], 5, '#fff'); line([[840, 628], [852, 628]], 6, '#fff');
    g.fillStyle = '#2a3238'; g.textAlign = 'center'; F(800, 62); T('204 A', 1008, 628); F(700, 34); T('2 LINE', 1008, 694);
    box(1096, 590, 170, 256, '#d9dcda', 8); box(1096, 590, 170, 46, '#b3261e', 8); g.fillStyle = '#fff'; F(800, 25); T('HELP', 1181, 615); g.fillStyle = INK; F(600, 17); T('Press and talk', 1181, 656); T('to the operator', 1181, 677); for (let y = 0; y < 5; y++) for (let x = 0; x < 9; x++) dot(1137 + x * 11, 704 + y * 11, 2.6, '#20262b'); F(500, 13); T('Misuse is punished by law', 1181, 832);
    box(1274, 590, 96, 128, '#b3261e', 6); box(1312, 622, 24, 70, '#fff', 8); line([[1322, 622], [1322, 608], [1344, 608], [1350, 634]], 5, '#fff');
    dot(1442, 654, 62, '#f4f5f3'); box(1404, 634, 52, 38, INK, 6); g.fillStyle = INK; g.beginPath(); g.moveTo(1458, 648); g.lineTo(1482, 636); g.lineTo(1482, 670); g.lineTo(1458, 658); g.fill();
    dot(1578, 654, 60, '#1c8a4a'); line([[1552, 654], [1532, 654]], 8, '#fff'); line([[1604, 654], [1624, 654]], 8, '#fff'); line([[1542, 642], [1531, 654], [1542, 666]], 7, '#fff'); line([[1614, 642], [1625, 654], [1614, 666]], 7, '#fff'); line([[1570, 624], [1570, 684]], 6, '#fff'); line([[1586, 624], [1586, 684]], 6, '#fff');
    g.fillStyle = 'rgba(245,247,248,0.92)'; F(600, 19); T('TEMPERED', 1745, 612); F(500, 14); T('AS-2  DOT 517', 1745, 636); F(500, 12); T('M 88  70% LT', 1745, 653);
    box(0, 784, 384, 96, '#f0c020', 4); g.fillStyle = '#141414'; F(800, 31); T('KEEP DOORWAY CLEAR', 192, 833, 360);
    box(392, 726, 128, 128, '#f4f5f3', 8); line([[414, 748], [498, 748]], 6, INK); line([[456, 748], [456, 778]], 6, INK); g.strokeStyle = INK; g.lineWidth = 6; g.beginPath(); g.arc(456, 792, 14, 0, 7); g.stroke(); line([[456, 806], [452, 836]], 13, '#c98a5e'); F(700, 17); g.fillStyle = INK; T('HOLD ON', 456, 846);
    box(1650, 670, 230, 330, '#f1ede2', 4); box(1650, 670, 230, 150, '#7fa7a0', 4); g.fillStyle = '#3d6a5c'; g.beginPath(); g.moveTo(1650, 820); for (let i = 0; i <= 23; i++) g.lineTo(1650 + i * 10, 790 - 26 * Math.abs(Math.sin(i * 1.7)) - (i % 3) * 7); g.lineTo(1880, 820); g.fill(); dot(1826, 710, 17, '#f5e6b8'); g.fillStyle = INK; F(800, 27); T('Out by train', 1765, 852); F(500, 17); ['Walk the river trail from', 'Downtown Redmond or', 'Marymoor Village. No car,', 'no parking, no hurry.'].forEach((s, i) => T(s, 1765, 886 + i * 25, 210));
    box(1890, 590, 150, 200, '#3a4147', 6); for (let k = 0; k < 6; k++) { box(1904, 606 + k * 29, 74, 18, k % 3 ? '#59626a' : '#8c2a22', 3); dot(2008, 615 + k * 29, 7, k % 2 ? '#2c8f4c' : '#20252a'); }
    box(0, 886, 368, 138, '#f3f4f0'); box(0, 886, 368, 34, '#12344d'); dot(20, 903, 12, BLUE); g.fillStyle = '#fff'; g.textAlign = 'center'; F(800, 17); T('2', 20, 904); g.textAlign = 'left'; F(700, 18); T('Car 204 A', 42, 904); g.fillStyle = INK; F(800, 24); T('Left something behind?', 14, 944, 340); F(500, 18); g.fillStyle = '#3c4954'; T('Lost and found, Downtown Redmond', 14, 972, 340); T('Station, every day from 8 to 6', 14, 996, 340);
    return texFrom(c, { aniso: 8 });
  }
  // things that are printed or shine: [corners, normal, what of the sheet they show]
  const cards = () => ({ p: [], n: [], u: [], m: [], i: [] });
  function card(B, at, look, w, h, uv, up = [0, 1, 0], mv = [0, 0, 0, 0]) {      // read by someone who looks along `look`; the car is mirrored on its way into the scene, so that their right is up x look
    const d = unit(look), r = unit(cross(up, d)), t = cross(d, r), o = B.p.length / 3, q = (a, b) => [0, 1, 2].map(i => at[i] + r[i] * a * w / 2 + t[i] * b * h / 2); for (const [a, b] of [[-1, -1], [-1, 1], [1, 1], [1, -1]]) { B.p.push(...q(a, b)); B.n.push(-d[0], -d[1], -d[2]); B.u.push(a < 0 ? uv[0] : uv[2], b < 0 ? uv[1] : uv[3]); B.m.push(...mv); } B.i.push(o, o + 1, o + 2, o, o + 2, o + 3);
  }
  function cardGeo(B) { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(B.p, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(B.n, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(B.u, 2)); g.setAttribute('mv', new THREE.Float32BufferAttribute(B.m, 4)); g.setIndex(B.i); return g; }

  // ----------------------------------------------------------------------------- half a car, with everything in it that does not go home with somebody
  function half() {
    const S = new PB('paint'), pr = cards(), lit = cards(), gl = { p: [], n: [], a: [], m: [], k: [], i: [] }, moves = [], part = (v, f) => { const a = S.p.length / 3; f(); moves.push([a, S.p.length / 3, v]); }, once = f => part([4, 0, 0, 0], f), both = f => { f(1); f(-1); };
    const white = col(0xe2e3de), lining = col(0xcfd3d1), low = col(0x7f8b92), trim = col(0xa3a9ad), dark = col(0x23272b), blk = col(0x0c0d0f), rub = col(0x141517), steel = col(0xc4c8cb), yel = col(0xe6a812), shell = col(0x87929a), core = col(0x27404f), pad = col(0x14475a), ground = col(0x3a4046), grey = col(0x565c61), red = col(0xb3261e), lead = col(0xb4babb);
    const num = (kind, id, rough) => { S.as(kind, rough); S.mk = (S.mk & 0xffff | id << 16) >>> 0; return S; }, pl = (L, n, c) => { const q = normalOf(L[0], L[1], L[2]); S.flat(q[0] * n[0] + q[1] * n[1] + q[2] * n[2] < 0 ? [L[0], ...L.slice(1).reverse()] : L, n, c); };
    // a smooth skin over rows of points that faces the point `to` (or i -> a point); loop: each row closes on itself
    function skin(R, c, to, loop) {
      const n = R.length, m = R[0].length, D = (a, b) => [b[0] - a[0], b[1] - a[1], b[2] - a[2]], E = typeof to === 'function' ? to : () => to;
      S.net(R, R.map((L, i) => L.map((q, j) => { let v = cross(D(R[Math.max(0, i - 1)][j], R[Math.min(n - 1, i + 1)][j]), loop ? D(L[(j + m - 1) % m], L[(j + 1) % m]) : D(L[Math.max(0, j - 1)], L[Math.min(m - 1, j + 1)])); const e = D(q, E(i)); if (Math.hypot(v[0], v[1], v[2]) < 1e-10) v = e; v = unit(v); return v[0] * e[0] + v[1] * e[1] + v[2] * e[2] < 0 ? [-v[0], -v[1], -v[2]] : v; })), c, loop);
    }
    // a moulding along the car: L its cross section [[x, y], ...], facing the point (ix, iy)
    function run(L, z0, z1, c, ix = 0, iy = 1.5) {
      const N = []; for (let i = 0; i + 1 < L.length; i++) { const a = L[i], b = L[i + 1], x = b[1] - a[1], y = a[0] - b[0], l = (Math.hypot(x, y) || 1) * (x * (ix - a[0]) + y * (iy - a[1]) < 0 ? -1 : 1); N.push([x / l, y / l]); }
      const nor = (i, k) => { const s = N[i], o = N[i + k]; if (!o || o[0] * s[0] + o[1] * s[1] < 0.6) return [s[0], s[1], 0]; return unit([s[0] + o[0], s[1] + o[1], 0]); };
      for (let i = 0; i + 1 < L.length; i++) { const a = L[i], b = L[i + 1], p = nor(i, -1), q = nor(i, 1); S.net([[[a[0], a[1], z0], [a[0], a[1], z1]], [[b[0], b[1], z0], [b[0], b[1], z1]]], [[p, p], [q, q]], c); }
    }
    const rr = (a, b, c, d, r, k = 6, mid = 0) => { const L = [], C4 = [[b - r, d - r, 0], [a + r, d - r, 1], [a + r, c + r, 2], [b - r, c + r, 3]]; C4.forEach(([u, v, q], e) => { for (let i = 0; i <= k; i++) { const t = (q + i / k) * Math.PI / 2; L.push([u + r * Math.cos(t), v + r * Math.sin(t)]); } if (mid) { const o = C4[(e + 1) % 4], t = (q + 1) * Math.PI / 2, p = [u + r * Math.cos(t), v + r * Math.sin(t)], w = [o[0] + r * Math.cos(t), o[1] + r * Math.sin(t)]; for (let i = 1; i <= mid; i++) L.push([lerp(p[0], w[0], i / (mid + 1)), lerp(p[1], w[1], i / (mid + 1))]); } }); return L; };      // the outline of a rectangle with round corners
    // a piece of wall with a pane in it. sg: which side of the car; za..zb, ya..yb: the wall; z0..z1, y0..y1: the opening; A(y), B(y): how far out the wall and the glass are; f: -1 it faces the inside
    function pane(sg, za, zb, ya, yb, z0, z1, y0, y1, r, A, B, f, c, sealed = true) {
      const at = (z, y, t) => [sg * lerp(A(y), B(y), t), y, z], n = unit([f * sg, f * (A(ya) - A(yb)) / (yb - ya), 0]), Q = L => pl(L.map(q => at(q[0], q[1], 0)), n, c); if (z0 > za) Q([[za, ya], [z0, ya], [z0, yb], [za, yb]]); if (zb > z1) Q([[z1, ya], [zb, ya], [zb, yb], [z1, yb]]); if (y0 > ya) Q([[z0, ya], [z1, ya], [z1, y0], [z0, y0]]); if (yb > y1) Q([[z0, y1], [z1, y1], [z1, yb], [z0, yb]]);
      const O = rr(z0, z1, y0, y1, r); [[z1, y1], [z0, y1], [z0, y0], [z1, y0]].forEach((k, i) => Q([k, ...O.slice(i * 7, i * 7 + 7)]));
      const row = ([d, t]) => rr(z0 + d, z1 - d, y0 + d, y1 - d, Math.max(r - d, 0.01)).map(q => at(q[0], q[1], t)), mid = at((z0 + z1) / 2, (y0 + y1) / 2, 0); mid[0] += f * sg * 0.35; skin([[0, 0], [0.0025, 0.02], [0.007, 0.10], [0.010, 0.28], [0.013, 0.95]].map(row), c, mid, true);
      if (sealed) { S.as('rubber', 0.55); skin([[0.010, 0.70], [0.016, 0.58], [0.028, 0.60], [0.037, 0.80], [0.038, 1.0]].map(row), rub, mid, true); S.as('paint', 0.5); }
    }
    const glass = (L, n, k, mv, h) => { const o = gl.p.length / 3, m = (L[0].length > 3); for (const q of L) { gl.p.push(q[0], q[1], q[2]); gl.n.push(...n); gl.a.push(q[3], q[4], h[0], h[1]); gl.m.push(...mv); gl.k.push(k); } for (let i = 2; i < L.length; i++) gl.i.push(o, o + i - 1, o + i); };      // (q[3], q[4]: where in the pane, from its middle)
    const pipe = (P, r, c, seg = 8) => S.pipe(P, r, c, seg);
    const bend = (P, r = 0.05, k = 4) => { const L = [P[0]]; for (let i = 1; i + 1 < P.length; i++) { const a = P[i - 1], b = P[i], c = P[i + 1], u = unit([a[0] - b[0], a[1] - b[1], a[2] - b[2]]), v = unit([c[0] - b[0], c[1] - b[1], c[2] - b[2]]), p = b.map((q, j) => q + u[j] * r), q = b.map((w, j) => w + v[j] * r); for (let j = 0; j <= k; j++) { const t = j / k; L.push(b.map((w, e) => (1 - t) * (1 - t) * p[e] + 2 * t * (1 - t) * w + t * t * q[e])); } } L.push(P[P.length - 1]); return L; };      // a line of points with its corners rounded off

    // ---- walls: the lining with its windows, a sill under them, the lower wall, heating along the foot of it
    S.as('paint', 0.5); const LOW = 0.95, TOP = 2.235;
    both(sg => {
      for (const [za, zb, z0, z1] of WINS) {
        pane(sg, za, zb, LOW, TOP, z0, z1, Y0, Y1, 0.095, X, GX, -1, lining); { const zc = (z0 + z1) / 2, yc = (Y0 + Y1) / 2, hz = (z1 - z0) / 2, hy = (Y1 - Y0) / 2; glass([[z0, Y0], [z1, Y0], [z1, Y1], [z0, Y1]].map(([z, y]) => [sg * GX(y), y, z, z - zc, y - yc]), unit([-sg, -0.0269, 0]), 0, [0, 0, 0, 0], [hz, hy]); }
        // the bar across it, and over that the part that opens: a frame of its own, two catches and a stop
        const zc = (z0 + z1) / 2, L = z1 - z0 - 0.05; S.as('rubber', 0.55).rbox(sg * (GX(1.905) - 0.012), 1.905, zc, 0.030, 0.040, L, 0, rub, 0.008); S.as('pmetal', 0.4); S.rbox(sg * (GX(1.93) - 0.022), 1.9335, zc, 0.018, 0.017, L - 0.02, 0, dark, 0.004); S.rbox(sg * (GX(2.14) - 0.022), 2.1475, zc, 0.018, 0.017, L - 0.05, 0, dark, 0.004); for (const s of [-1, 1]) { S.rbox(sg * (GX(2.04) - 0.022), 2.040, zc + s * (L / 2 - 0.022), 0.018, 0.205, 0.017, 0, dark, 0.004, 0, sg * 0.027); S.as('pmetal', 0.35).rbox(sg * (GX(2.13) - 0.040), 2.128, zc + s * L * 0.30, 0.026, 0.030, 0.055, 0, dark, 0.006); S.as('paint', 0.4).rbox(sg * (GX(2.11) - 0.052), 2.106, zc + s * L * 0.30, 0.012, 0.030, 0.022, 0, red, 0.004); S.as('pmetal', 0.4); } S.as('paint', 0.5);
      }
      for (const [za, zb] of [[-4.42, -2.88], [-1.36, 2.60], [4.12, 6.20]]) {      // the sill runs on past the posts
        S.as('paint', 0.42); const W1 = X(1.0); run([[W1 + 0.002, 1.030], [W1 - 0.022, 1.036], [W1 - 0.040, 1.049], [W1 - 0.047, 1.068], [W1 - 0.044, 1.084], [W1 - 0.034, 1.094], [W1 - 0.016, 1.098], [W1 + 0.010, 1.099]].map(q => [sg * q[0], q[1]]), za, zb, lead, sg * 0.9, 1.35); for (const z of [za, zb]) pl([[W1 + 0.002, 1.030], [W1 - 0.030, 1.040], [W1 - 0.047, 1.068], [W1 - 0.034, 1.094], [W1 + 0.002, 1.099]].map(q => [sg * q[0], q[1], z]), [0, 0, z === za ? -1 : 1], lead);
        const flat = sg > 0 && za > 4, f0 = flat ? 0 : 0.20; S.as('paint', 0.46); run([[1.235, LOW + 0.03], [1.235, f0]].map(q => [sg * q[0], q[1]]), za, zb, low); S.as('pmetal', 0.4).box(sg * 1.232, LOW + 0.012, (za + zb) / 2, 0.012, 0.016, zb - za, 0, trim); S.as('pmetal', 0.45); run([[1.235, f0 + 0.235], [1.165, f0 + 0.215], [1.155, f0 + 0.200], [1.155, f0 + 0.03], [1.170, f0]].map(q => [sg * q[0], q[1]]), za, zb, trim, 0.6 * sg, f0 + 0.2); S.as('matte'); for (let k = 0; k < 4; k++) S.box(sg * 1.1545, f0 + 0.065 + k * 0.034, (za + zb) / 2, 0.004, 0.011, zb - za - 0.12, 0, blk);
      }
      S.as('paint', 0.5); for (const z of [0.20, 1.82, 5.06]) { S.as('matte').box(sg * (X(1.6) - 0.0008), 1.65, z, 0.003, 1.09, 0.004, 0, grey, 0, sg * 0.03); S.as('pmetal', 0.35); const h = X(1.74) - 0.004; pipe([[sg * h, 1.77, z + 0.03], [sg * (h - 0.030), 1.765, z + 0.03], [sg * (h - 0.044), 1.745, z + 0.03], [sg * (h - 0.040), 1.722, z + 0.03], [sg * (h - 0.050), 1.712, z + 0.03]], 0.0048, steel, 6); }      // a seam in the post, and a hook to hang a coat on
    });

    // ---- the ceiling: a slope with advertisements on each side, a row of lamps, slots the air comes out of, a flat middle with its hatches
    const Z0 = -4.42, Z1 = 6.20, ZM = (Z0 + Z1) / 2, ZL = Z1 - Z0; both(sg => {
      S.as('paint', 0.5); run([[X(TOP), TOP], [1.193, 2.262], [1.180, 2.288], [1.156, 2.310], [0.738, 2.578], [0.718, 2.588], [0.696, 2.592], [0.690, 2.612]].map(q => [sg * q[0], q[1]]), Z0, Z1, white); run([[0.448, 2.612], [0.442, 2.592], [0.425, 2.590], [0.398, 2.590], [0.396, 2.602]].map(q => [sg * q[0], q[1]]), Z0, Z1, white); run([[0.366, 2.602], [0.364, 2.592], [0.340, 2.594], [0, 2.606]].map(q => [sg * q[0], q[1]]), Z0, Z1, white);
      S.as('matte').box(sg * 0.57, 2.615, ZM, 0.25, 0.006, ZL, 0, grey); S.box(sg * 0.381, 2.606, ZM, 0.034, 0.006, ZL, 0, blk); S.as('pmetal', 0.4).box(sg * 0.381, 2.5985, ZM, 0.004, 0.010, ZL, 0, grey);
      for (const [u, k] of [[0.10, 1], [0.90, 1]]) { const x = lerp(1.156, 0.738, u), y = lerp(2.310, 2.578, u); S.as('pmetal', 0.35).rbox(sg * (x - 0.004), y - 0.006, ZM, 0.018, 0.010, ZL, 0, trim, 0.003, 0, sg * -0.57); }      // (the rails that hold the advertisements)
    });
    for (let z = Z0 + 0.72; z < Z1; z += 1.62) { S.as('matte').box(0, 2.602, z, 0.72, 0.004, 0.004, 0, grey); both(sg => { S.box(sg * 0.947, 2.4435, z, 0.50, 0.003, 0.004, 0, grey, 0, sg * -0.57); }); }
    const lamp = (sg, z0, z1) => { const zc = (z0 + z1) / 2, w = 0.14; for (const [dx, y, n, ww] of [[0, 2.5885, 0, w - 0.02]]) card(lit, [sg * 0.57, y, zc], [0, 1, 0], ww, z1 - z0, [0.004, 0.02, 0.012, 0.03], [0, 0, 1]); S.as('paint', 0.45); for (const s of [-1, 1]) S.rbox(sg * 0.57, 2.594, s < 0 ? z0 - 0.008 : z1 + 0.008, w, 0.020, 0.016, 0, white, 0.004); both(s => S.as('pmetal', 0.4).box(sg * (0.57 + s * (w / 2 - 0.004)), 2.592, zc, 0.008, 0.012, z1 - z0, 0, trim)); };
    both(sg => { for (let z = Z0 + 0.05; z < Z1 - 0.4; z += 1.77) lamp(sg, z + 0.02, Math.min(z + 1.75, Z1 - 0.05)); });
    for (const z of [0.88, -2.12, 4.9]) { S.as('pmetal', 0.4).turn(0, 2.604, z, [[0, -0.052], [0.026, -0.047], [0.044, -0.030], [0.052, -0.010], [0.060, -0.008], [0.062, 0]], dark, 16); S.as('gloss', 0.06).turn(0, 2.604, z, [[0, -0.054], [0.024, -0.049], [0.040, -0.032], [0.046, -0.014]], blk, 14); }      // cameras under their domes
    for (const z of [-0.70, 2.30, 3.36, -3.5, 5.6]) both(sg => { num('rubber', 4).turn(sg * 0.19, 2.6015, z, [[0, -0.003], [0.062, -0.003]], lead, 18); S.as('paint', 0.5).turn(sg * 0.19, 2.602, z, [[0.061, -0.004], [0.068, -0.004], [0.072, 0]], white, 18); });      // loudspeakers
    { const z = 0.10; S.as('matte'); for (const [dx, dz, w, d] of [[0, -0.36, 0.56, 0.004], [0, 0.36, 0.56, 0.004], [-0.28, 0, 0.004, 0.72], [0.28, 0, 0.004, 0.72]]) S.box(dx, 2.6005, z + dz, w, 0.003, d, 0, grey); S.as('pmetal', 0.3); both(s => { for (const q of [-0.3, 0.3]) S.turn(s * 0.25, 2.601, z + q, [[0, -0.004], [0.010, -0.004], [0.012, 0]], trim, 10); }); }      // a hatch

    // ---- floor: the aisle, seats up a step on each side, grooved yellow edges
    const step = (sg, z0, z1) => { num('rubber', 2, 0.55); pl([[sg * 0.36, 0.20, z0], [sg * 1.235, 0.20, z0], [sg * 1.235, 0.20, z1], [sg * 0.36, 0.20, z1]], [0, 1, 0], ground); S.as('paint', 0.5); pl([[sg * 0.362, 0, z0], [sg * 0.362, 0, z1], [sg * 0.362, 0.18, z1], [sg * 0.362, 0.18, z0]], [-sg, 0, 0], grey); for (const [z, n] of [[z0, -1], [z1, 1]]) pl([[sg * 0.362, 0, z], [sg * 1.235, 0, z], [sg * 1.235, 0.2, z], [sg * 0.362, 0.2, z]], [0, 0, n], grey); num('rubber', 3, 0.6); run([[0.362, 0.150], [0.354, 0.156], [0.352, 0.192], [0.358, 0.2025], [0.402, 0.2035], [0.404, 0.2]].map(q => [sg * q[0], q[1]]), z0, z1, yel, 0.3 * sg, 0.6); };
    num('rubber', 2, 0.55); pl([[-1.235, 0, Z0], [1.235, 0, Z0], [1.235, 0, JOINT], [-1.235, 0, JOINT]], [0, 1, 0], ground); both(sg => { step(sg, -1.36, 2.60); step(sg, -4.42, -2.88); }); step(-1, 4.12, 6.20);
    for (const zc of DOORS) both(sg => { S.as('steel', 0.4).box(sg * 1.20, 0.004, zc, 0.09, 0.008, 1.36, 0, trim); num('rubber', 3, 0.6).box(sg * 1.115, 0.003, zc, 0.075, 0.006, 1.36, 0, yel); });

    // ---- doors: two leaves each, the posts beside them and the box over them that hides what moves them
    const DX = 1.238, DG = 1.255, DO = 1.272, F = v => () => v;
    for (const zc of DOORS) both(sg => {
      S.as('paint', 0.45); for (const s of [-1, 1]) { S.rbox(sg * 1.228, 1.06, zc + s * 0.722, 0.080, 2.12, 0.084, 0, lining, 0.014); S.as('rubber', 0.6).box(sg * 1.232, 1.06, zc + s * 0.678, 0.050, 2.10, 0.010, 0, rub); S.as('paint', 0.45); }
      S.rbox(sg * 1.215, 2.168, zc, 0.106, 0.136, 1.53, 0, lining, 0.016); S.as('matte').box(sg * 1.215, 2.101, zc, 0.09, 0.006, 1.34, 0, blk); num('rubber', 4).box(sg * 1.1615, 2.168, zc - 0.52, 0.003, 0.07, 0.11, 0, lead);
      for (const s of [-1, 1]) part([1, sg, s, 0], () => {      // s: which way this leaf slides
        S.as('paint', 0.42); const a = zc + s * 0.004, b = zc + s * 0.672, lo1 = Math.min(a, b), hi = Math.max(a, b), h0 = zc + s * 0.350 - 0.235, h1 = h0 + 0.47;
        pane(sg, lo1, hi, 0.012, 2.112, h0, h1, 0.39, 2.04, 0.07, F(DX), F(DG), -1, lead); pane(sg, lo1, hi, 0.012, 2.112, h0, h1, 0.39, 2.04, 0.07, F(DO), F(DG), 1, lead);
        for (const [z, n] of [[lo1, -1], [hi, 1]]) pl([[sg * DX, 0.012, z], [sg * DO, 0.012, z], [sg * DO, 2.112, z], [sg * DX, 2.112, z]], [0, 0, n], lead); S.as('rubber', 0.6).rbox(sg * 1.255, 1.062, zc + s * 0.014, 0.046, 2.098, 0.026, 0, rub, 0.010); S.as('paint', 0.5).box(sg * (DX - 0.0008), 1.06, zc + s * 0.056, 0.003, 1.96, 0.030, 0, yel); S.as('steel', 0.3); pipe([[sg * 1.236, 0.93, zc + s * 0.088], [sg * 1.196, 0.93, zc + s * 0.088], [sg * 1.196, 1.27, zc + s * 0.088], [sg * 1.236, 1.27, zc + s * 0.088]], 0.0085, steel, 6);
        glass([[h0, 0.39], [h1, 0.39], [h1, 2.04], [h0, 2.04]].map(([z, y]) => [sg * DG, y, z, z - (h0 + h1) / 2, y - 1.215]), [-sg, 0, 0], 1, [1, sg, s, 0], [0.235, 0.825]); card(pr, [sg * (DG - 0.003), 1.50, zc + s * 0.350], [sg, 0, 0], 0.115, 0.115, CARD.lean, [0, 1, 0], [1, sg, s, 0]);
      });
      // a button that opens them, a lamp over them, a handle on the post
      for (const s of [-1, 1]) { const z = zc + s * 0.722; S.as('pmetal', 0.4).rbox(sg * 1.186, 1.12, z, 0.014, 0.115, 0.062, 0, dark, 0.006); S.as('steel', 0.3).add(lathe([[0.024, 0], [0.024, 0.006], [0.019, 0.009]], 18), mtx(sg * 1.179, 1.13, z, 0, 1, 1, 1, 0, sg * Math.PI / 2), steel); card(lit, [sg * 1.1685, 1.13, z], [sg, 0, 0], 0.034, 0.034, [0.030, 0.02, 0.038, 0.03]); S.as('paint', 0.35); pipe(bend([[sg * 1.19, 0.86, z], [sg * 1.135, 0.86, z], [sg * 1.135, 1.76, z], [sg * 1.19, 1.76, z]], 0.04), 0.0125, yel, 8); }
      card(lit, [sg * 1.1605, 2.150, zc], [sg, 0, 0], 0.26, 0.018, [0.056, 0.02, 0.064, 0.03]); card(pr, [sg * 1.1605, 2.170, zc + 0.44], [sg, 0, 0], 0.30, 0.075, CARD.way);
      const u = 0.5, x = lerp(1.156, 0.738, u), y = lerp(2.310, 2.578, u), n = [-0.5397, -0.8418, 0]; card(pr, [sg * (x + n[0] * 0.006), y + n[1] * 0.006, zc], [-sg * n[0], -n[1], 0], 1.36, 0.314, CARD.map, [sg * -0.8418, 0.5397, 0]);
    });
    // the other advertisements
    [[-3.62, 1, 1], [-3.62, -1, 3], [-0.62, 1, 2], [0.32, 1, 0], [1.40, 1, 1], [-0.62, -1, 0], [0.56, -1, 3], [1.66, -1, 1], [5.06, 1, 3], [5.10, -1, 2]].forEach(([z, sg, k]) => { const x = 0.947, y = 2.444, n = [-0.5397, -0.8418, 0]; card(pr, [sg * (x + n[0] * 0.006), y + n[1] * 0.006, z], [-sg * n[0], -n[1], 0], 0.80, 0.314, CARD.ads[k], [sg * -0.8418, 0.5397, 0]); });

    // ---- seats: a shell, a pad on the seat and one on the back, made once and set down in pairs
    const SE = [0, 1, 2].map(() => new PB('paint'));      // (plain; with a handle at the corner of its back on one side; on the other)
    let CARDAT = null; const seatOf = side => {
      const T = SE[side + 1], dome = (Fn, w, h, r, t, e, c, D, k = 5, mid = 3) => {      // a cushion: rounded off within e of its edge, t thick. D: how far in the rings of its net lie (in e; beyond 1: in halves of its width)
        const N = (u, v) => { const x = Math.abs(u) - w / 2 + r, y = Math.abs(v) - h / 2 + r, d = r - Math.hypot(Math.max(x, 0), Math.max(y, 0)) - Math.min(Math.max(x, y), 0), k = clamp(d / e, 0, 1); return t * (0.92 * Math.sqrt(1 - (1 - k) * (1 - k)) + 0.08 * (1 - 4 * u * u / w / w) * (1 - 4 * v * v / h / h)); }, F = (u, v) => Fn(u, v, N(u, v)), m0 = Math.min(w, h), S1 = (a, b) => [b[0] - a[0], b[1] - a[1], b[2] - a[2]], g = 0.0006;
        const Q = (D || [0, 0.12, 0.42, 1, 1.6, 2]).map(q => q > 1 ? (q - 1) * m0 / 2 : q * e).map(d => rr(-w / 2 + d, w / 2 - d, -h / 2 + d, h / 2 - d, Math.max(Math.min(r, m0 / 2) - d, 0.0005), k, mid)), to = Fn(0, 0, 0), up = S1(to, Fn(0, 0, 1)), R = Q.map((L, i) => L.map(q => i ? F(q[0], q[1]) : Fn(q[0], q[1], 0)));
        T.net(R, Q.map((L, i) => L.map(([u, v], j) => { if (!i) { const a = Q[1][j], b = S1(Fn(a[0], a[1], 0), Fn(u, v, 0)); return unit([b[0] + up[0] * 0.004, b[1] + up[1] * 0.004, b[2] + up[2] * 0.004]); } const f = unit(cross(S1(F(u - g, v), F(u + g, v)), S1(F(u, v - g), F(u, v + g)))); return f[0] * up[0] + f[1] * up[1] + f[2] * up[2] < 0 ? f.map(k => -k) : f; })), c, true);
      };
      // the back leans; the seat dips toward it and rolls over at the front
      const back = (u, v, n) => { const q = n + 0.030 * (u / 0.21) * (u / 0.21) + 0.018 * Math.cos(clamp((v + 0.10) / 0.28, -1, 1) * Math.PI / 2); return [u, 0.800 + 0.983 * v + 0.1815 * q, -0.028 - 0.1815 * v + 0.983 * q]; }, seat = (u, v, n) => { const f = Math.max(0, v - 0.10); return [u, 0.418 + 0.03 * v + n + 0.014 * (u / 0.21) * (u / 0.21) - 3.6 * f * f, 0.252 + v - 0.9 * f * f]; };
      const W = (k, id, ro) => { T.as(k, ro); if (id) T.mk = (T.mk & 0xffff | id << 16) >>> 0; };
      W('paint', 0, 0.55); dome((u, v, n) => back(u, v, n - 0.006), 0.425, 0.675, 0.085, 0.010, 0.012, shell, [0, 0.42, 1, 1.4], 5, 2); dome((u, v, n) => back(u * (1 - n * 0.4), v, -n - 0.006), 0.425, 0.675, 0.085, 0.034, 0.045, shell, [0, 0.10, 0.36, 0.68, 1, 1.4, 1.6, 1.8, 2], 6, 5);
      dome((u, v, n) => seat(u, v, -n), 0.425, 0.455, 0.07, 0.045, 0.05, shell, [0, 0.20, 1, 2], 4, 1); dome((u, v, n) => seat(u, v, n - 0.002), 0.425, 0.455, 0.07, 0.010, 0.012, shell, [0, 0.42, 1, 1.3], 4, 2);
      // what those behind it have before their eyes: a panel let into the shell, with a joint round it; over that a grip, and a card in a frame
      const on = (u, v, n) => back(u, v, -0.006 - 0.034 * (0.92 + 0.08 * (1 - 4 * u * u / 0.425 / 0.425) * (1 - 4 * v * v / 0.675 / 0.675)) - n), ring = (w, h, r, v, n, k, mid) => { const L = rr(-w / 2, w / 2, -h / 2, h / 2, r, k, mid).map(q => on(q[0], q[1] + v, n)); return L.concat([L[0]]); };
      W('matte', 0); T.pipe(ring(0.319, 0.474, 0.052, -0.062, -0.0004, 4, 4), 0.0026, blk, 4); W('paint', 4, 0.6); dome((u, v, n) => on(u, v - 0.062, n - 0.0006), 0.315, 0.470, 0.050, 0.0042, 0.007, core, [0, 0.35, 1, 1.4, 1.7, 2], 4, 4);
      W('matte', 0); dome((u, v, n) => on(u, v + 0.233, n + 0.0004), 0.130, 0.032, 0.016, 0.0002, 0.006, blk, [0, 2], 5, 1); W('paint', 0, 0.45); T.pipe(ring(0.134, 0.036, 0.018, 0.233, 0.0004, 5, 1), 0.0034, shell, 6);
      W('cloth', 1); dome((u, v, n) => back(u, v + 0.012, n), 0.372, 0.585, 0.070, 0.040, 0.034, pad); dome((u, v, n) => seat(u, v + 0.012, n), 0.380, 0.395, 0.060, 0.045, 0.036, pad);
      W('pmetal', 0, 0.4); for (const k of [-1, 1]) { const q = on(k * 0.130, -0.272, 0.0030); T.add(lathe([[0.0085, 0], [0.0078, 0.0022], [0.004, 0.003], [0.0034, 0.0012], [0, 0.0012]], 10), mtx(q[0], q[1], q[2], 0, 1, 1, 1, -Math.PI / 2 - 0.18), dark); }      // (what holds it to its frame)
      if (!side) { const f = [0.088, 0.034, 0.060]; W('pmetal', 0, 0.35); T.pipe(ring(f[0] * 2, f[1] * 2, 0.006, f[2], 0.0040, 2, 0), 0.0022, trim, 4); CARDAT = [on(0, f[2], 0.0046), [0, 0.1815, 0.983], 0.172, 0.0645, [0, 0.983, -0.1815]]; }
      if (side) { W('paint', 0, 0.35); const e = side * 0.196; T.pipe(bend([[e, 0.10, -0.018], [e + side * 0.022, 0.17, -0.012], [e + side * 0.022, 0.365, 0.004], [e - side * 0.085, 0.385, 0.004], [e - side * 0.105, 0.300, -0.014]].map(q => back(...q)), 0.028, 3), 0.0115, yel, 8); }
    };
    seatOf(-1); seatOf(0); seatOf(1); const SEATS = [];
    function pair(sg, z, f, y = 0.20) {      // f: 1 they face the way the car runs, -1 back; z: the foot of their backs
      const ry = f > 0 ? 0 : Math.PI; for (const [x, out] of [[0.572, 0], [0.995, 1]]) { S.join(SE[out ? 1 : (-sg * f) + 1], mtx(sg * x, y, z, ry)); SEATS.push([sg * x, z, f, y]); if (out) { const [a, d, w, h, up] = CARDAT; card(pr, [sg * x + a[0] * f, y + a[1], z + a[2] * f], [0, d[1], d[2] * f], w, h, CARD.seat, [0, up[1], up[2] * f]); } }
      S.as('pmetal', 0.45).rbox(sg * 0.80, y + 0.350, z + f * 0.20, 0.80, 0.045, 0.060, 0, dark, 0.010); S.rbox(sg * 0.80, y + 0.352, z + f * 0.36, 0.78, 0.030, 0.034, 0, dark, 0.008); S.rbox(sg * 0.520, y + 0.175, z + f * 0.215, 0.036, 0.35, 0.075, 0, dark, 0.012); S.rbox(sg * 0.520, y + 0.008, z + f * 0.215, 0.10, 0.016, 0.16, 0, dark, 0.005);
    }
    for (const z of [-1.20, -0.43, 0.34, 1.11, 1.88]) pair(1, z, 1); for (const z of [-1.20, -0.43, 0.34, 1.11]) pair(-1, z, 1); pair(-1, 2.47, -1); pair(-1, 4.30, 1); pair(-1, 6.02, -1);
    // folding seats: down along the wall behind the back door, up in the space for wheelchairs
    const fold = (sg, z, y, down) => { S.as('paint', 0.45).rbox(sg * 1.205, y + 0.72, z, 0.05, 0.42, 0.42, 0, shell, 0.018); num('cloth', 1).rbox(sg * 1.172, y + 0.72, z, 0.03, 0.34, 0.36, 0, pad, 0.014); S.as('paint', 0.45); if (down) { S.rbox(sg * 0.985, y + 0.415, z, 0.42, 0.035, 0.42, 0, shell, 0.014); num('cloth', 1).rbox(sg * 0.985, y + 0.446, z, 0.36, 0.034, 0.37, 0, pad, 0.015); S.as('pmetal', 0.4); pipe([[sg * 1.19, y + 0.22, z - 0.16], [sg * 0.90, y + 0.40, z - 0.16]], 0.011, dark, 6); pipe([[sg * 1.19, y + 0.22, z + 0.16], [sg * 0.90, y + 0.40, z + 0.16]], 0.011, dark, 6); } else { S.rbox(sg * 1.140, y + 0.62, z, 0.034, 0.42, 0.42, 0, shell, 0.014); S.as('pmetal', 0.4).rbox(sg * 1.158, y + 0.43, z, 0.03, 0.03, 0.38, 0, dark, 0.008); } };
    both(sg => { fold(sg, -3.18, 0.20, sg > 0); fold(sg, -3.66, 0.20, false); fold(sg, -4.14, 0.20, true); }); fold(1, 4.56, 0, false); fold(1, 5.02, 0, false);

    // ---- something to hold on to: poles, rails under the ceiling, straps; screens beside the doors
    S.as('paint', 0.32); const pole = (x, z, y0 = 0, y1 = 2.592) => { S.as('paint', 0.32); pipe([[x, y0, z], [x, y1, z]], 0.0165, yel, 10); S.as('pmetal', 0.35); if (y0 < 0.3) S.turn(x, y0, z, [[0.036, 0], [0.034, 0.008], [0.019, 0.014]], trim, 12); if (y1 > 2.5) S.turn(x, y1, z, [[0.019, -0.014], [0.034, -0.008], [0.036, 0]], trim, 12); };
    const RAIL = 1.985; both(sg => {
      for (const z of [-2.88, -1.36, 2.60, 4.12]) {
        pole(sg * 0.40, z); S.as('paint', 0.45).rbox(sg * 0.825, 0.545, z, 0.76, 0.66, 0.024, 0, col(0x3b5866), 0.008); S.as('pmetal', 0.35).box(sg * 0.825, 0.885, z, 0.76, 0.018, 0.030, 0, trim); S.rbox(sg * 1.212, 1.42, z, 0.028, 1.08, 0.036, 0, trim, 0.006);
        for (const y of [1.02, 1.76]) { S.as('pmetal', 0.3).rbox(sg * 0.432, y, z, 0.050, 0.045, 0.026, 0, trim, 0.006); }
        const O = [[0.450, 0.905], [1.198, 0.905], [1.198, 1.93]]; for (let i = 0; i <= 6; i++) { const a = Math.PI / 2 * (1 + i / 6); O.push([0.570 + 0.12 * Math.cos(a), 1.81 + 0.12 * Math.sin(a)]); } glass(O.map(([x, y]) => [sg * x, y, z, x - 0.824, y - 1.4175]), [0, 0, 1], 2, [0, 0, 0, 0], [0.374, 0.5125]); S.as('gloss', 0.10).pipe(O.slice(2).concat([O[0]]).map(([x, y]) => [sg * x, y, z]), 0.0032, col(0x2f5548), 5);
      }
      S.as('paint', 0.32); pipe([[sg * 0.40, RAIL, -2.88], [sg * 0.40, RAIL, 4.12]], 0.0150, yel, 8); for (const z of [-0.55, 0.88]) { S.as('paint', 0.32); pipe([[sg * 0.40, RAIL, z], [sg * 0.40, 2.592, z]], 0.012, yel, 8); S.as('pmetal', 0.35).turn(sg * 0.40, 2.592, z, [[0.014, -0.012], [0.030, -0.007], [0.032, 0]], trim, 10); }
      S.as('paint', 0.32); pipe(bend([[sg * 0.392, 1.30, 0.25], [sg * 0.392, 1.62, 0.22], [sg * 0.40, 1.985, 0.22]], 0.05), 0.0145, yel, 8);      // (from the corner of a seat up to the rail)
      // straps
      const ZS = [-2.55, -2.12, -1.70, -1.05, -0.62, -0.08, 1.28, 1.62, 2.15, 2.92, 3.34, 3.78]; ZS.forEach((z, i) => part([2, RAIL, (i * 0.37 + (sg > 0 ? 0.11 : 0.6)) % 1, 0], () => {
        const x = sg * 0.40; S.as('matte').rbox(x, RAIL, z, 0.042, 0.046, 0.036, 0, dark, 0.010); S.as('cloth').box(x - 0.006, RAIL - 0.108, z, 0.0035, 0.180, 0.028, 0, grey); S.box(x + 0.006, RAIL - 0.108, z, 0.0035, 0.180, 0.028, 0, grey); S.as('matte').rbox(x, RAIL - 0.205, z, 0.026, 0.026, 0.036, 0, dark, 0.006);
        const y = RAIL - 0.282, L = []; for (let k = 0; k <= 20; k++) { const a = k / 20 * 6.2831853, r = 0.064 * (1 + 0.10 * Math.cos(3 * (a - Math.PI / 2))); L.push([x, y + r * Math.sin(a), z + r * 1.06 * Math.cos(a)]); } S.as('paint', 0.35).pipe(L, 0.0092, lead, 7); }));
    });
    pole(0, 3.36); pole(0, -2.12); S.as('paint', 0.45); for (const [x, z] of [[0.40, 2.60], [-0.40, 4.12], [0.40, -1.36], [0, 3.36]]) { S.as('paint', 0.4).rbox(x, 1.26, z, 0.052, 0.090, 0.052, 0, yel, 0.012); S.as('gloss', 0.25); for (const s of [-1, 1]) S.add(lathe([[0.017, 0], [0.017, 0.005], [0.012, 0.009], [0, 0.010]], 14), mtx(x, 1.262, z + s * 0.026, 0, 1, 1, 1, s * Math.PI / 2), red); }      // (buttons to ask for the door)

    // ---- the end wall with the door to the cab
    { const z = Z0 + 0.002, n = [0, 0, 1], w = (L, c) => pl(L.map(q => [q[0], q[1], z]), n, c); S.as('paint', 0.5); w([[-1.25, 0], [1.25, 0], [1.25, 2.64], [-1.25, 2.64]], lining); S.as('paint', 0.45); S.rbox(0, 1.03, z + 0.012, 0.74, 2.06, 0.03, 0, lead, 0.012); S.as('matte'); for (const s of [-1, 1]) S.box(s * 0.375, 1.03, z + 0.022, 0.006, 2.06, 0.02, 0, blk); S.box(0, 2.066, z + 0.022, 0.756, 0.008, 0.02, 0, blk);
      S.as('rubber', 0.5).rbox(0, 1.52, z + 0.026, 0.44, 0.62, 0.014, 0, rub, 0.012); S.as('gloss', 0.05).rbox(0, 1.52, z + 0.030, 0.39, 0.57, 0.012, 0, col(0x05070a), 0.004); S.as('steel', 0.3); S.rbox(-0.30, 1.02, z + 0.034, 0.045, 0.16, 0.014, 0, steel, 0.006); pipe([[-0.30, 1.05, z + 0.03], [-0.30, 1.05, z + 0.075], [-0.20, 1.05, z + 0.075]], 0.009, steel, 6);
      card(pr, [0.80, 1.52, z + 0.016], [0, 0, -1], 0.42, 0.60, CARD.poster); S.as('pmetal', 0.4); for (const [x, y, a, b] of [[0.80, 1.825, 0.45, 0.012], [0.80, 1.215, 0.45, 0.012], [0.584, 1.52, 0.012, 0.62], [1.016, 1.52, 0.012, 0.62]]) S.box(x, y, z + 0.010, a, b, 0.018, 0, trim); card(pr, [-0.80, 1.55, z + 0.006], [0, 0, -1], 0.60, 0.415, CARD.rules); card(pr, [0, 2.16, z + 0.006], [0, 0, -1], 0.20, 0.09, CARD.num); card(pr, [-0.80, 1.14, z + 0.006], [0, 0, -1], 0.12, 0.12, CARD.cam);
      S.as('gloss', 0.3).loft([[-1.02, 0.24, z + 0.11, 0.062, 0.062], [-1.02, 0.25, z + 0.11, 0.070, 0.070], [-1.02, 0.60, z + 0.11, 0.070, 0.070], [-1.02, 0.66, z + 0.11, 0.050, 0.050], [-1.02, 0.69, z + 0.11, 0.022, 0.022], [-1.02, 0.72, z + 0.11, 0.022, 0.022], [-1.02, 0.72, z + 0.11, 0, 0]], red, 16); S.as('pmetal', 0.4).rbox(-1.02, 0.745, z + 0.12, 0.03, 0.05, 0.10, 0, blk, 0.008); S.as('rubber').pipe([[-1.00, 0.735, z + 0.14], [-0.94, 0.70, z + 0.16], [-0.925, 0.50, z + 0.16], [-0.935, 0.36, z + 0.15]], 0.010, blk, 6); S.as('pmetal', 0.4).box(-1.02, 0.45, z + 0.11, 0.150, 0.022, 0.150, 0, dark); card(pr, [-1.02, 0.92, z + 0.006], [0, 0, -1], 0.10, 0.133, CARD.fire); }
    // ---- the joint: a frame narrower than the car, the folds of the bellows, a round plate in the floor that turns
    { const HX = 0.88, HY = 2.20, z = Z1, c = lining, U1 = (d, k) => { const L = [], r = 0.16; L.push([-(HX - d), 0, k], [-(HX - d), HY - r - d, k]); for (let i = 1; i < 6; i++) { const a = Math.PI * (1 - i / 12); L.push([-(HX - d - r) + r * Math.cos(a), HY - d - r + r * Math.sin(a), k]); } L.push([-(HX - d - r), HY - d, k], [HX - d - r, HY - d, k]); for (let i = 1; i < 6; i++) { const a = Math.PI * (0.5 - i / 12); L.push([HX - d - r + r * Math.cos(a), HY - d - r + r * Math.sin(a), k]); } L.push([HX - d, HY - r - d, k], [HX - d, 0, k]); return L; };
      S.as('paint', 0.5); { const O = U1(0, z), n = O.length, B = 1.25, T = 2.64, E = O.map(([x, y], i) => { if (i < 2 || i > n - 3) return [Math.sign(x) * B, y, z]; if (i === 7 || i === 8) return [x, T, z]; const k = i < 7 ? (i - 1) / 6 : (n - 2 - i) / 6, sx = i < 7 ? -1 : 1, y0 = O[1][1], x0 = Math.abs(O[7][0]); return k <= 0.5 ? [sx * B, lerp(y0, T, k * 2), z] : [sx * lerp(B, x0, k * 2 - 1), T, z]; }); for (let i = 0; i + 1 < n; i++) pl([E[i], O[i], O[i + 1], E[i + 1]], [0, 0, -1], c); }
      skin([[0, z], [0.006, z - 0.004], [0.014, z + 0.004], [0.018, z + 0.02], [0.018, z + 0.52]].map(q => U1(q[0], q[1])), c, i => [0, 1.1, i < 2 ? z - 0.6 : z + 0.3], false); S.as('rubber', 0.6); skin([[0.018, z + 0.50], [-0.004, z + 0.505], [-0.006, z + 0.53]].map(q => U1(q[0], q[1])), rub, [0, 1.1, z], false);
      const f0 = S.p.length / 3, R = []; for (let i = 0; i <= 20; i++) { const k = i / 20; R.push(U1(0.030 + 0.020 * Math.cos(k * Math.PI * 10), lerp(z + 0.52, JOINT, k))); } S.as('rubber', 0.75); skin(R, col(0x4c5155), i => [0, 1.1, R[i][0][2]], false); const per = S.p.length / 3 - f0, row = per / 21; for (let i = 0; i < 21; i++) moves.push([f0 + i * row, f0 + (i + 1) * row, [3, i / 20 * 0.5, 0, 0]]);
      num('rubber', 2, 0.55); both(sg => pl([[sg * 0.86, 0.001, z], [sg * 1.235, 0.001, z], [sg * 1.235, 0.001, JOINT], [sg * 0.86, 0.001, JOINT]], [0, 1, 0], blk)); once(() => { S.as('steel', 0.42).turn(0, 0.001, JOINT, [[0.66, 0], [0.655, 0.004], [0.60, 0.005]], trim, 40); num('rubber', 3, 0.6).turn(0, 0.002, JOINT, [[0.60, 0.004], [0, 0.004]], grey, 40); });
      S.as('pmetal', 0.4).rbox(0, 2.395, z - 0.030, 1.30, 0.180, 0.060, 0, blk, 0.012); card(lit, [0, 2.395, z - 0.0615], [0, 0, 1], 1.20, 0.128, [0, 0.52, 1, 0.98]); both(sg => { S.as('paint', 0.32); pipe(bend([[sg * 0.862, 0.80, z + 0.10], [sg * 0.815, 0.80, z + 0.10], [sg * 0.815, 0.80, z + 0.42], [sg * 0.862, 0.80, z + 0.42]], 0.03), 0.0125, yel, 8); card(pr, [sg * 1.06, 1.52, z - 0.004], [0, 0, 1], 0.17, 0.256, CARD.help); S.as('gloss', 0.3).add(lathe([[0.022, 0], [0.022, 0.008], [0.014, 0.012], [0, 0.013]], 16), mtx(sg * 1.06, 1.435, z - 0.004, 0, 1, 1, 1, -Math.PI / 2), red); }); }
    // the same sign on the end wall
    S.as('pmetal', 0.4).rbox(0, 2.395, Z0 + 0.030, 1.30, 0.180, 0.060, 0, blk, 0.012); card(lit, [0, 2.395, Z0 + 0.0615], [0, 0, -1], 1.20, 0.128, [0, 0.52, 1, 0.98]);

    // a bicycle hung up by its front wheel: x, y, z the axle of the other one. f: along it (up), u: from the wheels to the saddle (into the car), r: to its right
    function bicycle(x, y, z) {
      const q = (f, u, r = 0) => [x - u, y + f, z - r], paint = col(0xb8502a), R = 0.312, tube = (P, r, c = paint, seg = 8) => S.pipe(P.map(p => q(...p)), r, c, seg), ringOf = (f0, r, w, c, seg, n) => { const L = []; for (let i = 0; i <= n; i++) { const a = i / n * 6.2831853; L.push(q(f0 + r * Math.cos(a), r * Math.sin(a))); } S.pipe(L, w, c, seg); };
      for (const f0 of [0, 1.02]) { S.as('rubber', 0.8); ringOf(f0, R + 0.012, 0.0165, blk, 7, 34); S.as('steel', 0.4); ringOf(f0, R - 0.006, 0.0085, steel, 5, 34); for (let k = 0; k < 20; k++) { const a = k * 0.314159, b = a + (k & 1 ? 0.5 : -0.5), s0 = k & 2 ? 0.03 : -0.03; S.pipe([q(f0 + 0.018 * Math.cos(b), 0.018 * Math.sin(b), s0), q(f0 + (R - 0.01) * Math.cos(a), (R - 0.01) * Math.sin(a), 0)], 0.0011, steel, 3); } S.as('pmetal', 0.35); tube([[f0, 0, -0.055], [f0, 0, 0.055]], 0.017, dark, 10); }
      S.as('gloss', 0.25); const bb = [0.43, -0.05], seat = [0.29, 0.47], head = [0.835, 0.50], low1 = [0.875, 0.385]; tube([[...bb, 0], [...seat, 0]], 0.0145); tube([[...bb, 0], [...low1, 0]], 0.0170); tube([[seat[0] + 0.012, seat[1] - 0.045, 0], [head[0] + 0.006, head[1] - 0.03, 0]], 0.0145); tube([[head[0] - 0.012, head[1] + 0.03, 0], [low1[0] + 0.010, low1[1] - 0.03, 0]], 0.0190); for (const r of [-1, 1]) { tube([[bb[0] - 0.03, bb[1], r * 0.030], [0, 0, r * 0.060]], 0.0080, paint, 6); tube([[seat[0] + 0.01, seat[1] - 0.045, r * 0.014], [0, 0, r * 0.060]], 0.0070, paint, 6); tube([[low1[0] + 0.012, low1[1] - 0.04, r * 0.030], [0.955, 0.20, r * 0.045], [1.02, 0, r * 0.052]], 0.0105, paint, 6); }
      S.as('pmetal', 0.35); tube([[seat[0], seat[1] - 0.02, 0], [0.255, 0.60, 0]], 0.0130, steel); tube([[head[0] - 0.02, head[1] + 0.05, 0], [head[0] - 0.035, head[1] + 0.095, 0], [head[0] + 0.045, head[1] + 0.110, 0]], 0.0135, dark); tube([[head[0] + 0.02, head[1] + 0.155, -0.29], [head[0] + 0.045, head[1] + 0.115, -0.13], [head[0] + 0.045, head[1] + 0.110, 0], [head[0] + 0.045, head[1] + 0.115, 0.13], [head[0] + 0.02, head[1] + 0.155, 0.29]], 0.0115, dark); S.as('rubber', 0.75); for (const r of [-1, 1]) tube([[head[0] + 0.033, head[1] + 0.137, r * 0.18], [head[0] + 0.02, head[1] + 0.155, r * 0.30]], 0.0165, blk);
      S.as('rubber', 0.6); const sd = [[0.115, 0.645, 0.070], [0.16, 0.652, 0.074], [0.24, 0.642, 0.040], [0.34, 0.636, 0.018], [0.385, 0.628, 0.010]], ro = sd.map(([f, u, w]) => [-1, -0.7, 0, 0.7, 1].map(k => q(f, u - 0.030 * k * k, w * k))); skin(ro, blk, i => q(sd[i][0], sd[i][1] - 0.3), false); skin(ro.map((L, i) => L.map(p => [p[0] + 0.022, p[1], p[2]])), blk, i => q(sd[i][0], sd[i][1] + 0.3), false);
      S.as('steel', 0.4); const ring2 = (f, u, r0, rd, c) => { const L = []; for (let i = 0; i <= 22; i++) { const a = i / 22 * 6.2831853; L.push([f + rd * Math.cos(a), u + rd * Math.sin(a), r0]); } tube(L, 0.004, c, 4); }; ring2(bb[0], bb[1], 0.045, 0.085, dark); ring2(bb[0], bb[1], 0.045, 0.045, dark); ring2(0, 0, 0.045, 0.034, dark); ring2(0, 0, 0.038, 0.046, dark); tube([[bb[0], bb[1] + 0.086, 0.045], [0, 0.036, 0.045]], 0.0036, dark, 4); tube([[bb[0], bb[1] - 0.086, 0.045], [-0.03, -0.075, 0.045], [0, -0.034, 0.045]], 0.0036, dark, 4); for (const [r, a] of [[1, 0.9], [-1, 0.9 + Math.PI]]) { const e = [bb[0] + 0.17 * Math.cos(a), bb[1] + 0.17 * Math.sin(a)]; S.as('pmetal', 0.3); tube([[...bb, r * 0.060], [...e, r * 0.066]], 0.0085, steel, 6); S.as('matte'); const p = q(...e, r * 0.115); S.rbox(p[0], p[1], p[2], 0.024, 0.062, 0.095, 0, blk, 0.006); }
    }
    // ---- room for a wheelchair and for bicycles, by the door ahead on the right
    card(pr, [0.80, 0.0035, 5.15], [0, -1, 0], 0.62, 0.62, CARD.chair, [0, 0, 1]); card(pr, [1.232, 1.005 - 0.16, 5.62], [1, 0, 0], 0.13, 0.13, CARD.bike); card(pr, [1.224, 0.86, 4.32], [1, 0, 0], 0.12, 0.12, CARD.chair); S.as('paint', 0.32); pipe(bend([[1.23, 0.92, 4.24], [1.150, 0.92, 4.24], [1.150, 0.92, 5.34], [1.23, 0.92, 5.34]], 0.05), 0.0145, yel, 8);
    { S.as('pmetal', 0.4).rbox(1.05, 2.285, 5.74, 0.10, 0.05, 0.24, 0, dark, 0.012, 0, 0.4); S.as('steel', 0.35).pipe(bend([[1.06, 2.27, 5.74], [1.00, 2.15, 5.74], [0.93, 2.09, 5.74], [0.88, 2.14, 5.74]], 0.03), 0.009, steel, 7); S.as('rubber').pipe([[0.985, 2.128, 5.74], [0.93, 2.092, 5.74], [0.884, 2.135, 5.74]], 0.013, blk, 7); S.as('pmetal', 0.4).rbox(1.215, 0.42, 5.74, 0.05, 0.10, 0.10, 0, dark, 0.012); once(() => bicycle(0.885, 0.762, 5.74)); }
    // by the seats: whose they are first, how to get out, what the glass is
    card(pr, [-1.2325, 0.83, 4.86], [-1, 0, 0], 0.36, 0.09, CARD.first); card(pr, [1.2325, 0.83, 2.22], [1, 0, 0], 0.36, 0.09, CARD.first); for (const [z, sg] of [[-0.565, 1], [1.01, 1], [-0.565, -1], [1.01, -1], [-3.66, 1], [-3.66, -1]]) { card(pr, [sg * (X(2.217) - 0.0015), 2.2175, z + sg * 0.30], [sg, 0.03, 0], 0.13, 0.0284, CARD.out); S.as('paint', 0.35).rbox(sg * (X(2.217) - 0.010), 2.2165, z + sg * 0.42, 0.016, 0.016, 0.075, 0, red, 0.005); }
    for (const [za, zb, z0, z1] of WINS) both(sg => card(pr, [sg * (GX(1.20) - 0.002), 1.186, sg > 0 ? z0 + 0.13 : z1 - 0.13], [sg, 0.0269, 0], 0.090, 0.033, CARD.glass));

    const g = S.geom(true), nV = g.attributes.position.count, mv = new Float32Array(nV * 4); for (const [a, b, v] of moves) for (let i = a; i < b; i++) mv.set(v, i * 4); g.setAttribute('mv', new THREE.BufferAttribute(mv, 4));
    const q = new THREE.BufferGeometry(); q.setAttribute('position', new THREE.Float32BufferAttribute(gl.p, 3)); q.setAttribute('normal', new THREE.Float32BufferAttribute(gl.n, 3)); q.setAttribute('ga', new THREE.Float32BufferAttribute(gl.a, 4)); q.setAttribute('mv', new THREE.Float32BufferAttribute(gl.m, 4)); q.setAttribute('gk', new THREE.Float32BufferAttribute(gl.k, 1)); q.setIndex(gl.i);
    return { solid: g, print: cardGeo(pr), lit: cardGeo(lit), glass: q, seats: SEATS };
  }

  // ----------------------------------------------------------------------------- glass, and what is mirrored in it
  // A pane lets most of what is behind it through and gives back a little of what is in front of it: by day that is hardly seen, at night and in a tunnel it is the lit car. For the panes beside the player
  // the car is drawn a second time as the mirror sees it (on the higher quality levels); the others make do with walls, windows and lamps as cabR knows them
  const mir = { cam: new THREE.PerspectiveCamera(), rt: null, size: new THREE.Vector2(), at: { value: new THREE.Matrix4() }, tex: { value: null }, on: { value: 0 } }, OUTSIDE = `
vec3 cabOut( vec3 d, vec3 p ) { vec3 sk = d.x > 0.0 ? vSkR : vSkL; float y = d.y / max( length( d.xz ), 0.05 ), h = 0.10 + 0.10 * texture2D( tNoise, vec2( p.z * 0.05 + d.z / max( abs( d.x ), 0.1 ) * 0.4, 0.3 ) ).r; return mix( sk * vec3( 0.13, 0.17, 0.11 ), sk, smoothstep( h - 0.02, h + 0.02, y ) ) * uCabK.x; }      // about what is out there: trees, and the sky over them
`;
  function glassMat(H, back) {      // back: only for the mirror's picture, what there is behind the panes on the other side
    const m = new THREE.ShaderMaterial({ uniforms: Object.assign({ tMir: mir.tex, uMirM: mir.at, uMirOn: mir.on, tNoise: { value: TX.noise }, uExpo: GU.uExpo, uSunC: GU.uSunC, uSunV: GU.uSunV, uSkyLo: GU.uSkyLo }, U, H), toneMapped: false, side: THREE.DoubleSide,
      vertexShader: MOVES + SKIES + `
attribute vec4 ga; attribute float gk; varying vec3 vGN, vEy, vSu; varying vec4 vGa, vMi; varying float vGk; uniform mat4 uMirM; uniform vec3 uSunV;
void main() {
 vec3 p = cabMove( position ); vCP = p; vGN = normal; vGa = ga; vGk = gk; vec4 w = modelMatrix * vec4( p, 1.0 ); vEy = ( cameraPosition - modelMatrix[ 3 ].xyz ) * mat3( modelMatrix ); vSu = uSunV * mat3( modelMatrix ); vMi = uMirM * w; cabSkies(); gl_Position = projectionMatrix * viewMatrix * w;
 ${back ? 'if ( gk > 1.5 || p.x * ( uCabH.w - 0.5 ) > 0.0 ) gl_Position = vec4( 0.0, 0.0, 2.0, 1.0 );' : ''}
}`, fragmentShader: 'uniform sampler2D tMir, tNoise; uniform float uMirOn, uExpo; uniform vec3 uSunC; varying vec3 vGN, vEy, vSu; varying vec4 vGa, vMi; varying float vGk;\n' + LIGHT + OUTSIDE + (back ? `
void main() { vec3 d = normalize( vCP - vEy ); gl_FragColor = vec4( cabOut( d, vCP ) * 0.8 * uExpo, 1.0 ); }` : `
void main() {
 vec3 d = normalize( vCP - vEy ), n = normalize( vGN ); if ( dot( d, n ) > 0.0 ) n = - n; bool scr = vGk > 1.5;
 float c = - dot( d, n ), f = min( 0.04 + 0.96 * pow( 1.0 - c, 5.0 ), 0.22 ), R = 2.0 * f / ( 1.0 + f ), T = ( scr ? 0.93 : 0.86 ) * ( 1.0 - f ) / ( 1.0 + f );
 vec3 amb = ( ( vSkR + vSkL ) * 0.10 * uCabK.x * uCabK.z + CABLAMP * uCabK.y * 0.034 ) * 0.6, m;
 if ( uMirOn > 0.5 && uCabH.w > 0.5 && vCP.x > 0.0 && ! scr ) { vec2 q = vMi.xy / vMi.w; m = texture2D( tMir, q ).rgb * 0.62 + texture2D( tMir, q + vec2( 0.0042, - 0.0012 ) ).rgb * 0.38; }      // (twice: once off each face of the pane)
 else m = cabR( vCP, reflect( d, n ), scr ? 0.45 : 0.10, amb ) * uExpo * ( scr ? 0.7 : 1.0 );
 float nk = 1.0 - smoothstep( 0.10, 0.90, dot( d.x > 0.0 ? vSkR : vSkL, vec3( 0.33 ) ) * uCabK.x ); vec3 o = m * R * ( 1.0 + mix( 1.1, 0.35, uCabK.x ) * nk );      // (an eye that looks into the dark opens up; out in the country by night less than in a tunnel)
 // dust, and where a hand or a forehead has been: the light of outdoors catches in it
 if ( ! scr ) { vec2 q = vGa.xy; float e = min( vGa.z - abs( q.x ), vGa.w - abs( q.y ) ), a = texture2D( tNoise, vCP.zy * vec2( 0.42, 0.31 ) + 0.2 ).r, b = texture2D( tNoise, vCP.zy * vec2( 2.3, 0.55 ) ).g, h = texture2D( tNoise, vCP.zy * 7.0 ).b;
  float du = 0.006 + 0.020 * smoothstep( 0.42, 0.80, a ) * ( 0.4 + b ) + 0.030 * exp( - max( e - 0.03, 0.0 ) * 22.0 ) * ( 0.4 + h ) + 0.010 * smoothstep( 0.62, 0.80, b ) * h; float sc = max( dot( d, vSu ), 0.0 );
  o += du * ( ( d.x > 0.0 ? vSkR : vSkL ) * 0.7 + uSunC * ( 0.05 + 0.55 * pow( sc, 6.0 ) ) * step( 0.0, d.x * vSu.x ) ) * uCabK.x * uExpo; T *= 1.0 - du * 1.5;
  vec2 g = abs( q ) - vGa.zw + 0.10; float ed = length( max( g, 0.0 ) ) + min( max( g.x, g.y ), 0.0 ) - 0.10, k = smoothstep( - 0.054, - 0.043, ed ); T *= 1.0 - k; o = mix( o, amb * 0.06 * uExpo, k ); }      // (black along the edge, where it is glued in)
 gl_FragColor = vec4( o, 1.0 - T );
 #include <encodings_fragment>
}`) }); if (!back) Object.assign(m, { transparent: true, depthWrite: false, blending: THREE.CustomBlending, blendEquation: THREE.AddEquation, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor, blendSrcAlpha: THREE.ZeroFactor, blendDstAlpha: THREE.OneFactor }); return m;
  }
  const _p = new THREE.Vector3(), _n = new THREE.Vector3(), _c = new THREE.Vector3(), _t = new THREE.Vector3(), _m = new THREE.Matrix4();
  function mirror(r, sc, cam) {      // just before the panes are drawn: the car from behind the glass
    mir.on.value = 0; if (!HDR_OK || TEST.plain || POST.Q.level < 2 || cam === mir.cam) return; const rt0 = r.getRenderTarget(); if (!rt0) return; const q = POST.Q.level > 2 ? 0.7 : 0.5, w = Math.max(16, Math.round(rt0.width * q)), h = Math.max(16, Math.round(rt0.height * q)), ms = POST.Q.level > 2 ? Math.min(4, SAMPLES) : 0;
    if (!mir.rt || mir.rt.width !== w || mir.rt.height !== h || (mir.rt.samples || 0) !== ms) {
      if (mir.rt) { mir.rt.depthTexture.dispose(); mir.rt.dispose(); } const o = { type: THREE.HalfFloatType, format: THREE.RGBAFormat, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter, generateMipmaps: false, stencilBuffer: false }; mir.rt = ms ? new THREE.WebGLMultisampleRenderTarget(w, h, o) : new THREE.WebGLRenderTarget(w, h, o); mir.rt.samples = ms;
      mir.rt.depthTexture = new THREE.DepthTexture(w, h, THREE.UnsignedIntType); mir.rt.depthTexture.minFilter = mir.rt.depthTexture.magFilter = THREE.NearestFilter; mir.tex.value = mir.rt.texture;
    }
    const M = G.matrixWorld, V = mir.cam; _p.set(GX(1.6), 1.6, 1).applyMatrix4(M); _n.set(-1, -0.0269, 0).transformDirection(M); _c.setFromMatrixPosition(cam.matrixWorld); const d = _t.copy(_c).sub(_p).dot(_n); if (d < 0.02) return;
    cam.getWorldDirection(_t).transformDirection(_m.copy(M).invert()); gaze.set(Math.atan2(_t.x, _t.z), Math.asin(clamp(_t.y, -1, 1)));
    V.position.copy(_c).addScaledVector(_n, -2 * d); const f = cam.getWorldDirection(_t).reflect(_n).clone(), u = _t.set(0, 1, 0).transformDirection(cam.matrixWorld).reflect(_n); V.quaternion.setFromRotationMatrix(_m.lookAt(V.position, f.add(V.position), u)); V.fov = cam.fov; V.aspect = cam.aspect; V.near = 0.12; V.far = 60; V.updateProjectionMatrix(); V.updateMatrixWorld(true); V.matrixWorldInverse.copy(V.matrixWorld).invert();
    mir.at.value.set(0.5, 0, 0, 0.5, 0, 0.5, 0, 0.5, 0, 0, 0.5, 0.5, 0, 0, 0, 1).multiply(V.projectionMatrix).multiply(V.matrixWorldInverse);
    const au = r.shadowMap.autoUpdate, ac = r.autoClear, ai = r.info.autoReset, fog = sc.fog; r.shadowMap.autoUpdate = false; r.autoClear = true; r.info.autoReset = false; r.setRenderTarget(mir.rt); r.state.buffers.depth.setMask(true); r.state.buffers.color.setMask(true); r.render(sc, V);      // (the mask first: what was drawn last may have shut it, and then nothing is cleared)
    r.setRenderTarget(rt0); r.shadowMap.autoUpdate = au; r.autoClear = ac; r.info.autoReset = ai; void fog; mir.on.value = 1;
  }

  // ----------------------------------------------------------------------------- who else is riding
  // Everybody is somebody of PEOPLE's (49_people_cast.js), as in the streets: those close by as finely as there is, the others plainer, and plainer still in the mirror. (Without WebGL 2 they are the simple figures of 49_people.js, folded up to sit: sets)
  const FOLK = [], sets = {}, gaze = new THREE.Vector2(eye.yaw, eye.pitch); let calm = 0;      // (gaze: where the player looks, for their own head in the mirror)
  function crowd(geo, mat, cap, layers, cast) {
    const g = new THREE.BufferGeometry(); for (const k in geo.attributes) g.setAttribute(k, geo.attributes[k]); g.setIndex(geo.index); const m = new THREE.InstancedMesh(g, mat, cap); m.instanceMatrix = new THREE.InstancedBufferAttribute(new Float32Array(cap * 16), 16).setUsage(THREE.DynamicDrawUsage);
    const V = new THREE.InstancedInterleavedBuffer(new Float32Array(cap * 24), 24, 1); V.setUsage(THREE.DynamicDrawUsage); ['iA', 'iB', 'iC', 'iD', 'iE', 'iF'].forEach((n, i) => g.setAttribute(n, new THREE.InterleavedBufferAttribute(V, 4, i * 4))); m.frustumCulled = false; m.count = 0; m.castShadow = !!cast; m.receiveShadow = !cast; m.customDepthMaterial = MAN.depth; m.layers.mask = 0; for (const l of layers) m.layers.enable(l); G.add(m); return { m, V, n: 0, cap };
  }
  const troupe = {}; function company() {      // two pictures of them: as the player sees them, and as the window mirrors them. They have the light in here
    const mats = {}, mat = (m, id) => { if (mats[id]) return mats[id]; delete m.defines.LAMP_DIR; return mats[id] = inside(m, Object.assign({}, HV[0]), false, '', 'both'); }; troupe.see = new PDRAW.Draw(G, { layers: [0], mat }); troupe.mirror = new PDRAW.Draw(G, { layers: [SIT], mat, cast: false });
  }
  const put = (s, e, v) => { if (s.n >= s.cap) return; s.m.instanceMatrix.array.set(e, s.n * 16); s.V.array.set(v, s.n * 24); s.n++; };
  const TOPS = [0x2e3a4c, 0x8a3b34, 0xcfcabd, 0x3f5a48, 0xb78a3e, 0x26272b, 0x5a4a6a, 0x40637a, 0xa85c6c, 0x6b7a83, 0x9a9f98, 0x24425a, 0x7c6a52], LEGS = [0x22262e, 0x39404c, 0x5a4d40, 0x2b3a52, 0x1c1d20, 0x6a6253], SKINS = [0xe0b596, 0xc68f68, 0x8a5a3c, 0xf0cbb0, 0x6b4530, 0xd9a47e], HAIRC = [0x2a1d14, 0x5a3c22, 0x141210, 0xa87c48, 0x8a8a88, 0x3a1c14], SHOES = [0x1a1b1e, 0xd8d6d0, 0x4a3526, 0x2c3a4e];
  function person(seed, o) { const h = mulberry(1 + Math.floor(hashStr(seed) * 4e9)), any = L => L[Math.floor(h() * L.length * 0.9999)], look = o.look || [any(TOPS), any(LEGS), any(SKINS), any(HAIRC), any(SHOES), h() < 0.72 ? 1 : 0], fit = Object.assign(MAN.dress(look, seed + h().toFixed(6)), { car: 0 }, o.fit || {}), v = new Float32Array(24); if (fit.low > 1 && (o.sit || o.near)) fit.low = 0; if (!o.sit && fit.up > 2) fit.up = 2; else if (fit.up === 4) fit.up = 3; if (o.back && (fit.hair === 'long' || fit.hair === 'bob')) fit.hair = h() < 0.5 ? 'pony' : 'bun'; if (o.near && (fit.hair === 'bald' || fit.hair === 'crop')) fit.hair = any(['cap', 'short', 'curly', 'beanie']); if (o.how === 'phone') fit.hand = 1; else if (fit.hand === 1) fit.hand = 0; MAN.wear(v, look, fit, seed); const p = Object.assign({ r: h(), q: h() }, o, { seed, v, fit, m: new THREE.Matrix4() }); FOLK.push(p); return p; }
  const SM = (a, b, x) => { x = clamp((x - a) / (b - a), 0, 1); return x * x * (3 - 2 * x); };
  // A hand laid on the thigh, i 0 the right, 1 the left: both halves of the arm are turned so that the tips of its fingers lie so many meters (t) along it, whichever way the body leans (all of it in the figure's own measures: 49_people.js)
  function lay(v, i, t) {
    const h = v[i * 4], c = Math.cos(h), s = Math.sin(h), ln = v[12], y = 0.05 + 0.445 * Math.cos(ln) + 0.012 * Math.sin(ln) + t * c - 0.077 * s, z = t * s + 0.077 * c - 0.445 * Math.sin(ln) + 0.012 * Math.cos(ln), d = clamp(Math.hypot(y, z), 0.3, 0.67);
    v[i * 4 + 3] = Math.atan2(z, y) - Math.acos((d * d - 0.0887) / (0.546 * d)) + ln; v[9 + i * 2] = Math.PI - Math.acos((0.2377 - d * d) / 0.2206);
  }
  // how they hold themselves. t: time; a, l: how hard the car pulls ahead, and to the right (m/s/s)
  function hold(p, t, a, l) {
    const v = p.v, s = p.r, br = Math.sin(t * 1.45 + s * 9) * 0.012, f = Math.cos(p.h), g = Math.sin(p.h), ah = a * f + l * g, al = l * f - a * g, turn = (w, k) => (SM(0.35, 0.60, Math.sin(t * w + s * 40)) - SM(0.35, 0.60, Math.sin(t * w * 0.73 + s * 71 + 2))) * k;      // ah, al: the same as they feel it, ahead and to their right. turn: now and then to one side, now and then to the other
    let roll = clamp(-al * 0.035, -0.10, 0.10), y = 0; v[12] = clamp(-ah * 0.04, -0.12, 0.10) + br * 0.6; v[13] = 0; v[14] = turn(0.21, 0.55); v[15] = 0.05 + 0.03 * Math.sin(t * 0.31 + s * 5);
    if (p.sit) {
      const h1 = 1.47 + 0.05 * Math.sin(s * 30), h2 = 1.47 + 0.05 * Math.sin(s * 47), k1 = 1.42 + 0.30 * (s - 0.5), k2 = 1.42 + 0.30 * (p.q - 0.5); v[0] = h1; v[1] = k1; v[2] = k1 - h1; v[4] = h2; v[5] = k2; v[6] = k2 - h2; y = -0.395; v[12] += -0.10 + 0.05 * s;      // (they lean back a little)
      v[8] = -0.15; v[10] = -0.16; if (p.how === 'sleep') v[12] -= 0.04; lay(v, 0, 0.35 + 0.02 * Math.sin(s * 23)); lay(v, 1, 0.35 + 0.02 * Math.sin(s * 37));
      if (p.how === 'phone') { v[3] = 0.62 + br; v[8] = -0.12; v[9] = 1.62 + 0.02 * Math.sin(t * 2.1 + s); v[15] = 0.46 - 0.22 * SM(0.86, 0.95, Math.sin(t * 0.17 + s * 20)); v[14] *= 0.25; }
      else if (p.how === 'window') { v[14] = p.x > 0 === (Math.cos(p.h) > 0) ? 0.85 + 0.12 * Math.sin(t * 0.25 + s * 9) : -0.85 + 0.12 * Math.sin(t * 0.25 + s * 9); v[13] = v[14] * 0.18; v[15] = 0.02; }
      else if (p.how === 'sleep') { v[14] = p.x > 0 === (Math.cos(p.h) > 0) ? 0.35 : -0.35; v[15] = 0.50 + 0.04 * Math.sin(t * 0.9 + s) + 0.02 * Math.sin(t * 5.1) * calm; }
      else if (p.how === 'bag') { v[3] = -0.30 + br; v[7] = -0.27 + br; v[8] = v[10] = -0.03; v[9] = 1.68; v[11] = 1.64; }      // (a hand on each side of it)
      else if (p.how === 'talk') { v[14] = p.to * (0.62 + 0.10 * Math.sin(t * 0.6 + s * 5)); v[13] = p.to * 0.12; v[15] = 0.03 + 0.05 * Math.max(0, Math.sin(t * 2.3 + s * 12)) * SM(0.1, 0.4, Math.sin(t * 0.37 + s * 6)); { const g = SM(0.1, 0.4, Math.sin(t * 0.37 + s * 6)) * (0.6 + 0.4 * Math.sin(t * 1.9 + s)); v[3] = lerp(v[3], 0.46, g); v[9] = lerp(v[9], 1.51, g); } }
    } else {
      const w = Math.sin(t * 0.9 + s * 8) * 0.02 * calm; v[0] = 0.04 + w; v[1] = 0.10 + Math.max(0, w); v[2] = v[1] - v[0]; v[4] = -0.03 - w; v[5] = 0.08 + Math.max(0, -w); v[6] = v[5] - v[4]; v[3] = 0.03 + br; v[7] = 0.03 + br; v[8] = 0.12; v[10] = 0.12; v[9] = 0.25; v[11] = 0.22; y = -0.004; roll *= 0.8;
      if (p.how === 'strap') { v[3] = 2.16 + 0.03 * Math.sin(t * 1.1 + s); v[8] = 0.12; v[9] = 0.62; } else if (p.how === 'pole') { v[3] = 0.74; v[8] = 0.03; v[9] = 1.16; } else if (p.how === 'phone') { v[3] = 0.56; v[8] = 0.02; v[9] = 1.58; v[15] = 0.40; v[14] *= 0.3; if (p.also) { v[7] = 2.40; v[10] = 0.10; v[11] = 0.74; } }
    }
    if (p.me) { v[14] = clamp(gaze.x, -1.25, 1.25) * 0.85; v[13] = clamp(gaze.x, -1.4, 1.4) * 0.14; v[15] = clamp(-gaze.y, -0.5, 0.5); } else if (p.how === 'still') v[14] *= 0.4; p.m.copy(_a.makeTranslation(p.x, p.y + y, p.z)).multiply(_b.makeRotationY(p.h)).multiply(_m.makeRotationZ(-roll)); const b = p.fit.build * 0.985; p.m.multiply(_m.makeScale(b, p.sit ? 1 : p.fit.build * (p.fit.f ? 0.95 : 1), b));
  }
  // the same in all the numbers of a figure (AVATAR.MOVE, 49_avatar_move.js), from those above: how people sit in a train, what each of them does meanwhile, and eyes that blink and look about
  function live(p, t, a, l) {
    const F = p.fig || (p.fig = { v: new Float32Array(48), hip: new THREE.Matrix4(), c: { smile: 0.1 }, tall: 1 }), V = F.v, o = p.v, s = p.r, w = o.who, br = Math.sin(t * 1.45 + s * 9) * 0.012, f = Math.cos(p.h), g = Math.sin(p.h), ah = a * f + l * g, al = l * f - a * g, dt = clamp(t - (F.t === undefined ? t : F.t), 0, 0.1), side = p.x > 0 === f > 0 ? 1 : -1; F.t = t; F.c.smile = w.smile;
    const phone = (up, out) => { V[3] = up + br; V[8] = out; V[9] = 1.70 + 0.02 * Math.sin(t * 2.1 + s * 7); V[24] = -1.25; V[26] = 0; V[28] = 0.45; V[18] = 0.27; V[15] = 0.44 - 0.26 * SM(0.80, 0.94, Math.sin(t * 0.17 + s * 20)); V[14] *= 0.25; };
    if (p.sit) {
      AVATAR.MOVE.sit(F, 'train', t, { seed: Math.floor(s * 9000) + 3, sway: clamp(-al * 0.030, -0.09, 0.09), high: 0.41 }); V[12] += clamp(-ah * 0.035, -0.10, 0.08);
      if (p.how === 'phone') phone(0.36, 0.03); else if (p.how === 'window') { V[14] = side * (0.80 + 0.14 * Math.sin(t * 0.25 + s * 9)); V[13] += side * 0.14; V[15] = 0.02; } else if (p.how === 'sleep') { V[14] = side * 0.22; V[20] = side * 0.16; V[15] = 0.44 + 0.04 * Math.sin(t * 0.9 + s) + 0.02 * Math.sin(t * 5.1) * calm; V[22] = 1; V[30] = V[31] = 0; }
      else if (p.how === 'bag') { for (const i of [3, 7, 8, 9, 10, 11]) V[i] = o[i]; V[24] = V[25] = 0.35; V[26] = V[27] = 0; V[28] = V[29] = 0.1; V[18] = V[19] = 0.32; } else if (p.how === 'talk') { V[14] = o[14]; V[13] += o[13]; V[15] = o[15]; } else V[14] *= 0.7;
      const k = (p.fit.f ? 0.955 : 1) * (0.97 + 0.06 * p.q), b = k * (0.97 + 0.03 * p.fit.build); p.m.copy(_a.makeTranslation(p.x + g * 0.035, p.y + 0.41, p.z + f * 0.035)).multiply(_b.makeRotationY(p.h)).multiply(_m.makeScale(b, k, b));
    } else {
      V.fill(0); for (let i = 0; i < 16; i++) V[i] = o[i]; V[38] = 0.5 + br * 30; V[18] = V[19] = 0.22; V[24] = V[25] = 0.35; F.hip.identity(); if (AVATAR.face.live) AVATAR.face.live(F, dt, t); if (p.how === 'strap') { V[18] = 0.85; V[24] = 0; } else if (p.how === 'pole') { V[18] = 0.80; V[24] = 0.10; } else if (p.how === 'phone') { phone(0.38, 0.05); if (p.also) V[19] = 0.85; }
    } V[23] = w.smile;
  }
  // the player themselves, as they are (49_avatar.js): nobody sees them but the mirror
  let self = null; function myself() {
    if (self) return self; self = new AVATAR.Figure(G); const at = { uCabM: { value: self.root.matrix } }; for (const k in self.mesh) { const m = self.mesh[k], q = self.mats[k]; q.defines = Object.assign({}, q.defines, { CAB_AT: '' }); delete q.defines.LAMP_DIR; inside(q, Object.assign({}, HV[0], at), false); m.layers.set(SIT); m.castShadow = false; } self.show(false); return self;
  }
  function everybody(t, a, l) {
    const S = troupe.see, R = troupe.mirror; if (!sets.near && !S) return; const lo = POST.Q.level < 2, hi = POST.Q.level > 2; for (const k in sets) sets[k].n = 0; if (S) { S.begin(); R.begin(); }
    for (const p of FOLK) { hold(p, t, a, l); const e = p.m.elements, d = Math.hypot(e[12] - eye.x, e[14] - eye.z); if (p.me) { const yes = U.uCabK.value.y > 6 || U.uCabK.value.x < 0.4, f = myself(); f.show(yes && !!f.made); if (yes && f.made) { const o = { look: clamp(gaze.x, -1.25, 1.25) * 0.85, sway: clamp(-l * 0.03, -0.1, 0.1) }; if (f.sit) f.sit('train', t, o); else AVATAR.MOVE.sit(f, 'train', t, o); f.v[15] += clamp(-gaze.y, -0.5, 0.5) * 0.7; f.at(p.x, eye.y - 0.825 * (f.tall || 1), p.z - 0.06, 0); if (!f.sit && f.hip) f.root.matrix.multiply(f.hip); } continue; }
      if (S) { const w = p.v.who; if (!w || !w.lots && !G.parent || !PEOPLE.ready(w)) continue; live(p, t, a, l); PEOPLE.close(w, d); const q = (d < 3.6 ? 0 : d < 8 ? 1 : 2) + (lo ? 1 : 0), i = S.row(p.m.elements, p.fig.v, w, p.fig.hip), j = R.row(p.m.elements, p.fig.v, w, p.fig.hip); for (const L of w.lots) { S.put(L, q, i); S.cast(L, 2, i); R.put(L, q + 1, j); } continue; }      // (the pieces they are made of are made with everybody else's behind the loading screen, not here)
      if (d < 3.4 && hi && sets.near.n < sets.near.cap) { put(sets.near, e, p.v); put(sets.mirror, e, p.v); } else put(d < (lo ? 3 : 7) ? sets.mid : sets.far, e, p.v); put(sets.shade, e, p.v); }
    for (const k in sets) { const s = sets[k]; s.m.count = s.n; s.m.visible = s.n > 0; s.m.instanceMatrix.updateRange.count = s.n * 16; s.m.instanceMatrix.needsUpdate = true; s.V.updateRange.count = s.n * 24; s.V.needsUpdate = true; } if (S) { S.end(); R.end(); }
  }

  // ----------------------------------------------------------------------------- put together
  const HV = [0, 1].map(i => ({ uCabH: { value: new THREE.Vector4(0, 0, 0, 1 - i) }, uCabS: { value: new THREE.Vector4() } })), far = new THREE.Group(); far.matrixAutoUpdate = false;
  const _a = new THREE.Matrix4(), _b = new THREE.Matrix4();
  function bendTo(a) { HV[0].uCabH.value.z = a; HV[1].uCabH.value.z = -a; far.matrix.makeTranslation(0, 0, JOINT).multiply(_a.makeRotationY(Math.PI + a)).multiply(_b.makeTranslation(0, 0, -JOINT)); far.matrixWorldNeedsUpdate = true; }
  const led = { c: null, tex: null, to: '', text: '' };
  function sign(s) {      // orange lamps on black; the lower part of the sheet is plain light in a few colors, for lamps
    if (led.text === s) return; led.text = s; const g = led.c.getContext('2d'); g.fillStyle = '#070503'; g.fillRect(0, 0, 1024, 128); g.font = '700 74px Overpass,system-ui,sans-serif'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillStyle = '#ffa52a'; g.fillText(s, 512, 62, 990); g.fillStyle = 'rgba(0,0,0,0.42)'; for (let x = 0; x < 1024; x += 6) g.fillRect(x, 0, 1.7, 124); for (let y = 0; y < 124; y += 6) g.fillRect(0, y, 1024, 1.7);
    ['#fffaf0', '#28d070', '#ffb020', '#ff3020'].forEach((c, i) => { g.fillStyle = c; g.fillRect(i * 26.6, 200, 26.6, 56); }); led.tex.needsUpdate = true;
  }
  function hull() {      // what throws the car's shadow, on the ground outside and through its windows on the seats: roof, walls with their openings, seats
    const S = new PB(), c = C(0xffffff), b = (x, y, z, w, h, d) => S.box(x, y, z, w, h, d, 0, c); b(0, 2.86, 0.9, 2.5, 0.42, 10.7); b(0, -0.12, 1.4, 2.5, 0.2, 11.7); b(0, 1.3, -4.52, 2.5, 2.7, 0.08); for (const sg of [-1, 1]) { b(sg * 1.275, 0.52, 0.62, 0.05, 1.08, 3.9); b(sg * 1.275, 0.52, -3.65, 0.05, 1.08, 1.5); b(sg * 1.275, 0.52, 5.16, 0.05, 1.08, 2.0); b(sg * 1.275, 2.45, 0.9, 0.05, 0.40, 10.7); for (const z of [-2.84, -1.40, 0.20, 1.82, 2.64, 4.08, 5.06, -4.40]) b(sg * 1.27, 1.65, z, 0.05, 1.2, 0.07); b(sg * 1.27, 1.3, 6.6, 0.05, 2.7, 1.3); }
    for (const [x, z, f, y] of made.h.seats) { b(x, y + 0.42, z + f * 0.24, 0.38, 0.05, 0.42); S.box(x, y + 0.78, z - f * 0.03, 0.38, 0.58, 0.05, 0, c, f * -0.18); } return S.geom(true);
  }
  function bag() {      // a backpack, its foot at y 0, its back toward -z
    const S = new PB('cloth'), w = C(0xffffff), d = C(0x4a4d52), k = C(0x15171a), L = [[0, 0.128, 0.060], [0.012, 0.146, 0.076], [0.06, 0.152, 0.084], [0.20, 0.150, 0.082], [0.28, 0.140, 0.074], [0.335, 0.112, 0.056], [0.362, 0.060, 0.030], [0.366, 0, 0]]; S.mk = (S.mk & 0xffff) >>> 0;
    const oval = (a, b, y, n = 20) => { const P = []; for (let i = 0; i < n; i++) { const t = i / n * 6.2831853, c = Math.cos(t), s = Math.sin(t), e = Math.pow(Math.pow(Math.abs(c), 3.4) + Math.pow(Math.abs(s), 3.4), -1 / 3.4); P.push([a * c * e, y, b * s * e]); } return P; }, put3 = (P, c, o) => { const n = P.length, m = P[0].length; S.net(P, P.map((q, i) => q.map((p, j) => { const a = P[Math.max(0, i - 1)][j], b = P[Math.min(n - 1, i + 1)][j], e = q[(j + m - 1) % m], f = q[(j + 1) % m]; let v = cross([b[0] - a[0], b[1] - a[1], b[2] - a[2]], [f[0] - e[0], f[1] - e[1], f[2] - e[2]]); if (Math.hypot(...v) < 1e-9) v = [0, 1, 0]; v = unit(v); return v[0] * (p[0] - o[0]) + v[1] * (p[1] - o[1]) + v[2] * (p[2] - o[2]) < 0 ? v.map(q => -q) : v; })), c, true); };
    put3(L.map(([y, a, b]) => oval(a || 0.001, b || 0.001, y)), w, [0, 0.17, 0]); put3([[0.035, 0.100, 0.018], [0.045, 0.110, 0.034], [0.15, 0.112, 0.036], [0.185, 0.100, 0.026], [0.195, 0.090, 0.004]].map(([y, a, b]) => oval(a, b, y).map(p => [p[0], p[1], p[2] + 0.078])), w, [0, 0.11, 0.078]);
    S.pipe([[-0.140, 0.215, 0.050], [-0.10, 0.285, 0.074], [0, 0.318, 0.070], [0.10, 0.285, 0.074], [0.140, 0.215, 0.050]], 0.0035, k, 4); S.pipe([[-0.108, 0.178, 0.104], [0, 0.186, 0.112], [0.108, 0.178, 0.104]], 0.003, k, 4); S.pipe([[-0.035, 0.352, -0.010], [-0.030, 0.392, -0.014], [0.030, 0.392, -0.014], [0.035, 0.352, -0.010]], 0.007, d, 6); for (const s of [-1, 1]) S.pipe([[s * 0.055, 0.335, -0.050], [s * 0.075, 0.30, -0.098], [s * 0.085, 0.17, -0.104], [s * 0.095, 0.05, -0.080]], 0.0115, d, 6); return S.geom(true);
  }
  const BAGS = [0x4a5563, 0x9a3b34, 0x3c7568, 0xa5926c, 0x46608f, 0x70767c, 0x8a5a78], bagAt = (x, y, z, h, n) => { const m = made.bags, i = m.count; if (i >= 16) return; m.setMatrixAt(i, _m.makeRotationY(h).setPosition(x, y, z)); m.setColorAt(i, col(BAGS[n % BAGS.length])); m.count = i + 1; m.instanceMatrix.needsUpdate = true; if (m.instanceColor) m.instanceColor.needsUpdate = true; };
  function make() {
    if (made) return made; const h = half(); led.c = mkCanvas(1024, 256); led.tex = texFrom(led.c, { aniso: 8 }); sign('2 Line'); const map = print();
    const solid = i => inside(solidMat(), HV[i], true, WEAVE), paper = i => inside(std({ map, roughness: 0.42, alphaTest: 0.35, side: THREE.DoubleSide }), HV[i], true), lamp = i => { const m = new THREE.MeshBasicMaterial({ map: led.tex, toneMapped: false, fog: false, side: THREE.DoubleSide, color: new THREE.Color(1.7, 1.7, 1.7) }); m.onBeforeCompile = sh => { withGU(sh); Object.assign(sh.uniforms, HV[i]); sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\n' + MOVES).replace('#include <begin_vertex>', '#include <begin_vertex>\n transformed = cabMove( transformed );'); }; m.customProgramCacheKey = () => 'cabin lamp'; return m; };
    const bags = new THREE.InstancedMesh(bag(), inside(solidMat(), HV[0], false), 16); bags.frustumCulled = false; bags.receiveShadow = true; bags.layers.enable(SIT); for (let i = 0; i < 16; i++) bags.setColorAt(i, col(0xffffff)); bags.count = 0;      // (their colors first: there are as many as it counts)
    made = { h, map, bags }; G.add(far); G.add(bags); const shade = hull(); [G, far].forEach((P, i) => {
      for (const [geo, mat] of [[h.solid, solid(i)], [h.print, paper(i)], [h.lit, lamp(i)]]) { const m = new THREE.Mesh(geo, mat); m.castShadow = false; m.receiveShadow = true; m.layers.enable(SIT); P.add(m); }
      const p = new THREE.Mesh(h.glass, glassMat(HV[i])), q = new THREE.Mesh(h.glass, glassMat(HV[i], true)), s = new THREE.Mesh(shade, SHADE_ONLY); p.renderOrder = 30; if (!i) p.onBeforeRender = mirror; q.layers.set(SIT); s.castShadow = true; P.add(p, q, s);
    });
    for (const l of [sunLight, sunFar, hemi]) l.layers.enable(SIT); mir.cam.layers.set(SIT);
    if (PEOPLE.on) company(); else {
    const M = MAN.mat.clone(); M.defines = Object.assign({}, MAN.mat.defines); delete M.defines.LAMP_DIR; M.onBeforeCompile = MAN.mat.onBeforeCompile; M.customProgramCacheKey = MAN.mat.customProgramCacheKey; inside(M, HV[0], false, '', 'both');
    sets.near = crowd(MAN.geo(2), M, 8, [0]); sets.mid = crowd(MAN.geo(1), M, 24, [0, SIT]); sets.far = crowd(MAN.geo(0), M, 32, [0, SIT]); sets.mirror = crowd(MAN.geo(1), M, 9, [SIT]); sets.shade = crowd(MAN.geo(0), SHADE_ONLY, 48, [0], true); }
    bendTo(0); for (const s of [10, 17, 3]) dress({ to: 'Bellevue Downtown', seed: s, plain: true }); return made;      // (three companies take turns, trip by trip: 88_ride.js. All of them are known from now on, so that their clothes are made behind the loading screen. plain: the player's own are not needed for that)
  }
  function see(cam, yaw = eye.yaw, pitch = eye.pitch) {
    G.updateWorldMatrix(true, false); const M = G.matrixWorld, p = new THREE.Vector3(eye.x, eye.y, eye.z).applyMatrix4(M), d = new THREE.Vector3(Math.sin(yaw) * Math.cos(pitch), Math.sin(pitch), Math.cos(yaw) * Math.cos(pitch)).transformDirection(M), u = new THREE.Vector3(0, 1, 0).transformDirection(M); cam.position.copy(p); cam.quaternion.setFromRotationMatrix(_a.lookAt(p, d.add(p), u));
  }
  let lampY = 2; NIGHT.hooks.push(t => { lampY = t.night >= 1 ? 6.4 : t.night > 0 ? 3.6 : 2.0; U.uCabK.value.y = lampY; });
  function dress(o) {
    make(); led.to = o.to; sign('2 Line  ' + o.to); const seed = 'cab' + (o.seed || 0) % 21, r = mulberry(1 + Math.floor(hashStr(seed) * 1e9)); FOLK.length = 0; let k = 0;
    const HOWS = ['phone', 'bag', 'still', 'phone', 'sleep', 'window', 'bag', 'phone'], seats = []; made.bags.count = 0; [0, 1].forEach(i => made.h.seats.forEach(([x, z, f, y]) => seats.push(i ? { x: -x, z: 2 * JOINT - z, f: -f, y, i } : { x, z, f, y, i })));
    for (const s of seats) {      // nobody beside the player, nor in the window seat ahead of them: that would be all they saw
      if (!s.i && s.x > 0 && s.f > 0 && (s.z > 0 && s.z < 1.5)) continue; const near = !s.i && s.z > -1 && s.z < 2.6; if (r() > (near ? 0.42 : 0.36)) continue; const p = person(seed + k++, { sit: true, how: HOWS[Math.floor(r() * 8)], x: s.x, z: s.z + s.f * 0.165, y: s.y, h: s.f > 0 ? 0 : Math.PI, back: !s.i && s.f > 0 && s.z > 1, near: !s.i }); if (p.how === 'bag') bagAt(p.x, p.y + 0.575, p.z + s.f * 0.262, p.h, Math.floor(r() * 7));
    }
    person(seed + 'a', { how: 'phone', also: 0, near: true, x: 0.92, z: 2.98, y: 0, h: -1.2 }); person(seed + 'b', { how: 'pole', near: true, x: -0.36, z: 3.06, y: 0, h: 0.62 }); person(seed + 'c', { how: 'strap', near: true, x: -0.14, z: 1.42, y: 0, h: -1.45 }); if (r() < 0.6) person(seed + 'd', { how: 'pole', x: 0.36, z: -2.02, y: 0, h: -1.8 });
    bagAt(0.99, 0.672, 1.11 + 0.20, Math.PI * 0.94, 2 + Math.floor(r() * 3));      // (somebody's things are on the seat ahead)
    person('me', { me: true, sit: true, how: 'still', x: eye.x, z: eye.z + 0.07, y: eye.y - 1.235, h: 0, look: SAGA.CAST.You.look, fit: { up: 2, low: 0, car: 0, hand: 0 } }); const f = myself(); if (!o.plain) f.dress(AVATAR.me); everybody(0, 0, 0);
  }
  function doors(k, side) { const a = HV[0].uCabH.value, b = HV[1].uCabH.value; if (side !== -1) a.x = b.y = k; if (side !== 1) a.y = b.x = k; }
  const sw = { z: 0, vz: 0, x: 0, vx: 0, a: 0, l: 0, b: 0, t: 0, lamp: 0 };
  // one picture on. v: speed; a: how hard it pulls ahead (+) or brakes; lean: how hard it pulls to the right (+) in a curve (m/s/s); dark: 0 in the open, 1 in a tunnel; bend: how far the car is bent at its joint (radians, + to the right; reckoned from v and lean if left out);
  // lamp: how far ahead the next lamp on the tunnel's wall is (m; they are 7 m apart. If it is left out they go by all the same)
  function update(dt, o) {
    if (!made) return; const v = o.v || 0, a = o.a || 0, l = o.lean || 0, dk = clamp(o.dark || 0, 0, 1), k = Math.min(1, dt * 5); sw.t += dt; sw.a += (a - sw.a) * k; sw.l += (l - sw.l) * k; calm = clamp(v / 12, 0, 1);
    for (let n = Math.max(1, Math.ceil(dt / 0.02)), h = dt / n, i = 0; i < n; i++) { sw.vz += (-33 * (sw.z + clamp(a / 9.8, -0.3, 0.3)) - 2.2 * sw.vz) * h; sw.z += sw.vz * h; sw.vx += (-33 * (sw.x + clamp(l / 9.8, -0.3, 0.3)) - 2.2 * sw.vx) * h; sw.x += sw.vx * h; }
    const S = HV[0].uCabS.value.set(sw.z, sw.x, 0.030 * calm, sw.t); HV[1].uCabS.value.set(-S.x, -S.y, S.z, S.w); const b = o.bend !== undefined ? o.bend : l / Math.max(v * v, 16) * 9.5; sw.b += (clamp(b, -0.16, 0.16) - sw.b) * Math.min(1, dt * 3); bendTo(sw.b);
    sw.lamp = o.lamp !== undefined ? o.lamp : ((sw.lamp - v * dt) % 7 + 7) % 7; const K = U.uCabK.value, e = renderer.toneMappingExposure; K.x = 1 - dk; K.y = lerp(lampY, 6.4 * 1.78 / e, dk); U.uCabP.value.set(sw.lamp, 7, 3.2 * SM(0.5, 1, dk) * 1.78 / e, 0); everybody(sw.t, sw.a, sw.l);
  }
  return { get G() { return made ? G : null; }, eye, make, see, dress, doors, update, bendTo, U, sets, FOLK, get made() { return made; } };
})();
