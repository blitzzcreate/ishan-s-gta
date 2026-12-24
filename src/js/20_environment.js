// =====================================================================================
// Environment: sky, sun, clouds, far mountains, haze, reflections, lake water, time of day.
// The sky is worked out from how sunlight scatters in air (so the sun's color, the sky's and the haze's always belong together), once
// for each time of day, into a few textures; drawing it afterwards costs next to nothing.
// =====================================================================================
const WIND = { value: 0 };                       // clock for the breeze in the trees
const sunDir = new THREE.Vector3(0, 1, 0);       // scene-space direction to the sun, or by night to the moon (scene x = -east)
// two lights with the same direction: near has a fine shadow map close round the car, far a coarse one for the rest (12_render.js makes one sun of them)
const sunLight = new THREE.DirectionalLight(0xffffff, 1), sunFar = new THREE.DirectionalLight(0xffffff, 1);
const SHADOW_R = [30, 128];                      // half the width each map covers (m)
[sunLight, sunFar].forEach((l, i) => {
  const R = SHADOW_R[i]; l.castShadow = true; l.shadow.mapSize.set(2048, 2048); l.shadow.bias = i ? -0.0006 : -0.00025; l.shadow.normalBias = i ? 0.11 : 0.03;
  Object.assign(l.shadow.camera, { left: -R, right: R, top: R, bottom: -R, near: 1, far: 900 }); scene.add(l); scene.add(l.target);
});
// What is drawn with SHADE_ONLY is drawn only into the sun's shadow maps: a plain stand-in that throws the shadow of something too finely made to be drawn there as well
// (three.js lists what a picture shows before it makes the shadow maps, so this is seen by the one and not by the other)
const SHADE_ONLY = new THREE.MeshBasicMaterial({ side: THREE.DoubleSide, visible: false });
for (const l of [sunLight, sunFar]) { const was = l.shadow.updateMatrices; l.shadow.updateMatrices = function (a, b) { SHADE_ONLY.visible = true; for (const m of SMALL) m.castShadow = l === sunLight; return was.call(this, a, b); }; }
sunFar.shadow.autoUpdate = false;       // (made anew only every other picture, or when it has to move a good way at once: updateEnv)
scene.onBeforeRender = () => { SHADE_ONLY.visible = false; };
const hemi = new THREE.HemisphereLight(0xffffff, 0x444444, 0.0); scene.add(hemi);
scene.fog = new THREE.Fog(0xbfd3e6, 260, 1900);   // (switches haze on; how it looks is GU.uHaze and GU.uSkyLo)
const pmrem = new THREE.PMREMGenerator(renderer);
let envLit = null, envRT = null;
const WATER_Y = -0.55;

// az, el: where the light comes from (by night the moon); sunEl: where the sun itself is; mie: how hazy; I: sunlight above the air; sky: the sky against the sun;
// haze: per meter at the ground; high: how fast it thins with height (m); glow: a city's own light on its sky; split: what the dark and the bright parts of the picture are tinted with; wet: how damp the streets are; cloud: how much of the sky, how thick
const TODS = {
  day: { label: 'day', night: 0, az: 222, el: 44, mie: 1.1, I: 4.8, sky: 1.35, exposure: 0.78, haze: 0.00011, high: 420, hazeMax: 0.92, glow: 0, wet: 0.0, cloud: [0.425, 1.0], cirrus: 0.35, envI: 1.0, con: 1.31, sat: 1.42, split: [[0.93, 0.982, 1.09], [1.025, 1.0, 0.975]], bloom: 0.045, tint: [1.0, 0.995, 0.985], shaft: 0.0, vig: 0.16, town: [0, 0.62], ground: 0x5a5b54 },
  sunset: { label: 'sunset', night: 0.55, az: 284, el: 7.6, mie: 1.5, I: 8.4, sky: 2.5, exposure: 1.04, haze: 0.00014, high: 260, hazeMax: 0.95, glow: 0.10, wet: 0.62, cloud: [0.50, 0.9], cirrus: 0.9, envI: 1.0, con: 1.40, sat: 1.45, split: [[0.90, 0.98, 1.12], [1.03, 0.982, 1.0]], bloom: 0.07, tint: [1.02, 0.995, 0.985], shaft: 0.26, vig: 0.22, dark: 0.12, town: [1.1, 0.62], ground: 0x4a4238 },
  night: { label: 'night', night: 1, az: 150, el: 38, sunEl: -9.5, sunAz: 292, mie: 1.4, I: 0.42, sky: 3.0, exposure: 1.78, haze: 0.00034, high: 150, hazeMax: 0.92, glow: 1, wet: 0.9, cloud: [0.44, 0.8], cirrus: 0.5, envI: 1.0, con: 1.30, sat: 1.22, split: [[0.88, 0.975, 1.15], [1.05, 0.972, 0.985]], bloom: 0.12, tint: [0.99, 1.0, 1.03], shaft: 0.0, vig: 0.28, dark: 0.60, lift: [0.0010, 0.0017, 0.0036], town: [2.1, 0.72], ground: 0x1d1d20 }
};
// the race is run later in the evening than anybody drives through town, and in air a little clearer (skyOf: the same sky as another one's)
const RACETODS = { day: Object.assign({}, TODS.day, { skyOf: 'day', exposure: 0.65, haze: 0.00009, ground: 0x585a5b }), sunset: Object.assign({}, TODS.sunset, { skyOf: 'dusk', az: 282, el: 1.9, mie: 1.2, I: 5.9, sky: 2.7, exposure: 1.20, haze: 0.00012, sat: 1.44, con: 1.35, split: [[0.80, 0.955, 1.26], [1.01, 1.0, 1.0]], bloom: 0.13, town: [1.5, 0.62] }), night: Object.assign({}, TODS.night, { skyOf: 'night', haze: 0.00026, sat: 1.42, bloom: 0.19, exposure: 1.88, dark: 0.35, town: [3.3, 0.72] }) };
let TOD = TODS.day, todName = 'day', todSet = TODS;

