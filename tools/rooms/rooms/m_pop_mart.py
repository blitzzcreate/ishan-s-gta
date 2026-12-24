# The store for small figures one buys without knowing which, on the lower floor of the mall, after a photograph of it: terrazzo at the threshold, then oak; on the left and at the back white shelves that glow from behind, seven boards high, full of small boxes and of figures standing in rows on them;
# panels of brushed bronze between, a ceiling as dark as night with bent pink tubes under it, on the right the counter under a lit box that says so, before a wide bright screen; in the middle tables like blocks of bronze. All figures are our own.
import math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent)); import dining as D, parts as P, stores as S
from dining import to

DEEP, H = 10.4, 3.9; Q = S.store('pop_mart', DEEP, door=(-2.1, -0.1)); W = Q['P'][1][0]
ROOM = dict(w=Q['w'], d=DEEP, h=H, seed=29, front=Q['front'], panes=[], outline=Q['P'])
LOOKS = [dict(id='night', suits=['toys'], art1='ad_friends', art2='ad_friend', art3='ad_friend_b', letters=0, nameInk='#ffffff', st_words=dict(art='st_words', text=''), word=dict(ink='#17181c', face='inter', size=0.60))]
BW, ZS = 1.10, (0.32, 0.68, 1.02, 1.36, 1.70, 2.04, 2.38)
KIND = ['rabbit', 'bear', 'cat', 'mouse', 'cloud', 'star']; NAMES = dict(rabbit='Sleepy rabbit', bear='Picnic bear', cat='Night cat', mouse='Tea time mouse', cloud='Weather cloud', star='Wishing star')
BOXES = [('eb_blinds_' + c, 0.52) for c in 'abcdef']


def build(K):
    f = P.fixtures(K); m = dict(white=K.paint('#f6f6f5', 0.34, coat=0.25, name='white'), back=K.paint('#fbfbfb', 0.45), bronze=K.mat('steel_brushed', tint='#b98f68', rough=1.15), brown=K.paint('#8f6d50', 0.36, 0.75), night=K.paint('#181b28', 0.62, name='night'), oak=K.mat('wood_floor', tint='#c99d6d', rough=0.8), stone=K.mat('terrazzo', tint='#f1efea', rough=0.6), led=K.glow('#ffffff', 3.4), pink=K.glow('#ff4fae', 5.0), edge=K.paint('#d5d7d9', 0.28, 0.7), black=K.paint('#141519', 0.5), acryl=K.paint('#fafbfb', 0.12, coat=0.5))
    S.shell(K, Q['P'], m['oak'], {1: m['bronze'], 2: m['back'], 3: m['back']}, m['night'], Q['closed'], H=H); K.box('sill', -W, 0, 0.0005, W, 1.42, 0.003, m['stone']); K.box('strip', -W, 1.42, 0.0005, W, 1.445, 0.0036, m['edge'])
    shelves(K, m); middle(K, m); windows(K, m); desk(K, m, f); overhead(K, m, f); marks(K); S.knit(K); P.wear(K, 0.05); P.tidy(K)
    K.cam('a', (0.0, -4.6, 1.6), (0.0, 7.0, 1.6), 24); K.cam('b', (2.4, 1.7, 1.6), (-4.4, 5.6, 1.35), 21); K.cam('c', (-1.6, 3.2, 1.6), (3.0, 7.6, 1.5), 23); K.cam('d', (-2.4, 7.4, 1.55), (-4.4, 6.6, 1.35), 30); K.cam('e', (-3.0, 9.2, 1.62), (2.0, 1.0, 1.4), 21)


