# shows.py [name ...]: what small dear things lie, hang and stand on in a store, with the things on it: trays of rings, busts with necklaces, bars of bracelets, watches on cushions, earrings on cards; and rows of glasses for the
# walls behind those one can take in hand. Every metal is white and dyed copy by copy (slot tint: gold '#e6b860', rose '#dfa58c', silver '#d9dcdf'), what it lies on is slot cloth. They are seen through glass or from two steps away and
# stand there by the hundred: 100 to 1,600 triangles each, no picture of their own, only the sides one can see.
import json, random
from plib import *
TAU = 2 * math.pi
def metal(p, r=0.16): return p.paint('#ffffff', r, 1.0, slot='tint', name='dyed')
def steel(p, r=0.20): return p.paint('#d6d9dc', r, 1.0, name='white_metal')
def stone(p, c='#f3f7ff', r=0.04):      # (cut stones are small mirrors that look many ways: that is what sparkles. The page knows them by their sort)
    m = p.paint(c, r, 1.0, name='stone'); m['room'] = json.dumps({**json.loads(m['room']), 'sort': 'gem'}); return m
def pearl(p): return p.paint('#efe7dc', 0.20, 0.0, coat=0.9, name='pearl')
def pad(p, tint='#f0ebe1', lib='plush'): return p.mat(lib, tint=tint, slot='cloth')
def frame_(up):      # three directions, the third along `up`
    w = Vector(up).normalized(); u = w.cross(Vector((0, 1, 0))); u = u.normalized() if u.length > 1e-3 else Vector((1, 0, 0)); return u, w.cross(u), w


def gem_(p, at, r, m, up=(0, 0, 1), n=6, deep=0.0, turn=0.0, k=1.0):      # a cut stone: a flat top and n slanting sides; deep: its point below, where one sees it from the side; k: how much longer than wide
    u, v, w = frame_(up); c = Vector(at); q = lambda a, s, h: c + u * (math.cos(a) * r * s * k) + v * (math.sin(a) * r * s) + w * (h * r); A = [turn + TAU * i / n for i in range(n)]; V = [q(a, 0.60, 0.36) for a in A] + [q(a, 1.0, 0.0) for a in A]; F = [tuple(range(n))] + [(n + i, n + (i + 1) % n, (i + 1) % n, i) for i in range(n)]
    if deep: V.append(c - w * (deep * r)); F += [(n + (i + 1) % n, n + i, 2 * n) for i in range(n)]
    return p.add('gem', V, F, m)


def hoop_(p, at, R, r, m, axis=(0, 1, 0), a0=0.0, a1=360.0, n=14, k=4, flat=1.0, squash=1.0):      # a ring round `axis`, or a piece of one (0 degrees: to the right, 90: up); flat: how much wider along the axis than it is thick; squash: its height to its width
    w = Vector(axis).normalized(); up = Vector((0, 0, 1)); up = up - w * up.dot(w); up = up.normalized() if up.length > 1e-3 else Vector((0, 1, 0)); u = up.cross(w); u = -u if u.dot(Vector((1, 0.001, 0))) < 0 else u; full = a1 - a0 >= 359.9; m_ = n if full else n + 1; V = []; c = Vector(at)
    for i in range(m_):
        a = (a0 + (a1 - a0) * i / n) * D2R; e = u * math.cos(a) + up * math.sin(a) * squash; o = (u * math.cos(a) * squash + up * math.sin(a)).normalized()
        for j in range(k): b = TAU * (j + 0.5) / k; V.append(c + e * R + o * (math.cos(b) * r) + w * (math.sin(b) * r * flat))
    F = [(i * k + j, i * k + (j + 1) % k, ((i + 1) % m_) * k + (j + 1) % k, ((i + 1) % m_) * k + j) for i in range(n) for j in range(k)]; o = p.add('ring', V, F, m, uv=False); o.data.update()
    f = o.data.polygons[0]; h = (a0 + (a1 - a0) * 0.5 / n) * D2R; mid = c + (u * math.cos(h) + up * math.sin(h) * squash) * R
    if (Vector(f.center) - mid).dot(f.normal) < 0: o.data.flip_normals()
    return p.smooth(o, 70)


def ball_(p, at, r, m, n=6, k=4): return p.lathe('ball', [[0.0, -r]] + [[r * math.cos(b), r * math.sin(b)] for b in (math.pi * (j / k - 0.5) for j in range(1, k))] + [[0.0, r]], m, at=at, n=n, angle=80)


def ring_(p, at, m, g, kind=0, R=0.0088, a0=-28, a1=208, n=10):      # one ring standing upright, its stone on top; its foot is in the cushion. kind: 0 one stone, 1 a band, 2 a row of stones, 3 a stone with two beside it, 4 a halo, 5 a wide band
    x, y, z = at; w = (0.0010, 0.0014, 0.0012, 0.0010, 0.0009, 0.0011)[kind]; hoop_(p, at, R, w, m, a0=a0, a1=a1, n=n, k=4, flat=(1, 1.6, 1.5, 1, 1, 3.4)[kind])
    if kind == 0: p.lathe('set', [[0.0008, -0.0006], [0.0024, 0.0022]], m, at=(x, y, z + R), n=8, angle=80); gem_(p, (x, y, z + R + 0.0024), 0.0033, g, n=8)
    if kind == 2: [gem_(p, (x + math.cos(a) * (R + w), y, z + math.sin(a) * (R + w)), 0.0014, g, (math.cos(a), 0, math.sin(a)), n=4, turn=0.785) for a in (D2R * v for v in (48, 69, 90, 111, 132))]
    if kind == 3: gem_(p, (x, y, z + R + 0.0018), 0.0030, g, n=6); [gem_(p, (x + s * 0.0048, y, z + R + 0.0002), 0.0017, g, (s * 0.5, 0, 1), n=5) for s in (-1, 1)]
    if kind == 4: p.lathe('halo', [[0.0014, -0.0004], [0.0048, 0.0014], [0.0040, 0.0022]], g, at=(x, y, z + R), n=10, angle=20); gem_(p, (x, y, z + R + 0.0022), 0.0030, g, n=8)


# ----------------------------------------------------------------------------- rings
def tray_(p, w, d, h, rows, m, rim=0.006):      # a flat tray with soft rolls lying in it side by side; between two of them stand the rings
    p.slab('tray', w, d, h * 0.45, p.paint('#efe9de', 0.6, slot='panel', name='tray'), r=0.004, n=2, bevel=0.0015, seg=1); y0, step = -d / 2 + rim, (d - 2 * rim) / (rows + 1); V, F = [], []; k = 5
    for i in range(rows + 1):
        b = len(V)
        for x in (-w / 2 + rim, w / 2 - rim): V += [(x, y0 + step * (i + 0.5) - math.cos(math.pi * j / k) * step * 0.49, h * 0.45 + math.sin(math.pi * j / k) * h * 0.62) for j in range(k + 1)]
        F += [(b + j, b + k + 1 + j, b + k + 2 + j, b + j + 1) for j in range(k)] + [tuple(b + j for j in range(k + 1)), tuple(b + k + 1 + j for j in reversed(range(k + 1)))]
    o = p.add('rolls', V, F, m); p.smooth(o, 60); return [y0 + step * (i + 1) for i in range(rows)]


