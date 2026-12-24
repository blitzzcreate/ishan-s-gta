# A large store for the home in the mall, after its photograph: dark floor boards, cream walls, white columns with capitals under a white soffit, and beyond them ceilings of brown planks on beams with lamp tracks. Right inside the way in stand two sofas of wicker
# with white cushions and blue pillows round a drum of concrete; behind them oak cases with lit shelves, tables laid for dinner under old lamps on the left, sofas and a made bed on the right, the desk at the back. What lies on the shelves is put there by the page (87_stocked_home.js).
import math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent)); import larder as L, parts as P, stores as S
from parts import At
s, ROOM = L.store('pottery_barn', deep=16.4, h=4.5, seed=31, door=(-2.6, 2.6))
LOOKS = [dict(id='own', lamps=0.85, suits=['pottery_barn'])]
CX, C1, C2, PX, SOF = 5.5, 3.6, 8.31, 4.0, 3.62      # where the columns stand: two rows, those of the second (at PX) in the line of the wall across; how high the white soffit hangs between them
X0, X1, G0, G1 = -9.3, -0.75, -5.75, -4.36      # that wall: from where to where; the opening in it


def build(K):
    w, d, h = s['w'] / 2, K.d, K.h; f = P.fixtures(K); T = At(K)
    m = dict(K=K, T=T, f=f, w=w, d=d, h=h, r=K.rnd, floor=K.mat('wood_floor_dark', tint='#d2c4bd', rough=0.8), wall=K.paint('#e7d9c2', 0.8), white=K.paint('#f1e9da', 0.55), plank=K.mat('wood_barn', tint='#f0d8bb'), beam=K.mat('wood_barn', tint='#c9a88a'), oak=K.mat('wood_oak', tint='#ad7b50'), back=K.paint('#b59f80', 0.7), dark=K.mat('wood_walnut', tint='#a3938c'), iron=K.paint('#26231f', 0.5, 0.6), black=K.paint('#191817', 0.5), wicker=K.mat('wood_weave', tint='#cfc2b1'), linen=K.mat('linen', tint='#f1ece2'), blue=K.mat('tile_pattern_blue', tint='#dfe6ee', rough=1.4), stone=K.mat('concrete_floor', tint='#e4dfd6'), rug=K.mat('wool', tint='#e6dfd0'), line=K.glow('#ffdca6', 6.0), lens=K.glow('#fff0da', 12.0), brass=K.paint('#a98547', 0.30, 1.0))
    for part in (shell, lounge, dining, living, sleeping, walls, across, middle, desk, lamps): part(**m)
    L.ways(K, [(0, 0), (0, 1.25), (-2.58, 1.5), (-2.58, 6.4), (3.0, 6.4), (3.0, 1.5), (0, 1.25)], [(-2.58, 6.4), (-5.05, 6.6), (-13.2, 6.75), (-13.2, 2.4)], [(3.0, 6.4), (11.4, 6.75), (11.4, 6.2)], [(-5.05, 6.6), (-5.05, 9.4), (-3.2, 9.6), (-3.2, 11.9), (3.1, 11.9), (3.0, 6.4)], [(-3.2, 11.9), (-4.6, 12.7), (-13.2, 12.7), (-13.2, 6.75)], [(3.1, 11.9), (11.4, 11.9), (11.4, 6.75)], staff=[(3.1, 11.9), (3.1, 14.2), (-1.4, 14.2)])
    L.about(K, (-2.5, 4.9, 60), (6.4, 6.9, 0), (-7.6, 6.7, 0), (2.6, 9.2, 270)); K.mark('stand', -3.4, 7.0, 0, 200, role='clerk'); K.mark('stand', 6.6, 7.0, 0, 200, role='clerk'); P.tidy(K); P.wear(K, much=0.08)
    K.cam('p', (3.4, -4.6, 1.65), (-0.75, 3.4, 1.32), 38); K.cam('a', (0.9, 0.35, 1.62), (-1.6, 9.0, 1.35), 18); K.cam('b', (-3.2, 6.6, 1.62), (-12.0, 5.2, 1.2), 19); K.cam('c', (3.2, 6.6, 1.62), (13.0, 7.2, 1.1), 19); K.cam('d', (0.3, 11.0, 1.62), (-1.0, 0.0, 1.3), 18); K.cam('e', (0.2, 7.2, 1.62), (0.0, 16.4, 1.5), 20)


