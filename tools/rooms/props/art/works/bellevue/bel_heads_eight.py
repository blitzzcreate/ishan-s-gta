# The glaze of the two heads, each unrolled once round (x: 0 the back, half way the nose, then the back again; y: from under the chin to the crown, along the skin), the striped lock of the one and the dotted neck of the other. Flat fields drawn by hand
import math
PARTS, PX, SEED = {'tell': (3.0, 1.4), 'hear': (3.0, 1.4), 'lock': (1.3, 0.8), 'dots': (1.4, 0.7)}, 190, 5
import numpy as np
YELLOW, RED, BLUE, WHITE, BLACK = '#c57a02', '#9c0c24', '#1276a4', '#e2dccd', '#131218'
TELL = [(0, 0.004, 0.004, 0.004), (0.012, 0.150, 0.090, 0.100), (0.040, 0.275, 0.150, 0.180), (0.090, 0.365, 0.210, 0.240), (0.170, 0.415, 0.275, 0.295), (0.290, 0.440, 0.340, 0.345), (0.430, 0.450, 0.395, 0.375), (0.590, 0.450, 0.430, 0.385), (0.740, 0.440, 0.435, 0.380), (0.870, 0.400, 0.410, 0.350), (0.980, 0.320, 0.345, 0.290), (1.060, 0.205, 0.230, 0.195), (1.100, 0.095, 0.110, 0.090), (1.113, 0.004, 0.004, 0.004)]
HEAR = [(0, 0.004, 0.004, 0.004), (0.010, 0.120, 0.080, 0.080), (0.034, 0.240, 0.140, 0.150), (0.085, 0.335, 0.205, 0.215), (0.170, 0.385, 0.275, 0.275), (0.290, 0.410, 0.340, 0.330), (0.430, 0.425, 0.395, 0.368), (0.590, 0.432, 0.430, 0.385), (0.740, 0.428, 0.438, 0.380), (0.880, 0.392, 0.415, 0.350), (0.990, 0.315, 0.350, 0.290), (1.070, 0.205, 0.235, 0.195), (1.112, 0.095, 0.110, 0.090), (1.125, 0.004, 0.004, 0.004)]
def rows(T, n=12):      # the same smooth line through the rows as in the shape: how high -> how far along the skin, how wide there
    at = lambda i: T[max(0, min(len(T) - 1, i))]; P = []
    for i in range(len(T) - 1):
        a, b, c, d = at(i - 1), at(i), at(i + 1), at(i + 2)
        for k in range(n): t = k / n; P.append([0.5 * (2 * b[j] + (c[j] - a[j]) * t + (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j]) * t * t + (3 * b[j] - a[j] - 3 * c[j] + d[j]) * t ** 3) for j in range(4)])
    P.append(list(T[-1])); L = [0]
    for a, b in zip(P, P[1:]): L.append(L[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
    def f(q):
        for i in range(1, len(P)):
            if P[i][0] >= q: k = (q - P[i - 1][0]) / ((P[i][0] - P[i - 1][0]) or 1); return (L[i - 1] + (L[i] - L[i - 1]) * k) / L[-1], P[i - 1][3] + (P[i][3] - P[i - 1][3]) * k
        return 1.0, 0.004
    return f
LINE_T = [(0, 0.925), (28, 0.900), (52, 0.800), (70, 0.690), (84, 0.560), (94, 0.400), (106, 0.240), (140, 0.160), (180, 0.140)]      # where the hair begins (the same lines as in the shape)
LINE_R = [(0, 0.742), (34, 0.735), (46, 0.690), (54, 0.560), (61, 0.300), (70, 0.120), (100, 0.080), (180, 0.080)]
LINE_L = [(0, 0.742), (34, 0.740), (56, 0.725), (74, 0.665), (87, 0.560), (97, 0.400), (108, 0.240), (140, 0.130), (180, 0.080)]
def along(P, x): x = np.asarray(x, float); xs = [q[0] for q in P]; i = np.clip(np.searchsorted(xs, x, 'right') - 1, 0, len(P) - 2); X, Y = np.array(xs, float), np.array([q[1] for q in P]); t = np.clip((x - X[i]) / (X[i + 1] - X[i]), 0, 1); t = t * t * (3 - 2 * t); return Y[i] + (Y[i + 1] - Y[i]) * t
def fields(p, T, left, right, hair):      # the hair on the skin of the head, dot by dot. hair(psi, a, q): its color; psi: the angle round the way it flows, from the forehead back
    f = rows(T); qs = np.linspace(0, T[-1][0], 500); v = np.array([f(q) for q in qs]); y = 1 - (np.arange(p.H) + 0.5) / p.H; q = np.interp(y, v[:, 0], qs)[:, None]; w = np.interp(y, v[:, 0], v[:, 1])[:, None]; a = ((np.arange(p.W) + 0.5) / p.W - 0.5)[None] * 360; line = np.where(a > 0, along(right, np.abs(a)), along(left, np.abs(a))); m = q > line; psi = np.degrees(np.arctan2(np.abs(w * np.sin(np.radians(a))), (q - 0.60) * np.ones_like(a))); c = hair(psi, a, q); A = p.arr(); p.put(np.where(m[..., None], c, A))
def rgb(c): return np.array([int(c[i:i + 2], 16) for i in (1, 3, 5)], float)
def stripes(psi): e = [0, 9, 26, 38, 57, 69, 90, 103, 124, 137, 158, 170, 181]; i = np.searchsorted(e, psi, 'right') - 1; return np.where((i % 2 == 1)[..., None], rgb(WHITE), rgb(BLACK))
def clouds(p, n, C, w, h):
    for i in range(n): p.spray(p.r.uniform(0, w), p.r.uniform(0, h), p.r.uniform(0.12, 0.30), p.r.choice(C), much=0.32)
def paint(p, part):
    R = p.r
    if part == 'lock':      # the lock: the same stripes, counted round it (y: 0 above, all of it below)
        psi = 180 * (1 - (np.arange(p.H) + 0.5) / p.H)[:, None] * np.ones((1, p.W)); wave = 3.5 * np.sin(np.arange(p.W) / p.W * 7.0)[None]; p.put(stripes(np.clip(psi + wave * np.sin(np.radians(psi)), 0, 180))); return
    if part == 'dots':
        p.fill(WHITE); clouds(p, 8, ['#eae5d8', '#d2ccbd'], 1.4, 0.7)
        for j in range(6):
            for i in range(11): q = (0.036, 0.024, 0.030)[(i + 2 * j) % 3] * R.uniform(0.9, 1.1); p.oval((i + (0.5 if j % 2 else 0)) / 11 * 1.4 + R.uniform(-0.012, 0.012), 0.055 + 0.118 * j + R.uniform(-0.01, 0.01), q, q, BLACK)
        p.rect(0, -0.01, 1.4, 0.014, '#4a443b', much=0.6); return
    f = rows(TELL if part == 'tell' else HEAR); W, H = 3.0, 1.4
    def P(x, q): v, w = f(q); return W / 2 + math.degrees(math.asin(max(-0.99, min(0.99, x / max(0.02, w))))) / 360 * W, v * H
    L = lambda S, w, c, soft=1, much=1.0, thin=0: p.line([P(*q) for q in S], w, c, soft=soft, much=much, thin=thin); A = lambda S, c, much=1.0: p.shape([P(*q) for q in S], c, soft=1, much=much)
    if part == 'tell':      # blue, the laugh a hollow in the same glaze under one dark line, the eyes two bows
        p.fill(BLUE); clouds(p, 16, ['#1c84b2', '#0c6690', '#187cab'], W, H); fields(p, TELL, LINE_T, LINE_T, lambda psi, a, q: stripes(psi))
        up = lambda x: 0.262 + 1.5 * x * x; X = [-0.196 + 0.392 * i / 24 for i in range(25)]; L([(x, up(x) + 0.002) for x in X], (0.017, 0.017), BLACK); L([(x, 0.100 + 5.6 * x * x) for x in (-0.15 + 0.30 * i / 16 for i in range(17))], 0.006, '#0a4a68', much=0.7)
        for m in (1, -1):
            L([(m * 0.062, 0.560), (m * 0.105, 0.604), (m * 0.165, 0.620), (m * 0.225, 0.602), (m * 0.272, 0.555)], (0.020, 0.016), BLACK); L([(m * 0.262, 0.572), (m * 0.300, 0.566)], 0.010, BLACK, 0); L([(m * 0.268, 0.558), (m * 0.303, 0.540)], 0.010, BLACK, 0)
            L([(m * 0.060, 0.690), (m * 0.120, 0.728), (m * 0.200, 0.732), (m * 0.275, 0.695)], (0.028, 0.012), BLACK)
    else:      # white and blue in two fields that meet along the nose, the cap yellow, the eyes closed, one line for a mouth
        p.fill(WHITE); clouds(p, 14, ['#eae5d8', '#d2ccbd', '#dcd6c7'], W, H); S = [P(0.004 * math.sin(q * 9 + 0.7), q) for q in (i / 30 * 1.10 + 0.002 for i in range(31))]; p.shape(S + [(W * 0.86, H), (W * 0.86, 0)], BLUE)
        with p.inside(S + [(W * 0.86, H), (W * 0.86, 0)]): clouds(p, 10, ['#1c84b2', '#0c6690', '#187cab'], W, H)
        fields(p, HEAR, LINE_L, LINE_R, lambda psi, a, q: rgb(YELLOW) * np.ones(psi.shape + (1,)))
        for m in (1, -1):      # the lids are down: the line of the lashes hangs like a bow, five short lashes; over it the brow
            L([(m * 0.082, 0.592), (m * 0.112, 0.562), (m * 0.166, 0.545), (m * 0.222, 0.560), (m * 0.262, 0.592)], (0.018, 0.015), BLACK)
            for x, y, u, v in ((0.110, 0.560, -0.010, -0.026), (0.138, 0.549, -0.005, -0.030), (0.168, 0.545, 0.002, -0.032), (0.198, 0.550, 0.008, -0.030), (0.226, 0.562, 0.014, -0.026)): L([(m * x, y), (m * (x + u), y + v)], 0.008, BLACK, 0)
            L([(m * 0.070, 0.690), (m * 0.130, 0.716), (m * 0.205, 0.712), (m * 0.275, 0.672)], (0.022, 0.009), BLACK)
        L([(-0.150, 0.256), (-0.080, 0.232), (0, 0.226), (0.080, 0.232), (0.150, 0.256)], (0.015, 0.015), BLACK)
