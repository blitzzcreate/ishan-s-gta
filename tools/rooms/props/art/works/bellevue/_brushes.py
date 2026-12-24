# What the painted works of Bellevue share (no work of its own): a canvas on which every stroke has hairs, two colors on one brush and thickness that catches the light; petals, leaves, dabs; and the wrap of a cabinet: its four sides and lid painted as one picture that runs round the corners,
# then what the vinyl shows in life (seams, screws, slits, locks, scratches, dirt), then laid on one sheet as _cabinet.js expects it. Loaded with: B = load('_brushes') (see any bel_box_*.py). Everything is painted by code; no photograph is ever read.
import math, random
from contextlib import contextmanager
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage as nd
def rgb(c): return np.array([int(c[i:i + 2], 16) for i in (1, 3, 5)], 'f4') if isinstance(c, str) else np.asarray(c, 'f4')
def mix(a, b, t): return rgb(a) * (1 - t) + rgb(b) * t
def curve(P, n=8, closed=False):
    N = len(P); at = (lambda i: P[i % N]) if closed else (lambda i: P[max(0, min(N - 1, i))]); R = []
    for i in range(N if closed else N - 1):
        a, b, c, d = at(i - 1), at(i), at(i + 1), at(i + 2)
        for k in range(n): t = k / n; R.append(tuple(0.5 * (2 * b[j] + (c[j] - a[j]) * t + (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j]) * t * t + (3 * b[j] - a[j] - 3 * c[j] + d[j]) * t ** 3) for j in (0, 1)))
    return R if closed else R + [tuple(P[-1])]
def ring(x, y, a, b=None, turn=0, n=40, a0=0, a1=360): b = b or a; c, s = math.cos(math.radians(turn)), math.sin(math.radians(turn)); return [(x + a * math.cos(t) * c - b * math.sin(t) * s, y + a * math.cos(t) * s + b * math.sin(t) * c) for t in (math.radians(a0 + (a1 - a0) * i / n) for i in range(n if a1 - a0 >= 360 else n + 1))]
def tile(n=1024, g=256, seed=3):      # smooth noise that repeats, -1..1
    r = np.random.default_rng(seed).random((g, g)).astype('f4'); r = np.pad(r, 2, 'wrap'); z = n // g; im = nd.zoom(r, z, order=3); o = 2 * z; im = im[o:o + n, o:o + n]; im = (im - im.mean()) / (im.std() * 2.2); return np.clip(im, -1.3, 1.3)