def shell(K, w, d, h, f, floor, wall, white, plank, beam, black, **_):
    L.shell(K, s, floor, wall, white, skirt=white, skirt_h=0.17)
    for x, y in ((-CX, C1), (CX, C1), (-PX, C2), (PX, C2)): L.column(K, x, y, 0.62, SOF, white)
    # the soffit: a white band from column to column and on to the walls; what lies between has a ceiling of planks
    for x in (-CX, CX): P.beam(K, x - 0.34, C1 - 0.34, x + 0.34, d, SOF, h, white, 0.004)
    for y in (C1, C2): P.beam(K, -w, y - 0.34, w, y + 0.34, SOF, h, white, 0.004)
    for x0, x1 in ((-w, -CX - 0.34), (-CX + 0.34, CX - 0.34), (CX + 0.34, w)):
        for y0, y1 in ((C1 + 0.34, C2 - 0.34), (C2 + 0.34, d)): n = max(2, round((x1 - x0) / 2.1)); L.field(K, x0, y0, x1, y1, h - 0.02, plank, [('y', x0 + (x1 - x0) * (i + 1) / (n + 1)) for i in range(n)] + [('x', (y0 + y1) / 2)], beam, deep=0.22, wide=0.16)
    A = At(K, 0, d); L.crown(A, -w, w, h, white, 1.2); L.back_door(A, f, w - 1.32, white, white); [P.smoke(K, f, x, 3.0, h) for x in (-9.0, 3.4)]; [P.camera(K, f, x, 1.0, h) for x in (-4.6, 4.6)]


def wicker_sofa(A, W, wicker, linen, white):      # a box of woven cane, open to the front, three seats of white linen in it
    a, b = W / 2, 0.47; P_ = lambda *q, r=0.05: P.pillow(A, 'body', *q, wicker, r, (0, 0, 0), (1, 1, 1)); P_(-a, -b, 0.05, -a + 0.17, b, 0.64); P_(a - 0.17, -b, 0.05, a, b, 0.64); P_(-a + 0.10, b - 0.17, 0.05, a - 0.10, b, 0.70); A.box('base', -a + 0.15, -b + 0.03, 0.05, a - 0.15, b - 0.12, 0.29, wicker, 0.01); s_ = (W - 0.36) / 3
    for x in (-a + 0.08, a - 0.08):
        for y in (-b + 0.08, b - 0.08): A.box('foot', x - 0.03, y - 0.03, 0, x + 0.03, y + 0.03, 0.06, white, 0.004)
    for i in range(3): x = -a + 0.18 + s_ * i; P.pillow(A, 'seat', x + 0.004, -b - 0.01, 0.285, x + s_ - 0.004, b - 0.17, 0.445, linen, 0.05, (0, 0.006, 0.018), (2, 2, 1)); B = A.at(x + s_ / 2, b - 0.20, 180, 0.44); B.M = B.M @ P.Matrix.Rotation(-0.20, 4, 'X'); P.pillow(B, 'back', -s_ / 2 + 0.01, -0.09, 0, s_ / 2 - 0.01, 0.08, 0.40, linen, 0.05, (0, 0.03, 0.01), (3, 1, 2))


def lamp(K, T):      # a round body of gray green clay, a shade of linen with the light in it
    clay, brass, shade = K.paint('#6f8479', 0.35, coat=0.5), K.paint('#8f7038', 0.35, 1.0), K.glow('#ffd9a4', 1.5)
    return P.own(K, 'pb_lamp', lambda A: (A.turn('body', [[0.06, 0.0], [0.065, 0.012], [0.052, 0.03], [0.105, 0.10], [0.118, 0.16], [0.095, 0.23], [0.035, 0.29], [0.022, 0.31]], 0, 0, 0, clay, 16), A.turn('neck', [[0.010, 0.30], [0.010, 0.42]], 0, 0, 0, brass, 6), A.turn('shade', [[0.185, 0.355], [0.135, 0.585]], 0, 0, 0, shade, 20), A.turn('shade_in', [[0.130, 0.585], [0.180, 0.355]], 0, 0, 0, shade, 20)))


