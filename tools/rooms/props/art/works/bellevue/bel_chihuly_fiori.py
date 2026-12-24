# The violet reeds: how light stands in their glass, three tones side by side (across: from its dark side over a deep middle to the shine toward the window; up: from pale and half clear to nearly black), and the black bed of the pool with gold flecks and the rings that run out from the middle of the spiral
import math
import numpy as np
from PIL import Image
PARTS = {'reed': (0.96, 2.56), 'bed': (3.0, 2.75)}; PX, SEED = 100, 5
lin = lambda h: np.array([(int(h[i:i + 2], 16) / 255) ** 2.2 for i in (1, 3, 5)])
TONES = [('#a083c8', '#784aae', '#5f2e9c', '#472182', '#261245'), ('#ac76c0', '#8a369e', '#692084', '#471660', '#220c34'), ('#9a8ed2', '#6a50b6', '#4e36a0', '#382480', '#1c1144')]
def paint(p, part):
    H, W = p.H, p.W; g = np.random.default_rng(7)
    if part == 'reed':
        a = np.zeros((H, W, 3)); v = 1 - (np.arange(H) + 0.5) / H; w = W / 3; wob = np.interp(np.arange(H), np.linspace(0, H, 40), g.random(40))
        for k, T in enumerate(TONES):
            C = np.stack([np.interp(v, (0, 0.38, 0.66, 0.84, 1), [lin(c)[j] for c in T]) for j in range(3)], 1)[:, None, :]; x0, x1 = round(k * w), round((k + 1) * w); u = np.clip(((np.arange(x1 - x0) + 0.5) / w - 0.14) / 0.72, 0, 1)[None, :]; b = lambda m, s: np.exp(-((u - m) / s) ** 2)
            q = C * (0.62 + 0.55 * b(0.98, 0.35) + 0.55 * b(0.10, 0.17) + 0.14 * (wob[:, None] - 0.5))[..., None] + lin('#e9dcff') * ((0.55 * b(0.885, 0.045) + 0.14 * b(0.76, 0.06) + 0.10 * b(0.13, 0.04)) * (1 - 0.55 * v[:, None] ** 2))[..., None]
            pale = np.clip(1 - v / 0.42, 0, 1)[:, None, None]; q = q + (lin('#d8cdee') - q) * 0.22 * pale * b(0.45, 0.22)[..., None]; a[:, x0:x1] = q
        p.put(np.clip(a, 0, 1) ** (1 / 2.2) * 255); return
    yy, xx = np.mgrid[0:H, 0:W]; big = lambda h, w: np.asarray(Image.fromarray(g.random((h, w)).astype('f4')).resize((W, H), Image.Resampling.BICUBIC)); a = np.array([16, 14, 15], 'f4') + (big(9, 10) * 14)[..., None] * np.array([1.0, 0.82, 0.62]); p.put(a)
    for i in range(520): x, y, r = p.r.uniform(0, 3), p.r.uniform(0, 2.75), p.r.uniform(0.006, 0.018); p.oval(x, y, r * p.r.uniform(1, 2), r, p.r.choice(['#7a4a1e', '#a8682a', '#5a3818', '#c88a3c', '#6d5a48']), p.r.uniform(0, 180), much=p.r.uniform(0.3, 0.8))
    for i in range(15):      # the rings: close together and bright near the middle, wide apart and faint farther out
        r = 0.05 + 0.030 * i + 0.0045 * i * i
        for j in range(3): a0 = p.r.uniform(0, 360); n = p.r.randint(8, 26); p.line([(1.768 + r * math.cos(math.radians(a0 + q * 7)), 1.363 + r * 1.017 * math.sin(math.radians(a0 + q * 7))) for q in range(n)], 0.010, '#b6bcc4', soft=1, thin=1, much=0.62 * (1 - i / 19))
