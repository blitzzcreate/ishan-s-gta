# A jeweler in a cut corner, after a photograph: cream plaster with stepped frames, slabs of pale limestone, raised fields in the ceiling with edges of bronze. Through the door one looks at a wall across the store with an opening like a gate in it; to its left a large relief of folded gold and cream, to its right a tall niche of amber light over reeded wood with the name and three white busts;
# before them cases of honey oak with a line of light under the glass, one of them long and round at its ends on small turned legs; bulbs on cords, a charcoal armchair on a pale rug, a plant. The two long sides are plain walls with one small show window each, whatever the plan says of them.
import math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent)); import parts as P, stores as ST, cases as C, fronts as S
from parts import At
ROOM, Q = C.begin('david_yurman', 12.4, 3.6, 37, [-0.75, 0.75], sides=[((4.90, 2.19), (4.26, 1.55), 2.75), ((-4.26, 1.55), (-4.90, 2.19), 2.75)]); H = ROOM['h']; LOOKS = [dict(id='cream', suits=['jeweler'], seat='#3d4046', wood='#4a3424', nameInk='#5a452c')]; Y = 8.1      # (Y: where the wall with the gate stands)
SIZES = dict(tablet_stand=(0.26, 0.2, 0.34), orchid=(0.3, 0.3, 0.6))
WINDOW = [(2.2, 3.1, 0.55, 2.75)]


def build(K):
    f = P.fixtures(K); P.ghosts(K, SIZES); m = C.mats(K, body=C.dye(K, 'wood_oak', '#dba873', rough=0.85), trim=K.paint('#a98b5a', 0.30, 1.0, name='bronze'), deck=C.dye(K, 'plush', '#f7f1e6'), slide=K.paint('#e9dfcd', 0.45, name='slide'), wall=K.paint('#e9dcc4', 0.66, name='plaster'), cream=K.paint('#f3ead8', 0.70, name='cream'), stone=C.dye(K, 'travertine', '#efe2cc', rough=0.6), joint=K.paint('#cdbd9f', 0.8, name='joint'), rug=C.dye(K, 'carpet', '#c9b3a4'), amber=K.paint('#e2ab66', 0.5, name='amber'), gray=C.dye(K, 'concrete_wall', '#8d877e'))
    ST.shell(K, Q['P'], m['stone'], m['wall'], m['cream'], Q['closed'], H, m['wall'], 0.12, slab=(0.9, 0.6), joint=m['joint'])
    for i in (1, len(Q['P']) - 1): L = C.side(K, Q, i).long; C.inner(K, Q, i, m['wall'], [(L - a1, L - a0, z0, z1) if i == 1 else (a0, a1, z0, z1) for a0, a1, z0, z1 in WINDOW], H, 0.0, m['wall'])
    ROOM_X = across(K, m, f); island(K, m); runs(K, m); window(K, m); second(K, m, f); over(K, m, f); marks(K); C.finish(K, 0.04, staff=('#161618', '#161618'))
    K.cam('a', (0.3, -5.4, 1.62), (0.1, 6.0, 1.45), 26); K.cam('b', (-4.6, 5.0, 1.62), (4.6, 7.2, 1.35), 21); K.cam('c', (4.6, 5.0, 1.62), (-5.0, 6.8, 1.25), 21); K.cam('d', (0.0, 9.0, 1.62), (-2.2, 12.4, 1.3), 20)


def step(A, a0, a1, z0, z1, mat, b=0.0, n=3, w=0.055, d=0.03, foot=False):      # a frame in steps round an opening or a field, each a little farther back than the last
    for i in range(n):
        u0, u1, v0, v1, b0 = a0 - w * (n - i), a1 + w * (n - i), z0 - (0 if foot else w * (n - i)), z1 + w * (n - i), b - d * (i + 1) / n * 1.0; A.box('step', u0, b0, v0, u0 + w, b, v1, mat, 0.002, 2); A.box('step', u1 - w, b0, v0, u1, b, v1, mat, 0.002, 2); A.box('step', u0 + w, b0, v1 - w, u1 - w, b, v1, mat, 0.002, 0)
        if not foot: A.box('step', u0 + w, b0, v0, u1 - w, b, v0 + w, mat, 0.002, 0)