// ----------------------------------------------------------------------------- sunlight through air
const AIR = { R: [5.802e-6, 13.558e-6, 33.1e-6], O: [0.65e-6, 1.881e-6, 0.085e-6], M: 3.996e-6, MA: 4.4e-6 };
{ const f = pmrem.fromScene.bind(pmrem); pmrem.fromScene = (...a) => { const g = GU.uGlow.value; GU.uGlow.value = 1; const r = f(...a); GU.uGlow.value = g; return r; }; }
function sunThrough(el, mie, h0 = 0) {           // -> [r, g, b]: what is left of sunlight that has come down to height h0 at elevation el (degrees)
  const RG = 6360e3, RT = 6460e3, s = Math.sin(el * D2R), y0 = RG + h0, b = y0 * s, L = -b + Math.sqrt(Math.max(0, b * b - y0 * y0 + RT * RT)), N = 60; let r = 0, m = 0, o = 0;
  for (let i = 0; i < N; i++) { const a = i / N, c = (i + 1) / N, t = L * (a * a + c * c) / 2, dt = L * (c * c - a * a), h = Math.sqrt(y0 * y0 + t * t + 2 * y0 * t * s) - RG; r += Math.exp(-h / 8000) * dt; m += Math.exp(-h / 1200) * dt; o += Math.max(0, 1 - Math.abs(h - 25000) / 15000) * dt; }
  return [0, 1, 2].map(i => Math.exp(-(AIR.R[i] * r + (AIR.M + AIR.MA) * mie * m + AIR.O[i] * o)));
}
const AIR_GLSL = `
uniform vec3 uSun; uniform float uMie;
const float RG = 6360e3, RT = 6460e3; const vec3 bR = vec3( 5.802e-6, 13.558e-6, 33.1e-6 ), bO = vec3( 0.65e-6, 1.881e-6, 0.085e-6 );
vec3 dens( float h ) { return vec3( exp( - h / 8000.0 ), exp( - h / 1200.0 ), max( 0.0, 1.0 - abs( h - 25000.0 ) / 15000.0 ) ); }
vec3 ext( vec3 s ) { return exp( - ( bR * s.x + vec3( 8.396e-6 * uMie ) * s.y + bO * s.z ) ); }
vec3 through( vec3 p, vec3 d ) {          // sunlight that reaches p from direction d
 float b = dot( p, d ), q = b * b - dot( p, p ), L = - b + sqrt( max( 0.0, q + RT * RT ) ), low = b < 0.0 ? sqrt( max( 0.0, - q ) ) - RG : 1e5; vec3 s = vec3( 0.0 );
 for ( int i = 0; i < 9; i ++ ) { float a = float( i ) / 9.0, c = float( i + 1 ) / 9.0; s += dens( max( 0.0, length( p + d * L * ( a * a + c * c ) * 0.5 ) - RG ) ) * L * ( c * c - a * a ); }
 return ext( s ) * smoothstep( -9000.0, 3000.0, low );
}
vec3 air( vec3 d ) {                      // the clear sky toward d, for sunlight of strength 1
 vec3 o = vec3( 0.0, RG + 60.0, 0.0 ); float b = dot( o, d ), L = - b + sqrt( b * b - dot( o, o ) + RT * RT ), mu = dot( d, uSun ), g = 0.80; vec3 sum = vec3( 0.0 ), od = vec3( 0.0 );
 float pR = 0.0596831 * ( 1.0 + mu * mu ), pM = 0.1193662 * ( 1.0 - g * g ) / ( 2.0 + g * g ) * ( 1.0 + mu * mu ) / pow( 1.0 + g * g - 2.0 * g * mu, 1.5 );
 for ( int i = 0; i < 26; i ++ ) {
  float a = float( i ) / 26.0, c = float( i + 1 ) / 26.0, t = L * ( a * a + c * c ) * 0.5, dt = L * ( c * c - a * a ); vec3 p = o + d * t, r = dens( length( p ) - RG ); od += r * dt * 0.5; vec3 T = ext( od ); od += r * dt * 0.5;
  vec3 S = through( p, uSun ), many = 0.055 * ( S + vec3( 0.10, 0.13, 0.20 ) * smoothstep( -0.20, 0.10, uSun.y ) );            // light scattered more than once: about even in every direction
  sum += T * dt * ( S * ( bR * r.x * pR + 3.996e-6 * uMie * r.y * pM ) + many * ( bR * r.x + 3.996e-6 * uMie * r.y ) );
 }
 return sum * 3.14159265;
}`;
const SKYUV_GLSL = `
vec2 skyUV( vec3 d ) { return vec2( atan( d.x, d.z ) * 0.15915494 + 0.5, sqrt( asin( clamp( d.y, 0.0, 1.0 ) ) * 0.63661977 ) ); }
vec3 skyDir( vec2 u ) { float a = ( u.x - 0.5 ) * 6.2831853, e = u.y * u.y * 1.5707963; return vec3( sin( a ) * cos( e ), sin( e ), cos( a ) * cos( e ) ); }`;

