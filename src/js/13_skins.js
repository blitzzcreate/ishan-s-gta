// =====================================================================================
// PRESS: pictures of a surface (its color; its relief and roughness) are pressed into the graphics card's own block formats, by the card itself: 2 bytes for each dot instead of 8, for two pictures of a million dots 3 MB
// instead of 11. Color with the roughness as its fourth number (BC3), the relief's two numbers (BC5). Null where the card has no such formats: there they stay as they are.
// SKINS: the photographed surfaces of the walls out there, brick, stucco, cedar ..., one above the other in two such textures, so that all walls of a town are still drawn with one material. A wall says by a number which layer is its own.
// They come with the page like the rooms do (53_pack.js: mat_out_*) and are fetched when the game has begun. Until then walls are drawn without them.
// =====================================================================================
const PRESS = (() => {
  const gl = renderer.getContext(), s3 = gl.getExtension('WEBGL_compressed_texture_s3tc_srgb'), rg = gl.getExtension('EXT_texture_compression_rgtc'); if (!renderer.capabilities.isWebGL2 || !s3 || !rg || TEST.nopress) return null; let buf = null, RT = null; const s0 = gl.getExtension('WEBGL_compressed_texture_s3tc'), form = what => what > 6 ? s0.COMPRESSED_RGB_S3TC_DXT1_EXT : what > 2 ? rg.COMPRESSED_RED_RGTC1_EXT : what === 2 ? s0.COMPRESSED_RGBA_S3TC_DXT5_EXT : what ? rg.COMPRESSED_RED_GREEN_RGTC2_EXT : s3.COMPRESSED_SRGB_ALPHA_S3TC_DXT5_EXT;
  const m = new THREE.RawShaderMaterial({ glslVersion: THREE.GLSL3, depthTest: false, depthWrite: false, blending: THREE.NoBlending, uniforms: { tA: { value: null }, tB: { value: null }, uL: { value: 0 }, uWhat: { value: 0 }, uO: { value: new THREE.Vector2() } }, vertexShader: 'in vec3 position; void main() { gl_Position = vec4( position.xy, 0.0, 1.0 ); }', fragmentShader: `precision highp float; precision highp int; uniform highp sampler2D tA, tB; uniform int uL, uWhat; uniform vec2 uO; layout( location = 0 ) out highp uvec4 o;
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
 if ( uWhat > 6 ) {      // a color alone: two blocks side by side
  ivec2 p = ( ivec2( gl_FragCoord.xy ) + ivec2( uO ) ) * ivec2( 8, 4 ); vec3 a[ 16 ], b[ 16 ]; for ( int i = 0; i < 16; i ++ ) { ivec2 q = p + ivec2( i & 3, i >> 2 ); a[ i ] = texelFetch( tA, q, uL ).rgb; b[ i ] = texelFetch( tA, q + ivec2( 4, 0 ), uL ).rgb; } o = uvec4( three( a ), three( b ) ); return; }
 float u[ 16 ], w[ 16 ]; if ( uWhat > 2 ) {      // one number alone: two blocks side by side
  ivec2 p = ( ivec2( gl_FragCoord.xy ) + ivec2( uO ) ) * ivec2( 8, 4 ); for ( int i = 0; i < 16; i ++ ) { ivec2 q = p + ivec2( i & 3, i >> 2 ); u[ i ] = texelFetch( tA, q, uL )[ uWhat - 3 ]; w[ i ] = texelFetch( tA, q + ivec2( 4, 0 ), uL )[ uWhat - 3 ]; } o = uvec4( one( u ), one( w ) ); return; }
 ivec2 p = ( ivec2( gl_FragCoord.xy ) + ivec2( uO ) ) * 4; vec3 c[ 16 ]; for ( int i = 0; i < 16; i ++ ) { ivec2 q = p + ivec2( i & 3, i >> 2 ); if ( uWhat == 2 ) { vec4 s = texelFetch( tA, min( q, textureSize( tA, uL ) - 1 ), uL ); c[ i ] = s.rgb; u[ i ] = s.a; continue; } vec4 n = texelFetch( tB, q % textureSize( tB, uL ), uL ); if ( uWhat == 0 ) { vec3 s = texelFetch( tA, q % textureSize( tA, uL ), uL ).rgb; c[ i ] = mix( 12.92 * s, 1.055 * pow( max( s, 1e-6 ), vec3( 1.0 / 2.4 ) ) - 0.055, step( 0.0031308, s ) ); u[ i ] = n.z; } else { u[ i ] = n.x; w[ i ] = n.y; } }
 o = uvec4( one( u ), uWhat != 1 ? three( c ) : one( w ) );
}` });
  // begin(what, a, b, W, H) -> { o: a texture of three.js that will hold the pressed picture, step(l): presses its size l (0: the full one, 1: half ...), n: how many sizes, done() }. One size at a time, so that no frame is held up.
  // what: 0 the color of a with the roughness (blue) of b, 1 the relief (red, green) of b, 7 the color of a and nothing else (half the room; its width has to divide by eight in every size: n sizes), 3 to 6 the red, green, blue or fourth number of a and nothing else. Pictures smaller than W x H are repeated. in3: { t, layer }: into this layer of an array (stack) instead of a texture of its own; from: which size of a its full one is made of
  function begin(what, a, b, W, H, in3) {
    const f = form(what), t = in3 ? in3.t : gl.createTexture(), o = new THREE.Texture(), S = renderer.state, one = a.image && a.image.width === 1; let n = in3 && in3.n || 0; if (!n) while (Math.min(W, H) >> n >= 4) n++; if (!buf) buf = gl.createBuffer();
    if (!RT) RT = blocks();
    return { o, n, step(l) {
      const rt0 = renderer.getRenderTarget(), ac = renderer.autoClear, two = in3 ? gl.TEXTURE_2D_ARRAY : gl.TEXTURE_2D, w = W >> l, h = H >> l, x = w >> (what > 2 ? 3 : 2), y = h >> 2, size = x * y * 16; renderer.autoClear = false; m.uniforms.tA.value = a; m.uniforms.tB.value = b; m.uniforms.uWhat.value = what; m.uniforms.uL.value = one ? 0 : l + (in3 && in3.from || 0); RT.viewport.set(0, 0, x, y); FSQ.draw(m, RT); renderer.setRenderTarget(RT);
      gl.bindBuffer(gl.PIXEL_PACK_BUFFER, buf); gl.bufferData(gl.PIXEL_PACK_BUFFER, size, gl.STREAM_COPY); gl.readPixels(0, 0, x, y, gl.RGBA_INTEGER, gl.UNSIGNED_INT, 0); gl.bindBuffer(gl.PIXEL_PACK_BUFFER, null); S.activeTexture(gl.TEXTURE0); S.bindTexture(two, t); gl.bindBuffer(gl.PIXEL_UNPACK_BUFFER, buf); if (in3) gl.compressedTexSubImage3D(two, l, 0, 0, in3.layer, w, h, 1, f, size, 0); else gl.compressedTexImage2D(two, l, f, w, h, 0, size, 0); gl.bindBuffer(gl.PIXEL_UNPACK_BUFFER, null); S.unbindTexture(); renderer.setRenderTarget(rt0); renderer.autoClear = ac;
    }, done() { if (!in3) fit(gl.TEXTURE_2D, t, n); return in3 ? null : keep(o, t); } };
  }
  function fit(two, t, n, as) {      // how it is read (as: like this texture of three.js)
    const S = renderer.state, P = (k, v) => gl.texParameteri(two, k, v), an = gl.getExtension('EXT_texture_filter_anisotropic'); S.activeTexture(gl.TEXTURE0); S.bindTexture(two, t); P(gl.TEXTURE_MAX_LEVEL, n - 1); const way = q => !as || q === THREE.RepeatWrapping ? gl.REPEAT : q === THREE.MirroredRepeatWrapping ? gl.MIRRORED_REPEAT : gl.CLAMP_TO_EDGE; P(gl.TEXTURE_WRAP_S, way(as && as.wrapS)); P(gl.TEXTURE_WRAP_T, way(as && as.wrapT)); P(gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR); P(gl.TEXTURE_MAG_FILTER, gl.LINEAR); if (an) gl.texParameterf(two, an.TEXTURE_MAX_ANISOTROPY_EXT, Math.min(as ? as.anisotropy : 8, MAXANISO)); S.unbindTexture();
  }
  // sheet(tex) -> f(ms) for READY.last: a large picture that is drawn once (the rooms behind the windows of a town, the inside of a train, leaves), pressed as it lies there, a square of a thousand dots at a time: a quarter of the room.
  // It is changed over when all sizes of it are there. If somebody draws on it later it is a plain picture again. true: through
  function sheet(tex) {
    let q = null; return () => {
      const p = renderer.properties.get(tex), im = tex.image, S = renderer.state; if (!s0 || !p.__webglTexture || p.pressed || !im || im.width % 4 || im.height % 4 || tex.internalFormat || !tex.generateMipmaps) return true;
      if (!q) { let n = 0; while (Math.min(im.width, im.height) >> n >= 4) n++; q = { t: gl.createTexture(), n, l: 0, x: 0, y: 0, v: tex.version, from: p.__webglTexture }; if (!buf) buf = gl.createBuffer(); }
      if (tex.version !== q.v || p.__webglTexture !== q.from) { gl.deleteTexture(q.t); return true; }
      if (!RT) RT = blocks(); const w = im.width >> q.l, h = im.height >> q.l, W = Math.min(256, w - q.x + 3 >> 2), H = Math.min(256, h - q.y + 3 >> 2), size = W * H * 16, rt0 = renderer.getRenderTarget(), ac = renderer.autoClear, f = form(2);      // (W, H: squares of four dots; the last ones of a small size may stand out over its edge)
      if (!q.x && !q.y) { const all = (w + 3 >> 2) * (h + 3 >> 2) * 16; gl.bindBuffer(gl.PIXEL_UNPACK_BUFFER, buf); gl.bufferData(gl.PIXEL_UNPACK_BUFFER, all, gl.STREAM_COPY); S.activeTexture(gl.TEXTURE0); S.bindTexture(gl.TEXTURE_2D, q.t); gl.compressedTexImage2D(gl.TEXTURE_2D, q.l, f, w, h, 0, all, 0); gl.bindBuffer(gl.PIXEL_UNPACK_BUFFER, null); S.unbindTexture(); }
      renderer.autoClear = false; m.uniforms.tA.value = m.uniforms.tB.value = tex; m.uniforms.uWhat.value = 2; m.uniforms.uL.value = q.l; m.uniforms.uO.value.set(q.x >> 2, q.y >> 2); RT.viewport.set(0, 0, W, H); FSQ.draw(m, RT); m.uniforms.uO.value.set(0, 0); renderer.setRenderTarget(RT);
      gl.bindBuffer(gl.PIXEL_PACK_BUFFER, buf); gl.bufferData(gl.PIXEL_PACK_BUFFER, size, gl.STREAM_COPY); gl.readPixels(0, 0, W, H, gl.RGBA_INTEGER, gl.UNSIGNED_INT, 0); gl.bindBuffer(gl.PIXEL_PACK_BUFFER, null); S.activeTexture(gl.TEXTURE0); S.bindTexture(gl.TEXTURE_2D, q.t); gl.bindBuffer(gl.PIXEL_UNPACK_BUFFER, buf); gl.compressedTexSubImage2D(gl.TEXTURE_2D, q.l, q.x, q.y, Math.min(W * 4, w - q.x), Math.min(H * 4, h - q.y), f, size, 0); gl.bindBuffer(gl.PIXEL_UNPACK_BUFFER, null); S.unbindTexture(); renderer.setRenderTarget(rt0); renderer.autoClear = ac;
      if ((q.x += 1024) >= w) { q.x = 0; if ((q.y += 1024) >= h) { q.y = 0; q.l++; } } if (q.l < q.n) return false;
      fit(gl.TEXTURE_2D, q.t, q.n, tex); p.__webglTexture = q.t; p.pressed = true; gl.deleteTexture(q.from); return true;
    };
  }
  // inks(tex, done) -> the same for a sheet (its sides powers of two) whose red, green and blue are three pages of ink: each becomes a layer of an array of single numbers, three eighths of the room. done(array)
  function inks(tex, done) {
    let q = null; return () => {
      const p = renderer.properties.get(tex), im = tex.image, S = renderer.state, two = gl.TEXTURE_2D_ARRAY; if (!p.__webglTexture) return true;
      if (!q) { let n = 0; while (Math.min(im.width, im.height) >> n >= 4) n++; const o = new THREE.DataTexture2DArray(null, im.width, im.height, 3); o.version = 0; q = { t: gl.createTexture(), o, n, l: 0, k: 0, x: 0, y: 0, v: tex.version }; if (!buf) buf = gl.createBuffer(); S.activeTexture(gl.TEXTURE0); S.bindTexture(two, q.t); gl.texStorage3D(two, n, form(3), im.width, im.height, 3); S.unbindTexture(); }
      if (tex.version !== q.v) { gl.deleteTexture(q.t); return true; }
      if (!RT) RT = blocks(); const w = Math.max(8, im.width >> q.l), h = Math.max(4, im.height >> q.l), W = Math.min(256, w - q.x >> 3), H = Math.min(256, h - q.y >> 2), size = W * H * 16, rt0 = renderer.getRenderTarget(), ac = renderer.autoClear;
      renderer.autoClear = false; m.uniforms.tA.value = m.uniforms.tB.value = tex; m.uniforms.uWhat.value = 3 + q.k; m.uniforms.uL.value = q.l; m.uniforms.uO.value.set(q.x >> 3, q.y >> 2); RT.viewport.set(0, 0, W, H); FSQ.draw(m, RT); m.uniforms.uO.value.set(0, 0); renderer.setRenderTarget(RT);
      gl.bindBuffer(gl.PIXEL_PACK_BUFFER, buf); gl.bufferData(gl.PIXEL_PACK_BUFFER, size, gl.STREAM_COPY); gl.readPixels(0, 0, W, H, gl.RGBA_INTEGER, gl.UNSIGNED_INT, 0); gl.bindBuffer(gl.PIXEL_PACK_BUFFER, null); S.activeTexture(gl.TEXTURE0); S.bindTexture(two, q.t); gl.bindBuffer(gl.PIXEL_UNPACK_BUFFER, buf); gl.compressedTexSubImage3D(two, q.l, q.x, q.y, q.k, W * 8, H * 4, 1, form(3), size, 0); gl.bindBuffer(gl.PIXEL_UNPACK_BUFFER, null); S.unbindTexture(); renderer.setRenderTarget(rt0); renderer.autoClear = ac;
      if ((q.x += 2048) >= w) { q.x = 0; if ((q.y += 1024) >= h) { q.y = 0; if (++q.k > 2) { q.k = 0; q.l++; } } } if (q.l < q.n) return false;
      fit(two, q.t, q.n, tex); done(keep(q.o, q.t)); return true;
    };
  }
  const blocks = () => { const r = new THREE.WebGLRenderTarget(256, 256, { type: THREE.UnsignedIntType, format: THREE.RGBAIntegerFormat, minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter, generateMipmaps: false, depthBuffer: false }); r.texture.internalFormat = 'RGBA32UI'; return r; };
  const keep = (o, t) => { renderer.properties.get(o).__webglTexture = t; o.addEventListener('dispose', () => gl.deleteTexture(t)); return o; };      // (three.js finds it already there and leaves it alone)
  // room for so many pictures of W x H one above the other, in n sizes -> { o: the texture, t, n, done(as) }
  function stack(what, W, layers, H = W, n = 0) {
    const t = gl.createTexture(), S = renderer.state, o = new THREE.DataTexture2DArray(null, W, H, layers); o.version = 0; if (!n) while (Math.min(W, H) >> n >= 4) n++; S.activeTexture(gl.TEXTURE0); S.bindTexture(gl.TEXTURE_2D_ARRAY, t); gl.texStorage3D(gl.TEXTURE_2D_ARRAY, n, form(what), W, H, layers); S.unbindTexture(); return { o, t, n, done(as) { fit(gl.TEXTURE_2D_ARRAY, t, n, as); return keep(o, t); } };
  }
  return { begin, stack, sheet, inks, LIST: [], m };      // (LIST: such pictures, or what presses them, as they are made: 90_main.js has them pressed when the game has begun)
})();

