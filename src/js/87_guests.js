// =====================================================================================
// Who is in a room: guests at the tables, a queue at the counter, people looking through the racks, and staff who do something. They come in by the door, sit down, read, order, eat, talk, laugh, pay and go; no two of them in step.
// The people are those of the streets (PEOPLE, 49_people_cast.js): nobody new is made when a room is opened. How they sit, eat and carry: MANNERS (87_manners.js). Where things are is told by the marks of the room.
//   GUESTS.list                          everybody in the room the player is in: { x, y, r, talking, role }; GUESTS.bodies() the same, for whoever must not walk through them; GUESTS.count()
//   GUESTS.taken(seat)                   somebody sits there or is on the way to it. GUESTS.keep(seat, yes): the player has it
//   GUESTS.table(n), GUESTS.seats(table) the best free table for n people, and its seats
//   GUESTS.staff(role)                   somebody who can be sent, or null: go(to, h, then), carry(object, how), put([x, y, z], then), take(object, then), say(text, secs), look(at), note(on), wipe(table, then), nod(), busy(yes), home(then), at
//   GUESTS.front(yes)                    the player wants to order at the counter (true), or has done so (false): the line lets them. -> whether the place is free
//   GUESTS.on('say' | 'come' | 'sit' | 'leave', f)
//   GUESTS.fill(place), GUESTS.empty(place), GUESTS.update(dt), GUESTS.frame(dt)
// Places are [x, y] or [x, y, z] in the space of the room (x right as seen from the street, y into it, z up), headings in degrees: 0 into the room, 90 right, 180 to the street.
// =====================================================================================
const GUESTS = (() => {
  const EAR = {}, on = (what, f) => { (EAR[what] || (EAR[what] = [])).push(f); return f; }, tell = (what, ...a) => { for (const f of EAR[what] || []) try { f(...a); } catch (e) { console.error(e); } };
  const ROOMS = new Map(), none = { list: [], on, bodies: () => [], count: () => 0, taken: () => false, keep() { }, table: () => null, seats: () => [], staff: () => null, front: () => true, fill() { }, empty() { }, update() { }, frame() { }, rooms: ROOMS }; if (!PEOPLE.on) return none;
  const SM = smooth01, TAU = Math.PI * 2, wrap = d => ((d % 360) + 540) % 360 - 180, dist = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1]), pick = (r, L) => L[Math.min(L.length - 1, Math.floor(r() * L.length))];
  // how full a place is: [by day, at sunset, at night], and what there is to do
  const FULL = { cafe: [0.62, 0.42, 0.18], trattoria: [0.45, 0.78, 0.62], steak: [0.32, 0.76, 0.66], pub: [0.38, 0.74, 0.80], izakaya: [0.46, 0.78, 0.62], lotus: [0.50, 0.74, 0.50], spice: [0.46, 0.74, 0.55], grill: [0.60, 0.62, 0.36], scoop: [0.55, 0.60, 0.30], boutique: [0.6, 0.5, 0.2], street: [0.6, 0.5, 0.2] };
  // which of the common kinds a place is most like (a copy of a real one has a room of its own name)
  const kin = p => { if (FULL[p.kind]) return p.kind; const q = p.poi; if (!q) return p.kind; const s = [q.k, q.am, q.cu].join(' '); return /cafe|coffee|bakery/.test(s) ? 'cafe' : /ice_cream|gelato|bubble_tea/.test(s) ? 'scoop' : /\b(bar|pub|brewery)\b/.test(s) ? 'pub' : !q.am ? 'street' : /fast_food/.test(s) ? 'grill' : 'trattoria'; };
  const hour = () => todName === 'day' ? 0 : todName === 'night' ? 2 : 1;

  // ----------------------------------------------------------------------------- the ways through a room. Lines that share a point meet there; a line that ends on another one meets it too
  // What stands in a room, for whoever walks: gap(x, y): how far the nearest solid thing is (below 0: inside it); clear(a, b): whether one gets from a to b in a straight line; round(a, b): the way there round what is in between, found on a small grid
  function stands(solid, w, d, rim) {
    const inn = rim ? (x, y) => { let c = false; for (let i = 0, j = rim.length - 1; i < rim.length; j = i++) { const [a, b] = rim[i], [e, f] = rim[j]; if (b > y !== f > y && x < (e - a) * (y - b) / (f - b) + a) c = !c; } return c; } : (x, y) => y > 0.15 && Math.abs(x) < w / 2 - 0.15 && y < d - 0.15 || y < -0.35;      // (rim: the outline of a floor that is no rectangle. y below 0: the sidewalk)
    const B = [], L = []; for (const s of solid || []) { if (s.box) { const z = s.z || 0; if (z > 1.5 || z + s.box[4] < 0.20) continue; const r = (180 - (s.h === undefined ? 180 : s.h)) * D2R, [a, b, c, e] = s.box; B.push([s.x || 0, s.y || 0, Math.cos(r), Math.sin(r), (a + c) / 2, (b + e) / 2, (c - a) / 2, (e - b) / 2]); } else if (s.wall && (s.z0 || 0) < 1.5) for (let i = 0; i + 1 < s.wall.length; i++) L.push([...s.wall[i], ...s.wall[i + 1]]); }
    const gap = (x, y) => { let g = 9; for (const q of B) { const px = x - q[0], py = y - q[1], u = Math.abs(px * q[2] + py * q[3] - q[4]) - q[6]; if (u >= g) continue; const v = Math.abs(-px * q[3] + py * q[2] - q[5]) - q[7], e = u > 0 && v > 0 ? Math.hypot(u, v) : Math.max(u, v); if (e < g) g = e; } for (const [ax, ay, bx, by] of L) { const vx = bx - ax, vy = by - ay, k = clamp(((x - ax) * vx + (y - ay) * vy) / (vx * vx + vy * vy || 1), 0, 1), e = Math.hypot(x - ax - vx * k, y - ay - vy * k); if (e < g) g = e; } return g; };
    const clear = (a, b, m = 0.17) => { const n = Math.max(1, Math.ceil(dist(a, b) / 0.08)); for (let i = 1; i < n; i++) if (gap(lerp(a[0], b[0], i / n), lerp(a[1], b[1], i / n)) < m) return false; return true; };
    function round(a, b) {
      const S = 0.12, x0 = Math.min(a[0], b[0]) - 1.1, y0 = Math.min(a[1], b[1]) - 1.1, W = Math.ceil((Math.abs(a[0] - b[0]) + 2.2) / S) + 1, H = Math.ceil((Math.abs(a[1] - b[1]) + 2.2) / S) + 1; if (W * H > 5000) return [b]; const N = W * H, G = new Float32Array(N).fill(-9), C = new Float32Array(N).fill(1e9), P = new Int32Array(N).fill(-1), cell = q => clamp(Math.round((q[1] - y0) / S), 0, H - 1) * W + clamp(Math.round((q[0] - x0) / S), 0, W - 1), at = i => [x0 + (i % W) * S, y0 + Math.floor(i / W) * S], s = cell(a), e = cell(b), open = [s]; C[s] = 0;
      const g = i => { if (G[i] < -8) { const q = at(i); G[i] = inn(q[0], q[1]) ? gap(q[0], q[1]) : -1; } return G[i]; }; let n = 0; while (open.length && n++ < 4000) { let k = 0; for (let i = 1; i < open.length; i++) if (C[open[i]] + dist(at(open[i]), b) * 1.05 < C[open[k]] + dist(at(open[k]), b) * 1.05) k = i; const c = open[k]; open[k] = open[open.length - 1]; open.pop(); if (c === e) break; const x = c % W, y = Math.floor(c / W); for (let j = -1; j <= 1; j++) for (let i = -1; i <= 1; i++) { if (!i && !j) continue; const X = x + i, Y = y + j; if (X < 0 || Y < 0 || X >= W || Y >= H) continue; const m = Y * W + X, r = m === e || dist(at(m), a) < 0.2 ? 0.3 : g(m); if (r < 0.13) continue; const f = C[c] + Math.hypot(i, j) * S * (1 + 2.2 * Math.max(0, 0.34 - r) / 0.34); if (f < C[m] - 1e-6) { if (C[m] > 1e8) open.push(m); C[m] = f; P[m] = c; } } }
      if (P[e] < 0) return [b]; const o = []; for (let i = P[e]; i !== s && i >= 0; i = P[i]) o.unshift(at(i)); o.push([b[0], b[1]]); const out = []; let p = a; for (let i = 0; i < o.length;) { let j = o.length - 1; while (j > i && !clear(p, o[j], 0.19)) j--; out.push(o[j]); p = o[j]; i = j + 1; } return out;
    }
    return { gap, clear, round, inn };
  }
  function net(ways, room) {
    const N = [], id = q => { for (let i = 0; i < N.length; i++) if (dist(N[i].p, q) < 0.07) return i; N.push({ p: [q[0], q[1]], to: [] }); return N.length - 1; }, E = []; for (const w of ways) for (let i = 0; i + 1 < w.pts.length; i++) E.push([id(w.pts[i]), id(w.pts[i + 1]), !!w.staff]);
    const foot = (q, a, b) => { const ux = b[0] - a[0], uy = b[1] - a[1], l = ux * ux + uy * uy || 1e-9, u = clamp(((q[0] - a[0]) * ux + (q[1] - a[1]) * uy) / l, 0, 1); return [a[0] + ux * u, a[1] + uy * u, u]; }; for (let n = 0; n < N.length; n++) for (let e = 0; e < E.length; e++) { const [a, b, own] = E[e]; if (a === n || b === n) continue; const f = foot(N[n].p, N[a].p, N[b].p); if (f[2] > 0 && f[2] < 1 && dist(f, N[n].p) < 0.06) { E[e] = [a, n, own]; E.push([n, b, own]); } }
    for (const [a, b, own] of E) if (a !== b) { const d = dist(N[a].p, N[b].p); N[a].to.push([b, d, own]); N[b].to.push([a, d, own]); }
    // from one place to another: to the nearest line, along the lines, and from there. staff: also along those that are only for people who work here (behind the counter, through the kitchen door)
    function route(from, to, staff) {
      if (!E.length || dist(from, to) < 0.5) return tidy([to], from); const near = q => { let best = null; for (const [a, b, own] of E) { if (own && !staff) continue; const f = foot(q, N[a].p, N[b].p); let d = dist(q, f); if (best && d >= best.d) continue; if (room && d > 0.25 && !room.clear(f, q, 0.10)) d += 1.6; if (!best || d < best.d) best = { d, f: [f[0], f[1]], a, b }; } return best; },      // (rather a line one gets to straight than one behind a counter)
        A = near(from), B = near(to); if (!A || !B) return [to]; if (A.a === B.a && A.b === B.b) return tidy([A.f, B.f, to], from);
      const D = N.map(() => 1e9), was = N.map(() => -1), open = new Set(); for (const n of [A.a, A.b]) { D[n] = dist(A.f, N[n].p); open.add(n); } while (open.size) { let n = -1; for (const i of open) if (n < 0 || D[i] < D[n]) n = i; open.delete(n); for (const [m, d, own] of N[n].to) if ((!own || staff) && D[n] + d < D[m] - 1e-9) { D[m] = D[n] + d; was[m] = n; open.add(m); } }
      const e = D[B.a] + dist(N[B.a].p, B.f) < D[B.b] + dist(N[B.b].p, B.f) ? B.a : B.b; if (D[e] > 1e8) return [to]; const L = []; for (let n = e; n >= 0; n = was[n]) L.unshift(N[n].p); return tidy([A.f, ...L, B.f, to], from);
    }
    // (the lines are free; the first and the last steps, from a seat to the next line, may have to go round something)
    const tidy = (L, from) => { const o = []; let p = from; L.forEach((q, i) => { if (dist(p, q) <= 0.05) return; if (room && (i === 0 || i === L.length - 1) && room.inn(q[0], q[1]) && room.inn(p[0], p[1]) && dist(p, q) < 3.5 && !room.clear(p, q)) o.push(...room.round(p, q)); else o.push([q[0], q[1]]); p = q; }); return o.length ? o : [L[L.length - 1]]; }; return { N, E, route };
  }

  // ----------------------------------------------------------------------------- small things of our own, for hands and tables, where the library has none: [the names it has for them, ours]
  const stuff = c => new THREE.MeshStandardMaterial(Object.assign({ roughness: 0.5 }, c)), lathe = (P, n = 28) => new THREE.LatheGeometry(P.map(q => new THREE.Vector2(q[0], q[1])), n), slab = (w, h, d, x = 0, y = 0, z = 0) => { const g = new THREE.BoxGeometry(w, h, d); g.translate(x, y, z); return g; };
  const join = L => { const g = new THREE.BufferGeometry(), ix = []; let n = 0; for (const q of L) { for (const i of q.index.array) ix.push(i + n); n += q.attributes.position.count; } for (const [k, s] of [['position', 3], ['normal', 3], ['uv', 2]]) { const a = new Float32Array(n * s); let o = 0; for (const q of L) { a.set(q.attributes[k].array, o); o += q.attributes[k].array.length; } g.setAttribute(k, new THREE.BufferAttribute(a, s)); } g.setIndex(ix); return g; };
  // a page of a menu, as it looks from the next table: a title, names with their prices, a paler line under each
  const lines = () => { const c = mkCanvas(128, 256), g = c.getContext('2d'); g.fillStyle = '#efe8d9'; g.fillRect(0, 0, 128, 256); g.fillStyle = '#3b2f27'; g.fillRect(36, 14, 56, 6); for (let i = 0, y = 34; y < 236; i++) { if (i % 6 === 0) { g.globalAlpha = 0.9; g.fillRect(14, y, 34 + i * 7 % 16, 4); y += 11; } else { g.globalAlpha = 0.62; g.fillRect(14, y, 40 + i * 37 % 34, 2.4); g.fillRect(106, y, 9, 2.4); g.globalAlpha = 0.28; g.fillRect(14, y + 5, 58 + i * 53 % 26, 1.6); y += 13; } } const t = new THREE.CanvasTexture(c); t.encoding = THREE.sRGBEncoding; t.anisotropy = 4; return t; };
  const OURS = {
    phone: () => [[slab(0.071, 0.148, 0.0075), stuff({ color: 0x15161a, roughness: 0.25, metalness: 0.4 })], [slab(0.066, 0.142, 0.0008, 0, 0, 0.0040), stuff({ color: 0x0a0c10, roughness: 0.08, emissive: 0x8fb4d8, emissiveIntensity: 0.55 })]],
    laptop: () => [[slab(0.30, 0.012, 0.21, 0, 0.006, 0), stuff({ color: 0xb9bcc0, roughness: 0.35, metalness: 0.6 })], [slab(0.26, 0.001, 0.10, 0, 0.0126, -0.035), stuff({ color: 0x1b1c1f, roughness: 0.7 })], [(() => { const g = slab(0.30, 0.20, 0.006, 0, 0.10, 0); g.rotateX(-0.30); g.translate(0, 0.012, -0.105); return g; })(), stuff({ color: 0xb9bcc0, roughness: 0.35, metalness: 0.6 })], [(() => { const g = slab(0.286, 0.182, 0.001, 0, 0.10, 0.0036); g.rotateX(-0.30); g.translate(0, 0.012, -0.105); return g; })(), stuff({ color: 0x0a0c10, roughness: 0.15, emissive: 0xa9c0d6, emissiveIntensity: 0.65 })]],
    pad: () => [[slab(0.085, 0.13, 0.012), stuff({ color: 0x1c1c1f, roughness: 0.7 })], [slab(0.079, 0.122, 0.002, 0, 0, 0.0066), stuff({ color: 0xf1eee4, roughness: 0.9 })]], pen: () => [[(() => { const g = new THREE.CylinderGeometry(0.0042, 0.0042, 0.135, 10); g.rotateX(Math.PI / 2); g.translate(0, 0, 0.03); return g; })(), stuff({ color: 0x17181c, roughness: 0.3 })]],
    towel: () => [[slab(0.20, 0.030, 0.13, 0, 0.012, 0), stuff({ color: 0xe9e6dd, roughness: 0.95 })]], card: () => { const leaf = (w, h, d, z) => join([1, -1].map(m => { const g = slab(w, h, d, m * w / 2, 0, z); g.rotateY(-m * 0.20); return g; })); return [[leaf(0.152, 0.30, 0.004, 0), stuff({ color: 0x2b211c, roughness: 0.62 })], [leaf(0.146, 0.288, 0.0008, 0.0024), stuff({ map: lines(), roughness: 0.85 })]]; },      // (a menu, open)
   
    plate: () => [[lathe([[0, 0.004], [0.070, 0.004], [0.075, 0], [0.085, 0.004], [0.130, 0.019], [0.131, 0.022], [0.088, 0.010], [0, 0.009]], 40), stuff({ color: 0xf2f0ea, roughness: 0.22 })], ...[[0x8a4a22, 0.044, 0.024, 0.044, 0.018, 0.010], [0x4f7a2a, 0.034, 0.018, 0.040, -0.040, 0.026], [0xd9a441, 0.036, 0.016, 0.030, -0.018, -0.044]].map(([c, a, b, d, x, z]) => [(() => { const g = new THREE.SphereGeometry(1, 14, 9); g.scale(a, b, d); g.translate(x, 0.010, z); return g; })(), stuff({ color: C(c), roughness: 0.6 })])],      // (a meal seen from afar)
    glass: () => [[lathe([[0, 0.006], [0.028, 0.006], [0.030, 0.0], [0.035, 0.118], [0.0335, 0.118], [0.029, 0.010], [0, 0.010]]), stuff({ color: 0xdfe9ec, roughness: 0.05, transparent: true, opacity: 0.32 })], [lathe([[0, 0.011], [0.0285, 0.011], [0.0322, 0.080], [0, 0.080]]), stuff({ color: 0xcfe0e6, roughness: 0.03, transparent: true, opacity: 0.35 })]],
    cup: () => [[lathe([[0, 0.006], [0.026, 0.006], [0.028, 0], [0.040, 0.030], [0.043, 0.080], [0.0405, 0.080], [0.036, 0.030], [0, 0.010]]), stuff({ color: 0xf1eee8, roughness: 0.25 })], [lathe([[0, 0.068], [0.0405, 0.068]]), stuff({ color: 0x4a2a16, roughness: 0.2 })]], tray: () => [[lathe([[0, 0], [0.175, 0], [0.185, 0.016], [0.181, 0.017], [0.172, 0.005], [0, 0.005]], 44), stuff({ color: 0x2a211b, roughness: 0.6 })]],
    fork: () => [[slab(0.008, 0.0022, 0.135, 0, 0, 0.003), STEEL()], [slab(0.022, 0.0022, 0.020, 0, 0, -0.074), STEEL()], ...[-1.5, -0.5, 0.5, 1.5].map(i => [slab(0.0030, 0.0020, 0.032, i * 0.0060, 0, -0.098), STEEL()])], knife: () => [[slab(0.004, 0.012, 0.11, 0, 0, 0.045), STEEL()], [slab(0.0015, 0.018, 0.115, 0, 0, -0.068), STEEL()]], spoon: () => [[slab(0.008, 0.0022, 0.135, 0, 0, 0.003), STEEL()], [(() => { const g = new THREE.SphereGeometry(0.02, 18, 10); g.scale(0.95, 0.22, 1.4); g.translate(0, 0, -0.088); return g; })(), STEEL()]],
    sticks: () => [1, -1].map(s => { const g = new THREE.CylinderGeometry(0.0040, 0.0020, 0.235, 8); g.rotateX(-Math.PI / 2); g.rotateY(s * 0.012); g.translate(s * 0.0045, s * 0.004, -0.030); return [g, stuff({ color: 0x5a3b22, roughness: 0.5 })]; }), cloth: () => [[slab(0.16, 0.028, 0.11, 0, 0.010, 0), stuff({ color: 0xdedbd2, roughness: 0.95 })]]
  };
  let steel = null; const STEEL = () => steel || (steel = stuff({ color: 0xb9bdc2, roughness: 0.24, metalness: 0.92 })), made = {};
  // one more of a thing, in the room R: from its library, else ours. -> { set(matrix), at(x, y, z, h), show(yes), free() }
  const LIB = { fork: 'fork', knife: 'knife', spoon: 'spoon', prongs: 'fork', tray: 'tray' }, _m = new THREE.Matrix4(), _n = new THREE.Matrix4();
  // What does not come with the room itself (dishes, forks) is fetched when it is wanted. -> whether it is there by now
  function stock(R, name) { const room = R.p.room, K = room && room.pack, k = 'prop_' + name; if (!K || !K.with || !room.things) return true; if (K.with[k] || K.made && K.made[name]) return true; if (!PACKS.has(k) || R.asked.has(k)) return false; R.asked.add(k); PACKS.get(k).then(p => { if (K.with[k]) PACKS.drop(k); else K.with[k] = p; room.things.delete(name); const s = room.sets.get(name); if (s && !s.T) room.sets.delete(name); }).catch(() => { }); return false; }
  function thing(R, name) {
    const lib = LIB[name] || (/^(food|tw|hung)_/.test(name) || name === 'menu' ? name : null), q = lib && stock(R, lib) ? R.p.prop(lib) : null; let o = q, own = false; if (!o) { if (!OURS[name]) return null; const g = made[name] || (made[name] = OURS[name]()); o = new THREE.Group(); for (const [a, b] of g) { const m = new THREE.Mesh(a, b); m.receiveShadow = true; if (b.transparent) m.renderOrder = 4; o.add(m); } if (INTERIOR.mirrored) INTERIOR.mirrored(o); R.p.G.add(o); own = true; }
    const lift = yes => { if (t.up !== yes && o.lift) { t.up = yes; o.lift(yes); } }, t = { name, o, own, up: false, set(m) { m.decompose(o.position, o.quaternion, o.scale); lift(true); return t; }, at(x, y, z, h = 180) { lift(false); o.position.set(x, z, -y); o.rotation.set(0, (180 - h) * D2R, 0); return t; }, show(yes) { o.visible = yes; return t; }, free() { if (t.gone) return; t.gone = true; if (own) { if (o.parent) o.parent.remove(o); } else o.free(); R.things.delete(t); } }; R.things.add(t); return t;
  }

  // ----------------------------------------------------------------------------- somebody. x, y: where, z: how high what they are put on is, h: which way they look
  const MIR = new THREE.Matrix4().makeScale(-1, 1, 1);
  class One {
    constructor(R, w, o = {}) {
      const c = this.c = R.crowd.add(); c.who = w; c.room = !R.out; c.on = true; c.born = performance.now(); this.m0 = new THREE.Matrix4(); this.R = R; this.w = w; this.id = ++R.ids; const r = mulberry(this.id * 7919 + R.seed); this.r = r; this.tall = (w.f ? 0.955 : 1.005) + 0.075 * (r() - 0.5); this.role = o.role || null; this.t = r() * 100; this.late = r();
      this.F = c.fig = { v: new Float32Array(48), hip: new THREE.Matrix4(), c: { smile: 0.12 + 0.4 * r(), frame: w.f ? 1 : 0, gait: pick(r, w.f ? ['easy', 'easy', 'brisk', 'graceful'] : ['easy', 'easy', 'brisk']), stance: o.role ? 'relaxed' : pick(r, ['relaxed', 'relaxed', 'relaxed', 'pockets', 'crossed', 'hip']) }, tall: this.tall, off: false, room: w.room || 0, wide: w.wide || 0, U: { uE: { value: { x: w.eye ? w.eye[0] : 0.0306, y: w.eye ? w.eye[1] : 1.645, z: w.eye ? w.eye[2] : 0.109 } } } }; this.F.v[16] = w.joint || 0.176; MANNERS.state(this.F).seed = 1 + Math.floor(r() * 9000);
      this.x = this.y = this.z = this.h = 0; this.v = 0; this.spin = 0; this.how = 'stand'; this.hold = { 1: null, '-1': null }; this.see = null; this.talk = 0; this.mood = 'easy'; this.do = null; this.path = null; this.seat = null; this.stuck = 0; this.dt = 0; R.folk.push(this);
    }
    get at() { return [this.x, this.y]; }
    // a place of the room as they see it: to their right, up, ahead
    from(p) { const a = this.h * D2R, c = Math.cos(a), s = Math.sin(a), x = p[0] - this.x, y = p[1] - this.y; return [x * c - y * s, (p[2] || 0) - this.z, x * s + y * c]; }
    // and back
    to(q) { const a = this.h * D2R, c = Math.cos(a), s = Math.sin(a); return [this.x + q[0] * c + q[2] * s, this.y - q[0] * s + q[2] * c, this.z + q[1]]; }
    face() { return this.to(MANNERS.eyes(this.F)); }
    lie() { const k = this.tall; this.m0.copy(mtx(-this.x, this.z, -this.y, (this.h + 180) * D2R, k, k, k)); this.c.m.copy(this.m0); this.c.m.premultiply(this.R.turn); this.c.y = this.R.up + (this.seat ? 0 : this.z); }
    // ---- on foot. to: [x, y] or a mark; h: which way they look then
    go(to, h, then) { const q = Array.isArray(to) ? to : to.at && to.kind === 'seat' ? to.at : [to.x, to.y]; if (h === undefined && !Array.isArray(to)) h = to.h; this.up(() => { this.path = { L: this.R.route(this.at, q, !!this.role), h, then, i: 0 }; this.how = 'walk'; }); return this; }
    walk(dt) {
      const P = this.path, L = P.L, end = L[L.length - 1], left = dist(this.at, end); if (!P.from) P.from = this.at; const by = () => { const b = L[P.i], a = P.i ? L[P.i - 1] : P.from, ux = b[0] - a[0], uy = b[1] - a[1], l = Math.hypot(ux, uy) || 1, d = dist(this.at, b); return d < 0.28 || d < 0.75 && ((this.x - a[0]) * ux + (this.y - a[1]) * uy) / l > l - 0.05; }; while (P.i < L.length - 1 && by()) P.i++;      // (by: there, or past it: somebody may stand on that very spot)
      const last = P.i === L.length - 1; let q = L[P.i];
      if (!last || left > 0.35) { const a = P.i ? L[P.i - 1] : null; if (a) { const ux = q[0] - a[0], uy = q[1] - a[1], l = Math.hypot(ux, uy) || 1, s = clamp(((this.x - a[0]) * ux + (this.y - a[1]) * uy) / l + 0.45, 0, l); q = [a[0] + ux / l * s, a[1] + uy / l * s]; } }
      let want = Math.atan2(q[0] - this.x, q[1] - this.y) / D2R, top = this.rush || (this.role ? 1.18 : 1.02); if (this.c.fig && this.F.manner && (this.F.manner.what || {}).both) top = 0.95;
      // others in the way: one passes them at arm's length, on the right if there is room on both sides, and of two who go the same way the one farther back (e) falls behind. Where there is no room one waits a moment and squeezes past
      let block = 9, o = null; for (const [ox, oy, r, oh, ov, id] of this.rush ? [] : this.R.about(this)) { const dx = ox - this.x, dy = oy - this.y, d = Math.hypot(dx, dy) || 0.01, c = 0.30 + r; if (d > 1.7) continue; const a = wrap(Math.atan2(dx, dy) / D2R - want); if (Math.abs(a) > 90 || d * Math.abs(Math.sin(a * D2R)) > c - 0.01) continue; if (ov > 0.3 && Math.abs(wrap(oh - want)) < 50) { const e = d * (Math.cos(a * D2R) + Math.cos((Math.atan2(dx, dy) / D2R - oh) * D2R)); if (d < 0.9 && (e > 0.02 || e > -0.02 && this.id > id)) top = Math.min(top, ov * (d < 0.65 ? 0.4 : 1)); continue; } if (dist([ox, oy], end) < c) { if (d < 0.62 && Math.abs(a) < 60) block = Math.min(block, d); continue; } if (!o || d < o.d) o = { d, a, c }; }      // (whoever stands where one wants to go is waited for; and nobody waits who jumps out of a car's way: rush)
      if (o) {
        const room = (q, s) => { const b = (want + q) * D2R; return this.R.solid.gap(this.x + Math.sin(b) * s, this.y + Math.cos(b) * s); }, on = this.past && this.past.t > this.t ? this.past.m : 0; let m = 0, q = 0;
        if (this.stuck < 1.1) for (const c of [o.c, 0.34, 0.24]) { const t = o.d > c ? Math.asin(c / o.d) / D2R : 90, W = { 1: o.a + t, '-1': o.a - t }; m = (on ? [on] : Math.abs(W[1]) < Math.abs(W[-1]) + 14 ? [1, -1] : [-1, 1]).find(k => Math.abs(W[k]) < 80 && room(W[k], 0.2) > 0.16 && room(W[k], 0.45) > 0.16) || 0; if (m) { q = W[m]; if (c < o.c) top = Math.min(top, 0.65); this.past = { m, t: this.t + 0.7 }; break; } }      // (closer by, and slower, where it is narrow; and nobody changes sides while passing)
        if (this.stuck >= 1.1) q = room(35, 0.3) > room(-35, 0.3) ? 35 : -35; else if (!m && o.d < 0.62) block = Math.min(block, o.d); want += q;
      }
      if (block < 0.62) this.stuck += dt; else this.stuck = Math.max(0, this.stuck - dt * 0.5); if (block < 0.62 || this.stuck >= 1.1) top = this.stuck < 1.1 ? 0 : Math.min(top, 0.45);
      const off = wrap(want - this.h), slow = last ? clamp(left / 0.55, 0.16, 1) : 1; const v = top * slow * clamp(Math.cos(off * D2R) * 1.25 - 0.1, 0, 1);
      if (last && left < 0.07) { const d = P.h === undefined ? 0 : wrap(P.h - this.h); this.v = Math.max(0, this.v - dt * 5); if (Math.abs(d) < 3) { this.path = null; this.how = 'stand'; this.v = 0; this.spin = 0; if (P.then) P.then(this); return; } this.turn(d, dt); return; }
      this.v += clamp(v - this.v, -3.2 * dt, 1.9 * dt); this.turn(off, dt, 200); const a = this.h * D2R; this.x += Math.sin(a) * this.v * dt; this.y += Math.cos(a) * this.v * dt; if (last && left < 0.3) { this.x += (end[0] - this.x) * Math.min(1, dt * 2.5); this.y += (end[1] - this.y) * Math.min(1, dt * 2.5); }
    }
    turn(d, dt, most = 170) { const w = clamp(d * 4.5, -most, most); this.spin += clamp(w - this.spin, -700 * dt, 700 * dt); const s = Math.abs(this.spin * dt) > Math.abs(d) ? d : this.spin * dt; this.h += s; }
    // ---- down onto a seat, and up from it
    sit(seat, then, mood) { this.seat = seat; seat.who = this; this.go(seat, wrap(MANNERS.way(seat, 0)[3]), () => { this.how = 'down'; this.u = 0; { const W = MANNERS.way(seat, 0); this.slip = [this.x - W[0], this.y - W[1]]; } this.then = then; this.mood = mood || 'easy'; this.sa = MANNERS.seat(seat, seat.tab, this.tall); this.chair = this.R.chair(seat); this.F.manner.u = undefined; this.F.manner.was = null; }); }
    placed(seat, mood) { this.seat = seat; seat.who = this; this.how = 'sit'; this.mood = mood || 'easy'; this.sa = MANNERS.seat(seat, seat.tab, this.tall); this.x = seat.x; this.y = seat.y; this.z = seat.z; this.h = seat.h; }
    up(then) { if (this.how === 'sit' || this.how === 'down') { if (this.how === 'sit') this.u = 1; this.drop(); this.how = 'rise'; this.then = then; this.chair = this.R.chair(this.seat); this.F.manner.act = null; this.F.doing = null; this.F.manner.eat = 0; this.F.manner.see = null; this.F.manner.u = undefined; this.F.manner.was = null; } else if (this.how === 'rise') this.then = then; else then(); }
    drop() { for (const m of [1, -1]) if (this.hold[m] && this.hold[m].mine) { if (this.hold[m].on) { this.hold[m].on.free(); this.hold[m].on = null; } this.hold[m].free(); this.hold[m] = null; } const M = this.F.manner; M.has[1] = M.has[-1] = null; M.both = null; }
    // ---- something of their own in the hand (seated): fork, glass, phone, menu
    grab(m, name) { const was = this.hold[m]; if (was && was.name === name) return; if (was && was.on) { was.on.free(); was.on = null; } if (was && was.mine) was.free(); this.hold[m] = null; if (name) { const t = thing(this.R, name); if (t) { t.mine = true; this.hold[m] = t; } } MANNERS.hold(this.F, m, name === 'laptop' ? null : name, name === 'card' ? { e: [0.136, -0.06, 0.030] } : undefined); }
    // where what they hold is, in the space of the room
    lay() {
      const M = this.F.manner; for (const m of [1, -1]) { const t = this.hold[m]; if (!t) continue; const two = M.both && (m > 0 || !this.hold[1]); if (M.both && !two) continue; MANNERS.grip(this.F, m, t.how || t.name, _m); _n.copy(this.m0).scale(_s.set(1 / this.tall, 1 / this.tall, 1 / this.tall)); _m.premultiply(_n).premultiply(MIR).multiply(MIR); if (t.turn) _m.multiply(t.turn); t.set(_m); if (t.on) t.on.set(_n.makeTranslation(...t.on.tip).premultiply(_m)); }
    }
    // ---- one step on
    step(dt) {
      this.t += dt; const t = this.t, F = this.F, see = typeof this.see === 'function' ? this.see() : this.see; if (this.do) this.do(dt, this);
      if (this.how === 'walk') this.walk(dt); if (this.how === 'sit') { MANNERS.sit(F, dt, t, this.sa, { mood: this.mood, look: see ? this.from(see) : null, talk: this.talk, smile: this.smile || 0 }); this.place(); return; }
      if (this.how === 'down' || this.how === 'rise') {
        const s = this.seat, T0 = MANNERS.long(s); this.u = clamp(this.u + (this.how === 'down' ? dt : -dt) / T0, 0, 1); const W = MANNERS.settle(F, this.u, s, this.sa, dt, t, { mood: this.mood, look: see ? this.from(see) : null }); const sl = this.how === 'down' && this.slip ? 1 - SM(0, 0.2, this.u) : 0; this.x = W[0] + (sl ? this.slip[0] * sl : 0); this.y = W[1] + (sl ? this.slip[1] * sl : 0); this.z = W[2]; this.h = W[3]; if (this.chair) this.chair.out(W[4]); this.place();
        if (this.how === 'down' && this.u >= 1) { this.how = 'sit'; this.h = s.h; const f = this.then; this.then = null; tell('sit', this); if (f) f(this); } else if (this.how === 'rise' && this.u <= 0) { this.how = 'stand'; this.z = 0; s.who = null; this.seat = null; this.v = this.spin = 0; const f = this.then; this.then = null; if (f) f(this); } return;
      }
      if (this.how === 'stand') { this.v = 0; if (this.want !== undefined) { const d = wrap(this.want - this.h); if (Math.abs(d) < 2) { this.want = undefined; this.spin = 0; } else this.turn(d, dt); } }
      F.look = see ? this.from(see).map(x => x / this.tall) : null; AVATAR.MOVE.step(F, dt, t, { on: this.v > 0.05, v: Math.max(0.05, this.v / this.tall), turn: this.spin * D2R, alone: !!this.path || !!this.role ? false : undefined }); F.v[23] = Math.max(F.v[23], 0.5 * F.c.smile + (this.smile || 0)); if (this.talk) MANNERS.speak(F, t, this.talk); MANNERS.tote(F, dt, t, this.tot || NOTHING, this.how === 'stand' && !this.work ? this.talk : 0); this.place();
    }
    place() { this.lie(); this.lay(); }
    leave() { this.drop(); for (const m of [1, -1]) if (this.hold[m]) { if (this.hold[m].free) this.hold[m].free(); this.hold[m] = null; } if (this.cup) { this.cup.free(); this.cup = null; } if (this.seat) { this.seat.who = null; this.seat = null; } const L = this.R.folk, i = L.indexOf(this); if (i >= 0) L.splice(i, 1); const C = this.R.crowd.list, j = C.indexOf(this.c); if (j >= 0) C.splice(j, 1); this.gone = true; }
  }
  const NOTHING = {}, _s = new THREE.Vector3(); const SORT = { latte: 'cup', mug: 'cup', tea: 'cup', espresso: 'cup', wine_red: 'stem', wine_white: 'stem', cocktail: 'stem' };      // (what is drunk from a cup; all else from a glass)

  // ---- what staff can be told to do (and guests do)
  Object.assign(One.prototype, {
    busy(yes) { this.mine = !!yes; if (yes) { this.work = null; this.do = null; } else if (this.role) this.idle(); return this; },
    look(at) { this.see = at === 'player' ? () => this.R.player() : at || null; return this; },
    // an object of somebody else's into the hands: the right one first, then the left
    carry(o, how, size) {
      if (!o) { for (const m of [1, -1]) this.hold[m] = null; this.tot = NOTHING; return this; } const m = !this.hold[1] ? 1 : -1, b = how ? null : new THREE.Box3().setFromObject(o).getSize(new THREE.Vector3()), k = how || (b.x === 0 ? 'plate' : b.y > 0.075 && Math.max(b.x, b.z) < 0.14 ? 'glass' : Math.max(b.x, b.z) > 0.32 ? 'tray' : b.y < 0.02 && Math.max(b.x, b.z) > 0.18 ? 'card' : 'plate');
      { const M = MANNERS.state(this.F); (M.size || (M.size = {}))[m] = size && size.with ? size : null; } this.hold[m] = { name: k, how: k === 'card' ? 'sheet' : k, o, turn: k === 'card' ? LYING : null, set(q) { q.decompose(o.position, o.quaternion, o.scale); } }; this.tote(); return this;
    },
    tote() { const h = this.hold, n = m => h[m] ? h[m].how && h[m].how !== 'sheet' ? h[m].how : h[m].name : null; this.tot = h[1] || h[-1] ? { right: n(1), left: n(-1) } : NOTHING; },
    // near enough, and turned to it: then f
    reach(p, f) { const q = this.from(p), a = Math.atan2(q[0], q[2]) / D2R; if (Math.abs(a) > 38 && Math.hypot(q[0], q[2]) > 0.12) { this.want = this.h + a; this.do = () => { if (this.want === undefined) { this.do = null; f(); } }; } else f(); },
    put(p, then) {
      const m = this.hold[-1] ? -1 : 1, h = this.hold[m]; if (!h) { if (then) then(null); return this; } const at3 = [p[0], p[1], p[2] === undefined ? 0.75 : p[2]];
      this.reach(at3, () => { this.look(at3); MANNERS.act(this.F, 'set', { m, what: h.how, at: this.from(at3), on: w => { if (w === 'put') { h.o.position.set(at3[0], at3[2], -at3[1]); h.o.rotation.set(0, h.o.rotation.y, 0); this.hold[m] = null; this.tote(); if (then) then(h.o); } else if (w === 'done') this.look(null); } }); }); return this;
    },
    take(o, then, how, size) {
      const at3 = [o.position.x, -o.position.z, o.position.y], m = !this.hold[1] ? 1 : -1; this.reach(at3, () => { this.look(at3); const k = how === 'card' ? 'sheet' : how || 'plate', M = MANNERS.state(this.F); (M.size || (M.size = {}))[m] = size && size.with ? size : null; MANNERS.act(this.F, 'pick', { m, what: k, at: this.from(at3), on: w => { if (w === 'take') { this.carry(o, how, size); if (then) then(o); } else if (w === 'done') this.look(null); } }); }); return this;
    },
    say(text, secs = 0) { const T = secs || clamp(text.length * 0.065, 1, 7); this.talk = 0.9; this.hush = this.t + T; tell('say', this, text, T); return this; },
    note(yes) { for (const [m, n] of [[-1, 'pad'], [1, 'pen']]) { const h = this.hold[m]; if (yes && !h) { const t = thing(this.R, n); t.mine = true; this.hold[m] = t; } else if (!yes && h && h.name === n) { h.free(); this.hold[m] = null; } } this.tote(); return this; },
    nod() { MANNERS.state(this.F).nods = 1; return this; },
    wipe(table, then) { const t = table.t || table, p = [t.x, t.y, t.z]; this.reach(p, () => { const c = thing(this.R, 'cloth'); c.mine = true; if (this.hold[1]) { if (then) then(); return; } this.hold[1] = c; this.look(p); MANNERS.act(this.F, 'rub', { at: this.from(p), on: w => { if (w === 'done') { c.free(); this.hold[1] = null; this.tote(); this.look(null); if (then) then(); } } }); }); return this; },
    home(then) { const s = this.stand; if (!s) { if (then) then(this); return this; } return this.go([s.x, s.y], s.h, () => { if (then) then(this); if (!this.mine) this.idle(); }); },
    idle() { this.work = WORK[this.role] ? new Work(this, WORK[this.role]) : null; }
  });
  const ROUND = new THREE.Matrix4().makeRotationY(Math.PI), SHARP = { fork: [0, 0.006, -0.098], spoon: [0, 0.006, -0.092], sticks: [0, 0.002, -0.136] };      // (what is bitten into is made with the bite away from its front: turned round it faces the mouth. Where the food is on what one eats with)
  const LYING = new THREE.Matrix4().set(1, 0, 0, 0, 0, 0, -1, 0, 0, 1, 0, 0, 0, 0, 0, 1);      // (a menu in the library lies on its back with its top away from who reads it; in a hand it is held up)

  // ----------------------------------------------------------------------------- work at a stand. Each kind of it is a few things done in turn: [how long, what the hands do (t: since when) -> where each is, what is in them, what they look at]
  const table = 0.97, WORK = {
    cook: [
      [9, (o, t) => ({ right: ['knife', [0.05 + 0.05 * Math.sin(t * 0.7), table + 0.018 + 0.030 * Math.abs(Math.sin(t * 9)), 0.42], { dir: [-0.42, -0.34, 0.84] }], left: ['flat', [-0.10 + 0.05 * Math.sin(t * 0.7), table + 0.035, 0.42], { f: [0.55, 0, 0.2] }], see: [-0.02, table, 0.42], down: 0.24 })],
      [7, (o, t) => ({ right: ['spoon', [0.06 + 0.055 * Math.cos(t * 4.2), table + 0.03, 0.45 + 0.055 * Math.sin(t * 4.2)], { dir: [-0.30, -0.86, 0.40] }], left: ['grip', [-0.17, table + 0.05, 0.36]], see: [0.02, table, 0.45], down: 0.24 })],
      [6, (o, t) => ({ right: ['edge', [0.10 + 0.06 * Math.sin(t * 1.9), table + 0.05 + 0.04 * Math.abs(Math.sin(t * 2.6)), 0.40]], left: ['edge', [-0.09 + 0.05 * Math.sin(t * 1.3 + 1), table + 0.05 + 0.03 * Math.abs(Math.sin(t * 2.1 + 1)), 0.38]], see: [0, table, 0.42], down: 0.20 })]
    ],
    barista: [
      [6, (o, t) => ({ right: ['grip', [0.14, table + 0.16, 0.40 + 0.03 * Math.sin(t * 2.2)]], left: ['cup', [-0.06, table + 0.06 + 0.01 * Math.sin(t * 5), 0.36]], see: [0, table + 0.08, 0.38], down: 0.16 })],
      [5, (o, t) => ({ right: ['edge', [0.12 + 0.07 * Math.sin(t * 1.4), table + 0.06 + 0.03 * Math.abs(Math.sin(t * 2.3)), 0.42]], left: ['flat', [-0.16, table + 0.03, 0.33]], see: [0.08, table, 0.42], down: 0.18 })],
      [5, (o, t) => ({ right: ['cloth', [0.06 + 0.13 * Math.sin(t * 3.2), table + 0.012, 0.40 + 0.05 * Math.cos(t * 3.2)]], left: ['flat', [-0.17, table + 0.03, 0.31]], see: [0.05, table, 0.42], down: 0.22 })]
    ],
    bartender: [
      [8, (o, t) => ({ left: ['glass', [-0.055, 1.13, 0.29]], right: ['cloth', [0.030 + 0.012 * Math.cos(t * 6), 1.215 + 0.012 * Math.sin(t * 6), 0.29], { up: [-1, 0, 0] }], see: t % 5 < 3.4 ? [-0.03, 1.18, 0.30] : null, down: 0.15 })],
      [6, (o, t) => ({ right: ['cloth', [0.04 + 0.16 * Math.sin(t * 2.6), table + 0.10, 0.42 + 0.05 * Math.cos(t * 2.6)]], left: ['flat', [-0.19, table + 0.12, 0.32]], see: [0.04, table + 0.1, 0.45], down: 0.2 })],
      [5, (o, t) => ({ right: ['grip', [0.16, table + 0.28, 0.40]], left: ['glass', [-0.02, table + 0.10, 0.38]], see: [0.02, table + 0.15, 0.40], down: 0.2 })]
    ],
    cashier: [[6, (o, t) => { const k = Math.floor(t * 2.6), u = t * 2.6 - k, a = Math.sin(k * 12.9) * 0.05, b = Math.sin(k * 7.7) * 0.035; return { right: ['finger', [0.05 + a, 1.13 + b + 0.02 * Math.sin(Math.PI * u), 0.40]], left: ['flat', [-0.17, table + 0.08, 0.32]], see: [0.05, 1.13, 0.42], down: 0.15 }; }], [7, (o, t) => ({ left: ['flat', [-0.18, table + 0.08, 0.32]], right: ['flat', [0.18, table + 0.08, 0.32]], see: 'line' })]],
    host: [[9, (o, t) => ({ left: ['flat', [-0.15, 1.08, 0.30]], right: ['finger', [0.05 + 0.05 * Math.sin(t * 0.9), 1.10 - 0.02 * Math.sin(t * 0.5), 0.34]], see: [0, 1.08, 0.34], down: 0.2 })], [8, () => ({ left: ['flat', [-0.16, 1.08, 0.29]], see: 'door' })], [6, () => ({ see: 'room' })]],
    server: [[7, () => ({ see: 'room' })], [6, (o, t) => ({ right: ['cloth', [0.05 + 0.12 * Math.sin(t * 2.8), table, 0.38 + 0.05 * Math.cos(t * 2.8)]], left: ['flat', [-0.16, table + 0.03, 0.30]], see: [0.03, table, 0.42], down: 0.25, only: 'counter' })]],
    clerk: [[8, (o, t) => { const u = t * 0.8 % 1, k = SM(0, 0.5, u) - SM(0.6, 1, u); return { right: ['flat', [0.17 - 0.12 * k, 0.93 + 0.05 * Math.sin(Math.PI * k), 0.37]], left: ['flat', [-0.17 + 0.12 * k * (Math.floor(t * 0.8) % 2), 0.93, 0.37]], see: [0, 0.92, 0.40], down: 0.22 }; }], [6, () => ({ see: 'room' })], [5, () => ({ see: 'door' })]]
  };
  class Work {
    constructor(o, L) { this.o = o; this.L = L; this.i = Math.floor(o.r() * L.length); this.t = 0; this.T = L[this.i][0] * (0.6 + 0.8 * o.r()); this.had = {}; }
    step(dt) {
      const o = this.o, F = o.F, M = MANNERS.state(F); if (o.how !== 'stand' || o.want !== undefined) return; this.t += dt; if (this.t > this.T) { this.i = (this.i + 1 + Math.floor(o.r() * (this.L.length - 1))) % this.L.length; this.t = 0; this.T = this.L[this.i][0] * (0.6 + 0.8 * o.r()); } let P = this.L[this.i][1](o, this.t); if (P.only && !(o.stand && o.stand.counter)) P = { see: 'room' };
      for (const [m, w] of [[1, P.right], [-1, P.left]]) {      // (a thing in the hand is a tool of its own; else the hand itself goes there)
        const n = w ? w[0] : null, tool = n && !/^(flat|grip|edge|finger|pen)$/.test(n) ? n : null, h = o.hold[m]; if ((h ? h.name : null) !== tool) { if (h && h.mine) h.free(); o.hold[m] = null; if (tool) { const t = thing(o.R, tool); if (t) { t.mine = true; o.hold[m] = t; if (tool === 'cloth') t.how = 'rag'; } } }
        if (!w) MANNERS.reach(F, m, null); else MANNERS.reach(F, m, w[1], Object.assign({ what: tool ? (tool === 'cloth' ? 'rag' : tool) : n }, w[2]));
      }
      { const w = P.prop, t = this.held; if (t && (!w || t.name !== w.name)) { t.free(); this.held = null; } if (w) { if (!this.held) { const c = this.held = thing(o.R, w.name); if (c && c.o.tint && w.tint) c.o.tint(w.tint); } if (this.held) { const q = o.to(w.at); this.held.at(q[0], q[1], q[2], o.h + w.h); } } }      // (something that hangs from the hand)
      M.bow = P.down || 0; o.gaze = P.see || null; o.see = Array.isArray(P.see) ? () => o.to(P.see) : P.see === 'door' ? () => o.R.doorway() : P.see === 'line' ? () => o.R.first() || o.R.doorway() : P.see === 'room' ? () => o.R.somewhere(o) : null;
    }
    stop() { const o = this.o; if (this.held) { this.held.free(); this.held = null; } for (const m of [1, -1]) { MANNERS.reach(o.F, m, null); const h = o.hold[m]; if (h && h.mine) { h.free(); o.hold[m] = null; } } MANNERS.state(o.F).bow = 0; o.see = null; }
  }

  // ----------------------------------------------------------------------------- people at one table
  class Party {
    constructor(R, T, n) { this.R = R; this.T = T; T.party = this; this.r = mulberry(R.seed + 131 * (R.parties.length + 1) + Math.floor(R.t * 10)); this.seats = R.chosen(T, n); this.L = []; this.phase = 'menu'; this.left = 30; this.chat = { t: 1 + 3 * this.r(), who: null, laugh: 0 }; R.parties.push(this); }
    get all() { return this.L.length > 0 && this.L.every(o => o.how === 'sit'); }
    // everything before them as it is at that moment of the meal; k: how far through it they are (0 to 1)
    go(phase, k = 0) { for (const _ of this.going(phase, k)); }
    * going(phase, k = 0) {      // (the same, one of them after the other)
      this.phase = phase; const r = this.r, LAST = { menu: 35, wait: 45, eat: 130, after: 50, talk: 90 }; this.left = LAST[phase] * (0.7 + 0.7 * r()) * (1 - k); for (const o of this.L.slice()) { if (this.phase === phase && !o.gone) this.set(o, phase, k); yield; }
    }
    // one of them: what is in front of them and in their hands
    set(o, phase, k) {
      const M = this.meal(o), alone = this.L.length === 1; if (o.how !== 'sit') return; if (phase === 'menu') { if (!o.has.menu) { o.has.menu = true; o.grab(1, 'card'); o.mood = 'read'; o.close = 12 + 22 * this.r(); } }
      else if (o.has.menu) { o.has.menu = false; o.grab(1, null); o.mood = 'easy'; } if (phase === 'wait' || phase === 'eat' || phase === 'after' || phase === 'talk') this.lay(o, 'drink', M.drink); if (phase === 'eat') { if (M.dish && o.hold[1] && o.hold[1].name === 'phone') o.grab(1, null); this.lay(o, 'dish', M.dish); o.bites = Math.round((M.dish ? M.dish.bites * 2 : 9) * (1 - k)); o.all = Math.max(1, M.dish ? M.dish.bites * 2 : 9); o.next = 1 + 6 * this.r(); if (M.how && M.how !== 'hand' && !o.hold[1] && o.has.dish) o.grab(1, M.how); this.eaten(o); }
      if (phase === 'after') { this.down(o); if (o.hold[1] && o.hold[1].mine) o.grab(1, null); o.bites = 0; this.eaten(o); } o.sip = 3 + 14 * this.r(); if (alone && phase !== 'menu') { const w = o.alone || (o.alone = !this.T.bare && this.r() < 0.35 ? 'laptop' : this.r() < (this.T.bare ? 0.5 : 0.7) ? 'phone' : 'easy'); if (w === 'laptop' && phase !== 'eat') { this.lay(o, 'laptop', { ours: 'laptop' }); o.mood = 'laptop'; } else if (w === 'phone' && phase !== 'eat') { o.mood = 'phone'; o.grab(1, 'phone'); } }
    }
    // what they ordered: from the card of the place
    meal(o) {
      if (o.meal) return o.meal; if (this.T.bare) return o.meal = { drink: null, dish: null, how: null }; const R = this.R, C = R.card(), r = this.r, light = /cafe|scoop/.test(R.kind), a = C.drink.length ? pick(r, C.drink) : null, b = C.dish.length && (!light || r() < 0.55) ? pick(r, C.dish) : null, eats = b && (/fork|spoon|sticks/.test(b.how) || b.how === 'hand' && b.prop && PACKS.has('prop_' + b.prop + '_bite'));
      return o.meal = { drink: a || (R.real ? null : { ours: 'glass' }), dish: b ? { ...b, bites: eats ? b.bites || 7 : 0 } : R.real || light ? null : { bites: 7, ours: 'plate' }, how: b ? (eats ? b.how : null) : 'fork' };
    }
    lay(o, what, m) {
      if (!m || o.has[what] || (what === 'drink' && o.cup) || !o.sa || !o.sa.plate) return; const s = o.seat, a = o.sa, k = o.tall, z = s.tab ? s.tab.z : s.z + 0.3, P = what === 'drink' ? o.to([0.165 + 0.02 * this.r(), 0, a.plate[1] + 0.10]) : o.to([a.plate[0], 0, a.plate[1]]), t = this.R.dish(m); if (!t) return; if (what === 'laptop') { const q = o.to([0, 0, a.edge + 0.17]); t.at(q[0], q[1], z, o.h); } else { t.turn3 = what === 'drink' ? 34 * this.r() - 10 : 0; t.at(P[0], P[1], z, o.h + 180 + t.turn3); } t.at3 = [P[0], P[1], z]; o.has[what] = t; if (what === 'dish') { o.sa.full = true; this.R.unlay(P); } if (what === 'drink') { const q = o.from(t.at3); o.sa.glass = [q[0], q[2]]; }
    }
    // what belongs on the table just now and has been fetched meanwhile
    spread(o) { const p = this.phase, M = this.meal(o); if (o.how !== 'sit' || o.has.menu) return; if (/wait|eat|after|talk/.test(p)) this.lay(o, 'drink', M.drink); if (p === 'eat' || p === 'after') { this.lay(o, 'dish', M.dish); this.eaten(o); if (p === 'eat' && M.how && M.how !== 'hand' && !o.hold[1] && o.has.dish && o.bites > 0) o.grab(1, M.how); } }
    // one bite: with what is on the fork from the plate to the mouth; or of something in both hands, which is put down again after a few
    bite(o) {
      const m = this.meal(o), d = o.sa.plate, y = (o.sa.top || o.sa.high + 0.3) - o.sa.high, q = o.r() * TAU, R = this.R.lib, b = m.dish && m.dish.prop ? m.dish.prop + '_bite' : null, piece = () => { const t = b && PACKS.has('prop_' + b) && stock(R, b) ? thing(R, b) : null; if (t) t.mine = true; return t; };
      if (m.how !== 'hand') { MANNERS.act(o.F, 'bite', { with: m.how, at: [d[0] + 0.045 * Math.cos(q), y + 0.03, d[1] + 0.045 * Math.sin(q)], on: w => { const h = o.hold[1]; if (o.gone || !h) return; if (w === 'take') { if (h.on) h.on.free(); if (h.on = piece()) h.on.tip = SHARP[m.how]; } else if (w === 'mouth') { if (h.on) { h.on.free(); h.on = null; } o.bites--; this.eaten(o); } } }); return true; }
      if (!o.bit && !stock(R, b)) return false; const T = R.p.room && R.p.room.things && R.p.room.things.get(m.dish.prop), n = T && T.meta && T.meta.pieces || 1, B = R.p.room && R.p.room.things && R.p.room.things.get(b), r = clamp(B && B.box ? (B.box.max.x - B.box.min.x) / 2 - 0.004 : 0.05, 0.03, 0.08);
      MANNERS.act(o.F, 'bite', { with: 'hand', at: [d[0], y + 0.035, d[1]], e: [r, 0, 0.004], on: w => {
        if (o.gone) return; if (w === 'take') { const t = piece(); if (!t) return; t.how = 'burger'; t.turn = ROUND; o.hold[1] = t; const per = Math.max(1, Math.round(o.all / n)); o.bit = { left: Math.min(o.bites, per - (o.all - o.bites) % per), few: 2 + Math.floor(2 * o.r()) }; this.eaten(o); }
        else if (w === 'mouth' && o.bit) { o.bites--; o.bit.left--; o.bit.few--; } else if (w === 'done' && o.bit && (o.bit.few < 1 || o.bit.left < 1 || o.bites < 1)) this.down(o);
      } }); return true;
    }
    // back onto the plate with it
    down(o) { if (!o.bit) return; o.bit = null; MANNERS.hold(o.F, 1, null); const t = o.hold[1]; if (t && t.how === 'burger') { t.free(); o.hold[1] = null; } this.eaten(o); }
    // it gets less on the plate (what is in the hands is not on it)
    eaten(o) { const t = o.has.dish; if (!t || !t.prop || !o.all) return; const k = (o.bites - (o.bit ? o.bit.left : 0)) / o.all, n = t.prop + (k > 0.62 ? '' : k > 0.02 ? '_b' : '_c'); if (t.now === n || n === t.name && !t.now) return; const u = thing(this.R.lib, n); if (!u) return; const h = o.h + 180; u.at(t.at3[0], t.at3[1], t.at3[2], h); u.prop = t.prop; u.at3 = t.at3; u.now = n; t.free(); o.has.dish = u; }
    clear(o) { if (o.sa) o.sa.full = false; for (const k in o.has) if (o.has[k] && o.has[k].free) o.has[k].free(); o.has = {}; }
    step(dt) {
      if (!this.all) return; this.left -= dt; const r = this.r, L = this.L, C = this.chat; C.t -= dt; const eats = this.phase === 'eat';
      if (C.t < 0) {      // whose turn it is to talk; now and then they all laugh; now and then nobody says anything
        const q = r(), free = L.filter(o => !(MANNERS.state(o.F).chew > 0.5) && !o.has.menu); C.laugh = 0; if (L.length > 1 && C.who && q < 0.16) { C.laugh = 1; C.t = 1.4 + 1.8 * r(); C.last = C.who; C.who = null; } else if (L.length > 1 && free.length && q < 0.86) { let w = pick(r, free); if (w === C.who && free.length > 1) w = free.find(o => o !== C.who); C.who = w; C.t = 1.8 + 5.5 * r() * r(); w.to2 = pick(r, L.filter(o => o !== w)); } else { C.who = null; C.t = 1.5 + 4 * r(); }
      }
      for (const o of L) {
        const M = MANNERS.state(o.F), acting = !!M.act, speaks = C.who === o && !o.has.menu; o.talk = speaks && !acting ? 0.85 : 0; if (o.has.menu) { o.close -= dt; if (o.close < 0) { o.has.menu = false; o.grab(1, null); o.mood = 'easy'; } } else if (L.length > 1) o.mood = C.laugh && o.late < 0.85 ? 'laugh' : speaks ? 'talk' : 'listen'; else o.mood = eats ? 'easy' : o.alone || 'easy';
        // where they look: at whoever talks, at each other, at the plate, about the room, at whoever comes in
        o.eye = (o.eye || 0) - dt; if (o.eye < 0) { o.eye = 0.9 + 2.8 * o.r(); const q = o.r(), other = L.length > 1 ? speaks ? (o.r() < 0.75 && o.to2 && !o.to2.gone ? o.to2 : pick(o.r, L.filter(x => x !== o))) : C.who && C.who !== o ? C.who : pick(o.r, L.filter(x => x !== o)) : null; const dish = o.has.dish || o.has.drink; o.see = o.glance > 0 && this.R.new ? () => this.R.new() : o.has.menu ? () => o.to([0.05 * Math.sin(o.t * 0.9), 0.42 - 0.05 * Math.sin(o.t * 0.23), 0.30]) : (o.mood === 'phone' || o.mood === 'laptop') && o.r() < 0.80 ? () => o.to([0, 0.42, (o.sa.edge || 0.3) + (o.mood === 'phone' ? 0.03 : 0.27)]) : other && q < (speaks ? 0.80 : C.who ? 0.88 : 0.62) ? () => other.gone ? null : other.face() : dish && dish.at3 && q < (eats ? 0.92 : C.who ? 0.93 : other ? 0.76 : 0.42) && (o.eye *= 0.55) ? () => dish.at3 : () => this.R.somewhere(o); if (o.glance > 0) o.glance -= 1; }
        // eating and drinking, each at their own pace; nobody bites while they talk
        if (acting || speaks || C.laugh || o.has.menu) continue; if (eats && o.bites > 0) { o.next -= dt; if (o.next < 0 && !(M.chew > 0.6)) { o.next = 4.5 + 7 * o.r(); if (this.bite(o)) continue; } }
        o.sip -= dt; const g = o.has.drink; if (o.sip < 0 && g && g.at3 && o.mood !== 'laptop' && !(M.chew > 0.3)) { o.sip = 14 + 30 * o.r(); const at = o.from(g.at3), z = this.R.size(g.prop, this.meal(o).drink.ours), a = (g.turn3 || 0) * D2R, m = z.with === 'ear' ? 1 : o.hold[1] ? -1 : at[0] > 0 ? 1 : -1; if (o.hold[m] || M.both) continue; MANNERS.act(o.F, 'sip', { ...z, m, dir: z.with === 'ear' ? [-Math.sin(a), 0, -Math.cos(a)] : null, at: [at[0], at[1], at[2]], on: e => { if (e === 'take') { g.how = z.with; o.hold[m] = g; } else if (e === 'put') { o.hold[m] = null; g.at(g.at3[0], g.at3[1], g.at3[2], o.h + 180 + (g.turn3 || 0)); } } }); }
      }
      if ((this.look = (this.look || 0) - dt) < 0) { this.look = 0.6; for (const o of L) this.spread(o); } if (this.left < 0) this.next();
    }
    next() {
      const R = this.R; if (this.L.some(o => MANNERS.state(o.F).act)) return; if (this.phase === 'menu') { if (this.L.some(o => o.has.menu)) return; if (!this.asked) { this.asked = true; if (R.job({ what: 'order', party: this })) return; } if (this.asked === 'busy') return; this.go('wait'); } else if (this.phase === 'wait') { if (!this.brought) { this.brought = true; if (R.job({ what: 'bring', party: this })) return; } if (this.brought === 'busy') return; this.go('eat'); }
      else if (this.phase === 'eat') { if (this.L.some(o => o.bites > 0)) { this.left = 5; return; } this.go('after'); } else this.away();
    }
    // they get up and go, one after the other
    away() { if (this.out) return; this.out = true; this.L.slice().forEach((o, i) => { o.talk = 0; o.see = null; o.grab(1, null); o.do = null; o.late2 = i * 1.1; o.wait(o.late2, () => o.R.exit(o)); }); this.over = true; }
  }
  Object.assign(One.prototype, { wait(s, f) { this.timer = { t: s, f }; return this; } });

  // ----------------------------------------------------------------------------- a room with people in it
  let POOL = null; const TINT = [0x2a4b7c, 0x9c1f24, 0x2f4a3a, 0xe6e2d8, 0x1d1d1f, 0x6f7378, 0x7a3b69, 0x2e6f7a, 0xb8562f, 0x46506b, 0x8c8578, 0x3b3f45];
  // Everybody in the rooms and before them (87_outdoors.js) is one crowd and drawn as one; turn: takes somebody from the space of their place to that of all
  const root = new THREE.Group(); root.scale.x = -1; scene.add(root); const HALL = new Crowd(root, INTERIOR.LAYER === undefined ? undefined : { layers: [0, INTERIOR.LAYER] }), turnOf = G => { G.updateWorldMatrix(true, false); return new THREE.Matrix4().copy(MIR).multiply(G.matrixWorld).multiply(MIR); };
  // Making somebody takes a moment, and nobody is to feel it: whoever is to come waits in line (R.todo), and in each picture there is time for a little of it (MOST ms, for all places together). Nobody is made while one drives past or sits in the train
  const MOST = 1.5; let left = 0; const past = () => typeof LRT !== 'undefined' && LRT.on() || !AFOOT && MODE === 'drive' && Math.hypot(P.v, P.kl || 0) > 2.3, spend = f => { const t = performance.now(); f(); left -= performance.now() - t; }, slice = R => { while (R.todo.length && left > 0) spend(() => { if (R.todo[0].next().done) R.todo.shift(); }); };
  // What is asked about somebody again and again. Only those come in whose clothes are cut already (lots): the street's own people, all of whom are made while the game is loaded. A page that did not wait for that has the tailor make some more, one now and then
  const facts = w => w.fx || (w.fx = { head: w.parts.find(q => /^head/.test(q)), hat: w.parts.some(q => /^hat/.test(q)), top: w.parts.find(q => /^(top|coat)/.test(q)), plain: !w.parts.some(x => /^(coat|hat)/.test(x)) && w.parts.some(x => /^top . (tee|shirt|polo|longtee|henley)/.test(x)) });
  const pool = () => POOL || (POOL = PEOPLE.extras(p => !/workvest|longcoat|hat . hard|mini/.test(p))); let askT = 0, want = null; function more(dt) { if ((askT -= dt) > 0 || !PEOPLE.soon || left <= 0) return; askT = 0.25; if (!want) want = pool().slice(0, 60).concat(...['server', 'cook', 'barista', 'host', 'cashier', 'bartender', 'clerk'].map(k => PEOPLE.crew(k))); want = want.filter(w => !w.lots); if (!want.length) askT = 1e9; for (const w of want.slice(0, 6)) if (left > 0) spend(() => PEOPLE.soon(w)); }
  class Room {
    constructor(p, o = {}) {      // o: { out, up, crowd }: before a place, not in it: drawn with the people of the street
      this.p = p; this.kind = kin(p); this.seed = Math.floor(hashStr(String(p.id || p.name)) * 9e5); this.r = mulberry(this.seed + 17 * hour()); this.out = !!o.out; this.turn = turnOf(p.G); this.up = o.up === undefined ? p.up || 0 : o.up; this.crowd = o.crowd || HALL; this.todo = []; this.quick = 0; this.folk = []; this.things = new Set(); this.ids = 0; this.t = 0; this.parties = []; this.jobs = []; this.asked = new Set(); this.real = !!(p.room && p.room.pack); this.chairs = new Map();
      const M = k => p.marks(k), f = p.room && p.room.front; const set = !this.out && p.poi && typeof SIDEWALK !== 'undefined' && SIDEWALK && SIDEWALK.marks(p); this.solid = stands((p.room && p.room.solid || []).concat(set && set.solid || []), p.room ? p.room.w : 9, p.room ? p.room.d : 12, p.room && p.room.outline); this.net = net(M('way'), this.solid); this.by = new Map(); this.seats = M('seat').map(s => { const q = Object.assign({ at: null }, s, { mark: s, who: null, kept: false }); if (!q.at) { const a = s.h * D2R; q.at = [s.x - Math.sin(a) * 0.1 + Math.cos(a) * 0.5, s.y - Math.cos(a) * 0.1 - Math.sin(a) * 0.5]; } this.by.set(s, q); return q; });
      this.tables = M('table').map(t => { const T = { t, id: t.id, x: t.x, y: t.y, z: t.z, party: null, seats: this.seats.filter(s => s.table === t.id) }; for (const s of T.seats) s.tab = t; return T; }).filter(T => T.seats.length);
      // stools along a bar or a window have no table of their own: each has a piece of it before it, and two that are next to each other may go together
      { const L = this.out ? [] : this.seats.filter(s => !s.tab && s.sort !== 'sofa'); for (const s of L) { const a = s.h * D2R, q = s.plate || [s.x + Math.sin(a) * 0.42, s.y + Math.cos(a) * 0.42], o = M('order').concat(M('table')).map(t => [dist([t.x, t.y], q), t.z]).filter(t => t[1] > s.z + 0.15 && t[1] < s.z + 0.45).sort((x, y) => x[0] - y[0])[0]; s.tab = { kind: 'table', bar: true, x: q[0], y: q[1], z: s.top || (o && o[0] < 6 ? o[1] : s.z + 0.30), w: 0.60, d: 0.40, h: s.h }; } for (const s of L) { if (s.used) continue; s.used = true; const n = L.find(q => !q.used && dist([q.x, q.y], [s.x, s.y]) < 0.95 && Math.abs(wrap(q.h - s.h)) < 40); if (n) n.used = true; this.tables.push({ t: s.tab, bar: true, id: s.table || 'bar', x: s.tab.x, y: s.tab.y, z: s.tab.z, party: null, seats: n ? [s, n] : [s] }); } } this.stands = M('stand'); this.racks = M('rack').filter(q => q.sort !== 'mannequin'); this.mirrors = M('mirror'); this.order = M('order')[0] || null; const I = M('idle'); this.line = I.filter(q => q.role === 'queue').sort((a, b) => (a.n || 0) - (b.n || 0)); this.bars = I.filter(q => q.role === 'bar'); this.spots = I.filter(q => q.role === 'browse'); this.queue = [];
      this.gate = p.gate || { x: f ? (f.door[0] + f.door[1]) / 2 : M('exit')[0] ? M('exit')[0].x : 0, y: f ? 0 : M('exit')[0] ? M('exit')[0].y : 0.5, ux: 1, uy: 0 }; this.door = [this.gate.x, this.gate.y]; this.wall = p.gate && p.gate.t !== undefined ? p.gate.t : f ? f.wall : 0; this.w = p.room ? p.room.w : 9; this.d = p.room ? p.room.d : 12; for (const s of this.stands) s.counter = this.order && dist([s.x, s.y], [this.order.x, this.order.y]) < 2.6;
    }
    // what is ordered here just now: a few kinds of it, so that they are drawn together; only what has come with the page
    card() {
      if (this.menu) return this.menu; const poi = this.p.poi, all = typeof KITCHEN !== 'undefined' && KITCHEN && poi ? KITCHEN.menu(poi).items : [], there = all.filter(i => PACKS.has('prop_food_' + i.food)), K = there.length || this.real ? there : all, r = mulberry(Math.floor(hashStr(this.p.name.replace(' (outside)', '') + 'card') * 1e9)), some = (L, n) => { const o = []; while (L.length && o.length < n) { const i = L.splice(Math.floor(r() * L.length), 1)[0]; if (!o.some(q => q.food === i.food)) o.push(i); } return o.map(i => ({ prop: 'food_' + i.food, food: i.food, how: i.how, bites: i.bites, ours: i.course === 'drink' ? SORT[i.food] || 'glass' : 'plate' })); };
      this.menu = { drink: some(K.filter(i => i.course === 'drink'), 3), dish: some(K.filter(i => i.course !== 'drink' && i.food !== 'cone'), 4) }; if (this.real && !this.menu.drink.length) this.menu.drink = (/cafe|scoop/.test(this.kind) ? ['tw_mug', 'tw_cup', 'tw_water'] : ['tw_water', 'tw_cup']).filter(n => PACKS.has('prop_' + n)).map(n => ({ prop: n, ours: n === 'tw_water' ? 'glass' : 'cup' }));      // (no card or no pictures of its drinks: plain cups and water)
      for (const i of this.menu.drink.concat(this.menu.dish)) stock(this, i.prop); return this.menu;
    }
    get lib() { return this; }      // (the room whose things are used: outside that is the one inside)
    // a copy of something to eat or drink; in a real room only if there is a picture of it
    dish(m) { const t = m.prop ? thing(this, m.prop) || (this.real ? null : thing(this, m.ours)) : thing(this, m.ours); if (t) t.prop = m.prop; return t; }
    unlay(p) { const q = this.p && this.p.room; if (q && q.unlay) q.unlay(p[0], p[1]); }      // (what was laid there from the start makes room for a plate: 53_interior.js)
    // how one drinks from it: with which hold, how high the rim is ...
    size(name, sort) { const T = name && this.real && this.p.room.things.get(name); return T && T.box ? MANNERS.vessel(T.meta || {}, T.box) : { with: sort || 'glass' }; }
    // somebody of those who are about in the streets, in what has been made for them already. No two with the same head
    someone(o = {}) {
      const r = this.r, head = w => facts(w).head, here = new Set(this.folk.map(q => head(q.w))), f = o.f === undefined ? r() < 0.5 : !!o.f;      // (nobody comes in who looks like somebody in the room)
      if (o.role) { const J = (PEOPLE.crew ? PEOPLE.crew(o.role) : []).filter(w => w.lots), K = J.filter(w => !here.has(head(w))), C = K.length ? K : J, n = f => this.folk.filter(q => q.role && !!q.w.f === f).length, E = C.filter(w => n(!!w.f) <= n(!w.f)); if (J.length) return pick(r, E.length ? E : C); }      // (men and women about as many)
     
      const all = pool().filter(w => w.lots), ok = all.filter(w => !here.has(head(w))), hats = this.folk.filter(q => !q.role && facts(q.w).hat), caps = !o.role && hats.length < Math.floor((this.folk.filter(q => !q.role).length + 1) / 10) && r() < 0.5, named = w => w.parts.find(q => /^hat/.test(q)).slice(6), as = o.out ? w => w : w => !facts(w).hat || caps && !hats.some(q => named(q.w) === named(w)) ? w : PEOPLE.hatless ? PEOPLE.hatless(w) : null;      // (indoors one takes the hat off, if there is hair for them without it; one in ten may keep it, and nobody has the same one as somebody else)
      const some = Q => Q.map(as).filter(w => w); let L = some(ok.filter(w => !!w.f === f)); if (!L.length) L = some(ok); if (!L.length) L = some(all); if (!L.length) return null;
      if (o.role) { const q = L.filter(w => facts(w).plain); if (q.length) L = q; }
      // of those who come into question rather one who wears cuts that are in the room already, in other colors: all of a cut is drawn at once
      const cuts = this.cuts || (this.cuts = new Map()), same = w => w.parts.reduce((s, q) => s + (cuts.has(q) ? 1 : 0), 0); L = L.map(w => [same(w) + 1.4 * r(), w]).sort((a, b) => b[0] - a[0]).slice(0, 4).map(q => q[1]);
      const w = pick(r, L), top = facts(w).top; for (const q of w.parts) if (!cuts.has(q)) cuts.set(q, new Set()); const C = {}; if (o.role) { C.top = 0x17181b; C.legs = 0x1c1d21; } else { const T = TINT.filter(c => !cuts.get(top).has(c)); if (T.length && (r() < 0.55 || cuts.get(top).size)) { C.top = pick(r, T); cuts.get(top).add(C.top); } } return PEOPLE.twin(w, q => o.out ? /^thing . 6/.test(q) || !o.alone && /^thing . 5/.test(q) : /^thing . [46]|^specs .* dark/.test(q) || (o.role || !o.alone) && /^thing/.test(q), C);      // (no bags on people who sit, no sunglasses indoors, and headphones only on somebody who is alone)
    }
    add(o) { const w = this.someone(o); return w ? new One(this, w, o) : null; }
    // the seats n people take at a table: opposite each other first
    chosen(T, n) { const S = T.seats.filter(s => !s.who && !s.kept && !this.seats.some(q => q !== s && (q.who || q.kept) && dist([q.x, q.y], [s.x, s.y]) < 0.46)); if (!S.length) return []; const a = pick(this.r, S), L = [a];      // (not where one would sit in the back of somebody at the next table)
      while (L.length < n && L.length < S.length) { let b = null, d0 = 1e9; for (const s of S) if (!L.includes(s)) { const h = Math.abs(Math.abs(wrap(s.h - a.h)) - 180) / 90 + 0.35 * dist([s.x, s.y], [a.x, a.y]); if (h < d0) { d0 = h; b = s; } } L.push(b); } return L; }
    fill() { this.todo.push(this.filling()); }
    all() { while (this.todo.length) if (this.todo[0].next().done) this.todo.shift(); }      // (everybody at once: for tests)
    * filling() {
      if (this.tables.length > 3 && this.p.poi && !/cafe|scoop|grill/.test(this.kind) && this.stands.some(s => s.role === 'host' || s.role === 'cook') && !this.stands.some(s => s.role === 'server')) { const q = this.pass(null); this.stands = this.stands.concat({ kind: 'stand', role: 'server', x: q[0], y: q[1], z: 0, h: q[2] + 180, made: true }); }
      const r = this.r, q = (FULL[this.kind] || [0.5, 0.6, 0.4])[hour()], home = !this.p.poi, T = this.tables.slice().sort(() => r() - 0.5); if (home) return; const RANK = ['host', 'server', 'cashier', 'barista', 'bartender', 'clerk', 'cook'], had = {}; for (const s of this.stands.slice().sort((a, b) => RANK.indexOf(a.role) - RANK.indexOf(b.role) || a.y - b.y)) { if (this.folk.length > 6) break; had[s.role] = (had[s.role] || 0) + 1; if (had[s.role] > 2) continue; if (this.folk.some(o => o.stand && dist([o.stand.x, o.stand.y], [s.x, s.y]) < 0.6)) continue; const o = this.add({ role: s.role }); if (!o) continue; o.stand = s; o.x = s.x; o.y = s.y; o.h = s.h; o.idle(); o.lie(); yield; }
      this.self = !!this.order && !!this.line.length && (/cafe|scoop|grill/.test(this.kind) || !this.stands.some(s => /server|host/.test(s.role))); let some = 0; for (const s of this.seats) if ((s.guest || this.there(/laptop/, s)) && !s.who) { const Q = this.tables.find(T => T.seats.includes(s)); if (Q && !Q.party) some += yield * this.party(Q, 1, s); } const most = Math.max(1, Math.floor(T.length * 0.85)), want = Math.min(T.length - (T.length > 2 ? 2 : 1), Math.round(T.length * q)); for (let i = 0; i < want && i < most && some < 21; i++) { if (T[i].party || T[i].seats.some(s => s.kept)) continue; const n = Math.min(T[i].seats.length, r() < 0.24 ? 1 : r() < 0.72 ? 2 : r() < 0.6 ? 3 : 4); some += yield * this.party(T[i], n); }
      for (let n = 0; n < Math.min(this.line.length, Math.round(q * 3.2 * r())); n++) { const o = this.add(); if (!o) break; const s = n ? this.line[n - 1] : this.order || this.line[0]; o.x = s.x; o.y = s.y; o.h = s.h; o.has = {}; this.queue.push(o); this.waits(o); o.lie(); yield; }
      if (!this.self) for (const b of this.bars) for (let n = 0, m = null; n < (r() < q ? (r() < 0.6 ? 2 : 1) : 0); n++) { const o = this.add(); if (!o) break; const a = b.h * D2R, k = n ? 0.62 : 0; o.x = b.x + Math.cos(a) * k; o.y = b.y - Math.sin(a) * k; o.h = b.h + (n ? -60 : 50); if (m) { m.mate = o; o.mate = m; } m = o; this.linger(o); o.lie(); yield; }
      for (const b of this.spots) if (!this.racks.length && r() < 0.5 * q) { const o = this.add(); if (o) { o.x = b.x; o.y = b.y; o.h = b.h; this.linger(o, true); o.lie(); yield; } }
      if (this.racks.length > 2 && this.tables.length < 3) this.shop = 3 + Math.round(4 * q); if (this.shop) for (let n = 0; n < 2 + Math.round(4 * q * r()); n++) { const o = this.add(); if (!o) break; o.shop = 3 + Math.floor(5 * r()); const s = this.rackFor(o); if (!s) { o.leave(); break; } o.x = s[0]; o.y = s[1]; o.h = s[2]; this.browse(o); o.lie(); yield; }
    }
    // people who sit there already when the room is opened, somewhere in the middle of their meal
    * party(T, n, seat) {
      const P = new Party(this, T, n), r = this.r; if (seat) P.seats = [seat]; for (const s of P.seats) { const o = this.add({ alone: P.seats.length < 2 }); if (!o) break; o.has = {}; o.party = P; P.L.push(o); o.placed(s); o.u = 1; o.lie(); yield; MANNERS.sit(o.F, 0.01, o.t, o.sa, { mood: 'easy' }); yield; } if (!P.L.length) { this.gone(P); return 0; } if (seat) { const o = P.L[0], stub = { free() { } }; if (seat.guest === 'laptop' || this.there(/laptop/, seat)) { const q = this.there(/laptop/, seat); o.alone = 'laptop'; o.has.laptop = stub; if (q) o.sa.laptop = Math.max(o.sa.edge + 0.10, o.from([q.position.x, -q.position.z, 0])[2]); } o.has.drink = stub; P.asked = P.brought = true; P.go('talk'); P.left = 240 + 200 * r(); seat.guest = null; return 1; } const q = r(), light = this.kind === 'cafe' || this.kind === 'scoop'; const phase = light ? (q < 0.35 ? 'eat' : 'after') : q < 0.15 ? 'menu' : q < 0.32 ? 'wait' : q < 0.80 ? 'eat' : 'after'; P.asked = P.brought = phase !== 'menu'; yield * P.going(T.bare ? 'after' : phase, r() * 0.75); return P.L.length;
    }
    gone(P) { for (const s of P.seats || []) if (s && !s.who) s.kept = false; const i = this.parties.indexOf(P); if (i >= 0) this.parties.splice(i, 1); if (P.T.party === P) P.T.party = null; }
    // a place seen from the door: u along it (to the right as seen from the street), v into the room; and back. The door of a corner house may stand on a slant
    gated(u, v) { const g = this.gate; return [g.x + u * g.ux - v * g.uy, g.y + u * g.uy + v * g.ux]; } off(x, y) { const g = this.gate, a = x - g.x, b = y - g.y; return [a * g.ux + b * g.uy, b * g.ux - a * g.uy]; }
    // where one can walk along the street from the door: to each side, how far from the wall and how long it is free of trees, posts and the road -> [{ side, v, len }], the longest first
    get walks() {
      if (this.along) return this.along; const p = this.p, W = [], free = (u, v) => { const [gx, gz] = p.toWorld(...this.gated(u, v)), i = Math.floor(gx / 6), k = Math.floor(gz / 6); if (!onGround(gx, gz) || onRoad(gx, gz) || this.solid.gap(...this.gated(u, v)) < 0.22) return false; for (let a = -1; a <= 1; a++) for (let b = -1; b <= 1; b++) for (const o of OGRID.get((i + a) + ',' + (k + b)) || []) if (Math.hypot(o.x - gx, o.z - gz) < o.r + 0.30) return false; return true; };
      for (const side of [-1, 1]) { let best = null; for (const d of [1.5, 1.9, 1.1, 2.4, 2.9, 3.5, 4.1]) { const v = -this.wall - d; let l = 0.5; while (l < 9 && free(side * l, v)) l += 0.5; if (!best || l > best.len + 0.6) best = { side, v, len: l - 0.5 }; if (l > 8.5) break; } if (best.len > 2.5) W.push(best); } return this.along = W.sort((a, b) => b.len - a.len);
    }
    // ---- new ones come in by the door: from along the street, if nobody sees them appear
    come() {
      const r0 = this.r(); if (this.p.front && this.shop) { if (this.folk.filter(o => !o.role).length >= this.shop) return false; return this.one(o => { o.shop = 2 + Math.floor(5 * this.r()); const s = this.rackFor(o); if (s) o.go([s[0], s[1]], s[2], () => this.browse(o)); else this.exit(o); }); }
      if (this.p.front && this.self) {      // they order at the counter, by themselves or in twos, one behind the other, and then look for a table
        if (this.queue.length > Math.min(2, this.line.length - 1)) return false; const join = o => { const s = this.spot(this.queue.length); this.queue.push(o); o.go([s.x, s.y], s.h, () => this.waits(o)); }; return this.one(join, null, a => { if (r0 < 0.45) this.one(join, a, b => { a.mate = b; b.mate = a; }); });
      }
      const free = this.tables.filter(T => !T.party && T.seats.every(s => !s.who && !s.kept)); if (free.length < 2 || !this.p.front) return false; const r = this.r, T = pick(r, free), n = Math.min(T.seats.length, r() < 0.3 ? 1 : r() < 0.8 ? 2 : 3), L = this.walks.filter(w => !this.seen([...this.gated(w.side * w.len, w.v), 1])); if (!L.length) return false; const w = pick(r, L), side = w.side; const P = new Party(this, T, n); P.phase = 'coming'; this.todo.push(this.coming(P, side, w)); return true;
    }
    * coming(P, side, w) {
      for (const [i, s] of P.seats.entries()) { const o = this.add({ alone: P.seats.length < 2, out: this.out }); if (!o) continue; o.has = {}; o.party = P; P.L.push(o); [o.x, o.y] = this.gated(side * (w.len - 0.9 + i * 0.9), w.v - 0.25 * (i % 2)); o.h = this.toDoor(side); s.who = o; o.way(this.into(side, w.v, s), () => { tell('come', o); this.fresh(o); o.sit(s, () => { if (P.all && P.L.length === P.many) this.begun(P); }); }, i * 1.3); o.lie(); yield; } P.many = P.L.length; if (!P.many) this.gone(P); else if (P.all) this.begun(P);
    }
    // somebody by themselves, from along the street and in at the door: then f
    // the way from one place to another; between the room and the sidewalk before it that is through the door
    route(a, b, staff) { const out = q => this.off(q[0], q[1])[1] < -this.wall / 2, A = out(a), B = out(b); if (this.out || !A && !B) return this.net.route(a, b, staff); if (A && B) return [[b[0], b[1]]]; const i = this.gated(0, 0.6), o = this.gated(0, -this.wall - 0.7); return B ? [...this.net.route(a, i, staff), o, [b[0], b[1]]] : [o, i, ...this.net.route(i, b, staff)]; }
    begun(P) { P.go('menu'); }
    into(side, v) { return [this.gated(side * 0.9, v), this.gated(0, -this.wall - 0.7), this.gated(0, 0.9)]; }      // (from the sidewalk through the door)
    toDoor(side) { return wrap(Math.atan2(-side * this.gate.ux, -side * this.gate.uy) / D2R); }      // (the heading of somebody who comes along the street from that side)
    one(f, after, made) { const L = this.walks.filter(w => after ? w.side === after.side : !this.seen([...this.gated(w.side * w.len, w.v), 1])); if (!L.length) return false; const w = pick(this.r, L), side = w.side, v = w.v + (after ? 0.15 : 0), R = this; this.todo.push((function * () { R.entered(R.add(), f, after, made, w, side, v); })()); return true; }
    entered(o, f, after, made, w, side, v) { if (!o) return; o.has = {}; o.side = side; [o.x, o.y] = this.gated(side * (after ? w.len : w.len - 0.9), v); o.h = this.toDoor(side); o.way([this.gated(side * 0.9, v), this.gated(0, -this.wall - 0.7), this.gated(0, 0.9)], () => { tell('come', o); this.fresh(o); f(o); }); o.lie(); if (made) made(o); }
    exit(o) {
      const w = this.walks.length ? pick(this.r, this.walks) : { side: 1, v: -this.wall - 1.2, len: 1 }, side = w.side; if (o.party) { o.party.clear(o); } o.go(this.gated(0, 0.95), undefined, () => o.way(this.p.front ? [this.gated(0, -this.wall - 0.7), this.gated(side * 0.8, w.v), this.gated(side * w.len, w.v)] : [this.door], () => this.vanish(o)));
    }
    // (whoever is being looked at does not vanish: they stop there with their phone until nobody looks)
    vanish(o) {
      tell('leave', o); const P = o.party; if (P) { P.L.splice(P.L.indexOf(o), 1); o.party = null; if (!P.L.length) this.gone(P); } const bye = () => { if (this.p.front && this.seen([o.x, o.y, 1])) { if (!o.hold[1] && !o.cup) { const t = thing(this, 'phone'); if (t) { t.mine = true; o.hold[1] = t; o.tote(); o.see = () => o.to([0.05, 1.22, 0.30]); } } o.wait(1 + this.r(), bye); } else o.leave(); }; bye();
    }
    seen(p) { const [gx, gz, up] = this.p.toWorld(p[0], p[1], p[2] || 0), v = _v3.set(-gx, up, gz), d = v.distanceTo(camera.position); if (d > 45) return false; v.project(camera); return v.z < 1 && Math.abs(v.x) < 1.15 && Math.abs(v.y) < 1.3; }
    // somebody new in the room: a few heads turn
    fresh(o) { this.newcomer = o; this.newT = 3.5; for (const q of this.folk) if (q !== o && q.how === 'sit' && q.r() < 0.55) { q.glance = 1; q.eye = 0.2 + 1.2 * q.r(); } }
    new() { const o = this.newcomer; return this.newT > 0 && o ? o === 'player' ? this.player() : o.gone ? null : o.face() : null; }
    // ---- the queue: the first one orders, then goes; the others move up
    // where the i-th of them stands. Is the player at the counter (held), they stay in the line
    spot(i) { if (!this.held && !i || !this.line.length) return this.order || this.line[0]; return this.line[Math.min(this.held ? i : i - 1, this.line.length - 1)]; }
    front(yes) {
      const at = this.order; if (!at) return true; if (!yes) { if (this.held) { this.held = false; this.moveUp(); } return true; } if (!this.held) { const o = this.queue[0]; if (o && o.how !== 'walk' && dist(o.at, [at.x, at.y]) < 0.6) { this.held = true; o.timer = null; this.served(o); } else { this.held = true; this.moveUp(); } } return !this.folk.some(o => !o.role && dist(o.at, [at.x, at.y]) < 0.6);
    }
    waits(o) { const i = this.queue.indexOf(o); if (!i && !this.held) { o.see = () => this.server() || [this.order ? this.order.x : o.x, o.y + 2, 1.5]; o.wait(9 + 12 * this.r(), () => this.served(o)); o.talk = 0; } else { o.see = this.r() < 0.5 ? () => this.somewhere(o) : () => o.to([0, 1.7, 3]); } }
    // Having ordered they make room for the next one. The cup comes over the counter: there, or a few steps on where one waits for it (idle 'bar'); then they look for a table, or go
    served(o) {
      if (this.queue[0] !== o) return; this.queue.shift(); this.moveUp(); o.see = null; if (!this.self) { this.away(o); return; } const b = this.bars[0], late = this.folk.filter(q => q.waits).length; o.waits = true; if (!b) { this.hand(o, this.order); return; } const a = b.h * D2R;
      o.go([b.x - Math.sin(a) * 0.62 * late, b.y - Math.cos(a) * 0.62 * late], b.h, () => { o.see = () => this.server() || o.to([0, 1.4, 2]); const turn = () => { if (this.folk.some(q => q !== o && q.waits && q.first)) { o.wait(1.5, turn); return; } o.first = true; o.go([b.x, b.y], b.h, () => o.wait(3 + 5 * this.r(), () => this.hand(o, b))); }; o.wait(2 + 4 * this.r(), turn); });
    }
    hand(o, m) {
      const z = this.order.z || 1.05, i = this.card().drink.length ? pick(this.r, this.card().drink) : { ours: 'cup' }, a = o.h * D2R, at = m.at || [o.x + Math.sin(a) * 0.62, o.y + Math.cos(a) * 0.62], q = [lerp(o.x, at[0], 0.80) + Math.cos(a) * 0.10, lerp(o.y, at[1], 0.80) - Math.sin(a) * 0.10], t = i.prop || !this.real ? this.dish(i) : null; o.waits = o.first = false; if (!t) { this.away(o); return; }
      o.cup = t; o.meal = { drink: i, dish: null, how: null }; t.at(q[0], q[1], z, o.h); const w = this.folk.filter(s => /cashier|barista/.test(s.role || '')).sort((x, y) => dist(x.at, o.at) - dist(y.at, o.at))[0]; if (w) { w.nod(); w.say('Here you go', 1.2); } const v = this.size(i.prop, i.ours); o.take(t.o, () => o.wait(0.7, () => { o.nod(); this.away(o); }), v.with, v);
    }
    away(o) {
      const T = this.tables.filter(T => !T.party && T.seats.every(s => !s.who && !s.kept)), m = o.mate && !o.mate.gone && o.mate.party && o.mate.party.keep ? o.mate.party : null; if (!m && !(T.length > 2 && (o.mate || this.r() < 0.6))) { this.exit(o); return; }
      const W = o.mate && !m ? T.filter(t => t.seats.length > 1) : T, P = m || new Party(this, pick(this.r, W.length ? W : T), o.mate ? 2 : 1); P.keep = !m && P.seats[1]; if (P.keep) P.keep.kept = true; P.L.push(o); o.party = P; const s = m ? P.seats[1] : P.seats[0], down = () => { s.kept = false; o.sit(s, () => { P.asked = P.brought = true; P.go('after'); P.left = 60 + 60 * this.r(); }); }; if (!o.cup) { down(); return; }
      s.who = o; o.go(s.at, undefined, () => { const a = s.h * D2R, d = MANNERS.seat(s, s.tab, o.tall), c = [s.x + Math.cos(a) * 0.17 + Math.sin(a) * (d.plate[1] + 0.08), s.y - Math.sin(a) * 0.17 + Math.cos(a) * (d.plate[1] + 0.08), s.tab.z], t = o.cup, near = Math.hypot(c[0] - o.x, c[1] - o.y) < 0.95, set = () => { t.at(c[0], c[1], c[2], s.h); t.at3 = c; o.has.drink = t; o.cup = null; }; if (near) o.put(c, () => { set(); o.wait(0.5, down); }); else { o.carry(null); set(); down(); } });
    }
    moveUp() { this.queue.forEach((q, i) => { const s = this.spot(i); if (dist(q.at, [s.x, s.y]) < 0.2 && q.how === 'stand') { this.waits(q); return; } q.wait(0.6 + 0.7 * i + 0.4 * this.r(), () => q.go([s.x, s.y], s.h, () => this.waits(q))); }); }
    first() { const o = this.queue[0]; return o ? o.face() : null; } server() { const o = this.folk.find(q => /cashier|barista/.test(q.role || '')); return o ? o.face() : null; }
    // ---- somebody who stands about with a glass in the hand, by themselves or with somebody; or looks at something (looks)
    linger(o, looks) {
      const r = o.r, C = this.card().drink, i = C.length ? pick(this.r, C) : { ours: 'glass' }, t = looks || !i.prop && this.real ? null : this.dish(i), z = this.size(i.prop, i.ours), sort = z.with; if (t) { t.mine = true; o.carry(t.o, sort, z); o.hold[1] = Object.assign(t, { how: sort }); o.tote(); } o.stays = 60 + 150 * r(); let sip = 3 + 12 * r(), turn = 2 * r();
      o.do = dt => {
        if (o.how !== 'stand') return; const M = MANNERS.state(o.F), m = o.mate && !o.mate.gone && o.mate.how === 'stand' ? o.mate : null; if ((turn -= dt) < 0) { turn = 1.6 + 4 * r(); o.talk = m && !m.talk && r() < 0.55 ? 0.8 : 0; o.see = m && (o.talk || r() < 0.75) ? () => m.gone ? null : m.face() : looks && r() < 0.7 ? () => o.to([0, 1.7, 2.2]) : () => this.somewhere(o); }
        if (t && !M.act && !o.talk && (sip -= dt) < 0) { sip = 9 + 20 * r(); MANNERS.act(o.F, 'sip', { with: sort }); } if ((o.stays -= dt) < 0 && !M.act && !(m && m.stays > 8)) { o.do = null; o.talk = 0; o.see = null; if (t) { o.carry(null); t.free(); } this.exit(o); }
      };
    }
    // ---- in a store: from rack to rack, to the mirror, to the counter, out
    rackFor(o) { const L = this.racks.filter(q => q.id !== this.taken && !this.folk.some(p => p !== o && p.rack === q)); if (!L.length) return null; const q = pick(this.r, L), a = q.h * D2R, k = q.sort === 'table' ? 0.62 : 0.60, u = (this.r() - 0.5) * 0.5 * (q.w || 1); o.rack = q; return [q.x - Math.sin(a) * k + Math.cos(a) * u, q.y - Math.cos(a) * k - Math.sin(a) * u, q.h]; }
    browse(o) {
      const q = o.rack, r = this.r, L = q.sort === 'rail' ? (q.holds || []).map(n => 'hung_' + String(Array.isArray(n) ? n[0] : n).replace(/^(hung|ware)_/, '').replace(/_.*$/, '')).filter(n => PACKS.has('prop_' + n)) : [], one = L.length ? pick(r, L) : null, tint = pick(r, [0x2f4a5c, 0x8c3a34, 0xcdbfa6, 0x46543c, 0x23252b, 0xb58a4c, 0xe5dfd2]); if (one) stock(this, one);
      o.work = new Work(o, (one ? [[6, (o, t) => { const k = Math.sin(t * 0.8), z = 1.47 + 0.015 * Math.sin(t * 1.7); return { right: ['grip', [0.10, z, 0.37]], left: ['edge', [-0.13 + 0.02 * k, z - 0.42, 0.37]], see: [0.04 + 0.08 * k, z - 0.32, 0.45], down: 0.04, prop: { name: one, at: [0.10, z - 0.01, 0.41], h: 180 + 24 * k, tint } }; }]] : []).concat([[7, (o, t) => { const z = q.sort === 'rail' ? Math.min(1.45, (q.z || 1.3) - 0.06) : clamp(q.z || 0.9, 0.75, 1.4), s = Math.sin(t * 1.1), c = Math.sin(t * 1.7 + 1); return { right: ['edge', [0.12 + 0.10 * s, z + 0.01 * c, 0.40]], left: ['edge', [-0.12 + 0.08 * c, z + 0.01 * s, 0.38]], see: [0.10 * s, z - 0.12, 0.45], down: z < 1 ? 0.2 : 0 }; }], [3, () => ({ see: 'room' })]]));
      o.wait(8 + 15 * r(), () => { o.work.stop(); o.work = null; if (--o.shop < 0) { o.rack = null; this.exit(o); return; } const m = this.mirrors[0]; if (m && r() < 0.22) { o.rack = null; const a = m.h * D2R; o.go([m.x + Math.sin(a) * 1.15, m.y + Math.cos(a) * 1.15], wrap(m.h + 180), () => { o.see = () => o.to([0, 1.4, 2.2]); let n = 0; const turn = () => { if (n++ > 3) { o.see = null; const s = this.rackFor(o); if (s) o.go([s[0], s[1]], s[2], () => this.browse(o)); else this.exit(o); return; } o.want = wrap(m.h + 180) + [35, -40, 160, 0][n - 1]; o.wait(1.8 + r(), turn); }; turn(); }); return; } const s = this.rackFor(o); if (s) o.go([s[0], s[1]], s[2], () => this.browse(o)); else this.exit(o); });
    }
    // ---- the waiter's round: an order taken, plates brought. Whoever has been asked for by somebody else is left alone
    job(j) { if (!this.folk.some(o => o.role === 'server' || o.role === 'host')) return false; if (this.jobs.length > 3) return false; this.jobs.push(j); j.party[j.what === 'order' ? 'asked' : 'brought'] = 'busy'; return true; }
    serve() {
      const s = this.folk.find(o => o.role === 'server' && !o.mine && !o.on2 && o.how === 'stand' && !o.path); if (!s || !this.jobs.length) return; const j = this.jobs.shift(), P = j.party, T = P.T, by = P.R.side(T), done = () => { s.on2 = false; s.see = null; s.home(); }; if (P.out || !P.all) return; s.on2 = true; if (s.work) { s.work.stop(); s.work = null; } const see = () => { const o = P.L[Math.floor(s.t / 1.7) % P.L.length]; return o && !o.gone ? o.face() : null; };
      if (j.what === 'order') s.go(by, by[2], () => { s.see = see; s.talk = 0.8; s.hush = s.t + 1.6; s.wait(1.8, () => { s.note(true); for (const o of P.L) o.see = () => s.face(); s.wait(5 + 3 * this.r(), () => { s.note(false); s.nod(); P.asked = true; P.left = 0; done(); }); }); });
      else { const from = this.pass(s); s.go(from, from[2], () => s.wait(1.4, () => { const A = P.L.slice(0, 2).map(o => { const m = P.meal(o).dish, t = m && this.dish(m); if (t) { t.whose = o; s.carry(t.o, 'plate'); } return t; }).filter(t => t); s.go(by, by[2], () => { s.see = see; const lay = () => { const t = A.pop(); if (!t) { P.brought = true; P.go('eat'); s.nod(); done(); return; } const o = t.whose, d = o.to([o.sa.plate[0], 0, o.sa.plate[1]]); d[2] = T.z; this.unlay(d); s.put(d, () => { t.at(d[0], d[1], d[2], o.h + 180); t.at3 = d; o.has.dish = t; s.wait(0.9, lay); }); }; lay(); }); })); }
    }
    side(T) {      // (where a waiter stands at a table: beside it, clear of the chairs, and where they get to freely)
      if (T.by) return T.by; const L = [], t = T.t, R0 = (t.r || Math.max(t.w, t.d) / 2) + 0.40; for (let i = 0; i < 16; i++) { const a = i / 16 * TAU, x = t.x + Math.sin(a) * R0, y = t.y + Math.cos(a) * R0; if (!this.solid.inn(x, y) || !this.out && y < 0.35 && !this.p.gate) continue; let c = 0; for (const s of this.seats) c += Math.max(0, 0.62 - dist([x, y], [s.x, s.y])) * 6; for (const o of this.tables) if (o !== T) c += Math.max(0, 0.75 - dist([x, y], [o.x, o.y])) * 6; const g = this.solid.gap(x, y); if (g < 0.16) continue; c += 3 * Math.max(0, 0.32 - g); L.push([c, x, y, (a / D2R + 180) % 360]); }
      const from = this.gated(0, this.out ? -this.wall - 0.8 : 1.2), ok = q => { let p = from; for (const n of this.net.route(from, [q[1], q[2]], true)) { if (!this.solid.clear(p, n, 0.09)) return false; p = n; } return true; }; L.sort((a, b) => a[0] - b[0]); for (const q of L.slice(0, 8)) if (ok(q)) return T.by = q.slice(1);
      const s = T.seats[0]; return T.by = s ? [s.at[0], s.at[1], Math.atan2(t.x - s.at[0], t.y - s.at[1]) / D2R] : [t.x, t.y - R0, 0];
    }
    // where plates are handed out: a free spot beside the ways that is near to those who cook. Also where a waiter stands who has no place of their own
    pass(s) {
      if (s && s.stand && !s.stand.made) return [s.stand.x, s.stand.y, s.stand.h]; if (this.hatch) return this.hatch; const c = this.stands.filter(q => /cook|bartender/.test(q.role)); let best = null; const N = this.net.N; for (const [a, b, own] of this.net.E) { if (own) continue; const p = N[a].p, q = N[b].p, l = dist(p, q), n = Math.max(1, Math.round(l / 0.4)); for (let i = 0; i <= n; i++) for (const k of [0.45, -0.45]) { const x = lerp(p[0], q[0], i / n) + (q[1] - p[1]) / (l || 1) * k, y = lerp(p[1], q[1], i / n) - (q[0] - p[0]) / (l || 1) * k; if (y < 1.5) continue; let e = 9; for (const t of c) e = Math.min(e, Math.abs(dist([x, y], [t.x, t.y]) - 1.5)); if (best && e >= best[0]) continue; for (const t of this.seats) e += 2 * Math.max(0, 0.9 - dist([x, y], t.at)); if (best && e >= best[0] || this.solid.gap(x, y) < 0.24) continue; best = [e, x, y]; } }
      if (!best) return this.hatch = [...this.gated(0, 1.5), 180]; const t = c.slice().sort((x, y) => dist([x.x, x.y], best.slice(1)) - dist([y.x, y.y], best.slice(1)))[0]; return this.hatch = [best[1], best[2], t ? Math.atan2(t.x - best[1], t.y - best[2]) / D2R : 180];
    }
    // ---- where to look, and whom to go round
    doorway() { return [...this.gated(0, 0.4), 1.55]; } somewhere(o) { if (!o.spot || (o.spotT = (o.spotT || 0) - 1) < 0) { o.spotT = 90 + 200 * o.r(); const L = this.folk.filter(q => q !== o), q = o.r(), near = this.inside() && AFOOT ? dist(o.at, this.player()) : 99; if (o.r() < (near < 3 ? 0.40 : near < 6 ? 0.15 : 0)) o.spot = () => this.inside() ? this.player() : this.doorway(); else if (q < 0.5 && L.length) { const w = pick(o.r, L); o.spot = () => w.gone ? this.doorway() : w.face(); } else { const x = (o.r() - 0.5) * this.w * 0.9, y = o.r() * this.d, z = 0.8 + 1.2 * o.r(); o.spot = () => [x, y, z]; } } return o.spot(); }
    inside() { return INSIDE.at === this.p; } player() { const [x, y] = this.p.toRoom(P.x, P.z); return [x, y, typeof SEATED !== 'undefined' && SEATED && SEATED.state ? 1.18 : 1.62]; }
    about(o) { const L = []; for (const q of this.folk) if (q !== o && q.how !== 'sit') L.push([q.x, q.y, 0.16, q.h, q.how === 'walk' ? q.v : 0, q.id]); if (AFOOT) { const [x, y] = this.p.toRoom(P.x, P.z); L.push([x, y, 0.22, 0, 0]); } return L; }
    // a thing of that name that stands before a seat from the start
    there(name, s) { const S = this.p.room && this.p.room.sets, q = s.plate || [s.x, s.y]; if (!S || !this.p.room.near) return null; for (const n of S.keys()) if (name.test(n)) { const c = this.p.room.near(n, q[0], q[1]); if (c && Math.hypot(c.position.x - q[0], -c.position.z - q[1]) < 0.45) return c; } return null; }
    // the chair somebody sits down on, so that it can be drawn back
    chair(s) { if (this.chairs.has(s)) return this.chairs.get(s); let c = null; const S = this.p.room && this.p.room.sets; if (S && s.sort === 'chair' && this.p.room.near) for (const n of S.keys()) if (/^(chair|armchair)/.test(n)) { const q = this.p.room.near(n, s.x, s.y); if (!q) continue; const d = Math.hypot(q.position.x - s.x, -q.position.z - s.y); if (d < 0.3 && (!c || d < c.d)) c = { d, q }; } if (c) { const q = c.q, x = q.position.x, z = q.position.z, a = s.h * D2R; c.out = k => { q.position.x = x - Math.sin(a) * k; q.position.z = z + Math.cos(a) * k; }; } this.chairs.set(s, c); return c; }
    update(dt) {
      slice(this); if ((this.farT = (this.farT || 0) - dt) < 0) { this.farT = 0.3; const q = this.p.G.worldToLocal(_v3.copy(camera.position)); for (const t of this.things) if (t.own) t.o.visible = t.o.position.distanceToSquared(q) < 170; }      // (small things of our own: a mesh each, so only from near by)
      this.t += dt; this.newT = (this.newT || 0) - dt; const inn = this.inside(); if (inn && !this.was) { this.fresh('player'); } this.was = inn;
      if (inn && AFOOT && (this.byT = (this.byT || 0) - dt) < 0) {      // whoever the player comes close to looks up, once
        this.byT = 0.7; const p = this.player(); let b = null, d0 = 1.6; for (const o of this.folk) { const d = dist(o.at, p); if (d < d0 && !(o.met > this.t)) { d0 = d; b = o; } } if (b && this.r() < 0.6) { b.met = this.t + 30; this.newcomer = 'player'; this.newT = 2.2; b.glance = 1; b.eye = 0; }
      }
      for (const o of this.folk.slice()) {
        if (o.gone) continue; const c = o.c, far = c.d === undefined ? 9 : c.d, gap = c.d !== undefined && !c.near ? (o.how === 'walk' ? 0.1 : 0.4) : far < 7 ? 0 : far < 15 ? 0.03 : far < 28 ? 0.06 : 0.12;      // (whoever is far off, or not in the picture, moves on in larger steps)
        o.dt += dt; if (o.hush && o.t > o.hush) { o.hush = 0; o.talk = 0; } if (o.timer && o.how !== 'walk' && (o.timer.t -= dt) <= 0) { const f = o.timer.f; o.timer = null; f(); if (o.gone) continue; } if (o.dt < gap) continue; const d = Math.min(o.dt, 0.1); o.dt = 0;
        if (o.work && !o.mine) o.work.step(d); o.step(d); if (o.how === 'walk' && this.p.door && o.y < 4) { const [u, v] = this.off(o.x, o.y); if (v < 1.3 && v > -this.wall - 1.3 && Math.abs(u) < 0.8) this.p.door(true); }
      }
      for (const P of this.parties.slice()) P.step(dt); this.serve(); if ((this.nextT = (this.nextT === undefined ? 25 : this.nextT) - dt) < 0) { this.nextT = this.quick-- > 0 ? 2 + 5 * this.r() : 18 + 40 * this.r(); const want = (FULL[this.kind] || [0.5, 0.6, 0.4])[hour()]; if (this.p.poi && this.todo.length < 2 && (this.shop || this.parties.length < this.tables.length * want + 0.5)) this.come(); }
    }
    frame() { const on = this.p.G.visible; for (const o of this.folk) o.c.on = on; }
    free() { for (const o of this.folk.slice()) o.leave(); for (const t of [...this.things]) t.free(); this.todo.length = 0; }
  }
  Object.assign(One.prototype, { way(L, then, late = 0) { const go = () => { this.path = { L, then, i: 0 }; this.how = 'walk'; }; if (late) this.wait(late, go); else go(); return this; } });
  const _v3 = new THREE.Vector3();

  // ----------------------------------------------------------------------------- the soft shadows people throw on floor, seats and tables (INTERIOR.shade): of the eight nearest three pieces each
  const CAP = new Float32Array(24 * 8);
  function shades(R) {
    if (!INTERIOR || !INTERIOR.shade) return; let n = 0; const cap = (a, b, r, k) => { if (n > 23) return; const i = n++ * 8; CAP[i] = a[0]; CAP[i + 1] = a[2]; CAP[i + 2] = -a[1]; CAP[i + 3] = r; CAP[i + 4] = b[0]; CAP[i + 5] = b[2]; CAP[i + 6] = -b[1]; CAP[i + 7] = k; }; if (!R) { INTERIOR.shade(CAP, 0); return; }
    if (R.inside() && AFOOT) { const [x, y] = R.p.toRoom(P.x, P.z); cap([x, y, 0.06], [x, y, 0.85], 0.13, 0.9); cap([x, y, 0.9], [x, y, 1.4], 0.18, 0.8); }
    const L = R.folk.slice().sort((a, b) => (a.c.d || 99) - (b.c.d || 99)); for (const o of L) { if (n > 21) break; if (o.how === 'sit' || (o.u || 0) > 0.7 && o.how !== 'stand' && o.how !== 'walk') { const k = o.tall; cap(o.to([0, 0.12, 0.02]), o.to([0, 0.55 * k, 0.04]), 0.16, 0.9); cap(o.to([0, 0.10, 0.10]), o.to([0, 0.10, 0.42 * k]), 0.13, 0.9); cap(o.to([0, 0.03 - o.z + 0.05, 0.38]), o.to([0, 0.02, 0.42]), 0.10, 0.8); } else { cap(o.to([0, 0.06, 0]), o.to([0, 0.85, 0]), 0.13, 0.9); cap(o.to([0, 0.9, 0]), o.to([0, 1.4, 0]), 0.17, 0.8); } }
    INTERIOR.shade(CAP, n);
  }

  // ----------------------------------------------------------------------------- the whole
  const here = () => INSIDE.at ? ROOMS.get(INSIDE.at) : null, nearest = () => { let b = null, d = 1e9; for (const R of ROOMS.values()) { const e = R.p.off === undefined ? 0 : R.p.off; if (e < d) { d = e; b = R; } } return here() || b; }, safe = (R, f) => { try { f(); } catch (e) { console.error('The people in ' + R.p.name + ' have been sent home', e); try { R.free(); } catch (g) { } ROOMS.delete(R.p); } };
  const COMING = new Set(), fill = p => { if (!ROOMS.has(p) && p.G) COMING.add(p); }, open = p => { COMING.delete(p); if (ROOMS.has(p) || !p.G) return; const R = new Room(p); ROOMS.set(p, R); safe(R, () => R.fill()); }, empty = p => { COMING.delete(p); const R = ROOMS.get(p); if (!R) return; ROOMS.delete(p); safe(R, () => R.free()); }; INSIDE.on('open', p => GUESTS.fill(p)); INSIDE.on('close', p => GUESTS.empty(p));
  const seatOf = s => { for (const R of ROOMS.values()) { const q = R.by.get(s) || (R.seats.includes(s) ? s : null); if (q) return q; } return null; };
  return {
    on, fill, empty, rooms: ROOMS, get list() { const R = here(); return R ? R.folk.map(o => ({ x: o.x, y: o.y, r: o.how === 'sit' ? 0.24 : 0.22, talking: o.talk > 0, role: o.role, who: o })) : []; }, bodies() { return this.list; }, count() { const R = here(); return R ? R.folk.length : 0; },
    taken(s) { const q = seatOf(s); return !!(q && q.who); }, keep(s, yes) { const q = seatOf(s); if (q) q.kept = !!yes; }, table(n = 1) { const R = here(); if (!R) return null; const L = R.tables.filter(T => !T.party && T.seats.length >= n && T.seats.every(s => !s.who && !s.kept)).sort((a, b) => a.seats.length - b.seats.length || b.y - a.y); return L.length ? L[0].t : null; }, seats(t) { const R = here(); return R ? R.seats.filter(s => s.table === (t.id || t)).map(s => s.mark) : []; },
    staff(role) { const R = here(); if (!R) return null; const ok = o => o.role && !o.mine && !o.on2, L = R.folk.filter(ok), q = L.find(o => o.role === role) || (role === 'server' ? L.find(o => /host|barista|bartender/.test(o.role)) : null); return q || null; },
    // the player wants to order: whoever stands there gets their things and goes, the others stay in the line. -> whether the place at the counter is free by now. front(false): the line goes on
    front(yes) { const R = here(); return R ? R.front(!!yes) : true; },
    // the player looks through that rack (its id): whoever stands there goes on to another one, and nobody comes to it until aside(null)
    aside(id) { const R = here(); if (!R) return; R.taken = id || ''; if (id) for (const o of R.folk) if (!o.role && o.rack && o.rack.id === id && o.timer) o.timer.t = Math.min(o.timer.t, 0.1); },
    update(dt) { left = past() ? 0 : MOST; more(dt); if (left > 0 && COMING.size) spend(() => open([...COMING][0])); for (const R of [...ROOMS.values()].sort((a, b) => (a.p.off || 0) - (b.p.off || 0))) safe(R, () => R.update(dt)); },
    frame(dt, on = true) { root.visible = on; if (!on) return; for (const R of ROOMS.values()) safe(R, () => R.frame()); if (HALL.list.length || HALL.full) { HALL.full = HALL.list.length > 0; HALL.update(camera); } const R = nearest(); if (R || shades.on) { shades.on = !!R; shades(R); } },
    now() { for (const p of [...COMING]) open(p); for (const R of ROOMS.values()) { R.all(); for (const o of R.folk) o.c.born = 0; } }, past, spend, get left() { return left; }, crowd: HALL, One, Room, net, thing, OURS, FULL, hour
  };
})();
