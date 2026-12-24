// =====================================================================================
// PRESS: pictures of a surface (its color; its relief and roughness) are pressed into the graphics card's own block formats, by the card itself: 2 bytes for each dot instead of 8, for two pictures of a million dots 3 MB
// instead of 11. Color with the roughness as its fourth number (BC3), the relief's two numbers (BC5). Null where the card has no such formats: there they stay as they are.
// SKINS: the photographed surfaces of the walls out there, brick, stucco, cedar ..., one above the other in two such textures, so that all walls of a town are still drawn with one material. A wall says by a number which layer is its own.
// They come with the page like the rooms do (53_pack.js: mat_out_*) and are fetched when the game has begun. Until then walls are drawn without them.
// =====================================================================================
const PRESS = (() => {
  const gl = renderer.getContext(), s3 = gl.getExtension('WEBGL_compressed_texture_s3tc_srgb'), rg = gl.getExtension('EXT_texture_compression_rgtc'); if (!s3 || !rg || TEST.nopress) return null; let buf = null, RT = null; const form = what => what ? rg.COMPRESSED_RED_GREEN_RGTC2_EXT : s3.COMPRESSED_SRGB_ALPHA_S3TC_DXT5_EXT;
  const m = new THREE.RawShaderMaterial({ glslVersion: THREE.GLSL3, depthTest: false, depthWrite: false, blending: THREE.NoBlending, uniforms: { tA: { value: null }, tB: { value: null }, uL: { value: 0 }, uWhat: { value: 0 } }, vertexShader: 'in vec3 position; void main() { gl_Position = vec4( position.xy, 0.0, 1.0 ); }', fragmentShader: `precision highp float; precision highp int; uniform highp sampler2D tA, tB; uniform int uL, uWhat; layout( location = 0 ) out highp uvec4 o;
uvec2 one( float v[ 16 ] ) {               // one number for each dot: its two ends, and for each dot which of eight steps between them
 float hi = 0.0, lo = 1.0; for ( int i = 0; i < 16; i ++ ) { hi = max( hi, v[ i ] ); lo = min( lo, v[ i ] ); } uint a = uint( hi * 255.0 + 0.5 ), b = uint( lo * 255.0 + 0.5 ); if ( a == b ) { if ( a == 0u ) a = 1u; else b = a - 1u; } float x = float( a ) / 255.0, d = 7.0 / ( x - float( b ) / 255.0 );
 uvec2 r = uvec2( a | b << 8, 0u ); for ( int i = 0; i < 16; i ++ ) { uint k = uint( clamp( ( x - v[ i ] ) * d + 0.5, 0.0, 7.0 ) ); k = k == 0u ? 0u : k == 7u ? 1u : k + 1u; int p = i * 3; if ( p < 16 ) r.x |= k << uint( 16 + p ); if ( p == 15 ) r.y |= k >> 1u; else if ( p > 15 ) r.y |= k << uint( p - 16 ); } return r;
}
vec3 back( uint c ) { return vec3( float( c >> 11u ) / 31.0, float( c >> 5u & 63u ) / 63.0, float( c & 31u ) / 31.0 ); }
uint five( vec3 c ) { c = clamp( c, 0.0, 1.0 ); return uint( c.r * 31.0 + 0.5 ) << 11u | uint( c.g * 63.0 + 0.5 ) << 5u | uint( c.b * 31.0 + 0.5 ); }
uvec2 three( vec3 v[ 16 ] ) {              // a color: the line through the sixteen of them along which they differ most, its two ends, and for each dot which of four steps along it
 vec3 m = vec3( 0.0 ); for ( int i = 0; i < 16; i ++ ) m += v[ i ] / 16.0; vec3 A = vec3( 0.0 ), B = vec3( 0.0 ); for ( int i = 0; i < 16; i ++ ) { vec3 e = v[ i ] - m; A += e * e; B += e.xyz * e.yzx; } vec3 q = vec3( 0.58, 0.60, 0.55 );
 for ( int i = 0; i < 5; i ++ ) { q = vec3( A.x * q.x + B.x * q.y + B.z * q.z, B.x * q.x + A.y * q.y + B.y * q.z, B.z * q.x + B.y * q.y + A.z * q.z ); q /= max( max( abs( q.x ), max( abs( q.y ), abs( q.z ) ) ), 1e-6 ); } q = length( q ) > 0.01 ? normalize( q ) : vec3( 0.577 );
 float hi = -9.0, lo = 9.0; for ( int i = 0; i < 16; i ++ ) { float t = dot( v[ i ] - m, q ); hi = max( hi, t ); lo = min( lo, t ); } float in1 = ( hi - lo ) / 24.0; uint a = five( m + q * ( hi - in1 ) ), b = five( m + q * ( lo + in1 ) ); if ( a < b ) { uint t = a; a = b; b = t; } if ( a == b ) return uvec2( a | b << 16, 0u );
 vec3 x = back( a ), y = back( b ) - x; float d = 3.0 / max( dot( y, y ), 1e-6 ); uint r = 0u; for ( int i = 0; i < 16; i ++ ) { uint k = uint( clamp( dot( v[ i ] - x, y ) * d + 0.5, 0.0, 3.0 ) ); k = k == 0u ? 0u : k == 3u ? 1u : k + 1u; r |= k << uint( i * 2 ); } return uvec2( a | b << 16, r );
}
void main() {
 ivec2 p = ivec2( gl_FragCoord.xy ) * 4; float u[ 16 ], w[ 16 ]; vec3 c[ 16 ]; for ( int i = 0; i < 16; i ++ ) { ivec2 q = p + ivec2( i & 3, i >> 2 ); vec4 n = texelFetch( tB, q % textureSize( tB, uL ), uL ); if ( uWhat == 0 ) { vec3 s = texelFetch( tA, q % textureSize( tA, uL ), uL ).rgb; c[ i ] = mix( 12.92 * s, 1.055 * pow( max( s, 1e-6 ), vec3( 1.0 / 2.4 ) ) - 0.055, step( 0.0031308, s ) ); u[ i ] = n.z; } else { u[ i ] = n.x; w[ i ] = n.y; } }
 o = uvec4( one( u ), uWhat == 0 ? three( c ) : one( w ) );
}` });
  // begin(what, a, b, W, H) -> { o: a texture of three.js that will hold the pressed picture, step(l): presses its size l (0: the full one, 1: half ...), n: how many sizes, done() }. One size at a time, so that no frame is held up.
  // what: 0 the color of a with the roughness (blue) of b, 1 the relief (red, green) of b. Pictures smaller than W x H are repeated. in3: { t, layer }: into this layer of an array (stack) instead of a texture of its own
  function begin(what, a, b, W, H, in3) {
    const f = form(what), t = in3 ? in3.t : gl.createTexture(), o = new THREE.Texture(), S = renderer.state, one = a.image && a.image.width === 1; let n = 0; while (Math.min(W, H) >> n >= 4) n++; if (!buf) buf = gl.createBuffer();
    if (!RT) { RT = new THREE.WebGLRenderTarget(256, 256, { type: THREE.UnsignedIntType, format: THREE.RGBAIntegerFormat, minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter, generateMipmaps: false, depthBuffer: false }); RT.texture.internalFormat = 'RGBA32UI'; }
    return { o, n, step(l) {
      const rt0 = renderer.getRenderTarget(), ac = renderer.autoClear, two = in3 ? gl.TEXTURE_2D_ARRAY : gl.TEXTURE_2D, w = W >> l, h = H >> l, x = w >> 2, y = h >> 2, size = x * y * 16; renderer.autoClear = false; m.uniforms.tA.value = a; m.uniforms.tB.value = b; m.uniforms.uWhat.value = what; m.uniforms.uL.value = one ? 0 : l; RT.viewport.set(0, 0, x, y); FSQ.draw(m, RT); renderer.setRenderTarget(RT);
      gl.bindBuffer(gl.PIXEL_PACK_BUFFER, buf); gl.bufferData(gl.PIXEL_PACK_BUFFER, size, gl.STREAM_COPY); gl.readPixels(0, 0, x, y, gl.RGBA_INTEGER, gl.UNSIGNED_INT, 0); gl.bindBuffer(gl.PIXEL_PACK_BUFFER, null); S.activeTexture(gl.TEXTURE0); S.bindTexture(two, t); gl.bindBuffer(gl.PIXEL_UNPACK_BUFFER, buf); if (in3) gl.compressedTexSubImage3D(two, l, 0, 0, in3.layer, w, h, 1, f, size, 0); else gl.compressedTexImage2D(two, l, f, w, h, 0, size, 0); gl.bindBuffer(gl.PIXEL_UNPACK_BUFFER, null); S.unbindTexture(); renderer.setRenderTarget(rt0); renderer.autoClear = ac;
    }, done() { if (!in3) fit(gl.TEXTURE_2D, t, n); return in3 ? null : keep(o, t); } };
  }
  function fit(two, t, n) {      // how it is read
    const S = renderer.state, P = (k, v) => gl.texParameteri(two, k, v), an = gl.getExtension('EXT_texture_filter_anisotropic'); S.activeTexture(gl.TEXTURE0); S.bindTexture(two, t); P(gl.TEXTURE_MAX_LEVEL, n - 1); P(gl.TEXTURE_WRAP_S, gl.REPEAT); P(gl.TEXTURE_WRAP_T, gl.REPEAT); P(gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR); P(gl.TEXTURE_MAG_FILTER, gl.LINEAR); if (an) gl.texParameterf(two, an.TEXTURE_MAX_ANISOTROPY_EXT, Math.min(8, MAXANISO)); S.unbindTexture();
  }
  const keep = (o, t) => { renderer.properties.get(o).__webglTexture = t; o.addEventListener('dispose', () => gl.deleteTexture(t)); return o; };      // (three.js finds it already there and leaves it alone)
  // room for so many pictures of W x W one above the other -> { o: the texture, t, n, done() }
  function stack(what, W, layers) {
    const t = gl.createTexture(), S = renderer.state, o = new THREE.DataTexture2DArray(null, W, W, layers); o.version = 0; let n = 0; while (W >> n >= 4) n++; S.activeTexture(gl.TEXTURE0); S.bindTexture(gl.TEXTURE_2D_ARRAY, t); gl.texStorage3D(gl.TEXTURE_2D_ARRAY, n, form(what), W, W, layers); S.unbindTexture(); return { o, t, n, done() { fit(gl.TEXTURE_2D_ARRAY, t, n); return keep(o, t); } };
  }
  return { begin, stack, m };
})();

