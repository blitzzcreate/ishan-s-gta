// =====================================================================================
// Police dress for a car: white doors and roof over black paint, POLICE on the doors, a
// push bar, and a bar of lights on the roof whose red and blue halves flash in turn.
// Worn by the cars that come after the player's car in a Pursuit (70_traffic.js) and by
// the player's own car in a Manhunt (60_car.js, 86_hunt.js). The lettering is plain: no
// real force's badge, crest or colors are copied.
// =====================================================================================
function carRoof(cg) {            // the roof skin as the cabin loft draws it: how high it is and how wide, along the car
  const s = cg.spec, S = cg.S, cb = s.cabin, tumb = s.tumb || 0.36, zr0 = cb[1][0], zr1 = cb[2][0];
  const roofAt = z => { const u = clamp((z - zr0) / (zr1 - zr0), 0, 1), y0 = cb[0][1] + (cb[3][1] - cb[0][1]) * (z - S.zg0) / (S.zg1 - S.zg0), H = cb[1][1] + (cb[2][1] - cb[1][1]) * u + 0.072 * u * (1 - u) - y0; return { top: y0 + H, xe: S.W(z) - 0.085 - tumb * H - Math.min(0.075, H * 0.6), cgc: Math.min(0.035, H * 0.15) }; };
  const roofY = (z, x) => { const q = roofAt(z); return q.top + q.cgc * (1 - Math.pow(Math.min(1, Math.abs(x) / q.xe), 2)); };
  return { roofAt, roofY, zr0, zr1 };
}
// one texture: a white field two meters by one with the word in the middle of it. The doors are mapped onto it by their real size, so the
// letters are the same size on every body; everything else in the dress sits on a white corner of it and takes its color from the vertices
const copTex = (() => {
  const c = mkCanvas(512, 256), g = c.getContext('2d'); g.fillStyle = '#f3f3f0'; g.fillRect(0, 0, 512, 256);
  g.fillStyle = '#0b0c0e'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.font = '900 70px system-ui,"Segoe UI",Arial,sans-serif'; if ('letterSpacing' in g) g.letterSpacing = '5px';
  g.fillText('POLICE', 258, 131, 300);
  return texFrom(c);
})();
const copLiveryMat = std({ map: copTex, vertexColors: true, roughness: 0.34, metalness: 0.25, envMapIntensity: 1.15 });
const COP_BLACK = 0x0b0c0e;
const copGlowTex = (() => { const c = mkCanvas(64, 64), g = c.getContext('2d'), gr = g.createRadialGradient(32, 32, 0, 32, 32, 32); gr.addColorStop(0, 'rgba(255,255,255,1)'); gr.addColorStop(0.2, 'rgba(255,255,255,0.6)'); gr.addColorStop(0.55, 'rgba(255,255,255,0.13)'); gr.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = gr; g.fillRect(0, 0, 64, 64); return new THREE.CanvasTexture(c); })();
const COP_HUES = [0xff1a0a, 0x2a62ff];   // the red side and the blue side
const copGlareMat = COP_HUES.map(hex => { const m = new THREE.SpriteMaterial({ map: copGlowTex, color: hex, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, fog: false }); m.toneMapped = false; return m; });   // (kept out of the tone mapping, which turns a bright red to orange)
// the light a bar throws on the road is the one large thing here, so it never flashes: it turns from red to blue and back, in steps too small to see
const COP_WASH = 16, copPoolMat = Array.from({ length: COP_WASH }, (_, i) => { const m = new THREE.MeshBasicMaterial({ map: copGlowTex, color: new THREE.Color(COP_HUES[0]).lerp(new THREE.Color(COP_HUES[1]), i / (COP_WASH - 1)), transparent: true, opacity: 0.4, blending: THREE.AdditiveBlending, depthWrite: false, fog: false, side: THREE.DoubleSide }); m.toneMapped = false; return m; });
NIGHT.hooks.push(t => { const n = t.night; for (const m of copPoolMat) m.opacity = n >= 1 ? 0.4 : n > 0 ? 0.13 : 0.05; for (const m of copGlareMat) m.opacity = n >= 1 ? 1 : n > 0 ? 0.85 : 0.7; });   // by day the road hardly shows it
const copLampMat = [0xff3a26, 0x4d86ff].map(hex => { const m = new THREE.MeshBasicMaterial({ color: hex, fog: false }); m.toneMapped = false; return m; });   // a lens of the light bar while it is lit
const copPoolGeo = new THREE.PlaneGeometry(22, 22).rotateX(-Math.PI / 2);

