// =====================================================================================
// Garage: a small showroom drawn as its own scene. The lineup stands in a row along the
// back wall: one car on each body, each with its own paint and extras, and one more the
// player builds. The car that is picked rolls forward onto the turntable.
// =====================================================================================
const GARAGE = (() => {
  const gs = new THREE.Scene(), cam = new THREE.PerspectiveCamera(38, innerWidth / innerHeight, 0.1, 120), PINKC = C(0xff3d95);
  gs.background = C(0x0a0c10);
  // studio reflections: a few soft light panels in a dark room, so paint and glass pick up clean highlights
  gs.environment = (() => {
    const s = new THREE.Scene(); s.background = new THREE.Color(0.012, 0.013, 0.016);
    const panel = (w, h, x, y, z, rx, ry, k) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ color: new THREE.Color(k, k, k * 1.04), side: THREE.DoubleSide })); m.position.set(x, y, z); m.rotation.set(rx, ry, 0); s.add(m); };
    panel(10, 3.2, 0, 6.5, 0.5, Math.PI / 2, 0, 7); panel(5, 2.2, -8.5, 3, 1.5, 0, Math.PI / 2, 4); panel(5, 2.2, 8.5, 3, -1.5, 0, -Math.PI / 2, 4); panel(8, 1.1, 0, 2.6, -9, 0, 0, 2.2); panel(8, 1.6, 0, 3.2, 9.5, 0, Math.PI, 1.4); panel(40, 40, 0, -0.4, 0, -Math.PI / 2, 0, 0.05);
    return pmrem.fromScene(s, 0.035).texture;
  })();
  gs.add(new THREE.HemisphereLight(0xdfe8ff, 0x1c2026, 0.5));
  const key = new THREE.SpotLight(0xffffff, 2.3, 40, 0.62, 0.65, 1.2); key.position.set(3.5, 9.5, 6.5); key.target.position.set(0, 0.5, 0); key.castShadow = true; key.shadow.mapSize.set(1024, 1024); key.shadow.bias = -0.0005; key.shadow.normalBias = 0.03; key.shadow.camera.near = 3; key.shadow.camera.far = 24; gs.add(key); gs.add(key.target);
  const rim = new THREE.DirectionalLight(0xbcd0ff, 0.75); rim.position.set(-7, 5, -8); gs.add(rim);
  // the room: floor, turntable, walls with light bars, ceiling panels, a sign, and a few things a garage has lying about
  const room = new PB(), glow = new PB(), wall = col(0x171a20), trim = col(0x23272e), lit = col(0xffffff);
  const floorTex = TX.concrete.clone(); floorTex.needsUpdate = true; floorTex.repeat.set(7, 7);
  const floor = new THREE.Mesh(new THREE.PlaneGeometry(44, 44).rotateX(-Math.PI / 2), std({ map: floorTex, color: 0x4a4f58, roughness: 0.36, metalness: 0.3, envMapIntensity: 0.85 })); floor.receiveShadow = true; gs.add(floor);
  const table = new THREE.Mesh(new THREE.CylinderGeometry(3.45, 3.5, 0.07, 72), std({ color: 0x2a2e36, roughness: 0.28, metalness: 0.7 })); table.position.y = 0.035; table.receiveShadow = true; gs.add(table);
  const ringMat = new THREE.MeshBasicMaterial({ color: PINKC, toneMapped: false });
  const ring = new THREE.Mesh(new THREE.TorusGeometry(3.5, 0.028, 8, 120).rotateX(Math.PI / 2), ringMat); ring.position.y = 0.075; gs.add(ring);
  room.box(0, 3.4, -8, 30, 6.8, 0.3, 0, wall); room.box(-12, 3.4, 0, 0.3, 6.8, 30, 0, wall); room.box(12, 3.4, 0, 0.3, 6.8, 30, 0, wall); room.box(0, 6.9, 0, 30, 0.2, 30, 0, col(0x101216));
  for (const x of [-9, -4.5, 4.5, 9]) room.box(x, 3.4, -7.8, 0.35, 6.8, 0.2, 0, trim);
  for (const y of [1.5, 3.7]) for (const x of [-6.75, 0, 6.75]) glow.box(x, y, -7.82, 3.7, 0.09, 0.05, 0, lit);
  for (const z of [-4, 0.5, 5]) for (const x of [-4.2, 4.2]) glow.box(x, 6.78, z, 3.4, 0.05, 1.0, 0, lit);
  room.box(0, 0.08, -7.6, 30, 0.16, 0.5, 0, trim);
  // tire stack, tool chest, shelves with boxes, a floor jack, cones
  const rubber = col(0x0f1012), red = col(0xa3161c), steel = col(0x8b9096), box1 = col(0x6d5a43), box2 = col(0x3d4a5c);
  const tire = new THREE.TorusGeometry(0.31, 0.125, 10, 22).rotateX(Math.PI / 2).toNonIndexed();
  for (const [x, z, n] of [[-10.8, -6.2, 4], [-9.9, -6.5, 3], [-10.4, -5.3, 2]]) for (let i = 0; i < n; i++) room.add(tire, mtx(x + (i % 2) * 0.03, 0.13 + i * 0.255, z), rubber);
  room.box(8.6, 0.55, -6.9, 1.5, 1.1, 0.6, 0, red); for (let i = 0; i < 4; i++) { room.box(8.6, 0.2 + i * 0.24, -6.59, 1.36, 0.02, 0.02, 0, col(0x4d0a0d)); room.box(8.6, 0.3 + i * 0.24, -6.58, 0.5, 0.03, 0.03, 0, steel); } room.box(8.6, 1.13, -6.9, 1.56, 0.05, 0.66, 0, steel);
  for (const y of [1.2, 2.0, 2.8]) room.box(-5.6, y, -7.55, 3.2, 0.05, 0.45, 0, steel); for (const x of [-7.15, -4.05]) room.box(x, 1.5, -7.55, 0.06, 3.0, 0.45, 0, steel);
  { const r = mulberry(31); for (const y of [1.225, 2.025, 2.825]) for (let x = -6.9; x < -4.4; x += 0.5 + r() * 0.35) { const w = 0.3 + r() * 0.2, h = 0.22 + r() * 0.3; room.box(x, y + h / 2, -7.55, w, h, 0.32, 0, r() < 0.5 ? box1 : box2); } }
  room.box(10.3, 0.09, -5.9, 0.34, 0.1, 1.1, 0.5, red); room.box(10.06, 0.3, -5.5, 0.05, 0.05, 0.9, 0.5, steel, -0.5);
  for (const [x, z] of [[10.4, -3.2], [10.7, -2.5]]) { room.cyl(x, 0, z, 0.2, 0.03, col(0xd95f0e)); room.cyl(x, 0.03, z, 0.14, 0.5, col(0xf26a1b), 0.03); }
  const rm = new THREE.Mesh(room.geom(), std({ vertexColors: true, roughness: 0.82, metalness: 0.1 })); rm.receiveShadow = true; rm.castShadow = true; gs.add(rm);
  gs.add(new THREE.Mesh(glow.geom(), new THREE.MeshBasicMaterial({ color: 0xf2f6ff, toneMapped: false })));
  { // the sign on the back wall, redrawn once the road-sign typeface has arrived
    const c = mkCanvas(1024, 192), g = c.getContext('2d'), tex = texFrom(c);
    const paint = () => { g.clearRect(0, 0, 1024, 192); g.fillStyle = '#fff'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.font = '900 150px Overpass,"Arial Narrow",system-ui,sans-serif'; g.fillText('GARAGE', 512, 104); tex.needsUpdate = true; };
    paint(); try { if (document.fonts && document.fonts.load) document.fonts.load('900 150px Overpass').then(paint, () => { }); } catch (e) { }
    const sign = new THREE.Mesh(new THREE.PlaneGeometry(5.6, 1.05), new THREE.MeshBasicMaterial({ map: tex, color: PINKC, transparent: true, toneMapped: false })); sign.position.set(0, 4.75, -7.8); gs.add(sign);
  }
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
  // a side view drawn from the same lines the body is lofted from, in the car's own colors; every picture is to one scale
  function icon(R) {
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
  // a color mixed on the scales has no name of its own, so it gets a plain one from where it sits: dark teal, pale pink, brown
  const HUES = [[15, 'red'], [42, 'orange'], [68, 'yellow'], [95, 'lime'], [158, 'green'], [192, 'teal'], [255, 'blue'], [292, 'purple'], [338, 'pink'], [361, 'red']];
  const colorWord = c => { const [h, s, l] = int2hsl(c); if (l <= 9) return 'black'; if (l >= 93) return 'white'; if (s <= 12) return l < 35 ? 'dark gray' : l > 68 ? 'light gray' : 'gray'; const n = HUES.find(q => h < q[0])[1]; if (n === 'orange' && l < 36) return 'brown'; if (n === 'red' && l > 70) return 'pink'; return (l < 33 ? 'dark ' : l > 71 ? 'pale ' : '') + n; };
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
  function draw(i) { cards[i].pic.innerHTML = icon(SLOTS[i]); }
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
    ringMat.color.copy(C(R.color));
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
    draw(i); if (sel === i) drive(); refresh(); if (onChange) onChange();
  }
  el.plate.addEventListener('input', () => { choose({ plate: el.plate.value }); });
  el.plate.addEventListener('blur', () => { el.plate.value = OWN.plate; });
  el.own.addEventListener('input', () => { choose({ label: el.own.value }); });
  el.own.addEventListener('blur', () => { el.own.value = OWN.label; });
  el.edit.addEventListener('click', () => show('own'));

  // ----------------------------------------------------------------------------- view
  let spin = REST, drag = null, idle = 0, look = new THREE.Vector3();
  function layout() {          // keep the car clear of the panel: beside it on wide screens, above it on narrow ones
    const a = innerWidth / innerHeight, narrow = innerWidth <= 700; cam.aspect = a; cam.fov = a < 0.8 ? 54 : a < 1.25 ? 46 : 40;
    const dist = a < 0.8 ? 12.6 : a < 1.25 ? 10.8 : 10.2, half = Math.tan(cam.fov * D2R / 2) * dist;
    const dx = narrow ? 0 : -Math.min(372, innerWidth * 0.5) / innerWidth * half * a, dy = narrow ? -half * 0.5 : 0;
    cam.position.set(dx, 2.5 + dy * 0.35, dist); look.set(dx, 1.25 + dy, 0); cam.lookAt(look); cam.updateProjectionMatrix();
  }
  function enter() {
    inside = true; view = 'lineup'; for (let i = 0; i < N; i++) if (!slots[i].m) stand(i);
    rowPos = sel; spin = REST; idle = 0; slots.forEach((q, i) => { q.k = i === sel ? 1 : 0; q.yaw = REST; }); layout(); refresh(); update(0, 0);
  }
  function exit() { inside = false; drag = null; }
  function update(dt, t) {
    if (!drag) { idle += dt; if (idle > 1.2) spin += dt * 0.32; }
    rowPos += (sel - rowPos) * Math.min(1, dt * 6); if (calm || Math.abs(sel - rowPos) < 0.002) rowPos = sel;
    let away = false; for (let i = 0; i < N; i++) if (i !== sel && slots[i].k > 0.15) away = true;   // the car that was out goes back before the next comes forward
    for (let i = 0; i < N; i++) {
      const q = slots[i]; if (!q.m) continue;
      if (calm) q.k = i === sel ? 1 : 0; else if (i === sel) { if (!away) q.k = Math.min(1, q.k + dt * 2.6); } else q.k = Math.max(0, q.k - dt * 3.4);
      const e = q.k * q.k * (3 - 2 * q.k), x = (i - rowPos) * GAP * (1 - e);
      if (i === sel && q.k >= 1) q.yaw = spin; else q.yaw += wrap((i === sel ? spin : REST) - q.yaw) * Math.min(1, dt * 6);
      q.hold.position.set(-x, -0.07 * (1 - e), ROWZ * (1 - e)); q.hold.rotation.y = -q.yaw; q.hold.visible = Math.abs(x) < 8.6;        // two each side of the turntable; beyond that the room's own clutter is in the way
      const lit = i === sel && q.k > 0.6; if (lit !== q.lit) { q.lit = lit; q.m.lights(lit ? 1 : 0); }
    }
    ring.scale.setScalar(1 + 0.004 * Math.sin(t * 2));
  }
  const cv = renderer.domElement;
  cv.addEventListener('pointerdown', e => { if (MODE !== 'garage') return; drag = { x: e.clientX, s: spin }; idle = 0; try { cv.setPointerCapture(e.pointerId); } catch (err) { } });
  cv.addEventListener('pointermove', e => { if (drag && MODE === 'garage') { spin = drag.s + (e.clientX - drag.x) * 0.0085; idle = 0; } });
  for (const ev of ['pointerup', 'pointercancel']) cv.addEventListener(ev, () => { drag = null; });
  addEventListener('resize', () => { if (inside) layout(); });
  return {
    scene: gs, camera: cam, enter, exit, update, refresh, layout, rideText, choose, pick, show, icon, own: OWN, slots: SLOTS,   // (icon: the side view of a car, which Leo's garage draws its shelves with too: 86_city.js)
    step: d => { if (view === 'own') { const K = Object.keys(CARS); choose({ car: K[(K.indexOf(OWN.car) + d + K.length) % K.length] }); } else { const on = el.roster.contains(document.activeElement); pick(sel + d); if (on) cards[sel].b.focus({ preventScroll: true }); } },   // the arrow keys: along the row, or through the bodies
    pickId: id => { const i = SLOTS.findIndex(R => R.id === id); if (i >= 0) pick(i); },
    back: () => { if (view !== 'own') return false; show('lineup'); return true; },                                                                              // out of the builder, back to the row
    state: () => ({ pick: SLOTS[sel].id, car: OWN.car, engine: OWN.engine, color: OWN.color, finish: OWN.finish, plate: OWN.plate, name: OWN.label, kit: OWN.opts, accent: OWN.accent }),
    restore: o => { for (const k of ['car', 'color', 'finish', 'plate']) if (o[k] !== undefined) OWN[k] = o[k]; OWN.engine = ENGINES[o.engine] ? o.engine : ENGINE_OF[OWN.car] || 'v6'; OWN.label = carName(o.name); OWN.opts = optsOf(o.kit); if (Number.isInteger(o.accent) && o.accent >= 0 && o.accent <= 0xffffff) OWN.accent = o.accent; OWN.kit = kitOf(); const i = SLOTS.findIndex(R => R.id === o.pick); draw(N - 1); if (slots[N - 1].m) stand(N - 1); sel = i < 0 ? 0 : i; rowPos = sel; drive(); refresh(); },
    view: () => view, sel: () => sel, built: i => slots[i] && slots[i].m, peek: () => slots.map(q => q.hold ? { x: -q.hold.position.x, z: q.hold.position.z, k: q.k, yaw: q.yaw, on: q.hold.visible, lit: q.lit } : null), set onChange(f) { onChange = f; }
  };
})();
