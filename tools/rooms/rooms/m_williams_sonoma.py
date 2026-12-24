# A store for the kitchen in the mall, after its photograph: warm oak floor, white cubbies along both walls full of enamel pots by color on the left and of machines and steel on the right, a black range with brass rails near the window, long white tables on turned legs,
# and straight ahead, behind a tower of red boxes, a kitchen where somebody cooks: a wide dark hood, copper pans on a rail, a counter of steel with stools before it. What lies on shelves and tables is put there by the page (87_stocked_home.js).
import math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent)); import dining as D, larder as L, parts as P, stores as S
from parts import At
s, ROOM = L.store('williams_sonoma', deep=17.4, h=4.3, seed=37, door=(-0.95, 0.95))
LOOKS = [dict(id='own', suits=['williams_sonoma'])]
KY, WY = 9.3, 12.7      # the front of the counter one stands at to watch; the wall behind the kitchen


def build(K):
    w, d, h = s['w'] / 2, K.d, K.h; f = P.fixtures(K); T = At(K)
    m = dict(K=K, T=T, f=f, w=w, d=d, h=h, r=K.rnd, floor=K.mat('wood_floor', tint='#cfa06c', rough=0.9), wall=K.paint('#f4eee2', 0.75), white=K.paint('#f5f2ea', 0.5), back=K.paint('#efe9dc', 0.65), steel=K.mat('steel_brushed'), dark=K.paint('#2a2825', 0.42, 0.35), black=K.paint('#151413', 0.34, coat=0.4), brass=K.paint('#b58a3f', 0.24, 1.0), oak=K.mat('wood_oak', tint='#a9784a'), tile=K.mat('tile_subway'), marble=K.mat('marble_white', rough=0.8), copper=K.mat('copper'), line=K.glow('#fff0d2', 5.0), lens=K.glow('#fff0da', 12.0), red=K.paint('#b3201f', 0.35))
    for part in (shell, cubbies, kitchen, stove, tower, tables, desk, lamps): part(**m)
    L.ways(K, [(0, 0), (0, 1.5), (-1.9, 1.9), (-1.9, 5.2), (-1.9, 8.45), (1.9, 8.45), (1.9, 5.2), (1.9, 1.9), (0, 1.5)], [(-1.9, 5.2), (-6.9, 5.2), (-6.9, 8.45), (-1.9, 8.45)], [(1.9, 5.2), (6.9, 5.2), (6.9, 8.45), (1.9, 8.45)], [(-6.9, 5.2), (-6.9, 3.5)], [(6.9, 5.2), (6.9, 2.0)], [(-6.9, 8.45), (-6.9, 15.7), (6.9, 15.7), (6.9, 8.45)], staff=[(5.0, 8.45), (3.4, 11.2), (0, 11.2)])
    L.about(K, (-2.1, 3.4, 90), (2.2, 6.6, 0), (-5.2, 8.6, 0), (5.4, 5.0, 120)); K.mark('stand', 0.2, 11.15, 0, 180, role='clerk', counter=0.94); K.mark('stand', -6.6, 6.0, 0, 60, role='clerk'); P.tidy(K); P.wear(K, much=0.08)
    K.cam('a', (0.3, 0.35, 1.62), (-0.4, 9.0, 1.35), 18); K.cam('b', (0.6, 7.6, 1.62), (-8.2, 4.6, 1.3), 19); K.cam('c', (-0.8, 7.6, 1.62), (8.2, 5.2, 1.3), 19); K.cam('d', (0.8, 7.9, 1.62), (-0.2, 13.0, 1.35), 20); K.cam('e', (0.4, 8.3, 1.62), (-0.2, 0, 1.3), 18)


def shell(K, T, w, d, h, f, floor, wall, white, **_):
    L.shell(K, s, floor, wall, white, skirt=white, skirt_h=0.15); A = At(K, 0, d); L.crown(A, -w, w, h, white); [L.crown(At(K, x, d / 2, q), -d / 2, d / 2, h, white) for x, q in ((-w, 90), (w, 270))]
    L.back_door(A, f, w - 1.17, white, white); [P.smoke(K, f, x, 4.0, h) for x in (-4.0, 4.0)]; [P.camera(K, f, x, 0.8, h) for x in (-3.0, 3.0)]


