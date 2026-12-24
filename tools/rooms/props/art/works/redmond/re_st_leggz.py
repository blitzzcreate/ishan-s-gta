# A break dancer three times side by side on every panel, in the course of one move, in soft light from the upper left on dark warm ground, almost like a photograph. Nobody is portrayed: the figure is built here from bones, muscles and cloth of our own (long limbs, light T-shirt, woolen cap, face turned away or in its own shadow),
# bent into fifteen poses of our own and looked at through a long lens: every dot asks how far it is to the nearest skin or cloth.
import math
import numpy as np
from PIL import Image, ImageFilter
PARTS, PX, SEED = {'p%d' % i: (3.66, 1.83) for i in range(5)}, 150, 4
nor = lambda v: np.asarray(v, 'f4') / (np.linalg.norm(v) or 1)
def D(a, f=0): a, f = math.radians(a), math.radians(f); return np.array([math.cos(a) * math.cos(f), math.sin(a) * math.cos(f), math.sin(f)], 'f4')      # a direction: a in the plane of the picture (0 right, 90 up), f toward us
def dt(q, v): return q[:, 0] * v[0] + q[:, 1] * v[1] + q[:, 2] * v[2]
# ---- how far a point is from a limb that grows thinner, a lump, a slab
def cone(p, a, b, ra, rb): ab = b - a; t = np.clip(dt(p - a, ab) / (float(ab[0] * ab[0] + ab[1] * ab[1] + ab[2] * ab[2]) + 1e-9), 0, 1); q = p - a - t[:, None] * ab; return np.sqrt((q * q).sum(1)) - (ra + (rb - ra) * t), t
def lump(p, c, X, Y, Z, r): q = p - c; q = np.stack([dt(q, X) / r[0], dt(q, Y) / r[1], dt(q, Z) / r[2]], 1); k = np.sqrt((q * q).sum(1)) + 1e-6; g = np.sqrt(((q / np.array(r, 'f4')) ** 2).sum(1)) + 1e-6; return k * (k - 1) / g
def slab(p, c, X, Y, Z, h, e): q = p - c; q = np.abs(np.stack([dt(q, X), dt(q, Y), dt(q, Z)], 1)) - np.array(h, 'f4') + e; return np.sqrt((np.maximum(q, 0) ** 2).sum(1)) + np.minimum(q.max(1), 0) - e
def melt(a, b, k): h = np.clip(0.5 + 0.5 * (b - a) / k, 0, 1); return b + (a - b) * h - k * h * (1 - h)
def wave(p, s): return np.sin(p[:, 0] * 11.3 * s + 2.1 * np.sin(p[:, 1] * 7.7 * s + p[:, 2] * 5.1 * s)) * np.sin(p[:, 1] * 9.1 * s + 1.7 * np.sin(p[:, 2] * 8.3 * s + p[:, 0] * 4.3 * s))
SKIN, SHIRT, PANTS, SHOE, SOLE, WOOL = range(6); COL = np.array([(0.430, 0.205, 0.108), (0.225, 0.158, 0.103), (0.092, 0.092, 0.096), (0.026, 0.026, 0.030), (0.60, 0.58, 0.54), (0.115, 0.026, 0.022)], 'f4'); GLOSS = np.array([0.36, 0.015, 0.02, 0.13, 0.08, 0.01], 'f4')
class Body:      # a pose: P the hips, T the back, SA from the right shoulder to the left one, HA the same for the hips, U and N the head (its crown, its nose), RA LA RL LL: arms and legs, bone after bone
    def __init__(o, x, T, SA, HA, U, N, RA, LA, RL, LL, k=0.93, floor=0.15, z=0.0, lift=0.0):
        T, sa, ha = D(*T), D(*SA), D(*HA); o.T = T; o.sa = nor(sa - T * (sa @ T)); o.ha = nor(ha - T * (ha @ T) * 0.8); P = np.zeros(3, 'f4'); o.P = P; o.C = P + T * 0.45; o.W = P + T * 0.20
        o.S = [o.C - o.sa * 0.175, o.C + o.sa * 0.175]; o.H = [P - o.ha * 0.085 - T * 0.03, P + o.ha * 0.085 - T * 0.03]; o.U, n = D(*U), D(*N); o.N = nor(n - o.U * (n @ o.U)); o.neck = o.C + T * 0.06; o.head = o.neck + (o.U * 0.7 + T * 0.3) * 0.145
        o.A = []; o.L = []
        for s, a in zip(o.S, (RA, LA)): u, f, h = (D(*q) for q in a); e = s + u * 0.285; w = e + f * 0.255; o.A.append((s, e, w, h))
        for s, a in zip(o.H, (RL, LL)): u, f, h = (D(*q) for q in a); e = s + u * 0.43; w = e + f * 0.42; o.L.append((s, e, w, h))
        pts = [w + h * 0.12 for *_, w, h in o.A] + [w - f_ * 0 + h * 0.10 for *_, w, h in o.L for f_ in (0,)] + [o.head]; low = min([w[1] - 0.035 + min(0, h[1]) * 0.14 for *_, w, h in o.A] + [w[1] - 0.075 + min(0, h[1]) * 0.15 for *_, w, h in o.L] + [o.head[1] - 0.12, P[1] - 0.13] + [q[1][1] - 0.07 for q in o.L] + [q[1][1] - 0.05 for q in o.A]); o.k = k; o.off = np.array([x, floor - low * k + lift, z], 'f4')
    def dist(o, p):      # p in the measure of the body -> distance, what it is made of
        T, C, P, sa, ha = o.T, o.C, o.P, o.sa, o.ha; F = np.cross(sa, T); G = np.cross(ha, T); n = len(p); w1 = wave(p, 1.0); w2 = wave(p, 2.3)
        # cloth of the shirt: chest, belly, two sleeves, folds that hang from the shoulders and gather at the waist
        s = melt(lump(p, C - T * 0.075, sa, T, F, (0.186, 0.168, 0.124)), lump(p, o.W, nor(sa + ha), T, nor(F + G), (0.140, 0.185, 0.105)), 0.06); s = melt(s, lump(p, P + T * 0.055, ha, T, G, (0.150, 0.085, 0.112)), 0.05)
        for (a, e, w, h) in o.A: d, t = cone(p, a - (e - a) * 0.05, a + (e - a) * 0.63, 0.069, 0.075); s = melt(s, d + 0.0035 * np.sin(t * 13 + 3 * w1 + 26 * dt(p - a, F)), 0.05)
        u = dt(p - C, T); s = s + 0.0050 * w1 + 0.0028 * w2 + 0.0042 * np.sin(24 * u + 17 * dt(p - C, sa) + 2.2 * w1) * np.clip(-u / 0.25, 0.15, 1)
        # trousers: hips, thighs, shins, wrinkled at the knee and over the shoe
        q = lump(p, P - T * 0.02, ha, T, G, (0.152, 0.115, 0.118))
        for (a, e, w, h) in o.L:
            d, t = cone(p, a, e, 0.098, 0.068); sl = 21 * dt(p - a, G); d = d + 0.0052 * np.sin(t * 17 + 2.6 * w1 + sl) * (0.22 + np.exp(-((t - 1) / 0.20) ** 2) + 0.9 * np.exp(-(t / 0.22) ** 2)) * (0.75 + 0.5 * w2); q = melt(q, d, 0.05); e2 = e + (w - e) * 0.86; d, t = cone(p, e, e2, 0.064, 0.055); d = d + 0.0050 * np.sin(t * 19 + 2.6 * w1 - sl) * (0.25 + np.exp(-(t / 0.18) ** 2) + 1.1 * np.exp(-((t - 1) / 0.20) ** 2)) * (0.75 + 0.5 * w2); q = melt(q, d, 0.035)
            c, _ = cone(p, e + (w - e) * 0.80, e2, 0.060, 0.060); q = np.minimum(q, c)
        q = q + 0.0045 * w2
        # skin: arms with their muscles, hands, neck, face, ankles
        k = np.full(n, 9.0, 'f4'); c, _ = cone(p, C + T * 0.02, o.head - o.U * 0.05, 0.056, 0.050); k = np.minimum(k, c); h = lump(p, o.head, np.cross(o.U, o.N), o.U, o.N, (0.074, 0.104, 0.090)); j = lump(p, o.head - o.U * 0.058 + o.N * 0.030, np.cross(o.U, o.N), o.U, o.N, (0.054, 0.048, 0.060)); k = melt(k, melt(h, j, 0.03), 0.03); c, _ = cone(p, o.head + o.U * 0.012 + o.N * 0.082, o.head - o.U * 0.022 + o.N * 0.103, 0.008, 0.015); k = melt(k, c, 0.015)
        X = np.cross(o.U, o.N)
        for m in (-1, 1): k = np.minimum(k, lump(p, o.head + X * m * 0.075 - o.N * 0.008 - o.U * 0.008, X, o.U, o.N, (0.012, 0.030, 0.018))); k = -melt(-k, lump(p, o.head + X * m * 0.032 + o.N * 0.094 + o.U * 0.014, X, o.U, o.N, (0.018, 0.010, 0.014)), 0.012)
        for (a, e, w, h) in o.A:
            c, _ = cone(p, a + (e - a) * 0.40, e, 0.049, 0.042); b = lump(p, a + (e - a) * 0.60 + F * 0.006, nor(np.cross(e - a, F) + 1e-4), nor(e - a), F, (0.040, 0.088, 0.044)); c = np.maximum(melt(c, b, 0.03), 0.285 * 0.60 - dt(p - a, nor(e - a))); f, t = cone(p, e, w, 0.043, 0.026); f = f - 0.010 * np.exp(-((t - 0.22) / 0.2) ** 2); c = melt(c, f, 0.02); v = nor(w - e); y = nor(np.cross(h, v) + np.array([1e-3, 2e-3, 3e-3], 'f4')); g = np.cross(h, y); c = melt(c, lump(p, w + h * 0.050, y, h, g, (0.040, 0.056, 0.017)), 0.02)
            for i in range(4): u = nor(h + y * (i - 1.5) * 0.11 - g * 0.10); r, _ = cone(p, w + h * 0.085 + y * (i - 1.5) * 0.020, w + h * 0.085 + y * (i - 1.5) * 0.020 + u * (0.078 - 0.008 * abs(i - 1.3)), 0.0112, 0.0088); c = melt(c, r, 0.006)
            r, _ = cone(p, w + h * 0.030 + y * 0.036, w + h * 0.072 + y * 0.072, 0.0135, 0.010); c = melt(c, r, 0.012); k = melt(k, c, 0.02)
        for (a, e, w, h) in o.L: c, _ = cone(p, e + (w - e) * 0.8, w + (w - e) * 0.05, 0.040, 0.036); k = np.minimum(k, c)
        # shoes: canvas, a white rubber sole; a woolen cap
        c = np.full(n, 9.0, 'f4'); b = c.copy()
        for (a, e, w, h) in o.L: v = nor(w - e); dn = nor(v - h * (v @ h)); y = np.cross(h, dn); m = w + dn * 0.030; t, _ = cone(p, m - h * 0.045 - dn * 0.004, m + h * 0.145 + dn * 0.006, 0.047, 0.037); t = np.minimum(t, cone(p, w - v * 0.03, m, 0.050, 0.048)[0]); c = np.minimum(c, t); b = np.minimum(b, slab(p, m + h * 0.052 + dn * 0.040, h, dn, y, (0.142, 0.0125, 0.047), 0.012)); b = np.minimum(b, slab(p, m + h * 0.172 + dn * 0.028, h, dn, y, (0.022, 0.018, 0.036), 0.016))
        g = lump(p, o.head + o.U * 0.030 - o.N * 0.014, X, o.U, o.N, (0.084, 0.092, 0.096)); cut = -dt(p - o.head, nor(o.U + o.N * 0.32)) + 0.012; g = np.maximum(g, cut) + 0.0016 * np.sin(np.arctan2(dt(p - o.head, X), dt(p - o.head, o.N)) * 34); rim = np.maximum(lump(p, o.head + o.U * 0.030 - o.N * 0.014, X, o.U, o.N, (0.089, 0.097, 0.101)), np.maximum(cut, -cut - 0.034)); g = np.minimum(g, rim)
        A = np.stack([k, s, q, c, b, g], 1); i = A.argmin(1); return A[np.arange(n), i], i
