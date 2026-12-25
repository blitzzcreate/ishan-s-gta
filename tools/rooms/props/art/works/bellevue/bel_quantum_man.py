# Quantum Man: what lies on his sheets of weathered steel. Every piece of the near step has its place here (_quantum_man.json, made by _quantum_man.figure.js): warm gray, dark where the gap to the next sheet begins, a brown breath along the edges, the marks of the grinder
import json, math
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import distance_transform_edt, gaussian_filter
MAN = json.loads((Path(__file__).resolve().parent / '_quantum_man.json').read_text())
FAR = 0.42      # (the picture for the middle distance is so much smaller, its dark lines wider)
PARTS, PX, SEED = {'sheets': tuple(MAN['sheets'][0]), 'far': tuple(v * FAR for v in MAN['sheets'][1])}, 100, 5
def paint(p, part):
    off = part == 'far'; k, W, H, S, wide, back = p.k * (FAR if off else 1), p.W, p.H, MAN['steps'][1 if off else 0], 0.019 if off else 0.011, 0.0 if off else 0.004; R = np.random.default_rng(5)
    def grain(a, b, much): g = gaussian_filter(R.standard_normal((H, W)), (a * k, b * k), mode='wrap'); return g / (g.std() + 1e-9) * much
    base = 1 + grain(0.16, 0.10, 0.09) + grain(0.035, 0.030, 0.045) + grain(0.006, 0.020, 0.035); brown = np.clip(0.55 + grain(0.10, 0.06, 0.45), 0, 1.3); lit = np.ones((H, W)) * 0.5; rim = np.ones((H, W)) * 9.0
    def far(P, at, box):      # how far each dot of a box lies from an outline, in meters: outside it more than 0, inside less
        x0, y0, x1, y1 = box; m = Image.new('L', (x1 - x0, y1 - y0), 0); d = ImageDraw.Draw(m)
        for Q in P: d.polygon([((x + at[0]) * k - x0, H - (y + at[1]) * k - y0) for x, y in Q], fill=255)
        a = np.asarray(m) > 127; return (distance_transform_edt(~a) - distance_transform_edt(a)) / k if a.any() else np.full(a.shape, 9.0)
    for i, q in enumerate(S):
        for P, at in zip(q['out'], q['at']):
            xs, ys = [c[0] + at[0] for c in P], [c[1] + at[1] for c in P]; e = 0.0149; box = (max(0, int((min(xs) - e) * k)), max(0, int(H - (max(ys) + e) * k)), min(W, int((max(xs) + e) * k)), min(H, int(H - (min(ys) - e) * k))); cut = np.s_[box[1]:box[3], box[0]:box[2]]
            see = np.zeros((box[3] - box[1], box[2] - box[0]))
            for n in (i - 1, i + 1):      # (seen from before he is dark beside the edge of the sheet ahead, seen from behind beside that of the one behind; deeper in the gap a little light comes back)
                d = far(S[n]['out'], at, box) if 0 <= n < len(S) else np.full(see.shape, 9.0); see = np.maximum(see, np.where(d > 0, 0.17 + 0.83 * (1 - np.exp(-np.maximum(0, d - back) / wide)), 0.17 + 0.25 * (1 - np.exp(np.minimum(0, d + 0.004) / 0.016))))
            lit[cut] = see; rim[cut] = -far([P], at, box)
    edge = np.exp(-np.maximum(0, rim) / 0.016) * (rim < 5); light = np.exp(-np.maximum(0, rim) / 0.005) * (rim < 5)
    c = np.array([171, 166, 157.0])[None, None] * base[..., None]; b = np.array([136, 118, 98.0])[None, None] * base[..., None]; w = (edge * brown * 0.42)[..., None]; c = c * (1 - w) + b * w; c = c * (1 + 0.22 * light[..., None]); c = c * lit[..., None]
    p.im = Image.fromarray(np.clip(c, 0, 255).astype('uint8'), 'RGB')
