# A store for sneakers, sport and the outdoors. Bare concrete, black steel, birch plywood, and lines of light that run across an open ceiling full of ducts. On the left a wall of shoes, one of each, every shelf lit from
# within; in the middle a block of steps like those beside a playing field, to sit on and try them; on the right rails of hoodies and jackets between two posts; the lines of a court are painted on the floor.
import math, random, sys, json
from pathlib import Path
from mathutils import Vector, Matrix
sys.path.insert(0, str(Path(__file__).resolve().parent.parent)); import parts as P
from parts import At
from garments.racks import shade, rail, pile, doll
ROOM = dict(w=9.0, d=12.5, h=3.6, front=dict(glass=[-2.9, 2.9], sill=0.15, head=2.85, door=[1.45, 2.45], hinge='r'), seed=11)

LOOKS = [
    dict(id='court', suits=['sneakers', 'sport'], wall='#c9c6c0', wall2='#3a3d40', wood='#d8b98e', panel='#d9622b', cloth='#5d6063', metal='#1d1e20', seat='#d8b98e', tile='#d9622b', lamp='#f4f6ff', swap={'in other stores': 'hung_shirt_side', ' ': 'hung_knit_side', '  ': 'hung_coat_side', '   ': 'hung_trousers_side', '    ': 'hung_jeans_side', '     ': 'hung_joggers_side', '      ': 'hung_flannel_side', '       ': 'hung_blazer_side', '        ': 'hung_dress_side'}),      # (what hangs in the place of the rest goes by what the store sells: STOCK in 87_wares.js. It has to be at hand)
    dict(id='trail', suits=['outdoor'], wall='#d6d2c6', ceiling='#3b3f36', wall2='#33443a', wood='#c39a6c', panel='#2f4a3c', cloth='#6b5a45', metal='#23241f', seat='#c39a6c', tile='#c9a64a', lamp='#fff1df'),
    dict(id='mono', suits=['sneakers', 'modern'], wall='#e6e5e2', ceiling='#2a2b2d', wall2='#1f2022', wood='#e2d3ba', panel='#1f2022', cloth='#2c2d30', metal='#1a1b1c', seat='#e2d3ba', tile='#1f2022', lamp='#ffffff'),
    dict(id='volt', suits=['sport'], wall='#5b5e62', ceiling='#2b2d30', wall2='#232528', wood='#b9b3a8', panel='#b7cc3a', cloth='#34373b', metal='#151617', seat='#b9b3a8', tile='#b7cc3a', lamp='#eef4ff'),
]
SIZES = dict(stool_try=(0.45, 0.45, 0.44), stool_low=(0.36, 0.36, 0.46), plant_snake=(0.4, 0.4, 0.9), till_shop=(0.32, 0.28, 0.32), card_reader=(0.08, 0.16, 0.06), bag_paper=(0.32, 0.12, 0.36), extinguisher=(0.17, 0.2, 0.52), boxes=(0.6, 0.45, 0.5), steamer=(0.35, 0.35, 1.5), candle_jar=(0.09, 0.09, 0.1), magazine=(0.3, 0.26, 0.02))
GRAY, DARK, WARM, COOL, LOUD = ['#d9d7d2', '#a3a5a7', '#6c6f73'], ['#3a3c40', '#232427', '#17181b'], ['#c9b28c', '#9a6a3a', '#7a3f28'], ['#6f8fb3', '#3d5f8f', '#1f2a40'], ['#d0632a', '#e58fb0', '#b7cc3a', '#1f5a5c', '#a32a2c']


def two(m): q = json.loads(m['room']); q['two'] = 1; m['room'] = json.dumps(q); return m      # (a curtain is seen from both sides)


