# beds.py [names]: the beds of the four homes, slept in: a frame, a sheet, pillows and what lies on top, each of them fallen into place (soft.py). They go into the library like everything else (props/plib.py).
# A bed stands with its head to +y and its foot to -y (its front). Put one with K.put('bed_iron', x, y, h=where the feet point)
import os, sys, math, random
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path[:0] = [os.environ.get('PLIB', str(HERE.parent / 'props')), str(HERE.parent), str(HERE)]
import numpy as np
import bpy
from plib import P
import soft, prints
from soft import Grid

FAST = bool(os.environ.get('FAST'))      # coarse and quick, to see whether things lie as they should


def under(P_, F, top, gap=0.07):      # which faces of a cloth nobody sees, because another one lies right over them: a grid from above
    c = P_[F].mean(1); cell = 0.03; hi = {}
    for q in np.concatenate([top.p, top.square(top.p)[:-1, :-1].reshape(-1, 3) * 0.5 + top.square(top.p)[1:, 1:].reshape(-1, 3) * 0.5]): k = (int(math.floor(q[0] / cell)), int(math.floor(q[1] / cell))); hi[k] = max(hi.get(k, -9), q[2])
    r = np.zeros(len(F), bool)
    for i, q in enumerate(c):
        a, b = int(math.floor(q[0] / cell)), int(math.floor(q[1] / cell)); r[i] = all(q[2] - 0.002 < hi.get((a + x, b + y), -9) < q[2] + gap for x in (-1, 0, 1) for y in (-1, 0, 1))
    return r


def corner(g, sx, sy, r):      # the points of a grid nearest to one of its corners
    return [i for i in range(len(g.u)) if math.hypot(g.u[i] - sx * g.w / 2, g.v[i] - sy * g.d / 2) < r]


def lead(g, ids, way, frames):      # those points are carried along a way [(share of the time, dx, dy, z), ...], keeping their places to each other a little
    c = np.mean([g.p[i] for i in ids], 0); T = [w[0] for w in way]
    def at(f): t = (f - 1) / max(1, frames - 1); d = [np.interp(t, T, [w[k] for w in way]) for k in (1, 2, 3)]; return {i: (c[0] + d[0] + (g.p[i][0] - c[0]) * 0.55, c[1] + d[1] + (g.p[i][1] - c[1]) * 0.55, d[2] + 0.02 * ((i * 7) % 5 - 2)) for i in ids}
    return at


def frame_iron(p, w=1.22, l=2.02):      # an old iron bed, painted white many times, with brass knobs
    iron, brass, dark = p.paint('#e4dfd2', 0.38, coat=0.25), p.mat('brass') if (Path(os.environ.get('ROOMLIB', '')) / 'mats' / 'brass').is_dir() else p.paint('#b08d4a', 0.3, 1.0), p.paint('#3b3733', 0.6); x, y = w / 2, l / 2
    for s, H, arch in ((1, 1.02, 0.17), (-1, 0.70, 0.12)):
        Y = s * y; bow = lambda q: H - 0.05 + arch * (1 - (abs(q) / x) ** 2.2)
        for q in (-1, 1):
            p.lathe('post', [[0.017, 0.06], [0.019, 0.10], [0.019, 0.38], [0.026, 0.395], [0.026, 0.41], [0.019, 0.425], [0.019, H - 0.03], [0.027, H - 0.015], [0.027, H], [0.012, H + 0.012]], iron, (q * x, Y, 0), 14); p.lathe('knob', [[0.010, H + 0.008], [0.013, H + 0.018], [0.028, H + 0.034], [0.034, H + 0.055], [0.028, H + 0.076], [0.012, H + 0.088], [0.001, H + 0.09]], brass, (q * x, Y, 0), 18)
            p.lathe('castor', [[0.001, 0.0], [0.022, 0.004], [0.026, 0.024], [0.022, 0.046], [0.012, 0.06]], dark, (q * x, Y, 0), 12)
        p.pipe('bow', [(q * x / 6, Y, bow(q * x / 6)) for q in range(-6, 7)], 0.014, iron, 10, res=3); p.pipe('rail', [(-x, Y, 0.40), (x, Y, 0.40)], 0.012, iron, 8, res=1); mid = H - 0.13; p.pipe('rail2', [(-x, Y, mid), (x, Y, mid)], 0.009, iron, 8, res=1)
        for i in range(1, 8):
            q = (i / 8 * 2 - 1) * x; p.pipe('rod', [(q, Y, 0.40), (q, Y, bow(q))], 0.0065, iron, 6, res=1)
            if i % 2 == 0: z = (0.40 + mid) / 2; p.lathe('cast', [[0.0065, z - 0.05], [0.015, z - 0.03], [0.011, z - 0.012], [0.02, z], [0.011, z + 0.012], [0.015, z + 0.03], [0.0065, z + 0.05]], iron, (q, Y, 0), 10)
    for q in (-1, 1): p.box('side', q * x - 0.016 if q > 0 else q * x - 0.014, -y, 0.30, q * x + 0.014 if q > 0 else q * x + 0.016, y, 0.36, iron, 0.004)
    p.box('slats', -x + 0.03, -y + 0.05, 0.318, x - 0.03, y - 0.05, 0.33, dark)