def lounge(K, T, r, wicker, linen, white, stone, rug, blue, **_):      # what one sees first
    sofa = P.own(K, 'pb_sofa', lambda A: wicker_sofa(A, 2.24, wicker, linen, white), solid=[[-1.12, -0.48, 1.12, 0.47, 0.7]]); drum = P.own(K, 'pb_drum', lambda A: A.turn('drum', [[0.40, 0.0], [0.40, 0.11], [0.52, 0.12], [0.53, 0.13], [0.53, 0.375], [0.52, 0.385], [0.0, 0.385]], 0, 0, 0, stone, 40), solid=[[-0.5, -0.5, 0.5, 0.5, 0.39]])
    T.box('rug', -1.62, 1.72, 0.002, 1.62, 4.62, 0.016, rug, 0.006); K.put(sofa, -1.62, 3.15, h=90); K.put(sofa, 1.62, 3.15, h=270); K.put(drum, 0, 3.15)
    square = P.own(K, 'pb_pillow', lambda A: P.pillow(A, 'pillow', -0.23, -0.06, 0, 0.23, 0.06, 0.44, blue, 0.055, (0, 0.045, 0), (4, 1, 4)))
    for x, h_, n in ((-1.62, 90, (-0.72, -0.30, 0.74)), (1.62, 270, (-0.76, 0.34, 0.70))):
        A = At(K, x, 3.15, h_, 0.445)
        for i, a in enumerate(n): A.put(square, a, 0.10 - 0.05 * (i % 2), 0.0, 180 + (12, -9, 7)[i], solid=False, tilt=(-19, (4, -6, 3)[i]))
        for a in (-0.65, 0.65): A.mark('seat', a, -0.05, 0.0, 180, sort='sofa', at=[a, -0.95])
    A = At(K, 0, 3.15); L.goods(A, 'T0', -0.34, 0.34, -0.30, 0.386, 0.60, 0.3, 'tray'); L.rack(A, 'T0', 0, -0.62, 0.4, 1.0, 'table', (0, 0))
    for x, h_ in ((-0.95, 20), (0.95, -20)): K.put('chair_lounge', x, 5.55, h=180 + h_)
    K.put('plant_big', 4.55, 5.05, h=250); L.light_over(K, 'chandelier_iron', 0.1, 5.75, K.h, 0.42, lm=3360, k=2650)
    K.put('table_side', 0, 5.6, h=180); L.goods(At(K, 0, 5.6), 'T1', -0.22, 0.22, -0.18, 0.553, 0.36, 0.4, 'vases')


def cone(A, white): A.turn('cone', [[0.33, 0.0], [0.34, 0.02], [0.17, 0.66], [0.17, 0.695], [0.60, 0.70], [0.625, 0.715], [0.625, 0.735], [0.615, 0.745], [0.0, 0.745]], 0, 0, 0, white, 40)


def dining(K, T, r, w, dark, white, iron, rug, h, **_):      # on the left: a round table with a big bunch of green, and two tables laid as for guests
    c = P.own(K, 'pb_cone', lambda A: cone(A, white), solid=[[-0.5, -0.5, 0.5, 0.5, 0.75]]); K.put(c, -3.62, 2.75); K.put('vase_branch', -3.62, 2.95, 0.745, h=30, solid=False); L.goods(At(K, -3.62, 2.75), 'T2', -0.38, 0.38, -0.46, 0.746, 0.42, 0.3, 'bowls'); L.rack(At(K, -3.62, 2.75), 'T2', 0, -0.68, 0.75, 1.2, 'table', (0, 0))
    def long(A, W, D_): A.box('top', -W / 2, -D_ / 2, 0.70, W / 2, D_ / 2, 0.755, dark, 0.006, 0); [A.box('leg', x - 0.055, y - 0.055, 0, x + 0.055, y + 0.055, 0.70, dark, 0.006, 2) for x in (-W / 2 + 0.12, W / 2 - 0.12) for y in (-D_ / 2 + 0.12, D_ / 2 - 0.12)]; A.box('rail', -W / 2 + 0.15, -D_ / 2 + 0.10, 0.62, W / 2 - 0.15, D_ / 2 - 0.10, 0.70, dark, 0.004, 0)
    t = P.own(K, 'pb_table', lambda A: long(A, 2.5, 1.02), solid=[[-1.25, -0.51, 1.25, 0.51, 0.76]])
    for x, y, chair, lamp, n in ((-9.6, 3.9, 'chair_wood', 'chandelier_iron', 3), (-7.3, 10.75, 'chair_wood', 'chandelier_globes', 3)):
        T.box('rug', x - 1.85, y - 1.30, 0.002, x + 1.85, y + 1.30, 0.014, rug, 0.005); K.put(t, x, y)
        for s_, hd in ((-1, 0), (1, 180)):
            for i in range(n): a = x + (i - (n - 1) / 2) * 0.76; q = y + s_ * (0.51 + 0.17); K.put(chair, a, q, h=hd + r.uniform(-5, 5)); K.mark('seat', a, q, 0.46, hd, sort='chair', at=[a, q + s_ * 0.62]); K.put('tw_plate', a, y + s_ * 0.33, 0.757, h=hd, solid=False); K.put('tw_wine', a + s_ * -0.19, y + s_ * 0.13, 0.757, solid=False)
        L.goods(At(K, x, y), 'T%d' % (3 if y < 6 else 4), -1.05, 1.05, -0.10, 0.757, 0.20, 0.5, 'candles'); L.light_over(K, lamp, x, y, h, 0.55 if y < 6 else 0.35, lm=3090)
    K.put(L.chest(K, 'pb_sideboard', 1.5, 0.46, 0.86, 2, 3, white, iron), -w + 0.02, 14.4, h=90); K.put('mirror_ornate', -w + 0.02, 14.4, 1.45, h=90, solid=False); K.put('plant_olive', -9.85, 7.90, h=40); K.put('plant_rubber', -13.9, 9.7, h=200); K.put('plant_big', -6.45, 4.30, h=120)


