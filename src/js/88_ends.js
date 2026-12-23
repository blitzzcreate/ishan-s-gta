// =====================================================================================
// Where the roads between the towns (15_links.js) leave them, and what closes such a road: road-works.
//   ROADSIDE.barrier(q, s, world)   barricades, drums, lamps and a message board right across a road that is closed (q: LINKS.of, s: how far along the road)
//   ROADSIDE.truck(q, s, world)     a truck of the road crew across it, where the road is shut behind somebody
// What a car runs into there is told in 88_roads.js (across): what stands here stands in that line, or beyond it where nobody gets to.
// =====================================================================================
const WORKS = (() => {
  const OR = col(0xf0560c), WH = col(0xf1f1ec), RD = col(0xbd1418), BK = col(0x141517), RB = col(0x1c1d1f), ZN = col(0xaeb2b5), SAND = col(0xb3a27f), YE = col(0xefa50a), GLASS = col(0x090c0f), LENS = col(0xc96a08), AMBER = [2.5, 0.98, 0.09], RED = [1.5, 0.05, 0.03];
  const at = (x, y, z, ry = 0, rx = 0, rz = 0) => mtx(x, y, z, ry, 1, 1, 1, rx, rz), Q = Math.PI / 2, v3 = new THREE.Vector3(), moved = (P, m) => P.map(p => { v3.set(p[0], p[1], p[2]).applyMatrix4(m); return [v3.x, v3.y, v3.z]; });
  // Something made of solid parts (s), of sheeting that sends headlamp light back (r: in plain colors, t: pieces of the sheet of lettering) and of lamps (l: { P: its outline, c: how bright, f: how it blinks, uv, h: how wide it glows in the dark, m }).
  // put: one such thing becomes part of another, where the matrix says; ph: how far its lamps are ahead of others of its kind
  const kit = () => ({ s: new PB('paint'), r: new PB(), t: [], l: [] });
  function put(K, a, m, ph = 0, k = 1) { K.s.join(a.s, m); K.r.join(a.r, m); for (const f of a.t) K.t.push({ P: moved(f.P, m), uv: f.uv }); for (const f of a.l) K.l.push(Object.assign({}, f, { P: moved(f.P, m), f: [f.f[0] * k, f.f[1] + ph, f.f[2], f.f[3]] })); return K; }
  // flat outlines that stand upright and face heading a (degrees), as somebody in front of them sees them: from the lower left corner round to the right
  const face = (x, y, z, a, w, h) => { const c = -Math.cos(a * D2R) * w / 2, s = Math.sin(a * D2R) * w / 2; return [[x - c, y - h / 2, z - s], [x + c, y - h / 2, z + s], [x + c, y + h / 2, z + s], [x - c, y + h / 2, z - s]]; };
  const disc = (x, y, z, a, r, n = 12) => { const c = -Math.cos(a * D2R) * r, s = Math.sin(a * D2R) * r; return Array.from({ length: n }, (_, i) => { const t = (i + 0.5) / n * 6.2831853, u = Math.cos(t); return [x + c * u, y + r * Math.sin(t), z + s * u]; }); };

  // ----------------------------------------------------------------------------- what it is drawn with
  const SHEET = (() => {             // the lettering, 512 dots to 1.22 m; its lower right corner is white, which is where plain colors read it
    const c = mkCanvas(1024, 512), g = c.getContext('2d'), F = 'Overpass,system-ui,-apple-system,"Segoe UI",sans-serif', tex = texFrom(c);
    const t = (s, x, y, px, w, f = '#111') => { g.fillStyle = f; g.font = '900 ' + px + 'px ' + F; g.fillText(s, x, y, w); }, frame = (x, y, w, h, a, b, l) => { g.fillStyle = a; g.fillRect(x, y, w, h); g.strokeStyle = b; g.lineWidth = l; g.strokeRect(x + l * 1.5, y + l * 1.5, w - l * 3, h - l * 3); };
    const draw = () => {
      g.fillStyle = '#fff'; g.fillRect(0, 0, 1024, 512); g.textAlign = 'center'; g.textBaseline = 'middle';
      frame(0, 0, 512, 320, '#f4f4ef', '#111', 9); t('ROAD', 256, 98, 142, 400); t('CLOSED', 256, 226, 142, 440); frame(0, 320, 512, 128, '#f2650f', '#111', 8); t('RESURFACING', 256, 389, 78, 452);
      frame(512, 0, 512, 192, '#f1f1ec', '#1c1c1e', 6); t('ROAD CREW', 768, 70, 80, 440); t('RESURFACING  ·  14', 768, 140, 44, 420, '#b8450c'); tex.needsUpdate = true;
    };
    draw(); try { if (document.fonts && document.fonts.load) document.fonts.load('900 40px Overpass').then(draw, () => { }); } catch (e) { }      // (again once its typeface is there)
    return { tex, uv: (x, y, w, h) => [(x + 1) / 1024, 1 - (y + h - 1) / 512, (x + w - 1) / 1024, 1 - (y + 1) / 512], plain: [0.99, 0.02] };
  })();
  const CLOSED = SHEET.uv(0, 0, 512, 320), WHY = SHEET.uv(0, 320, 512, 128), CREW = SHEET.uv(512, 0, 512, 192);
  // Sheeting: it sends the light of the player's own headlamps straight back, so that it stands out of the dark from far off
  const sheetMat = std({ map: SHEET.tex, vertexColors: true, roughness: 0.42, side: THREE.DoubleSide });
  sheetMat.onBeforeCompile = sh => { withGU(sh); sh.fragmentShader = sh.fragmentShader.replace('#include <emissivemap_fragment>', '#include <emissivemap_fragment>\n if ( uHeadP.w > 0.0 ) { vec3 q = cameraPosition - vViewPosition * mat3( viewMatrix ) - uHeadP.xyz; float d = length( q ), z = dot( q, uHeadD.xyz ), s = length( q.xz - uHeadD.xz * z ) / max( z, 0.1 ); totalEmissiveRadiance += diffuseColor.rgb * uHeadP.w * 0.75 * step( 0.0, z ) * exp( - s * s * 7.0 ) * exp( - d * 0.018 ) * smoothstep( 1.0, 6.0, d ); }'); };
  sheetMat.customProgramCacheKey = () => 'sheet';
  // Lamps and the dots of a message board. Every corner tells how it blinks: how often a second, how far ahead, for how much of the time, and how bright in between (less than nothing: not there at all)
  function lampMat(map) {
    const m = new THREE.MeshBasicMaterial({ map, vertexColors: true, toneMapped: false, side: THREE.DoubleSide });
    m.onBeforeCompile = sh => {
      withGU(sh); sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nattribute vec4 fl; uniform float uTime; varying float vF;').replace('#include <begin_vertex>', '#include <begin_vertex>\n vF = fract( uTime * fl.x + fl.y ) < fl.z ? 1.0 : fl.w; if ( vF < 0.0 ) transformed = vec3( 0.0 );');
      sh.fragmentShader = sh.fragmentShader.replace('#include <common>', '#include <common>\nvarying float vF;').replace('#include <color_fragment>', '#include <color_fragment>\n diffuseColor.rgb *= vF;');
    };
    m.customProgramCacheKey = () => 'blink'; return m;
  }
  // The glow round a lamp after dark: a point as large as it is told, drawn as if it were a little nearer than the lamp, so that what holds the lamp does not cut it off
  const glowK = { value: 0 }, glowMat = new THREE.ShaderMaterial({ ...ADDED1, uniforms: { uTime: GU.uTime, uPx: GU.uPx, uGlow: GU.uGlow, uK: glowK }, toneMapped: false, fog: false,
    vertexShader: 'attribute vec3 color; attribute vec4 fl; attribute float sz; varying vec3 vC; uniform float uTime, uGlow, uK; uniform vec3 uPx; void main() { vec4 q = modelViewMatrix * vec4( position, 1.0 ); float d = - q.z, on = fract( uTime * fl.x + fl.y ) < fl.z ? 1.0 : 0.0; vC = color * uGlow * uK * exp( - d * 0.004 ); gl_Position = projectionMatrix * q; vec4 n = projectionMatrix * vec4( 0.0, 0.0, min( q.z + 0.7, - 0.3 ), 1.0 ); gl_Position.z = n.z / n.w * gl_Position.w; gl_PointSize = on * step( 0.4, d ) * clamp( sz * projectionMatrix[ 1 ][ 1 ] * uPx.y / max( d, 0.4 ), 3.0, 200.0 ); }',
    fragmentShader: 'varying vec3 vC; void main() { float r = length( gl_PointCoord - 0.5 ) * 2.0, k = max( 1.0 - r, 0.0 ); gl_FragColor = vec4( vC * k * k * ( 0.30 * exp( - r * 4.0 ) + 0.55 * exp( - r * r * 70.0 ) ), 1.0 ); }' });
  const dusk = t => { glowK.value = t.night >= 1 ? 1 : t.night > 0 ? 0.5 : 0.12; }; NIGHT.hooks.push(dusk); dusk(TOD);
  const solid = solidMat(), plainLamps = (() => { const c = mkCanvas(1, 1), g = c.getContext('2d'); g.fillStyle = '#fff'; g.fillRect(0, 0, 1, 1); return lampMat(texFrom(c)); })();
  function geo(A, ix) { const g = new THREE.BufferGeometry(); for (const k in A) g.setAttribute(k, new THREE.Float32BufferAttribute(A[k][0], A[k][1])); if (ix) g.setIndex(ix); return g; }
  function built(K, map) {           // -> a group, with everything of it in three things to draw
    const g = new THREE.Group(); K.s.mesh(solid, { parent: g });
    const p = Array.from(K.r.p.cut()), n = Array.from(K.r.n.cut()), c = Array.from(K.r.c.cut()), ix = Array.from(K.r.i.cut()), u = []; for (let i = 0; i < p.length; i += 3) u.push(SHEET.plain[0], SHEET.plain[1]);
    for (const f of K.t) { const o = p.length / 3, N = normalOf(f.P[0], f.P[2], f.P[1]); f.P.forEach((q, i) => { p.push(...q); n.push(...N); c.push(1, 1, 1); u.push(f.uv[i === 1 || i === 2 ? 2 : 0], f.uv[i > 1 ? 3 : 1]); }); ix.push(o, o + 2, o + 1, o, o + 3, o + 2); }
    const r = new THREE.Mesh(geo({ position: [p, 3], normal: [n, 3], color: [c, 3], uv: [u, 2] }, ix), sheetMat); r.castShadow = r.receiveShadow = true; g.add(r);
    const P = [], Cc = [], U = [], F = [], I = []; for (const f of K.l) { const o = P.length / 3; f.P.forEach((q, i) => { P.push(...q); Cc.push(...f.c); F.push(...f.f); if (f.uv) U.push(f.uv[i === 1 || i === 2 ? 2 : 0], f.uv[i > 1 ? 3 : 1]); else U.push(0.99, 0.02); }); for (let k = 2; k < f.P.length; k++) I.push(o, o + k, o + k - 1); }
    if (I.length) { const m = new THREE.Mesh(geo({ position: [P, 3], color: [Cc, 3], uv: [U, 2], fl: [F, 4] }, I), map ? lampMat(map) : plainLamps); g.add(m); }
    const H = K.l.filter(f => f.h); if (H.length) { const m = new THREE.Points(geo({ position: [H.flatMap(f => f.P.reduce((s, q) => [0, 1, 2].map(i => s[i] + q[i] / f.P.length), [0, 0, 0])), 3], color: [H.flatMap(f => f.c), 3], fl: [H.flatMap(f => f.f), 4], sz: [H.map(f => f.h), 1] }), glowMat); m.renderOrder = 6; g.add(m); } return g;
  }

  // ----------------------------------------------------------------------------- the things themselves, each about the point it stands on
  const cut = (P, x, s) => P.flatMap((a, i) => { const b = P[(i + 1) % P.length], u = (a[0] - x) * s, v = (b[0] - x) * s, o = u >= 0 ? [a] : []; if (u * v < 0) { const t = u / (u - v); o.push([x, a[1] + (b[1] - a[1]) * t]); } return o; });
  // the stripes on a board from x0 to x1, at 45 degrees, falling toward +x (k 1) or -x (k -1), on both of its faces, z from its middle
  function stripes(r, x0, x1, y0, y1, z, k, zc = 0, a = RD, b = WH, p = 0.215) {
    const h = y1 - y0; for (let i = -Math.ceil(h / p) - 1, x; (x = x0 + i * p) < x1 + h; i++) { const P = cut(cut([[x, y0], [x + p, y0], [x + p - k * h, y1], [x - k * h, y1]], x0, 1), x1, -1); if (P.length < 3) continue; const c = i & 1 ? a : b; r.flat(P.map(q => [q[0], q[1], zc + z]), [0, 0, 1], c); r.flat(P.map(q => [q[0], q[1], zc - z]).reverse(), [0, 0, -1], c); }
  }
  const flasher = (() => {           // a warning lamp on its battery box, with a lens to either side; it hangs from its foot at y 0
    const K = kit(), B = K.s; B.as('paint', 0.4).rbox(0, 0.095, 0, 0.17, 0.17, 0.085, 0, YE, 0.02); B.as('gloss', 0.12); for (const s of [1, -1]) { B.add(lathe([[0.098, 0], [0.098, 0.022], [0.088, 0.034]], 16), at(0, 0.265, s * 0.026, 0, s * Q), YE); B.add(lathe([[0.090, 0.028], [0.074, 0.046], [0.040, 0.057], [0, 0.060]], 16), at(0, 0.265, s * 0.026, 0, s * Q), LENS); K.l.push({ P: disc(0, 0.265, s * 0.089, s > 0 ? 0 : 180, 0.082), c: AMBER, f: [1, 0, 0.32, -1], h: s > 0 ? 1.7 : 0 }); }
    return K;
  })();
  const drum = (() => {              // 0.9 m of plastic, orange and white by turns, in a ring cut from a tire
    const K = kit(), h = [0.09, 0.22, 0.36, 0.50, 0.64, 0.78, 0.86], r = [0.285, 0.275, 0.268, 0.260, 0.252, 0.244, 0.236]; K.s.as('rubber').turn(0, 0, 0, [[0.27, 0.0], [0.36, 0.004], [0.37, 0.05], [0.345, 0.085], [0.29, 0.092], [0.27, 0.06]], RB, 18);
    for (let i = 0; i < 6; i++) { const c = i & 1 ? WH : OR, w = i & 1 ? 0.004 : 0; K.r.turn(0, 0, 0, [[r[i] + w, h[i]], [r[i + 1] + w, h[i + 1] - 0.012]], c, 18); K.s.as('paint', 0.5).turn(0, 0, 0, [[r[i + 1] + 0.001, h[i + 1] - 0.014], [r[i + 1] - 0.008, h[i + 1] - 0.006], [r[i + 1] - 0.002, h[i + 1] + 0.002]], OR, 18); }
    K.s.as('paint', 0.5).turn(0, 0, 0, [[0.236, 0.858], [0.225, 0.885], [0.17, 0.895], [0.12, 0.880], [0, 0.880]], OR, 18); K.s.rbox(0, 0.915, 0, 0.17, 0.075, 0.045, 0, OR, 0.016); return K;
  })();
  const drumLit = put(put(kit(), drum, at(0, 0, 0)), flasher, at(0, 0.93, 0));
  const cone = (() => { const K = kit(); K.s.as('rubber').rbox(0, 0.018, 0, 0.37, 0.036, 0.37, 0, RB, 0.012); const R = y => 0.142 - 0.158 * (y - 0.03); K.s.as('paint', 0.5).turn(0, 0, 0, [[R(0.03) + 0.012, 0.030], [R(0.05), 0.050], [R(0.34), 0.340]], OR, 14); K.s.turn(0, 0, 0, [[R(0.49), 0.490], [R(0.55), 0.550]], OR, 14); K.s.turn(0, 0, 0, [[R(0.65), 0.650], [R(0.71), 0.705], [0.022, 0.712], [0.018, 0.690]], OR, 14); K.r.turn(0, 0, 0, [[R(0.34) + 0.002, 0.340], [R(0.49) + 0.002, 0.490]], WH, 14); K.r.turn(0, 0, 0, [[R(0.55) + 0.002, 0.550], [R(0.65) + 0.002, 0.650]], WH, 14); return K; })();
  const bag = (() => { const K = kit(), P = [0, 0.35, 0.8, 1.2, 1.6, 2.05, 2.4].map((t, i) => [0.012 * Math.sin(i * 2.1), 0.062, -0.24 + t * 0.2, [0.02, 0.085, 0.125, 0.13, 0.125, 0.085, 0.02][i], [0.012, 0.045, 0.062, 0.058, 0.064, 0.045, 0.012][i]]); K.s.as('cloth').sheet(P.map(q => Array.from({ length: 10 }, (_, j) => { const a = j / 10 * 6.2831853; return [q[0] + q[3] * Math.cos(a), Math.max(0.004, q[1] + q[4] * Math.sin(a)), q[2]]; })), SAND, i => [P[i][0], P[i][1], P[i][2]], true); return K; })();
  // a barricade 2.44 m wide and 1.52 m high: three boards on two posts, on feet weighted down with sandbags. k: which way its stripes fall; sign: with what is the matter written on it
  const BARS = {};
  function barricade(k, sign) {
    const key = k + '_' + !!sign; if (BARS[key]) return BARS[key]; const K = kit(), B = K.s, W = 1.22, y = [0.44, 0.93, 1.42], top = sign ? 2.50 : 1.56;
    for (const x of [-0.90, 0.90]) {
      B.as('steel', 0.45).box(x, 0.80, 0, 0.045, 1.46, 0.045, 0, ZN); B.box(x, 0.045, 0, 0.05, 0.05, 1.46, 0, ZN); B.box(x, 0.13, 0, 0.062, 0.18, 0.062, 0, ZN); for (const s of [-1, 1]) { B.box(x, 0.022, s * 0.70, 0.09, 0.044, 0.06, 0, ZN); put(K, bag, at(x, 0.066, s * 0.44, x * s * 0.12)); }
      if (!sign) put(K, flasher, at(x, 1.53, 0), x > 0 ? 0.41 : 0, x > 0 ? 1.04 : 0.97);
    }
    for (const q of y) { B.as('paint', 0.5).box(0, q, 0.036, W * 2, 0.202, 0.022, 0, WH); stripes(K.r, -W, W, q - 0.101, q + 0.101, 0.0125, k, 0.036); for (const x of [-0.90, 0.90]) for (const s of [-0.05, 0.05]) B.as('steel').box(x, q + s, 0.050, 0.02, 0.02, 0.008, 0, ZN); }
    if (sign) {                      // the sign stands on the top board, on two posts of its own, and faces the town
      for (const x of [-0.42, 0.42]) B.as('steel', 0.45).box(x, 1.55, 0.010, 0.04, 1.86, 0.03, 0, ZN);
      B.as('pmetal', 0.45).box(0, 2.09, -0.012, 1.22, 0.762, 0.006, 0, ZN); K.t.push({ P: face(0, 2.09, -0.0165, 180, 1.215, 0.757), uv: CLOSED }); B.box(0, 1.535, -0.012, 1.22, 0.305, 0.006, 0, ZN); K.t.push({ P: face(0, 1.535, -0.0165, 180, 1.215, 0.300), uv: WHY });
      for (const x of [-1.02, 1.02]) put(K, flasher, at(x, 1.53, 0), x > 0 ? 0.5 : 0, 1);
    }
    return BARS[key] = K;
  }
  // The letters of a message board, five dots wide and seven high: a column to every two digits, the lowest bit on top
  const DOTS = { A: '7e0909097e', B: '7f49494936', C: '3e41414122', D: '7f4141413e', E: '7f49494941', F: '7f09090901', G: '3e4149497a', H: '7f0808087f', I: '00417f4100', K: '7f08142241', L: '7f40404040', M: '7f020c027f', N: '7f0408107f', O: '3e4141413e', P: '7f09090906', R: '7f09192946', S: '4649494931', T: '01017f0101', U: '3f4040403f', V: '1f2040201f', W: '3f4038403f', Y: '0708700807', 0: '3e5149453e', 2: '4261514946', 5: '2745454539' };
  function pages(...L) {             // up to three pages of three lines, 48 dots by 27 each, as a texture with a white corner
    const N = 10, c = mkCanvas(512, 1024), g = c.getContext('2d'); g.fillStyle = '#060504'; g.fillRect(0, 0, 512, 1024); L.forEach((lines, i) => {
      const on = new Set(); lines.forEach((s, j) => { const x0 = Math.floor((48 - (s.length * 6 - 1)) / 2); for (let k = 0; k < s.length; k++) if (DOTS[s[k]]) for (let a = 0; a < 5; a++) { const b = parseInt(DOTS[s[k]].substr(a * 2, 2), 16); for (let r = 0; r < 7; r++) if (b >> r & 1) on.add((x0 + k * 6 + a) + ',' + (1 + j * 9 + r)); } });
      for (let y = 0; y < 27; y++) for (let x = 0; x < 48; x++) { const l = on.has(x + ',' + y); g.fillStyle = l ? '#ffb020' : '#1c1409'; g.beginPath(); g.arc((x + 0.5) * N + 16, (y + 0.5) * N + 8 + i * 288, l ? 4.6 : 2.6, 0, 6.2832); g.fill(); }
    }); g.fillStyle = '#fff'; g.fillRect(488, 990, 24, 34); return texFrom(c);
  }
  // a message board on a trailer: 3.2 m wide, put up on its mast. It faces the town (-z), its drawbar away to the right
  function board(n) {
    const K = kit(), B = K.s, fr = (x, y, z, w, h, d, ry = 0, rx = 0, rz = 0) => B.as('paint', 0.45).rbox(x, y, z, w, h, d, ry, OR, 0.012, rx, rz);
    fr(0, 0.52, -0.55, 2.5, 0.09, 0.09); fr(0, 0.52, 0.55, 2.5, 0.09, 0.09); for (const x of [-1.2, -0.4, 0.4, 1.2]) fr(x, 0.52, 0, 0.09, 0.09, 1.1); for (const s of [-1, 1]) fr(1.80, 0.52, s * 0.28, 1.34, 0.08, 0.08, s * 0.43); fr(2.62, 0.52, 0, 0.5, 0.09, 0.09); B.as('steel').cyl(2.80, 0, 0, 0.03, 0.62, ZN); B.cyl(2.80, 0, 0, 0.10, 0.02, ZN); B.rbox(2.93, 0.55, 0, 0.16, 0.07, 0.10, 0, ZN, 0.02);
    for (const x of [-1.2, 1.2]) for (const z of [-0.95, 0.95]) { fr(x, 0.52, z * 0.8, 0.07, 0.07, 0.5); B.as('steel').cyl(x, 0.03, z, 0.026, 0.72, ZN); B.cyl(x, 0, z, 0.11, 0.03, ZN); }
    for (const s of [-1, 1]) { B.as('rubber').add(lathe([[0.19, 0], [0.30, 0], [0.325, 0.03], [0.325, 0.15], [0.30, 0.18], [0.19, 0.18]], 18), at(0, 0.325, s * 0.62, 0, s * Q), RB); B.as('paint').add(lathe([[0.19, 0.15], [0.17, 0.11], [0.08, 0.10], [0.07, 0.15], [0, 0.155]], 14), at(0, 0.325, s * 0.62, 0, s * Q), WH); B.as('paint', 0.45).sheet([-0.1, 0.12, 0.34, 0.56, 0.78, 1.0].map(t => { const a = (t * 1.1 - 0.05) * Math.PI; return [0.60, 0.81, 0.83].map((z, i) => [-Math.cos(a) * (0.40 - (i > 1 ? 0.04 : 0)), 0.325 + Math.sin(a) * (0.40 - (i > 1 ? 0.04 : 0)), s * z]); }), OR, [0, 0.325, s * 0.6]); }
    B.as('paint', 0.5).rbox(-0.80, 0.80, 0, 0.72, 0.46, 0.80, 0, OR, 0.03); B.rbox(0.80, 0.80, 0, 0.72, 0.46, 0.80, 0, OR, 0.03); for (const s of [-0.80, 0.80]) B.as('matte').rbox(s, 0.92, -0.402, 0.16, 0.05, 0.012, 0, BK, 0.004);
    fr(0, 1.42, 0, 0.16, 1.90, 0.16); B.as('steel').rbox(0, 2.75, 0.02, 0.11, 1.9, 0.11, 0, ZN, 0.01); B.as('paint', 0.4).rbox(0, 2.98, -0.10, 3.28, 1.98, 0.14, 0, BK, 0.025); for (const [y, h] of [[3.955, 0.05], [2.005, 0.05]]) fr(0, y, -0.10, 3.32, h, 0.18); for (const x of [-1.64, 1.64]) fr(x, 2.98, -0.10, 0.05, 2.0, 0.18);
    for (const y of [2.45, 2.98, 3.51]) fr(0, y, -0.01, 3.2, 0.06, 0.05); for (const x of [-1.1, 0, 1.1]) fr(x, 2.98, -0.01, 0.06, 1.9, 0.05); B.as('gloss', 0.10).box(0, 4.20, 0.10, 1.9, 0.035, 0.86, 0, col(0x0b1630), 0.32); B.as('steel').box(0, 4.18, 0.10, 1.94, 0.03, 0.90, 0, ZN, 0.32); B.box(0, 4.06, 0.04, 0.10, 0.22, 0.10, 0, ZN);
    for (let i = 0; i < n; i++) { const y = 1 - (8 + i * 288 + 270) / 1024; K.l.push({ P: face(0, 2.98, -0.176, 180, 3.10, 1.744), c: [1.9, 1.9, 1.9], f: [1 / (n * 2.6), -i / n, 1 / n, -1], uv: [16 / 512, y, 496 / 512, y + 270 / 1024] }); }
    return K;
  }
  // lamps on a black panel 2.44 m by 1.22 m that show an arrow to both sides, one half a second on and off; about its middle, facing -z and +z
  const arrows = (() => {
    const K = kit(), B = K.s, L = []; B.as('matte', 0.6).rbox(0, 0, 0, 2.44, 1.22, 0.07, 0, BK, 0.02); B.as('paint', 0.45); for (const y of [-0.62, 0.62]) B.rbox(0, y, 0, 2.52, 0.045, 0.12, 0, YE, 0.01); for (const x of [-1.24, 1.24]) B.rbox(x, 0, 0, 0.045, 1.24, 0.12, 0, YE, 0.01);
    for (const m of [-1, 1]) for (const i of [0, 1, 2]) for (const j of i ? [-1, 1] : [0]) L.push([m * (1.06 - i * 0.21), j * i * 0.21, 1]); for (const x of [-0.66, -0.33, 0, 0.33, 0.66]) L.push([x, 0, 1]); for (const x of [-0.24, 0.24]) for (const i of [1, 2]) for (const j of [-1, 1]) L.push([x + (x < 0 ? 1 : -1) * (i - 1.5) * 0.21, j * i * 0.21, 0]);
    for (const [x, y, on] of L) for (const s of [-1, 1]) { B.as('gloss', 0.15).add(lathe([[0.068, 0], [0.060, 0.016], [0.034, 0.026], [0, 0.029]], 12), at(x, y, s * 0.034, 0, s * Q), LENS); B.as('matte').add(lathe([[0.076, 0], [0.076, 0.012]], 12), at(x, y, s * 0.034, 0, s * Q), BK); if (on) K.l.push({ P: disc(x, y, s * 0.066, s > 0 ? 0 : 180, 0.064, 10), c: AMBER, f: [0.62, 0, 0.55, -1], h: s > 0 ? 0.62 : 0 }); }
    return K;
  })();

  // ----------------------------------------------------------------------------- the truck: 7.9 m long and 2.4 m wide, about the middle of it, its front at +z
  let TRUCK = null;
  function truck() {
    if (TRUCK) return TRUCK; const K = kit(), B = K.s, DK = col(0x222427), GR = col(0x3a3d40), WD = col(0x8a6a45), body = () => B.as('gloss', 0.28);
    const wheel = (x, z, s) => { B.as('rubber').add(lathe([[0.30, 0], [0.44, 0], [0.485, 0.03], [0.497, 0.07], [0.497, 0.21], [0.485, 0.25], [0.44, 0.28], [0.31, 0.28], [0.30, 0.26]], 24), at(x, 0.497, z, 0, 0, -s * Q), RB); B.as('paint', 0.4).add(lathe([[0.305, 0.268], [0.285, 0.262], [0.272, 0.17], [0.165, 0.135], [0.150, 0.165], [0.085, 0.185], [0.075, 0.235], [0, 0.24]], 24), at(x, 0.497, z, 0, 0, -s * Q), WH); for (let i = 0; i < 8; i++) { const a = i / 8 * 6.2832; B.as('chrome', 0.3).box(x + s * 0.158, 0.497 + 0.118 * Math.sin(a), z + 0.118 * Math.cos(a), 0.05, 0.026, 0.026, 0, ZN); } };
    for (const s of [-1, 1]) { wheel(s * 0.82, 2.75, s); wheel(s * 0.90, -2.20, s); wheel(s * 0.58, -2.20, s); B.as('matte').box(s * 0.43, 0.86, -0.15, 0.08, 0.24, 7.5, 0, DK); }
    B.as('matte').add(lathe([[0.07, -0.95], [0.07, 0.95]], 10), at(0, 0.497, -2.20, 0, 0, Q), DK); B.add(lathe([[0, -0.22], [0.17, -0.13], [0.21, 0], [0.17, 0.13], [0, 0.22]], 12), at(0, 0.497, -2.20, 0, Q), DK); B.add(lathe([[0.06, -0.9], [0.06, 0.9]], 8), at(0, 0.497, 2.75, 0, 0, Q), DK); B.box(0, 0.72, 2.6, 0.7, 0.5, 1.6, 0, DK);
    // the cab: level cuts with round corners, [height, half its width, its rear and front, how round]
    const loop = ([y, w, zb, zf, r]) => { const P = []; for (let q = 0; q < 4; q++) { const cx = q === 0 || q === 3 ? w - r : r - w, cz = q < 2 ? zf - r : zb + r, a0 = [0, Q, 2 * Q, 3 * Q][q]; for (let i = 0; i <= 4; i++) { const a = a0 + i / 4 * Q; P.push([cx + r * Math.cos(a), y, cz + r * Math.sin(a)]); } } return P; };
    const cab = [[0.70, 1.00, 0.56, 2.24, 0.10], [0.76, 1.05, 0.54, 2.29, 0.14], [1.58, 1.07, 0.53, 2.31, 0.16], [1.64, 1.06, 0.53, 2.27, 0.16], [2.34, 0.95, 0.56, 1.78, 0.18], [2.46, 0.90, 0.60, 1.66, 0.20], [2.54, 0.78, 0.72, 1.46, 0.22], [2.565, 0.50, 0.95, 1.25, 0.14]], rows = cab.map(loop); body().sheet(rows, YE, i => [0, clamp(cab[i][0], 1.0, 2.2), 1.3], true); B.flat(rows[7].slice().reverse(), [0, 1, 0], YE); B.as('matte').flat(rows[0], [0, -1, 0], DK);
    const k = y => (y - 1.64) / 0.70, X = y => 1.06 - 0.11 * k(y), Z = y => 2.27 - 0.49 * k(y), pane = (P, o) => { let n = normalOf(P[0], P[1], P[2]); if (n[0] * o[0] + n[1] * o[1] + n[2] * o[2] < 0) { P = P.slice().reverse(); n = [-n[0], -n[1], -n[2]]; } const c = P.reduce((s, q) => [s[0] + q[0] / 4, s[1] + q[1] / 4, s[2] + q[2] / 4], [0, 0, 0]), off = (d, g) => P.map(q => { const v = [q[0] - c[0], q[1] - c[1], q[2] - c[2]], l = Math.hypot(...v), f = 1 + g / l; return [0, 1, 2].map(i => c[i] + v[i] * f + n[i] * d); }); B.as('matte', 0.7).flat(off(0.004, 0.035), n, BK); B.as('gloss', 0.05).flat(off(0.009, 0), n, GLASS); };
    pane([[-X(1.71) + 0.17, 1.71, Z(1.71)], [X(1.71) - 0.17, 1.71, Z(1.71)], [X(2.27) - 0.19, 2.27, Z(2.27)], [-X(2.27) + 0.19, 2.27, Z(2.27)]], [0, 0.3, 1]); pane([[-0.62, 1.74, 0.534], [0.62, 1.74, 0.534], [0.58, 2.24, 0.556], [-0.58, 2.24, 0.556]], [0, 0, -1]);
    for (const s of [-1, 1]) {
      pane([[s * X(1.72), 1.72, 0.74], [s * X(1.72), 1.72, Z(1.72) - 0.25], [s * X(2.26), 2.26, Z(2.26) - 0.24], [s * X(2.26), 2.26, 0.77]], [s, 0, 0]);
      for (const z of [0.66, 2.08]) B.as('matte').box(s * 1.069, 1.17, z, 0.006, 0.80, 0.012, 0, BK); B.as('matte').box(s * 1.066, 0.79, 1.37, 0.006, 0.010, 1.42, 0, BK); B.as('matte', 0.5).rbox(s * 1.085, 1.50, 0.82, 0.03, 0.045, 0.17, 0, BK, 0.01); K.t.push({ P: face(s * 1.079, 1.16, 1.40, s * 90, 1.08, 0.405), uv: CREW });
      B.as('matte', 0.5).rbox(s * 1.34, 1.98, 2.16, 0.20, 0.42, 0.10, s * 0.15, BK, 0.03); B.as('chrome', 0.06).box(s * 1.335, 1.98, 2.107, 0.165, 0.37, 0.006, s * 0.15, col(0xb8c0c6)); for (const y of [1.80, 2.14]) B.as('matte', 0.5).pipe([[s * 1.03, y - 0.02, 2.06], [s * 1.30, y, 2.18]], 0.014, BK, 6);
      B.as('steel', 0.4).rbox(s * 0.95, 0.44, 1.36, 0.24, 0.05, 0.72, 0, ZN, 0.01); for (const z of [1.08, 1.64]) B.box(s * 0.92, 0.60, z, 0.05, 0.30, 0.04, 0, ZN); B.as('chrome', 0.22).add(lathe([[0, 0], [0.22, 0.01], [0.27, 0.05], [0.27, 0.93], [0.22, 0.97], [0, 0.98]], 20), at(s * 0.86, 0.66, -0.78, 0, Q), ZN); for (const z of [-0.55, -0.02]) B.as('matte').add(lathe([[0.276, 0], [0.276, 0.05]], 20), at(s * 0.86, 0.66, z, 0, Q), BK);
      // a fender over the front wheel, and what is in the front beside the grille
      body().sheet(Array.from({ length: 15 }, (_, i) => { const a = (-0.10 + i / 14 * 1.14) * Math.PI; return [[0.70, 0.62], [1.00, 0.62], [1.07, 0.60], [1.095, 0.565], [1.09, 0.545]].map(([x, r]) => [s * x, 0.497 + r * Math.sin(a), 2.75 + r * Math.cos(a)]); }), YE, i => [s * 0.80, 0.60, 2.75]); B.as('matte').add(lathe([[0.54, 0], [0.54, 0.34], [0.10, 0.34]], 22), at(s * 0.72, 0.52, 2.75, 0, 0, -s * Q), DK);
      body().loft([[s * 0.86, 0.70, 3.50, 0.20, 0.34, 0.75], [s * 0.86, 0.78, 3.50, 0.225, 0.37, 0.75], [s * 0.84, 1.14, 3.46, 0.225, 0.37, 0.75], [s * 0.80, 1.30, 3.38, 0.20, 0.33, 0.7], [s * 0.77, 1.37, 3.30, 0.10, 0.20, 0.6], [s * 0.77, 1.375, 3.30, 0, 0]], YE, 24, 0.13);
      B.as('chrome', 0.10).rbox(s * 0.86, 1.01, 3.845, 0.27, 0.22, 0.05, s * 0.08, ZN, 0.03); B.as('gloss', 0.05).rbox(s * 0.86, 1.01, 3.866, 0.22, 0.17, 0.03, s * 0.08, col(0xdfe6ea), 0.03); K.l.push({ P: disc(s * 0.86, 1.01, 3.886, 0, 0.055), c: [0.9, 0.86, 0.75], f: [0, 0, 1, 1] }); B.as('gloss', 0.15).rbox(s * 1.03, 0.86, 3.30, 0.06, 0.09, 0.14, 0, LENS, 0.02);
      for (const [x, y, z, a] of [[1.063, 0.86, 3.30, 90], [1.215, 1.15, -3.7, 90]]) K.l.push({ P: face(s * x, y, z, s * a, 0.11, 0.06), c: AMBER, f: [1.35, 0, 0.5, 0.06] }); K.l.push({ P: face(s * 0.98, 0.98, -4.036, 180, 0.16, 0.09), c: RED, f: [0, 0, 1, 1] }); K.l.push({ P: face(s * 0.80, 0.98, -4.036, 180, 0.14, 0.09), c: AMBER, f: [1.35, 0, 0.5, 0.06] }); B.as('matte').rbox(s * 0.90, 0.98, -4.0, 0.42, 0.14, 0.06, 0, BK, 0.01); B.as('rubber').box(s * 0.74, 0.50, -2.92, 0.62, 0.62, 0.012, 0, RB);
    }
    const arch = ([z, w, y, r]) => { const P = [[-w, 0.90, z]]; for (let i = 0; i <= 5; i++) { const a = Math.PI - i / 5 * Q; P.push([-w + r + r * Math.cos(a), y - r + r * Math.sin(a), z]); } P.push([0, y + 0.012, z]); for (let i = 0; i <= 5; i++) { const a = Q - i / 5 * Q; P.push([w - r + r * Math.cos(a), y - r + r * Math.sin(a), z]); } P.push([w, 0.90, z]); return P; }, hood = [[2.26, 0.98, 1.625, 0.17], [2.75, 0.945, 1.59, 0.17], [3.35, 0.88, 1.525, 0.16], [3.70, 0.83, 1.455, 0.15], [3.80, 0.80, 1.41, 0.14], [3.84, 0.765, 1.36, 0.12]].map(arch); body().sheet(hood, YE, i => [0, 1.0, hood[i][0][2] - (i > 3 ? 0.4 : 0)]); B.flat(hood[5].slice().reverse(), [0, 0, 1], YE);
    B.as('matte', 0.5).rbox(0, 1.13, 3.842, 0.96, 0.40, 0.03, 0, BK, 0.02); for (let i = 0; i < 6; i++) B.as('chrome', 0.2).rbox(0, 0.975 + i * 0.062, 3.862, 0.90, 0.020, 0.02, 0, ZN, 0.006); B.as('steel', 0.35).rbox(0, 0.60, 3.88, 1.90, 0.30, 0.13, 0, ZN, 0.03); for (const s of [-1, 1]) B.rbox(s * 1.02, 0.60, 3.80, 0.32, 0.30, 0.12, s * 0.62, ZN, 0.03); B.as('matte').rbox(0, 0.80, 3.55, 1.5, 0.36, 0.50, 0, DK, 0.02); B.as('matte').rbox(0, 1.652, 2.24, 1.70, 0.03, 0.16, 0, BK, 0.01); for (const s of [-0.55, 0.25]) B.as('matte').pipe([[s, 1.68, 2.285], [s + 0.30, 1.98, 2.055], [s + 0.36, 2.04, 2.008]], 0.010, BK, 5);
    // the bed: planks on steel, a headboard, boards between stakes
    B.as('paint', 0.5).rbox(0, 1.12, -1.84, 2.42, 0.15, 4.32, 0, GR, 0.015); for (let i = 0; i < 9; i++) B.as('wood').box(-1.04 + i * 0.26, 1.205, -1.84, 0.25, 0.03, 4.22, 0, WD); B.as('matte').box(0, 1.00, -1.84, 1.1, 0.12, 4.1, 0, DK);
    B.as('paint', 0.45).rbox(0, 1.78, 0.29, 2.36, 1.12, 0.03, 0, GR, 0.008); for (const x of [-1.16, -0.58, 0, 0.58, 1.16]) B.rbox(x, 1.80, 0.27, 0.06, 1.20, 0.07, 0, GR, 0.01); B.rbox(0, 2.39, 0.27, 2.40, 0.07, 0.09, 0, GR, 0.012);
    for (const s of [-1, 1]) { for (const z of [0.12, -0.92, -1.96, -3.0, -3.92]) B.as('steel').rbox(s * 1.165, 1.50, z, 0.045, 0.64, 0.06, 0, ZN, 0.008); for (const y of [1.40, 1.66]) B.as('wood', 0.6).box(s * 1.195, y, -1.90, 0.022, 0.17, 4.12, 0, col(0xe0600f)); }
    for (const x of [-0.8, 0, 0.8]) B.as('steel').rbox(x, 1.50, -3.94, 0.06, 0.64, 0.045, 0, ZN, 0.008); for (const y of [1.40, 1.66]) B.as('wood', 0.6).box(0, y, -3.97, 2.36, 0.17, 0.022, 0, col(0xe0600f)); B.as('steel').rbox(0, 0.62, -3.95, 2.0, 0.12, 0.08, 0, ZN, 0.01); for (const s of [-0.7, 0.7]) B.box(s, 0.80, -3.90, 0.07, 0.36, 0.07, 0, ZN);
    for (const s of [-1, 1]) for (let i = 0; i < 14; i++) { const z = 0.16 - i * 0.30, P = [[s * 1.213, 1.095, z], [s * 1.213, 1.095, z - 0.28], [s * 1.213, 1.145, z - 0.28], [s * 1.213, 1.145, z]]; K.r.flat(s > 0 ? P : P.reverse(), [s, 0, 0], i & 1 ? WH : RD); } for (let i = 0; i < 6; i++) { const x = -0.98 + i * 0.33; K.r.flat([[x, 0.595, -3.992], [x, 0.645, -3.992], [x + 0.31, 0.645, -3.992], [x + 0.31, 0.595, -3.992]], [0, 0, -1], i & 1 ? WH : RD); }
    // what it carries: drums, cones, sandbags, and over it all the board with the arrows
    put(K, drum, at(-0.72, 1.22, -3.45)); put(K, drum, at(-0.70, 1.22, -2.78, 1)); put(K, drum, at(0.74, 1.22, -3.50, 2)); for (const [x, z, n] of [[0.80, -0.20, 7], [0.80, -0.66, 5], [-0.82, -0.24, 6]]) for (let i = 0; i < n; i++) put(K, cone, at(x, 1.22 + i * 0.085, z, i * 0.07)); for (let i = 0; i < 5; i++) put(K, bag, at(-0.86 + (i % 3) * 0.27, 1.22 + (i > 2 ? 0.10 : 0), -0.95, 0.1 * (i - 2)));
    for (const z of [-2.75, -1.05]) { B.as('paint', 0.45).rbox(0, 1.90, z, 0.08, 1.40, 0.08, 0, YE, 0.01); for (const s of [-1, 1]) B.pipe([[s * 0.55, 1.23, z], [0, 2.05, z]], 0.022, YE, 6); } put(K, arrows, at(0, 3.02, -1.90, Q)); B.as('paint', 0.5).rbox(0, 1.44, -1.90, 0.50, 0.42, 0.80, 0, GR, 0.02);
    // amber lamps on the roof, and two beacons on the headboard
    B.as('matte', 0.5).rbox(0, 2.60, 1.12, 1.34, 0.06, 0.26, 0, BK, 0.02); for (let i = 0; i < 6; i++) { const x = -0.54 + i * 0.216; B.as('gloss', 0.12).rbox(x, 2.67, 1.12, 0.20, 0.09, 0.25, 0, LENS, 0.025); const f = [2.0, i % 3 / 3 + (i > 2 ? 0.5 : 0), 0.30, -1]; for (const a of [0, 180]) K.l.push({ P: face(x, 2.672, 1.12 + (a ? -0.128 : 0.128), a, 0.165, 0.062), c: AMBER, f, h: a ? 1.1 : 0 }); if (i === 0 || i === 5) K.l.push({ P: face(x + (i ? 0.103 : -0.103), 2.672, 1.12, i ? 90 : 270, 0.19, 0.062), c: AMBER, f }); }
    for (const s of [-1, 1]) { B.as('matte').cyl(s * 1.05, 2.42, 0.27, 0.075, 0.045, BK); B.as('gloss', 0.10).turn(s * 1.05, 2.465, 0.27, [[0.066, 0], [0.066, 0.10], [0.050, 0.14], [0, 0.152]], LENS, 14); for (let a = 0; a < 360; a += 60) { const f = fwd(a); K.l.push({ P: face(s * 1.05 + f[0] * 0.060, 2.52, 0.27 + f[1] * 0.060, a, 0.066, 0.092), c: AMBER, f: [1.2, s * a / 360 + 0.25 * s, 0.34, -1], h: a % 180 ? 0 : 1.6 }); } }
    return TRUCK = K;
  }

  // ----------------------------------------------------------------------------- put together, right across a road
  // Out of town is +z here, and +x to the right of somebody who drives that way. x0 to x1: as far as a car could get; a, b: the curbs
  function lines(q, s) { const L = q.L, w = [L.wl(s), L.wr(s), L.el(s) + 0.4, L.er(s) + 0.4]; return q.end ? { a: -w[1], b: w[0], x0: -w[3], x1: w[2], more: [2, 2] } : { a: -w[0], b: w[1], x0: -w[2], x1: w[3], more: [q.L.id === 'sr520' ? 0 : 2, 2] }; }      // (more: how much farther the drums go; on 166th Ave NE a house stands on the left)
  function drums(K, x0, x1, y, r, lit) { const n = Math.round(Math.abs(x1 - x0) / 1.25); for (let i = 0; i <= n; i++) put(K, lit && (i & 1) === (lit > 1 ? 1 : 0) ? drumLit : drum, at(x0 + (n ? (x1 - x0) * i / n : 0), y, (r() - 0.5) * 0.3, r() * 6), r(), 0.94 + r() * 0.12); }
  // barricades side by side, as many as go between two points, and the way their stripes fall: down toward x = m
  function wall(K, x0, x1, m, r, sign) { const n = Math.floor((x1 - x0) / 2.46); if (n < 1) return 0; const d = (x1 - x0) / n; for (let i = 0; i < n; i++) { const x = x0 + (i + 0.5) * d; put(K, barricade(x < m ? 1 : -1, sign && sign.includes(i)), at(x, 0, (r() - 0.5) * 0.10, (r() - 0.5) * 0.07), r(), 0.95 + r() * 0.1); if (i) put(K, cone, at(x0 + i * d + (r() - 0.5) * 0.2, 0, -0.50 + r() * 0.1, r())); } return n; }
  function stand(K, q, s, world, map) {      // in the town's own meters, on the slope of the road
    const L = q.L, p = L.at(s, 0), g = built(K, map); g.rotation.order = 'YXZ'; g.position.set(p.x + q.ox, p.y, p.z + q.oz); g.rotation.y = p.h + (q.end ? Math.PI : 0); g.rotation.x = -Math.atan(L.g(s) * (q.end ? -1 : 1)); world.add(g); return g;
  }
  function barrier(q, s, world) {
    const K = kit(), w = lines(q, s), r = mulberry(Math.floor(hashStr('works' + TOWN.id + q.L.id) * 1e9)), m = (w.a + w.b) / 2, n = Math.floor((w.b - w.a - 0.06) / 2.46), to = TOWN_INFO[q.to].name.toUpperCase();
    wall(K, w.a + 0.03, w.b - 0.03, m, r, n > 4 ? [1, n - 3] : [n >> 1]); drums(K, w.a - 0.62, w.x0 - w.more[0], CURB, r, 1); drums(K, w.b + 0.62, w.x1 + w.more[1], CURB, r, 2);
    put(K, board(2), at(w.b - (n > 4 ? 2.6 : 1.9), 0, 3.8, 0.10)); for (let i = 0; i < 5; i++) put(K, cone, at(w.a + 0.5 + i * 0.35, 0, 2.2 + i * 2.1 + r() * 0.3, r()));
    return stand(K, q, s, world, pages(q.L.id === 'sr520' ? ['SR 520', q.end ? 'EAST' : 'WEST', 'CLOSED'] : [to, 'ROAD', 'CLOSED'], ['REPAVING', 'NO THRU', 'TRAFFIC']));
  }
  // (a road can be shut like that again and again: at each place the same truck is brought out)
  const PARKED = {};
  function across(q, s, world) {
    const key = TOWN.id + q.L.id + s.toFixed(1); if (PARKED[key]) { PARKED[key].visible = true; return PARKED[key]; }
    const K = kit(), w = lines(q, s), r = mulberry(Math.floor(hashStr(key) * 1e9)), m = (w.a + w.b) / 2, side = r() < 0.5 ? 1 : -1; put(K, truck(), at(m, 0, 0, side * Q)); for (const [a, b, c] of [[w.a + 0.1, m - 4.15, -1], [m + 4.15, w.b - 0.1, 1]]) if (b - a > 0.4) { const n = wall(K, a, b, m, r); if (!n) drums(K, a + 0.3, b - 0.1, 0, r, 1); else if (b - a - n * 2.46 > 1.3) for (const x of [a + 0.36, b - 0.36]) put(K, drum, at(x, 0, 0.1, r() * 6)); }
    drums(K, w.a - 0.62, w.x0, CURB, r, 1); drums(K, w.b + 0.62, w.x1, CURB, r, 2); return PARKED[key] = stand(K, q, s, world);
  }
  ROADSIDE.barrier = barrier; ROADSIDE.truck = across;
  if (LINKS.all.length) ROADSIDE.part(LINKS.all[0].id, k => { const g = built(put(kit(), flasher, at(0, 0, 0))); g.visible = false; k.G.add(g); truck(); });      // (what these are drawn with is made ready, and the truck built, while the game loads)
  return { kit, put, built, at, face, disc, drum, cone, barricade, truck };
})();