def bed_iron():
    p = P('bed_iron'); random.seed(4); rnd = random.Random(4); W, L, T = 1.16, 1.90, 0.57; col, nr = prints.prints(); frame_iron(p)
    quilt_m = p.pics('quilt', col, nr, tint='#ffffff', k=0.92, two=1); sheet_m = p.mat('cotton', tint='#ece7da', rough=1.1, two=1); case = p.mat('cotton', tint='#e9ecea', rough=1.1); case2 = p.mat('gingham', tint='#dfe4ea')
    k = 1 if FAST else 2; m = soft.box('mattress', -W / 2, -L / 2, 0.335, W / 2, L / 2, T, 0.055); hard = [m, soft.box('head', -0.62, 0.985, 0.3, 0.62, 1.03, 1.15, 0.01), soft.box('foot', -0.62, -1.03, 0.3, 0.62, -0.985, 0.70, 0.01), soft.box('floor', -3, -3, -0.1, 3, 3, 0.0, 0)]
    for o in hard: soft.solid(o)
    # the sheet: a little too big, so that it wrinkles where somebody has turned over in the night
    s = Grid(W + 0.36, L + 0.10, 30 * k, 42 * k, (0, 0, T + 0.03)); s.p[:, 2] += 0.008 * np.sin(s.u * 23 + s.v * 9) + 0.006 * np.sin(s.v * 31 - s.u * 12); s.p = soft.fall(s.p, s.faces(), 60, weight=0.2, stiff=0.12, stretch=12, own=False, grow=0.022, gap=0.004, name='sheet'); so = soft.solid(soft.mesh('sheet_', s.p, s.faces()), 0.004)
    # two pillows: one where the head lay, one pushed up against the bars
    a, fa, ua = soft.pillow(0.70, 0.46, 24, (-0.08, 0.64, T + 0.13), 0, 5, 5.0, 45); pa = soft.solid(soft.mesh('pa', a, fa), 0.004); b, fb, ub = soft.pillow(0.68, 0.45, 24, (0.16, 0.86, T + 0.36), 58, -7, 6.0, 60); pb = soft.solid(soft.mesh('pb', b, fb), 0.004)
    # the quilt: taken by its upper corner and thrown over to the far side, then left to itself
    n = 4 * k; g = Grid(1.65, 1.80, 11 * n, 12 * n, (0.02, -0.13, T + 0.20), 2.5); g.p[:, 2] += 0.02 * np.sin(g.u * 6 + 1) * np.sin(g.v * 5); f1, f2 = 64, 46; ids = corner(g, -1, 1, 0.16); c = np.mean([g.p[i] for i in ids], 0)
    g.p = soft.fall(g.p, g.faces(), f1, weight=0.6, stiff=2.4, stretch=22, gap=0.012, hold=lead(g, ids, [(0, 0, 0, c[2]), (0.35, 0, 0, T + 0.16), (0.7, 0.62, -0.42, T + 0.46), (1, 1.02, -0.80, T + 0.22)], f1), name='quilt'); g.p = soft.fall(g.p, g.faces(), f2, weight=0.6, stiff=1.6, stretch=22, gap=0.012, drag=2.0, name='quilt, left alone')
    q, nq = soft.thin(g, k); soft.lay(p, 'quilt', q.p, q.faces(), quilt_m, soft.patches(q, 4, rnd), nq, 0.009, back=soft.patches(q, 4, rnd, pick=lambda a, b: 7))
    t, nt = soft.thin(s, k); f = t.faces(); keep = ~under(t.p, f, g); uv = soft.flat(t); soft.lay(p, 'sheet', t.p, f[keep], sheet_m, uv[keep], nt)
    for P_, F_, U_, M_ in ((a, fa, ua, case), (b, fb, ub, case2)): soft.lay(p, 'pillow', P_, F_, M_, U_ * np.array([1.38, 0.46]))
    for o in hard + [so, pa, pb]: bpy.data.objects.remove(o)
    p.box('mattress', -W / 2 + 0.006, -L / 2 + 0.006, 0.335, W / 2 - 0.006, L / 2 - 0.006, T - 0.012, sheet_m, 0.05, 3); o = p.join(); print('  %d faces nobody sees are gone' % soft.cull(o)); p.save('old iron bed with a patchwork quilt, slept in', solid=[[-0.63, -1.03, 0.63, 1.03, 0.62]], view=(-52, 24), top=T)


