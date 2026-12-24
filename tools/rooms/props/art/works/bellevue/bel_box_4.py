# Looking down into a mountain lake in the blue hour. Everything beyond the far shore is painted standing on its head: peaks in knife strokes, snow in lumps with the last rose on one side, below their tips the glow that is left in the sky, then the first stars and a thin moon. Ripples break it. Nearest to us, at the foot, ice: a skin that has come apart in floes. Above, from the lid, fir boughs bend under their snow. Our own picture.
import importlib.util as iu, math, pathlib
import numpy as np
_s = iu.spec_from_file_location('brushes', pathlib.Path(__file__).with_name('_brushes.py')); B = iu.module_from_spec(_s); _s.loader.exec_module(B)
PARTS, PX = {'big': B.sheet_size(B.BIG)}, 172
C, S, R = math.cos, math.sin, math.radians; SHORE = 1.315
def at(P, x):      # the height of a line of points at x
    for (a, b), (c, d) in zip(P, P[1:]):
        if a <= x <= c: return b + (d - b) * (x - a) / (c - a)
    return P[0][1] if x < P[0][0] else P[-1][1]
def rough(q, P, n, s):      # a line of points broken finer and finer
    for _ in range(n):
        N = [P[0]]
        for a, b in zip(P, P[1:]): N += [((a[0] + b[0]) / 2 + q.r.gauss(0, s * 0.3), (a[1] + b[1]) / 2 + q.r.gauss(0, s)), b]
        P, s = N, s * 0.55
    return P
def st(q, P, w, c, c2=None, **o): q.ribbon(P, w, c, c2=c2, **{**dict(streak=0.14, dry=0.28, thick=1.6, ends='torn', cell=0.006, hair=0.08), **o})
def snow(q, x, y, t, l, w, cs=('#eef0f8', '#ffffff', '#dfe3f2'), under='#3a4f8c'):      # a lump of white pulled with the knife
    r = q.r; P = [(x, y), (x + C(R(t)) * l * 0.5 + r.gauss(0, l * 0.08), y + S(R(t)) * l * 0.5 + r.gauss(0, l * 0.06)), (x + C(R(t)) * l, y + S(R(t)) * l)]; st(q, [(a + 0.004, b - 0.007) for a, b in P], [w * 0.8, w, w * 0.5], under, dry=0.2, much=0.55); st(q, P, [w * 0.7, w, w * 0.45], r.choice(cs), r.choice(['#c4cce6', '#ffffff', '#ecdfea']), streak=0.05, dry=0.28, thick=4.0, cell=0.008, hair=0.05)
def peaks(q, L, cols, lit, n, big):      # a range from our own line, painted upright (the frame turns it over)
    r = q.r; foot = [(3.1, -0.05), (-0.8, -0.05)]; q.shape(L + foot, cols[0], c2=cols[1], streak=0.05, turn=60, cell=0.03)
    with q.inside(L + foot):
        for _ in range(n): x = r.uniform(-0.72, 3.0); y = at(L, x) - abs(r.gauss(0, 0.20)); g = at(L, x + 0.05) - at(L, x - 0.05); t = (-54 if g < 0 else 234) + r.gauss(0, 14); l = r.uniform(0.05, big); st(q, [(x, y), (x + C(R(t)) * l * 0.5 + r.gauss(0, 0.008), y + S(R(t)) * l * 0.5), (x + C(R(t)) * l, y + S(R(t)) * l)], [r.uniform(0.016, 0.045), r.uniform(0.012, 0.035)], r.choice(lit if g < 0 else cols), r.choice(cols + lit))
def bough(q, x, y, turn, long, droop, dense=1.0):      # a fir bough that hangs, needles below, a load of snow above
    r = q.r; n = 16; P = []; a = turn; X, Y = x, y
    for i in range(n + 1): P.append((X, Y)); X += C(R(a)) * long / n; Y += S(R(a)) * long / n; a += (droop if abs(turn) < 90 else -droop) / n
    st(q, P, [0.020, 0.007], '#241a1c', '#3a2a28', ends='round')
    for i in range(int(230 * long / 0.5 * dense)):
        t = r.random() ** 0.8; k = min(n - 1, int(t * n)); u, v = P[k]; g = math.degrees(math.atan2(P[k + 1][1] - v, P[k + 1][0] - u)); d = r.choice([-1, 1]); w = g + d * r.uniform(28, 74); w = w if S(R(w)) < 0.35 else w - d * 60; l = (0.085 * (1 - 0.62 * t) + 0.022) * r.uniform(0.7, 1.15); q.ribbon([(u, v), (u + C(R(w)) * l * 0.55, v + S(R(w)) * l * 0.55 - 0.004), (u + C(R(w)) * l, v + S(R(w)) * l - 0.016)], [0.0085, 0.0030], r.choice(['#0f2420', '#16352c', '#1f4a3a', '#0c1c20', '#2a5c48', '#17303a']), streak=0.1, thick=1.0, much=0.95)
    for i in range(int(13 * long / 0.5)): t = 0.06 + 0.86 * r.random(); k = min(n - 1, int(t * n)); u, v = P[k]; g = math.degrees(math.atan2(P[k + 1][1] - v, P[k + 1][0] - u)); snow(q, u - C(R(g)) * 0.03, v + 0.012 + r.uniform(0, 0.014), g + r.gauss(0, 8), r.uniform(0.05, 0.11), r.uniform(0.022, 0.044) * (1 - 0.4 * t), under='#22386a')
