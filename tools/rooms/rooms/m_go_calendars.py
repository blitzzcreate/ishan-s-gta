# The store for calendars, toys and games at the odd corner of the lower floor, after a photograph of it: black doors in a white front that turns twice; inside it is put up for a season. Pale tile, a ceiling of white panels with flat lamps let in, black steel shelves and black wire walls, and everything on them is loud:
# rows and rows of calendars showing their pictures, games in towers, puzzles by the hundred, and right by the doors a wall of soft animals from the floor to over one's head.
import math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent)); import dining as D, parts as P, stores as S, toys as T
from dining import to

DEEP, H = 16.0, 3.8; Q = S.store('go_calendars', DEEP, door=(-0.95, 0.95)); O = Q['P']; X0, X1 = O[0][0], max(p[0] for p in O)
ROOM = dict(w=Q['w'], d=DEEP, h=H, seed=97, front=Q['front'], panes=[], outline=O)
LOOKS = [dict(id='season', suits=['toys'], art1='ad_bricks', letters=0, nameInk='#ffffff', st_words=dict(art='st_words', text=''), word=dict(ink='#ffffff', face='round', size=0.66, up=False))]
BW, ZS = 1.22, (0.14, 0.52, 0.90, 1.28, 1.66)


def build(K):
    f = P.fixtures(K); m = dict(floor=K.mat('tile_gray', tint='#efe9df', size=1.2, rough=1.0), wall=K.mat('plaster_smooth', tint='#f2ede2'), ceil=K.mat('ceiling_tile'), black=K.paint('#1c1c1f', 0.45, 0.2, name='black'), back=K.paint('#2a2a2e', 0.6), white=K.paint('#f3f1ec', 0.5), wire=K.paint('#18181b', 0.4, 0.4), red=K.paint('#c8262c', 0.45), lit=K.glow('#fffaf0', 2.4), metal=K.paint('#cfd0d2', 0.3, 0.8), pale=K.mat('wood_oak', tint='#d9b283', rough=1.0))
    S.shell(K, O, m['floor'], m['wall'], m['ceil'], Q['closed'], H=H, skirt=m['black'], skirt_h=0.10, over=3.3); walls(K, m); rows(K, m); bins(K, m); desk(K, m); overhead(K, m, f); marks(K); S.knit(K); P.wear(K, 0.07); P.tidy(K)
    K.cam('a', (0.0, -5.0, 1.62), (0.6, 8.0, 1.5), 25); K.cam('b', (-0.6, 1.4, 1.58), (-4.8, 6.0, 1.3), 22); K.cam('c', (1.4, 4.4, 1.58), (9.0, 11.0, 1.2), 21); K.cam('d', (3.0, 9.8, 1.5), (3.4, 11.4, 1.1), 26); K.cam('e', (11.6, 14.4, 1.62), (0.0, 3.0, 1.2), 22)


def grid(K, m, name, w, h):      # a wall of black wire on two feet
    def f(K): [K.pipe('frame', q, 0.010, m['wire'], 6, res=1) for q in ([(-w / 2, 0, 0.1), (-w / 2, 0, h)], [(w / 2, 0, 0.1), (w / 2, 0, h)], [(-w / 2, 0, h), (w / 2, 0, h)], [(-w / 2, 0, 0.1), (w / 2, 0, 0.1)])]; D.strand(K, 'wires', [([(-w / 2 + i * 0.076, 0, 0.1), (-w / 2 + i * 0.076, 0, h)], False) for i in range(1, round(w / 0.076))] + [([(-w / 2, 0, 0.1 + i * 0.076), (w / 2, 0, 0.1 + i * 0.076)], False) for i in range(1, round((h - 0.1) / 0.076))], 0.0022, m['wire'])
    K.own(name, f)


def walls(K, m):      # black shelves along the walls: calendars, games, puzzles, each under its red board
    S.bay(K, 'go_bay', BW, 2.15, ZS, m['black'], m['back'], deep=0.40, side=0.022, top=0.03, foot=0.12, toe=m['black'], board=0.022)
    def run(a, h, n, menu, id, words): T.wall_of(K, 'go_bay', a, h, n, BW, ZS, menu, id, 0.40, lm=0, full=T.BOXES, full_h=2.12); L = n * BW; p, q = to(a[0], a[1], h, 0, 0), to(a[0], a[1], h, -0.42, L); K.box('board', min(p[0], q[0]), min(p[1], q[1]), 2.16, max(p[0], q[0]), max(p[1], q[1]), 2.56, m['red'], 0.004); [S.heading(K, w, *to(a[0], a[1], h, 0, L * (i + 0.5) / len(words)), h, 2.20, 0.32, out=0.4235) for i, w in enumerate(words)]
    run((X0, 3.9), 270, 9, lambda i, j: T.BOXES if j != 3 else T.ONE * 3, 'L', ['Games & puzzles', 'Games & puzzles']); run((X0 + 0.45, DEEP), 0, 13, lambda i, j: T.CALENDARS if i > 5 else (T.BOXES if j < 2 else T.PLUSH) if i < 3 else T.BOXES, 'B', ['Kids', 'Games & puzzles', 'Calendars']); run((X1, 14.9), 90, 6, lambda i, j: T.CALENDARS, 'R', ['Calendars'])


