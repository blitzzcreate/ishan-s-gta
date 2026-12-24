# The large cabinet: one blossom, larger than a grown-up. Its heart sits on the corner where left side, front and lid meet; round a corner of a box there are only 270 degrees, so its petals are counted in 270, and one that leaves the lid to the left comes back at the top of the left side. Four rows of petals, wine red within, then red, orange, gold, every petal some twenty strokes from its foot to its tip. Behind it dark leaves; a bee on the heart, a hummingbird round the corner.
# The small one: what one sees lying on one's back in a meadow, as small as an ant: on every side a hole full of sky, round it grass, stems and the undersides of flowers that all lean together, the light coming through them. All our own.
import importlib.util as iu, math, pathlib
import numpy as np
_s = iu.spec_from_file_location('brushes', pathlib.Path(__file__).with_name('_brushes.py')); B = iu.module_from_spec(_s); _s.loader.exec_module(B)
PARTS, PX = {'big': B.sheet_size(B.BIG), 'small': B.sheet_size(B.LITTLE)}, 168
C, S, R = math.cos, math.sin, math.radians; W = 2 * (1.15 + 0.68)
def st(q, P, w, c, c2=None, **o): q.ribbon(P, w, c, c2=c2, **{**dict(streak=0.16, dry=0.22, thick=1.4, ends='torn', cell=0.007, hair=0.10), **o})
def bee(q, x, y, turn, s):
    r = q.r
    with q.turned(x, y, turn, s):
        for a in (118, 62): q.petal(0.02, 0.10, a, 0.62, 0.30, [(0, '#c8d4d8'), (1, '#f0f4f2')], c2='#a8bcc4', much=0.72, streak=0.12, tip=0.8)
        for i, (u, k) in enumerate(((-0.46, 0.13), (-0.30, 0.21), (-0.12, 0.26), (0.08, 0.27), (0.27, 0.23), (0.44, 0.17))): c = ['#1f1a14', '#e0ac28'][i % 2]; q.shape(B.ring(u, 0, k * 0.62, k), c); [q.dab(u + r.gauss(0, k * 0.3), r.gauss(0, k * 0.5), r.uniform(60, 120), 0.10, 0.035, r.choice(['#3a3020', '#0f0c0a'] if i % 2 == 0 else ['#f4d060', '#b8821c']), ends='round', thick=0.8) for _ in range(10)]
        q.shape(B.ring(0.62, 0.0, 0.14, 0.15), '#1f1a14'); q.disk(0.67, 0.06, 0.035, '#f0ece0'); [q.line([(u, -0.18), (u + d, -0.34), (u + d * 1.5, -0.46)], (0.035, 0.015), '#1a1510') for u, d in ((-0.2, -0.08), (0.05, 0.02), (0.28, 0.08))]; [q.line([(0.72, 0.08), (0.86, 0.10 + d), (0.95, 0.08 + 2 * d)], (0.025, 0.012), '#1a1510') for d in (0.03, -0.04)]
def hummer(q, x, y, turn, s):      # from above and behind, hanging in the air, its beak ahead
    r = q.r
    with q.turned(x, y, turn, s):
        for d in (-1, 1):
            for i in range(26): a = d * (58 + 64 * i / 25) + r.gauss(0, 2); l = r.uniform(0.80, 1.02) * (0.72 + 0.28 * S(math.pi * i / 25)); q.ribbon([(0.10, d * 0.10), (0.10 + l * 0.55 * C(R(a)), d * 0.04 + l * 0.55 * S(R(a))), (0.10 + l * C(R(a + d * 8)), d * 0.04 + l * S(R(a + d * 8)))], [0.05, 0.11, 0.04], r.choice(['#8a9a94', '#b8c4bc', '#5f706c', '#d8ddd4', '#7a6a5c']), dry=0.5, much=0.42, streak=0.2, cell=0.02, hair=0.3)
        for i in range(9): a = 180 + (i - 4) * 9; q.petal(-0.30, 0, a, 0.62 - 0.03 * abs(i - 4), 0.13, [(0, '#1f5a3a'), (0.6, '#3a2a24'), (1, '#e8e4da' if abs(i - 4) > 2 else '#2a2420')], c2='#1a3a2a', tip=0.8, streak=0.2, thick=1.2, cell=0.02)
        q.shape([(0.42, 0.10), (0.20, 0.19), (-0.10, 0.19), (-0.36, 0.09), (-0.44, 0.0), (-0.36, -0.09), (-0.10, -0.19), (0.20, -0.19), (0.42, -0.10)], '#36a060', soft=1)
        for _ in range(170): u = r.uniform(-0.42, 0.52); v = r.uniform(-1, 1) * (0.17 if abs(u) < 0.25 else 0.10); q.dab(u, v, 180 + r.gauss(0, 14), r.uniform(0.07, 0.13), 0.038, r.choice(['#3ab86a', '#2a8a50', '#78d882', '#b4e05a', '#1f6a4a', '#4ac8a8']), streak=0.1, thick=1.2, ends='round')
        q.shape(B.ring(0.50, 0, 0.16, 0.135), '#23744a'); [q.dab(0.50 + r.gauss(0, 0.06), r.gauss(0, 0.05), 180, 0.07, 0.03, r.choice(['#58b86a', '#1f6a40', '#3aa88a']), ends='round') for _ in range(24)]; [q.dab(0.56 + r.gauss(0, 0.03), d * (0.115 + r.gauss(0, 0.012)), 180, 0.07, 0.035, r.choice(['#c02a5a', '#8a1a40']), ends='round') for d in (-1, 1) for _ in range(8)]; [q.disk(0.55, d * 0.10, 0.022, '#0c0a0a') for d in (-1, 1)]; q.line([(0.62, 0), (1.18, 0.02)], (0.040, 0.014), '#1a1614', soft=0)
