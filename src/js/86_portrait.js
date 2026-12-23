// =====================================================================================
// Pictures of people for the talks of the story, the People page and the phone: photographs, as if somebody had taken them, of figures dressed from the same kit as the player's own character
// (49_avatar.js). They are taken in the garage, whose lamps are moved to where a photographer would have them and put back again, so that no shader has to be made for them; what is behind
// whoever it is, out of focus, is painted.
//   PORTRAIT.take(c, o)      a canvas of this character from the chest up. o: { w, h, turn: how far their body is turned (rad), look: and the head back toward the camera, tilt, smile: -1 to 1, back: what is behind them (BACKS), seed }
//   PORTRAIT.of(who, now)    the address of the picture of one of the cast (SAGA.CAST), or null while it has not been taken; it is then taken as soon as there is a moment, and put where it was wanted
//                            (now: at once). 'You' is the player, whose picture is taken again when they have changed
//   PORTRAIT.row()           on a test page: the pictures of all the people of the story, side by side, as they come with the page (src/data/shot_faces.webp, shot_faces.txt)
// The people of the story are the same for everybody, so their pictures are not taken in the game, unless one of them has been changed since.
// =====================================================================================
const PORTRAIT = (() => {
  const W = 300, H = 330, stage = new THREE.Group(), cam = new THREE.PerspectiveCamera(11.6, W / H, 0.5, 12); stage.scale.x = -1; let F = null, shut = 0;
  // ---- what is behind them: a wall of soft colors with lights a long way off, each a disc as a lens draws it. [above, below, the colors of the lights, how many, how large]
  const BACKS = { street: [0x3a3f55, 0x1d1c26, [0xffb36b, 0xff5fa8, 0xffe0a8, 0x7fb4ff], 26, 1], garage: [0x3b332e, 0x1b1817, [0xffd39a, 0xff8a3c, 0xfff1d6], 14, 1.2], office: [0x46505c, 0x20262e, [0xcfe4ff, 0xffffff, 0x9fc2e8], 16, 1.3], tower: [0x232b3d, 0x10141f, [0x9ec7ff, 0xffd9a0, 0xc8d6ff], 40, 0.6], kitchen: [0x6a4a34, 0x2c1f18, [0xffc98a, 0xffe7c4, 0xff9d5c], 14, 1.3], police: [0x27303f, 0x12161e, [0x4c7dff, 0xff4a4a, 0xdfe8ff], 20, 1], roads: [0x5b6168, 0x2a2b2c, [0xffa73d, 0xffc46b, 0xfff2dc], 18, 1.1], day: [0x8fa7b8, 0x55604f, [0xffffff, 0xe7f2c8, 0xcfe6ff], 20, 1.4], lobby: [0x5a4636, 0x241b17, [0xffd8a0, 0xfff0d2, 0xffb866], 18, 1.1] };
  const css = (h, a = 1) => 'rgba(' + (h >> 16 & 255) + ',' + (h >> 8 & 255) + ',' + (h & 255) + ',' + a + ')';
  function behind(g, w, h, name, seed) {
    const [up, low, lights, n, size] = BACKS[name] || BACKS.street, r = mulberry(1 + Math.floor(hashStr('p' + seed) * 1e9)), L = g.createLinearGradient(0, 0, w * 0.2, h); L.addColorStop(0, css(up)); L.addColorStop(1, css(low)); g.fillStyle = L; g.fillRect(0, 0, w, h);
    for (let i = 0; i < 7; i++) { const x = r() * w, y = r() * h, q = (0.25 + 0.4 * r()) * w, G = g.createRadialGradient(x, y, 0, x, y, q), c = r() < 0.5 ? up : low; G.addColorStop(0, css(c, 0.55)); G.addColorStop(1, css(c, 0)); g.fillStyle = G; g.fillRect(0, 0, w, h); }
    g.globalCompositeOperation = 'lighter'; for (let i = 0; i < n; i++) { const x = r() * w, y = Math.pow(r(), 1.3) * h * 0.85, q = (0.022 + 0.040 * r()) * w * size, a = 0.07 + 0.20 * r() * r(), c = lights[Math.floor(r() * lights.length)], G = g.createRadialGradient(x, y, 0, x, y, q); G.addColorStop(0, css(c, a * 0.75)); G.addColorStop(0.82, css(c, a)); G.addColorStop(0.93, css(c, a * 0.9)); G.addColorStop(1, css(c, 0)); g.fillStyle = G; g.beginPath(); g.arc(x, y, q, 0, 6.2832); g.fill(); } g.globalCompositeOperation = 'source-over';
  }
  // ---- the lamps of the garage as those of a studio: a soft one from the side and above, a weak one on the shaded side, two on hair and shoulders from behind; sky: light from all round. [x, y, z, how bright, color]; the first throws the shadow
  const LAMPS = { sky: 0.09, key: [-3.1, 2.65, 1.95, 1.50, 0xfff0dc], fill: [2.6, 1.6, 2.4, 0.07, 0xffe6d2], rim: [2.4, 3.0, -2.6, 0.95, 0xdfe9ff], hair: [-1.6, 2.4, -1.9, 0.55, 0xffffff] };
  function light(gs, fn, LAMPS, stage) {
    const L = gs.children.filter(o => o.isLight), S = gs.children.map(o => o.visible), was = L.map(l => ({ p: l.position.clone(), i: l.intensity, c: l.color.clone(), g: l.groundColor && l.groundColor.clone(), t: l.target && l.target.position.clone(), a: l.angle, d: l.distance, y: l.decay, n: l.shadow && l.shadow.normalBias, b: l.shadow && l.shadow.bias, r: l.shadow && l.shadow.radius }));
    const spot = L.find(l => l.isSpotLight), sun = L.find(l => l.isDirectionalLight), sky = L.find(l => l.isHemisphereLight), P = L.filter(l => l.isPointLight), put = (l, x, y, z, i, c) => { if (!l) return; l.position.set(x, y, z); l.intensity = i; l.color.set(c).convertSRGBToLinear(); };
    gs.children.forEach(o => { if (!o.isLight) o.visible = o === stage || (spot && o === spot.target); });
    if (sky) { sky.intensity = LAMPS.sky; sky.color.set(0xdfe6f2); sky.groundColor.set(0x4a4038); } put(spot, ...LAMPS.key); if (spot) { spot.target.position.set(...(LAMPS.aim || [0, 1.58, 0])); spot.angle = LAMPS.wide || 0.15; spot.distance = 0; spot.decay = 0; spot.shadow.normalBias = 0.004; spot.shadow.bias = -0.0006; spot.shadow.radius = 6; }
    put(sun, ...LAMPS.rim); put(P[0], ...LAMPS.fill); put(P[1], ...LAMPS.hair); for (const p of P) { p.distance = 0; p.decay = 0; } gs.updateMatrixWorld(true);
    try { return fn(); } finally { gs.children.forEach((o, i) => { o.visible = S[i]; }); L.forEach((l, i) => { const q = was[i]; l.position.copy(q.p); l.intensity = q.i; l.color.copy(q.c); if (q.g) l.groundColor.copy(q.g); if (q.t) l.target.position.copy(q.t); if (q.a !== undefined) l.angle = q.a; if (q.d !== undefined) l.distance = q.d; if (q.y !== undefined) l.decay = q.y; if (l.shadow) { l.shadow.normalBias = q.n; l.shadow.bias = q.b; l.shadow.radius = q.r; } }); gs.updateMatrixWorld(true); }
  }
  // a picture of what is in a group (it is alone in the garage for it) with a clear background
  function shot(st, cam, w, h, L = LAMPS, look = { con: 1.04, sat: 1.04 }, bright = 0.86) {
    const gs = GARAGE.scene; if (st.parent !== gs) gs.add(st); const G = [GU.uHeadP, GU.uSpotP, GU.uLampK], g0 = G.map(u => u.value.clone()), wet = GU.uWet.value, ex = renderer.toneMappingExposure; for (const u of G) u.value.set(0, 0, 0, 0); GU.uWet.value = 0; renderer.toneMappingExposure = bright;
    // what only throws shadows (SHADE_ONLY) is there while the lamp's shadow is drawn, and not in the picture
    const lamp = gs.children.find(o => o.isSpotLight), sh = lamp && lamp.shadow, was = sh && sh.updateMatrices, seen = SHADE_ONLY.visible; if (sh) sh.updateMatrices = function (...a) { SHADE_ONLY.visible = true; return was.apply(this, a); }; SHADE_ONLY.visible = false;
    try { return light(gs, () => POST.snap(gs, cam, w, h, look), L, st); } finally { if (sh) sh.updateMatrices = was; SHADE_ONLY.visible = seen; G.forEach((u, i) => u.value.copy(g0[i])); GU.uWet.value = wet; renderer.toneMappingExposure = ex; }
  }
  function take(c, o = {}) {
    const gs = GARAGE.scene, w = o.w || W, h = o.h || H, turn = o.turn === undefined ? 0.42 : o.turn, look = o.look === undefined ? 0.82 : o.look, V = (F || (F = new AVATAR.Figure(stage))).v; if (stage.parent !== gs) gs.add(stage); F.show(true).dress(AVATAR.clean(c), o.rough || 0); F.go = undefined; F.move(1 / 60, 0, { on: false, seed: 7 });
    V[13] = -turn * 0.12; V[14] = -turn * look; V[15] = 0.02 + (o.nod || 0); V[20] = o.tilt || 0; V[21] = 0; const k = F.tall || 1, y = 1.612 * k, sn = Math.sin(turn), cs = Math.cos(turn); F.look = [-2.45 * sn / k, (y + 0.06) / k, 2.45 * cs / k]; F.eyes = null; AVATAR.face.live(F, 0.5, 1); V[22] = Math.min(V[22], 0.06); F.at(0, 0, 0, turn);      // (they look into the lens)
    cam.aspect = w / h; cam.position.set(0, y + 0.06, 2.45); cam.lookAt(0, y, 0); cam.updateProjectionMatrix();
    let s = null; try { s = shot(stage, cam, w, h); } finally { F.show(false); }
    const out = mkCanvas(w, h), g = out.getContext('2d'); behind(g, w, h, o.back, o.seed || 1); g.drawImage(s, 0, 0); const v = g.createRadialGradient(w / 2, h * 0.42, h * 0.35, w / 2, h * 0.5, h * 0.78); v.addColorStop(0, 'rgba(0,0,0,0)'); v.addColorStop(1, 'rgba(4,6,12,.42)'); g.fillStyle = v; g.fillRect(0, 0, w, h); return out;
  }
  // ---- the pictures there are, by who they show and what they look like
  // The people of the story never change, so theirs come with the page, side by side (src/data/shot_faces.webp); shot_faces.txt says who they are, and what they looked like then: somebody who has been changed since is photographed here
  const PICS = new Map(), WANT = [], char = who => who === 'You' ? AVATAR.me : SAGA.CAST[who] && SAGA.CAST[who].me, keyOf = who => who + ' ' + hashStr(JSON.stringify([char(who), SAGA.CAST[who] && SAGA.CAST[who].pose])).toString(36).slice(2, 12); let strip = null; SHOTS.get('faces', im => { strip = im; });
  const keep = (who, src) => { for (const q of [...PICS.keys()]) if (q.startsWith(who + ' ')) PICS.delete(q); PICS.set(keyOf(who), src); return src; };
  function have(who) { const k = keyOf(who), i = SHOT_FACES.indexOf(k); if (PICS.has(k)) return PICS.get(k); if (i < 0 || !strip) return null; const o = mkCanvas(W, H); o.getContext('2d').drawImage(strip, i * W, 0, W, H, 0, 0, W, H); return keep(who, o.toDataURL('image/jpeg', 0.92)); }
  const photo = who => take(char(who), Object.assign({ seed: who }, SAGA.CAST[who] && SAGA.CAST[who].pose)), shoot = who => keep(who, photo(who).toDataURL('image/jpeg', 0.9));
  // on a test page: all of them anew -> [shot_faces.webp as a data URL, what goes into shot_faces.txt]
  function row(q = 0.86) { const L = Object.keys(SAGA.CAST).filter(k => k !== 'You' && char(k)), o = mkCanvas(W * L.length, H), g = o.getContext('2d'); L.forEach((k, i) => g.drawImage(photo(k), i * W, 0)); return [o.toDataURL('image/webp', q), JSON.stringify(L.map(keyOf))]; }
  const show = who => { for (const e of document.querySelectorAll('svg[data-face="' + who + '"]')) e.outerHTML = SAGA.face(who); };
  function develop() { shut = 0; const who = WANT.shift(); if (!who) return; if (!have(who)) shoot(who); show(who); if (WANT.length) shut = setTimeout(develop, 40); }
  function of(who, now) { if (!POST.on || !char(who)) return null; const s = have(who); if (s) return s; if (now) return shoot(who); if (!WANT.includes(who)) WANT.push(who); if (!shut) shut = setTimeout(develop, 60); return null; }
  return { take, shot, of, row, BACKS, LAMPS, get fig() { return F; } };
})();
