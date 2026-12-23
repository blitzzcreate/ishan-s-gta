// =====================================================================================
// Cloth: how the clothes of the player's character (49_avatar.js) are painted, sewn and folded. The clothes themselves are made in the files after this one.
// All that somebody wears is painted on one sheet of two pictures: the colors (dye, patterns, prints, stitching, wear) and the relief (folds, seams, pockets), which
// the material turns into light and shade. Everything on it is told in meters: s: how far to the side of the middle of a patch, y: how high up on the body.
//   CLOTH.GLSL                 the kinds of cloth and leather from close by (put into the material by 49_avatar.js)
//   new CLOTH.Sheet()          the sheet. take(w, y0, y1) -> a Patch of it, that a piece is painted on: patch.uv(s, y) is what a piece gives for o.uv
//   patch.lie(key, r => ...)   how the cloth lies there: r is a Relief: fold, crumple, seam, pad (a pocket), add. Kept under that key, so it is worked out only once
//   patch.fill, area, line, stitch, dot, soft      the colors;  CLOTH.dye(patch, { pattern, a, b }), CLOTH.print(patch, { id or text, s, y, wide, ... }): PATTERNS and PRINTS
//   CLOTH.word(g, text, ...)   block letters, as on a jersey
// =====================================================================================
const CLOTH = (() => {
  const SM = smooth01, TAU = Math.PI * 2, W = 2048, H = 2560, S = 1000, EDGE = 6;      // the sheet in dots, and how many of them go to a meter (the relief is half as fine)

  // ----------------------------------------------------------------------------- what it looks like from close by
  const GLSL = `
uniform sampler2D uRe; uniform vec2 uSh; float mFuzz = 0.0;
bool mCloth( float s ) { return ( s > 0.5 && s < 5.5 ) || s > 11.5; }
vec2 mWhere() { return vMk.zw * ( vMk.y > 0.5 ? uSh : vec2( 1.0 ) ); }      // where on the cloth, in meters
float mDot( vec2 q ) { return max( length( dFdx( q ) ), length( dFdy( q ) ) ); }      // how much of it one dot of the screen takes up
void mWeave( float s, inout vec3 c, inout float rough ) {
	vec2 q = mWhere(); float px = mDot( q ), near = 1.0 - smoothstep( 0.0008, 0.0028, px ); vec4 a = texture2D( manN, q * 2.7 ), b = texture2D( manN, q * 24.0 ); float n = a.g - 0.45, f = ( b.g - 0.45 ) * near;
	if ( s < 1.5 ) { rough = 0.90; mFuzz = 0.35; c *= 1.0 + 0.10 * n + 0.12 * f; }
	else if ( s < 2.5 ) { float k = abs( fract( q.x / 0.0058 ) - 0.5 ), t = q.y / 0.0048 - k * 1.5; rough = 0.95; mFuzz = 0.7; near = 1.0 - smoothstep( 0.0010, 0.0022, px ); c *= 1.0 + 0.10 * n + 0.10 * f - near * ( 0.20 - 0.20 * cos( 6.2832 * t ) + 0.35 * smoothstep( 0.34, 0.5, k ) ); }
	else if ( s < 3.5 ) { float l = texture2D( manN, vec2( q.x * 15.0, q.y * 1.1 ) ).g - 0.45, w = texture2D( manN, vec2( q.x * 1.3, q.y * 19.0 ) ).g - 0.45; rough = 0.86; mFuzz = 0.25; c *= 1.0 + 0.15 * l + 0.045 * w + 0.16 * f + 0.10 * n; c += c * ( 1.0 - smoothstep( 0.00020, 0.00050, px ) ) * 0.12 * sin( ( q.x + q.y * 1.7 ) * 5200.0 ); }
	else if ( s < 4.5 ) { rough = 0.44 + 0.20 * ( a.r - 0.4 ) + 0.10 * f; c *= 1.0 + 0.10 * n - 0.14 * near * ( 1.0 - b.b ); }
	else if ( s < 5.5 ) { rough = 0.30 + 0.10 * a.r; }
	else if ( s < 12.5 ) { rough = 0.94; mFuzz = 0.45; float k = 1.0 - smoothstep( 0.0009, 0.0019, px ); c *= 1.0 + 0.10 * f - k * ( 0.24 - 0.24 * cos( 6.2832 * q.x / 0.0044 ) ) - ( 1.0 - k ) * 0.13; }
	else if ( s < 13.5 ) { rough = 0.97; mFuzz = 0.9; c *= 1.0 + 0.14 * n + 0.40 * f; }
	else if ( s < 14.5 ) { rough = 0.95; mFuzz = 0.7; c *= 1.0 + 0.16 * n + 0.34 * f + 0.12 * near * ( b.a - 0.5 ); }
	else if ( s < 15.5 ) { rough = 0.50 + 0.12 * ( a.r - 0.4 ); c *= 1.0 + 0.06 * n; }
	else if ( s < 16.5 ) { rough = 0.88; mFuzz = 0.15; c *= 1.0 + 0.12 * n + 0.18 * f + 0.10 * near * ( b.a - 0.5 ); }
	else { rough = 0.95; mFuzz = 0.6; c *= 1.0 + 0.30 * ( texture2D( manN, q * 5.0 ).r - 0.45 ) + 0.16 * f; }
	if ( vMk.y > 0.5 ) c *= clamp( texture2D( uRe, vMk.zw ).b * 2.0, 0.0, 1.35 );      // (what lies deep in a fold or along a seam gets less light)
}
vec2 mSlope( vec2 q, float k, float deep, vec4 of ) { const vec2 e = vec2( 0.0022, 0.0 ); float h = dot( texture2D( manN, q * k ), of ); return vec2( dot( texture2D( manN, q * k + e ), of ) - h, dot( texture2D( manN, q * k + e.yx ), of ) - h ) * ( k * deep / e.x ); }
vec3 mFolds( vec3 N, float s ) {
	vec2 q = mWhere(), g = vec2( 0.0 ); float px = mDot( q ), near = 1.0 - smoothstep( 0.0008, 0.0028, px ); const vec4 R = vec4( 1.0, 0.0, 0.0, 0.0 ), G = vec4( 0.0, 1.0, 0.0, 0.0 ), B = vec4( 0.0, 0.0, 1.0, 0.0 );
	if ( vMk.y > 0.5 ) g = ( texture2D( uRe, vMk.zw ).xy - 0.50196 ) * 2.4;
	if ( s < 1.5 ) g += mSlope( q, 1.9, 0.0011, G ) + mSlope( q, 21.0, 0.00010 * near, G );
	else if ( s < 2.5 ) { float x = fract( q.x / 0.0058 ) - 0.5, k = abs( x ), t = q.y / 0.0048 - k * 1.5, w = - sin( 6.2832 * t ) * 0.42; g += ( 1.0 - smoothstep( 0.0010, 0.0022, px ) ) * vec2( - w * 1.25 * sign( x ) - 0.55 * sign( x ) * smoothstep( 0.30, 0.48, k ), w ) + mSlope( q, 1.2, 0.0014, G ); }
	else if ( s < 3.5 ) g += mSlope( q, 2.6, 0.0009, G ) + mSlope( q, 26.0, 0.00016 * near, G );
	else if ( s < 4.5 ) g += mSlope( q, 1.5, 0.0005, G ) + mSlope( q, 24.0, 0.00034 * near, B );
	else if ( s < 5.5 ) g += mSlope( q, 1.6, 0.0004, G );
	else if ( s < 12.5 ) g.x -= sin( 6.2832 * q.x / 0.0044 ) * 0.62 * ( 1.0 - smoothstep( 0.0009, 0.0019, px ) );
	else if ( s < 13.5 ) g += mSlope( q, 1.1, 0.0020, G ) + mSlope( q, 15.0, 0.0009 * near, G );
	else if ( s < 14.5 ) g += mSlope( q, 1.1, 0.0014, G ) + mSlope( q, 22.0, 0.00026 * near, G );
	else if ( s < 15.5 ) g += mSlope( q, 2.2, 0.0015, G ) + mSlope( q, 6.0, 0.00035, R );
	else if ( s < 16.5 ) g += mSlope( q, 2.0, 0.0010, G ) + mSlope( q, 26.0, 0.00012 * near, G );
	else g += mSlope( q, 1.4, 0.0010, G );
	vec3 p = - vViewPosition, d1 = dFdx( p ), d2 = dFdy( p ), x1 = cross( d2, N ), x2 = cross( N, d1 ); vec2 u1 = dFdx( q ), u2 = dFdy( q ); vec3 T = x1 * u1.x + x2 * u2.x, U = x1 * u1.y + x2 * u2.y;      // (which way s and y run on the screen)
	float m = length( g ); if ( m > 1.3 ) g *= 1.3 / m; g *= smoothstep( 0.02, 0.30, abs( dot( normalize( vViewPosition ), N ) ) );
	return normalize( N - T * ( g.x / max( length( T ), 1e-12 ) ) - U * ( g.y / max( length( U ), 1e-12 ) ) );
}
`;

  // ----------------------------------------------------------------------------- numbers that look like chance, the same every time
  const LAT = (() => { const r = mulberry(90210), a = new Float32Array(65536); for (let i = 0; i < 65536; i++) a[i] = r() * 2 - 1; return a; })();
  const nz = (x, y) => { const i = Math.floor(x), j = Math.floor(y), u = x - i, v = y - j, s = u * u * (3 - 2 * u), t = v * v * (3 - 2 * v), p = (j & 255) << 8, q = (j + 1 & 255) << 8, a = LAT[p | i & 255], b = LAT[p | i + 1 & 255], c = LAT[q | i & 255], d = LAT[q | i + 1 & 255]; return a + (b - a) * s + (c - a) * t + (a - b - c + d) * s * t; };      // -1 to 1, soft

  // ----------------------------------------------------------------------------- how cloth lies: heights over a patch, in meters
  class Relief {
    constructor(w, y0, y1, res = 500) { this.w = w; this.y0 = y0; this.y1 = y1; this.res = res; this.nx = Math.ceil(w * res); this.ny = Math.ceil((y1 - y0) * res); this.a = new Float32Array(this.nx * this.ny); this.cut = null; }
    // f(s, y, i) over a box of it
    over(s0, y0, s1, y1, f) { const RS = this.res, i0 = Math.max(0, Math.floor((Math.min(s0, s1) + this.w / 2) * RS)), i1 = Math.min(this.nx - 1, Math.ceil((Math.max(s0, s1) + this.w / 2) * RS)), j0 = Math.max(0, Math.floor((this.y1 - Math.max(y0, y1)) * RS)), j1 = Math.min(this.ny - 1, Math.ceil((this.y1 - Math.min(y0, y1)) * RS)); for (let j = j0; j <= j1; j++) for (let i = i0, n = j * this.nx + i0; i <= i1; i++, n++) f((i + 0.5) / RS - this.w / 2, this.y1 - (j + 0.5) / RS, n); return this; }
    add(f) { const a = this.a; return this.over(-9, -9, 9, 9, (s, y, n) => { a[n] += f(s, y); }); }
    // a fold from one place to another, so wide (from its ridge to where it runs out) and so high. o.bend: how far its middle lies to the left of the straight line, o.ends: how much of its length it takes to come up and to go down again, o.lean: steeper on one side (-1 to 1), o.deep: the hollow beside it
    fold(s0, y0, s1, y1, wide, high, o = {}) {
      const L = Math.hypot(s1 - s0, y1 - y0) || 1e-6, ux = (s1 - s0) / L, uy = (y1 - y0) / L, B = o.bend || 0, [e0, e1] = o.ends || [0.35, 0.35], m = wide * 2.4 + Math.abs(B), lean = (o.lean || 0) * 0.7, deep = o.deep === undefined ? 0.28 : o.deep, a = this.a;
      return this.over(Math.min(s0, s1) - m, Math.min(y0, y1) - m, Math.max(s0, s1) + m, Math.max(y0, y1) + m, (s, y, n) => {
        const dx = s - s0, dy = y - y0, t = (dx * ux + dy * uy) / L; if (t < 0 || t > 1) return; const k = t < e0 ? t / e0 : t > 1 - e1 ? (1 - t) / e1 : 1, e = k * k * (3 - 2 * k); let x = (dy * ux - dx * uy - 4 * B * t * (1 - t)) / (wide * (0.55 + 0.45 * e)); if (x > 2.4 || x < -2.4) return; x += lean * Math.exp(-x * x); const r = Math.abs(x) - 1.45;
        a[n] += high * e * (Math.exp(-1.5 * x * x) - deep * Math.exp(-3.2 * r * r));
      });
    }
    // small unevenness all over: high: how much, size: from one bump to the next [to the side, upward], where(s, y): how much of it is there; sharp: creases, not bumps
    crumple(high, size, seed, where, sharp = 0) { const [p, q] = size, a = this.a; return this.over(-9, -9, 9, 9, (s, y, n) => { const k = where ? where(s, y) : 1; if (k <= 0) return; let v = nz(s / p + seed * 17.3, y / q + seed * 5.1); if (sharp) { v = 1 - 2 * Math.abs(v + 0.25 * nz(s / p * 2.3 - seed, y / q * 2.3)); v = v > 0 ? v * v : 0.25 * v; } else v += 0.45 * nz(s / p * 2.1 + 3.7, y / q * 2.1 - seed); a[n] += high * k * v; }); }
    // many small folds here and there: n of them in the box [s0, y0, s1, y1], lying at about that angle (radians, 0: to the side), o.long, o.wide, o.high: [from, to], o.turn: how far they stray from it
    strew(n, [s0, y0, s1, y1], angle, seed, o = {}) { const r = mulberry(seed * 977 + 13), L = o.long || [0.03, 0.08], Q = o.wide || [0.005, 0.009], P = o.high || [0.0008, 0.0020], turn = o.turn === undefined ? 0.45 : o.turn; for (let i = 0; i < n; i++) { const s = lerp(s0, s1, r()), y = lerp(y0, y1, r()), a = (typeof angle === 'function' ? angle(s, y) : angle) + (i % 2 ? 1 : -1) * turn * r(), l = lerp(L[0], L[1], r()) / 2, k = o.where ? o.where(s, y) : 1; if (k > 0.05) this.fold(s - Math.cos(a) * l, y - Math.sin(a) * l, s + Math.cos(a) * l, y + Math.sin(a) * l, lerp(Q[0], Q[1], r()), lerp(P[0], P[1], r()) * k, { bend: (r() - 0.5) * l * 0.5, lean: r() * 1.6 - 0.8, ends: [0.45, 0.45] }); } return this; }
    // a line that is drawn in, as where two pieces are sewn together: [[s, y], ...], so wide and deep; pull: how much the cloth beside it puckers
    seam(Q, wide = 0.0022, deep = 0.0007, pull = 0) {
      if (!this.cut) this.cut = new Float32Array(this.a.length); const { a, cut } = this; let run = 0;
      for (let i = 0; i < Q.length - 1; i++) { const [x0, y0] = Q[i], [x1, y1] = Q[i + 1], L = Math.hypot(x1 - x0, y1 - y0) || 1e-6, ux = (x1 - x0) / L, uy = (y1 - y0) / L, m = pull ? 0.016 : wide * 2.5, r0 = run; run += L;
        this.over(Math.min(x0, x1) - m, Math.min(y0, y1) - m, Math.max(x0, x1) + m, Math.max(y0, y1) + m, (s, y, n) => { const t = clamp((s - x0) * ux + (y - y0) * uy, 0, L), d = Math.hypot(s - x0 - ux * t, y - y0 - uy * t), v = deep * Math.exp(-(d / wide) * (d / wide)); if (v > cut[n]) { a[n] -= v - cut[n]; cut[n] = v; } if (pull && t > 0 && t < L && d < 0.016) a[n] += pull * nz((r0 + t) / 0.0052, d / 0.012 + i * 3) * Math.exp(-(d / 0.0065) * (d / 0.0065)); }); }
      return this;
    }
    // something sewn on: a pocket, a flap, a label: its outline (a closed line), how thick; in: how far inside its edge it is stitched down
    pad(Q, high = 0.0012, o = {}) {
      const { a } = this, soft = o.soft || 0.0025, inn = o.in || 0, xs = Q.map(q => q[0]), ys = Q.map(q => q[1]), m = 0.006;
      return this.over(Math.min(...xs) - m, Math.min(...ys) - m, Math.max(...xs) + m, Math.max(...ys) + m, (s, y, n) => {
        let d = 1e9, c = false; for (let i = 0, j = Q.length - 1; i < Q.length; j = i++) { const [x0, y0] = Q[j], [x1, y1] = Q[i], dx = x1 - x0, dy = y1 - y0, t = clamp(((s - x0) * dx + (y - y0) * dy) / (dx * dx + dy * dy || 1), 0, 1); d = Math.min(d, Math.hypot(s - x0 - dx * t, y - y0 - dy * t)); if (y0 > y !== y1 > y && s < (x1 - x0) * (y - y0) / (y1 - y0) + x0) c = !c; }
        if (c) { a[n] += high * SM(0, soft, d) + (o.puff || 0) * SM(0, o.round || 0.03, d); if (inn) a[n] -= 0.0005 * Math.exp(-Math.pow((d - inn) / 0.0016, 2)); } else a[n] -= high * 0.35 * Math.exp(-Math.pow(d / 0.003, 2));
      });
    }
    blur(from, r) {      // a soft copy of it (r: how many dots to each side), twice over
      const { nx, ny } = this, b = new Float32Array(from.length), c = new Float32Array(from.length), k = 1 / (2 * r + 1);
      const pass = (A, B, n, m, sn, sm) => { for (let j = 0; j < m; j++) { const o = j * sm; let s = A[o] * (r + 1); for (let i = 1; i <= r; i++) s += A[o + Math.min(n - 1, i) * sn]; for (let i = 0; i < n; i++) { B[o + i * sn] = s * k; s += A[o + Math.min(n - 1, i + r + 1) * sn] - A[o + Math.max(0, i - r) * sn]; } } };
      pass(from, b, nx, ny, 1, nx); pass(b, c, ny, nx, nx, 1); pass(c, b, nx, ny, 1, nx); pass(b, c, ny, nx, nx, 1); return c;
    }
    done() {        // to a picture: how steep it is to the side and upward, and how open it lies
      const { nx, ny, a, res } = this, soft = d => Math.max(1, Math.round(d * res)), b1 = this.blur(a, soft(0.006)), b2 = this.blur(a, soft(0.018)), px = this.px = new Uint32Array(nx * ny), k = res / 2 / 1.2 * 127; this.low = this.blur(a, soft(0.010)); this.cut = null;
      for (let j = 0, n = 0; j < ny; j++) for (let i = 0; i < nx; i++, n++) { const gx = (a[i < nx - 1 ? n + 1 : n] - a[i ? n - 1 : n]) * k, gy = (a[j ? n - nx : n] - a[j < ny - 1 ? n + nx : n]) * k, o = 128 + clamp((a[n] - b1[n]) * 34000 + (a[n] - b2[n]) * 13000, -84, 34); px[n] = (128 + (gx < -127 ? -127 : gx > 127 ? 127 : gx) & 255) | (128 + (gy < -127 ? -127 : gy > 127 ? 127 : gy) & 255) << 8 | (o & 255) << 16 | 0xff000000; }
      this.a = null; return this;
    }
    at(s, y) { const { nx, ny, low, res: RS } = this, u = clamp((s + this.w / 2) * RS - 0.5, 0, nx - 1.001), v = clamp((this.y1 - y) * RS - 0.5, 0, ny - 1.001), i = Math.floor(u), j = Math.floor(v), p = u - i, q = v - j, n = j * nx + i; return (low[n] * (1 - p) + low[n + 1] * p) * (1 - q) + (low[n + nx] * (1 - p) + low[n + nx + 1] * p) * q; }      // how far it stands out here (without what is small)
  }
  const KEPT = AVATAR.loose(new Map());      // worked out once, then kept (the last forty)

  // ----------------------------------------------------------------------------- the sheet
  const ink = (hex, k = 1, a = 1) => { const c = C(hex), f = v => Math.round(255 * Math.sqrt(clamp(v * k, 0, 1))); return a < 1 ? `rgba(${ f(c.r) },${ f(c.g) },${ f(c.b) },${ a })` : `rgb(${ f(c.r) },${ f(c.g) },${ f(c.b) })`; };      // a color as the sheet has it (the material squares it)
  const mixed = (a, b, t) => { const p = C(a).lerp(C(b), t); return p.convertLinearToSRGB().getHex(); }, light = hex => { const c = C(hex); return c.r * 0.3 + c.g * 0.6 + c.b * 0.1; };
  class Patch {
    constructor(sh, w, y0, y1, x, y, S) { Object.assign(this, { sh, g: sh.g, S, w, y0, y1, x, y, r: null }); }
    X(s) { return this.x + (s + this.w / 2) * this.S; } Y(y) { return this.y + (this.y1 - y) * this.S; }
    uv(s, y) { const w = this.w / 2 - 0.0015; s = s < -w ? -w : s > w ? w : s; y = y < this.y0 + 0.0015 ? this.y0 + 0.0015 : y > this.y1 - 0.0015 ? this.y1 - 0.0015 : y; return [this.X(s) / this.sh.W, 1 - this.Y(y) / this.sh.H]; }      // (never beyond its edge: next to it lies somebody else's cloth)
    up(s, y) { return this.r ? this.r.at(s, y) : 0; }
    lie(key, make) { key += '|' + this.S; let r = KEPT.get(key); if (r) KEPT.delete(key); else { r = new Relief(this.w, this.y0, this.y1, this.S / 2); make(r); r.done(); } KEPT.set(key, r); if (KEPT.size > 40) KEPT.delete(KEPT.keys().next().value); this.r = r; this.sh.lay(r, this.x / 2, this.y / 2); return this; }
    clip(f) { const g = this.g, S = this.S; g.save(); g.beginPath(); g.rect(this.x - EDGE, this.y - EDGE, this.w * S + 2 * EDGE, (this.y1 - this.y0) * S + 2 * EDGE); g.clip(); f(g, this); g.restore(); return this; }
    fill(css) { const g = this.g, S = this.S; g.fillStyle = css; g.fillRect(this.x - EDGE, this.y - EDGE, this.w * S + 2 * EDGE, (this.y1 - this.y0) * S + 2 * EDGE); return this; }
    path(Q, shut) { const g = this.g; g.beginPath(); Q.forEach((q, i) => i ? g.lineTo(this.X(q[0]), this.Y(q[1])) : g.moveTo(this.X(q[0]), this.Y(q[1]))); if (shut) g.closePath(); return g; }
    area(Q, css) { const g = this.path(Q, true); g.fillStyle = css; g.fill(); return this; }
    dot(s, y, r, css) { const g = this.g; g.fillStyle = css; g.beginPath(); g.arc(this.X(s), this.Y(y), r * this.S, 0, 7); g.fill(); return this; }
    glow(s, y, rs, ry, css, a) { const g = this.g; g.save(); g.translate(this.X(s), this.Y(y)); g.scale(rs * this.S, ry * this.S); const q = g.createRadialGradient(0, 0, 0, 0, 0, 1); for (const [t, k] of [[0, 1], [0.4, 0.72], [0.75, 0.2], [1, 0]]) q.addColorStop(t, `rgba(${ css },${ a * k })`); g.fillStyle = q; g.fillRect(-1, -1, 2, 2); g.restore(); return this; }      // a soft spot, lighter or darker
    line(Q, wide, css, shut) { const g = this.path(Q, shut); g.setLineDash([]); g.lineJoin = 'round'; g.lineCap = 'butt'; g.lineWidth = wide * this.S; g.strokeStyle = css; g.stroke(); return this; }
    soft(Q, wide, a, css = '0,0,0', shut) { for (let i = 1; i <= 5; i++) this.line(Q, wide * i / 5, `rgba(${ css },${ a / 5 })`, shut); return this; }      // a dark (or light) line with soft edges
    stitch(Q, css, o = {}) { if (this.S < 500) return this; const g = this.path(Q, o.shut), S = this.S, w = (o.wide || 0.0011) * S; g.lineJoin = 'round'; g.lineCap = 'butt'; g.setLineDash([]); g.lineWidth = w * 2.1; g.strokeStyle = `rgba(0,0,0,${ o.dark === undefined ? 0.22 : o.dark })`; g.stroke(); g.setLineDash([(o.long || 0.0028) * S, (o.gap || 0.0010) * S]); g.lineWidth = w; g.strokeStyle = css; g.stroke(); g.setLineDash([]); return this; }
  }

  // ----------------------------------------------------------------------------- block letters: each is a few strokes, corners cut off: [how wide, [x, y, x, y, ...], ...], 6 high
  const FONT = {
    A: [4, [0, 0, 0, 4.7, 1.2, 6, 2.8, 6, 4, 4.7, 4, 0], [0, 2.5, 4, 2.5]], B: [4, [0, 3.1, 3.1, 3.1, 4, 2.2, 4, 0.9, 3.1, 0, 0, 0, 0, 6, 3, 6, 3.9, 5.1, 3.9, 4, 3.1, 3.1]], C: [4, [4, 4.7, 4, 5, 3, 6, 1, 6, 0, 5, 0, 1, 1, 0, 3, 0, 4, 1, 4, 1.3]], D: [4, [0, 0, 0, 6, 2.8, 6, 4, 4.8, 4, 1.2, 2.8, 0, 0, 0]], E: [3.7, [3.7, 6, 0, 6, 0, 0, 3.7, 0], [0, 3.1, 3, 3.1]], F: [3.6, [3.6, 6, 0, 6, 0, 0], [0, 3, 3, 3]], G: [4, [4, 4.8, 4, 5, 3, 6, 1, 6, 0, 5, 0, 1, 1, 0, 3, 0, 4, 1, 4, 2.8, 2.2, 2.8]], H: [4, [0, 0, 0, 6], [4, 0, 4, 6], [0, 3, 4, 3]], I: [0, [0, 0, 0, 6]], J: [3.6, [3.6, 6, 3.6, 1, 2.6, 0, 1, 0, 0, 1, 0, 1.4]], K: [4, [0, 0, 0, 6], [4, 6, 0.2, 2.3], [1.5, 3.4, 4, 0]], L: [3.5, [0, 6, 0, 0, 3.5, 0]], M: [5, [0, 0, 0, 6, 2.5, 2.4, 5, 6, 5, 0]], N: [4.2, [0, 0, 0, 6, 4.2, 0, 4.2, 6]], O: [4, [2, 0, 1, 0, 0, 1, 0, 5, 1, 6, 3, 6, 4, 5, 4, 1, 3, 0, 2, 0]], P: [4, [0, 0, 0, 6, 3, 6, 4, 5, 4, 3.5, 3, 2.5, 0, 2.5]], Q: [4, [2, 0, 1, 0, 0, 1, 0, 5, 1, 6, 3, 6, 4, 5, 4, 1, 3, 0, 2, 0], [2.3, 1.8, 4.2, -0.4]], R: [4, [0, 0, 0, 6, 3, 6, 4, 5, 4, 3.6, 3, 2.7, 0, 2.7], [2.2, 2.7, 4, 0]], S: [4, [4, 4.9, 4, 5, 3, 6, 1, 6, 0, 5, 0, 4, 1, 3.1, 3, 3.1, 4, 2.2, 4, 1, 3, 0, 1, 0, 0, 1, 0, 1.1]], T: [4.2, [0, 6, 4.2, 6], [2.1, 6, 2.1, 0]], U: [4, [0, 6, 0, 1, 1, 0, 3, 0, 4, 1, 4, 6]], V: [4.2, [0, 6, 2.1, 0, 4.2, 6]], W: [6, [0, 6, 1.4, 0, 3, 4.4, 4.6, 0, 6, 6]], X: [4, [0, 0, 4, 6], [0, 6, 4, 0]], Y: [4.2, [0, 6, 2.1, 2.9, 4.2, 6], [2.1, 2.9, 2.1, 0]], Z: [4, [0, 6, 4, 6, 0, 0, 4, 0]],
    0: [3.8, [1.9, 0, 1, 0, 0, 1, 0, 5, 1, 6, 2.8, 6, 3.8, 5, 3.8, 1, 2.8, 0, 1.9, 0]], 1: [2.2, [0, 4.7, 1.2, 6, 1.2, 0], [0.3, 0, 2.1, 0]], 2: [3.9, [0, 4.9, 0, 5, 1, 6, 2.9, 6, 3.9, 5, 3.9, 3.9, 0, 0.5, 0, 0, 3.9, 0]], 3: [3.9, [0, 5, 1, 6, 2.9, 6, 3.9, 5, 3.9, 4, 3, 3.1, 3.9, 2.2, 3.9, 1, 2.9, 0, 1, 0, 0, 1], [3, 3.1, 1.3, 3.1]], 4: [4.2, [3.1, 0, 3.1, 6, 0, 2.2, 0, 1.8, 4.2, 1.8]], 5: [3.9, [3.7, 6, 0.1, 6, 0.1, 3.5, 2.9, 3.5, 3.9, 2.6, 3.9, 1, 2.9, 0, 1, 0, 0, 1]], 6: [3.9, [3.7, 5.2, 2.9, 6, 1, 6, 0, 5, 0, 1, 1, 0, 2.9, 0, 3.9, 1, 3.9, 2.6, 2.9, 3.5, 0, 3.5]], 7: [3.8, [0, 6, 3.8, 6, 3.8, 5.4, 1.4, 0]], 8: [3.9, [1, 3.1, 0.1, 4, 0.1, 5, 1, 6, 2.9, 6, 3.8, 5, 3.8, 4, 2.9, 3.1, 1, 3.1, 0, 2.2, 0, 1, 1, 0, 2.9, 0, 3.9, 1, 3.9, 2.2, 2.9, 3.1]], 9: [3.9, [0.2, 0.8, 1, 0, 2.9, 0, 3.9, 1, 3.9, 5, 2.9, 6, 1, 6, 0, 5, 0, 3.4, 1, 2.5, 3.9, 2.5]],
    ' ': [1.6], '-': [2, [0.4, 3, 1.6, 3]], '.': [0, [0, 0, 0.02, 0]], ',': [0, [0.1, 0, -0.1, -0.6]], '!': [0, [0, 6, 0, 2.7], [0, 0, 0.02, 0]], '?': [3.6, [0, 4.9, 0, 5, 1, 6, 2.6, 6, 3.6, 5, 3.6, 4, 1.8, 2.7, 1.8, 2.5], [1.8, 0, 1.82, 0]], "'": [0, [0, 6, 0, 5]], '&': [4.6, [4.6, 0, 0.7, 4.6, 0.7, 5.2, 1.4, 6, 2.4, 6, 3, 5.2, 3, 4.5, 0, 2.2, 0, 0.9, 0.9, 0, 2.6, 0, 4.4, 2.3]], '#': [4, [1.1, 0, 1.7, 6], [2.7, 0, 3.3, 6], [0.2, 4, 4.2, 4], [0, 2, 4, 2]], '+': [3, [0.4, 3, 2.6, 3], [1.5, 1.9, 1.5, 4.1]], '/': [2.6, [0, 0, 2.6, 6]], ':': [0, [0, 1.4, 0.02, 1.4], [0, 4.2, 0.02, 4.2]]
  };
  // a word (or a number) with its middle at x, standing on y, so high, not wider than `room` (dots). o.fill, o.edge: colors; bold: how thick; arch: how far the middle is above the ends
  function word(g, text, x, y, high, o = {}) {
    const up = String(text).normalize('NFD').replace(/[\u0300-\u036f]/g, '').toUpperCase(), T = Array.from(up), bold = o.bold || 1.25, gap = bold + 0.75, k = high / (6 + bold), other = T.some(q => !FONT[q]); let wide = T.reduce((s, q) => s + (FONT[q] ? FONT[q][0] : 4) + gap, -gap) + bold, sx = Math.min(1, (o.room || 1e9) / (wide * k)); g.save(); g.lineJoin = 'miter'; g.miterLimit = 1.9; g.lineCap = 'square';
    if (other) { g.font = `900 ${ high }px Overpass, "Arial Black", "Segoe UI", system-ui, sans-serif`; g.textAlign = 'center'; g.textBaseline = 'alphabetic'; const s = String(text).toUpperCase(), m = Math.min(1, (o.room || 1e9) / g.measureText(s).width); g.translate(x, y); g.scale(m, 1); if (o.edge) { g.strokeStyle = o.edge; g.lineWidth = high * 0.12; g.lineJoin = 'round'; g.strokeText(s, 0, 0); } g.fillStyle = o.fill; g.fillText(s, 0, 0); g.restore(); return high; }      // (letters it does not know: from the computer's own)
    const draw = (w, css) => { g.strokeStyle = css; g.lineWidth = w * k; let u = -wide / 2 + bold / 2; for (const q of T) { const F = FONT[q], m = (u + F[0] / 2) / (wide / 2 || 1), a = o.arch ? -m * o.arch / (wide * k * sx) * 4 : 0; g.save(); g.translate(x + (u + F[0] / 2) * k * sx, y - (o.arch || 0) * (1 - m * m) - bold / 2 * k); g.rotate(-Math.atan(a) * 0.5); g.scale(sx, 1); for (let i = 1; i < F.length; i++) { const L = F[i]; g.beginPath(); for (let j = 0; j < L.length; j += 2) g[j ? 'lineTo' : 'moveTo']((L[j] - F[0] / 2) * k, -L[j + 1] * k); if (L.length > 6 && L[0] === L[L.length - 2] && L[1] === L[L.length - 1]) g.closePath(); g.stroke(); } g.restore(); u += F[0] + gap; } };
    if (o.edge) draw(bold + (o.rim || 0.62) * 2, o.edge); draw(bold, o.fill); g.restore(); return high;
  }

  // ----------------------------------------------------------------------------- patterns: dye(patch, { pattern, a, b, seed, at: [s, y] the middle of the figure (tie-dye) })
  const TILE = {}; const tile = (key, w, h, f) => TILE[key] || (TILE[key] = (() => { const c = mkCanvas(w, h); f(c.getContext('2d'), w, h); return c; })());
  const PATTERNS = { plain: 'Plain', marl: 'Heather', stripes: 'Stripes', wide: 'Wide stripes', pins: 'Pinstripes', plaid: 'Plaid', check: 'Check', block: 'Color block', dots: 'Dots', flowers: 'Flowers', camo: 'Camouflage', tiedye: 'Tie-dye' };
  function dye(p, o) {
    const { g, S } = p, A = o.a, B = o.b === undefined ? A : o.b, wA = p.w / 2 + 0.01, k0 = Math.floor(p.y0 / 0.01), rows = (step, f) => { for (let i = Math.floor((p.y0 - 0.02) / step); i * step < p.y1 + 0.02; i++) f(i * step, i); }, cols = (step, f) => { for (let i = -Math.ceil(wA / step); i * step <= wA; i++) f(i * step, i); }, bar = (y, h, css) => { g.fillStyle = css; g.fillRect(p.X(-wA), p.Y(y + h / 2), 2 * wA * S, h * S); }, post = (s, w, css) => { g.fillStyle = css; g.fillRect(p.X(s - w / 2), p.Y(p.y1 + 0.02), w * S, (p.y1 - p.y0 + 0.04) * S); }; p.fill(ink(A));
    // drawn dot by dot on something coarser (res dots to a meter), then laid over it
    const cloud = (res, f) => { const w = Math.ceil(2 * wA * res), h = Math.ceil((p.y1 - p.y0 + 0.02) * res), c = mkCanvas(w, h), x = c.getContext('2d'), im = x.createImageData(w, h), d = im.data; for (let j = 0, n = 0; j < h; j++) for (let i = 0; i < w; i++, n += 4) f((i + 0.5) / res - wA, p.y1 + 0.01 - (j + 0.5) / res, d, n); x.putImageData(im, 0, 0); g.imageSmoothingEnabled = true; g.drawImage(c, p.X(-wA), p.Y(p.y1 + 0.01), w / res * S, h / res * S); }, rgb = hex => { const c = C(hex); return [c.r, c.g, c.b].map(v => 255 * Math.sqrt(v)); };
    return p.clip(() => {
      switch (o.pattern) {
        case 'marl': g.fillStyle = g.createPattern(tile('marl', 256, 256, (x, w, h) => { const r = mulberry(77); for (let i = 0; i < 5200; i++) { x.fillStyle = r() < 0.5 ? `rgba(255,255,255,${ 0.05 + 0.13 * r() })` : `rgba(0,0,0,${ 0.05 + 0.13 * r() })`; const a = r() * w, b = r() * h, l = 3 + r() * 9; x.fillRect(a, b, l, 1); if (a + l > w) x.fillRect(a - w, b, l, 1); } }), 'repeat'); g.fillRect(p.x - EDGE, p.y - EDGE, 9999, 9999); break;
        case 'stripes': rows(0.032, y => bar(y, 0.013, ink(B))); break;
        case 'wide': rows(0.13, y => { bar(y, 0.065, ink(B)); bar(y + 0.0365, 0.006, ink(mixed(A, B, 0.5), 1.1)); bar(y - 0.0365, 0.006, ink(mixed(A, B, 0.5), 1.1)); }); break;
        case 'pins': cols(0.016, s => post(s, 0.0012, ink(B, 1, 0.75))); break;
        case 'plaid': { const D = mixed(A, 0x000000, 0.72), L = light(A) > 0.5 ? mixed(A, B, 0.6) : mixed(A, 0xfff4dc, 0.75), P = 0.098, one = (f, v) => { f((s) => { v(s, 0.040, ink(B, 1, 0.60)); v(s + P / 2, 0.014, ink(D, 1, 0.50)); v(s + P / 2 - 0.014, 0.0030, ink(L, 1, 0.55)); v(s + P / 2 + 0.014, 0.0030, ink(L, 1, 0.55)); v(s, 0.0035, ink(D, 1, 0.45)); }); }; one(f => cols(P, f), post); one(f => rows(P, f), bar); g.fillStyle = g.createPattern(tile('twill', 6, 6, x => { x.strokeStyle = 'rgba(0,0,0,0.13)'; x.lineWidth = 1.4; for (const q of [-6, 0, 6]) { x.beginPath(); x.moveTo(q, 6); x.lineTo(q + 6, 0); x.stroke(); } }), 'repeat'); g.fillRect(p.x - EDGE, p.y - EDGE, 9999, 9999); break; }
        case 'check': cols(0.020, s => post(s, 0.010, ink(B, 1, 0.55))); rows(0.020, y => bar(y, 0.010, ink(B, 1, 0.55))); break;
        case 'block': { const y = o.cut === undefined ? 1.235 : o.cut; g.fillStyle = ink(B); g.fillRect(p.X(-wA), p.Y(p.y1 + 0.02), 2 * wA * S, (p.y1 + 0.02 - y) * S); bar(y, 0.008, ink(light(A) > 0.35 && light(B) > 0.35 ? mixed(A, 0x000000, 0.6) : 0xf2efe6)); break; }
        case 'dots': for (let j = Math.floor(p.y0 / 0.017) - 1; j * 0.017 < p.y1 + 0.02; j++) cols(0.034, s => p.dot(s + (j & 1) * 0.017, j * 0.017, 0.0052, ink(B))); break;
        case 'flowers': { const r = mulberry(411 + (o.seed || 0)), leaf = mixed(B, 0x2f5a3a, 0.65), pale = mixed(B, 0xffffff, 0.55); for (let j = Math.floor(p.y0 / 0.040) - 1; j * 0.040 < p.y1 + 0.03; j++) cols(0.046, s => { const x = s + (j & 1) * 0.023 + (r() - 0.5) * 0.016, y = j * 0.040 + (r() - 0.5) * 0.016, z = 0.0095 + 0.0050 * r(), a = r() * 7; for (let i = 0; i < 2; i++) { const b = a + 1.2 + i * 2.6, q = [Math.cos(b), Math.sin(b)], n = [-q[1], q[0]]; p.area(Array.from({ length: 9 }, (_, t) => { const u = t / 8 * Math.PI * 2, l = z * (1.55 + 0.75 * Math.cos(u)), v = z * 0.27 * Math.sin(u); return [x + q[0] * l + n[0] * v, y + q[1] * l + n[1] * v]; }), ink(leaf)); } const big = r() < 0.6; for (let i = 0; i < 5; i++) { const b = a + i * TAU / 5; p.dot(x + Math.cos(b) * z * 0.56, y + Math.sin(b) * z * 0.56, z * 0.46, ink(big ? B : pale)); } p.dot(x, y, z * 0.27, ink(big ? 0xf0d488 : B)); }); break; }
        case 'camo': { const T = [mixed(A, 0x000000, 0.62), B, mixed(A, 0xe8dcb8, 0.45)].map(rgb); T.forEach((q, i) => cloud(420, (s, y, d, n) => { const u = s * 9 + i * 31.7, v = y * 15 + i * 11.3, w = nz(u + 0.8 * nz(u * 1.7, v * 1.7 + 9), v + 0.8 * nz(u * 1.7 + 40, v * 1.7)) + 0.38 * nz(u * 3.1, v * 3.1 + 5); d[n] = q[0]; d[n + 1] = q[1]; d[n + 2] = q[2]; d[n + 3] = 255 * clamp((w - 0.20 - 0.06 * i) * 24, 0, 1); })); break; }
        case 'tiedye': { const T = [rgb(A), rgb(B), rgb(0xf6f1e6), rgb(mixed(A, B, 0.5))], [cs, cy] = o.at || [0.03, 1.20]; cloud(260, (s, y, d, n) => { const x = s - cs, h = y - cy, r = Math.hypot(x, h), a = Math.atan2(h, x), u = (a / TAU * 3 + r * 7.5 + 0.35 * nz(x * 16, h * 16) + 0.18 * nz(a * 11, r * 40)) % 1 * 4, i = ((Math.floor(u) % 4) + 4) % 4, f = SM(0.15, 0.85, u - Math.floor(u)), P = T[i], Q = T[(i + 1) % 4], e = 1 - 0.25 * Math.max(0, nz(a * 26, r * 9)); for (let k = 0; k < 3; k++) d[n + k] = lerp(P[k], Q[k], f) * e; d[n + 3] = 255; }); break; }
      }
    });
  }

  // ----------------------------------------------------------------------------- prints. Each draws itself in a box from -1 to 1 (y down): f(g, { a: its color, b: the cloth's, l, d: lighter and darker })
  const poly = (g, Q, css) => { g.beginPath(); for (let i = 0; i < Q.length; i += 2) g[i ? 'lineTo' : 'moveTo'](Q[i], Q[i + 1]); g.closePath(); g.fillStyle = css; g.fill(); };
  const fir = (g, x, y, h, css, seed = 1) => { const r = mulberry(seed * 31 + 7), n = 7, L = [], R = []; for (let i = 0; i < n; i++) { const t = (i + 1) / n, w = h * 0.30 * (0.16 + 0.84 * t), yy = y - h + h * 0.90 * t; L.push([x - w * (0.92 + 0.16 * r()), yy], [x - w * 0.50, yy - h * 0.022]); R.push([x + w * (0.92 + 0.16 * r()), yy], [x + w * 0.50, yy - h * 0.022]); } poly(g, [x, y - h, ...R.flat(), x + h * 0.022, y - h * 0.12, x + h * 0.022, y, x - h * 0.022, y, x - h * 0.022, y - h * 0.12, ...L.reverse().map(q => q).flat()], css); };
  const PRINTS = {
    mountains: ['Mountains', (g, q) => { g.save(); g.beginPath(); g.arc(0, 0, 0.93, 0, 7); g.clip(); g.fillStyle = q.l; g.fillRect(-1, -1, 2, 2); g.fillStyle = q.w; g.beginPath(); g.arc(0.34, -0.42, 0.20, 0, 7); g.fill(); poly(g, [-1.1, 0.5, -0.78, -0.02, -0.60, 0.12, -0.30, -0.30, 0.02, 0.10, 0.40, -0.16, 0.62, 0.05, 0.80, -0.06, 1.1, 0.4, 1.1, 1, -1.1, 1], q.m); poly(g, [-0.92, 0.72, -0.12, -0.50, 0.06, -0.34, 0.20, -0.10, 0.36, 0.02, 0.96, 0.74], q.a); poly(g, [-0.12, -0.50, 0.06, -0.34, 0.20, -0.10, 0.10, -0.05, 0.03, -0.17, -0.06, 0.02, -0.15, -0.14, -0.25, 0.0, -0.30, -0.10, -0.40, -0.075], q.w); g.fillStyle = q.d; g.fillRect(-1, 0.62, 2, 0.5); for (let i = 0; i < 11; i++) fir(g, -0.92 + i * 0.185, 0.76 + 0.05 * Math.sin(i * 2.1), 0.36 + 0.12 * Math.sin(i * 3.7), q.d, i + 2); g.restore(); g.strokeStyle = q.a; g.lineWidth = 0.055; g.beginPath(); g.arc(0, 0, 0.965, 0, 7); g.stroke(); }],
    tree: ['Evergreens', (g, q) => { fir(g, -0.52, 0.72, 1.05, q.m, 3); fir(g, 0.55, 0.72, 1.22, q.m, 5); fir(g, 0, 0.78, 1.72, q.a, 1); g.strokeStyle = q.a; g.lineWidth = 0.045; g.lineCap = 'round'; for (const [x, y, l] of [[-0.02, 0.84, 0.95], [0.10, 0.93, 0.55]]) { g.beginPath(); g.moveTo(x - l, y); g.lineTo(x + l, y); g.stroke(); } }],
    sun: ['Sun', (g, q) => { const G = g.createLinearGradient(0, -0.8, 0, 0.8); G.addColorStop(0, q.l); G.addColorStop(0.5, q.a); G.addColorStop(1, q.m); g.save(); g.beginPath(); for (let y = -0.85, i = 0; y < 0.85; i++) { const h = Math.max(0.07, 0.62 - i * 0.16); g.rect(-1, y, 2, h); y += h + 0.030 + 0.014 * i; } g.clip(); g.beginPath(); g.arc(0, 0, 0.82, 0, 7); g.fillStyle = G; g.fill(); g.restore(); }],
    wave: ['Wave', (g, q) => { g.save(); g.beginPath(); g.arc(0, 0, 0.93, 0, 7); g.clip(); g.fillStyle = q.l; g.fillRect(-1, -1, 2, 2); g.fillStyle = q.w; g.beginPath(); g.arc(-0.40, -0.40, 0.22, 0, 7); g.fill(); const W = (css, o) => { g.fillStyle = css; g.beginPath(); g.moveTo(-1.1, 0.42 + o); g.bezierCurveTo(-0.55, 0.40 + o, -0.32, 0.10 + o, -0.12, -0.30 + o); g.bezierCurveTo(0.06, -0.66 + o, 0.52, -0.72 + o, 0.70, -0.32 + o); g.bezierCurveTo(0.74, -0.16 + o, 0.66, -0.02 + o, 0.52, 0.02 + o); g.bezierCurveTo(0.56, -0.14 + o, 0.46, -0.28 + o, 0.30, -0.24 + o); g.bezierCurveTo(0.10, -0.16 + o, 0.16, 0.36 + o, 1.1, 0.36 + o); g.lineTo(1.1, 1.2); g.lineTo(-1.1, 1.2); g.closePath(); g.fill(); }; W(q.w, -0.055); W(q.a, 0); g.strokeStyle = q.l; g.lineWidth = 0.035; g.lineCap = 'round'; for (let i = 0; i < 3; i++) { g.beginPath(); g.moveTo(-0.95, 0.60 + i * 0.13); g.bezierCurveTo(-0.50, 0.56 + i * 0.13, -0.24, 0.30 + i * 0.16, -0.07 + i * 0.05, 0.0 + i * 0.20); g.stroke(); } g.strokeStyle = q.w; for (let i = 0; i < 3; i++) { g.beginPath(); for (let x = -1; x <= 1.01; x += 0.05) g[x > -1 ? 'lineTo' : 'moveTo'](x, 0.70 + i * 0.13 + 0.022 * Math.sin(x * 9 + i * 2)); g.lineWidth = 0.022; g.stroke(); } g.fillStyle = q.w; for (const [x, y, r] of [[0.60, 0.10, 0.030], [0.44, 0.12, 0.022], [0.72, 0.02, 0.020], [0.80, -0.20, 0.026], [0.30, -0.10, 0.020]]) { g.beginPath(); g.arc(x, y, r, 0, 7); g.fill(); } g.restore(); g.strokeStyle = q.a; g.lineWidth = 0.055; g.beginPath(); g.arc(0, 0, 0.965, 0, 7); g.stroke(); }],
    heart: ['Heart', (g, q) => { const H = k => { g.beginPath(); g.moveTo(0, 0.78 * k); g.bezierCurveTo(-1.25 * k, 0.02 * k, -0.86 * k, -0.86 * k, -0.40 * k, -0.76 * k); g.bezierCurveTo(-0.16 * k, -0.71 * k, -0.04 * k, -0.54 * k, 0, -0.40 * k); g.bezierCurveTo(0.04 * k, -0.54 * k, 0.16 * k, -0.71 * k, 0.40 * k, -0.76 * k); g.bezierCurveTo(0.86 * k, -0.86 * k, 1.25 * k, 0.02 * k, 0, 0.78 * k); g.closePath(); }; H(1); g.fillStyle = q.a; g.fill(); g.strokeStyle = q.l; g.lineWidth = 0.07; g.lineCap = 'round'; g.beginPath(); g.arc(-0.40, -0.32, 0.26, 3.3, 4.6); g.stroke(); }],
    bolt: ['Bolt', (g, q) => { const B = [0.18, -0.98, -0.52, 0.14, -0.06, 0.14, -0.24, 0.98, 0.54, -0.22, 0.06, -0.22, 0.40, -0.98]; g.save(); g.translate(0.07, 0.07); poly(g, B, q.d); g.restore(); poly(g, B, q.a); }],
    star: ['Star', (g, q) => { const Q = (r, k) => Array.from({ length: 10 }, (_, i) => { const a = -Math.PI / 2 + i * Math.PI / 5, l = r * (i % 2 ? k : 1); return [Math.cos(a) * l, 0.06 + Math.sin(a) * l]; }).flat(); poly(g, Q(1, 0.42), q.a); poly(g, Q(0.80, 0.42), q.b); poly(g, Q(0.62, 0.42), q.a); }],
    smile: ['Smile', (g, q) => { g.fillStyle = q.a; g.beginPath(); g.arc(0, 0, 0.90, 0, 7); g.fill(); g.fillStyle = g.strokeStyle = q.b; for (const m of [-1, 1]) { g.beginPath(); g.ellipse(m * 0.29, -0.24, 0.085, 0.19, 0, 0, 7); g.fill(); } g.lineWidth = 0.10; g.lineCap = 'round'; g.beginPath(); g.arc(0, 0.02, 0.54, 0.32, Math.PI - 0.32); g.stroke(); for (const m of [-1, 1]) { g.beginPath(); g.moveTo(m * 0.44, 0.24); g.lineTo(m * 0.59, 0.14); g.stroke(); } }],
    rain: ['Rain cloud', (g, q) => { g.fillStyle = q.a; for (const [x, y, r] of [[-0.42, -0.18, 0.30], [-0.06, -0.38, 0.40], [0.40, -0.20, 0.32]]) { g.beginPath(); g.arc(x, y, r, 0, 7); g.fill(); } g.beginPath(); g.moveTo(-0.44, 0.12); g.lineTo(0.42, 0.12); g.lineTo(0.42, -0.2); g.lineTo(-0.44, -0.2); g.fill(); g.strokeStyle = q.l; g.lineWidth = 0.085; g.lineCap = 'round'; for (let i = 0; i < 4; i++) for (let j = 0; j < 2; j++) { const x = -0.40 + i * 0.28 - j * 0.10, y = 0.32 + j * 0.30 + (i % 2) * 0.10; g.beginPath(); g.moveTo(x, y); g.lineTo(x - 0.06, y + 0.17); g.stroke(); } }],
    bird: ['Crow', (g, q) => { g.fillStyle = q.a; g.beginPath(); g.moveTo(-0.95, 0.60); g.bezierCurveTo(-0.62, 0.36, -0.46, 0.02, -0.12, -0.20); g.bezierCurveTo(0.02, -0.30, 0.10, -0.62, 0.42, -0.66); g.bezierCurveTo(0.58, -0.68, 0.68, -0.60, 0.72, -0.50); g.lineTo(1.0, -0.40); g.lineTo(0.72, -0.34); g.bezierCurveTo(0.70, 0.02, 0.52, 0.34, 0.14, 0.42); g.bezierCurveTo(-0.16, 0.48, -0.40, 0.44, -0.58, 0.56); g.lineTo(-0.92, 0.74); g.closePath(); g.fill(); g.strokeStyle = q.a; g.lineWidth = 0.05; g.lineCap = 'round'; for (const x of [0.06, 0.24]) { g.beginPath(); g.moveTo(x, 0.38); g.lineTo(x + 0.03, 0.78); g.moveTo(x - 0.10, 0.80); g.lineTo(x + 0.15, 0.78); g.stroke(); } g.strokeStyle = q.b; g.lineWidth = 0.035; g.beginPath(); g.moveTo(0.30, -0.16); g.bezierCurveTo(0.22, 0.10, -0.06, 0.26, -0.40, 0.34); g.stroke(); g.fillStyle = q.b; g.beginPath(); g.arc(0.52, -0.48, 0.045, 0, 7); g.fill(); }]
  };
  // o: id (one of PRINTS, 'word' or 'number'), s, y: its middle, wide: in meters, a: its color, b: the cloth under it, edge: a second color, text, worn: how much of it has gone in the wash
  function print(p, o) {
    if (!o.text && !PRINTS[o.id]) return p; const S = p.S, w = Math.ceil(o.wide * S * 1.06), tall = PRINTS[o.id] ? w : Math.ceil(o.high * S * 1.5), c = mkCanvas(w, tall), g = c.getContext('2d'), L = light(o.a), pale = 0xfaf4e6;
    if (PRINTS[o.id]) { g.translate(w / 2, w / 2); g.scale(o.wide * S / 2, o.wide * S / 2); PRINTS[o.id][1](g, { a: ink(o.a), b: ink(o.b), w: ink(light(o.b) > 0.55 && L < 0.5 ? o.b : pale), l: ink(mixed(o.a, pale, L > 0.7 ? 0.0 : 0.55), L > 0.7 ? 0.72 : 1), m: ink(mixed(o.a, L > 0.35 ? 0x20242c : pale, 0.30)), d: ink(mixed(o.a, 0x0c0e12, 0.62)) }); }
    else word(g, o.text, w / 2, tall * 0.5 + o.high * S * 0.5 + (o.arch || 0) * S * 0.5, o.high * S, { fill: ink(o.a), edge: o.edge === undefined ? null : ink(o.edge), room: o.wide * S, arch: (o.arch || 0) * S, bold: o.bold, rim: o.rim });
    if (o.worn !== 0) { g.setTransform(1, 0, 0, 1, 0, 0); g.globalCompositeOperation = 'destination-out'; const r = mulberry(909); for (let i = 0; i < w * tall / 300 * (o.worn || 0.35); i++) { const x = r() * w, y = r() * tall, k = nz(x / S * 26, y / S * 26); if (k > 0.05) { g.fillStyle = `rgba(0,0,0,${ 0.25 + 0.5 * r() })`; g.fillRect(x, y, S * 0.0006 + r() * S * 0.0016, S * 0.0005 + r() * S * 0.0008); } } }
    p.clip(q => { q.globalAlpha = 0.96; q.drawImage(c, p.X(o.s) - w / 2, p.Y(o.y) - tall / 2); }); return p;
  }
  const DESK = {};      // by size: the canvas and the numbers that a sheet is made on. One does for all, as what is painted goes to the graphics card at once
  class Sheet {
    constructor(k = 1) {      // k: how fine: 1 for somebody who is looked at from close by
      this.k = k; this.W = W * k; this.H = H * k; this.S = S * k; const d = DESK[k] || (DESK[k] = (() => { const c = mkCanvas(W * k, H * k); return { c, g: c.getContext('2d'), re: new Uint32Array(W * k * H * k / 4) }; })()); Object.assign(this, d);
      this.tex = new THREE.CanvasTexture(this.c); this.rel = new THREE.DataTexture(new Uint8Array(this.re.buffer), this.W / 2, this.H / 2, THREE.RGBAFormat); this.rel.magFilter = THREE.LinearFilter; this.rel.minFilter = THREE.LinearMipmapLinearFilter; this.rel.generateMipmaps = true; this.tex.anisotropy = this.rel.anisotropy = 8;
      this.free = [[0, 0, this.W, this.H]]; this.g.setTransform(1, 0, 0, 1, 0, 0); this.g.clearRect(0, 0, this.W, this.H); this.re.fill(0xff808080);
    }
    // room for a patch: so wide, from this height to that one; fine: how much finer than the rest it is painted. (free: what is still empty, as large as each can be, so that they overlap.) If there is no room left it is painted coarser
    take(w, y0, y1, fine = 1) {
      for (;; fine *= 0.8) {
        const S = this.S * fine, pw = 2 * Math.ceil((w * S + 2 * EDGE) / 2), ph = 2 * Math.ceil(((y1 - y0) * S + 2 * EDGE) / 2); let b = null, best = 1e9; for (const [x, y, fw, fh] of this.free) if (fw >= pw && fh >= ph) { const k = Math.min(fw - pw, fh - ph) + y * 0.02; if (k < best) { best = k; b = [x, y]; } } if (!b) { if (fine > 0.05) continue; b = [0, 0]; }
        const [X, Y] = b, out = []; for (const [x, y, fw, fh] of this.free) { if (X >= x + fw || X + pw <= x || Y >= y + fh || Y + ph <= y) { out.push([x, y, fw, fh]); continue; } if (X > x) out.push([x, y, X - x, fh]); if (X + pw < x + fw) out.push([X + pw, y, x + fw - X - pw, fh]); if (Y > y) out.push([x, y, fw, Y - y]); if (Y + ph < y + fh) out.push([x, Y + ph, fw, y + fh - Y - ph]); }
        this.free = out.filter((p, i) => p[2] > 20 && p[3] > 20 && !out.some((q, j) => i !== j && p[0] >= q[0] && p[1] >= q[1] && p[0] + p[2] <= q[0] + q[2] && p[1] + p[3] <= q[1] + q[3] && (i > j || p[2] !== q[2] || p[3] !== q[3]))); return new Patch(this, w, y0, y1, X + EDGE, Y + EDGE, S);
      }
    }
    lay(r, x, y) { const RW = this.W / 2, RH = this.H / 2; for (let j = 0; j < r.ny; j++) { const to = (RH - 1 - y - j) * RW + x; if (to >= 0) this.re.set(r.px.subarray(j * r.nx, (j + 1) * r.nx), to); } }
    done() { this.tex.needsUpdate = this.rel.needsUpdate = true; renderer.initTexture(this.tex); renderer.initTexture(this.rel); this.g = this.re = null; return this; }
    on(U) { U.uPr.value = this.tex; U.uRe.value = this.rel; U.uSh.value.set(W / S, H / S); }
    dispose() { this.tex.dispose(); this.rel.dispose(); }
  }
  return { GLSL, Sheet, sheet: k => new Sheet(k), Patch, Relief, nz, ink, mixed, light, dye, print, word, PATTERNS, PRINTS, S, W, H };
})();