// =====================================================================================
// What stands where a road comes into a town, on the ground that has been laid there (29_ends.js has that, and what grows on it). All of it is for show: a car is held there by the limits of the road
// (LINKS: L.room) or by the edge of the map (EDGE), and these are the things that show it why.
// =====================================================================================
if (LINKS.all.length) (() => {
  const K = ROADKIT, near = (id, town) => LINKS.of(town).find(q => q.L.id === id), P2 = (q, up, ...P) => P.map(p => [p[0] - q.ox, up, p[1] - q.oz]);      // (places given in the meters of a town)
  // a post that keeps cars off a path: dark green, a white band that shines round its neck
  const bollard = (k, x, y, z) => { const b = K.kit(k), c = col(0x2f3b36); b.D.as('pmetal', 0.45).turn(x, y - 0.1, z, [[0.075, 0], [0.075, 0.98], [0.068, 1.02], [0.045, 1.05], [0, 1.06]], c, 12); b.D.turn(x, y, z, [[0.105, 0], [0.105, 0.03], [0.08, 0.05]], c, 12); b.D.as('gloss').turn(x, y, z, [[0.0765, 0.74], [0.078, 0.75], [0.078, 0.84], [0.0765, 0.85]], col(0xf0f0ea), 12); };
  // someone on foot above a bicycle, on the yellow-green that is kept for them; an arrow that points down at the crossing
  const LIME = '#c9e220', walker = () => K.print('trail', 1.08, 1.08, 230, (g, W) => {
    const BL = K.ink.BLACK, line = (w, ...p) => { g.lineWidth = w; g.beginPath(); p.forEach((q, i) => i ? g.lineTo(q[0], q[1]) : g.moveTo(q[0], q[1])); g.stroke(); }; g.translate(W / 2, W / 2); g.save(); g.rotate(Math.PI / 4); g.translate(-38, -38); K.ink.plate(g, 76, 76, LIME, BL, 1.5, 5, 1.3); g.restore(); g.strokeStyle = g.fillStyle = BL; g.lineJoin = g.lineCap = 'round';
    g.beginPath(); g.arc(1.5, -33.5, 4.4, 0, 6.283); g.fill(); line(7, [0.5, -25], [-1, -15]); line(3.2, [1, -26], [7, -19], [11, -19.5]); line(3.2, [-0.5, -26], [-7, -20], [-8, -14]); line(4.2, [-0.5, -14], [5, -7], [7, 2]); line(4.2, [-1.5, -14], [-5, -6], [-11, 1]);
    for (const x of [-13, 13]) { g.lineWidth = 2.8; g.beginPath(); g.arc(x, 21, 8.6, 0, 6.283); g.stroke(); } line(2.6, [-13, 21], [-6, 10.5], [8.5, 10.5], [0.5, 21], [-13, 21]); line(2.6, [0.5, 21], [-6.6, 7.5]); line(3, [-9.5, 7.2], [-3.6, 7.2]); line(2.6, [13, 21], [7.8, 6.6], [12.6, 5.4]);
  }), down = m => K.print('trailarrow' + m, 0.61, 0.305, 230, (g, W, H) => { K.ink.plate(g, W, H, LIME, K.ink.BLACK, 1.2, 3, 1); K.ink.arrow(g, W / 2 + 2 * m, H / 2 - 1, 25, m > 0 ? 225 : 135, K.ink.BLACK, 50); });

  ROADSIDE.part('hill', k => {
    const L = k.L, kk = near('hill', 'kirkland'), rr = near('hill', 'redmond'), e = (s, g) => (g > 0 ? L.er(s) : L.el(s));
    // Kirkland: behind the last building the yard ends at a fence, which runs on into the railing along the road
    { const p = K.spot(L, 7.6, e(7.6, 1) + 0.1, CURB); K.fence(k, [...P2(kk, CURB, [380.95, 4.0], [380.95, 40], [380.95, 68.6]), [p[0], p[1], p[2]]]); }
    // Redmond: the trail over Redmond Way. The firs of the hill (88_side_hill.js) keep their branches off it, and off the sidewalk where the road comes down into town
    const W = TRAIL.map(T => T.P.map(p => [p[0] - rr.ox, p[1] - rr.oz])), o = {};
    if (HILL) HILL.trail = (X, Z, H) => { if (!L.find(X, Z, o) || o.s < 586) return false; let a = Math.abs(o.d) - e(o.s, o.d) - 0.9; for (const P of W) for (let j = 0; j + 1 < P.length; j++) { const [x, z] = P[j], dx = P[j + 1][0] - x, dz = P[j + 1][1] - z, t = clamp(((X - x) * dx + (Z - z) * dz) / (dx * dx + dz * dz), 0, 1); a = Math.min(a, Math.hypot(x + dx * t - X, z + dz * t - Z) - 1.7); } return a < 0.6 + 0.21 * H; };
    const T = new K.Tape(), ax = K.along(L, 590, 630, 0, { step: 2 }); for (let i = -7; i <= 7; i++) { const d = i * 1.08, c = lerp(604, 609.4, (12.2 - d) / 24.4) - 590; T.add(ax, d, 0.5, { from: c - 1.5, to: c + 1.5, lift: 0.014 }); } T.mesh(k.G, K.paint('white'));
    for (const [g, s] of [[1, 604], [-1, 609.4]]) for (const u of [-2.1, -0.7, 0.7, 2.1]) { const p = K.spot(L, s + u, g * (e(s, g) + 0.42), CURB); bollard(k, p[0], p[1], p[2]); }
    K.post(k, L, 600.2, e(600, 1) + 0.6, 1, [down(1), walker()]); K.post(k, L, 613.2, -(e(613, -1) + 0.6), -1, [down(1), walker()]);
    // ---- its ramps up to the road: the path with its joints, a shoulder, grass down to either side. To the south it goes on over the land of the hill until it is lost among bushes and young firs
    const G = k.of('redmond'), HALF = 1.7, DS = THREE.DoubleSide, path = surfMat('concrete', { color: 0xd9d5cb, far: 0.6, wet: 0.55, side: DS, up: false }), turf = surfMat('grass', { color: 0xd8e2c0, far: 0.7, tint2: 0xe6d69c, up: false, side: DS }), smooth = (a, b, x) => { const t = clamp((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); };
    TRAIL.forEach((T, n) => {
      const P = W[n], cum = cumLen(P), whole = cum[cum.length - 1], all = Math.min(T.end || T.down, whole), N = Math.ceil(all), s0 = L.find(P[0][0], P[0][1], o).s, d0 = o.d, h0 = L.y(s0) + CURB, m = L.at(s0 + 1, d0, {}), al = [m.x - P[0][0], m.z - P[0][1]], land = (x, z) => T.end && HILL ? HILL.ground(x, z) : CURB, rows = [], J = new K.Tape();
      for (let i = 0; i <= N; i++) {
        const s = all * i / N, p = pointAt(P, cum, s), a = pointAt(P, cum, Math.max(0, s - 1.5)), c = pointAt(P, cum, Math.min(whole, s + 1.5)), l = Math.hypot(c[0] - a[0], c[1] - a[1]) || 1, r = [(c[1] - a[1]) / l, -(c[0] - a[0]) / l], q = r[0] * al[0] + r[1] * al[1], j = smooth(3.5, 0, s), u = [lerp(r[0], al[0] / q, j), lerp(r[1], al[1] / q, j)];      // u: across it; where it begins, along the edge of the road, and to the north, where it goes over into the old path, along the end of that
        if (!T.end) { const v = smooth(all - 3, all, s); u[0] = lerp(u[0], 1 / r[0], v); u[1] = lerp(u[1], 0, v); }
        const t = clamp(s / T.down, 0, 1); let y = lerp(h0, CURB, 0.4 * t + 0.6 * t * t * (3 - 2 * t)); if (T.end) { const g = land(p[0], p[1]) + 0.05, d = y - g; y = g + (d + Math.sqrt(d * d + 0.03)) / 2 - 0.3 * smooth(all - 4, all, s); } rows.push({ p, u, y, climb: i ? 0 : 1 / q });
      }
      const top = (r, e) => r.climb ? L.y(s0 + e * r.climb) + CURB : r.y, pt = (r, e, y) => [r.p[0] + r.u[0] * e, y, r.p[1] + r.u[1] * e];      // (its first row climbs with the road)
      addSlope(rows.map(r => [-HALF, 0, HALF].map(e => pt(r, e, top(r, e)))), path, 1 / 3.2, G);
      for (const g of [-1, 1]) addSlope(rows.map(r => { let w = 0.5; for (let i = 0; i < 4; i++) w = 0.5 + 3 * Math.max(0, r.y - land(r.p[0] + r.u[0] * g * (HALF + w), r.p[1] + r.u[1] * g * (HALF + w))); w += HALF; const f = pt(r, w * g, 0), y = top(r, HALF * g); return [[HALF, y - 0.012], [HALF + 0.45, y - 0.04], [lerp(HALF + 0.45, w, 0.33), 0.27], [lerp(HALF + 0.45, w, 0.7), 0.73], [w, 1]].map(([x, v], i) => pt(r, x * g, i < 2 ? v : lerp(y - 0.04, land(f[0], f[2]) - 0.08, v))); }), turf, 1 / 2.6, G);
      rows.forEach((r, i) => { if (i && i % 2 === 0 && i + 4 <= rows.length) J.seg(pt(r, -HALF, r.y + 0.006), pt(r, HALF, r.y + 0.006), 0.022); }); J.mesh(G, lineMat({ color: 0x57544d, roughness: 1 }), -1);
    });
    if (HILL) {
      const r = mulberry(4177), F = FLORA.by, out = [], add = (x, z, q, c, w, h) => out.push({ x, z, k: q, c, m: mtx(x, Math.max(CURB, HILL.ground(x, z)) - 0.05, z, r() * 6.283, w, h, w) });
      for (const [X, Z, R, n, firs] of [[-590.5, -84, 5, 16, 1], [-583.5, -83, 5, 16, 1], [-588.5, -74.5, 4, 10, 1], [-579.5, -73, 4, 10, 1], [-577.8, -31.5, 1.6, 5, 0]]) for (let i = 0; i < n; i++) {
        const a = r() * 6.283, d = R * Math.sqrt(r()), x = X - rr.ox + Math.cos(a) * d, z = Z - rr.oz + Math.sin(a) * d, q = r(), v = 0.8 + 0.45 * r(), pick = c => col(c[Math.floor(r() * c.length)]);
        if (firs && r() < 0.34) { const H = 2.4 + 3.6 * r(); add(x, z, FLORA.pick(1, x, z), pick(FLORA.GREEN[1]).clone().multiplyScalar(0.74 + 0.24 * r()), H * 1.05, H); } else if (q < 0.4) add(x, z, F.fern, pick([0x8aa05a, 0x7c9450, 0x94a862]), v, v); else if (q < 0.75) add(x, z, F.shrub, pick([0x5f7d46, 0x6b8a4e, 0x54723f]), v * 0.45, v * 0.7); else add(x, z, F.tuft, pick([0x6c6846, 0x59633c, 0x726c4c]), v * 0.85, v * 0.9);
      }
      FLORA.plant(out, k.sq, G);
    }
  });
  // Redmond: along 166th Ave the campus keeps its walk to itself behind tubs of concrete with a post between each two; on the other side there is a square with posts along it and a bus shelter (its trees and benches: 29_ends.js), and past that the railing of the road begins
  ROADSIDE.part('sr520', k => {
    const L = k.L, b = K.kit(k), conc = col(0xb4afa4), pale = col(0xc6c1b6), soil = col(0x3a3027); K.fence(k, K.along(L, 80.2, 96.3, s => -(L.el(s) + 0.1), { step: 2, up: CURB }));
    for (let s = 12; s < 94; s += 5.1) {
      const [x, y, z, h] = K.spot(L, s, 7.86, CURB); b.S.as('conc').rbox(x, y + 0.23, z, 0.70, 0.46, 2.2, h, conc, 0.02); for (const [d, u, w, l] of [[-0.315, 0, 0.07, 2.2], [0.315, 0, 0.07, 2.2], [0, 1.065, 0.70, 0.07], [0, -1.065, 0.70, 0.07]]) { const q = K.spot(L, s + u, 7.86 + d, CURB); b.S.rbox(q[0], q[1] + 0.485, q[2], w, 0.05, l, h, pale, 0.012); }
      b.S.as('matte').box(x, y + 0.465, z, 0.60, 0.02, 2.1, h, soil); const p = K.spot(L, s + 2.55, 7.86, CURB); if (s < 90) bollard(k, p[0], p[1], p[2]);
    }
    for (let s = 41; s < 80; s += 1.5) { const p = K.spot(L, s, -7.66, CURB); bollard(k, p[0], p[1], p[2]); }
    const tub = (x, z, w) => { b.S.as('conc').rbox(x, CURB + 0.25, z, w, 0.5, w, 0, conc, 0.02); for (const [u, v, a, c] of [[-w / 2 + 0.05, 0, 0.1, w], [w / 2 - 0.05, 0, 0.1, w], [0, -w / 2 + 0.05, w, 0.1], [0, w / 2 - 0.05, w, 0.1]]) b.S.rbox(x + u, CURB + 0.525, z + v, a, 0.05, c, 0, pale, 0.012); b.S.as('matte').box(x, CURB + 0.505, z, w - 0.14, 0.02, w - 0.14, 0, soil); }, q = near('sr520', 'redmond'); for (const z of [-328.5, -335.5, -342.5]) tub(437.4 - q.ox, z - q.oz, 1.7);
    // the shelter: u along the road, v away from it
    const at = (u, v, up) => { const p = K.spot(L, 65 + u, -8.7 - v, CURB); return [p[0], p[1] + up, p[2]]; }, h = K.spot(L, 65, 0)[3], st = col(0x3b4a52), B = (g, u, v, up, w, hh, d, c) => { const p = at(u, v, up); g.box(p[0], p[1], p[2], d, hh, w, h, c); }, white = col(0xf1f0ec);
    b.S.as('pmetal'); for (const u of [-1.9, 1.9]) for (const v of [0.05, 1.35]) B(b.S, u, v, 1.2, 0.07, 2.4, 0.07, st); B(b.S, 0, 0.7, 2.44, 4.5, 0.1, 1.9, st); B(b.S, 0, 1.35, 0.35, 3.8, 0.06, 0.05, st); b.V.as('glass'); b.V.quad(at(-1.86, 1.35, 0.4), at(1.86, 1.35, 0.4), at(1.86, 1.35, 2.2), at(-1.86, 1.35, 2.2), white); for (const u of [-1.9, 1.9]) b.V.quad(at(u, 0.1, 0.4), at(u, 1.3, 0.4), at(u, 1.3, 2.2), at(u, 0.1, 2.2), white);
    B(b.S.as('wood'), 0.3, 1.05, 0.50, 2.4, 0.06, 0.38, col(0xa77f55)); for (const u of [-0.7, 1.3]) B(b.S.as('pmetal'), u, 1.05, 0.25, 0.06, 0.46, 0.34, st); B(b.E.as('paint'), 0, 0.7, 2.37, 2.6, 0.04, 0.12, col(0xfff0d8)); K.post(k, L, 61.4, -8.4, -1, K.art.plate(['BUS', 'STOP'], { w: 0.46, h: 0.61, bg: '#1d6b4a', c: '#f6f6f1' }), { y: 2.2, turn: 0 });
  });
})();
