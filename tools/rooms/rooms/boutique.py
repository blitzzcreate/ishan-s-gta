# A clothes store of the finer kind. Warm plaster; on the left three arched alcoves of clothes, each lit from behind its edge; on the right a paneled wall with bags and knitwear on shelves, a tall mirror and a rail of coats;
# a round stone table with folded sweaters in the middle, shoes on a low stone before two fitting rooms behind velvet, a deep chair for whoever waits, and the till beside them under the name of the place.
# The light comes in layers: a glow over the edge of the lowered ceiling, lines of light one does not see, and small spots that pick out the clothes. The floor between them stays quiet.
import math, random, sys, json
from pathlib import Path
from mathutils import Vector, Matrix
from mathutils.geometry import delaunay_2d_cdt
sys.path.insert(0, str(Path(__file__).resolve().parent.parent)); import parts as P
from parts import At
from garments.racks import shade, rail, pile, doll
ROOM = dict(w=8.8, d=12.4, h=3.5, front=dict(glass=[-2.9, 2.9], sill=0.15, head=2.85, door=[1.45, 2.45], hinge='r'), seed=7)

LOOKS = [
    dict(id='sand', suits=['women', 'boutique'], wall='#f4efe6', wall2='#e6d9c6', wood='#d6bf9f', panel='#b89e80', cloth='#8c4a32', metal='#b3925a', seat='#ece5d8', tile='#ddd2c1', lamp='#ffe9cf', swap={'in a store of jeans or sport': 'hung_jeans_side', ' ': 'hung_tee_side', '  ': 'hung_hoodie_side', '   ': 'hung_flannel_side', '    ': 'hung_jacket_side', '     ': 'hung_puffer_side', '      ': 'hung_joggers_side', '       ': 'hung_knit_side', '        ': 'hung_shirt_side', '         ': 'hung_coat_side'}),      # (what hangs in the place of the rest goes by what the store sells: STOCK in 87_wares.js. It has to be at hand)
    dict(id='moss', suits=['home', 'boutique'], wall='#46594a', wall2='#31412f', wood='#cfae84', panel='#7a5637', cloth='#a9803f', metal='#b3925a', seat='#d9cfb8', tile='#e6dfcf', lamp='#ffe9cf'),
    dict(id='chalk', suits=['modern', 'boutique'], wall='#f3f2ee', wall2='#e9e7e2', wood='#6e665c', panel='#26272a', cloth='#2c2d30', metal='#1d1d1f', seat='#b9b5ad', tile='#2f2f31', lamp='#fff3e4'),
    dict(id='rose', suits=['dress', 'women'], wall='#ecdad0', wall2='#dbb5a6', wood='#c9a27a', panel='#cfa191', cloth='#6d2a35', metal='#c29a62', seat='#ecdcd2', tile='#e4d1c6', lamp='#ffe6cf'),
    dict(id='noir', suits=['tailor', 'men'], wall='#55504a', wall2='#3c3732', wood='#7a5637', panel='#5e4431', cloth='#22303c', metal='#a58350', seat='#6b4a35', tile='#6a635a', lamp='#ffe2bd'),
]
SIZES = dict(armchair=(0.78, 0.80, 0.78), ottoman=(0.5, 0.5, 0.4), stool_low=(0.36, 0.36, 0.46), stool_try=(0.45, 0.45, 0.44), table_side=(0.4, 0.4, 0.5), rug_round=(1.6, 1.6, 0.012), plant_olive=(0.9, 0.9, 1.9), vase_branch=(0.7, 0.6, 1.2), vase_flowers=(0.3, 0.3, 0.45), vase_small=(0.1, 0.1, 0.22), till_shop=(0.32, 0.28, 0.32), card_reader=(0.08, 0.16, 0.06), candle_jar=(0.09, 0.09, 0.1),
    magazine=(0.3, 0.26, 0.02), carafe=(0.1, 0.1, 0.26), tray=(0.34, 0.34, 0.02), steamer=(0.35, 0.35, 1.5), umbrella_stand=(0.26, 0.26, 0.7), extinguisher=(0.17, 0.2, 0.52), sconce=(0.14, 0.18, 0.3, -0.15), books_stack=(0.24, 0.18, 0.12), bag_paper=(0.32, 0.12, 0.36))

PALE, EARTH, SEA, MOSS, WINE, INK = ['#f1ece2', '#e6dccb', '#d9c9b0', '#d8d5cc'], ['#c2a27c', '#a97f58', '#7b553b', '#93533a'], ['#c3ced6', '#8fa3b3', '#4f6579', '#222c3a'], ['#c3c3aa', '#8b936f', '#5a6547', '#2a3428'], ['#dcbab2', '#b36b66', '#6d2a35', '#3a1820'], ['#8c8a87', '#55534f', '#343436', '#17181b']


def arch(a, s, n=22, o=0.0):      # the outline of an arched opening, from its left foot over the top to its right one: a: half its width, s: how high its straight sides are, o: that much larger all round
    return [(-a - o, 0.0), (-a - o, s)] + [(-(a + o) * math.cos(t), s + (a + o) * math.sin(t)) for t in (math.pi * i / n for i in range(1, n))] + [(a + o, s), (a + o, 0.0)]


