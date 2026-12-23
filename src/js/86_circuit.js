// =====================================================================================
// What the circuit is made of. 86_race.js has the race and works out the line of the track (T). From that line this file builds the
// road and all that follows it round the lap: the racing line worn into it, kerbs and walls with light in them, the box girder it
// rides on, its piers, arches and rings of light, the start gantry, boards and fences; and the map of colored light that falls on
// whatever drives through it (12_render.js reads it the way it reads a town's street lamps). The stand and the pits are in
// 86_circuit_stand.js, the islands and the city across the water in 86_circuit_land.js.
//   circuitKit({...}) -> K      what the three files share: ways to place things, the batches things go into, K.done() to finish
// =====================================================================================
const NEON = { pink: new THREE.Color(1.0, 0.055, 0.37), cyan: new THREE.Color(0.025, 0.66, 1.0), ice: new THREE.Color(0.74, 0.90, 1.0), warm: new THREE.Color(1.0, 0.80, 0.56), red: new THREE.Color(1.0, 0.05, 0.03), white: new THREE.Color(1, 1, 1), green: new THREE.Color(0.10, 1.0, 0.36), amber: new THREE.Color(1.0, 0.50, 0.08) };
const neon = (name, k = 1) => NEON[name].clone().multiplyScalar(k);