def cubbies(K, w, d, white, back, line, **_):      # nine boards high; a post in the middle of each, so that the boards are short
    zs = [0.12, 0.52, 0.90, 1.28, 1.66, 2.04, 2.42]; S.bay(K, 'ws_bay', 1.02, 2.92, zs, white, back, deep=0.38, side=0.036, top=0.07, foot=0.12, board=0.032)
    LW, RW, RR = At(K, -w, 0, 90), At(K, w, 0, 270), At(K, 0, d)
    for A, a0, n, id in ((LW, 1.35, 14, 'A'), (RW, -15.63, 14, 'C'), (RR, -8.1, 14, 'B')):
        L.bays(A, 'ws_bay', a0, n, 1.02, zs, 2.92, id, deep=0.38, lots=(lambda i, j: 'stock' if 4 < i < 10 else None) if id == 'B' else None); L.cornice(A, a0 - 0.04, a0 + n * 1.02 + 0.04, 2.92, 0.38, white); P.strip_light(A, a0 + 0.1, a0 + n * 1.02 - 0.1, -0.72, 3.10, lm=890, k=3100, aim=26)


def kitchen(K, T, w, h, r, white, dark, black, brass, steel, tile, marble, copper, oak, line, **_):
    # the wall it stands against, tiled up to the hood, open on both sides
    T.box('wall', -3.3, WY, 0, 3.3, WY + 0.22, h + 0.01, white, 0.003, caps=(0, 0)); K.block(-3.3, WY, 3.3, WY + 0.22, h); A = At(K, 0, WY); A.face('tiles', -3.29, 0.92, 3.29, 2.15, -0.004, tile); P.cabinet(A, -3.1, -0.58, 0, 0.88, 0.62, white, brass, [(1, 'pair'), (1, 'drawers'), (1, 'pair')], b=-0.62, pull='knob'); P.cabinet(A, 0.58, 3.1, 0, 0.88, 0.62, white, brass, [(1, 'pair'), (1, 'drawers'), (1, 'pair')], b=-0.62, pull='knob')
    [A.box('slab', a0, -0.645, 0.88, a1, 0, 0.92, marble, 0.004, 0) for a0, a1 in ((-3.12, -0.565), (0.565, 3.12))]; K.block(-3.12, WY - 0.65, 3.12, WY, 0.95); A.put(P.own(K, 'ws_range', lambda B: range_(B, 1.16, black, brass, steel, dark), solid=[[-0.58, -0.76, 0.58, 0.0, 1.1]]), 0, 0, 0)
    # the hood: a wide dark roof with a band of brass, up into the ceiling
    A.prism('hood', 0, [(0, 2.06), (0, h + 0.01), (-0.40, h + 0.01), (-0.46, 3.0), (-0.98, 2.26), (-0.98, 2.06)], -1.75, 1.75, dark, 0.006); A.box('band', -1.76, -0.992, 2.055, 1.76, 0.0, 2.10, brass, 0.002); A.box('band', -1.76, -0.990, 2.225, 1.76, -0.90, 2.250, brass, 0.002)
    for a in (-2.55, 2.55): A.put('pans_hanging', a, -0.02, 1.98, solid=False); L.goods(A, 'X0', a - 0.40, a + 0.40, -0.25, 3.02, 0.25, 0.8, 'wreath', shade=0)      # (a wreath in the weeks before Christmas, as on the hood its garland)
    L.goods(A, 'X1', -1.78, 1.78, -1.09, 2.28, 0.35, 0.3, 'garland', shade=0); [L.goods(T, 'X2', x - 0.62, x + 0.62, y - 0.62, 0.0, 1.24, 2.3, 'fir', shade=0) for x, y in ((-7.3, 1.95), (-3.45, 2.0), (0.75, 4.78))]      # (and trees behind the panes and beside the tower)
    P.shelf(A, -3.2, -1.9, 2.38, 0.28, oak, brass); P.shelf(A, 1.9, 3.2, 2.38, 0.28, oak, brass); L.goods(A, 'K0', -3.15, -1.95, -0.26, 2.381, 0.26, 0.6, 'bowls'); L.goods(A, 'K0', 1.95, 3.15, -0.26, 2.381, 0.26, 0.6, 'bowls')
    for a, n in ((-2.75, 'coffee_maker'), (-2.25, 'kettle_home'), (-1.72, 'utensils'), (-1.2, 'knife_block'), (1.0, 'utensils'), (1.6, 'pot_stock'), (2.3, 'toaster'), (2.8, 'oil_bottle')): A.put(n, a, -0.24, 0.921, 180 + r.uniform(-8, 8), solid=False)
    # the counter one watches from: white panels, a thick top of steel, stools; on it what is needed for the dish
    B = At(K, 0, KY); W = 2.55; B.box('body', -W, 0.24, 0.10, W, 0.98, 0.88, white, 0.004); P.panels(B.at(0, 0.24), -W, W, 0.10, 0.88, white, 6, b=-0.002); B.box('toe', -W + 0.04, 0.29, 0, W - 0.04, 0.94, 0.10, black, 0); B.box('top', -W - 0.05, -0.02, 0.88, W + 0.05, 1.03, 0.935, steel, 0.004, 0); K.block(-W - 0.05, KY - 0.02, W + 0.05, KY + 1.03, 0.94)
    for a in (-1.95, -1.15, -0.35, 0.45): B.put('stool_wood', a, -0.12, 0, 0, solid=False); B.mark('seat', a, -0.12, 0.75, 0, sort='bar', at=[a, -0.72], plate=[a, 0.2])
    for a, b, n, q in ((-1.7, 0.62, 'cutting_board', 172), (-0.9, 0.55, 'bowl_wood', 180), (-0.4, 0.72, 'spice_bowls', 180), (0.35, 0.60, 'dutch_oven', 200), (-2.15, 0.70, 'fruit_lemon', 0), (-2.05, 0.62, 'fruit_lemon', 90)): B.put(n, a, b, 0.936, q, solid=False)
    B.put('till_shop', 2.05, 0.52, 0.936, 0, solid=False); B.put('card_reader', 1.72, 0.20, 0.936, 172, solid=False); B.mark('order', 1.8, -0.50, 0.94, 0, at=[1.8, 0.20]); B.mark('stand', 1.8, 1.45, 0, 180, role='clerk', counter=0.94); L.queue(K, 1.8, KY - 0.5, 0, 2)
    for a in (-1.7, 0.0, 1.7): L.light_over(K, 'lantern_iron' if D.have('lantern_iron') else 'pendant_dome', a, KY + 0.5, h, 0.62, lm=1140, k=3050)


