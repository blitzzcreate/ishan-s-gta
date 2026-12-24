# Flat color with sharp edges, our own picture: rings spread like ripples from middles that lie on the corners and the sides of the box, and stop where they meet the rings of the next one; dots run along some of them. On the front two birds, one in warm and one in cool colors, turn round each other like a windmill, each with a fan of round tipped feathers for each wing, and one ring in the middle is the eye of both. Smaller birds fly on the other sides.
import importlib.util as iu, math, pathlib
import numpy as np
_s = iu.spec_from_file_location('brushes', pathlib.Path(__file__).with_name('_brushes.py')); B = iu.module_from_spec(_s); _s.loader.exec_module(B)
PARTS, PX = {'big': B.sheet_size(B.BIG)}, 160
RED, DRED, YEL, NAVY, TURQ, BLUE, ORG, GRN, LIME, PINK, BLACK = '#cf1b2c', '#a3162a', '#f4c814', '#141a40', '#35b9c6', '#2b36a0', '#ea5a1e', '#0c3526', '#86c422', '#ee62a6', '#0a0b10'
C, S, R = math.cos, math.sin, math.radians
WARM, COOL = [RED, YEL, ORG, PINK, DRED, YEL], [TURQ, LIME, BLUE, TURQ, GRN, LIME]
def feather(q, x, y, a, l, half, c, more=0.0, dark=None):      # a wedge from x, y with a round tip; more: so much larger on all sides
    co, si = C(R(a)), S(R(a)); w = l * math.tan(R(half)); w1 = w + more; P = [(x - co * more, y - si * more)] if not more else [(x - co * more - si * more, y - si * more + co * more), (x - co * more + si * more, y - si * more - co * more)]
    tip = [(x + co * l + w1 * C(R(a + t)), y + si * l + w1 * S(R(a + t))) for t in range(-90, 91, 12)]; q.shape(P[1:] + tip + P[:1] if more else P + tip, c, grad=((x, y), (x + co * l * 0.62, y + si * l * 0.62), c) if dark is None else ((x, y), (x + co * l * 0.80, y + si * l * 0.80), c)) if dark is None else q.shape(P + tip, dark, grad=((x + co * l * 0.10, y + si * l * 0.10), (x + co * l * 0.85, y + si * l * 0.85), c))
def rings(q, x, y, r, cs): n = len(cs); [q.shape(B.ring(x, y, r * (1 - i / n) ** 0.9, None, 0, 48), c) for i, c in enumerate(cs)]
WING = [(0.560, 0), (0.575, 1), (0.530, 2), (0.445, 3), (0.340, 4)]
def bird(q, pal, tip, body, half=False):      # its eye at 0, 0, flying down to the right: body and tail up to the left, one wing up, the other to the left
    sx, sy = -0.165, 0.165; fans = [(d, [(135 - d * (44 + 16.5 * i), l) for l, i in WING]) for d in (1, -1)]; ex, ey = -0.395, 0.395; tails = [(135 + t, 0.235 - abs(t) * 0.0012) for t in (-26, 0, 26)]
    for pas in (0, 1):
        for a, l in tails: feather(q, ex, ey, a, l, 9.5, NAVY, 0.017) if pas == 0 else None
        for d, F in fans:
            for a, l in F: feather(q, sx, sy, a, l, 7.6, NAVY, 0.019) if pas == 0 else None
    for i, (a, l) in enumerate(tails): feather(q, ex, ey, a, l, 9.5, pal[(i * 2 + 1) % 6]); q.disk(ex + C(R(a)) * l, ey + S(R(a)) * l, 0.017, NAVY)
    for d, F in fans:
        for i, (a, l) in enumerate(F[::-1]):
            j = len(F) - 1 - i; c = pal[(j + (0 if d > 0 else 2)) % 6]; feather(q, sx, sy, a, l, 7.6, c, 0, BLACK if j == 0 else None); tx, ty = sx + C(R(a)) * l, sy + S(R(a)) * l; w = l * math.tan(R(7.6)); rings(q, tx, ty, w * 0.74, [NAVY, tip[j % 3], pal[(j + 3) % 6]])
            [q.disk(sx + C(R(a)) * l * k, sy + S(R(a)) * l * k, w * 0.16, NAVY) for k in (0.50, 0.66)] if j % 2 else q.shape(B.ring(sx + C(R(a)) * l * 0.60, sy + S(R(a)) * l * 0.60, w * 0.55, w * 0.18, a, 24), NAVY)
    # the body: a leaf between two arcs, bands across it
    ax = (C(R(135)), S(R(135))); L = 0.60; leaf = lambda w: [(ax[0] * (0.04 + L * t) - ax[1] * w * math.sin(math.pi * t) ** 0.85, ax[1] * (0.04 + L * t) + ax[0] * w * math.sin(math.pi * t) ** 0.85) for t in (i / 26 for i in range(27))]; P = lambda w: leaf(w) + leaf(-w)[::-1]
    q.shape(P(0.142), NAVY); q.shape(P(0.122), body[0])
    with q.inside(P(0.122)): [q.shape(B.ring(0, 0, 0.60 - 0.082 * i, None, 0, 60), c) for i, c in enumerate(body)]; q.shape(leaf(0.0) + leaf(0.13)[::-1], BLACK, much=0.24)