def across(K, m, f):      # the wall with the gate, the relief and the niche of light
    x0, x1 = Y - 16.70, 14.96 - Y; A = At(K, 0, Y, 180); P.wall(A, 'gate', x0, x1, H, m['wall'], holes=[(-1.05, 1.05, 0.0, 2.95)], t=0.34); B = At(K, 0, Y + 0.34, 0); P.wall(B, 'gate', -x1, -x0, H, m['wall'], holes=[(-1.05, 1.05, 0.0, 2.95)], t=0.0); K.wall([(x0, Y + 0.17), (-1.05, Y + 0.17)]); K.wall([(1.05, Y + 0.17), (x1, Y + 0.17)]); step(A, -1.05, 1.05, 0.0, 2.95, m['cream'], foot=True); step(B, -1.05, 1.05, 0.0, 2.95, m['cream'], foot=True)
    relief(K, A, -5.55, -3.15, 1.35, 2.95, m); C.name(A, -4.35, 1.14, 0.9, 0.14, -0.012)
    n0, n1, z0, z1 = 2.35, 5.55, 0.96, 3.10; step(A, n0, n1, z0, z1, m['trim'], n=2, w=0.05, d=0.10); A.quad('glow', [(n0, -0.004, z0), (n1, -0.004, z0), (n1, -0.004, z1), (n0, -0.004, z1)], m['amber']); w = 0.046; N = int((n1 - n0) / w); [A.box('reed', n0 + (n1 - n0) * i / N + 0.006, -0.030, 2.02, n0 + (n1 - n0) * (i + 1) / N - 0.006, -0.004, 2.46, m['amber'], 0.006, 2) for i in range(N)]
    for i in range(4): A.box('ledge', n0 + 0.02 + 0.12 * i, -0.05 - 0.018 * i, 2.46 - 0.10 * i - 0.10, n0 + 0.10 + 0.12 * i, -0.004, 2.46 - 0.10 * i, m['amber'], 0.003, 0); A.box('ledge', n1 - 0.10 - 0.12 * i, -0.05 - 0.018 * i, 2.46 - 0.10 * i - 0.10, n1 - 0.02 - 0.12 * i, -0.004, 2.46 - 0.10 * i, m['amber'], 0.003, 0)
    A.lamp('panel', (n0 + n1) / 2, -0.10, z1 - 0.04, aim=((n0 + n1) / 2, 0.0, 1.9), lm=1500, k=2500, w=n1 - n0 - 0.2, d=0.03); A.box('led', n0 + 0.05, -0.09, z1 - 0.02, n1 - 0.05, -0.07, z1 - 0.005, K.glow('#ffcf90', 6), 0); C.name(A, (n0 + n1) / 2, 2.78, 2.1, 0.24, -0.02)
    C.niche(A, (n0 + n1) / 2, 1.55, 2.30, 0.80, m, m['trim'], K.paint('#f6f3ee', 0.5), b=-0.03, deep=0.30, wide=0.05, show=(['show_bust', 'show_bust_layers', 'show_bust_tear', 'show_bust_pearls'],), tint=C.SILVER, lm=110); return x0, x1


def relief(K, A, a0, a1, z0, z1, m):      # folded sheets of gold and cream laid over each other, as one folds paper: many three cornered fields at slightly different heights
    r = K.rnd; n, k = 9, 6; V, F, G = {}, [], []; w, h = (a1 - a0) / n, (z1 - z0) / k; C.framed(A, (a0 + a1) / 2, (z0 + z1) / 2, a1 - a0, z1 - z0, m, m['trim'], pic=m['wall'], deep=0.04, wide=0.02); pts = {(i, j): (a0 + w * i + (r.uniform(-0.32, 0.32) * w if 0 < i < n else 0), -0.012 - r.uniform(0, 0.055), z0 + h * j + (r.uniform(-0.32, 0.32) * h if 0 < j < k else 0)) for i in range(n + 1) for j in range(k + 1)}
    for i in range(n):
        for j in range(k):
            a, b, c, d = pts[i, j], pts[i + 1, j], pts[i + 1, j + 1], pts[i, j + 1]
            for t in (((a, b, c), (a, c, d)) if r.random() < 0.5 else ((a, b, d), (b, c, d))): (F if r.random() < 0.62 else G).append(t)
    for L, mat in ((F, K.paint('#e8d3a6', 0.42, 0.0, name='fold_cream')), (G, K.paint('#cfa765', 0.30, 1.0, name='fold_gold'))): A.mesh('fold', [p for t in L for p in t], [(3 * i, 3 * i + 1, 3 * i + 2) for i in range(len(L))], mat)
    A.lamp('spot', (a0 + a1) / 2, -1.4, H - 0.05, aim=((a0 + a1) / 2, 0, (z0 + z1) / 2), lm=1500, k=2900, deg=70, soft=0.9, r=0.04)