def pierced(A, a0, a1, z1, holes, deep, mat, inner=None, back=None, r=0.024):      # a wall of plaster with arched openings, every edge of them round. holes: (middle, half its width, how high its straight sides are, its foot). back: what is at the end of it (None: one can go through)
    out = [(a0, 0.0)]
    for c, a, s, z in holes: out += [(c + x, z + q) for x, q in arch(a, s, o=r)] if z == 0 else []
    out += [(a1, 0.0), (a1, z1), (a0, z1)]; V = [Vector(p) for p in out]; E = [(i, (i + 1) % len(V)) for i in range(len(V))]; F = []
    for c, a, s, z in holes:
        if z > 0: ring = [(c + x, z + q) for x, q in arch(a, s, o=r)] + [(c - a - r + (2 * a + 2 * r) * i / 6, z - r) for i in range(6, -1, -1)]; b = len(V); V += [Vector(p) for p in ring]; E += [(b + i, b + (i + 1) % len(ring)) for i in range(len(ring))]; F.append(list(range(b, b + len(ring))))
    v, _e, f, *_x = delaunay_2d_cdt(V, E, [], 1, 1e-5); inside = lambda p: any((abs(p[0] - c) < a + r and z - r < p[1] < z + s) or (p[1] >= z + s and math.hypot(p[0] - c, p[1] - z - s) < a + r) for c, a, s, z in holes if z > 0)
    tri = [t for t in f if not inside([sum(v[i][k] for i in t) / 3 for k in (0, 1)])]; A.mesh('plaster', [(p[0], 0, p[1]) for p in v], tri, mat); steps = [(r * (1 - math.sin(q)), r * (1 - math.cos(q))) for q in (math.pi / 2 * i / 4 for i in range(5))] + [(0.0, deep)]
    for c, a, s, z in holes:
        ring = lambda o: [(x, q) for x, q in arch(a, s, o=o)] + ([(x, -o) for x in (a + o, 0, -a - o)] if z > 0 else []); m = len(ring(0)); W = [(c + x, t, z + q) for o, t in steps for x, q in ring(o)]; k = m if z > 0 else m - 1
        A.mesh('reveal', W, [(j * m + (i + 1) % m, j * m + i, (j + 1) * m + i, (j + 1) * m + (i + 1) % m) for j in range(len(steps) - 1) for i in range(k)], inner or mat, smooth=True, sharp=50)
        if back: q = arch(a, s); A.mesh('niche', [(c + x, deep, z + y) for x, y in q], [tuple(reversed(range(len(q))))], back)


def oval(cx, cy, w, d, r, n=12):      # the outline of a slab with round corners, counterclockwise
    return [(cx + sx * (w / 2 - r) + r * math.cos(a), cy + sy * (d / 2 - r) + r * math.sin(a)) for sx, sy, b in ((1, -1, -90), (1, 1, 0), (-1, 1, 90), (-1, -1, 180)) for a in (math.radians(b + 90 * i / n) for i in range(n + 1))]


def slab(A, name, pts, z0, z1, mat, e=0.006, top=None):      # it lies flat; its upper edge is taken off
    n = len(pts); c = [sum(p[k] for p in pts) / n for k in (0, 1)]; inn = lambda k: [(p[0] - (p[0] - c[0]) / math.hypot(p[0] - c[0], p[1] - c[1]) * k, p[1] - (p[1] - c[1]) / math.hypot(p[0] - c[0], p[1] - c[1]) * k) for p in pts]; R = [(pts, z0), (pts, z1 - e), (inn(e * 0.3), z1 - e * 0.3), (inn(e), z1)]; V = [(*p, z) for q, z in R for p in q]
    A.mesh(name, V, [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(3) for i in range(n)] + [tuple(range(3 * n, 4 * n))], mat, smooth=True, sharp=30)


def two(m): q = json.loads(m['room']); q['two'] = 1; m['room'] = json.dumps(q); return m      # (a curtain is seen from both sides)


def build(K):
    w, d, h = K.w / 2, K.d, K.h; f = P.fixtures(K); P.ghosts(K, SIZES); T = At(K)
    m = dict(K=K, T=T, f=f, w=w, d=d, h=h, r=K.rnd, lime=K.mat('plaster_lime', tint="#f4efe6", slot="wall", bump=0.6), niche=K.mat('plaster_lime', tint='#e6d9c6', slot='wall2'), white=K.paint('#f3efe7', 0.88), ceil=K.paint('#f3efe7', 0.88, slot='ceiling'), oak=K.mat('wood_herringbone', tint='#d6bf9f', slot='wood', rough=0.9), panel=K.mat('wood_oak', tint='#b89e80', slot='panel'), brass=K.paint('#b3925a', 0.24, 1.0, slot='metal'), stone=K.mat('terrazzo', tint='#ddd2c1', slot='tile', rough=0.85), velvet=two(K.mat('plush', tint='#8c4a32', slot='cloth')), black=K.paint('#1b1a19', 0.5), skirt=K.paint('#ece4d6', 0.55, slot='wall'), line=K.glow('#ffe2bd', 6.0, slot='lamp'), mirror=K.paint('#eef0f0', 0.02, 1.0), lens=K.glow('#fff0dc', 9.0), dark=K.paint('#2a2623', 0.7))
    for part in (shell, alcoves, shelves, coats, fitting, till, middle, window, overhead, waiting): part(**m)
    ways(K)
    K.cam('a', (1.95, 0.30, 1.62), (-1.15, 7.4, 1.18), 19); K.cam('b', (1.55, 9.5, 1.62), (-1.6, 1.0, 1.05), 19); K.cam('c', (0.1, 5.0, 1.6), (-4.2, 3.9, 1.2), 24); K.cam('d', (-1.5, 5.4, 1.6), (4.2, 3.9, 1.05), 22); K.cam('e', (0.2, 6.6, 1.6), (-0.4, 12.4, 1.2), 21); K.cam('t', (-0.75, 2.15, 1.40), (0.10, 3.50, 0.80), 34); K.cam('r', (-2.35, 1.55, 1.52), (-4.0, 3.1, 1.22), 30); K.cam('f', (-0.98, 10.75, 1.55), (-1.50, 12.4, 1.15), 20); K.cam('w', (0.3, -2.6, 1.6), (-0.9, 1.6, 1.15), 26)


def shell(K, T, w, d, h, oak, lime, ceil, skirt, stone, brass, f, **_):
    P.sheet(K, 'floor', -w, 0, w, d, 0, oak); P.sheet(K, 'ceil', -w, 0, w, d, h, ceil, False); P.front_wall(K, lime); At(K, -w, 0, 90).face('left', 0, 0, d, h, 0, lime); At(K, w, 0, 270).face('right', -d, 0, 0, h, 0, lime); R = At(K, 0, d); R.face('rear', -w, 0, w, h, 0, lime)
    K.wall([(2.45, 0), (w, 0), (w, d), (-w, d), (-w, 0), (1.45, 0)]); G = At(K, 0, 0, 0); P.along(G, 'skirt', -w, -2.45, 0, P.SKIRT, skirt); P.along(G, 'skirt', -1.45, w, 0, P.SKIRT, skirt)
    T.box('mat', 1.32, 0.10, 0, 2.58, 1.00, 0.009, K.paint('#33302d', 0.95), 0.004); T.box('edge', 1.31, 0.09, 0, 2.59, 1.01, 0.004, brass, 0.001)


