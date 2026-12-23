// =====================================================================================
// The name over a front that can be entered, as one sees it from close by: letters that stand out from their board or from the wall. They are cut from the same writing as the flat ones there (wallSign, 40_buildings.js), which they cover.
//   SIGNWORK.build(o, Q, later)      o: the opening (37_places.js), o.sign: how its name is written, how large and how high up; it is put into the group of the front (Q.G: x to the right as seen from the street, y up, z toward the street). later(f): one piece of the work after the other
// Three trades again. On a board: letters of wood or metal, a finger thick. On the bare wall: boxes of sheet metal, a hand deep, with a face that shines after dark (lit: 'face'), or one closed in front and open behind, so that the wall shines round it (lit: 'halo'). And glass tubes bent along the edge of each letter (lit: 'neon').
// =====================================================================================
const SIGNWORK = (() => {
  const R = 150, KEEP = Math.cos(38 * D2R);      // R: how many dots the size of a letter is, on the canvas it is cut from; KEEP: an edge that turns by less than that is round
  // The outlines of what is written on a canvas (a few rows of dots at a time), as closed lines with the ink on their right, going by the page (y down): where they run between two dots is told by how dark each of the two is
  function* trace(A, W, H) {
    const next = new Map(), at = (x, y) => x < 0 || y < 0 || x >= W || y >= H ? 0 : A[(y * W + x) * 4 + 3], N = W + 1, e = (x, y, up) => ((y + 1) * (N + 1) + x + 1) * 2 + up, T = 127.5;
    for (let y = -1; y < H; y++) { if (y % 32 === 31) yield; for (let x = -1, a = 0, d = 0; x < W; x++) {
      const b = at(x + 1, y), c = at(x + 1, y + 1), k = (a > T ? 8 : 0) | (b > T ? 4 : 0) | (c > T ? 2 : 0) | (d > T ? 1 : 0);
      if (k && k < 15) {
        const t = e(x, y, 0), l = e(x, y, 1), r = e(x + 1, y, 1), u = e(x, y + 1, 0), mid = a + b + c + d > 4 * T;
        if (k === 1) next.set(l, u); else if (k === 2) next.set(u, r); else if (k === 3) next.set(l, r); else if (k === 4) next.set(r, t); else if (k === 6) next.set(u, t); else if (k === 7) next.set(l, t); else if (k === 8) next.set(t, l); else if (k === 9) next.set(t, u); else if (k === 11) next.set(t, r); else if (k === 12) next.set(r, l); else if (k === 13) next.set(r, u); else if (k === 14) next.set(u, l);
        else if (k === 5) { if (mid) { next.set(l, t); next.set(r, u); } else { next.set(r, t); next.set(l, u); } } else if (mid) { next.set(t, r); next.set(u, l); } else { next.set(t, l); next.set(u, r); }
      }
      a = b; d = c;
    } }
    yield;
    const spot = i => { const up = i & 1, q = i >> 1, y = Math.floor(q / (N + 1)) - 1, x = q % (N + 1) - 1, a = at(x, y), b = up ? at(x, y + 1) : at(x + 1, y), t = (T - a) / (b - a); return up ? [x, y + t] : [x + t, y]; }, out = [];
    while (next.size) { const s = next.keys().next().value, L = []; let q = s; do { const n = next.get(q); next.delete(q); L.push(spot(q)); q = n; } while (q !== s && q !== undefined); if (L.length > 5) out.push(L); }
    return out;
  }
  // no more corners than it takes to stay that near to the line
  function thin(L, near) {
    const n = L.length, keep = new Uint8Array(n); let far = 0, fd = 0; for (let i = 1; i < n; i++) { const d = Math.hypot(L[i][0] - L[0][0], L[i][1] - L[0][1]); if (d > fd) { fd = d; far = i; } } keep[0] = keep[far] = 1; const todo = [[0, far], [far, n]];
    while (todo.length) { const [a, b] = todo.pop(), p = L[a], q = L[b % n], dx = q[0] - p[0], dy = q[1] - p[1], l = Math.hypot(dx, dy) || 1; let m = 0, md = near; for (let i = a + 1; i < b; i++) { const d = Math.abs((L[i][0] - p[0]) * dy - (L[i][1] - p[1]) * dx) / l; if (d > md) { md = d; m = i; } } if (m) { keep[m] = 1; todo.push([a, m], [m, b]); } }
    return L.filter((q, i) => keep[i]);
  }
  const area = L => { let s = 0; L.forEach((p, i) => { const q = L[(i + 1) % L.length]; s += p[0] * q[1] - q[0] * p[1]; }); return s / 2; };
  const holdsIt = (L, p) => { let c = false; for (let i = 0, j = L.length - 1; i < L.length; j = i++) { const a = L[i], b = L[j]; if (a[1] > p[1] !== b[1] > p[1] && p[0] < (b[0] - a[0]) * (p[1] - a[1]) / (b[1] - a[1]) + a[0]) c = !c; } return c; };
  // A line of corners (m, y up, the ink on its left) -> for each of them the way out of the ink on both sides of it: one and the same where the edge is round
  function edges(L) {
    const n = L.length, D = L.map((p, i) => { const q = L[(i + 1) % n], x = q[0] - p[0], y = q[1] - p[1], l = Math.hypot(x, y) || 1; return [y / l, -x / l]; });
    return L.map((p, i) => { const a = D[(i + n - 1) % n], b = D[i], c = a[0] * b[0] + a[1] * b[1], x = a[0] + b[0], y = a[1] + b[1], l = Math.hypot(x, y) || 1, m = [x / l, y / l], k = Math.min(2, 1 / Math.max(0.3, Math.sqrt(Math.max(0, (1 + c) / 2)))); return { p, a: c > KEEP ? m : a, b: c > KEEP ? m : b, m: [m[0] * k, m[1] * k] }; });      // (m: where the edge comes to lie when it is moved in by one)
  }
  // The letters as bodies between z0 and z1. S: a batch for their sides, F: one for their faces; side, face: what color; cut: how much is taken off the edge in front
  function bodies(P, z0, z1, cut, S, side, F, face) {
    const outer = P.filter(L => area(L) > 0).map(L => ({ L, holes: [] })); for (const L of P) if (area(L) < 0) { const o = outer.filter(q => holdsIt(q.L, L[0])).sort((a, b) => area(a.L) - area(b.L))[0]; if (o) o.holes.push(L); }
    const wall = L => {
      const E = edges(L), n = E.length, z2 = z1 - cut; for (let i = 0; i < n; i++) {
        const u = E[i], v = E[(i + 1) % n], r = (B, x0, za, n0, m0, x1, n1, m1, zb, w) => { const s = Math.hypot(1, w), k = 1 / s, o = B.corner(x0[0], x0[1], za, n0[0] * k, n0[1] * k, w * k, side); B.corner(x1[0], x1[1], za, n1[0] * k, n1[1] * k, w * k, side); B.corner(x1[0] - m1[0], x1[1] - m1[1], zb, n1[0] * k, n1[1] * k, w * k, side); B.corner(x0[0] - m0[0], x0[1] - m0[1], zb, n0[0] * k, n0[1] * k, w * k, side); B.face(o, o + 1, o + 2); B.face(o, o + 2, o + 3); }, O = [0, 0], c = q => [q.m[0] * cut, q.m[1] * cut];
        r(S, u.p, z0, u.b, O, v.p, v.a, O, z2, 0); r(S, u.p, z2, u.b, c(u), v.p, v.a, c(v), z1, 1);
      }
      return E.map(q => new THREE.Vector2(q.p[0] - q.m[0] * cut, q.p[1] - q.m[1] * cut));
    };
    for (const q of outer) { const A = wall(q.L), H = q.holes.map(wall), all = A.concat(...H), o = F.p.length / 3; for (const v of all) F.corner(v.x, v.y, z1, 0, 0, 1, face); for (const t of THREE.ShapeUtils.triangulateShape(A, H)) { const [a, b, c] = t.map(i => all[i]), s = (b.x - a.x) * (c.y - a.y) - (c.x - a.x) * (b.y - a.y); if (s > 0) F.face(o + t[0], o + t[1], o + t[2]); else if (s < 0) F.face(o + t[0], o + t[2], o + t[1]); } }
  }
  const live = new Set(), glow = () => NIGHT.level >= 1 ? 1.0 : NIGHT.level > 0 ? 0.42 : 0, tune = s => { const k = glow(); for (const m of s.shine) m.emissiveIntensity = k * m.most; for (const m of s.fade) { m.opacity = k * m.most; m.visible = k > 0; } }; NIGHT.hooks.push(() => { for (const s of live) tune(s); });
  function build(o, Q, later) {
    const s = o.sign; if (!s || Q.gone) return; const G = new THREE.Group(), it = parts(o, s, G, Q), me = { shine: [], fade: [], free() { live.delete(me); } }; Q.sign = me; me.G = G; const on = () => { if (Q.gone) return; try { if (!it.next().done) later(on); } catch (e) { console.error(e); } }; later(on);
  }
  function* parts(o, s, G, Q) {
    const em = s.em, k = em / R, W = Math.ceil(s.w / k), H = Math.ceil(s.hh / k), c = mkCanvas(W, H), g = c.getContext('2d', { willReadFrequently: true }), wall = o.room.front.wall; g.fillStyle = '#000'; PLACES.write(g, s.lines, { x: W / 2, y: s.y0 / k, px: R, sub: s.sub, k: s.k, font: s.font, most: s.most / k }); yield;
    const I = g.getImageData(0, 0, W, H).data; yield; const L = (yield* trace(I, W, H)).filter(q => Math.abs(area(q)) > 12).map(q => thin(q, 0.42)).filter(q => q.length > 2).map(q => q.map(p => [(p[0] + 0.5 - W / 2) * k, (H / 2 - p[1] - 0.5) * k]).reverse()); yield;      // (and now with the ink on their left)
    const lit = s.lit, bare = !s.board, neon = lit === 'neon', S = new PB(bare ? 'pmetal' : 'gloss'), F = new PB('gloss'), ink = C(PLACES.hex(s.fg)), dark = s.side ? C(PLACES.hex(s.side)) : bare ? hashStr(o.id + 'side') < 0.55 ? C(0x23211f) : ink.clone().multiplyScalar(0.8) : ink.clone().multiplyScalar(0.72), me = Q.sign, z0 = wall + s.base + (bare ? lit === 'halo' ? 0.035 : 0.004 : s.push - 0.012), deep = s.deep || (bare ? 0.09 : 0.022), z1 = z0 + deep; S.as(bare ? 'pmetal' : 'gloss', 0.42); F.as('gloss', 0.38);
    G.position.set(0, s.y - o.up, 0);
    if (neon) { const T = new PB(), K = new PB('gloss'), z = wall + s.base + (bare ? 0.05 : s.push + 0.035); for (const q of L) { const E = edges(q), P = E.map(v => [v.p[0] - v.m[0] * 0.009, v.p[1] - v.m[1] * 0.009, z]); P.push(P[0]); T.pipe(P, 0.0065, C(0xffffff), 6); } K.as('gloss', 0.5); L.forEach(q => { for (let i = 0; i < q.length; i += Math.max(3, Math.floor(q.length / 3))) K.cyl(q[i][0], q[i][1], z - 0.03, 0.004, 0.012, C(0xdadfe2)); });
      const m = new THREE.MeshStandardMaterial({ color: ink.clone().lerp(C(0xffffff), 0.55), emissive: ink, emissiveIntensity: 0, roughness: 0.25 }); m.most = 5; me.shine.push(m); const t = T.mesh(m, { parent: G, cast: false }); t.receiveShadow = true; yield; const q = K.mesh(SHOPFRONT.solid(), { parent: G, cast: false }); if (q) q.receiveShadow = true;
    } else {
      bodies(L, z0, z1, Math.min(0.003, em * 0.008), S, dark, lit === 'face' ? F : S, lit === 'halo' ? dark : ink); yield;
      const a = S.mesh(SHOPFRONT.solid(), { parent: G }); if (a) a.castShadow = a.receiveShadow = true; yield;
      if (lit === 'face') { const m = std({ color: ink, emissive: ink, emissiveIntensity: 0, roughness: 0.38 }), b = F.mesh(m, { parent: G, cast: false }); m.most = bare ? 1.5 : 1.02; me.shine.push(m); if (b) b.receiveShadow = true; }
    }
    if (lit === 'halo' || neon) {      // the light it throws on the wall behind it
      const q = 6, w = Math.ceil((W + R) / q), h = Math.ceil((H + R) / q), b = mkCanvas(w, h), f = b.getContext('2d'); for (const [r, a] of [[0.30, 0.8], [0.10, 1]]) { f.save(); f.globalAlpha = a; f.shadowColor = '#fff'; f.shadowBlur = R / q * r * 2; f.shadowOffsetX = w * 2; f.drawImage(c, w * -2 + R / q / 2, R / q / 2, W / q, H / q); f.restore(); }
      const t = texFrom(b, { aniso: 4 }), hue = s.halo ? C(PLACES.hex(s.halo)) : neon ? ink : C(0xffe3b8), m = new THREE.MeshBasicMaterial({ ...ADDED, map: t, color: hue, opacity: 0 }), p = new THREE.Mesh(new THREE.PlaneGeometry((W + R) * k, (H + R) * k), m); p.position.z = wall + s.base + (bare ? 0.006 : s.push + 0.004); p.foil = t; p.renderOrder = 2; m.most = neon ? 0.5 : 0.9; me.fade.push(m); G.add(p);
    }
    Q.G.add(G); live.add(me); tune(me);
  }
  // the lettering of the places comes with the page, but after the game: when it is there, the flat signs that had to wait for it are written (SGN.again, 40_buildings.js)
  if (!TEST.nogate) {
    const come = () => { const L = new Set(Object.entries(TOWN_DATA).flatMap(([id, D]) => D.pois.map(p => ((PLACES.like(id, p) || {}).front || {}).sign)).filter(s => s && s.face).map(s => s.face)); L.add('josefinB'); Promise.all([...L].map(PRINT.load)).then(() => { PLACES.lettered = true; for (const id in TOWNS) TOWNS[id].x.SGN.again(); }); };
    TOWN_MADE.push(T => T.x.SGN.again()); if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', () => setTimeout(come)); else setTimeout(come);
  }
  return { build, trace, thin };
})();
