# Santa's workshop, upstairs at the corner of the center court, after two photographs of it: a cabin of broad brown planks between heavy posts with arched braces, round windows, each a black gear with a snowflake of wood in it, a fireplace of river stones under a thick timber, a tall fir
# full of balls, and on a shaggy red rug an armchair in blue and gold. In the other half the toy maker's bench, shelves with what comes from it, a table with a train that runs through the snow, a letter box. Along the court the glass goes on beyond the cabin: there, too narrow to walk in, lies a village in the snow.
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent)); import dining as D, fronts as FR, parts as P, stores as S, toys as T
from dining import to
from mathutils import Matrix

DEEP, H, XW, XE, XB, YB = 9.6, 3.9, -7.005, 7.2, -5.75, 22.3      # the cabin; XB: how deep the village behind the glass is, YB: how far it goes
Q = S.store('snowflake_lane_factory', door=(-1.8, 1.8)); O = [[XW, 0], [XE, 0], [XE, DEEP], [XB, DEEP], [XB, YB], [XW, YB]]; CLOSED = [1, 2, 3, 4]
WHEELS_S, WHEELS_W, ZR, RR = (-4.45, 4.45), (2.25, 6.65), 1.62, 1.20      # the round windows of the two fronts (mall_stores.jsonl has them at the same places), how high their middles lie, how large they are
SANTA, LOOK = (-4.72, 6.72), 133      # the armchair, and which way it looks
ROOM = dict(w=14.49, d=YB, h=H, seed=1225, panes=[], outline=O, front=dict(Q['front'], filled=1, sides=[dict(a=[XE, 0], b=[XW, 0], z0=0, z1=3.2), dict(a=[XW, 0], b=[XW, YB], z0=0, z1=3.2)]))
LOOKS = [dict(id='santa', suits=['toys'], letters=0, nameInk='#f4f1ea', lamps=0.5)]      # (lamps: half as bright as a store, or the red of the rug turns pale)
BALLS = ('#7d2a8c', '#1f8f86', '#2347a8', '#d9a63f', '#c2322b', '#dfe1e6', '#d9568c', '#c2322b'); ZS = (0.12, 0.56, 1.00, 1.42, 1.82); rad = math.radians


def build(K):
    f = P.fixtures(K); m = dict(floor=K.mat('wood_floor_worn', tint='#b3c3ff', size=2.4, rough=1.1), wall=K.mat('wood_floor_dark', tint='#fff2e4', turn=90, size=2.1), ceil=K.mat('wood_floor_dark', tint='#f4e3d2', size=2.1), post=K.mat('wood_walnut', tint='#fff0de', rough=1.0), night=K.paint('#1d3f78', 0.9), hill=K.paint('#5f86bd', 0.9), hill2=K.paint('#a9c4e4', 0.9),
        black=K.paint('#1b1a1a', 0.6, name='black'), white=K.paint('#efece4', 0.7), snow=K.mat('plaster_smooth', tint='#f3f7ff', rough=1.0), mortar=K.paint('#2b2b2d', 0.95), slab=K.mat('concrete_wall', tint='#d3d0ca'), soot=K.paint('#15110e', 1.0), blue=K.mat('velvet', tint='#24438c'), gold=K.paint('#d29a3a', 0.35, 0.55), red=K.mat('velvet', tint='#c01a26'), rug=K.mat('wool', tint='#c21826', size=0.5), pile=K.mat('wool', tint='#7e1019', size=0.5),
        pale=K.mat('wood_oak', tint='#e0b886'), steel=K.paint('#b9bcc0', 0.35, 0.9), green=K.paint('#2f5a3a', 0.8), brass=K.paint('#c79a4a', 0.3, 0.9), lit=K.glow('#ffd58a', 5), lens=K.glow('#ffe2b8', 12), soft=K.glow('#fff0dc', 5), crimson=K.paint('#b3141f', 0.42), cream=K.paint('#f2ede2', 0.55), pine=K.paint('#1f6a45', 0.5), navy=K.paint('#2a4f9c', 0.45), foil=K.paint('#d8a83c', 0.35, 0.5))
    S.shell(K, O, m['floor'], {3: m['night'], 4: m['night'], 'all': m['wall']}, m['ceil'], CLOSED, H=H); own(K, m); planks(K, m); timbers(K, m); fireplace(K, m); santa(K, m); photo(K, m); shop(K, m); bench(K, m); village(K, m); overhead(K, m, f); marks(K); S.knit(K); P.wear(K, 0.08); P.tidy(K)
    K.cam('a', (0.5, 0.9, 1.62), (-4.7, 7.4, 1.35), 23); K.cam('b', (-1.9, 4.3, 1.5), (-5.3, 7.9, 1.45), 21); K.cam('c', (-1.6, 1.6, 1.6), (5.6, 7.0, 1.15), 22); K.cam('d', (3.0, 3.0, 1.6), (7.0, 3.6, 1.25), 21); K.cam('e', (-12.2, 14.6, 1.6), (-6.3, 15.2, 1.35), 24); K.cam('f', (0.0, -6.0, 1.62), (0.0, 6.0, 1.55), 24)


# ------------------------------------------------------------------------- what is there more than once
def bar(A, x0, z0, x1, z1, w, y0, y1, mat, e=0.004):      # a board on edge from one point to another; e: 0: six plain sides, for thin ones
    l = math.hypot(x1 - x0, z1 - z0); a, b = -(z1 - z0) / l * w / 2, (x1 - x0) / l * w / 2; q = [(x0 - a, z0 - b), (x1 - a, z1 - b), (x1 + a, z1 + b), (x0 + a, z0 + b)]
    if e: A.prism('bar', 1, q, y0, y1, mat, e)
    else: A.mesh('bar', [(x, y0, z) for x, z in q] + [(x, y1, z) for x, z in q], [(0, 1, 2, 3), (7, 6, 5, 4), (1, 0, 4, 5), (2, 1, 5, 6), (3, 2, 6, 7), (0, 3, 7, 4)], mat)


def flake(A, R, w, t, mat, e=0.004, branch=((0.34, 0.17), (0.55, 0.27), (0.77, 0.22))):      # six arms with three pairs of twigs each, round a ring
    for i in range(6):
        g = rad(60 * i + 90); c, s = math.cos(g), math.sin(g); bar(A, c * R * 0.11, s * R * 0.11, c * R, s * R, w, -t, t, mat, e)
        for r, l in branch: [bar(A, c * R * r, s * R * r, c * R * r + math.cos(g + k) * R * l, s * R * r + math.sin(g + k) * R * l, w * 0.86, -t * 0.9, t * 0.9, mat, e) for k in (rad(52), -rad(52))]
    ring(A.K, 'hub', R * 0.15, R * 0.085, t * 1.15, mat, 24 if e else 10)


def ring(K, name, r0, r1, t, mat, n, teeth=0, deep=0.0):      # a flat ring that stands upright, its inner edge smooth or with teeth
    N = teeth * 4 if teeth else n; V, F = [], []
    for i in range(N): g = 2 * math.pi * i / N; q = r1 - (deep if teeth and i % 4 in (1, 2) else 0); V += [(math.cos(g) * r, y, math.sin(g) * r) for r, y in ((r0, -t), (r0, t), (q, t), (q, -t))]
    for i in range(N): a, b = 4 * i, 4 * ((i + 1) % N); F += [(a + j, a + (j + 1) % 4, b + (j + 1) % 4, b + j) for j in range(4)]
    K.add(name, V, F, mat)


