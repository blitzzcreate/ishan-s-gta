# A candy store at a corner of the mall, after its photograph: cream and mint with gold, light oak laid in a herringbone, white globes on brass rods. Shelves to above one's head on two walls, bins of candy at their foot and jars above, golden urns on top; cream cabinets on turned feet in the
# middle, piled with boxes and jars; the name in gold on the wall behind the till. The way in lies on the slant, and beside it stands a white tree hung with swirled lollipops. What lies on the shelves is put there by the page (87_stocked_home.js).
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent)); import dining as D, larder as L, parts as P, stores as S
from parts import At
s, ROOM = L.store('lolli_and_pops', h=3.95, seed=47, gate=(1, 5.2, 2.2))
LOOKS = [dict(id='own', suits=['lolli_and_pops'], nameInk='#b98d35', letters=6)]


def build(K):
    w, d, h = s['w'] / 2, K.d, K.h; f = P.fixtures(K); T = At(K); G = s['gate']; g = ((G['a'][0] + G['b'][0]) / 2, (G['a'][1] + G['b'][1]) / 2)
    m = dict(K=K, T=T, f=f, w=w, d=d, h=h, r=K.rnd, floor=K.mat('wood_herringbone', tint='#f8dfbc', rough=0.85), cream=K.paint('#f6efdc', 0.6), white=K.paint('#fbf7ec', 0.5), mint=K.paint('#bfe2d8', 0.55), gold=K.paint('#c79a3c', 0.26, 1.0), marble=K.mat('marble_white', rough=0.7), black=K.paint('#1b1a1b', 0.5), line=K.glow('#fff2d8', 6.0), pop=K.paint('#e3b65a', 0.7))
    for part in (shell, shelves, islands, desk, tree, lamps): part(**m)
    L.ways(K, [g, (8.3, 5.1), (7.9, 5.9), (5.9, 5.9), (5.9, 7.55), (-4.95, 7.55), (-4.95, 2.2), (-1.6, 2.2), (2.0, 2.2), (5.9, 2.9), (5.9, 5.9)], [(-1.6, 2.2), (-1.6, 7.55)], [(2.0, 2.2), (2.0, 7.55)], [(8.3, 5.1), (5.9, 2.9)], staff=[(5.9, 7.55), (6.1, 8.15), (9.3, 8.15)])
    L.about(K, (6.2, 4.4, 300), (-1.7, 3.2, 40), (2.1, 6.2, 90)); K.mark('stand', -4.7, 6.2, 0, 60, role='clerk'); K.mark('staff', 0, 0, 0, 0, top='#f3f0e6', legs='#2a2a2e', apron='#9fd0c4'); P.tidy(K); P.wear(K, much=0.06)
    K.cam('a', (8.9, 4.3, 1.60), (3.0, 7.2, 1.25), 17); K.cam('b', (5.8, 5.4, 1.60), (-4.0, 6.6, 1.3), 19); K.cam('c', (-4.9, 3.0, 1.60), (3.0, 8.4, 1.3), 18); K.cam('d', (6.6, 5.0, 1.60), (8.6, 9.0, 1.6), 19); K.cam('e', (2.2, 7.2, 1.60), (-2.0, 0.4, 1.3), 18)


def shell(K, T, w, d, h, f, floor, cream, white, mint, gold, **_):
    L.shell(K, s, floor, {'all': cream, 4: mint}, white, skirt=gold, skirt_h=0.13)
    for i in s['closed']: A, l = L.side(K, s, i); L.crown(A, -l / 2, l / 2, h, white, 1.15)
    L.back_door(At(K, 0, d), f, 10.35, cream, white, sign=True); [P.smoke(K, f, x, 4.4, h) for x in (-2.0, 6.0)]; P.camera(K, f, 8.6, 4.0, h)


def shelves(K, w, d, white, mint, gold, line, pop, h, **_):
    zs = [0.62, 1.00, 1.36, 1.72, 2.08]; S.bay(K, 'lp_bay', 1.24, 2.50, zs, white, white, deep=0.40, side=0.035, top=0.06, foot=0.14, led=line, board=0.030, lip=gold); lots = lambda i, j: 'bins' if j == 0 else None
    for A, a0, n, id in ((At(K, 0, d), -6.12, 9, 'A'), (At(K, s['P'][0][0], 0, 90), 1.45, 5, 'B')):
        L.bays(A, 'lp_bay', a0, n, 1.24, zs, 2.50, id, deep=0.40, lots=lots); L.cornice(A, a0 - 0.05, a0 + n * 1.24 + 0.05, 2.50, 0.40, white); P.strip_light(A, a0 + 0.1, a0 + n * 1.24 - 0.1, -0.74, 2.75, lm=610, k=3300, aim=26)
        for i in range(n): L.goods(A, '%s%d' % (id, i), a0 + (i + 0.5) * 1.24 - 0.55, a0 + (i + 0.5) * 1.24 + 0.55, -0.37, 0.142, 0.34, 0.42, 'bins'); i % 2 or A.put(urn(K, gold, pop), a0 + (i + 0.5) * 1.24, -0.22, 2.63, solid=False)