def living(K, T, w, h, r, rug, **_):      # on the right: a sofa group round a low table
    K.put('rug_wool', 9.7, 3.6, h=0, s=1.15); K.put('sofa', 9.7, 5.05, h=180); K.put('sofa_leather', 12.2, 3.25, h=270); K.put('armchair', 7.45, 3.15, h=95); K.put('coffee_table_marble', 9.8, 3.1); K.put('table_side', 11.35, 4.95); K.put(lamp(K, T), 11.35, 4.95, 0.555, solid=False); K.put('floor_lamp', 8.15, 5.05, h=200)
    A = At(K, 9.8, 3.1); L.goods(A, 'T5', -0.42, 0.42, -0.24, 0.415, 0.48, 0.3, 'tray'); L.rack(A, 'T5', 0, -0.72, 0.5, 1.2, 'table', (0, 0))
    for x in (9.05, 9.7, 10.35): K.put('pillow_up', x, 5.15, 0.44, h=180 + r.uniform(-9, 9), solid=False)
    for a in (-0.6, 0.6): K.mark('seat', round(9.7 + a, 2), 4.96, 0.44, 180, sort='sofa', at=[round(9.7 + a, 2), 4.12]); K.mark('seat', 12.15, 3.25 + a, 0.42, 270, sort='sofa', at=[11.3, 3.25 + a])
    K.mark('seat', 7.5, 3.25, 0.42, 95, sort='chair', at=[8.3, 3.2])


def sleeping(K, T, w, rug, oak, linen, blue, r, h, white, brass, dark, **_):      # a bed as one would like to have it at home, and beside it a second one with a head of oak
    bench = P.own(K, 'pb_bench', lambda A: (P.pillow(A, 'seat', -0.62, -0.21, 0.36, 0.62, 0.21, 0.47, linen, 0.03, (0, 0, 0.008), (3, 1, 1)), A.box('frame', -0.61, -0.20, 0.31, 0.61, 0.20, 0.37, dark, 0.004, 0), [A.turn('leg', [[0.014, 0.0], [0.022, 0.31]], x, y, 0, dark, 8) for x in (-0.55, 0.55) for y in (-0.15, 0.15)]), solid=[[-0.62, -0.21, 0.62, 0.21, 0.47]])
    b = L.bed(K, 'pb_bed', 1.72, oak, linen, linen, head=oak, head_h=1.28, z=0.60, flat=True, fold=blue)
    for y in (8.55, 13.5): T.box('rug', w - 3.6, y - 1.6, 0.002, w - 0.5, y + 1.6, 0.014, rug, 0.005); L.lie(K, b, w - 1.13, y, 270, 1.72, 0.60, by='r'); [(K.put(L.chest(K, 'pb_night', 0.56, 0.44, 0.61, 2, 1, white, brass), w - 0.03, y + q * 1.22, h=270), K.put(lamp(K, T), w - 0.27, y + q * 1.22, 0.61, solid=False), K.lamp('bulb', w - 0.30, y + q * 1.22, 1.03, lm=900, k=2600, r=0.08)) for q in (-1, 1)]; K.put(bench, w - 2.52, y, h=270)
    K.put(L.chest(K, 'pb_dresser', 1.45, 0.48, 0.88, 3, 2, white, brass), 5.80, 9.2, h=90); K.put('mirror_round', 5.80, 9.2, 1.05, h=90, solid=False); T.box('screen', 5.44, 8.0, 0, 5.78, 10.4, 2.3, white, 0.004); K.block(5.44, 8.0, 5.78, 10.4, 2.3); K.put('vase_pampas', 6.2, 10.1, h=20, s=0.9)