def build(K):
    w, d, h = K.w / 2, K.d, K.h; f = P.fixtures(K); P.ghosts(K, SIZES); T = At(K)
    m = dict(K=K, T=T, f=f, w=w, d=d, h=h, r=K.rnd, conc=K.mat('concrete_wall', tint='#c9c6c0', slot='wall'), floor=K.mat('concrete_floor', tint='#b3b1ac', slot='floor', rough=0.9), dark=K.paint('#3a3d40', 0.62, slot='wall2'), ceil=K.paint('#54575a', 0.9, slot='ceiling'), ply=K.mat('wood_ply', tint='#d8b98e', slot='wood'), hue=K.paint('#d9622b', 0.5, slot='panel'), line=K.paint('#d9622b', 0.55, slot='tile'), steel=K.paint('#1d1e20', 0.42, 0.7, slot='metal'), zinc=K.paint('#a9adb0', 0.42, 1.0), white=K.paint('#eceae6', 0.7), light=K.glow('#f4f6ff', 9.0, slot='lamp'), soft=K.glow('#f4f6ff', 5.0, slot='lamp'), curtain=two(K.mat('canvas', tint='#5d6063', slot='cloth')), mirror=K.paint('#eef0f0', 0.02, 1.0), lens=K.glow('#ffffff', 9.0), black=K.paint('#17181a', 0.6))
    for part in (shell, court, shoes, rails, steps, tables, back, window, overhead): part(**m)
    ways(K)
    K.cam('a', (1.95, 0.30, 1.62), (-1.1, 7.6, 1.15), 19); K.cam('b', (0.9, 9.6, 1.62), (-0.9, 0.8, 1.05), 19); K.cam('c', (0.3, 3.3, 1.6), (-4.3, 5.4, 1.25), 22); K.cam('d', (-1.9, 3.9, 1.6), (4.3, 5.0, 1.15), 22); K.cam('e', (-0.6, 8.3, 1.6), (1.4, 12.5, 1.2), 21); K.cam('t', (0.1, 1.35, 1.45), (-0.6, 3.2, 0.8), 30); K.cam('r', (2.35, 1.35, 1.55), (4.1, 3.3, 1.25), 28)


def shell(K, T, w, d, h, conc, floor, ceil, dark, steel, f, black, **_):
    P.sheet(K, 'floor', -w, 0, w, d, 0, floor); P.sheet(K, 'ceil', -w, 0, w, d, h, ceil, False); P.front_wall(K, conc); At(K, -w, 0, 90).face('left', 0, 0, d, h, 0, conc); At(K, w, 0, 270).face('right', -d, 0, 0, h, 0, conc); At(K, 0, d).face('rear', -w, 0, w, h, 0, dark)
    K.wall([(2.45, 0), (w, 0), (w, d), (-w, d), (-w, 0), (1.45, 0)]); T.box('mat', 1.30, 0.10, 0, 2.60, 1.05, 0.010, K.paint('#262728', 0.95), 0.004)
    for x0, y0, x1, y1 in ((-w, 0, -w + 0.012, d), (w - 0.012, 0, w, d)): T.box('skirt', x0, y0, 0, x1, y1, 0.10, black, 0.002)


def court(K, T, w, d, line, white, **_):      # the lines of a playing field, painted and a little worn: a circle, the lane, the edge
    z, b = 0.0022, 0.05
    def bar(x0, y0, x1, y1, m=line): T.box('line', x0, y0, 0, x1, y1, z, m, 0)
    def ring(cx, cy, r, a0, a1, m=line, n=48): V = [(cx + q * math.cos(a), cy + q * math.sin(a), z) for a in (math.radians(a0 + (a1 - a0) * i / n) for i in range(n + 1)) for q in (r - b / 2, r + b / 2)]; T.mesh('line', V, [(2 * i + 1, 2 * i + 3, 2 * i + 2, 2 * i) for i in range(n)], m)
    ring(0.35, 4.3, 1.8, 0, 360); bar(-2.55, 4.3 - b / 2, 3.25, 4.3 + b / 2); bar(-2.55, 1.2, -2.55 + b, 9.0); bar(3.25 - b, 1.2, 3.25, 9.0); bar(-2.55, 9.0 - b, 3.25, 9.0); bar(-1.45, 9.0 - 2.6, -1.45 + b, 9.0, white); bar(2.15 - b, 9.0 - 2.6, 2.15, 9.0, white); ring(0.35, 6.4, 1.8, 180, 360, white)


COLS, ROWS = 9, 5; WALL = (1.35, 8.55)      # the wall of shoes: from where to where, how many across and up