def island(K, m):      # the long case with round ends on small turned legs
    x, y, L, w, z = -2.72, 5.35, 3.2, 1.10, 0.98; A = At(K, x, y, 180); r = w / 2; N = 12; ring = lambda o: [(L / 2 - r + (r + o) * math.sin(math.pi * i / N), -(r + o) * math.cos(math.pi * i / N)) for i in range(N + 1)] + [(-L / 2 + r - (r + o) * math.sin(math.pi * i / N), (r + o) * math.cos(math.pi * i / N)) for i in range(N + 1)]
    def side(name, o, z0, z1, mat, out=1): R = ring(o); n = len(R); A.mesh(name, [(*p, z0) for p in R] + [(*p, z1) for p in R], [(i, (i + 1) % n, n + (i + 1) % n, n + i) if out > 0 else ((i + 1) % n, i, n + i, n + (i + 1) % n) for i in range(n)], mat, smooth=True)
    def flat(name, o, zz, mat, up=1): R = ring(o); A.mesh(name, [(*p, zz) for p in R], [tuple(range(len(R))) if up > 0 else tuple(reversed(range(len(R))))], mat)
    side('oak', 0.0, 0.26, 0.72, m['body']); flat('under', 0.0, 0.26, m['body'], -1); side('rim', 0.02, 0.72, 0.765, m['trim']); flat('deck', 0.02, 0.765, m['deck']); side('led', 0.021, 0.768, 0.776, m['led']); side('pane', 0.012, 0.765, z, m['glass']); flat('pane', 0.012, z, m['glass'])
    for a in (-1.12, -0.38, 0.38, 1.12):
        for b in (-0.36, 0.36): A.turn('leg', [[0.014, 0.0], [0.020, 0.12], [0.030, 0.26]], a, b, 0, m['body'], 10)
    for s, h in ((-1, 180), (1, 0)): B = A.at(0, 0, h); C.lay(B, [['show_bust_low', 'show_bracelet', 'show_ringline', 'show_cuffs', 'show_bust_low', 'show_bracelet', 'show_cones'], ['show_bangles', 'show_ringline', 'show_bust_low', 'show_box', 'show_bracelet', 'show_cuffs']][s > 0], -1.22, 1.22, -0.14, 0.766, C.SILVER); C.goods(B, 'I%d' % (s > 0), -0.62, 0.62, -0.40, 0.766, C.trinkets(3 + 2 * s, 5, 1.3), stand=1.0)
    A.lamp('panel', 0, -0.42, 0.93, aim=(0, 0.2, 0.77), lm=520, k=3300, w=2.6, d=0.014); A.lamp('panel', 0, 0.42, 0.93, aim=(0, -0.2, 0.77), lm=520, k=3300, w=2.6, d=0.014); A.block(-L / 2, -r, L / 2, r, z)


def base(A, a0, a1, m):      # the foot of the oak cases: it leans inward, a line of light under the glass
    A.box('glowline', a0 + 0.02, -0.006, 0.725, a1 - 0.02, 0.0, 0.737, m['led'], 0)


def runs(K, m):
    kw = dict(z=0.98, deep=0.60, glass=0.22, toe=0.08); A = At(K, 0, 6.05, 180); C.run(A, 2.0, 5.5, m, 'N', 1.17, 0, 1.4, C.SILVER, clerk_at=1.05, **kw); base(A, 2.0, 5.5, m)
    A = C.side(K, Q, len(Q['P']) - 1).at(0, -1.45); C.run(A, 5.1, 8.9, m, 'L', 1.27, 2, 1.0, C.GOLD, clerk_at=0.85, **kw); base(A, 5.1, 8.9, m); A = C.side(K, Q, 1).at(0, -1.45); C.run(A, 3.0, 5.7, m, 'R', 1.35, 4, 1.2, C.SILVER, clerk_at=0.85, **kw); base(A, 3.0, 5.7, m)
    T = At(K); [T.box('rug', x0, y0, 0.0, x1, y1, 0.012, m['rug'], 0.004) for x0, y0, x1, y1 in ((-5.0, 4.1, -0.9, 6.6), (1.5, 1.2, 3.6, 3.0))]; K.put('armchair', 2.75, 1.75, 0.012, 215); K.put('plant_rubber', 1.42, 6.75, h=30); C.column(K, -2.35, 1.75, 0.62, 0.50, H, m['gray'])