def paint(p, part):
    q = B.Wrap(B.BIG, seed=44); r = q.r; w, d, h = B.BIG; X, Y = q.grid(); q.fill('#142452')
    with q.turned(0, SHORE, 0, 1, sy=-1):      # what the water shows, on its head; heights are counted from the far shore
        U = SHORE - Y; sky = [(-0.9, '#0f1c48'), (0.00, '#e8a07a'), (0.36, '#f0a67c'), (0.56, '#e98a8c'), (0.74, '#b87ab4'), (0.92, '#5f6cb8'), (1.08, '#2a469a'), (1.34, '#101f52')]; a = np.stack([np.interp(U, [s[0] for s in sky], [B.rgb(s[1])[i] for s in sky]) for i in range(3)], -1).astype('f4'); q.a = a
        for _ in range(760):
            x, y = r.uniform(-0.75, 3.0), r.uniform(0.10, 1.36); c = [np.interp(y + r.gauss(0, 0.045), [s[0] for s in sky], [B.rgb(s[1])[i] for s in sky]) for i in range(3)]; c = np.clip(np.array(c) * r.uniform(0.90, 1.12), 0, 255); st(q, [(x, y), (x + r.uniform(0.08, 0.2), y + r.gauss(0, 0.010)), (x + r.uniform(0.22, 0.46), y + r.gauss(0, 0.014))], r.uniform(0.018, 0.050), c, np.clip(c * r.uniform(0.92, 1.12), 0, 255), dry=0.4, much=0.72)
        for _ in range(60): x, y = r.uniform(-0.75, 3.0), r.uniform(0.44, 0.86); st(q, [(x, y), (x + 0.14, y + r.gauss(0, 0.012)), (x + r.uniform(0.2, 0.4), y + r.gauss(0, 0.016))], [0.010, 0.030, 0.008], r.choice(['#f8c890', '#f4b0a0', '#f8dcb0', '#d890b8']), dry=0.45, much=0.7, thick=2.4)
        far = rough(q, [(-0.80, 0.40), (-0.55, 0.52), (-0.30, 0.38), (-0.05, 0.47), (0.15, 0.40), (0.62, 0.50), (0.80, 0.42), (1.20, 0.55), (1.45, 0.42), (1.80, 0.54), (2.10, 0.40), (2.42, 0.50), (2.75, 0.42), (3.05, 0.46)], 3, 0.022); near = rough(q, [(-0.80, 0.28), (-0.62, 0.36), (-0.44, 0.62), (-0.34, 0.55), (-0.16, 0.30), (0.02, 0.36), (0.20, 0.62), (0.345, 0.865), (0.42, 0.74), (0.50, 0.76), (0.66, 0.42), (0.74, 0.36), (0.88, 0.60), (0.965, 0.690), (1.08, 0.50), (1.22, 0.30), (1.46, 0.46), (1.62, 0.76), (1.72, 0.66), (1.90, 0.34), (2.10, 0.30), (2.30, 0.60), (2.44, 0.90), (2.53, 0.76), (2.70, 0.40), (2.90, 0.26), (3.05, 0.28)], 3, 0.024)
        peaks(q, far, ['#3d4f92', '#53639f', '#34457f'], ['#7a86c4', '#9a9cd0', '#6a78b4'], 260, 0.13); peaks(q, near, ['#1f3168', '#2a4180', '#18285a', '#34508f'], ['#4a68a8', '#5f7fba', '#3f5c9c', '#7690c6'], 820, 0.17)
        for x0, y0, n in ((0.345, 0.865, 30), (0.50, 0.76, 14), (0.965, 0.690, 20), (-0.44, 0.62, 16), (1.62, 0.76, 24), (2.44, 0.90, 30), (2.30, 0.60, 8), (0.02, 0.36, 5), (1.46, 0.46, 6)):
            for i in range(n): k = r.random() ** 1.3 * 0.24; side = r.choice([-1, 1]); x = x0 + side * k * 0.60; warm = side < 0; snow(q, x, at(near, x) - r.uniform(0.006, 0.050), (-56 if side > 0 else 236) + r.gauss(0, 10), r.uniform(0.05, 0.14), r.uniform(0.016, 0.042), ('#f6d8d4', '#fbe6dc', '#f2c4c4') if warm else ('#c9d2ee', '#dfe4f6', '#aebce2'))
        for _ in range(40): x = r.uniform(-0.7, 3.0); g = at(near, x + 0.05) - at(near, x - 0.05); snow(q, x, at(near, x) - r.uniform(0.10, 0.30), (-52 if g < 0 else 232) + r.gauss(0, 9), r.uniform(0.06, 0.14), r.uniform(0.010, 0.022), ('#7f92c8', '#a3b2dc', '#8f9fd0'))
        for _ in range(900): x = r.uniform(-0.75, 3.0); hh = 0.030 + 0.040 * (0.5 + 0.5 * math.sin(x * 7) * math.sin(x * 3.1 + 1)); y = r.uniform(0, hh) ; q.dab(x, y, 90 + r.gauss(0, 12), r.uniform(0.016, 0.040), r.uniform(0.006, 0.011), r.choice(['#0c1a22', '#12282c', '#0a1420', '#1a3a38']), ends='round', thick=1.0)      # the dark edge of wood on the far shore
        for _ in range(120): x, y = r.uniform(-0.7, 3.0), r.uniform(1.00, 1.33); s = r.choice([0.0022, 0.003, 0.0042]); q.disk(x, y, s, '#fdf6dc', much=r.uniform(0.6, 1))
        for mx, my, k in ((0.760, 1.075, 1.25), (2.62, 1.12, 1.1)): q.wash(np.exp(-(((X - mx) ** 2 + (U - my) ** 2) / 0.010)), '#8fa4e0', 0.40); q.shape(B.ring(mx, my, 0.044 * k, None, 0, 30, 110, 290) + B.ring(mx + 0.020 * k, my, 0.046 * k, 0.044 * k, 0, 30, 122, 238)[::-1], '#fff2c4', thick=2.0)
    # ripples: they pull the picture to and fro, more the nearer they are
    q.warp(q.field(0.017, 40, 2, 0.45) * (0.004 + 0.018 * np.clip((SHORE - Y) / SHORE, 0, 1)) * (Y < SHORE), 0.002 * q.field(0.05, 41, 1))
    for _ in range(300): y = r.uniform(0.02, SHORE - 0.02) ; x = r.uniform(-0.75, 3.0); l = r.uniform(0.05, 0.30) * (1.25 - 0.6 * y); st(q, [(x, y), (x + l * 0.5, y + r.gauss(0, 0.004)), (x + l, y)], [0.002, r.uniform(0.003, 0.009), 0.002], r.choice(['#0f1c48', '#8fa6dc', '#c8b0d0', '#1a2f6c', '#5f7cc0', '#0c1638']), dry=0.5, much=0.6, thick=1.2, hair=0.2)
    # the far shore itself: a thin line of snow, above it the slope one just sees
    q.shape([(-0.8, SHORE - 0.006), (3.1, SHORE - 0.006), (3.1, 2.5), (-0.8, 2.5)], '#22356e'); q.cloudy(['#1d2f64', '#2f4785', '#263b74', '#3d5796'], 0.14, 42, 0.30, B.step(SHORE - 0.002, SHORE + 0.004, Y), 0.9)
    for _ in range(240): x = r.uniform(-0.75, 3.0); y = SHORE + abs(r.gauss(0, 0.028)); snow(q, x, y, r.gauss(0, 9), r.uniform(0.04, 0.16), r.uniform(0.008, 0.026), ('#c4cfee', '#dfe5f8', '#a8b8e2', '#eadbe8'), '#1f3168')
    for _ in range(420): x, y = r.uniform(-0.80, 2.95), r.uniform(SHORE + 0.05, 2.34); g = 9 * math.sin(x * 2.3 + y * 1.7); l = r.uniform(0.16, 0.40); st(q, [(x, y), (x + l * 0.5, y + S(R(g)) * l * 0.5 + r.gauss(0, 0.006)), (x + l, y + S(R(g)) * l)], [0.010, r.uniform(0.024, 0.056), 0.012], r.choice(['#3d559c', '#5069ae', '#6379ba', '#4760a6', '#7a8ec8', '#354c90']), r.choice(['#5a72b6', '#8698ce']), dry=0.35, much=0.75, thick=2.2)
    for _ in range(46): x, y = r.uniform(-0.80, 2.95), r.uniform(SHORE + 0.05, 2.34); g = 9 * math.sin(x * 2.3 + y * 1.7); snow(q, x, y, g + r.gauss(0, 4), r.uniform(0.10, 0.24), r.uniform(0.012, 0.030), ('#a9b8e0', '#c4cfee', '#93a5d6'), '#2f4485')      # drifts
    # ice: the skin has come apart; near the foot the floes still touch, farther out they drift
    g = np.random.default_rng(12); n = 330; W = 2 * (w + d); sx, sy = g.uniform(-0.72, 2.98, n), g.uniform(-0.06, 0.62, n) ** 1.0; edge = 0.205 + 0.105 * np.sin(sx * 2 * math.pi / W * 3 + 2.2) + 0.060 * np.sin(sx * 2 * math.pi / W * 7 + 0.5); on = sy < edge; D1 = np.full(X.shape, 9.0, 'f4'); D2 = D1.copy(); I = np.zeros(X.shape, int); near_ = Y < 0.72
    for i in range(n): dd = np.hypot(X - sx[i], (Y - sy[i]) * 1.35); c = dd < D1; D2 = np.where(c, D1, np.minimum(D2, dd)); I = np.where(c, i, I); D1 = np.where(c, dd, D1)
    gap = 0.006 + 0.052 * np.clip((sy - edge + 0.16) / 0.16, 0, 1) ** 1.5; cell = (D2 - D1) - gap[I]; ice = on[I] & near_; body = ice * B.step(0.0, 0.004, cell); tint = g.uniform(0, 1, n)[I]; q.wash(body.astype('f4'), '#8fc4d8', 0.44); q.wash((body * tint).astype('f4'), '#d8eef4', 0.42); q.wash((body * np.clip(q.field(0.05, 43, 3, 0.09), 0, 1)).astype('f4'), '#f4fafc', 0.55); q.wash((ice * np.exp(-((cell - 0.006) / 0.0045) ** 2)).astype('f4'), '#ffffff', 0.92); q.z += (body * 0.6 + ice * np.exp(-((cell - 0.006) / 0.006) ** 2) * 3.0).astype('f4'); q.wash((ice * np.exp(-((cell + 0.004) / 0.005) ** 2) * (Y > 0.02)).astype('f4'), '#0c1840', 0.6)
    for _ in range(44):      # hair cracks and bubbles frozen in
        x, y = r.uniform(-0.7, 2.9), r.uniform(0.02, 0.26); a = r.uniform(0, 360); P = [(x, y)]
        for _ in range(4): a += r.gauss(0, 24); x += C(R(a)) * 0.035; y += S(R(a)) * 0.022; P.append((x, y))
        with q.through(body.astype('f4')): q.line(P, (0.0032, 0.0014), r.choice(['#ffffff', '#3a6a94']), soft=0, much=0.8)
    with q.through(body.astype('f4')): [q.disk(r.uniform(-0.7, 2.98), r.uniform(0.01, 0.34), r.uniform(0.002, 0.007), '#f2fbfd', much=r.uniform(0.4, 0.9)) for _ in range(420)]
    # the boughs that hang in from the lid
    for x, y, t, l, dr in ((-0.06, 1.640, -20, 0.50, -52), (0.02, 1.560, -46, 0.40, -30), (1.20, 1.655, 206, 0.46, -56), (1.16, 1.500, 232, 0.27, -26), (-0.70, 1.62, -24, 0.42, -50), (1.62, 1.64, -30, 0.44, -48), (2.28, 1.66, 208, 0.52, -50), (2.36, 1.64, -28, 0.50, -52), (3.02, 1.60, 214, 0.40, -44)): bough(q, x, y, t, l, dr)
    for x, y, t, l, dr in ((0.05, 2.28, -30, 0.55, 20), (1.12, 2.20, 205, 0.50, 18), (0.40, 2.36, -70, 0.42, 10), (0.10, 1.86, -12, 0.42, 14), (1.14, 1.84, 190, 0.44, 12)): bough(q, x, y, t, l, dr, 0.8)
    q.wet(0.0012, 0.012); q.relief(0.40); q.hardware(); q.lay(p, deep=1.22, pure=1.06)
