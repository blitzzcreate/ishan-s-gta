# The store for sets of small bricks, on the lower floor of the mall, after what is written down of it: a white room, a floor of pale planks, a yellow band all round over white shelves, and on them box beside box, each kind a block of one color. Between the boxes glass cases with what can be built;
# at the back a wall of round tubs, seventy-two of them, one color each, where one fills a cup; in the middle round low tables for children under wide round lights, and beside them shelves with models under glass. Our own bricks and our own boxes.
import math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent)); import dining as D, parts as P, stores as S
from dining import to

DEEP, H = 11.4, 3.95; Q = S.store('lego', DEEP, door=(-2.5, 2.5)); W = Q['P'][1][0]
ROOM = dict(w=Q['w'], d=DEEP, h=H, seed=17, front=Q['front'], panes=[], outline=Q['P'])
YE, RE, BL = '#f6c21c', '#d8342b', '#2467c2'
LOOKS = [dict(id='bricks', suits=['toys'], letters=0, nameInk='#1d1d1f', st_words=dict(art='st_words', text=''), word=dict(ink='#1f1c14', face='round', up=False, size=0.56))]
SETS = [('eb_set_' + c, 0.395, n, d) for c, n, d in (('a', 'Set “House”, 283 pieces', 29), ('b', 'Set “Fire truck”, 680 pieces', 69), ('c', 'Set “Rocket”, 1077 pieces', 99), ('d', 'Set “Castle”, 1474 pieces', 149), ('e', 'Set “Tugboat”, 471 pieces', 49), ('f', 'Set “Robot”, 868 pieces', 79), ('g', 'Set “Dinosaur”, 1265 pieces', 119), ('h', 'Set “Locomotive”, 262 pieces', 29), ('i', 'Set “Harbor crane”, 659 pieces', 65), ('j', 'Set “Flowers”, 1056 pieces', 99))]
SMALL = [('eb_sets_' + c, 0.80) for c in 'abcde']; BUILT = ['house', 'truck', 'rocket', 'castle', 'robot', 'dino', 'engine', 'crane']
BW, ZS = 1.28, (0.14, 0.56, 0.98, 1.40, 1.82)      # a bay of shelves: how wide, its boards


def build(K):
    f = P.fixtures(K); m = dict(white=K.paint('#f4f4f1', 0.5, name='white'), wall=K.mat('plaster_smooth', tint='#f7f6f2'), ye=K.paint(YE, 0.34, coat=0.25, name='yellow'), floor=K.mat('wood_floor', tint='#ecd8b6', rough=0.85), dark=K.paint('#2c2d31', 0.5), edge=K.paint('#d5d8d9', 0.3, 0.6), lit=K.glow('#fffaf0', 2.6), led=K.glow('#fff6e6', 3.0), red=K.paint(RE, 0.3, coat=0.3), blue=K.paint(BL, 0.3, coat=0.3), gray=K.paint('#dcdcd8', 0.55))
    S.shell(K, Q['P'], m['floor'], m['wall'], m['white'], Q['closed'], H=H, skirt=m['gray'], skirt_h=0.08); shelves(K, m); tubs(K, m); middle(K, m); desk(K, m); overhead(K, m, f); marks(K); S.knit(K); P.wear(K, 0.05); P.tidy(K)
    K.cam('a', (0.0, -5.5, 1.62), (0.0, 8.0, 1.55), 24); K.cam('b', (-1.2, 1.0, 1.6), (-8.0, 7.5, 1.3), 21); K.cam('c', (0.2, 6.6, 1.6), (-0.6, 11.4, 1.45), 24); K.cam('d', (6.4, 2.6, 1.6), (-3.0, 9.5, 1.2), 20); K.cam('e', (-6.6, 3.9, 1.5), (-8.7, 5.0, 1.15), 28)


