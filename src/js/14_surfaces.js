// =====================================================================================
// Surfaces: asphalt, concrete, brick paving, grass, planks and so on, worked out on the graphics card as the page loads. Each is a
// tile that repeats without a seam, in two textures: map (color; height in the alpha) and nra (normal x, normal y, roughness, shade).
// surfMat() makes a material out of one, laid flat on the ground, that hides the repeat, varies over many meters, and gets wet.
// =====================================================================================
const NOISE_GLSL = `
float hs( vec2 p ) { vec3 q = fract( vec3( p.xyx ) * 0.1031 ); q += dot( q, q.yzx + 33.33 ); return fract( ( q.x + q.y ) * q.z ); }
vec2 hs2( vec2 p ) { vec3 q = fract( vec3( p.xyx ) * vec3( 0.1031, 0.1030, 0.0973 ) ); q += dot( q, q.yzx + 33.33 ); return fract( ( q.xx + q.yz ) * q.zy ); }
float vn( vec2 p, float per ) { vec2 i = floor( p ), f = p - i; f = f * f * f * ( f * ( f * 6.0 - 15.0 ) + 10.0 ); return mix( mix( hs( mod( i, per ) ), hs( mod( i + vec2( 1.0, 0.0 ), per ) ), f.x ), mix( hs( mod( i + vec2( 0.0, 1.0 ), per ) ), hs( mod( i + 1.0, per ) ), f.x ), f.y ); }
float fb( vec2 p, float per ) { float s = 0.0, a = 0.5; for ( int i = 0; i < 5; i ++ ) { s += a * vn( p, per ); p = p * 2.0 + 17.0 * per; per *= 2.0; a *= 0.5; } return s / 0.96875; }
vec4 worj( vec2 p, float per, float j ) { vec2 i = floor( p ), f = p - i; float a = 9.0, b = 9.0; vec2 id = vec2( 0.0 ); for ( int y = -1; y <= 1; y ++ ) for ( int x = -1; x <= 1; x ++ ) { vec2 g = vec2( float( x ), float( y ) ), c = mod( i + g, per ), o = g + 0.5 - 0.5 * j + j * hs2( c + 3.7 ) - f; float d = dot( o, o ); if ( d < a ) { b = a; a = d; id = c; } else if ( d < b ) b = d; } return vec4( sqrt( a ), sqrt( b ), hs( id + 9.1 ), hs( id + 21.7 ) ); }   // to the nearest point of a grid that is jittered by so much, to the second nearest, and two numbers that belong to the nearest
vec4 wor( vec2 p, float per ) { return worj( p, per, 0.7 ); }      // (what is finer than a few dots wants 1.0: anything less leaves a trace of the grid, and in the smaller sizes of the picture, some way off, that shows as a weave)
`;
const TX = (() => {
  const T = {}, half = HDR_OK ? THREE.HalfFloatType : THREE.UnsignedByteType;
  const target = (S, o = {}) => { const r = new THREE.WebGLRenderTarget(S, S, Object.assign({ minFilter: THREE.LinearMipmapLinearFilter, magFilter: THREE.LinearFilter, wrapS: THREE.RepeatWrapping, wrapT: THREE.RepeatWrapping, generateMipmaps: true, depthBuffer: false, stencilBuffer: false, anisotropy: Math.min(o.aniso || 8, MAXANISO) }, o)); return r; };
  // what is still to be drawn, kept until TX.make(): the programs for all of it can be asked for at once then. o: what its uniforms are set to; srgb: how its colors are to be read; done: what follows it
  let jobs = []; const job = (m, r, o = {}, srgb, done) => { jobs.push([m, r, o, srgb, done]); return r.texture; };
  T.make = () => { const L = [...new Set(jobs.map(j => j[0]))]; FSQ.all(L, jobs[0][1]); for (const [m, r, o, srgb, done] of jobs) { for (const k in o) m.uniforms[k].value = o[k]; FSQ.draw(m, r); if (srgb) r.texture.encoding = THREE.sRGBEncoding; if (done) done(); } for (const m of L) m.dispose(); jobs = []; };
  const mN = FSQ.mat(`uniform sampler2D tH; uniform float uS, uB;
void main() { float e = 1.0 / uS, a = texture2D( tH, vU + vec2( e, 0.0 ) ).r, b = texture2D( tH, vU - vec2( e, 0.0 ) ).r, c = texture2D( tH, vU + vec2( 0.0, e ) ).r, d = texture2D( tH, vU - vec2( 0.0, e ) ).r; vec2 q = texture2D( tH, vU ).rg;
 float w = ( texture2D( tH, vU + vec2( 3.0, 0.0 ) * e ).r + texture2D( tH, vU - vec2( 3.0, 0.0 ) * e ).r + texture2D( tH, vU + vec2( 0.0, 3.0 ) * e ).r + texture2D( tH, vU - vec2( 0.0, 3.0 ) * e ).r ) * 0.25;
 vec3 n = normalize( vec3( ( b - a ) * uB, ( d - c ) * uB, 1.0 ) ); gl_FragColor = vec4( n.xy * 0.5 + 0.5, q.g, clamp( 1.0 - ( w - q.r ) * 1.6, 0.35, 1.0 ) ); }`, { tH: { value: null }, uS: { value: 1 }, uB: { value: 1 } });      // a normal map out of heights
  // body: GLSL for void surf( vec2 u, out vec3 col, out float h, out float ro ). u: 0..1 over the tile; col: sRGB; h: height 0..1; ro: roughness. bump: how steep the heights are
  function surface(name, S, bump, body, o = {}) {
    S *= BAKE; bump *= BAKE; const hT = target(S, { type: half, generateMipmaps: false, minFilter: THREE.LinearFilter }), cT = target(S, o), nT = target(S, o);
    const m = FSQ.mat(NOISE_GLSL + 'uniform float uW;' + body + 'void main() { vec3 c; float h, r; surf( vU, c, h, r ); gl_FragColor = uW < 0.5 ? vec4( h, r, 0.0, 1.0 ) : vec4( clamp( c, 0.0, 1.0 ), clamp( h, 0.0, 1.0 ) ); }', { uW: { value: 0 } });
    job(m, hT, { uW: 0 }); job(m, cT, { uW: 1 }, true); job(mN, nT, { tH: hT.texture, uS: S, uB: bump }, false, () => hT.dispose()); return T[name] = { map: cT.texture, nra: nT.texture, bump: bump / BAKE };
  }
  T.surface = surface;
  // ---- clouds of numbers for the shaders to vary things with: r broad and soft, g finer, b cells, a one number per dot
  { const r = target(512); const m = FSQ.mat(NOISE_GLSL + 'void main() { gl_FragColor = vec4( fb( vU * 6.0, 6.0 ), fb( vU * 26.0 + 5.0, 26.0 ), wor( vU * 18.0, 18.0 ).x, hs( floor( vU * 512.0 ) ) ); }', {}); T.noise = job(m, r, {}, false, () => T.at(0, 0, 0));
    let px = null; T.at = (u, v, c) => { if (!px) renderer.readRenderTargetPixels(r, 0, 0, 512, 512, px = new Uint8Array(512 * 512 * 4)); u = u * 512 - 0.5; v = v * 512 - 0.5; const i = Math.floor(u), k = Math.floor(v), a = u - i, b = v - k, q = (x, y) => px[((y & 511) * 512 + (x & 511)) * 4 + c]; return ((q(i, k) * (1 - a) + q(i + 1, k) * a) * (1 - b) + (q(i, k + 1) * (1 - a) + q(i + 1, k + 1) * a) * b) / 255; }; }      // (at: the same numbers for the script; read at once, before there is anything else for the graphics card to finish first)

  surface('asphalt', 1024, 3.4, `
void surf( vec2 u, out vec3 col, out float h, out float ro ) {
 vec4 a = worj( u * 210.0, 210.0, 1.0 ), b = worj( u * 380.0 + 0.5, 380.0, 1.0 ); float n = fb( u * 7.0, 7.0 ), m = fb( u * 31.0 + 3.0, 31.0 ), s = smoothstep( 0.62, 0.18, a.x ) * step( 0.22, a.z ), t = smoothstep( 0.6, 0.2, b.x );
 float g = mix( 0.225, 0.30 + 0.17 * a.w * a.w + 0.05 * a.z, s ); g += 0.04 * t * ( b.z - 0.4 ) + ( n - 0.5 ) * 0.10 + ( m - 0.5 ) * 0.05; if ( a.w > 0.965 && s > 0.5 ) g += 0.15;
 col = vec3( g ) * vec3( 1.0, 0.995, 0.98 ) + vec3( 0.012, 0.006, -0.004 ) * ( a.z - 0.5 ) * s;
 h = 0.35 + 0.38 * s * ( 0.5 + 0.5 * a.w ) + 0.1 * t + 0.18 * ( m - 0.5 ); ro = 0.97 - 0.16 * s * a.z - 0.08 * n;
}`, { aniso: 16 });
  surface('concrete', 1024, 2.6, `
void surf( vec2 u, out vec3 col, out float h, out float ro ) {
 float n = fb( u * 5.0, 5.0 ), m = fb( u * 40.0, 40.0 ), f = vn( u * vec2( 420.0, 60.0 ), 420.0 ), g = hs( floor( u * 1024.0 ) ); vec4 a = wor( u * 90.0, 90.0 ), p = wor( u * 46.0 + 0.3, 46.0 );
 float pit = smoothstep( 0.13, 0.06, p.x ) * step( 0.72, p.z ); float v = 0.63 + ( n - 0.5 ) * 0.20 + ( m - 0.5 ) * 0.10 + ( g - 0.5 ) * 0.045 + ( f - 0.5 ) * 0.03 - 0.2 * pit + 0.035 * step( 0.86, a.z ) * smoothstep( 0.4, 0.2, a.x );
 col = vec3( v ) * vec3( 1.0, 0.985, 0.95 ); h = 0.6 + 0.22 * ( f - 0.5 ) + 0.25 * ( m - 0.5 ) - 0.5 * pit; ro = 0.9 + 0.08 * ( m - 0.5 );
}`, { aniso: 16 });
  surface('paver', 1024, 7.0, `
void surf( vec2 u, out vec3 col, out float h, out float ro ) {
 vec2 q = u * vec2( 8.0, 16.0 ); float row = floor( q.y ); q.x += mod( row, 2.0 ) * 0.5; vec2 id = vec2( mod( floor( q.x ), 8.0 ), row ), f = fract( q ); vec2 e = min( f, 1.0 - f ) * vec2( 128.0, 64.0 );
 float w = ( fb( u * 60.0, 60.0 ) - 0.5 ) * 3.0, d = min( e.x, e.y ) + w, in1 = smoothstep( 1.6, 4.2, d ), t = hs( id + 2.0 ), n = fb( u * 34.0 + id * 3.0, 34.0 ), g = hs( floor( u * 1024.0 ) );
 vec3 b = mix( vec3( 0.55, 0.53, 0.50 ), vec3( 0.70, 0.67, 0.62 ), t ) * ( 0.86 + 0.28 * n ) + ( g - 0.5 ) * 0.05; b += vec3( 0.05, 0.0, -0.04 ) * ( hs( id + 8.0 ) - 0.5 );
 col = mix( vec3( 0.30, 0.285, 0.26 ) * ( 0.8 + 0.4 * n ), b, in1 ); h = mix( 0.12, 0.62 + 0.14 * ( hs( id + 5.0 ) - 0.5 ) + 0.16 * ( n - 0.5 ), smoothstep( 1.0, 7.0, d ) ); ro = mix( 0.98, 0.84, in1 );
}`, { aniso: 16 });
  // ---- bricks: ten to a course, thirty courses to two meters; the height says what is brick and what is mortar (for the showroom alone: the walls out in the streets are photographed, 17_walls.js)
  surface('brick', 512, 2.5, `
void surf( vec2 u, out vec3 col, out float h, out float ro ) {
 vec2 q = u * vec2( 10.0, 30.0 ); float row = floor( q.y ); q.x += mod( row, 2.0 ) * 0.5; vec2 id = vec2( mod( floor( q.x ), 10.0 ), row ), f = fract( q ), e = min( f, 1.0 - f ) * vec2( 203.0, 67.7 );
 float w = ( fb( u * 70.0, 70.0 ) - 0.5 ) * 7.0, in1 = smoothstep( 3.5, 7.5, min( e.x, e.y ) + w ), t = hs( id + 3.0 ), n = fb( u * 46.0 + id * 0.37, 46.0 ), g = hs( floor( u * 1024.0 ) ), dark = step( 0.90, hs( id + 11.0 ) );
 float v = mix( 0.60, 0.94, t ) * ( 0.80 + 0.36 * n ) * ( 1.0 - 0.38 * dark ) + ( g - 0.5 ) * 0.07; col = vec3( mix( 0.74 + ( n - 0.5 ) * 0.25, v, in1 ) ); h = in1 * ( 0.72 + 0.2 * t ) + 0.10 * n; ro = mix( 0.96, 0.84 + 0.1 * n, in1 ); }`);

  surface('grass', 1024, 4.5, `
float blades( vec2 u, float a, float per, float s ) { return vn( vec2( u.x * per, u.y * per ) + vec2( vn( u * a, a ) * s, vn( u * a + 9.0, a ) * s * 2.6 ), per ); }
void surf( vec2 u, out vec3 col, out float h, out float ro ) {
 float n = fb( u * 6.0, 6.0 ), b1 = blades( u, 90.0, 260.0, 7.0 ), b2 = blades( u + 0.37, 60.0, 180.0, 9.0 ), b3 = blades( u.yx + 0.71, 70.0, 220.0, 8.0 ), t = max( max( b1, b2 * 0.95 ), b3 * 0.9 ), m = fb( u * 22.0 + 4.0, 22.0 );
 h = clamp( t * 0.85 + 0.35 * ( m - 0.5 ), 0.0, 1.0 ); vec4 c = wor( u * 26.0, 26.0 ); float dry = smoothstep( 0.55, 0.8, n ) * 0.45, clover = step( 0.86, c.z ) * smoothstep( 0.45, 0.3, c.x );
 vec3 lo = vec3( 0.145, 0.175, 0.075 ), mid = vec3( 0.285, 0.36, 0.13 ), hi = vec3( 0.50, 0.565, 0.25 ); col = mix( mix( lo, mid, smoothstep( 0.25, 0.6, h ) ), hi, smoothstep( 0.62, 0.95, h ) );
 col = mix( col, vec3( 0.52, 0.47, 0.25 ) * ( 0.6 + 0.6 * h ), dry * smoothstep( 0.4, 0.8, b2 ) ); col = mix( col, vec3( 0.20, 0.33, 0.12 ) * ( 0.7 + 0.5 * h ), clover * 0.7 ); col *= 0.88 + 0.24 * m; ro = 0.96 - 0.12 * h;
}`, { aniso: 16 });
  const grit = (name, a, b, cells, bump, extra) => surface(name, 512, bump, `
void surf( vec2 u, out vec3 col, out float h, out float ro ) {
 vec4 a = worj( u * ${cells.toFixed(1)}, ${cells.toFixed(1)}, 1.0 ), b = worj( u * ${(cells * 2).toFixed(1)} + 0.4, ${(cells * 2).toFixed(1)}, 1.0 ); float n = fb( u * 6.0, 6.0 ), m = fb( u * 30.0, 30.0 ), s = smoothstep( 0.62, 0.2, a.x );
 col = mix( vec3( ${a} ), vec3( ${b} ), clamp( a.z * 0.8 + ( n - 0.5 ) * 0.7, 0.0, 1.0 ) ) * ( 0.62 + 0.42 * s + 0.16 * ( b.z - 0.5 ) ) * ( 0.86 + 0.28 * m ); h = 0.2 + 0.6 * s * ( 0.6 + 0.4 * a.w ) + 0.15 * ( m - 0.5 ); ro = 0.93;
 ${extra || ''}
}`);
  grit('gravel', '0.44, 0.42, 0.38', '0.70, 0.67, 0.61', 46, 6); grit('dirt', '0.200, 0.162, 0.128', '0.385, 0.318, 0.250', 40, 6);
  grit('sand', '0.68, 0.60, 0.47', '0.80, 0.73, 0.60', 150, 1.6, 'float w = sin( u.y * 6.2831853 * 9.0 + 2.0 * sin( u.x * 6.2831853 * 2.0 ) + 3.0 * n ); h += 0.12 * w; col *= 1.0 + 0.03 * w;');
  surface('rock', 512, 9, `
void surf( vec2 u, out vec3 col, out float h, out float ro ) {
 vec2 q = u + 0.03 * vec2( fb( u * 9.0, 9.0 ), fb( u * 9.0 + 4.0, 9.0 ) ); vec4 a = wor( q * 5.0, 5.0 ); float e = smoothstep( 0.02, 0.22, a.y - a.x ), n = fb( u * 24.0 + a.z * 7.0, 24.0 ), m = fb( u * 60.0, 60.0 );
 col = mix( vec3( 0.36, 0.36, 0.35 ), vec3( 0.60, 0.58, 0.54 ), a.z ) * ( 0.7 + 0.6 * n ) * mix( 0.30, 1.0, e ); col = mix( col, vec3( 0.23, 0.28, 0.16 ), smoothstep( 0.62, 0.75, fb( u * 7.0 + 2.0, 7.0 ) ) * 0.45 ); h = e * ( 0.55 + 0.2 * a.w ) + 0.3 * ( n - 0.5 ) + 0.1 * ( m - 0.5 ); ro = 0.92;
}`);
  surface('wood', 512, 5, `
void surf( vec2 u, out vec3 col, out float h, out float ro ) {
 float p = floor( u.x * 8.0 ), f = fract( u.x * 8.0 ), t = hs( vec2( p, 3.0 ) ), g = vn( vec2( u.x * 220.0 + p * 7.0, u.y * 9.0 ), 220.0 ), k = vn( vec2( u.x * 70.0, u.y * 4.0 + p * 3.0 ), 70.0 ), n = fb( u * 12.0 + p, 12.0 ), e = min( f, 1.0 - f );
 float gap = smoothstep( 0.035, 0.075, e ), nail = smoothstep( 0.011, 0.007, length( vec2( ( abs( f - 0.5 ) - 0.3 ) / 8.0, fract( u.y * 4.0 ) / 4.0 - 0.03 ) ) );
 col = mix( vec3( 0.42, 0.37, 0.32 ), vec3( 0.60, 0.55, 0.49 ), t ) * ( 0.78 + 0.28 * g + 0.22 * k ) * ( 0.85 + 0.3 * n ); col = mix( vec3( 0.07, 0.06, 0.05 ), col, gap ); col = mix( col, vec3( 0.2, 0.19, 0.18 ), nail ); h = gap * ( 0.6 + 0.25 * g + 0.1 * k ) - 0.2 * nail; ro = 0.86;
}`);
  surface('roof', 512, 2.4, `
void surf( vec2 u, out vec3 col, out float h, out float ro ) {
 float n = fb( u * 5.0, 5.0 ), m = fb( u * 34.0, 34.0 ), g = hs( floor( u * 512.0 ) ), s = abs( fract( u.x * 3.0 ) - 0.5 ), seam = smoothstep( 0.012, 0.004, abs( s - 0.47 ) ); float v = 0.62 + ( n - 0.5 ) * 0.26 + ( m - 0.5 ) * 0.14 + ( g - 0.5 ) * 0.07 - seam * 0.09;
 col = vec3( v ) * vec3( 1.0, 0.99, 0.97 ); h = 0.5 + 0.3 * ( m - 0.5 ) + 0.12 * ( g - 0.5 ) + seam * 0.25; ro = 0.93;
}`);
  surface('shingle', 512, 6, `
void surf( vec2 u, out vec3 col, out float h, out float ro ) {
 vec2 q = u * vec2( 12.0, 20.0 ); float row = floor( q.y ); q.x += hs( vec2( row, 1.0 ) ) * 12.0; vec2 id = vec2( mod( floor( q.x ), 12.0 ), row ), f = fract( q ); float t = hs( id ), n = fb( u * 50.0, 50.0 ), g = hs( floor( u * 512.0 ) ), gap = smoothstep( 0.0, 0.05, min( f.x, 1.0 - f.x ) );
 float lap = smoothstep( 0.0, 0.16, f.y ); col = vec3( 0.40 + 0.26 * t + ( n - 0.5 ) * 0.2 + ( g - 0.5 ) * 0.16 ) * mix( 0.45, 1.0, lap ) * mix( 0.6, 1.0, gap ); h = ( 1.0 - f.y ) * 0.55 + 0.12 * t + 0.1 * ( g - 0.5 ) - 0.15 * ( 1.0 - gap ); ro = 0.95;
}`);
  surface('bark', 256, 8, `
void surf( vec2 u, out vec3 col, out float h, out float ro ) { vec4 a = wor( vec2( u.x * 9.0, u.y * 9.0 ) + vec2( fb( u * 6.0, 6.0 ) * 1.4, 0.0 ), 9.0 ); float n = fb( vec2( u.x * 28.0, u.y * 28.0 ), 28.0 ), r = smoothstep( 0.02, 0.35, a.y - a.x ); h = r * 0.7 + 0.3 * n; col = mix( vec3( 0.14, 0.115, 0.095 ), vec3( 0.44, 0.38, 0.32 ), h ) * ( 0.8 + 0.4 * a.z ); ro = 0.95; }`);
  // ---- road paint: white, worn through in places (alpha)
  { const r = target(512, { aniso: 16 }), m = FSQ.mat(NOISE_GLSL + 'void main() { vec4 a = wor( vU * 120.0, 120.0 ); float n = fb( vU * 9.0, 9.0 ), f = fb( vU * 60.0, 60.0 ), w = n * 0.62 + f * 0.38 + 0.10 * a.w; gl_FragColor = vec4( vec3( 0.90 - 0.10 * n - 0.06 * f ), 1.0 - smoothstep( 0.52, 0.80, w ) * 0.80 ); }', {}); T.paint = job(m, r, {}, true); }
  // ---- what a lane looks like after years of traffic (alpha): oil dripped down its middle, two faint tracks where the wheels run
  { const r = target(256, { aniso: 8, wrapS: THREE.ClampToEdgeWrapping }); const m = FSQ.mat(NOISE_GLSL + 'void main() { float x = vU.x - 0.5, n = fb( vec2( vU.x * 4.0, vU.y * 4.0 ), 4.0 ), f = fb( vU * 24.0, 24.0 ), a = exp( - x * x * 62.0 ) * ( 0.42 + 0.75 * n ) + 0.30 * ( exp( - ( x - 0.29 ) * ( x - 0.29 ) * 170.0 ) + exp( - ( x + 0.29 ) * ( x + 0.29 ) * 170.0 ) ) * ( 0.5 + 0.7 * f ); gl_FragColor = vec4( 1.0, 1.0, 1.0, clamp( a, 0.0, 1.0 ) * smoothstep( 0.5, 0.40, abs( x ) ) ); }', {}); T.lane = job(m, r); }
  // ---- open water: many small waves from about the same quarter, as a normal map
  {
    const r = target(512, { type: half }), rn = mulberry(21); let w = ''; for (let i = 0; i < 26; i++) { const a = 0.6 + (rn() - 0.5) * 2.3, k = 3 + Math.pow(rn(), 1.6) * 26, x = Math.round(Math.cos(a) * k), y = Math.round(Math.sin(a) * k), l = Math.hypot(x, y) || 1; w += `d += vec2( ${x.toFixed(1)}, ${y.toFixed(1)} ) * ${(0.9 / Math.pow(l, 1.35)).toFixed(4)} * wv( ${x.toFixed(1)} * vU.x + ${y.toFixed(1)} * vU.y + ${rn().toFixed(3)} );\n`; }
    const m = FSQ.mat(NOISE_GLSL + 'float wv( float p ) { float s = sin( p * 6.2831853 ); return cos( p * 6.2831853 ) * ( 0.55 + 0.45 * s ); }\nvoid main() { vec2 d = vec2( 0.0 );\n' + w + ' d *= 0.75 + 0.5 * fb( vU * 5.0, 5.0 ); vec3 n = normalize( vec3( - d * 0.17, 1.0 ) ); gl_FragColor = vec4( n * 0.5 + 0.5, 1.0 ); }', {}); T.waterN = job(m, r);
  }
  T.make(); return T;
})();

