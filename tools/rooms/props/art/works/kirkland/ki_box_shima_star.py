# Two cabinets in the wildest colors of the town: flat bold stripes, a wheel, rings, a ribbon that twists.
# (Kept from life: place, the two steel boxes, the ten flat colors, bold stripes, rings, a wheel of small shapes, a twisting ribbon, the title. Ours: the picture. On the wide one the stripes are a stream that parts round a great wheel in the lower corner; its hub lies on the edge of the box, so that it runs on round it;
# in its rim stand small houses, further in lie sails and leaves. Aslant above it climbs a real double helix with its rungs. On the narrow one the stripes swing down from one side to the other like hills, and a chain of rings hangs before them)
import math
import numpy as np
PARTS, PX = {'wide': (1.35, 2.00), 'narrow': (0.65, 1.75)}, 240
TUR, NAV, YEL, RED, BLU, PNK, PER, GRN, VIO, ORG, LIM = '#30cbe0', '#17254a', '#ffcb05', '#f30d1f', '#0b3096', '#f4206c', '#405ccb', '#2a5a38', '#613c8a', '#ff7a14', '#8fdc22'
rgb = lambda c: np.array([int(c[i:i + 2], 16) for i in (1, 3, 5)], 'f4')


def bands(p, F, L):      # stripes along the lines on which F stays the same: L: how wide, which color
    a = p.arr(); y, x = np.mgrid[0:p.H, 0:p.W].astype('f4'); f = F((x + 0.5) / p.k, (p.H - y - 0.5) / p.k); e = np.cumsum([w for w, _ in L]); i = np.clip(np.searchsorted(e, f.ravel(), 'right'), 0, len(L) - 1).reshape(f.shape); a[:] = np.stack([rgb(c) for _, c in L])[i]; p.put(a)


def rings(p, x, y, L):
    for r, c in L: p.disk(x, y, r, c)


def wheel(p, cx, cy, R):
    at = lambda r, a: (cx + r * math.cos(a), cy + r * math.sin(a))
    rings(p, cx, cy, [(R, NAV), (R - 0.022, YEL), (0.535, RED), (0.515, NAV), (0.500, TUR), (0.345, PNK), (0.325, NAV)])
    # houses all round the rim, their roofs outward
    n = 34; H = [(RED, NAV), (TUR, RED), (GRN, ORG), (PNK, BLU), (PER, NAV), (VIO, RED), (NAV, PNK), (LIM, GRN), (BLU, TUR), (RED, VIO)]
    for i in range(n):
        a = (i + 0.5) / n * 2 * math.pi; w, h, g = 0.036 + 0.006 * (i % 3), 0.055 + 0.016 * (i * 7 % 4), 0.036 + 0.010 * (i * 5 % 3); c, d = H[(i * 3) % 10]; u, v = (math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a)); q = lambda x, y: (cx + u[0] * (0.545 + y) + v[0] * x, cy + u[1] * (0.545 + y) + v[1] * x)
        p.shape([q(-w, 0), q(w, 0), q(w, h), q(-w, h)], c); p.shape([q(-w - 0.007, h), q(w + 0.007, h), q(0.004 * (i % 3 - 1), h + g)], d); p.shape([q(-0.010, 0), q(0.010, 0), q(0.010, 0.030), q(-0.010, 0.030)], YEL if c != LIM else NAV)
        if i % 2: p.shape([q(-0.022 + 0.030, 0.034), q(0.022, 0.034), q(0.022, 0.048), q(0.008, 0.048)], YEL)
    # sails, turn about upright and on their heads
    n = 22; C = [VIO, YEL, RED, GRN, PNK, NAV, ORG, BLU, LIM, PER, RED]
    for i in range(n):
        a, b = i / n * 2 * math.pi, (i + 1) / n * 2 * math.pi; m = (a + b) / 2; p.shape([at(0.355, a + 0.012), at(0.355, b - 0.012), at(0.492, m + 0.05)], C[i % 11]); p.shape([at(0.430, a), at(0.468, a + 0.045), at(0.492, a), at(0.468, a - 0.045)], C[(i + 4) % 11])
    # leaves round the hub, each half in another color, and the hub of rings
    n = 14; C = [(YEL, ORG), (TUR, PER), (PNK, RED), (LIM, GRN), (ORG, YEL), (PER, TUR), (RED, PNK)]
    for i in range(n):
        a = i / n * 2 * math.pi + 0.1; e = [(0.186 + 0.132 * t, 0.034 * math.sin(math.pi * t ** 0.8)) for t in np.linspace(0, 1, 11)]; on = lambda r, s: (cx + math.cos(a) * r - math.sin(a) * s, cy + math.sin(a) * r + math.cos(a) * s)
        for s, c in ((1, C[i % 7][0]), (-1, C[i % 7][1])): p.shape([on(r, s * w) for r, w in e], c)
    rings(p, cx, cy, [(0.182, RED), (0.158, YEL), (0.134, BLU), (0.112, TUR), (0.088, VIO), (0.066, ORG), (0.044, NAV), (0.024, YEL)])


