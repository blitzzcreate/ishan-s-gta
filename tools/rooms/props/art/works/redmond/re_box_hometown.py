# The smallest cabinet, unrolled: left side, door, right side, back. A home town painted thick and cheerful, every thing in a heavy dark outline with a pale glow round it, under a violet night full of yellow dots. On the left side, by day, the old train on its wooden trestle; on the door an arched bridge with somebody on a bicycle, a red salmon in the river below, old shop fronts at both sides;
# on the right side the brick schoolhouse on its hill and a balloon that drifts round the corner; on the back, toward the street, a heron before the full moon. What is to be seen, where it stands and how the brush goes: our own.
import math
import numpy as np
from PIL import Image, ImageDraw
SIZE, PX, SEED = (2.24, 1.35), 180, 23
F, R_, B = 0.50, 1.12, 1.62
rgb = lambda c: tuple(int(c[i:i + 2], 16) for i in (1, 3, 5)) if isinstance(c, str) else tuple(int(v) for v in c)
def mx(a, b, t): return tuple(x + (y - x) * t for x, y in zip(rgb(a), rgb(b)))
INK, GLOW = '#15111c', '#b9c6dc'
def bend_(P, n=8):      # a smooth line through the points
    N = len(P); at = lambda i: P[max(0, min(N - 1, i))]; R = []
    for i in range(N - 1):
        a, b, c, d = at(i - 1), at(i), at(i + 1), at(i + 2)
        for k in range(n): t = k / n; R.append(tuple(0.5 * (2 * b[j] + (c[j] - a[j]) * t + (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j]) * t * t + (3 * b[j] - a[j] - 3 * c[j] + d[j]) * t ** 3) for j in (0, 1)))
    return R + [tuple(P[-1])]