def shelves(K, m):      # one lit bay beside the other: thin white boards, a line of light under each, a back that is lit evenly
    def bay(K):
        a, h = BW / 2, 2.78; [K.box('side', x0, -0.34, 0, x0 + 0.012, 0, h, m['white']) for x0 in (-a, a - 0.012)]; K.box('back', -a, -0.012, 0.12, a, -0.004, h, m['back']); K.box('toe', -a, -0.30, 0, a, -0.004, 0.12, m['black']); K.box('head', -a, -0.35, h, a, 0, h + 0.10, m['white'], 0.004, 1)
        for z in ZS: K.box('board', -a + 0.012, -0.33, z - 0.020, a - 0.012, -0.012, z, m['white'], 0.002, 1); K.box('led', -a + 0.03, -0.052, z - 0.025, a - 0.03, -0.036, z - 0.0205, m['led'])
        K.box('board', -a + 0.012, -0.33, 0.12, a - 0.012, -0.012, 0.14, m['white']); K.box('led', -a + 0.03, -0.052, h - 0.006, a - 0.03, -0.036, h - 0.001, m['led'])
    K.own('pm_bay', bay, solid=[[-BW / 2, -0.35, BW / 2, 0, 2.88]])
    def step(K): K.box('step', -0.26, -0.055, 0, 0.26, 0.075, 0.045, m['acryl'], 0.002, 1)
    K.own('pm_step', step)
    r = K.rnd
    def row(a, h, n, id, first):
        for i in range(n):
            x, y = to(a[0], a[1], h, 0, (i + 0.5) * BW); K.put('pm_bay', x, y, h=(h + 180) % 360); R = S.Rack(K, '%s%d' % (id, i), 'shelf', *to(x, y, h, -0.38), h, 1.3, BW - 0.1); g = (h + 180) % 360
            for j, z in sorted(enumerate(ZS[:-1]), key=lambda q: abs(q[1] - 1.3)):
                k = (first + i * 2 + j * 5) % 6
                if (i + j) % 2:      # figures: a row on the step, a row before it
                    for s, sort in ((-0.255, KIND[k]), (0.255, KIND[(k + 1 + i) % 6])):
                        K.put('pm_step', *to(x, y, h, -0.13, s), z, h=g, solid=False)
                        for q in range(4): R.put('eb_small_' + sort, *to(x, y, h, -0.125, s + (q - 1.5) * 0.125), z + 0.045, g + r.uniform(-14, 14), NAMES[sort], 16)
                        for q in range(2): K.put('eb_small_' + sort, *to(x, y, h, -0.250, s + (q - 0.5) * 0.21), z, h=g + r.uniform(-18, 18), solid=False)
                else:
                    S.fill(K, to(x, y, h, -0.24, -0.52), h, z, 1.05, [BOXES[k], BOXES[(k + 2) % 6]])
                    if 0.9 < z < 1.6: R.put('eb_blind_' + 'abcdef'[k], *to(x, y, h, -0.28, 0.0), z, g + 6, 'Box with a surprise in it', 16)
            S.fill(K, to(x, y, h, -0.22, -0.52), h, 0.14, 1.05, [BOXES[(first + i) % 6], BOXES[(first + i + 3) % 6]]); K.put('eb_figure_' + KIND[(i + first) % 6], *to(x, y, h, -0.17), ZS[-1], h=g, s=2.6, solid=False); R.done(); u = h % 180 == 0; K.lamp('panel', *to(x, y, h, -0.36), 2.70, lm=1500, k=4500, w=BW - 0.1 if u else 0.05, d=0.05 if u else BW - 0.1, aim=(x, y, 0.9))
    row((-W, 1.60), 270, 7, 'L', 0); row((-W + 0.40, DEEP), 0, 4, 'B', 3)
    for y in (3.25, 6.55): S.lit_picture(K, 'art2', -W, y, 270, 3.02, 3.72, 1.24, m['black'], out=0.05, glow=1.5, lm=420, k=5200)
    A = P.At(K, 0.72, DEEP, 180); A.box('bronze', -0.40, -0.35, 0, 0.50, 0, H, m['bronze'], 0.002)


