// =====================================================================================
// What comes with the page for the rooms behind the shop doors (src/data/rooms/, made by tools/rooms): found in the page, taken apart when it is wanted, and let go again.
// A pack is a room, a thing that stands in rooms, or a surface. What is in one: tools/rooms/README.md. They stand behind the game's script, so the game starts while they are still on
// their way. Taking them apart happens next door, in a worker (or here, where there is none to be had).
//   PACKS.on             whether this browser can do it at all. If not, there are no rooms, and nobody misses them
//   PACKS.come(name)     a promise: this one has arrived (or the page has ended without it). What is needed first stands first behind the script (tools/build.py): on a slow line the rest takes much longer
//   PACKS.text(name)     a promise of what stands there, or null (UNPACK.bytes makes bytes of it): letterings and pictures lie there as they are
//   PACKS.there          a promise: the end of the page has arrived
//   PACKS.has(name)      'room_cafe', 'prop_chair_wood', 'mat_oak'
//   PACKS.get(name)      -> promise of what is in it, with all it needs beside it (.with: name -> pack). Whoever asks for the same one shares it
//   PACKS.drop(name)     one user less; when the last one has gone, so has the pack
// =====================================================================================
const PACKS = (() => {
  const on = HDR_OK && !TEST.norooms && typeof DecompressionStream === 'function' && typeof createImageBitmap === 'function' && (() => { try { new DecompressionStream('deflate-raw'); return true; } catch (e) { return false; } })();
  const there = new Promise(f => { if (document.readyState !== 'loading') f(); else document.addEventListener('DOMContentLoaded', () => f()); }), kept = new Map(), tag = name => document.getElementById('pack:' + name);
  const come = name => new Promise(f => { const look = () => { const s = tag(name); if (s && s.nextSibling || document.readyState !== 'loading') f(); else setTimeout(look, 40); }; look(); }), text = name => come(name).then(() => { const s = tag(name); return s ? s.textContent.trim() : null; });

  // ---- what the worker does. It stands alone: nothing in here may use anything of the page
  function shop() {
    // a row of numbers as it is written: [type, where, how many things, numbers to each]. Every number is the difference from the one before, so that they are small (d8, d16: from a guess that unknit makes; they are not added up); those of 16 bits come as all low bytes, then all high ones
    function run(b, [t, at, n, per]) {
      const N = n * per; if (t === 'tri') { const o = new Uint16Array(N); let hi = 0; for (let k = 0; k < N; k++) { const c = b[at + k] | b[at + N + k] << 8; o[k] = hi - c; if (!c) hi++; } return o; }      // (corners come in the order in which triangles first use them: how far below the highest so far)
      const two = t[1] !== '8', o = new ({ u8: Uint8Array, i8: Int8Array, u16: Uint16Array, i16: Int16Array, f16: Uint16Array, d8: Int8Array, d16: Int16Array })[t](N);
      if (t[0] === 'd') { for (let c = 0, k = at; c < per; c++) for (let i = 0, q = c; i < n; i++, k++, q += per) { const z = two ? b[k] | b[k + N] << 8 : b[k]; o[q] = (z >>> 1) ^ -(z & 1); } return o; }
      for (let c = 0, k = at; c < per; c++) for (let i = 0, v = 0, q = c; i < n; i++, k++, q += per) { const z = two ? b[k] | b[k + N] << 8 : b[k]; o[q] = v += (z >>> 1) ^ -(z & 1); }
      return o;
    }
    // where the points of a mesh lie in the light map: it is cut into pieces that lie flat, each as seen along one axis (0: x, 1: up, 2: z). pc: the piece of each point, pt: of each piece the axis, its place and its size in dots. The edge of a piece lies on the middle of its outermost dots
    function lay(b, m, p, c = run(b, m.pc)) {
      const t = run(b, m.pt), n = c.length, e = new Int32Array(m.pt[2] * 4), A = [2, 1, 0, 2, 0, 1], L = new Uint16Array(n * 2); for (let i = 0; i < e.length; i++) e[i] = i & 2 ? -1 : 65536;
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
    // the shape of a mesh as knit() in tools/rooms/pack.py writes it. The triangles come so that each shares a side with the one before if it can (side: which one; third: the corner that is new to it, free: all three corners where none is shared, each as the distance from the next new number). Points that
    // stand at the same place share it (again: how many places back, 0: a new one). A new place is guessed from the triangle on the other side of the edge, as if both were halves of a parallelogram, and so is the place in the picture; what is written is how far off that was. Direction: from the point beside it, or
    // from the triangles around it. Piece of the light map and material are the same for a whole triangle, so only points that hang on to nothing yet say them. Everything must be worked out exactly as it is there
    function unknit(b, m) {
      const n = m.n, T = m.side[2], S = b.subarray(m.side[1], m.side[1] + T), third = run(b, m.third), free = run(b, m.free), again = run(b, m.again), dp = run(b, m.dp), dn = run(b, m.dn), dq = m.dq && run(b, m.dq), dt = m.dt && run(b, m.dt), dl = m.dl && run(b, m.dl), at = m.dm && m.dm[1], places = dp.length / 3;
      const I = new Uint16Array(T * 3), W = new Uint16Array(n), P = new Uint16Array(places * 3), N = new Int8Array(n * 2), Q = new Uint16Array(n * 2), pc = dl && new Uint16Array(n), mi = m.dm && new Uint8Array(n), tone = dt && new Uint8Array(n), first = new Int32Array(places).fill(-1), next = new Int32Array(T * 3), to = new Uint16Array(T * 3), q = [0, 0, 0];
      const beyond = (x, y) => { for (let k = first[x]; k >= 0; k = next[k]) if (to[k] === y) return k % 3 ? k - 1 : k + 2; return -1; }; let hi = 0, hp = 0, parts = 0, t3 = 0, f3 = 0, s = 0;
      for (let i = 0, o = 0; i < T; i++, o += 3) {
        if (S[i]) { q[0] = I[o - 3 + S[i] % 3]; q[1] = I[o - 4 + S[i]]; q[2] = hi - third[t3++] & 65535; } else for (let j = 0, h = hi; j < 3; j++) { const v = q[j] = h - free[f3++] & 65535; if (v >= h) h = v + 1; }
        for (let j = 0; j < 3; j++) {
          const v = q[j]; if (v < hi) continue; const x = q[(j + 1) % 3], y = q[(j + 2) % 3], kx = x < hi, ky = y < hi, near = ky ? y : kx ? x : v - 1, X = W[x], Y = W[y], v2 = v * 2, n2 = near * 2; hi = v + 1; let k = -1, w = again[v] & 65535;
          if (kx && ky) { k = beyond(Y, X); if (k < 0) k = beyond(X, Y); }
          if (w) w = hp - w; else { w = hp++; const w3 = w * 3, g = near < 0 ? -1 : W[near] * 3, O = k < 0 ? 0 : W[I[k]] * 3; for (let c = 0; c < 3; c++) P[w3 + c] = (k >= 0 ? P[X * 3 + c] + P[Y * 3 + c] - P[O + c] : g < 0 ? 0 : P[g + c]) + dp[w3 + c]; }
          W[v] = w; if (dq) { let u = near < 0 ? 0 : Q[n2], z = near < 0 ? 0 : Q[n2 + 1]; if (k >= 0) { const e = k - k % 3, a = I[e + (k + 1) % 3], c = I[e + (k + 2) % 3], O = I[k] * 2; if (a === y && c === x || a === x && c === y) { u = Q[x * 2] + Q[y * 2] - Q[O]; z = Q[x * 2 + 1] + Q[y * 2 + 1] - Q[O + 1]; } } Q[v2] = u + dq[v2]; Q[v2 + 1] = z + dq[v2 + 1]; }
          if (!(m.by & 1)) for (let c = 0; c < 2; c++) N[v2 + c] = (near < 0 ? 0 : N[n2 + c]) + dn[v2 + c]; if (tone) tone[v] = (near < 0 ? 255 : tone[near]) + dt[v];
          if (kx || ky) { if (pc) pc[v] = pc[near]; if (mi) mi[v] = mi[near]; } else { if (pc) pc[v] = dl[s] ? parts - dl[s] : parts++; if (mi) mi[v] = b[at + s]; s++; }
        }
        I[o] = q[0]; I[o + 1] = q[1]; I[o + 2] = q[2]; for (let j = 0; j < 3; j++) { const a = W[q[j]]; to[o + j] = W[q[(j + 1) % 3]]; next[o + j] = first[a]; first[a] = o + j; }
      }
      if (m.by & 1) {
        const D = new Float64Array(n * 3), e = new Float64Array(9), d = [0, 0, 0], top = m.by & 2 ? 63 : 127, M = m.by & 2 ? 63.5 : 127, guess = v => Math.max(-top, Math.min(top, Math.floor(v * M + 0.5))), angle = c => { const a = Math.abs(c), r = a < 1 ? Math.sqrt(1 - a) * (1.5707288 + a * (-0.2121144 + a * (0.074261 - 0.0187293 * a))) : 0; return c < 0 ? 3.14159265 - r : r; };
        for (let o = 0; o < T * 3; o += 3) {
          for (let j = 0; j < 3; j++) { const a = W[I[o + j]] * 3, c = W[I[o + (j + 1) % 3]] * 3; for (let k = 0; k < 3; k++) e[j * 3 + k] = P[c + k] - P[a + k]; d[j] = Math.sqrt(e[j * 3] * e[j * 3] + e[j * 3 + 1] * e[j * 3 + 1] + e[j * 3 + 2] * e[j * 3 + 2]); }
          let x = e[1] * e[5] - e[2] * e[4], y = e[2] * e[3] - e[0] * e[5], z = e[0] * e[4] - e[1] * e[3]; const l = Math.sqrt(x * x + y * y + z * z); if (!l) continue; x /= l; y /= l; z /= l;
          for (let j = 0; j < 3; j++) { const i = (j + 2) % 3, u = j * 3, v = i * 3, w = angle(-(e[u] * e[v] + e[u + 1] * e[v + 1] + e[u + 2] * e[v + 2]) / (d[j] * d[i])), s = I[o + j] * 3; D[s] += x * w; D[s + 1] += y * w; D[s + 2] += z * w; }
        }
        for (let i = 0; i < n; i++) { const x = D[i * 3], y = D[i * 3 + 1], l = Math.abs(x) + Math.abs(y) + Math.abs(D[i * 3 + 2]); let a = l > 1e-9 ? x / l : 0, c = l > 1e-9 ? y / l : 0; if (D[i * 3 + 2] < 0) { const s = (1 - Math.abs(c)) * (a >= 0 ? 1 : -1); c = (1 - Math.abs(a)) * (c >= 0 ? 1 : -1); a = s; } N[i * 2] = guess(a) + dn[i * 2]; N[i * 2 + 1] = guess(c) + dn[i * 2 + 1]; }
      }
      if (m.by & 2) for (let i = 0; i < n * 2; i++) N[i] = N[i] > 62 ? 127 : N[i] < -62 ? -127 : N[i] * 2;      // (what is dull has its directions half as fine)
      const p = new Uint16Array(n * 3); for (let i = 0; i < n; i++) for (let c = 0, w = W[i] * 3; c < 3; c++) p[i * 3 + c] = P[w + c]; return { p, N, Q, pc, mi, tone, I };
    }
    // the light in the air of a hall: only the points that lie in it are written (on: how many are missing, how many there, by turns), each as how bright its six sides are and one color for all of them, by how much they differ from the mean of its neighbors that were there before (thrift() in tools/rooms/bake.py). Out comes
    // what a room has: three colors to a side. The points beside them take the mean of their neighbors, two rows deep, so that no wall stands between light and nothing
    function wide(g, on, [nx, ny, nz], per) {
      const n = nx * ny * nz, o = new Uint8Array(n * 18), is = new Uint8Array(n), D = [1, -1, nx, -nx, nx * ny, -nx * ny], Q = new Int16Array(n * 8); let i = 0, j = 0;
      on.forEach((c, t) => {
        if (t & 1) for (let p = i; p < i + c; p++) {
          const a = p % nx && is[p - 1], u = (p / nx | 0) % ny && is[p - nx], z = p >= nx * ny && is[p - nx * ny], m = (a ? 1 : 0) + (u ? 1 : 0) + (z ? 1 : 0); is[p] = 1;
          if (per > 8) { for (let s = 0; s < 18; s++) o[p * 18 + s] = g[j++]; continue; }      // (as a room has them)
          for (let s = 0; s < 8; s++, j++) Q[p * 8 + s] = g[j] + (m ? Math.floor(((a ? Q[(p - 1) * 8 + s] : 0) + (u ? Q[(p - nx) * 8 + s] : 0) + (z ? Q[(p - nx * ny) * 8 + s] : 0)) / m + 0.5) : 0);
          const r = 2 ** (Q[p * 8 + 6] / 12), b = 2 ** (Q[p * 8 + 7] / 12), C = [r, Math.max(0, 1 - 0.2126 * r - 0.0722 * b) / 0.7152, b].map(v => Math.sqrt(v) * 4.25); for (let s = 0; s < 6; s++) for (let k = 0; k < 3; k++) o[p * 18 + s * 3 + k] = Math.min(255, Q[p * 8 + s] * C[k] + 0.5);
        } i += c;
      });
      for (let row = 2; row < 4; row++) for (let p = 0; p < n; p++) if (!is[p]) { const x = p % nx, y = (p / nx | 0) % ny, L = D.filter((d, k) => p + d >= 0 && p + d < n && is[p + d] && is[p + d] < row && (k > 1 || x + d >= 0 && x + d < nx) && (k < 2 || k > 3 || y + Math.sign(d) >= 0 && y + Math.sign(d) < ny)); if (!L.length) continue; is[p] = row; for (let s = 0; s < 18; s++) { let v = 0; for (const d of L) v += o[(p + d) * 18 + s]; o[p * 18 + s] = v / L.length + 0.5; } }
      return o;
    }
    // a mesh the way the graphics card wants it: P four numbers to a corner (the fourth: which of its materials, and its tone), N two, U and L two
    function mesh(b, m) {
      const w = m.side && unknit(b, m), n = w ? m.n : m.p[2], p = w ? w.p : run(b, m.p), P = new Uint16Array(n * 4), mi = w ? w.mi : m.mi && run(b, m.mi), tone = w ? w.tone : m.tone && run(b, m.tone), k = [65535, 65535, 65535, 0, 0, 0];
      for (let i = 0; i < n; i++) { for (let c = 0; c < 3; c++) { const v = P[i * 4 + c] = p[i * 3 + c]; if (v < k[c]) k[c] = v; if (v > k[c + 3]) k[c + 3] = v; } P[i * 4 + 3] = (mi ? mi[i] : 0) | (tone ? tone[i] : 255) << 8; }
      const q = w ? w.N : run(b, m.n), N = q instanceof Int16Array ? q : Int16Array.from(q, v => Math.round(v / 127 * 32767)); m.P = P; m.N = N; m.U = w ? w.Q : m.uv ? run(b, m.uv) : new Uint16Array(n * 2); m.L = w ? w.pc ? lay(b, m, p, w.pc) : null : m.pc ? lay(b, m, p) : m.lm ? run(b, m.lm) : null; m.I = w ? w.I : run(b, m.tri); m.n = n; m.t = m.I.length / 3;
      m.box = k.map((v, i) => m.at[i % 3] + m.step * v); for (const w of ['p', 'mi', 'tone', 'uv', 'lm', 'pc', 'pt', 'tri', 'side', 'third', 'free', 'again', 'dp', 'dn', 'dq', 'dt', 'dl', 'dm', 'by']) delete m[w]; return m;
    }
    // a pack is text in the page: its length, a semicolon, and 55 bits to every eight of 118 letters (text118 in tools/build.py); the bench writes base64
    const D = new Uint8Array(128); for (let c = 1, i = 0; c < 128; c++) if (![10, 11, 12, 13, 26, 28, 29, 30, 60].includes(c)) D[c] = i++;
    function bytes(s) {
      const c = s.slice(0, 12).indexOf(';'); if (c < 0) { const b = atob(s), o = new Uint8Array(b.length); for (let i = 0; i < o.length; i++) o[i] = b.charCodeAt(i); return o; }
      const n = +s.slice(0, c), o = new Uint8Array(n + 7), at = i => D[s.charCodeAt(i)]; for (let i = c + 1, j = 0, v = 0, k = 0; j < n; i += 8) {
        const h = ((at(i) * 118 + at(i + 1)) * 118 + at(i + 2)) * 118 + at(i + 3), l = ((at(i + 4) * 118 + at(i + 5)) * 118 + at(i + 6)) * 118 + at(i + 7), low = Math.imul(h, 193877776) + l | 0, high = Math.round((h * 193877776 + l - (low >>> 0)) / 4294967296);      // (the product is too long for a number: its low half comes out exactly, and with that the rest)
        v = v << 23 | high; for (k += 23; k > 7;) { k -= 8; o[j++] = v >> k; } v &= (1 << k) - 1; v = v << 16 | low >>> 16; for (k += 16; k > 7;) { k -= 8; o[j++] = v >> k; } v &= (1 << k) - 1; v = v << 16 | low & 65535; for (k += 16; k > 7;) { k -= 8; o[j++] = v >> k; } v &= (1 << k) - 1;
      }
      return o.subarray(0, n);
    }
    // numbers packed the way LZMA does it, with its three settings at nought and no header (tight in tools/build.py): what is in b from `at` on; size: how many bytes come out
    function unlzma(b, at, size) {
      const out = new Uint8Array(size), P = new Uint16Array(3142).fill(1024), M = -2147483648; let range = -1, code = 0, pos = 0, state = 0, r0 = 0, r1 = 0, r2 = 0, r3 = 0; at++; for (let i = 0; i < 4; i++) code = code << 8 | b[at++];
      const bit = i => { const p = P[i], m = Math.imul(range >>> 11, p); let v = 0; if ((code ^ M) < (m ^ M)) { range = m; P[i] = p + (2048 - p >> 5); } else { range = range - m | 0; code = code - m | 0; P[i] = p - (p >> 5); v = 1; } if (!(range & 0xff000000)) { code = code << 8 | b[at++]; range <<= 8; } return v; };
      const tree = (i, n) => { let m = 1; for (let k = 0; k < n; k++) m = m << 1 | bit(i + m); return m - (1 << n); }, back = (i, n) => { let m = 1, v = 0; for (let k = 0; k < n; k++) { const q = bit(i + m); m = m << 1 | q; v |= q << k; } return v; };
      const many = i => !bit(i) ? tree(i + 2, 3) : !bit(i + 1) ? 8 + tree(i + 130, 3) : 16 + tree(i + 258, 8);
      while (pos < size) {
        if (!bit(state << 4)) {      // one byte as it is; after a repeat it is told apart from the byte that would have come next
          let c = 1; if (state > 6) { let q = out[pos - r0 - 1]; do { const h = q >> 7 & 1; q <<= 1; const v = bit(2374 + (1 + h << 8) + c); c = c << 1 | v; if (h !== v) break; } while (c < 256); }
          while (c < 256) c = c << 1 | bit(2374 + c); out[pos++] = c; state = state < 4 ? 0 : state < 10 ? state - 3 : state - 6; continue;
        }
        let n; if (bit(192 + state)) {      // as far back as one of the last four times
          if (!bit(204 + state)) { if (!bit(240 + (state << 4))) { state = state < 7 ? 9 : 11; out[pos] = out[pos - r0 - 1]; pos++; continue; } }
          else { let d; if (!bit(216 + state)) d = r1; else { if (!bit(228 + state)) d = r2; else { d = r3; r3 = r2; } r2 = r1; } r1 = r0; r0 = d; }
          n = many(1860); state = state < 7 ? 8 : 11;
        } else {
          r3 = r2; r2 = r1; r1 = r0; n = many(1346); state = state < 7 ? 7 : 10; const t = tree(432 + (Math.min(n, 3) << 6), 6), k = (t >> 1) - 1; r0 = t < 4 ? t : (2 | t & 1) << k;
          if (t > 13) { let v = 0; for (let j = k - 4; j > 0; j--) { range >>>= 1; if ((code ^ M) >= (range ^ M)) { code = code - range | 0; v = v << 1 | 1; } else v <<= 1; if (!(range & 0xff000000)) { code = code << 8 | b[at++]; range <<= 8; } } r0 += (v << 4) + back(816, 4); } else if (t > 3) r0 += back(688 + r0 - t, k);
        }
        for (n += 2; n > 0 && pos < size; n--, pos++) out[pos] = out[pos - r0 - 1];
      }
      return out;
    }
    async function take(text) {
      const f = bytes(text), v = new DataView(f.buffer), is = v.getUint32(0, true); if (is !== 0x31305052 && is !== 0x32305052) throw new Error('not a pack');      // (RP01: deflated, as the files are; RP02: as the page has them)
      const at0 = is === 0x32305052 ? 12 : 8, z = v.getUint32(4, true), raw = at0 > 8 ? unlzma(f, 12, v.getUint32(8, true)) : new Uint8Array(await new Response(new Blob([f.subarray(8, 8 + z)]).stream().pipeThrough(new DecompressionStream('deflate-raw'))).arrayBuffer()), j = new DataView(raw.buffer).getUint32(0, true), o = JSON.parse(new TextDecoder().decode(raw.subarray(4, 4 + j))), b = raw.subarray(4 + j), move = [];
      const keep = a => { move.push(a.buffer); return a; }, all = L => { for (const m of L || []) { mesh(b, m); keep(m.P); keep(m.N); keep(m.U); if (m.L) keep(m.L); keep(m.I); } }; all(o.meshes); for (const k in o.made || {}) all(o.made[k].meshes);
      if (o.light) { const g = o.light.grid, on = g && g.on && run(b, g.on); if (on) delete g.on; for (const k in o.light.sets) { const s = o.light.sets[k]; for (const w of ['c', 'grid', 'cubes']) if (s[w]) { const a = run(b, s[w]); s[w] = keep(on && w === 'grid' ? wide(a, on, g.n, s[w][3]) : a); } } }
      for (const k in o.nums || {}) o.nums[k] = keep(run(b, o.nums[k]));      // (plain rows of numbers, by name: pic_mall)
      o.pics = await Promise.all((o.pics || []).map(([codec, at, size]) => createImageBitmap(new Blob([f.subarray(at0 + z + at, at0 + z + at + size)], { type: 'image/' + codec }), { premultiplyAlpha: 'none', colorSpaceConversion: 'none' })));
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
    q = { n: 1, o: null }; kept.set(name, q); q.p = come(name).then(() => open(name)).then(o => { q.o = o; o.with = {}; const need = (o.need || []).filter(k => k !== name); return Promise.all(need.map(k => get(k).then(p => { o.with[k] = p; }, e => { if (window.TEST) console.log('DBG ' + name + ' needs ' + k + ': ' + e.message); }))).then(() => { if (!kept.has(name)) empty(o); if (o.fits) for (const c of o.copies) { const f = o.fits[c.p], q = o.with['prop_' + o.props[c.p]]; if (c.lm && f && q && q.fit !== f) delete c.lm; } return o; });      // (a room worked out with another shape of a prop: its dots of light do not fit this one, so its copies take the light of the air)
     });
    q.p.catch(() => { if (kept.get(name) === q) kept.delete(name); }); return q.p;
  }
  function empty(o) { for (const k in o.with) drop(k); o.with = {}; for (const f of o.gone || []) f(); o.gone = null; for (const b of o.pics || []) if (b && b.close) b.close(); o.pics = []; }      // (o.gone: what others made of it and want to clear away as well)
  function drop(name) { const q = kept.get(name); if (!q || --q.n > 0) return; kept.delete(name); if (q.o) empty(q.o); }
  return { on, there, come, text, has: name => !!tag(name), get, drop, open, names: () => [...document.querySelectorAll('script[id^="pack:"]')].map(s => s.id.slice(5)), kept };
})();
