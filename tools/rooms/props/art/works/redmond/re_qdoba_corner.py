# The slanted corner of Qdoba's house: the blocks of its wall (block, dark), and the great print behind the six panes (win): a table from above, a cut burrito on white paper, tortilla chips, napkins, a tall glass, a brown paper bag, a tray with two cups of salsa, a ring with a small red chili. All our own drawing: every thing on the table
# is an outline with a height, light from the upper left, and a shadow.
import math
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd
B, C = 0.4064, 0.2032
PARTS, PX, SEED = {'block': (8 * B, 8 * C), 'dark': (8 * B, 2 * C), 'win': (3.775, 3.26)}, {'block': 100, 'dark': 100, 'win': 208}, 5
def blocks(p, base, half, seed):
    y, x = np.mgrid[0:p.H, 0:p.W] / p.k; y = y + (C / 2 if half else 0); j = np.floor(y / C + 1e-6).astype(int); u = x / B + (j % 2) * 0.5; i = np.floor(u + 1e-6).astype(int); g = np.random.default_rng(seed); t = g.normal(0, 1, (12, 12)); w = g.normal(0, 1, (12, 12)); tone, warm = t[j % 12, i % 12], w[j % 12, i % 12]
    fy, fx = np.minimum(y % C, C - y % C), np.minimum((u % 1) * B, B - (u % 1) * B); joint = np.clip(1.25 - np.minimum(fx, fy) / 0.0065, 0, 1)
    a = np.array(base, float) * (1 + 0.021 * tone + 0.045 * (p.noise(0.05, seed) - 0.5) + 0.07 * (p.noise(0.7, seed + 1) - 0.5))[..., None] + np.stack([0.7 * warm, 0 * warm, -1.1 * warm], -1); p.put(a * (1 - 0.24 * joint[..., None])); p.grain(0.016)