def render(p, B):      # looks at one body: color and how much of each dot it covers, in a window of the sheet
    k = p.px * 2; W, H = p.W // p.SS * 2, p.H // p.SS * 2; pts = np.array([q for a in B.A for q in a[:3]] + [q for a in B.L for q in a[:3]] + [B.head, B.P, B.C]); lo, hi = pts.min(0) - 0.26, pts.max(0) + 0.26; x0, x1, y0, y1 = (int((lo[0] * B.k + B.off[0]) * k), int((hi[0] * B.k + B.off[0]) * k), int(H - (hi[1] * B.k + B.off[1]) * k), int(H - (lo[1] * B.k + B.off[1]) * k)); x0, y0, x1, y1 = max(0, x0), max(0, y0), min(W, x1), min(H, y1)
    Y, X = np.mgrid[y0:y1, x0:x1].astype('f4'); o = np.stack([((X + 0.5) / k - B.off[0]) / B.k, ((H - Y - 0.5) / k - B.off[1]) / B.k, np.full_like(X, hi[2])], -1).reshape(-1, 3); n = len(o); t = np.zeros(n, 'f4'); hit = np.zeros(n, bool); live = np.arange(n); far = hi[2] - lo[2]; Z = np.array([0, 0, -1], 'f4')
    for _ in range(44):
        d, _ = B.dist(o[live] + t[live, None] * Z); t[live] += d * 0.86; q = d < 0.0016; hit[live[q]] = True; live = live[~q & (t[live] < far)]
        if not len(live): break
    I = np.nonzero(hit)[0]; q = o[I] + t[I, None] * Z; _, m = B.dist(q); e = 0.0024; g = np.stack([B.dist(q + np.eye(3, dtype='f4')[i] * e)[0] - B.dist(q - np.eye(3, dtype='f4')[i] * e)[0] for i in range(3)], 1); N = g / (np.linalg.norm(g, axis=1, keepdims=True) + 1e-9); L = nor((-0.58, 0.62, 0.53)); R = nor((0.86, 0.30, -0.42)); V = -Z
    sh = np.ones(len(I), 'f4'); s = np.full(len(I), 0.018, 'f4')      # does something stand before the light, and how softly
    for _ in range(15): d, _ = B.dist(q + N * 0.008 + L * s[:, None]); sh = np.minimum(sh, np.clip(0.5 + 6.5 * d / s, 0, 1)); s += np.clip(d, 0.012, 0.09)
    ao = np.ones(len(I), 'f4')
    for h, w in ((0.015, 0.9), (0.045, 0.8), (0.10, 0.55)): ao -= w * np.clip(h - B.dist(q + N * h)[0], 0, h) / h * 0.42
    ao = np.clip(ao, 0.12, 1); floor = (0.15 - B.off[1]) / B.k; low = np.clip((q[:, 1] - floor) / 0.30, 0.0, 1); nl = dt(N, L); key = np.clip((nl + 0.05) / 1.05, 0, 1) ** 1.5 * (0.06 + 0.94 * sh); rim = np.clip(dt(N, R), 0, 1) ** 2.2 * 0.22; amb = (0.040 + 0.028 * N[:, 1] + 0.022 * N[:, 2]) * ao
    half = nor(L + V); sp = np.clip(dt(N, half), 0, 1); c = COL[m] * (1 + (0.10 * wave(q, 2.6) + 0.06 * wave(q, 6.1))[:, None]); w = np.array([1.0, 0.955, 0.88], 'f4'); C = c * (key[:, None] * 2.55 * w * (0.45 + 0.55 * ao[:, None]) + rim[:, None] * np.array([0.80, 0.86, 0.95], 'f4') * ao[:, None] + amb[:, None] * np.array([0.95, 0.93, 1.0], 'f4')); sk = (m == SKIN)[:, None]; C = C + sk * np.array([0.032, 0.008, 0.002], 'f4') * np.clip(1 - np.abs(nl - 0.05) / 0.5, 0, 1)[:, None] * (0.4 + 0.6 * sh[:, None]); C = C + (GLOSS[m] * (0.75 * sp ** 30 + 0.26 * sp ** 8) * (0.15 + 0.85 * sh))[:, None] * w; C *= (0.62 + 0.38 * low)[:, None]
    out = np.zeros((n, 4), 'f4'); out[I, :3] = np.clip(C, 0, 1.6); out[I, 3] = 1; out = out.reshape(y1 - y0, x1 - x0, 4); f = p.SS / 2; a0, a1, b0, b1 = round(y0 * f), round(y1 * f), round(x0 * f), round(x1 * f); return np.stack([np.asarray(Image.fromarray(out[..., i]).resize((b1 - b0, a1 - a0), Image.Resampling.BILINEAR)) for i in range(4)], -1), (a0, a1, b0, b1)