def shoes(K, T, w, r, steel, ply, soft, dark, hue, zinc, black, **_):
    y0, y1 = WALL; A = At(K, -w, 0, 90); A.box('back', y0, -0.045, 0.10, y1, 0, 2.92, dark, 0.004, 0); A.box('foot', y0, -0.34, 0, y1, 0, 0.10, black, 0.003); cw = (y1 - y0) / COLS; zs = [0.42 + i * 0.47 for i in range(ROWS)]; K.block(-w, y0, -w + 0.36, y1, 2.4)
    for i in range(COLS + 1): A.box('post', y0 + i * cw - 0.011, -0.075, 0.10, y0 + i * cw + 0.011, -0.045, 2.92, steel, 0.002)
    kinds = ['sneakers', 'runners', 'hightops', 'skate', 'platform', 'hikers', 'boots', 'chunky']; plan = [[('sneakers', '#f4f2ec'), ('sneakers', '#17181b'), ('sneakers', '#e58fb0'), ('platform', '#f4f2ec'), ('platform', '#e9dfc9'), ('runners', '#5d6672'), ('runners', '#f4f2ec'), ('runners', '#1f2a40'), ('hikers', '#6b5640')], [('hightops', '#f4f2ec'), ('hightops', '#17181b'), ('hightops', '#1f2a40'), ('sneakers', '#f4f2ec'), ('platform', '#17181b'), ('runners', '#f4f2ec'), ('runners', '#5d6672'), ('hikers', '#5d6b4a'), ('hikers', '#6a6d70')], [('skate', '#1f2a40'), ('skate', '#9a4a2c'), ('skate', '#17181b'), ('hightops', '#f4f2ec'), ('sneakers', '#17181b'), ('platform', '#e9dfc9'), ('chunky', '#17181b'), ('chunky', '#4a2e1f'), ('boots', '#9a6a3a')], [('sneakers', '#e58fb0'), ('runners', '#1f2a40'), ('skate', '#17181b'), ('hightops', '#1f2a40'), ('platform', '#f4f2ec'), ('chunky', '#e0d6c0'), ('boots', '#17181b'), ('hikers', '#6b5640'), ('boots', '#9a6a3a')], [('sneakers', '#f4f2ec'), ('hightops', '#17181b'), ('runners', '#f4f2ec'), ('skate', '#9a4a2c'), ('sneakers', '#f4f2ec'), ('runners', '#5d6672'), ('hikers', '#6a6d70'), ('chunky', '#17181b'), ('boots', '#9a6a3a')]]
    racks = {i: [] for i in range(3)}
    for j, z in enumerate(zs):
        A.box('shelf', y0 + 0.004, -0.33, z - 0.012, y1 - 0.004, -0.045, z, steel, 0.002, 0); A.box('lip', y0 + 0.004, -0.334, z - 0.030, y1 - 0.004, -0.328, z, steel, 0.001, 0); A.box('strip', y0 + 0.03, -0.060, z - 0.026, y1 - 0.03, -0.046, z - 0.014, soft, 0.001); K.lamp('panel', -w + 0.075, (y0 + y1) / 2, z - 0.03, lm=2100, k=4000, w=0.03, d=y1 - y0 - 0.1, aim=(-w + 0.30, (y0 + y1) / 2, z - 0.42))
        for i in range(COLS):
            n, c = plan[j][i]; y = y0 + (i + 0.5) * cw; q = i // 3; k = len(racks[q]); a = 90 + (62 if (i + j) % 2 else -62) * (0.72 if r.random() < 0.3 else 1) + r.uniform(-7, 7); K.put('ware_' + n, -w + 0.205, y + r.uniform(-0.02, 0.02), z + 0.001, a, solid=False, tint=shade(c, r.uniform(0.97, 1.03)), id=f'W{q}_{k}_0')
            racks[q].append([n, round(-w + 0.36, 3), round(y, 3), round(z, 3), c]); A.box('tag', y + cw * 0.5 - 0.115, -0.3365, z - 0.028, y + cw * 0.5 - 0.060, -0.334, z - 0.004, K.paint('#efeee9', 0.6), 0)
    for q in range(3): K.mark('rack', -w + 0.34, y0 + (q * 3 + 1.5) * cw, 1.36, 270, id='W%d' % q, sort='shoes', w=3 * cw, holds=racks[q])
    A.pic('name', (y0 + y1) / 2, 3.20, 3.0, 0.40, -0.02, glow=2)