def own(K, m):
    P.own(K, 'sf_wheel', lambda A: (ring(K, 'gear', RR + 0.05, RR - 0.13, 0.035, m['black'], 0, 40, 0.07), flake(A, RR - 0.20, 0.085, 0.026, m['post'])))
    P.own(K, 'sf_flake', lambda A: flake(A, 0.30, 0.030, 0.008, m['white'], 0)); P.own(K, 'sf_flake_oak', lambda A: flake(A, 0.24, 0.026, 0.010, m['pale'], 0))
    P.own(K, 'sf_brace', lambda A: A.prism('brace', 1, [(0, 0), (0.92, 0)] + [(0.92 - 0.92 * math.sin(rad(a)), -0.92 + 0.92 * math.cos(rad(a))) for a in range(9, 82, 9)] + [(0, -0.92)], -0.05, 0.05, m['post'], 0.006))      # what fills the corner between a post and the beam, cut out round
    def fence(A):      # white boards nailed to a zigzag, their ends standing out over the rails
        for i in range(4): x = -0.60 + 0.30 * i; bar(A, x, 0.02, x + 0.30, 0.80, 0.055, -0.026, -0.008, m['white']); bar(A, x + 0.30, 0.02, x, 0.80, 0.055, -0.008, 0.010, m['white'])
        [bar(A, -0.62, z, 0.62, z, 0.05, 0.010, 0.030, m['white']) for z in (0.20, 0.62)]; [A.box('foot', x - 0.03, -0.17, 0, x + 0.03, 0.17, 0.035, m['white']) for x in (-0.52, 0.52)]
    P.own(K, 'sf_fence', fence, solid=[[-0.64, -0.08, 0.64, 0.08, 0.82]])
    def gift(A, w, d, h, c, r):
        A.box('gift', -w / 2, -d / 2, 0, w / 2, d / 2, h, c, 0.006); b = 0.035; A.box('band', -b / 2, -d / 2 - 0.003, 0, b / 2, d / 2 + 0.003, h + 0.004, r, 0.001); A.box('band', -w / 2 - 0.003, -b / 2, 0, w / 2 + 0.003, b / 2, h + 0.003, r, 0.001)
        for g in (20, 95, 160, 235, 300): x, y = math.cos(rad(g)), math.sin(rad(g)); A.pipe('bow', [(0, 0, h + 0.006), (x * 0.05, y * 0.05, h + 0.055), (x * 0.095, y * 0.095, h + 0.035), (x * 0.05, y * 0.05, h + 0.008), (0, 0, h + 0.004)], 0.007, r, 4, res=2, caps=False)
    for i, (w, d, h, c, r) in enumerate(((0.42, 0.34, 0.24, 'crimson', 'cream'), (0.30, 0.30, 0.32, 'pine', 'foil'), (0.36, 0.26, 0.16, 'cream', 'crimson'), (0.26, 0.26, 0.26, 'navy', 'cream'), (0.50, 0.36, 0.20, 'foil', 'crimson'), (0.22, 0.22, 0.38, 'crimson', 'foil'))): P.own(K, 'sf_gift%d' % i, lambda A, w=w, d=d, h=h, c=c, r=r: gift(A, w, d, h, m[c], m[r]))
    def fir(A):      # a small one with snow on it, for the village
        A.turn('trunk', [[0.03, 0], [0.026, 0.14]], 0, 0, 0, m['post'], 7); z = 0.10
        for r, h in ((0.26, 0.34), (0.21, 0.31), (0.155, 0.27), (0.10, 0.23)): A.turn('fir', [[r * 0.35, z + 0.03], [r, z], [r * 0.97, z + 0.02]], 0, 0, 0, m['green'], 11, smooth=20); A.turn('snow', [[r * 0.97, z + 0.02], [r * 0.52, z + h * 0.52], [0.004, z + h]], 0, 0, 0, m['snow'], 11, smooth=20); z += h * 0.58
    P.own(K, 'sf_fir', fir)
    def house(A, c, w=0.36, d=0.28, h=0.24):      # walls, a roof under snow, a chimney, lit windows all round
        A.box('house', -w / 2, -d / 2, 0, w / 2, d / 2, h, c, 0.003); A.prism('gable', 0, [(-d / 2, h), (d / 2, h), (0, h + d * 0.62)], -w / 2 + 0.002, w / 2 - 0.002, c, 0.001)
        for s in (-1, 1): A.prism('roof', 0, [(0, h + d * 0.62), (0, h + d * 0.62 + 0.035), (s * (d / 2 + 0.05), h - 0.035), (s * (d / 2 + 0.05), h - 0.065)], -w / 2 - 0.035, w / 2 + 0.035, m['snow'], 0.004)
        A.box('chimney', w * 0.22, 0.02, h + 0.08, w * 0.22 + 0.05, 0.07, h + d * 0.62 + 0.09, m['mortar'], 0.002); A.box('cap', w * 0.22 - 0.006, 0.014, h + d * 0.62 + 0.09, w * 0.22 + 0.056, 0.076, h + d * 0.62 + 0.11, m['snow'], 0.004)
        for g in (180, 90, 0, 270):
            B, u, e = A.at(0, 0, g), (w if g % 180 == 0 else d) / 2, (d if g % 180 == 0 else w) / 2 + 0.002
            for x in ((-u * 0.6, u * 0.6) if g % 180 == 0 else (0,)): B.face('window', x - 0.030, 0.09, x + 0.030, 0.165, -e, m['lit'])
            if g % 180 == 0: B.face('door', -0.03, 0, 0.03, 0.13, -e, m['post'])
    for i, c in enumerate(('#b8433a', '#d9a55a', '#6d8f7a', '#8a6a9c')): P.own(K, 'sf_house%d' % i, lambda A, c=K.paint(c, 0.8): house(A, c))
    def nut(A):      # a guard with a big jaw, half a meter high
        c1, c2, skin, dark, w = m['crimson'], K.paint('#23418a', 0.4), K.paint('#e8b48c', 0.5), m['black'], m['cream']; A.box('base', -0.075, -0.06, 0, 0.075, 0.06, 0.022, m['green'], 0.004)
        for x in (-0.032, 0.032): A.turn('boot', [[0.026, 0.022], [0.027, 0.09], [0.024, 0.10]], x, 0, 0, dark, 9); A.turn('leg', [[0.022, 0.10], [0.024, 0.18]], x, 0, 0, w, 9); A.box('toe', x - 0.02, -0.052, 0.022, x + 0.02, 0, 0.045, dark, 0.006)
        A.turn('coat', [[0.066, 0.165], [0.058, 0.235], [0.064, 0.32], [0.03, 0.338]], 0, 0, 0, c1, 12); A.turn('belt', [[0.0605, 0.222], [0.0615, 0.244]], 0, 0, 0, m['gold'], 12); [A.box('button', -0.005 + s * 0.018, -0.066, z, 0.005 + s * 0.018, -0.058, z + 0.01, m['gold'], 0.001) for z in (0.262, 0.284, 0.306) for s in (-1, 1)]
        for s in (-1, 1): A.pipe('arm', [(s * 0.066, 0, 0.318), (s * 0.088, -0.008, 0.26), (s * 0.080, -0.022, 0.205)], 0.0165, c1, 7, res=2); A.turn('cuff', [[0.02, 0.196], [0.02, 0.21]], s * 0.080, -0.022, 0, m['gold'], 8); A.box('tassel', s * 0.066 - 0.018, -0.02, 0.32, s * 0.066 + 0.018, 0.02, 0.332, m['gold'], 0.003)
        A.turn('head', [[0.038, 0.332], [0.043, 0.36], [0.042, 0.40]], 0, 0, 0, skin, 12); A.box('jaw', -0.02, -0.05, 0.337, 0.02, -0.03, 0.356, w, 0.003); A.box('beard', -0.026, -0.05, 0.318, 0.026, -0.034, 0.338, w, 0.005); A.box('mustache', -0.028, -0.049, 0.358, 0.028, -0.038, 0.368, dark, 0.003); A.box('nose', -0.006, -0.054, 0.368, 0.006, -0.04, 0.382, skin, 0.002); [A.box('eye', x - 0.007, -0.0465, 0.382, x + 0.007, -0.040, 0.394, dark, 0.001) for x in (-0.017, 0.017)]
        A.turn('hat', [[0.046, 0.398], [0.046, 0.408], [0.042, 0.41], [0.048, 0.485], [0.001, 0.49]], 0, 0, 0, c2, 12); A.turn('band', [[0.0475, 0.412], [0.0475, 0.422]], 0, 0, 0, m['gold'], 12); A.turn('plume', [[0.008, 0.46], [0.012, 0.50], [0.002, 0.53]], 0, -0.043, 0, w, 7)
    P.own(K, 'sf_nut', nut)
    def sled(A):      # white boards on red runners, 0.9 long, its front turned up
        for x in (-0.15, 0.15): A.pipe('runner', [(x, 0.44, 0.02), (x, -0.30, 0.02), (x, -0.45, 0.07), (x, -0.47, 0.19), (x, -0.40, 0.23)], 0.011, m['crimson'], 6, res=3); [A.pipe('stay', [(x, y, 0.02), (x * 0.85, y, 0.165)], 0.009, m['crimson'], 5, res=1) for y in (-0.20, 0.08, 0.36)]
        [A.box('slat', x - 0.04, -0.40, 0.165, x + 0.04, 0.46, 0.183, m['white'], 0.004) for x in (-0.135, -0.045, 0.045, 0.135)]; [A.box('cross', -0.18, y - 0.02, 0.148, 0.18, y + 0.02, 0.166, m['white'], 0.003) for y in (-0.20, 0.08, 0.36)]
    P.own(K, 'sf_sled', sled); S.bay(K, 'sf_bay', 1.26, 2.24, ZS, m['post'], m['wall'], deep=0.40, side=0.05, top=0.07, foot=0.09, toe=m['black'], board=0.032)