def bed_king():      # wide, white, with too many pillows; the duvet pushed down where somebody got up; a blanket of camel hair across its foot. Its head stands against a wall
    p = P('bed_king'); W, L, T = 1.93, 2.03, 0.60; linen = p.mat('linen', tint='#b9ab95'); white = p.mat('cotton', tint='#f0eee8', rough=1.05, two=1); soft_ = p.mat('cotton', tint='#e7e3da', rough=1.1); camel = p.mat('wool', tint='#b58a5c', two=1); foot = p.paint('#211e1b', 0.4)
    p.box('plinth', -W / 2 + 0.10, -L / 2 + 0.10, 0, W / 2 - 0.10, L / 2 - 0.02, 0.10, foot, 0.004, 1); p.box('base', -W / 2 - 0.045, -L / 2 - 0.045, 0.09, W / 2 + 0.045, L / 2, 0.35, linen, 0.022, 3)
    m = soft.box('mattress', -W / 2, -L / 2, 0.33, W / 2, L / 2, T, 0.06); hard = [m, soft.box('wall', -2, L / 2 + 0.005, 0, 2, L / 2 + 0.2, 1.5, 0.0), soft.box('base_', -W / 2 - 0.045, -L / 2 - 0.045, 0.09, W / 2 + 0.045, L / 2, 0.35, 0.02), soft.box('floor', -3, -3, -0.1, 3, 3, 0.0, 0)]; [soft.solid(o) for o in hard]; k = 1 if FAST else 2
    s = Grid(W + 0.30, L + 0.06, 40 * k, 40 * k, (0, 0, T + 0.03)); s.p[:, 2] += 0.007 * np.sin(s.u * 19 + s.v * 7) + 0.005 * np.sin(s.v * 27 - s.u * 9); s.p = soft.fall(s.p, s.faces(), 50, weight=0.2, stiff=0.15, stretch=12, own=False, grow=0.012, gap=0.004, name='sheet'); lie = [soft.solid(soft.mesh('sheet_', s.p, s.faces()), 0.004)]; out = []
    for w, d, at, tip, turn, puff, mat in ((0.78, 0.52, (-0.46, 0.84, T + 0.36), 62, 3, 6.5, soft_), (0.78, 0.52, (0.44, 0.83, T + 0.36), 64, -4, 6.5, soft_), (0.74, 0.48, (-0.42, 0.60, T + 0.30), 44, -5, 6.0, white), (0.74, 0.48, (0.38, 0.55, T + 0.16), 8, 9, 5.0, white)): q = soft.pillow(w, d, 22, at, tip, turn, puff, 55); lie.append(soft.solid(soft.mesh('p', q[0], q[1]), 0.004)); out.append((q, mat, w, d))
    n = 40 if FAST else 60; D_, DF, DU = soft.pillow(2.38, 1.95, n, (0.03, -0.36, T + 0.26), 0, 1.5, 0.9, 80, own=True, weight=0.40, stiff=1.0, stretch=20, gap=0.012, quality=8, name='duvet'); lie.append(soft.solid(soft.mesh('duvet_', D_, DF), 0.006))
    b = Grid(2.35, 0.80, 56, 20, (-0.02, -0.72, T + 0.52), -3); b.p[:, 2] += 0.02 * np.sin(b.u * 8); b.p = soft.fall(b.p, b.faces(), 60, weight=0.5, stiff=0.7, stretch=16, gap=0.007, name='blanket'); soft.lay(p, 'duvet', D_, DF, white, DU * np.array([4.76, 1.95])); soft.lay(p, 'blanket', b.p, b.faces(), camel, soft.flat(b), b.normals(), 0.008); t, nt = soft.thin(s, k); soft.lay(p, 'sheet', t.p, t.faces(), white, soft.flat(t), nt)
    for (P_, F_, U_), M_, w, d in out: soft.lay(p, 'pillow', P_, F_, M_, U_ * np.array([2 * w, d]))
    for o in hard + lie: bpy.data.objects.remove(o)
    p.box('mattress', -W / 2 + 0.006, -L / 2 + 0.006, 0.335, W / 2 - 0.006, L / 2 - 0.006, T - 0.012, white, 0.05, 3); o = p.join(); print('  %d faces nobody sees are gone' % soft.cull(o)); p.save('wide bed with a duvet, pillows and a blanket, slept in; for a wall behind its head', solid=[[-W / 2 - 0.05, -L / 2 - 0.05, W / 2 + 0.05, L / 2, 0.66]], view=(-48, 24), top=T)


