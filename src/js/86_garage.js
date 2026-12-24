// =====================================================================================
// Garage: a small showroom drawn as its own scene. The lineup stands in a row along the
// back wall: one car on each body, each with its own paint and extras, and one more the
// player builds. The car that is picked rolls forward onto the turntable. The other side of the
// garage is the Character screen (86_closet.js): then the turntable is the player's own.
// =====================================================================================
const GARAGE = (() => {
  const gs = new THREE.Scene(), cam = new THREE.PerspectiveCamera(38, innerWidth / innerHeight, 0.1, 120);
  const ROOM = showroom(gs);      // the room itself: 85_showroom.js
  const mount = new THREE.Group(); mount.scale.x = -1; mount.position.y = 0.07; gs.add(mount);   // mirrored like the street, so the cars look the same in both

  // ----------------------------------------------------------------------------- the lineup
  const OWN = { id: 'own', name: 'Your own car', label: '', car: 'sedan', engine: 'v6', color: 0xff5fa8, finish: 'gloss', plate: 'KRK 2026', kit: {} };   // the one the player builds; label is the name they give it
  // What can be added to the car the player builds. opts is what is switched on; the second color is shared by the stripes and the roof; kit is what the car builder is given.
  const RIMS = { silver: undefined, black: 0x1d1e21, gold: 0xc9a24a, white: 0xe9e9e4 }, TOPS = ['none', 'rack', 'box', 'board', 'kayak'], FLAGS = ['stripes', 'roof', 'bars', 'spare', 'snorkel', 'splitter'];
  function optsOf(k) {           // a saved set of extras, with anything that is not one of the known choices left out
    const o = { stripes: false, roof: false, bars: false, spare: false, snorkel: false, splitter: false, wing: 0, top: 'none', rims: 'silver' }; if (!k || typeof k !== 'object') return o;
    for (const f of FLAGS) o[f] = k[f] === true; if (k.wing === 1 || k.wing === 2) o.wing = k.wing; if (TOPS.includes(k.top)) o.top = k.top; if (Object.prototype.hasOwnProperty.call(RIMS, k.rims)) o.rims = k.rims; return o;
  }
  function kitOf() {
    const o = OWN.opts, k = {}; if (o.roof) k.roof = OWN.accent; if (o.stripes) k.stripes = OWN.accent; if (o.wing) k.wing = o.wing; if (o.top !== 'none') { k.rack = 1; if (o.top !== 'rack') k.load = o.top; }
    for (const f of ['bars', 'spare', 'snorkel', 'splitter']) if (o[f]) k[f] = 1; if (RIMS[o.rims] !== undefined) k.rims = RIMS[o.rims]; return k;
  }
  OWN.opts = optsOf(null); OWN.accent = 0xf3f3ee;
  // a color as a place on three scales (which color, how strong, how light) and back again
  const hsl2int = (h, s, l) => { s /= 100; l /= 100; const a = s * Math.min(l, 1 - l), f = n => { const k = (n + h / 30) % 12; return Math.round(255 * (l - a * Math.max(-1, Math.min(k - 3, 9 - k, 1)))); }; return f(0) << 16 | f(8) << 8 | f(4); };
  const int2hsl = c => { const r = (c >> 16 & 255) / 255, g = (c >> 8 & 255) / 255, b = (c & 255) / 255, mx = Math.max(r, g, b), mn = Math.min(r, g, b), l = (mx + mn) / 2, d = mx - mn; let h = 0, s = 0; if (d > 1e-6) { s = d / (1 - Math.abs(2 * l - 1)); h = 60 * (mx === r ? ((g - b) / d + 6) % 6 : mx === g ? (b - r) / d + 2 : (r - g) / d + 4); } return [Math.round(h), Math.round(s * 100), Math.round(l * 100)]; };
  const SLOTS = ROSTER.concat([OWN]), N = SLOTS.length, GAP = 3.35, ROWZ = -4.6, REST = 0.6;
  const slots = SLOTS.map(() => ({ m: null, hold: null, k: 0, yaw: REST, lit: false }));
  const hex = v => '#' + v.toString(16).padStart(6, '0'), wrap = a => { while (a > Math.PI) a -= 2 * Math.PI; while (a < -Math.PI) a += 2 * Math.PI; return a; };
  const calm = !!(window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches);   // then cars change places without the rolling about
  let sel = 0, rowPos = 0, view = 'lineup', inside = false, onChange = null;
  function stand(i) {            // build the car for a place in the row (again, if it has changed shape)
    const q = slots[i]; if (!q.hold) { q.hold = new THREE.Group(); mount.add(q.hold); } if (q.m) dropHero(q.m);
    q.m = buildCar(SLOTS[i], true); q.hold.add(q.m.root); q.lit = false;
  }
  // ---- pictures for the menus: taken of the cars themselves, in this room's light, and kept; every one is to one scale
  const PICS = new Map(), WANT = new Map(), shotCam = new THREE.PerspectiveCamera(4.86, 5.6 / 2.32, 5, 60), stage = new THREE.Group(); let busy = 0; stage.scale.x = -1; stage.position.y = 0.07; gs.add(stage);
  { const a = 0.62, e = 0.10, d = 28, y = 1.14; shotCam.position.set(-Math.cos(a) * Math.cos(e) * d, y + Math.sin(e) * d, Math.sin(a) * Math.cos(e) * d); shotCam.lookAt(0, y, 0); }
  const picKey = R => [R.car, R.color, R.finish || 'gloss', (R.plate || '').replace(/[^\w ]/g, ''), JSON.stringify(R.kit || {}).replace(/"/g, '')].join(' '), picHTML = src => '<svg viewBox="0 0 5.6 2.32" aria-hidden="true"><image href="' + src + '" width="5.6" height="2.32"/></svg>';
  function shoot(R, k = picKey(R)) {
    if (PICS.has(k)) return PICS.get(k); const own = slots.find((q, i) => q.m && picKey(SLOTS[i]) === k), m = own ? own.m : buildCar(R, true), G = [GU.uHeadP, GU.uSpotP, GU.uLampK], g = G.map(u => u.value.clone()), wet = GU.uWet.value, ex = renderer.toneMappingExposure, z = (m.cg.zF + m.cg.zR) / 2;
    stage.add(m.root); m.root.position.z -= z; m.lights(1); for (const u of G) u.value.set(0, 0, 0, 0); GU.uWet.value = 0; renderer.toneMappingExposure = 0.86; let c = null;
    try { c = ROOM.studio(stage, () => POST.snap(gs, shotCam, 800, 332, ROOM.look.grade)); } finally { m.root.position.z += z; if (own) { own.hold.add(m.root); m.lights(own.lit ? 1 : 0); } else dropHero(m); G.forEach((u, i) => u.value.copy(g[i])); GU.uWet.value = wet; renderer.toneMappingExposure = ex; }
    const src = c.toDataURL(); PICS.set(k, src); if (PICS.size > 40) PICS.delete(PICS.keys().next().value); return src;
  }
  function icon(R, now) {        // (now: take it at once. Otherwise it is taken when there is a moment, and the drawn side view stands in for it until then)
    const k = picKey(R); if (!POST.on) return side(R); if (now || PICS.has(k)) return picHTML(shoot(R, k)); WANT.set(k, Object.assign({}, R)); if (!busy) busy = setTimeout(develop, 60); return side(R).replace('<svg ', '<svg data-pic="' + k + '" ');
  }
  function develop() {
    busy = 0; const w = WANT.entries().next().value; if (!w) return; WANT.delete(w[0]); const at = [...document.querySelectorAll('svg[data-pic]')].filter(e => e.getAttribute('data-pic') === w[0]);
    if (at.length) { const h = picHTML(shoot(w[1], w[0])); for (const e of at) e.outerHTML = h; } if (WANT.size) busy = setTimeout(develop, 30);      // (nobody waits for it any more: it is left)
  }
  // a side view drawn from the same lines the body is lofted from, in the car's own colors
  function side(R) {
    const s = CAR_SPEC[R.car], S = carShape(s), K = R.kit || {}, zR = S.zR, zF = S.zF, c = s.cabin, P = hex(R.color), Rf = K.roof !== undefined ? hex(K.roof) : P, f = v => v.toFixed(3), X = z => f(2.8 + z), Y = y => f(2.24 - y);
    let d = ''; const n = 44; for (let i = 0; i <= n; i++) { const z = zR + (zF - zR) * i / n; d += (i ? 'L' : 'M') + X(z) + ' ' + Y(S.sec(z).yt); } for (let i = 2 * n; i >= 0; i--) { const z = zR + (zF - zR) * i / (2 * n); d += 'L' + X(z) + ' ' + Y(S.yB(z)); }
    const yb = z => c[0][1] + (c[3][1] - c[0][1]) * (z - c[0][0]) / (c[3][0] - c[0][0]) + 0.025, edge = (a, b, sh, y) => { const t = (y - a[1]) / (b[1] - a[1]); return [a[0] + sh + (b[0] - a[0]) * t, y]; };
    const yt = Math.min(c[1][1], c[2][1]) - 0.07, g = [edge(c[0], c[1], 0.1, yb(c[0][0] + 0.1)), edge(c[0], c[1], 0.1, yt), edge(c[3], c[2], -0.12, yt), edge(c[3], c[2], -0.12, yb(c[3][0] - 0.12))];
    const poly = (pts, fill) => '<path d="' + pts.map((q, i) => (i ? 'L' : 'M') + X(q[0]) + ' ' + Y(q[1])).join('') + 'Z" fill="' + fill + '"/>', rect = (z0, z1, y0, y1, fill, r = 0) => '<rect x="' + X(z0) + '" y="' + Y(y1) + '" width="' + f(z1 - z0) + '" height="' + f(y1 - y0) + '" rx="' + r + '" fill="' + fill + '"/>';
    const zr0 = c[1][0], zr1 = c[2][0], rt = Math.max(c[1][1], c[2][1]) + 0.03, dk = '#191a1d', rim = K.rims !== undefined ? hex(K.rims) : '#c6cacf'; let o = '<ellipse cx="2.8" cy="2.25" rx="' + f((zF - zR) / 2 + 0.12) + '" ry="0.045" fill="rgba(0,0,0,.5)"/>';
    if (K.spare) o += '<circle cx="' + X(zR - 0.13) + '" cy="' + Y(S.yT(zR) + 0.12) + '" r="' + s.wr + '" fill="#3d4047"/>';
    o += '<path d="' + d + 'Z" fill="' + P + '"/>' + poly(c, Rf) + poly(g, '#1a2430'); for (const p of s.pillars) o += rect(p - 0.045, p + 0.045, yb(p) - 0.03, yt + 0.02, Rf);
    o += rect(zF - 0.1, zF + 0.01, S.yT(zF) - 0.17, S.yT(zF) - 0.05, '#fff2c8', 0.02) + rect(zR - 0.01, zR + 0.09, S.yT(zR) - 0.2, S.yT(zR) - 0.06, '#d21f1f', 0.02);
    for (const ax of [s.axF, s.axR]) o += '<circle cx="' + X(ax) + '" cy="' + Y(s.wr) + '" r="' + s.wr + '" fill="#131417"/><circle cx="' + X(ax) + '" cy="' + Y(s.wr) + '" r="' + f(s.wr * 0.6) + '" fill="' + rim + '"/><circle cx="' + X(ax) + '" cy="' + Y(s.wr) + '" r="' + f(s.wr * 0.17) + '" fill="#70757c"/>';
    if (K.wing > 1) o += rect(zR + 0.28, zR + 0.36, S.yT(zR + 0.32), S.yT(zR + 0.32) + 0.24, dk) + rect(zR + 0.12, zR + 0.5, S.yT(zR + 0.32) + 0.22, S.yT(zR + 0.32) + 0.27, P, 0.02); else if (K.wing) o += rect(zR, zR + 0.2, S.yT(zR + 0.09), S.yT(zR + 0.09) + 0.07, P, 0.02);
    if (K.splitter) o += rect(zF - 0.16, zF + 0.08, S.yB(zF), S.yB(zF) + 0.04, dk);
    if (K.rack) { o += rect(zr0 + 0.14, zr1 - 0.12, rt + 0.03, rt + 0.08, '#4a4d54'); const zm = (zr0 + zr1) / 2, ry = rt + 0.08;
      if (K.load === 'box') o += rect(zm - 0.9, zm + 0.85, ry, ry + 0.3, '#646a73', 0.1); if (K.load === 'board') o += rect(zm - 1.15, zm + 0.95, ry, ry + 0.08, '#f4efe2', 0.04); if (K.load === 'kayak') o += rect(zm - 1.4, zm + 2.2, ry, ry + 0.28, '#d8321e', 0.14); }
    if (K.bars) { o += rect(zF + 0.04, zF + 0.11, S.yB(zF) + 0.03, S.yT(zF) + 0.04, dk); o += rect(zr1 - 0.26, zr1 - 0.14, rt + 0.03, rt + 0.16, dk) + rect(zr1 - 0.15, zr1 - 0.12, rt + 0.06, rt + 0.14, '#fff2c8'); }
    if (K.snorkel) o += '<path d="M' + X(c[3][0] + 0.03) + ' ' + Y(c[3][1]) + 'L' + X(c[2][0] + 0.03) + ' ' + Y(c[2][1] + 0.12) + '" stroke="' + dk + '" stroke-width="0.07" stroke-linecap="round"/>';
    return '<svg viewBox="0 0 5.6 2.32" aria-hidden="true">' + o + '</svg>';
  }

  // ----------------------------------------------------------------------------- the panel and the card by the car
  const el = { box: $('garage'), roster: $('gRoster'), own: $('gOwnName'), cars: $('gCars'), bars: $('gBars'), paints: $('gPaints'), fin: $('gFinish'), plate: $('gPlate'), name: $('gName'), title: $('gTitle'), back: $('gBackT'), kind: $('gcKind'), cname: $('gcName'), line: $('gcLine'), edit: $('gcEdit') };
  const mk = (tag, cls, txt) => { const e = document.createElement(tag); if (cls) e.className = cls; if (txt !== undefined) e.textContent = txt; return e; };
  // a color mixed on the scales has no name of its own, so it gets the one people would call it by: that of the nearest of these, measured as the eye does (Oklab), hue before lightness
  const NAMES = 'black 121316,charcoal 2e3237,dark gray 4b4f54,gray 7f8488,light gray b9bcc0,silver c9ccd0,white f6f6f3,cream f3ead6,cream efdfba,beige dcccb0,stone b9b2a4,sand d8bf94,tan c49a6c,camel b8894f,khaki a29a70,brown 6b4527,dark brown 3f2818,light brown 96694a,chestnut 7a4428,rust 9c4a1f,terracotta c06a48,burnt orange c8621c,orange f0741a,orange e06a26,pale orange f7b27a,peach f8c3a2,coral f4705c,red d0202a,dark red 8c1822,burgundy 5e1a2a,pink f594ba,pale pink f7cdd8,dusty pink c98d97,hot pink ff5fa8,magenta d0209a,plum 5c2a4f,purple 6a32a8,dark purple 3b2060,lavender b9a2e0,navy 1f2c4d,dark blue 1c3672,royal blue 2448c0,blue 2f6fc0,light blue 86b4ea,sky blue 55b0f0,pale blue c6dcf0,blue 46658f,blue gray 64748a,teal 127c80,dark teal 0f4a50,turquoise 2cc2bd,mint a8e3c6,dark green 1f4a30,green 2f9a48,light green 8fd080,lime a4d62a,olive 5b5f33,olive 80802a,sage 98a78a,mustard c9a227,yellow f4cf2a,pale yellow f5eaa4,gold d2a63c'.split(',').map(s => [s.slice(0, -7), lab(parseInt(s.slice(-6), 16))]);
  function lab(c) { const f = v => { v = (v & 255) / 255; return v <= 0.04045 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4); }, r = f(c >> 16), g = f(c >> 8), b = f(c), l = Math.cbrt(0.41222 * r + 0.53633 * g + 0.05145 * b), m = Math.cbrt(0.21190 * r + 0.68070 * g + 0.10740 * b), s = Math.cbrt(0.08830 * r + 0.28172 * g + 0.62998 * b); return [0.21045 * l + 0.79362 * m - 0.00407 * s, 1.97800 * l - 2.42859 * m + 0.45059 * s, 0.02590 * l + 0.78277 * m - 0.80868 * s]; }
  const colorWord = c => { const [L, a, b] = lab(c), flat = Math.hypot(a, b) < 0.014; let best = '', d = 9; for (const [n, q] of NAMES) { if (flat && Math.hypot(q[1], q[2]) > 0.014) continue; const e = 0.45 * (L - q[0]) * (L - q[0]) + (a - q[1]) * (a - q[1]) + (b - q[2]) * (b - q[2]); if (e < d) { d = e; best = n; } } return best; };
  const paintName = c => { const p = PAINTS.find(q => q[1] === c); return p ? p[0].toLowerCase() : colorWord(c); };
  const ownText = () => CARS[OWN.car].name + ' with a ' + ENGINES[OWN.engine].name + ' in ' + paintName(OWN.color) + (OWN.finish !== 'gloss' ? ', ' + FINISHES[OWN.finish].name.toLowerCase() : '');
  const low = n => /^(SUV|4x4)/.test(n) ? n : n.charAt(0).toLowerCase() + n.slice(1);
  const rideText = () => { const R = SLOTS[sel]; return R !== OWN ? R.name + ', the ' + low(CARS[R.car].name) : OWN.label ? OWN.label + ', your own ' + low(CARS[OWN.car].name) : 'Your own ' + low(ownText()); };   // what the home screen says is in the garage
  const cards = SLOTS.map((R, i) => { const b = mk('button', R === OWN ? 'own' : ''), pic = mk('span', 'pic'); b.type = 'button'; b.setAttribute('role', 'radio'); b.dataset.id = R.id; const t = mk('b', '', R === OWN ? 'Create your own' : R.name), d = mk('small', '', R === OWN ? 'Any body, any color, your plate' : CARS[R.car].name); b.appendChild(pic); b.appendChild(t); b.appendChild(d); b.addEventListener('click', () => { pick(i); if (R === OWN) show('own'); }); el.roster.appendChild(b); return { b, pic, t, d }; });
  const BAR_NAMES = ['Top speed', 'Pick-up', 'Agility'], barFill = [];
  for (const k of Object.keys(CARS)) { const b = mk('button', '', CARS[k].name); b.type = 'button'; b.setAttribute('role', 'radio'); b.dataset.car = k; b.addEventListener('click', () => choose({ car: k })); el.cars.appendChild(b); }
  const engEl = $('gEng'), engL = $('gEngL');
  for (const k of Object.keys(ENGINES)) { const b = mk('button', '', ENGINES[k].name); b.type = 'button'; b.setAttribute('role', 'radio'); b.dataset.e = k; b.addEventListener('click', () => { choose({ engine: k }); engineRev(k); }); engEl.appendChild(b); }   // picking one gives it a rev, so it can be heard
  for (const n of BAR_NAMES) { const t = mk('div', 'track'), i = mk('i'); t.appendChild(i); el.bars.appendChild(mk('span', '', n)); el.bars.appendChild(t); barFill.push(i); }
  for (const [n, c] of PAINTS) { const b = mk('button'); b.type = 'button'; b.setAttribute('role', 'radio'); b.setAttribute('aria-label', n); b.title = n; b.dataset.c = c; b.style.background = hex(c); b.addEventListener('click', () => choose({ color: c })); el.paints.appendChild(b); }
  for (const k of Object.keys(FINISHES)) { const b = mk('button', '', FINISHES[k].name); b.type = 'button'; b.setAttribute('role', 'radio'); b.dataset.f = k; b.addEventListener('click', () => choose({ finish: k })); el.fin.appendChild(b); }
  // the paint on three scales, and the extras
  const mixEl = { h: $('gHue'), s: $('gSat'), l: $('gLum') }, kitEl = $('gKit'), RAINBOW = 'linear-gradient(90deg,#f00,#ff0,#0f0,#0ff,#00f,#f0f,#f00)'; let mix = [330, 100, 69], mixOf = -1, soon = 0, pend = null;
  const later = fn => { if (window.TEST) { fn(); return; } pend = fn; if (!soon) soon = requestAnimationFrame(() => { soon = 0; const f = pend; pend = null; if (f) f(); }); };   // a scale being dragged changes the car once a frame, not once an event
  for (const k of ['h', 's', 'l']) mixEl[k].addEventListener('input', () => { mix = [+mixEl.h.value, +mixEl.s.value, +mixEl.l.value]; const c = hsl2int(mix[0], mix[1], mix[2]); mixOf = c; later(() => choose({ color: c })); });
  mixEl.h.style.background = RAINBOW;
  const chips = mk('div', 'chips'); for (const [l, k] of [['Stripes', 'stripes'], ['Roof in a second color', 'roof'], ['Bull bar and roof lamps', 'bars'], ['Spare on the back', 'spare'], ['Snorkel', 'snorkel'], ['Front splitter', 'splitter']]) { const b = mk('button', '', l); b.type = 'button'; b.dataset.k = k; b.addEventListener('click', () => choose({ opts: { [k]: !OWN.opts[k] } })); chips.appendChild(b); }
  kitEl.appendChild(chips);
  const second = mk('div', 'second'), acc = mk('div', 'paints'), accMix = mk('div', 'mix'), accLab = mk('label'), accHue = document.createElement('input'); acc.setAttribute('role', 'radiogroup'); acc.setAttribute('aria-label', 'Second color');
  for (const [n, c] of [['White', 0xf3f3ee], ['Black', 0x17181b], ['Silver', 0xb8bcc2], ['Red', 0xc8102e], ['Yellow', 0xf2c21a], ['Blue', 0x1c3fae], ['Pink', 0xff5fa8], ['Lime', 0x8ccf2f]]) { const b = mk('button'); b.type = 'button'; b.setAttribute('role', 'radio'); b.setAttribute('aria-label', n); b.title = n; b.dataset.c = c; b.style.background = hex(c); b.addEventListener('click', () => choose({ accent: c })); acc.appendChild(b); }
  accHue.type = 'range'; accHue.min = 0; accHue.max = 360; accHue.step = 1; accHue.id = 'gHue2'; accHue.setAttribute('aria-label', 'Second color'); accHue.style.background = RAINBOW; accHue.addEventListener('input', () => { const c = hsl2int(+accHue.value, 85, 52); later(() => choose({ accent: c })); });
  accLab.appendChild(mk('span', '', '2nd color')); accLab.appendChild(accHue); accMix.appendChild(accLab); second.appendChild(acc); second.appendChild(accMix); kitEl.appendChild(second);
  const segRow = (label, key, items) => { const row = mk('div', 'row'), seg = mk('div', 'seg'); seg.setAttribute('role', 'radiogroup'); seg.setAttribute('aria-label', label); row.appendChild(mk('span', '', label)); for (const [l, v] of items) { const b = mk('button', '', l); b.type = 'button'; b.setAttribute('role', 'radio'); b.dataset.v = v; b.addEventListener('click', () => choose({ opts: { [key]: v } })); seg.appendChild(b); } row.appendChild(seg); kitEl.appendChild(row); return seg; };
  const segs = { wing: segRow('Spoiler', 'wing', [['None', 0], ['Lip', 1], ['Wing', 2]]), top: segRow('Roof', 'top', [['Bare', 'none'], ['Rack', 'rack'], ['Box', 'box'], ['Board', 'board'], ['Kayak', 'kayak']]), rims: segRow('Wheels', 'rims', [['Silver', 'silver'], ['Black', 'black'], ['Gold', 'gold'], ['White', 'white']]) };
  let shown = false, soonPic = 0; const draw = i => { cards[i].pic.innerHTML = shown ? icon(SLOTS[i], true) : side(SLOTS[i]); };      // (the first visit takes the pictures: before that nobody sees them)
  for (let i = 0; i < N; i++) draw(i);
  function refresh() {
    const R = SLOTS[sel], own = R === OWN; el.box.dataset.view = view; el.box.dataset.own = own ? 1 : 0;
    cards.forEach((c, i) => c.b.setAttribute('aria-checked', String(i === sel)));
    for (const b of el.cars.children) b.setAttribute('aria-checked', String(b.dataset.car === OWN.car));
    for (const b of el.paints.children) b.setAttribute('aria-checked', String(+b.dataset.c === OWN.color));
    for (const b of el.fin.children) b.setAttribute('aria-checked', String(b.dataset.f === OWN.finish));
    for (const b of engEl.children) b.setAttribute('aria-checked', String(b.dataset.e === OWN.engine));
    { const t = tuneOf(OWN), e = ENGINES[OWN.engine]; engL.textContent = e.name + ': ' + e.blurb + '. Top speed ' + e.top + ' mph, 0 to 60 in ' + (() => { let v = 0, n = 0; while (v < 26.8 && n < 6000) { v += (t.acc * (1 - Math.pow(v / t.vmax, 1.5)) - 0.22 - STREET_DRAG * v * v) / 60; if (t.gov) v = Math.min(v, t.gov); n++; } return (n / 60).toFixed(1); })() + ' s.'; }
    carBars(tuneOf(R)).forEach((v, i) => { barFill[i].style.width = Math.round(v * 100) + '%'; });
    el.title.textContent = view === 'own' ? 'Your own car' : 'Garage'; el.back.textContent = view === 'own' ? 'Lineup' : 'Home';
    el.name.textContent = view === 'own' ? 'Name it and make it yours.' : 'Ten cars, each one different. Pick one, or build your own.';
    cards[N - 1].t.textContent = OWN.label || 'Create your own'; cards[N - 1].d.textContent = OWN.label ? 'Your own car. Change it any time' : 'Any body, any color, your plate';
    $('gHint').textContent = (view === 'own' ? 'Arrow keys change the body. ' : 'Arrow keys move along the lineup. ') + 'Drag the car to turn it around.';
    el.kind.textContent = own ? 'Built by you' : CARS[R.car].name + ' · ' + ENGINES[tuneOf(R).engine].name; el.cname.textContent = own && OWN.label ? OWN.label : R.name; el.line.textContent = own ? ownText() + '. ' + CARS[OWN.car].blurb : R.line;
    if (document.activeElement !== el.plate) el.plate.value = OWN.plate; if (document.activeElement !== el.own) el.own.value = OWN.label;
    if (OWN.color !== mixOf) { mix = int2hsl(OWN.color); mixOf = OWN.color; }   // a color picked from the swatches moves the scales to match
    mixEl.h.value = mix[0]; mixEl.s.value = mix[1]; mixEl.l.value = mix[2]; mixEl.s.style.background = 'linear-gradient(90deg,hsl(' + mix[0] + ',0%,' + mix[2] + '%),hsl(' + mix[0] + ',100%,' + mix[2] + '%))'; mixEl.l.style.background = 'linear-gradient(90deg,#000,hsl(' + mix[0] + ',' + mix[1] + '%,50%),#fff)';
    for (const b of chips.children) b.setAttribute('aria-pressed', String(!!OWN.opts[b.dataset.k])); for (const k in segs) for (const b of segs[k].children) b.setAttribute('aria-checked', String(b.dataset.v === String(OWN.opts[k])));
    for (const b of acc.children) b.setAttribute('aria-checked', String(+b.dataset.c === OWN.accent)); kitEl.classList.toggle('two', OWN.opts.stripes || OWN.opts.roof); if (document.activeElement !== accHue) accHue.value = int2hsl(OWN.accent)[0];
    ROOM.tint(C(R.color));
  }
  function drive() {             // the car on the turntable is the car that goes out on the road
    const R = SLOTS[sel]; setRide({ car: R.car, engine: R.engine || null, color: R.color, finish: R.finish, plate: R.plate, kit: R.kit || {} }); RIDE.id = R.id;
  }
  function pick(i, quiet) {      // bring another car forward
    i = ((i % N) + N) % N; if (i !== sel) { sel = i; spin = REST; idle = 0; } drive(); refresh(); if (onChange && !quiet) onChange();
  }
  function show(v) { view = v; refresh(); }
  function choose(o) {           // change the car the player builds: a new body or different extras mean a new car, the rest is paint (which a scale being dragged changes every frame, so it has to stay cheap)
    const was = kitShape(OWN.kit), plate0 = OWN.plate, body = o.car && o.car !== OWN.car, { opts, ...rest } = o; if (opts) Object.assign(OWN.opts, opts); Object.assign(OWN, rest);
    OWN.plate = plateText(OWN.plate) || 'KRK 2026'; OWN.label = carName(OWN.label); OWN.kit = kitOf(); const i = N - 1, q = slots[i], fresh = body || kitShape(OWN.kit) !== was;   // a second color that only changes its shade is paint too
    if (q.m) { if (fresh) stand(i); else { paintLike(q.m.paintMat, OWN); tintKit(q.m, OWN.kit); if (OWN.plate !== plate0) { drawPlate(q.m.plateG, OWN.plate); q.m.plateTex.needsUpdate = true; } } }
    if (shown) { clearTimeout(soonPic); soonPic = setTimeout(draw, 150, i); } else draw(i); if (sel === i) drive(); refresh(); if (onChange) onChange();      // (its picture is taken once the scales come to rest)
  }
  el.plate.addEventListener('input', () => { choose({ plate: el.plate.value }); });
  el.plate.addEventListener('blur', () => { el.plate.value = OWN.plate; });
  el.own.addEventListener('input', () => { choose({ label: el.own.value }); });
  el.own.addEventListener('blur', () => { el.own.value = OWN.label; });
  el.edit.addEventListener('click', () => show('own'));

  // ----------------------------------------------------------------------------- view
  let spin = REST, drag = null, idle = 0; const look = new THREE.Vector3(), eye = { pos: new THREE.Vector3(), look, fov: 40 };
  function layout() {          // keep the car clear of the panel: beside it on wide screens, above it on narrow ones
    const a = innerWidth / innerHeight, narrow = innerWidth <= 700; cam.aspect = a; cam.fov = a < 0.8 ? 54 : a < 1.25 ? 46 : 40;
    const dist = a < 0.8 ? 12.6 : a < 1.25 ? 10.8 : 10.2, half = Math.tan(cam.fov * D2R / 2) * dist;
    const dx = narrow ? 0 : -Math.min(372, innerWidth * 0.5) / innerWidth * half * a, dy = narrow ? -half * 0.5 : 0;
    eye.pos.set(dx, 2.5 + dy * 0.35, dist); eye.fov = cam.fov; look.set(dx, 1.25 + dy, 0); cam.position.copy(eye.pos); cam.lookAt(look); if (cam.view) cam.clearViewOffset(); cam.updateProjectionMatrix(); CLOSET.layout();
  }
  function enter() {
    inside = true; view = 'lineup'; for (let i = 0; i < N; i++) if (!slots[i].m) stand(i); if (!shown) { shown = true; for (let i = 0; i < N; i++) draw(i); }
    rowPos = sel; spin = REST; idle = 0; slots.forEach((q, i) => { q.k = i === sel && !CLOSET.on() ? 1 : 0; q.yaw = REST; }); CLOSET.enter(); layout(); refresh(); update(0, 0);
  }
  function exit() { inside = false; drag = null; CLOSET.exit(); }
  // The shaders under the lamps of this room, one after the other: got ready once the game has begun, while the player looks at the home screen or stands somewhere (90_main.js), a little at a time so that nobody notices. When
  // the garage is opened, whatever is missing yet is made under the fade: the cars always are, the first time
  const ahead = (() => {
    const one = new THREE.Scene(), slow = !renderer.getContext().getExtension('KHR_parallel_shader_compile') && !TEST.ahead, kept = []; let L = null, now = null, rest = 1.5;
    function list() {              // a mesh for each material there is in here (those of a car on a corner of a car, since none is built yet)
      const g = new THREE.BufferGeometry(), px = new THREE.DataTexture(new Uint8Array(4), 1, 1), seen = new Set(), out = [], add = (geo, m) => { if (!m || seen.has(m)) return; seen.add(m); out.push(new THREE.Mesh(geo, m)); }; for (const n of ['position', 'normal', 'color', 'uv']) g.setAttribute(n, new THREE.BufferAttribute(new Float32Array(9), 3));
      for (const l of gs.children) if (l.isLight) { const c = l.clone(); one.add(c); } one.environment = gs.environment; CLOSET.mats(add); gs.traverse(o => { if (o.isMesh && !Array.isArray(o.material)) add(o.geometry, o.material); });
      for (const m of [carMat({ hero: 1 }), carMat({ hero: 1, glass: 1 }), std({ map: px, emissiveMap: px, emissive: 0xffffff, emissiveIntensity: 0, roughness: 0.42 }), new THREE.MeshBasicMaterial({ map: px, toneMapped: false })]) { kept.push(m); add(g, m); } add(g, carAOMat); return out;      // (kept: a shader lives as long as something that uses it)
    }
    return dt => {                 // called once a frame, while there is time -> true: they are all there
      if (slow || !POST.on || L && !L.length && !now) return true; if (now) { if (now.ready()) { now.take(); one.remove(now.m); now = null; if (!L.length) PORTRAIT.of('You', true); } return; }      // (with the last of them there, the player's own picture for the talks can be taken in no time: 86_portrait.js)
      if ((rest -= Math.min(dt, 0.05)) > 0) return; rest = 0.15;
      if (!L) { L = list(); return; } const m = L.shift(); one.add(m); now = POST.ahead(one, cam); now.m = m;
    };
  })();
  function update(dt, t) {
    if (!drag) { idle += dt; if (idle > 1.2) spin += dt * 0.32; }
    rowPos += (sel - rowPos) * Math.min(1, dt * 6); if (calm || Math.abs(sel - rowPos) < 0.002) rowPos = sel;
    const out = CLOSET.on() ? -1 : sel; let away = !CLOSET.clear(), seen = 0; for (let i = 0; i < N; i++) if (i !== sel && slots[i].k > 0.15) away = true;   // the car that was out goes back before the next comes forward (and nobody may be standing there)
    for (let i = 0; i < N; i++) {
      const q = slots[i]; if (!q.m) continue;
      if (calm) q.k = i === out ? 1 : 0; else if (i === out) { if (!away) q.k = Math.min(1, q.k + dt * 2.6); } else q.k = Math.max(0, q.k - dt * 3.4);
      const e = q.k * q.k * (3 - 2 * q.k), x = (i - rowPos) * GAP * (1 - e);
      if (i === out && q.k >= 1) q.yaw = spin; else q.yaw += wrap((i === out ? spin : REST) - q.yaw) * Math.min(1, dt * 6);
      q.hold.position.set(-x, -0.07 * (1 - e), ROWZ * (1 - e)); q.hold.rotation.y = -q.yaw; q.hold.visible = Math.abs(x) < 8.6;        // two each side of the turntable; beyond that the room's own clutter is in the way
      if (q.hold.visible && seen < 6) ROOM.car(seen++, x, ROWZ * (1 - e), q.yaw);
      const lit = i === sel && q.k > 0.6; if (lit !== q.lit) { q.lit = lit; q.m.lights(lit ? 1 : 0); }
    }
    while (seen < 6) ROOM.car(seen++, 0, 99, 0); ROOM.pulse(t); CLOSET.update(dt, t);
  }
  const cv = renderer.domElement;
  cv.addEventListener('pointerdown', e => { if (MODE !== 'garage' || CLOSET.on()) return; drag = { x: e.clientX, s: spin }; idle = 0; try { cv.setPointerCapture(e.pointerId); } catch (err) { } });
  cv.addEventListener('pointermove', e => { if (drag && MODE === 'garage') { spin = drag.s + (e.clientX - drag.x) * 0.0085; idle = 0; } });
  for (const ev of ['pointerup', 'pointercancel']) cv.addEventListener(ev, () => { drag = null; });
  addEventListener('resize', () => { if (inside) layout(); });
  return {
    scene: gs, camera: cam, look: ROOM.look, room: ROOM, mount, eye, colorWord, enter, exit, ahead, update, refresh, layout, rideText, choose, pick, show, icon, own: OWN, slots: SLOTS,   // (icon: the side view of a car, which Leo's garage draws its shelves with too: 86_city.js)
    step: d => { if (view === 'own') { const K = Object.keys(CARS); choose({ car: K[(K.indexOf(OWN.car) + d + K.length) % K.length] }); } else { const on = el.roster.contains(document.activeElement); pick(sel + d); if (on) cards[sel].b.focus({ preventScroll: true }); } },   // the arrow keys: along the row, or through the bodies
    pickId: id => { const i = SLOTS.findIndex(R => R.id === id); if (i >= 0) pick(i); },
    back: () => { if (view !== 'own') return false; show('lineup'); return true; },                                                                              // out of the builder, back to the row
    state: () => ({ pick: SLOTS[sel].id, car: OWN.car, engine: OWN.engine, color: OWN.color, finish: OWN.finish, plate: OWN.plate, name: OWN.label, kit: OWN.opts, accent: OWN.accent }),
    restore: o => { for (const k of ['car', 'color', 'finish', 'plate']) if (o[k] !== undefined) OWN[k] = o[k]; OWN.engine = ENGINES[o.engine] ? o.engine : ENGINE_OF[OWN.car] || 'v6'; OWN.label = carName(o.name); OWN.opts = optsOf(o.kit); if (Number.isInteger(o.accent) && o.accent >= 0 && o.accent <= 0xffffff) OWN.accent = o.accent; OWN.kit = kitOf(); const i = SLOTS.findIndex(R => R.id === o.pick); draw(N - 1); if (slots[N - 1].m) stand(N - 1); sel = i < 0 ? 0 : i; rowPos = sel; drive(); refresh(); },
    view: () => view, sel: () => sel, built: i => slots[i] && slots[i].m, peek: () => slots.map(q => q.hold ? { x: -q.hold.position.x, z: q.hold.position.z, k: q.k, yaw: q.yaw, on: q.hold.visible, lit: q.lit } : null), set onChange(f) { onChange = f; }
  };
})();
