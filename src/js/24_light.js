// =====================================================================================
// The town seen from straight above, as one picture that every material reads (12_render.js): in its colors the light that street
// lamps and shop windows throw on the ground after dark, in its alpha how much of the sky is open over each spot (little between
// tall walls, less under trees). About one dot to a meter. Lamps, windows and trees are entered as they are built, and it is drawn
// once, when the town is finished; a lamp that is knocked down has its light taken off again.
// =====================================================================================
const LMAP = (() => {
  const pad = 45, x0 = -(D.bbox[2] + pad), z0 = D.bbox[1] - pad, w = D.bbox[2] - D.bbox[0] + 2 * pad, h = D.bbox[3] - D.bbox[1] + 2 * pad, S = Math.min(1.25, 2048 / Math.max(w, h)), W = Math.ceil(w * S), H = Math.ceil(h * S);
  const type = HDR_OK ? THREE.HalfFloatType : THREE.UnsignedByteType, K = HDR_OK ? 1 : 0.4;       // (K: how the light is scaled to fit where there is only 0..1 to keep it in)
  const rt = new THREE.WebGLRenderTarget(W, H, { type, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter, generateMipmaps: false, depthBuffer: false, stencilBuffer: false });
  const lamps = [], spills = [], shades = [], cam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1); let ready = false;
  const nx = x => (-x - x0) / w * 2 - 1, nz = z => (z - z0) / h * 2 - 1;
  // one batch of soft blobs: [x, z, half length along, half length across, heading, r, g, b, kind]
  function blobs(list, alpha) {
    const p = [], u = [], c = []; for (const q of list) { const f = fwd(q[4]), r = rightOf(q[4]), P = (s, t) => { p.push(nx(q[0] + f[0] * s * q[2] + r[0] * t * q[3]), nz(q[1] + f[1] * s * q[2] + r[1] * t * q[3]), 0); u.push(s, t); c.push(q[5], q[6], q[7], q[8]); }; P(-1, -1); P(1, -1); P(1, 1); P(-1, -1); P(1, 1); P(-1, 1); }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(u, 2)); g.setAttribute('tone', new THREE.Float32BufferAttribute(c, 4));
    const m = new THREE.ShaderMaterial({ depthTest: false, depthWrite: false, side: THREE.DoubleSide, toneMapped: false, blending: THREE.CustomBlending, blendEquation: THREE.AddEquation, blendSrc: alpha ? THREE.ZeroFactor : THREE.OneFactor, blendDst: THREE.OneFactor, blendSrcAlpha: THREE.ZeroFactor, blendDstAlpha: alpha ? THREE.SrcAlphaFactor : THREE.OneFactor, transparent: true,
      vertexShader: 'attribute vec4 tone; varying vec4 vT; varying vec2 vQ; void main() { vT = tone; vQ = uv; gl_Position = vec4( position.xy, 0.0, 1.0 ); }',
      fragmentShader: `varying vec4 vT; varying vec2 vQ;
void main() {
 float r = length( vQ ), k = 0.0;
 if ( vT.a < 0.5 ) k = pow( 1.0 + r * r * 7.0, -1.5 ) * smoothstep( 1.0, 0.72, r );                              // a lamp: brightest underneath
 else if ( vT.a < 1.5 ) k = smoothstep( 1.0, 0.80, abs( vQ.y ) ) * exp( - ( vQ.x + 1.0 ) * 1.55 ) * smoothstep( 1.0, 0.4, vQ.x );   // a lit window: from the wall outward
 else { gl_FragColor = vec4( 0.0, 0.0, 0.0, 1.0 - vT.r * smoothstep( 1.0, 0.25, r ) ); return; }                  // a tree: what it takes from the sky
 gl_FragColor = vec4( vT.rgb * k, 0.0 );
}` });
    const s = new THREE.Scene(), o = new THREE.Mesh(g, m); o.frustumCulled = false; s.add(o); return { s, done: () => { g.dispose(); m.dispose(); } };
  }
  function onto(b, target, clear) { const r0 = renderer.getRenderTarget(), au = renderer.shadowMap.autoUpdate, ac = renderer.autoClear; renderer.shadowMap.autoUpdate = false; renderer.autoClear = !!clear; renderer.setRenderTarget(target); renderer.render(b.s, cam); renderer.setRenderTarget(r0); renderer.autoClear = ac; renderer.shadowMap.autoUpdate = au; if (b.done) b.done(); }
  function bake() {
    // how high everything is, then from every spot how much of the sky is left above the roofs around it
    const hw = Math.ceil(W / 2), hh = Math.ceil(H / 2), ht = new THREE.WebGLRenderTarget(W, H, { type, depthBuffer: false, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter, generateMipmaps: false }), op = new THREE.WebGLRenderTarget(hw, hh, { type, depthBuffer: false, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter, generateMipmaps: false });
    const p = [], c = []; for (const b of D.buildings) { const v = pairs(b.pts).map(q => new THREE.Vector2(nx(q[0]), nz(q[1]))), k = clamp((b.h || 5) / 200, 0, 1); for (const f of THREE.ShapeUtils.triangulateShape(v, [])) for (const i of f) { p.push(v[i].x, v[i].y, 0); c.push(k, k, k); } }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3)); g.setAttribute('tone', new THREE.Float32BufferAttribute(c, 3));
    const m = new THREE.ShaderMaterial({ depthTest: false, depthWrite: false, side: THREE.DoubleSide, toneMapped: false, transparent: true, blending: THREE.CustomBlending, blendEquation: THREE.MaxEquation, blendSrc: THREE.OneFactor, blendDst: THREE.OneFactor, vertexShader: 'attribute vec3 tone; varying vec3 vT; void main() { vT = tone; gl_Position = vec4( position.xy, 0.0, 1.0 ); }', fragmentShader: 'varying vec3 vT; void main() { gl_FragColor = vec4( vT, 1.0 ); }' });
    const s = new THREE.Scene(), o = new THREE.Mesh(g, m); o.frustumCulled = false; s.add(o); const cc = new THREE.Color(), ca = renderer.getClearAlpha(); renderer.getClearColor(cc); renderer.setClearColor(0x000000, 0); onto({ s, done: () => { g.dispose(); m.dispose(); } }, ht, true); renderer.setClearColor(cc, ca);
    const mo = FSQ.mat(`uniform sampler2D tH; uniform vec2 uM;
void main() {
 float s = 0.0; for ( int i = 0; i < 12; i ++ ) { float a = float( i ) * 0.5235988 + 0.2, t = 0.0; vec2 d = vec2( cos( a ), sin( a ) ); for ( int j = 0; j < 8; j ++ ) { float r = 1.6 * pow( 1.72, float( j ) ), h = texture2D( tH, vU + d * r / uM ).r * 200.0; t = max( t, h / r ); } s += t * t / ( 1.0 + t * t ); }
 gl_FragColor = vec4( 0.0, 0.0, 0.0, 1.0 - s / 12.0 ); }`, { tH: { value: ht.texture }, uM: { value: new THREE.Vector2(w, h) } }); FSQ.draw(mo, op); mo.dispose();
    const mc = FSQ.mat('uniform sampler2D tA; void main() { gl_FragColor = texture2D( tA, vU ); }', { tA: { value: op.texture } }); FSQ.draw(mc, rt); mc.dispose(); ht.dispose(); op.dispose();
    if (shades.length) onto(blobs(shades, true), rt); if (lamps.length) onto(blobs(lamps), rt); if (spills.length) onto(blobs(spills), rt); ready = true;
  }
  let near = null; const CELL = 24;
  // how much of the sky the trees take from (x, z): 0 in the open, close to 1 deep in the woods
  function closed(x, z) {
    if (!near) { near = new Map(); for (const s of shades) for (let i = Math.floor((s[0] - s[2]) / CELL); i <= Math.floor((s[0] + s[2]) / CELL); i++) for (let j = Math.floor((s[1] - s[2]) / CELL); j <= Math.floor((s[1] + s[2]) / CELL); j++) { const k = i * 4096 + j; if (!near.has(k)) near.set(k, []); near.get(k).push(s); } }
    let o = 1; for (const s of near.get(Math.floor(x / CELL) * 4096 + Math.floor(z / CELL)) || []) { const t = clamp((1 - Math.hypot(x - s[0], z - s[1]) / s[2]) / 0.75, 0, 1); o *= 1 - s[5] * t * t * (3 - 2 * t); } return 1 - o;
  }
  return {
    closed,
    // a street lamp whose light falls round (x, z); h: the way its arm points, so that the light is spread along the street; kind 0: tall, on an arm, 1: a post with a globe -> its number
    lamp(x, z, h, kind) { const q = hashStr(x.toFixed(1) + z.toFixed(1)), c = q < 0.72 ? [1.0, 0.70, 0.40] : [1.0, 0.83, 0.62], b = (kind ? 0.95 : 1.35) * K; lamps.push([x, z, kind ? 12 : 17, kind ? 12 : 24, h, c[0] * b, c[1] * b, c[2] * b, 0]); return lamps.length - 1; },
    // any other light that falls on the ground: how far it reaches along h and across it, its color, how strong
    glow(x, z, l, w, h, rgb, k = 1) { lamps.push([x, z, l, w, h, rgb[0] * k * K, rgb[1] * k * K, rgb[2] * k * K, 0]); return lamps.length - 1; },
    // light from a lit shop front standing from a to b (the street on the right of a->b)
    spill(a, b, rgb) { const dx = b[0] - a[0], dz = b[1] - a[1], L = Math.hypot(dx, dz); if (L < 1) return; const n = [dz / L, -dx / L], far = 2.9; spills.push([(a[0] + b[0]) / 2 + n[0] * far, (a[1] + b[1]) / 2 + n[1] * far, far, L / 2 + 0.7, Math.atan2(n[0], n[1]) / D2R, rgb[0] * K, rgb[1] * K, rgb[2] * K, 1]); },
    tree(x, z, r, k) { shades.push([x, z, r, r, 0, k, 0, 0, 2]); },
    put(i, on) { if (!ready || !lamps[i] || !HDR_OK) return; const q = lamps[i].slice(); if (!on) { q[5] = -q[5]; q[6] = -q[6]; q[7] = -q[7]; } onto(blobs([q]), rt); },   // a lamp's light taken off the ground, or put back
    bake, use() { GU.uTownMap.value = rt.texture; GU.uTownBox.value.set(x0, z0, 1 / w, 1 / h); GU.uLampK.value.set(ready ? TOD.town[0] / K : 0, ready ? TOD.town[1] : 0, 0, 0); }, rt
  };
})();
function woodsAt(x, z) { return LMAP.closed(x, z); }