BAYS = [(2.72, 0.97), (5.24, 0.97), (7.76, 0.97)]; FACE = 0.53      # the alcoves: where the middle of each is and half its width; how far their wall stands before the wall of the house


def alcoves(K, T, w, h, r, lime, niche, brass, skirt, line, panel, stone, **_):
    y0, y1, x, top = 1.42, 9.06, -w + FACE, h - 0.34; A = At(K, x, 0, 90); pierced(A, y0, y1, top, [(y, a, 1.62, 0.16) for y, a in BAYS], FACE - 0.03, lime, None, niche); K.block(-w, y0, x, y1, top)
    for y, s in ((y0, 180), (y1, 0)): E = At(K, -w, y, s); E.face('end', *((0, 0, FACE, top) if s == 180 else (-FACE, 0, 0, top)), 0, lime)
    P.sheet(K, 'ledge', -w, y0, x, y1, top, lime)
    for a, b in ((y0, BAYS[0][0] - 0.97), (BAYS[0][0] + 0.97, BAYS[1][0] - 0.97), (BAYS[1][0] + 0.97, BAYS[2][0] - 0.97), (BAYS[2][0] + 0.97, y1)): pass
    P.along(A, 'skirt', y0, y1, 0, [[0, 0], [0.012, 0], [0.012, 0.075], [0.004, 0.085], [0, 0.085]], skirt); zr, xr = 1.80, -w + 0.255
    hang = [[('shirt', 3, PALE[0]), ('stripe', 4, PALE[3]), ('blouse', 4, PALE[1]), ('blouse', 3, WINE[0]), ('shirt', 4, SEA[1]), ('blouse', 4, MOSS[1])], [('slip', 3, WINE[2]), ('dress', 4, SEA[3]), ('cable', 4, PALE[1]), ('dress', 3, EARTH[3]), ('knit', 3, EARTH[0]), ('slip', 3, MOSS[3])], [('trousers', 4, EARTH[1]), ('skirt', 4, WINE[1]), ('trousers', 4, INK[2]), ('skirt', 3, MOSS[2]), ('trousers', 4, SEA[2])]]
    for i, (y, a) in enumerate(BAYS):
        K.pipe('rail', [(xr, y - a, zr), (xr, y + a, zr)], 0.0125, brass, 12, res=1); [At(K, xr, y + s * a, 180 if s > 0 else 0, zr).turn('rose', [[0.0125, 0.012], [0.017, 0.010], [0.027, 0.006], [0.028, 0]], 0, 0, 0, brass, 18, 1) for s in (-1, 1)]
        K.mark('rack', x + 0.02, y, zr, 270, id='R%d' % (i + 1), sort='rail', w=2 * a, holds=rail(K, 'R%d' % (i + 1), xr, y - a + 0.03, y + a - 0.03, zr, hang[i], out=((2, 90), (3, 90), (1, 90))[i]))
        # the light hides behind the front edge of the arch, above and at the foot
        K.lamp('panel', x - 0.05, y, 2.50, lm=1700, k=3350, w=0.05, d=1.25, aim=(-w + 0.14, y, 0.95)); K.lamp('panel', x - 0.05, y, 0.185, lm=300, k=3250, w=0.05, d=1.6, aim=(-w + 0.16, y, 0.85))
        for j, (n, dy, up, c, t) in enumerate(((('loafers', -0.70, 0, EARTH[2], -12), ('tote', -0.28, 0, EARTH[1], 10), ('heels', 0.24, 0.11, WINE[2], 18), ('ankle', 0.70, 0, INK[3], -8)), (('flats', -0.72, 0, PALE[2], 14), ('tall', -0.26, 0, INK[3], -10), ('handbag', 0.26, 0.11, WINE[2], 8), ('loafers', 0.72, 0, INK[3], -16)), (('oxfords', -0.68, 0, EARTH[2], 12), ('chunky', -0.16, 0.11, INK[3], -14), ('handbag', 0.30, 0, EARTH[2], 6), ('hat_fedora', 0.70, 0, INK[2], 20)))[i]):      # at the foot of it, some of it on a block
            if up: T.box('block', -w + 0.12, y + dy - 0.19, 0.16, -w + 0.46, y + dy + 0.19, 0.16 + up, stone, 0.005)
            K.put('ware_' + n, -w + 0.30, y + dy, 0.163 + up, 90 + t, solid=False, id='Z%d_%d_0' % (i + 1, j), tint=c)


