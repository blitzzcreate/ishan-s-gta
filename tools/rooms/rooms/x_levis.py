# The jeans store in Bellevue after photographs of it: a wide opening without a door in a flat frame of upright fins, blue between them at one end, white in the middle, bare wood at the other. Behind it a long bright room:
# a polished floor, black frames full of jeans and jackets along both walls with lit pictures of cloth over them, two islands of folded jeans with mannequins beside them, and at the far end, under a panel of light,
# the tailor's workbench in a cage of black steel: threads by the hundred, patches, two stools. Behind that, in a frame of oak, the fitting rooms.
# Its real opening looks into a shopping mall; here it looks into the street.
import math, random, sys, json
from pathlib import Path
from mathutils import Vector, Matrix
sys.path.insert(0, str(Path(__file__).resolve().parent.parent)); import parts as P, xkit
from parts import At
from garments.racks import shade, rail, pile, doll, many
OX0, OX1, OH, WALL = -3.15, 3.05, 2.56, 0.30      # the opening, and how thick the wall is
FX0, FX1, FH = -4.55, 4.55, 3.52      # the frame of fins round it
ROOM = dict(w=9.4, d=14.8, h=3.55, front=dict(glass=[OX0, OX1], sill=0.0, head=OH, door=[OX0, OX1], hinge='l', wall=WALL, own=True, leaves=0), seed=17)
LOOKS = [dict(id='house', suits=['jeans'], stock='denim')]
SIZES = dict(stool_low=(0.36, 0.36, 0.46), till_shop=(0.32, 0.28, 0.32), card_reader=(0.08, 0.16, 0.06), bag_paper=(0.32, 0.12, 0.46), extinguisher=(0.17, 0.2, 0.52))
BLUE = ['#1f3352', '#2c466c', '#3f6190', '#6484ab', '#8fa9c4', '#b9c8d6']; BLACK = ['#1b1c20', '#2b2c31', '#55585e']; WARM = ['#c98a4b', '#a5613a', '#d9c3a0', '#e9e2d2']; REST = ['#e9e7e1', '#4f6b52', '#a33a2e', '#d9a441', '#8b9097']


def two(m): q = json.loads(m['room']); q['two'] = 1; m['room'] = json.dumps(q); return m      # (it is seen from both sides)


def build(K):
    w, d, h = K.w / 2, K.d, K.h; f = P.fixtures(K); P.ghosts(K, SIZES); T = At(K); K.rows = {'hung_jeans', 'hung_trucker', 'hung_tee', 'hung_shirt', 'hung_flannel', 'hung_hoodie', 'fold_jeans', 'fold_tee'}
    m = dict(K=K, T=T, f=f, w=w, d=d, h=h, r=K.rnd, floor=K.mat('concrete_floor', tint='#d6c4a6', rough=0.62), white=K.paint('#f3f2ee', 0.88), wall=K.paint('#dcd9d2', 0.9), rear=K.paint('#bdb6a8', 0.9), black=K.paint('#17181a', 0.55), steel=K.paint('#1a1b1d', 0.40, 0.6), oak=K.mat('wood_oak', tint='#d9ae78'), ply=K.mat('wood_ply', tint='#e3cba2'), lens=K.glow('#fff4e4', 11.0), panel=K.glow('#fffaf2', 5.2), light=K.glow('#f4f7ff', 3.4), denim=K.mat('denim', tint='#4a6488'), mirror=K.paint('#eef0f0', 0.02, 1.0), dark=K.paint('#232426', 0.7))
    for part in (front, shell, ceiling, sides, pictures, islands, cage, rear_wall, cabins): part(**m)
    ways(K)
    K.cam('street', (0.4, -8.6, 1.62), (0.0, 0, 1.72), 25); K.cam('a', (0.2, 0.2, 1.62), (0.0, 9.0, 1.32), 21); K.cam('b', (-0.9, 7.2, 1.62), (0.6, 0.0, 1.25), 21); K.cam('c', (0.4, 4.6, 1.6), (-4.5, 5.6, 1.45), 23); K.cam('d', (-0.6, 4.2, 1.6), (4.5, 3.4, 1.35), 23); K.cam('e', (-0.5, 5.9, 1.55), (0.15, 9.6, 1.35), 27); K.cam('t', (-0.9, 1.35, 1.5), (-2.4, 3.0, 0.85), 30)