L = np.array([-0.50, -0.52, 0.69]); L = L / np.linalg.norm(L); HV = L + [0, 0, 1]; HV = HV / np.linalg.norm(HV)
class Table:
    def __init__(t, w, h, k, seed=3): t.k, t.w, t.h, t.W, t.H = k, w, h, round(w * k), round(h * k); t.r = np.random.default_rng(seed); t.a = np.zeros((t.H, t.W, 3)); t.N = {}
    def noise(t, s, seed=0, ax=1.0, ay=1.0):      # soft noise from -1 to 1, its grain s meters
        q = (s, seed, ax, ay)
        if q not in t.N: g = np.random.default_rng(seed * 7 + int(s * 1e4)); m = g.random((max(4, int(t.h / (s * ay)) + 3), max(4, int(t.w / (s * ax)) + 3))).astype(np.float32); t.N[q] = np.asarray(Image.fromarray(m).resize((t.W, t.H), Image.BICUBIC)) * 2 - 1
        return t.N[q]
    def box(t, P, m=0.16): x = [p[0] for p in P]; y = [p[1] for p in P]; return max(0, int((min(x) - m) * t.k)), max(0, int(t.H - (max(y) + m) * t.k)), min(t.W, int((max(x) + m) * t.k) + 1), min(t.H, int(t.H - (min(y) - m) * t.k) + 1)
    def mask(t, P, b, hole=None):
        f = 2; im = Image.new('L', ((b[2] - b[0]) * f, (b[3] - b[1]) * f), 0); g = ImageDraw.Draw(im); q = lambda P: [((x * t.k - b[0]) * f, (t.H - y * t.k - b[1]) * f) for x, y in P]; g.polygon(q(P), fill=255)
        if hole: g.polygon(q(hole), fill=0)
        return np.asarray(im.resize((b[2] - b[0], b[3] - b[1]), Image.BOX)).astype(float) / 255
    # one thing: its outline, its color (or f(box) -> an array), how high, how wide its rounded edge, bump: (much, field), gloss, how dark its shadow, how far it falls
    def thing(t, P, c, high=0.03, edge=0.03, bump=None, gloss=0.15, tight=30, shadow=0.55, reach=1.0, amb=0.42, hole=None, much=1.0, soft=0.0):
        b = t.box(P, 0.05 + high * 2.2); 
        if b[2] <= b[0] + 2 or b[3] <= b[1] + 2: return t
        m = t.mask(P, b, hole); s = (slice(b[1], b[3]), slice(b[0], b[2])); d = nd.distance_transform_edt(m > 0.5) / t.k; h = high * np.sqrt(np.clip(1 - (1 - np.clip(d / edge, 0, 1)) ** 2, 0, 1))
        if bump: h = h + bump[0] * bump[1][s] * np.clip(d / 0.01, 0, 1)
        h = nd.gaussian_filter(h, 0.0022 * t.k); gy, gx = np.gradient(h * t.k); n = np.stack([-gx, -gy, np.ones_like(gx)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True); dif = np.clip(n @ L, 0, 1.2) / L[2]; spec = gloss * np.clip(n @ HV, 0, 1) ** tight
        if shadow: q = nd.gaussian_filter(nd.shift(m, (0.62 * high * reach * t.k, 0.58 * high * reach * t.k), order=1), max(0.8, 0.34 * high * reach * t.k)); t.a[s] *= (1 - shadow * np.clip(q, 0, 1) * (1 - m))[..., None]; q2 = nd.gaussian_filter(m, 0.012 * t.k); t.a[s] *= (1 - 0.35 * shadow * q2 * (1 - m))[..., None]
        base = c(b, s) if callable(c) else np.array(c, float); col = base * (amb + (1 - amb) * dif)[..., None] + 255 * spec[..., None]; k = (m * much)[..., None]; 
        if soft: k = nd.gaussian_filter(m * much, soft * t.k)[..., None]
        t.a[s] = t.a[s] * (1 - k) + col * k; return t
def spline(P, n=10, closed=True):
    P = np.array(P, float); N = len(P); at = lambda i: P[i % N] if closed else P[max(0, min(N - 1, i))]; R = []
    for i in range(N if closed else N - 1):
        a, b, c, d = at(i - 1), at(i), at(i + 1), at(i + 2)
        for k in range(n): q = k / n; R.append(tuple(0.5 * (2 * b + (c - a) * q + (2 * a - 5 * b + 4 * c - d) * q * q + (3 * b - a - 3 * c + d) * q ** 3)))
    return R if closed else R + [tuple(P[-1])]
def ell(x, y, a, b, turn=0, n=60): c, s = math.cos(math.radians(turn)), math.sin(math.radians(turn)); return [(x + a * math.cos(u) * c - b * math.sin(u) * s, y + a * math.cos(u) * s + b * math.sin(u) * c) for u in np.linspace(0, 2 * math.pi, n, endpoint=False)]
def blob(r, x, y, a, b, turn=0, n=9, rough=0.18): return spline([(x + (p[0] - x) * (1 + rough * r.uniform(-1, 1)), y + (p[1] - y) * (1 + rough * r.uniform(-1, 1))) for p in ell(x, y, a, b, turn, n)], 6)
def stroke(P, w0, w1=None, n=10):      # a band along a line
    Q = np.array(spline(P, n, False)); w = np.linspace(w0, w0 if w1 is None else w1, len(Q)) / 2; d = np.gradient(Q, axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True) + 1e-9; e = np.stack([-d[:, 1], d[:, 0]], 1); return [tuple(v) for v in Q + e * w[:, None]] + [tuple(v) for v in (Q - e * w[:, None])[::-1]]
def around(x0, y0, x1, y1, r, n=7): return [(cx + r * math.cos(a), cy + r * math.sin(a)) for cx, cy, a0 in ((x1 - r, y1 - r, 0), (x0 + r, y1 - r, 90), (x0 + r, y0 + r, 180), (x1 - r, y0 + r, 270)) for a in np.radians(np.linspace(a0, a0 + 90, n))]
def window(p):
    k = p.k * 2 / 3; t = Table(p.w, p.h, k); r = t.r; yy, xx = np.mgrid[0:t.H, 0:t.W]; X = xx / k; Y = t.h - yy / k
    # ---- the table: dark red brown planks, a pool of warm light in the middle, night in the upper left corner
    a = math.radians(-7); u, v = X * math.cos(a) + Y * math.sin(a), -X * math.sin(a) + Y * math.cos(a); i = np.floor(v / 0.43).astype(int); g = np.random.default_rng(8); tone = g.uniform(0.80, 1.22, 40)[i % 40]; G = g.random((700, 60)).astype(np.float32); grain = nd.map_coordinates(nd.gaussian_filter(G, (1.0, 0.6)), [np.clip((v + 1) / 5 * 699, 0, 699), (u * 5 + i * 7.3) % 59], order=1) - 0.5; fine = nd.map_coordinates(G, [np.clip((v * 3.1 + 2) / 16 * 699, 0, 699), (u * 2.2 + i * 3.1) % 59], order=1) - 0.5
    w = np.array([70, 47, 37.0]) * (tone * (1 + 0.95 * grain + 0.35 * fine + 0.10 * t.noise(0.5, 2)))[..., None]; gap = np.clip(1 - np.abs((v / 0.43) % 1 - 0.5 - 0.5 * np.sign((v / 0.43) % 1 - 0.5)) * 0.43 / 0.007, 0, 1); w *= (1 - 0.72 * gap)[..., None]
    glow = np.exp(-(((X - 2.30) / 0.95) ** 2 + ((Y - 1.18) / 0.62) ** 2)); w = w * (0.86 + 0.62 * glow)[..., None] + np.array([46, 32, 23]) * glow[..., None]; dark = np.clip(1.25 - np.hypot(X / 1.55, (3.4 - Y) / 1.15), 0, 1); w = w * (1 - 0.80 * dark)[..., None] + np.array([27, 21, 20]) * (0.75 * dark)[..., None]; t.a = w
    q = np.random.default_rng(12); crumple = 0
    for s in (0.30, 0.22, 0.17, 0.13, 0.10): f = q.uniform(0, math.pi); crumple = crumple + s * 3.2 * np.abs(((X * math.cos(f) + Y * math.sin(f) + 0.035 * t.noise(0.25, int(s * 100))) / s) % 1 - 0.5)      # paper breaks in straight creases, several ways at once
    cloth = 0.75 * np.abs(np.sin(X * 5.2 + Y * 2.6 + 1.1 * t.noise(0.6, 9))) + 0.35 * t.noise(0.30, 10); tiny = t.noise(0.012, 11)
    paper = lambda c, much=0.05: (lambda b, s: np.array(c, float) * (1 + much * t.noise(0.10, 12)[s] + 0.02 * tiny[s])[..., None])
    # ---- the emblem: a ring, in it a small red chili
    def flat(P, c, much=0.92, hole=None): t.thing(P, c, high=0.0005, edge=0.004, gloss=0, shadow=0, amb=1.0, much=much, hole=hole, soft=0.002)
    flat(ell(0.525, 2.735, 0.255, 0.255), (150, 46, 36), 0.85, ell(0.525, 2.735, 0.228, 0.228)); flat(ell(0.525, 2.735, 0.205, 0.205), (150, 46, 36), 0.45, ell(0.525, 2.735, 0.197, 0.197))
    flat(spline([(0.40, 2.80), (0.44, 2.845), (0.52, 2.83), (0.605, 2.74), (0.645, 2.60), (0.625, 2.595), (0.555, 2.66), (0.47, 2.715), (0.405, 2.74)], 8), (226, 52, 38), 1); flat(stroke([(0.425, 2.835), (0.40, 2.875), (0.41, 2.905)], 0.026, 0.018), (226, 52, 38), 1); flat(stroke([(0.45, 2.80), (0.53, 2.775), (0.595, 2.70)], 0.012, 0.005), (255, 150, 120), 0.7)
    # ---- a cream cloth along the top, a corner of it hanging toward us; a white pitcher with its handle, cut by the edge
    t.thing([(1.60, 3.40), (1.66, 3.06), (2.10, 2.93), (2.62, 2.99), (3.10, 2.90), (3.72, 3.04), (3.85, 3.45)], paper((206, 196, 174)), high=0.05, edge=0.07, bump=(0.022, cloth), gloss=0.03)
    t.thing([(2.62, 3.06), (3.80, 3.30), (3.72, 2.98), (3.16, 2.30), (3.06, 2.30)], paper((222, 216, 204)), high=0.03, edge=0.02, bump=(0.010, cloth), gloss=0.04)
    t.thing(ell(1.33, 3.28, 0.30, 0.30), paper((226, 222, 212), 0.02), high=0.13, edge=0.10, gloss=0.35, hole=ell(1.33, 3.28, 0.225, 0.225)); t.thing(ell(1.33, 3.28, 0.222, 0.222), (86, 60, 46), high=0.004, edge=0.02, gloss=0.5, tight=60, shadow=0); t.thing(stroke([(1.05, 3.16), (0.90, 3.06), (0.87, 2.94), (0.97, 2.88), (1.12, 3.02)], 0.062), paper((226, 222, 212), 0.02), high=0.05, edge=0.030, gloss=0.4)
    # ---- a white napkin at the left edge, folded once
    t.thing([(-0.1, 2.12), (0.20, 1.98), (0.62, 1.66), (0.93, 1.42), (0.86, 1.18), (0.55, 1.10), (0.20, 1.34), (-0.1, 1.42)], paper((222, 226, 232)), high=0.035, edge=0.03, bump=(0.012, cloth), gloss=0.05); t.thing([(0.02, 1.86), (0.55, 1.50), (0.90, 1.38), (0.84, 1.20), (0.48, 1.26), (0.02, 1.56)], paper((232, 234, 238)), high=0.02, edge=0.02, bump=(0.008, cloth), gloss=0.05); t.thing([(-0.1, 2.46), (0.36, 2.27), (0.30, 2.20), (-0.1, 2.22)], paper((214, 220, 226)), high=0.02, edge=0.02)
    # ---- the plate of dark clay, white paper on it, the burrito cut in two
    t.thing(ell(1.42, 1.86, 0.80, 0.60, -6), (78, 54, 43), high=0.06, edge=0.10, gloss=0.35, tight=40, bump=(0.004, t.noise(0.05, 14))); t.thing(ell(1.42, 1.86, 0.66, 0.475, -6), (54, 38, 31), high=0.004, edge=0.05, gloss=0.25, shadow=0.3)
    t.thing([(0.80, 1.92), (1.02, 1.62), (1.30, 1.44), (1.62, 1.42), (1.96, 1.52), (2.24, 1.78), (2.08, 2.04), (1.86, 2.10), (1.78, 2.30), (1.40, 2.22), (1.12, 2.28), (0.98, 2.10)], paper((236, 233, 228), 0.03), high=0.03, edge=0.03, bump=(0.042, crumple), gloss=0.05)
    def half(x, y, turn, long, rad, seed):
        q = np.random.default_rng(seed); c, s = math.cos(math.radians(turn)), math.sin(math.radians(turn)); at = lambda a, b: (x + a * c - b * s, y + a * s + b * c); spots = t.noise(0.045, seed) * 0.6 + t.noise(0.10, seed + 1) * 0.7 + 0.3 * t.noise(0.02, seed + 2)
        def skin(b, sl): m = np.clip((spots[sl] - 0.16) / 0.28, 0, 1)[..., None]; return (np.array([232, 192, 132.0]) * (1 + 0.05 * tiny[sl])[..., None]) * (1 - 0.72 * m) + np.array([136, 74, 34.0]) * 0.72 * m
        body = [at(a, b) for a, b in spline([(-long, 0), (-long * 0.96, rad * 0.70), (-long * 0.78, rad * 0.98), (0, rad * 1.03), (long, rad), (long * 1.05, 0), (long, -rad), (0, -rad * 1.02), (-long * 0.78, -rad * 0.98), (-long * 0.96, -rad * 0.70)], 7)]; t.thing(body, skin, high=rad * 1.05, edge=rad * 1.02, bump=(0.006, t.noise(0.06, seed + 3)), gloss=0.10, tight=14, shadow=0.7, reach=0.8)
        t.thing(stroke([at(-long * 0.8, rad * 0.45), at(0, rad * 0.30), at(long * 0.95, rad * 0.42)], 0.012, 0.006), (150, 96, 52), high=0.002, edge=0.004, shadow=0.2, much=0.6)
        face = [at(long + a, b) for a, b in ell(0, 0, rad * 0.50, rad * 0.985)]; t.thing(face, (238, 206, 152), high=0.012, edge=0.012, shadow=0.15); t.thing([at(long + a, b) for a, b in ell(0, 0, rad * 0.42, rad * 0.87)], (108, 62, 38), high=0.002, edge=0.02, shadow=0.0)
        for i in range(105):
            f = 2 * math.pi * q.random(); e = math.sqrt(q.random()) * 0.92; a, b = rad * 0.38 * e * math.cos(f), rad * 0.80 * e * math.sin(f); kind = q.choice(6, p=[0.36, 0.22, 0.14, 0.09, 0.11, 0.08]); col = [(244, 234, 210), (54, 30, 26), (206, 52, 34), (104, 142, 52), (150, 88, 48), (246, 196, 92)][kind]; z = [0.011, 0.017, 0.016, 0.014, 0.021, 0.015][kind] * rad / 0.17; o = at(long + a, b); t.thing(blob(q, o[0], o[1], z * (1.5 if kind == 0 else 1.1), z * (0.62 if kind == 0 else 0.85), 360 * q.random(), 7), col, high=z * 0.75, edge=z * 0.8, gloss=0.35, tight=24, shadow=0.45)
    half(1.22, 1.93, 158, 0.30, 0.165, 31); half(1.62, 1.72, -24, 0.31, 0.170, 47)
    # ---- a small bowl of black beans behind the plate, a knife with a wooden handle
    t.thing(ell(2.30, 2.10, 0.27, 0.25), (66, 47, 39), high=0.09, edge=0.05, gloss=0.4); t.thing(ell(2.30, 2.10, 0.215, 0.198), (34, 20, 20), high=0.003, edge=0.02, shadow=0.0)
    for i in range(130): f, e = 6.283 * r.random(), math.sqrt(r.random()) * 0.90; x, y = 2.30 + 0.205 * e * math.cos(f), 2.10 + 0.188 * e * math.sin(f); t.thing(ell(x, y, 0.024, 0.0155, 360 * r.random(), 16), (52 + 22 * r.random(), 29, 30), high=0.013, edge=0.014, gloss=0.85, tight=36, shadow=0.5)
    t.thing(stroke([(2.02, 1.30), (2.30, 1.56)], 0.050, 0.042), (152, 92, 52), high=0.022, edge=0.02, gloss=0.25); t.thing(stroke([(2.30, 1.56), (2.50, 1.75), (2.62, 1.89)], 0.040, 0.010), (196, 196, 198), high=0.007, edge=0.010, gloss=0.8, tight=12)
    # ---- the tall glass of horchata, lying shadow and all toward us: its side, its rim, ice and cinnamon
    side = [(2.535, 2.26), (2.592, 1.06)] + [(2.76 + 0.168 * math.cos(math.radians(d)), 1.06 + 0.085 * math.sin(math.radians(d))) for d in range(180, 361, 15)] + [(2.928, 1.06), (2.985, 2.26)]; milk = lambda b, s: (np.array([226, 214, 200.0]) * (0.92 + 0.10 * np.cos((X[s] - 2.76) * 13))[..., None]) * (0.86 + 0.14 * np.clip((Y[s] - 0.9) / 1.0, 0, 1))[..., None]
    t.thing(side, milk, high=0.12, edge=0.14, gloss=0.25, tight=18, shadow=0.55, reach=1.2, much=0.93); flat([(2.645, 1.02), (2.675, 1.02), (2.63, 2.16), (2.59, 2.16)], (255, 255, 255), 0.42); flat([(2.86, 1.05), (2.875, 1.05), (2.92, 2.10), (2.895, 2.10)], (255, 246, 236), 0.30); t.thing(ell(2.76, 2.26, 0.228, 0.115), (240, 236, 230), high=0.02, edge=0.02, gloss=0.6, hole=ell(2.76, 2.26, 0.205, 0.098)); t.thing(ell(2.76, 2.26, 0.205, 0.098), (232, 220, 204), high=0.002, edge=0.03, shadow=0.0)
    for i in range(70): f, e = 6.283 * r.random(), math.sqrt(r.random()) * 0.8; flat(ell(2.76 + 0.2 * e * math.cos(f), 2.26 + 0.095 * e * math.sin(f), 0.005, 0.004, 0, 8), (150, 88, 48), 0.8)
    t.thing(stroke([(2.70, 2.20), (2.86, 2.42), (2.98, 2.60)], 0.034), (206, 60, 46), high=0.02, edge=0.017, gloss=0.4)
    # ---- a dark red menu behind, and the brown paper bag with a printed chili, its top cut in small teeth
    t.thing([(3.02, 1.60), (3.06, 2.20), (3.68, 2.06), (3.85, 1.98), (3.85, 1.50)], (70, 33, 30), high=0.012, edge=0.01, gloss=0.10); flat([(3.07, 2.172), (3.67, 2.036), (3.67, 2.022), (3.07, 2.158)], (226, 178, 160), 0.8); [flat([(3.14, y), (3.14 + w1, y - 0.235 * w1), (3.14 + w1, y - 0.235 * w1 - 0.012), (3.14, y - 0.012)], (206, 150, 130), 0.5) for y, w1 in ((2.02, 0.34), (1.95, 0.42), (1.88, 0.25))]
    teeth = []; 
    for i in range(23): f = i / 22; teeth.append((3.36 + 0.60 * f, 1.905 - 0.10 * f + (0.018 if i % 2 else 0)))
    kraft = lambda b, s: np.array([226, 136, 74.0]) * (1 + 0.07 * t.noise(0.012, 21, 6, 0.6)[s] + 0.08 * t.noise(0.3, 22)[s])[..., None]; t.thing([(3.15, 0.86)] + teeth + [(3.96, 0.92)], kraft, high=0.10, edge=0.06, bump=(0.020, np.abs(t.noise(0.20, 23)) + 0.4 * np.abs(t.noise(0.08, 24))), gloss=0.05, reach=0.9)
    t.thing([(3.02, 0.70), (3.155, 0.87), (3.38, 1.90), (3.30, 1.86), (3.08, 1.10)], lambda b, s: kraft(b, s) * 0.62, high=0.03, edge=0.02, shadow=0.2)
    flat(spline([(3.44, 1.46), (3.48, 1.51), (3.56, 1.49), (3.645, 1.39), (3.69, 1.24), (3.665, 1.235), (3.60, 1.31), (3.51, 1.37), (3.45, 1.40)], 8), (150, 40, 30), 0.85); flat(stroke([(3.465, 1.50), (3.44, 1.545), (3.45, 1.575)], 0.024, 0.016), (110, 60, 34), 0.85)
    # ---- the chips, a heap of them with salt, some of blue corn
    for i in range(62):
        f, e = 6.283 * r.random(), r.random() ** 0.62; x, y = 0.76 + 0.72 * e * math.cos(f), 0.93 + 0.27 * e * math.sin(f); q = 0.080 + 0.040 * r.random(); a0 = 360 * r.random(); P = [(x + q * (1 + 0.15 * r.uniform(-1, 1)) * math.cos(math.radians(a0 + d)), y + q * (0.86 + 0.15 * r.uniform(-1, 1)) * math.sin(math.radians(a0 + d))) for d in (0, 24, 120, 140, 240, 262)]; blue = r.random() < 0.20; base = np.array([(76, 40, 44) if blue else (222 - 34 * r.random(), 156 - 36 * r.random(), 78 - 22 * r.random())][0], float); n1, n2 = t.noise(0.02, 30 + i % 5), t.noise(0.05, 40 + i % 5)
        t.thing(spline(P, 5), lambda b, s, base=base, n1=n1, n2=n2: base * (1 + 0.16 * n1[s] + 0.12 * n2[s])[..., None], high=0.020, edge=0.012, bump=(0.016, t.noise(0.075, 50 + i % 6)), gloss=0.16, tight=16, shadow=0.62, reach=1.5)
    for i in range(420): f, e = 6.283 * r.random(), r.random() ** 0.6; flat(ell(0.76 + 0.76 * e * math.cos(f), 0.93 + 0.30 * e * math.sin(f), 0.0045 * (0.6 + r.random()), 0.0038, 0, 7), (255, 246, 232), 0.85)
    # ---- a little bowl of sour cream near the middle
    t.thing(ell(1.72, 0.98, 0.165, 0.155), (232, 228, 222), high=0.07, edge=0.035, gloss=0.5); t.thing(ell(1.72, 0.98, 0.128, 0.120), (246, 243, 236), high=0.010, edge=0.05, bump=(0.020, t.noise(0.10, 61)), gloss=0.35, shadow=0.1)
    # ---- a deep bowl of red salsa at the lower left, a slice of lime on its rim
    t.thing(ell(0.98, 0.02, 0.66, 0.50), (80, 54, 43), high=0.15, edge=0.10, gloss=0.55, tight=50); red = lambda b, s: np.array([134, 38, 25.0]) * (1 + 0.22 * t.noise(0.05, 70)[s] + 0.16 * t.noise(0.02, 71)[s])[..., None]; t.thing(ell(0.98, 0.02, 0.555, 0.405), red, high=0.012, edge=0.05, bump=(0.016, t.noise(0.045, 72)), gloss=0.55, tight=30, shadow=0.0)
    for i in range(110): f, e = 6.283 * r.random(), math.sqrt(r.random()) * 0.92; x, y = 0.98 + 0.54 * e * math.cos(f), 0.02 + 0.39 * e * math.sin(f); kind = r.choice(4, p=[0.52, 0.20, 0.20, 0.08]); t.thing(blob(r, x, y, 0.030, 0.021, 360 * r.random(), 7, 0.3), [(196, 48, 30), (240, 226, 206), (92, 128, 48), (240, 176, 70)][kind], high=0.012, edge=0.013, gloss=0.7, tight=34, shadow=0.4)
    t.thing(ell(1.42, 0.30, 0.125, 0.125), (106, 142, 46), high=0.03, edge=0.02, gloss=0.3); t.thing(ell(1.42, 0.30, 0.108, 0.108), (226, 232, 190), high=0.004, edge=0.01, shadow=0.0)
    for i in range(9): a0, a1 = i * 40 + 5, i * 40 + 35; t.thing([(1.42 + 0.014 * math.cos(math.radians((a0 + a1) / 2)), 0.30 + 0.014 * math.sin(math.radians((a0 + a1) / 2)))] + [(1.42 + 0.096 * math.cos(math.radians(d)), 0.30 + 0.096 * math.sin(math.radians(d))) for d in np.linspace(a0, a1, 5)], (188, 210, 112), high=0.006, edge=0.010, gloss=0.6, shadow=0.1)
    t.thing([(-0.1, 0.62), (0.10, 0.50), (0.34, 0.62), (0.16, 0.30), (0.05, 0.02), (-0.1, -0.1)], paper((226, 222, 214)), high=0.02, edge=0.02, bump=(0.010, cloth))
    # ---- the tray of beaten metal at the lower right, on it two white cups, red and green, rice with cilantro and a wedge of lime
    out, inn = around(2.13, -0.35, 3.60, 0.905, 0.17), around(2.185, -0.35, 3.545, 0.85, 0.125); t.thing(out, (214, 176, 156), high=0.035, edge=0.026, gloss=0.75, tight=14, hole=inn); t.thing(inn, lambda b, s: np.array([84, 56, 44.0]) * (1 + 0.10 * t.noise(0.3, 80)[s] + 0.10 * t.noise(0.01, 81, 8, 1)[s])[..., None], high=0.002, edge=0.05, gloss=0.12, shadow=0.0)
    for i in range(520): f, e = 6.283 * r.random(), math.sqrt(r.random()); x, y = 2.94 + 0.40 * e * math.cos(f), 0.50 + 0.26 * e * math.sin(f); t.thing(ell(x, y, 0.021, 0.0068, 360 * r.random(), 12), (255, 196 + 34 * r.random(), 112 + 40 * r.random()), high=0.006, edge=0.007, gloss=0.35, shadow=0.42, amb=0.72)
    for i in range(34): f, e = 6.283 * r.random(), math.sqrt(r.random()); t.thing(blob(r, 2.94 + 0.38 * e * math.cos(f), 0.50 + 0.24 * e * math.sin(f), 0.022, 0.014, 360 * r.random(), 6, 0.4), (84, 122, 46), high=0.006, edge=0.006, gloss=0.2, shadow=0.45)
    for x, y, c0, c1 in ((2.60, 0.20, (176, 38, 24), (222, 72, 44)), (3.24, 0.30, (124, 148, 62), (170, 188, 96))):
        t.thing(ell(x, y, 0.262, 0.232, 12), (238, 235, 230), high=0.13, edge=0.045, gloss=0.55, tight=26); t.thing(ell(x, y, 0.212, 0.186, 12), lambda b, s, c0=c0: np.array(c0, float) * (1 + 0.18 * t.noise(0.04, 90)[s] + 0.14 * t.noise(0.016, 91)[s])[..., None], high=0.010, edge=0.04, bump=(0.022, t.noise(0.05, 92)), gloss=0.5, tight=28, shadow=0.0)
        for i in range(46): f, e = 6.283 * r.random(), math.sqrt(r.random()) * 0.86; t.thing(blob(r, x + 0.20 * e * math.cos(f), y + 0.175 * e * math.sin(f), 0.020, 0.014, 360 * r.random(), 7, 0.3), c1 if r.random() < 0.62 else [(240, 232, 214), (70, 110, 40), (206, 46, 34)][int(r.random() * 3)], high=0.011, edge=0.010, gloss=0.7, tight=30, shadow=0.45)
    # ---- a few leaves of cilantro that fell beside it
    for x, y, q in ((2.10, 2.52, 30), (0.98, 1.30, 200), (2.16, 1.08, 80), (1.90, 0.62, 140), (2.42, 1.22, 310), (3.20, 1.46, 10)):
        for d, z in ((0, 1.0), (62, 0.85), (-62, 0.85)): c, s = math.cos(math.radians(q + d)), math.sin(math.radians(q + d)); t.thing(blob(r, x + 0.038 * c * z, y + 0.038 * s * z, 0.034 * z, 0.021 * z, q + d, 8, 0.30), (92, 134, 52), high=0.008, edge=0.012, gloss=0.25, shadow=0.55, reach=1.6)
    # ---- as a print behind glass: a little contrast, a breath of light from above
    a = np.clip(t.a, 0, 255) / 255; g = a.mean(2, keepdims=True); a = g + (a - g) * (0.80 + 0.20 * np.clip((a[..., :1] - 0.55) / 0.3, 0, 1)); a = a * (1 + 0.10 * (a - 0.4)); a = a * (0.97 + 0.05 * np.clip((Y - 1.6) / 1.6, 0, 1))[..., None]; p.im = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).resize((p.W, p.H), Image.LANCZOS); p.grain(0.010)
def paint(p, part):
    if part == 'win': window(p)
    else: blocks(p, (205, 200, 187) if part == 'block' else (163, 156, 144), part == 'block', 3 if part == 'block' else 8)
