# A black, glossy cabinet, unrolled: left side, door, right side, back. Night with a fine spray like stars that thickens to a band; at its foot, right round all four sides, stands water, and small drops fall into it. On the door, high up at the right, a small round world hangs free in the dark, houses and firs on it all the way round; low at the left
# the white crown of a splash. Reeds stand round the corner and over the right side, one bent by the drop at its tip. On the back, toward the street, a big round bubble just above the water: a white mountain in it, woods, a lake and a red canoe. On the left side only thin rain. What is where, how large and how the brush goes: our own layout.
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
SIZE, PX, SEED = (2.64, 1.65), 200, 33
D, WW = 0.70, 0.62; F0, R0, B0 = D, D + WW, 2 * D + WW      # where the door, the right side and the back begin
rgb = lambda c: tuple(int(c[i:i + 2], 16) for i in (1, 3, 5)) if isinstance(c, str) else tuple(int(v) for v in c)
def mx(a, b, t): return tuple(x + (y - x) * t for x, y in zip(rgb(a), rgb(b)))
cs, sn = (lambda a: math.cos(math.radians(a))), (lambda a: math.sin(math.radians(a)))
def bend(P, n=8, closed=False):
    N = len(P); at = (lambda i: P[i % N]) if closed else (lambda i: P[max(0, min(N - 1, i))]); R = []
    for i in range(N if closed else N - 1):
        a, b, c, d = at(i - 1), at(i), at(i + 1), at(i + 2)
        for k in range(n): t = k / n; R.append(tuple(0.5 * (2 * b[j] + (c[j] - a[j]) * t + (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j]) * t * t + (3 * b[j] - a[j] - 3 * c[j] + d[j]) * t ** 3) for j in (0, 1)))
    return R if closed else R + [tuple(P[-1])]
