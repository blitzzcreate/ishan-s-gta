# A candy store at a corner of the mall, after its photograph: walls of old brick, a yellow ceiling with a blue wave under it, cream tiles. Along two walls run half drums of brushed steel with black rings and rivets, out of them come tubes full of candy, below them bins in rows, and at the foot doors in
# all colors of the rainbow. Right inside the way in stand two towers of soft toys on round trays; the till is in the middle. The panes are full to the top: boards of glass with boxes, bags, hearts and gumball machines, big soft toys above them, balloons; beside the way in a drum one taps sour powder from. What lies in bins and on boards is put there by the page (87_stocked_home.js).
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
    for part in (shell, wave, machines, toys, desk, window, corner, behind, balloons, lamps): part(**m)
    L.ways(K, [(-0.35, 0), (0.1, 1.5), (-0.75, 2.6), (-0.75, 4.95), (0.75, 4.95), (0.8, 3.3), (0.1, 1.5)], [(0.8, 3.3), (3.4, 3.2), (3.42, 5.5)], [(0.45, 2.4), (2.1, 2.35), (2.85, 2.05), (3.4, 3.2)], staff=[(0.75, 4.95), (1.0, 5.45), (2.6, 5.45)]); L.about(K, (-0.7, 3.8, 270), (0.9, 4.0, 200)); K.mark('staff', 0, 0, 0, 0, top='#2f5fae', legs='#23252b', apron='#f3b21d'); P.tidy(K); P.wear(K, much=0.06)
    K.cam('a', (0.1, 0.3, 1.60), (-1.2, 5.2, 1.4), 17); K.cam('b', (1.4, 4.7, 1.60), (-2.6, 3.2, 1.4), 18); K.cam('c', (-0.9, 4.6, 1.60), (3.6, 1.9, 1.35), 17); K.cam('d', (0.1, -2.6, 1.62), (1.4, 3.6, 1.45), 22)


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
    A.box('glass', a0, -0.40, 2.538, a1, -0.03, 2.55, clear, 0); [L.goods(A, 'E%d' % i, a0 + 1.275 * i + 0.05, a0 + 1.275 * (i + 1) - 0.05, -0.38, 2.551, 0.34, 0.42, 'big') for i in range(2)]
    for z in zs:
        A.box('glass', a0, -0.40, z - 0.012, a1, -0.03, z, clear, 0)
        for i in range(2): u = (a1 - a0) / 2; L.goods(A, 'E%d' % i, a0 + u * i + 0.03, a0 + u * (i + 1) - 0.03, -0.40, z + 0.001, 0.36, 0.38)
    [L.rack(A, 'E%d' % i, a0 + (a1 - a0) / 2 * (i + 0.5), -0.44, 1.2, 1.25) for i in range(2)]


def ball(A, x, y, z, r, mat, n=6): A.turn('ball', [[0.0, z - r], [r * 0.87, z - r * 0.5], [r * 0.87, z + r * 0.5], [0.0, z + r]], x, y, 0, mat, n)


