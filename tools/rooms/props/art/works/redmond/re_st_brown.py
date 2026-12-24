# The sheet with nine birds and eight animals of the woods, feathered and furred; the four panels made of them and of paths as they look from farther off, put together just as re_st_brown.js lays them; and the fifth, painted here: a boy, made up, who sits against a straight tree and reads.
import importlib.util as u, math, pathlib; q = u.spec_from_file_location('_posts', pathlib.Path(__file__).with_name('_posts.py')); T = u.module_from_spec(q); q.loader.exec_module(T)
from PIL import Image, ImageDraw
PARTS, PX = T.sheet('re_st_brown', 5), 60; PARTS['p4'] = (6.10, 3.05)      # (the fifth finer: it is looked at from close by as well)
def paint(p, part): T.bits(p, 're_st_brown', thick=0.8) if part == 'bits' else boy(p) if part == 'p4' else T.cards(p, 're_st_brown', int(part[1:]))
rgb = lambda c: tuple(int(c[i:i + 2], 16) for i in (1, 3, 5)) if isinstance(c, str) else tuple(int(v) for v in c)
def bend(P, n=7, closed=True):
    N = len(P); at = (lambda i: P[i % N]) if closed else (lambda i: P[max(0, min(N - 1, i))]); R = []
    for i in range(N if closed else N - 1):
        a, b, c, d = at(i - 1), at(i), at(i + 1), at(i + 2)
        for k in range(n): t = k / n; R.append(tuple(0.5 * (2 * b[j] + (c[j] - a[j]) * t + (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j]) * t * t + (3 * b[j] - a[j] - 3 * c[j] + d[j]) * t ** 3) for j in (0, 1)))
    return R if closed else R + [tuple(P[-1])]
