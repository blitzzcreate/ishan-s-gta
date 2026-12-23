// =====================================================================================
// Buildings: walls split into bays and floors (what is on them: 42_facade.js), roofs, rooftop
// units, awnings, shop signs, landmarks
// =====================================================================================
const PAINT = new PB('paint'), METAL = new PB('steel'), GLOW = new PB();
const FAC = { names: FACADE.names, uv: i => i }, facB = new FACADE.Walls();      // the kinds of bay a wall is put together from, and the walls themselves (42_facade.js)
// The places that can be entered (37_places.js). Where the front of one goes, the wall is left out: a flat picture of that front hangs in the gap until somebody comes near enough to go in (87_inside.js). What is left of a bay beside it is a bay of its own, or plain wall if there is little left, and so is what is over it
const OPENINGS = TEST.nogate ? [] : PLACES.find(D, BLD, onRoad, TOWN_ID); for (const o of OPENINGS) (o.b.open || (o.b.open = [])).push(o);
const CALM = { sf_1: 'sf_0', ap_sfd: 'ap_sf0', og_door: 'og_glass' }; let CUTS = null;      // CUTS: the openings in the building whose walls are being put up
function fq(a, b, y0, y1, kind, tint) {
  if (CUTS && y0 < 2) for (const o of CUTS) {
    const u = (p, q) => (p[0] - o.a[0]) * o.dx * q + (p[1] - o.a[1]) * o.dz * q, off = p => Math.abs((p[0] - o.a[0]) * o.dz - (p[1] - o.a[1]) * o.dx), s = u(a, 1), e = u(b, 1), own = PLACES.wallOf(o), k = own ? 0.45 : 0, s0 = o.s - o.hw - k, s1 = o.s + o.hw + k; if (off(a) > 0.06 || off(b) > 0.06 || e <= s0 + 0.01 || s >= s1 - 0.01 || e <= s) continue;
    const at = q => [lerp(a[0], b[0], (q - s) / (e - s)), lerp(a[1], b[1], (q - s) / (e - s))], name = FACADE.name[kind], glass = /^ap_sf/.test(name), bare = FAC.names[own ? own.k : glass ? 'ap_blank' : STYLE[o.b.style][0]], side = (p, q) => { if (q - p > 0.02) fq(at(p), at(q), y0, y1, q - p < 1.3 || /door|lobby/.test(name) && !CALM[name] ? FAC.names[glass ? 'ap_blank' : STYLE[o.b.style][0]] : CALM[name] ? FAC.names[CALM[name]] : kind, tint); };
    side(s, Math.min(s0, e)); side(Math.max(s1, s), e); const u0 = Math.max(s, s0), u1 = Math.min(e, s1), tc = own ? col(own.c) : glass ? DARKB : tint; facB.quad(at(u0), at(u1), o.top, y1, bare, tc); if (own) for (const [p, q] of [[u0, Math.min(u1, o.s - o.hw)], [Math.max(u0, o.s + o.hw), u1]]) if (q - p > 0.01) facB.quad(at(p), at(q), y0, o.top, bare, tc); return;      // (own: the color of the piece of wall it has to itself)
  }
  facB.quad(a, b, y0, y1, kind, tint);
}
const DARKB = col(0x24272a), inOpening = PLACES.inOpening; facB.told = new Map();
const spill = (a, b, c) => { const x = (a[0] + b[0]) / 2, z = (a[1] + b[1]) / 2, w = Math.hypot(b[0] - a[0], b[1] - a[1]) / 2; if (!CUTS || !CUTS.some(o => Math.hypot(o.x - x, o.z - z) < o.hw + w - 0.6 && Math.abs((x - o.a[0]) * o.dz - (z - o.a[1]) * o.dx) < 0.1)) LMAP.spill(a, b, c); };      // the light a lit window throws on the sidewalk (a front throws its own)