def bed_low():      # a mattress that lies on pallets (they belong to the room), dark bedding, thrown open on the side where somebody sleeps. Its underside is at 0
    p = P('bed_low'); W, L, T = 1.50, 2.00, 0.24; dark = p.mat('cotton', tint='#3d4147', rough=1.05, two=1); gray = p.mat('cotton', tint='#a9abaa', rough=1.1, two=1); tick = p.mat('cotton', tint='#dcd8ce', rough=1.1); seam = p.paint('#5b5f66', 0.7); k = 1 if FAST else 2
    m = soft.box('mattress', -W / 2, -L / 2, 0.0, W / 2, L / 2, T, 0.05); hard = [m, soft.box('wall', -2, L / 2 + 0.005, -0.3, 2, L / 2 + 0.2, 1.2, 0.0), soft.box('floor', -3, -3, -0.36, 3, 3, -0.24, 0)]; [soft.solid(o) for o in hard]
    s = Grid(W + 0.20, L + 0.04, 34 * k, 42 * k, (0, 0, T + 0.03)); s.p[:, 2] += 0.008 * np.sin(s.u * 21 + s.v * 8) + 0.006 * np.sin(s.v * 29 - s.u * 11); s.p = soft.fall(s.p, s.faces(), 50, weight=0.2, stiff=0.12, stretch=12, own=False, grow=0.018, gap=0.004, name='sheet'); lie = [soft.solid(soft.mesh('sheet_', s.p, s.faces()), 0.004)]; out = []
    for w, d, at, tip, turn, puff, mat in ((0.72, 0.47, (-0.36, 0.76, T + 0.30), 52, 6, 5.5, dark), (0.72, 0.47, (0.30, 0.62, T + 0.14), 6, -11, 4.6, gray)): q = soft.pillow(w, d, 22, at, tip, turn, puff, 55); lie.append(soft.solid(soft.mesh('p', q[0], q[1]), 0.004)); out.append((q, mat, w, d))
    n = 40 if FAST else 60; D_, DF, DU = soft.pillow(2.00, 1.86, n, (0.24, -0.34, T + 0.24), 0, -13, 0.8, 80, own=True, weight=0.42, stiff=0.9, stretch=20, gap=0.012, quality=8, name='duvet'); soft.lay(p, 'duvet', D_, DF, dark, DU * np.array([4.00, 1.86])); t, nt = soft.thin(s, k); soft.lay(p, 'sheet', t.p, t.faces(), gray, soft.flat(t), nt)
    for (P_, F_, U_), M_, w, d in out: soft.lay(p, 'pillow', P_, F_, M_, U_ * np.array([2 * w, d]))
    for o in hard + lie: bpy.data.objects.remove(o)
    p.box('mattress', -W / 2 + 0.006, -L / 2 + 0.006, 0.0, W / 2 - 0.006, L / 2 - 0.006, T - 0.012, tick, 0.045, 3); [p.pipe('piping', [(-W / 2 + 0.05, -L / 2 + 0.004, z), (W / 2 - 0.05, -L / 2 + 0.004, z), (W / 2 - 0.004, -L / 2 + 0.05, z), (W / 2 - 0.004, L / 2 - 0.05, z), (W / 2 - 0.05, L / 2 - 0.004, z), (-W / 2 + 0.05, L / 2 - 0.004, z), (-W / 2 + 0.004, L / 2 - 0.05, z), (-W / 2 + 0.004, -L / 2 + 0.05, z)], 0.005, seam, 6, cyclic=True, res=1) for z in (0.03, T - 0.045)]
    o = p.join(); print('  %d faces nobody sees are gone' % soft.cull(o)); p.save('mattress with dark bedding, slept in; for a low base of its own', solid=[[-W / 2, -L / 2, W / 2, L / 2, T + 0.05]], view=(-48, 26), top=T)


