# the crosswalk, 14.1 m by 3.6 with its two white lines: water in long slanting bands, seven flowers seen from above, dark leaves, everything with a dark outline
import math
SIZE, PX, SEED = (14.1, 3.6), 52, 8
INK = '#1a1530'
def petal(p, x, y, a, l, w, c, vein=None):
    with p.turned(x, y, a):
        P = [(0.05, 0), (0.30 * l, 0.42 * w), (0.66 * l, 0.50 * w), (0.90 * l, 0.22 * w), (l, 0.0), (0.88 * l, -0.24 * w), (0.64 * l, -0.50 * w), (0.28 * l, -0.40 * w)]; p.shape([(a * 1.03, b * 1.0) for a, b in P], INK, soft=1); p.shape([(0.05 + (a - 0.05) * 0.94, b * 0.88) for a, b in P], c, soft=1)
        if vein: p.line([(0.15 * l, 0), (0.80 * l, 0.02)], (0.035, 0.012), vein); p.line([(0.3 * l, 0.06 * w), (0.68 * l, 0.26 * w)], (0.022, 0.008), vein, soft=0); p.line([(0.3 * l, -0.06 * w), (0.68 * l, -0.26 * w)], (0.022, 0.008), vein)
def broad(p, x, y, a, l, w, c, dark, light):      # one broad petal with a blunt notched tip: a light half and a darker one
    with p.turned(x, y, a):
        P = [(0.04 * l, 0.06 * w), (0.30 * l, 0.40 * w), (0.62 * l, 0.55 * w), (0.88 * l, 0.44 * w), (1.0 * l, 0.20 * w), (0.94 * l, 0.0), (1.0 * l, -0.22 * w), (0.87 * l, -0.46 * w), (0.60 * l, -0.54 * w), (0.28 * l, -0.38 * w), (0.04 * l, -0.06 * w)]
        p.shape([(u * 1.03, v * 1.05) for u, v in P], INK, soft=1); p.shape([(0.05 * l + u * 0.93, v * 0.90) for u, v in P], c, soft=1)
        p.shape([(0.10 * l, 0.0), (0.34 * l, 0.31 * w), (0.62 * l, 0.44 * w), (0.84 * l, 0.36 * w), (0.70 * l, 0.16 * w), (0.40 * l, 0.03 * w)], dark, soft=1)
        for v, e in ((-0.20, 0.72), (-0.05, 0.66)): p.line([(0.26 * l, v * w * 0.6), (e * l, v * w * 1.5)], (0.045, 0.012), light)
def flower(p, x, y, r, n, c, dark, light, turn):
    for i in list(range(0, n, 2)) + list(range(1, n, 2)): broad(p, x, y, turn + i * 360 / n, r * p.r.uniform(0.94, 1.05), r * 6.4 / n, c, dark, light)
    p.disk(x, y, r * 0.25, INK); p.disk(x, y, r * 0.215, '#efe3b8')
    for k in range(18): u = k * math.tau / 18; p.line([(x + r * 0.10 * math.cos(u), y + r * 0.10 * math.sin(u)), (x + r * 0.19 * math.cos(u), y + r * 0.19 * math.sin(u))], 0.018, INK); p.disk(x + r * 0.19 * math.cos(u), y + r * 0.19 * math.sin(u), 0.024, INK)
    p.disk(x, y, r * 0.105, INK); p.disk(x, y, r * 0.085, '#e2b22e')
def paint(p):
    R = p.r; p.fill('#133c80')
    for i in range(34):      # the currents
        x = -2 + i * 0.52 + R.uniform(-0.2, 0.2); h = R.uniform(0.10, 0.26); c = R.choice(['#2b6fb4', '#3b8cca', '#1d57a2', '#7fb6dc', '#2b6fb4', '#dfeaf2']); P = [(x, 0.1), (x + 0.7, 0.9 + R.uniform(-0.15, 0.15)), (x + 1.7, 1.7 + R.uniform(-0.2, 0.2)), (x + 2.4, 2.6 + R.uniform(-0.15, 0.15)), (x + 3.4, 3.5)]; p.line(P, h if c != '#dfeaf2' else h * 0.45, c, soft=1, thin=1)
    for x, y, r in ((2.95, 2.35, 0.34), (7.35, 1.05, 0.30), (11.25, 2.55, 0.32)): [p.arc(x, y, r * k, 200, 470, 0.05, c) for k, c in ((1, '#dfeaf2'), (0.66, '#7fb6dc'), (0.34, '#dfeaf2'))]
    for x, y, a, l in ((0.35, 0.95, 20, 1.2), (1.75, 1.35, 120, 1.1), (1.9, 2.85, -10, 1.2), (4.35, 0.75, 10, 1.3), (4.1, 2.9, 170, 1.1), (6.15, 0.95, 205, 1.1), (8.2, 1.55, 80, 1.2), (8.1, 2.9, 175, 1.2), (10.3, 2.3, 10, 1.2), (9.9, 0.8, 170, 1.2), (12.2, 1.4, 60, 1.1), (12.0, 2.85, 170, 1.1), (13.0, 0.6, 15, 1.2)): petal(p, x, y, a, l, 0.62, R.choice(['#2f6e36', '#275c33', '#3b8040']), '#7fb06a')
    PINK, WINE, VIO = ('#e2688f', '#b3264f', '#f6b9c9'), ('#c02f5c', '#7d1640', '#ee8fab'), ('#9a72bd', '#5d3288', '#cdb4e0')
    for x, y, r, n, c, t in ((0.85, 2.62, 1.30, 6, VIO, 12), (3.05, 0.92, 1.42, 7, PINK, 20), (5.25, 2.35, 1.40, 6, WINE, 38), (9.05, 2.72, 1.38, 7, PINK, 26), (10.95, 0.98, 1.26, 6, WINE, 10), (13.25, 2.05, 1.44, 6, VIO, 44)): flower(p, x, y, r, n, *c, t)
    for x, y, a, c in ((6.95, 1.25, 65, VIO), (7.75, 0.75, -40, VIO), (7.3, 2.35, 150, PINK)): broad(p, x, y, a, 0.72, 0.62, *c)      # loose petals on the water
    p.rect(0, 0, 14.1, 0.30, '#d9dad8'); p.rect(0, 3.30, 14.1, 3.6, '#d9dad8'); p.rect(0, 0.29, 14.1, 0.31, INK, much=0.5); p.rect(0, 3.29, 14.1, 3.31, INK, much=0.5)
    for i in range(34): x = R.choice([1.6, 3.2, 5.2, 6.8, 8.6, 10.2, 12.0]) + R.uniform(-0.35, 0.35); p.line([(x, 0), (x + R.uniform(-0.1, 0.1), 3.6)], R.uniform(0.08, 0.2), '#303236', much=0.06)      # where the tires run
    p.grain(0.012)