K = (0.0, 1.560)      # the heart, a little under the corner so that it shows on all three sides
def spot(rr, a): return K[0] + rr * C(R(a)), K[1] + rr * S(R(a))
def big_petal(q, a, r0, r1, wide, cols, bend, seed):      # a: its direction (270 a full round), painted wherever it can be seen
    r = q.r; state = r.getstate()
    for turn, ox in ((0, 0), (270, 0), (-270, 0), (0, W), (0, -W)):
        r.setstate(state); A = a + turn
        if not -215 < A < 125: continue
        L = r1 - r0; prof = lambda t: wide / 2 * max(0.26 * (1 - t) ** 1.5, S(math.pi * min(1, t ** 1.35)) ** 0.62) if t < 0.995 else wide * 0.05
        def at(t, u): rr = r0 + L * t; b = bend * L * S(math.pi * t * 0.9) ; w = prof(t) * u; x, y = spot(rr, A); return x + ox - S(R(A)) * (w + b), y + C(R(A)) * (w + b)
        E = [at(t / 16, 1) for t in range(17)] + [at(1 - t / 16, -1) for t in range(17)]
        if max(p[0] for p in E) < -0.75 or min(p[0] for p in E) > 3.05: continue
        q.shape([(x + 0.020, y - 0.030) for x, y in E], '#180814', much=0.42); q.shape(E, cols[0][1], c2=cols[1][1], streak=0.1, turn=A)
        n = max(9, int(wide / 0.021))
        with q.inside([(x, y) for x, y in E]):
            order = list(range(n)); r.shuffle(order)
            for j in order:
                u = -1 + 2 * (j + 0.5) / n + r.uniform(-0.05, 0.05); t0, t1 = r.uniform(0.0, 0.10), r.uniform(0.80, 1.0); sh = 1 - 0.20 * max(0, -u) - 0.10 * abs(u) ** 3; cs = [(t, np.clip(B.rgb(c) * sh * r.uniform(0.90, 1.10), 0, 255)) for t, c in cols]; st(q, [at(t0 + (t1 - t0) * k / 5, u * (1 - 0.06 * k / 5)) for k in range(6)], [0.018, 0.040, 0.034, 0.016], cs, B.mix(cols[min(2, len(cols) - 1)][1], r.choice(['#ffffff', '#f8d060', '#7a1030', '#e85a2a']), 0.35), much=0.90, cell=0.008, hair=0.22, dry=0.16)
            for _ in range(int(n * 0.7)): u = r.uniform(-0.9, 0.9); t0 = r.uniform(0.25, 0.75); t1 = min(0.99, t0 + r.uniform(0.10, 0.28)); st(q, [at(t0, u), at((t0 + t1) / 2, u + 0.02), at(t1, u)], [0.005, r.uniform(0.010, 0.020), 0.005], r.choice([B.mix(cols[-1][1], '#fff4d0', 0.55), B.mix(cols[-1][1], '#ffffff', 0.4), B.mix(cols[1][1], '#30081c', 0.4)]), dry=0.5, thick=2.2, much=0.8)
            st(q, [at(0.02, 0), at(0.35, 0.01), at(0.72, 0.0)], [0.014, 0.010, 0.003], B.mix(cols[0][1], '#1a0410', 0.5), dry=0.3, much=0.7)      # its fold