def middle(K, m):      # blocks of bronze with white tops: trays of small boxes, a figure as large as a child's head under glass
    for i, (x, y, w, d) in enumerate(((-1.35, 3.55, 1.70, 0.92), (-1.35, 6.35, 1.70, 0.92))):
        a, b = w / 2, d / 2; K.box('block', x - a, y - b, 0.05, x + a, y + b, 0.74, m['bronze'], 0.004); K.box('block_toe', x - a + 0.05, y - b + 0.05, 0, x + a - 0.05, y + b - 0.05, 0.05, m['black']); K.box('block_top', x - a - 0.015, y - b - 0.015, 0.74, x + a + 0.015, y + b + 0.015, 0.775, m['white'], 0.005, 2); K.block(x - a, y - b, x + a, y + b, 0.78); K.box('stage', x - 0.26, y - 0.20, 0.775, x + 0.26, y + 0.20, 0.875, m['acryl'], 0.004, 1); K.put('eb_figure_' + KIND[(i * 3) % 6], x, y, 0.875, h=180, s=3.4, solid=False); S.glass_box(K, x, y, 0.875, 0.50, 0.38, 0.44, m['edge'])
        for s, h in enumerate((0, 180)):
            R = S.Rack(K, 'M%d%d' % (i, s), 'table', *to(x, y, h, -b - 0.05), h, 0.78, 1.5, mid=to(x, y, h, -0.2))
            for q in (-1, 1): k = (i * 2 + s + q + 1) % 6; K.put('eb_blinds_' + 'abcdef'[k], *to(x, y, h, -0.30, q * 0.55), 0.775, h=(h + 180) % 360, solid=False); [R.put('eb_figure_' + KIND[(k + e) % 6], *to(x, y, h, -0.40, q * 0.20 + e * 0.11 - 0.05), 0.775, (h + 180) % 360 + K.rnd.uniform(-20, 20), NAMES[KIND[(k + e) % 6]], 16) for e in (0, 1)]; R.put('eb_blind_' + 'abcdef'[k], *to(x, y, h, -0.40, q * 0.80), 0.775, (h + 180) % 360 + 12 * q, 'Box with a surprise in it', 16)
            R.done()
    x, y = 0.60, 8.30; K.turn('gold', [[0.23, 0], [0.23, H]], x, y, 0, K.paint('#cfa263', 0.10, 1.0, name='mirror_gold'), 40); K.block(x - 0.2, y - 0.2, x + 0.2, y + 0.2, H)


def windows(K, m):      # what one sees first: friends as large as children behind the glass, two on the left of the way in, three on its right, on blocks that look broken out of plaster, on a high crate and on a blue one; behind them a board with a round head and a round sheet of bronze in a hoop of steel
    r = K.rnd; pl = K.paint('#efece4', 0.85, name='plaster'); sand = K.paint('#cfc3a6', 0.8, name='crate')
    def stone(w, d, h, mat, rough):
        def f(K):
            V, n = [], 16
            for j in range(5):
                for i in range(n): a = i / n * 4; s = int(a); t = a - s; x, y = ((-1 + 2 * t, -1), (1, -1 + 2 * t), (1 - 2 * t, 1), (-1, 1 - 2 * t))[s]; q = 1 + r.uniform(-0.07, 0.03) * rough - 0.03 * j / 4; V.append((x * w / 2 * q, y * d / 2 * q, h * j / 4 + (r.uniform(-0.02, 0.02) * rough if 0 < j < 4 else 0)))
            K.add('stone', V, [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(4) for i in range(n)] + [tuple(4 * n + i for i in range(n))], mat, uv=False)
        return f
    [K.own('pm_stone_%d' % i, stone(*q)) for i, q in enumerate(((0.72, 0.62, 0.46, pl, 1.2), (0.62, 0.58, 0.40, pl, 1.2), (0.60, 0.56, 0.84, sand, 0.35), (0.56, 0.54, 0.44, pl, 1.0)))]
    def blue(K): c = K.paint('#3f8fd8', 0.30, coat=0.5); K.box('blue', -0.36, -0.34, 0, 0.36, 0.34, 0.50, c, 0.02, 3); [K.box('rim', -0.355, y0, z, 0.355, y1, z + 0.02, K.paint('#eaf4ff', 0.3, coat=0.4), 0.004, 1) for z in (0.03, 0.45) for y0, y1 in ((-0.348, -0.338),)]
    K.own('pm_blue', blue)
    for i, (k, x, y, b, z, h, s) in enumerate((('cat', -3.72, 0.66, 'pm_stone_0', 0.46, 196, 7.4), ('star', -2.86, 0.80, 'pm_stone_1', 0.40, 170, 7.0), ('mouse', 0.62, 0.74, 'pm_stone_2', 0.84, 188, 9.2), ('cloud', 2.62, 0.72, 'pm_blue', 0.50, 184, 13.6), ('bear', 3.72, 0.86, 'pm_stone_3', 0.44, 160, 8.6))): K.put(b, x, y, h=h + 176, solid=False); K.put('eb_friend_' + k, x, y, z - 0.004, h=h, s=s, solid=False); K.block(x - 0.36, y - 0.34, x + 0.36, y + 0.34, 1.9); K.lamp('spot', x - 0.25, 0.22, 3.45, lm=2800, k=4300, deg=40, soft=0.6, r=0.03, aim=(x, y, 1.0))
    n = 44; ring = lambda R_, x: [(x + R_ * math.cos(q), 1.05 + R_ * math.sin(q)) for q in [i / n * 2 * math.pi for i in range(n)]]; flat = lambda name, c, y: ([K.add(name, [(u, y + s, max(0.0, v)) for u, v in c], [tuple(range(len(c))) if s < 0.01 else tuple(reversed(range(len(c))))], m['brown'], uv=False) for s in (0.0, 0.03)], D.hoop(K, name + '_edge', [[u, max(0.0, v)] for u, v in c], y, y + 0.03, lambda u, v, w_: (u, w_, v), m['brown'], look='out'))
    flat('disc', ring(0.92, 1.66), 1.30); K.wall([(0.76, 1.32), (2.56, 1.32)], z1=2.0); K.pipe('hoop', [(1.66 + 1.12 * math.cos(q), 1.27, 1.05 + 1.12 * math.sin(q)) for q in [-0.32 * math.pi / 1 + (1.64 * math.pi) * i / 40 for i in range(41)]], 0.022, m['edge'], 8, res=1)
    flat('board', [[-4.05, 0.02], [-3.05, 0.02], [-3.05, 1.45]] + [[-3.55 + 0.5 * math.cos(math.pi * i / 18), 1.45 + 0.5 * math.sin(math.pi * i / 18)] for i in range(1, 18)] + [[-4.05, 1.45]], 1.24); K.wall([(-4.05, 1.26), (-3.05, 1.26)], z1=2.0)
    x, y = -2.36, 1.02; K.box('stand', x - 0.20, y - 0.012, 0.10, x + 0.20, y + 0.012, 1.55, m['white'], 0.002, 1); K.add('stand_print', [(x - 0.19, y - 0.0125, 0.12), (x + 0.19, y - 0.0125, 0.12), (x + 0.19, y - 0.0125, 1.53), (x - 0.19, y - 0.0125, 1.53)], [(0, 1, 2, 3)], K.slot('art3', 0.38, 1.41, 0.4)); K.box('stand_foot', x - 0.22, y - 0.14, 0, x + 0.22, y + 0.14, 0.10, m['white'], 0.004, 1); K.block(x - 0.22, y - 0.14, x + 0.22, y + 0.14, 1.5)


