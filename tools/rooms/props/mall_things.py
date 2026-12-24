# mall_things.py [names]: goods for the stores in the mall: books, boxes of toys and games, things built of small bricks, figures, phones, tablets, computers, cartons. What is printed on them lies on the sheets of printed.py, which the page paints itself.
# Most of them are drawn with one sheet and nothing else: the sides of a box take the color that its front has at the edge, the pages of a book a pale corner of another cover. So a whole row of different things is drawn at once.
# All have their origin on the shelf or table, in the middle, their front toward -y. ROWS says how wide each is, for stores.fill()
import sys, math
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parent)); sys.path.insert(0, str(HERE)); import printed
CELL = {s: printed.cells(s) for s in printed.SHEETS}; TAU = 2 * math.pi


class Paper:      # a thing out of printed sides: quads, each with its piece of one sheet
    def __init__(P, K, sheet, rough=0.42, glow=0): P.K, P.C, P.m, P.V, P.F, P.U = K, CELL[sheet], printed.slot(K, sheet, rough, glow), [], [], []
    def quad(P, a, b, c, d, uv): i = len(P.V); P.V += [a, b, c, d]; P.F.append((i, i + 1, i + 2, i + 3)); u0, v0, u1, v1 = uv; P.U += [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]      # a, b, c, d: lower left, lower right, upper right, upper left as one looks at it
    def edge(P, uv, k): u0, v0, u1, v1 = uv; w, h = u1 - u0, v1 - v0; return dict(l=(u0 + w * 0.01, v0 + h * 0.1, u0 + w * 0.03, v1 - h * 0.1), r=(u1 - w * 0.03, v0 + h * 0.1, u1 - w * 0.01, v1 - h * 0.1), t=(u0 + w * 0.1, v1 - h * 0.03, u1 - w * 0.1, v1 - h * 0.01), b=(u0 + w * 0.1, v0 + h * 0.01, u1 - w * 0.1, v0 + h * 0.03))[k]      # the color a picture has at one of its edges
    def box(P, x, y, z, w, d, h, uv, turn=0.0, lean=0.0, back=False, side=None, top=None, low=False):      # x, y, z: the middle of its lower front edge; its front shows uv; turn: degrees; lean: how far (m) its top lies back
        c, s = math.cos(math.radians(turn)), math.sin(math.radians(turn)); at = lambda a, b, e: (x + a * c - (b + lean * e / h) * s, y + a * s + (b + lean * e / h) * c, z + e); a = w / 2; l, r, t = side or P.edge(uv, 'l'), side or P.edge(uv, 'r'), top or P.edge(uv, 't')
        P.quad(at(-a, 0, 0), at(a, 0, 0), at(a, 0, h), at(-a, 0, h), uv); P.quad(at(a, 0, 0), at(a, d, 0), at(a, d, h), at(a, 0, h), r); P.quad(at(-a, d, 0), at(-a, 0, 0), at(-a, 0, h), at(-a, d, h), l); P.quad(at(-a, 0, h), at(a, 0, h), at(a, d, h), at(-a, d, h), t)
        if back: P.quad(at(a, d, 0), at(-a, d, 0), at(-a, d, h), at(a, d, h), P.edge(uv, 'b'))
        if low: P.quad(at(-a, d, 0), at(a, d, 0), at(a, 0, 0), at(-a, 0, 0), P.edge(uv, 'b'))
    def lying(P, x, y, z, w, d, h, uv, turn=0.0, front=None, side=None):      # the same lying on its back: what is printed looks up, its foot toward -y
        c, s = math.cos(math.radians(turn)), math.sin(math.radians(turn)); at = lambda a, b, e: (x + a * c - b * s, y + a * s + b * c, z + e); a, b = w / 2, d / 2
        P.quad(at(-a, -b, h), at(a, -b, h), at(a, b, h), at(-a, b, h), uv); P.quad(at(-a, -b, 0), at(a, -b, 0), at(a, -b, h), at(-a, -b, h), front or P.edge(uv, 'b')); P.quad(at(a, -b, 0), at(a, b, 0), at(a, b, h), at(a, -b, h), side or P.edge(uv, 'r')); P.quad(at(-a, b, 0), at(-a, -b, 0), at(-a, -b, h), at(-a, b, h), side or P.edge(uv, 'l')); P.quad(at(a, b, 0), at(-a, b, 0), at(-a, b, h), at(a, b, h), P.edge(uv, 't'))
    def done(P, name='paper'):
        o = P.K.add(name, P.V, P.F, P.m, uv=False); u = o.data.uv_layers.new(name='uv')
        for i, l in enumerate(o.data.loops): u.data[i].uv = P.U[l.vertex_index]
        return o


# ------------------------------------------------------------------------- books
PAGES = 22      # (the pale cover whose lower corner is the color of paper)
def paper(P): u0, v0, u1, v1 = P.C['cover'][PAGES]; w, h = u1 - u0, v1 - v0; return (u0 + w * 0.12, v0 + h * 0.10, u0 + w * 0.2, v0 + h * 0.14)
def bound(P, x, y, z, w, t, h, uv, turn=0.0, lean=0.0):      # a book that shows its cover: boards that stand out a little over the block of pages. (x, y, z: the middle of its lower front edge)
    pg = paper(P); e = 0.003; b = 0.0022; P.box(x, y, z, w, b, h, uv, turn, lean, back=False); c, s = math.cos(math.radians(turn)), math.sin(math.radians(turn))
    q = lambda f, o=0.0: (x - (b + f) * s + o * c, y + (b + f) * c + o * s); P.box(*q(0, -e / 2), z + e, w - e, t - 2 * b, h - 2 * e, pg, turn, lean * (h - 2 * e) / h, side=pg, top=pg); P.box(*q(t - 2 * b), z, w, b, h, P.edge(uv, 'l'), turn, lean, back=True)
def book(K, i): P = Paper(K, 'st_covers', 0.36); bound(P, 0, -0.014, 0, 0.152, 0.028, 0.228, P.C['cover'][i]); P.done()
def faces(K, L):      # five books that show their covers, two or three deep, leaning against the back of the shelf
    P = Paper(K, 'st_covers', 0.36); n = len(L)
    for i, c in enumerate(L):
        uv = P.C['cover'][c]; x = (i - (n - 1) / 2) * 0.172 + 0.004 * math.sin(i * 5.1 + c); w = 0.150 + 0.006 * math.sin(c * 2.3); h = 0.222 + 0.012 * math.sin(c * 3.7); bound(P, x, -0.030 + 0.004 * math.sin(c), 0, w, 0.024, h, uv, 1.6 * math.sin(c * 1.9), 0.030)
        if (c + i) % 3: P.box(x + 0.004, 0.000, 0, w, 0.030, h - 0.002, uv, 0.8, 0.030, side=paper(P), top=paper(P))
    P.done()
def spines(K, row, i0, w=0.43, thin=1.0, high=(0.19, 0.25), seed=1):      # a foot and a half of books standing, their backs to the front, no two of one height
    import random; r = random.Random(seed * 71 + i0); P = Paper(K, 'st_spines', 0.5); P2 = CELL['st_spines']['spine']; x, i = -w / 2, i0; hs = r.uniform(*high)
    while True:
        t = r.uniform(0.018, 0.040) * thin; h = r.uniform(*high) if row != 1 else hs; deep = 0.13 + 0.03 * r.random()
        if x + t > w / 2: break
        uv = P2[row * 64 + i % 64]; pale = (P2[3][0] + 0.004, P2[3][1] + 0.02, P2[3][2] - 0.004, P2[3][1] + 0.03); y = -0.075 + (0.012 * r.random() if row != 1 else 0); P.box(x + t / 2, y, 0, t - 0.0008, deep, h, uv, top=pale); x += t; i += 1
    P.done()