def heap(K, x, y, z, L, h=0.0): [K.put('sf_gift%d' % i, *to(x, y, h, dy, dx), z + dz, h=h + g, s=s, solid=False) for i, dx, dy, dz, g, s in L]      # presents: (which, to the right, farther on, higher, turned by, how large)


# ------------------------------------------------------------------------- the cabin
def planks(K, m):      # the walls to the hall from inside: planks with round holes, in each a gear with a snowflake
    a, n = 0.06, 40
    D.sheet(K, 'wall_s', [[XW, 0], [-1.8, 0], [-1.8, 2.75], [1.8, 2.75], [1.8, 0], [XE, 0], [XE, H], [XW, H]], [D.arc(x, ZR, RR + 0.02, n=n) for x in WHEELS_S], lambda u, v: (u, a, v), m['wall'], (0, 1, 0)); D.sheet(K, 'wall_w', [[0, 0], [DEEP, 0], [DEEP, H], [0, H]], [D.arc(y, ZR, RR + 0.02, n=n) for y in WHEELS_W], lambda u, v: (XW + a, u, v), m['wall'], (1, 0, 0))
    for x in WHEELS_S: D.hoop(K, 'hole', D.arc(x, ZR, RR + 0.02, n=n), -0.05, a, lambda u, v, w: (u, w, v), m['post']); K.put('sf_wheel', x, 0.0, ZR, h=180, solid=False)
    for y in WHEELS_W: D.hoop(K, 'hole', D.arc(y, ZR, RR + 0.02, n=n), -0.05, a, lambda u, v, w: (XW + w, u, v), m['post']); K.put('sf_wheel', XW, y, ZR, h=90, solid=False)
    P.At(K).quad('door_head', [(-1.8, a, 2.75), (1.8, a, 2.75), (1.8, -0.05, 2.75), (-1.8, -0.05, 2.75)], m['post']); [K.wall(q, z1=H) for q in ([(XW, a), (-1.8, a)], [(1.8, a), (XE, a)], [(XW + a, 0), (XW + a, DEEP)], [(XW, DEEP), (XB, DEEP)])]
    D.sheet(K, 'wall_n', [[XW, 0], [XB, 0], [XB, H], [XW, H]], [], lambda u, v: (u, DEEP, v), m['wall'], (0, -1, 0)); D.sheet(K, 'wall_v', [[XW, 0], [XB, 0], [XB, H], [XW, H]], [], lambda u, v: (u, DEEP + 0.15, v), m['night'], (0, 1, 0))


def timbers(K, m):      # posts, a beam round the top, arched braces between them; three beams across
    w, Z, L, R = 0.13, H - 0.26, XW + 0.06, XE; post = lambda x0, y0, x1, y1: D.plank(K, 'post', x0, y0, 0, x1, y1, Z, m['post'], 0.008, 1, axis=2); brace = lambda x, y, h: K.put('sf_brace', x, y, Z, h=h, solid=False)
    for x in (-1.93, 1.93, 6.95):
        post(x - w, 0.04, x + w, 0.24); brace(x - w, 0.15, 0)
        if x < 6: brace(x + w, 0.15, 180)
    for y in (0.17, 4.45, 8.85):
        post(L, y - w, L + 0.18, y + w)
        if y < 8: brace(L + 0.09, y + w, 90)
        if y > 1: brace(L + 0.09, y - w, 270)
    for x, s in ((-1.75, 1), (1.72, -1)): post(x - w, DEEP - 0.18, x + w, DEEP); brace(x + s * w, DEEP - 0.09, 180 if s > 0 else 0)
    for y in (1.1, 5.95, 9.42):
        post(R - 0.18, y - w, R, y + w)
        if y < 9: brace(R - 0.09, y + w, 90)
        if y > 2: brace(R - 0.09, y - w, 270)
    for x0, y0, x1, y1, z, g in ((L, 0.04, R, 0.26, Z, 0), (L, DEEP - 0.20, R, DEEP, Z, 0), (L, 0.26, L + 0.22, DEEP - 0.20, Z, 1), (R - 0.20, 0.26, R, DEEP - 0.20, Z, 1), *((L + 0.22, y - 0.10, R - 0.20, y + 0.10, H - 0.22, 0) for y in (2.6, 4.9, 7.2))): D.plank(K, 'beam', x0, y0, z, x1, y1, H, m['post'], 0.008, 1, axis=g)


def stones(K, name, place, u0, u1, v0, v1, mats, seed, free=lambda u, v: True, row=0.215):      # river stones in rough rows, each a flat dome of its own size, lean and shade, close to each other. place(u, v, d): where that is, d: out of the wall
    r = random.Random(seed); G = [([], [], []) for _ in mats]; v, j, n = v0, 0, 9
    while v < v1 - 0.05:
        h = min(row * r.uniform(0.75, 1.3), v1 - v); u = u0 - (0.10 if j % 2 else 0.0); j += 1
        while u < u1 - 0.03:
            w = r.uniform(0.15, 0.36); a, b = max(u, u0), min(u + w, u1); u += w
            if b - a < 0.07 or not free((a + b) / 2, v + h / 2): continue
            cu, cv, ru, rv, g, d = (a + b) / 2, v + h / 2 + r.uniform(-0.02, 0.02), (b - a) / 2 * 1.03, h / 2 * 1.08, r.uniform(-0.22, 0.22), r.uniform(0.045, 0.085); V, F, C = G[r.randrange(len(mats))]; k, t = len(V), r.uniform(0.5, 1.0); ph = [r.uniform(0.90, 1.08) for _ in range(n)]
            for f, q in ((1.0, 0.0), (0.93, 0.5), (0.62, 0.88)):
                for i in range(n): x, y = math.cos(2 * math.pi * i / n), math.sin(2 * math.pi * i / n); x, y = math.copysign(abs(x) ** 0.8, x) * ru * f * ph[i], math.copysign(abs(y) ** 0.8, y) * rv * f * ph[i]; V.append(place(cu + x * math.cos(g) - y * math.sin(g), cv + x * math.sin(g) + y * math.cos(g), d * q)); C.append(t * (0.45 if q == 0 else 1.0))
            V.append(place(cu, cv, d)); C.append(t); F += [(k + n * q + i, k + n * q + (i + 1) % n, k + n * (q + 1) + (i + 1) % n, k + n * (q + 1) + i) for q in (0, 1) for i in range(n)] + [(k + 2 * n + i, k + 2 * n + (i + 1) % n, k + 3 * n) for i in range(n)]
        v += h
    A = P.At(K); [A.mesh(name, V, F, q, smooth=True, sharp=70, tone=C) for q, (V, F, C) in zip(mats, G) if V]


