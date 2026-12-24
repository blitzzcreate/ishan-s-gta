// =====================================================================================
// Buildings: walls split into bays and floors (what is on them: 42_facade.js), roofs, rooftop
// units, awnings, shop signs, landmarks
// =====================================================================================
const PAINT = new PB('paint'), METAL = new PB('steel'), GLOW = new PB();
const FAC = { names: FACADE.names, uv: i => i }, facB = new FACADE.Walls();      // the kinds of bay a wall is put together from, and the walls themselves (42_facade.js)
// The places that can be entered (37_places.js). Where the front of one goes, the wall is left out: a flat picture of that front hangs in the gap until somebody comes near enough to go in (87_inside.js). What is left of a bay beside it is a bay of its own, or plain wall if there is little left, and so is what is over it
const OPENINGS = TEST.nogate ? [] : PLACES.find(D, BLD, onRoad, TOWN_ID); for (const o of OPENINGS) (o.b.open || (o.b.open = [])).push(o);
// What each building is like in life (36_houses.js): how high it is and how many floors it has. The outline stays as it is, and what has a room in it stays higher than the room
const tall = (q, b) => q.h > 45 && b.h < 32 || q.h > 2 * b.h && q.s > 5;
for (const b of BLD) {
  const q = b.hs = HOUSES.of(TOWN_ID, b.id) || (b.part && HOUSES.of(TOWN_ID, b.part)) || null; if (!q || b.part || b.shell || b.y0 || !q.h || q.q < 0.5 || (Math.abs(q.h - b.h) < 0.8 && q.s === b.lv) || tall(q, b)) continue;      // (the last: a tower that rises from what is only its lowest floors here)
  const low = Math.max(2.8, ...(b.open || []).map(o => Math.max(o.top + 0.7, o.up + (o.room.h || 3.6) + 0.6))), h = Math.max(q.h, low), s = clamp(q.s || b.lv, 1, 40), shop = /store|brick|mixed|wood|mall/.test(b.style) || q.e === 's'; b.h = h; b.lv = s > 1 ? Math.max(1, Math.min(s, Math.floor(h / 2.6))) : 1;
  b.gf = Math.max(low > 2.8 ? Math.min(low, h) : 0, b.lv > 1 ? clamp(h - (b.lv - 1) * 3.25, shop ? 3.6 : 2.9, shop ? 5 : 4.4) : shop ? Math.min(4.2, Math.max(h * 0.76, 3.1)) : h);
}
const GABC = { dark: 0x6a6c70, brown: 0x9a7a5e, sage: 0x93a596, teal: 0x6fae8f, mid: 0x8c8a88, gray: 0xa9aaac, white: 0xc9c9c6, tan: 0xb39a7c };      // pitched roofs: shingle and standing-seam metal
// Roofs that are not flat: a band of shingles or metal round the top (a mansard), one that slopes in from all sides (hip), a gable. The last two only where the outline is nearly a rectangle
for (const b of BLD) {
  const q = b.hs; if (!q || !Array.isArray(q.t) || q.q < 0.5 || b.part || b.shell || b.y0 || b.lv > 4 || b.roof === 'gable' || b.mans !== undefined || b.eave !== undefined || b.corn !== undefined || b.fascia !== undefined || /apt$|hotel|garage|tower/.test(b.style)) continue; const c = parseInt(q.t[1].slice(1), 16);
  if (q.t[0] === 'm') { b.mans = c; b.mh = clamp(b.h * 0.26, 1.1, 2.0); } else if (/g|h/.test(q.t[0]) && Math.abs(polyArea(b.P)) > 0.86 * b.rect[2] * b.rect[3] && b.rect[3] < 24) {
    const k = new THREE.Color(c), far = n => { const e = new THREE.Color(GABC[n]); return Math.abs(e.r - k.r) + Math.abs(e.g - k.g) + Math.abs(e.b - k.b); }; b.roof = 'gable'; b.hip = q.t[0] === 'h'; b.roofc = Object.keys(GABC).sort((x, y) => far(x) - far(y))[0]; b.h = Math.max(b.lv * 2.6, ...(b.open || []).map(o => Math.max(o.top + 0.7, o.up + (o.room.h || 3.6) + 0.6)), b.h * 0.74); b.gf = Math.min(b.gf, b.h);
  }
}
// Stretches of wall that belong to a place whose whole outside was built after the real one (37_twins.js: [[wall, from, to (m along it), up to which height], ...]): nothing of ours is put there
{ const L = typeof TWINS === 'undefined' || TEST.nogate ? [] : TWINS.of(TOWN_ID) || []; for (const t of L) { const b = BLD.find(q => q.id === String(t.b)); if (!b || !t.cut) continue; const A = b.P.away || (b.P.away = {}); for (const [i, s0, s1, y1] of t.cut) (A[i] || (A[i] = [])).push([s0, s1, y1]); } }
const away = (P, i, s, w = 0) => !!(P.away && P.away[i] && P.away[i].some(q => s > q[0] - w && s < q[1] + w)), left = (P, i, L, y) => { let F = [[0, L]]; for (const [a, b, h, d] of [...(P.away && P.away[i] || []), ...(P.over && P.over[i] || [])]) if (d ? y > d : y < h) F = F.flatMap(([p, q]) => [[p, Math.min(q, a)], [Math.max(p, b), q]].filter(v => v[1] - v[0] > 0.05)); return F; };      // left: what is left of a wall at height y: [[from, to], ...]. P.over: stretches where the front of one shop goes on above the edge of the roof, [from, to, 0, from what height]
TRIM.ring = function (P, prof, c, on) { if (!P.away && !P.over) return PB.prototype.ring.call(this, P, prof, c, on); const y = Math.min(...prof.map(q => q[1])), W = P.map((q, i) => i).filter(i => (!on || on(i)) && (P.away && P.away[i] && P.away[i].some(q => y < q[2]) || P.over && P.over[i] && y > P.over[i][0][3])); PB.prototype.ring.call(this, P, prof, c, i => (!on || on(i)) && !W.includes(i)); for (const i of W) { const w = wallOf(P, i); for (const [a, b] of left(P, i, w.L, y)) PB.prototype.ring.call(this, [w.at(a), w.at(b), w.at(b, -1), w.at(a, -1)], prof, c, k => k === 0); } };
// What stands between them: banks, salons, offices and shops one cannot go into, those with a name on the map and, along a wall that has shops in it, others that nobody has noted. They get fronts from the same kit (38_frontkit.js), so that a street is of one piece.
// The same things are told of them as of an opening (37_places.js); mute: there is no room behind it, only a picture. pic: which (42_facade.js: nl_...)
const NAMELESS = []; if (!TEST.nogate) {
  const LOOKS = { bank: [['tall', 0x2a2623], ['bronze', 0x2b2622], ['glass', 0x8d9296], ['tall', 0x33373b]], office: [['tall', 0x26292c], ['bronze', 0x3b3128], ['glass', 0x8d9296], ['steel', 0x1f2224]], beauty: [['steel', 0x1c1e20], ['paint', 0xd9d6cc], ['bronze', 0x2f2a26], ['tall', 0x24272a], ['paint', 0x2f3d3a]], shop: [['steel', 0x1c1e20], ['bronze', 0x342c26], ['paint', 0x22364a], ['paint', 0xddd8ca], ['oak', 0x86603e], ['tall', 0x26292c], ['paint', 0x3a4a40], ['walnut', 0x4a3020]] }; LOOKS.health = LOOKS.office; LOOKS.fitness = LOOKS.shop;
  const has = new Set(OPENINGS.map(o => o.poi)), names = new Map(); for (const p of D.pois) if (!p.lv && !has.has(p)) (names.get(p.b) || names.set(p.b, []).get(p.b)).push(p);
  for (const b of BLD) {
    const H = b.hs || {}, mall = b.style === 'mall' && b.fascia !== undefined, shops = H.e ? H.e === 's' : b.base === 'retail' || b.base === 'pier' || /^(store|brick|mixed|mall)$/.test(b.style), list = names.get(b.part || b.id) || [], gf = Math.min(b.gf, b.h); if (b.shell || b.y0 || gf < 3.35 || !shops && !list.length) continue;
    b.P.forEach((a, i) => {
      const w = wallOf(b.P, i); if (w.L < 5.2) return; const hd = (Math.atan2(w.nx, w.nz) / D2R + 360) % 360, mid = w.at(w.L / 2), hs = k => hashStr(b.id + ':' + i + k), street = mall ? angDiff(hd, b.fascia) <= 55 : facesStreet(mid[0], mid[1], w.nx, w.nz);
      const on = list.filter(p => !p.set && angDiff(hd, p.h) <= 40 && Math.abs((p.x - a[0]) * w.dz - (p.z - a[1]) * w.dx) < 2.5).map(p => ({ p, s: (p.x - a[0]) * w.dx + (p.z - a[1]) * w.dz })).filter(q => q.s > 0 && q.s < w.L), open = (b.open || []).filter(o => o.i === i); if (!street && !on.length) return;
      const taken = open.map(o => [o.s - o.hw - 0.8, o.s + o.hw + 0.8]), clear = (s, hw) => s - hw > 0.4 && s + hw < w.L - 0.4 && !taken.some(q => s + hw > q[0] && s - hw < q[1]) && !away(b.P, i, s, hw);
      const put = (s, hw, p) => {
        const id = b.id + ':' + i + ':' + Math.round(s * 4), h = k => hashStr(id + k), like = p && PLACES.like(TOWN_ID, p), sort = p ? p.k === 'food' || p.k === 'cafe' || p.k === 'bar' ? 'shop' : LOOKS[p.k] ? p.k : 'shop' : h('sort') < 0.6 ? 'shop' : h('sort') < 0.8 ? 'beauty' : 'office', L = LOOKS[sort], lk = L[Math.floor(h('look') * L.length)], d = h('door') < 0.4 ? hw - 1.45 : h('door') < 0.7 ? -hw + 0.45 : hw > 2 ? -0.5 : hw - 1.45, c = w.at(s), e = w.at(s + d + 0.5, 0.7);
        const front = { glass: [-hw, hw], sill: sort === 'office' || sort === 'bank' ? 0.3 : 0.45, head: 2.85, door: [d, d + 1], hinge: 'r', wall: 0.24 }, dress = like && like.front || { color: lk[1], make: lk[0], awning: mall ? null : H.a ? { kind: 'cloth', color: H.a[1] } : H.k ? { kind: { s: 'steel', w: 'flat', g: 'glass' }[H.k[0]] || 'steel', color: H.k[1] } : H.w || b.aw !== undefined ? null : undefined }; if (dress.awning === undefined) delete dress.awning;
        const o = { id, poi: p || null, mute: true, kind: sort === 'shop' || sort === 'beauty' ? ['boutique', 'cafe', 'boutique', 'street', 'boutique', 'scoop', 'grill', 'boutique'][Math.floor(h('pic') * (sort === 'beauty' ? 1 : 8))] : '', b, i, s, hw, lo: -hw, hi: hw, x: c[0], z: c[1], h: hd, up: (onRoad(e[0], e[1]) ? 0 : CURB) + 0.02, like: { front: dress }, frame: { make: lk[0], c: lk[1] }, dx: w.dx, dz: w.dz, a, room: { front }, pic: sort === 'office' || sort === 'health' || sort === 'bank' ? 'nl_office' : 'nl_shop', dim: h('dim') < 0.3 ? 0.35 : 0.8 + 0.5 * h('dim2') }; o.top = o.up + front.head + 0.08; if (p) p.set = o; taken.push([s - hw - 0.7, s + hw + 0.7]); (b.open || (b.open = [])).push(o); NAMELESS.push(o);
      };
      for (const { p, s } of on) for (const hw of [2.9, 2.2, 1.6]) { let k = 0; for (; k < 40; k++) { const q = s + (k & 1 ? 1 : -1) * Math.ceil(k / 2) * 0.25; if (clear(q, hw)) { put(q, hw, p); break; } } if (k < 40) break; }
      if (street && shops && (i === b.front || open.length || on.length || hs('shops') < 0.5)) { const T = [[-9, 0.35], ...taken, [w.L - 0.35, w.L + 9]].sort((x, y) => x[0] - y[0]); let e = 0; for (const [p, q] of T) { const g = p - e; if (g > 5.4) { const n = Math.max(1, Math.round(g / 7.8)), u = g / n, hw = u > 7.4 ? 2.9 : u > 5.9 ? 2.2 : 1.7; for (let k = 0; k < n; k++) { const s = e + u * (k + 0.5); if (clear(s, hw)) put(s, hw, null); } } e = Math.max(e, q); } }
    });
  }
}
FRONTKIT.plan([...OPENINGS, ...NAMELESS], D, BLD, onRoad);      // how wide the front of each place is, and what of the wall is left out for it (o.cut: 38_frontkit.js)
// (a color read off a photograph taken in the sun is louder than the paint is: the loudest are toned down)
const SOBER = {}, sober = hex => { if (SOBER[hex]) return SOBER[hex]; const c = new THREE.Color(hex), q = {}; c.getHSL(q); const s = q.s * Math.min(1, 1.6 - Math.abs(q.l * 2 - 1)); if (s > 0.5) c.setHSL(q.h, q.s * lerp(1, 0.74, clamp((s - 0.5) / 0.4, 0, 1)), q.l); return SOBER[hex] = c.convertSRGBToLinear(); };
const loud = hex => { const q = {}; new THREE.Color(hex).getHSL(q); return q.s > 0.42 && q.l > 0.34; };
const SKO = q => q ? WALL.no(q[0]) : 0, FRC = { w: 1, d: 2, b: 3, o: 4 };
// A long row of shops is many houses in one outline. Each shop has its own piece of the wall, from half way to its neighbor on the one side to half way on the other, made of what it is made of in life (37_likeness.js: front.wall). -> [{ s0, s1: from where to where along
// wall i (m), k: what it is made of, c: its color, over: [k, c] above the windows, where that is something else, dh: how much higher its top stands, jut: how far it stands out, from yj up (over its front), p: the shop }, ...]
const LSK = { brick: 'brick', boards: 'boards', panel: 'panel', concrete: 'conc', stone: 'ledge', stucco: 'stucco', tile: 'tile', slats: 'cedar', shingle: 'shingle', painted: 'painted', ribs: 'ribs', metal: 'metal', wood: 'cedar' }, SHOPS = new Map(); for (const p of D.pois) if (!p.lv) (SHOPS.get(p.b) || SHOPS.set(p.b, []).get(p.b)).push(p);
const stone = c => { const q = C(PLACES.hex(c)), l = q.r * 0.21 + q.g * 0.72 + q.b * 0.07; return l > 0.36 ? 'lime' : l < 0.03 ? 'granite' : 'ledge'; }, skinned = w => w ? typeof w === 'string' ? [WALL.no('stucco'), w] : w.c ? [WALL.no(w.k === 'stone' ? stone(w.c) : LSK[w.k] || 'stucco'), w.c] : null : null;      // (stone: pale slabs, black granite, or ledge stone, by its color)
const JUT = [0, 0.07, 0.15];
function pieces(b, i) {
  const has = b.pcs || (b.pcs = {}); if (has[i]) return has[i]; if (!b.P[i]) return []; const w = wallOf(b.P, i), hd = (Math.atan2(w.nx, w.nz) / D2R + 360) % 360, L = [];
  for (const p of SHOPS.get(b.part || b.id) || []) { const o = (b.open || []).find(o => o.poi === p), like = PLACES.like(TOWN_ID, p), fw = like && like.front && like.front.wall; let s; if (o) { if (o.i !== i) continue; s = o.s; } else { if (angDiff(hd, p.h) > 40 || Math.abs((p.x - w.a[0]) * w.dz - (p.z - w.a[1]) * w.dx) > 2.5) continue; s = (p.x - w.a[0]) * w.dx + (p.z - w.a[1]) * w.dz; if (s < 0 || s > w.L) continue; } L.push({ s, hw: o ? o.hw : 1.6, p, o, w: skinned(fw), over: fw && fw.over ? skinned(fw.over) : null }); }
  for (const o of b.open || []) if (o.mute && !o.poi && o.i === i) L.push({ s: o.s, hw: o.hw, p: { name: o.id }, w: null, over: null, o });
  L.sort((x, y) => x.s - y.s); const known = L.filter(q => q.w), row = b.row = b.row || known.length > 2 && new Set(known.map(q => q.w[1])).size > 2, out = [];
  const from = q => q.o && q.o.span ? q.o.s + q.o.span[0] : q.s - q.hw, to = q => q.o && q.o.span ? q.o.s + q.o.span[1] : q.s + q.hw;
  L.forEach((q, k) => { const l = L[k - 1], r = L[k + 1]; let s0 = l ? (to(l) + from(q)) / 2 : 0, s1 = r ? (to(q) + from(r)) / 2 : w.L; if (!row) { s0 = Math.max(s0, q.s - q.hw - 2.2); s1 = Math.min(s1, q.s + q.hw + 2.2); if (s0 < 1.6) s0 = 0; if (s1 > w.L - 1.6) s1 = w.L; }
    let c = q.w; if (!c && row) { const h = hashStr(q.p.name + 'wall'), W = [['stucco', '#8d8a82'], ['stucco', '#b9ab92'], ['brick', '#8a5a48'], ['stucco', '#6d7375'], ['painted', '#cfcabd'], ['boards', '#7f8a86'], ['stucco', '#a58f76'], ['brick', '#6f5146']][Math.floor(h * 8)]; c = [WALL.no(W[0]), W[1]]; } if (c) out.push({ s0, s1, k: c[0], c: sober(PLACES.hex(c[1])), over: q.over && [q.over[0], sober(PLACES.hex(q.over[1]))], dh: row ? Math.round(hashStr(q.p.name + 'top') * 4) * 0.28 : 0, p: q.p }); });
  if (row && b.roof !== 'gable') out.forEach((q, k) => { let j = Math.floor(hashStr(q.p.name + 'out') * 3); if (k && Math.abs(out[k - 1].s1 - q.s0) < 0.1 && JUT[j] === out[k - 1].jut) j = (j + 1) % 3; q.yj = Math.max(3.0, ...(b.open || []).filter(o => o.i === i && o.s > q.s0 && o.s < q.s1).map(o => o.up + (o.high || o.room.front.head + 0.1) + 0.05)); q.jut = q.yj < (b.lv > 1 ? b.gf + 0.25 : b.h - 0.5) ? JUT[j] : 0; });
  return has[i] = out;
}
const pieceAt = (b, i, s) => pieces(b, i).find(q => s >= q.s0 && s < q.s1) || null;
const CALM = { sf_1: 'sf_0', ap_sfd: 'ap_sf0', og_door: 'og_glass' }; let CUTS = null, HERE = null, HAS = false, OUT = null;      // CUTS: the openings in the building whose walls are being put up; HAS: that wall is laid out in pieces, one for each shop; OUT: how far this one stands out, and from what height on
function put(a, b, y0, y1, kind, tint) {
  const O = OUT; if (!O || y1 <= O.y + 0.02) return facB.quad(a, b, y0, y1, kind, tint); const q = p => [p[0] + O.nx * O.d, p[1] + O.nz * O.d]; if (y0 < O.y - 0.02) { if (!/^plain$|lank$/.test(FACADE.name[kind])) return facB.quad(a, b, y0, y1, kind, tint); facB.quad(a, b, y0, O.y, kind, tint); y0 = O.y; }
  return facB.quad(q(a), q(b), y0, y1, kind, tint);
}
function fq(a, b, y0, y1, kind, tint) {
  if (HERE && HERE.away) for (const i in HERE.away) {
    const w = wallOf(HERE, +i), off = p => Math.abs((p[0] - w.a[0]) * w.dz - (p[1] - w.a[1]) * w.dx), u = p => (p[0] - w.a[0]) * w.dx + (p[1] - w.a[1]) * w.dz; if (off(a) > 0.06 || off(b) > 0.06) continue; const s = u(a), e = u(b); if (e <= s) continue;
    for (const [s0, s1, top] of HERE.away[i]) { if (e <= s0 + 0.01 || s >= s1 - 0.01 || y0 >= top - 0.02) continue; const at = q => w.at(q), name = FACADE.name[kind], bare = FAC.names.plain, part = (p, q) => { if (q - p > 0.02) fq(at(p), at(q), y0, y1, q - p < (e - s) * 0.8 || q - p < 1.3 ? bare : kind, tint); }; part(s, Math.min(s0, e)); part(Math.max(s1, s), e); if (y1 > top + 0.02) facB.quad(at(Math.max(s, s0)), at(Math.min(e, s1)), top, y1, bare, tint); return; }
  }
  if (CUTS && y0 < 2) for (const o of CUTS) {
    const u = (p, q) => (p[0] - o.a[0]) * o.dx * q + (p[1] - o.a[1]) * o.dz * q, off = p => Math.abs((p[0] - o.a[0]) * o.dz - (p[1] - o.a[1]) * o.dx), s = u(a, 1), e = u(b, 1), ow = skinned(o.like && o.like.front && o.like.front.wall), own = ow && { k: 'plain', c: PLACES.hex(ow[1]), sk: ow[0] }, k = own && !HAS ? 0.45 : 0, [c0, c1, cy] = o.cut || [o.s - o.hw, o.s + o.hw, o.top], s0 = c0 - k, s1 = c1 + k; if (off(a) > 0.06 || off(b) > 0.06 || e <= s0 + 0.01 || s >= s1 - 0.01 || e <= s) continue;
    const at = q => [lerp(a[0], b[0], (q - s) / (e - s)), lerp(a[1], b[1], (q - s) / (e - s))], name = FACADE.name[kind], glass = /^ap_sf/.test(name), bare = FAC.names[own ? own.k : glass ? 'ap_blank' : STYLE[o.b.style][0]], side = (p, q) => { if (q - p > 0.02) fq(at(p), at(q), y0, y1, q - p < 1.3 || /door|lobby/.test(name) && !CALM[name] ? FAC.names[glass ? 'ap_blank' : STYLE[o.b.style][0]] : CALM[name] ? FAC.names[CALM[name]] : kind, tint); };
    side(s, Math.min(s0, e)); side(Math.max(s1, s), e); const u0 = Math.max(s, s0), u1 = Math.min(e, s1), tc = own ? sober(own.c) : glass ? DARKB : tint; const sk0 = facB.skin; if (own) facB.skin = own.sk; put(at(u0), at(u1), cy, y1, bare, tc); if (own) for (const [p, q] of [[u0, Math.min(u1, c0)], [Math.max(u0, c1), u1]]) if (q - p > 0.01) facB.quad(at(p), at(q), y0, cy, bare, tc); facB.skin = sk0; return;      // (own: the color of the piece of wall it has to itself)
  }
  if (y0 < 1 && HERE && !/^plain$|lank$/.test(FACADE.name[kind])) (HERE.win || (HERE.win = [])).push([(a[0] + b[0]) / 2, (a[1] + b[1]) / 2, Math.hypot(b[0] - a[0], b[1] - a[1]) * FACADE.half(kind)]);      // (so that nothing is hung before a window: fittings, 26_trim.js)
  put(a, b, y0, y1, kind, tint);
}
const DARKB = col(0x24272a), inOpening = (b, i, s, w = 0) => PLACES.inOpening(b, i, s, w) || away(b.P, i, s, w); facB.told = new Map();
const spill = (a, b, c) => { const x = (a[0] + b[0]) / 2, z = (a[1] + b[1]) / 2, w = Math.hypot(b[0] - a[0], b[1] - a[1]) / 2; if (!CUTS || !CUTS.some(o => Math.hypot(o.x - x, o.z - z) < o.hw + w - 0.6 && Math.abs((x - o.a[0]) * o.dz - (z - o.a[1]) * o.dx) < 0.1)) LMAP.spill(a, b, c); };      // the light a lit window throws on the sidewalk (a front throws its own)

