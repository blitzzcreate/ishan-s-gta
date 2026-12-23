# Spaghetti with tomato, basil and grated cheese in a deep plate.
from larder import *; from wares import *

def noodly():      # the noodles: they took on some of the sauce, more where it lies
    s = Surf('spaghetti'); q = s.attr('sau'); n = s.noise(5, 4); m = s.noise(1.2, 3, seed=2); c = s.ramp(n, (0.3, '#eec673'), (0.55, '#f6d88f'), (0.8, '#fae4ae')); k = (q + (n - 0.5) * 0.7 + (m - 0.5) * 0.35).step(0.0, 1.1); c = s.mix(c, s.ramp(m, (0.35, '#c4602a'), (0.6, '#dc8446')), k * 0.85)
    return s.out(c, 0.22 + m * 0.12, bump=m * 0.04 + n * 0.04, sss=0.4, depth=1.0, tint=(1, 0.7, 0.4), coat=0.6, coat_rough=0.09)

def cheesy(): s = Surf('parmesan'); n = s.noise(1.6, 3); return s.out(s.ramp(n, (0.3, '#eddcae'), (0.6, '#f8efd4')), 0.5, bump=n * 0.15, sss=0.5, depth=0.8, tint=(1, 0.88, 0.65))

def heap(D, r, P, st, k, R, high, mid, mats, sau, seed):      # a heap of noodles of k lines, R wide, with the sauce sau: [(x, y, radius, thickness in mm), ...]
    fl = Floor(0.092, 270); fl.H = P.z(fl.X, fl.Y); m = np.hypot(fl.X - mid[0], fl.Y - mid[1]); fl.H = np.maximum(fl.H, P.z(0) + high * np.clip(1 - (m / (R * 0.92)) ** 2, 0, 1) ** 0.8 - 0.001)
    L = loops(r, k, lambda f, r: R * (0.98 - 0.66 * f ** 1.4) * r.uniform(0.62, 1.05), 0.26, 0.20, mid, 0.12) + stray(r, max(3, k // 14), 0.18, ring(0, R * 0.45, mid), 36); V, F, S, I = nest(fl, r, L, 1.08 * MM, 7, 1.5)
    lo = np.full(fl.H.shape, -9.0)
    for i, (x, y, rad, t) in enumerate(sau): b = blob(fl, x, y, rad, seed + i, 0.45); lo = np.maximum(lo, np.where(b > 0, t * np.maximum(b, 0) ** 0.45, b * 5))
    near = np.clip(fl.at(V[:, 0], V[:, 1], np.clip(lo / 3 + 0.55, 0, 1)) + 0.10 + 0.34 * r.random(I.max() + 1)[I], 0.2, 1); D.hi('noodles' + st, (V, F), mats[0], stages=st, sau=near); flat = np.stack([fl.X.ravel(), fl.Y.ravel(), fl.X.ravel() * 0], 1)
    lum = 1.5 * fbm(flat, 7 * MM, 3, seed=seed).reshape(fl.X.shape) + 1.4 * smooth(0.15, 0.6, noise(flat, 6 * MM, seed + 5)).reshape(fl.X.shape); S = sauce(fl, lo, 2.0, lum); D.hi('sauce' + st, S, mats[1], stages=st); return fl

def tops(D, fl, k, st, rad=1.08 * MM):      # those that lie on top stay noodles in the light mesh too, so that the heap keeps its outline
    src = [o for o in D.C['hi'].objects if on(o, st) and o.name.split('.')[0].rstrip('_b') in ('noodles', 'sauce', 'cheese')]; S, U, C = ropes(fl.lines[-k:], rad * 1.05); D.lo('strands' + st, S, src=src, stages=st, out=1.3, deep=2.6, weight=0.62, U=U, C=C, aa=2)

def sprig(D, fl, M, st, L, name='basil'):      # leaves of basil: [(length, width, x, y, tilt, heading), ...]
    for i, (l, w, x, y, tilt, h) in enumerate(L):
        def at(n): S = leaf('basil', l, w, 3 + i, n, 0.3 if n[0] > 20 else 0); return put((S[0] + [0, l * 0.5 * MM, 0], S[1]), (x, y, float(fl.at(x, y)) + 1.2 * MM + i * 0.8 * MM), tilt, 0, h), S[2]
        (S, a), (s, _) = at((46, 30)), at((6, 4)); o = D.hi('%s%s%d' % (name, st, i), S, M, stages=st, **a); D.lo('%s%s%d' % (name, st, i), s, src=o, stages=st, weight=1.4, out=1.6, deep=3, back=True)

def make():
    D = Dish('pasta', 1024, 7); r = D.r; P = Vessel(D, 'pasta', '#f2efe8', weight={'': 0.22, '_b': 0.34, '_c': 0.55}); M = [noodly(), tomatoey(), green('basil', '#4d8021', '#2c5713', '#8bae52', coat=0.3), cheesy()]
    # whole
    fl = heap(D, r, P, '', 88, 0.064, 0.031, (0, 0.002), M, [(0.002, 0.004, 0.040, 3.8), (-0.028, -0.016, 0.021, 2.4), (0.030, 0.010, 0.019, 2.0), (0.010, -0.034, 0.015, 1.8), (-0.034, 0.022, 0.012, 1.4)], 3)
    sprig(D, fl, M[2], '', [(42, 27, 0.004, 0.012, 12, 34), (38, 24, -0.012, 0.008, 18, 122), (31, 20, 0.006, -0.006, 22, 236), (22, 14, 0.0, 0.006, 36, 330)])
    p = scatter(r, 110, ring(0, 0.050, (0, 0.002)), 0.0015); p[:, 2] = fl.at(p[:, 0], p[:, 1]) - 0.2 * MM; D.hi('cheese', flakes(r, p, (0.9, 4.2), 5, 0.8, t=0.3), M[3])
    G = P.z(fl.X, fl.Y); tops(D, fl, 13, ''); D.lo('heap', cloth(fl, G, 1900, gap=3.4), aa=2, src=[o for o in D.C['hi'].objects if on(o, '') and o.name in ('noodles', 'sauce', 'cheese', 'plate_in')], out=1.8, deep=8, weight=1.1)
    # half: what is left was pushed to one side, sauce where the rest lay
    f2 = heap(D, r, P, '_b', 48, 0.047, 0.020, (0.014, 0.012), M, [(0.018, 0.016, 0.026, 2.8), (-0.004, 0.004, 0.014, 1.4)], 13); sprig(D, f2, M[2], '_b', [(34, 22, 0.024, 0.022, 14, 80)])
    p = scatter(r, 40, ring(0, 0.036, (0.014, 0.012)), 0.0015); p[:, 2] = f2.at(p[:, 0], p[:, 1]) - 0.2 * MM; D.hi('cheese_b', flakes(r, p, (0.9, 3.6), 5, 0.8, t=0.3), M[3], stages='_b')
    film = filmy('film'); V, F, a = smear(P, 0.066, 5, cover=0.62, half=0.092); P.film(D.hi('film_b', (V, F), film, stages='_b', **a), '_b')
    tops(D, f2, 8, '_b'); D.lo('heap_b', cloth(f2, G, 1400, gap=3.4), aa=2, src=[o for o in D.C['hi'].objects if o.name in ('noodles_b', 'sauce_b', 'cheese_b', 'film_b', 'plate_in')], out=1.8, deep=8, stages='_b')
    # finished: a film of sauce, two or three short ends, a leaf nobody wanted
    V, F, a = smear(P, 0.072, 9, cover=0.50, high=0.5, half=0.092); P.film(D.hi('film_c', (V, F), film, stages='_c', **a), '_c'); f3 = Floor(0.092, 270); f3.H = P.z(f3.X, f3.Y) + 0.2 * MM; L = [q for q in stray(r, 7, 0.075, ring(0.012, 0.05), 26)]; V, F, S, I = nest(f3, r, L, 0.96 * MM, 7, 1.5); e = D.hi('ends', (V, F), M[0], stages='_c', sau=np.full(len(V), 0.62))
    low = [tube(even(q, 7 * MM), 0.96 * MM, 4) for q in [np.column_stack([l[:, :2], f3.at(l[:, 0], l[:, 1]) - 0.9 * MM]) for l in L]]; D.lo('ends', merge(*low)[:2], src=e, stages='_c', out=1.2, deep=2.5, weight=0.8); p = scatter(r, 26, ring(0, 0.06), 0.002); p[:, 2] = P.z(p[:, 0], p[:, 1]); c = D.hi('cheese_c', flakes(r, p, (0.8, 2.6), 5, 0.6, t=0.3), M[3], stages='_c'); P.film(c, '_c'); sprig(D, f3, M[2], '_c', [(24, 15, -0.03, 0.030, 4, 200)])
    # what a fork takes: a coil round its tines, one end hanging
    L = []
    for i in range(17): t = np.linspace(0, 1, 60); a = r.uniform(0, TAU) + t * TAU * r.uniform(1.6, 2.5); y = r.uniform(-0.6, 0.6) + (t - 0.5) * r.uniform(-1.0, 1.0); q = (3.4 + 0.62 * i * 1.0) * (1 - 0.35 * y ** 2) * (1 + 0.10 * noise(xyz(t * 4 + i * 7, 0), 1, 3)); L.append(np.stack([np.cos(a) * q, y * 15 + 1.2 * noise(xyz(t * 3 + i * 3, 1), 1, 5), np.sin(a) * q * 0.92], 1) * MM)
    for i, (x, y, l) in enumerate([(6, -4, 46), (-3, 6, 34)]): t = np.linspace(0, 1, 30); L.append(np.stack([x + 5 * np.sin(t * 3 + i) * t, y + 3 * np.sin(t * 4), -8 - l * t], 1) * MM)
    S = merge(*[tube(q, 0.96 * MM, 9) for q in L]); c = D.hi('coil', S[:2], M[0], stages='_bite', sau=0.35 + 0.4 * r.random(len(L))[S[2]]); D.lo('coil', melt(merge(*[tube(q, 0.96 * MM, 7) for q in L[:-2]])[:2], 0.0013, 2, 620), src=c, stages='_bite', back=True, out=2, deep=6); D.lo('tail', merge(*[tube(q[::4], 0.96 * MM, 4) for q in L[-2:]])[:2], src=c, stages='_bite', back=True, out=1.2, deep=2.5)
    D.meta = dict(eat='fork', plate=0.134, steam=[0, 0, 0.055]); return D
