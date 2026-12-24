# Cut and torn paper on linen; every piece lies a little above the ground, with a thin torn edge and a soft shadow. The large cabinet: half a sun at the foot in rings, its rays long leaves that bend as they climb, over the edges and up to the lid, behind them hills in layers with patterns cut into them, folded birds. The small one: what lies under a garden, layers of soil, five thin lines that run through them like the lines of a song, seeds on the lines, bulbs, roots, a worm, an old snail in the stone; above the ground a shoot, and on it a folded bird that sings. All our own.
import importlib.util as iu, math, pathlib
_s = iu.spec_from_file_location('brushes', pathlib.Path(__file__).with_name('_brushes.py')); B = iu.module_from_spec(_s); _s.loader.exec_module(B)
PARTS, PX = {'big': B.sheet_size(B.BIG), 'small': B.sheet_size(B.LITTLE)}, 164
C, S, R = math.cos, math.sin, math.radians; W = 2 * (1.15 + 0.68)
BLACK, OLIVE, CORAL, ORANGE, SAND, GRAY, BLUE, CREAM = '#1f2126', '#5a5a30', '#cc4032', '#e08a2c', '#c8a878', '#8ca098', '#4a66ac', '#efe6d2'
def cut(q, P, c, soft=1, lift=0.0030, torn=0.45, n=6, grain=0.035):
    with q.turned(lift * 0.9, -lift * 1.4): q.shape(P, '#2e2114', soft=soft, much=0.32, n=n)
    q.mottle(P, [B.mix(c, '#000000', 0.14), c, B.mix(c, '#ffffff', 0.09)], grain, soft=soft, n=n); Q = B.curve(P, n, True) if soft else list(P)
    if torn: q.line(Q + [Q[0]], 0.0018, B.mix(c, '#fff4e0', torn), soft=0, much=0.6)
def threads(q, much): q.tone(q.field(0.0070, 81, 1, 0.12) + q.field(0.12, 82, 1, 0.0070), much)
def linen(q, ground, seed): q.fill(ground); q.cloudy([ground, B.mix(ground, '#a08a64', 0.22), B.mix(ground, '#ffffff', 0.18)], 0.3, seed, 0.4, much=0.8)
def crane(q, x, y, s, turn, c, flip=False):      # a bird of folded paper: flat facets, each catches the light in its own way
    F = [([(-0.10, 0.12), (0.18, 0.10), (-0.30, 0.98)], -0.34), ([(-0.10, 0.12), (0.04, 0.11), (-0.30, 0.98)], -0.20), ([(-1.02, 0.30), (-0.26, -0.02), (-0.12, 0.20)], 0.02), ([(-1.02, 0.30), (-0.26, -0.02), (-0.20, 0.08)], -0.22), ([(-0.32, 0.0), (0.32, -0.02), (0.0, -0.32)], -0.30), ([(-0.32, 0.0), (0.32, -0.02), (0.03, 0.26)], 0.04), ([(0.14, -0.13), (0.36, 0.02), (0.80, 0.46)], -0.12), ([(0.24, -0.06), (0.36, 0.02), (0.80, 0.46)], 0.16), ([(0.80, 0.46), (0.69, 0.33), (1.06, 0.30)], 0.02), ([(-0.18, 0.05), (0.24, 0.02), (0.30, 1.10)], 0.22), ([(0.04, 0.035), (0.24, 0.02), (0.30, 1.10)], -0.02)]
    with q.placed(0, 0, x, y, turn, s, flip):
        with q.turned(0.05, -0.09): [q.shape(P, '#2e2114', much=0.26) for P, _ in F]
        for P, t in F: k = B.mix(c, '#ffffff', t * 1.6) if t > 0 else B.mix(c, '#241a18', -t); q.mottle(P, [B.mix(k, '#000000', 0.06), k, B.mix(k, '#ffffff', 0.08)], 0.25, soft=0); q.line(P + [P[0]], 0.0016 / s, B.mix(k, '#fffaf0', 0.55), soft=0, much=0.8)