def shelves(K, T, w, r, panel, brass, line, stone, black, **_):
    x, s0, s1 = w, 1.30, 5.30; A = At(K, w, 0, 270); n = 9; b = 0.036      # (on a wall on the right the place's x runs against the room's y)
    for i in range(n): u, v = -s1 + (s1 - s0) * i / n, -s1 + (s1 - s0) * (i + 1) / n; A.box('board', u + 0.003, -b, 0.09, v - 0.003, 0, 2.66, panel, 0.003, 2)
    A.box('frame', -s1 - 0.02, -b - 0.01, 0, -s1, 0, 2.68, panel, 0.003, 2); A.box('frame', -s0, -b - 0.01, 0, -s0 + 0.02, 0, 2.68, panel, 0.003, 2); A.box('frame', -s1 - 0.02, -b - 0.01, 2.66, -s0 + 0.02, 0, 2.70, panel, 0.003, 0); A.box('foot', -s1, -0.40, 0, -s0, 0, 0.09, panel, 0.004, 0); K.block(w - 0.40, s0, w, s1, 2.0)
    zs = (0.50, 0.94, 1.38, 1.82)
    for z in zs:
        A.box('shelf', -s1 + 0.01, -0.36, z - 0.034, -s0 - 0.01, -b, z, panel, 0.003, 0); A.box('strip', -s1 + 0.05, -0.345, z - 0.040, -s0 - 0.05, -0.330, z - 0.034, line, 0.001); [A.box('hold', y - 0.005, -0.350, z - 0.048, y + 0.005, -b, z - 0.034, brass, 0.001) for y in [-s1 + 0.12 + i * (s1 - s0 - 0.24) / 5 for i in range(6)]]
        K.lamp('panel', w - 0.335, (s0 + s1) / 2, z - 0.046, lm=560, k=3350, w=0.025, d=3.8, aim=(w - 0.16, (s0 + s1) / 2, z - 0.5))
    # bags at eye level, knitwear below, hats above, shoes at the foot
    y = lambda t: s0 + 0.24 + t * (s1 - s0 - 0.48); at = {'S1': [], 'S2': []}
    def ware(id, k, name, t, z, tone, turn=0, dx=0.0): K.put('ware_' + name, w - 0.20 + dx, y(t), z, 270 + turn, solid=False, tint=tone, id=f'{id}_{k}_0')
    for k, (n, t, tone, a) in enumerate((('tote', 0.03, EARTH[1], 8), ('handbag', 0.17, INK[3], -10), ('handbag', 0.30, WINE[2], 14), ('messenger', 0.45, EARTH[2], -6))): ware('S1', k, n, t, zs[2], tone, a); at['S1'].append([n, round(w - 0.40, 3), round(y(t), 3), zs[2], tone])
    for k, (t, z, tone, m) in enumerate(((0.62, 1, PALE[1], 4), (0.75, 1, EARTH[0], 5), (0.88, 1, MOSS[2], 3), (0.10, 1, WINE[2], 4), (0.24, 1, SEA[2], 5), (0.38, 1, PALE[3], 3))): pile(K, 'S2', k, w - 0.20, y(t), zs[z], 270, m, tone); at['S2'].append(['knit', round(w - 0.40, 3), round(y(t), 3), zs[z] + 0.1, tone])
    at['S3'] = []
    for k, (n, t, z, tone) in enumerate((('hat_wide', 0.60, 3, EARTH[1]), ('hat_fedora', 0.74, 3, INK[2]), ('hat_beret', 0.86, 3, WINE[2]), ('scarf', 0.96, 3, EARTH[0]), ('loafers', 0.62, 2, EARTH[2]), ('heels', 0.74, 2, INK[3]), ('ankle', 0.88, 2, EARTH[2]))): ware('S3', k, n, t, zs[z], tone, r.uniform(-12, 12)); at['S3'].append([n, round(w - 0.40, 3), round(y(t), 3), zs[z], tone])
    for k, t in enumerate((0.05, 0.20, 0.36, 0.52, 0.68, 0.84, 0.97)): pile(K, 'X1', k, w - 0.20, y(t), zs[0], 270, (3, 5, 4, 2, 5, 3, 4)[k], (INK[1], PALE[0], EARTH[3], SEA[3], PALE[2], INK[2], MOSS[1])[k], fine=False)
    for k, (n, t) in enumerate((('tall', 0.08), ('ankle', 0.24), ('loafers', 0.40), ('chunky', 0.56), ('oxfords', 0.72), ('heels', 0.88))): K.put('ware_' + n, w - 0.22, y(t), 0.092, 270 + r.uniform(-10, 10), solid=False, tint=(INK[3], EARTH[1], WINE[2], INK[3], EARTH[2], PALE[2])[k], id=f'X2_{k}_0')
    K.put('vase_small', w - 0.17, y(0.46), zs[3], solid=False); K.put('books_stack', w - 0.18, y(0.10), zs[3], h=275, solid=False); K.put('candle_jar', w - 0.20, y(0.22), zs[3], solid=False)
    K.mark('rack', w - 0.38, y(0.24), zs[2], 90, id='S1', sort='shelf', w=1.9, holds=at['S1']); K.mark('rack', w - 0.38, y(0.76), zs[2], 90, id='S3', sort='shelf', w=1.5, holds=at['S3']); K.mark('rack', w - 0.38, y(0.24), zs[1], 90, id='S2', sort='shelf', w=0.6, holds=at['S2'])


def coats(K, T, w, r, brass, panel, mirror, lime, **_):
    y, hh, a = 6.02, 2.20, 0.48; A = At(K, w, 0, 270); A.mold('frame', [(-y + a, 0, 0.05), (-y + a, 0, 0.05 + hh), (-y - a, 0, 0.05 + hh), (-y - a, 0, 0.05)], (0, -1, 0), [[0, 0], [0, 0.030], [0.004, 0.034], [0.018, 0.034], [0.022, 0.028], [0.022, 0.012]], brass, closed=True); A.face('mirror', -y - a, 0.05, -y + a, 0.05 + hh, -0.012, mirror); K.mark('mirror', w - 0.012, y, 0.05 + hh / 2, 270, w=2 * a, hh=hh)
    y0, y1, z, x = 6.95, 9.15, 1.80, w - 0.30; K.pipe('rail', [(w, y0, z), (x, y0, z), (x, y1, z), (w, y1, z)], 0.0125, brass, 12, res=1); [At(K, w, q, 270, z).turn('rose', [[0.0125, 0.012], [0.017, 0.010], [0.027, 0.006], [0.028, 0]], 0, 0, 0, brass, 18, 1) for q in (y0, y1)]; A.box('shelf', -y1 - 0.04, -0.40, z + 0.24, -y0 + 0.04, 0, z + 0.276, panel, 0.003, 0)
    K.mark('rack', x - 0.28, (y0 + y1) / 2, z, 90, id='R4', sort='rail', w=y1 - y0, holds=rail(K, 'R4', x, y0 + 0.02, y1 - 0.02, z, [('coat', 3, EARTH[0]), ('coat', 3, INK[2]), ('blazer', 4, SEA[3]), ('coat', 3, PALE[2]), ('blazer', 4, MOSS[2]), ('blazer', 4, INK[3])], 0.050, out=(4, 270))); K.block(w - 0.56, y0 - 0.02, w, y1 + 0.02, 2.0)
    for i, (n, t, c) in enumerate((('hat_wide', 0.2, INK[3]), ('hat_fedora', 0.5, EARTH[1]), ('bag', 0.8, None))): K.put('bag_paper' if n == 'bag' else 'ware_' + n, w - 0.20, y0 + (y1 - y0) * t, z + 0.276, 270 + r.uniform(-15, 15), solid=False, **(dict(tint=c) if c else {}))