// ----------------------------------------------------------------------------- all the writing in the town, on one sheet
// The sheet only says how much ink there is. Its red, green and blue are three pages of their own; a sign's two colors and its page are on the sign (uv.ink, QB).
// px: how big the letters are, less in a town with a great many signs, so that all of them find room.
const SGN = (() => {
  const W = 4096, H = 2048, c = mkCanvas(W, H), g = c.getContext('2d'), PAGE = ['#f00', '#0f0', '#00f'], known = new Map(), late = [], few = Math.min(1, Math.sqrt(480 / (D.pois.length + D.bsigns.length * 1.6 + D.nums.length * 0.3 + D.blades.length)));
  const rgb = q => { const k = new THREE.Color(q); return [k.r * 255, k.g * 255, k.b * 255].map(Math.round); }; let y = 0, page = 0, rows = []; g.fillStyle = '#000'; g.fillRect(0, 0, W, H); g.globalCompositeOperation = 'lighter';
  // room for w by h dots: in the row it wastes least of, or a new one -> [x, y, w, h, on which page]
  function alloc(w, h) { let r = null; for (const q of rows) if (q.h >= h && q.h < h * 1.3 + 4 && q.x + w <= W && (!r || q.h < r.h)) r = q; if (!r && y + h > H) { if (page < 2) { page++; y = 0; } else for (const q of rows) if (q.h >= h && q.x + w <= W && (!r || q.h < r.h)) r = q; if (page > 2 || !r && y + h > H) return null; } if (!r) { rows.push(r = { x: 0, y, h, page }); y += h + 3; } const rc = [r.x, r.y, w, h, r.page]; r.x += w + 3; return rc; }
  function rr_(X, Y, w, h, r) { g.beginPath(); g.moveTo(X + r, Y); g.arcTo(X + w, Y, X + w, Y + h, r); g.arcTo(X + w, Y + h, X, Y + h, r); g.arcTo(X, Y + h, X, Y, r); g.arcTo(X, Y, X + w, Y, r); g.closePath(); }
  const piece = (rc, w, h, bg, fg, bare) => { const uv = [(rc[0] + 0.5) / W, 1 - (rc[1] + h - 0.5) / H, (rc[0] + w - 0.5) / W, 1 - (rc[1] + 0.5) / H]; uv.ink = [...rgb(bg), bare ? 0 : 255, ...rgb(fg), rc[4] * 127]; return uv; };
  function text(lines, o = {}) {      // plain letters: on street signs, plaques, maps. With a face: in one of the letterings of ours (87_print.js), bare: without a board
    if (!Array.isArray(lines)) lines = [lines]; const key = lines.join('|') + JSON.stringify(o), had = known.get(key); if (had) return had;
    if (o.face) { const e = o.sub || 0.5, cap = SIGNS.FACE[o.face][0] / 100, H1 = 1.5 + (lines.length - 1) * e * 1.25, W1 = Math.max(...lines.map((s, i) => SIGNS.wide(s, o.face) * (i ? e : 1))) + 1; let y = H1 / 2 - (lines.length > 1 ? 0.78 : H1 / 2); const L = lines.map((s, i) => { if (i) y -= i > 1 ? e * 1.2 : 0.62 + e * 0.62; return { s, f: o.face, em: i ? e : 1, k: 0, x: 0, y: y - cap * (i ? e : 1) / 2 }; }), uv = sign({ L }, W1, H1, o.bg || '#000', o.fg || '#fff', o.bare), out = uv && { uv, aspect: W1 / H1 }; if (out) known.set(key, out); return out; }
    const px = Math.round((o.px || 54) * few), font = q => `${o.weight || 'bold'} ${q.toFixed(1)}px ${o.font || 'system-ui,-apple-system,Segoe UI,sans-serif'}`;
    let tw = 0; lines.forEach((l, i) => { g.font = font(px * (i ? o.sub || 0.5 : 1)); tw = Math.max(tw, g.measureText(l).width); }); const pad = o.pad !== undefined ? Math.round(o.pad * few) : Math.round(px * 0.5), w = Math.min(o.maxPx || 1200, Math.ceil(tw) + pad * 2), h = Math.round(px * (1.5 + (lines.length - 1) * (o.sub || 0.5) * 1.25));
    const rc = alloc(w, h); if (!rc) return null; g.save(); g.translate(rc[0], rc[1]); g.fillStyle = g.strokeStyle = PAGE[rc[4]]; if (o.border) { g.lineWidth = (o.bw || 4) * few; rr_(4, 4, w - 8, h - 8, Math.max(2, (o.round !== undefined ? o.round : 8) - 3)); g.stroke(); }
    PLACES.write(g, lines, { x: w / 2, y: lines.length > 1 ? px * 0.78 : h / 2 + px * 0.04, px, sub: o.sub, most: w - pad * 1.2, font }); g.restore(); const out = { uv: piece(rc, w, h, o.bg || '#000', o.fg || '#fff'), aspect: w / h }; known.set(key, out); return out;
  }
  // a name over a door, laid out in meters (SIGNS.lay), on its board or by itself: a piece of the sheet w by h meters large -> uv. Its letters come with the page, but after it: until then its place stays empty
  const letters = (rc, k, L, q, w, h, line) => { g.save(); g.translate(rc[0], rc[1]); g.fillStyle = g.strokeStyle = PAGE[k]; if (line) { g.lineWidth = Math.max(1.4, 0.012 * q); g.strokeRect(0.045 * q, 0.045 * q, w - 0.09 * q, h - 0.09 * q); } SIGNS.ink(g, L.L, q, w / 2, h / 2); g.restore(); };
  function sign(L, w, h, bg, fg, bare, line) {
    const q = Math.min(54 * few / Math.max(...L.L.map(r => r.em)), 1300 / w, 420 / h), a = Math.ceil(w * q), b = Math.ceil(h * q), rc = alloc(a, b); if (!rc) return null; const job = [rc, rc[4], L, q, a, b, line]; if (PLACES.lettered) letters(...job); else late.push(job); return piece(rc, a, b, bg, fg, bare);
  }
  function again() { if (!late.length || !PLACES.lettered) return; for (const j of late.splice(0)) letters(...j); if (S.tex) S.tex.needsUpdate = true; }
  // A board with writing on it, or (where it has none: aBg.a) the writing by itself. Each dot takes as much of the ink as the letters cover of it, so that they neither crumble nor flicker far off; and from where a stroke is thinner than a dot
  // it is drawn a little bolder than it is, as an eye that knows the letters sees it: a name can be read from a car across the street, a small line under it melts into gray
  function mat(tex, o) {
    const m = std({ ...OVER, ...o }); m.onBeforeCompile = sh => {
      withGU(sh); sh.uniforms.uInk = { value: tex }; sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nattribute vec4 aBg, aFg; varying vec2 vIU; varying vec4 vI0, vI1;').replace('#include <begin_vertex>', '#include <begin_vertex>\n vIU = uv; vI0 = vec4( pow( aBg.rgb, vec3( 2.2 ) ), aBg.a ); vI1 = vec4( pow( aFg.rgb, vec3( 2.2 ) ), aFg.a );');
      sh.fragmentShader = sh.fragmentShader.replace('#include <common>', '#include <common>\nuniform sampler2D uInk; varying vec2 vIU; varying vec4 vI0, vI1; float gInk;')
        .replace('#include <color_fragment>', '{ vec3 k = texture2D( uInk, vIU, -0.4 ).rgb; float q = vI1.w < 0.25 ? k.r : vI1.w < 0.75 ? k.g : k.b, e = length( vec2( dFdx( vIU.x ), dFdy( vIU.x ) ) ) * 4096.0, f = smoothstep( 0.7, 2.2, e ), w = clamp( e * 0.7, 0.14, 0.5 ); gInk = mix( smoothstep( 0.5 - w, 0.5 + w, q ), clamp( q * ( 1.15 + 0.65 * smoothstep( 1.5, 5.0, e ) ), 0.0, 1.0 ), f ); if ( vI0.w < 0.5 ) { if ( gInk < 0.004 ) discard; diffuseColor = vec4( vI1.rgb, gInk ); } else diffuseColor = vec4( mix( vI0.rgb, vI1.rgb, gInk ), 1.0 ); }')
        .replace('#include <emissivemap_fragment>', 'totalEmissiveRadiance *= diffuseColor.rgb * mix( 0.75, 1.2, gInk );\n#include <emissivemap_fragment>');
    }; m.customProgramCacheKey = () => 'ink'; return m;
  }
  const S = { c, text, sign, mat, again, tex: null, qb: new QB(), lit: new QB(), list: [] }; return S;      // (list: every name that hangs in the town, for those who come close to it: 87_inside_sign.js)
})();
const STY = [['#1d2a3a', '#f4efe2', 'bold', 'Georgia,serif'], ['#f3efe6', '#22313f', 'bold', ''], ['#262626', '#f0c75e', 'bold', 'Georgia,serif'], ['#7a1f1f', '#fff4e0', 'bold', ''], ['#1f4d3a', '#f6f1e4', '600', '"Trebuchet MS",system-ui,sans-serif'],
['#ffffff', '#b3261e', 'bold', ''], ['#0f3d5c', '#ffffff', '600', ''], ['#3b2a20', '#f2e3c6', 'italic bold', 'Georgia,serif'], ['#e9e1cf', '#5a2d0c', 'bold', 'Georgia,serif'], ['#141414', '#ffffff', '500', ''], ['#4a2a55', '#f7eefc', 'bold', ''], ['#e8b923', '#1d1d1d', 'bold', '']];
const placedSigns = [];
function wallSign(x, z, h, y, label, o = {}) {      // a plain board: on monuments, by the gates of parks, at the pier
  const hs = hashStr(label + (o.salt || '')), st = o.sty || STY[Math.floor(hs * STY.length)], t = SGN.text(label, { px: o.px || 54, bg: st[0], fg: st[1], weight: st[2], font: st[3] || undefined, border: o.border, round: o.round }); if (!t) return null; let hh = o.hh || 0.6, w = hh * t.aspect; if (w > (o.maxW || 4.4)) { w = o.maxW || 4.4; hh = w / t.aspect; } y = roomOn(x, z, h, y, w, hh);
  const n = fwd(h), ry = h * D2R, deep = o.thin ? 0.026 : 0.13, off = o.thin ? 0.002 : 0.02; FINE.as('pmetal').box(x + n[0] * (deep / 2 + off), y, z + n[1] * (deep / 2 + off), w + 0.07, hh + 0.07, deep, ry, shade(col(st[0]), 0.55 + 0.25 * hs));
  (o.lit === false ? SGN.qb : SGN.lit).sign(x, y - hh / 2, z, h, w, hh, t.uv, off + deep + (o.thin ? 0.006 : 0.015)); return { y, w, hh, uv: t.uv, aspect: t.aspect };
}
// where on that wall there is room for it: at y, or higher up, if others hang there
function roomOn(x, z, h, y, w, hh, step = 0.72) { for (let k = 0; k < 4; k++) { if (!placedSigns.some(s => angDiff(s.h, h) < 30 && Math.hypot(s.x - x, s.z - z) < (s.w + w) / 2 + 0.25 && Math.abs(s.y - y) < (s.hh + hh) / 2 + 0.08)) break; y += step; } placedSigns.push({ x, z, h, y, w, hh }); return y; }
// The name of a house or a place as it hangs there: its board, and the writing on it as one sees it from far off. Whoever comes close sees it made of metal, wood, glass and light instead (SIGNWORK, 87_inside_sign.js), from what is noted here
//   q: what it says and how it is made (37_signs.js); o: { most, high: how large it may be; y: how high up its middle is wanted; lo, hi: between which heights it has to stay; out: how far something stands out of the wall there; awn: the awning it is written on: { y: the lower edge of its cloth in front, out: how far from the wall that is }; pane: [its middle along the wall, its height, how wide] }
function hangSign(x, z, h, q, o = {}) {      // rv: to the right along the wall, as one reads it
  const single = q.make === 'letters' || q.make === 'glass' || q.make === 'neon' && !q.board || q.make === 'awning' || q.make === 'valance', cap = q.h || 0.36, cloth = q.make === 'awning' || q.make === 'valance', mx = cloth ? 0.02 : single ? 0.05 : q.make === 'round' ? 0 : Math.max(0.12, cap * 0.62), my = cloth ? 0.012 : single ? 0.05 : q.make === 'round' ? 0 : Math.max(0.08, cap * 0.44), n = fwd(h), rv = [-n[1], n[0]], ry = h * D2R; let most = o.most || 4.4, high = Math.min(o.high || 99, (o.hi || 99) - (o.lo || 0)); if (q.w > cap * 2) most = Math.min(most, q.w);
  if (q.make === 'valance' || q.make === 'awning') { if (!o.awn) { q.make = q.board ? 'board' : 'letters'; return hangSign(x, z, h, q, o); } high = o.awn.high || 0.16; most = o.awn.most || most; } else if (q.make === 'glass') { if (!o.pane) { q.make = 'letters'; return hangSign(x, z, h, q, o); } most = o.pane[2]; high = o.pane[4] || 0.9; } else if (o.stand) { most = o.stand.most; high = 0.9; } else if (q.make === 'blade') { most = q.tall ? q.w || 2.4 : Math.max((q.w || 0.95) * 1.2, cap * 5); high = q.tall ? 0.8 : 0.72; } else if (q.make === 'hung') { most = Math.min(most, q.w || 1.9); high = 0.42; }
  let L = SIGNS.lay(q, Math.max(0.3, most - 2 * mx), Math.max(0.12, Math.min(high, 1.5) - 2 * my), o.lines); if (q.make === 'round') { const d = l => Math.hypot(l.w, l.h); for (const n of [2, 3]) { const l = SIGNS.lay(q, 1.5, 1.2, n); if (d(l) < d(L) * 0.92) L = l; } if (d(L) > 1.55) L = SIGNS.lay(Object.assign({}, q, { h: L.cap * 1.55 / d(L) }), 9, 9, L.main.length); }      // (on a round board in as many lines as fill it best)
  const long = q.w && (q.make === 'board' || q.make === 'box') ? Math.min(q.w, o.most || 9) : 0; let w = Math.max(L.w + 2 * mx, long), hh = L.h + 2 * my; const tall = q.tall && !single; if (tall) [w, hh] = [hh + 0.06, w + 0.1]; if (q.make === 'round') w = hh = Math.max(q.w || 0, Math.hypot(L.w, L.h) * (q.form === 'oval' ? 1.02 : 1.06) + 0.16);
  const cw = q.make === 'round' || tall ? L.w + 0.08 : w, ch = q.make === 'round' || tall ? L.h + 0.08 : hh, bg = q.board || '#000000', bd = col(PLACES.hex(bg)), hs = hashStr(q.text + 'side'), s = { q, L, w, hh, cw, ch, x, z, h, y: 0, out: o.out || 0, base: 0, quads: [], single, hs, b: o.b, front: o.front, tall }, strips = [], put = (Q, X, y, Z, a, uv, push, ww = cw, H1 = ch) => { if (tall) { s.quads.push([Q, Q.p.length / 3, null, 1]); const m = fwd(a), e = [-m[1], m[0]], P = (i, k) => [X + e[0] * i * H1 / 2 + m[0] * push, y + k * ww / 2, Z + e[1] * i * H1 / 2 + m[1] * push]; Q.quad(P(-1, 1), P(-1, -1), P(1, -1), P(1, 1), uv, [m[0], 0, m[1]]); return; } for (const [f0, f1, main] of strips) { const v = [uv[0], lerp(uv[1], uv[3], f0), uv[2], lerp(uv[1], uv[3], f1)]; v.ink = uv.ink; s.quads.push([Q, Q.p.length / 3, null, main]); Q.sign(X, y + (f0 - 0.5) * H1, Z, (a + 360) % 360, ww, (f1 - f0) * H1, v, push); } }, uv = SGN.sign(L, cw, ch, bg, q.color, single || tall || q.make === 'round', q.border && !single); if (!uv) return null; s.uv = uv;
  // (cut between the name and the small lines, each of which turns into real letters at its own distance: [from, to: parts of the height, whether it is the name])
  { const up = r => r.y + r.em * 0.8, G = []; for (const r of L.L.slice().sort((a, b) => a.y - b.y)) { const g = G[G.length - 1]; if (g && g.m === r.m) { g.a = Math.min(g.a, r.y); g.b = Math.max(g.b, up(r)); } else G.push({ m: r.m, a: r.y, b: up(r) }); } let f = 0; G.forEach((g, i) => { const n = G[i + 1], t = n && Math.min(g.b, n.a), e = n ? clamp((t + (n.a - t) * 0.15) / ch + 0.5, f, 1) : 1; strips.push([f, e, g.m]); f = e; }); }
  if (q.make === 'awning' || q.make === 'valance') {      // (tilt: on the slope of the cloth, leaning back by that much)
    s.y = o.awn.y; s.base = o.awn.out; s.tilt = o.awn.tilt || 0; if (!s.tilt) put(SGN.qb, x, s.y, z, h, uv, o.awn.out + 0.012); else { const C1 = Math.cos(s.tilt), S1 = Math.sin(s.tilt), P = (a, b) => { const e = s.base - b * hh / 2 * S1 + 0.012 * C1; return [x + rv[0] * a * w / 2 + n[0] * e, s.y + b * hh / 2 * C1 + 0.012 * S1, z + rv[1] * a * w / 2 + n[1] * e]; }; s.quads.push([SGN.qb, SGN.qb.p.length / 3, null, 1]); SGN.qb.quad(P(-1, -1), P(1, -1), P(1, 1), P(-1, 1), uv, [n[0] * C1, S1, n[1] * C1]); }
  } else if (q.make === 'glass') { s.x = x += rv[0] * o.pane[0]; s.z = z += rv[1] * o.pane[0]; s.y = o.pane[1]; s.glass = o.pane[3]; put(SGN.lit, x, s.y, z, h, uv, s.glass === undefined ? 0.01 : s.glass + 0.004); }
  else if (o.stand && single) { s.y = o.stand.y + hh / 2 - my; s.base = s.out = o.stand.out; s.stand = 1; if (q.lit === 'halo') q.lit = 'face'; put(q.lit ? SGN.lit : SGN.qb, x, s.y, z, h, uv, s.base + 0.03); }      // (letters on the edge of a canopy)
  else if (o.under && q.make === 'hung') { s.y = o.under.y - 0.07 - hh / 2; s.base = o.under.out; s.deep = 0.03; s.push = 0.03; s.hung = 1; FINE.as('pmetal').box(x + n[0] * s.base, s.y, z + n[1] * s.base, w + 0.03, hh + 0.03, 0.03, ry, shade(bd, 0.7)); put(SGN.qb, x, s.y, z, h, uv, s.base + 0.03); }
  else if (q.make === 'blade') {      // out over the sidewalk, on an arm: to be read along the street, from both sides
    const sd = o.side || (hashStr(q.text + 'c') < 0.5 ? 1 : -1), al = o.along === undefined ? 1.6 : o.along; s.x = x += rv[0] * sd * al; s.z = z += rv[1] * sd * al; s.y = Math.min(q.tall ? 99 : o.hi || 99, Math.max((q.tall ? 3.1 : 2.55) + hh / 2, Math.min(3.2, (o.lo || 0) + hh / 2))); s.reach = 0.16 + w / 2 + s.out; const cx = x + n[0] * s.reach, cz = z + n[1] * s.reach, y = s.y, yb = y + hh / 2 + 0.12, far = s.reach + w / 2;
    FINE.as('pmetal').box(cx, y, cz, w + 0.03, hh + 0.03, 0.05, ry + Math.PI / 2, shade(bd, 0.7)); for (const a of [90, -90]) put(q.lit ? SGN.lit : SGN.qb, cx, y, cz, h + a, uv, 0.03); FINE.as('pmetal').pipe([[x, yb, z], [x + n[0] * (far + 0.04), yb, z + n[1] * (far + 0.04)]], 0.014, TRIMC[1], 5); for (const k of [s.reach - w * 0.36, s.reach + w * 0.36]) FINE.pipe([[x + n[0] * k, yb, z + n[1] * k], [x + n[0] * k, y + hh / 2, z + n[1] * k]], 0.008, TRIMC[1], 4);
  } else {
    let y = o.y === undefined ? 3.4 : o.y; if (o.lo !== undefined) y = Math.max(y, o.lo + hh / 2 + 0.05); if (o.hi !== undefined) y = Math.min(y, o.hi - hh / 2 - 0.04); if (o.foot) y = o.foot + hh / 2; s.y = y = o.still ? y : roomOn(x, z, h, y, w, hh, hh + 0.12);
    const deep = single ? 0 : (q.make === 'box' ? 0.16 : q.make === 'hung' ? 0.03 : q.make === 'round' ? 0.07 : 0.05) + (q.make === 'hung' ? 0 : s.out), off = 0.012 + (single ? 0 : o.base || 0), push = single ? s.out + 0.03 : off + deep + 0.012, sc = q.edge ? col(PLACES.hex(q.edge)) : shade(bd, 0.55 + 0.25 * hs); s.deep = deep; s.base = single ? s.out : o.base || 0; s.push = push - (single ? 0 : s.base);      // (base: how far before the wall the back of a board is: on the edge of a canopy)
    if (q.make === 'round') { const r = w / 2; s.r = r; const M = new THREE.Matrix4().makeRotationFromEuler(new THREE.Euler(Math.PI / 2, ry, 0, 'YXZ')).setPosition(x + n[0] * off, y, z + n[1] * off); FINE.as('pmetal').add(lathe([[r, 0], [r, deep - 0.012], [r - 0.012, deep]], 40), M, sc); FINE.add(lathe([[r - 0.012, deep], [0, deep + 0.001]], 40), M, bd); }
    else if (!single) FINE.as('pmetal').box(x + n[0] * (deep / 2 + off), y, z + n[1] * (deep / 2 + off), w + 0.03, hh + 0.03, deep, ry, sc);
    put(q.lit ? SGN.lit : SGN.qb, x, y, z, h, uv, push);
    if (q.lit === 'lamps' && w > 0.9 && !o.base) {      // swan-neck lamps over the name: a plate on the wall, an arm that goes straight out of it and bends over, a shade that looks down at the board
      const k = w > 3 ? 3 : w > 1.5 ? 2 : 1, a = push + 0.40, yb = o.lamps ? o.lamps + 0.12 : y + hh / 2 + 0.17; s.lamps = []; for (let i = 0; i < k; i++) {
        const e = (i - (k - 1) / 2) * w / k, P3 = (u, v) => [x + rv[0] * e + n[0] * u, v, z + rv[1] * e + n[1] * u], c = TRIMC[1]; s.lamps.push([e, yb + 0.03, a - 0.03]); const M = (u, v, lean) => new THREE.Matrix4().makeRotationFromEuler(new THREE.Euler(lean, ry, 0, 'YXZ')).setPosition(...P3(u, v));
        FINE.as('pmetal').add(lathe([[0.036, 0], [0.036, 0.008], [0.02, 0.016], [0, 0.016]], 14), M(s.out + 0.001, yb, Math.PI / 2), c); FINE.pipe([P3(s.out, yb), P3(a * 0.30, yb), P3(a * 0.46, yb + 0.030), P3(a * 0.58, yb + 0.085), P3(a * 0.70, yb + 0.135), P3(a * 0.83, yb + 0.150), P3(a * 0.94, yb + 0.125), P3(a * 1.0, yb + 0.075)], 0.0115, c, 6);
        FINE.add(lathe([[0.115, -0.085], [0.108, -0.050], [0.070, -0.012], [0.030, 0.012], [0.022, 0.050], [0, 0.056]], 16), M(a, yb + 0.050, 0.42), c); const g = P3(a - 0.030, yb - 0.018); GLOW.sph(g[0], g[1], g[2], 0.036, col(0xffe2b0));
      }
    }
  }
  SGN.list.push(s); return s;
}

