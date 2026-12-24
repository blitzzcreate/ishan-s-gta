# Ramen: wavy noodles in a creamy broth with eyes of fat, braised pork, a soft egg, nori, bamboo shoots, spring onions.
from larder import *; from wares import *

def noodly():
    s = Surf('ramen'); n = s.noise(6, 4); m = s.noise(1.0, 3, seed=2); return s.out(s.ramp(n, (0.3, '#e8bd70'), (0.55, '#f2cf88'), (0.8, '#f7dea6')), 0.2 + m * 0.12, bump=m * 0.04 + n * 0.06, sss=0.5, depth=1.4, tint=(1, 0.75, 0.42), coat=0.5, coat_rough=0.08)

def bundle(r, mid, head, long, wide, k, seed, bend=0.35, fold=False):      # noodles that lie side by side, as the sticks put them down; fold: they turn back on themselves
    h = head * D2R; d, e = np.array([math.cos(h), math.sin(h)]), np.array([-math.sin(h), math.cos(h)]); L = []; t = np.linspace(-1, 1, 46)
    for i in r.permutation(k):
        o = ((i + 0.5) / k - 0.5) * wide + r.normal(0, 1.1); l = long * r.uniform(0.86, 1.06) / 2
        if fold: R = 5 + (i + 0.5) / k * wide / 2; a = np.linspace(-math.pi / 2, math.pi / 2, 14); s = np.linspace(0, 1, 18) * l * 1.2; x = np.concatenate([-l * 0.7 + s, -l * 0.7 + l * 1.2 + R * np.cos(a), (-l * 0.7 + s)[::-1]]); y = np.concatenate([0 * s - R, R * np.sin(a), 0 * s + R]) + r.normal(0, 0.8); u = np.linspace(-1, 1, len(x))
        else: x, y, u = t * l, o + 0 * t, t
        w = 1.5 * np.sin(u * long / 5.4 + 0.5 * i + r.normal(0, 0.5)) * (0.6 + 0.5 * noise(xyz(u * 2 + i, 0), 1, seed)) + 5 * noise(xyz(u * 1.3 + i * 0.05, seed), 1, seed + 1) + bend * 16 * u * u; p = np.asarray(mid)[None] + (x[:, None] * d + (y + w)[:, None] * e); L.append(arc(p * MM, 3))
    return L

class Bowl:      # what is in the bowl at one stage; level: how high the soup stands
    def __init__(b, D, P, r, M, st, level, noodles, mound, seed):
        b.D, b.P, b.r, b.st, b.L, b.M = D, P, r, st, level, M; b.fl = fl = Floor(0.1, 300); b.base = P.z(fl.X, fl.Y); q = np.hypot(fl.X - mound[0] * MM, fl.Y - mound[1] * MM); fl.H = np.maximum(b.base, level - 7 * MM + mound[3] * MM * (lambda m: m if mound[3] > 0 else np.clip(m, 0, 1))(1 - (q / (mound[2] * MM)) ** 2)); b.under = fl.H.copy()
        if noodles: V, F, S, I = nest(fl, r, noodles, 0.98 * MM, 10, 1.6, wob=0.03, n=8); b.n = D.hi('noodles' + st, (V, F), M['noodle'], stages=st)
        else: b.n = None
        b.wet = fl.H.copy(); fl.H = np.maximum(fl.H, level)      # (the toppings swim)
    def soup(b, tint=('sauce', '#d8ab70'), drops=150, n=300):      # last of all: the soup fills what is left
        D, L, st = b.D, b.L, b.st; R = float(np.interp(L, b.P.P[:, 1], b.P.P[:, 0])) - 0.0002; s = Floor(b.fl.half, b.fl.n); s.H = b.wet; V, F, a = broth(s, L, R, 5 + len(st), drops, n); o = D.hi('soup' + st, (V, F), b.M['soup'], stages=st, **a); S = lathe(np.array([[0, L], [R * 0.45, L], [R - 2.4 * MM, L], [R, L + 0.9 * MM]])[::-1], 48); D.lo('soup' + st, S, src=o, stages=st, out=1.2, deep=1.6, U=S[0][S[1]][..., :2], back=True, tint=tint, weight=0.95)
        if b.n: G = np.maximum(b.base, L - 0.2 * MM); H = np.maximum(b.wet, G); C = cloth(b.fl, G, 1100, gap=2.4, least=0.7, rim=0.8, lift=0.0, H=H); D.lo('noodles' + st, C, src=[b.n, o], stages=st, out=1.6, deep=5, weight=1.05)