def stack(K, i, n=5, turn=1.0):      # some of the same book lying on each other, none quite straight
    P = Paper(K, 'st_covers', 0.36); uv = P.C['cover'][i]; z = 0; pg = paper(P); w, d, t = 0.152, 0.228, 0.027
    for k in range(n):
        a = turn * (2.6 * math.sin(i * 1.7 + k * 2.1)); x, y = 0.004 * math.sin(k * 3.1 + i), 0.004 * math.cos(k * 2.3 + i); P.lying(x, y, z, w - 0.004, d - 0.006, t - 0.004, uv, a, front=pg, side=pg); P.lying(x, y, z + t - 0.004, w, d, 0.0022, uv, a)
        P.lying(x - w / 2 * math.cos(math.radians(a)) + 0.001, y - w / 2 * math.sin(math.radians(a)), z, 0.003, d, t - 0.002, P.edge(uv, 'l'), a); z += t
    P.done()


# ------------------------------------------------------------------------- boxes
def boxes(K, kind, L, w, h, d, gap=0.012, deep=1, high=1, lean=0.0):      # boxes side by side that show their fronts; high: how many stand on each other, deep: how many behind each other
    P = Paper(K, 'st_boxes', 0.40); n = len(L); a = (w + gap)
    for i, c in enumerate(L):
        for j in range(high):
            x = (i - (n - 1) / 2) * a + 0.003 * math.sin(c * 3 + j * 5); y = -d / 2 + 0.004 * math.cos(c * 5 + j * 3); P.box(x, y, j * h, w, d * deep, h, P.C[kind][c % len(P.C[kind])], 0.7 * math.sin(c * 7 + j), lean, back=True, low=j > 0)
    P.done()
def flat(K, kind, L, w, d, h):      # boxes lying on each other: the topmost shows what it is, the others their colored sides
    P = Paper(K, 'st_boxes', 0.40); z = 0
    for j, c in enumerate(L): uv = P.C[kind][c]; u0, v0, u1, v1 = uv; P.lying(0.006 * math.sin(j * 2.3), 0.006 * math.cos(j * 3.1), z, w, d, h, uv, 2.2 * math.sin(j * 1.9 + c), front=(u0, v0, u1, v0 + (v1 - v0) * 0.19) if kind == 'puzzle' else None); z += h
    P.done()
def cartons(K, L, w=0.092, h=0.158, d=0.022, gap=0.010, deep=3):      # cartons of small things, hanging or standing three deep
    P = Paper(K, 'st_cartons', 0.38); n = len(L)
    for i, c in enumerate(L):
        for j in range(deep): P.box((i - (n - 1) / 2) * (w + gap) + 0.002 * math.sin(c + j * 4), -0.045 + j * 0.030, 0, w, d, h, P.C['carton'][c], 0.8 * math.sin(c * 3 + j * 2), back=j == deep - 1)
    P.done()
def prints(K, L, w, h, d=0.004, gap=0.02, lean=0.05, deep=2, sheet='st_prints', kind='print'):      # calendars or cards that show their pictures
    P = Paper(K, sheet, 0.45); n = len(L)
    for i, c in enumerate(L):
        for j in range(deep): P.box((i - (n - 1) / 2) * (w + gap) + 0.002 * math.sin(c + j * 4), -0.03 + j * 0.014, 0, w, d, h, P.C[kind][c], 0.6 * math.sin(c * 3 + j * 2), lean, back=j == deep - 1)
    P.done()
def tins(K, i, r=0.045, h=0.075, n=3, m=2, k=11):      # tins or jars with a label round them, n side by side, m on each other
    C = CELL['st_prints']['print'][24 + i]; mt = printed.slot(K, 'st_prints', 0.4); lid = K.paint('#c9ccd0', 0.28, 0.9); V, F, U, VL, FL = [], [], [], [], []
    for a in range(n):
        for b in range(m):
            x, z = (a - (n - 1) / 2) * (2 * r + 0.006), b * (h + 0.004); t0 = 0.35 * math.sin(a * 5 + b * 3 + i); o = len(V)
            for q in range(k + 1): g = -math.pi / 2 - math.pi * 0.62 + q / k * TAU + t0; u = min(1.0, q / k / 0.62); u = C[0] + (C[2] - C[0]) * (u if q / k <= 0.62 else 0.012); V += [(x + r * math.cos(g), r * math.sin(g), z + 0.004), (x + r * math.cos(g), r * math.sin(g), z + h - 0.006)]; U += [(u, C[1]), (u, C[3])]
            F += [(o + 2 * q, o + 2 * q + 2, o + 2 * q + 3, o + 2 * q + 1) for q in range(k)]; o = len(VL); VL += [(x + e * math.cos(q / k * TAU), e * math.sin(q / k * TAU), z + w) for e, w in ((r + 0.0012, h - 0.0065), (r + 0.0012, h), (r - 0.004, h + 0.0012)) for q in range(k)]; FL += [(o + e * k + q, o + e * k + (q + 1) % k, o + (e + 1) * k + (q + 1) % k, o + (e + 1) * k + q) for e in (0, 1) for q in range(k)] + [tuple(o + 2 * k + q for q in range(k))]
    o = K.add('label', V, F, mt, smooth=True, uv=False); u = o.data.uv_layers.new(name='uv')
    for j, l in enumerate(o.data.loops): u.data[j].uv = U[l.vertex_index]
    K.smooth(K.add('lid', VL, FL, lid, uv=False), 40)
def pot(K, form):      # made by hand and glazed in a color of its own (slot tint), few corners: a bowl, a vase, a cup, a candle in a glass, a plate on its edge
    c = K.paint('#ffffff', 0.30, slot='tint', coat=0.35); raw = K.paint('#b98e6a', 0.8); n = 14
    if form == 'bowl': K.turn('b', [[0.045, 0], [0.05, 0.004], [0.095, 0.035], [0.122, 0.075], [0.118, 0.077], [0.088, 0.040], [0.001, 0.014]], 0, 0, 0, c, 18)
    if form == 'vase': K.turn('b', [[0.030, 0], [0.050, 0.03], [0.058, 0.08], [0.040, 0.135], [0.020, 0.165], [0.026, 0.19], [0.020, 0.188], [0.014, 0.16]], 0, 0, 0, c, n)
    if form == 'cup': K.turn('b', [[0.030, 0], [0.036, 0.006], [0.040, 0.05], [0.041, 0.092], [0.037, 0.092], [0.034, 0.012], [0.001, 0.010]], 0, 0, 0, c, n); K.pipe('h', [(0.038, 0, 0.078), (0.066, 0, 0.066), (0.066, 0, 0.036), (0.038, 0, 0.022)], 0.0055, c, 5, res=1)
    if form == 'candle': K.turn('b', [[0.036, 0], [0.038, 0.004], [0.038, 0.090], [0.034, 0.090], [0.034, 0.066], [0.001, 0.064]], 0, 0, 0, c, n); K.pipe('w', [(0, 0, 0.064), (0.001, 0, 0.076)], 0.0012, raw, 4, res=1)
    if form == 'plate':      # leans on a small stand
        P_ = [[0.001, 0.010], [0.075, 0.010], [0.118, 0.022], [0.120, 0.020], [0.075, 0.0], [0.001, 0.0]]; m = 20; a = math.radians(78); c_, s_ = math.cos(a), math.sin(a); V = [(r * math.cos(q / m * TAU), 0.02 + r * math.sin(q / m * TAU) * c_ - h * s_, 0.120 + r * math.sin(q / m * TAU) * s_ + h * c_) for r, h in P_ for q in range(m)]; K.smooth(K.add('b', V, [(j * m + q, j * m + (q + 1) % m, (j + 1) * m + (q + 1) % m, (j + 1) * m + q)[::-1] for j in range(5) for q in range(m)], c, uv=False), 40); K.box('stand', -0.035, -0.012, 0, 0.035, 0.062, 0.010, raw)


