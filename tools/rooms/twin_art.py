# twin_art.py [name ...]      pictures of our own that hang or stand in true copies where the real place has some (rooms/x_*.py): in the same spot and the same spirit, never a copy. Into $ROOMLIB/src/twins/<name>.png
import math, random, sys, os
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
OUT = Path(os.environ.get('ROOMLIB', 'room_library/lib')) / 'src' / 'twins'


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
    def done(C, name): OUT.mkdir(parents=True, exist_ok=True); im = C.im.resize((C.w // C.s, C.h // C.s), Image.LANCZOS); im.save(OUT / (name + '.png')); print(name, im.size)


def leaf(C, x, y, L, a, col, rim, wide=0.36):      # from its stalk at x, y, so long, pointing to a (degrees, 0: right, 90: up); a wavy edge, ribs
    c, s = math.cos(math.radians(a)), -math.sin(math.radians(a)); at = lambda u, v: (x + c * u * L - s * v * L * -1, y + s * u * L + c * v * L * -1); n = 16; side = lambda q: [at(i / n, q * wide * math.sin(math.pi * (i / n) ** 0.8) * (1 + 0.10 * math.sin(i * 2.6))) for i in range(n + 1)]
    A, B = side(0.5), side(-0.5); C.fill(A + B[::-1], col, 0.80); C.line(A, rim, 2.6); C.line(B, rim, 2.6); C.line([at(0, 0), at(0.97, 0)], rim, 2.2)
    for i in range(2, n - 1, 2): u = i / n; k = wide * 0.40 * math.sin(math.pi * u ** 0.8); [C.line([at(u, 0), at(min(1, u + 0.10), q * k)], rim, 1.4, 0.7) for q in (-1, 1)]

def bean(C, x, y, R, a, col=(170, 116, 84)):
    c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); P = [(x + c * R * math.cos(t) - s * R * 0.68 * math.sin(t), y + s * R * math.cos(t) + c * R * 0.68 * math.sin(t)) for t in [2 * math.pi * i / 30 for i in range(30)]]; C.fill(P, col, 0.88); C.line(P + P[:1], (112, 70, 48), 3); C.line([(x + c * R * u - s * R * 0.16 * math.sin(u * 3.0), y + s * R * u + c * R * 0.16 * math.sin(u * 3.0)) for u in [i / 10 - 0.95 for i in range(20)]], (70, 40, 28), 5)


def ladro_front(w=1024, h=300):      # along the bar: a branch of a coffee tree with leaves and berries, beans, a small pot, a cup
    C = Chalk(w, h, 3); G, R = (62, 128, 104), (150, 208, 178); stem = spline([(18, 286), (90, 226), (170, 186), (260, 150), (350, 110), (430, 60)]); C.line(stem, (142, 96, 70), 7)
    for x, y, L, a in ((92, 224, 92, 128), (120, 210, 88, 62), (150, 196, 96, -12), (196, 176, 104, 118), (214, 170, 96, -34), (262, 150, 104, 88), (286, 140, 96, 8), (330, 120, 92, 122), (352, 108, 88, -22), (398, 82, 84, 96), (420, 66, 80, 30), (432, 60, 74, -30)): leaf(C, x, y, L, a, G, R)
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


ALL = dict(ladro_front=ladro_front, ladro_end=ladro_end)
if __name__ == '__main__': [ALL[q]() for q in (sys.argv[1:] or ALL)]
