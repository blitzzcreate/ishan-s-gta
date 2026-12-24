# What the pictures of the art posts share (no picture of its own). In a picture file:
#   import importlib.util as u, pathlib; q = u.spec_from_file_location('_posts', pathlib.Path(__file__).with_name('_posts.py')); T = u.module_from_spec(q); q.loader.exec_module(T)
#   T.stones(p, 're_st_kelp', 3)     the small picture of a mosaic for farther off, laid from the very shapes that are seen close by (_posts.js), with their stones and joints
#   T.sheet(id) / T.bits(p, id) / T.cards(p, id, post)      blossoms, leaves, birds that are used many times: the sheet they are drawn on once, large; and the small picture of a panel made of them
import json, math, subprocess
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
HERE = Path(__file__).resolve().parent; DIM = 0.80; _SAID = {}
def rgb(c): return np.array([int(c[i:i + 2], 16) for i in (1, 3, 5)], float)
def lin(c): return (np.asarray(c, float) / 255) ** 2.2
def said(id, post):      # what _posts.js says about a panel
    k = (id, post)
    if k not in _SAID: _SAID[k] = json.loads(subprocess.check_output(['node', str(HERE / '_posts.js'), id, str(post)]))
    return _SAID[k]
def _inside(q, W, H):      # the dots of a triangle, and how near each is to its corners. q: corners in dots
    x0, x1 = max(0, int(q[:, 0].min())), min(W - 1, int(q[:, 0].max()) + 1); y0, y1 = max(0, int(q[:, 1].min())), min(H - 1, int(q[:, 1].max()) + 1)
    if x1 < x0 or y1 < y0: return None
    x, y = np.meshgrid(np.arange(x0, x1 + 1) + 0.5, np.arange(y0, y1 + 1) + 0.5); (ax, ay), (bx, by), (cx, cy) = q; D = (bx - ax) * (cy - ay) - (cx - ax) * (by - ay)
    if abs(D) < 1e-9: return None
    u = ((x - ax) * (cy - ay) - (cx - ax) * (y - ay)) / D; v = ((bx - ax) * (y - ay) - (x - ax) * (by - ay)) / D; e = 1e-6; m = (u >= -e) & (v >= -e) & (u + v <= 1 + e)
    return (y0 + np.nonzero(m)[0], x0 + np.nonzero(m)[1], u[m], v[m]) if m.any() else None
def flat(p, id, post, k=2):      # -> all triangles of a panel, painted one over the other: colors (linear), before they are made smaller to the size of p
    J = said(id, post); W, H = p.W * k, p.H * k; im = np.zeros((H, W, 3)); m = J['o'].get('m', 0.34); joint = lin(rgb(J['o'].get('c2', '#55544f'))) / DIM ** 2.2; sheet = None; fr = lambda a: a - np.floor(a)
    for t in sorted(J['T'], key=lambda t: t[1]):
        c, h, *v = t; v = np.array(v).reshape(3, 5); q = np.stack([v[:, 0] / 3.66 * W, (1 - v[:, 1] / 1.83) * H], 1); I = _inside(q, W, H)
        if I is None: continue
        y, x, b, d = I; f = 1 - b - d; at = lambda j: f * v[0, j] + b * v[1, j] + d * v[2, j]; tone = (0.75 + 0.5 * at(4))[:, None]
        if c[0] == '@':      # a piece of the sheet of blossoms
            if sheet is None: sheet = lin(np.asarray(Image.open(p.sheet).convert('RGB')))
            Y = np.clip(((1 - at(3)) * sheet.shape[0]).astype(int), 0, sheet.shape[0] - 1); X = np.clip((at(2) * sheet.shape[1]).astype(int), 0, sheet.shape[1] - 1); im[y, x] = sheet[Y, X] * tone; continue
        col = lin(rgb(c))
        if J['o'].get('skin') != 'mosaic': im[y, x] = col * tone; continue
        im[y, x] = (joint * 0.136 + col * 0.882) * tone      # (stones and joints are smaller than a dot here: their mean)
    return im
