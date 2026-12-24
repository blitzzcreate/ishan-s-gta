// =====================================================================================
// The player's character: who they are, what they wear, and the one detailed figure they are drawn as (everybody else in the streets is a figure of 49_people.js).
// A character is a flat list of plain values, one for each field. What fields there are, and what can be picked for each, is told by the files that make the
// pieces: 49_avatar_body.js, 49_avatar_head.js and 49_avatar_wear.js. The Character screen in the garage (86_closet.js) is made from the same lists.
//   AVATAR.me                 the character in use
//   AVATAR.wear(o)            change some of it. AVATAR.hooks: functions that are told of a change
//   AVATAR.clean(o)           a whole and valid character out of anything at all (a saved game, a ready-made look)
//   AVATAR.field(key, o)      a field: { tab, group, name, kind, def, when(c), see } and, by its kind: 'pick' (one of the items added to it), 'color' (0xrrggbb; with
//                             none: 'Same as the hair' it can be -1 as well; swatches: [[name, color], ...]), 'slide' (lo, hi, ends: ['Slim', 'Heavy']), 'flag' (true or
//                             false), 'text' (max: how many characters). when: whether it is any use with the rest as it is; see: what the camera looks at meanwhile
//                             (body, face, hair, chest, back, legs, feet, hands)
//   AVATAR.item(key, id, o)   something to pick for a field: { name, make(K, c), cover(c) }
//   AVATAR.part(f)            f(K, c): something everybody has
//   AVATAR.axes(f)           f(c) -> { axis: how far } of the body's shape (HUMAN.AXES): every file tells what its fields change. K.S.P: every point of the body somebody has
//   AVATAR.after(f)          f(figure, K, c): told whenever a figure has been dressed (its uniforms: figure.U)
//   AVATAR.skull(f)           f(c) -> (a, y, off, plain) -> [x, y, z]: the surface of the head (K.S.head); plain: without nose, eye sockets and so on, for what lies over it
//   AVATAR.look(name, c)      a ready-made look
//   AVATAR.tidy(most)         lets go of what has been made for people nobody shows any more, and of kept pieces down to so many bytes -> how many are left (when one leaves the garage)
//   K.coarse                  what is made will be seen small: above 0, leave out what cannot be seen then (a layer with whole: true is not thinned out afterwards, but has to do with less by itself)
//   AVATAR.layer(id, o)       a mesh of its own with a material of its own, beside 'solid' and 'clear': { mat: U -> material (U: the figure's uniforms; BEND bends it), cast, order }. Pieces for it go into K.buf[id]
//   new AVATAR.Figure(parent) the figure: dress(c), at(x, y, z, h) or like(somebody in a Crowd), move(dt, t, how), show(yes), dispose()
//
// The figure at rest stands straight with its soles on the ground, facing +z, arms hanging, its right side at +x. All pieces are made in that pose, and the graphics card bends them: K.on('leg', m)
// and so on say what a piece hangs on (m: 1 right, -1 left). The joints: ankle 0.085, knee 0.475, hip 0.90, waist 0.95 to 1.10, wrist 0.868, elbow 1.122, shoulder 1.395, neck 1.50 (meters up); the
// middle of the head is at 1.62.
// =====================================================================================
const AVATAR = (() => {
  const { sup, tab, bell, bodyAt, bodyFem, headAt, headFem, leg, shin, arm, bare, HY, HZ } = MAN.kit, TAU = Math.PI * 2, SM = smooth01;
  const TABS = [['body', 'Body'], ['face', 'Face'], ['hair', 'Hair'], ['head', 'Hats and glasses'], ['top', 'Tops'], ['legs', 'Bottoms'], ['shoes', 'Shoes'], ['extra', 'Extras'], ['manner', 'Manner']];
  const KIND = { skin: 0, cloth: 1, knit: 2, denim: 3, leather: 4, shiny: 5, hair: 6, rubber: 7, plastic: 8, metal: 9, eye: 10, lens: 11, rib: 12, fleece: 13, wool: 14, nylon: 15, canvas: 16, suede: 17 };      // what a piece is made of (the shader below knows what each looks like; cloth and leather: 49_avatar_cloth.js)

  // ----------------------------------------------------------------------------- what can be chosen
  const FIELDS = [], BY = {}, ITEMS = {}, PARTS = [], AFTER = [], LOOKS = [], LAYERS = {}, hooks = []; let mine = null, rev = 0, skull = null;
  function field(key, o) { const f = Object.assign({ key, tab: 'body', name: key, see: 'body' }, o); if (f.kind === 'slide') { if (f.lo === undefined) f.lo = -1; if (f.hi === undefined) f.hi = 1; } BY[key] = f; FIELDS.push(f); if (f.kind === 'pick' && !ITEMS[key]) ITEMS[key] = {}; return f; }
  function item(key, id, o) { (ITEMS[key] || (ITEMS[key] = {}))[id] = Object.assign({ id, name: id }, o); }
  const has = (o, k) => Object.prototype.hasOwnProperty.call(o, k), words = (s, n) => Array.from(String(s || '').replace(/[\u0000-\u001f\u007f]/g, ' ').replace(/\s+/g, ' ')).slice(0, n).join('').trim();
  function clean(o) {
    const c = {}; if (!o || typeof o !== 'object') o = {};
    for (const f of FIELDS) { const v = has(o, f.key) ? o[f.key] : undefined; c[f.key] = f.kind === 'pick' ? (typeof v === 'string' && has(ITEMS[f.key], v) ? v : f.def) : f.kind === 'color' ? (Number.isInteger(v) && v >= (f.none ? -1 : 0) && v <= 0xffffff ? v : f.def) : f.kind === 'slide' ? (typeof v === 'number' && isFinite(v) ? clamp(v, f.lo, f.hi) : f.def) : f.kind === 'flag' ? (typeof v === 'boolean' ? v : f.def) : typeof v === 'string' ? words(v, f.max || 16) : f.def; }
    return c;
  }
  const me = () => mine || (mine = clean(null));
  function wear(o) { const was = JSON.stringify(me()); mine = clean(Object.assign({}, mine, o)); if (JSON.stringify(mine) === was) return false; rev++; for (const f of hooks) f(mine); return true; }
  const chosen = c => FIELDS.filter(f => f.kind === 'pick' && (!f.when || f.when(c))).map(f => ITEMS[f.key][c[f.key]]).filter(Boolean);

  // ----------------------------------------------------------------------------- the body somebody has: its surface at rest. a goes round (a quarter turn is straight ahead), y up, off: how far out of it
  field('name', { tab: 'body', name: 'Name', kind: 'text', max: 16, def: '' });
  field('frame', { tab: 'body', name: 'Frame', kind: 'slide', lo: 0, hi: 1, def: 0, ends: ['Straight', 'Curved'] });
  field('height', { tab: 'body', name: 'Height', kind: 'slide', def: 0, ends: ['Short', 'Tall'] });
  field('build', { tab: 'body', name: 'Build', kind: 'slide', def: 0, ends: ['Slim', 'Heavy'] });
  field('shoulders', { tab: 'body', name: 'Shoulders', kind: 'slide', def: 0, ends: ['Narrow', 'Broad'] });
  // It is a real one (HUMAN, 49_human.js), changed along its axes. What the files say about somebody's shape is added up: AVATAR.axes(c => ({ hips: 0.3, noseW: -0.2, ... }))
  const AXES = []; let form = null;
  function shape(c) {
    const ax = {}; for (const f of AXES) { const o = f(c); for (const k in o) if (o[k]) ax[k] = (ax[k] || 0) + o[k]; } const key = JSON.stringify([ax, c.height]), own = skull && skull(c);      // (own: the head's surface as its own file tells it: 49_avatar_head.js)
    if (!form || form.key !== key) {
      const P = HUMAN.shape(ax), has = {}, on = n => has[n] || (has[n] = HUMAN.surface(n, P)), dx = HUMAN.at('wrist.R.head', P)[0] - 0.204, part = w => JSON.stringify(Object.keys(ax).filter(k => HUMAN.reach(k)[w]).map(k => [k, ax[k]])), limb = (n, more) => (m, a, y, off = 0) => on(n + (m > 0 ? 'R' : 'L'))(a, y, off + more);
      // low, high: what the shape below the neck, and above it, depends on: a nose does not make a coat anew. body: P, for whoever asks for points below the neck only
      form = {
        key, P, body: P, axes: ax, low: part('low'), high: part('high'), knuckles: [1, 2, 3, 4, 5].flatMap(k => [1, 2, 3].map(j => HUMAN.at('finger' + k + '-' + j + '.R.head', P))), joint: HUMAN.at('upperarm01.R.head', P)[0], tall: 1 + 0.065 * c.height,      // P: every point of the body; joint: how far out the shoulder is
        torso: (a, y, off = 0) => on('torso')(a, y, off), neck: (a, y, off = 0) => { const k = SM(1.490, 1.500, y), t = k < 1 ? on('torso')(a, y, off) : null, h = k > 0 ? on('head')(a, Math.max(y, 1.4955), off) : null; return !h ? t : !t ? h : V3.mix(t, h, k); },      // the trunk (0.86 to 1.50), the neck (1.44 to 1.56)
        leg: limb('leg', 0.007), shin: limb('leg', 0), arm: limb('arm', 0.006), bare: limb('arm', 0),      // a trouser leg and a bare one (0.05 to 0.93), a sleeve and a bare arm (0.86 to 1.42): cloth stands off a little
        skin: (a, y, off = 0) => on('head')(a, HY + y, off), hand: m => m * dx
      };
    }
    return Object.assign({}, form, { head: own ? (a, y, off = 0, plain = false) => own(a, y, off, plain) : form.skin });      // (y from the middle of the head: -0.125 to 0.137)
  }

  // ----------------------------------------------------------------------------- what pieces are made with
  // how far each joint takes a piece along: [hip or shoulder, knee or elbow, ankle]; what goes round both legs (legs, skirt): [hip, which leg: 0 the left, 1 the right, knee]
  const WEIGHTS = { trunk: (x, y) => [SM(0.92, 1.10, y), 0, 0], neck: (x, y) => [1, SM(1.45, 1.54, y), 0], head: () => [1, 1, 0], back: () => [1, 0, 0], leg: (x, y) => [1 - SM(0.80, 0.95, y), 1 - SM(0.42, 0.53, y), 0], foot: () => [1, 1, 1], arm: (x, y) => [1 - 0.75 * SM(1.355, 1.430, y), 1 - SM(1.075, 1.165, y), 0], hand: () => [1, 1, 0], skirt: (x, y) => [0.86 * (1 - SM(0.74, 0.99, y)), SM(-0.085, 0.085, x), 0.8 * (1 - SM(0.40, 0.55, y))] };
  const LIMB = { leg: m => m > 0 ? 1 : 2, foot: m => m > 0 ? 1 : 2, arm: m => m > 0 ? 3 : 4, hand: m => m > 0 ? 3 : 4, skirt: () => 5, legs: () => 5 };
  const weigh = q => { let s = 0; for (const k in q) for (const a in q[k]) s += q[k][a].byteLength || 0; return s; }, KEPT = new Map(), BELOW = new Set(['torso', 'neck', 'leg', 'shin', 'arm', 'bare', 'joint', 'hand', 'low', 'body', 'tall', 'knuckles']);
  // Pieces are kept from one dressing to the next. While a piece is being made, the kit notes what it reads: which fields of the character, the body below the neck or all of it, and what clothes cover. As long as none of that
  // is different, what it put into the buffers last time is taken again. (So a piece must go by nothing else; one that paints on the sheet of the clothes is not kept this way, it may keep itself with K.keep)
  // All of them together may only take so much memory (HOLD): the one that has gone unused for longest is let go first. What was painted on a sheet that is gone goes with it, nobody can use it any more
  const HOLD = 1.5e8, bulk = (v, d = 0) => {      // how many bytes a thing takes, roughly: arrays of numbers exactly, long lists by a few of what is in them
    if (v === null || typeof v !== 'object') return 8; if (ArrayBuffer.isView(v)) return v.byteLength; if (d > 6) return 16; if (Array.isArray(v)) { const n = v.length, m = Math.min(n, 16); let s = 0; for (let i = 0; i < m; i++) s += bulk(v[Math.floor((i + 0.5) / m * n)], d + 1); return 32 + (m ? s / m * n : 0); }
    let s = 48; for (const k in v) s += 8 + bulk(v[k], d + 1); return s; };
  const LOOSE = [];      // what other files keep to be quicker the next time (AVATAR.loose(a Map))
  let clock = 0; function tidy(most = HOLD) { const all = []; let s = 0; for (const [id, L] of PIECES) { const l = L.filter(q => !q.sheet || q.sheet.uses > 0); if (l.length !== L.length) PIECES.set(id, l); for (const q of l) { s += q.size; all.push([q, id]); } } if (s > most) { all.sort((a, b) => a[0].at - b[0].at); for (const [q, id] of all) { if (s <= most) break; const L = PIECES.get(id); L.splice(L.indexOf(q), 1); s -= q.size; } } return s; }
  const PIECES = new Map(), FLOATS = new Set(['p', 'n', 'j', 'c', 'k', 'uv', 'pic', 'a', 'b']);
  function pack(b) { const o = {}; for (const k in b) if (k !== 'kept') o[k] = k === 'ix' ? (b.ix instanceof Array ? Uint32Array.from(b.ix) : b.ix) : FLOATS.has(k) && b[k] instanceof Array ? Float32Array.from(b[k]) : b[k]; return o; }
  // What clothes are painted on is one sheet for all of them: it is taken again when every piece that is painted on it is the same as then (made(), below).
  const AGAIN = {}, KNOWN = new Map(), cov = K => K._cov || (K._cov = JSON.stringify(K._cover, (k, v) => typeof v === 'function' ? String(v) : v)), same = (K, q) => { const c = K._c, S = K._S; if (q.low && q.low !== S.low || q.all && q.all !== S.key || q.cov && q.cov !== cov(K) || q.co !== undefined && q.co !== K._co) return false; for (const k in q.f) if (q.f[k] !== c[k]) return false; return true; };
  function piece(K, id, make) {
    let L = PIECES.get(id); if (!L) PIECES.set(id, L = []); const S = K._S; let i = L.findIndex(q => (!q.sheet || q.sheet === K._sheet) && same(K, q)), q; if (i >= 0) { q = L[i]; L.splice(i, 1); L.unshift(q); } else {
      const was = K.buf, own = Object.assign({}, K), n = K.note = { f: {}, low: false, all: false, cov: false, sheet: false, co: false }; K.buf = {}; for (const k in LAYERS) K.buf[k] = K.fresh(); try { make(K, K._w); } finally { K.note = null; if (n.sheet || !KNOWN.has(id)) KNOWN.set(id, n.sheet); }
      q = { f: n.f, low: n.low && !n.all ? S.low : null, all: n.all ? S.key : null, cov: n.cov ? cov(K) : null, co: n.co ? K._co : undefined, sheet: n.sheet ? K._sheet : null, chunks: {}, out: {} }; for (const k in LAYERS) { const b = K.buf[k], l = b.ix.length ? [pack(b)] : []; l.push(...b.kept); if (l.length) q.chunks[k] = l; } K.buf = was;
      for (const k in K) if (k !== 'buf' && k !== 'note' && k !== '_cov' && K[k] !== own[k]) q.out[k] = K[k]; L.unshift(q); if (L.length > 6) L.pop(); q.size = bulk(q.chunks) + bulk(q.out);
    }
    q.at = ++clock;
    for (const k in q.chunks) K.buf[k].kept.push(...q.chunks[k]); Object.assign(K, q.out);
  }
  class Kit {
    constructor(c, coarse = 0) {
      this.note = null; this._co = coarse; this._c = c; this._S = shape(c); this._w = {}; for (const f of FIELDS) Object.defineProperty(this._w, f.key, { enumerable: true, get: () => { if (this.note) this.note.f[f.key] = c[f.key]; return c[f.key]; } }); this._s = {}; for (const k in this._S) Object.defineProperty(this._s, k, { enumerable: true, get: () => { if (this.note) this.note[BELOW.has(k) ? 'low' : 'all'] = true; return this._S[k]; } });
      this.buf = {}; for (const k in LAYERS) this.buf[k] = this.fresh(); this.sheet = null; this.sole = 0; this.under = 9; this.face = [0, HY, HZ, 0];      // sheet: what clothes are painted on (CLOTH.Sheet); a piece takes its place on it by o.uv. sole: how thick what is under the feet is (the figure stands that much higher). coarse: above 0 for somebody farther off: fewer triangles
      // what the clothes cover, so that nothing is made under them: arm: the bare arm is only seen below this height, leg: the bare leg is, calf: and only above this one, hair: hair is pressed flat above this height (from the middle of the head); torso, foot, hand: true if not seen at all (torso: or [from, to], see 49_avatar_body.js); hood: { big, off } a hood hangs down the back, and long hair lies over it (49_avatar_hair.js); bulk, bulkBack: how far clothes stand out from S.torso at the shoulders, and a bag at the back (the largest counts: long hair lies outside of it)
      this._cover = { arm: 9, leg: 9, calf: 0, hair: 9, torso: false, foot: false, hand: false, bulk: 0.012, bulkBack: 0 }; for (const it of chosen(c)) { const v = it.cover && it.cover(c); if (v) for (const k in v) { const H = this._cover; H[k] = typeof v[k] !== 'number' ? v[k] || H[k] : k === 'calf' || k === 'bulk' || k === 'bulkBack' ? Math.max(H[k], v[k]) : Math.min(H[k], v[k]); } }
    }
    get c() { return this.note ? this._w : this._c; } get S() { return this.note ? this._s : this._S; } get cover() { if (this.note) this.note.cov = true; return this._cover; }
    get coarse() { if (this.note) this.note.co = true; return this._co; } set coarse(v) { this._co = v; }
    get sheet() { if (this.note) { this.note.sheet = true; if (this.ready) throw AGAIN; } return this._sheet; } set sheet(v) { this._sheet = v; }
    fresh() { return { p: [], n: [], j: [], c: [], k: [], ix: [], kept: [] }; }
    // pieces that take long to make are kept: while key (all that they depend on) is the same, f is not run again. (f may give back buffers it has filled itself: { hair: { p, n, j, c, k, ix } })
    keep(key, f) {
      let q = KEPT.get(key); if (q) KEPT.delete(key); else { const was = this.buf; this.buf = {}; for (const k in LAYERS) this.buf[k] = this.fresh(); q = f() || {}; for (const k in this.buf) { const b = this.buf[k]; if (b.ix.length) { const o = q[k] = {}; for (const a in b) if (a !== 'kept') o[a] = a === 'ix' ? Uint32Array.from(b[a]) : Float32Array.from(b[a]); } } this.buf = was; }
      KEPT.set(key, q); let all = 0; for (const o of KEPT.values()) all += weigh(o); for (const [old, o] of KEPT) { if (old === key || KEPT.size <= 40 && all < 4e7) break; KEPT.delete(old); all -= weigh(o); }      // (the oldest go first: no more than 40 pieces and 40 MB)
      for (const k in q) this.buf[k].kept.push(q[k]);
    }
    on(what, m = 1) { return { limb: LIMB[what] ? LIMB[what](m) : 0, w: WEIGHTS[what] }; }
    // a skin: P(a, v) -> [x, y, z], a going round (all the way, or over arc: [from, to]) and v along it in nv steps (or at vs: [0, ..., 1]).
    // o: what it hangs on (...K.on('arm', m)), kind (KIND), color (0xrrggbb, or tone(x, y, z, a, v) -> one), shade(x, y, z, a, v) -> how light (1: as it is), uv(a, v, x, y, z, s) -> where on the print (s: how far round from the middle of the arc, in meters), lift(x, y, z, a, v, s) -> how far out
    // from there (or by how much it is moved, [x, y, z]), once it is known which way it faces (the folds of cloth), more: it goes on beyond the arc (another piece of it is made separately), out: a point it faces away from (like: only the row with that number is asked, where a piece turns round an edge), clear: it can be seen through
    skin(P, nu, nv, o) {
      const open = o.arc, w = open && o.more ? 1 : 0, cols = open ? nu + 1 : nu, wide = cols + 2 * w, a0 = open ? open[0] : 0, a1 = open ? open[1] : TAU, vs = o.vs || Array.from({ length: nv + 1 }, (_, j) => j / nv); nv = vs.length - 1;
      const m = (nv + 1) * wide, X = new Array(m), N = new Float64Array(m * 3), T = []; let ox = 0, oy = 0, oz = 0, vol = 0, row = 0; for (let j = 0, q = 0; j <= nv; j++) for (let i = -w; i < cols + w; i++, q++) { const p = X[q] = P(a0 + (a1 - a0) * i / nu, vs[j]); ox += p[0]; oy += p[1]; oz += p[2]; } if (o.out) [ox, oy, oz] = o.out; else { ox /= m; oy /= m; oz /= m; }
      const tri = (a, b, c, t) => {
        const A = X[a], D = X[b], E = X[c], ux = D[0] - A[0], uy = D[1] - A[1], uz = D[2] - A[2], vx = E[0] - A[0], vy = E[1] - A[1], vz = E[2] - A[2], x = uy * vz - uz * vy, y = uz * vx - ux * vz, z = ux * vy - uy * vx; if (x * x + y * y + z * z < 1e-22) return;
        a *= 3; b *= 3; c *= 3; N[a] += x; N[a + 1] += y; N[a + 2] += z; N[b] += x; N[b + 1] += y; N[b + 2] += z; N[c] += x; N[c + 1] += y; N[c + 2] += z; if (t) { T.push(a / 3, b / 3, c / 3); if (o.like === undefined || o.like === row) vol += (A[0] - ox) * x + (A[1] - oy) * y + (A[2] - oz) * z; } };      // (vol: more of it faces outward than inward, or the other way round)
      for (let j = 0; j < nv; j++) for (let i = 0; i < nu + 2 * w; i++) { row = j; const a = j * wide + i, b = j * wide + (i + 1) % wide, c = a + wide, d = b + wide, t = i >= w && i < nu + w; tri(a, c, b, t); tri(b, c, d, t); }
      const f = vol < 0 ? -1 : 1; if (f < 0) for (let i = 0; i < T.length; i += 3) { const t = T[i + 1]; T[i + 1] = T[i + 2]; T[i + 2] = t; }
      for (const j of [0, nv]) { const r = j * wide, c = X[r]; let one = true, x = 0, y = 0, z = 0; for (let q = r; q < r + wide; q++) { const p = X[q]; if (Math.hypot(p[0] - c[0], p[1] - c[1], p[2] - c[2]) > 1e-4) { one = false; break; } x += N[q * 3]; y += N[q * 3 + 1]; z += N[q * 3 + 2]; } if (one) for (let q = r; q < r + wide; q++) { N[q * 3] = x; N[q * 3 + 1] = y; N[q * 3 + 2] = z; } }      // (a closed end is one point)
      const at = new Array((nv + 1) * cols), M = nu / 2, D = new Float64Array(cols); for (let j = 0; j <= nv; j++) {      // s, t: how far round and how far along each point is, in meters (all the way round it is counted both ways, so that it meets itself)
        const r = j * wide + w; for (let i = 1; i < cols; i++) { const p = X[r + i], q = X[r + i - 1]; D[i] = D[i - 1] + Math.hypot(p[0] - q[0], p[1] - q[1], p[2] - q[2]); } const mid = open ? lerp(D[Math.floor(M)], D[Math.ceil(M)], M % 1) : 0, all = D[cols - 1];
        for (let i = 0; i < cols; i++) { const q = r + i, p = X[q], x = N[q * 3], y = N[q * 3 + 1], z = N[q * 3 + 2], l = f / (Math.sqrt(x * x + y * y + z * z) || 1), up = j ? at[(j - 1) * cols + i] : null; at[j * cols + i] = { p, n: [x * l, y * l, z * l], a: a0 + (a1 - a0) * i / nu, v: vs[j], s: open ? D[i] - mid : Math.min(D[i], all - D[i]), t: up ? up.t + Math.hypot(p[0] - up.p[0], p[1] - up.p[1], p[2] - up.p[2]) : 0, w: undefined, uv: undefined, k: undefined, g: undefined }; } }
      if (o.same !== undefined) for (let j = 0; j <= nv; j++) for (let i = 0; i < cols; i++) at[j * cols + i].s = at[o.same * cols + i].s;      // (all rows counted like this one: ribs run straight across)
      if (w) for (let i = 0; i < T.length; i++) { const q = T[i], j = Math.floor(q / wide); T[i] = j * cols + q - j * wide - w; } this.put(at, T, o);
    }
    // points of a skin ({ p: where, n: which way it faces, a, v, s, t: where on it }) and its triangles, put with all the others. A point may bring its own bones (w: [limb, three weights], as those of wrap do), its own
    // place on the sheet (uv), how light it is (k), how it goes with a closing hand (g), whether it is turned in, so that only its own front is drawn (inner; o.inner(a, v) for a whole skin). o.bones(a, v): the same for all of them
    put(at, T, o) {
      const B = this.buf[o.clear ? 'clear' : 'solid'], first = B.p.length / 3, kind = KIND[o.kind || 'cloth'], flat = o.tone ? null : C(o.color === undefined ? 0xffffff : o.color), { bones, uv, lift, shade } = o, W = o.w, limb = o.limb || 0;
      for (const e of at) {
        const q = e.p, n = e.n, x = q[0], y = q[1], z = q[2], own = e.w || (bones ? bones(e.a, e.v) : null), h = flat || C(o.tone(x, y, z, e.a, e.v)), u = e.uv || (uv ? uv(e.a, e.v, x, y, z, e.s) : null), k = lift ? lift(x, y, z, e.a, e.v, e.s) : 0;
        if (!k) B.p.push(x, y, z); else if (k.length) B.p.push(x + k[0], y + k[1], z + k[2]); else B.p.push(x + n[0] * k, y + n[1] * k, z + n[2] * k); B.n.push(n[0], n[1], n[2]); if (own) B.j.push(own[0], own[1], own[2] || 0, own[3] || 0); else if (W) { const w = W(x, y, z, e.a, e.v); B.j.push(limb, w[0], w[1] || 0, w[2] || 0); } else B.j.push(limb, 1, 0, 0);
        B.c.push(h.r, h.g, h.b, (e.k === undefined ? 1 : e.k) * (shade ? shade(x, y, z, e.a, e.v) : 1)); const kd = e.inner || o.inner && o.inner(e.a, e.v) ? kind + 0.25 : kind; if (u) B.k.push(kd, 1, u[0], u[1]); else B.k.push(kd, 0, e.s, e.t);
        if (e.g) { if (!B.a) { B.a = []; B.b = []; } while (B.a.length < B.p.length - 3) { B.a.push(0); B.b.push(0); } B.a.push(e.g[0], e.g[1], e.g[2]); B.b.push(e.g[3], e.g[4], e.g[5]); }
      }
      for (let i = 0; i < T.length; i++) B.ix.push(first + T[i]);
    }
    ball(c, r, nu, nv, o) { this.skin((a, v) => { const t = v * Math.PI, s = Math.sin(t); return [c[0] + r[0] * s * Math.cos(a), c[1] - r[1] * Math.cos(t), c[2] + r[2] * s * Math.sin(a)]; }, nu, nv, o); }
    // a box with soft corners, by its middle and half its size (R: turns a point of it, before it is put in place)
    box(c, h, o, R) { const k = 5; this.skin((a, v) => { const t = v * 4, y = t < 0.5 ? -1 : t > 3.5 ? 1 : (t - 2) / 1.5 * 0.96, s = t < 0.5 || t > 3.5 ? 0 : t < 1 || t > 3 ? 0.93 : 1, q = sup(a, h[0] * s, h[2] * s, k); let p = [q[0], y * h[1], q[1]]; if (R) p = R(p); return [c[0] + p[0], c[1] + p[1], c[2] + p[2]]; }, 12, 4, Object.assign({ vs: [0, 0.126, 0.25, 0.75, 0.874, 1], out: c }, o)); }
    // a round bar along points (r: how thick, or r(t) from one end to the other)
    tube(Q, r, o, nu = 8) { const n = Q.length - 1, R = typeof r === 'function' ? r : () => r; this.skin((a, v) => { const i = Math.min(n - 1, Math.floor(v * n)), e = v * n - i, p = V3.mad(V3.mad([0, 0, 0], Q[i], 1 - e), Q[i + 1], e), d = V3.unit(V3.sub(Q[Math.min(n, i + (e > 0.5 ? 2 : 1))], Q[Math.max(0, i - (e > 0.5 ? 0 : 1))])), s = Math.abs(d[1]) > 0.9 ? [1, 0, 0] : [0, 1, 0], x = V3.unit(V3.cross(s, d)), y = V3.cross(d, x), k = R(v); return V3.mad(V3.mad(p, x, Math.cos(a) * k), y, Math.sin(a) * k); }, nu, n, o); }
    // everything of one kind as one mesh: what was made now, and the pieces that were kept
    geom(B, L) {
      const g = new THREE.BufferGeometry(), Q = [B, ...B.kept], n = Q.reduce((s, b) => s + b.p.length / 3, 0), put = (id, q, k) => { if (!'pnj'.includes(q) && !Q.some(b => b[q] && b[q].length)) return; const a = new Float32Array(n * k); let o = 0; for (const b of Q) { if (b[q] && b[q].length) a.set(b[q], o); o += b.p.length / 3 * k; } g.setAttribute(id, new THREE.BufferAttribute(a, k)); };
      for (const [id, q, k] of [['position', 'p', 3], ['normal', 'n', 3], ['aJ', 'j', 4], ['aC', 'c', 4], ['aK', 'k', 4], ['uv', 'uv', 2], ['aP', 'pic', 1], ['aA', 'a', 3], ['aB', 'b', 3]]) put(id, q, k);
      const I = new (n > 65535 ? Uint32Array : Uint16Array)(Q.reduce((s, b) => s + b.ix.length, 0)); let o = 0, v = 0; for (const b of Q) { for (let i = 0; i < b.ix.length; i++) I[o + i] = b.ix[i] + v; o += b.ix.length; v += b.p.length / 3; } g.setIndex(new THREE.BufferAttribute(I, 1)); if (I.length && L && L.geom) { const M = { p: 0 }; for (const b of Q) for (const x in b) if (x !== 'kept' && x !== 'stamp' && !(x in M)) M[x] = null; for (const x in M) if (!FLOATS.has(x) && x !== 'ix') { const all = Q.filter(b => b.p.length); M[x] = all.length === 1 ? all[0][x] : [].concat(...all.map(b => b[x] ? Array.from(b[x]) : [])); } M.p = g.attributes.position.array; M.n = g.attributes.normal.array; M.ix = I; L.geom(g, M); } return g;      // (what a layer has besides goes to its own geom(), joined as well)
    }
  }

  // ----------------------------------------------------------------------------- bending it, and what it looks like
  // uP: 48 numbers. The first sixteen are those of 49_people.js: [right leg: hip, knee, ankle; right arm forward], [left leg, left arm], [right arm out, elbow, left arm out, elbow], [trunk forward, turned, head turned, head down]
  // 16 where the shoulder is (dress sets it), 17 the jaw open (talking up to 0.2, a bite 0.4); 18, 19 right and left hand closed; 20 head to the side, 21 trunk to the side, 22 eyes shut, 23 smile; 24, 25 right and left forearm turned (palm to the back), 26, 27 right and left wrist bent (to the palm),
  // 28, 29 right and left upper arm turned (the hand in, the elbow out), 30, 31 the eyes look to the right, up; 32, 33 right and left leg out to the side, 34, 35 right and left leg turned (toes out), 36, 37 right and left toes bent, 38 breath, 39 shoulders shrugged; 40, 41 right and left first finger held straight, 42, 43 right and left thumb held away while the hand closes (a thumb above 1: swung out sideways by that much, as round a glass), 44 the brows raised, 45 the right hand tilted toward the thumb, 46 the left; 47 is free
  const BEND = `
attribute vec4 aJ, aC, aK; attribute vec3 aA, aB; uniform vec4 uP[ 12 ], uE; uniform vec3 uF[ 30 ]; varying vec3 vMp; varying vec4 vMc, vMk;
void mSw( inout vec3 p, inout vec3 n, vec3 o, float a ) { float c = cos( a ), s = sin( a ); p -= o; p.yz = vec2( p.y * c + p.z * s, p.z * c - p.y * s ); p += o; n.yz = vec2( n.y * c + n.z * s, n.z * c - n.y * s ); }   // forward and up
void mRa( inout vec3 p, inout vec3 n, vec3 o, float a ) { float c = cos( a ), s = sin( a ); p -= o; p.xy = vec2( p.x * c - p.y * s, p.y * c + p.x * s ); p += o; n.xy = vec2( n.x * c - n.y * s, n.y * c + n.x * s ); }   // out to the side
void mTu( inout vec3 p, inout vec3 n, vec3 o, float a ) { float c = cos( a ), s = sin( a ); p -= o; p.xz = vec2( p.x * c + p.z * s, p.z * c - p.x * s ); p += o; n.xz = vec2( n.x * c + n.z * s, n.z * c - n.x * s ); }   // round to the right
// the face: aJ.w above 0 is an eyelid, which turns about the middle of the eye (uE); below 0 a corner of the mouth
void mFace( inout vec3 p, inout vec3 n ) { if ( aJ.w > 0.0 ) mSw( p, n, vec3( 0.0, uE.y, uE.z ), - aJ.w * uP[ 5 ].z ); else if ( aJ.w < 0.0 ) p += vec3( sign( p.x ) * 0.004, 0.006, -0.002 ) * ( - aJ.w * uP[ 5 ].w ); }
// round a joint at c: r tells about which way and how far, a how much of it
void mBend( inout vec3 p, inout vec3 n, vec3 c, vec3 r, float a ) { float l = length( r ), t = l * a; if ( abs( t ) < 1e-4 ) return; vec3 k = r / l; float s = sin( t ), o = cos( t ); p -= c; p = c + p * o + cross( k, p ) * s + k * ( dot( k, p ) * ( 1.0 - o ) ); n = n * o + cross( k, n ) * s + k * ( dot( k, n ) * ( 1.0 - o ) ); }
// what the skin does by itself: a finger bends at its joints (aA: which finger, how far the first and the second joint take it along, aB.x: the third; uF: where the joints of the right hand are and how they turn until it is a fist);
// an eyelid goes down round the eyeball (aA), a mouth smiles (aB). Below the eyes aA is how far the jaw takes a point along when it opens, above them aB how far it goes when the brows are raised
void mSelf( inout vec3 p, inout vec3 n ) {
	if ( aJ.x > 2.5 && aJ.x < 4.5 ) { if ( aA.x > 0.5 ) {
		bool R = aJ.x < 3.5; float m = R ? 1.0 : -1.0, g = R ? uP[ 4 ].z : uP[ 4 ].w; int f = ( int( aA.x + 0.5 ) - 1 ) * 3; if ( f == 3 ) g *= 1.0 - ( R ? uP[ 10 ].x : uP[ 10 ].y ); float o = 0.0; if ( f == 0 ) { float t = R ? uP[ 10 ].z : uP[ 10 ].w; g *= 1.0 - min( t, 1.0 ); o = max( t - 1.0, 0.0 ); }
		p.x *= m; n.x *= m; mBend( p, n, uF[ f + 2 ], uF[ f + 17 ], g * aB.x ); mBend( p, n, uF[ f + 1 ], uF[ f + 16 ], g * aA.z ); mBend( p, n, uF[ f ], uF[ f + 15 ], g * aA.y ); if ( o > 0.0 ) mRa( p, n, uF[ 0 ], - o * aA.y ); p.x *= m; n.x *= m; } }
	else if ( aJ.x < 0.5 ) { p += aB * ( p.y > uE.y + 0.002 ? uP[ 11 ].x : uP[ 5 ].w ); if ( p.y < uE.y - 0.010 ) p += aA * uP[ 4 ].y; else if ( dot( aA, aA ) > 0.0 ) { vec3 e = vec3( p.x > 0.0 ? uE.x : - uE.x, uE.y, uE.z ), a = p - e, b = a + aA; p = e + normalize( a + aA * uP[ 5 ].z ) * mix( length( a ), length( b ), uP[ 5 ].z ); } }
}
// a leg, from the toes up. A: hip, knee, ankle; x: out to the side, turned (toes out), toes bent; w: how far hip, knee and ankle take the point along. A foot stays level when the leg goes out to the side
void mLeg( inout vec3 p, inout vec3 n, float m, vec4 A, vec3 x, vec3 w ) {
	float o = 0.035 + x.x; if ( w.z > 0.0 ) { mSw( p, n, vec3( 0.0, 0.014, 0.100 ), x.z * smoothstep( 0.076, 0.124, p.z ) * w.z ); mRa( p, n, vec3( m * 0.098, 0.085, 0.0 ), - m * o * w.z ); mSw( p, n, vec3( 0.0, 0.085, -0.015 ), A.z * w.z ); }
	mSw( p, n, vec3( 0.0, 0.475, -0.006 ), - A.y * w.y ); mSw( p, n, vec3( 0.0, 0.90, 0.0 ), A.x * w.x ); mTu( p, n, vec3( m * 0.088, 0.0, 0.0 ), m * x.y * w.x ); mRa( p, n, vec3( m * 0.088, 0.90, 0.0 ), m * o * w.x );
}
// an arm. A: forward, out, elbow; x: upper arm turned, forearm turned, wrist bent; y: the hand tilted toward the thumb; w: how far shoulder, elbow and wrist take the point along
void mArm( inout vec3 p, inout vec3 n, float m, vec3 A, vec3 x, float y, vec3 w ) {
	vec3 j = vec3( m * uP[ 4 ].x, 1.395, -0.012 ); float wx = j.x + m * 0.027, t = smoothstep( 1.12, 0.90, p.y ); if ( w.z > 0.0 ) { mSw( p, n, vec3( 0.0, 0.868, 0.014 ), y * w.z ); mRa( p, n, vec3( wx, 0.868, 0.0 ), - m * x.z * w.z ); }
	mTu( p, n, vec3( wx, 0.0, 0.014 ), - m * x.y * t * w.y ); mSw( p, n, vec3( 0.0, 1.122, -0.008 ), A.z * w.y ); mTu( p, n, j, - m * x.x * w.x ); mRa( p, n, j, m * A.y * w.x ); mSw( p, n, j, A.x * w.x );
}
void manPose( inout vec3 p, inout vec3 n ) {
	vMp = p; vMc = aC; vMk = aK; float L = aJ.x, trunk = aJ.y, neck = aJ.z; mSelf( p, n );
	if ( L > 0.5 && L < 2.5 ) { float r = step( L, 1.5 ); mLeg( p, n, r * 2.0 - 1.0, mix( uP[ 1 ], uP[ 0 ], r ), mix( vec3( uP[ 8 ].yw, uP[ 9 ].y ), vec3( uP[ 8 ].xz, uP[ 9 ].x ), r ), aJ.yzw ); trunk = neck = 0.0; }
	else if ( L > 2.5 && L < 4.5 ) {
		float r = step( L, 3.5 ); p.y += 0.032 * uP[ 9 ].w * aJ.y; mArm( p, n, r * 2.0 - 1.0, mix( vec3( uP[ 1 ].w, uP[ 2 ].zw ), vec3( uP[ 0 ].w, uP[ 2 ].xy ), r ), mix( vec3( uP[ 7 ].y, uP[ 6 ].yw ), vec3( uP[ 7 ].x, uP[ 6 ].xz ), r ), mix( uP[ 11 ].z, uP[ 11 ].y, r ), max( aJ.yzw, 0.0 ) ); trunk = 1.0; neck = max( - aJ.z, 0.0 ); }      // (below 0 in the place of the elbow: how far the neck takes it along, between neck and shoulder)
	else if ( L > 4.5 ) {      // round both legs: bent with the one and with the other, and mixed. In front it goes with the leg that is farther forward, behind with the one farther back
		vec3 q = p, k = n; float d = clamp( ( uP[ 0 ].x - uP[ 1 ].x ) * 1.6, -0.5, 0.5 ), s = clamp( aJ.z + clamp( n.z * 3.0, -1.0, 1.0 ) * d * ( 1.0 - abs( 2.0 * aJ.z - 1.0 ) ), 0.0, 1.0 ); trunk = smoothstep( 0.92, 1.10, p.y ); neck = 0.0;
		mLeg( p, n, 1.0, uP[ 0 ], vec3( uP[ 8 ].xz, 0.0 ), vec3( aJ.y, aJ.w, 0.0 ) ); mLeg( q, k, -1.0, uP[ 1 ], vec3( uP[ 8 ].yw, 0.0 ), vec3( aJ.y, aJ.w, 0.0 ) ); p = mix( q, p, s ); n = normalize( mix( k, n, s ) + vec3( 0.0, 1e-5, 0.0 ) );
	}
	if ( neck > 0.0 ) { if ( aJ.w != 0.0 && L < 0.5 ) mFace( p, n ); mRa( p, n, vec3( 0.0, 1.50, 0.0 ), - uP[ 5 ].x * neck ); mSw( p, n, vec3( 0.0, 1.50, -0.01 ), -uP[ 3 ].w * neck ); mTu( p, n, vec3( 0.0, 1.5, 0.0 ), uP[ 3 ].z * neck ); }
	if ( trunk > 0.0 ) {      // the chest rises and falls with the breath, the shoulders can be shrugged
		if ( L < 0.5 && neck < 0.5 ) { float c = ( vMp.y - 1.26 ) / 0.13, b = uP[ 9 ].z * exp( - c * c ); p.z += 0.0065 * b * smoothstep( -0.01, 0.09, vMp.z ); p.y += 0.0022 * b + 0.032 * uP[ 9 ].w * smoothstep( 0.05, 0.15, abs( vMp.x ) ) * smoothstep( 1.22, 1.42, vMp.y ); }
		mTu( p, n, vec3( 0.0 ), uP[ 3 ].y * trunk ); mRa( p, n, vec3( 0.0, 0.95, 0.0 ), - uP[ 5 ].y * trunk ); mSw( p, n, vec3( 0.0, 0.95, 0.0 ), -uP[ 3 ].x * trunk ); }
}
`;
  const blank = (() => { const c = mkCanvas(4, 4); return new THREE.CanvasTexture(c); })();
  function material(U, clear) {
    const m = std({ color: 0xffffff, roughness: 0.85, side: THREE.DoubleSide, transparent: !!clear, opacity: clear ? 0.35 : 1, depthWrite: !clear }); m.defines = Object.assign({}, m.defines, { LAMP_DIR: '1.0' });
    m.onBeforeCompile = sh => {
      withGU(sh); sh.uniforms.manN = { value: TX.noise }; Object.assign(sh.uniforms, U);
      sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\n' + BEND).replace('#include <beginnormal_vertex>', 'vec3 objectNormal = vec3( normal ), mP = vec3( position ); manPose( mP, objectNormal );').replace('#include <begin_vertex>', 'vec3 transformed = mP;');
      sh.fragmentShader = sh.fragmentShader.replace('#include <common>', `#include <common>
uniform sampler2D manN, uPr; varying vec3 vMp; varying vec4 vMc, vMk; float mRough = 0.85;
${ CLOTH.GLSL }`)
        .replace('#include <color_fragment>', `
{ float s = vMk.x; vec3 c = vMc.rgb; vec4 nz = texture2D( manN, vec2( vMp.x + vMp.z, vMp.y ) * 1.7 ); if ( vMk.y > 0.5 ) { vec4 t = texture2D( uPr, vMk.zw ); c = mix( c, t.rgb * t.rgb, t.a ); }
	if ( s < 0.5 ) { mRough = 0.50; c *= 0.96 + 0.10 * ( nz.r - 0.5 ); } else if ( mCloth( s ) ) mWeave( s, c, mRough );
	else if ( s < 6.5 ) { mRough = 0.52; c *= 0.66 + 0.62 * texture2D( manN, vec2( atan( vMp.x, vMp.z + 0.02 ) * 3.4, vMp.y * 0.7 ) ).g; } else if ( s < 7.5 ) mRough = 0.6; else if ( s < 8.5 ) mRough = 0.3; else if ( s < 9.5 ) mRough = 0.28; else mRough = 0.08;
	diffuseColor.rgb = c * vMc.a; }`)
        .replace('#include <normal_fragment_begin>', '#include <normal_fragment_begin>\nif ( ! gl_FrontFacing && fract( vMk.x + 0.01 ) > 0.2 ) discard; if ( ! gl_FrontFacing ) { vec3 nn = normalize( vNormal ); if ( abs( dot( nn, normalize( vViewPosition ) ) ) < 0.4 ) normal = nn; else diffuseColor.rgb *= 0.4; }')
        .replace('#include <roughnessmap_fragment>', 'float roughnessFactor = mRough;').replace('#include <metalnessmap_fragment>', 'float metalnessFactor = vMk.x > 8.5 && vMk.x < 9.5 ? 0.9 : 0.0;')
        .replace('#include <normal_fragment_maps>', 'if ( mCloth( vMk.x ) ) normal = mFolds( normal, vMk.x );').replace('#include <lights_physical_fragment>', '#include <lights_physical_fragment>\nif ( mFuzz > 0.0 ) material.diffuseColor *= 1.0 + mFuzz * pow( 1.0 - saturate( abs( dot( normal, normalize( vViewPosition ) ) ) ), 2.0 );');
    };
    m.customProgramCacheKey = () => 'avatar'; return m;      // (what can be seen through is the same program, mixed in)
  }
  function shadow(U) { const d = new THREE.MeshDepthMaterial({ depthPacking: THREE.RGBADepthPacking, side: THREE.DoubleSide }); d.onBeforeCompile = sh => { Object.assign(sh.uniforms, U); sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\n' + BEND).replace('#include <begin_vertex>', 'vec3 transformed = vec3( position ), mN = vec3( 0.0, 1.0, 0.0 ); manPose( transformed, mN );'); }; d.customProgramCacheKey = () => 'avatarD'; return d; }

  const layer = (id, o) => { LAYERS[id] = o; }; layer('solid', { mat: U => material(U, false), cast: true }); layer('clear', { mat: U => material(U, true), order: 7 });
  layer.all = LAYERS; layer.parts = PARTS; layer.chosen = chosen;      // (the people in the streets are made with the same pieces: 49_people_cast.js)

  // ----------------------------------------------------------------------------- the figure
  // What has been made for a character, kept by all that shows on them: the figure in the street, the one at the wheel and the one in the garage are mostly the same person, and making them takes a while.
  // n: how many figures wear it now. Of what nobody wears any more the last few are kept as well. kit: the Kit it was made with, without its buffers
  const MADE = new Map(), keyOf = c => JSON.stringify(FIELDS.filter(f => f.tab !== 'manner' && f.key !== 'name').map(f => c[f.key]));
  const JOINED = {}; let stamp = 0; function layered(K, k) {      // the geometry of a layer, taken again while it is joined from the same pieces
    const B = K.buf[k], L = B.kept, id = B.p.length ? null : L.map(b => b.stamp || (b.stamp = ++stamp)).join(), was = JOINED[k] || (JOINED[k] = []), i = id === null ? -1 : was.findIndex(g => g.pieces === id && g.uses); if (i >= 0) return was[i]; const g = K.geom(B, LAYERS[k]); g.pieces = id; was.unshift(g); while (was.length > 8) was.pop(); return g;
  }
  // for somebody seen small: points that lie close together (and hang on the same limb, and face much the same way) become one. cell: how close, by the height at rest: the face and the hands keep more. g.grain: how much of that holds for each point (0: it stays by itself: lids and lips, 49_avatar_skin.js)
  function thinned(g, cell) {
    const A = g.attributes, P = A.position.array, N = A.normal && A.normal.array, L = A.aJ.array, G = A.aA && A.aA.array, K = A.aK && A.aK.array, UV = A.uv && A.uv.array, n = P.length / 3, id = new Map(), of = new Uint32Array(n), S = [], first = []; for (let i = 0; i < n; i++) {
      const y = P[i * 3 + 1], own = g.grain ? g.grain[i] : 1, e = cell(y, L[i * 4]) * (own || 1), f = N ? (N[i * 3] > 0.35 ? 1 : N[i * 3] < -0.35 ? 2 : 0) + (N[i * 3 + 1] > 0.35 ? 3 : N[i * 3 + 1] < -0.35 ? 6 : 0) + (N[i * 3 + 2] > 0.35 ? 9 : N[i * 3 + 2] < -0.35 ? 18 : 0) : 0, k = !own ? 'p' + i : Math.round(P[i * 3] / e) + ',' + Math.round(y / e) + ',' + Math.round(P[i * 3 + 2] / e) + ',' + own + ',' + Math.round(L[i * 4]) + ',' + f + (G && L[i * 4] > 2.5 ? ',' + G[i * 3] : '') + (K ? ',' + K[i * 4] : '');
      let q = id.get(k), kk = k; while (UV && q !== undefined && Math.abs(UV[i * 2] - UV[first[q] * 2]) + Math.abs(UV[i * 2 + 1] - UV[first[q] * 2 + 1]) > 0.09) { kk += '#'; q = id.get(kk); }      // (the two sides of a seam of the skin's picture stay two corners, or a face would have the whole picture across it)
      if (q === undefined) { q = first.length; id.set(kk, q); first.push(i); S.push(0, 0, 0, 0, 0, 0, 0); } of[i] = q; q *= 7; S[q] += P[i * 3]; S[q + 1] += y; S[q + 2] += P[i * 3 + 2]; if (N) { S[q + 3] += N[i * 3]; S[q + 4] += N[i * 3 + 1]; S[q + 5] += N[i * 3 + 2]; } S[q + 6]++; }
    // corners that stood on one another, where two pictures of the skin or two kinds of cloth meet, go to one place again: else there is a crack to look through all along the seam
    const m = first.length, by = new Map(), to = new Uint32Array(m).map((_, i) => i), root = q => { while (to[q] !== q) q = to[q]; return q; }; for (let i = 0; i < n; i++) { const k = (Math.round(P[i * 3] * 2e4) + 4e4) * 1e10 + (Math.round(P[i * 3 + 1] * 2e4) + 1e4) * 1e5 + Math.round(P[i * 3 + 2] * 2e4) + 4e4, w = by.get(k); if (w === undefined) by.set(k, of[i]); else if (w !== of[i]) { const a = root(w), b = root(of[i]); if (a !== b) to[Math.max(a, b)] = Math.min(a, b); } }
    const W = S.slice(); for (let i = 0; i < m; i++) { const r = root(i); if (r !== i) for (let j = 0; j < 7; j++) W[r * 7 + j] += S[i * 7 + j]; } for (let i = 0; i < m; i++) { const r = root(i) * 7, q = i * 7; if (r !== q) for (let j = 0; j < 7; j++) W[q + j] = W[r + j]; if (S[q + 3] * W[q + 3] + S[q + 4] * W[q + 4] + S[q + 5] * W[q + 5] < 0.7 * Math.hypot(S[q + 3], S[q + 4], S[q + 5]) * Math.hypot(W[q + 3], W[q + 4], W[q + 5])) for (let j = 3; j < 6; j++) W[q + j] = S[q + j] / S[q + 6] * W[q + 6]; }      // (a real edge keeps the two ways it faces)
    const o = new THREE.BufferGeometry(); for (const k in A) { const w = A[k].itemSize, a = A[k].array, b = new a.constructor(m * w); for (let i = 0; i < m; i++) for (let j = 0; j < w; j++) b[i * w + j] = k === 'position' ? W[i * 7 + j] / W[i * 7 + 6] : k === 'normal' ? W[i * 7 + 3 + j] / W[i * 7 + 6] : a[first[i] * w + j]; o.setAttribute(k, new THREE.BufferAttribute(b, w, A[k].normalized)); }
    const I = g.index.array, T = [], had = new Set(); for (let i = 0; i < I.length; i += 3) { const a = of[I[i]], b = of[I[i + 1]], c = of[I[i + 2]]; if (a === b || b === c || a === c) continue; const k = Math.min(a, b, c) + ',' + Math.max(a, b, c) + ',' + (a + b + c); if (had.has(k)) continue; had.add(k); T.push(a, b, c); } o.setIndex(new THREE.BufferAttribute(new (m > 65535 ? Uint32Array : Uint16Array)(T), 1)); return o;
  }
  // how far out the arms have to hang so that they clear hips, belly and what is worn (radians)
  function berth(K) { const S = K._S, more = K._cover.bulk + 0.004; let out = 0; for (const y of [1.14, 1.06, 0.99, 0.92]) out = Math.max(out, (S.torso(0, y)[0] + more - S.bare(1, Math.PI, y)[0]) / (1.395 - y)); return clamp(out, 0, 0.34); }
  // It is made in steps, a piece of clothing or a layer each (making). Whoever wants somebody dressed has it done at once (made); whoever can wait asks for it a little at a time (soon), and what is half done then is not begun anew
  let half = null; function made(c, key, coarse) {
    let o = MADE.get(key); if (o) { MADE.delete(key); MADE.set(key, o); return o; } const it = half && half.key === key ? half.it : making(c, key, coarse); half = null; let r;      // (all of a size are painted on the same canvas: what is half done of another one is lost)
     do r = it.next(); while (!r.done); return r.value;
  }
  // -> whether these clothes are ready to be put on. ms: how long it may go on with them now (0: only asked); a step that has begun is finished
  function soon(c = me(), coarse = 0, ms = 4) {
    const key = keyOf(c) + (coarse ? '~' + coarse : ''); if (MADE.has(key)) return true; if (!ms) return false; if (!half || half.key !== key) half = { key, it: making(c, key, coarse) }; const t = performance.now(); let r; do r = half.it.next(); while (!r.done && performance.now() - t < ms); if (r.done) half = null; return r.done;
  }
  function* making(c, key, coarse) {
    let o; const jobs = [...PARTS.map(f => [f, f]), ...chosen(c).filter(it => it.make).map(it => [it, (K, c) => it.make(K, c)])]; let K = new Kit(c, coarse), sheet = null;
    if (jobs.every(([id]) => KNOWN.has(id))) { const L = jobs.filter(([id]) => KNOWN.get(id)).map(([id]) => PIECES.get(id).filter(q => q.sheet && q.sheet.uses > 0 && same(K, q))); if (L.length) { const q = L[0].find(q => L.every(l => l.some(p => p.sheet === q.sheet))); if (q) sheet = q.sheet; } }
    const run = function* (s) { K.ready = !!s; K.sheet = s || CLOTH.sheet(coarse ? 0.5 : 1); yield; for (const [id, f] of jobs) { piece(K, id, f); yield; } if (!s) { K._sheet.done(); yield; } }; try { yield* run(sheet); } catch (e) { if (e !== AGAIN) throw e; K = new Kit(c, coarse); yield* run(null); }      // (AGAIN: something paints now that did not before)
    K._sheet.uses = (K._sheet.uses || 0) + 1; o = { kit: K, n: 0, geo: {}, tris: 0, sheet: K._sheet }; for (const k in LAYERS) { let g = layered(K, k); if (coarse && g.index.count && !LAYERS[k].whole) { const all = g; g = thinned(all, (y, L) => coarse * (y > 1.50 ? 0.013 : L > 2.5 && L < 4.5 && y < 0.87 ? 0.014 : 0.030)); if (!all.uses) gone(k, all); } o.geo[k] = g; g.uses = (g.uses || 0) + 1; o.tris += g.index.count / 3; yield; } o.room = o.beside = 0; for (const b of [K.buf.solid, ...K.buf.solid.kept]) if (b.p.length) { const r = AVATAR.MOVE.room(b.p, b.j); if (r && (!o.room || r < o.room)) o.room = r; o.beside = Math.max(o.beside, AVATAR.MOVE.beside(b.p, b.j, K.S.joint)); } K.buf = K.outside = null; K._sheet = null; o.wide = Math.max(berth(K), o.beside); MADE.set(key, o); tidy(); return o;
  }
  const gone = (k, g) => { g.dispose(); const L = JOINED[k], i = L ? L.indexOf(g) : -1; if (i >= 0) L.splice(i, 1); };
  function shed(o, keep = 3) { if (o) o.n--; let spare = 0; for (const [key, q] of [...MADE].reverse()) if (!q.n && ++spare > keep) { MADE.delete(key); for (const k in q.geo) if (!--q.geo[k].uses) gone(k, q.geo[k]); for (const g of q.own || []) g.dispose();      // (own: what somebody else has made of it: 61_driver.js)
      if (!--q.sheet.uses) q.sheet.dispose(); } }
  // a camera that is at somebody's eyes would see their head from inside: what is above the collar can be left out. Points are known by where they are at rest (vMp), so it is the same however they move
  function headless(m, U) {
    const was = m.onBeforeCompile, key = m.customProgramCacheKey; m.onBeforeCompile = function (sh, r) { was.call(this, sh, r); if (!/\bvMp\b/.test(sh.vertexShader)) return; sh.uniforms.uBare = U.uBare; sh.fragmentShader = (/varying[^;]*\bvMp\b/.test(sh.fragmentShader) ? '' : 'varying vec3 vMp;\n') + 'uniform float uBare;\n' + sh.fragmentShader.replace(/void main\(\) \{/, 'void main() {\n if ( uBare > 0.0 && vMp.y > 1.462 && uBare > fract( 52.9829189 * fract( dot( gl_FragCoord.xy, vec2( 0.06711056, 0.00583715 ) ) ) ) ) discard;'); }; m.customProgramCacheKey = function () { return key.call(this) + 'h'; }; return m;
  }
  class Figure {
    constructor(parent) {
      this.root = new THREE.Group(); this.root.matrixAutoUpdate = false; this.v = new Float32Array(48); this.key = ''; this.c = null; this.fit = { hand: 0, car: 0 }; this.lift = 0; this.made = null;
      this.U = { uP: { value: Array.from({ length: 12 }, () => new THREE.Vector4()) }, uPr: { value: blank }, uRe: { value: blank }, uSh: { value: new THREE.Vector2(1, 1) }, uE: { value: new THREE.Vector4(0, HY, HZ, 0) }, uF: { value: Array.from({ length: 30 }, (_, i) => { const r = i < 15 ? [0, 0, 0] : HUMAN.fist[i - 15]; return new THREE.Vector3(r[0], r[1], r[2]); }) }, uBare: { value: 0 } }; this.mats = {}; for (const k in LAYERS) this.mats[k] = headless(LAYERS[k].mat(this.U), this.U); this.depth = shadow(this.U); this.mesh = {};
      for (const k in LAYERS) { const m = this.mesh[k] = new THREE.Mesh(new THREE.BufferGeometry(), this.mats[k]); m.frustumCulled = false; m.receiveShadow = true; m.castShadow = !!LAYERS[k].cast; m.customDepthMaterial = LAYERS[k].depth ? LAYERS[k].depth(this.U) : this.depth; m.visible = false; m.renderOrder = LAYERS[k].order || 0; m.onBeforeRender = () => this.pose(); this.root.add(m); } if (parent) parent.add(this.root);
    }
    pose() { const P = this.U.uP.value, v = this.v, q = this.pitch; for (let i = 0; i < 12; i++) P[i].set(v[i * 4], v[i * 4 + 1], v[i * 4 + 2], v[i * 4 + 3]); if (q) { P[0].z -= q; P[1].z -= q; P[9].x += q; P[9].y += q; } }      // (pitch: in high heels a foot stands on its ball whatever else it does: the ankle turned down, the toes up again. How much higher they stand is in kit.sole)
    dress(c = me(), coarse = 0) {  // put on what this character wears (nothing is done if they have it on already). coarse: made with few faces, for somebody seen small (1: from some 6 meters on, 2: twice as rough)
      this.c = c; const key = keyOf(c) + (coarse ? '~' + coarse : ''); if (key === this.key) return this; const o = made(c, key, coarse), was = this.made, K = o.kit; this.key = key; this.made = o; o.n++; for (const k in LAYERS) { const m = this.mesh[k]; m.geometry = o.geo[k]; m.visible = o.geo[k].index.count > 0; } if (was) shed(was);
      this.tris = o.tris; this.U.uE.value.fromArray(K.face); for (let i = 0; i < 15; i++) this.U.uF.value[i].fromArray(K.S.knuckles[i]); o.sheet.on(this.U); this.v[16] = K.S.joint; this.tall = K.S.tall; this.wide = o.wide; this.room = o.room; this.pitch = (ITEMS.shoes[c.shoes] || {}).pitch || 0; this.pouch = !!(c.coat && c.coat !== 'none' ? ITEMS.coat[c.coat] || {} : ITEMS.top[c.top] || {}).pouch; for (const f of AFTER) f(this, K, c); return this;
    }
    at(x, y, z, h) { const s = this.tall || 1, up = this.lift + (this.made ? this.made.kit.sole : 0); this.root.matrix.copy(mtx(x, y + up * s, z, h, s, s, s)); if (this.hip) this.root.matrix.multiply(this.hip); this.root.matrixWorldNeedsUpdate = true; this.pose(); return this; }      // standing here, facing that way (radians)
    like(man) { this.hip = null; this.go = undefined; this.root.matrix.copy(man.m); this.root.matrixWorldNeedsUpdate = true; for (let i = 0; i < 16; i++) this.v[i] = man.v[i]; for (let i = 20; i < 48; i++) this.v[i] = 0; this.v[38] = 0.5; this.v[18] = this.v[19] = 0.2; this.pose(); return this; }      // the same place and the same pose as somebody in a Crowd
    move(dt, t, how) { this.lift = AVATAR.MOVE.step(this, dt, t, Object.assign({ on: false, v: 0, run: false, back: false, wave: false, seed: 7 }, how)); return this; }      // one step on: standing about, walking, running (49_avatar_move.js)
    sit(kind, t, o) { AVATAR.MOVE.sit(this, kind, t, o); return this; }      // seated, in place of move: 'wheel', 'train', 'bench'; at() is then the point of the seat
    bare(k) { this.U.uBare.value = +k; return this; }      // the head left out of the picture (0 to 1: part of the way, in grains), not out of the shadow: for a camera that is their own eyes
    act(name, o) { AVATAR.MOVE.act(this, name, o); return this; }      // a short gesture on top of it
    show(yes) { this.root.visible = !!yes; return this; }
    dispose() { for (const f of this.last || []) f(); if (this.root.parent) this.root.parent.remove(this.root); for (const k in this.mesh) this.mats[k].dispose(); this.depth.dispose(); if (this.made) shed(this.made); this.made = null; this.key = ''; }
  }
  // the same character as one of the simple figures of a crowd: the six colors they are told by ([shirt, trousers, skin, hair, shoes, long sleeves])
  const plain = (c = me()) => [c.topC, c.legsC, c.skin, c.hairC, c.shoesC, 1];
  return { TABS, KIND, FIELDS, BY, ITEMS, LOOKS, hooks, field, item, part: f => PARTS.push(f), skull: f => { skull = f; }, axes: f => AXES.push(f), after: f => AFTER.push(f), layer, look: (name, c) => LOOKS.push({ name, c }), get me() { return me(); }, get rev() { return rev; }, wear, clean, shape, soon, loose: m => { LOOSE.push(m); return m; }, tidy: most => { shed(null, 0); for (const m of LOOSE) m.clear(); KEPT.clear(); return tidy(most); }, Kit, Figure, plain, BEND };
})();
