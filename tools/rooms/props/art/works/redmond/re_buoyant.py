# What the ceiling mirrors, softly: the pale floor of the stage over the middle, the brown paving round it, then dark trees and the bright sky toward the rim. Its long plates swirl out from the eye of the roof (the same lines as in re_buoyant.js); each hangs a hair askew and shows its piece of the picture a little shifted.
import math
import numpy as np
from PIL import Image, ImageFilter
PARTS, PX, SEED, EYE, RE, SW, TW = {'mirror': (12.5, 12.5)}, 40, 9, (0.95, -1.05), 2.25, 24, 34
def at(a, v): u = math.radians(a); i = (EYE[0] + math.sin(u) * RE, EYE[1] + math.cos(u) * RE); o = (math.sin(u) * 6.25, math.cos(u) * 6.25); return 6.25 + i[0] + (o[0] - i[0]) * v, 6.25 - (i[1] + (o[1] - i[1]) * v)
def paint(p, part):
    r = p.r; y, x = np.mgrid[0:p.H, 0:p.W] / p.k; x -= 6.25; y = -(6.25 - y)      # (y: toward the front of the pavilion)
    # which plate a point lies on: v from the eye (0) to the rim (1), a: which way
    cx, cy, k = EYE[0], EYE[1], 6.25 - RE; px, py = x - cx, y - cy; A = cx * cx + cy * cy - k * k; B = 2 * (px * cx + py * cy - RE * k); C = px * px + py * py - RE * RE; v = np.clip((-B - np.sqrt(np.maximum(B * B - 4 * A * C, 0))) / (2 * A), 0, 1); a = np.degrees(np.arctan2(px + cx * v, py + cy * v)) - TW * v; i = np.floor(a / (360 / SW)).astype(int) % SW
    g = np.random.default_rng(12); sx, sy, li = g.normal(0, 0.42, SW)[i], g.normal(0, 0.42, SW)[i], g.normal(1, 0.07, SW)[i]; X, Y = x + sx, y + sy; d = np.hypot(X, Y) + 0.35 * (p.noise(2.2, 1) - 0.5)
    step = lambda e, w: np.clip((d - e) / w + 0.5, 0, 1)[..., None]; n1, n2 = p.noise(0.9, 2)[..., None], p.noise(0.35, 3)[..., None]
    c = np.array([196, 195, 190.0]) * (0.93 + 0.11 * n1); brick = np.array([158, 137, 124.0]) * (0.86 + 0.20 * n1 + 0.08 * n2); tree = np.array([84, 92, 82.0]) * (0.62 + 0.60 * n1 + 0.30 * n2); sky = np.array([200, 209, 217.0]) * (0.93 + 0.12 * n1)
    c = c * (1 - step(3.55, 0.7)) + brick * step(3.55, 0.7); gap = np.clip(0.2 + 1.9 * (p.noise(0.8, 4)[..., None] - 0.30), 0, 1); wood = step(4.75 + 0.5 * (p.noise(1.6, 6) - 0.5), 0.35) * gap; c = c * (1 - wood) + tree * wood; hole = np.clip(step(5.35 + 0.7 * (p.noise(1.3, 7) - 0.5), 0.3), 0, 1); c = c * (1 - hole) + sky * hole
    ring = np.exp(-((np.hypot(X - cx, Y - cy) - RE - 0.25) / 0.16) ** 2)[..., None]; c = c * (1 - 0.45 * ring) + np.array([70, 74, 78.0]) * 0.45 * ring      # the dark slot at the foot of the curtain
    p.put(c * li[..., None]); p.im = p.im.filter(ImageFilter.GaussianBlur(0.035 * p.k))
    for j in range(SW): p.line([at(j * 360 / SW + TW * q / 14, q / 14) for q in range(15)], 0.022, '#4a5053')
