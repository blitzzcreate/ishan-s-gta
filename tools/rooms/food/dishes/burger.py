# A cheeseburger in a glazed bun with chips and a pot of ketchup.
from larder import *; from wares import *

def bunny(name='bun'):      # the bun: brown and shiny on top, pale where it was cut; brd: how browned
    s = Surf(name); b = s.attr('brd'); n = s.noise(16, 4); m = s.noise(1.1, 3, seed=2); k = b + (n - 0.5) * 0.34 + (m - 0.5) * 0.06; return s.out(s.ramp(k, (0.08, '#f3dcab'), (0.3, '#e6b66c'), (0.52, '#cf8a3e'), (0.75, '#aa5f24'), (1.0, '#7a3c14')), s.mix_f(0.62, 0.27, k.step(0.25, 0.7)) + m * 0.08, bump=m * 0.07 * 1.0 + s.noise(5, 3, seed=5) * 0.12, sss=0.35, depth=1.5, tint=(1, 0.66, 0.34), coat=k.step(0.4, 0.8) * 0.35, coat_rough=0.2)
def beefy(name='patty', inside=False):
    s = Surf(name); g = s.cells(2.9, 'F1', s.warp(1.4, 3.5)); n = s.noise(4, 5, 0.65); m = s.noise(1.0, 3, seed=3)
    if inside: c = s.mix(s.ramp(n * 0.6 + g * 0.5, (0.3, '#7a4a36'), (0.55, '#96604a'), (0.8, '#b17c62')), '#c9a183', m.step(0.62, 0.72) * 0.7); return s.out(c, 0.38, bump=-g * 1.0 + m * 0.3, sss=0.35, depth=1.5, tint=(1, 0.45, 0.3), coat=0.25, coat_rough=0.15)
    c = s.ramp(n * 0.7 + (1 - g) * 0.35, (0.32, '#2a140c'), (0.5, '#4d2919'), (0.7, '#74442a'), (0.88, '#96603a')); return s.out(c, 0.36 + m * 0.22, bump=-g * 1.1 + m * 0.4 + n * 0.5, sss=0.15, depth=1.0, tint=(1, 0.4, 0.25), coat=0.35, coat_rough=0.16)