def paint(p):
    r = p.r; J = lambda *q: r.uniform(*q); cs = lambda a: math.cos(math.radians(a)); sn = lambda a: math.sin(math.radians(a))
    def strokes(P, c, turn, n=None, wide=0.05, vary=0.13):      # a surface covered with strokes of a flat brush, some lighter, some darker
        xs, ys = [q[0] for q in P], [q[1] for q in P]; mxx, my = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2; R = math.hypot(max(xs) - min(xs), max(ys) - min(ys)) / 2; n = n or max(4, int(2 * R / wide * 1.3))
        for i in range(n): o = (i + 0.5) / n * 2 - 1; o = o * R + J(-0.2, 0.2) * wide; x, y = mxx - sn(turn) * o, my + cs(turn) * o; l = R * J(0.8, 1.05); p.brush([(x - cs(turn) * l, y - sn(turn) * l), (x + J(-0.01, 0.01), y + J(-0.012, 0.012)), (x + cs(turn) * l, y + sn(turn) * l)], wide * J(0.9, 1.4), mx(c, r.choice(['#ffffff', '#0a0a18', '#0a0a18', c]), J(0.0, 0.18)), dry=0.25, vary=vary, much=0.85)
    def ink(P, w=0.010, closed=1):      # a line as of charcoal: not quite even, with crumbs beside it
        Q = list(P) + ([P[0]] if closed else []); d = ImageDraw.Draw(p.im)
        for a, b in zip(Q, Q[1:]):
            l = math.hypot(b[0] - a[0], b[1] - a[1]); n = max(1, int(l / 0.012))
            for i in range(n): t0, t1 = i / n, (i + 1.15) / n; e = lambda: J(-0.0012, 0.0012); d.line([p.to(a[0] + (b[0] - a[0]) * t0 + e(), a[1] + (b[1] - a[1]) * t0 + e()), p.to(a[0] + (b[0] - a[0]) * t1 + e(), a[1] + (b[1] - a[1]) * t1 + e())], fill=rgb(INK), width=max(1, int(w * J(0.7, 1.25) * p.size())), joint='curve')
            for i in range(int(l / 0.02)): t = r.random(); x, y = p.to(a[0] + (b[0] - a[0]) * t + J(-0.008, 0.008), a[1] + (b[1] - a[1]) * t + J(-0.008, 0.008)); q = J(0.0006, 0.0016) * p.size(); d.ellipse((x - q, y - q, x + q, y + q), fill=rgb(INK))
    def thing(P, c, turn=90, glow=0.020, w=0.010, wide=0.05):
        if glow: p.line(list(P) + [P[0], P[1]], glow + w, GLOW, much=0.75)
        with p.inside(P): p.shape(P, c); strokes(P, c, turn, wide=wide)
        ink(P, w)
    def ring(x, y, a, b=None, n=22, turn=0): b = b or a; return [(x + a * cs(i * 360 / n) * cs(turn) - b * sn(i * 360 / n) * sn(turn), y + a * cs(i * 360 / n) * sn(turn) + b * sn(i * 360 / n) * cs(turn)) for i in range(n)]
    # ---- the sky: night all round, day on the left side
    p.fill('#1f1a49'); strokes([(F - 0.02, 0.3), (2.3, 0.3), (2.3, 1.4), (F - 0.02, 1.4)], '#251e58', 12, 24, 0.09, 0.12); box = lambda a, b, c, e: [(a, b), (c, b), (c, e), (a, e)]
    def stars(x0, x1, y0, y1, n):
        for _ in range(n): x, y = p.to(J(x0, x1), J(y0, y1)); q = J(0.0024, 0.0046) * p.size(); ImageDraw.Draw(p.im).ellipse((x - q, y - q * J(0.8, 1.3), x + q, y + q), fill=rgb(r.choice(['#d9c640', '#e6d76a', '#c9b431', '#e9e6cf'])))
    stars(F, 2.24, 0.55, 1.34, 120); day = box(-0.05, -0.05, F, 1.4)
    with p.inside(day): p.fill('#ab98cf'); strokes(day, '#b3a1d6', 6, 22, 0.08, 0.12)
    TQ, DT, RD, YE, LI, GR, VI, MI, WN = '#36b6c0', '#1b7f90', '#c2242f', '#dcc936', '#8fb53a', '#4f7f2e', '#6f4fa3', '#cfd8bf', '#8a2a3a'
    def river(P, c=TQ, n=26, turn=2):      # water: broad strokes, darker and lighter ones, a thick edge
        with p.inside(P):
            p.fill(c); xs, ys = [q[0] for q in P], [q[1] for q in P]
            for i in range(n): x, y, l = J(min(xs), max(xs)), J(min(ys), max(ys)), J(0.06, 0.20); p.brush([(x, y), (x + l / 2, y + J(-0.012, 0.012) + turn * 0.002), (x + l, y + turn * 0.004)], J(0.014, 0.032), r.choice([DT, DT, '#2fa3b4', '#7fd3d6', '#d6ecea', '#1d5f8a']), dry=0.35, vary=0.10, much=0.9)
        ink(P, 0.010)
    def line(P, w, c, o=0.009): p.line(P, w + 2 * o, INK); p.line(P, w, c)
    # ---- the left side, by day: the train on the trestle
    for x, y, a in ((0.335, 1.075, 0.036), (0.270, 1.135, 0.050), (0.170, 1.185, 0.066), (0.045, 1.215, 0.074)): thing(ring(x, y, a, a * 0.82, 14), '#ece3cd', 20, 0, 0.009, 0.04)
    thing([(-0.03, 0.235), (0.10, 0.285), (0.25, 0.265), (0.38, 0.215), (F + 0.002, 0.255), (F + 0.002, 0.09), (-0.03, 0.09)], LI, 14, 0, 0.010, 0.05); river(box(-0.03, -0.03, F + 0.002, 0.125), n=14)
    for x in (0.055, 0.185, 0.315, 0.445): line([(x, 0.655), (x + (x - 0.25) * 0.10, 0.075)], 0.020, '#8a5a3a')
    for a, b in ((0.055, 0.185), (0.185, 0.315), (0.315, 0.445)): line([(a, 0.60), (b, 0.40)], 0.010, '#b98a52', 0.006); line([(b, 0.60), (a, 0.40)], 0.010, '#b98a52', 0.006); line([(a, 0.38), (b, 0.18)], 0.010, '#b98a52', 0.006); line([(b, 0.38), (a, 0.18)], 0.010, '#b98a52', 0.006)
    line([(0.04, 0.39), (0.46, 0.39)], 0.012, '#8a5a3a', 0.007); thing(box(-0.03, 0.645, F + 0.002, 0.685), WN, 0, 0, 0.010, 0.03)
    thing([(0.115, 0.775), (0.330, 0.775), (0.345, 0.790), (0.348, 0.885), (0.330, 0.905), (0.115, 0.905)], TQ, 0, 0.014, 0.011, 0.03); thing([(0.290, 0.903), (0.333, 0.903), (0.345, 1.010), (0.278, 1.010)], VI, 90, 0, 0.010, 0.02); thing(ring(0.205, 0.915, 0.026, 0.022, 12), YE, 0, 0, 0.009, 0.02)
    thing(box(0.012, 0.760, 0.125, 0.975), RD, 90, 0.014, 0.011, 0.03); thing([(-0.008, 0.970), (0.145, 0.970), (0.125, 1.005), (0.012, 1.005)], VI, 0, 0, 0.010, 0.02); thing(box(0.040, 0.865, 0.098, 0.940), YE, 90, 0, 0.008, 0.02); thing([(0.345, 0.775), (0.375, 0.775), (0.440, 0.695), (0.345, 0.695)], YE, 90, 0, 0.010, 0.02); thing(ring(0.358, 0.850, 0.020, 0.022, 10), '#f3e9b0', 0, 0, 0.008, 0.02)
    for x, a in ((0.055, 0.034), (0.140, 0.046), (0.240, 0.046), (0.325, 0.032)): thing(ring(x, 0.690 + a, a, a, 16), MI, 0, 0, 0.010, 0.02); p.disk(x, 0.690 + a, 0.009, INK)
    line([(0.140, 0.752), (0.240, 0.752)], 0.008, RD, 0.005)
    # ---- the door: shop fronts, the bridge, the bicycle, the salmon
    def front(P, c, roof=None):
        thing(P, c, 90, 0.016, 0.011, 0.035)
        if roof: thing(*roof, 0, 0, 0.010, 0.02)
    def win(x, y, w, h, c=YE, arch=0): thing(([(x, y), (x + w, y), (x + w, y + h * 0.7), (x + w * 0.8, y + h * 0.95), (x + w * 0.5, y + h), (x + w * 0.2, y + h * 0.95), (x, y + h * 0.7)] if arch else box(x, y, x + w, y + h)), c, 90, 0, 0.0075, 0.02)
    thing([(F + 0.002, 0.560), (F + 0.160, 0.585), (F + 0.330, 0.560), (F + 0.480, 0.580), (F + 0.618, 0.555), (F + 0.618, 0.340), (F + 0.002, 0.340)], '#3a6a4a', 4, 0, 0.010, 0.04)      # the far bank
    front([(F + 0.075, 0.50), (F + 0.205, 0.50), (F + 0.222, 0.930), (F + 0.090, 0.945)], '#b5502f', ([(F + 0.074, 0.935), (F + 0.236, 0.918), (F + 0.238, 0.952), (F + 0.078, 0.970)], YE)); [win(F + x, y, 0.036, 0.075, c, 1) for x, y, c in ((0.108, 0.815, YE), (0.163, 0.808, '#39306f'), (0.106, 0.680, '#39306f'), (0.160, 0.676, YE))]
    front([(F + 0.003, 0.48), (F + 0.092, 0.48), (F + 0.104, 1.060), (F + 0.062, 1.060), (F + 0.060, 1.100), (F + 0.003, 1.104)], VI); [win(F + 0.022, y, 0.048, 0.085, c) for y, c in ((0.930, YE), (0.775, TQ), (0.620, YE))]
    front([(F + 0.445, 0.50), (F + 0.560, 0.50), (F + 0.548, 0.850), (F + 0.488, 0.955), (F + 0.428, 0.846)], YE); [win(F + x, y, 0.032, 0.066, c) for x, y, c in ((0.450, 0.735, RD), (0.505, 0.738, '#39306f'), (0.472, 0.840, RD))]
    front([(F + 0.535, 0.48), (F + 0.617, 0.48), (F + 0.617, 1.150), (F + 0.522, 1.128)], MI, ([(F + 0.508, 1.118), (F + 0.617, 1.142), (F + 0.617, 1.180), (F + 0.512, 1.156)], RD)); [win(F + 0.549, y, 0.044, 0.080, c, 1) for y, c in ((1.010, '#39306f'), (0.870, YE), (0.730, '#39306f'))]
    thing([(F + 0.345, 1.245), (F + 0.290, 1.228), (F + 0.262, 1.180), (F + 0.272, 1.128), (F + 0.318, 1.098), (F + 0.368, 1.108), (F + 0.330, 1.125), (F + 0.312, 1.165), (F + 0.318, 1.210)], '#ece3a0', 60, 0.018, 0.010, 0.02)
    arch = lambda t, up=0.0: (F + 0.62 * t, 0.415 + up + 0.205 * (1 - (2 * t - 1) ** 2) ** 0.8); T = [i / 16 for i in range(17)]
    river([(F + 0.002, -0.03), (F + 0.62, -0.03), (F + 0.62, 0.350), (F + 0.47, 0.375), (F + 0.30, 0.360), (F + 0.14, 0.380), (F + 0.002, 0.355)], n=34)
    thing([(F + 0.002, 0.345), (F + 0.075, 0.335), (F + 0.120, 0.370), (F + 0.105, 0.455), (F + 0.002, 0.475)], GR, 20, 0, 0.010, 0.03); thing([(F + 0.618, 0.330), (F + 0.540, 0.330), (F + 0.500, 0.372), (F + 0.520, 0.455), (F + 0.618, 0.475)], GR, -20, 0, 0.010, 0.03)
    thing([arch(t) for t in T] + [arch(t, -0.062) for t in T[::-1]], RD, 0, 0.018, 0.012, 0.03); line([arch(t, 0.100) for t in T], 0.012, YE, 0.007)
    for t in T[1:-1]: line([arch(t, 0.004), arch(t, 0.092)], 0.007, YE, 0.005)
    bx, by = F + 0.325, 0.706      # somebody on a bicycle, on top of the bridge
    for x in (-0.082, 0.084): p.line(ring(bx + x, by, 0.058, 0.058, 24) + [(bx + x + 0.058, by)], 0.022, GLOW, much=0.6)
    for x in (-0.082, 0.084): p.line(ring(bx + x, by, 0.055, 0.055, 24) + [(bx + x + 0.055, by)], 0.0125, INK); p.line(ring(bx + x, by, 0.047, 0.047, 24) + [(bx + x + 0.047, by)], 0.0050, MI); [p.line([(bx + x, by), (bx + x + 0.047 * cs(a), by + 0.047 * sn(a))], 0.0028, MI) for a in range(15, 375, 45)]; p.disk(bx + x, by, 0.007, YE)
    line([(bx - 0.082, by), (bx - 0.012, by - 0.004), (bx + 0.060, by + 0.082), (bx - 0.030, by + 0.080), (bx - 0.082, by)], 0.009, YE, 0.005); line([(bx - 0.012, by - 0.004), (bx - 0.036, by + 0.104)], 0.009, YE, 0.005); line([(bx + 0.084, by), (bx + 0.056, by + 0.112), (bx + 0.080, by + 0.122)], 0.009, YE, 0.005); line([(bx - 0.058, by + 0.108), (bx - 0.016, by + 0.106)], 0.010, WN, 0.005)
    line([(bx - 0.034, by + 0.122), (bx + 0.026, by + 0.070), (bx - 0.004, by - 0.022), (bx + 0.020, by - 0.026)], 0.022, '#3d7fb8', 0.007); line([(bx - 0.034, by + 0.125), (bx - 0.010, by + 0.185), (bx + 0.022, by + 0.212)], 0.048, TQ, 0.008); line([(bx + 0.016, by + 0.200), (bx + 0.050, by + 0.150), (bx + 0.080, by + 0.130)], 0.017, TQ, 0.007); p.disk(bx + 0.083, by + 0.128, 0.010, '#d9a27c')
    thing(ring(bx + 0.050, by + 0.245, 0.026, 0.029, 14), '#d9a27c', 0, 0, 0.008, 0.02); thing([(bx + 0.016, by + 0.252), (bx + 0.020, by + 0.282), (bx + 0.050, by + 0.296), (bx + 0.082, by + 0.276), (bx + 0.088, by + 0.256), (bx + 0.050, by + 0.262)], RD, 0, 0, 0.008, 0.02); line([(bx + 0.004, by + 0.222), (bx - 0.040, by + 0.232), (bx - 0.088, by + 0.214)], 0.012, YE, 0.006)
    with p.turned(F + 0.300, 0.190, 13):      # the salmon, red with a green head, as they come up the river in the fall
        thing([(-0.215, 0.062), (-0.150, 0.018), (-0.070, 0.070), (0.030, 0.082), (0.120, 0.060), (0.182, 0.020), (0.196, -0.004), (0.176, -0.026), (0.110, -0.052), (0.020, -0.062), (-0.080, -0.044), (-0.150, -0.012), (-0.210, -0.066), (-0.186, 0.000)], RD, 0, 0.020, 0.012, 0.025)
        thing([(0.098, 0.066), (0.150, 0.046), (0.184, 0.018), (0.197, -0.004), (0.170, -0.008), (0.180, -0.026), (0.112, -0.052), (0.088, 0.000)], '#6f8f3a', 0, 0, 0.010, 0.02); p.disk(0.146, 0.018, 0.012, '#f0e6b0'); p.disk(0.148, 0.018, 0.006, INK); thing([(-0.030, 0.078), (0.004, 0.120), (0.040, 0.081)], WN, 60, 0, 0.009, 0.02); thing([(0.040, -0.054), (0.004, -0.096), (0.074, -0.056)], WN, 60, 0, 0.009, 0.02)
        for i in range(4): x = -0.105 + i * 0.045; p.line([(x, 0.030 + 0.006 * i), (x + 0.012, 0.006), (x, -0.020)], 0.0055, '#f0a08a')
    for x, y, l in ((0.05, 0.300, 0.10), (0.42, 0.290, 0.12), (0.05, 0.060, 0.13), (0.40, 0.050, 0.15), (0.24, 0.330, 0.09)): p.line([(F + x, y), (F + x + l * 0.33, y + 0.012), (F + x + l * 0.66, y - 0.004), (F + x + l, y + 0.010)], 0.0075, '#e3f0ea', soft=1)
    # ---- the right side: the schoolhouse on its hill, the balloon
    thing([(R_ + 0.002, 0.420), (R_ + 0.120, 0.470), (R_ + 0.300, 0.485), (B - 0.002, 0.405), (B - 0.002, 0.130), (R_ + 0.002, 0.130)], LI, 12, 0.014, 0.012, 0.05); thing([(R_ + 0.002, 0.300), (R_ + 0.110, 0.270), (R_ + 0.250, 0.205), (R_ + 0.330, 0.130), (R_ + 0.002, 0.130)], GR, -24, 0, 0.010, 0.04); river([(R_ + 0.002, -0.03), (B - 0.002, -0.03), (B - 0.002, 0.165), (R_ + 0.36, 0.150), (R_ + 0.18, 0.172), (R_ + 0.002, 0.160)], n=16)
    thing([(R_ + 0.215, 0.470), (R_ + 0.262, 0.470), (R_ + 0.330, 0.300), (R_ + 0.420, 0.160), (R_ + 0.320, 0.155), (R_ + 0.250, 0.300)], '#e6d9a8', 70, 0, 0.009, 0.03)
    thing(box(R_ + 0.060, 0.465, R_ + 0.420, 0.705), '#b23a2c', 0, 0.018, 0.012, 0.028); thing([(R_ + 0.038, 0.700), (R_ + 0.442, 0.700), (R_ + 0.385, 0.790), (R_ + 0.095, 0.790)], '#3f5f9a', 0, 0.014, 0.011, 0.03); thing(box(R_ + 0.200, 0.785, R_ + 0.280, 0.880), MI, 90, 0.012, 0.010, 0.02); thing([(R_ + 0.182, 0.876), (R_ + 0.298, 0.876), (R_ + 0.240, 0.965)], RD, 60, 0.012, 0.010, 0.02); thing([(R_ + 0.222, 0.815), (R_ + 0.258, 0.815), (R_ + 0.250, 0.850), (R_ + 0.230, 0.850)], YE, 0, 0, 0.007, 0.02)
    [win(R_ + x, y, 0.040, 0.066, c) for x, y, c in ((0.082, 0.610, MI), (0.140, 0.610, YE), (0.302, 0.610, YE), (0.360, 0.610, MI), (0.082, 0.500, YE), (0.140, 0.500, MI), (0.302, 0.500, MI), (0.360, 0.500, YE))]; win(R_ + 0.212, 0.470, 0.056, 0.110, TQ, 1); win(R_ + 0.217, 0.612, 0.046, 0.062, MI, 1)
    ox, oy, a = R_ + 0.400, 1.150, 0.135
    P = ring(ox, oy, a, a, 28)[:15] + [(ox - a * 0.80, oy - a * 0.62), (ox - a * 0.30, oy - a * 1.18), (ox + a * 0.30, oy - a * 1.18), (ox + a * 0.80, oy - a * 0.62)]; p.line(P + P[:2], 0.034, GLOW, much=0.7)
    for k0, k1, c in ((-1.0, -0.60, RD), (-0.60, -0.20, YE), (-0.20, 0.20, TQ), (0.20, 0.60, VI), (0.60, 1.0, RD)):      # its stripes, each as wide as the balloon is at that height
        G = [(math.sqrt(max(0, 1 - (q / a) ** 2)) if q > -a * 0.45 else max(0.30, 0.893 - (-a * 0.45 - q) / (a * 0.73) * 0.60), q) for q in (0.134, 0.115, 0.08, 0.03, -0.02, -0.06, -0.10, -0.13, -0.159)]; Q = [(ox + a * k0 * w, oy + q) for w, q in G] + [(ox + a * k1 * w, oy + q) for w, q in G[::-1]]
        with p.inside(Q): p.shape(Q, c); strokes(Q, c, 90, 5, 0.035)
        p.line(Q[:9], 0.0070, INK, soft=1)
    ink(P, 0.012); [p.line([(ox + m * 0.034, oy - 0.162), (ox + m * 0.022, oy - 0.212)], 0.006, INK) for m in (-1, 1)]; thing(box(ox - 0.028, oy - 0.252, ox + 0.028, oy - 0.210), '#b98a52', 0, 0.008, 0.009, 0.02)
    # ---- the back, toward the street: a heron in the shallows, the full moon behind it
    p.line(ring(B + 0.395, 0.985, 0.205, 0.205, 36) + [(B + 0.600, 0.985)], 0.050, '#5a4a8a', much=0.55); thing(ring(B + 0.395, 0.985, 0.200, 0.200, 40), '#e6d56a', 24, 0.012, 0.012, 0.05); [p.brush([(B + 0.395 + x, 0.985 + y), (B + 0.395 + x + 0.05, 0.985 + y + 0.012), (B + 0.395 + x + 0.10, 0.985 + y)], 0.022, c, dry=0.4, vary=0.08, much=0.7) for x, y, c in ((-0.02, 0.08, '#c9b84a'), (0.05, 0.02, '#f0e6a0'), (-0.01, -0.10, '#c9b84a'), (0.06, -0.06, '#f0e6a0'), (-0.08, 0.13, '#f0e6a0'))]
    thing([(B + 0.002, 0.560), (B + 0.110, 0.640), (B + 0.240, 0.590), (B + 0.400, 0.680), (B + 0.520, 0.610), (2.245, 0.650), (2.245, 0.380), (B + 0.002, 0.380)], VI, 16, 0, 0.012, 0.05); thing([(B + 0.002, 0.440), (B + 0.170, 0.500), (B + 0.350, 0.455), (B + 0.500, 0.500), (2.245, 0.465), (2.245, 0.320), (B + 0.002, 0.320)], GR, -10, 0, 0.011, 0.04)
    river([(B + 0.002, -0.03), (2.245, -0.03), (2.245, 0.385), (B + 0.46, 0.360), (B + 0.30, 0.395), (B + 0.14, 0.365), (B + 0.002, 0.385)], n=36)
    for x, y, l in ((0.02, 0.310, 0.12), (0.36, 0.315, 0.15), (0.28, 0.215, 0.14), (0.01, 0.070, 0.11), (0.36, 0.060, 0.16)): p.line([(B + x, y), (B + x + l * 0.33, y + 0.012), (B + x + l * 0.66, y - 0.004), (B + x + l, y + 0.010)], 0.0080, '#e3f0ea', soft=1)
    for x0, x1, k in ((0.205, 0.180, 0.300), (0.262, 0.285, 0.310)): line([(B + x0, 0.530), (B + (x0 + x1) / 2 + 0.008, k), (B + x1, 0.110)], 0.011, YE, 0.007); [line([(B + x1, 0.112), (B + x1 + q, 0.092)], 0.007, YE, 0.005) for q in (-0.040, 0.012, 0.046)]
    thing([(B + 0.075, 0.440), (B + 0.040, 0.505), (B + 0.090, 0.600), (B + 0.185, 0.700), (B + 0.290, 0.720), (B + 0.352, 0.670), (B + 0.345, 0.580), (B + 0.270, 0.510), (B + 0.170, 0.480)], '#7fa3bf', 40, 0.020, 0.012, 0.035); thing([(B + 0.048, 0.430), (B + 0.075, 0.520), (B + 0.170, 0.640), (B + 0.265, 0.660), (B + 0.280, 0.590), (B + 0.200, 0.520), (B + 0.120, 0.470)], '#39306f', 40, 0, 0.010, 0.03); [p.line([(B + 0.085 + 0.028 * i, 0.485 + 0.012 * i), (B + 0.150 + 0.022 * i, 0.565 + 0.012 * i), (B + 0.205 + 0.018 * i, 0.610 + 0.010 * i)], 0.0065, '#8f86c4', soft=1) for i in range(3)]
    N = [(B + 0.310, 0.665), (B + 0.385, 0.735), (B + 0.375, 0.830), (B + 0.300, 0.890), (B + 0.285, 0.975), (B + 0.335, 1.035)]; p.line(bend_(N), 0.088, GLOW, much=0.7); line(bend_(N), 0.050, MI, 0.010); p.line(bend_([(x + 0.008, y - 0.006) for x, y in N[1:5]]), 0.009, '#39306f')
    thing([(B + 0.300, 1.030), (B + 0.322, 1.068), (B + 0.372, 1.072), (B + 0.408, 1.046), (B + 0.392, 1.014), (B + 0.335, 1.006)], MI, 0, 0.012, 0.010, 0.02); thing([(B + 0.402, 1.052), (B + 0.560, 1.012), (B + 0.394, 1.012)], '#e08a2c', 0, 0.012, 0.010, 0.02); thing([(B + 0.385, 1.066), (B + 0.330, 1.084), (B + 0.262, 1.072), (B + 0.200, 1.030), (B + 0.290, 1.044), (B + 0.350, 1.050)], '#221c4c', 0, 0.008, 0.008, 0.02); p.disk(B + 0.376, 1.042, 0.009, YE); p.disk(B + 0.378, 1.042, 0.005, INK)
    for x, h, k in ((0.470, 0.52, 0.02), (0.520, 0.66, -0.01), (0.565, 0.47, 0.02), (0.035, 0.40, -0.02)): line([(B + x, 0.080), (B + x + k * 0.5, h * 0.6), (B + x + k, h)], 0.009, LI, 0.005); line([(B + x + k, h - 0.070), (B + x + k, h + 0.010)], 0.022, WN, 0.006)