def bed_walkup():      # made, more or less: a tall headboard in channels of velvet, ivory linen folded back, a knitted throw across the foot
    p = P('bed_walkup'); W, L, T = 1.62, 2.00, 0.60; green = p.mat('velvet', tint='#5f7360'); ivory = p.mat('linen', tint='#ece4d2', rough=1.05, two=1); sheet_m = p.mat('cotton', tint='#f0ece2', rough=1.1, two=1); sage = p.mat('linen', tint='#8d9a83'); rust = p.mat('knit', tint='#a8643f', two=1); brass = p.mat('brass'); k = 1 if FAST else 2
    n = 9; w = (W + 0.10) / n
    for i in range(n): p.box('channel', -W / 2 - 0.05 + i * w + 0.002, L / 2 + 0.012, 0.30, -W / 2 - 0.05 + (i + 1) * w - 0.002, L / 2 + 0.105, 1.26, green, 0.034, 5)
    p.box('back', -W / 2 - 0.04, L / 2 + 0.060, 0.12, W / 2 + 0.04, L / 2 + 0.115, 1.235, green, 0.012, 2); p.box('base', -W / 2 - 0.035, -L / 2 - 0.035, 0.15, W / 2 + 0.035, L / 2 + 0.06, 0.34, green, 0.024, 3); [p.lathe('leg', [[0.011, 0], [0.013, 0.01], [0.021, 0.14], [0.024, 0.152]], brass, (u * (W / 2 - 0.09), v * (L / 2 - 0.09), 0), 14) for u in (-1, 1) for v in (-1, 1)]
    m = soft.box('mattress', -W / 2, -L / 2, 0.33, W / 2, L / 2, T, 0.06); hard = [m, soft.box('head', -W / 2 - 0.05, L / 2 + 0.01, 0.3, W / 2 + 0.05, L / 2 + 0.11, 1.26, 0.02), soft.box('base_', -W / 2 - 0.035, -L / 2 - 0.035, 0.15, W / 2 + 0.035, L / 2, 0.34, 0.02), soft.box('floor', -3, -3, -0.1, 3, 3, 0.0, 0)]; [soft.solid(o) for o in hard]
    s = Grid(W + 0.24, L + 0.04, 34 * k, 40 * k, (0, 0, T + 0.03)); s.p[:, 2] += 0.005 * np.sin(s.u * 17 + s.v * 7) + 0.004 * np.sin(s.v * 23 - s.u * 9); s.p = soft.fall(s.p, s.faces(), 45, weight=0.2, stiff=0.2, stretch=12, own=False, grow=0.008, gap=0.004, name='sheet'); lie = [soft.solid(soft.mesh('sheet_', s.p, s.faces()), 0.004)]; out = []
    for w_, d, at, tip, turn, puff, mat in ((0.70, 0.50, (-0.38, 0.82, T + 0.36), 66, 2, 6.2, sheet_m), (0.70, 0.50, (0.38, 0.82, T + 0.36), 66, -2, 6.2, sheet_m), (0.62, 0.44, (-0.34, 0.60, T + 0.30), 52, -3, 6.0, sage), (0.62, 0.44, (0.36, 0.59, T + 0.30), 50, 5, 6.0, sage), (0.46, 0.30, (0.02, 0.42, T + 0.24), 44, 4, 6.0, rust)): q = soft.pillow(w_, d, 20, at, tip, turn, puff, 55); lie.append(soft.solid(soft.mesh('p', q[0], q[1]), 0.004)); out.append((q, mat, w_, d))
    n = 40 if FAST else 60; D_, DF, DU = soft.pillow(2.14, 1.62, n, (0.0, -0.36, T + 0.20), 0, 0.8, 0.9, 80, own=True, weight=0.40, stiff=1.2, stretch=20, gap=0.012, quality=8, name='duvet'); lie.append(soft.solid(soft.mesh('duvet_', D_, DF), 0.006)); b = Grid(2.20, 0.62, 54, 16, (0.03, -0.66, T + 0.42), 3.5); b.p[:, 2] += 0.015 * np.sin(b.u * 7); b.p = soft.fall(b.p, b.faces(), 60, weight=0.5, stiff=0.6, stretch=14, gap=0.007, name='throw')
    soft.lay(p, 'duvet', D_, DF, ivory, DU * np.array([4.28, 1.62])); soft.lay(p, 'throw', b.p, b.faces(), rust, soft.flat(b), b.normals(), 0.009); t, nt = soft.thin(s, k); soft.lay(p, 'sheet', t.p, t.faces(), sheet_m, soft.flat(t), nt)
    for (P_, F_, U_), M_, w_, d in out: soft.lay(p, 'pillow', P_, F_, M_, U_ * np.array([2 * w_, d]))
    for o in hard + lie: bpy.data.objects.remove(o)
    p.box('mattress', -W / 2 + 0.006, -L / 2 + 0.006, 0.335, W / 2 - 0.006, L / 2 - 0.006, T - 0.012, sheet_m, 0.05, 3); o = p.join(); print('  %d faces nobody sees are gone' % soft.cull(o)); p.save('bed with a tall headboard in channels of velvet, linen bedding and a knitted throw', solid=[[-W / 2 - 0.05, -L / 2 - 0.04, W / 2 + 0.05, L / 2 + 0.11, 0.66]], view=(-48, 24), top=T)


BEDS = dict(bed_iron=bed_iron, bed_king=bed_king, bed_low=bed_low, bed_walkup=bed_walkup)
if __name__ == '__main__':
    for n in sys.argv[1:] or list(BEDS): BEDS[n]()
