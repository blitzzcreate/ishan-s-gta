// =====================================================================================
// How people behave at a table and with things in their hands: sitting on any chair, stool or bench, eating with a fork, a spoon, chopsticks or the fingers, drinking, reading, talking, carrying.
// The same for the player's own figure and for everybody else. F: anything with v (the 48 numbers of a pose, 49_avatar.js), hip, S, and, if they are there, tall, look, c
// A hand goes where the thing it holds has to be: a grip says how a thing lies between the fingers, so it is enough to say where the tip of the fork goes and which way it points. Shoulder, elbow, forearm and wrist follow from that (solve).
//   MANNERS.seat(seat, table, tall) -> at       what the table is like from a seat (marks of a room)
//   MANNERS.sit(F, dt, t, at, { mood, look })   one step on, seated. mood: 'easy' 'talk' 'listen' 'laugh' 'read' 'phone' 'laptop' 'wait'
//   MANNERS.act(F, name, o)                     'bite' 'sip' 'raise' 'toast' 'wipe' 'cut' 'point' 'nod' on top of it; F.doing: what is under way, or null
//   MANNERS.hold(F, m, what | null)             that stays in the hand (m: 1 right, -1 left)
//   MANNERS.reach(F, m, p | null, o)            a hand goes to a point and stays there
//   MANNERS.settle(F, u, at, dt, t), .way(seat, u)   getting down onto the seat and up again
//   MANNERS.tote(F, dt, t, { right, left, both })    after the walk, on top of it: things carried
//   MANNERS.grip(F, m, what, out)               where the thing in that hand is: a matrix in the figure's own space
//   MANNERS.mouth(F), .eyes(F), .speak(F, t, k)
// Seat space: x to their right, y up from the seat, z ahead, meters
// =====================================================================================
const MANNERS = (() => {
  const MV = AVATAR.MOVE, SM = smooth01, TAU = Math.PI * 2, HY = 0.90, SY = 1.395, SZ = -0.012, WY = 0.868, WZ = 0.014, SIT = 0.112;      // the hips and the shoulder of the figure at rest, the middle of its wrist; how high the hip joint is over what one sits on
  const hash = (a, b) => { const x = Math.sin(a * 127.1 + b * 311.7) * 43758.5453; return x - Math.floor(x); }, over = (x, lo, hi) => x < lo ? lo - x : x > hi ? x - hi : 0, sq = x => x * x, soft = u => { u = clamp(u, 0, 1); return u * u * u * (10 - 15 * u + 6 * u * u); };      // (soft: how a hand gets from one place to another: slowly off, slowly there)

  // ----------------------------------------------------------------------------- turns, 3 by 3, row by row; as in the shader: Sx forward and up, Rz out to the right, Uy round to the right
  const Sx = a => { const c = Math.cos(a), s = Math.sin(a); return [1, 0, 0, 0, c, s, 0, -s, c]; }, Rz = a => { const c = Math.cos(a), s = Math.sin(a); return [c, -s, 0, s, c, 0, 0, 0, 1]; }, Uy = a => { const c = Math.cos(a), s = Math.sin(a); return [c, 0, s, 0, 1, 0, -s, 0, c]; };
  const mul = (a, b) => [a[0] * b[0] + a[1] * b[3] + a[2] * b[6], a[0] * b[1] + a[1] * b[4] + a[2] * b[7], a[0] * b[2] + a[1] * b[5] + a[2] * b[8], a[3] * b[0] + a[4] * b[3] + a[5] * b[6], a[3] * b[1] + a[4] * b[4] + a[5] * b[7], a[3] * b[2] + a[4] * b[5] + a[5] * b[8], a[6] * b[0] + a[7] * b[3] + a[8] * b[6], a[6] * b[1] + a[7] * b[4] + a[8] * b[7], a[6] * b[2] + a[7] * b[5] + a[8] * b[8]];
  const tmul = (a, b) => [a[0] * b[0] + a[3] * b[3] + a[6] * b[6], a[0] * b[1] + a[3] * b[4] + a[6] * b[7], a[0] * b[2] + a[3] * b[5] + a[6] * b[8], a[1] * b[0] + a[4] * b[3] + a[7] * b[6], a[1] * b[1] + a[4] * b[4] + a[7] * b[7], a[1] * b[2] + a[4] * b[5] + a[7] * b[8], a[2] * b[0] + a[5] * b[3] + a[8] * b[6], a[2] * b[1] + a[5] * b[4] + a[8] * b[7], a[2] * b[2] + a[5] * b[5] + a[8] * b[8]];      // (the first one turned back)
  const T = a => [a[0], a[3], a[6], a[1], a[4], a[7], a[2], a[5], a[8]], on = (a, p) => [a[0] * p[0] + a[1] * p[1] + a[2] * p[2], a[3] * p[0] + a[4] * p[1] + a[5] * p[2], a[6] * p[0] + a[7] * p[1] + a[8] * p[2]], back = (a, p) => [a[0] * p[0] + a[3] * p[1] + a[6] * p[2], a[1] * p[0] + a[4] * p[1] + a[7] * p[2], a[2] * p[0] + a[5] * p[1] + a[8] * p[2]];
  const add = (a, b, k = 1) => [a[0] + b[0] * k, a[1] + b[1] * k, a[2] + b[2] * k], sub = (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]], mix = (a, b, k) => [a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k, a[2] + (b[2] - a[2]) * k], unit = V3.unit, cross = V3.cross, dot = V3.dot;
  const cols = (x, y, z) => [x[0], y[0], z[0], x[1], y[1], z[1], x[2], y[2], z[2]];
  function about(k, a) { const c = Math.cos(a), s = Math.sin(a), o = 1 - c, [x, y, z] = k; return [c + x * x * o, x * y * o - z * s, x * z * o + y * s, y * x * o + z * s, c + y * y * o, y * z * o - x * s, z * x * o - y * s, z * y * o + x * s, c + z * z * o]; }
  function quat(m) { const t = m[0] + m[4] + m[8]; let q; if (t > 0) { const s = Math.sqrt(t + 1) * 2; q = [(m[7] - m[5]) / s, (m[2] - m[6]) / s, (m[3] - m[1]) / s, s / 4]; } else if (m[0] > m[4] && m[0] > m[8]) { const s = Math.sqrt(1 + m[0] - m[4] - m[8]) * 2; q = [s / 4, (m[1] + m[3]) / s, (m[2] + m[6]) / s, (m[7] - m[5]) / s]; } else if (m[4] > m[8]) { const s = Math.sqrt(1 + m[4] - m[0] - m[8]) * 2; q = [(m[1] + m[3]) / s, s / 4, (m[5] + m[7]) / s, (m[2] - m[6]) / s]; } else { const s = Math.sqrt(1 + m[8] - m[0] - m[4]) * 2; q = [(m[2] + m[6]) / s, (m[5] + m[7]) / s, s / 4, (m[3] - m[1]) / s]; } return q; }
  const turned = q => { const [x, y, z, w] = q; return [1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w), 2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w), 2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]; };
  function slerp(a, b, k) { let d = a[0] * b[0] + a[1] * b[1] + a[2] * b[2] + a[3] * b[3], s = 1; if (d < 0) { d = -d; s = -1; } let p = 1 - k, q = k * s; if (d < 0.9995) { const w = Math.acos(d), i = 1 / Math.sin(w); p = Math.sin((1 - k) * w) * i; q = Math.sin(k * w) * i * s; } const o = [a[0] * p + b[0] * q, a[1] * p + b[1] * q, a[2] * p + b[2] * q, a[3] * p + b[3] * q], l = Math.hypot(...o); return o.map(x => x / l); }

  // ----------------------------------------------------------------------------- the body
  // how the chest is turned and moved now, seen from where the figure is put: a point p of it at rest is at R p + t
  function chest(F) {
    const v = F.v, A = mul(Sx(-v[12]), Rz(-v[21])), R = mul(A, Uy(v[13])), up = F.made ? (F.lift || 0) + F.made.kit.sole : 0, t = [-A[1] * 0.95, 0.95 - A[4] * 0.95 + (F.hip ? 0 : up), -A[7] * 0.95]; if (!F.hip) return { R, t };      // (up: the player stands on the soles of their shoes, 49_avatar.js: at)
    const e = F.hip.elements, H = [e[0], e[4], e[8], e[1], e[5], e[9], e[2], e[6], e[10]]; return { R: mul(H, R), t: add(on(H, t), [e[12], e[13] + up, e[14]]) };
  }
  // a point of the head (at rest), as it is held now
  function head(F, p, B = chest(F)) { const v = F.v; let q = add(on(Rz(-v[20]), [p[0], p[1] - 1.5, p[2]]), [0, 0, 0.01]); q = add(on(Sx(-v[15]), q), [0, 0, -0.01]); q = on(Uy(v[14]), q); q[1] += 1.5; return add(on(B.R, q), B.t); }
  const LIPS = [0, 1.573, 0.140], EYES = [0, 1.645, 0.105], k1 = F => F.tall || 1, mouth = F => head(F, F.lips || LIPS).map(x => x * k1(F)), eyes = F => head(F, EYES).map(x => x * k1(F));

  // ----------------------------------------------------------------------------- an arm, for a hand that is to be somewhere and turned some way
  // B: the chest. p: where the middle of the wrist goes, R: how the hand is turned from how it hangs at rest; phi: how far the elbow is swung out from where it hangs. -> what the joints do; all three turns of the wrist follow, whether it can do them or not (dear says)
  // The bones: a from the shoulder to the elbow, b from there to the wrist, both as they hang at rest. How far the wrist is from the shoulder says how far the elbow is bent; then the whole arm is turned so that the wrist is in its place and the elbow on the side it is wanted
  const AY = 1.122 - SY, AZ = -0.008 - SZ, BX = 0.027, BY = WY - 1.122, BZ = WZ + 0.008, AB = AY * BY + AZ * BZ, AC = AY * BZ - AZ * BY, AL = Math.hypot(AB, AC), LEN = AY * AY + AZ * AZ + BX * BX + BY * BY + BZ * BZ, AT = Math.atan2(AC, AB);
  function solve(v, m, B, p, R, phi, N = tmul(B.R, R)) {      // (N: the hand as the chest sees it)
    const J = v[16] || 0.176, q = back(B.R, sub(p, B.t)); let x = q[0] - m * J, y = q[1] - SY, z = q[2] - SZ; const far = Math.hypot(x, y, z), D = clamp(far, 0.09, 0.5275), el = AT + Math.acos(clamp((D * D - LEN) / (2 * AL), -1, 1)), c = Math.cos(el), s = Math.sin(el); x /= far; y /= far; z /= far;
    const wx = m * BX / D, wy = (AY + BY * c + BZ * s) / D, wz = (AZ + BZ * c - BY * s) / D, k = AY * wy + AZ * wz; let ax = -wx * k, ay = AY - wy * k, az = AZ - wz * k; { const l = 1 / Math.hypot(ax, ay, az); ax *= l; ay *= l; az *= l; }      // (w: to the wrist, a: to the elbow, across that: with the upper arm hanging)
    let hx = m * 0.25, hy = -1, hz = -0.35; { const d = hx * x + hy * y + hz * z; hx -= x * d; hy -= y * d; hz -= z * d; const l = 1 / Math.hypot(hx, hy, hz); hx *= l; hy *= l; hz *= l; } { const o = Math.cos(phi), n = Math.sin(phi) * m, ux = y * hz - z * hy, uy = z * hx - x * hz, uz = x * hy - y * hx; hx = hx * o + ux * n; hy = hy * o + uy * n; hz = hz * o + uz * n; }      // (h: across the line from shoulder to wrist, to where the elbow is to be)
    const cx = wy * az - wz * ay, cy = wz * ax - wx * az, cz = wx * ay - wy * ax, gx = y * hz - z * hy, gy = z * hx - x * hz, gz = x * hy - y * hx, S = [x * wx + hx * ax + gx * cx, x * wy + hx * ay + gx * cy, x * wz + hx * az + gx * cz, y * wx + hy * ax + gy * cx, y * wy + hy * ay + gy * cy, y * wz + hy * az + gy * cz, z * wx + hz * ax + gz * cx, z * wy + hz * ay + gz * cy, z * wz + hz * az + gz * cz];
    const M = [S[0], S[1] * c - S[2] * s, S[1] * s + S[2] * c, S[3], S[4] * c - S[5] * s, S[4] * s + S[5] * c, S[6], S[7] * c - S[8] * s, S[7] * s + S[8] * c], Q = tmul(M, N), e = on(B.R, [m * J + S[1] * AY + S[2] * AZ, SY + S[4] * AY + S[5] * AZ, SZ + S[7] * AY + S[8] * AZ]);
    return { A: [Math.atan2(-S[7], S[4]), -m * Math.asin(clamp(S[1], -1, 1)), el, -m * Math.atan2(S[2], S[0])], turn: m * Math.atan2(Q[6], Q[0]), bend: -m * Math.asin(clamp(Q[3], -1, 1)), side: Math.atan2(Q[5], Q[4]), far, elbow: [e[0] + B.t[0], e[1] + B.t[1], e[2] + B.t[2]], high: B.R[3] * m * J + B.R[4] * SY + B.R[5] * SZ + B.t[1] };
  }
  const LIM = { turn: [-1.45, 1.50], bend: [-1.00, 1.10], side: [-0.50, 0.38] };
  // how uncomfortable that is; at: the table, for the forearm must not go through its edge, nor the elbow through the chest
  function dear(s, phi, p, m, at) {
    let c = 14 * sq(over(s.turn, ...LIM.turn)) + 14 * sq(over(s.bend, ...LIM.bend)) + 16 * sq(over(s.side, ...LIM.side)) + 0.22 * sq(s.bend) + 0.5 * sq(s.side) + 0.05 * sq(s.turn - 0.3) + (at && at.stand ? 0.45 * sq(phi - 0.05) : 0.16 * sq(phi - 0.35)) + 9 * sq(over(phi, -0.35, 1.45)) + 60 * sq(over(s.far, 0, 0.515)) + 7 * sq(over(s.elbow[1] - s.high, -9, -0.19));
    if (at && at.y !== undefined) for (const k of [0, 0.3, 0.6, 0.9]) { const q = mix(s.elbow, p, k), d = at.y + 0.042 - q[1]; if (q[2] > at.z - 0.02 && d > 0 && d < 0.3) c += 160 * d * d + 0.6 * d; } return c;
  }
  // the arm brought there: into the numbers of the pose
  function put(v, m, s) { const i = m > 0 ? 0 : 1; v[3 + 4 * i] = s.A[0]; v[8 + 2 * i] = s.A[1]; v[9 + 2 * i] = s.A[2]; v[28 + i] = s.A[3]; v[24 + i] = clamp(s.turn, ...LIM.turn); v[26 + i] = clamp(s.bend, ...LIM.bend); v[45 + i] = clamp(s.side, ...LIM.side); }
  // how the hand is turned with the joints as they are, and where the middle of its wrist is
  function palm(F, m, B = chest(F)) {
    const v = F.v, i = m > 0 ? 0 : 1, J = v[16] || 0.176, M = mul(mul(Sx(v[3 + 4 * i]), Rz(m * v[8 + 2 * i])), mul(Uy(-m * v[28 + i]), Sx(v[9 + 2 * i]))), R = mul(M, mul(Uy(-m * v[24 + i]), mul(Rz(-m * v[26 + i]), Sx(v[45 + i]))));
    const up = mul(Sx(v[3 + 4 * i]), Rz(m * v[8 + 2 * i])), O = [m * J, SY, SZ], E = add(on(up, on(Uy(-m * v[28 + i]), [0, 1.122 - SY, -0.008 - SZ])), O), wr = add(on(M, [m * 0.027, WY - 1.122, WZ + 0.008]), E); return { R: mul(B.R, R), p: add(on(B.R, wr), B.t) };
  }

  // ----------------------------------------------------------------------------- how things lie in a hand: for the right one, seen from the middle of its wrist, as it hangs at rest (x: its back, y: up the arm, z: the side of the thumb)
  // o: where the thing's own middle is, y and z: where its up and its front point. A thing's own axes: fork, spoon, knife, sticks, pen: z to the tip, y up, from where thumb and finger hold it; what stands: from the middle of its foot; card and phone: z out of the page, y up along it, from the middle
  // f: [hand closed, first finger, thumb]: as 18, 40, 42 of a pose; loose: the same as the hand comes up to it. tip: where on the thing the point is that goes to the food or to the mouth
  const GRIP = {
    fork: { o: [-0.035, -0.116, 0.046], z: [-0.775, -0.62, -0.124], y: [-0.10, -0.08, 0.99], f: [0.55, 0.24, 0.40], tip: [0, 0, 0.112] },
    spoon: { o: [-0.035, -0.116, 0.046], z: [-0.775, -0.62, -0.124], y: [-0.10, -0.08, 0.99], f: [0.55, 0.24, 0.40], tip: [0, 0, 0.105] },
    pen: { o: [-0.035, -0.116, 0.046], z: [-0.70, -0.70, -0.10], y: [-0.10, -0.08, 0.99], f: [0.55, 0.24, 0.40], tip: [0, 0, 0.038] },
    sticks: { o: [-0.035, -0.116, 0.046], z: [-0.70, -0.70, -0.10], y: [-0.10, -0.08, 0.99], f: [0.50, 0.24, 0.40], tip: [0, 0, 0.140] },
    knife: { o: [-0.046, -0.138, 0.036], z: [-0.55, -0.82, 0.06], y: [0.82, -0.55, 0], f: [0.74, 0.74, 0.42], tip: [0, 0, 0.120] }, prongs: { o: [-0.046, -0.138, 0.036], z: [-0.55, -0.82, 0.06], y: [-0.82, 0.55, 0], f: [0.74, 0.74, 0.42], tip: [0, 0, 0.112] },      // (prongs: a fork held down with the finger along its back, while the other hand cuts)
    plate: { o: [-0.110, -0.222, 0.024], z: [0, -1, 0], y: [0, 0, 1], f: [0.40, 0.05, 0.50], tip: [0, 0, 0] },      // (by its rim: the thumb on top, the fingers under it)
    tray: { o: [-0.022, -0.110, 0.012], z: [0, 0, 1], y: [-1, 0, 0], f: [-0.35, 0, 1.2], tip: [0, 0, 0] },
    sheet: { o: [-0.030, -0.170, 0.050], z: [0, 0, 1], y: [-0.55, -0.83, 0], f: [0.30, 0.10, 0.60], tip: [0, 0, 0] }, phone: { o: [-0.046, -0.112, 0.022], z: [-1, 0, 0], y: [0, -0.42, 0.91], f: [0.26, 0, 0.30], tip: [0, 0, 0] },
    bag: { o: [-0.020, -0.105, 0.020], z: [-1, 0, 0], y: [0, 1, 0], f: [0.85, 0, 0.2], tip: [0, 0, 0] }, rag: { o: [-0.030, -0.110, 0.014], z: [0, -1, 0], y: [1, 0, 0], f: [0.10, 0, 0.5], tip: [0, 0, 0] }, pad: { o: [-0.055, -0.120, 0.040], z: [-0.55, 0, 0.84], y: [0, -1, 0], f: [0.42, 0, 0.35], tip: [0, 0, 0] }
  };
  for (const k in GRIP) { const g = GRIP[k], z = unit(g.z), y = unit(add(g.y, z, -dot(g.y, z))); g.R = cols(cross(y, z), y, z); const M = [-1, 0, 0, 0, 1, 0, 0, 0, 1]; g.L = mul(mul(M, g.R), M); }      // (the left hand is the right one in a mirror)
  // What is held with both hands is put where it belongs, and the hands go to it: e: where on the thing the right hand takes it, seen by who holds it (x: to their right, y: the top of the thing, z: away from them), dir, pal: how that hand is turned there, axis: about what it may turn, and how far, at: which place of the hand is at e
  const BOTH = {
    card: { e: [0.092, -0.045, 0], dir: [-0.50, 0.86, -0.05], pal: [-0.86, -0.50, 0], axis: [0, 0, 1], give: [0.75, 0.16], at: 'pinch', f: [0.30, 0.10, 0.60] },
    burger: { e: [0.047, 0.026, 0.004], dir: [-0.22, 0.55, 0.80], pal: [-0.97, -0.22, 0], axis: [1, 0, 0], give: [0.6, 0.3], at: 'grab', f: [0.10, 0, 0.75] },
    tray: { e: [0.170, 0.004, -0.02], dir: [-0.55, 0.05, 0.83], pal: [-0.30, 0.95, 0], axis: [0, 1, 0], give: [0.5, 0.2], at: 'fingers', f: [0.05, 0, 0.9] },
    box: { e: [0.150, 0.080, 0], dir: [-0.10, 0, 0.99], pal: [-0.99, 0.1, 0], axis: [1, 0, 0], give: [0.6, 0.2], at: 'palm', f: [0.0, 0, 0.8] }
  };
  const mir = (p, m) => m > 0 ? p : [-p[0], p[1], p[2]];
  // a hand with nothing in it: which way its fingers point and where its palm looks
  const flat = (m, dir, pal) => { const f = unit(dir), n = unit(add(pal, f, -dot(pal, f))), X = n.map(x => -m * x), Y = f.map(x => -x); return cols(X, Y, cross(X, Y)); };
  const SPOT = { wrist: [0, 0, 0], palm: [-0.022, -0.090, 0.010], heel: [-0.012, -0.030, 0.006], finger: [-0.038, -0.160, 0.036], fist: [-0.010, -0.115, 0.014], pinch: [-0.035, -0.116, 0.046], grab: [-0.032, -0.125, 0.030], fingers: [-0.030, -0.150, 0.016] };      // places on the right hand, seen from its wrist

  // ----------------------------------------------------------------------------- what a hand is asked to do. o: p: where to ([x, y, z] in seat space, or a function that gives it: the mouth moves), and either
  //   what: the thing in it, dir: where its z points, up: where its y points (its tip goes to p), or  dir, pal: where the fingers point and the palm looks, at: a place of SPOT (that goes to p)
  //   give: [how far it may roll about dir, how far dir may be off] (radians) if that is easier for the wrist; f: the fingers; phi: the elbow
  function wish(F, m, o, at) {
    const g = o.what && gripOf(F, m, o.what), k = 1 / k1(F); let R, r;
    if (g) { const z = unit(o.dir), y = unit(add(o.up || [0, 1, 0], z, -dot(o.up || [0, 1, 0], z))); R = mul(cols(cross(y, z), y, z), T(m > 0 ? g.R : g.L)); const tip = o.tip || g.tip; r = add(mir(g.o, m), on(m > 0 ? g.R : g.L, mir(tip, m)), 1); } else { R = flat(m, o.dir, o.pal); r = mir(SPOT[o.at || 'wrist'], m); }
    const w = { m, o, r, R, phi: o.phi === undefined ? 0.4 : o.phi, f: o.f || (g ? g.f : [0.22, 0, 0]), p: typeof o.p === 'function' ? () => o.p().map(x => x * k) : o.p.map(x => x * k) }; const G = o.give || [0.35, 0.25], B = o.B || chest(F), p = typeof w.p === 'function' ? w.p() : w.p, ax = unit(o.axis || o.dir), s1 = unit(cross(ax, Math.abs(ax[1]) < 0.8 ? [0, 1, 0] : [1, 0, 0])), s2 = cross(ax, s1);
    // the easiest way to do it: tried from several places, then closer and closer
    const trial = q => { const Z = q[1] || q[2] || q[3] ? mul(about(ax, q[1]), mul(about(s1, q[2]), mul(about(s2, q[3]), R))) : R, c = sub(p, on(Z, r)), s = solve(F.v, m, B, c, Z, q[0]); return [dear(s, q[0], c, m, at) + 0.30 * (G[0] ? sq(q[1] / G[0]) : 0) + 0.30 * (G[1] ? (sq(q[2]) + sq(q[3])) / sq(G[1]) : 0), Z]; };
    let best = null; for (const s0 of o.phi === undefined ? [0.2, 0.9] : [o.phi]) { let q = [s0, 0, 0, 0], c = trial(q); for (let h = 0.32; h > 0.03; h /= 2) for (let n = 0; n < 2; n++) for (let j = 0; j < 4; j++) { if (j === 1 && !G[0] || j > 1 && !G[1]) continue; for (const e of [h, -h]) { const a = q.slice(); a[j] += e; const d = trial(a); if (d[0] < c[0]) { c = d; q = a; break; } } } if (!best || c[0] < best[0][0]) best = [c, q]; }
    w.R = best[0][1]; w.q = quat(w.R); w.phi = best[1][0]; w.cost = best[0][0]; return w;
  }

  // ----------------------------------------------------------------------------- one step on for the hands: each is on its way from where it was to the last thing asked of it. A new wish may come before the last is there: the hand then goes over into it in one curve
  const fresh = seed => ({ seed, t: 0, mine: { 1: 1, '-1': 1 }, hand: { 1: null, '-1': null }, has: { 1: null, '-1': null }, s: {}, act: null, feet: null, chew: 0, said: 0 });
  const state = F => F.manner || (F.manner = fresh(Math.floor((F.c && F.c.seed || 0) + 1 + 7919 * hash(MANNERS.n = (MANNERS.n || 0) + 1, 3))));
  function ask(F, m, o, dur = 0.6, at) { const M = state(F), H = M.hand[m] || (M.hand[m] = { L: [], now: null }), w = wish(F, m, o, at || M.at), a = at || M.at; M.off = M.off || {}; M.off[m] = false; let late = 0; dur = Math.max(0.05, dur);
    if (H.L.length > 5 && H.now) H.L = [{ w: { q: H.now.q, R: turned(H.now.q), r: [0, 0, 0], p: H.now.p, phi: H.now.phi, f: H.now.f, o: {} }, u: 1, dur: 1, late: 0 }];
    // from the lap onto the table and back a hand goes round its edge
    if (H.now && a && a.y !== undefined && dur > 0.2) { const p = H.now.p, q = sub(typeof w.p === 'function' ? w.p() : w.p, on(w.R, w.r)), T = a.y + 0.02, low = p[1] < T, down = q[1] < T; if (low !== down) { const s = low ? p : q, x = clamp((low ? q : p)[0], -0.30, 0.30), g = low ? q : p; H.L.push({ w: { q: slerp(H.now.q, w.q, 0.5), R: turned(slerp(H.now.q, w.q, 0.5)), r: [0, 0, 0], p: [lerp(s[0], x, 0.6) + m * 0.04, a.y + 0.085, Math.min(a.z - 0.085, g[2] - 0.12)], phi: w.phi, f: [0.2, 0, 0.1], o: {} }, u: 0, dur: dur * 0.62, late: 0 }); late = dur * 0.34; dur *= 0.80; } }
    H.L.push({ w, u: H.now || H.L.length ? 0 : 1, dur, late }); return w; }
  const ARM = [3, 8, 9, 28, 24, 26, 45, 18, 40, 42];      // the numbers of an arm; the left one's: 4, 2 and 2 places on, the others 1
  function hands(F, dt, B = chest(F)) {
    const M = state(F), v = F.v; for (const m of [1, -1]) {
      const H = M.hand[m]; if (!H || !H.L.length) continue; const share = soft(M.mine[m]), ii = m > 0 ? 0 : 1, keep = share < 1 ? ARM.map((j, n) => v[j + (n < 3 ? ii * (n ? 2 : 4) : ii)]) : null; if (share <= 0 && M.off && M.off[m]) { H.L.length = 0; H.now = null; continue; } let p = null, q = null, phi = 0, f = null; for (const l of H.L) { if (l.late > 0) { l.late -= dt; if (p) continue; } l.u = Math.min(1, l.u + dt / l.dur); const k = soft(l.u), w = l.w, R = w.q, c = sub(typeof w.p === 'function' ? w.p() : w.p, on(w.R, w.r)); if (!p) { p = c; q = R; phi = w.phi; f = w.f.slice(); } else if (k > 0) { q = slerp(q, R, k); const r = w.r, a = add(p, on(turned(q), [0, 0, 0])); p = mix(a, c, k); phi = lerp(phi, w.phi, k); const kf = w.o.late ? soft(clamp((l.u - w.o.late) / (1 - w.o.late), 0, 1)) : k; f = f.map((x, i) => lerp(x, w.f[i], kf)); } }
      for (let n = H.L.length - 1; n > 0; n--) if (H.L[n].u >= 1) { H.L.splice(0, n); break; } H.now = { p, q, f, phi };
      const R = turned(q), r = H.L[H.L.length - 1].w.r, tip = add(p, on(R, r)); let s = null, c = p; for (let n = 0; n < 4; n++) { s = solve(v, m, B, c, R, phi); put(v, m, s); const P = palm(F, m, B), e = sub(tip, add(P.p, on(P.R, r))); if (Math.hypot(...e) < 0.0015) break; c = add(c, e, 0.85); const f = sub(c, p), l = Math.hypot(...f); if (l > 0.06) { c = add(p, f, 0.06 / l); if (n > 1) break; } }      // (where the wrist cannot turn all the way, the tip of the fork still gets to where it is to be)
      const i = m > 0 ? 0 : 1; v[18 + i] = f[0]; v[40 + i] = f[1]; v[42 + i] = f[2]; H.far = s.far; if (keep) ARM.forEach((j, n) => { v[j + (n < 3 ? i * (n ? 2 : 4) : i)] = lerp(keep[n], v[j + (n < 3 ? i * (n ? 2 : 4) : i)], share); });
    }
  }
  // where a thing in the hand is. (In the library a fork, a pen and the like point away from who holds them: to -z)
  const LEVEL = { glass: 1, cup: 1, stem: 1, ear: 1, plate: 1, tray: 1 };      // (what stands stays upright, also where the wrist does not quite follow)
  // What one drinks from: { with: 'glass' 'cup' 'stem' 'ear' (by its handle), h: how high the rim is, rim: how wide, r: how thick where it is held, hold: how high up, ear: [how far out, how high] the handle }.
  // vessel(meta, box): the same from what a prop says of itself (grip, hold, handle) and its size
  const VESSEL = { glass: { r: 0.0345, hold: 0.060, h: 0.118, rim: 0.032 }, cup: { r: 0.041, hold: 0.034, h: 0.088, rim: 0.038 }, stem: { r: 0.004, hold: 0.062, h: 0.205, rim: 0.030 }, ear: { ear: [0.066, 0.040], h: 0.070, rim: 0.045 } };
  function vessel(meta = {}, box) { const w = box ? Math.min(box.max.x - box.min.x, box.max.z - box.min.z) / 2 : 0.036, h = box ? box.max.y - 0.001 : 0.118, r = meta.grip || w, thin = r < 0.012, ear = meta.handle; return ear ? { with: 'ear', h, rim: w * 0.95, ear: [Math.hypot(ear[0], ear[1]), ear[2]] } : { with: thin ? 'stem' : h < 0.095 ? 'cup' : 'glass', h, rim: thin ? w * 0.72 : w * 0.95, r, hold: meta.hold || (h < 0.095 ? h * 0.42 : 0.06) }; }
  // how it lies in the hand then. What is round: the pads of all five fingers touch it (a stem: thumb and two fingers); for thicker things the thumb goes farther out. A handle: between the thumb and the side of the first finger, as a fork
  const SIZED = {}, gripOf = (F, m, what) => {
    const V = VESSEL[what]; if (!V) return GRIP[what]; const z = state(F).size && state(F).size[m] || V, k = what + [z.r || 0, z.hold || 0, ...(z.ear || [0, 0])].map(x => Math.round(x * 500)).join(); if (SIZED[k]) return SIZED[k]; const G = (o, Z, Y, f) => { const g = { o, f, tip: [0, z.h || V.h, (z.rim || V.rim) * 0.94] }, y = unit(Y), q = unit(add(Z, y, -dot(Z, y))); g.R = cols(cross(y, q), y, q); const X = [-1, 0, 0, 0, 1, 0, 0, 0, 1]; g.L = mul(mul(X, g.R), X); return SIZED[k] = g; };
    if (what === 'ear') { const [x, y] = z.ear || V.ear, d = [-0.80, -0.60, 0]; return G([-0.035 + d[0] * (x - 0.004), -0.116 + d[1] * (x - 0.004), 0.046 - y], [-0.60, 0.80, 0], [0, 0, 1], [0.55, 0.24, 0.40]); }
    const b = 0.02 - (z.hold || V.hold), u = b - 0.02, r = clamp(z.r || V.r, 0.004, 0.056); if (r < 0.012) return G([-0.036 - 0.010 * u, -0.091 - 0.228 * u, b], [-1, 0, 0], [-0.010, -0.228, 1], [0.437, 0.174, 1.196]); return G([-0.040 - r + 0.198 * u, -0.121 - 0.080 * u, b], [-1, 0, 0], [0.198, -0.080, 1], [0.10, 0.30, 1.33 + (r - 0.027) * 8.5]);
  };
  const RODS = { fork: 1, spoon: 1, sticks: 1, knife: 1, pen: 1, prongs: 1 };
  const _g = new THREE.Matrix4(); function grip(F, m, what, out = new THREE.Matrix4()) { if (BOTH[what] && state(F).both) return held(F, out); const g = gripOf(F, m, what); if (!g) return out; const P = palm(F, m), s = k1(F), M = state(F), H = M.hand[m], Q = mul(LEVEL[what] && H && H.now && M.mine[m] >= 1 ? turned(H.now.q) : P.R, m > 0 ? g.R : g.L), R = RODS[what] ? [-Q[0], Q[1], -Q[2], -Q[3], Q[4], -Q[5], -Q[6], Q[7], -Q[8]] : Q, o = add(P.p, on(P.R, mir(g.o, m))); return out.set(R[0], R[1], R[2], o[0] * s, R[3], R[4], R[5], o[1] * s, R[6], R[7], R[8], o[2] * s, 0, 0, 0, 1); }

  // something taken in both hands: X: { what, p, dir, up, e } (where its middle is, where its front and its top point; p may be a function; e: where the right hand takes it, if it is larger or smaller than usual). null: let go
  function both(F, X, dur = 0.6) {
    const M = state(F); M.both = X; if (!X) return; const b = BOTH[X.what]; for (const m of [1, -1]) { const z = unit(X.dir.map(x => -x)), y = unit(add(X.up || [0, 1, 0], z, -dot(X.up || [0, 1, 0], z))), R = cols(cross(y, z), y, z), e = mir(X.e || b.e, m), off = on(R, e), p = X.p; ask(F, m, { p: typeof p === 'function' ? () => add(p(), off) : add(p, off), at: b.at, dir: on(R, mir(b.dir, m)), pal: on(R, mir(b.pal, m)), axis: on(R, mir(b.axis, m)), give: b.give, f: b.f, late: X.late }, dur); }
  }
  // where that is now: as the hands hold it, for they may not be quite there yet
  function held(F, out = new THREE.Matrix4()) {
    const M = state(F), X = M.both; if (!X) return null; const b = BOTH[X.what], s = k1(F), q = [1, -1].map(m => { const P = palm(F, m); return add(P.p, on(P.R, mir(SPOT[b.at], m))); }), z0 = unit(X.dir.map(x => -x)), x = unit(sub(q[0], q[1])), z = unit(add(z0, x, -dot(z0, x))), y = cross(z, x), R = cols(x, y, z), e = X.e || b.e, c = add(mix(q[0], q[1], 0.5), on(R, [0, -e[1] / s, -e[2] / s])); return out.set(-R[0], R[1], -R[2], c[0] * s, -R[3], R[4], -R[5], c[1] * s, -R[6], R[7], -R[8], c[2] * s, 0, 0, 0, 1);
  }

  // ----------------------------------------------------------------------------- numbers that follow what is asked of them without a jerk
  function glide(M, k, to, dt, w = 7) { const s = M.s[k] || (M.s[k] = [to, 0]), e = Math.exp(-w * dt), d = s[0] - to, c = s[1] + w * d; s[0] = to + (d + c * dt) * e; s[1] = (s[1] - w * c * dt) * e; return s[0]; }

  // ----------------------------------------------------------------------------- seated
  // what a table is like from a seat. seat, table: marks of a room
  function seat(s, table, tall = 1) {
    const h = (s.h || 0) * D2R, c = Math.cos(h), n = Math.sin(h), see = (x, y) => { const a = x - s.x, b = y - s.y; return [a * c - b * n, a * n + b * c]; }, o = { high: s.z, sort: s.sort || 'chair', tall, rest: s.rest || (s.z > 0.58 ? Math.max(0.12, s.z - 0.46) : 0) }; if (!table) return finish(o);
    const [tx, tz] = see(table.x, table.y); let e = 9; if (table.r) e = tz - Math.sqrt(Math.max(0, sq(table.r) - sq(Math.min(Math.abs(tx), table.r * 0.8)))); else { const a = ((table.h || 0) - (s.h || 0)) * D2R, hw = table.w / 2, hd = table.d / 2; e = tz - (Math.abs(Math.sin(a)) * hw + Math.abs(Math.cos(a)) * hd); }
    o.top = table.z; o.edge = clamp(e, 0.10, 0.5); o.plate = s.plate ? see(s.plate[0], s.plate[1]) : [0, o.edge + 0.17]; o.mid = [tx, tz]; return finish(o);
  }
  function finish(o) { const k = 1 / (o.tall || 1); if (o.top !== undefined) { o.y = (o.top - o.high) * k; o.z = (o.edge === undefined ? 0.24 : o.edge) * k; if (!o.plate) o.plate = [0, (o.edge || 0.24) + 0.17]; } return o; }
  // where hands rest. Each gives [right or left hand] a wish, in meters of the seat
  const REST = {
    table: (m, a, r) => ({ p: [m * (0.15 + 0.03 * r), a.top - a.high + 0.036, a.edge + 0.115 + 0.03 * r], at: 'heel', dir: [-m * (0.62 + 0.2 * r), -0.10, 0.78], pal: [-m * 0.30, -0.95, 0], f: [0.22, 0, 0.1] }),
    near: (m, a, r) => ({ p: [m * (0.13 + 0.04 * r), a.top - a.high + 0.036, a.edge + 0.045], at: 'heel', dir: [-m * 0.80, -0.06, 0.60], pal: [-m * 0.35, -0.93, 0], f: [0.30, 0, 0.1] }),
    lap: (m, a, r) => ({ p: [m * (0.100 + 0.03 * r), 0.236 + 0.010 * m, 0.128 + 0.04 * r], at: 'wrist', dir: [-m * 0.58, -0.36, 0.73], pal: [-m * 0.2, -0.9, -0.35], f: [0.24, 0, 0.1] }),
    fold: (m, a, r) => m > 0 ? { p: [0.035, a.top - a.high + 0.066, a.edge + 0.125], at: 'palm', dir: [-0.93, -0.12, 0.34], pal: [-0.10, -0.97, 0.1], f: [0.30, 0, 0.2] } : { p: [-0.030, a.top - a.high + 0.032, a.edge + 0.115], at: 'palm', dir: [0.94, -0.02, 0.33], pal: [0.10, -0.97, 0], f: [0.24, 0, 0.1] },
    glass: (m, a) => ({ what: 'glass', p: [a.glass[0], a.top - a.high, a.glass[1]], tip: [0, 0, 0], dir: [-m * 0.68, 0, -0.73], axis: [0, 1, 0], give: [0.5, 0.05] })
  };
  // more of them. chin: the elbow on the table, the head on the hand; arms: folded on the edge of the table; over: an arm along the back of a bench
  Object.assign(REST, {
    chin: (m, a, r, F) => ({ p: () => { const h = head(F, [m * 0.022, 1.528, 0.108]).map(x => x * k1(F)); return [h[0] + m * 0.008, h[1] + 0.026, h[2] - 0.018]; }, at: 'fist', dir: [-m * 0.34, 0.90, -0.26], pal: [-m * 0.55, -0.36, -0.75], give: [1.2, 0.6], f: [0.78, 0.05, 0.3], phi: 0.15 }),
    cheek: (m, a, r, F) => ({ p: () => { const h = head(F, [m * 0.066, 1.565, 0.070]).map(x => x * k1(F)); return [h[0] + m * 0.010, h[1], h[2]]; }, at: 'palm', dir: [m * 0.06, 0.95, -0.30], pal: [-m * 0.90, 0.10, -0.40], give: [0.8, 0.5], f: [0.18, 0, 0.3], phi: 0.2 }),
    arms: (m, a) => m > 0 ? { p: [-0.055, a.top - a.high + 0.078, a.edge + 0.075], at: 'wrist', dir: [-0.97, -0.10, 0.10], pal: [0, -1, 0.1], f: [0.25, 0, 0.1], give: [0.5, 0.3] } : { p: [0.050, a.top - a.high + 0.036, a.edge + 0.105], at: 'wrist', dir: [0.97, -0.05, 0.14], pal: [0, -1, 0], f: [0.25, 0, 0.1], give: [0.5, 0.3] },
    over: (m) => ({ p: [m * 0.47, 0.545, -0.135], at: 'wrist', dir: [m * 0.80, -0.52, 0.10], pal: [m * 0.2, -0.3, -0.9], f: [0.18, 0, 0.1], give: [1.2, 0.7], phi: 0.8 })
  });
  REST.side = (m, a, r) => ({ p: [m * (0.205 + 0.02 * r), a.top - a.high + 0.036, a.edge + 0.055 + 0.02 * r], at: 'heel', dir: [-m * 0.22, -0.08, 0.97], pal: [-m * 0.35, -0.93, 0], f: [0.26, 0, 0.1] });      // (beside a plate)
  const LEGS = { flat: (m, r) => [m * (0.115 + 0.03 * r), 0, 0.36 + 0.05 * r * m, 0, 0.14], ahead: (m, r) => [m * (0.10 + 0.03 * r), 0, 0.47 + 0.03 * m * r, 0, 0.12], back: (m, r) => [m * (0.12 + 0.02 * r), m > 0 ? 0 : 0.028, m > 0 ? 0.30 : 0.19, m > 0 ? 0 : -0.42, 0.10], wide: (m, r) => [m * (0.185 + 0.03 * r), 0, 0.37 - 0.02 * m, 0, 0.30], knee: (m) => m > 0 ? [-0.12, 0.13, 0.46, -0.25, -0.40] : [-0.10, 0, 0.40, 0, 0.06], cross: (m) => m > 0 ? [-0.045, 0.018, 0.50, 0.28, -0.05] : [-0.025, 0, 0.44, 0, 0.20] };      // feet: to the side, up, ahead, tipped, turned out

  // the body: hips, legs, trunk; what the mood wants is in P (lean: + over the table, - back in the chair)
  function base(F, dt, t, a, P) {
    const v = F.v, M = state(F), k = 1 / k1(F), r = hash(M.seed, 11), br = Math.sin(t * 1.45 + r * 6), sole = F.made && F.made.kit ? F.made.kit.sole : 0; for (let i = 0; i < 48; i++) if (i !== 16) v[i] = 0;
    const lean = glide(M, 'lean', P.lean, dt, P.quick || 4.5), side = glide(M, 'side', P.side || 0, dt, 3.5), turn = glide(M, 'turn', P.turn || 0, dt, 4), back = clamp(-lean, 0, 0.4), fwd = Math.max(0, lean), tip = 0.05 + 0.55 * back - 0.42 * fwd, z = -0.055 * SM(0.02, 0.2, back) + 0.03 * SM(0, 0.4, fwd);
    MV.hips(F, 0.012 * side * 10 * 0.1, SIT * k - HY - sole, z * k, 0.35 * turn, 0, tip); M.tip = tip; const inv = new THREE.Matrix4().copy(F.hip).invert(), fl = -a.high * k + (a.rest ? a.rest * k : 0), way = LEGS[P.legs || 'flat'];
    for (const m of [1, -1]) { const w = way(m, r - 0.5), n = 'f' + m, x = glide(M, n + 0, w[0], dt, 4), y = glide(M, n + 1, w[1], dt, 6), q = glide(M, n + 3, w[3], dt, 5), o = glide(M, n + 4, w[4], dt, 4), zf = glide(M, n + 2, a.rest ? Math.min(w[2], 0.27) : w[2], dt, 4), p = new THREE.Vector3(x, fl + y, zf).applyMatrix4(inv), rl = MV.roll(q); MV.leg(v, m, [p.x, p.y + rl[0], p.z + rl[1]], q - tip, o, Math.max(0, rl[2])); }
    v[12] = lean * 0.62 + (lean < 0 ? 0.38 * lean : 0) + 0.03 - 0.005 * br; v[13] = 0.65 * turn; v[21] = side; v[38] = 0.5 + 0.5 * br; M.lean = lean; return v;
  }
  // the head looks at a point (seat space, meters), the eyes do the rest
  const EYE = { uE: { value: { x: 0.0306, y: 1.6451, z: 0.1091 } } };
  function gaze(F, dt, p, P = {}) {
    const v = F.v, M = state(F), B = chest(F), s = 1 / k1(F); let yaw = 0, down = 0, d = null; if (p) { const e = add(on(B.R, [0, 1.62, 0.03]), B.t); d = back(B.R, sub([p[0] * s, p[1] * s, p[2] * s], e)); yaw = Math.atan2(d[0], Math.max(d[2], 0.02) + Math.max(0, Math.abs(d[0]) * 0.1)); down = -Math.atan2(d[1], Math.hypot(d[0], d[2])); }
    const w = P.quick || 6.5; v[14] = glide(M, 'yaw', clamp(yaw * (P.share || 0.78), -1.15, 1.15), dt, w); v[15] = glide(M, 'down', clamp(down * (P.down || (down > 0 ? 0.56 : 0.72)) + (P.nod || 0), -0.45, 0.72), dt, w); v[20] = glide(M, 'tilt', P.tilt || 0, dt, 3.5);
    if (!F.U) F.U = EYE; F.look = p ? add([0, EYE.uE.value.y, EYE.uE.value.z], unit(d), 2) : null; if (AVATAR.face && AVATAR.face.live) AVATAR.face.live(F, dt, M.t);
  }
  // a mouth that talks: syllables, now and then a pause for breath. k: how loud
  function speak(F, t, k = 1) { const v = F.v, M = state(F), r = M.seed * 0.37, s = 0.5 + 0.5 * Math.sin(t * 27 + 2.2 * Math.sin(t * 7.3 + r)), w = SM(-0.25, 0.35, Math.sin(t * 5.1 + r) + 0.55 * Math.sin(t * 2.3 + 2 * r)), open = k * w * (0.035 + 0.15 * s * (0.6 + 0.4 * Math.sin(t * 3.7 + r))); v[17] = Math.max(v[17], open); v[23] = clamp(v[23] + 0.18 * k * Math.sin(t * 2.9 + r) * w, -0.3, 1); v[44] = Math.max(v[44], 0.55 * k * SM(0.55, 1, Math.sin(t * 1.9 + 3 * r))); return open; }

  // ----------------------------------------------------------------------------- what they do by themselves: how they lean, where their hands lie; changed every now and then
  // [lean, right hand, left hand]
  const WAYS = {
    easy: [[-0.12, 'lap', 'lap'], [0.05, 'table', 'table'], [0.10, 'fold', 'fold'], [-0.06, 'near', 'lap'], [-0.09, 'lap', 'near'], [0.01, 'near', 'near'], [0.13, 'arms', 'arms'], [0.02, 'glass', 'lap'], [-0.10, 'near', 'over'], [0.36, 'near', 'chin']],
    talk: [[0.10, 'table', 'table'], [0.14, 'near', 'table'], [0.03, 'table', 'lap'], [0.15, 'fold', 'fold'], [-0.05, 'near', 'near'], [0.12, 'near', 'arms'], [-0.09, 'near', 'over']],
    listen: [[0.12, 'fold', 'fold'], [-0.12, 'lap', 'lap'], [-0.05, 'near', 'lap'], [0.08, 'table', 'near'], [0.03, 'near', 'near'], [0.36, 'near', 'chin'], [0.36, 'chin', 'near'], [0.38, 'cheek', 'near'], [0.14, 'arms', 'arms'], [0.05, 'glass', 'near'], [-0.10, 'lap', 'over']],
    wait: [[-0.08, 'lap', 'lap'], [0.10, 'fold', 'fold'], [0.05, 'near', 'near']], read: [[0.02, 'lap', 'lap']], phone: [[0.06, 'phone', 'near'], [-0.08, 'phone', 'lap']], laptop: [[0.07, 'keys', 'keys']]
  };
  // hands that hold something while nothing is done with it
  Object.assign(REST, {
    phone: (m, a) => ({ what: 'phone', p: [m * 0.05, (a.y === undefined ? 0.42 : a.top - a.high + 0.175), (a.edge || 0.28) + 0.045], dir: [-m * 0.05, 0.64, -0.77], up: [0, 0.77, 0.64], give: [0.25, 0.25] }),
    keys: (m, a) => ({ p: [m * 0.075, a.top - a.high + 0.040, (a.laptop === undefined ? a.edge + 0.17 : a.laptop) - 0.050], at: 'heel', dir: [-m * 0.28, -0.06, 0.95], pal: [-m * 0.12, -0.99, 0], f: [0.42, 0.10, 0.1] }),
    tool: (m, a, r, what) => ({ what, p: [a.plate[0] + m * (0.055 + 0.02 * r), a.top - a.high + 0.075, a.plate[1] - 0.045], dir: [-m * 0.62, -0.26, 0.74], give: [0.5, 0.25] }),
    held: (m, a, r, what) => ({ what, p: [m * (0.13 + 0.03 * r), a.top - a.high + 0.10, a.edge + 0.12], tip: [0, 0, 0], dir: [-m * 0.68, 0, -0.73], axis: [0, 1, 0], give: [0.6, 0.08] })
  });
  const TOOL = RODS, resting = (F, m, name) => { const M = state(F), a = M.at; if (a.stand) { const h = M.has[m], T = h && TOTE[h]; return T ? T(F, m) : { p: by(F, [m * 0.215, 0.80, 0.06]), at: 'palm', dir: [0, -0.96, 0.28], pal: [-m, 0, 0], give: [0.5, 0.4] }; } const r = hash(M.seed, 21 + m + (M.n || 0)) - 0.5, h = M.has[m]; return h && TOOL[h] ? REST.tool(m, a, r, h) : h === 'phone' ? REST.phone(m, a, r) : h ? REST.held(m, a, r, h) : a.y === undefined && !/lap|phone|menu|over/.test(name) ? REST.lap(m, a, r) : a.full && /table|near|fold|arms|glass/.test(name) ? REST.side(m, a, r) : name === 'glass' && !(a.glass && a.glass[0] * m > 0) || name === 'over' && !/booth|bench|sofa/.test(a.sort) ? REST.near(m, a, r) : REST[name](m, a, r, F); };
  function mind(F, dt, t, mood) {
    const M = state(F), a = M.at, W = WAYS[mood] || WAYS.easy; M.n = M.n || 0; M.wait = (M.wait || 0) - dt; if (M.mood !== mood || M.wait < 0 && !M.act) { const was = M.mood; M.mood = mood; M.n++; M.wait = 5 + 14 * hash(M.seed, 31 + M.n); M.way = W[Math.floor(hash(M.seed, 41 + M.n) * W.length) % W.length]; const L = ['flat', 'flat', 'ahead', 'back', 'cross', 'wide', 'knee', 'knee'].filter(x => !(x === 'wide' && F.c && F.c.frame > 0.5) && !(x === 'knee' && (a.rest || F.room || a.y !== undefined && a.y < 0.27))); if (!M.legs || hash(M.seed, 51 + M.n) < 0.4) M.legs = L[Math.floor(hash(M.seed, 61 + M.n) * L.length)]; M.tilt = 0.10 * (hash(M.seed, 71 + M.n) - 0.5); M.sway = 0.05 * (hash(M.seed, 81 + M.n) - 0.5); if (!M.act && !M.both) for (const m of [1, -1]) if (!M.stay || !M.stay[m]) ask(F, m, resting(F, m, M.way[m > 0 ? 1 : 2]), was ? 0.8 + 0.5 * hash(M.seed, 91 + M.n) : 0.01); }
    return { lean: M.way[0], legs: M.legs, tilt: M.tilt, side: M.sway };
  }

  // ----------------------------------------------------------------------------- things done at a table: what happens when. Each step comes at its time, also when the one before is not quite over
  const say = (M, what) => { const o = M.act && M.act.o; if (o && o.on) o.on(what); };
  const DO = {
    bite(F, M, o) {
      const m = o.m || 1, w = o.with || 'fork', a = M.at, top = a.y === undefined ? 0.29 : a.top - a.high, P = o.at || (a.stand ? [m * 0.10, 1.10, 0.36] : [a.plate[0], top + 0.02, a.plate[1]]), q = hash(M.seed, 101 + (M.bites = (M.bites || 0) + 1)), lips = d => () => add(mouth(F), on(chest(F).R, d)), go = (p, dir, dur, give, e) => ask(F, m, Object.assign({ what: w, p, dir, give }, e), dur), D = [-m * 0.42, -0.66, 0.62], L = [-m * 0.62, -0.05, -0.30], N = [-m * (0.50 + 0.1 * q), 0.10, -0.86]; M.see = P;
      return [[0, () => go([P[0] + m * 0.012, P[1] + 0.055, P[2] - 0.015], D, 0.44, [0.5, 0.3])], [0.30, () => go(P, [D[0], D[1] - 0.15, D[2]], 0.24, [0.5, 0.3])], [0.55, () => say(M, 'take')], [0.58, () => go([P[0] + m * 0.03, P[1] + 0.12, P[2] - 0.08], L, 0.36, [0.6, 0.4])], [0.74, () => { M.eat = 1; M.see = null; go(lips([0, 0, -0.010]), N, 0.64, [0.8, 0.45]); }], [0.98, () => { M.open = 0.42; }], [1.36, () => say(M, 'mouth')], [1.38, () => { go(lips([m * 0.05, -0.02, 0.12]), N, 0.28, [0.8, 0.45]); M.open = 0; M.chew = 3.5 + 2.5 * q; }], [1.60, () => { M.eat = 0; ask(F, m, resting(F, m, M.way ? M.way[m > 0 ? 1 : 2] : 'near'), 0.78); }], [2.25, null]];
    },
    sip(F, M, o) {
      const m = o.m || 1, w = o.with || 'glass'; M.size = M.size || {}; if (o.r || o.h || o.ear) M.size[m] = { r: o.r, h: o.h, hold: o.hold, rim: o.rim || o.r, ear: o.ear }; else if (M.has[m] !== w) M.size[m] = null; const g = gripOf(F, m, w), a = M.at, top = a.y === undefined ? 0.29 : a.top - a.high, P = o.at || (a.stand ? [m * 0.15, 1.08, 0.35] : [m * 0.17, top, a.edge + 0.20]), had = M.has[m] === w, dir = o.dir || (w === 'ear' ? [-m * 0.22, 0, -0.97] : [-m * 0.68, 0, -0.73]), go = (p, d, dur, e) => ask(F, m, Object.assign({ what: w, p, dir: d, tip: [0, 0, 0], axis: [0, 1, 0], give: [0.5, 0.05] }, e), dur), rim = g.tip, open = [g.f[0] - 0.20, 0, g.f[2] + 0.22];
      const lift = u => ({ tip: rim, up: [0, Math.cos(u), -Math.sin(u)], axis: [0, Math.cos(u), -Math.sin(u)], give: [0.5, 0.10] }), face = u => [-m * (w === 'ear' ? 0.12 : 0.42) * Math.cos(u), -Math.sin(u) * 0.9, -Math.cos(u) * 0.9], at = () => add(mouth(F), on(chest(F).R, [0, -0.006, 0.010])); M.see = had ? null : P;
      return (had ? [] : [[0, () => go([P[0] + m * 0.055, P[1], P[2] - 0.035], dir, 0.46, { f: open })], [0.38, () => go(P, dir, 0.26, { f: g.f, late: 0.5 })], [0.66, () => { M.has[m] = w; say(M, 'take'); }]]).concat([[0.70, () => { M.see = null; M.eat = 0.35; go(at, face(0.12), 0.80, lift(0.12)); }], [1.30, () => { M.open = 0.10; go(at, face(o.tilt || 0.62), 0.45, lift(o.tilt || 0.62)); M.nod = -0.16; }], [1.80, () => say(M, 'mouth')], [2.35, () => { M.open = 0; M.nod = 0; M.eat = 0; }], [2.30, () => had && a.stand ? ask(F, m, TOTE[w](F, m), 0.75) : go(had ? REST.held(m, a, 0, w).p : [P[0], P[1] + 0.05, P[2]], dir, 0.75, { up: [0, 1, 0] })]].sort((x, y) => x[0] - y[0]), had ? [[3.0, null]] : [[2.85, () => go(P, dir, 0.32)], [3.20, () => { M.has[m] = null; say(M, 'put'); }], [3.24, () => go([P[0] + m * 0.055, P[1] + 0.01, P[2] - 0.035], dir, 0.26, { f: open })], [3.40, () => ask(F, m, resting(F, m, M.way ? M.way[m > 0 ? 1 : 2] : 'near'), 0.6)], [3.95, null]]);
    },
    // a bite of something held in both hands
    munch(F, M, o) {
      const w = o.what || 'burger', a = M.at, top = a.y === undefined ? 0.29 : a.top - a.high, P = o.at || (a.stand ? [0, 1.10, 0.34] : [a.plate[0], top + 0.035, a.plate[1]]), q = hash(M.seed, 111 + (M.bites = (M.bites || 0) + 1)), had = M.both && M.both.what === w, lips = d => () => add(mouth(F), on(chest(F).R, d)), take = (p, dur, dir = [0, 0, -1], up) => both(F, { what: w, p, dir, up, e: o.e }, dur); M.see = had ? null : P;
      return (had ? [] : [[0, () => take(P, 0.55)], [0.62, () => say(M, 'take')]]).concat([[0.66, () => { M.see = null; M.eat = 0.85; take(lips([0, -0.030, 0.050]), 0.80, [0, 0.35, -0.94], [0, 0.94, 0.35]); }], [1.05, () => { M.open = 0.62; }], [1.48, () => { M.open = 0.12; say(M, 'mouth'); }], [1.62, () => { M.open = 0; M.chew = 4 + 2.5 * q; M.eat = 0; take(a.stand ? by(F, [0, 1.10, 0.30]) : [P[0], top + 0.115, P[2] - 0.075], 0.70); }], [2.30, null]]);
    },
    // calling the waiter
    raise(F, M, o) { const m = o.m || 1; return [[0, () => ask(F, m, { p: [m * 0.20, 0.86, 0.17], at: 'wrist', dir: [-m * 0.10, 0.98, 0.12], pal: [-m * 0.15, 0, 0.99], f: [0.02, 0, 0.3] }, 0.55)], [o.long || 1.7, () => ask(F, m, resting(F, m, M.way ? M.way[m > 0 ? 1 : 2] : 'near'), 0.7)], [(o.long || 1.7) + 0.7, null]]; },
    // glasses together over the middle of the table
    toast(F, M, o) { const m = o.m || 1, w = M.has[m] || o.with || 'glass', a = M.at, mid = a.mid || [0, a.edge + 0.35], y = (a.top || 0.74) - a.high + 0.30; return [[0, () => { M.eat = 0.3; ask(F, m, { what: w, p: o.at || [mid[0] * 0.6 + m * 0.03, y, Math.min(mid[1] - 0.05, 0.62)], dir: [-m * 0.35, 0, -0.94], give: [0.1, 0.1] }, 0.7); }], [0.75, () => say(M, 'mouth')], [1.05, () => { M.eat = 0; ask(F, m, resting(F, m, 'near'), 0.7); }], [1.8, null]]; },
    // a napkin to the mouth, or a cloth over the table
    wipe(F, M, o) { const m = o.m || 1, t0 = M.t; return [[0, () => ask(F, m, { p: () => add(mouth(F), on(chest(F).R, [m * 0.012 + 0.016 * Math.sin((M.t - t0) * 9), -0.004, 0.012])), at: 'finger', dir: [-m * 0.62, 0.58, -0.52], pal: [-m * 0.35, 0.25, -0.90], give: [0.8, 0.5], f: [0.42, 0, 0.2] }, 0.6)], [1.35, () => ask(F, m, resting(F, m, M.way ? M.way[m > 0 ? 1 : 2] : 'near'), 0.7)], [2.05, null]]; },
    // knife and fork: the fork holds, the knife goes to and fro
    cut(F, M, o) {
      const a = M.at, top = a.y === undefined ? 0.29 : a.top - a.high, P = o.at || [a.plate[0], top + 0.02, a.plate[1]], had = M.has[1], hadL = M.has[-1]; M.see = P; M.has[1] = 'knife'; M.has[-1] = 'prongs'; let t0 = 0;
      return [[0, () => { M.eat = 0.55; ask(F, -1, { what: 'prongs', p: [P[0] - 0.012, P[1], P[2]], dir: [0.42, -0.62, 0.66], give: [0.5, 0.3] }, 0.5); ask(F, 1, { what: 'knife', p: () => { const s = t0 ? Math.sin((M.t - t0) * 13) * 0.020 : 0; return [P[0] + 0.022 - s * 0.35, P[1] + 0.004, P[2] + 0.018 + s]; }, dir: [-0.40, -0.40, 0.82], give: [0.4, 0.3] }, 0.5); }], [0.55, () => { t0 = M.t; }], [1.65, () => { say(M, 'take'); M.has[1] = had; M.has[-1] = hadL; M.eat = 0; for (const m of [1, -1]) ask(F, m, resting(F, m, 'near'), 0.6); }], [2.25, null]];
    },
    point(F, M, o) { const m = o.m || 1, p = o.at || [0.3 * m, 0.4, 1.2]; return [[0, () => { const s = [m * 0.17, 0.52, 0.03], d = unit(sub(p, s)); ask(F, m, { p: add(s, d, 0.46), at: 'finger', dir: d, pal: [-m * 0.45, -0.88, 0], f: [0.85, 0.97, 0.4] }, 0.55); }], [1.35, () => ask(F, m, resting(F, m, M.way ? M.way[m > 0 ? 1 : 2] : 'near'), 0.6)], [1.95, null]]; },
    // standing: something put down on a table or picked up from it; a cloth over it. at: in their own space, the floor at 0
    set(F, M, o) { const m = o.m || 1, w = o.what || 'plate', p = o.at, up = d => add(p, [0, d, 0]), way = w === 'plate' ? [-m * 0.40, 0, 0.92] : w === 'tray' ? [m * 0.10, 0, 0.99] : w === 'sheet' ? [0, 0.6, -0.8] : [-m * 0.85, 0, -0.53], top = w === 'sheet' ? [0, 0.8, 0.6] : [0, 1, 0], go = (q, dur, e) => ask(F, m, Object.assign({ what: w, p: q, tip: [0, 0, 0], dir: way, up: top, axis: [0, 1, 0], give: [0.8, 0.12] }, e), dur); return [[0, () => { M.bow = bowTo(F, m, p); go(up(0.09), 0.62); }], [0.50, () => go(up(0.004), 0.34)], [0.84, () => { M.has[m] = null; if (M.what) M.what[m] = null; say(M, 'put'); }], [0.86, () => go(add(p, [m * 0.05, 0.05, -0.10]), 0.30, { f: [0.05, 0, 0.6] })], [1.02, () => { M.bow = 0; M.off[m] = true; }], [1.45, null]]; },
    pick(F, M, o) { const m = o.m || 1, w = o.what || 'plate', p = o.at, way = w === 'plate' ? [-m * 0.40, 0, 0.92] : [-m * 0.85, 0, -0.53], go = (q, dur, e) => ask(F, m, Object.assign({ what: w, p: q, tip: [0, 0, 0], dir: way, up: [0, 1, 0], axis: [0, 1, 0], give: [0.8, 0.12] }, e), dur); return [[0, () => { M.bow = bowTo(F, m, p); go(add(p, [m * 0.05, 0.02, -0.08]), 0.60, { f: [0.0, 0, 0.6] }); }], [0.52, () => go(add(p, [0, 0.003, 0]), 0.28)], [0.82, () => { M.has[m] = w; say(M, 'take'); }], [0.90, () => { go(add(p, [0, 0.12, -0.05]), 0.35); M.bow = 0; }], [1.25, null]]; },
    rub(F, M, o) { const p = o.at, t0 = M.t; return [[0, () => { M.bow = bowTo(F, 1, p); ask(F, 1, { what: 'rag', p: () => { const t = M.t - t0; return [p[0] + 0.16 * Math.sin(t * 3.4), p[1] + 0.006, p[2] - 0.05 + 0.10 * Math.cos(t * 3.4) + 0.05 * Math.sin(t * 0.9)]; }, dir: [-0.2, 0, 0.98], up: [0, 1, 0], give: [0.6, 0.2] }, 0.6); }], [3.6, () => { M.bow = 0; M.off[1] = true; say(M, 'done'); }], [4.0, null]]; },
    nod(F, M) { return [[0, () => { M.nods = 1; }], [0.9, null]]; }
  };
  const card = a => ({ what: 'card', p: [0, (a.y === undefined ? 0.42 : a.top - a.high + 0.165), (a.edge || 0.28) + 0.035], dir: [0, 0.60, -0.80], up: [0, 0.80, 0.60] });      // a menu, as one reads it
  // how far somebody who stands has to bow, for a hand to get to p
  function bowTo(F, m, p) { const k = 1 / k1(F), q = p.map(x => x * k); let b = 0; for (; b < 0.85; b += 0.05) { const c = Math.cos(b), s = Math.sin(b), y = 0.95 + 0.445 * c, z = 0.445 * s - 0.02; if (Math.hypot(q[0] - m * 0.176, q[1] + 0.03 - y, q[2] - 0.12 - z) < 0.47) break; } return b; }
  function act(F, name, o = {}) { const M = state(F); if (name === 'bite' && o.with === 'hand') name = 'munch'; if (!DO[name] || !M.at) return F; if (M.act && M.act.name === name && (name === 'bite' || name === 'munch')) { M.act.again = o; return F; } M.act = { name, o, t: 0, i: 0, steps: null }; F.doing = name; M.act.steps = DO[name](F, M, o); return F; }
  function run(F, dt) { const M = state(F), A = M.act; if (!A) return; A.t += dt; while (M.act === A && A.i < A.steps.length && A.steps[A.i][0] <= A.t) { const f = A.steps[A.i++][1]; if (f) f(); else { const o = A.again; say(M, 'done'); M.act = null; F.doing = null; M.see = null; if (o) act(F, A.name, o); } } }

  // hands that talk: up from the table, a few beats, and down again
  const TALK = [
    (m, a, y) => ({ p: [m * 0.17, y + 0.15, a.z1 + 0.09], at: 'palm', dir: [-m * 0.28, 0.24, 0.93], pal: [-m * 0.72, 0.66, 0.1], f: [0.04, 0, 0.2] }), (m, a, y) => ({ p: [m * 0.10, y + 0.13, a.z1 + 0.13], at: 'palm', dir: [-m * 0.35, 0.10, 0.93], pal: [-m * 0.97, 0.05, -0.2], f: [0.10, 0, 0.3] }),
    (m, a, y) => ({ p: [m * 0.09, y + 0.19, a.z1 + 0.10], at: 'pinch', dir: [-m * 0.48, 0.42, 0.77], pal: [-m * 0.60, -0.55, -0.40], f: [0.48, 0.10, -0.1] }), (m, a, y) => ({ p: [m * 0.035, 0.42, 0.155], at: 'palm', dir: [-m * 0.95, 0.20, 0.05], pal: [-m * 0.1, 0, -0.99], f: [0.12, 0, 0.4] }),
    (m, a, y) => ({ p: [m * 0.24, y + 0.17, a.z1 + 0.06], at: 'palm', dir: [m * 0.10, 0.45, 0.88], pal: [-m * 0.25, 0.85, -0.3], f: [-0.08, 0, 0.1] })
  ];
  function gesture(F, dt, t, k) {
    const M = state(F), a = M.at, g = M.gest || (M.gest = { wait: 0.6, n: 0, on: false }); if (M.act || M.both) { g.on = false; return; } g.wait -= dt; if (g.wait > 0) return; const r = i => hash(M.seed + i, 131 + g.n), up = a.stand ? 0.79 : 0, y = a.y === undefined ? 0.27 + up : a.top - a.high, A = { z1: a.stand ? 0.22 : a.edge === undefined ? 0.22 : a.edge }; g.n++;
    if (g.on && (r(1) < 0.55 || k < 0.2)) { g.on = false; g.wait = (1.2 + 3.5 * r(2)) / Math.max(0.3, k); for (const m of g.with) if (a.stand) M.off[m] = true; else ask(F, m, resting(F, m, M.way[m > 0 ? 1 : 2]), 0.6 + 0.3 * r(3)); return; } if (k < 0.2) { g.wait = 0.5; return; }
    const free = [1, -1].filter(m => !M.has[m] && !(M.stay && M.stay[m])); if (!free.length) { g.wait = 1; return; } const kind = Math.floor(r(4) * TALK.length), t0 = t, sp = 6 + 4 * r(5), amp = 0.012 + 0.018 * r(6); g.with = free.length > 1 && r(7) < 0.38 && kind !== 3 ? free : [free[Math.floor(r(8) * free.length)]]; for (const m of g.with) { const w = TALK[kind](m, A, y), p = w.p; if (kind === 3) p[1] += up; ask(F, m, Object.assign(w, { p: () => { const u = M.t - t0, b = amp * Math.sin(u * sp) * Math.exp(-u * 0.9); return [p[0] + m * b * 0.4, p[1] + b, p[2] + b * 0.5]; }, give: [0.6, 0.4] }), 0.42 + 0.15 * r(9)); } g.on = true; g.wait = 0.7 + 1.1 * r(10);
  }

  // ----------------------------------------------------------------------------- a hand sent to a point, and kept there. what: 'finger' (its tip on it), 'flat', 'edge', 'pen', 'grip'
  const REACH = { finger: m => ({ at: 'finger', dir: [-m * 0.22, -0.42, 0.88], pal: [-m * 0.35, -0.90, 0], f: [0.80, 0.96, 0.45] }), flat: m => ({ at: 'palm', dir: [-m * 0.25, -0.04, 0.97], pal: [0, -1, 0], f: [-0.05, 0, 0.5] }), edge: m => ({ at: 'pinch', dir: [-m * 0.45, 0.45, 0.77], pal: [-m * 0.80, -0.30, 0], f: [0.32, 0.1, 0.5] }), pen: m => ({ what: 'pen', dir: [-m * 0.36, -0.78, 0.40], give: [0.6, 0.3] }), knife: m => ({ what: 'knife', dir: [-m * 0.42, -0.34, 0.84], give: [0.5, 0.3] }), spoon: m => ({ what: 'spoon', dir: [-m * 0.30, -0.86, 0.40], give: [0.6, 0.3] }), rag: m => ({ what: 'rag', dir: [-m * 0.2, 0, 0.98], give: [0.6, 0.2] }), glass: m => ({ what: 'glass', tip: [0, 0, 0], dir: [-m * 0.85, 0, -0.53], axis: [0, 1, 0], give: [0.7, 0.12] }), ear: m => ({ what: 'ear', tip: [0, 0, 0], dir: [-m * 0.40, 0, -0.92], axis: [0, 1, 0], give: [0.7, 0.12] }), stem: m => ({ what: 'stem', tip: [0, 0, 0], dir: [-m * 0.85, 0, -0.53], axis: [0, 1, 0], give: [0.7, 0.12] }), cup: m => ({ what: 'cup', tip: [0, 0, 0], dir: [-m * 0.85, 0, -0.53], axis: [0, 1, 0], give: [0.7, 0.12] }), grip: m => ({ at: 'grab', dir: [-m * 0.15, -0.45, 0.88], pal: [-m * 0.1, -0.88, -0.45], f: [0.42, 0, 0.35] }) };
  function reach(F, m, p, o = {}) {
    const M = state(F); if (!M.at) { M.at = STAND; M.mine = { 1: 0, '-1': 0 }; M.what = {}; M.off = {}; } const S = M.stay || (M.stay = {}); if (!p) { if (S[m]) { S[m] = null; if (M.at && M.at.stand) M.off[m] = true; else ask(F, m, resting(F, m, M.way ? M.way[m > 0 ? 1 : 2] : 'near'), 0.6); } return F; } const w = o.what || 'flat', was = S[m]; if (was && was.what === w && Math.hypot(p[0] - was.at[0], p[1] - was.at[1], p[2] - was.at[2]) < 0.16) { was.p = p; return F; }
    const s = S[m] = { what: w, p, at: p.slice() }, g = (REACH[w] || REACH.flat)(m); for (const k of ['dir', 'pal', 'up', 'f']) if (o[k]) g[k] = o[k]; ask(F, m, Object.assign(g, { p: () => s.p }), was ? 0.28 : o.dur || 0.55); return F;
  }

  // ----------------------------------------------------------------------------- one step on, seated. o: mood; look: what they look at ([x, y, z] in seat space); talk: how much they talk just now (0 to 1), laugh
  function sit(F, dt, t, a, o = {}) {
    const M = state(F), v = F.v; M.t = t; M.at = a; dt = clamp(dt, 0, 0.1); run(F, dt); const P = mind(F, dt, t, o.mood || 'easy'), eat = glide(M, 'eat', M.eat || 0, dt, 7), laugh = glide(M, 'laugh', o.mood === 'laugh' ? 1 : 0, dt, 5); P.lean = lerp(P.lean, Math.max(P.lean, 0.40), eat) + laugh * (0.07 * Math.sin(t * 2.3 + M.seed) - 0.03); if (o.turn) P.turn = o.turn;
    base(F, dt, t, a, P); const see = M.see || o.look || null; if (M.nods) { M.nods -= dt / 0.8; if (M.nods <= 0) M.nods = 0; } const nod = 0.14 * (M.nods ? Math.sin((1 - M.nods) * TAU * 1.5) * Math.min(1, M.nods * 3) : 0); gaze(F, dt, see, { tilt: P.tilt, nod: glide(M, 'nod', M.nod || 0, dt, 8) + (o.mood === 'laugh' ? -0.22 : 0) }); v[15] += nod;
    // the face: what the mouth has to do for a bite, then chewing with it closed; talking; laughing
    const smile = F.c && F.c.smile || 0, open = glide(M, 'open', M.open || 0, dt, 16); v[23] = clamp(0.55 * smile + 0.35 * (o.smile || 0), -0.3, 1) * (1 - eat); v[17] = open; if (M.chew > 0) { M.chew -= dt; const c = Math.sin(t * 8.6 + M.seed); v[17] = Math.max(v[17], 0.030 * (0.5 + 0.5 * c)); v[23] = 0.10 * Math.sin(t * 4.3 + M.seed) + 0.1; } else if (o.talk) speak(F, t + M.seed, o.talk * (1 - eat));
    if (laugh > 0.02) { const h = Math.max(0, Math.sin(t * 21 + M.seed)) * laugh; v[17] = Math.max(v[17], laugh * (0.16 + 0.12 * h)); v[23] = lerp(v[23], 1, laugh); v[22] = Math.max(v[22], 0.34 * laugh); v[39] += 0.30 * h; v[12] -= 0.012 * h; v[44] = Math.max(v[44], 0.4 * laugh); }
    if (o.talk > 0.2 || M.gest && M.gest.on) gesture(F, dt, t, o.talk || 0); hands(F, dt); F.lift = 0; F.go = undefined; return F;
  }
  function hold(F, m, what, size) { const M = state(F), b = what && BOTH[what]; if (b || M.both) { M.has[1] = M.has[-1] = b ? what : null; if (!b) M.both = null; else { both(F, what === 'burger' ? { what, p: [M.at.plate[0], M.at.top - M.at.high + 0.10, M.at.plate[1] - 0.06], dir: [0, 0, -1] } : Object.assign(card(M.at), size)); return F; } } M.has[m] = what || null; if (size) (M.size || (M.size = {}))[m] = size; if (M.at && !M.act) ask(F, m, resting(F, m, M.way ? M.way[m > 0 ? 1 : 2] : 'near'), 0.5); return F; }

  // ----------------------------------------------------------------------------- getting down onto a seat and up again. u: 0 standing on the free floor beside it (seat.at), 1 seated
  // The way: to the middle of where the chair stands, while it is out from the table; round toward the table; down; and in with the chair. On a bench or in a booth: down onto its end from the aisle, and along it, a bit at a time. -> [x, y, z, h (degrees), how far the chair is out, how far down they are]
  function way(s, u) {
    const h = s.h || 0, a = s.at || [s.x, s.y], c = Math.cos(h * D2R), n = Math.sin(h * D2R), slide = s.sort === 'booth' || s.sort === 'bench' || s.sort === 'sofa', fix = slide || s.sort === 'stool', out = fix ? 0 : 0.27, d0 = Math.atan2(s.x - a[0], s.y - a[1]) / D2R, far = Math.hypot(s.x - a[0], s.y - a[1]);
    const go = soft(u / 0.42), round = soft((u - 0.20) / 0.30), down = soft((u - 0.46) / 0.34), inn = soft((u - 0.80) / 0.20), turn = (((h - d0) % 360) + 540) % 360 - 180, z = down; if (far < 0.05) return [s.x, s.y, s.z * z, h, 0, down];
    if (slide) {      // (side: how far the aisle is from the seat, along the bench; end: where on the bench they come down)
      const side = (a[0] - s.x) * c - (a[1] - s.y) * n, end = Math.sign(side) * Math.max(0, Math.abs(side) - 0.44), dn = soft((u - 0.14) / 0.34), k = clamp((u - 0.46) / 0.54, 0, 1), hops = Math.max(1, Math.round(Math.abs(end) / 0.28)), q = Math.min(hops - 1, Math.floor(k * hops)), l = end * (1 - (q + soft(k * hops - q)) / hops), ex = s.x + c * l, ey = s.y - n * l; return [lerp(a[0], ex, dn), lerp(a[1], ey, dn), s.z * dn, d0 + turn * soft(u / 0.16) + 0, 0, dn];
    }
    const o = out * (soft(u / 0.16) - inn), b = -out * down * (1 - inn) + (fix ? 0 : 0.075 * go * (1 - down)); return [lerp(a[0], s.x, go) + n * b, lerp(a[1], s.y, go) + c * b, s.z * z, d0 + turn * round, o, down];
  }
  // the figure on that way: it walks while it stands, then goes down (a: from seat())
  // how long that takes
  const long = s => { const a = s.at || [s.x, s.y], h = (s.h || 0) * D2R, side = Math.abs((a[0] - s.x) * Math.cos(h) - (a[1] - s.y) * Math.sin(h)); return /booth|bench|sofa/.test(s.sort || '') ? 2.2 + 1.3 * Math.max(0, side - 0.44) : 2.7; };
  function settle(F, u, s, a, dt, t, o = {}) {
    const M = state(F); M.t = t; M.at = a; const W = way(s, u), was = M.was || W, back = u < (M.u === undefined ? u : M.u), d = W[5]; M.was = W; M.u = u; if (d <= 0) { const h = W[3] * D2R, dx = W[0] - was[0], dy = W[1] - was[1], v = dt > 0 ? (dx * Math.sin(h) + dy * Math.cos(h)) / dt : 0; let q = (W[3] - was[3]) % 360; if (q > 180) q -= 360; if (q < -180) q += 360; F.hip = F.hip || new THREE.Matrix4(); MV.step(F, dt, t, { on: Math.abs(v) > 0.06, v: Math.abs(v), back: v < 0, turn: dt > 0 ? q * D2R / dt : 0, alone: false }); M.mine[1] = M.mine[-1] = Math.max(0, M.mine[1] - dt * 3); hands(F, dt); M.stood = F.v.slice(); return W; }
    // down: the feet stay, the seat goes back and down, the chest comes over the knees
    const v = F.v, k = 1 / k1(F), st = M.stood || new Float32Array(48), bow = Math.sin(Math.PI * clamp(d * 0.92, 0, 1)), P = mind(F, dt, t, o.mood || 'easy'), y = lerp(HY, a.high * k + SIT, d) - a.high * k * d, z = -0.10 * bow * (1 - d) - 0.055 * d * SM(0.02, 0.2, -P.lean), tip = lerp(0, 0.05, d) - 0.30 * bow; for (let i = 0; i < 48; i++) if (i !== 16) v[i] = 0;
    MV.hips(F, 0, y - HY - (F.made && F.made.kit ? F.made.kit.sole * d : 0), z, 0, 0, tip); const inv = new THREE.Matrix4().copy(F.hip).invert(), fl = -a.high * k * d, zf = lerp(0.03, 0.36, soft(d * 1.05)); M.feet = M.feet || {}; for (const m of [1, -1]) { const lift = 0.03 * Math.sin(Math.PI * clamp((d - 0.15) * 1.3 - (m > 0 ? 0 : 0.25), 0, 1)), p = new THREE.Vector3(m * lerp(0.095, 0.115, d), fl + 0.085 + lift, zf + 0.03 * m * d).applyMatrix4(inv); MV.leg(v, m, [p.x, p.y, p.z], -tip, 0.12, 0, 1 - d); M.s['f' + m + 2] = [zf + 0.03 * m * d, 0]; M.s['f' + m + 0] = [m * 0.115, 0]; }
    v[12] = 0.42 * bow + 0.03; v[13] = 0; v[15] = 0.10 * bow; M.s.lean = [lerp(0.25 * bow, P.lean, d), 0]; M.s.yaw = [0, 0]; M.s.down = [0.1 * bow, 0]; gaze(F, dt, o.look || null, {});
    for (const m of [1, -1]) if (!M.hand[m] || !M.hand[m].L.length) { M.hand[m] = { L: [], now: null }; ask(F, m, REST.lap(m, a, 0), 0.01); M.low = true; } if (M.low && !back && u > 0.90) { M.low = false; for (const m of [1, -1]) ask(F, m, resting(F, m, M.way[m > 0 ? 1 : 2]), 0.7); } if (back && !M.low) { M.low = true; for (const m of [1, -1]) ask(F, m, REST.lap(m, a, 0), 0.5); } const q = soft((d - 0.35) / 0.6); M.mine[1] = M.mine[-1] = q; if (q < 1) { const i4 = [3, 8, 9, 28, 24, 26, 45, 18, 40, 42]; for (const i of [0, 1]) i4.forEach((j, n) => { const e = j + (n < 3 ? i * (n ? 2 : 4) : i); v[e] = st[e]; }); v[3] += 0.55 * bow; v[7] += 0.55 * bow; v[9] += 0.5 * bow; v[11] += 0.5 * bow; } hands(F, dt); if (d >= 1) M.mine[1] = M.mine[-1] = 1; F.lift = 0; return W;
  }

  // ----------------------------------------------------------------------------- standing and walking with things in the hands: after AVATAR.MOVE.step, on top of it. Places are seen from the chest, so that they go along with the walk; what is carried stays level
  const by = (F, p) => () => { const B = chest(F); return add(on(B.R, p), B.t).map(x => x * k1(F)); };
  const TOTE = {      // (what stands in a hand may be turned about its own axis as the wrist likes it)
    plate: (F, m) => ({ what: 'plate', p: by(F, [m * 0.170, 1.090, 0.430]), dir: [-m * 0.34, 0, 0.94], up: [0, 1, 0], give: [0.5, 0.05], axis: [0, 1, 0] }), tray: (F, m) => ({ what: 'tray', p: by(F, [m * 0.285, 1.40, 0.13]), dir: [m * 0.80, 0, -0.60], up: [0, 1, 0], axis: [0, 1, 0], give: [0.9, 0.05], phi: 0.3 }),
    glass: (F, m) => ({ what: 'glass', p: by(F, [m * 0.150, 1.080, 0.345]), tip: [0, 0, 0], dir: [-m * 0.93, 0, -0.36], axis: [0, 1, 0], give: [0.5, 0.08] }), cup: (F, m) => ({ what: 'cup', p: by(F, [m * 0.150, 1.090, 0.340]), tip: [0, 0, 0], dir: [-m * 0.93, 0, -0.36], axis: [0, 1, 0], give: [0.5, 0.08] }),
    phone: (F, m) => ({ what: 'phone', p: by(F, [m * 0.05, 1.22, 0.30]), dir: [-m * 0.05, 0.66, -0.75], up: [0, 0.75, 0.66], give: [0.2, 0.2] }), bag: (F, m) => ({ what: 'bag', p: by(F, [m * 0.225, 0.745, 0.03]), dir: [-m, 0, 0], up: [0, 1, 0], give: [0.4, 0.2], phi: 0.1 }),
    card: (F, m) => ({ what: 'sheet', p: by(F, [m * 0.115, 1.20, 0.250]), dir: [-m * 0.30, 0.22, -0.93], up: [-m * 0.30, 0.90, 0.31], give: [0.6, 0.35] }), cloth: (F, m) => ({ what: 'bag', p: by(F, [m * 0.215, 0.80, 0.06]), dir: [-m, 0, 0], up: [0, 1, 0], give: [0.5, 0.3] })
  };
  Object.assign(TOTE, { pad: (F, m) => ({ what: 'pad', p: by(F, [m * 0.055, 1.17, 0.285]), dir: [-m * 0.10, 0.80, -0.59], up: [m * 0.05, 0.59, 0.80], give: [0.3, 0.2] }), pen: (F, m) => { const M = state(F); return { what: 'pen', p: () => { const q = chest(F), t = M.t, l = t * 0.55 % 1, w = Math.sin(t * 17) * 0.004; return add(on(q.R, [-m * 0.055 - m * 0.022 + m * 0.045 * l, 1.185 - 0.02 * Math.floor(t * 0.55 % 3) + w, 0.292]), q.t).map(x => x * k1(F)); }, dir: [-m * 0.42, -0.62, 0.66], give: [0.5, 0.3] }; }, sheet: TOTE.card });
  TOTE.ear = (F, m) => Object.assign(TOTE.cup(F, m), { what: 'ear', dir: [-m * 0.40, 0, -0.92] }); TOTE.stem = (F, m) => Object.assign(TOTE.glass(F, m), { what: 'stem', p: by(F, [m * 0.150, 1.020, 0.335]) }); for (const k of ['fork', 'spoon', 'sticks', 'knife']) TOTE[k] = (F, m) => ({ what: k, p: by(F, [m * 0.06, 1.16, 0.36]), dir: [-m * 0.62, 0.10, 0.78], give: [0.6, 0.4] });
  TOTE.cone = TOTE.glass; const STAND = { stand: true, high: 0, tall: 1 };
  function tote(F, dt, t, o, talk = 0) {
    const M = state(F); M.t = t; if (!M.at || !M.at.stand) { M.at = STAND; M.hand = { 1: null, '-1': null }; M.mine = { 1: 0, '-1': 0 }; M.what = {}; M.off = {}; M.stay = {}; } dt = clamp(dt, 0, 0.1); run(F, dt); const W = M.what || (M.what = {}); if (o && !M.act) { const two = o.both || null; if (W.both !== two) { W.both = two; if (two) both(F, { what: two, p: by(F, two === 'tray' ? [0, 1.06, 0.36] : [0, 1.10, 0.30]), dir: two === 'card' ? [0, 0.5, -0.86] : [0, 0, -1], up: two === 'card' ? [0, 0.86, 0.5] : [0, 1, 0], e: o.e }, 0.5); else { M.both = null; W[1] = W[-1] = undefined; } } if (!two) for (const m of [1, -1]) { const w = (m > 0 ? o.right : o.left) || null; if (M.stay && M.stay[m]) { W[m] = undefined; continue; } if (W[m] === w) continue; W[m] = w; if (w && TOTE[w]) { M.has[m] = w; ask(F, m, TOTE[w](F, m), 0.5); } else { M.has[m] = null; M.off[m] = true; } } }
    for (const m of [1, -1]) { const H = M.hand[m], on = H && H.L.length && !M.off[m]; M.mine[m] = clamp(M.mine[m] + (on ? dt : -dt) / 0.45, 0, 1); } const bow = glide(M, 'bow', M.bow || 0, dt, 6); if (Math.abs(bow) > 0.002) { F.v[12] += bow; F.v[15] -= 0.3 * bow; } const eat = glide(M, 'eat', M.eat || 0, dt, 7), nod = glide(M, 'nod', M.nod || 0, dt, 8); F.v[12] += 0.10 * eat; F.v[15] += 0.05 * eat + nod; if (M.act && /bite|sip|munch/.test(M.act.name)) F.v[14] *= 1 - eat; const open = glide(M, 'open', M.open || 0, dt, 16); F.v[17] = Math.max(F.v[17], open); if (M.chew > 0) { M.chew -= dt; F.v[17] = Math.max(F.v[17], 0.030 * (0.5 + 0.5 * Math.sin(t * 8.6 + M.seed))); } if (talk > 0.2 || M.gest && M.gest.on) gesture(F, dt, t, talk); hands(F, dt); return F;
  }

  return { seat, finish, sit, act, hold, vessel, reach, settle, way, long, tote, resting, both, held, card, base, gaze, speak, ask, hands, wish, solve, grip, palm, chest, head, mouth, eyes, glide, state, GRIP, REST, LEGS, LIM, SPOT, LIPS };
})();
