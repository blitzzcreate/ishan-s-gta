// =====================================================================================
// The gates to the other towns. A gate stands across the end of a road, where the map runs out: a ring of dark metal rising out of
// the ground with lights running round it, a skin of light stretched across it through which the town on the far side can be
// seen, light spilling on the road, arrows on the road running into it, and the name of the place it leads to in the air
// above. Driving into it takes the car there (88_warp.js).
// =====================================================================================
const GATES = (TEST.nogate ? [] : INFO.gates || []).filter(I => TOWN_DATA[I.to]).map(I => {
  const f = fwd(I.h), r = rightOf(I.h), a = I.w + 2.0, b = 4.4 + a * 0.2, cy = b * 0.42, rho = 0.42 + a * 0.03, top = cy + b;
  const at = (lat, y, out = 0) => [I.x + r[0] * lat + f[0] * out, y, I.z + r[1] * lat + f[1] * out];       // a point in the plane of the gate: across, up, and out along the road
  const grp = new THREE.Group(); world.add(grp);
  // ---- the ring: a tube bent round an ellipse, from where it leaves the ground to where it goes back in
  const N = 72, M = 12, th0 = Math.asin(clamp((-0.5 - cy) / b, -1, 1)), pos = [], nor = [], uv = [], idx = [], ringPt = [];
  for (let i = 0; i <= N; i++) {
    const th = th0 + (Math.PI - 2 * th0) * i / N, cl = a * Math.cos(th), cyy = cy + b * Math.sin(th); let nl = Math.cos(th) / a, ny = Math.sin(th) / b; const nn = Math.hypot(nl, ny); nl /= nn; ny /= nn; ringPt.push({ th, cl, cyy, nl, ny });
    for (let k = 0; k <= M; k++) { const ph = k / M * 6.2832, c = Math.cos(ph), s = Math.sin(ph), p = at(cl + nl * c * rho, cyy + ny * c * rho, s * rho); pos.push(p[0], p[1], p[2]); nor.push(r[0] * nl * c + f[0] * s, ny * c, r[1] * nl * c + f[1] * s); uv.push(i / N * 24, k / M); }
  }
  for (let i = 0; i < N; i++) for (let k = 0; k < M; k++) { const p = i * (M + 1) + k, q = p + M + 1; idx.push(p, q, p + 1, q, q + 1, p + 1); }
  const rg = new THREE.BufferGeometry(); rg.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); rg.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3)); rg.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); rg.setIndex(idx);
  const ring = new THREE.Mesh(rg, std({ color: 0x20242c, roughness: 0.32, metalness: 0.88, envMapIntensity: 1.5, side: THREE.DoubleSide })); ring.castShadow = true; grp.add(ring);
  // ---- lights running round it: three bands set into the tube (facing in, and facing each way along the road)
  const chase = (() => { const c = mkCanvas(256, 8), g = c.getContext('2d'); g.fillStyle = '#062a33'; g.fillRect(0, 0, 256, 8); const gr = g.createLinearGradient(0, 0, 256, 0); gr.addColorStop(0, 'rgba(120,250,255,0)'); gr.addColorStop(0.55, 'rgba(120,250,255,.25)'); gr.addColorStop(0.9, 'rgba(190,255,255,1)'); gr.addColorStop(1, 'rgba(255,255,255,1)'); g.fillStyle = gr; g.fillRect(0, 0, 256, 8); const t = new THREE.CanvasTexture(c); t.wrapS = THREE.RepeatWrapping; t.encoding = THREE.sRGBEncoding; return t; })();
  const lightMat = new THREE.MeshBasicMaterial({ map: chase, color: 0x9cf6ff, toneMapped: false, side: THREE.DoubleSide }), lb = new QB();
  for (const [ph, wd] of [[Math.PI, 0.5], [Math.PI / 2, 0.34], [-Math.PI / 2, 0.34]]) for (let i = 0; i < N; i++) {
    const P4 = (q, dp) => { const c = Math.cos(ph + dp), s = Math.sin(ph + dp), R1 = rho * 1.035; return at(q.cl + q.nl * c * R1, q.cyy + q.ny * c * R1, s * R1); }, A = ringPt[i], B = ringPt[i + 1], u0 = i / N * 6, u1 = (i + 1) / N * 6;
    lb.quad(P4(A, -wd), P4(B, -wd), P4(B, wd), P4(A, wd), [u0, 0, u1, 1], [0, 1, 0]);
  }
  grp.add(new THREE.Mesh(lb.geom(), lightMat));
  // ---- the blocks it rises from
  const fb = new PB(), dk = col(0x15181d);
  for (const sd of [-1, 1]) { const x0 = sd * a * Math.cos(Math.asin(clamp(-cy / b, -1, 1))), p = at(x0, 0, 0); fb.box(p[0], 0.55, p[2], rho * 2 + 1.5, 1.1, rho * 2 + 2.4, I.h * D2R, dk); fb.box(p[0], 1.16, p[2], rho * 2 + 0.9, 0.14, rho * 2 + 1.8, I.h * D2R, col(0x2a3038)); OBST.push({ x: p[0], z: p[2], r: rho + 1.1 }); }
  fb.mesh(std({ vertexColors: true, roughness: 0.4, metalness: 0.7 }), { parent: grp });
  // ---- the skin of light: only the part of the ellipse above the road
  const mp = [], mu = [], e = 0.985, thG = Math.asin(clamp((0.03 - cy) / (b * e), -1, 1)), K = 64, rim = [];
  for (let i = 0; i <= K; i++) { const th = thG + (Math.PI - 2 * thG) * i / K; rim.push([a * e * Math.cos(th), cy + b * e * Math.sin(th)]); }
  const push = (lat, y) => { const p = at(lat, y, 0); mp.push(p[0], p[1], p[2]); mu.push(lat / a, (y - cy) / b); };
  for (let i = 0; i < K; i++) { push(0, Math.max(cy, 1.2)); push(rim[i][0], rim[i][1]); push(rim[i + 1][0], rim[i + 1][1]); }
  push(0, Math.max(cy, 1.2)); push(rim[K][0], rim[K][1]); push(rim[0][0], rim[0][1]);
  const mg = new THREE.BufferGeometry(); mg.setAttribute('position', new THREE.Float32BufferAttribute(mp, 3)); mg.setAttribute('uv', new THREE.Float32BufferAttribute(mu, 2));
  const asp = a / b, TA = 16 / 9, skin = new THREE.ShaderMaterial({
    transparent: true, depthWrite: false, side: THREE.DoubleSide, fog: false, toneMapped: false,      /* the picture of the far town is already tone mapped */
    uniforms: { uT: { value: 0 }, uTex: { value: null }, uHas: { value: 0 }, uOpen: { value: 1 }, uS: { value: new THREE.Vector2(asp < TA ? asp / TA : 1, asp < TA ? 1 : TA / asp) }, uY: { value: (cy - 2.6) / b } },
    vertexShader: 'varying vec2 vU; void main(){ vU = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }',
    fragmentShader: `
      uniform float uT, uHas, uOpen, uY; uniform sampler2D uTex; uniform vec2 uS; varying vec2 vU;
      float hsh(vec2 p){ return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
      float nz(vec2 p){ vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f); return mix(mix(hsh(i), hsh(i + vec2(1.0, 0.0)), f.x), mix(hsh(i + vec2(0.0, 1.0)), hsh(i + vec2(1.0, 1.0)), f.x), f.y); }
      void main(){
        float rr = length(vU), an = atan(vU.y, vU.x);
        float rip = sin(rr * 30.0 - uT * 4.2) * 0.5 + 0.5, sw = sin(an * 3.0 + rr * 7.0 - uT * 1.7) * 0.5 + 0.5, fl = nz(vU * 3.2 + vec2(uT * 0.35, -uT * 0.22));
        vec2 bend = normalize(vU + 1e-4) * (rip - 0.5) * 0.018 * (0.4 + rr) + (vec2(fl, nz(vU * 3.2 + 7.3 - uT * 0.3)) - 0.5) * 0.02;
        vec2 tc = vec2(0.5) + vec2(vU.x, vU.y + uY) * 0.5 * uS + bend;
        vec3 there = texture2D(uTex, clamp(tc, 0.002, 0.998)).rgb;
        vec3 cyan = vec3(0.08, 0.95, 1.25), pink = vec3(1.35, 0.2, 0.75);
        vec3 glow = mix(cyan, pink, smoothstep(0.25, 0.85, sw * 0.6 + fl * 0.5));
        float edge = smoothstep(0.5, 1.0, rr), band = smoothstep(0.82, 0.97, rr);
        vec3 c = mix(there * (1.0 + 0.25 * rip) + glow * (0.05 + 0.12 * rip * rr), glow * (0.9 + 0.8 * rip), edge * 0.78);
        c = mix(glow * (0.35 + 0.5 * fl + 0.4 * rip), c, uHas);                  // nothing seen through it yet: plain light
        c += vec3(1.6, 2.2, 2.4) * band * (0.6 + 0.4 * sin(an * 24.0 - uT * 6.0));       // the bright rim where it meets the ring
        c = mix(vec3(0.02, 0.05, 0.07) + glow * 0.08 * rip, c, uOpen);            // shut: dark, with a faint ripple
        gl_FragColor = vec4(c, mix(0.55, 0.97, uOpen));
        #include <encodings_fragment>
      }`
  });
  const membrane = new THREE.Mesh(mg, skin); membrane.renderOrder = 6; membrane.frustumCulled = false; grp.add(membrane);
  // ---- light on the road, both sides of the gate, and arrows on the road running into it
  const spill = (() => { const c = mkCanvas(128, 128), g = c.getContext('2d'), gr = g.createRadialGradient(64, 64, 2, 64, 64, 62); gr.addColorStop(0, 'rgba(150,250,255,.95)'); gr.addColorStop(0.45, 'rgba(90,200,255,.35)'); gr.addColorStop(1, 'rgba(60,160,255,0)'); g.fillStyle = gr; g.fillRect(0, 0, 128, 128); return new THREE.CanvasTexture(c); })();
  const addv = { transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, toneMapped: false, fog: false, polygonOffset: true, polygonOffsetFactor: -4, polygonOffsetUnits: -4, side: THREE.DoubleSide };
  const spillMat = new THREE.MeshBasicMaterial(Object.assign({ map: spill, opacity: 0.5 }, addv)), sq = new QB(); sq.decal(I.x, I.z, I.h, a * 2.2, 26, [0, 0, 1, 1], 0.045); grp.add(new THREE.Mesh(sq.geom(), spillMat));
  const arrowTex = (() => { const c = mkCanvas(64, 64), g = c.getContext('2d'); g.strokeStyle = '#fff'; g.lineWidth = 9; g.lineCap = g.lineJoin = 'round'; g.beginPath(); g.moveTo(10, 44); g.lineTo(32, 20); g.lineTo(54, 44); g.stroke(); const t = new THREE.CanvasTexture(c); t.wrapT = THREE.RepeatWrapping; return t; })();
  const arrowMat = new THREE.MeshBasicMaterial(Object.assign({ map: arrowTex, color: 0x7ff2ff, opacity: 0.85 }, addv)), aq = new QB(), runL = 30, lw = Math.min(3.0, I.w * 0.7);
  aq.decal(I.x - f[0] * (runL / 2 + 2.5) + r[0] * I.w * 0.5, I.z - f[1] * (runL / 2 + 2.5) + r[1] * I.w * 0.5, I.h, lw, runL, [0, 0, 1, runL / 3.2], 0.05); grp.add(new THREE.Mesh(aq.geom(), arrowMat));
  // ---- where it leads, written in light above the ring (and the same from the far side, for whoever looks back)
  const dest = TOWN_INFO[I.to].name.toUpperCase(), nameTex = (() => { const c = mkCanvas(1024, 256), g = c.getContext('2d'); g.font = '800 150px system-ui,-apple-system,"Segoe UI",sans-serif'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.shadowColor = 'rgba(80,240,255,.9)'; g.shadowBlur = 34; g.fillStyle = '#e9ffff'; g.fillText(dest, 512, 118, 960); g.shadowBlur = 0; g.font = '600 44px system-ui,-apple-system,"Segoe UI",sans-serif'; g.fillStyle = 'rgba(255,170,215,.95)'; g.fillText('»  drive through  »', 512, 220); const t = new THREE.CanvasTexture(c); t.encoding = THREE.sRGBEncoding; return t; })();
  const nameMat = new THREE.MeshBasicMaterial({ map: nameTex, transparent: true, depthWrite: false, toneMapped: false, fog: false }), nq = new QB(), nw = Math.min(a * 1.7, 13);
  nq.sign(I.x, top + 0.7, I.z, I.h + 180, nw, nw / 4, [0, 0, 1, 1], 0.4); nq.sign(I.x, top + 0.7, I.z, I.h, nw, nw / 4, [0, 0, 1, 1], 0.4); const nameMesh = new THREE.Mesh(nq.geom(), nameMat); nameMesh.renderOrder = 7; grp.add(nameMesh);
  // ---- motes of light drawn in toward the gate
  const MN = 90, mpos = new Float32Array(MN * 3), seed = mulberry(77 + I.h), motes = []; for (let i = 0; i < MN; i++) motes.push({ lat: (seed() * 2 - 1) * a * 0.9, y: 0.4 + seed() * (top - 1), ph: seed(), sp: 0.25 + seed() * 0.5 });
  const mgeo = new THREE.BufferGeometry(); mgeo.setAttribute('position', new THREE.BufferAttribute(mpos, 3));
  const moteMesh = new THREE.Points(mgeo, new THREE.PointsMaterial({ map: spill, size: 0.55, sizeAttenuation: true, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, fog: false, color: 0x9ff4ff, toneMapped: false })); moteMesh.frustumCulled = false; grp.add(moteMesh);
  let open = 1;
  function update(t, shut) {      // every frame while this town is in play
    open += ((shut ? 0 : 1) - open) * 0.08; skin.uniforms.uT.value = t; skin.uniforms.uOpen.value = open;
    chase.offset.x = -t * 0.9; arrowTex.offset.y = -t * 1.6; spillMat.opacity = (0.32 + 0.12 * Math.sin(t * 2.3)) * (NIGHT.on ? 1.5 : 1) * (0.25 + 0.75 * open); arrowMat.opacity = 0.85 * open; nameMat.opacity = (0.86 + 0.14 * Math.sin(t * 7.0) * Math.sin(t * 1.3)) * (0.3 + 0.7 * open);
    for (let i = 0; i < MN; i++) { const m = motes[i], u = (m.ph + t * m.sp * 0.25) % 1, d = (1 - u) * 16, k = 1 - u * 0.75, p = at(m.lat * k, cy + (m.y - cy) * k, -d - 0.3); mpos[i * 3] = p[0]; mpos[i * 3 + 1] = p[1]; mpos[i * 3 + 2] = p[2]; }
    mgeo.attributes.position.needsUpdate = true; moteMesh.visible = open > 0.5;
    membrane.visible = (-camera.position.x - I.x) * f[0] + (camera.position.z - I.z) * f[1] < -0.2;      /* seen from outside the map (the camera trails the car on the way in) the ring is an open hoop */
  }
  return { x: I.x, z: I.z, h: I.h, f, r, a, b, cy, top, w: I.w, lane: I.lane, to: I.to, info: I, update, show: (tex, has) => { skin.uniforms.uTex.value = tex; skin.uniforms.uHas.value = has ? 1 : 0; }, group: grp };
});
