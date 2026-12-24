// =====================================================================================
// Who sits at the wheel: the player's own character (49_avatar.js), in whatever car is being driven. There is one figure for all of them, which moves over when the car is changed, and it is only
// made again when the character is. How somebody sits is worked out for each car and each character: how high the seat is and how far it leans, so that they look over the dash and fit under the roof,
// how far forward it stands, so that their arms reach the wheel, and whether the hat stays on.
//   DRIVER.frame(car, seen, own)   before each picture (headLight, 60_car.js): the driver of this car, seen from outside, or not to be seen; own: seen with their own eyes, which is to say, their arms
//   DRIVER.hands(v, m, out, up, ahead)   turns the numbers of an arm (m: 1 right, -1 left) so that its hand closes round a point, measured from the shoulder in the space of the trunk
//   DRIVER.sat(car)           how they sit in it: { y, z: where the hip is (in the car's space), t: how far they lean back, s: how large they are drawn, hat: whether it is on }
// On the home screen they stand by the car, leaning on its fender, where there is a curb to stand at and nothing in the way; anywhere else they stay at the wheel.
// =====================================================================================
const DRIVER = (() => {
  const F = new AVATAR.Figure(null), V = F.v, X = -0.37, RIM = { y: 0.96, z: 0.47, r: 0.182, t: 0.44 };      // RIM: the middle of the steering wheel in the sedan, its radius, how far its top leans away (60_car.js, buildCar)
  F.root.visible = false; for (const k in F.mesh) { F.mats[k].userData.cast = F.mesh[k].castShadow; F.mesh[k].castShadow = false; if (F.mesh[k].renderOrder > 5) F.mesh[k].renderOrder = 5; }      // (what can be seen through is drawn before the car's own glass)

  // ----------------------------------------------------------------------------- joints (the figure at rest: 49_avatar.js). Angles are measured from hanging straight down, forward and up
  const UP = [-0.273, 0.004], len = Math.hypot, _mi = new THREE.Matrix4();      // UP: from the shoulder to the elbow. FORE: from there to the middle of what the closed hand holds; GRIP: how far that lies out from the shoulder
  // to: from the shoulder, [out, up, ahead], in the space of the trunk. An arm has three ways to turn (the elbow bent, the whole of it out, the whole of it forward), and that is just what it takes to get to a point
  let FORE = [-0.332, 0.022], GRIP = -0.006;
  function hands(v, m, out, up, ahead) {
    const i = m > 0 ? 0 : 1, a = len(...UP), b = len(...FORE), D = clamp(len(up, ahead) ** 2 + out * out - GRIP * GRIP, (a - b) ** 2 + 0.01, (a + b) ** 2 * 0.9985), e = Math.max(0.02, Math.acos(clamp((D - a * a - b * b) / (2 * a * b), -1, 1)) + Math.atan2(UP[1], -UP[0]) - Math.atan2(FORE[1], -FORE[0]));
    const c = Math.cos(e), s = Math.sin(e), y = UP[0] + FORE[0] * c + FORE[1] * s, z = UP[1] + FORE[1] * c - FORE[0] * s, q = len(GRIP, y), r = Math.asin(clamp(out / q, -1, 1)) - Math.atan2(GRIP, -y); v[8 + i * 2] = r; v[9 + i * 2] = e; v[3 + i * 4] = Math.atan2(ahead, -up) - Math.atan2(z, -(y * Math.cos(r) + GRIP * Math.sin(r)));
  }
  // the hand of this side closed round a point of the figure's space, the forearm turned by so much (as v[24] tells it)
  function hold1(v, m, p, turn) {
    const C = F.made.held.C, J = v[16], x = J + 0.027, a = -turn, c = Math.cos(a), s = Math.sin(a), u = C[0] - x, w = C[2] - 0.014; FORE = [C[1] - 1.122, 0.014 + w * c - u * s + 0.008]; GRIP = x + u * c + w * s - J; v[m > 0 ? 24 : 25] = turn; v[m > 0 ? 26 : 27] = v[m > 0 ? 28 : 29] = 0;
    _hq.set(p[0], p[1], p[2]).applyMatrix4(_mi); let { x: X, y, z } = _hq; { const cc = Math.cos(v[12]), ss = Math.sin(v[12]), q = y - 0.95; y = q * cc + z * ss; z = z * cc - q * ss; } { const cc = Math.cos(v[13]), ss = Math.sin(v[13]), q = X; X = q * cc - z * ss; z = z * cc + q * ss; } hands(v, m, m * X - J, y - 0.445, z + 0.012);      // (out of the hips, the lean and the twist)
  }

  // ----------------------------------------------------------------------------- hands closed round the rim
  // A hand at rest hangs with the palm toward the thigh, the fingers side by side along z (the thumb's side ahead). The rim goes through it somewhat across: at the first finger it lies further out than at the last. P: every point of their body (HUMAN).
  // -> { put(p, n, v, m): moves the corner that begins at v of these positions and normals, of the right hand (m: 1) or the left one; C: the middle of what the hand holds, at rest }
  const BAR = 0.0171, SLANT = 0.42, BENT = 0.40, WRIST = [0.866, 0.020];      // BAR: how thick the rim is; SLANT: how far across it lies in the palm; BENT: how far the hand is bent at the wrist, the knuckles down (radians); WRIST: where (up, ahead)
  function hold(P) {
    const at = (k, e) => HUMAN.at('finger' + k + '.R.' + e, P), SM = smooth01, FING = [2, 3, 4, 5].map(k => [at(k + '-1', 'head'), at(k + '-2', 'head'), at(k + '-3', 'head'), at(k + '-3', 'tail')]), palm = (FING[1][0][0] + FING[2][0][0]) / 2 - 0.0215, cz = (FING[1][0][2] + FING[2][0][2]) / 2, cy = (FING[1][0][1] + FING[2][0][1]) / 2 + 0.013, C = [palm - BAR, cy, cz];
    // each finger as four joints and the ways its three bones point (angles in the plane across the rim: 0 straight down, a quarter turn is inward), at rest and round the rim
    const F4 = FING.map((J, i) => {
      const c = [C[0], cy - Math.tan(SLANT) * (J[0][2] - cz)], thick = [0.0092, 0.0095, 0.0090, 0.0078][i], r = BAR + thick, len3 = [0, 1, 2].map(q => len(J[q + 1][0] - J[q][0], J[q + 1][1] - J[q][1], J[q + 1][2] - J[q][2])), rest = [0, 1, 2].map(q => Math.atan2(-(J[q + 1][0] - J[q][0]), -(J[q + 1][1] - J[q][1]))), to = [], K = [[J[0][0], J[0][1]]];
      for (let q = 0; q < 3; q++) { const [x, y] = K[q], dx = c[0] - x, dy = c[1] - y, d = Math.max(len(dx, dy), r * 1.001); let a = Math.atan2(-dx, -dy); if (a < -0.6) a += 6.2831853; a -= Math.asin(r / d); a += [-0.16, 0, 0.10][q]; a = clamp(a, (q ? to[q - 1] : rest[0]) + 0.02, (q ? to[q - 1] : rest[0]) + [1.45, 1.75, 1.25][q]); to.push(a); K.push([x - Math.sin(a) * len3[q], y - Math.cos(a) * len3[q]]); }
      return { J, K, rest, to, len3, z: J[0][2], splay: [0, 1, 2, 3].map(q => J[q][2] - J[0][2]) };
    }), T = [at('1-1', 'head'), at('1-2', 'head'), at('1-3', 'head'), at('1-3', 'tail')];
    const turn3 = (v, k, a) => { const c = Math.cos(a), s = Math.sin(a), q = V3.cross(k, v), d = V3.dot(k, v) * (1 - c); return [v[0] * c + q[0] * s + k[0] * d, v[1] * c + q[1] * s + k[1] * d, v[2] * c + q[2] * s + k[2] * d]; }, thumb = (() => { const e = V3.unit([-0.30, Math.cos(SLANT), Math.sin(SLANT)]), to = [0, 1, 2].map(i => C[i] + [0, -Math.sin(SLANT), Math.cos(SLANT)][i] * 0.056 + e[i] * (BAR + 0.0085)), u = V3.unit(V3.sub(T[3], T[0])), w = V3.unit(V3.sub(to, T[0])), k = V3.cross(u, w), l = len(...k); return { k: l > 1e-6 ? V3.unit(k) : [0, 1, 0], a: Math.atan2(l, V3.dot(u, w)) }; })();
    const spin = (o, x, y, a) => { const c = Math.cos(a), s = Math.sin(a), u = x - o[0], v = y - o[1]; return [u * c + v * s, v * c - u * s]; };      // a: further inward, seen along the rim
    const nearest = (J, x, y, z) => { let best = 9, s = 0; for (let q = 0; q < 3; q++) { const A = J[q], B = J[q + 1], ux = B[0] - A[0], uy = B[1] - A[1], uz = B[2] - A[2], t = ((x - A[0]) * ux + (y - A[1]) * uy + (z - A[2]) * uz) / (ux * ux + uy * uy + uz * uz), k = clamp(t, q ? 0 : -1, q < 2 ? 1 : 1.5), d = len(x - A[0] - ux * k, y - A[1] - uy * k, z - A[2] - uz * k); if (d < best) { best = d; s = q + k; } } return [best, s]; };
    const cw = Math.cos(-BENT), sw = Math.sin(-BENT), bend = (y, z) => { const u = y - WRIST[0], v = z - WRIST[1]; return [WRIST[0] + u * cw + v * sw, WRIST[1] + v * cw - u * sw]; };
    function put(p, n, v, m) {
      let x = p[v] * m, y = p[v + 1], z = p[v + 2], nx = n[v] * m, ny = n[v + 1], nz = n[v + 2]; const x0 = x, y0 = y, z0 = z;
      let f = null, s = 0, d = 9; for (const q of F4) { const [e, t] = nearest(q.J, x0, y0, z0); if (e < d) { d = e; f = q; s = t; } } const [dt, st] = nearest(T, x0, y0, z0);
      if (f && s > -0.35 && !(dt < d && st > 0.2) && d < 0.022) {      // on a finger: the bone it is on, and near a joint a little of the next one
        const w1 = SM(-0.22, 0.22, s), w2 = SM(0.78, 1.22, s), w3 = SM(1.78, 2.22, s), W = [w1 - w2, w2 - w3, w3]; let X = x0 * (1 - w1), Y = y0 * (1 - w1), Z = z0, NX = nx * (1 - w1), NY = ny * (1 - w1);
        for (let q = 0; q < 3; q++) { if (W[q] <= 0) continue; const a = f.to[q] - f.rest[q], u = spin(f.J[q], x0, y0, a), w = spin([0, 0], nx, ny, a); X += (f.K[q][0] + u[0]) * W[q]; Y += (f.K[q][1] + u[1]) * W[q]; NX += w[0] * W[q]; NY += w[1] * W[q]; }
        { const k = clamp(s, 0, 2.999), q = Math.floor(k); Z = z0 - lerp(f.splay[q], f.splay[q + 1], k - q) * 0.75 * w1; } x = X; y = Y; z = Z; nx = NX; ny = NY;
      } else if (st > 0 && dt < 0.026) {      // the thumb: turned about its root until it lies along the near side of the rim
        const g = thumb.a * SM(0.0, 1.0, st), q = turn3([x - T[0][0], y - T[0][1], z - T[0][2]], thumb.k, g), w = turn3([nx, ny, nz], thumb.k, g); x = T[0][0] + q[0]; y = T[0][1] + q[1]; z = T[0][2] + q[2]; nx = w[0]; ny = w[1]; nz = w[2];
      }
      if (y0 < 0.89) { const k = SM(0.888, 0.846, y0), [a, b] = bend(y, z), c = Math.cos(-BENT * k), e = Math.sin(-BENT * k); y = lerp(y, a, k); z = lerp(z, b, k); const g = ny; ny = g * c + nz * e; nz = nz * c - g * e; }
      const l = len(nx, ny, nz) || 1; p[v] = x * m; p[v + 1] = y; p[v + 2] = z; n[v] = nx / l * m; n[v + 1] = ny / l; n[v + 2] = nz / l;
    }
    const q = bend(C[1], C[2]); return { put, C: [C[0], q[0], q[1]] };
  }

  // ----------------------------------------------------------------------------- how they sit
  // the highest points of head, hair (which gives a little under a roof) and hat, on a grid of two centimeters: [[x, y, z], ...]; and how far their back stands out behind the hip
  function crown(o) {
    if (o.crown) return o; const M = new Map(); o.back = -0.09; for (const k in o.geo) { const g = o.geo[k].attributes, P = g.position.array, J = g.aJ.array; for (let i = 0, j = 0; i < P.length; i += 3, j += 4) { if (J[j] > 0.5) continue; const x = P[i], y = P[i + 1] - (k === 'hair' ? 0.03 : 0), z = P[i + 2]; if (J[j + 2] > 0.5) { if (y < 1.62) continue; const q = Math.round(x * 50) + ',' + Math.round(z * 50), w = M.get(q); if (!w || w[1] < y) M.set(q, [x, y, z]); } else if (y > 0.98 && y < 1.34 && z < o.back) o.back = z; } }
    o.crown = [...M.values()]; return o;
  }
  // what they wear for it: no rucksack; and for the race a helmet in the colors of the car (49_avatar_work.js), with nothing under it that would stand out through it
  const RACING = { hair: 'bald', beard: 'none', phones: 'none', earring: 'none', glasses: 'none' };
  function dressed(race) {
    const c = Object.assign({}, AVATAR.me); if (AVATAR.BY.bag) c.bag = AVATAR.BY.bag.def; if (!race || !AVATAR.BY.hat) return c; for (const k in RACING) if (AVATAR.ITEMS[k] && AVATAR.ITEMS[k][RACING[k]]) c[k] = RACING[k];
    const q = C(RIDE.color), l = q.r * 0.3 + q.g * 0.6 + q.b * 0.1; return Object.assign(c, { hat: 'helmet', hatC: RIDE.color, hat2: RIDE.kit && RIDE.kit.stripes !== undefined ? RIDE.kit.stripes : l > 0.45 ? 0x15161a : 0xf3f3ee });
  }
  const FIT = new Map();
  // Where somebody sits at the wheel of a car. tall: how tall they are (1: as the figure is made); K: the highest points of their head, [[x, y, z], ...], at rest; joint: how far out their shoulders are
  // -> { y, z: their hip, in the car's space; t: how far they lean back; s: how large they are drawn; gap: what is left over the head; low: how much lower the seat is than they would like }
  function place(cg, tall, K, joint) {
    const S = cg.S, { oy, oz } = cg, line = cg.low ? 0.012 : 0.028, room = 0.012, fy = cg.fy === undefined ? Math.max(S.botF(0) + 0.05, 0.26) : cg.fy;
    // how much is left between the head and the lining of the roof, sitting so: y, z: the hip; t: leaning back; s: how large. The head is held level
    const gap = (y, z, t, s) => { const c = Math.cos(t), d = Math.sin(t); let g = 9; for (const p of K) { const h = 0.60 * c - 0.01 * d + p[1] - 1.5, w = -0.60 * d - 0.01 * c + p[2] + 0.01; g = Math.min(g, S.roof(X + p[0] * s, z + w * s) - line - (y + h * s)); } return g; };
    const eye = t => 0.60 * Math.cos(t) + 0.1415, over = 0.4 * clamp(S.roof(X, -0.1 + oz) - 1.48 - oy, 0, 0.16), want = 1.262 + oy + over, lo = fy + 0.085, hi = 0.645 + oy + over;      // (over: in a tall car one sits a little higher)
    // forward enough for the arms to be a little bent
    const ahead = (y, t, s) => { const sh = [y + (0.495 * Math.cos(t) - 0.012 * Math.sin(t)) * s, (-0.495 * Math.sin(t) - 0.012 * Math.cos(t)) * s], D = 0.565 * s, dy = RIM.y + oy - sh[0], dx = Math.abs(RIM.r - joint * s); return clamp(RIM.z + oz - Math.sqrt(Math.max(0.05, D * D - dy * dy - dx * dx)) - sh[1], -0.12 + oz, 0.14 + oz); };
    let best = null; const t0 = 0.23, t1 = cg.low ? 0.52 : 0.40;
    for (let k = 0; k <= 12 && !best; k++) { const s = Math.min(1, tall) * 0.965 * (1 + Math.max(0, tall - 1) * 0.6) * (1 - 0.012 * Math.max(0, k - 4)), t = lerp(t0, t1, Math.min(1, k / 4)); let y = clamp(want - eye(t) * s, lo + 0.02, hi); for (let n = 0; n < 6; n++) { const g = gap(y, ahead(y, t, s), t, s) - room; if (g >= 0) { best = { y, t, s }; break; } if (y <= lo) break; y = Math.max(lo, y + g - 0.001); } }
    if (!best) best = { y: lo, t: t1, s: tall * 0.82, tight: true }; best.z = ahead(best.y, best.t, best.s); best.gap = gap(best.y, best.z, best.t, best.s); best.low = clamp(want - eye(best.t) * best.s, lo, hi) - best.y; return best;
  }
  // the same told as AVATAR.MOVE.sit(figure, 'wheel', ...) wants it: the wheel, the floor and the pedals, seen from the point of the seat they sit on, in the figure's own measure
  const reach = (cg, o, t = o.t) => { const s = o.s, y0 = o.y - 0.112 * s; return { lean: t / 0.92, wheel: [0, (RIM.y + cg.oy - y0) / s, (RIM.z + cg.oz - o.z) / s, RIM.r / s, RIM.t], floor: (y0 - (cg.fy === undefined ? 0.28 : cg.fy)) / s, pedal: clamp((0.70 + cg.oz - o.z) / s, 0.50, 0.76) }; };
  function fit(car, c) { const key = car.cg.type + F.key; let o = FIT.get(key); if (o) return o; o = place(car.cg, F.tall, crown(F.made).crown, F.v[16]); o.tris = F.tris; if (FIT.size > 60) FIT.clear(); FIT.set(key, o); return o; }
  const NOHAT = { hat: 'none' };
  function sit(car, race, own) {   // dressed for this car, and in its seat. From outside they are small, and a rougher dress does; their own arms they see from close by
    const c = dressed(race), k = own ? 0 : rough(); F.dress(c, k); let o = fit(car, c); o.hat = true;
    if (AVATAR.ITEMS.hat && AVATAR.ITEMS.hat.none && c.hat !== 'none' && c.hat !== 'helmet' && (o.low > 0.07 || o.t > 0.26)) { F.dress(Object.assign({}, c, NOHAT), k); const q = fit(car, c); if (q.low < o.low - 0.03 || q.t < o.t - 0.05 || q.s > o.s + 0.03) { o = q; o.hat = false; } else F.dress(c, k); }      // (nobody slides down in their seat for the sake of a hat)
    chair(car, o); return o;
  }
  function chair(car, o) {         // the seat, made where they sit
    const key = car.cg.type + [o.y, o.z, o.t, o.s].map(v => v.toFixed(3)); if (car.seatKey === key) return; const n = [Math.sin(o.t), Math.cos(o.t)], q = o.y - 0.105 * o.s - 0.075, back = crown(F.made).back, pb = new PB('cloth');
    // the plane of its back goes along theirs: n points out of it, ahead and up; 0.056: how thick the cushion on it is
    const z = o.z + ((o.y - (q + 0.075)) * n[0] - (-back - 0.012) * o.s - 0.056) / n[1] + 0.20; carChair((k, r) => pb.as(k, r), q, z, o.t, -1); if (car.seatKey) car.seat.geometry.dispose(); car.seatKey = key; car.seat.geometry = share(carHub(pb.geom()));
  }

  // ----------------------------------------------------------------------------- by the car, on the home screen
  const spot = new THREE.Mesh(carFlat, manSpot); spot.renderOrder = 2; spot.visible = false; let by = null;      // spot: the dark under their feet; by: where they stand, or that there is no room to
  const throws = yes => { for (const k in F.mesh) F.mesh[k].castShadow = yes && !!F.mats[k].userData.cast; };
  function roomBy(car) {           // by the front wheel on the side of the curb. Not where anything could drive by, and not out on a road between the towns
    const S = car.cg.S, s = car.cg.spec, z = lerp(s.axF, s.doors[0], 0.42), d = S.atZ(z), top = S.col(d).yt, y = Math.min(top - 0.03, 0.88), x = S.skin(d, S.uOf(d, y))[0], c = Math.cos(P.h), n = Math.sin(P.h), at = (a, b) => [P.x + c * a + n * b, P.z - n * a + c * b], o = { x: P.x, z: P.z, h: P.h, car, ok: false, side: x, along: z, top };
    if (Math.abs(P.v) > 0.05 || (LINKS.me && LINKS.out(LINKS.me.q, LINKS.me.s) > 6) || !world.visible) return o; const q = at(x + 0.32, z); let edge = false; for (let e = 0.4; e < 1.55; e += 0.1) { const p = at(x + e, z); if (!onRoad(p[0], p[1])) edge = true; }
    if (!edge || !onGroundS(q[0], q[1]) || !FOOT.free(q[0], q[1], LINKS.y(q[0], q[1]))) return o; for (const t of TRAF.cars) if (Math.hypot(t.x - q[0], t.z - q[1]) < 2.6) return o; o.ok = true; return o;
  }
  const gaze = (car, x, y, z, h, s) => { _hq.copy(camera.position); car.root.worldToLocal(_hq); const u = _hq.x - x, w = _hq.z - z, c = Math.cos(h), n = Math.sin(h); return [(u * c - w * n) / s, (_hq.y - y) / s, (u * n + w * c) / s]; };      // where the camera is, as somebody who stands there sees it
  function standBy(car) {          // -> whether they do
    if (!by || by.car !== car || Math.hypot(by.x - P.x, by.z - P.z) > 0.3) by = roomBy(car); if (!by.ok) return false; F.dress(AVATAR.me); part(''); if (F.root.parent !== car.root) { car.root.add(F.root, spot); throws(true); at = null; } F.root.visible = spot.visible = true;
    const T = performance.now() / 1000, dt = clamp(T - now.t, 0, 0.1), w = Math.min(1, dt * 4), s = F.tall, turn = 1.32, br = Math.sin(T * 1.45), way = Math.sin(T * 0.37), M = AVATAR.MOVE, st = AVATAR.me.stance; now.t = T;
    _hq.copy(camera.position); car.root.worldToLocal(_hq); let a = Math.atan2(_hq.x - by.side - 0.2, _hq.z - by.along) - turn; a -= Math.round(a / 6.2831853) * 6.2831853; const k = smooth01(1.75, 1.15, Math.abs(a)), idle = 0.35 * Math.sin(T * 0.21); ease('look', lerp(idle, clamp(a, -1.05, 1.05), k), w); ease('twist', now.look * 0.16, w); ease('down', lerp(0.10, -0.01, k), w);
    // the weight on one leg, out from the car; the other one crossed in front of it, on its toes
    V.fill(0); V[16] = F.made.kit.S.joint; M.hips(F, 0.012 * way, -0.045, 0, 0.03 * way, 0.045, 0.10); _mi.copy(F.hip).invert(); const from = q => { _hq.set(q[0], q[1], q[2]).applyMatrix4(_mi); return [_hq.x, _hq.y, _hq.z]; }, R = M.roll(0), L = M.roll(-0.62); M.leg(V, 1, from([0.085, R[0], 0.270 + R[1]]), 0.10, 0.16, 0); M.leg(V, -1, from([0.150, L[0], 0.335 + L[1]]), -0.62 + 0.10, 0.02, L[2]);
    V[12] = 0.045 - 0.006 * br; V[21] = 0.045; V[13] = now.twist; V[14] = now.look - now.twist; V[15] = 0.05 + now.down; V[20] = 0.03; V[38] = 0.5 + 0.5 * br;
    // the arms as they like to hold them; else a hand on the edge of the fender, if it is as high as that, and the other in a pocket
    const J = V[16], arm = (m, p, P, turn, bent, close) => { const A = M.arm(m, [m * (p[0] - J), p[1] - 1.395, p[2] + 0.012], [m * P[0], P[1], P[2]], J), i = m > 0 ? 0 : 1; V[3 + 4 * i] = A[0]; V[8 + 2 * i] = A[1]; V[9 + 2 * i] = A[2]; V[28 + i] = A[3]; V[24 + i] = turn; V[26 + i] = bent; V[18 + i] = close; }, sole = F.made.kit.sole || 0, edge = by.top / s - sole + 0.045 + 0.02;      // (edge: how high that of the fender is, as somebody standing straight has it)
    if (st === 'crossed') { arm(1, [-0.075, 1.205 + 0.003 * br, 0.165], [0.75, -0.55, -0.1], 0.95, 0.10, 0.45); arm(-1, [-0.070, 1.165 + 0.003 * br, 0.195], [0.75, -0.55, -0.1], 1.05, 0.10, 0.45); }
    else { arm(1, [0.170, 0.925 + 0.002 * br, 0.040], [0.62, 0, -0.80], 0.30, 0.12, 0.40); if (st === 'pockets' || edge > 1.10) arm(-1, [0.170, 0.925 + 0.002 * br, 0.040], [0.62, 0, -0.80], 0.30, 0.12, 0.40); else arm(-1, [0.285, edge + 0.045, -0.105], [0.55, 0.05, -0.95], 0.95, -0.95, 0.12); }
    F.look = k > 0.1 ? gaze(car, by.side + 0.118 * s, sole * s, by.along, turn, s) : null; AVATAR.face.live(F, dt, T);
    F.root.matrix.copy(mtx(by.side + 0.118 * s, sole * s, by.along, turn, s, s, s)).multiply(F.hip); F.root.matrixWorldNeedsUpdate = true; spot.position.set(by.side + 0.34 * s, 0.014, by.along + 0.05); spot.scale.set(0.8, 1, 0.62); return true;
  }

  // ----------------------------------------------------------------------------- one picture on
  // what they are made into for it (from 49_avatar.js: made): the same corners, but with both hands closed round the rim -> { all, arms: only the triangles that hang on an arm }
  const NONE = new THREE.BufferGeometry(); NONE.setAttribute('position', new THREE.BufferAttribute(new Float32Array(3), 3)); NONE.setIndex([]);
  function held(o) {
    if (o.held) return o.held; const H = hold(o.kit.S.P), all = {}, arms = {}; o.held = Object.assign({ all, arms }, H); o.own = [];
    for (const k in o.geo) {
      const g = o.geo[k], A = g.attributes, J = A.aJ.array; if (!J.some((x, i) => !(i & 3) && x > 2.5 && x < 4.5)) { all[k] = g; arms[k] = NONE; continue; }
      const p = A.position.array.slice(), n = A.normal.array.slice(), own = { position: p, normal: n }, L = [], I = g.index.array, arm = i => J[i * 4] > 2.5 && J[i * 4] < 4.5; for (const q of ['aA', 'aB']) if (A[q]) own[q] = A[q].array.slice();
      for (let i = 0, v = 0; i < J.length; i += 4, v += 3) { if (J[i] < 2.5 || J[i] > 4.5 || p[v + 1] > 0.89) continue; H.put(p, n, v, J[i] < 3.5 ? 1 : -1); for (const q of ['aA', 'aB']) if (own[q]) own[q][v] = own[q][v + 1] = own[q][v + 2] = 0; }
      for (let i = 0; i < I.length; i += 3) if (arm(I[i]) && arm(I[i + 1]) && arm(I[i + 2])) L.push(I[i], I[i + 1], I[i + 2]); const q = all[k] = new THREE.BufferGeometry(), r = arms[k] = new THREE.BufferGeometry(); for (const m in A) { const a = own[m] ? new THREE.BufferAttribute(own[m], A[m].itemSize) : A[m]; q.setAttribute(m, a); r.setAttribute(m, a); } q.setIndex(g.index); r.setIndex(L); o.own.push(q, r);
    }
    return o.held;
  }
  function part(how) { const o = F.made; if (!o) return; const G = how ? held(o)[how] : o.geo; if (F.mesh.solid.geometry === G.solid) return; for (const k in F.mesh) { F.mesh[k].geometry = G[k]; F.mesh[k].visible = G[k].index.count > 0; } }
  const now = { t: 0, look: 0, down: 0, twist: 0, lean: 0, sway: 0, key: '' }; let O = null, at = null;
  const ease = (k, to, w) => { now[k] += (to - now[k]) * w; return now[k]; };
  // On the home screen nobody waits for them: they are made a little at a time while the loading screen has nothing better to do, and the rest of them after it (make, READY.later), and come when they are done. In a car that is
  // driven, at the door, wherever else they are wanted, they are finished at once
  const rough = () => POST.Q.level > 2 ? 0 : POST.Q.level < 2 ? 1 : 0.5;
  const now1 = !!window.TEST && !TEST.warm; let lit = now1 || !POST.on || !AHEAD.many, shaders = null; F.root.userData.later = !lit;      // (lit: their shaders are there; now1: a test page, which takes its pictures at once)
  function there(car) { if (MODE !== 'home' || now1) return true; if (!by || by.car !== car || Math.hypot(by.x - P.x, by.z - P.z) > 0.3) by = roomBy(car); return lit && (by.ok ? AVATAR.soon(AVATAR.me, 0, 0) : AVATAR.soon(dressed(false), rough(), 0)); }
  const make = ms => { if (MODE !== 'home') return lit = true; const t = performance.now(); if (!AVATAR.soon(AVATAR.me, 0, ms)) return false; if (!lit) { F.dress(AVATAR.me); if (!shaders) shaders = READY.quietly(() => F.root); if (!shaders(ms - performance.now() + t)) return false; lit = true; F.root.userData.later = FOOT.fig.root.userData.later = false; } return AVATAR.soon(AVATAR.me, 0, ms) && AVATAR.soon(dressed(false), rough(), Math.max(0.1, ms - performance.now() + t)); };      // (as they stand by the car, and as they sit in it, where they are often seen less closely and made of less)
  function frame(car, seen, own) {
    if (!seen) { F.root.visible = spot.visible = false; if (MODE !== 'home') by = null; return; } if (!there(car)) { F.root.visible = spot.visible = false; return; } if (MODE === 'home' && standBy(car)) return; if (MODE !== 'home') by = null; if (spot.visible) { spot.visible = false; throws(false); }
    const race = MODE === 'race', key = car.cg.type + (race ? 'race' + RIDE.color : '') + AVATAR.rev + (own ? 'own' : ''); F.root.visible = true; if (F.root.parent !== car.body) { car.body.add(F.root); at = null; }
    if (at !== car || now.key !== key) { part(''); O = sit(car, race, own); at = car; now.key = key; } part(own ? 'arms' : 'all'); const s = O.s, { oy, oz } = car.cg, o = own ? { y: car.eye.y - 0.365 - 0.490 * s, z: car.eye.z + 0.13 + 0.070 * s, t: 0.12, s } : O, T = performance.now() / 1000, dt = clamp(T - now.t, 0, 0.1); now.t = T; const w = Math.min(1, dt * 6), home = MODE === 'home' || (race && RACE.done());
    // where they look: into the bend; over the shoulder when backing; on the home screen at whoever looks at them, as far as a neck turns
    let look = clamp(P.steer * 1.3, -0.55, 0.55), down = 0.02, twist = clamp(P.steer * 0.12, -0.07, 0.07); if (P.v < -0.4) { look = 1.05; twist = 0.24; down = 0; }
    if (home) { _hq.copy(camera.position); car.body.worldToLocal(_hq); const a = Math.atan2(_hq.x - X, _hq.z - o.z), k = smooth01(1.9, 1.25, Math.abs(a)); look = clamp(a, -1.0, 1.0) * k; twist = look * 0.12; down = -0.04 * k; } else if (Math.abs(P.v) < 0.3) look += 0.35 * (smooth01(0.75, 0.95, Math.sin(T * 0.31)) - smooth01(0.75, 0.95, Math.sin(T * 0.23 + 2)));
    F.look = home && Math.abs(look) > 0.02 ? gaze(car, X, o.y - 0.112 * s, o.z, 0, s) : null;      // (else the eyes go about by themselves)
    ease('look', look, w * 0.7); ease('down', down, w); ease('twist', twist, w); ease('lean', clamp(P.accel * -0.004, -0.03, 0.04), w); ease('sway', clamp(P.v * P.steer * -0.012, -0.05, 0.05), w * 0.6);
    // the hands go round with the wheel as far as arms do, and after that they let it slip through them. y0, z0: the point of the seat they sit on
    const y0 = o.y - 0.112 * s, z0 = o.z, a = 0.95 * Math.tanh(car.sw.rotation.z / 0.95), ct = Math.cos(RIM.t), st = Math.sin(RIM.t), R = reach(car.cg, o, o.t - now.lean), W = R.wheel; held(F.made);
    AVATAR.MOVE.sit(F, 'wheel', T, Object.assign(R, { turn: -a, look: now.look - now.twist, sway: now.sway })); V[13] = now.twist; V[15] += now.down; V[18] = V[19] = 0; V[21] = 0; _mi.copy(F.hip).invert();
    for (const m of [1, -1]) { const u = m * W[3] * Math.cos(a), h = m * W[3] * Math.sin(a); hold1(V, m, [u, W[1] + h * ct, W[2] + h * st], m * a * 0.9); }
    F.root.matrix.copy(mtx(X, y0, z0, 0, s, s, s)).multiply(F.hip); F.root.matrixWorldNeedsUpdate = true;
  }
  // where the camera of the home screen does best to begin: ahead of the car on the side they stand on (87_home.js; an angle as it is counted there). null: they are not out there
  function from() { if (AFOOT || !hero || !hero.seat) return null; if (!by || by.car !== hero || Math.hypot(by.x - P.x, by.z - P.z) > 0.3) by = roomBy(hero); if (!by.ok) return null; const a = 0.80, b = 0.60, c = Math.cos(P.h), s = Math.sin(P.h); return Math.atan2(-(c * a + s * b), -s * a + c * b); }
  return { fig: F, frame, from, make, hands, place, reach, sat: car => (sit(car, MODE === 'race')), get now() { return O; } };
})();