# fifteen poses of our own. The back, shoulders, hips, head, nose, then arms (upper, lower, hand) and legs (thigh, shin, foot); right ones first
POSES = [
    [   # on his feet: a cross step, a turn on the ball of the foot, a sweep back with both arms wide
        dict(x=0.62, T=(82, 0), SA=(-6, 20), HA=(4, 30), U=(96, 10), N=(200, 20), RA=[(-60, 35), (28, 40), (30, 30)], LA=[(-118, 40), (150, 45), (150, 20)], RL=[(-62, 28), (-104, -10), (-10, 50)], LL=[(-100, -6), (-92, -22), (190, 25)]),
        dict(x=1.72, T=(100, 12), SA=(10, -30), HA=(0, -10), U=(112, 20), N=(182, -30), RA=[(196, 5), (150, 15), (140, 10)], LA=[(-20, -10), (48, 10), (60, 10)], RL=[(-126, 20), (-80, -15), (200, 25)], LL=[(-38, 25), (-112, -5), (-30, 35)]),
        dict(x=2.78, T=(62, 5), SA=(-28, 10), HA=(-10, 10), U=(72, 5), N=(-20, 20), RA=[(172, -15), (196, -5), (200, 0)], LA=[(14, 20), (74, 10), (84, 5)], RL=[(-134, 5), (-152, -5), (-128, 10)], LL=[(-34, 35), (-96, -10), (-8, 25)]) ],
    [   # low circles round one hand: a leg threads through, the hips turn to the ground and out again
        dict(x=0.80, T=(128, 10), SA=(30, 25), HA=(20, 40), U=(122, 10), N=(205, 25), RA=[(-112, 5), (-96, -5), (-150, 10)], LA=[(38, 30), (110, 20), (110, 10)], RL=[(32, 40), (-64, 15), (0, 30)], LL=[(-14, 10), (-6, 15), (62, 25)], k=1.0),
        dict(x=1.82, T=(170, 10), SA=(84, 28), HA=(74, 30), U=(164, 10), N=(-112, 30), RA=[(-100, 0), (-86, 5), (-170, 20)], LA=[(118, 25), (82, 15), (70, 10)], RL=[(-28, -20), (-40, 5), (-70, 10)], LL=[(24, 40), (-78, 20), (-10, 25)], k=1.0),
        dict(x=2.78, T=(58, 0), SA=(150, 30), HA=(160, 30), U=(66, 0), N=(-6, -30), RA=[(-52, -10), (-78, -10), (-20, 10)], LA=[(168, 30), (110, 30), (100, 10)], RL=[(-160, 25), (-52, 15), (-160, 20)], LL=[(196, 30), (184, 5), (100, 20)], k=0.98) ],
    [   # both hands under the hips, the legs swing round in a wide fork
        dict(x=0.80, T=(140, 25), SA=(56, 40), HA=(60, 35), U=(128, 15), N=(214, 20), RA=[(-98, 0), (-84, 0), (-120, 15)], LA=[(-70, 20), (-92, 10), (-40, 15)], RL=[(-8, 25), (-14, 10), (6, 10)], LL=[(62, 25), (58, 10), (80, 10)], k=0.96),
        dict(x=1.80, T=(196, 0), SA=(100, 25), HA=(94, 20), U=(188, 10), N=(-86, 20), RA=[(-88, 10), (-94, 0), (-160, 10)], LA=[(-66, 20), (-88, 10), (-20, 15)], RL=[(-4, 45), (-2, 30), (10, 40)], LL=[(24, -40), (30, -35), (46, -20)], k=0.96),
        dict(x=2.78, T=(222, 0), SA=(140, 20), HA=(130, 20), U=(214, 0), N=(-60, 20), RA=[(-92, 10), (-78, 5), (-140, 10)], LA=[(-46, 10), (-90, 10), (-30, 15)], RL=[(22, 25), (27, 10), (40, 10)], LL=[(112, 15), (120, 5), (138, 10)], k=0.80) ],
    [   # up on the hands: straight, forked, on one arm with the knees drawn in
        dict(x=0.66, T=(-84, 0), SA=(184, 20), HA=(176, 10), U=(-78, 15), N=(-170, 10), RA=[(-78, 5), (-92, 0), (-60, 20)], LA=[(-104, 5), (-90, 0), (-130, 20)], RL=[(82, 10), (56, -10), (74, 0)], LL=[(112, 5), (70, -20), (96, 0)], k=0.75),
        dict(x=1.76, T=(-98, 0), SA=(178, 0), HA=(178, 0), U=(-96, 10), N=(-10, 10), RA=[(-70, 5), (-88, 0), (-40, 20)], LA=[(-112, 5), (-92, 0), (-140, 20)], RL=[(28, 20), (22, 10), (36, 5)], LL=[(150, 10), (158, 5), (146, 5)], k=0.86),
        dict(x=2.88, T=(-62, 0), SA=(-168, 30), HA=(-160, 20), U=(-52, 10), N=(-150, 20), RA=[(24, 10), (66, 10), (70, 5)], LA=[(-92, 5), (-88, 0), (-150, 20)], RL=[(150, 25), (34, 10), (60, 10)], LL=[(76, 20), (176, 10), (196, 10)], k=0.85) ],
    [   # the end: a freeze on elbow and hand, down over the shoulder, and he sits, arms round his knee, and looks away
        dict(x=0.74, T=(-150, 10), SA=(106, 20), HA=(98, 20), U=(-128, 10), N=(150, 15), RA=[(-52, 25), (-120, 10), (-170, 15)], LA=[(-122, 10), (-60, 15), (-10, 15)], RL=[(56, 25), (150, 5), (170, 10)], LL=[(20, 20), (92, 0), (70, 10)], k=0.94),
        dict(x=1.72, T=(204, 0), SA=(122, 50), HA=(96, 50), U=(188, 10), N=(96, 30), RA=[(-160, 20), (-28, 20), (-10, 10)], LA=[(84, 25), (30, 20), (20, 10)], RL=[(48, 35), (-26, 10), (30, 20)], LL=[(84, 15), (22, 10), (56, 10)], k=0.98),
        dict(x=2.62, T=(104, -10), SA=(12, -36), HA=(6, 30), U=(92, -10), N=(8, -40), RA=[(-26, 45), (-2, 25), (-20, 10)], LA=[(-58, 10), (6, 30), (160, 20)], RL=[(28, 40), (-70, 5), (0, 25)], LL=[(-12, 20), (-22, 10), (34, 20)], k=0.98) ] ]