def seedy(name='sesame'): s = Surf(name); return s.out(s.mix('#f3e3bd', '#e0c085', s.attr('rnd').step(0.3, 1)), 0.4, sss=0.4, depth=0.8, tint=(1, 0.8, 0.5))
class Burger:      # built round its own middle, its foot at z = 0; add(d, ...) puts it into a dish
    def __init__(b, seed=3): b.r = rng(seed); b.seed = seed
    def add(b, d, at, st, mats, cut=None, turn=0.0):
        r, at = rng(b.seed), np.asarray(at, float); Rz = euler(0, 0, turn * D2R); mv = lambda S: (S[0] @ Rz.T + at, S[1]); body, leaves = [], []; bun, inside, meat, meat2, ched, seeds, green_, tom, oni, pick, sau = mats; loc = lambda P: (P - at) @ Rz
        def put_(name, S, m, ins=None, **a): o = d.hi(name + st, mv(S), m, stages=st, **a); (carve(o, cut, ins or m) if cut else None); body.append(o); return o
        V, F = dome([[0, 0], [44, 0], [50, 1.6], [53.5, 7], [52.5, 14], [49, 18.4], [44, 19.2], [0, 19.5]], 4); put_('heel', (V, F), bun, inside, brd=np.clip(0.42 + 0.35 * smooth(0.012, 0.0, V[:, 2]) - 0.6 * smooth(0.0165, 0.0190, V[:, 2]) + 0.12 * noise(V, 20 * MM, 7), 0, 1))
        # lettuce, under and over the meat
        for i, (h, z, l, w, tilt) in enumerate([(200, 19.5, 74, 92, -7), (300, 20.5, 72, 88, -6), (75, 20, 74, 90, -8), (250, 47, 70, 86, -10), (20, 48, 72, 84, -8)]):
            def at_(n, us=None): S = frill(l, w, 11 + i, n, 0.85, 0.4 if us is None else 0, 0.8, 0.05, us); return put((S[0] + [0, l * 0.5 * MM - 0.010, 0], S[1]), (0, 0, z * MM), tilt, 0, h - 90), S[2]
            (S, a), (s, _) = at_((60, 130)), at_((5, 27), (0.5, 0.7, 0.82, 0.92, 1.0)); o = d.hi('leaf%s%d' % (st, i), mv(S), green_, stages=st, **a); s = mv(s)
            if cut: carve(o, cut); s = compact(s[0], s[1][~inside_of(cut, s[0][s[1]].mean(1))])
            leaves.append((o, s))
        # meat
        V, F = lathe(arc([[0, 0], [48, 0.2], [55, 3], [57.5, 9], [55.5, 15], [48, 18.2], [0, 19]], 10) * MM, 260); a = np.arctan2(V[:, 1], V[:, 0]); V[:, :2] *= (1 + 0.045 * noise(xyz(np.cos(a) * 2, np.sin(a) * 2, 5), 1, 9) + 0.02 * noise(xyz(np.cos(a) * 6, np.sin(a) * 6, 5), 1, 10))[:, None]; f1, f2, _ = cells(V, 5.2 * MM, 3); V = swell(V, F, (0.95 * smooth(0, 2.2 * MM, f2 - f1) - 1.0 + 0.9 * fbm(V, 9 * MM, 4, seed=5)) * MM); put_('patty', (V + [0, 0, 0.0245], F), meat, meat2)
        # cheese: a slice that has begun to run; its corners hang down
        g = np.linspace(-1, 1, 110); X, Y = np.meshgrid(g, g, indexing='ij'); s_ = 47.0; x, y = X * s_, Y * s_; q = np.hypot(x, y); aa = np.arctan2(y, x); Rp = 53.0 + 2.5 * noise(xyz(np.cos(aa) * 2, np.sin(aa) * 2, 0), 1, 21).reshape(q.shape); over = np.maximum(0, q - Rp); q2 = np.where(over > 0, Rp + 5.2 * (1 - np.exp(-over / 4.0)) , q); z = 44.4 - np.maximum(0, over - 1.0) * 1.15 - 1.2 * smooth(-9, 0, q - Rp) + 0.5 * noise(xyz(x, y, 0), 17, 22).reshape(q.shape); ed = np.maximum(np.abs(X), np.abs(Y)); V, F = xyz(np.cos(aa) * q2, np.sin(aa) * q2, z) * MM, grid(110, 110); V, F = thick(V, F, 2.6 * (1 - 0.65 * smooth(0.93, 1, ed.ravel())) * MM); Rc = euler(0, 0, 0.5); put_('cheese', (V @ Rc.T, F), ched)
        # tomato, onion, pickles
        for i, (x, y, R) in enumerate([(-17, 9, 36), (19, -12, 35)]): V, F, a = tomato_slice(R, 5.5, 3 + i, 110); put_('tomato%d' % i, put((V, F), (x * MM, y * MM, (54.6 + i * 2.2) * MM), 2 + i * 3, 3 - i * 7, 40 * i), tom, **a)
        for i, (x, y, R, rx) in enumerate([(-8, -14, 33, 3), (12, 10, 29, -4), (2, -4, 21, 0)]): p = np.arange(90) / 90 * TAU; P = np.stack([np.cos(p) * R, np.sin(p) * R * 0.93, 0.9 * np.sin(p * 2 + i)], 1) * MM; V, F = tube(P, 1.9 * MM, 14, closed=True); V = np.where(True, V, V); z = V[:, 2].copy(); V[:, 2] = z * 1.1; S = put((V, F), (x * MM, y * MM, (59 + i * 0.8) * MM), rx, 2, 0); q = np.hypot(V[:, 0], V[:, 1] / 0.93) / MM - R; put_('onion%d' % i, S, oni, rim=smooth(0.6, 1.7, q))
        for i, (x, y) in enumerate([(38, -28), (-36, -30), (8, -44)]): V, F, q, a = disc(15.5 * MM, 60, 0.03, i); P = V / MM; V[:, 2] = 0.55 * MM * np.sin(P[:, 0] * 1.75) * smooth(1.0, 0.9, q); k = len(V); V, F = thick(V, F, 2.8 * MM); put_('pickle%d' % i, put((V, F), (x * MM, y * MM, (49.5 + i) * MM), 7, -4, 35 * i), pick, rim=np.tile(smooth(0.86, 0.95, q), 2), mid=np.tile(smooth(0.62, 0.3, q), 2))
        # sauce that comes out at the side
        L = []
        for h in (-1.95, -1.05, -2.6, 0.2, 2.4, -0.4): m = r.uniform(0.7, 1.2); L += [(math.cos(h + k * 0.07) * (51.5 + 0.9 * k % 2), math.sin(h + k * 0.07) * (51.5 + 0.9 * k % 2), 58.5 - abs(k) * 0.5, 2.5 * m) for k in range(-3, 4)] + [(math.cos(h) * (54.0 + 0.4 * k), math.sin(h) * (54.0 + 0.4 * k), 57 - 3.0 * k, (2.3 - 0.28 * k) * m) for k in range(int(r.integers(2, 5)))]
        put_('sauce', goo(L, 2.2, 0.7), sau)
        # the lid
        V, F = dome([[0, 1.0], [42, 0.2], [50, 0.8], [55, 5.5], [56.5, 12], [54, 20.5], [46, 29.5], [33, 36.2], [17, 39.6], [0, 40.6]], 8, 260); tilt = put((V, F), (0.001, 0.001, 0.0605), 2.0, -2.4, 0); up = V[:, 2] / MM; N = normals(V, F); put_('lid', tilt, bun, inside, brd=np.clip(0.16 + 0.70 * smooth(3, 24, up) + 0.10 * noise(V, 24 * MM, 17), 0, 1))
        S = tilt[0], F; N = normals(*S); k = np.where((V[:, 2] > 0.013))[0]; P = scatter(r, 150, lambda r: V[k[r.integers(len(k))]] * [1, 1, 0], 4.6 * MM); i = np.array([k[np.argmin(((V[k][:, :2] - p[:2]) ** 2).sum(1))] for p in P]); n = N[i]; t = unit(np.cross(n, r.normal(size=n.shape))); R = np.stack([t, np.cross(n, t), n], 2); keep = r.random(len(i)) < 0.92; V2, F2, I = many(sesame(), R[keep], S[0][i][keep] + n[keep] * 0.25 * MM, r.uniform(0.85, 1.12, keep.sum())); o = d.hi('sesame' + st, mv((V2, F2)), seeds, stages=st, rnd=r.random(keep.sum())[I]); body.append(o)
        if cut: w = points(o.data); gone = inside_of(cut, w); I2 = np.repeat(np.arange(keep.sum()), len(sesame()[0])); bad = np.bincount(I2, gone) > 0; V3, F3 = part(w, faces(o.data), ~bad[I2]); o.data = shape('sesame', V3, F3, seeds, rnd=np.full(len(V3), 0.4))
        return body, leaves

