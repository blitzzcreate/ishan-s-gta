# The toy store for the smallest ones on the top floor, sister of the one below it (m_snapdoodle) and white like that: planks of light wood, white shelves only as high as a grown-up's eyes, full of boxes; above them a painted sky with paper clouds, hills, and a rainbow over the counter. Its panes follow the
# bend of the hall; behind them a green rug with a low table and a wooden train, a small tent, rocking horses, books that show their covers. A bear as big as a man sits beside the way in.
import math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent)); import larder as L, parts as P, stores as S, toys as T, dining as D
from parts import At
from dining import to
s = S.store('snapdoodle_littles', cut=True, deep=12.4); s['gate'] = dict(a=[-1.5, 0], b=[1.5, 0]); Q = s['P']; XL, XR, DEEP, H = Q[0][0], Q[4][0], 12.4, 3.7
ROOM = dict(w=s['w'], d=DEEP, h=H, front=s['front'], panes=[], air=(1.0, 0.8), outline=Q, seed=137)
LOOKS = [dict(id='toys', suits=['toys'], lamps=0.62, nameInk='#2f6fb0', st_words=dict(art='st_words', text=''), word=dict(ink='#3c7a4c', face='round', size=0.62, up=False))]
BW, DB, ZS, TOP = 1.20, 0.40, (0.12, 0.47, 0.82, 1.17, 1.50), 1.84      # the shelves: how wide a bay, how deep, its boards, its top
PAL = ('#e25b4f', '#f2933c', '#f5cd3d', '#6fb95a', '#4a9bd0', '#8d6bbd')


def build(K):
    f = P.fixtures(K); T_ = At(K); dull = lambda c: K.paint(c, 0.75)
    m = dict(K=K, T_=T_, f=f, r=K.rnd, floor=K.mat('wood_floor', tint='#dcae7c', rough=0.75), sky=dull('#acd8f2'), white=K.paint('#f7f5ef', 0.42, coat=0.15), back=K.paint('#f0ece1', 0.6), ceil=K.paint('#f6f4ee', 0.8), hill=[dull('#a9cf8c'), dull('#8bbd74')], cloud=dull('#fbfcfb'), sun=dull('#f6d154'), pale=K.mat('wood_oak', tint='#e3c496', rough=0.95), black=K.paint('#232325', 0.5), rug=K.mat('carpet', tint='#8dc07a'), rim=K.mat('carpet', tint='#4a9bd0'), sheet=K.mat('canvas', tint='#f4efe2'), pal=[K.paint(c, 0.4, coat=0.2) for c in PAL], lens=K.glow('#ffecd2', 12.0), pearl=K.glow('#fff4e2', 2.2))
    for part in (shell, scenery, shelves, front, theater, play, books, stands, counter, lamps): part(**m)
    L.ways(K, [(0, 0), (0, 2.0), (-1.75, 3.0), (-1.55, 4.9), (-1.20, 6.6), (-1.20, 8.0), (-1.75, 9.3), (-1.75, 10.7), (0.1, 10.7), (2.0, 10.7), (4.2, 10.2), (5.0, 9.35), (6.6, 9.35), (9.3, 9.6), (11.0, 10.75), (13.9, 10.6), (13.9, 8.4), (13.9, 6.3), (11.9, 6.0), (9.9, 5.05), (8.1, 4.25), (5.8, 3.0), (3.6, 2.0), (2.0, 2.2), (0, 2.0)], [(2.0, 2.2), (2.0, 4.9), (2.0, 8.0), (2.0, 10.7)], [(5.8, 3.0), (5.75, 5.2), (5.75, 7.2), (5.0, 9.35)], [(2.0, 6.45), (2.0, 8.0)], [(8.1, 4.25), (8.3, 6.3)], [(9.3, 9.6), (8.3, 6.3)], staff=[(4.2, 10.2), (4.35, 11.35), (8.2, 11.35)])
    for x, y, h in ((-2.45, 4.4, 270), (-2.45, 8.6, 270), (2.9, 11.2, 0), (11.8, 11.2, 0), (14.4, 7.6, 90), (6.4, 6.6, 90), (1.4, 7.4, 270), (9.6, 5.6, 330)): K.mark('idle', x, y, 0, h, role='browse')
    K.mark('stand', 4.7, 3.4, 0, 150, role='clerk'); K.mark('staff', 0, 0, 0, 0, top='#e9e4d8', legs='#3a4a5e', apron='#4a9bd0'); S.knit(K); P.wear(K, 0.05); P.tidy(K)
    K.cam('a', (0.2, 0.3, 1.6), (4.6, 9.0, 1.3), 17); K.cam('b', (-2.6, 11.4, 1.6), (8.6, 4.6, 1.0), 18); K.cam('c', (13.9, 9.9, 1.6), (4.0, 4.4, 1.1), 18); K.cam('d', (6.2, 3.6, 1.6), (8.8, 9.6, 1.35), 20); K.cam('w', (9.6, -1.2, 1.6), (7.6, 6.8, 1.1), 22)