def front(K, T, f, oak, ply, black, steel, **_):
    before = set(K.col['shell'].objects); y0 = -WALL; n = 65; step = (FX1 - FX0 - 0.06) / (n - 1)
    mix = lambda a, b, t: '#' + ''.join('%02x' % round(int(a[i:i + 2], 16) * (1 - t) + int(b[i:i + 2], 16) * t) for i in (1, 3, 5)); SET = [(0.0, '#1f62a6'), (0.24, '#2f70b4'), (0.40, '#8eaad6'), (0.52, '#e8ecf6'), (0.60, '#f3f2ee'), (0.72, '#dcc49c'), (1.0, '#c9a673')]
    def tone(t): i = next(i for i in range(len(SET) - 1) if t <= SET[i + 1][0] + 1e-9); a, b = SET[i], SET[i + 1]; return mix(a[1], b[1], round((t - a[0]) / (b[0] - a[0]) * 4) / 4)
    glow = K.glow('#dfe9ff', 1.6); back = K.paint('#141516', 0.6)
    for x0, x1, z0 in ((FX0, OX0 - 0.05, 0.14), (OX0 - 0.05, OX1 + 0.05, OH + 0.05), (OX1 + 0.05, FX1, 0.14)): T.box('back', x0, y0 - 0.03, z0, x1, y0 + 0.001, FH, back, 0)
    for i in range(n):
        x = FX0 + 0.03 + i * step; low = 0.14 if x < OX0 - 0.06 or x > OX1 + 0.06 else OH + 0.045; t = i / (n - 1); side = K.paint(tone(t), 0.55); K.box('fin', x - 0.021, y0 - 0.142, low, x + 0.021, y0 - 0.028, FH, ply)      # (sixty-five of them, seen by whoever drives by: no more corners than they need)
        if i < n - 1:
            u = x + step; lo = 0.14 if u < OX0 - 0.02 or x > OX1 - 0.02 else OH + 0.045; T.face('field', x + 0.021, lo, u - 0.021, FH, y0 - 0.034, side); flank = lambda q, z, turn: T.quad('flank', [(q, y0 - 0.139, z), (q, y0 - 0.032, z), (q, y0 - 0.032, FH - 0.004), (q, y0 - 0.139, FH - 0.004)][::turn], side); flank(x + 0.0220, lo, 1); flank(u - 0.0220, max(lo, 0.14 if u < OX0 - 0.06 or u > OX1 + 0.06 else OH + 0.045), -1)
            if t < 0.68: T.face('led', u - 0.031, lo + 0.01, u - 0.024, FH - 0.02, y0 - 0.036, glow)
    for x0, x1, z0, z1, q in ((FX0 - 0.012, FX1 + 0.012, FH, FH + 0.022, 0.150), (FX0 - 0.012, OX0 - 0.05, 0, 0.14, 0.150), (OX1 + 0.05, FX1 + 0.012, 0, 0.14, 0.150)): T.box('edge', x0, y0 - q, z0, x1, y0, z1, black, 0.002, 0)
    # the inside of the opening: boards of oak, an edge of black steel before them, a black foot
    for s, x in ((1, OX0), (-1, OX1)):
        T.box('edge', min(x - s * 0.05, x), y0 - 0.150, 0, max(x - s * 0.05, x), y0 - 0.02, OH + 0.05, steel, 0.002, 0); T.box('foot', min(x, x + s * 0.012), y0 - 0.02, 0, max(x, x + s * 0.012), 0.30, 0.14, black, 0.001, 0)
        for k in range(4): a = y0 - 0.02 + k * 0.155; T.box('board', min(x - s * 0.02, x + s * 0.006), a + 0.001, 0.14, max(x - s * 0.02, x + s * 0.006), min(0.30, a + 0.154), OH, oak, 0.0015, 2)
    T.box('edge', OX0 - 0.05, y0 - 0.150, OH, OX1 + 0.05, y0 - 0.02, OH + 0.045, steel, 0.002, 0); [T.box('board', OX0 + (OX1 - OX0) * i / 5 + 0.001, y0 - 0.02, OH - 0.004, OX0 + (OX1 - OX0) * (i + 1) / 5 - 0.001, 0.30, OH + 0.02, oak, 0.0015, 0) for i in range(5)]
    # its name: a dark red plate at the upper right, and a small one that hangs out over the sidewalk on the left
    red = K.paint('#8e1b22', 0.42); x, z = 2.55, 3.05; T.box('plate', x - 0.62, y0 - 0.20, z - 0.27, x + 0.62, y0 - 0.150, z + 0.27, red, 0.004); ink = K.paint('#f6f4ef', 0.5); xkit.letters(T, 'Levi’s', 'inter_700', 0.40, x, y0 - 0.200, z - 0.145, 0.008, ink)
    x, z = FX0 + 0.10, 2.62; T.box('arm', x - 0.018, y0 - 0.72, z + 0.02, x + 0.018, y0 - 0.14, z + 0.05, black, 0.003); [T.box('strap', x - 0.004, y0 + q, z - 0.05, x + 0.004, y0 + q + 0.02, z + 0.02, black, 0.001) for q in (-0.62, -0.28)]; T.box('blade', x - 0.022, y0 - 0.70, z - 0.33, x + 0.022, y0 - 0.20, z - 0.05, red, 0.003)
    for h in (90, 270): xkit.letters(At(K, x, y0 - 0.45, h), 'Levi’s', 'inter_700', 0.165, 0, -0.022, z - 0.250, 0.004, ink, fine=2, sides=False)
    for o in K.col['shell'].objects:
        if o not in before: o['part'] = 'front'


def shell(K, T, w, d, h, floor, white, wall, rear, black, f, **_):
    P.sheet(K, 'floor', -w, 0, w, d, 0, floor); P.sheet(K, 'ceil', -w, 0, w, d, h, white, False); P.front_wall(K, wall); At(K, -w, 0, 90).face('left', 0, 0, d, h, 0, wall); At(K, w, 0, 270).face('right', -d, 0, 0, h, 0, wall); At(K, 0, d).face('rear', -w, 0, w, h, 0, wall)
    K.wall([(OX1, 0), (w, 0), (w, d), (-w, d), (-w, 0), (OX0, 0)])
    for x0, y0, x1, y1 in ((-w, 0, -w + 0.012, 12.4), (w - 0.012, 0, w, 12.4)): T.box('skirt', x0, y0, 0, x1, y1, 0.10, black, 0.002)
    for x0, x1 in ((-w, OX0 - 0.03), (OX1 + 0.03, w)): T.box('skirt', x0, 0, 0, x1, 0.012, 0.10, black, 0.002)


def ceiling(K, T, w, h, lens, panel, white, black, f, **_):      # small oblong lamps let into it in rows, and over the workbench one large panel of light
    aim = {-1: [(-4.1, 1.35), (-4.2, 0.95), (-4.0, 1.9)], 1: [(4.1, 1.35), (4.2, 0.95), (4.0, 1.9)]}
    for j in range(9):
        y = 0.95 + j * 1.28
        for i, x in enumerate((-3.05, -1.72, 1.72, 3.05)):
            T.box('trim', x - 0.062, y - 0.040, h - 0.004, x + 0.062, y + 0.040, h, f['white'], 0.001); T.box('lens', x - 0.050, y - 0.028, h - 0.006, x + 0.050, y + 0.028, h - 0.0035, lens, 0)
            s = -1 if x < 0 else 1; far = abs(x) > 2; tx, tz = aim[s][j % 3] if far else (x * 0.62, 0.9); K.lamp('spot', x, y, h - 0.03, lm=1500 if far else 1150, k=3600, deg=52 if far else 74, soft=0.75, r=0.045, aim=(tx, y + (0.25 if j % 2 else -0.2), tz))
        if j % 2 == 0 and j < 5: T.box('lens', -0.05, y - 0.028, h - 0.006, 0.05, y + 0.028, h - 0.0035, lens, 0); K.lamp('spot', 0, y, h - 0.03, lm=1000, k=3600, deg=80, soft=0.8, r=0.045)
    x0, x1, y0, y1 = -1.62, 1.62, 7.15, 9.0; T.box('box', x0 - 0.03, y0 - 0.03, h - 0.20, x1 + 0.03, y1 + 0.03, h, white, 0.003); P.sheet(K, 'glare', x0, y0, x1, y1, h - 0.201, panel, False); K.lamp('panel', 0, (y0 + y1) / 2, h - 0.23, lm=9500, k=4300, w=x1 - x0, d=y1 - y0)
    for x, y in ((-2.4, 2.8), (2.4, 2.8), (-2.4, 6.8), (2.4, 6.8), (0, 11.4)): P.sprinkler(K, f, x, y, h)
    P.smoke(K, f, 0.9, 4.4, h); P.camera(K, f, 4.2, 0.5, h); P.camera(K, f, -4.2, 0.5, h); P.speaker(At(K, w, 0, 270), f, -12.0, 3.2); P.vent(At(K, 0, 0, 0), f, -2.6, 3.24, 0.9, 0.2); P.exit_sign(At(K, 0, 0, 0), f, 0, 2.98)


