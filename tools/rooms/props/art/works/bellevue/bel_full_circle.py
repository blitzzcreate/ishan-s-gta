# Full Circle: oiled yellow cedar with its grain. A board of it for all that is long and round, with shallow flutes along it; the two forearms and palms, whose flutes run side by side from the arm, dip under the bowl of the hands and rise again into the fingers; a wing, whose
# feathers are long grooves that sweep from its front edge back to its hind one
import math, random
import numpy as np
from PIL import Image, ImageDraw
PARTS = {'wood': (0.90, 1.80), 'hands': (2.10, 0.66), 'wing': (1.00, 0.42)}; PX, SEED = 130, 3
DK, MID, LT = (112, 58, 30), (184, 116, 66), (232, 176, 122)
mix = lambda a, b, t: tuple(int(x + (y - x) * t) for x, y in zip(a, b))


def wood(p, k, seed, along=0):      # the grain: long lines that run round knots; along: from left to right
    H, W = p.H, p.W; g = np.random.default_rng(seed); yy, xx = np.mgrid[0:H, 0:W] / k; a, b = (W, H) if along else (H, W)

    def big(h, w): return np.asarray(Image.fromarray(g.random((max(2, int(h)), max(2, int(w)))).astype('f4')).resize((W, H), Image.Resampling.BICUBIC))
    q = lambda u, v: big(*((v, u) if along else (u, v))); n = q(a / k * 1.5 + 2, b / k * 5 + 2); m = q(a / k * 3 + 2, b / k * 26 + 2); r = 0.5 + 0.5 * np.sin(((yy if along else xx) * 25 + (n - 0.5) * 8) * 2 * math.pi * 0.55)
    t = np.clip(0.26 + 0.34 * r ** 2 + 0.36 * (m - 0.5) + 0.42 * (n - 0.5), 0, 1)[..., None]; c = np.array([214, 152, 94]) * (1 - t) + np.array([156, 92, 48]) * t; p.put(c * (0.96 + 0.08 * big(5, 5)[..., None]))


def paint(p, part):
    k, H = p.k, p.H; R = random.Random(5); wood(p, k, {'wood': 8, 'hands': 3, 'wing': 5}[part], part != 'wood'); d = ImageDraw.Draw(p.im)

    def flute(P, w, much=1.0):      # a groove: dark on its shaded side, a bright ridge beside it
        Q = [(x * k, H - y * k) for x, y in P]; d.line([(x + w * k * 0.5, y + w * k * 0.7) for x, y in Q], fill=mix(MID, LT, much), width=max(1, int(w * k * 0.7)), joint='curve'); d.line(Q, fill=mix(MID, DK, much), width=max(1, int(w * k)), joint='curve')

    def knot(x, y, r):
        for f, c in ((1.6, (150, 88, 48)), (1.0, (92, 46, 26)), (0.5, (56, 27, 16))): d.ellipse((x * k - r * f * k, H - y * k - r * f * k * 1.2, x * k + r * f * k, H - y * k + r * f * k * 1.2), fill=c)
    if part == 'wood':
        for i in range(9): x = 0.05 + 0.10 * i + R.uniform(-0.012, 0.012); ph = R.uniform(0, 6); flute([(x + 0.010 * math.sin(j * 0.45 + ph), 0.06 * j - 0.06) for j in range(33)], 0.0055, 0.55)
        for x, y, r in ((0.22, 0.45, 0.013), (0.63, 1.22, 0.017), (0.40, 1.62, 0.010)): knot(x, y, r)
    elif part == 'hands':      # from the arm at the left, down under the bowl, up into the fingers; at the wrist a band of three rings, as a bracelet of the same wood
        for i in range(15):
            f = i / 14; P = [(0.02 * j, 0.045 + 0.40 * f + 0.02 * math.sin(j * 0.07 + 0.4) - (0.10 - 0.03 * f) * math.exp(-((0.02 * j - 1.42) / 0.34) ** 2) + 0.26 * f * max(0, 0.02 * j - 1.55)) for j in range(106)]; flute(P, 0.0065 if i % 2 else 0.0085, 0.9 if i % 2 else 1.0)
        for i in range(3): x = 0.80 + 0.045 * i; flute([(x + 0.012 * math.sin(j * 0.3), 0.0 + 0.033 * j) for j in range(21)], 0.011)
        knot(0.42, 0.24, 0.014); knot(1.24, 0.17, 0.010)
    else:      # the wing: its front edge above, tip at the right
        for i in range(26): t = i / 25; x = 0.02 + 0.93 * t; flute([(x + (0.05 + 0.26 * t ** 1.3) * u ** 1.4, 0.40 - (0.40 - 0.10 * t) * u) for u in (j / 9 for j in range(10))], 0.0062, 0.95)
        flute([(0.0, 0.352), (0.35, 0.360), (0.70, 0.372), (1.0, 0.392)], 0.008); flute([(0.0, 0.245), (0.30, 0.262), (0.60, 0.300), (0.86, 0.352)], 0.0065, 0.8)
