// =====================================================================================
// What lies and hangs in a store. Its room (tools/rooms) only says where there is room for things: marks `goods`, each a board, a rail, an arm on the wall or the place of a mannequin. A few lines for each store say what it sells, in
// which kinds and colors, how full and how tidy (87_stocked_*.js). Out of both the page lays everything out as the room opens, the same every time. So a room is a small file, and a shirt is in the page once.
//
//   STOCKED.store(name, { ... })     what the store has whose room is called `name` (or whose look says stocked: name). Its keys are first letters of racks (A: all whose id begins with A) or lots (a mark's `lot`); under each stands one
//                                    of the following, or a list of them that take turns, rack by rack or, for things, board by board:
//       'blazer:navy coal, shirt:white sky'      clothes: kinds as 87_wares.js knows them (what hangs, lies folded, shoes, bags, hats), with the colors each comes in (names, or #rrggbb). What the rack has room for is taken out of the list
//       { p, c, by, nx, ny, nz, gap, lean, full, s, turn, name, price }      any thing of the library: p: which. c: its colors in turn; by: how they go: 'col' 'row' (from front to back) 'board' 'mix', or a few columns each ('block'). nx, ny, nz: at
//                                    most so many side by side, one behind the other, one on the other (0: as many as there is room for). gap: between them; lean: how askew; full: how many of the places are taken. name, price: what the tag says (or lists that go with c); without a name it is only looked at
//       and besides: word (what kind of store it is: WARES.STOCK), step (from hanger to hanger), full, dolls: 'b:camel black coal black, ...' (which mannequins, and the colors of what each has on), sit (those that sit), skin (the color of the mannequins), heads (1: they have heads)
//   STOCKED.wants(name, pack)        the things of the library it needs. .lay(name, pack, size) -> { things: [[which, x, y, z, h, scale, color, id], ...], holds: { rack: [...] } }: INTERIOR puts them in. size(which) -> [wide, deep, high]
// =====================================================================================
const STOCKED = (() => {
  const LINES = new Map(), READ = new Map(), D = d => [Math.sin(d * D2R), Math.cos(d * D2R)], SET = new Set(['word', 'step', 'full', 'dolls', 'sit', 'at', 'small', 'skin', 'heads']);
  const TONE = { mannequin: '#e9e4da', white: '#f4f2ec', cream: '#e9dfc9', ecru: '#ded3bd', sand: '#cdb899', stone: '#b9b2a3', camel: '#b08a5e', tan: '#a06b43', brown: '#5b3d2a', rust: '#9a4a2c', orange: '#d0632a', gold: '#b98a32', yellow: '#dfb23c', red: '#a8262c', wine: '#5e2230', rose: '#c99a96', pink: '#e58fb0', lilac: '#a99ac4', plum: '#5b3a58', sky: '#a9c0d6', blue: '#3d5f8f', royal: '#2547a0', navy: '#1f2a40', indigo: '#2b3f63', faded: '#6f8fb3', teal: '#1f5a5c', mint: '#a9cdb8', moss: '#5d6b4a', olive: '#4d4f34', pine: '#24382c', green: '#2f7a4a', lime: '#b7cc3a', gray: '#8c8d8e', silver: '#c3c5c6', coal: '#35373b', black: '#17181b' };
  // ----------------------------------------------------------------------------- the kinds of clothes, and what stands for them
  const LONG = { coat: 1.22, dress: 1.22, slip: 1.37, jeans: 1.22, trousers: 1.22, joggers: 1.22, skirt: 0.92 }, HANG = new Set('polo #tank #crop #jersey shirt stripe flannel blouse knit cable roll dress slip coat blazer trousers skirt tee hoodie jacket trucker puffer jeans joggers'.split(' ')), THICK = { coat: 1.45, puffer: 1.75, blazer: 1.3, hoodie: 1.15, cable: 1.15, jeans: 0.8, trousers: 0.8, joggers: 0.8, slip: 0.85, tee: 0.9 };
  const PILE = { knit: ['fold_knit', 0.289, 0.060], cable: ['fold_cable', 0.292, 0.068], tee: ['fold_tee', 0.254, 0.029], jeans: ['fold_jeans', 0.340, 0.056], scarf: ['ware_scarf', 0.215, 0.049] }, LAID = { roll: 'knit', hoodie: 'knit', shirt: 'tee', stripe: 'tee', flannel: 'tee', blouse: 'tee', trousers: 'jeans', joggers: 'jeans', trucker: 'jeans', skirt: 'tee', polo: 'tee', '#tank': 'tee', '#crop': 'tee', '#jersey': 'tee' };      // (folded: which thing, how wide, how thick)
  const FEET = new Set('loafers oxfords ankle flats heels chunky tall sneakers hightops runners skate hikers boots platform sandals slides'.split(' ')), CARRIED = { tote: 0.42, handbag: 0.34, messenger: 0.42, backpack: 0.44, sling: 0.32, hat_wide: 0.42, hat_fedora: 0.38, hat_beret: 0.28, hat_flat: 0.28, hat_cap: 0.27, hat_beanie: 0.25, hat_bucket: 0.33, hat_cowboy: 0.42, hat_visor: 0.27 };
  // the mannequins and what each has on (tools/rooms/garments/racks.py): goods by their names
  const DOLL = { a: 'slip heels handbag', b: 'overcoat roll suit chunky', c: 'blazer blouse palazzo loafers', d: 'cable leatherskirt tall', e: 'hoodie joggers high', f: 'track tank leggings runners', g: 'roll palazzo ankle', h: 'blazer poplin tie', i: 'denim tee jeans court', j: 'denim tee jeans court', k: 'longtee widejeans chunky', l: 'denim tee slim ankle', m: 'daydress tall', n: 'blouse midi ankle' };
  for (const k in DOLL) DOLL[k] = DOLL[k].split(' ');
  const NECK = { a: [0.016, -0.020, 1.547], b: [0.020, -0.030, 1.546], c: [0.012, -0.020, 1.520], d: [0.015, -0.020, 1.532], e: [0.018, -0.028, 1.522], f: [0.019, -0.022, 1.532], g: [-0.001, -0.003, 1.162], h: [0.027, -0.036, 1.526], i: [-0.002, -0.015, 1.163], j: [0.019, -0.030, 1.526], k: [0.019, -0.021, 1.546], l: [0.022, -0.015, 1.528], m: [0.008, -0.016, 1.532], n: [0.017, -0.016, 1.528] };      // (where the head stands on each: tools/rooms/garments/light.py)
  const GOOD = { polo: ['tee', '#polo'], '#tank': ['tee', '#tank'], '#crop': ['tee', '#crop'], '#jersey': ['tee', '#jersey'] }, there = n => PACKS.has('prop_' + n), one = (...L) => L.find(there) || L[L.length - 1], hue = w => w[0] === '#' ? w : TONE[w] || '#8c8d8e', hues = c => (Array.isArray(c) ? c : String(c).trim().split(/\s+/)).map(hue), dim = (c, k) => '#' + [1, 3, 5].map(i => Math.max(0, Math.min(255, Math.round(parseInt(c.slice(i, i + 2), 16) * k))).toString(16).padStart(2, '0')).join('');
  const hung = (k, fine) => GOOD[k] ? hung(GOOD[k][0], fine) : fine === 2 ? one('hung_' + k + '_side') : fine ? one('hung_' + k + '_row', 'hung_' + k + '_side') : one('hung_' + k + '_slim', 'hung_' + k + '_row', 'hung_' + k + '_side'), pile = (k, top) => { const n = PILE[LAID[k] || k][0]; return n.startsWith('fold') ? top ? one(n + '_row', n + '_side', n) : one(n + '_slim', n + '_row', n) : one(n + '_light', n); }, ware = (k, light) => light ? one('ware_' + k + '_one', 'ware_' + k) : 'ware_' + k, bag = k => one('ware_' + k + '_light', 'ware_' + k), part = (k, i, fine) => fine ? `doll_${k}_${i}` : one(`doll_${k}_${i}_light`, `doll_${k}_${i}`);
  // 'blazer:navy coal, shirt:white' -> [{ k: 'blazer', c: [...] }, ...]
  const read = s => { let L = READ.get(s); if (!L) READ.set(s, L = s.split(',').map(q => { const [k, c] = q.split(':'); return { k: k.trim(), c: hues(c || 'white gray navy black') }; })); return L; };
  const USE = { rail: k => HANG.has(k), arm: k => HANG.has(k), ring: k => HANG.has(k), fold: k => !!PILE[LAID[k] || k], shoes: k => FEET.has(k), bags: k => !!CARRIED[k] }, ANY = { rail: 'shirt:white sky, knit:navy gray', arm: 'tee:white navy black', ring: 'tee:white gray navy black', fold: 'knit:cream gray navy, tee:white navy', shoes: 'sneakers:white navy, loafers:brown black', bags: 'tote:tan black, handbag:black wine' };
  const useOf = m => m.sort === 'shelf' ? m.of || 'thing' : m.sort;

  // ----------------------------------------------------------------------------- which rack gets what: -> [{ m: a mark, L: what it takes out of the store's lines, i: the how manieth rack of its sort, j: the how manieth board of that rack }, ...]
  function plan(line, pack) {
    const keys = Object.keys(line).filter(k => !SET.has(k)).sort((a, b) => b.length - a.length), racks = new Map(), count = new Map(), out = []; let doll = 0, sits = 0;
    for (const m of pack.marks || []) {
      if (m.kind !== 'goods') continue; if (m.sort === 'doll') { const S = m.sit ? line.sit || 'g:navy cream black' : line.dolls; if (S) { const L = Array.isArray(S) ? S.flatMap(read) : read(S); out.push({ m, doll: L[(m.sit ? sits++ : doll++) % L.length] }); } continue; }
      const key = m.lot && line[m.lot] ? m.lot : keys.find(k => m.id.startsWith(k)); let R = racks.get(m.id + '|' + key); if (!R) { const i = count.get(key) || 0; count.set(key, i + 1); racks.set(m.id + '|' + key, R = { i, j: 0 }); } const w = key && line[key], all = w ? Array.isArray(w) ? w : [w] : [], use = useOf(m), i = R.i, j = R.j++;
      const things = all.filter(q => typeof q === 'object'); if (things.length && (use === 'thing' || use === 'shelf' || !all.some(q => typeof q === 'string'))) { if (m.sort === 'shelf') out.push({ m, T: things[(i + j) % things.length], i, j }); continue; } if (!USE[use]) continue;
      const S = all.filter(q => typeof q === 'string'), fits = q => read(q).filter(e => USE[use](e.k) && (!m.low || (LONG[e.k] || 0.9) <= m.low + 0.12)); let L = []; for (let n = 0; n < S.length && !L.length; n++) L = fits(S[(i + n) % S.length]); if (!L.length && line[use]) L = fits(Array.isArray(line[use]) ? line[use][i % line[use].length] : line[use]); if (!L.length) L = fits(ANY[use]); if (L.length) out.push({ m, L, i, j, use });
    } return out;
  }
  const of = (name, pack) => { const line = LINES.get(name); if (!line || !pack) return null; if (!pack.goods) pack.goods = new Map(); let p = pack.goods.get(name); if (!p) { const L = plan(line, pack); L.filter(q => q.doll).sort((a, b) => a.m.y - b.m.y).forEach((q, i) => { q.fine = i < 3; }); pack.goods.set(name, p = { line, L, best: L.filter(q => q.use === 'rail' || q.use === 'arm').length > 36 ? 1 : 2 }); } return p; };
  function wants(name, pack) {
    const p = of(name, pack), N = new Set(); if (p) for (const q of p.L) {
      if (q.doll) { if (DOLL[q.doll.k]) { N.add(part(q.doll.k, 'body')); DOLL[q.doll.k].forEach((g, i) => N.add(part(q.doll.k, i, q.fine))); if (p.line.heads) N.add('doll_head'); } } else if (q.T) N.add(one(q.T.p + '_light', q.T.p)); else for (const { k } of q.L) { if (q.use === 'fold') { N.add(pile(k)); N.add(pile(k, 1)); } else if (q.use === 'shoes') N.add(ware(k, 1)); else if (q.use === 'bags') N.add(bag(k)); else { N.add(hung(k)); N.add(hung(k, p.best)); } }
    } return [...N].filter(there);
  }

  // ----------------------------------------------------------------------------- laying it all out
  function lay(name, pack, size) {
    const p = of(name, pack); if (!p || !p.L.length) return null; const line = p.line, small = line.small || 1, r = mulberry(Math.floor(hashStr('stocked ' + name) * 4294967296)), U = (a, b) => a + (b - a) * r(), gauss = s => s * Math.sqrt(-2 * Math.log(1 - r() * 0.9999)) * Math.cos(6.2832 * r()), things = [], holds = {}, pick = WARES.picker(line.word || '', line.at, r), seen = new Map();
    // what a rack has that one can take: at most a dozen different pieces, a dozen copies of each -> the name of this copy
    const hold = (rack, e, x, y, z) => { if (small < 1) return undefined; const H = holds[rack] || (holds[rack] = []), k = rack + '|' + e.join(); let q = seen.get(k); if (!q) { if (H.length >= 12) return undefined; seen.set(k, q = { i: H.length, n: 0 }); H.push([e[0], +x.toFixed(3), +y.toFixed(3), +z.toFixed(3), ...e.slice(1)]); } return q.n < 12 ? rack + '_' + q.i + '_' + q.n++ : undefined; };
    const chosen = new Map(), as = (kind, c) => { const k = kind + c; let q = chosen.get(k); if (!q) { const g = pick(GOOD[kind] ? GOOD[kind][1] : kind, c); chosen.set(k, q = g || { id: null, hex: c }); } return q; };      // (the same piece wherever a store has this kind in this color)
    const put = (n, x, y, z, h, s, c, id) => { if (there(n)) things.push([n, x, y, z, h, s, c, id]); };
    // hangers on a rail from u0 on, n of them: groups of one piece in several sizes
    function row(m, L, i, len, spot, look) {
      const step = line.step || 0.046; let u = 0.05 + U(0, 0.04), n = 0, g = 0; const was = new Map(); while (u < len - 0.05) {
        const e = L[(i + g) % L.length], t = was.get(e.k) || 0, q = as(e.k, e.c[(i * 2 + t) % e.c.length]), wide = step * (THICK[e.k] || 1); was.set(e.k, t + 1); const many = Math.min(Math.max(2, Math.round((L.length > 2 ? U(2.6, 5.4) : U(3.4, 7.4)) * Math.min(1.3, 0.046 / step + 0.25))), Math.max(1, Math.floor((len - u) / wide))), mid = spot(u + wide * many / 2);
        for (let b = 0; b < many; b++, n++) { const [x, y] = spot(u), id = q.id ? hold(m.id, ['#' + q.id, q.hex], mid[0], mid[1], m.z) : undefined, last = b === many - 1; put(hung(e.k, n === 0 && p.best), x, y, m.z, look(u) + (n === 0 ? U(-4, 4) : gauss(4.4)) + (last && r() < 0.4 ? U(-10, 4) : 0), U(0.94, 1.045) * small, dim(q.hex, U(0.95, 1)), id); u += wide * U(0.72, 1.30); }
        u += r() < 0.35 ? U(0.05, 0.13) : wide * 0.3; g++;
      }
    }
    for (const { m, L, T, doll, fine, i, j, use } of p.L) {
      const [fx, fy] = D(m.h), [rx, ry] = D(m.h + 90), at = (a, b) => [m.x + rx * a + fx * b, m.y + ry * a + fy * b];      // a: to the right, b: away from whoever stands before it
      if (doll) {
        const W = DOLL[doll.k]; if (!W) continue; const skin = hue(line.skin || 'mannequin'), [nx, ny, nz] = NECK[doll.k], u = (180 - m.h) * D2R, c = Math.cos(u), s = Math.sin(u); put(part(doll.k, 'body'), m.x, m.y, m.z, m.h, 1, skin); if (line.heads) put('doll_head', m.x + nx * c - ny * s, m.y + nx * s + ny * c, m.z + nz, m.h, 1, skin);
        W.forEach((g, n) => { const q = WARES.tint(g, doll.c[n % doll.c.length]); put(part(doll.k, n, fine), m.x, m.y, m.z, m.h, 1, q, m.id + '_' + n + '_0'); (holds[m.id] || (holds[m.id] = [])).push(['#' + g, m.x, m.y, m.z, q]); });
      } else if (T) {
        const S = size(T.p); if (!S) continue; const s = T.s || 1, gap = T.gap === undefined ? 0.012 : T.gap, [w, d, h] = S.map(v => v * s), up = m.up || 0.4, most = (n, k) => Math.max(1, n ? Math.min(n, k) : k), nx = most(T.nx, Math.floor((m.w - 0.02 + gap) / (w + gap))), ny = most(T.ny, Math.floor(((m.deep || d) + gap) / (d + gap))), nz = T.nz === undefined ? 1 : most(T.nz, Math.floor((up - 0.01) / h)), C = T.c ? hues(T.c) : null, by = T.by || 'block';
        const sx = Math.min((m.w - 0.02) / nx, by === 'col' ? 9 : w + Math.max(gap, 0.012) * 3), x0 = -sx * (nx - 1) / 2, block = Math.max(1, Math.round(nx / Math.min(C ? C.length : 1, 4)));
        for (let a = 0; a < nx; a++) for (let b = 0; b < ny; b++) { const tall = nz > 1 ? Math.max(1, Math.round(nz * (T.full === undefined ? U(0.7, 1) : U(T.full, 1)))) : T.full !== undefined && r() > T.full ? 0 : 1; for (let c = 0; c < tall; c++) {
          const n = !C ? 0 : (by === 'col' ? a + i * nx : by === 'row' ? b + a * 0 + i : by === 'board' ? j + i : by === 'mix' ? Math.floor(r() * C.length) : Math.floor(a / block) + i + j * 2) % C.length, [x, y] = at(x0 + a * sx + U(-0.004, 0.004), d / 2 + 0.01 + b * (d + gap)), z = m.z + c * h, k = Array.isArray(T.name) ? T.name[n % T.name.length] : T.name, tint = C ? C[n] : undefined;
          put(one(T.p + '_light', T.p), x, y, z, m.h + 180 + (T.turn || 0) + gauss((T.lean || 0) / 2), s, tint && b ? dim(tint, 1 - 0.07 * Math.min(b, 4)) : tint, k ? hold(m.id, [T.p, tint || null, k, Array.isArray(T.price) ? T.price[n % T.price.length] : T.price || 0], x, y, z) : undefined);
        } }
      } else if (use === 'rail') {        // they look toward the door, those on the rear wall toward the middle
        const back = Math.abs(ry) > 0.3 ? ry < 0 : m.x * rx < 0, len = m.w - 0.04, k = back ? -1 : 1; row(m, L, i, len, u => at(k * (u - len / 2), gauss(0.011)), () => m.h - 90 * k);
      } else if (use === 'ring') { const R = m.r || 0.46, len = 6.2832 * R; row(m, L, i, len * 0.97, u => { const [a, b] = D(u / R / D2R); return [m.x + a * R, m.y + b * R]; }, u => u / R / D2R + 90); }
      else if (use === 'arm') {
        const e = L[(i + j) % L.length], q = as(e.k, e.c[(i + j * 2) % e.c.length]), q2 = as(e.k, e.c[(i + j * 2 + 1) % e.c.length]), wide = 0.058 * (THICK[e.k] || 1), n = Math.max(2, Math.floor((m.deep || 0.4) / wide * U(0.75, 1.02))); for (let b = 0; b < n; b++) { const o = b > n * 0.6 ? q2 : q, [x, y] = at(gauss(0.006), b * wide + 0.02); put(hung(e.k, b === 0 && p.best), x, y, m.z, m.h + 180 + gauss(b ? 3 : 1.6), U(0.95, 1.04) * small, dim(o.hex, U(0.95, 1)), o.id ? hold(m.id, ['#' + o.id, o.hex], x, y, m.z) : undefined); }
      } else if (use === 'fold') {
        const e = L[(i + j) % L.length], [, w, t] = PILE[LAID[e.k] || e.k], n = Math.max(1, Math.floor((m.w + 0.03) / (w + 0.045))), sx = Math.min(m.w / n, w + 0.13), top = Math.max(1, Math.floor(((m.up || 0.3) - 0.03) / t)), most = Math.min(top, Math.round((t < 0.04 ? 7 : 4.6) * (line.full || 1)) + (m.back ? 1 : 0)), deep = (m.deep || 0.36);
        for (let a = 0; a < n; a++) { const q = as(e.k, e.c[(i + j + (n > 3 ? Math.floor(a / Math.ceil(n / 4)) : a)) % e.c.length]), many = Math.max(1, Math.round(most * U(0.5, 1))), [x, y] = at((a - (n - 1) / 2) * sx, Math.min(deep / 2, 0.19)); for (let b = 0; b < many; b++) put(pile(e.k, b === many - 1), x + U(-0.007, 0.007), y + U(-0.007, 0.007), m.z + b * t * small, m.h + 180 + U(-3, 3), U(0.98, 1.02) * small, dim(q.hex, U(0.95, 1)), q.id ? hold(m.id, ['#' + q.id, q.hex], x, y, m.z + many * t) : undefined); }
      } else {                          // shoes and bags, one by one
        const shoe = use === 'shoes'; let u = -m.w / 2 + 0.04, n = 0; while (n < 60) { const e = L[(i + j + Math.floor(n / (shoe ? 2 : 1))) % L.length], q = as(e.k, e.c[(i + j * 2 + n) % e.c.length]), w = shoe ? 0.30 : CARRIED[e.k]; if (u + w > m.w / 2 + 0.03) break; const free = r() < 0.04, [x, y] = at(u + w / 2, (m.deep || 0.3) * 0.5); if (!free) put(shoe ? ware(e.k, 1) : bag(e.k), x, y, m.z, m.h + 180 + (shoe ? 62 + U(-5, 5) : U(-9, 9)), 1, q.hex, q.id ? hold(m.id, ['#' + q.id, q.hex], x, y, m.z) : undefined); u += w + (shoe ? 0.035 : U(0.04, 0.12)); n++; }
      }
    }
    return { things, holds };
  }
  return { store: (name, line) => { LINES.set(name, line); }, has: name => LINES.has(name), wants, lay, LINES, TONE };
})();
// What is written in stores besides the name (pictures of rooms, INTERIOR.art): bands of running letters, boards with prices. The words come from the look of the room: ticker: '...', prices: ['$19.90', ...]
if (typeof INTERIOR !== 'undefined' && INTERIOR.on) {
  const A = INTERIOR.art, FACE = '"Overpass", "Helvetica Neue", Arial, sans-serif';
  A.ticker = (g, w, h, L) => {      // letters of small red lamps on black
    g.fillStyle = '#120606'; g.fillRect(0, 0, w, h); const t = L && L.ticker || 'WELCOME', d = h / 14, c = mkCanvas(Math.round(w / d), 14), q = c.getContext('2d'); let px = 12; q.textBaseline = 'middle'; q.textAlign = 'center'; const font = () => { q.font = '700 ' + px + 'px ' + FACE; }; font(); const wide = q.measureText(t).width; q.save(); q.translate(c.width / 2, 7.6); if (wide > c.width * 0.98) q.scale(c.width * 0.98 / wide, 1); q.fillStyle = '#fff'; q.fillText(t, 0, 0); q.restore();
    const I = q.getImageData(0, 0, c.width, 14).data; for (let y = 0; y < 14; y++) for (let x = 0; x < c.width; x++) { const on = I[(y * c.width + x) * 4 + 3] / 255; g.fillStyle = on > 0.35 ? '#ff3a26' : '#2a0b09'; g.beginPath(); g.arc((x + 0.5) * d, (y + 0.5) * d, d * (on > 0.35 ? 0.46 : 0.3), 0, 6.2832); g.fill(); }
  }; A.ticker.dots = 4096;
  for (let i = 1; i <= 4; i++) A['price' + i] = (g, w, h, L) => {
    const P = L && L.prices || ['$19.90'], t = P[(i - 1) % P.length]; g.fillStyle = typeof L.nameBack === 'string' ? L.nameBack : '#d8141c'; g.fillRect(0, 0, w, h); g.fillStyle = L.nameInk || '#ffffff'; g.textBaseline = 'middle'; g.textAlign = 'center'; const [a, b] = t.split('.'), px = h * 0.56; g.font = '700 ' + px + 'px ' + FACE; const x = g.measureText(a).width, y = b ? h * 0.30 : 0; g.fillText(a, w / 2 - (b ? y * 0.62 : 0), h * 0.60); if (b) { g.font = '700 ' + y + 'px ' + FACE; g.textAlign = 'left'; g.fillText('.' + b, w / 2 - y * 0.62 + x / 2, h * 0.50); }
    g.globalAlpha = 0.9; g.fillRect(w * 0.12, h * 0.13, w * 0.42, h * 0.045); g.fillRect(w * 0.12, h * 0.21, w * 0.27, h * 0.03); g.globalAlpha = 1;
  };
}
