# draped.py [name ...]: a jacket that hangs over the back of a chair, worked out as cloth: two fronts, a back and two sleeves are laid round the back of the chair, sewn together with threads that pull, and let go. Lapels, collar, pockets and buttons are put on afterwards and follow the cloth
from plib import *
KEEP = LIB / 'src' / 'cloth'
def lib(n):
    with bpy.data.libraries.load(str(LIB / 'props' / n / 'prop.blend')) as (s, d): d.objects = [q for q in s.objects if q == 'prop']
    return d.objects[0]
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))

def fall(p, chair, seat, W=0.262, front=0.50, rear=0.60, sleeve=0.60, frames=110):
    sc = p.sc; c = lib(chair); c.data = c.data.copy(); c.data.materials.clear(); sc.collection.objects.link(c); me = c.data; me.calc_loop_triangles(); V = np.array([v.co[:] for v in me.vertices]); T = np.array([t.vertices[:] for t in me.loop_triangles]); top = V[:, 2].max(); g = np.random.default_rng(5)
    ar = np.linalg.norm(np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]), axis=1); k = g.choice(len(T), 60000, p=ar / ar.sum()); a, b = g.random((2, 60000)); w = a + b > 1; a[w], b[w] = 1 - a[w], 1 - b[w]; S = V[T[k, 0]] + (V[T[k, 1]] - V[T[k, 0]]) * a[:, None] + (V[T[k, 2]] - V[T[k, 0]]) * b[:, None]; yb = V[V[:, 2] > top - 0.05][:, 1].mean(); S = S[(S[:, 2] > seat + 0.03) & (S[:, 1] > yb - 0.16)]
    def side(x, z, sg):      # how far the back of the chair comes out there, to the front (-1) or to the rear (1)
        q = S[(abs(S[:, 0] - x) < 0.055) & (abs(S[:, 2] - z) < 0.055)]; return (q[:, 1] * sg).max() * sg if len(q) else None
    gx, gz = np.linspace(-0.27, 0.27, 19), np.linspace(seat, top, 17); D = {}
    for sg in (-1, 1):
        A = np.array([[(lambda v: np.nan if v is None else v)(side(x, z, sg)) for x in gx] for z in gz])
        for _ in range(60):      # places without wood take what is round them
            if not np.isnan(A).any(): break
            P_ = np.pad(A, 1, constant_values=np.nan); N = np.stack([P_[1:-1, :-2], P_[1:-1, 2:], P_[:-2, 1:-1], P_[2:, 1:-1]]); import warnings; warnings.simplefilter('ignore'); m = np.nanmean(N, 0); A = np.where(np.isnan(A), m, A)
        D[sg] = A
    def at(sg, x, z): i = np.clip((x + 0.27) / 0.54 * 18, 0, 17.999); j = np.clip((z - seat) / (top - seat) * 16, 0, 15.999); a, b = int(i), int(j); u, v = i - a, j - b; A = D[sg]; return (A[b, a] * (1 - u) + A[b, a + 1] * u) * (1 - v) + (A[b + 1, a] * (1 - u) + A[b + 1, a + 1] * u) * v
    zs = lambda x: top + 0.026 - 0.031 * float(ss(0.09, W + 0.02, abs(x))); P, F, pin = [], [], set(); NB, NF, R, X = 33, 12, 30, 6; dz = front / R      # rows go down from the shoulder; the back has a few more of them
    edge = lambda q: float(np.interp(q, [0, 0.10, 0.30, 0.42, 0.47, 0.50], [0.0819, 0.066, 0.030, 0.044, 0.060, 0.100])); full = lambda x, q, f: 0.010 * q / front * math.sin(x * 38 + f) + 0.006 * q / front * math.sin(x * 71 + 2 * f)
    def spot(sg, x, q):      # a place on the front (-1) or the back (1), q below the shoulder
        z = zs(x) - q; m = (at(-1, x, z) + at(1, x, z)) / 2; e = math.sqrt(max(0, 1 - (abs(x) / (W + 0.002)) ** 7)) * math.sqrt(max(0, 1 - max(0, 1 - q / 0.045) ** 2.2)); return (x, m + (at(sg, x, z) + sg * (0.014 + 0.05 * (q / front) ** 1.5) - m) * e + sg * full(x, q, 1.0 if sg > 0 else 2.6) * e, z)
    def new(v): P.append(v); return len(P) - 1
    B = np.array([[new(spot(1, x, j * dz)) for x in np.linspace(-W, W, NB)] for j in range(R + X + 1)]); L, Q = np.zeros((R + 1, NF), int), np.zeros((R + 1, NF), int)
    for j in range(R + 1):
        q = j * dz
        for i, x in enumerate(np.linspace(-W, -edge(q), NF)): L[j, i] = B[j, 0] if i == 0 else B[0, i] if j == 0 else new(spot(-1, x, q))
        for i, x in enumerate(np.linspace(edge(q), W, NF)): Q[j, i] = B[j, NB - 1] if i == NF - 1 else B[0, NB - NF + i] if j == 0 else new(spot(-1, x, q))
    for I, sg in ((B, 1), (L, -1), (Q, -1)):
        for j in range(len(I) - 1):
            for i in range(I.shape[1] - 1): q = (I[j, i], I[j + 1, i], I[j + 1, i + 1], I[j, i + 1]); F.append(tuple(int(v) for v in (q if sg < 0 else q[::-1])))
    pin |= {int(v) for I in (B, L, Q) for v in I[:4].ravel()} | {int(B[j, i]) for j in range(12) for i in (0, 1, NB - 2, NB - 1)} | {int(v) for j in range(12) for v in (L[j, 1], Q[j, -2])}
    SL = []
    for s in (-1, 1):      # a sleeve: rings between a line over its outer side and one down its inner side
        n, m = 18, 34; O_ = [(0, -0.034, -0.012), (0.05, 0.016, -0.016), (0.10, 0.047, -0.050), (0.17, 0.062, -0.105), (0.30, 0.068, -0.19), (0.65, 0.064, -0.42), (1, 0.050, -sleeve - 0.02)]; I_ = [(0, -0.034, -0.196), (0.05, -0.012, -0.208), (0.10, 0.000, -0.222), (0.17, 0.004, -0.238), (0.30, 0.004, -0.29), (0.65, -0.006, -0.46), (1, -0.016, -sleeve)]; y0 = (at(-1, s * 0.24, top - 0.12) + at(1, s * 0.24, top - 0.12)) / 2; I = []; r3 = lambda K_, t: np.array([np.interp(t, [k[0] for k in K_], [k[1] for k in K_]), np.interp(t, [k[0] for k in K_], [k[2] for k in K_])])
        for j in range(m + 1):
            t = (j / m) ** 1.25; o, i_ = r3(O_, t), r3(I_, t); c_, h = (o + i_) / 2, (o - i_) / 2; rb = float(np.interp(t, [0, 0.05, 0.13, 0.5, 1], [0.022, 0.044, 0.066, 0.060, 0.054])); yc = y0 - 0.004 - 0.060 * t ** 2; row = []
            for i in range(n): a = i * 2 * math.pi / n; w = c_ + h * math.cos(a); fold = 0.004 * math.sin(13 * t * math.pi + 2 * math.sin(a)) * float(ss(0.12, 0.3, t)); row.append(new((s * (W + w[0] + fold * math.cos(a)), yc + (rb + fold) * math.sin(a), top + 0.004 + w[1])))
            I.append(row)
            if j < 4: pin |= set(row)
        for j in range(m):
            for i in range(n): q = (I[j][i], I[j + 1][i], I[j + 1][(i + 1) % n], I[j][(i + 1) % n]); F.append(q if s < 0 else q[::-1])
        SL.append(np.array(I))
    P = np.array(P); me = bpy.data.meshes.new('cloth'); me.from_pydata([tuple(v) for v in P], [], F); me.update(); o = bpy.data.objects.new('cloth', me); sc.collection.objects.link(o); vg = o.vertex_groups.new(name='pin'); vg.add(sorted(pin), 1.0, 'REPLACE'); print('cloth: %d points, %d held, chair %.2f high, its back at %.2f' % (len(P), len(pin), top, yb))
    c.modifiers.new('c', 'COLLISION'); c.collision.thickness_outer = 0.004; c.collision.cloth_friction = 25; c.collision.damping = 0.5
    s = o.modifiers.new('s', 'CLOTH'); q = s.settings; q.quality = 9; q.mass = 0.35; q.tension_stiffness = q.compression_stiffness = 20; q.shear_stiffness = 9; q.bending_stiffness = 1.1; q.tension_damping = q.compression_damping = 9; q.shear_damping = 7; q.bending_damping = 0.8; q.air_damping = 2.0; q.vertex_group_mass = 'pin'; k = s.collision_settings; k.collision_quality = 4; k.distance_min = 0.004; k.use_self_collision = True; k.self_distance_min = 0.003; s.point_cache.frame_start, s.point_cache.frame_end = 1, frames
    for f in range(1, frames + 1): sc.frame_set(f)
    A = np.array([v.co[:] for v in o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data.vertices]); print('at rest: from %.2f to %.2f, moved %.3f at most' % (A[:, 2].min(), A[:, 2].max(), np.linalg.norm(A - P, axis=1).max()))
    bpy.data.objects.remove(o); bpy.data.objects.remove(c); return dict(rest=P, v=A, b=B, l=L, r=Q, sl=SL[0], sr=SL[1])