// ----------------------------------------------------------------------------- the sky's textures, made once for each time of day
const SKY = {};
function skyFor(name) {
  if (SKY[name]) return SKY[name];
  const t = TODS[name] || RACETODS.sunset, half = HDR_OK ? THREE.HalfFloatType : THREE.UnsignedByteType, az = (t.sunAz !== undefined ? t.sunAz : t.az) * D2R, el = (t.sunEl !== undefined ? t.sunEl : t.el) * D2R;
  const sun = new THREE.Vector3(-Math.sin(az) * Math.cos(el), Math.sin(el), Math.cos(az) * Math.cos(el)), rt = (w, h, o = {}) => new THREE.WebGLRenderTarget(w, h, Object.assign({ type: half, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter, wrapS: THREE.RepeatWrapping, generateMipmaps: false, depthBuffer: false, stencilBuffer: false }, o));
  const base = { uSun: { value: sun }, uMie: { value: t.mie } };
  // the clear sky
  const lut = rt(256, 128); { const m = FSQ.mat(AIR_GLSL + SKYUV_GLSL + 'void main() { gl_FragColor = vec4( air( skyDir( vU ) ), 1.0 ); }', base); FSQ.draw(m, lut); m.dispose(); }
  // clouds: a broken low deck with some thickness, and thin streaks high above; lit from where the sun is
  const cl = rt(2048 * BAKE, 640 * BAKE), cs = sunThrough(Math.max(t.el * 0.9 + 1.2, 1), t.mie * 0.55, 2500), lit = t.night >= 1 ? [0.030, 0.036, 0.050] : cs.map(v => v * t.I);
  {
    const m = FSQ.mat(SKYUV_GLSL + `
uniform sampler2D tN, tL; uniform vec3 uL, uC, uA; uniform vec4 uP; uniform float uCity;
float n3( vec3 p ) { float z = p.z * 7.0, i = floor( z ), f = z - i; f = f * f * ( 3.0 - 2.0 * f ); return mix( texture2D( tN, p.xy + i * vec2( 0.137, 0.291 ) ).r, texture2D( tN, p.xy + ( i + 1.0 ) * vec2( 0.137, 0.291 ) ).r, f ); }
float cum( vec2 p, float h ) {          // the low deck: p across the ground in km, h 0..1 through it: heaps with flat feet, rounded where they rise
 float b = n3( vec3( p * 0.019, h * 0.22 ) ) * 0.66 + texture2D( tN, p * 0.0061 + 0.7 ).r * 0.34; if ( b + 0.30 < 1.0 - uP.x ) return 0.0;
 float a = 1.0 - texture2D( tN, p * 0.047 + h * vec2( 0.012, 0.007 ) ).b, e = 1.0 - texture2D( tN, p * 0.131 + 0.37 - h * vec2( 0.02, 0.03 ) ).b, f = 1.0 - texture2D( tN, p * 0.37 + 0.11 + h * 0.06 ).b, g = texture2D( tN, p * 0.21 + h * 0.21 ).g;
 float up = h - 0.12; return clamp( ( b + ( a - 0.52 ) * 0.17 + ( e - 0.52 ) * 0.105 + ( f - 0.52 ) * 0.052 + ( g - 0.5 ) * 0.10 - ( 1.0 - uP.x ) - ( up > 0.0 ? up * up * 0.20 : 0.0 ) ) * 11.0, 0.0, 1.0 ) * smoothstep( 0.0, 0.10, h );
}
float cir( vec2 p ) { vec2 w = vec2( texture2D( tN, p * 0.006 ).r, texture2D( tN, p * 0.006 + 0.5 ).r ) * 5.0, q = vec2( p.x * 0.8 + p.y * 0.6, - p.x * 0.6 + p.y * 0.8 ) + w; float a = texture2D( tN, q * vec2( 0.006, 0.030 ) ).r, b = texture2D( tN, q * vec2( 0.03, 0.17 ) ).g, c = texture2D( tN, p * 0.0052 + 0.3 ).r; return smoothstep( 0.45, 0.80, a * 0.72 + b * 0.28 ) * smoothstep( 0.36, 0.62, c ); }
void main() {
 vec3 d = skyDir( vU ); float y = max( d.y, 0.004 ), mu = dot( d, uL ); vec3 sky = texture2D( tL, vU ).rgb * uP.w, up = texture2D( tL, vec2( vU.x, 0.75 ) ).rgb * uP.w; vec4 o = vec4( 0.0 );
 float ph = 0.30 + 0.75 * pow( 0.5 + 0.5 * mu, 3.0 ) + 1.7 * pow( max( mu, 0.0 ), 22.0 ); vec2 dir = uL.xz / max( length( uL.xz ), 1e-3 );
 { float k = 9.0 / ( y + 0.10 ); vec2 p = d.xz * k; float c = cir( p ) * uP.z * smoothstep( 0.015, 0.16, d.y ); o = vec4( ( uC * ph * 0.62 + uA * 0.5 + up * 0.35 ) * c, c * 0.92 ); }
 float T = 1.0; vec3 sum = vec3( 0.0 ); float j = fract( 52.9829189 * fract( dot( gl_FragCoord.xy, vec2( 0.06711056, 0.00583715 ) ) ) );
 float N = floor( clamp( 15.0 + 2.6 / ( y + 0.055 ), 18.0, 40.0 ) );          // (low over the land the eye goes a long way through the deck)
 for ( float i = 0.0; i < 40.0; i += 1.0 ) {
  if ( i >= N || T < 0.02 ) break; float h = ( i + 0.2 + 0.6 * j ) / N, k = ( 1.30 + h * 0.90 ) / ( y + 0.055 ); vec2 p = d.xz * k; float c = cum( p, h ) * uP.y; if ( c < 0.01 ) continue;
  float s = 0.0; for ( int q = 1; q < 4; q ++ ) { float r = float( q ) * 0.15; s += cum( p + dir * r * mix( 1.0, 0.45, uL.y ), min( h + uL.y * r * 1.5 + ( uL.y < 0.2 ? - 0.02 : 0.0 ), 1.0 ) ); }
  float li = exp( - s * 1.0 ) * ( 1.0 - 0.45 * exp( - c * 3.0 ) ); vec3 col = uC * li * ph * 1.45 + mix( uA * 0.75, up * 0.8, h ) * ( 0.50 + 0.55 * h ) + uCity * vec3( 0.026, 0.0185, 0.0145 ) * ( 1.0 - h );
  float a = 1.0 - exp( - c * 9.5 / N ); sum += T * a * col; T *= 1.0 - a;
 }
 float far = exp( - max( 0.0, 1.0 / ( y + 0.055 ) - 2.0 ) * 0.085 ); sum = mix( sky * ( 1.0 - T ), sum, far );                    // low on the horizon the deck is miles off and takes the color of the haze
 o.rgb = o.rgb * T + sum; o.a = 1.0 - ( 1.0 - o.a ) * T; gl_FragColor = o * smoothstep( 0.0, 0.03, d.y );
}`, { tN: { value: TX.noise }, tL: { value: lut.texture }, uL: { value: t.night >= 1 ? new THREE.Vector3(-Math.sin(t.az * D2R) * 0.79, 0.61, Math.cos(t.az * D2R) * 0.79) : sun }, uC: { value: new THREE.Vector3(...lit) }, uA: { value: new THREE.Vector3(...(t.night >= 1 ? [0.010, 0.013, 0.022] : t.night > 0 ? [0.20, 0.17, 0.24] : [0.62, 0.70, 0.86])) }, uP: { value: new THREE.Vector4(t.cloud[0], t.cloud[1], t.cirrus, t.I * t.sky * (t.night >= 1 ? 8 : 1)) }, uCity: { value: t.glow } });
    const raw = rt(2048 * BAKE, 640 * BAKE); FSQ.draw(m, raw); m.dispose();
    const b = FSQ.mat('uniform sampler2D tA; uniform vec2 uE; void main() { vec4 s = vec4( 0.0 ); for ( int j = -1; j <= 1; j ++ ) for ( int i = -1; i <= 1; i ++ ) s += texture2D( tA, vU + vec2( float( i ), float( j ) ) * uE ); gl_FragColor = s / 9.0; }', { tA: { value: raw.texture }, uE: { value: new THREE.Vector2(1 / raw.width, 1 / raw.height) } }); FSQ.draw(b, cl); b.dispose(); raw.dispose();   // (the steps through the deck start at a different height in each dot, in a pattern that evens out over three by three)
  }
  return SKY[name] = { t, sun, lut, clouds: cl, amt: t.I * t.sky * (t.night >= 1 ? 8 : 1) };
}