FX, FY, FW, ZH, ZM = -3.55, DEEP - 0.72, 1.28, 0.42, 1.46      # the fireplace: its middle, how far it stands into the room, half its width; how high the hearth and the timber lie
def fireplace(K, m):
    x0, x1 = FX - FW, FX + FW; hole = [[FX - 0.58, ZH]] + [[FX - 0.58 * math.cos(rad(a)), 0.92 + 0.24 * math.sin(rad(a))] for a in range(0, 181, 12)] + [[FX + 0.58, ZH]]; near = lambda u, v: abs(u - FX) < 0.67 and v < 1.01 + 0.24 * math.sqrt(max(0.0, 1 - ((u - FX) / 0.68) ** 2))
    D.sheet(K, 'mortar', [[x0, 0], [x1, 0], [x1, H], [x0, H]], [hole], lambda u, v: (u, FY, v), m['mortar'], (0, -1, 0)); [D.sheet(K, 'mortar', [[FY, 0], [DEEP, 0], [DEEP, H], [FY, H]], [], lambda u, v, x=x: (x, u, v), m['mortar'], (s, 0, 0)) for x, s in ((x0, -1), (x1, 1))]
    G = [K.paint(c, 0.62, name='stone') for c in ('#6f7681', '#7d7a74', '#565b64')]; stones(K, 'stones', lambda u, v, d: (u, FY - d, v), x0, x1, ZH, H - 0.02, G, 5, lambda u, v: not near(u, v) and not ZM - 0.02 < v < ZM + 0.22)
    stones(K, 'stones', lambda u, v, d: (x1 + d, u, v), FY, DEEP - 0.02, 0.02, H - 0.26, G, 6); stones(K, 'stones', lambda u, v, d: (x0 - d, -u, v), -DEEP + 0.02, -FY, 0.02, H - 0.26, G, 7)
    D.hoop(K, 'firebox', hole, FY + 0.46, FY - 0.05, lambda u, v, w: (u, w, v), m['soot'], closed=False); D.sheet(K, 'firebox', hole, [], lambda u, v: (u, FY + 0.46, v), m['soot'], (0, -1, 0)); K.box('hearth', x0 - 0.22, FY - 0.56, 0, x1 + 0.22, FY + 0.02, ZH, m['slab'], 0.014, 2); K.box('hearth_in', FX - 0.58, FY, ZH - 0.05, FX + 0.58, FY + 0.46, ZH + 0.001, m['soot']); K.block(x0 - 0.22, FY - 0.56, x1 + 0.22, FY, ZH); K.block(x0, FY, x1, DEEP, H)
    bark, cut = K.mat('wood_walnut', tint='#b98f6a', rough=1.1), K.paint('#c99a62', 0.8)
    for a, b, c, d, z, r in ((-0.36, 0.02, 0.30, 0.10, 0.055, 0.055), (-0.30, 0.22, 0.38, 0.16, 0.05, 0.05), (-0.34, 0.16, 0.16, 0.05, 0.145, 0.045), (0.36, 0.06, -0.08, 0.20, 0.150, 0.042), (-0.16, 0.10, 0.26, 0.13, 0.225, 0.038)):
        p, q = (FX + a, FY + 0.10 + b), (FX + c, FY + 0.10 + d); K.pipe('log', [(*p, ZH + z), (*q, ZH + z)], r, bark, 9, res=1); g = math.degrees(math.atan2(c - a, d - b)); [P.At(K, *e, h, ZH + z).turn('cut', [[r * 0.97, 0.001], [0.0, 0.003]], 0, 0, 0, cut, 9, 1) for e, h in ((q, g), (p, g + 180))]
    P.fire(K, FX, FY + 0.20, ZH + 0.10, 180, wide=0.62, high=0.42); K.lamp('bulb', FX, FY + 0.12, ZH + 0.30, lm=2200, k=1900, r=0.08)
    D.plank(K, 'mantel', x0 - 0.20, FY - 0.34, ZM, x1 + 0.20, FY + 0.02, ZM + 0.20, m['post'], 0.014, 2, axis=0); [K.box('corbel', x - 0.07, FY - 0.24, ZM - 0.24, x + 0.07, FY + 0.02, ZM, m['post'], 0.012, 2) for x in (x0 + 0.16, x1 - 0.16)]
    z, y = ZM + 0.20, FY - 0.13; [K.put('garland', FX + u, FY - 0.27, z, h=180, s=0.62, solid=False) for u in (-0.66, 0.66)]; K.put('wreath', FX, FY - 0.13, 2.78, h=180, s=1.75, solid=False)
    K.put('sf_flake_oak', FX - 1.12, y + 0.04, z + 0.27, h=176, s=1.15, solid=False); K.put('sf_nut', FX - 0.62, y, z, h=172, s=0.86, solid=False); K.put('toy_horse', FX - 0.12, y + 0.02, z, h=268, s=0.42, solid=False, tint='#f4f1ea'); K.put('sf_nut', FX + 0.42, y + 0.01, z, h=188, s=0.80, solid=False)
    s = P.own(K, 'sf_sled_up', lambda A: ([bar(A, x, 0.02, x, 0.46, 0.042, -0.012, 0.0, m['white'], 0.002) for x in (-0.10, -0.035, 0.035, 0.10)], [bar(A, -0.15, z, 0.15, z, 0.03, 0.0, 0.014, m['white'], 0.002) for z in (0.12, 0.34)], [A.pipe('runner', [(x, 0.02, 0.0), (x, 0.03, 0.42), (x, 0.0, 0.50), (x, -0.06, 0.50)], 0.007, m['white'], 5, res=3) for x in (-0.14, 0.14)])); K.put(s, FX + 1.02, y + 0.06, z, h=184, solid=False)