def urn(K, gold, pop): return P.own(K, 'lp_urn', lambda A: (A.turn('foot', [[0.075, 0.0], [0.078, 0.012], [0.028, 0.035], [0.024, 0.07], [0.060, 0.095]], 0, 0, 0, gold, 16), A.turn('body', [[0.060, 0.095], [0.115, 0.15], [0.128, 0.23], [0.105, 0.31], [0.085, 0.33]], 0, 0, 0, pop, 18), A.turn('lid', [[0.092, 0.328], [0.094, 0.342], [0.060, 0.375], [0.018, 0.392], [0.014, 0.405], [0.026, 0.425], [0.016, 0.445], [0.0, 0.450]], 0, 0, 0, gold, 16)))


def chest(A, W, D_, H, cream, marble, gold, foot, cols=3):      # a cabinet with sunk panels on four turned feet
    a, b = W / 2, D_ / 2; A.box('body', -a + 0.03, -b + 0.03, foot, a - 0.03, b - 0.03, H - 0.035, cream, 0.004)
    for q, e, t, n in ((180, a, b, cols), (0, a, b, cols), (90, b, a, 2), (270, b, a, 2)): B = A.at(0, 0, q); B = B.at(0, -t + 0.03, 180); P.panels(B, -e + 0.008, e - 0.008, foot, H - 0.035, cream, n, ((0.10, 0.90),), b=-0.002)
    A.box('rim', -a + 0.01, -b + 0.01, foot - 0.02, a - 0.01, b - 0.01, foot + 0.03, cream, 0.004); A.box('top', -a, -b, H - 0.035, a, b, H, marble, 0.004, 0); [A.turn('foot', [[0.024, 0], [0.034, 0.012], [0.024, 0.03], [0.046, 0.06], [0.050, 0.09], [0.030, foot - 0.03], [0.044, foot]], x, y, 0, gold, 12) for x in (-a + 0.09, a - 0.09) for y in (-b + 0.09, b - 0.09)]


def islands(K, T, cream, marble, gold, white, pop, **_):
    n = P.own(K, 'lp_chest', lambda A: (chest(A, 2.0, 1.0, 0.84, cream, marble, gold, 0.17), A.box('step', -0.72, -0.24, 1.14, 0.72, 0.24, 1.165, marble, 0.004, 0), [A.turn('post', [[0.020, 0.84], [0.026, 0.86], [0.014, 0.90], [0.014, 1.10], [0.024, 1.14]], x, 0, 0, gold, 10) for x in (-0.55, 0.55)]), solid=[[-1.0, -0.5, 1.0, 0.5, 1.2]])
    for i, (x, y) in enumerate(((-3.3, 4.85), (0.25, 4.85), (3.85, 4.75))):
        K.put(n, x, y); A = At(K, x, y); L.top(A, 'G%d' % i, 2.0, 1.0, 0.84, 0.27, both=True, lot='piles'); L.goods(A, 'G%df' % i, -0.68, 0.68, -0.22, 1.166, 0.44, 0.5, 'crown'); K.put(urn(K, gold, pop), x + (0.62 if i % 2 else -0.62), y, 1.166, s=1.1, solid=False) if i != 1 else None


def desk(K, T, d, cream, marble, gold, white, black, pop, line, **_):      # the till before the wall with the name; behind it a low cabinet with urns, and one board for gift boxes
    x0, x1, y0 = 6.75, 9.25, 7.05; A = At(K, (x0 + x1) / 2, y0); W = x1 - x0; A.box('body', -W / 2, 0.04, 0.10, W / 2, 0.62, 0.90, cream, 0.004); P.panels(A.at(0, 0.04), -W / 2, W / 2, 0.10, 0.90, cream, 4, b=-0.002); A.box('toe', -W / 2 + 0.03, 0.08, 0, W / 2 - 0.03, 0.58, 0.10, gold, 0); A.box('top', -W / 2 - 0.03, 0.0, 0.90, W / 2 + 0.03, 0.66, 0.94, marble, 0.004, 0); K.block(x0 - 0.03, y0, x1 + 0.03, y0 + 0.66, 0.95)
    A.put('till_shop', 0.55, 0.36, 0.941, 0, solid=False); A.put('card_reader', 0.12, 0.16, 0.941, 172, solid=False); A.mark('order', 0.3, -0.50, 0.94, 0, at=[0.3, 0.16]); A.mark('stand', 0.3, 1.05, 0, 180, role='clerk', counter=0.94); L.queue(K, A.p(0.3, 0).x, y0 - 0.5, 0, 1); L.goods(A, 'H0', -1.15, -0.25, 0.06, 0.941, 0.46, 0.4, 'crown'); L.rack(A, 'H0', -0.7, -0.02, 0.95, 1.0, 'table')
    B = At(K, 0, d); P.cabinet(B, 6.5, 9.5, 0, 0.90, 0.44, cream, gold, [(1, 'pair')] * 3, b=-0.44, pull='knob'); B.box('slab', 6.48, -0.46, 0.90, 9.52, 0, 0.93, marble, 0.003, 0); K.block(6.48, d - 0.46, 9.52, d, 0.95); B.put(urn(K, gold, pop), 6.85, -0.22, 0.931, s=1.25, solid=False); B.put(urn(K, gold, pop), 9.15, -0.22, 0.931, s=1.25, solid=False); L.goods(B, 'H1', 7.15, 8.85, -0.42, 0.931, 0.36, 0.4, 'piles')
    B.box('board', 6.9, -0.26, 1.54, 9.1, 0, 1.57, white, 0.003, 0); B.box('line', 6.95, -0.24, 1.533, 9.05, -0.228, 1.540, line, 0); L.goods(B, 'H1', 6.95, 9.05, -0.24, 1.571, 0.22, 0.3, 'piles'); B.pic('name', 8.0, 2.42, 2.5, 0.72, -0.012); P.strip_light(B, 6.6, 9.4, -0.8, 3.2, lm=400, k=3300, aim=24)


