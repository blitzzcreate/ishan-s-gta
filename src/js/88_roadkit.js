// =====================================================================================
// What roads out in the country are made with: their surface and its paint, walls and rails that run along a line, street lamps, printed signs, reflectors, and cars that only
// drive past. The roads between the towns are built with it (88_roadside.js), and so is whatever else of the kind is to be seen from them or from the train.
//   A line is [[x, y, z], ...] in the meters of the group it goes into. Along it one counts s meters from its beginning, d meters to its right (to its left: below 0). Where a line is asked
//   for, a road itself will do as well (LINKS, 15_links.js), if what is wanted is a place on it (mark, post, gantry).
//   k is what the things go to: a road as ROADSIDE.part hands it out, or { G: a group, sq: its Squares, tick(f) }. What is put on it (wall, rail, fence, lamp, board, eye, mark) is gathered in a
//   few batches, k.kit, that are drawn together. ROADSIDE closes them when all the parts of a road are built; for a k of your own call ROADKIT.done(k) yourself, once, at the end.
// =====================================================================================
const ROADKIT = (() => {
  const DS = THREE.DoubleSide, val = (v, s) => typeof v === 'function' ? v(s) : v || 0, hue = c => typeof c === 'number' ? col(c) : c, M = {}, once = (n, f) => M[n] || (M[n] = f());
  const night = f => { NIGHT.hooks.push(f); f(TOD); };      // f(t): now, and whenever the time of day changes

  // ----------------------------------------------------------------------------- along a line
  // W.at(s, o): x, y, z, which way it runs there (f0 east, f1 north; h the same as a heading, in radians) and how steep it is (g)
  function way(line) {
    if (line.way) return line.way; const n = line.length, S = new Float64Array(n), F = []; for (let i = 1; i < n; i++) S[i] = S[i - 1] + Math.hypot(line[i][0] - line[i - 1][0], line[i][2] - line[i - 1][2]);
    for (let i = 0; i < n; i++) { const a = line[Math.max(0, i - 1)], b = line[Math.min(n - 1, i + 1)], x = b[0] - a[0], z = b[2] - a[2], l = Math.hypot(x, z) || 1; F.push([x / l, z / l, (b[1] - a[1]) / l]); }
    const W = { line, n, S, F, len: S[n - 1], at(s, o = {}) {
      let i = 0, j = n - 1; while (j - i > 1) { const m = (i + j) >> 1; if (S[m] <= s) i = m; else j = m; } const t = clamp((s - S[i]) / (S[j] - S[i] || 1), 0, 1), a = line[i], b = line[j], p = F[i], q = F[j], e = s < 0 ? s : s > W.len ? s - W.len : 0;
      let x = p[0] + (q[0] - p[0]) * t, z = p[1] + (q[1] - p[1]) * t; const l = Math.hypot(x, z) || 1; o.s = s; o.f0 = x /= l; o.f1 = z /= l; o.h = Math.atan2(x, z); o.g = p[2] + (q[2] - p[2]) * t; o.x = a[0] + (b[0] - a[0]) * t + x * e; o.y = a[1] + (b[1] - a[1]) * t; o.z = a[2] + (b[2] - a[2]) * t + z * e; return o;
    } };
    Object.defineProperty(line, 'way', { value: W }); return W;
  }
  // The point s, d of a line or a road, up higher than it, and the heading there (radians)
  function spot(line, s, d = 0, up = 0) { if (line.X) { const p = line.at(s, d, {}); return [p.x, p.y + up, p.z, p.h]; } const o = way(line).at(s, {}); return [o.x + o.f1 * d, o.y + up, o.z - o.f0 * d, o.h]; }
  // The places along it at which a shape has to be cut to follow it: all of its bends, few where it runs straight. o: from, to (m along it), most: no farther apart than this, tol: how far off the line a piece may run (m)
  function rings(W, o = {}) {
    const a = Math.max(0, o.from || 0), b = Math.min(W.len, o.to === undefined ? W.len : o.to), most = o.most || 24, tol = o.tol || 0.008, T = [a]; for (let i = 0; i < W.n; i++) if (W.S[i] > a + 0.01 && W.S[i] < b - 0.01) T.push(W.S[i]); T.push(b);
    const P = T.map(s => W.at(s, {})), out = [P[0]]; let i = 0;
    const near = (i, j) => { const p = P[i], q = P[j], x = q.x - p.x, y = q.y - p.y, z = q.z - p.z, L = x * x + z * z || 1; for (let k = i + 1; k < j; k++) { const u = P[k].x - p.x, v = P[k].z - p.z, t = (u * x + v * z) / L; if (Math.abs(u * z - v * x) > tol * Math.sqrt(L) || Math.abs(P[k].y - p.y - y * t) > 0.003) return false; } return true; };
    while (i < P.length - 1) { let j = i + 1; while (j + 1 < P.length && P[j + 1].s - P[i].s <= most && near(i, j + 1)) j++; out.push(P[j]); i = j; } return out;
  }
  // The line that runs beside a road (LINKS), in the road's own meters: from s0 to s1, d meters to the right of its middle (a number, or s -> d), up higher than it, with a point every step meters
  function along(L, s0, s1, d = 0, o = {}) { const n = Math.max(1, Math.round(Math.abs(s1 - s0) / (o.step || 4))), P = []; for (let i = 0; i <= n; i++) { const s = s0 + (s1 - s0) * i / n, p = L.at(s, val(d, s)); P.push([p.x, p.y + val(o.up, s), p.z]); } return P; }
  // a line shifted to its right by d, and up by up
  function beside(line, d, up = 0) { const W = way(line); return line.map((p, i) => { const f = W.F[i], e = val(d, W.S[i]); return [p[0] + f[1] * e, p[1] + val(up, W.S[i]), p[2] - f[0] * e]; }); }
  // what is left of the stretch a ... b when pieces are cut out of it: gaps [[middle, half as long], ...] -> [[from, to], ...]
  function pieces(a, b, gaps) { const G = gaps.map(g => [g[0] - g[1], g[0] + g[1]]).sort((p, q) => p[0] - q[0]), out = []; let s = a; for (const g of G) { if (g[1] <= s) continue; if (g[0] >= b) break; if (g[0] > s) out.push([s, g[0]]); s = g[1]; } if (s < b) out.push([s, b]); return out; }

  // ----------------------------------------------------------------------------- what is printed on boards: all of it on one sheet
  // print(name, w, h, dots, f): a board w by h meters, drawn by f(g, W, H) in centimeters from its upper left corner, so many dots to the meter -> { uv, w, h }. It is drawn once more when the lettering has come from the net
  const FONT = 'Overpass,"Highway Gothic","Arial Narrow",system-ui,sans-serif', SHEET = (() => {
    const S = 2048, c = mkCanvas(S, S), g = c.getContext('2d'), known = new Map(), all = []; let tex = null, free = [[2, 2, S - 4, S - 4]], full = 0;      // free: what is still empty: [x, y, w, h], as large as each can be, so that they overlap
    const draw = q => { g.save(); g.translate(q.x, q.y); g.beginPath(); g.rect(0, 0, q.pw, q.ph); g.clip(); g.clearRect(0, 0, q.pw, q.ph); g.scale(q.k / 100, q.k / 100); g.lineJoin = 'round'; g.lineCap = 'butt'; q.f(g, q.w * 100, q.h * 100); g.restore(); };
    // a place for w by h dots, where it leaves the least over: its corner, or null
    const place = (w, h) => {
      let q = null, least = Infinity; for (const r of free) { const a = r[2] - w, b = r[3] - h, m = Math.min(a, b); if (a >= 0 && b >= 0 && m < least) { least = m; q = r; } } if (!q) return null; const [x, y] = q, F = [];
      for (const r of free) { const [a, b, u, v] = r; if (x >= a + u || x + w <= a || y >= b + v || y + h <= b) { F.push(r); continue; } if (x > a) F.push([a, b, x - a, v]); if (x + w < a + u) F.push([x + w, b, a + u - x - w, v]); if (y > b) F.push([a, b, u, y - b]); if (y + h < b + v) F.push([a, y + h, u, b + v - y - h]); }
      free = F.filter((a, i) => !F.some((b, j) => i !== j && a[0] >= b[0] && a[1] >= b[1] && a[0] + a[2] <= b[0] + b[2] && a[1] + a[3] <= b[1] + b[3] && (j < i || a[2] * a[3] < b[2] * b[3]))); full += w * h; return [x, y];
    };
    const fresh = () => { if (tex) tex.needsUpdate = true; }, again = () => { for (const k in CAPS) delete CAPS[k]; for (const q of all) draw(q); fresh(); };
    try { if (document.fonts && document.fonts.load) Promise.all([600, 800, 900].map(w => document.fonts.load(w + ' 40px Overpass'))).then(again, () => { }); } catch (e) { }
    return { get tex() { return tex || (tex = texFrom(c, { aniso: 8 })); }, c, fresh, used: () => full / S / S, print(name, w, h, dots, f) {
      const had = known.get(name); if (had) return had; let k = dots, pw = Math.ceil(w * k), ph = Math.ceil(h * k), at = place(pw + 3, ph + 3);
      if (!at) { const j = free.reduce((j, r) => Math.max(j, Math.min((r[2] - 4) / pw, (r[3] - 4) / ph)), 0.02); k *= j; pw = Math.floor(pw * j); ph = Math.floor(ph * j); at = place(pw + 3, ph + 3) || [2, 2]; console.warn('the sheet of signs is full: ' + name); }
      const q = { x: at[0], y: at[1], pw, ph, k, w, h, f }; all.push(q); draw(q); fresh(); const out = { name, w, h, uv: [(q.x + 0.5) / S, 1 - (q.y + ph - 0.5) / S, (q.x + pw - 0.5) / S, 1 - (q.y + 0.5) / S] }; known.set(name, out); return out;
    } };
  })();
  const CAPS = {}, GREEN = '#0a6a47', WHITE = '#f6f6f1', BLACK = '#131313', YELLOW = '#f5b50e', RED = '#b4161d', BLUE = '#12408f';
  const face = (g, cap, w = 800) => { let k = CAPS[w]; if (!k) { g.save(); g.setTransform(1, 0, 0, 1, 0, 0); g.font = w + ' 200px ' + FONT; k = CAPS[w] = (g.measureText('H').actualBoundingBoxAscent || 142) / 200; g.restore(); } g.font = w + ' ' + (cap / k).toFixed(3) + 'px ' + FONT; };
  // writing with capitals cap high, its middle at x, y. o: c: color, w: how bold (600, 800, 900), a: 'left', 'right' or 'center', max: no wider than this
  const text = (g, s, x, y, cap, o = {}) => { face(g, cap, o.w); g.fillStyle = o.c || WHITE; g.textAlign = o.a || 'center'; g.textBaseline = 'alphabetic'; if (o.max) g.fillText(s, x, y + cap / 2, o.max); else g.fillText(s, x, y + cap / 2); };
  const round = (g, x, y, w, h, r) => { g.beginPath(); g.moveTo(x + r, y); g.arcTo(x + w, y, x + w, y + h, r); g.arcTo(x + w, y + h, x, y + h, r); g.arcTo(x, y + h, x, y, r); g.arcTo(x, y, x + w, y, r); g.closePath(); };
  // a plate with a line round it: b wide, set in from the edge by e
  const plate = (g, W, H, bg, line, b, r, e = 0) => { round(g, 0, 0, W, H, r); g.fillStyle = e ? bg : line; g.fill(); if (e) { round(g, e, e, W - 2 * e, H - 2 * e, Math.max(0.4, r - e * 0.7)); g.fillStyle = line; g.fill(); } const i = e + b; round(g, i, i, W - 2 * i, H - 2 * i, Math.max(0.3, r - i * 0.8)); g.fillStyle = bg; g.fill(); };
  const arrow = (g, x, y, s, deg, c = WHITE, stem = 50) => { g.save(); g.translate(x, y); g.rotate(deg * D2R); g.scale(s / 100, s / 100); g.beginPath(); for (const p of [[0, -50], [39, -9], [39, 14], [10.5, -13], [10.5, stem], [-10.5, stem], [-10.5, -13], [-39, 14], [-39, -9]]) g.lineTo(p[0], p[1]); g.closePath(); g.fillStyle = c; g.fill(); g.restore(); };
  // the shield of a state road of Washington (a white head on black), and that of an Interstate; h high, their middle at x, y -> how wide
  const state = (g, x, y, h, n) => {
    const w = h * (String(n).length > 2 ? 1.24 : 1); g.save(); g.translate(x - w / 2, y - h / 2); round(g, 0, 0, w, h, h * 0.07); g.fillStyle = BLACK; g.fill(); g.scale(w / 100, h / 100); g.beginPath(); g.moveTo(47, 4.5);
    for (const p of [[31, 4.5, 21, 11, 17.5, 23], [15.5, 30, 16.5, 34, 15, 39], [13, 45, 8, 50, 5.5, 55.5], [5.5, 58.5, 9.5, 59, 12.5, 60], [12, 63, 9.5, 64, 10, 66.5], [10.5, 68, 12, 68, 13, 68.5], [11, 70.5, 11, 72.5, 12.5, 74.5], [11.5, 78, 12, 83, 15, 86], [20, 90, 27, 89, 33, 86.5], [36, 90, 36, 93, 34.5, 95.5]]) g.bezierCurveTo(...p); g.lineTo(77, 95.5);
    for (const p of [[75.5, 90, 77, 86, 81, 83], [88, 84, 93.5, 78, 94, 70], [95, 60, 91.5, 54, 93, 44], [95.5, 26, 85, 8, 66, 4.5]]) g.bezierCurveTo(...p); g.closePath(); g.fillStyle = '#fbfbf8'; g.fill(); g.restore(); text(g, String(n), x + w * 0.035, y - h * 0.045, h * 0.37, { c: BLACK, w: 900, max: w * 0.70 }); return w;
  };
  const inter = (g, x, y, h, n) => {
    const w = h * (String(n).length > 2 ? 1.24 : 1.02), P = (k, yy) => { g.beginPath(); g.moveTo(50, 7 + yy); g.bezierCurveTo(40, 12 + yy, 27, 12 + yy, 17 + k, 5 + yy); g.bezierCurveTo(13 + k, 13, 7 + k, 20, 4 + k, 32); g.bezierCurveTo(k, 56, 14 + k, 82, 50, 98 - k * 1.1); g.bezierCurveTo(86 - k, 82, 100 - k, 56, 96 - k, 32); g.bezierCurveTo(93 - k, 20, 87 - k, 13, 83 - k, 5 + yy); g.bezierCurveTo(73, 12 + yy, 60, 12 + yy, 50, 7 + yy); g.closePath(); };
    g.save(); g.translate(x - w / 2, y - h / 2); g.scale(w / 100, h / 100); P(0, 0); g.fillStyle = '#fbfbf8'; g.fill(); P(3.4, 3.2); g.save(); g.clip(); g.fillStyle = '#143f93'; g.fillRect(0, 0, 100, 100); g.fillStyle = '#b5202c'; g.fillRect(0, 0, 100, 26); g.fillStyle = '#fbfbf8'; g.fillRect(0, 26, 100, 2.6); g.restore(); g.restore();
    text(g, 'INTERSTATE', x, y - h * 0.305, h * 0.072, { w: 800, max: w * 0.6 }); text(g, String(n), x, y + h * 0.085, h * 0.37, { w: 800, max: w * 0.72 }); return w;
  };
  // The boards. Sizes are those of the real ones; each is drawn the first time it is asked for
  const art = {
    speed: n => SHEET.print('speed' + n, 0.61, 0.76, 250, (g, W, H) => { plate(g, W, H, WHITE, BLACK, 1.5, 4, 1.4); text(g, 'SPEED', W / 2, 15, 9.6, { c: BLACK, max: 48 }); text(g, 'LIMIT', W / 2, 29, 9.6, { c: BLACK, max: 48 }); text(g, String(n), W / 2, 53.5, 26, { c: BLACK, max: 48 }); }),
    // coming into a city
    city: (name, people) => SHEET.print('city' + name, 1.83, 0.92, 160, (g, W, H) => { plate(g, W, H, GREEN, WHITE, 2, 9, 1.5); text(g, 'Entering', W / 2, 18, 11, { w: 600 }); text(g, name, W / 2, 43, 21, { max: W - 22 }); text(g, 'Pop. ' + people, W / 2, 72, 10.5, { w: 600, max: W - 22 }); }),
    // the name of a street, for a pole at a corner
    blade: name => SHEET.print('blade' + name, clamp(0.34 + name.length * 0.098, 0.75, 1.62), 0.23, 260, (g, W, H) => { plate(g, W, H, GREEN, WHITE, 0.8, 2.4); text(g, name, W / 2, H / 2, 10.6, { max: W - 8 }); }),
    route: (n, words) => SHEET.print('route' + n + (words || ''), 0.76, words ? 0.94 : 0.61, 220, (g, W, H) => { if (words) { plate(g, W, 30, WHITE, BLACK, 1.2, 3, 0.9); text(g, words, W / 2, 15, 12, { c: BLACK, max: W - 10 }); } n === 405 || n === 90 || n === 5 ? inter(g, W / 2, H - 30.5, 60, n) : state(g, W / 2, H - 30.5, 60, n); }),
    // a green sign over the road, or a large one beside it. rows: each a word, or a list of words, { t: words, cap }, { sr: 520, s }, { i: 405, s } and { a: which way an arrow points in degrees (0: up), s }, with their heights in cm.
    // w, h: in m; o.tab: the tab of an exit, on top at the right; o.only: 'EXIT ONLY' in yellow along the foot, with that arrow
    guide: (rows, w, h, o = {}) => SHEET.print('guide' + JSON.stringify([rows, w, h, o]), w, h + (o.tab ? 0.6 : 0), o.dots || 100, (g, W, H0) => {
      const up = o.tab ? 60 : 0, H = H0 - up; if (o.tab) { g.save(); const tw = 60 + o.tab.length * 15; g.translate(o.left ? 0 : W - tw, 0); round(g, 0, 0, tw, up + 14, 11); g.fillStyle = WHITE; g.fill(); round(g, 3.4, 3.4, tw - 6.8, up + 14, 8.5); g.fillStyle = GREEN; g.fill(); text(g, o.tab, tw / 2, up / 2 + 3, 25, { max: tw - 18 }); g.restore(); }
      g.save(); g.translate(0, up); plate(g, W, H, GREEN, WHITE, 3.6, 18); let foot = 0; if (o.only !== undefined) { foot = 52; round(g, 7, H - foot - 3, W - 14, foot - 4, 7); g.fillStyle = YELLOW; g.fill(); const y = H - foot / 2 - 5; arrow(g, W / 2, y, 40, o.only, BLACK); text(g, 'EXIT', W * 0.25, y, 24, { c: BLACK, max: W * 0.3 }); text(g, 'ONLY', W * 0.75, y, 24, { c: BLACK, max: W * 0.3 }); }
      const R = rows.map(r => (Array.isArray(r) ? r : [r]).map(q => typeof q === 'string' ? { t: q, cap: 32 } : q)), hs = R.map(r => Math.max(...r.map(q => q.s || q.cap || 32))), sum = hs.reduce((a, b) => a + b, 0), gap = Math.min(26, (H - foot - sum) / (R.length + 0.6)); let y = (H - foot - sum - gap * (R.length - 1)) / 2;
      R.forEach((r, i) => {
        const wide = q => { if (q.t) { face(g, q.cap || 32, q.w); return g.measureText(q.t).width; } const n = String(q.sr || q.i || ''); return q.a !== undefined ? q.s * 0.8 : q.s * (n.length > 2 ? 1.24 : 1.02); }, ws = r.map(wide), sp = 0.42 * hs[i], all = ws.reduce((a, b) => a + b, 0) + sp * (r.length - 1), k = Math.min(1, (W - 26) / all); let x = W / 2 - all * k / 2; const yy = y + hs[i] / 2;
        r.forEach((q, j) => { const m = x + ws[j] * k / 2; if (q.t) text(g, q.t, m, yy, q.cap || 32, { w: q.w, max: ws[j] * k }); else if (q.sr) state(g, m, yy, q.s * k, q.sr); else if (q.i) inter(g, m, yy, q.s * k, q.i); else arrow(g, m, yy, q.s * k, q.a); x += (ws[j] + sp) * k; }); y += hs[i] + gap;
      }); g.restore(); }),
    // words on a plate. o: w, h (m), bg, c: the colors of the plate and of its writing, cap: how tall the letters are (cm; or one for each line)
    plate: (lines, o = {}) => { const L = Array.isArray(lines) ? lines : [lines], w = o.w || 0.61, h = o.h || 0.18 + L.length * 0.14, bg = o.bg || WHITE, c = o.c || BLACK; return SHEET.print('plate' + JSON.stringify([L, o]), w, h, o.dots || 220, (g, W, H) => { plate(g, W, H, bg, c, Math.min(1.4, H * 0.03), Math.min(4, H * 0.12), Math.min(1.2, H * 0.03)); const cap = i => Array.isArray(o.cap) ? o.cap[i] : o.cap || Math.min(9.5, H / L.length * 0.48), sum = L.reduce((a, _, i) => a + cap(i), 0), gap = (H - sum) / (L.length + 0.9); let y = (H - sum - gap * (L.length - 1)) / 2; L.forEach((s, i) => { text(g, s, W / 2, y + cap(i) / 2, cap(i), { c, max: W - 9 }); y += cap(i) + gap; }); }); },
    // yellow diamonds, 76 cm to a side: 'left' (the left lane ends), 'right' (the right one does), 'divided', 'undivided', 'hill', 'curveL', 'curveR', 'signal', 'both' (traffic both ways)
    warn: kind => SHEET.print('warn' + kind, 1.08, 1.08, 200, (g, W) => {
      g.translate(W / 2, W / 2); g.save(); g.rotate(Math.PI / 4); g.translate(-38, -38); plate(g, 76, 76, YELLOW, BLACK, 1.5, 5, 1.3); g.restore(); g.strokeStyle = g.fillStyle = BLACK; g.lineWidth = 5.4; g.lineJoin = 'miter'; const L = (...p) => { g.beginPath(); p.forEach((q, i) => i ? g.lineTo(q[0], q[1]) : g.moveTo(q[0], q[1])); g.stroke(); }, m = kind === 'right' || kind === 'curveR' ? 1 : -1;
      if (kind === 'left' || kind === 'right') { L([-m * 19, 30], [-m * 19, -29]); L([m * 19, 30], [m * 19, 9], [-m * 1, -13], [-m * 1, -29]); L([0, 29], [0, 20]); L([0, 14], [0, 5]); }
      else if (kind === 'curveL' || kind === 'curveR') { g.lineWidth = 7; g.beginPath(); g.moveTo(-m * 6, 31); g.bezierCurveTo(-m * 6, 8, -m * 6, -3, m * 9, -18); g.stroke(); arrow(g, m * 12, -21, 33, m * 45, BLACK, 0); }
      else if (kind === 'divided' || kind === 'undivided') { const f = kind === 'divided' ? -1 : 1; g.beginPath(); g.moveTo(-5, f * 36); g.lineTo(5, f * 36); g.lineTo(5, f * 15); g.quadraticCurveTo(0, f * 4, -5, f * 15); g.closePath(); g.fill(); g.lineWidth = 5; L([16, 30], [16, -20]); L([-16, -30], [-16, 20]); arrow(g, 16, -15, 25, 0, BLACK, 0); arrow(g, -16, 15, 25, 180, BLACK, 0); }
      else if (kind === 'both') { g.lineWidth = 6.5; L([13, 28], [13, -20]); L([-13, -28], [-13, 20]); arrow(g, 13, -16, 32, 0, BLACK, 0); arrow(g, -13, 16, 32, 180, BLACK, 0); }
      else if (kind === 'signal') { round(g, -11, -29, 22, 58, 5); g.fill(); ['#c4202a', '#f5b50e', '#1d9e55'].forEach((c, i) => { g.fillStyle = c; g.beginPath(); g.arc(0, -18.5 + i * 18.5, 7, 0, 6.283); g.fill(); }); }
      else if (kind === 'hill') { g.beginPath(); g.moveTo(-30, 1); g.lineTo(23, 23); g.lineTo(-30, 23); g.closePath(); g.fill(); g.translate(-5, 9.6); g.rotate(22.5 * D2R); g.fillRect(-20, -24, 27, 17); g.fillRect(8.5, -18.5, 10, 11.5); g.fillRect(-20, -8, 38.5, 2.6); for (const x of [-15, -7.5, 13.5]) { g.beginPath(); g.arc(x, -4.6, 3.5, 0, 6.283); g.fill(); } g.fillStyle = YELLOW; g.fillRect(11.5, -16.3, 5, 4.4); } }),
    keep: () => SHEET.print('keep', 0.61, 0.76, 220, (g, W, H) => { plate(g, W, H, WHITE, BLACK, 1.5, 4, 1.4); g.fillStyle = BLACK; g.beginPath(); g.moveTo(14, 66); g.lineTo(14, 48); g.quadraticCurveTo(18.5, 38, 23, 48); g.lineTo(23, 66); g.closePath(); g.fill(); g.strokeStyle = BLACK; g.lineWidth = 6; g.beginPath(); g.moveTo(19, 11); g.bezierCurveTo(19, 29, 40, 27, 40, 47); g.lineTo(40, 55); g.stroke(); arrow(g, 40, 52, 29, 180, BLACK, 0); }),      // keep right of what stands in the middle
    // diagonal stripes of black and yellow (to the right: side 1): what stands at the end of a wall or a rail
    stripes: (side = 1, w = 0.3, h = 0.9) => SHEET.print('stripes' + side + w + h, w, h, 150, (g, W, H) => { round(g, 0, 0, W, H, 2); g.fillStyle = YELLOW; g.fill(); g.save(); g.clip(); g.strokeStyle = BLACK; g.lineWidth = 7.4; for (let y = -W; y < H + W; y += 21) { g.beginPath(); g.moveTo(-4, y + (side > 0 ? 0 : W) - 4 * side); g.lineTo(W + 4, y + (side > 0 ? W : 0) + 4 * side); g.stroke(); } g.restore(); }),
    chevron: (side = 1) => SHEET.print('chevron' + side, 0.46, 0.61, 170, (g, W, H) => { round(g, 0, 0, W, H, 3); g.fillStyle = YELLOW; g.fill(); g.save(); g.translate(W / 2, H / 2); g.scale(side, 1); g.fillStyle = BLACK; g.beginPath(); for (const p of [[-15, -24], [0, -24], [15, 0], [0, 24], [-15, 24], [0, 0]]) g.lineTo(p[0], p[1]); g.closePath(); g.fill(); g.restore(); }),
    mile: n => SHEET.print('mile' + n, 0.25, 0.61, 220, (g, W, H) => { plate(g, W, H, GREEN, WHITE, 0.8, 2.5); text(g, 'MILE', W / 2, 11, 6.2, { max: W - 5 }); String(n).split('').forEach((c, i) => text(g, c, W / 2, 26 + i * 18, 13)); }),
    // an electronic board: words in amber lamps on black (it is lit by day as well)
    led: (lines, w = 5.4, h = 1.7) => { const a = SHEET.print('led' + lines.join('|') + w, w, h, 92, (g, W, H) => { round(g, 0, 0, W, H, 6); g.fillStyle = '#0b0b0b'; g.fill(); g.fillStyle = '#050505'; g.fillRect(14, 12, W - 28, H - 24); const cap = Math.min(34, (H - 40) / lines.length * 0.62); lines.forEach((s, i) => text(g, s, W / 2, H * (i + 0.5) / lines.length * 0.86 + H * 0.07, cap, { c: '#ffae22', w: 800, max: W - 44 })); g.fillStyle = 'rgba(0,0,0,0.62)'; for (let x = 14; x < W - 14; x += 3.6) g.fillRect(x, 12, 1.1, H - 24); for (let y = 12; y < H - 12; y += 3.6) g.fillRect(14, y, W - 28, 1.1); }); a.own = 3; return a; }
  };
  class Boards {                  // the boards that have been put up: quads of the sheet. k: 0 the front of one, 1 its back, 2 a front with lamps of its own, 3 one that is made of lamps
    constructor() { this.p = []; this.u = []; this.n = []; this.k = []; }
    add(x, y, z, h, w, hh, uv, k = 0) {
      const n = fwd(h), r = [-Math.cos(h * D2R), Math.sin(h * D2R)], q = (s, t) => [x + r[0] * s * w / 2, y + t * hh, z + r[1] * s * w / 2], A = q(-1, 0), B = q(1, 0), E = q(1, 1), F = q(-1, 1), [u0, v0, u1, v1] = uv;
      for (const [P, u, v] of [[A, u0, v0], [E, u1, v1], [B, u1, v0], [A, u0, v0], [F, u0, v1], [E, u1, v1]]) { this.p.push(...P); this.u.push(u, v); this.n.push(n[0], 0, n[1]); this.k.push(k); }
    }
    geom() { const g = new THREE.BufferGeometry(); for (const [n, a, s] of [['position', this.p, 3], ['uv', this.u, 2], ['normal', this.n, 3], ['aK', this.k, 1]]) g.setAttribute(n, new THREE.Float32BufferAttribute(a, s)); return g; }
  }
  // They send the light of headlamps straight back to the driver, those overhead as well, and can still be read a little after dark
  const signMat = () => once('sign', () => {
    const m = coverMat(std({ map: SHEET.tex, roughness: 0.72, metalness: 0, emissive: 0x000000 })), U = { uSelf: { value: new THREE.Vector2(0, 0) } }; m.onBeforeCompile = sh => {
      withGU(sh); Object.assign(sh.uniforms, U); sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nattribute float aK; varying float vK;').replace('#include <begin_vertex>', '#include <begin_vertex>\n vK = aK;');
      sh.fragmentShader = sh.fragmentShader.replace('#include <common>', '#include <common>\nvarying float vK; uniform vec2 uSelf; vec3 gInk; float gBk;')
        .replace('#include <map_fragment>', 'vec4 tk = texture2D( map, vUv ); tk.rgb /= max( tk.a, 0.06 ); gInk = mapTexelToLinear( vec4( min( tk.rgb, 1.0 ), 1.0 ) ).rgb; gBk = step( 0.5, vK ) * step( vK, 1.5 ); diffuseColor.rgb = mix( gInk * ( vK > 2.5 ? 0.3 : 1.0 ), vec3( 0.36, 0.38, 0.40 ), gBk ); diffuseColor.a = clamp( ( tk.a - 0.5 ) / max( fwidth( tk.a ), 0.08 ) + 0.5, 0.0, 1.0 );')
        .replace('#include <roughnessmap_fragment>', 'float roughnessFactor = mix( roughness, 0.5, gBk );').replace('#include <metalnessmap_fragment>', 'float metalnessFactor = 0.6 * gBk;')
        .replace('#include <emissivemap_fragment>', '#include <emissivemap_fragment>\n if ( gBk < 0.5 ) { if ( vK > 2.5 ) totalEmissiveRadiance += gInk * gInk * 5.0; else { totalEmissiveRadiance += gInk * ( vK > 1.5 ? uSelf.y : uSelf.x ); if ( uHeadP.w > 0.0 ) { vec3 q = cameraPosition - vViewPosition * mat3( viewMatrix ) - uHeadP.xyz; float d = length( q ), z = dot( q, uHeadD.xyz ), s = length( q.xz - uHeadD.xz * z ) / max( z, 0.1 ); totalEmissiveRadiance += gInk * uHeadP.w * 0.62 * step( 0.0, z ) * exp( - s * s * 5.0 ) * smoothstep( 2.0, 8.0, d ) * smoothstep( 260.0, 60.0, d ); } } }');
    }; m.customProgramCacheKey = () => 'roadsign'; night(t => U.uSelf.value.set(t.night >= 1 ? 0.10 : t.night > 0 ? 0.05 : 0, t.night >= 1 ? 0.75 : t.night > 0 ? 0.35 : 0)); return m;
  });
  // A board from art (or print) that looks along the heading h (degrees), the middle of its lower edge at x, y, z. o: w: how wide (it keeps its shape), lit: it has lamps of its own, bare: with nothing to be seen from behind
  function board(k, x, y, z, h, a, o = {}) { const w = o.w || a.w, hh = a.h * w / a.w, n = fwd(h), K = kit(k), [u0, v0, u1, v1] = a.uv; K.Q.add(x + n[0] * 0.012, y, z + n[1] * 0.012, h, w, hh, a.uv, a.own || (o.lit ? 2 : 0)); if (!o.bare) K.Q.add(x - n[0] * 0.012, y, z - n[1] * 0.012, h + 180, w, hh, [u1, v0, u0, v1], 1); return hh; }
  // Boards on posts beside a road, at s, d of it, for those who drive with it (dir 1) or against it (dir -1). list: one of art, or several, the lowest first. o: y: how high the lowest edge is above the ground there (2.13 m), up: how high the ground is above the road (CURB),
  // posts: how many (2 for wide ones), wood: of timber, turn: so many degrees away from the road, w: how wide the boards are
  function post(k, L, s, d, dir, list, o = {}) {
    const [x, y0, z, hr] = spot(L, s, d, o.up === undefined ? CURB : o.up), h = hr / D2R + (dir > 0 ? 180 : 0) + (o.turn === undefined ? 4 * dir * Math.sign(d || 1) : o.turn), A = Array.isArray(list) ? list : [list], w = Math.max(...A.map(a => o.w || a.w)), n = o.posts || (w > 1.3 ? 2 : 1), f = fwd(h), r = rightOf(h), b = kit(k); let y = y0 + (o.y || 2.13); const y1 = y;
    const g = w > 1.3 ? 0.13 : 0.07; for (const a of A) y += board(k, x + f[0] * g, y, z + f[1] * g, h, a, o) + 0.02;      // (g: a little way off its post)
    const H = y - y0 - 0.06, D = w > 2.4 ? b.S : b.D;
    for (let i = 0; i < n; i++) { const e = n > 1 ? (i / (n - 1) - 0.5) * w * 0.62 : 0, px = x + r[0] * e, pz = z + r[1] * e; if (o.wood) D.as('wood').box(px, y0 + H / 2 - 0.1, pz, w > 1.3 ? 0.14 : 0.09, H + 0.2, w > 1.3 ? 0.14 : 0.09, h * D2R, col(0x75624b)); else { D.as('steel', 0.5).box(px, y0 + H / 2 - 0.1, pz, w > 1.3 ? 0.09 : 0.052, H + 0.2, w > 1.3 ? 0.09 : 0.052, h * D2R, col(0x969b9e)); if (w <= 1.3) D.box(px, y0 + 0.12, pz, 0.066, 0.30, 0.066, h * D2R, col(0x7d8285)); } }
    if (w > 1.3) for (const t of [0.2, 0.8]) D.as('steel', 0.5).box(x + f[0] * 0.02, y1 + (y - y1) * t, z + f[1] * 0.02, w * 0.9, 0.06, 0.03, h * D2R, col(0x8a8f92)); return y;
  }
  // Names of streets on a pole at x, z, the ground at y: list [[name, the heading the street runs along], ...]
  function blades(k, x, y, z, list) { const b = kit(k); b.D.as('steel', 0.5).cyl(x, y - 0.1, z, 0.03, 2.84, col(0x9aa0a3)); let yy = y + 2.75; list.forEach(([name, h]) => { b.D.as('steel', 0.5).box(x, yy, z, 0.05, 0.07, 0.05, h * D2R, col(0x6b7074)); for (const q of [90, 270]) board(k, x, yy, z, h + q, art.blade(name), { bare: true }); yy += art.blade(name).h + 0.03; }); }
  // A bridge of steel over a road for signs, at s of it. o: a, b: the d of its two posts (only a: a mast at one side whose arm reaches to d = o.reach); room: how much there is under the boards (5.5 m); up: how high the ground under the posts is above the road;
  // boards: [{ art, d: its middle, dir: 1 for those who drive with the road, -1 against it, w, lit }]
  function gantry(k, L, s, o) {
    const b = kit(k), room = o.room || 5.5, hs = o.boards.map(q => q.art.h * (q.w || q.art.w) / q.art.w), tall = Math.max(...hs), yb = room + Math.max(1.0, Math.min(tall, 3) * 0.5), [, y0, , hr] = spot(L, s, 0), h = hr / D2R, f = fwd(h), r = rightOf(h), gray = col(0x868b8a), dark = col(0x6e7372), at = (d, u, v = 0) => { const p = spot(L, s, 0); return [p[0] + r[0] * d + f[0] * v, p[1] + u, p[2] + r[1] * d + f[1] * v]; };
    const strap = (d, u, w, hh, c, v) => { const e = v > 0 ? w / 2 : -w / 2; b.D.quad(at(d + e, u - hh / 2, v), at(d - e, u - hh / 2, v), at(d - e, u + hh / 2, v), at(d + e, u + hh / 2, v), c); };      // (flat, to be seen from behind only: the sides of something thicker, seen edge on, would show through the board)
    const d0 = o.a, d1 = o.b === undefined ? o.reach : o.b, P = o.b === undefined ? [o.a] : [o.a, o.b], up = o.up || 0; b.S.as('pmetal', 0.46);
    for (const d of P) { const q = at(d, (yb + 0.24 + up) / 2), c = at(d, up + 0.05), e = at(d, yb), m = at(d, up - 0.25); b.S.rbox(q[0], q[1], q[2], 0.44, yb + 0.24 - up, 0.52, hr, gray, 0.05); b.S.box(c[0], c[1], c[2], 0.78, 0.07, 0.86, hr, dark); b.S.as('conc').box(m[0], m[1], m[2], 1.1, 0.56, 1.1, hr, col(0xb9b5aa)); b.S.as('pmetal', 0.46); b.S.rbox(e[0], e[1], e[2], 0.52, 0.62, 0.60, hr, gray, 0.04); for (const [i, j] of [[1, 1], [1, -1], [-1, 1], [-1, -1]]) { const t = at(d + i * 0.31, up + 0.13, j * 0.35); b.D.as('steel').cyl(t[0], t[1] - 0.05, t[2], 0.022, 0.13, col(0x8c9196)); } }
    const mid = at((d0 + d1) / 2, yb), len = Math.abs(d1 - d0); b.S.rbox(mid[0], mid[1], mid[2], len, 0.46, 0.46, hr, gray, 0.05); for (let e = 6; e < len - 3; e += 6) { const d = Math.min(d0, d1) + e, t = at(d, yb); if (!o.boards.some(q => Math.abs(q.d - d) < (q.w || q.art.w) / 2 + 0.4)) b.S.box(t[0], t[1], t[2], 0.05, 0.58, 0.58, hr, dark); }
    o.boards.forEach((q, i) => { const w = q.w || q.art.w, hh = hs[i], v = -0.44 * (q.dir || 1), yy = room + (tall - hh) * (q.top ? 1 : 0), p = at(q.d, yy, v), n = Math.max(2, Math.round(w / 1.5)); board(k, p[0], p[1], p[2], h + ((q.dir || 1) > 0 ? 180 : 0), q.art, { w, lit: q.lit }); b.D.as('steel', 0.55); for (let j = 0; j < n; j++) { strap(q.d + ((j + 0.5) / n - 0.5) * w, yy + hh / 2, 0.08, hh + 0.1, col(0x9ba1a3), v * 0.90); } for (const y of [-0.16, 0.16]) strap(q.d, yb + y, w * 0.86, 0.06, gray, v * 0.86); });
  }

  // ----------------------------------------------------------------------------- the batches: S solid things, D small ones, which are not drawn from afar, W wires, V what can be seen through, E what lights up after dark, Q boards, T what lies flat on the road
  const kit = k => k.kit || (k.kit = { S: new PB('paint'), D: new PB('paint'), W: new PB('wire'), V: new PB('mesh'), E: new PB('paint'), Q: new Boards(), T: new QB(), halos: [], eyes: [], pools: [] });
  const solid = () => once('solid', () => solidMat()), see = () => once('see', () => solidMat({ see: true })), wire = () => once('wire', () => wireMat());
  const glow = () => once('glow', () => {      // lit in its own color, as the lamps in a town are (50_props.js)
    const m = std({ vertexColors: true, roughness: 0.35, emissive: 0xffe6b8, emissiveIntensity: 0, side: DS }); m.onBeforeCompile = sh => { withGU(sh); sh.fragmentShader = sh.fragmentShader.replace('#include <emissivemap_fragment>', '#include <emissivemap_fragment>\n totalEmissiveRadiance *= vColor * 1.12;'); }; m.customProgramCacheKey = () => 'roadglow';
    night(t => { m.emissiveIntensity = t.night >= 1 ? 3.2 : t.night > 0 ? 1.6 : 0; }); litWave(m, { flash: 1.3 }); return m;
  });
  const soft = () => once('soft', () => { const c = mkCanvas(128, 128), g = c.getContext('2d'), q = g.createRadialGradient(64, 64, 0, 64, 64, 64); q.addColorStop(0, 'rgba(255,255,255,0.9)'); q.addColorStop(0.25, 'rgba(255,255,255,0.5)'); q.addColorStop(0.6, 'rgba(255,255,255,0.14)'); q.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = q; g.fillRect(0, 0, 128, 128); return new THREE.CanvasTexture(c); });
  const decal = () => once('decal', () => std({ map: DECAL.map, normalMap: DECAL.nrm, roughnessMap: DECAL.orm, metalnessMap: DECAL.orm, roughness: 1, metalness: 1, transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -3, polygonOffsetUnits: -3, side: DS }));
  function done(k) {
    const K = k.kit; if (!K) return; k.kit = null; const q = o => Object.assign({ parent: k.G }, k.sq ? { sq: k.sq } : {}, o), big = k.cell || 220;
    K.S.mesh(solid(), q({ cell: big })); K.D.mesh(solid(), q({ cell: big * 0.7, far: 230, small: true })); K.W.mesh(wire(), q({ cell: big * 1.5, far: 420, order: 1, cast: false })); K.V.mesh(see(), q({ cell: big, far: 340, cast: false })); K.E.mesh(glow(), q({ cell: big * 2, cast: false }));
    if (K.Q.p.length) { const g = K.Q.geom(); SHEET.fresh(); if (k.sq) bySquare(g, signMat(), q({ cell: big * 1.5, far: 620 })); else k.G.add(new THREE.Mesh(g, signMat())); } K.T.mesh(decal(), { parent: k.G, order: 2 });
    if (K.halos.length) { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(K.halos, 3)); const m = new THREE.Points(g, once('halo', () => { const a = new THREE.PointsMaterial({ ...ADDED, map: soft(), size: 1.7, sizeAttenuation: true, fog: false, color: 0xffe2b4 }); litWave(a, { alpha: true }); night(t => { a.opacity = t.night >= 1 ? 0.42 : 0.2; }); return a; })); m.frustumCulled = false; k.G.add(m); night(t => { m.visible = t.night > 0; }); }
    if (K.pools.length) { const m = new THREE.Mesh(flats(K.pools), once('pool', () => { const a = new THREE.MeshBasicMaterial({ ...ADDED, map: soft(), fog: false, opacity: 0, polygonOffset: true, polygonOffsetFactor: -3, polygonOffsetUnits: -3, color: 0xffb873, side: DS }); night(t => { a.opacity = t.night >= 1 ? 0.26 : t.night > 0 ? 0.07 : 0; }); return a; })); m.renderOrder = 3; k.G.add(m); night(t => { m.visible = t.night > 0; }); }
    if (K.eyes.length) k.G.add(eyesOf(K.eyes));
  }
  function flats(L) { const p = [], u = [], i = []; L.forEach((q, n) => { const f = fwd(q[3]), r = rightOf(q[3]); for (const [s, t] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) { p.push(q[0] + r[0] * s * q[4] + f[0] * t * q[5], q[1], q[2] + r[1] * s * q[4] + f[1] * t * q[5]); u.push((s + 1) / 2, (t + 1) / 2); } i.push(n * 4, n * 4 + 2, n * 4 + 1, n * 4, n * 4 + 3, n * 4 + 2); }); const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(u, 2)); g.setIndex(i); return g; }      // lying on the ground: [x, y, z, heading, half as wide, half as long]
  // A picture of 16_decals.js (DECAL.uv) on a road or a line, its middle at s, d, w wide and l long; back: it is to be read by those who come the other way
  function mark(k, L, s, d, w, l, uv, back = false, up = 0.013) { const t = back ? -1 : 1, n = Math.max(1, Math.ceil(l / 1.6)), P = (i, j) => spot(L, s + t * (i / n - 0.5) * l, d + t * j * w / 2, up), [u0, v0, u1, v1] = uv; for (let i = 0; i < n; i++) kit(k).T.quad(P(i, -1), P(i, 1), P(i + 1, 1), P(i + 1, -1), [u0, v0 + (v1 - v0) * i / n, u1, v0 + (v1 - v0) * (i + 1) / n], [0, 1, 0]); }

  // ----------------------------------------------------------------------------- a cross section drawn along a line
  // outline: [[across, up], ...], across to the right of the line. What shows of it is on the left of the way from each point to the next, seen along the line (a curb on the right of a road: [[0, 0], [0.02, 0.14], [0.15, 0.15]];
  // something with a top and two sides: up its left side, over the top and down the right). color: a color, or (part of the outline, s) -> one, or nothing where there is none.
  // o: from, to: between which meters of the line; side: -1 turns it over, for the other side of a road; loop: the outline closes on itself; ends: closed off at both ends, or [at the first, at the last]; d, up: shifted that much to the right, and up (a number, or s -> number); k: s -> how much of its height it has there
  function sweep(pb, line, outline, color, o = {}) {
    const W = way(line), R = rings(W, o), sd = o.side || 1, P = outline, n = P.length, m = o.loop ? n : n - 1, c0 = typeof color === 'function' ? color : () => color, N = [], grain = pb.ax; if (R.length < 2 || R[R.length - 1].s - R[0].s < 0.01) return;
    for (let k = 0; k < m; k++) { const a = P[k], b = P[(k + 1) % n], x = b[0] - a[0], y = b[1] - a[1], l = Math.hypot(x, y) || 1; N.push([-y / l, x / l]); }
    const nor = (k, end) => { const j = end ? k + 1 : k - 1, q = N[o.loop ? (j + m) % m : j], p = N[k]; if (!q || p[0] * q[0] + p[1] * q[1] < 0.75) return p; const x = p[0] + q[0], y = p[1] + q[1], l = Math.hypot(x, y) || 1; return [x / l, y / l]; };      // (rounded over into its neighbor where the two hardly bend)
    const B = R.map(q => ({ q, d: val(o.d, q.s), up: val(o.up, q.s), k: o.k ? val(o.k, q.s) : 1, ax: 1 + Math.round((((q.h / Math.PI) % 1 + 1) % 1) * 253) })), at = (b, p) => { const a = p[0] * sd + b.d; return [b.q.x + b.q.f1 * a, b.q.y + b.up + p[1] * b.k, b.q.z - b.q.f0 * a]; };
    const dir = (b, v) => { const u = v[0] * sd, w = v[1], x = b.q.f1 * u - b.q.f0 * b.q.g * w, z = -b.q.f0 * u - b.q.f1 * b.q.g * w, l = Math.hypot(x, w, z) || 1; return [x / l, w / l, z / l]; };
    for (let k = 0; k < m; k++) {
      const a = P[k], e = P[(k + 1) % n], na = nor(k, 0), ne = nor(k, 1); let last = -1, turn = 0;
      B.forEach((b, i) => {
        const c = c0(k, b.q.s); if (!c && c !== 0) { last = -1; return; } const h = hue(c), p = at(b, a), q = at(b, e), u = dir(b, na), v = dir(b, ne); pb.ax = b.ax; const j = pb.corner(p[0], p[1], p[2], u[0], u[1], u[2], h); pb.corner(q[0], q[1], q[2], v[0], v[1], v[2], h);
        if (last >= 0) { if (!turn) { const l = B[i - 1]; turn = facing([at(l, a), u], [at(l, e), u], [q, u]) || facing([at(l, a), u], [q, u], [p, u]); } if (turn > 0) { pb.face(last, last + 1, j + 1); pb.face(last, j + 1, j); } else { pb.face(last, j + 1, last + 1); pb.face(last, j, j + 1); } } last = j;
      });
    }
    const E = o.ends === true ? [1, 1] : o.ends || [0, 0]; for (const i of [0, 1]) if (E[i]) {
      const b = B[i ? B.length - 1 : 0], c = c0(0, b.q.s) || c0(1, b.q.s); if (!c) continue; const f = i ? 1 : -1, u = [b.q.f0 * f, 0, b.q.f1 * f], V = P.map(p => [at(b, p), u]); pb.ax = b.ax; for (const t of THREE.ShapeUtils.triangulateShape(P.map(p => new THREE.Vector2(p[0], p[1])), [])) pb.turned(V[t[0]], V[t[1]], V[t[2]], hue(c)); }
    pb.ax = grain;
  }
  // Outlines to draw with it. The first two stand on the line itself and show on both sides; the others are for the right side of a road, with the line where a car would touch them
  const OUT = {
    half: [[0, -0.03], [0.150, 1.02], [0.175, 1.045], [0.42, 1.045], [0.44, 1.025], [0.44, 0.85]],      // one side of a wide barrier: two of them stand back to back, with what fills the gap between them
    single: [[-0.305, 0], [-0.128, 1.045], [-0.10, 1.07], [0.10, 1.07], [0.128, 1.045], [0.305, 0]],      // a concrete barrier with straight slanting sides
    jersey: [[-0.30, 0], [-0.30, 0.075], [-0.175, 0.33], [-0.090, 0.79], [-0.065, 0.815], [0.065, 0.815], [0.090, 0.79], [0.175, 0.33], [0.30, 0.075], [0.30, 0]],
    curb: [[0, -0.05], [0, 0.100], [0.012, 0.127], [0.036, 0.140], [0.152, 0.142]],
    parapet: [[0, -0.03], [0, 0.075], [0.125, 0.33], [0.168, 0.79], [0.190, 0.815], [0.40, 0.815], [0.42, 0.795], [0.42, -0.45]],      // the wall along a bridge
    low: [[0, -0.1], [0, 0.43], [0.02, 0.45], [0.28, 0.45], [0.30, 0.43], [0.30, -0.3]],      // a wall as high as a knee
    wbeam: [[0.045, -0.160], [0.012, -0.150], [0, -0.125], [0, -0.090], [0.055, -0.035], [0.083, -0.010], [0.083, 0.010], [0.055, 0.035], [0, 0.090], [0, 0.125], [0.012, 0.150], [0.045, 0.160]]      // the beam of a guard rail, from its middle
  };
  const CONC = 0xbdb9ae, STEEL = 0x9aa0a4, DARK = 0x3a3d41, SPAN = (W, o) => [Math.max(0, o.from || 0), Math.min(W.len, o.to === undefined ? W.len : o.to)];
  // A concrete barrier or wall along a line. o: as for sweep, and kind: one of OUT; joint: a groove every so many meters (6; 0: none)
  function wall(k, line, o = {}) {
    const b = kit(k), [a, e] = SPAN(way(line), o), J = o.joint === undefined ? 6 : o.joint, S = OUT[o.kind || 'single'], c = o.color || CONC, E = o.ends === true ? [1, 1] : o.ends || [0, 0]; b.S.as('conc'); if (!J) return sweep(b.S, line, S, c, o);
    for (let i = 0, n = Math.max(1, Math.round((e - a) / J)); i < n; i++) sweep(b.S, line, S, c, Object.assign({}, o, { from: a + (e - a) * i / n + (i ? 0.012 : 0), to: a + (e - a) * (i + 1) / n - (i < n - 1 ? 0.012 : 0), ends: [i > 0 || E[0], i < n - 1 || E[1]] }));
  }
  // A guard rail: a steel beam on posts. The line is where a car would touch it, with the traffic to the left of it (side: -1: to the right).
  // o: from, to; wood: posts of timber; both: a beam on either side; ends: what it has at its two ends: 'turn' (bent back and brought down into the ground), 'head' (a striped head that takes a car's blow), 'none' (it goes on into something else); eye: the color of its reflectors
  function rail(k, line, o = {}) {
    const b = kit(k), W = way(line), sd = o.side || 1, [a, e] = SPAN(W, o), E = o.ends || ['turn', 'turn'], LT = Math.min(7.6, (e - a) * 0.45), y0 = o.h || 0.55, bent = E[0] === 'turn' || E[1] === 'turn';
    const off = s => { const u = E[0] === 'turn' ? clamp(1 - (s - a) / LT, 0, 1) : 0, v = E[1] === 'turn' ? clamp(1 - (e - s) / LT, 0, 1) : 0, t = Math.max(u, v); return [0.55 * t * t, t * t * (3 - 2 * t) * (y0 - 0.02)]; };      // (how far back, and how far down)
    let L2 = line, s0 = 0; if (bent) { const T = []; for (let s = a; s < e - 0.05; s += s < a + LT || s > e - LT - 1 ? 0.95 : 4) T.push(s); T.push(e); L2 = T.map(s => spot(line, s).slice(0, 3)); s0 = a; }      // (points close together at both ends, where the rail bends away)
    b.S.as('steel', 0.5); for (const q of o.both ? [[1, 0], [-1, 0.30]] : [[1, 0]]) sweep(b.S, L2, OUT.wbeam, STEEL, { from: bent ? 0 : a, to: bent ? undefined : e, side: sd * q[0], d: s => sd * (off(s + s0)[0] + q[1]), up: s => y0 - off(s + s0)[1], most: 12 });
    for (let i = 0, n = Math.max(1, Math.round((e - a) / 1.905)); i <= n; i++) {
      const s = a + (e - a) * i / n, f = off(s), y = y0 - f[1]; if (y < 0.22) continue; const p = W.at(s, {}), at = (d, u) => [p.x + p.f1 * d * sd, p.y + u, p.z - p.f0 * d * sd], hh = y + 0.17, back = o.both ? 0.15 : 0.31, q = at(f[0] + back, (hh - 0.3) / 2), t = at(f[0] + (o.both ? 0.15 : 0.155), y);
      if (o.wood) b.D.as('wood').box(q[0], q[1], q[2], 0.17, hh + 0.3, 0.17, p.h, col(0x6f5d48)); else { b.D.as('steel', 0.6).box(q[0], q[1], q[2], 0.15, hh + 0.3, 0.010, p.h, col(0x868b8f)); for (const w of [-1, 1]) { const u = at(f[0] + back + w * 0.07, (hh - 0.3) / 2); b.D.box(u[0], u[1], u[2], 0.010, hh + 0.3, 0.10, p.h, col(0x8f9498)); } }
      b.D.as('wood').box(t[0], t[1], t[2], o.both ? 0.13 : 0.145, 0.34, 0.15, p.h, col(0x5f5141)); if (i % 6 === 3) { const u = at(f[0] + 0.05, y + 0.02); eye(k, u[0], u[1], u[2], p.h / D2R, o.eye || 'white', true); }
    }
    for (const i of [0, 1]) if (E[i] === 'head') { const p = W.at(i ? e : a, {}), m = i ? 1 : -1, at = (d, u, v) => [p.x + p.f1 * d * sd + p.f0 * v * m, p.y + u, p.z - p.f0 * d * sd + p.f1 * v * m], q = at(0.10, y0, 0.16), f = at(0.10, y0 - 0.23, 0.325); b.S.as('pmetal').rbox(q[0], q[1], q[2], 0.30, 0.46, 0.30, p.h, col(0x8c9196), 0.02); board(k, f[0], f[1], f[2], p.h / D2R + (i ? 0 : 180), art.stripes(sd * m, 0.30, 0.46), { bare: true }); }
  }
  // A light railing, such as at the back of a sidewalk: posts with thin rails between them. o: from, to; h: how high (0.95 m); gap: from post to post (2 m); rails: how high each rail is; color; bars: upright bars between them as well; base: how high above the line it stands
  function fence(k, line, o = {}) {
    const b = kit(k), W = way(line), [a, e] = SPAN(W, o), H = o.h || 0.95, n = Math.max(1, Math.round((e - a) / (o.gap || 2))), c = col(o.color === undefined ? 0x363c41 : o.color), y0 = o.base || 0; if (e - a < 0.3) return; b.D.as('pmetal', 0.45);
    for (let i = 0; i <= n; i++) { const p = W.at(a + (e - a) * i / n, {}); b.D.box(p.x, p.y + y0 + H / 2 - 0.05, p.z, 0.05, H + 0.1, 0.05, p.h, c); b.D.box(p.x, p.y + y0 + 0.006, p.z, 0.13, 0.014, 0.13, p.h, c); b.D.box(p.x, p.y + y0 + H + 0.01, p.z, 0.062, 0.02, 0.062, p.h, c); }
    const R = rings(W, { from: a, to: e, most: 12 }); for (const h of o.rails || [H - 0.03, H * 0.52]) b.W.wire(R.map(q => [q.x, q.y + y0 + h, q.z]), h > H * 0.8 ? 0.021 : 0.014, c, 5, 0.35);
    if (o.bars) { b.V.as('bars'); for (let i = 1; i < R.length; i++) { const p = R[i - 1], q = R[i]; b.V.quad([p.x, p.y + y0 + 0.09, p.z], [q.x, q.y + y0 + 0.09, q.z], [q.x, q.y + y0 + H - 0.04, q.z], [p.x, p.y + y0 + H - 0.04, p.z], c); } }
  }

  // ----------------------------------------------------------------------------- street lamps
  // A tall lamp at x, y, z, its arm reaching out over the road along the heading h (degrees). o: arm: how far (2.62 m), H: how high the light is (9 m), two: an arm on either side, pool: it throws a pool of light on what lies at the height y + pool
  // (the roads between the towns have their lamps in the light map: 24_light.js. Only a lamp that is not in there needs a pool)
  function lamp(k, x, y, z, h, o = {}) {
    const b = kit(k), H = o.H || 9, arm = o.arm || 2.62, w = H / 9, ry = h * D2R, steel = col(0x8c9196), dark = col(DARK), f = fwd(h), r = rightOf(h), A = (d, u, v) => [x + r[0] * d + f[0] * v, y + u, z + r[1] * d + f[1] * v], S = b.S, D = b.D;
    S.as('pmetal').turn(x, y, z, [[0.20 * w, 0], [0.20 * w, 0.025], [0.15 * w, 0.05], [0.135 * w, 0.42], [0.098 * w, 0.47]], dark, 10, ry); S.as('steel').turn(x, y, z, [[0.098 * w, 0.44], [0.062 * w, H - 0.95]], steel, 10); const n = A(0, 0.85, 0.092 * w); D.as('pmetal').box(n[0], n[1], n[2], 0.10, 0.24, 0.02, ry, col(0x767b80));
    for (const s of o.two ? [1, -1] : [1]) {
      const q = (u, v) => A(0, H + u, v * s), L = q(-0.045, arm), N = q(-0.02, arm - 0.40), E = q(-0.105, arm), V = q(0, arm + 0.24); S.as('steel').pipe([q(-0.85, 0), q(-0.35, 0), q(-0.13, 0.14), q(-0.02, 0.18 * arm), q(0.02, 0.46 * arm), q(0, 0.88 * arm)], [0.062, 0.058, 0.053, 0.047, 0.041, 0.036].map(c => c * w), steel, 8);
      S.as('pmetal').rbox(L[0], L[1], L[2], 0.31, 0.10, 0.74, ry, col(0x6e7378), 0.035); S.rbox(N[0], N[1], N[2], 0.13, 0.09, 0.24, ry, dark, 0.02); D.as('pmetal'); for (let i = 0; i < 6; i++) { const c = q(0.02, arm - 0.24 + i * 0.095); D.box(c[0], c[1], c[2], 0.25, 0.035, 0.014, ry, col(0x5b6065)); } D.cyl(V[0], V[1], V[2], 0.038, 0.07, dark);
      b.E.box(E[0], E[1], E[2], 0.24, 0.02, 0.56, ry, col(0xf4f4ee)); b.halos.push(E[0], E[1] - 0.045, E[2]); if (o.pool !== undefined) { const g = A(0, 0.03 + o.pool, arm * s); b.pools.push([g[0], g[1], g[2], h, 13, 11]); }
    }
  }

  // ----------------------------------------------------------------------------- reflectors
  // Nothing by day; in the light of the player's headlamps they shine, all along the road. facing: which way it looks (degrees; the light has to come from there), color: 'white', 'yellow' or 'red'; both: it looks the other way too
  function eye(k, x, y, z, facing, color = 'white', both = false) { kit(k).eyes.push([x, y, z, facing, color, both]); }
  const EYE = { value: new THREE.Vector3() };      // (where the camera is: three.js tells only lit materials, not dots. Without it their size does not grow as one drives up to them)
  function eyesOf(L) {
    const g = new THREE.BufferGeometry(), K = { white: [1.0, 0.97, 0.90], yellow: [1.0, 0.62, 0.10], red: [1.0, 0.05, 0.03] }, put = (n, k, f) => g.setAttribute(n, new THREE.Float32BufferAttribute(L.flatMap(f), k)); put('position', 3, q => q.slice(0, 3)); put('aC', 3, q => K[q[4]] || K.white); put('aF', 3, q => [...fwd(q[3]), q[5] ? 1 : 0]);
    const m = new THREE.Points(g, once('eyes', () => {
      const a = new THREE.PointsMaterial({ ...ADDED, map: soft(), size: 1, sizeAttenuation: false, fog: false, toneMapped: false }); a.onBeforeCompile = sh => {
        withGU(sh); sh.uniforms.cameraPosition = EYE; sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nattribute vec3 aC, aF; uniform vec4 uHeadP, uHeadD; uniform vec3 uPx; varying vec3 vEC;')
          .replace(/void main\(\) *\{/, 'void main() {\n vec3 wp = ( modelMatrix * vec4( position, 1.0 ) ).xyz, hv = wp - uHeadP.xyz, wf = normalize( ( modelMatrix * vec4( aF.x, 0.0, aF.y, 0.0 ) ).xyz ); float hd = max( length( hv ), 0.5 ), hz = dot( hv, uHeadD.xyz ), hs = length( hv.xz - uHeadD.xz * hz ) / max( hz, 0.5 ), fc = - dot( normalize( hv ), wf ); if ( aF.z > 0.5 ) fc = abs( fc );\n float eq = step( 0.0, hz ) * uHeadP.w * smoothstep( 0.05, 0.40, fc ) * exp( - hs * hs * 6.0 ) * smoothstep( 260.0, 90.0, hd ) * smoothstep( 1.5, 5.0, hd ); vEC = aC * eq * ( 0.35 + 24.0 / ( 14.0 + hd ) );')
          .replace('gl_PointSize = size;', 'float ed = max( length( cameraPosition - wp ), 0.1 ); gl_PointSize = clamp( 0.17 * uPx.y / ed, 2.2, 26.0 ) * step( 0.004, eq ); if ( eq < 0.004 ) gl_Position = vec4( 2.0, 2.0, 2.0, 1.0 );');
        sh.fragmentShader = sh.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vEC;').replace('#include <map_particle_fragment>', '#include <map_particle_fragment>\n diffuseColor.rgb = vEC;');
      }; a.customProgramCacheKey = () => 'roadeyes'; return a;
    })); m.onBeforeRender = (r, s, cam) => { EYE.value.setFromMatrixPosition(cam.matrixWorld); }; m.frustumCulled = false; m.renderOrder = 4; return m;
  }
  // Markers let into the surface along a road or a line, d to its right, every step meters (12.2): small, and bright in the headlamps. o: from, to, step, color, back: they look at those who come the other way, both: at either
  function studs(k, L, d, o = {}) { const D = kit(k).D; for (let s = o.from || 0, e = o.to === undefined ? L.X ? L.S : way(L).len : o.to; s <= e; s += o.step || 12.2) { const p = spot(L, s, val(d, s)); D.as('gloss').box(p[0], p[1] + 0.012, p[2], 0.10, 0.022, 0.085, p[3], col(o.color === 'yellow' ? 0xc98f1c : 0xcfd0cb)); eye(k, p[0], p[1] + 0.05, p[2], p[3] / D2R + (o.back ? 0 : 180), o.color || 'white', o.both); } }
  // Posts of white plastic with a reflector, at the edge of a road: out where there are no lamps they show how it runs
  function delineator(k, x, y, z, facing, color = 'white', both = false) { const D = kit(k).D, f = fwd(facing); D.as('matte', 0.6).box(x, y + 0.56, z, 0.095, 1.16, 0.028, facing * D2R, col(0xe9e9e2)); D.as('gloss').box(x + f[0] * 0.017, y + 1.02, z + f[1] * 0.017, 0.075, 0.13, 0.006, facing * D2R, col(color === 'yellow' ? 0xd49a20 : color === 'red' ? 0xa8242a : 0xdadbd6)); eye(k, x + f[0] * 0.03, y + 1.02, z + f[1] * 0.03, facing, color, both); }

  // ----------------------------------------------------------------------------- the surface of a road
  // The material knows of every dot how far across and how far along the road it lies, and how far from there its two edges are (aRd: d, s, left, right)
  const ROAD_PARS = 'varying vec4 vRd; uniform vec4 uRum; uniform vec4 uSlab; float cln( float x, float h, float w ) { return clamp( ( h - abs( x ) ) / w + 0.5, 0.0, 1.0 ) * min( 1.0, 2.0 * h / w ); }';
  const ROAD_EXTRA = {
    // laid in long runs, none quite the color of the next; grit and dust along the edges; grooves milled into the shoulder that make a tire hum (uRum: how far out on the left and on the right, from where to where)
    asphalt: `
 { float td = vRd.x, ts = vRd.y, wd = fwidth( td ) + 1e-4, ws = fwidth( ts ) + 1e-4, ed = min( vRd.z, vRd.w ); vec4 k0 = texture2D( tNoise, vec2( td * 0.045 + 0.11, ts * 0.0011 ) ), k1 = texture2D( tNoise, vec2( td * 0.62, ts * 0.0073 + 0.4 ) );
 diffuseColor.rgb *= 0.90 + 0.20 * k0.r; diffuseColor.rgb *= 1.0 + 0.10 * ( k1.r - 0.5 );
 float dust = exp( - max( ed, 0.0 ) * 1.9 ) * ( 0.25 + 0.75 * k1.g ); diffuseColor.rgb = mix( diffuseColor.rgb, vec3( 0.205, 0.190, 0.165 ), dust * 0.42 );
 if ( uRum.w > uRum.z && ts > uRum.z && ts < uRum.w ) { float rd = td < 0.0 ? td + uRum.x : td - uRum.y, gr = fract( ts / 0.305 ), kr = cln( rd, 0.17, wd ), fr = clamp( 0.10 / ws, 0.0, 1.0 ), gs = smoothstep( 0.05, 0.16, gr ) * smoothstep( 0.62, 0.50, gr ); diffuseColor.rgb *= 1.0 - kr * mix( 0.20, 0.44 * gs, fr ); gNRA.y = clamp( gNRA.y + kr * fr * ( smoothstep( 0.02, 0.10, gr ) * smoothstep( 0.20, 0.12, gr ) - smoothstep( 0.46, 0.54, gr ) * smoothstep( 0.66, 0.58, gr ) ) * 0.34, 0.0, 1.0 ); } }`,
    // slabs, a sawn joint filled with tar between each and the next (uSlab: how long, how wide, and where across the first joint is)
    concrete: `
 { diffuseColor.rgb = mix( vec3( 0.150, 0.145, 0.132 ), diffuseColor.rgb, 0.55 ); float td = vRd.x, ts = vRd.y, wd = fwidth( td ) + 1e-4, ws = fwidth( ts ) + 1e-4, ed = min( vRd.z, vRd.w ); vec2 sl = vec2( floor( ts / uSlab.x ), floor( ( td - uSlab.z ) / uSlab.y ) ); float hh = fract( sin( dot( sl, vec2( 12.9898, 78.233 ) ) ) * 43758.5453 ); vec4 k1 = texture2D( tNoise, vec2( td * 0.62, ts * 0.0073 + 0.4 ) );
 diffuseColor.rgb *= 0.88 + 0.16 * hh; diffuseColor.rgb *= 1.0 + 0.16 * ( k1.r - 0.5 ); float jt = max( cln( ( fract( ts / uSlab.x + 0.5 ) - 0.5 ) * uSlab.x, 0.007, ws ), cln( ( fract( ( td - uSlab.z ) / uSlab.y + 0.5 ) - 0.5 ) * uSlab.y, 0.007, wd ) ); diffuseColor.rgb *= 1.0 - 0.72 * jt;
 float dust = exp( - max( ed, 0.0 ) * 1.6 ) * ( 0.25 + 0.75 * k1.g ); diffuseColor.rgb = mix( diffuseColor.rgb, vec3( 0.23, 0.215, 0.19 ), dust * 0.40 ); }`
  };
  function roadMat(surf, o = {}) {      // (concrete that has been driven on for years shows its stones, so it is made of the same stuff as asphalt, only lighter)
    const c = surf === 'concrete', m = surfMat('asphalt', Object.assign({ color: c ? new THREE.Color(2.05, 1.98, 1.80) : 0xdcdce0, far: c ? 0.5 : 0.55, wet: c ? 0.8 : 1, side: DS, polygonOffset: true, polygonOffsetFactor: -1, polygonOffsetUnits: -1, vpars: 'attribute vec4 aRd; varying vec4 vRd;', vert: 'vRd = aRd;', pars: ROAD_PARS, extra: ROAD_EXTRA[surf] }, o.mat));
    Object.assign(m.userData.surf, { uRum: { value: new THREE.Vector4(...(o.rumble || [0, 0, 0, 0])) }, uSlab: { value: new THREE.Vector4(...(o.slab || [4.57, 3.66, 0]), 0) } }); return m;
  }
  function deck(parent, line, o) {
    const W = way(line), R = rings(W, { from: o.from, to: o.to, most: o.most || 12, tol: 0.006 }), p = [], n = [], u = [], q = [], ix = [], c = 1 / 2.7, s0 = o.s0 || 0;
    R.forEach((r, i) => { const a = -val(o.left, r.s), b = val(o.right, r.s), y = r.y + val(o.lift, r.s); for (const d of [a, b]) { const x = r.x + r.f1 * d, z = r.z - r.f0 * d; p.push(x, y, z); n.push(0, 1, 0); u.push(x * c, z * c); q.push(d, r.s + s0, d - a, b - d); } if (i) { const k = i * 2; ix.push(k - 2, k + 1, k - 1, k - 2, k, k + 1); } });
    const g = new THREE.BufferGeometry(); for (const [k, a, w] of [['position', p, 3], ['normal', n, 3], ['uv', u, 2], ['aRd', q, 4]]) g.setAttribute(k, new THREE.Float32BufferAttribute(a, w)); g.setIndex(ix); const m = new THREE.Mesh(g, roadMat(o.surf || 'asphalt', o)); m.receiveShadow = true; m.castShadow = !!o.cast; parent.add(m); return m;
  }
  // Flat strips along a line: paint, tar, what the tires leave. add(line, d, w, o): w wide, d to the right of the line (numbers, or s -> number); o: from, to; dash: [on, off]; phase: where the first dash begins; lift; pic: its picture runs along it once in so many meters
  class Tape {
    constructor() { this.p = []; this.u = []; this.o = []; this.i = []; this.n = 0; }
    add(line, d, w, o = {}) {
      const W = way(line), [a, b] = SPAN(W, o), D = o.dash; if (b - a < 0.05) return this; if (D) { for (let s = a + (o.phase || 0); s < b; s += D[0] + D[1]) this.add(line, d, w, Object.assign({}, o, { from: Math.max(a, s), to: Math.min(b, s + D[0]), dash: null })); return this; }
      const move = typeof d === 'function', R = rings(W, { from: a, to: b, most: move || typeof w === 'function' ? 4 : 16 }), M1 = move ? s => { const i = Math.max(a, s - 0.5), j = Math.min(b, s + 0.5); return (d(j) - d(i)) / (j - i); } : () => 0;
      R.forEach((r, i) => { const m = M1(r.s), l = Math.hypot(1, m), e = val(d, r.s), h = val(w, r.s) / 2, x0 = (r.f1 - m * r.f0) / l * h, z0 = (-r.f0 - m * r.f1) / l * h, x = r.x + r.f1 * e, z = r.z - r.f0 * e, y = r.y + val(o.lift, r.s); for (const t of [-1, 1]) { this.p.push(x + x0 * t, y, z + z0 * t); if (o.pic) this.u.push((t + 1) / 2, r.s / o.pic); else this.u.push((x + x0 * t) * 0.5, (z + z0 * t) * 0.5); this.o.push(x0 * t, z0 * t); } if (i) { const k = this.n; this.i.push(k - 2, k + 1, k - 1, k - 2, k, k + 1); } this.n += 2; }); return this;
    }
    seg(a, b, w) { const x = b[0] - a[0], z = b[2] - a[2], L = Math.hypot(x, z); if (L < 1e-4) return this; const nx = z / L * w / 2, nz = -x / L * w / 2, k = this.n; for (const [q, t] of [[a, -1], [a, 1], [b, -1], [b, 1]]) { this.p.push(q[0] + nx * t, q[1], q[2] + nz * t); this.u.push((q[0] + nx * t) * 0.5, (q[2] + nz * t) * 0.5); this.o.push(nx * t, nz * t); } this.i.push(k, k + 3, k + 1, k, k + 2, k + 3); this.n += 4; return this; }      // one straight piece from the point a to the point b
    poly(P) { const k = this.n; for (const p of P) { this.p.push(p[0], p[1], p[2]); this.u.push(p[0] * 0.5, p[2] * 0.5); this.o.push(0, 0); } this.n += P.length; for (const [a, b, c] of THREE.ShapeUtils.triangulateShape(P.map(p => new THREE.Vector2(p[0], p[2])), [])) { const u = P[a], v = P[b], w = P[c]; if ((v[2] - u[2]) * (w[0] - u[0]) - (v[0] - u[0]) * (w[2] - u[2]) > 0) this.i.push(k + a, k + b, k + c); else this.i.push(k + a, k + c, k + b); } return this; }      // a flat shape, its corners in order
    mesh(parent, mat, order) { if (!this.n) return null; const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(this.p, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(this.u, 2)); g.setAttribute('rb', new THREE.Float32BufferAttribute(this.o, 2)); g.setAttribute('normal', new THREE.Float32BufferAttribute(this.p.map((_, i) => i % 3 === 1 ? 1 : 0), 3)); g.setIndex(this.i); const m = new THREE.Mesh(g, mat); m.receiveShadow = true; if (order) m.renderOrder = order; parent.add(m); return m; }
  }
  const paint = c => once('paint' + c, () => paintMat(c === 'yellow' ? 0xe0a512 : 0xf2f2ec)), tar = () => once('tar', () => lineMat({ color: 0x0f0f11, roughness: 0.62, polygonOffsetUnits: -1 })), wear = () => once('wear', () => std({ map: TX.lane, color: 0x050505, transparent: true, opacity: 0.5, depthWrite: false, roughness: 0.7, polygonOffset: true, polygonOffsetFactor: -1, polygonOffsetUnits: -1, side: DS }));
  // A road along a line, with its paint. o: left, right: how far it reaches to either side of the line, both above 0 (a number, or s -> number); surf: 'asphalt' or 'concrete'; marks: [{ d, w: how wide, c: 'white' or 'yellow', dash: [on, off], from, to }]; lift: that much above the line;
  // wear: [d, ...] the middles of the lanes, darkened by the traffic; from, to: between which meters; rumble: [d on the left, d on the right, from, to] strips of grooves in the shoulders; slab: [long, wide, d of the first joint] for concrete
  function band(parent, line, o = {}) {
    const out = [deck(parent, line, o)], T = { white: new Tape(), yellow: new Tape() }, [a, b] = SPAN(way(line), o), lift = y => s => val(o.lift, s) + y; for (const m of o.marks || []) T[m.c || 'white'].add(line, m.d, m.w || 0.12, { from: Math.max(a, m.from || 0), to: Math.min(b, m.to === undefined ? b : m.to), dash: m.dash, phase: m.phase, lift: lift(0.012) });
    if (o.wear) { const t = new Tape(); for (const d of o.wear) t.add(line, d, 3.1, { from: a, to: b, lift: lift(0.005), pic: 9 }); out.push(t.mesh(parent, wear(), 1)); } for (const c in T) if (T[c].n) out.push(T[c].mesh(parent, paint(c), -1)); return out;
  }

  // ----------------------------------------------------------------------------- cars that only drive past
  // Along a line, in lanes d meters to its right; those to its left come the other way. They have nothing to do with the traffic of a town: nobody can run into them, and they change neither lane nor speed. At the ends of the line they come out of nothing, so let those lie out of sight.
  // o: lanes: [d, ...]; v: how fast (m/s); gap: from car to car in a lane, on the average (m); seed; far: how far off they are still drawn
  function flow(k, line, o = {}) {
    const W = way(line), R = mulberry(1 + Math.floor(hashStr('flow' + (o.seed || 0) + W.len.toFixed(1)) * 1e9)), v = o.v || 26, F = k.fleet || (k.fleet = new Fleet(k.G)), cars = [], P = {}, n = Math.max(2, Math.ceil(W.len / 3)), T = []; for (let i = 0; i <= n; i++) T.push(W.at(W.len * i / n, {}));      // (the line in even pieces, to be read off quickly)
    for (const d of o.lanes || [2, 5.7, -2, -5.7]) { const m = Math.max(1, Math.floor(W.len / (o.gap || 45))), vv = v * (0.90 + 0.2 * R()); for (let i = 0; i < m; i++) { const c = F.add({ type: CAR_TYPES[[0, 1, 1, 2, 3, 0, 1][Math.floor(R() * 7)]], color: CAR_COLORS[Math.floor(R() * CAR_COLORS.length)], m: new THREE.Matrix4(), seed: R() }); cars.push({ c, d: d + (R() - 0.5) * 0.4, s0: (i + 0.62 * R()) * W.len / m, v: d < 0 ? -vv : vv, w: 2 + 3 * R(), p: R() * 6.3 }); } }
    const step = t => { for (const q of cars) {
      const s = (((q.s0 + q.v * t + q.w * Math.sin(t * 0.13 + q.p)) % W.len) + W.len) % W.len, u = s / W.len * n, i = Math.min(n - 1, Math.floor(u)), e = u - i, a = T[i], b = T[i + 1], sg = q.v < 0 ? -1 : 1; let f0 = a.f0 + (b.f0 - a.f0) * e, f1 = a.f1 + (b.f1 - a.f1) * e; const l = Math.hypot(f0, f1) || 1; f0 *= sg / l; f1 *= sg / l;
      const g = (a.g + (b.g - a.g) * e) * sg, c = 1 / Math.sqrt(1 + g * g), d = q.d * sg, x = a.x + (b.x - a.x) * e + f1 * d, y = a.y + (b.y - a.y) * e, z = a.z + (b.z - a.z) * e - f0 * d; q.c.m.set(f1, -f0 * g * c, f0 * c, x, 0, c, g * c, y, -f0, -f1 * g * c, f1 * c, z, 0, 0, 0, 1); q.c.x = x; q.c.z = z; q.c.spin = (s * sg / q.c.S.wr) % 6.2831853;
    } };
    step(0); if (!k.flows) { k.flows = []; k.tick((dt, t) => { for (const f of k.flows) f(t); F.update(); }); } k.flows.push(step); return { cars, step };
  }

  return { way, spot, rings, along, beside, pieces, band, sweep, wall, rail, fence, OUT, lamp, eye, studs, delineator, mark, print: SHEET.print, art, ink: { text, round, plate, arrow, state, inter, GREEN, WHITE, BLACK, YELLOW, RED, BLUE }, board, post, blades, gantry, flow, done, Tape, paint, tar, wear, roadMat, solid, kit, sheet: SHEET };
})();