def paint(p, part):
    r = np.random.default_rng(3 + int(part[1:])); H, W = p.H, p.W; y, x = np.mgrid[0:H, 0:W].astype('f4'); X, Y = x / p.k, 1.83 - y / p.k; n = p.noise(0.7, 5 + int(part[1:])) * 0.6 + p.noise(0.22, 9) * 0.4 - 0.5
    # the studio: a cloth painted in dark clouds, a floor that catches a little light
    b = 0.0085 + 0.0060 * np.exp(-(((X - 1.7) / 1.5) ** 2 + ((Y - 0.95) / 0.75) ** 2)) + 0.0045 * n; f = np.clip((0.44 - Y) / 0.44, 0, 1); b = b + 0.0075 * f * np.exp(-((X - 1.8) / 1.6) ** 2) * (1 + n); A = b[..., None] * np.array([1.14, 0.95, 0.85], 'f4'); L = [Body(**q) for q in POSES[int(part[1:])]]
    for B in L:      # their shadow on the floor: dark where they touch it, soft to the right
        for q, w in [(a[2] + a[3] * 0.08, 0.075) for a in B.A] + [(a[2] + a[3] * 0.06, 0.10) for a in B.L] + [(B.P, 0.20), (B.head, 0.10)]:
            P = q * B.k + B.off; h = max(0.0, P[1] - 0.15); s = w + h * 0.55; A *= (1 - 0.80 * math.exp(-h / 0.16) * np.exp(-(((X - P[0] - h * 0.5 - 0.02) / (s * 1.7)) ** 2 + ((Y - 0.135) / (s * 0.42)) ** 2)))[..., None]
    for B in L: C, (y0, y1, x0, x1) = render(p, B); a = C[..., 3:]; A[y0:y1, x0:x1] = A[y0:y1, x0:x1] * (1 - a) + C[..., :3]
    p.put(255 * (np.clip(A, 0, 1.4) / (1 + 0.28 * np.clip(A, 0, 1.4))) ** (1 / 2.2))