def range_(A, W, black, brass, steel, dark):      # a range as French kitchens have it: black enamel, two ovens, a rail and knobs of brass, a back of steel
    a = W / 2; A.box('body', -a, -0.68, 0.12, a, 0, 0.90, black, 0.008); [A.turn('leg', [[0.022, 0], [0.030, 0.01], [0.020, 0.06], [0.026, 0.12]], x, y, 0, brass, 10) for x in (-a + 0.07, a - 0.07) for y in (-0.60, -0.08)]; A.box('top', -a - 0.01, -0.695, 0.90, a + 0.01, 0, 0.93, steel, 0.004, 0); A.box('back', -a, -0.03, 0.93, a, 0, 1.12, steel, 0.004, 0)
    for s_ in (-1, 1): x0, x1 = (-a + 0.05, -0.025) if s_ < 0 else (0.025, a - 0.05); A.box('oven', x0, -0.70, 0.18, x1, -0.68, 0.70, black, 0.008); A.pipe('grip', [(x0 + 0.05, -0.70, 0.655), (x0 + 0.05, -0.745, 0.655), (x1 - 0.05, -0.745, 0.655), (x1 - 0.05, -0.70, 0.655)], 0.009, brass, 7, 2); A.box('strip', x0, -0.703, 0.175, x1, -0.699, 0.19, brass, 0)
    A.pipe('rail', [(-a - 0.02, -0.70, 0.865), (-a - 0.02, -0.76, 0.865), (a + 0.02, -0.76, 0.865), (a + 0.02, -0.70, 0.865)], 0.011, brass, 8, 2); [A.turn('knob', [[0.022, 0], [0.022, 0.018], [0.013, 0.028], [0.0, 0.029]], x, -0.681, 0.80, brass, 12, 1) for x in (-0.42 * W, -0.30 * W, -0.18 * W, 0.18 * W, 0.30 * W, 0.42 * W)]
    for x in (-0.30 * W, 0.0, 0.30 * W): [A.turn('ring', [[0.085, 0.93], [0.092, 0.938], [0.092, 0.945], [0.060, 0.945]], x, y, 0, dark, 16) for y in (-0.20, -0.48)]