def ray(q, a, l, w, c, bend, r0=0.37, rib=None, O=(0.46, -0.03), mark=None):      # a ray: a long leaf from the rim of the sun, bent the more the farther it goes
    n = 26; L = []; x, y = O[0] + r0 * C(R(a)), O[1] + r0 * S(R(a)); g = a
    for i in range(n + 1): L.append((x, y, g)); x += C(R(g)) * l / n; y += S(R(g)) * l / n; g += bend * (0.35 + 1.3 * i / n) / n
    f = lambda t: w / 2 * (0.16 + S(math.pi * min(1, t ** 0.80)) ** 0.9) * (1 - t ** 9); up = [(u - S(R(h)) * f(i / n), v + C(R(h)) * f(i / n)) for i, (u, v, h) in enumerate(L)]; low = [(u + S(R(h)) * f(i / n), v - C(R(h)) * f(i / n)) for i, (u, v, h) in enumerate(L)]; P = up + low[::-1]; rib = rib or B.mix(c, '#fff0d0', 0.55)
    for ox in (0, W, -W):
        if max(p[0] for p in P) + ox < -0.72 or min(p[0] for p in P) + ox > 3.0: continue
        with q.turned(ox, 0):
            cut(q, P, c, soft=0); q.line([(u, v) for u, v, _ in L[1:-3]], (0.0075, 0.0025), rib, soft=0)
            if mark == 'veins':
                for i in range(3, n - 4, 2): u, v, h = L[i]; [q.line([(u, v), (u + C(R(h + d * 38)) * f(i / n) * 1.25, v + S(R(h + d * 38)) * f(i / n) * 1.25)], (0.0042, 0.0018), rib, soft=0, much=0.85) for d in (-1, 1)]
            elif mark == 'dots': [q.disk(L[i][0] - S(R(L[i][2])) * f(i / n) * 0.5 * d, L[i][1] + C(R(L[i][2])) * f(i / n) * 0.5 * d, 0.0062, rib) for i in range(3, n - 4, 2) for d in (-1, 1)]
            elif mark == 'half': cut(q, [(u, v) for u, v, _ in L] + low[::-1], B.mix(c, '#000000', 0.24), soft=0, lift=0.0012, torn=0.2)
def hill(q, y0, amp, k, ph, c, mark=None, x0=-0.75, x1=3.02):      # one layer of torn paper, its edge a hill
    r = q.r; f = lambda x: y0 + amp * (S(2 * math.pi * k * x / W + ph) + 0.45 * S(2 * math.pi * (2 * k + 1) * x / W + ph * 1.7)); X = [x0 + (x1 - x0) * i / 150 for i in range(151)]; P = [(x, f(x) + r.gauss(0, 0.0022)) for x in X] + [(x1, -0.1), (x0, -0.1)]; cut(q, P, c, soft=0, lift=0.0055, torn=0.7, grain=0.07); q.line([(x, f(x) - 0.004 + r.gauss(0, 0.0015)) for x in X], 0.0050, B.mix(c, '#fff6e6', 0.75), soft=0, much=0.8)
    if mark == 'dots': [q.shape(B.ring(x + (0.03 if j % 2 else 0), f(x) - 0.045 - 0.045 * j, 0.0085, None, 0, 10), B.mix(c, '#fff0d8', 0.55)) for j in range(9) for x in [x0 + 0.06 * i for i in range(63)] if f(x) - 0.045 - 0.045 * j > 0.01]
    elif mark == 'rows': [q.line([(x, f(x) - 0.030 - 0.026 * j) for x in X], 0.0055, B.mix(c, '#1a1410' if j % 2 else '#fff0d8', 0.42), soft=0, much=0.8) for j in range(16)]
    elif mark == 'grass':
        for _ in range(420): x = r.uniform(x0, x1); d = r.uniform(0.02, 0.30); y = f(x) - d; q.line([(x, y), (x + r.gauss(0, 0.006), y + 0.026)], (0.0055, 0.0015), B.mix(c, '#fff0d8', 0.45), soft=0, much=0.8)