def rails(K, T, w, r, steel, ply, mirror, hue, zinc, black, **_):      # two frames of black steel along the right wall, a mirror between them, caps on a board above
    x = w - 0.34; A = At(K, w, 0, 270); goods = [[('tee', 4, GRAY[0]), ('hoodie', 4, GRAY[1]), ('flannel', 3, LOUD[4]), ('hoodie', 3, LOUD[1]), ('tee', 4, DARK[2]), ('hoodie', 4, DARK[0])], [('jacket', 4, COOL[0]), ('puffer', 3, LOUD[0]), ('jacket', 4, DARK[1]), ('puffer', 3, DARK[2]), ('jacket', 3, LOUD[3]), ('puffer', 2, WARM[0])]]
    for i, (y0, y1) in enumerate(((1.45, 4.15), (5.35, 8.05))):
        z = 1.72
        for y in (y0, y1): T.box('post', x - 0.018, y - 0.018, 0, x + 0.018, y + 0.018, 2.30, steel, 0.003); T.box('arm', x, y - 0.012, 2.262, w, y + 0.012, 2.286, steel, 0.002); T.box('plate', x - 0.05, y - 0.05, 0, x + 0.05, y + 0.05, 0.008, steel, 0.002)
        K.pipe('rail', [(x, y0, z), (x, y1, z)], 0.0145, zinc, 12, res=1); T.box('board', x - 0.16, y0 - 0.02, 2.30, w, y1 + 0.02, 2.330, ply, 0.002, 1); K.mark('rack', x - 0.28, (y0 + y1) / 2, z, 90, id='R%d' % (i + 1), sort='rail', w=y1 - y0, holds=rail(K, 'R%d' % (i + 1), x, y0 + 0.03, y1 - 0.03, z, goods[i], 0.046 if i == 0 else 0.060, out=((3, 270), (2, 270))[i])); K.block(x - 0.27, y0 - 0.03, w, y1 + 0.03, 1.8)
        for k, (n, c) in enumerate((('hat_cap', COOL[2]), ('hat_cap', DARK[2]), ('hat_beanie', LOUD[0]), ('hat_bucket', WARM[0]), ('backpack', DARK[1])) if i == 0 else (('backpack', COOL[2]), ('hat_beanie', GRAY[1]), ('hat_cap', LOUD[3]), ('sling', DARK[2]))): K.put('ware_' + n, w - 0.24, y0 + 0.35 + k * 0.50, 2.332, 270 + r.uniform(-24, 24), solid=False, tint=c, id=f'C{i}_{k}_0')
    y, a, hh = 4.75, 0.46, 2.15; A.mold('frame', [(-y + a, 0, 0.06), (-y + a, 0, 0.06 + hh), (-y - a, 0, 0.06 + hh), (-y - a, 0, 0.06)], (0, -1, 0), [[0, 0], [0, 0.028], [0.003, 0.031], [0.016, 0.031], [0.018, 0.012]], steel, closed=True); A.face('mirror', -y - a, 0.06, -y + a, 0.06 + hh, -0.012, mirror); K.mark('mirror', w - 0.012, y, 0.06 + hh / 2, 270, w=2 * a, hh=hh)
    A.box('panel', -9.02, -0.03, 0.10, -8.30, 0, 2.60, hue, 0.003); A.pic('art1', -8.66, 1.55, 0.60, 0.90, -0.032)


