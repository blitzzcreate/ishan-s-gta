# drapes.py [names]: cloth that lies about in the homes: thrown over a chair, dropped on the floor, a bag half full. Each of them has really fallen (soft.py) and goes into the library.
# What lies over a piece of furniture has that piece's own origin: put both at the same place and heading.
import os, sys, math, random
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path[:0] = [os.environ.get('PLIB', str(HERE.parent / 'props')), str(HERE.parent), str(HERE)]
import numpy as np
import bpy
from mathutils import Matrix, Vector
from plib import P, LIB
import soft, prints
from soft import Grid


def furniture(name, thick=0.006):      # a thing of the library for cloth to fall on
    with bpy.data.libraries.load(str(LIB / 'props' / name / 'prop.blend')) as (src, dst): dst.objects = ['prop']
    o = dst.objects[0]; bpy.context.scene.collection.objects.link(o); o.name = 'under'; return soft.solid(o, thick, 14)


# ----- clothes: cut from patterns, a front and a back sewn at the seams and open at the neck, the cuffs and the hem, held up by a hand and let go
def cut(out, h):      # a piece cut to its outline ([x, y, whether the edge that starts there stays open]): points along it and inside it, all about h apart -> points, triangles, which points are open rim, which lie on the outline at all
    n = len(out); pts, rim = [], []
    for i, (x, y, o) in enumerate(out):
        x1, y1 = out[(i + 1) % n][:2]; m = max(1, round(math.hypot(x1 - x, y1 - y) / h)); before = out[i - 1][2]
        for j in range(m): pts.append((x + (x1 - x) * j / m, y + (y1 - y) * j / m)); rim.append(bool(o) and (j > 0 or bool(before)))
    m = len(pts); A = np.array(pts); B = np.roll(A, -1, 0); d = B - A; inner = []; x0, y0 = A.min(0); x1, y1 = A.max(0)
    for b in range(int((y1 - y0) / (h * 0.866)) + 1):
        for a in range(int((x1 - x0) / h) + 2):
            q = np.array((x0 + (a + (b % 2) * 0.5) * h, y0 + b * h * 0.866)); k = np.clip(((q - A) * d).sum(1) / np.maximum(1e-12, (d * d).sum(1)), 0, 1)
            if np.hypot(*(A + d * k[:, None] - q).T).min() < h * 0.6: continue
            c = (A[:, 1] > q[1]) != (B[:, 1] > q[1]); u = A[:, 0] + (q[1] - A[:, 1]) / np.where(np.abs(d[:, 1]) < 1e-12, 1e-12, d[:, 1]) * d[:, 0]
            if (c & (u > q[0])).sum() % 2: inner.append(tuple(q))
    from mathutils.geometry import delaunay_2d_cdt
    V, _, F, back, _, _ = delaunay_2d_cdt([Vector(q) for q in pts + inner], [(i, (i + 1) % m) for i in range(m)], [], 1, 1e-6); was = [b[0] if b else -1 for b in back]
    return np.array([tuple(v) for v in V]), np.array([f for f in F if len(f) == 3]), np.array([0 <= w < m and rim[w] for w in was]), np.array([0 <= w < m for w in was])


