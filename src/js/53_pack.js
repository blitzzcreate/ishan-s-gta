// =====================================================================================
// What comes with the page for the rooms behind the shop doors (src/data/rooms/, made by tools/rooms): found in the page, taken apart when it is wanted, and let go again.
// A pack is a room, a thing that stands in rooms, or a surface. What is in one: tools/rooms/README.md. They stand behind the game's script, so the game starts while they are still on
// their way. Taking them apart happens next door, in a worker (or here, where there is none to be had).
//   PACKS.on             whether this browser can do it at all. If not, there are no rooms, and nobody misses them
//   PACKS.there          a promise: the end of the page has arrived
//   PACKS.has(name)      'room_cafe', 'prop_chair_wood', 'mat_oak'
//   PACKS.get(name)      -> promise of what is in it, with all it needs beside it (.with: name -> pack). Whoever asks for the same one shares it
//   PACKS.drop(name)     one user less; when the last one has gone, so has the pack
// =====================================================================================
const PACKS = (() => {
  const on = HDR_OK && !TEST.norooms && typeof DecompressionStream === 'function' && typeof createImageBitmap === 'function' && (() => { try { new DecompressionStream('deflate-raw'); return true; } catch (e) { return false; } })();
  const there = new Promise(f => { if (document.readyState !== 'loading') f(); else document.addEventListener('DOMContentLoaded', () => f()); }), kept = new Map(), tag = name => document.getElementById('pack:' + name);

  // ---- what the worker does. It stands alone: nothing in here may use anything of the page
  function shop() {
    // a row of numbers as it is written: [type, where, how many things, numbers to each]. Every number is the difference from the one before, so that they are small; those of 16 bits come as all low bytes, then all high ones
    function run(b, [t, at, n, per]) {
      const N = n * per; if (t === 'tri') { const o = new Uint16Array(N); let hi = 0; for (let k = 0; k < N; k++) { const c = b[at + k] | b[at + N + k] << 8; o[k] = hi - c; if (!c) hi++; } return o; }      // (corners come in the order in which triangles first use them: how far below the highest so far)
      const two = t[1] !== '8', o = new ({ u8: Uint8Array, i8: Int8Array, u16: Uint16Array, i16: Int16Array, f16: Uint16Array })[t](N);
      for (let c = 0, k = at; c < per; c++) for (let i = 0, v = 0, q = c; i < n; i++, k++, q += per) { const z = two ? b[k] | b[k + N] << 8 : b[k]; o[q] = v += (z >>> 1) ^ -(z & 1); }
      return o;
    }
    // where the points of a mesh lie in the light map: it is cut into pieces that lie flat, each as seen along one axis (0: x, 1: up, 2: z). pc: the piece of each point, pt: of each piece the axis, its place and its size in dots. The edge of a piece lies on the middle of its outermost dots
    function lay(b, m, p) {
      const c = run(b, m.pc), t = run(b, m.pt), n = c.length, e = new Int32Array(m.pt[2] * 4), A = [2, 1, 0, 2, 0, 1], L = new Uint16Array(n * 2); for (let i = 0; i < e.length; i++) e[i] = i & 2 ? -1 : 65536;
      for (let i = 0; i < n; i++) for (let j = 0, q = c[i]; j < 2; j++) { const v = p[i * 3 + A[t[q * 5] * 2 + j]], k = q * 4 + j; if (v < e[k]) e[k] = v; if (v > e[k + 2]) e[k + 2] = v; }
      m.rects = t.filter((_, i) => i % 5); for (let i = 0; i < n; i++) for (let j = 0, q = c[i]; j < 2; j++) { const v = p[i * 3 + A[t[q * 5] * 2 + j]], k = q * 4 + j; L[i * 2 + j] = Math.round(65535 * (t[q * 5 + 1 + j] + 0.5 + (v - e[k]) / (e[k + 2] - e[k] || 1) * (t[q * 5 + 3 + j] - 1)) / m.dots[j]); }
      return L;
    }
    // the light map of one set, put together (it is taken apart in tools/rooms/bake.py): on each piece a few points are spread evenly from edge to edge, how bright it is there (y: 64ths of a stop) and of what color (k: red and blue against the whole, 32nds of a stop); the picture f says how each dot differs from what lies between
    // them: (dot / 128) squared (in color for the lamps). A copy of a prop has one point for all of it. Out comes what a white surface gives off, three numbers of nine bits with one exponent (RGB9_E5)
    const T = Float32Array.from({ length: 16384 }, (_, i) => 2 ** ((i - 8192) / 256)), F = new Float32Array(1), X = new Int32Array(F.buffer), spots = n => n < 6 ? 1 : Math.max(2, Math.floor((n - 1) / 12 + 0.5) + 1);
    function dots(img, W, H) { const c = typeof OffscreenCanvas === 'function' ? new OffscreenCanvas(W, H) : Object.assign(document.createElement('canvas'), { width: W, height: H }), g = c.getContext('2d', { willReadFrequently: true }); g.drawImage(img, 0, 0); return g.getImageData(0, 0, W, H).data; }
    function blend(W, H, Y, K, f, rects, copies) {
      const map = new Uint32Array(W * H), a = new Float32Array(256), r = new Float32Array(256), b = new Float32Array(256); let at = 0;
      for (let p = 0, n = rects.length + copies.length; p < n; p += 4) {
        const one = p >= rects.length, q = one ? copies : rects, i = one ? p - rects.length : p, x0 = q[i], y0 = q[i + 1], w = q[i + 2], h = q[i + 3], nu = one ? 1 : spots(w), nv = one ? 1 : spots(h), du = nu > 1 ? (nu - 1) / (w - 1) : 0, dv = nv > 1 ? (nv - 1) / (h - 1) : 0;
        for (let j = 0; j < h; j++) {
          const v = j * dv, j0 = nv > 1 ? Math.min(nv - 2, Math.floor(v)) : 0, fv = v - j0; for (let k = 0; k < nu; k++) { const s = at + j0 * nu + k, t = nv > 1 ? s + nu : s; a[k] = (Y[s] + (Y[t] - Y[s]) * fv) * 4 + 8192; r[k] = (K[s * 2] + (K[t * 2] - K[s * 2]) * fv) * 8 + 8192; b[k] = (K[s * 2 + 1] + (K[t * 2 + 1] - K[s * 2 + 1]) * fv) * 8 + 8192; }
          for (let k = 0, o = (y0 + j) * W + x0; k < w; k++, o++) {
            const u = k * du, i0 = nu > 1 ? Math.min(nu - 2, u | 0) : 0, i1 = nu > 1 ? i0 + 1 : 0, fu = u - i0, d = o * 4, e = T[Math.max(0, a[i0] + (a[i1] - a[i0]) * fu + 0.5 | 0)] / 16384, cr = T[r[i0] + (r[i1] - r[i0]) * fu + 0.5 | 0], cb = T[b[i0] + (b[i1] - b[i0]) * fu + 0.5 | 0], R = cr * e * f[d] * f[d], B = cb * e * f[d + 2] * f[d + 2], G = Math.max(0, 1 - 0.2126 * cr - 0.0722 * cb) / 0.7152 * e * f[d + 1] * f[d + 1];
            F[0] = Math.max(R, G, B); let x = (X[0] >> 23 & 255) - 126; if (x < -15) continue; if (x > 16) x = 16; const m = T[8192 + (9 - x) * 256]; map[o] = (Math.min(511, R * m + 0.5) | Math.min(511, G * m + 0.5) << 9 | Math.min(511, B * m + 0.5) << 18 | x + 15 << 27) >>> 0;
          }
        } at += nu * nv;
      } return map;
    }
    // a mesh the way the graphics card wants it: P four numbers to a corner (the fourth: which of its materials, and its tone), N two, U and L two
    function mesh(b, m) {
      const n = m.p[2], p = run(b, m.p), P = new Uint16Array(n * 4), mi = m.mi && run(b, m.mi), tone = m.tone && run(b, m.tone), k = [65535, 65535, 65535, 0, 0, 0];
      for (let i = 0; i < n; i++) { for (let c = 0; c < 3; c++) { const v = P[i * 4 + c] = p[i * 3 + c]; if (v < k[c]) k[c] = v; if (v > k[c + 3]) k[c + 3] = v; } P[i * 4 + 3] = (mi ? mi[i] : 0) | (tone ? tone[i] : 255) << 8; }
      const q = run(b, m.n), N = q instanceof Int16Array ? q : Int16Array.from(q, v => Math.round(v / 127 * 32767)); m.P = P; m.N = N; m.U = m.uv ? run(b, m.uv) : new Uint16Array(n * 2); m.L = m.pc ? lay(b, m, p) : m.lm ? run(b, m.lm) : null; m.I = run(b, m.tri); m.n = n; m.t = m.tri[2] / 3;
      m.box = k.map((v, i) => m.at[i % 3] + m.step * v); for (const w of ['p', 'mi', 'tone', 'uv', 'lm', 'pc', 'pt', 'tri']) delete m[w]; return m;
    }
    // a pack is text in the page: its length, a colon, and 13 bits to every two of 91 letters (text91 in tools/build.py); the bench writes base64
    const D = new Uint8Array(128); for (let c = 33, i = 0; c < 127; c++) if (c !== 34 && c !== 60 && c !== 92) D[c] = i++;
    function bytes(s) {
      const c = s.slice(0, 12).indexOf(':'); if (c < 0) { const b = atob(s), o = new Uint8Array(b.length); for (let i = 0; i < o.length; i++) o[i] = b.charCodeAt(i); return o; }
      const n = +s.slice(0, c), o = new Uint8Array(n); for (let i = c + 1, j = 0, v = 0, k = 0; j < n; i += 2) { v = v << 13 | D[s.charCodeAt(i)] * 91 + D[s.charCodeAt(i + 1)]; k += 13; while (k >= 8 && j < n) { k -= 8; o[j++] = v >> k & 255; } v &= (1 << k) - 1; } return o;
    }
    async function take(text) {
      const f = bytes(text), v = new DataView(f.buffer); if (v.getUint32(0, true) !== 0x31305052) throw new Error('not a pack');
      const z = v.getUint32(4, true), raw = new Uint8Array(await new Response(new Blob([f.subarray(8, 8 + z)]).stream().pipeThrough(new DecompressionStream('deflate-raw'))).arrayBuffer()), j = new DataView(raw.buffer).getUint32(0, true), o = JSON.parse(new TextDecoder().decode(raw.subarray(4, 4 + j))), b = raw.subarray(4 + j), move = [];
      const keep = a => { move.push(a.buffer); return a; }, all = L => { for (const m of L || []) { mesh(b, m); keep(m.P); keep(m.N); keep(m.U); if (m.L) keep(m.L); keep(m.I); } }; all(o.meshes); for (const k in o.made || {}) all(o.made[k].meshes);
      if (o.light) for (const k in o.light.sets) { const s = o.light.sets[k]; for (const w of ['c', 'grid', 'cubes']) if (s[w]) s[w] = keep(run(b, s[w])); }
      o.pics = await Promise.all((o.pics || []).map(([codec, at, size]) => createImageBitmap(new Blob([f.subarray(8 + z + at, 8 + z + at + size)], { type: 'image/' + codec }), { premultiplyAlpha: 'none', colorSpaceConversion: 'none' })));
      const l = o.light; if (l && l.sets && l.sets.lamps.y) {      // (the pictures of the light are not needed any more after that: a dot of nothing takes their place, so that the numbers of the others hold)
        const rects = [].concat(...o.meshes.map(m => m.rects ? Array.from(m.rects) : [])), copies = [].concat(...o.copies.filter(c => c.lm).map(c => [c.lm[0] * l.w, c.lm[1] * l.h, c.lm[2] * l.w, c.lm[3] * l.h].map(Math.round)));
        for (const k in l.sets) { const s = l.sets[k]; s.map = keep(blend(l.w, l.h, run(b, s.y), run(b, s.k), dots(o.pics[s.f], l.w, l.h), rects, copies)); o.pics[s.f].close(); o.pics[s.f] = await createImageBitmap(new ImageData(1, 1)); for (const w of ['y', 'k', 'f']) delete s[w]; }
      }
      for (const m of o.meshes || []) delete m.rects; for (const k in o.made || {}) for (const m of o.made[k].meshes) delete m.rects; move.push(...o.pics); o.bytes = f.length; return [o, move];
    }
    return take;
  }
  let W = null, n = 0; const asked = new Map(), here = shop();
  function worker() {
    if (W !== null) return W; W = false; if (typeof Worker === 'undefined' || TEST.noworker) return W;
    try {
      const url = URL.createObjectURL(new Blob([`const take = ( ${shop} )(); onmessage = async e => { const [ id, text ] = e.data; try { const [ o, move ] = await take( text ); postMessage( [ id, o ], move ); } catch ( x ) { postMessage( [ id, null, String( x && x.message || x ) ] ); } };`], { type: 'text/javascript' })); W = new Worker(url); URL.revokeObjectURL(url);
      W.onmessage = e => { const [id, o, bad] = e.data, q = asked.get(id); if (!q) return; asked.delete(id); o ? q.ok(o) : q.no(new Error(bad)); };
      W.onerror = () => { W = false; for (const q of asked.values()) here(q.text).then(r => q.ok(r[0]), q.no); asked.clear(); };      // (it would not start: then here)
    } catch (e) { W = false; } return W;
  }
  function open(name) {
    const s = tag(name); if (!s) return Promise.reject(new Error('no pack "' + name + '"')); const text = s.textContent.trim(), w = worker(); if (!w) return here(text).then(r => r[0]);
    return new Promise((ok, no) => { const id = ++n; asked.set(id, { ok, no, text }); w.postMessage([id, text]); });
  }
  function get(name) {
    if (!on) return Promise.reject(new Error('no rooms here')); let q = kept.get(name); if (q) { q.n++; return q.p; }
    q = { n: 1, o: null }; kept.set(name, q); q.p = there.then(() => open(name)).then(o => { q.o = o; o.with = {}; const need = (o.need || []).filter(k => k !== name); return Promise.all(need.map(k => get(k).then(p => { o.with[k] = p; }, e => { if (window.TEST) console.log('DBG ' + name + ' needs ' + k + ': ' + e.message); }))).then(() => { if (!kept.has(name)) empty(o); if (o.fits) for (const c of o.copies) { const f = o.fits[c.p], q = o.with['prop_' + o.props[c.p]]; if (c.lm && f && q && q.fit !== f) delete c.lm; } return o; });      // (a room worked out with another shape of a prop: its dots of light do not fit this one, so its copies take the light of the air)
     });
    q.p.catch(() => { if (kept.get(name) === q) kept.delete(name); }); return q.p;
  }
  function empty(o) { for (const k in o.with) drop(k); o.with = {}; for (const f of o.gone || []) f(); o.gone = null; for (const b of o.pics || []) if (b && b.close) b.close(); o.pics = []; }      // (o.gone: what others made of it and want to clear away as well)
  function drop(name) { const q = kept.get(name); if (!q || --q.n > 0) return; kept.delete(name); if (q.o) empty(q.o); }
  return { on, there, has: name => !!tag(name), get, drop, open, names: () => [...document.querySelectorAll('script[id^="pack:"]')].map(s => s.id.slice(5)), kept };
})();
