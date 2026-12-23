// =====================================================================================
// How the player's character holds itself and moves: standing about, walking, running, turning, sitting (everybody else in the streets: MAN.move in 49_people.js).
// A foot that is on the ground stays where it is. The body moves on over it by as much as the street says (v and turn), and the bones of the leg follow from where
// hip and foot are. So nothing slides, whatever the speed does, and starting, stopping and turning on the spot need no poses of their own.
//   AVATAR.MOVE.step(fig, dt, t, w)     one step on. w: { on: under way, v: m/s over the ground, run, back, turn: rad/s to the right, climb: how steep it is along the way (rise per meter), wave, alone: false: does nothing by itself however long they stand }
//                                       It sets fig.v (the numbers of the pose), fig.hip (where the hips are: a matrix that Figure.at puts between the place and the pose) and counts the steps in fig.tread
//   AVATAR.MOVE.sit(fig, kind, t, o)    seated: 'wheel', 'train', 'bench'
//   AVATAR.MOVE.hand(fig, m, p, P, turn, bend, close)   after that: a hand (m: 1 right, -1 left) brought to a place in the figure's own space
//   AVATAR.MOVE.act(fig, name, o)        a short gesture on top of whatever they are doing: 'wave', 'nod', 'no', 'look' (o.see: at what, as in AVATAR.field), 'look down', 'point', 'thumb up', 'watch', 'hat', 'shrug', 'shoulders', 'round'
// Lengths are the figure's own, soles at 0, hips at 0.90, before it is made taller or shorter. x: to its right, z: ahead. Angles as in the shader (49_avatar.js: BEND)
// =====================================================================================
AVATAR.field('stance', { tab: 'manner', name: 'Standing', kind: 'pick', def: 'relaxed', see: 'body' });
for (const [id, name] of [['relaxed', 'Relaxed'], ['pockets', 'Hands in pockets'], ['crossed', 'Arms crossed'], ['hip', 'Hand on the hip'], ['behind', 'Hands behind the back']]) AVATAR.item('stance', id, { name });
AVATAR.field('gait', { tab: 'manner', name: 'Walking', kind: 'pick', def: 'easy', see: 'body' });
for (const [id, name] of [['easy', 'Easy'], ['brisk', 'Brisk'], ['bouncy', 'Bouncy'], ['swagger', 'Swagger'], ['graceful', 'Graceful']]) AVATAR.item('gait', id, { name });