def pattern(kind):      # -> front, back (outlines, as they lie flat, in meters), lines of stitches [(0 front or 1 back, points)]
    O, S = 1, 0
    if kind == 'jeans':
        half = [(0.0, 0.50, O), (0.205, 0.515, S), (0.232, 0.36, S), (0.215, -0.10, S), (0.186, -0.52, O), (0.040, -0.53, S), (0.028, -0.10, S), (0.004, 0.222, S)]; f = [(0.0, 0.49, O)] + half[1:]; m = lambda L: L + [(-x, y, o) for (x, y, _), o in zip(L[:0:-1], [q[2] for q in L[-2::-1]])]
        pocket = [(0.050, 0.36), (0.050, 0.225), (0.110, 0.195), (0.170, 0.225), (0.170, 0.36), (0.050, 0.36)]; flip = lambda L: [(-x, y) for x, y in L]; W = [(-0.206, 0.472), (0.0, 0.452), (0.206, 0.472)]; side = [(0.200, 0.36), (0.196, 0.10), (0.182, -0.30), (0.172, -0.52)]; mouth = [(0.120, 0.460), (0.140, 0.400), (0.215, 0.375)]; fly = [(0.0, 0.485), (0.0, 0.225)]; fly2 = [(0.036, 0.455), (0.036, 0.310), (0.004, 0.262)]; hem = [(0.042, -0.505), (0.186, -0.497)]
        return m(f), m(half), [(s, L) for s in (0, 1) for L in (W, side, flip(side), hem, flip(hem))] + [(0, L) for L in (mouth, flip(mouth), fly, fly2)] + [(1, L) for L in (pocket, flip(pocket), [(-0.215, 0.405), (0.0, 0.370), (0.215, 0.405)])]
    long = kind == 'shirt'; neck = lambda d: [(0.090 * math.sin(a), 0.335 - d * math.cos(a), O) for a in np.linspace(0, math.pi / 2, 6)[:-1]] + [(0.090, 0.335, S)]
    arm = [(0.255, 0.285, S), (0.690, -0.045, O), (0.622, -0.118, S), (0.285, 0.085, S)] if long else [(0.235, 0.290, S), (0.425, 0.140, O), (0.335, 0.045, S), (0.262, 0.100, S)]
    rest = arm + [(0.272, -0.10, S), (0.262, -0.345, O), (0.0, -0.350, O)]; close = lambda L: L + [(-x, y, o) for (x, y, _), o in zip(L[-2:0:-1], [q[2] for q in L[-3::-1]])]
    ring = lambda d: [(0.106 * math.sin(a), 0.338 - (d + 0.020) * math.cos(a)) for a in np.linspace(-1.45, 1.45, 11)]; hem = -0.292 if long else -0.325; s1 = [(0.244, 0.287), (0.236, 0.20), (0.262, 0.105)] if long else [(0.226, 0.288), (0.222, 0.19), (0.240, 0.110)]; w0, w1 = ((0.655, -0.018), (0.588, -0.094)) if long else ((0.404, 0.157), (0.316, 0.066)); flip = lambda L: [(-x, y) for x, y in L]
    return close(neck(0.085) + rest), close(neck(0.022) + rest), [(s, L) for s in (0, 1) for L in (ring(0.085 if not s else 0.022), [(-0.262, hem), (0.0, hem - 0.004), (0.262, hem)], s1, flip(s1), [w0, w1], flip([w0, w1]))]


