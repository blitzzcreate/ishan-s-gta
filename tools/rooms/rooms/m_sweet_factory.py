# A candy store at a corner of the mall, after its photograph: walls of old brick, a yellow ceiling with a blue wave under it, cream tiles. Along two walls run half drums of brushed steel with black rings and rivets, out of them come tubes full of candy, below them bins in rows, and at the foot doors in
# all colors of the rainbow. Right inside the way in stand two towers of soft toys on round trays; the till is in the middle. What lies in bins and on boards is put there by the page (87_stocked_home.js).
import math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent)); import larder as L, parts as P, stores as S
from parts import At
s, ROOM = L.store('sweet_factory', h=3.95, seed=71, door=(-2.2, 0.9))
LOOKS = [dict(id='own', suits=['sweet_factory'])]
RAINBOW = ['#d8242c', '#e8481f', '#ef7a1c', '#f5a81c', '#f7d32a', '#c3d62f', '#6dbb3f', '#2aa35a', '#1f9fa8', '#2a7fd0', '#3a55c0', '#6a3fb0', '#a0359c', '#d8307c', '#ee6a9c']


def build(K):
    w, d, h = s['w'] / 2, K.d, K.h; f = P.fixtures(K); T = At(K)
    m = dict(K=K, T=T, f=f, w=w, d=d, h=h, r=K.rnd, floor=K.mat('tile_white', tint='#ead9bd', size=1.6, rough=0.7), brick=K.mat('brick_old', tint='#8a6a62'), yellow=K.paint('#f3b21d', 0.6), amber=K.paint('#e2930f', 0.6), blue=K.paint('#2f5fae', 0.5), violet=K.paint('#6a4ba0', 0.4), steel=K.mat('steel_brushed', tint='#e6dfd2'), black=K.paint('#17171a', 0.45), white=K.paint('#f4f3f0', 0.4), rivet=K.paint('#cfcfcf', 0.25, 1.0), lens=K.glow('#fff0da', 12.0), line=K.glow('#fff4e0', 6.0), clear=K.glass('#f6fbfc'))
    for part in (shell, wave, machines, toys, desk, window, lamps): part(**m)
    L.ways(K, [(0.1, 0), (0.1, 1.5), (-0.75, 2.6), (-0.75, 4.95), (0.75, 4.95), (0.8, 3.3), (0.1, 1.5)], [(0.8, 3.3), (3.4, 3.2), (3.42, 4.9)], staff=[(0.75, 4.95), (1.0, 5.45), (2.6, 5.45)]); L.about(K, (-0.7, 3.8, 270), (0.9, 4.0, 200)); K.mark('staff', 0, 0, 0, 0, top='#2f5fae', legs='#23252b', apron='#f3b21d'); P.tidy(K); P.wear(K, much=0.06)
    K.cam('a', (0.6, 0.4, 1.60), (-1.6, 5.2, 1.4), 17); K.cam('b', (1.4, 4.7, 1.60), (-2.6, 3.2, 1.4), 18); K.cam('c', (-0.7, 5.0, 1.60), (3.6, 2.6, 1.2), 17)


def shell(K, T, w, d, h, f, floor, brick, yellow, amber, black, **_):
    L.shell(K, s, floor, brick, yellow, skirt=black, skirt_h=0.10); x0, x1 = s['P'][0][0], s['P'][2][0]
    # the ceiling: a lower rim in amber along the two walls, slanted down to them
    T.prism('rim', 1, [(x0, h - 0.95), (x0, h + 0.01), (x0 + 1.15, h + 0.01), (x0 + 1.15, h - 0.42)], 0, d, amber, 0.004, caps=(0, 0)); T.prism('rim', 0, [(d, h - 0.95), (d, h + 0.01), (d - 1.15, h + 0.01), (d - 1.15, h - 0.42)], x0, x1, amber, 0.004, caps=(0, 0)); L.back_door(At(K, 0, d), f, 1.55, black, black); P.smoke(K, f, 1.2, 2.4, h); P.camera(K, f, 3.2, 2.6, h)