def big(q):
    r = q.r; X, Y = q.grid(); q.fill('#142a20'); q.cloudy(['#0f2018', '#1c3a28', '#16302c', '#24503a', '#122430', '#1a4038'], 0.16, 1, 0.12, much=0.95)
    for _ in range(330): x, y = r.uniform(-0.7, 3.0), r.uniform(0, 2.35); q.dab(x, y, r.gauss(70, 40), r.uniform(0.10, 0.28), r.uniform(0.02, 0.05), r.choice(['#1f4a2c', '#17382a', '#2f6a3a', '#1a4450', '#10241c', '#3f7a40']), c2=r.choice(['#2a5a34', '#143028']), streak=0.14, dry=0.3, thick=0.9, much=0.7, bend=r.uniform(-0.15, 0.15))
    for i in range(34):      # leaves behind it, large ones on the sides it does not reach
        x, y = r.uniform(1.05, 2.7), r.uniform(-0.05, 1.45); a = r.uniform(20, 160); l = r.uniform(0.30, 0.62); c = r.choice(['#2f7040', '#3f8a48', '#1f5a44', '#5a9a3c', '#2a6a5a']); q.petal(x, y, a, l, l * 0.34, [(0, '#12301e'), (0.5, c), (1, '#1a4028')], c2=B.mix(c, '#c8e080', 0.3), tip=0.05, broad=0.45, streak=0.16, thick=1.2, cell=0.012, bend=r.uniform(-0.12, 0.12)); q.line([(x, y), (x + C(R(a)) * l * 0.92, y + S(R(a)) * l * 0.92)], (0.010, 0.002), '#a8cc70', much=0.7)
    for x, y in ((1.32, 0.20), (1.74, 1.02), (2.02, 0.78), (2.20, 0.30), (2.42, 1.16), (1.90, 0.18)): [q.dab(x + r.gauss(0, 0.045), y + r.gauss(0, 0.045), r.uniform(0, 180), 0.040, 0.026, r.choice(['#3a4ab8', '#5a6ad8', '#8a7ae0', '#2a3490', '#a8a4f0']), ends='round', thick=1.2) for _ in range(46)]
    # the rows of petals, the longest first
    GOLD = [(0, '#c23a16'), (0.28, '#e8781a'), (0.62, '#f2a41e'), (1, '#f8c83a')]; FIRE = [(0, '#8a1430'), (0.30, '#cc2a24'), (0.68, '#ea5a1c'), (1, '#f2902a')]; ROSE = [(0, '#5a0c30'), (0.35, '#a01a4c'), (0.72, '#d0305a'), (1, '#ea6a6a')]; DARK = [(0, '#3a0820'), (0.4, '#7a1038'), (0.75, '#b0204a'), (1, '#e0607a')]
    for n, r0, r1, wd, cs, off in ((11, 0.20, 1.840, 0.500, GOLD, 4), (12, 0.18, 1.300, 0.400, FIRE, 14), (12, 0.15, 0.860, 0.285, ROSE, 5), (13, 0.10, 0.500, 0.175, DARK, 12)):
        order = list(range(n)); r.shuffle(order)
        for i in order: big_petal(q, -180 + off + 270 * i / n + r.uniform(-3, 3), r0, r1 * r.uniform(0.90, 1.05), wd * r.uniform(0.90, 1.10), cs, r.uniform(-0.05, 0.05), i)
    # the heart: dark, with a wreath of pollen
    for ox in (0, W):
        q.shape([(p[0] + ox, p[1]) for p in (spot(0.185, a) for a in range(0, 360, 12))], '#24090f', c2='#3a141a', streak=0.2)
    for _ in range(900):
        a, k = r.uniform(-180, 90), math.sqrt(r.random()); rr = 0.19 * k; c = r.choice(['#1a060a', '#4a1a1c', '#6a2a1c', '#2a0c12', '#8a4a1c'] if k < 0.72 else ['#e8b028', '#f4d050', '#c8781c', '#fbe690', '#a8501c'])
        for A, ox in ((a, 0), (a + 270, 0), (a - 270, 0), (a, W)):
            if -200 < A < 110: x, y = spot(rr, A); q.dab(x + ox, y, A + r.gauss(0, 20), 0.026 if k > 0.72 else 0.016, 0.0085, c, ends='round', thick=1.8, much=0.92)
    for _ in range(26):      # dew
        a, rr = r.uniform(-86, -4), r.uniform(0.45, 1.5); x, y = spot(rr, a); s = r.uniform(0.006, 0.013)
        if 0.02 < x < 1.13 and y > 0.04: q.disk(x + s * 0.3, y - s * 0.5, s * 1.15, '#5a1420', much=0.45); q.disk(x, y, s, '#f8d8a0', much=0.55); q.disk(x + s * 0.2, y - s * 0.35, s * 0.55, '#fff4d8', much=0.8); q.disk(x - s * 0.35, y + s * 0.38, s * 0.26, '#ffffff')
    bee(q, 0.205, 1.360, -38, 0.105); hummer(q, 1.560, 0.560, 152, 0.255); q.wet(0.0030, 0.022); q.relief(0.32)
