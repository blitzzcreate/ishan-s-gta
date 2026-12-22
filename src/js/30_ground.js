// =====================================================================================
// Ground: road surface, curbs, sidewalks, land cover, shoreline, markings, decals
// =====================================================================================
const DS = THREE.DoubleSide;
const MT = {
  asphalt: std({ map: TX.asphalt, color: 0xd6d6d6, roughness: 0.92, side: DS }),
  lot: std({ map: TX.asphalt, color: 0xf4eee6, roughness: 0.95, side: DS }),
  gutter: std({ map: TX.concrete, color: 0xb4b2ab, roughness: 0.9, side: DS }),
  paverRoad: std({ map: TX.paver, color: 0xd2ad99, roughness: 0.88, side: DS }),
  curb: std({ map: TX.concrete, color: 0xe9e7df, side: DS }),
  walk: std({ map: TX.concrete, color: 0xd6d3ca, side: DS }),
  paverwalk: std({ map: TX.paver, color: 0xd8c6b4, side: DS }),
  pave: std({ map: TX.paver, color: 0xc6c3ba, side: DS }),
  gravel: std({ map: TX.gravel, side: DS }), sand: std({ map: TX.sand, side: DS }), dirt: std({ map: TX.dirt, side: DS }),
  lawn: std({ map: TX.grass, color: 0xe2f2d2, side: DS }), park: std({ map: TX.grass, color: 0xc8deb8, side: DS }),
  grass: std({ map: TX.grass, color: 0xb4c8a0, side: DS }), median: std({ map: TX.grass, color: 0x9fb98c, side: DS }), far: std({ map: TX.grass, color: 0x93a986, side: DS }),
  island: std({ map: TX.concrete, color: 0xcfccc3, side: DS }), scrub: std({ map: TX.dirt, color: 0x8a7a66, side: DS }),
  rock: std({ map: TX.rock, side: DS }), curbFace: std({ map: TX.concrete, color: 0xd6d3cb, side: DS })
};
addFlat(D.road.asphalt, 0, MT.asphalt, 1 / 7); addFlat(D.road.lot, 0, MT.lot, 1 / 7); addFlat(D.road.gutter, 0, MT.gutter, 1 / 3.2); addFlat(D.road.paver, 0, MT.paverRoad, 1 / 2.4);
{
  const S = D.surf, uv = { curb: 1 / 3.2, island: 1 / 3.2, walk: 1 / 3.2, paverwalk: 1 / 2.4, pave: 1 / 4.8, gravel: 1 / 2, sand: 1 / 3, dirt: 1 / 4, lawn: 1 / 6, park: 1 / 6, grass: 1 / 6, median: 1 / 5, scrub: 1 / 4 };
  for (const k in uv) addFlat(S[k], CURB, MT[k], uv[k]);
  addFlat(D.far, CURB, MT.far, 1 / 9);
}
function wallLines(lines, y0, y1, mat, uvs) {
  const qb = new QB();
  for (const fl of lines) { const P = pairs(fl); let s = 0; for (let i = 0; i + 1 < P.length; i++) { const L = Math.hypot(P[i + 1][0] - P[i][0], P[i + 1][1] - P[i][1]); qb.wall(P[i], P[i + 1], y0, y1, [s * uvs, y0 * uvs, (s + L) * uvs, y1 * uvs]); s += L; } }
  return qb.mesh(mat);
}
wallLines(D.curbLines, -0.03, CURB, MT.curbFace, 1 / 3.2);
wallLines(D.shoreLines, -2.2, CURB, MT.rock, 1 / 4);
// beach sloping into the water
for (const ring of D.beachSlope) {
  const contour = [], ys = []; for (let i = 0; i < ring.length; i += 3) { contour.push(new THREE.Vector2(ring[i], ring[i + 1])); ys.push(ring[i + 2]); }
  const faces = THREE.ShapeUtils.triangulateShape(contour, []), pos = [], uv = [], idx = [];
  contour.forEach((v, i) => { pos.push(v.x, ys[i] === undefined ? -1 : ys[i], v.y); uv.push(v.x / 3, v.y / 3); }); for (const f of faces) idx.push(f[0], f[1], f[2]);
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); g.setIndex(idx); g.computeVertexNormals();
  const m = new THREE.Mesh(g, MT.sand); m.receiveShadow = true; world.add(m);
}