def steps(K, T, r, ply, soft, steel, white, **_):      # three steps of plywood; one sits on them to try shoes on
    x0, x1, y0 = -0.75, 1.45, 5.35; dy, dz = 0.62, 0.36
    for i in range(3):
        a, z = y0 + i * dy, (i + 1) * dz; T.box('tread', x0, a - 0.012, z - 0.036, x1, y0 + 3 * dy, z, ply, 0.002, 0); T.box('riser', x0 + 0.012, a, 0 if i == 0 else i * dz, x1 - 0.012, a + 0.018, z - 0.036, ply, 0.001, 0); T.box('line', x0 + 0.05, a - 0.010, z - 0.044, x1 - 0.05, a - 0.002, z - 0.036, soft, 0.0005); K.lamp('panel', (x0 + x1) / 2, a - 0.02, z - 0.05, lm=260, k=4000, w=x1 - x0 - 0.1, d=0.02, aim=((x0 + x1) / 2, a - 0.25, z - 0.36)); K.block(x0, a, x1, y0 + 3 * dy, z)
    for s in (0, 1): x = x0 if s == 0 else x1; T.prism('cheek', 0, [(y0 + 0.004, 0), (y0 + 3 * dy, 0), (y0 + 3 * dy, 3 * dz - 0.036), (y0 + 2 * dy, 3 * dz - 0.036), (y0 + 2 * dy, 2 * dz - 0.036), (y0 + dy, 2 * dz - 0.036), (y0 + dy, dz - 0.036), (y0 + 0.004, dz - 0.036)], x if s == 0 else x - 0.018, x + 0.018 if s == 0 else x, ply, 0.001)
    B = At(K, 0, y0 + 3 * dy, 0); B.box('back', -x1, -0.02, 0, -x0, 0, 3 * dz - 0.036, ply, 0.002, 0)
    for x in (-0.35, 0.35, 1.05): K.mark('seat', x, y0 + 0.24, dz, 180, sort='bench', at=[x, y0 - 0.42])
    hold = []
    for k, (n, x, y, z, a, c) in enumerate((('runners', 1.12, y0 + 1.5 * dy, 2 * dz, 200, '#5d6672'), ('hightops', -0.40, y0 + 2.45 * dy, 3 * dz, 150, '#1f2a40'), ('backpack', 0.30, y0 + 2.5 * dy, 3 * dz, 172, '#5d6b4a'), ('platform', 0.95, y0 + 2.45 * dy, 3 * dz, 215, '#f4f2ec'))): K.put('ware_' + n, x, y, z, a, solid=False, tint=c, id=f'S_{k}_0'); hold.append([n, round(x, 3), round(y - 0.2, 3), round(z + 0.05, 3), c])
    K.put('magazine', -0.45, y0 + 0.35, dz, h=20, solid=False); K.mark('rack', 0.35, y0 + 3 * dy + 0.10, 1.1, 180, id='S', sort='table', w=2.0, mid=[0.35, y0 + 3 * dy], holds=hold)


def tables(K, T, r, ply, steel, **_):      # a long table of folded jeans and T-shirts
    x0, x1, y0, y1, z = -1.75, 0.35, 2.35, 3.25, 0.78; T.box('top', x0, y0, z - 0.04, x1, y1, z, ply, 0.003, 0)
    for x in (x0 + 0.10, x1 - 0.10): [T.box('leg', x - 0.015, y - 0.015, 0, x + 0.015, y + 0.015, z - 0.04, steel, 0.002) for y in (y0 + 0.10, y1 - 0.10)]; T.box('bar', x - 0.012, y0 + 0.10, 0.10, x + 0.012, y1 - 0.10, 0.125, steel, 0.002)
    T.box('low', x0 + 0.09, y0 + 0.09, 0.125, x1 - 0.09, y1 - 0.09, 0.15, ply, 0.002, 0); K.block(x0, y0, x1, y1, z); hold = []
    for k, (n, i, j, m, c) in enumerate((('fold_jeans', 0, 0, 5, COOL[1]), ('fold_jeans', 1, 0, 4, COOL[0]), ('fold_jeans', 2, 0, 6, DARK[1]), ('fold_tee', 3, 0, 5, GRAY[0]), ('fold_tee', 4, 0, 4, WARM[2]), ('fold_tee', 0, 1, 6, DARK[2]), ('fold_tee', 1, 1, 4, LOUD[3]), ('fold_tee', 2, 1, 5, GRAY[1]), ('fold_jeans', 3, 1, 5, COOL[2]), ('fold_jeans', 4, 1, 3, COOL[0]))): x, y = x0 + 0.24 + i * 0.405, y0 + (0.24 if j == 0 else 0.66); pile(K, 'T1', k, x, y, z + 0.001, 180, m, c, n, 0.040 if n == 'fold_jeans' else 0.030); hold.append(['jeans' if n == 'fold_jeans' else 'tee', round(x, 3), round(y, 3), z + 0.2, c])
    for k in range(4): pile(K, 'X', k, x0 + 0.36 + k * 0.46, (y0 + y1) / 2, 0.151, 180, (5, 3, 6, 4)[k], (DARK[1], COOL[1], GRAY[1], COOL[2])[k], 'fold_jeans', 0.040, fine=False)
    K.mark('rack', (x0 + x1) / 2, (y0 + y1) / 2, z, 0, id='T1', sort='table', w=2.1, holds=hold)


