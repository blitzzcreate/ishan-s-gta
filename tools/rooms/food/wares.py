# What the dishes are served on and in: plates, bowls, boards, cups, glasses. One set for all kitchens; each has it in its own colors.
# The inside of a plate or bowl belongs to the pictures of the dish (the food throws its shade there, sauce runs on it, crumbs lie on it); its outside is plain paint.
from oven import *

# the insides, in millimeters, from the middle out to the lip: [[radius, height], ...]; t: how thick, foot: [radius, height of the ring it stands on]
SETS = dict(
    dinner=dict(inner=[[0, 5.2], [60, 5.6], [88, 7.0], [98, 10.5], [108, 14.5], [122, 18.8], [134, 21.6], [137.5, 22.6]], t=3.6, foot=[76, 2.2]),
    coupe=dict(inner=[[0, 5.0], [70, 5.4], [96, 7.6], [114, 12.4], [126, 19.0], [131, 24.0]], t=3.8, foot=[74, 2.2]),
    side=dict(inner=[[0, 5.0], [48, 5.2], [66, 6.6], [76, 9.6], [88, 13.6], [99, 16.4], [102, 17.4]], t=3.4, foot=[56, 2.2]),
    pizza=dict(inner=[[0, 5.0], [130, 5.4], [146, 7.4], [156, 11.0], [162, 14.5], [165, 16.4]], t=4.2, foot=[104, 2.2]),
    pasta=dict(inner=[[0, 6.5], [40, 7.2], [66, 11.0], [84, 20.0], [93, 29.0], [98, 33.0], [112, 36.0], [130, 38.6], [134, 39.8]], t=3.8, foot=[52, 3.0]),
    coupebowl=dict(inner=[[0, 6.5], [46, 7.4], [74, 12.0], [94, 22.0], [106, 35.0], [111, 45.0]], t=3.8, foot=[50, 3.0]),
    ramen=dict(inner=[[0, 12.0], [24, 12.8], [46, 18.0], [68, 32.0], [86, 53.0], [98, 74.0], [103, 85.0]], t=4.2, foot=[38, 9.0]),
    rice=dict(inner=[[0, 9.0], [18, 9.6], [34, 14.5], [48, 27.0], [56, 43.0], [59, 55.0]], t=3.2, foot=[25, 6.0]),
    small=dict(inner=[[0, 6.5], [28, 7.2], [46, 12.0], [59, 23.0], [66, 37.0], [68, 44.0]], t=3.2, foot=[32, 3.0]),
    dip=dict(inner=[[0, 4.5], [18, 4.8], [28, 7.5], [34, 15.0], [36.5, 24.0]], t=2.6, foot=[20, 1.8]),
    soy=dict(inner=[[0, 4.0], [26, 4.2], [36, 6.5], [42, 12.0], [44.5, 17.0]], t=2.6, foot=[24, 1.6]),
    oval=dict(inner=[[0, 5.0], [70, 5.4], [90, 7.5], [102, 13.0], [112, 18.5], [116, 20.5]], t=3.8, foot=[66, 2.2]),
)

def glazed(name, color='#f1eee6', rough=0.13, specks=0.0, speck='#6b5a48', warm=0.0):      # fired clay under glass: a little uneven, now and then a speck
    s = Surf(name); n = s.noise(26, 3); c = s.mix(color, s.tone(color, 0.5, 1.03, 0.97), n.step(0.4, 0.75))
    if specks: k = s.cells(4.2, 'F1', out='Distance'); c = s.mix(c, speck, k.step(0.10 + 0.05 * specks, 0.05) * s.noise(3, 1, seed=3).step(0.52, 0.6) * min(1, specks))
    return s.out(c, rough + s.noise(9, 3, seed=2).step(0.45, 0.8) * 0.05, bump=s.noise(7, 2, seed=5) * 0.035, sss=0.12, depth=1.2, tint=(1, 0.8, 0.6))

