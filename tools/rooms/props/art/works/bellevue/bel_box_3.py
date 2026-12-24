# Lily leaves from above, each with its notch, its veins, a thin pale edge and a black shadow in the water, colored as if a photograph had been turned inside out; an open lily, white with violet shadows and a red heart, and its picture in the water. Places, sizes and colors are our own.
import importlib.util as iu, math, pathlib
import numpy as np
_s = iu.spec_from_file_location('brushes', pathlib.Path(__file__).with_name('_brushes.py')); B = iu.module_from_spec(_s); _s.loader.exec_module(B)
PARTS, PX = {'big': B.sheet_size(B.BIG)}, 170
C, S, R = math.cos, math.sin, math.radians
SKY = (['#1f6fd0', '#2f9be0', '#38b8e4', '#46c8c8', '#7ad04a', '#3aa8e0'], '#134a9a', '#c8f0f4'); AMBER = (['#c8451c', '#e0701c', '#e89a20', '#d8c02a', '#e8862a', '#c8351c'], '#8a2414', '#f8d890'); WINE = (['#7a2040', '#a83a5a', '#c04a6a', '#b06a50', '#d87a8a', '#8a2a50'], '#5a1230', '#f0b0b8'); TURQ = (['#1f9ab0', '#2ab8c0', '#48cfc0', '#3ac0d8', '#58d0a0', '#2aa8c8'], '#127080', '#d0f4e8')
LIME = (['#3a7a1c', '#5aa81f', '#7ac83a', '#a8d02a', '#6ab82a', '#c84a2a'], '#2a4a14', '#e8f09a'); PLUM = (['#6a1f8a', '#9a2fa8', '#c03ab0', '#d84a8a', '#a84ac8', '#7a3ab8'], '#4a1060', '#f0b8f0'); OLIVE = (['#6a5a20', '#8a7a2a', '#a8603a', '#b04a50', '#8a8a34', '#7a3a3a'], '#4a3018', '#e0c890'); BLUE = (['#2a4ac8', '#3a6ae0', '#4a8ae8', '#6a7ae0', '#58b0e8', '#3a58d0'], '#1a2a80', '#c8d8f8')
def pad(q, x, y, r, notch, col, spots=None, squash=1.0, lean=0.0):      # a leaf: its notch looks toward `notch`
    d = q.r; cs, vein, rim = col; ph = [d.uniform(0, 6.28) for _ in range(3)]; w = d.uniform(9, 17); hub = (0.10 * C(R(notch)) * r, 0.10 * S(R(notch)) * r)
    def edge(a, k=1.0): z = 1 + 0.020 * math.sin(3 * R(a) + ph[0]) + 0.014 * math.sin(7 * R(a) + ph[1]) + 0.007 * math.sin(13 * R(a) + ph[2]); return r * z * k * C(R(a)), r * z * k * S(R(a)) * squash
    P = [edge(notch + w + (360 - 2 * w) * i / 60) for i in range(61)]; P = [edge(notch + w * 0.75, 0.97)] + P + [edge(notch - w * 0.75, 0.97), (hub[0] * 1.6, hub[1] * 1.6)]
    with q.turned(x, y, lean):
        with q.turned(-0.010, -0.016): q.shape([(a * 1.035, b * 1.035) for a, b in P], '#04061a', much=0.92)
        def rays(X, Y): a = np.arctan2(Y - hub[1], X - hub[0]); u = np.hypot(X - hub[0], Y - hub[1]) / r; return 0.38 * np.sin(a * 17 + 3 * np.sin(a * 5 + ph[0]) + ph[1]) * np.clip(u * 1.5, 0, 1) + 0.9 * (u - 0.55)
        q.mottle(P, cs, 0.075, soft=0, contrast=1.05, octaves=3, more=rays)
        with q.inside(P):
            n = d.choice([13, 14, 15, 16])
            for i in range(n):
                a = notch + 24 + (312) * i / (n - 1) + d.uniform(-3, 3); b = d.uniform(-6, 6); p1, p2 = edge(a + b * 0.4, 0.55), edge(a + b, 0.97); q.line([hub, ((hub[0] + p1[0]) / 2, (hub[1] + p1[1]) / 2), p1, p2], (0.0062, 0.0020), vein, much=0.62)
                for s in (-1, 1): t = d.uniform(0.55, 0.72); f = edge(a + b * t * 0.7, t); e = edge(a + b + s * d.uniform(7, 11), 0.96); q.line([f, ((f[0] + e[0]) / 2 + d.uniform(-0.003, 0.003), (f[1] + e[1]) / 2), e], (0.0036, 0.0014), vein, much=0.5)
            for _ in range(7): a = d.uniform(0, 360); k = d.uniform(0.35, 0.8); f, e = edge(a, k), edge(a + d.uniform(-10, 10), k + 0.16); q.ribbon([f, e], [0.004, d.uniform(0.010, 0.022), 0.004], rim, much=0.30, streak=0.1, dry=0.3)
            if spots:
                for _ in range(int(150 * (r / 0.17) ** 2)): a = d.gauss(d.choice([40, 200, 300]), 30); k = d.uniform(0.25, 0.95); f = edge(a, k); s = d.uniform(0.003, 0.012); q.shape(B.ring(f[0], f[1], s * 1.3, s * 0.8, d.uniform(0, 180), 9), d.choice(spots), much=0.92, soft=1, n=2)
            q.disk(hub[0], hub[1], 0.013, vein, much=0.75)
        q.line(P + [P[0]], 0.0042, rim, soft=0, much=0.92)