def shell(K, T_, floor, sky, white, ceil, f, **_):
    L.shell(K, s, floor, sky, ceil, skirt=white, skirt_h=0.12, brow=sky); L.back_door(At(K, 0, DEEP), f, 14.75, white, white); [P.smoke(K, f, x, 6.2, H) for x in (-0.5, 6.6, 12.8)]; P.camera(K, f, 4.6, 5.0, H)


def scenery(K, hill, cloud, sun, r, pal, white, **_):      # painted boards stand off the wall over the shelves: two rows of hills, clouds; more clouds hang in the room
    def puff(A, w, z, b, d=0.03, mat=cloud): A.prism('cloud', 1, [(w * x, z + w * y) for x, y in P_], b - d, b, mat, 0.006)
    P_ = []      # its outline: five round heaps on a flat foot
    for x, y, q, a0, a1 in ((-0.36, 0.10, 0.12, 265, 120), (-0.16, 0.22, 0.17, 175, 60), (0.10, 0.25, 0.16, 135, 25), (0.33, 0.13, 0.14, 100, -90)): P_ += [(x + q * math.cos(math.radians(a0 + (a1 - a0) * i / 6)), y + q * math.sin(math.radians(a0 + (a1 - a0) * i / 6))) for i in range(7)]
    P_ = P_[::-1]
    for i in s['closed']:
        A, l = L.side(K, s, i)
        if l < 2.0: continue
        for j, (c, z, k, amp) in enumerate(((hill[0], 2.30, 1.1, 0.16), (hill[1], 2.10, 1.7, 0.12))): n = max(8, int(l / 0.35)); q = r.uniform(0, 6); top = [(-l / 2 + l * u / n, z + amp * math.sin(q + l * u / n * k) + 0.05 * math.sin(q + l * u / n * k * 2.7)) for u in range(n + 1)]; A.prism('hills', 1, [(-l / 2, TOP - 0.02), (l / 2, TOP - 0.02)] + top[::-1], -0.030 - 0.025 * j, -0.006 - 0.025 * j, c, 0)
        n = max(2, int(l / 2.9))
        for u in range(n): o = A.p((u + 0.5) * l / n - l / 2 + r.uniform(-0.3, 0.3), 0); puff(At(K, o.x, o.y, A.h), r.uniform(0.85, 1.25), 2.72 + 0.22 * (u % 2), -0.006)
    A = At(K, XL, 4.2, 90); n = 26; A.prism('sun', 1, [(0.30 * math.cos(L.TAU * i / n), 3.02 + 0.30 * math.sin(L.TAU * i / n)) for i in range(n)], -0.030, -0.006, sun, 0.004)
    c = P.own(K, 'sl_cloud', lambda A_: (puff(A_, 1.0, 0.0, 0.03, 0.06), [A_.pipe('line', [(x, 0, 0.30), (x, 0, 1.0)], 0.002, white, 3, 1) for x in (-0.2, 0.2)]))
    for x, y, h, k in ((0.0, 4.2, 20, 1.1), (3.9, 6.9, 340, 1.3), (8.3, 7.2, 15, 1.5), (11.4, 6.6, 350, 1.1), (6.6, 4.6, 30, 0.9), (12.6, 9.2, 5, 1.2)): K.put(c, x, y, H - 1.0 * k, h=h, s=k, solid=False)
    # the rainbow over the counter: six bands, each a flat arch
    A = At(K, 6.3, DEEP)
    for i, p in enumerate(pal):
        R1 = 1.95 - 0.145 * i; n = 30; E = [[(q * math.cos(math.pi * u / n), b, TOP + 0.02 + q * math.sin(math.pi * u / n) * 0.86) for u in range(n + 1)] for q, b in ((R1, -0.115), (R1 - 0.145, -0.115), (R1, -0.060), (R1 - 0.145, -0.060))]; N = n + 1
        A.mesh('rainbow', [v for e in E for v in e], [(u, u + 1, N + u + 1, N + u) for u in range(n)] + ([(2 * N + u, 2 * N + u + 1, u + 1, u) for u in range(n)] if i == 0 else []) + ([(N + u, N + u + 1, 3 * N + u + 1, 3 * N + u) for u in range(n)] if i == 5 else []), p, sharp=40)
    [puff(At(K, 6.3 + x, DEEP), w, TOP + 0.02, b) for x, w, b in ((-1.72, 0.95, -0.118), (1.72, 0.95, -0.118), (0.02, 2.05, -0.060))]      # (a cloud at either end, and one under it for the name)