TEX = tile()
def step(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


class Pad:      # w x h meters, k dots a meter; ox, oy: where 0, 0 lies
    def __init__(q, w, h, k, seed=1, ox=0.0, oy=0.0): q.w, q.h, q.k, q.ox, q.oy = w, h, k, ox, oy; q.W, q.H = round(w * k), round(h * k); q.a = np.full((q.H, q.W, 3), 200, 'f4'); q.z = np.zeros((q.H, q.W), 'f4'); q.r = random.Random(seed); q.seed = seed; q.M = [(1, 0, ox, 0, 1, oy)]; q.clip = None
    def to(q, x, y): a, b, c, d, e, f = q.M[-1]; return (a * x + b * y + c) * q.k, q.H - (d * x + e * y + f) * q.k
    def scale(q): a, b, _, d, e, _ = q.M[-1]; return math.sqrt(abs(a * e - b * d)) * q.k
    @contextmanager
    def turned(q, x, y, deg=0, scale=1, flip=False, sy=None):
        a, b, c, d, e, f = q.M[-1]; sy = scale if sy is None else sy; co, si = math.cos(math.radians(deg)), math.sin(math.radians(deg)); u, v, m, n = co * scale * (-1 if flip else 1), -si * sy, si * scale * (-1 if flip else 1), co * sy; q.M.append((a * u + b * m, a * v + b * n, a * x + b * y + c, d * u + e * m, d * v + e * n, d * x + e * y + f))
        try: yield q
        finally: q.M.pop()
    def placed(q, px, py, x, y, deg=0, scale=1, flip=False):      # as turned, but so that the point px, py of the drawing comes to lie at x, y
        co, si = math.cos(math.radians(deg)), math.sin(math.radians(deg)); a, b = px * scale * (-1 if flip else 1), py * scale; return q.turned(x - (co * a - si * b), y - (si * a + co * b), deg, scale, flip)
    @contextmanager
    def inside(q, P, soft=0, soften=0):
        old = q.clip; m = q.cover([P], soft); m = nd.gaussian_filter(m, soften * q.scale()) if soften else m; q.clip = m if old is None else m * old
        try: yield q
        finally: q.clip = old
    @contextmanager
    def through(q, m):      # only where a field m (0..1) lets it
        old = q.clip; q.clip = m if old is None else m * old
        try: yield q
        finally: q.clip = old
    def cover(q, Ps, soft=0, holes=()):
        im = Image.new('L', (q.W, q.H), 0); d = ImageDraw.Draw(im)
        for P in Ps: d.polygon([q.to(*p) for p in (curve(P, 8, True) if soft else P)], fill=255)
        for P in holes: d.polygon([q.to(*p) for p in (curve(P, 8, True) if soft else P)], fill=0)
        return np.asarray(im, 'f4') / 255
    def grid(q): y, x = np.mgrid[0:q.H, 0:q.W].astype('f4'); return x / q.k - q.ox, (q.H - y) / q.k - q.oy      # meters of every dot
    def field(q, cell, seed=0, octaves=1, cx=None):      # smooth noise over the whole canvas, -1..1; cell, cx: how large its lumps are, high and wide
        cx = cx or cell; o = np.zeros((q.H, q.W), 'f4'); s = 0
        for i in range(octaves): f = 2 ** i; g = np.random.default_rng(q.seed * 1000 + seed * 17 + i); n = (max(4, int(q.h / cell * f) + 4), max(4, int(q.w / cx * f) + 4)); m = Image.fromarray(g.standard_normal(n).astype('f4')).resize((q.W, q.H), Image.Resampling.BICUBIC); o += np.asarray(m) / f ** 0.9; s += 1 / f ** 1.8
        return np.clip(o / math.sqrt(s) / 1.5, -1.4, 1.4)
    def mottle(q, P, colors, cell, soft=1, contrast=1.0, much=1.0, octaves=2, turn=0, long=1.0, n=8, more=None):      # an area filled with clouds of several colors (fast: only the dots it covers). more(X, Y) -> what is added to the clouds, in meters of the drawing
        Q = curve(P, n, True) if soft else P; XY = [q.to(*p) for p in Q]; xs, ys = [p[0] for p in XY], [p[1] for p in XY]; x0, y0, x1, y1 = max(0, int(min(xs)) - 1), max(0, int(min(ys)) - 1), min(q.W, int(max(xs)) + 2), min(q.H, int(max(ys)) + 2)
        if x1 <= x0 or y1 <= y0: return q
        im = Image.new('L', (x1 - x0, y1 - y0), 0); ImageDraw.Draw(im).polygon([(x - x0, y - y0) for x, y in XY], fill=255); A = np.asarray(im, 'f4') / 255 * much; yy, xx = np.mgrid[y0:y1, x0:x1].astype('f4'); s = q.scale(); co, si = math.cos(math.radians(turn)), -math.sin(math.radians(turn)); al, ac = (xx * co + yy * si) / (s * cell * long) * 4, (-xx * si + yy * co) / (s * cell) * 4; v = sum(nd.map_coordinates(TEX, [ac * 2 ** i + q.r.randrange(1024), al * 2 ** i + q.r.randrange(1024)], order=1, mode='grid-wrap') / 1.8 ** i for i in range(octaves))
        if more: a, b, c, d, e, f = q.M[-1]; X, Y = xx / q.k - c, (q.H - yy) / q.k - f; D = a * e - b * d; v = v + more((e * X - b * Y) / D, (a * Y - d * X) / D)
        v = np.clip(v * 0.5 * contrast + 0.5, 0, 1) * (len(colors) - 1); C = np.array([rgb(c) for c in colors]); col = np.stack([np.interp(v, np.arange(len(colors)), C[:, i]) for i in range(3)], -1).astype('f4'); w = (slice(y0, y1), slice(x0, x1))
        if q.clip is not None: A = A * q.clip[w]
        q.a[w] += (col - q.a[w]) * A[..., None]; return q
    def wash(q, m, c, much=1.0):      # a color (or a picture as large as the canvas) through a field
        m = m if q.clip is None else m * q.clip; m = (np.clip(m, 0, 1) * much)[..., None]; q.a += ((c if isinstance(c, np.ndarray) and c.ndim == 3 else rgb(c)) - q.a) * m; return q
    def fill(q, c): return q.wash(np.ones((q.H, q.W), 'f4'), c)
    def fade(q, stops, turn=90, much=1.0):      # stops [(meters along the way, color), ...]
        X, Y = q.grid(); t = X * math.cos(math.radians(turn)) + Y * math.sin(math.radians(turn)); p = [s[0] for s in stops]; C = np.array([rgb(s[1]) for s in stops]); return q.wash(np.ones((q.H, q.W), 'f4'), np.stack([np.interp(t, p, C[:, i]) for i in range(3)], -1).astype('f4'), much)
    # clouds of several colors that run into each other, their lumps cell (high) x cx (wide) meters
    def cloudy(q, colors, cell, seed=0, cx=None, m=None, much=1.0, octaves=3): v = np.clip(q.field(cell, seed, octaves, cx) * 0.62 + 0.5, 0, 1) * (len(colors) - 1); C = np.array([rgb(c) for c in colors]); return q.wash(np.ones((q.H, q.W), 'f4') if m is None else m, np.stack([np.interp(v, np.arange(len(colors)), C[:, i]) for i in range(3)], -1).astype('f4'), much)
    def soften(q, r, m=None): b = np.stack([nd.gaussian_filter(q.a[..., i], r * q.k) for i in range(3)], -1); q.z *= 0.3; q.a = b if m is None else q.a + (b - q.a) * m[..., None]; return q
    def wet(q, much=0.003, cell=0.02, seed=60): return q.warp(q.field(cell, seed, 2) * much, q.field(cell, seed + 1, 2) * much)      # the hand is not a ruler: every edge a little loose
    # an area with sharp edges; streak: hairs of the brush along `turn`; edge: an outline of `wide`
    def shape(q, P, c, soft=0, edge=None, wide=0.006, holes=(), much=1.0, c2=None, streak=0.0, turn=0, cell=0.006, hair=0.12, grad=None, thick=0.0, n=8):
        Q = curve(P, n, True) if soft else [tuple(p) for p in P]; XY = [q.to(*p) for p in Q]; xs, ys = [p[0] for p in XY], [p[1] for p in XY]; x0, y0, x1, y1 = max(0, int(min(xs)) - 1), max(0, int(min(ys)) - 1), min(q.W, int(max(xs)) + 2), min(q.H, int(max(ys)) + 2)
        if x1 > x0 and y1 > y0 and c is not None:
            im = Image.new('L', (x1 - x0, y1 - y0), 0); d = ImageDraw.Draw(im); d.polygon([(x - x0, y - y0) for x, y in XY], fill=255)
            for h in holes: d.polygon([(x - x0, y - y0) for x, y in (q.to(*p) for p in (curve(h, n, True) if soft else h))], fill=0)
            A = np.asarray(im, 'f4') / 255 * much; q._put(A, x0, y0, x1, y1, c, c2, streak, turn, cell, hair, grad, thick)
        if edge is not None: q.line(Q + [Q[0]], wide, edge, soft=0)
        return q
    def _put(q, A, x0, y0, x1, y1, c, c2, streak, turn, cell, hair, grad, thick):
        w = (slice(y0, y1), slice(x0, x1)); col = np.broadcast_to(rgb(c), (y1 - y0, x1 - x0, 3)); s = q.scale(); n1 = None
        if c2 is not None or streak or thick:
            yy, xx = np.mgrid[y0:y1, x0:x1].astype('f4'); co, si = math.cos(math.radians(turn)), -math.sin(math.radians(turn)); al, ac = xx * co + yy * si, -xx * si + yy * co; o1, o2 = q.r.randrange(1024), q.r.randrange(1024); n1 = TEX[(ac / (cell * s) * 4 + o1).astype(int) & 1023, (al / (hair * s) * 4 + o2).astype(int) & 1023]
        if grad is not None: yy, xx = np.mgrid[y0:y1, x0:x1].astype('f4'); g0, g1, cc = grad; a, b = q.to(*g0), q.to(*g1); t = np.clip(((xx - a[0]) * (b[0] - a[0]) + (yy - a[1]) * (b[1] - a[1])) / max(1e-6, (b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2), 0, 1)[..., None]; col = col * (1 - t) + rgb(cc) * t
        if c2 is not None: m = step(-0.15, 0.55, n1)[..., None]; col = col * (1 - m) + rgb(c2) * m
        if streak: col = col * (1 + streak * n1[..., None])
        if q.clip is not None: A = A * q.clip[w]
        q.a[w] += (col - q.a[w]) * A[..., None]
        if thick: q.z[w] = q.z[w] * (1 - A * 0.8) + A * thick * (0.8 + 0.5 * n1)
    # one stroke of a brush along P (meters). W: how wide (a number, a list from its start to its end, or f(t)); c: a color or [(t, color), ...] along the way; c2: a second color on the same brush; streak: how unlike its hairs are; dry: runs dry; ends: round | flat | torn; thick: how much paint; shade: one side darker, the other lighter
    def ribbon(q, P, W, c, c2=None, streak=0.10, cell=0.005, hair=0.12, dry=0.0, ends='round', much=1.0, thick=0.0, soft=1, n=6, shade=0.0, at=0.2, sharp=0.5):
        Q = curve(P, n) if soft and len(P) > 2 else [tuple(p) for p in P]; XY = np.array([q.to(*p) for p in Q], 'f4'); s = q.scale(); m = len(XY); run = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(XY, axis=0).T))]); T = float(run[-1])
        if T < 0.5: return q
        tt = run / T; hw = (np.array([W(float(v)) for v in tt]) if callable(W) else np.interp(tt, np.linspace(0, 1, len(W)), W) if isinstance(W, (list, tuple)) else np.full(m, W)) * s / 2; R = float(hw.max()) + 2; x0, y0, x1, y1 = max(0, int(XY[:, 0].min() - R)), max(0, int(XY[:, 1].min() - R)), min(q.W, int(XY[:, 0].max() + R) + 1), min(q.H, int(XY[:, 1].max() + R) + 1)
        if x1 - x0 < 1 or y1 - y0 < 1: return q
        h, w = y1 - y0, x1 - x0; D, S, U, E = np.full((h, w), 1e9, 'f4'), np.zeros((h, w), 'f4'), np.zeros((h, w), 'f4'), np.zeros((h, w), 'f4')
        for i in range(m - 1):
            ax, ay, bx, by = float(XY[i, 0]) - x0, float(XY[i, 1]) - y0, float(XY[i + 1, 0]) - x0, float(XY[i + 1, 1]) - y0; r = max(hw[i], hw[i + 1]) + 2; u0, v0, u1, v1 = max(0, int(min(ax, bx) - r)), max(0, int(min(ay, by) - r)), min(w, int(max(ax, bx) + r) + 1), min(h, int(max(ay, by) + r) + 1)
            if u1 <= u0 or v1 <= v0: continue
            px, py = np.arange(u0, u1, dtype='f4')[None, :] + 0.5 - ax, np.arange(v0, v1, dtype='f4')[:, None] + 0.5 - ay; dx, dy = bx - ax, by - ay; l2 = dx * dx + dy * dy
            if l2 < 1e-6: continue
            tr = (px * dx + py * dy) / l2; tc = np.clip(tr, 0, 1); ex, ey = px - tc * dx, py - tc * dy; d = np.sqrt(ex * ex + ey * ey); v = (slice(v0, v1), slice(u0, u1)); k = d < D[v]
            if not k.any(): continue
            D[v] = np.where(k, d, D[v]); S[v] = np.where(k, tt[i] + (tt[i + 1] - tt[i]) * tc, S[v]); U[v] = np.where(k, np.where(dx * py - dy * px >= 0, d, -d), U[v]); E[v] = np.where(k, np.where((tr < 0) & (i == 0), -tr, np.where((tr > 1) & (i == m - 2), tr - 1, 0)) * math.sqrt(l2), E[v])
        half = np.interp(S.ravel(), tt, hw).reshape(h, w).astype('f4'); o1, o2 = q.r.randrange(1024), q.r.randrange(1024); iu, iv = U / (cell * s) * 4 + o1, S * T / (hair * s) * 4 + o2; n1 = TEX[iu.astype(int) & 1023, iv.astype(int) & 1023]
        A = np.clip(half - D + 0.5, 0, 1)
        if ends != 'round': A = A * np.clip(1.5 - E - (0 if ends == 'flat' else 0), 0, 1)
        if ends == 'torn': lim = 0.10 + 0.10 * TEX[(U / (cell * s) * 4 + o2).astype(int) & 1023, o1]; A = A * np.clip(np.minimum(S / np.maximum(0.004, lim * 0.6), (1 - S) / np.maximum(0.004, lim)), 0, 1) ** 2
        if dry: n2 = TEX[(U / (cell * 0.8 * s) * 4 + o2).astype(int) & 1023, (S * T / (hair * 0.7 * s) * 4 + o1).astype(int) & 1023]; A = A * step(-0.10, 0.25, n2 + 1.15 - dry * (0.55 + 1.3 * S))
        if isinstance(c, list): p = [v[0] for v in c]; C = np.array([rgb(v[1]) for v in c]); col = np.stack([np.interp(S.ravel(), p, C[:, i]).reshape(h, w) for i in range(3)], -1).astype('f4')
        else: col = np.broadcast_to(rgb(c), (h, w, 3))
        if c2 is not None: k = step(at - sharp / 2, at + sharp / 2, n1)[..., None]; col = col * (1 - k) + rgb(c2) * k
        g = 1 + streak * n1 + (shade * U / np.maximum(half, 1) if shade else 0); col = col * g[..., None]; A = A * much; v = (slice(y0, y1), slice(x0, x1))
        if q.clip is not None: A = A * q.clip[v]
        q.a[v] += (col - q.a[v]) * A[..., None]
        if thick: e = np.abs(U) / np.maximum(half, 1); q.z[v] = q.z[v] * (1 - A * 0.85) + A * thick * (0.75 + 0.45 * n1 + 0.5 * e ** 6)
        return q
    def line(q, P, wide, c, soft=1, much=1.0, thin=0): return q.ribbon(P, (lambda t: (wide if not isinstance(wide, (list, tuple)) else wide[0] + (wide[1] - wide[0]) * t) * max(0.12, math.sin(math.pi * min(1, max(0, t)))) ** 0.6) if thin else wide, c, streak=0, soft=soft, much=much)
    def disk(q, x, y, r, c, b=None, turn=0, **o): return q.shape(ring(x, y, r, b, turn), c, **o)
    def dab(q, x, y, turn, long, wide, c, bend=0.0, **o): co, si = math.cos(math.radians(turn)), math.sin(math.radians(turn)); P = [(x - co * long / 2, y - si * long / 2), (x - si * bend * long, y + co * bend * long), (x + co * long / 2, y + si * long / 2)]; o.setdefault('ends', 'torn'); o.setdefault('n', 3); return q.ribbon(P, wide, c, **o)
    # a petal from its base to its tip: tip 0 pointed .. 1 blunt; broad: where it is widest (0..1)
    def petal(q, x, y, turn, long, wide, c, tip=0.3, broad=0.6, bend=0.0, foot=0.25, **o):
        co, si = math.cos(math.radians(turn)), math.sin(math.radians(turn)); L = lambda t, b: (x + co * long * t - si * b * long, y + si * long * t + co * b * long); e = math.log(0.5) / math.log(broad); f = lambda t: wide * max(foot * (1 - t) ** 2, math.sin(math.pi * min(1, max(0, t)) ** e) ** (0.75 - 0.35 * tip)) if t < 0.995 else wide * 0.25 * tip; o.setdefault('n', 5); return q.ribbon([L(0, 0), L(0.35, bend * 0.7), L(0.7, bend), L(1, bend * 0.4)], f, c, **o)
    def warp(q, dx, dy, mask=None):      # pushes the wet paint about by two fields (meters)
        y, x = np.mgrid[0:q.H, 0:q.W].astype('f4'); s = q.k; X, Y = x + dx * s, y + dy * s; b = np.stack([nd.map_coordinates(q.a[..., i], [Y, X], order=1, mode='nearest') for i in range(3)], -1); q.a = b if mask is None else q.a + (b - q.a) * mask[..., None]; return q
    def relief(q, much=1.0, soft=1.2, turn=125, z=None):      # light on thick paint, from the upper left
        z = nd.gaussian_filter(q.z if z is None else z, soft * q.k / 660); gy, gx = np.gradient(z); L = (gx * -math.cos(math.radians(turn)) + gy * math.sin(math.radians(turn))) * much * -1; L = np.clip(L, -0.45, 0.6)[..., None]; q.a = q.a * (1 + np.minimum(L, 0)) + (255 - q.a) * np.maximum(L, 0) * 0.55 + q.a * np.maximum(L, 0) * 0.6; return q
    def tone(q, m, much): q.a *= 1 + much * m[..., None]; return q


