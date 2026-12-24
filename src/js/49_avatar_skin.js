// =====================================================================================
// The skin of the player's character (49_avatar.js): a picture made for this one person, and a layer of its own to draw it with, because light does not stop at skin.
// The picture. The photographs of 49_human.js are of eight people, with the light of a studio in them. What is taken from them is the fine grain: wrinkles, creases, stubble, how rough or even a skin is.
// It is put on a skin of any color, whose larger patches are worked out here: blood shows in cheeks, nose, ears and lids, pigment round the eyes, the beard under a shaved chin; then freckles and moles, lips,
// and make-up. All of that is told by where a point lies on the head at rest (millimeters from its middle), so it knows no seams and no picture's edge.
//   AVATAR.SKIN.pictures(c)    { head, headR, body, bodyR }: the color of somebody's skin (its square root; a: how much pores show), and its relief (rg: how it rises from one dot to the next, b: roughness, a: how open it lies)
//   AVATAR.SKIN.tone(hex)      what skin of a picked color throws back (a THREE.Color, in light): pale skin less than a swatch on a screen does, and less blue than red. SKIN.TONE_GLSL: the same for a shader, vec3 skinTone( vec3 )
//   AVATAR.SKIN.ready          a promise: all photographs are there
//   AVATAR.SKIN.scalp(x, y, z) how thickly hair grows at this point of the head at rest (meters), 0 to 1
//   AVATAR.SKIN.small(c, target, [x, y, w, h]) the head of somebody seen from further off, painted into a corner of a render target: the color as a screen has it, with the shade of nostrils, ears and chin in it,
//                              and in the alpha how much hair covers the skin (brows, beard), whose color is left to who draws it. Only once SKIN.loaded says yes. Takes well under a millisecond
// The light goes in, wanders about and comes out again a little way off, red the furthest: that is why the edge of a shadow on a cheek is red, why an ear with the sun behind it glows, and why skin made like
// cloth looks like clay.
// =====================================================================================
AVATAR.SKIN = (() => {
  const SM = smooth01, HW = 1392, HH = 737, MID = [0, 1.62, 0];
  let pore = null; const texel = c => { const t = new THREE.DataTexture(new Uint8Array(c), 1, 1, THREE.RGBAFormat); t.needsUpdate = true; return t; }, flat = c => { const o = C(c); return texel([Math.sqrt(o.r) * 255, Math.sqrt(o.g) * 255, Math.sqrt(o.b) * 255, 128]); };

  // ----------------------------------------------------------------------------- the head's picture gets a layout of its own: eyes, nose and mouth have three times the dots of the scalp behind the ears
  const stretch = (mid, half, soft, much) => { const N = 512, T = new Float32Array(N + 1); for (let i = 0; i < N; i++) { const u = (i + 0.5) / N; T[i + 1] = T[i] + 1 + much * SM(mid - half - soft, mid - half + soft, u) * (1 - SM(mid + half - soft, mid + half + soft, u)); } for (let i = 0; i <= N; i++) T[i] /= T[N]; return u => { const x = clamp(u, 0, 1) * N, i = Math.min(N - 1, Math.floor(x)); return lerp(T[i], T[i + 1], x - i); }; };
  const WU = stretch(0.505, 0.165, 0.05, 2.4), WV = stretch(0.37, 0.235, 0.06, 1.2), UV0 = HUMAN.uv.slice(), lay = (uv, pic) => { for (let i = 0; i < pic.length; i++) if (!pic[i]) { uv[i * 2] = WU(uv[i * 2]); uv[i * 2 + 1] = WV(uv[i * 2 + 1]); } }; HUMAN.uv0 = UV0; lay(HUMAN.uv, HUMAN.pic);      // (uv0: where a point lies on the photographs)

  // ----------------------------------------------------------------------------- where things are, told ring by ring: how many rows of points it is from the line where the lips meet, and from the edge of the lids
  const RING = (() => {
    const { n, rv, quads: Q, part, PARTS, rest: P } = HUMAN, near = Array.from({ length: n }, () => []), of = Array.from({ length: n }, () => new Set()), id = k => PARTS.indexOf(k), head = [id('head'), id('lids'), id('lips')];
    for (let f = 0; f < part.length; f++) { if (!head.includes(part[f])) continue; for (let k = 0; k < 4; k++) { const a = rv[Q[f * 4 + k]], b = rv[Q[f * 4 + (k + 1) % 4]]; if (!near[a].includes(b)) near[a].push(b); if (!near[b].includes(a)) near[b].push(a); of[a].add(part[f]); } }
    const spread = (inner, far) => { const o = new Float32Array(n).fill(far); let row = []; for (let i = 0; i < n; i++) { if (of[i].has(inner)) o[i] = -1; if (of[i].has(inner) && of[i].has(head[0])) { o[i] = 0; row.push(i); } } const from = new Int32Array(n).fill(-1); for (let r = 1; r < far && row.length; r++) { const next = []; for (const i of row) for (const j of near[i]) if (o[j] === far) { o[j] = r; from[j] = i; next.push(j); } row = next; } return [o, from]; };
    const [lip] = spread(head[2], 14), [lid, from] = spread(head[1], 16), A = new Float32Array(n * 3), B = new Float32Array(n * 3), up = new Float32Array(n), out = new Float32Array(n);
    // round the eye: up is 1 in the middle of the upper lid and -1 in the middle of the lower one, out is -1 at the nose and 1 at the temple
    for (let r = -1; r <= 16; r++) for (let i = 0; i < n; i++) if (lid[i] === r && (r <= 0 || from[i] >= 0)) { if (r > 0) { up[i] = up[from[i]]; out[i] = out[from[i]]; } else { const x = (Math.abs(P[i * 3]) - 0.0318) / 0.0118, y = (P[i * 3 + 1] - 1.6437) / 0.0045, l = Math.hypot(x, y) || 1; up[i] = y / l; out[i] = x / l; } }
    for (let s = 0; s < 3; s++) { const u = up.slice(), v = out.slice(); for (let i = 0; i < n; i++) if (lid[i] > 0 && lid[i] < 16) { let a = u[i] * 2, b = v[i] * 2, w = 2; for (const j of near[i]) if (lid[j] === lid[i]) { a += u[j]; b += v[j]; w++; } up[i] = a / w; out[i] = b / w; } }
    for (let i = 0; i < n; i++) { A[i * 3] = lip[i]; A[i * 3 + 1] = lid[i]; A[i * 3 + 2] = up[i]; B[i * 3] = out[i]; } return { lip, lid, up, out, A, B };
  })();

  // where hair begins is told by who makes it: HAIR.inside (49_avatar_hair.js), how far inside the hairline a place on the head at rest lies (meters)
  const scalp = (x, y, z) => SM(-0.004, 0.009, HAIR.inside(x, y, z));

  // ----------------------------------------------------------------------------- the photographs, and what is taken from them
  const PHOTO = {}, HEADS = ['yfl', 'yml', 'ofl', 'oml', 'yfd', 'ymd', 'ofd', 'omd']; const read = n => new Promise(ok => { const im = new Image(); im.onload = () => { const t = PHOTO[n] = new THREE.Texture(im); t.minFilter = THREE.LinearFilter; t.generateMipmaps = false; t.needsUpdate = true; ok(); }; im.onerror = ok; HUMAN.skin(n).then(a => { if (a) im.src = a; else ok(); }, ok); });
  const all = Promise.all([...HEADS, 'body_l', 'body_d'].map(read)), target = (w, h, o = {}) => new THREE.WebGLRenderTarget(w, h, Object.assign({ minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter, generateMipmaps: false, depthBuffer: false, stencilBuffer: false }, o));
  let GRAIN = null, GM = null; const grainMats = () => GM || (GM = grainers());
  function grainers() {
    const blur = FSQ.mat(`uniform sampler2D tP; uniform vec2 uD; uniform float uG; float lm( vec3 c ) { return log( dot( c, vec3( 0.30, 0.59, 0.11 ) ) + 0.002 ); } vec3 get( vec2 u ) { vec3 c = texture2D( tP, u ).rgb; return uG > 0.5 ? pow( c, vec3( 2.2 ) ) : c * c; }
void main() { vec3 a = get( vU ), s = vec3( 0.0 ); float l = lm( a ), w = 0.0; for ( float i = -12.0; i < 12.5; i += 1.0 ) { vec3 b = get( vU + uD * i ); float d = lm( b ) - l, k = exp( - i * i / 72.0 - d * d * 5.5 ); s += b * k; w += k; } gl_FragColor = vec4( sqrt( s / w ), 1.0 ); }`, { tP: { value: null }, uD: { value: new THREE.Vector2() }, uG: { value: 1 } });
    const U = { uC: { value: 0 } }; for (let i = 0; i < 4; i++) { U['tA' + i] = { value: null }; U['tB' + i] = { value: null }; } const pack = FSQ.mat(`uniform sampler2D tA0, tA1, tA2, tA3, tB0, tB1, tB2, tB3; float r( sampler2D a, sampler2D b ) { vec3 p = pow( texture2D( a, vU ).rgb, vec3( 2.2 ) ), q = texture2D( b, vU ).rgb, w = vec3( 0.30, 0.59, 0.11 ); return sqrt( clamp( ( dot( p, w ) + 0.0015 ) / ( dot( q * q, w ) + 0.0015 ) * 0.5, 0.0, 1.0 ) ); }
void main() { gl_FragColor = vec4( r( tA0, tB0 ), r( tA1, tB1 ), r( tA2, tB2 ), r( tA3, tB3 ) ); }`, U); return { blur, pack, U };
  }
  function grain() {               // what is finer than half a centimeter, for all eight at once: how much lighter or darker a dot is than what lies round it, leaving out what is of another kind (hair beside skin, a lip beside a cheek)
    if (GRAIN) return GRAIN; const half = HDR_OK ? THREE.HalfFloatType : THREE.UnsignedByteType, { blur, pack, U } = grainMats();
    const A = target(HW, HH, { type: half }), low = HEADS.map(() => target(HW >> 1, HH >> 1, { type: half })); HEADS.forEach((n, i) => { blur.uniforms.tP.value = PHOTO[n]; blur.uniforms.uG.value = 1; blur.uniforms.uD.value.set(2 / HW, 0); FSQ.draw(blur, A); blur.uniforms.tP.value = A.texture; blur.uniforms.uG.value = 0; blur.uniforms.uD.value.set(0, 2 / HH); FSQ.draw(blur, low[i]); });
    const out = [0, 1].map(k => { const o = target(HW, HH); for (let i = 0; i < 4; i++) { U['tA' + i].value = PHOTO[HEADS[k * 4 + i]]; U['tB' + i].value = low[k * 4 + i].texture; } FSQ.draw(pack, o); return o.texture; });
    blur.dispose(); pack.dispose(); GM = null; A.dispose(); for (const l of low) l.dispose(); for (const n of HEADS) { PHOTO[n].dispose(); } return GRAIN = { light: out[0], dark: out[1] };
  }

  // ----------------------------------------------------------------------------- the picture itself, drawn face by face where each lies on it
  const PAINT = NOISE_GLSL + `
varying vec2 vU0; varying vec3 vP; varying vec4 vF, vG; uniform sampler2D tL, tD; uniform vec4 uMix, uWho, uA, uB, uC, uMole[ 6 ], uGrow, uGrow2; uniform vec3 uTone, uHair, uLip, uLid, uLine, uBlush;
// uMix: young woman, young man, old woman, old man; uWho: dark skin, age, frame, seed; uA: redness, freckles, shadows under the eyes, shaved beard; uB: lipstick, gloss, eyeliner, eye shadow; uC: blush, stubble on the scalp, pores, shine
float sq( float x ) { return x * x; }
float hh( vec3 p ) { p = fract( p * 0.1031 ); p += dot( p, p.zyx + 31.32 ); return fract( ( p.x + p.y ) * p.z ); }
vec3 hh3( vec3 p ) { p = fract( p * vec3( 0.1031, 0.1030, 0.0973 ) ); p += dot( p, p.yxz + 33.33 ); return fract( ( p.xxy + p.yxx ) * p.zyx ); }
float n3( vec3 p ) { vec3 i = floor( p ), f = p - i; f = f * f * ( 3.0 - 2.0 * f ); return mix( mix( mix( hh( i ), hh( i + vec3( 1, 0, 0 ) ), f.x ), mix( hh( i + vec3( 0, 1, 0 ) ), hh( i + vec3( 1, 1, 0 ) ), f.x ), f.y ), mix( mix( hh( i + vec3( 0, 0, 1 ) ), hh( i + vec3( 1, 0, 1 ) ), f.x ), mix( hh( i + vec3( 0, 1, 1 ) ), hh( i + 1.0 ), f.x ), f.y ), f.z ); }
float g3( vec3 d, vec3 s ) { d /= s; return exp( - dot( d, d ) ); }
float grainOf( sampler2D t, vec4 m ) { vec4 a = texture2D( t, vU0 ); return dot( log( max( a * a * 2.0, 0.06 ) ), m ); }
// spots strewn at random: a grid of cells in space, each with one spot or none
float spots( vec3 p, float size, float share, float r0, float r1 ) { p /= size; vec3 i = floor( p - 0.5 ); float s = 0.0; for ( int k = 0; k < 8; k ++ ) { vec3 c = i + vec3( float( k & 1 ), float( k >> 1 & 1 ), float( k >> 2 ) ), h = hh3( c + uWho.w ), o = hh3( c + 71.7 + uWho.w ); if ( h.x > share ) continue; float r = mix( r0, r1, h.y * h.y ), d = length( p - c - o ) * size; s = max( s, smoothstep( r, r * 0.35, d ) * ( 0.35 + 0.65 * h.z ) ); } return s; }
const vec3 MEL = vec3( 0.36, 0.66, 1.0 ), HEM = vec3( 0.05, 0.66, 0.50 );      // what pigment and what blood take out of the light

float hair_ = 0.0;
void skin( out vec3 c, out float h, out float ro, out float po ) {
 vec3 p = vP, q = vec3( abs( p.x ), p.yz ); float lip = vF.x, lid = vF.y, up = vF.z, ou = vF.w, seam = vG.x, dark = uWho.x, age = uWho.y, n1 = n3( p / 15.0 + uWho.w ), n2 = n3( p / 5.5 + 9.0 + uWho.w ), n4 = n3( p / 2.1 + 5.0 ), n5 = fb( vU0 * vec2( 348.0, 184.0 ), 1e4 );
#ifdef BODY
 float eyes = 1.0, mouth = 1.0, face = 0.0, nose = 0.0, hairy = 0.0;
#else
 float eyes = smoothstep( 4.0, 7.5, lid ), mouth = smoothstep( 6.4, 8.2, lip ), nose = g3( q - vec3( 0.0, -12.0, 146.0 ), vec3( 15.0, 17.0, 20.0 ) ), face = smoothstep( 60.0, 95.0, p.z ), hairy = smoothstep( -6.0, 13.0, vG.y + ( n2 - 0.5 ) * 5.0 + ( n4 - 0.5 ) * 3.0 );
#endif
 float edge = smoothstep( 2.0, 22.0, seam ), gl = grainOf( tL, uMix ), gd = grainOf( tD, uMix ), g = exp( mix( gl, gd, dark ) );
#ifdef BODY
 g = 1.0;
#endif
 float fine = ( g - 1.0 ) * eyes * mouth * edge * smoothstep( -3.0 - 12.0 * dark, -22.0 - 26.0 * dark, vG.y ) * ( 1.0 - min( dark * 1.6, 1.0 ) * smoothstep( 34.0, 48.0, q.x ) * smoothstep( -12.0, 10.0, p.y ) );      // (nothing of the hair on the photographs, which went on a little further down)
 // ---- blood and pigment, in broad patches
 float H = ( n1 - 0.5 ) * 0.24 + ( n2 - 0.5 ) * 0.22 + ( n4 - 0.5 ) * 0.17, M = ( n3( p / 11.0 + 40.0 ) - 0.5 ) * 0.10 + ( n4 - 0.5 ) * 0.07 + ( n5 - 0.5 ) * 0.10;
#ifndef BODY
 H += 0.42 * g3( q - vec3( 0.0, -15.0, 150.0 ), vec3( 12.0, 11.0, 16.0 ) ) + 0.44 * g3( q - vec3( 14.0, -20.0, 137.0 ), vec3( 8.0, 9.0, 10.0 ) ) + 0.36 * g3( q - vec3( 37.0, -7.0, 122.0 ), vec3( 19.0, 16.0, 30.0 ) ) + 0.28 * smoothstep( 72.0, 80.0, q.x ) * smoothstep( 50.0, 30.0, p.z ) * smoothstep( -34.0, -24.0, p.y )
  + 0.10 * g3( q - vec3( 0.0, -77.0, 133.0 ), vec3( 16.0, 12.0, 20.0 ) ) + 0.12 * g3( q - vec3( 17.0, 15.0, 126.0 ), vec3( 9.0, 11.0, 14.0 ) ) - 0.08 * g3( q - vec3( 0.0, 68.0, 130.0 ), vec3( 46.0, 24.0, 40.0 ) ) + 0.20 * smoothstep( 9.0, 2.5, lid );
 M += 0.05 * smoothstep( 20.0, 60.0, q.x ) * face + 0.05 * smoothstep( -70.0, -95.0, p.y ) + smoothstep( 10.0, 5.0, lid ) * ( up > 0.0 ? 0.09 : 0.05 ) + ( 0.05 + 0.12 * dark ) * g3( q - vec3( 26.0, 12.0, 124.0 ), vec3( 15.0, 7.0, 14.0 ) ) + 0.05 * dark * g3( q - vec3( 0.0, -45.0, 140.0 ), vec3( 32.0, 22.0, 30.0 ) );
 { float t = uA.z * ( g3( q - vec3( 23.0, 11.5, 125.0 ), vec3( 13.0, 5.5, 14.0 ) ) + 0.5 * g3( q - vec3( 17.0, 17.0, 126.0 ), vec3( 6.0, 7.0, 12.0 ) ) ); M += 0.22 * t; H += 0.22 * t; }
 H += uA.x * ( 0.16 + 0.5 * g3( q - vec3( 34.0, -8.0, 122.0 ), vec3( 22.0, 17.0, 32.0 ) ) + 0.4 * nose );
#endif
 H *= 1.0 - 0.45 * dark; c = uTone * exp( - MEL * M - HEM * H );
#ifdef BODY
 { float leg = vF.z * smoothstep( -690.0, -1080.0, p.y ) * smoothstep( -1570.0, -1465.0, p.y ); vec3 a = pow( texture2D( tL, vU0 ).rgb, vec3( 2.2 ) ) / mix( vec3( 0.707, 0.428, 0.265 ), vec3( 0.525, 0.265, 0.166 ), leg ), b = pow( texture2D( tD, vU0 ).rgb, vec3( 2.2 ) ) / mix( vec3( 0.108, 0.0403, 0.0184 ), vec3( 0.092, 0.0340, 0.0150 ), leg ); c *= exp( mix( log( max( a, 0.02 ) ), log( max( b, 0.02 ) ), dark ) * vG.w ); }      // (palms, soles, nails, knuckles, as they were photographed; leg: from the thighs down to the ankles the photographs get darker and redder than arms and feet are, which nobody's legs do; nothing on neck and trunk, where the light of the studio changes from one to the other)
#endif
 // ---- the grain of the photographs: a crease is a little darker and redder than what it runs through
 c *= pow( vec3( max( 1.0 + fine, 0.3 ) ), vec3( 0.75, 1.05, 1.20 ) );
 // ---- pores, where skin is oily
 vec4 w = wor( vU0 * vec2( HW, HH ) / 1.9, 1e4 ); po = clamp( 0.18 + 0.75 * nose + 0.55 * g3( q - vec3( 27.0, -9.0, 128.0 ), vec3( 14.0, 15.0, 20.0 ) ) + 0.35 * g3( q - vec3( 0.0, 62.0, 132.0 ), vec3( 38.0, 20.0, 30.0 ) ) + 0.35 * g3( q - vec3( 0.0, -72.0, 134.0 ), vec3( 18.0, 14.0, 20.0 ) ), 0.0, 1.0 ) * eyes * mouth;
 float dot_ = smoothstep( 0.42, 0.10, w.x ) * ( 0.35 + 0.65 * w.z ) * po * ( 0.45 + uC.z ); c *= 1.0 - dot_ * vec3( 0.10, 0.15, 0.18 );
 ro = 0.60 - 0.09 * po * ( 0.5 + uC.w ) - 0.10 * uC.w + 0.10 * ( n2 - 0.5 ) + 0.08 * ( n5 - 0.5 ); h = - 0.045 * dot_ + 0.012 * ( n5 - 0.5 ) + fine * mix( 0.45, 1.5, age );
 // ---- freckles, sun spots, moles
 { float sun = smoothstep( 30.0, 90.0, p.z ) * smoothstep( -60.0, -10.0, p.y ) * ( 0.25 + 0.75 * max( g3( q - vec3( 26.0, 0.0, 128.0 ), vec3( 26.0, 20.0, 30.0 ) ), g3( q - vec3( 0.0, 5.0, 140.0 ), vec3( 24.0, 22.0, 30.0 ) ) ) ), f = 0.0;
#ifdef BODY
  sun = 0.35;
#endif
  if ( uA.y > 0.01 ) f = max( spots( p, 3.1, uA.y * sun * ( 0.5 + n1 ) * 0.95, 0.35, 1.25 ), 0.75 * spots( p + 33.0, 1.9, uA.y * sun * 0.8, 0.25, 0.7 ) ) * eyes * mouth; c *= exp( - MEL * f * ( 0.85 - 0.45 * dark ) );
  f = spots( p + 7.0, 17.0, 0.10 + 0.25 * age, 0.4, 1.1 + 2.4 * age * age ) * eyes * mouth * ( 1.0 - hairy ); c *= exp( - MEL * f * ( 0.25 + 0.45 * age ) );
  for ( int i = 0; i < 6; i ++ ) if ( uMole[ i ].w > 0.0 ) { float d = length( p - uMole[ i ].xyz + ( vec3( n4, n2, n5 ) - 0.5 ) * 0.7 ), r = uMole[ i ].w, k = smoothstep( r, r * 0.55, d ); c *= exp( - vec3( 0.75, 1.15, 1.35 ) * k * ( 1.0 - 0.3 * dark ) ); h += 0.30 * smoothstep( r, 0.0, d ) * r; } }
#ifndef BODY
 // ---- the beard under a shaved skin
 { float top = -25.0 - 13.0 * smoothstep( 20.0, 32.0, q.x ) + 0.04 * sq( max( q.x - 36.0, 0.0 ) ), b = smoothstep( top + 4.0, top - 6.0, p.y + ( n2 - 0.5 ) * 5.0 ) * smoothstep( 44.0, 62.0, p.z + 0.4 * ( - 40.0 - p.y ) ) * smoothstep( 6.0, 8.5, lip ) * smoothstep( 3.0, 30.0, seam ) * uA.w * ( 0.75 + 0.5 * n1 ); vec4 s = wor( vU0 * vec2( HW, HH ) / 1.25 + 0.3, 1e4 ); float t = smoothstep( 0.45, 0.10, s.x ) * step( 0.15, s.z );
  c *= mix( vec3( 1.0 ), vec3( 0.60, 0.70, 0.78 ), b * 0.75 ); c = mix( c, uHair * 0.6 + c * 0.15, t * b * 0.50 ); h += t * b * 0.03; ro += 0.05 * b; }
 // ---- the scalp: where hairs grow, and how thickly. They are laid on when the skin is drawn, from a tile as fine as they are
 c = mix( c, c * vec3( 1.03, 1.0, 0.98 ), hairy ); ro = mix( ro, 0.56, hairy * uC.y ); hair_ = hairy * uC.y * ( 0.80 + 0.40 * n1 ) * ( 0.86 + 0.28 * n2 );
 // ---- lips
 { float low = step( p.y, -45.2 ), rim = 6.45 + 0.35 * low + ( n4 - 0.5 ) * 0.45, l = smoothstep( rim + 1.25, rim - 1.75, lip ), stick = smoothstep( 0.18, -0.18, lip - 6.5 - 0.35 * low - ( n2 - 0.5 ) * 0.22 ) * uB.x, x = p.x * 0.95 + ( n2 - 0.5 ) * 1.6, line = vn( vec2( x + 500.0, lip * 0.10 + low * 7.0 ), 1e4 ), li2 = vn( vec2( x * 2.3 + 90.0, lip * 0.22 + low * 3.0 ), 1e4 ), wet = smoothstep( 1.6, -0.4, lip );
  vec3 nat = uTone * mix( vec3( 0.78, 0.42, 0.455 ), low > 0.5 ? vec3( 1.02, 0.80, 0.86 ) : vec3( 0.84, 0.66, 0.72 ), dark ) * ( 1.0 - 0.10 * ( 1.0 - low ) ); nat *= ( 0.86 + 0.20 * line + 0.10 * li2 ) * ( 0.92 + 0.16 * n2 ); nat = mix( nat, uTone * vec3( 0.84, 0.62, 0.62 ), min( 0.45 * smoothstep( 0.35, 1.0, age ) + 0.45 * ( 1.0 - uWho.z ), 0.75 ) * ( 1.0 - dark ) ); nat = mix( nat, nat * vec3( 0.80, 0.55, 0.55 ), wet );
  float fur = smoothstep( 0.42, 0.05, line ) * 0.8 + smoothstep( 0.38, 0.05, li2 ) * 0.5; c = mix( c, nat, l * 0.94 ); c = mix( c, uLip * mix( 0.80, 0.50, dark ) * ( 0.80 + 0.22 * line + 0.08 * li2 ) * mix( 1.0, 0.72, wet ), stick * 0.86 ); c *= 1.0 - 0.17 * fur * l;
  h += l * ( - 0.13 * fur * smoothstep( -1.0, 2.5, lip ) + 0.02 * ( li2 - 0.5 ) ) + 0.10 * exp( - sq( ( lip - rim - 0.7 ) / 0.8 ) ) * ( 1.0 - low ); float shine = mix( 0.42, mix( 0.46, 0.20, uB.y ), uB.x ); shine = mix( shine, 0.26, uB.y * 0.8 * ( 1.0 - uB.x ) ); ro = mix( ro, clamp( shine - 0.10 * wet + 0.16 * ( 1.0 - line ) + 0.20 * ( n4 - 0.5 ) + 0.14 * ( n2 - 0.5 ), 0.14, 0.8 ), max( l, stick ) ); po *= 1.0 - l; }
 // ---- the lids: their wet edge, where the lashes stand, liner and shadow
 { float u = smoothstep( -0.15, 0.25, up ), rimw = smoothstep( 2.4, 1.2, lid ), lash = exp( - sq( ( lid - 2.7 ) / 0.75 ) );
  c = mix( c, uTone * mix( vec3( 1.00, 0.68, 0.66 ), vec3( 1.5, 1.05, 1.05 ), dark ), rimw * 0.80 ); ro = mix( ro, 0.24, rimw ); 
#ifdef SMALL
  lash = smoothstep( 4.6, 3.0, lid ) * smoothstep( 0.4, 1.4, lid ); c = mix( c, vec3( 0.012, 0.008, 0.007 ), lash * mix( 0.45, 0.92, u ) ); c *= 1.0 - 0.22 * smoothstep( 8.5, 4.0, lid ) * u;
#else
  c = mix( c, c * vec3( 0.34, 0.27, 0.26 ), lash * mix( 0.22, 0.62, u ) * ( 0.8 + 0.4 * n4 ) );
#endif
 
  float sh = u * smoothstep( 13.0, 5.0, lid - 2.0 * smoothstep( 0.0, 1.0, ou ) ) * smoothstep( 1.0, 2.6, lid ), e2 = uB.w * ( 0.92 * sh + 0.35 * ( 1.0 - u ) * smoothstep( 6.0, 2.5, lid ) * smoothstep( 1.0, 2.2, lid ) * smoothstep( -0.4, 0.8, ou ) ); c = mix( c, uLid * ( 0.75 + 0.5 * n4 ), min( e2 * 1.2, 0.96 ) );
  float th = 2.8 + uB.z * ( 1.1 + 1.1 * smoothstep( -0.6, 0.9, ou ) ), ln = u * smoothstep( th + 0.35, th - 0.35, lid ) * smoothstep( 1.5, 2.1, lid ) + ( 1.0 - u ) * 0.7 * smoothstep( 0.35, 0.8, uB.z ) * smoothstep( 3.6, 3.0, lid ) * smoothstep( 1.6, 2.2, lid ) * smoothstep( -0.5, 0.5, ou );
  vec2 a = vec2( 45.0, 24.2 ), b = vec2( 45.0 + 7.0 * uB.z, 24.2 + 5.5 * uB.z * uB.z ), d = b - a; float t = clamp( dot( q.xy - a, d ) / max( dot( d, d ), 1e-3 ), 0.0, 1.0 ), wing = smoothstep( 0.25, -0.10, length( q.xy - a - d * t ) - 0.70 * ( 1.0 - t ) ) * step( 90.0, p.z ) * step( 0.3, uB.z ) * step( 1.6, lid ); ln = max( ln * smoothstep( 0.02, 0.12, uB.z ), wing ); c = mix( c, uLine, ln * 0.93 ); ro = mix( ro, 0.5, ln ); }
 // ---- blush
 { float b = g3( q - vec3( 43.0, -3.0, 116.0 ), vec3( 17.0, 11.0, 26.0 ) ) + 0.5 * g3( q - vec3( 56.0, 9.0, 104.0 ), vec3( 13.0, 9.0, 20.0 ) ); c = mix( c, c * uBlush / max( max( uBlush.r, uBlush.g ), uBlush.b ), clamp( b, 0.0, 1.0 ) * uC.x * 0.46 ); }
#endif
#ifdef SMALL
 c *= mix( vec3( 1.0 ), pow( vec3( vG.z ), vec3( 0.80, 1.05, 1.12 ) ), 0.85 ) * pow( vec3( max( 1.0 + fine, 0.4 ) ), vec3( 0.6 ) );
 { float t = ( q.x - 12.0 ) / 45.0, w2 = 3.7 * uGrow.w * mix( 1.0, 0.35, smoothstep( 0.35, 1.0, t ) ), d = abs( p.y - 41.0 - 25.3 * t + 25.8 * t * t ) / max( w2, 0.01 ); hair_ = uGrow.w > 0.0 ? 0.92 * smoothstep( 1.05, 0.45, d + ( n4 - 0.5 ) * 0.4 ) * smoothstep( -0.05, 0.12, t ) * smoothstep( 1.06, 0.86, t ) * face : 0.0;      // brows
  float top = -25.0 - 13.0 * smoothstep( 20.0, 32.0, q.x ) + 0.04 * sq( max( q.x - 36.0, 0.0 ) ), b = smoothstep( top + 4.0, top - 6.0, p.y ) * smoothstep( 40.0, 60.0, p.z + 0.4 * ( - 40.0 - p.y ) ) * smoothstep( 6.0, 8.0, lip ), up = smoothstep( -40.0, -36.0, p.y ) * smoothstep( 32.0, 26.0, q.x ), ch = smoothstep( 27.0, 20.0, q.x ) * smoothstep( -52.0, -58.0, p.y );
  hair_ = max( hair_, b * mix( mix( uGrow.x, uGrow.z, ch ), uGrow.y, up ) * ( 0.80 + 0.4 * n4 ) ); }
#endif
 c = clamp( c, 0.002, 0.95 ); ro = clamp( ro, 0.12, 0.9 );
}
`.replace(/HW, HH/g, HW + '.0, ' + HH + '.0');

  // the faces as they lie on a picture, each point with where it is on somebody of middling shape. Round the edges goes a hem, so that nothing foreign is mixed in there when the picture is seen small
  const invert = f => { const N = 1024, T = Float32Array.from({ length: N + 1 }, (_, i) => f(i / N)); return x => { let a = 0, b = N; while (b - a > 1) { const m = a + b >> 1; if (T[m] <= x) a = m; else b = m; } return (a + clamp((x - T[a]) / Math.max(T[b] - T[a], 1e-9), 0, 1)) / N; }; };
  let SHEET = null; function sheets() {
    if (SHEET) return SHEET; const iu = invert(WU), iv = invert(WV), P = HUMAN.rest, loop = [], ID = k => HUMAN.PARTS.indexOf(k), touch = new Map();
    for (let f = 0; f < HUMAN.part.length; f++) for (let k = 0; k < 4; k++) { const i = HUMAN.rv[HUMAN.quads[f * 4 + k]], s = touch.get(i) || touch.set(i, new Set()).get(i); s.add(HUMAN.part[f]); } for (const [i, s] of touch) if (s.has(ID('head')) && s.has(ID('neck'))) loop.push(i);      // (where the head's picture ends and the body's begins)
    const make = (H, parts, body) => {
      const { rv, uv, quads: Q, part } = H, pts = H.points ? H.points(P) : P, use = [], pos = [], u0 = [], po = [], F = [], G = [], ix = [], at = new Int32Array(rv.length).fill(-1), A = body ? null : H.points(RING.A), B = body ? null : H.points(RING.B), O = body || !HUMAN.ao ? null : (() => { const a = new Float32Array(HUMAN.n * 3); for (let i = 0; i < HUMAN.n; i++) a[i * 3] = HUMAN.ao[i]; return H.points(a); })(), want = parts.map(ID), own = body ? (() => { const T = new Set([ID('trunk'), ID('neck')]), edge = []; for (const [i, s] of touch) if ([...s].some(k => T.has(k)) && [...s].some(k => !T.has(k))) edge.push(i); return i => { if ([...touch.get(i)].some(k => T.has(k))) return 0; let s = 1e9; for (const e of edge) s = Math.min(s, (P[e * 3] - P[i * 3]) ** 2 + (P[e * 3 + 1] - P[i * 3 + 1]) ** 2 + (P[e * 3 + 2] - P[i * 3 + 2]) ** 2); return SM(0.005, 0.11, Math.sqrt(s)); }; })() : null;
      const add = (d, U, V) => { const i = rv[d] * 3, x = pts[i], y = pts[i + 1], z = pts[i + 2]; pos.push(U * 2 - 1, V * 2 - 1, 0); u0.push(body ? U : iu(U), body ? V : iv(V)); po.push((x - MID[0]) * 1000, (y - MID[1]) * 1000, (z - MID[2]) * 1000); F.push(...(body ? [14, 16, HUMAN.limb[rv[d]] === 1 || HUMAN.limb[rv[d]] === 2 ? 1 : 0, 0] : [A[i], A[i + 1], A[i + 2], B[i]])); let s = 1e9; for (const l of loop) { const e = (P[l * 3] - x) ** 2 + (P[l * 3 + 1] - y) ** 2 + (P[l * 3 + 2] - z) ** 2; if (e < s) s = e; } G.push(Math.sqrt(s) * 1000, (body ? -99 : HAIR.inside(x, y, z) * 1000), O ? O[i] / 255 : 1, own ? own(rv[d]) : 0); return pos.length / 3 - 1; };
      for (let f = 0; f < part.length; f++) { if (!want.includes(part[f])) continue; const q = [0, 1, 2, 3].map(k => { const d = Q[f * 4 + k]; if (at[d] < 0) at[d] = add(d, uv[d * 2], uv[d * 2 + 1]); return d; }); use.push(q); }
      const edge = new Map(); for (const q of use) for (let k = 0; k < 4; k++) { const a = q[k], b = q[(k + 1) % 4], e = Math.min(a, b) * 65536 + Math.max(a, b); edge.set(e, edge.has(e) ? null : [a, b]); }
      const out = new Map(); for (const e of edge.values()) if (e) { const [a, b] = e, dx = uv[b * 2] - uv[a * 2], dy = uv[b * 2 + 1] - uv[a * 2 + 1], l = Math.hypot(dx, dy) || 1; for (const d of [a, b]) { const o = out.get(d) || out.set(d, [0, 0]).get(d); o[0] += dy / l; o[1] -= dx / l; } }
      const turn = use.reduce((s, q) => { const [a, b, c] = q; return s + (uv[b * 2] - uv[a * 2]) * (uv[c * 2 + 1] - uv[a * 2 + 1]) - (uv[b * 2 + 1] - uv[a * 2 + 1]) * (uv[c * 2] - uv[a * 2]); }, 0) < 0 ? -1 : 1, hem = new Map(); for (const [d, o] of out) { const l = Math.hypot(...o) || 1; hem.set(d, add(d, uv[d * 2] + o[0] / l * turn * 0.012, uv[d * 2 + 1] + o[1] / l * turn * 0.012)); }
      for (const e of edge.values()) if (e) { const [a, b] = e; ix.push(at[a], at[b], hem.get(b), at[a], hem.get(b), hem.get(a)); } for (const q of use) ix.push(at[q[0]], at[q[1]], at[q[2]], at[q[0]], at[q[2]], at[q[3]]);
      const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('aU', new THREE.Float32BufferAttribute(u0, 2)); g.setAttribute('aO', new THREE.Float32BufferAttribute(po, 3)); g.setAttribute('aF', new THREE.Float32BufferAttribute(F, 4)); g.setAttribute('aG', new THREE.Float32BufferAttribute(G, 4)); g.setIndex(ix); return g;
    };
    return SHEET = [make(HUMAN.fine(['head', 'lids', 'lips', 'neck']), ['head', 'lids', 'lips'], false), make(HUMAN, ['neck', 'trunk', 'armR', 'armL', 'handR', 'handL', 'legR', 'legL', 'footR', 'footL'], true)];
  }
  const U = { tL: { value: null }, tD: { value: null }, uMix: { value: new THREE.Vector4() }, uWho: { value: new THREE.Vector4() }, uA: { value: new THREE.Vector4() }, uB: { value: new THREE.Vector4() }, uC: { value: new THREE.Vector4() }, uMole: { value: Array.from({ length: 6 }, () => new THREE.Vector4()) }, uTone: { value: new THREE.Color() }, uHair: { value: new THREE.Color() }, uLip: { value: new THREE.Color() }, uLid: { value: new THREE.Color() }, uLine: { value: new THREE.Color() }, uBlush: { value: new THREE.Color() }, uGrow: { value: new THREE.Vector4() }, uGrow2: { value: new THREE.Vector4() } };
  let EASEL = null; function easel() {
    if (EASEL) return EASEL; const mat = (body, relief, small) => new THREE.ShaderMaterial({ uniforms: U, defines: Object.assign(body ? { BODY: 1 } : {}, relief ? { RELIEF: 1 } : {}, small ? { SMALL: 1 } : {}), depthTest: false, depthWrite: false, toneMapped: false, blending: THREE.NoBlending, side: THREE.DoubleSide,
      vertexShader: 'attribute vec2 aU; attribute vec3 aO; attribute vec4 aF, aG; varying vec2 vU0; varying vec3 vP; varying vec4 vF, vG;\nvoid main() { vU0 = aU; vP = aO; vF = aF; vG = aG; gl_Position = vec4( position.xy, 0.0, 1.0 ); }',
      fragmentShader: PAINT + 'void main() { vec3 c; float h, ro, po; skin( c, h, ro, po );\n#ifdef RELIEF\n gl_FragColor = vec4( h, ro, 1.0, 1.0 );\n#elif defined( SMALL )\n gl_FragColor = vec4( mix( c * 12.92, pow( c, vec3( 0.41666 ) ) * 1.055 - 0.055, step( 0.0031308, c ) ), clamp( hair_, 0.0, 1.0 ) );\n#else\n gl_FragColor = vec4( sqrt( c ), max( po * 0.45, hair_ > 0.02 ? 0.5 + 0.5 * min( hair_, 1.0 ) : 0.0 ) );\n#endif\n}' });
    const sc = new THREE.Scene(), mesh = new THREE.Mesh(sheets()[0], null); mesh.frustumCulled = false; sc.add(mesh); return EASEL = { sc, mesh, cam: new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1), mats: [[mat(false, false), mat(false, true)], [mat(true, false), mat(true, true)]], small: mat(false, false, true),
      // heights (mm) into how they rise from one dot to the next, a fifth of a millimeter at most
      slope: FSQ.mat(`uniform sampler2D tH; uniform vec2 uS; void main() { vec2 e = 1.0 / uS; vec4 a = texture2D( tH, vU ); float x0 = texture2D( tH, vU - vec2( e.x, 0.0 ) ).r, x1 = texture2D( tH, vU + vec2( e.x, 0.0 ) ).r, y0 = texture2D( tH, vU - vec2( 0.0, e.y ) ).r, y1 = texture2D( tH, vU + vec2( 0.0, e.y ) ).r; gl_FragColor = vec4( clamp( vec2( x1 - x0, y1 - y0 ) * 2.5 + 0.5, 0.0, 1.0 ), a.g, a.b ); }`, { tH: { value: null }, uS: { value: new THREE.Vector2() } }) };
  }
  // Their programs are asked for together (the graphics driver works on several at a time), and nothing is painted until they are there: painting() says so
  let asked = null, done = false; function painting() { if (done) return true; if (!asked) { const E = easel(), G = grainMats(); asked = FSQ.ask([...E.mats[0], ...E.mats[1], E.small, E.slope, G.blur, G.pack], target(4, 4)); } if (!asked.ready()) return false; asked.take(); return done = true; }
  function draw(which, relief, rt, back, m) { const E = easel(), rt0 = renderer.getRenderTarget(), au = renderer.shadowMap.autoUpdate, cc = renderer.getClearColor(new THREE.Color()).clone(), ca = renderer.getClearAlpha(); renderer.shadowMap.autoUpdate = false; E.mesh.geometry = sheets()[which]; E.mesh.material = m || E.mats[which][relief ? 1 : 0]; renderer.setRenderTarget(rt); renderer.setClearColor(back, m ? 0 : 0.3); renderer.clear(true, false, false); renderer.setClearColor(cc, ca); const ac = renderer.autoClear; renderer.autoClear = false; renderer.render(E.sc, E.cam); renderer.autoClear = ac; renderer.setRenderTarget(rt0); renderer.shadowMap.autoUpdate = au; }

  // what of a character is on the picture: these and nothing else decide whether it has to be drawn anew
  const lum = c => 0.30 * c.r + 0.59 * c.g + 0.11 * c.b, num = (v, d) => typeof v === 'number' ? v : d, REF = [Math.log(0.42), Math.log(0.052)];
  const TONE = [0.30, 0.395, 0.45], TONE_GLSL = `vec3 skinTone( vec3 c ) { return c * ( 1.0 - smoothstep( 0.10, 0.70, dot( c, vec3( 0.30, 0.59, 0.11 ) ) ) * vec3( ${TONE.map(x => x.toFixed(3)).join(', ')} ) ); }\n`;
  const tone = hex => { const w = C(hex), q = SM(0.10, 0.70, lum(w)); w.r *= 1 - TONE[0] * q; w.g *= 1 - TONE[1] * q; w.b *= 1 - TONE[2] * q; return w; };
  function told(c) {
    const bare = c.hair === 'bare', hair = c.hairC === undefined ? 0x2e2018 : c.hairC, o = { skin: c.skin, f: clamp(num(c.frame, 0), 0, 1), age: clamp(num(c.age, 0.15), 0, 1), seed: num(c.faceSeed, 0) };
    return Object.assign(o, { A: [num(c.rosy, 0), num(c.freckles, 0), num(c.tired, 0), num(c.shave, 0)], B: [c.lipC >= 0 && c.lipC !== undefined ? num(c.lipK, 0.8) : 0, num(c.lipShine, 0.15), num(c.liner, 0), num(c.lidK, 0)], C: [num(c.blush, 0), bare ? 0 : 1, num(c.pores, 0.5), num(c.shine, 0.3)], moles: Math.round(num(c.moles, 0)), hair, lip: c.lipC >= 0 ? c.lipC : 0, lid: num(c.lidC, 0x8a5a4a), line: num(c.linerC, 0x120d0c), blush: num(c.blushC, 0xd8606a) });
  }
  function setUp(o) {
    const w = tone(o.skin), k = clamp((Math.log(lum(w)) - REF[0]) / (REF[1] - REF[0]), 0, 1), a = smooth01(0.10, 1.0, o.age), f = o.f; U.uTone.value.copy(w); U.uWho.value.set(k, o.age, f, (o.seed * 7.31) % 61); U.uMix.value.set(f * (1 - a), (1 - f) * (1 - a), f * a, (1 - f) * a); U.uA.value.fromArray(o.A); U.uB.value.fromArray(o.B); U.uC.value.fromArray(o.C); U.uHair.value.copy(C(o.hair)); U.uLip.value.copy(C(o.lip)); U.uLid.value.copy(C(o.lid)); U.uLine.value.copy(C(o.line)); U.uBlush.value.copy(C(o.blush));
    const r = mulberry(hashStr('mole' + o.seed) * 1e9 | 0); for (let i = 0; i < 6; i++) { const m = U.uMole.value[i], s = [[34, -18, 124], [22, -34, 133], [46, 14, 116], [-14, 58, 134], [-40, -30, 116], [-26, -62, 124], [52, -44, 100], [-50, 8, 113], [8, -66, 134], [-20, 6, 128]][Math.floor(r() * 10)], b = r(), d = r(), e = r(); if (i < o.moles) m.set(s[0] + (b - 0.5) * 12, s[1] + (d - 0.5) * 12, s[2] + 0, 0.75 + 0.9 * e * e); else m.set(0, 0, 0, 0); }
    for (let i = 0; i < 6; i++) { const m = U.uMole.value[i]; if (m.w > 0) m.z = zAt(m.x, m.y); }
  }
  let front = null; function zAt(x, y) { if (!front) front = HUMAN.surface('head', HUMAN.rest); let a = Math.PI / 2 - Math.sign(x) * 0.2, p = null; for (let i = 0; i < 24; i++) { p = front(a, 1.62 + y / 1000); a += (p[0] * 1000 - x) * 0.006; } return p[2] * 1000; }      // (how far to the front the face is there)

  // ---- a set of pictures for a character, the last few kept
  const SETS = new Map(), size = TEST.bake && !TEST.skin ? 0.5 : 1, SW = 2048 * size, SH = 1344 * size, SB = 1024 * size; let spare = [], work = null, rested = 0;
  function pictures(c) {
    const o = told(c), key = JSON.stringify(o); let s = SETS.get(key); if (s) { SETS.delete(key); SETS.set(key, s); return s; } if (!renderer.capabilities.isWebGL2 || !GRAIN && !HEADS.every(n => PHOTO[n]) || !painting()) return { waiting: true, head: flat(c.skin), body: flat(c.skin), headR: texel([128, 128, 128, 255]), bodyR: texel([128, 128, 128, 255]) };
    s = spare.pop(); const fine = { minFilter: THREE.LinearMipmapLinearFilter, generateMipmaps: true, anisotropy: Math.min(8, MAXANISO) };
    if (!s) { s = { n: 0, rt: [target(SW, SH, fine), target(SW, SH, fine), target(SB, SB, fine), target(SB, SB, fine)] }; [s.head, s.headR, s.body, s.bodyR] = s.rt.map(r => r.texture); } SETS.set(key, s); const half = HDR_OK ? THREE.HalfFloatType : THREE.UnsignedByteType; if (!work) work = [target(SW, SH, { type: half }), target(SB, SB, { type: half })];
    const G = grain(); setUp(o); const t = new THREE.Color().copy(U.uTone.value), back = new THREE.Color(Math.sqrt(t.r), Math.sqrt(t.g), Math.sqrt(t.b)), E = easel();
    clearTimeout(rested); rested = setTimeout(() => { for (const w of work) w.dispose(); }, 4000);      // (what it is painted on by the way takes 30 MB: not kept)
    for (const i of [0, 1]) { U.tL.value = i ? PHOTO.body_l : G.light; U.tD.value = i ? PHOTO.body_d : G.dark; draw(i, false, s.rt[i * 2], back); draw(i, true, work[i], new THREE.Color(0, 0.5, 1)); E.slope.uniforms.tH.value = work[i].texture; E.slope.uniforms.uS.value.set(work[i].width, work[i].height); FSQ.draw(E.slope, s.rt[i * 2 + 1]); }
    return s;
  }

  // for the crowd: one small picture for the head. What grows on it is told by the ids of 49_avatar_brows.js: [cheeks, over the lip, chin]
  const BEARD = { stubble: [0.42, 0.42, 0.42], scruff: [0.6, 0.6, 0.6], stache: [0, 1, 0], goatee: [0, 1, 1], chin: [0, 0, 1], short: [0.9, 0.9, 0.9], full: [1, 1, 1], long: [1, 1, 1], chops: [1, 0, 0] }, BROW = { none: 0, thin: 0.62, arch: 0.85, round: 0.85, thick: 1.3, bushy: 1.4 };
  function small(c, rt, [x, y, w, h]) {
    const G = grain(), o = told(c); setUp(o); U.uGrow.value.set(...(BEARD[c.beard] || [0, 0, 0]), c.brows in BROW ? BROW[c.brows] : 1); U.uC.value.y = 0; U.tL.value = G.light; U.tD.value = G.dark; const t = U.uTone.value.clone().convertLinearToSRGB(), v = rt.viewport.clone(), s = rt.scissor.clone(), on = rt.scissorTest;
    rt.viewport.set(x, y, w, h); rt.scissor.set(x, y, w, h); rt.scissorTest = true; draw(0, false, rt, t, easel().small); rt.viewport.copy(v); rt.scissor.copy(s); rt.scissorTest = on;
  }

  // four and a half centimeters of skin, seen from close by. rg: how steep it is each way, b: how deep down (a pore, a furrow), a: patches
  function relief() {
    if (pore) return pore; const r = new THREE.WebGLRenderTarget(512, 512, { minFilter: THREE.LinearMipmapLinearFilter, magFilter: THREE.LinearFilter, wrapS: THREE.RepeatWrapping, wrapT: THREE.RepeatWrapping, generateMipmaps: true, depthBuffer: false, stencilBuffer: false, anisotropy: Math.min(8, MAXANISO) });
    const m = FSQ.mat(NOISE_GLSL + `
float up( vec2 u ) { vec4 a = wor( u * 34.0, 34.0 ), b = wor( u * 84.0 + 0.5, 84.0 ); float h = 0.30 * ( fb( u * 9.0, 9.0 ) - 0.5 ) + 0.10 * ( vn( u * 26.0 + 3.0, 26.0 ) - 0.5 ) + 0.05 * ( vn( u * 70.0 + 3.0, 70.0 ) - 0.5 );
 return h - 0.055 * smoothstep( 0.30, 0.04, a.x ) * ( 0.35 + 0.65 * a.z ) - 0.010 * exp( - pow( ( b.y - b.x ) / 0.16, 2.0 ) ); }
void main() { float e = 1.0 / 512.0, h = up( vU ); vec4 a = wor( vU * 34.0, 34.0 ); gl_FragColor = vec4( clamp( vec2( up( vU + vec2( e, 0.0 ) ) - h, up( vU + vec2( 0.0, e ) ) - h ) * 11.0 + 0.5, 0.0, 1.0 ), smoothstep( 0.32, 0.06, a.x ) * ( 0.35 + 0.65 * a.z ), fb( vU * 5.0 + 9.0, 5.0 ) ); }`, {});
    FSQ.draw(m, r); m.dispose(); return pore = r.texture;
  }

  // three centimeters of a shaved scalp: how much of each dot is hair
  let crop = null; function stubble() {
    if (crop) return crop; const S = 512, c = mkCanvas(S, S), g = c.getContext('2d'), R = mulberry(90210); g.fillStyle = '#000'; g.fillRect(0, 0, S, S); g.lineCap = 'round'; const N = 66; for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) { const x = (i + R()) / N * S, y = (j + R()) / N * S, a = Math.PI / 2 + (R() - 0.5) * 1.1, l = 8 + 12 * R(), v = Math.round(130 + 125 * R()); g.strokeStyle = `rgb(${v},${v},${v})`; g.lineWidth = 1.3 + 1.0 * R(); for (const X of [x - S, x, x + S]) for (const Y of [y - S, y, y + S]) { if (X < -30 || X > S + 30 || Y < -30 || Y > S + 30) continue; g.beginPath(); g.moveTo(X, Y); g.lineTo(X + Math.cos(a) * l, Y + Math.sin(a) * l); g.stroke(); } }
    crop = texFrom(c, { srgb: false, repeat: true }); return crop;
  }

  const COMMON = `#include <common>
uniform sampler2D manN, tPore, tCrop, tSkA, tSkB, tReA, tReB; uniform vec4 uSk, uReS; uniform vec3 uSkH; vec4 kT, kR; float kPo = 0.0; varying vec3 vMp, vMn, vSk, vMb; float mRough = 0.5, kThin = 0.0, kS = 1.0, kIn = 0.0; mat3 kM = mat3( 0.0 ); vec3 kSoft = vec3( 0.0, 0.0, 1.0 ), kWide = vec3( 0.0 ), kBack = vec3( -1.0 );
vec3 kSlope( vec3 p, vec3 n, out vec2 q ) {      // how the small forms rise, along each axis of the body at rest: the relief laid on from three sides
	vec3 w = abs( n ); w *= w; w *= w; w /= w.x + w.y + w.z; vec4 a = texture2D( tPore, p.zy * 22.0 ), b = texture2D( tPore, p.xz * 22.0 ), c = texture2D( tPore, p.xy * 22.0 ); q = a.zw * w.x + b.zw * w.y + c.zw * w.z;
	a.xy -= 0.5; b.xy -= 0.5; c.xy -= 0.5; return vec3( b.x * w.y + c.x * w.z, a.y * w.x + c.y * w.z, a.x * w.x + b.y * w.y ); }
vec3 kEdge( float s ) { return vec3( 0.55 * sqrt( s ) + 0.45 * s, s, s * ( 0.75 + 0.25 * s ) ); }      // the soft edge of a shadow: red reaches into it from the lit side`;

  const LIGHT = `
#if defined( USE_SHADOWMAP ) && NUM_DIR_LIGHT_SHADOWS == 2
float kSun() { vec3 a = vDirectionalShadowCoord[ 0 ].xyz; return texture2DCompare( directionalShadowMap[ 0 ], a.xy, a.z - 0.11 / 899.0 ); }      // whether the sun stands on the other side of what is thin: nothing nearer to it than a hand's breadth counts
#endif
// A lamp behind somebody does not light the side of their nose: the head is in the way. No shadow map is fine enough to know, and most lamps have none, so the head is taken for an egg here, and it is asked how
// close the way to the lamp comes to it. kM turns a direction into that of the body at rest; how, is read from how both places change from one dot to the next, so it is right in every pose
float kHead( vec3 l ) { if ( vMp.y < 1.535 || kM[ 2 ].z + kM[ 1 ].y + kM[ 0 ].x == 0.0 ) return 1.0; vec3 e = vec3( 0.069, 0.112, 0.088 ), o = ( vMp - vec3( 0.0, 1.630, 0.036 ) ) / e, d = normalize( ( kM * l ) / e ); float b = dot( o, d ); return b > 0.0 ? 1.0 : mix( 1.0, smoothstep( 0.90, 1.06, sqrt( max( dot( o, o ) - b * b, 0.0 ) ) ), smoothstep( 0.0, -0.30, b ) * smoothstep( 1.535, 1.560, vMp.y ) ); }      // (not on the neck: it twists, and kM would change from one face of the mesh to the next)
void RE_Skin( const in IncidentLight L, const in GeometricContext g, const in PhysicalMaterial m, inout ReflectedLight r ) {
	vec3 V = g.viewDir, H = normalize( L.direction + V ), C = L.color * PI, bk = kBack.r < 0.0 ? C : kBack * PI; kBack = vec3( -1.0 );
	float a = dot( kSoft, L.direction ), b = dot( g.normal, L.direction ), hid = smoothstep( kIn - 0.25, kIn + 0.12, a ) * kHead( L.direction ), nl = clamp( b, 0.0, 1.0 ) * hid, nv = clamp( dot( g.normal, V ), 0.03, 1.0 ), nh = clamp( dot( g.normal, H ), 0.0, 1.0 ), lh = clamp( dot( L.direction, H ), 0.0, 1.0 );
	vec3 q = mix( vec3( a ), vec3( b ), vec3( 0.25, 0.60, 0.80 ) ), d = 0.5 * ( q + sqrt( q * q + kWide * kWide ) ) * mix( vec3( 1.0 ), vec3( hid ), vec3( 0.72, 0.88, 0.94 ) );      // round into the shade, by how far each color wanders and how sharply the place is bent; the small forms are blurred in red, crisp in blue. hid: what lies in a hollow is not reached by a light that stands low over its rim (beside the nose, in a nostril, in an ear)
	float ro = m.specularRoughness, a1 = pow2( max( ro * 0.72, 0.06 ) ), a2 = pow2( min( ro * 1.38, 1.0 ) ); vec3 F = F_Schlick( m.specularColor, lh );
	r.directSpecular += C * nl * F * ( mix( D_GGX( a2, nh ), D_GGX( a1, nh ), 0.24 ) * G_GGX_SmithCorrelated( pow2( ro ), nl, nv ) );      // two highlights in one: a broad one from the skin, a tight one from the film of oil on it
	r.directDiffuse += C * d * ( 1.0 - F ) * BRDF_Diffuse_Lambert( m.diffuseColor );
	if ( kThin > 0.004 ) { float t = 0.65 * pow( clamp( dot( V, - normalize( L.direction + kSoft * 0.35 ) ), 0.0, 1.0 ), 2.0 ) + 0.45 * clamp( 0.25 - a, 0.0, 1.0 ); r.directDiffuse += bk * t * kThin * vec3( 0.34, 0.075, 0.034 ) * RECIPROCAL_PI * ( 0.35 + 0.65 * sqrt( m.diffuseColor.r ) ); }
}
#undef RE_Direct
#define RE_Direct RE_Skin
`;
  const lights = () => THREE.ShaderChunk.lights_fragment_begin.replace('directLight.color *= sunIn;', 'kBack = directLight.color * ( kThin > 0.004 ? kSun() : 0.0 ); directLight.color *= kEdge( sunIn );')
    .replace(/directLight\.color \*= all\( bvec2\( directLight\.visible, receiveShadow \) \) \? (getShadow\( spotShadowMap[^;]*?) : 1\.0;/, (m, s) => 'kS = receiveShadow ? ' + s + ' : 1.0; kBack = directLight.color * ( kThin > 0.004 ? ' + s.replace('spotLightShadow.shadowBias', 'spotLightShadow.shadowBias - 0.0024') + ' : 0.0 ); directLight.color *= kEdge( kS );');

  // (a lid goes as far as this one eye is open: AVATAR.SKIN.lidAt and uShut, 49_avatar_face.js)
  const SHUT = 'uniform float uShut[ 24 ]; float kShut() { int i = int( aQ.w ); return mix( uShut[ i ], uShut[ i + 1 ], fract( aQ.w ) ); }\n' + AVATAR.BEND.replace('b = a + aA;', 's = aA * kShut(), b = a + s;').replace('normalize( a + aA * uP[ 5 ].z )', 'normalize( a + s * uP[ 5 ].z )'), LIDS = new Map(), lids = D => { let T = LIDS.get(D); if (T) return T; const P = D === HUMAN ? HUMAN.rest : D.points(HUMAN.rest); T = Float32Array.from(D.rv, i => AVATAR.SKIN.lidAt(P[i * 3], P[i * 3 + 1], P[i * 3 + 2])); LIDS.set(D, T); return T; };
  function material(U) {
    const P = { value: relief() }, Q = { value: stubble() };      // (drawn now: nothing may be drawn while three.js is putting a shader together)
    const m = std({ color: 0xffffff, roughness: 0.5, side: THREE.DoubleSide }); m.defines = Object.assign({}, m.defines, { LAMP_DIR: '1.0' });
    if (!U.tSkA) { for (const k of ['tSkA', 'tSkB', 'tReA', 'tReB']) U[k] = { value: null }; U.uReS = { value: new THREE.Vector4(1, 1, 1, 1) }; U.uSkH = { value: new THREE.Color(0.03, 0.02, 0.01) }; U.uShut = { value: new Float32Array(24).fill(1) }; U.uSk = { value: new THREE.Vector4(0.5, 1, 0, 0) }; }      // uSk: how strong patches and pores are
    m.onBeforeCompile = sh => {
      withGU(sh); sh.uniforms.manN = { value: TX.noise }; sh.uniforms.tPore = P; sh.uniforms.tCrop = Q; Object.assign(sh.uniforms, U);
      sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nattribute vec4 aQ; attribute float aP; varying vec3 vMn, vSk, vMb;\n' + SHUT).replace('#include <beginnormal_vertex>', 'vMn = normal; vMb = aQ.xyz; vSk = vec3( uv, aP ); vec3 objectNormal = vec3( normal ), mP = vec3( position ); manPose( mP, objectNormal );').replace('#include <begin_vertex>', 'vec3 transformed = mP;');
      sh.fragmentShader = sh.fragmentShader.replace('#include <common>', COMMON).replace('#include <shadowmap_pars_fragment>', '#include <shadowmap_pars_fragment>' + LIGHT).replace('#include <lights_fragment_begin>', lights())
        .replace('#include <color_fragment>', `
vec2 kQ; vec3 kG = kSlope( vMp, normalize( vMn ), kQ ); { float b = step( 0.5, vSk.z ); kT = mix( texture2D( tSkA, vSk.xy ), texture2D( tSkB, vSk.xy ), b ); kR = mix( texture2D( tReA, vSk.xy ), texture2D( tReB, vSk.xy ), b ); }
kPo = min( kT.a, 0.45 ) / 0.45 * ( 1.0 - smoothstep( 0.45, 0.6, kT.a ) );
{ vec3 c = kT.rgb * kT.rgb * ( 1.0 - 0.10 * kQ.x * uSk.x * ( 0.3 + kPo ) );
	if ( vSk.z < 0.5 && kT.a > 0.505 ) { vec3 w = abs( normalize( vMn ) ); w *= w; w /= w.x + w.y + w.z; float s = texture2D( tCrop, vMp.zy * 33.0 ).r * w.x + texture2D( tCrop, vMp.xz * 33.0 ).r * w.y + texture2D( tCrop, vMp.xy * 33.0 ).r * w.z, d = smoothstep( 0.505, 1.0, kT.a ); c = mix( c, c * 0.45 + uSkH * 0.45, 0.60 * d ); c = mix( c, uSkH, min( s * 1.15, 1.0 ) * smoothstep( 0.0, 0.45, d ) * 0.94 ); } mRough = clamp( kR.z - 0.05 * kQ.x, 0.08, 1.0 ); kThin = clamp( vMb.y, 0.0, 1.0 ); kIn = 1.1 * ( 1.0 - vMb.z ) - 0.1; diffuseColor.rgb = c; }`)
        .replace('#include <normal_fragment_begin>', '#include <normal_fragment_begin>\nif ( ! gl_FrontFacing ) { vec3 nn = normalize( vNormal ); if ( abs( dot( nn, normalize( vViewPosition ) ) ) < 0.4 ) normal = nn; else diffuseColor.rgb *= 0.3; }\nkSoft = normal;')
        .replace('#include <roughnessmap_fragment>', 'float roughnessFactor = mRough;').replace('#include <metalnessmap_fragment>', 'float metalnessFactor = 0.0;')
        .replace('#include <normal_fragment_maps>', `
{ vec3 q = - vViewPosition, dx = dFdx( q ), dy = dFdy( q ), rx = dFdx( vMp ), ry = dFdy( vMp ); { vec3 nv = normalize( cross( dx, dy ) ), nr = normalize( cross( rx, ry ) ); if ( dot( nv, kSoft ) < 0.0 ) nv = - nv; if ( dot( nr, vMn ) < 0.0 ) nr = - nr; float A = dot( dx, dx ), B = dot( dx, dy ), D = dot( dy, dy ), Q = A * D - B * B; if ( Q > 1e-20 ) { vec3 u = ( dx * D - dy * B ) / Q, v = ( dy * A - dx * B ) / Q; kM = mat3( rx * u.x + ry * v.x + nr * nv.x, rx * u.y + ry * v.y + nr * nv.y, rx * u.z + ry * v.z + nr * nv.z ); } }
	vec3 A = cross( dy, normal ), B = cross( normal, dx ); float dt = dot( dx, A ), far = 1.0 - smoothstep( 0.0009, 0.0030, length( rx ) + length( ry ) );      // the relief is told along the body at rest; how it rises from one dot to the next is the same however the body is bent
	vec2 h = vec2( dot( kG, rx ), dot( kG, ry ) ) * 1.30 * uSk.y * far * ( 0.30 + 0.9 * kPo ) * smoothstep( 0.02, 0.45, abs( dot( normal, normalize( vViewPosition ) ) ) ), sz = vSk.z < 0.5 ? uReS.xy : uReS.zw, sl = ( kR.xy - 0.50196 ) * 0.0002; h += vec2( dot( sl, dFdx( vSk.xy ) * sz ), dot( sl, dFdy( vSk.xy ) * sz ) );      // (the pores, and what the picture knows: creases, lips, stubble)
	normal = normalize( abs( dt ) * normal - sign( dt ) * ( h.x * A + h.y * B ) ); kWide = min( vec3( 0.10, 0.042, 0.020 ) + vec3( 0.0046, 0.0018, 0.0008 ) * max( vMb.x, 0.0 ), vec3( 0.44, 0.25, 0.155 ) ); mRough = min( mRough + 0.10 * ( 1.0 - far ), 1.0 ); }`)
        .replace('#include <lights_physical_fragment>', '#include <lights_physical_fragment>\nmaterial.specularColor = vec3( 0.029 );')
        .replace('#include <aomap_fragment>', '{ vec3 li = irradiance; \n#ifdef USE_ENVMAP\n li += iblIrradiance;\n#endif\n reflectedLight.indirectDiffuse *= mix( vec3( 1.0 ), vec3( dot( li, vec3( 0.30, 0.59, 0.11 ) ) ) / max( li, vec3( 1e-4 ) ), 0.60 ) * vec3( 1.05, 1.0, 0.95 ); }      // (light from a gray sky is taken less blue than it is, as an eye used to it takes it: pale skin would look like plaster)\n float kO = clamp( vMb.z * kR.w, 0.03, 1.0 ); reflectedLight.indirectDiffuse *= pow( vec3( kO ), vec3( 0.90, 1.02, 1.06 ) ); reflectedLight.indirectSpecular *= 0.72 * smoothstep( 0.10, 0.85, kO );');      // (light from all round reaches a hollow less, and what does has touched skin on the way)
    };
    m.customProgramCacheKey = () => 'avatarSkin'; return m;
  }
  // how sharply the surface is bent at each of its points (1 over the radius, in meters): what decides how far light gets round it
  function bend(g) {
    const p = g.attributes.position.array, n = g.attributes.normal.array, ix = g.index.array, N = p.length / 3, s = new Float32Array(N), w = new Float32Array(N), pass = f => { for (let i = 0; i < ix.length; i += 3) for (let e = 0; e < 3; e++) f(ix[i + e], ix[i + (e + 1) % 3]); };
    pass((a, b) => { const A = a * 3, B = b * 3, x = p[B] - p[A], y = p[B + 1] - p[A + 1], z = p[B + 2] - p[A + 2], l = x * x + y * y + z * z; if (l < 1e-10) return; const k = ((n[B] - n[A]) * x + (n[B + 1] - n[A + 1]) * y + (n[B + 2] - n[A + 2]) * z) / l, q = clamp(k > 0 ? k : -0.5 * k, 0, 220); s[a] += q; s[b] += q; w[a]++; w[b]++; });
    for (let i = 0; i < N; i++) s[i] /= w[i] || 1; const t = s.slice(); w.fill(1); pass((a, b) => { t[a] += s[b]; t[b] += s[a]; w[a]++; w[b]++; }); for (let i = 0; i < N; i++) t[i] /= w[i]; return t;
  }
  // ears and the wings of the nose let light through, fingers a little
  const THIN = new Map(), thin = D => { let T = THIN.get(D); if (T) return T; const P = D === HUMAN ? HUMAN.rest : D.points(HUMAN.rest), part = new Uint8Array(D.rv.length); D.part.forEach((p, f) => { for (let k = 0; k < 4; k++) part[D.quads[f * 4 + k]] = p; });
    T = Float32Array.from(part, (q, d) => { const p = HUMAN.PARTS[q], i = D.rv[d] * 3, x = Math.abs(P[i]), y = P[i + 1], z = P[i + 2]; return p === 'head' ? Math.max(smooth01(0.070, 0.079, x) * smooth01(0.062, 0.040, z) * smooth01(1.585, 1.60, y), 0.05 * smooth01(0.125, 0.138, z) * smooth01(0.006, 0.012, x) * smooth01(1.612, 1.604, y) * smooth01(1.588, 1.594, y)) : p === 'handR' || p === 'handL' ? 0.22 * smooth01(0.80, 0.77, y) : 0; }); THIN.set(D, T); return T; };
  // how open each point lies (HUMAN.ao: past nose, brow, ears and chin), 0 to 1
  const OPEN = new Map(), open = D => { let T = OPEN.get(D); if (T) return T; const n = HUMAN.n, A = new Float32Array(n * 3); for (let i = 0; i < n; i++) A[i * 3] = HUMAN.ao ? HUMAN.ao[i] / 255 : 1; const F = D === HUMAN ? A : D.points(A); T = Float32Array.from(D.rv, i => F[i * 3]); OPEN.set(D, T); return T; };
  // (worked out once for each choice of skin that shows: how sharply it is bent differs little from one person to the next, and a scale that is being dragged has no time for it)
  // When somebody is made with few faces (thinned, 49_avatar.js) points that lie close together become one. Not those of the lids and the lips: an eye would grow shut or gape at its corners, a mouth would tear.
  // g.grain: 0 those, less than 1 the rest of the face, where a beard lies closely on the skin, 1 everything else
  let GRAINS = null; const grain1 = () => GRAINS || (GRAINS = Float32Array.from(HUMAN.rv, (v, d) => { if (HUMAN.pic[d]) return 1; const lip = RING.lip[v], lid = RING.lid[v], y = HUMAN.rest[v * 3 + 1], z = HUMAN.rest[v * 3 + 2]; return lid < 8 || lip < 8 ? 0 : z > 0.03 && y < 1.69 ? 0.42 : 1; }));
  // and its points are put where they lie on the finer mesh: the plain one stands out from that by up to a millimeter, and would cover the roots of brows and beards
  function onto(A, B) { const F = HUMAN.fine(['head', 'neck', 'lids', 'lips']), P = HUMAN.rest.slice(), at = []; for (let i = 0; i < B.id.length; i++) { const v = HUMAN.rv[B.id[i]], j = B.set[i] === HUMAN ? F.now(v) : undefined; if (j === undefined) continue; at.push(i, j); for (let k = 0; k < 3; k++) P[v * 3 + k] = A[i * 3 + k]; } const Q = F.points(P); for (let q = 0; q < at.length; q += 2) for (let k = 0; k < 3; k++) A[at[q] * 3 + k] = Q[at[q + 1] * 3 + k]; }
  const QS = new WeakMap(); AVATAR.layer('skin', { cast: true, mat: material, geom(g, B) { if (B.set[0] === HUMAN) { const T = grain1(); g.grain = Float32Array.from(B.id, (d, i) => (B.set[i] === HUMAN ? T[d] : 1)); onto(g.attributes.position.array, B); } const had = B.id.buffer && QS.get(B.id); if (had) { g.setAttribute('aQ', new THREE.BufferAttribute(had, 4)); return; } const k = bend(g), a = new Float32Array(k.length * 4); if (B.id.buffer) QS.set(B.id, a); for (let i = 0; i < k.length; i++) { const D = B.set[i], d = B.id[i]; a[i * 4] = k[i]; a[i * 4 + 1] = thin(D)[d]; a[i * 4 + 2] = open(D)[d]; a[i * 4 + 3] = lids(D)[d]; } g.setAttribute('aQ', new THREE.BufferAttribute(a, 4)); } });
  // a figure puts on its pictures. n: how many figures wear a set; of those nobody wears any more the last two are kept
  function show(fig, c) {
    const s = pictures(c), V = fig.U; V.tSkA.value = s.head; V.tSkB.value = s.body; V.tReA.value = s.headR; V.tReB.value = s.bodyR; if (s.waiting) { V.uReS.value.set(1, 1, 1, 1); waiting.add(fig); return; } V.uReS.value.set(SW, SH, SB, SB); V.uSkH.value.copy(C(c.hairC === undefined ? 0x2e2018 : c.hairC));
    if (fig.skinSet === s) return; if (fig.skinSet) fig.skinSet.n--; else (fig.last || (fig.last = [])).push(() => { if (fig.skinSet) fig.skinSet.n--; fig.skinSet = null; }); fig.skinSet = s; s.n++; let idle = 0; for (const [k, q] of [...SETS].reverse()) if (!q.n && ++idle > 2) { SETS.delete(k); spare.push(q); } while (spare.length > 1) for (const r of spare.pop().rt) r.dispose();
  }
  const waiting = new Set(); AVATAR.after((fig, K, c) => show(fig, c)); all.then(() => new Promise(ok => { const look = () => !renderer.capabilities.isWebGL2 || painting() ? ok() : setTimeout(look, 30); look(); })).then(() => { for (const f of [...waiting]) { waiting.delete(f); if (f.c) show(f, f.c); } });      // (who was dressed before the photographs were there)
  return { material, relief, pictures, small, tone, TONE_GLSL, get loaded() { return renderer.capabilities.isWebGL2 && (!!GRAIN || HEADS.every(n => PHOTO[n])) && painting(); }, scalp, RING, WU, WV, ready: all };
})();