def show_rings(n, cols=6, rows=3, kinds=(0, 4, 3, 0, 2, 0, 4, 0, 5, 3, 0, 2, 0, 4, 1, 0, 3, 2)):
    p = P(n); m, g = metal(p), stone(p); w = 0.026 * cols + 0.022
    for r, y in enumerate(tray_(p, w, 0.028 * rows + 0.032, 0.020, rows, pad(p))): [ring_(p, ((c - (cols - 1) / 2) * 0.026, y, 0.0165), m, g, kinds[(r * cols + c) % len(kinds)]) for c in range(cols)]
    p.save('tray with rings', solid=None, at='table')
def show_bands(n): show_rings(n, 7, 3, (1, 5, 1, 2, 1, 5, 2, 5, 1, 2))      # wedding rings


def show_ringline(n):      # five rings in a slanting soft block
    p = P(n); m, g = metal(p), stone(p); V = [(x, y, z) for x in (-0.088, 0.088) for y, z in ((-0.026, 0), (0.026, 0), (0.026, 0.046), (0.012, 0.046), (-0.026, 0.014))]; o = p.outward(p.add('block', V, [(0, 1, 2, 3, 4), (9, 8, 7, 6, 5)] + [(i, (i + 1) % 5, (i + 1) % 5 + 5, i + 5) for i in range(5)], pad(p), uv=False)); p.bevel(o, 0.003, 2); p.grain(o, 'x')
    for i, k in enumerate((4, 0, 2, 0, 3)): ring_(p, (-0.066 + i * 0.033, -0.004, 0.0335), m, g, k, a0=-20, a1=200, n=12)
    p.save('five rings in a slanting block', solid=None, at='table')


def show_one_(n, kind, what):
    p = P(n); m, g = metal(p), stone(p); p.slab('pad', 0.040, 0.034, 0.013, pad(p), r=0.006, n=3, bevel=0.003); ring_(p, (0, 0, 0.0195), m, g, kind, a0=-50, a1=230, n=16); p.save(what, solid=None, at='table')
def show_ring(n): show_one_(n, 1, 'plain band on a small pad')
def show_ring_gem(n): show_one_(n, 0, 'ring with one stone on a small pad')
def show_ring_halo(n): show_one_(n, 4, 'ring with a halo on a small pad')


def show_cones(n):
    p = P(n); m, g, c = metal(p), stone(p), pad(p)
    for x, y, h, k in ((-0.040, 0.004, 0.074, 0), (0.002, -0.012, 0.056, 5), (0.044, 0.006, 0.088, 4)):
        p.lathe('cone', [[0.0165, 0.0], [0.0165, 0.004], [0.0062, h - 0.004], [0.0030, h], [0.0, h]], c, at=(x, y, 0), n=12, angle=60); z = h * 0.60; r = 0.0165 - 0.0103 * (z - 0.004) / (h - 0.008) + 0.0010; hoop_(p, (x, y, z), r, 0.0011 if k != 5 else 0.0013, m, axis=(0.10, -0.16, 1), n=14, k=4, flat=1 if k != 5 else 2.6)
        if k != 5: gem_(p, (x + 0.002, y - r - 0.0018, z + 0.0005), 0.0034, g, (0, -1, 0.1), n=8)
    p.save('three ring cones', solid=None, at='table')


def show_box(n):      # a small box, open, with a ring in it
    p = P(n); b, s = p.mat('leather', tint='#26313c', slot='panel', rough=0.9), p.mat('silk', tint='#f4efe6'); m, g = metal(p), stone(p); p.slab('box', 0.058, 0.058, 0.030, b, r=0.005, n=3, bevel=0.002); p.slab('bed', 0.050, 0.050, 0.007, s, r=0.005, n=2, bevel=0.003, seg=1, at=(0, 0, 0.0285))
    a = p.slab('lid', 0.058, 0.058, 0.022, b, r=0.005, n=3, bevel=0.002, at=(0, -0.029, 0)); c = p.slab('sky', 0.050, 0.050, 0.004, s, r=0.005, n=2, bevel=0.0015, seg=1, at=(0, -0.029, 0.0205)); p.move([a, c], rx=-104); p.move([a, c], y=0.031, z=0.030); ring_(p, (0, 0, 0.041), m, g, 0, a0=-40, a1=220, n=14); p.save('open ring box', solid=None, at='table')


# ----------------------------------------------------------------------------- at the neck
WIDE = [(0.0, 0.094, 0.030, 0.0), (0.12, 0.100, 0.040, -0.004), (0.30, 0.098, 0.045, -0.002), (0.45, 0.080, 0.044, 0.006), (0.58, 0.056, 0.040, 0.015), (0.70, 0.046, 0.038, 0.021), (0.85, 0.043, 0.037, 0.026), (1.0, 0.045, 0.039, 0.030)]      # how high, half as wide, how deep, how far back
def body_(v, t, H, out=0.0): q = [float(np.interp(v, [w[0] for w in WIDE], [w[i] for w in WIDE])) for i in (1, 2, 3)]; k = H / 0.26; return Vector(((q[0] * k + out) * math.cos(t), q[2] * k - (q[1] * k + out) * math.sin(t), v * H))
def bust_(p, H=0.26, n=12):
    V = []; m = len(WIDE)
    for w in WIDE: V += [body_(w[0], math.pi * i / n, H) for i in range(n + 1)]
    F = [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(m - 1) for i in range(n)] + [(j * (n + 1) + n, j * (n + 1), (j + 1) * (n + 1), (j + 1) * (n + 1) + n) for j in range(m - 1)] + [tuple((m - 1) * (n + 1) + i for i in range(n + 1)), tuple(reversed(range(n + 1)))]
    o = p.outward(p.add('bust', V, F, pad(p), uv=False)); p.wrap(o); return p.smooth(o, 60)
def fall_(H, top, low, n, out=0.0016, side=0.05): return [body_(top + (low - top) * math.sin(math.pi * s) ** 0.62, math.pi * (side + (1 - 2 * side) * s), H, out) for s in (i / n for i in range(n + 1))]      # how a chain lies on it: round the neck, and down to `low` in front
def chain_(p, pts, r, m, k=3): return p.pipe('chain', pts, r, m, k, res=1)
def drop_(p, at, m, g, kind=0):      # what hangs from it. 0 a stone, 1 a disc, 2 a bar, 3 a blue tear, 5 a pearl
    x, y, z = at; hoop_(p, (x, y - 0.0010, z - 0.0026), 0.0020, 0.0005, m, axis=(0, 1, 0), n=6, k=3)
    if kind == 0: o = p.lathe('set', [[0.0050, 0.0], [0.0050, 0.0016], [0.0, 0.0016]], m, n=10, angle=30); p.move(o, rx=90); p.move(o, x=x, y=y, z=z - 0.0094); gem_(p, (x, y - 0.0018, z - 0.0094), 0.0044, g, (0, -1, 0.12), n=8)
    if kind == 1: o = p.disk('disc', 0.0085, 0.0012, m, n=14, bevel=0); p.move(o, rx=90); p.move(o, x=x, y=y - 0.0006, z=z - 0.0128)
    if kind == 2: p.box('bar', x - 0.0016, y - 0.0024, z - 0.030, x + 0.0016, y - 0.0004, z - 0.0044, m, 0.0005, 1)
    if kind == 3: gem_(p, (x, y - 0.0016, z - 0.0125), 0.0058, stone(p, '#2f58c4'), (0, -1, 0.1), n=8, k=0.72); hoop_(p, (x, y - 0.0012, z - 0.0125), 0.0064, 0.0008, m, axis=(0, 1, 0), n=10, k=3)
    if kind == 5: ball_(p, (x, y - 0.002, z - 0.0100), 0.0056, pearl(p), 10, 6)