def ripples(q, seeds):      # every dot takes the ring of the nearest middle
    X, Y = q.grid(); W = 2 * (1.15 + 0.68); D = [np.min([np.hypot(X - x + o, Y - y) for o in (-W, 0, W)], 0) / k for x, y, k, *_ in seeds]; near = np.argmin(D, 0); a = np.zeros((q.H, q.W, 3), 'f4')
    for i, (x, y, k, bands) in enumerate(seeds):
        d = D[i] * k; e = np.cumsum([0] + [w for w, _ in bands]); t = np.searchsorted(e, d % e[-1], 'right') - 1; a = np.where((near == i)[..., None], np.array([B.rgb(c) for _, c in bands])[np.clip(t, 0, len(bands) - 1)], a)
    edge = np.sort(np.stack(D), 0); a = np.where(((edge[1] - edge[0]) < 0.011)[..., None], B.rgb(NAVY), a); q.a = a.astype('f4')
    return near
def beads(q, near, i, x, y, d, c, step=0.075, s=0.0125, off=0.0):      # dots along a ring, only where that ring lies
    n = int(2 * math.pi * d / step); W = 2 * (1.15 + 0.68)
    for k in range(n):
        a = 2 * math.pi * k / n + off; u, v = x + d * math.cos(a), y + d * math.sin(a); u = u + W if u < -0.70 else u - W if u > 2.99 else u; p, z = int(q.H - (v + q.oy) * q.k), int((u + q.ox) * q.k)
        if 6 < p < q.H - 6 and 6 < z < q.W - 6 and near[p, z] == i and near[p - 6, z] == i and near[p + 6, z] == i: q.disk(u, v, s, c)