def back(K, T, w, d, h, r, dark, conc, ply, steel, zinc, curtain, mirror, light, lens, hue, white, black, f, **_):
    # two fitting rooms on the right, between sheets of plywood
    y0, x0, x1, z1 = 10.55, 0.75, w, 2.55; xs = [(x0 + (x1 - x0) * 0.25, 'curtain1'), (x0 + (x1 - x0) * 0.75, 'curtain2')]; mid = (x0 + x1) / 2
    for x in (x0, mid): T.box('side', x - 0.018, y0, 0.0, x + 0.018, d, z1, ply, 0.002, 2); K.wall([(x, y0), (x, d)])
    T.box('head', x0 - 0.018, y0, z1 - 0.10, x1, y0 + 0.036, z1 + 0.02, ply, 0.002, 0); T.box('tube', x0 + 0.05, y0 + 0.010, z1 + 0.02, x1 - 0.05, y0 + 0.030, z1 + 0.040, light, 0.004); K.lamp('panel', mid, y0 + 0.02, z1 + 0.06, lm=900, k=3900, w=x1 - x0 - 0.1, d=0.03, aim=(mid, y0 - 0.3, h))
    for i, (x, part) in enumerate(xs):
        a = (x1 - x0) / 4 - 0.02; A = At(K, x, d); A.face('mirror', -0.45, 0.08, 0.45, 2.20, -0.010, mirror); A.mold('frame', [(0.45, 0, 0.08), (0.45, 0, 2.20), (-0.45, 0, 2.20), (-0.45, 0, 0.08)], (0, -1, 0), [[0, 0], [0, 0.024], [0.012, 0.024], [0.014, 0.010]], steel, closed=True); K.mark('mirror', x, d - 0.010, 1.14, 180, w=0.9, hh=2.12)
        for s in (-1, 1): A.box('tube', s * 0.60 - 0.012, -0.045, 0.30, s * 0.60 + 0.012, -0.020, 2.15, lens, 0.010); K.lamp('panel', x + s * 0.60, d - 0.07, 1.22, lm=700, k=3800, w=0.04, d=1.7, aim=(x + s * 0.2, d - 1.0, 1.2))
        K.lamp('spot', x, y0 + 0.95, h - 0.35, lm=900, k=3700, deg=80, soft=0.8, r=0.05); [P.hook(At(K, x - a, 0, 90), f, y0 + 0.45 + j * 0.18, 1.70, 'dark') for j in range(3)]; K.put('stool_low', x + 0.62, d - 0.32, h=190)
        c0 = x - a + 0.03; g = At(K, c0, y0 + 0.075); K.pipe('rod', [(x - a, y0 + 0.075, 2.40), (x + a, y0 + 0.075, 2.40)], 0.012, steel, 10, res=1); n, fold = 64, 8; V = []; rr = random.Random(9 + i); ph = [rr.uniform(0.75, 1.25) for _ in range(fold + 1)]
        for q in (1.0, 0.98, 0.9, 0.62, 0.32, 0.03, 0.0):
            for k in range(n + 1): u = k / n * fold; b = int(min(u, fold - 1e-6)); t = u * math.tau; V.append((0.50 * k / n + math.cos(t) * 0.006 * (1 - q), -math.sin(t) * (0.032 + 0.018 * (1 - q)) * ph[b] + 0.012 * math.sin(u * 0.7 + q * 2) * (1 - q), 0.02 + 2.37 * q))
        o = g.mesh('curtain', V, [(j * (n + 1) + k + 1, j * (n + 1) + k, (j + 1) * (n + 1) + k, (j + 1) * (n + 1) + k + 1) for j in range(6) for k in range(n)], curtain, smooth=True, sharp=80); o['part'] = part; o.data.transform(Matrix.Translation((-c0, -(y0 + 0.075), 0))); o.location = (c0, y0 + 0.075, 0); K.mark('fit', x, y0 + 1.0, 0, 0, id='F%d' % (i + 1), w=2 * a, d=d - y0, curtain=part, shut=3.5)
    # the till: a block of concrete with a plywood top, boxes of shoes stacked behind it up to the ceiling
    a, b, c, e = -3.35, -0.75, 9.75, 10.40; T.box('counter', a, c, 0, b, e, 0.90, conc, 0.010); T.box('top', a - 0.02, c - 0.02, 0.90, b + 0.02, e + 0.02, 0.935, ply, 0.003, 0); K.block(a, c, b, e, 0.94); K.mark('order', -2.0, c - 0.5, 0.935, 0, at=[-2.1, c + 0.22]); K.mark('stand', -1.85, e + 0.42, 0, 180, role='clerk'); K.put('till_shop', -1.35, c + 0.34, 0.935, h=6, solid=False); K.put('card_reader', -1.72, c + 0.18, 0.935, h=174, solid=False); K.put('bag_paper', -3.05, c + 0.40, 0.935, h=160, s=0.8, solid=False); K.put('ware_sneakers', -2.62, c + 0.33, 0.935, 200, solid=False, tint='#f4f2ec'); K.put('candle_jar', -1.02, c + 0.44, 0.935, solid=False)
    card = [K.paint(q, 0.7, name='box') for q in ('#c9a87c', '#e9e6df', '#2a2b2d')] + [hue]; own = [P.own(K, 'shoebox%d' % i, lambda A, m=m: (A.box('box', -0.17, -0.105, 0, 0.17, 0.105, 0.098, m, 0.002), A.box('lid', -0.173, -0.108, 0.096, 0.173, 0.108, 0.125, m, 0.003))) for i, m in enumerate(card)]
    B = At(K, 0, d); x = -w + 0.22
    while x < 0.45:
        n = r.randint(9, 17); z = 0.0; q = r.choice([0, 0, 1, 1, 2, 3])
        for _ in range(n):
            if r.random() < 0.22: q = r.choice([0, 1, 2, 3])
            K.put(own[q], x + r.uniform(-0.008, 0.008), d - 0.125 + r.uniform(-0.012, 0.004), z, 180 + r.uniform(-2, 2), solid=False); z += 0.127
        x += 0.362
    K.block(-w, d - 0.25, 0.60, d, 2.0); P.exit_sign(At(K, -w, 0, 90), f, 11.3, 2.35); P.switch(At(K, -w, 0, 90), f, 10.2, 1.12, 2); K.put('boxes', -3.95, 11.35, h=70)