// ----------------------------------------------------------------------------- the dome
const DOME_GLSL = SKYUV_GLSL + NOISE_GLSL + `
uniform sampler2D tSky, tCloud; uniform vec3 uSunD, uSunCol, uMoonD, uGround; uniform float uAmt, uNight, uCity, uTurn, uEnv, uStars, uIn;
vec3 dome( vec3 d ) {
 vec3 e = vec3( d.x, max( d.y, 0.0 ), d.z ); vec3 c = texture2D( tSky, skyUV( e ) ).rgb * uAmt; float h = max( d.y, 0.0 );
 c += uNight * ( vec3( 0.0030, 0.0048, 0.0115 ) + vec3( 0.0045, 0.0050, 0.0090 ) * exp( - h * 3.0 ) ) + uCity * vec3( 0.060, 0.038, 0.022 ) * ( exp( - h * 9.0 ) * 0.55 + 0.45 * exp( - h * 2.6 ) * 0.25 );
 float star = 0.0;
 if ( uStars > 0.0 && d.y > 0.0 ) {
  vec3 q = d * 210.0, i = floor( q ), f = fract( q ) - 0.5; float r = hs( i.xy + i.z * 61.7 ); vec3 o = vec3( hs( i.yz + 3.1 ), hs( i.zx + 7.7 ), hs( i.xy + 11.3 ) ) - 0.5; float D = length( f - o * 0.6 );
  star = step( 0.988, r ) * smoothstep( 0.16, 0.02, D ) * ( 0.25 + 3.0 * pow( hs( i.zy + 5.0 ), 6.0 ) ) * smoothstep( 0.0, 0.3, d.y ); c += star * uStars * mix( vec3( 1.0, 0.82, 0.66 ), vec3( 0.72, 0.84, 1.0 ), hs( i.xz + 2.0 ) ) * 0.30;
 }
 float m = dot( d, uMoonD );
 if ( uNight > 0.0 && uEnv < 0.5 && m > 0.9 ) {
  float a = acos( min( m, 1.0 ) ) / 0.0165; vec3 X = normalize( cross( vec3( 0.0, 1.0, 0.0 ), uMoonD ) ), Y = cross( uMoonD, X ); vec2 p = vec2( dot( d, X ), dot( d, Y ) ) / 0.0165;
  float mare = fb( p * 1.6 + 4.0, 64.0 ) * 0.7 + fb( p * 5.0 + 9.0, 64.0 ) * 0.3; c = mix( c, vec3( 1.0, 0.97, 0.90 ) * ( 0.75 + 0.55 * smoothstep( 0.32, 0.62, mare ) ) * sqrt( max( 0.0, 1.0 - a * a * 0.72 ) ) * 1.25, smoothstep( 1.02, 0.97, a ) );
  c += vec3( 0.36, 0.42, 0.56 ) * ( 0.055 * exp( - a * 0.30 ) + 0.010 * exp( - a * 0.055 ) );
 }
 float s = dot( d, uSunD ), ca = cos( uTurn ), sa = sin( uTurn ); vec4 k = texture2D( tCloud, skyUV( vec3( e.x * ca - e.z * sa, e.y, e.x * sa + e.z * ca ) ) );
 if ( uEnv < 0.5 && uNight < 1.0 ) { float a = acos( min( s, 1.0 ) ), o = 1.0 - k.a; c += uSunCol * ( smoothstep( 0.0125, 0.0105, a ) * 26.0 * o * o * o + 0.55 * exp( - a * 34.0 ) + 0.11 * exp( - a * 9.0 ) ); }
 c = c * ( 1.0 - k.a ) + k.rgb;
 if ( uEnv < 0.5 ) c = mix( c, uGround * texture2D( tSky, vec2( 0.5, 0.8 ) ).rgb * uAmt * 0.35, smoothstep( -0.012, -0.06, d.y ) );      // below the horizon it is dark: a hair's breadth between two pieces of ground must not shine
 if ( uIn > 0.0 ) c += uIn * vec3( 0.019, 0.058, 0.168 ) * ( 1.0 - 0.4 * h );      // (uIn: from a warmly lit hall, up through its glass, the night is deep blue to the eye)
 return c;
}`;
const domeU = () => ({ tSky: { value: null }, tCloud: { value: null }, uSunD: { value: new THREE.Vector3() }, uSunCol: { value: new THREE.Color() }, uMoonD: { value: new THREE.Vector3(0, 1, 0) }, uGround: { value: new THREE.Color() }, uAmt: { value: 1 }, uNight: { value: 0 }, uCity: { value: 0 }, uTurn: { value: 0 }, uEnv: { value: 0 }, uStars: { value: 0 }, uIn: { value: 0 } });
const domeV = 'varying vec3 vD;\nvoid main() { vD = ( modelMatrix * vec4( position, 0.0 ) ).xyz; gl_Position = projectionMatrix * modelViewMatrix * vec4( position, 1.0 ); }';
const sky = new THREE.Mesh(new THREE.SphereGeometry(6000, 48, 24), new THREE.ShaderMaterial({ uniforms: domeU(), vertexShader: domeV, fragmentShader: 'varying vec3 vD;\n' + DOME_GLSL + '\nvoid main() { gl_FragColor = vec4( dome( normalize( vD ) ), 1.0 );\n#include <tonemapping_fragment>\n#include <encodings_fragment>\n}', side: THREE.BackSide, depthWrite: false, fog: false }));
sky.renderOrder = -10; sky.frustumCulled = false; scene.add(sky);