# ------------------------------------------------------------------------- things built of small bricks. The same models are on the boxes (53_interior_goods.js: MODELS): [x0, y0, z0, x1, y1, z1, color] in studs
R, Y, B, GN, W, GY, DG, BK, O, T, LB, PK, BR, ST, CR = '#d8342b', '#f6c21c', '#2467c2', '#3d9a4a', '#f2f1ec', '#9a9fa5', '#4d5258', '#26272b', '#ef7d23', '#c9a877', '#7fc4e8', '#f29ac0', '#7a4a2a', '#b9bcc0', '#f4e3bd'
MODELS = dict(
    house=[(0, 0, 0, 9, 8, 1, GN), (1, 1, 1, 8, 7, 4, CR), (3, 6, 1, 4, 7, 3, R), (5, 6, 2, 7, 7, 3, LB), (7, 2, 2, 8, 4, 3, LB), (7, 5, 2, 8, 6, 3, LB), (0, 0, 4, 9, 8, 5, R), (1, 1, 5, 8, 7, 6, R), (2, 2, 6, 7, 6, 7, R), (3, 3, 7, 6, 5, 8, R), (6, 1, 5, 7, 2, 9, GY)],
    truck=[(1, 1, 0, 3, 5, 1, BK), (7, 1, 0, 9, 5, 1, BK), (0, 1, 1, 11, 5, 2, R), (0, 1, 2, 6, 5, 4, R), (7, 1, 2, 11, 5, 4, R), (10, 1, 3, 11, 5, 4, LB), (8, 4, 3, 10, 5, 4, LB), (7, 1, 4, 11, 5, 5, W), (8, 2, 5, 9, 4, 6, B), (0, 2, 4, 9, 4, 5, GY), (0, 2, 5, 1, 4, 6, GY)],
    rocket=[(0, 0, 0, 7, 7, 1, GY), (2, 2, 1, 5, 5, 2, O), (2, 2, 2, 5, 5, 10, W), (2, 2, 5, 5, 5, 6, B), (2, 2, 8, 5, 5, 9, R), (2, 4, 6, 5, 5, 7, LB), (3, 3, 10, 4, 4, 13, R), (1, 3, 1, 2, 4, 5, R), (5, 3, 1, 6, 4, 5, R), (3, 5, 1, 4, 6, 5, R), (3, 1, 1, 4, 2, 5, R)],
    castle=[(0, 0, 0, 11, 9, 1, GN), (1, 1, 1, 10, 8, 4, ST), (1, 1, 4, 4, 4, 8, ST), (7, 1, 4, 10, 4, 7, ST), (1, 1, 8, 2, 2, 9, ST), (3, 1, 8, 4, 2, 9, ST), (1, 3, 8, 2, 4, 9, ST), (3, 3, 8, 4, 4, 9, ST), (2, 2, 8, 3, 3, 12, BR), (3, 2, 10, 5, 3, 12, B), (5, 7, 1, 7, 8, 3, BR), (2, 7, 4, 3, 8, 5, ST), (4, 7, 4, 5, 8, 5, ST), (6, 7, 4, 7, 8, 5, ST), (8, 7, 4, 9, 8, 5, ST)],
    robot=[(1, 1, 0, 3, 3, 3, DG), (5, 1, 0, 7, 3, 3, DG), (1, 1, 3, 7, 3, 7, GY), (2, 2, 4, 4, 3, 6, Y), (5, 2, 5, 6, 3, 6, R), (0, 1, 4, 1, 3, 7, B), (7, 1, 4, 8, 3, 7, B), (0, 3, 4, 1, 4, 5, DG), (7, 3, 4, 8, 4, 5, DG), (2, 1, 7, 6, 3, 10, B), (2, 2, 8, 3, 3, 9, W), (5, 2, 8, 6, 3, 9, W), (3, 1, 10, 4, 2, 12, R)],
    dino=[(0, 0, 0, 13, 6, 1, T), (3, 1, 1, 4, 2, 3, GN), (3, 4, 1, 4, 5, 3, GN), (7, 1, 1, 8, 2, 3, GN), (7, 4, 1, 8, 5, 3, GN), (2, 1, 3, 9, 5, 5, GN), (0, 2, 3, 2, 4, 4, GN), (9, 2, 4, 10, 4, 8, GN), (9, 2, 8, 13, 4, 10, GN), (11, 3, 9, 12, 4, 10, W), (2, 2, 5, 3, 4, 6, O), (4, 2, 5, 5, 4, 7, O), (6, 2, 5, 7, 4, 7, O), (8, 2, 5, 9, 4, 6, O)],
    engine=[(0, 1, 0, 13, 6, 1, DG), (1, 2, 1, 3, 5, 2, BK), (5, 2, 1, 7, 5, 2, BK), (9, 2, 1, 11, 5, 2, BK), (0, 2, 2, 12, 5, 3, R), (4, 2, 3, 12, 5, 5, BK), (5, 2, 5, 11, 5, 6, BK), (0, 2, 3, 4, 5, 6, GN), (1, 4, 4, 3, 5, 5, LB), (0, 2, 6, 5, 5, 7, W), (10, 3, 6, 11, 4, 9, BK), (7, 3, 6, 8, 4, 7, Y)],
    crane=[(0, 0, 0, 10, 8, 1, GY), (6, 5, 1, 9, 7, 3, B), (6, 2, 1, 9, 4, 3, O), (2, 2, 1, 4, 4, 9, Y), (1, 1, 9, 5, 5, 11, Y), (4, 2, 9, 5, 4, 10, LB), (5, 2, 11, 12, 3, 12, Y), (1, 2, 11, 5, 4, 12, Y), (0, 2, 10, 1, 4, 12, DG), (11, 2, 7, 12, 3, 11, BK), (10, 2, 6, 12, 4, 7, R)])
def model(K, name, u=0.016, studs=True, k=6):      # one of them in the round: only the sides one sees, with a fine joint between two bricks, and a stud wherever nothing stands on top
    H = 1.2 * u; C = {}
    for x0, y0, z0, x1, y1, z1, c in MODELS[name]:
        for x in range(x0, x1):
            for y in range(y0, y1):
                for z in range(z0, z1): C[x, y, z] = c
    X, D = max(p[0] for p in C) + 1, max(p[1] for p in C) + 1; at = lambda x, y, z: ((x - X / 2) * u, -(y - D / 2) * u, z * H); by = {}      # (y of the table grows toward whoever looks: that is -y here)
    for ax, d, s in ((0, (1, 0, 0), 1), (0, (-1, 0, 0), -1), (1, (0, 1, 0), 1), (1, (0, -1, 0), -1), (2, (0, 0, 1), 1)):
        for p in sorted(C):
            if (p[0] + d[0], p[1] + d[1], p[2] + d[2]) not in C: by.setdefault(C[p], []).append((ax, s, p))
    for c, L in by.items():
        V, F, used, have, e = [], [], set(), set(L), 0.022
        def quad(q): i = len(V); V.extend(at(*v) for v in q); F.append((i, i + 1, i + 2, i + 3))
        for a, s, p in L:      # neighbors in one row are drawn as one brick, four studs long at most, every other row begins elsewhere
            if (a, s, p) in used: continue
            r = 1 if a == 0 else 0; n = 1
            while n < 4 - (p[r] + p[2] * 2) % 4:
                q = list(p); q[r] += n; q = (a, s, tuple(q))
                if q not in have or q in used: break
                n += 1
            for i in range(n): q = list(p); q[r] += i; used.add((a, s, tuple(q)))
            x, y, z = p
            if a == 0: f = x + (s > 0); A = [(f, y + e, z + e), (f, y + n - e, z + e), (f, y + n - e, z + 1 - e), (f, y + e, z + 1 - e)]; quad(A if s < 0 else A[::-1])
            elif a == 1: f = y + (s > 0); A = [(x + e, f, z + e), (x + n - e, f, z + e), (x + n - e, f, z + 1 - e), (x + e, f, z + 1 - e)]; quad(A if s > 0 else A[::-1])
            else: quad([(x, y + 1, z + 1), (x + n, y + 1, z + 1), (x + n, y, z + 1), (x, y, z + 1)])
        m = K.paint(c, 0.22, coat=0.25); K.add('bricks', V, F, m, uv=False)
        if studs:
            V, F = [], []
            for a, s, (x, y, z) in L:
                if a != 2: continue
                i = len(V); cx, cy, cz = at(x + 0.5, y + 0.5, z + 1); q = 0.30 * u; V += [(cx + q * math.cos(j / k * TAU), cy + q * math.sin(j / k * TAU), cz + v) for v in (0, 0.2 * u) for j in range(k)]; F += [(i + j, i + (j + 1) % k, i + k + (j + 1) % k, i + k + j) for j in range(k)] + [tuple(i + k + j for j in range(k))]
            if V: K.smooth(K.add('studs', V, F, m, uv=False), 62)
    V, F = [], []      # behind the joints it is dark
    for x0, y0, z0, x1, y1, z1, c in MODELS[name]:
        g = 0.03; a, b = at(x0 + g, y1 - g, z0 + g), at(x1 - g, y0 + g, z1 - g); i = len(V); V += [(x, y, z) for x in (a[0], b[0]) for y in (a[1], b[1]) for z in (a[2], b[2])]; F += [tuple(i + v for v in f) for f in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6))]
    K.add('joints', V, F, K.paint('#1a1a1c', 0.8), uv=False)