def under(q, x, y, a, kind, tilt=0):      # a flower head seen from below, the light comes through it
    r = q.r
    with q.turned(x, y, tilt, a, sy=a * 0.80):
        if kind == 'poppy':
            for t in (20, 110, 200, 290, 65, 245): [q.petal(0, 0, t + u * 34 + r.gauss(0, 2), 1.0 * r.uniform(0.90, 1.05), 0.34, [(0, '#5a0a18'), (0.22, '#b8201c'), (0.65, '#ea4a24'), (1, '#f88a4a')], c2=r.choice(['#d8301c', '#fba868']), tip=1.0, broad=0.75, foot=0.5, streak=0.16, thick=1.2, dry=0.12, much=0.86, cell=0.02, hair=0.3) for u in (-1, -0.5, 0, 0.5, 1)]
            q.shape(B.ring(0, 0, 0.13, 0.13), '#2a3a1a')
        elif kind == 'daisy':
            for i in range(21): q.petal(0.10 * C(R(i * 17.1)), 0.10 * S(R(i * 17.1)), i * 17.1 + r.gauss(0, 3), r.uniform(0.80, 0.98), 0.21, [(0, '#8a9ab4'), (0.35, '#c4cede'), (1, '#fbf8ee')], c2=r.choice(['#dfe4ec', '#b0bcd2', '#fff4d8']), tip=0.8, streak=0.12, thick=1.1, cell=0.02, hair=0.3)
            q.shape(B.ring(0, 0, 0.27, 0.27), '#4a7a2a', c2='#6a9a3a', streak=0.2); [q.petal(0, 0, i * 24, 0.30, 0.10, '#5f8a30', c2='#2f5a1c', tip=0.1, streak=0.1) for i in range(15)]
        elif kind == 'corn':
            for i in range(15): t = i * 24 + r.gauss(0, 4); [q.petal(0.12 * C(R(t)), 0.12 * S(R(t)), t + u, r.uniform(0.72, 0.98), 0.15, [(0, '#2a2478'), (0.5, '#3f58c8'), (1, '#7a9af0')], c2='#5a4ac0', tip=0.3, streak=0.14, thick=1.1, cell=0.02) for u in (-12, 0, 12)]
            q.shape(B.ring(0, 0, 0.22, 0.24), '#3a6a30')
        elif kind == 'butter':
            for i in range(5): t = i * 72 + 12; [q.petal(0, 0, t + u * 22, r.uniform(0.86, 0.98), 0.42, [(0, '#a86a0c'), (0.4, '#e8a81c'), (1, '#fbe45a')], c2=r.choice(['#f4c83a', '#fff0a0']), tip=1.0, broad=0.70, foot=0.4, streak=0.10, thick=1.2, much=0.9, cell=0.02, hair=0.3) for u in (-1, 0, 1)]
            [q.petal(0, 0, i * 72 + 48, 0.42, 0.13, '#6a9a34', c2='#3a6a20', tip=0.1, streak=0.1) for i in range(5)]
        else:
            for i in range(9): t = i * 40 + 8; [q.petal(0.06 * C(R(t)), 0.06 * S(R(t)), t + u * 11, r.uniform(0.88, 1.0), 0.26, [(0, '#6a0a48'), (0.35, '#b81a6a'), (0.8, '#e8509a'), (1, '#f8a0c4')], c2=r.choice(['#d83a88', '#fbb8d4']), tip=0.7, broad=0.72, streak=0.14, thick=1.2, much=0.9, cell=0.02, hair=0.3) for u in (-1, 1, 0)]
            q.shape(B.ring(0, 0, 0.20, 0.20), '#3a5a24'); [q.petal(0, 0, i * 45, 0.28, 0.09, '#5a8a30', c2='#2f5a1c', tip=0.1, streak=0.1) for i in range(8)]
