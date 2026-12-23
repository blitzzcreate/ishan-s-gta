// =====================================================================================
// Marks: what the game itself puts in the street. Things that show the way (rings on the ground, badges in the air, columns of light,
// the arrows along the road, the pin over where the player is going, the place a car is to be left in), and the small things there are to
// find or to rob: cash machines, hidden parcels, bags of money. Only how they look: where they are, and what they do, is up to those who ask for them.
// =====================================================================================
const MARKS = (() => {
  const lit = { transparent: true, depthWrite: false, toneMapped: false, fog: false }, plus = Object.assign({}, ADDED, lit), flat = Object.assign({ polygonOffset: true, polygonOffsetFactor: -6, polygonOffsetUnits: -6 }, lit), FONT = 'Overpass,system-ui,-apple-system,"Segoe UI",sans-serif';
  // A plain material whose color and opacity can be set as usual, with a fragment of its own: vars, then code that sets float k (how much of it is here) and may change vec3 c. Colors are given as they are written (#ff3d95), and turned into light here
  function mat(o, key, vert, head, code) {
    const m = new THREE.MeshBasicMaterial(o); m.onBeforeCompile = sh => {
      withGU(sh); sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\n' + head).replace('#include <begin_vertex>', '#include <begin_vertex>\n' + vert);
      sh.fragmentShader = sh.fragmentShader.replace('#include <common>', '#include <common>\nuniform float uTime;\n' + head).replace('vec4 diffuseColor = vec4( diffuse, opacity );', 'vec3 c = pow( diffuse, vec3( 2.2 ) ) * 0.72; float k = 1.0;\n' + code + '\n vec4 diffuseColor = vec4( c, clamp( opacity * k, 0.0, 1.0 ) );');
    }; m.customProgramCacheKey = () => 'mark ' + key; m.extensions = { derivatives: true }; return m;      // (fwidth has to be asked for where there is only WebGL 1)
  }

  // ---- a badge: a letter on a round shield with a point below it
  const texes = {}, shade = (hex, k) => { const c = new THREE.Color(hex); k > 0 ? c.lerp(new THREE.Color(1, 1, 1), k) : c.multiplyScalar(1 + k); return '#' + c.getHexString(); };
  function badge(text, bg) {
    const key = text + bg; if (texes[key]) return texes[key]; const c = mkCanvas(256, 256), g = c.getContext('2d'); g.lineJoin = 'round';
    const drop = r => { g.beginPath(); g.arc(128, 112, r, Math.PI * 0.80, Math.PI * 0.20); g.lineTo(128, 112 + r * 1.36); g.closePath(); };
    g.shadowColor = 'rgba(0,0,0,0.55)'; g.shadowBlur = 14; g.shadowOffsetY = 5; g.fillStyle = '#ffffff'; drop(98); g.fill(); g.shadowColor = 'transparent';
    const q = g.createLinearGradient(0, 24, 0, 214); q.addColorStop(0, shade(bg, 0.16)); q.addColorStop(0.55, bg); q.addColorStop(1, shade(bg, -0.32)); g.fillStyle = q; drop(85); g.fill();
    g.strokeStyle = 'rgba(0,0,0,0.20)'; g.lineWidth = 3; g.beginPath(); g.arc(128, 112, 71, 0, 6.283); g.stroke(); g.fillStyle = 'rgba(255,255,255,0.10)'; g.beginPath(); g.arc(128, 112, 71, 0, 6.283); g.fill();
    g.shadowColor = 'rgba(0,0,0,0.45)'; g.shadowBlur = 5; g.shadowOffsetY = 3; g.fillStyle = '#ffffff'; g.font = '900 ' + (text.length > 1 ? 84 : 118) + 'px ' + FONT; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(text, 128, 119);
    return texes[key] = texFrom(c, { aniso: 4 });
  }
  const sprite = (map, size) => { const s = new THREE.Sprite(new THREE.SpriteMaterial(Object.assign({ map, color: new THREE.Color(0.74, 0.74, 0.74) }, lit))); s.scale.set(size, size, 1); s.renderOrder = 6; return s; };
  // a point over somebody's head, or over a car
  function pointer(hex, edge) {
    const c = mkCanvas(128, 128), g = c.getContext('2d'); g.lineJoin = 'round'; const P = () => { g.beginPath(); g.moveTo(64, 112); g.lineTo(20, 34); g.quadraticCurveTo(64, 56, 108, 34); g.closePath(); };
    g.shadowColor = 'rgba(0,0,0,0.5)'; g.shadowBlur = 8; g.shadowOffsetY = 3; g.strokeStyle = edge; g.lineWidth = 15; P(); g.stroke(); g.shadowColor = 'transparent'; const q = g.createLinearGradient(0, 30, 0, 112); q.addColorStop(0, shade(hex, 0.25)); q.addColorStop(1, shade(hex, -0.12)); g.fillStyle = q; P(); g.fill(); g.strokeStyle = 'rgba(255,255,255,0.35)'; g.lineWidth = 3; P(); g.stroke(); return texFrom(c, { aniso: 4 });
  }

  // ---- a ring on the ground, r from its middle: a line, dashes that go round it, and light that runs out to it from the middle.
  // low(x, z): how high the ground is, so far from its middle (a ring at a curb lies on the road and on the sidewalk)
  function ring(r, hex, low) {
    const g = new THREE.RingGeometry(0.02, r + 0.5, 56, low ? Math.ceil(r / 0.3) : 1).rotateX(-Math.PI / 2), q = g.attributes.position; g.setAttribute('aR', new THREE.Float32BufferAttribute(new Float32Array(q.count).fill(r), 1));
    if (low) for (let i = 0; i < q.count; i++) { let y = -9; for (const [a, b] of [[0, 0], [0.3, 0], [-0.3, 0], [0, 0.3], [0, -0.3]]) y = Math.max(y, low(q.getX(i) + a, q.getZ(i) + b)); q.setY(i, y); }
    const m = new THREE.Mesh(g, mat(Object.assign({ color: hex, opacity: 0.8, side: THREE.DoubleSide }, flat), 'ring', 'vMQ = vec3( position.xz, aR );', 'varying vec3 vMQ;', `
 float d = length( vMQ.xy ), R = vMQ.z, a = atan( vMQ.y, vMQ.x ) / 6.2831853, w = fwidth( d ) * 0.7 + 0.004, n = floor( R * 7.0 + 0.5 ), u = fract( a * n + uTime * 0.4 ), p = fract( uTime * 0.42 );
 float line = smoothstep( 0.085 + w, 0.085 - w, abs( d - R + 0.10 ) ), dash = smoothstep( 0.045 + w, 0.045 - w, abs( d - R - 0.24 ) ) * smoothstep( 0.02, 0.10, u ) * smoothstep( 0.64, 0.56, u ), in0 = step( d, R );
 k = max( max( line, dash * 0.85 ), in0 * ( 0.10 + 0.34 * pow( d / R, 4.0 ) + 0.40 * ( 1.0 - p ) * exp( - pow( ( d - R * ( 0.1 + 0.9 * p ) ) * 4.0, 2.0 ) ) ) ); c *= 1.0 + 0.35 * line;`));
    const f = m.material.onBeforeCompile; m.material.onBeforeCompile = sh => { f(sh); sh.vertexShader = 'attribute float aR;\n' + sh.vertexShader; }; m.renderOrder = 3; return m;
  }
  // ---- a column of light, h high and r wide to its middle: bright at its foot, gone at its top, soft at its sides. mid: its middle is where it is put, not its foot; even: as bright all the way up
  function column(r, h, hex, o = {}) {
    const g = new THREE.CylinderGeometry(r, r, h, 28, 1, true); if (!o.mid) g.translate(0, h / 2, 0);
    const m = new THREE.Mesh(g, mat(Object.assign({ color: hex, opacity: o.a || 0.6, side: THREE.DoubleSide }, plus), o.even ? 'beam' : 'column', 'vMN = normalMatrix * normal; vMV = ( modelViewMatrix * vec4( position, 1.0 ) ).xyz; vMY = uv.y;', 'varying vec3 vMN, vMV; varying float vMY;', `
 float e = abs( dot( normalize( vMN ), normalize( vMV ) ) ); k = pow( e, 5.0 )${o.even ? '' : ' * pow( 1.0 - vMY, 1.7 ) * smoothstep( 0.0, 0.03, vMY ) * ( 0.85 + 0.15 * sin( vMY * 70.0 - uTime * 5.0 ) )'}; c *= 1.6;`)); m.renderOrder = 4; return m;
  }

  // ---- the pin over where the player is going: a drop of glossy paint with a white eye on either side, on a thread of light (beam: one high, scaled by whoever moves it)
  function pin(hex) {
    const G = new THREE.Group(), B = new PB(), W = new PB(), pink = C(hex), white = col(0xffffff); B.turn(0, 0, 0, [[0, 0], [0.09, 0.13], [0.24, 0.45], [0.45, 0.86], [0.65, 1.25], [0.77, 1.58], [0.80, 1.86], [0.765, 2.14], [0.65, 2.40], [0.45, 2.59], [0.22, 2.69], [0, 2.72]], pink, 36);
    for (const s of [-1, 1]) { const q = new PB(); q.turn(0, 0, 0, [[0.40, 0], [0.37, 0.05], [0.30, 0.075], [0, 0.085]], white, 28); W.join(q, mtx(0, 1.86, s * 0.655, 0, 1, 1, 1, s * Math.PI / 2)); }
    const a = new THREE.Mesh(B.geom(), std({ vertexColors: true, roughness: 0.16, envMapIntensity: 1.2 })), b = new THREE.Mesh(W.geom(), new THREE.MeshBasicMaterial({ color: new THREE.Color(0.8, 0.8, 0.8), toneMapped: false })); a.material.emissive.copy(pink).multiplyScalar(0.42); G.add(a); G.add(b);
    const beam = column(0.10, 1, '#' + new THREE.Color(hex).getHexString(), { mid: true, even: true, a: 0.75 }); G.add(beam); G.beam = beam; return G;
  }
  // ---- an arrow painted in light on the road
  const arrow = (() => {
    const c = mkCanvas(256, 256), g = c.getContext('2d'); g.lineJoin = 'round'; const P = (k, y = 0) => { g.beginPath(); g.moveTo(128, 30 + y); g.lineTo(226, 128 + y); g.lineTo(226, 128 + k + y); g.lineTo(128, 30 + k + y); g.lineTo(30, 128 + k + y); g.lineTo(30, 128 + y); g.closePath(); };
    g.save(); g.shadowColor = 'rgba(190,190,190,0.9)'; g.shadowBlur = 22; g.fillStyle = '#bdbdbd'; P(72); g.fill(); g.restore(); const q = g.createLinearGradient(0, 30, 0, 200); q.addColorStop(0, '#ffffff'); q.addColorStop(1, '#a9a9a9'); g.fillStyle = q; P(72); g.fill(); g.strokeStyle = '#ffffff'; g.lineWidth = 5; P(72); g.stroke();
    return texFrom(c, { aniso: 8 });
  })();
  // ---- the place a car is to be left in, w by l: corners, a dashed edge, and stripes that move slowly across it
  function bay(w, l, hex) {
    const g = new THREE.PlaneGeometry(w + 0.3, l + 0.3).rotateX(-Math.PI / 2), m = new THREE.Mesh(g, mat(Object.assign({ color: hex, opacity: 0.9 }, flat), 'bay ' + w + ' ' + l, 'vMQ = vec3( position.xz, 0.0 );', 'varying vec3 vMQ;', `
 vec2 h = vec2( ${(w / 2).toFixed(3)}, ${(l / 2).toFixed(3)} ), q = abs( vMQ.xy ), e = h - q; float d = min( e.x, e.y ), t = fwidth( d ) * 0.7 + 0.003, along = e.x < e.y ? vMQ.y : vMQ.x, corner = step( h.x - 0.55, q.x ) * step( h.y - 0.55, q.y );
 float edge = smoothstep( 0.055 + t, 0.055 - t, abs( d - 0.055 ) ) * max( corner, smoothstep( 0.46, 0.40, abs( fract( along / 0.62 + 0.5 ) - 0.5 ) * 2.0 ) ), s = fract( ( vMQ.x + vMQ.y ) / 0.9 - uTime * 0.25 ), st = smoothstep( 0.0, 0.06, s ) * smoothstep( 0.5, 0.44, s ) * step( 0.0, d );
 k = max( edge, st * 0.22 + 0.10 * step( 0.0, d ) ); c = mix( c, vec3( 0.62 ), edge * ( 1.0 - corner ) * 0.85 );`)); m.renderOrder = 3; return m;
  }
  const halo = (() => { let m = null; const ms = {}; return (hex, size, a) => { if (!m) { const c = mkCanvas(64, 64), g = c.getContext('2d'), q = g.createRadialGradient(32, 32, 0, 32, 32, 32); q.addColorStop(0, '#ffffff'); q.addColorStop(0.25, '#8a8a8a'); q.addColorStop(0.6, '#262626'); q.addColorStop(1, '#000000'); g.fillStyle = q; g.fillRect(0, 0, 64, 64); m = texFrom(c); } const s = new THREE.Sprite(ms[hex] || (ms[hex] = new THREE.SpriteMaterial(Object.assign({ map: m, color: C(hex).multiplyScalar(a) }, plus)))); s.scale.set(size, size, 1); s.renderOrder = 5; return s; }; })();

  // ---- a cash machine: its case (one for all of them), and what is written and lit on it: working, or out of order
  let bank = null; function cash() {
    if (!bank) {
      const B = new PB('gloss'), green = col(0x0f5a3c), dark = col(0x1b1f24), pale = col(0xd9dde0), steel = col(0x9aa1a7), black = col(0x08090a);
      B.as('conc').rbox(0, 0.05, 0, 0.80, 0.10, 0.58, 0, col(0x8b8a86), 0.02); B.as('gloss', 0.3); B.rbox(0, 0.47, -0.02, 0.70, 0.76, 0.46, 0, dark, 0.03); B.rbox(0, 1.28, -0.10, 0.70, 0.90, 0.30, 0, pale, 0.03); for (const s of [-1, 1]) { B.rbox(s * 0.345, 0.92, 0.0, 0.045, 1.66, 0.50, 0, green, 0.018); } B.rbox(0, 1.76, 0.02, 0.76, 0.24, 0.54, 0, green, 0.035);
      B.as('pmetal', 0.35); B.rbox(0, 0.935, 0.12, 0.64, 0.05, 0.30, 0, steel, 0.012, 0.30); B.as('gloss', 0.12); B.rbox(0, 1.31, 0.052, 0.50, 0.40, 0.03, 0, black, 0.012); B.as('pmetal', 0.4); for (let r = 0; r < 4; r++) for (let c = 0; c < 3; c++) B.rbox(0.13 - c * 0.052, 0.978 - r * 0.0145, 0.045 + r * 0.048, 0.040, 0.014, 0.034, 0, r === 3 && c === 2 ? col(0x2f9a4c) : r === 3 && c === 0 ? col(0xb63a30) : steel, 0.004, 0.30);
      B.as('gloss', 0.2); B.rbox(-0.19, 0.965, 0.10, 0.13, 0.035, 0.05, 0, black, 0.006, 0.30); B.rbox(0, 0.70, 0.215, 0.44, 0.075, 0.03, 0, black, 0.01); B.as('chrome'); B.rbox(0, 0.735, 0.232, 0.46, 0.012, 0.02, 0, steel, 0.004); B.rbox(0, 0.665, 0.232, 0.46, 0.012, 0.02, 0, steel, 0.004); B.as('gloss', 0.1); B.sph(0.24, 1.585, 0.060, 0.022, black); B.as('paint'); B.rbox(0, 0.40, 0.212, 0.50, 0.30, 0.012, 0, green, 0.006);
      const Q = new QB(), n = [0, 0, 1], face = (x0, y0, x1, y1, z, uv) => Q.quad([x1, y0, z], [x0, y0, z], [x0, y1, z], [x1, y1, z], uv, n); face(-0.33, 1.665, 0.33, 1.855, 0.2925, [0, 0.75, 1, 1]); face(-0.225, 1.14, 0.225, 1.48, 0.0685, [0, 0.25, 0.75, 0.75]); face(-0.22, 0.29, 0.22, 0.51, 0.2190, [0, 0, 0.75, 0.25]);
      const sheet = on => { const c = mkCanvas(256, 256), g = c.getContext('2d'), t = (s, x, y, px, f, w = 800) => { g.fillStyle = f; g.font = w + ' ' + px + 'px ' + FONT; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(s, x, y); }; g.fillStyle = '#062417'; g.fillRect(0, 0, 256, 256); t('ATM', 128, 35, 52, on ? '#ffffff' : '#51605a', 900);
        if (on) { const q = g.createLinearGradient(0, 64, 0, 192); q.addColorStop(0, '#0d5fae'); q.addColorStop(1, '#0a2f63'); g.fillStyle = q; g.fillRect(0, 64, 192, 128); g.fillStyle = '#17b26a'; g.fillRect(0, 64, 192, 22); t('EASTSIDE BANK', 96, 76, 14, '#ffffff'); t('Welcome', 96, 116, 25, '#ffffff'); t('Please insert your card', 96, 141, 12.5, '#cfe4ff', 600); g.fillStyle = 'rgba(255,255,255,0.18)'; for (const x of [12, 100]) g.fillRect(x, 160, 80, 20); t('Cash', 52, 171, 12, '#ffffff'); t('Balance', 140, 171, 12, '#ffffff'); }
        else { g.fillStyle = '#050608'; g.fillRect(0, 64, 192, 128); t('OUT OF ORDER', 96, 120, 19, '#e0452f'); t('Sorry. Try another machine', 96, 146, 11.5, '#6b7178', 600); }
        g.fillStyle = '#0f5a3c'; g.fillRect(0, 192, 192, 64); t('CASH', 96, 216, 26, '#e9f5ee', 900); t('24 hours a day', 96, 240, 12.5, '#a7d3bd', 600); return new THREE.MeshBasicMaterial({ map: texFrom(c, { aniso: 4 }), toneMapped: false, color: new THREE.Color(1, 1, 1).multiplyScalar(on ? 0.62 : 0.4) }); };
      bank = { box: B.geom(), mat: solidMat(), face: Q.geom(), on: sheet(true), off: sheet(false) };
    }
    const g = new THREE.Group(), b = new THREE.Mesh(bank.box, bank.mat), s = new THREE.Mesh(bank.face, bank.on); b.castShadow = b.receiveShadow = true; g.add(b); g.add(s); return { g, scr: s };
  }
  // ---- a hidden parcel: brown paper and string, with a light over it so that it can be found
  let wrap = null; function parcel() {
    if (!wrap) { const B = new PB('cloth'), kraft = col(0xa57f52), twine = col(0xe6d9b8), H = [0.29, 0.205, 0.205]; B.rbox(0, 0, 0, 0.56, 0.40, 0.40, 0, kraft, 0.022); B.as('paint', 0.5); B.rbox(0.10, 0.204, 0.06, 0.20, 0.004, 0.13, 0.12, col(0xf4f1e6), 0.001); B.as('cloth'); const w = 0.0085;
      const loop = P => B.pipe(P.concat([P[0]]), w, twine, 6); loop([[-0.06, H[1], H[2]], [-0.06, -H[1], H[2]], [-0.06, -H[1], -H[2]], [-0.06, H[1], -H[2]]]); loop([[H[0], H[1], -0.03], [H[0], -H[1], -0.03], [-H[0], -H[1], -0.03], [-H[0], H[1], -0.03]]); B.sph(-0.06, H[1] + 0.012, -0.03, 0.024, twine, 0.7);
      for (const s of [-1, 1]) { B.pipe([[-0.06, H[1] + 0.012, -0.03], [-0.06 + s * 0.06, H[1] + 0.055, -0.03 + 0.03 * s], [-0.06 + s * 0.125, H[1] + 0.045, -0.03 + 0.055 * s], [-0.06 + s * 0.11, H[1] + 0.012, -0.03 + 0.05 * s], [-0.06, H[1] + 0.012, -0.03]], w * 0.9, twine, 6); B.pipe([[-0.06, H[1] + 0.012, -0.03], [-0.06 + s * 0.05, H[1] + 0.006, -0.10 * s], [-0.06 + s * 0.07, H[1] + 0.004, -0.15 * s]], w * 0.9, twine, 6); } wrap = { g: B.geom(), m: solidMat() }; }
    const m = new THREE.Mesh(wrap.g, wrap.m); m.castShadow = m.receiveShadow = true; const h = halo(0xffb62e, 1.9, 0.34); m.add(h); return m;
  }
  // ---- a bag of money, tied at the neck
  let sack = null; function bag() {
    if (!sack) { const B = new PB('cloth'), jute = col(0xb9a37a), green = col(0x1f7a45); { // (it sits heavy, and is gathered in folds where it is tied)
        const n = 30, R = [[-0.185, 0.02, 0.02, 0], [-0.19, 0.13, 0.11, 0], [-0.180, 0.205, 0.165, 0.004], [-0.14, 0.248, 0.200, 0.008], [-0.07, 0.258, 0.206, 0.012], [0.0, 0.232, 0.186, 0.022], [0.06, 0.184, 0.148, 0.045], [0.11, 0.130, 0.106, 0.085], [0.15, 0.082, 0.070, 0.13], [0.172, 0.064, 0.055, 0.15], [0.195, 0.074, 0.062, 0.16], [0.23, 0.112, 0.088, 0.15], [0.27, 0.148, 0.112, 0.13], [0.266, 0.132, 0.098, 0.13], [0.22, 0.07, 0.055, 0.10], [0.20, 0.01, 0.01, 0]].map(([y, a, b, f], k) => { const L = []; for (let j = 0; j < n; j++) { const t = j / n * 6.2831853, w = 1 + f * Math.sin(t * 9 + 0.7 * Math.sin(t * 2)) + (k > 2 && k < 7 ? 0.02 * Math.sin(t * 3 + y * 20) : 0); L.push([Math.sin(t) * a * w + Math.max(0, y) * 0.12, y + (k > 10 && k < 14 ? 0.012 * Math.sin(t * 4 + 1) : 0), Math.cos(t) * b * w]); } return L; });
        B.sheet(R.slice(0, 13), jute, i => [0, i < 1 ? 0 : R[i][0][1] - 0.02, 0], true); B.sheet(R.slice(12), col(0x4a3f2c), i => [0, 0.6, 0], true); } { const P = []; for (let i = 0; i <= 14; i++) { const a = i / 14 * 6.2831853; P.push([0.02 + Math.cos(a) * 0.072, 0.172, Math.sin(a) * 0.061]); } B.pipe(P, 0.011, green, 6); }
      B.as('paint', 0.6); for (const s of [-1, 1]) { const y0 = -0.075, z = q => s * (0.205 * Math.sqrt(Math.max(0, 1 - Math.pow(q[0] / 0.262, 2))) + 0.004) * (1 - Math.max(0, q[1] + 0.05) * 0.9), P = [[0.062, 0.052], [0.03, 0.078], [-0.03, 0.078], [-0.062, 0.050], [-0.05, 0.018], [0, 0], [0.05, -0.018], [0.062, -0.050], [0.03, -0.078], [-0.03, -0.078], [-0.062, -0.052]].map(q => [- q[0] * s, q[1] + y0]); B.pipe(P.map(q => [q[0], q[1], z(q)]), 0.0125, green, 6); B.pipe([[0, y0 + 0.108], [0, y0], [0, y0 - 0.108]].map(q => [q[0], q[1], z(q) + s * 0.002]), 0.0105, green, 6); }
      sack = { g: B.geom(), m: solidMat() }; }
    const m = new THREE.Mesh(sack.g, sack.m); m.castShadow = m.receiveShadow = true; m.add(halo(0x3dff8f, 1.5, 0.22)); return m;
  }
  return { badge, sprite, pointer, ring, column, pin, arrow, bay, halo, cash, screens: () => (bank || cash(), bank), parcel, bag };
})();
