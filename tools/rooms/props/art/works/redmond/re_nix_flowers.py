# Flowers that fall down the corner of a slim tower, four floors high, on cement boards: at the top long clusters of lilac hang down, below them one large orange lily, a scarlet dahlia, a round one in yellow and apricot, cornflowers, a handful of small white stars; at the foot only loose petals drift over the bare wall. All over a dark wine-colored cloth with waving edges.
# Every petal is laid on its own, from the farthest to the nearest, as from the can: soft edge, light from the upper left, a shadow on what lies below. Which flowers, how large, in which order and how they lean: our own.
import math
import numpy as np
from PIL import Image, ImageDraw
SIZE, PX, SEED = (4.7, 10.6), 84, 14
def hx(c): return np.array([int(c[i:i + 2], 16) for i in (1, 3, 5)], 'f4') if isinstance(c, str) else np.asarray(c, 'f4')
def sm(t): t = np.clip(t, 0, 1); return t * t * (3 - 2 * t)
class Can:
    def __init__(o, p): o.p, o.k, o.A, o.g = p, p.k, p.arr().copy(), np.random.default_rng(5); o.N = o.g.random((97, 97)).astype('f4')
    def rows(o, a, b, s): a, b = a / s, b / s; i, j = np.floor(a).astype(int), np.floor(b).astype(int); f, h = sm(a - i), sm(b - j); N = o.N; q = lambda x, y: N[x % 97, y % 97]; return (q(i, j) * (1 - f) + q(i + 1, j) * f) * (1 - h) + (q(i, j + 1) * (1 - f) + q(i + 1, j + 1) * f) * h
    def part(o, x, y, r):
        H, W = o.A.shape[:2]; x0, x1, y0, y1 = int((x - r) * o.k), int((x + r) * o.k) + 1, int(H - (y + r) * o.k), int(H - (y - r) * o.k) + 1; x0, x1, y0, y1 = max(0, x0), min(W, x1), max(0, y0), min(H, y1)
        if x1 <= x0 or y1 <= y0: return None
        Y, X = np.mgrid[y0:y1, x0:x1].astype('f4'); return (slice(y0, y1), slice(x0, x1)), (X + 0.5) / o.k, (H - Y - 0.5) / o.k
    def over(o, s, c, m): m = m[..., None]; o.A[s] = o.A[s] * (1 - m) + c * m
    # one petal from its foot x, y in the direction a (degrees), L long, W wide. c: its colors at the foot, in the middle, at the tip; hi, lo: where the light falls, where it does not; flat: squeezed so much in height (a blossom seen aslant); blunt: 2 pointed .. 8 round
    def petal(o, x, y, a, L, W, c, hi, lo, blunt=5.0, foot=0.6, bend=0.0, cup=0.55, rib=0.16, shade=0.45, soft=0.010, flat=(1.0, 1.0), seed=0, much=1.0, notch=0.05, rim=0.12):
        q = o.part(x + math.cos(math.radians(a)) * L * 0.5 * flat[0], y + math.sin(math.radians(a)) * L * 0.5 * flat[1], (L * 0.62 + W * 0.35) * max(flat) + 0.06)
        if q is None: return
        s, X, Y = q; ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a)); lx, ly = -0.55 * ca + 0.83 * sa, 0.55 * sa + 0.83 * ca
        def at(dx, dy): dx, dy = dx / flat[0], dy / flat[1]; u = (dx * ca + dy * sa) / L; return u, (-dx * sa + dy * ca) / (W / 2) - bend * u * u
        def edge(u, v): t = np.clip(u, 0, 1); w = t ** foot * np.maximum(0, 1 - t ** blunt) ** 0.55 * (1 + 0.10 * (o.rows(t * 7 + seed * 3.7, np.sign(v) * 2 + 9 + seed, 1.0) - 0.5)); tip = notch * (0.5 + 0.5 * np.cos(v * 7 + seed * 2.1)); return (np.abs(v) - w) * W / 2 + np.maximum(0, u - 1 + tip) * L * 0.6 + np.maximum(0, -u) * L
        if shade: u, v = at(X - x - 0.035, Y - y + 0.055); o.over(s, o.A[s] * 0.30, sm(0.5 - edge(u, v) / 0.15) * shade * much)
        u, v = at(X - x, Y - y); m = np.clip(0.5 - edge(u, v) / soft, 0, 1) * much; t = np.clip(u, 0, 1)[..., None]; c0, c1, c2 = map(hx, c); col = c0 + (c1 - c0) * sm(t / 0.42); col = col + (c2 - col) * sm((t - 0.45) / 0.5)
        r = o.rows(v * 4.5 + seed * 5.3, u * 1.3 + seed, 1.0) * 0.6 + o.rows(v * 11 + seed * 2.9, u * 2.0 + seed, 1.0) * 0.4 - 0.5; w = np.clip(np.clip(u, 0, 1) ** foot, 0.1, 1); e = np.abs(v) / w
        l = cup * v * lx * 0.62 + (u - 0.45) * ly * 0.35 + rib * 2.2 * r + rim * np.exp(-((1 - e) / 0.13) ** 2) - 0.32 * np.exp(-(v / 0.10) ** 2) * np.clip(1 - u, 0, 1) * (rib > 0) - 0.55 * np.exp(-np.clip(u, 0, 1) / 0.13)
        l = np.clip(l, -0.95, 0.85)[..., None]; col = np.where(l > 0, col + (hx(hi) - col) * l, col + (hx(lo) - col) * -l); o.over(s, col, m)
    def blob(o, x, y, r, c, much=1.0, flat=(1, 1)):
        q = o.part(x, y, r * 2.4 * max(flat))
        if q: s, X, Y = q; o.over(s, hx(c), np.exp(-(((X - x) / flat[0]) ** 2 + ((Y - y) / flat[1]) ** 2) / r ** 2) * much)
    def dot(o, x, y, r, c, much=1.0, soft=0.35):
        q = o.part(x, y, r * 1.5 + 0.01)
        if q: s, X, Y = q; o.over(s, hx(c), sm((1 + soft / 2 - np.hypot(X - x, Y - y) / r) / soft) * much)
    def ink(o, f, much=1.0): m = Image.new('L', (o.A.shape[1], o.A.shape[0]), 0); f(ImageDraw.Draw(m)); return np.asarray(m, 'f4') / 255 * much