def loose(K, r=0.10, deep=0.10, n=46, seed=3):      # a round tub in a wall, full of loose bricks of one color (slot tint): one takes as many as fit into a cup. Its axis lies along y, its mouth looks to -y
    import random; from mathutils import Euler, Vector
    q = random.Random(seed); c = K.paint('#ffffff', 0.24, slot='tint', coat=0.25); rim = K.paint('#e9e9e6', 0.35); k = 20; ring = lambda a, y: [(a * math.cos(j / k * TAU), y, a * math.sin(j / k * TAU)) for j in range(k)]; f = lambda a, b: [(a * k + j, a * k + (j + 1) % k, b * k + (j + 1) % k, b * k + j) for j in range(k)]
    K.add('rim', ring(r, -0.012) + ring(r + 0.008, -0.012) + ring(r + 0.008, 0.0) + ring(r, deep), [t[::-1] for t in f(0, 1) + f(1, 2)] + f(0, 3), rim, smooth=True, uv=False); K.add('heap', ring(r, 0.030), [tuple(range(k))], K.paint('#d8d8d8', 0.5, slot='tint'), uv=False); V, F = [], []
    for i in range(n):
        a, b = q.uniform(0, TAU), r * 0.86 * math.sqrt(q.random()); x, z = b * math.cos(a), b * math.sin(a); y = 0.026 - 0.016 * q.random() - max(0, -z) * 0.16; e = Euler((q.uniform(0, 6), q.uniform(0, 6), q.uniform(0, 6))).to_matrix(); w = (0.008, 0.016)[i % 2]; g = len(V); V += [tuple(e @ Vector((u, v, t)) + Vector((x, y, z))) for u in (-w, w) for v in (-0.008, 0.008) for t in (-0.0048, 0.0048)]; F += [tuple(g + v for v in f_) for f_ in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3))]
    K.add('loose', V, F, c, uv=False)


def cup(K, n=34, seed=8):      # a clear cup with a lid, full of loose bricks
    import random; from mathutils import Euler, Vector
    q = random.Random(seed); by = {}; r0, r1, h = 0.036, 0.046, 0.120
    for i in range(n):
        z = 0.012 + 0.100 * i / n; r = (r0 + (r1 - r0) * z / h) * 0.72 * math.sqrt(q.random()); a = q.uniform(0, TAU); e = Euler((q.uniform(0, 6), q.uniform(0, 6), q.uniform(0, 6))).to_matrix(); w = (0.008, 0.012)[i % 2]; V, F = by.setdefault((R, Y, B, GN, W, O)[i * 5 % 6], ([], [])); g = len(V); V += [tuple(e @ Vector((u, v, t)) + Vector((r * math.cos(a), r * math.sin(a), z))) for u in (-w, w) for v in (-0.008, 0.008) for t in (-0.0048, 0.0048)]; F += [tuple(g + v for v in f) for f in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3))]
    for c, (V, F) in by.items(): K.add('loose', V, F, K.paint(c, 0.24, coat=0.25), uv=False)
    K.turn('cup', [[0.001, 0.001], [r0, 0.001], [r1, h], [r1 + 0.002, h + 0.001], [r1 + 0.002, h + 0.004]], 0, 0, 0, K.glass('#f6fbfb'), 20); K.turn('lid', [[r1 + 0.0035, h + 0.001], [r1 + 0.0035, h + 0.009], [r1 - 0.002, h + 0.010], [r1 - 0.004, h + 0.007], [0.001, h + 0.007]], 0, 0, 0, K.paint('#f6c21c', 0.3, coat=0.3), 20)


# ------------------------------------------------------------------------- small figures: a round head, a small body, on a foot. All our own; the same friends live on the boxes
def ball(K, x, y, z, rx, ry, rz, m, n=12, k=7, name='b'):
    V, F = [], []
    for j in range(1, k): V += [(x + rx * math.sin(math.pi * j / k) * math.cos(i / n * TAU), y + ry * math.sin(math.pi * j / k) * math.sin(i / n * TAU), z + rz * math.cos(math.pi * j / k)) for i in range(n)]
    V += [(x, y, z + rz), (x, y, z - rz)]; t, b = len(V) - 2, len(V) - 1; F += [((j + 1) * n + i, (j + 1) * n + (i + 1) % n, j * n + (i + 1) % n, j * n + i) for j in range(k - 2) for i in range(n)] + [(t, i, (i + 1) % n) for i in range(n)] + [(b, (k - 2) * n + (i + 1) % n, (k - 2) * n + i) for i in range(n)]
    return K.smooth(K.add(name, V, F, m, uv=False), 80)
ROUND = ball
def figure(K, kind, fur, wear, extra='#f7c9c0', fine=1.0):      # 0.10 high, its face toward -y. fine: how many more corners, for those that stand in a window as large as a child
    ball = lambda K, x, y, z, a, b, c, m, n=12, k=7: ROUND(K, x, y, z, a, b, c, m, max(6, round(n * fine)), max(4, round(k * fine)))
    f, w, e, ink, wh, blush = K.paint(fur, 0.32, coat=0.3), K.paint(wear, 0.38, coat=0.2), K.paint(extra, 0.4), K.paint('#1c181c', 0.12, coat=0.5), K.paint('#f4f1ea', 0.4), K.paint('#f08d92', 0.5); s = 0.030; z = 0.066; snout = kind in ('bear', 'cat', 'mouse', 'fox')
    K.turn('foot', [[0.027, 0], [0.028, 0.0015], [0.028, 0.005], [0.0265, 0.0065], [0.001, 0.0065]], 0, 0, 0, wh, round(24 * fine)); ball(K, 0, 0, 0.026, 0.0165, 0.0145, 0.019, w, 16, 9); ball(K, 0, 0, z, s, s * 0.88, s * 0.86, f, 18, 10)
    for i in (-1, 1):
        ball(K, i * 0.0085, -0.002, 0.0105, 0.0075, 0.0095, 0.0055, f, 10, 6); ball(K, i * 0.0185, -0.004, 0.030, 0.0052, 0.0056, 0.0115, f, 10, 6)
        ball(K, i * 0.0118, -s * 0.785, z - 0.0005, 0.0036, 0.0022, 0.0044, ink, 10, 6); ball(K, i * 0.0128, -s * 0.845, z + 0.0014, 0.0011, 0.0008, 0.0012, wh, 6, 4); ball(K, i * 0.0185, -s * 0.70, z - 0.0085, 0.0040, 0.0013, 0.0026, blush, 8, 4)
        if kind in ('bear', 'mouse'): q = 0.0105 if kind == 'bear' else 0.0165; ball(K, i * 0.0225, 0, z + 0.0215, q, q * 0.5, q, f, 12, 7); ball(K, i * 0.0225, -q * 0.34, z + 0.0215, q * 0.62, q * 0.3, q * 0.62, e, 10, 6)
        if kind == 'rabbit': ball(K, i * 0.0115, 0.001, z + 0.040, 0.0072, 0.0050, 0.022, f, 10, 8); ball(K, i * 0.0115, -0.0030, z + 0.040, 0.0038, 0.0028, 0.016, e, 8, 7)
        if kind in ('cat', 'fox'): K.add('ear', [(i * 0.028, 0.004, z + 0.008), (i * 0.007, 0.004, z + 0.022), (i * 0.024, 0, z + 0.041), (i * 0.017, -0.008, z + 0.017)], [(0, 2, 1), (0, 3, 2), (1, 2, 3), (0, 1, 3)] if i > 0 else [(0, 1, 2), (0, 2, 3), (1, 3, 2), (0, 3, 1)], f, uv=False)
    if kind == 'cloud': [ball(K, a, b, z + c, q, q * 0.9, q, f, 10, 7) for a, b, c, q in ((-0.026, 0, 0.003, 0.014), (0.026, 0, 0.003, 0.014), (-0.014, 0.002, 0.021, 0.0165), (0.013, 0.002, 0.022, 0.0155))]
    if kind == 'star': [ball(K, 0.030 * math.cos(a), 0, z + 0.028 * math.sin(a), 0.011, 0.012, 0.011, f, 10, 6) for a in [TAU / 4 + i * TAU / 5 for i in range(5)]]
    if snout: ball(K, 0, -s * 0.74, z - 0.0075, 0.0105, 0.0065, 0.0075, wh, 10, 6)
    ball(K, 0, -s * (0.955 if snout else 0.88), z - 0.0050, 0.0024, 0.0016, 0.0017, ink, 8, 5)