# ------------------------------------------------------------------------- the wrap of a cabinet. x: -d..0 its left side, 0..w its front, w..w+d its right side, w+d..2w+d its back (and then its left side again); y: 0..h, above that the lid (0..w wide, h..h+d)
F, G, Q = 0.50, 0.012, 0.6      # sides and back, the gap between them, the lid: how much smaller they lie on the sheet than the front
BIG, LITTLE = (1.15, 0.68, 1.65), (0.65, 0.55, 1.35)
def sheet_size(k): w, d, h = k; return (w + G + 2 * (d * F + G) + w * F, h)
class Wrap(Pad):
    def __init__(q, kind, k=500, seed=1): w, d, h = kind; q.kind = kind; q.big = w > 1; Pad.__init__(q, 2 * w + 2 * d + 0.08, h + d + 0.04, k, seed, d + 0.04, 0.02)
    # what every cabinet has: the shadow under its hood, the edges of its doors, slits, a lock, screws; then years in the street
    def hardware(q, seam='#0c0d10', years=1.0, side='left', turned=False):      # turned: the doors of the large one look to the back, its front is plain; side: where the slits of the small one are (None: none)
        w, d, h = q.kind; r = q.r; lid = 0.15 if q.big else 0.04; X, Y = q.grid(); body = (Y < h - lid) & (Y > -1)
        def edge(P, wide=0.005, much=0.6, lit=0.35): q.line(P, wide, seam, soft=0, much=much); q.line([(x + 0.004, y - 0.004) for x, y in P], wide * 0.7, '#ffffff', soft=0, much=lit * 0.6)
        def rect(x0, y0, x1, y1, **o): edge([(x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0)], **o)
        q.tone(np.exp(-np.maximum(0, h - lid - Y) / (0.022 if q.big else 0.014)) * body, -0.42)                    # under the hood
        if q.big:
            for a, b in ((0, w), (-d, 0), (w, w + d), (w + d, 2 * w + d)): q.line([(a, h - lid), (b, h - lid)], 0.008, '#101114', soft=0, much=0.75)
            for o, door in ((0, not turned), (w + d, turned)):      # the front and the back: one with door, small police door, locks and slits, the other plain but for a seam above the foot
                q.tone(np.exp(-np.abs(Y - 0.198) / 0.008) * (X > o) * (X < o + w), -0.38 if door else -0.24); [q._screw(o + x, y) for x, y in ((0.030, 0.05), (1.12, 0.05), (0.030, 0.165), (1.12, 0.165))]
                if not door: rect(o + 0.03, 0.212, o + w - 0.03, 1.47, wide=0.004, much=0.16, lit=0.20) if o else None; continue
                rect(o + 0.010, 0.212, o + 1.140, 1.473, wide=0.004, much=0.35, lit=0.25); rect(o + 0.388, 1.118, o + 0.782, 1.322, wide=0.004, much=0.30, lit=0.30); q.tone(np.exp(-np.maximum(0, 1.115 - Y) / 0.010) * (Y < 1.115) * (X > o + 0.385) * (X < o + 0.785), -0.28); [q._slits(o + x, 0.330, 0.090, 0.260, 11) for x in (0.415, 0.545, 0.675)]; q._lock(o + 0.155, 0.842, 0.0125); q._lock(o + 0.440, 1.205, 0.009, 1)
            for a, b in ((-d, 0), (w, w + d)): q._slits(a + 0.20, 1.355, 0.28, 0.07, 3) if a > 0 else None; [q._screw(x, y) for x in (a + 0.03, b - 0.03) for y in (0.06, 0.75, 1.44)]
        else:
            q.line([(-d, h - lid), (2 * w + d, h - lid)], 0.006, '#101114', soft=0, much=0.7); rect(0.033, 0.078, 0.639, 1.232, wide=0.004, much=0.38, lit=0.28); q._lock(0.465, 0.832, 0.0115); q.tone(np.exp(-np.abs(X - 0.028) / 0.005) * (X > 0) * (Y < 1.24) * (Y > 0.07), -0.16); a = -d if side == 'left' else w; u = a + (0.375 if side == 'left' else 0.055); side and q._slits(u + 0.018, 1.012, 0.084, 0.178, 4, deep=0.5); [q._screw(x, y) for x in (0.012, w - 0.004) for y in (0.05, 1.27)]; a = w + d; rect(a + 0.03, 0.08, a + w - 0.03, 1.24, wide=0.004, much=0.30, lit=0.2)
        q.years(years)
    def _slits(q, x, y, wide, high, n, deep=0.24):      # slits for air: every one a little hood that is light above and dark below
        X, Y = q.grid(); t = (Y - y) / high * n; f = t - np.floor(t); m = (X > x) & (X < x + wide) & (t > 0) & (t < n); e = np.clip(np.minimum(X - x, x + wide - X) / 0.006, 0, 1); q.tone(m * e * (np.where(f < 0.30, -deep, 0) + np.where((f > 0.62) & (f < 0.95), deep * 0.5, 0)), 1.0)
    def _lock(q, x, y, r, plain=0): q.disk(x + r * 0.15, y - r * 0.25, r * 1.25, '#15161a', much=0.45); q.disk(x, y, r, '#b9bbb8' if not plain else '#8c8e8d', much=1.0 if not plain else 0.45); q.disk(x - r * 0.2, y + r * 0.25, r * 0.6, '#e6e7e4', much=0.6 if not plain else 0.25); not plain and q.line([(x - r * 0.45, y - r * 0.2), (x + r * 0.45, y + r * 0.2)], r * 0.32, '#2a2b2d', soft=0)
    def _screw(q, x, y): q.disk(x + 0.001, y - 0.002, 0.0062, '#101114', much=0.35); q.disk(x, y, 0.0048, '#ffffff', much=0.22)
    def years(q, much=1.0):      # film that has stood outside for four years: a little paler where the sun lies on it, seams of the film, small bubbles, scratches down to the white, dust and splashes at the foot, streaks under the hood
        w, d, h = q.kind; r = q.r; X, Y = q.grid(); g = q.a.mean(2, keepdims=True); n = q.field(0.5, 71, 2); q.a += (g - q.a) * (0.05 * much * (0.6 + 0.4 * n))[..., None]; lid = Y > h - (0.15 if q.big else 0.04); up = Y > h; q.a += (rgb('#cfd2d2') - q.a) * (up * 0.16 * much * (0.7 + 0.3 * n))[..., None]
        for x in ([-0.02, w + d * 0.5, w + d + 0.6 * w] if q.big else [w + d * 0.6]): q.line([(x, 0), (x + 0.003, h)], 0.0022, '#111318', soft=0, much=0.28 * much); q.line([(x + 0.0025, 0), (x + 0.0055, h)], 0.0018, '#ffffff', soft=0, much=0.18 * much)                    # where two widths of the film meet
        for _ in range(int((26 if q.big else 13) * much)): x, y = r.uniform(-d, 2 * w + d), r.uniform(0.02, h) ** 1.0; l = r.uniform(0.01, 0.09) * (1 if r.random() < 0.85 else 2.2); a = r.gauss(8, 40); q.ribbon([(x, y), (x + l * math.cos(math.radians(a)), y + l * math.sin(math.radians(a)))], r.uniform(0.0012, 0.0024), r.choice(['#e9ebe9', '#dfe2e2', '#8d9294']), streak=0.1, dry=0.5, much=r.uniform(0.35, 0.8), soft=0)
        for _ in range(int((9 if q.big else 5) * much)): x, y = r.choice([0, w, w + d, -d, 2 * w + d]) + r.gauss(0, 0.004), r.uniform(0.03, h); q.disk(x, y, r.uniform(0.002, 0.006), r.choice(['#dcdedd', '#b9bdbd', '#3b3e40']), b=r.uniform(0.004, 0.014), much=0.8)      # chipped corners
        s = q.field(0.9, 72, 1, 0.035); q.a *= (1 - 0.12 * much * np.clip(s - 0.45, 0, 1) * np.exp(-np.maximum(0, h - 0.15 - Y) / 0.5) * (Y < h - 0.04))[..., None]; f = np.exp(-np.maximum(0, Y) / 0.055) * (0.55 + 0.45 * q.field(0.05, 73, 2)); q.a += (rgb('#8d867a') - q.a) * (np.clip(f, 0, 1) * 0.55 * much)[..., None]; f = np.exp(-np.maximum(0, Y) / 0.22) * np.clip(q.field(0.012, 74, 2) - 0.45, 0, 1); q.a += (rgb('#7d776c') - q.a) * (np.clip(f * 1.1, 0, 1) * 0.55 * much)[..., None]
    # all sides onto one sheet p (paint.py). deep, pure: darker and stronger than it shall look, for the sun outside takes a good part of it
    def lay(q, p, soft=1.0, deep=1.25, pure=1.0):
        w, d, h = q.kind; S = p.px * p.SS; a = 255 * (np.clip(q.a, 0, 255) / 255) ** deep; g = a.mean(2, keepdims=True); a = np.clip(g + (a - g) * pure, 0, 255).astype('u1'); m = a[::8, ::8].reshape(-1, 3).mean(0); out = Image.new('RGB', (p.W, p.H), tuple(int(v) for v in m)); im = Image.fromarray(a); x1 = w + G; e = G / 2
        def put(x0, y0, wide, high, sx, sy, f, l=e, r=e, b=e, t=e, soft=1.6):      # part x0.., y0.. of the wrap (wide x high) to sx, sy on the sheet, f as large, with a rim that runs on
            X0, Y0, X1, Y1 = x0 - l / f, y0 - b / f, x0 + wide + r / f, y0 + high + t / f; box = ((X0 + q.ox) * q.k, q.H - (Y1 + q.oy) * q.k, (X1 + q.ox) * q.k, q.H - (Y0 + q.oy) * q.k); px = [round((sx - l) * S), round(p.H - (sy + high * f + t) * S), round((sx + wide * f + r) * S), round(p.H - (sy - b) * S)]; out.paste(im.resize((px[2] - px[0], px[3] - px[1]), Image.Resampling.LANCZOS, box=(max(0, box[0]), max(0, box[1]), min(q.W, box[2]), min(q.H, box[3]))).filter(ImageFilter.GaussianBlur(soft * p.SS / 3)), (px[0], px[1]))
        put(0, h, w, d, x1, h * F + G, Q, l=e, b=e); put(-d, 0, d, h, x1, 0, F, b=0); put(w, 0, d, h, x1 + d * F + G, 0, F, b=0); put(w + d, 0, w, h, x1 + 2 * (d * F + G), 0, F, r=0, b=0); put(0, 0, w, h, 0, 0, 1, l=0, b=0, t=0, soft=soft)
        p.im = out
