// =====================================================================================
// The menu as a thing one holds: two leaves that open, or a single card, a little bent as paper is, printed on both sides by PRINT (87_print.js).
//   const M = new MENUCARD(poi)       M.G: a THREE.Group, the middle of the open menu at 0, 0, 0, its upper edge up (y), the side one reads toward +z. In meters, right-handed as rooms are
//   M.open(k)                         0 shut (its cover to the front), 1 open. M.w, M.h: how wide and high it is when it is open
//   M.hit(raycaster)                  the line of the card under a ray: { item, page, ... } (PRINT.menu(...).hits) or null
//   M.point(hit, u, v)                a point of that line on the paper (u, v: 0 to 1, from its top left), in the space of G
//   M.over(hit or null)               the line that is looked at just now
//   M.tick(item, yes)                 a pencil tick beside a dish; M.free()
// =====================================================================================
class MENUCARD {
  constructor(p) {
    const sharp = m => { m.onBeforeCompile = sh => { withGU(sh); sh.fragmentShader = sh.fragmentShader.replace('#include <map_fragment>', 'vec4 texelColor = mapTexelToLinear( texture2D( map, vUv, -0.8 ) ); diffuseColor *= texelColor;'); }; m.customProgramCacheKey = () => 'menu'; };      // (small print: read from a finer picture than the graphics card would take by itself)
    const D = this.D = PRINT.menu(p); this.G = new THREE.Group(); this.fold = D.form === 'fold'; this.one = D.w; this.h = D.h; this.w = this.fold ? D.w * 2 : D.w; this.k = 1; this.leaves = []; this.kept = []; this.ticks = new Map();
    const tex = c => { const t = texFrom(c, { aniso: 8 }); t.generateMipmaps = true; t.minFilter = THREE.LinearMipmapLinearFilter; this.kept.push(t); return t; }, mat = c => { const t = tex(c), m = new THREE.MeshStandardMaterial({ map: t, roughness: D.stiff === 'gloss' ? 0.32 : D.stiff === 'wood' ? 0.6 : 0.82, metalness: 0, emissive: 0xffffff, emissiveMap: t, emissiveIntensity: 0.16 }); sharp(m); this.kept.push(m); return m; };
    // a leaf: a sheet of n strips across; front: the side one reads, back: the other
    const leaf = (front, back, dir) => {
      const n = 16, g = [0, 1].map(s => { const b = new THREE.BufferGeometry(), ix = []; b.setAttribute('position', new THREE.BufferAttribute(new Float32Array((n + 1) * 6), 3)); b.setAttribute('normal', new THREE.BufferAttribute(new Float32Array((n + 1) * 6), 3)); const uv = new Float32Array((n + 1) * 4); for (let i = 0; i <= n; i++) { const u = i / n, x = dir >= 0 ? (s ? 1 - u : u) : (s ? u : 1 - u); uv.set([x, 1, x, 0], i * 4); if (i < n) { const a = i * 2; if ((dir >= 0) !== !!s) ix.push(a, a + 1, a + 2, a + 1, a + 3, a + 2); else ix.push(a, a + 2, a + 1, a + 1, a + 2, a + 3); } } b.setAttribute('uv', new THREE.BufferAttribute(uv, 2)); b.setIndex(ix); this.kept.push(b); return b; });
      const m = [new THREE.Mesh(g[0], mat(front)), new THREE.Mesh(g[1], mat(back))]; for (const q of m) { q.frustumCulled = false; q.castShadow = true; q.receiveShadow = true; this.G.add(q); } const L = { n, dir, g, m, x: new Float32Array(n + 1), z: new Float32Array(n + 1), a: new Float32Array(n + 1) }; this.leaves.push(L); return L;
    };
    const P = D.pages; if (this.fold) { leaf(P[2], P[3], 1); leaf(P[1], P[0], -1); this.page = { 1: this.leaves[1], 2: this.leaves[0] }; } else { leaf(P[0], P[1], 0); this.page = { 0: this.leaves[0] }; } this.thick = D.stiff === 'wood' ? 0.0035 : D.stiff === 'gloss' ? 0.0008 : 0.0005;
    // the pencil: a tick, and the soft band over the line that is looked at
    const tk = mkCanvas(96, 96), q = tk.getContext('2d'); q.lineCap = q.lineJoin = 'round'; const ink = D.colors.paper && parseInt(D.colors.paper.slice(1, 3), 16) < 90 ? 'rgba(240,226,190,' : 'rgba(38,44,64,'; for (let i = 0; i < 5; i++) { q.strokeStyle = ink + (0.30 + 0.12 * i) + ')'; q.lineWidth = 9 - i * 1.4; q.beginPath(); q.moveTo(16 + i * 0.7, 52 - i * 0.4); q.quadraticCurveTo(30, 62, 37, 78 - i); q.quadraticCurveTo(50, 44, 84 - i * 0.8, 14 + i * 0.6); q.stroke(); }
    const bd = mkCanvas(128, 32), r = bd.getContext('2d'); for (let y = 0; y < 32; y++) for (let x = 0; x < 128; x++) { const a = Math.min(1, x / 10, (127 - x) / 10) * Math.min(1, y / 6, (31 - y) / 6); r.fillStyle = 'rgba(255,255,255,' + (a * a * (3 - 2 * a)).toFixed(3) + ')'; r.fillRect(x, y, 1, 1); }
    const flat = (c, color, o) => { const m = new THREE.MeshBasicMaterial({ map: tex(c), color, transparent: true, opacity: o, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -4, polygonOffsetUnits: -4, toneMapped: true }); this.kept.push(m); return m; }; this.mTick = flat(tk, 0xffffff, 0.92); this.mBand = flat(bd, C(parseInt(D.colors.acc.slice(1), 16)), 0.17); this.band = this.patch(this.mBand); this.band.visible = false; this.at = null; this.open(1);
  }
  // a piece of paper that lies on a page: 12 strips, laid on by lay()
  patch(mat) { const n = 12, g = new THREE.BufferGeometry(), uv = [], ix = []; g.setAttribute('position', new THREE.BufferAttribute(new Float32Array((n + 1) * 6), 3)); for (let i = 0; i <= n; i++) { uv.push(i / n, 1, i / n, 0); if (i < n) { const a = i * 2; ix.push(a, a + 1, a + 2, a + 1, a + 3, a + 2); } } g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); g.setIndex(ix); this.kept.push(g); const m = new THREE.Mesh(g, mat); m.frustumCulled = false; m.renderOrder = 4; this.G.add(m); return m; }
  lay(m, h) { const A = m.geometry.attributes.position, n = 12; for (let i = 0; i <= n; i++) for (const v of [0, 1]) { const p = this.on(h.page, h.x + h.w * i / n, h.y + h.h * v, 0.0009); A.setXYZ(i * 2 + v, p[0], p[1], p[2]); } A.needsUpdate = true; m.box = h; }
  // a point of a page (x, y: 0 to 1 from its top left), off the paper by so much
  on(page, x, y, off = 0) { const L = this.page[page], u = L.dir < 0 ? 1 - x : x, f = u * L.n, i = Math.min(L.n - 1, Math.max(0, Math.floor(f))), t = f - i, X = lerp(L.x[i], L.x[i + 1], t), Z = lerp(L.z[i], L.z[i + 1], t), a = lerp(L.a[i], L.a[i + 1], t); return [X - Math.sin(a) * off * (L.dir < 0 ? -1 : 1), this.h * (0.5 - y), Z + Math.cos(a) * off * (L.turned ? -1 : 1)]; }
  open(k) {                        // bends the leaves. A leaf goes out from the fold (x = 0) in small steps, each a little less steep than the one before
    this.k = k; const w = this.one, d = this.thick; for (const L of this.leaves) {
      const n = L.n, st = w / n; let x = L.dir ? 0 : -w / 2, z = 0; const turn = L.dir < 0 ? (1 - k) * Math.PI : 0, up = L.dir ? 0.42 : 0; L.turned = L.dir < 0 && k < 0.5; for (let i = 0; i <= n; i++) {
        const u = i / n, bend = L.dir ? up * k * Math.pow(1 - u, 2.2) + 0.10 * k - 0.05 * u : (u - 0.5) * -0.16, a = L.dir < 0 ? Math.PI - turn - bend + (1 - k) * 0.012 : bend; if (i) { x += Math.cos(L.last) * st; z += Math.sin(L.last) * st; } else { x = L.dir ? 0 : -w / 2; z = L.dir ? 0 : 0.0; } L.last = a; L.x[i] = x; L.z[i] = z; L.a[i] = L.dir < 0 ? a - Math.PI : a;
      }
      if (!L.dir) { const m = L.z[n >> 1]; for (let i = 0; i <= n; i++) L.z[i] -= m; } const s = L.dir < 0 ? -1 : 1;
      for (let q = 0; q < 2; q++) { const P = L.g[q].attributes.position, N = L.g[q].attributes.normal, o = q ? -1 : 1; for (let i = 0; i <= n; i++) { const b = L.dir < 0 ? L.a[i] + Math.PI : L.a[i], nx = -Math.sin(b) * s * (L.dir < 0 ? 1 : 1), nz = Math.cos(b) * s, e = o * d * 0.5; for (const v of [0, 1]) { P.setXYZ(i * 2 + v, L.x[i] + nx * e, this.h * (0.5 - v), L.z[i] + nz * e); N.setXYZ(i * 2 + v, nx * o, 0, nz * o); } } P.needsUpdate = N.needsUpdate = true; }
    } for (const m of [this.band, ...this.ticks.values()]) if (m.box) this.lay(m, m.box); return this;
  }
  hit(ray) { let b = null; for (const i in this.page) { const L = this.page[i], h = ray.intersectObject(L.m[0], false)[0]; if (h && (!b || h.distance < b.d)) b = { d: h.distance, page: +i, x: h.uv.x, y: 1 - h.uv.y }; } if (!b) return null; return this.D.hits.find(q => q.page === b.page && b.x > q.x && b.x < q.x + q.w && b.y > q.y && b.y < q.y + q.h) || null; }
  of(item) { return this.D.hits.find(q => q.item === item); }
  point(h, u = 0.5, v = 1) { return this.on(h.page, h.x + h.w * u, h.y + h.h * v, 0.004); }
  over(h) { this.at = h || null; this.band.visible = !!h; if (h) this.lay(this.band, h); }
  tick(item, yes) { let m = this.ticks.get(item); if (!yes) { if (m) m.visible = false; return; } const h = this.of(item); if (!h) return; if (!m) { m = this.patch(this.mTick); this.ticks.set(item, m); } m.visible = true; const a = this.h / this.one, s = 0.075; this.lay(m, { page: h.page, x: Math.max(0.002, h.x - s * 0.62), y: h.y + h.h * 0.02, w: s, h: s / a }); }
  free() { if (this.G.parent) this.G.parent.remove(this.G); for (const o of this.kept) o.dispose(); }
}