def things(K, black, steel, clear, white, **_):      # what stands about in such a store and is not for sale, or too large to carry off -> each as a thing of its own
    red, blue, yellow, pink, green, violet = (K.paint(c, 0.25, coat=0.5) for c in ('#d2232a', '#1f86cf', '#f6cf2a', '#ee7fb0', '#46ad57', '#7a4bb5')); mix = [red, yellow, green, blue, pink]; own = lambda n, f, **k: P.own(K, 'sf_' + n, f, **k)
    def gum(A):      # a gumball machine: a red foot with its flap, a globe of glass full of balls, a red lid
        A.turn('foot', [[0.0, 0.0], [0.13, 0.0], [0.135, 0.02], [0.10, 0.05], [0.085, 0.16], [0.11, 0.20], [0.115, 0.215], [0.0, 0.215]], 0, 0, 0, red, 18); A.box('flap', -0.045, -0.122, 0.055, 0.045, -0.085, 0.13, steel, 0.004); A.turn('full', [[0.0, 0.215], [0.09, 0.23], [0.118, 0.30], [0.10, 0.385], [0.0, 0.40]], 0, 0, 0, pink, 10)
        for i in range(44): e = math.acos(1 - 1.72 * (i + 0.5) / 44); a = i * 2.39996; ball(A, 0.118 * math.sin(e) * math.cos(a), 0.118 * math.sin(e) * math.sin(a), 0.318 + 0.098 * math.cos(e), 0.024, mix[(i * 3 + i // 5) % 5], 5)
        A.turn('globe', [[0.10, 0.215], [0.145, 0.26], [0.157, 0.335], [0.13, 0.43], [0.078, 0.472]], 0, 0, 0, clear, 20); A.turn('lid', [[0.08, 0.468], [0.085, 0.484], [0.05, 0.514], [0.012, 0.524], [0.013, 0.545], [0.0, 0.552]], 0, 0, 0, red, 16)
    def drum_(A):      # two drums one over the other, bright as a comic; between them clear tubes with powder and their taps
        for z0, z1, m in ((0.0, 0.05, black), (0.05, 0.26, blue), (0.26, 0.58, yellow), (0.58, 0.84, blue)): A.turn('drum', [[0.0, z0], [0.32, z0], [0.32, z1], [0.0, z1]], 0, 0, 0, m, 30)
        for z in (0.26, 0.58): A.turn('ring', [[0.322, z - 0.018], [0.330, z], [0.322, z + 0.018]], 0, 0, 0, red, 30)
        for z0, z1, m in ((1.18, 1.27, blue), (1.27, 1.50, yellow), (1.50, 1.60, blue)): A.turn('hood', [[0.0, z0], [0.35, z0], [0.35, z1], [0.0, z1]], 0, 0, 0, m, 30)
        A.turn('ring', [[0.352, 1.485], [0.360, 1.50], [0.352, 1.515]], 0, 0, 0, red, 30); A.turn('dome', [[0.33, 1.60], [0.29, 1.70], [0.17, 1.79], [0.0, 1.82]], 0, 0, 0, steel, 24); A.turn('neck', [[0.10, 0.84], [0.10, 1.18]], 0, 0, 0, black, 14)
        for i in range(8): a = L.TAU * i / 8; x, y = 0.225 * math.cos(a), 0.225 * math.sin(a); A.pipe('powder', [(x, y, 0.985), (x, y, 1.18)], 0.034, mix[i % 5], 8, 1); A.turn('tap', [[0.0, 0.90], [0.014, 0.90], [0.018, 0.94], [0.040, 0.975], [0.040, 0.99], [0.0, 0.99]], x, y, 0, steel, 10)
        for i in range(14):
            for z, r in ((0.42, 0.318), (1.385, 0.348)): B = A.at(0, 0, 180 + 360 * i / 14); B.turn('dot', [[0.0, 0.0], [0.050, 0.0], [0.046, 0.006], [0.0, 0.007]], 0, -r, z + 0.055 * (1 if i % 2 else -1), mix[(0, 3, 2, 4)[i % 4]], 12, axis=1)
    def tower(A):      # a white steeple with three sides, tiny animals in rows all the way up
        R, H = 0.30, 1.72; q = lambda k, z, f: tuple((R * (1 - 0.86 * z / H)) * (v0 * (1 - f) + v1 * f) for v0, v1 in zip(P3[k], P3[(k + 1) % 3])); P3 = [(math.sin(L.TAU * k / 3), math.cos(L.TAU * k / 3)) for k in range(3)]; b, t = [(*q(k, 0.0, 0), 0.06) for k in range(3)], [(*q(k, H, 0), H) for k in range(3)]
        A.mesh('steeple', b + t, [(0, 2, 5, 3), (2, 1, 4, 5), (1, 0, 3, 4), (3, 5, 4), (0, 1, 2)], white); [A.turn('wheel', [[0.0, 0.0], [0.03, 0.0], [0.03, 0.06], [0.0, 0.06]], *(0.8 * v for v in q(k, 0.0, 0)), 0, black, 8) for k in range(3)]
        for k in range(3):
            for j in range(15):
                z = 0.16 + j * 0.098; n = 4 if j < 6 else 3 if j < 11 else 2
                for i in range(n): x, y = q(k, z, (i + 0.8) / (n + 0.6)); ball(A, x * 1.02, y * 1.02, z, 0.024, mix[(j + i * 2 + k) % 5], 6)
    def cake(A):      # a cupcake as big as a head
        A.turn('cup', [[0.0, 0.0], [0.095, 0.0], [0.140, 0.14], [0.0, 0.14]], 0, 0, 0, green, 18); [A.turn('swirl', [[r0, z], [r0 + 0.012, z + 0.03], [r0 - 0.02, z + 0.062], [0.0, z + 0.066]], 0, 0, 0, pink, 18) for r0, z in ((0.152, 0.138), (0.118, 0.198), (0.078, 0.255))]; ball(A, 0, 0, 0.335, 0.030, red, 9)
    def heart(A):      # a flat box shaped like a heart, leaning back a little
        c = [(0.0105 * 16 * math.sin(t) ** 3 * 0.62, 0.105 + 0.0066 * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t))) for t in (L.TAU * i / 22 for i in range(22))]; A.prism('heart', 1, c, -0.025, 0.030, red, 0.006); A.box('band', -0.098, -0.029, 0.095, 0.098, 0.033, 0.118, yellow, 0.002); A.turn('bow', [[0.0, 0.0], [0.022, 0.004], [0.0, 0.012]], 0, -0.030, 0.106, yellow, 8, 1)
    def straws(A):      # a carton of tubes as long as an arm, filled with sour sand
        A.box('carton', -0.13, -0.09, 0, 0.13, 0.09, 0.26, white, 0.003); A.box('band', -0.131, -0.091, 0.10, 0.131, 0.091, 0.18, red, 0)
        for i in range(9): x, y = -0.09 + 0.09 * (i % 3), -0.05 + 0.05 * (i // 3); A.pipe('straw', [(x, y, 0.20), (x * 1.5, y * 1.3, 0.62 + 0.03 * (i * 5 % 4))], 0.013, mix[(i * 2 + i // 3) % 5], 7, 1)
    def bunch(A):      # five balloons on ribbons from a small weight
        A.box('weight', -0.05, -0.05, 0, 0.05, 0.05, 0.07, red, 0.004)
        for i, (x, y, z) in enumerate(((0.0, 0.0, 1.32), (0.21, 0.06, 1.10), (-0.20, 0.09, 1.06), (0.05, -0.20, 0.98), (-0.06, 0.24, 1.18))): A.turn('balloon', [[0.0, -0.165], [0.014, -0.155], [0.066, -0.112], [0.122, -0.032], [0.138, 0.045], [0.116, 0.118], [0.062, 0.162], [0.0, 0.176]], x, y, z, (red, yellow, blue, pink, violet)[i], 16); A.pipe('ribbon', [(0, 0, 0.06), (x * 0.5, y * 0.5, z * 0.5), (x, y, z - 0.16)], 0.0025, white, 4, 3)
    return dict(gum=own('gum', gum), drum=own('powder', drum_, solid=[[-0.33, -0.33, 0.33, 0.33, 1.8]]), tower=own('steeple', tower, solid=[[-0.24, -0.20, 0.24, 0.26, 1.7]]), cake=own('cupcake', cake), heart=own('heart', heart), straws=own('straws', straws), bunch=own('balloons', bunch))


def corner(K, T, d, black, clear, line, steel, white, **m):      # behind the slanted panes: boards of glass up to the top, open to both sides; next to them, inside the pier, the drum and the steeple
    t = things(K, black, steel, clear, white); A, l = L.side(K, s, 1); zs = (0.28, 0.68, 1.08, 1.48, 1.88, 2.30); a0, a1 = -1.36, 1.36
    for a in (a0, 0.0, a1): [A.box('post', a - 0.013, b, 0, a + 0.013, b + 0.026, 2.32, black, 0.002) for b in (-0.52, -0.16)]
    A.block(a0, -0.52, a1, -0.10, 2.4); [L.rack(A, 'E%d' % (2 + i), -0.68 + 1.36 * i, -0.56, 1.2, 1.3) for i in range(2)]
    for j, z in enumerate(zs):
        A.box('glass', a0, -0.52, z - 0.012, a1, -0.13, z, clear, 0); j and A.box('line', a0 + 0.03, -0.505, z - 0.020, a1 - 0.03, -0.49, z - 0.012, line, 0)
        if j == 0: [A.put(t['heart'], a, -0.34, z + 0.001, 180 + q, solid=False) for a, q in ((-1.18, 6), (-0.92, -8), (-0.66, 4))]; L.goods(A, 'E2', -0.50, -0.04, -0.50, z + 0.001, 0.34, 0.34); L.goods(A, 'E3', 0.04, a1 - 0.03, -0.50, z + 0.001, 0.34, 0.34)
        elif j < 5: [L.goods(A, 'E%d' % (2 + i), a0 + 1.36 * i + 0.03, a0 + 1.36 * (i + 1) - 0.03, -0.50, z + 0.001, 0.34, 0.34) for i in range(2)]
        else: [A.put(t[n], a, -0.33, z + 0.001, 180 + q, k, solid=False) for n, a, q, k in (('gum', -1.14, 8, 1.0), ('cake', -0.30, 0, 1.05), ('gum', 0.10, -12, 1.1), ('straws', 0.62, 5, 1.0), ('gum', 1.14, 4, 1.0))]; L.goods(A, 'E2', -0.94, -0.50, -0.50, z + 0.001, 0.34, 0.6, 'big')
    K.put(t['drum'], 1.42, 0.58, h=10); K.put(t['tower'], 0.92, 1.22, h=24); K.put(t['bunch'], 1.42, 0.58, 1.815, h=30, s=1.0, solid=False)      # (balloons tied to the drum, to be seen from afar)


def behind(K, d, black, white, line, steel, clear, **_):      # behind the till dark shelves full of bags and boxes, soft toys sitting on top
    zs = [0.50, 0.92, 1.34, 1.76]; S.bay(K, 'sf_bay', 0.90, 2.20, zs, black, black, deep=0.36, side=0.025, top=0.04, foot=0.10, led=line); A = At(K, 0, d); L.bays(A, 'sf_bay', 2.13, 2, 0.90, zs, 2.20, 'E1', deep=0.36); [L.goods(A, 'E1%d' % i, 2.16 + 0.9 * i, 2.98 + 0.9 * i, -0.34, 2.202, 0.32, 0.5, 'big') for i in range(2)]


def balloons(K, d, black, white, steel, clear, **_):      # one more bunch at the till; on the counter a carton of tubes
    t = things(K, black, steel, clear, white); K.put(t['bunch'], 2.70, 4.42, 0.981, h=70, s=1.1, solid=False); K.put(t['straws'], 1.44, 4.62, 0.981, h=170, s=0.9, solid=False)


def lamps(K, d, h, white, lens, **_):
    L.heads(K, [(1.80, 1.14, 3.60, 3.02)], h - 0.14, white, lens, lambda x, y: (x + 0.62, y - 0.59, 1.2), lm=1180, k=3000, deg=54, every=0.8); x0 = s['P'][0][0]; L.heads(K, [(0.35, 1.2, 0.35, 5.0)], h - 0.14, white, lens, lambda x, y: (x0 + 0.5, y, 1.1), lm=1240, k=3000, deg=54, every=0.8); L.heads(K, [(-1.2, 3.3, 1.0, 3.3)], h - 0.14, white, lens, lambda x, y: (x, d - 0.5, 1.1), lm=1180, k=3000, deg=52, every=0.75); L.heads(K, [(2.0, 2.0, 3.6, 3.6)], h - 0.14, white, lens, lambda x, y: (x + 0.4, y + 0.9, 0.9), lm=1180, k=3000, deg=54, every=0.8); K.lamp('panel', 0.8, 3.2, h - 0.3, lm=1440, k=3050, w=3.0, d=3.0)
