// =====================================================================================
// Street furniture and scenery: trees, lamps, traffic signs, signals, benches, bins,
// bike racks, fountains, pavilion, piers, boats, fences, parked cars, night light pools
// =====================================================================================
const OBST = [];                               // static obstacles for the player's car: {x,z,r}
const BRK = [];                                // those of them that a car can knock down (56_wreck.js): each is noted on its obstacle as .brk, with what kind of thing it is and where its parts are kept
const POOLS = new QB(), HALOS = [];
function nearestRoadDir(x, z, maxd = 40) { for (let d = 1.5; d <= maxd; d += 1.5) for (let a = 0; a < 360; a += 22.5) { const f = fwd(a); if (onRoad(x + f[0] * d, z + f[1] * d)) return a; } return 180; }

// ----------------------------------------------------------------------------- trees
// Crowns are clusters of leaf cards (alpha-cut quads with outward-facing normals, so they
// shade like one rounded mass) around a dark opaque core; conifers are tiers of drooping boughs.
let TREES = null;
{
  const TREE_TEX = (() => {
    const c = mkCanvas(512, 256), g = c.getContext('2d'), r = mulberry(91), tones = ['#7ba266', '#8fb477', '#a3c58a', '#b9d59e', '#cde3b4'];
    g.fillStyle = '#8fb477'; g.fillRect(0, 0, 26, 26);                                   // opaque swatch used by the cores
    const clumps = []; for (let i = 0; i < 46; i++) { const a = r() * 6.283, rad = 84 * Math.pow(r(), 0.62); clumps.push([128 + Math.cos(a) * rad, 128 + Math.sin(a) * rad]); }
    for (let i = 0; i < 920; i++) {                                                     // left half: clumps of leaves, dense in the middle and lobed at the rim
      const cl = clumps[i % clumps.length], a = r() * 6.283, rad = 21 * Math.sqrt(r()), L = 9 + r() * 8, w = L * (0.42 + r() * 0.2);
      g.save(); g.translate(cl[0] + Math.cos(a) * rad, cl[1] + Math.sin(a) * rad); g.rotate(r() * 6.283); g.fillStyle = tones[Math.min(4, Math.floor(i / 230 + r() * 1.2))];
      g.beginPath(); g.moveTo(-L / 2, 0); g.quadraticCurveTo(0, -w, L / 2, 0); g.quadraticCurveTo(0, w, -L / 2, 0); g.fill(); g.restore();
    }
    g.lineCap = 'round';                                                                // right half: a conifer bough, trunk end at the bottom
    for (let i = 0; i < 3200; i++) {
      const t = Math.pow(r(), 0.8), y = 250 - t * 238, half = 118 * Math.pow(Math.sin(Math.PI * Math.pow(t, 0.62)), 0.75) * (0.55 + 0.45 * (1 - t)) + 5, sd = r() < 0.5 ? -1 : 1, len = half * (0.3 + 0.7 * r()), ang = (0.45 + r() * 0.6) * sd;
      const x0 = 384 + sd * r() * 3, x1 = x0 + Math.sin(ang) * len, y1 = y - Math.cos(ang) * len * 0.55;
      g.strokeStyle = tones[Math.min(4, Math.floor(r() * 2.4 + (len / half) * 2.2))]; g.lineWidth = 1.1 + r() * 1.7; g.beginPath(); g.moveTo(x0, y); g.lineTo(clamp(x1, 260, 508), Math.max(4, y1)); g.stroke();
      if (i % 3 === 0) { const k = 0.35 + r() * 0.6, bx = x0 + (x1 - x0) * k, by = y + (y1 - y) * k, a2 = ang + (r() - 0.5) * 1.6, l2 = len * 0.3; g.beginPath(); g.moveTo(bx, by); g.lineTo(clamp(bx + Math.sin(a2) * l2, 260, 508), Math.max(4, by - Math.cos(a2) * l2 * 0.6)); g.stroke(); }
    }
    g.strokeStyle = tones[0]; g.lineWidth = 4; g.beginPath(); g.moveTo(384, 252); g.lineTo(384, 30); g.stroke();
    const t = texFrom(c, { aniso: 4 }); return t;
  })();
  const SW = [13 / 512, 1 - 13 / 256];                                                   // uv of the opaque swatch
  class TG {                                                                             // tree geometry accumulator
    constructor() { this.P = []; this.N = []; this.U = []; this.C = []; }
    v(p, n, u, w, sh) { this.P.push(p[0], p[1], p[2]); this.N.push(n[0], n[1], n[2]); this.U.push(u, w); this.C.push(sh, sh, sh); }
    quad(a, b, c, d, na, nb, nc, nd, uv, sa, sb, sc, sd) {   // both faces, same normals, so leaves never go dark from behind
      const [u0, v0, u1, v1] = uv, A = [a, na, u0, v0, sa], B = [b, nb, u1, v0, sb], Cc = [c, nc, u1, v1, sc], Dd = [d, nd, u0, v1, sd];
      for (const q of [A, B, Cc, A, Cc, Dd, A, Cc, B, A, Dd, Cc]) this.v(q[0], q[1], q[2], q[3], q[4]);
    }
    tri(a, b, c, na, nb, nc, sh) { this.v(a, na, SW[0], SW[1], sh); this.v(b, nb, SW[0], SW[1], sh); this.v(c, nc, SW[0], SW[1], sh); }
    geom() { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(this.P, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(this.N, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(this.U, 2)); g.setAttribute('color', new THREE.Float32BufferAttribute(this.C, 3)); return g; }
  }
  const nrm = v => { const l = Math.hypot(v[0], v[1], v[2]) || 1; return [v[0] / l, v[1] / l, v[2] / l]; }, crs = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
  function cardCrown(subs, n, size, seed, det) {   // subs: [radius, ox, oy, oz, ySquash]
    const tg = new TG(), r = mulberry(seed); let y0 = 9, y1 = -9; for (const s of subs) { y0 = Math.min(y0, s[2] - s[0] * (s[4] || 1)); y1 = Math.max(y1, s[2] + s[0] * (s[4] || 1)); }
    const tot = subs.reduce((a, s) => a + s[0] * s[0], 0), ico = new THREE.IcosahedronGeometry(1, det), ip = (ico.index ? ico.toNonIndexed() : ico).attributes.position;
    for (const s of subs) {                                                              // dark core so the crown is never see-through
      const k = 0.5 * s[0], sy = s[4] || 1, pt = i => { const d = [ip.getX(i), ip.getY(i), ip.getZ(i)]; return [[s[1] + d[0] * k, s[2] + d[1] * k * sy, s[3] + d[2] * k], nrm(d)]; };
      for (let i = 0; i < ip.count; i += 3) { const a = pt(i), b = pt(i + 1), c = pt(i + 2), sh = 0.5 + 0.2 * clamp((a[0][1] - y0) / (y1 - y0), 0, 1); tg.tri(a[0], b[0], c[0], a[1], b[1], c[1], sh); }
    }
    for (let i = 0; i < n; i++) {
      let p = null, d = null, s = null;
      for (let tries = 0; tries < 10; tries++) {
        let x = r() * tot; s = subs[subs.length - 1]; for (const q of subs) { x -= q[0] * q[0]; if (x <= 0) { s = q; break; } }
        const u = r() * 2 - 1, a = r() * 6.283, h = Math.sqrt(1 - u * u), sy = s[4] || 1; d = [h * Math.cos(a), u, h * Math.sin(a)]; if (d[1] < -0.86) continue;
        const inr = i % 4 === 3, rad = s[0] * (inr ? 0.42 + 0.16 * r() : 0.62 + 0.24 * r()); p = [s[1] + d[0] * rad, s[2] + d[1] * rad * sy, s[3] + d[2] * rad];
        let inside = false; for (const q of subs) if (q !== s) { const qy = q[4] || 1, e = Math.hypot(p[0] - q[1], (p[1] - q[2]) / qy, p[2] - q[3]); if (e < q[0] * 0.72) { inside = true; break; } }
        if (!inside) break; p = null;
      }
      if (!p) continue;
      const up = Math.abs(d[1]) > 0.9 ? [1, 0, 0] : [0, 1, 0], t1 = nrm(crs(d, up)), t2 = crs(d, t1), ta = (r() - 0.5) * 1.4, tb = (r() - 0.5) * 1.4, q = nrm([d[0] + t1[0] * ta + t2[0] * tb, d[1] + t1[1] * ta + t2[1] * tb, d[2] + t1[2] * ta + t2[2] * tb]);
      const e1 = nrm(crs(q, Math.abs(q[1]) > 0.9 ? [1, 0, 0] : [0, 1, 0])), e2 = crs(q, e1), ro = r() * 6.283, cs = Math.cos(ro), sn = Math.sin(ro), h = size * (0.72 + 0.56 * r()) / 2;
      const f1 = [e1[0] * cs + e2[0] * sn, e1[1] * cs + e2[1] * sn, e1[2] * cs + e2[2] * sn], f2 = [-e1[0] * sn + e2[0] * cs, -e1[1] * sn + e2[1] * cs, -e1[2] * sn + e2[2] * cs];
      const cn = (a, b) => [p[0] + f1[0] * a * h + f2[0] * b * h, p[1] + f1[1] * a * h + f2[1] * b * h, p[2] + f1[2] * a * h + f2[2] * b * h], nn = c => nrm([c[0], c[1] - y0 - (y1 - y0) * 0.3, c[2]]);
      const A = cn(-1, -1), B = cn(1, -1), Cc = cn(1, 1), Dd = cn(-1, 1), dim = i % 4 === 3 ? 0.78 : 1, sh = c => clamp((0.56 + 0.44 * (c[1] - y0) / (y1 - y0)) * (0.9 + 0.2 * r()) * dim, 0.4, 1);
      tg.quad(A, B, Cc, Dd, nn(A), nn(B), nn(Cc), nn(Dd), [0.004, 0.006, 0.496, 0.994], sh(A), sh(B), sh(Cc), sh(Dd));
    }
    return tg.geom();
  }
  function firCrown(tiers, per, seed, hang) {      // unit height, base radius 0.5 (instances stretch it tall)
    const tg = new TG(), r = mulberry(seed), seg = 7, cy0 = 0.1, cy1 = 0.985, cr = 0.17;
    for (let k = 0; k < seg; k++) {                                                      // dark core cone
      const a0 = k / seg * 6.283, a1 = (k + 1) / seg * 6.283, A = [Math.cos(a0) * cr, cy0, Math.sin(a0) * cr], B = [Math.cos(a1) * cr, cy0, Math.sin(a1) * cr], T = [0, cy1, 0];
      tg.tri(A, T, B, nrm([Math.cos(a0), 0.25, Math.sin(a0)]), [0, 1, 0], nrm([Math.cos(a1), 0.25, Math.sin(a1)]), 0.46);
    }
    for (let k = 0; k < tiers; k++) {
      const f = k / tiers, y = 0.1 + 0.84 * f + 0.02, R = 0.5 * Math.pow(1 - f, 0.9) + 0.035, rot = r() * 6.283;
      for (let j = 0; j < per; j++) {
        const a = rot + (j + (r() - 0.5) * 0.5) / per * 6.283, dx = Math.cos(a), dz = Math.sin(a), len = R * (0.86 + 0.28 * r()), drop = len * (0.13 + 0.12 * r()), w = len * Math.tan(Math.PI / per) * 1.45, roll = (r() - 0.5) * 0.09, lift = 0.012 + r() * 0.02;
        const I = [dx * 0.004, y + lift, dz * 0.004], O = [dx * len, y + lift - drop, dz * len], sx = -dz, sz = dx;
        const A = [I[0] - sx * w * 0.5, I[1] + roll, I[2] - sz * w * 0.5], B = [I[0] + sx * w * 0.5, I[1] - roll, I[2] + sz * w * 0.5], Cc = [O[0] + sx * w * 0.5, O[1] - roll, O[2] + sz * w * 0.5], Dd = [O[0] - sx * w * 0.5, O[1] + roll, O[2] - sz * w * 0.5];
        const ni = nrm([dx * 0.35, 1, dz * 0.35]), no = nrm([dx * 1.5, 0.6, dz * 1.5]), si = 0.5 + 0.1 * r(), so = 0.86 + 0.2 * r();
        tg.quad(A, B, Cc, Dd, ni, ni, no, no, [0.504, 0.01, 0.996, 0.99], si, si, so, so);
        if (hang) { const hd = 0.022 + 0.014 * r(), ns = nrm([sx + dx * 0.4, 0.35, sz + dz * 0.4]); tg.quad([I[0], I[1] - hd * 0.5, I[2]], [O[0], O[1] - hd, O[2]], O, I, ns, ns, ns, ns, [0.75, 0.01, 0.996, 0.99], si * 0.9, so * 0.8, so, si); }
      }
    }
    for (let j = 0; j < 3; j++) { const a = j / 3 * 3.1416, dx = Math.cos(a) * 0.05, dz = Math.sin(a) * 0.05, n = nrm([Math.cos(a + 1.57), 0.5, Math.sin(a + 1.57)]); tg.quad([-dx, 0.86, -dz], [dx, 0.86, dz], [dx * 0.3, 1.0, dz * 0.3], [-dx * 0.3, 1.0, -dz * 0.3], n, n, n, n, [0.6, 0.45, 0.9, 0.99], 0.8, 0.8, 1, 1); }
    return tg.geom();
  }
  const SD = [[1.0, 0, 0, 0], [0.74, 0.72, 0.15, 0.3], [0.7, -0.62, 0.1, 0.5], [0.72, 0.1, 0.5, -0.55], [0.62, -0.2, 0.55, -0.1]], SS = [[1.0, 0, 0, 0, 1.25], [0.7, 0.3, 0.75, 0.1, 1.1], [0.66, -0.3, -0.5, -0.2, 1.0]], SB = [[1.0, 0, 0.55, 0, 0.62], [0.7, 0.75, 0.4, 0.2, 0.6], [0.66, -0.6, 0.38, -0.4, 0.6]];
  const crownD = cardCrown(SD, 180, 0.8, 11, 1), crownS = cardCrown(SS, 112, 0.78, 12, 0), crownB = cardCrown(SB, 60, 0.7, 13, 0), crownC = firCrown(14, 8, 14, true);
  const trunkG = new THREE.CylinderGeometry(0.6, 1, 1, 7, 1, true).toNonIndexed(); trunkG.translate(0, 0.5, 0);
  // lighter versions for the filler trees beyond the mapped area
  const loD = cardCrown(SD.slice(0, 3), 36, 1.2, 21, 0), loC = firCrown(5, 5, 22), loS = cardCrown(SS, 30, 1.25, 23, 0), loOf = [loD, loC, loS], NEAR = 100, loTrunk = new THREE.CylinderGeometry(0.6, 1, 1, 4, 1, true).toNonIndexed(); loTrunk.translate(0, 0.5, 0);
  // and lighter still: what a tree comes down to a quarter of a kilometre off, and a bush across the street
  const vfOf = [cardCrown(SD.slice(0, 1), 7, 2.0, 31, 0), firCrown(3, 4, 32), cardCrown(SS.slice(0, 1), 6, 2.0, 33, 0)], loB = cardCrown(SB.slice(0, 1), 8, 1.35, 34, 0), VFAR = 240, BUSH = 50;
  const leafMat = std({ map: TREE_TEX, vertexColors: true, roughness: 0.9, alphaTest: 0.4 }), barkMat = std({ color: 0x4a3a2c, roughness: 1 });
  const leafDepth = new THREE.MeshDepthMaterial({ depthPacking: THREE.RGBADepthPacking, map: TREE_TEX, alphaTest: 0.4 });
  leafMat.onBeforeCompile = sh => {            // a light breeze: crowns sway and leaves flutter
    sh.uniforms.uT = WIND;
    sh.vertexShader = 'uniform float uT;\n' + sh.vertexShader.replace('#include <begin_vertex>', `#include <begin_vertex>
      #ifdef USE_INSTANCING
        float wph = instanceMatrix[3].x * 0.37 + instanceMatrix[3].z * 0.23;
      #else
        float wph = 0.0;
      #endif
      float wsw = sin(uT * 1.6 + wph + position.y * 2.0) * 0.011 + sin(uT * 2.9 + wph * 1.7 + position.x * 5.0 + position.z * 4.0) * 0.006;
      transformed.x += wsw; transformed.z += wsw * 0.6;`);
    // leaves are matte: without this the rim of every crown mirrors the bright sky and turns pale
    sh.fragmentShader = sh.fragmentShader.replace('#include <aomap_fragment>', '#include <aomap_fragment>\n reflectedLight.directSpecular = vec3( 0.0 ); reflectedLight.indirectSpecular = vec3( 0.0 );');
  };
  const GREEN = [[0x4d7b38, 0x5a8a40, 0x41702f, 0x668f3e, 0x557f4a], [0x2c5232, 0x244a2e, 0x345a36, 0x2a4d3a], [0x5d8f45, 0x6a9a4a, 0x548540, 0x79a34c], [0x46733a, 0x52803c, 0x3c6a36]];
  const crownOf = [crownD, crownC, crownS, crownB];
  const items = {};
  const r = mulberry(606), near = (x, z) => x > D.bbox[0] - 22 && x < D.bbox[2] + 22 && z > D.bbox[1] - 22 && z < D.bbox[3] + 22;   // (near: where a car can get to)
  const inRoad = (x, z) => { if (!onRoad(x, z)) return false; for (let a = 0; a < 8; a++) if (!onRoad(x + Math.sin(a * 0.7854) * 0.7, z + Math.cos(a * 0.7854) * 0.7)) return false; return true; };   // out in the roadway (the map has a tree or two there, which nothing can be asked to run into): not one that stands at the very edge of it
  // Street furniture that the map has out in a roadway (where a road is drawn a little wider than it is, it swallows what stands at its curb): onto the sidewalk
  // beside it, the nearest place that is not road and not inside a building. Only where the town asks for it (15_towninfo.js: curbside), so that the towns
  // whose streets were gone over by hand stay exactly as they are. (A lamp in the middle of a parking lot has nowhere near to go, and stays.)
  if (INFO.curbside) {
    const flat = D.buildings.map(b => { const p = b.pts, q = []; let x0 = 1e9, x1 = -1e9, z0 = 1e9, z1 = -1e9; for (let i = 0; i + 1 < p.length; i += 2) { q.push([p[i], p[i + 1]]); x0 = Math.min(x0, p[i]); x1 = Math.max(x1, p[i]); z0 = Math.min(z0, p[i + 1]); z1 = Math.max(z1, p[i + 1]); } return { q, x0, x1, z0, z1 }; });
    const inside = (x, z) => flat.some(b => x > b.x0 && x < b.x1 && z > b.z0 && z < b.z1 && inPoly(x, z, b.q));
    const out = (x, z) => {
      if (!inRoad(x, z)) return null;
      for (let d = 0.5; d <= 6; d += 0.5) for (let a = 0; a < 16; a++) { const ux = Math.sin(a * 0.3927), uz = Math.cos(a * 0.3927), cx = x + ux * (d + 0.55), cz = z + uz * (d + 0.55); if (!onRoad(x + ux * d, z + uz * d) && !onRoad(cx, cz) && !onRoad(cx + ux * 0.5, cz + uz * 0.5) && !inside(cx, cz)) return [cx, cz]; }
      return null;
    };
    const move = (o, i, k) => { const q = out(o[i], o[k]); if (q) { o[i] = +q[0].toFixed(2); o[k] = +q[1].toFixed(2); } };
    for (const o of D.lamps) move(o, 0, 1); for (const o of D.benches) move(o, 0, 1); for (const o of D.bins) move(o, 0, 1); for (const o of D.racks) move(o, 0, 1);
    for (const o of D.misc) if (o[0] !== 'hump') move(o, 1, 2); for (const o of D.art) move(o, 'x', 'z'); for (const o of D.busstops) move(o, 'x', 'z');
  }
  for (const t of D.trees) {
    const [x, z, kind, sc, sh, grate] = t, key = kind + '_' + sh; const it = items[key] || (items[key] = { kind, sh, crown: [], trunk: [] });
    const rot = r() * 6.283, gc = col(GREEN[kind][Math.floor(r() * GREEN[kind].length)]);
    // every tree with a trunk is something to run into (a round obstacle where the trunk is), and something that a car going fast enough breaks off and brings down.
    // (soft: these trees were never something the cars of the traffic steered round, and they still are not, so that the police drive as they always have:
    // one off the lanes goes through a small street tree and brings it down, 70_traffic.js; a big fir it still passes through as it did)
    const solid = (H, rr) => { const ci = it.crown[it.crown.length - 1], ti = it.trunk[it.trunk.length - 1]; if (kind !== 0 && (!near(x, z) || inRoad(x, z))) return; const ob = { x, z, r: rr, soft: kind !== 0 }; OBST.push(ob); BRK.push(ob.brk = { ob, kind: 'tree' + kind, x, z, y: CURB, H, out: null, tree: { crown: ci, trunk: ti, cg: it.sh ? crownOf[kind] : kind === 0 ? loD : kind === 1 ? loC : crownOf[kind], tg: it.sh ? trunkG : loTrunk } }); };
    if (kind === 0) { const H = (9 + r() * 4) * sc, cr = H * 0.34; it.crown.push({ x, z, c: gc, m: mtx(x, CURB + H * 0.66, z, rot, cr * 1.05, cr * 0.95, cr * 1.05) }); it.trunk.push({ x, z, m: mtx(x, CURB, z, rot, 0.26 * sc, H * 0.5, 0.26 * sc) }); solid(H, 0.4); }
    else if (kind === 1) { const H = (19 + r() * 7) * sc; it.crown.push({ x, z, c: gc, m: mtx(x, CURB, z, rot, H * 0.36, H, H * 0.36) }); it.trunk.push({ x, z, m: mtx(x, CURB, z, rot, 0.38 * sc, H * 0.3, 0.38 * sc) }); solid(H, 0.45); }
    else if (kind === 2) { const H = (6.2 + r() * 2.2) * sc, cr = H * 0.27; it.crown.push({ x, z, c: gc, m: mtx(x, CURB + H * 0.64, z, rot, cr, cr * 1.05, cr) }); it.trunk.push({ x, z, m: mtx(x, CURB, z, rot, 0.13, H * 0.5, 0.13) }); if (grate) DEC.qb.decal(x, z, nearestRoadDir(x, z, 6), 1.3, 1.3, DEC.uv(15), CURB + 0.008); solid(H, 0.22); }
    else { const s = (0.9 + r() * 0.8) * sc; it.crown.push({ x, z, c: gc, m: mtx(x, CURB, z, rot, s * 1.2, s, s * 1.2) }); }
  }
  for (const k in items) {
    const it = items[k], n = it.crown.length; const lo = !it.sh; const cm = new THREE.InstancedMesh(lo && it.kind === 0 ? loD : lo && it.kind === 1 ? loC : crownOf[it.kind], leafMat, n);
    // up close a tree is drawn in full; farther off (and always, for the filler beyond the mapped area) as a much lighter one, and far away as a few leaves round a dark middle; a bush is plain from across the street and gone altogether a couple of blocks off
    const bush = it.kind === 3, two = !lo && !bush, more = (geo, far, near) => { const fm = new THREE.InstancedMesh(geo, leafMat, n); fm.receiveShadow = false; world.add(fm); SQ.add([fm], it.crown, fm, far, near); };
    cm.castShadow = !!it.sh; cm.customDepthMaterial = leafDepth; cm.receiveShadow = false; world.add(cm); SQ.add([cm], it.crown, cm, bush ? BUSH : two ? NEAR : VFAR);
    if (bush) more(loB, 220, BUSH); else { if (two) more(loOf[it.kind], VFAR, NEAR); more(vfOf[it.kind], 1e9, VFAR); }
    if (it.trunk.length) {
      const tm = new THREE.InstancedMesh(lo ? loTrunk : trunkG, barkMat, it.trunk.length); tm.castShadow = !!it.sh; world.add(tm); SQ.add([tm], it.trunk, null, two ? NEAR : 420);
      if (two) { const ft = new THREE.InstancedMesh(loTrunk, barkMat, it.trunk.length); world.add(ft); SQ.add([ft], it.trunk, null, 420, NEAR); }
    }
  }
  TREES = { crownD, crownC, loD, loC, trunkG, loTrunk, leafMat, barkMat, leafDepth, GREEN };   // the race circuit plants the same trees
}

// ----------------------------------------------------------------------------- street lamps
const steel = col(0x8c9196), dsteel = col(0x4b4f54), black = col(0x1b1c1e), lens = col(0xf4f4ee);
for (const l of D.lamps) {
  const [x, z, h, type] = l, f = fwd(h), ry = h * D2R, at = [METAL.p.length, PAINT.p.length, GLOW.p.length, HALOS.length, POOLS.p.length];   // (at: where its parts begin in what they are drawn with)
  if (type === 0) {
    METAL.cyl(x, CURB, z, 0.105, 8.7, steel, 0.07); METAL.cyl(x, CURB, z, 0.17, 0.5, dsteel);
    METAL.box(x + f[0] * 1.25, 8.92, z + f[1] * 1.25, 0.08, 0.08, 2.6, ry, steel, -0.08); METAL.box(x + f[0] * 2.6, 9.0, z + f[1] * 2.6, 0.3, 0.13, 0.72, ry, steel);
    GLOW.box(x + f[0] * 2.6, 8.925, z + f[1] * 2.6, 0.24, 0.03, 0.56, ry, lens);
    HALOS.push(x + f[0] * 2.6, 8.9, z + f[1] * 2.6);
    POOLS.decal(x + f[0] * 2.6, z + f[1] * 2.6, 0, 24, 24, [0, 0, 1, 1], 0.22);
  } else {
    PAINT.cyl(x, CURB, z, 0.075, 3.5, black, 0.055); PAINT.cyl(x, CURB, z, 0.15, 0.55, black, 0.09);
    GLOW.sph(x, CURB + 3.78, z, 0.2, lens, 1.35); HALOS.push(x, CURB + 3.8, z); PAINT.add(G.cone, mtx(x, CURB + 4.14, z, 0, 0.26, 0.22, 0.26), black); PAINT.cyl(x, CURB + 3.5, z, 0.13, 0.06, black);
    POOLS.decal(x, z, 0, 15, 15, [0, 0, 1, 1], 0.22);
  }
  const ob = { x, z, r: 0.25 }; OBST.push(ob);
  BRK.push(ob.brk = { ob, kind: type === 0 ? 'lampT' : 'lampS', x, z, y: CURB, H: type === 0 ? 9 : 4.2, out: null, arm: type === 0 ? ry : null, parts: [[METAL, at[0], METAL.p.length], [PAINT, at[1], PAINT.p.length], [GLOW, at[2], GLOW.p.length]], faces: [], halo: [at[3], HALOS.length], pool: [at[4], POOLS.p.length] });
}

// ----------------------------------------------------------------------------- traffic sign faces
const TS = (() => {
  const c = mkCanvas(1024, 1024), g = c.getContext('2d'); const cell = i => [(i % 4) * 256, Math.floor(i / 4) * 256];
  const T = (i, fn) => { const [ox, oy] = cell(i); g.save(); g.translate(ox, oy); fn(); g.restore(); };
  const rrect = (x, y, w, h, r) => { g.beginPath(); g.moveTo(x + r, y); g.arcTo(x + w, y, x + w, y + h, r); g.arcTo(x + w, y + h, x, y + h, r); g.arcTo(x, y + h, x, y, r); g.arcTo(x, y, x + w, y, r); g.closePath(); };
  const txt = (s, x, y, px, colr = '#111', w) => { g.fillStyle = colr; g.font = `bold ${px}px system-ui,-apple-system,Segoe UI,sans-serif`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(s, x, y, w); };
  T(0, () => { const oct = rad => { g.beginPath(); for (let k = 0; k < 8; k++) { const a = Math.PI / 8 + k * Math.PI / 4; g.lineTo(128 + rad * Math.cos(a), 128 + rad * Math.sin(a)); } g.closePath(); }; g.fillStyle = '#f5f5f0'; oct(126); g.fill(); g.fillStyle = '#b5121b'; oct(116); g.fill(); txt('STOP', 128, 132, 84, '#fff', 190); });
  const speed = (i, v) => T(i, () => { g.fillStyle = '#f7f7f2'; rrect(28, 4, 200, 248, 12); g.fill(); g.strokeStyle = '#111'; g.lineWidth = 6; rrect(36, 12, 184, 232, 8); g.stroke(); txt('SPEED', 128, 50, 44); txt('LIMIT', 128, 96, 44); txt(String(v), 128, 180, 122); });
  speed(1, 20); speed(2, 25); speed(3, 30); speed(4, 35); speed(12, 15);
  T(5, () => { g.fillStyle = '#f7f7f2'; rrect(28, 4, 200, 248, 12); g.fill(); g.strokeStyle = '#111'; g.lineWidth = 6; rrect(36, 12, 184, 232, 8); g.stroke(); g.save(); g.translate(128, 100); g.scale(1.25, 1.25); g.strokeStyle = '#111'; g.lineWidth = 6; g.lineCap = 'round'; g.lineJoin = 'round'; g.beginPath(); g.arc(-30, 0, 22, 0, 6.283); g.stroke(); g.beginPath(); g.arc(32, 0, 22, 0, 6.283); g.stroke(); g.beginPath(); g.moveTo(-30, 0); g.lineTo(-4, 0); g.lineTo(-14, -36); g.lineTo(20, -36); g.lineTo(-4, 0); g.moveTo(-30, 0); g.lineTo(-14, -36); g.moveTo(20, -36); g.lineTo(32, 0); g.moveTo(20, -36); g.lineTo(16, -48); g.lineTo(28, -50); g.moveTo(-22, -40); g.lineTo(-6, -40); g.stroke(); g.restore(); txt('BIKE', 128, 172, 46); txt('LANE', 128, 218, 46); });
  T(6, () => { g.save(); g.translate(128, 128); g.rotate(Math.PI / 4); g.fillStyle = '#d7e21f'; rrect(-88, -88, 176, 176, 10); g.fill(); g.strokeStyle = '#111'; g.lineWidth = 5; rrect(-80, -80, 160, 160, 7); g.stroke(); g.restore();
    g.fillStyle = '#111'; g.beginPath(); g.arc(134, 74, 13, 0, 6.283); g.fill(); g.strokeStyle = '#111'; g.lineWidth = 13; g.lineCap = 'round'; g.lineJoin = 'round'; g.beginPath(); g.moveTo(130, 96); g.lineTo(124, 142); g.lineTo(100, 186); g.moveTo(124, 142); g.lineTo(150, 164); g.lineTo(156, 190); g.stroke(); g.lineWidth = 10; g.beginPath(); g.moveTo(128, 104); g.lineTo(100, 126); g.moveTo(130, 104); g.lineTo(158, 124); g.stroke(); });
  T(7, () => { g.fillStyle = '#d7e21f'; rrect(28, 68, 200, 120, 10); g.fill(); g.strokeStyle = '#111'; g.lineWidth = 5; rrect(35, 75, 186, 106, 7); g.stroke(); g.lineWidth = 20; g.lineCap = 'butt'; g.beginPath(); g.moveTo(178, 96); g.lineTo(104, 148); g.stroke(); g.fillStyle = '#111'; g.beginPath(); g.moveTo(74, 168); g.lineTo(96, 118); g.lineTo(128, 164); g.closePath(); g.fill(); });
  T(8, () => { g.fillStyle = '#f7f7f2'; rrect(6, 6, 244, 244, 14); g.fill(); g.fillStyle = '#b5121b'; g.beginPath(); g.arc(128, 128, 104, 0, 6.283); g.fill(); g.fillStyle = '#fff'; g.fillRect(48, 110, 160, 36); txt('DO NOT', 128, 74, 34, '#fff'); txt('ENTER', 128, 184, 34, '#fff'); });
  T(9, () => { g.fillStyle = '#111'; rrect(4, 84, 248, 88, 8); g.fill(); g.fillStyle = '#f7f7f2'; g.beginPath(); g.moveTo(16, 112); g.lineTo(190, 112); g.lineTo(190, 96); g.lineTo(242, 128); g.lineTo(190, 160); g.lineTo(190, 144); g.lineTo(16, 144); g.closePath(); g.fill(); txt('ONE WAY', 104, 129, 30, '#111'); });
  T(10, () => { g.fillStyle = '#f7f7f2'; rrect(44, 4, 168, 248, 12); g.fill(); g.fillStyle = '#0b3d91'; rrect(54, 14, 148, 120, 8); g.fill(); g.fillStyle = '#fff'; rrect(78, 36, 100, 66, 10); g.fill(); g.fillStyle = '#0b3d91'; g.fillRect(86, 46, 84, 26); g.beginPath(); g.arc(98, 104, 9, 0, 6.283); g.arc(158, 104, 9, 0, 6.283); g.fill(); txt('BUS', 128, 164, 44, '#0b3d91'); txt('STOP', 128, 212, 44, '#0b3d91'); });
  T(11, () => { g.fillStyle = '#f7f7f2'; rrect(44, 4, 168, 248, 12); g.fill(); g.strokeStyle = '#1b7a2f'; g.lineWidth = 6; rrect(52, 12, 152, 232, 8); g.stroke(); txt('P', 128, 92, 150, '#1b7a2f'); txt('PUBLIC', 128, 182, 34, '#1b7a2f'); txt('PARKING', 128, 220, 34, '#1b7a2f'); });
  // pedestrian signal symbols: 13 hand, 14 walking person; 15 round lamp lens
  T(13, () => { g.fillStyle = '#ff7a1a'; g.beginPath(); g.moveTo(84, 232); g.lineTo(84, 150); g.lineTo(60, 112); g.lineTo(74, 100); g.lineTo(96, 126); g.lineTo(96, 44); g.lineTo(114, 44); g.lineTo(114, 110); g.lineTo(120, 110); g.lineTo(120, 28); g.lineTo(138, 28); g.lineTo(138, 110); g.lineTo(144, 110); g.lineTo(144, 40); g.lineTo(162, 40); g.lineTo(162, 116); g.lineTo(168, 116); g.lineTo(168, 66); g.lineTo(186, 66); g.lineTo(186, 170); g.lineTo(172, 232); g.closePath(); g.fill(); });
  T(14, () => { g.fillStyle = '#f4f8ff'; g.beginPath(); g.arc(140, 46, 20, 0, 6.283); g.fill(); g.strokeStyle = '#f4f8ff'; g.lineWidth = 22; g.lineCap = 'round'; g.lineJoin = 'round'; g.beginPath(); g.moveTo(134, 82); g.lineTo(124, 150); g.lineTo(86, 226); g.moveTo(124, 150); g.lineTo(164, 186); g.lineTo(174, 230); g.stroke(); g.lineWidth = 16; g.beginPath(); g.moveTo(130, 92); g.lineTo(88, 128); g.moveTo(134, 92); g.lineTo(178, 124); g.stroke(); });
  T(15, () => { const gr = g.createRadialGradient(128, 128, 0, 128, 128, 124); gr.addColorStop(0, 'rgba(255,255,255,1)'); gr.addColorStop(0.72, 'rgba(255,255,255,1)'); gr.addColorStop(0.8, 'rgba(255,255,255,0.35)'); gr.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = gr; g.fillRect(0, 0, 256, 256); });
  const back = mkCanvas(1024, 1024), gb = back.getContext('2d'); gb.drawImage(c, 0, 0); gb.globalCompositeOperation = 'source-in'; gb.fillStyle = '#8f9498'; gb.fillRect(0, 0, 1024, 1024);
  const uv = (i, fx0 = 0, fy0 = 0, fx1 = 1, fy1 = 1) => { const [ox, oy] = cell(i); return [(ox + fx0 * 256 + 0.5) / 1024, 1 - (oy + fy1 * 256 - 0.5) / 1024, (ox + fx1 * 256 - 0.5) / 1024, 1 - (oy + fy0 * 256 + 0.5) / 1024]; };
  const tex = texFrom(c), mat = std({ map: tex, alphaTest: 0.5, roughness: 0.55, emissiveMap: tex, emissive: new THREE.Color(1, 1, 1), emissiveIntensity: 0 });
  return { tex, uv, mat, backMat: std({ map: texFrom(back), alphaTest: 0.5, roughness: 0.5, metalness: 0.6 }), qb: new QB(), back: new QB() };
})();
NIGHT.hooks.push(t => { TS.mat.emissiveIntensity = t.night >= 1 ? 0.22 : 0; }); litWave(TS.mat);
function signFace(x, z, trafficH, y, w, hh, uv, lateral = 0) {
  const face = (trafficH + 180) % 360, r = rightOf(trafficH); const px = x + r[0] * lateral, pz = z + r[1] * lateral;
  TS.qb.sign(px, y, pz, face, w, hh, uv, 0.035); TS.back.sign(px, y, pz, trafficH, w, hh, [uv[2], uv[1], uv[0], uv[3]], 0.03);
}
function post(x, z, h = 2.9, base = CURB) { METAL.box(x, base + h / 2, z, 0.055, h, 0.055, 0.6, steel); }
{
  const SPD = { 15: 12, 20: 1, 25: 2, 30: 3, 35: 4 };
  for (const s of D.signs) {
    const x = s.x, z = s.z, h = s.h, at = [METAL.p.length, PAINT.p.length, TS.qb.p.length, TS.back.p.length];
    if (s.t === 'stop') { post(x, z, 3.0); signFace(x, z, h, CURB + 2.15, 0.76, 0.76, TS.uv(0)); }
    else if (s.t === 'speed') { post(x, z, 3.0); signFace(x, z, h, CURB + 2.1, 0.61, 0.76, TS.uv(SPD[s.txt] || 2, 0.1, 0, 0.9, 1)); }
    else if (s.t === 'bike') { post(x, z, 3.0); signFace(x, z, h, CURB + 2.1, 0.61, 0.76, TS.uv(5, 0.1, 0, 0.9, 1)); }
    else if (s.t === 'dne') { post(x, z, 3.0); signFace(x, z, h, CURB + 2.1, 0.76, 0.76, TS.uv(8)); }
    else if (s.t === 'oneway') { post(x, z, 3.0); signFace(x, z, h, CURB + 2.35, 0.92, 0.33, TS.uv(9, 0, 0.32, 1, 0.68)); }
    else if (s.t === 'ped') {
      post(x, z, 3.3); signFace(x, z, h, CURB + 2.2, 0.95, 0.95, TS.uv(6)); signFace(x, z, h, CURB + 1.72, 0.6, 0.36, TS.uv(7, 0.1, 0.26, 0.9, 0.74));
      if (s.flag) { // crosswalk flag holder (Kirkland's take-a-flag crossings)
        const f = fwd((h + 180) % 360); PAINT.cyl(x + f[0] * 0.09, CURB + 1.05, z + f[1] * 0.09, 0.055, 0.34, col(0xf2f2ee));
        for (let k = 0; k < 3; k++) { const a = (h + 180 + (k - 1) * 28) * D2R, bx = x + f[0] * 0.09, bz = z + f[1] * 0.09, tx = bx + Math.sin(a) * 0.16, tz = bz + Math.cos(a) * 0.16; PAINT.box((bx + tx) / 2, CURB + 1.55, (bz + tz) / 2, 0.012, 0.56, 0.012, 0, col(0xd8c9a0), 0.0, (k - 1) * 0.22); PAINT.tri([tx, CURB + 1.84, tz], [tx, CURB + 1.6, tz], [tx + Math.sin(a + 1.3) * 0.26, CURB + 1.72, tz + Math.cos(a + 1.3) * 0.26], col(0xff7a12)); }
      }
    }
    const ob = { x, z, r: 0.2 }; OBST.push(ob);
    BRK.push(ob.brk = { ob, kind: 'sign', x, z, y: CURB, H: 3, out: null, face: h * D2R, parts: [[METAL, at[0], METAL.p.length], [PAINT, at[1], PAINT.p.length]], faces: [[TS.qb, at[2], TS.qb.p.length], [TS.back, at[3], TS.back.p.length]] });
  }
  for (const b of D.blades) {
    const at = [METAL.p.length, SGN.qb.p.length], ob = { x: b.x, z: b.z, r: 0.2 };
    METAL.cyl(b.x, CURB, b.z, 0.04, 3.25, steel); OBST.push(ob);
    b.names.forEach(([name, brg], i) => { const t = SGN.text(name, { px: 50, bg: '#1f6b3a', fg: '#ffffff', border: '#ffffff', bw: 3, round: 6, pad: 22 }); if (!t) return; const hh = 0.2, w = Math.min(1.3, hh * t.aspect), y = CURB + 2.72 + i * 0.25; SGN.qb.sign(b.x, y, b.z, (brg + 90) % 360, w, hh, t.uv, 0.012); SGN.qb.sign(b.x, y, b.z, (brg + 270) % 360, w, hh, t.uv, 0.012); });
    BRK.push(ob.brk = { ob, kind: 'sign', x: b.x, z: b.z, y: CURB, H: 3.25, out: null, face: b.names.length ? (b.names[0][1] + 90) * D2R : 0, parts: [[METAL, at[0], METAL.p.length]], faces: [[SGN.qb, at[1], SGN.qb.p.length]] });
  }
}

// ----------------------------------------------------------------------------- traffic signals
const SIG = { lamps: [], peds: [], cyc: { g: [16, 13], y: 3.6, ar: 1.6 } };
SIG.len = SIG.cyc.g[0] + SIG.cyc.g[1] + 2 * (SIG.cyc.y + SIG.cyc.ar);
function sigState(si, grp, t) { // -> 'G' | 'Y' | 'R'
  const c = SIG.cyc; let u = (t + si * 9.5) % SIG.len; const a = c.g[0] + c.y + c.ar;
  if (grp === 0) return u < c.g[0] ? 'G' : u < c.g[0] + c.y ? 'Y' : 'R';
  u -= a; return u < 0 ? 'R' : u < c.g[1] ? 'G' : u < c.g[1] + c.y ? 'Y' : 'R';
}
function sigGreenLeft(si, grp, t) { const c = SIG.cyc; let u = (t + si * 9.5) % SIG.len; if (grp === 1) u -= c.g[0] + c.y + c.ar; return (u >= 0 && u < c.g[grp]) ? c.g[grp] - u : 0; }
{
  const lampMat = hex => new THREE.MeshBasicMaterial({ map: TS.tex, transparent: true, alphaTest: 0.3, color: hex, fog: true, toneMapped: false });
  D.signals.forEach((s, si) => {
    const sets = {};   // key grp_color -> QB
    const qbOf = k => sets[k] || (sets[k] = new QB());
    const head = (x, y, z, h, grp) => { // h = heading of the traffic it controls
      const face = (h + 180) % 360, f = fwd(face), ry = face * D2R;
      PAINT.box(x, y, z, 0.62, 1.28, 0.04, ry, black); PAINT.box(x + f[0] * 0.1, y, z + f[1] * 0.1, 0.36, 1.06, 0.2, ry, col(0x23262a));
      ['R', 'Y', 'G'].forEach((c, k) => { const yy = y + 0.34 - k * 0.34; qbOf(grp + '_' + c).sign(x, yy - 0.125, z, face, 0.25, 0.25, TS.uv(15), 0.21); PAINT.box(x + f[0] * 0.27, yy + 0.14, z + f[1] * 0.27, 0.3, 0.025, 0.17, ry, black); });
    };
    for (const hd of s.heads) {
      const lf = rightOf((hd.h + 180) % 360), ry = (hd.h + 180) * D2R;
      METAL.cyl(hd.x, CURB, hd.z, 0.17, 6.7, steel, 0.12); METAL.cyl(hd.x, CURB, hd.z, 0.28, 0.5, dsteel); OBST.push({ x: hd.x, z: hd.z, r: 0.35 });
      METAL.box(hd.x + lf[0] * hd.arm / 2, CURB + 6.25, hd.z + lf[1] * hd.arm / 2, hd.arm, 0.15, 0.15, ry, steel);
      for (const o of hd.offs) { const hx = hd.x + lf[0] * o, hz = hd.z + lf[1] * o; METAL.box(hx, CURB + 5.98, hz, 0.06, 0.4, 0.06, 0, steel); head(hx, CURB + 5.25, hz, hd.h, hd.grp); }
      const f = fwd((hd.h + 180) % 360); head(hd.x + f[0] * 0.3, CURB + 3.1, hd.z + f[1] * 0.3, hd.h, hd.grp);
    }
    for (const k in sets) { const [grp, c] = k.split('_'); const on = { R: 0xff2a1e, Y: 0xffc21a, G: 0x1dff8a }[c], off = { R: 0x3a0d0a, Y: 0x3a2e08, G: 0x06301c }[c]; const mat = lampMat(off); sets[k].mesh(mat, { receive: false }); SIG.lamps.push({ si, grp: +grp, c, mat, on: new THREE.Color(on), off: new THREE.Color(off) }); }
    // pedestrian heads
    const pq = {};
    for (const p of s.peds) {
      const f = fwd(p.h), ry = p.h * D2R; METAL.cyl(p.x, CURB, p.z, 0.055, 2.75, steel); PAINT.box(p.x + f[0] * 0.12, CURB + 2.45, p.z + f[1] * 0.12, 0.42, 0.42, 0.2, ry, black); METAL.box(p.x + f[0] * 0.08, CURB + 1.1, p.z + f[1] * 0.08, 0.12, 0.2, 0.08, ry, col(0xd9c84a));
      for (const st of ['H', 'W']) { const key = p.grp + '_' + st; (pq[key] || (pq[key] = new QB())).sign(p.x, CURB + 2.28, p.z, p.h, 0.34, 0.34, TS.uv(st === 'H' ? 13 : 14), 0.225); }
      OBST.push({ x: p.x, z: p.z, r: 0.2 });
    }
    for (const k in pq) { const [grp, st] = k.split('_'); const mat = new THREE.MeshBasicMaterial({ map: TS.tex, transparent: true, alphaTest: 0.3, toneMapped: false }); const m = pq[k].mesh(mat, { receive: false }); SIG.peds.push({ si, grp: +grp, st, mesh: m }); }
  });
}
function updateSignals(t) {
  for (const l of SIG.lamps) l.mat.color.copy(sigState(l.si, l.grp, t) === l.c ? l.on : l.off);
  for (const p of SIG.peds) { const left = sigGreenLeft(p.si, p.grp, t); const walk = left > 7, flash = left > 0 && left <= 7; p.mesh.visible = p.st === 'W' ? walk : (!walk && (!flash || (t * 1.6) % 1 < 0.5)); }
}

// ----------------------------------------------------------------------------- benches, bins, racks and small items
{
  const wood = col(0x8a6a4a), iron = col(0x2b2d30), stone = col(0xbdb7a9), bronze = col(0x6b4a2a);
  for (const b of D.benches) { const [x, z, h, back] = b, ry = h * D2R, f = fwd(h); for (let k = 0; k < 3; k++) PAINT.box(x + f[0] * (k - 1) * 0.14, CURB + 0.45, z + f[1] * (k - 1) * 0.14, 1.6, 0.04, 0.12, ry, wood); if (back) for (let k = 0; k < 2; k++) PAINT.box(x - f[0] * 0.25, CURB + 0.66 + k * 0.17, z - f[1] * 0.25, 1.6, 0.12, 0.04, ry, wood, -0.2); const r = rightOf(h); for (const sd of [-1, 1]) PAINT.box(x + r[0] * sd * 0.68, CURB + 0.23, z + r[1] * sd * 0.68, 0.06, 0.46, 0.46, ry, iron); OBST.push({ x, z, r: 0.7 }); }
  for (const b of D.bins) { const a0 = PAINT.p.length, ob = { x: b[0], z: b[1], r: 0.35 }; PAINT.cyl(b[0], CURB, b[1], 0.27, 0.86, col(0x26352c)); PAINT.cyl(b[0], CURB + 0.86, b[1], 0.29, 0.07, iron); OBST.push(ob); BRK.push(ob.brk = { ob, kind: 'bin', x: b[0], z: b[1], y: CURB, H: 0.93, out: null, parts: [[PAINT, a0, PAINT.p.length]], faces: [] }); }   // (a litter bin is knocked over by a car at little more than a walking pace)
  for (const rk of D.racks) { const [x, z, h, cap] = rk, n = clamp(Math.ceil(cap / 2), 1, 5), r = rightOf(h), f = fwd(h); for (let k = 0; k < n; k++) { const cx = x + r[0] * (k - (n - 1) / 2) * 0.8, cz = z + r[1] * (k - (n - 1) / 2) * 0.8; for (const sd of [-1, 1]) METAL.cyl(cx + f[0] * sd * 0.3, CURB, cz + f[1] * sd * 0.3, 0.024, 0.85, steel); METAL.box(cx, CURB + 0.86, cz, 0.048, 0.048, 0.65, h * D2R, steel); } }
  for (const m of D.misc) {
    const [k, x, z, h] = m, ry = h * D2R;
    if (k === 'recycle') { PAINT.box(x, CURB + 0.55, z, 0.9, 1.1, 0.7, ry, col(0x1f5f9e)); PAINT.box(x, CURB + 1.12, z, 0.94, 0.06, 0.74, ry, col(0x18497a)); }
    else if (k === 'news') { PAINT.box(x, CURB + 0.75, z, 0.48, 0.9, 0.42, ry, col(0xb3261e)); PAINT.box(x, CURB + 0.15, z, 0.3, 0.3, 0.3, ry, iron); }
    else if (k === 'hydrant') { const y = col(0xd9b21c); PAINT.cyl(x, CURB, z, 0.13, 0.58, y); PAINT.sph(x, CURB + 0.6, z, 0.14, y, 0.8); PAINT.cyl(x, CURB, z, 0.18, 0.06, y); PAINT.box(x, CURB + 0.42, z, 0.42, 0.11, 0.11, 0, y); PAINT.box(x, CURB + 0.42, z, 0.11, 0.11, 0.3, 0, y); }
    else if (k === 'table') { PAINT.box(x, CURB + 0.74, z, 1.8, 0.05, 0.75, ry, wood); for (const sd of [-1, 1]) { const f = fwd(h); PAINT.box(x + f[0] * sd * 0.62, CURB + 0.44, z + f[1] * sd * 0.62, 1.8, 0.04, 0.26, ry, wood); } for (const sd of [-1, 1]) { const r = rightOf(h); PAINT.box(x + r[0] * sd * 0.7, CURB + 0.37, z + r[1] * sd * 0.7, 0.06, 0.74, 1.4, ry, wood); } }
    else if (k === 'flag') {
      METAL.cyl(x, CURB, z, 0.07, 9.5, steel, 0.04); METAL.sph(x, CURB + 9.55, z, 0.09, col(0xd9c060));
      const rc = SGN.alloc(380, 200); if (rc) { const g = SGN.g; g.save(); g.translate(rc[0], rc[1]); for (let s = 0; s < 13; s++) { g.fillStyle = s % 2 ? '#f4f4f0' : '#b22234'; g.fillRect(0, s * 200 / 13, 380, 200 / 13 + 0.6); } g.fillStyle = '#3c3b6e'; g.fillRect(0, 0, 152, 200 * 7 / 13); g.fillStyle = '#fff'; for (let rw = 0; rw < 9; rw++) for (let cl = 0; cl < (rw % 2 ? 5 : 6); cl++) { g.beginPath(); g.arc(13 + cl * 25.2 + (rw % 2 ? 12.6 : 0), 11 + rw * 10.6, 3.2, 0, 6.283); g.fill(); } g.restore(); const uvF = [(rc[0] + 0.5) / SGN.W, 1 - (rc[1] + 199.5) / SGN.H, (rc[0] + 379.5) / SGN.W, 1 - (rc[1] + 0.5) / SGN.H]; SGN.qb.sign(x + 0.95, CURB + 8.3, z, 180, 1.9, 1.0, uvF); SGN.qb.sign(x + 0.95, CURB + 8.3, z, 0, 1.9, 1.0, [uvF[2], uvF[1], uvF[0], uvF[3]]); }
    }
    OBST.push({ x, z, r: 0.5 });
  }
  for (const a of D.art) { const h = nearestRoadDir(a.x, a.z, 30); PAINT.box(a.x, CURB + 0.4, a.z, 0.95, 0.8, 0.95, h * D2R, stone); METAL.sph(a.x, CURB + 1.35, a.z, 0.36, bronze, 1.5); METAL.sph(a.x + 0.12, CURB + 1.0, a.z + 0.08, 0.3, bronze, 0.8); const f = fwd(h); if (a.name) wallSign(a.x + f[0] * 0.48, a.z + f[1] * 0.48, h, CURB + 0.5, a.name, { hh: 0.16, maxW: 0.85, sty: ['#3a2e22', '#e8dcc0', 'bold', 'Georgia,serif'], px: 40, lit: false, push: 0.01 }); OBST.push({ x: a.x, z: a.z, r: 0.8 }); }
  for (const k of D.kiosks) { const r = rightOf(k.h); for (const sd of [-1, 1]) PAINT.box(k.x + r[0] * sd * 0.75, CURB + 1.15, k.z + r[1] * sd * 0.75, 0.1, 2.3, 0.1, k.h * D2R, iron); PAINT.box(k.x, CURB + 1.45, k.z, 1.5, 1.15, 0.08, k.h * D2R, col(0xf1ede2)); PAINT.box(k.x, CURB + 2.36, k.z, 1.9, 0.08, 0.5, k.h * D2R, iron); const t = SGN.text([k.name || 'Directory', 'You are here'], { px: 44, bg: '#1f4d3a', fg: '#fff', sub: 0.55 }); if (t) { SGN.lit.sign(k.x, CURB + 1.75, k.z, k.h, 1.36, 1.36 / t.aspect, t.uv, 0.05); SGN.lit.sign(k.x, CURB + 1.75, k.z, (k.h + 180) % 360, 1.36, 1.36 / t.aspect, t.uv, 0.05); } OBST.push({ x: k.x, z: k.z, r: 0.9 }); }
  for (const b of D.busstops) { const at = [METAL.p.length, TS.qb.p.length, TS.back.p.length, SGN.qb.p.length]; post(b.x, b.z, 3.0); const th = (b.h + 90) % 360; signFace(b.x, b.z, th, CURB + 2.2, 0.42, 0.62, TS.uv(10, 0.17, 0, 0.83, 1)); signFace(b.x, b.z, (th + 180) % 360, CURB + 2.2, 0.42, 0.62, TS.uv(10, 0.17, 0, 0.83, 1)); const t = SGN.text([b.route ? 'Route ' + b.route : 'Bus', b.name || ''], { px: 40, bg: '#f4f4f0', fg: '#0b3d91', sub: 0.5, border: '#0b3d91', bw: 3 }); if (t) { SGN.qb.sign(b.x, CURB + 1.72, b.z, (th + 180) % 360, 0.5, 0.5 / t.aspect, t.uv, 0.04); SGN.qb.sign(b.x, CURB + 1.72, b.z, th, 0.5, 0.5 / t.aspect, t.uv, 0.04); }
    // a bus stop's sign is a sign post like any other: something to run into, and to knock down. (soft: it was never something the traffic steered round, and still is not: 70_traffic.js)
    const ob = { x: b.x, z: b.z, r: 0.2, soft: true }; OBST.push(ob); BRK.push(ob.brk = { ob, kind: 'sign', x: b.x, z: b.z, y: CURB, H: 3, out: null, face: th * D2R, parts: [[METAL, at[0], METAL.p.length]], faces: [[TS.qb, at[1], TS.qb.p.length], [TS.back, at[2], TS.back.p.length], [SGN.qb, at[3], SGN.qb.p.length]] }); }
  for (const fo of D.fountains) { const r = clamp(fo.r, 1.2, 3.2); PAINT.cyl(fo.x, CURB, fo.z, r, 0.5, stone); METAL.cyl(fo.x, CURB + 0.5, fo.z, r - 0.25, 0.02, col(0x2f6f86)); METAL.cyl(fo.x, CURB + 0.4, fo.z, 0.22, 1.3, bronze, 0.12); METAL.sph(fo.x, CURB + 1.8, fo.z, 0.3, bronze, 1.2); OBST.push({ x: fo.x, z: fo.z, r: r + 0.2 }); }
  for (const mo of D.monuments) { const r = clamp(mo.r, 1.5, 4); PAINT.cyl(mo.x, CURB, mo.z, r, 0.35, stone); PAINT.box(mo.x, CURB + 0.95, mo.z, 1.6, 1.2, 0.3, 0, col(0x4a4d50)); if (mo.name) { wallSign(mo.x, mo.z + 0.16, 0, CURB + 1.0, mo.name, { hh: 0.22, maxW: 1.5, sty: ['#3a2e22', '#e8dcc0', 'bold', 'Georgia,serif'], lit: false, push: 0.01 }); wallSign(mo.x, mo.z - 0.16, 180, CURB + 1.0, mo.name, { hh: 0.22, maxW: 1.5, sty: ['#3a2e22', '#e8dcc0', 'bold', 'Georgia,serif'], lit: false, push: 0.01, salt: 'b' }); } }
  // Marina Park pavilion and other open shelters (approximate form: posts, hipped roof, cupola)
  for (const s of D.shelters) {
    const P = pairs(s.pts), cx = s.x, cz = s.z, roofC = col(0x56776b), eave = CURB + 3.5, apex = CURB + 7.4, wc = col(0xede9df);
    for (const p of P) { PAINT.cyl(p[0], CURB, p[1], 0.22, 3.4, wc); OBST.push({ x: p[0], z: p[1], r: 0.35 }); }
    const ring = P.map(p => [cx + (p[0] - cx) * 1.14, eave, cz + (p[1] - cz) * 1.14]);
    for (let i = 0; i < ring.length; i++) { const a = ring[i], b = ring[(i + 1) % ring.length]; PAINT.tri(a, b, [cx, apex, cz], roofC); PAINT.quad(a, b, [b[0], eave - 0.3, b[2]], [a[0], eave - 0.3, a[2]], wc); }
    PAINT.box(cx, apex + 0.2, cz, 1.6, 1.0, 1.6, 0.4, wc); PAINT.add(G.cone, mtx(cx, apex + 1.2, cz, 0.4, 1.5, 1.2, 1.5), roofC);
    if (s.name) { const h = nearestRoadDir(cx, cz, 60), f = fwd(h); const R0 = s.r + 2.5; PAINT.box(cx + f[0] * R0, CURB + 0.6, cz + f[1] * R0, 0.1, 1.2, 0.1, 0, col(0x5a4127)); wallSign(cx + f[0] * R0, cz + f[1] * R0, h, CURB + 1.15, s.name, { hh: 0.3, maxW: 2.4, sty: ['#5a4127', '#f2e3c6', 'bold', 'Georgia,serif'], lit: false }); }
  }
  // park entrance signs near the road
  for (const p of D.parks) { const h = nearestRoadDir(p.x, p.z, 160); const f = fwd(h); let d = 0; while (d < 160 && !onRoad(p.x + f[0] * d, p.z + f[1] * d)) d += 1; const sx = p.x + f[0] * (d - 4.5), sz = p.z + f[1] * (d - 4.5); if (d >= 160 || onRoad(sx, sz) || buildingAt(sx, sz)) continue; const r = rightOf(h); for (const sd of [-1, 1]) PAINT.box(sx + r[0] * sd * 1.25, CURB + 0.75, sz + r[1] * sd * 1.25, 0.16, 1.5, 0.16, h * D2R, col(0x5a4127)); PAINT.box(sx, CURB + 1.05, sz, 2.6, 0.7, 0.1, h * D2R, col(0x4b3621)); wallSign(sx, sz, h, CURB + 1.05, p.name, { hh: 0.42, maxW: 2.3, sty: ['#4b3621', '#f2e3c6', 'bold', 'Georgia,serif'], lit: false, push: 0.06 }); wallSign(sx, sz, (h + 180) % 360, CURB + 1.05, p.name, { hh: 0.42, maxW: 2.3, sty: ['#4b3621', '#f2e3c6', 'bold', 'Georgia,serif'], lit: false, push: 0.06, salt: 'b' }); OBST.push({ x: sx, z: sz, r: 1.4 }); }
  // handrails and construction fencing
  for (const fl of D.rails) { const P = pairs(fl); for (const sd of [-1, 1]) { const Q = offsetLine(P, sd * 1.0); for (let i = 0; i + 1 < Q.length; i++) { const L = Math.hypot(Q[i + 1][0] - Q[i][0], Q[i + 1][1] - Q[i][1]); METAL.box((Q[i][0] + Q[i + 1][0]) / 2, CURB + 0.92, (Q[i][1] + Q[i + 1][1]) / 2, 0.045, 0.045, L, hdgOf(Q[i], Q[i + 1]) * D2R, steel); METAL.cyl(Q[i][0], CURB, Q[i][1], 0.022, 0.92, steel); METAL.cyl(Q[i + 1][0], CURB, Q[i + 1][1], 0.022, 0.92, steel); } } }
  const fenceTex = (() => { const c = mkCanvas(64, 64), g = c.getContext('2d'); g.strokeStyle = 'rgba(190,196,200,0.95)'; g.lineWidth = 2; for (let k = -64; k < 128; k += 16) { g.beginPath(); g.moveTo(k, 0); g.lineTo(k + 64, 64); g.moveTo(k + 64, 0); g.lineTo(k, 64); g.stroke(); } const t = texFrom(c, { repeat: true }); return t; })();
  const fq = new QB();
  for (const fl of D.fences) { const P = pairs(fl); P.push(P[0]); let s = 0; for (let i = 0; i + 1 < P.length; i++) { const L = Math.hypot(P[i + 1][0] - P[i][0], P[i + 1][1] - P[i][1]); fq.wall(P[i], P[i + 1], CURB, CURB + 2.0, [s / 0.5, 0, (s + L) / 0.5, 4]); s += L; for (let d = 0; d < L; d += 3) METAL.cyl(lerp(P[i][0], P[i + 1][0], d / L), CURB, lerp(P[i][1], P[i + 1][1], d / L), 0.03, 2.05, steel); } }
  fq.mesh(std({ map: fenceTex, alphaTest: 0.5, side: DS, roughness: 0.6, metalness: 0.5 }), { cast: false });
}

// ----------------------------------------------------------------------------- piers and boats
{
  const deck = new QB(), pile = col(0x4a3a2c);
  for (const fl of D.piers) {
    const P = pairs(fl);
    for (let i = 0; i + 1 < P.length; i++) {
      const a = P[i], b = P[i + 1], L = Math.hypot(b[0] - a[0], b[1] - a[1]); if (L < 0.2) continue; const nx = (b[1] - a[1]) / L * 1.3, nz = -(b[0] - a[0]) / L * 1.3, ex = (b[0] - a[0]) / L * 1.3, ez = (b[1] - a[1]) / L * 1.3;
      deck.quadUp([a[0] - nx - ex * 0.5, 0.42, a[1] - nz - ez * 0.5], [a[0] + nx - ex * 0.5, 0.42, a[1] + nz - ez * 0.5], [b[0] + nx + ex * 0.5, 0.42, b[1] + nz + ez * 0.5], [b[0] - nx + ex * 0.5, 0.42, b[1] - nz + ez * 0.5], [0, 0, 2.6 / 2, L / 2]);
      for (let d = 0.5; d < L; d += 4.5) for (const sd of [-1, 1]) PAINT.cyl(lerp(a[0], b[0], d / L) + nx * sd * 0.92, -2.6, lerp(a[1], b[1], d / L) + nz * sd * 0.92, 0.13, 3.5, pile);
      PAINT.box((a[0] + b[0]) / 2, 0.3, (a[1] + b[1]) / 2, 2.6, 0.22, L + 1.3, hdgOf(a, b) * D2R, col(0x5d4a38));
    }
  }
  deck.mesh(std({ map: TX.wood, roughness: 0.9, side: DS }), { cast: true });
  const HULL = [0xf4f4f0, 0xf4f4f0, 0x1d2b45, 0xe9e1cf], white = col(0xf6f6f2), glassC = col(0x1b2630);
  for (const bt of D.boats) {
    const [x, z, h, L, sail, ci] = bt, f = fwd(h), r = rightOf(h), B = L * 0.3, wl = WATER_Y, dk = wl + 0.85, hc = col(HULL[ci % HULL.length]);
    const W = (lx, y, lz) => [x + r[0] * lx + f[0] * lz, y, z + r[1] * lx + f[1] * lz];
    const st = [-0.5, -0.25, 0.1, 0.32, 0.5].map(t => ({ z: t * L, b: t < 0.1 ? B / 2 * (0.86 + 0.14 * (t + 0.5) / 0.6) : B / 2 * Math.max(0, 1 - Math.pow((t - 0.1) / 0.4, 1.6)) }));
    for (let i = 0; i + 1 < st.length; i++) { const a = st[i], b = st[i + 1]; for (const sd of [-1, 1]) { PAINT.quad(W(sd * a.b, dk, a.z), W(sd * b.b, dk, b.z), W(sd * b.b * 0.72, wl - 0.25, b.z), W(sd * a.b * 0.72, wl - 0.25, a.z), hc); } PAINT.quad(W(-a.b, dk, a.z), W(a.b, dk, a.z), W(b.b, dk, b.z), W(-b.b, dk, b.z), col(0xd9d6cc)); }
    PAINT.quad(W(-st[0].b, dk, st[0].z), W(st[0].b, dk, st[0].z), W(st[0].b * 0.72, wl - 0.25, st[0].z), W(-st[0].b * 0.72, wl - 0.25, st[0].z), hc);
    const ry = h * D2R, c0 = W(0, dk + 0.5, -L * 0.08);
    PAINT.box(c0[0], c0[1], c0[2], B * 0.62, 1.0, L * 0.36, ry, white); PAINT.box(c0[0], c0[1] + 0.18, c0[2], B * 0.64, 0.3, L * 0.3, ry, glassC);
    if (sail) { const m0 = W(0, dk, L * 0.08); METAL.cyl(m0[0], m0[1], m0[2], 0.06, L * 1.25, steel, 0.04); const bm = W(0, dk + 1.5, -L * 0.14); METAL.box(bm[0], bm[1], bm[2], 0.07, 0.07, L * 0.44, ry, steel); PAINT.box(bm[0], bm[1] + 0.14, bm[2], 0.2, 0.2, L * 0.4, ry, col(0x2a4b7c)); }
    else { const fb = W(0, dk + 1.25, -L * 0.1); PAINT.box(fb[0], fb[1], fb[2], B * 0.5, 0.5, L * 0.2, ry, white); }
  }
}

// ----------------------------------------------------------------------------- parked cars
{
  const by = [[], [], [], []]; for (const c of D.cars) by[c[3]].push(c);
  by.forEach((list, ti) => {
    if (!list.length) return; const cg = carGeometry(CAR_TYPES[ti], 0), n = list.length;
    const pm = new THREE.InstancedMesh(cg.paint, carPaintMat, n), dm = new THREE.InstancedMesh(cg.low, carDetailMat, n), gm = new THREE.InstancedMesh(cg.glass, carGlassMat, n), sm = new THREE.InstancedMesh(cg.proxy, carProxyMat, n), am = new THREE.InstancedMesh(carAOGeo(cg), carAOMat, n);
    const inst = list.map(c => ({ x: c[0], z: c[1], c: col(CAR_COLORS[c[4] % CAR_COLORS.length]), m: mtx(c[0], 0, c[1], c[2] * D2R) }));
    list.forEach((c, i) => {      // each one is three round obstacles in a row, which know whose they are: a parked car that is run into hard is shoved out of its place (70_traffic.js: wake)
      const f = fwd(c[2]), pk = { ti, pi: c[4] % CAR_COLORS.length, x: c[0], z: c[1], h: c[2], it: inst[i], ob: [], out: null };
      for (const o of [-1.25, 0, 1.25]) { const ob = { x: c[0] + f[0] * o, z: c[1] + f[1] * o, r: 1.0, pk }; pk.ob.push(ob); OBST.push(ob); }
    });
    for (const m of [pm, dm, gm]) { m.castShadow = false; m.receiveShadow = true; world.add(m); }
    sm.castShadow = true; world.add(sm); am.renderOrder = 2; world.add(am);
    // up close a parked car is drawn in full; farther off it is a few boxes in its colour (the stand-in that casts its shadow), and far away nothing
    const fm = new THREE.InstancedMesh(cg.proxy, carPaintMat, n); world.add(fm);
    SQ.add([pm, dm, gm, am], inst, pm, 110); SQ.add([sm], inst, null, 110); SQ.add([fm], inst, fm, 560, 110);
  });
}

// ----------------------------------------------------------------------------- finalize merged batches
const glowMat = std({ vertexColors: true, roughness: 0.35, emissive: 0xffe6b8, emissiveIntensity: 0 });
NIGHT.hooks.push(t => { glowMat.emissiveIntensity = t.night >= 1 ? 3.2 : t.night > 0 ? 1.6 : 0; }); litWave(glowMat, { flash: 1.3 });   // lamps strike bright, then settle
PAINT.mesh(std({ vertexColors: true, roughness: 0.82, side: DS })); METAL.mesh(std({ vertexColors: true, roughness: 0.42, metalness: 0.78, side: DS })); GLOW.mesh(glowMat, { cast: false });
TS.qb.mesh(TS.mat, { cast: true }); TS.back.mesh(TS.backMat, { cast: false });
{
  const tex = texFrom(SGN.c, { aniso: 8 });
  SGN.qb.mesh(std({ map: tex, alphaTest: 0.4, roughness: 0.6 }), { cast: false });
  const lm = std({ map: tex, alphaTest: 0.4, roughness: 0.55, emissiveMap: tex, emissive: new THREE.Color(1, 1, 1), emissiveIntensity: 0 }); SGN.lit.mesh(lm, { cast: false });
  NIGHT.hooks.push(t => { lm.emissiveIntensity = t.night >= 1 ? 0.85 : t.night > 0 ? 0.35 : 0; }); litWave(lm);
  DEC.qb.mesh(MT.decal, { order: 2 });
  const pc = mkCanvas(128, 128), g = pc.getContext('2d'), gr = g.createRadialGradient(64, 64, 0, 64, 64, 64); gr.addColorStop(0, 'rgba(255,255,255,0.9)'); gr.addColorStop(0.25, 'rgba(255,255,255,0.5)'); gr.addColorStop(0.6, 'rgba(255,255,255,0.14)'); gr.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = gr; g.fillRect(0, 0, 128, 128);
  const pm = new THREE.MeshBasicMaterial({ map: new THREE.CanvasTexture(pc), transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, fog: false, color: 0xffd9a0, opacity: 0.5 });
  litWave(pm, { alpha: true });
  const pmesh = POOLS.mesh(pm, { receive: false, order: 3 }); if (pmesh) { pmesh.visible = false; NIGHT.hooks.push(t => { pmesh.visible = t.night > 0; pm.opacity = t.night >= 1 ? 0.95 : 0.3; }); }
  const hg = new THREE.BufferGeometry(); hg.setAttribute('position', new THREE.Float32BufferAttribute(HALOS, 3));
  const halo = new THREE.Points(hg, new THREE.PointsMaterial({ map: new THREE.CanvasTexture(pc), size: 3.2, sizeAttenuation: true, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, fog: false, color: 0xffe2b4 })); halo.visible = false; halo.frustumCulled = false; world.add(halo); litWave(halo.material, { alpha: true }); POOLS.halo = halo;   // (kept: a lamp that is knocked down goes dark, 56_wreck.js)
  NIGHT.hooks.push(t => { halo.visible = t.night > 0; halo.material.opacity = t.night >= 1 ? 1 : 0.5; });
}