# ------------------------------------------------------------------------- the corner where he sits
def santa(K, m):
    def throne(A):      # a wide armchair: a back with three waves on top in a frame of gold, blue velvet, rolled arms, short bent legs. (E: the same place, but whatever is built there leans back)
        B, G = m['blue'], m['gold']; back = lambda w, z0, z1, k: [(-w, z0), (w, z0)] + [(w * math.cos(rad(a)) * (1.0 + 0.05 * math.sin(rad(a))), z1 + k * math.sin(rad(a)) + 0.035 * abs(math.cos(rad(1.5 * (a - 90))))) for a in range(0, 181, 9)]; E = A.at(0, 0); E.M = A.M @ Matrix(((1, 0, 0, 0), (0, 1, 0.17, -0.0714), (0, 0, 1, 0), (0, 0, 0, 1)))
        E.prism('back', 1, back(0.46, 0.30, 1.10, 0.33), 0.31, 0.40, G, 0.014); E.prism('back_blue', 1, back(0.37, 0.44, 1.07, 0.27), 0.265, 0.315, B, 0.03); P.pillow(E, 'back_soft', -0.30, 0.20, 0.52, 0.30, 0.29, 1.16, B, 0.045, (0, 0.03, 0), (5, 2, 6)); E.turn('crown', [[0.055, 0.0], [0.05, 0.02], [0.0, 0.028]], 0, 0.31, 1.40, G, 14, 1); [E.turn('stud', [[0.014, 0], [0.012, 0.010], [0.0, 0.016]], x, 0.172, z, G, 7, 1) for x, z in ((-0.13, 0.78), (0.13, 0.78), (0.0, 0.94), (-0.13, 1.08), (0.13, 1.08), (0.0, 0.64))]
        P.pillow(A, 'seat', -0.40, -0.38, 0.36, 0.40, 0.30, 0.52, B, 0.05, (0, 0, 0.025), (6, 6, 2)); A.box('rail', -0.44, -0.37, 0.27, 0.44, 0.38, 0.37, G, 0.012)
        for s in (-1, 1):
            A.pipe('arm', [(s * 0.47, 0.36, 0.76), (s * 0.48, 0.10, 0.73), (s * 0.49, -0.20, 0.71), (s * 0.49, -0.36, 0.70)], 0.082, B, 12, res=3); A.turn('scroll', [[0.094, 0.0], [0.096, 0.03], [0.07, 0.042], [0.055, 0.036], [0.03, 0.048], [0.0, 0.05]], s * 0.49, -0.355, 0.70, G, 18, 1); A.prism('side', 0, [(-0.33, 0.34), (0.34, 0.34), (0.36, 0.70), (-0.31, 0.64)], s * 0.44 - 0.02, s * 0.44 + 0.02, B, 0.01); A.prism('stay', 0, [(-0.37, 0.30), (-0.30, 0.30), (-0.31, 0.64), (-0.38, 0.64)], s * 0.47 - 0.035, s * 0.47 + 0.035, G, 0.010)
            for y0, y1 in ((-0.37, -0.28), (0.31, 0.40)): A.prism('leg', 1, [(s * 0.36, 0.28), (s * 0.48, 0.28), (s * 0.50, 0.14), (s * 0.56, 0.0), (s * 0.47, 0.0), (s * 0.41, 0.12)], y0, y1, G, 0.010)
    P.own(K, 'sf_throne', throne, solid=[[-0.58, -0.40, 0.58, 0.55, 1.4]]); x, y = SANTA; K.put('sf_throne', x, y, 0.035, h=LOOK); K.mark('seat', *to(x, y, LOOK, 0.06), 0.55, LOOK, sort='chair', role='santa', arm='lr', id='SANTA', at=[round(v, 3) for v in to(x, y, LOOK, 1.1)])
    def rug(A):      # a thick red pile with locks of wool that lie every way
        r = random.Random(3); a, b = 1.55, 1.12; s = lambda v: math.copysign(abs(v) ** 0.34, v); A.prism('rug', 2, [(s(math.cos(t)) * a + r.uniform(-0.035, 0.035), s(math.sin(t)) * b + r.uniform(-0.035, 0.035)) for t in (2 * math.pi * i / 72 for i in range(72))], 0.0, 0.034, m['pile'], 0.012, caps=(0, 1)); V, F, C = [], [], []      # (dark between the locks, their tips light: the other way round they look like shards)
        for i in range(1000): u, v, g, l, w, k, z = r.uniform(-a, a), r.uniform(-b, b), r.uniform(0, 6.283), r.uniform(0.05, 0.10), r.uniform(0.010, 0.018), len(V), r.uniform(0.018, 0.034); c, q = math.cos(g), math.sin(g); V += [(u - q * w, v + c * w, 0.030), (u + q * w, v - c * w, 0.030), (u + c * l, v + q * l, 0.030 + z), (u + c * l * 1.5, v + q * l * 1.5, 0.036)]; F += [(k, k + 1, k + 2), (k + 1, k + 3, k + 2), (k + 3, k, k + 2)]; C += [0.7, 0.7, r.uniform(0.85, 1.0), 0.95]
        A.mesh('locks', V, F, m['rug'], tone=C)
    P.own(K, 'sf_rug', rug); K.put('sf_rug', *to(x, y, LOOK, 0.42), 0.0, h=LOOK + 90, solid=False)
    # the fir, with more balls than any other, and what lies under it
    tx, ty = -5.62, 4.02; K.put('fir_home', tx, ty, s=1.5, h=20); E = [P.own(K, 'sf_ball%d' % i, lambda A, c=K.paint(c, 0.22, 0.45): (A.turn('ball', [[0.03 * math.cos(rad(a)), 0.03 * math.sin(rad(a))] for a in range(-80, 81, 32)], 0, 0, 0, c, 9), A.turn('cap', [[0.008, 0.028], [0.008, 0.036], [0.0, 0.037]], 0, 0, 0, m['gold'], 5))) for i, c in enumerate(BALLS)]
    for i in range(64): z = 0.52 + 2.45 * ((i + 0.5) / 64) ** 1.15; q, g = 0.90 * (3.24 - z) / 2.85 + 0.015, i * 2.39996; K.put(E[(i * 5) % 8], tx + math.cos(g) * q, ty + math.sin(g) * q, z, s=(1.5, 1.1, 1.9, 1.3)[i % 4], h=i * 40, solid=False)
    [K.put('sf_flake', tx + math.cos(g) * q, ty + math.sin(g) * q, z, h=math.degrees(math.atan2(math.cos(g), math.sin(g))), s=0.42, solid=False) for z, q, g in ((1.1, 0.74, -0.3), (1.55, 0.60, 0.5), (0.85, 0.82, 1.1), (1.95, 0.48, -1.0), (1.35, 0.66, -1.7), (2.3, 0.36, 0.2))]
    heap(K, tx, ty, 0.0, [(0, 0.78, 0.45, 0, 15, 1.0), (1, 0.98, 0.02, 0, -20, 1.0), (4, 0.75, -0.50, 0, 40, 1.0), (3, 0.62, -0.42, 0.20, 10, 0.9), (5, 0.25, -0.85, 0, 25, 1.0), (2, -0.35, -0.82, 0, -30, 1.1), (3, 1.12, 0.42, 0, 50, 0.7), (0, -0.05, -1.12, 0, 5, 0.8)]); K.block(tx - 0.6, ty - 1.2, tx + 1.2, ty + 0.65, 0.4)
    # two chests with iron bands on each other, two red blocks to stand on, a bucket of red and white candy
    def chest(A, w=0.86, d=0.46, h=0.40): A.box('chest', -w / 2, -d / 2, 0.03, w / 2, d / 2, h - 0.11, m['post'], 0.006, grain=0); A.box('lid', -w / 2 - 0.012, -d / 2 - 0.012, h - 0.108, w / 2 + 0.012, d / 2 + 0.012, h, m['post'], 0.012, grain=0); [A.box('band', x - 0.022, -d / 2 - 0.016, 0.0, x + 0.022, d / 2 + 0.016, h + 0.004, m['black'], 0.002) for x in (-w * 0.36, w * 0.36)]; A.box('lock', -0.04, -d / 2 - 0.024, h - 0.17, 0.04, -d / 2, h - 0.08, m['brass'], 0.004); [A.turn('bear', [[r, 0.0], [r * 0.8, 0.006], [0.0, 0.008]], x + dx, -d / 2, z + dz, m['pale'], 12, 1) for x, z in ((-0.17, 0.11), (0.17, 0.11)) for r, dx, dz in ((0.05, 0, 0), (0.034, 0, 0.066), (0.014, -0.026, 0.096), (0.014, 0.026, 0.096))]
    P.own(K, 'sf_chest', chest, solid=[[-0.44, -0.24, 0.44, 0.24, 0.42]]); K.put('sf_chest', -6.56, 8.18, 0, h=92); K.put('sf_chest', -6.60, 8.20, 0.402, h=84, s=0.82, solid=False); K.put('plush_bear', -6.58, 8.10, 0.735, h=96, s=1.15, solid=False, tint='#b9825a')
    for x0, y0, z in ((-2.62, 7.60, 0.44), (-2.05, 7.72, 0.66)): K.box('step', x0, y0, 0, x0 + 0.52, y0 + 0.52, z, m['red'], 0.03, 3); K.block(x0, y0, x0 + 0.52, y0 + 0.52, z)
    def bucket(A):
        A.turn('bucket', [[0.150, 0.0], [0.205, 0.30], [0.212, 0.30], [0.212, 0.312], [0.198, 0.312], [0.15, 0.04]], 0, 0, 0, m['brass'], 22); r = random.Random(8); c = K.paint('#d8202c', 0.3), K.paint('#f6f2ea', 0.3)
        for i in range(90): q, g, t = 0.17 * math.sqrt((i + 0.5) / 90), i * 2.4, (i + 0.5) / 90; A.turn('candy', [[0.0, -0.012], [0.022, -0.008], [0.022, 0.008], [0.0, 0.012]], q * math.cos(g), q * math.sin(g), 0.33 + 0.075 * (1 - t) + r.uniform(-0.01, 0.01), c[i % 2], 7, i % 3)
    P.own(K, 'sf_bucket', bucket, solid=[[-0.21, -0.21, 0.21, 0.21, 0.4]]); K.put('sf_bucket', -4.05, 4.42, h=0)
    def shoe(A):      # a snowshoe
        q = [(0.0, -0.44), (0.055, -0.24), (0.115, 0.05), (0.12, 0.24), (0.07, 0.39), (0.0, 0.43), (-0.07, 0.39), (-0.12, 0.24), (-0.115, 0.05), (-0.055, -0.24)]; A.pipe('hoop', [(a, 0, b) for a, b in q], 0.010, m['pale'], 6, res=3, cyclic=True); wide = lambda z: 0.115 * max(0.0, 1 - ((z - 0.14) / 0.60) ** 2) ** 0.7; [bar(A, -0.12, z, 0.12, z, 0.022, -0.008, 0.008, m['pale'], 0) for z in (-0.02, 0.24)]
        [A.pipe('net', [(-s * wide(z), 0, z), (s * wide(z + 0.05), 0, z + 0.05)], 0.0028, m['pale'], 4, res=1) for z in [-0.26 + 0.07 * i for i in range(10)] for s in (-1, 1)]
    P.own(K, 'sf_shoe', shoe); [K.put('sf_shoe', XW + 0.10, y, 1.95, h=90, s=1.15, solid=False) for y in (8.20, 8.50)]