// ----------------------------------------------------------------------------- painted markings
class Ribbon {
  constructor() { this.p = []; this.u = []; this.i = []; this.n = 0; }
  seg(a, b, w, y) {
    const dx = b[0] - a[0], dz = b[1] - a[1], L = Math.hypot(dx, dz); if (L < 1e-4) return; const nx = dz / L * w / 2, nz = -dx / L * w / 2, k = this.n;
    for (const q of [[a[0] - nx, a[1] - nz], [a[0] + nx, a[1] + nz], [b[0] + nx, b[1] + nz], [b[0] - nx, b[1] - nz]]) { this.p.push(q[0], y, q[1]); this.u.push(q[0] * 0.5, q[1] * 0.5); }
    this.i.push(k, k + 1, k + 2, k, k + 2, k + 3); this.n += 4;
  }
  line(P, w, y, dash, gap) {
    if (!dash) { for (let i = 0; i + 1 < P.length; i++) this.seg(P[i], P[i + 1], w, y); return; }
    const cum = cumLen(P), L = cum[cum.length - 1];
    for (let s = 0; s < L; s += dash + gap) { const e = Math.min(L, s + dash); let prev = pointAt(P, cum, s); for (let i = 1; i < cum.length - 1; i++) if (cum[i] > s && cum[i] < e) { this.seg(prev, P[i], w, y); prev = P[i]; } this.seg(prev, pointAt(P, cum, e), w, y); }
  }
  mesh(mat, order) { if (!this.n) return null; const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(this.p, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(this.u, 2)); g.setIndex(this.n > 65535 ? new THREE.Uint32BufferAttribute(this.i, 1) : new THREE.Uint16BufferAttribute(this.i, 1)); g.computeVertexNormals(); const m = new THREE.Mesh(g, mat); m.receiveShadow = true; if (order) m.renderOrder = order; world.add(m); return m; }
}
const paintOpts = { map: TX.paint, roughness: 0.78, alphaTest: 0.5, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2, side: DS };
MT.paintW = std(Object.assign({ color: 0xf0f0ea }, paintOpts)); MT.paintY = std(Object.assign({ color: 0xe9b520 }, paintOpts));
{
  const W = new Ribbon(), Y = new Ribbon(), y = 0.012;
  for (const l of D.marks.yc) Y.line(pairs(l), 0.11, y);
  for (const l of D.marks.ye) Y.line(pairs(l), 0.12, y);
  for (const l of D.marks.yd || []) Y.line(pairs(l), 0.11, y, 3.05, 9.15);   // the broken yellow line inside a shared turning lane
  for (const l of D.marks.ws) W.line(pairs(l), 0.15, y);
  for (const l of D.marks.wd) W.line(pairs(l), 0.12, y, 3.05, 9.15);
  for (const s of D.stopbars) W.seg([s[0], s[1]], [s[2], s[3]], 0.5, y);
  for (const s of D.stallLines) W.seg([s[0], s[1]], [s[2], s[3]], 0.1, y);
  for (const x of D.xwalks) {
    const a = x.a, b = x.b, L = Math.hypot(b[0] - a[0], b[1] - a[1]); if (L < 1) continue; const cx = (b[0] - a[0]) / L, cz = (b[1] - a[1]) / L, px = cz, pz = -cx;
    if (x.style === 'zebra') for (let t = 0.6; t < L - 0.3; t += 1.25) { const mx = a[0] + cx * t, mz = a[1] + cz * t; W.seg([mx - px * 1.5, mz - pz * 1.5], [mx + px * 1.5, mz + pz * 1.5], 0.62, y); }
    else for (const o of [-1.5, 1.5]) W.seg([a[0] + px * o, a[1] + pz * o], [b[0] + px * o, b[1] + pz * o], 0.3, y);
  }
  W.mesh(MT.paintW); Y.mesh(MT.paintY);
  // sidewalk score lines
  const J = new Ribbon();
  for (const e of D.foot.edges) {
    if (e.k !== 0 || e.s !== 0) continue; const P = pairs(e.pts), cum = cumLen(P), L = cum[cum.length - 1], w = (e.w || 2.2) - 0.25;
    for (let s = 0.75; s < L; s += 1.52) { const q = pointAt(P, cum, s); if (onRoad(q[0], q[1])) continue; const r = rightOf(q[2]); J.seg([q[0] - r[0] * w / 2, q[1] - r[1] * w / 2], [q[0] + r[0] * w / 2, q[1] + r[1] * w / 2], 0.03, CURB + 0.004); }
  }
  J.mesh(std({ color: 0x8d8a82, roughness: 1, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2, side: DS }));
}

