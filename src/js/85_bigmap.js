// =====================================================================================
// Full map: click the little round map (or press Tab; F on the home screen) to open the whole area, north up,
// with street names, the car, traffic, the route and every place to eat. With the car
// on a road to the next town, the whole of that road is on it as well.
// =====================================================================================
const BIGMAP = (() => {
  const el = { box: $('map'), c: $('mapC'), x: $('mapX'), info: $('mapI'), go: $('mapGo'), t: $('mapT') }; let g = el.c.getContext('2d');
  const M = 30; let x0, z1, mw, mh, ASPECT, LAB;   // the frame of the map and the street names on it: those of the town in play (retown)
  const COLORS = { food: '#f76707', cafe: '#0ca678', bar: '#7048e8', shop: '#d6336c', home: '#2563eb' }, KEYS = [['food', 'Restaurants'], ['cafe', 'Coffee and dessert'], ['bar', 'Bars and pubs'], ['shop', 'Clothes stores'], ['home', 'Homes']], FONT = 'px system-ui,-apple-system,"Segoe UI",Roboto,sans-serif';
  let isOpen = false, W = 0, H = 0, dpr = 1, hover = null, sel = null, SP = [], AW = [], stale = false;   // SP: what can be picked on the map while it is open (the places to eat, or on the Eastside its own places); AW: the ways to the other towns, picked by their signs at the edge and by the station; stale: the town has changed under the open map
  const X = x => (x - x0) / mw * W, Y = z => (z1 - z) / mh * H;
  function frame(road) {        // what is on the map: the town, and with road the whole of the road the car is on too, as far as the edge of the next town
    let x1 = D.bbox[2] + M, z0 = D.bbox[1] - M; x0 = D.bbox[0] - M; z1 = D.bbox[3] + M; const m = road ? LINKS.me : null, far = m && LINKS.out(m.q, m.s) > 20;
    if (far) { const b = m.q.box, a = 70; x0 = Math.min(x0, b[0] - a); x1 = Math.max(x1, b[2] + a); z0 = Math.min(z0, b[1] - a); z1 = Math.max(z1, b[3] + a); }
    mw = x1 - x0; mh = z1 - z0; ASPECT = mw / mh; const I = TOWN_INFO; el.t.textContent = far ? m.q.L.name + ', ' + m.q.L.ends.map(e => I[e[0]].name).join(' to ') : 'Downtown ' + I[TOWN.id].name;
  }
  // one name per street, set at the middle of the longest stretch that is on the map
  function retown() { frame(); hover = sel = null; LAB = labels(TOWN); }
  function labels(town) {
    if (town.labels) return town.labels; const D = town.D, x0 = D.bbox[0] - M, z1 = D.bbox[3] + M, mw = D.bbox[2] + M - x0, mh = z1 - D.bbox[1] + M;
    return town.labels = (() => {
    const inside = p => p[0] > x0 + 6 && p[0] < x0 + mw - 6 && p[1] < z1 - 6 && p[1] > z1 - mh + 6, runs = [], near = (p, q) => Math.hypot(p[0] - q[0], p[1] - q[1]) < 1.5;
    // a street is mapped in many short pieces: those that meet end to end and run on in the same direction are joined, and its name is set along the whole of it, once every few hundred metres
    const byName = {}; for (const r of D.roads) if (r.name) (byName[r.name] || (byName[r.name] = [])).push(pairs(r.pts));
    const dirOf = (a, c) => Math.atan2(c[0] - a[0], c[1] - a[1]), straight = (A, B) => { const d = Math.abs(dirOf(A[A.length - 2], A[A.length - 1]) - dirOf(B[0], B[1])) % 6.2832; return Math.min(d, 6.2832 - d) < 0.7; };
    for (const name in byName) {
      const L = byName[name];
      for (let grown = true; grown;) {
        grown = false;
        join: for (let i = 0; i < L.length; i++) for (let j = 0; j < L.length; j++) {
          if (i === j) continue; let A = L[i], B = L[j];
          if (near(A[A.length - 1], B[B.length - 1])) B = B.slice().reverse(); else if (near(A[0], B[0])) A = A.slice().reverse(); else if (!near(A[A.length - 1], B[0])) continue;
          if (!straight(A, B)) continue;
          L[i] = A.concat(B.slice(1)); L.splice(j, 1); grown = true; break join;
        }
      }
      for (const Q of L) {
        const cum = cumLen(Q), len = cum[cum.length - 1]; let a = -1;
        for (let s = 0; s <= len + 4; s += 4) {
          const ok = s <= len && inside(pointAt(Q, cum, s)); if (ok && a < 0) a = s;
          if (!ok && a >= 0) { const b = s - 4, n = Math.max(1, Math.round((b - a) / 300)), part = (b - a) / n; if (part >= 36) for (let k = 0; k < n; k++) { const m = pointAt(Q, cum, a + (k + 0.5) * part); runs.push({ name, x: m[0], z: m[1], h: m[2], len: part }); } a = -1; }
        }
      }
    }
    runs.sort((p, q) => q.len - p.len); const out = [];
    for (const r of runs) if (!out.some(o => o.name === r.name && Math.hypot(o.x - r.x, o.z - r.z) < 150)) out.push(r);
    return out;
    })();
  }
  retown();
  function fit() {              // as large as the window allows, keeping the map's proportions
    const w = Math.max(240, Math.floor(Math.min(innerWidth - 30, (innerHeight - 140) * ASPECT))), h = Math.round(w / ASPECT); dpr = Math.min(window.devicePixelRatio || 1, 2); W = w; H = h;
    el.c.style.width = w + 'px'; el.c.style.height = h + 'px'; el.c.width = Math.round(w * dpr); el.c.height = Math.round(h * dpr);
  }
  function pinAt(x, y) {
    g.fillStyle = '#ff3d95'; g.strokeStyle = '#fff'; g.lineWidth = 2.4; g.beginPath(); g.moveTo(x, y); g.bezierCurveTo(x - 3, y - 7, x - 9, y - 10, x - 9, y - 17); g.arc(x, y - 17, 9, Math.PI, 0); g.bezierCurveTo(x + 9, y - 10, x + 3, y - 7, x, y); g.closePath(); g.stroke(); g.fill();
    g.fillStyle = '#fff'; g.beginPath(); g.arc(x, y - 17, 3.2, 0, 6.283); g.fill();
  }
  function bubble(pl, up) {     // name tag above a place, kept inside the map
    const text = pl.k === 'away' ? 'To ' + pl.name + (pl.rail ? ' by train' : '') : pl.name, far = pl.k === 'away', x = far ? pl.mx : X(pl.x), y = far ? pl.my : Y(pl.z); if (!(x > -4 && x < W + 4 && y > -4 && y < H + 4)) return;
    g.font = '600 12.5' + FONT; const tw = g.measureText(text).width, bw = tw + 18, bh = 24, bx = clamp(x - bw / 2, 4, W - bw - 4), by = Math.max(4, y - up - bh), r = 7;
    g.fillStyle = 'rgba(14,18,24,.93)'; g.beginPath(); g.moveTo(bx + r, by); g.arcTo(bx + bw, by, bx + bw, by + bh, r); g.arcTo(bx + bw, by + bh, bx, by + bh, r); g.arcTo(bx, by + bh, bx, by, r); g.arcTo(bx, by, bx + bw, by, r); g.closePath(); g.fill();
    g.fillStyle = '#fff'; g.textAlign = 'left'; g.textBaseline = 'middle'; g.fillText(text, bx + 9, by + bh / 2 + 0.5);
  }
  function draw() {
    if (stale && isOpen && g !== hg) fill();
    g.setTransform(dpr, 0, 0, dpr, 0, 0); g.imageSmoothingEnabled = true; g.imageSmoothingQuality = 'high'; const k = W / mw, box = [0, 0, W, H]; g.fillStyle = '#dde2d3'; g.fillRect(0, 0, W, H);
    { const m = MAPIMG; g.drawImage(m.c, X(m.x0), Y(m.z1), m.c.width / m.s * k, m.c.height / m.s * k); } ROADMAP.land(g, X, Y, k);
    // street names, written along the streets
    const names = '600 ' + clamp(W / 92, 9.5, 13.5).toFixed(1) + FONT; g.font = names; g.textAlign = 'center'; g.textBaseline = 'middle'; g.lineJoin = g.lineCap = 'round';
    for (const l of LAB.concat(ROADMAP.names())) { if (g.measureText(l.name).width > l.len * k - 8) continue; let a = (l.h - 90) * D2R; if (Math.cos(a) < 0) a += Math.PI; g.save(); g.translate(X(l.x), Y(l.z)); g.rotate(a); g.strokeStyle = 'rgba(255,255,255,.92)'; g.lineWidth = 3.2; g.strokeText(l.name, 0, 0); g.fillStyle = '#46505c'; g.fillText(l.name, 0, 0); g.restore(); }
    const st = ROADMAP.stationOf(TOWN.id), sx = st ? X(st.x) : 0, sy = st ? Y(st.z) : 0, signs = ROADMAP.signs(g, X, Y, FONT, k, box, [[X(P.x), Y(P.z), 14]].concat(st ? [[sx, sy, 10]] : []));
    if (st && sx > 0 && sx < W && sy > 0 && sy < H) {     // the station: its sign on the platform, its name above or below, wherever it hides less of the other names
      const N = [], own = '700 ' + clamp(W / 96, 9.5, 12.5).toFixed(1) + FONT; g.font = own; const tw = g.measureText(st.name).width, px = clamp(sx, tw / 2 + 6, W - tw / 2 - 6); g.font = names; for (const q of signs) for (let t = -q.w / 2; t <= q.w / 2; t += 3) N.push([q.tx + t, q.ty]);
      for (const l of LAB) { const x = X(l.x), y = Y(l.z), w = g.measureText(l.name).width, a = (l.h - 90) * D2R; if (Math.abs(x - px) > (tw + w) / 2 || Math.abs(y - sy) > w / 2 + 40 || w > l.len * k - 8) continue; for (let t = -w / 2; t <= w / 2; t += 6) N.push([x + Math.cos(a) * t, y + Math.sin(a) * t]); }
      const hid = q => N.filter(p => Math.abs(p[0] - px) < tw / 2 + 4 && Math.abs(p[1] - q) < 12).length, py = hid(sy + 20) < hid(sy - 19) ? sy + 20 : sy - 19; g.font = own;
      if (!(NAV.spot() || {}).train) { g.strokeStyle = 'rgba(255,255,255,.95)'; g.lineWidth = 3.4; g.strokeText(st.name, px, py); g.fillStyle = '#0d5f98'; g.fillText(st.name, px, py); } ROADMAP.station(g, sx, sy, 8.5);      // (where the arrows lead there, the pin says its name)
    }
    if (g !== hg) for (const p of AW) { const s = p.rail ? st && { x: sx, y: sy } : signs.find(s => s.to === p.town && !s.no); p.mx = s ? s.x : -99; p.my = s ? s.y : -99; }
    // the route, traffic, places to eat, the destination and the car
    if (NAV.trace(g, X, Y)) { g.strokeStyle = '#fff'; g.lineWidth = 7.5; g.stroke(); g.strokeStyle = '#1aa7f5'; g.lineWidth = 4.5; g.stroke(); }
    const bb = D.bbox, shown = c => c.x > bb[0] - 50 && c.x < bb[2] + 50 && c.z > bb[1] - 50 && c.z < bb[3] + 50 || LINKS.on(LINKS.here, c.x, c.z);      // (not those that are only on their way, out past the streets there are on the map)
    for (const c of TRAF.cars) { if (!shown(c)) continue; g.fillStyle = c.ch ? '#ff3b2f' : '#3d4753'; g.beginPath(); g.arc(X(c.x), Y(c.z), c.ch ? 4.2 : 2.6, 0, 6.283); g.fill(); }   // (red: after you, in a pursuit)
    CITY.map(g, X, Y, FONT); FOOT.map(g, X, Y); const dest = NAV.dest(), to = NAV.spot();
    for (const pl of NAV.places) { if (pl === dest || pl.square || CITY.on()) continue; const big = pl === hover || pl === sel; g.beginPath(); g.arc(X(pl.x), Y(pl.z), big ? 6.5 : pl.inside ? 2.4 : 4.3, 0, 6.283); g.fillStyle = COLORS[pl.k]; g.fill(); g.lineWidth = big ? 2.4 : pl.inside ? 0.8 : 1.5; g.strokeStyle = '#fff'; g.stroke(); }
    { const q = NAV.square, on = q && q.town === TOWN.id; if (g !== hg) mall = null; if (on) { const x = X(q.x), y = Y(q.z); g.font = '700 ' + clamp(W / 78, 12, 17).toFixed(1) + FONT; g.textAlign = 'center'; g.textBaseline = 'middle'; const w = g.measureText(q.name).width; g.fillStyle = q === hover || q === sel ? '#fff' : 'rgba(255,255,255,.86)'; g.beginPath(); g.rect(x - w / 2 - 7, y - 12, w + 14, 24); g.fill(); g.fillStyle = '#8c2f1f'; g.fillText(q.name, x, y + 0.5); if (g !== hg) mall = { q, x, y, w: w / 2 + 7 }; } }      // (the mall has its name on its house: a click on it, or anywhere on the house where no store is, leads there)
    if (to) pinAt(X(to.x), Y(to.z));
    const cx = X(P.x), cy = Y(P.z), pulse = 0.5 + 0.5 * Math.sin(performance.now() / 320);
    g.beginPath(); g.arc(cx, cy, 13 + pulse * 6, 0, 6.283); g.fillStyle = 'rgba(255,61,149,' + (0.24 - pulse * 0.12).toFixed(3) + ')'; g.fill();
    g.save(); g.translate(cx, cy); g.rotate(P.h); g.fillStyle = '#ff3d95'; g.strokeStyle = '#fff'; g.lineWidth = 2.6; g.beginPath(); g.moveTo(0, -11.5); g.lineTo(7.8, 8.5); g.lineTo(0, 4.2); g.lineTo(-7.8, 8.5); g.closePath(); g.stroke(); g.fill(); g.restore();
    // north mark and scale
    g.fillStyle = 'rgba(14,18,24,.82)'; g.beginPath(); g.arc(W - 24, 26, 15, 0, 6.283); g.fill(); g.fillStyle = '#fff'; g.font = '700 11' + FONT; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('N', W - 24, 31); g.beginPath(); g.moveTo(W - 24, 13.5); g.lineTo(W - 19.5, 21.5); g.lineTo(W - 28.5, 21.5); g.closePath(); g.fill();
    const bar = 152.4 / mw * W, bx = 14, by = H - 15; g.strokeStyle = 'rgba(255,255,255,.95)'; g.lineWidth = 5; g.beginPath(); g.moveTo(bx, by); g.lineTo(bx + bar, by); g.stroke(); g.strokeStyle = '#2a323c'; g.lineWidth = 2; g.beginPath(); g.moveTo(bx, by - 4); g.lineTo(bx, by); g.lineTo(bx + bar, by); g.lineTo(bx + bar, by - 4); g.stroke();
    g.font = '600 11' + FONT; g.textAlign = 'left'; g.textBaseline = 'alphabetic'; g.strokeStyle = 'rgba(255,255,255,.92)'; g.lineWidth = 3; g.strokeText('500 ft', bx + bar + 7, by + 3.5); g.fillStyle = '#2a323c'; g.fillText('500 ft', bx + bar + 7, by + 3.5);
    // name tags: the place under the pointer, the one picked on the map, or else the destination
    if (hover && hover !== sel) bubble(hover, hover === dest ? 30 : 11);
    if (sel) bubble(sel, sel === dest ? 30 : 11); else if (to && hover !== dest) bubble(to.name ? to : { name: dest.name, x: to.x, z: to.z }, 30);
  }
  function info() {             // the line under the map: a key to the dots, or the place just picked
    el.info.textContent = ''; const d = NAV.dest();
    const key = (colr, text) => { const s = document.createElement('span'), i = document.createElement('i'); s.className = 'key'; i.style.background = colr; s.appendChild(i); s.appendChild(document.createTextNode(text)); el.info.appendChild(s); };
    if (sel) {
      const b = document.createElement('b'); b.textContent = sel.name; el.info.appendChild(b);
      el.info.appendChild(document.createTextNode('  ·  ' + sel.sub + '  ·  ' + (sel.far === null ? sel.k === 'away' ? 'closed' : 'about ' + NAV.feet(sel.air) + ' away' : NAV.feet(sel.far) + (sel.rail ? ' to the station' : ' drive from your car'))));      // (on foot it is about how far, as the crow flies: 76_nav.js, measure)
      el.go.hidden = false; el.go.textContent = AFOOT ? 'Walk here' : 'Drive here';
    } else { for (const [c, t] of CITY.on() ? CITY.mapKeys() : KEYS.filter(q => (q[0] !== 'home' || DWELL.on) && (q[0] !== 'shop' || NAV.places.some(p => p.k === 'shop'))).map(([k, t]) => [COLORS[k], t])) key(c, t); if (d) key('#ff3d95', 'Where you’re headed'); el.go.hidden = true; }
  }
  function open() {
    if (isOpen || NAV.isOpen()) return; isOpen = true; for (const k in keys) keys[k] = false; keys.hand = true;
    fill(); el.box.classList.remove('hide'); draw();
  }
  function fill() { stale = false; hover = sel = null; NAV.measure(); SP = CITY.on() ? CITY.spots() : NAV.places; AW = NAV.away(); frame(true); fit(); info(); }
  function close() { if (!isOpen) return; isOpen = false; keys.hand = MODE !== 'drive'; el.box.classList.add('hide'); const a = document.activeElement; if (a && a.blur) a.blur(); }
  let mall = null; const at = e => { const r = el.c.getBoundingClientRect(), px = e.clientX - r.left, py = e.clientY - r.top; let best = null, bd = 15; if (mall && SP === NAV.places && Math.abs(px - mall.x) < mall.w && Math.abs(py - mall.y) < 12) return mall.q; for (const pl of SP) { const d = Math.hypot(X(pl.x) - px, Y(pl.z) - py); if (pl.square) continue; if (d < (pl.inside ? Math.min(bd, 6) : bd)) { bd = d; best = pl; } } for (const pl of AW) { const d = Math.hypot(pl.mx - px, pl.my - py); if (d < bd) { bd = d; best = pl; } } if (!best && mall && SP === NAV.places) { const x = px / W * mw + x0, z = z1 - py / H * mh; if (inPoly(...MALL.toHall(x, z), MALL.BODY)) return mall.q; } return best; };
  el.c.addEventListener('pointermove', e => { hover = at(e); el.c.style.cursor = hover ? 'pointer' : 'default'; });
  el.c.addEventListener('pointerleave', () => { hover = null; });
  el.c.addEventListener('click', e => { sel = at(e); info(); draw(); });
  el.go.addEventListener('click', () => { const p = sel; close(); audioKick(); if (p) { if (MODE !== 'drive') HOME.set('drive'); if (innerWidth < 1000) toggleHelp(false); NAV.go(p); } });
  TOWN_HOOKS.push((town, was, over) => { if (!over) close(); retown(); stale = isOpen; });      // (over: the car has gone on into the next town by road. An open map stays open, with that one on it)
  el.x.addEventListener('click', close);
  el.box.addEventListener('click', e => { if (e.target === el.box) close(); });
  addEventListener('resize', () => { if (isOpen) { fit(); draw(); } });
  $('mini').addEventListener('click', () => { if (MODE === 'race') return; audioKick(); open(); });   // on the circuit the little map is the whole map
  // ---- the half map (M): the same map, drawn into a panel over the right half of the screen, close in round the car and following it, north up, while the
  // car is driven as usual behind it. It is the full map's own drawing, pointed at a smaller piece of the town.
  const hel = { box: $('half'), c: $('halfC'), t: $('halfT') }, hg = hel.c.getContext('2d'), SPAN = 430; let halfOn = false, hw = 1, hh = 1, hdpr = 1;
  function halfFit() { const r = hel.c.getBoundingClientRect(); hdpr = Math.min(window.devicePixelRatio || 1, 2); hw = Math.max(1, Math.round(r.width)); hh = Math.max(1, Math.round(r.height)); hel.c.width = Math.round(hw * hdpr); hel.c.height = Math.round(hh * hdpr); }
  function halfDraw() {
    if (!halfOn || MODE !== 'drive') return;
    const keep = [g, W, H, dpr, x0, z1, mw, mh, hover, sel], vw = SPAN, vh = SPAN * hh / hw, bx0 = x0, bx1 = x0 + mw, bz1 = z1, bz0 = z1 - mh;
    let cx = vw >= mw ? (bx0 + bx1) / 2 : clamp(P.x, bx0 + vw / 2, bx1 - vw / 2), cz = vh >= mh ? (bz0 + bz1) / 2 : clamp(P.z, bz0 + vh / 2, bz1 - vh / 2);   // (the car in the middle, unless that would show past the edge of the map
    const u = leaving(); cx = lerp(cx, P.x, u); cz = lerp(cz, P.z, u); name(u);                                                                              // where no road goes on)
    g = hg; W = hw; H = hh; dpr = hdpr; x0 = cx - vw / 2; z1 = cz + vh / 2; mw = vw; mh = vh; hover = sel = null;
    try {
      draw();
      const tg = (MISSION.on() && MISSION.peek()) || (HUNT.on() && HUNT.state().onMap && HUNT.peek()) || null;   // the car a mission or a Manhunt is about (when the little map would show it)
      if (tg) { const x = clamp(X(tg.x), 12, W - 12), y = clamp(Y(tg.z), 12, H - 12); g.fillStyle = 'rgba(255,214,61,.35)'; g.beginPath(); g.arc(x, y, 15, 0, 6.283); g.fill(); g.fillStyle = '#ffd23d'; g.strokeStyle = '#15181d'; g.lineWidth = 3; g.beginPath(); g.arc(x, y, 8, 0, 6.283); g.fill(); g.stroke(); }
    } finally { [g, W, H, dpr, x0, z1, mw, mh, hover, sel] = keep; }
  }
  // how far the car has got from the town out onto a road, for the half map: 0 in town, 1 out there
  function leaving() {
    const m = LINKS.me; if (m) return smooth01(-70, 110, LINKS.out(m.q, m.s)); let u = 0;
    for (const q of LINKS.here) { const s = Math.sin(q.gh * D2R), c = Math.cos(q.gh * D2R), x = P.x - q.gx, z = P.z - q.gz; u = Math.max(u, smooth01(-70, 110, x * s + z * c) * (1 - smooth01(15, 60, Math.abs(x * c - z * s)))); } return u;
  }
  let named = ''; function name(u) { const m = LINKS.me, t = m && u > 0.9 ? m.q.L.name : TOWN_INFO[TOWN.id].name; if (t !== named) hel.t.textContent = named = t; }      // (over the half map: the town, or the road the car is on)
  function half(on) {
    on = on === undefined ? !halfOn : !!on; if (on && MODE !== 'drive') return; if (on === halfOn) return; halfOn = on;
    document.body.classList.toggle('half', on); hel.box.classList.toggle('hide', !on);
    if (on) { halfFit(); halfDraw(); } else halfView();
  }
  function halfView() {
    if (camera.view && camera.view.enabled) camera.clearViewOffset();   // (the road view stays as it is: the map simply covers the right half of it)
  }
  addEventListener('resize', () => { if (halfOn) { halfFit(); halfDraw(); } });
  return { half, halfDraw, halfView, halfOn: () => halfOn, open, close, draw, isOpen: () => isOpen, select: n => { sel = NAV.places.find(p => p.name === n) || null; info(); draw(); return !!sel; }, labels: () => LAB.map(l => l.name), labelsOf: labels };
})();