def lily(q, x, y, s=1.0, turn=0, heart=True):      # seen from the side and a little from above; below it its picture in the water
    d = q.r
    def flower(mirror):
        m = -1 if mirror else 1; A = [(-86, 0.118, 0.046), (86, 0.112, 0.044), (-66, 0.140, 0.052), (64, 0.136, 0.050), (-44, 0.150, 0.054), (40, 0.150, 0.056), (-20, 0.158, 0.054), (18, 0.160, 0.056), (-56, 0.118, 0.046), (54, 0.115, 0.046), (-30, 0.126, 0.048), (30, 0.122, 0.048), (0, 0.136, 0.052)]
        for i, (a, l, w) in enumerate(A):
            a += d.uniform(-4, 4); t = 90 - a if m > 0 else -90 + a; c = [(0, '#7a3ab0'), (0.35, '#b99ae0'), (0.7, '#f1ecf8'), (1, '#ffffff')] if m > 0 else [(0, '#2a1a78'), (0.5, '#5a3ac0'), (1, '#8a5ad8')]
            if m > 0: q.petal(0.0006 * a, 0.012 * m, t, l * 1.04, w * 1.16, '#0a0a2a', tip=0.12, broad=0.55, foot=0.5, streak=0, much=0.55)
            q.petal(0.0006 * a, 0.012 * m, t, l, w, c, c2='#d8c8f0' if m > 0 else '#3a2a98', tip=0.10, broad=0.55, foot=0.5, streak=0.10, bend=a * 0.0009 * m, thick=0.8, shade=-0.10 if a > 0 else 0.10, much=1.0 if m > 0 else 0.86)
            if m > 0 and i > 3:
                for _ in range(5): k, u = d.uniform(0.15, 0.55), d.uniform(-0.3, 0.3) * w; q.dab(0.0006 * a + C(R(t)) * l * k - S(R(t)) * u, 0.012 + S(R(t)) * l * k + C(R(t)) * u, t + d.gauss(0, 8), d.uniform(0.016, 0.034), d.uniform(0.003, 0.007), d.choice(['#8a50c0', '#5a2a90', '#c04a8a', '#2a1440']), much=0.8, dry=0.3)
        if m > 0 and heart:
            for _ in range(46): a, k = d.gauss(0, 34), d.uniform(0.025, 0.072); q.dab(k * S(R(a)), 0.020 + k * C(R(a)), 90 - a, d.uniform(0.012, 0.026), 0.0055, d.choice(['#d8281c', '#e8501c', '#f0a02a', '#b01430', '#f0c040']), ends='round', thick=0.6)
        if m > 0:
            for a, l, w in ((-74, 0.110, 0.040), (72, 0.105, 0.040), (-34, 0.080, 0.040), (30, 0.078, 0.042), (-4, 0.070, 0.044)): q.petal(0.0004 * a, 0.004, 90 - a, l, w, [(0, '#8a4ac0'), (0.4, '#c8a8ea'), (1, '#fbf6ff')], c2='#e8daf8', tip=0.12, broad=0.5, foot=0.6, streak=0.08, thick=0.8, bend=a * 0.0014)
    with q.turned(x, y, turn, s):
        with q.turned(0, -0.028, 0, 0.92, sy=0.62): flower(True)
        for _ in range(26): X, Y = d.gauss(0, 0.06), -d.uniform(0.03, 0.11); q.dab(X, Y, d.gauss(0, 8), d.uniform(0.02, 0.06), 0.004, d.choice(['#141c58', '#8a6ae0', '#0c1244']), much=0.55, dry=0.3)
        flower(False)