def window(K, T, w, r, conc, ply, steel, **_):
    T.box('platform', -2.78, 0.30, 0, 0.72, 1.34, 0.14, conc, 0.006); K.block(-2.78, 0.30, 0.72, 1.34, 0.14); T.box('cube', -0.10, 0.74, 0.14, 0.42, 1.22, 0.14 + 0.418, ply, 0.003, 2); doll(K, 'M3', 'doll_i', 0.16, 0.86, 0.141, 186, (COOL[0], GRAY[0], COOL[2], '#f4f2ec'))
    doll(K, 'M1', 'doll_e', -2.15, 0.80, 0.141, 168, (GRAY[1], DARK[2], '#f4f2ec')); doll(K, 'M2', 'doll_f', -1.10, 0.92, 0.141, 194, (COOL[2], GRAY[0], DARK[2], '#5d6672'))
    for k, (n, x, y, z, a, c) in enumerate((('hightops', -1.62, 0.46, 0.141, 160, '#f4f2ec'), ('runners', -0.52, 0.48, 0.141, 200, '#5d6672'))): K.put('ware_' + n, x, y, z, a, solid=False, tint=c)
    K.put('plant_snake', 4.05, 0.62)


def overhead(K, T, w, d, h, light, lens, steel, zinc, f, black, **_):      # bars of light on wires, one after the other at angles, under ducts and pipes
    z = h - 0.62; pts = [(-2.35, 1.0), (1.6, 2.55), (-1.8, 4.35), (2.3, 5.95), (-1.7, 7.75), (2.1, 9.35)]
    for a, b in zip(pts, pts[1:]):
        v = Vector((b[0] - a[0], b[1] - a[1])); L = v.length - 0.10; v.normalize(); A = At(K, a[0] + v.x * 0.05, a[1] + v.y * 0.05, 180 - math.degrees(math.atan2(v.y, v.x)), z); A.box('case', 0, -0.028, 0, L, 0.028, 0.055, steel, 0.003); A.box('tube', 0.006, -0.021, -0.006, L - 0.006, 0.021, 0.002, light, 0.002); [A.pipe('wire', [(x, 0, 0.055), (x, 0, h - z)], 0.0016, black, 4, 1) for x in (0.12, L - 0.12)]
        n = 3
        for i in range(n): p = A.p(L * (i + 0.5) / n, 0, -0.02); lt = K.lamp('panel', p.x, p.y, p.z, lm=1150, k=3900, w=L / n, d=0.045, aim=(p.x, p.y, 0)); lt.rotation_euler = (0, 0, math.atan2(v.y, v.x))
    P.duct(At(K), [(3.1, 0.35, h - 0.36), (3.1, 9.6, h - 0.36), (-3.4, 9.6, h - 0.36)], 0.19, zinc, steel, hang=h, grilles=((1.6, 'r'), (4.0, 'r'), (6.6, 'r')))
    for x, r_ in ((-3.7, 0.030), (-3.55, 0.018), (3.72, 0.022)): K.pipe('pipe', [(x, 0.05, h - 0.16), (x, d - 0.05, h - 0.16)], r_, steel, 8, res=1)
    P.track(K, (-2.55, 1.6), (-2.55, 8.4), h - 0.60, [(0.06, (-4.3, 2.1, 1.3), 1.0), (0.22, (-4.3, 3.2, 1.2), 1.0), (0.38, (-4.3, 4.3, 1.3), 1.0), (0.54, (-4.3, 5.4, 1.2), 1.0), (0.70, (-4.3, 6.5, 1.3), 1.0), (0.88, (-4.3, 7.8, 1.2), 1.0)], black, lens, 1050, 3600, 36, top=h); P.track(K, (2.55, 1.6), (2.55, 8.2), h - 0.60, [(0.02, (4.2, 2.0, 1.2), 1.0), (0.17, (4.2, 2.8, 1.1), 1.0), (0.32, (4.2, 3.7, 1.2), 1.0), (0.48, (3.5, 4.75, 0.6), 0.6), (0.64, (4.2, 5.9, 1.2), 1.0), (0.80, (4.2, 6.8, 1.1), 1.0), (0.95, (4.2, 7.7, 1.2), 1.0)], black, lens, 1100, 3600, 36, top=h)
    P.track(K, (-2.6, 1.75), (1.0, 1.75), h - 0.60, [(0.08, (-2.15, 0.8, 1.2), 1.3, 30), (0.38, (-1.1, 0.92, 1.2), 1.3, 30), (0.62, (-0.7, 2.8, 0.8), 1.2, 40), (0.95, (0.2, 0.84, 0.6), 1.0, 28)], black, lens, 1150, 3600, 34, top=h)
    for x, y in ((-1.2, 3.2), (1.7, 3.6), (-1.2, 7.0), (1.7, 8.4)): P.sprinkler(K, f, x, y, h - 0.02)
    P.camera(K, f, 4.1, 0.5, h); P.camera(K, f, -0.2, 11.9, h); P.speaker(At(K, w, 0, 270), f, -9.6, 3.0); P.speaker(At(K, -w, 0, 90), f, 0.7, 3.0); K.put('extinguisher', w - 0.10, 9.35, 0.35, h=270, solid=False); P.outlet(At(K, w, 0, 270), f, -9.75)