def window(K, m):      # behind each pane a gray box on thin black legs with a lit niche in it
    for x, n in ((-1.72, ['show_bust_tear', 'show_box']), (1.72, ['show_bust_layers', 'show_cones'])):
        A = At(K, x, 0.62, 180); g = K.paint('#a7a39b', 0.7, name='gray_box'); w, h, z0, d, k = 0.80, 0.84, 1.00, 0.46, 0.17; O = [(-w / 2, z0), (w / 2, z0), (w / 2, z0 + h), (-w / 2, z0 + h)]; I = [(-w / 2 + k, z0 + k), (w / 2 - k, z0 + k), (w / 2 - k, z0 + h - k), (-w / 2 + k, z0 + h - k)]; C.shrine(A, O, I, -d / 2, d / 2, g, g, m['amber'], g, m['glass']); A.quad('under', [(-w / 2, d / 2, z0), (w / 2, d / 2, z0), (w / 2, -d / 2, z0), (-w / 2, -d / 2, z0)], g); C.lay(A, n, -w / 2 + k + 0.01, w / 2 - k - 0.01, 0.04, z0 + k + 0.001, C.GOLD, gap=0.02); A.lamp('panel', 0, -0.10, z0 + h - k - 0.02, aim=(0, 0.08, z0 + k), lm=330, k=2700, w=0.3, d=0.03)
        [A.box('leg', a, b, 0, a + 0.022, b + 0.022, z0, m['black'], 0.003, 2) for a in (-0.31, -0.24, 0.218, 0.288) for b in (-0.17, 0.148)]; A.block(-w / 2, -d / 2, w / 2, d / 2, z0 + h)


def second(K, m, f):      # behind the gate: a smaller room with white cases, pictures, bulbs on cords
    A = At(K, 0, 10.6, 180); q = dict(m, body=m['white']); C.run(A, -2.2, 1.4, q, 'S', 1.2, 5, 1.6, C.GOLD, clerk_at=0.95, z=0.98, deep=0.58, glass=0.20, toe=0.06); A.box('glowline', -2.2, -0.006, 0.755, 1.4, 0.0, 0.765, m['led'], 0); B = C.side(K, Q, 3); at = lambda x: x - Q['P'][4][0]; mosaic(K, B, at(-0.55), 1.72, 1.7, 1.15, m); C.framed(B, at(-3.4), 1.6, 0.9, 1.25, m, m['trim'], pic='ad:bracelets', deep=0.03); [step(B, at(x) - 0.62, at(x) + 0.62, 0.95, 2.45, m['cream'], n=2) for x in (-3.4,)]
    for x, z in ((-1.75, 2.25), (-1.35, 2.42), (-0.95, 2.20)): K.pipe('cord', [(x, 9.7, z + 0.10), (x, 9.7, H)], 0.003, m['trim'], 5, res=1); T = At(K, x, 9.7); T.turn('cap', [[0.0, z + 0.12], [0.018, z + 0.12], [0.022, z + 0.03]][::-1], 0, 0, 0, m['trim'], 10); T.turn('bulb', [[0.0, z - 0.08], [0.03, z - 0.07], [0.045, z - 0.03], [0.03, z + 0.02], [0.018, z + 0.04]], 0, 0, 0, K.glow('#ffd8a0', 5), 14); K.lamp('bulb', x, 9.7, z - 0.03, lm=230, k=2500, r=0.045)
    D = C.side(K, Q, 2); C.framed(D, D.long - 1.6, 1.45, 0.86, 1.75, m, m['trim'], pic='mirror', deep=0.03); P.exit_sign(D, f, D.long - 4.0, 2.7); P.door(D, D.long - 4.45, D.long - 3.55, 2.25, m['wall'], m['trim'], frame=m['cream'], rows=((0.04, 0.97),))