def paint(p, part):
    q = B.Wrap(B.BIG, seed=31); d = q.r; w, dp, h = B.BIG; X, Y = q.grid(); q.fill('#131d5c'); q.cloudy(['#0c1440', '#141f62', '#101a54', '#1a2a7a', '#0e174c'], 0.20, 1, 0.34, much=0.95)
    for _ in range(150): q.dab(d.uniform(-0.7, 3.0), d.uniform(0, 2.33), d.gauss(10, 40), d.uniform(0.06, 0.20), d.uniform(0.01, 0.03), d.choice(['#080c2c', '#1c2f86', '#0a1038', '#17266e']), much=0.5, dry=0.4, bend=d.uniform(-0.2, 0.2))
    for P in ([(0.50, 1.16), (0.47, 1.02), (0.55, 0.90), (0.52, 0.80)], [(0.13, 0.86), (0.08, 0.74), (0.12, 0.66)], [(0.93, 1.20), (0.99, 1.10), (0.95, 1.00)], [(1.50, 0.95), (1.44, 0.80), (1.50, 0.66)], [(2.40, 1.05), (2.34, 0.90), (2.42, 0.74)]): q.line(P, (0.010, 0.004), '#0a4a78', much=0.9); q.line([(x + 0.002, y + 0.002) for x, y in P], (0.005, 0.002), '#3ab0c0', much=0.8)
    front = [(0.215, 1.010, 0.205, 210, AMBER, None), (0.590, 0.330, 0.205, 100, SKY, None), (0.150, 0.500, 0.150, 330, TURQ, ['#d8281c', '#e8401c', '#c01c1c']), (0.965, 0.560, 0.160, 150, WINE, None), (0.610, 1.325, 0.150, 285, LIME, None), (0.985, 1.395, 0.185, 235, PLUM, None), (0.300, 1.560, 0.175, 255, SKY, None), (0.965, 0.175, 0.170, 75, TURQ, None), (0.215, 0.145, 0.125, 20, OLIVE, None), (1.150, 0.905, 0.135, 170, LIME, None), (0.490, 0.700, 0.098, 40, AMBER, ['#c8281c', '#a81c1c']), (-0.015, 0.775, 0.120, 15, WINE, None), (0.680, 1.840, 0.190, 120, AMBER, None), (0.250, 2.060, 0.170, 330, PLUM, None), (0.980, 2.080, 0.180, 200, SKY, None)]
    rest = []; t = 0
    while len(rest) < 34 and t < 4000:
        t += 1; r = d.uniform(0.085, 0.205); x, y = d.uniform(-0.70, 2.98), d.uniform(0.08, 1.62)
        if -0.02 - r < x < w + r + 0.02 or any(math.hypot(x - a, y - b) < (r + c) * 0.93 for a, b, c, *_ in rest + front) or math.hypot(x - 1.50, y - 0.72) < r + 0.13 or math.hypot(x - 2.42, y - 0.98) < r + 0.13 or math.hypot(x + 0.36, y - 1.12) < r + 0.12: continue
        k = d.choice([SKY, AMBER, WINE, TURQ, LIME, PLUM, OLIVE, BLUE]); rest.append((x, y, r, d.uniform(0, 360), k, ['#d8281c', '#e8401c'] if k is TURQ and d.random() < 0.6 else None))
    for x, y, r, n, k, sp in rest + front: pad(q, x, y, r, n, k, sp, squash=d.uniform(0.86, 1.0), lean=d.uniform(-25, 25))
    lily(q, 0.775, 0.860, 1.02, -6); lily(q, 1.50, 0.70, 0.86, 8); lily(q, 2.42, 0.96, 0.95, -4); lily(q, -0.36, 1.10, 0.86, 5, heart=False)
    q.wet(0.0016, 0.015); q.relief(0.18); q.hardware(); q.lay(p, deep=1.30, pure=1.02)