const SKINS = (() => {
  const LIST = ['brick', 'ledge', 'stucco', 'float', 'concrete', 'granite', 'lime', 'cedar', 'grain', 'weather'], N = LIST.length, SIZE = new Float32Array(N).fill(2), on = renderer.capabilities.isWebGL2, gl = renderer.getContext();      // SIZE: how many meters wide a layer is
  const dot = (...a) => { const t = new THREE.DataTexture2DArray(new Uint8Array(a), 1, 1, 1); t.needsUpdate = true; return t; }, U = { tSkinC: { value: on ? dot(92, 92, 92, 217) : null }, tSkinN: { value: on ? dot(128, 128, 0, 255) : null }, uSkinK: { value: 0 }, uSkinS: { value: SIZE } };      // uSkinK: 0 not there yet, 1 there
  const flat = a => { const t = new THREE.DataTexture(new Uint8Array(a), 1, 1, THREE.RGBAFormat); t.needsUpdate = true; return t; }, picture = (bm, srgb) => { const t = new THREE.Texture(bm); Object.assign(t, { flipY: false, minFilter: THREE.LinearMipmapLinearFilter, needsUpdate: true }); if (srgb) t.internalFormat = 'SRGB8_ALPHA8'; return t; };
  let asked = null;
  // all layers, a piece a frame (TEST.skins: at once)
  function load() {
    if (asked || !on) return asked || Promise.resolve(); const now = !!TEST.skins, rest = () => now ? null : new Promise(f => requestAnimationFrame(f)); return asked = (async () => {
      await PACKS.there; const W = PRESS ? 1024 : 512, A = PRESS ? [PRESS.stack(0, W, N), PRESS.stack(1, W, N)] : null, raw = PRESS ? null : [plain(gl.SRGB8_ALPHA8, W), plain(gl.RGBA8, W)];
      for (let i = 0; i < N; i++) {
        let p = null; try { p = await PACKS.open('mat_out_' + LIST[i]); } catch (e) { if (window.TEST) console.log('DBG no pack for the walls: ' + LIST[i]); }
        const c = p && p.pics[p.color], n = p && p.pics[p.nr]; SIZE[i] = p ? (p.size || 2) * Math.max(1, W / c.width) : 2;
        if (A) {
          const a = c ? picture(c, true) : flat([92, 92, 92, 255]), b = n ? picture(n) : flat([128, 128, 217, 255]); renderer.initTexture(a); await rest(); renderer.initTexture(b); await rest();
          for (const k of [0, 1]) { const q = PRESS.begin(k, a, b, W, W, { t: A[k].t, layer: i }); for (let l = 0; l < q.n; l++) { q.step(l); if (l < 2) await rest(); } } a.dispose(); b.dispose();
        } else { slice(raw, i, W, c, n); await rest(); }
        if (p) for (const q of p.pics) if (q && q.close) q.close(); await rest();
      }
      if (A) { U.tSkinC.value = A[0].done(); U.tSkinN.value = A[1].done(); } else { U.tSkinC.value = raw[0].done(); U.tSkinN.value = raw[1].done(); }
      if (now) { U.uSkinK.value = 1; return; } const t0 = performance.now(); while (U.uSkinK.value < 1) { await rest(); U.uSkinK.value = Math.min(1, (performance.now() - t0) / 1000); }
    })();
  }
  // where nothing can be pressed: as they are, half as fine
  function plain(form, W) { const t = gl.createTexture(), S = renderer.state, o = new THREE.DataTexture2DArray(null, W, W, N); o.version = 0; S.activeTexture(gl.TEXTURE0); S.bindTexture(gl.TEXTURE_2D_ARRAY, t); gl.texStorage3D(gl.TEXTURE_2D_ARRAY, Math.log2(W) + 1, form, W, W, N); S.unbindTexture(); return { t, done() { S.activeTexture(gl.TEXTURE0); S.bindTexture(gl.TEXTURE_2D_ARRAY, t); gl.generateMipmap(gl.TEXTURE_2D_ARRAY); const P = (k, v) => gl.texParameteri(gl.TEXTURE_2D_ARRAY, k, v); P(gl.TEXTURE_WRAP_S, gl.REPEAT); P(gl.TEXTURE_WRAP_T, gl.REPEAT); P(gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR); P(gl.TEXTURE_MAG_FILTER, gl.LINEAR); S.unbindTexture(); renderer.properties.get(o).__webglTexture = t; return o; } }; }
  function slice(raw, i, W, c, n) {
    const get = (bm, d) => { const q = mkCanvas(W, W), g = q.getContext('2d'); if (bm) g.drawImage(bm, 0, 0, W, W); else { g.fillStyle = d; g.fillRect(0, 0, W, W); } return g.getImageData(0, 0, W, W).data; }, C = get(c, '#a2a2a2'), R = get(n, 'rgb(128,128,217)'); for (let k = 0; k < C.length; k += 4) { C[k + 3] = R[k + 2]; } const S = renderer.state; S.activeTexture(gl.TEXTURE0);
    gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, false); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, false); gl.pixelStorei(gl.UNPACK_ALIGNMENT, 4); [C, R].forEach((d, k) => { S.bindTexture(gl.TEXTURE_2D_ARRAY, raw[k].t); gl.texSubImage3D(gl.TEXTURE_2D_ARRAY, 0, 0, 0, i, W, W, 1, gl.RGBA, gl.UNSIGNED_BYTE, d); }); S.unbindTexture();
  }
  return { LIST, U, SIZE, load, on };
})();