const SKINS = (() => {
  const LIST = ['brick', 'ledge', 'stucco', 'float', 'concrete', 'granite', 'lime', 'cedar', 'grain', 'weather'], N = LIST.length, SIZE = new Float32Array(N).fill(2), on = renderer.capabilities.isWebGL2, gl = renderer.getContext();      // SIZE: how many meters wide a layer is
  const dot = (...a) => { const t = new THREE.DataTexture2DArray(new Uint8Array(a), 1, 1, 1); t.needsUpdate = true; return t; }, U = { tSkinC: { value: on ? dot(92, 92, 92, 217) : null }, tSkinN: { value: on ? dot(128, 128, 0, 255) : null }, uSkinK: { value: 0 }, uSkinS: { value: SIZE } };      // uSkinK: 0 not there yet, 1 there
  const flat = a => { const t = new THREE.DataTexture(new Uint8Array(a), 1, 1, THREE.RGBAFormat); t.needsUpdate = true; return t; }, picture = (bm, srgb) => { const t = new THREE.Texture(bm); Object.assign(t, { flipY: false, minFilter: THREE.LinearMipmapLinearFilter, needsUpdate: true }); if (srgb) t.internalFormat = 'SRGB8_ALPHA8'; return t; };
  let asked = null;
  // all layers, a piece a frame (TEST.skins: at once)
  function load() {
    if (asked || !on) return asked || Promise.resolve(); const now = !!TEST.skins, rest = () => now ? null : new Promise(f => requestAnimationFrame(f)); return asked = (async () => {
      const W = PRESS ? 1024 : 512, A = PRESS ? [PRESS.stack(0, W, N), PRESS.stack(1, W, N)] : null, raw = PRESS ? null : [plain(gl.SRGB8_ALPHA8, W), plain(gl.RGBA8, W)];
      for (let i = 0; i < N; i++) {
        let p = null; try { await PACKS.come('mat_out_' + LIST[i]); p = await PACKS.open('mat_out_' + LIST[i]); } catch (e) { if (window.TEST) console.log('DBG no pack for the walls: ' + LIST[i]); }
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
