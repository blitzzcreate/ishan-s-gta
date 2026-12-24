# A small store for oil, vinegar and what goes with them, after its photograph: brown boards, walls the color of dry clay, shelves of light oak between gray posts up to where one can just reach, at their foot a row of dark baskets that lean forward. Near the window a table with a top of zinc on gray wooden legs;
# on the right balloons of glass with a tap, from which bottles are filled. Over the shelves the ceiling opens into a pale slope with a line of light. What stands on the shelves is put there by the page (87_stocked_home.js).
import math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent)); import dining as D, larder as L, parts as P, stores as S
from parts import At
s, ROOM = L.store('oil_vinegar', h=3.9, seed=79, door=(-2.16, -0.36))
LOOKS = [dict(id='own', lamps=0.78, suits=['oil_vinegar'], art1='olive')]


def build(K):
    w, d, h = s['w'] / 2, K.d, K.h; f = P.fixtures(K); T = At(K)
    m = dict(K=K, T=T, f=f, w=w, d=d, h=h, r=K.rnd, floor=K.mat('wood_floor', tint='#7a6c60', rough=1.0), wall=K.paint('#c9c1a8', 0.8), white=K.paint('#f1ecdf', 0.6), oak=K.mat('wood_oak', tint='#d0a56c'), post=K.mat('wood_ash', tint='#857a6c'), back=K.paint('#b7ae94', 0.8), zinc=K.mat('steel_brushed', tint='#aeb0b0'), dark=K.paint('#2c2723', 0.5), wicker=K.mat('wood_weave', tint='#5d4634'), black=K.paint('#1a1917', 0.5), line=K.glow('#ffedca', 6.0), lens=K.glow('#ffe9c6', 12.0), clear=K.glass('#f3f7f2'), dye=K.paint('#ffffff', 0.16, slot='tint', coat=0.5), cork=K.paint('#b58a5a', 0.85), steel=K.paint('#c9ccd0', 0.25, 1.0), green=K.paint('#5e7356', 0.6))
    for part in (shell, shelves, balloons, table, desk, lamps): part(**m)
    L.ways(K, [(-1.26, 0), (-1.26, 1.7), (-1.75, 2.4), (-1.75, 5.6), (0.2, 5.75), (1.55, 5.2), (1.75, 2.4), (-1.26, 1.7)], staff=[(1.55, 5.2), (3.3, 5.35), (3.3, 6.6)]); L.about(K, (-1.6, 3.6, 270), (0.2, 5.5, 0)); K.mark('staff', 0, 0, 0, 0, top='#2f3a2c', legs='#23231f', apron='#5e7356'); P.tidy(K); P.wear(K, much=0.09)
    K.cam('a', (-0.9, 0.35, 1.60), (-1.0, 6.4, 1.3), 17); K.cam('b', (1.4, 4.8, 1.60), (-3.8, 3.6, 1.2), 18); K.cam('c', (-1.6, 4.4, 1.60), (3.8, 3.2, 1.3), 18)


def shell(K, T, w, d, h, f, floor, wall, white, line, black, **_):
    L.shell(K, s, floor, wall, white, skirt=black, skirt_h=0.10); y0 = 1.9      # over the way in a flat ceiling, lower; behind it slopes that lean up to the walls, a line of light at their foot
    T.box('lid', -w, 0, 3.32, w, y0, h + 0.01, white, 0.003, caps=(1, 0)); T.box('line', -w + 0.3, y0 + 0.004, 3.36, w - 0.3, y0 + 0.016, 3.40, line, 0); A = At(K, 0, d)
    for B, l in ((A, 2 * w), (At(K, -w, d / 2 + y0 / 2, 90), d - y0), (At(K, w, d / 2 + y0 / 2, 270), d - y0)): B.prism('slope', 0, [(0, 3.05), (0, h + 0.01), (-0.70, h + 0.01), (-0.04, 3.05)], -l / 2, l / 2, white, 0.003, caps=(0, 0)); B.box('ledge', -l / 2, -0.075, 3.02, l / 2, 0, 3.05, white, 0.002)
    A.pic('art1', 1.75, 2.0, 0.62, 0.86, -0.012); L.back_door(A, f, 2.95, white, white); P.smoke(K, f, 0.4, 3.4, h); P.camera(K, f, 1.6, 0.8, 3.32)


