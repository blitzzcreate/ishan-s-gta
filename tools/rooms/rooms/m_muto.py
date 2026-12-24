# A narrow store for Japanese things for the home: pale ash and white, a stone floor, shelves like a chest of many steps on the left, a long shelf wall on the right, a low table down the middle; paper lamps in a row, at the back a half curtain of indigo cloth before the way to the stock. What is sold is small:
# iron pots for tea, bowls and cups in blue and white, folded cloths, notebooks, wooden dolls, cats that wave. The page puts it on the shelves (87_stocked_home.js).
import math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent)); import larder as L, parts as P, stores as S
from parts import At
s, ROOM = L.store('muto', deep=9.0, h=3.5, seed=83, door=(-1.3, 1.3))
LOOKS = [dict(id='own', suits=['muto'], nameInk='#22242a', nameBack='#f2ead9', letters=1, art1='wave')]


def build(K):
    w, d, h = s['w'] / 2, K.d, K.h; f = P.fixtures(K); T = At(K)
    m = dict(K=K, T=T, f=f, w=w, d=d, h=h, r=K.rnd, floor=K.mat('stone_blocks', tint='#f4eee4', rough=0.8), wall=K.mat('plaster_lime', tint='#fbf4e6'), white=K.paint('#f6f2e9', 0.6), ash=K.mat('wood_ash', tint='#fbe3bd'), dark=K.mat('wood_ash', tint='#8a705a'), indigo=K.mat('linen', tint='#2c4468', two=1), black=K.paint('#1d1c1b', 0.5), tatami=K.mat('wood_weave', tint='#dcd6a4'), line=K.glow('#ffeccb', 6.0), brass=K.paint('#a98547', 0.3, 1.0))
    for part in (shell, steps, wall_right, middle, back, lamps): part(**m)
    L.ways(K, [(0, 0), (-0.85, 1.6), (-0.85, 5.6), (-0.7, 6.2), (0.85, 6.2), (0.95, 5.6), (0.95, 1.6), (0, 0)], staff=[(0.95, 5.6), (1.5, 6.4), (1.5, 7.75), (0.2, 7.75)]); L.about(K, (0.9, 3.6, 90), (-0.9, 2.6, 270)); K.mark('staff', 0, 0, 0, 0, top='#2c4468', legs='#26262a', apron='#e7dcc4'); P.tidy(K); P.wear(K, much=0.07)
    K.cam('a', (0.4, 0.3, 1.60), (-0.2, 7.0, 1.3), 17); K.cam('b', (0.9, 4.4, 1.60), (-2.2, 2.6, 1.1), 18); K.cam('c', (-0.8, 5.4, 1.60), (2.2, 2.6, 1.2), 18)


def shell(K, T, w, d, h, f, floor, wall, white, ash, dark, **_):
    L.shell(K, s, floor, wall, white, skirt=dark, skirt_h=0.08); [P.beam(K, -w, y - 0.045, w, y + 0.045, h - 0.16, h + 0.01, ash, 0.004) for y in (0.9 + 1.05 * i for i in range(8))]; P.smoke(K, f, 0.4, 3.0, h); P.camera(K, f, -1.4, 0.7, h)


def steps(K, w, ash, dark, brass, **_):      # on the left chests of drawers one on the other, rising toward the back like a stair; every step is a place to show something
    A = At(K, -w, 0, 90); n, u = 5, 0.92
    for i in range(n):
        H = 0.62 + 0.36 * i; a0, a1 = 1.45 + u * i, 1.45 + u * (i + 1); A.box('chest', a0, -0.42, 0, a1, 0, H, ash, 0.003); k = max(1, round(H / 0.36)); q = H / k
        for j in range(k):
            for e in range(2): x0 = a0 + 0.02 + e * (u - 0.02) / 2; x1 = x0 + (u - 0.02) / 2 - 0.02; A.box('drawer', x0, -0.428, q * j + 0.02, x1, -0.41, q * (j + 1) - 0.015, ash, 0.003); A.turn('ring', [[0.010, 0.0], [0.012, 0.012], [0.0, 0.014]], (x0 + x1) / 2, -0.428, q * (j + 0.5), brass, 8, 1)
        A.box('top', a0 - 0.01, -0.435, H, a1 + 0.012, 0, H + 0.022, dark, 0.003, 0); A.block(a0, -0.43, a1, 0, H); L.goods(A, 'A%d' % i, a0 + 0.03, a1 - 0.03, -0.42, H + 0.023, 0.38, 0.33, 'steps'); L.rack(A, 'A%d' % i, (a0 + a1) / 2, -0.45, min(1.4, H + 0.1), u)
        for z in (H + 0.42, H + 0.78, H + 1.14):
            if z < 2.35: A.box('board', a0 + 0.01, -0.26, z - 0.024, a1 - 0.01, 0, z, ash, 0.003, 0); L.goods(A, 'A%d' % i, a0 + 0.04, a1 - 0.04, -0.25, z + 0.001, 0.24, 0.31)
    P.strip_light(A, 1.5, 1.45 + n * u, -0.62, 2.95, lm=660, k=2900, aim=26)