def desk(K, m, f):      # the counter looks to the street: a low wall of bronze behind it with a wide screen, over it the lit box
    x0, x1, y0, y1 = 1.05, 3.70, 6.75, 7.35; S.desk(K, x0, y0, x1, y1, 0, m['bronze'], m['white'], m['black'], tills=(1.75, 2.95), high=0.95); K.put('eb_figure_star', 2.36, 7.02, 0.95, h=180, s=1.6, solid=False); [K.put('eb_blind_' + 'ace'[i], 3.48, 6.92 + 0.12 * i, 0.95, h=170 + 9 * i, solid=False) for i in range(3)]
    yb = 8.60; K.box('screen_wall', 0.95, yb, 0, W, yb + 0.12, H, m['bronze'], 0.002); K.block(0.95, yb, W, yb + 0.12, H); S.lit_picture(K, 'art1', 2.55, yb, 0, 1.12, 2.42, 2.9, m['black'], out=0.05, glow=1.6, lm=1500, k=5400); K.box('low', 1.0, yb - 0.40, 0, W, yb, 0.90, m['white'], 0.004); K.block(1.0, yb - 0.40, W, yb, 0.9); [K.put('bag_paper', 1.35 + 0.42 * i, yb - 0.20, 0.90, h=180 + 5 * i, solid=False) for i in range(3)]; K.put('eb_blinds_c', 3.3, yb - 0.2, 0.90, h=180, solid=False)
    K.box('cash_box', 0.98, 7.00, 2.56, 3.80, 7.16, 2.94, m['black'], 0.004); K.add('cash_face', [(1.0, 6.999, 2.58), (3.78, 6.999, 2.58), (3.78, 6.999, 2.92), (1.0, 6.999, 2.92)], [(0, 1, 2, 3)], K.glow('#fbfbf8', 1.5)); S.heading(K, 'Cashier', 1.98, 6.998, 0, 2.63, 0.24, out=0.002, glow=1.5); [K.pipe('cash_rod', [(x, 7.08, 2.94), (x, 7.08, H)], 0.007, m['black'], 8, res=1) for x in (1.2, 3.58)]; K.lamp('panel', 2.4, 6.9, 2.74, lm=700, k=5000, w=2.6, d=0.3, aim=(2.4, 4.0, 1.4)); K.lamp('panel', 2.4, 7.05, 2.54, lm=800, k=4600, w=2.4, d=0.12)
    K.wall([(0.95, yb), (0.95, DEEP)]); K.box('side_wall', 0.95, yb + 0.12, 0, 1.01, DEEP, H, m['bronze'])


