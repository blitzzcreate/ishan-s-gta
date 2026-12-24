// =====================================================================================
// What stands in the page as text and is needed at once: made into bytes, blown up, and the maps of the towns read out of it. (What comes later, for the rooms, is taken apart next door: 53_pack.js.)
//   UNPACK.bytes(text)             the length, a colon, then 13 bits to every two of 91 letters (text91 in tools/build.py); or a semicolon, then 55 bits to every eight of 118 letters (text118)
//   UNPACK.picture(text)           the same for a picture that stands behind the script: an address for an Image
//   UNPACK.inflate(b, at, size)    plain deflate (RFC 1951): what is in b from `at` on; size: how many bytes come out
//   UNPACK.town(text)              the map of a town, exactly as it is in src/data/<town>.json. tools/townpack.py writes it, and says what stands where
// TOWN_DATA (tools/build.py) reads a map when it is first asked for.
// =====================================================================================
const UNPACK = (() => {
  const digit = new Uint8Array(128); for (let c = 33, i = 0; c < 127; c++) if (c !== 34 && c !== 60 && c !== 92) digit[c] = i++;
  const letter = new Uint8Array(128); for (let c = 1, i = 0; c < 128; c++) if (![10, 11, 12, 13, 26, 28, 29, 30, 60].includes(c)) letter[c] = i++;
  function bytes(s) {
    const c = s.slice(0, 12).search(/[:;]/); if (c < 0) return Uint8Array.from(atob(s), q => q.charCodeAt(0));      // (a bench writes base64)
    const n = +s.slice(0, c); if (s[c] === ';') {      // (as in 53_pack.js)
      const o = new Uint8Array(n + 7), at = i => letter[s.charCodeAt(i)]; for (let i = c + 1, j = 0, v = 0, k = 0; j < n; i += 8) {
        const h = ((at(i) * 118 + at(i + 1)) * 118 + at(i + 2)) * 118 + at(i + 3), l = ((at(i + 4) * 118 + at(i + 5)) * 118 + at(i + 6)) * 118 + at(i + 7), low = Math.imul(h, 193877776) + l | 0, high = Math.round((h * 193877776 + l - (low >>> 0)) / 4294967296);
        for (const [q, w] of [[high, 23], [low >>> 16, 16], [low & 65535, 16]]) { v = v << w | q; for (k += w; k > 7;) { k -= 8; o[j++] = v >> k; } v &= (1 << k) - 1; }
      }
      return o.slice(0, n);
    }
    const o = new Uint8Array(n);
    for (let i = c + 1, j = 0, v = 0, k = 0; j < n; i += 2) { v = v << 13 | digit[s.charCodeAt(i)] * 91 + digit[s.charCodeAt(i + 1)]; k += 13; while (k >= 8 && j < n) { k -= 8; o[j++] = v >> k & 255; } v &= (1 << k) - 1; } return o;
  }

  const BASE = [3, 4, 5, 6, 7, 8, 9, 10, 11, 13, 15, 17, 19, 23, 27, 31, 35, 43, 51, 59, 67, 83, 99, 115, 131, 163, 195, 227, 258], MORE = [0, 0, 0, 0, 0, 0, 0, 0, 1, 1, 1, 1, 2, 2, 2, 2, 3, 3, 3, 3, 4, 4, 4, 4, 5, 5, 5, 5, 0];
  const BACK = [1, 2, 3, 4, 5, 7, 9, 13, 17, 25, 33, 49, 65, 97, 129, 193, 257, 385, 513, 769, 1025, 1537, 2049, 3073, 4097, 6145, 8193, 12289, 16385, 24577], ORDER = [16, 17, 18, 0, 8, 7, 9, 6, 10, 5, 11, 4, 12, 3, 13, 2, 14, 1, 15];
  // the lengths of all codes -> a table that says for the next bits, whatever follows them, which symbol they begin with and how many bits it took
  function table(L) {
    let top = 1; const count = new Uint16Array(16), next = new Uint16Array(16); for (const l of L) if (l) { count[l]++; if (l > top) top = l; } for (let i = 1; i < 16; i++) next[i] = next[i - 1] + (i > 1 ? count[i - 1] : 0) << 1;
    const T = new Uint16Array(1 << top); for (let s = 0; s < L.length; s++) { const l = L[s]; if (!l) continue; let c = next[l]++, r = 0; for (let i = 0; i < l; i++) { r = r << 1 | c & 1; c >>= 1; } for (let k = r; k < T.length; k += 1 << l) T[k] = s << 4 | l; } return T;
  }
  function inflate(b, at, size) {
    const out = new Uint8Array(size); let p = at, o = 0, buf = 0, bit = 0;
    const bits = n => { while (bit < n) { buf |= b[p++] << bit; bit += 8; } const v = buf & (1 << n) - 1; buf >>>= n; bit -= n; return v; }, read = T => { while (bit < 15) { buf |= b[p++] << bit; bit += 8; } const e = T[buf & T.length - 1], l = e & 15; if (!l) throw new Error('broken data'); buf >>>= l; bit -= l; return e >> 4; };
    for (let last = 0; !last;) {
      last = bits(1); const type = bits(2); let S, D;
      if (type === 0) { p -= bit >> 3; bit = buf = 0; const n = b[p] | b[p + 1] << 8; p += 4; out.set(b.subarray(p, p + n), o); p += n; o += n; continue; }
      if (type === 1) { S = table(Array.from({ length: 288 }, (_, i) => i < 144 ? 8 : i < 256 ? 9 : i < 280 ? 7 : 8)); D = table(new Array(30).fill(5)); }
      else {
        const s = bits(5) + 257, d = bits(5) + 1, n = bits(4) + 4, C = new Uint8Array(19), L = new Uint8Array(s + d); for (let i = 0; i < n; i++) C[ORDER[i]] = bits(3); const T = table(C);
        for (let i = 0; i < s + d;) { const c = read(T); if (c < 16) { L[i++] = c; continue; } const v = c === 16 ? L[i - 1] : 0; for (let k = c === 16 ? 3 + bits(2) : c === 17 ? 3 + bits(3) : 11 + bits(7); k--;) L[i++] = v; } S = table(L.subarray(0, s)); D = table(L.subarray(s));
      }
      for (;;) { const s = read(S); if (s < 256) { out[o++] = s; continue; } if (s === 256) break; const n = BASE[s - 257] + bits(MORE[s - 257]), e = read(D), d = BACK[e] + bits(e < 4 ? 0 : (e >> 1) - 1); for (const to = o + n; o < to; o++) out[o] = out[o - d]; }
    }
    return out;
  }

  function town(text) {
    const f = bytes(text), v = new DataView(f.buffer), b = inflate(f, 4, v.getUint32(0, true)), u = new DataView(b.buffer), a = u.getUint32(0, true), N = u.getUint32(4, true), lo = 12 + a, mid = lo + N, hi = mid + N; let p = 0, w = hi + N, m = 0; const X = [], Z = [];
    const next = () => { const z = b[lo + p] | b[mid + p] << 8 | b[hi + p] << 16; p++; return z >>> 1 ^ -(z & 1); };
    function row() {
      const kind = next(), n = next(), o = []; if (kind < 0) { for (let i = 0, x = 0, z = 0; i < n;) { const how = b[w++]; if (!how) { x += next(); z += next(); X[m] = x; Z[m++] = z; o.push(x / 100, z / 100); i++; continue; } let k = m - next(); for (let c = next(); c--; k += how > 1 ? -1 : 1, i++) { x = X[k]; z = Z[k]; X[m] = x; Z[m++] = z; o.push(x / 100, z / 100); } } return o; }
      const d = [1, 10, 100, 1000][kind >> 2], step = kind & 3; let q = 0, q2 = 0; for (let i = 0; i < n; i++) { let c = next(); if (step === 1) q = c += q; else if (step) { c += q2; q2 = q; q = c; } o.push(c / d); } return o;
    }
    function value(v) {
      if (!Array.isArray(v)) { if (v && typeof v === 'object') for (const k in v) v[k] = value(v[k]); return v; }
      if (v[0] === 0) return row(); if (v[0] === 3) return v.slice(1).map(value); if (v[0] === 4) return value(v[2]).map(i => v[1][i]);
      if (v[0] === 1) { const C = v.slice(1).map(value); return C[0].map((_, i) => C.map(c => c[i])); }
      const keys = v[1], C = v.slice(3).map(value), at = keys.map(() => 0), which = C.shift(); return which.map(k => { const o = {}; for (const j of v[2][k]) o[keys[j]] = C[j][at[j]++]; return o; });
    }
    return value(JSON.parse(new TextDecoder().decode(b.subarray(12, lo))));
  }
  const picture = s => URL.createObjectURL(new Blob([bytes(s)], { type: 'image/webp' }));
  return { bytes, picture, inflate, town };
})();
