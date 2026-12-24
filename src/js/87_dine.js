// =====================================================================================
// Eating out, from the door to the check. At a table one sits down (87_seated.js), opens the menu that lies there (87_menucard.js, 87_print.js) and points at what one wants; somebody comes and writes it down, brings
// the drink and then the plate; one eats and drinks (the hands are MANNERS, 87_manners.js), and it gets less; then the check, a tip if one likes, and up again. At a counter one orders standing, pays, sees it made,
// takes it, and sits down with it or walks out into the street with it. In free driving nothing costs anything.
//   DINE.menu(poi)          what a place has (KITCHEN.menu)
//   DINE.sit(seat mark), DINE.counter()    sit down there; order at the counter: in the place the player is in
//   DINE.on()               whether they are at it. DINE.state(). DINE.carries(): whether they walk about with something of it in their hands
//   DINE.update(dt)         each step. DINE.frame(): once a picture, when everybody stands where they will be seen: what is in the hands goes along with them. It gives back what the lens is sharp on (POST.render, focus), or null
//   DINE.been(town, name, x, z)     how often the player has eaten there; DINE.count() -> [how many places so far, of how many]
// A plate is a prop of the library in stages (tools/rooms/food): food_x as it comes, food_x_b half eaten, food_x_c finished, food_x_bite what is in the hand or on the fork. Where one is not there yet, plain shapes stand in.
// Everything on the table hangs in the group of the room (place.G: x right, y up, z toward the street). "Seat space" is what somebody who sits there sees: x to their right, y up from the seat, z ahead. Who stands at a counter has a seat of no height.
// =====================================================================================
const DINE = (() => {
  const ease = u => u * u * (3 - 2 * u), V3 = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), pickOf = (L, k) => L[Math.floor(hashStr(k) * L.length) % L.length], hit = (n, v = 1) => { if (typeof ROOMTONE !== 'undefined' && ROOMTONE) ROOMTONE.hit(n, v); };
  const poses = () => typeof MANNERS !== 'undefined' && MANNERS, people = () => typeof GUESTS !== 'undefined' && GUESTS, F = () => FOOT.fig;
  let T = null, time = 0;          // T: the meal that is going on

  // ----------------------------------------------------------------------------- what stands on a table
  const mats = {}, paint = (c, r = 0.5, m = 0) => mats[c + r + m] || (mats[c + r + m] = std({ color: new THREE.Color(c).convertSRGBToLinear(), roughness: r, metalness: m }));
  const lathe = (P, m, name, n = 40) => { const q = new THREE.Mesh(new THREE.LatheGeometry(P.map(p => new THREE.Vector2(p[0], p[1])), n), m); q.name = name || ''; q.castShadow = q.receiveShadow = true; return q; };
  // plain stand-ins, by what a plate is
  const CHINA = '#efece4', KIND = { drink: ['latte', 'mug', 'espresso', 'tea'], glass: ['iced', 'juice', 'soda', 'water', 'beer', 'wine_red', 'wine_white', 'cocktail', 'boba', 'togo'], bowl: ['soup', 'curry', 'ramen', 'pho', 'poke', 'teriyaki', 'hotpot', 'cup', 'mango', 'salad', 'biryani'] }, HUE = { latte: '#b98a5a', mug: '#1d0f09', espresso: '#2a150b', tea: '#9a4a17', iced: '#a87a52', juice: '#eb9a1e', soda: '#2b120a', water: '#eef4f4', beer: '#d59a2a', wine_red: '#4c0a16', wine_white: '#e9dfa4', cocktail: '#b5651d', boba: '#c79f78', soup: '#b8391a', curry: '#c96a1d', ramen: '#d9b98a', pho: '#b98a52', poke: '#c9543f', teriyaki: '#6b3416', pasta: '#c23a1c', pizza: '#cf5a2a', burger: '#b5743a', steak: '#5a2f1d', salad: '#5f8a34', sushi: '#e8875a', tacos: '#d9a441', cake: '#4a2817', croissant: '#c98a42', cone: '#f1e3c6', dumplings: '#efe6d2', donut: '#d9a05c' };
  function plain(name) {
    const G = new THREE.Group(), [, id, st] = /^food_(.*?)(?:_(b|c|bite|saucer|pot))?$/.exec(name) || [0, name, ''], hue = HUE[id] || '#b98a4a', left = st === 'b' ? 0.55 : st === 'c' ? 0 : 1; if (st === 'bite') { const q = new THREE.Mesh(new THREE.SphereGeometry(0.012, 14, 10), paint(hue, 0.6)); q.scale.set(1, 0.7, 1.2); q.position.set(0, 0.004, -0.004); G.add(q); return G; }
    if (KIND.drink.includes(id) || KIND.glass.includes(id)) {
      const cup = KIND.drink.includes(id), wine = /wine/.test(id), h = cup ? 0.065 : wine ? 0.10 : 0.13, r0 = cup ? 0.025 : 0.031, r1 = cup ? 0.044 : 0.036, z = wine ? 0.105 : 0.004, wall = cup ? paint(CHINA, 0.25) : (mats.glass || (mats.glass = new THREE.MeshStandardMaterial({ color: 0xffffff, transparent: true, opacity: 0.22, roughness: 0.03, depthWrite: false, side: THREE.DoubleSide }))), R = y => lerp(r0, r1, Math.pow(clamp(y / h, 0, 1), cup ? 0.5 : 1)) * (wine ? Math.sin(0.6 + 2.0 * clamp(y / h, 0, 1)) + 0.12 : 1);
      const P = [[0.001, z]]; for (let i = 0; i <= 12; i++) P.push([R(h * i / 12) + 0.0015, z + h * i / 12]); if (cup) for (let i = 12; i >= 0; i--) P.push([R(h * i / 12) - 0.001, z + 0.004 + (h - 0.004) * i / 12]); if (wine) G.add(lathe([[0.001, 0], [0.034, 0.001], [0.034, 0.003], [0.006, 0.006], [0.0035, 0.02], [0.0035, 0.09], [0.008, 0.105]], wall, 'glass')); const g = lathe(P, wall, 'glass'); g.renderOrder = 5; G.add(g);
      const z0 = z + 0.005, z1 = z + h * (wine ? 0.42 : 0.86), L = [[0.0005, z0]], pr = []; for (let i = 0; i <= 10; i++) { const y = z0 + (z1 - z0) * i / 10, r = R(y - z) - 0.002; L.push([r, y]); pr.push([y, r]); } L.push([0.0005, z1]); G.add(lathe(L, new THREE.MeshStandardMaterial({ color: new THREE.Color(hue).convertSRGBToLinear(), roughness: 0.12 }), 'liquid')); G.userData.liq = { z0, z1, r: pr }; Object.assign(G.userData, { grip: wine ? 0.004 : r1, size: [r1 * 2, r1 * 2, z + h] }); return G;
    }
    if (id === 'cone') { G.add(lathe([[0.002, 0], [0.024, 0.11], [0.021, 0.112]], paint('#cf9a5a', 0.7), 'cone')); const q = new THREE.Mesh(new THREE.SphereGeometry(0.031, 24, 18), paint(hue, 0.6)); q.name = 'scoop'; q.position.y = 0.128; q.visible = left > 0.3; G.add(q); return G; }
    const bowl = KIND.bowl.includes(id); G.add(lathe(bowl ? [[0.001, 0], [0.035, 0], [0.036, 0.006], [0.062, 0.030], [0.080, 0.058], [0.0775, 0.058], [0.058, 0.032], [0.030, 0.010], [0.001, 0.009]] : [[0.001, 0], [0.070, 0], [0.074, 0.004], [0.128, 0.018], [0.130, 0.0205], [0.124, 0.020], [0.080, 0.009], [0.001, 0.0075]], paint(CHINA, 0.22), 'china', 64)); G.userData.plate = bowl ? 0.08 : 0.13;
    if (left) { const r = mulberry(Math.floor(hashStr(id) * 1e6)), n = Math.round((bowl ? 16 : 22) * left); for (let i = 0; i < n; i++) { const a = r() * 6.28, d = (bowl ? 0.050 : 0.060) * Math.sqrt(r()), s = 0.014 + 0.012 * r(), q = new THREE.Mesh(new THREE.SphereGeometry(s, 12, 9), paint(hue, 0.62)); q.name = 'sauce'; q.scale.set(1, 0.6, 0.8 + 0.5 * r()); q.rotation.y = a; q.position.set(Math.cos(a) * d, (bowl ? 0.036 * left : 0.014) + 0.018 * (1 - d / 0.07) * left, Math.sin(a) * d); q.castShadow = true; G.add(q); } } return G;
  }
  const TOOL = { fork(G) { const m = paint('#c9ccd0', 0.22, 1); tool(G, [[0.012, 0.002, -0.075], [0.0, 0.006, -0.055], [0.0, 0.004, -0.02], [0, 0.0, 0.05], [0, 0.002, 0.085]], [0.004, 0.004, 0.003, 0.004, 0.006], m); for (const x of [-0.008, -0.0027, 0.0027, 0.008]) { const q = new THREE.Mesh(new THREE.BoxGeometry(0.0022, 0.0016, 0.046), m); q.position.set(x, 0.0035, -0.083); q.rotation.x = 0.16; G.add(q); } const q = new THREE.Mesh(new THREE.BoxGeometry(0.0195, 0.0018, 0.016), m); q.position.set(0, 0.0062, -0.056); G.add(q); }, knife(G) { const m = paint('#c9ccd0', 0.2, 1), q = new THREE.Mesh(new THREE.BoxGeometry(0.0022, 0.016, 0.11), m), h = new THREE.Mesh(new THREE.BoxGeometry(0.007, 0.011, 0.10), m); q.position.z = -0.065; h.position.z = 0.04; G.add(q, h); }, spoon(G) { const m = paint('#c9ccd0', 0.2, 1), q = new THREE.Mesh(new THREE.SphereGeometry(0.019, 20, 12, 0, 6.3, 1.6, 1.55), m); m.side = THREE.DoubleSide; q.scale.set(0.95, 0.42, 1.45); q.position.set(0, 0.006, -0.078); G.add(q); tool(G, [[0, 0.004, -0.052], [0, 0.003, -0.02], [0, 0, 0.05], [0, 0.002, 0.085]], [0.004, 0.003, 0.004, 0.006], m); }, chopstick(G) { const q = new THREE.Mesh(new THREE.CylinderGeometry(0.0036, 0.0018, 0.23, 10), paint('#3a1a12', 0.35)); q.rotation.x = -Math.PI / 2; q.position.z = -0.025; G.add(q); }, napkin(G) { const q = new THREE.Mesh(new THREE.BoxGeometry(0.10, 0.004, 0.19), paint('#f1eee6', 0.95)); q.position.y = 0.002; G.add(q); }, check_tray(G) { const q = new THREE.Mesh(new THREE.BoxGeometry(0.115, 0.006, 0.225), paint('#1d1b1b', 0.4)); q.position.y = 0.003; G.add(q); }, pen(G) { const q = new THREE.Mesh(new THREE.CylinderGeometry(0.0042, 0.0042, 0.12, 12), paint('#1b2236', 0.3)), t = new THREE.Mesh(new THREE.ConeGeometry(0.004, 0.016, 12), paint('#b9bcc2', 0.25, 1)); q.rotation.x = -Math.PI / 2; t.rotation.x = -Math.PI / 2; t.position.z = -0.068; G.add(q, t); } };
  function tool(G, P, R, m) { const c = new THREE.CatmullRomCurve3(P.map(p => V3(0, p[1], p[2]))), g = new THREE.TubeGeometry(c, 24, 0.0035, 8); const A = g.attributes.position; for (let i = 0; i < A.count; i++) { const u = clamp((A.getZ(i) - P[0][2]) / (P[P.length - 1][2] - P[0][2]), 0, 1) * (R.length - 1), k = Math.min(R.length - 2, Math.floor(u)), r = lerp(R[k], R[k + 1], u - k) / 0.0035; A.setX(i, A.getX(i) * r * 1.25); } g.computeVertexNormals(); const q = new THREE.Mesh(g, m); q.castShadow = true; G.add(q); }
  // one of the library (by itself: room.loose), or a stand-in. It comes at once and fills when its pack has been taken apart. userData: size, plate (how far its rim is from its middle), pieces, liq ... as its maker has written them down
  function thing(name, tint) {
    const G = new THREE.Group(); G.name = name; const place = T ? T.place : C ? C.place : INSIDE.at, room = place && place.room, packed = room && room.loose && typeof PACKS !== 'undefined' && PACKS && PACKS.has && PACKS.has('prop_' + name), full = (g, m) => { G.add(g); Object.assign(G.userData, g.userData, m); G.traverse(q => { if (q.isMesh && !q.userData.set) { q.userData.set = 1; const c = tint && tint[q.name]; if (c && q.material.color) dye(q, c); } }); G.userData.up = true; if (G.userData.level !== undefined) level(G, G.userData.level); if (G.userData.eaten) eatOff(G, G.userData.eaten); };
    const stand = () => { if (TOOL[name]) { const g = new THREE.Group(); TOOL[name](g); full(g); } else full(plain(name)); };
    if (!packed) stand(); else PACKS.get('prop_' + name).then(p => { const w = room.pack && room.pack.with; if (w && !w['prop_' + name]) { w['prop_' + name] = p; if (room.things) room.things.delete(name); } const q = room.dead ? null : room.loose(name); if (q && tint) dyed(q, p, tint); q ? full(q, { size: p.size, plate: p.plate, pieces: p.pieces, liq: p.liq, grip: p.grip, hold: p.hold, handle: p.handle, one: q }) : stand(); }, stand); return G;
  }
  // a dish in other colors: the surfaces called sauce, scoop, scoop2, glaze or liquid. In a packed one several surfaces are one mesh, with a palette (53_interior.js: solid)
  function dye(q, c) { q.material = q.material.clone(); q.material.color.set(c).convertSRGBToLinear(); }
  function dyed(g, p, tint) { g.children.forEach((q, k) => { const m = p.meshes[k], u = q.material.uniforms; if (m && u && u.uPA) m.m.forEach((id, i) => { const w = p.mats[id] || {}, c = tint[w.slot] || tint[w.name]; if (c) { const l = new THREE.Color(c).convertSRGBToLinear(); u.uPA.value.set([l.r, l.g, l.b], i * 4); } }); }); }
  function eatOff(G, k) { G.userData.eaten = k; const q = G.userData.one; if (q && q.eat) q.eat(k); }      // the first k pieces of it are gone
  function away(o) { if (!o) return; if (o.parent) o.parent.remove(o); GO.delete(o); o.traverse(q => { if (q.userData.out) { q.userData.out.traverse(m => { if (m.isMesh) { m.geometry.dispose(); m.material.dispose(); } }); q.userData.out = null; } if (q.userData.one && q.userData.one.free) { const g = q.userData.one; q.userData.one = null; g.free(); } }); }
  // Out in the street there is no room any more whose light a thing of it could take: it gets an ordinary skin instead, in the light of the street like everything there. Its corners are taken out of the packed ones (53_interior.js: VERT), a mesh for each of its surfaces
  function outdoors(G) {
    const one = G.userData.one; if (!one || G.userData.out) return; const O = G.userData.out = new THREE.Group(); for (const q of one.children) { if (q.name === 'contact') continue;      // (the shade it lays on a table)
      const g = q.geometry, u = q.material.uniforms, A = g.attributes, ix = g.index; if (!A.aP || !u || !u.uAt || !ix) continue; const n = A.aP.count, at = u.uAt.value, st = u.uStep.value, uv = u.uUV.value, P = new Float32Array(n * 3), N = new Float32Array(n * 3), U = new Float32Array(n * 2), M = new Uint8Array(n), k = A.aN.normalized ? { 1: 127, 2: 32767 }[A.aN.array.BYTES_PER_ELEMENT] || 1 : 1;
      for (let i = 0; i < n; i++) { P[i * 3] = at.x + st * A.aP.getX(i); P[i * 3 + 1] = at.y + st * A.aP.getY(i); P[i * 3 + 2] = at.z + st * A.aP.getZ(i); let x = A.aN.getX(i) / k, y = A.aN.getY(i) / k; const z = 1 - Math.abs(x) - Math.abs(y); if (z < 0) { const a = (1 - Math.abs(y)) * (x < 0 ? -1 : 1); y = (1 - Math.abs(x)) * (y < 0 ? -1 : 1); x = a; } const l = Math.hypot(x, y, z) || 1; N[i * 3] = x / l; N[i * 3 + 1] = y / l; N[i * 3 + 2] = z / l; U[i * 2] = uv.x + uv.z * A.aU.getX(i); U[i * 2 + 1] = uv.y + uv.z * A.aU.getY(i); M[i] = A.aP.getW(i) % 256; }
      const by = new Map(); for (let i = 0; i < ix.count; i += 3) { const m = M[ix.getX(i)]; (by.get(m) || by.set(m, []).get(m)).push(ix.getX(i), ix.getX(i + 1), ix.getX(i + 2)); } const glass = q.material.transparent, pic = u.uHas && u.uHas.value.x > 0.5 ? u.tC.value : null;
      for (const [m, L] of by) { const c = u.uPA.value, b = new THREE.BufferGeometry(); b.setAttribute('position', new THREE.BufferAttribute(P, 3)); b.setAttribute('normal', new THREE.BufferAttribute(N, 3)); b.setAttribute('uv', new THREE.BufferAttribute(U, 2)); b.setIndex(L); const w = std(Object.assign({ color: new THREE.Color(c[m * 4], c[m * 4 + 1], c[m * 4 + 2]), roughness: clamp(c[m * 4 + 3], 0.05, 1) }, pic ? { map: pic } : {}, glass ? { transparent: true, opacity: 0.25, depthWrite: false } : {})), h = new THREE.Mesh(b, w); h.name = q.name; h.castShadow = !glass; h.receiveShadow = true; O.add(h); }
    } one.visible = false; G.add(O); if (G.userData.level !== undefined) level(G, G.userData.level);
  }
  // how full a glass is (0 to 1): the liquid's points above the line come down to it and draw in to the glass (liq: from how low to how high it goes, how wide it is there); ice and foam go down with it.
  // up: which way is up, seen by the glass, while it is tipped in a hand: what is in it stays level
  const wideAt = (r, y) => { let i = 0; while (i < r.length - 2 && r[i + 1][0] < y) i++; const a = r[i], b = r[i + 1] || a; return lerp(a[1], b[1], clamp((y - a[0]) / (b[0] - a[0] || 1), 0, 1)); };
  function level(G, k, up = null) {
    if (!up) G.userData.level = k; const q = G.userData.liq; if (!q) return; const L = q.z0 + (q.z1 - q.z0) * Math.max(0, k), sx = up ? up.x / Math.max(0.3, up.y) : 0, sz = up ? up.z / Math.max(0.3, up.y) : 0, top = q.z1 + 0.006;
    G.traverse(m => {
      if (!m.isMesh) return; if (/^(ice|foam|froth|crema|straw_top)/.test(m.name) && !up) { m.position.y = Math.max(-(q.z1 - q.z0) * 0.86, L - q.z1); m.visible = !/^(foam|froth|crema)/.test(m.name) || k > 0.12; } if (m.name !== 'liquid') return;
      const A = m.geometry.attributes.aP || m.geometry.attributes.position, n = A.itemSize, a = A.array, O = m.userData.full || (m.userData.full = a.slice()); for (let i = 0; i < O.length; i += n) { const x = O[i], y = O[i + 1], z = O[i + 2], h = clamp(L - sx * x - sz * z, q.z0, top), s = y > h ? wideAt(q.r, h) / (wideAt(q.r, y) || 1) : 1; a[i] = x * s; a[i + 1] = Math.min(y, h); a[i + 2] = z * s; } A.needsUpdate = true; m.visible = k > 0.015;
    });
  }
  // how far it has to be tipped for what is in it to reach the lips
  const tipped = d => { const m = d.whole.userData, q = m.liq, h = d.vessel.h || 0.1; if (!q) return 0.62; const L = q.z0 + (q.z1 - q.z0) * (m.level === undefined ? 1 : m.level); return clamp(Math.atan2(h - L, wideAt(q.r, Math.min(h, q.z1))) + 0.06, 0.16, 0.95); };
  // steam over what is hot: a few soft wisps that rise, widen and go
  let steamMat = null; const STEAM = () => steamMat || (steamMat = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, uniforms: { uT: { value: 0 }, uK: { value: 1 }, uN: { value: TX.noise }, uC: { value: new THREE.Color(0.5, 0.5, 0.52) } }, vertexShader: 'attribute float aI; varying vec2 vU; varying float vI; uniform float uT; void main() { vU = uv; vI = aI; float a = fract( uT * 0.17 + aI * 0.37 ); vec4 p = modelViewMatrix * vec4( 0.0, position.y * 0.20 + 0.02, 0.0, 1.0 ); p.x += ( position.x * ( 0.5 + 0.9 * position.y ) + 0.22 * sin( position.y * 4.0 + uT * 1.1 + aI * 5.0 ) * position.y ) * 0.075 + ( aI - 1.0 ) * 0.012; gl_Position = projectionMatrix * p; }', fragmentShader: 'uniform sampler2D uN; uniform float uT, uK; uniform vec3 uC; varying vec2 vU; varying float vI; void main() { float n = texture2D( uN, vec2( vU.x * 0.35 + vI * 0.31, vU.y * 0.30 - uT * 0.085 ) ).r * 0.65 + texture2D( uN, vec2( vU.x * 0.8 - vI * 0.2, vU.y * 0.7 - uT * 0.16 ) ).g * 0.35, e = smoothstep( 0.0, 0.42, vU.x ) * smoothstep( 1.0, 0.58, vU.x ) * smoothstep( 0.0, 0.16, vU.y ) * pow( 1.0 - vU.y, 1.3 ); gl_FragColor = vec4( uC, smoothstep( 0.44, 0.78, n ) * e * 0.34 * uK ); }' }));
  function steam(at) { const g = new THREE.BufferGeometry(), P = [], U = [], I = [], ix = []; for (let k = 0; k < 3; k++) for (let j = 0; j <= 6; j++) for (const s of [-1, 1]) { P.push(s, j / 6, 0); U.push((s + 1) / 2, j / 6); I.push(k); if (j < 6 && s < 0) { const a = k * 14 + j * 2; ix.push(a, a + 1, a + 2, a + 1, a + 3, a + 2); } } g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(U, 2)); g.setAttribute('aI', new THREE.Float32BufferAttribute(I, 1)); g.setIndex(ix); const m = new THREE.Mesh(g, STEAM().clone()); m.material.uniforms.uN.value = TX.noise; m.frustumCulled = false; m.renderOrder = 8; m.position.set(...at); return m; }

  // ----------------------------------------------------------------------------- places on the table
  const seat = () => T.seat.mark, turn = () => (seat().h || 0) * D2R;
  function toG(p) { const m = seat(), h = turn(), s = Math.sin(h), c = Math.cos(h); return V3(m.x + p[0] * c + p[2] * s, T.seat.high + p[1], -(m.y - p[0] * s + p[2] * c)); }      // from seat space into the group of the room, and back
  function toSeat(v) { const m = seat(), h = turn(), s = Math.sin(h), c = Math.cos(h), x = v.x - m.x, y = -v.z - m.y; return [x * c - y * s, v.y - T.seat.high, x * s + y * c]; }
  function toTown(v) { const q = T.place.toWorld(v.x, -v.z, v.y); return [q[0], q[2], q[1]]; }
  const roomly = v => [v.x, -v.z, v.y];      // (as the people of the room have it: x, y into the room, z up)
  // a spot on the table, so far to the right of the plate and beyond it; never over the edge
  function spot(dx, dz, r = 0.05) { const a = T.at, x = a.plate[0] + dx, z = a.plate[1] + dz, t = T.seat.table, y = a.top - T.seat.high; if (!t) return [x, y, z]; const p = toSeat(V3(t.x, 0, -t.y)); let ux = x - p[0], uz = z - p[2]; if (t.r) { const d = Math.hypot(ux, uz), most = t.r - r; if (d > most) { ux *= most / d; uz *= most / d; } } else { const k = ((t.h || 0) * D2R) - turn(), c = Math.cos(k), s = Math.sin(k); let u = ux * c - uz * s, v = ux * s + uz * c; u = clamp(u, -(t.w || 0.7) / 2 + r, (t.w || 0.7) / 2 - r); v = clamp(v, -(t.d || 0.7) / 2 + r, (t.d || 0.7) / 2 - r); ux = u * c + v * s; uz = v * c - u * s; } return [p[0] + ux, y, p[2] + uz]; }

  // ----------------------------------------------------------------------------- things on their way: down onto the table, into a hand and along with it. All of them are put in their place once a picture, when the figure stands or sits where it will be seen
  const GO = new Map(), MIRROR = new THREE.Matrix4().makeScale(-1, 1, 1), _g = new THREE.Matrix4(), _p = new THREE.Matrix4(), _m = new THREE.Matrix4(), _i = new THREE.Matrix4(), _u = V3(), _s = V3(), _w = V3(), _q = new THREE.Quaternion();
  const into = (o, G) => { if (o.parent === G) return; if (o.parent) G.attach(o); else G.add(o); o.scale.set(1, 1, 1); };
  function start(o, secs, more) { GO.set(o, Object.assign({ k: secs ? 0 : 1, secs: secs || 1, p: o.position.clone(), q: o.quaternion.clone() }, more)); }
  function lay(o, p, turned = 0, secs = 0) { const at = toG(p), to = new THREE.Quaternion().setFromAxisAngle(V3(0, 1, 0), -turn() + turned); into(o, T.place.G); T.things.add(o); if (secs) start(o, secs, { at, to }); else { GO.delete(o); o.position.copy(at); o.quaternion.copy(to); } return o; }
  function grasp(o, m, what, turned, secs = 0.16) { if (!o.parent) { (T ? T.place.G : scene).add(o); secs = 0; } start(o, secs, { hand: [m, what, turned || null] }); if (T) T.things.add(o); return o; }      // turned: a Matrix4, how it lies in the hand if not as its maker laid it
  const lift = o => { if (T) T.things.delete(o); away(o); };
  // the figure's own space (x to its right, y up from what it stands or sits on, z ahead; MANNERS speaks of that) in the scene
  function own(out) { const f = F(), k = f.tall || 1; out.copy(f.root.matrix); if (f.hip) out.multiply(_i.copy(f.hip).invert()); out.scale(_s.set(1 / k, 1 / k, 1 / k)); out.elements[13] -= ((f.lift || 0) + (f.made ? f.made.kit.sole : 0)) * k; return out.premultiply(world.matrixWorld); }
  let seen = 0; function frame() {
    const dt = clamp(time - seen, 0, 0.1); seen = time; if (GO.size) {
      own(_p); for (const [o, g] of GO) {
        if (!o.parent) { GO.delete(o); continue; } g.k = Math.min(1, g.k + dt / g.secs); let p = g.at, q = g.to; if (g.hand) { MANNERS.grip(F(), g.hand[0], g.hand[1], _g); _m.copy(_p).multiply(_g).multiply(MIRROR); if (g.hand[2]) _m.multiply(g.hand[2]); _m.premultiply(_i.copy(o.parent.matrixWorld).invert()).decompose(_u, _q, _s); p = _u; q = _q; }
        const u = ease(g.k); if (u < 1) { o.position.lerpVectors(g.p, p, u); o.quaternion.copy(g.q).slerp(q, u); } else { o.position.copy(p); o.quaternion.copy(q); if (!g.hand) GO.delete(o); }
        const cup = o.userData.liq ? o : o.userData.cup; if (cup && cup.userData.liq && (g.hand || cup.userData.tipped)) { _w.set(0, 1, 0).applyQuaternion(_q.copy(o.getWorldQuaternion(_q)).invert()); cup.userData.tipped = _w.y < 0.9995; level(cup, cup.userData.level === undefined ? 1 : cup.userData.level, cup.userData.tipped ? _w : null); }
      }
    } for (const d of DISH) d.stands(T ? T.place.G : null); bubble(); return focus();
  }

  // ----------------------------------------------------------------------------- one dish
  const CUPS = /^(latte|espresso|tea|mug)$/, FLIP = new THREE.Matrix4().makeRotationY(Math.PI), UPRIGHT = new THREE.Matrix4().makeRotationX(Math.PI / 2);      // (what is bitten into is made with the bite away from its front: turned round it faces the mouth; upright in one fist it points up)
  // What stands on a table darkens it round its foot: a soft disc under each dish (r: how wide the dish is, from its middle), there as long as it stands
  let soft = null; const DISH = new Set(); function footOf(r) {
    if (!soft) { const c = mkCanvas(128, 128), g = c.getContext('2d'), q = g.createRadialGradient(64, 64, 0, 64, 64, 64); for (const [a, k] of [[0, 1], [0.66, 1], [0.76, 0.72], [0.86, 0.30], [0.94, 0.08], [1, 0]]) q.addColorStop(a, 'rgba(0,0,0,' + k + ')'); g.fillStyle = q; g.fillRect(0, 0, 128, 128); soft = { g: new THREE.PlaneGeometry(2, 2).rotateX(-Math.PI / 2), m: new THREE.MeshBasicMaterial({ ...OVER, color: 0x000000, map: texFrom(c), opacity: 0.45 }) }; }
    const q = new THREE.Mesh(soft.g, soft.m); q.scale.setScalar(r * 1.35); q.position.y = 0.0006; q.castShadow = q.receiveShadow = false; q.renderOrder = 1; q.userData.set = 1; return q;
  }
  class Dish {
    constructor(it) {
      this.it = it; this.n = 0; this.of = it.bites; this.how = it.how; const has = n => typeof PACKS !== 'undefined' && PACKS && PACKS.has && PACKS.has('prop_' + n), own = it.food === 'soda' && it.tint && it.tint.liquid === '#eef2f2' ? 'sparkling' : it.food === 'wine_white' && /\bsake\b/i.test(it.name) ? 'sake' : it.food === 'latte' && /matcha/i.test(it.name) ? 'matcha' : it.food === 'juice' && /lassi/i.test(it.name) ? 'lassi' : '', f = own && has('food_' + own) ? own : it.food, id = 'food_' + f;      // (some drinks have a glass or a cup of their own)
      this.G = new THREE.Group(); this.whole = thing(id, it.tint); this.G.add(this.whole); this.G.userData.cup = this.whole; this.now = this.whole; this.up = 0;
      if (this.how !== 'drink') { this.half = thing(id + '_b', it.tint); this.last = thing(id + '_c', it.tint); this.bite = thing(id + '_bite', it.tint); }
      else { if (CUPS.test(f) && has(id + '_saucer')) { this.saucer = thing(id + '_saucer'); this.G.add(this.saucer); this.up = this.saucer.userData.top || 0.008; this.whole.position.y = this.up; } if (f === 'tea' && has('food_tea_pot')) this.pot = thing('food_tea_pot'); }
      this.feet = []; this.foot = null; DISH.add(this);      // (the shade under it: most packs bring one of their own, a mesh called contact; it is found when they have come)
      if (it.hot) { this.steam = steam([0, this.how === 'drink' ? 0.075 : 0.045, 0]); (this.how === 'drink' ? this.whole : this.G).add(this.steam); } this.warm = 1;
    }
    get done() { return this.n >= this.of; }
    get meta() { return this.whole.userData; }
    // how it is held: a cup by its handle, wine by its stem, a glass with the whole hand (MANNERS.vessel); a plate by its rim; what one bites into on foot upright in the fist
    get vessel() { const m = this.meta, s = this.how === 'drink' ? m.size || [0.08, 0.08, 0.10] : [0.06, 0.06, 0.12]; return MANNERS.vessel(this.how === 'drink' ? m : { grip: m.grip || 0.025, hold: 0.03 }, { min: { x: -s[0] / 2, y: 0, z: -s[1] / 2 }, max: { x: s[0] / 2, y: s[2], z: s[1] / 2 } }); }
    get grip() { return this.how === 'drink' ? this.vessel.with : this.bare ? 'glass' : 'plate'; }      // (bare: without a plate)
    show(o) { if (this.now === o) return; this.G.remove(this.now); this.now = o; this.G.add(o); }
    // one piece of a plate with pieces is so many bites; anything else held in the hand is one piece
    get per() { const P = this.meta.pieces; return this.how !== 'hand' ? 1 : P && P.length ? Math.max(1, Math.round(this.of / P.length)) : this.of; }
    // what the plate looks like now. held: how many bites of it are in the hand, not on the plate any more
    looks(held = 0) { if (this.how === 'drink') return; const m = this.meta, P = m.pieces, u = Math.min(1, (this.n + held) / this.of); if (P && P.length) eatOff(this.whole, Math.round(P.length * u)); this.show(u >= 1 ? this.last : u >= 0.5 && !(P && P.length) ? this.half : this.whole); if (this.steam) this.steam.visible = u < 1; }
    // where the next bite is, seen from the middle of the plate: with pieces the next one of them, else here and there on it, toward the eater
    next() { const m = this.now.userData, P = this.meta.pieces; if (P && P.length) { const q = P[Math.min(P.length - 1, Math.floor(this.n / this.of * P.length))]; return [q.at[0], q.at[2] || 0.02, q.at[1] || 0]; } if (this.how === 'hand') return [0, 0.035, 0]; const r = mulberry(9 + this.n * 31 + Math.floor(hashStr(this.it.name) * 1e5)), R = (m.plate || this.meta.plate || 0.10) * 0.42, a = r() * 6.28; return [Math.cos(a) * R * 0.8, this.how === 'fork' ? 0.022 : 0.03, -Math.sin(a) * R * 0.55 - R * 0.25]; }
    // (whether it stands: not in anybody's hand, nor on its way)
    shades() {
      const L = [this.whole, this.half, this.last, this.saucer].filter(o => o && o.userData.up && !o.userData.looked); if (!L.length) return; for (const o of L) { o.userData.looked = true; o.traverse(q => { if (q.name === 'contact') this.feet.push([q, o === this.whole]); }); }
      if (this.feet.length || this.foot || !this.whole.userData.looked || this.saucer && !this.saucer.userData.looked) return; const m = this.meta, s = m.size || [0.08, 0.08, 0.1]; this.foot = footOf(this.saucer ? (this.saucer.userData.size || [0.15])[0] / 2 : this.how === 'drink' ? Math.max(s[0], s[1]) * 0.46 : m.plate || Math.max(s[0], s[1]) / 2 || 0.12); this.G.add(this.foot); this.feet.push([this.foot, !this.saucer]);
    }
    stands(G) { this.shades(); const w = o => { const q = GO.get(o); return q && !(q.at && o.position.y - q.at.y < 0.01); }; const on = this.G.parent === G && !w(this.G), cup = this.whole.parent === this.G && !w(this.whole); for (const [q, its] of this.feet) q.visible = on && (this.how !== 'drink' || !its || cup && !this.saucer); }
    free() { DISH.delete(this); for (const o of [this.whole, this.half, this.last, this.bite, this.saucer, this.pot, this.G]) if (o) away(o); }
  }

  // ----------------------------------------------------------------------------- words: a line over the head of whoever speaks, the player's own at the foot of the picture
  const el = document.createElement('div'); el.id = 'dine'; el.innerHTML = '<div class="line"></div><p class="you"></p><p class="sum"></p><div class="ask"></div>'; document.body.appendChild(el); const eLine = el.querySelector('.line'), eYou = el.querySelector('.you'), eSum = el.querySelector('.sum'), eAsk = el.querySelector('.ask'), esc = t => String(t).replace(/[&<>]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;' })[c]);
  let said = null, mine = 0, asked = '', ours = false; const _v = V3();
  function say(who, text, secs) { said = { who, text, t: secs || 1.6 + text.length * 0.045 }; eLine.textContent = text; if (who && who.say) { ours = true; who.say(text, Math.min(4, said.t)); ours = false; } }      // who: one of the staff
  function you(text, secs) { mine = secs || 1.4 + text.length * 0.045; eYou.textContent = '“' + text + '”'; eYou.classList.add('on'); }
  // what is said to others is heard too, if it is close by
  function heard(who, text, secs) { if (ours || said || !INSIDE.at || !who.face) return; const f = who.face(), [x, y] = INSIDE.at.toRoom(P.x, P.z); if (Math.hypot(f[0] - x, f[1] - y) < 3.2) { said = { who, text, t: secs + 0.6 }; eLine.textContent = text; } }
  function words(dt) { if (mine > 0 && (mine -= dt) <= 0) eYou.classList.remove('on'); if (said && (said.t -= dt) <= 0) said = null; }
  function bubble() {              // once a picture, when the camera is where it will be
    let on = false; if (said) {
      const w = said.who, f = w && w.face && !w.gone ? w.face() : null, at = INSIDE.at; if (f && at) { const q = at.toWorld(f[0], f[1], f[2] + 0.24); _v.set(-q[0], q[2], q[1]).project(camera); const x = (_v.x + 1) / 2 * innerWidth, y = (1 - _v.y) / 2 * innerHeight, off = _v.z > 1; eLine.style.transform = 'translate(-50%,-100%) translate(' + (off ? innerWidth / 2 : clamp(x, 170, innerWidth - 170)).toFixed(1) + 'px,' + (off ? innerHeight * 0.16 : clamp(y, 56, innerHeight * 0.72)).toFixed(1) + 'px)'; on = true; }
      else if (T) { eLine.style.transform = 'translate(-50%,-100%) translate(' + (innerWidth / 2) + 'px,' + (innerHeight * 0.16) + 'px)'; on = true; }      // (nobody there to say it: it comes from somewhere)
    } if (on !== bubble.on) { bubble.on = on; eLine.classList.toggle('on', on); }
  }
  function ask(L, sum = '') { const h = L.map(([k, t, no]) => '<span' + (no ? ' class="no"' : '') + '>' + String(k).split(' ').filter(Boolean).map(q => '<kbd>' + esc(q) + '</kbd>').join('') + esc(t) + '</span>').join(''), a = h + '|' + sum; if (a === asked) return; asked = a; eAsk.innerHTML = h; eSum.textContent = sum; eSum.classList.toggle('on', !!sum); }

  // ----------------------------------------------------------------------------- who serves
  const NAMES = ['Sam', 'Nadia', 'Marcus', 'June', 'Priya', 'Tomas', 'Elena', 'Kenji', 'Rosa', 'Theo', 'Mina', 'Oscar'], free = () => !isFinite(CITY.cash()), late = () => TOD.night > 0.4, self = p => { const s = KITCHEN.menu(poiOf(p)).serve; return !!till1(p) && (s ? s === 'counter' : /^(cafe|grill|scoop)$/.test(p.kind)); };      // (self: one orders at the counter there)
  function server(...roles) { if (!people()) return null; for (const r of roles) { const s = GUESTS.staff(r); if (s) { s.busy(true); return s; } } return null; }
  // the same, with some patience: a room whose people are only just coming in has somebody a moment later
  function* somebody(secs, ...roles) { let s = server(...roles); if (!s && people()) yield till(() => T.skip || (s = server(...roles)), secs); return s; }
  const back = s => { if (s && !s.gone) { s.look(null); s.home(() => s.busy(false)); } }, release = () => { if (T && T.server) { back(T.server); T.server = null; } };

  // ----------------------------------------------------------------------------- a story that runs beside the player: steps that take a while, or wait for something
  let jobs = []; const run = g => { const j = { g, w: 0 }; jobs.push(j); return j; }; function work(dt) { for (const j of jobs.slice()) { if (typeof j.w === 'number') { j.w -= dt; if (j.w > 0) continue; } else if (!j.w()) continue; for (let n = 0; n < 20; n++) { const r = j.g.next(); if (r.done) { j.done = true; break; } j.w = r.value === undefined ? 0 : r.value; if (typeof j.w === 'number' ? j.w > 0 : !j.w()) break; if (j.w === 0) break; } } jobs = jobs.filter(j => !j.done); }
  const till = (f, most = 60) => { const t = time + most; return () => f() || time > t || !T; }, slept = secs => { const t = time + secs; return () => time >= t || !T || T.skip; };
  // some time later: the picture goes soft and dark for a moment, and f is done
  function later(f) { document.body.classList.add('later'); setTimeout(() => { if (T) f(); setTimeout(() => document.body.classList.remove('later'), 160); }, window.TEST ? 0 : 260); }

  // ----------------------------------------------------------------------------- the meal
  const poiOf = p => p.poi || { name: p.name };
  function fresh(place, S, more) { const poi = poiOf(place); return Object.assign({ place, poi, seat: S, at: null, menu: KITCHEN.menu(poi), card: null, hold: 0, want: 0, over: null, sel: -1, order: [], tab: { place, counted: false }, things: new Set(), tools: {}, drinks: [], plates: [], plate: null, phase: 'coming', stage: '', server: null, who: pickOf(NAMES, 'who' + poi.name + place.town), skip: false, fist: '', next: '', act: '', paid: false, table: 1 + Math.floor(hashStr(S.mark.table || 'x') * 18), bill: null, tip: 1, tote: {} }, more); }
  const moods = () => ({ mood: T.phase === 'menu' ? 'read' : T.phase === 'wait' ? 'wait' : 'easy', look: gazeAt() });
  function begin(m) {
    if (T || !poses() || !INSIDE.at) return false; const place = INSIDE.at, S = SEATED.mark(place, m), c = C, ours = c && (self(place) || c.place === place); T = fresh(place, S, { self: self(place), carried: ours ? c : null, guest: c && !ours ? c.L.map(q => q.d) : null });      // (guest: what they have brought along from somewhere else, to a table where somebody serves: it stands there while they order and eat)
    if (!SEATED.sit(S, { then: seated, before: c ? next => run(setDown(c, next)) : null, pose, shot, keys, move, down, gone, rise, mood: moods, low: () => T && T.plate && T.phase === 'eat' ? -0.30 : 0 })) { T = null; return false; }
    T.at = SEATED.at; if (!T.self && !ours) setUp(true); document.body.classList.add('dining'); hit('chair', 0.7); return true;
  }
  // the menu, and with it knife, fork and napkin, or chopsticks. All of it to the right of the plate, where the hand is
  function setUp(tools) { const t = T; PRINT.fonts(t.menu).then(() => { if (T !== t || t.card) return; t.card = new MENUCARD(t.poi); t.card.open(0); t.place.G.add(t.card.G); hold(0); if (tools) setting(); }); }
  function setting() { const sticks = /izakaya|lotus/.test(T.menu.style), put = (n, dx, dz, a = 0, dy = 0) => { const p = spot(dx, dz, 0.02), o = thing(n); T.tools[n + (T.tools[n] ? '2' : '')] = o; lay(o, [p[0], p[1] + dy, p[2]], a); return o; }; if (sticks) { put('chopstick', 0.155, 0.02, 0, 0.004); put('chopstick', 0.166, 0.022, 0.02, 0.004); put('spoon', 0.190, 0.02, 0, 0.002); } else { put('napkin', 0.195, 0.0); put('fork', 0.172, 0.0, 0, 0.007); put('knife', 0.198, -0.005, 0, 0.007); put('spoon', 0.222, -0.005, 0, 0.007); } }
  function seated() {
    if (!T) return; T.at = SEATED.at; if (T.stand) { T.phase = 'seated'; run(met()); return; } hit('chair', 1); if (T.carried) { T.phase = 'eat'; T.paid = true; for (const n of ['fork', 'spoon', 'chopstick']) if (T.plates.some(d => TOOLOF[d.how] === n)) { const p = spot(0.165, 0.0, 0.02); lay(T.tools[n] = thing(n), [p[0], p[1] + 0.002, p[2]]); if (n === 'chopstick') lay(T.tools.chopstick2 = thing(n), [p[0] + 0.011, p[1] + 0.002, p[2]], 0.02); } plateNext(); return; }
    if (T.self) { T.phase = 'rest'; return; } T.phase = 'seated'; run(greet());
  }
  const plateNext = () => { T.plate = T.plates.find(d => !d.done) || T.plate || null; };
  function* greet() { yield 0.7; const s = server('host', 'server', 'bartender'); if (s && T) { s.look('player'); say(s, pickOf(late() ? ['Good evening. Take your time.', 'Evening. The menu’s right there.', 'Welcome in. I’ll be with you in a moment.'] : ['Hi there. Take your time.', 'Hello. The menu’s right there.', 'Welcome in. I’ll be right with you.'], 'hi' + T.poi.name + Math.floor(time))); yield 2.6; s.look(null); s.busy(false); } }

  // ---- the menu: from the table into both hands, and open
  function hold(k) {               // 0 it lies shut on the table, 1 it is held open before the eyes
    const c = T.card; if (!c) return; const u = ease(clamp(k, 0, 1)), open = ease(clamp((k - 0.32) / 0.6, 0, 1)), e = T.eye0 || T.eyes || [0, 0.84, 0.10], P0 = spot(0, -0.01, 0.10), d = c.h > 0.28 ? 0.43 : 0.40, down = 0.50, P1 = [e[0], e[1] - Math.sin(down) * d, e[2] + Math.cos(down) * d], arc = 0.06 * Math.sin(Math.PI * u), p = [lerp(P0[0], P1[0], u), lerp(P0[1] + 0.004, P1[1], u) + arc, lerp(P0[2], P1[2], u)], tilt = lerp(Math.PI / 2, down + 0.06, u); c.open(c.fold ? open : 1);
    const h = turn(), s = Math.sin(h), n = Math.cos(h), X = V3(n, 0, s), f = V3(s, 0, -n), Z = f.clone().multiplyScalar(-Math.cos(tilt)).add(V3(0, Math.sin(tilt), 0)), Y = V3().crossVectors(Z, X); c.G.matrix.makeBasis(X, Y, Z); c.G.quaternion.setFromRotationMatrix(c.G.matrix); c.G.position.copy(toG(p)).addScaledVector(X, c.fold ? -(1 - open) * c.one / 2 : 0); if (k <= 0) c.G.position.y += 0.001;
  }
  const local = p => { const c = T.card.G; return toSeat(V3(...p).applyQuaternion(c.quaternion).add(c.position)); };      // a point of the menu, in seat space
  function openMenu() { if (!T.card) { T.wants = true; return; } T.wants = false; T.phase = 'menu'; T.want = 1; T.sel = -1; T.over = null; T.eye0 = MANNERS.eyes(F()); hit('paper', 1); SEATED.glide(1.15); }
  function shutMenu(phase) { T.phase = phase; T.want = 0; T.card.over(null); T.over = null; document.body.classList.remove('picking'); hit('paper', 0.8); SEATED.glide(1.0); }
  const total = () => T.order.reduce((s, i) => s + i.price, 0), bill = () => Math.round(total() * (1 + TAX) * 100) / 100, TAX = 0.103;
  function toggle(it) {
    const i = T.order.indexOf(it); if (i >= 0) { T.order.splice(i, 1); T.card.tick(it, false); hit('pencil', 0.6); return; } const same = T.order.filter(o => o.course === it.course); if (same.length && it.course !== 'drink' || same.length > 1) { const o = same[0]; T.order.splice(T.order.indexOf(o), 1); T.card.tick(o, false); }      // (one of each: something to drink, or two, something before, a main dish, something sweet)
    T.order.push(it); T.card.tick(it, true); hit('pencil', 1);
  }
  function send() {
    if (!T.order.length) { T.note = 'Pick something first'; T.noteT = 2.5; return; } const b = bill(), c = CITY.cash(); if (b > c) { T.note = 'That comes to ' + CITY.money(b) + ' with tax, and you have ' + CITY.money(Math.floor(c)) + '. Something smaller?'; T.noteT = 5; hit('no', 1); return; }
    T.order.sort((a, b) => COURSE[a.course] - COURSE[b.course]); shutMenu('wait'); T.skip = false; T.serving = run(T.stand ? sold() : serve());
  }
  const LOWER = /^(Chocolate|Grilled|House|Green|Tomato|Clam|Turkey|Butter|Buttermilk|Blueberry|Iced|Cold|Hot|Fried|Chicken|Pork|Fish|Lemonade|Cola|Latte|Cappuccino|Espresso|Coffee|Salmon|Sundae|Spring|Mango|Red|White|Vegetable|Sushi|Miso|Spicy|Pancakes|Cheeseburger|Bacon|Classic|Soft|Garden|Side|Glazed|Orange|Pot|Lemon|Lager|Pilsner|Pale|Stout|Dry|Milk|Brown|Taro|Matcha|Thai iced|Fruit|Strawberry|Dark|Vanilla|Warm|Crisp|Steamed|Shrimp|Scallion|Lentil|Split|Soup|Set|Bowl|Burger|Drip|Sparkling|Croissant|Almond|Water)\b/;
  const plainName = i => { let n = i.name; if (i.own) { const q = KITCHEN.whose(T.menu.short); if (n.startsWith(q + ' ')) n = n.slice(q.length + 1); } return LOWER.test(n) ? n.charAt(0).toLowerCase() + n.slice(1) : n; }, listed = L => L.length < 2 ? L.join('') : L.slice(0, -1).join(', the ') + ' and the ' + L[L.length - 1], asks = () => 'The ' + listed(T.order.map(plainName)) + ', please.';

  // ---- being served
  const COURSE = { drink: 0, first: 1, main: 2, sweet: 3 }, WATER = { name: 'Water', food: 'water', tint: null, course: 'drink', hot: false, how: 'drink', bites: 7, make: 2, price: 0, gift: true };
  const dish = it => { const d = new Dish(it); d.tab = T.tab; return d; };
  // where somebody stands who serves them: beside them at the table, on the side the camera is not, if nothing stands there and nobody sits there; else a little behind; else where one gets to the seat
  function beside() {
    const m = seat(), h = turn(), R = people() && GUESTS.rooms && GUESTS.rooms.get(T.place), gap = R && R.solid && R.solid.gap ? R.solid.gap : () => 1, others = T.place.marks('seat').filter(q => q !== m), pl = T.at.plate; let best = null;
    for (const [a, b, c] of [[0.66, 0.20, 0], [0.60, -0.12, 0.2], [0.48, -0.46, 0.5]]) for (const k of [SEATED.side, -SEATED.side]) { const x = m.x + Math.cos(h) * a * k + Math.sin(h) * b, y = m.y - Math.sin(h) * a * k + Math.cos(h) * b, w = c + (k === SEATED.side ? 0 : 0.25); if (gap(x, y) < 0.20 || others.some(q => Math.hypot(q.x - x, q.y - y) < 0.46) || best && best.w <= w) continue; const dx = m.x + Math.cos(h) * pl[0] + Math.sin(h) * pl[1] - x, dy = m.y - Math.sin(h) * pl[0] + Math.cos(h) * pl[1] - y; best = { w, p: [x, y], h: Math.atan2(dx, dy) / D2R }; }
    return best;
  }
  const comes = (s, then) => { const b = beside(); if (b) s.go(b.p, b.h, then); else s.go(seat(), undefined, then); };
  function* coming(s, most = 25) { let there = false; if (!s || s.gone) return; comes(s, () => { there = true; }); yield till(() => there || T.skip || s.gone, most); }
  function* serve() {
    T.stage = 'order'; const s = yield* somebody(6, 'server', 'host', 'bartender', 'cashier'); if (!T) return; T.server = s; if (s) s.look('player'); yield* coming(s); if (!T) return;
    if (!T.skip) { say(s, pickOf(['What can I get you?', 'All set? What’ll it be?', 'Have you decided?', 'Hi, I’m ' + T.who + '. What would you like?'], 'q' + T.poi.name + T.table)); yield slept(1.5); if (!T) return; if (s) s.note(true); you(asks()); yield slept(2.6); if (!T) return; if (s) s.note(false); say(s, pickOf(['Good choice. Coming right up.', 'Lovely. I’ll put that in.', 'Great. Give us a few minutes.', 'You got it.'], 'ok' + T.poi.name + T.order.length)); if (s) s.nod(); yield slept(0.6); if (!T) return; }
    // the menu goes with them
    { const c = T.card; if (s && !T.skip) { let got = false; const H = shell(c); s.take(H, () => { got = true; }, 'card'); yield till(() => got || T.skip, 3); if (!T) return; T.shell = H; } if (!s || T.skip) c.G.visible = false; yield 0.4; if (!T) return; }
    T.stage = 'drinks'; const drinks = T.order.filter(o => o.course === 'drink').slice(0, 2), rest = T.order.filter(o => o.course !== 'drink'); if (!drinks.length) drinks.push(WATER); const all = new Map([...drinks, ...rest].map(i => [i, dish(i)]));
    if (s) s.home(); yield slept(1.5 + 0.22 * Math.max(...drinks.map(d => d.make))); if (!T) return; T.card.G.visible = false; if (s) s.carry(null);
    for (let n = 0; n < drinks.length; n++) { const d = all.get(drinks[n]); yield* bring(d, spot(...[[0.125, 0.165], [0.245, 0.105], [-0.15, 0.17]][n && T.guest ? 2 : n] || [0.245, 0.105], 0.045), n === 0 && !T.skip ? pickOf(['Here’s your ' + plainName(d.it) + '.', 'One ' + plainName(d.it) + '.', 'There you go.'], 'd' + d.it.name) : ''); if (!T) return; T.drinks.push(d); }
    T.skip = false; for (let k = 0; k < rest.length; k++) {
      const it = rest[k], d = all.get(it); T.stage = 'food'; if (T.phase !== 'check') T.phase = 'wait'; if (s) s.home(); yield slept(k ? 3 : 0.6 * it.make); if (!T) return;
      yield* bring(d, spot(0, 0, (d.meta.plate || 0.13) * 0.6), T.skip ? '' : it.hot ? pickOf(['Careful, the plate is hot. Enjoy!', 'Here we are. Enjoy.', 'And the ' + plainName(it) + '. Enjoy!'], 'e' + it.name) : pickOf(['Here we are. Enjoy.', 'And the ' + plainName(it) + '. Enjoy!'], 'e' + it.name)); if (!T) return; T.plates.push(d); T.plate = d; T.phase = 'eat'; T.skip = false; if (s) s.home();
      yield () => !T || d.done && !T.act; if (!T) return; yield 2.2; if (!T) return; if (T.fist) yield* putDown(); yield* coming(s); if (!T) return; if (k === rest.length - 1) say(s, pickOf(['How was everything?', 'All finished? I’ll take that.', 'I’ll get this out of your way.'], 'c' + it.name)); yield* clear(d); if (!T) return; T.plate = null;
    }
    T.phase = 'after'; T.stage = ''; if (s) s.home();
  }
  // a menu as things of the library lie: on its back, its top away from who reads it. So the staff can take it up
  function shell(c) { const H = new THREE.Group(); H.position.copy(c.G.position); H.rotation.y = -turn(); T.place.G.add(H); H.add(c.G); c.G.position.set(0, 0, 0); c.G.rotation.set(-Math.PI / 2, 0, 0); return H; }
  // somebody brings a dish and puts it down; if nobody can, or the player does not want to wait, it is there a moment later. What is farther in than an arm reaches is put down at the edge and pushed over
  const near = (s, v) => { const p = roomly(v), a = s.at, dx = p[0] - a[0], dy = p[1] - a[1], d = Math.hypot(dx, dy), k = Math.min(1, 0.74 / d); return [a[0] + dx * k, a[1] + dy * k, p[2]]; };
  function* bring(d, p, line, how) {
    const s = T.server, v = toG(p), G = d.G; if (s && !s.gone && !T.skip) { let there = false, put = false; T.place.G.add(G); T.things.add(G); s.carry(G, how || d.grip, d.how === 'drink' ? d.vessel : undefined); comes(s, () => { there = true; }); yield till(() => there || T.skip || s.gone, 25); if (T && !T.skip) { s.put(near(s, v), () => { put = true; }); if (line) say(s, line); yield till(() => put || T.skip, 5); } if (T && !put) { s.carry(null); if (T.skip) { let done = false; later(() => { done = true; }); yield till(() => done, 2); } } }
    else { let done = false; later(() => { done = true; }); yield till(() => done, 2); } if (!T) return;
    lay(G, p, 0, G.parent ? 0.45 : 0); if (d.pot) lay(d.pot, spot(0.27, 0.16, 0.08)); hit(d.how === 'drink' ? 'glass' : 'plate', 0.9);
  }
  function* clear(d) { const s = T.server; if (s && !T.skip) { let got = false; s.take(d.G, () => { got = true; }, 'plate'); yield till(() => got || T.skip, 4); if (!T) return; hit('stack', 0.7); T.gone = d; T.after = time + 9; if (!got) lift(d.G); } else { yield 0.4; if (T) lift(d.G); } }

  // ----------------------------------------------------------------------------- eating and drinking. The hands do one thing at a time; what is asked for meanwhile comes next
  const TOOLOF = { fork: 'fork', spoon: 'spoon', sticks: 'chopstick' }, SHARP = { fork: [0, 0.006, -0.098], spoon: [0, 0.006, -0.092], sticks: [0, 0.002, -0.136] }; let eDown = false;
  const done = () => { let q = false; return [() => { q = true; }, till(() => q, 7)]; }, drinkOf = () => T.drinks.find(d => !d.done);
  function want(w) { if (!T) return; T.next = w; if (!T.hands) T.hands = run(doing()); }
  function* doing() { while (T && T.next) { const w = T.next; T.next = ''; if (w === 'bite') yield* biting(); else yield* sipping(); if (T) T.act = ''; if (T && eDown && !T.next && T.plate && !T.plate.done && T.phase === 'eat') T.next = 'bite'; } if (T) T.hands = null; }
  // the hand goes to the fork first, and then the fork goes with it
  function* takeUp(how) {
    const n = TOOLOF[how], o = T.tools[n], f = F(); if (!o) { MANNERS.hold(f, 1, how); T.fist = how; return; } const p = toSeat(o.position); T.act = 'take'; MANNERS.reach(f, 1, [p[0], p[1] + 0.03, p[2] - 0.02], { what: 'grip' }); yield 0.5; if (!T) return; MANNERS.reach(f, 1, null); MANNERS.hold(f, 1, how); T.fist = how; grasp(o, 1, how, null, 0.2);
    if (how === 'sticks' && T.tools.chopstick2) grasp(T.tools.chopstick2, 1, how, new THREE.Matrix4().makeRotationY(-0.045).setPosition(0.009, 0.002, 0), 0.2); hit(how === 'sticks' ? 'sticks' : 'fork', 0.5); yield 0.2;
  }
  // and down with it: onto the edge of the plate, or back onto the plate if it was something one bites into
  function* putDown() {
    const how = T.fist, f = F(), d = T.plate, b = d ? toSeat(d.G.position) : spot(0, 0, 0.1), r = d && d.meta.plate || 0.12; T.act = 'put'; if (how === 'hand') { MANNERS.hold(f, 1, null); lay(d.bite, [b[0], b[1] + 0.03, b[2]], Math.PI, 0.35); T.fist = ''; yield 0.4; return; }
    const o = T.tools[TOOLOF[how]], p = [b[0] + r * 0.62, b[1] + 0.024, b[2] - r * 0.30]; MANNERS.reach(f, 1, [p[0] + 0.04, p[1] + 0.03, p[2] - 0.05], { what: 'grip' }); yield 0.45; if (!T) return; MANNERS.reach(f, 1, null); MANNERS.hold(f, 1, null); if (o) lay(o, p, -0.55, 0.15); if (how === 'sticks' && T.tools.chopstick2) lay(T.tools.chopstick2, [p[0] + 0.010, p[1], p[2]], -0.50, 0.15); T.fist = ''; hit(how === 'sticks' ? 'sticks' : 'fork', 0.6); yield 0.25;
  }
  function* biting() {
    const d = T.plate, f = F(); if (!d || d.done || !d.G.parent) return; const hand = d.how === 'hand', tool = TOOLOF[d.how]; if (T.fist && T.fist !== d.how) yield* putDown(); if (!T) return; if (tool && !T.fist) yield* takeUp(d.how); if (!T) return;
    const o = tool && T.tools[tool], q = d.next(), b = toSeat(d.G.position), at = [b[0] + q[0], b[1] + q[1], b[2] + q[2]], r = clamp((d.meta.grip || 0.05), 0.03, 0.08), [end, wait] = done(); T.act = 'bite';
    MANNERS.act(f, 'bite', { with: d.how, at, m: 1, e: hand ? [r, 0.0, 0.004] : undefined, on: w => {
      if (!T) return; if (w === 'take') { if (hand) { const n = d.per - d.n % d.per; T.fist = 'hand'; d.bite.scale.setScalar(1); if (d.bite.parent !== T.place.G) lay(d.bite, at, Math.PI); grasp(d.bite, 1, 'burger', FLIP, 0.12); d.looks(Math.min(n, d.of - d.n)); hit('paper', 0.35); } else { d.n++; d.looks(); if (o) { o.add(d.bite); d.bite.position.set(...SHARP[d.how]); d.bite.rotation.set(0, 0, 0); } hit(d.how === 'sticks' ? 'sticks' : 'fork', 0.8); } }
      else if (w === 'mouth') { if (hand) { d.n++; const left = d.per - (d.n - 1) % d.per - 1; d.bite.scale.setScalar(0.74 + 0.26 * left / d.per); if (!left || d.done) { lift(d.bite); T.fist = ''; } } else if (d.bite.parent) d.bite.parent.remove(d.bite); tasted(d); hit(/chicken|fishchips|tacos|croissant|pizza|springrolls|salad|sandwich|tempura/.test(d.it.food) ? 'crisp' : 'chew', 0.6); }
      else if (w === 'done') { if (hand && !T.fist) MANNERS.hold(f, 1, null); end(); }
    } }); yield wait; if (!T) return; if (d.done) { if (T.fist) yield* putDown(); if (T) plateNext(); if (T && T.carried && T.plate && T.plate.done && !drinkOf()) T.phase = 'done'; }
  }
  function sink(d) { d.from = d.whole.userData.level === undefined ? 1 : d.whole.userData.level; d.to = Math.max(0, 1 - d.n / d.of); d.sink = 0; }
  function* sipping() {
    const d = drinkOf(), f = F(); if (!d) return; if (T.fist) yield* putDown(); if (!T) return; const p = toSeat(d.G.position), v = d.vessel, m = p[0] < T.at.plate[0] - 0.05 && v.with !== 'ear' ? -1 : 1, cup = d.whole, [end, wait] = done(); T.act = 'sip';
    MANNERS.act(f, 'sip', { ...v, tilt: tipped(d), at: [p[0], p[1] + d.up, p[2]], m, on: w => { if (!T) return; if (w === 'take') { into(cup, T.place.G); grasp(cup, m, v.with, null, 0.12); hit('take', 0.5); } else if (w === 'mouth') { d.n++; sink(d); tasted(d); hit('sip', 0.8); } else if (w === 'put') { stood(d); hit(d.saucer ? 'saucer' : 'glass', 0.7); } else if (w === 'done') end(); } }); yield wait; if (!T) return; if (cup.parent !== d.G) stood(d); if (T.carried && !drinkOf() && !T.plates.some(q => !q.done)) T.phase = 'done';
  }
  function stood(d) { into(d.whole, d.G); start(d.whole, 0.12, { at: V3(0, d.up, 0), to: new THREE.Quaternion() }); }      // the cup, back on its saucer
  // the first taste of something they have ordered: from now on they have eaten there
  function tasted(d) { const t = d.tab; if (!t || t.counted || d.it.gift) return; t.counted = true; ate(t.place); if (T) T.eaten = true; }

  // ----------------------------------------------------------------------------- the check
  function wantCheck() { if (T.phase === 'check' || T.bill || T.paid) return; if (T.serving) { jobs = jobs.filter(j => j !== T.serving); T.serving = null; } T.phase = 'wait'; T.stage = 'check'; T.skip = false; run(bringCheck()); }
  function* bringCheck() {
    const s = T.server || (T.server = server('server', 'host', 'bartender', 'cashier')); if (s) s.look('player'); you('Could I have the check, please?'); if (T.fist) yield* putDown(); yield slept(1.6); if (!T) return; const poi = T.poi, home = TOWN_INFO[T.place.town || 'kirkland'], what = { items: T.order, who: T.who, table: T.table, town: home ? home.name : 'Kirkland', free: free(), tax: TAX, no: Math.floor(time) }; if (s) { s.nod(); s.home(); } yield slept(3.2); if (!T) return;
    const c = PRINT.check(poi, what), G = new THREE.Group(), tray = thing('check_tray_open'), paper = new THREE.Mesh(new THREE.PlaneGeometry(c.w, c.h, 1, 12), new THREE.MeshStandardMaterial({ map: texFrom(c.canvas, { aniso: 8 }), roughness: 0.7, emissive: 0xffffff, emissiveIntensity: 0.05 })); { const A = paper.geometry.attributes.position; for (let i = 0; i < A.count; i++) { const v = A.getY(i) / c.h; A.setZ(i, 0.010 * Math.pow(Math.max(0, v + 0.05), 2) * 4 + 0.012 * Math.pow(Math.max(0, -v - 0.25), 2) * 6); } paper.geometry.computeVertexNormals(); } paper.rotation.x = -Math.PI / 2; paper.position.y = 0.0085; paper.receiveShadow = true; paper.material.emissiveMap = paper.material.map; G.add(tray, paper); T.bill = { G, c, what, paper, pen: null }; if (T.plate) { const d = T.plate; if (d.G.parent === T.place.G) { const q = toSeat(d.G.position); lay(d.G, [q[0] - 0.16, q[1], q[2] + 0.12], 0, 0.6); } T.plate = null; }      // (what is still on the table is moved aside)
    const p = spot(-0.02, 0.02, 0.11); if (s && !T.skip) { let there = false, put = false; T.place.G.add(G); s.carry(G, 'card'); comes(s, () => { there = true; }); yield till(() => there || T.skip, 20); if (!T) return; if (!T.skip) { s.put(near(s, toG(p)), () => { put = true; }); say(s, free() ? 'This one’s on the house.' : pickOf(['No rush at all.', 'Whenever you’re ready.', 'Here you are. Take your time.'], 'b' + poi.name)); yield till(() => put || T.skip, 5); } if (T && !put) s.carry(null); } if (!T) return;
    lay(G, p, 0, 0.35); hit('tray', 0.7); if (s) s.home(); yield 0.35; if (!T) return; T.phase = 'check'; T.tip = free() ? 0 : 2; SEATED.glide(1.0);
  }
  const TIPS = [0, 18, 20, 22], due = () => { const s = total(), t = Math.round(s * TAX * 100) / 100, tip = free() ? 0 : Math.round(s * TIPS[T.tip]) / 100; return { tip, all: Math.round((s + t + tip) * 100) / 100 }; };
  function tips(d) { T.tip = clamp(T.tip + d, 0, TIPS.length - 1); if (due().all > CITY.cash()) T.tip = Math.max(0, T.tip - 1); hit('tickle', 0.4); }
  function reprint(more) { const b = T.bill; Object.assign(b.what, more); b.c = PRINT.check(T.poi, b.what); const old = b.paper.material.map; b.paper.material.map = b.paper.material.emissiveMap = texFrom(b.c.canvas, { aniso: 8 }); if (old) old.dispose(); }
  function pay() { if (!T.bill || T.paying) return; T.paying = true; run(signing()); }
  function* signing() {
    const b = T.bill, f = F(); while (T && due().all > CITY.cash() && T.tip) T.tip--; const { tip, all } = due(); if (!free()) {
      b.pen = thing('pen'); grasp(b.pen, 1, 'pen'); MANNERS.hold(f, 1, 'pen'); const line = (k, x) => { const y = b.c.line(k); return toSeat(V3((x - 0.5) * b.c.w, 0.012, (y - 0.5) * b.c.h).applyQuaternion(b.G.quaternion).add(b.G.position)); }, write = function* (k, secs, then) { const t0 = time; while (T && time < t0 + secs) { const u = (time - t0) / secs, p = line(k, lerp(0.38, 0.78, u)); p[1] += 0.004 + 0.003 * Math.abs(Math.sin(u * 26)); MANNERS.reach(f, 1, p, { what: 'pen' }); if (Math.random() < 0.12) hit('pencil', 0.35); yield 0; } if (T) then(); };
      if (T.tip) yield* write('tip', 1.0, () => reprint({ tip })); else reprint({ tip: '—' }); if (!T) return; yield* write('sum', 1.0, () => reprint({ total: all })); if (!T) return; yield* write('sign', 1.1, () => reprint({ signed: AVATAR.me.name || 'You' })); if (!T) return; MANNERS.reach(f, 1, null); MANNERS.hold(f, 1, null); lift(b.pen);
    }
    if (!free() && !CITY.spend(all, T.menu.short)) { T.paying = false; return; } T.paid = true; T.phase = 'done'; SEATED.glide(1.1); hit(free() ? 'yes' : 'till', 0.8); yield 0.8; if (!T) return; const s = T.server; yield* coming(s, 12); if (!T) return; say(s, pickOf(late() ? ['Thank you so much. Have a good night.', 'Thanks for coming in. Good night.'] : ['Thank you so much. Have a good one.', 'Thanks for coming in. See you soon.'], 'bye' + T.poi.name)); if (s && T.bill) { let got = false; s.take(T.bill.G, () => { got = true; }, 'card'); yield till(() => got, 4); } if (T) release();
  }

  // ----------------------------------------------------------------------------- at a counter: said, paid, made, taken along
  const OUT = /^(togo|cone|cup|boba|iced|juice|soda|water|croissant|donut|muffin|pretzel|hotdog|bagel|burrito|wrap|sandwich)$/, SAME = /^(cone|cup|boba|iced|juice|soda|water)$/;      // OUT: what one can walk out with; SAME: it is the same thing whether one does or not
  const till1 = p => p.marks('order')[0] || null, crew = p => { const o = till1(p), a = o && (o.at || [o.x, o.y]); return p.marks('stand').filter(s => /cashier|barista|bartender|server|cook/.test(s.role || '')).sort((q, r) => Math.hypot(q.x - a[0], q.y - a[1]) - Math.hypot(r.x - a[0], r.y - a[1])); };
  function counter() {
    const place = INSIDE.at, o = place && till1(place); if (T || C || !o || !poses()) return false; const a = (o.h || 0) * D2R, d = [(o.at ? o.at[0] : o.x) - o.x, (o.at ? o.at[1] : o.y) - o.y], x = d[0] * Math.cos(a) - d[1] * Math.sin(a), z = o.at ? d[0] * Math.sin(a) + d[1] * Math.cos(a) : 0.7, edge = Math.max(0.24, z - 0.30), S = SEATED.mark(place, { x: o.x, y: o.y, z: 0, h: o.h, at: [o.x, o.y] }); T = fresh(place, S, { stand: true, put: [x, z] });
    const front = people() && GUESTS.front, go = () => { if (!T || T.seat !== S) return; if (!SEATED.sit(S, { stand: { top: o.z || 1.05, edge, plate: [clamp(x, -0.15, 0.15), edge + 0.13] }, then: seated, tote: () => T ? T.tote : {}, pose, shot, keys, move, down, gone, mood: moods })) { T = null; if (front) front(false); return; } T.at = SEATED.at; setUp(false); document.body.classList.add('dining'); };
    if (front) { FOOT.hold(true); run((function* () { const t = time; yield () => !T || front(true) || time > t + 9; if (T) { FOOT.hold(false); go(); } })()); } else go(); return true;      // (whoever is being served just now takes their things and goes first)
  }
  function* met() { const s = yield* somebody(4, 'cashier', 'barista', 'bartender', 'server', 'host', 'cook'), b = T && crew(T.place)[0]; if (!T) { back(s); return; } T.server = s; if (s) { s.look('player'); if (b && Math.hypot(s.at[0] - b.x, s.at[1] - b.y) > 0.4) s.go([b.x, b.y], b.h); } yield 0.3; if (!T) return; say(s, pickOf(late() ? ['Good evening. What can I get you?', 'Hi. What’ll it be?'] : ['Hi there. What can I get you?', 'Hello! What can I get started for you?', 'Hey. What’ll it be?'], 'hi' + T.poi.name + Math.floor(time))); yield till(() => T.card, 6); yield 0.9; if (T && T.phase === 'seated') openMenu(); }
  function* sold() {
    const s = T.server, L = T.order; T.stage = 'order'; you(asks()); yield slept(2.0); if (!T) return; const can = L.length < 3 && L.every(i => OUT.test(i.food) || CUPS.test(i.food)); T.out = can && L.every(i => SAME.test(i.food));
    if (can && !T.out) { say(s, 'For here, or to go?', 60); T.phase = 'where'; yield () => !T || T.phase !== 'where'; if (!T) return; said = null; you(T.out ? 'To go, please.' : 'For here, please.'); yield slept(1.0); if (!T) return; }
    if (free()) { say(s, 'This one’s on the house.'); T.phase = 'wait'; yield slept(1.4); } else { T.tip = 1; say(s, 'That’s ' + CITY.money(bill()) + ', please.', 60); T.phase = 'pay'; yield () => !T || T.phase !== 'pay'; if (!T) return; said = null; hit('till', 0.8); yield slept(0.7); } if (!T) return; T.paid = true; T.phase = 'wait'; T.stage = 'made'; T.skip = false;
    // somebody makes it: whoever stands at the machine or the grill, else the one who took the order goes there
    const all = L.map(i => dish(T.out && CUPS.test(i.food) ? Object.assign({}, i, { food: 'togo' }) : i)); for (const d of all) if (d.how !== 'drink') { if (T.out) { d.show(d.bite); d.bare = true; } } let secs = 0; L.forEach((i, k) => { const at = 0.8 + 1.8 * k; run((function* () { yield slept(at); if (T && !T.skip && typeof ROOMTONE !== 'undefined' && ROOMTONE) ROOMTONE.make(i.food); })()); secs = Math.max(secs, at + clamp(i.make * 0.75, 3, 8)); });
    const other = people() ? GUESTS.staff('barista') || GUESTS.staff('cook') : null, work = crew(T.place).find(q => /barista|cook/.test(q.role)), b0 = crew(T.place)[0]; if (s && !other && work) { s.look(null); s.go([work.x, work.y], work.h); } else if (s) { s.look(null); s.home(); } yield slept(secs); if (!T) return;
    const w = other && !other.mine && !other.gone ? other : s; if (w && w !== s) w.busy(true); const tray = !T.out && (all.length > 2 || T.place.kind === 'grill') ? thing('tray_square') : null, C0 = T.put, side = w && w !== s && b0 && work ? Math.sign((work.x - b0.x) * Math.cos(turn()) - (work.y - b0.y) * Math.sin(turn())) || 1 : 0, spots = all.map((_, k) => tray ? [C0[0], T.at.top, C0[1]] : [clamp(C0[0], -0.2, 0.2) + side * 0.12 + (k - (all.length - 1) / 2) * 0.19, T.at.top, C0[1] - 0.05]);
    if (tray) { all.forEach((d, k) => { tray.add(d.G); d.G.position.set(...(d.how === 'drink' ? [k > 1 ? -0.13 : 0.13, 0.012, -0.07] : [k > 1 ? -0.12 : -0.03, 0.012, 0.035])); }); yield* handed(w, { G: tray, grip: 'plate' }, spots[0], b0, side); T.tray = tray; } else for (let k = 0; k < all.length; k++) { yield* handed(w, all[k], spots[k], b0, side); if (!T) return; } if (!T) return;
    say(w || s, pickOf(all.length > 1 ? ['Here you go. Enjoy!', 'All yours. Enjoy!'] : ['One ' + plainName(L[0]) + '. Enjoy!', 'Here you go. Enjoy!'], 'g' + T.poi.name + L[0].name)); if (w && w !== s) back(w); if (s) { s.look('player'); if (w === s) s.nod(); } T.skip = false; T.phase = 'take'; yield () => !T || T.phase !== 'take'; if (!T) return;
    // into the hands
    const f = F(), O = []; if (tray) { T.tote = { both: 'tray' }; yield 0.35; if (!T) return; grasp(tray, 1, 'tray', null, 0.3); O.push(...all.map(d => ({ d, m: 0, how: 'tray' }))); hit('tray', 0.6); yield 0.4; }
    else for (let k = 0; k < all.length; k++) { const d = all[k], m = all.length < 2 ? 1 : all.some(q => q.grip === 'ear') ? (d.grip === 'ear' && (k === 0 || all[0].grip !== 'ear') ? 1 : -1) : spots[k][0] > spots[1 - k][0] ? 1 : -1, [end, wait] = done(); sized(m, d); MANNERS.act(f, 'pick', { m, what: d.grip, at: toSeat(d.G.position), on: q => { if (!T) return; if (q === 'take') { grasp(d.G, m, d.grip, d.how === 'hand' && T.out ? UPRIGHT : null); T.tote[m > 0 ? 'right' : 'left'] = d.grip; O.push({ d, m, how: d.grip }); hit('take', 0.6); } else if (q === 'done') end(); } }); yield wait; if (!T) return; }
    const place = T.place, out = T.out; for (const d of all) T.things.delete(d.G); if (tray) T.things.delete(tray); T.phase = 'gone'; carry({ place, out, L: O, tray }); SEATED.drop();
  }
  // somebody behind the counter puts it down on it
  function* handed(s, d, p, b, side) { const v = toG(p); if (s && b && !T.skip) { let there = false, put = false; const a = turn(), at = [b.x + Math.cos(a) * 0.55 * side, b.y - Math.sin(a) * 0.55 * side]; T.place.G.add(d.G); T.things.add(d.G); s.carry(d.G, d.grip, d.how === 'drink' ? d.vessel : undefined); s.look(null); s.go(at, b.h, () => { there = true; }); yield till(() => there || T.skip, 9); if (T && !T.skip) { s.put(near(s, v), () => { put = true; }); yield till(() => put || T.skip, 4); } if (T && !put) s.carry(null); if (!T) return; } lay(d.G, p, 0, 0.3); hit(d.how === 'drink' ? 'glass' : 'plate', 0.8); }

  // ----------------------------------------------------------------------------- on foot, with it in their hands: from the counter to a table, or out into the street
  let C = null, rest = 0, before = null;      // C: { place, out: whether it may leave the house, L: [{ d, m, how }], tray, t }
  function carry(o) { C = Object.assign({ t: 0, busy: 0 }, o); for (const o of [C.tray, ...C.L.map(q => C.tray ? null : q.d.G)]) if (o) into(o, scene); if (FOOT.hands !== hands) before = FOOT.hands; FOOT.hands = hands; }
  let handT = 0; function hands(f, dt) { handT += dt; const g = m => { const q = C && C.L.find(q => q.m === m && !q.down); return q ? q.how : null; }; MANNERS.tote(f, dt, handT, C && C.tray && !C.laid ? { both: 'tray' } : { right: g(1), left: g(-1) }); if (!C && (rest -= dt) <= 0) FOOT.hands = before; }
  function drop() { if (!C) return; for (const q of C.L) q.d.free(); if (C.tray) away(C.tray); C = null; rest = 0.7; }
  const sized = (m, d) => { const M = MANNERS.state(F()); (M.size || (M.size = {}))[m] = d.how === 'drink' || d.bare ? d.vessel : null; };
  const sips = () => C && !C.tray ? C.L.filter(q => q.how !== 'plate' && !q.d.saucer) : [];
  function swig() {
    const L = sips(), q = L.find(q => !q.d.done), f = F(); if (!C || time < C.busy) return; if (!q) { hit('bin', 0.7); drop(); return; } const d = q.d; C.busy = time + 3.4;
    MANNERS.act(f, 'sip', { ...d.vessel, with: q.how, tilt: d.how === 'drink' ? tipped(d) : 0.5, m: q.m, on: w => { if (!C) return; if (w === 'mouth') { d.n++; if (d.how === 'drink') sink(d); else { d.bite.scale.setScalar(1 - 0.36 * d.n / d.of); if (d.done) d.G.visible = false; } tasted(d); hit(d.how === 'drink' ? 'sip' : 'crisp', 0.7); } else if (w === 'done') { C.busy = 0; if (d.done && d.how !== 'drink') { d.free(); C.L = C.L.filter(o => o !== q); if (!C.L.length) drop(); } } } });
  }
  // down onto the table with it, before they sit down themselves: turned to the table, one hand after the other
  function* setDown(c, next) {
    const S = T.seat; T.at = SEATED.at; const own1 = p => { const q = toTown(toG(p)), dx = q[0] - P.x, dz = q[2] - P.z, n = Math.sin(P.h), k = Math.cos(P.h); return [k * dx - n * dz, q[1] - S.up, n * dx + k * dz]; }, m0 = toTown(toG(spot(0.05, 0.05, 0.1))), turned = function* (h) { let there = false; FOOT.lead([[P.x, P.z]], { h, then: () => { there = true; } }); yield till(() => there, 2.5); };
    yield* turned(Math.atan2(m0[0] - P.x, m0[2] - P.z)); if (!T) return; for (const { d } of c.L) { d.tab = d.tab || T.tab; if (d.how === 'drink') T.drinks.push(d); else if (!T.guest) T.plates.push(d); }
    if (c.tray) { c.laid = true; for (const q of c.L) into(q.d.G, scene); lay(c.tray, spot(0.03, 0.03, 0.17), 0, 0.5); let nd = 0; for (const { d } of c.L) lay(d.G, (p => [p[0], p[1] + 0.012, p[2]])(d.how === 'drink' ? spot(nd++ ? -0.13 : 0.16, 0.10, 0.045) : spot(T.plates.indexOf(d) ? -0.10 : 0, T.plates.indexOf(d) ? 0.09 : 0, 0.09)), 0, 0.5); hit('tray', 0.7); yield 0.6; }
    else for (const q of c.L) { const d = q.d, i = (d.how === 'drink' ? T.drinks : T.plates).indexOf(d), p = d.how === 'drink' ? spot(i || T.guest ? 0.235 : 0.125, i || T.guest ? 0.10 : 0.165, 0.045) : spot(i ? -0.18 : 0, i ? 0.10 : 0, 0.09), [end, wait] = done(); MANNERS.act(F(), 'set', { m: q.m, what: q.how, at: own1(p), on: w => { if (!T) return; if (w === 'put') { q.down = true; lay(d.G, p, 0, 0.15); hit(d.how === 'drink' ? 'glass' : 'plate', 0.8); } else if (w === 'done') end(); } }); yield wait; if (!T) return; if (!q.down) { q.down = true; lay(d.G, p); } }
    if (!T) return; T.outs = c.out; C = null; rest = 0.7; yield 0.15; if (!T) return; const w = MANNERS.way(S.mark, 0); yield* turned(S.place.heading(w[3])); if (T) next();
  }

  // ----------------------------------------------------------------------------- every frame, on top of the seat's own pose: what the hands hold and where they are
  function gazeAt() {               // where the eyes go, when what the hands do does not want them: to whoever speaks to them, onto the page, down onto the check
    if (!T) return null; const w = said && said.who || (T.phase === 'wait' || T.stand) && T.server, f = w && w.face && !w.gone ? w.face() : null; if (T.phase === 'menu' && T.card) return toSeat(T.card.G.position); if (T.phase === 'check' && T.bill) return toSeat(T.bill.G.position); if (f) { const q = toSeat(V3(f[0], f[2], -f[1])), d = Math.hypot(q[0], q[2]); if (d > 4 || q[2] < 0 && Math.abs(q[0]) < 0.3) return null; return q[2] < 0.35 * Math.abs(q[0]) ? [q[0], (q[1] - 0.8) * 0.7 + 0.8, 0.35 * Math.abs(q[0])] : q; } return null;      // (as far round as a neck goes)
  }
  function pose(f, dt) {
    if (!T) return; T.at = SEATED.at; T.at.full = !!T.plate; T.eyes = MANNERS.eyes(f); if (T.wants) openMenu();      // (full: hands rest beside the plate, not on it)
    if (!T.card || T.card.G.parent !== T.place.G) return;
    const was = T.hold; T.hold = clamp(T.hold + (T.want ? dt / 1.15 : -dt / 0.95), 0, 1); if (T.hold !== was || T.hold > 0) hold(T.hold); const c = T.card, on = T.hold > 0.02 && (T.want || T.hold > 0.12); if (on) {
      // the hand on whose side of the page the line is points at it, from the edge, so that nothing one wants to read lies under it; the other one holds on
      T.reads = true; const h = T.hold > 0.95 ? c.at : null, side = !h ? 0 : (c.fold ? h.page === 1 : h.x + h.w / 2 < 0.45) ? -1 : 1; if (side !== T.side) { T.side = side; T.fp = null; } for (const m of [1, -1]) {
        const E = c.fold ? local(m > 0 ? c.on(2, 0.985, 0.86) : c.on(1, 0.015, 0.86)) : local(c.on(0, m > 0 ? 1.01 : -0.01, 0.89)); if (m !== side) { MANNERS.reach(f, m, E, { what: 'edge' }); continue; } const p = local(m > 0 ? c.point(h, 1.075, 0.45) : c.on(h.page, Math.max(0.012, h.x - 0.10), h.y + h.h * 0.45, 0.004)), q = T.fp || (T.fp = E.slice()), k = 1 - Math.exp(-dt * 11); for (let i = 0; i < 3; i++) q[i] += (p[i] - q[i]) * k; MANNERS.reach(f, m, q, { what: 'finger', dir: [-m * 0.80, 0.25, 0.48], pal: [m * 0.05, -0.48, 0.88] });
      }
    } else if (T.reads) { T.reads = false; T.fp = null; MANNERS.reach(f, 1, null); MANNERS.reach(f, -1, null); }
  }

  // ---- the camera where the scene has a shot of its own: the menu before the eyes, the check on the table
  function shot() {
    if (!T) return null; const face = (G, w, h, room = 1.08, from = null, fov0 = 60) => { const c = toTown(G.position), e = from || SEATED.pt(...T.eye0 || [0, 0.84, 0.1]), d = Math.hypot(c[0] - e[0], c[1] - e[1], c[2] - e[2]), a = camera.aspect, fov = 2 * Math.atan(Math.max(h / 2, w / 2 / a) * room / d) / D2R; return { x: e[0], y: e[1], z: e[2], lx: c[0], ly: c[1], lz: c[2], fov: Math.min(fov0, fov) }; };
    if (T.phase === 'menu' && T.card && T.eye0) return face(T.card.G, T.card.w, T.card.h, 1.07); if (T.phase === 'check' && T.bill && T.bill.G.parent) { const e = T.eyes || [0, 0.84, 0.1]; return face(T.bill.G, T.bill.c.w * 1.5, T.bill.c.h, 1.18, SEATED.pt(e[0] * 0.5, e[1] + 0.02, e[2] + 0.13)); } return null;
  }
  function focus() { if (!T || !SEATED.on() || SEATED.state !== 'sit') return null; const n = SEATED.now; if (T.phase === 'menu') return [0.62, 0.030, 0.92]; if (T.phase === 'check') return [0.75, 0.022, 0.95]; if (SEATED.view.k === 2) { const e = SEATED.pt(0, T.stand ? 1.5 : 0.8, 0), d = Math.hypot(e[0] - n.x, e[1] - n.y, e[2] - n.z); return [d + 0.40, 0.030, 0.97]; } if (SEATED.view.k === 3) return [0.52, 0.016, 0.97]; if (SEATED.view.k === 1 && T.plate) return [1.25, 0.012, 1]; return null; }

  // ----------------------------------------------------------------------------- the keys, and the mouse over the menu
  const ray = new THREE.Raycaster(), ptr = new THREE.Vector2(); let moved = 0;
  function under(e) { ptr.set(e.clientX / innerWidth * 2 - 1, 1 - e.clientY / innerHeight * 2); ray.setFromCamera(ptr, camera); return T.card.hit(ray); }
  function move(e) { if (!T || T.phase !== 'menu' || T.hold < 0.9) return; const h = under(e); document.body.classList.toggle('picking', !!h); if (h !== T.over) { T.over = h; if (h) T.sel = T.card.D.hits.indexOf(h); T.card.over(h); if (h) hit('tickle', 0.3); } moved = time; }
  function down(e) { if (!T || T.phase !== 'menu') return false; if (T.hold < 0.9) return true; const h = under(e); if (h) { T.over = h; T.sel = T.card.D.hits.indexOf(h); T.card.over(h); toggle(h.item); } return true; }
  function step1(d, page) { const H = T.card.D.hits; if (!H.length) return; if (T.sel < 0) T.sel = 0; else if (page) { const a = H[T.sel], L = H.filter(q => page > 0 ? q.page > a.page || q.page === a.page && q.x > a.x + 0.2 : q.page < a.page || q.page === a.page && q.x < a.x - 0.2); if (!L.length) return; T.sel = H.indexOf(L.reduce((b, q) => Math.abs(q.y - a.y) < Math.abs(b.y - a.y) ? q : b)); } else T.sel = (T.sel + d + H.length) % H.length; T.over = H[T.sel]; T.card.over(T.over); hit('tickle', 0.3); }
  let digits = '', digitT = 0;
  function keys(c) {
    if (!T) return false; const E = c === 'KeyE' || c === 'Enter' || c === 'NumpadEnter', dg = /^(?:Digit|Numpad)(\d)$/.exec(c), up = c === 'ArrowRight' || c === 'ArrowUp' || c === 'KeyD' || c === 'KeyW', dn = c === 'ArrowLeft' || c === 'ArrowDown' || c === 'KeyA' || c === 'KeyS', quit = c === 'KeyF' || c === 'Escape', drink = c === 'KeyQ' && !T.stand && drinkOf();
    if (T.phase === 'seated') { if (E || c === 'KeyM') { openMenu(); return true; } }
    else if (T.phase === 'menu') {
      if (c === 'ArrowDown' || c === 'KeyS') step1(1); else if (c === 'ArrowUp' || c === 'KeyW') step1(-1); else if (c === 'ArrowRight' || c === 'KeyD') step1(0, 1); else if (c === 'ArrowLeft' || c === 'KeyA') step1(0, -1); else if (E) { if (T.over) toggle(T.over.item); else step1(1); } else if (dg) { digits = time < digitT ? digits + dg[1] : dg[1]; digitT = time + 0.9; const h = T.card.D.hits.find(q => q.item.n === +digits); if (h) { if (digits.length > 1) { const p = T.card.D.hits.find(q => q.item.n === +digits.slice(0, -1)); if (p && T.order.includes(p.item)) toggle(p.item); } T.over = h; T.sel = T.card.D.hits.indexOf(h); T.card.over(h); toggle(h.item); } }
      else if (c === 'Space') send(); else if (quit) { shutMenu('seated'); if (T.stand) SEATED.up(); } return true;
    }
    else if (T.phase === 'where') { if (E || c === 'Space') { T.out = c === 'Space'; T.phase = 'wait'; return true; } }
    else if (T.phase === 'pay') { if (up || dn) { tips(up ? 1 : -1); return true; } if (E || c === 'Space') { const q = due(); if (CITY.spend(q.all, T.menu.short)) T.phase = 'wait'; return true; } }
    else if (T.phase === 'wait') { if (E || quit && T.paid) { T.skip = true; return true; } if (drink) { want('sip'); return true; } }
    else if (T.phase === 'take') { if (E || quit || c === 'Space') { T.phase = 'wait'; T.stage = 'taking'; return true; } }
    else if (T.phase === 'eat') { if (E) { eDown = true; want('bite'); return true; } if (drink) { want('sip'); return true; } if (c === 'Space' && !T.paid) { wantCheck(); return true; } }
    else if (T.phase === 'after') { if (E || c === 'Space') { wantCheck(); return true; } if (drink) { want('sip'); return true; } }
    else if (T.phase === 'check') { if (T.paying) return true; if (up || dn) { if (!free()) tips(up ? 1 : -1); return true; } if (E || c === 'Space') { pay(); return true; } }
    else if (T.phase === 'done' || T.phase === 'rest') { if (E) { SEATED.up(); return true; } if (drink) { want('sip'); return true; } } return false;
  }
  addEventListener('keyup', e => { if (e.code === 'KeyE' || e.code === 'Enter') eDown = false; });
  function hints() {
    if (!T || SEATED.state !== 'sit') { ask([]); return; } const up = ['F', T.stand ? 'Never mind' : 'Get up'], cam = ['C', 'Camera'], q = !T.stand && drinkOf() ? [['Q', 'Drink']] : []; let L = [], sum = '';
    if (T.phase === 'seated') L = [['E', 'Open the menu'], cam, up]; else if (T.phase === 'menu') { L = [['↑ ↓', 'Look'], ['E', T.over && T.order.includes(T.over.item) ? 'Not that after all' : 'Pick'], ['Space', 'Order', !T.order.length], ['F', T.stand ? 'Never mind' : 'Put it down']]; sum = T.noteT > 0 ? T.note : T.order.length ? T.order.length + (T.order.length > 1 ? ' things' : T.order[0].course === 'drink' ? ' drink' : ' dish') + (free() ? ', on the house' : ', ' + CITY.money(total())) : ''; }
    else if (T.phase === 'where') L = [['E', 'For here'], ['Space', 'To go']]; else if (T.phase === 'pay') L = [['← →', 'Tip: ' + (TIPS[T.tip] ? TIPS[T.tip] + '%' : 'none')], ['E', 'Pay ' + CITY.money(due().all)]]; else if (T.phase === 'take') L = [['E', T.tray ? 'Take the tray' : T.order.length > 1 ? 'Take them' : 'Take it']];
    else if (T.phase === 'wait') L = T.stage === 'taking' ? [] : [['E', 'Skip the wait'], ...q, cam, ...(T.stand && T.paid ? [] : [up])]; else if (T.phase === 'eat') L = [...(T.plate && !T.plate.done ? [['E', /cone|cup/.test(T.plate.it.food) ? 'Have some' : 'Take a bite']] : []), ...q, ...(T.paid ? [] : [['Space', 'The check']]), cam, up]; else if (T.phase === 'after') L = [['E', 'Ask for the check'], ...q, cam, up];
    else if (T.phase === 'check') L = T.paying ? [] : free() ? [['E', 'Say thank you']] : [['← →', 'Tip: ' + (TIPS[T.tip] ? TIPS[T.tip] + '%' : 'none')], ['E', 'Pay ' + CITY.money(due().all)]]; else if (T.phase === 'done') L = [...q, cam, up]; else if (T.phase === 'rest') { L = [cam, up]; sum = 'You order at the counter here'; } ask(L, sum);
  }

  // ----------------------------------------------------------------------------- up and away
  function rise() { if (!T) return; const f = F(); T.want = 0; T.next = ''; jobs = jobs.filter(j => j !== T.hands); T.hands = null; if (T.fist && T.fist !== 'hand' && T.tools[TOOLOF[T.fist]]) { const p = spot(0.165, 0, 0.02); lay(T.tools[TOOLOF[T.fist]], p, 0, 0.3); if (T.fist === 'sticks' && T.tools.chopstick2) lay(T.tools.chopstick2, [p[0] + 0.011, p[1], p[2]], 0, 0.3); } else if (T.fist && T.plate) lift(T.plate.bite); T.fist = ''; for (const d of T.drinks) if (d.whole.parent !== d.G) stood(d); for (const m of [1, -1]) { MANNERS.reach(f, m, null); MANNERS.hold(f, m, null); } document.body.classList.remove('picking'); if (T.eaten && !T.paid) { if (free()) T.paid = true; else { const all = Math.round(total() * (1 + TAX + 0.18) * 100) / 100, q = Math.min(all, Math.floor(CITY.cash())); if (CITY.spend(q, T.menu.short)) toast('You leave ' + CITY.money(q) + ' on the table', '#39424e', 3); T.paid = true; } } hit('chair', 0.8); }
  const left = [];                 // what stays on the tables until the player has gone
  function gone() {
    const t = T; if (!t) return; const kept = t.phase === 'gone', outs = t.outs && !kept ? t.guest ? t.guest.filter(d => !d.done) : t.drinks.concat(t.plates).filter(d => !d.done && (d.how === 'drink' || d.how === 'hand')).slice(0, 2) : []; jobs = []; release(); if (t.stand && people() && GUESTS.front) GUESTS.front(false); for (const o of t.things) if (!outs.some(d => d.G === o)) left.push(o); if (t.card) t.card.free(); if (t.bill && t.bill.G.parent) left.push(t.bill.G); T = null; eDown = false; said = null; ask([]); eYou.classList.remove('on'); document.body.classList.remove('dining', 'picking', 'later'); if (t.paid) goodbye = { place: t.place, t: time, first: t.tab.first };
    if (outs.length && AFOOT) { const L = outs.map((d, k) => ({ d, m: k ? -1 : 1, how: d.grip })); for (const q of L) sized(q.m, q.d); carry({ place: t.place, out: true, L }); for (const q of L) grasp(q.d.G, q.m, q.how, q.d.how === 'hand' ? UPRIGHT : null, 0.45); }      // (what was to go goes along again)
  }
  let goodbye = null; function sweep() { for (const o of left.splice(0)) away(o); }
  INSIDE.on('leave', () => { sweep(); goodbye = null; said = null; if (C && !C.out) { drop(); toast('You leave it inside', '#39424e', 2.4); } else if (C) for (const { d } of C.L) for (const o of [d.whole, d.bite]) if (o) outdoors(o); }); INSIDE.on('close', p => { sweep(); if (T && T.place === p) SEATED.drop(); }); if (people()) GUESTS.on('say', heard);

  // ----------------------------------------------------------------------------- where one has eaten (kept in the saved game: STORE.d.ate)
  const twice = {}, keyOf = (town, name, x, z) => { const D0 = typeof TOWN_DATA !== 'undefined' && TOWN_DATA[town], n = twice[town + name] || (twice[town + name] = D0 && D0.pois ? D0.pois.filter(p => p.name === name).length : 1); return town + '/' + name + (n > 1 && x !== undefined ? '@' + Math.round(x) + ',' + Math.round(z) : ''); };      // (a name that is there more than once in a town: with where it is)
  function ate(p) { const o = STORE.d.ate || (STORE.d.ate = {}), q = p.poi; if (!q) return; const k = keyOf(p.town, p.name, q.x, q.z), first = !o[k]; o[k] = (o[k] || 0) + 1; STORE.save(); if (first) { news = p; } }
  let news = null; const been = (town, name, x, z) => (STORE.d.ate || {})[keyOf(town, name, x, z)] || 0;
  let all = 0; function count() { if (!all) { const S = new Set(); for (const t in TOWN_DATA) for (const p of TOWN_DATA[t].pois || []) if (p.k === 'food' || p.k === 'cafe' || p.k === 'bar') S.add(keyOf(t, p.name, p.x, p.z)); all = S.size; } return [Object.keys(STORE.d.ate || {}).length, all]; }

  // ----------------------------------------------------------------------------- near a free seat, or the counter
  function seatBy() {
    const p = INSIDE.at; if (!p || !poses() || T || SEATED.on()) return null; const [x, y] = p.toRoom(P.x, P.z); let b = null, bd = 1.05; for (const m of p.marks('seat')) { if (m.table === undefined && !m.plate) continue; const q = m.at || [m.x, m.y], d = Math.min(Math.hypot(q[0] - x, q[1] - y), Math.hypot(m.x - x, m.y - y) + 0.12); if (d < bd && !(people() && GUESTS.taken(m))) { bd = d; b = m; } } return b;
  }
  function tillBy() { const p = INSIDE.at, o = p && !T && !C && poses() && self(p) ? till1(p) : null; if (!o) return false; const [x, y] = p.toRoom(P.x, P.z); return Math.hypot(o.x - x, o.y - y) < 1.25; }
  FOOT.offer(() => { if (!INSIDE.at || T) return null; if (tillBy()) return { key: 'E', text: 'Order', go: counter }; const m = seatBy(); return m ? { key: 'E', text: m.sort === 'stool' ? 'Take a seat' : 'Sit down', go: () => begin(m) } : null; });
  FOOT.offer(() => { const L = T ? [] : sips(); if (!L.length || time < C.busy) return null; const q = L.find(q => !q.d.done); return { key: 'Q', text: !q ? 'Throw it away' : q.d.how === 'drink' ? 'Drink' : 'Take a bite', go: swig }; });
  function update(dt) {
    time += dt; if (C && (!AFOOT || MODE !== 'drive')) drop(); const L = T ? [T.plate, ...T.drinks] : C ? C.L.map(q => q.d) : []; if (T) { if (T.noteT > 0) T.noteT -= dt; if (T.gone && time > T.after) { T.gone.free(); T.gone = null; } } for (const d of L) if (d) { if (d.steam) { d.warm = Math.max(0, d.warm - dt / 150); d.steam.material.uniforms.uT.value = time + 3; d.steam.material.uniforms.uK.value = d.warm; } if (d.sink !== undefined && d.sink < 1) { d.sink = Math.min(1, d.sink + dt / 0.6); level(d.whole, lerp(d.from, d.to, ease(d.sink))); } } work(dt); words(dt); hints();
    if (goodbye && INSIDE.at === goodbye.place && !T) { const y = INSIDE.at.toRoom(P.x, P.z)[1]; if (y < 2.6 && time - goodbye.t > 2) { const s = server('host', 'server', 'cashier', 'bartender', 'barista'); if (s) { s.look('player'); say(s, late() ? 'Good night!' : 'Bye now. Thank you!'); run((function* () { yield 2.5; s.look(null); s.busy(false); })()); } goodbye = null; } }
    if (news && !INSIDE.at && !T) { news = null; const [n, of] = count(); toast('You have eaten at ' + n + ' of ' + of + ' places', '#1f8a4c', 3.4); }
  }
  return { menu: p => KITCHEN.menu(p), sit: begin, counter, on: () => !!T, carries: () => !!C, update, frame, focus, been, count, say, you, keyOf, thing, get T() { return T; }, get C() { return C; }, state: () => T ? { phase: T.phase, stage: T.stage || '', hold: +T.hold.toFixed(2), order: T.order.map(o => o.name), plate: T.plate ? [T.plate.it.name, T.plate.n, T.plate.of] : null, drink: T.drinks[0] ? [T.drinks[0].it.name, T.drinks[0].n] : null, act: T.act || '', fist: T.fist, paid: T.paid } : C ? { carries: C.L.map(q => [q.d.it.food, q.how, q.d.n]), out: C.out } : null };
})();