def paint(p):
    r = p.r; J = lambda *q: r.uniform(*q); p.fill('#08080b'); WH = ['#f4f5f3', '#e3e9e9', '#c6d3d5', '#ffffff', '#dbe6ee']; draw = lambda: ImageDraw.Draw(p.im)
    def dot(x, y, a, c): X, Y = p.to(x, y); q = a * p.size(); draw().ellipse((X - q, Y - q, X + q, Y + q), fill=rgb(c))
    def wire(P, w, c): p.line(bend(P, 6), w, c, much=0.9)
    arc = lambda x, y, a, b, t0, t1, w, c, dry=0.35, much=0.9: p.brush([(x + a * cs(t0 + (t1 - t0) * i / 6), y + b * sn(t0 + (t1 - t0) * i / 6)) for i in range(7)], w, c, dry=dry, vary=0.16, much=much)
    # the spray: everywhere a little, and a band of it that climbs slantwise round the cabinet
    band = lambda x: 0.95 + 0.36 * math.sin(x / 2.64 * 2 * math.pi + 2.2)
    for _ in range(620): x, y = J(0, 2.64), J(0.30, 1.63); k = math.exp(-((y - band(x)) / 0.17) ** 2); r.random() < 0.22 + 0.78 * k and dot(x, y, 0.0007 + 0.0040 * r.random() ** 6, r.choice(['#e9ecee', '#c9d2d6', '#9fb3ba', '#f4f4f2', '#d9c9a4']))
    for _ in range(26): x = J(0, 2.64); y = band(x) + r.gauss(0, 0.16); a = J(0.006, 0.017); [dot(x, y, a * k, c) for k, c in ((1.0, '#10272c'), (0.7, '#1d4a50'), (0.42, '#4f8489'), (0.18, '#e6eeee'))]
    # the water at the foot, all round: long loose strokes, dark below, light where rings run out
    top = lambda x: 0.226 + 0.010 * math.sin(x * 9.5 + 1) + 0.006 * math.sin(x * 23); p.shape([(-0.1, -0.1)] + [(x / 40, top(x / 40)) for x in range(-4, 110)] + [(2.75, -0.1)], '#0d2450')
    for i in range(70): t = i / 70; y = 0.225 * (1 - t) ** 0.8 * 1.0 - 0.01; x = J(-0.3, 2.5); l = J(0.25, 0.8); p.brush([(x, y + J(-0.006, 0.006)), (x + l / 2, y + J(-0.012, 0.012)), (x + l, y + J(-0.006, 0.006))], J(0.018, 0.045), r.choice(['#0f2f68', '#173a78', '#123a52', '#1f4f98', '#0b2450', '#2f63b0']), dry=0.35, vary=0.18, much=0.9)
    for i in range(46): x = J(0, 2.6); y = J(0.03, 0.225); l = J(0.05, 0.22); p.brush([(x, y), (x + l / 2, y + J(-0.004, 0.004)), (x + l, y)], J(0.004, 0.012), r.choice(['#8fb7dc', '#c9dfee', '#5f97c8', '#2f7d6e', '#dfeaf2']), dry=0.6, vary=0.2, much=0.8)
    for i in range(30): x = J(-0.05, 2.6); l = J(0.05, 0.20); p.brush([(x, top(x) - 0.004), (x + l / 2, top(x + l / 2) - 0.004), (x + l, top(x + l) - 0.004)], J(0.004, 0.009), r.choice(['#5f97c8', '#8fb7dc', '#2f63b0', '#c9dfee']), dry=0.6, vary=0.2, much=0.75)
    def rings(x, y, a, n, much=0.9):      # rings that run out from where something fell in
        for i in range(n): k = (i + 1) / n; q = a * k; [arc(x + J(-0.004, 0.004), y, q, q * 0.20, t, t + J(50, 110), 0.012 * (1.15 - 0.6 * k), r.choice(['#eef3f6', '#b9d3e6', '#8fb7dc']), 0.55, much * (1.1 - 0.5 * k)) for t in (J(0, 40), J(120, 170), J(200, 260), J(290, 330))]
    # a drop: its middle, high, wide, leaning; wide low ones are flattened. inside(m) paints the world, then comes its thin skin
    def drop(cx, cy, h, w, tilt, inside=None, flat=0.0, seed=1):
        half = lambda t: w / 2 * ((1 - abs(2 * t - 1) ** 2.2) ** 0.5 if flat else math.sin(math.pi * min(1, t) ** 0.60) ** 0.85 * (1 - 0.14 * t)); O = [(half(i / 40), (i / 40 - 0.5) * h) for i in range(41)]; O += [(-a, b) for a, b in O[::-1]]
        with p.turned(cx, cy, tilt):
            m = Image.new('L', (p.W, p.H), 0); ImageDraw.Draw(m).polygon([p.to(*q) for q in O], fill=255); old = p.clip; p.clip = m
            if inside: inside(w, h)
            else:
                p.fill('#17386e'); [p.brush([(-w * 0.6, h * J(-0.5, 0.5)), (0, h * J(-0.5, 0.5)), (w * 0.6, h * J(-0.5, 0.5))], w * J(0.10, 0.24), r.choice(['#2f63b0', '#8fb7dc', '#0f2450', '#dfeaf2', '#2f7d6e', '#c98a6a']), dry=0.4, vary=0.2, much=0.85) for _ in range(9)]
            p.clip = old; s = p.size(); B = np.asarray(m.filter(ImageFilter.GaussianBlur(max(1, w * 0.035 * s))), 'f4') / 255; M = np.asarray(m, 'f4') / 255; rim = np.clip((1 - B) * 1.9, 0, 1) * M; y = np.arange(p.H)[:, None]; Y0 = p.to(0, 0)[1]; low = np.clip((y - Y0) / (h * s / p.k * p.k * 0.5) * 0.5 + 0.5, 0, 1); A = p.arr(); A += (np.array(rgb('#e8edf0'), 'f4') - A) * (rim * (0.35 + 0.60 * low))[..., None]; p.put(A)
        return O
    def world(cx, cy, R):      # a small round world, houses and firs on every side of it, round it the last light in loose dry strokes
        for i in range(58): t = (i / 58) ** 0.85; t = 1 - t; q = R * (1.10 + 0.92 * t + J(-0.05, 0.05)); a = J(0, 360); arc(cx + R * J(-0.10, 0.10), cy + R * J(-0.10, 0.10), q * J(0.94, 1.06), q * J(0.94, 1.06), a, a + J(18, 62), R * J(0.08, 0.24), mx(r.choice(['#f0cf8c', '#e39a5c', '#d9788c', '#eab27a']), r.choice(['#4a4f9a', '#24407e', '#5a3f78']), min(1, t * 1.25)), 0.45 + 0.45 * t, 0.92 - 0.42 * t)
        p.disk(cx, cy, R, '#24569c')
        for i in range(26): a = J(0, 360); q = R * J(0.12, 0.90); arc(cx, cy, q, q, a, a + J(40, 110), R * J(0.12, 0.26), r.choice(['#2f63b0', '#1f4f98', '#4f93cf', '#8fb7dc', '#1f4f98']), 0.35, 0.92)
        for a, l, q in ((8, 46, 0.86), (72, 60, 0.82), (150, 34, 0.88), (196, 70, 0.80), (290, 52, 0.86), (40, 30, 0.52), (215, 44, 0.46)): [arc(cx, cy, R * (q + J(-0.05, 0.05)), R * (q + J(-0.05, 0.05)), a + J(-6, 6), a + l + J(-6, 6), R * J(0.12, 0.20), r.choice(['#2f7d56', '#4f8f4a', '#7fa650', '#c9b36a']), 0.4, 0.95) for _ in range(3)]
        for a in (0, 14, 27, 66, 78, 113, 122, 133, 171, 180, 214, 224, 262, 271, 300, 311, 344):
            with p.turned(cx + R * 0.96 * cs(a), cy + R * 0.96 * sn(a), a - 90 + J(-4, 4), R * 0.44 * J(0.75, 1.30)): p.line([(0, -0.1), (0, 0.3)], 0.13, '#4a3222'); [p.shape([(-0.40 + 0.10 * j, 0.20 + 0.32 * j), (0.40 - 0.10 * j, 0.20 + 0.32 * j), (J(-0.04, 0.04), 0.84 + 0.30 * j)], c) for j, c in enumerate(('#1f5a44', '#2f7d56', '#4f9a62'))]
        for a, k, c, f in ((97, 1.20, '#b23a3a', '#efe6d4'), (46, 0.92, '#2f63b0', '#e9d3a4'), (152, 1.0, '#7a3f5a', '#dfe4e6'), (197, 0.90, '#c9782f', '#efe6d4'), (243, 1.08, '#3f6f5a', '#e9d9bf'), (286, 0.88, '#b23a3a', '#d3dbe2'), (328, 1.0, '#c9b36a', '#c9574a')):
            with p.turned(cx + R * 0.99 * cs(a), cy + R * 0.99 * sn(a), a - 90 + J(-4, 4), R * 0.35 * k):
                e = lambda: J(-0.05, 0.05); p.shape([(-0.62 + e(), -0.14), (0.55 + e(), -0.14), (0.55, 0.92 + e()), (-0.60, 0.90 + e())], f); p.shape([(0.55, -0.14), (0.74, -0.06), (0.74, 0.88), (0.55, 0.92)], mx(f, '#30344a', 0.5)); p.shape([(-0.86, 0.86 + e()), (0.86, 0.86), (0.02 + e(), 1.66)], c); p.shape([(-0.36, 0.30), (-0.04, 0.30), (-0.04, 0.64), (-0.36, 0.64)], '#f4c84e'); p.shape([(0.14, -0.12), (0.38, -0.12), (0.38, 0.50), (0.14, 0.50)], '#3a2a40')
    def valley(w, h):      # a white mountain in the morning, woods up its feet, a lake that comes toward us, on it a red canoe
        p.fill('#3d5f97')
        for i in range(30): t = r.random(); y = h * (0.50 - 0.42 * t); arc(0, -h * 0.75, w * J(0.55, 0.75), y + h * 0.75, J(40, 80), J(100, 145), h * J(0.05, 0.10), mx(r.choice(['#6f86bd', '#4a5fa0', '#8a7ab0']), r.choice(['#f0cf8c', '#eab27a', '#e3a0a4']), t), 0.4, 0.9)
        M = [(-w * 0.62, -h * 0.02), (-w * 0.30, h * 0.16), (-w * 0.10, h * 0.33), (0.0, h * 0.355), (w * 0.08, h * 0.31), (w * 0.24, h * 0.14), (w * 0.62, -h * 0.04)]; p.shape(M, '#8fa6c4')
        with p.inside(M):
            for i in range(34): x = J(-0.30, 0.28) * w; y = h * (0.35 - abs(x) / w * 0.85) + J(-0.02, 0.0) * h; s = 1 if x > 0 else -1; p.brush([(x, y), (x + s * J(0.01, 0.05) * w, y - h * J(0.05, 0.12)), (x + s * J(0.04, 0.12) * w, y - h * J(0.12, 0.24))], w * J(0.012, 0.030), r.choice(['#f7f8f6', '#e9eef2', '#c9d6e4', '#7f98bc']) if x < 0.02 * w else r.choice(['#c9d6e4', '#8fa6c4', '#6f88b0', '#e9eef2']), dry=0.45, vary=0.12, much=0.92)
        for i in range(60): t = i / 60; x = J(-0.55, 0.55) * w; y = h * (0.03 - 0.14 * t - 0.10 * (abs(x) / w)); k = h * (0.07 + 0.07 * t) * J(0.8, 1.2); p.shape([(x - k * 0.26, y - k * 0.3), (x + k * 0.26, y - k * 0.3), (x + J(-0.1, 0.1) * k, y + k * 0.75)], mx('#4f7f7a', r.choice(['#143f38', '#1f5a44', '#2a6b48']), t))
        LK = [(-w * 0.16, -h * 0.125), (w * 0.10, -h * 0.125), (w * 0.02, -h * 0.20), (w * 0.60, -h * 0.34), (w * 0.60, -h * 0.60), (-w * 0.60, -h * 0.60), (-w * 0.55, -h * 0.30), (-w * 0.14, -h * 0.20)]; p.shape(LK, '#2f63b0', soft=1)
        with p.inside(LK, soft=1):
            for i in range(30): x = J(-0.6, 0.3) * w; y = h * J(-0.52, -0.13); l = w * J(0.12, 0.5); p.brush([(x, y), (x + l / 2, y + J(-0.006, 0.006)), (x + l, y)], h * J(0.012, 0.035), r.choice(['#8fb7dc', '#c9dfee', '#4f93cf', '#1f4f98', '#eab27a', '#f3f6f7', '#2f7d6e']), dry=0.5, vary=0.16, much=0.85)
        x, y, k = w * 0.13, -h * 0.315, w * 0.15; p.shape([(x - k, y + k * 0.24), (x - k * 0.72, y - k * 0.04), (x + k * 0.70, y - k * 0.06), (x + k, y + k * 0.22), (x + k * 0.6, y + k * 0.10), (x - k * 0.6, y + k * 0.12)], '#b5302c'); p.line([(x - k * 0.95, y + k * 0.24), (x, y + k * 0.09), (x + k * 0.95, y + k * 0.22)], k * 0.05, '#f0d9b0', soft=1); p.shape([(x - k * 0.16, y + k * 0.06), (x + k * 0.10, y + k * 0.06), (x + k * 0.05, y + k * 0.46), (x - k * 0.10, y + k * 0.46)], '#27304a'); p.disk(x - k * 0.02, y + k * 0.56, k * 0.105, '#8a5a40'); p.line([(x - k * 0.32, y + k * 0.42), (x + k * 0.42, y - k * 0.20)], k * 0.045, '#d8b070')
        for i, c in enumerate(('#f2f2ee', '#c8352e', '#e6cf52', '#f2f2ee')): a, q = 58 + 17 * i, 0.80 + 0.05 * (i % 3); wire([(w * 0.5 * q * cs(a + 9 * j), h * 0.5 * q * sn(a + 9 * j) + J(-0.012, 0.012) * h) for j in range(5)], 0.0018, c)
    def fall(x, y, h, w, t=0):      # a small drop and the faint trail behind it
        p.line([(x, y + h * 0.42), (x - 0.0006 * t, y + h * 0.5 + h * 0.75)], (w * 0.20, 0.001), '#234a5e', soft=1, much=0.55); drop(x, y, h, w, t)
    # ---- the door
    x0, y0 = F0 + 0.200, 0.128; rings(x0, y0 - 0.018, 0.225, 6)      # the splash: a crown of white paint
    for i in range(17):
        a = 180 * (i + 0.5) / 17 + J(-4, 4); lx = cs(a); hi = 0.190 + 0.150 * sn(a) * J(0.55, 1.15) + J(0, 0.06); bx = x0 + 0.082 * lx; ex = x0 + (0.125 + 0.035 * abs(lx)) * lx * J(0.9, 1.15); p.line([(bx, y0 - 0.015 * sn(a)), (bx + (ex - bx) * 0.35, y0 + hi * 0.55), (ex, y0 + hi)], (0.026, 0.0045), r.choice(WH), soft=1, much=J(0.78, 0.96)); dot(ex + 0.004 * lx, y0 + hi + 0.006, J(0.004, 0.0090), r.choice(WH)); [dot(ex + lx * J(0.0, 0.08), y0 + hi + J(0.01, 0.14), J(0.0015, 0.0050), r.choice(WH)) for _ in range(3)]
    p.shape([(x0 - 0.092, y0 + 0.004), (x0 - 0.076, y0 + 0.082), (x0 - 0.038, y0 + 0.054), (x0, y0 + 0.090), (x0 + 0.037, y0 + 0.052), (x0 + 0.078, y0 + 0.084), (x0 + 0.092, y0 + 0.004), (x0, y0 - 0.022)], '#dbe6ee', soft=1, much=0.75); p.oval(x0, y0 + 0.004, 0.072, 0.014, '#5f97c8', much=0.8)
    for i in range(9): x = J(-0.07, 0.07); p.brush([(x0 + x, y0 + 0.01), (x0 + x * 1.12, y0 + 0.07), (x0 + x * 1.3, y0 + J(0.11, 0.17))], J(0.006, 0.012), r.choice(['#8fb7dc', '#b9d3e6', '#ffffff', '#6f9cc8']), dry=0.5, vary=0.15, much=0.75)
    world(F0 + 0.375, 1.225, 0.130)
    for q in ((0.085, 1.440, 0.125, 0.072, 5), (0.265, 0.830, 0.115, 0.066, -4), (0.190, 0.640, 0.078, 0.044), (0.520, 0.760, 0.095, 0.054, 3)): fall(F0 + q[0], *q[1:])
    # ---- the right side: reeds out of the water, from the door round the corner, one bent by the drop at its tip
    for i in range(18): x = F0 + 0.475 + 0.039 * i + J(-0.012, 0.012); h = J(0.34, 0.92) * (0.62 if i < 4 else 1); s = J(-0.13, 0.15); c = r.choice(['#2f7d56', '#4f9a62', '#1f5a44', '#8fb06a', '#c9b36a', '#5f8f5a']); p.line([(x, 0.13 + J(-0.02, 0.03)), (x + s * 0.25, 0.14 + h * 0.55), (x + s, 0.14 + h)], (0.013, 0.0015), c, soft=1, much=0.95)
    p.line([(R0 + 0.36, 0.15), (R0 + 0.30, 0.75), (R0 + 0.32, 1.12), (R0 + 0.43, 1.27), (R0 + 0.545, 1.215)], (0.017, 0.003), '#5fa56a', soft=1); [p.line([(R0 + x, 0.15), (R0 + x + 0.012, h)], (0.006, 0.004), '#8a9a5a') or p.line([(R0 + x + 0.012, h - 0.02), (R0 + x + 0.013, h + 0.095)], 0.021, '#7a4a30') for x, h in ((0.17, 0.80), (0.235, 0.98), (0.50, 0.66))]
    drop(R0 + 0.550, 1.085, 0.235, 0.140, 3); rings(R0 + 0.55, 0.115, 0.13, 4, 0.8); rings(R0 + 0.20, 0.06, 0.10, 3, 0.6)
    # ---- the back, toward the street
    rings(B0 + 0.30, 0.105, 0.29, 7); drop(B0 + 0.300, 0.655, 0.54, 0.550, 0, valley, flat=1)
    for q in ((0.120, 1.330, 0.105, 0.060, -5), (0.300, 1.180, 0.070, 0.040), (0.500, 1.420, 0.130, 0.076, 4), (0.440, 1.090, 0.050, 0.028)): fall(B0 + q[0], *q[1:])
    # ---- the left side: thin rain
    for i in range(30): x, y, l = J(0.03, 0.66), J(0.33, 1.50), J(0.05, 0.16); p.line([(x, y), (x + l * 0.10, y + l)], (0.0040, 0.001), r.choice(WH), much=0.62); dot(x, y - 0.001, J(0.0022, 0.0042), r.choice(['#dbe6ee', '#8fb7dc', '#f4f5f3']))
    for x, y, a in ((0.16, 0.13, 0.09), (0.42, 0.07, 0.11), (0.58, 0.16, 0.07)): rings(x, y, a, 3, 0.8)
    # slits for air in the door, below the film
    A = p.arr(); k, H = p.k, p.H
    for a in (0.150, 0.262, 0.374):
        for i in range(8): x, y = F0 + a, 0.36 + i * 0.026; s = slice(int(x * k), int((x + 0.082) * k)); A[int(H - (y + 0.009) * k):int(H - y * k), s] *= 0.45; A[int(H - (y + 0.018) * k):int(H - (y + 0.012) * k), s] = A[int(H - (y + 0.018) * k):int(H - (y + 0.012) * k), s] * 0.8 + 34
    p.put(A)