def small(K, kind, fur, wear, extra='#f7c9c0'):      # the same as it stands on a shelf among two hundred others: as few corners as one can do with at arm's length
    f, w, e, ink, wh = K.paint(fur, 0.32, coat=0.3), K.paint(wear, 0.38, coat=0.2), K.paint(extra, 0.4), K.paint('#1c181c', 0.12, coat=0.5), K.paint('#f4f1ea', 0.4); s = 0.030; z = 0.066; snout = kind in ('bear', 'cat', 'mouse', 'fox')
    K.turn('foot', [[0.028, 0], [0.028, 0.006], [0.001, 0.0065]], 0, 0, 0, wh, 10); ball(K, 0, 0, 0.025, 0.0165, 0.0145, 0.020, w, 8, 5); ball(K, 0, 0, z, s, s * 0.88, s * 0.86, f, 11, 7)
    for i in (-1, 1):
        ball(K, i * 0.0185, -0.004, 0.029, 0.0052, 0.0056, 0.0115, f, 5, 4); y = -s * 0.80; K.add('eye', [(i * 0.0118 + a, y - 0.0012, z + b) for a, b in ((-0.0036, 0), (0, -0.0046), (0.0036, 0), (0, 0.0046))], [(0, 1, 2, 3)], ink, uv=False)
        if kind in ('bear', 'mouse'): q = 0.0105 if kind == 'bear' else 0.0165; ball(K, i * 0.0225, 0, z + 0.0215, q, q * 0.5, q, f, 7, 4)
        if kind == 'rabbit': ball(K, i * 0.0115, 0.001, z + 0.040, 0.0072, 0.0050, 0.022, f, 6, 5)
        if kind in ('cat', 'fox'): K.add('ear', [(i * 0.028, 0.004, z + 0.008), (i * 0.007, 0.004, z + 0.022), (i * 0.024, 0, z + 0.041), (i * 0.017, -0.008, z + 0.017)], [(0, 2, 1), (0, 3, 2), (1, 2, 3), (0, 1, 3)] if i > 0 else [(0, 1, 2), (0, 2, 3), (1, 3, 2), (0, 3, 1)], f, uv=False)
    if kind == 'cloud': [ball(K, a, 0, z + c, q, q * 0.9, q, f, 7, 4) for a, c, q in ((-0.025, 0.006, 0.014), (0.025, 0.006, 0.014), (0.0, 0.023, 0.018))]
    if kind == 'star': [ball(K, 0.030 * math.cos(a), 0, z + 0.028 * math.sin(a), 0.011, 0.012, 0.011, f, 5, 4) for a in [TAU / 4 + i * TAU / 5 for i in range(5)]]
    if snout: ball(K, 0, -s * 0.74, z - 0.0075, 0.0105, 0.0065, 0.0075, wh, 6, 4)


# ------------------------------------------------------------------------- larger things: a bike without pedals, tongues of blown glass, a paper butterfly
def upright(K, name, prof, x, z, mat, n):      # a ring that stands like a wheel: turned about a line along y; prof: [[radius, along y], ...]
    k = len(prof); V = [(x + r * math.cos(i / n * TAU), h, z + r * math.sin(i / n * TAU)) for r, h in prof for i in range(n)]; return K.smooth(K.add(name, V, [((j + 1) * n + i, (j + 1) * n + (i + 1) % n, j * n + (i + 1) % n, j * n + i) for j in range(k - 1) for i in range(n)], mat, uv=False), 40)
def bike(K):      # for small children: two fat black wheels, a frame that swings from one to the other in one piece (slot tint), a saddle, a bar. Its front wheel toward -x
    c, bk, rub, w = K.paint('#ffffff', 0.25, slot='tint', coat=0.5), K.paint('#1c1c1f', 0.5), K.paint('#18181a', 0.85), K.paint('#e9e9e6', 0.4); r = 0.145
    def wheel(x): upright(K, 'tire', [[r - 0.045, -0.024], [r - 0.012, -0.026], [r - 0.002, -0.014], [r, 0.0], [r - 0.002, 0.014], [r - 0.012, 0.026], [r - 0.045, 0.024]], x, r, rub, 24); upright(K, 'rim', [[0.001, -0.026], [0.03, -0.022], [r - 0.045, -0.016], [r - 0.044, 0.016], [0.03, 0.022], [0.001, 0.026]], x, r, w, 24)
    wheel(-0.31); wheel(0.31); arc = [(0.31, 0.0, r), (0.27, 0.0, r + 0.10), (0.10, 0.0, r + 0.15), (-0.08, 0.0, r + 0.12), (-0.20, 0.0, r + 0.19), (-0.245, 0.0, r + 0.30)]
    for s in (-1, 1): K.pipe('frame', [(x, s * 0.040 if i < 2 else s * 0.020, z) for i, (x, y, z) in enumerate(arc)], 0.020, c, 10)
    [K.pipe('fork', [(-0.31, s * 0.040, r), (-0.262, s * 0.034, r + 0.24)], 0.013, c, 8, res=1) for s in (-1, 1)]; K.pipe('stem', [(-0.262, 0, r + 0.22), (-0.225, 0, r + 0.42)], 0.015, bk, 10, res=1); K.pipe('bar', [(-0.225, -0.20, r + 0.40), (-0.225, 0, r + 0.42), (-0.225, 0.20, r + 0.40)], 0.010, bk, 8); [K.pipe('grip', [(-0.225, s * 0.20, r + 0.40), (-0.225, s * 0.13, r + 0.407)], 0.016, c, 10, res=1) for s in (-1, 1)]; K.pipe('post', [(0.12, 0, r + 0.13), (0.14, 0, r + 0.23)], 0.013, bk, 8, res=1); plate(K, 'seat', 0.21, 0.13, 0.045, 0.055, bk, 5, lambda x, y, z: (x + 0.15, y * (1 - max(0, -x) * 3), z + r + 0.22 + 0.25 * x * x))