def make():
    D = Dish('ramen', 1024, 11); r = D.r; dark = paint('#1d1b1c', 0.28); P = Vessel(D, 'ramen', '#ebe5d8', 0.12, weight={'': 0.10, '_b': 0.2, '_c': 0.42}, under=dark, name='bowl'); L0 = 0.066
    M = dict(noodle=noodly(), soup=souped('soup', '#dcae72', '#cc9450', fat='#d8902c', specks='#6b3a16'), pork=sliced('pork', 0.34, 0.2, sss=0.4, depth=1.6, tint=(1, 0.55, 0.35), bump=0.12, coat=0.35), egg=sliced('egg', 0.22, 0.08, sss=0.45, depth=2.2, tint=(1, 0.75, 0.45), bump=0.02, coat=0.35), white=eggwhite('eggwhite'), nori=seaweed(), menma=bamboo(), onion=oniony())
    porky = paint('#5b2c14', 0.35)
    # things of which there are several
    ring_ = [D.unit('ring%d' % i, [(ringlet(R, 0.8, h, i)[:2], M['onion'], ringlet(R, 0.8, h, i)[2])], ringlet_low(R, 0.8, h), out=0.5, deep=2.2, weight=1.5) for i, (R, h) in enumerate([(3.9, 2.2), (3.1, 3.0), (4.4, 1.7), (2.6, 2.4)])]
    E = egg(3); half = D.unit('egg', [((E[0][0], E[0][1]), M['egg'], E[0][2]), (E[1], M['white'])], egg_low(), out=1.6, deep=4, sharp=50, weight=1.15); E2 = egg(8, 49, 40); half2 = D.unit('egg2', [((E2[0][0], E2[0][1]), M['egg'], E2[0][2]), (E2[1], M['white'])], egg_low(49, 40), out=1.6, deep=4, sharp=50, weight=1.15)
    stick = [D.unit('menma%d' % i, [(strips(l, w, 3.4, i)[:2], M['menma'])], strips(l, w, 3.4, i, (4, 4))[:2], out=0.8, deep=2.5, weight=0.8) for i, (l, w) in enumerate([(46, 9), (40, 8), (43, 10)])]

    def slices(b, st, S):      # the pork: [(x, y, turn, seed, radius), ...]
        for i, (x, y, h, sd, R) in enumerate(S):
            V, F, a = chashu(R, sd, 150); W = limp(b.fl, V, F, (x * MM, y * MM), h, 11, 4.6); T, G = thick(W, F, 4.4 * MM); k = len(W); o = D.hi('pork%s%d' % (st, i), (T, G), M['pork'], stages=st, col=np.concatenate([a['col'], a['col'] * 0 + np.array(lin('#8a4f2f'))]), wet=np.tile(a['wet'], 2)); v, f, q, _ = disc(1.0, 9, 0.0); j = np.array([np.argmin(((V[:, :2] / (R * MM) - p) ** 2).sum(1)) for p in v[:, :2]]); low = thick(W[j], f, 4.4 * MM); D.lo('pork%s%d' % (st, i), low, src=o, stages=st, out=1.6, deep=4.5, back=False, weight=1.1, sharp=60); b.fl.lay(W)
    def laver(b, st, S):      # sheets of nori that stand at the back, leaning on the bowl: [(x, y, turn, wide, high, lean, bend)]
        for i, (x, y, h, w, hh, lean, bend) in enumerate(S):
            def at(n): u, v = np.meshgrid(np.linspace(-1, 1, n[0]), np.linspace(0, 1, n[1]), indexing='ij'); X = u * w / 2; Z = v * hh; Y = bend * (u * u) + 2.0 * np.sin(u * 2.3 + i) * v + 1.5 * v * v * np.sin(u * 5 + 2 * i); V = xyz(X, Y, Z) * MM; return put((V + [0, 0, -0.012], grid(*n)), (x * MM, y * MM, b.L), -lean, 0, h)
            (V, F), (v, f) = at((60, 60)), at((5, 5)); V = V + normals(V, F) * (0.35 * noise(V, 7 * MM, i) * MM)[:, None]; T = thick(V, F, 0.35 * MM); o = D.hi('nori%s%d' % (st, i), T, M['nori'], stages=st); D.lo('nori%s%d' % (st, i), (v, f), src=o, stages=st, out=1.6, deep=3.5, back=True, weight=0.6)
    def onions(b, st, k, mid, wide, tight=1.0):
        T = [[] for _ in ring_]
        for i in range(k):
            x, y = np.array(mid) * MM + r.normal(0, 1, 2) * wide * MM * tight
            if math.hypot(x, y) > 0.080: continue
            z = float(b.fl.under(np.array([x]), np.array([y]), 3.2 * MM)[0]); R = euler(r.normal(0, 0.45), r.normal(0, 0.45), r.uniform(0, TAU)); j = i % len(ring_); s = r.uniform(0.85, 1.12); T[j].append((R, (x, y, z + 0.9 * MM), s)); a = np.arange(9) / 9 * TAU; b.fl.lay(np.stack([x + np.cos(a) * 2.6 * MM, y + np.sin(a) * 2.6 * MM, np.full(9, z + 2.0 * MM)], 1)); b.fl.lay(np.array([[x, y, z + 1.8 * MM]]))
        for q, t in zip(ring_, T): D.again(q, t, st) if t else None

    # whole
    N = bundle(r, (-6, -34), 8, 128, 52, 30, 3, 0.2) + bundle(r, (18, -20), -24, 120, 44, 24, 5, -0.25) + bundle(r, (-20, -10), 40, 110, 44, 22, 7, 0.2) + bundle(r, (6, -40), 172, 84, 40, 13, 9, 0.0, True)
    b = Bowl(D, P, r, M, '', L0, N, (0, -22, 74, 9.5), 1); laver(b, '', [(34, 56, -28, 62, 74, 17, 5), (52, 40, -48, 58, 66, 20, -4)])
    slices(b, '', [(-46, 4, 20, 3, 37), (-26, 36, 130, 6, 36)]); T = [(38, -26, 24, 9), (52, 4, 68, 12)]; Z = lambda x, y: b.L + 5.2 * MM; D.again(half, [(euler(-9 * D2R, 5 * D2R, 24 * D2R), (0.038, -0.027, b.L + 7.0 * MM), 1.0)], '', dark=0.6); D.again(half2, [(euler(-7 * D2R, -8 * D2R, 80 * D2R), (0.060, 0.006, b.L + 7.5 * MM), 1.0)], '', dark=0.6)
    for (x, y, R_) in ((0.038, -0.027, 0.022), (0.060, 0.006, 0.022)): q = np.hypot(b.fl.X - x, b.fl.Y - y); b.fl.H = np.where(q < R_, np.maximum(b.fl.H, b.L + 7 * MM), b.fl.H); b.wet = np.where(q < R_ * 0.96, np.maximum(b.wet, b.L + 0.5 * MM), b.wet)
    G = [[] for _ in stick]
    for i, (x, y, h) in enumerate([(6, 34, 62), (14, 38, 50), (0, 42, 78), (10, 46, 58), (20, 30, 40)]): R, p = rest(b.fl, x * MM, y * MM, h * D2R, 0.040, 1.9 * MM); G[i % 3].append((R, p, 1.0)); b.fl.lay(stick[i % 3]['S'][0] @ R.T * 0 + p)
    [D.again(q, t, '') for q, t in zip(stick, G) if t]; onions(b, '', 46, (4, 6), 9.5); onions(b, '', 9, (-6, -30), 26); b.soup()
    # half: the soup stands lower, a slice, half an egg, a sheet of nori gone soft
    N = bundle(r, (4, -14), 14, 104, 44, 24, 13, 0.25) + bundle(r, (-10, 4), -30, 92, 34, 16, 15, -0.2); b = Bowl(D, P, r, M, '_b', 0.048, N, (2, -8, 58, 5.5), 2); laver(b, '_b', [(30, 44, -30, 58, 56, 34, 6)]); slices(b, '_b', [(-34, 16, 60, 3, 35)]); D.again(half2, [(euler(-7 * D2R, 6 * D2R, 40 * D2R), (0.036, -0.020, b.L + 7.0 * MM), 1.0)], '_b', dark=0.6); q = np.hypot(b.fl.X - 0.036, b.fl.Y + 0.020); b.wet = np.where(q < 0.021, np.maximum(b.wet, b.L + 0.5 * MM), b.wet); onions(b, '_b', 26, (-2, 2), 26); b.soup(drops=110)
    # finished: a sip of soup, two noodles, rings of onion that stuck to the bowl, the line the soup left
    N = bundle(r, (6, 4), 20, 44, 14, 3, 23, 0.5); b = Bowl(D, P, r, M, '_c', 0.0205, N, (0, 0, 24, 5.2), 3); onions(b, '_c', 7, (0, 0), 20); b.soup(drops=60); fm = filmy('broth', '#c08a4a', '#e2c08c', '#ebe5d8', 0.12); q = P.P; n_ = 220; V, F = lathe(q[::-1], n_); z = V[:, 2]; a = np.arctan2(V[:, 1], V[:, 0]); q3 = np.stack([np.cos(a) * 3, np.sin(a) * 3, z / 0.009], 1); th = 0.75 * np.exp(-((z - L0 - 0.0012 * noise(q3 * [1, 1, 0], 1, 3)) / 0.0016) ** 2) * (0.6 + 0.7 * noise(q3 * [2, 2, 0], 1, 4)) + 0.55 * np.exp(-((z - 0.049 - 0.002 * noise(q3 * [1, 1, 0], 1, 5)) / 0.0014) ** 2) + 0.9 * smooth(0.42, 0.62, noise(q3 * [2.2, 2.2, 0.35], 1, 7)) * smooth(0.066, 0.055, z) + 0.7 * smooth(0.027, 0.021, z); k = th > 0.10; S = part(V + normals(V, F) * 0.00025, F, k, True); P.film(D.hi('film_c', S[:2], fm, stages='_c', th=np.clip(th[S[2]], 0, 1)), '_c')
    # what the sticks lift: noodles hung over them, wet
    L = []
    for i in range(16): t = np.linspace(-1, 1, 60); y = (i / 15 - 0.5) * 17 + r.normal(0, 0.8); d1, d2 = r.uniform(58, 92), r.uniform(50, 88); w = 3.6 + 1.5 * (i % 3); x = np.where(np.abs(t) < 0.12, w * np.sin(t / 0.12 * math.pi / 2), np.sign(t) * w) + 2.2 * noise(xyz(t * 3 + i * 4, 0), 1, 3) * np.abs(t); z = np.where(np.abs(t) < 0.12, 2.6 * np.cos(t / 0.12 * math.pi / 2), -np.where(t < 0, d1, d2) * (np.abs(t) - 0.12) / 0.88); L.append(arc(np.stack([x * (1 - 0.35 * np.abs(t)), y * (1 - 0.30 * np.abs(t)) + 1.4 * np.sin(t * 9 + i), z], 1) * MM, 3))
    o = D.hi('lift', merge(*[tube(q, 0.98 * MM, 8) for q in L])[:2], M['noodle'], stages='_bite'); D.lo('lift', melt(merge(*[tube(q, 1.15 * MM, 7) for q in L])[:2], 0.0015, 2, 760), src=o, stages='_bite', back=True, out=1.8, deep=4)
    D.meta = dict(eat='sticks', plate=0.103, steam=[0, 0, 0.08], level=[L0, 0.048, 0.021]); return D
