# Flat color on the road's own gray, laid with stencils: between two shapes a little of the road stays bare. An arm from the upper left corner and one from the lower right, eight fingers that lie in turn over the other's hand, two thumbs that cross; nine flowers of nine kinds. Then the years: tires have worn the paint thin in their tracks. All drawn by us.
import math
import numpy as np
from scipy import ndimage as nd
SIZE, PX, SEED = (11.1, 10.8), 50, 6
ROAD, PURPLE, BLUE, NAIL, GREEN, DEEP = '#7d8286', '#560f6c', '#1a2cc0', '#c01e2e', '#8db81c', '#0c7440'
C, S, R = math.cos, math.sin, math.radians
def finger(p, P, w, c, shade):
    p.line(P, (w + 0.13, w * 0.88 + 0.13), ROAD, soft=1); p.line(P, (w, w * 0.88), c, soft=1); (a, b), (x, y) = P[-2], P[-1]; t = math.atan2(y - b, x - a); p.line([(u + 0.13 * w, v - 0.36 * w) for u, v in P], (w * 0.10, w * 0.06), shade, soft=1)
    p.oval(x + 0.05 * C(t), y + 0.05 * S(t), w * 0.50, w * 0.31, NAIL, math.degrees(t)); p.oval(x + 0.09 * C(t) - 0.04 * S(t), y + 0.09 * S(t) + 0.04 * C(t), w * 0.22, w * 0.07, '#e8808a', math.degrees(t))
def hands(p):      # u: along the arms, from the upper left to the lower right corner
    left = [(-9.2, 0.62), (-6.3, 0.80), (-4.4, 0.84), (-3.3, 0.86), (-2.5, 1.16), (-1.6, 1.62), (-0.7, 1.74), (-0.12, 1.45), (0.02, 0.6), (0.02, -0.6), (-0.10, -1.40), (-0.6, -1.86), (-1.6, -1.78), (-2.5, -1.30), (-3.3, -0.90), (-4.5, -0.98), (-6.4, -1.46), (-9.2, -2.00)]
    right = [(9.4, 1.42), (7.2, 0.98), (5.2, 0.62), (3.9, 0.72), (3.0, 1.04), (2.0, 1.58), (0.9, 1.80), (0.16, 1.55), (0.02, 0.6), (0.02, -0.6), (0.14, -1.42), (0.8, -1.80), (1.8, -1.66), (2.8, -1.18), (3.7, -0.98), (4.9, -1.10), (6.8, -0.86), (9.4, -0.90)]
    for P, c, d, k in ((left, PURPLE, BLUE, -1), (right, BLUE, PURPLE, 1)): p.shape([(a + 0.0, b - 0.10) for a, b in P], ROAD, soft=1); p.shape(P, d, soft=1); p.shape([(a, b + (0.20 if i > len(P) / 2 else -0.02)) for i, (a, b) in enumerate(P)], c, soft=1)
    # bracelets: three thin ones on one arm, a broad one on the other
    for u, c in ((-4.62, '#f0ea3c'), (-4.88, '#cf5524'), (-5.14, '#8db81c')): p.line([(u + 0.10, 0.95), (u - 0.07, 0.0), (u + 0.06, -1.24)], 0.115, c, soft=1)
    p.line([(5.42, 0.78), (5.62, -0.1), (5.40, -1.14)], 0.46, '#e0a81c', soft=1); [p.disk(5.47 + 0.115 * math.cos((v + 0.18) * 1.5), v, 0.085, NAIL) for v in (0.52, 0.17, -0.18, -0.53, -0.88)]
    # the backs of the hands: a line to every knuckle
    for v in (-1.42, -0.60, 0.20, 0.98): p.line([(-2.35, v * 0.50), (-1.6, v * 0.80)], (0.03, 0.07), BLUE, soft=0)
    for v in (-1.01, -0.20, 0.59, 1.36): p.line([(2.45, v * 0.50), (1.75, v * 0.80)], (0.03, 0.07), PURPLE, soft=0)
    # eight fingers, in turn from this hand and from that
    for v, l, k in ((-1.42, 1.22, 1), (-1.01, 1.18, -1), (-0.60, 1.62, 1), (-0.20, 1.60, -1), (0.20, 1.78, 1), (0.59, 1.72, -1), (0.98, 1.55, 1), (1.36, 1.46, -1)): finger(p, [(-0.62 * k, v * 0.97), (0.45 * k, v * 1.0), (l * 0.75 * k, v * 1.02 - 0.03 * k), (l * k, v * 1.0 - 0.09 * k)], 0.41, PURPLE if k > 0 else BLUE, BLUE if k > 0 else PURPLE)
    finger(p, [(-2.02, 1.10), (-1.15, 1.72), (-0.10, 2.10), (0.62, 2.62)], 0.54, PURPLE, BLUE); finger(p, [(2.05, 1.12), (1.15, 1.70), (0.10, 2.18), (-0.50, 2.78)], 0.52, BLUE, PURPLE); p.oval(-2.10, 0.98, 0.52, 0.36, PURPLE, 38); p.oval(2.16, 0.98, 0.52, 0.36, BLUE, -38)      # the roots of the thumbs grow into the hand