class Vessel:      # d.C gets: its inside in full and light, its outside as plain paint. z(r): how high its inside is, r in meters
    def __init__(v, d, kind, color='#f1eee6', rough=0.14, specks=0.0, speck='#6b5a48', stages='*', weight=0.25, films=(), n=40, wide=1.0, under=None, sx=1.0, at=(0, 0, 0), name='plate', back=False, fine=1.5):      # fine: above 1 fewer rings, for things that stand about by the dozen
        
        q = SETS[kind] if isinstance(kind, str) else kind; P = arc(np.array(q['inner'], float) * [wide, 1], 6) * MM; v.P = P; v.r1 = P[-1, 0]; t = q['t'] * MM; fr, fh = q['foot'][0] * wide * MM, q['foot'][1] * MM; at = np.asarray(at, float); v.at, v.sx = at, sx
        T = unit(np.gradient(P, axis=0)); N = np.stack([T[:, 1], -T[:, 0]], 1); O = P + N * t; O = O[O[:, 0] > fr * 1.02]; base = P[0, 1] - t; O = O[O[:, 1] > base * 0.98]; lip = P[-1] + T[-1] * t * 0.42 + N[-1] * t * 0.5; under_line = np.concatenate([([[0, base], [fr - 2.6 * MM, base], [fr - 1.8 * MM, 0.0003]] if back else []) + [[fr - 0.4 * MM, 0], [fr + 0.6 * MM, 0.0006], [fr + 1.6 * MM, min(fh, base) + 0.0006]], O, [P[-1] + N[-1] * t * 0.9 + T[-1] * t * 0.16, lip, P[-1] + T[-1] * t * 0.22 + N[-1] * t * 0.12, P[-1]]])
        put = lambda S: (S[0] * [sx, 1, 1] + at, S[1]); L = P[[i for i in range(len(P)) if i % 2 == 0 or i == len(P) - 1]]; keep = [0]
        for i in range(1, len(L) - 1):      # rings where it bends
            a, b = L[keep[-1]], L[i]; c = L[i + 1]
            if abs(math.atan2(*(b - a)[::-1]) - math.atan2(*(c - b)[::-1])) > 0.05 * fine ** 2 or np.linalg.norm(b - a) > 0.035 * fine: keep.append(i)
        L = L[keep + [len(L) - 1]]; ul = [0]
        for i in range(1, len(under_line) - 1):
            a, b, c = under_line[ul[-1]], under_line[i], under_line[i + 1]
            if abs(math.atan2(*(b - a)[::-1]) - math.atan2(*(c - b)[::-1])) > 0.12 * min(fine, 1.5) ** 2 or np.linalg.norm(b - a) > 0.022 * fine or i < (6 if fine < 1.5 else 0) or (fine >= 1.5 and back and i in (2, 4)): ul.append(i)
        U = under_line[ul + [len(under_line) - 1]]; st = [stages] if isinstance(stages, str) else list(stages); v.top = d.hi(name + '_in', put(lathe(P[::-1], 160)), glazed(name, color, rough, specks, speck), stages=st); v.top.data.materials[0]['glaze'] = 1
        v.rings = (L, U); d.ware(name + '_out', put(lathe(U, n)), under or paint(color, rough + 0.02), stages=st, sharp=50); v.low = []
        for s in (['', '_b', '_c'] if st == ['*'] else st):      # in each stage something else lies on it, so each has its own picture of it
            S = lathe(L[::-1], n); r = np.hypot(S[0][:, 0], S[0][:, 1]); R = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); a = np.interp(r, P[:, 0], R) / np.maximum(r, 1e-9); uv = (S[0][:, :2] * a[:, None])[S[1]]; w = weight.get(s, 0.25) if isinstance(weight, dict) else weight
            v.low.append(d.lo(name + s, put(S), src=[v.top] + list(films), stages=s, weight=w, out=1.2, deep=3.0, U=uv, back=True, flat=None if films or specks else (color, rough)))
    def z(v, x, y=0.0): return np.interp(np.hypot((np.asarray(x) - v.at[0]) / v.sx, np.asarray(y) - v.at[1]), v.P[:, 0], v.P[:, 1]) + v.at[2]      # how high the inside is there
    def film(v, o, st=None): [(q['src'].append(o), q.update(flat=None, aa=2)) for q in v.low if st is None or q['stages'][0] in ([st] if isinstance(st, str) else st)]      # something thin that belongs to the picture of the plate: a sauce, a smear