def wall_right(K, w, ash, white, line, **_):
    zs = [0.10, 0.50, 0.90, 1.26, 1.62, 1.98]; S.bay(K, 'mu_bay', 0.98, 2.42, zs, ash, white, deep=0.34, side=0.024, top=0.04, foot=0.10, led=line, board=0.024); A = At(K, w, 0, 270); L.bays(A, 'mu_bay', -6.35, 5, 0.98, zs, 2.42, 'B', deep=0.34, lots=lambda i, j: 'cloths' if (i + j) % 4 == 0 else None); P.strip_light(A, -6.3, -1.5, -0.62, 2.95, lm=720, k=2900, aim=26)


def middle(K, T, ash, dark, tatami, **_):      # a low table with a mat along it, and in the window two boxes of wood, one higher than the other
    n = P.own(K, 'mu_table', lambda A: (A.box('top', -0.88, -0.32, 0.70, 0.88, 0.32, 0.745, ash, 0.004, 0), A.box('mat', -0.72, -0.24, 0.745, 0.72, 0.24, 0.749, tatami, 0.001), [A.box('leg', a, -0.30, 0, a + 0.05, 0.30, 0.70, ash, 0.004, 1) for a in (-0.85, 0.80)], A.box('board', -0.80, -0.28, 0.22, 0.80, 0.28, 0.245, ash, 0.003, 0)), solid=[[-0.88, -0.32, 0.88, 0.32, 0.75]])
    for i, y in enumerate((2.72, 4.82)): K.put(n, 0.05, y, h=90); A = At(K, 0.05, y, 90); L.top(A, 'G%d' % i, 1.72, 0.60, 0.75, 0.4, both=True, lot='tea' if i == 0 else 'bowls'); L.goods(A, 'G%df' % i, -0.76, 0.76, -0.26, 0.246, 0.52, 0.4, 'cloths')
    [(T.box('box', x - 0.26, 0.35, 0, x + 0.26, 0.85, z, ash, 0.004), K.block(x - 0.26, 0.35, x + 0.26, 0.85, z), L.goods(At(K, x, 0.6), 'W0', -0.2, 0.2, -0.2, z + 0.001, 0.4, 0.4, 'steps')) for x, z in ((1.75, 0.55), (-1.75, 0.70))]


def back(K, T, w, d, h, ash, dark, white, indigo, black, f, **_):      # the counter where one pays and things are wrapped; behind it the half curtain, and beside that a hanging with the name
    S.desk(K, -0.35, 6.75, 1.0, 7.3, 0, ash, dark, black, tills=(0.2,), high=0.92, bag='bag_paper'); K.mark('idle', -0.7, 6.25, 0, 60, role='queue', n=1); A = At(K, 0, d - 0.02); x0, x1 = 0.45, 1.75; A.box('dark', x0, -0.012, 0, x1, 0, 2.18, black, 0); [A.box('post', *q, dark, 0.004) for q in ((x0 - 0.09, -0.06, 0, x0, 0, 2.27), (x1, -0.06, 0, x1 + 0.09, 0, 2.27), (x0 - 0.09, -0.06, 2.18, x1 + 0.09, 0, 2.27))]; A.pipe('rod', [(x0, -0.05, 2.10), (x1, -0.05, 2.10)], 0.012, dark, 8, 1); u = (x1 - x0) / 3; [P.curtain(A.at(0, -0.02), x0 + u * i + 0.012, x0 + u * (i + 1) - 0.012, 1.12, 2.13, indigo, folds=2, deep=0.022) for i in range(3)]
    A.box('field', -2.0, -0.02, 0.75, -0.35, 0, 2.55, white, 0.003); A.pic('name', -1.18, 1.95, 1.25, 0.42, -0.022); A.pic('art1', -1.18, 1.25, 0.95, 0.62, -0.022); L.goods(A, 'H0', -1.95, -0.40, -0.30, 0.751, 0.28, 0.3, 'steps', shade=0); A.box('chest', -2.0, -0.34, 0, -0.35, 0, 0.75, ash, 0.004); L.rack(A, 'H0', -1.18, -0.36, 0.9, 1.4)


def lamps(K, h, d, white, **_):
    [L.light_over(K, 'pendant_paper', 0.05, y, h, 0.05, lm=910, k=2850, s=0.85) for y in (1.7, 3.4, 5.1, 6.9)]; L.cans(K, [(x, y) for x in (-1.0, 1.0) for y in (0.6, 2.4, 4.4, 6.4)] + [(-1.2, 8.1), (1.1, 8.1)], h, lm=660, k=2950)
