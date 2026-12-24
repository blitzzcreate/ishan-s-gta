# twin_art.py [name ...]      pictures of our own that hang or stand in true copies where the real place has some (rooms/x_*.py): in the same spot and the same spirit, never a copy. Into $ROOMLIB/props/twins/<name>/pic_color.png (fronts.py: picture)
import math, random, sys, os
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
LIB = Path(os.environ['ROOMLIB'])
def save(im, name): d = LIB / 'props' / 'twins' / name; d.mkdir(parents=True, exist_ok=True); im.convert('RGB').save(d / 'pic_color.png'); print(name, im.size)


def spline(P, n=14):      # a smooth line through points
    P = [P[0]] + list(P) + [P[-1]]; out = []
    for i in range(1, len(P) - 2):
        for k in range(n): t = k / n; out.append(tuple(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3) for a, b, c, d in zip(P[i - 1], P[i], P[i + 1], P[i + 2])))
    return out + [tuple(P[-2])]


class Chalk:      # colored chalk on black: everything is drawn on a layer of its own that the grain of the board shows through
    def __init__(C, w, h, seed=1, s=2): C.w, C.h, C.s = w * s, h * s, s; C.im = Image.new('RGB', (C.w, C.h), (23, 23, 25)); C.r = random.Random(seed); g = np.random.default_rng(seed); a = g.standard_normal((C.h, C.w)); a = np.asarray(Image.fromarray(((a - a.min()) / (a.max() - a.min()) * 255).astype('u1')).filter(ImageFilter.GaussianBlur(0.55 * s))).astype(float); C.grain = np.clip((a - a.mean()) / a.std() * 0.20 + 0.84, 0.2, 1)
    def put(C, f, col, much=1.0):
        m = Image.new('L', (C.w, C.h), 0); f(ImageDraw.Draw(m)); a = np.asarray(m).astype(float)[..., None] / 255 * (C.grain * much)[..., None]; C.im = Image.fromarray(np.clip(np.asarray(C.im) * (1 - a) + np.array(col) * a, 0, 255).astype('u1'))
    def line(C, P, col, w=5, much=0.95): C.put(lambda g: (g.line([(x * C.s, y * C.s) for x, y in P], fill=255, width=int(w * C.s), joint='curve')), col, much)
    def fill(C, P, col, much=0.75): C.put(lambda g: g.polygon([(x * C.s, y * C.s) for x, y in P], fill=255), col, much)
    def done(C, name): save(C.im.resize((C.w // C.s, C.h // C.s), Image.LANCZOS), name)


def leaf(C, x, y, L, a, col, rim, wide=0.46):      # from its stalk at x, y, so long, pointing to a (degrees, 0: right, 90: up); a deep wavy edge, ribs
    c, s = math.cos(math.radians(a)), -math.sin(math.radians(a)); at = lambda u, v: (x + c * u * L + s * v * L, y + s * u * L - c * v * L); n = 28; side = lambda q: [at(i / n, q * wide * math.sin(math.pi * (i / n) ** 0.75) * (1 + 0.20 * math.sin(i * 1.75 + (q > 0)))) for i in range(n + 1)]
    A, B = side(0.5), side(-0.5); C.fill(A + B[::-1], col, 0.86); C.line(A, rim, 3.0); C.line(B, rim, 3.0); C.line([at(0, 0), at(0.97, 0)], rim, 2.6)
    for i in range(4, n - 2, 4): u = i / n; k = wide * 0.42 * math.sin(math.pi * u ** 0.75); [C.line([at(u, 0), at(min(1, u + 0.12), q * k)], rim, 1.8, 0.75) for q in (-1, 1)]

def bean(C, x, y, R, a, col=(170, 116, 84)):
    c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); P = [(x + c * R * math.cos(t) - s * R * 0.68 * math.sin(t), y + s * R * math.cos(t) + c * R * 0.68 * math.sin(t)) for t in [2 * math.pi * i / 30 for i in range(30)]]; C.fill(P, col, 0.88); C.line(P + P[:1], (112, 70, 48), 3); C.line([(x + c * R * u - s * R * 0.16 * math.sin(u * 3.0), y + s * R * u + c * R * 0.16 * math.sin(u * 3.0)) for u in [i / 10 - 0.95 for i in range(20)]], (70, 40, 28), 5)


def ladro_front(w=1024, h=300):      # along the bar: a branch of a coffee tree with leaves and berries, beans, a small pot, a cup
    C = Chalk(w, h, 3); G, R = (62, 128, 104), (150, 208, 178); stem = spline([(18, 286), (90, 226), (170, 186), (260, 150), (350, 110), (430, 60)]); C.line(stem, (142, 96, 70), 7)
    for x, y, L, a in ((92, 224, 118, 132), (128, 206, 122, 74), (150, 198, 120, -22), (200, 176, 132, 116), (222, 168, 122, -46), (270, 146, 128, 82), (290, 140, 116, -8), (338, 116, 112, 124), (356, 106, 112, -36), (404, 80, 96, 70), (428, 64, 92, 12)): leaf(C, x, y, L, a, G, R)
    for x, y in ((168, 190), (180, 200), (176, 182), (246, 160), (258, 166), (250, 172), (338, 118), (348, 124), (342, 132)): C.put(lambda g, x=x, y=y: g.ellipse([(x - 8) * 2, (y - 8) * 2, (x + 8) * 2, (y + 8) * 2], fill=255), C.r.choice([(188, 66, 58), (204, 92, 70), (222, 190, 170)]), 0.9)
    for x, y, R_, a in ((520, 70, 30, 20), (566, 118, 32, -30), (508, 146, 30, 70), (572, 196, 33, 10), (520, 232, 30, -50), (604, 54, 26, 80)): bean(C, x, y, R_, a)
    W = (190, 192, 196); C.line(spline([(690, 250), (676, 150), (700, 142), (694, 92), (742, 92), (738, 142), (764, 150), (752, 250), (690, 250)], 1), W, 4); C.line([(690, 146), (752, 146)], W, 4); C.line(spline([(742, 100), (782, 108), (784, 160), (762, 176)]), W, 7); C.line([(694, 92), (718, 66), (742, 92)], W, 4); C.line([(718, 66), (718, 54)], W, 8); [C.line([(700 + i * 12, 246), (697 + i * 13, 156)], (120, 122, 128), 2, 0.6) for i in range(1, 5)]
    ring = lambda rx, ry, cy=150: [(900 + rx * math.cos(t), cy + ry * math.sin(t)) for t in [2 * math.pi * i / 48 for i in range(49)]]      # a cup seen from above, with a fern in its milk
    C.fill(ring(112, 104), (206, 188, 96), 0.72); C.line(ring(112, 104), (236, 222, 150), 4); C.line(ring(88, 81), (236, 222, 150), 2, 0.6); C.fill(ring(68, 63), (240, 232, 214), 0.92); C.fill(ring(58, 53), (146, 88, 54), 0.96); C.line(spline([(962, 128), (992, 116), (1000, 140), (968, 158)]), (240, 232, 214), 9)
    for k in range(5): u = 118 + k * 13; v = 30 - k * 3 if k < 4 else 9; C.line(spline([(900 - v, u - 8), (900 - v * 0.5, u + 5), (900, u + 1), (900 + v * 0.5, u + 5), (900 + v, u - 8)]), (242, 228, 202), 5)
    C.line([(900, 112), (900, 192)], (146, 88, 54), 3); C.done('ladro_front')


def ladro_end(w=640, h=300):      # round the corner: big drops in many colors, falling through a night sky
    C = Chalk(w, h, 7); cols = [(196, 108, 176), (72, 168, 150), (120, 176, 90), (150, 110, 190), (214, 150, 180), (90, 140, 196), (206, 170, 90)]
    for x, y, L, a, k in ((60, 70, 86, -60, 0), (150, 130, 96, -20, 1), (70, 190, 92, 30, 2), (230, 60, 80, -100, 3), (250, 190, 104, 10, 4), (340, 110, 90, -45, 5), (420, 220, 92, 40, 1), (450, 80, 84, -80, 0), (540, 150, 98, -10, 6), (600, 50, 60, -60, 2), (560, 250, 70, 20, 3), (330, 262, 60, -20, 0)):
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); q = []
        for i in range(36): t = 2 * math.pi * i / 36; u, v = math.cos(t), math.sin(t) * math.sin(t / 2) ** 1.5; q.append((x + c * u * L * 0.5 - s * v * L * 0.42, y + s * u * L * 0.5 + c * v * L * 0.42))
        C.fill(q, cols[k], 0.82); C.line(q + q[:1], tuple(min(255, v + 50) for v in cols[k]), 3); C.line([(x - c * L * 0.1 + (p - x) * 0.55, y - s * L * 0.1 + (r - y) * 0.55) for p, r in q[6:30]], tuple(min(255, v + 70) for v in cols[k]), 2, 0.7)
    for _ in range(46): x, y, r = C.r.uniform(6, w - 6), C.r.uniform(6, h - 6), C.r.uniform(1, 3); C.put(lambda g: g.ellipse([(x - r) * 2, (y - r) * 2, (x + r) * 2, (y + r) * 2], fill=255), (226, 224, 214), 0.8)
    C.done('ladro_end')


def thru_faces(cols=8, rows=4, w=128, h=160):      # small portraits in black and white: people of the game, drawn by the game itself (our_faces.png), each cut, turned and lit a little differently
    S = Image.open(LIB / 'src' / 'twins' / 'our_faces.png').convert('RGB'); r = random.Random(4); g = np.random.default_rng(4); A = Image.new('L', (cols * w, rows * h)); order = list(range(31)); r.shuffle(order); order += [order[5]]
    for n, k in enumerate(order):
        x, y = k % 8 * 250, k // 8 * 300; a = np.asarray(S.crop((x, y, x + 250, y + 300))).astype(float) / 255; row = np.median(np.concatenate([a[:, 2:7], a[:, -7:-2]], 1), 1)[:, None]; d = np.abs(a - row).sum(2); m = np.asarray(Image.fromarray((np.clip((d - 0.05) / 0.10, 0, 1) * 255).astype('u1')).filter(ImageFilter.MedianFilter(5)).filter(ImageFilter.GaussianBlur(1.0))).astype(float) / 255
        low = np.maximum.accumulate(m, 0) * (np.arange(300)[:, None] > 225); m = np.maximum(m, low); lum = (a * (0.36, 0.52, 0.12)).sum(2); lum = np.clip((lum - 0.03) * r.uniform(1.0, 1.22), 0, 1) ** r.uniform(0.88, 1.05); u, v = np.meshgrid(np.linspace(-1, 1, 250), np.linspace(-1, 1, 300)); back = r.choice((0.10, 0.16, 0.32, 0.62, 0.78)); bg = np.clip(back + 0.10 * (1 - (u - r.uniform(-0.6, 0.6)) ** 2 - (v + 0.2) ** 2), 0, 1)
        for _ in range(r.choice((0, 0, 7))): cx, cy, q = r.uniform(-1, 1), r.uniform(-1, 0.4), r.uniform(0.10, 0.24); bg = bg + np.clip((q - np.hypot(u - cx, (v - cy) * 1.2)) * 14, 0, 1) * 0.16
        a = lum * m + bg * (1 - m); a = a * (1 - 0.30 * np.clip(u * u + v * v - 0.5, 0, 1)); im = Image.fromarray((np.clip(a, 0, 1) * 255).astype('u1')); im = im.transpose(Image.FLIP_LEFT_RIGHT) if r.random() < 0.5 else im; z = r.uniform(0.66, 0.88); cw, ch = 250 * z, 250 * z * h / w; cy = 128 + r.uniform(-8, 14); cx = 125 + r.uniform(-10, 10); top = max(0, min(292 - ch, cy - ch / 2)); im = im.rotate(r.uniform(-4, 4), Image.BICUBIC, center=(125, 140), fillcolor=int(back * 255)).crop((cx - cw / 2, top, cx + cw / 2, top + ch)).resize((w, h), Image.LANCZOS)
        b = np.asarray(im).astype(float) + g.standard_normal((h, w)) * 4; A.paste(Image.fromarray(np.clip(b, 0, 255).astype('u1')), (n % cols * w, n // cols * h))
    save(A, 'thru_faces')


def flower(g, x, y, R, n, petal, rim, heart, seed, k=1.0, s=2):      # a sunflower or a daisy as one paints it on a panel: black outlines, petals in two rows
    r = random.Random(seed)
    for ring, (rr, off) in enumerate(((1.0, 0.0), (0.86, 0.5))):
        for i in range(n):
            t = 2 * math.pi * (i + off) / n + r.uniform(-0.06, 0.06); L = R * rr * r.uniform(0.92, 1.06); w = R * 0.95 * math.pi / n * k; c, d = math.cos(t), math.sin(t); P = [(x + c * (L * u) - d * (w * v), y + d * (L * u) + c * (w * v)) for u, v in ((0.30, -0.5), (0.55, -0.95), (0.80, -0.70), (1.0, 0), (0.80, 0.70), (0.55, 0.95), (0.30, 0.5))]
            g.polygon([(a * s, b * s) for a, b in P], fill=petal if ring or i % 2 else tuple(int(v * 0.90) for v in petal)); g.line([(a * s, b * s) for a, b in P], fill=rim, width=int(2.3 * s), joint='curve')
    q = R * 0.42
    if heart: g.ellipse([(x - q) * s, (y - q) * s, (x + q) * s, (y + q) * s], fill=heart[0], outline=rim, width=int(2.6 * s)); g.ellipse([(x - q * 0.6) * s, (y - q * 0.6) * s, (x + q * 0.6) * s, (y + q * 0.6) * s], fill=heart[1])

def thru_sun(w=1024, h=270):      # the painted boards under the windows: big sunflowers and daisies on deep teal with dots like bubbles, and small birds between them (ours)
    s = 2; im = Image.new('RGB', (w * s, h * s), (22, 92, 98)); g = ImageDraw.Draw(im); r = random.Random(9); ink = (18, 16, 18)
    for _ in range(26): x, y, q = r.uniform(0, w), r.uniform(0, h), r.uniform(40, 110); g.ellipse([(x - q) * s, (y - q * 0.7) * s, (x + q) * s, (y + q * 0.7) * s], fill=r.choice([(26, 106, 110), (18, 82, 90), (34, 122, 122)]))
    im = im.filter(ImageFilter.GaussianBlur(26 * s)); g = ImageDraw.Draw(im)
    for _ in range(60): x, y, q = r.uniform(0, w), r.uniform(0, h), r.choice((3, 5, 8, 12)); g.ellipse([(x - q) * s, (y - q) * s, (x + q) * s, (y + q) * s], fill=r.choice([(128, 208, 204), (206, 236, 230), (84, 178, 176)]))
    for x, y, L, a in ((60, 262, 70, 65), (180, 268, 60, 120), (330, 266, 76, 60), (452, 270, 66, 118), (610, 268, 72, 64), (742, 268, 60, 122), (905, 268, 70, 60)):
        c, d = math.cos(math.radians(a)), -math.sin(math.radians(a)); P = spline([(x, y), (x + c * L * 0.5 - d * L * 0.28, y + d * L * 0.5 + c * L * 0.28), (x + c * L, y + d * L), (x + c * L * 0.5 + d * L * 0.28, y + d * L * 0.5 - c * L * 0.28), (x, y)]); g.polygon([(p * s, q * s) for p, q in P], fill=(96, 158, 62)); g.line([(p * s, q * s) for p, q in P], fill=ink, width=5); g.line([(x * s, y * s), ((x + c * L * 0.9) * s, (y + d * L * 0.9) * s)], fill=ink, width=4)
    for x, y, R, n, k in ((112, 128, 108, 15, 0), (392, 138, 112, 16, 0), (676, 126, 106, 15, 0), (962, 140, 110, 16, 0)): flower(g, x, y, R, n, (246, 206, 66), ink, ((58, 34, 22), (92, 52, 28)), int(x), s=s)
    for x, y, R, n in ((236, 62, 50, 10), (270, 200, 58, 11), (520, 212, 52, 10), (828, 196, 60, 11), (806, 58, 44, 10)): flower(g, x, y, R, n, (246, 244, 236), ink, ((238, 184, 52), (246, 206, 80)), int(x * 3), 1.0, s)
    for x, y, q, f in ((536, 84, 44, 1), (240, 128, 0, 1), (884, 60, 36, -1)):      # a small round bird
        if not q: continue
        B = spline([(x - f * q * 1.5, y - q * 0.15), (x - f * q * 0.6, y - q * 0.62), (x + f * q * 0.35, y - q * 0.95), (x + f * q * 0.95, y - q * 0.60), (x + f * q * 1.0, y + q * 0.05), (x + f * q * 0.35, y + q * 0.80), (x - f * q * 0.55, y + q * 0.62), (x - f * q * 1.5, y - q * 0.15)]); g.polygon([(p * s, z * s) for p, z in B], fill=(226, 112, 62)); g.line([(p * s, z * s) for p, z in B], fill=ink, width=7); W = spline([(x - f * q * 0.75, y), (x, y - q * 0.25), (x + f * q * 0.35, y + q * 0.1), (x - f * q * 0.1, y + q * 0.45), (x - f * q * 0.75, y)]); g.polygon([(p * s, z * s) for p, z in W], fill=(176, 74, 44)); g.line([(p * s, z * s) for p, z in W], fill=ink, width=5)
        g.polygon([((x + f * q * 0.98) * s, (y - q * 0.50) * s), ((x + f * q * 1.42) * s, (y - q * 0.30) * s), ((x + f * q * 0.98) * s, (y - q * 0.15) * s)], fill=(246, 206, 66), outline=ink); e = q * 0.17; ex, ey = x + f * q * 0.52, y - q * 0.50; g.ellipse([(ex - e) * s, (ey - e) * s, (ex + e) * s, (ey + e) * s], fill=(250, 250, 246), outline=ink, width=4); e *= 0.45; g.ellipse([(ex - e) * s, (ey - e) * s, (ex + e) * s, (ey + e) * s], fill=ink)
    save(im.resize((w, h), Image.LANCZOS), 'thru_sun')


# A land seen from the front: layer behind layer, each filled from its line down, lit from the upper left and paler the farther away it is
def land(w, h, H, paint, sky, horizon, up, down):      # H: heights 0..1, one row a layer, the farthest first; paint(z, H, slope to the right, slope to us) -> colors
    im = np.asarray(sky, float).copy(); D = len(H); gy = np.gradient(H, axis=0) * D / 60; gx = np.gradient(H, axis=1) * w / 60; ys = np.arange(h)[:, None]
    for z in range(D): t = z / (D - 1); top = horizon + down * t - H[z] * up * (0.75 + 0.25 * t); c = paint(t, H[z], gx[z], gy[z], z); m = np.clip(ys - top[None] + 0.5, 0, 1)[..., None]; im = im * (1 - m) + c[None] * m
    return im
def cloud(h, w, k, seed, fall=2.1): r = np.random.default_rng(seed).standard_normal((h, w)); fx, fy = np.meshgrid(np.fft.fftfreq(w) * w, np.fft.fftfreq(h) * h * k); q = np.fft.ifft2(np.fft.fft2(r) / np.maximum(1, np.hypot(fx, fy)) ** (fall / 2 + 0.55)).real; return (q - q.mean()) / q.std()

def zoka_pics(w=704, h=384):      # left the picture on the wall beside the bar: a gray mountain with old snow under a coral sky; right the letter board that stands on the bar
    s = 2; W, Hh = 512 * s, h * s; D = 260; x = np.linspace(0, 1, W); z = np.linspace(0, 1, D)[:, None]; peak = lambda cx, cz, r, k: k * np.maximum(0, 1 - np.hypot((x - cx) / r, (z - cz) / 0.55)) ** 1.15
    n1, n2 = cloud(D, W, 0.5, 4), cloud(D, W, 0.5, 9, 1.7); hill = np.maximum.reduce([peak(0.44, 0.42, 0.46, 1.0), peak(0.80, 0.35, 0.34, 0.66), peak(0.10, 0.40, 0.30, 0.52)]); H = np.clip(hill * (1 + 0.10 * n1) + 0.055 * n1 + 0.028 * n2 - 0.10 * np.abs(n1) * hill, 0, 2)
    y = np.linspace(0, 1, Hh)[:, None, None]; sky = np.array([205, 78, 66]) * (1 - y) + np.array([244, 160, 128]) * y; sky = np.clip(sky + 5 * cloud(Hh, W, 3.0, 12)[..., None], 0, 255)
    def rock(t, a, gx, gz, k): lit = np.clip(0.76 - 0.40 * gx + 0.12 * gz, 0.24, 1.2); snow = np.clip((a - 0.30) * 2.6 + 0.62 * n2[k] - 0.36 * np.abs(gx) + 0.22, 0, 1); c = np.array([104, 103, 108]) * (1 - snow[:, None]) + np.array([236, 233, 232]) * snow[:, None]; c = c * lit[:, None]; far = 0.38 * (1 - t); return c * (1 - far) + np.array([214, 150, 132]) * far
    im = Image.fromarray(np.clip(land(W, Hh, H, rock, np.broadcast_to(sky, (Hh, W, 3)), Hh * 0.74, Hh * 0.52, Hh * 0.30), 0, 255).astype('u1')).filter(ImageFilter.GaussianBlur(1.1)).resize((512, h), Image.LANCZOS)
    out = Image.new('RGB', (w, h), (22, 22, 24)); out.paste(im, (0, 0)); from PIL import ImageFont
    s = 3; b = Image.new('RGB', (192 * s, 164 * s), (24, 24, 26)); g = ImageDraw.Draw(b); [g.line([(0, k * 5 * s), (192 * s, k * 5 * s)], fill=(12, 12, 13), width=s) for k in range(34)]; f = ImageFont.truetype(str(LIB / 'fonts' / 'inter_700.ttf'), 15 * s)
    for i, t in enumerate(('GOOD DAYS START', 'WITH A SLOW POUR', 'AND A LONG', 'TABLE BY THE', 'WINDOW')):
        q = [(c, g.textlength(c, font=f)) for c in t]; k = 1.2 * s; at = 96 * s - sum(v + k for _, v in q) / 2
        for c, v in q: g.text((at, (18 + i * 27) * s), c, font=f, fill=(238, 236, 230)); at += v + k
    out.paste(b.resize((192, 164), Image.LANCZOS), (512, 0)); save(out, 'zoka_pics')

def zoka_farm(w=448, h=252):      # what the screen on the bar shows: a coffee farm on green hills in the morning
    s = 2; W, Hh = w * s, h * s; D = 200; x = np.linspace(0, 1, W); z = np.linspace(0, 1, D)[:, None]; n1 = cloud(D, W, 0.35, 21, 2.6); H = np.clip(0.52 + 0.20 * n1 - 0.42 * z + 0.30 * np.exp(-((x - 0.72) / 0.22) ** 2) * (1 - z), 0, 2); n2 = cloud(D, W, 0.5, 23, 1.2)
    y = np.linspace(0, 1, Hh)[:, None, None]; sky = np.array([170, 204, 226]) * (1 - y) + np.array([255, 236, 196]) * np.minimum(1, y * 1.8)
    def green(t, a, gx, gz, k): row = np.clip(0.5 + 1.6 * np.sin((k * 0.55 + a * 46)), 0, 1) * np.clip(t * 1.7 - 0.15, 0, 1); lit = np.clip(0.80 - 0.34 * gx + 0.10 * n2[k], 0.35, 1.25); c = (np.array([92, 128, 58]) * (1 - row[:, None]) + np.array([40, 84, 38]) * row[:, None]) * lit[:, None]; far = 0.78 * (1 - t) ** 1.5; return c * (1 - far) + np.array([186, 208, 206]) * far
    im = Image.fromarray(np.clip(land(W, Hh, H, green, np.broadcast_to(sky, (Hh, W, 3)), Hh * 0.52, Hh * 0.42, Hh * 0.62), 0, 255).astype('u1')).filter(ImageFilter.GaussianBlur(1.0)); g = ImageDraw.Draw(im); r = random.Random(5); P = spline([(-10, 206), (70, 176), (150, 168), (236, 190)]); g.line([(a * s, b * s) for a, b in P], fill=(92, 70, 48), width=5 * s, joint='curve')
    for i in range(9):      # a branch close by: leaves with a pale rib, cherries in bunches
        a, b = P[int((0.06 + i * 0.105) * (len(P) - 1))]; d = (-62 if i % 2 else 58) + r.uniform(-14, 14); L = r.uniform(40, 54); co, si = math.cos(math.radians(d)), -math.sin(math.radians(d)); at = lambda u, v: ((a + (co * u + si * v) * L) * s, (b + (si * u - co * v) * L) * s); q = [at(k / 16, 0.21 * math.sin(math.pi * (k / 16) ** 0.8)) for k in range(17)]; e = [at(k / 16, -0.21 * math.sin(math.pi * (k / 16) ** 0.8)) for k in range(17)]; v = r.uniform(0.85, 1.15)
        g.polygon(q + e[::-1], fill=tuple(int(c * v) for c in (34, 88, 42))); g.polygon(q + [at(1, 0), at(0, 0)], fill=tuple(int(c * v) for c in (52, 116, 54))); g.line([at(0, 0), at(0.95, 0)], fill=(150, 184, 112), width=s)
        for _ in range(4): cx, cy, R = (a + r.uniform(-9, 9)) * s, (b + r.uniform(1, 13)) * s, r.uniform(5.2, 6.6) * s; g.ellipse([cx - R, cy - R, cx + R, cy + R], fill=r.choice(((176, 28, 30), (200, 44, 34), (150, 20, 28), (206, 92, 36)))); g.ellipse([cx - R * 0.5, cy - R * 0.6, cx - R * 0.05, cy - R * 0.2], fill=(246, 178, 160))
    from PIL import ImageFont; f = ImageFont.truetype(str(LIB / 'fonts' / 'inter_700.ttf'), 17 * s); t = 'From the hills to your cup'; k = g.textlength(t, font=f); g.text((W / 2 - k / 2 + s, 219 * s + s), t, font=f, fill=(20, 26, 20)); g.text((W / 2 - k / 2, 219 * s), t, font=f, fill=(250, 250, 246)); save(im.resize((w, h), Image.LANCZOS), 'zoka_farm')


ALL = dict(ladro_front=ladro_front, ladro_end=ladro_end, thru_faces=thru_faces, thru_sun=thru_sun, zoka_pics=zoka_pics, zoka_farm=zoka_farm)
if __name__ == '__main__': [ALL[q]() for q in (sys.argv[1:] or ALL)]