CABINS = [(-3.42, 0.98), (-1.36, 0.98)]; YF = 10.35      # the fitting rooms: the middle of each and half its width; where their wall stands


def fitting(K, T, w, d, r, lime, niche, white, brass, velvet, mirror, lens, skirt, panel, f, **_):
    x1, z1 = -0.30, 2.86; A = At(K, 0, YF); pierced(A, -w, x1, z1, [(x, 0.62, 1.80, 0) for x, a in CABINS], 0.13, lime); B = At(K, 0, YF + 0.13, 0); s = [(-x1, -(CABINS[1][0] + 0.62)), (-(CABINS[1][0] - 0.62), -(CABINS[0][0] + 0.62)), (-(CABINS[0][0] - 0.62), w)]
    for a, b in s: B.face('inner', a, 0, b, z1, 0, niche)
    for x, a in CABINS: B.face('inner', -x - 0.62, 2.42, -x + 0.62, z1, 0, niche)
    mid = (CABINS[0][0] + CABINS[1][0]) / 2; T.box('between', mid - 0.05, YF + 0.13, 0, mid + 0.05, d, z1, niche, 0); T.box('side', x1 - 0.12, YF + 0.10, 0, x1, d, z1, lime, 0.003); T.box('lid', -w, YF, z1, x1, d, z1 + 0.07, white, 0.004); K.wall([(mid, YF + 0.1), (mid, d)]); K.wall([(x1 - 0.06, YF), (x1 - 0.06, d)])
    for q in ((-w, CABINS[0][0] - 0.62), (CABINS[0][0] + 0.62, CABINS[1][0] - 0.62), (CABINS[1][0] + 0.62, x1)): P.along(A, 'skirt', *q, 0, P.SKIRT, skirt); K.wall([(q[0], YF + 0.06), (q[1], YF + 0.06)])
    for i, (x, a) in enumerate(CABINS):
        y0 = YF + 0.13; A = At(K, x, d); A.mold('frame', [(0.44, 0, 0.06), (0.44, 0, 2.20), (-0.44, 0, 2.20), (-0.44, 0, 0.06)], (0, -1, 0), [[0, 0], [0, 0.030], [0.004, 0.034], [0.018, 0.034], [0.022, 0.028], [0.022, 0.012]], brass, closed=True); A.face('mirror', -0.44, 0.06, 0.44, 2.20, -0.012, mirror); K.mark('mirror', x, d - 0.012, 1.13, 180, w=0.88, hh=2.14)
        for s in (-1, 1): A.box('tube', s * 0.545 - 0.016, -0.05, 0.42, s * 0.545 + 0.016, -0.012, 1.98, lens, 0.012); A.box('back', s * 0.545 - 0.022, -0.014, 0.40, s * 0.545 + 0.022, 0, 2.00, brass, 0.002); K.lamp('panel', x + s * 0.545, d - 0.07, 1.20, lm=620, k=3400, w=0.05, d=1.5, aim=(x + s * 0.2, d - 1.0, 1.2))
        K.lamp('spot', x, y0 + 0.75, z1 - 0.02, lm=900, k=3200, deg=95, soft=0.8, r=0.05); T.turn('downlight', [[0.055, 0.0], [0.058, -0.004], [0.045, -0.006], [0.040, 0.0]], x, y0 + 0.75, z1, f['white'], 20); T.turn('lens', [[0.0, -0.001], [0.040, -0.001]], x, y0 + 0.75, z1, lens, 16)
        S = At(K, x - a + 0.02 if i == 0 else mid + 0.05, 0, 90); [P.hook(S, f, y0 + 0.55 + j * 0.16, 1.68) for j in range(3)]; K.put('stool_low', x + 0.62, d - 0.34, h=200); K.put('rug_round', x, y0 + 0.95, 0.001, s=0.62, solid=False)
        # the curtain hangs drawn to one side; it is pulled shut along its rod
        c0 = x - 0.72; g = At(K, c0, y0 + 0.095); K.pipe('rod', [(x - a + 0.02, y0 + 0.095, 2.52), (x + a - 0.03, y0 + 0.095, 2.52)], 0.012, brass, 10, res=1); n, fold = 72, 9; V, F = [], []; rr = random.Random(5 + i); ph = [rr.uniform(0.75, 1.25) for _ in range(fold + 1)]
        for j, q in enumerate((1.0, 0.985, 0.9, 0.62, 0.32, 0.03, 0.0)):
            for k in range(n + 1): u = k / n * fold; b = int(min(u, fold - 1e-6)); t = u * math.tau; V.append((0.46 * k / n + math.cos(t) * 0.006 * (1 - q), -math.sin(t) * (0.034 + 0.020 * (1 - q)) * ph[b] + 0.012 * math.sin(u * 0.7 + q * 2) * (1 - q), 0.015 + 2.49 * q))
        for j in range(6): F += [(j * (n + 1) + k + 1, j * (n + 1) + k, (j + 1) * (n + 1) + k, (j + 1) * (n + 1) + k + 1) for k in range(n)]
        o = g.mesh('curtain', V, F, velvet, smooth=True, sharp=80); o['part'] = 'curtain%d' % (i + 1); o.data.transform(Matrix.Translation((-c0, -(y0 + 0.095), 0))); o.location = (c0, y0 + 0.095, 0)
        K.mark('fit', x, y0 + 0.92, 0, 0, id='F%d' % (i + 1), w=2 * a, d=d - y0, curtain='curtain%d' % (i + 1), shut=3.13)