def band(K, m, a, h, L, z0=2.42, z1=2.96, deep=0.40):      # the yellow band over the shelves, with round lower and upper edges
    n = [(0, z0), (deep - 0.05, z0), (deep - 0.012, z0 + 0.014), (deep, z0 + 0.05), (deep, z1 - 0.05), (deep - 0.012, z1 - 0.014), (deep - 0.05, z1), (0, z1)]; b = to(a[0], a[1], h, 0, L); V = [(*to(p[0], p[1], h, -o), z) for p in (a, b) for o, z in n]; k = len(n)
    K.smooth(K.add('band', V, [(i, k + i, k + i + 1, i + 1) for i in range(k - 1)] + [tuple(range(k)), tuple(reversed(range(k, 2 * k)))], m['ye'], uv=False), 40)


def shelves(K, m):
    S.bay(K, 'lg_bay', BW, 2.42, ZS, m['white'], m['gray'], deep=0.38, side=0.026, top=0.03, foot=0.12, led=m['led'], toe=m['dark'], board=0.030)
    def case(K):      # in place of two boards: a niche behind glass with a turntable
        a = BW / 2 - 0.026; K.box('in', -a, -0.34, 1.005, a, -0.03, 1.02, m['white']); K.box('back', -a, -0.034, 1.02, 0, -0.028, 1.79, K.paint('#ef7d23', 0.6)); K.box('back', 0, -0.034, 1.02, a, -0.028, 1.79, K.paint('#8fcbe8', 0.6)); C = [D.arc(x, 1.40, 0.205, 0, 360, 28) for x in (-0.30, 0.30)]; D.sheet(K, 'front', [[-a, 1.01], [a, 1.01], [a, 1.79], [-a, 1.79]], C, lambda u, v: (u, -0.400, v), m['white'], (0, -1, 0)); [D.hoop(K, 'hole', c, -0.400, -0.345, lambda u, v, w_: (u, w_, v), m['white'], look='in') for c in C]; [K.box('rim', -a, -0.400, z, a, -0.37, z + 0.002, m['white']) for z in (1.008, 1.79)]; [K.turn('plate', [[0.13, 0], [0.132, 0.004], [0.132, 0.12], [0.127, 0.125], [0.001, 0.125]], x, -0.19, 1.02, m['white'], 24) for x in (-0.30, 0.30)]
    K.own('lg_case', case); S.bay(K, 'lg_bay_c', BW, 2.42, (0.14, 0.56, 0.98, 1.82), m['white'], m['gray'], deep=0.38, side=0.026, top=0.03, foot=0.12, led=m['led'], toe=m['dark'], board=0.030)
    def row(a, h, n, id, cases, first):      # n bays from a on; cases: which of them have a niche. Every bay sells one or two kinds, box beside box
        for i in range(n):
            x, y = to(a[0], a[1], h, 0, (i + 0.5) * BW); c = i in cases; K.put('lg_bay_c' if c else 'lg_bay', x, y, h=(h + 180) % 360); R = S.Rack(K, '%s%d' % (id, i), 'shelf', *to(x, y, h, -0.41), h, 1.2, BW - 0.1); k = (first + i * 3) % 10
            for j, z in sorted(enumerate(ZS), key=lambda q: abs(q[1] - 1.1)):
                if c and j in (2, 3): continue
                L = [SMALL[(k + j) % 5]] if j == 4 and i % 2 else [SETS[k if j < 3 else (k + 1) % 10]] * 3; q = to(x, y, h, -0.36, -BW / 2 + 0.035 + (0.2 if len(L) == 1 else 0)); S.fill(K, q, h, z, BW - 0.06, L, rack=R, every=0.97)
            if c: K.put('lg_case', x, y, h=(h + 180) % 360, solid=False); [K.put('eb_model_' + BUILT[(first + i * 2 + e) % 8], *to(x, y, h, -0.19, -0.30 + 0.60 * e), 1.145, h=(h + 180 + 24 - 40 * e) % 360, solid=False, s=0.95) for e in (0, 1)]; K.lamp('spot', *to(x, y, h, -0.24), 1.76, lm=160, k=4200, deg=96, soft=0.9, r=0.03, aim=(*to(x, y, h, -0.18), 1.0))
            R.done(); p = to(x, y, h, -0.44); u = h % 180 == 0; K.lamp('panel', *p, 2.38, lm=1000, k=3850, w=BW - 0.1 if u else 0.05, d=0.05 if u else BW - 0.1, aim=(x, y, 0.75))
        band(K, m, a, h, n * BW)
    row((-W, 1.55), 270, 7, 'L', (1, 4), 0); row((W, 1.55 + 5 * BW), 90, 5, 'R', (1, 3), 4); row((-W + 0.46, DEEP), 0, 3, 'B', (1,), 7)
    for w, x, y, h in (('New', -W, 1.55 + 1.5 * BW, 270), ('Build your own', -W, 1.55 + 4.5 * BW, 270), ('Deals', W, 1.55 + 2.5 * BW, 90)): S.heading(K, w, x, y, h, 2.52, 0.34, out=0.403)