def photo(K, m):      # who takes the pictures: a camera on three legs, a soft light; the white fence along the line
    def cam(A):
        [A.pipe('leg', [(0, 0, 1.22), (0.42 * math.sin(rad(g)), 0.42 * math.cos(rad(g)), 0.01)], 0.013, m['black'], 7, res=1) for g in (0, 120, 240)]; A.turn('head', [[0.03, 1.18], [0.034, 1.24], [0.03, 1.31], [0.045, 1.32], [0.045, 1.335], [0.0, 1.336]], 0, 0, 0, m['black'], 12); A.box('camera', -0.072, -0.035, 1.336, 0.072, 0.035, 1.436, m['black'], 0.010); A.box('finder', -0.03, -0.034, 1.436, 0.03, 0.03, 1.466, m['black'], 0.008)
        A.turn('lens', [[0.036, 0.03], [0.038, 0.13], [0.043, 0.135], [0.043, 0.155], [0.036, 0.156], [0.032, 0.146], [0.0, 0.140]], 0, 0, 1.383, m['black'], 18, 1); A.turn('glass', [[0.031, 0.1465], [0.0, 0.149]], 0, 0, 1.383, K.paint('#2c3450', 0.05, 0.3), 14, 1); A.pipe('handle', [(0.02, 0.03, 1.30), (0.10, 0.26, 1.20)], 0.008, m['black'], 6, res=1); A.turn('shutter', [[0.008, 1.436], [0.008, 1.443], [0.0, 1.444]], 0.05, -0.005, 0, m['steel'], 8)
    def soft(A):
        [A.pipe('leg', [(0, 0, 0.42), (0.36 * math.sin(rad(g)), 0.36 * math.cos(rad(g)), 0.012)], 0.010, m['black'], 6, res=1) for g in (60, 180, 300)]; A.pipe('pole', [(0, 0, 0.30), (0, 0, 2.05)], 0.013, m['black'], 8, res=1); w, z, d = 0.38, 2.12, 0.26; q = [(-w, -d, z - w), (w, -d, z - w), (w, -d, z + w), (-w, -d, z + w)]
        A.mesh('box', q + [(-0.07, 0.08, z - 0.07), (0.07, 0.08, z - 0.07), (0.07, 0.08, z + 0.07), (-0.07, 0.08, z + 0.07)], [(1, 0, 4, 5), (2, 1, 5, 6), (3, 2, 6, 7), (0, 3, 7, 4), (5, 4, 7, 6)], m['black']); A.quad('face', q, m['soft']); A.pipe('rim', q, 0.010, m['black'], 5, res=1, cyclic=True)
    P.own(K, 'sf_camera', cam, solid=[[-0.3, -0.3, 0.3, 0.3, 1.4]]); P.own(K, 'sf_soft', soft, solid=[[-0.25, -0.25, 0.25, 0.25, 2.4]]); face = lambda x, y: math.degrees(math.atan2(SANTA[0] - x, SANTA[1] - y)) % 360
    x, y = -1.55, 4.05; K.put('sf_camera', x, y, h=face(x, y)); q = to(x, y, face(x, y), -0.62); K.mark('stand', *q, 0, face(*q), role='clerk')
    x, y = -1.12, 6.45; h = face(x, y); K.put('sf_soft', x, y, h=h); K.lamp('panel', *to(x, y, h, 0.30), 2.12, lm=7000, k=4300, w=0.7, d=0.7, aim=(*SANTA, 0.95))
    for x, y, h in ((-2.45, 0.98, 90), (-2.45, 2.26, 90), (-3.12, 2.92, 180)): K.put('sf_fence', x, y, h=h)
    # behind the fence, seen from outside through the round windows: a guard as tall as a man, a sled full of presents, a rocking horse between small firs
    K.put('sf_nut', -3.35, 0.75, h=180, s=3.4, solid=False); K.block(-3.6, 0.5, -3.1, 1.0, 1.7); K.put('sf_sled', -5.0, 1.45, h=205, s=1.7, solid=False); K.block(-5.6, 0.7, -4.4, 2.3, 0.7); heap(K, -5.0, 1.45, 0.313, [(0, -0.12, 0.30, 0, 0, 1.1), (1, 0.12, -0.10, 0, 15, 1.0), (3, -0.14, -0.14, 0, -10, 1.0), (2, 0.06, 0.32, 0.262, 25, 0.9)], 25); K.put('plush_bear', *to(-5.0, 1.45, 25, -0.44), 0.316, h=199, s=1.7, solid=False, tint='#7c5335')
    K.put('toy_horse', -6.25, 0.80, h=225, s=1.15, solid=False, tint='#c2322b'); K.block(-6.6, 0.45, -5.9, 1.15, 0.8); [K.put('sf_fir', x, y, s=s, h=h, solid=False) for x, y, s, h in ((-5.75, 0.55, 1.15, 0), (-6.45, 1.65, 1.35, 40), (-4.02, 0.48, 1.0, 80))]


# ------------------------------------------------------------------------- the other half: what he makes, and who sells it
def shop(K, m):
    T.wall_of(K, 'sf_bay', (1.98, DEEP), 0, 4, 1.26, ZS, lambda i, j: [T.WOOD * 2, T.PLUSH, T.KIDS + T.WOOD, T.PLUSH[4:] + T.PLUSH[:4], T.WOOD[1:] + T.PLUSH[:6]][(i * 2 + j) % 5], 'B', 0.40, lm=2000, k=3700, high=2.9, top=(2.24, [('sf_gift%d' % i, w) for i, w in ((0, 0.46), (3, 0.30), (1, 0.34), (5, 0.26), (4, 0.54), (2, 0.40))]))
    S.desk(K, 3.05, 6.62, 5.85, 7.22, 0, m['wall'], m['post'], m['black'], tills=(3.75,), high=0.96); K.put('sf_nut', 5.55, 6.92, 0.96, h=190, solid=False); K.put('sf_gift1', 5.10, 6.95, 0.96, h=20, s=0.8, solid=False); K.put('sf_bucket', 4.62, 6.90, 0.96, h=0, s=0.62, solid=False)
    def box(A):      # a red letter box with snow on its round top
        c = K.paint('#b3141f', 0.35); up = lambda r, k, z, a0, a1: [(r * math.cos(rad(a)), z + k * math.sin(rad(a))) for a in range(a0, a1 + 1, 10)]; A.box('foot', -0.20, -0.16, 0, 0.20, 0.16, 0.05, m['black'], 0.006); A.box('body', -0.24, -0.19, 0.05, 0.24, 0.19, 1.02, c, 0.016); A.prism('top', 1, up(0.24, 0.15, 1.02, 0, 180), -0.19, 0.19, c, 0.008); q = up(0.27, 0.17, 1.035, 20, 160); A.prism('snow', 1, q + [(a * 0.86, b - 0.035) for a, b in q[::-1]], -0.215, 0.205, m['snow'], 0.012)
        A.box('plate', -0.17, -0.196, 0.86, 0.17, -0.188, 0.975, m['gold'], 0.003); A.box('slot', -0.14, -0.198, 0.90, 0.14, -0.190, 0.935, m['black'], 0.002); A.box('door', -0.17, -0.197, 0.20, 0.17, -0.188, 0.72, K.paint('#8e0f18', 0.4), 0.004); A.turn('knob', [[0.012, 0.0], [0.014, 0.014], [0.0, 0.02]], 0.12, -0.196, 0.46, m['gold'], 9, 1)
    P.own(K, 'sf_mail', box, solid=[[-0.25, -0.2, 0.25, 0.2, 1.2]]); K.put('sf_mail', 0.0, DEEP - 0.24, h=180); A = P.At(K, 0.0, DEEP, 180); A.box('board', -1.12, -0.03, 1.78, 1.12, -0.002, 2.20, m['pale'], 0.006, grain=0); FR.letters(A, 'Letters to Santa', 0.0, 1.915, 0.155, K.paint('#a3121c', 0.5), face='slab', deep=0.014, b=-0.03, wide=1.95); [K.put('sf_flake_oak', x, DEEP - 0.05, 2.62, h=180, solid=False) for x in (-0.95, 0.95)]; K.put('wreath', 0.0, DEEP - 0.20, 2.76, h=180, s=1.1, solid=False)
    # a round table: a train that goes round a village in the snow
    x, y, r = 4.30, 3.45, 0.98; K.turn('table', [[r - 0.05, 0.50], [r, 0.52], [r, 0.66], [r - 0.03, 0.68], [r - 0.06, 0.68], [r - 0.06, 0.63]], x, y, 0, m['post'], 40); K.turn('table_foot', [[0.34, 0], [0.34, 0.06], [0.16, 0.12], [0.13, 0.44], [0.30, 0.52]], x, y, 0, m['post'], 24); n, R = 20, r - 0.055; V = [(x, y, 0.735)]
    for j in (1, 2, 3, 4):
        for i in range(n): g, q = 2 * math.pi * i / n, R * j / 4; V.append((x + math.cos(g) * q, y + math.sin(g) * q, 0.655 + (0.07 * (1 - (j / 4) ** 2) + 0.022 * math.sin(g * 3 + j * 1.7)) * (1 if j < 3 else 0.25)))
    K.add('table_snow', V, [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)] + [(1 + (j - 1) * n + i, 1 + j * n + i, 1 + j * n + (i + 1) % n, 1 + (j - 1) * n + (i + 1) % n) for j in (1, 2, 3) for i in range(n)], m['snow'], smooth=True); [S.lathe(K, 'rail', [[q + 0.004, 0.660], [q + 0.004, 0.674], [q - 0.004, 0.674], [q - 0.004, 0.660]], x, y, 0, m['steel'], 48) for q in (0.70, 0.76)]
    for g in (-62, -35, -8): K.put('toy_train', x + 0.73 * math.cos(rad(g)), y + 0.73 * math.sin(rad(g)), 0.672, h=-g, solid=False)
    for i, dx, dy, h in ((0, -0.30, 0.18, 160), (1, 0.28, 0.24, 200), (2, 0.05, -0.34, 175), (3, -0.36, -0.22, 120)): K.put('sf_house%d' % i, x + dx, y + dy, 0.69, h=h, s=0.72, solid=False)
    for i, (dx, dy, s) in enumerate(((0.0, 0.02, 0.42), (0.0, 0.46, 0.34), (0.46, -0.10, 0.36), (-0.55, 0.02, 0.30), (0.34, -0.42, 0.28), (-0.12, -0.55, 0.30))): K.put('sf_fir', x + dx, y + dy, 0.675, h=i * 50, s=s, solid=False)
    K.block(x - 0.86, y - 0.86, x + 0.86, y + 0.86, 0.9)


