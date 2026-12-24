# The chandelier: how light stands in blown glass, one strip for each color (across: from its underside, where the light gathers, over the deep middle to the shine on top; up: from the root to the tip), the same color once more with
# the fine ribs of an optic mold
import math
import numpy as np
PARTS = {'glass': (3.84, 2.56)}; PX, SEED = 74, 5
COLORS = ['#f6bd08', '#ee5a12', '#cf1420', '#1c3fae', '#5aa6dc', '#8a55a8', '#a9b64a', '#f0a045']      # yellow, orange, red, cobalt, pale blue, violet, olive, amber
lin = lambda h: np.array([(int(h[i:i + 2], 16) / 255) ** 2.2 for i in (1, 3, 5)])
def paint(p, part):
    if part == 'glass':
        H, W = p.H, p.W; a = np.zeros((H, W, 3)); v = (1 - (np.arange(H) + 0.5) / H)[:, None]; w = W / 16; g = np.random.default_rng(3); wob = np.interp(np.arange(H), np.linspace(0, H, 26), g.random(26))[:, None]
        for k in range(16):
            c = lin(COLORS[k % 8]); x0, x1 = round(k * w), round((k + 1) * w); u = np.clip(((np.arange(x1 - x0) + 0.5) / w - 0.14) / 0.72, 0, 1)[None, :]; b = lambda m, s: np.exp(-((u - m) / s) ** 2); hot = np.minimum(1, c * 1.55 + np.array([0.10, 0.07, 0.03]) * c.max()); pale = 0.45 * c + 0.55 * np.array([0.95, 0.93, 0.88])
            if k < 8:      # the light it takes in from above comes out below, brighter than the glass itself; across the middle the color stands deepest
                deep = 0.52 + 0.66 * b(0.98, 0.34) + 0.10 * (wob - 0.5); q = c * deep[..., None] + hot * (0.78 * b(0.10, 0.20))[..., None]; q = q + np.array([1.0, 0.97, 0.90]) * (0.85 * b(0.90, 0.035) + 0.20 * b(0.80, 0.05) + 0.10 * b(0.20, 0.03))[..., None]
            else:          # ribs that wind round it
                s = 0.5 + 0.5 * np.cos(2 * math.pi * (u * 3.0 + v * 5.0)); q = c * (0.55 + 0.35 * s ** 2)[..., None] + pale * (0.50 * s ** 8)[..., None]
            t = v[..., None]; q = q * (0.55 + 0.45 * np.clip(t * 4, 0, 1)); q = q + (pale - q) * (0.34 * np.clip((t - 0.62) / 0.38, 0, 1)); a[:, x0:x1] = q * (0.80 if k % 8 == 0 else 0.76 if k % 8 == 4 else 1.0)      # (the two palest colors a little deeper: they glow themselves, and would burn out to white)
        p.put(np.clip(a, 0, 1) ** (1 / 2.2) * 255)