def bend(P, n=10):      # a smooth closed line through the points
    N = len(P); R = []
    for i in range(N):
        a, b, c, d = P[i - 1], P[i], P[(i + 1) % N], P[(i + 2) % N]
        for k in range(n): t = k / n; R.append(tuple(0.5 * (2 * b[j] + (c[j] - a[j]) * t + (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j]) * t * t + (3 * b[j] - a[j] - 3 * c[j] + d[j]) * t ** 3) for j in (0, 1)))
    return R
def paint(p):
    r, (W, H) = p.r, SIZE; p.fill('#555964'); o = Can(p); A = o.A; yy, xx = np.mgrid[0:A.shape[0], 0:A.shape[1]].astype('f4'); X, Y = xx / o.k, H - yy / o.k; J = lambda *q: r.uniform(*q); rad = math.radians; co, si = (lambda a: math.cos(rad(a))), (lambda a: math.sin(rad(a)))
    n = p.noise(2.2, 4)[..., None]; A *= 0.95 + 0.10 * n; A *= (1 - 0.10 * sm((1.2 - Y) / 1.2))[..., None]
    # the dark cloth: it falls in waves from the eaves, gathers in the middle and swings out once more below
    cloth = bend([(-0.6, 11.4), (2.4, 11.6), (5.4, 11.4), (5.2, 8.6), (4.62, 6.9), (5.0, 5.2), (4.72, 3.4), (4.05, 2.25), (4.28, 1.45), (3.55, 0.72), (2.55, 0.98), (1.95, 1.75), (1.05, 1.95), (0.22, 2.75), (0.46, 4.05), (-0.25, 5.4), (0.16, 7.0), (-0.45, 8.9)]); m = o.ink(lambda d: d.polygon([p.to(*q) for q in cloth], fill=255))[..., None]
    t = Y[..., None] / H; wine = hx('#24202f') + (hx('#451624') - hx('#24202f')) * sm((0.80 - t) / 0.42); wine = wine + (hx('#1d0e18') - wine) * sm((0.22 - t) / 0.16) * 0.8
    f = o.rows(X * 0.9 + 0.35 * np.sin(Y * 1.1), Y * 0.16, 1.0)[..., None] * 0.65 + o.rows(X * 2.6 + 0.8 * np.sin(Y * 0.8), Y * 0.3 + 7, 1.0)[..., None] * 0.35; wine = wine * (0.62 + 0.80 * f); A[:] = A * (1 - m) + wine * m      # its folds run downward
    turn = lambda a: 1 + 0.17 * math.cos(rad(a - 118))      # petals that look up to the light are lighter
    def leaf(x, y, a, L, w, much=1.0): o.petal(x, y, a, L, w, ('#141d14', '#263a24', '#3f5c36'), '#7f9c5a', '#0c120c', blunt=2.0, foot=0.7, shade=0.4, seed=r.randrange(99), bend=J(-0.4, 0.4), cup=0.9, much=much)
    # lilac that hangs down: from the open florets at the top to the buds at the tip, painted from the tip upward
    LIL = [('#5d4a9c', '#9b87d4', '#d9cdf0'), ('#6a50a4', '#a892da', '#e2d6f4'), ('#4a4f9e', '#7f8fd2', '#c4d0ef')]; PAL = [('#a08fc0', '#ddd2ee', '#f6f2f8'), ('#b0a0c8', '#e6ddf0', '#fbf8f8')]; BLU = [('#2f4f94', '#5f8fcc', '#a9cbec'), ('#384a98', '#6f8cd0', '#b9c8ee')]
    def raceme(x, y, L, w, lean, cols, N):
        for i in range(8): t = i / 8; o.petal(x + lean * t, y - L * t, -90 + J(-4, 4), L / 7, 0.05, ['#2f4028'] * 3, '#6f8a4c', '#151d12', blunt=8, foot=0.1, shade=0.2, rib=0)
        for i in range(N):
            t = 1 - (i + J(0, 0.8)) / N; q = w * 0.5 * (1 - t) ** 0.62 * (1 if t > 0.10 else 0.72 + 2.8 * t); u = J(-1, 1); u = u * abs(u) ** 0.35; fx, fy = x + lean * t + u * q, y - L * t + J(-0.03, 0.03); s = (0.235 - 0.135 * t) * J(0.85, 1.15); f = (1.06 - 0.24 * u) * J(0.86, 1.08) * (0.80 if t > 0.86 else 1.0); c = [hx(v) * f for v in r.choice(cols)]; a = 90 + 46 * -u + J(-34, 34)
            if t > 0.86: o.petal(fx, fy, -90 + 30 * u + J(-20, 20), s * 1.1, s * 0.75, [c[0], c[0], c[1]], c[2], c[0] * 0.5, blunt=3, foot=0.5, shade=0.5, seed=r.randrange(99), soft=0.014); continue
            o.petal(fx, fy, a, s, s * 1.18, c, hx('#ffffff') * min(1, f), c[0] * 0.45, blunt=7, foot=0.42, shade=0.62, seed=r.randrange(99), notch=0.14, soft=0.014, rib=0.22); o.petal(fx, fy + s * 0.12, a + 180 + J(-22, 22), s * 0.66, s * 0.62, [c[0] * 0.8, c[0], c[1]], c[2], c[0] * 0.4, blunt=3.5, foot=0.5, shade=0.35, seed=r.randrange(99), soft=0.014, rib=0.12); o.dot(fx + co(a) * s * 0.20, fy + si(a) * s * 0.20, s * 0.10, '#f3e6a8', 0.75, soft=0.9)
    for q in ((0.35, 10.72, -60, 1.1, 0.42), (1.25, 10.8, -112, 1.0, 0.40), (2.10, 10.75, -70, 1.2, 0.44), (2.95, 10.8, -118, 1.0, 0.40), (3.85, 10.75, -74, 1.1, 0.42), (4.55, 10.7, -120, 0.9, 0.38)): leaf(*q)
    raceme(0.52, 10.45, 2.05, 0.72, 0.10, LIL, 62); raceme(3.02, 10.50, 2.25, 0.74, -0.06, BLU, 66); raceme(4.18, 10.55, 2.85, 0.78, 0.04, LIL, 78); raceme(1.62, 10.60, 3.35, 0.88, -0.10, PAL + LIL[:1], 92)
    # a lily: three narrow and three broad petals that roll back, freckles, long stamens
    def lily(x, y, R, tilt, flat):
        C = ('#8a3a12', '#dc6f22', '#f0a350'); hi, lo = '#fbd9a4', '#5e1c0c'
        for layer, w, L in ((0, 0.42, 0.95), (1, 0.60, 1.0)):
            for i in range(3):
                a = tilt + 60 * (1 - layer) + 120 * i + J(-6, 6); f = turn(a) * (0.86 if layer == 0 else 1.0); c = [hx(v) * f for v in C]; b = J(-0.45, 0.45); o.petal(x, y, a, R * L * J(0.95, 1.05), R * w, c, hi, lo, blunt=1.9, foot=0.70, bend=b, cup=1.0, rib=0.20, shade=0.62, flat=flat, seed=r.randrange(99), soft=0.016, rim=0.26, notch=0.0)
                o.petal(x, y, a, R * L * 0.80, R * w * 0.12, [hx('#f6d98a') * f] * 2 + [hx('#eaa04e') * f], '#fff2c4', '#a85a1c', blunt=1.4, foot=0.3, bend=b * 3.2, shade=0, rib=0, flat=flat, soft=0.04, much=0.65, rim=0)
                for _ in range(15): u, v = J(0.16, 0.56), J(-0.62, 0.62); e = R * w * 0.5 * (u ** 0.62); s = v * e + b * u * u * R * w * 0.5; o.dot(x + (co(a) * u * R * L - si(a) * s) * flat[0], y + (si(a) * u * R * L + co(a) * s) * flat[1], R * J(0.010, 0.019), '#5e160c', 0.85, soft=0.6)
        o.blob(x, y, R * 0.12, '#8fa03c', 0.9)
        for i, a in enumerate((198, 218, 236, 254, 274, 226)): L = R * (0.60 if i < 5 else 0.78); b = J(-0.5, 0.5); o.petal(x, y, a, L, R * 0.040, ('#b9b45a', '#dfd79a', '#ece6b8'), '#fffbe0', '#7a7a34', blunt=9, foot=0.05, bend=b, shade=0.75, rib=0, soft=0.012, rim=0); ex, ey = x + co(a) * L, y + si(a) * L; o.petal(ex - co(a + 80) * R * 0.075, ey - si(a + 80) * R * 0.075, a + 80, R * (0.15 if i < 5 else 0.06), R * 0.05, ('#4a1c10', '#7a3018', '#96441f'), '#c9743a', '#2a0e08', blunt=5, foot=0.3, shade=0.6, rib=0.1, soft=0.012)
    # full ones: rings of petals, the outer ones first; k: how many in each ring, l: how far each ring reaches
    def full(x, y, R, k, l, cols, hi, lo, flat, blunt, wide, tilt=0, cup=(0.6, 1.0), foot=(0.5, 0.7), heart=None, low=0.74):
        for j, (n_, L) in enumerate(zip(k, l)):
            for i in sorted(range(n_), key=lambda i: (i * 5) % n_ if n_ % 5 else (i * 3) % n_):
                a = tilt + j * 137.5 / n_ * 2.6 + i * 360 / n_ + J(-5, 5); f = min(1.0, turn(a) * (low + (1.0 - low) * j / (len(k) - 1)) * J(0.90, 1.02) * 0.94); c = [hx(v) * f for v in cols[min(len(cols) - 1, j * len(cols) // len(k))]]; w = min(R * 0.95, 2 * math.pi * R * L / n_ * wide); o.petal(x, y, a, R * L * J(0.93, 1.05), w * J(0.9, 1.1), c, hx(hi) * min(1, f + 0.08), hx(lo) * f, blunt=J(*blunt), foot=J(*foot), bend=J(-0.18, 0.18), cup=J(*cup), rib=J(0.14, 0.26), shade=0.60, flat=flat, seed=r.randrange(99), notch=J(0.02, 0.10), soft=0.015, rim=J(0.16, 0.32))
        if heart: o.blob(x, y, R * l[-1] * 0.7, heart, 0.65, flat)
    for q in ((0.62, 6.45, 158, 0.95, 0.36), (2.35, 5.45, 12, 0.9, 0.36), (2.10, 7.05, 104, 0.95, 0.36), (4.20, 7.85, 62, 0.85, 0.34), (4.10, 4.95, -28, 0.85, 0.36), (1.95, 3.55, 196, 0.95, 0.38), (3.95, 3.05, -40, 0.8, 0.34), (0.55, 4.55, 214, 0.85, 0.34), (2.55, 5.05, 64, 0.9, 0.36), (4.35, 5.65, 118, 0.95, 0.36), (1.75, 4.30, 262, 0.9, 0.36), (2.05, 6.95, 156, 1.0, 0.38), (1.30, 7.10, 84, 0.8, 0.32), (4.45, 4.15, 40, 0.7, 0.30), (2.45, 2.62, 118, 0.8, 0.32), (1.05, 3.50, 128, 0.7, 0.28), (3.40, 2.55, -12, 0.8, 0.32)): leaf(*q)
    lily(3.20, 6.78, 1.68, 100, (1.0, 0.94))
    full(1.34, 5.58, 1.34, (17, 17, 15, 13, 11, 9, 7, 5), (1.0, 0.88, 0.76, 0.63, 0.50, 0.37, 0.25, 0.15), [('#5e0f1a', '#a51f2c', '#d2525c'), ('#6a1016', '#b8262e', '#dd6a66'), ('#7c1a14', '#c43a2c', '#e6845a')], '#f0a8a2', '#33060f', (1.06, 0.97), (2.0, 2.8), 0.92, 7, foot=(0.62, 0.8), heart='#4a0a12')
    full(3.08, 3.92, 1.40, (8, 8, 7, 7, 6, 5, 4), (1.0, 0.85, 0.70, 0.55, 0.41, 0.28, 0.17), [('#b8681e', '#eca83c', '#fbdc88'), ('#bc6a1e', '#f0b244', '#fce290'), ('#c0601e', '#ea943e', '#f6c474')], '#fbeec2', '#8a4418', (1.04, 0.98), (5.0, 8.0), 1.30, 20, heart='#8a3a14', low=0.90)
    def corn(x, y, R, t0):      # a cornflower: a wreath of blue trumpets with teeth, a violet tuft
        for j, (n_, L) in enumerate(((11, 1.0), (8, 0.74))):
            for i in range(n_):
                a = t0 + i * 360 / n_ + j * 16 + J(-8, 8); f = turn(a) * J(0.88, 1.08)
                for b in (-13, 0, 13): o.petal(x, y, a + b, R * L * (1.0 if b == 0 else 0.90), R * 0.30, [hx(v) * f for v in ('#1f3678', '#3f78c4', '#86b6e8')], '#dcecfb', '#14224e', blunt=2.6, foot=1.1, shade=0.5 if b == -13 else 0.2, seed=r.randrange(99), soft=0.014, rib=0.12, notch=0)
        for _ in range(15): a = J(0, 360); o.petal(x, y, a, R * J(0.20, 0.36), R * 0.07, ('#3a2468', '#6a46a4', '#c9a8e0'), '#f0dcf6', '#20123c', blunt=3, foot=0.3, shade=0.25, soft=0.012, rib=0)
    for q in ((0.62, 3.78, 0.46, 10), (1.42, 3.10, 0.50, 40), (0.78, 2.88, 0.40, 75), (2.02, 2.42, 0.44, 20)): corn(*q)
    full(2.92, 2.12, 0.66, (13, 12, 10, 8, 6, 4), (1.0, 0.82, 0.64, 0.47, 0.31, 0.18), [('#7a1c12', '#c84a26', '#e98a4a'), ('#8a2614', '#d65f2c', '#f0a25a')], '#fbd0a0', '#40100a', (1.02, 0.98), (2.2, 3.2), 0.95, 0, foot=(0.6, 0.8), heart='#5a1a0c')
    def star(x, y, R, t0):      # a small white one with five petals
        for i in range(5): a = t0 + 72 * i + J(-7, 7); f = turn(a); o.petal(x, y, a, R * J(0.94, 1.06), R * 0.62, [hx(v) * f for v in ('#b9b4cc', '#e6e4ea', '#f8f7f2')], '#ffffff', '#77728f', blunt=2.6, foot=0.6, shade=0.55, seed=r.randrange(99), soft=0.014, rim=0.1)
        o.blob(x, y, R * 0.16, '#d9b23c', 0.95); [o.dot(x + co(a) * R * 0.17, y + si(a) * R * 0.17, R * 0.045, '#8a5a1c', 0.9) for a in range(0, 360, 60)]
    for q in ((2.42, 7.32, 0.25, 40), (2.14, 7.62, 0.21, 10), (2.60, 7.72, 0.19, 66), (4.38, 5.22, 0.22, 20), (3.78, 2.42, 0.27, 12), (4.16, 2.78, 0.24, 50), (3.52, 1.52, 0.25, 30), (3.92, 1.86, 0.29, 80), (2.30, 1.52, 0.23, 5), (4.28, 3.28, 0.20, 24), (3.02, 1.28, 0.21, 62)): star(*q)
    # loose petals that drift down, the last of them over the bare wall
    for x, y, a, L, w, c, k in ((1.52, 1.62, 200, 0.44, 0.24, ('#6a1016', '#b8262e', '#dd6a66'), 0), (0.92, 1.22, 244, 0.42, 0.25, ('#7c1a14', '#c43a2c', '#e6845a'), 0), (2.02, 0.88, 160, 0.46, 0.30, ('#a4601c', '#e6a83e', '#f6d982'), 0), (0.42, 1.92, 285, 0.36, 0.20, ('#5e0f1a', '#a51f2c', '#d2525c'), 0), (1.30, 0.52, 218, 0.38, 0.22, ('#6a50a4', '#a892da', '#e2d6f4'), 0), (0.52, 0.55, 172, 0.34, 0.17, ('#8a2614', '#d65f2c', '#f0a25a'), 0), (2.72, 0.42, 196, 0.36, 0.20, ('#5d4a9c', '#9b87d4', '#d9cdf0'), 0), (3.42, 0.36, 140, 0.30, 0.17, ('#b9b4cc', '#e6e4ea', '#f8f7f2'), 0), (0.24, 2.42, 262, 0.22, 0.12, ('#1f3678', '#3f78c4', '#86b6e8'), 0)): o.petal(x, y, a, L, w, c, '#fff4ec', mxd(c[0]), blunt=4.5, foot=0.5, bend=J(-0.5, 0.5), cup=1.0, shade=0.55, seed=r.randrange(99), soft=0.014, rim=0.25)
    # the wall itself: boards of cement a floor high, their joints run through the paint
    j = np.zeros(A.shape[:2], 'f4')
    for y in (1.66, 4.74, 7.82): j = np.maximum(j, np.clip(1.4 - np.abs(Y - y) / 0.007, 0, 1))
    for x in (1.22, 2.44, 3.66): j = np.maximum(j, np.clip(1.4 - np.abs(X - x) / 0.006, 0, 1) * 0.8)
    A *= (1 - 0.42 * j)[..., None]; p.put(255 * (np.clip(A, 0, 255) / 255) ** 1.22)
def mxd(c): return hx(c) * 0.5