def flames(K, n=9, seed=4):      # tongues of blown glass that grow out of a dark block, red, orange, yellow, green at the foot
    import random; q = random.Random(seed); K.box('block', -0.24, -0.24, 0, 0.24, 0.24, 0.40, K.paint('#3b3d42', 0.35, coat=0.3), 0.006)
    for i in range(n):
        c = ('#e8361c', '#f2701d', '#f7a81b', '#d3271c', '#c6c92a')[i % 5]; a, d = i / n * TAU, 0.05 + 0.13 * q.random(); x, y = d * math.cos(a), d * math.sin(a); h = q.uniform(0.55, 1.05) * (0.62 if i % 5 == 4 else 1); ph, m = q.uniform(0, 6), 12; V, F, k = [], [], 7
        for j in range(m + 1): t = j / m; rr = (0.012 + 0.036 * math.sin(math.pi * min(1, t * 1.05 + 0.05)) ** 0.8) * (1 - t) ** 0.35 + 0.002; u = x + 0.075 * t * math.sin(ph + t * 6.2) + 0.10 * t * math.cos(a); v = y + 0.075 * t * math.cos(ph + t * 5.4) + 0.10 * t * math.sin(a); V += [(u + rr * math.cos(b / k * TAU), v + rr * 0.55 * math.sin(b / k * TAU), 0.40 + h * t) for b in range(k)]
        F = [(j * k + b, j * k + (b + 1) % k, (j + 1) * k + (b + 1) % k, (j + 1) * k + b) for j in range(m) for b in range(k)] + [tuple(m * k + b for b in range(k))]; K.smooth(K.add('tongue', V, F, K.paint(c, 0.05, coat=1.0), uv=False), 80)
def butterfly(K):      # cut out of painted paper, its wings lifted; lies on a wall that looks to -y (slot tint: the wings)
    c, d = K.paint('#ffffff', 0.7, slot='tint'), K.paint('#2c2a33', 0.6); up = [(0.005, 0.0), (0.03, 0.055), (0.085, 0.088), (0.128, 0.078), (0.130, 0.045), (0.098, 0.010), (0.045, -0.006)]; low = [(0.005, -0.004), (0.045, -0.010), (0.088, -0.020), (0.092, -0.058), (0.060, -0.086), (0.032, -0.070), (0.012, -0.034)]
    for s in (-1, 1):
        for P_, k in ((up, 1.0), (low, 1.0)):
            for g, m, e in ((1.0, c, 0.0), (0.42, d, 0.0012)): cx, cz = sum(p[0] for p in P_) / 7, sum(p[1] for p in P_) / 7; Q = [(cx + (x - cx) * g, cz + (z - cz) * g) for x, z in P_]; V = [(s * x, -0.004 - e - x * 0.42, z) for x, z in Q]; K.add('wing', V, [tuple(range(7)) if s < 0 else tuple(reversed(range(7)))], m, uv=False)
    K.pipe('body', [(0, -0.006, -0.05), (0, -0.008, 0.045)], 0.005, d, 6, res=1); [K.pipe('feeler', [(0, -0.008, 0.045), (s * 0.02, -0.014, 0.085)], 0.0012, d, 4, res=1) for s in (-1, 1)]


# ------------------------------------------------------------------------- phones and computers
SILVER, GRAPHITE, SAND = ('#cfd1d4', 0.30, 0.85), ('#4b4d52', 0.32, 0.8), ('#d9c7ae', 0.30, 0.8)
def plate(K, name, w, h, t, r, mat, n=5, at=lambda x, y, z: (x, y, z)):      # a flat slab with round corners: w along x, h along y, its lower side at z = 0
    a, b = w / 2 - r, h / 2 - r; P = [(sx * a + r * math.cos(q), sy * b + r * math.sin(q)) for sx, sy, q0 in ((1, 1, 0), (-1, 1, 1), (-1, -1, 2), (1, -1, 3)) for q in [(q0 + i / n) * TAU / 4 for i in range(n + 1)]]; m = len(P); e = min(t * 0.3, 0.0012); V = [at(x * (1 - 2 * o / w), y * (1 - 2 * o / h), z) for z, o in ((0, e), (e, 0), (t - e, 0), (t, e)) for x, y in P]
    return K.smooth(K.add(name, V, [(j * m + i, j * m + (i + 1) % m, (j + 1) * m + (i + 1) % m, (j + 1) * m + i) for j in range(3) for i in range(m)] + [tuple(3 * m + i for i in range(m)), tuple(reversed(range(m)))], mat, uv=False), 30)
def tilt(deg, at): c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg)); return lambda x, y, z: (at[0] + x, at[1] + y * c - z * s, at[2] + y * s + z * c)      # lies on a table, its far edge lifted by so many degrees
def pane(K, kind, i, w, h, z, at, glow=1.15): P = Paper(K, 'st_screens', 0.08, glow); P.quad(at(-w / 2, -h / 2, z), at(w / 2, -h / 2, z), at(w / 2, h / 2, z), at(-w / 2, h / 2, z), P.C[kind][i]); return P.done('screen')      # a lit screen
def keys(K, x, y, z, w, d, t, body, key, pad=True):      # keys on a flat body: rows of low blocks, drawn as one
    K.box('base', x - w / 2, y - d / 2, z, x + w / 2, y + d / 2, z + t, body, 0.0016, 1); V, F = [], []; kw = w * 0.90; y1 = y + d / 2 - d * (0.06 if pad else 0.08); rh = d * (0.50 if pad else 0.84) / 5; e = 0.0011; f = 0.0005
    for j, n in enumerate((14, 14, 13, 12, 9)):
        q = x - kw / 2
        for i in range(n):
            a = kw / n if j < 4 else kw * 5 / 13 if i == 3 else kw / 13; g = len(V); x0, x1, y2, y3, h0, h1 = q + e, q + a - e, y1 - (j + 1) * rh + e, y1 - j * rh - e, t + z, t + z + 0.0013; q += a
            V += [(x0, y2, h0), (x1, y2, h0), (x1, y3, h0), (x0, y3, h0), (x0 + f, y2 + f, h1), (x1 - f, y2 + f, h1), (x1 - f, y3 - f, h1), (x0 + f, y3 - f, h1)]; F += [(g + 4, g + 5, g + 6, g + 7), (g, g + 1, g + 5, g + 4), (g + 1, g + 2, g + 6, g + 5), (g + 3, g, g + 4, g + 7)]
    K.add('keys', V, F, key, uv=False)
    if pad: K.box('pad', x - w * 0.19, y - d / 2 + d * 0.05, z + t, x + w * 0.19, y - d / 2 + d * 0.37, z + t + 0.0003, K.paint('#b9bbbe', 0.25, 0.6))
def phone(K, i, body=GRAPHITE, w=0.0745, h=0.155):      # a phone on a small foot, tilted toward whoever stands before it, its cable running into the table
    m, k, al = K.paint(*body), K.paint('#08090b', 0.06), K.paint('#d7d8da', 0.34, 0.75); f = tilt(62, (0, 0.012, 0.086)); g = lambda x, y, z: f(x, y, z + 0.0078); plate(K, 'body', w, h, 0.0078, 0.0115, m, 3, f); plate(K, 'glass', w - 0.0022, h - 0.0022, 0.0006, 0.0108, k, 3, g); pane(K, 'phone', i, w - 0.0052, h - 0.0052, 0.00075, g)
    K.turn('foot', [[0.036, 0], [0.037, 0.001], [0.037, 0.005], [0.0355, 0.0065], [0.001, 0.0065]], 0, 0.030, 0, al, 16); K.pipe('stem', [(0, 0.044, 0.006), (0, 0.044, 0.050), (0, 0.030, 0.072)], 0.0052, al, 6, res=2); plate(K, 'puck', 0.052, 0.052, 0.006, 0.0255, K.paint('#eeeeec', 0.4), 3, lambda x, y, z: f(x, y + 0.004, z - 0.0062)); K.pipe('cable', [(0.004, 0.066, 0.004), (0.012, 0.082, 0.003), (0.010, 0.096, 0.002)], 0.0016, K.paint('#f2f2f0', 0.5), 4, res=2)