function circuitKit(o) {
  const { root, T, at, HW, SH, DK, RSQ } = o, { N, L, ds, X, Z, H, RX, RZ, Y, G, B, ZONE, LAND, K: CV } = T, tmp = { x: 0, y: 0, z: 0, h: 0, g: 0, b: 0 }, DS = THREE.DoubleSide;
  const wrap = i => ((i % N) + N) % N, p3 = (i, d, y = 0) => { i = wrap(i); return [X[i] + RX[i] * d, Y[i] + B[i] * d + y, Z[i] + RZ[i] * d]; };      // sample i of the line, d meters to the right of it, y above the road
  const P3 = (s, d, y = 0) => { at(s, d, tmp); return [tmp.x, tmp.y + y, tmp.z]; }, FRM = Array.from({ length: N }, (_, i) => { const f = V3.unit([Math.sin(H[i]), G[i], Math.cos(H[i])]), r = V3.unit([RX[i], B[i], RZ[i]]); return { f, r, u: V3.unit(V3.cross(f, r)) }; });
  // the samples between i0 and i1 that are needed to follow the line closely: few on the straights, all of them where it bends
  const steps = (i0, i1) => { const a = [i0]; for (let i = i0; i < i1;) { let m = 1; for (let k = 2; k <= 4 && i + k <= i1; k++) { let ok = true; for (let q = i; q < i + k && ok; q++) { const u = wrap(q), v = wrap(q + 1); if (Math.abs(CV[u]) * k * k * ds * ds > 0.16 || ZONE[u] !== ZONE[v] || LAND[u] !== LAND[v]) ok = false; } if (!ok) break; m = k; } a.push(i += m); } return a; };
  const runs = test => { const a = []; for (let i = 0; i < N;) { if (!test(i)) { i++; continue; } let j = i; while (j < N && test(j)) j++; a.push([i, Math.min(j, N)]); i = j; } return a; };
  // S: solid things; D: small ones, whose shadow nobody would miss; V: things to see through; E: light; WR: wires. LG: boards that are printed; all in one mesh to a square of the map
  const S = new PB('paint'), D = new PB('paint'), V = new PB('mesh'), E = new PB('paint'), WR = new PB('wire'), LG = new QB(), IX = steps(0, N);
  const mode = m => E.as('paint', m / 255);      // how a light behaves: 0 steady, 1 a pulse running along the track (E.ax: how far along), 2 blinking, 3 a show of its own (86_circuit_land.js)
  // a shape drawn along the track. P: its outline across the road, [[meters right, meters up], ...], the side that shows on the left as one goes along it; c: its color, or (part, sample) -> color; o.sd: -1: on the other side of the road
  function sweep(b, ix, P, c, q = {}) {
    const n = P.length, sd = q.sd || 1, nv = P.map((p, k) => { const a = P[Math.max(0, k - 1)], e = P[Math.min(n - 1, k + 1)], x = (e[0] - a[0]) * sd, y = e[1] - a[1], l = Math.hypot(x, y) || 1; return sd > 0 ? [-y / l, x / l] : [y / l, -x / l]; }); let last = null;
    for (const i of ix) {
      const F = FRM[wrap(i)], row = P.map((p, k) => [p3(i, p[0] * sd, p[1]), V3.unit([0, 1, 2].map(e => F.r[e] * nv[k][0] + F.u[e] * nv[k][1]))]);
      if (last) for (let k = 0; k + 1 < n; k++) { const w = typeof c === 'function' ? c(k, i) : c; if (!w) continue; if (q.ph) b.ax = Math.round(i * ds * q.ph) & 255; b.turned(last[k], last[k + 1], row[k + 1], w); b.turned(last[k], row[k + 1], row[k], w); }
      last = row;
    } b.ax = 0;
  }
  // a hoop over the road at s: path [[across, up, the way out: across, up], ...], sec: its cross section [[along the road, outward], ...]
  const hoop = (b, s, path, sec, c, loop = true) => b.sheet(path.map(q => sec.map(([a, e]) => P3(s + a, q[0] + q[2] * e, q[1] + q[3] * e))), c, i => P3(s, path[i][0], path[i][1]), loop);
  const bow = (R, y0, up, n, pow) => { const P = []; for (let k = 0; k <= n; k++) { const a = Math.PI * k / n; P.push([-R * Math.cos(a), y0 + up * Math.pow(Math.max(0, Math.sin(a)), pow)]); } return P.map((p, k) => { const a = P[Math.max(0, k - 1)], e = P[Math.min(n, k + 1)], x = e[0] - a[0], y = e[1] - a[1], l = Math.hypot(x, y) || 1; return [p[0], p[1], -y / l, x / l]; }); };
  // a printed board facing the compass heading h (degrees), its lower edge at y, on a thin case
  const board = (x, y, z, h, w, hh, uv, c = 0x1b1e24, push = 0.045) => { const f = fwd(h); LG.sign(x, y, z, h, w, hh, uv, push + 0.012); S.as('pmetal', 0.4).box(x, y + hh / 2, z, w + 0.12, hh + 0.12, push * 2, h * D2R, col(c)); };

  // ---- the light that falls on the road, seen from above; and how high the road is there (in the alpha)
  const lit = [], MH = 24, bx = [-372, -276, 372, 268], mw = bx[2] - bx[0], mh = bx[3] - bx[1], px = 1.6, type = HDR_OK ? THREE.HalfFloatType : THREE.UnsignedByteType, LS = HDR_OK ? 1 : 0.35;
  const rt = new THREE.WebGLRenderTarget(Math.ceil(mw * px), Math.ceil(mh * px), { type, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter, generateMipmaps: false, depthBuffer: false, stencilBuffer: false });
  const glow = {
    // light from a line along the road, d meters right of its middle and y above it, reaching `far` meters toward the middle
    line(i0, i1, d, y, c, k, far = 9) { let l = null; const sd = Math.sign(d); for (const i of steps(i0, i1)) { const a = p3(i, d), b = p3(i, d - sd * far); if (l) lit.push({ P: [l[0], l[1], b, a], uv: [[0, y], [far, y], [far, y], [0, y]], c, k, kind: 1, far }); l = [a, b]; } },
    bar(s, half, c, k, w = SH) { const a = P3(s - half, -w), b = P3(s - half, w), e = P3(s + half, w), f = P3(s + half, -w); lit.push({ P: [a, b, e, f], uv: [[-1, -1], [-1, 1], [1, 1], [1, -1]], c, k, kind: 2 }); },      // from something that crosses over it
    spot(x, z, rx, rz, h, c, k) { const f = fwd(h), r = rightOf(h), q = (s, t) => [x + f[0] * s * rz + r[0] * t * rx, 0, z + f[1] * s * rz + r[1] * t * rx]; lit.push({ P: [q(-1, -1), q(-1, 1), q(1, 1), q(1, -1)], uv: [[-1, -1], [-1, 1], [1, 1], [1, -1]], c, k, kind: 0 }); }      // from a lamp
  };
  function bake() {
    const nx = p => (-p[0] + bx[2]) / mw * 2 - 1, nz = p => (p[2] - bx[1]) / mh * 2 - 1, cam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1), VS = 'attribute vec4 tone; varying vec4 vT; varying vec2 vQ; void main() { vT = tone; vQ = uv; gl_Position = vec4( position.xy, 0.0, 1.0 ); }';
    const pass = (P, U, C4, frag, blend, clear) => {
      const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(U, 2)); g.setAttribute('tone', new THREE.Float32BufferAttribute(C4, 4));
      const m = new THREE.ShaderMaterial(Object.assign({ depthTest: false, depthWrite: false, side: DS, toneMapped: false, vertexShader: VS, fragmentShader: 'varying vec4 vT; varying vec2 vQ;\n' + frag }, blend)), s = new THREE.Scene(), e = new THREE.Mesh(g, m); e.frustumCulled = false; s.add(e);
      const r0 = renderer.getRenderTarget(), au = renderer.shadowMap.autoUpdate, ac = renderer.autoClear, cc = new THREE.Color(), ca = renderer.getClearAlpha(); renderer.getClearColor(cc); renderer.setClearColor(0x000000, 0); renderer.shadowMap.autoUpdate = false; renderer.autoClear = clear; renderer.setRenderTarget(rt); renderer.render(s, cam); renderer.setRenderTarget(r0); renderer.autoClear = ac; renderer.shadowMap.autoUpdate = au; renderer.setClearColor(cc, ca); g.dispose(); m.dispose();
    };
    const six = (P, U, C4, q, uv, t) => { for (const j of [0, 1, 2, 0, 2, 3]) { P.push(nx(q[j]), nz(q[j]), 0); U.push(uv[j][0], uv[j][1]); C4.push(...(Array.isArray(t[0]) ? t[j] : t)); } };
    { const P = [], U = [], C4 = [], w = DK + 5; let l = null; for (const i of IX) { const a = p3(i, -w), b = p3(i, w), k = [Y[wrap(i)] / MH]; if (l) six(P, U, C4, [l[0], l[1], b, a], [[0, 0], [0, 0], [0, 0], [0, 0]], [[0, 0, 0, l[2]], [0, 0, 0, l[2]], [0, 0, 0, k[0]], [0, 0, 0, k[0]]]); l = [a, b, k[0]]; } pass(P, U, C4, 'void main() { gl_FragColor = vec4( 0.0, 0.0, 0.0, vT.a ); }', { blending: THREE.NoBlending }, true); }
    { const P = [], U = [], C4 = []; for (const q of lit) six(P, U, C4, q.P, q.uv, [q.c.r * q.k * LS, q.c.g * q.k * LS, q.c.b * q.k * LS, q.kind]);
      pass(P, U, C4, `void main() { float k; if ( vT.a < 0.5 ) { float r = length( vQ ); k = pow( 1.0 + r * r * 7.0, -1.5 ) * smoothstep( 1.0, 0.72, r ); }
 else if ( vT.a < 1.5 ) k = vQ.y / ( vQ.y * vQ.y + vQ.x * vQ.x ) * smoothstep( 9.0, 4.0, vQ.x );
 else k = pow( 1.0 + vQ.x * vQ.x * 8.0, -1.5 ) * smoothstep( 1.0, 0.7, abs( vQ.x ) ) * smoothstep( 1.0, 0.86, abs( vQ.y ) );
 gl_FragColor = vec4( vT.rgb * k, 0.0 ); }`, ADDED1, false); }
    lit.length = 0;
  }
  const useLight = () => { GU.uTownMap.value = rt.texture; GU.uTownBox.value.set(-bx[2], bx[1], 1 / mw, 1 / mh); GU.uLampK.value.set((TOD.town[0] || 0) * 0.85 / LS, 0, MH, 0); };

  // ---- what lights itself: the same brightness at every exposure, some of it running, blinking or changing
  const show = { value: 0 }, glowMat = new THREE.MeshBasicMaterial({ vertexColors: true, toneMapped: false, side: DS });
  glowMat.onBeforeCompile = sh => {
    withGU(sh); sh.uniforms.uShow = show; sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nattribute vec4 mt; varying vec4 vMt; varying vec3 vOP;').replace('#include <begin_vertex>', '#include <begin_vertex>\n vMt = mt; vOP = position;');
    sh.fragmentShader = sh.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec4 vMt; varying vec3 vOP; uniform float uTime;').replace('#include <color_fragment>', `#include <color_fragment>
{ float md = floor( vMt.y + 0.5 ), ph = vMt.w / 256.0;
 if ( md > 0.5 && md < 1.5 ) { float w = fract( ph * 4.0 - uTime * 0.55 ); diffuseColor.rgb *= 0.62 + 0.75 * pow( w, 5.0 ) + 0.35 * smoothstep( 0.10, 0.0, w ); }
 else if ( md > 1.5 && md < 2.5 ) diffuseColor.rgb *= 0.15 + 1.3 * smoothstep( 0.72, 0.80, sin( uTime * 2.4 + ph * 6.2832 ) );
 else if ( md > 2.5 ) { float w = uTime * 0.16 + ph; vec3 c = 0.55 + 0.45 * cos( 6.2832 * ( w + vec3( 0.0, 0.38, 0.62 ) ) ); diffuseColor.rgb *= mix( vec3( 1.0, 0.12, 0.45 ), vec3( 0.10, 0.75, 1.0 ), smoothstep( 0.30, 0.70, 0.5 + 0.5 * sin( w * 6.2832 ) ) ) * ( 0.7 + 0.5 * c.x ); } }`);
  };
  glowMat.customProgramCacheKey = () => 'circuitglow';
  const solid = solidMat(), see = solidMat({ see: true }), sqo = { sq: RSQ, parent: root }, signMat = std({ map: o.sheet.tex, alphaTest: 0.5, roughness: 0.42, side: DS, emissiveMap: o.sheet.tex, emissive: 0xffffff, emissiveIntensity: 0.5 });
  const K = Object.assign({}, o, { tmp, wrap, p3, P3, FRM, steps, runs, S, D, V, E, WR, LG, IX, mode, sweep, hoop, bow, board, glow, glowMat, solid, see, signMat, DS, nights: [t => { signMat.emissiveIntensity = t.night >= 1 ? 0.50 : t.night > 0 ? 0.55 : 0.30; glowMat.color.setScalar(t.night >= 1 ? 1.35 : t.night > 0 ? 1.15 : 0.9); }], ticks: [], shrubs: [], flags: [], useLight,
    done() { S.mesh(solid, Object.assign({ cell: 90 }, sqo)); D.mesh(solid, Object.assign({ cell: 120, cast: false, far: 260 }, sqo)); V.mesh(see, Object.assign({ cell: 150, cast: false, far: 420, order: 2 }, sqo)); WR.mesh(wireMat(), Object.assign({ cell: 260, cast: false, order: 1 }, sqo)); E.mesh(glowMat, Object.assign({ cell: 260, cast: false, receive: false }, sqo)); LG.mesh(signMat, Object.assign({ cell: 260, cast: false }, sqo)); if (K.flags.length) flagMesh(K.flags, root); bake(); } });
  return K;
}

// ----------------------------------------------------------------------------- everything printed: the banner, boards, corner arrows, braking distances, the numbers on the rivals' roofs, the big screen
function circuitSheet(DRIVERS) {
  const c = mkCanvas(2048, 2048), g = c.getContext('2d'), F = (px, w = 900) => `${w} ${px}px Overpass, "Helvetica Neue", Arial, sans-serif`, R = (x, y, w, h, q) => { g.fillStyle = q; g.fillRect(x, y, w, h); }, grad = (x, y, w, h, a, side) => { const q = side ? g.createLinearGradient(x, 0, x + w, 0) : g.createLinearGradient(0, y, 0, y + h); a.forEach(([t, k]) => q.addColorStop(t, k)); g.fillStyle = q; g.fillRect(x, y, w, h); };
  const text = (t, x, y, px, q, max, w) => { g.font = F(px, w); g.fillStyle = q; g.fillText(t, x, y, max); }, spaced = (t, x, y, px, q, gap) => { g.font = F(px); g.fillStyle = q; const W = [...t].map(k => g.measureText(k).width + gap), tot = W.reduce((a, b) => a + b, -gap); let u = x - tot / 2; [...t].forEach((k, i) => { g.fillText(k, u + (W[i] - gap) / 2, y); u += W[i]; }); };
  const mount = (x, y, s, a, b) => { g.fillStyle = a; g.beginPath(); g.moveTo(x - s, y + s * 0.62); g.lineTo(x - s * 0.30, y - s * 0.36); g.lineTo(x - s * 0.06, y - s * 0.02); g.lineTo(x + s * 0.22, y - s * 0.62); g.lineTo(x + s, y + s * 0.62); g.fill(); g.fillStyle = b; g.beginPath(); g.moveTo(x + s * 0.22, y - s * 0.62); g.lineTo(x + s * 0.02, y - s * 0.20); g.lineTo(x + s * 0.20, y - s * 0.08); g.lineTo(x + s * 0.34, y - s * 0.24); g.lineTo(x + s * 0.47, y - s * 0.22); g.fill(); };      // a mountain with snow on it
  g.scale(2, 2); g.textAlign = 'center'; g.textBaseline = 'middle';
  grad(0, 0, 1024, 92, [[0, '#ff2f8b'], [0.55, '#c3177a'], [1, '#6d1a8f']], true); g.globalAlpha = 0.14; for (let i = 0; i < 26; i++) { g.fillStyle = '#fff'; g.beginPath(); g.moveTo(i * 48 - 44, 92); g.lineTo(i * 48 - 14, 92); g.lineTo(i * 48 + 30, 0); g.lineTo(i * 48, 0); g.fill(); } g.globalAlpha = 1;
  for (const x0 of [0, 932]) for (let i = 0; i < 6; i++) for (let j = 0; j < 6; j++) R(x0 + i * 15.34, j * 15.34, 15.4, 15.4, (i + j) % 2 ? '#101216' : '#fff'); mount(146, 47, 36, '#fff', '#ff8fc0'); mount(878, 47, 36, '#fff', '#ff8fc0'); spaced('CASCADE SKYWAY', 512, 50, 55, '#fff', 4);
  // boards along the wall
  const ad = (k, fn) => { g.save(); g.beginPath(); g.rect((k % 2) * 512, 128 + (k >> 1) * 102, 512, 102); g.clip(); g.translate((k % 2) * 512, 128 + (k >> 1) * 102); fn(); g.restore(); };
  ad(0, () => { grad(0, 0, 512, 102, [[0, '#0c1230'], [1, '#2a0f3a']], true); mount(66, 54, 42, '#ff4f9e', '#fff'); spaced('CASCADE', 300, 56, 66, '#fff', 4); });
  ad(1, () => { grad(0, 0, 512, 102, [[0, '#04242e'], [1, '#0b6f86']], true); g.strokeStyle = '#5ff0ff'; g.lineWidth = 5; for (let i = 0; i < 4; i++) { g.beginPath(); g.moveTo(18 + i * 18, 88); g.quadraticCurveTo(48 + i * 18, 50, 40 + i * 18, 12); g.stroke(); } spaced('SKYWAY', 312, 56, 68, '#eafcff', 5); });
  ad(2, () => { R(0, 0, 512, 102, '#f4f3ee'); R(0, 84, 512, 18, '#1c3fae'); R(0, 80, 512, 4, '#ff3d95'); text('KRK 2026', 256, 46, 74, '#1c3fae', 480); });
  ad(3, () => { grad(0, 0, 512, 102, [[0, '#0f8f8a'], [1, '#12b39a']], true); g.fillStyle = '#ffd34d'; g.beginPath(); g.arc(62, 51, 34, 0, 7); g.fill(); g.fillStyle = '#0f8f8a'; g.beginPath(); g.arc(62, 51, 22, 0, 7); g.fill(); g.fillStyle = '#ffd34d'; R(12, 18, 5, 66, '#fff'); R(107, 18, 5, 66, '#fff'); text('EAT OUT', 312, 56, 74, '#fff', 372); });
  // arrows round the corners
  R(0, 332, 512, 256, '#07090d'); g.fillStyle = 'rgba(95,240,255,.10)'; for (let y = 336; y < 588; y += 6) g.fillRect(0, y, 512, 1.5); for (let k = 0; k < 3; k++) { const x = 34 + k * 160, q = g.createLinearGradient(x, 0, x + 140, 0); q.addColorStop(0, '#0aa9c8'); q.addColorStop(1, '#b9fbff'); g.fillStyle = q; g.beginPath(); g.moveTo(x, 352); g.lineTo(x + 66, 352); g.lineTo(x + 140, 460); g.lineTo(x + 66, 568); g.lineTo(x, 568); g.lineTo(x + 74, 460); g.closePath(); g.fill(); }
  ['150', '100', '50'].forEach((t, k) => { const x = 512 + k * 168; R(x, 332, 160, 160, '#f6f6f2'); R(x + 7, 339, 146, 146, '#0b0d12'); R(x + 7, 339, 146, 22, '#ff3d95'); text(t, x + 80, 430, 82, '#fff', 132); });
  DRIVERS.forEach((d, k) => { const x = k * 128; g.fillStyle = '#f6f6f2'; g.beginPath(); g.arc(x + 64, 664, 60, 0, 6.2832); g.fill(); g.strokeStyle = '#15161a'; g.lineWidth = 4; g.beginPath(); g.arc(x + 64, 664, 53, 0, 6.2832); g.stroke(); text(String(d[1]), x + 64, 670, 72, '#15161a', 90); });
  // the big screen
  grad(0, 740, 832, 260, [[0, '#1b1046'], [0.55, '#8a1f74'], [0.8, '#ff5f6d'], [1, '#ffb35c']]); g.fillStyle = '#ffe2a3'; g.beginPath(); g.arc(416, 930, 74, Math.PI, 0); g.fill(); g.fillStyle = '#160a2c'; g.beginPath(); g.moveTo(0, 1000); for (let i = 0; i <= 26; i++) g.lineTo(i * 32, 934 - 34 * Math.abs(Math.sin(i * 1.7)) - 18 * Math.abs(Math.sin(i * 0.6 + 1))); g.lineTo(832, 1000); g.fill(); spaced('CASCADE SKYWAY', 416, 812, 70, '#fff', 4); text('WELCOME TO THE LAKE', 416, 872, 30, '#ffd3e6', 700, 700);
  g.globalAlpha = 0.10; for (let y = 740; y < 1000; y += 3) R(0, y, 832, 1, '#000'); g.globalAlpha = 1;
  const t = texFrom(c, { aniso: 8 }); return { tex: t, uv: (x, y, w, h, flip) => flip ? [(x + w) / 1024, 1 - (y + h) / 1024, x / 1024, 1 - y / 1024] : [x / 1024, 1 - (y + h) / 1024, (x + w) / 1024, 1 - y / 1024] };
}

// ----------------------------------------------------------------------------- the road, its walls, and what holds it up
function circuitTrack(K) {
  const { root, T, at, HW, SH, DK, S, D, V, E, LG, IX, sweep, hoop, bow, board, glow, mode, p3, P3, wrap, steps, tmp, sheet, slotS, slotD, DS } = K, { N, L, ds, X, Z, H, KS, Y, B, ZONE, ARW, LAND, RL, VP } = T, uv = sheet.uv;
  const up = i => !LAND[wrap(i)], r = mulberry(5151), PER = 14 * ds;      // PER: from pier to pier

  // ---- the road. Each dot of it knows how far across and how far round the lap it is: rubber lies where the cars go, thickest where they brake and turn
  {
    const rub = new Float64Array(N); for (let i = 0; i < N; i++) { const a = (VP[wrap(i + 1)] ** 2 - VP[i] ** 2) / (2 * ds); rub[i] = 0.34 + 0.42 * clamp(-a / 12.5, 0, 1) + 0.34 * clamp(Math.abs(KS[i]) * 75, 0, 1) + (i > N - 34 || i < 14 ? 0.22 : 0); }
    const rb = i => { let s = 0; for (let k = -9; k <= 9; k++) s += rub[wrap(i + k)]; return s / 19; }, pos = [], nor = [], tex = [], trk = [], tr2 = [], idx = [];
    IX.forEach((i, q) => { const w = wrap(i), F = K.FRM[w]; for (const d of [-SH, SH]) { const p = p3(i, d, 0.03); pos.push(...p); nor.push(...F.u); tex.push(p[0] / 7, p[2] / 7); trk.push(d, i * ds, RL[w] * 0.9, rb(i)); tr2.push(LAND[w] ? 0 : 1, ZONE[w] ? 1 : 0); } if (q) { const k = q * 2; idx.push(k - 2, k - 1, k, k - 1, k + 1, k); } });
    const g = new THREE.BufferGeometry(); for (const [n, a, k] of [['position', pos, 3], ['normal', nor, 3], ['uv', tex, 2], ['aTrk', trk, 4], ['aTr2', tr2, 2]]) g.setAttribute(n, new THREE.Float32BufferAttribute(a, k)); g.setIndex(idx);
    const m = surfMat('asphalt', { color: 0x9c9ea6, far: 0.35, wet: 0.62, bump: 0.32, side: DS, polygonOffset: true, polygonOffsetFactor: -1, polygonOffsetUnits: -1, vpars: 'attribute vec4 aTrk; attribute vec2 aTr2; varying vec4 vTrk; varying vec2 vTr2;', vert: 'vTrk = aTrk; vTr2 = aTr2;',
      pars: 'varying vec4 vTrk; varying vec2 vTr2; float cln( float x, float h, float w ) { return clamp( ( h - abs( x ) ) / w + 0.5, 0.0, 1.0 ) * min( 1.0, 2.0 * h / w ); }',
      extra: `
 { float td = vTrk.x, ts = vTrk.y, ad = abs( td ), of = td - vTrk.z, rub = vTrk.w, wd = fwidth( td ) + 1e-4, ws = fwidth( ts ) + 1e-4;
 vec4 k0 = texture2D( tNoise, vec2( td * 0.31, ts * 0.0031 ) ), k1 = texture2D( tNoise, vec2( td * 0.93 + 0.3, ts * 0.0079 ) );
 float lane = floor( td / 4.3 + 0.5 ); diffuseColor.rgb *= 0.92 + 0.14 * fract( sin( lane * 12.9 + floor( ts / 164.0 + lane * 0.3 ) * 7.7 ) * 437.5 );
 float dk = ( exp( - pow( ( abs( of ) - 0.80 ) / 0.40, 2.0 ) ) * 0.80 + exp( - of * of / 5.2 ) * 0.62 ) * rub * ( 0.42 + 1.0 * k0.r ) + smoothstep( 0.57, 0.70, k1.g ) * rub * exp( - of * of / 17.0 ) * 0.50;
 float gs = ${L.toFixed(3)} - ts; if ( gs < 64.0 && gs > 2.0 ) { float gi = ceil( ( gs - 10.3 ) / 8.5 ), gt = ( 10.3 + 8.5 * gi - gs ) / 6.5, sd = mod( gi, 2.0 ) < 0.5 ? - 2.4 : 2.4; if ( gi > - 0.5 && gi < 5.5 && gt < 1.0 ) dk += ( 1.0 - gt ) * exp( - pow( ( abs( td - sd ) - 0.76 ) / 0.13, 2.0 ) ) * ( 0.5 + 0.8 * k1.r ); }
 dk = clamp( dk, 0.0, 1.0 ) * ( 1.0 - smoothstep( 6.0, 6.6, ad ) ); diffuseColor.rgb *= 1.0 - 0.60 * dk; gNRA.b *= 1.0 - 0.32 * dk; gNRA.xy = mix( gNRA.xy, vec2( 0.5 ), dk * 0.45 );
 diffuseColor.rgb *= 1.0 - 0.5 * cln( ad - 2.15, 0.010, wd ) - 0.45 * cln( mod( ts + 41.0, 82.0 ) - 41.0, 0.012, ws );
 // steel combs where one piece of the bridge meets the next
 float jt = abs( mod( ts + ${(PER / 2).toFixed(4)}, ${PER.toFixed(5)} ) - ${(PER / 2).toFixed(4)} ), jm = vTr2.x * cln( jt, 0.17, ws ); if ( jm > 0.0 ) { float tooth = smoothstep( 0.40, 0.60, abs( fract( td * 6.0 ) - 0.5 ) * 2.0 ); diffuseColor.rgb = mix( diffuseColor.rgb, mix( vec3( 0.22, 0.225, 0.235 ), vec3( 0.012 ), cln( jt - 0.03 * tooth, 0.022, ws ) ), jm ); gNRA.b = mix( gNRA.b, 0.42, jm ); gNRA.xy = mix( gNRA.xy, vec2( 0.5 ), jm ); }
 // the painted shoulder
 float sh = smoothstep( 6.46, 6.54, ad ); if ( sh > 0.0 ) {
  vec3 p0 = vec3( 0.020, 0.024, 0.034 ), tint = td < 0.0 ? vec3( 0.03, 0.42, 0.55 ) : vec3( 0.62, 0.035, 0.20 ); float wear = smoothstep( 0.30, 0.62, k1.r * 0.6 + k0.g * 0.5 );
  float ch = step( mod( ts, 56.0 ), 9.0 ) * ( 1.0 - vTr2.y ), st = fract( ( ts - abs( ad - 8.05 ) * 1.1 ) / 1.5 ), wv = ws / 1.5 + wd * 0.75; p0 = mix( p0, vec3( 0.60, 0.61, 0.62 ), ch * smoothstep( 0.0, wv, st ) * smoothstep( 0.42 + wv, 0.42, st ) * cln( ad - 8.05, 0.72, wd ) );
  p0 = mix( p0, tint, cln( ad - 9.18, 0.085, wd ) + cln( ad - 6.96, 0.05, wd ) * ( 1.0 - vTr2.y ) ); diffuseColor.rgb = mix( diffuseColor.rgb, p0 * ( 0.75 + 0.5 * tA.a ), sh * ( 0.93 - 0.55 * wear ) ); gNRA.b = mix( gNRA.b, 0.60, sh * 0.8 ); } }` });
    const road = new THREE.Mesh(g, m); road.receiveShadow = true; root.add(road);
  }

  // ---- lines and kerbs of light, set in steel; the checkered line and the grid
  {
    const lo = { polygonOffset: true }, steel = col(0x3b4048), dark = col(0x14161b), P = neon('pink', 0.70), I = neon('ice', 0.44), W = neon('ice', 0.62); S.as('pmetal', 0.36); mode(0);
    for (const sd of [-1, 1]) { sweep(S, IX, [[HW - 0.45, 0.034], [HW - 0.43, 0.046], [HW - 0.17, 0.046], [HW - 0.15, 0.034]], steel, { sd }); sweep(E, IX, [[HW - 0.38, 0.049], [HW - 0.24, 0.049]], W, { sd }); }
    for (let i = 0; i < N; i++) if (ZONE[i]) for (const sd of [-1, 1]) {
      const s0 = i * ds + 0.03, s1 = (i + 1) * ds - 0.03, Q = (b, s, e, d0, y0, d1, y1, c) => b.quad(P3(s, sd * d0, y0), P3(s, sd * d1, y1), P3(e, sd * d1, y1), P3(e, sd * d0, y0), c), a = HW - 0.08, b = HW + 1.16;
      Q(S, s0, s1, a, 0.034, a + 0.10, 0.056, dark); Q(S, s0, s1, a + 0.10, 0.056, b - 0.10, 0.062, dark); Q(S, s0, s1, b - 0.10, 0.062, b, 0.034, dark); Q(E, s0 + 0.09, s1 - 0.09, a + 0.15, 0.0595, b - 0.15, 0.0655, i % 2 ? P : I);
    }
    const white = neon('white', 0.62), black = C(0x0c0d10); for (let a = 0; a < 3; a++) for (let b = 0; b < 20; b++) { const d0 = -HW + b * 0.65, s0 = -0.975 + a * 0.65; if ((a + b) % 2) S.as('gloss', 0.4).quad(P3(s0, d0, 0.05), P3(s0, d0 + 0.65, 0.05), P3(s0 + 0.65, d0 + 0.65, 0.05), P3(s0 + 0.65, d0, 0.05), black); else E.quad(P3(s0, d0, 0.05), P3(s0, d0 + 0.65, 0.05), P3(s0 + 0.65, d0 + 0.65, 0.05), P3(s0 + 0.65, d0, 0.05), white); }
    const cy = neon('cyan', 0.95), y = 0.05; for (let k = 0; k < 6; k++) { const s = slotS(k) + 2.5, d = slotD(k); E.quad(P3(s, d - 1.35, y), P3(s, d + 1.35, y), P3(s + 0.16, d + 1.35, y), P3(s + 0.16, d - 1.35, y), cy); for (const e of [-1.35, 1.2]) E.quad(P3(s - 1.3, d + e, y), P3(s - 1.3, d + e + 0.15, y), P3(s, d + e + 0.15, y), P3(s, d + e, y), cy); }
  }

  // ---- walls: a sloping foot, a channel with a strip of light in it (cyan on the left, pink on the right), a metal cap
  const body = [0, 1, 2].map(k => col([0x3d434e, 0x393f49, 0x424854][k])), cap = col(0xb9bfc8), deep = col(0x0e1014), comp = col(0xc9cdd3), belly = col(0x9ea3aa), rib = col(0x878c94);
  for (const sd of [-1, 1]) {
    const pan = (k, i) => body[Math.floor(wrap(i - 1) / 2) % 3], q = { sd }, c = sd < 0 ? 'cyan' : 'pink'; S.as('pmetal', 0.34); sweep(S, IX, [[SH, 0.0], [SH, 0.08]], deep, q); sweep(S, IX, [[SH, 0.08], [SH + 0.09, 0.28]], pan, q); sweep(S, IX, [[SH + 0.09, 0.28], [SH + 0.115, 0.625]], pan, q); sweep(S, IX, [[SH + 0.115, 0.625], [SH + 0.165, 0.635], [SH + 0.165, 0.835], [SH + 0.115, 0.845]], deep, q);
    S.as('pmetal', 0.30); sweep(S, IX, [[SH + 0.115, 0.845], [SH + 0.12, 0.93], [SH + 0.16, 0.965], [SH + 0.36, 0.965], [SH + 0.40, 0.93], [SH + 0.41, 0.845]], cap, q); S.as('conc', 0.8); sweep(S, IX, [[SH + 0.41, 0.845], [DK, 0.10]], comp, q);
    mode(1); sweep(E, IX, [[SH + 0.155, 0.655], [SH + 0.155, 0.815]], neon(c, 1.05), { sd, ph: 1 }); glow.line(0, N, sd * SH, 0.74, NEON[c], 0.30);
    // joints between the panels, every four meters
    D.as('matte'); for (let i = 0; i < N; i += 2) { const s = i * ds; D.quad(P3(s - 0.022, sd * (SH + 0.085), 0.284), P3(s + 0.022, sd * (SH + 0.085), 0.284), P3(s + 0.022, sd * (SH + 0.108), 0.622), P3(s - 0.022, sd * (SH + 0.108), 0.622), deep); D.quad(P3(s - 0.022, sd * (SH - 0.004), 0.08), P3(s + 0.022, sd * (SH - 0.004), 0.08), P3(s + 0.022, sd * (SH + 0.086), 0.28), P3(s - 0.022, sd * (SH + 0.086), 0.28), deep); }
  }
  // on the island its back goes down to the grass; over the water there is the edge of the deck with a line of light under it, and a box girder beneath
  for (const [i0, i1] of K.runs(i => LAND[i])) for (const sd of [-1, 1]) { S.as('conc'); sweep(S, steps(i0 - 1, i1), [[DK, 0.10], [DK + 0.03, -0.05]], comp, { sd }); }
  for (const [i0, i1] of K.runs(i => up(i))) {
    const ix = steps(i0 - 1, i1 + 1);
    for (const sd of [-1, 1]) {
      const q = { sd }; S.as('conc', 0.7); sweep(S, ix, [[DK, 0.10], [DK + 0.20, 0.0]], comp, q); S.as('paint', 0.42); sweep(S, ix, [[DK + 0.20, 0.0], [DK + 0.27, -0.20], [DK + 0.27, -0.46]], comp, q); S.as('conc', 0.8); sweep(S, ix, [[DK + 0.27, -0.46], [DK - 0.05, -0.74], [DK - 1.4, -1.02], [DK - 3.4, -1.24], [4.7, -1.38]], belly, q); sweep(S, ix, [[4.7, -1.38], [3.75, -2.36]], belly, q); sweep(S, ix, [[3.75, -2.36], [0, -2.40]], belly, q);
      mode(0); sweep(E, ix, [[DK + 0.285, -0.27], [DK + 0.285, -0.36]], neon('warm', 0.70), q);
    }
    D.as('conc', 0.8); for (let i = Math.ceil(i0 / 4) * 4; i < i1; i += 4) for (const sd of [-1, 1]) for (const e of [-0.14, 0.14]) { const s = i * ds + e; D.quad(P3(s, sd * 4.55, -1.36), P3(s, sd * (DK - 0.3), -0.68), P3(s, sd * (DK - 0.5), -0.98), P3(s, sd * 3.95, -2.15), rib); if (e > 0) D.quad(P3(s, sd * (DK - 0.5), -0.98), P3(s - 0.28, sd * (DK - 0.5), -0.98), P3(s - 0.28, sd * 3.95, -2.15), P3(s, sd * 3.95, -2.15), rib); }
  }
  // piers: one leg that opens out under the girder, on a footing in the water with fenders round it and a light for the boats
  for (let i = 0; i < N; i += 14) if (Y[i] > 2.4 && up(i)) {
    const h = H[i], top = Y[i] - 2.42, m = mtx(X[i], 0, Z[i], h), b = new PB('conc'), pc = col(0xbfc3c8), f = clamp((top + 1.9) / 9, 0.35, 1.25); b.loft([[0, -2.4, 0, 1.75, 1.2, 0.45], [0, 0.4, 0, 1.55, 1.05, 0.45], [0, Math.max(0.6, top - 5.2 * f), 0, 1.45, 0.92, 0.45], [0, top - 2.6 * f, 0, 1.75, 0.90, 0.5], [0, top - 1.1 * f, 0, 2.6, 0.92, 0.55], [0, top - 0.30, 0, 3.7, 0.98, 0.6], [0, top, 0, 3.85, 1.0, 0.6], [0, top, 0, 0, 0, 0]], pc, 20);
    b.loft([[0, -2.6, 0, 3.4, 2.5, 0.35], [0, -1.05, 0, 3.4, 2.5, 0.35], [0, -0.86, 0, 3.2, 2.3, 0.35], [0, -0.86, 0, 0, 0, 0]], col(0x9da19f), 20); b.as('conc').loft([[0, -2.6, 0, 3.44, 2.54, 0.35], [0, -1.28, 0, 3.44, 2.54, 0.35]], col(0x4a5148), 20); S.join(b, m);
    S.as('rubber'); for (let k = 0; k < 10; k++) { const a = k / 10 * 6.2832, q = [Math.sign(Math.sin(a)) * Math.pow(Math.abs(Math.sin(a)), 0.65) * 3.52, Math.sign(Math.cos(a)) * Math.pow(Math.abs(Math.cos(a)), 0.65) * 2.62], x = X[i] + Math.cos(h) * q[0] + Math.sin(h) * q[1], z = Z[i] - Math.sin(h) * q[0] + Math.cos(h) * q[1]; S.cyl(x, -2.2, z, 0.17, 1.35, col(0x15171a)); }
    for (const sd of [-1, 1]) { const x = X[i] + Math.cos(h) * 2.9 * sd, z = Z[i] - Math.sin(h) * 2.9 * sd; S.as('pmetal').cyl(x, -0.86, z, 0.05, 0.6, col(0x2b2f35)); E.as('paint', 2 / 255); E.ax = i * 7 & 255; E.add(G.sph, mtx(x, -0.18, z, 0, 0.10, 0.12, 0.10), neon(sd < 0 ? 'green' : 'red', 1.3)); E.ax = 0; mode(0); }
    S.as('steel').box(X[i], top + 0.06, Z[i], 5.4, 0.12, 1.1, h, col(0x33373d));
  }

  // ---- arches of light over three stretches, braced against one another; two great rings the road passes through
  {
    const SEC = [[-0.30, -0.05], [-0.30, 0.15], [-0.16, 0.23], [0.16, 0.23], [0.30, 0.15], [0.30, -0.05], [0.13, -0.18], [-0.13, -0.18]], R = SH + 0.60, path = bow(R, 0.95, 7.7, 26, 0.78), shell = col(0xd5d8de), dark = col(0x22262d);
    for (const [s0, s1, gap, c] of [[900, 1092, 16, 'cyan'], [1150, 1345, 15, 'pink'], [1696, 1806, 18, 'cyan']]) {
      let was = null; for (let s = s0; s <= s1; s += gap) {
        S.as('pmetal', 0.30); hoop(S, s, path, SEC, shell); mode(1); E.ax = Math.round(s) & 255; for (const e of [-1, 1]) { const P = path.map(q => [P3(s + e * 0.315, q[0] - q[2] * 0.055, q[1] - q[3] * 0.055), P3(s + e * 0.155, q[0] - q[2] * 0.187, q[1] - q[3] * 0.187)]); for (let k = 0; k + 1 < P.length; k++) E.quad(P[k][0], P[k][1], P[k + 1][1], P[k + 1][0], neon(c, 1.15)); } E.ax = 0; mode(0);
        for (const sd of [-1, 1]) { const q = P3(s, sd * (SH + 0.60), 0.0); at(s, sd * (SH + 0.60), tmp); S.as('pmetal', 0.5).rbox(q[0], q[1] + 0.95, q[2], 0.62, 0.36, 0.95, tmp.h, dark, 0.05); S.box(q[0], q[1] + 0.30, q[2], 0.34, 1.0, 0.74, tmp.h, dark); }
        if (was !== null) { const Q = (k, o = 0.1) => { const p = path[k]; return [p[0] + p[2] * o, p[1] + p[3] * o]; }, bar = (k0, k1, rad, a, b) => { const p = Q(k0), q = Q(k1), n = 4, pts = []; for (let j = 0; j <= n; j++) { const t = j / n; pts.push(P3(lerp(was, s, t), lerp(p[0], q[0], t), lerp(p[1], q[1], t))); } S.pipe(pts, rad, dark, 5); }; S.as('pmetal', 0.4); for (const k of [5, 13, 21]) bar(k, k, 0.075); for (const [a, b] of [[3, 9], [9, 3], [17, 23], [23, 17]]) bar(a, b, 0.045); }
        glow.bar(s, 8.5, NEON[c], 0.42); was = s;
      }
    }
    for (const [s, c] of [[840, 'cyan'], [1410, 'pink']]) {
      const ring = []; for (let k = 0; k <= 72; k++) { const a = k / 72 * 6.2832; ring.push([13.3 * Math.sin(a), 6.6 - 13.3 * Math.cos(a), Math.sin(a), -Math.cos(a)]); } const SR = [[-0.85, 0.0], [-0.85, 0.55], [-0.45, 0.95], [0.45, 0.95], [0.85, 0.55], [0.85, 0.0], [0.42, -0.42], [-0.42, -0.42]];
      S.as('pmetal', 0.26); hoop(S, s, ring, SR, dark); S.as('paint', 0.3); for (let k = 0; k < 72; k += 3) { const q = ring[k], A = (a, e) => P3(s + a, q[0] + q[2] * e, q[1] + q[3] * e), w = 0.16, t = [q[3] * -w, q[2] * w]; for (const e of [-1, 1]) { const u = (a, o, m) => { const p = P3(s + a, q[0] + q[2] * o - q[3] * m, q[1] + q[3] * o + q[2] * m); return p; }; S.quad(u(e * 0.865, 0.06, -w), u(e * 0.865, 0.06, w), u(e * 0.865, 0.54, w), u(e * 0.865, 0.54, -w), shell); } }
      mode(3); for (const e of [-1, 1]) for (let k = 0; k < 72; k++) { E.ax = Math.round(k / 72 * 255); const f = j => { const q = ring[j]; return [P3(s + e * 0.87, q[0] - q[2] * 0.02, q[1] - q[3] * 0.02), P3(s + e * 0.44, q[0] - q[2] * 0.44, q[1] - q[3] * 0.44)]; }, a = f(k), b = f(k + 1); E.quad(a[0], a[1], b[1], b[0], neon('white', 1.25)); } E.ax = 0; mode(0);
      for (const sd of [-1, 1]) for (const e of [-0.5, 0.5]) { at(s + e, sd * 11, tmp); S.as('pmetal', 0.4); S.pipe([P3(s + e, sd * (DK - 1.6), -0.9), P3(s + e, sd * (DK + 0.9), -0.75), P3(s + e, sd * 11.8, 0.2)], 0.22, dark, 8); S.pipe([P3(s + e, sd * (DK + 0.1), -0.3), P3(s + e, sd * 11.6, 1.6)], 0.14, dark, 7); }
      glow.bar(s, 15, NEON[c], 0.75);
    }
  }

  // ---- boards on the walls
  for (let i = 0; i < N; i++) {
    if (ARW[i] && i % 5 === 0) { const q = p3(i, ARW[i] * (SH + 0.16), 1.02); board(q[0], q[1], q[2], H[i] / D2R - 90 * ARW[i], 3.0, 1.5, uv(0, 332, 512, 256, ARW[i] > 0)); }
    if (ARW[i] && !ARW[wrap(i - 1)]) [150, 100, 50].forEach((m, k) => { at((i + 12) * ds - m - 10, ARW[i] * (SH + 0.1), tmp); board(tmp.x, tmp.y + 1.35, tmp.z, tmp.h / D2R + 180, 1.2, 1.2, uv(512 + k * 168, 332, 160, 160)); S.as('pmetal').cyl(tmp.x, tmp.y + 0.9, tmp.z, 0.05, 0.5, col(0x2a2e34)); });
    if (i % 26 === 13) for (const sd of [-1, 1]) { let clear = true; for (let k = -6; k <= 6; k++) if (ARW[wrap(i + k)]) clear = false; if (!clear || i < 64 || i > N - 50) continue; const a = Math.floor(r() * 4), q = p3(i, sd * (SH + 0.18), 1.02); board(q[0], q[1], q[2], H[i] / D2R - 90 * sd, 7.2, 1.44, uv((a % 2) * 512, 128 + (a >> 1) * 102, 512, 102)); }
  }
  // ---- fences to catch what flies off, round the outside of the tight corners and past the stand; posts lean in over the wall
  {
    const post = col(0x5b616a), wire = col(0x8d949c), fence = (i0, i1, sd) => { let l = null; const PR = [[0.24, 0.96], [0.24, 2.6], [0.12, 3.15], [-0.35, 3.62]]; for (let i = i0; i <= i1; i += 2) { const P = PR.map(q => p3(i, sd * (SH + q[0]), q[1])); S.as('steel', 0.45).pipe(P, 0.045, post, 5); if (l) { V.as('mesh'); for (let k = 0; k < 3; k++) V.quad(l[k], P[k], P[k + 1], l[k + 1], wire); for (const k of [1, 3]) K.WR.wire([l[k], P[k]], 0.016, wire); } l = P; } };
    for (const sd of [-1, 1]) for (const [a, b] of K.runs(i => ARW[i] === sd)) fence(a - 2, b + 2, sd); fence(-46, 66, -1);
  }
  // ---- where the marshals stand: a little balcony outside the wall with a roof, a flag panel that is lit, and somebody in orange (86_circuit_stand.js puts them there)
  K.posts = []; for (let i = 96; i < N - 60; i += 88) {
    const sd = KS[i] > 0 ? -1 : 1, q = (s, d, y) => P3(i * ds + s, sd * (DK + d), y), h = H[i], a = P3(i * ds, sd * (DK + 0.85), 0); if (LAND[i]) continue;
    S.as('steel', 0.5).box(a[0], a[1] + 0.12, a[2], 1.5, 0.10, 2.6, h, col(0x6d737c)); for (const s of [-1.1, 1.1]) S.pipe([q(s, 1.5, 0.08), q(s, 0.2, -0.55)], 0.05, col(0x3a3f47), 5); V.as('bars'); for (const [u, v] of [[[-1.3, 1.6], [1.3, 1.6]], [[-1.3, 0.1], [-1.3, 1.6]], [[1.3, 1.6], [1.3, 0.1]]]) V.quad(q(u[0], u[1], 0.17), q(v[0], v[1], 0.17), q(v[0], v[1], 1.22), q(u[0], u[1], 1.22), col(0xd8dbe0));
    for (const s of [-1.2, 1.2]) for (const d of [0.15, 1.5]) S.as('pmetal').pipe([q(s, d, 0.1), q(s, d, 2.55)], 0.035, col(0xd8dbe0), 5); const c = P3(i * ds, sd * (DK + 0.8), 0); S.as('paint', 0.4).rbox(c[0], c[1] + 2.62, c[2], 2.0, 0.12, 3.0, h, col(0xff6a1a), 0.04);
    const f = P3(i * ds + 2.1, sd * (SH + 0.24), 0); at(i * ds, 0, tmp); S.as('pmetal', 0.45).rbox(f[0], f[1] + 1.80, f[2], 1.02, 1.02, 0.15, h, col(0x15171b), 0.05); const e = P3(i * ds + 2.02, sd * (SH + 0.24), 1.80), w = [Math.cos(h), -Math.sin(h)]; mode(0); for (let u = 0; u < 11; u++) for (let v = 0; v < 11; v++) { const a = (u - 5) * 0.081, b = (v - 5) * 0.081, k = 0.030, Q = (s, t) => [e[0] + w[0] * (a + s * k), e[1] + b + t * k, e[2] + w[1] * (a + s * k)]; E.quad(Q(-1, -1), Q(1, -1), Q(1, 1), Q(-1, 1), neon('green', 0.78)); } S.as('pmetal', 0.4).cyl(f[0], f[1] + 0.9, f[2], 0.05, 0.42, col(0x2a2e34)); S.rbox(f[0], f[1] + 2.33, f[2] , 1.02, 0.03, 0.30, h, col(0x15171b), 0.01);
    K.posts.push({ x: a[0], y: a[1] + 0.17, z: a[2], h: h - Math.PI / 2 * sd });
  }

  // ---- the start: a gantry of steel tubes over the line, a lit board on both faces, and the five lights in their hoods, seen from the grid
  {
    at(0, 0, tmp); const h = tmp.h, x0 = tmp.x, z0 = tmp.z, W = SH + 1.55, q = (a, d, y) => [x0 + Math.sin(h) * a + Math.cos(h) * d, y, z0 + Math.cos(h) * a - Math.sin(h) * d], st = col(0xd9dce2), dk = col(0x23262d); S.as('pmetal', 0.34);
    for (const sd of [-1, 1]) {      // legs
      const c = [[-0.55, -0.45], [0.55, -0.45], [0.55, 0.45], [-0.55, 0.45]]; for (const [a, d] of c) S.pipe([q(a, sd * W + d, 0), q(a, sd * W + d, 8.7)], 0.085, st, 7);
      for (let k = 0; k < 8; k++) for (let j = 0; j < 4; j++) { const u = c[j], v = c[(j + 1) % 4], y = 0.5 + k * 1.02; S.pipe([q(u[0], sd * W + u[1], y), q(v[0], sd * W + v[1], y + 1.02)], 0.035, st, 5); }
      S.as('conc').rbox(...q(0, sd * W, 0.25), 1.7, 0.5, 1.9, h, col(0xb9bdc2), 0.06); S.as('pmetal', 0.34); mode(1); for (const e of [-1, 1]) { E.ax = 40; E.quad(q(e * 0.66, sd * W - 0.09, 0.8), q(e * 0.66, sd * W + 0.09, 0.8), q(e * 0.66, sd * W + 0.09, 8.4), q(e * 0.66, sd * W - 0.09, 8.4), neon(sd < 0 ? 'cyan' : 'pink', 1.2)); } mode(0); E.ax = 0;
    }
    const yb = 6.75, yt = 8.7, n = 18; for (const a of [-0.55, 0.55]) for (const y of [yb, yt]) S.pipe([q(a, -W, y), q(a, W, y)], 0.085, st, 7);
    for (let k = 0; k < n; k++) { const d0 = -W + 2 * W * k / n, d1 = -W + 2 * W * (k + 1) / n, f = k & 1; for (const a of [-0.55, 0.55]) S.pipe([q(a, d0, f ? yb : yt), q(a, d1, f ? yt : yb)], 0.036, st, 5); for (const y of [yb, yt]) S.pipe([q(f ? 0.55 : -0.55, d0, y), q(f ? -0.55 : 0.55, d1, y)], 0.03, st, 5); }
    for (const e of [-1, 1]) { S.as('matte').rbox(...q(e * 0.72, 0, 7.75), 18.7, 1.86, 0.16, h, dk, 0.05); for (const k of [-0.5, 0.5]) { const p = q(e * 0.72, k * 9.1 * (e > 0 ? -1 : 1), 6.93); LG.sign(p[0], p[1], p[2], (h / D2R) + (e > 0 ? 0 : 180), 9.1, 1.64, uv(k > 0 ? 512 : 0, 0, 512, 92), 0.09); } mode(0); const a = e * 0.82; for (const y of [6.86, 8.63]) E.quad(q(a, -9.3, y), q(a, 9.3, y), q(a, 9.3, y + 0.05), q(a, -9.3, y + 0.05), neon('ice', 0.95)); }
    S.as('pmetal', 0.4); for (let k = -4; k <= 4; k += 2) for (const e of [-1, 1]) { const p = q(e * 0.9, k * 2.05, 6.45); S.rbox(...p, 0.5, 0.36, 0.42, h, dk, 0.05); E.quad(q(e * 0.70, k * 2.05 - 0.20, 6.265), q(e * 0.70, k * 2.05 + 0.20, 6.265), q(e * 1.08, k * 2.05 + 0.20, 6.265), q(e * 1.08, k * 2.05 - 0.20, 6.265), neon('white', 1.5)); }      // lamps that light the line
    glow.spot(x0 - 2 * Math.sin(h), z0, 11, 13, h / D2R, NEON.white, 0.75); for (const sd of [-1, 1]) for (const a of [-0.55, 0.55]) S.pipe([q(a, sd * 3.6, yb), q(-0.62, sd * 3.6, 5.55)], 0.045, st, 5);
    // the lights
    S.as('gloss', 0.3).rbox(...q(-0.72, 0, 5.55), 6.7, 1.42, 0.34, h, col(0x0c0d10), 0.07); const lg = new THREE.SphereGeometry(0.30, 18, 10, 0, Math.PI * 2, 0, Math.PI / 2).rotateX(-Math.PI / 2), hood = new THREE.CylinderGeometry(0.37, 0.37, 0.34, 18, 1, true, Math.PI / 2 - 0.35, Math.PI + 0.7).rotateX(-Math.PI / 2).toNonIndexed(); K.lamps = []; const lens = (() => { const c = mkCanvas(4, 64), g = c.getContext('2d'), k = g.createLinearGradient(0, 0, 0, 64); k.addColorStop(0, '#ff7a55'); k.addColorStop(0.22, '#ff4a33'); k.addColorStop(0.6, '#e01a12'); k.addColorStop(1, '#8e0a08'); g.fillStyle = k; g.fillRect(0, 0, 4, 64); return texFrom(c); })();
    for (let k = 0; k < 5; k++) for (const y of [5.89, 5.21]) {
      const p = q(-0.90, (k - 2) * 1.24, y), m = y > 5.5 ? new THREE.Mesh(lg, new THREE.MeshStandardMaterial({ color: C(0x2a0709), emissive: 0xffffff, emissiveMap: lens, emissiveIntensity: 0, roughness: 0.25 })) : new THREE.Mesh(lg, K.lamps[k].material), o = MARKS.halo(0xff1206, 2.3, 0.42); m.position.set(...p); m.rotation.y = h; root.add(m); if (y > 5.5) { m.halos = []; K.lamps.push(m); } o.position.set(...q(-1.36, (k - 2) * 1.24, y)); o.visible = false; root.add(o); K.lamps[k].halos.push(o); S.as('matte').add(hood, mtx(...q(-1.05, (k - 2) * 1.24, y), h), col(0x101114));
    }
  }
}