BAYS = [1.30 + 1.22 * i for i in range(9)]; X = 0.46      # the frames along the walls: where their posts stand, how far they come into the room


def sides(K, T, w, r, steel, oak, black, dark, **_):
    G = {-1: [('jeans', BLUE[1], 4), ('shirt', REST[0], 4), ('trucker', BLUE[3], 3), 'stack', ('jeans', BLACK[0], 4), ('tee', REST[1], 4), ('trucker', BLUE[1], 3), ('jeans', BLUE[4], 4)], 1: ['stack', 'stack', ('trucker', BLUE[2], 3), ('flannel', REST[2], 3), ('jeans', BLUE[2], 4), 'stack', ('tee', REST[0], 4), ('jeans', BLACK[2], 4)]}
    more = {-1: ['tee', 'flannel', 'jeans', None, 'trucker', 'jeans', 'tee', 'trucker'], 1: [None, None, 'jeans', 'tee', 'trucker', None, 'jeans', 'tee']}
    for s in (-1, 1):
        A = At(K, s * w, 0, 90 if s < 0 else 270); g = lambda y: y if s < 0 else -y; box = lambda n, a, b0, z0, b, b1, z1, m, e=0.002: A.box(n, min(g(a), g(b)), -b1, z0, max(g(a), g(b)), -b0, z1, m, e, 0)
        for y in BAYS: box('post', y - 0.016, X - 0.032, 0, y + 0.016, X, 2.18, steel); box('post', y - 0.016, 0.004, 0, y + 0.016, 0.03, 2.18, steel); [box('tie', y - 0.012, 0.03, z, y + 0.012, X - 0.032, z + 0.024, steel, 0.001) for z in (0.06, 2.156)]
        box('beam', BAYS[0], X - 0.032, 2.150, BAYS[-1], X, 2.18, steel); box('shelf', BAYS[0] + 0.016, 0.01, 1.905, BAYS[-1] - 0.016, X - 0.004, 1.945, black, 0.002); box('board', BAYS[0] + 0.016, X - 0.006, 1.875, BAYS[-1] - 0.016, X + 0.018, 1.975, K.mat('wood_oak', tint='#d9ae78'), 0.003); K.block(min(s * w, s * (w - X)), BAYS[0], max(s * w, s * (w - X)), BAYS[-1], 2.0)
        K.lamp('panel', s * (w - 0.25), (BAYS[0] + BAYS[-1]) / 2, 1.895, lm=2600, k=3800, w=0.05, d=BAYS[-1] - BAYS[0] - 0.1, aim=(s * (w - 0.20), (BAYS[0] + BAYS[-1]) / 2, 0.6)); box('strip', BAYS[0] + 0.05, 0.22, 1.897, BAYS[-1] - 0.05, 0.25, 1.904, K.glow('#fff4e4', 7.0), 0)
        for i, a in enumerate(G[s]):
            y0, y1 = BAYS[i] + 0.02, BAYS[i + 1] - 0.02; id = ('L' if s < 0 else 'Q') + str(i); xr = s * (w - 0.245)
            if a == 'stack':      # shelves of folded jeans from the floor up, a shelf for every cut
                hold = []
                for j, z in enumerate((0.16, 0.50, 0.84, 1.18, 1.52)):
                    box('shelf', y0 - 0.004, 0.01, z - 0.022, y1 + 0.004, X - 0.03, z, black, 0.001); box('lip', y0 - 0.004, X - 0.034, z - 0.030, y1 + 0.004, X - 0.028, z + 0.004, K.mat('wood_oak', tint='#d9ae78'), 0.001)
                    for k in range(3): q = y0 + 0.205 + k * 0.385; c = (BLUE + BLACK)[(i * 5 + j * 2 + k * (3 if j % 2 else 1)) % 9]; n = r.randint(2, 3); pile(K, id, len(hold), s * (w - 0.215), q, z + 0.001, 90 if s < 0 else 270, n, c, 'fold_jeans', 0.047, fine=j == 2 and k == 1); hold.append(['jeans', round(s * (w - 0.45), 3), round(q, 3), z + 0.15, c])
                K.mark('rack', s * (w - X), (y0 + y1) / 2, 1.2, 270 if s < 0 else 90, id=id, sort='shelf', w=y1 - y0, holds=hold)
            else:
                kind, c, n = a; two = more[s][i]; z = 1.78; hold = []
                K.pipe('rail', [(xr, y0 - 0.01, z), (xr, y1 + 0.01, z)], 0.0125, steel, 10, res=1); L = [(kind, n - 1, c), (two, 3, (BLUE + REST)[(i * 3 + (s > 0)) % 11]), (kind, 2, (BLUE + BLACK)[(i * 2 + 3) % 9])]; hold = rail(K, id, xr, y0, y1, z, L, 0.052, out=(1, 90 if s < 0 else 270) if i == 2 else None, gaps=1, first=False)
                K.mark('rack', s * (w - X), (y0 + y1) / 2, z, 270 if s < 0 else 90, id=id, sort='rail', w=y1 - y0, holds=hold)
                if i % 2: q, t = (('sneakers', '#f4f2ec'), ('chunky', '#17181b'), ('ankle', '#7a4a2a'))[(i // 2 + (s > 0)) % 3]; K.put('ware_' + q, s * (w - 0.24), y0 + 0.36, 0.09, (90 if s < 0 else 270) + r.uniform(-14, 14), solid=False, tint=t, id=f'Z{id}_0_0'); pile(K, 'Y%s%d' % ('L' if s < 0 else 'Q', i), 0, s * (w - 0.22), y0 + 0.86, 0.09, 90 if s < 0 else 270, 3, BLUE[i % 6], 'fold_jeans', 0.047, fine=False)
                box('foot', y0 - 0.004, 0.01, 0.06, y1 + 0.004, X - 0.03, 0.088, black, 0.001)
        for k in range(16):      # up on the shelf: caps, folded shirts, a box
            y = BAYS[0] + 0.3 + k * 0.59; q = r.random()
            if q < 0.12: K.put('ware_hat_cap', s * (w - 0.23), y, 1.946, (90 if s < 0 else 270) + r.uniform(-20, 20), solid=False, tint=r.choice(BLUE[:3] + BLACK[:2] + REST[2:4]))
            elif q < 0.62: pile(K, 'X%s' % ('L' if s < 0 else 'Q'), k, s * (w - 0.22), y, 1.946, 90 if s < 0 else 270, r.randint(2, 4), r.choice(BLUE + REST[:2] + WARM[2:]), r.choice(('fold_tee', 'fold_jeans')), 0.027 if False else 0.045, fine=False)


def pictures(K, T, w, h, steel, black, light, **_):      # over the frames: lit cloths, some of them no more than cloth seen from close by, with its seams
    KINDS = [('denim_raw', '#33517e', 0.9), ('denim', '#8fa9c8', 0.8), ('canvas', '#c9a071', 0.6), ('denim_raw', '#17191e', 0.8), ('flannel', '#8c2f2b', 1.4), ('denim', '#dfe6ec', 0.9), ('leather', '#7a4a2a', 0.7)]; thread = K.paint('#c98a45', 0.7); brass = K.paint('#b87a45', 0.3, 1.0)
    for s in (-1, 1):
        A = At(K, s * w, 0, 90 if s < 0 else 270); y = 1.34; i = 0 if s < 0 else 3
        for wide in (1.62, 0.78, 0.84, 1.10, 0.80, 1.62, 0.86, 1.18):
            lib, c, size = KINDS[i % 7]; i += 1; a, b = (y, y + wide) if s < 0 else (-y - wide, -y); A.box('case', a, -0.085, 2.26, b, 0, 3.36, black, 0.003, 0); A.face('cloth', a + 0.012, 2.272, b - 0.012, 3.348, -0.086, K.mat(lib, tint=c, size=size)); m = (a + b) / 2; q = i % 4
            for o in (-0.012, 0.012): A.box('seam', m + (0.18 if q else -0.2) + o - 0.0018, -0.0885, 2.275, m + (0.18 if q else -0.2) + o + 0.0018, -0.086, 3.345, thread, 0) if q != 2 else A.box('seam', a + 0.014, -0.0885, 2.62 + o - 0.0018, b - 0.014, -0.086, 2.62 + o + 0.0018, thread, 0)
            if q == 1: A.turn('rivet', [[0.0, -0.012], [0.014, -0.010], [0.030, -0.003], [0.032, 0.0]], m - 0.12, -0.087, 2.95, brass, 20) if False else None
            K.lamp('panel', s * (w - 0.40), y + wide / 2, 3.42, lm=520 * wide, k=4200, w=0.04, d=wide * 0.9, aim=(s * w, y + wide / 2, 2.75)); y += wide + 0.05


def islands(K, T, w, r, steel, black, oak, ply, dark, **_):      # two low cases of folded jeans, each with a step of wood beside it for those who wear them; behind them a rail at half height
    for s in (-1, 1):
        x, y = s * 2.42, 3.05; a, b = x - 0.88, x + 0.88; c, e = y - 0.45, y + 0.45; T.box('foot', a, c, 0, b, e, 0.09, black, 0.002, 0); T.box('low', a, c, 0.09, b, e, 0.115, black, 0.002, 0); T.box('top', a, c, 0.725, b, e, 0.755, black, 0.003, 0)
        for px in (a, x - 0.012, b - 0.024): [T.box('post', px, q, 0.115, px + 0.024, q + 0.024, 0.725, steel, 0.001) for q in (c, e - 0.024)]
        K.block(a, c, b, e, 0.76); hold = []
        for k in range(8): i, j = k % 4, k // 4; px, py = a + 0.235 + i * 0.43, c + 0.225 + j * 0.45; n = r.randint(2, 5); col = (BLUE + BLACK + WARM[:1])[(k * 3 + (s > 0) * 4) % 10]; kind = 'fold_tee' if k in (2, 5) else 'fold_jeans'; pile(K, 'I%d' % (s > 0), k, px, py, 0.756, 180 + (180 if j else 0), n, col if kind == 'fold_jeans' else REST[k % 5], kind, 0.047 if kind == 'fold_jeans' else 0.026); hold.append(['jeans' if kind == 'fold_jeans' else 'tee', round(px, 3), round(py, 3), 0.95, col])
        for k in range(4): pile(K, 'X%d' % (s > 0), k, a + 0.235 + k * 0.43, y, 0.116, 180, r.randint(3, 6), (BLUE + BLACK)[(k * 2 + (s > 0)) % 9], 'fold_jeans', 0.047, fine=False)
        K.mark('rack', x, y, 0.756, 0, id='I%d' % (s > 0), sort='table', w=1.76, holds=hold)
        u = s * 0.98; T.box('step', u - 0.52, c, 0.06, u + 0.52, e + 0.10, 0.30, oak, 0.003, 0); T.box('foot', u - 0.50, c + 0.02, 0, u + 0.50, e + 0.08, 0.06, black, 0); K.block(u - 0.52, c, u + 0.52, e + 0.10, 0.31)
        # a rail behind them, both sides of it free
        y2 = 4.62; x0, x1 = (s * 3.30, s * 1.30)[::1 if s < 0 else -1]; z = 1.42
        for px in (x0, x1): T.box('post', px - 0.014, y2 - 0.014, 0, px + 0.014, y2 + 0.014, z, steel, 0.002, 0); T.box('foot', px - 0.018, y2 - 0.24, 0, px + 0.018, y2 + 0.24, 0.018, steel, 0.002, 0)
        K.pipe('rail', [(x0, y2, z), (x1, y2, z)], 0.013, steel, 10, res=1); K.block(min(x0, x1), y2 - 0.24, max(x0, x1), y2 + 0.24, 1.5); hold = []; n = 26; col = [('trucker', BLUE[4]), ('tee', REST[0]), ('jeans', BLUE[2]), ('hoodie', REST[4]), ('tee', REST[3]), ('trucker', BLUE[1])]; q = x0 + 0.08; t = 0
        for g, (kind, c2) in enumerate(col if s < 0 else col[::-1]):
            xs = []
            for k in range(3 + g % 2): q += r.uniform(0.062, 0.105); xs.append(q); K.put(many(K, 'hung_' + kind), q, y2, z, 90 + r.gauss(0, 4), s=r.uniform(0.96, 1.03), solid=False, tint=shade(c2, r.uniform(0.95, 1.05)), id=f'B{int(s > 0)}_{g}_{k}')
            hold.append([kind, round(sum(xs) / len(xs), 3), y2, z, c2])
        K.mark('rack', (x0 + x1) / 2, y2, z, 0, id='B%d' % (s > 0), sort='rail', both=1, w=abs(x1 - x0), holds=hold)
    doll(K, 'M1', 'doll_j', -1.20, 2.92, 0.301, 172, (BLUE[2], REST[0], BLUE[1], '#f4f2ec')); doll(K, 'M2', 'doll_k', -0.72, 3.22, 0.301, 196, (WARM[0], BLUE[4], '#17181b')); doll(K, 'M3', 'doll_e', 0.76, 2.90, 0.301, 170, (REST[1], BLACK[0], '#f4f2ec')); doll(K, 'M4', 'doll_l', 1.22, 3.22, 0.301, 192, (BLUE[4], REST[0], BLACK[0], '#4a2e1f'))


def cage(K, T, r, steel, oak, black, dark, lens, denim, **_):      # the tailor's workbench under a cage of black steel
    x0, x1, y0, y1, z = -1.36, 1.36, 8.05, 10.35, 2.78; b = 0.034
    for x in (x0, x1 - b, x0 + 0.86): [T.box('post', x, y, 0, x + b, y + b, z, steel, 0.002, 0) for y in ((y0, y1 - b) if x != x0 + 0.86 else (y0,))]
    for zz in (z - b, 2.42): [T.box('beam', x0, y, zz, x1, y + b, zz + b, steel, 0.002, 0) for y in (y0, y1 - b)]; [T.box('beam', x, y0, zz, x + b, y1, zz + b, steel, 0.002, 0) for x in (x0, x1 - b)]
    [T.box('beam', x, y0, z - b, x + b, y1, z, steel, 0.002, 0) for x in (-0.46, 0.44)]
    # the bench: a top of thick oak; on the right a black front full of patches, on the left one sits at it
    T.box('top', x0 - 0.02, y0 - 0.06, 0.94, x1 + 0.02, y0 + 0.62, 0.995, K.mat('butcher_block', tint='#e2bd8a'), 0.004); T.box('front', x0 + 1.12, y0, 0.05, x1, y0 + 0.03, 0.94, black, 0.002, 0); T.box('back', x0 + b, y0 + 0.58, 0.05, x1 - b, y0 + 0.61, 0.94, K.mat('wood_oak', tint='#a97a4c'), 0.002, 0); T.box('side', x1 - 0.03, y0, 0.05, x1, y0 + 0.6, 0.94, black, 0.002, 0); T.box('foot', x0 + 1.12, y0 + 0.02, 0, x1 - 0.02, y0 + 0.6, 0.05, black, 0); K.block(x0, y0 - 0.06, x1, y0 + 0.62, 1.0)
    patch = lambda q, rough=0.8: K.paint(q, rough); A = At(K, 0, y0); n = 14
    for x, zz, s, q, kind in ((0.05, 0.70, 0.085, '#c23a2c', 1), (0.30, 0.74, 0.060, '#e9e2d2', 0), (0.28, 0.52, 0.070, '#d9a441', 1), (0.02, 0.42, 0.075, '#2f6b52', 0), (0.55, 0.66, 0.105, '#d8b23a', 2), (0.52, 0.34, 0.080, '#b9c8d6', 0), (0.85, 0.72, 0.070, '#a33a2e', 0), (0.86, 0.46, 0.095, '#3f6190', 1), (1.12, 0.62, 0.080, '#e9e2d2', 2), (1.12, 0.32, 0.075, '#c98a4b', 1), (0.28, 0.24, 0.060, '#e58fb0', 1)):
        P0 = [(x + s * math.cos(t), zz + s * math.sin(t)) for t in (math.tau * i / 24 for i in range(24))] if kind else [(x - s, zz - s * 0.8), (x + s, zz - s * 0.8), (x + s, zz + s * 0.8), (x - s, zz + s * 0.8)]; m = len(P0); A.mesh('patch', [(p, -0.0035, q_) for p, q_ in P0] + [(p, 0.0, q_) for p, q_ in P0], [tuple(range(m))] + [(i, m + i, m + (i + 1) % m, (i + 1) % m) for i in range(m)], patch(q))
        if kind == 2: A.mesh('ring', [(x + s * k * math.cos(t), -0.0050, zz + s * k * math.sin(t)) for k in (0.62, 0.80) for t in (math.tau * i / 24 for i in range(24))], [(i, (i + 1) % 24, 24 + (i + 1) % 24, 24 + i) for i in range(24)], patch('#1b1c20'))
        if kind == 1: A.box('bar', x - s * 0.62, -0.0055, zz - s * 0.13, x + s * 0.62, -0.0034, zz + s * 0.13, patch('#f1ece0'), 0)
    for x in (-1.02, -0.52): stool(K, x, y0 - 0.02, steel, oak)
    # thread by the hundred, in the order of the rainbow, on a slanting board behind the bench
    RAIN = ['#f1ece0', '#e9d9a8', '#e0b13c', '#d9822b', '#c4452c', '#9a1f26', '#7a2a4a', '#5a3a78', '#33427e', '#2f5f9a', '#3f8a9a', '#2f7a5a', '#5d8a3a', '#8b8f3a', '#7b553b', '#4a2e1f', '#8c8d8e', '#2b2c31']
    yb = y0 + 1.32; T.box('board', x0 + 0.36, yb, 1.02, x1 - 0.30, yb + 0.02, 1.62, K.mat('wood_ply', tint='#d9bd90'), 0.002, 0); K.block(x0 + 0.36, yb - 0.1, x1 - 0.30, yb + 0.1, 1.6); own = [P.own(K, 'spool%d' % i, lambda A, q=q: A.turn('spool', [[0.0, -0.044], [0.0130, -0.044], [0.0145, -0.036], [0.0145, -0.010], [0.0120, -0.003]], 0, 0, 0, K.paint(q, 0.62), 6)) for i, q in enumerate(RAIN)]
    for j in range(8):
        for i in range(27): K.put(own[(i * 18 // 27 + (j // 3)) % 18], x0 + 0.42 + i * 0.0725, yb, 1.085 + j * 0.066, 180, solid=False)
    T.box('leg', x0 + 0.38, yb - 0.01, 0, x0 + 0.42, yb + 0.03, 1.02, steel, 0.001); T.box('leg', x1 - 0.36, yb - 0.01, 0, x1 - 0.32, yb + 0.03, 1.02, steel, 0.001)
    machine(K, T, -0.86, y0 + 0.27, 0.995, black, steel, oak); K.put('till_shop', 0.62, y0 + 0.30, 0.995, h=4, solid=False); K.put('card_reader', 0.26, y0 + 0.14, 0.995, h=172, solid=False); K.put('bag_paper', 1.10, y0 + 0.32, 0.995, h=168, s=0.86, solid=False); pile(K, 'X9', 0, -0.32, y0 + 0.32, 0.996, 176, 2, BLUE[3]); T.box('mat', -0.72, y0 + 0.02, 0.995, -0.50, y0 + 0.20, 0.998, K.paint('#2f6b52', 0.8), 0.001)
    for k, (kind, c, x) in enumerate((('trucker', BLUE[3], -0.98), ('jeans', BLUE[2], -0.42), ('trucker', BLUE[1], 0.10), ('jeans', BLUE[4], 0.56), ('trucker', BLACK[0], 1.02))): K.put('hung_' + kind, x, y1 - 0.42, 2.42 - 0.03, 180 + r.uniform(-14, 14), s=0.94, solid=False, tint=c, id=f'W_{k}_0')
    K.pipe('rail', [(x0, y1 - 0.42, 2.39), (x1, y1 - 0.42, 2.39)], 0.012, steel, 10, res=1); K.mark('rack', 0, y1 - 0.2, 2.39, 180, id='W', sort='rail', w=2.5, holds=[[kind, x, round(y1 - 0.42, 3), 2.39, c] for kind, c, x in (('trucker', BLUE[3], -0.98), ('jeans', BLUE[2], -0.42), ('trucker', BLUE[1], 0.10), ('jeans', BLUE[4], 0.56), ('trucker', BLACK[0], 1.02))])
    # the round sign over it
    B = At(K, -0.90, y0 - 0.03); R = 0.36; B.mesh('disc', [(R * math.cos(t), 0.0, 2.24 + R * math.sin(t)) for t in (math.tau * i / 48 for i in range(48))], [tuple(range(48))], black); B.mesh('disc', [(R * math.cos(t), 0.012, 2.24 + R * math.sin(t)) for t in (math.tau * i / 48 for i in range(48))], [tuple(reversed(range(48)))], black); white = K.glow('#fff8ee', 3.0)
    for a, b2 in ((0.318, 0.342), (0.262, 0.270)): B.mesh('ring', [(q * math.cos(t), -0.004, 2.24 + q * math.sin(t)) for q in (a, b2) for t in (math.tau * i / 48 for i in range(48))], [(i, (i + 1) % 48, 48 + (i + 1) % 48, 48 + i) for i in range(48)], white)
    xkit.letters(B, 'ALTERATIONS', 'inter_700', 0.072, 0, -0.003, 2.215, 0.004, white, space=1.08); xkit.letters(B, 'and repairs', 'inter_700', 0.046, 0, -0.003, 2.145, 0.004, white); K.mark('order', 0.55, y0 - 0.62, 0.995, 0, at=[0.4, y0 + 0.12]); K.mark('stand', 0.45, y0 + 0.92, 0, 180, role='clerk')
    for x in (-0.7, 0.2, 0.9): K.lamp('spot', x, y0 + 0.3, 2.70, lm=520, k=3300, deg=70, soft=0.7, r=0.03, aim=(x * 0.9, y0 + 0.35, 0.95)); T.turn('can', [[0.0, -0.002], [0.030, -0.002], [0.032, 0.0], [0.032, 0.09], [0.0, 0.092]], x, y0 + 0.3, 2.66, black, 14); T.turn('lens', [[0.0, -0.0035], [0.026, -0.0035]], x, y0 + 0.3, 2.66, lens, 12)


def stool(K, x, y, steel, oak):
    K.turn('seat', [[0.0, 0.700], [0.150, 0.700], [0.162, 0.706], [0.166, 0.722], [0.160, 0.738], [0.146, 0.742], [0.0, 0.738]], x, y, 0, oak, 28)
    for a in (45, 135, 225, 315): t = math.radians(a); K.pipe('leg', [(x + 0.110 * math.cos(t), y + 0.110 * math.sin(t), 0.700), (x + 0.185 * math.cos(t), y + 0.185 * math.sin(t), 0.0)], 0.0095, steel, 8, res=1)
    K.pipe('ring', [(x + 0.158 * math.cos(t), y + 0.158 * math.sin(t), 0.26) for t in (math.tau * i / 20 for i in range(21))], 0.0065, steel, 6, res=1); K.block(x - 0.17, y - 0.17, x + 0.17, y + 0.17, 0.74)


def machine(K, T, x, y, z, black, steel, oak):      # an old sewing machine on its foot of wood
    gold = K.paint('#b98d3c', 0.35, 1.0); K.box('base', x - 0.21, y - 0.095, z, x + 0.21, y + 0.095, z + 0.035, K.mat('wood_walnut', tint='#8a5a38'), 0.004); K.box('bed', x - 0.195, y - 0.080, z + 0.035, x + 0.195, y + 0.080, z + 0.055, black, 0.006)
    K.box('pillar', x + 0.085, y - 0.040, z + 0.055, x + 0.165, y + 0.040, z + 0.235, black, 0.020); K.box('arm', x - 0.165, y - 0.032, z + 0.190, x + 0.150, y + 0.032, z + 0.262, black, 0.022); K.box('head', x - 0.180, y - 0.036, z + 0.120, x - 0.110, y + 0.036, z + 0.268, black, 0.014); K.pipe('needle', [(x - 0.145, y, z + 0.125), (x - 0.145, y, z + 0.060)], 0.0035, steel, 6, res=1); K.box('foot', x - 0.156, y - 0.012, z + 0.058, x - 0.134, y + 0.012, z + 0.063, steel, 0.001)
    A = At(K, x + 0.168, y, 270); K.pipe('wheel', [(x + 0.182, y + 0.062 * math.cos(t), z + 0.205 + 0.062 * math.sin(t)) for t in (math.tau * i / 20 for i in range(21))], 0.0085, steel, 8, res=1); [K.pipe('spoke', [(x + 0.182, y, z + 0.205), (x + 0.182, y + 0.060 * math.cos(t), z + 0.205 + 0.060 * math.sin(t))], 0.0045, steel, 5, res=1) for t in (0.4, 2.5, 4.6)]; K.box('line', x - 0.10, y - 0.0335, z + 0.220, x + 0.07, y - 0.0318, z + 0.226, gold, 0); K.turn('spool', [[0.0, 0.0], [0.014, 0.0], [0.014, 0.004], [0.011, 0.006], [0.011, 0.034], [0.014, 0.036], [0.014, 0.040], [0.0, 0.040]], x + 0.03, y, z + 0.262, K.paint('#c98a45', 0.6), 12)


def rear_wall(K, T, w, h, rear, oak, black, steel, light, r, f, **_):      # a warm gray wall with a wide frame of oak in it, lit pictures and a rail on either side
    y = 11.72; a, b, z = -1.75, 1.75, 2.62; A = At(K, 0, y); L = [(-w, a), (b, w)]
    for u, v in L: A.face('wall', u, 0, v, h, 0, rear); T.box('back', u, y + 0.10, 0, v, y + 0.101, h, rear, 0); T.box('skirt', u, y - 0.012, 0, v, y, 0.10, black, 0.002); K.wall([(u, y + 0.05), (v, y + 0.05)])
    A.face('over', a, z, b, h, 0, rear); T.box('back', a, y + 0.10, z, b, y + 0.101, h, rear, 0)
    for u, v, p, q in ((a, a + 0.13, 0, z), (b - 0.13, b, 0, z), (a + 0.13, b - 0.13, z - 0.13, z)): T.box('frame', u, y - 0.05, p, v, y + 0.15, q, oak, 0.004, 2 if v - u < 0.2 else 0)
    for s in (-1, 1):
        x = s * 3.05; A.box('case', x - 0.52, -0.07, 1.42, x + 0.52, 0, 2.92, black, 0.003, 0); A.face('cloth', x - 0.505, 1.435, x + 0.505, 2.905, -0.071, K.mat('denim' if s < 0 else 'denim_raw', tint='#a9bdd2' if s < 0 else '#2b4468', size=0.8)); thread = K.paint('#c98a45', 0.7)
        P0 = [(x - 0.26, 2.52), (x - 0.26, 1.98), (x, 1.78), (x + 0.26, 1.98), (x + 0.26, 2.52), (x - 0.26, 2.52)]
        for o in (0.0, 0.022): [A.pipe('stitch', [(p[0] * (1 - o * 3) + x * o * 3, -0.073, p[1] * (1 - o * 3) + 2.2 * o * 3), (q[0] * (1 - o * 3) + x * o * 3, -0.073, q[1] * (1 - o * 3) + 2.2 * o * 3)], 0.0022, thread, 4, 1) for p, q in zip(P0, P0[1:])]      # (a pocket, ten times as large)
        K.lamp('panel', x, y - 0.35, 3.40, lm=700, k=4200, w=1.0, d=0.04, aim=(x, y, 2.0)); zr = 1.24; x0, x1 = x - 0.85, x + 0.85
        for px in (x0, x1): T.box('post', px - 0.013, y - 0.34, 0, px + 0.013, y - 0.314, zr, steel, 0.002, 0); T.box('foot', px - 0.013, y - 0.50, 0, px + 0.013, y - 0.10, 0.018, steel, 0.002, 0)
        K.pipe('rail', [(x0, y - 0.327, zr), (x1, y - 0.327, zr)], 0.013, steel, 10, res=1); K.block(x0, y - 0.55, x1, y, 1.3); hold = []; q = x0 + 0.06; id = 'E%d' % (s > 0)
        for g, (kind, c) in enumerate((('jeans', BLUE[1]), ('jeans', BLUE[4]), ('jeans', BLACK[1]), ('jeans', WARM[2]))):
            xs = []
            for k in range(4): q += r.uniform(0.070, 0.115); xs.append(q); K.put(many(K, 'hung_jeans'), q, y - 0.327, zr, 90 + r.gauss(0, 4), s=r.uniform(0.97, 1.02), solid=False, tint=shade(c, r.uniform(0.94, 1.06)), id=f'{id}_{g}_{k}')
            hold.append([kind, round(sum(xs) / 4, 3), round(y - 0.327, 3), zr, c])
        K.mark('rack', x, y - 0.55, zr, 0, id=id, sort='rail', w=1.7, holds=hold)


def cabins(K, T, w, d, h, r, wall, white, black, steel, oak, denim, mirror, lens, f, **_):      # behind the frame: three fitting rooms with curtains of denim
    y0, z1 = 12.95, 2.55; xs = [-2.90, -0.02, 2.86]; a = 0.86; P.sheet(K, 'lid', -w, 11.82, w, d, 2.85, white, False); front = At(K, 0, y0)
    edges = [-w] + [q for x in xs for q in (x - 0.62, x + 0.62)] + [w]
    for u, v in zip(edges[::2], edges[1::2]): front.face('front', u, 0, v, 2.85, 0, K.mat('wood_oak', tint='#d9ae78')); T.box('skirt', u, y0 - 0.012, 0, v, y0, 0.10, black, 0.002); K.wall([(u, y0 + 0.05), (v, y0 + 0.05)]); T.box('in', u, y0 + 0.10, 0, v, y0 + 0.101, 2.85, wall, 0)
    for x in xs: front.face('over', x - 0.62, z1, x + 0.62, 2.85, 0, K.mat('wood_oak', tint='#d9ae78')); [T.box('jamb', x + s * 0.62 - 0.01, y0 - 0.004, 0, x + s * 0.62 + 0.01, y0 + 0.10, z1, black, 0.001) for s in (-1, 1)]; T.box('jamb', x - 0.62, y0 - 0.004, z1 - 0.01, x + 0.62, y0 + 0.10, z1 + 0.01, black, 0.001)
    for x in ((xs[0] + xs[1]) / 2, (xs[1] + xs[2]) / 2): T.box('between', x - 0.05, y0 + 0.10, 0, x + 0.05, d, 2.85, wall, 0); K.wall([(x, y0 + 0.1), (x, d)])
    for x in (-2.2, 0, 2.2): K.lamp('spot', x, 12.4, 2.82, lm=800, k=3500, deg=90, soft=0.8, r=0.045); T.turn('lens', [[0.0, -0.001], [0.040, -0.001]], x, 12.4, 2.85, lens, 14)
    for i, x in enumerate(xs):
        A = At(K, x, d); A.face('mirror', -0.45, 0.08, 0.45, 2.20, -0.010, mirror); A.mold('frame', [(0.45, 0, 0.08), (0.45, 0, 2.20), (-0.45, 0, 2.20), (-0.45, 0, 0.08)], (0, -1, 0), [[0, 0], [0, 0.024], [0.014, 0.024], [0.016, 0.010]], oak, closed=True); K.mark('mirror', x, d - 0.010, 1.14, 180, w=0.9, hh=2.12)
        for s in (-1, 1): A.box('tube', s * 0.58 - 0.012, -0.045, 0.40, s * 0.58 + 0.012, -0.020, 2.10, lens, 0.010); K.lamp('panel', x + s * 0.58, d - 0.07, 1.25, lm=640, k=3700, w=0.04, d=1.6, aim=(x + s * 0.2, d - 1.0, 1.2))
        K.lamp('spot', x, y0 + 0.9, 2.82, lm=700, k=3600, deg=85, soft=0.8, r=0.045); T.turn('lens', [[0.0, -0.001], [0.040, -0.001]], x, y0 + 0.9, 2.85, lens, 14); side = At(K, (-w if i == 0 else (xs[i - 1] + xs[i]) / 2 + 0.05), 0, 90); [P.hook(side, f, y0 + 0.50 + j * 0.18, 1.70, 'dark') for j in range(3)]; K.put('stool_low', x + (0.60 if i < 2 else -0.60), d - 0.30, h=190)
        c0 = x - 0.70; g = At(K, c0, y0 + 0.17); K.pipe('rod', [(x - 0.74, y0 + 0.17, 2.50), (x + 0.74, y0 + 0.17, 2.50)], 0.012, steel, 10, res=1); n, fold = 64, 8; V = []; rr = random.Random(21 + i); ph = [rr.uniform(0.75, 1.25) for _ in range(fold + 1)]
        for q in (1.0, 0.98, 0.9, 0.62, 0.32, 0.03, 0.0):
            for k in range(n + 1): u = k / n * fold; b = int(min(u, fold - 1e-6)); t = u * math.tau; V.append((0.44 * k / n + math.cos(t) * 0.006 * (1 - q), -math.sin(t) * (0.034 + 0.016 * (1 - q)) * ph[b] + 0.012 * math.sin(u * 0.7 + q * 2) * (1 - q), 0.02 + 2.47 * q))
        o = g.mesh('curtain', V, [(j * (n + 1) + k + 1, j * (n + 1) + k, (j + 1) * (n + 1) + k, (j + 1) * (n + 1) + k + 1) for j in range(6) for k in range(n)], two(K.mat('denim', tint='#33496b')), smooth=True, sharp=80); o['part'] = 'curtain%d' % (i + 1); o.data.transform(Matrix.Translation((-c0, -(y0 + 0.17), 0))); o.location = (c0, y0 + 0.17, 0)
        K.mark('fit', x, y0 + 0.90, 0, 0, id='F%d' % (i + 1), w=1.72, d=d - y0, curtain='curtain%d' % (i + 1), shut=3.2)
    K.put('extinguisher', w - 0.10, 12.4, 0.35, h=270, solid=False); P.switch(At(K, -w, 0, 90), f, 12.3, 1.12, 2)


def ways(K):
    W = lambda *p: K.mark('way', 0, 0, pts=[list(q) for q in p]); a, b, c = (0.0, 1.55), (0.0, 5.6), (0.0, 7.25)
    W((0.0, 0.0), a, (0.0, 3.8), b, c); W(a, (-3.62, 1.75), (-3.66, 3.8), (-3.62, 5.6), (-3.55, 8.4), (-3.45, 10.4), (-1.95, 10.75)); W(a, (3.62, 1.75), (3.66, 3.8), (3.62, 5.6), (3.55, 8.4), (3.45, 10.4), (1.95, 10.75)); W((-3.62, 5.6), b, (3.62, 5.6)); W((-1.95, 10.75), (0.0, 11.05), (1.95, 10.75)); W((0.0, 11.05), (-0.02, 12.45)); W((-2.9, 12.45), (-0.02, 12.45), (2.86, 12.45)); [W((x, 12.45), (x, 13.85)) for x in (-2.9, -0.02, 2.86)]; W((1.95, 10.75), (1.72, 9.6), (1.72, 8.96), (0.45, 8.96)); W((-1.7, 7.3), c, (1.7, 7.3))
    for x, y, h in ((-3.6, 2.4, 270), (-3.6, 6.8, 270), (3.6, 3.0, 90), (3.6, 7.6, 90), (-2.4, 5.35, 180), (2.4, 2.25, 0), (3.0, 10.75, 0)): K.mark('idle', x, y, 0, h, role='browse')
    K.mark('idle', 0.55, 7.35, 0, 0, role='queue', n=1); K.mark('idle', 0.9, 6.5, 0, 0, role='queue', n=2); K.mark('stand', 0.6, 6.0, 0, 190, role='clerk'); K.mark('seat', -1.02, 8.03, 0.742, 0, sort='stool', at=[-1.02, 7.5]); K.mark('seat', -0.52, 8.03, 0.742, 0, sort='stool', at=[-0.52, 7.5])