// ----------------------------------------------------------------------------- decal atlas (arrows, symbols, covers, stains)
const DEC = (() => {
  const c = mkCanvas(1024, 1024), g = c.getContext('2d'); const r = mulberry(31);
  const cell = i => [(i % 4) * 256, Math.floor(i / 4) * 256];
  const white = '#f1f1ec';
  function arrow(i, kinds) {
    const [ox, oy] = cell(i); g.save(); g.translate(ox + 128, oy); g.strokeStyle = g.fillStyle = white; g.lineWidth = 20; g.lineCap = 'butt'; g.lineJoin = 'round';
    const thr = kinds.includes('through'), L = kinds.includes('left'), R = kinds.includes('right');
    g.beginPath(); g.moveTo(0, 250); g.lineTo(0, thr ? 78 : 150); g.stroke();
    if (thr) { g.beginPath(); g.moveTo(-34, 84); g.lineTo(0, 6); g.lineTo(34, 84); g.closePath(); g.fill(); }
    const br = s => { g.beginPath(); g.moveTo(0, 190); g.quadraticCurveTo(0, 130, s * 26, 130); g.stroke(); g.beginPath(); g.moveTo(s * 22, 96); g.lineTo(s * 62, 130); g.lineTo(s * 22, 164); g.closePath(); g.fill(); };
    if (L) br(-1); if (R) br(1); g.restore();
  }
  arrow(0, ['through']); arrow(1, ['left']); arrow(2, ['right']); arrow(3, ['left', 'through']); arrow(4, ['through', 'right']); arrow(5, ['left', 'right']);
  function bike(ox, oy, cx, cy, s) {
    g.save(); g.translate(ox + cx, oy + cy); g.scale(s, s); g.strokeStyle = white; g.lineWidth = 6; g.lineCap = 'round'; g.lineJoin = 'round';
    g.beginPath(); g.arc(-30, 0, 22, 0, 6.283); g.stroke(); g.beginPath(); g.arc(32, 0, 22, 0, 6.283); g.stroke();
    g.beginPath(); g.moveTo(-30, 0); g.lineTo(-4, 0); g.lineTo(-14, -36); g.lineTo(20, -36); g.lineTo(-4, 0); g.moveTo(-30, 0); g.lineTo(-14, -36); g.moveTo(20, -36); g.lineTo(32, 0); g.moveTo(20, -36); g.lineTo(16, -48); g.lineTo(28, -50); g.moveTo(-22, -40); g.lineTo(-6, -40); g.stroke(); g.restore();
  }
  { const [ox, oy] = cell(6); bike(ox, oy, 128, 196, 1.0); g.fillStyle = g.strokeStyle = white; g.lineWidth = 16; g.beginPath(); g.moveTo(ox + 128, oy + 128); g.lineTo(ox + 128, oy + 62); g.stroke(); g.beginPath(); g.moveTo(ox + 100, oy + 66); g.lineTo(ox + 128, oy + 8); g.lineTo(ox + 156, oy + 66); g.closePath(); g.fill(); }
  { const [ox, oy] = cell(7); bike(ox, oy, 128, 200, 1.0); g.strokeStyle = white; g.lineWidth = 15; g.lineJoin = 'miter'; for (const yy of [112, 62]) { g.beginPath(); g.moveTo(ox + 84, oy + yy + 22); g.lineTo(ox + 128, oy + yy - 22); g.lineTo(ox + 172, oy + yy + 22); g.stroke(); } }
  { // accessible parking symbol
    const [ox, oy] = cell(8); g.fillStyle = '#0b4ea2'; g.fillRect(ox + 10, oy + 10, 236, 236); g.strokeStyle = white; g.lineWidth = 8; g.strokeRect(ox + 14, oy + 14, 228, 228);
    g.fillStyle = white; g.beginPath(); g.arc(ox + 118, oy + 62, 17, 0, 6.283); g.fill(); g.lineWidth = 15; g.lineCap = 'round'; g.lineJoin = 'round';
    g.beginPath(); g.moveTo(ox + 116, oy + 88); g.lineTo(ox + 122, oy + 142); g.lineTo(ox + 166, oy + 142); g.lineTo(ox + 186, oy + 190); g.stroke(); g.beginPath(); g.moveTo(ox + 118, oy + 108); g.lineTo(ox + 158, oy + 110); g.stroke();
    g.beginPath(); g.arc(ox + 112, oy + 162, 44, 0.5, 4.35); g.stroke();
  }
  { const [ox, oy] = cell(9); g.fillStyle = '#2e8b3d'; g.fillRect(ox + 8, oy + 40, 240, 176); g.strokeStyle = white; g.lineWidth = 6; g.strokeRect(ox + 14, oy + 46, 228, 164); g.fillStyle = white; g.textAlign = 'center'; g.textBaseline = 'middle'; g.font = 'bold 92px system-ui,sans-serif'; g.fillText('EV', ox + 128, oy + 108); g.font = 'bold 30px system-ui,sans-serif'; g.fillText('CHARGING ONLY', ox + 128, oy + 176); }
  { // manhole cover
    const [ox, oy] = cell(10); g.fillStyle = '#2c2c2e'; g.beginPath(); g.arc(ox + 128, oy + 128, 122, 0, 6.283); g.fill(); g.strokeStyle = '#47474a'; g.lineWidth = 9; g.beginPath(); g.arc(ox + 128, oy + 128, 112, 0, 6.283); g.stroke();
    g.save(); g.beginPath(); g.arc(ox + 128, oy + 128, 100, 0, 6.283); g.clip(); g.strokeStyle = '#3d3d40'; g.lineWidth = 7; for (let k = -6; k <= 6; k++) { g.beginPath(); g.moveTo(ox + 128 + k * 30 - 130, oy - 2); g.lineTo(ox + 128 + k * 30 + 130, oy + 258); g.moveTo(ox + 128 + k * 30 + 130, oy - 2); g.lineTo(ox + 128 + k * 30 - 130, oy + 258); g.stroke(); } g.restore();
  }
  { const [ox, oy] = cell(11); g.fillStyle = '#3a3a3c'; g.fillRect(ox + 4, oy + 60, 248, 136); g.fillStyle = '#0c0c0d'; for (let k = 0; k < 9; k++) g.fillRect(ox + 16 + k * 26, oy + 72, 14, 112); g.strokeStyle = '#55555a'; g.lineWidth = 5; g.strokeRect(ox + 6, oy + 62, 244, 132); }
  { // asphalt patch
    const [ox, oy] = cell(12); g.fillStyle = 'rgba(14,14,16,0.5)'; g.beginPath(); const pts = [[20, 30], [236, 22], [240, 232], [16, 236]]; pts.forEach((p, k) => { const x = ox + p[0] + (r() - 0.5) * 14, y = oy + p[1] + (r() - 0.5) * 14; k ? g.lineTo(x, y) : g.moveTo(x, y); }); g.closePath(); g.fill(); g.strokeStyle = 'rgba(8,8,9,0.7)'; g.lineWidth = 5; g.stroke();
  }
  { const [ox, oy] = cell(13); for (let k = 0; k < 7; k++) { const x = ox + 128 + (r() - 0.5) * 90, y = oy + 128 + (r() - 0.5) * 90, rad = 30 + r() * 50; const gr = g.createRadialGradient(x, y, 0, x, y, rad); gr.addColorStop(0, 'rgba(8,8,10,0.42)'); gr.addColorStop(1, 'rgba(8,8,10,0)'); g.fillStyle = gr; g.fillRect(ox, oy, 256, 256); } }
  { const [ox, oy] = cell(14); g.fillStyle = '#d8ac0c'; g.fillRect(ox, oy, 256, 256); g.fillStyle = '#f0c62a'; for (let yy = 0; yy < 8; yy++) for (let xx = 0; xx < 16; xx++) { g.beginPath(); g.arc(ox + 8 + xx * 16, oy + 16 + yy * 32, 5, 0, 6.283); g.fill(); } }
  { // tree grate
    const [ox, oy] = cell(15); g.fillStyle = '#2b2826'; g.fillRect(ox + 4, oy + 4, 248, 248); g.strokeStyle = '#141312'; g.lineWidth = 7; for (let k = 1; k < 8; k++) { g.beginPath(); g.moveTo(ox + 4 + k * 31, oy + 10); g.lineTo(ox + 4 + k * 31, oy + 246); g.stroke(); }
    g.globalCompositeOperation = 'destination-out'; g.beginPath(); g.arc(ox + 128, oy + 128, 44, 0, 6.283); g.fill(); g.globalCompositeOperation = 'source-over'; g.fillStyle = '#4a3a2a'; g.beginPath(); g.arc(ox + 128, oy + 128, 44, 0, 6.283); g.fill();
  }
  // wear on painted symbols (cells 0-9)
  g.globalCompositeOperation = 'destination-out'; for (let k = 0; k < 5200; k++) { const i = Math.floor(r() * 8); const [ox, oy] = cell(i); g.fillStyle = 'rgba(0,0,0,' + (0.5 + r() * 0.5) + ')'; g.fillRect(ox + r() * 256, oy + r() * 256, 1 + r() * 3, 1 + r() * 3); } g.globalCompositeOperation = 'source-over';
  const tex = texFrom(c, { aniso: 8 });
  const uv = (i, fx0 = 0, fy0 = 0, fx1 = 1, fy1 = 1) => { const [ox, oy] = cell(i); return [(ox + fx0 * 256 + 1) / 1024, 1 - (oy + fy1 * 256 - 1) / 1024, (ox + fx1 * 256 - 1) / 1024, 1 - (oy + fy0 * 256 + 1) / 1024]; };
  return { tex, uv, qb: new QB() };
})();
MT.decal = std({ map: DEC.tex, transparent: true, depthWrite: false, roughness: 0.82, polygonOffset: true, polygonOffsetFactor: -3, polygonOffsetUnits: -3 });
{
  const q = DEC.qb, y = 0.014, r = mulberry(404);
  const AK = { 'through': 0, 'left': 1, 'right': 2, 'left+through': 3, 'through+left': 3, 'through+right': 4, 'right+through': 4, 'left+right': 5, 'right+left': 5, 'slight_left': 1, 'slight_right': 2 };
  for (const a of D.arrows) { const k = AK[a[3]]; if (k === undefined) continue; q.decal(a[0], a[1], a[2], 1.45, 2.9, DEC.uv(k, 0.22, 0, 0.78, 1), y); }
  for (const b of D.bikes) q.decal(b[0], b[1], b[2], 1.15, 2.3, DEC.uv(b[3] ? 7 : 6, 0.25, 0, 0.75, 1), y);
  for (const a of D.ada) q.decal(a[0], a[1], a[2], 1.5, 1.5, DEC.uv(8), y);
  for (const a of D.ev) q.decal(a[0], a[1], a[2], 2.0, 2.0, DEC.uv(9), y);
  for (const t of D.ramps) if (t[3]) { const f = fwd(t[2]); q.decal(t[0] + f[0] * 0.5, t[1] + f[1] * 0.5, t[2], 1.5, 0.62, DEC.uv(14, 0, 0, 1, 0.42), CURB + 0.008); }
  // manholes, patches along streets; drains at curbs; oil stains in stalls
  for (const e of D.graph.edges) {
    const P = pairs(e.pts), cum = cumLen(P), L = cum[cum.length - 1];
    for (let s = 12 + r() * 30; s < L - 8; s += 38 + r() * 50) { const p = pointAt(P, cum, s), rt = rightOf(p[2]), lat = (r() - 0.5) * (e.left + e.right - 2.5); const x = p[0] + rt[0] * lat, z = p[1] + rt[1] * lat; if (onRoad(x, z)) q.decal(x, z, r() * 360, 0.78, 0.78, DEC.uv(10), y - 0.002); }
    for (let s = 20 + r() * 40; s < L - 10; s += 55 + r() * 80) { const p = pointAt(P, cum, s), rt = rightOf(p[2]), lat = (r() - 0.5) * (e.left + e.right - 3); const x = p[0] + rt[0] * lat, z = p[1] + rt[1] * lat; if (onRoad(x, z)) q.decal(x, z, p[2] + (r() - 0.5) * 6, 1.2 + r() * 1.6, 1.6 + r() * 3, DEC.uv(12), y - 0.004); }
  }
  for (const fl of D.curbLines) {
    const P = pairs(fl), cum = cumLen(P), L = cum[cum.length - 1];
    for (let s = 18 + r() * 30; s < L - 5; s += 60 + r() * 40) {
      const p = pointAt(P, cum, s), rt = rightOf(p[2]); if (p[0] < D.bbox[0] - 20 || p[0] > D.bbox[2] + 20 || p[1] < D.bbox[1] - 20 || p[1] > D.bbox[3] + 20) continue;
      for (const sd of [1, -1]) { const x = p[0] + rt[0] * sd * 0.32, z = p[1] + rt[1] * sd * 0.32; if (onRoad(x, z) && !onRoad(p[0] - rt[0] * sd * 0.4, p[1] - rt[1] * sd * 0.4)) { q.decal(x, z, p[2], 0.9, 0.48, DEC.uv(11, 0, 0.22, 1, 0.78), y); break; } }
    }
  }
  for (const s of D.stalls) if (r() < 0.4) { const f = fwd(s[2]); const o = (r() - 0.3) * 1.2; q.decal(s[0] + f[0] * o, s[1] + f[1] * o, r() * 360, 0.9 + r() * 0.9, 0.9 + r() * 0.9, DEC.uv(13), y - 0.006); }
}