def till(K, T, w, d, r, lime, stone, black, brass, panel, white, f, line, dark, **_):
    x0, x1, y0, y1 = 0.62, 3.22, 9.98, 10.66; pts = oval((x0 + x1) / 2, (y0 + y1) / 2, x1 - x0, y1 - y0, 0.30, 14); n = len(pts); L = [0]
    for i in range(n): a, b = pts[i], pts[(i + 1) % n]; L.append(L[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
    # its front is fluted: a row of half round ribs that goes round the corners as well
    m = round(L[-1] / 0.044); V, F, q = [], [], 5; at = lambda s: next(((lambda t: (pts[i][0] + (pts[(i + 1) % n][0] - pts[i][0]) * t, pts[i][1] + (pts[(i + 1) % n][1] - pts[i][1]) * t, i))((s - L[i]) / (L[i + 1] - L[i] or 1)) for i in range(n) if s <= L[i + 1] + 1e-9)); cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    for i in range(m * q): s = i / (m * q) * L[-1]; x, y, k = at(s); a, b = pts[k], pts[(k + 1) % n]; e = Vector((b[1] - a[1], a[0] - b[0])).normalized(); o = 0.013 * abs(math.sin(math.pi * (i % q) / q)) ** 0.75 - 0.013; V += [(x + e.x * o, y + e.y * o, 0.07), (x + e.x * o, y + e.y * o, 0.93)]
    N = m * q; T.mesh('counter', V, [(2 * i, 2 * ((i + 1) % N), 2 * ((i + 1) % N) + 1, 2 * i + 1) for i in range(N)], lime, smooth=True, sharp=70); slab(T, 'foot', oval(cx, cy, x1 - x0 - 0.10, y1 - y0 - 0.10, 0.25), 0, 0.075, black, 0.001); slab(T, 'top', oval(cx, cy, x1 - x0 + 0.03, y1 - y0 + 0.03, 0.315, 16), 0.93, 0.965, stone, 0.005)
    K.block(x0, y0, x1, y1, 0.97); K.mark('order', 1.75, y0 - 0.5, 0.965, 0, at=[1.62, y0 + 0.24]); K.mark('stand', 1.95, y1 + 0.42, 0, 180, role='clerk'); z = 0.965
    K.put('till_shop', 2.62, 10.34, z, h=0 + 8, solid=False); K.put('card_reader', 2.18, 10.16, z, h=172, solid=False); K.put('vase_flowers', 0.98, 10.36, z, solid=False); K.put('candle_jar', 1.26, 10.44, z, solid=False); K.put('bag_paper', 3.00, 10.42, z, h=165, s=0.72, solid=False); T.box('tissue', 1.44, 10.30, z, 1.94, 10.58, z + 0.012, white, 0.002); T.box('tissue', 1.46, 10.31, z + 0.012, 1.95, 10.60, z + 0.017, K.paint('#efe6da', 0.8), 0.001)
    T.box('box', 1.50, 10.36, z + 0.017, 1.80, 10.56, z + 0.095, K.paint('#e4d8c6', 0.6), 0.002); T.box('ribbon', 1.63, 10.359, z + 0.0165, 1.645, 10.561, z + 0.096, K.paint('#2b2522', 0.45), 0.0004)
    for q in range(5): T.box('flat', 2.60 + 0.004 * q, 10.10 - 0.006 * (q % 3), z + 0.007 * q, 2.90 + 0.006 * (q % 2), 10.24 + 0.003 * q, z + 0.007 * (q + 1), K.paint(('#e9e2d4', '#e3dbcc')[q % 2], 0.75), 0.001)      # (paper bags, still flat)
    A = At(K, w, 0, 270); P.board(A, 'art1', -10.95, 1.62, 1.02, 1.34, brass, frame=0.020, deep=0.030, passe=0.12); K.put('picture_light', w - 0.09, 10.95, 2.40, h=270, solid=False); K.lamp('spot', w - 0.30, 10.95, 2.42, lm=420, k=3000, deg=95, soft=0.9, r=0.03, aim=(w, 10.95, 1.5))
    # behind it: the name, a board with bags ready to be filled, a door to the stock
    R = At(K, 0, d); R.pic('name', 1.92, 2.36, 1.9, 0.42, -0.012); K.lamp('panel', 1.92, d - 0.30, 3.02, lm=1300, k=3250, w=2.4, d=0.05, aim=(1.92, d, 1.7)); R.box('board', 0.55, -0.30, 1.18, 3.30, 0, 1.215, panel, 0.003, 0); R.box('strip', 0.62, -0.285, 1.172, 3.23, -0.272, 1.18, line, 0.001); K.lamp('panel', 1.92, d - 0.27, 1.165, lm=420, k=3250, w=2.5, d=0.02, aim=(1.92, d - 0.05, 0.4))
    R.box('low', 0.55, -0.42, 0.06, 3.30, 0, 0.74, panel, 0.004, 2); [R.box('gap', 0.55 + 0.6875 * i - 0.0015, -0.4215, 0.08, 0.55 + 0.6875 * i + 0.0015, -0.41, 0.72, dark, 0) for i in range(1, 4)]; [R.box('grip', 0.55 + 0.6875 * (i + 0.5) - 0.05, -0.432, 0.67, 0.55 + 0.6875 * (i + 0.5) + 0.05, -0.418, 0.68, brass, 0.002) for i in range(4)]; R.box('top', 0.54, -0.43, 0.74, 3.31, 0, 0.765, stone, 0.004); K.block(0.55, d - 0.43, 3.30, d, 0.77)
    for i, (x, s) in enumerate(((0.82, 1.0), (1.18, 0.86), (1.52, 0.74), (2.90, 1.0))): K.put('bag_paper', x, d - 0.16, 1.215, h=180 + r.uniform(-14, 14), s=s, solid=False)
    pile(K, 'X3', 0, 2.05, d - 0.20, 0.766, 180, 3, PALE[1]); pile(K, 'X3', 1, 2.42, d - 0.21, 0.766, 176, 4, EARTH[1]); K.put('ware_handbag', 2.30, d - 0.16, 1.215, 186, solid=False, tint=EARTH[2]); K.put('books_stack', 2.85, d - 0.2, 0.766, h=170, solid=False)
    P.door(R, 3.52, 4.24, 2.12, lime, brass, frame=lime, rows=((0.04, 0.97),), hinge='r'); P.switch(R, f, 3.42, 1.12, 2); P.exit_sign(R, f, 3.88, 2.36)


def middle(K, T, w, r, stone, brass, lime, panel, **_):
    x, y = 0.02, 3.62; K.turn('foot', [[0.30, 0], [0.315, 0.012], [0.30, 0.035], [0.21, 0.13], [0.172, 0.32], [0.172, 0.50], [0.215, 0.645], [0.31, 0.700]], x, y, 0, stone, 48); K.turn('top', [[0.55, 0.700], [0.655, 0.706], [0.678, 0.720], [0.682, 0.736], [0.676, 0.750], [0.660, 0.756], [0.0002, 0.756]], x, y, 0, stone, 72); K.block(x - 0.5, y - 0.5, x + 0.5, y + 0.5, 0.76); hold = []
    for k, (a, q, n, tone) in enumerate(((262, 0.43, 5, PALE[1]), (322, 0.44, 4, EARTH[0]), (18, 0.42, 6, WINE[2]), (80, 0.44, 3, PALE[3]), (142, 0.43, 5, SEA[2]), (204, 0.44, 4, MOSS[1]))): t = math.radians(a); px, py = x + q * math.cos(t), y + q * math.sin(t); pile(K, 'T1', k, px, py, 0.757, 90 - a + r.uniform(-7, 7), n, tone); hold.append(['knit', round(px, 3), round(py, 3), 0.95, tone])
    K.put('vase_branch', x + 0.02, y + 0.02, 0.757, solid=False); K.mark('rack', x, y, 0.756, 0, id='T1', sort='table', w=1.36, holds=hold)
    # a rail that hangs from the ceiling, and a low stone with shoes and a bag
    x, y0, y1, z = 0.42, 5.55, 7.35, 1.70; [K.pipe('rod', [(x, q, z), (x, q, 3.28)], 0.0085, brass, 10, res=1) for q in (y0 + 0.12, y1 - 0.12)]; [T.turn('rose', [[0.0, -0.014], [0.034, -0.012], [0.036, 0]], x, q, 3.28, brass, 20) for q in (y0 + 0.12, y1 - 0.12)]; K.pipe('rail', [(x, y0, z), (x, y1, z)], 0.0125, brass, 12, res=1); [K.turn('end', [[0.0, -0.016], [0.014, -0.010], [0.016, 0], [0.014, 0.010], [0, 0.016]], x, q, z, brass, 14) for q in (y0, y1)]
    K.mark('rack', x, (y0 + y1) / 2, z, 270, id='R5', sort='rail', both=1, w=y1 - y0, holds=rail(K, 'R5', x, y0 + 0.03, y1 - 0.03, z, [('knit', 3, WINE[1]), ('blouse', 4, PALE[0]), ('slip', 3, INK[3]), ('skirt', 3, EARTH[1]), ('roll', 4, INK[3]), ('shirt', 3, PALE[3])], 0.050, out=(3, 270))); K.block(x - 0.26, y0, x + 0.26, y1, 1.75)
    px, py = 0.42, 8.08; slab(T, 'plinth', oval(px, py, 0.98, 0.50, 0.25, 16), 0, 0.38, stone, 0.008); K.block(px - 0.46, py - 0.24, px + 0.46, py + 0.24, 0.38); hold = []
    for k, (n, dx, dy, a, tone) in enumerate((('heels', -0.30, 0.02, 200, WINE[2]), ('tote', 0.02, 0.08, 168, EARTH[1]), ('loafers', 0.31, -0.02, 160, INK[3]))): K.put('ware_' + n, px + dx, py + dy, 0.381, a, solid=False, tint=tone, id=f'P1_{k}_0'); hold.append([n, round(px + dx, 3), round(py - 0.1, 3), 0.44, tone])
    K.mark('rack', px, py, 0.38, 0, id='P1', sort='table', w=0.95, holds=hold)


def window(K, T, w, stone, **_):      # mannequins on a low stone behind the glass
    slab(T, 'platform', oval(-1.02, 0.84, 3.50, 1.06, 0.20, 10), 0, 0.13, stone, 0.007); K.block(-2.77, 0.31, 0.73, 1.37, 0.13)
    doll(K, 'M1', 'doll_a', -2.36, 0.80, 0.131, 168, (WINE[2], WINE[3], INK[3])); doll(K, 'M2', 'doll_b', -0.60, 0.96, 0.131, 188, (EARTH[0], PALE[0], INK[2], INK[3])); doll(K, 'M3', 'doll_c', 0.30, 0.78, 0.131, 207, (SEA[3], PALE[0], PALE[1], EARTH[2]))
    T.box('cube', -1.74, 0.86, 0.13, -1.26, 1.30, 0.13 + 0.418, stone, 0.006); doll(K, 'M5', 'doll_g', -1.50, 0.98, 0.131, 176, (MOSS[2], PALE[2], INK[3]))      # one of them sits
    doll(K, 'M6', 'doll_h', 3.62, 0.78, 0.0, 205, (MOSS[3], PALE[0], EARTH[3]))      # and a tailor's dummy beside the door
    K.put('umbrella_stand', 2.72, 0.32)


def waiting(K, T, w, r, **_):      # where somebody waits, looking toward the curtains
    K.put('rug_round', -1.12, 9.10, 0.001, s=1.06, solid=False); K.put('armchair', -1.18, 8.86, h=352); K.put('ottoman', -0.38, 9.22, h=20); K.put('table_side', -1.92, 8.82); K.put('magazine', -1.94, 8.84, 0.5, h=30, solid=False); K.put('carafe', -1.83, 8.74, 0.5, solid=False); K.mark('seat', -1.18, 8.86, 0.42, 352, sort='sofa', at=[-1.12, 9.62]); K.put('plant_olive', -4.0, 0.98, h=30, s=0.92); K.put('steamer', 0.14, 11.85, h=200)
    K.put('ware_handbag', -0.40, 9.20, 0.434, 205, solid=False, tint=INK[3]); K.put('bag_paper', -0.62, 8.66, 0, h=160, solid=False)      # (somebody has been here before)
    doll(K, 'M4', 'doll_d', -1.42, 4.05, 0.0, 128, (PALE[1], EARTH[2], INK[3]))      # one mannequin stands in the room


def overhead(K, T, w, d, h, ceil, f, black, lens, lime, brass, **_):
    cx, cy, a, b, z = 0.28, 5.55, 5.9, 8.1, h - 0.27; pts = oval(cx, cy, a, b, 0.55, 12); n = len(pts); T.mesh('raft', [(*p, z) for p in pts] + [(*p, z + 0.07) for p in pts], [tuple(reversed(range(n)))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], ceil, smooth=True, sharp=40)      # a lowered ceiling; the light that lies on it shines up past its edge
    for x, y, p, q in ((cx, cy - b / 2 + 0.07, a - 1.3, 0.04), (cx, cy + b / 2 - 0.07, a - 1.3, 0.04), (cx - a / 2 + 0.07, cy, 0.04, b - 1.3), (cx + a / 2 - 0.07, cy, 0.04, b - 1.3)): K.lamp('panel', x, y, z + 0.085, lm=950 * max(p, q), k=3200, w=p, d=q, aim=(x + (x - cx) * 0.06, y + (y - cy) * 0.06, h + 0.6))
    zt = z - 0.03; A = lambda x, y, zz, k=1.0, g=36: None
    P.track(K, (-1.95, 1.75), (-1.95, 9.25), zt, [(0.02, (-4.10, 2.30, 1.25), 1.1), (0.13, (-4.10, 2.95, 1.0), 1.0), (0.22, (-4.1, 3.4, 1.2), 0.8), (0.36, (-4.10, 4.75, 1.15), 1.1), (0.48, (-4.10, 5.45, 0.9), 1.0), (0.57, (-4.1, 5.95, 1.2), 0.8), (0.70, (-4.10, 7.25, 1.05), 1.1), (0.81, (-4.10, 7.95, 0.9), 1.0), (0.93, (-1.2, 9.0, 0.5), 0.8, 44)], black, lens, 1750, 3300, 33)
    P.track(K, (2.35, 1.75), (2.35, 9.25), zt, [(0.03, (4.2, 1.9, 1.1), 1.0), (0.15, (4.2, 2.9, 1.0), 1.0), (0.27, (4.2, 3.9, 1.2), 1.0), (0.39, (4.2, 4.8, 0.9), 0.9), (0.55, (3.4, 6.0, 0.6), 0.6), (0.72, (4.1, 7.3, 1.15), 1.15), (0.83, (4.1, 8.0, 1.0), 1.0), (0.94, (4.1, 8.8, 1.1), 1.0)], black, lens, 1650, 3300, 34)
    P.track(K, (0.20, 1.95), (0.20, 9.15), zt, [(0.02, (0.12, 0.80, 1.25), 1.2, 30), (0.06, (-1.02, 0.95, 1.2), 1.3, 30), (0.10, (-2.05, 0.8, 1.2), 1.3, 30), (0.19, (0.0, 3.5, 0.75), 1.2, 32), (0.30, (0.05, 3.75, 0.8), 0.9, 34), (0.47, (0.42, 6.0, 1.2), 1.1), (0.72, (0.42, 6.95, 1.1), 1.1), (0.86, (0.42, 8.08, 0.4), 1.0, 28), (0.97, (1.7, 10.3, 0.95), 1.2, 38)], black, lens, 1700, 3300, 33)
    for x, y in ((-2.3, 0.75), (1.95, 0.75), (-0.2, 9.95), (2.4, 11.4)): T.turn('downlight', [[0.055, 0.0], [0.058, -0.004], [0.045, -0.006], [0.040, 0.0]], x, y, h, f['white'], 20); T.turn('lens', [[0.0, -0.001], [0.040, -0.001]], x, y, h, lens, 16); K.lamp('spot', x, y, h - 0.02, lm=750, k=3350, deg=85, soft=0.8, r=0.04)
    for x, y, q in ((-1.3, 3.0, z), (1.6, 3.0, z), (-1.3, 7.6, z), (1.6, 7.6, z), (3.8, 11.2, h)): P.sprinkler(K, f, x, y, q)
    P.smoke(K, f, 1.1, 5.2, z); P.camera(K, f, 3.9, 0.45, h); P.camera(K, f, 0.2, 11.9, h); G = At(K, 0, 0, 0); P.exit_sign(G, f, -1.95, 3.08); P.vent(At(K, w, 0, 270), f, -10.9, 3.12, 0.6, 0.22); P.vent(At(K, -w, 0, 90), f, 0.72, 3.12, 0.6, 0.22); P.outlet(At(K, w, 0, 270), f, -9.72); P.thermostat(At(K, w, 0, 270), f, -9.72, 1.5); K.put('extinguisher', w - 0.10, 9.95, 0.35, h=270, solid=False)


def ways(K):
    W = lambda *p: K.mark('way', 0, 0, pts=[list(q) for q in p]); a, b, c, d, e, f, g = (1.95, 1.9), (1.75, 5.0), (1.8, 7.6), (1.75, 9.4), (-2.6, 5.2), (-2.55, 7.7), (-2.72, 9.55)
    W((1.95, 0.0), a, b, c, d); W(a, (-1.0, 1.95), (-2.65, 2.7), e, f, g); W(b, (-0.6, 5.05), e); W(f, (-0.6, 8.0), (-0.45, 8.5), (0.15, 8.75), d); W(g, (-3.42, 9.95), (-3.42, 11.2)); W(g, (-1.36, 9.98), (-1.36, 11.2)); W(d, (3.55, 9.55), (3.62, 11.1), (1.95, 11.1)); W(a, (3.2, 2.4), (3.2, 4.6), b); W(b, (3.15, 6.3), (3.1, 8.1), d)
    for x, y, h in ((-2.75, 3.0, 270), (-2.72, 5.5, 270), (3.25, 2.3, 90), (3.10, 8.0, 90), (0.05, 2.45, 0), (1.35, 6.4, 270), (-2.7, 7.9, 270)): K.mark('idle', x, y, 0, h, role='browse')
    K.mark('idle', 1.75, 9.42, 0, 0, role='queue', n=1); K.mark('idle', 1.80, 8.55, 0, 0, role='queue', n=2); K.mark('stand', 2.1, 5.3, 0, 200, role='clerk')