def tubs(K, m):      # the wall of round tubs: a white panel with a yellow frame, four rows of eighteen, a shelf with cups under it
    x0, x1, y = -4.05, 1.05, DEEP; t = 0.16; yf = y - t; r, p = 0.108, 0.262; n, rows = 18, 4; z0 = 0.98; ax = (x0 + x1) / 2
    holes = [D.arc(ax + (i - (n - 1) / 2) * p, z0 + 0.16 + j * p, r, 0, 360, 20) for j in range(rows) for i in range(n)]; D.sheet(K, 'panel', [[x0, 0.0], [x1, 0.0], [x1, 2.42], [x0, 2.42]], holes, lambda u, v: (u, yf, v), m['white'], (0, -1, 0)); [K.box('side', a, yf, 0, b, y, 2.42, m['white']) for a, b in ((x0, x0 + 0.01), (x1 - 0.01, x1))]; band(K, m, (x0, y), 0, x1 - x0, deep=t + 0.03)
    HUES = ['#d8342b', '#ef7d23', '#f6c21c', '#a8cf38', '#3d9a4a', '#1f8a8a', '#7fc4e8', '#2467c2', '#4b3f8f', '#9b5fc0', '#f29ac0', '#f2f1ec', '#c9a877', '#7a4a2a', '#9aa0a5', '#4d5258', '#26272b', '#e8e0c8']
    for j in range(rows):
        for i in range(n): K.put('eb_loose', ax + (i - (n - 1) / 2) * p, yf, z0 + 0.16 + j * p, h=180, solid=False, tint=HUES[(i + j * (5 if j % 2 else 0)) % 18])
    K.box('ledge', x0, yf - 0.30, 0.86, x1, yf, 0.90, m['ye'], 0.012, 3); K.box('ledge_foot', x0 + 0.05, yf - 0.06, 0, x1 - 0.05, yf, 0.86, m['gray']); K.block(x0, yf - 0.30, x1, DEEP, 2.4)
    for i, x in enumerate((-3.5, -1.5, 0.5)): R = S.Rack(K, 'P%d' % i, 'shelf', x, yf - 0.34, 0, 0.90, 1.4); [R.put('eb_cup', x - 0.36 + q * 0.24, yf - 0.15 + 0.04 * math.sin(q * 3), 0.90, 180 + q * 40, 'Cup of bricks, any mix', 17) for q in range(4)]; R.L and R.name('eb_loose', x, yf, 1.4, 'One of the tubs'); R.done(); K.put('stack_paper_cups', x + 0.44, yf - 0.14, 0.90, solid=False)
    S.heading(K, 'Pick your bricks', ax, y, 0, 2.52, 0.34, out=t + 0.033); [K.lamp('panel', x, yf - 0.55, 2.80, lm=1800, k=3950, w=1.3, d=0.06, aim=(x, yf, 1.3)) for x in (-3.2, -1.5, 0.2)]
    A = P.At(K, 2.05, DEEP, 180); P.door(A, -0.46, 0.46, 2.12, m['white'], m['edge'], frame=m['gray'])


