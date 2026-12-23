// =====================================================================================
// What is put on somebody for what they are doing, and cannot be picked in the garage (hide: true): the helmet for the race.
//   AVATAR.plain(c)           the same character as a figure of a crowd can show it (49_people.js): the six colors they are told by, [shirt, trousers, skin, hair, shoes, long sleeves]. What else they wear is made known
//                             there with it (MAN.know): hat, beard, glasses, sleeves, skirt
// =====================================================================================
{
  const HAIR = { bald: 'bald', crop: 'crop', buzz: 'crop', rows: 'crop', slick: 'slick', bob: 'bob', waves: 'bob', curtains: 'bob', twists: 'bob', long: 'long', straight: 'long', ringlets: 'long', braids: 'long', locs: 'long', pony: 'pony', half: 'pony', bun: 'bun', buns: 'bun', tied: 'tied', curls: 'curly', afro: 'curly', coils: 'curly' }, HATS = { cap: 'cap', visor: 'cap', flat: 'cap', beanie: 'beanie' };
  const UP = { tee: 0, tank: 0, crop: 0, polo: 0, jersey: 0, dress: 0, tunic: 0, longtee: 1, shirt: 1, flannel: 1, blouse: 1, turtle: 1, sweater: 1, hoodie: 2 }, OVER = { denim: 3, leather: 3, bomber: 3, blazer: 3, suit: 3, cardigan: 3, track: 3, varsity: 3, trench: 4, long: 4, parka: 4, wool: 4, puffer: 5, vest: 5, hivis: 6 }, LOW = { shorts: 1, sport: 1, mini: 2, midi: 2, pleated: 2, skirt: 2, dress: 3 }, has = (c, k) => c[k] && c[k] !== 'none';
  AVATAR.plain = (c = AVATAR.me) => {
    const over = has(c, 'coat'), up = over ? (OVER[c.coat] === undefined ? 3 : OVER[c.coat]) : c.top in UP ? UP[c.top] : 1, look = [over ? c.coatC : c.topC, c.legsC, c.skin, c.hairC, c.shoesC, up ? 1 : 0];
    MAN.know(look, { f: c.frame > 0.5 ? 1 : 0, hair: has(c, 'hat') ? HATS[c.hat] || 'hat' : HAIR[c.hair] || 'short', up, low: c.top === 'dress' ? 3 : LOW[c.legs] || 0, car: has(c, 'bag') && !/tote|hand/.test(c.bag) ? 1 : 0, face: has(c, 'glasses') ? (has(c, 'beard') ? 3 : 2) : has(c, 'beard') ? 4 : has(c, 'phones') ? 1 : 0, hand: 0, trim: has(c, 'hat') && c.hatC !== undefined ? c.hatC : over ? c.topC : 0xe6e2d8, build: 1 + 0.07 * (c.build || 0) }); return look;
  };
}
{
  const { sup, tab, HY, HZ } = MAN.kit, SM = smooth01, TAU = Math.PI * 2, FRONT = Math.PI / 2, both = f => { for (const m of [1, -1]) f(m); };
  // its shell, by height (from the middle of the head): half as wide, to the front, to the back
  const Y0 = -0.130, Y1 = 0.168, CUT = tab([[-0.130, 0.100, 0.138, 0.098], [-0.112, 0.112, 0.152, 0.110], [-0.080, 0.121, 0.157, 0.123], [-0.035, 0.127, 0.152, 0.134], [0.020, 0.129, 0.146, 0.140], [0.066, 0.124, 0.136, 0.138], [0.106, 0.108, 0.116, 0.122], [0.138, 0.081, 0.086, 0.092], [0.158, 0.047, 0.050, 0.054], [0.168, 0.0001, 0.0001, 0.0001]]);
  const at = (a, y, off = 0) => { const [w, f, b] = CUT(clamp(y, Y0, Y1)), q = sup(a, Math.max(0.0001, w + off), Math.max(0.0001, (Math.sin(a) > 0 ? f : b) + off), 2.15); return [q[0], HY + y + (y > 0.10 ? off * SM(0.10, 0.168, y) : 0), HZ + q[1]]; };
  // where a line from the middle of it comes out
  const out = d => { let lo = 0.05, hi = 0.26; for (let i = 0; i < 22; i++) { const s = (lo + hi) / 2, x = d[0] * s, y = d[1] * s, z = d[2] * s; let inn = false; if (y > Y0 && y < Y1) { const [w, f, b] = CUT(y); inn = Math.pow(Math.abs(x) / w, 2.15) + Math.pow(Math.abs(z) / (z > 0 ? f : b), 2.15) < 1; } if (inn) lo = s; else hi = s; } return [d[0] * lo, HY + d[1] * lo, HZ + d[2] * lo]; };
  // the opening for the eyes, with round corners: so high in front, shut from A on (measured from straight ahead). go: once round (0 to 1), with most of the steps where it turns the corner
  const A = 1.16, off = a => { let d = Math.abs(a - FRONT) % TAU; return d > Math.PI ? TAU - d : d; }, open = a => { const d = off(a) / A; return d >= 1 ? 0 : Math.pow(1 - Math.pow(d, 9), 0.42); }, top = a => lerp(0.014, 0.060, open(a)), low = a => lerp(0.014, -0.030, open(a));
  const go = plin([[0, 0], [0.10, A - 0.20], [0.24, A + 0.004], [0.5, Math.PI]]), round = t => { t = ((t / TAU) % 1 + 1) % 1; return FRONT + (t < 0.5 ? go(t) : -go(1 - t)); }, eyes = t => FRONT + (t < 0 ? -1 : 1) * plin([[0, 0], [0.35, A - 0.20], [1, A - 0.001]])(Math.abs(t));
  AVATAR.item('hat', 'helmet', { name: 'Racing helmet', odds: 0.02, cover: () => ({ hair: -0.2 }), make(K, c) {
    const on = K.on('head'), paint = { ...on, kind: 'plastic', color: c.hatC === undefined ? 0xf2f2f0 : c.hatC, out: [0, HY, HZ] }, second = { ...paint, color: c.hat2 === undefined ? 0xf2f2f0 : c.hat2 }, black = { ...on, kind: 'rubber', color: 0x0c0d0f, out: [0, HY, HZ] };
    K.skin((t, v) => { const a = round(t); return at(a, lerp(top(a), Y1, 1 - Math.pow(1 - v, 1.4))); }, 76, 14, paint); K.skin((t, v) => { const a = round(t); return at(a, lerp(Y0, low(a), v)); }, 76, 9, { ...paint, shade: (x, y) => 0.82 + 0.18 * SM(-0.13, -0.06, y - HY) });
    for (const [y0, y1, n] of [[top, () => Y1, 8], [() => Y0, low, 5]]) K.skin((t, v) => { const a = round(t); return at(a, lerp(y0(a), y1(a), v), -0.011); }, 38, n, { ...on, kind: 'knit', color: 0x141518, out: [0, HY, HZ], shade: () => 0.7 });      // (its lining)
    // round the opening: a black edge, and the padding behind it
    for (const [line, s] of [[top, 1], [low, -1]]) { K.skin((t, v) => { const a = eyes(t); return at(a, line(a) + s * 0.005 * v, 0.0014); }, 44, 1, { ...black, arc: [-1, 1] }); K.skin((t, v) => { const a = eyes(t); return at(a, line(a) - s * 0.008 * v, -0.036 * v); }, 44, 2, { ...on, kind: 'knit', color: 0x17181b, arc: [-1, 1], out: [0, HY + 0.02, HZ + 0.3], shade: () => 0.7 }); }
    K.tube(Array.from({ length: 41 }, (_, i) => { const p = at(i / 40 * TAU, Y0, -0.003); return p; }), 0.0065, { ...black, out: undefined }, 7); K.skin((a, v) => at(a, Y0 + 0.004 + 0.06 * v, -0.022 - 0.008 * v), 36, 2, { ...on, kind: 'knit', color: 0x17181b, shade: () => 0.6 });
    // the visor, smoked; what it turns on
    const half = a => lerp(0.054, 0.013, SM(1.20, 1.50, off(a))), pane = (a, k, o = 0.0045) => at(a, 0.016 + half(a) * k, o + 0.003 * (1 - k * k)), wide = [FRONT - 1.54, FRONT + 1.54]; K.skin((a, v) => pane(a, 2 * v - 1), 44, 6, { ...on, kind: 'lens', color: 0x07090c, clear: true, arc: wide, out: [0, HY, HZ] });
    for (const s of [-1, 1]) K.skin((a, v) => pane(a, s * (1 - 0.09 * v), 0.0055), 44, 1, { ...black, kind: 'plastic', arc: wide }); K.skin((a, v) => pane(a, lerp(0.58, 0.90, v), 0.0056), 36, 1, { ...second, arc: [FRONT - 1.08, FRONT + 1.08] });
    both(m => { const p = at(m > 0 ? 0.02 : Math.PI - 0.02, 0.020, 0.004); K.ball(p, [0.006, 0.024, 0.024], 18, 8, { ...black, out: undefined, kind: 'plastic', color: 0x1a1b1f }); K.ball([p[0] + m * 0.004, p[1], p[2]], [0.005, 0.009, 0.009], 12, 6, { ...black, out: undefined, kind: 'metal', color: 0xa9adb2 }); });
    // a stripe over the top with a thin line on each side of it, down to the neck
    const dir = (t, x) => { const e = lerp(0.52, 3.72, t), d = [0, Math.sin(e), Math.cos(e)], p = out(d); return V3.unit([x, p[1] - HY, p[2] - HZ]); }, band = (x0, x1, n) => K.skin((u, t) => { const d = dir(t, lerp(x0, x1, u)), p = out(d); return V3.mad(p, d, 0.0012); }, n, 28, { ...second, arc: [0, 1] }); band(-0.017, 0.017, 4); band(0.023, 0.0275, 1); band(-0.0275, -0.023, 1);
    both(m => { for (const z of [0, 1]) { const d = V3.unit([m * 0.30, 0.82 - z * 0.02, 0.62 - z * 0.34]), p = out(d); K.ball(V3.mad(p, d, 0.0004), [0.0055, 0.0030, 0.0130], 10, 6, { ...black, out: undefined, color: 0x101114 }); } });      // (air for the forehead)
  } });
}