def rows(K, m):      # double racks across the room, calendars leaning on them in four rows on both sides
    grid(K, m, 'go_grid', 2.72, 1.62)
    def rack(K):
        w = 2.72; [K.box('foot', x - 0.02, -0.34, 0, x + 0.02, 0.34, 0.05, m['black'], 0.004) for x in (-w / 2 + 0.02, 0, w / 2 - 0.02)]
        for s in (-1, 1): [D.plank(K, 'ledge', -w / 2, min(s * 0.03, s * 0.13), z - 0.012, w / 2, max(s * 0.03, s * 0.13), z, m['black'], 0.002, axis=0) for z in (0.22, 0.56, 0.90, 1.24)]
    K.own('go_rack', rack, solid=[[-1.36, -0.34, 1.36, 0.34, 1.62]])
    for i, (x, y) in enumerate(((-1.6, 5.25), (2.35, 5.25), (6.2, 5.35), (-1.6, 7.4), (2.35, 7.4), (6.2, 7.4), (10.0, 7.4), (-1.6, 9.55), (6.2, 9.55), (10.0, 9.55), (-1.6, 11.7), (2.35, 11.7), (6.2, 11.7))):
        K.put('go_rack', x, y); K.put('go_grid', x, y, solid=False)
        for s, h in enumerate((0, 180)):
            R = S.Rack(K, 'K%d%d' % (i, s), 'shelf', *to(x, y, h, -0.36), h, 1.0, 2.6)
            for j, z in enumerate((0.22, 0.56, 0.90, 1.24)): S.fill(K, to(x, y, h, -0.085, -1.33), h, z, 2.70, T.turn(T.CALENDARS, i + s * 2 + j)); j == 2 and [R.put('eb_calendar_' + 'abcd'[(i + q) % 4], *to(x, y, h, -0.135, -0.9 + q * 0.6), z, (h + 180) % 360, ('Wall calendar “Mountains”', 'Wall calendar “Cats”', 'Wall calendar “Gardens”', 'Wall calendar “Trains”')[(i + q) % 4], 17) for q in range(4)]
            R.done()