def dropped(name, what, kind, mat, thread, seed, h=0.024, gather=0.72, lean=48, turn=0.0, weight=0.35, stiff=0.7, frames=75, step=1):
    p = P(name); front, back, lines = pattern(kind); V, T, open_, key, flats = [], [], [], {}, []
    for s, out in enumerate((front, back)):
        Q, F, rim, edge = cut(out, h); ids = []
        for (x, y), o, e in zip(Q, rim, edge):
            k = (round(x, 4), round(y, 4))
            if s and e and not o and k in key: ids.append(key[k]); continue      # (sewn to the front here)
            if e and not o: key[k] = len(V)
            ids.append(len(V)); V.append((x, y, 0.0 if e and not o else 0.007 * (1 - 2 * s))); open_.append(bool(o))
        ids = np.array(ids); F = ids[F]; q = np.array(V)[F]; up = np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0])[:, 2] > 0; F = np.where((up if not s else ~up)[:, None], F, F[:, ::-1]); T.append(F); flats.append((Q, ids))
    V = np.array(V); F = np.concatenate(T); r = np.random.default_rng(seed); a, b, c = r.uniform(0, 6.28, 3); x, y, z = V.T; y0 = y.min()
    # held up by the shoulders or the waist: the cloth hangs in upright folds, leans over and is let go
    L = 0.23; A = L * 0.36 * math.sqrt(max(0.0, 1 / gather - 1)); wave = A * np.sin(x * gather / L * 6.28 + a) + 0.018 * np.sin(y * 11 + b) + 0.012 * np.sin(x * 9 + y * 17 + c); n = -A * np.cos(x * gather / L * 6.28 + a) * gather / L * 6.28; X = x * gather - z * n / np.sqrt(1 + n * n); W = wave + z / np.sqrt(1 + n * n); up = y - y0
    t_ = math.radians(lean); G = np.stack([X + 0.05 * np.sin(up * 6 + b), up * math.cos(t_) - W * math.sin(t_), up * math.sin(t_) + W * math.cos(t_)], 1); G[:, 2] += 0.03 - G[:, 2].min(); fl = soft.solid(soft.box('floor', -3, -3, -0.1, 3, 3, 0.0, 0), 0.003, 25); N = soft.fall(G, F, frames, weight=weight, stiff=stiff, stretch=16, gap=0.005, name=name, quality=9, drag=1.4); bpy.data.objects.remove(fl)
    q = N[F]; nn = np.zeros_like(N); f = np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]); [np.add.at(nn, F[:, k], f) for k in range(3)]; nn /= np.maximum(1e-9, np.linalg.norm(nn, axis=1, keepdims=True)); m = N.mean(0); m[2] = 0; co = math.cos(math.radians(turn)); si = math.sin(math.radians(turn)); R = np.array([[co, si, 0], [-si, co, 0], [0, 0, 1]]); N = (N - m) @ R; nn = nn @ R; N[:, 2] = np.maximum(N[:, 2], 0.0015); U = V[:, :2] + np.array([1.0, 1.0])
    o = p.add('cloth', N, [tuple(map(int, f)) for f in F], mat(p), smooth=True, uv=False); u = o.data.uv_layers.new(name='uv'); uv = U[F].copy(); uv[len(T[0]):, :, 0] += 0.77; u.data.foreach_set('uv', uv.reshape(-1).astype('f4')); o.data.normals_split_custom_set(nn[F].reshape(-1, 3).astype('f4'))
    E = {}      # the rims: turned over once and stitched, so they are twice as thick
    for f in F:
        for k in range(3): e = (int(f[k]), int(f[(k + 1) % 3])); E[e] = E.get((e[1], e[0]), 0) + 1; E[e[1], e[0]] = E[e]
    nxt = {}; [nxt.setdefault(a, []).append(b) for (a, b), n_ in E.items() if n_ == 1 and open_[a] | open_[b]]; seen = set(); cl = mat(p)
    for a0 in sorted(nxt, key=lambda a: len(nxt[a])):
        for b0 in nxt[a0]:
            if (a0, b0) in seen: continue
            way = [a0, b0]; seen |= {(a0, b0), (b0, a0)}
            while True:
                c_ = [q for q in nxt.get(way[-1], []) if (way[-1], q) not in seen]
                if not c_: break
                seen |= {(way[-1], c_[0]), (c_[0], way[-1])}; way.append(c_[0])
            if len(way) > 2: p.pipe('rim', [tuple(N[i]) for i in way], 0.0021, cl, 5, res=1)
    th = p.paint(thread, 0.8, 0.0)      # and the stitches, laid along the pattern's lines on the fallen cloth
    for s, L in lines:
        Q, ids = flats[s]; tri = T[s]; back_ = {int(i): k for k, i in enumerate(ids)}; q2 = np.array([[Q[back_[int(i)]] for i in f] for f in tri]); A_, B_, C_ = q2[:, 0], q2[:, 1], q2[:, 2]; det = (B_[:, 1] - C_[:, 1]) * (A_[:, 0] - C_[:, 0]) + (C_[:, 0] - B_[:, 0]) * (A_[:, 1] - C_[:, 1]); det = np.where(np.abs(det) < 1e-12, 1e-12, det); P3 = []
        for (xa, ya), (xb, yb) in zip(L[:-1], L[1:]):
            m_ = max(1, round(math.hypot(xb - xa, yb - ya) / 0.012))
            for j in range(m_ + (xb == L[-1][0] and yb == L[-1][1])):
                x_, y_ = xa + (xb - xa) * j / m_, ya + (yb - ya) * j / m_; l1 = ((B_[:, 1] - C_[:, 1]) * (x_ - C_[:, 0]) + (C_[:, 0] - B_[:, 0]) * (y_ - C_[:, 1])) / det; l2 = ((C_[:, 1] - A_[:, 1]) * (x_ - C_[:, 0]) + (A_[:, 0] - C_[:, 0]) * (y_ - C_[:, 1])) / det; w = np.stack([l1, l2, 1 - l1 - l2], 1); k = int(w.min(1).argmax())
                if w[k].min() < -0.35: continue
                P3.append(tuple((N[tri[k]] * w[k][:, None]).sum(0) + (nn[tri[k]] * w[k][:, None]).sum(0) * 0.0011))
        if len(P3) > 2: p.pipe('stitch', P3, 0.00085, th, 3, res=1)
    print('  %s: %d points, %d faces, %.2f x %.2f m, %.2f high' % (name, len(N), len(F), *(N.max(0) - N.min(0)))); p.save(what, solid=None, view=(-30, 38))


