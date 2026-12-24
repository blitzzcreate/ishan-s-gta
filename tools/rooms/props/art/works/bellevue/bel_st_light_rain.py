# Light Rain: a sheet of milky glass with a skin like hammered ice (2.2 by 1.5 m), and the drops that stand out of it: long ones, round below, with a thin tail straight up; round and flat ones between them. The light comes from above: gray in their upper half, a bright rim below
import math, random
import numpy as np
from PIL import Image
PARTS = {'rain': (2.2, 1.5)}; PX, SEED = 170, 8
def paint(p, part):
    H, W, k = p.H, p.W, p.k; g = np.random.default_rng(4); R = random.Random(12); big = lambda h, w: np.asarray(Image.fromarray(g.random((h, w)).astype('f4')).resize((W, H), Image.Resampling.BICUBIC))
    skin = big(H // 11, W // 11); dy = np.roll(skin, 4, 0) - np.roll(skin, -4, 0); l = 0.80 + 0.11 * dy + 0.020 * (big(5, 7) - 0.5); yy, xx = np.mgrid[0:H, 0:W]
    spots = []
    def free(x, y, r): return all(math.hypot(x - a, (y - b) * 0.55) > r + c for a, b, c in spots)
    def lay(x0, x1, y0, y1): a, b, c, d = max(0, int(x0 * k)), min(W, int(x1 * k)), max(0, int(H - y1 * k)), min(H, int(H - y0 * k)); return slice(c, d), slice(a, b)
    for n, kind in ((80, 1), (150, 0)):
        for _ in range(n):
            for _ in range(60):
                x, y = R.uniform(0.02, 2.18), R.uniform(0.02, 1.48)
                if free(x, y, 0.040 if kind else 0.022): break
            else: continue
            spots.append((x, y + (0.05 if kind else 0), 0.050 if kind else 0.026))
            if kind:      # head, and a tail that runs out upward
                r = R.uniform(0.0085, 0.0118); L = R.uniform(0.11, 0.185); s = lay(x - 0.03, x + 0.03, y - 0.03, y + L + 0.01); X, Y = xx[s] / k - x, (H - yy[s]) / k - y; t = np.clip(Y / L, 0, 1); w = np.where(Y < 0, np.sqrt(np.clip(1 - (Y / r) ** 2, 0, 1)) * r, r * np.exp(-(t / 0.13) ** 1.5) + 0.0024 * (1 - t) ** 0.6 * (t < 1)); a = np.clip((w - np.abs(X)) * k / 2.2 + 0.5, 0, 1) * (Y < L); tone = 0.36 + 0.22 * t + 0.10 * (X / 0.01); tone = np.where(Y < -r * 0.15, 1.05, tone); l[s] = l[s] * (1 - a) + tone * a
                e = np.clip(1 - np.abs(np.hypot(X, Y + r * 0.35) - r * 1.18) * k / 2.4, 0, 1) * (Y < -r * 0.3); l[s] = l[s] * (1 - e * 0.8) + 1.0 * e * 0.8
            else:
                a0, b0 = R.uniform(0.0105, 0.0160), R.uniform(0.0080, 0.0115); s = lay(x - 0.03, x + 0.03, y - 0.03, y + 0.03); X, Y = (xx[s] / k - x) / a0, ((H - yy[s]) / k - y) / b0; q = np.hypot(X, Y); a = np.clip((1 - q) * b0 * k / 2.0 + 0.5, 0, 1); tone = np.where(Y > -0.05, 0.34 + 0.22 * (1 - Y) + 0.05 * X, 1.03); l[s] = l[s] * (1 - a) + tone * a
    p.put(np.clip(l, 0, 1)[..., None] * np.array([250, 252, 253]))