# ------------------------------------------------------------------------------------------------ cups and glasses, and what is in them. A profile goes from the middle of the inside up to the lip; its outside follows at the wall's thickness, down to the foot
CUPS = dict(      # inner: inside, outer: outside from the lip down to the middle of the foot (mm)
    latte=dict(inner=[[0, 7], [20, 7.6], [33, 13], [42, 25], [46.5, 42], [48.5, 60]], outer=[[49.6, 61.6], [51.2, 60.4], [49.6, 42], [45.4, 24], [36, 10], [30, 5.5], [28.4, 4.4], [28, 0.6], [27, 0], [25.4, 0.2], [24.6, 2.4], [0, 2.6]]),
    espresso=dict(inner=[[0, 6], [13, 6.6], [21, 11], [26.5, 22], [29, 38], [30, 52]], outer=[[31, 53.4], [32.5, 52], [31.6, 38], [29.2, 21], [23, 9], [20, 5], [19.4, 4], [19, 0.6], [18, 0], [16.6, 0.2], [16, 2], [0, 2.2]]),
    mug=dict(inner=[[0, 7], [30, 7.4], [37, 11], [39, 20], [39.5, 60], [40, 92]], outer=[[41.4, 93.8], [43.4, 92], [43.2, 60], [43, 16], [41, 7], [36, 2.4], [34.6, 0.4], [33, 0], [31, 0.4], [30, 2.6], [0, 3]]),
    tea=dict(inner=[[0, 6], [18, 6.6], [31, 12], [41, 25], [46, 42], [48, 53]], outer=[[49, 54.4], [50.2, 53], [48.2, 41], [43.4, 23], [34, 9.6], [27, 5], [25.6, 3.8], [25.2, 0.6], [24, 0], [22.6, 0.2], [22, 2], [0, 2.2]]),
    yunomi=dict(inner=[[0, 7], [22, 7.6], [30, 13], [33, 30], [34, 60], [34.6, 78]], outer=[[36, 79.8], [38, 78], [37.6, 58], [36.6, 28], [33, 9], [26, 4], [24.4, 3.4], [24, 0.4], [23, 0], [21.6, 0.2], [21, 2], [0, 2.2]]),
)
GLASSES = dict(
    wine=dict(inner=[[0, 104], [10, 105], [24, 110], [37, 122], [44.5, 140], [45, 158], [41, 185], [35, 212], [32.6, 224]], outer=[[33.2, 224.8], [33.8, 224], [36.2, 212], [42.2, 185], [46.2, 158], [45.7, 140], [38, 120.6], [25, 107.6], [12, 101.6], [6.6, 97], [4.4, 90], [3.8, 70], [3.8, 34], [4.4, 14], [7.4, 6.4], [16, 3.6], [30, 2.2], [38.6, 1.5], [39.4, 0.7], [38.6, 0], [0, 0.4]]),
    white=dict(inner=[[0, 100], [9, 101], [20, 105.5], [31, 117], [37, 134], [37.4, 150], [34.4, 172], [30, 194], [28.4, 204]], outer=[[29, 204.8], [29.6, 204], [31.2, 194], [35.6, 172], [38.6, 150], [38.2, 134], [32, 115.6], [21, 103], [10.6, 97.6], [6.2, 93], [4.2, 86], [3.6, 66], [3.6, 32], [4.2, 13], [7, 6], [15, 3.4], [28, 2.1], [35.6, 1.5], [36.4, 0.7], [35.6, 0], [0, 0.4]]),
    pint=dict(inner=[[0, 9], [26, 9.4], [28.6, 12], [30, 30], [33.4, 78], [36.4, 100], [38.8, 110], [39.6, 116], [39.4, 124], [39.8, 148]], outer=[[40.8, 149.6], [42, 148], [41.8, 124], [42, 116], [41.2, 109.4], [38.8, 99], [35.8, 77], [32.6, 28], [31.6, 8], [31, 1], [30, 0], [26, 0.8], [0, 1.4]]),
    tumbler=dict(inner=[[0, 9], [27, 9.4], [30.6, 12.4], [32, 30], [35.4, 116]], outer=[[36.4, 117.6], [37.6, 116], [34.4, 30], [33.2, 8], [32.4, 1], [31.4, 0], [26, 0.6], [0, 1.2]]),
    rocks=dict(inner=[[0, 14], [32, 14.4], [36.4, 18], [37.6, 32], [39.6, 88]], outer=[[41, 89.8], [42.6, 88], [41, 32], [40, 8], [39, 1.4], [37.6, 0], [32, 0.8], [0, 1.6]]),
    tall=dict(inner=[[0, 10], [26, 10.4], [29.6, 13.4], [31, 34], [34.4, 148]], outer=[[35.4, 149.6], [36.8, 148], [33.4, 34], [32.4, 8], [31.6, 1], [30.6, 0], [25, 0.6], [0, 1.2]]),
    hurricane=dict(inner=[[0, 40], [16, 42], [27, 52], [33, 70], [33.5, 92], [31, 120], [33, 150], [37.6, 176]], outer=[[38.6, 177.6], [39.8, 176], [35.2, 150], [33.2, 120], [35.7, 92], [35.2, 69], [29, 49.6], [18, 38], [9, 32], [7, 24], [8, 14], [16, 7], [30, 4], [35, 2.6], [35.6, 1], [34.6, 0], [0, 0.6]]),
    plastic=dict(inner=[[0, 2], [31, 2.2], [33, 5], [35, 40], [39, 90], [43.6, 143]], outer=[[45.4, 144.6], [47, 143.4], [45.6, 141.8], [44.4, 141], [39.6, 90], [35.6, 40], [33.6, 4], [32.4, 0.6], [31.6, 0], [28, 1.2], [0, 1.4]]),
)