def surfaces():
    s = Surf('onion'); a = s.attr('rim'); oni = s.out(s.mix('#ece2e4', '#8a2f56', a), 0.22, sss=0.7, depth=2.0, tint=(1, 0.75, 0.85), coat=0.4)
    s = Surf('pickle'); a, m = s.attr('rim'), s.attr('mid'); n = s.noise(3, 3); pick = s.out(s.mix(s.mix(s.mix('#a9ab45', '#c3c26a', n), '#d6cf8c', m * n.step(0.4, 0.7)), '#5d6a1f', a), 0.2, bump=n * 0.15, sss=0.7, depth=2.0, tint=(0.8, 1, 0.3), coat=0.45)
    s = Surf('mayo'); sau = s.out('#eeb48a', 0.2, sss=0.5, depth=1.5, tint=(1, 0.7, 0.5), coat=0.3)
    return [bunny(), crumby(), beefy(), beefy('meat', True), cheddar(), seedy(), lettuce('lettuce'), sliced('tomato'), oni, pick, sau]

def make():
    D = Dish('burger', 1024, 3); r = D.r; P = Vessel(D, 'coupe', '#44484a', 0.34, weight={'': 0.13, '_b': 0.16, '_c': 0.26}, name='plate'); M = surfaces(); U = potatoes(D); B = Burger(3); z = P.z(0); at = (-0.043, -0.004, z)
    pot = Vessel(D, dict(inner=[[0, 5], [20, 5.2], [27, 9], [29.5, 20], [30.5, 30]], t=2.4, foot=[21, 1.5]), '#f1eee6', 0.14, at=(0.058, 0.066, z), weight=0.2, name='pot', n=28)
    # ketchup in the pot
    f = Floor(0.031, 90); q = np.hypot(f.X, f.Y); a = np.arctan2(f.Y, f.X); H = 0.0215 + 1.4 * MM * np.cos(a - q / 0.0052) * smooth(0.029, 0.010, q) * smooth(0.0, 0.004, q) + 0.0012 * smooth(0.01, 0, q); k = ketchup()
    for st, h in (('', 0), ('_b', -0.005), ('_c', -0.010)): S = f.sheet(H + h + (0 if not h else 2.2 * MM * noise(np.stack([f.X.ravel(), f.Y.ravel(), f.X.ravel() * 0 + h * 900], 1), 14 * MM, 3).reshape(q.shape)), q < np.interp(H + h, [0.009, 0.020, 0.030], [0.0272, 0.0293, 0.0302])); S = S[0] + [0.058, 0.066, z], S[1]; o = D.hi('ketchup' + st, S, k, stages=st); D.lo('ketchup' + st, thin(S, 90), src=o, stages=st, out=1.5, deep=4, weight=0.8, back=True)
    # whole
    body, leaves = B.add(D, at, '', M, turn=20); D.lo('burger', src=body, tris=2000, voxel=0.0016, even=2, out=2.2, deep=8, weight=1.15)
    for i, (o, s) in enumerate(leaves): D.lo('leaf%d' % i, s, src=o, out=1.8, deep=3.5, weight=0.8, back=True)
    fl = Floor(0.135, 300); fl.H = P.z(fl.X, fl.Y) + 0.0005; chips(D, r, fl, '', U, 40, about(0.062, -0.018, 0.022, 0.034), [(at[0], at[1], 0.058), (0.058, 0.066, 0.033)])
    # bitten: built once more with the bites taken out, set down with the open side to the eater; the same in the hand
    h = D.spot(); cut = bites((h[0], h[1] - 0.004), -90, 21, 4, 5, 0.78, 0.13); cut = (cut[0] + [0, 0, h[2]], cut[1]); body, leaves = B.add(D, h, '_x', M, cut, turn=20); S = melt(merge(*[(points(o.data), faces(o.data)) for o in body])[:2], 0.0016, 2, 1500); Q = [D.settle('half', body, S, h, out=2.2, deep=8, weight=1.1)] + [D.settle('halfleaf%d' % i, [o], s, h, out=2.5, deep=5, weight=0.7) for i, (o, s) in enumerate(leaves) if len(s[1])]
    for q in Q: D.again(q, [(euler(0, 0, -14 * D2R), (-0.030, -0.012, z), 1.0)], '_b'); D.again(q, [(euler(-0.10, 0, math.pi), (0, 0.020, -0.045), 1.0)], '_bite', dark=0.4)
    f2 = Floor(0.135, 300); f2.H = P.z(f2.X, f2.Y) + 0.0005; chips(D, r, f2, '_b', U, 15, about(0.064, -0.022, 0.020, 0.026), [(-0.030, -0.012, 0.058), (0.058, 0.066, 0.033)]); f3 = Floor(0.135, 300); f3.H = P.z(f3.X, f3.Y) + 0.0005; chips(D, r, f3, '_c', U, 3, about(0.050, -0.030, 0.030, 0.020), [(0.058, 0.066, 0.033)])
    # crumbs, seeds, what ran out
    s = Surf('crumb'); n = s.noise(2, 3); cm = s.out(s.ramp(n, (0.35, '#b57636'), (0.6, '#e8c27e')), 0.6); film_ = filmy('drips', '#b8431a', '#dd8a52', '#44484a', 0.25); V, F, a = smear(P, 0.075, 4, (34, 7), 0.32, 0.5, (-0.03, -0.01), 0.13, 420); P.film(D.hi('film_c', (V, F), film_, stages='_c', **a), '_c'); V, F, a = smear(P, 0.050, 6, (30, 7), 0.22, 0.5, (-0.03, -0.03), 0.13, 420); P.film(D.hi('film_b', (V, F), film_, stages='_b', **a), '_b'); host = D.L[[q['name'] for q in D.L].index('burger')]
    for st, k in (('', 5), ('_b', 16), ('_c', 34)): c = scatter(r, k, ring(0.0, 0.10), 0.004); c = c[np.hypot(c[:, 0] - 0.058, c[:, 1] - 0.066) > 0.035]; c = c[(np.hypot(c[:, 0] - at[0], c[:, 1] - at[1]) > 0.06) | (st == '_c')]; c[:, 2] = P.z(c[:, 0], c[:, 1]); s0 = r.bit_generator.state; D.hi('crumbs' + st, crumbs(r, c, (0.9, 3.6), n=4), cm, stages=st); r.bit_generator.state = s0; D.lo('crumbs' + st, crumbs(r, c, (0.9, 3.6), n=1)[:2], stages=st, borrow=host)
    for i, (x, y, k) in enumerate([(-0.052, 0.010, 90), (-0.020, -0.045, 210)]):
        def at_(n, us=None): S = frill(34, 40, 31 + i, n, 0.8, 0.4 if us is None else 0, 0.9, 0.0, us); return put(S[:2], (x, y, P.z(x, y) + 0.006), 0, 0, k), S[2]
        (S, a), (s, _) = at_((40, 80)), at_((4, 13), (0.05, 0.45, 0.78, 1.0)); o = D.hi('shred%d' % i, S, M[6], stages='_c', **a); D.lo('shred%d' % i, s, src=o, stages='_c', out=2.0, deep=4, weight=0.6, back=True)
    D.meta = dict(eat='hand', plate=0.131, grip=0.05, steam=[-0.043, 0, 0.11]); return D