def helix(p, P, Q, A, turns, wide):      # two ribbons round one line from P to Q; each has two faces, striped along its length; the rungs in two colors
    L = math.hypot(Q[0] - P[0], Q[1] - P[1]); e = ((Q[0] - P[0]) / L, (Q[1] - P[1]) / L); n = (-e[1], e[0]); K = 2 * math.pi * turns / L; at = lambda t, v: (P[0] + e[0] * t + n[0] * v, P[1] + e[1] * t + n[1] * v)
    def piece(s, i, face, edge):      # half a turn of ribbon s, from one side to the other
        t0, t1 = (i * math.pi + math.pi / 2 - s * math.pi) / K, ((i + 1) * math.pi + math.pi / 2 - s * math.pi) / K; T = np.linspace(t0, t1, 26); v = lambda t: A * math.sin(K * t + s * math.pi); h = wide / 2
        if edge: p.shape([at(t - h - 0.016, v(t) * 1.03) for t in T] + [at(t + h + 0.016, v(t) * 1.03) for t in T[::-1]], NAV)
        m = len(face)
        for j, c in enumerate(face): a, b = -h + wide * j / m, -h + wide * (j + 1) / m; p.shape([at(t + a, v(t)) for t in T] + [at(t + b, v(t)) for t in T[::-1]], c)
    N = range(-2, int(turns * 2) + 3); front, back = [[RED, ORG, YEL, PNK], [YEL, LIM, TUR, PER]], [[VIO, BLU, VIO], [BLU, GRN, BLU]]
    for s in (0, 1):
        for i in N:
            if (i + s) % 2 == 0: piece(s, i, back[s], 1)      # (that runs behind)
    k = int(L * K / math.pi * 5); C = [(YEL, RED), (TUR, PNK), (LIM, VIO), (PNK, YEL), (ORG, TUR)]
    for i in range(-6, k + 8):
        t = (i + 0.5) / 5 * math.pi / K; v = A * math.sin(K * t)
        if abs(v) < A * 0.34: continue
        a, b = C[i % 5]; p.line([at(t, v * 0.97), at(t, -v * 0.97)], 0.040, NAV); p.line([at(t, v * 0.97), at(t, 0)], 0.024, a); p.line([at(t, 0), at(t, -v * 0.97)], 0.024, b)
    for s in (0, 1):
        for i in N:
            if (i + s) % 2: piece(s, i, front[s], 1)


def paint(p, part):
    if part == 'wide':
        cx, cy, R = 0.0, 0.36, 0.735; L = [(.05, GRN), (.075, YEL), (.05, VIO), (.06, PNK), (.08, TUR), (.055, RED), (.04, NAV), (.05, YEL), (.08, PER), (.045, PNK), (.05, TUR), (.065, GRN), (.085, RED), (.06, BLU), (.06, YEL), (.045, VIO), (.07, TUR), (.05, RED), (.055, NAV), (.07, PNK), (.06, PER), (.09, YEL)]
        bands(p, lambda x, y: (x - cx) * (1 - R * R / np.maximum(R * R, (x - cx) ** 2 + (y - cy) ** 2)), L)
        helix(p, (1.50, 0.16), (-0.08, 1.86), 0.165, 2.35, 0.17); wheel(p, cx, cy, R)
    else:
        W, H = PARTS[part]; L = [(.07, YEL), (.05, RED), (.075, PER), (.045, NAV), (.06, TUR), (.05, PNK), (.08, GRN), (.05, YEL), (.06, VIO), (.045, TUR), (.075, RED), (.05, BLU), (.06, LIM), (.045, PNK), (.07, NAV), (.05, YEL), (.075, TUR), (.05, RED), (.06, VIO), (.045, YEL), (.07, PER), (.05, GRN), (.06, RED), (.045, TUR), (.075, PNK), (.05, NAV), (.06, YEL), (.05, RED), (.07, TUR), (.05, PER), (.06, YEL), (.05, VIO), (.08, RED), (.05, NAV), (.06, TUR), (.05, YEL), (.07, PNK), (.05, PER)]
        bands(p, lambda x, y: y + 0.20 - 0.19 * np.cos(np.pi * x / W), L)
        X = [(0.440, 1.610, 0.085), (0.470, 1.400, 0.130), (0.415, 1.195, 0.080), (0.455, 0.985, 0.135), (0.400, 0.760, 0.095), (0.460, 0.560, 0.110), (0.420, 0.385, 0.070), (0.450, 0.215, 0.100)]
        for (a, b, _), (c, d, _) in zip(X, X[1:]): p.line([(a, b), (c, d)], 0.034, NAV); p.line([(a, b), (c, d)], 0.016, YEL)
        S = [(NAV, YEL, PNK, BLU, TUR), (NAV, TUR, RED, YEL, NAV, ORG), (YEL, NAV, LIM, PNK), (NAV, ORG, YEL, VIO, TUR, RED), (TUR, NAV, PNK, YEL), (NAV, LIM, BLU, YEL, RED), (YEL, RED, NAV, TUR), (NAV, PNK, YEL, GRN, ORG)]
        for (x, y, r), C in zip(X, S): rings(p, x, y, [(r * (1 - i / (len(C) + 0.35)), c) for i, c in enumerate(C)])