// ----------------------------------------------------------------------------- all the writing in the town, on one sheet
// The sheet only says how much ink there is. Its red, green and blue are three pages of their own; a sign's two colors and its page are on the sign (uv.ink, QB).
// px: how big the letters are, less in a town with a great many signs, so that all of them find room.
const SGN = (() => {
  const W = 4096, H = 2048, c = mkCanvas(W, H), g = c.getContext('2d'), PAGE = ['#f00', '#0f0', '#00f'], known = new Map(), late = [], few = Math.min(1, Math.sqrt(620 / (D.pois.length + D.bsigns.length * 1.6 + D.nums.length * 0.3 + D.blades.length)));
  const rgb = q => { const k = new THREE.Color(q); return [k.r * 255, k.g * 255, k.b * 255].map(Math.round); }; let x = 0, y = 0, rowH = 0, page = 0; g.fillStyle = '#000'; g.fillRect(0, 0, W, H); g.globalCompositeOperation = 'lighter';
  function alloc(w, h) { if (x + w > W) { x = 0; y += rowH + 3; rowH = 0; } if (y + h > H) { if (page > 1) return null; page++; x = y = rowH = 0; } const rc = [x, y, w, h]; x += w + 3; rowH = Math.max(rowH, h); return rc; }
  function rr_(X, Y, w, h, r) { g.beginPath(); g.moveTo(X + r, Y); g.arcTo(X + w, Y, X + w, Y + h, r); g.arcTo(X + w, Y + h, X, Y + h, r); g.arcTo(X, Y + h, X, Y, r); g.arcTo(X, Y, X + w, Y, r); g.closePath(); }
  function text(lines, o = {}) {
    if (!Array.isArray(lines)) lines = [lines]; const key = lines.join('|') + JSON.stringify(o), had = known.get(key); if (had) return had; const px = Math.round((o.px || 54) * few), own = o.face, font = own ? q => PRINT.letters(PRINT.FACES[own] ? own : 'josefinB', q) : q => `${o.weight || 'bold'} ${q.toFixed(1)}px ${o.font || 'system-ui,-apple-system,Segoe UI,sans-serif'}`;
    let tw = 0; lines.forEach((l, i) => { const q = px * (i ? o.sub || 0.5 : 1); if (own) tw = Math.max(tw, PLACES.wide(l, own) * q + (o.k || 0) * q * (l.length - 1)); else { g.font = font(q); tw = Math.max(tw, g.measureText(l).width + (o.k || 0) * q * (l.length - 1)); } });
    const pad = o.pad !== undefined ? Math.round(o.pad * few) : Math.round(px * 0.5), w = Math.min(o.maxPx || 1200, Math.ceil(tw) + pad * 2), h = Math.round(px * (1.5 + (lines.length - 1) * (o.sub || 0.5) * 1.25));
    const rc = alloc(w, h); if (!rc) return null;
    const y0 = lines.length > 1 ? px * 0.78 : h / 2 + px * 0.04, how = { x: w / 2, y: y0, px, sub: o.sub, k: o.k, most: w - pad * 1.2, font }; g.save(); g.translate(rc[0], rc[1]); g.fillStyle = g.strokeStyle = PAGE[page];
    if (o.border) { g.lineWidth = (o.bw || 4) * few; rr_(4, 4, w - 8, h - 8, Math.max(2, (o.round !== undefined ? o.round : 8) - 3)); g.stroke(); }
    if (!own || PLACES.lettered) PLACES.write(g, lines, how); else late.push([rc, page, lines, how]);      // (letters of a place's own come with the page, but after it: again)
    g.restore();
    const uv = [(rc[0] + 0.5) / W, 1 - (rc[1] + h - 0.5) / H, (rc[0] + w - 0.5) / W, 1 - (rc[1] + 0.5) / H], out = { uv, aspect: w / h, lines, own, k: o.k, sub: o.sub, font, em: px / h, y0: y0 / h, most: how.most / w }; uv.ink = [...rgb(o.bg || '#000'), o.bare ? 0 : 255, ...rgb(o.fg || '#fff'), page * 127]; known.set(key, out); return out;
  }
  // the names that had to wait for their lettering
  function again() { if (!late.length || !PLACES.lettered) return; for (const [rc, k, lines, how] of late.splice(0)) { g.save(); g.translate(rc[0], rc[1]); g.fillStyle = PAGE[k]; PLACES.write(g, lines, how); g.restore(); } if (S.tex) S.tex.needsUpdate = true; }
  function mat(tex, o) {           // a board with writing on it, or (where it has none: aBg.a) the writing by itself
    const m = std(o); m.onBeforeCompile = sh => {
      withGU(sh); sh.uniforms.uInk = { value: tex }; sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nattribute vec4 aBg, aFg; varying vec2 vIU; varying vec4 vI0, vI1;').replace('#include <begin_vertex>', '#include <begin_vertex>\n vIU = uv; vI0 = vec4( pow( aBg.rgb, vec3( 2.2 ) ), aBg.a ); vI1 = vec4( pow( aFg.rgb, vec3( 2.2 ) ), aFg.a );');
      sh.fragmentShader = sh.fragmentShader.replace('#include <common>', '#include <common>\nuniform sampler2D uInk; varying vec2 vIU; varying vec4 vI0, vI1; float gInk;')
        .replace('#include <color_fragment>', '{ vec3 k = texture2D( uInk, vIU ).rgb; float q = vI1.w < 0.25 ? k.r : vI1.w < 0.75 ? k.g : k.b, w = clamp( length( vec2( dFdx( vIU.x ), dFdy( vIU.x ) ) ) * 2900.0, 0.14, 0.5 ); gInk = smoothstep( 0.5 - w, 0.5 + w, q ); if ( vI0.w < 0.5 && gInk < 0.5 ) discard; diffuseColor.rgb = mix( vI0.rgb, vI1.rgb, gInk ); }')
        .replace('#include <emissivemap_fragment>', 'totalEmissiveRadiance *= diffuseColor.rgb * mix( 0.75, 1.2, gInk );\n#include <emissivemap_fragment>');
    }; m.customProgramCacheKey = () => 'ink'; return m;
  }
  const S = { c, text, mat, again, tex: null, qb: new QB(), lit: new QB() }; return S;
})();
const STY = [['#1d2a3a', '#f4efe2', 'bold', 'Georgia,serif'], ['#f3efe6', '#22313f', 'bold', ''], ['#262626', '#f0c75e', 'bold', 'Georgia,serif'], ['#7a1f1f', '#fff4e0', 'bold', ''], ['#1f4d3a', '#f6f1e4', '600', '"Trebuchet MS",system-ui,sans-serif'],
['#ffffff', '#b3261e', 'bold', ''], ['#0f3d5c', '#ffffff', '600', ''], ['#3b2a20', '#f2e3c6', 'italic bold', 'Georgia,serif'], ['#e9e1cf', '#5a2d0c', 'bold', 'Georgia,serif'], ['#141414', '#ffffff', '500', ''], ['#4a2a55', '#f7eefc', 'bold', ''], ['#e8b923', '#1d1d1d', 'bold', '']];
const placedSigns = [];
// own: how the name of that place is really written, where that is known (37_likeness.js: sign): { face, k, up, color, board, h: how high its letters are (m), shape: 'round', lit, lamps }
function wallSign(x, z, h, y, label, o = {}) {
  const G = o.own, hs = hashStr(label + (o.salt || '')), st = G ? [G.board || '#000', G.color || '#f4efe2'] : o.sty || STY[Math.floor(hs * STY.length)], bare = !!G && !G.board, disc = !!G && G.shape === 'round'; if (G && G.up) label = label.toUpperCase();
  const L = disc && label.length > 7 ? lined(label) : label, t = SGN.text(L, { px: o.px || 54, bg: st[0], fg: st[1], weight: st[2], font: st[3] || undefined, border: o.border, round: o.round, face: G ? G.face || 'josefinB' : undefined, k: G ? G.k : undefined, sub: disc ? 1 : undefined, bare: bare || disc || undefined }); if (!t) return null;
  let hh = G ? (G.h || 0.40) * 1.36 / t.em : o.hh || 0.6, w = hh * t.aspect; if (w > (o.maxW || 4.4)) { w = o.maxW || 4.4; hh = w / t.aspect; }      // (capitals are 0.7 or so as high as the size of their letters)
  for (let k = 0; k < 4; k++) { if (!placedSigns.some(s => angDiff(s.h, h) < 30 && Math.hypot(s.x - x, s.z - z) < (s.w + w) / 2 + 0.25 && Math.abs(s.y - y) < (s.hh + hh) / 2 + 0.08)) break; y += 0.72; }
  placedSigns.push({ x, z, h, y, w, hh });
  const n = fwd(h), ry = h * D2R, deep = o.thin ? 0.026 : 0.13 + (o.out || 0), off = o.thin ? 0.002 : 0.02, push = bare ? (o.out || 0) + 0.03 : off + deep + (o.thin ? 0.006 : 0.015), bd = col(st[0]), sc = shade(bd, 0.55 + 0.25 * hs);
  if (disc && !bare) { const r = Math.hypot(w, hh) / 2 * 1.04, m = new THREE.Matrix4().makeRotationFromEuler(new THREE.Euler(Math.PI / 2, ry, 0, 'YXZ')).setPosition(x + n[0] * off, y, z + n[1] * off); FINE.as('pmetal').add(lathe([[r, 0], [r, deep - 0.012], [r - 0.012, deep]], 40), m, sc); FINE.add(lathe([[r - 0.012, deep], [0, deep + 0.001]], 40), m, bd); } else if (!bare) FINE.as('pmetal').box(x + n[0] * (deep / 2 + off), y, z + n[1] * (deep / 2 + off), w + 0.07, hh + 0.07, deep, ry, sc);
  (o.lit === false || G && (G.lit === false || G.lit === 'halo') ? SGN.qb : SGN.lit).sign(x, y - hh / 2, z, h, w, hh, t.uv, push);
  if (!o.thin && w > 1.4 && (G ? G.lamps : st[3] || hs * 7 % 1 < 0.3)) { const k = w > 3 ? 3 : 2, rv = [n[1], -n[0]]; for (let i = 0; i < k; i++) { const s = (i - (k - 1) / 2) * w / k, P3 = (e, q) => [x + rv[0] * s + n[0] * e, q, z + rv[1] * s + n[1] * e], yt = y + hh / 2 + 0.06, g = P3(0.62, yt + 0.12); FINE.as('pmetal').pipe([P3(0.02, yt + 0.12), P3(0.2, yt + 0.3), P3(0.45, yt + 0.34), P3(0.6, yt + 0.24)], 0.013, TRIMC[1], 5); FINE.turn(g[0], g[1], g[2], [[0.12, 0], [0.05, 0.08], [0.025, 0.13]], TRIMC[1], 10); GLOW.sph(g[0], g[1] + 0.02, g[2], 0.042, col(0xffe2b0)); } }      // (swan-neck lamps over the name)
  return { y, w, hh, uv: t.uv, aspect: t.aspect, lines: t.lines, face: t.own, k: t.k, sub: t.sub, font: t.font, em: t.em * hh, y0: t.y0 * hh, most: t.most * w, fg: st[1], board: !bare, push, base: bare ? o.out || 0 : 0, lit: G ? G.lit === undefined ? 'face' : G.lit : 'face', side: G && G.side, halo: G && G.halo, deep: G && G.deep };
}
const lined = s => { const L = s.split(' '), n = Math.max(2, Math.min(3, L.length)), most = Math.max(s.length / n, ...L.map(q => q.length)) + 1, out = ['']; for (const q of L) { const l = out[out.length - 1]; if (l && (l + ' ' + q).length > most) out.push(q); else out[out.length - 1] = l ? l + ' ' + q : q; } return out; };      // (a name on a round board, in two or three lines)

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
const GABC = { dark: 0x6a6c70, brown: 0x9a7a5e, sage: 0x93a596, teal: 0x6fae8f, mid: 0x8c8a88, gray: 0xa9aaac, white: 0xc9c9c6, tan: 0xb39a7c };      // pitched roofs: shingle and standing-seam metal
const ROOFC = { white: [0xe7e7e3, 0], gray: [0xffffff, 1], mid: [0xb4b4b6, 1], dark: [0x6a6d72, 1], tan: [0xd9c8a6, 1], brown: [0xb48c6c, 1], deck: [0xcfcbc2, 1], plaza: [0xe2d8c2, 1], green: [0x8fae5e, 1], sage: [0xa4b4a6, 1] };
function polyArea(P) { let a = 0; for (let i = 0, j = P.length - 1; i < P.length; j = i++) a += (P[j][0] + P[i][0]) * (P[j][1] - P[i][1]); return Math.abs(a / 2); }
function facesStreet(mx, mz, nx, nz) { for (let t = 1.5; t <= 15; t += 1.5) if (onRoad(mx + nx * t, mz + nz * t)) return true; return false; }
const roofPolys = [], roofYs = [], gableQB = new QB(), roofBy = {}, gableBy = {};
// A newer block: every bay keeps its colour and its kind (window, balcony, dark strip) from the first floor to the roof, the colours change
// from one pair of bays to the next, shops or a brick base at street level, real balconies and a canopy over the pavement where a street runs past.
function modernWalls(b, r) {
  const N = FAC.names, P = b.P, n = P.length, C3 = (b.c || APT3).map(col), c0 = C3[0], c1 = C3[1] || c0, c2 = C3[2] || c1, white = col(0xffffff), dark = col(0x2a2d31);
  const base = b.y0 || 0, gf = Math.min(b.gf, b.h - base), lv = Math.max(1, b.lv), up = lv > 1 ? (b.h - base - gf) / (lv - 1) : 0, pat = b.pat || 'bays', bal = b.bal === undefined ? 2 : b.bal, hotel = b.style === 'hotel', garage = b.style === 'garage';
  const topC = b.top !== undefined ? col(b.top) : null, baseC = (b.base === 'brick' || b.base === 'pier') ? clay(b.cb || 0x8f4a3c) : col(0xb9b6ae), railC = b.rail === 'w' ? col(0xe4e4e0) : b.rail === 'g' ? col(0x86aac6) : dark, awC = b.aw !== undefined ? col(b.aw) : null; let mod = 0;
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
        const y0 = base + (f === 0 ? 0 : gf + up * (f - 1)), y1 = base + (f === 0 ? gf : gf + up * f); let name, tc = bc;
        if (garage) { name = 'gar_0'; tc = c0; }
        else if (blank) name = 'ap_blank';
        else if (f === 0 && !base) {
          if (b.base === 'retail' && street) { name = (isFront && j === Math.floor(nb / 2)) ? 'ap_sfd' : r() < 0.72 ? 'ap_sf0' : 'ap_sf1'; tc = c0; }
          else if (b.base === 'pier') { name = !street ? (r() < 0.2 ? 'co_door' : 'brickBlank') : (isFront && j === Math.floor(nb / 2)) ? 'sf_1' : r() < 0.75 ? 'sf_0' : 'sf_3'; tc = baseC; }      /* brick piers and tall glass */
          else if (b.base === 'brick') { name = street ? (r() < 0.5 ? 'br_w0' : 'br_w3') : 'brickBlank'; tc = baseC; }
          else if (b.base === 'conc' || (b.base === 'retail' && !street)) { name = r() < 0.25 ? 'co_louver' : r() < 0.12 ? 'co_door' : 'concBlank'; tc = baseC; }
          else name = (isFront && j === Math.floor(nb / 2)) ? 'ap_sfd' : r() < 0.2 ? 'ap_blank' : 'ap_w' + (r() < 0.5 ? 0 : 2);
        } else {
          if (pat === 'bands' && f % 2 === 0) tc = c1;
          if (topC && f === lv - 1) tc = topC;
          const lit = r() < 0.45 ? 1 : 0, real = balc && street;
          name = strip ? 'ap_s' + lit : balc ? (real ? 'ap_d' : 'ap_b') + lit : (!street && r() < 0.14) ? 'ap_blank' : 'ap_w' + Math.floor(r() * 4);
          if (real) { const sc = (b.tintK || (b.tintK = {}))[tc.getHex()] || (b.tintK[tc.getHex()] = tc.clone().multiplyScalar(0.72)); balcony(w, L * (j + 0.5) / nb, o, y0 + 0.05, Math.min(bw - 0.7, 2.7), 1.15, sc, railC, b.rail !== 'g' && b.rail !== undefined || hashStr(b.id + 'rail') < 0.55); }      /* the slab takes the colour of its wall, a shade darker, so that from above the wall still reads as its own colour */
        }
        if (o && (f > 0 || base)) fq(qa, qb, y0, y1, N[name], tc); else fq(pa, pb, y0, y1, N[name], tc);
        if (/ap_sf[0d]|sf_[012]/.test(name) && f === 0 && (name !== 'ap_sf1')) spill(pa, pb, [0.62, 0.50, 0.36]);
      }
      const pc = garage ? c0 : topC || bc; if (o) {
        fq(qa, qb, b.h, b.h + 0.75, N.ap_blank, pc); if (!same(j, -1)) fq(pa, qa, yo, b.h + 0.75, N.ap_blank, bc); if (!same(j, 1)) fq(qb, pb, yo, b.h + 0.75, N.ap_blank, bc);
        const m = w.at(L * (j + 0.5) / nb, o / 2), e = w.at(L * (j + 0.5) / nb, o + 0.03); TRIM.as('paint').quad([pa[0], yo, pa[1]], [pb[0], yo, pb[1]], [qb[0], yo, qb[1]], [qa[0], yo, qa[1]], shade(bc, 0.8)); TRIM.as('pmetal').box(m[0], b.h + 0.83, m[1], bw, 0.05, o + 0.1, ry, copC); TRIM.box(e[0], b.h + 0.8, e[1], bw + 0.04, 0.12, 0.06, ry, copC);
      } else fq(pa, pb, b.h, b.h + 0.75, N.ap_blank, pc);
    }
    if (street && awC && L > 5) { for (let j = 0; j < nb; j++) if (j % 2 === 0 || nb < 3) awning(lerp(a[0], c[0], (j + 0.5) / nb), lerp(a[1], c[1], (j + 0.5) / nb), nx, nz, Math.min(bw - 0.5, 3.4), gf - 1.15, awC); }
    else if (street && b.base === 'retail' && L > 6) canopy(w, 0.6, L - 0.6, gf - 0.82, 1.5, dark);     // over the shop fronts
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
  const N = FAC.names, P = b.P, n = P.length, base = b.y0 || 0, home = b.style === 'rtower', pat = b.pat || (home ? 'resi' : 'curtain'), pr = mulberry(Math.floor(hashStr(b.part || b.id) * 1e9));      // (the towers of one building are of one glass)
  const glass = col(b.c ? b.c[0] : PAL[b.style][Math.floor(pr() * PAL[b.style].length)]), wall = col(b.c && b.c[1] !== undefined ? b.c[1] : TWALL[Math.floor(pr() * TWALL.length)]), white = col(0xffffff);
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
        fq(pa, pb, y0, y1, N[name], tc); if (f === 0 && !base && street && /og_|ap_sf0/.test(name)) spill(pa, pb, [0.52, 0.44, 0.34]);
        if (name === 'og_door') doorway(name, pa, pb, b);
      }
      fq(pa, pb, b.h, b.h + 1.1, N.panelBlank, wall);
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
      const nb = Math.max(1, Math.round(L / 4.2)); for (let j = 0; j < nb; j++) awning(lerp(a[0], q[0], (j + 0.5) / nb), lerp(a[1], q[1], (j + 0.5) / nb), nx, nz, Math.min(L / nb - 0.6, 3.6), Math.min(gf, 4.2) - 1.0, c); } }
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
for (const b of BLD) {
  if (long()) yield;
  if (b.shell) { b.tint = col(0x9a9a98); b.area = polyArea(b.P); continue; }      // a building that is all parts: its outline is only where things stand, the parts are what is seen
  const N = FAC.names, P = b.P, n = P.length, st = STYLE[b.style], r = mulberry(Math.floor(hashStr(b.id) * 1e9)), pal = PAL[b.style];
  const tone = b.style === 'brick' ? clay : col, tint = b.c ? tone(b.c[0]) : tone(pal[Math.floor(r() * pal.length)]), white = col(0xffffff), mall = b.style === 'mall' && b.fascia !== undefined;
  const base = b.y0 || 0, gf = Math.min(b.gf, b.h - base), lv = Math.max(1, b.lv), up = lv > 1 ? (b.h - base - gf) / (lv - 1) : 0, flat = b.roof !== 'gable';
  b.tint = tint; b.area = polyArea(P); CUTS = b.open || null;
  const gSet = { store: ['sf_0', 'sf_0', 'sf_2', 'sf_3'], brick: ['sf_0', 'sf_2', 'sf_0', 'sf_3'], mixed: ['sf_0', 'sf_2', 'sf_0', 'cg_win'], condo: ['cg_win', 'cg_win', 'cg_vent', 'st_w3'], office: ['og_glass'], concrete: ['concBlank', 'concBlank', 'co_louver'], house: ['hs_win', 'sd_w0', 'sd_w3', 'sidingBlank'], stucco: ['st_w0', 'st_w3', 'cg_win', 'plain'], hall: ['hall_win'], apt_old: ['cg_win', 'st_w0', 'cg_vent', 'st_w3'], mall: ['sf_0', 'sf_0', 'sf_3', 'sf_2'], wood: ['sf_0', 'sf_3', 'sd_w0', 'sf_0'] }[b.style];
  const gDoor = { store: 'sf_1', brick: 'sf_1', mixed: 'sf_1', condo: 'cg_lobby', office: 'og_door', concrete: 'co_door', house: 'hs_door', stucco: 'cg_lobby', hall: 'hall_door', apt_old: 'cg_lobby', mall: 'sf_1', wood: 'sf_1' }[b.style];
  const uSet = { store: ['st_w0', 'st_w1', 'st_w2', 'st_w3'], brick: ['br_w0', 'br_w1', 'br_w2', 'br_w3'], mixed: ['bal_0', 'bal_1', 'bal_2', 'bal_3', 'st_w0', 'st_w1', 'st_w2'], condo: ['bal_0', 'bal_1', 'bal_2', 'bal_3', 'st_w1', 'st_w3'], office: ['of_r0', 'of_r1', 'of_r2', 'of_r3', 'of_r0'], concrete: ['concBlank', 'concBlank', 'concBlank', 'co_louver'], house: ['sd_w0', 'sd_w1', 'sd_w2', 'sd_w3'], stucco: ['st_w0', 'st_w1', 'st_w2', 'st_w3'], hall: ['hall_win'], apt_old: ['bal_0', 'bal_1', 'bal_2', 'bal_3', 'st_w1', 'st_w3'], mall: ['st_w0', 'plain'], wood: ['sd_w0', 'sd_w1', 'sd_w2', 'sd_w3'] }[b.style];
  const st_ = P.map((a, i) => { const c = P[(i + 1) % n], L = Math.hypot(c[0] - a[0], c[1] - a[1]); return L >= 2.3 && !(TOWER[b.style] || MODERN[b.style]) && (mall ? angDiff((Math.atan2((c[1] - a[1]) / L, -(c[0] - a[0]) / L) / D2R + 360) % 360, b.fascia) <= 55 : facesStreet((a[0] + c[0]) / 2, (a[1] + c[1]) / 2, (c[1] - a[1]) / L, -(c[0] - a[0]) / L)); });      /* which of its walls have a street in front of them */
  const backSet = { wood: ['sidingBlank', 'sidingBlank', 'sd_w3'], mall: ['plain', 'plain', 'plain', 'co_door'], store: ['plain', 'plain', 'st_w3', 'co_door'], brick: ['brickBlank', 'brickBlank', 'br_w3'], mixed: ['plain', 'cg_vent', 'st_w3'], office: ['og_glass', 'panelBlank'] }[b.style];
  if (TOWER[b.style]) towerWalls(b, r);
  else if (MODERN[b.style]) modernWalls(b, r);
  else for (let i = 0; i < n; i++) {
    const a = P[i], c = P[(i + 1) % n], L = Math.hypot(c[0] - a[0], c[1] - a[1]); if (L < 0.35) continue;
    const blank = L < 2.3, nb = blank ? 1 : Math.max(1, Math.round(L / st[1])), nx = (c[1] - a[1]) / L, nz = -(c[0] - a[0]) / L;
    const shopSide = mall && angDiff((Math.atan2(nx, nz) / D2R + 360) % 360, b.fascia) <= 55;      /* a shopping centre's shops look over its car park, whichever way the street is */
    const street = !blank && (mall ? shopSide : facesStreet((a[0] + c[0]) / 2, (a[1] + c[1]) / 2, nx, nz)), isFront = mall ? false : i === b.front;
    for (let j = 0; j < nb; j++) {
      const pa = [lerp(a[0], c[0], j / nb), lerp(a[1], c[1], j / nb)], pb = [lerp(a[0], c[0], (j + 1) / nb), lerp(a[1], c[1], (j + 1) / nb)];
      for (let f = 0; f < lv; f++) {
        const y0 = base + (f === 0 ? 0 : gf + up * (f - 1)), y1 = base + (f === 0 ? gf : gf + up * f); let name;
        if (blank) name = st[0];
        else if (f === 0 && !base) name = (isFront && j === Math.floor(nb / 2)) ? gDoor : (!street && backSet) ? backSet[Math.floor(r() * backSet.length)] : gSet[Math.floor(r() * gSet.length)];
        else name = (!street && r() < 0.35) ? st[0] : uSet[Math.floor(r() * uSet.length)];
        fq(pa, pb, y0, y1, N[name], tint); if (f === 0 && !base) { if (/sf_[012]|cg_lobby|og_/.test(name)) spill(pa, pb, name === 'cg_lobby' ? [0.42, 0.34, 0.24] : [0.62, 0.50, 0.36]); if (/hs_door|hall_door|cg_lobby|og_door/.test(name)) doorway(name, pa, pb, b); }
      }
      if (b.c && lv === 1 && b.h > base + gf + 0.3) fq(pa, pb, base + gf, b.h, N[st[0]], tint);      /* a tall single storey: plain wall above the shop fronts */
      if (flat) fq(pa, pb, b.h, b.h + 0.5, N[st[0]], tint);
    }
  }
  CUTS = null; for (const o of b.open || []) { const p = q => [o.a[0] + o.dx * q, o.a[1] + o.dz * q], k = facB.n; facB.quad(p(o.s - o.hw), p(o.s + o.hw), o.up - 0.02, o.top, N[o.kindN], C(o.frame.c)); o.flat = null; facB.told.set(k, (m, i) => { o.flat = [m, i]; }); LMAP.spill(p(o.s - o.hw), p(o.s + o.hw), [0.62, 0.50, 0.36]); for (const q of [-2, 0, 2]) DOORS.push(p(o.s + q)); }
  if (TOWER[b.style]) b.tint = b.wallC;      /* (what is built on its roof is of its wall, not its glass) */
  if (mall) mallFront(b, tint);
  if (flat && !TOWER[b.style] && !MODERN[b.style]) trims(b, tint, st_);
  if (!TOWER[b.style] && !MODERN[b.style] && (b.mans !== undefined || b.corn !== undefined || b.eave !== undefined || b.ff || b.cup || b.aw !== undefined || b.cb !== undefined)) dress(b, tint);
  if (flat) {
    if (b.roofc && ROOFC[b.roofc]) { const q = roofBy[b.roofc] || (roofBy[b.roofc] = { p: [], y: [] }); q.p.push([b.pts]); q.y.push(b.h + 0.02); }
    else { roofPolys.push([b.pts]); roofYs.push(b.h + 0.02); }
    if (!TOWER[b.style] || b.crown === 'none' || b.area <= 350) rooftop(b, r, TOWER[b.style] ? b.wallC : tint, lv);
  } else gableRoof(b, r, tint, b.roofc && GABC[b.roofc] ? (gableBy[b.roofc] || (gableBy[b.roofc] = new QB())) : gableQB);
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
  // What stands on the pavement outside a place, by the kind of place the map says it is (plain things, nobody's trade mark): tables and chairs
  // under umbrellas where there is seating outdoors, a folding board by the door, a cash machine in the wall of a bank.
  const UMB = [0xb3261e, 0xe0b23a, 0x1f4d3a, 0x22313f, 0xe9e2d0, 0xc8642a], woodC = col(0x8a6a48), steelC = col(0x3a3d41), boardC = col(0x26282b), paperC = col(0xe9e6dc);
  function outside(p, o) {      // o: its front (37_places.js), if it has one: then nothing stands in the way to the door
    if (o) p = Object.assign({}, p, { x: o.x, z: o.z, h: o.h }); const n = fwd(p.h), rv = [n[1], -n[0]], hs = hashStr(p.name), ry = p.h * D2R, free = (x, z) => !onRoad(x, z) && !buildingAt(x, z);
    if (p.os) {
      const uc = col(UMB[Math.floor(hs * 977) % UMB.length]); let placed = 0;
      for (const [al, out] of o ? [[-2.3, 1.6], [-0.35, 1.7], [-4.3, 1.7], [-1.4, 3.4], [-3.4, 3.5]] : [[-2.4, 1.7], [0.3, 2.0], [2.7, 1.7], [-1.1, 3.5], [1.6, 3.6]]) {
        if (placed >= 3) break; const x = p.x + rv[0] * al + n[0] * out, z = p.z + rv[1] * al + n[1] * out; if (!free(x, z) || !free(x + n[0] * 1.0, z + n[1] * 1.0) || !free(x + rv[0] * 0.9, z + rv[1] * 0.9) || !free(x - rv[0] * 0.9, z - rv[1] * 0.9)) continue; placed++;
        PAINT.as('pmetal').turn(x, CURB, z, [[0.24, 0], [0.24, 0.02], [0.03, 0.05], [0.03, 0.72]], steelC, 12); PAINT.as('wood').turn(x, CURB + 0.72, z, [[0.38, 0], [0.40, 0.012], [0.40, 0.03], [0, 0.034]], woodC, 20);
        for (const sd of [-1, 1]) {      // bistro chairs: bent tube, a round seat, a hooped back
          const cx = x + rv[0] * sd * 0.62, cz = z + rv[1] * sd * 0.62, Q = (a, b, h) => [cx + rv[0] * sd * a + n[0] * b, CURB + h, cz + rv[1] * sd * a + n[1] * b]; PAINT.as('pmetal'); for (const e of [-1, 1]) { PAINT.pipe([Q(-0.17, e * 0.16, 0), Q(-0.14, e * 0.14, 0.45)], 0.011, steelC, 5); PAINT.pipe([Q(0.21, e * 0.17, 0), Q(0.16, e * 0.15, 0.45), Q(0.20, e * 0.14, 0.72), Q(0.22, e * 0.08, 0.85), Q(0.225, 0, 0.87)], 0.011, steelC, 5); }
          PAINT.as('wood').turn(cx, CURB + 0.44, cz, [[0.17, 0], [0.185, 0.012], [0.18, 0.03], [0, 0.026]], woodC, 14); PAINT.as('pmetal'); PAINT.pipe([Q(0.185, -0.15, 0.62), Q(0.20, 0, 0.63), Q(0.185, 0.15, 0.62)], 0.009, steelC, 4);
        }
        if (placed !== 2) {      // an umbrella of eight strips, with an edge that hangs down
          PAINT.as('wood').cyl(x, CURB + 0.75, z, 0.022, 1.68, woodC); PAINT.as('cloth'); const N8 = 8, yt = CURB + 2.46, ye = CURB + 2.05, R = 1.3, V = (k, q, h) => [x + Math.sin(k / N8 * 6.2831853) * q, h, z + Math.cos(k / N8 * 6.2831853) * q]; for (let k = 0; k < N8; k++) { const c = hs > 0.5 && k % 2 ? col(0xf0ece0) : uc; PAINT.quad(V(k, R * 0.5, lerp(yt, ye, 0.42)), V(k, R, ye), V(k + 1, R, ye), V(k + 1, R * 0.5, lerp(yt, ye, 0.42)), c); PAINT.tri([x, yt, z], V(k, R * 0.5, lerp(yt, ye, 0.42)), V(k + 1, R * 0.5, lerp(yt, ye, 0.42)), c); PAINT.quad(V(k, R, ye), V(k, R + 0.01, ye - 0.14), V(k + 1, R + 0.01, ye - 0.14), V(k + 1, R, ye), c); PAINT.pipe([V(k, R, ye - 0.01), V(k, 0.04, yt - 0.06)], 0.007, woodC, 3); } PAINT.as('wood').sph(x, yt + 0.03, z, 0.035, woodC); PAINT.as('conc').turn(x, CURB, z, [[0.26, 0], [0.26, 0.05], [0.1, 0.09]], steelC, 12);
        }
      }
    }
    if (p.k === 'bank') { const x = p.x + rv[0] * 1.9 + n[0] * 0.12, z = p.z + rv[1] * 1.9 + n[1] * 0.12; TRIM.as('pmetal').rbox(x, CURB + 1.2, z, 0.8, 1.5, 0.24, ry, steelC, 0.03); TRIM.rbox(x + n[0] * 0.13, CURB + 1.08, z + n[1] * 0.13, 0.6, 0.06, 0.2, ry, col(0x8d9296)); TRIM.as('gloss').box(x + n[0] * 0.122, CURB + 1.5, z + n[1] * 0.122, 0.5, 0.38, 0.01, ry, col(0x101214)); GLOW.box(x + n[0] * 0.13, CURB + 1.5, z + n[1] * 0.13, 0.42, 0.3, 0.02, ry, col(0x9fd0ff)); }
    else if (hs > 0.45) {      // a folding board on the pavement: a poster on each face, nothing written on it
      const sd = hs > 0.72 ? 1 : -1, al = o ? sd > 0 ? 3.3 : p.os ? -5.2 : -1.2 : sd * 1.5, x = p.x + rv[0] * al + n[0] * 1.15, z = p.z + rv[1] * al + n[1] * 1.15; if (!free(x, z)) return;
      for (const f of [-1, 1]) { const bx = x + n[0] * f * 0.24, bz = z + n[1] * f * 0.24, q = (w, y0, y1, k) => [[bx - rv[0] * w + n[0] * f * k, CURB + y0, bz - rv[1] * w + n[1] * f * k], [bx + rv[0] * w + n[0] * f * k, CURB + y0, bz + rv[1] * w + n[1] * f * k], [x + rv[0] * w + n[0] * f * (0.24 * (1 - y1 / 0.95) + k), CURB + y1, z + rv[1] * w + n[1] * f * (0.24 * (1 - y1 / 0.95) + k)], [x - rv[0] * w + n[0] * f * (0.24 * (1 - y1 / 0.95) + k), CURB + y1, z - rv[1] * w + n[1] * f * (0.24 * (1 - y1 / 0.95) + k)]];
        PAINT.as('wood').quad(...q(0.31, 0, 0.98, 0), woodC); PAINT.as('matte').quad(...q(0.26, 0.10, 0.90, 0.008), boardC); PAINT.quad(...q(0.21, 0.22, 0.8, 0.014), paperC); }
    }
  }
  for (const p of D.pois) {
    if (long()) yield; const b = byId[p.b]; if (!b) continue; const gf = Math.min(b.gf, b.h), up = b.lv > 1 ? (b.h - gf) / (b.lv - 1) : 3.1;
    if (p.lv >= 1) { wallSign(p.x, p.z, p.h, Math.min(b.h - 0.4, gf + (p.lv - 1) * up + 0.42), p.name, { hh: 0.42, maxW: 3.2 }); continue; }
    if (TOWN_ID !== 'kirkland') outside(p, OPENINGS.find(q => q.poi === p));
    const hs = hashStr(p.name), awn = b.aw === undefined && (b.style === 'store' || b.style === 'brick' || b.style === 'mixed') && hs < 0.58 && gf >= 3.8;
    const sty = p.k === 'bank' ? ['#0f3d5c', '#ffffff', 'bold', ''] : undefined;
    const o = OPENINGS.find(q => q.poi === p), X = o ? o.x : p.x, Z = o ? o.z : p.z, H = o ? o.h : p.h;      // (over its own front, where it has one)
    const F = o && o.like && o.like.front || {}, G = F.sign, s = wallSign(X, Z, H, o ? Math.max(gf - 0.52, o.top + 0.44) : gf - 0.52, G && G.text || p.name, { hh: 0.62, sty, out: G && !G.board ? b.band || 0 : b.wallC ? 0.18 : 0, own: G }); if (o) o.sign = s;      // (out: a deeper box where piers stand between the bays, so that none of them hides a letter)
    if (s && (G ? G.blade : hashStr(p.name + 'b') < 0.4) && gf >= 3.4) {      // the name again on a small board that hangs out over the pavement, to be read along the street
      const f = fwd(H), rv = [f[1], -f[0]], sd = hashStr(p.name + 'c') < 0.5 ? 1 : -1, q = s.w / 2 + 0.45, x = X + rv[0] * sd * q, z = Z + rv[1] * sd * q, w = Math.min(1.0, 0.36 * s.aspect), h = Math.max(0.26, w / s.aspect), y = Math.min(gf - 0.62, 3.35), cx = x + f[0] * (0.16 + w / 2), cz = z + f[1] * (0.16 + w / 2);
      FINE.as('pmetal').box(cx, y, cz, w + 0.07, h + 0.07, 0.06, (H + 90) * D2R, TRIMC[1]); for (const a of [90, -90]) SGN.lit.sign(cx, y - h / 2, cz, (H + a + 360) % 360, w, h, s.uv, 0.034);
      const yb = y + h / 2 + 0.14; FINE.pipe([[x, yb, z], [x + f[0] * (w + 0.3), yb, z + f[1] * (w + 0.3)]], 0.014, TRIMC[1], 5); FINE.pipe([[x, yb + 0.3, z], [x + f[0] * 0.3, yb + 0.02, z + f[1] * 0.3]], 0.01, TRIMC[1], 4); for (const k of [0.25, w]) FINE.pipe([[x + f[0] * k, yb, z + f[1] * k], [x + f[0] * k, y + h / 2 + 0.03, z + f[1] * k]], 0.008, TRIMC[1], 4);
    }
    if (F.awning) { const n = fwd(H); awning(X, Z, n[0], n[1], (o.hw + 0.12) * 2, Math.max(gf - 1.0, o.up + 2.95), col(PLACES.hex(F.awning.color || 0x222222)), 1.15, F.awning.stripe ? col(PLACES.hex(F.awning.stripe)) : null); continue; }
    if (F.awning === false || !s || !awn || s.y > gf) continue;
    const n = fwd(H), aw = clamp(s.w + 0.7, 2.4, 4.6), c = col(AW[Math.floor(hs * 97) % AW.length]); awning(X, Z, n[0], n[1], aw, gf - 1.0, c);
  }
  for (const s of D.bsigns) wallSign(s.x, s.z, s.h, s.y, s.name, { hh: 0.85, maxW: 7.5, sty: ['#39322a', '#efe6d2', 'bold', 'Georgia,serif'], px: 64, push: 0.1 });
  for (const s of D.nums) { const o = OPENINGS.find(o => Math.hypot(o.x - s.x, o.z - s.z) < o.hw + 0.4 && angDiff(o.h, s.h) < 30); if (o) { o.num = s.txt; continue; }      // (where a front is in the way it goes on its glass)
    wallSign(s.x, s.z, s.h, 2.25, s.txt, { hh: 0.26, maxW: 1.2, sty: ['#26282b', '#f5f5f0', 'bold', ''], px: 46, lit: false, thin: true, salt: s.x }); }
  for (const s of D.freesigns) { for (const k of [-0.9, 0.9]) { const f = fwd(s.h); TRIM.as('pmetal').rbox(s.x + f[1] * k - f[0] * 0.02, 1.3, s.z - f[0] * k - f[1] * 0.02, 0.09, 2.6, 0.09, s.h * D2R, col(0x4a4d50)); } wallSign(s.x, s.z, s.h, 2.3, s.name, { hh: 0.5, maxW: 2.6 }); }
}