def show_bust(n, H=0.26, kind=0, low=0.30):
    p = P(n); m, g = metal(p), stone(p); bust_(p, H); L = fall_(H, 0.80, low, 22); chain_(p, L, 0.0008, m); c = L[11]; drop_(p, (c.x, c.y - 0.0004, c.z), m, g, kind); p.save('bust with a pendant', solid=None, at='table')
def show_bust_tear(n): show_bust(n, 0.26, 3, 0.36)
def show_bust_layers(n):      # three chains one over the other
    p = P(n); m, g = metal(p), stone(p); bust_(p, 0.26)
    for low, r, k in ((0.56, 0.0011, None), (0.42, 0.0007, 1), (0.22, 0.0008, 2)):
        L = fall_(0.26, 0.82, low, 20, 0.0016 + r); chain_(p, L, r, m)
        if k is not None: drop_(p, tuple(L[10] + Vector((0, -0.0004, 0))), m, g, k)
    p.save('bust with three chains', solid=None, at='table')
def show_bust_stones(n, pearls=False):      # a row of stones all round, larger toward the middle
    p = P(n); m, g = metal(p), pearl(p) if pearls else stone(p); bust_(p, 0.26); N = 27; L = fall_(0.26, 0.80, 0.44, 200, 0.003, 0.04); s = np.concatenate([[0], np.cumsum([(b - a).length for a, b in zip(L, L[1:])])])
    if not pearls: chain_(p, L[::12], 0.0012, m)
    for i in range(N):
        d, r = s[-1] * (i + 0.5) / N, 0.0026 + 0.0016 * math.sin(math.pi * (i + 0.5) / N); c = L[min(int(np.searchsorted(s, d)), 200)]; o = Vector((c.x, c.y - 0.02, 0)).normalized()
        if pearls: ball_(p, tuple(c + o * 0.001), r * 1.25, g, 7, 4)
        else: gem_(p, tuple(c + o * 0.0008), r, g, tuple(o + Vector((0, 0, 0.15))), n=6)
    p.save('bust with a string of ' + ('pearls' if pearls else 'stones'), solid=None, at='table')
def show_bust_pearls(n): show_bust_stones(n, True)
def show_bust_low(n):      # a small one, for a pendant alone
    p = P(n); m, g = metal(p), stone(p); bust_(p, 0.165, 10); L = fall_(0.165, 0.82, 0.34, 16); chain_(p, L, 0.0007, m); c = L[8]; drop_(p, (c.x, c.y - 0.0003, c.z), m, g, 0); p.save('small bust with a pendant', solid=None, at='table')


# ----------------------------------------------------------------------------- at the wrist
def show_bangles(n, kinds='gcbsg'):      # a padded bar on a foot, bracelets round it. g a round bangle, c a chain, b a wide band, s a row of stones, o a cuff with balls at its ends
    p = P(n); m, g, c = metal(p), stone(p), pad(p); w = 0.036 * len(kinds) + 0.03; p.lathe('foot', [[0.040, 0], [0.040, 0.005], [0.010, 0.009], [0.008, 0.084]], c, n=14, angle=40); o = p.lathe('bar', [[0.0, -w / 2], [0.022, -w / 2], [0.0265, -w / 2 + 0.006], [0.0265, w / 2 - 0.006], [0.022, w / 2], [0.0, w / 2]], c, n=14, angle=50); p.move(o, ry=90); p.move(o, z=0.108)
    for i, k in enumerate(kinds):
        x = (i - (len(kinds) - 1) / 2) * 0.036; at = (x, -0.001, 0.103); ax = (1, 0.05 * math.sin(i * 2.4), 0.10 * math.cos(i * 1.7)); R = 0.0315; on = lambda a, r: (x, -0.001 - math.cos(a) * r, 0.103 + math.sin(a) * r)
        if k == 'g': hoop_(p, at, R, 0.0016, m, ax, n=20, k=5)
        if k == 'c': hoop_(p, at, R - 0.002, 0.0012, m, ax, n=18, k=4, flat=1.9)
        if k == 'b': hoop_(p, at, R, 0.0009, m, ax, n=20, k=4, flat=7)
        if k == 'o': hoop_(p, at, R, 0.0019, m, (1, 0, 0), n=20, k=5); [ball_(p, on(a * D2R, R), 0.0036, m, 8, 5) for a in (18, -18)]
        if k == 's': hoop_(p, at, R - 0.001, 0.0013, m, (1, 0, 0), n=18, k=4, flat=1.5); [gem_(p, on(a, R + 0.0004), 0.0018, g, (0, -math.cos(a), math.sin(a)), n=4, turn=0.785) for a in (D2R * v for v in range(-20, 96, 9))]
    p.save('bar with bracelets', solid=None, at='table')
def show_cuffs(n): show_bangles(n, 'obo')


def show_bracelet(n):
    p = P(n); m, g = metal(p), stone(p); p.lathe('pad', [[0.043, 0], [0.043, 0.006], [0.038, 0.011], [0.0, 0.013]], pad(p), n=20, angle=60); hoop_(p, (0, 0, 0.0142), 0.029, 0.0011, m, (0, 0, 1), n=26, k=4, flat=1.4); [gem_(p, (math.cos(a) * 0.029, math.sin(a) * 0.029, 0.0152), 0.0017, g, n=5) for a in (D2R * v for v in range(-160, -15, 9))]; p.save('fine bracelet on a round pad', solid=None, at='table')
def show_bangle(n):
    p = P(n); m = metal(p); p.lathe('pad', [[0.043, 0], [0.043, 0.006], [0.038, 0.011], [0.0, 0.013]], pad(p), n=20, angle=60); hoop_(p, (0, 0, 0.0150), 0.031, 0.0019, m, (0, 0, 1), n=28, k=6); p.save('bangle on a round pad', solid=None, at='table')