def shelves(K, white, back, **_):      # along the left wall, the back and the right wall
    S.bay(K, 'sl_bay', BW, TOP, ZS, white, back, deep=DB, side=0.028, top=0.035, foot=0.10, toe=white, board=0.026)
    SOFT = [('eb_set_a', 0.395), ('eb_set_c', 0.395), ('eb_set_f', 0.395), ('eb_puzzles_b', 0.715), ('eb_set_i', 0.395), ('eb_games_b', 0.56), ('eb_set_e', 0.395), ('eb_puzzles_d', 0.715), ('eb_set_j', 0.395), ('eb_games_f', 0.56), ('eb_sets_c', 0.80), ('eb_set_g', 0.395)]; n = len(SOFT)
    def menu(side):
        def f(i, j):
            k = (i + side * 3) % 6
            if j == 3: return [T.PLUSH, T.ONE * 3, T.WOOD[2:] + T.ONE * 2, T.KIDS][(i + side) % 4]
            if k == 2 and j in (2, 4): return T.PLUSH
            if k == 4: return T.KIDS if j in (1, 2) else [SOFT[(i + j) % n]]
            return [SOFT[(i * 5 + side * 2 + (j + (j > 3)) // 2) % n]]
        return f
    up = (TOP, [('eb_sets_b', 0.80), ('eb_set_c', 0.395), ('eb_puzzles_a', 0.715), ('eb_set_f', 0.395), ('eb_sets_c', 0.80)], 0.34)
    T.wall_of(K, 'sl_bay', (XL, 1.02), 270, 4, BW, ZS, menu(0), 'L', DB, top=up, full=True, full_h=TOP - 0.04); T.wall_of(K, 'sl_bay', (XL, 7.70), 270, 3, BW, ZS, menu(4), 'Q', DB, top=up, full=True, full_h=TOP - 0.04); T.wall_of(K, 'sl_bay', (-2.75, DEEP), 0, 6, BW, ZS, menu(1), 'M', DB, top=up, full=True, full_h=TOP - 0.04); T.wall_of(K, 'sl_bay', (8.45, DEEP), 0, 4, BW, ZS, menu(2), 'N', DB, top=up, full=True, full_h=TOP - 0.04); T.wall_of(K, 'sl_bay', (XR, 5.45 + 4 * BW), 90, 4, BW, ZS, menu(3), 'R', DB, top=up, full=True, full_h=TOP - 0.04)


def front(K, pal, white, **_):      # beside the way in: the big bear on the right, small bikes on the left, a rocking horse behind each pane farther on
    fur, pale_, dark, red = K.mat('plush', tint='#b4794a'), K.mat('plush', tint='#ecd6b4'), K.paint('#1d1a18', 0.2, coat=0.6), K.mat('velvet', tint='#c8322e')
    def bear(A):      # it sits with its arms open, a red bow round its neck
        A.turn('body', [[0.0, 0.0], [0.24, 0.015], [0.32, 0.055], [0.37, 0.11], [0.40, 0.18], [0.415, 0.27], [0.412, 0.36], [0.395, 0.46], [0.368, 0.56], [0.33, 0.66], [0.285, 0.75], [0.23, 0.83], [0.14, 0.91], [0.0, 0.94]], 0, 0.02, 0, fur, 40, smooth=180); L.egg(A, 'belly', (0, -0.075, 0.38), (0.285, 0.340, 0.30), pale_, 40, 20, 8); L.egg(A, 'head', (0, -0.05, 1.09), (0.300, 0.265, 0.265), fur, 28, 14); L.egg(A, 'muzzle', (0, -0.275, 1.015), (0.135, 0.115, 0.100), pale_); L.egg(A, 'nose', (0, -0.385, 1.058), (0.046, 0.026, 0.032), dark, 14, 8)
        A.pipe('smile', [(-0.062, -0.372, 0.985), (-0.034, -0.388, 0.965), (0.0, -0.392, 0.985), (0.034, -0.388, 0.965), (0.062, -0.372, 0.985)], 0.0055, dark, 6, 3)
        for q in (-1, 1):
            L.egg(A, 'eye', (q * 0.112, -0.283, 1.145), (0.027, 0.020, 0.030), dark, 12, 7); L.egg(A, 'ear', (q * 0.215, -0.01, 1.315), (0.100, 0.052, 0.100), fur, 20, 10, 0, q * 25); L.egg(A, 'ear', (q * 0.213, -0.044, 1.312), (0.064, 0.030, 0.064), pale_, 16, 8, 0, q * 25)
            L.egg(A, 'arm', (q * 0.415, -0.175, 0.615), (0.118, 0.125, 0.290), fur, 20, 12, -52, q * -22); L.egg(A, 'paw', (q * 0.478, -0.392, 0.428), (0.070, 0.050, 0.074), pale_, 16, 8, 38, 0); L.egg(A, 'leg', (q * 0.285, -0.43, 0.165), (0.160, 0.370, 0.158), fur, 22, 12, 0, 0); L.egg(A, 'foot', (q * 0.300, -0.735, 0.215), (0.150, 0.085, 0.190), fur, 20, 10); L.egg(A, 'sole', (q * 0.300, -0.785, 0.205), (0.095, 0.045, 0.110), pale_, 18, 9); [L.egg(A, 'toe', (q * 0.300 + u, -0.800, 0.335 - 0.35 * abs(u)), (0.026, 0.022, 0.028), pale_, 10, 6) for u in (-0.075, 0.0, 0.075)]
            L.egg(A, 'bow', (q * 0.115, -0.275, 0.845), (0.105, 0.040, 0.066), red, 16, 8, 0, q * 72)
        L.egg(A, 'bow', (0, -0.300, 0.845), (0.036, 0.034, 0.040), red, 12, 7); A.turn('ribbon', [[0.232, 0.815], [0.252, 0.835], [0.248, 0.868], [0.205, 0.882]], 0, -0.005, 0, red, 30, smooth=180)
    K.put(P.own(K, 'sl_bear', bear, solid=[[-0.55, -0.80, 0.55, 0.42, 1.4]]), 2.50, 1.25, h=203)
    for x, y, h, c in ((-2.95, 0.42, 150, PAL[4]), (-2.35, 0.60, 168, PAL[0]), (-2.75, 0.92, 140, PAL[3])): K.put('eb_bike', x, y, 0, h=h, solid=False, tint=c, s=0.86)
    K.block(XL, 0.2, -2.0, 1.25, 0.6)
    for x, y, h in ((10.72, 8.55, 200), (12.95, 7.35, 150)): K.put('toy_horse', x, y, 0, h=h, s=1.05, solid=False); K.block(x - 0.25, y - 0.42, x + 0.25, y + 0.42, 0.7)
    SHOW = [T.WOOD[2], T.PLUSH[0], T.WOOD[1], T.PLUSH[2], T.ONE[2], T.PLUSH[1], T.WOOD[0], T.PLUSH[3], T.ONE[3], T.PLUSH[7]]      # and along the bent panes a low bench with one thing beside the other, all looking out
    for i in (1, 2, 3):
        A, l = L.side(K, s, i); a = l / 2 - 0.30; A.box('sill', -a, -0.60, 0.0, a, -0.20, 0.34, white, 0.006); A.block(-a, -0.60, a, -0.20, 0.6); n = max(2, round(2 * a / 1.4))
        for u in range(n): q = A.p(-a + 2 * a * (u + 0.5) / n, -0.40); T.heap(K, q.x, q.y, 0.34, 2 * a / n - 0.10, 0.34, T.turn(SHOW, i * 3 + u * 4), None, A.h, 1)


def theater(K, pal, white, pale, f, **_):      # a stage for hand puppets stands out from the left wall between the shelves, its curtain drawn; two low stools before it. (It is a closed box: a slanted plate of the hall behind the wall ends in it)
    cloth, gold, night, star = K.mat('velvet', tint='#c8322e'), K.paint('#f2bd3a', 0.4, coat=0.3), K.paint('#2f5fa8', 0.5, coat=0.2), K.paint('#f8e7a2', 0.5); red = K.paint('#d8473c', 0.45, coat=0.25)
    def five(x, z, r, k=0.42): return [(x + (r if i % 2 == 0 else r * k) * math.sin(L.TAU * i / 10), z + (r if i % 2 == 0 else r * k) * math.cos(L.TAU * i / 10)) for i in range(10)][::-1]
    def box(A):
        w, d, h = 0.71, 0.29, 1.62; A.box('body', -w, -d + 0.03, 0.05, w, d, h, red, 0.006); A.box('foot', -w + 0.03, -d + 0.05, 0, w - 0.03, d - 0.02, 0.05, white, 0); A.box('lid', -w - 0.02, -d, h, w + 0.02, d + 0.02, h + 0.03, gold, 0.006)
        for x in (-w + 0.045, w - 0.045): A.box('post', x - 0.045, -d - 0.02, 0.05, x + 0.045, -d + 0.03, h, gold, 0.005)
        A.box('ledge', -w - 0.02, -d - 0.13, 0.74, w + 0.02, -d + 0.03, 0.78, gold, 0.006)
        for i in range(5): x = -0.50 + 0.25 * i; A.prism('star', 1, five(x, 0.42 + 0.10 * (i % 2), 0.075), -d + 0.022, -d + 0.030, star, 0)
        # the curtain: two halves in deep folds, over it a valance in scallops
        for q in (-1, 1): n = 22; V = [(q * (0.004 + 0.615 * i / n), -d + 0.010 - 0.016 * math.cos(i * math.pi), z) for z in (0.78, 1.50) for i in range(n + 1)]; A.mesh('curtain', V, [(i, i + 1, n + 2 + i, n + 1 + i)[::q] for i in range(n)], cloth, smooth=True, sharp=80)
        for i in range(6): x = -0.52 + 0.208 * i; A.prism('scallop', 1, [(x - 0.104, 1.52), (x + 0.104, 1.52)] + [(x + 0.104 * math.cos(t), 1.42 - 0.075 * math.sin(t)) for t in (math.pi * u / 8 for u in range(9))], -d - 0.022, -d - 0.008, (cloth, gold)[i % 2], 0)
        A.prism('gable', 1, [(-w - 0.02, h + 0.03), (w + 0.02, h + 0.03)] + [((w + 0.02) * math.cos(t), h + 0.08 + 0.36 * math.sin(t)) for t in (math.pi * u / 18 for u in range(19))], -d - 0.01, -d + 0.03, night, 0.004); A.pipe('rim', [((w + 0.02) * math.cos(t), -d + 0.01, h + 0.08 + 0.36 * math.sin(t)) for t in (math.pi * u / 18 for u in range(19))], 0.018, gold, 8, 1); [A.prism('star', 1, five(x, z, r), -d - 0.018, -d - 0.010, star, 0) for x, z, r in ((0.0, h + 0.23, 0.115), (-0.36, h + 0.17, 0.06), (0.36, h + 0.17, 0.06))]
        for i in range(3): A.mesh('lozenge', [(w + 0.001, -0.02, 0.30 + 0.46 * i - 0.17), (w + 0.001, 0.11, 0.30 + 0.46 * i), (w + 0.001, -0.02, 0.30 + 0.46 * i + 0.17), (w + 0.001, -0.15, 0.30 + 0.46 * i)], [(0, 1, 2, 3)], gold)
        A.box('panel', -w + 0.40, d, 0.20, w - 0.06, d + 0.012, 1.46, night, 0.004); [A.prism('star', 1, five(0.17 + 0.26 * u, 0.55 + 0.30 * v, 0.06 + 0.03 * ((u + v) % 2)), d + 0.012, d + 0.018, star, 0) for u in (-1, 0, 1) for v in (0, 1, 2)]
    x, y = XL + 0.735, 7.355; K.put(P.own(K, 'sl_theater', box, solid=[[-0.73, -0.42, 0.73, 0.31, 1.7]]), x, y, h=180); [K.put(n, x + a, y - 0.355, 0.781, h=h, s=0.92, solid=False, tint=c) for n, a, h, c in (('plush_dino', -0.34, 170, '#6cae75'), ('plush_rabbit', 0.02, 184, '#f4eee6'), ('plush_bear', 0.36, 196, '#b9825a'))]


def play(K, rug, rim, pale, pal, sheet, white, **_):      # a round rug like a meadow, on it a low table with a train to push, stools like tree stumps, a tent with cushions in it
    x, y = 8.3, 6.6; K.turn('rug', [[0.0, 0.0], [1.72, 0.0], [1.72, 0.008], [1.70, 0.012], [0.0, 0.012]], x, y, 0, rim, 56); K.turn('rug', [[0.0, 0.0122], [1.56, 0.0122], [1.56, 0.0135], [0.0, 0.0135]], x, y, 0, rug, 56)
    def table(A):
        q = [(0.72 * math.cos(t) * (1 + 0.10 * math.cos(2 * t)), 0.48 * math.sin(t) * (1 + 0.10 * math.cos(2 * t))) for t in (L.TAU * i / 30 for i in range(30))]; A.prism('top', 2, q, 0.40, 0.44, pale, 0.006)
        [A.pipe('leg', [(a * 0.42, b * 0.24, 0.40), (a * 0.50, b * 0.30, 0.0)], 0.024, c, 9, 1) for (a, b), c in zip(((-1, -1), (1, -1), (1, 1), (-1, 1)), (pal[0], pal[4], pal[2], pal[3]))]
        n = 34; R = [(0.50 * math.cos(L.TAU * i / n) * (1 + 0.08 * math.cos(2 * L.TAU * i / n)), 0.29 * math.sin(L.TAU * i / n) * (1 - 0.10 * math.cos(2 * L.TAU * i / n)), 0.446) for i in range(n)]      # the track: a flat ring of wood with two grooves
        V = [(px * k, py * k, z) for k, z in ((0.90, 0.452), (1.10, 0.452)) for px, py, _z in R]; A.mesh('track', V, [(i, n + i, n + (i + 1) % n, (i + 1) % n) for i in range(n)], K.mat('wood_oak', tint='#c9975c')); [A.pipe('rail', [(px * k, py * k, 0.4535) for px, py, _z in R], 0.003, pale, 4, 1, cyclic=True) for k in (0.955, 1.045)]
    t = P.own(K, 'sl_table', table, solid=[[-0.70, -0.46, 0.70, 0.46, 0.45]]); K.put(t, x - 0.15, y + 0.1, h=200)
    for a, b, h in ((0.02, -0.24, 96), (-0.42, 0.26, 40)): K.put('toy_train', x + a, y + b, 0.456, h=h, solid=False)
    K.put('toy_blocks', x - 0.12, y + 0.12, 0.445, h=30, solid=False); K.put('toy_rings', x + 0.12, y + 0.16, 0.445, solid=False)
    st = P.own(K, 'sl_stool', lambda A: (A.turn('stump', [[0.0, 0.0], [0.150, 0.0], [0.140, 0.05], [0.135, 0.24], [0.142, 0.27], [0.0, 0.28]], 0, 0, 0, pale, 18), A.turn('pad', [[0.0, 0.28], [0.125, 0.28], [0.130, 0.30], [0.10, 0.325], [0.0, 0.33]], 0, 0, 0, pal[3], 18)), solid=[[-0.14, -0.14, 0.14, 0.14, 0.33]])
    for a, b in ((-1.10, 0.30), (0.75, 0.52), (0.62, -0.46), (-0.80, -0.62), (XL + 0.42 - x, 6.30 - y), (XL + 1.02 - x, 6.18 - y)): K.put(st, x + a, y + b, h=30 * a)
    def tent(A):      # four poles that cross at the top, cloth between them, open in front
        R, z1 = 0.72, 1.62; C = [(R * math.cos(math.radians(a)), R * math.sin(math.radians(a))) for a in (225, 315, 45, 135)]; [A.pipe('pole', [(cx, cy, 0.0), (-cx * 0.14, -cy * 0.14, z1 + 0.16)], 0.017, pale, 8, 1) for cx, cy in C]; top = [(cx * 0.05, cy * 0.05, z1 - 0.10) for cx, cy in C]; lo = [(cx * 0.985, cy * 0.985, 0.02) for cx, cy in C]
        for i in (1, 2, 3): a, b = i, (i + 1) % 4; A.mesh('cloth', [lo[a], lo[b], top[b], top[a]], [(0, 1, 2, 3), (3, 2, 1, 0)], sheet)
        for q, a, b in ((-1, 0, 1), (1, 1, 0)): p = lambda u, v: tuple((lo[a][k] + (lo[b][k] - lo[a][k]) * u) * (1 - v) + (top[a][k] + (top[b][k] - top[a][k]) * u) * v for k in range(3)); A.mesh('flap', [p(0, 0), p(0.16, 0), p(0.13, 0.42), p(0.5, 0.78), p(0.5, 1), p(0, 1)], [(0, 1, 2, 3, 4, 5), (5, 4, 3, 2, 1, 0)], sheet)
        for i in range(7): u = (i + 0.5) / 7; A.mesh('flag', [(lo[0][0] * 0.62 + (lo[1][0] - lo[0][0]) * 0.62 * u - 0.045, lo[0][1] * 0.655 - 0.02, 0.80), (lo[0][0] * 0.62 + (lo[1][0] - lo[0][0]) * 0.62 * u + 0.045, lo[0][1] * 0.655 - 0.02, 0.80), (lo[0][0] * 0.62 + (lo[1][0] - lo[0][0]) * 0.62 * u, lo[0][1] * 0.655 - 0.05, 0.70)], [(0, 2, 1), (0, 1, 2)], pal[i % 6])
        P.pillow(A, 'cushion', -0.42, -0.30, 0.01, 0.42, 0.42, 0.12, pal[4], 0.05, (0, 0, 0.02), (4, 4, 1)); P.pillow(A, 'cushion', -0.36, 0.10, 0.10, 0.02, 0.25, 0.40, pal[2], 0.04, (0, 0.02, 0), (3, 1, 3))
    K.put(P.own(K, 'sl_tent', tent, solid=[[-0.55, -0.55, 0.55, 0.55, 1.6]]), 11.75, 7.95, h=205, s=1.1); K.put('plush_rabbit', 11.95, 8.0, 0.13, h=205, s=1.1, solid=False, tint='#f4eee6')


def books(K, white, pal, back, **_):      # low stands on which books show their covers, on both sides
    def stand(A):
        [A.box('side', x0, -0.30, 0, x0 + 0.025, 0.30, 1.02, white, 0.004) for x0 in (-0.60, 0.575)]; A.box('foot', -0.575, -0.26, 0, 0.575, 0.26, 0.08, white, 0.003)
        for q in (-1, 1):
            for j in range(3): z, b = 0.12 + 0.30 * j, 0.25 - 0.075 * j; A.box('ledge', -0.575, *sorted((q * b, q * (b - 0.075)))[:1], z, 0.575, sorted((q * b, q * (b - 0.075)))[1], z + 0.016, white, 0.002); A.box('lip', -0.575, *sorted((q * b, q * (b + 0.010)))[:1], z, 0.575, sorted((q * b, q * (b + 0.010)))[1], z + 0.045, pal[(j * 2 + 1) % 6], 0.002); A.quad('rest', [(-0.575 * q, q * (b - 0.060), z), (0.575 * q, q * (b - 0.060), z), (0.575 * q, q * (b - 0.115), z + 0.27), (-0.575 * q, q * (b - 0.115), z + 0.27)][::-1], back); A.quad('rest', [(-0.575 * q, q * (b - 0.062), z), (0.575 * q, q * (b - 0.062), z), (0.575 * q, q * (b - 0.117), z + 0.27), (-0.575 * q, q * (b - 0.117), z + 0.27)], back)
    P.own(K, 'sl_books', stand, solid=[[-0.60, -0.30, 0.60, 0.30, 1.02]]); N = ('Good Night, Bear', 'Fox Finds a Hat', 'Ten Slow Snails', 'The Moon in the Pond'); C = ('g', 'h', 'j', 'g')
    for i, (x, y, h) in enumerate(((3.75, 4.35, 90), (3.75, 6.35, 90), (12.35, 10.25, 0))):
        K.put('sl_books', x, y, h=(h + 180) % 360)
        for v, g in enumerate((h, (h + 180) % 360)):
            R = S.Rack(K, 'B%d%d' % (i, v), 'shelf', *to(x, y, g, -0.36), g, 0.7, 1.1)
            for j in range(3):
                for u in range(6): k = (u + j + v) % 4; R.put('eb_book_' + C[k], *to(x, y, g, -(0.25 - 0.075 * j) + 0.040, -0.47 + u * 0.188), 0.138 + 0.30 * j, (g + 180) % 360, 'Picture book “%s”' % N[k], 18)
            R.done()


def stands(K, white, back, pal, **_):      # two low shelves one walks round, and steps full of soft animals
    IW, IZ = 2.30, (0.10, 0.42, 0.74); S.island(K, 'sl_island', IW, 1.04, IZ, white, back, deep=0.36, toe=white); SOFT = [[('eb_set_c', 0.395)], [('eb_puzzles_d', 0.715)], [('eb_set_f', 0.395)], [('eb_games_b', 0.56)], T.ONE * 4]
    for i, (x, y) in enumerate(((0.12, 4.75), (0.12, 8.15))):
        S.put_island(K, 'sl_island', x, y, 90, IW, IZ, SOFT, lambda q, j: 4 if j == 2 else (q * 2 + j + i) % 4, deep=0.36, rack='I%d' % i); T.heap(K, x, y, 1.04, IW - 0.2, 0.62, T.turn(T.PLUSH, i * 4) if i else [T.WOOD[2], T.WOOD[1], T.ONE[2], T.WOOD[2], T.WOOD[0], T.ONE[3]], 'H%d' % i, 90, 2)
    def steps(A):
        for j in range(4): R = 0.66 - j * 0.15; A.turn('step', [[0.0, j * 0.26], [R, j * 0.26], [R, (j + 1) * 0.26 - 0.008], [R - 0.008, (j + 1) * 0.26], [0.0, (j + 1) * 0.26]], 0, 0, 0, (white, pal[2], white, pal[4])[j], 34)
    P.own(K, 'sl_steps', steps, solid=[[-0.58, -0.58, 0.58, 0.58, 1.04]]); x, y = 3.75, 8.45; K.put('sl_steps', x, y); R = [S.Rack(K, 'S%d' % q, 'table', *to(x, y, h, -0.72), h, 0.8, 1.0, mid=(x, y)) for q, h in enumerate((90, 270))]; i = 0
    for j, n in enumerate((13, 10, 7, 3)):
        for u in range(n): a = 360 * (u + 0.5 * (j % 2)) / n; t = T.PLUSH[i % 15]; i += 1; R[int(a % 360 < 180)].put(t[0], *to(x, y, a, 0.585 - j * 0.15 if j < 3 else 0.10), (j + 1) * 0.26, a, *t[2:], s=0.9)
    [q.done() for q in R]


def counter(K, white, pale, black, pal, **_):      # under the rainbow, low at one end
    S.desk(K, 5.05, 10.25, 7.55, 10.85, 0, white, pale, black, tills=(6.6,), high=0.98); L.queue(K, 6.6, 9.75, 0, 1); A = At(K, 0, 10.25); [A.box('dot', 5.20 + 0.40 * i, -0.012, 0.42, 5.44 + 0.40 * i, 0, 0.66, pal[i], 0.006) for i in range(6)]
    B = At(K, 6.3, DEEP); B.pic('name', 0, 2.185, 1.50, 0.36, -0.092); S.bay(K, 'sl_low', 1.20, 0.98, (0.12, 0.55), white, white, deep=0.36, side=0.028, foot=0.10); [(K.put('sl_low', 5.1 + 1.2 * i, DEEP, h=180), [S.fill(K, (5.1 + 1.2 * i - 0.56, DEEP - 0.22), 0, z, 1.12, [('eb_set_c', 0.395), ('eb_set_f', 0.395)]) for z in (0.12, 0.55)]) for i in range(3)]


def lamps(K, white, lens, pearl, **_):
    z = H - 0.10; aim = lambda x, y: (min(max(x, XL + 0.4), XR - 0.4), y, 1.0)
    L.heads(K, [(XL + 1.75, 1.3, XL + 1.75, 11.0)], z, white, lens, lambda x, y: (XL + 0.35, y, 1.05), lm=4200, k=4200, deg=58, every=1.0, show=2); L.heads(K, [(-2.2, DEEP - 1.7, 13.6, DEEP - 1.7)], z, white, lens, lambda x, y: (x, DEEP - 0.35, 1.15), lm=4200, k=4200, deg=58, every=1.05, show=2); L.heads(K, [(XR - 1.75, 5.5, XR - 1.75, 10.6)], z, white, lens, lambda x, y: (XR - 0.35, y, 1.05), lm=4200, k=4200, deg=58, every=1.0, show=2); L.heads(K, [(2.0, 2.2, 2.0, 9.8)], z, white, lens, lambda x, y: (0.2 if int(y) % 2 else 3.8, y, 0.8), lm=3900, k=4200, deg=60, every=0.95, show=2)
    L.cans(K, [(x, y) for x, y in ((-1.7, 1.4), (1.3, 1.3), (4.4, 2.6), (5.7, 5.0), (5.7, 8.2), (8.3, 4.4), (8.3, 6.6), (8.3, 8.8), (10.8, 6.0), (10.8, 8.6), (13.2, 7.4), (0.1, 6.4), (6.3, 10.0))], H, lm=3500, k=4300)