def wave(K, T, h, blue, violet, **_):      # a board cut like a wave that hangs over the middle, and a tube along it
    n = 22; top = [(-0.6 + 3.9 * i / n, 1.0 + 0.35 * math.sin(i / n * 7.0) + 2.5 * i / n) for i in range(n + 1)]; T.prism('wave', 2, top + [(x + 0.28, y + 0.85 + 0.12 * math.sin(i * 0.5)) for i, (x, y) in reversed(list(enumerate(top)))], h - 0.62, h - 0.56, blue, 0.004); T.pipe('tube', [(0.4, 4.6, h - 0.5), (1.6, 4.2, h - 0.62), (2.9, 4.5, h - 0.45), (4.4, 4.9, h - 0.55)], 0.13, violet, 14, 6)
    [T.pipe('wire', [(x, y, h - 0.56), (x, y, h)], 0.003, violet, 4, 1) for x, y in ((0.2, 1.7), (2.9, 3.6))]


def drum(A, a0, a1, c, R, steel, black, rivet):      # half a drum of steel along the wall, a black ring with rivets at each end and between its pieces
    n = 14; arc = [(-R * math.sin(math.pi * i / n), c + R * math.cos(math.pi * i / n)) for i in range(n + 1)]; A.prism('drum', 0, [(0, c + R)] + arc[1:-1] + [(0, c - R)], a0, a1, steel, 0.002, caps=(0, 0)); k = max(1, round((a1 - a0) / 1.1))
    for i in range(k + 1):
        a = a0 + (a1 - a0) * i / k; A.prism('ring', 0, [(0, c + R + 0.02)] + [(-(R + 0.02) * math.sin(math.pi * j / n), c + (R + 0.02) * math.cos(math.pi * j / n)) for j in range(1, n)] + [(0, c - R - 0.02)], a - 0.035, a + 0.035, black, 0.004)
        [A.at(a, -(R + 0.02) * math.sin(t), 180, c + (R + 0.02) * math.cos(t)).turn('rivet', [[0.011, 0], [0.009, 0.006], [0.0, 0.009]], 0, 0, 0, rivet, 6, 1) for t in (0.9, 1.35, 1.8, 2.25)]


def machines(K, d, steel, black, white, rivet, clear, line, **_):
    x0 = s['P'][0][0]
    for A, a0, a1, id in ((At(K, x0, 0, 90), 1.25, d - 0.62, 'A'), (At(K, 0, d), x0 + 0.62, 0.95, 'B')):
        n = round((a1 - a0) / 0.90); u = (a1 - a0) / n; A.block(a0, -0.62, a1, 0, 2.9); drum(A, a0, a1, 2.72, 0.30, steel, black, rivet)
        # tubes: each a slot 0.128 wide with a wheel at the top and a spout below
        k = round((a1 - a0) / 0.15); q = (a1 - a0) / k; A.box('rail', a0, -0.24, 2.36, a1, 0, 2.44, black, 0.003); A.box('tray', a0, -0.26, 1.62, a1, 0, 1.655, black, 0.003); wheel = P.own(K, 'sf_wheel', lambda B: (B.turn('wheel', [[0.050, 0], [0.050, 0.018], [0.036, 0.022], [0.030, 0.016], [0.0, 0.016]], 0, 0, 0, white, 12, 1), B.box('arm', -0.040, -0.024, -0.006, 0.040, -0.018, 0.006, black, 0), B.box('arm', -0.006, -0.024, -0.040, 0.006, -0.018, 0.040, black, 0))); [A.put(wheel, a0 + q * (i + 0.5), -0.24, 2.40, solid=False) for i in range(k)]
        for i in range(n): L.goods(A, '%s%d' % (id, i), a0 + u * i + 0.005, a0 + u * (i + 1) - 0.005, -0.20, 1.656, 0.18, 0.72, 'tubes', shade=0)
        A.box('tubes', a0, -0.19, 1.66, a1, -0.04, 2.36, white, 0)['shade'] = 1
        # below: three rows of bins, each row standing out a little farther than the one above; doors of the rainbow at the foot
        for j, (z, b, dp) in enumerate(((0.72, -0.60, 0.36), (1.02, -0.46, 0.34), (1.32, -0.34, 0.32))):
            A.box('step', a0, b, z - 0.035, a1, 0, z, steel, 0.003, 0); A.box('lip', a0, b - 0.012, z - 0.045, a1, b, z + 0.030, steel, 0.002, 0)
            for i in range(n): L.goods(A, '%s%d' % (id, i), a0 + u * i + 0.01, a0 + u * (i + 1) - 0.01, b, z, dp, 0.28, 'bins')
        A.box('body', a0, -0.58, 0.10, a1, 0, 0.68, black, 0.003); A.box('toe', a0, -0.52, 0, a1, 0, 0.10, black, 0); [A.box('door', a0 + (a1 - a0) * i / 15 + 0.006, -0.592, 0.12, a0 + (a1 - a0) * (i + 1) / 15 - 0.006, -0.58, 0.665, K.paint(c, 0.3, coat=0.4), 0.003) for i, c in enumerate(RAINBOW if id == 'A' else RAINBOW[::-1])]
        [L.rack(A, '%s%d' % (id, i), a0 + u * (i + 0.5), -0.64, 1.1, u) for i in range(n)]; P.strip_light(A, a0 + 0.1, a1 - 0.1, -0.66, 2.62, lm=750, k=3100, aim=24)


