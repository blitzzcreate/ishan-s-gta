# Enamel on steel, eight and three quarter meters long, unrolled. Everybody goes one way, from the left to the right: they step out of boats, climb between fields of flowers, cross a hanging bridge over the river while the sun comes up behind the mountains, and dance hand in hand under a tree in blossom on the other side. Flowers as large as people are carried like parasols;
# two in a canoe pass below; at both ends still water with lotus and carp. Who walks there, where, what they wear and carry, the land and the light: all our own; nobody is a portrait. Clear flat colors with soft shading: every piece is an outline of its own that is shaded as if it were a little puffed up.
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
SIZE, PX, SEED = (8.75, 1.01), 200, 12
A0, B0 = 3.2, 5.55      # where the wall bends
def hx(c): return np.array([int(c[i:i + 2], 16) for i in (1, 3, 5)], 'f4') if isinstance(c, str) else np.asarray(c, 'f4')
def sm(t): t = np.clip(t, 0, 1); return t * t * (3 - 2 * t)
def mx(a, b, t): return hx(a) + (hx(b) - hx(a)) * t
def bend(P, n=8, closed=True):
    N = len(P); at = (lambda i: P[i % N]) if closed else (lambda i: P[max(0, min(N - 1, i))]); R = []
    for i in range(N if closed else N - 1):
        a, b, c, d = at(i - 1), at(i), at(i + 1), at(i + 2)
        for k in range(n): t = k / n; R.append(tuple(0.5 * (2 * b[j] + (c[j] - a[j]) * t + (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j]) * t * t + (3 * b[j] - a[j] - 3 * c[j] + d[j]) * t ** 3) for j in (0, 1)))
    return R if closed else R + [tuple(P[-1])]
def tube(P, w, n=6):      # the outline of a limb along P, so wide at each point, round at its end
    Q = bend(P, n, False) if len(P) > 2 else [tuple(np.array(P[0]) + (np.array(P[1]) - np.array(P[0])) * i / n) for i in range(n + 1)]; m = len(Q); L, R = [], []
    for i, q in enumerate(Q): a, b = Q[max(0, i - 1)], Q[min(m - 1, i + 1)]; l = math.hypot(b[0] - a[0], b[1] - a[1]) or 1; f = i / (m - 1) * (len(w) - 1); k = min(len(w) - 2, int(f)); r = (w[k] + (w[k + 1] - w[k]) * (f - k)) / 2; nx, ny = -(b[1] - a[1]) / l * r, (b[0] - a[0]) / l * r; L.append((q[0] + nx, q[1] + ny)); R.append((q[0] - nx, q[1] - ny))
    (x0, y0), (x1, y1) = Q[-2], Q[-1]; l = math.hypot(x1 - x0, y1 - y0) or 1; tip = [(x1 + (x1 - x0) / l * w[-1] * 0.45, y1 + (y1 - y0) / l * w[-1] * 0.45)]; return L + tip + R[::-1]
class Pan:
    def __init__(o, p): o.p, o.k, o.A = p, p.k, p.arr().copy(); o.H, o.W = o.A.shape[:2]; o.N = np.random.default_rng(5).random((97, 97)).astype('f4')
    def rows(o, a, b): i, j = np.floor(a).astype(int), np.floor(b).astype(int); f, h = sm(a - i), sm(b - j); N = o.N; q = lambda x, y: N[x % 97, y % 97]; return (q(i, j) * (1 - f) + q(i + 1, j) * f) * (1 - h) + (q(i, j + 1) * (1 - f) + q(i + 1, j + 1) * f) * h
    def win(o, x0, y0, x1, y1): a, b, c, d = max(0, int(x0 * o.k)), min(o.W, int(x1 * o.k) + 1), max(0, int(o.H - y1 * o.k)), min(o.H, int(o.H - y0 * o.k) + 1); return (a, b, c, d) if b > a and d > c else None
    # one piece by its outline (meters): c its color, hi and lo where the light falls and where not, puff: how far its rounding reaches in (meters), shadow: what it throws on what lies below
    def part(o, P, c, puff=0.012, hi=None, lo=None, soft=0, much=1.0, shadow=0.0, deep=1.0, fold=0):
        if soft: P = bend(P, 8)
        xs, ys = [q[0] for q in P], [q[1] for q in P]; e = puff * 3 + 0.02; w = o.win(min(xs) - e, min(ys) - e, max(xs) + e, max(ys) + e)
        if w is None or w[1] - w[0] < 4 or w[3] - w[2] < 4: return o
        a, b, c0, d = w; m = Image.new('L', ((b - a), (d - c0)), 0); ImageDraw.Draw(m).polygon([(q[0] * o.k - a, o.H - q[1] * o.k - c0) for q in P], fill=255); s = (slice(c0, d), slice(a, b)); M = np.asarray(m, 'f4') / 255
        if shadow: h = np.asarray(m.filter(ImageFilter.GaussianBlur(0.009 * o.k)), 'f4') / 255; u, v = max(1, int(0.007 * o.k)), max(1, int(0.006 * o.k)); g = np.zeros_like(h); g[u:, v:] = h[:-u, :-v]; h = g; o.A[s] *= (1 - shadow * h)[..., None]
        B = np.asarray(m.filter(ImageFilter.GaussianBlur(puff * o.k)), 'f4') / 255; gy, gx = np.gradient(B); l = (gx * 0.62 + gy * 0.78) * puff * o.k * 2.3 * deep + (B - 0.86) * 0.35 * deep
        if fold: Y, X = np.mgrid[c0:d, a:b] / o.k; l = l + fold * (o.rows((X * 34 + 5 * o.rows(X * 6, Y * 5)), Y * 7) - 0.5)
        l = np.clip(l, -0.9, 0.9)[..., None]; col = hx(c); hi = mx(col, '#ffffff', 0.55) if hi is None else hx(hi); lo = col * 0.42 + np.array([6, 6, 22]) if lo is None else hx(lo); C = np.where(l > 0, col + (hi - col) * l, col + (lo - col) * -l); M = (M * much)[..., None]; o.A[s] = o.A[s] * (1 - M) + C * M; return o
    def limb(o, P, w, c, **q): return o.part(tube(P, w), c, puff=max(w) * 0.32, **q)
    def ball(o, x, y, a, b, c, turn=0, **q): co, si = math.cos(math.radians(turn)), math.sin(math.radians(turn)); return o.part([(x + a * math.cos(t) * co - b * math.sin(t) * si, y + a * math.cos(t) * si + b * math.sin(t) * co) for t in (i / 28 * 2 * math.pi for i in range(28))], c, puff=q.pop('puff', min(a, b) * 0.55), **q)
    def petal(o, x, y, a, L, W, c, hi, lo, blunt=5.0, foot=0.6, bow=0.0, cup=0.7, rib=0.2, shade=0.4, seed=0, notch=0.06, squash=1.0):      # one petal or leaf from its foot
        ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a)); R = L * 0.62 + W * 0.4 + 0.02; mxx, my = x + ca * L * 0.5, y + sa * L * 0.5 * squash; w = o.win(mxx - R, my - R, mxx + R, my + R)
        if w is None: return
        i0, i1, j0, j1 = w; Y, X = np.mgrid[j0:j1, i0:i1].astype('f4'); X, Y = (X + 0.5) / o.k, (o.H - Y - 0.5) / o.k; s = (slice(j0, j1), slice(i0, i1)); lx, ly = -0.55 * ca + 0.83 * sa, 0.55 * sa + 0.83 * ca
        def at(dx, dy): dy = dy / squash; u = (dx * ca + dy * sa) / L; return u, (-dx * sa + dy * ca) / (W / 2) - bow * u * u
        def edge(u, v): t = np.clip(u, 0, 1); q = t ** foot * np.maximum(0, 1 - t ** blunt) ** 0.55 * (1 + 0.16 * (o.rows(t * 9 + seed * 3.7, np.sign(v) * 2 + 9 + seed) - 0.5)); return (np.abs(v) - q) * W / 2 + np.maximum(0, u - 1 + notch * (0.5 + 0.5 * np.cos(v * 8 + seed * 2.1))) * L * 0.6 + np.maximum(0, -u) * L
        if shade: u, v = at(X - x - 0.006, Y - y + 0.009); m = (sm(0.5 - edge(u, v) / 0.030) * shade)[..., None]; o.A[s] = o.A[s] * (1 - m * 0.75)
        u, v = at(X - x, Y - y); m = np.clip(0.5 - edge(u, v) / 0.005, 0, 1)[..., None]; t = np.clip(u, 0, 1)[..., None]; c0, c1, c2 = map(hx, c); C = c0 + (c1 - c0) * sm(t / 0.42); C = C + (c2 - C) * sm((t - 0.45) / 0.5); r = o.rows(v * 5 + seed * 5.3, u * 1.6 + seed) - 0.5
        l = np.clip(cup * v * lx * 0.6 + (u - 0.45) * ly * 0.4 + rib * 1.8 * r - 0.3 * np.exp(-(v / 0.12) ** 2) * (1 - np.clip(u, 0, 1)) * (rib > 0) - 0.5 * np.exp(-np.clip(u, 0, 1) / 0.12), -0.95, 0.85)[..., None]; C = np.where(l > 0, C + (hx(hi) - C) * l, C + (hx(lo) - C) * -l); o.A[s] = o.A[s] * (1 - m) + C * m
    def haze(o, x, y, rx, ry, c, much=1.0):
        w = o.win(x - rx * 2.3, y - ry * 2.3, x + rx * 2.3, y + ry * 2.3)
        if w: i0, i1, j0, j1 = w; Y, X = np.mgrid[j0:j1, i0:i1].astype('f4'); m = (np.exp(-(((X / o.k - x) / rx) ** 2 + (((o.H - Y) / o.k - y) / ry) ** 2)) * much)[..., None]; s = (slice(j0, j1), slice(i0, i1)); o.A[s] = o.A[s] * (1 - m) + hx(c) * m