def bench(K, m):      # the toy maker's bench along the right wall: a thick top, tools on a board, half-made toys, pots of paint
    x0, x1, y0, y1, z = 6.42, XE, 1.35, 5.70, 0.90; D.plank(K, 'bench', x0, y0, z - 0.085, x1, y1, z, m['pale'], 0.010, 2, axis=1); [D.plank(K, 'bench_leg', x, y - 0.06, 0, x + 0.12, y + 0.06, z - 0.085, m['post'], 0.006) for x in (x0 + 0.06, x1 - 0.20) for y in (y0 + 0.14, (y0 + y1) / 2, y1 - 0.14)]; D.plank(K, 'bench_low', x0 + 0.08, y0 + 0.1, 0.22, x1 - 0.04, y1 - 0.1, 0.25, m['pale'], 0.004, axis=1); K.block(x0, y0, x1, y1, z)
    A = P.At(K, x1, (y0 + y1) / 2, 270); L = (y1 - y0) / 2; A.box('tools', -L, -0.03, 1.16, L, 0, 1.90, m['pale'], 0.004, grain=0); A.box('shelf', -L, -0.30, 2.02, L, 0, 2.05, m['post'], 0.004, grain=0); [A.box('bracket', x - 0.02, -0.24, 1.90, x + 0.02, -0.002, 2.02, m['post'], 0.004) for x in (-L + 0.2, 0, L - 0.2)]
    def hammer(B): B.pipe('haft', [(0, -0.02, -0.17), (0, -0.02, 0.11)], 0.012, m['pale'], 7, res=1); B.box('head', -0.055, -0.038, 0.10, 0.045, -0.004, 0.142, m['steel'], 0.005)
    def saw(B): B.prism('blade', 1, [(-0.20, 0.05), (0.16, 0.03), (0.16, -0.045), (-0.20, -0.075)], -0.016, -0.012, m['steel'], 0.0005); B.prism('grip', 1, [(-0.31, 0.07), (-0.19, 0.06), (-0.19, -0.085), (-0.27, -0.08), (-0.32, -0.02)], -0.026, -0.004, m['post'], 0.006)
    def driver(B): B.turn('grip', [[0.010, 0.02], [0.016, 0.04], [0.015, 0.11], [0.0, 0.125]], 0, -0.02, 0, m['crimson'], 8); B.pipe('steel', [(0, -0.02, 0.02), (0, -0.02, -0.10)], 0.004, m['steel'], 5, res=1)
    def square(B): bar(B, -0.12, -0.08, 0.14, -0.08, 0.03, -0.012, -0.006, m['steel'], 0); bar(B, -0.12, -0.095, -0.12, 0.16, 0.04, -0.020, -0.004, m['post'], 0.002)
    [P.own(K, 'sf_' + n, t) for n, t in (('hammer', hammer), ('saw', saw), ('driver', driver), ('square', square))]; [A.put('sf_' + n, x, -0.03, c, h=180, solid=False) for n, x, c in (('saw', -1.75, 1.62), ('saw', -1.70, 1.36), ('hammer', -1.18, 1.50), ('hammer', -1.00, 1.50), ('hammer', -0.82, 1.48), ('square', -0.42, 1.52), ('driver', 0.0, 1.55), ('driver', 0.09, 1.55), ('driver', 0.18, 1.55), ('driver', 0.27, 1.55), ('driver', 0.36, 1.55), ('square', 0.80, 1.50), ('saw', 1.45, 1.60), ('hammer', 1.90, 1.52))]
    for i, c in enumerate(BALLS + BALLS[:4]): u, b = -0.55 + i * 0.105, -0.17 + 0.05 * (i % 2); A.turn('pot', [[0.040, 0.0], [0.042, 0.07], [0.037, 0.07], [0.036, 0.055], [0.0, 0.055]], u, b, z, m['steel'] if i % 3 else m['white'], 12); A.turn('paint', [[0.036, 0.0605], [0.0, 0.061]], u, b, z, K.paint(c, 0.25), 12)
    K.put('toy_horse', x0 + 0.40, y0 + 0.62, z, h=300, s=0.92, solid=False, tint='#e9d6b4'); R = S.Rack(K, 'W', 'table', x0 - 0.05, (y0 + y1) / 2 + 0.7, 90, z, 2.2); [R.put(n, x0 + dx, y, z, h, l, p, t) for n, dx, y, h, l, p, t in (('toy_train', 0.20, 3.30, 200, 'Wooden train', 32, None), ('toy_train', 0.26, 3.62, 190, 'Wooden train', 32, None), ('toy_blocks', 0.24, 4.10, 280, 'Building blocks', 28, None), ('toy_rings', 0.22, 4.45, 270, 'Stacking rings', 18, None), ('toy_blocks', 0.50, 4.35, 250, 'Building blocks', 28, None), ('plush_bear', 0.26, 4.86, 262, 'Bear, soft', 24, '#b9825a'), ('plush_rabbit', 0.28, 5.22, 280, 'Rabbit, soft', 22, '#f4eee6'))]; R.done()
    for i, (n, t) in enumerate((('plush_bear', '#7c5335'), ('toy_rings', None), ('toy_blocks', None), ('plush_rabbit', '#d8c3b4'), ('sf_nut', None), ('sf_nut', None), ('sf_nut', None), ('toy_blocks', None), ('plush_dog', None), ('plush_cat', None), ('plush_bear', '#b9825a'), ('toy_rings', None), ('sf_nut', None))): A.put(n, -L + 0.22 + i * 0.32, -0.15, 2.05, h=180 + (i * 37) % 17 - 8, solid=False, **({'tint': t} if t else {}))
    heap(K, x0 + 0.42, 2.2, 0.25, [(0, -0.45, 0, 0, 5, 0.9), (4, 0.15, 0.02, 0, -8, 0.9), (2, 0.15, 0.0, 0.19, 12, 0.9), (1, 0.62, 0.0, 0, 4, 0.8), (3, 1.4, 0.0, 0, 20, 1.0), (5, 1.85, 0.03, 0, 0, 0.9), (0, 2.4, 0.0, 0, 8, 0.9)], 270)


# ------------------------------------------------------------------------- the village behind the glass along the court
def village(K, m):
    r = random.Random(24); y0, y1, xa, xb, nx, ny = DEEP + 0.15, YB, XW + 0.02, XB, 5, 44; hill = lambda x, y: 0.40 + 0.10 * (x - xa) / (xb - xa) + 0.05 * math.sin(y * 1.3) + 0.035 * math.sin(y * 3.1 + x * 4); on = lambda n, x, y, dz=-0.02, **k: K.put(n, x, y, hill(x, y) + dz, solid=False, **k)
    K.add('snow', [(x, y, hill(x, y)) for j in range(ny + 1) for i in range(nx + 1) for x, y in [(xa + (xb - xa) * i / nx, y0 + (y1 - y0) * j / ny)]], [(j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i) for j in range(ny) for i in range(nx)], m['snow'], smooth=True)
    for x, z, a, k, q in ((XB - 0.02, 1.55, 0.34, 0.8, 'hill'), (XB - 0.05, 1.05, 0.26, 1.25, 'hill2')): D.sheet(K, 'hills', [[y0, 0.3], [y1, 0.3]] + [[y, z + a * math.sin(k * y + z * 5) + a * 0.35 * math.sin(2.7 * k * y)] for y in (y1 - (y1 - y0) * i / 40 for i in range(41))], [], lambda u, v, x=x: (x, u, v), m[q], (-1, 0, 0))
    P.At(K, XB - 0.012, 12.6, 270).turn('moon', [[0.36, 0.0], [0.0, 0.002]], 0, 0, 3.05, K.glow('#fff3d0', 2.2), 36, 1); A = P.At(K, XB - 0.012, 0, 270); [A.face('star', y, z, y + 0.024, z + 0.024, 0, m['lit']) for y, z in ((-r.uniform(y0 + 0.2, y1 - 0.2), r.uniform(2.2, 3.7)) for _ in range(46))]
    for i, (y, x, s, h) in enumerate(((10.75, -6.15, 1.9, 262), (12.0, -6.30, 1.6, 280), (13.45, -6.12, 2.1, 270), (15.6, -6.28, 1.7, 255), (17.0, -6.10, 2.0, 285), (18.55, -6.32, 1.6, 270), (20.2, -6.12, 2.1, 262), (21.45, -6.30, 1.7, 275))): on('sf_house%d' % (i % 4), x, y, -0.03, h=h, s=s)
    for i, y in enumerate((11.35, 12.60, 12.85, 14.10, 15.05, 16.20, 16.42, 17.65, 17.95, 19.05, 19.80, 20.85)): on('sf_fir', -6.0 - 0.05 * (i % 3), y, h=i * 50, s=(1.45, 1.1, 1.3, 0.95)[i % 4])
    for i, y in enumerate((10.45, 11.75, 13.2, 14.35, 15.85, 16.9, 18.75, 20.05, 20.5, 21.2)): on('sf_fir', -6.76, y, h=i * 70, s=(0.62, 0.45, 0.72)[i % 3])
    [on('fir_home', -6.36, y, -0.03, s=s, h=y * 40) for y, s in ((14.6, 0.78), (19.45, 0.72))]
    for y, h, L in ((11.35, 250, ((0, 0, 0, 0, 0, 0.9), (3, 0.30, 0.04, 0, 20, 0.8))), (16.35, 290, ((1, 0, 0, 0, 0, 0.9), (2, 0.28, 0.02, 0, -20, 0.9), (5, -0.26, 0.05, 0, 10, 0.8))), (20.9, 270, ((4, 0, 0, 0, 5, 0.8), (1, 0.32, 0, 0, 30, 0.7)))): heap(K, -6.66, y, hill(-6.66, y) - 0.02, L, h)
    on('toy_horse', -6.62, 12.75, h=250, s=0.85, tint='#c2322b'); on('toy_horse', -6.62, 17.85, h=292, s=0.85, tint='#f4f1ea'); [on('sf_nut', -6.62, y, h=h, s=2.4) for y, h in ((10.12, 272), (21.95, 268))]
    on('sf_sled', -6.62, 15.25, 0.0, h=350, s=0.9); on('plush_bear', -6.62, 15.32, 0.16, h=275, s=1.3, tint='#b9825a'); on('plush_rabbit', -6.60, 18.25, 0.0, h=262, s=1.2, tint='#f4eee6'); on('plush_dog', -6.70, 13.95, 0.0, h=282, s=1.7)
    for i in range(13): x, y, z = -6.45 + 0.22 * math.sin(i * 1.3), y0 + 0.6 + (y1 - y0 - 1.2) * i / 12, 2.62 + 0.40 * math.sin(i * 2.1); K.put('sf_flake', x, y, z, h=270, s=0.42 + 0.22 * (i % 3), solid=False); D.strand(K, 'thread', [([(x, y, z + 0.1), (x, y, H)], False)], 0.0012, m['white'])