def ways(K):
    K.mark('way', 0, 0, pts=[[1.95, 0.0], [1.95, 1.7], [2.35, 4.6], [2.35, 8.3], [1.0, 9.0], [-2.0, 9.1]]); K.mark('way', 0, 0, pts=[[1.95, 1.7], [3.05, 2.6], [3.05, 6.6], [2.35, 8.3]]); K.mark('way', 0, 0, pts=[[1.95, 1.7], [-1.0, 1.75], [-2.7, 2.2], [-2.7, 5.0], [-2.7, 8.4], [-2.0, 9.1]]); K.mark('way', 0, 0, pts=[[-2.7, 5.0], [-1.4, 4.4], [0.3, 4.5], [2.35, 4.6]]); K.mark('way', 0, 0, pts=[[1.0, 9.0], [1.7, 9.9], [1.7, 11.4]]); K.mark('way', 0, 0, pts=[[1.7, 9.9], [3.55, 9.95], [3.55, 11.4]]); K.mark('way', 0, 0, pts=[[1.0, 9.0], [0.2, 9.4], [0.2, 11.2], [-1.85, 10.85]])
    for x, y, h in ((-3.0, 2.6, 270), (-2.95, 4.9, 270), (-3.0, 7.2, 270), (3.0, 2.6, 90), (3.0, 6.6, 90), (-0.7, 1.75, 0)): K.mark('idle', x, y, 0, h, role='browse')
    K.mark('idle', -2.0, 9.15, 0, 0, role='queue', n=1); K.mark('idle', -1.95, 8.30, 0, 0, role='queue', n=2); K.mark('stand', -1.35, 4.65, 0, 200, role='clerk')