# a comic in thick black contours, every surface laid in three or four flat patches: a straight tree, full of leaves up to the edge of the picture; the boy with his back against it, gray hood up, knees drawn up, a red book on them; behind them meadow and hills
def boy(p):
    z = p.w / 3.66; p.M.append((z, 0, 0, 0, z, 0)); r = p.r; J = lambda *a: r.uniform(*a); K = '#14100e'; k = p.size(); cs = lambda a: math.cos(math.radians(a)); sn = lambda a: math.sin(math.radians(a)); D = lambda: ImageDraw.Draw(p.im)
    fill = lambda P, c, soft=1: D().polygon([p.to(*q) for q in (bend(P) if soft else P)], fill=rgb(c))
    def ink(P, w=0.018, soft=1, c=K):      # a line of the brush: it swells and thins out
        Q = bend(P, 8, False) if soft and len(P) > 2 else [(P[0][0] + (P[-1][0] - P[0][0]) * i / 8, P[0][1] + (P[-1][1] - P[0][1]) * i / 8) for i in range(9)] if len(P) == 2 else P; n = len(Q); d = D()
        for i in range(n - 1):
            t = i / max(1, n - 2); g = w * (0.35 + 0.65 * math.sin(math.pi * min(1, max(0, 0.08 + 0.84 * t))) ** 0.7); a, b = p.to(*Q[i]), p.to(*Q[i + 1]); d.line((*a, *b), fill=rgb(c), width=max(1, round(g * k))); e = g * k / 2
            if e > 1: d.ellipse((b[0] - e, b[1] - e, b[0] + e, b[1] + e), fill=rgb(c))
    def edge(P, w): Q = bend(P); d = D(); d.line([p.to(*q) for q in Q + Q[:2]], fill=rgb(K), width=max(1, round(w * k)), joint='curve')
    def part(P, c, w=0.018, soft=1):
        fill(P, c, soft)
        if soft: edge(P, w)
        else: D().line([p.to(*q) for q in list(P) + list(P[:2])], fill=rgb(K), width=max(1, round(w * k)), joint='curve')
    def patches(P, L, n, a, b, turn=0, soft=1):      # patches of other tones, only within P
        keep = p.im.copy(); m = Image.new('L', p.im.size, 0); ImageDraw.Draw(m).polygon([p.to(*q) for q in (bend(P) if soft else P)], fill=255); xs, ys = [q[0] for q in P], [q[1] for q in P]
        for _ in range(n): x, y, s, t, h = J(min(xs), max(xs)), J(min(ys), max(ys)), J(a, b), turn + J(-22, 22), J(0.18, 0.42); fill([(x + s * v * cs(t) - s * h * z * sn(t), y + s * v * sn(t) + s * h * z * cs(t)) for v, z in ((-0.5, J(-0.2, 0.3)), (-0.2, 0.5), (0.2, J(0.3, 0.6)), (0.5, J(-0.2, 0.3)), (0.25, -0.5), (-0.2, J(-0.6, -0.3)))], r.choice(L))
        keep.paste(p.im, (0, 0), m); p.im.paste(keep)
    def thing(P, c, L, n, a, b, turn=0, w=0.022): fill(P, c); patches(P, L, n, a, b, turn); edge(P, w)
    # sky, clouds, hills, meadow
    p.fill('#a9e4ee')
    for x, y, s in ((2.95, 1.10, 0.30), (3.42, 1.30, 0.24)): part([(x + s * a, y + s * b) for a, b in ((-1, -0.12), (-0.8, 0.18), (-0.45, 0.20), (-0.2, 0.46), (0.25, 0.40), (0.5, 0.16), (0.9, 0.12), (1, -0.12))], '#f2f7f4', 0.012); fill([(x - s * 0.8, y - s * 0.10), (x, y + s * 0.04), (x + s * 0.8, y - s * 0.10)], '#cfe3e6', 0)
    part([(-0.1, 0.62), (0.4, 0.80), (0.9, 0.74), (1.6, 0.92), (2.3, 0.80), (3.0, 0.94), (3.8, 0.74), (3.8, 0.3), (-0.1, 0.3)], '#5f8f55', 0.014); part([(-0.1, 0.52), (0.6, 0.60), (1.5, 0.66), (2.5, 0.60), (3.2, 0.72), (3.8, 0.60), (3.8, 0.2), (-0.1, 0.2)], '#86ad45', 0.014)
    for x, y, h in ((2.72, 0.70, 0.17), (2.90, 0.72, 0.21), (3.06, 0.73, 0.16), (3.40, 0.70, 0.22), (3.55, 0.68, 0.17), (0.18, 0.62, 0.19), (0.32, 0.65, 0.15)): part([(x - h * 0.30, y), (x - h * 0.34, y + h * 0.5), (x, y + h), (x + h * 0.34, y + h * 0.5), (x + h * 0.30, y)], r.choice(['#3f6f3a', '#4d7f3c']), 0.010)
    thing([(-0.1, 0.44), (0.7, 0.50), (1.8, 0.46), (2.8, 0.52), (3.8, 0.44), (3.8, -0.1), (-0.1, -0.1)], '#c8dc22', ['#e6ee1e', '#a9c42a', '#b8d024', '#8fb02c', '#f2f43a'], 90, 0.20, 0.70, 0, 0.014)
    for _ in range(46): x, y = J(0, 3.66), J(0.02, 0.40); [ink([(x, y), (x + a * 0.5, y + 0.05), (x + a, y + 0.085)], 0.008) for a in (-0.03, 0.0, 0.03)]
    for _ in range(16): x, y = J(0, 3.66), J(0.04, 0.38); [fill([(x + 0.020 * cs(a), y + 0.016 * sn(a)), (x + 0.030 * cs(a + 25), y + 0.022 * sn(a + 25)), (x + 0.020 * cs(a + 50), y + 0.016 * sn(a + 50)), (x, y)], '#f6f4ec', 0) for a in range(0, 360, 72)]; fill([(x - 0.009, y), (x, y - 0.009), (x + 0.009, y), (x, y + 0.009)], '#e8a020', 0)
    # the shade under the tree, the trunk with its roots
    fill([(0.20, 0.16), (0.9, 0.05), (2.1, 0.06), (3.05, 0.17), (2.6, 0.30), (1.3, 0.34), (0.5, 0.28)], '#6f8a26')
    thing([(0.30, 0.10), (0.62, 0.24), (0.78, 0.46), (0.82, 0.90), (0.80, 1.40), (0.74, 1.95), (1.44, 1.95), (1.36, 1.40), (1.37, 0.90), (1.42, 0.46), (1.60, 0.22), (1.92, 0.08), (1.45, 0.13), (1.15, 0.05), (0.80, 0.12)], '#6b4f22', ['#8a6a2e', '#4d3a1c', '#5f461e', '#7d8a26', '#96a02c', '#a56a30', '#3a2c18'], 150, 0.10, 0.34, 88, 0.034)
    for x in (0.90, 0.99, 1.08, 1.17, 1.27): Q = [(x + 0.020 * math.sin(y * 9 + x * 20) + (x - 1.08) * 0.30 * max(0, 0.6 - y), y) for y in [0.16 + i * 0.12 for i in range(16)]]; a, b = r.randint(0, 4), r.randint(9, 15); ink(Q[a:b], 0.017); ink([(q[0] + 0.035, q[1]) for q in Q[a + 2:b - 3]], 0.009)
    part([(1.00, 1.00), (1.05, 1.09), (1.14, 1.08), (1.17, 0.99), (1.11, 0.92), (1.03, 0.93)], '#2e2216', 0.014)      # a knothole
    # straight boughs that go up into the leaves, and the leaves: far ones dark, near ones light
    for P, w in (([(0.86, 1.30), (0.52, 1.58), (0.20, 1.80)], 0.11), ([(1.32, 1.26), (1.78, 1.54), (2.30, 1.76)], 0.12), ([(1.36, 1.45), (1.62, 1.72), (1.72, 1.95)], 0.09)): A = bend(P, 6, False); n = len(A); L = [(x, y + w * (0.62 - 0.4 * i / n)) for i, (x, y) in enumerate(A)] + [(x, y - w * (0.62 - 0.4 * i / n)) for i, (x, y) in reversed(list(enumerate(A)))]; part(L, '#6b4f22', 0.020, 0)
    low = lambda x: 1.40 + 0.17 * math.sin(x * 2.6 + 0.6) * (0.5 + 0.5 * math.cos((x - 1.1) * 1.3)) + 0.10 * abs(x - 1.1) - (0.10 if x < 0.5 else 0)
    part([(-0.1, 1.95), (-0.1, low(0) + 0.05)] + [(0.2 * j, low(0.2 * j) + 0.05 + 0.05 * (j % 2)) for j in range(1, 15)] + [(3.05, 1.66), (3.2, 1.95)], '#2f5a26', 0.014)
    def leaf(x, y, a, L, c): h = L * 0.27; q = lambda u, v: (x + u * cs(a) - v * sn(a), y + u * sn(a) + v * cs(a)); part([q(0, 0), q(L * 0.30, h * 0.9), q(L * 0.65, h * 0.75), q(L, 0), q(L * 0.65, -h * 0.75), q(L * 0.30, -h * 0.9)], c, 0.0095); fill([q(L * 0.12, h * 0.10), q(L * 0.35, h * 0.62), q(L * 0.75, h * 0.32), q(L * 0.86, 0.0)], tuple(min(255, int(v * 1.22 + 10)) for v in rgb(c)), 0); ink([q(0, 0), q(L * 0.9, 0)], 0.0055)
    LV = [(x, J(low(x) - 0.02, 1.95)) for x in (J(-0.1, 3.25) for _ in range(330))]
    for x, y in sorted(LV, key=lambda q: -q[1] + J(-0.12, 0.12)): leaf(x, y, J(-150, -30) if r.random() < 0.72 else J(-40, 40) + (180 if r.random() < 0.5 else 0), J(0.12, 0.19), r.choice(['#4f8a2a', '#6fa52e', '#8fbf34', '#b5cf3a', '#3f7a2c', '#7fae30', '#d6c83a']))
    for x, y in ((0.36, 1.48), (0.62, 1.72), (1.66, 1.50), (2.04, 1.63), (2.52, 1.66), (1.95, 1.80), (2.86, 1.76), (0.16, 1.70)): part([(x + 0.052 * cs(a), y + 0.050 * sn(a)) for a in range(0, 360, 45)], '#c8321f', 0.013); fill([(x - 0.030, y + 0.010), (x - 0.010, y + 0.032), (x + 0.006, y + 0.026), (x - 0.016, y + 0.004)], '#ee7a5a'); ink([(x, y + 0.045), (x + 0.012, y + 0.085)], 0.010)      # red apples
    for x, y, a in ((2.40, 1.18, -60), (2.95, 0.62, -20), (0.42, 0.98, -110), (3.30, 0.90, -80), (0.36, 0.20, 160)): leaf(x, y, a, 0.13, r.choice(['#b5cf3a', '#d6c83a', '#7fae30']))
    # the boy, seen from the side; he looks down into his book
    SK, SD, SL = '#7a4a2e', '#55301e', '#9a6440'; H1, H2, H3 = '#8b9096', '#62676f', '#b2b6ba'; J1, J2, J3 = '#39507e', '#273a60', '#5470a2'
    part([(1.92, 0.30), (2.22, 0.34), (2.52, 0.29), (2.74, 0.21), (2.76, 0.12), (2.50, 0.13), (2.20, 0.13), (1.86, 0.12)], J2, 0.020); part([(2.70, 0.24), (2.82, 0.30), (2.90, 0.31), (2.94, 0.22), (2.92, 0.10), (2.76, 0.09), (2.70, 0.14)], '#c9422c', 0.018); fill([(2.88, 0.31), (2.96, 0.30), (2.97, 0.10), (2.90, 0.09)], '#f4f1e8', 0); ink([(2.895, 0.305), (2.91, 0.20), (2.905, 0.095)], 0.010)      # the far leg, stretched out
    part([(1.44, 0.22), (1.46, 0.40), (1.62, 0.44), (1.92, 0.40), (1.98, 0.24), (1.90, 0.12), (1.52, 0.11)], J1, 0.020)      # the seat
    thing([(1.38, 0.30), (1.36, 0.60), (1.40, 0.88), (1.50, 1.02), (1.66, 1.02), (1.80, 0.90), (1.86, 0.70), (1.84, 0.46), (1.78, 0.30), (1.60, 0.24)], H1, [H2, H2, H3], 14, 0.14, 0.34, 70, 0.024); [ink(q, 0.011) for q in ([(1.46, 0.40), (1.54, 0.46), (1.66, 0.45)], [(1.44, 0.54), (1.52, 0.60)], [(1.72, 0.36), (1.77, 0.44)])]
    thing([(1.60, 0.42), (1.84, 0.62), (2.06, 0.86), (2.20, 0.90), (2.28, 0.82), (2.22, 0.66), (1.98, 0.40), (1.80, 0.20), (1.62, 0.22)], J1, [J3, J2], 9, 0.12, 0.28, 45); thing([(2.08, 0.80), (2.20, 0.90), (2.29, 0.82), (2.30, 0.60), (2.32, 0.24), (2.16, 0.22), (2.12, 0.50)], J1, [J2, J1], 5, 0.10, 0.22, 85); [ink(q, 0.011) for q in ([(2.14, 0.72), (2.20, 0.68), (2.27, 0.71)], [(2.17, 0.34), (2.24, 0.32), (2.31, 0.35)], [(1.96, 0.62), (2.05, 0.60)])]; ink([(2.15, 0.265), (2.24, 0.255), (2.325, 0.27)], 0.014)
    part([(2.13, 0.23), (2.33, 0.24), (2.44, 0.19), (2.54, 0.15), (2.55, 0.08), (2.14, 0.07), (2.11, 0.14)], '#c9422c', 0.020); fill([(2.12, 0.105), (2.55, 0.11), (2.56, 0.065), (2.13, 0.055)], '#f4f1e8', 0); ink([(2.12, 0.055), (2.34, 0.050), (2.56, 0.062)], 0.016); ink([(2.12, 0.110), (2.55, 0.115)], 0.008); [ink([(2.33 + i * 0.045, 0.225 - i * 0.018), (2.36 + i * 0.045, 0.185 - i * 0.012)], 0.010, c='#f4f1e8') for i in range(3)]
    # the book on his knees: red cover, white leaves
    part([(2.02, 0.92), (2.12, 1.12), (2.40, 1.20), (2.44, 1.17), (2.20, 0.90)], '#a82a20', 0.018, 0); part([(2.05, 0.94), (2.13, 1.085), (2.37, 1.165), (2.20, 0.925)], '#f4f0e2', 0.010, 0); part([(1.92, 1.10), (2.03, 0.93), (2.20, 0.915), (2.11, 1.075)], '#f7f4e8', 0.012, 0); [ink([(1.965 + i * 0.022, 1.070 - i * 0.030), (2.085 + i * 0.020, 1.052 - i * 0.030)], 0.0055, c='#8a8478') for i in range(4)]; [ink([(2.10 + i * 0.035, 0.965 + i * 0.030), (2.16 + i * 0.045, 1.065 + i * 0.022)], 0.0055, c='#8a8478') for i in range(4)]
    # neck, face from the side, bent a little; hood round it
    part([(1.60, 0.98), (1.58, 1.10), (1.76, 1.14), (1.80, 1.02), (1.74, 0.94)], SD, 0.014)
    FC = [(1.62, 1.36), (1.72, 1.415), (1.815, 1.385), (1.850, 1.315), (1.846, 1.268), (1.885, 1.205), (1.858, 1.182), (1.868, 1.155), (1.846, 1.138), (1.858, 1.112), (1.838, 1.075), (1.775, 1.045), (1.68, 1.07), (1.60, 1.18)]; fill(FC, SK); fill([(1.62, 1.33), (1.70, 1.28), (1.70, 1.12), (1.76, 1.055), (1.66, 1.07), (1.60, 1.18)], SD); fill([(1.795, 1.235), (1.83, 1.245), (1.838, 1.19), (1.80, 1.17)], SL); edge(FC, 0.016)
    ink([(1.775, 1.300), (1.812, 1.312), (1.846, 1.296)], 0.017); ink([(1.786, 1.258), (1.815, 1.246), (1.842, 1.252)], 0.013); ink([(1.800, 1.243), (1.822, 1.236)], 0.007); ink([(1.845, 1.185), (1.862, 1.180)], 0.009); ink([(1.812, 1.137), (1.850, 1.137)], 0.009); fill([(1.60, 1.36), (1.70, 1.42), (1.80, 1.40), (1.77, 1.355), (1.70, 1.33), (1.655, 1.27)], '#1d1614')
    thing([(1.44, 0.98), (1.39, 1.14), (1.41, 1.32), (1.50, 1.45), (1.64, 1.505), (1.77, 1.475), (1.83, 1.405), (1.79, 1.385), (1.72, 1.395), (1.665, 1.335), (1.645, 1.22), (1.665, 1.10), (1.72, 1.015), (1.70, 0.945), (1.56, 0.93)], H1, [H2, H2, H3], 12, 0.12, 0.30, 80, 0.024); [ink(q, 0.012) for q in ([(1.79, 1.425), (1.70, 1.440), (1.625, 1.365), (1.605, 1.22), (1.625, 1.08), (1.675, 0.985)], [(1.45, 1.10), (1.50, 1.03), (1.58, 0.985)], [(1.46, 1.30), (1.50, 1.38)])]; ink([(1.705, 0.985), (1.735, 0.88), (1.725, 0.78)], 0.012, c='#f0eee6'); ink([(1.665, 0.975), (1.675, 0.86)], 0.012, c='#f0eee6')
    # the arm over his knee, the hand on the book
    thing([(1.48, 0.84), (1.55, 0.94), (1.66, 0.91), (1.74, 0.78), (1.80, 0.76), (1.965, 0.985), (2.045, 0.925), (1.88, 0.66), (1.78, 0.585), (1.66, 0.61), (1.55, 0.70)], H1, [H2, H3], 6, 0.10, 0.22, 40); ink([(1.945, 0.935), (1.985, 0.915), (2.02, 0.880)], 0.013); [ink(q, 0.010) for q in ([(1.70, 0.68), (1.76, 0.71)], [(1.66, 0.74), (1.72, 0.73)])]
    part([(1.965, 0.985), (2.005, 1.045), (2.045, 1.085), (2.075, 1.075), (2.070, 1.030), (2.110, 1.020), (2.125, 0.985), (2.095, 0.950), (2.045, 0.925)], SK, 0.014); [ink(q, 0.008) for q in ([(2.040, 1.030), (2.075, 1.010)], [(2.045, 0.995), (2.090, 0.980)])]
    # his bag in the grass
    thing([(0.42, 0.12), (0.40, 0.34), (0.47, 0.50), (0.60, 0.54), (0.72, 0.47), (0.76, 0.32), (0.75, 0.11), (0.58, 0.08)], '#c98a2c', ['#a56a1e', '#e0a848'], 8, 0.10, 0.24, 80); part([(0.47, 0.14), (0.47, 0.29), (0.70, 0.29), (0.70, 0.13)], '#b87824', 0.014); ink([(0.53, 0.54), (0.59, 0.60), (0.65, 0.535)], 0.016); ink([(0.43, 0.37), (0.59, 0.41), (0.755, 0.36)], 0.011); p.M.pop()