def small(p, im, k): a = im.reshape(p.H, k, p.W, k, 3).mean((1, 3)); return p.put(np.clip(a, 0, 1) ** (1 / 2.2) * 255)
def stones(p, id, post, k=2): return small(p, flat(p, id, post, k), k)
# ---- blossoms, leaves, birds: each petal is shaded like a small rounded leaf: colors from its foot to its tip, darker toward its edge, light from the upper left, thin veins, a dark contour
def sheet(id, n, px=60, far=0.75): J = said(id, 'bits'); return {'bits': (J['W'] / px, J['H'] / px), **{f'p{i}': (3.66 * far, 1.83 * far) for i in range(n)}}      # (the panels themselves with 45 dots a meter: from 15 m on nobody needs more)
def stops(c, t): c = np.array([rgb(v) for v in c]); k = np.clip(t, 0, 1) * (len(c) - 1); i = np.minimum(k.astype(int), max(0, len(c) - 2)); f = (k - i)[..., None]; return c[i] * (1 - f) + c[np.minimum(i + 1, len(c) - 1)] * f
def leaf(im, q, to, k, ink='#2a201c', thick=1.0):      # one petal on the picture im. to: from its meters to dots, k: dots a meter
    from scipy import ndimage as nd
    P = [to(x, y) for x, y in q['o']]; xs, ys = [a for a, _ in P], [b for _, b in P]
    if q.get('flat'): ImageDraw.Draw(im).polygon(P, fill=tuple(int(v) for v in rgb(q['c'][0]))); return
    if q.get('ink'): ImageDraw.Draw(im, 'RGBA').polygon(P, fill=(*(int(v) for v in rgb(q['c'][0])), int(255 * q['ink']))); return
    x0, y0 = max(0, math.floor(min(xs)) - 2), max(0, math.floor(min(ys)) - 2); x1, y1 = min(im.width, math.ceil(max(xs)) + 3), min(im.height, math.ceil(max(ys)) + 3)
    if x1 - x0 < 2 or y1 - y0 < 2: return
    m = Image.new('L', (x1 - x0, y1 - y0), 0); ImageDraw.Draw(m).polygon([(a - x0, b - y0) for a, b in P], fill=255); M = np.asarray(m) > 0; d = nd.distance_transform_edt(M); top = max(1.0, d.max()); Y, X = np.mgrid[y0:y1, x0:x1]; (ax, ay), (bx, by) = to(*q['a'][:2]), to(*q['a'][2:]); L = max(1e-6, math.hypot(bx - ax, by - ay)); ex, ey = (bx - ax) / L, (by - ay) / L; t = ((X - ax) * ex + (Y - ay) * ey) / L; s = (X - ax) * -ey + (Y - ay) * ex; c = stops(q['c'], t); g = nd.gaussian_filter(np.minimum(d, top * 0.7), max(0.6, top * 0.12)); gy, gx = np.gradient(g); e = np.clip(d / (top * 0.55), 0, 1); f = 0.70 + 0.30 * e ** 0.6 - 0.16 * np.clip(gx + gy, -1, 1) * 0.9
    if q.get('wash'):      # watercolor: thin and uneven, paper shining through, the brush running along the piece
        r = np.random.default_rng(int(abs(ax * 3 + ay * 7)) % 99991); h, w = M.shape; N = lambda a, b: np.asarray(Image.fromarray(r.random((max(2, int(h / a) + 2), max(2, int(w / b) + 2))).astype('f4')).resize((w, h), Image.Resampling.BICUBIC)); lo, st = N(k * 0.075, k * 0.075) - 0.5, (N(k * 0.05, k * 0.012) if abs(ey) > abs(ex) else N(k * 0.012, k * 0.05)) - 0.5; v = q['wash']; f = 1 + v * (0.34 * lo + 0.13 * st) - 0.10 * (1 - np.clip(d / (k * 0.012), 0, 1)) + 0.05 * np.clip(-(gx + gy), -1, 1); pale = np.clip(lo * 1.3 + st * 0.5 - 0.36, 0, 0.20)[..., None] * v; c = c + (np.array([246, 240, 226.]) - c) * pale
    n = q.get('vein', 0); u = s / np.maximum(1e-6, np.abs(s) + d)
    if n and top > 3:
        w = np.maximum(0.05, 0.75 / np.maximum(1.0, np.abs(s) + d)); z = np.zeros_like(u)
        for i in range(n): z = np.maximum(z, np.exp(-((u - ((i + 1) / (n + 1) * 2 - 1) * 0.9) / w) ** 2))
        z = z * np.clip(1.15 - 0.55 * t, 0, 1); c = c + (rgb(q.get('veinc') or ink) - c) * (z * 0.42)[..., None]
    if q.get('mid'): c = c + (rgb(q['mid']) - c) * (np.exp(-(s / max(1.2, k * 0.0035)) ** 2) * 0.75)[..., None]
    a = np.asarray(im.crop((x0, y0, x1, y1))).astype(float); a[M] = np.clip(c * f[..., None], 0, 255)[M]; I = Image.fromarray(a.astype('u1')); D = ImageDraw.Draw(I)
    if q.get('kind') == 'dots':
        g = np.random.default_rng(int(abs(ax * 7 + ay)) % 9999); r = max(1.2, k * 0.0052); N = int(M.sum() / (r * r * 7))
        for i in range(N):
            h = i * 2.39996; w = math.sqrt((i + 0.5) / N); cx, cy = (min(xs) + max(xs)) / 2 - x0 + math.cos(h) * w * (max(xs) - min(xs)) * 0.47, (min(ys) + max(ys)) / 2 - y0 + math.sin(h) * w * (max(ys) - min(ys)) * 0.47; v = 0.55 + 0.6 * g.random(); col = tuple(int(min(255, x * v)) for x in rgb(q['dots'])); D.ellipse((cx - r * 0.7, cy - r * 0.7, cx + r * 0.7, cy + r * 0.7), fill=col)
    im.paste(I, (x0, y0))
    if q.get('line') != 0: D = ImageDraw.Draw(im, 'RGBA'); D.line([*P, P[0]], fill=(*(int(v) for v in rgb(q.get('line') or ink)), 225), width=max(1, round(thick * 3)), joint='curve')
def bits(p, id, thick=1.0, ground=None):
    J = said(id, 'bits'); im = Image.new('RGB', (p.W, p.H), (150, 150, 145))
    for b in J['B']:
        k = b['px'] * p.SS; to = lambda x, y, b=b: ((b['X'] + (x - b['x0']) * b['px']) * p.SS, (b['Y'] + b['h'] - (y - b['y0']) * b['px']) * p.SS); c = ground or b.get('bg') or np.mean([rgb(q['c'][len(q['c']) // 2]) for q in b['petals']], 0) * 0.62
        ImageDraw.Draw(im).rectangle((b['X'] * p.SS, b['Y'] * p.SS, (b['X'] + b['w']) * p.SS - 1, (b['Y'] + b['h']) * p.SS - 1), fill=tuple(int(v) for v in (rgb(c) if isinstance(c, str) else c)))
        for q in b['petals']: leaf(im, q, to, k, thick=thick * q.get('thick', 1))
    p.im = im; return p
def cards(p, id, post, k=2): import os; p.sheet = Path(os.environ.get('ARTPICS') or HERE.parents[1] / 'pics') / (id + '_bits.png'); return small(p, flat(p, id, post, k), k)
