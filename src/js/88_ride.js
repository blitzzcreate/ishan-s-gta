// =====================================================================================
// The 2 Line. From Downtown Redmond Station and from Bellevue Downtown Station the player can take the train to the other town: stop by the sign at the
// curb and press E. The ride takes about half a minute, and Space, Enter or Esc skips the rest of it:
//   the platform, and the train coming in · a window seat, and out of town along the line as it runs there (52_railway.js) · under cover, where the picture goes over to
//   the country between the two (88_ride_land.js) · under cover again, where the one town is changed for the other · into the other town · its station, and the car on a quiet road beside it
// What the inside of the train looks like is in 88_cabin.js. All that moves here is worked out from the time since the ride began, so that any moment of it can be
// looked at by itself (LRT.to). The town goes on meanwhile: its traffic, its people. Its own train is lent for the ride and goes on by itself afterwards.
//   LRT.offer()       what to say to somebody in a car at a station: { text, no } (no: it says why there is no train), or null anywhere else. LRT.why(): why there is none just now, or ''
//   LRT.begin(town, foot)  off it goes. foot: { k, s, door }: the player walks in through a door of the train that stands at s on track k (88_platform.js); they step out onto the other platform then, and walk on from there
//   LRT.key(e)        a key: true if it was one for the train
//   LRT.on()          whether the player is on the way; LRT.step(dt, t) and LRT.frame(dt) then stand in for the street's own (90_main.js)
//   LRT.rest(dt)      every frame, whatever is going on: what is left of the black after a ride; LRT.signs(dt) each frame of the street: the sign and the line on the screen
//   LRT.stops(town)   for the maps: [{ name, sign, to, x, z, h: where a car stops, door: [x, z] where one walks in, shut }]
//   LRT.make()        one more thing that is wanted for the ride is made ready (behind the loading screen) -> whether there is more
// =====================================================================================
const LRT = (() => {
  const BLUE = '#0f74b8', win = (a, b, t) => smooth01(a, b, t);
  // The two stations. door: where one walks in, mark: where the sign hangs that shows the way there (x, z, how high; if not over the door); at: where a car stands to take the train, car: where it waits after a ride, on a quiet road by the station that has no traffic (x, z, heading in degrees). Out of town and into it, along the tracks of RAIL (52_railway.js): k which track, way which way along it,
  // from which way the train that is taken comes in, side: the platform is to the right (1) or left (-1) of it, lid how far along the track the covered stretch begins; pull and slow: m/s/s; top: m/s; rest: how far from its stop
  // the train is when the picture goes from the seat to the street. gaze: where the head turns by itself, [second, right, up] in degrees. wait and home: the pictures from outside (dark: from the last one it goes to the car through black, not in one move)
  const STOPS = {
    redmond: {
      name: 'Downtown Redmond Station', sign: 'Downtown Redmond', to: 'bellevue', at: [459.7, -252.4, 290], car: [452, -199.8, 90], door: [467.7, -245.8], mark: [466.7, -248.9, 3.5],
      out: { k: 1, way: 1, from: -1, lid: 288, pull: 1.5, top: 32, dest: 1, side: -1, gaze: [[0, -38, -3], [1.3, -38, -3], [3.7, 0, 0]] }, in: { k: 0, way: -1, lid: 292, top: 24, slow: 1.6, rest: 34, dest: 0 },
      wait: [[-34, -5.0, 2.05], [6, -1.6, 1.5], 46], home: [[438, 10.5, -187], [452, 4.2, -214], 56]
    },
    bellevue: {
      name: 'Bellevue Downtown Station', sign: 'Bellevue Downtown', to: 'redmond', at: [530, 73.2, 92], car: [532, -7.0, 90], door: [574.7, 65.2],
      out: { k: 0, way: 1, from: 1, lid: 346, pull: 1.5, top: 32, dest: 0, side: 1, gaze: [[0, -38, -3], [1.3, -38, -3], [3.7, 0, 0]] }, in: { k: 1, way: -1, lid: 345, top: 30, slow: 1.9, rest: 34, dest: 1, gaze: [[0.8, 0, 0], [2.6, -13, 1], [6.2, -13, 1], [9.0, 0, 0]] },
      wait: [[36, 4.4, 2.05], [-8, 1.2, 1.7], 46], home: [[541, 5.2, -15.6], [522, 2.6, 16], 60], dark: true
    }
  };
  // the stations of the line between the two, for the strip at the foot of the screen
  const LINE = ['Downtown Redmond', 'Marymoor Village', 'Redmond Technology', 'Overlake Village', 'BelRed', 'Spring District', 'Wilburton', 'Bellevue Downtown'];
  const REACH = 4.4, FLOOR = 0.42, STREET = 0.26, WAIT = 3.2, HOME_ = 2.4, HALT = 2.0, UNDER = 21, HALF = 7.21;      // how near the sign; the floor of the train above the rails; seconds: until it is black, on the platform, in the street, until the train stands; how far under cover the seat is when the picture changes; half a half of the train: the seat is in the first car, in its rear half
  const rail = id => TOWNS[id] && TOWNS[id].x.RAIL, land = () => typeof COUNTRY !== 'undefined' && !lost && !(window.TEST && TEST.noland) ? COUNTRY : null, bare = X => X.made === undefined ? !X.G : !X.made;
  let ride = null, trips = 0, lost = false;      // lost: the country could not be built. The ride then goes from the one covered stretch straight into the next
  const laid = f => { try { f(); } catch (e) { lost = true; console.error('The ride goes on without the country between: ' + (e.stack || e)); } };

  // ----------------------------------------------------------------------------- the inside of the train
  let stand = null; function cabin() {
    if (stand) return stand; if (typeof CABIN !== 'undefined') try { if (!CABIN.made) CABIN.make(); return CABIN; } catch (e) { console.error('The ride goes on in a plain car: ' + (e.stack || e)); }
    const G = new THREE.Group(), B = new PB('paint'), wall = col(0xd9dcdd), dark = col(0x2b2f35), seat = col(0x1f4e79), W = 1.27, M = 7.2; for (const s of [-1, 1]) { B.box(s * W, 0.45, M, 0.06, 0.9, 28, 0, wall); B.box(s * W, 2.35, M, 0.06, 0.5, 28, 0, wall); for (let z = -13; z <= 14; z += 1.9) B.box(s * W, 1.5, M + z, 0.08, 1.25, 0.12, 0, dark); }
    B.box(0, -0.03, M, 2.6, 0.06, 28, 0, dark); B.box(0, 2.62, M, 2.6, 0.06, 28, 0, wall); for (let z = -12; z < 13; z += 0.86) for (const s of [-1, 1]) { B.as('cloth').rbox(s * 0.78, 0.45, M + z, 0.88, 0.1, 0.44, 0, seat, 0.04); B.rbox(s * 0.78, 0.86, M + z - 0.26, 0.88, 0.72, 0.08, 0, seat, 0.04, -0.12); B.as('paint'); } B.mesh(solidMat(), { parent: G });
    return stand = { G, eye: { x: 0.92, y: 1.3, z: 0.58, yaw: 0.87, pitch: -0.03, look: [-1.5, 2.6, -0.5, 0.5] }, dress() { }, doors() { }, update() { } };
  }

  // ----------------------------------------------------------------------------- the covered stretches
  // Walls against the noise that rise beside the track and close over it, dark inside: where nothing else can be seen, the one country can be taken for the other. One for each way in or out of a town, and one at either
  // end of the country between; all are made alike, so that nothing in the window changes with it. They are there only while somebody rides through them
  const LIDS = {}, LAMPS = 12, HIGH = 7.3, INNER = 2.44, mats = {};
  // at(s): the track there { x, y (top of the rails), z, h }. It is closed from s0 to s1; mouth: -1 it is open at s0, with walls that rise toward it, 1 the same at s1. lamp: where along the track one of its lamps hangs
  function cover(G, at, s0, s1, mouth, lamp) {
    const B = new PB('pmetal'), L = new PB('paint'), pale = col(0x9aa7a3), post = col(0x59636a), black = col(0x0b0c0d), dark = col(0x15171a), rib = col(0x272b2f), pipe = col(0x3b3f43), H = [6.2, 5.0, 3.9, 3.0, 2.3, 1.8];
    const spot = (s, d) => { const p = at(s); return [p.x + Math.cos(p.h) * d, p.y, p.z - Math.sin(p.h) * d, p.h]; }, bar = (s, l, d, y0, y1, w, c) => { const p = spot(s + l / 2, d); B.box(p[0], p[1] + (y0 + y1) / 2, p[2], w, y1 - y0, l + 0.02, p[3], c); };
    const m0 = mouth < 0 ? s0 : s1; for (let i = 0; i < 6; i++) { const s = mouth < 0 ? s0 - 3 * (i + 1) : s1 + 3 * i, h = H[i], far = mouth < 0 ? s : s + 2.84; for (const d of [-1, 1]) { B.as('ribs'); bar(s, 3, d * 2.60, 0.2, h, 0.08, pale); B.as('pmetal'); bar(far, 0.16, d * 2.74, -0.4, h + 0.08, 0.20, post); bar(s, 3, d * 2.60, h, h + 0.07, 0.16, post); } }
    for (const d of [-1, 1]) bar(m0 - 0.3, 0.6, d * 2.68, -0.4, HIGH + 0.3, 0.46, post); bar(m0 - 0.3, 0.6, 0, HIGH - 0.1, HIGH + 0.5, 5.8, post); bar((mouth < 0 ? s1 : s0) - 0.1, 0.2, 0, -0.5, HIGH, 5.4, black);
    const n = Math.round((s1 - s0) / 3); for (let i = 0; i < n; i++) {
      const s = s0 + 3 * i; bar(s, 3, 0, HIGH, HIGH + 0.1, 5.3, dark); bar(s, 3, 0, -0.62, -0.52, 5.2, black); for (const d of [-1, 1]) {
        B.as('ribs'); bar(s, 3, d * 2.66, -0.35, HIGH, 0.06, pale); B.as('conc'); bar(s, 3, d * 2.54, -0.5, HIGH, 0.10, dark); B.as('pmetal'); bar(s - 0.09, 0.18, d * INNER, -0.5, HIGH, 0.12, rib); bar(s, 3, d * 2.44, 0.86, 1.04, 0.10, rib);
        for (const [y, r] of [[2.72, 0.026], [2.58, 0.020], [2.46, 0.032]]) { const P = []; for (let k = 0; k <= 4; k++) { const q = spot(s + 0.75 * k, d * (INNER - 0.10)); P.push([q[0], q[1] + y - 0.055 * (1 - Math.pow(k / 2 - 1, 2)), q[2]]); } B.as('rubber').pipe(P, r, pipe, 5); } B.as('pmetal'); bar(s - 0.03, 0.06, d * (INNER - 0.08), 2.36, 2.80, 0.12, rib);
      }
    }
    const V = [], T = [], X = []; for (let s = lamp + Math.ceil((s0 + 0.6 - lamp) / LAMPS) * LAMPS; s < s1 - 0.6; s += LAMPS) for (const d of [-1, 1]) {
      const p = spot(s, d * (INNER - 0.10)); L.box(p[0], p[1] + 2.13, p[2], 0.05, 0.11, 1.18, p[3], col(0xffffff)); B.as('pmetal'); bar(s - 0.65, 1.3, d * (INNER - 0.05), 2.05, 2.21, 0.10, rib); const b = V.length / 3;
      for (const [u, v] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) { const q = spot(s + u * 4.4, d * (INNER - 0.115)); V.push(q[0], q[1] + 2.1 + v * 2.5, q[2]); T.push(u * 0.5 + 0.5, v * 0.5 + 0.5); } X.push(b, b + 1, b + 2, b, b + 2, b + 3);
    }
    if (!mats.lamp) {      // the light of the lamps on the wall is only painted there. It is as bright by night as it is by day (shine)
      const c = mkCanvas(128, 128), g = c.getContext('2d'), r = g.createRadialGradient(64, 64, 0, 64, 64, 64); g.fillStyle = '#000'; g.fillRect(0, 0, 128, 128); r.addColorStop(0, 'rgb(255,214,160)'); r.addColorStop(0.12, 'rgb(150,120,84)'); r.addColorStop(0.35, 'rgb(52,40,27)'); r.addColorStop(0.7, 'rgb(11,8,5)'); r.addColorStop(1, 'rgb(0,0,0)'); g.fillStyle = r; g.fillRect(0, 0, 128, 128);
      mats.lamp = new THREE.MeshBasicMaterial({ color: 0xffffff, fog: false }); mats.glow = new THREE.MeshBasicMaterial({ map: texFrom(c, { repeat: false }), blending: THREE.AdditiveBlending, transparent: true, depthWrite: false, fog: false, side: THREE.DoubleSide });
    }
    const W = new THREE.Group(); W.visible = false; B.mesh(solidMat(), { parent: W, cast: true }); L.mesh(mats.lamp, { parent: W }); const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(V, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(T, 2)); g.setIndex(X); const m = new THREE.Mesh(g, mats.glow); m.renderOrder = 3; W.add(m); G.add(W); return W;
  }
  function shine() { const e = 1.78 / renderer.toneMappingExposure; mats.lamp.color.setRGB(6.4 * e, 5.6 * e, 4.4 * e); mats.glow.color.setScalar(0.95 * e); }
  function ends() { const N = COUNTRY, at = s => N.at(s); return LIDS.land || (LIDS.land = [cover(N.G, at, -33, UNDER, 1, 6), cover(N.G, at, N.len - UNDER, N.len + 33, -1, N.len + 6)]); }      // (the seat comes into the country at 0 and leaves it at N.len, whichever way the train goes)
  function lid(id, q) { const key = id + q.k; if (LIDS[key]) return LIDS[key]; const R = rail(id), a = q.lid; return LIDS[key] = cover(TOWNS[id].world, s => R.at(q.k, s, 1.2), a, a + 60, -1, a + UNDER + 6); }

  // ----------------------------------------------------------------------------- how the train moves
  const DT = 1 / 60;
  function off(need, pull, top) {      // from standing: the doors shut, then away, until it has gone so far. It pulls harder once it is well on its way (nobody can tell, and it saves two seconds)
    const d = [0], v = [0], a = [0]; for (let i = 1; d[i - 1] < need; i++) { a[i] = pull * (1 + 0.8 * win(1.6, 6, i * DT)) * win(0.6, 1.5, i * DT) * win(top, top - 3, v[i - 1]); v[i] = v[i - 1] + a[i] * DT; d[i] = d[i - 1] + v[i] * DT; } return { d, v, a, T: (d.length - 1) * DT };
  }
  function into(need, top, slow, rest) {      // the other way about: `need` meters, at the end of which it is slowing down as it must to stop `rest` meters on
    const d = [0], v = [Math.sqrt(2 * slow * rest)], a = [-slow]; for (let i = 1; d[i - 1] < need; i++) { a[i] = -slow * win(top, top - 2.5, v[i - 1]); if (v[i - 1] >= top - 0.05) a[i] = 0; v[i] = Math.min(top, v[i - 1] - a[i] * DT); d[i] = d[i - 1] + v[i] * DT; }
    const D = d[d.length - 1]; return { d: d.map(q => D - q).reverse(), v: v.reverse(), a: a.reverse(), T: (d.length - 1) * DT };
  }
  const read = (L, t) => { const u = clamp(t / DT, 0, L.d.length - 1), i = Math.min(L.d.length - 2, Math.floor(u)), f = u - i; return { d: lerp(L.d[i], L.d[i + 1], f), v: lerp(L.v[i], L.v[i + 1], f), a: lerp(L.a[i], L.a[i + 1], f) }; };

  // ---- a train that comes the other way out in the country, on the track beside: past the window on the way to Redmond, on the far side of the car on the way to Bellevue
  const PASS = 0.64, BESIDE = 5.6, FAST = 23; let met = null;      // when: how much of the country is behind us; how far to the side its track lies; m/s
  function meet() { if (met) return met; const g = new THREE.Group(), L = [-1, 1, -1, 1].map((dir, k) => { const h = TRAIN.half(); h.U.uDoor.value = 0; h.U.uLead.value = k === 0 ? 1 : k === 3 ? -1 : 0; g.add(h.g); return { g: h.g, U: h.U, dir, off: TRAIN.OFF[k] }; }); g.visible = false; COUNTRY.G.add(g); return met = { g, L }; }
  function passing(N, mid, side, dest) { const m = meet(); m.g.visible = true; for (const q of m.L) { const s = mid + q.off, p = N.at(s); q.g.visible = s > 4 && s < N.len - 4; q.U.uDest.value = dest; q.g.position.set(p.x + Math.cos(p.h) * BESIDE * side, p.y, p.z - Math.sin(p.h) * BESIDE * side); q.g.rotation.y = p.h + (q.dir < 0 ? Math.PI : 0); } }

  // The ride from one town to the other, piece by piece: { T: how long, at(t, dt): how things stand t seconds into it, in(): what is done as it begins (black: after a dip to black) }
  const outOf = (from, foot) => { const S = STOPS[from], o = S.out; return !foot || foot.k === o.k ? o : Object.assign({}, o, { k: foot.k, lid: S.in.lid, side: -o.side }); };      // (from a platform between two tracks a train may leave on either)
  function plan(from, foot) {
    const A = STOPS[from], B = STOPS[A.to], o = outOf(from, foot), i = B.in, Ra = rail(from), Rb = rail(A.to), C = cabin(), ahead = HALF + C.eye.z, a0 = foot ? foot.s : Ra.stop(o.k), b0 = Rb.stop(i.k), sit = foot ? 1.25 : 0;      // sit: on foot they are in their seat for a moment before the doors shut
    const La = off(o.lid + UNDER - a0 - ahead, o.pull, o.top), Lb = into((b0 - i.lid) * i.way + UNDER + ahead - i.rest, i.top, i.slow, i.rest), N = land(), list = [];
    const stopping = (t, T, slow) => 0.5 * slow * Math.pow(Math.max(0, T - t), 2);      // how far it still has to go, T seconds before it stands
    if (foot) { const W = boarding(foot); list.push({ id: 'board', T: W.T, in() { }, at(t, dt) { if (!ride.gone) aside(); ride.v = ride.a = ride.dark = 0; Ra.lay(o.k, a0, o.from, 1, o.dest); W.at(t, dt); } }); }
    else list.push({ id: 'street', T: STREET, at: (t, dt) => { updateCamera(dt); } });
    if (!foot) list.push({ id: 'wait', T: WAIT, black: true, in() { aside(); waiting(from, o, a0); }, at(t, dt) {
      const T = HALT, s = a0 - o.from * stopping(t, T, 1.9); ride.v = 1.9 * Math.max(0, T - t); ride.a = t < T ? -1.9 : 0; ride.dark = 0; const open = win(T + 0.1, T + 0.95, t); Ra.lay(o.k, s, o.from, open, o.dest); out(from, o.k, a0, A.wait, t / WAIT); if (ride.man) ride.man(t, dt);
    } });
    list.push({ id: 'out', T: La.T + sit, black: true, in() { FOOT.fig.show(false); lid(from, o).visible = true; aboard(TOWN.world, A.to); }, at(t, dt) { const u = t - sit, q = read(La, Math.max(0, u)); if (foot && u < 0) q.a = 0; if (sit && u > -0.45 && !ride.told.shut) { ride.told.shut = 1; if (heard()) doorsShut(); } C.doors(1 - win(-0.35, 0.55, u), o.side); town(Ra, o, a0 + o.way * q.d, q, dt, o.lid); seat(Math.max(0, u), dt, o.gaze); } });
    if (N) { const v0 = La.v[La.v.length - 1], v1 = Lb.v[0], T = N.len / ((v0 + v1) / 2), z = C.eye.z, run = t => v0 * t + (v1 - v0) * t * t / (2 * T), tp = PASS * T, side = from === 'bellevue' ? 1 : -1, tf = tp - 28.8 / (FAST + lerp(v0, v1, PASS)); list.push({ id: 'land', T, in() { for (const e of ends()) e.visible = true; lid(from, o).visible = false; rail(from).back(); world.visible = false; N.show(true); aboard(N.G, A.to); }, at(t, dt) {
      const s = run(t) - z, p = N.at(s), q = N.at(s + HALF * 2); ride.v = lerp(v0, v1, t / T); ride.a = (v1 - v0) / T; ride.bend = turn(p.h, q.h); ride.lean = ride.bend / HALF / 2 * ride.v * ride.v; ride.dark = Math.max(win(UNDER + 3, UNDER - 4, s + z), win(N.len - UNDER - 3, N.len - UNDER + 4, s + z)); ride.lamp = lampOn(6 - s + (s > N.len / 2 ? N.len : 0)); ride.gust = t > tf ? -side * Math.exp((tf - t) * 2.4) * Math.sin((t - tf) * 15) : 0; if (t > tf - 0.04 && !ride.told.met) { ride.told.met = 1; if (heard()) gust(); } put(p.x, p.y + FLOOR, p.z, p.h, 0); passing(N, run(tp) - FAST * (t - tp), side, 1 - o.dest); seat(t, dt); N.update(dt, ride.t);
    } }); }
    list.push({ id: 'in', T: Lb.T, in() { if (N) N.show(false); change(); lid(A.to, i).visible = true; aboard(TOWN.world, A.to); }, at(t, dt) { const q = read(Lb, t); town(Rb, i, i.lid - i.way * UNDER - i.way * ahead + i.way * q.d, q, dt, i.lid); seat(t, dt, i.gaze); } });
    if (foot) { const W = landing(Rb, i, b0); ride_.spot = W.spot; list.push({ id: 'step', T: W.T, black: true, in() { lid(A.to, i).visible = false; C.G.visible = false; land1(); PLATFORM.room(W.room); }, at(t, dt) { const T = 1.5; ride.v = 1.7 * Math.max(0, T - t); ride.a = t < T ? -1.7 : 0; ride.dark = 0; Rb.lay(i.k, b0 - i.way * stopping(t, T, 1.7), i.way, win(T + 0.1, T + 0.95, t), i.dest); W.at(t, dt); if (t > T + 0.9 && !ride.told.serve) { ride.told.serve = 1; PLATFORM.serve(i.k, b0); } } }); }
    else list.push({ id: 'home', T: HOME_, black: true, in() { lid(A.to, i).visible = false; C.G.visible = false; TRAF.clear(P.x, P.z, 9); /* (it is black) */ }, at(t) { const T = 1.5; ride.v = 1.7 * Math.max(0, T - t); ride.a = t < T ? -1.7 : 0; ride.dark = 0; Rb.lay(i.k, b0 - i.way * stopping(t, T, 1.7), i.way, win(T + 0.1, T + 0.95, t), i.dest); street(B.home, t / HOME_); } });
    return { list, a0, b0, spot: ride_.spot };
  }
  const ride_ = { spot: null };      // (where somebody who comes on foot will stand: told by plan, before there is a ride)

  // ----------------------------------------------------------------------------- the player's own figure in the film (FOOT.fig, dressed as they are): through the door of the train and out of it, or waiting for it on the platform
  // along a line of points [x, y, z] so far, looking the way it goes
  function stride(Q, d, h0, dt, v, t) {
    const f = FOOT.fig; let i = 0, x = Q[0][0], y = Q[0][1], z = Q[0][2], h = h0; while (i + 1 < Q.length) { const a = Q[i], b = Q[i + 1], l = Math.hypot(b[0] - a[0], b[2] - a[2]); h = l > 0.02 ? Math.atan2(b[0] - a[0], b[2] - a[2]) : h; if (d <= l || i + 2 === Q.length) { const u = clamp(d / (l || 1), 0, 1); x = lerp(a[0], b[0], u); y = lerp(a[1], b[1], u); z = lerp(a[2], b[2], u); break; } d -= l; i++; }
    man.h += turn(man.h, h) * Math.min(1, dt * 9); f.move(Math.max(dt, 1e-4), t, { on: v > 0.1, v: Math.max(v, 0.1), run: false, seed: 7 }); f.at(x, y, z, man.h); man.x = x; man.y = y; man.z = z;
  }
  const man = { x: 0, y: 0, z: 0, h: 0 }, look3 = (e, l, fov) => { camera.up.set(0, 1, 0); camera.position.set(-e[0], e[1], e[2]); camera.lookAt(-l[0], l[1], l[2]); lens(0.1, fov); }, len3 = Q => { let l = 0; for (let i = 0; i + 1 < Q.length; i++) l += Math.hypot(Q[i + 1][0] - Q[i][0], Q[i + 1][2] - Q[i][2]); return l; };
  const show = () => { FOOT.dress(); world.add(FOOT.fig.root); FOOT.fig.show(true); FOOT.fig.go = undefined; };
  function boarding(foot) {        // from where they stand to the sill and in; the camera, wherever it was, comes round behind them
    const D = foot.door, s = Math.sin(D.h), c = Math.cos(D.h), y = FOOT.feet, Q = [[P.x, y, P.z], [D.x - s * 0.15, y, D.z - c * 0.15], [D.x + s * 1.25, y + 0.05, D.z + c * 1.25]], V1 = 1.9, L1 = len3(Q), T = clamp(L1 / V1 + 0.12, 0.7, 2.2), h0 = P.h, from = { p: [-camera.position.x, camera.position.y, camera.position.z], q: camera.quaternion.clone(), f: camera.fov }, e1 = [D.x - s * 3.3 + c * 1.3, y + 1.95, D.z - c * 3.3 - s * 1.3], qa = new THREE.Quaternion(); man.h = h0;
    return { T, at(t, dt) { if (!man.on) { man.on = true; man.h = h0; show(); } const d = Math.max(0, L1 - V1 * (T - t)); stride(Q, clamp(d, 0, L1), h0, dt, V1, ride.t); const u = win(0, Math.max(0.9, T), t); look3([D.x, D.y, D.z].map((v, i) => e1[i]), [D.x + s * 0.6, y + 1.15, D.z + c * 0.6], lerp(from.f, 50, u)); qa.copy(camera.quaternion); camera.position.set(-lerp(from.p[0], e1[0], u), lerp(from.p[1], e1[1], u), lerp(from.p[2], e1[2], u)); camera.quaternion.copy(from.q).slerp(qa, u); } };
  }
  function landing(R, i, b0) {     // out of the door by their seat, a few steps onto the platform, and round to where the stairs are; the camera is there already, where it will be when they walk on
    const D = R.doors(i.k, b0).reduce((a, b) => Math.abs(b.s - (b0 + i.way * 5.09)) < Math.abs(a.s - (b0 + i.way * 5.09)) ? b : a), s = Math.sin(D.h), c = Math.cos(D.h), e = PLATFORM.exit(i.k, D.s, R), q = R.at(i.k, D.s, 2), h = e > 0 ? q.h : q.h + Math.PI, f0 = Math.sin(h), f1 = Math.cos(h), y = q.y + 0.36, out = R.side ? 1.12 : 1.75, S = [D.x - s * out + f0 * 1.1, y, D.z - c * out + f1 * 1.1], Q = [[D.x + s * 1.2, y + 0.06, D.z + c * 1.2], [D.x - s * 0.45, y, D.z - c * 0.45], [D.x - s * (out - 0.15) + f0 * 0.35, y, D.z - c * (out - 0.15) + f1 * 0.35], S], V1 = 1.75, L1 = len3(Q), T0 = 2.05, T = T0 + L1 / V1 + 0.1;
    const far = R.side ? 1.0 : 2.5, e0 = [D.x - s * far - f0 * 5.6, y + 1.9, D.z - c * far - f1 * 5.6], e1 = [S[0] - f0 * 4.6, y + 2.2, S[2] - f1 * 4.6];
    return { T, spot: { x: S[0], z: S[2], h, up: y - CURB }, room: [e0, S, [D.x, y, D.z]], at(t, dt) { if (!man.off) { man.off = true; man.h = D.h + Math.PI; show(); } FOOT.fig.show(t > T0 - 0.05); stride(Q, clamp((t - T0) * V1, 0, L1), D.h + Math.PI, dt, t < T0 ? 0 : V1, ride.t); const u = win(0.6, T, t); look3([lerp(e0[0], e1[0], u), lerp(e0[1], e1[1], u), lerp(e0[2], e1[2], u)], [lerp(D.x + f0 * 1.5, S[0], u), y + lerp(1.35, 1.5, u), lerp(D.z + f1 * 1.5, S[2], u)], 52); } };
  }
  // for somebody who comes by car: on the platform while the train comes in, some way along it from the camera, and in at the nearest door as it opens
  function waiting(from, o, a0) {
    const R = rail(from), A = STOPS[from].wait[0], D = R.doors(o.k, a0).reduce((a, b) => Math.abs(b.s - (a0 + A[0] * 0.62)) < Math.abs(a.s - (a0 + A[0] * 0.62)) ? b : a), s = Math.sin(D.h), c = Math.cos(D.h), y = D.y - 0.02, Q = [[D.x - s * 1.5, y, D.z - c * 1.5], [D.x, y, D.z], [D.x + s * 1.2, y + 0.06, D.z + c * 1.2]]; man.h = D.h - 0.5; show();
    ride.man = (t, dt) => { const d = Math.max(0, t - HALT - 0.75) * 1.5; stride(Q, d, D.h, dt, d > 0 ? 1.5 : 0, ride.t); };
  }
  const lampOn = d => ((d % LAMPS) + LAMPS) % LAMPS;      // how far ahead of the middle of its half the next lamp is
  const turn = (a, b) => { let d = b - a; while (d > Math.PI) d -= 2 * Math.PI; while (d < -Math.PI) d += 2 * Math.PI; return d; };

  // ---- the train in a town with the player on it: its other cars, and in place of the first the inside of one
  function town(R, q, mid, m, dt, lidAt) {
    R.lay(q.k, mid, q.way, 0, q.dest, q.way > 0 ? k => k > 1 : k => k < 2); const s = mid + q.way * HALF, p = R.at(q.k, s, 3), h = q.way > 0 ? p.h : p.h + Math.PI, e = R.at(q.k, s + q.way * HALF * 2, 3), b = turn(p.h, e.h);
    ride.v = m.v; ride.a = m.a; ride.lean = b / HALF / 2 * m.v * m.v; ride.bend = b; const seat = s + q.way * cabin().eye.z - lidAt; ride.dark = win(-3, 4, seat); ride.lamp = lampOn(q.way * (lidAt + UNDER + 6 - s)); put(p.x, p.y + FLOOR, p.z, h, -Math.atan(p.g) * q.way);
  }
  function aboard(where, to) { const C = cabin(); if (C.G.parent !== where) where.add(C.G); C.G.visible = true; if (!ride.dressed) { ride.dressed = true; C.dress({ to: STOPS[to].sign, seed: trips * 7 + 3 }); } }
  // the car swings a little on its springs, more the faster it goes, and hangs back in a curve
  function put(x, y, z, h, rx) {
    const G = cabin().G, t = ride.t, k = clamp(ride.v / 26, 0, 1.1), r = clamp(-(ride.lean || 0) * 0.008, -0.03, 0.03) + k * (0.0022 * Math.sin(t * 3.3) + 0.0014 * Math.sin(t * 7.1 + 1.3)) + 0.005 * (ride.gust || 0); G.rotation.order = 'YXZ';
    G.position.set(x, y + k * (0.004 * Math.sin(t * 9.2) + 0.0025 * Math.sin(t * 15.7 + 0.6)), z); G.rotation.set(rx + k * 0.0009 * Math.sin(t * 5.3 + 2), h + k * 0.0011 * Math.sin(t * 2.6), r); G.updateMatrixWorld(true);
  }

  // ----------------------------------------------------------------------------- where it is seen from
  const eye = new THREE.Vector3(), tgt = new THREE.Vector3(), up = new THREE.Vector3(), LOOK = { ArrowLeft: 'l', KeyA: 'l', ArrowRight: 'r', KeyD: 'r', ArrowUp: 'u', KeyW: 'u', ArrowDown: 'd', KeyS: 'd' }, held = {}, view = { yaw: 0, pitch: 0, y: 0, p: 0, gy: 0, gp: 0, own: 0, drag: null };
  const mine = () => { if (!view.own) { view.own = 1; view.yaw = view.y = view.gy; view.pitch = view.p = view.gp; } };      // from here on the player looks where they like, beginning with where they were looking
  function lens(near, fov) { if (camera.near !== near || Math.abs(camera.fov - fov) > 0.01) { camera.near = camera._n = near; camera.fov = fov; camera.updateProjectionMatrix(); } GU.uSee.value.w = 0; }
  function seat(t, dt, gaze) {      // from the window seat: ahead and out, or where the player looks
    const C = cabin(), e = C.eye, L = e.look; let gy = 0, gp = 0; if (gaze) { let i = 1; while (i < gaze.length - 1 && gaze[i][0] < t) i++; const a = gaze[i - 1], b = gaze[i], u = win(a[0], b[0], t); gy = lerp(a[1], b[1], u) * D2R; gp = lerp(a[2], b[2], u) * D2R; }
    const kx = (held.r ? 1 : 0) - (held.l ? 1 : 0), ky = (held.u ? 1 : 0) - (held.d ? 1 : 0); view.gy = gy; view.gp = gp; if (kx || ky) { mine(); view.yaw += kx * 1.25 * dt; view.pitch += ky * 0.8 * dt; } if (view.own) gy = gp = 0;
    view.yaw = clamp(view.yaw, L[0] - e.yaw, L[1] - e.yaw); view.pitch = clamp(view.pitch, L[2] - e.pitch, L[3] - e.pitch); const f = 1 - Math.exp(-dt * 11); view.y += (view.yaw - view.y) * f; view.p += (view.pitch - view.p) * f;
    const yaw = e.yaw + gy + view.y, pitch = e.pitch + gp + view.p, a = ride.a * 0.006, c = Math.cos(pitch); C.G.updateMatrixWorld(true); eye.set(e.x - clamp(ride.lean || 0, -2, 2) * 0.004, e.y, e.z - a).applyMatrix4(C.G.matrixWorld); tgt.set(e.x + Math.sin(yaw) * c * 10, e.y + (Math.sin(pitch) + a * 0.35) * 10, e.z + Math.cos(yaw) * c * 10).applyMatrix4(C.G.matrixWorld);
    up.set(0, 1, 0).transformDirection(C.G.matrixWorld); camera.up.copy(up); camera.position.copy(eye); camera.lookAt(tgt); camera.up.set(0, 1, 0); lens(0.05, innerWidth < innerHeight ? 78 : e.fov || 62); C.update(dt, { v: ride.v, a: ride.a, lean: ride.lean || 0, dark: ride.dark, bend: ride.bend || 0, lamp: ride.lamp || 0 }); shine();
  }
  // from outside: on a platform (meters along the track from where the middle of the train stops, to the right of it, above the rails), drifting a little
  function out(id, k, s0, v, u) { const R = rail(id), at = q => { const p = R.at(k, s0 + q[0], 2); return [p.x + Math.cos(p.h) * q[1], p.y + q[2], p.z - Math.sin(p.h) * q[1]]; }, a = at([v[0][0] + 0.5 * u, v[0][1], v[0][2]]), b = at(v[1]); camera.up.set(0, 1, 0); camera.position.set(-a[0], a[1], a[2]); camera.lookAt(-b[0], b[1], b[2]); lens(0.1, v[2]); }
  function street(v, u) { const a = v[0], b = v[1]; camera.up.set(0, 1, 0); camera.position.set(-a[0], a[1] + 0.15 * u, a[2]); camera.lookAt(-b[0], b[1], b[2]); lens(0.1, v[2]); }
  addEventListener('keyup', e => { if (LOOK[e.code]) held[LOOK[e.code]] = false; if (e.code === last) last = ''; }); addEventListener('blur', () => { for (const k in held) held[k] = false; view.drag = null; });
  addEventListener('pointerdown', e => { if (ride && !(e.target.closest && e.target.closest('#lrt button'))) { view.drag = { x: e.clientX, y: e.clientY, yaw: view.yaw, pitch: view.pitch }; document.body.classList.add('held'); } });
  addEventListener('pointermove', e => { const g = view.drag; if (!ride || !g) return; const k = camera.fov * D2R / innerHeight * 1.15; if (!view.own) { if (Math.abs(e.clientX - g.x) + Math.abs(e.clientY - g.y) < 4) return; mine(); Object.assign(g, { x: e.clientX, y: e.clientY, yaw: view.yaw, pitch: view.pitch }); } view.yaw = g.yaw - (e.clientX - g.x) * k; view.pitch = g.pitch + (e.clientY - g.y) * k; });
  for (const n of ['pointerup', 'pointercancel']) addEventListener(n, () => { view.drag = null; document.body.classList.remove('held'); });

  // ----------------------------------------------------------------------------- what is on the screen: what can be done at a station; on the way the line, where it has got to, and what is said
  const el = document.createElement('div'); el.id = 'lrt'; el.innerHTML = '<i class="dip"></i><p class="ask"><kbd>E</kbd><span></span></p><div class="way"><p class="say"></p><div class="foot"><div class="line"><b>2</b><span><strong></strong><em></em></span></div><div class="strip"><i class="run"></i>' + LINE.map(() => '<i class="st"></i>').join('') + '<u></u></div><button type="button">Skip the ride <kbd>Space</kbd></button></div><p class="how">Drag, or use the arrow keys, to look around</p></div>'; document.body.appendChild(el);
  const q = s => el.querySelector(s), ui = { dip: q('.dip'), ask: q('.ask'), text: q('.ask span'), say: q('.say'), to: q('.line strong'), next: q('.line em'), dot: q('.strip u'), run: q('.run'), st: [...el.querySelectorAll('.st')], how: q('.how') }; q('button').addEventListener('click', () => skip());
  let shown = '', said = '', veil = 0, dips = -1, near = -1, calm = 0, last = '';
  const say = s => { if (s === said) return; said = s; ui.say.classList.toggle('on', !!s); if (s) ui.say.textContent = '\u201c' + s + '\u201d'; };
  const dip = v => { if (v === dips) return; dips = v; ui.dip.style.opacity = v; };
  function board(t) {              // the strip, and the voice
    const L = ride.list, i = ride.i, id = L[i].id, u = t / L[i].T, back = ride.to === 'redmond', all = LINE.length - 1, on = id === 'out' ? 0.42 * u * u : id === 'land' ? lerp(0.42, all - 0.5, u) : id === 'in' ? lerp(ride.list.some(q => q.id === 'land') ? all - 0.5 : 0.42, all - 0.02, 1 - (1 - u) * (1 - u)) : id === 'home' || id === 'step' ? all : 0, at = back ? all - on : on;
    ui.dot.style.left = ui.run.style[back ? 'right' : 'left'] = ''; ui.dot.style.left = at / all * 100 + '%'; ui.run.style.left = (back ? at / all * 100 : 0) + '%'; ui.run.style.right = (back ? 0 : 100 - at / all * 100) + '%'; const there = id === 'home' || id === 'step', n = Math.min(all, Math.floor(on + 0.02) + 1); if (n + (there ? 0.5 : 0) !== near) { near = n + (there ? 0.5 : 0); const name = k => LINE[back ? all - k : k]; ui.st.forEach((e, k) => { const j = back ? all - k : k; e.className = 'st' + (j < n ? ' past' : j === n ? ' next' : ''); }); ui.next.textContent = there ? STOPS[ride.to].name : 'Next station: ' + name(n); }
    const doors = 'Doors to my ' + (back ? 'left' : 'right'), end = back ? ' This is the last stop.' : ''; say(id === 'out' ? (t < 3.4 ? 'The doors are closing. Next station: ' + LINE[back ? all - 1 : 1] : '') : id === 'in' ? (t > 1.6 && t < 5.2 ? 'Next station: ' + STOPS[ride.to].sign + '.' + end : t > L[i].T - 4.4 ? 'Now entering ' + STOPS[ride.to].name + '. ' + doors : '') : '');
    ui.how.style.opacity = id === 'out' && t > 0.8 && t < 6.5 && !view.own ? 1 : 0;
  }

  // ----------------------------------------------------------------------------- what it sounds like
  let N = null;
  function voices() {
    const c = AUD.ctx, g = c.createGain(), src = (type, f, qv, at) => { const s = c.createBufferSource(), b = c.createBiquadFilter(), v = c.createGain(); s.buffer = AUD.nb; s.loop = true; b.type = type; b.frequency.value = f; b.Q.value = qv; v.gain.value = 0; s.connect(b); b.connect(v); v.connect(g); s.start(0, at); return { b, v }; };
    g.gain.value = 1; g.connect(AUD.master); const hum = (type, d) => { const o = c.createOscillator(), b = c.createBiquadFilter(), v = c.createGain(); o.type = type; b.type = 'lowpass'; b.frequency.value = 900; v.gain.value = 0; o.connect(b); b.connect(v); v.connect(g); o.start(); return { o, v, b }; };
    N = { c, g, roll: src('lowpass', 180, 0.6, 0.1), air: src('bandpass', 800, 0.4, 0.6), cave: src('bandpass', 260, 0.7, 1.1), m1: hum('sawtooth'), m2: hum('triangle'), next: 0, dist: 0 };
  }
  function burst(type, f0, f1, qv, g0, dur, at = 0) { try { const c = AUD.ctx, t = c.currentTime + at, s = c.createBufferSource(), b = c.createBiquadFilter(), g = c.createGain(); s.buffer = AUD.nb; b.type = type; b.frequency.setValueAtTime(f0, t); b.frequency.exponentialRampToValueAtTime(f1, t + dur); b.Q.value = qv; g.gain.setValueAtTime(0.0001, t); g.gain.exponentialRampToValueAtTime(g0, t + Math.min(0.02, dur * 0.2)); g.gain.exponentialRampToValueAtTime(0.0002, t + dur); s.connect(b); b.connect(g); g.connect(N.g); s.start(t, Math.random() * 1.4); s.stop(t + dur + 0.03); } catch (e) { } }
  function bell(f, g0, at, dur = 1.1) { try { const c = AUD.ctx, t = c.currentTime + at; for (const [m, k] of [[1, 1], [2.01, 0.5], [2.98, 0.28], [4.2, 0.12]]) { const o = c.createOscillator(), g = c.createGain(); o.frequency.value = f * m; g.gain.setValueAtTime(0.0001, t); g.gain.exponentialRampToValueAtTime(g0 * k, t + 0.006); g.gain.exponentialRampToValueAtTime(0.0001, t + dur / (1 + (m - 1) * 0.4)); o.connect(g); g.connect(N.g); o.start(t); o.stop(t + dur + 0.05); } } catch (e) { } }
  const doorsOpen = () => { burst('bandpass', 1500, 700, 0.8, 0.09, 0.75, 0.05); burst('lowpass', 240, 120, 0.8, 0.35, 0.16, 0.78); }, doorsShut = () => { bell(988, 0.10, 0, 0.5); bell(784, 0.10, 0.22, 0.6); burst('bandpass', 800, 1500, 0.8, 0.08, 0.55, 0); burst('lowpass', 220, 110, 0.8, 0.4, 0.18, 0.53); };
  const heard = () => AUD.on && N, gust = () => { burst('lowpass', 170, 60, 0.8, 0.8, 0.35); burst('bandpass', 760, 360, 0.5, 0.55, 1.7); };      // the other train goes by
  function sound(dt, id) {
    if (!AUD.on || !AUD.master) return; if (!N || N.c !== AUD.ctx) { try { voices(); } catch (e) { return; } } const now = AUD.ctx.currentTime, k = clamp(ride.v / 26, 0, 1.2), ins = id === 'out' || id === 'land' || id === 'in', set = (p, v, s = 0.08) => p.setTargetAtTime(v, now, s), pull = clamp(Math.abs(ride.a) / 1.6, 0, 1), d = ride.dark;
    set(N.g.gain, document.hidden ? 0 : ins ? 1.3 : 0.9); set(N.roll.b.frequency, 130 + 420 * k + 160 * d); set(N.roll.v.gain, (ins ? 0.30 : 0.42) * Math.pow(k, 0.8) * (1 + 0.5 * d)); set(N.air.b.frequency, 520 + 900 * k); set(N.air.v.gain, 0.055 * k * k * (1 + 1.2 * d)); set(N.cave.b.frequency, 200 + 160 * k); set(N.cave.v.gain, 0.5 * d * k * k, 0.12);
    const f = 48 + ride.v * 31; set(N.m1.o.frequency, f, 0.03); set(N.m1.b.frequency, 300 + f * 1.4); set(N.m1.v.gain, 0.028 * pull * win(0.05, 1.2, ride.v)); set(N.m2.o.frequency, f * 2.52, 0.03); set(N.m2.b.frequency, 2400); set(N.m2.v.gain, 0.016 * pull * win(0.05, 1.2, ride.v));
    N.dist += ride.v * dt; if (N.dist > N.next && ride.v > 1.5) { N.next = N.dist + 17.5; const g = (ins ? 0.10 : 0.12) * (0.35 + 0.65 * k), gap = Math.min(0.4, 1.9 / ride.v); for (const at of [0, gap]) { burst('bandpass', 190, 120, 1.1, g * 2.2, 0.07, at); burst('bandpass', 1250, 900, 1.4, g * 0.55, 0.035, at); } }
  }
  const awake = () => { if (!AUD.on || !AUD.master) return false; if (!N || N.c !== AUD.ctx) try { voices(); } catch (e) { return false; } return true; };
  const chimes = k => { if (ride || !awake()) return; N.g.gain.setTargetAtTime(0.9, AUD.ctx.currentTime, 0.02); if (k === 'bell') { bell(622, 0.10, 0); bell(622, 0.10, 0.34); } else if (k === 'open') { bell(784, 0.08, 0.7, 0.5); bell(988, 0.08, 0.9, 0.6); setTimeout(() => { if (!ride && AUD.on) doorsOpen(); }, 700); } else if (k === 'shut') doorsShut(); else if (k === 'lift') { bell(880, 0.10, 0.05, 0.9); burst('bandpass', 1300, 700, 0.8, 0.07, 0.6, 0.1); } };
  let passing1 = false; function pass(v, d) {      // a train that goes by somebody on foot, v fast and d meters off
    if (ride) return; const near = d < 130 && v > 0.2; if (!near) { if (passing1) { passing1 = false; hush(); } return; } if (!awake()) return; passing1 = true; const now = AUD.ctx.currentTime, k = clamp(v / 26, 0, 1.2), g = 1 / (1 + Math.pow(d / 16, 1.6)), set = (p, x, s = 0.1) => p.setTargetAtTime(x, now, s); set(N.g.gain, document.hidden ? 0 : 0.95); set(N.roll.b.frequency, 130 + 420 * k); set(N.roll.v.gain, 0.62 * Math.pow(k, 0.7) * g); set(N.air.b.frequency, 520 + 900 * k); set(N.air.v.gain, 0.10 * k * g); const f = 48 + v * 31; set(N.m1.o.frequency, f, 0.03); set(N.m1.b.frequency, 300 + f * 1.4); set(N.m1.v.gain, 0.020 * g * win(0.05, 1.5, v)); set(N.m2.o.frequency, f * 2.52, 0.03); set(N.m2.b.frequency, 2400); set(N.m2.v.gain, 0.010 * g * win(0.05, 1.5, v));
  }
  const hush = () => { if (N) for (const v of [N.roll, N.air, N.cave, N.m1, N.m2]) v.v.gain.setTargetAtTime(0, AUD.ctx.currentTime, 0.18); };
  document.addEventListener('visibilitychange', () => { if (ride && N && document.hidden) N.g.gain.setTargetAtTime(0, AUD.ctx.currentTime, 0.05); });

  // ----------------------------------------------------------------------------- the ride
  function ready(from) { const to = STOPS[from].to; if (!TOWNS[to]) makeTown(to); cabin(); if (land()) laid(() => { if (bare(COUNTRY)) COUNTRY.make(); ends(); meet(); }); lid(from, STOPS[from].out); lid(to, STOPS[to].in); }
  function begin(from = TOWN.id, foot = null) {
    if (ride || !STOPS[from]) return; ready(from); man.on = man.off = false; trips++; NAV.close(); BIGMAP.close(); BIGMAP.half(false); for (const k in keys) keys[k] = false; for (const k in held) held[k] = false; if (document.activeElement && document.activeElement.blur) document.activeElement.blur(); Object.assign(view, { yaw: 0, pitch: 0, y: 0, p: 0, gy: 0, gp: 0, own: 0, drag: null });
    const p = plan(from, foot); ride = { from, to: STOPS[from].to, foot, spot: p.spot, t: 0, i: 0, list: p.list, b0: p.b0, v: 0, a: 0, lean: 0, dark: 0, cut: -1, hold: false, told: {} }; near = -1; said = ''; ui.to.textContent = '2 Line to ' + STOPS[ride.to].sign; document.body.classList.add('riding'); ui.ask.classList.remove('on'); shown = '';
  }
  function aside() { if (ride.gone) return; ride.gone = true; if (ride.foot) { FOOT.hold(true); FOOT.board(); FOOT.fig.show(true); } else CITY.board(); RAIL.lend(); }      // the player is off the street, and the town's own train off the line
  function change() {              // one town for the other, where neither can be seen. The car is put at the curb by the other station
    if (TOWN.id === ride.to) return; aside(); rail(ride.from).back(); useTown(ride.to); if (ride.foot) { const q = ride.spot; P.x = q.x; P.z = q.z; P.h = q.h; LINKS.track(P.x, P.z); RAIL.lend(); return; } const c = STOPS[ride.to].car; CITY.alight(c[0], c[1], c[2] * D2R); LINKS.track(P.x, P.z); TRAF.clear(P.x, P.z, 24); RAIL.lend();
  }
  function land1() { if (ride.down) return; ride.down = true; FOOT.alight(ride.spot); FOOT.hold(true); }      // on foot in the other town, on its platform (it is black; the film has the figure for a moment yet)
  function skip() { if (ride && ride.cut < 0) ride.cut = 0; }
  function end(cut) {              // the car at the curb, and the player in it (cut: the rest of the ride was skipped)
    const r = ride, S = STOPS[r.to], N_ = land(); if (N_ && !bare(N_)) N_.show(false); change(); lid(r.from, STOPS[r.from].out).visible = lid(r.to, S.in).visible = false; cabin().G.visible = false; if (r.foot) { land1(); FOOT.hold(false); if (cut) FOOT.put(r.spot.x, r.spot.z, r.spot.h, r.spot.up); FOOT.fig.show(true); } else { FOOT.fig.show(false); if (cut) TRAF.clear(P.x, P.z, 9); }
    RAIL.back(S.in.k, r.b0, S.in.way); ride = null; calm = 0.9; hush(); say(''); document.body.classList.remove('riding', 'held'); camera.up.set(0, 1, 0); if (cut || (S.dark && !r.foot)) veil = 1; else FX.glide(r.foot ? 0.8 : 1.25); camInit = false; updateCamera(0.016); FX.cam(0.016); for (const k in keys) keys[k] = false;
    toast('Welcome to ' + townName(), '#12798a', 3.2); chime([523, 784, 1047]);
  }
  function play(dt) {              // how everything stands at this moment
    const r = ride, L = r.list; let i = 0, t = r.t; while (i < L.length && t >= L[i].T) t -= L[i++].T; if (i >= L.length) { end(false); return; }
    while (r.i < i) { r.i++; const p = L[r.i]; if (p.in) p.in(); } const S = L[i]; S.at(t, dt); board(t);
    let b = 0; if (L[i + 1] && L[i + 1].black) b = Math.max(b, 1 - (S.T - t) / 0.22); if (S.black) b = Math.max(b, 1 - (t - 0.05) / 0.32); if (!L[i + 1] && STOPS[r.to].dark && !r.foot) b = Math.max(b, 1 - (S.T - t) / 0.2); if (r.cut >= 0) b = Math.max(b, r.cut / 0.2); dip(+clamp(b, 0, 1).toFixed(3));
    if (S.id === 'wait' && t > 0.15 && !r.told.bell) { r.told.bell = 1; if (heard()) { bell(622, 0.12, 0); bell(622, 0.12, 0.34); } } if (S.id === 'wait' && t > HALT + 0.05 && !r.told.open) { r.told.open = 1; if (heard()) { bell(784, 0.09, 0, 0.5); bell(988, 0.09, 0.2, 0.6); doorsOpen(); } } if (S.id === 'out' && !r.foot && !r.told.shut) { r.told.shut = 1; if (heard()) doorsShut(); } if ((S.id === 'home' || S.id === 'step') && t > 1.55 && !r.told.home) { r.told.home = 1; if (heard()) doorsOpen(); }
    sound(dt, S.id);
  }
  function frame(dt) { if (!ride) return; if (!ride.hold) ride.t += dt; if (ride.cut >= 0 && (ride.cut += dt) > 0.24) { end(true); return; } play(dt); }
  // the town the player is leaving, or coming to, goes on (none of them while the country is on the screen)
  function step(dt, t) { if (!world.visible) return; updateSignals(t); DYN.length = 0; TRAF.update(dt, t); PEDS.update(dt, t); updateRail(dt, t); WRECK.update(dt); DEBRIS.update(dt); SKID.update(dt); SMOKE.update(dt); PLATFORM.step(dt, t); }

  // ----------------------------------------------------------------------------- at the station: a sign over the place to stop, and what E does there
  function face() {                // the front of a train on a round shield, as the marks of 75_marks.js are drawn
    const c = mkCanvas(256, 256), g = c.getContext('2d'); g.lineJoin = 'round'; const drop = r => { g.beginPath(); g.arc(128, 112, r, Math.PI * 0.80, Math.PI * 0.20); g.lineTo(128, 112 + r * 1.36); g.closePath(); }, box = (x, y, w, h, a, b) => { g.beginPath(); g.moveTo(x + a, y); g.lineTo(x + w - a, y); g.quadraticCurveTo(x + w, y, x + w, y + a); g.lineTo(x + w, y + h - b); g.quadraticCurveTo(x + w, y + h, x + w - b, y + h); g.lineTo(x + b, y + h); g.quadraticCurveTo(x, y + h, x, y + h - b); g.lineTo(x, y + a); g.quadraticCurveTo(x, y, x + a, y); g.closePath(); };
    g.shadowColor = 'rgba(0,0,0,0.55)'; g.shadowBlur = 14; g.shadowOffsetY = 5; g.fillStyle = '#ffffff'; drop(98); g.fill(); g.shadowColor = 'transparent'; const s = g.createLinearGradient(0, 24, 0, 214); s.addColorStop(0, '#3a90cb'); s.addColorStop(0.55, BLUE); s.addColorStop(1, '#0a4d7c'); g.fillStyle = s; drop(85); g.fill(); g.strokeStyle = 'rgba(0,0,0,0.20)'; g.lineWidth = 3; g.beginPath(); g.arc(128, 112, 71, 0, 6.283); g.stroke();
    g.shadowColor = 'rgba(0,0,0,0.4)'; g.shadowBlur = 5; g.shadowOffsetY = 3; g.fillStyle = '#ffffff'; box(92, 62, 72, 82, 22, 12); g.fill(); g.shadowColor = 'transparent'; g.fillStyle = BLUE; box(101, 78, 54, 32, 9, 4); g.fill(); g.fillRect(112, 67, 32, 5); for (const x of [105, 151]) { g.beginPath(); g.arc(x, 128, 6, 0, 6.283); g.fill(); } g.strokeStyle = '#ffffff'; g.lineWidth = 7; g.lineCap = 'round'; g.beginPath(); g.moveTo(104, 152); g.lineTo(92, 168); g.moveTo(152, 152); g.lineTo(164, 168); g.stroke(); g.lineWidth = 5; g.beginPath(); g.moveTo(102, 160); g.lineTo(154, 160); g.stroke(); return texFrom(c, { aniso: 4 });
  }
  const SIGNS = {}; let tex = null;
  function sign(id) { if (SIGNS[id]) return SIGNS[id]; const S = STOPS[id], G = new THREE.Group(), s = MARKS.sprite(tex || (tex = face()), 2.0), b = MARKS.bay(2.3, 5.2, BLUE); s.position.y = 3.5; b.position.y = 0.035; b.rotation.y = S.at[2] * D2R; G.add(s); G.add(b); G.position.set(S.at[0], 0, S.at[1]); const d = MARKS.sprite(tex, 1.7); const m = S.mark || [...S.door, 5.4]; d.position.set(m[0] - S.at[0], m[2], m[1] - S.at[1]); G.add(d); G.car = s; G.door = d; d.visible = false; TOWNS[id].world.add(G); return SIGNS[id] = G; }
  function why() {                 // why the player cannot take the train just now, or ''
    const S = STOPS[TOWN.id]; if (!S) return ''; const to = TOWN_INFO[S.to].name; return TRAF.chase.n > 0 || CITY.wanted() ? 'No train with the police after you' : MISSION.on() ? 'No train during a job' : HUNT.on() ? 'No train during a Manhunt' : CHASE.on() ? 'No train during a Pursuit' : CITY.working() ? 'Finish the work in hand before you take the train' : CITY.barred({ to: S.to }) ? 'The 2 Line to ' + to + (noTown(S.to) ? ' is not running today' : ' is not running yet. The story opens it ' + CITY.opensIn(S.to)) : '';
  }
  function offer() {
    const S = STOPS[TOWN.id]; if (ride || AFOOT || !S || !RAIL || MODE !== 'drive' || Math.hypot(P.x - S.at[0], P.z - S.at[1]) > REACH || Math.hypot(P.v, P.kl) > 1.3 || CITY.fading() || CITY.done() || CITY.mapOpen() || CITY.held()) return null; const no = why();
    return { text: no || 'Take the train to ' + TOWN_INFO[S.to].name, no: !!no };
  }
  function rest(dt) { if (ride) return; if (veil > 0) { veil = Math.max(0, veil - dt / 0.35); dip(+veil.toFixed(3)); } else if (dips > 0) dip(0); if (calm > 0) calm -= dt; }      // each frame without a ride, whatever else is going on: the last of a dip to black
  function signs(dt) {             // each frame of the street: the sign, and the line on the screen
    if (STOPS[TOWN.id] && RAIL) { const g = sign(TOWN.id); g.visible = !MISSION.on() && !HUNT.on() && !CHASE.on(); g.car.visible = !AFOOT; g.door.visible = AFOOT && !FOOT.above() && Math.hypot(P.x - STOPS[TOWN.id].door[0], P.z - STOPS[TOWN.id].door[1]) > 6; }
    const o = offer(), s = o ? o.text : ''; if (s !== shown) { shown = s; ui.ask.classList.toggle('on', !!s); if (s) { ui.text.textContent = s; ui.ask.classList.toggle('no', o.no); } }
  }
  const OUT = { Space: 1, Enter: 1, NumpadEnter: 1, Escape: 1 };
  function key(e) {
    if (!ride && OUT[e.code] && (calm > 0 || (e.repeat && e.code === last))) { e.preventDefault(); return true; }      // (pressed twice, or held down, to be rid of the ride: that is not meant for the street)
    if (!ride) { if (e.code !== 'KeyE' || e.repeat || e.ctrlKey || e.metaKey || e.altKey) return false; const o = offer(); if (!o) return false; e.preventDefault(); audioKick(); if (!o.no) begin(); return true; }
    const c = e.code; if (e.ctrlKey || e.metaKey || e.altKey || /^F\d/.test(c)) return true; e.preventDefault(); if (e.repeat) return true;      // (what the browser itself does with a key stays as it is)
    if (OUT[c]) { last = c; skip(); } else if (LOOK[c]) held[LOOK[c]] = true; else if (c === 'KeyZ') toggleSound(); return true;
  }
  const stops = id => { const S = STOPS[id]; return S && TOWN_DATA[id].rail ? [{ name: S.name, sign: S.sign, to: S.to, x: S.at[0], z: S.at[1], h: S.at[2], door: S.door, shut: CITY.barred({ to: S.to }) }] : []; };
  function make() {                // what the ride needs is made behind the loading screen, a piece at a time
    if (typeof CABIN !== 'undefined' && !CABIN.made && !stand) { cabin(); return true; } if (land() && bare(COUNTRY)) { laid(() => COUNTRY.make()); return true; } if (land() && !LIDS.land) { laid(ends); return true; } if (land() && !met) { laid(meet); return true; } for (const id in STOPS) if (TOWNS[id]) { for (const q of [STOPS[id].out, STOPS[id].in]) if (!LIDS[id + q.k]) { lid(id, q); return true; } if (!SIGNS[id]) { sign(id); return true; } } return false;
  }
  return { offer, why, key, chimes, pass, on: () => !!ride, step, frame, rest, signs, stops, make, begin, skip, STOPS, lid,
    to(t, from) { if (ride && t < ride.list.slice(0, ride.i).reduce((s, q) => s + q.T, 0)) { from = ride.from; end(true); } if (from && TOWN.id !== from && !ride) useTown(from); if (!ride) begin(); ride.hold = true; ride.t = t; play(0); },      // (for looking at one moment of the ride, 90_main.js: test pages)
    state: () => ride ? { t: +ride.t.toFixed(2), at: ride.list[ride.i].id, v: +ride.v.toFixed(1), a: +ride.a.toFixed(2), lean: +(ride.lean || 0).toFixed(2), dark: +ride.dark.toFixed(2), town: TOWN.id, T: ride.list.map(q => q.id + ' ' + q.T.toFixed(1)).join(', '), all: +ride.list.reduce((s, q) => s + q.T, 0).toFixed(1) } : null };
})();
