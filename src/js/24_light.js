// =====================================================================================
// The town seen from straight above, as one picture that every material reads (12_render.js): in its colors the light that street
// lamps and shop windows throw on the ground after dark, in its alpha how much of the sky is open over each spot (little between
// tall walls, less under trees). About one dot to a meter. Lamps, windows and trees are entered as they are built, and it is drawn
// once, when the town is finished; a lamp that is knocked down has its light taken off again. The roads to the next towns are in it
// too, with their own lamps and whatever else gives light beside them (L.glows, in the road's own meters), drawn in once all that stands along
// them is built; where one runs over a hill the alpha is 1 and how high the ground is, so that it is lit up there.
// =====================================================================================
const LMAP = (() => {
  const pad = 45, ways = LINKS.of(TOWN_ID), bb = D.bbox.slice(); for (const q of ways) { bb[0] = Math.min(bb[0], q.box[0]); bb[1] = Math.min(bb[1], q.box[1]); bb[2] = Math.max(bb[2], q.box[2]); bb[3] = Math.max(bb[3], q.box[3]); }
  const x0 = -(bb[2] + pad), z0 = bb[1] - pad, w = bb[2] - bb[0] + 2 * pad, h = bb[3] - bb[1] + 2 * pad, S = Math.min(1.25, 2048 / Math.max(w, h)), W = Math.ceil(w * S), H = Math.ceil(h * S);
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
    const s = new THREE.Scene(), o = new THREE.Mesh(g, m); o.frustumCulled = false; s.add(o); return { s, done: () => g.dispose() };
  }
  // (What is drawn here lets go of its shapes, but not of its materials: the graphics driver would have to make their programs again for the next town, and for every lamp that is knocked down)
  function onto(b, target, clear) { const r0 = renderer.getRenderTarget(), au = renderer.shadowMap.autoUpdate, ac = renderer.autoClear; renderer.shadowMap.autoUpdate = false; renderer.autoClear = !!clear; renderer.setRenderTarget(target); renderer.render(b.s, cam); renderer.setRenderTarget(r0); renderer.autoClear = ac; renderer.shadowMap.autoUpdate = au; if (b.done) b.done(); }
  function rise() {               // the roads out of town, with the land beside them as far as it is theirs (L.land, L.span), or else a little to each side: how high it lies, put in the place of what is in the alpha there
    const p = [], c = [], F = [1, 0.84, 0.69, 0.55, 0.43, 0.32, 0.22, 0.14, 0.07, 0.03, 0];
    for (const q of ways) { const L = q.L; let was = null; for (let s = 0; s <= L.S; s += 4) {
      const y = L.y(s), el = L.el(s) + 0.9, er = L.er(s) + 0.9, D = L.land ? F.map(f => -lerp(el, Math.max(el, L.span(s)), f)).concat(F.map(f => lerp(er, Math.max(er, L.span(s)), f)).reverse()) : [-Math.max(el + 9, L.span(s)), Math.max(er + 9, L.span(s))], e = D.map(d => { const o = L.at(s, d); return [nx(o.x + q.ox), nz(o.z + q.oz), 1 + Math.max(0, L.land && (d < -el || d > er) ? L.land(s, d) : y)]; });
      if (was && (y > 0.03 || L.land)) for (let i = 0; i + 1 < e.length; i++) for (const v of [was[i], was[i + 1], e[i + 1], was[i], e[i + 1], e[i]]) { p.push(v[0], v[1], 0); c.push(v[2]); } was = e; } }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3)); g.setAttribute('high', new THREE.Float32BufferAttribute(c, 1));
    const m = new THREE.ShaderMaterial({ depthTest: false, depthWrite: false, side: THREE.DoubleSide, toneMapped: false, transparent: true, blending: THREE.CustomBlending, blendEquation: THREE.AddEquation, blendSrc: THREE.ZeroFactor, blendDst: THREE.OneFactor, blendSrcAlpha: THREE.OneFactor, blendDstAlpha: THREE.ZeroFactor, vertexShader: 'attribute float high; varying float vH; void main() { vH = high; gl_Position = vec4( position.xy, 0.0, 1.0 ); }', fragmentShader: 'varying float vH; void main() { gl_FragColor = vec4( 0.0, 0.0, 0.0, vH ); }' });
    const s = new THREE.Scene(), o = new THREE.Mesh(g, m); o.frustumCulled = false; s.add(o); return { s, done: () => g.dispose() };
  }
  function bake() {
    // how high everything is, then from every spot how much of the sky is left above the roofs around it
    const hw = Math.ceil(W / 2), hh = Math.ceil(H / 2), ht = new THREE.WebGLRenderTarget(W, H, { type, depthBuffer: false, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter, generateMipmaps: false }), op = new THREE.WebGLRenderTarget(hw, hh, { type, depthBuffer: false, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter, generateMipmaps: false });
    const p = [], c = []; for (const b of D.buildings) { const v = pairs(b.pts).map(q => new THREE.Vector2(nx(q[0]), nz(q[1]))), k = clamp((b.h || 5) / 200, 0, 1); for (const f of THREE.ShapeUtils.triangulateShape(v, [])) for (const i of f) { p.push(v[i].x, v[i].y, 0); c.push(k, k, k); } }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3)); g.setAttribute('tone', new THREE.Float32BufferAttribute(c, 3));
    const m = new THREE.ShaderMaterial({ depthTest: false, depthWrite: false, side: THREE.DoubleSide, toneMapped: false, transparent: true, blending: THREE.CustomBlending, blendEquation: THREE.MaxEquation, blendSrc: THREE.OneFactor, blendDst: THREE.OneFactor, vertexShader: 'attribute vec3 tone; varying vec3 vT; void main() { vT = tone; gl_Position = vec4( position.xy, 0.0, 1.0 ); }', fragmentShader: 'varying vec3 vT; void main() { gl_FragColor = vec4( vT, 1.0 ); }' });
    const s = new THREE.Scene(), o = new THREE.Mesh(g, m); o.frustumCulled = false; s.add(o); const cc = new THREE.Color(), ca = renderer.getClearAlpha(); renderer.getClearColor(cc); renderer.setClearColor(0x000000, 0); onto({ s, done: () => g.dispose() }, ht, true); renderer.setClearColor(cc, ca);
    const mo = FSQ.mat(`uniform sampler2D tH; uniform vec2 uM;
void main() {
 float s = 0.0; for ( int i = 0; i < 12; i ++ ) { float a = float( i ) * 0.5235988 + 0.2, t = 0.0; vec2 d = vec2( cos( a ), sin( a ) ); for ( int j = 0; j < 8; j ++ ) { float r = 1.6 * pow( 1.72, float( j ) ), h = texture2D( tH, vU + d * r / uM ).r * 200.0; t = max( t, h / r ); } s += t * t / ( 1.0 + t * t ); }
 gl_FragColor = vec4( 0.0, 0.0, 0.0, 1.0 - s / 12.0 ); }`, { tH: { value: ht.texture }, uM: { value: new THREE.Vector2(w, h) } }); FSQ.draw(mo, op);
    const mc = FSQ.mat('uniform sampler2D tA; void main() { gl_FragColor = texture2D( tA, vU ); }', { tA: { value: op.texture } }); FSQ.draw(mc, rt); ht.dispose(); op.dispose();
    if (shades.length) onto(blobs(shades, true), rt);
    for (const [x, z, h] of LINKS.lit(TOWN_ID)) for (const e of [-4.6, 4.6]) { const f = fwd(h), b = 1.5 * K; lamps.push([x + f[0] * e, z + f[1] * e, 23, 34, h, b, 0.83 * b, 0.62 * b, 0]); }      // (the freeway's, taller and with two arms)
    if (lamps.length) onto(blobs(lamps), rt); if (spills.length) onto(blobs(spills), rt); ready = true;
  }
  let roads = !ways.length;
  function along() {              // the roads out of town, with their light
    roads = true; onto(rise(), rt); const list = []; for (const q of ways) { for (const l of q.L.lamps) { const o = q.L.at(l.s, l.d + l.a * 2.6), c = l.warm ? [1.0, 0.70, 0.40] : [1.0, 0.83, 0.62], b = 1.35 * K; list.push([o.x + q.ox, o.z + q.oz, 17, 24, o.h / D2R + 90, c[0] * b, c[1] * b, c[2] * b, 0]); } for (const [s, d, l, a] of q.L.glow) { const o = q.L.at(s, d), b = 1.15 * K; list.push([o.x + q.ox, o.z + q.oz, l, a, o.h / D2R, b, 0.86 * b, 0.66 * b, 0]); } for (const g of q.L.glows || []) list.push([g[0] + q.ox, g[1] + q.oz, g[2], g[3], g[4], g[5] * K, g[6] * K, g[7] * K, g[8] || 0]); }
    if (list.length) onto(blobs(list), rt);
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
    bake, use() { if (!roads && ready && LINKS.built) along(); GU.uTownMap.value = rt.texture; GU.uTownBox.value.set(x0, z0, 1 / w, 1 / h); GU.uLampK.value.set(ready ? TOD.town[0] / K : 0, ready ? TOD.town[1] : 0, 0, 0); }, rt
  };
})();
function woodsAt(x, z) { return LMAP.closed(x, z); }