def shelves(K, w, d, oak, post, back, wicker, **_):      # the left wall and most of the back wall: posts that go on past the top board, eight boards, a leaning basket under each half of a bay
    zs = [0.72, 1.04, 1.36, 1.68, 2.00, 2.32]; W = 1.16
    def bay(A):
        a = W / 2; [A.box('post', x - 0.022, -0.34, 0, x + 0.022, 0, 2.86, post, 0.003) for x in (-a + 0.022, a - 0.022)]; A.box('rail', -a, -0.05, 2.80, a, -0.02, 2.86, post, 0.003, 0); [(A.box('board', -a + 0.044, -0.335, z - 0.034, a - 0.044, -0.004, z, oak, 0.003, 0), A.box('lip', -a + 0.044, -0.343, z - 0.038, a - 0.044, -0.335, z + 0.022, oak, 0.002, 0)) for z in zs]
        for s_ in (-1, 1):      # the baskets: boxes of cane, open to the top, their front lower than their back
            x0, x1 = (-a + 0.05, -0.012) if s_ < 0 else (0.012, a - 0.05); A.prism('side', 0, [(-0.44, 0.06), (0, 0.06), (0, 0.52), (-0.40, 0.33)], x0, x0 + 0.02, wicker, 0.003); A.prism('side', 0, [(-0.44, 0.06), (0, 0.06), (0, 0.52), (-0.40, 0.33)], x1 - 0.02, x1, wicker, 0.003); A.box('front', x0, -0.445, 0.05, x1, -0.42, 0.34, wicker, 0.008); A.box('foot', x0, -0.42, 0.05, x1, 0, 0.08, wicker, 0)
    P.own(K, 'ov_bay', bay, solid=[[-W / 2, -0.44, W / 2, 0, 2.6]])
    for A, a0, n, id in ((At(K, -w, 0, 90), 1.75, 5, 'A'), (At(K, 0, d), -3.35, 4, 'B')):
        L.bays(A, 'ov_bay', a0, n, W, zs, 2.80, id, deep=0.36); [L.goods(A, '%s%d' % (id, i), a0 + (i + 0.5) * W + e, a0 + (i + 0.5) * W + e + 0.46, -0.40, 0.10, 0.36, 0.40, 'baskets', shade=0.6) for i in range(n) for e in (-0.50, 0.04)]; P.strip_light(A, a0 + 0.1, a0 + n * W - 0.1, -0.70, 3.0, lm=900, k=2850, aim=28)


