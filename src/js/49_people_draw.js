// =====================================================================================
// How a crowd is drawn (Crowd in 49_people.js; who they are: 49_people_cast.js). Nobody is a mesh of their own. Everybody is put together from pieces (a head, hair, a top, bottoms, shoes, hands),
// all the pieces there are lie one after another in a few big meshes (a Shelf for each layer of the figure: skin, cloth, hair), each of them in several levels of detail, and the graphics card is
// told: this stretch of triangles, for these people. What makes a person (where they stand, the numbers of their pose, their colors) is a row of a small texture (LINE says what is where in it),
// which the shaders look up. So a street of people, all different, costs a handful of meshes and next to no work for the scripts.
//   PDRAW.thin(P, ix, goals, o)    fewer triangles: the same corners, longer edges -> a list of corners for each goal (how many triangles)
//   new PDRAW.Shelf(id, o)         the pieces of one layer. put({ position, normal, aJ, ... }, [index lists]) -> what Draw.put takes
//   PDRAW.many(material)           a material of the player's figure (49_avatar.js), made to draw many people: what is a uniform there is looked up for each person here
//   new PDRAW.Draw(parent, o)      a picture of some people: begin(), row(matrix, v, who) -> the row they have, put(piece, level, row), end(). o: { layers: [camera layers], cast, mat: m => m }
// It needs WebGL 2. Without it (PDRAW.OK) the simple figures of 49_people.js are drawn.
// =====================================================================================
const PDRAW = (() => {
  const gl = renderer.getContext(), OK = renderer.capabilities.isWebGL2 && renderer.capabilities.maxVertexTextures > 3 && !TEST.plainfolk, WIDE = 24;
  const LINE = { place: 0, pose: 3, eye: 15, col: 16, face: 20, far: 23 };      // a person's row, four numbers to a dot: where they stand (3: the rows of a matrix), the 48 numbers of the pose (12), the middle of an eye, 16 colors (4), what their face is like (3), four colors more for the plain figure they are from far off (1)
  const COLOR = { none: 0, skin: 1, top: 2, legs: 3, hair: 4, shoes: 5, trim: 6, tips: 7, eyes: 8, beard: 9, brows: 10, lips: 11, bag: 12, coat: 13, sock: 14, outer: 28, arms: 29, shins: 30, crown: 31, inner: 15 };      // whose color a corner has (aT.x), and where it is in the row

  // ----------------------------------------------------------------------------- fewer triangles
  // One edge after another is shortened to nothing, the one first that changes the shape least (how far a corner gets from the planes it lay in). No corner is moved or made: what is left is a choice of the
  // corners there were, so that whatever they carry (skin, joints, places on a picture) stays true. Corners that lie in the same place but on different parts of a picture keep to their own.
  function thin(P, ix, goals, o = {}) {
    const n = P.length / 3, N = o.normal, uv = o.uv, keep = o.keep, rep = new Int32Array(n), ring = new Int32Array(n), out = []; let nt = 0;
    { const M = new Map(); for (let i = 0; i < n; i++) { const k = (Math.round(P[i * 3] * 2e4) + 65536) * 17179869184 + (Math.round(P[i * 3 + 1] * 2e4) + 65536) * 131072 + Math.round(P[i * 3 + 2] * 2e4) + 65536, r = M.get(k); if (r === undefined) { M.set(k, i); rep[i] = i; ring[i] = i; } else { rep[i] = r; ring[i] = ring[r]; ring[r] = i; } } }
    let T = new Uint32Array(ix.length); for (let t = 0; t < ix.length; t += 3) { const a = rep[ix[t]], b = rep[ix[t + 1]], c = rep[ix[t + 2]]; if (a === b || b === c || a === c) continue; T[nt * 3] = ix[t]; T[nt * 3 + 1] = ix[t + 1]; T[nt * 3 + 2] = ix[t + 2]; nt++; }
    const Q = new Float64Array(n * 11), at = new Int32Array(n + 1), li = new Int32Array(nt * 3), border = new Uint8Array(n), map = new Int32Array(n), busy = new Uint8Array(n), seen = new Int32Array(n).fill(-1), many1 = new Uint16Array(n), near = new Int32Array(4096);
    const plane = (i, x, y, z, d, w) => { const q = i * 11; Q[q] += w * x * x; Q[q + 1] += w * x * y; Q[q + 2] += w * x * z; Q[q + 3] += w * x * d; Q[q + 4] += w * y * y; Q[q + 5] += w * y * z; Q[q + 6] += w * y * d; Q[q + 7] += w * z * z; Q[q + 8] += w * z * d; Q[q + 9] += w * d * d; Q[q + 10] += w; };
    const err = (a, b) => { const q = a * 11, x = P[b * 3], y = P[b * 3 + 1], z = P[b * 3 + 2]; return Math.abs(Q[q] * x * x + 2 * Q[q + 1] * x * y + 2 * Q[q + 2] * x * z + 2 * Q[q + 3] * x + Q[q + 4] * y * y + 2 * Q[q + 5] * y * z + 2 * Q[q + 6] * y + Q[q + 7] * z * z + 2 * Q[q + 8] * z + Q[q + 9]) / (Q[q + 10] || 1); };
    const around = () => { at.fill(0); for (let i = 0; i < nt * 3; i++) at[rep[T[i]] + 1]++; for (let i = 0; i < n; i++) at[i + 1] += at[i]; const f = at.slice(0, n); for (let i = 0; i < nt * 3; i++) li[f[rep[T[i]]]++] = (i / 3) | 0; }, share = (a, b) => { let c = 0; for (let k = at[a]; k < at[a + 1]; k++) { const t = li[k] * 3; if (rep[T[t]] === b || rep[T[t + 1]] === b || rep[T[t + 2]] === b) c++; } return c; };
    around(); for (let t = 0; t < nt; t++) {
      const c = [T[t * 3], T[t * 3 + 1], T[t * 3 + 2]], [A, B, C3] = c.map(q => q * 3), ux = P[B] - P[A], uy = P[B + 1] - P[A + 1], uz = P[B + 2] - P[A + 2], vx = P[C3] - P[A], vy = P[C3 + 1] - P[A + 1], vz = P[C3 + 2] - P[A + 2]; let x = uy * vz - uz * vy, y = uz * vx - ux * vz, z = ux * vy - uy * vx; const l = Math.hypot(x, y, z); if (l < 1e-14) continue; x /= l; y /= l; z /= l;
      const d = -(x * P[A] + y * P[A + 1] + z * P[A + 2]); for (const q of c) plane(rep[q], x, y, z, d, l);
      for (let e = 0; e < 3; e++) { const a = rep[c[e]], b = rep[c[(e + 1) % 3]]; if (share(a, b) !== 1) continue; border[a] = border[b] = 1; const ex = P[b * 3] - P[a * 3], ey = P[b * 3 + 1] - P[a * 3 + 1], ez = P[b * 3 + 2] - P[a * 3 + 2], el = Math.hypot(ex, ey, ez) || 1; let px = ey * z - ez * y, py = ez * x - ex * z, pz = ex * y - ey * x; const pl = Math.hypot(px, py, pz) || 1; px /= pl; py /= pl; pz /= pl; const pd = -(px * P[a * 3] + py * P[a * 3 + 1] + pz * P[a * 3 + 2]); for (const q of [a, b]) plane(q, px, py, pz, pd, el * el * 4); }      // (an open edge keeps its line)
    }
    let ku = 0; if (uv) { let su = 0, sp = 0; for (let t = 0; t < nt * 3; t += 3) { const a = T[t], b = T[t + 1]; su += Math.hypot(uv[a * 2] - uv[b * 2], uv[a * 2 + 1] - uv[b * 2 + 1]); sp += Math.hypot(P[a * 3] - P[b * 3], P[a * 3 + 1] - P[b * 3 + 1], P[a * 3 + 2] - P[b * 3 + 2]); } ku = su / (sp || 1) * 5; }
    // the corner at b that goes on where w was: the one nearest to it on the picture; -1 if there is none
    const heir = (w, b, len) => { let best = b; if (ring[b] !== b) { let bd = 1e9, x = b; do { let d = N ? (1 - N[w * 3] * N[x * 3] - N[w * 3 + 1] * N[x * 3 + 1] - N[w * 3 + 2] * N[x * 3 + 2]) * 0.01 : 0; if (uv) d += Math.abs(uv[w * 2] - uv[x * 2]) + Math.abs(uv[w * 2 + 1] - uv[x * 2 + 1]); if (d < bd) { bd = d; best = x; } x = ring[x]; } while (x !== b); } return uv && Math.abs(uv[w * 2] - uv[best * 2]) + Math.abs(uv[w * 2 + 1] - uv[best * 2 + 1]) > ku * len + 0.002 ? -1 : best; };
    const cost = (a, b, len, one) => {
      if (border[a] && !one) return -1; const w0 = a; let w = w0; do { if (heir(w, b, len) < 0) return -1; w = ring[w]; } while (w !== w0);
      return (err(a, b) + len * len * (0.0004 + (N ? 0.03 * (1 - N[a * 3] * N[b * 3] - N[a * 3 + 1] * N[b * 3 + 1] - N[a * 3 + 2] * N[b * 3 + 2]) : 0))) * (keep ? keep[a] : 1);
    };
    const flips = (a, b) => {      // whether a face would turn over if a went to b
      const ax = P[a * 3], ay = P[a * 3 + 1], az = P[a * 3 + 2], bx = P[b * 3], by = P[b * 3 + 1], bz = P[b * 3 + 2];
      for (let k = at[a]; k < at[a + 1]; k++) {
        const t = li[k] * 3, r0 = rep[T[t]], r1 = rep[T[t + 1]], r2 = rep[T[t + 2]]; let c, d; if (r0 === a) { c = map[r1]; d = map[r2]; } else if (r1 === a) { c = map[r2]; d = map[r0]; } else { c = map[r0]; d = map[r1]; } if (c === b || d === b || c === d || c === a || d === a) continue;
        const cx = P[c * 3], cy = P[c * 3 + 1], cz = P[c * 3 + 2], dx = P[d * 3], dy = P[d * 3 + 1], dz = P[d * 3 + 2]; let ux = cx - ax, uy = cy - ay, uz = cz - az, vx = dx - ax, vy = dy - ay, vz = dz - az; const mx = uy * vz - uz * vy, my = uz * vx - ux * vz, mz = ux * vy - uy * vx;
        ux = cx - bx; uy = cy - by; uz = cz - bz; vx = dx - bx; vy = dy - by; vz = dz - bz; const nx = uy * vz - uz * vy, ny = uz * vx - ux * vz, nz = ux * vy - uy * vx, q = mx * nx + my * ny + mz * nz; if (q <= 0 || q * q < 0.04 * (mx * mx + my * my + mz * mz) * (nx * nx + ny * ny + nz * nz)) return true;
      } return false; };
    const F = new Float32Array(1), U = new Uint32Array(F.buffer); let E = new Int32Array(0), K = new Uint32Array(0), O = new Uint32Array(0), O2 = new Uint32Array(0); const cnt = new Uint32Array(2048);
    for (const goal of goals) {
      for (let pass = 0; nt > goal && pass < 60; pass++) {
        if (pass || out.length) around(); if (E.length < nt * 6) { E = new Int32Array(nt * 6); K = new Uint32Array(nt * 3); O = new Uint32Array(nt * 3); O2 = new Uint32Array(nt * 3); } let ne = 0;
        for (let a = 0; a < n; a++) {
          const k0 = at[a], k1 = at[a + 1]; if (k0 === k1) continue; let m = 0; for (let k = k0; k < k1; k++) { const t = li[k] * 3; for (let e = 0; e < 3; e++) { const b = rep[T[t + e]]; if (b === a) continue; if (seen[b] !== a) { seen[b] = a; many1[b] = 1; near[m++] = b; } else many1[b]++; } }
          for (let q = 0; q < m; q++) {
            const b = near[q]; if (b < a) continue; const one = many1[b] === 1, ex = P[a * 3] - P[b * 3], ey = P[a * 3 + 1] - P[b * 3 + 1], ez = P[a * 3 + 2] - P[b * 3 + 2], len = Math.sqrt(ex * ex + ey * ey + ez * ez), x = cost(a, b, len, one), y = cost(b, a, len, one); if (x < 0 && y < 0) continue;
            const ab = y < 0 || x >= 0 && x <= y; E[ne * 2] = ab ? a : b; E[ne * 2 + 1] = ab ? b : a; F[0] = ab ? x : y; K[ne] = U[0]; ne++;
          }
        } seen.fill(-1);
        for (let i = 0; i < ne; i++) O[i] = i; for (const s of [0, 11, 22]) { cnt.fill(0); for (let i = 0; i < ne; i++) cnt[K[i] >>> s & 2047]++; for (let i = 0, c = 0; i < 2048; i++) { const q = cnt[i]; cnt[i] = c; c += q; } for (let i = 0; i < ne; i++) O2[cnt[K[O[i]] >>> s & 2047]++] = O[i]; const q = O; O = O2; O2 = q; }
        for (let i = 0; i < n; i++) map[i] = i; busy.fill(0); let gone = 0; const need = nt - goal, most = Math.max(24, ne * 0.4);
        for (let i = 0; i < most && i < ne && gone < need; i++) { const a = E[O[i] * 2], b = E[O[i] * 2 + 1]; if (busy[a] || busy[b] || flips(a, b)) continue; busy[a] = busy[b] = 1; map[a] = b; for (let k = 0; k < 11; k++) Q[b * 11 + k] += Q[a * 11 + k]; gone += border[a] ? 1 : 2; }
        if (!gone) break; let m = 0; for (let t = 0; t < nt * 3; t += 3) {
          let x = T[t], y = T[t + 1], z = T[t + 2], a = rep[x], b = rep[y], d = rep[z]; const a1 = map[a], b1 = map[b], d1 = map[d]; if (a1 === b1 || b1 === d1 || a1 === d1) continue; if (a1 !== a) x = heir(x, a1, 1e6); if (b1 !== b) y = heir(y, b1, 1e6); if (d1 !== d) z = heir(z, d1, 1e6); T[m] = x; T[m + 1] = y; T[m + 2] = z; m += 3;
        } nt = m / 3;
      }
      out.push(T.slice(0, nt * 3));
    }
    return out;
  }

  // ----------------------------------------------------------------------------- pieces, one after another
  // what a corner carries, and how it is written down: how many numbers, and of what kind (n: 0 to 1 or -1 to 1 in whole numbers; h: short floating numbers)
  const FORM = { position: [3, 'f'], normal: [4, 'b'], uv: [2, 'f'], aJ: [4, 'h'], aC: [4, 'c'], aK: [4, 'f'], aA: [4, 'h'], aB: [4, 'h'], aP: [1, 'f'], aT: [4, 'h'], aF: [4, 'h'] }, KINDS = { f: Float32Array, h: Uint16Array, b: Int8Array, c: Uint8Array };
  const half = (() => { const f = new Float32Array(1), u = new Uint32Array(f.buffer); return x => { f[0] = x; const v = u[0], s = v >>> 16 & 0x8000, e = v >>> 23 & 255, m = v & 0x7fffff; if (e < 103) return s; if (e < 113) return s | (m | 0x800000) >> 126 - e; if (e > 142) return s | 0x7c00; return s | e - 112 << 10 | m >> 13; }; })();
  const SHELVES = [], PAGE = [26000, 200000];      // how many corners and how many indices fit on a page
  class Shelf {
    constructor(id, o) { Object.assign(this, { id, pages: [], names: o.has, mat: o.mat, depth: o.depth, cast: !!o.cast }); SHELVES.push(this); if (OK) this.page(0, 0); }      // o: { has: what a corner carries, mat: () => material, depth: () => what throws its shadow, cast }
    page(nv, ni) {
      let p = this.pages[this.pages.length - 1]; if (p && p.nv + nv <= PAGE[0] && p.ni + ni <= PAGE[1]) return p;
      const V = Math.max(PAGE[0], nv), I = Math.max(PAGE[1], ni); p = { shelf: this, nv: 0, ni: 0, V, I, at: {}, index: new THREE.BufferAttribute(new Uint16Array(I), 1), no: this.pages.length }; if (nv > 65535) throw new Error('people: a piece with too many corners');
      for (const k of this.names) { const [w, t] = FORM[k], a = new THREE.BufferAttribute(new KINDS[t](V * w), w, t === 'b' || t === 'c'); if (t === 'h') a.isFloat16BufferAttribute = true; p.at[k] = a; } this.pages.push(p); return p;
    }
    // at: what the corners carry (typed arrays or lists, as wide as they like), lists: which corners the triangles have, for each level of detail (corners nobody uses are left out)
    put(at, lists) { return this.lay(this.pack(at, lists)); }
    pack(at, lists) {      // written down as it is kept: this half needs nothing of the page, and may be done elsewhere (49_people_atelier.js)
      const n = at.position.length / 3, to = new Int32Array(n).fill(-1), use = []; for (const L of lists) for (let i = 0; i < L.length; i++) if (to[L[i]] < 0) { to[L[i]] = use.length; use.push(L[i]); } const o = { n: use.length, at: {}, lists: lists.map(L => { const q = new Uint16Array(L.length); for (let i = 0; i < q.length; i++) q[i] = to[L[i]]; return q; }) }; for (const k of this.names) {
        const [w, t] = FORM[k], src = at[k], from = src ? src.length / n : 0; if (!src) continue; const D = o.at[k] = new KINDS[t](use.length * w);
        for (let i = 0; i < use.length; i++) for (let j = 0; j < w; j++) { const x = j < from ? src[use[i] * from + j] : 0; D[i * w + j] = t === 'f' ? x : t === 'h' ? half(x) : t === 'b' ? Math.round(clamp(x, -1, 1) * 127) : Math.round(clamp(x, 0, 1) * 255); }
      }
      return o;
    }
    lay(o) {      // and laid on a page
      let ni = 0; for (const L of o.lists) ni += L.length; const p = this.page(o.n, ni), v0 = p.nv; for (const k in o.at) { const w = FORM[k][0], a = p.at[k]; a.array.set(o.at[k], v0 * w); this.touch(a, v0 * w, o.n * w); }
      const R = [], X = p.index.array; let i0 = p.ni; for (const L of o.lists) { for (let i = 0; i < L.length; i++) X[i0 + i] = v0 + L[i]; R.push({ page: p, start: i0, count: L.length, rows: [] }); i0 += L.length; } this.touch(p.index, p.ni, ni); p.nv += o.n; p.ni += ni; return R;
    }
    touch(a, from, n) { const u = a.updateRange; if (u.count > 0) { const e = Math.max(u.offset + u.count, from + n); u.offset = Math.min(u.offset, from); u.count = e - u.offset; } else if (a.version > 0 || a.up) { u.offset = from; u.count = n; } a.needsUpdate = true; a.up = true; }
  }

  // ----------------------------------------------------------------------------- looking people up in the shaders
  const HEX = 'vec3 mHex( float h ) { vec3 c = vec3( floor( h / 65536.0 ), mod( floor( h / 256.0 ), 256.0 ), mod( h, 256.0 ) ) / 255.0; return c * ( c * ( c * 0.305306011 + 0.682171111 ) + 0.012522878 ); }\n';
  const LOOK = `uniform highp sampler2D tMan; int gRow = 0;
vec4 manAt( int k ) { return texelFetch( tMan, ivec2( k, gRow ), 0 ); }
float manCol( int k ) { vec4 q = manAt( ${LINE.col} + ( k >> 2 ) ); return q[ k & 3 ]; }
${HEX}`;
  // what is one value for the whole figure of the player, and where a person of the crowd has it
  const OWN = { uP: n => `for ( int k = 0; k < ${Math.min(n, 12)}; k ++ ) uP[ k ] = manAt( ${LINE.pose} + k );`, uE: () => `uE = manAt( ${LINE.eye} );`, uDye: n => `uDye[ 0 ] = mHex( manCol( ${COLOR.hair} ) ); uDye[ 1 ] = mHex( manCol( ${COLOR.tips} ) ); uDye[ 2 ] = mHex( manCol( ${COLOR.beard} ) ); uDye[ 3 ] = mHex( manCol( ${COLOR.brows} ) );` + (n > 4 ? ' uDye[ 4 ] = vec3( 0.0037, 0.0024, 0.0024 );' : '') };
  function own(text) {      // uniforms of that kind become plain variables -> [the text, the lines that fill them]
    const fill = []; text = text.replace(/uniform\s+(?:(?:high|medium|low)p\s+)?(\w+)\s+([^;]+);/g, (all, type, list) => {
      const mine = [], rest = []; for (const q of list.split(/,(?![^\[]*\])/)) { const m = /^\s*(\w+)\s*(?:\[\s*(\d+)\s*\])?\s*$/.exec(q); (m && OWN[m[1]] ? mine : rest).push(q.trim()); if (m && OWN[m[1]]) fill.push(OWN[m[1]](+m[2] || 1)); }
      return (rest.length ? 'uniform ' + type + ' ' + rest.join(', ') + ';' : '') + (mine.length ? ' ' + type + ' ' + mine.join(', ') + ';' : '');
    }); return [text, fill.join('\n\t')];
  }
  const START = fill => `
uniform highp sampler2D tWho; uniform int uBase; flat out int vRow; flat out float vFade; mat4 gPlace;
#ifdef MANY_LOTS
#define LOT gl_DrawID
#else
#define LOT 0
#endif
void manFetch() {
	int q = uBase + LOT, i = int( texelFetch( tWho, ivec2( q & 63, q >> 6 ), 0 ).z ) + gl_InstanceID; vec4 w = texelFetch( tWho, ivec2( i & 63, i >> 6 ), 0 ); gRow = vRow = int( w.x ); vFade = w.y;
	gPos = position + aF * manAt( ${LINE.face + 2} ).w;      // (how heavy they are)
	vec4 a = manAt( 0 ), b = manAt( 1 ), c = manAt( 2 ); gPlace = mat4( a.x, b.x, c.x, 0.0, a.y, b.y, c.y, 0.0, a.z, b.z, c.z, 0.0, a.w, b.w, c.w, 1.0 );
	${fill}
}
`;
  const FADE = `flat in int vRow; flat in float vFade;      // one level of detail melts into the next: each has the dots the other leaves out
void manFade() { if ( vFade != 0.0 ) { float d = fract( 52.9829189 * fract( dot( gl_FragCoord.xy, vec2( 0.06711056, 0.00583715 ) ) ) ); if ( vFade > 0.0 ? d > vFade : d < - vFade ) discard; } }
`;
  function adapt(sh) {      // the shaders of a material of the figure, for many people. (Called when all its own changes have been made)
    let [v, fv] = own(sh.vertexShader), [f, ff] = own(sh.fragmentShader); const dyed = /attribute\s+vec4\s+[^;]*\baC\b/.test(v);
    if (dyed) { v = v.replace(/attribute(\s+vec4\s+)([^;]*\baC\b[^;]*);/, (a, t, l) => { const L = l.split(',').map(q => q.trim()).filter(q => q !== 'aC'); return (L.length ? 'attribute' + t + L.join(', ') + ';' : '') + ' vec4 aC;'; }).replace('#include <common>', '#include <common>\nattribute vec4 aC_, aT;'); fv += `\n\t{ int k = int( aT.x + 0.5 ); aC = aC_; if ( k > 0 ) aC.rgb *= mHex( manCol( k ) ); }`; }
    v = v.replace(/vec3\(\s*position\s*\)/g, 'gPos').replace(/\bmodelViewMatrix\b/g, '( modelViewMatrix * gPlace )').replace('#include <common>', '#include <common>\n' + LOOK + '\nattribute vec3 aF; vec3 gPos; void manFetch();').replace(/void\s+main\s*\(\s*\)\s*\{/, m => START(fv) + m + '\n manFetch();').replace('#include <defaultnormal_vertex>', 'objectNormal = mat3( gPlace ) * objectNormal;\n#include <defaultnormal_vertex>').replace('#include <project_vertex>', 'transformed = ( gPlace * vec4( transformed, 1.0 ) ).xyz;\n#include <project_vertex>');
    f = f.replace('#include <common>', '#include <common>\n' + LOOK + FADE).replace(/void\s+main\s*\(\s*\)\s*\{/, m => m + '\n gRow = vRow; manFade();\n\t' + ff); sh.vertexShader = v; sh.fragmentShader = f;
  }
  // the bend of the figure as a text for a shader that is made for a crowd from the start (HAIR.material): manPose bends a point and puts it where this person stands, manDye gives the colors of their hair (0 hair, 1 its tips, 2 beard, 3 brows)
  function bend(text) {
    const [t, fill] = own(text); return LOOK + 'attribute vec3 aF; vec3 gPos; bool gGot = false; void manFetch();\n' + t.replace('void manPose(', 'void manBend(') + START(fill) + `
void manPose( inout vec3 p, inout vec3 n ) { if ( ! gGot ) { gGot = true; manFetch(); } p += aF * max( manAt( ${LINE.face + 2} ).w, 0.0 ); manBend( p, n ); p = ( gPlace * vec4( p, 1.0 ) ).xyz; n = mat3( gPlace ) * n; }
vec3 manDye( float i ) { if ( ! gGot ) { gGot = true; manFetch(); } int k = int( i + 0.5 ); return mHex( manCol( k == 0 ? ${COLOR.hair} : k == 1 ? ${COLOR.tips} : k == 2 ? ${COLOR.beard} : ${COLOR.brows} ) ); }
`;
  }
  function many(m) { const was = m.onBeforeCompile, key = m.customProgramCacheKey(); m.onBeforeCompile = sh => { was.call(m, sh); adapt(sh); }; m.customProgramCacheKey = () => key + ' many'; m.many = true; return m; }

  // ----------------------------------------------------------------------------- one mesh, many short draws
  // three.js draws a mesh in one go. For ours it is asked to draw nothing, which leaves everything ready on the graphics card, and then each stretch is drawn for its people: all stretches of a mesh in one call where the browser has a word for that (MULTI), else one
  // after the other. Which people a stretch is for is told by the third number of its row in tWho
  if (OK) {
    const direct = renderer.renderBufferDirect, seat = new WeakMap(), NONE = [{ start: 0, count: 3, lot: 0, n: 1 }]; let lots = [0, 1, 2].map(() => new Int32Array(64));      // (NONE: one triangle of no size, for a mesh that is drawn for the first time and has nobody in it: 89_ready.js)
    renderer.renderBufferDirect = function (cam, sc, geo, mat, obj, grp) {
      const D = obj.crowd; if (!D) return direct.call(this, cam, sc, geo, mat, obj, grp); if (!obj.lots.length && !obj.fresh) return; const L = obj.lots.length ? obj.lots : NONE; obj.fresh = false;
      direct.call(this, cam, sc, geo, mat, obj, grp); const p = gl.getParameter(gl.CURRENT_PROGRAM); let s = seat.get(p); if (!s) seat.set(p, s = [gl.getUniformLocation(p, 'uBase'), gl.getUniformLocation(p, 'tMan'), gl.getUniformLocation(p, 'tWho')]); D.bind(s); const info = renderer.info.render;
      if (MULTI && !TEST.oneByOne) { const n = L.length; if (n > lots[0].length) lots = lots.map(() => new Int32Array(n * 2)); let i = 0, t = 0; for (const l of L) { lots[0][i] = l.count; lots[1][i] = l.start * 2; lots[2][i++] = l.n; t += l.count / 3 * l.n; } gl.uniform1i(s[0], L[0].lot); MULTI.multiDrawElementsInstancedWEBGL(gl.TRIANGLES, lots[0], 0, gl.UNSIGNED_SHORT, lots[1], 0, lots[2], 0, n); info.calls++; info.triangles += t; return; }
      for (const l of L) { gl.uniform1i(s[0], l.lot); gl.drawElementsInstanced(gl.TRIANGLES, l.count, gl.UNSIGNED_SHORT, l.start * 2, l.n); info.calls++; info.triangles += l.count / 3 * l.n; }
    };
  }
  // the two small textures of a crowd: floating numbers, written anew for each picture (rows: how many of them are in use)
  const table = (w, h) => ({ w, h, data: new Float32Array(w * h * 4), gl: null }), drop = t => { if (t.gl) gl.deleteTexture(t.gl); t.gl = null; };
  function up(t, rows = t.h) {
    const S = renderer.state, born = !t.gl; if (born) t.gl = gl.createTexture(); S.activeTexture(gl.TEXTURE0 + 30); S.bindTexture(gl.TEXTURE_2D, t.gl); gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, false); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, false); gl.pixelStorei(gl.UNPACK_ALIGNMENT, 4);
    if (born) { for (const [k, x] of [[gl.TEXTURE_MIN_FILTER, gl.NEAREST], [gl.TEXTURE_MAG_FILTER, gl.NEAREST], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE]]) gl.texParameteri(gl.TEXTURE_2D, k, x); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA32F, t.w, t.h, 0, gl.RGBA, gl.FLOAT, t.data); } else gl.texSubImage2D(gl.TEXTURE_2D, 0, 0, 0, t.w, Math.min(rows, t.h), gl.RGBA, gl.FLOAT, t.data);
  }
  const _hip = new THREE.Matrix4(), DEPTH = {};      // (what throws the shadows of a layer)
  class Draw {
    constructor(parent, o = {}) { this.parent = parent; this.o = o; this.max = o.max || 32; this.man = table(WIDE, this.max); this.who = table(64, 8); this.mesh = new Map(); this.n = 0; this.used = []; this.shade = []; this.mats = {}; for (const s of SHELVES) for (const p of s.pages) { this.of(p); if (s.cast && o.cast !== false) this.of(p, true); } }
    bind(s) { for (const [t, u, l] of [[this.man, 30, s[1]], [this.who, 31, s[2]]]) if (l) { if (!t.gl) up(t); renderer.state.activeTexture(gl.TEXTURE0 + u); renderer.state.bindTexture(gl.TEXTURE_2D, t.gl); gl.uniform1i(l, u); } }      // (three.js knows nothing of these two: several crowds share the materials, and it would not notice that the next one has others)
    of(page, cast) {
      const key = page.shelf.id + page.no + (cast ? 's' : ''); let m = this.mesh.get(key); if (m) return m; const g = new THREE.BufferGeometry(); for (const k in page.at) { g.setAttribute(k, page.at[k]); if (k === 'aC') g.setAttribute('aC_', page.at[k]); } g.setIndex(page.index); g.setDrawRange(0, 0); g.boundingSphere = new THREE.Sphere(new THREE.Vector3(0, 1, 0), 2);
      const S = page.shelf, mat = cast ? SHADE_ONLY : this.mats[S.id] || (this.mats[S.id] = this.o.mat ? this.o.mat(S.mat(), S.id) : S.shared || (S.shared = S.mat())); m = new THREE.Mesh(g, mat); m.crowd = this; m.lots = []; m.fresh = true; m.frustumCulled = false; m.castShadow = !!cast; m.receiveShadow = !cast; if (cast) { m.customDepthMaterial = DEPTH[S.id] || (DEPTH[S.id] = S.depth()); SMALL.push(m); }
      m.visible = false; if (this.o.layers) { m.layers.mask = 0; for (const l of this.o.layers) m.layers.enable(l); } this.mesh.set(key, m); this.parent.add(m); return m;
    }
    begin() { this.n = 0; for (const r of this.used) r.rows.length = 0; this.used.length = 0; for (const r of this.shade) r.rows.length = 0; this.shade.length = 0; for (const m of this.mesh.values()) if (m.lots.length) m.lots = []; }
    // e: the sixteen numbers of where they stand; v: the numbers of the pose; who: { eye, col: [16 colors], face: [12 numbers] }
    row(e, v, who, hip) {
      if (this.n >= this.max) this.grow(); const i = this.n++, A = this.man.data, q = i * WIDE * 4; if (hip) e = _hip.fromArray(e).multiply(hip).elements; for (let r = 0; r < 3; r++) for (let c = 0; c < 4; c++) A[q + r * 4 + c] = e[c * 4 + r];
      const p = q + LINE.pose * 4, L = Math.min(48, v.length); for (let k = 0; k < 48; k++) A[p + k] = k < 16 || L > 24 && k < L ? v[k] : 0; A[p + 16] = who.joint || 0.17; A[p + 22] = Math.min(1, A[p + 22] + 0.06);      // (lids that lie over the top of the iris, as they do)
      if (L <= 24) { A[p + 18] = A[p + 19] = 0.24; A[p + 23] = who.smile === undefined ? 0.25 : who.smile; } A.set(who.eye, q + LINE.eye * 4); A.set(who.col, q + LINE.col * 4); A.set(who.face, q + LINE.face * 4); if (who.afar) A.set(who.afar.col, q + LINE.far * 4); return i;
    }
    grow() { const was = this.man; this.max *= 2; this.man = table(WIDE, this.max); this.man.data.set(was.data); drop(was); }
    put(R, level, i, fade = 0) { const r = R[Math.min(level, R.length - 1)]; if (!r.count) return; if (!r.rows.length) this.used.push(r); r.rows.push(i, fade); }
    cast(R, level, i) { const r = R[Math.min(level, R.length - 1)]; if (!r.count) return; const s = r.dark || (r.dark = { page: r.page, start: r.start, count: r.count, rows: [] }); if (!s.rows.length) this.shade.push(s); s.rows.push(i, 0); }
    end() {
      let n = 0; for (const L of [this.used, this.shade]) for (const r of L) n += r.rows.length / 2; let h = this.who.h; if (n > h * 64) { while (n > h * 64) h *= 2; drop(this.who); this.who = table(64, h); } const W = this.who.data; let base = 0;
      for (const [L, c] of [[this.used, false], [this.shade, true]]) for (const r of L) { const k = r.rows.length / 2; for (let i = 0; i < k; i++) { W[(base + i) * 4] = r.rows[i * 2]; W[(base + i) * 4 + 1] = r.rows[i * 2 + 1]; } this.of(r.page, c).lots.push({ start: r.start, count: r.count, base, n: k }); base += k; r.rows.length = 0; }
      this.used.length = this.shade.length = 0; let lot = 0; for (const m of this.mesh.values()) { m.visible = m.lots.length > 0; for (const l of m.lots) { l.lot = lot; W[lot++ * 4 + 2] = l.base; } }      // (the stretches of a mesh one after the other)
      if (n) { up(this.man, this.n); up(this.who, Math.ceil(n / 64)); }
    }
    hide() { for (const m of this.mesh.values()) m.visible = false; }
  }
  return { OK, LINE, COLOR, thin, Shelf, SHELVES, many, bend, adapt, own, LOOK, START, FADE, HEX, Draw };
})();