// ----------------------------------------------------------------------------- walls
// Fired clay is never as loud as a color picked off a photograph taken in the sun: the redder that is, the more it is toned down
const CLAY = {}, clay = hex => { if (CLAY[hex]) return CLAY[hex]; const c = C(hex), l = c.r * 0.2126 + c.g * 0.7152 + c.b * 0.0722, k = c.r > c.b ? 0.36 * clamp((0.24 - Math.min(c.g, c.b) / c.r) / 0.15, 0, 1) : 0; return CLAY[hex] = new THREE.Color(lerp(c.r, l * 1.10, k), lerp(c.g, l * 0.99, k), lerp(c.b, l * 0.94, k)); };
const PAL = {
  store: [0xd8c9a8, 0xb9b2a6, 0xc8b8a0, 0xa9b39c, 0x9fb0bd, 0xe6e2d8, 0xc89f86, 0xd4b77a, 0x8e9aa3], brick: [0x9a5a44, 0x7d5a47, 0xb08a66, 0x6d4c41, 0xa8674c],
  mixed: [0xd9d2c2, 0xb7b0a2, 0xc2a98a, 0x9aa7ad, 0xe3ded2, 0xa58f7a, 0x8d9a8a], condo: [0xdccfb4, 0xc4b8a4, 0xe5e0d4, 0xa9b4b0, 0xc9a98c, 0xb3a58f],
  office: [0xb8bcc0, 0xa8b0b5, 0xc9c4b8, 0x9aa4ab], concrete: [0x9c9c98, 0x8a8d8f], house: [0xe8e6df, 0x8fa3b3, 0x9dab8e, 0xcdbf9f, 0x6f7479, 0xd9c77e, 0x9b5448, 0xb9c3c9],
  stucco: [0xd8cdb8, 0xc9bca4, 0xe2ddd0, 0xb0b8b4, 0xbfa48a], hall: [0xf3f1ea],
  apt: [0xdedfe0, 0xe6e4de, 0xcfd3d6], hotel: [0xe2e0da], apt_old: [0xcdbf9f, 0xbfb49c], mall: [0xd8c7a4], garage: [0xbdb8ae], wood: [0x8f9296],
  tower: [0x6f93b4, 0x7fa5a3, 0x8b9aa6, 0x5f7f9f, 0x9db4c2, 0x6d8a7f, 0x7a8fa8], rtower: [0x86a6bd, 0x9bb5c4, 0x7d9cae, 0x8fb0a8]
};
const TWALL = [0xd8dadb, 0xb9bcbf, 0xe6e2d8, 0x8d9296, 0xcfd3d6];      // what a tower nobody has looked at is clad in besides its glass
const STYLE = { store: ['plain', 3.6], brick: ['brickBlank', 3.4], mixed: ['plain', 3.5], condo: ['plain', 3.6], office: ['panelBlank', 3.2], concrete: ['concBlank', 4.0], house: ['sidingBlank', 3.0], stucco: ['plain', 3.4], hall: ['sidingBlank', 3.2], apt: ['ap_blank', 3.5], hotel: ['ap_blank', 3.5], apt_old: ['plain', 3.6], mall: ['plain', 4.4], garage: ['concBlank', 4.2], wood: ['sidingBlank', 3.4], tower: ['panelBlank', 3.2], rtower: ['ap_blank', 3.4] };
const MODERN = { apt: 1, hotel: 1, garage: 1 }, TOWER = { tower: 1, rtower: 1 }, APT3 = [0xdcdcda, 0x8c9198, 0x3c4046];     // the newer blocks are built another way (see modernWalls); the three colours of one nobody noted
// roofs by colour, where the colour is known: a white membrane, pale or dark gravel, brown and green-grey shingles, a paved deck
const ROOFC = { white: [0xe7e7e3, 0], gray: [0xffffff, 1], mid: [0xb4b4b6, 1], dark: [0x6a6d72, 1], tan: [0xd9c8a6, 1], brown: [0xb48c6c, 1], deck: [0xcfcbc2, 1], plaza: [0xe2d8c2, 1], green: [0x8fae5e, 1], sage: [0xa4b4a6, 1] };
function polyArea(P) { let a = 0; for (let i = 0, j = P.length - 1; i < P.length; j = i++) a += (P[j][0] + P[i][0]) * (P[j][1] - P[i][1]); return Math.abs(a / 2); }
const isFrontish = (b, i) => i === b.front || (b.st && b.st[i]);
function facesStreet(mx, mz, nx, nz) { for (let t = 1.5; t <= 15; t += 1.5) if (onRoad(mx + nx * t, mz + nz * t)) return true; return false; }
const roofPolys = [], roofYs = [], gableQB = new QB(), roofBy = {}, gableBy = {};
// A newer block: every bay keeps its colour and its kind (window, balcony, dark strip) from the first floor to the roof, the colours change
// from one pair of bays to the next, shops or a brick base at street level, real balconies and a canopy over the pavement where a street runs past.
function modernWalls(b, r) {
  const N = FAC.names, P = b.P, n = P.length, H = b.hs || {}, C3 = H.w && H.w[0] !== 'glass' ? [H.w, H.o && H.o[0] !== 'glass' ? H.o : H.w, H.w].map(q => sober(q[1])) : (b.c || APT3).map(col), c0 = C3[0], c1 = C3[1] || c0, c2 = C3[2] || c1, white = col(0xffffff), dark = col(0x2a2d31), k0 = H.w ? SKO(H.w) : 0, k1 = H.o && H.o[0] !== 'glass' ? SKO(H.o) : k0, kl = H.l && H.l[0] !== 'glass' ? { k: SKO(H.l), c: sober(H.l[1]) } : null, at = H.o ? H.o[2] : ''; facB.frame = FRC[H.n] || 0;
  const base = b.y0 || 0, gf = Math.min(b.gf, b.h - base), lv = Math.max(1, b.lv), up = lv > 1 ? (b.h - base - gf) / (lv - 1) : 0, pat = at === 't' || at === 'h' || H.w && !H.o ? 'solid' : at === 'b' ? b.pat === 'halves' ? 'halves' : 'bays' : b.pat || 'bays', bal = H.b !== undefined ? H.b : b.bal === undefined ? H.w ? 0 : 2 : b.bal, hotel = b.style === 'hotel', garage = b.style === 'garage';
  const topC = at === 't' ? c1 : !H.w && b.top !== undefined ? col(b.top) : null, baseC = (b.base === 'brick' || b.base === 'pier') ? clay(b.cb || 0x8f4a3c) : col(0xb9b6ae), rail = H.r === 'w' ? 'w' : H.r === 'g' ? 'g' : H.r ? '' : b.rail, railC = rail === 'w' ? col(0xe4e4e0) : rail === 'g' ? col(0x86aac6) : dark, bars = H.r ? H.r !== 'g' : b.rail !== 'g' && b.rail !== undefined || hashStr(b.id + 'rail') < 0.55, awC = b.aw !== undefined ? col(b.aw) : null; let mod = 0;
  const seed0 = Math.floor(hashStr(b.id) * 1e9), copC = TRIMC[hashStr(b.id + 'k') < 0.6 ? 1 : 3]; b.st = P.map(() => false); coping(P, b.h + 0.02, b.h + 0.75, copC, col(0xb9b6ae));
  for (let i = 0; i < n; i++) {
    const a = P[i], c = P[(i + 1) % n], L = Math.hypot(c[0] - a[0], c[1] - a[1]); if (L < 0.35) continue;
    const blank = L < 2.6, nb = blank ? 1 : Math.max(1, Math.round(L / 3.5)), nx = (c[1] - a[1]) / L, nz = -(c[0] - a[0]) / L, ry = Math.atan2(nx, nz), bw = L / nb;
    const street = !blank && facesStreet((a[0] + c[0]) / 2, (a[1] + c[1]) / 2, nx, nz), isFront = i === b.front, w = wallOf(P, i), out = !garage && L > 11 && lv > 2 ? (hotel ? 0.22 : 0.42) : 0; if (street) b.st[i] = true;      /* (out: how far some of the bays stand out from the wall, from the second floor up) */
    for (let j = 0; j < nb; j++, mod++) {
      const pa = [lerp(a[0], c[0], j / nb), lerp(a[1], c[1], j / nb)], pb = [lerp(a[0], c[0], (j + 1) / nb), lerp(a[1], c[1], (j + 1) / nb)], mx = (pa[0] + pb[0]) / 2, mz = (pa[1] + pb[1]) / 2;
      const g = Math.floor(mod / (pat === 'halves' ? 8 : 2)), hsh = mulberry(seed0 + g * 7919)(), strip = pat === 'strips' && mod % 3 === 1;
      const bc = (pat === 'solid' || pat === 'strips' || pat === 'bands') ? c0 : pat === 'halves' ? (g % 2 ? c1 : c0) : hsh < 0.5 ? c0 : hsh < 0.82 ? c1 : c2;
      const balc = !hotel && !garage && !strip && !blank && (bal >= 3 || (bal === 2 && mod % 2 === 0) || (bal === 1 && mod % 4 === 0));
      const same = (k, d) => { const e = mod + d; return k + d >= 0 && k + d < nb && Math.floor(e / (pat === 'halves' ? 8 : 2)) % 2 === 1; }, o = out && (pat === 'halves' ? nb > 9 : true) && g % 2 === 1 && !strip ? out : 0, qa = w.at(L * j / nb, o), qb = w.at(L * (j + 1) / nb, o), yo = base + (base ? 0 : gf);
      for (let f = 0; f < lv; f++) {
        const y0 = base + (f === 0 ? 0 : gf + up * (f - 1)), y1 = base + (f === 0 ? gf : gf + up * f); let name, tc = bc; facB.skin = tc === c1 && c1 !== c0 ? k1 : k0;
        if (garage) { name = 'gar_0'; tc = c0; }
        else if (blank) name = 'ap_blank';
        else if (f === 0 && !base) {
          if (b.base === 'retail' && street) { name = (isFront && j === Math.floor(nb / 2)) ? 'ap_sfd' : r() < 0.72 ? 'ap_sf0' : 'ap_sf1'; tc = c0; }
          else if (b.base === 'pier') { name = !street ? (r() < 0.2 ? 'co_door' : 'brickBlank') : (isFront && j === Math.floor(nb / 2)) ? 'sf_1' : r() < 0.75 ? 'sf_0' : 'sf_3'; tc = baseC; }      /* brick piers and tall glass */
          else if (b.base === 'brick') { name = street ? (r() < 0.5 ? 'br_w0' : 'br_w3') : 'brickBlank'; tc = baseC; }
          else if (b.base === 'conc' || (b.base === 'retail' && !street)) { name = r() < 0.25 ? 'co_louver' : r() < 0.12 ? 'co_door' : 'concBlank'; tc = baseC; }
          else name = (isFront && j === Math.floor(nb / 2)) ? 'ap_sfd' : r() < 0.2 ? 'ap_blank' : 'ap_w' + (r() < 0.5 ? 0 : 2);
          const pc = pieceAt(b, i, L * (j + 0.5) / nb) || kl; if (pc) { tc = pc.c; facB.skin = pc.k; } else if (tc === baseC && k0) facB.skin = b.base === 'brick' || b.base === 'pier' ? WALL.no('brick') : WALL.no('conc');
        } else {
          if ((pat === 'bands' || at === 'h') && f % 2 === 0) { tc = c1; facB.skin = k1; }
          if (topC && f === lv - 1) { tc = topC; if (at === 't') facB.skin = k1; }
          const lit = r() < 0.45 ? 1 : 0, real = balc && street;
          name = strip ? 'ap_s' + lit : balc ? (real ? 'ap_d' : 'ap_b') + lit : (!street && r() < 0.14) ? 'ap_blank' : 'ap_w' + Math.floor(r() * 4);
          if (real) { const sc = (b.tintK || (b.tintK = {}))[tc.getHex()] || (b.tintK[tc.getHex()] = tc.clone().multiplyScalar(0.72)); balcony(w, L * (j + 0.5) / nb, o, y0 + 0.05, Math.min(bw - 0.7, 2.7), 1.15, sc, railC, bars); }      /* the slab takes the colour of its wall, a shade darker, so that from above the wall still reads as its own colour */
        }
        if (o && (f > 0 || base)) fq(qa, qb, y0, y1, N[name], tc); else fq(pa, pb, y0, y1, N[name], tc);
        if (/ap_sf[0d]|sf_[012]/.test(name) && f === 0 && (name !== 'ap_sf1')) spill(pa, pb, [0.62, 0.50, 0.36]);
      }
      const pc = garage ? c0 : topC || bc; facB.skin = pc === c1 && c1 !== c0 ? k1 : k0; if (o) {
        fq(qa, qb, b.h, b.h + 0.75, N.ap_blank, pc); if (!same(j, -1)) fq(pa, qa, yo, b.h + 0.75, N.ap_blank, bc); if (!same(j, 1)) fq(qb, pb, yo, b.h + 0.75, N.ap_blank, bc);
        const m = w.at(L * (j + 0.5) / nb, o / 2), e = w.at(L * (j + 0.5) / nb, o + 0.03); TRIM.as('paint').quad([pa[0], yo, pa[1]], [pb[0], yo, pb[1]], [qb[0], yo, qb[1]], [qa[0], yo, qa[1]], shade(bc, 0.8)); TRIM.as('pmetal').box(m[0], b.h + 0.83, m[1], bw, 0.05, o + 0.1, ry, copC); TRIM.box(e[0], b.h + 0.8, e[1], bw + 0.04, 0.12, 0.06, ry, copC);
      } else fq(pa, pb, b.h, b.h + 0.75, N.ap_blank, pc);
    }
    if (street && awC && L > 5) { for (let j = 0; j < nb; j++) if ((j % 2 === 0 || nb < 3) && !inOpening(b, i, L * (j + 0.5) / nb, bw / 2)) awning(lerp(a[0], c[0], (j + 0.5) / nb), lerp(a[1], c[1], (j + 0.5) / nb), nx, nz, Math.min(bw - 0.5, 3.4), gf - 1.15, awC); }
    else if (street && b.base === 'retail' && L > 6) for (const [s0, s1] of FRONTKIT.free(b, i, 0.6, L - 0.6)) canopy(w, s0, s1, gf - 0.82, 1.5, dark);     // over the shop fronts
    if (!garage && !base && lv > 1 && !blank && L > 4 && b.base !== undefined) TRIM.as(b.base === 'brick' || b.base === 'pier' ? 'stone' : 'pmetal').ring(P, up_([[0, -0.07], [0.07, -0.05], [0.07, 0.08], [0, 0.10]], gf), b.base === 'brick' || b.base === 'pier' ? TRIMC[2] : copC, q => q === i);      // where the base ends and the flats begin
    if (garage) for (let j = 0; j <= nb; j++) { const q = w.at(clamp(L * j / nb, 0.2, L - 0.2), 0.04); TRIM.as('conc').box(q[0], (base + b.h + 0.5) / 2, q[1], 0.42, b.h + 0.5 - base, 0.3, ry, shade(c0, 0.92)); }
  }
}
// A tower: bays of one kind from the lobby to the roof, and a plant floor under the roof of a tall one. What it is clad in (b.pat): 'curtain', all glass in a
// grid of metal, the glass taking the building's colour; 'ribbon', bands of window between bands of wall; 'punched', windows set in a wall; 'fins', piers
// with strips of dark glass between them; 'resi',
// flats: glass between the white edges of the floors, with balconies on two bays in three. b.c is [the glass, the wall]. A part that stands on a lower
// block (b.y0) starts at its roof and has no ground floor of its own.
function towerWalls(b, r) {
  const N = FAC.names, P = b.P, n = P.length, base = b.y0 || 0, home = b.style === 'rtower', pat = b.pat || (b.hs && b.hs.w && { r: 'ribbon', p: 'punched', c: 'curtain' }[b.hs.g] && !(home && b.hs.g === 'c') ? { r: 'ribbon', p: 'punched', c: 'curtain' }[b.hs.g] : home ? 'resi' : 'curtain'), pr = mulberry(Math.floor(hashStr(b.part || b.id) * 1e9));      // (the towers of one building are of one glass)
  const H = b.hs || {}, solid = H.w && H.w[0] !== 'glass' ? H.w : H.o && H.o[0] !== 'glass' ? H.o : null, panes = [H.w, H.o, H.l].find(q => q && q[0] === 'glass'), glass = b.c ? col(b.c[0]) : panes ? C(panes[1]) : col(PAL[b.style][Math.floor(pr() * PAL[b.style].length)]), wall = solid ? sober(solid[1]) : col(b.c && b.c[1] !== undefined ? b.c[1] : TWALL[Math.floor(pr() * TWALL.length)]), white = col(0xffffff), kw = solid ? SKO(solid) : WALL.no(hashStr((b.part || b.id) + 'clad') < 0.5 ? 'metal' : 'panel'), kl = H.l && H.l[0] !== 'glass' ? { k: SKO(H.l), c: sober(H.l[1]) } : null; facB.frame = 0;
  const lv = Math.max(1, b.lv), gf = Math.min(b.gf, b.h - base), up = lv > 1 ? (b.h - base - gf) / (lv - 1) : 0, plant = lv >= 12, bw0 = pat === 'punched' ? 3.5 : pat === 'resi' ? 3.4 : 3.1, litP = home ? 0.42 : 0.3;
  b.wallC = wall;
  for (let i = 0; i < n; i++) {
    const a = P[i], c = P[(i + 1) % n], L = Math.hypot(c[0] - a[0], c[1] - a[1]); if (L < 0.35) continue;
    const blank = L < 2.2, nb = blank ? 1 : Math.max(1, Math.round(L / bw0)), nx = (c[1] - a[1]) / L, nz = -(c[0] - a[0]) / L, street = !blank && !base && facesStreet((a[0] + c[0]) / 2, (a[1] + c[1]) / 2, nx, nz);
    for (let j = 0; j < nb; j++) {
      const pa = [lerp(a[0], c[0], j / nb), lerp(a[1], c[1], j / nb)], pb = [lerp(a[0], c[0], (j + 1) / nb), lerp(a[1], c[1], (j + 1) / nb)], balc = (i + j) % 3 !== 1;
      for (let f = 0; f < lv; f++) {
        const y0 = base + (f === 0 ? 0 : gf + up * (f - 1)), y1 = base + (f === 0 ? gf : gf + up * f); let name, tc = glass;
        if (f === 0 && !base) { tc = wall; name = blank ? 'panelBlank' : (b.base === 'retail' && street) ? (r() < 0.7 ? 'ap_sf0' : 'ap_sf1') : (street && j === Math.floor(nb / 2)) ? 'og_door' : 'og_glass'; }      /* the lobby, or shops */
        else if (plant && f === lv - 1) name = 'tw_x';
        else if (blank) { if (pat === 'curtain' || pat === 'resi') name = 'tw_x'; else { name = 'panelBlank'; tc = wall; } }
        else if (pat === 'ribbon') { name = 'of_r' + (r() < litP ? 1 + Math.floor(r() * 3) : 0); tc = wall; }
        else if (pat === 'punched') { name = 'ap_w' + (r() < litP ? (r() < 0.5 ? 1 : 3) : (r() < 0.5 ? 0 : 2)); tc = wall; }
        else if (pat === 'fins') { name = 'ap_s' + (r() < litP ? 1 : 0); tc = wall; }      /* piers of the wall colour, a strip of dark glass between each pair */
        else if (pat === 'resi') name = 'tw_v' + ((balc ? 2 : 0) + (r() < litP ? 1 : 0));
        else name = 'tw_g' + (r() < litP ? (r() < 0.6 ? 1 : 2) : 0);
        facB.skin = kw; if (f === 0 && !base) { const pc = pieceAt(b, i, L * (j + 0.5) / nb) || kl; if (pc) { tc = pc.c; facB.skin = pc.k; } }
        fq(pa, pb, y0, y1, N[name], tc); if (f === 0 && !base && street && /og_|ap_sf0/.test(name)) spill(pa, pb, [0.52, 0.44, 0.34]);
        if (name === 'og_door') doorway(name, pa, pb, b);
      }
      facB.skin = kw; fq(pa, pb, b.h, b.h + 1.1, N.panelBlank, wall);
    }
    // what stands out from the glass: fins from the lobby to the roof, blades over the windows, piers between the bays of the lobby
    if (blank) continue; const w = wallOf(P, i), y0 = base + (base ? 0 : gf), y1 = b.h - (plant ? up : 0), hf = hashStr((b.part || b.id) + 'fin'), fin = pat === 'fins' ? [0.24, 0.42] : pat === 'curtain' && hf < 0.45 ? [0.07, hf < 0.2 ? 0.34 : 0.18] : pat === 'punched' && hf < 0.4 ? [0.3, 0.16] : null, fc = pat === 'curtain' ? TRIMC[hf < 0.12 ? 0 : 3] : wall;
    if (fin) for (let j = 0; j <= nb; j++) { const q = w.at(clamp(L * j / nb, fin[0] / 2, L - fin[0] / 2), fin[1] / 2 - 0.02); TRIM.as(pat === 'curtain' ? 'pmetal' : 'paint').box(q[0], (y0 + y1) / 2, q[1], fin[0], y1 - y0, fin[1], w.ry, fc); }
    if (!base) for (let j = 0; j <= nb; j += 2) { if (inOpening(b, i, L * j / nb, 0.25)) continue; const q = w.at(clamp(L * j / nb, 0.25, L - 0.25), 0.1); TRIM.as('stone').rbox(q[0], gf / 2, q[1], 0.5, gf, 0.36, w.ry, shade(wall, 0.85), 0.03); }
  }
  if (pat === 'ribbon' || pat === 'curtain' && hashStr((b.part || b.id) + 'blade') < 0.35) for (let f = 1; f < lv - (plant ? 1 : 0); f++) TRIM.as('pmetal').ring(P, up_([[0, 0], [0.22, 0.02], [0.22, 0.07], [0, 0.09]], base + gf + up * f - (pat === 'ribbon' ? up * 0.18 : 0)), pat === 'ribbon' ? shade(wall, 0.9) : TRIMC[3]);
  if (!base) TRIM.as('pmetal').ring(P, up_([[0, -0.35], [0.26, -0.32], [0.26, 0.10], [0, 0.14]], gf), shade(wall, 0.75));
  crown(b, wall, glass);
}
// What was noted of an older building from the street: a band of metal or shingle round its top, a cornice, a deep flat eave, a gabled false front,
// a cupola, cloth awnings over its windows.
function dress(b, tint) {
  const P = b.P, n = P.length, gf = Math.min(b.gf, b.h), flat = b.roof !== 'gable';
  if (!flat && b.cb !== undefined && !MODERN[b.style]) TRIM.as('brick').ring(P, [[0.06, 0], [0.06, 0.92], [0, 0.98]], clay(b.cb));      /* a brick skirt under the siding */
  if (b.ff) { const w = wallOf(P, b.front), m = w.at(w.L / 2, 0.06), wt = col(0xf2f0ea), y = b.h + 0.6, e = (s, o, h) => { const q = w.at(w.L * s, o); return [q[0], h, q[1]]; };
    TRIM.as('wood', 0.7).box(m[0], y + 0.5, m[1], w.L, 1.0, 0.24, w.ry, tint); TRIM.as('paint').ring(P, up_([[0, 0], [0.12, 0.05], [0.24, 0.16], [0.24, 0.24], [-0.1, 0.26]], y + 0.98), wt, q => q === b.front);
    const k = w.L * 0.16; for (const o of [0.2, -0.04]) TRIM.tri(e(0.25, o, y + 1.24), e(0.75, o, y + 1.24), e(0.5, o, y + 1.24 + k), wt); TRIM.quad(e(0.25, 0.2, y + 1.24), e(0.5, 0.2, y + 1.24 + k), e(0.5, -0.04, y + 1.24 + k), e(0.25, -0.04, y + 1.24), wt); TRIM.quad(e(0.5, 0.2, y + 1.24 + k), e(0.75, 0.2, y + 1.24), e(0.75, -0.04, y + 1.24), e(0.5, -0.04, y + 1.24 + k), wt); }
  if (b.cup) { const [cx, cz, , sht, ang] = b.rect, y = b.h + sht * 0.3, a = ang * D2R, wt = col(0xeeebe2); TRIM.as('wood', 0.6).box(cx, y + 0.6, cz, 1.9, 1.7, 1.9, a, wt); TRIM.as('ribs').box(cx, y + 0.85, cz, 1.2, 0.8, 1.94, a, shade(wt, 0.6)); TRIM.box(cx, y + 0.85, cz, 1.94, 0.8, 1.2, a, shade(wt, 0.6)); TRIM.as('paint').rbox(cx, y + 1.5, cz, 2.35, 0.16, 2.35, a, wt); TRIM.as('seam').turn(cx, y + 1.58, cz, [[1.62, 0], [1.1, 0.35], [0.45, 0.95], [0.08, 1.35]], col(0x5c6f68), 4, a + Math.PI / 4); TRIM.as('steel').cyl(cx, y + 2.9, cz, 0.02, 0.9, TRIMC[1]); }
  if (b.aw !== undefined) { const c = col(b.aw); for (let i = 0; i < n; i++) { const a = P[i], q = P[(i + 1) % n], L = Math.hypot(q[0] - a[0], q[1] - a[1]); if (L < 3.4) continue; const nx = (q[1] - a[1]) / L, nz = -(q[0] - a[0]) / L;
      const front = b.style === 'mall' && b.fascia !== undefined ? angDiff((Math.atan2(nx, nz) / D2R + 360) % 360, b.fascia) <= 55 : facesStreet((a[0] + q[0]) / 2, (a[1] + q[1]) / 2, nx, nz); if (!front) continue;
      const nb = Math.max(1, Math.round(L / 4.2)); for (let j = 0; j < nb; j++) if (!inOpening(b, i, L * (j + 0.5) / nb, L / nb / 2)) awning(lerp(a[0], q[0], (j + 0.5) / nb), lerp(a[1], q[1], (j + 0.5) / nb), nx, nz, Math.min(L / nb - 0.6, 3.6), Math.min(gf, 4.2) - 1.0, c); } }
}
// A shopping centre: its shops look out one way, over the car park, under a band of coloured metal, with a gabled porch at the big store's doors.
function mallFront(b, tint) {
  const P = b.P, n = P.length, band = col((b.c && b.c[1]) || 0x2f6fb5), gf = b.h; let best = null;
  for (let i = 0; i < n; i++) {
    const a = P[i], c = P[(i + 1) % n], L = Math.hypot(c[0] - a[0], c[1] - a[1]); if (L < 4) continue; const nx = (c[1] - a[1]) / L, nz = -(c[0] - a[0]) / L, hd = (Math.atan2(nx, nz) / D2R + 360) % 360;
    if (angDiff(hd, b.fascia) > 55) continue; const ry = Math.atan2(nx, nz), mx = (a[0] + c[0]) / 2, mz = (a[1] + c[1]) / 2;
    TRIM.as('seam').box(mx + nx * 0.5, gf - 0.25, mz + nz * 0.5, L + 0.6, 1.5, 1.0, ry, band); TRIM.as('pmetal').rbox(mx + nx * 0.5, gf + 0.53, mz + nz * 0.5, L + 0.76, 0.12, 1.16, ry, TRIMC[0]); const w = wallOf(P, i); canopy(w, 0, L, 3.25, 2.9, col(0xe6e2d6), false);      // the band, and the walk under cover along the shop fronts
    for (let s0 = 3; s0 < L - 2; s0 += 7) { const o = inOpening(b, i, s0), s = o && Math.abs(s0 - o.s - o.room.front.door[0] - 0.5) < 1.1 ? s0 - 1.6 : s0, q = w.at(s, 2.7); TRIM.as('paint').rbox(q[0], 1.7, q[1], 0.34, 3.0, 0.34, ry, tint, 0.03); TRIM.as('stone').rbox(q[0], 0.4, q[1], 0.56, 0.8, 0.56, ry, TRIMC[2], 0.04); TRIM.as('paint').rbox(q[0], 3.1, q[1], 0.5, 0.16, 0.5, ry, tint); }
    if (!best || L > best.L) best = { L, mx, mz, nx, nz, ry, dx: (c[0] - a[0]) / L, dz: (c[1] - a[1]) / L };
  }
  if (best && b.area > 1400) {      // the porch: two piers and a gable of the same metal
    const { mx, mz, nx, nz, ry, dx, dz } = best, w = 13, top = gf + 2.4, ox = mx + nx * 3.0, oz = mz + nz * 3.0;
    for (const sd of [-1, 1]) { const x = ox + dx * sd * (w / 2 - 0.6), z = oz + dz * sd * (w / 2 - 0.6); TRIM.as('paint').rbox(x, gf / 2, z, 1.1, gf, 1.1, ry, tint, 0.04); TRIM.as('stone').rbox(x, 0.6, z, 1.36, 1.2, 1.36, ry, TRIMC[2], 0.05); }
    TRIM.as('pmetal').rbox(mx + nx * 1.5, gf + 0.2, mz + nz * 1.5, w, 0.5, 3.6, ry, band, 0.04); TRIM.as('seam');
    const e0 = [ox - dx * w / 2, gf + 0.45, oz - dz * w / 2], e1 = [ox + dx * w / 2, gf + 0.45, oz + dz * w / 2], ap = [ox, top, oz], k0 = [e0[0] - nx * 3.4, e0[1], e0[2] - nz * 3.4], k1 = [e1[0] - nx * 3.4, e1[1], e1[2] - nz * 3.4], kp = [ap[0] - nx * 3.4, ap[1], ap[2] - nz * 3.4];
    TRIM.tri(e0, e1, ap, band); TRIM.quad(e0, ap, kp, k0, band); TRIM.quad(ap, e1, k1, kp, band);
  }
}
// A tower of which the map has only the lowest floors: it rises from them, set back from the streets, as wide as such towers are. Only to be looked at: nobody gets up there
function rise(b) {
  const H = b.hs, [cx, cz, lng, sht, ang] = b.rect, u = fwd(ang), v = rightOf(ang); let Q = null, a = Math.min(lng - 9, 44), c = Math.min(sht - 9, 29);
  for (; a > 15 && c > 13 && !Q; a *= 0.93, c *= 0.93) { const q = [[-1, -1], [-1, 1], [1, 1], [1, -1]].map(s => [cx + u[0] * a / 2 * s[0] + v[0] * c / 2 * s[1], cz + u[1] * a / 2 * s[0] + v[1] * c / 2 * s[1]]); if (q.every(p => inPoly(p[0], p[1], b.P))) Q = q; } if (!Q) return;
  let ar = 0; for (let i = 0; i < 4; i++) { const p = Q[i], q = Q[(i + 1) % 4]; ar += p[0] * q[1] - q[0] * p[1]; } if (ar > 0) Q.reverse(); const X = Q.map(q => q[0]), Z = Q.map(q => q[1]), home = H.b > 0 || H.g !== 'c' && H.g !== 'r';
  const t = { id: b.id, part: b.id + 'rise', P: Q, pts: Q.flat(), h: H.h, y0: b.h + 0.01, lv: Math.max(4, Math.round((H.h - b.h) / (home ? 3.1 : 3.9))), gf: 3.4, style: home ? 'rtower' : 'tower', rect: [cx, cz, a, c, ang], area: a * c, front: 0, hs: Object.assign({}, H, { l: null }), x0: Math.min(...X), x1: Math.max(...X), z0: Math.min(...Z), z1: Math.max(...Z) };
  towerWalls(t, mulberry(Math.floor(hashStr(t.part) * 1e9))); roofPolys.push([t.pts]); roofYs.push(t.h + 0.02);
}
for (const b of BLD) {
  if (long()) yield;
  if (b.shell) { b.tint = col(0x9a9a98); b.area = polyArea(b.P); continue; }      // a building that is all parts: its outline is only where things stand, the parts are what is seen
  const N = FAC.names, P = b.P, n = P.length, st = STYLE[b.style], r = mulberry(Math.floor(hashStr(b.id) * 1e9)), pal = PAL[b.style];
  const H = b.hs || {}, tone = b.style === 'brick' ? clay : col, tint0 = b.c ? tone(b.c[0]) : tone(pal[Math.floor(r() * pal.length)]), tint = H.w && H.w[0] !== 'glass' ? sober(H.w[1]) : tint0, white = col(0xffffff), mall = b.style === 'mall' && b.fascia !== undefined;
  const base = b.y0 || 0, gf = Math.min(b.gf, b.h - base), lv = Math.max(1, b.lv), up = lv > 1 ? (b.h - base - gf) / (lv - 1) : 0, flat = b.roof !== 'gable';
  b.tint = tint; b.area = polyArea(P); CUTS = b.open || null; HERE = P; facB.skin = 0; facB.frame = 0;
  const gSet = { store: ['sf_0', 'sf_0', 'sf_2', 'sf_3'], brick: ['sf_0', 'sf_2', 'sf_0', 'sf_3'], mixed: ['sf_0', 'sf_2', 'sf_0', 'cg_win'], condo: ['cg_win', 'cg_win', 'cg_vent', 'st_w3'], office: ['og_glass'], concrete: ['concBlank', 'concBlank', 'co_louver'], house: ['hs_win', 'sd_w0', 'sd_w3', 'sidingBlank'], stucco: ['st_w0', 'st_w3', 'cg_win', 'plain'], hall: ['hall_win'], apt_old: ['cg_win', 'st_w0', 'cg_vent', 'st_w3'], mall: ['sf_0', 'sf_0', 'sf_3', 'sf_2'], wood: ['sf_0', 'sf_3', 'sd_w0', 'sf_0'] }[b.style];
  const gDoor = { store: 'sf_1', brick: 'sf_1', mixed: 'sf_1', condo: 'cg_lobby', office: 'og_door', concrete: 'co_door', house: 'hs_door', stucco: 'cg_lobby', hall: 'hall_door', apt_old: 'cg_lobby', mall: 'sf_1', wood: 'sf_1' }[b.style];
  const uSet = { store: ['st_w0', 'st_w1', 'st_w2', 'st_w3'], brick: ['br_w0', 'br_w1', 'br_w2', 'br_w3'], mixed: ['bal_0', 'bal_1', 'bal_2', 'bal_3', 'st_w0', 'st_w1', 'st_w2'], condo: ['bal_0', 'bal_1', 'bal_2', 'bal_3', 'st_w1', 'st_w3'], office: ['of_r0', 'of_r1', 'of_r2', 'of_r3', 'of_r0'], concrete: ['concBlank', 'concBlank', 'concBlank', 'co_louver'], house: ['sd_w0', 'sd_w1', 'sd_w2', 'sd_w3'], stucco: ['st_w0', 'st_w1', 'st_w2', 'st_w3'], hall: ['hall_win'], apt_old: ['bal_0', 'bal_1', 'bal_2', 'bal_3', 'st_w1', 'st_w3'], mall: ['st_w0', 'plain'], wood: ['sd_w0', 'sd_w1', 'sd_w2', 'sd_w3'] }[b.style];
  // (known from a photograph: which windows go with the wall they are in, what the street floor is)
  const woody = H.w && /boards|battens|shingle|cedar/.test(H.w[0]), bricky = H.w && /brick|painted|long|block/.test(H.w[0]), glassy = H.g === 'c' || H.w && H.w[0] === 'glass'; if (H.w && uSet) {
    const U = glassy ? ['tw_g0', 'tw_g0', 'tw_g1', 'tw_g2'] : H.g === 'r' ? ['of_r0', 'of_r1', 'of_r2', 'of_r3', 'of_r0'] : woody ? H.n === 'w' || !H.n ? ['sd_w0', 'sd_w1', 'sd_w2', 'sd_w3'] : ['st_w0', 'st_w1', 'st_w2', 'st_w3'] : bricky ? ['br_w0', 'br_w1', 'br_w2', 'br_w3'] : ['st_w0', 'st_w1', 'st_w2', 'st_w3'], bal = H.b > 1 || H.b === 1 && r() < 0.5; if (b.style !== 'hall' && b.style !== 'concrete') { uSet.length = 0; uSet.push(...U); if (bal && !glassy && H.g !== 'r') uSet.push('bal_0', 'bal_1', 'bal_3'); }
    const G = H.e === 's' ? glassy ? ['og_glass', 'sf_0', 'og_glass'] : ['sf_0', 'sf_0', 'sf_2', 'sf_3'] : H.e === 'c' ? [st[0], st[0], st[0], U[0]] : H.e === 'p' ? [st[0], 'cg_vent', 'co_louver', st[0]] : H.e === 'w' && b.style !== 'hall' ? glassy ? ['og_glass'] : [U[0], U[3], U[0], U[1]] : null; if (G) { gSet.length = 0; gSet.push(...G); }
  }
  const low = H.l && H.l[0] !== 'glass' ? { k: SKO(H.l), c: sober(H.l[1]) } : null, oth = H.o && H.o[0] !== 'glass' ? { k: SKO(H.o), c: sober(H.o[1]), at: H.o[2] } : null, foot = H.f && !b.y0 && !loud(H.f[1]) ? { k: 'w_' + H.f[0], c: sober(H.f[1]), h: H.f[2] } : null, W0 = { k: H.w && H.w[0] !== 'glass' ? SKO(H.w) : 0, c: glassy ? tint0 : tint }; facB.frame = FRC[H.n] || 0;
  P.over = null; if (flat) for (let i = 0; i < n; i++) { const R = pieces(b, i).filter(q => (q.dh > 0 || q.jut > 0) && q.s1 - q.s0 > 0.4); if (R.length) (P.over || (P.over = {}))[i] = R.map(q => [q.s0, q.s1, 0, b.h + 0.02]); }
  const st_ = P.map((a, i) => { const c = P[(i + 1) % n], L = Math.hypot(c[0] - a[0], c[1] - a[1]); return L >= 2.3 && !(TOWER[b.style] || MODERN[b.style]) && (mall ? angDiff((Math.atan2((c[1] - a[1]) / L, -(c[0] - a[0]) / L) / D2R + 360) % 360, b.fascia) <= 55 : facesStreet((a[0] + c[0]) / 2, (a[1] + c[1]) / 2, (c[1] - a[1]) / L, -(c[0] - a[0]) / L)); });      /* which of its walls have a street in front of them */
  const backSet = { wood: ['sidingBlank', 'sidingBlank', 'sd_w3'], mall: ['plain', 'plain', 'plain', 'co_door'], store: ['plain', 'plain', 'st_w3', 'co_door'], brick: ['brickBlank', 'brickBlank', 'br_w3'], mixed: ['plain', 'cg_vent', 'st_w3'], office: ['og_glass', 'panelBlank'] }[b.style];
  if (TOWER[b.style]) towerWalls(b, r);
  else if (MODERN[b.style]) modernWalls(b, r);
  else for (let i = 0; i < n; i++) {
    const a = P[i], c = P[(i + 1) % n], L = Math.hypot(c[0] - a[0], c[1] - a[1]); if (L < 0.35) continue;
    const blank = L < 2.3, nb = blank ? 1 : Math.max(1, Math.round(L / st[1])), nx = (c[1] - a[1]) / L, nz = -(c[0] - a[0]) / L;
    const shopSide = mall && angDiff((Math.atan2(nx, nz) / D2R + 360) % 360, b.fascia) <= 55;      /* a shopping centre's shops look over its car park, whichever way the street is */
    const street = !blank && (mall ? shopSide : facesStreet((a[0] + c[0]) / 2, (a[1] + c[1]) / 2, nx, nz)), isFront = mall ? false : i === b.front;
    const fronts = (b.open || []).some(o => o.i === i), way = wallOf(P, i), parts = blank ? [] : pieces(b, i), B = [], lay = (s0, s1, k = Math.max(1, Math.round((s1 - s0) / st[1]))) => { if (s1 - s0 > 0.05) for (let j = 0; j < k; j++) B.push([lerp(s0, s1, j / k), lerp(s0, s1, (j + 1) / k)]); };      // B: the bays, from where to where along the wall (m). Each shop's piece of it is laid out by itself
    { let e = 0; for (const q of parts) { lay(e, q.s0); lay(Math.max(e, q.s0), q.s1); e = Math.max(e, q.s1); } lay(e, L, parts.length ? undefined : nb); } const group = Math.max(1, Math.round(nb / 5)); HAS = parts.length > 0;
    for (let j = 0; j < B.length; j++) {
      const [b0, b1] = B[j], bm = (b0 + b1) / 2, bw = b1 - b0, pa = way.at(b0), pb = way.at(b1), pc = pieceAt(b, i, bm), odd = oth && (oth.at === 'b' ? street && !blank && Math.floor(j / group) % 2 === 1 : oth.at === 'c' ? isFrontish(b, i) && (j === 0 || j === B.length - 1) || blank : false); OUT = pc && pc.jut ? { d: pc.jut, y: pc.yj, nx, nz } : null;
      const of = f => pc ? f && pc.over ? { k: pc.over[0], c: pc.over[1] } : pc : f === 0 && low && !base ? low : odd || oth && (oth.at === 't' && f >= lv - (lv > 1 ? 1 : 0) || oth.at === 'h' && f % 2 === 1 && lv > 2) ? oth : W0;
      for (let f = 0; f < lv; f++) {
        const y0 = base + (f === 0 ? 0 : gf + up * (f - 1)), y1 = base + (f === 0 ? gf : gf + up * f), Q = of(f), tint = Q.c; let name; facB.skin = Q.k;
        if (blank || bw < 1.7) name = st[0];
        else if (f === 0 && !base) name = (isFront && j === Math.floor(B.length / 2)) ? gDoor : (!street && backSet) ? backSet[Math.floor(r() * backSet.length)] : gSet[Math.floor(r() * gSet.length)];
        else name = (!street && r() < 0.35) ? st[0] : uSet[Math.floor(r() * uSet.length)];
        if (fronts && f === 0 && !base && /^sf_/.test(name)) name = st[0];      // (what is left between two fronts is wall)
        fq(pa, pb, y0, y1, N[name], tint); if (f === 0 && !base) { if (/sf_[012]|cg_lobby|og_/.test(name)) spill(pa, pb, name === 'cg_lobby' ? [0.42, 0.34, 0.24] : [0.62, 0.50, 0.36]); if (/hs_door|hall_door|cg_lobby|og_door/.test(name)) doorway(name, pa, pb, b);
          // a band along the ground: stone, brick, or bare concrete where the footing shows. It stands out a little, so it is a thing of its own
          if (foot && !/sf_1|door|lobby|glass|sfd/.test(name) && !inOpening(b, i, bm, bw / 2)) { const m = way.at(bm, 0.02); TRIM.as(foot.k).box(m[0], foot.h / 2, m[1], bw + 0.004, foot.h, 0.09, way.ry, foot.c); TRIM.as('conc').box(m[0], foot.h + 0.012, m[1], bw + 0.004, 0.035, 0.115, way.ry, shade(foot.c, 1.12)); } }
      }
      { const Q = of(lv === 1 ? 1 : lv - 1), y0 = lv === 1 ? base + gf : b.h; facB.skin = Q.k; if (lv === 1 && (b.c || H.w || pc) && b.h > base + gf + 0.3) fq(pa, pb, base + gf, b.h, N[st[0]], Q.c);      /* a tall single storey: plain wall above the shop fronts */
        if (flat) fq(pa, pb, b.h, b.h + 0.5, N[st[0]], Q.c); facB.skin = W0.k; }
    }
    OUT = null; HAS = false; if (flat) parts.forEach((q, k) => {      // the front of a shop that goes up past its neighbors' or stands out from them: what is seen of it from the side, a strip of metal where it begins over the shop window, a sheet of metal over its top
      const d = q.jut || 0; if (!(q.dh > 0 || d > 0) || q.s1 - q.s0 < 0.4) return; const t = lv > 1 && q.over ? { k: q.over[0], c: q.over[1] } : q, y = b.h + 0.5, top = y + q.dh, m = (q.s0 + q.s1) / 2, wd = q.s1 - q.s0, near = (o, s) => o && Math.abs(s - (o.s0 < q.s0 ? o.s1 : o.s0)) < 0.1 ? o.jut || 0 : 0, dl = near(parts[k - 1], q.s0), dr = near(parts[k + 1], q.s1); facB.skin = t.k;
      if (q.dh > 0) { facB.quad(way.at(q.s0, d), way.at(q.s1, d), y, top, N[st[0]], t.c); const p = way.at(m, (d - 0.30) / 2); TRIM.as('w_' + (WALL.L[t.k] || 'stucco')).box(p[0], y - 0.2 + q.dh / 2, p[1], wd - 0.02, q.dh + 0.4, d + 0.26, way.ry, t.c); }
      if (d > dl) facB.quad(way.at(q.s0, dl), way.at(q.s0, d), q.yj, y, N[st[0]], t.c); if (d > dr) facB.quad(way.at(q.s1, d), way.at(q.s1, dr), q.yj, y, N[st[0]], t.c); facB.skin = W0.k;
      if (d > 0) { const u = way.at(m, d / 2 + 0.006); TRIM.as('pmetal').box(u[0], q.yj - 0.004, u[1], wd, 0.022, d + 0.012, way.ry, TRIMC[1]); }
      const e = way.at(m, (d - 0.26) / 2), h = hashStr(q.p.name + 'cap'); TRIM.as('pmetal', h < 0.45 ? 0.3 : 0.45).box(e[0], top + 0.04, e[1], wd + (d > dl ? 0.03 : 0) + (d > dr ? 0.03 : 0), 0.10, d + 0.34, way.ry, h < 0.45 ? col(0xb2b7b8) : t.c.g > 0.3 ? shade(t.c, 0.7) : TRIMC[1]); });
  }
  facB.skin = 0; facB.frame = 0; CUTS = OUT = null; for (const o of b.open || []) { if (o.twin) { o.flat = null; continue; }      // (a copied house brings all that itself: 87_twin.js)
    const p = q => [o.a[0] + o.dx * q, o.a[1] + o.dz * q], k = facB.n, r = (WINDOWS.rooms || {})[o.kind], t = o.mute ? [o.dim, o.dim, o.dim] : PLACES.tint(o), sp = [0.62, 0.50, 0.36].map(v => o.mute ? v * Math.min(1, o.dim) : v), nm = !o.mute ? 'in_' + PLACES.FRONTS.indexOf(o.room.front) : r ? 'in_' + (o.hw > 2.5 ? 2 : 1) : o.pic, g = o.bars ? o.setBack || 0 : 0, q = s => { const a = p(s); return [a[0] - o.dz * g, a[1] + o.dx * g]; }; facB.quad(q(o.s + o.lo), q(o.s + o.hi), o.up - 0.02, o.top, N[o.bars ? nm : o.kindN], o.bars ? { r: t[0] / 2.5, g: t[1] / 2.5, b: t[2] / 2.5 } : C(o.frame.c), 0, r ? r.row + (o.mute ? 64 : 0) : 63); o.flat = null; facB.told.set(k, (m, i) => { o.flat = [m, i]; }); for (const [u0, u1] of o.wings || []) { facB.quad(q(o.s + u0), q(o.s + u1), o.up - 0.02, o.top, N[/^nl/.test(nm) ? nm : nm + (u0 < 0 ? '_l' : '_r')], { r: t[0] / 2.5, g: t[1] / 2.5, b: t[2] / 2.5 }, 0, r ? r.row + 64 : 63); LMAP.spill(p(o.s + u0), p(o.s + u1), sp); } LMAP.spill(p(o.s - o.hw), p(o.s + o.hw), sp); for (const q of [-2, 0, 2]) DOORS.push(p(o.s + q)); }      // (64: a side window never opens, one walks right up to its picture)
  for (const o of b.open || []) if (o.look && !o.look.wall.c) { const q = pieceAt(b, o.i, o.s); if (q) o.look.wall = { k: { long: 'longbrick', conc: 'concrete' }[WALL.L[q.k]] || WALL.L[q.k], c: q.c }; else if (H.w && H.w[0] !== 'glass') o.look.wall.k = { long: 'longbrick', conc: 'concrete' }[H.w[0]] || H.w[0]; }      // (piers and what is under a window are of the wall they stand in: 38_frontkit.js)
  if (TOWER[b.style]) b.tint = b.wallC;      /* (what is built on its roof is of its wall, not its glass) */
  if (mall) mallFront(b, tint);
  b.win = P.win; if (flat && !TOWER[b.style] && !MODERN[b.style]) trims(b, tint, st_); if (!TOWER[b.style]) fittings(b, MODERN[b.style] ? b.st : st_, tint);
  if (!TOWER[b.style] && !MODERN[b.style] && (b.mans !== undefined || b.corn !== undefined || b.eave !== undefined || b.ff || b.cup || b.aw !== undefined || b.cb !== undefined)) dress(b, tint);
  if (flat) {
    if (b.roofc && ROOFC[b.roofc]) { const q = roofBy[b.roofc] || (roofBy[b.roofc] = { p: [], y: [] }); q.p.push([b.pts]); q.y.push(b.h + 0.02); }
    else { roofPolys.push([b.pts]); roofYs.push(b.h + 0.02); }
    if (!TOWER[b.style] || b.crown === 'none' || b.area <= 350) rooftop(b, r, TOWER[b.style] ? b.wallC : tint, lv);
  } else { if (H.w) facB.skin = oth && oth.at === 'g' ? oth.k : W0.k; gableRoof(b, r, oth && oth.at === 'g' ? oth.c : tint, b.roofc && GABC[b.roofc] ? (gableBy[b.roofc] || (gableBy[b.roofc] = new QB())) : gableQB); facB.skin = 0; }
  if (H.h && tall(H, b) && !b.part && !b.y0 && !TOWER[b.style]) rise(b);
  if (b.style === 'hall') {
    // Heritage Hall: white portico on the front (approximate form)
    const a = P[b.front], c = P[(b.front + 1) % n], L = Math.hypot(c[0] - a[0], c[1] - a[1]), dx = (c[0] - a[0]) / L, dz = (c[1] - a[1]) / L, nx = dz, nz = -dx, mx = (a[0] + c[0]) / 2, mz = (a[1] + c[1]) / 2, w = Math.min(L * 0.7, 9), hh = b.h - 0.2, wc = col(0xf4f2ec);
    TRIM.as('paint'); for (let k = 0; k < 4; k++) { const t = (k / 3 - 0.5) * w, H = hh - 0.3; TRIM.turn(mx + dx * t + nx * 2.0, 0.3, mz + dz * t + nz * 2.0, [[0.36, 0], [0.36, 0.12], [0.30, 0.16], [0.33, 0.24], [0.26, 0.30], [0.255, H * 0.4], [0.215, H - 0.42], [0.25, H - 0.38], [0.215, H - 0.32], [0.30, H - 0.14], [0.34, H - 0.13], [0.34, H]], wc, 18); }
    const hd = Math.atan2(dx, dz); TRIM.rbox(mx + nx * 1.1, hh + 0.2, mz + nz * 1.1, 2.6, 0.4, w + 0.8, hd, wc, 0.03); TRIM.rbox(mx + nx * 1.15, hh + 0.42, mz + nz * 1.15, 2.8, 0.1, w + 1.0, hd, wc, 0.03); TRIM.as('conc'); for (const [k, q] of [[3.0, 0.15], [2.65, 0.3]]) TRIM.rbox(mx + nx * k / 2, q / 2, mz + nz * k / 2, k, q, w + 1.2 + (k - 2.6), hd, col(0xbdb9b0), 0.025);
    const e0 = [mx - dx * (w / 2 + 0.4) + nx * 2.4, hh + 0.4, mz - dz * (w / 2 + 0.4) + nz * 2.4], e1 = [mx + dx * (w / 2 + 0.4) + nx * 2.4, hh + 0.4, mz + dz * (w / 2 + 0.4) + nz * 2.4], ap = [mx + nx * 2.4, hh + 2.0, mz + nz * 2.4];
    TRIM.as('paint').tri(e0, e1, ap, wc); const b0 = [e0[0] - nx * 2.4, e0[1], e0[2] - nz * 2.4], b1 = [e1[0] - nx * 2.4, e1[1], e1[2] - nz * 2.4], bp = [ap[0] - nx * 2.4, ap[1], ap[2] - nz * 2.4];
    TRIM.as('seam').quad(e0, ap, bp, b0, col(0x5a5f63)); TRIM.quad(ap, e1, b1, bp, col(0x5a5f63)); TRIM.as('paint'); for (const [q, t] of [[e0, ap], [ap, e1]]) TRIM.pipe([q, t], 0.07, wc, 6);
  }
}
yield;
{
  for (const m of facB.mesh(world)) SQ.part(m); yield;
  const rm = new THREE.Mesh(flatGeom(roofPolys, roofYs, 1 / 5), surfMat('roof', { color: 0xa6a6a4, far: 0.9, wet: 0.5, side: DS })); rm.castShadow = true; rm.receiveShadow = true; world.add(rm);
  gableQB.mesh(surfMat('shingle', { color: 0x9c9a98, up: false, turn: false, far: 0.5, side: DS }), { cast: true });
  for (const k in roofBy) { const [hex, tex] = ROOFC[k], q = roofBy[k], m2 = new THREE.Mesh(flatGeom(q.p, q.y, 1 / 5), tex ? surfMat('roof', { color: hex, far: 0.9, wet: 0.5, side: DS }) : std({ color: hex, roughness: 0.88, side: DS })); m2.castShadow = true; m2.receiveShadow = true; world.add(m2); }
  for (const k in gableBy) gableBy[k].mesh(surfMat('shingle', { color: GABC[k], up: false, turn: false, far: 0.5, side: DS }), { cast: true });
}