def balloons(K, w, oak, post, clear, dye, cork, steel, r, dark, **_):      # the right wall: three boards of thick oak; on each a row of glass balloons, every one with another oil or vinegar in it
    def balloon(A): A.turn('shade', [[0.045, 0.02], [0.112, 0.045], [0.146, 0.115], [0.150, 0.185], [0.122, 0.265], [0.062, 0.320], [0.034, 0.345], [0.034, 0.385], [0.042, 0.395]], 0, 0, 0, clear, 18); A.turn('oil', [[0.0, 0.025], [0.045, 0.025], [0.108, 0.050], [0.141, 0.118], [0.145, 0.185], [0.128, 0.244], [0.0, 0.246]], 0, 0, 0, dye, 18); A.turn('cork', [[0.030, 0.385], [0.036, 0.420], [0.0, 0.424]], 0, 0, 0, cork, 10); A.pipe('tap', [(0, -0.125, 0.075), (0, -0.178, 0.075), (0, -0.188, 0.052)], 0.008, steel, 6, 2); A.box('lever', -0.005, -0.165, 0.080, 0.005, -0.155, 0.118, steel, 0.001); A.turn('ring', [[0.075, 0.0], [0.082, 0.004], [0.075, 0.022]], 0, 0, 0, dark, 16)
    n = D.have('vessel_oil') and 'vessel_oil' or P.own(K, 'ov_balloon', balloon); A = At(K, w, 0, 270); a0, a1 = -5.05, -1.45; cols = ['#c9b63e', '#a79a2c', '#d8c45c', '#c97f2e', '#8d3b1d', '#4c1d15', '#dccb74', '#a9562b', '#73802a', '#b8322e', '#e0b64a', '#6b2a1c']
    P.cabinet(A, a0, a1, 0, 0.80, 0.44, post, dark, [(1, 'pair')] * 4, b=-0.44, pull='knob'); A.box('slab', a0 - 0.02, -0.46, 0.80, a1 + 0.02, 0, 0.845, oak, 0.004, 0); A.block(a0 - 0.02, -0.46, a1 + 0.02, 0, 2.4)
    for j, z in enumerate((0.846, 1.40, 1.93)):
        if j: A.box('board', a0, -0.36, z - 0.046, a1, 0, z, oak, 0.004, 0); [P.bracket(A.at(a, 0, 180, z - 0.046), dark, 0.30, 0.14) for a in (a0 + 0.3, (a0 + a1) / 2, a1 - 0.3)]
        for i in range(9): A.put(n, a0 + 0.22 + i * 0.395, -0.21, z, 180 + r.uniform(-3, 3), solid=False, tint=cols[(i * 5 + j * 4) % 12])
    [(L.goods(A, 'V%d' % i, a0 + 1.2 * i + 0.05, a0 + 1.2 * i + 1.15, -0.455, 0.846, 0.09, 0.3, 'fill', shade=0), L.rack(A, 'V%d' % i, a0 + 1.2 * i + 0.6, -0.48, 1.2, 1.2)) for i in range(3)]; P.strip_light(A, a0 + 0.1, a1 - 0.1, -0.70, 3.0, lm=870, k=2850, aim=26)


def table(K, T, zinc, post, oak, black, green, **_):      # near the window: a top of zinc, four heavy gray legs, green boxes under it, on it what one can taste
    n = P.own(K, 'ov_table', lambda A: (A.box('top', -0.95, -0.42, 0.86, 0.95, 0.42, 0.90, zinc, 0.004, 0), A.box('apron', -0.90, -0.38, 0.74, 0.90, 0.38, 0.86, post, 0.003, 0), [A.box('leg', x - 0.055, y - 0.055, 0, x + 0.055, y + 0.055, 0.74, post, 0.004) for x in (-0.84, 0.84) for y in (-0.31, 0.31)], A.box('board', -0.88, -0.34, 0.16, 0.88, 0.34, 0.19, post, 0.003, 0)), solid=[[-0.95, -0.42, 0.95, 0.42, 0.9]])
    for i, (x, y, q) in enumerate(((0.35, 3.75, 90), (2.25, 1.15, 180))): K.put(n, x, y, h=q); A = At(K, x, y, q); L.top(A, 'G%d' % i, 1.9, 0.84, 0.90, 0.5, both=i == 0); L.goods(A, 'G%df' % i, -0.82, 0.82, -0.36, 0.191, 0.66, 0.5, 'crates')
    K.put('plant_olive', -2.75, 0.80, h=60, s=0.62)


def desk(K, post, zinc, dark, **_): S.desk(K, 1.35, 5.75, 2.75, 6.35, 0, post, zinc, dark, tills=(1.85,), high=0.94); L.queue(K, 1.85, 5.25, 0, 1)


def lamps(K, h, w, d, dark, lens, **_):
    L.cans(K, [(x, y) for y in (0.7,) for x in (-2.6, -0.9, 0.9, 2.6)], 3.32, lm=1060, k=2900); L.heads(K, [(-1.2, 2.3, -1.2, d - 1.0), (1.4, 2.3, 1.4, d - 1.0)], h - 0.42, dark, lens, lambda x, y: ((-w + 0.3, y, 1.4) if x < 0 else (0.6, y, 0.9) if y < 5 else (2.0, d - 1.2, 1.0)), lm=1090, k=2850, deg=56, every=0.95, top=h); K.lamp('panel', 0, 4.4, h - 0.3, lm=1260, k=2950, w=3.0, d=3.0)