def big(q):
    r = q.r; linen(q, '#dfd6c2', 1)
    for x, y, a in ((0.95, 1.20, 0.30), (1.90, 1.05, 0.34), (2.80, 1.25, 0.26), (-0.42, 1.15, 0.28), (0.36, 2.02, 0.28)): q.disk(x, y, a, '#ece5d4', much=0.6)
    threads(q, 0.050)
    hill(q, 0.560, 0.075, 2, 0.4, '#cdb48a', 'rows'); hill(q, 0.430, 0.070, 3, 2.1, '#a8895a', 'dots'); hill(q, 0.300, 0.065, 2, 3.9, '#7a7a4a', 'grass')
    # the rays first, the long ones below
    for a, l, w, c, b, m in ((90, 1.72, 0.125, BLACK, -16, 'veins'), (64, 1.95, 0.120, OLIVE, 30, None), (116, 1.80, 0.120, CORAL, -34, 'half'), (42, 1.90, 0.115, CORAL, 62, 'half'), (138, 1.85, 0.115, OLIVE, -66, 'veins'), (24, 1.95, 0.110, BLACK, 70, 'veins'), (156, 1.95, 0.110, BLACK, -72, None), (11, 2.05, 0.100, ORANGE, 58, 'dots'), (169, 2.00, 0.100, ORANGE, -60, 'dots'), (77, 1.12, 0.105, ORANGE, 26, 'dots'), (103, 1.02, 0.105, GRAY, -30, None), (53, 1.18, 0.100, GRAY, 46, 'veins'), (127, 1.20, 0.100, SAND, -50, 'dots'), (33, 0.92, 0.090, SAND, 40, None), (147, 0.95, 0.090, ORANGE, -44, 'half'), (17, 0.86, 0.080, CORAL, 34, None), (163, 0.88, 0.080, GRAY, -36, 'veins')): ray(q, a + r.uniform(-1.5, 1.5), l, w, c, b, mark=m)
    # the sun: half rings with cuts in them
    O = (0.46, -0.03); half = lambda k: [(O[0] + k * C(R(a)), O[1] + k * S(R(a))) for a in range(-6, 187, 6)]
    for k, c in ((0.392, CREAM), (0.352, CORAL), (0.288, ORANGE), (0.226, '#e8b04a'), (0.160, CORAL), (0.098, CREAM), (0.055, BLACK)): cut(q, half(k), c, soft=0, lift=0.0040)
    for i in range(19): a = 4 + i * 9.6; cut(q, [(O[0] + k * C(R(a + d)), O[1] + k * S(R(a + d))) for k, d in ((0.300, -2.4), (0.342, 0), (0.300, 2.4))], CREAM, soft=0, lift=0.0010, torn=0)
    for i in range(14): a = 6 + i * 12.9; q.shape(B.ring(O[0] + 0.257 * C(R(a)), O[1] + 0.257 * S(R(a)), 0.0115, None, 0, 12), CORAL)
    for i in range(11): a = 8 + i * 16.4; q.line([(O[0] + 0.172 * C(R(a)), O[1] + 0.172 * S(R(a))), (O[0] + 0.215 * C(R(a)), O[1] + 0.215 * S(R(a)))], 0.0085, CORAL, soft=0)
    hill(q, 0.085, 0.030, 5, 1.0, BLACK)
    for _ in range(60): x = r.uniform(-0.7, 2.96); a = r.gauss(90, 22); l = r.uniform(0.05, 0.13); cut(q, [(x - 0.008, 0.05), (x + l * 0.5 * C(R(a)) - 0.007, 0.05 + l * 0.5 * S(R(a))), (x + l * C(R(a)), 0.05 + l * S(R(a))), (x + l * 0.5 * C(R(a)) + 0.007, 0.05 + l * 0.5 * S(R(a))), (x + 0.008, 0.05)], BLACK, soft=0, torn=0.15, lift=0.0012)
    for x, y, s, t, c, f in ((0.225, 1.215, 0.120, 12, BLUE, False), (0.900, 1.330, 0.105, 24, CORAL, True), (0.960, 0.900, 0.090, -8, '#b8c8d8', False), (0.300, 1.905, 0.115, 30, CORAL, True), (0.90, 2.12, 0.10, -20, BLUE, False), (1.50, 1.20, 0.115, 10, BLUE, False), (1.98, 1.32, 0.105, 18, CORAL, True), (2.42, 1.06, 0.120, 6, CORAL, False), (2.82, 1.30, 0.095, 20, '#b8c8d8', False), (-0.36, 1.28, 0.110, -6, BLUE, True)): crane(q, x, y, s, t, c, f)
