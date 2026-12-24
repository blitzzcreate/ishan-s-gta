// =====================================================================================
// The Character screen of the garage: everything about the player's character (49_avatar.js) can be changed here, with the figure itself on the turntable.
// The panel is made from the lists of AVATAR (tabs, fields, items, ready-made looks), so whatever is added there shows up here by itself. The pictures on its tiles are taken of the
// player's own figure, one at a time and only when there is a moment, and again when the character has changed enough for them to be wrong.
//   CLOSET.on()                 whether this side of the garage is open; CLOSET.show(yes): over to the character, or back to the cars
//   CLOSET.enter(), exit(), layout(), update(dt, t), clear()       called by the garage (86_garage.js). clear: nobody stands where the car wants to go
//   CLOSET.key(e)               a key was pressed while it is open -> whether it was one of its own
// What this screen makes of the lists beyond what 49_avatar.js says: a field's `see` can also be 'eyes', 'mouth' or 'side' (the face from the side); a field or an item with hide: true is not offered; an item's
// `odds` (0 to 1) says how likely chance is to pick it, one with shop: true has to be bought in a store first (WARES, 87_wares.js); a ready-made look with kind: 'face' is a face to start from and not an outfit.
// =====================================================================================
const CLOSET = (() => {
  const { FIELDS, BY, ITEMS, LOOKS } = AVATAR, gs = GARAGE.scene, cam = GARAGE.camera, ROOM = GARAGE.room, box = $('garage'), root = $('gCloset'), cv = renderer.domElement;
  const TABS = [['start', 'Start']].concat(AVATAR.TABS), calm = !!(window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches), offered = K => Object.values(ITEMS[K] || {}).filter(it => !it.hide), used = (f, c) => !f.when || !!f.when(c);
  const mk = (tag, cls, txt) => { const e = document.createElement(tag); if (cls) e.className = cls; if (txt !== undefined) e.textContent = txt; if (tag === 'button') e.type = 'button'; return e; }, set = (e, o) => { for (const q in o) e.setAttribute(q, o[q]); return e; };
  const hex = v => '#' + v.toString(16).padStart(6, '0'), wrap = a => a - Math.round(a / 6.2831853) * 6.2831853, ease = u => u * u * (3 - 2 * u), same = (a, b) => JSON.stringify(a) === JSON.stringify(b), low = s => /^[A-Z]([A-Z]|-|\d)/.test(s) ? s : s.charAt(0).toLowerCase() + s.slice(1), cap = s => s.charAt(0).toUpperCase() + s.slice(1);
  const hsl2int = (h, s, l) => { s /= 100; l /= 100; const a = s * Math.min(l, 1 - l), f = n => { const k = (n + h / 30) % 12; return Math.round(255 * (l - a * Math.max(-1, Math.min(k - 3, 9 - k, 1)))); }; return f(0) << 16 | f(8) << 8 | f(4); };
  const hue = (f, v) => { const s = f && (f.swatches || []).find(q => q[1] === v); return s ? s[0].toLowerCase().replace(/^sky$/, 'sky blue') : GARAGE.colorWord(v); };      // (what a color is called: as on its swatch, or by what it looks like)
  const int2hsl = c => { const r = (c >> 16 & 255) / 255, g = (c >> 8 & 255) / 255, b = (c & 255) / 255, mx = Math.max(r, g, b), mn = Math.min(r, g, b), l = (mx + mn) / 2, d = mx - mn; let h = 0, s = 0; if (d > 1e-6) { s = d / (1 - Math.abs(2 * l - 1)); h = 60 * (mx === r ? ((g - b) / d + 6) % 6 : mx === g ? (b - r) / d + 2 : (r - g) / d + 4); } return [Math.round(h), Math.round(s * 100), Math.round(l * 100)]; };

  // ----------------------------------------------------------------------------- drawn signs, one for each tab and each button
  const IC = {
    start: 'M12 3.4l2.5 5.3 5.7.8-4.1 4.1 1 5.8L12 16.6l-5.1 2.8 1-5.8-4.1-4.1 5.7-.8z', body: 'M12 2.8a2.3 2.3 0 1 1 0 4.6 2.3 2.3 0 0 1 0-4.6z|M8.9 21v-6.4l-1.7-1.4v-2a2.2 2.2 0 0 1 2.2-2.2h5.2a2.2 2.2 0 0 1 2.2 2.2v2l-1.7 1.4V21|M12 15.6V21',
    face: 'M12 3.2c4.5 0 7 3.2 7 7.7 0 5.3-3.2 9.9-7 9.9s-7-4.6-7-9.9c0-4.5 2.5-7.7 7-7.7z|M9.2 10.4v.7|M14.8 10.4v.7|M9.3 15.6c1.6 1.3 3.8 1.3 5.4 0', hair: 'M4.9 13.3C3.9 7.3 7 3.2 12 3.2s8.1 4.1 7.1 10.1|M4.9 13.3c2.9-.8 4.9-2.7 5.7-5.5 1.5 2.9 4.7 4.9 8.5 5.5|M6.3 13.2c.3 4.6 2.6 7.6 5.7 7.6s5.4-3 5.7-7.6',
    head: 'M4.2 13.8c0-5 2.9-8 7.3-8s7.3 3 7.3 8|M4.2 13.8H19c1.2 0 2 .7 2 1.7 0 .5-.3.8-.8.8-3.4.1-7.2-.9-11-.9H4.2z|M11.5 5.8V4.7', top: 'M8.7 3.8L3.2 6.7l1.9 4.2 2.3-1v10.3h9.2V9.9l2.3 1 1.9-4.2-5.5-2.9c-.6 1.6-1.9 2.5-3.3 2.5S9.3 5.4 8.7 3.8z',
    legs: 'M7 3.5h10l1.3 17h-4.4L12 9.7l-1.9 10.8H5.7z|M6.8 6.6h10.4', shoes: 'M3.2 7.8v9.4h17.6v-2.1c0-1.6-1.2-2.5-2.8-2.8-2.8-.5-4.7-2-6-4.3L9.7 8.9c-2.2 1-4.7.5-6.5-1.1z|M3.2 14.5h9.3|M12.7 10.3l-1.7 1.2|M14.7 11.9l-1.4 1.3',
    extra: 'M12 7.2a4.8 4.8 0 1 1 0 9.6 4.8 4.8 0 0 1 0-9.6z|M9.3 7.9l.7-4.4h4l.7 4.4|M9.3 16.1l.7 4.4h4l.7-4.4|M12 9.9V12l1.5 1', manner: 'M13.3 2.9a1.9 1.9 0 1 1 0 3.8 1.9 1.9 0 0 1 0-3.8z|M12.5 8.7l-1.3 5.2 2.9 2.5.9 4.9|M11.2 13.9l-1.2 3.5-3.2 3.7|M12.5 8.7L8.9 10.3l-1.2 3.1|M12.5 8.7l2.1 3.3 3 1.2',
    undo: 'M8.8 5.5L4.3 10l4.5 4.5|M4.3 10h9.9a5.2 5.2 0 0 1 0 10.4h-3.4', redo: 'M15.2 5.5l4.5 4.5-4.5 4.5|M19.7 10H9.8a5.2 5.2 0 0 0 0 10.4h3.4', dice: 'M6.7 3.7h10.6a3 3 0 0 1 3 3v10.6a3 3 0 0 1-3 3H6.7a3 3 0 0 1-3-3V6.7a3 3 0 0 1 3-3z|M8.3 8.3h.01|M15.7 8.3h.01|M12 12h.01|M8.3 15.7h.01|M15.7 15.7h.01',
    reset: 'M5.6 8.6a7.6 7.6 0 1 1-1.2 4.4|M5 3.8v5h5', none: 'M12 3.8a8.2 8.2 0 1 1 0 16.4 8.2 8.2 0 0 1 0-16.4z|M6.3 17.7L17.7 6.3', plus: 'M12 5v14|M5 12h14', x: 'M6 6l12 12|M18 6L6 18', save: 'M5.5 3.7h10.7l4.1 4.1v11a1.5 1.5 0 0 1-1.5 1.5H5.2a1.5 1.5 0 0 1-1.5-1.5V5.5a1.8 1.8 0 0 1 1.8-1.8z|M7.7 3.9v5h7.4v-5|M7.2 20.1v-6.3h9.6v6.3', link: 'M9.8 14.2l4.4-4.4|M11 7.2l1.9-1.9a3.9 3.9 0 0 1 5.6 5.6l-1.9 1.9|M13 16.8l-1.9 1.9a3.9 3.9 0 0 1-5.6-5.6l1.9-1.9', dot: 'M12 9.5a2.5 2.5 0 1 1 0 5 2.5 2.5 0 0 1 0-5z'
  };
  const icon = k => '<svg viewBox="0 0 24 24" aria-hidden="true">' + (IC[k] || IC.dot).split('|').map(d => '<path d="' + d + '"/>').join('') + '</svg>';
  const btn = (cls, ic, label, fn) => { const b = mk('button', cls); b.innerHTML = icon(ic); b.title = label; b.setAttribute('aria-label', label); b.addEventListener('click', fn); return b; };

  // ----------------------------------------------------------------------------- the figure, and where the camera stands for each part of it
  // what a field says in `see`: the middle of the picture (m up, for somebody of usual height), how much is seen from top to bottom (m), from how far above (radians), how far the figure is turned (degrees)
  const SEE = { body: [0.93, 2.20, 0.05, 16], face: [1.622, 0.44, 0.00, 14], eyes: [1.640, 0.24, 0.00, 8], mouth: [1.585, 0.25, 0.00, 12], side: [1.618, 0.44, 0.00, 58], hair: [1.635, 0.60, 0.08, 34], chest: [1.27, 1.16, 0.04, 16], back: [1.24, 1.20, 0.06, 208], legs: [0.54, 1.30, 0.04, 24], feet: [0.13, 0.62, 0.36, 42], hands: [0.83, 0.50, 0.05, -56], wrist: [0.88, 0.40, 0.05, 56] };
  const dresser = new THREE.Group(); dresser.scale.x = -1; dresser.position.y = 0.07; gs.add(dresser); let props = null;      // (mirrored like the street, as the cars are; and by itself, so that the mirror can show them alone)
  const FOV = 25, HALF = Math.tan(FOV / 2 * D2R), BESIDE = [-2.72, 1.72, 0.5], aim = { y: 0.93, s: 2.20, up: 0.05, yaw: 0.28 }, now = Object.assign({}, aim), at = { x: BESIDE[0], z: BESIDE[1], h: BESIDE[2] };      // (BESIDE: where they stand while the car has the turntable: x, z, which way they face)
  let F = null, open = false, inside = false, view = 'body', k = 0, off = 0, turned = false, gaze = null, gT = 9, dirty = true, rest = 0, still = 9, tw = null, drag = null, vy = 0, clock = 0, tick = 0, walk = 0; const head = [0, 0], eyes = [0, 1.6, 5];      // (k: how far the camera has come over from the cars; off: how wide the panel is; still: seconds since the figure was last changed)
  const see = f => (f && f.key === 'watch' ? 'wrist' : f && SEE[f.see] ? f.see : 'body'), tall = () => (F && F.tall) || 1;
  function look(v, again) {        // the camera goes to a part of the figure. If it is there already it stays as the player has set it
    if (v === view && !again) return; view = v; const [y, s, up, h] = SEE[v]; aim.y = y * tall(); aim.s = s; aim.up = up; if (v !== 'body' || !turned) { aim.yaw = now.yaw + wrap(h * D2R - now.yaw); turned = false; } vy = 0;
  }
  // Close views go along with what they show: the head, or a hand that is lifted to be looked at. Where that is follows from the pose (the turns of the shader, 49_avatar.js: BEND): an arm bends at the elbow and turns at the
  // shoulder; the trunk turns, leans to the side and forward, and the hips move under it. TIE: how much of the way (the first number), which point at rest, and on which arm it is (1: the right one)
  const HEAD = 1.622, TIE = { face: [1], eyes: [1], mouth: [1], side: [1], hair: [1], chest: [0.5], back: [0.5], hands: [1, [0.204, 0.80, 0.01], 1], wrist: [1, [-0.204, 0.868, 0.005], -1] }, tied = new THREE.Vector3(), lead = { x: 0, y: 0, z: 0 };
  const turnBy = (p, a, b, o, t) => { const c = Math.cos(t), s = Math.sin(t), u = p[a] - o[a], w = p[b] - o[b]; p[a] = u * c + w * s + o[a]; p[b] = w * c - u * s + o[b]; };
  function tieOf(fig, see, out) {  // how far that is from where it would be if they stood straight in the middle of the room (m, as the camera sees it)
    const T = TIE[see]; if (!T) return out.set(0, 0, 0); const v = fig.v, q = T[1] || [0, HEAD, 0.01], p = q.slice(), m = T[2]; if (m) { const j = [m * v[16], 1.395, -0.012], i = m > 0 ? 3 : 7, o = m > 0 ? 8 : 10; turnBy(p, 1, 2, [0, 1.122, -0.008], v[o + 1]); turnBy(p, 0, 2, j, -m * v[m > 0 ? 28 : 29]); turnBy(p, 0, 1, j, -m * v[o]); turnBy(p, 1, 2, j, v[i]); }
    const W = [0, 0.95, 0]; turnBy(p, 0, 2, W, v[13]); turnBy(p, 0, 1, W, v[21]); turnBy(p, 1, 2, W, -v[12]); out.set(p[0], p[1], p[2]).applyMatrix4(fig.root.matrix); return out.set(-out.x, out.y - q[1] * (fig.tall || 1), out.z).multiplyScalar(T[0]);
  }
  // What they do about a change: they look at it, and now and then they do more. Never twice in a row, and nothing while something else is still going on
  let acted = -9, hello = true; const DO = { hat: 'hat', watch: 'watch' }, doing = () => F && F.S && F.S.act && !F.S.act.idle && F.S.act.u < 0.7;
  function gesture(name, wait = 7) { if (!F || !F.act || doing() || clock - acted < wait) return false; acted = clock; F.act(name); return true; }
  function glance(v, f) { gaze = v; gT = 0; if (!F || !F.act || f && DO[f.key] && AVATAR.me[f.key] !== 'none' && gesture(DO[f.key]) || doing()) return; F.act('look', { see: v === 'wrist' ? 'hands' : v }); }
  function rustle(k = 1) {         // cloth, for a fifth of a second
    if (typeof AUD === 'undefined' || !AUD.on || !AUD.nb) return; try { const c = AUD.ctx, t = c.currentTime, s = c.createBufferSource(), f = c.createBiquadFilter(), g = c.createGain(); s.buffer = AUD.nb; f.type = 'bandpass'; f.Q.value = 0.7; f.frequency.setValueAtTime(1500, t); f.frequency.exponentialRampToValueAtTime(4800, t + 0.09); f.frequency.exponentialRampToValueAtTime(2200, t + 0.24); g.gain.setValueAtTime(0.0001, t); g.gain.exponentialRampToValueAtTime(0.055 * k, t + 0.025); g.gain.exponentialRampToValueAtTime(0.0001, t + 0.24); s.connect(f); f.connect(g); g.connect(AUD.master); s.start(t, Math.random() * 1.6, 0.3); } catch (e) { }
  }
  const keepIn = () => { const T = 1.80 * tall(), lo = Math.min(T * 0.52, aim.s * 0.5 - 0.10), hi = Math.max(T * 0.52, T + 0.10 - aim.s * 0.5); aim.y = clamp(aim.y, lo, hi); };
  function zoom(f, ny = 0) { const s = clamp(aim.s * f, 0.20, 2.6); aim.y += ny * (aim.s - s); aim.s = s; keepIn(); }      // (ny: where the pointer is, from -0.5 at the foot of the picture to 0.5: that point stays where it is)
  function twirl(fn) {             // round once, quickly, and in the middle of it into other clothes
    if (tw && tw.fn) { const g = tw.fn; tw.fn = null; g(); } if (calm || !open || k < 0.5) { fn(); return; } tw = { t: 0, fn }; rustle(1.4);
  }
  // Dressing somebody takes longer than a picture may. But from one end of a scale to the other a body changes evenly, or nearly so. So what they look like at its ends and in the middle (POLE) is got ready as soon as the mouse
  // comes near it, and while it is dragged what lies between is mixed from those; once it is let go of they are dressed as they should be. For a color they are dressed for its poles, black and white, on a figure that nobody
  // sees. For a scale that shapes the body everything there is of them (skin, hair, clothes) goes along with the points of the body closest to it. What is only painted on (freckles) is dressed for as often as there is time
  let ahead = null, owed = false, hover = 0; const POLE = [], MIXED = {};      // ahead: the field that has been got ready, or is being; owed: the figure is mixed just now
  const sober = f => f && (f.kind === 'slide' || f.kind === 'color' && f.key !== 'skin' && f.tab !== 'face');
  function near(f, wait = 0) { if (!sober(f) || ahead && ahead.f === f || live) return; far(); ahead = { f, at: f.kind === 'color' ? [0, 0xffffff] : [f.lo, (f.lo + f.hi) / 2, f.hi], bent: f.kind === 'slide', rest: '', rev: -1, seg: null, no: false }; hover = wait; }      // (wait: the mouse may only be passing by)
  function far() { if (!ahead) return; lose(); unmixed(); ahead = null; }
  const lose = () => { for (const p of POLE) if (p) { p.has = false; p.of = null; } };
  function foresee(dt) {           // one step of that a picture, no more -> whether there was one to do
    if (!ahead || ahead.no || !open || (hover -= dt) > 0) return false; const a = ahead, f = a.f; if (!live && a.rev !== AVATAR.rev) { a.rev = AVATAR.rev; const r = a.bent ? F.key : JSON.stringify(Object.assign({}, AVATAR.me, { [f.key]: 0, name: '' })); if (r !== a.rest) { a.rest = r; lose(); a.seg = null; } }      // (the poles are good for as long as nothing else about them changes)
    if (a.bent) { const t = performance.now(); let all = false; while (!(all = BIND.of(F.made)) && performance.now() - t < 10); if (!all) return true; } const v = AVATAR.me[f.key], c = i => AVATAR.clean(Object.assign({}, AVATAR.me, { [f.key]: a.at[i] }));
    for (const i of f.kind === 'color' ? [0, 1] : v < a.at[1] ? [0, 1, 2] : [2, 1, 0]) {
      const p = POLE[i] || (POLE[i] = { fig: null, has: false }); if (p.has) continue; if (a.bent) { p.shape = AVATAR.shape(c(i)); p.of = BIND.bend(F.made, p.shape.P); } else { (p.fig || (p.fig = new AVATAR.Figure(null))).dress(c(i)); p.shape = p.fig.made.kit.S; p.of = q => { const g = p.fig.mesh[q].geometry, o = { n: g.index ? g.index.count : 0 }; for (const n of ['position', 'normal', 'aC']) if (g.attributes[n]) o[n] = g.attributes[n].array; return o; }; } p.has = true; return true;
    } return false;
  }
  function unmixed() { if (F && F.made) for (const q in MIXED) if (F.mesh[q].geometry === MIXED[q].geo) F.mesh[q].geometry = F.made.geo[q]; for (const q in MIXED) { MIXED[q].geo.dispose(); delete MIXED[q]; } if (ahead) ahead.seg = null; }
  function between(f) {            // -> whether they could be mixed
    const a = ahead; if (!a || a.f !== f || a.no) return false; const v = AVATAR.me[f.key], hue = f.kind === 'color', i = hue || v <= a.at[1] ? 0 : 1, X = POLE[i], Y = POLE[i + 1]; if (!X || !Y || !X.has || !Y.has || hue && v < 0) return false; const N = hue ? ['aC'] : ['position', 'normal'];
    if (a.seg !== i) {             // what differs between the two: only that is mixed, in a copy
      unmixed(); a.seg = i; let some = false; for (const q in F.made.geo) {
        const g = F.made.geo[q]; if (!g.index || !g.index.count || !g.attributes[N[0]]) continue; const A = X.of(q), B = Y.of(q); if (A.n !== g.index.count || B.n !== A.n || N.some(n => A[n].length !== g.attributes[n].array.length || B[n].length !== A[n].length)) { unmixed(); a.no = true; return false; }
        let lo = Infinity, hi = -1; for (const n of N) { const z = g.attributes[n].itemSize, C1 = A[n], C2 = B[n], C0 = g.attributes[n].array; for (let j = 0; j < C1.length; j++) if (Math.abs(C1[j] - C2[j]) > 2e-6 || !hue && Math.abs(C1[j] - C0[j]) > 2e-6) { const u = (j / z) | 0; if (u < lo) lo = u; if (u > hi) hi = u; } } if (hi < 0) continue;
        const o = new THREE.BufferGeometry(); for (const n in g.attributes) { const s = g.attributes[n], w = N.includes(n); o.setAttribute(n, new THREE.BufferAttribute(w ? s.array.slice() : s.array, s.itemSize, s.normalized)); if (w) o.attributes[n].setUsage(THREE.DynamicDrawUsage); } o.setIndex(new THREE.BufferAttribute(g.index.array, 1)); MIXED[q] = { geo: o, A, B, lo, hi }; F.mesh[q].geometry = o; some = true;
      } if (!some && (hue || X.shape.tall === Y.shape.tall)) { a.no = true; return false; }
    }
    const c = hue ? C(v) : null, u = hue ? 0 : clamp((v - a.at[i]) / (a.at[i + 1] - a.at[i]), 0, 1);
    for (const q in MIXED) { const m = MIXED[q]; for (const n of N) { const s = m.geo.attributes[n], z = s.itemSize, O = s.array, A = m.A[n], B = m.B[n], e = (m.hi + 1) * z; if (hue) for (let j = m.lo * z; j < e; j += z) { O[j] = A[j] + (B[j] - A[j]) * c.r; O[j + 1] = A[j + 1] + (B[j + 1] - A[j + 1]) * c.g; O[j + 2] = A[j + 2] + (B[j + 2] - A[j + 2]) * c.b; } else for (let j = m.lo * z; j < e; j++) O[j] = A[j] + (B[j] - A[j]) * u; s.updateRange.offset = m.lo * z; s.updateRange.count = e - m.lo * z; s.needsUpdate = true; } }
    if (!hue) { const h = tall(), S = X.shape, T = Y.shape, [e, e0, e1] = [F.made.kit.S.P, S.P, T.P].map(P => HUMAN.eye(1, P)), at0 = F.made.kit.face; ['x', 'y', 'z'].forEach((n, j) => { F.U.uE.value[n] = at0[j] + lerp(e0[n], e1[n], u) - e[n]; }); S.knuckles.forEach((p, j) => F.U.uF.value[j].fromArray(p.map((x, z) => lerp(x, T.knuckles[j][z], u)))); F.v[16] = lerp(S.joint, T.joint, u); F.tall = lerp(S.tall, T.tall, u); if (F.tall !== h) aim.y *= F.tall / h; } return true;
  }
  // Which points of the body everything they wear is closest to: three for each corner, by how close. The space round the body is cut into cells a bit over a centimeter wide, and from the body outward each cell takes over
  // from its neighbor which point is near
  const BIND = (() => {
    const has = new WeakMap(); let grid = null;
    function cells(P, H, only) {   // only: [from, to], a part of the room
      const lo = only ? only[0] : [9, 9, 9], hi = only ? only[1] : [-9, -9, -9], n = P.length / 3; if (!only) { for (let i = 0; i < P.length; i++) { const k = i % 3; if (P[i] < lo[k]) lo[k] = P[i]; if (P[i] > hi[k]) hi[k] = P[i]; } for (let k = 0; k < 3; k++) { lo[k] -= 0.12; hi[k] += 0.12; } }
      const D = lo.map((v, k) => Math.ceil((hi[k] - v) / H) + 1), sx = 1, sy = D[0], sz = D[0] * D[1], id = new Uint16Array(sz * D[2]).fill(65535), Q = new Int32Array(id.length); let a = 0, b = 0;
      for (let i = 0; i < n; i++) { if (only && (P[i * 3] < lo[0] || P[i * 3] > hi[0] || P[i * 3 + 1] < lo[1] || P[i * 3 + 1] > hi[1] || P[i * 3 + 2] < lo[2] || P[i * 3 + 2] > hi[2])) continue; const c = Math.floor((P[i * 3] - lo[0]) / H) + Math.floor((P[i * 3 + 1] - lo[1]) / H) * sy + Math.floor((P[i * 3 + 2] - lo[2]) / H) * sz; if (id[c] === 65535) { id[c] = i; Q[b++] = c; } }
      while (a < b) { const c = Q[a++], x = c % sy, y = Math.floor(c / sy) % D[1], z = Math.floor(c / sz), v = id[c]; if (x && id[c - 1] === 65535) { id[c - 1] = v; Q[b++] = c - 1; } if (x < D[0] - 1 && id[c + 1] === 65535) { id[c + 1] = v; Q[b++] = c + 1; } if (y && id[c - sy] === 65535) { id[c - sy] = v; Q[b++] = c - sy; } if (y < D[1] - 1 && id[c + sy] === 65535) { id[c + sy] = v; Q[b++] = c + sy; } if (z && id[c - sz] === 65535) { id[c - sz] = v; Q[b++] = c - sz; } if (z < D[2] - 1 && id[c + sz] === 65535) { id[c + sz] = v; Q[b++] = c + sz; } }
      return { H, lo, hi, D, id, near: [0, sx, -sx, sy, -sy, sz, -sz] };
    }
    const both = P => [cells(P, 0.0125), cells(P, 0.0036, [[-0.115, 1.475, -0.13], [0.115, 1.775, 0.15]])];      // (the second: round the head, where the points lie closer together)
    function close(pos, P, [G0, G1]) {
      const n = pos.length / 3, I = new Uint16Array(n * 3), W = new Float32Array(n * 3), e0 = G1.lo, e1 = G1.hi; for (let i = 0; i < n; i++) {
        const x = pos[i * 3], y = pos[i * 3 + 1], z = pos[i * 3 + 2], { H, lo, D, id, near } = x > e0[0] && x < e1[0] && y > e0[1] && y < e1[1] && z > e0[2] && z < e1[2] ? G1 : G0, top = id.length, c = clamp(Math.floor((x - lo[0]) / H), 1, D[0] - 2) + (clamp(Math.floor((y - lo[1]) / H), 1, D[1] - 2) + clamp(Math.floor((z - lo[2]) / H), 1, D[2] - 2) * D[1]) * D[0]; let a = 0, b = 0, e = 0, da = 9, db = 9, de = 9;
        for (let j = 0; j < 7; j++) { const q = c + near[j]; if (q < 0 || q >= top) continue; const v = id[q], dx = P[v * 3] - x, dy = P[v * 3 + 1] - y, dz = P[v * 3 + 2] - z, d = dx * dx + dy * dy + dz * dz; if (d < da) { de = db; e = b; db = da; b = a; da = d; a = v; } else if (d > da && d < db) { de = db; e = b; db = d; b = v; } else if (d > db && d < de) { de = d; e = v; } }
        const u = 1 / (da + 4e-6), v = db < 9 ? 1 / (db + 4e-6) : 0, w = de < 9 ? 1 / (de + 4e-6) : 0, s = u + v + w; I[i * 3] = a; I[i * 3 + 1] = b; I[i * 3 + 2] = e; W[i * 3] = u / s; W[i * 3 + 1] = v / s; W[i * 3 + 2] = w / s;
      } return { I, W };
    }
    function even(D) {             // each point of the body as those round it
      const { quads: Q, rv } = HUMAN, S = new Float32Array(D.length), n = new Uint16Array(D.length / 3); for (let i = 0; i < Q.length; i += 4) { const a = rv[Q[i]] * 3, b = rv[Q[i + 1]] * 3, c = rv[Q[i + 2]] * 3, d = rv[Q[i + 3]] * 3; for (let k = 0; k < 3; k++) { const s = D[a + k] + D[b + k] + D[c + k] + D[d + k]; S[a + k] += s; S[b + k] += s; S[c + k] += s; S[d + k] += s; } n[a / 3] += 4; n[b / 3] += 4; n[c / 3] += 4; n[d / 3] += 4; } for (let i = 0; i < n.length; i++) if (n[i]) for (let k = 0; k < 3; k++) D[i * 3 + k] = S[i * 3 + k] / n[i];
    }
    function faces(pos, ix) {        // which way it all faces (not smoothed over seams: only what changes in it is used)
      const N = new Float32Array(pos.length); for (let i = 0; i < ix.length; i += 3) { const a = ix[i] * 3, b = ix[i + 1] * 3, c = ix[i + 2] * 3, ux = pos[b] - pos[a], uy = pos[b + 1] - pos[a + 1], uz = pos[b + 2] - pos[a + 2], vx = pos[c] - pos[a], vy = pos[c + 1] - pos[a + 1], vz = pos[c + 2] - pos[a + 2], x = uy * vz - uz * vy, y = uz * vx - ux * vz, z = ux * vy - uy * vx; for (const q of [a, b, c]) { N[q] += x; N[q + 1] += y; N[q + 2] += z; } }
      for (let i = 0; i < N.length; i += 3) { const l = Math.sqrt(N[i] * N[i] + N[i + 1] * N[i + 1] + N[i + 2] * N[i + 2]) || 1; N[i] /= l; N[i + 1] /= l; N[i + 2] /= l; } return N;
    }
    return {
      of(m) {                        // got ready for what somebody wears, a layer at a time -> whether all of it is
        let o = has.get(m); if (!o) { has.set(m, o = { L: {} }); grid = { of: m, G: both(m.kit.S.P) }; return false; } if (!grid || grid.of !== m) grid = { of: m, G: both(m.kit.S.P) }; for (const q in m.geo) { const g = m.geo[q]; if (o.L[q] || !g.index || !g.index.count) continue; const pos = g.attributes.position.array, r = close(pos, m.kit.S.P, grid.G); r.N = faces(pos, g.index.array); o.L[q] = r; return false; } return true;
      },
      bend(m, P1) {                  // where all of it would be if the body were shaped like that
        const P0 = m.kit.S.P, o = has.get(m), D1 = new Float32Array(P0.length), out = {}; for (let i = 0; i < D1.length; i++) D1[i] = P1[i] - P0[i];
        const E = D1.slice(); for (let k = 0; k < 4; k++) even(E);      // (cloth spans over what is small)
        for (const q in o.L) { const { I, W, N } = o.L[q], D = q === 'skin' ? D1 : E, g = m.geo[q], p = g.attributes.position.array, n0 = g.attributes.normal.array, pos = new Float32Array(p.length); for (let i = 0; i < p.length; i += 3) { const a = I[i] * 3, b = I[i + 1] * 3, c = I[i + 2] * 3, u = W[i], v = W[i + 1], w = W[i + 2]; pos[i] = p[i] + D[a] * u + D[b] * v + D[c] * w; pos[i + 1] = p[i + 1] + D[a + 1] * u + D[b + 1] * v + D[c + 1] * w; pos[i + 2] = p[i + 2] + D[a + 2] * u + D[b + 2] * v + D[c + 2] * w; } const M = faces(pos, g.index.array); for (let i = 0; i < M.length; i++) M[i] += n0[i] - N[i]; out[q] = { position: pos, normal: M, n: g.index.count }; } return q => out[q];
      }
    };
  })();
  const pend = new Map(); let pendF = null;      // a scale that is being dragged: what it says is worn once a picture, not once an event
  function flush() { if (!pend.size) return; const o = {}; for (const [q, v] of pend) o[q] = v; pend.clear(); AVATAR.wear(o); if (pendF) { look(see(pendF)); gaze = see(pendF); gT = Math.min(gT, 0.4); } }

  const A = { p: new THREE.Vector3(), l: new THREE.Vector3() }, B = { p: new THREE.Vector3(), l: new THREE.Vector3() }, G0 = Object.assign({}, ROOM.look.grade), G1 = { con: 1.15, sat: 1.12, bloom: 0.08, vig: 0.32, ao: 0.9 };
  function update(dt, t) {
    if (!F || !inside) return; flush(); still += dt; clock = t; const to = open ? 1 : 0; if (k !== to) { k = calm ? to : clamp(k + (open ? 1 : -1) * dt / 0.95, 0, 1); if (!k) GARAGE.layout(); mood(); }
    if (hello && open && k === 1 && Math.hypot(at.x, at.z) < 0.05 && still > 0.5) { hello = false; gesture('wave', 0); }      // (once for each time somebody comes into the garage)
    if (tw) { const a = tw.t; tw.t += dt / 0.62; if (a < 0.5 && tw.t >= 0.5 && tw.fn) { const f = tw.fn; tw.fn = null; f(); } if (tw.t >= 1) { tw = null; if (Math.random() < 0.4) gesture(Math.random() < 0.6 ? 'thumb up' : 'shrug', 12); } }
    if (live && soft && (slid += dt) > 0.45) settle(); let did = false; if (dirty && live && between(live)) { dirty = false; owed = true; still = 0; } else if (dirty && live && (did = foresee(9))) still = 0; else if (dirty && (!live || rest <= 0)) { dirty = owed = false; unmixed(); const h = tall(), a = performance.now(); F.dress(AVATAR.me); if (tall() !== h) aim.y *= tall() / h; still = 0; const ms = performance.now() - a; rest = ms > 9 ? ms * 1.4 / 1000 : 0; } else rest -= dt; if (did || foresee(dt)) wantT = -0.05;      // (rest: where dressing takes long, half of the time stays free for the pictures in between)
    // where they stand: they walk over, and stand there turned the way the player has turned them
    const [x, z, h] = open ? [0, 0, 0] : BESIDE, dx = x - at.x, dz = z - at.z, d = Math.hypot(dx, dz); let v = 0; if (d > 0.015) { v = Math.min(2.2, 0.5 + d * 2.4); const s = Math.min(1, v * dt / d); if (calm) { at.x = x; at.z = z; } else { at.x += dx * s; at.z += dz * s; } }
    if (!drag && vy) { aim.yaw += vy * dt; vy *= Math.exp(-dt * 4); if (Math.abs(vy) < 0.02) vy = 0; } const e = calm ? 1 : 1 - Math.exp(-dt * 6.5); now.y += (aim.y - now.y) * e; now.s *= Math.pow(aim.s / now.s, e); now.up += (aim.up - now.up) * e; now.yaw = drag ? aim.yaw : now.yaw + (aim.yaw - now.yaw) * e;
    const want = d > 0.12 ? Math.atan2(dx, dz) : open ? now.yaw : h; at.h += wrap(want - at.h) * (open && d < 0.02 ? 1 - Math.exp(-dt * 14) : 1 - Math.exp(-dt * 9)); if (open && d < 0.02 && Math.abs(wrap(want - at.h)) < 0.05) at.h = want;
    if (walk > 0) walk -= dt; const stroll = walk > 0 && open && d < 0.06; F.move(dt, t, { on: d > 0.06 || stroll, v: stroll ? 1.35 : Math.max(0.6, v), seed: 7, alone: view === 'body' && !gaze }); const h0 = F.v[14], h1 = F.v[15];
    // they look at whoever is looking at them, and for a moment at what has just been changed
    gT += dt; const face = wrap(at.h + F.v[13]), away = Math.abs(face) > 2.0, on = gaze && gT < 1.5 && !away ? gaze : ''; let hy = d > 0.12 || away || view === 'side' ? 0 : clamp(-face, -1.0, 1.0), hp = 0.02;
    if (on === 'feet') hp = 0.52; else if (on === 'legs') hp = 0.42; else if (on === 'chest') hp = 0.30; else if (on === 'hands' || on === 'wrist') { hp = 0.36; hy = clamp(hy, -0.3, 0.3) + 0.35; } else if (open && d < 0.12) hp = clamp((1.60 - now.y) / Math.max(1.2, now.s / 2 / HALF), -0.10, 0.12); { const a = F.S && F.S.act; if (a && a.u < 0.85 && (!a.idle || view === 'body')) { hy = h0; hp = h1; } }
    const q = 1 - Math.exp(-dt * 6); head[0] += (hy - head[0]) * q; head[1] += (hp - head[1]) * q; F.v[14] = head[0]; F.v[15] = head[1];
    if (open && k > 0.5 && !away && !on && (SEE[view][1] < 0.7 || Math.sin(t * 0.37) > -0.3)) { const x = -cam.position.x - at.x, z = cam.position.z - at.z, s = Math.sin(at.h), c = Math.cos(at.h), y = 1.64 * tall(), D = Math.hypot(x, z), a = Math.atan2(x * c - z * s, x * s + z * c) - head[0] + h0, b = Math.atan2(cam.position.y - 0.07 - y, D) + head[1] - h1; eyes[0] = Math.sin(a) * D; eyes[1] = y + Math.tan(b) * D; eyes[2] = Math.cos(a) * D; F.look = eyes; } else F.look = null;      // (from close by they look into the camera, from farther off their eyes wander now and then. The eyes are turned in move(), which thinks that the head is at h0, h1)
    F.at(at.x, 0, at.z, at.h + (tw ? 6.2831853 * ease(tw.t) : 0));
    { tieOf(F, open && d < 0.3 ? view : '', tied); const q = calm ? 1 : 1 - Math.exp(-dt * 4.5); for (const n of ['x', 'y', 'z']) lead[n] += (tied[n] - lead[n]) * q; }
    if (k > 0) {
      const u = ease(k), W = innerWidth, H = innerHeight, wide = (W - off) / H, s = Math.max(now.s, Math.min(1.02, now.s) / Math.max(0.3, wide)), r = s / 2 / HALF; A.p.copy(GARAGE.eye.pos); A.l.copy(GARAGE.eye.look);
      B.p.set(lead.x, 0.07 + now.y + lead.y + Math.sin(now.up) * r, lead.z + Math.cos(now.up) * r); B.l.set(lead.x, 0.07 + now.y + lead.y, lead.z); if (props) props.place(calm ? 1 : 1 - Math.pow(1 - clamp(k * 1.15 - 0.15, 0, 1), 3), SEE.body[1] / 2 * wide, SEE.body[1] / 2 / HALF); cam.position.lerpVectors(A.p, B.p, u); cam.lookAt(A.l.lerp(B.l, u)); cam.fov = lerp(GARAGE.eye.fov, FOV, u); cam.setViewOffset(W, H, -off / 2 * u, 0, W, H); ROOM.look.focus = [r + 0.32, lerp(0.050, 0.100, smooth01(0.4, 2.2, now.s)) * u, lerp(1, 0.74, u)];      // (the room behind them is out of focus and a little darker, as in a portrait)
      if (props && (POST.Q.level > 2 || (tick ^= 1))) { cam.updateMatrixWorld(); props.show(cam, dresser, H * Math.min(1, renderer.getPixelRatio()) * 0.85); }
    }
    pictures(dt);
  }
  function mood() { const u = ease(k); if (!k) { ROOM.look.focus = null; if (props) props.place(0); } ROOM.mood(u); for (const q in G1) ROOM.look.grade[q] = lerp(G0[q], G1[q], u); shine(F, lerp(0.8, 0.38, u)); }
  function shine(f, e) { if (f) for (const q in f.mats) f.mats[q].envMapIntensity = e; }      // (how much of the room's own light falls on them: it comes from all sides, and too much of it makes a face flat)
  const PART = (y, x) => y > 1.72 ? 'hair' : y > 1.50 ? 'face' : Math.abs(x) > 0.24 && y < 1.0 ? 'extra' : y > 0.94 ? 'top' : y > 0.13 ? 'legs' : 'shoes';      // (what is at a height of the figure, and how far from its middle)
  cv.addEventListener('pointerdown', e => { if (MODE !== 'garage' || !open) return; cv.style.cursor = 'grabbing'; drag = { x: e.clientX, y: e.clientY, h: now.yaw, a: aim.y, px: e.clientX, pt: e.timeStamp, far: 0 }; vy = 0; try { cv.setPointerCapture(e.pointerId); } catch (err) { } const a = document.activeElement; if (a && a !== document.body && a.blur) a.blur(); });
  cv.addEventListener('pointermove', e => {
    if (!drag || MODE !== 'garage') return; drag.far = Math.max(drag.far, Math.hypot(e.clientX - drag.x, e.clientY - drag.y)); if (drag.far < 4) return; aim.yaw = drag.h - (e.clientX - drag.x) * 0.0085; turned = true; if (aim.s < 1.9) { aim.y = drag.a + (e.clientY - drag.y) / innerHeight * aim.s; keepIn(); }
    const s = (e.timeStamp - drag.pt) / 1000; if (s > 0.004) { vy = lerp(vy, -(e.clientX - drag.px) * 0.0085 / s, 0.5); drag.px = e.clientX; drag.pt = e.timeStamp; }
  });
  cv.addEventListener('pointerup', e => {      // (a click on some part of them opens the page for that)
    if (!drag) return; const d = drag; drag = null; cv.style.cursor = 'grab'; if (d.far >= 4) { if (e.timeStamp - d.pt > 80) vy = 0; vy = clamp(vy, -9, 9); return; } vy = 0; if (k < 1) return; const m = now.s / innerHeight, x = (e.clientX - (off + (innerWidth - off) / 2)) * m + lead.x, y = (now.y + lead.y + (innerHeight / 2 - e.clientY) * m) / tall(); if (y > -0.02 && y < 1.92 && Math.abs(x) < 0.42) { const p = PART(y, x); if (TABS.some(q => q[0] === p)) pick(p); }
  });
  cv.addEventListener('pointercancel', () => { drag = null; vy = 0; });
  // on the side of the cars: whether the mouse is on whoever stands there. A click on them leads over here
  const foot0 = new THREE.Vector3(), top0 = new THREE.Vector3(), hit = e => { if (open || !F || k > 0) return false; foot0.set(-at.x, 0.07, at.z).project(cam); top0.set(-at.x, 0.07 + 1.76 * tall(), at.z).project(cam); const X = (foot0.x + 1) / 2 * innerWidth, y0 = (1 - foot0.y) / 2 * innerHeight, y1 = (1 - top0.y) / 2 * innerHeight; return e.clientY > y1 - 6 && e.clientY < y0 + 6 && Math.abs(e.clientX - X) < (y0 - y1) * 0.20; }; let down = null;
  cv.addEventListener('pointermove', e => { if (MODE === 'garage' && !open && !e.buttons) cv.style.cursor = hit(e) ? 'pointer' : ''; }); cv.addEventListener('pointerdown', e => { down = MODE === 'garage' && hit(e) ? [e.clientX, e.clientY] : null; }); cv.addEventListener('pointerup', e => { if (down && Math.hypot(e.clientX - down[0], e.clientY - down[1]) < 5 && MODE === 'garage') show(true); down = null; });
  cv.addEventListener('wheel', e => { if (MODE !== 'garage' || !open) return; e.preventDefault(); zoom(Math.exp(clamp(e.deltaY * (e.deltaMode ? 24 : 1), -240, 240) * 0.0013), 0.5 - e.clientY / innerHeight); }, { passive: false });

  // ----------------------------------------------------------------------------- one change after the other, and back again
  const past = [], next = []; let live = null, soft = false, slid = 0; const LAST = 120;      // live: the field of the scale or the line of text that is being changed just now
  function mark(what, v) { past.push({ c: JSON.stringify(AVATAR.me), what, v }); if (past.length > LAST) past.shift(); next.length = 0; steps(); }
  function put(o, f, what) {       // a change made with one click
    settle(); const c = AVATAR.clean(Object.assign({}, AVATAR.me, o)); if (f) look(see(f)); if (same(c, AVATAR.me)) { if (f) glance(see(f)); return false; } mark(what || (f ? f.name : ''), f ? see(f) : 'body'); AVATAR.wear(o); if (f) { glance(see(f), f); if (f.kind === 'pick' && !PERSON.test(f.tab)) rustle(); } if (f && f.key === 'gait') { walk = 3.6; aim.yaw = now.yaw + wrap(1.0 - now.yaw); turned = true; } else walk = 0; return true;      // (a way of walking is shown by walking, on the spot)
  }
  function slide(f, v) { if (live !== f) { settle(); mark(f.name, see(f)); near(f); live = f; } slid = 0; soft = !held; pend.set(f.key, v); pendF = f; }      // (one step back for all of it. held: by the mouse; what is moved by keys has come to rest when no more of them follow)
  let held = false; addEventListener('pointerdown', () => { held = true; }, true); addEventListener('pointerup', () => { held = false; }, true);
  function settle() { if (!live) return; flush(); live = null; if (owed) dirty = true; if (past.length && past[past.length - 1].c === JSON.stringify(AVATAR.me)) { past.pop(); steps(); } refresh(); }
  function step(from, to, word) { settle(); const s = from.pop(); if (!s) return; to.push({ c: JSON.stringify(AVATAR.me), what: s.what, v: s.v }); AVATAR.wear(JSON.parse(s.c)); look(s.v || 'body'); say(word + (s.what ? ': ' + low(s.what) : '')); steps(); }
  const undo = () => step(past, next, 'Undone'), redo = () => step(next, past, 'Done again');
  function steps() { undoB.disabled = !past.length; redoB.disabled = !next.length; }

  // ----------------------------------------------------------------------------- the pictures on the tiles
  // how each part is framed for one: as in SEE, and how wide a picture is for its height
  const SHOT = { body: [0.915, 1.98, 0.03, 16, 0.60], face: [1.630, 0.315, 0.00, 20, 1], hair: [1.640, 0.36, 0.05, 34, 1], chest: [1.205, 0.78, 0.03, 18, 1], back: [1.205, 0.82, 0.05, 208, 1], legs: [0.52, 1.12, 0.03, 24, 0.78], feet: [0.095, 0.34, 0.30, 50, 1.3], hands: [0.815, 0.30, 0.04, -62, 1], wrist: [0.872, 0.19, 0.04, 70, 1] }; SHOT.eyes = SHOT.mouth = SHOT.face; SHOT.side = [1.630, 0.315, 0.00, 58, 1];
  // what would be in the way of a picture is taken off for it (what there is no 'none' for stays on)
  const OFF = { hair: ['hat', 'phones'], top: ['coat', 'bag', 'neck'], print: ['coat', 'bag', 'neck'], neck: ['bag'], earring: ['hat', 'phones'], beard: ['neck'] }, REG = { face: 0, eyes: 0, mouth: 0, side: 0, hair: 0, chest: 1, back: 1, hands: 1, wrist: 1, legs: 2, feet: 2, body: 3 };
  const booth = POST.on ? POST.booth() : null, stage = new THREE.Group(), off3 = new THREE.Vector3(), shotCam = new THREE.PerspectiveCamera(20, 1, 0.1, 30), PICS = new Map(), SIZE = 212, KEEP = 500; let M = null, wantT = 0, job = null, scan = true, tiles = []; stage.scale.x = -1; stage.position.y = 0.07; stage.visible = false; gs.add(stage);      // tiles: those of the tab on show: { f, id, or c() -> somebody whole; el, pic, see, key: what is on it now, sign: what should be }
  // Nor does it show what is only there by the way: on a picture of a head they wear a plain gray collar, on one of a shirt plain dark trousers. So such a picture is right whatever they have on, and need not be taken again
  const PLAIN = { top: ['tee', 0x6b7178], legs: ['slim', 0x2b2f35] }, strip = (c, tabs) => { for (const f of FIELDS) if (tabs.test(f.tab)) c[f.key] = f.def; for (const q in PLAIN) if (tabs.test(q)) { if (ITEMS[q][PLAIN[q][0]]) c[q] = PLAIN[q][0]; if (BY[q + 'C']) c[q + 'C'] = PLAIN[q][1]; } return c; };
  function worn(t) {
    if (t.c) return AVATAR.clean(t.c(true)); const o = Object.assign({}, AVATAR.me, { [t.f.key]: t.id }), r = REG[t.see]; for (const q of OFF[t.f.key] || []) if (ITEMS[q] && ITEMS[q].none) o[q] = 'none';
    if (t.see === 'hands' || t.see === 'wrist' || r === 0 && t.f.tab !== 'extra') strip(o, r ? /^(top|legs|shoes)$/ : /^(top|legs|shoes|extra)$/); else if (t.f.tab === 'top') strip(o, /^(legs|shoes)$/); else if (t.f.tab === 'shoes' || t.f.tab === 'legs') { strip(o, /^(top|extra)$/); if (t.f.tab === 'shoes') strip(o, /^legs$/); } o[t.f.key] = t.id; return AVATAR.clean(o);
  }
  function signOf(t, c) {          // what can be seen of somebody in such a picture: when this changes it is taken again
    const r = REG[t.see]; let s = t.see + (t.f && t.f.key === 'gait' ? 'walk' : ''); for (const f of FIELDS) { if (f.key === 'name' || f.key === 'height') continue; const q = REG[f.see]; if (r !== 3 && q !== r && f.tab !== 'body' || !f.hide && !used(f, c)) continue; const v = c[f.key]; s += '|' + (f.kind === 'slide' ? Math.round((v - f.lo) / (f.hi - f.lo) * 6) : v); } return s;
  }
  function shoot(t, c) {
    if (!M) { M = new AVATAR.Figure(stage); shine(M, 0.5); } const [y, s, up, h, a] = SHOT[t.see], w = Math.round(SIZE * (a < 0.7 ? 0.80 : a < 1 ? 0.92 : 1.0)), hh = Math.round(w / a), ex = renderer.toneMappingExposure, G = [GU.uHeadP, GU.uSpotP, GU.uLampK], g = G.map(u => u.value.clone()), wet = GU.uWet.value, walk = t.f && t.f.key === 'gait';
    M.dress(c); M.go = undefined; if (walk) { M.ph = 0.95; M.move(1e-6, 0, { on: true, v: 1.5 }); } else M.move(1 / 60, 0.6, { on: false }); M.v[13] = 0; M.v[14] = -h * D2R * (h < 90 && REG[t.see] !== 0 ? 0.6 : 0); M.v[15] = 0.02; M.at(0, 0, 0, (walk ? 62 : h) * D2R);
    const r = s / 2 / Math.tan(10 * D2R), m = y * (M.tall || 1); shotCam.aspect = a; tieOf(M, t.see, off3); shotCam.position.set(off3.x, 0.07 + m + off3.y + Math.sin(up) * r, off3.z + Math.cos(up) * r); shotCam.lookAt(off3.x, 0.07 + m + off3.y, off3.z); shotCam.updateProjectionMatrix();
    for (const u of G) u.value.set(0, 0, 0, 0); GU.uWet.value = 0; renderer.toneMappingExposure = 0.86; try { ROOM.studio(stage, () => booth.take(gs, shotCam, w, hh, { con: 1.08, sat: 1.10 }), true); } finally { G.forEach((u, i) => u.value.copy(g[i])); GU.uWet.value = wet; renderer.toneMappingExposure = ex; }
  }
  // Once taken they are kept: as small files, for the next time a page is opened, and in the browser's own database for the next visit to the game (as long as it is the same game)
  const SHELF = (() => {
    const NAME = 'kirkland-drive-pictures', MOST = 700, key = s => String(hashStr('a' + s)).slice(2) + '-' + String(hashStr('b' + s)).slice(2); let db = null, has = null, since = 0;
    function open() {
      if (since) return; since = performance.now(); const none = () => { has = new Set(); }; try {
        const src = [...document.scripts].pop().textContent, q = indexedDB.open(NAME, 1); let v = src.length; for (let i = 0; i < src.length; i += 997) v = Math.imul(v ^ src.charCodeAt(i), 16777619); q.onupgradeneeded = () => q.result.createObjectStore('p'); q.onerror = none;      // (v: which game this is)
        q.onsuccess = () => { db = q.result; const s = db.transaction('p', 'readwrite').objectStore('p'), g = s.get('game'), anew = () => { s.clear(); s.put(v, 'game'); none(); }; g.onerror = none; g.onsuccess = () => { if (g.result !== v) { anew(); return; } const k = s.getAllKeys(); k.onerror = none; k.onsuccess = () => { if (k.result.length > MOST) anew(); else has = new Set(k.result); }; }; };
      } catch (e) { none(); }
    }
    return {
      open, ready: () => !!has || performance.now() - since > 1500, has: s => !!db && !!has && has.has(key(s)),
      get(s, fn) { try { const q = db.transaction('p').objectStore('p').get(key(s)); q.onsuccess = () => fn(q.result instanceof Blob ? q.result : null); q.onerror = () => fn(null); } catch (e) { fn(null); } },
      put(s, b) { if (!db || !has) return; try { db.transaction('p', 'readwrite').objectStore('p').put(b, key(s)); has.add(key(s)); } catch (e) { } }, not(s) { if (has) has.delete(key(s)); }
    };
  })(), asked = new Set();
  function keep(s, p) { const was = PICS.get(s); PICS.delete(s); PICS.set(s, p); if (typeof was === 'string' && was !== p) URL.revokeObjectURL(was); if (PICS.size > KEEP) { const [k, q] = PICS.entries().next().value; PICS.delete(k); if (typeof q === 'string') URL.revokeObjectURL(q); } }      // p: a canvas, or the address of a file
  function hang(t, p, still) { let e; if (typeof p === 'string') { e = new Image(); e.alt = ''; e.draggable = false; e.src = p; } else if (p.parentNode) { e = mkCanvas(p.width, p.height); e.getContext('2d').drawImage(p, 0, 0); } else e = p; if (still) e.style.animation = 'none'; t.pic.textContent = ''; t.pic.appendChild(e); t.el.classList.add('has'); t.key = t.sign; }
  function taken(s, c) {           // a new one has come back from the graphics card
    keep(s, c); for (const t of tiles) if (t.pic && t.sign === s) hang(t, c); if (c.toBlob) c.toBlob(b => { if (!b || PICS.get(s) !== c) return; const u = URL.createObjectURL(b); keep(s, u); SHELF.put(s, b); for (const q in pages) for (const t of pages[q].tiles) if (t.pic && t.key === s) hang(t, u, true); }, 'image/webp', 0.92);
  }
  function nextTile() {            // hangs what there is already, and gives back the first tile whose picture has to be taken: of those that can be seen, then of the ones just above and below
    const R = page.getBoundingClientRect(); let first = null, far = null; for (const t of tiles) {
      if (!t.pic || !t.el.offsetParent) continue; const b = t.el.getBoundingClientRect(), d = Math.max(R.top - b.bottom, b.top - R.bottom); if (d > R.height * 0.8) continue; if (t.rev !== AVATAR.rev) { t.who = worn(t); t.sign = signOf(t, t.who); t.rev = AVATAR.rev; } if (t.sign === t.key || asked.has(t.sign)) continue;
      const p = PICS.get(t.sign), s = t.sign; if (p) { keep(s, p); hang(t, p); continue; } if (SHELF.has(s)) { asked.add(s); SHELF.get(s, b => { asked.delete(s); if (b) keep(s, URL.createObjectURL(b)); else SHELF.not(s); scan = true; }); continue; } if (d < 0) first = first || t; else far = far || t;
    } return first || far;
  }
  function pictures(dt) {
    if (!booth || !open) return; if (job) { const c = booth.got(); if (!c) return; taken(job, c); job = null; wantT = 0; return; }
    wantT += dt; if (!scan || k < 0.6 || drag || tw || live || still < 0.22 || wantT < 0.012 || !SHELF.ready()) return; const t = nextTile(); if (!t) { scan = asked.size > 0; return; } if (k < 1) return; job = t.sign; shoot(t, t.who);
  }

  // ----------------------------------------------------------------------------- the panel
  const undoB = btn('ib', 'undo', 'Undo (Ctrl+Z)', () => undo()), redoB = btn('ib', 'redo', 'Do again (Ctrl+Y)', () => redo()), rail = mk('div', 'rail'), page = mk('div', 'page'), foot = mk('div', 'foot'), said = mk('p', 'sr'), hint = mk('p', 'keys'), plate = mk('div', 'plate'), top = mk('header'), jump = mk('div', 'jump');
  const tabB = {}, pages = {}, short = s => s.split(' and ')[0]; let tab = 'start', mixing = null, lastAt = null;
  const say = s => { said.textContent = ''; said.textContent = s; };
  function rove(g) { const L = [...g.children].filter(b => b.tagName === 'BUTTON'), on = L.find(b => b.getAttribute('aria-checked') === 'true') || L[0]; for (const b of L) b.tabIndex = b === on ? 0 : -1; }      // (one stop for Tab in a group; the arrow keys go about in it)
  function tile(g, name, sign, S) { const b = mk('button', 'tile'), pic = mk('span', 'pic'); pic.innerHTML = icon(sign); b.appendChild(pic); if (name) { b.appendChild(mk('b', '', name)); b.title = name; } g.appendChild(b); return { el: b, pic, see: S, key: '', sign: '', rev: -1 }; }
  const tilesBox = (S, label, role) => { const g = mk('div', 'tiles'); g.dataset.see = S; return set(g, { role, 'aria-label': label }); };

  function fieldOf(f) {            // one field: what is on the panel for it, and how that is brought up to date
    const el = mk('div', 'fld ' + f.kind), name = f.name, id = 'clF_' + f.key; let up = () => { };
    if (f.kind === 'pick') {
      const S = see(f), g = tilesBox(S, name, 'radiogroup'), note = mk('p', 'note'), closed = t => t.shop && !WARES.has(f.key, t.id) && AVATAR.me[f.key] !== t.id, L = offered(f.key).map(it => { const t = tile(g, it.name, it.id === 'none' ? 'none' : f.tab, SHOT[it.see] ? it.see : S); t.f = f; t.id = it.id; t.el.setAttribute('role', 'radio'); if (it.id === 'none') t.pic = null; if (it.shop) t.shop = t.el.appendChild(mk('i', 'in', 'In stores')); t.el.addEventListener('click', () => { if (closed(t)) { note.textContent = it.name + '. ' + WARES.where(f.key, it.id) + ': walk in, try it on, and it is yours'; note.hidden = false; say(note.textContent); return; } note.hidden = true; put({ [f.key]: it.id }, f, name + ', ' + low(it.name)); }); tiles.push(t); return t; });
      note.hidden = true; el.appendChild(g); el.appendChild(note); up = c => { for (const t of L) { t.el.setAttribute('aria-checked', String(c[f.key] === t.id)); if (t.shop) t.el.classList.toggle('shut', closed(t)); } rove(g); };      // (what only the stores have is shown, and can be worn once it has been bought there: 87_wares.js)
    } else if (f.kind === 'color') {
      const lab = mk('p', 'lab'), val = mk('span'), g = set(mk('div', 'sw'), { role: 'radiogroup', 'aria-label': name }), L = f.swatches || [], add = (v, l, b = mk('button')) => { b.setAttribute('role', 'radio'); b.dataset.c = v; if (l) { b.title = l; b.setAttribute('aria-label', l); } b.addEventListener('click', () => put({ [f.key]: v }, f, name)); g.appendChild(b); return b; };
      lab.appendChild(mk('b', '', name)); lab.appendChild(val); if (f.none) { const b = add(-1, '', mk('button', 'as')); b.innerHTML = icon('link'); b.appendChild(mk('span', '', f.none)); } for (const [n, v] of L) add(v, n).style.background = hex(v);
      const m = set(mk('button', 'mixB'), { role: 'radio', 'aria-label': name + ': mix a color of your own', 'aria-expanded': 'false' }); m.title = 'Mix a color'; m.addEventListener('click', () => mixer(f, el, m)); g.appendChild(m); el.appendChild(lab); el.appendChild(g);
      up = c => { const v = c[f.key], s = L.find(q => q[1] === v), own = v >= 0 && !s; for (const b of g.children) if (b !== m) b.setAttribute('aria-checked', String(+b.dataset.c === v)); m.setAttribute('aria-checked', String(own)); m.style.setProperty('--c', own ? hex(v) : 'transparent'); m.classList.toggle('own', own); val.textContent = v < 0 ? f.none : s ? s[0] : cap(GARAGE.colorWord(v)); rove(g); if (mixing && mixing.f === f) mixing.up(v); };
    } else if (f.kind === 'slide') {
      const lab = mk('label', 'lab', name), r = mk('input'), row = mk('div', 'row'), E = f.ends || ['Less', 'More'], mid = (f.lo + f.hi) / 2, half = (f.hi - f.lo) / 2; lab.htmlFor = r.id = id; r.type = 'range'; r.min = f.lo; r.max = f.hi; r.step = (f.hi - f.lo) / 200; row.appendChild(mk('i', '', E[0])); row.appendChild(r); row.appendChild(mk('i', '', E[1])); el.appendChild(lab); el.appendChild(row);
      const tell = v => { const q = (v - mid) / half; r.style.setProperty('--p', ((v - f.lo) / (f.hi - f.lo)).toFixed(3)); r.setAttribute('aria-valuetext', Math.abs(q) < 0.08 ? 'In the middle' : cap((Math.abs(q) > 0.85 ? '' : Math.abs(q) > 0.45 ? 'quite ' : 'a little ') + low(E[q > 0 ? 1 : 0]))); };
      r.addEventListener('input', () => { let v = +r.value; if (Math.abs(v - mid) < half * 0.035) v = mid; tell(v); slide(f, v); }); r.addEventListener('change', () => { if (!soft) settle(); }); r.addEventListener('blur', settle); r.addEventListener('dblclick', () => { put({ [f.key]: f.def }, f, name); up(AVATAR.me); }); row.addEventListener('pointerenter', () => near(f, 0.12)); r.addEventListener('pointerdown', () => near(f)); r.addEventListener('focus', () => near(f)); up = c => { if (live !== f) r.value = c[f.key]; tell(live === f ? +r.value : c[f.key]); };
    } else if (f.kind === 'flag') {
      const b = mk('button', 'flag'); b.setAttribute('role', 'switch'); b.appendChild(mk('b', '', name)); b.appendChild(mk('i')); b.addEventListener('click', () => put({ [f.key]: !AVATAR.me[f.key] }, f, name)); el.appendChild(b); up = c => b.setAttribute('aria-checked', String(c[f.key]));
    } else {
      const lab = mk('label', 'lab', name), t = mk('input'); t.type = 'text'; t.maxLength = f.max || 16; t.id = lab.htmlFor = id; t.placeholder = f.key === 'name' ? 'What are they called?' : 'Up to ' + (f.max || 16) + ' letters'; t.autocomplete = 'off'; t.spellcheck = false; t.addEventListener('input', () => slide(f, t.value)); t.addEventListener('focus', () => { if (f.key !== 'name') look(see(f)); }); t.addEventListener('blur', () => { settle(); t.value = AVATAR.me[f.key]; }); el.appendChild(lab); el.appendChild(t); up = c => { if (document.activeElement !== t) t.value = c[f.key]; };
    }
    return { f, el, up };
  }

  // a color of one's own, on three scales, with those already worn beside them
  function mixer(f, el, b) {
    const was = mixing; unmix(); if (was && was.f === f) return; const m = mk('div', 'mix'), S = {}, wear = mk('div', 'sw'), c = AVATAR.me[f.key]; let q = int2hsl(c < 0 ? f.def < 0 ? 0x808080 : f.def : c), own = -2;
    for (const [n, l, hi, t] of [['h', 'Color', 360, 'which color'], ['s', 'Strength', 100, 'how strong the color is'], ['l', 'Light', 97, 'how light or dark the color is']]) { const a = mk('label'), r = mk('input'); r.type = 'range'; r.min = n === 'l' ? 3 : 0; r.max = hi; r.step = 1; r.setAttribute('aria-label', f.name + ': ' + t); a.appendChild(mk('span', '', l)); a.appendChild(r); m.appendChild(a); S[n] = r; r.addEventListener('input', () => { q = [+S.h.value, +S.s.value, +S.l.value]; own = hsl2int(...q); paint(); slide(f, own); }); r.addEventListener('change', () => { if (!soft) settle(); }); r.addEventListener('blur', settle); r.addEventListener('pointerenter', () => near(f, 0.12)); r.addEventListener('pointerdown', () => near(f)); r.addEventListener('focus', () => near(f)); }
    const paint = () => { S.h.value = q[0]; S.s.value = q[1]; S.l.value = q[2]; S.h.style.background = 'linear-gradient(90deg,#f00,#ff0,#0f0,#0ff,#00f,#f0f,#f00)'; S.s.style.background = 'linear-gradient(90deg,hsl(' + q[0] + ',0%,' + q[2] + '%),hsl(' + q[0] + ',100%,' + q[2] + '%))'; S.l.style.background = 'linear-gradient(90deg,#000,hsl(' + q[0] + ',' + q[1] + '%,50%),#fff)'; };
    const L = [...new Set(FIELDS.filter(g => g.kind === 'color' && g !== f && !PERSON.test(g.tab) && used(g, AVATAR.me)).map(g => AVATAR.me[g.key]).filter(v => v >= 0))].slice(0, 9); if (L.length > 1 && !PERSON.test(f.tab)) { m.appendChild(mk('p', 'lab', 'Worn already')); for (const v of L) { const s = mk('button'); s.style.background = hex(v); s.title = cap(GARAGE.colorWord(v)); s.setAttribute('aria-label', 'As worn: ' + GARAGE.colorWord(v)); s.addEventListener('click', () => put({ [f.key]: v }, f, f.name)); wear.appendChild(s); } m.appendChild(wear); }
    el.appendChild(m); b.setAttribute('aria-expanded', 'true'); paint(); mixing = { f, m, b, up: v => { if (v !== own && v >= 0) { q = int2hsl(v); own = v; paint(); } } }; m.scrollIntoView({ block: 'nearest', behavior: calm ? 'auto' : 'smooth' });
  }
  function unmix() { if (!mixing) return false; settle(); mixing.m.remove(); mixing.b.setAttribute('aria-expanded', 'false'); mixing = null; return true; }

  function pageOf(id) {            // a tab's page, made when it is first opened
    if (pages[id]) return pages[id]; const P = pages[id] = { el: mk('div', 'tab'), ui: [], groups: [], tiles: [] }, was = tiles; tiles = P.tiles; if (id === 'start') startPage(P); else {
      const by = new Map(); let on = ''; for (const f of FIELDS.filter(f => f.tab === id && !f.hide)) {      // (fields of one group stand together, wherever they come in the list)
        const n = f.group || (f.kind === 'pick' ? f.name : on); on = n; let g = by.get(n); if (!g) { g = { n, el: mk('section'), ui: [] }; if (n) g.el.appendChild(mk('h3', '', n)); by.set(n, g); P.groups.push(g); P.el.appendChild(g.el); }
        const u = fieldOf(f); if (f.kind === 'pick' && f.name !== n) u.el.insertBefore(mk('p', 'lab', f.name), u.el.firstChild); g.ui.push(u); P.ui.push(u); g.el.appendChild(u.el);
      } if (!P.ui.length) P.el.appendChild(mk('p', 'empty', 'Nothing here yet.')); }
    tiles = was; return P;
  }
  function refresh() {             // the panel says what the character is
    const c = AVATAR.me, P = pages[tab]; if (!P) return; if (live) { const u = P.ui.find(u => u.f === live); if (u) u.up(c); name(); return; }
    for (const u of P.ui) { const on = !u.f || used(u.f, c); u.el.hidden = !on; if (!on && mixing && mixing.f === u.f) unmix(); if (on) u.up(c); } for (const g of P.groups) { g.el.hidden = g.ui.length > 0 && g.ui.every(u => u.el.hidden); if (g.chip) g.chip.hidden = g.el.hidden; } scan = true; name();
  }
  function name() {
    const c = AVATAR.me, one = q => c[q] && ITEMS[q] && ITEMS[q][c[q]] && c[q] !== 'none' && c[q + 'C'] >= 0 ? hue(BY[q + 'C'], c[q + 'C']) + ' ' + low(ITEMS[q][c[q]].name) : '', L = [one('hat'), one('coat') || one('top'), one('legs'), one('shoes')].filter(Boolean), s = L.length > 1 ? L.slice(0, -1).join(', ') + ' and ' + L[L.length - 1] : L.join('');
    plate.children[1].textContent = c.name || 'You'; plate.children[2].textContent = s ? cap(s) + '.' : ''; plate.children[3].textContent = c.name ? 'Change the name' : 'Give them a name';
  }
  function pick(id, quiet) {       // another tab
    if (!TABS.some(t => t[0] === id)) return; if (!rail.parentNode) { tab = id; return; } settle(); unmix(); far(); tab = id;      // (before the screen has been opened: the page it will open with)
     const P = pageOf(id), T = TABS.find(t => t[0] === id)[1]; tiles = P.tiles; for (const [q] of TABS) set(tabB[q], { 'aria-selected': String(q === id), tabindex: q === id ? 0 : -1 }); top.firstChild.textContent = T; top.lastChild.hidden = id === 'start'; page.setAttribute('aria-label', T);
    while (page.children.length > 1) page.lastChild.remove(); jump.textContent = ''; const G = P.groups.filter(g => g.n); if (G.length > 3 || id === 'start') { for (const g of G) { const b = g.chip = mk('button', '', g.n); b.addEventListener('click', () => { const u = g.ui.find(u => !u.el.hidden); look(u && u.f ? see(u.f) : g.v || 'body'); page.scrollTo({ top: g.el.offsetTop - jump.offsetHeight - 4, behavior: calm ? 'auto' : 'smooth' }); }); jump.appendChild(b); } page.appendChild(jump); } page.appendChild(P.el); page.scrollTop = 0; refresh(); spy(); const u = P.ui.find(u => !u.el.hidden && u.f); if (!quiet) look(u ? see(u.f) : 'body', true);
  }
  function spy() { const G = pages[tab].groups.filter(g => g.chip && !g.el.hidden); if (!jump.isConnected || !G.length) return; const y = page.scrollTop + jump.offsetHeight + 30, end = page.scrollTop + page.clientHeight >= page.scrollHeight - 4; let on = G[0]; for (const g of G) if (g.el.offsetTop <= y) on = g; if (end && page.scrollTop > 4) on = G[G.length - 1]; for (const g of G) if (g.chip.getAttribute('aria-current') !== String(g === on)) { g.chip.setAttribute('aria-current', String(g === on)); } }
  page.addEventListener('scroll', () => { scan = true; spy(); }, { passive: true });
  { const r = mk('div', 'acts'), T = () => TABS.find(t => t[0] === tab)[1]; top.appendChild(mk('h2')); r.appendChild(btn('ib', 'dice', 'Surprise me, on this page only', () => { const q = tab; put(chance(f => f.tab === q), null, T()); say(T() + ': something else'); })); r.appendChild(btn('ib', 'reset', 'Start this page over', () => { const o = {}; for (const f of FIELDS) if (f.tab === tab) o[f.key] = f.def; put(o, null, T()); say(T() + ': started over'); })); top.appendChild(r); }

  // ----------------------------------------------------------------------------- the first page: a face to start from, ready-made outfits, and those the player has kept
  const PERSON = /^(body|face|hair|manner)$/, FACE = f => f.tab === 'face' || f.tab === 'hair' || f.key === 'skin' || f.key === 'frame';      // (what makes a person and not an outfit: a ready-made look leaves that alone, unless it says something about it; and what makes a face)
  const lookOf = L => { const c = Object.assign({}, AVATAR.me); for (const f of FIELDS) if (!PERSON.test(f.tab)) c[f.key] = f.def; return Object.assign(c, L.c, { name: AVATAR.me.name }); }, faceOf = (L, shot) => { const c = shot ? strip(AVATAR.clean(null), /^(top|legs|shoes|extra)$/) : Object.assign({}, AVATAR.me); for (const f of FIELDS) if (FACE(f)) c[f.key] = L.c[f.key] !== undefined ? L.c[f.key] : f.def; return c; };
  function startPage(P) {
    const sec = (n, h, note) => { const s = mk('section'); s.appendChild(mk('h3', '', h)); s.appendChild(mk('p', 'note', note)); P.el.appendChild(s); P.groups.push({ n, el: s, ui: [], v: n === 'Faces' ? 'face' : 'body' }); return s; }, all = [];
    { let L = LOOKS.filter(l => l.kind === 'face'); if (L.length < 6) L = Array.from({ length: 12 }, (_, i) => { const c = chance(FACE, mulberry(9001 + i * 77), AVATAR.clean(null)), o = {}; for (const f of FIELDS) if (FACE(f)) o[f.key] = c[f.key]; return { name: '', c: o }; });      // (no faces made by hand yet: a dozen by chance, always the same ones)
      const s = sec('Faces', 'Start from a face', 'Then change anything about it.'), g = tilesBox('face', 'Faces to start from', 'group'); { const t = tile(g, '', 'dice', 'face'); t.pic.appendChild(mk('span', '', 'By chance')); t.el.classList.add('free'); t.el.title = 'Another face, by chance'; t.el.addEventListener('click', () => { put(chance(FACE), null, 'A face by chance'); look('face'); glance('face'); }); }
      L.forEach((l, i) => { const t = tile(g, l.name, 'face', 'face'); if (i > 13) t.el.hidden = true; t.el.setAttribute('aria-label', l.name || 'Face ' + (i + 1)); t.c = shot => faceOf(l, shot); t.el.addEventListener('click', () => { put(faceOf(l), null, l.name || 'Another face'); look('face'); glance('face'); }); P.tiles.push(t); all.push(t); }); s.appendChild(g); if (L.length > 14) { const b = mk('button', 'over', 'More faces'); b.addEventListener('click', () => { const first = g.querySelector('[hidden]'); for (const e of g.children) e.hidden = false; b.remove(); first.focus({ preventScroll: true }); scan = true; }); s.appendChild(b); } }
    { const s = sec('Outfits', 'Outfits', 'New clothes. Your face stays your own.'), g = tilesBox('body', 'Ready-made outfits', 'group'); for (const l of LOOKS) if (l.kind !== 'face') { const t = tile(g, l.name, 'body', 'body'); t.c = () => lookOf(l); t.el.addEventListener('click', () => whole(lookOf(l), l.name)); P.tiles.push(t); all.push(t); } s.appendChild(g); }
    const s = sec('Your own', 'Your own', 'Six places to keep somebody you like.'), g = tilesBox('body', 'Looks of your own', 'group'), nameAt = i => { const q = STORE.d.looks[i]; return q && q.name || 'Look ' + (i + 1); }, keep = i => { STORE.d.looks[i] = AVATAR.clean(AVATAR.me); STORE.save(); say('Kept as ' + nameAt(i)); refresh(); };
    const own = Array.from({ length: 6 }, (_, i) => {
      const w = mk('div', 'slot'), t = tile(w, ' ', 'plus', 'body'), r = mk('div', 'two'), q = { t, pic: t.pic, r, was: undefined }; t.c = () => STORE.d.looks[i]; w.appendChild(r); g.appendChild(w); P.tiles.push(t); t.el.addEventListener('click', () => { if (STORE.d.looks[i]) whole(STORE.d.looks[i], nameAt(i)); else keep(i); });
      r.appendChild(btn('ib', 'save', 'Keep the look you have on here instead', () => keep(i))); r.appendChild(btn('ib', 'x', 'Empty this place', () => { STORE.d.looks[i] = null; STORE.save(); say('Emptied'); refresh(); t.el.focus({ preventScroll: true }); })); return q; }); s.appendChild(g);
    const o = mk('button', 'over', 'Start over'); o.title = 'Back to how the game began. Undo brings all of this back'; o.addEventListener('click', () => { whole(AVATAR.clean(null), 'Start over'); say('Started over. Undo brings it all back'); }); P.el.appendChild(o);
    P.ui.push({ el: mk('i'), up: c => {
      own.forEach((q, i) => { const v = STORE.d.looks[i], t = q.t; if (q.was !== !!v) { q.was = !!v; t.el.classList.toggle('free', !v); t.el.classList.remove('has'); q.pic.innerHTML = icon(v ? 'body' : 'plus'); t.pic = v ? q.pic : null; t.key = ''; q.r.hidden = !v; } t.rev = -1; t.el.lastChild.textContent = t.el.title = v ? nameAt(i) : 'Keep this look'; t.el.classList.toggle('worn', !!v && same(v, c)); });
      for (const t of all) t.el.classList.toggle('worn', same(AVATAR.clean(t.c()), c)); } });
  }
  function whole(c, what) { settle(); if (same(AVATAR.clean(c), AVATAR.me)) return; look('body'); mark(what, 'body'); twirl(() => AVATAR.wear(c)); }
  function surprise() { whole(chance(), 'Surprise me'); say('Somebody new'); }

  // Somebody by chance, but with taste: one strong color at the most, and what goes with it quiet; nothing of what is worn once a year; a face not far from what faces are like. want(f): what may change
  function chance(want, R = Math.random, from = AVATAR.me) {
    const face = (!want || want(BY.eyeC || {})) && AVATAR.randomFace ? AVATAR.randomFace(R) : null;      // (a face with fifty scales is made as a whole, by the file of the face: 49_avatar_face.js)
    const odds = p => R() < p, one = L => L[Math.floor(R() * L.length * 0.99999)], mid = () => (R() + R() + R()) / 1.5 - 1, c = Object.assign({}, from), sat = v => { const [, s, l] = int2hsl(v); return s * (1 - Math.abs(2 * l / 100 - 1)); }, lum = v => int2hsl(v)[2], can = K => BY[K] && (!want || want(BY[K]));
    const rare = /helmet|crown|tiara|horn|mask|santa|elf|propeller|mohawk|cape|robe|costume|clog|kilt|monocle|patch|snorkel|wizard|chef|cowboy|top hat/i, NONE = { hat: 0.62, glasses: 0.66, phones: 0.90, earring: 0.70, beard: 0.55, coat: 0.55, neck: 0.72, bag: 0.62, gloves: 0.90, watch: 0.50, print: 0.50, liner: 0.70, freckles: 0.75, blush: 0.75 }, curvy = face && face.frame !== undefined ? face.frame > 0.5 : can('frame') ? odds(0.5) : from.frame > 0.5;
    const S = (BY.topC && BY.topC.swatches || [['', 0xff5fa8], ['', 0xf2f2f0], ['', 0x23262b]]).map(q => q[1]), quiet = S.filter(v => sat(v) < 26), loud = S.filter(v => sat(v) >= 26), hot = one(loud.length ? loud : S), Q = quiet.length ? quiet : S, lead = one(['top', 'top', 'top', 'coat', 'legs', 'small', 'none']), apart = v => { const L = Q.filter(q => Math.abs(lum(q) - lum(v)) > 18); return one(L.length ? L : Q); };
    for (const f of FIELDS) {
      const K = f.key; if (want && !want(f) || f.kind === 'text') continue; if (face && face[K] !== undefined) { c[K] = face[K]; continue; } if (f.hide) continue;
      if (f.kind === 'slide') c[K] = K === 'frame' ? clamp((curvy ? 0.85 : 0.10) + mid() * 0.25, f.lo, f.hi) : clamp((f.def === f.lo ? f.lo : (f.lo + f.hi) / 2) + (f.def === f.lo ? Math.max(0, mid()) : mid()) * (f.hi - f.lo) / 2 * (f.tab === 'body' ? 0.75 : 0.60), f.lo, f.hi);
      else if (f.kind === 'flag') c[K] = odds(0.22) ? !f.def : f.def;
      else if (f.kind === 'pick') {
        const some = offered(K).filter(it => it.id !== 'none' && it.id !== 'bald' && !it.shop), w = it => (it.odds !== undefined ? it.odds : rare.test(it.name + ' ' + it.id) ? 0.08 : 1), none = !!ITEMS[K].none; let p = NONE[K] !== undefined ? NONE[K] : 0.6; if (K === 'beard' && curvy) p = 0.97; if (none && odds(p) || !some.length) { c[K] = none ? 'none' : f.def; continue; }
        let r = R() * some.reduce((s, it) => s + w(it), 0); c[K] = some[some.length - 1].id; for (const it of some) if ((r -= w(it)) <= 0) { c[K] = it.id; break; }
      } else if (f.kind === 'color') {
        const L = (f.swatches || []).map(q => q[1]); if (!L.length) continue; if (f.none && odds(0.8)) { c[K] = -1; continue; }
        if (K === 'skin' || K === 'eyeC') { c[K] = one(L); continue; } if (f.tab === 'face') { c[K] = odds(0.7) ? f.def : one(L); continue; } if (f.tab === 'hair') { const own = f.swatches.filter(q => !/pink|blue|green|purple|teal|violet|orange|mint|lilac|turquoise|magenta/i.test(q[0])).map(q => q[1]); c[K] = odds(0.86) && own.length ? one(own) : one(L); continue; }
        const what = K.replace(/(C|2)$/, ''), second = /2$/.test(K), big = /^(top|coat|legs)$/.test(what); c[K] = second ? (odds(0.35) && lead !== what ? hot : apart(c[what + 'C'] >= 0 ? c[what + 'C'] : hot)) : big ? (lead === what ? hot : what === 'legs' ? apart(c.topC) : one(Q)) : odds(lead === 'small' ? 0.55 : 0.22) ? hot : one(Q);
      }
    }
    const nm = K => { const it = ITEMS[K] && ITEMS[K][c[K]]; return it ? it.name + ' ' + it.id : ''; }; if (!want) { if (c.hat && c.hat !== 'none' && ITEMS.phones && ITEMS.phones.none) c.phones = 'none'; if (/short|skirt|sandal|flip|tank/i.test(nm('legs') + nm('shoes') + nm('top'))) for (const K of ['neck', 'gloves', 'coat']) if (ITEMS[K] && ITEMS[K].none && /scarf|glove|mitten|puffer|parka|winter|wool/i.test(nm(K))) c[K] = 'none'; }
    return AVATAR.clean(c);
  }

  // ----------------------------------------------------------------------------- opening and shutting it
  function build() {
    if (root.firstChild) return; set(rail, { role: 'tablist', 'aria-orientation': 'vertical', 'aria-label': 'What to change' }); page.setAttribute('role', 'tabpanel'); said.setAttribute('aria-live', 'polite'); set(jump, { role: 'group', 'aria-label': 'Parts of this page' });
    for (const [id, n] of TABS) { const b = set(mk('button'), { role: 'tab', 'aria-label': n }); b.innerHTML = icon(id); b.appendChild(mk('span', '', short(n))); b.title = n; b.addEventListener('click', () => pick(id)); rail.appendChild(b); tabB[id] = b; }
    page.appendChild(top); { const h = mk('div', 'hist'); h.appendChild(undoB); h.appendChild(redoB); $('gBack').after(h); } const go = mk('button', 'wild'); go.innerHTML = icon('dice') + '<span>Surprise me</span>'; go.title = 'Somebody else altogether, by chance'; go.addEventListener('click', surprise); foot.appendChild(go); const dr = mk('button', 'go', 'Drive'); dr.addEventListener('click', () => HOME.drive()); foot.appendChild(dr); for (const e of [rail, page, foot, said]) root.appendChild(e);
    plate.appendChild(mk('p', 'k', 'Your character')); plate.appendChild(mk('h3')); plate.appendChild(mk('p', 'l')); { const b = mk('button'); b.addEventListener('click', () => { pick('body'); const i = $('clF_name'); if (i) { i.focus(); i.select(); } }); plate.appendChild(b); } box.appendChild(plate); hint.innerHTML = 'Drag to turn, wheel to zoom, click a part to change it<br><kbd>Q</kbd><kbd>E</kbd> next page <kbd>Ctrl</kbd><kbd>Z</kbd> undo'; box.appendChild(hint); steps(); pick(tab, true);
  }
  const wide = () => { off = box.querySelector('.panel').offsetWidth; };
  function layout() { if (inside && open) { wide(); scan = true; } }
  function show(yes, quiet) {
    yes = !!yes; if (yes === open) return; settle(); unmix(); open = yes; box.dataset.side = yes ? 'me' : 'cars'; cv.style.cursor = yes ? 'grab' : ''; for (const [b, on] of [['gCarsB', !yes], ['gMeB', yes]]) set($(b), { 'aria-selected': String(on), tabindex: on ? 0 : -1 });
    if (yes) { SHELF.open(); build(); refresh(); wide(); if (!props) props = ROOM.corner(); turned = false; now.yaw = at.h; const u = pages[tab].ui.find(u => !u.el.hidden && u.f); look(u ? see(u.f) : 'body', true); if (!quiet) tabB[tab].focus({ preventScroll: true }); } else { gaze = null; tw = null; drag = null; }
  }
  function enter() { inside = true; if (!F) F = new AVATAR.Figure(dresser); dirty = true; k = open ? 1 : 0; const [x, z, h] = open ? [0, 0, SEE.body[3] * D2R] : BESIDE; at.x = x; at.z = z; at.h = h; Object.assign(now, aim, { yaw: h }); aim.yaw = h; mood(); hello = true; if (open) { wide(); refresh(); } }
  function mats(add) { if (!F) F = new AVATAR.Figure(dresser); for (const q in F.mesh) add(F.mesh[q].geometry, F.mats[q]); }      // (what the garage gets ready beforehand: 86_garage.js)
  function exit() {                // what only this screen needs is given back; the figure stays, since its shaders would have to be made again
    settle(); inside = false; job = null; drag = tw = null; if (booth) booth.drop(); if (M) { M.dispose(); M = null; } far(); for (const p of POLE.splice(0)) if (p && p.fig) p.fig.dispose(); if (props) props.drop(); if (open) show(false, true); k = 0; mood(); AVATAR.tidy(4e7); if (cam.view) cam.clearViewOffset();
  }
  AVATAR.hooks.push(() => { dirty = true; if (open) refresh(); });
  $('gCarsB').addEventListener('click', () => show(false)); $('gMeB').addEventListener('click', () => show(true));

  // ----------------------------------------------------------------------------- the keys
  const stops = () => [...box.querySelectorAll('.panel button, .panel input, .plate button')].filter(b => !b.disabled && b.offsetParent);
  function go(dx, dy) {            // to the nearest thing on the panel in that direction. Up and down the rail the pages change with it; from a page the way left leads to the tab it belongs to
    const a = document.activeElement, L = stops(); if (!a || L.indexOf(a) < 0) { (lastAt && L.indexOf(lastAt) >= 0 ? lastAt : tabB[tab]).focus(); return; } const r = a.getBoundingClientRect(), x = (r.left + r.right) / 2, y = (r.top + r.bottom) / 2; let best = null, bd = 1e9; const inRail = rail.contains(a);
    for (const b of L) { if (b === a || dy && rail.contains(b) !== inRail && !(inRail && dy < 0 && !root.contains(b))) continue; const q = b.getBoundingClientRect(), qx = clamp(x, q.left, q.right), qy = clamp(y, q.top, q.bottom), u = dx ? (dx > 0 ? q.left - r.right : r.left - q.right) : dy > 0 ? q.top - r.bottom : r.top - q.bottom, w = dx ? Math.abs(qy - y) : Math.abs(qx - x); if (u < -2 || dx && w > r.height * 0.6 + q.height * 0.5) continue; const d = Math.max(0, u) + w * (dx ? 3 : 0.35); if (d < bd) { bd = d; best = b; } }
    if (best && rail.contains(best)) { if (inRail) best.click(); else best = tabB[tab]; } if (best) { best.focus({ preventScroll: true }); best.scrollIntoView({ block: 'nearest' }); }
  }
  function tabStep(d) { const i = TABS.findIndex(t => t[0] === tab), had = root.contains(document.activeElement); pick(TABS[(i + d + TABS.length) % TABS.length][0]); if (had) tabB[tab].focus({ preventScroll: true }); }
  function key(e) {
    const t = document.activeElement, field = t && t.tagName === 'INPUT', text = field && t.type === 'text', scale = field && !text, c = e.code;
    if (c === 'Escape') { if (text) t.blur(); else if (mixing) { const b = mixing.b; unmix(); b.focus({ preventScroll: true }); } else HOME.set('home'); return true; }
    if (text && (c === 'Enter' || c === 'NumpadEnter')) { t.blur(); return true; } if (text && c !== 'ArrowUp' && c !== 'ArrowDown') return false;      // (what is typed is typed: none of it is a key of the screen)
    if (c === 'ArrowUp' || c === 'ArrowDown') { go(0, c === 'ArrowDown' ? 1 : -1); return true; } if (c === 'ArrowLeft' || c === 'ArrowRight') { if (scale) return false; go(c === 'ArrowRight' ? 1 : -1, 0); return true; }
    if (c === 'KeyQ' || c === 'PageUp') { tabStep(-1); return true; } if (c === 'KeyE' || c === 'PageDown') { tabStep(1); return true; }
    if (c === 'KeyA' || c === 'KeyD') { aim.yaw += (c === 'KeyA' ? 1 : -1) * 0.35; turned = true; return true; } if (c === 'KeyW' || c === 'KeyS') { zoom(c === 'KeyW' ? 0.85 : 1.18, c === 'KeyW' ? 0.2 : 0); return true; }
    return false;
  }
  addEventListener('keydown', e => {      // (the game leaves all keys with Ctrl alone)
    if (MODE !== 'garage' || !open || !(e.ctrlKey || e.metaKey) || e.altKey) return; const z = e.code === 'KeyZ', y = e.code === 'KeyY'; if (!z && !y) return; const t = document.activeElement; if (t && t.type === 'text' && live) t.blur(); e.preventDefault(); if (y || e.shiftKey) redo(); else undo();
  });
  root.addEventListener('focusin', e => { if (e.target.type !== 'text') lastAt = e.target; });
  return {
    on: () => open, show, enter, exit, mats, update, layout, key, clear: () => !F || Math.hypot(at.x, at.z) > 2.35, pick, chance, tabs: () => TABS.map(t => t[0]), get fig() { return F; },
    state: () => ({ open, tab, view, k, aim: Object.assign({}, aim), now: Object.assign({}, now), at: Object.assign({}, at), past: past.length, next: next.length, pics: PICS.size, busy: !!job, stale: tiles.filter(t => t.pic && t.el.offsetParent && t.sign !== t.key).length })
  };
})();