// what shiny things mirror: the same sky over plain ground, with a ragged line of roofs and trees along the horizon (a clean horizon looks like a studio)
const envScene = new THREE.Scene(), envU = domeU(); envU.uEnv.value = 1;
const envDome = new THREE.Mesh(new THREE.SphereGeometry(500, 48, 32), new THREE.ShaderMaterial({ uniforms: envU, vertexShader: domeV, side: THREE.BackSide, depthWrite: false, toneMapped: false, fragmentShader: 'varying vec3 vD;\n' + DOME_GLSL + `
void main() {
 vec3 d = normalize( vD ), c = dome( d ); float a = atan( d.x, d.z ) * 7.0, i = floor( a ), f = fract( a ), H = 0.05 + 0.17 * hs( vec2( i, 4.0 ) ) * step( 0.25, hs( vec2( i, 9.0 ) ) ) + 0.012 * vn( vec2( a * 6.0, 0.5 ), 512.0 );
 vec3 hz = texture2D( tSky, vec2( skyUV( d ).x, 0.16 ) ).rgb * uAmt, sun = uSunCol * max( 0.0, - dot( normalize( vec3( d.x, 0.0, d.z ) ), normalize( vec3( uSunD.x, 0.0, uSunD.z ) ) ) ) * 0.10;
 vec3 g = uGround * ( texture2D( tSky, vec2( 0.5, 0.8 ) ).rgb * uAmt * 0.9 + hz * 0.35 + uSunCol * max( uSunD.y, 0.0 ) * 0.55 * ( 1.0 - uNight ) ) + uGround * uCity * vec3( 0.55, 0.40, 0.26 );
 vec3 b = uGround * ( hz * 0.8 + sun * 3.0 ) + uCity * vec3( 1.0, 0.72, 0.40 ) * 0.40 * step( 0.62, hs( floor( vec2( a * 5.0, d.y * 60.0 ) ) + 3.0 ) ) * step( 0.3, fract( a * 5.0 ) );
 c = mix( c, b, smoothstep( H + 0.004, H - 0.004, d.y ) ); c = mix( c, g, smoothstep( 0.012, -0.05, d.y ) );
 gl_FragColor = vec4( min( c, vec3( 14.0 ) ), 1.0 );
 #include <encodings_fragment>
}` })); envScene.add(envDome);
// on the circuit after dark: the lamps under the stand's roof and over the pits in long rows, and the light strips along the walls, for the cars' paint to mirror
const envRace = new THREE.Group(); envRace.visible = false; envScene.add(envRace);
const envBars = []; {
  const bar = (x, y, z, w, h, hex, k) => { const m = new THREE.Mesh(G.box, new THREE.ShaderMaterial({ uniforms: { uC: { value: C(hex) }, uK: { value: 0 } }, vertexShader: 'void main() { gl_Position = projectionMatrix * modelViewMatrix * vec4( position, 1.0 ); }', fragmentShader: 'uniform vec3 uC; uniform float uK; void main() { gl_FragColor = vec4( uC * uK, 1.0 );\n#include <encodings_fragment>\n}', side: THREE.DoubleSide })); m.position.set(x, y, z); m.scale.set(w, h, 0.4); envRace.add(m); envBars.push([m.material.uniforms.uK, k]); };
  for (let i = -4; i <= 4; i++) { bar(i * 13, 13, -19, 8.5, 1.0, 0xfff2de, 7); bar(i * 13, 8.6, 17, 8.5, 0.9, 0xfff6ea, 6); } for (const s of [-1, 1]) for (let i = -2; i <= 2; i++) { bar(i * 40, 0.9, s * 9.6, 40, 0.34, s < 0 ? 0x1fb6ff : 0xff2f8b, 3.4); } bar(0, 4.2, 18, 120, 2.6, 0x8d8a84, 1.0); bar(0, 6.0, -21, 120, 4.5, 0x6d5a55, 0.55);
}
// the sky near the horizon, small: what distance fades into (haze, 12_render.js)
const skyLo = new THREE.WebGLRenderTarget(64, 16, { type: HDR_OK ? THREE.HalfFloatType : THREE.UnsignedByteType, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter, wrapS: THREE.RepeatWrapping, generateMipmaps: false, depthBuffer: false });
const loU = domeU(), loMat = FSQ.mat(DOME_GLSL + `
void main() { float y = max( ( vU.y - 0.06 ) * 2.0, 0.0 ); vec3 s = vec3( 0.0 ); for ( int i = -3; i <= 3; i ++ ) { float a = ( vU.x - 0.5 + float( i ) * 0.012 ) * 6.2831853; s += dome( vec3( sin( a ) * sqrt( 1.0 - min( y * y, 1.0 ) ), y + 0.02, cos( a ) * sqrt( 1.0 - min( y * y, 1.0 ) ) ) ); } gl_FragColor = vec4( s / 7.0, 1.0 ); }`, loU);
GU.uSkyLo.value = skyLo.texture;