AVATAR.MOVE = (() => {
  const SM = smooth01, TAU = Math.PI * 2, HX = 0.088, HY = 0.90, L1 = Math.hypot(0.425, 0.006), L2 = Math.hypot(0.390, 0.009), O1 = Math.atan2(-0.006, 0.425), O2 = Math.atan2(-0.009, 0.390), REACH = (L1 + L2) * 0.9985;      // thigh and shin, and how they lean at rest
  const UA = 0.2740, FA = 0.2545, SY = 1.395, SZ = -0.012, LEAN0 = 0.0123;      // upper arm and forearm; the shoulder; how far out a leg goes at rest
  // the turns of the shader: forward and up, out to the right, round to the right
  const sw = (p, y0, z0, a) => { const c = Math.cos(a), s = Math.sin(a), y = p[1] - y0, z = p[2] - z0; return [p[0], y0 + y * c + z * s, z0 + z * c - y * s]; }, ra = (p, x0, y0, a) => { const c = Math.cos(a), s = Math.sin(a), x = p[0] - x0, y = p[1] - y0; return [x0 + x * c - y * s, y0 + y * c + x * s, p[2]]; }, tu = (p, x0, z0, a) => { const c = Math.cos(a), s = Math.sin(a), x = p[0] - x0, z = p[2] - z0; return [x0 + x * c + z * s, p[1], z0 + z * c - x * s]; };
  const trunk = (v, p) => sw(ra(tu(p, 0, 0, v[13]), 0, 0.95, -v[21]), 0.95, 0, -v[12]), untrunk = (v, p) => tu(ra(sw(p, 0.95, 0, v[12]), 0, 0.95, v[21]), 0, 0, -v[13]);
  // a point of the arm at rest, moved as this arm holds it, still seen by the trunk. A: [forward, out, elbow, upper arm turned]
  const bent = (m, J, A, p) => sw(ra(tu(sw(p, 1.122, -0.008, A[2]), m * J, SZ, -m * A[3]), m * J, SY, m * A[1]), SY, SZ, A[0]);
  const hash = (a, b) => { const x = Math.sin(a * 127.1 + b * 311.7) * 43758.5453; return x - Math.floor(x); }, ease = (o, k, to, dt, tau) => { o[k] += (to - o[k]) * (1 - Math.exp(-dt / tau)); return o[k]; };
  // how each way of walking differs: [arms swing, elbows bent, steps are longer, bob, hips sway, shoulders turn, how far apart the feet are, leaning ahead, arms held out, toes out, the trunk rolls from side to side, hands turned up at the wrist, head nods along]
  const GAIT = { easy: [1, 0, 1, 1, 1, 1, 0.052, 0.035, 0.09, 0.10, 1, 0, 0], brisk: [1.25, 0.55, 1.05, 0.9, 0.9, 1.15, 0.050, 0.075, 0.08, 0.07, 0.8, 0, 0], bouncy: [1.30, 0.20, 0.94, 2.9, 1.1, 1.2, 0.058, 0.01, 0.14, 0.12, 1.4, 0, 0.055], swagger: [0.80, 0.12, 1.08, 1.2, 1.5, 2.2, 0.100, -0.045, 0.27, 0.26, 5.2, 0.06, 0.02], graceful: [0.80, 0.10, 1.03, 0.75, 3.1, 0.7, 0.004, -0.02, 0.115, 0.03, 0.4, -0.38, 0] };

  // ----------------------------------------------------------------------------- bones
  // where the ankle is over a foot that stands on the ground, by how far it is tipped (up: on the heel; down: on the ball, and past that on the tip of the toes) -> [up, ahead of where it is when the foot is flat, toes bent]
  function roll(q) {
    const c = Math.cos(q), s = Math.sin(q); if (q >= 0) return [0.085 * c + 0.058 * s, -0.058 + 0.058 * c - 0.085 * s, 0];
    const b = Math.min(-q, 0.55), r = q + b, y = -0.070 * Math.sin(r), z = 0.185 - 0.070 * Math.cos(r); return [y + 0.085 * c - 0.115 * s, z - 0.115 * c - 0.085 * s, b];
  }
  // the leg from the hip to an ankle at T (as the hips see it), the foot tipped by q and turned out by yaw
  function leg(v, m, T, q, yaw, toe, still = 0, cap = 0, held = 0) {      // still: 1 for a leg that stands, which may be all but straight; one that walks comes out of the stretch softly. cap: how far ahead the thigh may go (held: 0 to 1, how much that counts now)
    const i = m > 0 ? 0 : 4, x = T[0] * m - HX, y = T[1] - HY, z = T[2], R = Math.hypot(x, y), f = z / Math.cos(yaw), o = Math.atan2(x, -y) - Math.asin(clamp(z * Math.tan(yaw) / R, -0.9, 0.9)), h = -R * Math.cos(Math.atan2(x, -y) - o);
    let D = Math.hypot(h, f); const most = (L1 + L2) * lerp(0.9985, 0.99992, still), soft = (L1 + L2) * lerp(0.972, 0.9980, still); if (D > soft) D = most - (most - soft) * Math.exp(-(D - soft) / (most - soft)); const r = Math.acos(clamp((D * D - L1 * L1 - L2 * L2) / (2 * L1 * L2), -1, 1)), hip = Math.atan2(f, -h) + Math.atan2(L2 * Math.sin(r), L1 + L2 * Math.cos(r)) - O1, knee = r - O1 + O2, near = cap - 0.14;
    v[i] = hip; v[i + 1] = knee; v[i + 2] = clamp(q - hip + knee, -0.95, 0.75); v[m > 0 ? 32 : 33] = o - 0.035 - LEAN0; v[m > 0 ? 34 : 35] = yaw; v[m > 0 ? 36 : 37] = toe || 0;
    if (cap && held > 0 && hip > near) { const a = hip - (hip - cap + 0.14 * Math.exp((near - hip) / 0.14)) * held, k = a + O1 + Math.acos(clamp((-h - L1 * Math.cos(a + O1)) / L2, -1, 1)); v[i] = a; v[i + 1] = lerp(knee, Math.max(0.05, k - O1 + O2), held); }      // (the foot stays as high as it was to be, only not so far ahead)
  }
  // the arm to a wrist at W (seen from the shoulder, as the trunk sees it), the elbow kept toward P -> [forward, out, elbow, upper arm turned]
  function arm(m, W, P, J = 0.176) {
    let w = W, A = null; for (let i = 0; i < 4; i++) { A = arm0(m, w, P); const q = bent(m, J, A, [m * (J + 0.027), 0.868, 0.019]); w = [w[0] + (W[0] + m * J - q[0]) * 0.9, w[1] + (W[1] + SY - q[1]) * 0.9, w[2] + (W[2] + SZ - q[2]) * 0.9]; } return A;      // (the bones do not stand quite straight at rest: corrected by how far off the wrist is)
  }
  function arm0(m, W, P) {
    const D = clamp(Math.hypot(...W), 0.08, (UA + FA) * 0.999), u = V3.unit(W), a = Math.acos(clamp((UA * UA + D * D - FA * FA) / (2 * UA * D), -1, 1)), e = Math.PI - Math.acos(clamp((UA * UA + FA * FA - D * D) / (2 * UA * FA), -1, 1)); let p = V3.mad(P, u, -V3.dot(P, u)); p = V3.unit(p);
    const E = V3.unit([u[0] * Math.cos(a) + p[0] * Math.sin(a), u[1] * Math.cos(a) + p[1] * Math.sin(a), u[2] * Math.cos(a) + p[2] * Math.sin(a)]), r = Math.asin(clamp(m * E[0], -1, 1)), w = Math.atan2(E[2], -E[1]);
    let F = V3.unit(V3.sub(V3.mad([0, 0, 0], u, D), V3.mad([0, 0, 0], E, UA))); { const c = Math.cos(w), s = Math.sin(w); F = [F[0], F[1] * c - F[2] * s, F[2] * c + F[1] * s]; } { const c = Math.cos(m * r), s = Math.sin(m * r); F = [F[0] * c + F[1] * s, F[1] * c - F[0] * s, F[2]]; }
    return [w, r, e, e < 0.02 ? 0 : -m * Math.atan2(F[0], F[2])];
  }
  const reach = (v, m, W, P, k = 1, turn, bent) => { const A = arm(m, W, P, v[16] || 0.176), i = m > 0 ? 0 : 1, at = [3 + 4 * i, 8 + 2 * i, 9 + 2 * i, 28 + i], mix = (j, x) => { v[j] += (x - v[j]) * k; }; A.forEach((x, j) => mix(at[j], x)); if (turn !== undefined) mix(24 + i, turn); if (bent !== undefined) mix(26 + i, bent); };

  // ----------------------------------------------------------------------------- walking and running
  // How far ahead a thigh can go under what is worn. Cloth that goes across from one leg to the other in front (a skirt or a dress; not trousers, and not a coat, which is open there) is measured at its hem: how far down that is, and how far it is round there.
  // p: the points of the clothes, j: what each hangs on ([limb, weights]). -> an angle; 0: nothing is in the way
  function room(p, j) {
    let hem = 9, x = 0, f = -9, b = 9; const n = j.length / 4; for (let i = 0; i < n; i++) if (j[i * 4] > 4.5 && j[i * 4 + 2] > 0.3 && j[i * 4 + 2] < 0.7 && p[i * 3 + 2] > 0.03 && p[i * 3 + 1] < 0.72) hem = Math.min(hem, p[i * 3 + 1]); if (hem > 8) return 0;
    for (let i = 0; i < n; i++) if (j[i * 4] > 4.5 && Math.abs(p[i * 3 + 1] - hem) < 0.03) { x = Math.max(x, Math.abs(p[i * 3])); f = Math.max(f, p[i * 3 + 2]); b = Math.min(b, p[i * 3 + 2]); }
    return clamp(Math.atan((TAU * Math.sqrt((x * x + (f - b) * (f - b) / 4) / 2) - 0.50) / (4 * (HY - hem))), 0.45, 0.70);      // (0.50: once round both legs, close together)
  }
  // How far out an arm has to hang to stay beside what goes round both legs, where the hand is. J: where the shoulder is
  function beside(p, j, J = 0.176) { let out = 0; for (let i = 0, k = 0; i < j.length; i += 4, k += 3) if (j[i] > 4.5 && p[k + 1] > 0.69 && p[k + 1] < 0.93 && p[k + 2] > -0.09 && p[k + 2] < 0.11) out = Math.max(out, (Math.abs(p[k]) + 0.010 - J - 0.005) / (1.395 - p[k + 1])); return Math.min(out, 0.34); }
  const tight = cap => cap ? clamp((0.78 - cap) / 0.32, 0, 1) : 0;      // how much that is in the way of someone who runs: 0 not at all, 1 very much
  // what a step is like at this speed (rn: 0 walking, 1 running): f: pairs of steps in a second, s: how much of the time a foot carries, fore: how far ahead it comes down, tip: how far the heel comes down first
  function pace(v, rn, G, steep = 0, tight = 0) {      // tight: how much a skirt is in the way of someone who runs, 0 to 1: they take shorter and quicker steps, put the foot down closer under themselves, and lift it less
    const wv = Math.max(v, 0.35), fw = (0.96 + 0.66 * wv) * 0.5 / G[2], fr = (2.13 + 0.172 * v) * 0.5, f = lerp(fw, fr, rn) * (1 + 0.95 * steep) * (1 + 0.36 * tight), s = lerp(clamp(0.655 - 0.044 * wv, 0.52, 0.66), clamp(0.43 - 0.027 * v, 0.24, 0.40) * (1 - 0.12 * tight), rn), trip = v * s / f; return { f, s, trip, fore: trip * lerp(0.365, 0.33 - 0.07 * tight, rn), tight, tip: lerp(0.31 * SM(0.3, 1.5, v), 0.10, rn) };
  }
  // the foot on the ground: its heel comes up as the body gets ahead of it
  const heel = (z, rn) => { const q = clamp((-z - lerp(0.17, 0.03, rn)) / lerp(0.46, 0.60, rn), 0, 1); return -1.10 * Math.pow(q, 1.35); };
  const RUNZ = pchip([[0, 0], [0.10, -0.115], [0.20, -0.10], [0.45, 0.45], [0.66, 0.96], [0.82, 1.17], [0.92, 1.13], [1, 1]]), RUNY = pchip([[0, 0], [0.18, 0.62], [0.38, 1], [0.62, 0.72], [0.84, 0.30], [1, 0]]);
  function swing(o, u, v, rn, P, to) {      // a foot in the air -> [x, y, z, tipped, turned, toes]
    const T = (1 - P.s) / P.f, e = u * u * (3 - 2 * u), a = roll(to.q), z1 = to.z + a[1], c = -0.50 * v * T, d = -0.62 * v * T, u2 = u * u, u3 = u2 * u, wz = (2 * u3 - 3 * u2 + 1) * o.az + (u3 - 2 * u2 + u) * c + (-2 * u3 + 3 * u2) * z1 + (u3 - u2) * d, far = RUNZ(u), rz = o.az + (z1 - o.az) * (far - P.tight * Math.max(0, far - 1));
    const wy = lerp(o.ay, a[0], SM(0, 0.72, u)) + (0.030 + 0.045 * SM(0.2, 1.6, v)) * Math.sin(Math.PI * Math.min(1, u * 1.12)) * (1 - 0.45 * u), ry = lerp(o.ay, a[0], u) + (0.12 + 0.052 * v) * (1 - 0.50 * P.tight) * RUNY(u), step = to.up * Math.sin(Math.PI * Math.min(1, u * 1.05)) * (0.6 + 0.4 * u);
    return [lerp(o.ax, to.x, e), lerp(wy, ry, rn) + step, lerp(wz, rz, rn), lerp(o.aq, to.q, SM(0.06, lerp(0.74, 0.92, rn), u)), lerp(o.ayaw, to.yaw, e), o.atoe * (1 - SM(0, 0.35, u))];
  }

  // something they look at (fig.look = [x, y, z] in their own space, before they are made taller): the head goes most of the way, the eyes the rest (49_avatar_face.js). Of what is behind them they take no notice
  function toward(F) { const L = F.look; if (!L) return null; const e = L[1] - 1.62, a = Math.atan2(L[0], L[2] - 0.05); return Math.abs(a) > 2.1 ? null : [clamp(a, -1.25, 1.25) * 0.78, clamp(-Math.atan2(e, Math.hypot(L[0], L[2])), -0.6, 0.7) * 0.65]; }
  const fresh = () => ({ ph: 0, go: 0, rn: 0, v: 0, acc: 0, turn: 0, climb: 0, up: 0, feet: [1, -1].map(m => ({ m, x: 0.105 * m, z: 0, yaw: 0.14, air: false, q0: 0, since: 1, s0: 0.6, ax: 0, ay: 0, az: 0, aq: 0, ayaw: 0, atoe: 0 })), look: 0, nod: 0, act: null, first: 1 });
  const STILL = { x: 0.105, z: 0, yaw: 0.14 };
  const hipM = new THREE.Matrix4(), hipI = new THREE.Matrix4(), _r = new THREE.Matrix4(), _p = new THREE.Vector3(), _eu = new THREE.Euler(0, 0, 0, 'YZX');
  function hips(F, x, y, z, yaw, side, tip) { _eu.set(-tip, yaw, side); const M = F.hip || (F.hip = new THREE.Matrix4()); M.makeRotationFromEuler(_eu).setPosition(x, HY + y, z).multiply(_r.makeTranslation(0, -HY, 0)); hipI.copy(M).invert(); return M; }      // (side: its right side up; tip: leaning back)
  const seen = p => { _p.set(p[0], p[1], p[2]).applyMatrix4(hipI); return [_p.x, _p.y, _p.z]; };

  function step(F, dt, t, w) {
    const v = F.v, c = F.c || AVATAR.me, G = GAIT[c.gait] || GAIT.easy, tall = F.tall || 1, on = !!w.on && w.v > 0.05, vv = w.v / tall * (on ? 1 : 1), dir = w.back ? -1 : 1, seed = w.seed || 7; let S = F.S, anew = false;
    if (!S || F.go === undefined) { S = F.S = fresh(); anew = true; S.v = on ? vv : 0; S.rn = w.run ? 1 : 0; S.go = on ? 1 : 0; S.ph = ((F.ph || 0) / TAU % 1 + 1) % 1; }
    const was = S.v; S.v = on || w.v > 0.02 ? vv : 0; ease(S, 'rn', w.run ? 1 : 0, dt, 0.13); ease(S, 'go', on ? 1 : 0, dt, on ? 0.10 : 0.16); ease(S, 'turn', w.turn || 0, dt, 0.10); ease(S, 'climb', w.climb || 0, dt, 0.12); if (dt > 1e-4) ease(S, 'acc', clamp((S.v - was) / dt, -12, 12), dt, 0.10);
    if (S.rn < 0.01 && !w.run) S.rn = 0; if (S.rn > 0.99 && w.run) S.rn = 1; const rn = S.rn, cap = F.room || 0, held = tight(cap) * rn, P = pace(S.v, rn, G, Math.min(0.7, Math.abs(S.climb)), held), stairs = SM(0.16, 0.32, Math.abs(S.climb)), sf = P.s;
    // a turn or a step of the body leaves the feet that stand behind
    const dz = S.v * dt * dir, da = (w.turn || 0) * dt, ca = Math.cos(da), sa = Math.sin(da); for (const o of S.feet) if (!o.air && !anew) { const x = o.x, z = o.z - dz; o.x = x * ca - z * sa; o.z = z * ca + x * sa; o.yaw -= da * o.m; }
    const rest = m => ({ x: STILL.x * m, z: STILL.z + (c.stance === 'hip' || c.stance === 'crossed' ? 0.03 * m : 0.012 * m), yaw: STILL.yaw }), off = o => { const r = rest(o.m); return Math.hypot(o.x - r.x, o.z - r.z) + 0.25 * Math.abs(o.yaw - r.yaw); };
    if (anew && on) for (const o of S.feet) { const f = (S.ph + (o.m > 0 ? 0 : 0.5)) % 1; o.x = G[6] * o.m; o.yaw = G[9]; if (f < sf) { o.z = P.fore - S.v * f / P.f; o.q0 = P.tip; o.since = f; } else { o.z = P.fore - P.trip; lift(o, rn, P); o.s0 = sf; } } else if (anew) for (const o of S.feet) Object.assign(o, rest(o.m));
    // starting: the foot on the side they turn to goes first, or the one that is further behind
    const busy = S.feet.some(o => o.air); if (on && S.go < 0.35 && !busy && !S.under) { const R = S.feet[0], L = S.feet[1], one = Math.abs(S.turn) > 0.8 ? S.turn > 0 : Math.abs(R.z - L.z) > 0.05 ? R.z < L.z : S.first > 0; S.first = -S.first; S.ph = one ? sf : (sf + 0.5) % 1; }
    S.under = on; const settle = !on && !anew && (busy || S.feet.some(o => off(o) > (S.settling ? 0.045 : 0.10))); if (!on && !busy && settle && !S.settling) { S.settling = true; const R = S.feet[0], L = S.feet[1]; S.ph = off(R) > off(L) ? sf : (sf + 0.5) % 1; } if (!settle) S.settling = false;
    const old = S.ph; if (on || settle) S.ph = (S.ph + dt * (on ? P.f * dir : Math.max(P.f, 1.30)) + 1) % 1; F.ph = S.ph * TAU;
    const A = []; for (const o of S.feet) {
      const sh = o.m > 0 ? 0 : 0.5, f = (S.ph + sh) % 1, f0 = (old + sh) % 1, g = z => S.climb * z;      // g: how high the ground is there
      const to = on ? (() => { const a = S.turn * (sf / P.f) * 0.5, z = P.fore * dir, x = o.m * lerp(G[6], 0.045, rn); return { x: x + z * Math.sin(a), z: z * Math.cos(a), yaw: lerp(G[9], 0.03, rn) + o.m * a * 0.8, q: dir > 0 ? P.tip * (1 - stairs) : -0.25, up: stairs * 0.13 + 0.05 * SM(0.03, 0.16, S.climb) }; })() : Object.assign(rest(o.m), { q: 0, up: 0 });
      if (!o.air && !anew && (on || settle) && f >= sf && f0 <= f && (on || off(o) > 0.035)) lift(o, rn, P); else if (o.air && !anew && (f < f0 - 1e-9 || f < Math.min(o.s0, sf) - 0.02)) { o.air = false; o.x = to.x; o.z = to.z; o.yaw = to.yaw; o.q0 = to.q; o.since = f; o.at = P.f; F.tread = (F.tread || 0) + 1; }
      if (o.air) { const u = clamp((f - o.s0) / (1 - o.s0), 0, 1), q = swing(o, u, S.v * dir, rn, P, to); q[1] += g(q[2]) * (1 - stairs * 0.3); A.push(q); }
      else {
        if (on || settle) o.since += Math.max(0, f - f0); o.yaw = clamp(o.yaw, -0.45, 0.85); const q = o.q0 * (1 - SM(0, sf * lerp(0.24, 0.30, rn), o.since)), h = dir > 0 ? heel(o.z, rn) : -0.5 * clamp((o.z - 0.15) / 0.4, 0, 1), tip = h < -0.002 ? h : q, a = roll(tip), slope = stairs > 0.5 ? 0 : Math.atan(S.climb) * (1 - stairs) * clamp(1 + h * 2, 0, 1); A.push([o.x, a[0] + g(o.z), o.z + a[1], tip + slope, o.yaw, a[2]]);
      }
    }
    const C1 = Math.cos(TAU * S.ph), wave = k => Math.sin(TAU * (S.ph + k)), I = idle(S, c, t, seed, v[16] || 0.176, F.wide || 0, F.pouch), go = S.go * SM(0.0, 0.5, S.v), sp = SM(0.2, 1.8, S.v), bob = Math.cos(2 * TAU * (S.ph - 0.045)), hop = Math.cos(2 * TAU * (S.ph - sf / 2));
    // the hips: lowest while both feet carry (running: in the middle of a step), over the foot that carries, turning with the leg that goes ahead, the free side a little lower
    const wv = Math.min(S.v, 2.3), hy = lerp(-0.006 - 0.0185 * wv - bob * (0.006 + 0.0112 * wv) * (0.5 + 0.5 * G[3]), -0.070 + 0.030 * held - hop * 0.034 * Math.min(G[3], 1.4), rn), hx = wave(-0.03) * lerp(0.024, 0.010, rn) * lerp(1, 1.25, G[4] - 1), ht = -C1 * lerp(0.050 + 0.055 * sp, 0.13, rn) * (0.6 + 0.4 * G[4]), hs = wave(0.06) * lerp(0.052, 0.050, rn) * G[4] * (0.5 + 0.5 * sp), bank = -clamp(S.turn * S.v * 0.022, -0.22, 0.22);
    let X = lerp(I.x, hx, go), Y = lerp(I.y, hy, go), Z = lerp(I.z, 0.01 * sp, go), yaw = lerp(I.yaw, ht, go), side = lerp(I.side, hs, go) + bank * go, tip = lerp(I.tip, lerp(-0.02, -0.10 + 0.05 * held, rn), go);
    // Where a leg that carries does not reach, the hips give way, softly and only so far; what is still missing then (in a very tight turn) the foot is dragged along
    const still = 1 - SM(0, 0.5, go), need = () => { let low = 0; S.feet.forEach((o, i) => { if (o.air) return; const a = A[i], x = a[0] - X - o.m * HX * Math.cos(yaw), z = a[2] - Z + o.m * HX * Math.sin(yaw), d = REACH * REACH * lerp(0.982, 1.0024, still) - x * x - z * z, top = a[1] + Math.sqrt(Math.max(d, 0.20)) - o.m * HX * Math.sin(side) - HY; low = Math.min(low, top - Y); }); return low; }, want = Math.max(need(), -0.085 - 0.16 * stairs); if (anew) S.down = want; else ease(S, 'down', want, dt, want < S.down ? 0.045 : 0.11); Y += S.down;
    S.feet.forEach((o, i) => { if (o.air) return; const a = A[i], jx = X + o.m * HX * Math.cos(yaw), jz = Z - o.m * HX * Math.sin(yaw), up = Y + HY + o.m * HX * Math.sin(side) - a[1], x = a[0] - jx, z = a[2] - jz, far = Math.hypot(x, z), most = Math.sqrt(Math.max(0.01, REACH * REACH * lerp(0.998, 1.002, still) - up * up)); if (far > most) { const k = (far - most) / far * 0.8; a[0] -= x * k; a[2] -= z * k; o.x -= x * k; o.z -= z * k; } });
    hips(F, X, Y, Z, yaw, side, tip); S.feet.forEach((o, i) => { const a = A[i]; leg(v, o.m, seen(a), a[3] - tip, a[4] - yaw * o.m, a[5], still, cap, o.air ? rn * (1 - SM(0.82, 1, clamp((((S.ph + (o.m > 0 ? 0 : 0.5)) % 1) - o.s0) / (1 - o.s0), 0, 1))) : 0); });

    // the trunk turns against the hips and stays upright over them; the head stays level and looks where they are going
    const lean = lerp(I.lean, lerp(G[7] + 0.03 * sp, 0.12 + 0.012 * S.v, rn), go) + clamp(S.acc * 0.020, -0.16, 0.16) + S.climb * 0.28 * go, tw = lerp(I.twist, C1 * lerp(0.045 + 0.055 * sp, 0.17, rn) * G[5] - yaw, go), si = lerp(I.bend, side * 0.85 - bank * 0.5 + wave(0.04) * 0.012 * G[10], go);
    const B = S.B || (S.B = {}), put = (i, x, tau = 0.07) => { if (anew || B[i] === undefined) { B[i] = x; v[i] = x; } else v[i] = ease(B, i, x, dt, tau); };
    put(12, lean + tip, 0.10); put(13, tw, 0.03); put(21, si, 0.06); const gaze = clamp(S.turn * 0.16, -0.62, 0.62) * go; const see = toward(F); put(14, see ? see[0] - (yaw + tw) : lerp(I.look, gaze - (yaw + tw) * 0.9, go), see ? 0.16 : go > 0.5 ? 0.10 : 0.22); put(15, see ? see[1] - lean * 0.75 : lerp(I.nod, 0.02 - lean * 0.75 - S.climb * 0.25 + G[12] * bob * (1 - rn), go), 0.12); put(20, lerp(I.cock, -(side + 0) + si, go), 0.10);
    for (const m of [1, -1]) {      // the arms swing with the leg of the other side, the elbow bends on the way forward
      const i = m > 0 ? 0 : 1, a = I.arm[i], sw = -Math.cos(TAU * (S.ph - 0.015 + i * 0.5)), fw = Math.max(0, sw), amp = (0.13 + 0.155 * Math.min(S.v, 2.2)) * G[0], sr = sw * (0.42 + 0.055 * S.v);
      const W = [lerp(0.02 + sw * amp, -0.28 + sr, rn), Math.max(lerp(G[8] + 0.01, 0.16, rn), (F.wide || 0) * 0.95), lerp(0.20 + 0.10 * sp + G[1] * 0.9 + fw * (0.10 + 0.20 * sp), 1.55 + 0.28 * sw, rn), lerp(0.10 + 0.12 * fw, 0.42 + 0.18 * fw, rn), lerp(0.35, 0.10, rn), lerp(0.05 + G[11], 0.10, rn), lerp(0.18, 0.72, rn)], j = [3 + 4 * i, 8 + 2 * i, 9 + 2 * i, 28 + i, 24 + i, 26 + i, 18 + i];
      j.forEach((k, n) => put(k, lerp(a[n], W[n], go), go > 0.5 ? 0.045 : 0.11));
    }
    put(38, lerp(I.breath, 0.5 + 0.5 * Math.sin(t * (rn > 0.5 ? 5.2 : 2.6)), go), 0.10); face(F, dt, t); if (w.wave && (!S.act || S.act.name !== 'wave')) act(F, 'wave'); if (w.alone !== false && !F.look) bored(F, S, on || settle, dt); gesture(F, S, t, dt); F.go = S.go; return 0;
  }
  function lift(o, rn, P) { const h = heel(o.z, rn), a = roll(h); o.air = true; o.ax = o.x; o.ay = a[0]; o.az = o.z + a[1]; o.aq = h; o.ayaw = o.yaw; o.atoe = a[2]; o.s0 = P.s; }

  // ----------------------------------------------------------------------------- standing about: the weight goes from one leg to the other now and then, the chest rises and falls, the head looks round
  const swap = (t, len, s, f) => { const q = t / len + s * 7.3, k = Math.floor(q), a = f(k - 1), b = f(k); return a + (b - a) * SM(0, 0.95 / len, q - k); };
  function idle(S, c, t, seed, J, wide, pouch) {
    const br = Math.sin(t * 1.45), way = swap(t, 9.5, 0.3, k => (hash(k, seed) < 0.12 ? 0 : k & 1 ? 1 : -1) * (0.75 + 0.25 * hash(k, 3))), st = c.stance, tw = Math.sin(t * 0.31 + 1) * 0.010, look = swap(t, 4.6, 0.1, k => hash(k, 11) < 0.45 ? 0 : (hash(k, 12) - 0.5) * 1.25), nod = swap(t, 4.6, 0.1, k => hash(k, 11) < 0.45 ? 0.02 : (hash(k, 13) - 0.42) * 0.26);
    const I = { x: 0.040 * way, y: 0, z: -0.004 + 0.003 * Math.sin(t * 0.7), yaw: 0.045 * way + tw, side: 0.060 * way, tip: 0.02, lean: 0.022 - 0.006 * br, twist: -0.055 * way - tw + look * 0.10, bend: 0.050 * way, look: look * 0.86 + 0.012 * Math.sin(t * 0.83), nod: nod + 0.008 * Math.sin(t * 1.13), cock: 0.012 * way + 0.045 * swap(t, 6.7, 0.6, k => hash(k, 21) - 0.5), breath: 0.5 + 0.5 * br };
    // the arms: [forward, out, elbow, upper arm turned, forearm turned, wrist bent, hand closed]
    const hang = m => [0.015 + 0.012 * Math.sin(t * 0.6 + m) + 0.006 * br, Math.max(0.085, wide + 0.012) + 0.006 * br - 0.012 * way * m, 0.17 + 0.02 * Math.sin(t * 0.47 + m * 2), 0.16, 0.42, 0.06, 0.17 + 0.02 * Math.sin(t * 0.37 + m)], to = (m, W, P, turn, bent, close) => { const a = arm(m, [(W[0] - J) * m, W[1] - SY, W[2] - SZ], [P[0] * m, P[1], P[2]], J); return [a[0], a[1], a[2], a[3], turn, bent, close]; };
    I.arm = [hang(1), hang(-1)];
    if (st === 'pockets') I.arm = [1, -1].map(m => pouch ? to(m, [0.163, 1.062 + 0.002 * br, 0.134], [0.80, 0, -0.89], 0.20, 1.12, 0.35) : to(m, [0.164, 0.975 + 0.002 * br, 0.037], [0.483, 0, -0.95], 0.94, 0.46, 0.30));      // (the fingers point down inside the trousers: from the front nothing of them is to be seen; or they lie in the pocket across the front)
    else if (st === 'crossed') { I.arm = [to(1, [-0.075, 1.205 + 0.003 * br, 0.165], [0.75, -0.55, -0.1], 0.95, 0.10, 0.45), to(-1, [-0.070, 1.165 + 0.003 * br, 0.195], [0.75, -0.55, -0.1], 1.05, 0.10, 0.45)]; I.lean -= 0.02; }
    else if (st === 'hip') { I.arm[0] = to(1, [0.205, 1.015, 0.015], [0.9, 0, -0.45], 0.75, 0.70, 0.30); }
    else if (st === 'behind') { I.arm = [1, -1].map(m => to(m, [0.035, 0.955 + 0.02 * m, -0.175], [0.8, 0, -0.35], 0.9, 0.15, 0.40)); I.lean -= 0.015; I.look *= 0.8; }
    return I;
  }
  const face = (F, dt, t) => { if (AVATAR.face && AVATAR.face.live) AVATAR.face.live(F, dt, t); };      // (blinking, glances and what the face does: 49_avatar_face.js)

  // ----------------------------------------------------------------------------- short gestures on top of all that
  const LOOK = { feet: [0.66, 0], shoes: [0.66, 0], legs: [0.52, 0], chest: [0.42, 0], hands: [0.44, 0.28], back: [0.05, 0.95], side: [0, 0.5], hair: [0.10, 0.30], face: [0.04, 0.22], body: [0.34, 0], eyes: [0, 0], mouth: [0, 0] };
  const ACT = {
    look: [1.5, (v, u, k, t, o) => { const [d, a] = LOOK[o && o.see] || LOOK.body; v[15] = lerp(v[15], d, k); v[14] = lerp(v[14], a, k); v[12] += 0.10 * d * k; v[13] += 0.25 * a * k; v[31] = lerp(v[31], -0.35 * d, k); if (o && o.see === 'hands') for (const m of [1, -1]) reach(v, m, [0.02 * m, -0.30, 0.27], [0.6 * m, -0.7, -0.3], k, -0.9, 0.05); }],
    wave: [2.4, (v, u, k, t) => { reach(v, 1, [0.185 + 0.035 * Math.sin(t * 10), 0.245, 0.120], [0.85, -0.55, -0.2], k, -0.45, 0.22 * Math.sin(t * 10 - 0.6)); v[18] = lerp(v[18], 0.10, k); v[23] = lerp(v[23], 0.75, k); }],
    nod: [0.95, (v, u, k) => { v[15] += 0.20 * k * Math.sin(u * Math.PI * 3); }], no: [1.1, (v, u, k) => { v[14] += 0.24 * k * Math.sin(u * Math.PI * 4); }],
    point: [2.2, (v, u, k) => { reach(v, 1, [0.03, 0.02, 0.44], [0.7, -0.7, -0.2], k, 0.45, 0); v[18] = lerp(v[18], 0.92, k); v[40] = k; }],
    'thumb up': [2.0, (v, u, k) => { reach(v, 1, [0.02, -0.14, 0.34], [0.7, -0.7, -0.3], k, 0.05, -0.05); v[18] = lerp(v[18], 0.95, k); v[42] = k; v[23] = lerp(v[23], 0.7, k); }],
    'look down': [2.2, (v, u, k) => { v[15] = lerp(v[15], 0.62, k); v[14] = lerp(v[14], 0.12, k); v[12] += 0.05 * k; v[31] = lerp(v[31], -0.25, k); }],
    watch: [2.4, (v, u, k) => { reach(v, -1, [0.13, -0.20, 0.235], [-0.75, -0.6, 0], k, 0.85, 0.05); v[15] = lerp(v[15], 0.42, k); v[14] = lerp(v[14], -0.18, k); v[31] = lerp(v[31], -0.2, k); }],
    hat: [1.7, (v, u, k) => { reach(v, 1, [-0.060, 0.285, 0.150], [0.9, -0.3, 0.1], k, 0.55, 0.25); v[18] = lerp(v[18], 0.45, k); v[15] += 0.06 * k; }],
    shoulders: [2.6, (v, u, k) => { const a = u * Math.PI * 4; v[39] = k * (0.45 + 0.45 * Math.sin(a)); v[12] -= 0.05 * k; v[20] += 0.16 * k * Math.sin(a * 0.5); v[3] -= 0.10 * k * Math.cos(a); v[7] -= 0.10 * k * Math.cos(a); }],
    round: [3.6, (v, u, k) => { const a = Math.sin(u * Math.PI * 2); v[14] = lerp(v[14], 0.85 * a, k); v[13] += 0.22 * a * k; v[15] = lerp(v[15], -0.03, k); }],
    shrug: [1.3, (v, u, k) => { for (const m of [1, -1]) reach(v, m, [0.10 * m, -0.26, 0.20], [0.5 * m, -0.4, -0.6], k, -1.25, -0.1); v[39] = k; v[20] += 0.10 * k; }]
  };
  // left to themselves for a while they look at their watch, loosen their shoulders or have a good look round; as soon as they are to walk, that is over
  function bored(F, S, on, dt) { if (on || S.act) { S.bored = 0; if (on && S.act && S.act.idle && S.act.u < 0.76) S.act.u = 0.80; return; } S.bored = (S.bored || 0) + dt; if (S.bored > (S.next || 11)) { S.bored = 0; S.many = (S.many || 0) + 1; S.next = 14 + 12 * hash(S.many, 71); act(F, ['shoulders', 'round', 'watch'][Math.floor(hash(S.many, 72) * 2.99)]); S.act.idle = true; } }
  function act(F, name, o) { const S = F.S || (F.S = fresh()); if (ACT[name]) S.act = { name, u: 0, o }; return F; }
  function gesture(F, S, t, dt) { const v = F.v; v[39] = v[40] = v[42] = 0; const a = S.act; if (!a) return; const [len, f] = ACT[a.name]; a.u += dt / len; if (a.u >= 1) { S.act = null; return; } f(v, a.u, SM(0, 0.24, a.u) * (1 - SM(0.76, 1, a.u)), t, a.o); }

  // ----------------------------------------------------------------------------- seated. Where the figure is put is the point of the seat it sits on
  // o: high: the seat above the floor; lean: how far back they lean; look: where the head is turned; for 'wheel' also wheel: [x, y, z, radius, how far it is tipped], all seen from the seat, turn: how far it is turned (radians, right is +), floor: how far the floor is below the seat, pedal: how far ahead the feet are
  function sit(F, kind, t, o = {}) {
    const v = F.v, S = F.S || (F.S = fresh()), seed = o.seed || 7, J = v[16] || 0.176, br = Math.sin(t * 1.45), wheel = kind === 'wheel', bench = kind === 'bench', lean = o.lean !== undefined ? o.lean : wheel ? 0.28 : bench ? 0.04 : 0.13, high = o.high || 0.45, floor = -(o.floor !== undefined ? o.floor : wheel ? 0.21 : high), way = swap(t, 12, 0.4, k => hash(k, 51) - 0.5), sway = o.sway || 0, dt = clamp(t - (S.st === undefined ? t : S.st), 0, 0.1), tip = lean * 0.92; S.st = t; for (let i = 0; i < 48; i++) if (i !== 16) v[i] = 0;
    hips(F, 0, 0.112 - HY, 0, 0.02 * way, 0, tip); const pedal = o.pedal || 0.72;
    for (const m of [1, -1]) { const at = wheel ? [m * (m > 0 ? 0.075 : 0.155), floor + 0.105, pedal - (m > 0 ? 0 : 0.10)] : [m * (0.125 + 0.02 * way * m), floor + 0.085, (bench ? 0.38 : 0.41) + (bench ? 0.09 * m : 0.03 * way * m)]; leg(v, m, seen(at), (wheel ? (m > 0 ? 0.62 : 0.45) : 0) - tip, wheel ? 0.10 : 0.16 + 0.05 * way * m, 0); }
    v[12] = (bench ? 0.20 : 0.02) - 0.006 * br; v[21] = sway; v[20] = -sway * 0.6; v[38] = 0.5 + 0.5 * br; v[14] = (o.look !== undefined ? o.look : wheel ? 0 : swap(t, 5.2, 0.2, k => hash(k, 61) < 0.4 ? 0 : (hash(k, 62) - 0.5) * 1.5)) + 0.010 * Math.sin(t * 0.8); v[15] = tip - v[12] + (wheel ? 0.03 : 0.05 + 0.04 * Math.sin(t * 0.37)); { const see = toward(F), k = S.see = clamp((S.see || 0) + (see ? 1 : -1) * dt * 4, 0, 1); if (see) S.seen = [see[0], see[1] + tip - v[12]]; if (k > 0 && S.seen) { const e = k * k * (3 - 2 * k); v[14] = lerp(v[14], S.seen[0], e); v[15] = lerp(v[15], S.seen[1], e); } }
    // hands: a wrist wanted at a point of the seat's space
    const hold = (m, p, P, turn, bend, close) => { const q = untrunk(v, seen(p)), a = arm(m, [q[0] - m * J, q[1] - SY, q[2] - SZ], P, J), i = m > 0 ? 0 : 1; v[3 + 4 * i] = a[0]; v[8 + 2 * i] = a[1]; v[9 + 2 * i] = a[2]; v[28 + i] = a[3]; v[24 + i] = turn; v[26 + i] = bend; v[18 + i] = close; };
    if (wheel) {      // both hands on the rim, a little above the middle; they go round with it as far as arms do
      const W = o.wheel || [0, 0.40, 0.50, 0.182, 0.44], tn = clamp((o.turn || 0) * 0.85, -1.5, 1.5), ct = Math.cos(W[4]), st = Math.sin(W[4]); for (const m of [1, -1]) { const a = Math.PI / 2 - m * (Math.PI / 2 - 0.24) - tn, x = Math.cos(a) * W[3], y = Math.sin(a) * W[3]; hold(m, [W[0] + x * 1.08 + m * 0.020, W[1] + y * ct - 0.030 - 0.055 * st, W[2] + y * st - 0.070 * ct], [m * 0.80, -0.80, -0.15], 0.55 - 0.35 * Math.sin(a) * m * 0, 0.10, 0.80); }
    } else if (bench) for (const m of [1, -1]) hold(m, [m * 0.150, 0.262 + 0.002 * br, 0.275], [m * 0.38, -0.75, -0.55], 1.45, -0.52, 0.16);
    else for (const m of [1, -1]) hold(m, [m * 0.090, 0.232 + 0.018 * (m > 0 ? 1 : 0) + 0.002 * br, 0.195 + 0.015 * m], [m * (0.42 + 1.2 * (F.wide || 0)), -0.75, -0.50], 1.35, -0.28, 0.22);
    face(F, dt, t); gesture(F, S, t, dt); F.lift = 0; F.go = undefined; return F;
  }
  // where a point of the body is in the figure's own space, as it holds itself now: at = [x, y, z] at rest on an arm (m: 1 right, -1 left): what is held in a hand goes there
  function held(F, m, at) { const v = F.v, i = m > 0 ? 0 : 1, J = v[16] || 0.176, wx = m * (J + 0.027); let p = ra(sw(at, 0.868, 0.014, v[45 + i]), wx, 0.868, -m * v[26 + i]); p = tu(p, wx, 0.014, -m * v[24 + i] * SM(1.12, 0.90, at[1])); p = trunk(v, bent(m, J, [v[3 + 4 * i], v[8 + 2 * i], v[9 + 2 * i], v[28 + i]], p)); if (F.hip) { _p.set(p[0], p[1], p[2]).applyMatrix4(F.hip); p = [_p.x, _p.y, _p.z]; } return p; }
  // the same for a leg (a point under the foot, say)
  function stood(F, m, at) { const v = F.v, i = m > 0 ? 0 : 1, A = i * 4, o = 0.035 + v[32 + i], w = at[1] < 0.12 ? 1 : 0; let p = at; if (w) p = sw(ra(sw(p, 0.014, 0.100, v[36 + i] * SM(0.076, 0.124, at[2])), m * 0.098, 0.085, -m * o), 0.085, -0.015, v[A + 2]); if (at[1] < 0.475) p = sw(p, 0.475, -0.006, -v[A + 1]); p = ra(tu(sw(p, 0.90, 0, v[A]), m * 0.088, 0, m * v[34 + i]), m * 0.088, 0.90, m * o); if (F.hip) { _p.set(p[0], p[1], p[2]).applyMatrix4(F.hip); p = [_p.x, _p.y, _p.z]; } return p; }
  // a hand brought to a place in the figure's own space, as it holds itself now (seated: seen from the seat): on a counter, round a cup. P: which way the elbow goes; turn, bend: forearm and wrist; close: how far it is shut
  function hand(F, m, p, P, turn = 0.9, bend = 0, close = 0.3) { const v = F.v, J = v[16] || 0.176; let q = p; if (F.hip) { _p.set(p[0], p[1], p[2]).applyMatrix4(new THREE.Matrix4().copy(F.hip).invert()); q = [_p.x, _p.y, _p.z]; } q = untrunk(v, q); reach(v, m, [q[0] - m * J, q[1] - SY, q[2] - SZ], P, 1, turn, bend); v[m > 0 ? 18 : 19] = close; return F; }
  return { step, sit, act, held, stood, hand, arm, leg, roll, reach, hips, room, tight, beside, GAIT, ACT, pace };
})();