// A material that lies flat (its normal is up), from one of the surfaces above. o: std() options, and
// s: how the mesh's uv is scaled; turn: whether the tile may be turned (not a paving, whose rows have to line up); far: how much it varies over many meters;
// wet: how readily it gets wet and puddles; tint2: a second color it drifts toward in patches; up: false for a face that stands
// The pattern hangs on the ground of the town, and with a road between two towns (88_roadside.js) on the road's own, so that nothing jumps when the one town is changed for the other. local: false if the
// shader is to know the true place of a dot instead (vGP; so it is without asking when extra makes use of vGP: say local: true there for something that stands along such a road). place: what is done to
// the point the pattern is read at (gq) and to the place in the texture (gu) before either is used
function surfMat(name, o = {}) {
  const S = TX[name], q = Object.assign({ s: 1, turn: true, far: 0.5, wet: 0, bump: 1, tint2: null, up: true, extra: '', pars: '', vpars: '', vert: '', place: '', local: !/vGP/.test((o.extra || '') + (o.pars || '')) }, o), k = {}; for (const i in o) if (!(i in { s: 1, turn: 1, far: 1, wet: 1, bump: 1, tint2: 1, up: 1, extra: 1, pars: 1, vpars: 1, vert: 1, place: 1, local: 1 })) k[i] = o[i];
  const m = std(Object.assign({ map: S.map, roughness: 1, side: THREE.DoubleSide }, k)), U = { tNRA: { value: S.nra }, tNoise: { value: TX.noise }, uTint2: { value: q.tint2 ? C(q.tint2) : new THREE.Color(1, 1, 1) }, uSurf: { value: new THREE.Vector4(q.s, q.far, q.wet, q.bump) } };
  m.userData.surf = U;
  m.onBeforeCompile = sh => {
    withGU(sh, true); Object.assign(sh.uniforms, U);
    sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vGP;\n' + q.vpars).replace('#include <begin_vertex>', '#include <begin_vertex>\n' + q.vert + '\n#ifdef USE_INSTANCING\n vGP = ( modelMatrix * vec4( ( instanceMatrix * vec4( transformed, 1.0 ) ).xyz, ' + (q.local ? '0.0' : '1.0') + ' ) ).xyz;\n#else\n vGP = ( modelMatrix * vec4( transformed, ' + (q.local ? '0.0' : '1.0') + ' ) ).xyz;\n#endif');
    sh.fragmentShader = sh.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vGP; uniform sampler2D tNRA, tNoise; uniform vec3 uTint2; uniform vec4 uSurf; uniform float uWet;\nvec4 gNRA; vec3 gN; float gMir;\n' + q.pars)
      .replace('#include <map_fragment>', `
 vec3 gq = vGP; vec2 gu = vUv * uSurf.x; ${q.place} vec4 far0 = texture2D( tNoise, gq.xz * 0.0061 ), far1 = texture2D( tNoise, gq.zx * 0.031 + 0.4 );
 vec4 tA = texture2D( map, gu ), nA = texture2D( tNRA, gu );
 ${q.turn ? `vec2 gv = vec2( gu.x * 0.7934 - gu.y * 0.6088, gu.x * 0.6088 + gu.y * 0.7934 ) * 0.83 + 0.37; vec4 tB = texture2D( map, gv ), nB = texture2D( tNRA, gv ); float gk = smoothstep( 0.42, 0.58, far1.r + ( tB.a - tA.a ) * 0.35 );
 vec2 nb = nB.xy * 2.0 - 1.0; nb = vec2( nb.x * 0.7934 + nb.y * 0.6088, - nb.x * 0.6088 + nb.y * 0.7934 ); nB.xy = nb * 0.5 + 0.5; tA = mix( tA, tB, gk ); nA = mix( nA, nB, gk );` : ''}
 gNRA = nA; gMir = 0.0; vec3 gc = mapTexelToLinear( tA ).rgb; gc *= 1.0 + uSurf.y * ( ( far0.r - 0.5 ) * 1.1 + ( far1.g - 0.5 ) * 0.55 ); gc *= mix( vec3( 1.0 ), uTint2, smoothstep( 0.45, 0.72, far0.g * 0.5 + far1.r * 0.5 ) );
 diffuseColor.rgb *= gc;
 ${q.extra}
 float damp = 0.0, pool = 0.0;
 if ( uSurf.z * uWet > 0.0 ) { damp = clamp( uWet * uSurf.z * ( 0.72 + 0.9 * ( far1.r - 0.35 ) ), 0.0, 1.0 ); pool = smoothstep( 0.63, 0.75, far0.r * 0.42 + texture2D( tNoise, vGP.xz * 0.047 + 0.13 ).r * 0.58 + ( 0.5 - tA.a ) * 0.05 ) * smoothstep( 0.1, 0.5, uWet * uSurf.z ); diffuseColor.rgb *= 1.0 - 0.52 * damp - 0.22 * pool; gMir = clamp( damp * 0.42 + pool * 0.8, 0.0, 1.0 ); }
`)
      .replace('#include <roughnessmap_fragment>', 'float roughnessFactor = roughness * gNRA.b; roughnessFactor = mix( mix( roughnessFactor, 0.34, damp * 0.75 ), 0.05, pool );')
      .replace('#include <normal_fragment_maps>', `
 vec2 gn = ( gNRA.xy * 2.0 - 1.0 ) * uSurf.w * ( 1.0 - 0.92 * pool ) * ( 1.0 - 0.35 * damp );
 ${q.up ? 'normal = normalize( ( viewMatrix * vec4( - gn.x, sqrt( max( 1.0 - dot( gn, gn ), 0.05 ) ), gn.y, 0.0 ) ).xyz );' : `{ vec3 q0 = dFdx( - vViewPosition ), q1 = dFdy( - vViewPosition ); vec2 s0 = dFdx( vUv ), s1 = dFdy( vUv ); vec3 T = normalize( q0 * s1.y - q1 * s0.y ), B = normalize( q1 * s0.x - q0 * s1.x ); normal = normalize( normal * sqrt( max( 1.0 - dot( gn, gn ), 0.05 ) ) + T * gn.x + B * gn.y ); }`}`)
      .replace('#include <aomap_fragment>', '#include <aomap_fragment>\n reflectedLight.indirectDiffuse *= gNRA.a; reflectedLight.directDiffuse *= 0.55 + 0.45 * gNRA.a;')
      .replace('gl_FragColor = vec4( outgoingLight, diffuseColor.a );', 'gl_FragColor = vec4( outgoingLight, ' + (k.transparent ? 'diffuseColor.a' : '1.0 - gMir') + ' );');
  };
  m.customProgramCacheKey = () => 'surf|' + q.local + q.turn + q.up + !!k.transparent + '|' + q.extra + q.pars + q.vpars + q.vert + q.place;
  return m;
}
// Road paint: worn through in places; it sends headlamp light straight back at the driver (there are glass beads in it), and it is as wet as the road
// (what is laid over other things leaves alone how mirrorlike they are, which is what the target's own alpha says: 12_render.js)
const OVER = { transparent: true, depthWrite: false, blending: THREE.CustomBlending, blendEquation: THREE.AddEquation, blendSrc: THREE.SrcAlphaFactor, blendDst: THREE.OneMinusSrcAlphaFactor, blendSrcAlpha: THREE.ZeroFactor, blendDstAlpha: THREE.OneFactor };
function paintMat(hex) {
  const m = std({ map: TX.paint, color: hex, roughness: 0.75, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2, side: THREE.DoubleSide, ...OVER });
  m.onBeforeCompile = sh => {
    withGU(sh); thinLine(sh); sh.fragmentShader = sh.fragmentShader.replace('#include <common>', '#include <common>\nuniform float uWet;').replace('#include <roughnessmap_fragment>', 'float roughnessFactor = mix( roughness, 0.3, uWet * 0.7 ); diffuseColor.rgb *= 1.0 - 0.25 * uWet; diffuseColor.a /= vRb;')
      .replace('#include <emissivemap_fragment>', '#include <emissivemap_fragment>\n if ( uHeadP.w > 0.0 ) { vec3 q = cameraPosition - vViewPosition * mat3( viewMatrix ) - uHeadP.xyz; float d = length( q ), z = dot( q, uHeadD.xyz ), s = length( q.xz - uHeadD.xz * z ) / max( z, 0.1 ); totalEmissiveRadiance += diffuseColor.rgb * uHeadP.w * 0.9 * step( 0.0, z ) * exp( - s * s * 9.0 ) * exp( - d * 0.045 ) * smoothstep( 2.0, 7.0, d ); }');
  };
  m.customProgramCacheKey = () => 'paint'; return m;
}
// Lines on the ground (Ribbon, 30_ground.js) are never drawn thinner than a dot. Further off they are made wider and as much fainter (vRb: how much wider), so that they neither break up
// nor shimmer. rb: from the middle of the line to this corner of it
function thinLine(sh) {
  sh.vertexShader = sh.vertexShader.replace('#include <common>', `#include <common>
attribute vec2 rb; uniform vec3 uPx; varying float vRb;
vec3 thin( vec3 p ) {
 float h = length( rb ); vRb = 1.0; if ( h < 1e-5 ) return p; vec3 o = vec3( rb.x, 0.0, rb.y ), c = p - o; mat4 M = projectionMatrix * modelViewMatrix;
 vec4 C = M * vec4( c, 1.0 ), A = M * vec4( o, 0.0 ), L = M * vec4( - o.z / h, 0.0, o.x / h, 0.0 ); float w = max( C.w, 0.3 );
 vec2 a = ( A.xy * w - C.xy * A.w ) * uPx.xy, l = ( L.xy * w - C.xy * L.w ) * uPx.xy; float s = abs( a.x * l.y - a.y * l.x ) / max( length( l ), 1e-6 ) / ( w * w );      // half its width in dots, across the way it runs in the picture
 vRb = clamp( uPx.z / max( s, 1e-6 ), 1.0, 1e3 ); return c + o * min( vRb, 14.0 );
}`).replace('#include <begin_vertex>', 'vec3 transformed = thin( position );');
  sh.fragmentShader = sh.fragmentShader.replace('#include <common>', '#include <common>\nvarying float vRb;');
}
function lineMat(o) {              // a plain line of one color, such as a joint or a crack
  const m = std({ ...OVER, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2, side: THREE.DoubleSide, ...o });
  m.onBeforeCompile = sh => { withGU(sh); thinLine(sh); sh.fragmentShader = sh.fragmentShader.replace('#include <color_fragment>', '#include <color_fragment>\n diffuseColor.a /= vRb;'); }; m.customProgramCacheKey = () => 'line'; return m;
}