def tree(K, white, gold, r, **_):      # beside the way in: a white post on a round foot, and lollipops all the way up on short arms
    G = s['gate']; ux, uy = G['b'][0] - G['a'][0], G['b'][1] - G['a'][1]; l = math.hypot(ux, uy); ux, uy = ux / l, uy / l; x, y = G['b'][0] - uy * 0.62 + ux * 0.10, G['b'][1] + ux * 0.62 + uy * 0.10; A = At(K, x, y)
    A.turn('foot', [[0.21, 0], [0.215, 0.012], [0.20, 0.030], [0.05, 0.045], [0.034, 0.08], [0.028, 1.80], [0.045, 1.83], [0.0, 1.87]], 0, 0, 0, white, 20); K.block(x - 0.2, y - 0.2, x + 0.2, y + 0.2, 1.85)
    def swirl(B, colors):      # a flat disc turned from one rope of sugar: rings of color that run around like a snail
        n, k = 18, len(colors); V, F, M = [(0, -0.008, 0)], [], []; R = lambda i, j: 0.047 * j / 3
        for j in (1, 2, 3): V += [(R(i, j) * math.cos(L.TAU * i / n), -0.008 + 0.004 * (j == 3), R(i, j) * math.sin(L.TAU * i / n)) for i in range(n)]
        for i in range(n): q = (i + 1) % n; F.append((0, 1 + i, 1 + q)); M.append(i * k * 2 // n % k); [(F.append((1 + n * (j - 1) + i, 1 + n * j + i, 1 + n * j + q, 1 + n * (j - 1) + q)), M.append((i + 3 * j) * k * 2 // n % k)) for j in (1, 2)]
        for c in range(k): B.mesh('swirl', V, [f for f, q in zip(F, M) if q == c], colors[c])
        B.turn('rim', [[0.047, -0.004], [0.050, 0.0], [0.047, 0.004]], 0, 0, 0, colors[0], n, 1); B.pipe('stick', [(0, 0.002, 0), (0, 0.075, -0.055)], 0.0022, white, 4, 1)
    P_ = lambda c: K.paint(c, 0.16, coat=0.5); a = P.own(K, 'lp_pop', lambda B: swirl(B, [P_('#e4343c'), P_('#f7cf3a'), P_('#3aa35a'), P_('#2f7fd0'), P_('#f58ab0')])); b = P.own(K, 'lp_pop_b', lambda B: swirl(B, [P_('#f08a1e'), P_('#fbe3b0'), P_('#e8621c')]))
    for j in range(15):
        z = 0.62 + j * 0.088; n = 8
        for i in range(n): t = 360 / n * i + (22 if j % 2 else 0) + r.uniform(-5, 5); q = 0.115 + r.uniform(-0.006, 0.010); A.put(a if (i // 2 + (j > 9)) % 2 else b, q * math.sin(t * L.D2R), q * math.cos(t * L.D2R), z + r.uniform(-0.012, 0.012), t, solid=False)
    L.rack(A, 'P0', 0, -0.24, 1.3, 0.6, 'table', (0, 0)); L.goods(A, 'P0', -0.10, 0.10, -0.20, 1.875, 0.2, 0.2, 'pops')


def lamps(K, d, h, gold, **_):
    for x, y in ((-3.3, 4.85), (0.25, 4.85), (3.85, 4.75), (-4.9, 2.3), (-1.5, 2.3), (2.0, 2.3), (8.0, 6.3), (7.2, 4.0)): L.light_over(K, 'pendant_globe', x, y, h, 0.28, lm=720, k=3200, cord=gold)
    L.cans(K, [(-4.9, 7.3), (-2.6, 7.3), (-0.3, 7.3), (2.0, 7.3), (4.3, 7.3), (8.0, 8.1), (-5.2, 5.0), (5.9, 7.2), (8.8, 4.6)], h, lm=790, k=3300); K.lamp('panel', 1.0, 4.6, h - 0.3, lm=1820, k=3350, w=8.0, d=4.0)