def walls(K, w, d, oak, back, line, dark, **_):      # cases of oak, lit from inside
    zs = [0.42, 0.82, 1.22, 1.62, 2.0]; S.bay(K, 'pb_bay', 1.26, 2.42, zs, oak, back, deep=0.40, side=0.045, top=0.09, foot=0.40, led=line, board=0.034); LW, RW, RR = At(K, -w, 0, 90), At(K, w, 0, 270), At(K, 0, d)
    for A, a0, n, id in ((LW, 1.45, 7, 'A'), (RW, -6.35, 4, 'C'), (RR, -13.2, 6, 'D'), (RR, 5.7, 5, 'E'), (RR, -3.8, 6, 'B')):
        L.bays(A, 'pb_bay', a0, n, 1.26, zs, 2.42, id, deep=0.40); L.cornice(A, a0 - 0.05, a0 + n * 1.26 + 0.05, 2.42, 0.40, oak); P.strip_light(A, a0 + 0.1, a0 + n * 1.26 - 0.1, -0.62, 2.52, lm=1740, k=2900, aim=24)
    A = At(K, w, 1.85, 270)      # (beside the panes: baskets one in the other)


def across(K, h, wall, white, oak, back, line, iron, **_):      # a wall of cream across the left half: before it an open case of oak with curtains hanging in it, then an opening with a view of a table laid under a lamp, a column, and two cases full of blue pillows
    A = At(K, 0, C2 - 0.11); P.wall(A, 'across', X0, X1, h, wall, holes=[(G0, G1, 0.0, 2.95)], t=0.22, jamb=white, back=wall); P.casing(A, G0, G1, 2.95, white); [A.at(x, 0.11, q).box('end', -0.11, -0.002, 0, 0.11, 0.002, h, wall, 0) for x, q in ((X0, 270), (X1, 90))]
    for a0, a1 in ((X0, G0 - 0.08), (G1 + 0.72, X1)): P.along(A, 'skirt', a0, a1, 0, P.SKIRT, white)
    colors = ['#3a3c41', '#5d6268', '#77785f', '#d8cdb8', '#46607e', '#efe9dc', '#8c8f92', '#a89a80']; cloth = [K.mat('linen', tint=c, two=1) for c in colors]
    def robe(B): a = 1.02; [B.box('side', x, -0.62, 0, x + 0.06, 0, 2.36, oak, 0.004) for x in (-a, a - 0.06)]; B.box('back', -a + 0.06, -0.02, 0.10, a - 0.06, 0, 2.30, back, 0); B.box('floor', -a + 0.06, -0.60, 0.10, a - 0.06, 0, 0.16, oak, 0.004, 0); B.box('foot', -a + 0.06, -0.57, 0, a - 0.06, -0.54, 0.10, oak, 0.003, 0); B.box('top', -a, -0.62, 2.30, a, 0, 2.36, oak, 0.004, 0); B.box('board', -a + 0.06, -0.60, 1.98, a - 0.06, 0, 2.01, oak, 0.003, 0); L.cornice(B, -a - 0.02, a + 0.02, 2.36, 0.62, oak); B.box('line', -a + 0.08, -0.55, 1.972, a - 0.08, -0.535, 1.979, line, 0); B.pipe('rail', [(-a + 0.06, -0.34, 1.90), (a - 0.06, -0.34, 1.90)], 0.013, iron, 8, 1); [P.curtain(B.at(-0.80 + 0.228 * i, -0.33, 180 + (34, -28, 40, -36, 30, -40, 26, -30)[i]), -0.12, 0.12, 0.30 + 0.05 * (i % 3), 1.89, cloth[i], folds=3, deep=0.045) for i in range(8)]
    n = P.own(K, 'pb_robe', robe, solid=[[-1.04, -0.64, 1.04, 0, 2.4]]); A.put(n, -7.15, 0, 0); A.lamp('spot', -7.15, -1.9, h - 0.4, lm=2520, k=2900, deg=52, soft=0.7, r=0.04, aim=(-7.15, -0.4, 1.1))
    L.goods(At(K, -PX, C2 - 0.31), 'X0', -0.36, 0.36, -0.21, 2.12, 0.21, 0.8, 'wreath', shade=0)      # (only in the weeks before Christmas)
    zs = [0.42, 0.82, 1.22, 1.62, 2.0]; L.bays(A, 'pb_bay', G1 + 0.86, 2, 1.26, zs, 2.42, 'P', deep=0.40); L.cornice(A, G1 + 0.81, G1 + 0.91 + 2.52, 2.42, 0.40, oak); P.strip_light(A, G1 + 0.96, G1 + 3.3, -0.62, 2.52, lm=1740, k=2900, aim=24)