// ----------------------------------------------------------------------------- the far distance: mountains, wooded shores, a city across the lake, painted all round for each time of day
const backMat = new THREE.ShaderMaterial({
  uniforms: { tSky: { value: null }, tN: { value: TX.noise }, uAmt: { value: 1 }, uSunD: { value: new THREE.Vector3() }, uSunCol: { value: new THREE.Color() }, uNight: { value: 0 }, uLights: { value: 0 } }, transparent: true, depthWrite: false, fog: false, side: THREE.BackSide,
  vertexShader: 'varying vec2 vB;\nvoid main() { vB = vec2( atan( - position.x, position.z ), position.y + 160.0 ); gl_Position = projectionMatrix * modelViewMatrix * vec4( position, 1.0 ); }',
  fragmentShader: `varying vec2 vB; uniform sampler2D tSky, tN; uniform float uAmt, uNight, uLights; uniform vec3 uSunD, uSunCol;
float hs( vec2 p ) { vec3 q = fract( vec3( p.xyx ) * 0.1031 ); q += dot( q, q.yzx + 33.33 ); return fract( ( q.x + q.y ) * q.z ); }
float win( float a, float c, float w ) { float d = abs( mod( a - c + 540.0, 360.0 ) - 180.0 ); return smoothstep( w, w * 0.62, d ); }
float rg( float x, float f, float s ) { return texture2D( tN, vec2( x * f, s ) ).r * 0.62 + texture2D( tN, vec2( x * f * 3.1, s + 0.37 ) ).r * 0.25 + texture2D( tN, vec2( x * f * 9.7, s + 0.71 ) ).g * 0.13; }
void main() {
 float az = mod( degrees( vB.x ) + 360.0, 360.0 ), y = vB.y / 5200.0 * 57.29578, x = az / 360.0; vec3 w = vec3( - sin( vB.x ), 0.0, cos( vB.x ) );           // y: degrees above the horizon (scene x = -east)
 vec3 hz = texture2D( tSky, vec2( atan( w.x, w.z ) * 0.15915494 + 0.5, 0.13 ) ).rgb * uAmt + uNight * vec3( 0.022, 0.018, 0.018 ), zen = texture2D( tSky, vec2( 0.5, 0.75 ) ).rgb * uAmt + uNight * vec3( 0.004, 0.006, 0.012 ); vec4 o = vec4( 0.0 );
 float glare = pow( max( dot( w, normalize( vec3( uSunD.x, 0.0, uSunD.z ) ) ), 0.0 ), 6.0 );
 // high mountains: the Olympics in the west, the Cascades in the east, Rainier alone in the south, Baker in the north
 { float H = max( max( win( az, 272.0, 62.0 ) * ( 0.55 + 2.5 * rg( x, 5.0, 0.11 ) ), win( az, 88.0, 66.0 ) * ( 0.35 + 2.1 * rg( x, 4.3, 0.43 ) ) ), max( 3.25 * exp( - pow( abs( az - 163.0 ) / 5.6, 1.35 ) ) - 0.25 * rg( x, 30.0, 0.2 ), 2.0 * exp( - pow( abs( mod( az + 180.0, 360.0 ) - 197.0 ) / 3.6, 1.3 ) ) ) ) - 0.25;
   float e = smoothstep( 0.02, -0.02, y - H ), f = rg( x + y * 0.004, 26.0, 0.55 + y * 0.055 ), g = rg( x + 0.0022 + y * 0.004, 26.0, 0.55 + y * 0.055 ), snow = smoothstep( 0.0, 0.5, y - 0.85 + ( f - 0.5 ) * 2.4 );
   float side = clamp( 0.5 + ( f - g ) * 9.0 * sign( w.x * uSunD.z - w.z * uSunD.x + 1e-3 ), 0.0, 1.0 ); vec3 c = mix( vec3( 0.045, 0.06, 0.075 ), vec3( 0.75, 0.80, 0.86 ), snow ) * ( zen * 0.9 + uSunCol * 0.42 * side * ( 1.0 - 0.8 * glare ) );
   c = mix( c, hz, clamp( 0.60 + 0.34 * smoothstep( 1.4, -0.1, y ) + 0.2 * glare, 0.0, 0.97 ) ); o = vec4( c, e ); }
 // foothills, then the wooded shore, its edge ragged with tree tops
 for ( int i = 0; i < 3; i ++ ) { float k = float( i ), H = ( i == 0 ? 0.95 : i == 1 ? 0.62 : 0.40 ) * ( 0.35 + 1.1 * rg( x, 7.0 + 6.0 * k, 0.2 + 0.27 * k ) ) + ( i == 0 ? 0.0 : 0.05 * k * texture2D( tN, vec2( x * ( 60.0 + 50.0 * k ), 0.1 * k ) ).g ), e = smoothstep( 0.012, -0.012, y - H );
   vec3 c = mix( vec3( 0.030, 0.045, 0.035 ), vec3( 0.022, 0.034, 0.020 ), k * 0.5 ) * ( zen * 1.4 + uSunCol * 0.20 * ( 1.0 - glare ) ) * ( 0.7 + 0.6 * texture2D( tN, vec2( x * 90.0, y * 1.7 + k * 0.3 ) ).g ); c = mix( c, hz, ( i == 0 ? 0.72 : i == 1 ? 0.52 : 0.33 ) + 0.18 * glare ); o = mix( o, vec4( c, 1.0 ), e ); }
 // the city across the lake: towers in the southwest, and lights along every shore once it is dark
 { float cx = x * 900.0, ci = floor( cx ), cw = win( az, 247.0, 17.0 ), T = hs( vec2( ci, 7.0 ) ), th = cw * cw * ( 0.15 + 1.55 * T * T ) * step( 0.22, hs( vec2( ci, 3.0 ) ) ) + 0.22, in1 = step( 0.12, fract( cx ) ) * step( fract( cx ), 0.86 );
   float nd = abs( az - 236.0 ) * 60.0; th = max( th, nd < 1.2 ? 1.75 : 0.0 ); if ( nd < 7.0 && abs( y - 1.42 ) < 0.055 ) in1 = 1.0, th = 2.0;
   float e = in1 * step( y, th ) * step( 0.24, th ) * step( 0.05, cw + step( nd, 7.0 ) ); vec3 c = mix( vec3( 0.10, 0.11, 0.13 ) * ( zen * 1.6 + uSunCol * 0.3 * ( 1.0 - glare ) ), hz, 0.56 + 0.2 * glare ); vec2 q = vec2( floor( cx * 5.0 ), floor( y * 46.0 ) );
   c += uLights * vec3( 1.0, 0.80, 0.52 ) * 0.55 * step( 0.55, hs( q ) ) * step( 0.25, fract( y * 46.0 ) ); o = mix( o, vec4( c, 1.0 ), e );
   vec2 l = vec2( x * 2600.0, y * 26.0 ), li = floor( l ); float r = hs( li + 5.0 ), sp = smoothstep( 0.34, 0.05, length( fract( l ) - 0.5 ) ) * step( 0.86, r ) * smoothstep( 0.46, 0.05, y ) * step( 0.0, y ); o.rgb += uLights * sp * mix( vec3( 1.0, 0.62, 0.28 ), vec3( 0.85, 0.92, 1.0 ), step( 0.6, hs( li + 9.0 ) ) ) * 1.5; }
 o = mix( o, vec4( hz, 1.0 ), smoothstep( 0.05, -0.12, y ) ); gl_FragColor = o;
 #include <tonemapping_fragment>
 #include <encodings_fragment>
}`
});
const backdrop = new THREE.Mesh(new THREE.CylinderGeometry(5200, 5200, 640, 96, 1, true), backMat); backdrop.position.y = 160; backdrop.renderOrder = -4; backdrop.frustumCulled = false; scene.add(backdrop);