def ear(d, name, top, low, out, mat, stages, w=(5.2, 8.5), n=(20, 8), side=0.0, up=1.5):      # the handle of a cup: from [radius, height] to [radius, height], standing out so far (mm)
    h = top[1] - low[1]; k = np.array([[0, 0, 0], [0.30, 0.045, 0], [0.62, 0.055, 0], [0.88, -0.05, 0], [1.0, -0.27, 0], [0.97, -0.50, 0], [0.80, -0.72, 0], [0.50, -0.89, 0], [0.22, -0.975, 0], [0, -1, 0]]); x = np.interp(np.linspace(0, 1, 10), [0, 1], [top[0] - 1.8, low[0] - 1.8]); P = arc(np.stack([x + k[:, 0] * (out + 1.8 + (top[0] - x)) * 0.98, 0 * x, top[1] + k[:, 1] * h + up * np.exp(-((k[:, 0] - 0.4) / 0.4) ** 2) * (k[:, 1] > -0.1)], 1), 3)[::2] * MM; a = np.arange(n[1]) / n[1] * TAU; S = np.stack([np.cos(a) * w[0] / 2, np.sin(a) * w[1] / 2], 1) * MM; t = np.linspace(-1, 1, len(P)); V, F = tube(P, 1 + 0.40 * np.abs(t) ** 6, len(a), S, up=(1, 0, 0)); V = V @ euler(0, 0, side * D2R).T; return d.ware(name, (V, F), mat, stages, sharp=None)