def tablet(K, i, w=0.248, h=0.190, body=SILVER, with_keys=False):
    m, k, al = K.paint(*body), K.paint('#08090b', 0.06), K.paint('#d7d8da', 0.34, 0.75); f = tilt(68 if with_keys else 58, (0, 0.045, 0.098)); g = lambda x, y, z: f(x, y, z + 0.0062); plate(K, 'body', w, h, 0.0062, 0.013, m, 5, f); plate(K, 'glass', w - 0.002, h - 0.002, 0.0005, 0.0122, k, 5, g); pane(K, 'tablet', i, w - 0.020, h - 0.020, 0.0007, g)
    with_keys and keys(K, 0, -0.060, 0.0, w, 0.112, 0.0065, K.paint('#e9e9e7', 0.5), K.paint('#f7f7f5', 0.45), pad=False); K.box('foot', -0.055, 0.03, 0, 0.055, 0.135, 0.0055, al, 0.002); K.pipe('stem', [(0, 0.118, 0.005), (0, 0.112, 0.060), (0, 0.072, 0.094)], 0.0075, al, 10)
def laptop(K, i, body=SILVER, w=0.304, d=0.212):
    m, dark = K.paint(*body), K.paint('#111215', 0.10); keys(K, 0, 0, 0.0015, w, d, 0.0100, m, K.paint('#17181b', 0.5)); f = tilt(107, (0, d / 2 - 0.004, 0.0105)); g = lambda x, y, z: f(x, y + d / 2, z)
    plate(K, 'lid', w, d, 0.0042, 0.009, m, 4, lambda x, y, z: g(x, y, z - 0.0042)); plate(K, 'bezel', w - 0.003, d - 0.003, 0.0004, 0.008, dark, 4, g); pane(K, 'laptop', i, w - 0.014, d - 0.020, 0.00055, lambda x, y, z: g(x, y + 0.002, z)); K.pipe('hinge', [(-w * 0.42, d / 2 - 0.004, 0.0100), (w * 0.42, d / 2 - 0.004, 0.0100)], 0.0042, dark, 8, res=1)
def desktop(K, i, body=SILVER, w=0.547, h=0.400, chin='#e4e5e7'):      # a thin screen on a bent foot, keys and mouse before it
    m = K.paint(*body); f = tilt(82, (0, 0.045, 0.110)); g = lambda x, y, z: f(x, y + h / 2, z); j = lambda x, y, z: g(x, y, z + 0.0115); plate(K, 'body', w, h, 0.0115, 0.013, m, 5, g); plate(K, 'glass', w - 0.003, h - 0.003, 0.0004, 0.012, K.paint(chin, 0.3), 5, j); pane(K, 'laptop', i, w - 0.026, h - 0.072, 0.0006, lambda x, y, z: j(x, y + 0.023, z))
    K.box('foot', -0.076, -0.050, 0, 0.076, 0.100, 0.0042, m, 0.0015); K.add('neck', [(-0.076, 0.096, 0.002), (0.076, 0.096, 0.002), (0.076, 0.072, 0.200), (-0.076, 0.072, 0.200), (-0.076, 0.100, 0.002), (0.076, 0.100, 0.002), (0.076, 0.076, 0.200), (-0.076, 0.076, 0.200)], [(0, 1, 2, 3), (5, 4, 7, 6), (1, 5, 6, 2), (4, 0, 3, 7), (3, 2, 6, 7), (0, 4, 5, 1)], m, uv=False)
    keys(K, -0.03, -0.190, 0.0, 0.280, 0.115, 0.0065, m, K.paint('#f4f4f2', 0.45), pad=False); plate(K, 'mouse', 0.058, 0.112, 0.017, 0.026, K.paint('#f6f6f4', 0.18, coat=0.4), 6, lambda x, y, z: (x + 0.185, y - 0.185, z * (1 - 0.4 * (y / 0.056) ** 2)))
def watch(K, i, body=GRAPHITE):      # a watch closed round nothing but its own band, on a round foot
    m, b, k = K.paint(*body), K.paint('#ffffff', 0.55, slot='tint'), K.paint('#050607', 0.05); K.turn('foot', [[0.034, 0], [0.035, 0.0012], [0.035, 0.008], [0.0335, 0.0095], [0.001, 0.0095]], 0, 0, 0, K.paint('#f1f1ef', 0.32, coat=0.2), 28); f = tilt(48, (0, -0.012, 0.047)); g = lambda x, y, z: f(x, y, z + 0.0105)
    plate(K, 'case', 0.0385, 0.0445, 0.0105, 0.0105, m, 5, f); plate(K, 'glass', 0.0372, 0.0432, 0.0012, 0.0100, k, 5, g); pane(K, 'watch', i, 0.0318, 0.0380, 0.00135, g); V, F, n = [], [], 18
    for j in range(n + 1):      # the band: an oval from the upper edge of the case round the back to the lower one
        a = math.radians(138 - 288 * j / n); q = 1 + 0.10 * math.sin(math.pi * j / n); y, z = 0.004 + 0.0275 * q * math.cos(a), 0.0365 + 0.0265 * math.sin(a); r = (math.cos(a) * 0.0018, math.sin(a) * 0.0018); w = 0.0118 + 0.0010 * abs(j / n - 0.5); V += [(s * w, y + r[0] * t, z + r[1] * t) for t in (1, -1) for s in (-1, 1)]
    for j in range(n): o = 4 * j; F += [(o, o + 4, o + 5, o + 1), (o + 3, o + 7, o + 6, o + 2), (o + 1, o + 5, o + 7, o + 3), (o + 2, o + 6, o + 4, o)]
    K.smooth(K.add('band', V, F, b, uv=False), 50)
def buds(K):      # small earphones in their open case
    w = K.paint('#f5f5f3', 0.16, coat=0.5); plate(K, 'case', 0.060, 0.022, 0.045, 0.0105, w, 3); plate(K, 'lid', 0.060, 0.022, 0.016, 0.0105, w, 3, lambda x, y, z: (x, 0.012 + y * 0.35 + z * 0.75, 0.046 + z * 0.55 + (y + 0.011) * 0.9))
    for s in (-1, 1): ball(K, s * 0.014, -0.001, 0.052, 0.0062, 0.0062, 0.0068, w, 8, 5); K.pipe('stem', [(s * 0.014, -0.004, 0.050), (s * 0.014, -0.004, 0.034)], 0.0028, w, 6, res=1)
def tag(K):      # a small upright card in clear plastic: what a thing is and what it costs
    K.box('foot', -0.032, -0.012, 0, 0.032, 0.012, 0.0022, K.paint('#eceef0', 0.2, coat=0.4)); K.box('card', -0.030, -0.0012, 0.002, 0.030, 0.0012, 0.044, K.paint('#fbfbfa', 0.25, coat=0.4)); V, F = [], []
    for i, (x0, x1, z, t) in enumerate(((-0.025, 0.010, 0.034, 0.0034), (-0.025, 0.022, 0.0275, 0.0014), (-0.025, 0.018, 0.0240, 0.0014), (-0.025, -0.008, 0.0105, 0.0040))): V += [(x0, -0.0014, z), (x1, -0.0014, z), (x1, -0.0014, z + t), (x0, -0.0014, z + t)]; F.append(tuple(range(4 * i, 4 * i + 4)))
    K.add('ink', V, F, K.paint('#3a3c42', 0.6), uv=False)