def bins(K, m):      # soft animals: shelves of wire full of them behind the doors, a round bin, and games in towers on low tables
    for i, (x, y, h, both) in enumerate(((0.0, 2.75, 0, 1), (-3.30, 1.75, 270, 0), (3.05, 1.80, 90, 0), (-2.55, 3.30, 0, 1), (2.75, 3.55, 0, 1))):      # one looks at these through the doors: towers of soft animals, not into the room
        w = 1.9; a = [to(x, y, h, f_, r) for f_ in (-0.25, 0.25) for r in (-w / 2, w / 2)]; [K.pipe('post', [(*p, 0), (*p, 1.98)], 0.011, m['wire'], 6, res=1) for p in a]; xs, ys = [p[0] for p in a], [p[1] for p in a]; K.block(min(xs), min(ys), max(xs), max(ys), 1.98); K.box('head', min(xs), min(ys), 1.95, max(xs), max(ys), 1.98, m['black'])
        for j, z in enumerate((0.14, 0.52, 0.90, 1.28, 1.66)):
            K.box('shelf', min(xs), min(ys), z - 0.006, max(xs), max(ys), z, m['wire'])
            if i in (3, 4) and j < 2: [T.packed(K, to(x, y, g, -0.14, -w / 2 + 0.03), g, z, w - 0.06, 0.34, T.GAMES if i == 3 else T.SETS, i + j) for g in (0, 180)]
            else: [T.heap(K, *to(x, y, (h + s) % 360, -0.12 if both else 0.0), z, w, 0.24 if both else 0.46, T.turn(T.PLUSH, i * 5 + j * 4 + s // 90), 'P%d%d%d' % (i, j, s // 180) if j in (2, 3) else None, (h + s) % 360, 1 if both else 2) for s in ((0, 180) if both else (0,))]
    K.turn('bin', [[0.46, 0.0], [0.47, 0.01], [0.50, 0.70], [0.485, 0.70], [0.455, 0.03], [0.001, 0.03]], 2.35, 9.55, 0, m['red'], 36); K.turn('bin_full', [[0.001, 0.50], [0.30, 0.49], [0.48, 0.46], [0.48, 0.44], [0.001, 0.44]], 2.35, 9.55, 0, K.paint('#c9a98a', 0.9), 28); K.block(1.9, 9.1, 2.8, 10.0, 0.8); r = K.rnd; [K.put(t[0], 2.35 + 0.33 * math.cos(q * 2.4) * (0.4 + 0.6 * r.random()), 9.55 + 0.33 * math.sin(q * 2.4) * (0.4 + 0.6 * r.random()), 0.50 + 0.16 * (q % 3) * 0.6, h=r.uniform(0, 360), solid=False, tint=t[4]) for q, t in enumerate(T.PLUSH[:11])]
    def t(K, w=1.5, d=0.8, h=0.52): K.box('top', -w / 2, -d / 2, h - 0.03, w / 2, d / 2, h, m['pale'], 0.004); [K.box('leg', x - 0.02, y - 0.02, 0, x + 0.02, y + 0.02, h - 0.03, m['black'], 0.002, 1) for x in (-w / 2 + 0.04, w / 2 - 0.04) for y in (-d / 2 + 0.04, d / 2 - 0.04)]
    K.own('go_table', t, solid=[[-0.75, -0.4, 0.75, 0.4, 0.52]])
    for i, (x, y) in enumerate(((6.1, 3.75), (0.95, 9.5), (3.9, 9.6))):
        K.put('go_table', x, y, h=180 + 5 * i); [K.put('eb_pile_' + 'abcd'[(q + i) % 4], x - 0.54 + q * 0.36, y + (0.16 if q % 2 else -0.18), 0.52, h=176 + 3 * q, solid=False) for q in range(4)]


def desk(K, m):      # an island by the slanted doors: a counter on all sides, a till at two of them
    x0, x1, y0, y1 = 9.3, 12.1, 13.0, 13.62; S.desk(K, x0, y0, x1, y1, 0, m['white'], m['black'], m['black'], tills=(10.0, 11.4), high=0.98); K.box('stripe', x0 - 0.001, y0 - 0.003, 0.62, x1 + 0.001, y0, 0.74, m['red']); T.heap(K, 10.7, 13.12, 0.98, 0.7, 0.2, T.ONE[:2], None, 0, 1)


def overhead(K, m, f):      # flat lamps let into the ceiling in a loose grid
    for y in (1.8, 4.2, 6.6, 9.0, 11.4, 13.8):
        for x in (-3.0, 0.6, 4.2, 7.8, 11.4):
            if x > O[1][0] - 0.9 + max(0.0, y) * 1.0: continue
            K.box('lamp', x - 0.60, y - 0.30, H - 0.006, x + 0.60, y + 0.30, H + 0.02, m['lit']); [K.box('lamp_rim', x + a, y + b, H - 0.009, x + c, y + d, H + 0.001, m['white']) for a, b, c, d in ((-0.63, -0.33, 0.63, -0.30), (-0.63, 0.30, 0.63, 0.33), (-0.63, -0.30, -0.60, 0.30), (0.60, -0.30, 0.63, 0.30))]; K.lamp('panel', x, y, H - 0.015, lm=5000, k=3850, w=1.15, d=0.55)
    lens = K.glow('#fff0da', 12); P.track(K, (-2.2, 1.0), (-2.2, 9.0), H - 0.03, [((i + 0.5) / 6, (X0 + 0.3, 1.8 + i * 1.35, 1.3), 0.9, 44) for i in range(6)], m['white'], lens, lm=1300, k=3500, deg=44); [P.sprinkler(K, f, x, y, H) for x, y in ((-1.2, 3.2), (2.4, 7.8), (6.0, 10.2), (9.6, 12.6), (-1.2, 12.6))]; P.camera(K, f, 12.6, 12.0, H); P.exit_sign(P.At(K, 11.9, DEEP, 180), f, 0, 2.9)


def marks(K):
    K.mark('staff', 0, 0, 0, 0, top='#c8262c', legs='#2b2d33')
    W_ = S.way(K); X, Y = (-3.65, 0.40, 4.28, 8.10), (4.35, 6.32, 8.45, 10.62, 13.0); W_((0, 0), (0, 1.55)); W_((0, 1.55), (-1.35, 1.75), (-1.30, 2.6), (0.40, 4.35)); W_((0, 1.55), (1.40, 1.75), (1.40, 2.7), (0.40, 4.35)); W_((-1.30, 2.6), (-3.65, 2.75), (-3.65, 4.35)); W_((1.40, 2.7), (4.28, 2.75), (4.28, 4.35)); [W_(*[(x, y) for y in Y]) for x in X[:3]]; W_(*[(8.10, y) for y in Y[1:]]); [W_(*[(x, y) for x in X[: 3 if y < 5 else 4]]) for y in Y]; W_((8.10, 6.32), (10.0, 6.3), (12.0, 8.0), (12.2, 10.6), (10.0, 10.8), (8.10, 10.62)); W_((8.10, 8.45), (12.0, 8.45)); W_((10.0, 10.8), (10.0, 12.2)); W_((9.0, 14.1), (12.3, 14.1), staff=1)
    for x, y, h in ((-4.0, 5.6, 270), (-4.0, 9.8, 270), (2.3, 6.4, 180), (6.2, 8.4, 180), (-1.6, 13.0, 0), (4.0, 14.9, 0), (12.3, 9.2, 90), (-1.7, 6.4, 0), (1.55, 2.3, 90), (-1.2, 2.3, 90)): K.mark('idle', x, y, 0, h, role='browse')
    K.mark('idle', 10.0, 11.6, 0, 0, role='queue', n=1); K.mark('idle', 10.05, 10.9, 0, 0, role='queue', n=2); K.mark('stand', 0.5, 8.3, 0, 200, role='clerk')