def paint(p):
    r, (W, H) = p.r, SIZE; J = lambda *q: r.uniform(*q); p.fill('#dfe9ee'); o = Pan(p); A = o.A; yy, xx = np.mgrid[0:o.H, 0:o.W].astype('f4'); X, Y = xx / o.k, H - yy / o.k; rad = math.radians; cs = lambda a: math.cos(rad(a)); sn = lambda a: math.sin(rad(a))
    TL, TR = 2.93, 5.79; roof = lambda x: 1.01 - 0.81 * max(0.0, abs(x - 4.375) - 1.175) / 3.2      # (how high the plates reach there)
    def ground(x): return float(np.interp(x, (0.72, 0.95, 1.2, 1.6, 2.1, 2.6, TL), (-0.045, 0.028, 0.055, 0.085, 0.150, 0.262, 0.335))) if x < TL else float(np.interp(x, (TR, 6.1, 6.6, 7.1, 7.6, 7.95, 8.2), (0.335, 0.300, 0.225, 0.138, 0.072, 0.030, -0.045))) if x > TR else 0.335 - 0.150 * (1 - ((x - 4.36) / 1.43) ** 2)
    # the morning: rings of light round the sun, from yellow over cream and pale blue to deep blue
    sx, sy = 4.88, 0.515; D = np.hypot(X - sx, (Y - sy) * 1.12); G = np.degrees(np.arctan2(Y - sy, X - sx))
    for d, c in ((0, '#f2c74e'), (0.34, '#efcb66'), (0.50, '#ecd084'), (0.72, '#e2d1a2'), (0.98, '#c3d3d6'), (1.28, '#a5c5dc'), (1.62, '#86b0d6'), (2.02, '#6699cb'), (2.44, '#457dba'), (2.90, '#2f64a4'), (3.35, '#244c88')): A[D >= d] = hx(c)
    m = ((np.abs((G + 7) % 20 - 10) < 2.6) & (D > 0.33) & (D < 1.95))[..., None]; A[:] = np.where(m, A + (255 - A) * 0.24, A); o.ball(sx, sy, 0.245, 0.245, '#f0ae2a', puff=0.09, hi='#fbe08a', lo='#d9861c')
    for x, y, w in ((3.30, 0.900, 0.20), (5.62, 0.865, 0.24), (4.26, 0.945, 0.17), (5.02, 0.950, 0.13)): [o.ball(x + a * w, y + b * w, q * w, q * w * 0.34, c, puff=0.012, deep=0.6) for a, b, q, c in ((-0.45, 0.0, 0.42, '#e6d3cf'), (0.40, 0.02, 0.50, '#f6efe4'), (0.0, 0.10, 0.52, '#fbf7ee'), (0.05, -0.04, 0.72, '#eedfd8'))]
    # mountains, one of them white, and the woods before them
    o.part([(2.2, 0.28), (2.6, 0.46), (2.95, 0.50), (3.22, 0.585), (3.48, 0.755), (3.585, 0.815), (3.68, 0.770), (3.92, 0.595), (4.25, 0.525), (4.6, 0.470), (5.0, 0.505), (5.35, 0.455), (5.8, 0.555), (6.15, 0.470), (6.6, 0.385), (6.9, 0.28), (6.9, 0.1), (2.2, 0.1)], '#6b90bd', puff=0.02, hi='#9dbbd8', lo='#456c9c')
    o.part([(3.36, 0.675), (3.48, 0.755), (3.585, 0.815), (3.68, 0.770), (3.805, 0.678), (3.745, 0.692), (3.700, 0.650), (3.640, 0.700), (3.585, 0.640), (3.520, 0.695), (3.450, 0.655)], '#f8f8f5', puff=0.012, lo='#a9bfd8'); o.part([(3.585, 0.815), (3.68, 0.770), (3.805, 0.678), (3.745, 0.692), (3.700, 0.650), (3.640, 0.700), (3.620, 0.755)], '#b9cce0', puff=0.008)
    o.part([(2.2, 0.22), (2.7, 0.37), (3.1, 0.415), (3.6, 0.375), (4.1, 0.400), (4.6, 0.350), (5.1, 0.385), (5.6, 0.420), (6.2, 0.385), (6.8, 0.27), (6.9, 0.1), (2.2, 0.1)], '#4b7f94', puff=0.02, hi='#83b0b8', lo='#2f5f78')
    for i in range(64): x = 2.75 + i * 0.051 + J(-0.012, 0.012); h = J(0.055, 0.115); y = 0.235 + 0.03 * math.sin(x * 2.3); o.part([(x - h * 0.27, y), (x + h * 0.27, y), (x, y + h + 0.05)], r.choice(['#2f6f5a', '#3a7d5c', '#25604f']), puff=0.008)
    o.part([(2.6, -0.1), (2.6, 0.235), (3.2, 0.268), (4.0, 0.250), (4.7, 0.268), (5.4, 0.250), (6.1, 0.235), (6.1, -0.1)], '#2f74b4', puff=0.03, hi='#7fb4dc', lo='#1d4f8a')      # the river
    for _ in range(90): x, y = J(3.0, 5.75), J(0.0, 0.245); l = J(0.05, 0.17); o.limb([(x, y), (x + l / 2, y + J(-0.003, 0.003)), (x + l, y)], [0.003, 0.008, 0.002], r.choice(['#6fa9d6', '#a9cfe8', '#1f5a98', '#dceaf2', '#1f5a98']), much=0.8, deep=0.3)
    for i in range(24): y = 0.012 + i * 0.0095; x = sx - 0.10 + J(-0.07, 0.07); l = 0.05 + 0.006 * i + J(0, 0.06); o.limb([(x, y), (x + l / 2, y), (x + l, y)], [0.003, 0.008, 0.002], r.choice(['#f8d668', '#f6e4ae', '#f2b83a']), much=0.85, deep=0.3)
    # still water at both ends, the two hills with their fields of flowers and a pale path along the ridge
    o.part([(-0.2, -0.2), (-0.2, 0.32), (0.55, 0.40), (0.95, 0.30), (1.35, 0.17), (1.6, 0.05), (1.7, -0.2)], '#235c8c', puff=0.04, hi='#5f9cc4', lo='#163f6a'); o.part([(8.95, -0.2), (8.95, 0.32), (8.2, 0.36), (7.80, 0.24), (7.55, 0.08), (7.4, -0.2)], '#235c8c', puff=0.04, hi='#5f9cc4', lo='#163f6a')
    for _ in range(46): x = J(0, 1.3) if r.random() < 0.5 else J(7.7, 8.7); y = J(0.0, 0.26); l = J(0.04, 0.13); o.limb([(x, y), (x + l / 2, y), (x + l, y)], [0.002, 0.007, 0.002], r.choice(['#5f9cc4', '#8fc0dc', '#17456f']), much=0.7, deep=0.3)
    for a, b, side in ((0.72, TL, 1), (TR, 8.2, -1)):
        N = [a + (b - a) * i / 48 for i in range(49)]; cliff = [(3.05, 0.24), (3.13, 0.08), (3.18, -0.1)] if side > 0 else [(5.54, -0.1), (5.59, 0.08), (5.67, 0.24)]; e = [(q, ground(q)) for q in N]
        o.part(([(a, -0.1)] + e + cliff) if side > 0 else (cliff + e + [(b, -0.1)]), '#5b9a48', puff=0.035, hi='#b5d77c', lo='#235a3c', shadow=0.3)
        for i, c in enumerate(('#d9372f', '#f2c83c', '#e88fa4', '#f4efe2', '#7f6ab4', '#e2702a')):      # the fields: bands that follow the hill
            y0, y1 = 0.052 + i * 0.047, 0.084 + i * 0.047; q = [v for v in N if ground(v) - y1 > -0.02]
            rim = lambda y: (float(np.interp(y, (-0.1, 0.08, 0.24, 0.335), (3.18, 3.13, 3.05, TL) if side > 0 else (5.54, 5.59, 5.67, TR))) - 0.014 * side, y); g = ground(TL)
            if len(q) > 3: U, V = [(v, ground(v) - y0) for v in q], [(v, ground(v) - y1 - 0.006 * math.sin(v * 9)) for v in q[::-1]]; o.part((U + [rim(g - y0), rim(g - y1)] + V) if side > 0 else (U + V + [rim(g - y1), rim(g - y0)]), c, puff=0.007, deep=0.8, shadow=0.15); [o.ball(v + J(-0.02, 0.02), ground(v) - J(y0 + 0.004, y1 - 0.004), 0.006, 0.006, mx(c, '#ffffff', 0.45), puff=0.002) for v in q for _ in range(2)]
        o.part([(v, ground(v) + 0.004) for v in N] + [(v, ground(v) - 0.030 * min(1, abs(v - (a if side > 0 else b)) / 0.35)) for v in N[::-1]], '#eadcb6', puff=0.007, hi='#fbf3dc', lo='#a98f5e')
    LEAF = ('#22532f', '#3f7d3a', '#85a94e')
    def leaf(x, y, a, L, w, c=None, bow=None): o.petal(x, y, a, L, w, c or r.choice([LEAF, ('#1f4a34', '#35694a', '#6f9f74'), ('#4d6f24', '#8a9f33', '#c9c65c')]), '#dfe6a0', '#10301f', blunt=2.0, foot=0.65, bow=J(-0.4, 0.4) if bow is None else bow, seed=r.randrange(90), rib=0.25)
    WHT = ('#b7bccb', '#e3e4ea', '#f8f7f2'); PNK = ('#b5486a', '#e79fb2', '#f8dce0'); RED = ('#7c0f14', '#cc2429', '#e84d3e'); GLD = ('#b8761c', '#eeb52c', '#fadf70'); BLU = ('#22408a', '#3f78c4', '#a4c8ec'); ORA = ('#a8441a', '#ea8428', '#f9c470'); VIO = ('#4a3a86', '#8672bc', '#cdbfe6')
    KIND = {'sun': (GLD, ((17, 1.0, 0.36), (13, 0.76, 0.34)), 0.36, '#5a3418', '#2e1a10'), 'poppy': (RED, ((6, 1.0, 1.15), (5, 0.80, 1.05)), 0.17, '#2a1a22', '#e9c23c'), 'peony': (PNK, ((9, 1.0, 0.80), (8, 0.76, 0.74), (6, 0.52, 0.60)), 0.14, '#e8c04a', '#b5486a'), 'daisy': (WHT, ((14, 1.0, 0.36),), 0.27, '#e6ac2c', '#a86a18'), 'corn': (BLU, ((11, 1.0, 0.46), (8, 0.68, 0.40)), 0.20, '#4a2f7c', '#c9a8e0'), 'fire': (ORA, ((8, 1.0, 0.74), (7, 0.72, 0.62)), 0.18, '#7a2418', '#f2cf5a'), 'violet': (VIO, ((8, 1.0, 0.78), (6, 0.68, 0.62)), 0.18, '#f0c83c', '#8a5a1c')}
    def blossom(x, y, R, kind, squash=0.58, turn=0):      # a large flower that looks up and a little toward us
        c, rings, h, hc, hd = KIND[kind]
        for j, (n, L, w) in enumerate(rings):
            for a in sorted((turn + j * 13 + i * 360 / n + J(-6, 6) for i in range(n)), key=lambda a: -sn(a)): f = 0.90 + 0.12 * j; o.petal(x, y, a, R * L * J(0.94, 1.05), R * w, [hx(v) * f for v in c], mx(c[2], '#ffffff', 0.65), mx(c[0], '#1a1030', 0.4), blunt=J(3.2, 6.0), foot=0.55, seed=r.randrange(90), notch=0.08, rib=0.28, bow=J(-0.15, 0.15), squash=squash, shade=0.45)
        o.ball(x, y + R * 0.03, R * h, R * h * (squash + 0.1), hc, puff=R * 0.08); [o.ball(x + R * h * 0.62 * cs(a), y + R * 0.03 + R * h * 0.62 * (squash + 0.1) * sn(a), R * 0.030, R * 0.026, hd, puff=0.002) for a in range(0, 360, 40)]
    def parasol(hx_, hy, lean, ey, R, kind):      # a flower on its stalk, carried
        ex = hx_ + (ey - hy) * math.tan(rad(lean)); fx = hx_ - 0.10 * math.tan(rad(lean)); o.limb([(fx, hy - 0.10), (hx_, hy), (hx_ + (ex - hx_) * 0.5 + 0.008, (hy + ey) / 2), (ex, ey)], [0.010, 0.012, 0.011, 0.010], '#4f8a3c', hi='#a9cf6a', lo='#23502c', shadow=0.25); leaf(hx_ + (ex - hx_) * 0.40, hy + (ey - hy) * 0.40, 40 if lean >= 0 else 140, 0.075, 0.034); blossom(ex, ey, R, kind, turn=J(0, 30))
    # people. x: where the feet stand, y: how high, h: how tall, s: 1 they look to the right, -1 to the left; arms: where each hand is, in parts of h from the shoulder
    SK = ['#e2b08c', '#b97a52', '#8a5638', '#f0cbb0', '#6f4630', '#cf9a70']
    def head(x, y, R, s, skin, hair, kind):
        K = kind or 'short'
        if K == 'afro': o.ball(x - s * R * 0.10, y + R * 0.18, R * 1.38, R * 1.32, hair, puff=R * 0.4, shadow=0.2)
        if K == 'long': o.part([(x + s * R * 0.2, y + R * 1.05), (x - s * R * 1.0, y + R * 0.7), (x - s * R * 1.25, y - R * 0.6), (x - s * R * 1.25, y - R * 2.0), (x - s * R * 0.35, y - R * 1.9), (x - s * R * 0.1, y)], hair, puff=R * 0.3, soft=1, shadow=0.2)
        if K == 'braid': o.limb([(x - s * R * 0.7, y), (x - s * R * 1.25, y - R * 1.1), (x - s * R * 1.10, y - R * 2.7)], [R * 0.60, R * 0.52, R * 0.24], hair, shadow=0.2)
        o.ball(x + s * R * 0.10, y - R * 0.05, R * 0.86, R * 1.0, skin, puff=R * 0.4, shadow=0.2); o.ball(x + s * R * 0.96, y - R * 0.12, R * 0.17, R * 0.14, skin, puff=R * 0.08)
        if K == 'scarf': o.part([(x + s * R * 0.75, y + R * 0.72), (x + s * R * 0.1, y + R * 1.18), (x - s * R * 0.9, y + R * 0.85), (x - s * R * 1.15, y - R * 0.3), (x - s * R * 1.2, y - R * 1.7), (x + s * R * 0.55, y - R * 1.75), (x + s * R * 0.45, y - R * 0.85), (x + s * R * 0.05, y - R * 0.3), (x + s * R * 0.25, y + R * 0.45)], hair, puff=R * 0.25, soft=1)
        elif K == 'turban': o.ball(x - s * R * 0.05, y + R * 0.68, R * 1.18, R * 0.74, hair, puff=R * 0.3); o.limb([(x - s * R * 0.9, y + R * 0.4), (x, y + R * 0.75), (x + s * R * 0.8, y + R * 1.05)], [R * 0.10, R * 0.12, R * 0.08], mx(hair, '#ffffff', 0.4)); o.part([(x + s * R * 0.80, y - R * 0.30), (x + s * R * 0.62, y - R * 1.35), (x - s * R * 0.10, y - R * 1.25), (x - s * R * 0.50, y - R * 0.30), (x + s * R * 0.2, y - R * 0.55)], '#2a2228', puff=R * 0.2, soft=1)
        else:
            o.part([(x + s * R * 0.66, y + R * 0.58), (x + s * R * 0.25, y + R * 1.05), (x - s * R * 0.45, y + R * 1.02), (x - s * R * 0.98, y + R * 0.45), (x - s * R * 1.0, y - R * 0.40), (x - s * R * 0.60, y - R * 0.74), (x - s * R * 0.34, y - R * 0.08), (x - s * R * 0.02, y + R * 0.44)], hair, puff=R * 0.25, soft=1)
            if K == 'bun': o.ball(x - s * R * 0.95, y + R * 0.85, R * 0.46, R * 0.44, hair, puff=R * 0.2)
            if K == 'hat': o.part([(x - s * R * 2.0, y + R * 0.30), (x - s * R * 0.1, y + R * 1.80), (x + s * R * 1.9, y + R * 0.30), (x, y + R * 0.10)], '#e2be6c', puff=R * 0.3, shadow=0.35, lo='#8a6428')
            if K == 'cap': o.part([(x + s * R * 0.75, y + R * 0.45), (x + s * R * 0.35, y + R * 1.18), (x - s * R * 0.55, y + R * 1.12), (x - s * R * 1.02, y + R * 0.42)], '#c8352e', puff=R * 0.25, soft=1); o.limb([(x + s * R * 0.4, y + R * 0.48), (x + s * R * 1.45, y + R * 0.40)], [R * 0.26, R * 0.20], '#a8262c')
            if K == 'wreath': [o.ball(x + s * R * a, y + R * b, R * 0.27, R * 0.25, c, puff=R * 0.1) for a, b, c in ((0.70, 0.62, '#e84d3e'), (0.25, 0.98, '#fadf70'), (-0.28, 1.08, '#f8f7f2'), (-0.78, 0.80, '#e79fb2'), (-1.05, 0.30, '#fadf70'))]
        o.ball(x + s * R * 0.56, y + R * 0.06, R * 0.12, R * 0.15, '#1a1420', puff=0.0015)
    def person(x, y, h, s, top, low, bloom, skin=0, kind='pants', stride=0.13, arms=((0.16, -0.20), (-0.10, -0.30)), sleeve=None, shoes='#33262a', lean=0.0, coat=None, belt=None, wide=1.0, hat=0):
        sk = SK[skin]; q = lambda a, b: (x + s * (a + lean * b) * h, y + b * h); hip, sh = 0.46, 0.765; sl = sleeve or top; far, near = arms
        def arm(hand, back): a = q(-0.055 if back else 0.02, sh - 0.03); b = (a[0] + s * hand[0] * h, a[1] + hand[1] * h); m = ((a[0] + b[0]) / 2 - s * 0.035 * h, (a[1] + b[1]) / 2 - 0.045 * h); o.limb([a, m, b], [0.080 * h, 0.062 * h, 0.044 * h], mx(sl, '#101828', 0.25) if back else sl, shadow=0.25); o.ball(b[0], b[1], 0.028 * h, 0.026 * h, sk); return b
        far = arm(far, 1) if far else None
        for k, st in ((0, -stride), (1, stride * 0.85)):
            f = q(st, 0.022); c = low if kind == 'pants' else sk
            if kind != 'dress' or 1: o.limb([q(0.02 * (1 if k else -1), hip + 0.02), q(st * 0.62 + 0.03, 0.245), f], [0.115 * h * wide, 0.082 * h, 0.055 * h], mx(c, '#0c1428', 0.0 if k else 0.22), shadow=0.2, fold=0.5)
            o.limb([(f[0] - s * 0.018 * h, f[1] - 0.008 * h), (f[0] + s * 0.062 * h, f[1] - 0.014 * h)], [0.040 * h, 0.034 * h], shoes)
        if kind in ('skirt', 'dress'): w = 0.155 if kind == 'skirt' else 0.175; o.part([q(-0.065, 0.56), q(0.065, 0.56), q(0.11, 0.42), q(w + 0.02, 0.17 if kind == 'skirt' else 0.10), q(0.03, 0.145 if kind == 'skirt' else 0.075), q(-w, 0.18 if kind == 'skirt' else 0.10), q(-0.10, 0.42)], low, puff=0.045 * h, soft=1, shadow=0.35, fold=0.9)
        o.part([q(-0.080, sh + 0.012), q(-0.03, sh + 0.035), q(0.035, sh + 0.03), q(0.075, sh - 0.01), q(0.085, 0.63), q(0.066, 0.53), q(0.078, 0.43), q(-0.078, 0.43), q(-0.070, 0.55), q(-0.092, 0.65)], top, puff=0.045 * h, soft=1, shadow=0.35, fold=0.5)
        if coat: o.part([q(-0.095, sh + 0.01), q(-0.02, sh + 0.03), q(0.005, 0.62), q(-0.005, 0.30), q(-0.13, 0.30), q(-0.105, 0.55)], coat, puff=0.04 * h, soft=1, shadow=0.2, fold=0.6); o.part([q(0.045, sh + 0.02), q(0.085, sh - 0.02), q(0.098, 0.55), q(0.10, 0.32), q(0.055, 0.31), q(0.05, 0.6)], coat, puff=0.03 * h, soft=1, fold=0.5)
        if belt: o.part([q(-0.074, 0.475), q(0.074, 0.475), q(0.072, 0.445), q(-0.074, 0.445)], belt, puff=0.01 * h)
        o.limb([q(0.0, sh), q(0.012, sh + 0.06)], [0.060 * h, 0.052 * h], sk); near = arm(near, 0) if near else None; head(*q(0.018, 0.905), 0.078 * h, s, sk, bloom, hat); return far, near
    P, HOLD = person, ((0.15, -0.21), (0.14, 0.02)); K_ = '#231d24'
    def walk(x, h, top, low, hair, skin, flower=None, lean=0, ey=None, R=0.11, **kw):      # one of the procession; flower: which one is carried
        kw.setdefault('arms', HOLD if flower else ((0.15, -0.21), (-0.10, -0.29))); kw.setdefault('stride', J(0.09, 0.14)); _, b = P(x, ground(x), h, 1, top, low, hair, skin, **kw)
        if flower: parasol(b[0], b[1], lean, min(ey or 9, roof(b[0]) - R * 0.42), R, flower)
        return b
    # ---- the hanging bridge: posts, ropes, planks
    def post(x, back):
        c = '#a8262c' if back else '#cf3a30'; g = ground(x); o.limb([(x, g - 0.14), (x, g + 0.50)], [0.050, 0.042], c, shadow=0.35)
        if not back: o.part([(x - 0.085, g + 0.500), (x + 0.085, g + 0.500), (x + 0.050, g + 0.545), (x, g + 0.562), (x - 0.050, g + 0.545)], '#27406e', puff=0.012, shadow=0.3); o.ball(x, g + 0.572, 0.013, 0.013, '#f2c83c'); [o.part([(x - 0.026, g + y), (x + 0.026, g + y), (x + 0.026, g + y + 0.018), (x - 0.026, g + y + 0.018)], '#f2c83c', puff=0.004) for y in (0.08, 0.40)]
    post(TL + 0.045, 1); post(TR - 0.045, 1); rail = lambda k, w, c: o.limb([(TL + (TR - TL) * i / 24, ground(TL + (TR - TL) * i / 24) + k) for i in range(25)], [w, w], c, deep=0.7)
    rail(0.170, 0.007, '#7a4a2a'); [o.limb([(x, ground(x)), (x, ground(x) + 0.170)], [0.0045, 0.0045], '#8a5a34') for x in np.arange(TL + 0.13, TR - 0.05, 0.188)]
    for a, b, c in ((TL, 3.28, 3.74), (TR, 5.44, 4.98)): o.limb([(a, 0.820), (b, 0.560), (c, ground(c) + 0.165)], [0.009, 0.009, 0.008], '#7a4a2a', shadow=0.2)
    x = TL - 0.02
    while x < TR + 0.01: w = J(0.036, 0.050); o.part([(x, ground(x) + 0.003), (x + w, ground(x + w) + 0.003), (x + w, ground(x + w) - 0.024), (x, ground(x) - 0.024)], r.choice(['#b9824a', '#a8713c', '#c8935a', '#9a6434']), puff=0.004, deep=0.8, lo='#4a2c18'); x += w + 0.006
    rail(-0.031, 0.009, '#5a3620')
    # ---- boats have landed at the left; the procession, from the last ones up to the first
    for x, y, L, c in ((0.98, 0.105, 0.40, '#8a4a2c'), (1.30, 0.060, 0.36, '#c8352e')):
        o.part([(x - L * 0.52, y + 0.060), (x - L * 0.36, y - 0.018), (x + L * 0.34, y - 0.018), (x + L * 0.54, y + 0.075), (x + L * 0.36, y + 0.034), (x - L * 0.34, y + 0.030)], c, puff=0.014, shadow=0.4, hi=mx(c, '#ffffff', 0.5)); o.limb([(x - L * 0.50, y + 0.058), (x - L * 0.34, y + 0.032), (x + L * 0.36, y + 0.036), (x + L * 0.53, y + 0.074)], [0.007, 0.007, 0.007], '#f0dcae')
    P(0.96, 0.110, 0.27, 1, '#f2c83c', '#3a4a6a', K_, 5, hat='hat', arms=((0.18, -0.10), (0.20, -0.05)), stride=0.05); o.limb([(1.02, 0.285), (1.08, 0.04)], [0.007, 0.010], '#c98f4a')
    walk(1.47, 0.29, '#e84d3e', '#27406e', '#4a2c1c', 3, 'daisy', -8, 0.50, 0.075, stride=0.15); walk(1.70, 0.36, '#f0ebe0', '#7f6ab4', K_, 1, 'fire', 6, 0.575, 0.090, kind='skirt', hat='braid')
    b = walk(1.94, 0.40, '#2f7a6a', '#4a3a34', '#d8d4cc', 0, coat='#3f5f8e', arms=((0.14, -0.22), (0.19, -0.14)), hat='short'); o.limb([(b[0], b[1] + 0.01), (b[0] + 0.025, ground(1.94) + 0.005)], [0.009, 0.008], '#6a4424')
    walk(2.14, 0.42, '#eab42e', '#eab42e', '#c8352e', 2, 'peony', -5, 0.70, 0.105, kind='dress', hat='scarf', stride=0.09); b = walk(2.36, 0.43, '#d9602c', '#33415c', '#5f7fae', 1, hat='turban', arms=((0.16, 0.08), (0.18, 0.06)))
    o.part([(b[0] - 0.075, b[1] + 0.020), (b[0] + 0.065, b[1] + 0.020), (b[0] + 0.050, b[1] - 0.035), (b[0] - 0.060, b[1] - 0.035)], '#b9793a', puff=0.012, shadow=0.35); [o.ball(b[0] + a, b[1] + 0.032 + abs(a) * -0.2, 0.021, 0.020, c, puff=0.007) for a, c in ((-0.050, '#d9372f'), (-0.015, '#f2c83c'), (0.020, '#8fae3a'), (0.045, '#d9372f'))]
    walk(2.58, 0.44, '#f4efe4', '#a83a4a', '#8a3c1e', 3, 'corn', 7, 0.80, 0.105, hat='long', kind='skirt'); walk(2.77, 0.30, '#4f9a56', '#5a3a6a', K_, 4, hat='afro', arms=((0.17, 0.06), (0.14, 0.14)), stride=0.15)
    walk(3.10, 0.47, '#3f7fb8', '#e6d6ae', K_, 4, 'sun', -4, 0.900, 0.130, belt='#f2c83c'); b = walk(3.36, 0.44, '#c8352e', '#2a2f44', K_, 5, hat='bun', arms=((0.13, 0.30), (0.10, 0.33)), stride=0.15); tx, ty = b[0] + 0.022, b[1] + 0.040      # she holds a tambourine up high
    o.ball(tx, ty, 0.060, 0.050, '#c98a45', 18, puff=0.008, shadow=0.3); o.ball(tx - 0.003, ty + 0.003, 0.050, 0.040, '#f4e8cc', 18, puff=0.006); [o.ball(tx + 0.056 * cs(a), ty + 0.047 * sn(a), 0.0085, 0.0075, '#f2c83c', puff=0.002) for a in range(10, 370, 60)]
    walk(3.60, 0.33, '#f2c83c', '#2f7a52', '#8a4a24', 0, 'poppy', 5, 0.640, 0.080, stride=0.15); walk(3.84, 0.48, '#6a4a92', '#6a4a92', '#e8e0d0', 2, 'peony', 3, 0.915, 0.130, kind='dress', hat='scarf', stride=0.09)
    b = walk(4.12, 0.48, '#f0ebe0', '#7a4a34', K_, 1, coat='#1f6a6a', arms=((0.20, -0.16), (0.22, -0.13)), hat='cap'); o.part([(b[0] - 0.050, b[1] - 0.080), (b[0] + 0.070, b[1] - 0.080), (b[0] + 0.076, b[1] + 0.020), (b[0] - 0.056, b[1] + 0.020)], '#d9602c', puff=0.016, shadow=0.35); o.ball(b[0] + 0.010, b[1] + 0.021, 0.066, 0.017, '#f6ecd4', puff=0.005); o.limb([(b[0] - 0.02, b[1] + 0.05), (b[0] + 0.03, b[1] + 0.024)], [0.007, 0.009], '#8a5a34')      # and he a drum
    walk(4.40, 0.47, '#e88fa4', '#3a4a86', '#5a3420', 3, 'corn', -6, 0.905, 0.120, hat='braid', kind='skirt'); walk(4.62, 0.31, '#f4f0e6', '#c8352e', K_, 5, stride=0.16, arms=((0.18, 0.05), (0.16, 0.16)), hat='wreath')
    walk(4.90, 0.49, '#2f6f4a', '#39343c', '#3a2a22', 2, arms=((0.10, 0.10), (0.12, 0.09)), belt='#c98f4a'); P(4.895, ground(4.90) + 0.245, 0.27, 1, '#f2c83c', '#c8352e', K_, 2, stride=0.05, arms=((0.20, 0.16), (0.16, 0.20)), hat='short')      # one carries a small one on the shoulders
    walk(5.17, 0.46, '#e9e2f0', '#d9602c', '#dcd8d0', 0, 'violet', 4, 0.915, 0.120, kind='skirt', hat='bun', stride=0.09); walk(5.42, 0.47, '#d9a83a', '#27406e', K_, 1, coat='#8a2f3c', hat='hat', arms=((0.15, -0.20), (0.20, -0.10))); walk(5.62, 0.34, '#3f9ab0', '#5a4a34', '#c98a3c', 3, 'daisy', -5, 0.730, 0.085, stride=0.15)
    rail(0.140, 0.0085, '#8a5530'); [o.limb([(x, ground(x) - 0.02), (x, ground(x) + 0.142)], [0.006, 0.006], '#9a6a3c', shadow=0.2) for x in np.arange(TL + 0.06, TR - 0.02, 0.188)]; post(TL, 0); post(TR, 0)
    # ---- the other side: the tree in blossom, lanterns, all hand in hand
    for Q, w in (([(6.54, 0.18), (6.50, 0.36), (6.40, 0.50), (6.18, 0.66)], [0.085, 0.062, 0.045, 0.016]), ([(6.50, 0.38), (6.62, 0.52), (6.86, 0.54), (7.14, 0.45)], [0.046, 0.036, 0.024, 0.010]), ([(6.44, 0.46), (6.46, 0.60), (6.56, 0.70)], [0.034, 0.024, 0.010]), ([(6.34, 0.56), (6.14, 0.58), (5.98, 0.66)], [0.026, 0.018, 0.008])): o.limb(Q, w, '#6a4632', hi='#b98a62', lo='#2f1c16', shadow=0.3, fold=0.8)
    CL = ((6.02, 0.725, 0.150, 0.070), (6.24, 0.755, 0.170, 0.075), (6.48, 0.705, 0.170, 0.080), (6.70, 0.625, 0.160, 0.070), (6.92, 0.560, 0.155, 0.064), (7.14, 0.490, 0.140, 0.058), (7.33, 0.430, 0.105, 0.045), (6.36, 0.640, 0.120, 0.050), (6.10, 0.655, 0.100, 0.042))
    for x, y, a, b in CL: o.part([(x + a * (1 + 0.13 * math.sin(i * 2.7 + x * 9)) * cs(i * 15), y + b * (1 + 0.16 * math.sin(i * 3.1 + x * 7)) * sn(i * 15)) for i in range(24)], r.choice(['#e08ea6', '#e9a5b6', '#d97f9a']), puff=0.022, hi='#fbe2e6', lo='#9a3f62', shadow=0.35)
    for x, y, a, b in CL:
        for _ in range(int(150 * a)): t, q = J(0, 360), math.sqrt(r.random()); u, v = x + a * q * cs(t), y + b * q * sn(t); c = r.choice(['#fdf0f0', '#f8cfd6', '#f2b3c0', '#fbe2e6']); [o.ball(u + 0.0085 * cs(k * 72 + t), v + 0.0085 * sn(k * 72 + t), 0.0075, 0.0070, c, puff=0.002) for k in range(5)]; o.ball(u, v, 0.0045, 0.0045, '#d9903c', puff=0.001)
    for x, y0, y, c in ((5.96, 0.66, 0.545, '#d9372f'), (7.40, 0.42, 0.330, '#f2a92c'), (6.76, 0.58, 0.500, '#f6e2a0')): o.limb([(x, y0), (x, y)], [0.003, 0.003], '#4a2c1c'); o.ball(x, y - 0.026, 0.030, 0.034, c, puff=0.014, hi='#fff2c4'); [o.part([(x - 0.014, y - 0.026 + k), (x + 0.014, y - 0.026 + k), (x + 0.014, y - 0.020 + k), (x - 0.014, y - 0.020 + k)], '#3a2420', puff=0.002) for k in (-0.036, 0.030)]
    RING = (('#cf3a30', '#2a2f44', K_, 0, 'short', 'pants', None), ('#f4efe4', '#3f78c4', '#6a3a1e', 3, 'wreath', 'skirt', None), ('#eab42e', '#5a3a6a', K_, 4, 'afro', 'pants', None), ('#2f8a7a', '#2f8a7a', '#f0e4cc', 1, 'scarf', 'dress', None), ('#e9e2d4', '#8a4a34', '#c9c4bc', 5, 'short', 'pants', '#27406e'), ('#e88fa4', '#7a2f4a', K_, 2, 'braid', 'skirt', None), ('#5f8fc4', '#d9a83a', '#a85a24', 0, 'cap', 'pants', None), ('#d9602c', '#f0e6d0', K_, 1, 'wreath', 'skirt', None))
    for i in (0, 2, 4, 6, 1, 3, 5, 7): t, l, hr, sk, ht, kd, ct = RING[i]; x = 6.075 + 0.176 * i; P(x, ground(x) + (0.012 if i % 2 == 0 else -0.010), 0.300 - 0.008 * i, 1 if i % 2 else -1, t, l, hr, sk, kind=kd, hat=ht, coat=ct, stride=J(0.07, 0.15), arms=((0.265, 0.03 + 0.03 * (i % 3)), (-0.225, 0.05)))
    for _ in range(26): x = J(5.9, 7.6); y = ground(x) + J(-0.10, 0.30); o.ball(x, y, 0.0085, 0.0050, r.choice(['#f8cfd6', '#fdf0f0', '#e9a5b6']), J(0, 180), puff=0.002)
    # ---- below the bridge: a canoe with two, red salmon; lotus and carp at the ends
    x, y = 3.98, 0.050
    for a, c, k, hr, ht in ((-0.135, '#f2c83c', 2, K_, 'braid'), (0.085, '#e84d3e', 3, '#6a3a1e', 'hat')): o.limb([(x + a, y + 0.02), (x + a + 0.004, y + 0.115)], [0.075, 0.066], c, shadow=0.3, fold=0.5); head(x + a + 0.008, y + 0.172, 0.034, 1, SK[k], hr, ht); o.limb([(x + a + 0.01, y + 0.105), (x + a + 0.055, y + 0.070), (x + a + 0.090, y + 0.095)], [0.028, 0.024, 0.018], c, shadow=0.2); o.limb([(x + a + 0.075, y + 0.150), (x + a + 0.110, y - 0.020)], [0.007, 0.008], '#e2be6c'); o.part([(x + a + 0.100, y - 0.010), (x + a + 0.124, y - 0.012), (x + a + 0.128, y - 0.060), (x + a + 0.104, y - 0.058)], '#e2be6c', puff=0.004)
    o.part([(x - 0.330, y + 0.078), (x - 0.240, y - 0.016), (x + 0.235, y - 0.016), (x + 0.330, y + 0.084), (x + 0.215, y + 0.036), (x - 0.215, y + 0.034)], '#a8522c', puff=0.016, hi='#e8a878', lo='#4a1e12', shadow=0.45); o.limb([(x - 0.325, y + 0.076), (x - 0.215, y + 0.038), (x + 0.215, y + 0.040), (x + 0.325, y + 0.082)], [0.008, 0.008, 0.008], '#f0dcae'); [o.part([(x + a, y + 0.022), (x + a + 0.020, y + 0.004), (x + a, y - 0.012), (x + a - 0.020, y + 0.004)], '#27406e', puff=0.003) for a in (-0.15, -0.075, 0.0, 0.075, 0.15)]
    def fish(x, y, a, L, c, spots=()):
        q = lambda u, v: (x + (u * cs(a) - v * sn(a)) * L, y + (u * sn(a) + v * cs(a)) * L); o.part([q(-0.34, 0.0), q(-0.52, 0.17), q(-0.46, 0.0), q(-0.52, -0.17)], c, puff=0.006, shadow=0.25); o.part([q(*v) for v in ((0.50, 0.0), (0.36, 0.12), (0.06, 0.155), (-0.24, 0.07), (-0.38, 0.0), (-0.24, -0.07), (0.06, -0.145), (0.36, -0.11))], c, puff=0.012, soft=1, shadow=0.3); [o.part([q(u, v * 1.5), q(u - 0.09, v * 2.6), q(u - 0.14, v * 1.0)], c, puff=0.004) for u, v in ((0.12, 0.09), (0.12, -0.09))]
        for u, v, k in spots: o.ball(*q(u, v), 0.075 * L * k, 0.055 * L * k, '#e8622a', a, puff=0.004)
        o.ball(*q(0.37, 0.045), 0.0055, 0.0055, '#14161c', puff=0.001)
    fish(5.12, 0.048, 172, 0.21, '#d9372f'); fish(5.36, 0.100, 165, 0.17, '#e2563c'); fish(3.38, 0.050, 8, 0.16, '#d9372f')
    def pad(x, y, a): o.ball(x, y, a, a * 0.40, r.choice(['#4f9a56', '#3f8a5a', '#6fae5a']), puff=0.012, hi='#c4e29a', lo='#1f5a40', shadow=0.4); [o.limb([(x, y + a * 0.05), (x + a * 0.78 * cs(t), y + a * 0.31 * sn(t))], [0.003, 0.0015], '#a9d08a', deep=0.3) for t in range(10, 360, 50)]
    def lotus(x, y, R, c=PNK):
        for A_, k in (((90, 58, 122), 1.0), ((74, 106, 34, 146), 0.94), ((90, 14, 166), 0.86), ((52, 128, -6, 186), 0.66)):
            for a in A_: o.petal(x, y, a, R * k * J(0.95, 1.05), R * 0.44, c, '#ffffff', mx(c[0], '#1a1030', 0.3), blunt=2.4, foot=0.6, seed=r.randrange(90), rib=0.2, shade=0.4, squash=0.92)
        o.ball(x, y + R * 0.14, R * 0.17, R * 0.10, '#f0c83c', puff=0.004)
    for q in ((0.10, 0.045, 0.075), (0.30, 0.130, 0.085), (0.49, 0.050, 0.095), (0.63, 0.185, 0.080), (0.80, 0.075, 0.070), (8.66, 0.050, 0.075), (8.46, 0.120, 0.085), (8.27, 0.045, 0.090), (8.10, 0.170, 0.080), (7.93, 0.065, 0.065)): pad(*q)
    fish(0.22, 0.085, 14, 0.19, '#f6efe2', ((0.22, 0.03, 1.5), (-0.10, 0.02, 1.2))); fish(0.70, 0.125, 196, 0.17, '#e8782c'); fish(8.55, 0.085, 168, 0.18, '#f6efe2', ((0.18, 0.0, 1.4), (-0.14, 0.02, 1.3))); fish(8.02, 0.110, 20, 0.16, '#e8782c')
    lotus(0.42, 0.075, 0.115); lotus(0.115, 0.060, 0.075, WHT); lotus(8.36, 0.075, 0.115, WHT); lotus(8.64, 0.060, 0.075); lotus(0.72, 0.185, 0.085, WHT); lotus(8.00, 0.150, 0.085)
    for x, h in ((1.08, 0.20), (1.12, 0.26), (1.16, 0.17), (7.66, 0.22), (7.71, 0.27), (7.76, 0.18)): o.limb([(x, 0.0), (x + 0.006, h * 0.6), (x + 0.018, h)], [0.007, 0.006, 0.003], '#6f9a3c'); o.limb([(x + 0.014, h - 0.055), (x + 0.018, h)], [0.017, 0.015], '#6a3a22')
    # a few that grow before the hills, larger than life
    for x, y, R, k in ((1.92, 0.050, 0.085, 'poppy'), (2.66, 0.090, 0.110, 'peony'), (6.02, 0.095, 0.110, 'fire'), (6.92, 0.040, 0.080, 'corn'), (2.32, 0.030, 0.075, 'daisy'), (6.46, 0.050, 0.085, 'sun')): [leaf(x, y - R * 0.2, a, R * 1.5, R * 0.55) for a in (30, 150, 92)]; blossom(x, y, R, k, 0.80, J(0, 40))
    # white cranes over the river, the way the people go
    for x, y, k in ((3.42, 0.905, 0.95), (3.60, 0.850, 0.75), (4.66, 0.925, 0.95), (4.82, 0.850, 0.80), (4.98, 0.905, 0.70), (2.44, 0.755, 0.65)):
        for a, L in ((118, 0.105), (104, 0.120), (90, 0.115)): o.petal(x, y, a, L * k, 0.034 * k, WHT, '#ffffff', '#8c97ae', blunt=3, foot=0.5, shade=0.3, seed=a)
        for a, L in ((66, 0.10), (52, 0.105), (38, 0.09)): o.petal(x + 0.008 * k, y, a, L * k, 0.030 * k, ('#9aa6bc', '#ccd3de', '#eef0f2'), '#ffffff', '#7a86a0', blunt=3, foot=0.5, shade=0.3, seed=a)
        o.part([(x - 0.045 * k, y), (x, y + 0.014 * k), (x + 0.045 * k, y + 0.008 * k), (x + 0.105 * k, y + 0.012 * k), (x + 0.045 * k, y - 0.006 * k), (x, y - 0.014 * k)], '#fbfbf8', puff=0.006 * k, shadow=0.2); o.limb([(x + 0.095 * k, y + 0.011 * k), (x + 0.130 * k, y + 0.008 * k)], [0.006 * k, 0.003], '#d9602c'); o.limb([(x - 0.04 * k, y), (x - 0.105 * k, y - 0.008 * k)], [0.005 * k, 0.003], '#4a4a56')
    # six plates: hair-thin joints; the gloss of the enamel is the page's
    for x in (1.60, A0, 4.375, B0, 7.15): i = int(x * o.k); A[:, i - 1:i + 1] *= 0.42; A[:, i + 1:i + 2] *= 1.05
    p.put(251 * (np.clip(A, 0, 255) / 255) ** 1.14)