def look_up(q, x0, x1, V, heads, y1=1.312):      # one side: lying on one's back in a meadow; everything leans together round a piece of sky
    r = q.r; X, Y = q.grid(); w, box = x1 - x0, [(x0, -0.02), (x1, -0.02), (x1, y1), (x0, y1)]; half = math.hypot(w / 2, y1 / 2)
    def rim(a, more=0.05): c, s = C(R(a)), S(R(a)); return min((((x1 if c > 0 else x0) - V[0]) / c) if abs(c) > 1e-6 else 9, (((y1 if s > 0 else 0) - V[1]) / s) if abs(s) > 1e-6 else 9) + more      # how far it is from the middle to the edge that way
    at = lambda a, k, off=0.0: (V[0] + k * C(R(a)) - off * S(R(a)), V[1] + k * S(R(a)) + off * C(R(a)))
    with q.inside(box):
        D = np.hypot((X - V[0]) * 1.25, Y - V[1]); stops = [(0, '#fffbe6'), (0.10, '#fdf2c4'), (0.22, '#cfe6e2'), (0.40, '#7fc0e2'), (0.70, '#3f8ccc')]; k = np.array([v[0] for v in stops]); K = np.array([B.rgb(v[1]) for v in stops]); q.wash(np.ones_like(D), np.stack([np.interp(D, k, K[:, i]) for i in range(3)], -1).astype('f4'))
        for _ in range(int(230 * w)): a = r.uniform(0, 360); e = r.uniform(0.05, 0.62); x, y = at(a, e); q.dab(x, y, a + 90 + r.gauss(0, 14), r.uniform(0.07, 0.17), r.uniform(0.022, 0.045), B.mix(np.array([np.interp(e, k, K[:, i]) for i in range(3)], 'f4'), r.choice(['#ffffff', '#2f7ac0', '#f8e8b0', '#a8dcf0']), r.uniform(0.15, 0.5)), streak=0.08, dry=0.25, much=0.75, thick=1.4, bend=0.10)
        def blade(a, near, k, c, much=1.0): e = rim(a); P = [at(a, e, r.gauss(0, 0.03)), at(a, e + (near - e) * 0.5, r.gauss(0, 0.02)), at(a + r.gauss(0, 5), near)]; st(q, P, [k, k * 0.8, 0.003], c, B.mix(c, '#e8f49a', 0.5), dry=0.06, ends='round', thick=1.2, much=much); q.line([P[0], P[1], (P[1][0] * 0.3 + P[2][0] * 0.7, P[1][1] * 0.3 + P[2][1] * 0.7)], (k * 0.16, 0.0014), B.mix(c, '#f4fac0', 0.65), much=0.8)
        for i in range(int(66 * w / 0.65)): a = r.uniform(0, 360); blade(a, max(0.10, rim(a) * r.uniform(0.32, 0.62)), r.uniform(0.012, 0.022), r.choice(['#b4d45a', '#9cc84a', '#cfe070', '#8abe52']), 0.92)
        for x, y, s, kind in sorted(heads, key=lambda h: h[2]):
            a = math.degrees(math.atan2(y - V[1], x - V[0])); e = math.hypot(x - V[0], y - V[1]); under(q, x, y, s, kind, a - 90 + r.gauss(0, 6)); z = max(rim(a), e + s * 0.7) + 0.02; P = [at(a + r.gauss(0, 4), z), at(a, (z + e) / 2, r.gauss(0, 0.018)), (x, y)]
            with q.turned(0.006, -0.010): q.line(P, (0.034, 0.012), '#1a2a14', much=0.30)
            st(q, P, [0.034, 0.024, 0.013], '#3f7428', '#9cc85a', dry=0.04, ends='round', thick=1.4); q.line(P, (0.007, 0.003), '#d4ec8a', much=0.6)
        for i in range(int(44 * w / 0.65)): a = r.uniform(0, 360); blade(a, rim(a) * r.uniform(0.58, 0.90), r.uniform(0.026, 0.050), r.choice(['#2f7a34', '#1f5f2c', '#4a9238', '#17482a', '#3a8440']))