# ------------------------------------------------------------------------- what there is: name: (how to make it, what it is, where it stands), and in ROWS how wide a piece of shelf it takes
ROWS, THINGS = {}, {}
def have(name, wide, what, f, *a, at='shelf'): THINGS[name] = (f, a, what, at); ROWS[name] = wide
for i, c in enumerate((0, 1, 8, 12, 16, 21, 24, 26, 32, 37)): have('eb_book_' + 'abcdefghij'[i], 0.17, 'one book, showing its cover', book, c)
for i in range(8): have('eb_faces_' + 'abcdefgh'[i], 0.86, 'five books showing their covers', faces, [(i * 8 + j) % 40 for j in range(5)] if i < 5 else [(i - 5) * 8 + 5, (i - 4) * 8 + 6, (i - 3) * 8 % 40 + 7, (i - 5) * 8 + 6, (i * 8 + 13) % 40])
for i, a in enumerate(((0, 0, 0.43, 1.0, (0.20, 0.245)), (0, 21, 0.43, 1.0, (0.20, 0.245)), (1, 0, 0.43, 0.72, (0.18, 0.22)), (2, 3, 0.43, 1.15, (0.215, 0.27)), (2, 30, 0.43, 0.95, (0.20, 0.26)), (3, 0, 0.43, 0.45, (0.19, 0.27)), (0, 42, 0.43, 0.85, (0.17, 0.215)), (1, 32, 0.43, 0.6, (0.18, 0.20)))): have('eb_spines_' + 'abcdefgh'[i], 0.43, 'books standing, their backs to the front, 0.43 m', spines, *a, i + 1)
for i, c in enumerate((0, 2, 9, 14, 17, 22)): have('eb_stack_' + 'abcdef'[i], 0.18, 'some of the same book lying on each other', stack, c, 4 + i % 3, at='table')
for i in range(10): have('eb_set_' + 'abcdefghij'[i], 0.395, 'box with a set of bricks', boxes, 'brick', [i], 0.378, 0.262, 0.062)
for i in range(5): have('eb_sets_' + 'abcde'[i], 0.80, 'three smaller boxes with sets of bricks', boxes, 'brick', [2 * i, (2 * i + 5) % 10, (2 * i + 1) % 10], 0.255, 0.177, 0.056, 0.012, 2)
for i in range(8): have('eb_games_' + 'abcdefgh'[i], 0.56, 'two games, showing their fronts', boxes, 'game', [i, i + 8], 0.268, 0.268, 0.062, 0.012, 1.8)
for i in range(4): have('eb_pile_' + 'abcd'[i], 0.29, 'four games lying on each other', flat, 'game', [(i * 5 + j * 3) % 16 for j in range(4)], 0.268, 0.268, 0.058, at='table')
for i in range(5): have('eb_puzzles_' + 'abcde'[i], 0.715, 'two puzzles, showing their pictures', boxes, 'puzzle', [2 * i, 2 * i + 5], 0.345, 0.265, 0.052, 0.012, 1.8, 1, 0.012)
for i in range(3): have('eb_heap_' + 'abc'[i], 0.36, 'five puzzles lying on each other', flat, 'puzzle', [(i * 4 + j * 5) % 14 for j in range(5)], 0.345, 0.265, 0.050, at='table')
for i in range(2): have('eb_dolls_' + 'ab'[i], 0.85, 'five toys in boxes with a window', boxes, 'doll', [i * 5 + j for j in range(5)], 0.158, 0.225, 0.085, 0.012, 1.5)
for i in range(6): have('eb_blinds_' + 'abcdef'[i], 0.52, 'small boxes with a surprise in them, two kinds', boxes, 'blind', [2 * i] * 3 + [2 * i + 1] * 3, 0.082, 0.110, 0.082, 0.002, 1, 2); have('eb_blind_' + 'abcdef'[i], 0.09, 'one small box with a surprise in it', boxes, 'blind', [2 * i], 0.082, 0.110, 0.082)
for i in range(8): have('eb_cartons_' + 'abcdefgh'[i], 0.61, 'six kinds of cartons for phones and computers', cartons, [i * 6 + j for j in range(6)])
for i in range(4): have('eb_calendars_' + 'abcd'[i], 0.88, 'three calendars', prints, [i * 4 + j for j in range(3)], 0.270, 0.270)
for i, c in enumerate((0, 1, 4, 5)): have('eb_calendar_' + 'abcd'[i], 0.29, 'one wall calendar', prints, [c], 0.270, 0.270, 0.006, 0.02, 0.05, 1)
for i in range(2): have('eb_cards_' + 'ab'[i], 0.575, 'four kinds of cards', prints, [16 + i * 4 + j for j in range(4)], 0.125, 0.125, 0.002, 0.018, 0.03, 4)
for i in range(8): have('eb_tins_' + 'abcdefgh'[i], 0.30, 'tins or jars with labels', tins, i, *((0.045, 0.075, 3, 2), (0.036, 0.100, 4, 1))[i % 2])
for n, w in (('bowl', 0.26), ('vase', 0.14), ('cup', 0.14), ('candle', 0.10), ('plate', 0.26)): have('eb_pot_' + n, w, 'made by hand and glazed (slot tint): ' + n, pot, n)
for n in MODELS: have('eb_model_' + n, 0.26, 'something built of small bricks: ' + n, model, n, at='table')
have('eb_cup', 0.11, 'a clear cup full of loose bricks', cup, at='table'); have('eb_loose', 0.22, 'a round tub in a wall, full of loose bricks (slot tint); its middle is the origin, its mouth looks to -y', loose, at='wall')
for a in (('rabbit', '#f7f2ee', '#f29ab2', '#f7c9c0'), ('bear', '#b9825a', '#3d7fb5', '#e9c39b'), ('cat', '#4a4e69', '#ffd166', '#c9b6e4'), ('mouse', '#e6e0ea', '#7fc8a9', '#f4b6c2'), ('cloud', '#ffffff', '#8ecae6', '#dfe6f7'), ('star', '#ffe066', '#ff8c69', '#fff2c2')): have('eb_figure_' + a[0], 0.09, 'a small figure of our own: ' + a[0], figure, *a); have('eb_small_' + a[0], 0.09, 'the same with few corners, for whole rows of them: ' + a[0], small, *a); have('eb_friend_' + a[0], 0.09, 'the same with many corners, to be put up eleven times as large: ' + a[0], figure, *a, 1.8)
for i, b in enumerate((GRAPHITE, SILVER, SAND)): have('eb_phone_' + 'abc'[i], 0.12, 'phone on a small foot, its screen lit', phone, (0, 1, 5)[i], b, at='table'); have('eb_laptop_' + 'abc'[i], 0.36, 'laptop, open, its screen lit', laptop, i, b, at='table'); have('eb_tablet_' + 'abc'[i], 0.30, 'tablet on a foot%s, its screen lit' % (' with keys' if i == 2 else ''), tablet, (1, 0, 3)[i], 0.248, 0.190, SILVER, i == 2, at='table')
have('eb_desktop_a', 0.62, 'computer with a thin screen, keys and mouse', desktop, 1, SILVER, at='table'); have('eb_desktop_b', 0.62, 'computer with a thin screen, keys and mouse, blue', desktop, 2, ('#7f9fb8', 0.32, 0.7), 0.547, 0.400, '#c9d8e4', at='table')
for i, b in enumerate((GRAPHITE, SILVER, SAND, GRAPHITE)): have('eb_watch_' + 'abcd'[i], 0.10, 'watch on a round foot (slot tint: its band)', watch, i, b, at='table')
have('eb_bike', 0.9, 'bike without pedals for small children (slot tint: its frame), front wheel toward -x', bike, at='floor'); have('eb_flames', 0.5, 'tongues of blown glass on a dark block, 1.4 m high', flames, at='floor'); have('eb_butterfly', 0.26, 'paper butterfly for a wall (slot tint)', butterfly, at='wall')
have('eb_buds', 0.08, 'small earphones in their open case', buds, at='table'); have('eb_tag', 0.07, 'small card that says what a thing is and costs', tag, at='table')


if __name__ == '__main__':
    import kit; from eb_things import save
    for n in [a for a in sys.argv[1:] if not a.startswith('-')] or THINGS:
        if n not in THINGS: raise SystemExit('no %s here: %s' % (n, ' '.join(THINGS)))
        f, a, what, at = THINGS[n]; K = kit.Kit(n, 1, 1, 1); f(K, *a); save(K, n, what, at, **({} if at == 'floor' else dict(lm=0)))      # (lm=0: hundreds of them stand on shelves: each copy has light from six sides, no piece of the light map of its own. The shelves have that)