// ----------------------------------------------------------------------------- the lake: waves of two sizes drifting across each other, dark where you look down into it, sky where you look along it
const waterMat = new THREE.MeshStandardMaterial({ color: C(0x0d2a30), roughness: 0.075, metalness: 0, envMapIntensity: 1.0, side: THREE.DoubleSide });
waterMat.onBeforeCompile = sh => {
  withGU(sh, true); sh.uniforms.tWave = { value: TX.waterN }; sh.uniforms.tNoise = { value: TX.noise };
  sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vWP;').replace('#include <begin_vertex>', '#include <begin_vertex>\n vWP = ( modelMatrix * vec4( transformed, 1.0 ) ).xyz;');
  sh.fragmentShader = sh.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vWP; uniform sampler2D tWave, tNoise; uniform float uTime;')
    .replace('#include <normal_fragment_maps>', `
 vec2 wq = vWP.xz / 26.0; float wd = length( vViewPosition ), wk = 1.0 / ( 1.0 + wd * 0.008 );
 vec2 wa = texture2D( tWave, wq * 2.3 + uTime * vec2( 0.011, 0.005 ) ).xy * 2.0 - 1.0, wb = texture2D( tWave, wq * 0.9 - uTime * vec2( 0.004, 0.008 ) ).xy * 2.0 - 1.0, wc = texture2D( tWave, wq * 0.17 + uTime * vec2( 0.0011, 0.0007 ) ).xy * 2.0 - 1.0;
 vec2 we = texture2D( tWave, wq.yx * 6.1 + uTime * vec2( 0.034, -0.026 ) ).yx * 2.0 - 1.0, wf = texture2D( tWave, wq * 13.7 - uTime * vec2( 0.061, 0.047 ) ).xy * 2.0 - 1.0;      // (ripples a hand wide, seen close by)
 float gust = smoothstep( 0.32, 0.66, texture2D( tNoise, vWP.xz * 0.0021 + uTime * 0.0006 ).r ), wl = 1.0 / ( 1.0 + wd * 0.035 ); vec2 wn = ( wa * 0.42 * wk + wb * 0.56 + wc * 0.6 ) * ( 0.42 + 0.85 * gust ) + ( we * 0.34 + wf * 0.24 ) * wl * ( 0.40 + 0.75 * gust );
 normal = normalize( ( viewMatrix * vec4( normalize( vec3( wn.x, 1.0, wn.y ) ), 0.0 ) ).xyz ); { vec3 vv = normalize( vViewPosition ); float q = dot( normal, vv ); if ( q < 0.03 ) normal = normalize( normal + vv * ( 0.03 - q ) ); }`)
    .replace('#include <roughnessmap_fragment>', 'float roughnessFactor = roughness + 0.10 * clamp( length( vViewPosition ) / 500.0, 0.0, 1.0 );')
    .replace('gl_FragColor = vec4( outgoingLight, diffuseColor.a );', 'gl_FragColor = vec4( outgoingLight, 0.0 );');
};
waterMat.customProgramCacheKey = () => 'water';