def filled(prof, z, m=9):      # the inside of a profile up to the height z (mm): [[r, z], ...], rings from the bottom up
    P = arc(np.array(prof, float), 5); k = P[:, 1] <= z; top = np.interp(z, P[:, 1], P[:, 0]); Q = np.concatenate([P[k], [[top, z]]]) if P[k][-1, 1] < z - 0.05 else P[k]; t = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]); return np.stack([np.interp(np.linspace(0, t[-1], m), t, Q[:, i]) for i in (0, 1)], 1)

class Cup:      # a cup or glass with its drink. level: how high it stands, mm; liquid: its color
    def __init__(c, d, kind, mat, level=None, liquid='#3a1a08', n=32, stages='', gap=0.12, body=True, skin=0.0, liq=None, top=True, meniscus=0.7, rough=0.04, fine=1.45, clear=False):      # clear: one looks through it
        q = CUPS.get(kind) or GLASSES[kind]; c.d, c.q, c.kind = d, q, kind; c.inner = arc(np.array(q['inner'], float), 4); outer = arc(np.array(q['outer'], float), 3)
        def fewer(P, bend=0.10 * fine ** 2, far=26 * fine):
            k = [0]
            for i in range(1, len(P) - 1):
                a, b, e = P[k[-1]], P[i], P[i + 1]
                if abs(math.atan2(*(b - a)[::-1]) - math.atan2(*(e - b)[::-1])) > bend or np.linalg.norm(b - a) > far: k.append(i)
            return P[k + [len(P) - 1]]
        L = np.concatenate([fewer(c.inner), fewer(outer)])[::-1]; c.body = d.ware(kind, lathe(L * MM, n), mat, stages, sharp=50) if body else None
        c.level = level; c.r = lambda z: float(np.interp(z, c.inner[:, 1], c.inner[:, 0]))
        if level:
            P = filled(q['inner'], level); P[:, 0] = np.maximum(0, P[:, 0] - gap); side = lathe(P * MM, n); c.R = P[-1, 0]; m = liq or liquor(liquid, rough, clear); rr = [c.R, c.R - 0.9, c.R - 2.2, c.R * 0.72, c.R * 0.36, 0]; zz = [level + meniscus, level + meniscus * 0.3, level, level, level, level]; T = lathe(np.array([[r, z] for r, z in zip(rr, zz)]) * MM, n) if top else None; P[-1, 1] = level + meniscus; S = merge(lathe(P * MM, n), T)[:2] if top else lathe(P * MM, n); V, F = weld(*S, 2e-6); c.liq = d.ware('liquid', (V, tidy(F)), m, stages, sharp=50)
            zs = np.linspace(float(c.inner[0, 1]), level, 9); d.meta['liq'] = dict(z0=round(float(c.inner[0, 1]) * MM, 4), z1=round(level * MM, 4), r=[[round(float(z) * MM, 4), round((c.r(z) - gap) * MM, 4)] for z in zs])

def liquor(color, rough=0.04, clear=False):      # a drink. clear: water, white wine, spirits: drawn as colored glass
    m = bpy.data.materials.new('liquid'); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF'].inputs; b['Base Color'].default_value = (*lin(color), 1); b['Roughness'].default_value = rough; b['IOR'].default_value = 1.34; b['Transmission Weight'].default_value = 0.0; b['Subsurface Weight'].default_value = 0.0; m['room'] = json.dumps(dict(glass=1, color=color, rough=rough, slot='liquid') if clear else dict(liquid=1, color=color, rough=rough, slot='liquid')); m['solid'] = 0 if clear else 1; return m