def middle(K, m):      # low round tables with loose bricks, small stools that look like a brick, and between them shelves one can walk round, with models under glass
    def table(K): K.turn('top', [[0.001, 0.455], [0.60, 0.455], [0.625, 0.462], [0.632, 0.478], [0.625, 0.494], [0.60, 0.500], [0.575, 0.500], [0.570, 0.488], [0.001, 0.488]], 0, 0, 0, m['white'], 48); S.lathe(K, 'rim', [[0.6325, 0.466], [0.640, 0.470], [0.640, 0.486], [0.6325, 0.490]], 0, 0, 0, m['ye'], 48); K.turn('foot', [[0.30, 0], [0.30, 0.012], [0.09, 0.030], [0.075, 0.06], [0.075, 0.40], [0.16, 0.455]], 0, 0, 0, m['ye'], 28)
    K.own('lg_table', table, solid=[[-0.60, -0.60, 0.60, 0.60, 0.5]])
    def stool(K): b = K.paint('#ffffff', 0.3, slot='tint', coat=0.3); K.box('seat', -0.17, -0.17, 0.02, 0.17, 0.17, 0.27, b, 0.012, 3); [K.turn('stud', [[0.052, 0.27], [0.052, 0.292], [0.047, 0.297], [0.001, 0.297]], x, y, 0, b, 18) for x in (-0.085, 0.085) for y in (-0.085, 0.085)]
    K.own('lg_stool', stool, solid=[[-0.17, -0.17, 0.17, 0.17, 0.3]]); r = K.rnd; T = [RE, BL, YE, '#3d9a4a']
    def spill(K):      # what lies on such a table: some eighty bricks
        by = {}
        for i in range(84): a, q = r.uniform(0, 6.28), 0.50 * math.sqrt(r.random()); x, y, t = q * math.cos(a), q * math.sin(a), r.uniform(0, 3.14); w, d = ((0.016, 0.008), (0.016, 0.016), (0.032, 0.016))[i % 3]; c, s = math.cos(t), math.sin(t); z = 0.0; V, F = by.setdefault((RE, YE, BL, '#3d9a4a', '#f2f1ec', '#ef7d23', '#26272b')[i % 7], ([], [])); g = len(V); V += [(x + u * c - v * s, y + u * s + v * c, z + e) for e in (0, 0.019) for u, v in ((-w, -d), (w, -d), (w, d), (-w, d))]; F += [tuple(g + v for v in f) for f in ((4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7))]; [(lambda g, u, v: (V.extend([(x + (u + 0.0048 * math.cos(k * math.pi / 3)) * c - (v + 0.0048 * math.sin(k * math.pi / 3)) * s, y + (u + 0.0048 * math.cos(k * math.pi / 3)) * s + (v + 0.0048 * math.sin(k * math.pi / 3)) * c, 0.019 + e) for e in (0, 0.0034) for k in range(6)]), F.extend([tuple(g + 6 + k for k in range(6))] + [(g + k, g + (k + 1) % 6, g + 6 + (k + 1) % 6, g + 6 + k) for k in range(6)])))(len(V), u, v) for u in ([-0.008, 0.008] if w < 0.02 else [-0.024, -0.008, 0.008, 0.024]) for v in ([0] if d < 0.01 else [-0.008, 0.008])]
        for c, (V, F) in by.items(): K.add('spill', V, F, K.paint(c, 0.22, coat=0.25), uv=False)
    K.own('lg_spill', spill)
    for i, (x, y) in enumerate(((0.0, 3.55), (0.0, 6.55))):
        K.put('lg_table', x, y); K.put('lg_spill', x, y, 0.488, h=i * 140, solid=False); K.put('eb_model_' + ('house', 'robot')[i], x + 0.12, y + 0.10, 0.488, h=200 - 60 * i, solid=False, s=0.9)
        for q in range(5):
            if (q, i) in ((1, 0), (3, 1)): continue
            a = q / 5 * 2 * math.pi + 0.5 + i; K.put('lg_stool', x + 0.90 * math.cos(a), y + 0.90 * math.sin(a), h=math.degrees(-a) + r.uniform(-20, 20), tint=T[(q + i) % 4])
    S.island(K, 'lg_island', 2.62, 1.16, (0.14, 0.56), m['white'], m['gray'], deep=0.40, toe=m['dark'])
    for i, (x, y, top) in enumerate(((-2.95, 3.7, 1), (-5.25, 3.7, 0), (-2.95, 7.35, 0), (-5.25, 7.35, 1), (2.95, 3.7, 1), (5.25, 3.7, 0), (2.95, 7.2, 0))):
        S.put_island(K, 'lg_island', x, y, 90, 2.62, (0.14, 0.56), [[SETS[(i * 3 + q) % 10] for q in (0, 0, 0, 1, 1, 1)], [SETS[(i * 3 + q) % 10] for q in (2, 2, 2, 3, 3, 3)]], lambda s, j: (s + j) % 2, deep=0.40, rack='I%d' % i)
        if top:      # models under glass; on the others boxes in heaps, a model beside them
            for q in range(2): c = y - 0.62 + q * 1.24; S.glass_box(K, x, c, 1.16, 0.60, 0.92, 0.50, m['edge']); K.put('eb_model_' + BUILT[(3 + i * 3 + q) % 8], x, c, 1.162, h=90 + 180 * (x > 0) + 20, solid=False, s=1.7)
        else:
            k = (i * 3 + 5) % 10; b = SETS[k][0]
            for q in range(3): [K.put(b, x + s * 0.034, y - 0.86 + q * 0.62, 1.16 + e * S.tall(b), h=180 - 90 * s, solid=False) for e in range(3 - q) for s in (-1, 1)]      # back to back, for one walks all round
            K.put('eb_model_' + BUILT[(i * 5) % 8], x, y + 0.98, 1.16, h=90 + 180 * (x > 0) - 25, solid=False, s=1.5)
    for x, y, k, s, h in ((-7.45, 1.02, 'rocket', 6.4, 160), (7.45, 1.02, 'robot', 6.0, 205)):      # as tall as a man, behind the glass at both ends, on round white feet
        K.turn('plinth', [[0.60, 0], [0.62, 0.02], [0.62, 0.24], [0.60, 0.26], [0.001, 0.26]], x, y, 0, m['white'], 44); K.block(x - 0.5, y - 0.5, x + 0.5, y + 0.5, 1.8); K.put('eb_model_' + k, x, y, 0.26, h=h, s=s, solid=False); K.lamp('spot', x * 0.93, 0.3, 3.7, lm=1100, k=4100, deg=38, soft=0.6, r=0.03, aim=(x, y, 1.0))