def little(q):
    r = q.r; q.fill('#4a9ad2'); [q.dab(r.uniform(-0.6, 1.9), r.uniform(1.25, 1.95), r.gauss(20, 25), r.uniform(0.12, 0.30), r.uniform(0.03, 0.06), r.choice(['#7fc0e2', '#3f8ccc', '#a8dcf0', '#ffffff', '#5aa8dc']), streak=0.1, dry=0.3, much=0.7, thick=1.3) for _ in range(150)]
    look_up(q, 0.0, 0.65, (0.345, 0.735), [(0.150, 1.110, 0.150, 'poppy'), (0.500, 1.085, 0.138, 'daisy'), (0.605, 0.640, 0.105, 'poppy'), (0.060, 0.700, 0.112, 'daisy'), (0.165, 0.330, 0.122, 'corn'), (0.455, 0.310, 0.130, 'butter'), (0.325, 1.215, 0.085, 'cosmos')])
    look_up(q, -0.55, 0.0, (-0.27, 0.66), [(-0.42, 1.02, 0.14, 'cosmos'), (-0.12, 0.98, 0.12, 'corn'), (-0.45, 0.42, 0.12, 'poppy'), (-0.12, 0.36, 0.13, 'daisy'), (-0.27, 0.22, 0.09, 'butter')]); look_up(q, 0.65, 1.20, (0.93, 0.70), [(0.78, 1.06, 0.13, 'butter'), (1.07, 0.99, 0.14, 'poppy'), (0.76, 0.46, 0.13, 'cosmos'), (1.06, 0.36, 0.12, 'daisy'), (0.92, 0.24, 0.10, 'corn')]); look_up(q, 1.20, 1.85, (1.52, 0.72), [(1.36, 1.10, 0.14, 'daisy'), (1.70, 1.05, 0.13, 'corn'), (1.29, 0.62, 0.12, 'poppy'), (1.72, 0.52, 0.14, 'cosmos'), (1.46, 0.30, 0.12, 'poppy'), (1.62, 0.24, 0.09, 'butter')])
    # a ladybird on its way up a stem, and an ant against the light, for it is their eyes we borrow
    with q.turned(0.512, 0.470, 118, 0.044):
        q.shape(B.ring(0.95, 0, 0.42, 0.52), '#15110f'); q.shape(B.ring(0, 0, 1.0, 0.82), '#c8201c', c2='#e85034', streak=0.08); q.line([(0.9, 0), (-0.98, 0)], 0.09, '#15110f', soft=0); [q.disk(a, b * d, 0.17, '#15110f') for a, b in ((0.42, 0.40), (-0.12, 0.46), (-0.60, 0.32)) for d in (-1, 1)]; q.disk(0.35, 0.36, 0.13, '#ffffff', much=0.6); [q.disk(1.10, 0.22 * d, 0.10, '#f4f0e4') for d in (-1, 1)]
    st(q, [(0.02, 0.10), (0.12, 0.42), (0.225, 0.600), (0.335, 0.655)], [0.050, 0.040, 0.026, 0.004], '#2f7a34', '#9cc85a', dry=0.05, ends='round', thick=1.3)
    with q.turned(0.262, 0.662, 28, 0.108):
        I = '#1a1012'; [q.line([(a, 0), (a + d, -0.26), (a + 1.7 * d, -0.44)], (0.055, 0.025), I) for a, d in ((-0.12, -0.16), (0.02, 0.02), (0.14, 0.18))]; [q.line([(a, 0), (a + d, 0.24), (a + 1.7 * d, 0.36)], (0.05, 0.022), I, much=0.9) for a, d in ((-0.12, -0.14), (0.02, 0.0), (0.14, 0.16))]; q.shape(B.ring(-0.46, -0.02, 0.27, 0.17), I); q.shape(B.ring(-0.02, 0, 0.17, 0.095), I); q.shape(B.ring(0.36, 0.05, 0.155, 0.135), I); [q.line([(0.44, 0.12), (0.62, 0.32 + d), (0.80, 0.34 + 2 * d)], (0.030, 0.014), I) for d in (0.04, -0.08)]; q.disk(0.42, 0.10, 0.035, '#f8f4e4'); q.disk(-0.52, 0.05, 0.06, '#8a6a5a', much=0.7); q.line([(0.49, 0.0), (0.56, -0.05)], 0.03, I)
    q.wet(0.0026, 0.020); q.relief(0.32)
def paint(p, part):
    q = B.Wrap(B.BIG if part == 'big' else B.LITTLE, seed=13 if part == 'big' else 14); (big if part == 'big' else little)(q); q.hardware(); q.lay(p, deep=1.30 if part == 'big' else 1.40, pure=1.0 if part == 'big' else 1.10)