def little(q):
    r = q.r; linen(q, '#d8c294', 2); q.disk(0.52, 1.02, 0.22, '#e8dab2', much=0.6); q.disk(1.30, 1.00, 0.24, '#e8dab2', much=0.5); threads(q, 0.032)
    cut(q, B.ring(0.145, 1.085, 0.108, None, 0, 40), CORAL, soft=0); cut(q, B.ring(0.145, 1.085, 0.082, None, 0, 40), ORANGE, soft=0); cut(q, B.ring(0.145, 1.085, 0.050, None, 0, 30), '#ecc060', soft=0)
    W2 = 2 * (0.65 + 0.55); wave = lambda x, ph, amp: amp * (S(2 * math.pi * 2 * x / W2 + ph) + 0.5 * S(2 * math.pi * 3 * x / W2 + 2.1 * ph)); XS = [-0.62 + 2.55 * i / 130 for i in range(131)]
    for y0, amp, ph, c in ((0.660, 0.026, 0.3, '#8a9a5a'), (0.625, 0.024, 0.4, '#5a4030'), (0.500, 0.030, 1.3, '#a87a4a'), (0.375, 0.030, 2.2, '#6a4a34'), (0.245, 0.028, 3.4, '#c49a62'), (0.120, 0.024, 4.6, '#4a3830')):
        f = lambda x: y0 + wave(x, ph, amp); cut(q, [(x, f(x) + r.gauss(0, 0.002)) for x in XS] + [(1.95, -0.1), (-0.62, -0.1)], c, soft=0, lift=0.0050, torn=0.65, grain=0.05); q.line([(x, f(x) - 0.004 + r.gauss(0, 0.0014)) for x in XS], 0.0045, B.mix(c, '#fff4e0', 0.7), soft=0, much=0.75)
        if c in ('#5a4030', '#6a4a34'): [q.shape(B.ring(x, f(x) - d, r.uniform(0.004, 0.011), r.uniform(0.003, 0.008), r.uniform(0, 90), 9), r.choice(['#c8a878', '#8a6a4a', '#e0c8a0', '#a8583a']), much=0.9) for x, d in ((r.uniform(-0.6, 1.9), r.uniform(0.02, 0.11)) for _ in range(120))]
        if c == '#4a3830': [cut(q, [(x + k * C(R(a)), y + k * 0.7 * S(R(a))) for a, k in ((u + r.gauss(0, 8), s * r.uniform(0.8, 1.1)) for u in range(0, 360, 52))], r.choice(['#8a7a68', '#a89880', '#6a5a50']), lift=0.0016) for x, y, s in ((r.uniform(-0.55, 1.85), r.uniform(0.01, 0.075), r.uniform(0.016, 0.036)) for _ in range(34))]
    # the lines of the song and the seeds on them
    for y0, amp, ph, c in ((0.435, 0.030, 1.75, CREAM), (0.180, 0.028, 3.9, '#fbeed0')):
        for k in range(5): q.line([(x, y0 + (k - 2) * 0.0175 + wave(x, ph, amp)) for x in XS], 0.0026, c, soft=0, much=0.95)
        x = -0.54
        while x < 1.86: k = r.choice([-2, -1, -0.5, 0, 0.5, 1, 1.5, 2]); y = y0 + k * 0.0175 + wave(x, ph, amp); d = 1 if k < 0.5 else -1; q.line([(x + d * 0.0105, y), (x + d * 0.0115, y + d * 0.055), (x + d * 0.0115 + 0.013, y + d * 0.046)], (0.0034, 0.0016), BLACK); cut(q, B.ring(x, y, 0.0135, 0.0095, 22, 14), r.choice([BLACK, BLACK, '#7a2a1c', CORAL]), soft=0, lift=0.0012, torn=0.2); x += r.uniform(0.050, 0.095)
    # an old snail in the stone, a worm on its way
    for cx, cy, s in ((0.545, 0.085, 0.050), (1.42, 0.08, 0.045)): cut(q, B.ring(cx, cy, s, s * 0.94, 0, 26), '#c8b898', soft=0); q.line([(cx + s * (0.90 - 0.021 * i) * C(R(20 + 26 * i)), cy + s * 0.94 * (0.90 - 0.021 * i) * S(R(20 + 26 * i))) for i in range(42)], (0.0065, 0.0022), '#5a4638', soft=0); [q.line([(cx + s * 0.72 * C(R(a)), cy + s * 0.70 * S(R(a))), (cx + s * 0.97 * C(R(a)), cy + s * 0.93 * S(R(a)))], 0.0022, '#5a4638', soft=0, much=0.8) for a in range(0, 360, 24)]
    for cx, cy in ((0.085, 0.292), (0.98, 0.31), (-0.35, 0.30)): P = [(cx - 0.055, cy), (cx - 0.020, cy + 0.024), (cx + 0.020, cy + 0.004), (cx + 0.055, cy - 0.016), (cx + 0.092, cy + 0.008)]; q.line([(a + 0.003, b - 0.004) for a, b in P], (0.020, 0.012), '#241810', much=0.4); q.line(P, (0.019, 0.011), '#d88a80'); L = B.curve(P, 6); [q.line([(L[i][0] - 0.002, L[i][1] + 0.007), (L[i][0] + 0.002, L[i][1] - 0.007)], 0.0020, '#a85a54', soft=0) for i in range(3, len(L) - 2, 2)]
    def blade(x, y, a, l, w): co, si = C(R(a)), S(R(a)); g = lambda t: w * S(math.pi * t ** 0.8); T = [i / 9 for i in range(10)]; return [(x + co * l * t - si * g(t), y + si * l * t + co * g(t)) for t in T] + [(x + co * l * t + si * g(t), y + si * l * t - co * g(t)) for t in T[::-1]]
    def plant(x, y, s, stem, leaves, bloom=None, c='#c86a4a'):      # a bulb with its roots, and what comes out of it
        for i in range(11):
            a = 200 + 14 * i + r.gauss(0, 4); l = s * r.uniform(1.6, 3.4); P = [(x, y - s * 0.75)]
            for _ in range(4): g = a + r.gauss(0, 22); P.append((P[-1][0] + C(R(g)) * l / 4, P[-1][1] + S(R(g)) * l / 4))
            q.line(P, (0.0050, 0.0014), '#e8d4b0', much=0.95)
        q.line([(a + 0.003, b - 0.004) for a, b in stem], (0.017, 0.009), '#2e2114', much=0.3); q.line(stem, (0.0165, 0.0090), '#4a5a2c')
        cut(q, [(x, y + s * 1.55), (x + s * 0.34, y + s * 0.85), (x + s * 0.98, y + s * 0.20), (x + s * 0.80, y - s * 0.55), (x, y - s * 0.85), (x - s * 0.80, y - s * 0.55), (x - s * 0.98, y + s * 0.20), (x - s * 0.34, y + s * 0.85)], c); [q.line([(x + d * s * 0.10, y + s * 1.25), (x + d * s * 0.75, y + s * 0.15), (x + d * s * 0.25, y - s * 0.78)], 0.0036, B.mix(c, '#fff0dc', 0.55), much=0.9) for d in (-1, -0.45, 0.45, 1)]
        for lx, ly, a, l, w, k in leaves: cut(q, blade(lx, ly, a, l, w), k, soft=0); q.line([(lx, ly), (lx + C(R(a)) * l * 0.9, ly + S(R(a)) * l * 0.9)], (0.0050, 0.0018), B.mix(k, '#fff0d0', 0.5), soft=0)
        if bloom: bx, by, bs = bloom; [cut(q, [(bx, by), (bx + C(R(a - 16)) * bs * 0.75, by + S(R(a - 16)) * bs * 0.75), (bx + C(R(a)) * bs, by + S(R(a)) * bs), (bx + C(R(a + 16)) * bs * 0.75, by + S(R(a + 16)) * bs * 0.75)], k) for a, k in ((40, ORANGE), (140, ORANGE), (64, CORAL), (116, CORAL), (90, '#e8a83a'))]; cut(q, [(bx - bs * 0.26, by + bs * 0.10), (bx, by - bs * 0.14), (bx + bs * 0.26, by + bs * 0.10), (bx, by + bs * 0.24)], '#4a5a2c')
    plant(0.370, 0.500, 0.056, [(0.370, 0.56), (0.355, 0.78), (0.400, 0.98), (0.385, 1.090)], [(0.357, 0.735, 158, 0.190, 0.030, OLIVE), (0.362, 0.800, 32, 0.200, 0.032, BLACK), (0.392, 0.930, 150, 0.130, 0.022, '#7a8a4a')], (0.385, 1.085, 0.130)); plant(0.130, 0.480, 0.038, [(0.130, 0.52), (0.120, 0.70), (0.145, 0.800)], [(0.140, 0.785, 122, 0.110, 0.022, '#7a8a4a'), (0.140, 0.785, 50, 0.120, 0.022, OLIVE)], None, '#a88a5a'); plant(0.575, 0.505, 0.040, [(0.575, 0.55), (0.590, 0.68), (0.570, 0.760)], [(0.575, 0.745, 118, 0.120, 0.022, BLACK), (0.578, 0.735, 58, 0.115, 0.024, OLIVE)], None, '#b8583a')
    for x, k in ((0.86, 1.0), (1.18, 0.75), (1.52, 1.1), (1.76, 0.7), (-0.28, 0.95), (-0.46, 0.7)): plant(x, 0.495, 0.045 * k, [(x, 0.54), (x + 0.015, 0.54 + 0.22 * k), (x - 0.010, 0.60 + 0.42 * k)], [(x + 0.006, 0.60 + 0.12 * k, 150, 0.16 * k, 0.026, OLIVE), (x + 0.008, 0.60 + 0.18 * k, 34, 0.17 * k, 0.027, BLACK)], (x - 0.010, 0.59 + 0.42 * k, 0.10 * k) if k > 0.9 else None, r.choice(['#c86a4a', '#a88a5a', '#b8583a']))
    crane(q, 0.520, 0.925, 0.085, 14, BLUE, True); [q.line(B.ring(0.415, 0.985, 0.030 + 0.020 * i, n=10, a0=128, a1=196), 0.0045, CORAL, soft=0, much=0.9) for i in range(3)]; crane(q, 1.02, 1.10, 0.10, 16, CREAM); crane(q, 1.62, 1.12, 0.09, -8, CORAL, True); crane(q, -0.30, 1.12, 0.09, 10, BLUE)
def paint(p, part):
    q = B.Wrap(B.BIG if part == 'big' else B.LITTLE, seed=83 if part == 'big' else 84); (big if part == 'big' else little)(q); q.hardware(); q.lay(p, deep=1.44, pure=0.97, soft=0.8)