def granny_on_chair():      # crocheted squares over the back of the old lady's chair
    p = P('granny_on_chair'); col, nr = prints.granny(); m = p.pics('granny', col, nr, k=0.95, alpha=1, two=1); under = furniture('armchair_old'); fl = soft.solid(soft.box('floor', -2, -2, -0.1, 2, 2, 0.0, 0)); k, q, nx, ny = 5, 0.125, 7, 9; g = Grid(nx * q, ny * q, nx * k, ny * k, (0.20, 0.10, 1.17), 24)
    a = math.radians(-9); c = g.p.mean(0); d = g.p - c; g.p = c + np.stack([d[:, 0], d[:, 1] * math.cos(a), d[:, 1] * math.sin(a) + 0.012 * np.sin(d[:, 0] * 9)], 1); g.p = soft.fall(g.p, g.faces(), 90, weight=0.55, stiff=1.6, stretch=16, gap=0.007, name='granny', quality=10, drag=2.2)
    for o in (under, fl): bpy.data.objects.remove(o)
    soft.lay(p, 'granny', g.p, g.faces(), m, soft.patches(g, k, random.Random(8), inset=0.0), g.normals()); p.save('blanket of crocheted squares, made to lie over armchair_old', solid=None, over='armchair_old')


def duffel():      # a sports bag on the floor, its zip open, a shirt and a towel looking out
    p = P('duffel'); cloth = p.mat('canvas', tint='#39424f'); web = p.mat('nylon', tint='#23272d'); steel = p.paint('#b9bcc0', 0.25, 1.0); L, R, n, m = 0.60, 0.155, 44, 34; V, F, U = [], [], []
    for j in range(m + 1):
        x = (j / m - 0.5) * L; e = 1 - 0.10 * abs(2 * j / m - 1) ** 6
        for i in range(n): a = i / n * 2 * math.pi; V.append((x, R * e * math.sin(a) * 1.05, 0.165 + R * e * math.cos(a)))
    for j in range(m):
        for i in range(n):
            if 0.16 < j / m < 0.84 and i in (0, 1, n - 2, n - 1): continue      # (the zip is open along the top)
            F.append((j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i)); U.append([(q * L / m, w * 2 * math.pi * R / n) for q, w in ((j, i), (j, i + 1), (j + 1, i + 1), (j + 1, i))])
    for s, j in ((0, 0), (1, m)):      # its two ends
        c = len(V); V.append(((j / m - 0.5) * L + (0.01 if s else -0.01), 0, 0.165))
        for i in range(0, n, 2): q = [c, j * n + (i + 2) % n, j * n + i + 1, j * n + i] if not s else [c, j * n + i, j * n + i + 1, j * n + (i + 2) % n]; F.append(q); U.append([(0.2 + V[k][1], V[k][2]) for k in q])
    fl = soft.solid(soft.box('floor', -2, -2, -0.1, 2, 2, 0.0, 0), 0.004, 20); body = [soft.solid(soft.box('b', *b, 0.035), 0.004) for b in ((-0.25, -0.11, 0.004, 0.02, 0.10, 0.15), (0.03, -0.10, 0.004, 0.25, 0.11, 0.11))]; N = soft.fall(np.array(V), np.array(F), 55, weight=0.5, stiff=2.2, stretch=20, gap=0.006, name='duffel', quality=10, drag=2.0)
    used = np.unique(np.array(F)); M = N[used]      # (the points along the open zip belong to no face: they have fallen through the floor)
    for o in [fl] + body: bpy.data.objects.remove(o)
    soft.lay(p, 'duffel', N, np.array(F), cloth, np.array(U), thick=0.004); top = lambda x, y: max([q[2] for q in M if abs(q[0] - x) < 0.03 and abs(q[1] - y) < 0.03] or [0.1])
    for i, (c, x0, x1, y0, y1, z, k) in enumerate((('#c9c2b2', -0.21, 0.03, -0.085, 0.085, 0.172, 31), ('#7a3a34', 0.01, 0.22, -0.08, 0.085, 0.150, 23))):      # a shirt and a towel, stuffed in: they stay under the skin of the bag wherever that covers them
        g = Grid(x1 - x0, y1 - y0, 18, 14, ((x0 + x1) / 2, (y0 + y1) / 2, 0)); x, y = g.p[:, 0], g.p[:, 1]; e = np.minimum(1, np.minimum(np.minimum(x - x0, x1 - x), np.minimum(y - y0, y1 - y)) / 0.035); top_ = z - 0.055 * (1 - e) ** 2 + 0.013 * np.sin(x * k * 2.1 + y * 19 + i) + 0.008 * np.sin(y * k * 2.9 - x * 24)
        d_ = np.hypot(N[None, :, 0] - x[:, None], N[None, :, 1] - y[:, None]); skin = np.where((d_ < 0.026) & (N[None, :, 2] > 0.055), N[None, :, 2], 9.0).min(1); g.p[:, 2] = np.minimum(top_, skin - 0.013); soft.lay(p, 'fold', g.p, g.faces(), p.mat('cotton' if not i else 'terry', tint=c, two=1), soft.flat(g))
    for x in (-0.14, 0.14):      # two straps round it
        ring = sorted([q for q in M if abs(q[0] - x) < 0.012], key=lambda q: math.atan2(q[2] - 0.09, q[1]))
        if len(ring) > 6: p.pipe('strap', [(x, q[1] * 1.012, max(0.004, q[2] * 1.008)) for q in ring[::2]], 0.0065, web, 6, res=2)
    y = min(q[1] for q in M); p.pipe('handle', [(-0.14, y * 0.55, top(-0.14, y * 0.55) + 0.004), (-0.12, y - 0.05, 0.13), (0.0, y - 0.075, 0.045), (0.12, y - 0.05, 0.13), (0.14, y * 0.55, top(0.14, y * 0.55) + 0.004)], 0.0075, web, 8)      # a handle and the long strap, fallen to the side
    p.pipe('sling', [(-0.30, -0.01, 0.17), (-0.36, -0.07, 0.03), (-0.30, -0.25, 0.008), (-0.02, -0.33, 0.007), (0.24, -0.27, 0.007), (0.36, -0.09, 0.03), (0.30, 0.0, 0.17)], 0.0085, web, 8); [p.turn('ring', [[0.016, -0.003], [0.02, 0], [0.016, 0.003]], q, 0.0, 0.17, steel, 14) for q in (-0.30, 0.30)]
    p.save('sports bag, open, half unpacked', solid=[[-0.32, -0.2, 0.32, 0.2, 0.3]], view=(-30, 34))