def toys(K, violet, blue, white, black, **_):      # two towers: a post on a cross of steel, round trays one over the other in violet and blue
    n = P.own(K, 'sf_tower', lambda A: ([A.box('foot', -0.30, -0.02, 0.02, 0.30, 0.02, 0.05, white, 0.004), A.box('foot', -0.02, -0.30, 0.02, 0.02, 0.30, 0.05, white, 0.004), A.turn('post', [[0.020, 0.0], [0.020, 1.86]], 0, 0, 0, white, 10)], [A.turn('tray', [[0.0, z], [0.30, z], [0.31, z + 0.03], [0.30, z + 0.045], [0.29, z + 0.012], [0.0, z + 0.012]], 0, 0, 0, blue if i % 2 else violet, 26) for i, z in enumerate((0.14, 0.48, 0.82, 1.16, 1.50, 1.84))]), solid=[[-0.3, -0.3, 0.3, 0.3, 2.0]])
    for i, (x, y) in enumerate(((-1.98, 0.95), (-1.25, 1.05))):
        K.put(n, x, y); A = At(K, x, y); L.rack(A, 'T%d' % i, 0, -0.34, 1.1, 0.7, 'table', (0, 0))
        for z in (0.153, 0.493, 0.833, 1.173, 1.513, 1.853):
            for q in range(4): L.goods(A.at(0, 0, 180 + 90 * q), 'T%d' % i, -0.17, 0.17, -0.27, z, 0.19, 0.30, 'toys', shade=0.5)


def desk(K, black, white, blue, **_):
    S.desk(K, 1.3, 4.25, 2.85, 4.85, 0, blue, white, black, tills=(1.75,), high=0.98, bag=None); L.queue(K, 1.75, 3.75, 0, 1)
    A = At(K, 0, 4.25, 180); L.goods(A, 'D0', 2.18, 2.80, 0.05, 0.981, 0.36, 0.5, 'pops'); L.rack(A, 'D0', 2.5, -0.02, 1.0, 0.8, 'table')


def window(K, d, black, clear, line, **_):      # on the side toward the hall, boards of glass between black posts, full on both sides
    A = At(K, s['P'][2][0] - 0.30, 0, 270); zs = (0.36, 0.80, 1.24, 1.68, 2.12); a0, a1 = -5.55, -3.0
    for a in (a0, (a0 + a1) / 2, a1): A.box('post', a - 0.015, -0.42, 0, a + 0.015, -0.02, 2.5, black, 0.003)
    A.block(a0, -0.42, a1, 0, 2.5)
    for z in zs:
        A.box('glass', a0, -0.40, z - 0.012, a1, -0.03, z, clear, 0)
        for i in range(2): u = (a1 - a0) / 2; L.goods(A, 'E%d' % i, a0 + u * i + 0.03, a0 + u * (i + 1) - 0.03, -0.40, z + 0.001, 0.36, 0.38)
    [L.rack(A, 'E%d' % i, a0 + (a1 - a0) / 2 * (i + 0.5), -0.44, 1.2, 1.25) for i in range(2)]


def lamps(K, d, h, white, lens, **_):
    x0 = s['P'][0][0]; L.heads(K, [(0.35, 1.2, 0.35, 5.0)], h - 0.14, white, lens, lambda x, y: (x0 + 0.5, y, 1.1), lm=1240, k=3000, deg=54, every=0.8); L.heads(K, [(-1.2, 3.3, 1.0, 3.3)], h - 0.14, white, lens, lambda x, y: (x, d - 0.5, 1.1), lm=1180, k=3000, deg=52, every=0.75); L.heads(K, [(2.0, 2.0, 3.6, 3.6)], h - 0.14, white, lens, lambda x, y: (x + 0.4, y + 0.9, 0.9), lm=1180, k=3000, deg=54, every=0.8); K.lamp('panel', 0.8, 3.2, h - 0.3, lm=1440, k=3050, w=3.0, d=3.0)