def paint(p, part):
    q = B.Wrap(B.BIG, seed=5); w, d, h = B.BIG
    A = [(0.050, YEL), (0.062, RED), (0.026, NAVY), (0.066, TURQ), (0.040, BLUE), (0.070, ORG), (0.030, NAVY), (0.060, GRN), (0.040, YEL), (0.070, RED), (0.050, BLUE), (0.028, TURQ)]; E = [(0.055, PINK), (0.030, NAVY), (0.066, YEL), (0.060, BLUE), (0.036, TURQ), (0.072, RED), (0.028, NAVY), (0.058, ORG), (0.066, GRN), (0.040, LIME), (0.060, DRED), (0.030, NAVY)]; F = [(0.050, RED), (0.036, YEL), (0.066, NAVY), (0.056, TURQ), (0.064, ORG), (0.030, NAVY), (0.060, LIME), (0.056, BLUE), (0.036, YEL), (0.070, DRED), (0.060, GRN)]
    seeds = [(1.150, 1.560, 1.0, E), (0.000, 0.060, 1.0, A), (1.500, 0.420, 0.92, F), (-0.340, 1.020, 0.95, F), (2.080, 1.220, 1.0, A), (2.500, 0.300, 1.0, E), (0.350, 2.130, 0.9, A), (0.150, 1.640, 0.72, F)]
    near = ripples(q, seeds)
    for i, dd, c, o in ((0, 0.183, NAVY, 0.1), (0, 0.292, NAVY, 0.0), (0, 0.440, YEL, 0.2), (1, 0.081, YEL, 0.0), (1, 0.171, NAVY, 0.1), (1, 0.279, NAVY, 0.0), (1, 0.449, NAVY, 0.1), (2, 0.180, NAVY, 0.0), (2, 0.330, YEL, 0.1), (3, 0.119, YEL, 0.0), (3, 0.240, NAVY, 0.1), (4, 0.081, YEL, 0.0), (4, 0.279, NAVY, 0.1), (4, 0.449, NAVY, 0.0), (5, 0.183, NAVY, 0.0), (5, 0.350, YEL, 0.1), (6, 0.171, NAVY, 0.0), (6, 0.279, NAVY, 0.1), (7, 0.119, YEL, 0.0)): beads(q, near, i, seeds[i][0], seeds[i][1], dd, c, off=o)
    # smaller birds on the other sides
    for x, y, a, s, pal, tip, body in ((-0.300, 0.640, 24, 0.50, COOL, (PINK, YEL, RED), (NAVY, TURQ, YEL, BLUE, LIME, RED, YEL)), (1.560, 0.930, -30, 0.52, WARM, (TURQ, LIME, YEL), (RED, YEL, ORG, NAVY, PINK, TURQ, YEL)), (2.420, 0.760, 72, 0.74, COOL, (PINK, YEL, RED), (BLUE, TURQ, LIME, NAVY, YEL, TURQ, RED)), (0.700, 2.070, 200, 0.48, WARM, (TURQ, LIME, YEL), (RED, YEL, ORG, NAVY, PINK, TURQ, YEL))):
        with q.turned(x, y, a, s): bird(q, pal, tip, body); q.shape([(0.10, 0.10), (0.335, -0.335), (-0.10, -0.10)], NAVY); q.shape([(0.075, 0.095), (0.285, -0.285), (0.0, 0.0)], ORG); q.shape([(-0.095, -0.075), (0.285, -0.285), (0.0, 0.0)], YEL); rings(q, 0, 0, 0.190, [NAVY, pal[1], pal[0], NAVY, tip[1], NAVY])
    # the two of the front: one above to the left, the other the same turned round, one eye between them
    O = (0.575, 0.805); K = 1.05
    for t, pal, tip, body in ((0, WARM, (TURQ, LIME, YEL), (RED, YEL, ORG, NAVY, PINK, TURQ, YEL)), (180, COOL, (PINK, YEL, RED), (BLUE, TURQ, LIME, NAVY, YEL, TURQ, RED))):
        with q.turned(*O, t, K): bird(q, pal, tip, body)
    for t, c, c1 in ((0, ORG, RED), (180, YEL, LIME)):      # the beaks: they look past each other, down to the left and up to the right
        with q.turned(*O, t + 90, K): q.shape([(0.150, 0.120), (0.330, -0.315), (-0.075, -0.150)], NAVY); q.shape([(0.125, 0.100), (0.292, -0.280), (0.010, -0.010)], c); q.shape([(-0.050, -0.130), (0.292, -0.280), (0.010, -0.010)], c1)
    with q.turned(*O, 0, K):
        q.shape(B.ring(0, 0, 0.205, None, 0, 64), NAVY); q.shape(B.ring(0, 0, 0.186, None, 0, 64), YEL); s = lambda a0, a1, x, y, r: [(x + r * C(R(a0 + (a1 - a0) * i / 24)), y + r * S(R(a0 + (a1 - a0) * i / 24))) for i in range(25)]; u = 0.186
        q.shape(s(45, 225, 0, 0, u) + s(225, 405, u / 2 * C(R(225)), u / 2 * S(R(225)), u / 2) + s(225, 45, u / 2 * C(R(45)), u / 2 * S(R(45)), u / 2), TURQ); rings(q, 0, 0, 0.140, [NAVY, RED, YEL, NAVY, LIME, BLUE, PINK])
    q.hardware(); q.lay(p, deep=1.34, pure=1.0, soft=0.8)