def desk(K, m):      # the counter of large yellow bricks, the wall behind it with bags and a heading
    x0, x1, y0, y1 = 4.35, 8.15, 9.05, 9.70; z = 0.94; K.block(x0, y0, x1, y1, z); K.box('desk_in', x0 + 0.02, y0 + 0.02, 0, x1 - 0.02, y1, 0.90, m['dark']); K.box('desk_top', x0 - 0.02, y0 - 0.03, 0.90, x1 + 0.02, y1 + 0.02, z, m['white'], 0.006, 2); w, hh = 0.38, 0.18
    for j in range(5):
        x = x0 - (w / 2 if j % 2 else 0)
        while x < x1 - 0.01: a, b = max(x, x0), min(x + w, x1); b - a > 0.02 and K.box('brick', a + 0.0015, y0 - 0.004, j * hh + 0.0015, b - 0.0015, y0 + 0.03, (j + 1) * hh - 0.0015, m['ye'], 0.005, 2); x += w
        [K.box('brick', a, y0, j * hh + 0.0015, a + 0.012, y1, (j + 1) * hh - 0.0015, m['ye'], 0.004, 1) for a in (x0 - 0.004, x1 - 0.008)]
    for i, x in enumerate((5.25, 7.15)): K.put('till', x, (y0 + y1) / 2 + 0.06, z, h=0, solid=False); K.put('card_reader', x + 0.03, y0 + 0.09, z, h=180, solid=False); K.mark('order', x, y0 - 0.50, z, 0, at=[x, round(y0 + 0.14, 3)]); K.mark('stand', x, y1 + 0.42, 0, 180, role='clerk', counter=z)
    K.put('bag_paper', 6.2, 9.42, z, h=176, solid=False); K.put('eb_model_truck', 4.72, 9.36, z, h=205, solid=False, s=0.9); band(K, m, (4.0, DEEP), 0, 4.7 - (8.705 - W), deep=0.10); S.heading(K, 'Cashier', 6.30, DEEP, 0, 2.52, 0.34, out=0.103)
    K.box('low', 4.1, DEEP - 0.42, 0.10, 8.4, DEEP, 0.92, m['white'], 0.004); K.box('low_top', 4.08, DEEP - 0.44, 0.92, 8.42, DEEP, 0.95, m['ye'], 0.005, 2); K.box('low_toe', 4.14, DEEP - 0.36, 0, 8.36, DEEP, 0.10, m['dark']); K.block(4.1, DEEP - 0.42, 8.4, DEEP, 0.95); [K.put('eb_set_' + 'cgdj'[i], 4.55 + i * 0.95, DEEP - 0.20, 0.95, h=178, solid=False) for i in range(4)]; S.lit_picture(K, 'ad_bricks', 6.25, DEEP, 0, 1.42, 2.30, 3.6, m['edge'], lm=600)