class UB {                        // triangles that each have a place on the texture and a color
  constructor() { this.p = []; this.n = []; this.u = []; this.c = []; }
  add(geom, m, colr, uv = UB.WHITE) {
    const pos = geom.attributes.position, nor = geom.attributes.normal; _n3.getNormalMatrix(m);
    for (let i = 0; i < pos.count; i++) { _vv.fromBufferAttribute(pos, i).applyMatrix4(m); this.p.push(_vv.x, _vv.y, _vv.z); _vv.fromBufferAttribute(nor, i).applyMatrix3(_n3).normalize(); this.n.push(_vv.x, _vv.y, _vv.z); this.u.push(uv[0], uv[1]); this.c.push(colr.r, colr.g, colr.b); }
  }
  box(x, y, z, w, h, d, colr, ry = 0, rx = 0) { this.add(G.box, mtx(x, y, z, ry, w, h, d, rx, 0), colr); }   // centered
  tri(a, b, c, colr) {            // corners as { p, n, uv }; the winding is made to agree with the normals
    const ux = b.p[0] - a.p[0], uy = b.p[1] - a.p[1], uz = b.p[2] - a.p[2], vx = c.p[0] - a.p[0], vy = c.p[1] - a.p[1], vz = c.p[2] - a.p[2], gx = uy * vz - uz * vy, gy = uz * vx - ux * vz, gz = ux * vy - uy * vx;
    if (gx * (a.n[0] + b.n[0] + c.n[0]) + gy * (a.n[1] + b.n[1] + c.n[1]) + gz * (a.n[2] + b.n[2] + c.n[2]) < 0) { const q = b; b = c; c = q; }
    for (const k of [a, b, c]) { this.p.push(k.p[0], k.p[1], k.p[2]); this.n.push(k.n[0], k.n[1], k.n[2]); this.u.push(k.uv[0], k.uv[1]); this.c.push(colr.r, colr.g, colr.b); }
  }
  geom() { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(this.p, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(this.n, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(this.u, 2)); g.setAttribute('color', new THREE.Float32BufferAttribute(this.c, 3)); return g; }
}
UB.WHITE = [0.02, 0.97];

const COPGEO = new Map();
function copGeometry(cg) {        // the dress for one body at one level of detail -> { geo, bar: where the lamps of the light bar are }
  if (COPGEO.has(cg)) return COPGEO.get(cg);
  const s = cg.spec, S = cg.S, q = cg.q, ub = new UB(), R = carRoof(cg), white = col(0xffffff), dark = col(0x15161a), steel = col(0x8e949b);
  // white doors, laid on the side of the body a hair proud of it, one panel a door so the shut lines still show; the word runs across them
  const D = s.doors, zc = (D[0] + D[D.length - 1]) / 2, kc = S.sec(zc), yc = (kc.y0 + kc.ys) / 2, k = Math.min(1, (D[0] - D[D.length - 1]) / 1.5), nz = q === 2 ? 12 : 5, ny = q === 2 ? 6 : 3, lift = 0.006;
  for (let d = 0; d + 1 < D.length; d++) for (const sx of [-1, 1]) {
    const zA = D[d + 1] + 0.009, zB = D[d] - 0.009;
    const at = (i, j) => {
      const z = zA + (zB - zA) * i / nz, e = S.sec(z), ylo = e.y0 + 0.012, yhi = e.ys - 0.008, y = ylo + (yhi - ylo) * j / ny, x = S.sideX(z, y);
      const dy = (S.sideX(z, y + 0.01) - S.sideX(z, y - 0.01)) / 0.02, dz = (S.sideX(z + 0.01, y) - S.sideX(z - 0.01, y)) / 0.02, l = Math.hypot(1, dy, dz);
      return { p: [sx * (x + lift), y, z], n: [sx / l, -dy / l, -dz / l], uv: [0.5 + sx * (z - zc) / (2 * k), 0.5 + (y - yc) / k] };   // the word reads from the front of the car to the back on the right side, and the other way on the left
    };
    for (let i = 0; i < nz; i++) for (let j = 0; j < ny; j++) { const a = at(i, j), b = at(i + 1, j), c = at(i + 1, j + 1), e = at(i, j + 1); ub.tri(a, b, c, white); ub.tri(a, c, e, white); }
  }
  // white roof and pillars: the cabin's painted parts again, a hair proud
  const cab = carCabin(S, CAR_Q[q]), tmp = { p: [], n: [], c: [] }; cab.emit('paint', tmp, white, { push: 0.005 });
  for (let i = 0; i < tmp.p.length; i += 3) { ub.p.push(tmp.p[i], tmp.p[i + 1], tmp.p[i + 2]); ub.n.push(tmp.n[i], tmp.n[i + 1], tmp.n[i + 2]); ub.u.push(UB.WHITE[0], UB.WHITE[1]); ub.c.push(1, 1, 1); }
  // the light bar, across the roof over the front seats: feet, a tray, a red lens on the left, a blue one on the right and a clear piece between
  const zb = clamp(R.zr1 - 0.42, R.zr0 + 0.22, R.zr1 - 0.15), hx = Math.min(R.roofAt(zb).xe - 0.04, 0.58), base = R.roofY(zb, 0) + 0.018, lw = hx - 0.075, lx = 0.055 + lw / 2;
  for (const sx of [-1, 1]) { const fx = sx * (hx - 0.13), fy = R.roofY(zb, fx); ub.box(fx, (fy + base) / 2 + 0.004, zb, 0.07, base - fy + 0.03, 0.12, dark); }
  ub.box(0, base + 0.014, zb, 2 * hx, 0.028, 0.26, dark);
  ub.box(-lx, base + 0.068, zb, lw, 0.08, 0.22, col(0x8a1414)); ub.box(lx, base + 0.068, zb, lw, 0.08, 0.22, col(0x14349a)); ub.box(0, base + 0.064, zb, 0.11, 0.072, 0.2, col(0xd3d8dd));
  // a push bar ahead of the grille
  const zp = cg.zF + 0.1, y0 = S.yB(cg.zF) + 0.05, yh = cg.hl.y + 0.13;
  for (const sx of [-1, 1]) ub.box(sx * 0.34, (y0 + yh) / 2, zp, 0.05, yh - y0, 0.05, dark);
  ub.box(0, yh, zp, 0.78, 0.05, 0.05, dark); ub.box(0, (y0 + yh) / 2 + 0.02, zp, 0.7, 0.04, 0.04, dark); for (const sx of [-1, 1]) ub.box(sx * 0.34, y0 + 0.06, zp - 0.07, 0.04, 0.04, 0.14, steel);
  const out = { geo: ub.geom(), bar: { x: lx, y: base + 0.068, z: zb, w: lw } }; COPGEO.set(cg, out); return out;
}
function copBody(cg) {            // for the traffic: the car's own paintwork in black with the dress on it, as one mesh, so that a police car is drawn in no more pieces than any other car
  const cp = copGeometry(cg); if (cp.body) return cp.body;
  const a = cg.paint.attributes, b = cp.geo.attributes, n = a.position.count, m = b.position.count, k = col(COP_BLACK), g = new THREE.BufferGeometry();
  const P3 = new Float32Array((n + m) * 3), N3 = new Float32Array((n + m) * 3), U2 = new Float32Array((n + m) * 2), K3 = new Float32Array((n + m) * 3);
  P3.set(a.position.array.subarray(0, n * 3)); P3.set(b.position.array, n * 3); N3.set(a.normal.array.subarray(0, n * 3)); N3.set(b.normal.array, n * 3); U2.set(b.uv.array, n * 2); K3.set(b.color.array, n * 3);
  for (let i = 0; i < n; i++) { U2[i * 2] = UB.WHITE[0]; U2[i * 2 + 1] = UB.WHITE[1]; K3[i * 3] = k.r; K3[i * 3 + 1] = k.g; K3[i * 3 + 2] = k.b; }
  g.setAttribute('position', new THREE.BufferAttribute(P3, 3)); g.setAttribute('normal', new THREE.BufferAttribute(N3, 3)); g.setAttribute('uv', new THREE.BufferAttribute(U2, 2)); g.setAttribute('color', new THREE.BufferAttribute(K3, 3));
  return cp.body = g;
}
// the dress put on a car: g is the group that carries the body (and gp the one that lies flat on the road, where they differ). pm: the mesh of the car's own paintwork,
// if the dress is to be worked into it (the traffic); without it the dress is a mesh of its own over the paint (the player's car, whose paint has a finish of its own).
// Three things show which side of the bar is lit: the lens itself, a glare over it that carries a long way, and its light on the road
function copDress(g, cg, gp = g, pm = null) {
  const cp = copGeometry(cg), b = cp.bar, lamp = new THREE.Mesh(G.box, copLampMat[0]), glare = new THREE.Sprite(copGlareMat[0]), pool = new THREE.Mesh(copPoolGeo, copPoolMat[0]); let livery = null, was = null;
  if (pm) { was = [pm.geometry, pm.material]; pm.geometry = copBody(cg); pm.material = copLiveryMat; } else { livery = new THREE.Mesh(cp.geo, copLiveryMat); livery.receiveShadow = true; g.add(livery); }
  lamp.scale.set(b.w + 0.014, 0.088, 0.232); lamp.position.set(-b.x, b.y, b.z); lamp.visible = false;
  glare.scale.set(2.9, 2.9, 1); glare.position.set(-b.x, b.y + 0.14, b.z); glare.renderOrder = 6; glare.visible = false; pool.position.set(0, 0.16, 0.4); pool.renderOrder = 4; pool.visible = false;
  g.add(lamp); g.add(glare); gp.add(pool); return { livery, pm, was, lamp, glare, pool, bar: b, st: 0, near: true, wash: -1, gs: 2.9, gp };
}
// st: 0 dark, 1 the red side lit, 2 the blue side. near: close enough for the lens itself to be worth drawing. wash: the step of the road light's color (-1: none).
// d: how far the camera is: close up the glare is drawn smaller, so that what flashes never takes up much of the picture
function copStrobe(k, st, near, wash = -1, d = 99) {
  if (wash !== k.wash) { k.wash = wash; k.pool.visible = wash >= 0; if (wash >= 0) k.pool.material = copPoolMat[wash]; }
  const gs = clamp(d * 0.16, 0.8, 2.9); if (Math.abs(gs - k.gs) > 0.04) { k.gs = gs; k.glare.scale.set(gs, gs, 1); }
  if (st === k.st && near === k.near) return; k.st = st; k.near = near; const on = st > 0;
  k.glare.visible = on; k.lamp.visible = on && near;
  if (on) { const i = st - 1, x = (i ? 1 : -1) * k.bar.x; k.glare.material = copGlareMat[i]; k.glare.position.x = x; k.lamp.material = copLampMat[i]; k.lamp.position.x = x; }
}
function copStrip(g, k) { if (k.pm) { k.pm.geometry = k.was[0]; k.pm.material = k.was[1]; } else g.remove(k.livery); g.remove(k.lamp); g.remove(k.glare); k.gp.remove(k.pool); }
// which side is lit at a time: each side gives two quick flashes, then the other. ph (0 to 1) puts cars out of step with each other.
// Someone who has asked their system for less motion gets the two sides taking slow turns instead, with no flashes
const COP_CALM = !!(TEST.copcalm || (window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches)), COP_HZ = COP_CALM ? 0.5 : 1.1;
const copState = (t, ph) => { if (TEST.copst !== undefined) return TEST.copst; const u = (t * COP_HZ + ph) % 1, v = (u % 0.5) * 2; return COP_CALM || v < 0.3 || (v > 0.44 && v < 0.74) ? (u < 0.5 ? 1 : 2) : 0; };
const copWash = (t, ph) => TEST.copst ? (TEST.copst - 1) * (COP_WASH - 1) : Math.round((0.5 - 0.5 * Math.sin(2 * Math.PI * (t * COP_HZ + ph))) * (COP_WASH - 1));   // red in the middle of the red side's turn, blue in the middle of the blue side's