# ------------------------------------------------------------------------- light, garlands, what hangs under the ceiling
def overhead(K, m, f):
    z, (X, Y) = H - 0.24, SANTA; lay = lambda p, q, L, lm=4800: P.track(K, p, q, z, L, m['black'], m['lens'], lm=lm, k=3700, deg=40)
    lay((-6.2, 2.6), (-1.2, 2.6), [(0.10, (-5.6, 4.0, 1.7), 1.0, 44), (0.34, (-5.4, 4.1, 0.9), 0.8, 48), (0.62, (X, Y, 0.95), 1.25, 34), (0.88, (-4.4, 1.2, 0.6), 0.9, 48)]); lay((-6.0, 4.9), (-0.6, 4.9), [(0.05, (-6.6, 8.2, 0.9), 0.8, 40), (0.34, (X, Y, 0.8), 1.0, 40), (0.55, (FX, FY, 2.7), 1.0, 44), (0.80, (FX + 0.4, FY, 1.7), 1.0, 44), (0.97, (-1.4, 2.4, 0.2), 0.7, 60)]); lay((-1.0, 7.2), (6.4, 7.2), [(0.10, (0.0, DEEP, 1.7), 1.1, 46), (0.20, (-2.0, 7.8, 0.4), 0.8, 50), (0.62, (4.4, 6.9, 0.95), 1.0, 46), (0.80, (5.4, 6.9, 0.95), 0.8, 46)])
    lay((2.4, 4.9), (6.2, 4.9), [(0.15, (4.3, 3.45, 0.7), 0.9, 42), (0.55, (4.4, 3.4, 0.7), 0.9, 42), (0.85, (6.9, 4.6, 1.2), 1.0, 46), (0.98, (6.9, 5.4, 1.4), 0.8, 46)]); lay((2.4, 2.6), (6.2, 2.6), [(0.10, (4.45, 0.2, 1.6), 0.6, 60), (0.45, (4.3, 3.45, 0.7), 0.9, 42), (0.80, (6.9, 2.3, 1.2), 1.0, 46), (0.97, (6.9, 3.2, 1.4), 0.9, 46)])
    [P.track(K, (-6.86, a), (-6.86, a + 3.7), H - 0.03, [(t, (-6.05, a + 3.7 * t + d, 0.7), 0.75, 58) for t, d in ((0.10, 0.2), (0.50, -0.2), (0.90, 0.1))], m['black'], m['lens'], lm=3000, k=3100, deg=50) for a in (10.0, 14.2, 18.4)]; [S.tinted(K.lamp('panel', -6.0, y, H - 0.10, lm=1700, k=6500, w=0.5, d=3.0, aim=(-5.85, y, 1.6)), '#a9c6ff') for y in (11.6, 15.9, 20.2)]
    [K.lamp('panel', x, y, z - 0.10, lm=2600, k=3700, w=1.4, d=1.4) for x, y in ((-2.6, 1.7), (0.4, 3.8), (0.2, 7.6), (3.6, 5.8))]; [K.lamp('panel', x, y, 2.7, lm=1100, k=3500, w=1.6, d=1.6, aim=(x, y, H)) for x, y in ((-3.6, 3.7), (3.2, 3.7), (0.0, 6.2))]      # (what the many small lamps of the garlands and the tree add to it, on the floor and on the boards overhead)
    g = lambda x, y, h: K.put('garland', x, y, H - 0.42, h=h, solid=False); [g(XW + 0.34, y, 90) for y in (1.25, 3.35, 5.55, 7.65)]; [g(x, 0.34, 180) for x in (-4.6, 4.6)]; [g(x, DEEP - 0.28, 180) for x in (-0.9, 1.0)]; [g(XE - 0.27, y, 270) for y in (2.4, 4.6)]
    for i, (x, y, dz, s) in enumerate(((-0.6, 1.8, 0.55, 1.0), (0.7, 3.4, 0.8, 0.8), (0.1, 5.6, 0.6, 1.1), (1.8, 5.9, 0.9, 0.75), (-2.2, 6.0, 0.75, 0.9), (2.6, 1.6, 0.7, 0.9), (4.2, 5.9, 0.6, 0.8), (-3.3, 5.1, 0.6, 0.75), (0.9, 7.9, 0.7, 0.9))): K.put('sf_flake', x, y, H - dz, h=i * 47, s=s, solid=False); D.strand(K, 'thread', [([(x, y, H - dz + 0.28 * s), (x, y, H)], False)], 0.0012, m['white'])
    [P.sprinkler(K, f, x, y, H) for x, y in ((-3.0, 3.8), (3.2, 3.8), (0.0, 6.4))]; P.smoke(K, f, 1.2, 4.0, H); P.camera(K, f, 2.0, 8.6, H)


def marks(K):
    K.mark('staff', 0, 0, 0, 0, top='#1f5a3a', legs='#2b2622', apron='#b3141f'); W_ = S.way(K)
    W_((0.0, 0.0), (0.0, 1.7), (0.0, 5.4), (0.0, 8.3)); W_((0.0, 1.7), (2.4, 1.7), (5.5, 1.7), (5.8, 3.4), (5.6, 5.6), (2.4, 5.6), (0.0, 5.4)); W_((2.4, 1.7), (2.55, 3.4), (2.4, 5.6)); W_((2.4, 5.6), (2.3, 8.3), (6.5, 8.3), (6.5, 6.2), (5.6, 5.6)); W_((-1.75, 1.0), (-1.75, 2.9)); W_((0.0, 1.7), (-1.75, 1.7)); W_((0.0, 5.4), (-0.7, 5.3), (-2.4, 5.3), (-3.2, 5.6))
    for i, (x, y) in enumerate(((-1.78, 2.90), (-1.75, 2.20), (-1.80, 1.50), (-1.45, 0.95))): K.mark('idle', x, y, 0, 350 - i * 8, role='queue', n=i + 1)
    for x, y, h in ((2.78, 3.45, 90), (4.25, 4.95, 180), (4.35, 1.95, 0), (5.85, 2.6, 90), (0.35, 8.35, 0), (2.35, 8.35, 20)): K.mark('idle', x, y, 0, h, role='browse')
    K.mark('idle', -2.3, 5.35, 0, 300, role='look'); K.mark('idle', 0.55, 6.1, 0, 285, role='look')