FACES = ('#f3f0e6', '#14213c', '#17181a', '#f3f0e6', '#24483a', '#d8dadb')
def show_watches(n, count=3, first=0):      # watches round soft cushions
    p = P(n); c = pad(p); m = metal(p); s = steel(p); hand = p.paint('#8b8e92', 0.25, 1.0); light = p.paint('#e9e6da', 0.5); ink = p.paint('#2a2b2d', 0.4)
    for i in range(count):
        x = (i - (count - 1) / 2) * 0.092; k = i + first; o = p.lathe('cushion', [[0.0, -0.034], [0.022, -0.034], [0.0285, -0.026], [0.0295, 0.0], [0.0285, 0.026], [0.022, 0.034], [0.0, 0.034]], c, n=12, angle=70); p.move(o, ry=90); p.move(o, s=(1, 1.0, 0.86)); p.move(o, x=x, z=0.030); body = (m, s)[k % 2]; dark = k % len(FACES) in (1, 2, 4)
        strap = p.mat('leather', tint=('#4a2c1c', '#1d1e20', '#7a5233')[k % 3], rough=0.9) if k % 2 == 0 else body; hoop_(p, (x, 0, 0.030), 0.0315, 0.0012, strap, (1, 0, 0), n=20, k=4, flat=6.8, squash=0.88)
        a = 38 * D2R; at = Vector((x, -math.cos(a) * 0.0325, 0.030 + math.sin(a) * 0.0290)); L = [p.lathe('case', [[0.0150, 0.0], [0.0192, 0.0014], [0.0198, 0.0050], [0.0186, 0.0078], [0.0166, 0.0082]], body, n=20, angle=35), p.lathe('face', [[0.0168, 0.0074], [0.0, 0.0074]], p.paint(FACES[k % len(FACES)], 0.3, name='dial'), n=20), p.box('crown', 0.0190, -0.0016, 0.0030, 0.0222, 0.0016, 0.0062, body, 0.0004, 1)]
        for q in range(12): b = p.box('mark', -0.0004, 0.0122 if q % 3 == 0 else 0.0130, 0.0075, 0.0004, 0.0148, 0.0077, light if dark else hand); p.move(b, rz=30 * q); L.append(b)
        for r, l_, w in ((-52, 0.0085, 0.0010), (58, 0.0125, 0.0007)): b = p.box('hand', -w / 2, -0.0015, 0.0078, w / 2, l_, 0.0080, light if dark else ink); p.move(b, rz=r); L.append(b)
        p.move(L, rx=90 - 38); p.move(L, x=at.x, y=at.y, z=at.z)
    p.save('watches on cushions', solid=None, at='table')
def show_watches_b(n): show_watches(n, 3, 3)


# ----------------------------------------------------------------------------- in the ears
def ears_(p, x, y, z, m, g, kind, s=1.0):      # one pair, hanging side by side on something upright at y (its front to -y)
    for q in (-1, 1):
        a = (x + q * 0.0085 * s, y - 0.0012, z)
        if kind == 0: gem_(p, a, 0.0028 * s, g, (0, -1, 0), n=6)
        if kind == 1: hoop_(p, (a[0], a[1] - 0.002, z - 0.0072 * s), 0.0072 * s, 0.0009, m, axis=(0.55 * q, 1, 0), n=11, k=3)
        if kind == 2: ball_(p, (a[0], a[1] - 0.002, z), 0.0034 * s, pearl(p), 7, 4)
        if kind == 3: gem_(p, a, 0.0018 * s, g, (0, -1, 0), n=5); p.box('stem', a[0] - 0.0004, a[1] - 0.0008, z - 0.017 * s, a[0] + 0.0004, a[1], z, m); gem_(p, (a[0], a[1] - 0.0004, z - 0.0195 * s), 0.0040 * s, g, (0, -1, 0), n=7, k=0.75)
        if kind == 4: ball_(p, (a[0], a[1] - 0.001, z), 0.0024 * s, m, 6, 4)
        if kind == 5: hoop_(p, (a[0], a[1] - 0.003, z - 0.0145 * s), 0.0145 * s, 0.0011, m, axis=(0.5 * q, 1, 0), n=14, k=3)