// ----------------------------------------------------------------------------- one time of day to another
function setTOD(name) {
  const t = todSet[name], S = skyFor(t.skyOf || name), nt = t.night >= 1 ? 1 : 0; TOD = t; todName = name;
  sunDir.set(-Math.sin(t.az * D2R) * Math.cos(t.el * D2R), Math.sin(t.el * D2R), Math.cos(t.az * D2R) * Math.cos(t.el * D2R));
  const T = nt ? [0.62, 0.76, 1.0] : sunThrough(t.el, t.mie), g = 0.3 * T[0] + 0.6 * T[1] + 0.1 * T[2], sc = new THREE.Color(lerp(T[0], g, 0.16), lerp(T[1], g, 0.16), lerp(T[2], g, 0.16));     // (a little toward white: an eye gets used to the color of the light)
  for (const l of [sunLight, sunFar]) { l.color.copy(sc); l.intensity = t.I; }
  hemi.color.setRGB(0.6, 0.7, 1.0); hemi.groundColor.copy(C(t.ground)); hemi.intensity = nt ? 0.05 : 0.0;
  renderer.toneMappingExposure = t.exposure; scene.background = null;
  for (const u of [sky.material.uniforms, envU, loU]) {
    u.tSky.value = S.lut.texture; u.tCloud.value = S.clouds.texture; u.uSunD.value.copy(S.sun); u.uSunCol.value.copy(sc).multiplyScalar(nt ? 0 : t.I); u.uMoonD.value.copy(sunDir); u.uGround.value.copy(C(t.ground)); u.uAmt.value = S.amt; u.uNight.value = nt; u.uCity.value = t.glow; u.uStars.value = nt;
  }
  const b = backMat.uniforms; b.tSky.value = S.lut.texture; b.uAmt.value = S.amt; b.uSunD.value.copy(nt ? sunDir : S.sun); b.uSunCol.value.copy(sc).multiplyScalar(t.I * (nt ? 0.1 : 1)); b.uNight.value = nt; b.uLights.value = nt ? 1 : t.night > 0 ? 0.35 : 0;
  GU.uHaze.value.set(t.haze, t.high, t.hazeMax, 0); GU.uWet.value = t.wet; GU.uLampK.value.set(t.town[0], t.town[1], 0, 0); GU.uSunV.value.copy(sunDir); GU.uSunC.value.copy(sc).multiplyScalar(t.I); GU.uGlow.value = 1.5;
  Object.assign(POST.grade, { con: t.con, sat: t.sat, bloom: t.bloom, shaft: t.shaft, vig: t.vig, dark: t.dark || 0, split: t.split || null }); POST.grade.tint.set(...t.tint); POST.grade.lift.set(...(t.lift || [0, 0, 0]));
  FSQ.draw(loMat, skyLo); SUNK.was.x = 1e9;
  if (envRT) envRT.dispose(); envRT = pmrem.fromScene(envScene, 0, 1, 4000); if (envLit) { envLit.dispose(); envLit = null; } waterMat.envMap = null;
  if (todSet === RACETODS && t.night > 0) { envRace.visible = true; for (const [u, k] of envBars) u.value = k * (nt ? 0.26 : 0.30); waterMat.envMap = envRT.texture; envLit = envRT; envRT = pmrem.fromScene(envScene, 0, 1, 4000); envRace.visible = false; }      // (the water mirrors the sky alone)
 scene.environment = envRT.texture;
  NIGHT.on = t.night >= 0.5; NIGHT.level = t.night;
  for (const h of NIGHT.hooks) h(t);
}
const SUNK = { n: 0, was: new THREE.Vector3(1e9, 0, 0), at: [new THREE.Vector3(), new THREE.Vector3()], x: new THREE.Vector3(), y: new THREE.Vector3(), c: new THREE.Vector3() };
function updateEnv(dt, time, cx, cz) {
  // cx, cz: scene-space point the shadows follow. Each map is moved in steps of one of its own dots, so that the edges of still shadows do not crawl; the near one looks a little ahead of the camera
  if (TEST.eye) { cx = camera.position.x; cz = camera.position.z; }
  camera.getWorldDirection(SUNK.c); const fx = SUNK.c.x, fz = SUNK.c.z, fl = Math.hypot(fx, fz) || 1;
  SUNK.x.set(0, 1, 0).cross(sunDir).normalize(); SUNK.y.copy(sunDir).cross(SUNK.x);
  [sunLight, sunFar].forEach((l, i) => {
    const R = SHADOW_R[i], ah = i ? 52 : 11, px = 2 * R / l.shadow.mapSize.x, c = SUNK.at[i].set(cx + fx / fl * ah, 0, cz + fz / fl * ah), a = c.dot(SUNK.x), b = c.dot(SUNK.y);
    c.addScaledVector(SUNK.x, Math.round(a / px) * px - a).addScaledVector(SUNK.y, Math.round(b / px) * px - b); l.target.position.copy(c); l.position.copy(c).addScaledVector(sunDir, 420); l.target.updateMatrixWorld();
    if (i && (++SUNK.n & 1 || SUNK.was.distanceToSquared(c) > 9)) { SUNK.was.copy(c); l.shadow.needsUpdate = true; }
  });
  GU.uTime.value = WIND.value = time; sky.material.uniforms.uTurn.value = time * 0.0012;
  sky.position.copy(camera.position); backdrop.position.x = camera.position.x; backdrop.position.z = camera.position.z;
}