yield;
// ----------------------------------------------------------------------------- shop signs, awnings, names, numbers
{
  const byId = {}; for (const b of BLD) byId[b.id] = b;
  const AW = [0x1f3a5f, 0x7b1e1e, 0x1f4d3a, 0x222222, 0xc9b38a, 0x0f5c5c, 0x8c4a1e, 0x4a2a55];
  // a cash machine in the wall of a bank (what else stands on the sidewalk before a place: 49_sidewalk.js)
  const machine = p => { const n = fwd(p.h), rv = [n[1], -n[0]], ry = p.h * D2R, x = p.x + rv[0] * 1.9 + n[0] * 0.12, z = p.z + rv[1] * 1.9 + n[1] * 0.12, c = col(0x3a3d41); TRIM.as('pmetal').rbox(x, CURB + 1.2, z, 0.8, 1.5, 0.24, ry, c, 0.03); TRIM.rbox(x + n[0] * 0.13, CURB + 1.08, z + n[1] * 0.13, 0.6, 0.06, 0.2, ry, col(0x8d9296)); TRIM.as('gloss').box(x + n[0] * 0.122, CURB + 1.5, z + n[1] * 0.122, 0.5, 0.38, 0.01, ry, col(0x101214)); GLOW.box(x + n[0] * 0.13, CURB + 1.5, z + n[1] * 0.13, 0.42, 0.3, 0.02, ry, col(0x9fd0ff)); };
  const lum = c => c.r * 0.2126 + c.g * 0.7152 + c.b * 0.0722, paler = (b, o) => { const w = o && PLACES.wallOf(o); return lum(w ? col(w.c) : b.wallC || b.tint || col(0x9a9a98)); };
  for (const p of D.pois) {
    if (long()) yield; const b = byId[p.b]; if (!b) continue; const gf = Math.min(b.gf, b.h), up = b.lv > 1 ? (b.h - gf) / (b.lv - 1) : 3.1, o = OPENINGS.find(q => q.poi === p) || p.set, q = SIGNS.of(TOWN_ID, p, paler(b, o));
    if (o && o.twin) continue; if (!p.lv && !o && [...OPENINGS, ...NAMELESS].some(q => Math.hypot(q.x - p.x, q.z - p.z) < q.hw - 0.2 && angDiff(q.h, p.h) < 40)) continue;      // (a name that would hang over the front of another place)
    if (p.lv >= 1) { if (q) { q.h = Math.min(q.h || 0.36, 0.3); delete q.w; if (q.make === 'blade' || q.make === 'hung' || q.make === 'glass' || q.make === 'valance' || q.make === 'awning') q.make = q.board ? 'board' : 'letters'; if (q.lit === 'lamps') q.lit = 'face'; hangSign(p.x, p.z, p.h, q, { b, y: Math.min(b.h - 0.4, gf + (p.lv - 1) * up + 0.42), most: 3.2, high: 0.6, out: b.wallC ? 0.12 : 0, lo: gf + (p.lv - 1) * up + 0.02, hi: b.h + 0.4 }); } continue; }
    if (TOWN_ID !== 'kirkland' && p.k === 'bank') machine(p);
    if (o && p.am && o.look && o.look.pier && o.look.pier[1] > 0.40 && o.kind !== 'grill' && o.kind !== 'scoop' && hashStr(p.name + 'case') < 0.75) { const e = o.span[1] - o.look.pier[1] / 2; SGN.list.push({ kind: 'case', x: o.x + o.dx * e, z: o.z + o.dz * e, h: o.h, y: o.up + 1.52, p, out: 0.035, near: 15 }); }      // the card in a case with a light in it, on the pier beside the door, where that is wide enough
    const hs = hashStr(p.name), F = o && o.like && o.like.front || {}, kit = o && o.span, mid = kit ? (o.span[0] + o.span[1]) / 2 : 0, X = o ? o.x + o.dx * mid : p.x, Z = o ? o.z + o.dz * mid : p.z, H = o ? o.h : p.h, wide = kit ? o.span[1] - o.span[0] : o ? o.hw * 2 + 0.2 : 4.2;      // (over its own front, where it has one. kit: with what 38_frontkit.js has noted about it)
    const awn = kit ? null : F.awning ? { c: col(PLACES.hex(F.awning.color || 0x222222)), w: (o.hw + 0.12) * 2, y: Math.max(gf - 1.0, o.up + 2.95), s: F.awning.stripe ? col(PLACES.hex(F.awning.stripe)) : null } : F.awning === false || q && q.known === 1 || !(b.aw === undefined && (b.style === 'store' || b.style === 'brick' || b.style === 'mixed') && hs < 0.58 && gf >= 3.8) ? null : { c: col(AW[Math.floor(hs * 97) % AW.length]), y: gf - 1.0, chance: 1 };
    if (!q) continue; const lo = kit ? o.up + o.high + 0.02 : Math.max(o ? o.top + 0.04 : gf - 0.95, awn ? awn.y + 0.03 : 0), hi = b.lv > 1 ? gf + 0.62 : b.h + 0.25, A = kit ? o.awn : null, at = { b, front: o, y: gf - 0.52, lo, hi: Math.max(hi, lo + 0.5), most: Math.max(3.2, wide), out: q.board && q.make !== 'letters' ? b.wallC ? 0.14 : 0 : b.band || (b.wallC ? 0.1 : 0) }, jut = o && typeof pieceAt !== 'undefined' && (pieceAt(o.b, o.i, o.s) || {}).jut || 0;      // (o.b: the part of the building its front stands in; jut: how far its own piece of the wall stands out)
    if (b.lv > 1 && !b.wallC) {      // the string course over the shops (26_trim.js) stands out a hand's breadth: the name goes under it where there is room; else a board hangs before it, and single letters stand above it
      const single = q.make === 'letters' || q.make === 'neon' && !q.board, need = (q.h || 0.36) * ((single ? 1.15 : 1.9) + (q.sub ? 0.6 : 0)); if (gf - 0.09 - lo >= Math.max(0.34, need * 0.8)) at.hi = gf - 0.09; else if (single) { at.lo = gf + 0.2; at.hi = Math.max(at.hi, gf + 0.95); } else at.out = Math.max(at.out, 0.16);
    } at.out += jut;
    if (A) {      // on the cloth, on the edge of a canopy or under it
      const cx = (A.x0 + A.x1) / 2, shift = v => { at.x = o.x + o.dx * v; at.z = o.z + o.dz * v; }, lip = () => { shift(cx); at.awn = { y: o.up + A.y - A.drop / 2, out: A.out, high: A.drop * (A.kind === 'cloth' ? 0.86 : 0.8), most: A.x1 - A.x0 - 0.4 }; }, tight = at.hi - lo < Math.min(0.62, (q.h || 0.36) * 1.5);
      if (q.make === 'awning' && A.hood) { shift(A.hood.x); at.awn = { y: o.up + A.hood.y + A.hood.h * 0.45, out: A.hood.z - 0.24, high: A.hood.h * 0.5, most: A.hood.r * 1.6 }; }
      else if (q.make === 'awning' && A.slope * A.out > 0.38) { const len = Math.hypot(A.out, A.slope * A.out), k = 0.46; shift(cx); at.awn = { y: o.up + A.y + A.slope * A.out * k, out: A.out * (1 - k), high: Math.min(0.62, len * 0.62), most: A.x1 - A.x0 - 0.5, tilt: Math.PI / 2 - Math.atan(A.slope) }; }
      else if (q.make === 'awning' || q.make === 'valance') { if (A.kind === 'glass') q.make = q.board ? 'board' : 'letters'; else lip(); }
      else if (q.make === 'hung') at.under = { y: o.up + A.y - A.drop, out: A.out - 0.05 };
      else if (q.make === 'letters' && (A.kind === 'steel' || A.kind === 'flat') && (tight || q.known === 1 || hs < 0.6)) { shift(cx); at.stand = { y: o.up + A.y, out: A.out - 0.06, most: A.x1 - A.x0 - 0.3 }; }
      else if (q.make === 'round' && A.hood) { shift(A.hood.x); Object.assign(at, { y: o.up + A.hood.y + A.hood.h * 0.56, base: A.hood.z - 0.24, high: A.hood.h * 1.05, lo: 0, hi: 99, still: 1, out: 0 }); }
      else if ((tight || q.make === 'round') && (A.kind === 'steel' || A.kind === 'flat') && q.make !== 'glass' && q.make !== 'blade' && q.make !== 'letters') { shift(cx); Object.assign(at, { base: A.out - 0.16, foot: o.up + A.y + 0.01, high: 0.95, lo: 0, hi: 99, still: 1, out: 0, most: A.x1 - A.x0 - 0.4 }); }      // (a board that stands on the edge of a canopy)
      else if (tight && A.kind !== 'glass' && q.make !== 'glass' && q.make !== 'blade') { q.make = 'valance'; lip(); }
    } else if (awn) at.awn = { y: awn.y - 0.555, out: 1.2, high: 0.17, most: (awn.w || 3) - 0.5 };
    if (kit && o.face && (q.make === 'letters' || q.make === 'board' || q.make === 'neon' || q.make === 'box')) {      // the long board of a shop front: the name stands on it, on a board of its own only where that is a smaller one
      const h = o.face.y1 - o.face.y0, small = q.board && (q.known === 1 && q.w && q.w < wide * 0.7 || q.make === 'box'); if (!small && q.make !== 'neon') { const fc = o.look && o.look.c ? lum(o.look.c) : 0.3; if (SIGNS.apart(SIGNS.lum(q.color), fc) < 2.2) q.color = q.board && SIGNS.apart(SIGNS.lum(q.board), fc) >= 2.2 ? q.board : fc > 0.24 ? '#26262a' : '#f6f2e8'; q.make = 'letters'; q.board = null; if (q.lit === 'box') q.lit = 'face'; } q.h = Math.min(q.h || 0.36, h * 0.62); delete q.w; Object.assign(at, { y: o.up + (o.face.y0 + o.face.y1) / 2, lo: o.up + o.face.y0, hi: o.up + o.face.y1 + 0.1, high: h, out: o.face.out, most: wide - 0.7, lamps: o.up + o.high + 0.02, still: 1 }); delete at.awn; delete at.stand;
    }
    if (q.make === 'glass' && o) { const L = kit && o.bars && o.bars.panes.filter(v => v[3] - v[1] > 0.7 && v[1] < 1.7 && v[3] > 1.8).sort((u, v) => (v[2] - v[0]) - (u[2] - u[0]))[0]; if (L) { at.x = o.x; at.z = o.z; at.pane = [(L[0] + L[2]) / 2, o.up + clamp(1.75, L[1] + 0.4, L[3] - 0.4), L[2] - L[0] - 0.12, o.bars.z - 0.24 + 0.004, Math.min(0.95, L[3] - L[1] - 0.3)]; } else if (!kit) at.pane = [-(o.hw - 0.5) * 0.36, o.up + 1.95, o.hw * 1.05]; }
    if (!o && gf >= 3 && ({ shop: 0.4, beauty: 0.45, food: 0.6, cafe: 0.5, bar: 0.6 }[p.k] || 0) > hashStr(p.name + 'open')) { const f = fwd(p.h), e = hashStr(p.name + 'where') < 0.5 ? -0.95 : 0.95; SGN.list.push({ kind: 'open', x: p.x - f[1] * e, z: p.z + f[0] * e, h: p.h, y: 1.95, p, out: 0.01, near: 32 }); }
    if (b.lv > 1 && !b.y0 && !at.still && !at.under && !at.stand && !at.pane && !/blade|valance|awning|glass|hung/.test(q.make)) {      // the string course between the shops and the floor above: a name goes under it if it can; else a board hangs before it, and letters go over it
      const c0 = gf - 0.09, c1 = gf + 0.19, need = (q.h || 0.36) * (q.board ? 1.7 : 1.25) + (q.sub || q.over ? 0.16 : 0); if (at.lo < c1 && at.hi > c0) { if (c0 - at.lo > Math.max(0.32, need * 0.75)) at.hi = c0; else if (q.board && q.make !== 'letters') at.out = Math.max(at.out, 0.16); else if (at.hi - c1 > 0.3) at.lo = c1; else at.out = Math.max(at.out, 0.15); }
    }
    const s = hangSign(at.x === undefined ? X : at.x, at.z === undefined ? Z : at.z, H, q, at); if (o) o.sign = s;
    if (s && q.make !== 'blade' && q.make !== 'round' && gf >= 3.4 && Math.max(...q.text.split(' ').map(v => v.length)) < 11 && q.text.length < 20 && (q.known === 1 ? q.blade : hashStr(p.name + 'b') < 0.36)) hangSign(X, Z, H, Object.assign({}, q, { make: 'blade', lit: 'box', board: q.board || (SIGNS.lum(q.color) > 0.3 ? '#26282b' : '#f1ece0'), sub: '', over: '', w: 0, h: 0.15, beside: null, form: '' }), { b, along: kit ? wide / 2 + 0.12 : Math.min((o ? o.hw : 2) + 0.1, s.w / 2 + 0.4), lo: 2.5, hi: Math.max(gf - 0.1, 3.1) });      // the name again on a small board over the sidewalk
    if (awn) { const n = fwd(H); awning(X, Z, n[0], n[1], awn.w || clamp(s ? s.w + 0.7 : 3, 2.4, 4.6), awn.y, awn.c, 1.15, awn.chance ? undefined : awn.s); }
  }
  // the names of houses, in large letters under the eaves or on a slab by the door; and their numbers, cut out of metal
  for (const s of D.bsigns) { if (long()) yield; const b = buildingAt(s.x - fwd(s.h)[0] * 0.6, s.z - fwd(s.h)[1] * 0.6), q = SIGNS.house(s.name, b ? paler(b) : undefined); hangSign(s.x, s.z, s.h, q, { b, y: s.y, most: 7.5, high: 1.4, out: b && b.wallC ? 0.12 : 0 }); }
  for (const s of D.nums) { const o = OPENINGS.find(o => Math.hypot(o.x - s.x, o.z - s.z) < o.hw + 0.4 && angDiff(o.h, s.h) < 30); if (o) { o.num = s.txt; continue; }      // (where a front is in the way it goes on its glass, or, where nobody can go in, on the pier beside it)
    const m = NAMELESS.find(o => Math.hypot(o.x - s.x, o.z - s.z) < o.span[1] && angDiff(o.h, s.h) < 30); if (m) { if (!m.num && m.look.pier[1] > 0.3) { const e = m.span[1] - m.look.pier[1] / 2; hangSign(m.x + m.dx * e, m.z + m.dz * e, m.h, SIGNS.number(s.txt, paler(m.b)), { b: m.b, y: 2.2, most: m.look.pier[1] - 0.06, out: 0.03 }); } m.num = s.txt; continue; }
    const b = buildingAt(s.x - fwd(s.h)[0] * 0.6, s.z - fwd(s.h)[1] * 0.6); hangSign(s.x, s.z, s.h, SIGNS.number(s.txt, b ? paler(b) : undefined), { b, y: 2.35, most: 1.2, out: b && b.wallC ? 0.1 : 0 }); }
  for (const s of D.freesigns) {      // a sign on two posts at the entrance to a lot, the same on both sides
    const q = SIGNS.of(TOWN_ID, s); if (!q) continue; Object.assign(q, { make: 'box', lit: 'box', board: q.board || (SIGNS.lum(q.color) > 0.3 ? '#2a3038' : '#f1ede2'), beside: null, h: 0.3, w: 0 }); const f = fwd(s.h); for (const k of [-0.9, 0.9]) TRIM.as('pmetal').rbox(s.x + f[1] * k, 1.3, s.z - f[0] * k, 0.09, 2.6, 0.09, s.h * D2R, col(0x4a4d50)); for (const a of [0, 180]) { const e = fwd(s.h + a); hangSign(s.x + e[0] * 0.03, s.z + e[1] * 0.03, (s.h + a) % 360, a ? Object.assign({}, q) : q, { y: 2.3, most: 2.6, high: 0.9 }); } }
}