def stem(p, P, w=0.17, leaves=()):
    p.line([(x + 0.05, y - 0.09) for x, y in P], w, DEEP, soft=1); p.line(P, w, GREEN, soft=1)
    for x, y, a, l, c in leaves: p.leaf(x, y, l, l * 0.36, a, c, vein=ROAD)
def ringed(p, x, y, n, k, a, b, c, turn=0): [p.oval(x + k * C(R(turn + 360 * i / n)), y + k * S(R(turn + 360 * i / n)), a, b, c, turn + 360 * i / n) for i in range(n)]
def paint(p):
    r = p.r; p.fill(ROAD); [p.disk(r.uniform(0, 11.1), r.uniform(0, 10.8), r.uniform(0.01, 0.05), r.choice(['#74797d', '#878c90', '#6e7376', '#8f9498']), much=0.5) for _ in range(170)]
    # stems first, they come out from under the hands
    stem(p, [(5.9, 5.9), (6.75, 7.1), (7.7, 7.75), (9.15, 8.95)], 0.24, [(7.35, 7.55, 100, 1.05, DEEP), (8.15, 8.05, -22, 1.15, GREEN)]); stem(p, [(5.8, 6.0), (6.2, 7.5), (6.05, 8.6), (6.65, 9.55)], 0.17, [(6.18, 8.15, 28, 0.80, GREEN)]); stem(p, [(6.0, 5.7), (7.5, 6.35), (8.8, 6.25), (9.95, 6.55)], 0.18, [(8.05, 6.36, -52, 0.95, DEEP)]); stem(p, [(5.7, 6.0), (5.35, 7.5), (4.45, 8.75), (4.55, 9.35)], 0.15, [(5.20, 7.75, 62, 0.75, DEEP)])
    stem(p, [(5.2, 5.0), (4.0, 4.3), (2.8, 4.45), (1.45, 5.15)], 0.19, [(3.35, 4.34, 128, 0.95, GREEN), (2.75, 4.46, -118, 0.80, DEEP)]); stem(p, [(5.2, 4.9), (4.35, 3.6), (3.80, 2.85), (3.70, 1.90)], 0.20, [(4.02, 3.10, -28, 0.95, GREEN)]); stem(p, [(5.1, 5.0), (3.7, 3.7), (2.6, 3.05), (1.90, 2.22)], 0.17, [(2.75, 3.12, 176, 0.90, GREEN)]); stem(p, [(5.4, 4.8), (5.35, 3.4), (5.92, 2.55), (6.12, 1.78)], 0.17, [(5.50, 3.00, 20, 0.78, DEEP), (5.92, 2.45, -160, 0.70, GREEN)]); stem(p, [(5.0, 5.1), (3.4, 5.55), (2.6, 6.35), (1.35, 6.95)], 0.14)
    # one: a sunflower. two: a tulip. three: petals in light blue, rose and white. four: a bellflower
    x, y = 9.30, 9.05; ringed(p, x, y, 15, 0.86, 0.46, 0.17, '#cf5524', 12); ringed(p, x, y, 15, 0.76, 0.44, 0.17, '#f0c41c', 0); p.disk(x, y, 0.52, '#4a1c10'); [p.disk(x + 0.092 * math.sqrt(i) * C(i * 2.39996), y + 0.092 * math.sqrt(i) * S(i * 2.39996), 0.040, '#e0a81c') for i in range(1, 24)]
    with p.turned(6.72, 9.45, -14): p.shape([(-0.52, 0.62), (-0.60, 0.05), (-0.34, -0.42), (0, -0.52), (0.34, -0.42), (0.60, 0.05), (0.52, 0.62), (0.22, 0.32), (0, 0.80), (-0.22, 0.32)], '#c01e2e', soft=0); p.shape([(-0.30, 0.36), (0, -0.40), (0.30, 0.36), (0, 0.80)], '#e0584a', soft=0); p.shape([(-0.46, -0.30), (0, -0.60), (0.46, -0.30), (0, -0.36)], DEEP, soft=0)
    x, y = 10.02, 6.62; ringed(p, x, y, 8, 0.52, 0.30, 0.235, '#9bbede', 10); ringed(p, x, y, 7, 0.28, 0.22, 0.17, '#e8808a', 0); p.disk(x, y, 0.20, '#f4f4f0')
    with p.turned(4.50, 9.62, 16): p.shape([(0, 0.56), (0.20, 0.47), (0.33, 0.20), (0.38, -0.12), (0.52, -0.34), (0.70, -0.44), (0.46, -0.50), (0.30, -0.40), (0.14, -0.56), (0, -0.62), (-0.14, -0.56), (-0.30, -0.40), (-0.46, -0.50), (-0.70, -0.44), (-0.52, -0.34), (-0.38, -0.12), (-0.33, 0.20), (-0.20, 0.47)], '#560f6c', soft=1); p.line([(0, 0.40), (0, -0.40)], 0.05, '#a878c0'); p.line([(-0.16, 0.36), (-0.36, -0.28)], 0.04, '#a878c0', soft=0); p.line([(0.16, 0.36), (0.36, -0.28)], 0.04, '#a878c0', soft=0); p.line([(0, -0.50), (0, -0.80)], 0.055, '#f0ea3c', soft=0); p.disk(0, -0.82, 0.075, '#f0ea3c')
    # five: an orange daisy. six: a cornflower. seven: a pansy in yellow, white and purple. eight: a rose cosmos. nine: a green hellebore
    x, y = 1.28, 5.05; ringed(p, x, y, 12, 0.52, 0.36, 0.115, '#d8601c', 7); p.disk(x, y, 0.25, '#f0ea3c')
    x, y = 1.30, 1.50
    for i in range(9): a = R(40 * i + 8); co, si = C(a), S(a); q = lambda t, v: (x + co * t - si * v, y + si * t + co * v); p.shape([q(0.12, -0.03), q(0.55, -0.13), q(0.94, -0.26), q(0.80, -0.09), q(1.02, 0.0), q(0.80, 0.09), q(0.94, 0.26), q(0.55, 0.13), q(0.12, 0.03)], '#1a2cc0')
    ringed(p, x, y, 7, 0.20, 0.17, 0.06, '#9bbede', 20); p.disk(x, y, 0.11, '#560f6c')
    x, y = 3.72, 1.42; p.oval(x - 0.32, y + 0.42, 0.46, 0.40, '#6a2a8a', 60); p.oval(x + 0.34, y + 0.42, 0.46, 0.40, '#6a2a8a', 120); p.oval(x - 0.46, y - 0.10, 0.44, 0.36, '#ece53a', 12); p.oval(x + 0.46, y - 0.10, 0.44, 0.36, '#ece53a', -12); p.oval(x, y - 0.44, 0.52, 0.42, '#f4f4f0'); [p.line([(x, y - 0.04), (x + 0.42 * C(R(a)), y - 0.06 + 0.42 * S(R(a)))], (0.08, 0.03), '#560f6c', soft=0) for a in (-150, -118, -90, -62, -30)]; p.disk(x, y, 0.12, '#e0a81c')
    x, y = 6.20, 1.02
    for i in range(8): a = R(45 * i + 12); co, si = C(a), S(a); q = lambda t, v: (x + co * t - si * v, y + si * t + co * v); p.shape([q(0.10, -0.03), q(0.42, -0.14), q(0.72, -0.26), q(0.90, -0.20), q(0.82, -0.09), q(0.92, 0.0), q(0.82, 0.09), q(0.90, 0.20), q(0.72, 0.26), q(0.42, 0.14), q(0.10, 0.03)], '#e86a8a', soft=1)
    p.disk(x, y, 0.20, '#f0c41c')
    x, y = 1.15, 7.02
    for i in range(5): a = 72 * i + 20; p.oval(x + 0.36 * C(R(a)), y + 0.36 * S(R(a)), 0.36, 0.25, '#1f7a40', a)
    ringed(p, x, y, 10, 0.20, 0.11, 0.035, '#f0ea3c', 0); p.disk(x, y, 0.10, '#8db81c')
    with p.turned(5.50, 5.42, -44.2):
        hands(p)
        for P, c in (([(-1.30, -0.62), (-1.75, -0.70), (-2.25, -0.42)], '#f4f4f0'), ([(-1.45, 0.98), (-1.95, 0.82), (-2.35, 0.98)], '#f0c41c'), ([(1.40, -1.02), (1.95, -0.86), (2.35, -1.02)], '#e8808a'), ([(1.62, 0.58), (2.1, 0.34), (2.75, 0.50)], '#f4f4f0')): p.line(P, 0.085, GREEN, soft=1); (x, y) = P[-1]; ringed(p, x, y, 5, 0.13, 0.115, 0.09, c, 20); p.disk(x, y, 0.07, '#cf5524')      # small ones between the fingers
    # the years: worn thin where the tires run, darker with rubber in the middle of the tracks, fine cracks of the road
    a = p.arr(); s = np.clip((a.max(2) - a.min(2)) / 85, 0, 1)[..., None]; a = a * (1 - s) + 255 * (a / 255) ** (1.12 + 0.43 * np.clip((a.max(2) - 120) / 70, 0, 1))[..., None] * s      # (the paints deeper than they shall look: the sun takes a good part of it)
    H, W = a.shape[:2]; k = W / SIZE[0]; g = np.random.default_rng(6); n = lambda sy, sx: (lambda z: z / z.std())(nd.gaussian_filter(g.standard_normal((H, W)).astype('f4'), (sy * k, sx * k))); X = np.arange(W) / k; track = sum(np.exp(-((X - c) / 0.40) ** 2) for c in (1.75, 3.65, 7.35, 9.25))[None, :] * np.clip(0.8 + 0.25 * n(1.2, 0.3), 0.2, 1.2); worn = np.clip((0.55 * n(0.30, 0.030) + 0.55 * n(0.022, 0.022) + 0.30 * n(0.5, 0.4) + 1.35 * track - 1.05) / 0.9, 0, 1) * (0.22 + 0.40 * track)
    a = a + (np.array([112, 117, 120], 'f4') - a) * np.clip(worn, 0, 0.75)[..., None]; a *= 1 - 0.10 * track[..., None]; p.put(a)
    for x, y in ((2.7, 0.4), (8.6, 4.4), (4.9, 7.6)):
        P = [(x, y)]
        for _ in range(26): P.append((P[-1][0] + r.gauss(0.012, 0.045), P[-1][1] + r.uniform(0.05, 0.16)))
        p.line(P, 0.024, '#4a4d50', soft=0, much=0.42)
    for x0, y0, x1, y1 in ((0, 0, 11.1, 0.05), (0, 10.75, 11.1, 10.8), (0, 0, 0.05, 10.8), (11.05, 0, 11.1, 10.8)): p.rect(x0, y0, x1, y1, '#5e6266', much=0.6)
    p.grain(0.012)