def show_ears(n, kinds=(0, 2, 0, 4, 0, 4, 1, 3, 1)):      # three rows of pairs on a leaning board
    p = P(n); m, g = metal(p), stone(p); p.box('board', -0.066, 0.0, 0.0, 0.066, 0.006, 0.128, pad(p), 0.002, 1)
    for i, k in enumerate(kinds): ears_(p, (i % 3 - 1) * 0.041, 0.0, 0.108 - (i // 3) * 0.036, m, g, k)
    new = list(p.col['shell'].objects); p.move(new, rx=-18); p.move(new, y=-0.012); p.box('leg', -0.014, 0.026, 0.0, 0.014, 0.030, 0.070, pad(p), 0.001, 1); p.save('board with nine pairs of earrings', solid=None, at='table')
def show_hoops(n): show_ears(n, (5, 1, 5, 1, 5, 1, 4, 1, 4))


def show_charms(n):      # a flat tray full of small charms and beads
    p = P(n); m, g = metal(p), stone(p); rows = tray_(p, 0.190, 0.150, 0.012, 4, pad(p)); r = random.Random(5); tone = [stone(p, c, 0.12) for c in ('#e58fae', '#5aa0c8', '#c2463e', '#f3f7ff')]
    for i, q in enumerate(rows):
        for j in range(8):
            x, z, k = (j - 3.5) * 0.021, 0.0125, (i * 8 + j * 3) % 7
            if k < 3: o = p.lathe('bead', [[0.0030, -0.0042], [0.0052, -0.0030], [0.0056, 0.0], [0.0052, 0.0030], [0.0030, 0.0042]], (m, tone[(i + j) % 4], m)[k], n=8, angle=60); p.move(o, ry=90); p.move(o, rz=r.uniform(-25, 25)); p.move(o, x=x, y=q, z=z)
            elif k == 3: o = p.plate('heart', [(0.0066 * math.sin(t) ** 3, 0.0054 * math.cos(t) - 0.0021 * math.cos(2 * t) - 0.0008 * math.cos(3 * t)) for t in (-TAU * u / 14 for u in range(14))], 0.0022, m, bevel=0); p.move(o, rx=62); p.move(o, x=x, y=q - 0.002, z=z + 0.001)
            elif k == 4: o = p.plate('star', [((0.0066 if u % 2 == 0 else 0.0030) * math.sin(TAU * u / 10), (0.0066 if u % 2 == 0 else 0.0030) * math.cos(TAU * u / 10)) for u in reversed(range(10))], 0.0018, m, bevel=0); p.move(o, rx=62); p.move(o, x=x, y=q - 0.002, z=z + 0.001)
            elif k == 5: ball_(p, (x, q, z), 0.0052, tone[(i * 3 + j) % 4], 8, 5)
            else: hoop_(p, (x, q, z), 0.0052, 0.0010, m, axis=(0, 1, 0.2), n=10, k=4); gem_(p, (x, q - 0.0002, z + 0.0062), 0.0020, g, n=6)
    p.save('tray of charms', solid=None, at='table')


def show_crystals(n):      # cut glass: three balls
    p = P(n); g = p.glass('#f2f8ff'); s = stone(p, '#eef5ff', 0.03); k, N = 6, 10
    for x, y, r, a in ((-0.052, 0.012, 0.030, 0.3), (0.020, 0.020, 0.040, 0.0), (0.066, -0.022, 0.020, 0.6)):
        V = [(x, y, 0.0)] + [(x + r * math.sin(math.pi * j / k) * math.cos(TAU * (i + 0.5 * (j % 2)) / N + a), y + r * math.sin(math.pi * j / k) * math.sin(TAU * (i + 0.5 * (j % 2)) / N + a), r - r * math.cos(math.pi * j / k)) for j in range(1, k) for i in range(N)] + [(x, y, 2 * r)]; b = lambda j, i: 1 + (j - 1) * N + i % N; F = [(0, b(1, i + 1), b(1, i)) for i in range(N)] + [(len(V) - 1, b(k - 1, i), b(k - 1, i + 1)) for i in range(N)]
        for j in range(1, k - 1):
            for i in range(N): F += [(b(j, i), b(j, i + 1), b(j + 1, i)), (b(j, i + 1), b(j + 1, i + 1), b(j + 1, i))] if j % 2 == 0 else [(b(j, i), b(j, i + 1), b(j + 1, i + 1)), (b(j, i), b(j + 1, i + 1), b(j + 1, i))]
        p.outward(p.add('ball', V, F, g)); gem_(p, (x, y, r * 0.92), r * 0.55, s, (0.2, -0.6, 1), n=8, deep=0.9)
    p.save('three balls of cut glass', solid=None, at='table')


# a row of eight cards on a rail, as they hang on a wall by the hundred. One card is 6.4 x 8.4 cm; its head is slot tint. Hangs with its upper edge at 0, its back at y = 0
def cards_(n, kinds, what):
    p = P(n); r = random.Random(n); paper, head, rail = p.paint('#f8f5ef', 0.55, name='card'), p.paint('#ffffff', 0.5, slot='tint', name='head'), p.paint('#c9ccce', 0.3, 0.9, slot='metal', name='rail'); gold, silver, rose = p.paint('#e6b860', 0.2, 1.0), p.paint('#d9dcdf', 0.18, 1.0), p.paint('#e0a08c', 0.2, 1.0); g = stone(p); bright = [p.paint(c, 0.35) for c in ('#e4568c', '#5fb6d6', '#f2c23c', '#8b6cc9')]; p.box('rail', -0.30, -0.012, -0.012, 0.30, 0.0, 0.0, rail)
    for i in range(8):
        x = (i - 3.5) * 0.0745 + r.uniform(-0.002, 0.002); y = -0.020 - 0.010 * (i % 2); k = kinds[i % len(kinds)]; q = lambda z0, z1: [(x - 0.032, y, z0), (x + 0.032, y, z0), (x + 0.032, y, z1), (x - 0.032, y, z1)]; p.add('card', q(-0.088, -0.024), [(0, 1, 2, 3)], paper); p.add('card', q(-0.024, -0.004), [(0, 1, 2, 3)], head); m = (gold, silver, rose, gold)[r.randrange(4)]
        if k == 'h': ears_(p, x, y, -0.036, m, g, 5, 0.9)
        if k == 's': [gem_(p, (x + (j % 3 - 1) * 0.017, y - 0.0008, -0.038 - (j // 3) * 0.017), 0.0036, (g, m, g, bright[j % 4], m, g)[(j + i) % 6], (0, -1, 0), n=5) for j in range(6)]
        if k == 'd': ears_(p, x, y, -0.036, m, bright[i % 4], 3, 1.3)
        if k == 'c': p.pipe('c', [(x + 0.022 * math.cos(a), y - 0.001, -0.034 + 0.034 * math.sin(a)) for a in (math.pi + math.pi * u / 8 for u in range(9))], 0.0007, m, 3, res=1); gem_(p, (x, y - 0.0018, -0.071), 0.0046, bright[i % 4], (0, -1, 0), n=6)
        if k == 'b': [p.add('bow', [(x, y - 0.004, -0.052), (x + 0.024, y - 0.003, -0.066), (x + 0.024, y - 0.003, -0.040)] if s > 0 else [(x, y - 0.004, -0.052), (x - 0.024, y - 0.003, -0.040), (x - 0.024, y - 0.003, -0.066)], [(0, 1, 2)], bright[(i + 1) % 4]) for s in (-1, 1)]
    p.save(what, solid=None, at='wall')
def cards_studs(n): cards_(n, 'ssdsscss', 'row of cards with studs')
def cards_hoops(n): cards_(n, 'hhshhdhh', 'row of cards with hoops')
def cards_drops(n): cards_(n, 'ddcdhddc', 'row of cards with drops')
def cards_chains(n): cards_(n, 'ccdccscc', 'row of cards with chains')
def cards_bows(n): cards_(n, 'bbsbbdbb', 'row of cards with bows')


def cards_far_(n, kinds, what):      # the same row for the shelves above one's head and below one's knees: everything on the cards is flat, some 130 triangles
    p = P(n); r = random.Random(n); paper, head, rail = p.paint('#f8f5ef', 0.55, name='card'), p.paint('#ffffff', 0.5, slot='tint', name='head'), p.paint('#c9ccce', 0.3, 0.9, slot='metal', name='rail'); metals = [p.paint(c, 0.2, 1.0) for c in ('#e6b860', '#d9dcdf')]; bright = [p.paint(c, 0.35) for c in ('#e4568c', '#5fb6d6', '#f2c23c', '#8b6cc9')]; p.add('rail', [(-0.30, -0.012, -0.012), (0.30, -0.012, -0.012), (0.30, -0.012, 0.0), (-0.30, -0.012, 0.0)], [(0, 1, 2, 3)], rail)
    for i in range(8):
        x = (i - 3.5) * 0.0745 + r.uniform(-0.002, 0.002); y = -0.020 - 0.010 * (i % 2); k = kinds[i % len(kinds)]; q = lambda z0, z1: [(x - 0.032, y, z0), (x + 0.032, y, z0), (x + 0.032, y, z1), (x - 0.032, y, z1)]; p.add('card', q(-0.088, -0.024), [(0, 1, 2, 3)], paper); p.add('card', q(-0.024, -0.004), [(0, 1, 2, 3)], head); m = metals[r.randrange(2)]; dot = lambda u, v, s, c, t=1.0: p.add('dot', [(x + u, y - 0.001, v - s * t), (x + u + s, y - 0.001, v), (x + u, y - 0.001, v + s), (x + u - s, y - 0.001, v)], [(0, 1, 2, 3)], c)
        if k == 's': [dot((j % 3 - 1) * 0.017, -0.038 - (j // 3) * 0.017, 0.0036, bright[j % 4] if j % 3 == 1 else m) for j in range(6)]
        if k == 'h':
            for s in (-0.014, 0.014): C = [(math.cos(math.pi * u / 3), math.sin(math.pi * u / 3)) for u in range(6)]; p.add('ring', [(x + s + w * c, y - 0.001, -0.052 + w * d) for w in (0.0112, 0.0088) for c, d in C], [(u, (u + 1) % 6, 6 + (u + 1) % 6, 6 + u) for u in range(6)], m)
        if k == 'd': [(dot(s, -0.040, 0.0028, m), dot(s, -0.056, 0.0050, bright[i % 4], 1.9)) for s in (-0.014, 0.014)]
        if k == 'c': C = [(x + 0.022 * math.cos(a), -0.034 + 0.034 * math.sin(a)) for a in (math.pi + math.pi * u / 6 for u in range(7))]; p.add('chain', [(u, y - 0.001, v + w) for w in (0.0, 0.0016) for u, v in C], [(u, u + 1, 8 + u, 7 + u) for u in range(6)], m); dot(0, -0.071, 0.0046, bright[i % 4])
        if k == 'b': [p.add('bow', [(x, y - 0.002, -0.052), (x + 0.024, y - 0.002, -0.066), (x + 0.024, y - 0.002, -0.040)] if s > 0 else [(x, y - 0.002, -0.052), (x - 0.024, y - 0.002, -0.040), (x - 0.024, y - 0.002, -0.066)], [(0, 1, 2)], bright[(i + 1) % 4]) for s in (-1, 1)]
    p.save(what, solid=None, at='wall')
def cards_far_a(n): cards_far_(n, 'hsdhcshd', 'row of cards seen from farther off')
def cards_far_b(n): cards_far_(n, 'cbsdhbcs', 'row of cards seen from farther off')
def cards_far_c(n): cards_far_(n, 'dchhsdsc', 'row of cards seen from farther off')


# ----------------------------------------------------------------------------- glasses, as few triangles as will do: the same shapes one can wear (49_avatar_head.js, lens and pair)
def sm_(a, b, x): t = min(1.0, max(0.0, (x - a) / (b - a))); return t * t * (3 - 2 * t)
def lens_(w, h, k, f=lambda u, v: (u, v)):
    def at(a): c, s = math.cos(a), math.sin(a); e = 2 / k; u, v = math.copysign(abs(c) ** e, c), math.copysign(abs(s) ** e, s); q = f(u, v); return q[0] * w, q[1] * h
    return at
KINDS = dict(round=(lens_(0.0225, 0.0218, 2.05), 0.0325, 0.0012, 1), square=(lens_(0.0250, 0.0195, 4.2, lambda u, v: (u * (1 + 0.09 * v), v * (1 - 0.05 * u))), 0.0342, 0.0026, 0), rect=(lens_(0.0258, 0.0150, 4.6), 0.0345, 0.0019, 0), aviator=(lens_(0.0272, 0.0235, 2.7, lambda u, v: (u * (1 + 0.10 * max(0, v)) + (0.06 * v * v if v < 0 else 0), v * (1 + 0.12 * u) if v < 0 else v * 0.80)), 0.0352, 0.0010, 1),
    cat=(lens_(0.0258, 0.0175, 2.9, lambda u, v: (u * (1 + 0.10 * v), v + 0.46 * sm_(0.15, 1.05, u) * sm_(-0.6, 0.8, v))), 0.0345, 0.0023, 0), oval=(lens_(0.0240, 0.0162, 2.1), 0.0335, 0.0011, 1), big=(lens_(0.0290, 0.0255, 3.0, lambda u, v: (u * (1 + 0.05 * v), v)), 0.0375, 0.0024, 0), sport=(lens_(0.0320, 0.0195, 3.0, lambda u, v: (u, v * (1 - 0.28 * sm_(0.1, 1, u)) + 0.10 * u)), 0.0345, 0.0016, 0), half=(lens_(0.0246, 0.0192, 3.0, lambda u, v: (u * (1 + 0.07 * v), v)), 0.0338, 0.0009, 1))
def pair_(p, kind, frame, lens=None, at=(0, 0, 0), turn=0.0, n=14, arms=True, whole=False):      # they stand on a shelf on their lower rims, looking to -y; made to be seen from in front and above. whole: from behind as well
    f, c, th, fine = KINDS[kind]; low = min(f(TAU * i / 40)[1] for i in range(40)) - th; V, F, G, H = [], [], [], []; bend = lambda x: x * x / 0.30; R = Matrix.Rotation(turn * D2R, 3, 'Z'); put = lambda x, y, z: Vector(at) + R @ Vector((x, y, z - low))
    for s in (-1, 1):
        b = len(V); L = [f(TAU * i / n) for i in range(n)]
        for u, v in L: k = math.hypot(u, v) or 1; o = (u * (1 + th / k), v * (1 + th / k)); x0, x1 = s * (c + u), s * (c + o[0]); V += [put(x0, bend(x0) - 0.0012, v), put(x1, bend(x1) - 0.0012, o[1]), put(x1, bend(x1) + (0.0014 if fine else 0.0026), o[1])] + ([put(x0, bend(x0) + (0.0014 if fine else 0.0026), v)] if whole else [])
        k = 4 if whole else 3
        for i in range(n): j = (i + 1) % n; q = [(b + k * i + w, b + k * i + (w + 1) % k, b + k * j + (w + 1) % k, b + k * j + w) for w in range(4 if whole else 2)]; F += [t if s > 0 else t[::-1] for t in q]
        if lens: g = len(G); G += [put(s * (c + u), bend(c + u) - 0.0004, v) for u, v in L]; q = tuple(range(g, g + n)); H += [q if s > 0 else q[::-1]] + ([q[::-1] if s > 0 else q] if whole else [])
        if arms:
            e = f(0.42); x = c + e[0] * (1 + th / math.hypot(*e)); z = e[1]; w = 0.0008 if fine else 0.0014; h = 0.0010 if fine else 0.0026; y = bend(x); path = [(x, y, z), (x + 0.003, y + 0.010, z), (x + 0.001, y + 0.095, z - 0.001), (x - 0.004, y + 0.135, z - 0.024)]; b = len(V)
            for q in path: V += [put(s * (q[0] - w), q[1], q[2] + h), put(s * (q[0] + w), q[1], q[2] + h), put(s * (q[0] + w), q[1], q[2] - h), put(s * (q[0] - w), q[1], q[2] - h)]
            if whole: q = (b + 12, b + 13, b + 14, b + 15); F.append(q[::-1] if s > 0 else q)
            for j in range(3): F += [t[::-1] if s > 0 else t for t in ((b + 4 * j + k, b + 4 * j + 4 + k, b + 4 * j + 4 + (k + 1) % 4, b + 4 * j + (k + 1) % 4) for k in range(4))]
    e = f(math.pi - 0.35); x = c + e[0] - th * 0.2; z = e[1]; b = len(V); t = th * (1.0 if fine else 0.9)      # the bridge
    for q in (-1, 0, 1): y = bend(x) - 0.0014 - 0.0010 * (q == 0); zz = z + (0.0026 if q == 0 else 0); V += [put(q * x, y, zz - t), put(q * x, y, zz + t), put(q * x, y + 0.0026, zz + t)]
    F += [(b, b + 3, b + 4, b + 1), (b + 3, b + 6, b + 7, b + 4), (b + 1, b + 4, b + 5, b + 2), (b + 4, b + 7, b + 8, b + 5)]
    o = p.add('frame', V, F, frame, uv=False); p.smooth(o, 40)
    if lens: p.add('lens', G, H, lens, uv=False)
    return o


TONES = dict(black=('#17171a', 0.22, 0), tortoise=('#4b2a16', 0.20, 0), honey=('#8a5527', 0.20, 0), crystal=('#d9e0e0', 0.12, 0), navy=('#1e2b4b', 0.22, 0), olive=('#4d5237', 0.24, 0), wine=('#571f2b', 0.22, 0), blush=('#d3a196', 0.22, 0), gold=('#d6ab58', 0.20, 1), silver=('#cdd0d3', 0.20, 1), gun=('#43464b', 0.28, 1), gray=('#6c7076', 0.25, 0), teal=('#1f5a60', 0.22, 0))
DARK = dict(smoke='#15171a', brown='#2c1a10', green='#14271d', blue='#1d4a78', rose='#7d3b50', silver='#8f979d', orange='#9a4a1c')
def one_(p, q, at, turn=0.0, whole=False): k, t, *d = q.split(); c, rough, me = TONES[t]; return pair_(p, k, p.paint(c, rough, float(me), coat=0.0 if me else 0.5, name='frame'), p.paint(DARK[d[0]], 0.05, 0.0, coat=1.0, name='dark_lens') if d else None, at=at, turn=turn, whole=whole, n=12 if whole else 14)
def row_(n, L, what, step=0.158, whole=False):      # seven pairs side by side, 1.1 m. whole: for a shelf of glass one looks through from both sides
    p = P(n); r = random.Random(n); [one_(p, q, ((i - (len(L) - 1) / 2) * step + r.uniform(-0.004, 0.004), r.uniform(-0.004, 0.004), 0), r.uniform(-4, 4), whole) for i, q in enumerate(L)]; p.save(what, solid=None, at='table')
def frames_a(n): row_(n, ('square black', 'round tortoise', 'rect crystal', 'cat wine', 'square honey', 'round gold', 'big tortoise'), 'row of glasses')
def frames_b(n): row_(n, ('round silver', 'square tortoise', 'oval gold', 'rect navy', 'big crystal', 'square olive', 'cat black'), 'row of glasses')
def frames_c(n): row_(n, ('rect black', 'square gray', 'round gun', 'square navy', 'rect tortoise', 'aviator silver', 'square crystal'), 'row of glasses')
def frames_d(n): row_(n, ('cat blush', 'round honey', 'big teal', 'square wine', 'round crystal', 'cat tortoise', 'oval gun'), 'row of glasses')
def frames_sun_a(n): row_(n, ('aviator gold green', 'square black smoke', 'round tortoise brown', 'big black smoke', 'aviator silver blue', 'cat tortoise brown', 'square honey green'), 'row of sunglasses')
def frames_sun_b(n): row_(n, ('square tortoise green', 'aviator gun smoke', 'cat black smoke', 'round gold rose', 'big wine brown', 'square crystal blue', 'aviator gold brown'), 'row of sunglasses')
def frames_both(n): row_(n, ('square tortoise', 'round gold', 'cat black', 'rect navy', 'big honey', 'aviator silver', 'square wine'), 'row of glasses, whole on all sides', whole=True)
def frames_both_sun(n): row_(n, ('aviator gold green', 'square black smoke', 'big tortoise brown', 'cat wine smoke', 'round gun blue', 'square honey brown', 'aviator silver blue'), 'row of sunglasses, whole on all sides', whole=True)
def frames_half(n): row_(n, ('round tortoise', 'square black', 'cat wine', 'rect navy'), 'short row of glasses')      # (four pairs, 0.62 m)
def frames_half_b(n): row_(n, ('square crystal', 'round gold', 'big honey', 'square olive'), 'short row of glasses')
def frames_half_sun(n): row_(n, ('square black smoke', 'aviator gold green', 'cat tortoise brown', 'round gun smoke'), 'short row of sunglasses')
def frames_sport(n): row_(n, ('sport black smoke', 'sport gray orange', 'sport navy blue', 'sport black silver', 'sport crystal rose', 'sport black orange', 'sport gun blue'), 'row of glasses for sport')
def up_(n, L, what):      # pairs one over the other on a rod, as opticians have them on the wall: they hang by the bridge, 13 cm apart; the rod's lower end at 0
    p = P(n); m = p.paint('#c9ccce', 0.25, 1.0, slot='metal', name='rod'); p.pipe('rod', [(0, 0.030, 0), (0, 0.030, 0.13 * len(L))], 0.005, m, 6, res=1)
    for i, q in enumerate(L): z = 0.035 + 0.13 * i; p.box('peg', -0.007, -0.004, z + 0.004, 0.007, 0.030, z + 0.011, m, 0.001, 1); one_(p, q, (0, -0.002, z - 0.018))
    p.save(what, solid=None, at='wall')
def frames_rod(n): up_(n, ('square black', 'round gold', 'rect tortoise', 'cat wine', 'square navy', 'oval silver', 'big honey', 'square crystal'), 'rod with eight pairs of glasses')
def frames_rod_b(n): up_(n, ('rect gun', 'square tortoise', 'round crystal', 'square olive', 'cat blush', 'aviator gold', 'rect navy', 'round black'), 'rod with eight pairs of glasses')
def frames_rod_sun(n): up_(n, ('aviator gold green', 'square black smoke', 'big tortoise brown', 'round gun smoke', 'cat black smoke', 'square honey brown', 'aviator silver blue', 'sport black smoke'), 'rod with eight pairs of sunglasses')


# ----------------------------------------------------------------------------- what one takes in hand and tries on (87_wares.js): the same shapes a little finer and whole on all sides. What it is dyed with is slot tint
def brow_(p, kind, m, n=9):      # the thick upper rims of a browline
    f, c, th, fine = KINDS[kind]; low = min(f(TAU * i / 40)[1] for i in range(40)) - th; V, F = [], []
    for s in (-1, 1):
        b = len(V)
        for i in range(n):
            u, v = f(math.pi * (0.06 + 0.88 * i / (n - 1))); k = math.hypot(u, v); w = 0.0044 * math.sin(math.pi * (0.10 + 0.80 * i / (n - 1))) + 0.0008
            for o, y in ((-0.0010, -0.0024), (w, -0.0024), (w, 0.0024), (-0.0010, 0.0024)): x = c + u * (1 + o / k); V.append((s * x, x * x / 0.30 + y, v * (1 + o / k) - low))
        for i in range(n - 1): F += [t[::-1] if s > 0 else t for t in ((b + 4 * i + j, b + 4 * i + 4 + j, b + 4 * i + 4 + (j + 1) % 4, b + 4 * i + (j + 1) % 4) for j in range(4))]
    o = p.add('brow', V, F, m, uv=False); return p.outward(o) if hasattr(p, 'outward') else o
def ware_specs_(n, kind, sun):
    p = P(n); fine = KINDS[kind][3]; me = kind in ('round', 'aviator'); dye = p.paint('#ffffff', 0.18 if me else 0.20, float(me), slot='tint', coat=0.0 if me else 0.5, name='dyed'); dark = p.paint(DARK[{'aviator': 'green', 'round': 'brown', 'big': 'brown', 'half': 'green'}.get(kind, 'smoke')], 0.05, 0.0, coat=1.0, name='dark_lens') if sun else None
    pair_(p, kind, p.paint('#c9ccd0', 0.2, 1.0, name='rim') if kind == 'half' else dye, dark, n=16, whole=True)
    if kind == 'half': brow_(p, kind, dye)
    p.save(('sunglasses, ' if sun else 'glasses, ') + kind, solid=None, at='table')
for k_ in KINDS:
    for s_ in (0, 1): globals()['ware_%s_%s' % ('sun' if s_ else 'glasses', k_)] = (lambda k_, s_: lambda n: ware_specs_(n, k_, s_))(k_, s_)


def ware_ears_(n, kind):      # a pair on a small leaning card
    p = P(n); m, g = metal(p), stone(p); c = p.mat('plush', tint='#efe8dc'); p.box('card', -0.017, 0.0, 0.0, 0.017, 0.0020, 0.040, c, 0.0008, 1); s = {5: 0.9, 1: 1.15, 3: 1.0}.get(kind, 1.25); ears_(p, 0, 0.0, 0.031 if kind in (1, 3, 5) else 0.022, m, g, kind, s)
    if kind in (0, 2): [hoop_(p, (q * 0.0085 * s, -0.0010, 0.022), 0.0030 * s if kind == 0 else 0.0022 * s, 0.0006, m, n=8, k=3) for q in (-1, 1)]
    new = list(p.col['shell'].objects); p.move(new, rx=-14); p.box('leg', -0.006, 0.006, 0.0, 0.006, 0.014, 0.020, c, 0.0006, 1); p.save('a pair of earrings on a card', solid=None, at='table')
for k_, i_ in dict(stud=4, gem=0, pearl=2, hoop=1, hoops=5, drop=3).items(): globals()['ware_ear_' + k_] = (lambda i_: lambda n: ware_ears_(n, i_))(i_)


def ware_neck_(n, pendant):      # a fine chain laid in a loop on a soft pad
    p = P(n); m, g = metal(p), stone(p); p.box('pad', -0.052, -0.058, 0.0, 0.052, 0.058, 0.012, pad(p), 0.004, 2); L = [(0.036 * math.sin(a) * (1 - 0.22 * math.cos(a)), -0.004 + 0.044 * -math.cos(a), 0.0128) for a in (TAU * i / 30 for i in range(31))]; chain_(p, L, 0.00075, m); [ball_(p, L[i], 0.0011, m, 5, 3) for i in range(0, 30, 3)]
    if pendant: hoop_(p, (0, -0.049, 0.0134), 0.0016, 0.0004, m, (1, 0, 0.3), n=8, k=3); gem_(p, (0, -0.0545, 0.0136), 0.0046, g, n=8); hoop_(p, (0, -0.0545, 0.0130), 0.0047, 0.0007, m, (0, 0, 1), n=12, k=3)
    p.save('a fine chain on a pad' if not pendant else 'a pendant on a fine chain', solid=None, at='table')
def ware_chain(n): ware_neck_(n, False)
def ware_pendant(n): ware_neck_(n, True)


def ware_time_(n, kind):      # one watch round a cushion: 0 dress watch on leather, 1 diving watch on steel, 2 digital, 3 smart
    p = P(n); c = pad(p); s = steel(p); dye = p.paint('#ffffff', 0.18, 1.0, slot='tint', name='dyed') if kind == 1 else p.mat('leather', tint='#ffffff', slot='tint', rough=0.9) if kind == 0 else p.paint('#ffffff', 0.5, slot='tint', name='dyed'); black = p.paint('#0f1012', 0.08, coat=1.0, name='glass_face'); ink, light = p.paint('#2a2b2d', 0.4), p.paint('#e9e6da', 0.5)
    o = p.lathe('cushion', [[0.0, -0.034], [0.022, -0.034], [0.0285, -0.026], [0.0295, 0.0], [0.0285, 0.026], [0.022, 0.034], [0.0, 0.034]], c, n=14, angle=70); p.move(o, ry=90); p.move(o, s=(1, 1.0, 0.86)); p.move(o, z=0.030); hoop_(p, (0, 0, 0.030), 0.0315, 0.0013, dye, (1, 0, 0), n=24, k=4, flat=(6.4, 7.4, 7.6, 8.0)[kind], squash=0.88); a = 38 * D2R; at = Vector((0, -math.cos(a) * 0.0325, 0.030 + math.sin(a) * 0.0290))
    if kind < 2:
        body = dye if kind == 1 else s; L = [p.lathe('case', [[0.0150, 0.0], [0.0192, 0.0014], [0.0198, 0.0050], [0.0186, 0.0078], [0.0166, 0.0082]], body, n=28, angle=35), p.lathe('face', [[0.0168, 0.0074], [0.0, 0.0074]], p.paint('#f3f0e6' if kind == 0 else '#101a2c', 0.3, name='dial'), n=28), p.box('crown', 0.0190, -0.0016, 0.0030, 0.0222, 0.0016, 0.0062, body, 0.0004, 1)]
        if kind == 1: L.append(p.lathe('bezel', [[0.0196, 0.0066], [0.0190, 0.0092], [0.0160, 0.0092], [0.0156, 0.0078]], p.paint('#15171a', 0.25, name='bezel'), n=28, angle=30))
        for q in range(12): b = p.box('mark', -0.0004 if kind == 0 else -0.0008, 0.0122 if q % 3 == 0 else 0.0130, 0.0075, 0.0004 if kind == 0 else 0.0008, 0.0148, 0.0077, light if kind else ink); p.move(b, rz=30 * q); L.append(b)
        for r, l_, w in ((-52, 0.0085, 0.0011), (58, 0.0125, 0.0008)): b = p.box('hand', -w / 2, -0.0015, 0.0078, w / 2, l_, 0.0080, light if kind else ink); p.move(b, rz=r); L.append(b)
    else:
        w, h = (0.0190, 0.0190) if kind == 2 else (0.0178, 0.0210); L = [p.box('case', -w, -h, 0.0, w, h, 0.0088, dye if kind == 2 else p.paint('#2b2d30', 0.25, 0.8, name='case'), 0.0045, 3), p.box('face', -w * 0.80, -h * (0.52 if kind == 2 else 0.84), 0.0080, w * 0.80, h * (0.52 if kind == 2 else 0.84), 0.0092, black if kind == 3 else p.paint('#a9b3a2', 0.25, name='lcd'), 0.0006, 1)]
        for q, x in enumerate((-0.0095, -0.0045, 0.0030, 0.0080)): L += [p.box('digit', x - 0.0014, y - 0.0003, 0.0092, x + 0.0014, y + 0.0003, 0.0094, light if kind == 3 else ink) for y in (-0.004, 0.0, 0.004)] + [p.box('digit', x + 0.0012, -0.004, 0.0092, x + 0.0018, 0.004, 0.0094, light if kind == 3 else ink)]
    p.move(L, rx=90 - 38); p.move(L, x=at.x, y=at.y, z=at.z); p.save(('dress watch on a leather strap', 'diving watch', 'digital watch', 'smart watch')[kind], solid=None, at='table')
for i_, k_ in enumerate(('classic', 'diver', 'digital', 'smart')): globals()['ware_watch_' + k_] = (lambda i_: lambda n: ware_time_(n, i_))(i_)


NAMES = [k for k, v in list(globals().items()) if callable(v) and getattr(v, '__module__', '') == __name__ and hasattr(v, '__code__') and v.__code__.co_varnames[:1] == ('n',) and k[-1] != '_']
if __name__ == '__main__':
    for n in sys.argv[1:] or NAMES:
        try: globals()[n](n)
        except Exception as e: import traceback; print(n, 'FAILED'); traceback.print_exc()