def tower(K, T, white, red, oak, **_):      # straight ahead as one comes in: three round boards one over the other, for what is given away most
    t = P.own(K, 'ws_tiers', lambda A: ([A.turn('disc', [[0.0, z - 0.035], [R - 0.012, z - 0.035], [R, z - 0.025], [R, z - 0.008], [R - 0.008, z], [0.0, z]], 0, 0, 0, white, 40) for R, z in ((0.80, 0.62), (0.52, 1.02), (0.28, 1.40))], A.turn('post', [[0.09, 0.0], [0.09, 0.03], [0.05, 0.08], [0.045, 1.38]], 0, 0, 0, white, 16), A.turn('foot', [[0.42, 0.0], [0.42, 0.03], [0.40, 0.04], [0.0, 0.04]], 0, 0, 0, white, 32)), solid=[[-0.72, -0.72, 0.72, 0.72, 1.4]]); K.put(t, 0, 3.55); A = At(K, 0, 3.55)
    for i, (R, z, up) in enumerate(((0.80, 0.62, 0.36), (0.52, 1.02, 0.34), (0.28, 1.40, 0.7))):
        for q in range(4): B = A.at(0, 0, 180 + 90 * q); L.goods(B, 'T0', -R * 0.56, R * 0.56, -R * 0.92, z, R * 0.42, up, 'red')
    L.rack(A, 'T0', 0, -0.86, 1.0, 1.4, 'table', (0, 0))


def stove(K, black, brass, steel, dark, **_):      # near the window on the left, as something to look at
    K.put('ws_range', -5.1, 3.05, h=180); A = At(K, -5.1, 3.05); L.goods(A, 'T1', -0.50, 0.50, -0.56, 0.946, 0.42, 0.4, 'pots'); L.rack(A, 'T1', 0, -0.80, 0.95, 1.2, 'table', (0, -0.35))


def table(A, W, D_, white, marble):      # white, on four turned legs, a drawer in each long side, a board near the floor
    a, b = W / 2, D_ / 2; A.box('top', -a, -b, 0.86, a, b, 0.90, marble, 0.004, 0); A.box('apron', -a + 0.06, -b + 0.05, 0.72, a - 0.06, b - 0.05, 0.86, white, 0.003, 0); A.box('shelf', -a + 0.05, -b + 0.05, 0.20, a - 0.05, b - 0.05, 0.235, white, 0.004, 0); [A.turn('leg', [[0.028, 0], [0.036, 0.03], [0.030, 0.07], [0.042, 0.12], [0.042, 0.24], [0.030, 0.28], [0.046, 0.40], [0.034, 0.58], [0.044, 0.62], [0.044, 0.73]], x, y, 0, white, 12) for x in (-a + 0.09, a - 0.09) for y in (-b + 0.09, b - 0.09)]


def tables(K, T, w, white, marble, **_):
    t = P.own(K, 'ws_table', lambda A: table(A, 2.3, 0.98, white, marble), solid=[[-1.15, -0.49, 1.15, 0.49, 0.9]])
    for i, (x, y, q) in enumerate(((-4.35, 6.6, 180), (4.35, 6.6, 180), (4.55, 3.15, 180), (-4.6, 14.35, 180), (4.6, 14.35, 180), (0, 14.35, 180))): K.put(t, x, y, h=q); A = At(K, x, y, q); L.top(A, 'G%d' % i, 2.3, 0.98, 0.90, 0.55, both=True); L.goods(A, 'G%df' % i, -1.0, 1.0, -0.42, 0.236, 0.76, 0.42, 'baskets')


def desk(K, white, marble, black, **_): S.desk(K, -6.25, 11.9, -4.35, 12.5, 0, white, marble, black, tills=(-5.35,), high=0.94); L.queue(K, -5.35, 11.4, 0, 1)


def lamps(K, w, d, h, white, lens, **_):
    L.cans(K, [(x, 1.1) for x in (-7.2, -4.8, -2.4, 0, 2.4, 4.8, 7.2)], h, lm=1140, k=3150); side = lambda x, y: ((-w + 0.4, y, 1.35) if x < -5 else (w - 0.4, y, 1.35) if x > 5 else (x, y + 0.6, 0.95))
    L.heads(K, [(x, 2.0, x, d - 0.9) for x in (-6.3, -3.4, 3.4, 6.3)], h - 0.25, white, lens, side, lm=1120, k=3100, deg=58, every=1.5); L.heads(K, [(-2.8, y, 2.8, y) for y in (2.5, 7.9, 11.7, 15.6)], h - 0.25, white, lens, lambda x, y: (x, y + (0.9 if y < 12 else -0.9), 0.95), lm=1120, k=3100, deg=56, every=1.4)
    K.lamp('panel', 0, 6.0, h - 0.4, lm=2780, k=3150, w=8.0, d=6.0); K.lamp('spot', 0, WY - 0.55, 2.02, lm=890, k=3150, deg=120, soft=0.9, r=0.10)