def quilt_over_sofa():      # the patchwork from the first room, over the back and the seat of the big sofa in the last one (rooms/home_top.py, sofa_top)
    sys.path.insert(0, str(HERE.parent / 'rooms')); import home_top; p = P('quilt_over_sofa'); col, nr = prints.prints(); m = p.pics('quilt', col, nr, k=0.92, two=1, src='bed_iron' if (LIB / 'props' / 'bed_iron' / 'quilt_color.jpg').exists() else None); have = set(bpy.data.objects); home_top.sofa_shape(p, 3.05, p.paint('#dddddd'), p.paint('#222222')); under = [soft.solid(o, 0.006, 14) for o in bpy.data.objects if o not in have]; fl = soft.solid(soft.box('floor', -3, -3, -0.1, 3, 3, 0.0, 0)); g = Grid(1.20, 1.50, 32, 40, (-0.86, 0.22, 0.98), 7)
    a = math.radians(-14); c = g.p.mean(0); d = g.p - c; g.p = c + np.stack([d[:, 0], d[:, 1] * math.cos(a), d[:, 1] * math.sin(a) + 0.015 * np.sin(d[:, 0] * 8)], 1); g.p = soft.fall(g.p, g.faces(), 85, weight=0.6, stiff=1.8, stretch=20, gap=0.008, name='quilt', drag=1.6); [bpy.data.objects.remove(o) for o in under + [fl]]
    soft.lay(p, 'quilt', g.p, g.faces(), m, soft.patches(g, 4, random.Random(4)), g.normals(), 0.012, back=soft.patches(g, 4, random.Random(4), pick=lambda a, b: 7)); p.save('patchwork quilt, made to lie over the sofa of the penthouse', solid=None, over='sofa_top', view=(150, 24))


def jeans_floor(): dropped('jeans_floor', 'jeans dropped on the floor', 'jeans', lambda p: p.mat('denim', tint='#c9ccd4', two=1), '#b8894e', 3, h=0.027, gather=0.80, lean=38, turn=-25, weight=0.5, stiff=1.4)
def hoodie_floor(): dropped('hoodie_floor', 'sweatshirt dropped on the floor', 'shirt', lambda p: p.mat('jersey', tint='#6d7176', two=1), '#565a5f', 5, gather=0.80, lean=42, turn=20, weight=0.4, stiff=0.9)
def tee_floor(): dropped('tee_floor', 'T-shirt dropped on the floor', 'tee', lambda p: p.mat('cotton', tint='#c9c4b8', two=1), '#aaa598', 9, h=0.021, gather=0.72, lean=40, turn=60, weight=0.22, stiff=0.3)


ALL = dict(quilt_over_sofa=quilt_over_sofa, granny_on_chair=granny_on_chair, duffel=duffel, jeans_floor=jeans_floor, hoodie_floor=hoodie_floor, tee_floor=tee_floor)
if __name__ == '__main__':
    for n in sys.argv[1:] or list(ALL): ALL[n]()