def marble(n, ops, half=1.0):      # milk poured on coffee, as it really happens: each drop pushes away what is there, each stroke drags it along. ops, in the order they were done: ('drop', x, y, r, color) or ('pull', x, y, heading, how far, how narrow). -> a raster of colors 0 (coffee) .. 1 (milk)
    g = (np.arange(n) + 0.5) / n * 2 - 1; Y, X = np.meshgrid(g * half, g * half, indexing='ij'); X, Y = X.copy(), Y.copy(); C = np.zeros((n, n)); done = np.zeros((n, n), bool)
    for o in reversed(ops):
        if o[0] == 'drop': _, x, y, r, c = o; dx, dy = X - x, Y - y; q = np.hypot(dx, dy); hit = ~done & (q < r); C[hit] = c; done |= hit; k = np.sqrt(np.maximum(0, 1 - (r / np.maximum(q, 1e-9)) ** 2)); X = np.where(done, X, x + dx * k); Y = np.where(done, Y, y + dy * k)
        else: _, x, y, h, far, thin_ = o; ux, uy = math.cos(h), math.sin(h); s = np.abs((X - x) * -uy + (Y - y) * ux); along = (X - x) * ux + (Y - y) * uy; f = far * np.exp(-s / thin_); X = np.where(done, X, X - ux * f); Y = np.where(done, Y, Y - uy * f)
    return C


# ------------------------------------------------------------------------------------------------ flat ones with corners: trays, slates, boards
class Slab:      # a flat plate w x h (mm) with round corners R. rim: from its edge inward [[inward, height], ...]; the last height is that of its floor. As Vessel: .z(x, y), .film, .low
    def __init__(v, d, w, h, R=12, rim=((0, 9), (1.4, 10.2), (4, 9.0), (9, 6.4), (13, 6.0)), under=((0.4, 7.6), (6, 2.2), (9, 0.4), (11, 0)), color='#26282b', rough=0.4, stages='*', weight=0.15, name='tray', mat=None, n=32, out_=None, bump=0.0, flat=True):
        rim = np.array(rim, float); v.w, v.h, v.rim, v.R = w, h, rim, R; ringat = lambda q, z, m: np.column_stack([rounded(w - 2 * q, h - 2 * q, max(1.0, R - q), m), np.full(m // 4 * 4, z)])
        def sheet(P, m, up=True): k = m // 4 * 4; V = np.concatenate([ringat(q, z, m) for q, z in P] + [[[0, 0, P[-1][1]]]]) * MM; j = np.arange(k); o = (len(P) - 1) * k; F, G = grid(len(P), k, False, True), np.stack([o + (j + 1) % k, o + j, np.full(k, len(V) - 1), np.full(k, len(V) - 1)], 1); return V, np.concatenate([F[:, ::-1], G[:, [1, 0, 2, 3]]]) if up else np.concatenate([F, G])      # (rings from the rim inward: as they come they look down)
        s = Surf(name); m_ = mat or s.out(s.tone(color, 0.5, 1.0, s.noise(20, 4).step(0.2, 0.8, 0.9, 1.12)), rough + s.noise(6, 3, seed=2).step(0.3, 0.8) * 0.1, bump=s.noise(3, 4, seed=3) * bump if bump else None); st = [stages] if isinstance(stages, str) else list(stages); v.top = d.hi(name + '_in', sheet(rim, 96), m_, stages=st); U = [[q, z] for q, z in under]; d.ware(name + '_out', sheet([list(rim[0])] + U, n, False), out_ or paint(color, rough), stages=st, sharp=50); v.low = []
        for s_ in (['', '_b', '_c'] if st == ['*'] else st): S = sheet(np.concatenate([rim, [rim[-1] + [1.2, 0]]]), n); w_ = weight.get(s_, 0.15) if isinstance(weight, dict) else weight; v.low.append(d.lo(name + s_, S, src=[v.top], stages=s_, weight=w_, out=1.2, deep=3.0, U=S[0][S[1]][..., :2], back=True, flat=(color, rough) if flat and not mat else None))
    def z(v, x, y=0.0): q = np.minimum(v.w / 2 - np.abs(np.asarray(x)) / MM, v.h / 2 - np.abs(np.asarray(y)) / MM); return np.interp(q, v.rim[:, 0], v.rim[:, 1]) * MM
    film = Vessel.film