def overhead(K, m, f):      # wide round lights in yellow rings, rails with spots along the walls
    def disc(K): S.lathe(K, 'lit', [[0.001, -0.030], [0.80, -0.030]], 0, 0, 0, m['lit'], 48); S.lathe(K, 'ring', [[0.80, -0.029], [0.80, -0.052], [0.835, -0.055], [0.85, -0.045], [0.85, 0.0]], 0, 0, 0, m['ye'], 48)
    K.own('lg_disc', disc)
    for x in (-5.4, 0.0, 5.4):
        for y in (2.6, 5.9, 9.1): K.put('lg_disc', x, y, H, solid=False); K.lamp('panel', x, y, H - 0.06, lm=6200, k=3950, w=1.4, d=1.4)
    lens = K.glow('#fff4e2', 12); [P.track(K, a, b, H - 0.05, [((i + 0.5) / n, [*q(i), 1.2], 0.9, 38) for i in range(n)], m['white'], lens, lm=2300, k=3700, deg=38) for a, b, n, q in (((-6.9, 1.2), (-6.9, 10.4), 7, lambda i: (-W + 0.3, 1.9 + i * 1.3)), ((6.9, 1.2), (6.9, 8.2), 5, lambda i: (W - 0.3, 1.9 + i * 1.3)))]
    for x, y in ((-2.7, 4.2), (2.7, 7.6), (-7.6, 9.9)): P.sprinkler(K, f, x, y, H)
    P.camera(K, f, 7.4, 8.4, H); P.smoke(K, f, 2.7, 4.3, H); P.exit_sign(P.At(K, 2.05, DEEP, 180), f, 0, 2.32)


def marks(K):
    K.mark('staff', 0, 0, 0, 0, top='#f2bd1a', legs='#2b2d33')
    W_ = S.way(K); X, Y = (-6.75, -4.1, -1.85, 1.85, 4.1, 6.75), (1.75, 5.52, 9.35); W_((0, 0), (0, 1.75)); W_(*[(x, 1.75) for x in (*X[:3], 0.0, *X[3:])]); [W_(*[(x, y) for y in Y]) for x in X[:4]]; W_((4.1, 1.75), (4.1, 5.52), (4.05, 8.3), (3.3, 9.2), (1.85, 9.35)); W_((6.75, 1.75), (6.75, 5.52), (6.2, 7.6), (5.25, 8.4)); W_(*[(x, 5.0 if x == 0 else 5.52) for x in (*X[:3], 0.0, *X[3:])]); W_(*[(x, 9.35) for x in X[:4]]); W_((4.05, 8.3), (6.2, 7.6)); W_((3.6, 10.35), (8.1, 10.35), staff=1)
    for x, y, h in ((-7.4, 3.2, 270), (-7.4, 6.6, 270), (-7.4, 9.2, 270), (7.4, 3.6, 90), (7.4, 6.4, 90), (-3.0, 10.35, 0), (-0.8, 10.35, 0), (-4.2, 4.4, 90), (4.2, 3.2, 270), (-1.95, 7.6, 270), (-6.4, 10.35, 0)): K.mark('idle', x, y, 0, h, role='browse')
    K.mark('idle', 5.25, 7.75, 0, 0, role='queue', n=1); K.mark('idle', 5.30, 6.95, 0, 0, role='queue', n=2) ; K.mark('stand', -1.7, 8.9, 0, 170, role='clerk'); K.mark('stand', 1.9, 1.5, 0, 180, role='clerk')