def jacket(n, chair, seat, surf, tint, lining, what, tris=3400, **k):
    p = P(n); f = KEEP / (n + '.npz')
    if not f.exists(): KEEP.mkdir(exist_ok=True); np.savez_compressed(f, **fall(p, chair, seat, **k))
    z = np.load(f); V, R0 = z['v'].astype(float), z['rest'].astype(float); m = p.two(p.mat(surf, tint=tint, slot='cloth')); li = p.two(p.paint(lining, 0.42)); bt = p.paint('#2a1d14', 0.35)
    z = {k: (z[k][::-1] if k in 'blr' else z[k]) for k in ('b', 'l', 'r', 'sl', 'sr')}      # (rows from the hem up)
    E_ = {}
    for f_ in ('b', 'l', 'r', 'sl', 'sr'):
        I = z[f_]; J = np.roll(I, -1, 1) if f_[0] == 's' else None
        for a, b in [(I[1:].ravel(), I[:-1].ravel()), ((I if J is not None else I[:, 1:]).ravel(), (J if J is not None else I[:, :-1]).ravel())]: [(E_.setdefault(int(x), set()).add(int(y)), E_.setdefault(int(y), set()).add(int(x))) for x, y in zip(a, b)]
    rim = {int(v) for f_ in 'blr' for v in (*z[f_][0], *z[f_][:, 0], *z[f_][:, -1])} - {int(v) for v in z['b'][:, 0]} - {int(v) for v in z['b'][:, -1]} | {int(v) for f_ in ('sl', 'sr') for v in z[f_][-1]}
    for _ in range(3): V = np.array([(V[i] * 0.5 + 0.5 * V[[j for j in E_[i] if i not in rim or j in rim] or [i]].mean(0)) if i in E_ else V[i] for i in range(len(V))])      # pressed: no crumbs of folds smaller than a hand
    def grid(I, mat, name, closed=False, flip=False, off=None, step=(1, 1)):
        I = I[::step[0]] if (len(I) - 1) % step[0] == 0 else I; r, c = I.shape; W_ = []; U = []; ids = I.ravel(); run = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(R0[I[r // 2]], axis=0), axis=1))]); ln = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(R0[I[:, c // 2]], axis=0), axis=1))]); X = V[ids] + (0 if off is None else off); Fc = []
        for j in range(r - 1):
            for i in range(c - (0 if closed else 1)): q = (j * c + i, j * c + (i + 1) % c, (j + 1) * c + (i + 1) % c, (j + 1) * c + i); Fc.append(q[::-1] if flip else q); U.append([(run[i] + (0 if (i + 1 < c) else 0), ln[j]), (run[i + 1] if i + 1 < c else run[i] + 0.02, ln[j]), (run[i + 1] if i + 1 < c else run[i] + 0.02, ln[j + 1]), (run[i], ln[j + 1])][::-1 if flip else 1])
        o = p.add(name, [tuple(x) for x in X], Fc, mat, smooth=True, uv=False); u = o.data.uv_layers.new(name='uv'); u.data.foreach_set('uv', [w for f_ in U for q in f_ for w in q]); return o
    body = [grid(z['b'], m, 'back', flip=True), grid(z['l'], m, 'left'), grid(z['r'], m, 'right'), grid(z['sl'], m, 'sleeve', closed=True), grid(z['sr'], m, 'sleeve', closed=True, flip=True)]
    def nor(I):      # which way the cloth looks at every crossing
        X = V[I]; a, b = np.gradient(X, axis=1), np.gradient(X, axis=0); N = np.cross(a, b); return N / np.maximum(1e-9, np.linalg.norm(N, axis=2, keepdims=True))
    N0 = None
    def on(I, N, s, t, h):      # a place on a front or the back: s across, t up, h above it
        r, c = I.shape; a, b = np.clip(s, 0, 1) * (c - 1), np.clip(t, 0, 1) * (r - 1); i, j = min(int(a), c - 2), min(int(b), r - 2); u, v = a - i, b - j; q = lambda A: (A[j, i] * (1 - u) + A[j, i + 1] * u) * (1 - v) + (A[j + 1, i] * (1 - u) + A[j + 1, i + 1] * u) * v; return q(V[I]) + q(N) * h
    def strip_(rows, mat, name, out):      # out: where it looks
        r, c = len(rows), len(rows[0]); X = np.array(rows, float); a = np.cross(X[1:, :-1] - X[:-1, :-1], X[:-1, 1:] - X[:-1, :-1]); f = 1 if (a * np.array(out)).sum() < 0 else -1; o = p.add(name, [tuple(x) for x in X.reshape(-1, 3)], [(j * c + i, j * c + i + 1, (j + 1) * c + i + 1, (j + 1) * c + i)[::f] for j in range(r - 1) for i in range(c - 1)], mat, smooth=True); return o
    for I, sg in ((z['l'], 1), (z['r'], 0)):      # sg: at which end of a row its front edge lies
        N = nor(I); N = N if (N[..., 1] * (abs(N[..., 1]) > 0.3)).mean() < 0 else -N; print('front', sg, 'looks to', N.mean((0, 1)).round(2)); e = lambda s: s if not sg else 1 - s
        strip_([[on(I, N, e(s * w), t, 0.004 + 0.008 * math.sin(math.pi * min(1, 0.12 + s * 0.8))) for s in np.linspace(0, 1, 5)] for t, w in ((0.44, 0.02), (0.50, 0.14), (0.58, 0.25), (0.66, 0.34), (0.73, 0.42), (0.775, 0.47), (0.80, 0.33), (0.86, 0.24), (0.93, 0.15))], m, 'lapel', (0, -1, 0))
        strip_([[on(I, N, e(s), t + dt, 0.008) for s in np.linspace(0.34, 0.80, 5)] for t, dt in ((0.20, 0), (0.235, 0), (0.285, 0))], m, 'flap', (0, -1, 0))
        if not sg:
            for t in (0.42, 0.29):
                c = on(I, N, 0.075, t, 0.004); d = Vector((on(I, N, 0.075, t, 1.0) - on(I, N, 0.075, t, 0)).tolist()); q = p.lathe('bt', [[0, 0], [0.0095, 0], [0.0105, 0.0015], [0.0100, 0.0032], [0.0075, 0.0026], [0, 0.0024]], bt, n=10); q.data.transform(d.to_track_quat('Z', 'Y').to_matrix().to_4x4()); p.move(q, x=c[0], y=c[1], z=c[2])
    B, l, r = z['b'], z['l'], z['r']; mid = [i for i in range(B.shape[1]) if abs(R0[B[-1, i], 0]) < 0.076]; path = [V[l[j, -1]] for j in range(int(0.80 * (len(l) - 1)), len(l) - 1, 2)] + [V[l[-1, -1]]] + [V[B[-1, i]] for i in mid[1:-1:2]] + [V[r[-1, 0]]] + [V[r[j, 0]] for j in range(len(r) - 2, int(0.80 * (len(r) - 1)) - 1, -2)]; path = np.array(path); cy = np.array([0, path[:, 1].mean() - 0.004, 0]); K_ = len(path); rows = [[], [], [], [], []]
    for i, q in enumerate(path):
        t = i / (K_ - 1); w = math.sin(math.pi * t) ** 0.6; d = q - cy; d[2] = 0; d[0] *= 0.7; d /= max(1e-6, np.linalg.norm(d)); z_ = np.array([0, 0, 1.0]); d = d if i not in (0, K_ - 1) else np.array([d[0], d[1], 0])
        for k_, (h, o_) in enumerate(((0.0, 0.0), (0.020, 0.002), (0.028, 0.009), (0.012, 0.020), (-0.022, 0.030))): rows[k_].append(q + z_ * h * (0.35 + 0.65 * w) + d * (o_ * (0.4 + 0.6 * w) + 0.004))
    k_ = len(path) // 2; strip_(rows, m, 'collar', np.array([[(q - cy) * [1, 1, 0] for q in path[:-1]]] * 4)); fr = p.join(body, 'body'); p.thin(fr, tris); grid(B[8:, 2:-2], li, 'lining', off=np.array([0, -0.007, 0]), step=(2, 1))
    for I in (z['sl'], z['sr']):      # three small buttons at each cuff
        X = V[I]; c = X.mean(1)
        for k_ in (2, 4, 6): j = len(I) - 1 - k_; q = X[j, 4]; d = Vector((q - c[j]).tolist()).normalized(); b = p.lathe('cb', [[0, 0], [0.0070, 0], [0.0072, 0.002], [0, 0.0022]], bt, n=8); b.data.transform(d.to_track_quat('Z', 'Y').to_matrix().to_4x4()); p.move(b, x=q[0] + d.x * 0.002, y=q[1] + d.y * 0.002, z=q[2] + d.z * 0.002)
    p.save(what, solid=None, on=chair)
def jacket_on_chair(n): jacket(n, 'chair_cafe', 0.46, 'tweed', '#8f7f6a', '#5b2f2a', 'tweed jacket over the back of chair_cafe (or another chair about 0.98 high): put it where the chair stands, turned the same way')
L = dict(jacket_on_chair=jacket_on_chair)
if __name__ == '__main__': [L[n](n) for n in sys.argv[1:] or list(L)]