def mosaic(K, A, a, c, w, h, m):      # a picture of small stones in green, sand and gold, like waves
    n, k = 26, 17; L = {}; cols = ('#5f8f83', '#8fb3a0', '#d9c79c', '#c99b52', '#3f6f6d')
    for i in range(n):
        for j in range(k): q = int((math.sin(i * 0.42 + math.sin(j * 0.5) * 1.6) + math.sin(j * 0.7 - i * 0.16)) * 1.25 + 2.5) % 5; x, z = a - w / 2 + w * i / n, c - h / 2 + h * j / k; L.setdefault(q, []).append([(x + 0.003, 0.0, z + 0.003), (x + w / n - 0.003, 0.0, z + 0.003), (x + w / n - 0.003, 0.0, z + h / k - 0.003), (x + 0.003, 0.0, z + h / k - 0.003)])
    C.framed(A, a, c, w, h, m, m['trim'], pic=m['cream'], deep=0.05, wide=0.03); B = A.at(0, -0.016); [B.mesh('stones', [p for t in T for p in t], [tuple(range(4 * i, 4 * i + 4)) for i in range(len(T))], K.paint(cols[q], 0.35, name='stones%d' % q)) for q, T in L.items()]; A.lamp('spot', a, -1.2, H - 0.05, aim=(a, 0, c), lm=1200, k=3000, deg=60, soft=0.9, r=0.04)


def tray(K, m, x0, y0, x1, y1, d=0.09):      # a field in the ceiling with an edge of bronze and light behind it
    T = At(K); w = 0.16; [T.box('tray', *q, m['trim'], 0.003) for q in ((x0, y0, H - d, x1, y0 + w, H), (x0, y1 - w, H - d, x1, y1, H), (x0, y0 + w, H - d, x0 + w, y1 - w, H), (x1 - w, y0 + w, H - d, x1, y1 - w, H))]; T.quad('field', [(x0 + w, y1 - w, H - 0.004), (x1 - w, y1 - w, H - 0.004), (x1 - w, y0 + w, H - 0.004), (x0 + w, y0 + w, H - 0.004)], K.glow('#fff0d8', 0.55)); K.lamp('panel', (x0 + x1) / 2, (y0 + y1) / 2, H - 0.02, lm=2600, k=3300, w=x1 - x0 - 0.4, d=y1 - y0 - 0.4)


def over(K, m, f):
    tray(K, m, -4.6, 4.3, -1.3, 6.4); tray(K, m, 2.1, 3.4, 5.4, 5.4); tray(K, m, -2.6, 9.3, 1.6, 11.5)
    C.cans(K, [(-1.2, 1.2), (1.2, 1.2), (0.0, 2.6), (-2.6, 3.2), (1.6, 2.4), (0.0, 4.4), (0.2, 6.6), (-3.0, 7.2), (-5.4, 7.2), (3.0, 6.4), (4.2, 6.4), (5.4, 6.4), (-5.9, 4.4), (-4.3, 2.6), (3.9, 2.4), (5.6, 4.0), (-0.6, 10.9), (0.9, 10.9), (-1.8, 10.9)], H, m, 900, 3100, 66); [P.sprinkler(K, f, x, y, H) for x, y in ((0.0, 3.4), (-5.8, 5.6), (4.6, 7.2), (-3.4, 9.6))]; P.camera(K, f, 1.9, 0.6, H); P.smoke(K, f, 0.4, 5.6, H)


def marks(K):
    C.ways(K, [(0, 0), (0, 1.6), (-0.3, 3.6), (-0.3, 6.6), (0, 7.4), (0, 9.3), (-0.6, 9.9)], [(-0.3, 3.6), (-2.7, 4.1), (-4.7, 4.4), (-5.0, 5.4), (-4.4, 6.8), (-1.6, 6.8), (-0.3, 6.6)], [(0, 1.6), (0.75, 3.4), (1.6, 4.9), (3.4, 5.0), (3.9, 3.9)]); C.staff_way(K, [(1.7, 7.3), (6.0, 7.3)], [C.side(K, Q, len(Q['P']) - 1).xy(a, -0.42) for a in (4.9, 8.9)], [(1.9, 11.75), (-3.4, 11.75)]); C.pay(K, At(K, 0, 6.05, 180), 2.55, 0.98, 1.05); C.clerk(K, 1.35, 1.1, 215)
    for x, y, h in ((-2.4, 4.3, 0), (4.1, 5.2, 0), (-0.9, 9.9, 0)): K.mark('idle', x, y, 0, h, role='stand')
