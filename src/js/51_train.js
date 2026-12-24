// =====================================================================================
// The train of the light railway: half a car, with its nose at one end and the bellows to the other half at the other. Four of them make a train
// (52_railway.js moves it). The body is one smooth skin; paint, windows, doors, lamps and the signs are worked out per dot from where on it a dot lies,
// and behind the windows is a lit car with people in it. Heights are above the top of the rail.
//   TRAIN.half() -> { g: the half car, U: { uLead: 1 it goes ahead (white lamps), -1 it comes last (red), 0 neither; uDoor: how far the doors are open; uSide: on which side (1 its right, -1 its left, 0 both); uDest: which sign is up } }
// =====================================================================================
const TRAIN = (() => {
  const HL = 14.3, Z0 = -HL / 2, ZN = HL / 2, ZB = Z0 + 0.38, Z1 = 4.3; let made = null;
  const SIDE = [[1.08, 0.30], [1.19, 0.36], [1.262, 0.52], [1.305, 0.75], [1.325, 1.05], [1.325, 1.45], [1.322, 1.90], [1.308, 2.35], [1.272, 2.75], [1.222, 3.00], [1.142, 3.20], [1.02, 3.36], [0.84, 3.48], [0.60, 3.56], [0.30, 3.595], [0, 3.60]];      // the outline of the body, from the skirt up to the middle of the roof: [half as wide, how high]
  const reach = pchip([[0.30, ZN - 0.50], [0.55, ZN - 0.20], [0.85, ZN - 0.05], [1.2, ZN], [1.5, ZN - 0.03], [1.8, ZN - 0.14], [2.3, ZN - 0.46], [2.8, ZN - 0.92], [3.1, ZN - 1.28], [3.36, ZN - 1.80], [3.50, ZN - 2.25], [3.60, ZN - 2.70]]), blunt = pchip([[0.30, 3.2], [1.3, 3.1], [2.0, 2.7], [3.0, 2.5], [3.6, 2.2]]);

  // ---- the skin: rows up the outline, each running from the back along one side, round the nose and back along the other
  function skin() {
    const M = 18, P = [], I = [], row = SIDE.map(([x, y]) => { const zf = reach(y), e = 2 / blunt(y), L = [[x, y, ZB], [x, y, Z1 - 1.5]]; for (let j = 0; j <= M; j++) { const a = Math.pow(j / M, 1.25) * Math.PI / 2; L.push([x * Math.pow(Math.max(0, Math.cos(a)), e), y, Z1 + (zf - Z1) * Math.pow(Math.sin(a), e)]); } for (let j = L.length - 2; j >= 0; j--) L.push([-L[j][0], y, L[j][2]]); return L; });
    const m = row[0].length; for (const L of row) for (const q of L) P.push(...q); for (let i = 0; i + 1 < row.length; i++) for (let j = 0; j + 1 < m; j++) { const a = i * m + j, b = a + 1, c = a + m, d = c + 1; I.push(a, c, b, b, c, d); }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setIndex(I); g.computeVertexNormals(); const N = g.attributes.normal; for (let j = 0; j < m; j++) { const i = (row.length - 1) * m + j; N.setXYZ(i, 0, 1, 0); } return g;
  }

  // ---- what is behind the windows and written on the outside. From the top of the sheet: people sitting, people standing (eight meters of each, two high), the signs, and other people sitting
  function sheet() {
    const W = 2048, H = 1280, K = BAKE < 1 ? 1 : 2, c = mkCanvas(W, H * K), g = c.getContext('2d'), r = mulberry(5511), any = a => a[Math.floor(r() * a.length)]; g.scale(1, K);
    const TOPS = ['#2e3a4c', '#8a3b34', '#cfcabd', '#3f5a48', '#b78a3e', '#1f1f22', '#5a4a6a', '#40637a', '#a85c6c'], SK = ['#e0b596', '#c68f68', '#8a5a3c', '#f0cbb0', '#6b4530'], HR = ['#2a1d14', '#5a3c22', '#111', '#a87c48', '#8a8a88', '#3a1c14'];
    const body = (x, y, k, stand) => {      // x, y: the chin; k: dots to a meter
      const top = any(TOPS), sk = any(SK), hr = any(HR), w = (0.21 + r() * 0.03) * k; g.fillStyle = top; g.beginPath(); g.moveTo(x - w, y + 0.70 * k); g.quadraticCurveTo(x - w * 1.08, y + 0.14 * k, x - w * 0.45, y + 0.075 * k); g.lineTo(x + w * 0.45, y + 0.075 * k); g.quadraticCurveTo(x + w * 1.08, y + 0.14 * k, x + w, y + 0.70 * k); g.fill(); if (stand) { g.fillStyle = any(['#22262e', '#39404c', '#5a4d40']); g.fillRect(x - w * 0.8, y + 0.62 * k, w * 1.6, 0.9 * k); }
      g.fillStyle = sk; g.fillRect(x - 0.045 * k, y - 0.02 * k, 0.09 * k, 0.11 * k); g.beginPath(); g.ellipse(x, y - 0.10 * k, 0.082 * k, 0.115 * k, 0, 0, 7); g.fill(); g.fillStyle = hr; g.beginPath(); g.ellipse(x, y - 0.135 * k, 0.095 * k, 0.105 * k, 0, Math.PI * 0.98, Math.PI * 2.02); g.fill(); if (r() < 0.4) { g.fillRect(x - 0.095 * k, y - 0.14 * k, 0.04 * k, 0.2 * k); g.fillRect(x + 0.055 * k, y - 0.14 * k, 0.04 * k, 0.2 * k); }
      if (stand && r() < 0.6) { g.strokeStyle = top; g.lineWidth = 0.085 * k; g.lineCap = 'round'; const s = r() < 0.5 ? -1 : 1; g.beginPath(); g.moveTo(x + s * w * 0.85, y + 0.16 * k); g.lineTo(x + s * w * 1.5, y - 0.05 * k); g.stroke(); g.strokeStyle = sk; g.lineWidth = 0.06 * k; g.beginPath(); g.moveTo(x + s * w * 1.5, y - 0.05 * k); g.lineTo(x + s * w * 1.35, y - 0.30 * k); g.stroke(); }
    };
    const k = 128, F = 256; g.save(); g.scale(2, 1);      // (k dots to a meter; the foot of each picture is its lower edge. The sheet is twice as fine along the car as up it)
    for (const y0 of [0, 1024]) { g.save(); g.translate(0, y0); for (let i = 0; i < 9; i++) { const x = (0.45 + i * 0.86) * k, t = F - 1.36 * k; if (i < 9 && r() < 0.62) body(x + (r() - 0.5) * 6, F - 1.50 * k, k, false); const q = g.createLinearGradient(0, t, 0, F); q.addColorStop(0, '#2f6f86'); q.addColorStop(1, '#1d4656'); g.fillStyle = q; g.beginPath(); g.moveTo(x - 28, F); g.lineTo(x - 28, t + 14); g.quadraticCurveTo(x - 26, t, x - 14, t); g.lineTo(x + 14, t); g.quadraticCurveTo(x + 26, t, x + 28, t + 14); g.lineTo(x + 28, F); g.fill(); g.fillStyle = 'rgba(255,255,255,0.14)'; g.fillRect(x - 22, t + 3, 44, 3); } g.restore(); }
    for (let i = 0; i < 6; i++) if (r() < 0.75) body((0.6 + i * 1.32 + r() * 0.5) * k, 2 * F - 1.70 * k + r() * 12, k, true); g.fillStyle = '#e7b52c'; for (let i = 0; i < 5; i++) g.fillRect((0.35 + i * 1.6) * k, F, 4, F); g.fillRect(0, 2 * F - 1.94 * k, W / 2, 4); g.restore();
    // signs: orange lamps on black
    const led = (y, s, w = 1024) => { g.fillStyle = '#060504'; g.fillRect(0, y, w, 96); g.fillStyle = '#ffae2b'; g.font = '700 70px Overpass,system-ui,sans-serif'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(s, w / 2, y + 52, w - 40); g.fillStyle = 'rgba(0,0,0,0.45)'; for (let x = 0; x < w; x += 6) g.fillRect(x, y, 1.6, 96); for (let k = 0; k < 96; k += 6) g.fillRect(0, y + k, w, 1.6); };
    led(528, 'DOWNTOWN REDMOND'); led(640, 'BELLEVUE'); led(752, 'SEATTLE'); g.fillStyle = '#ffffff'; g.font = '800 92px Overpass,system-ui,sans-serif'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.beginPath(); g.arc(1382, 584, 45, 0, 7); g.fill(); g.globalCompositeOperation = 'destination-out'; g.font = '900 78px Overpass,system-ui,sans-serif'; g.fillText('2', 1382, 590); g.globalCompositeOperation = 'source-over'; g.font = '800 92px Overpass,system-ui,sans-serif'; g.textAlign = 'left'; g.fillText('LINE', 1450, 590); g.textAlign = 'center'; g.font = '700 84px Overpass,system-ui,sans-serif'; g.fillText('204', 1200, 696);
    const t = texFrom(c, { aniso: 8 }); if (PRESS) PRESS.LIST.push(t); t.wrapS = THREE.RepeatWrapping; t.premultiplyAlpha = true; 
    // photographs of real people in place of the three rows: 86_rooms.js
    SHOTS.get('rooms', im => { g.setTransform(1, 0, 0, 1, 0, 0); for (const [k, y] of [[0, 0], [1, 256 * K], [2, 1024 * K]]) { g.clearRect(0, y, W, 256 * K); g.drawImage(im, 0, 2048 + k * 512, 2048, 512, 0, y, W, 256 * K); } t.needsUpdate = true; }); return t;
  }

  // ---- the material of the skin (every half has its own, so that each can have its own lamps and doors; they all share one program)
  const IN = { value: new THREE.Vector4(1, 0, 0, 0) };      // how bright it is inside (the car's own lamps), what daylight adds, what is seen through the far windows
  NIGHT.hooks.push(t => { const n = t.night; IN.value.set(n >= 1 ? 0.62 : n > 0 ? 0.55 : 0.34, n >= 1 ? 0 : n > 0 ? 0.10 : 0.32, n >= 1 ? 0.006 : n > 0 ? 0.30 : 1.1, n >= 1 ? 0.75 : 1); });
  function skinMat(U, tex) {
    const m = std({ roughness: 0.28, metalness: 0, envMapIntensity: 1.1 });
    m.onBeforeCompile = sh => {
      withGU(sh, true); Object.assign(sh.uniforms, U, { tCar: { value: tex }, tNoise: { value: TX.noise }, uIn: IN }); const V = 'varying vec3 vTP, vTN, vTE;\n';
      sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\n' + V).replace('#include <begin_vertex>', '#include <begin_vertex>\n vTP = position; vTN = normal; vTE = ( cameraPosition - modelMatrix[ 3 ].xyz ) * mat3( modelMatrix );');
      sh.fragmentShader = sh.fragmentShader.replace('#include <common>', '#include <common>\n' + V + `
uniform sampler2D tCar, tNoise; uniform vec4 uIn; uniform float uLead, uDoor, uSide, uDest, uSeed; float sRo = 0.28;
float rb( vec2 q, vec2 c, vec2 h, float r ) { vec2 d = abs( q - c ) - h + r; return length( max( d, 0.0 ) ) + min( max( d.x, d.y ), 0.0 ) - r; }
float on( float d, float w ) { return clamp( 0.5 - d / w, 0.0, 1.0 ); }
// k: 0 the seats by the near windows, 1 the aisle, 2 the seats by the far ones. The two pictures of seats take turns along the car, and across it; the one of the aisle is turned round every other time: so nobody is seen twice in one stretch of windows
vec4 row( vec3 h, float k ) {
 float u = h.z / 8.0 + uSeed + ( k == 1.0 ? 0.37 : 0.0 ), v = clamp( ( h.y - 0.42 ) / 2.0, 0.004, 0.996 ) * 0.2, odd = mod( floor( u ), 2.0 ), n = k == 1.0 ? 1.0 : abs( odd - k * 0.5 ) * 4.0, turn = k == 1.0 && odd > 0.5 ? - 1.0 : 1.0;
 vec4 t = texture2DGradEXT( tCar, vec2( fract( u * turn ), 0.8 - n * 0.2 + v ), vec2( dFdx( u ) * turn, dFdx( v ) ), vec2( dFdy( u ) * turn, dFdy( v ) ) ); t.rgb = pow( max( t.rgb / max( t.a, 0.01 ), 0.0 ), vec3( 2.2 ) ); return t; }
// the inside of the car along the line of sight: ceiling with two rows of lamps, floor, the far wall with its windows, and across it the seats with people in them and people standing
vec3 cabin( vec3 p, vec3 d, float w ) {
 float sx = d.x > 0.0 ? 1.0 : -1.0, dx = max( abs( d.x ), 1e-3 ), tx = ( 1.22 - p.x * sx ) / dx, ty = d.y > 0.0 ? ( 3.02 - p.y ) / max( d.y, 1e-3 ) : ( p.y - 0.42 ) / max( - d.y, 1e-3 ), t = min( tx, ty ); vec3 h = p + d * t, o; float lamp = 0.0;
 if ( ty < tx ) { if ( d.y > 0.0 ) { lamp = smoothstep( 0.15, 0.11, abs( abs( h.x ) - 0.60 ) ); o = vec3( 0.42, 0.43, 0.44 ); } else o = vec3( 0.075, 0.085, 0.10 ) * ( 0.8 + 0.4 * texture2D( tNoise, h.xz ).g ); }
 else { float z = abs( fract( h.z / 1.62 ) - 0.5 ) * 1.62, v = on( max( abs( h.y - 2.20 ) - 0.60, z - 0.74 ), 0.03 ); o = mix( vec3( 0.42, 0.44, 0.45 ), vec3( 0.0 ), v ); o += v * uIn.z * vec3( 0.42, 0.47, 0.52 ) / max( uIn.x, 0.01 ) * 0.5 + v * vec3( 0.105, 0.108, 0.110 ) * ( 0.75 + 0.5 * texture2D( tNoise, h.zy * vec2( 0.31, 0.12 ) ).r + 3.0 * smoothstep( 0.045, 0.015, abs( h.y - 2.62 ) ) );      /* (the far windows: what is outside, and the lit car mirrored in them) */ if ( h.y < 1.55 ) o *= vec3( 0.55, 0.66, 0.72 ); }
 for ( int i = 0; i < 3; i ++ ) { float X = i == 0 ? 0.86 * sx : i == 1 ? 0.0 : - 0.86 * sx, q = ( X - p.x ) / d.x; if ( q <= 0.0 || q > t ) continue; vec4 s = row( p + d * q, float( i == 0 ? 2 : i == 1 ? 1 : 0 ) ); o = mix( o, s.rgb * ( i == 2 ? 0.75 : 1.0 ), s.a ); if ( s.a > 0.5 ) lamp = 0.0; }
 return o * ( uIn.x + uIn.y ) + lamp * vec3( 1.0, 0.98, 0.94 ) * uIn.x * 5.0;
}`)
        .replace('#include <color_fragment>', `
{
 vec3 p = vTP, n = normalize( vTN ), d = normalize( vTP - vTE ); float sg = p.x > 0.0 ? 1.0 : - 1.0, w = max( length( fwidth( p ) ) * 0.8, 1e-3 ), side = step( p.z, 4.42 ), nose = smoothstep( 0.15, 0.4, n.z ), roof = smoothstep( 0.62, 0.80, n.y ); vec2 q = p.zy;
 vec4 na = texture2D( tNoise, q * 0.21 + sg * 0.31 ), nb = texture2D( tNoise, vec2( p.z * 0.9, p.y * 0.12 ) ); vec3 c = vec3( 0.84, 0.86, 0.86 ), e = vec3( 0.0 );
 // paint: white, a dark blue that rises toward the nose with a line of turquoise over it, turquoise again at the back
 float b = 0.92 + 0.72 * smoothstep( 1.2, 6.5, p.z ), t1 = on( p.y - b - 0.12, w ), t0 = on( p.y - b, w ), tail = on( p.z + 6.02 - ( p.y - 1.9 ) * 0.42, w ); vec3 blue = vec3( 0.018, 0.060, 0.155 ), teal = vec3( 0.020, 0.31, 0.36 );
 c = mix( c, teal, tail ); c = mix( c, teal, t1 ); c = mix( c, blue, t0 ); c = mix( c, vec3( 0.46, 0.48, 0.49 ), roof ); c *= mix( 1.0, 0.86 + 0.2 * nb.r, roof ); float gl = 0.0, thru = 0.0; c = mix( c, vec3( 0.035 ), on( p.y - 0.47, w ) );
 if ( abs( n.x ) > 0.3 && p.z < 5.0 ) {
  // the band of windows, with the posts behind it
  float band = on( rb( q, vec2( - 0.78, 2.22 ), vec2( 5.18, 0.64 ), 0.17 ), w ) * side, z = abs( fract( ( p.z + 0.2 ) / 1.62 ) - 0.5 ) * 1.62, pane = on( max( rb( q, vec2( - 0.78, 2.22 ), vec2( 5.10, 0.56 ), 0.13 ), 0.05 - ( 0.81 - z ) ), w ); c = mix( c, vec3( 0.012 ), band ); gl = band; thru = band * pane;
  vec2 num = vec2( ( ( p.z - 3.62 ) * sg ) / 0.62 + 0.5, ( p.y - 1.24 ) / 0.22 + 0.5 ); if ( abs( num.x - 0.5 ) < 0.5 && abs( num.y - 0.5 ) < 0.5 ) c = mix( c, vec3( 0.75 ), texture2D( tCar, vec2( ( 1072.0 + num.x * 256.0 ) / 2048.0, 1.0 - ( 744.0 - num.y * 96.0 ) / 1280.0 ) ).a );
  vec2 nm = vec2( ( ( p.z + 0.10 ) * sg ) / 3.0 + 0.5, ( p.y - 1.24 ) / 0.31 + 0.5 ); if ( abs( nm.x - 0.5 ) < 0.5 && abs( nm.y - 0.5 ) < 0.5 ) c = mix( c, blue, texture2D( tCar, vec2( ( 1032.0 + nm.x * 1008.0 ) / 2048.0, 1.0 - ( 632.0 - nm.y * 96.0 ) / 1280.0 ) ).a );
  // two doors, each of two leaves that move out and aside
  float door = uSide * sg < - 0.5 ? 0.0 : uDoor;      // (only on the side of the platform)
  for ( int k = 0; k < 2; k ++ ) { float zc = k == 0 ? - 3.36 : 2.12; if ( abs( p.z - zc ) > 1.5 ) continue; float z1 = p.z - zc, hole = on( rb( vec2( z1, p.y ), vec2( 0.0, 1.64 ), vec2( 0.68, 1.25 ), 0.07 ), w ), leaf = on( rb( vec2( abs( z1 ), p.y ), vec2( 0.335 + 0.63 * door, 1.64 ), vec2( 0.335, 1.24 ), 0.06 ), w ), la = abs( z1 ) - 0.63 * door;
   float gk = on( abs( rb( vec2( abs( z1 ), p.y ), vec2( 0.335 + 0.63 * door, 1.64 ), vec2( 0.335, 1.24 ), 0.06 ) ) - 0.012, w ), lg = on( rb( vec2( abs( z1 ), p.y ), vec2( 0.35 + 0.63 * door, 1.78 ), vec2( 0.235, 0.98 ), 0.09 ), w ), yl = on( max( abs( la - 0.055 ) - 0.022, abs( p.y - 1.7 ) - 0.85 ), w );
   c = mix( c, vec3( 0.02 ), hole ); gl = mix( gl, 0.0, hole ); thru = mix( thru, 1.0, hole ); c = mix( c, p.y < b ? blue * 1.25 : vec3( 0.78, 0.80, 0.80 ), leaf ); gl = mix( gl, 0.0, leaf ); thru = mix( thru, 0.0, leaf ); c = mix( c, vec3( 0.012 ), max( gk, lg ) ); gl = max( gl, lg ); thru = max( thru, lg ); c = mix( c, vec3( 0.85, 0.52, 0.03 ), yl * leaf ); thru *= 1.0 - yl * leaf;
   e += on( rb( vec2( z1, p.y ), vec2( 0.0, 2.985 ), vec2( 0.26, 0.016 ), 0.01 ), w ) * mix( vec3( 0.10, 0.10, 0.12 ), vec3( 0.10, 2.4, 0.5 ), step( 0.03, door ) ); }
  vec2 sq = vec2( ( ( p.z + 0.62 ) * sg ) / 1.36 + 0.5, ( p.y - 2.70 ) / 0.128 + 0.5 ); if ( abs( sq.x - 0.5 ) < 0.5 && abs( sq.y - 0.5 ) < 0.5 ) { e += pow( texture2D( tCar, vec2( sq.x * 0.5, 1.0 - ( 528.0 + uDest * 112.0 + 96.0 - sq.y * 96.0 ) / 1280.0 ) ).rgb, vec3( 2.2 ) ) * 2.2 * uIn.w; thru = 0.0; }
 }
 // the dark mask of the cab: windscreen, side windows and the sign over them in one
 float yl = 1.63 + 0.20 * smoothstep( 6.9, 5.0, p.z ), yu = 3.28 - 0.06 * smoothstep( 5.6, 4.8, p.z ), back = 4.86 + ( p.y - 1.7 ) * - 0.16, k = 0.22, u1 = back - p.z, u2 = abs( p.y - ( yl + yu ) * 0.5 ) - ( yu - yl ) * 0.5, md = length( max( vec2( u1, u2 ) + k, 0.0 ) ) + min( max( u1, u2 ) + k, 0.0 ) - k, mask = on( md, w ); c = mix( c, vec3( 0.008, 0.009, 0.011 ), mask ); gl = max( gl, mask ); thru *= 1.0 - mask;
 float seam = on( abs( p.z - 4.55 ) - 0.008, w ) * ( 1.0 - mask ) * ( 1.0 - roof ); c *= 1.0 - 0.75 * seam;
 vec2 ds = vec2( 0.5 - p.x / 1.36, ( p.y - 3.02 ) / 0.17 + 0.5 ); if ( p.z > 4.9 && abs( ds.x - 0.5 ) < 0.5 && abs( ds.y - 0.5 ) < 0.5 ) e += pow( texture2D( tCar, vec2( ds.x * 0.5, 1.0 - ( 528.0 + uDest * 112.0 + 96.0 - ds.y * 96.0 ) / 1280.0 ) ).rgb, vec3( 2.2 ) ) * 3.0 * uIn.w;
 if ( p.z > 5.6 ) {      // lamps in the nose: a slanting row on each side, and a small one over the windscreen
  float ax = abs( p.x ), l1 = on( rb( vec2( ax, p.y - 0.22 * ( ax - 0.8 ) ), vec2( 0.80, 1.19 ), vec2( 0.27, 0.062 ), 0.055 ), w ), l2 = on( length( vec2( ax - 0.16, p.y - 3.215 ) ) - 0.035, w ); float cell = 0.72 + 0.28 * step( 0.18, fract( ax / 0.09 ) ); vec3 lc = uLead > 0.5 ? vec3( 5.6, 5.4, 5.0 ) : uLead < - 0.5 ? vec3( 4.2, 0.10, 0.05 ) : vec3( 0.03 ); c = mix( c, vec3( 0.10 ), max( l1, l2 ) ); e += lc * ( l1 * cell + l2 * 0.8 );
  c = mix( c, vec3( 0.03 ), on( rb( vec2( p.x, p.y ), vec2( 0.0, 0.66 ), vec2( 0.52, 0.17 ), 0.10 ), w ) ); c *= 1.0 - 0.6 * on( abs( p.y - 0.94 ) - 0.007, w ) * nose; }
 float dirt = smoothstep( 1.5, 0.45, p.y ) * ( 0.35 + 0.9 * na.r ) + 0.12 * nb.g; c = mix( c, c * 0.72 + vec3( 0.022, 0.019, 0.015 ), clamp( dirt * 0.55, 0.0, 0.7 ) * ( 1.0 - gl ) );
 sRo = mix( mix( 0.24 + 0.18 * dirt, 0.6, roof ), 0.05, gl ); diffuseColor.rgb = c;
 if ( thru > 0.02 ) e += cabin( p, d, w ) * thru * mix( 1.0, 0.66, gl ) * ( 1.0 - 0.75 * pow( 1.0 - clamp( - dot( d, n ), 0.0, 1.0 ), 4.0 ) );
 totalEmissiveRadiance += e;
}`).replace('#include <roughnessmap_fragment>', 'float roughnessFactor = sRo;');
    };
    m.customProgramCacheKey = () => 'train'; return m;
  }

  // ---- everything that is bolted to the skin: what is on the roof, the bogies, the coupler, the bellows
  function kit() {
    const K = new PB('pmetal'), pale = col(0xb9bec1), mid = col(0x7d8388), dk = col(0x2b2f33), blk = col(0x131517), rub = col(0x1c1d1f), cu = col(0x8a5a34);
    // roof: two long fairings, between them the coolers with their fans, the resistors, and cables in a duct
    for (const s of [-1, 1]) { K.as('paint', 0.42).rbox(s * 0.86, 3.60, -1.30, 0.26, 0.30, 8.8, 0, pale, 0.08, 0, s * -0.16); K.as('ribs', 0.5); for (const z of [-4.6, -2.2, 0.4, 2.2]) K.box(s * 0.995, 3.60, z, 0.02, 0.17, 1.5, 0, mid, 0, s * -0.16); }
    const cool = (z, L) => { K.as('paint', 0.4).rbox(0, 3.79, z, 1.34, 0.32, L, 0, pale, 0.07); K.as('ribs', 0.5).box(0, 3.79, z + L / 2 + 0.005, 1.1, 0.2, 0.02, 0, mid); K.box(0, 3.79, z - L / 2 - 0.005, 1.1, 0.2, 0.02, 0, mid); for (const q of [-0.3, 0.3]) { K.as('pmetal').turn(0, 3.94, z + q * L * 0.9, [[0.40, 0], [0.40, 0.035], [0.36, 0.045], [0.35, 0.012]], mid, 20); K.as('mesh').turn(0, 3.952, z + q * L * 0.9, [[0.35, 0], [0.08, 0.02], [0, 0.02]], dk, 20); K.as('matte').turn(0, 3.93, z + q * L * 0.9, [[0.35, 0], [0, 0]], blk, 20); } };
    cool(1.6, 2.3); cool(-1.35, 1.9); K.as('ribs', 0.5).rbox(0, 3.74, -2.95, 1.2, 0.22, 0.9, 0, mid, 0.03); K.as('pmetal').box(0.45, 3.65, -4.6, 0.16, 0.09, 2.2, 0, mid); K.as('paint').rbox(0, 3.68, 3.35, 0.42, 0.10, 0.5, 0, pale, 0.03); K.as('gloss').loft([[0, 3.62, 3.0, 0.05, 0.16], [0, 3.76, 2.94, 0.035, 0.09], [0, 3.82, 2.9, 0, 0]], blk, 10); K.as('pmetal').turn(-0.38, 3.60, 3.0, [[0.05, 0], [0.05, 0.04], [0.11, 0.12]], mid, 10);
    // the current collector: a base on insulators, one long arm up to its knee and a thin one back up to the head with its two strips
    const zp = -5.0, dkr = col(0x5b2620); for (const s of [-1, 1]) { K.as('gloss'); for (const z of [zp - 0.5, zp + 0.5]) K.turn(s * 0.42, 3.58, z, [[0.06, 0], [0.06, 0.03], [0.035, 0.05], [0.06, 0.07], [0.035, 0.09], [0.06, 0.11], [0.03, 0.14]], dkr, 10); K.as('pmetal').box(s * 0.42, 3.74, zp, 0.06, 0.05, 1.3, 0, dk); }
    for (const z of [zp - 0.5, zp + 0.5]) K.box(0, 3.74, z, 0.9, 0.05, 0.06, 0, dk); K.pipe([[0, 3.80, zp - 0.45], [0, 4.42, zp + 0.92]], [0.055, 0.042], dk, 8); K.pipe([[-0.22, 3.78, zp - 0.2], [-0.05, 4.36, zp + 0.86]], 0.014, dk, 5); for (const s of [-1, 1]) K.pipe([[s * 0.05, 4.42, zp + 0.92], [s * 0.40, 5.10, zp - 0.15]], [0.030, 0.022], dk, 7); K.pipe([[-0.42, 5.12, zp - 0.15], [0.42, 5.12, zp - 0.15]], 0.022, dk, 6);
    for (const z of [zp - 0.32, zp + 0.02]) { K.as('pmetal').box(0, 5.185, z, 1.05, 0.03, 0.045, 0, cu); for (const s of [-1, 1]) K.pipe([[s * 0.5, 5.185, z], [s * 0.68, 5.15, z], [s * 0.80, 5.03, z]], 0.016, dk, 5); } for (const s of [-1, 1]) K.box(s * 0.36, 5.15, zp - 0.15, 0.03, 0.03, 0.40, 0, dk);
    // under it: the trucks with their wheels, boxes of equipment, the coupler and a plow
    for (const z of [-3.6, 3.4]) { for (const s of [-1, 1]) { K.as('pmetal').rbox(s * 0.98, 0.40, z, 0.12, 0.22, 2.3, 0, dk, 0.04); for (const q of [-0.92, 0.92]) { K.as('steel', 0.35).add(lathe([[0.335, -0.02], [0.30, 0.0], [0.30, 0.085], [0.20, 0.10], [0.17, 0.06], [0.08, 0.06], [0.07, 0.12], [0, 0.12]], 22), mtx(s * 0.715, 0.30, z + q, 0, 1, 1, 1, 0, -s * Math.PI / 2), mid); K.as('pmetal').rbox(s * 1.02, 0.31, z + q, 0.16, 0.20, 0.24, 0, blk, 0.04); } } K.as('pmetal').box(0, 0.36, z, 1.7, 0.18, 0.5, 0, blk); }
    K.as('pmetal').rbox(0, 0.36, -0.2, 2.0, 0.34, 3.6, 0, blk, 0.05); K.rbox(0, 0.60, ZN + 0.02, 0.34, 0.24, 0.42, 0, dk, 0.05); K.as('steel').rbox(0, 0.60, ZN + 0.20, 0.42, 0.34, 0.10, 0, mid, 0.04); K.as('pmetal').rbox(0, 0.22, ZN - 0.62, 1.9, 0.16, 0.12, 0, blk, 0.03);
    // the back wall, and half of the bellows that join it to the other half of the car
    const ring = (z, k) => { const L = []; for (const [x, y] of SIDE) L.push([x * k, 1.95 + (y - 1.95) * k, z]); for (let i = SIDE.length - 2; i >= 0; i--) L.push([-SIDE[i][0] * k, 1.95 + (SIDE[i][1] - 1.95) * k, z]); return L; }, B = []; for (let i = 0; i <= 8; i++) B.push(ring(ZB - i / 8 * (ZB - Z0 + 0.06), i % 2 ? 0.965 : 0.90)); K.as('rubber'); for (let i = 0; i < 8; i++) K.sheet([B[i], B[i + 1]], rub, [0, 1.95, (B[i][0][2] + B[i + 1][0][2]) / 2]); { const a = ring(ZB + 0.004, 1), b = ring(ZB + 0.004, 0.88); K.as('pmetal'); for (let i = 0; i + 1 < a.length; i++) K.quad(a[i], b[i], b[i + 1], a[i + 1], blk); }
    // cameras where mirrors used to be, and a rain rail over the doors
    for (const s of [-1, 1]) { K.as('gloss').pipe([[s * 1.16, 2.93, 4.92], [s * 1.36, 2.98, 5.02]], 0.018, blk, 6); K.rbox(s * 1.40, 2.97, 5.05, 0.09, 0.09, 0.16, 0, blk, 0.03); K.as('pmetal').box(s * 1.20, 3.10, -0.9, 0.03, 0.02, 9.6, 0, pale, 0, s * -0.5); }
    return K.geom();
  }

  function half() {
    if (!made) made = { skin: skin(), kit: kit(), tex: sheet(), mat: solidMat(), n: 0 }; const U = { uLead: { value: 0 }, uDoor: { value: 0 }, uSide: { value: 0 }, uDest: { value: 0 }, uSeed: { value: hashStr('train' + made.n++) } }, g = new THREE.Group();
    const a = new THREE.Mesh(made.skin, skinMat(U, made.tex)), b = new THREE.Mesh(made.kit, made.mat); for (const o of [a, b]) { o.castShadow = true; o.receiveShadow = true; g.add(o); } g.rotation.order = 'YXZ'; return { g, U };
  }
  return { half, HL, OFF: [-1.5 * HL - 0.08, -0.5 * HL - 0.06, 0.5 * HL + 0.06, 1.5 * HL + 0.08] };      // OFF: how far the middle of each of the four halves is from the middle of a train: the bellows meet, the couplers keep a hand's breadth
})();