def middle(K, T, dark, iron, stone, **_):      # a long table between the groups, with lanterns, candles and trays; the second one lower, for linen
    t = P.own(K, 'pb_long', lambda A: (A.box('top', -1.3, -0.46, 0.79, 1.3, 0.46, 0.84, dark, 0.006, 0), [A.box('leg', x - 0.05, y - 0.05, 0, x + 0.05, y + 0.05, 0.79, dark, 0.006, 2) for x in (-1.18, 1.18) for y in (-0.36, 0.36)], A.box('board', -1.2, -0.40, 0.20, 1.2, 0.40, 0.235, dark, 0.004, 0)), solid=[[-1.3, -0.46, 1.3, 0.46, 0.84]])
    for i, (x, y) in enumerate(((1.05, 7.30), (0.2, 9.9))): K.put(t, x, y); A = At(K, x, y); L.top(A, 'G%d' % i, 2.6, 0.92, 0.84, 0.6, both=True, lot='lanterns' if i == 0 else None); L.goods(A, 'G%df' % i, -1.15, 1.15, -0.38, 0.236, 0.70, 0.5, 'baskets')
    L.goods(T, 'X1', -4.57, -3.33, 4.03, 0.0, 1.24, 2.3, 'fir', shade=0); L.goods(T, 'X2', -0.13, 1.83, 6.88, 0.842, 0.84, 1.3, 'snow', shade=0)      # (before Christmas: a tree beside the way in, and on the first long table, in place of the lanterns, a landscape in snow)
    K.put('plant_olive', -0.30, 8.05, h=80); K.put('plant_olive', 2.38, 8.18, h=160); [(K.put(lamp(K, T), x, y, 0.841, solid=False), K.lamp('bulb', x, y, 1.27, lm=840, k=2600, r=0.09)) for x, y in ((2.12, 7.30), (-0.82, 9.9))]


def desk(K, white, dark, black, f, **_): S.desk(K, -1.7, 12.9, 1.7, 13.55, 0, white, dark, black, tills=(-0.8, 0.8), high=0.94); L.queue(K, -0.8, 12.4, 0, 2)


def lamps(K, w, d, h, black, lens, **_):
    # white lamps in the soffit by the front, tracks under the planks: they look at what stands in the room, not at the floor
    L.cans(K, [(x, y) for y in (1.0, 2.6) for x in (-13.0, -10.6, -8.2, -5.8, -3.0, -1.0, 1.0, 3.0, 5.8, 8.2, 10.6, 13.0)], h, lm=1960, k=2850); P_ = lambda x, y: (max(-w + 0.35, min(w - 0.35, x + (-1.5 if x < -CX else 1.5 if x > CX else 0) * (1 if abs(x) > 9 else 0.2))), y + 0.5, 1.0)
    L.heads(K, [(x0, y, x1, y) for y in (5.4, 7.5, 9.9, 12.4, 14.8) for x0, x1 in ((-13.9, -6.2), (-4.0, 4.0), (6.2, 13.9))], h - 0.30, black, lens, P_, lm=3960, k=2700, deg=34, every=1.15, show=2)      # (many small warm ones: pillows and wicker want shade)
    K.lamp('panel', 0, d / 2, h - 0.5, lm=4220, k=2800, w=8.0, d=6.0)