def overhead(K, m, f):      # bent pink tubes, black rails with spots
    z = 3.52; T = [[(-3.6, 0.9), (-0.8, 2.6), (-3.2, 4.9), (-0.6, 6.8), (-3.4, 9.3)], [(3.9, 1.1), (1.0, 2.5), (3.7, 4.4), (1.2, 6.1)], [(-0.3, 1.6), (0.5, 5.2), (-0.2, 8.8)]]
    for i, L in enumerate(T): K.pipe('tube', [(x, y, z + 0.05 * i) for x, y in L], 0.011, m['pink'], 8, res=1); [K.pipe('wire', [(x, y, z + 0.05 * i), (x, y, H)], 0.0015, m['black'], 5, res=1) for x, y in L]
    lens = K.glow('#fff4e6', 13); aim = lambda L: [(u, [*p], q, d) for u, p, q, d in L]
    P.track(K, (-2.75, 1.0), (-2.75, 9.8), H - 0.02, aim([((i + 0.5) / 8, (-W + 0.2, 1.7 + i * 1.08, 1.5), 1.0, 40) for i in range(8)]), m['black'], lens, lm=2700, k=4100, deg=40)
    P.track(K, (-0.35, 1.0), (-0.35, 9.8), H - 0.02, aim([(0.12, (0.2, 2.2, 0.0), 0.9, 52), (0.26, (-1.35, 3.4, 0.8), 1.2, 34), (0.36, (-0.9, 3.8, 0.8), 1.0, 34), (0.50, (0.3, 5.4, 0.0), 0.9, 54), (0.60, (-1.35, 6.2, 0.8), 1.2, 34), (0.70, (-1.0, 6.7, 0.8), 1.0, 34), (0.86, (-1.2, 9.9, 1.4), 1.1, 44), (0.96, (-2.9, 9.9, 1.4), 1.1, 44)]), m['black'], lens, lm=3400, k=4000, deg=40)
    P.track(K, (2.55, 1.0), (2.55, 7.6), H - 0.02, aim([(0.20, (3.2, 2.8, 0.0), 0.9, 56), (0.50, (2.2, 5.6, 0.0), 0.9, 56), (0.74, (1.75, 6.9, 0.95), 1.0, 38), (0.84, (3.0, 6.9, 0.95), 1.0, 38), (0.95, (2.4, 8.2, 0.9), 0.8, 48)]), m['black'], lens, lm=3000, k=4000, deg=40)
    P.sprinkler(K, f, 0.4, 3.0, H); P.sprinkler(K, f, -2.0, 7.9, H); P.camera(K, f, 3.9, 6.3, H); P.smoke(K, f, -2.0, 5.2, H)


def marks(K):
    K.mark('staff', 0, 0, 0, 0, top='#17181c', legs='#17181c')
    W_ = S.way(K); W_((-1.1, 0), (-1.1, 1.8), (0.2, 2.3), (0.45, 3.5), (0.45, 5.2), (0.4, 7.9), (-0.6, 9.2), (-3.2, 9.15), (-3.35, 6.3), (-3.35, 3.5), (-2.6, 2.3), (-1.1, 1.8)); W_((0.45, 5.2), (-1.35, 4.95), (-3.35, 4.95)); W_((0.45, 5.2), (2.0, 5.3), (2.6, 5.0)); W_((-0.6, 9.2), (-1.35, 8.0), (-3.35, 7.9)); W_((1.4, 7.78), (3.9, 7.78), staff=1)
    for x, y, h in ((-3.3, 2.7, 270), (-3.3, 5.6, 270), (-3.3, 8.6, 270), (-1.5, 9.3, 0), (0.0, 3.6, 270), (-1.35, 5.45, 0), (1.85, 2.9, 110)): K.mark('idle', x, y, 0, h, role='browse')
    K.mark('idle', 1.75, 5.45, 0, 0, role='queue', n=1); K.mark('idle', 1.80, 4.65, 0, 0, role='queue', n=2); K.mark('stand', 0.55, 6.3, 0, 200, role='clerk')
