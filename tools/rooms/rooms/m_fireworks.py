# The store for presents made by hand, on the lower floor, after a photograph of it: black outside, warm inside. Planks of a grayed oak, cream walls, a low ceiling the color of clay with many small spots, a black pillar in the middle. On the right wall sacking with paper butterflies in all colors, under it crates of pale wood set on each other, open to the front,
# with books, plates, soft animals; on the left black frames with shelves; stands of black wire, tables with bowls and candles, cards on turning racks, jewelry under glass on the counter.
import math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent)); import dining as D, parts as P, stores as S, toys as T
from dining import to

DEEP, H = 17.0, 3.6; Q = S.store('fireworks', DEEP, door=(-1.2, 1.4)); W = Q['P'][1][0]
ROOM = dict(w=Q['w'], d=DEEP, h=H, seed=89, front=Q['front'], panes=[], outline=Q['P'])
LOOKS = [dict(id='crates', suits=['gifts'], art1='garden', art2='bird', art3='flower', art4='mountain', art5='ad_made', letters=0, nameInk='#f7f4ec', st_words=dict(art='st_words', text=''), word=dict(ink='#f7efe0', face='mont', size=0.60))]
BW, ZS = 1.24, (0.12, 0.52, 0.92, 1.30, 1.66)
GLAZE = ('#3f7f8c', '#d98b5f', '#e9e2d2', '#7a9a6a', '#c9a04a', '#8c4a4f', '#4a5a7a', '#cfd8d6'); G_ = lambda i: GLAZE[i % 8]
H_ = [q for i in range(8) for q in (('eb_pot_vase', 0.15, 'Small vase', 28, G_(i)), ('eb_pot_candle', 0.11, 'Candle in a jar', 24, G_(i + 3)), ('eb_pot_cup', 0.15, 'Cup, stoneware', 26, G_(i + 5)), ('eb_pot_bowl', 0.27, 'Bowl, stoneware', 48, G_(i + 2)), ('eb_small_' + ('rabbit', 'cat', 'bear', 'mouse')[i % 4], 0.12, 'Small animal', 16), ('eb_pot_plate', 0.27, 'Plate, stoneware', 36, G_(i + 6)))]


def build(K):
    f = P.fixtures(K); m = dict(floor=K.mat('wood_floor', tint='#cfb391', rough=0.85), wall=K.mat('plaster_smooth', tint='#efe0c2'), clay=K.paint('#c2ae90', 0.8, name='clay'), black=K.paint('#1e1d1d', 0.5, name='black'), crate=K.mat('wood_ply', tint='#f0d3a4', rough=1.0), pale=K.mat('wood_oak', tint='#e4c79a', rough=0.95), sack=K.mat('canvas', tint='#f7e9cc'), white=K.paint('#f3efe6', 0.5), wire=K.paint('#17171a', 0.4, 0.5), metal=K.paint('#cfd0d2', 0.3, 0.8), walnut=K.mat('wood_walnut', rough=0.9))
    S.shell(K, Q['P'], m['floor'], m['wall'], m['clay'], Q['closed'], H=H, skirt=m['black'], skirt_h=0.12); K.box('pillar', -0.36, 6.15, 0, 0.36, 6.87, H, m['black'], 0.004); K.block(-0.36, 6.15, 0.36, 6.87, H)
    S.bay(K, 'fw_bay', BW, 2.30, ZS, m['black'], m['white'], deep=0.36, side=0.03, top=0.04, foot=0.10, toe=m['black'], board=0.024); right(K, m); beyond(K, m); left(K, m); back(K, m); middle(K, m); overhead(K, m, f); marks(K); S.knit(K); P.wear(K, 0.06); P.tidy(K)
    K.cam('a', (0.0, -5.2, 1.62), (0.0, 8.0, 1.45), 25); K.cam('b', (-0.6, 1.4, 1.58), (5.8, 5.6, 1.35), 22); K.cam('c', (1.0, 8.2, 1.55), (-5.4, 11.0, 1.15), 22); K.cam('d', (2.6, 3.4, 1.5), (5.8, 3.6, 1.15), 27); K.cam('e', (3.6, 15.0, 1.6), (-3.0, 2.0, 1.15), 22)


def right(K, m):      # sacking and butterflies, under them crates like a wall of open boxes
    x = W; K.box('sack', x - 0.012, 1.45, 1.55, x, 8.9, 3.25, m['sack']); r = K.rnd; C = ('#d94f7a', '#2f9ab0', '#e8853d', '#6cae75', '#7a5fb0', '#d8342b', '#f0b429', '#3f7fc4')
    for i in range(22): K.put('eb_butterfly', x - 0.018, 1.85 + (i % 11) * 0.66 + r.uniform(-0.12, 0.12), 2.62 + (0.40 if i % 2 else -0.18) * r.uniform(0.6, 1.0) - (0.30 if i > 10 else 0), h=270, solid=False, tint=C[(i * 3) % 8], s=r.uniform(1.0, 1.7))
    def crate(K, w=0.62, h=0.40, d=0.36, t=0.014):      # open to the front, slats on its back and its sides
        [D.plank(K, 'end', a, -d, 0, a + t, 0, h, m['crate'], 0.002, axis=1) for a in (-w / 2, w / 2 - t)]; [D.plank(K, 'slat', -w / 2 + t, y0, z0, w / 2 - t, y1, z1, m['crate'], 0.002, axis=0) for y0, y1, z0, z1 in ((-d, -d * 0.52, 0, t), (-d * 0.48, 0, 0, t), (-d, -d * 0.52, h - t, h), (-d * 0.48, 0, h - t, h), (-t, 0, 0.03, h * 0.46), (-t, 0, h * 0.54, h - 0.03))]
    K.own('fw_crate', crate); K.block(x - 0.42, 1.5, x, 8.85, 1.5); K.box('plinth', x - 0.44, 1.5, 0, x, 8.85, 0.40, m['pale'], 0.005)
    for i in range(11):
        y = 1.86 + i * 0.66; R = S.Rack(K, 'C%d' % i, 'shelf', x - 0.48, y, 90, 1.0, 0.62)
        for j in range(3 if i % 4 != 2 else 2):
            z = 0.40 + j * 0.402; K.put('fw_crate', x - 0.02 - 0.03 * ((i + j) % 2), y, z, h=270, solid=False); L = [H_, T.PLUSH, T.CARDS, H_[3:] + H_[:3], T.KIDS[1:], T.TINS][(i + j * 2) % 6]; S.fill(K, (x - 0.22, y + 0.28), 90, z + 0.015, 0.57, T.turn(L, i * 2 + j), rack=R, every=0.95)
        S.fill(K, (x - 0.22, y + 0.30), 90, 0.40 + (3 if i % 4 != 2 else 2) * 0.402, 0.60, T.turn(H_ + T.PLUSH[:4], i * 3), rack=R, every=0.9); R.done()


def beyond(K, m):      # the right wall behind the crates: more black frames, then prints over a low case
    x = W; T.wall_of(K, 'fw_bay', (x, 9.45 + 3 * BW), 90, 3, BW, ZS, lambda i, j: [T.CARDS, H_, T.TINS, T.PLUSH, H_][(i * 3 + j * 2) % 5], 'Q', 0.36, lm=1600, k=3300, high=2.7, small=H_)
    for i, a in enumerate(('art4', 'art2')): D.picture(K, 'print', a, (x, 14.75 + i * 1.12), (x, 13.75 + i * 1.12), 1.35, 2.15, out=0.015, frame=m['pale'], wide=0.03)


def left(K, m):      # black frames with pale boards; two pictures; a glass front of small squares belongs to the window
    T.wall_of(K, 'fw_bay', (-W, 1.6), 270, 7, BW, ZS, lambda i, j: [H_ * 2, T.TINS, T.CARDS, T.PLUSH, T.CALENDARS, H_ * 2, T.KIDS][(i * 2 + j * 3) % 7], 'L', 0.36, lm=1600, k=3300, high=2.7, small=H_)
    for i, (y, a) in enumerate(((11.2, 'art1'), (12.6, 'art2'), (14.0, 'art3'))): D.picture(K, 'print', a, (-W, y), (-W, y + 0.95), 1.35, 2.15, out=0.015, frame=m['pale'], wide=0.03)
    K.box('low', -W, 10.7, 0.08, -W + 0.46, 15.2, 0.86, m['pale'], 0.005); K.box('low_top', -W, 10.68, 0.86, -W + 0.48, 15.22, 0.895, m['walnut'], 0.004); K.block(-W, 10.7, -W + 0.48, 15.2, 0.9); [T.heap(K, -W + 0.25, y, 0.895, 1.3, 0.36, T.turn(H_, i * 2), 'P%d' % i, 270, 1) for i, y in enumerate((11.5, 13.0, 14.5))]


def back(K, m):      # the counter with jewelry under glass, behind it shelves and black boards with white words
    x0, x1, y0, y1 = -1.2, 3.2, 13.6, 14.25; K.box('case', x0, y0, 0.08, x1, y1, 0.86, m['walnut'], 0.005); K.box('case_toe', x0 + 0.05, y0 + 0.05, 0, x1 - 0.05, y1 - 0.05, 0.08, m['black']); K.block(x0, y0, x1, y1, 1.0); K.box('velvet', x0 + 0.02, y0 + 0.02, 0.86, 1.4, y1 - 0.02, 0.875, m['black']); S.glass_box(K, (x0 + 1.4) / 2, (y0 + y1) / 2, 0.875, 1.4 - x0 - 0.04, y1 - y0 - 0.04, 0.12, m['metal']); K.box('case_top', 1.4, y0 - 0.02, 0.86, x1 + 0.02, y1 + 0.02, 0.995, m['walnut'], 0.005, 2)
    R = S.Rack(K, 'J', 'case', 0.1, y0 - 0.05, 0, 0.9, 2.4); K.mark('mirror', 1.62, y1 - 0.1, 1.5, 180, w=0.3, hh=0.42); K.box('mirror', 1.46, y1 - 0.12, 1.25, 1.78, y1 - 0.10, 1.75, K.paint('#e9ecee', 0.02, 1.0), 0.004)
    for i, (k, n, d) in enumerate((('ear_stud', 'Studs, silver', 48), ('ear_hoop', 'Hoops, gold', 65), ('ear_drop', 'Drops of glass', 42), ('ear_pearl', 'Pearls, small', 58), ('ear_gem', 'Studs with a stone', 72), ('watch_classic', 'Watch, leather band', 140))): [R.put('ware_' + k, x0 + 0.24 + i * 0.40 + q * 0.12, y0 + 0.24 + 0.14 * (q % 2), 0.877, 180, n, d) for q in range(2)]
    R.done(); K.put('till', 2.35, 13.98, 0.995, h=0, solid=False); K.put('card_reader', 2.38, 13.70, 0.995, h=180, solid=False); K.mark('order', 2.35, 13.1, 0.995, 0, at=[2.35, 13.74]); K.mark('stand', 2.35, 14.7, 0, 180, role='clerk', counter=0.995); K.put('bag_paper', 2.95, 13.9, 0.995, h=170, solid=False)
    T.wall_of(K, 'fw_bay', (-2.0, DEEP), 0, 4, BW, ZS, lambda i, j: [H_ * 2, T.PLUSH, T.TINS, T.CARDS][(i + j) % 4], 'B', 0.36, lm=1600, k=3300, high=2.7, small=H_); S.heading(K, 'Made here', 0.48, DEEP, 0, 2.62, 0.30, out=0.02); K.box('board', -0.9, DEEP - 0.018, 2.56, 1.86, DEEP, 2.98, m['black'], 0.003); P.door(P.At(K, 4.55, DEEP, 180), -0.46, 0.46, 2.10, m['black'], m['metal'], frame=m['black'])


def middle(K, m):      # so full that one has to look where one walks: four rows of tables, wire stands with soft animals, open shelves, racks of cards
    def t(K, w=1.6, d=0.8, h=0.76): D.plank(K, 'top', -w / 2, -d / 2, h - 0.035, w / 2, d / 2, h, m['pale'], 0.004, 2, axis=0); [K.pipe('leg', [(x, y, h - 0.035), (x, y, 0)], 0.016, m['wire'], 8, res=1) for x in (-w / 2 + 0.06, w / 2 - 0.06) for y in (-d / 2 + 0.06, d / 2 - 0.06)]; D.plank(K, 'low', -w / 2 + 0.05, -d / 2 + 0.05, 0.22, w / 2 - 0.05, d / 2 - 0.05, 0.245, m['pale'], 0.003, axis=0)
    def wire(K):      # black wire: four posts, three floors of bars, a frame with a word on top
        [K.pipe('post', [(a, b, 0), (a, b, 1.55)], 0.009, m['wire'], 6, res=1) for a in (-0.45, 0.45) for b in (-0.24, 0.24)]; [K.pipe('rim', [(-0.45, b, 1.55), (0.45, b, 1.55)], 0.006, m['wire'], 5, res=1) for b in (-0.24, 0.24)]
        for z in LEVEL: [K.pipe('bar', [(-0.45, -0.24 + q * 0.08, z), (0.45, -0.24 + q * 0.08, z)], 0.003, m['wire'], 4, res=1) for q in range(7)]; [K.pipe('edge', [(-0.45, b, z + 0.05), (0.45, b, z + 0.05)], 0.004, m['wire'], 4, res=1) for b in (-0.24, 0.24)]
    def shelves(K):      # a black frame with pale boards, open to both sides
        [K.box('post', x - 0.015, y - 0.015, 0, x + 0.015, y + 0.015, 1.48, m['black'], 0.002, 1) for x in (-0.62, 0.62) for y in (-0.21, 0.21)]; [D.plank(K, 'board', -0.605, -0.225, z - 0.028, 0.605, 0.225, z, m['pale'], 0.003, axis=0) for z in OPEN]
    LEVEL, OPEN = (0.14, 0.60, 1.06), (0.16, 0.58, 1.00, 1.42); K.own('fw_table', t, solid=[[-0.8, -0.4, 0.8, 0.4, 0.76]]); K.own('fw_wire', wire, solid=[[-0.46, -0.25, 0.46, 0.25, 1.55]]); K.own('fw_open', shelves, solid=[[-0.64, -0.23, 0.64, 0.23, 1.6]]); small = [q for q in H_ if q[1] < 0.2]
    def table(i, x, y, h=90):      # on it a step with the tall things, before that small ones; below soft animals and baskets
        K.put('fw_table', x, y, h=180 + h); a, b = to(x, y, h, 0.0, 0.0); K.box('step', a - (0.17 if h == 90 else 0.66), b - (0.66 if h == 90 else 0.17), 0.76, a + (0.17 if h == 90 else 0.66), b + (0.66 if h == 90 else 0.17), 0.90, m['crate'], 0.003); T.heap(K, x, y, 0.90, 1.28, 0.20, T.turn([H_, T.CARDS[:1] + H_, T.WOOD + H_, T.PLUSH[:5] + H_][i % 4], i * 3), None, h, 1); T.heap(K, x, y, 0.245, 1.4, 0.6, T.turn(T.PLUSH + [('basket_wicker', 0.4)], i * 3), None, h, 1)
        for s in (0, 180): g = (h + s) % 360; c = to(x, y, g, -0.28); T.heap(K, *c, 0.76, 1.46, 0.18, T.turn(small, i * 5 + s // 90), 'T%d%s' % (i, 'ab'[s > 0]), g, 1)
    def stand(i, x, y, h=0): K.put('fw_wire', x, y, h=h); [T.heap(K, x, y, z + 0.004, 0.86, 0.44, T.turn(T.PLUSH, i * 4 + j * 3), 'W%d' % i if j == 1 else None, h, 2) for j, z in enumerate(LEVEL)]
    def open_(i, x, y, h=90):
        K.put('fw_open', x, y, h=180 + h)
        for j, z in enumerate(OPEN): [T.heap(K, *to(x, y, (h + s) % 360, -0.10), z, 1.16, 0.18, T.turn([H_, small, T.TINS, T.CARDS[:1] + H_][(i + j) % 4], i * 4 + j * 2 + s // 90), 'O%d%s' % (i, 'ab'[s > 0]) if j == 2 else None, (h + s) % 360, 1) for s in (0, 180)]
    A, B = 3.86, 1.80; table(0, -A, 3.0); table(1, -B, 5.6); table(2, B, 3.0); table(3, A, 5.6); table(4, -A, 8.2); table(5, B, 8.2); table(6, -B, 10.8); table(7, A, 10.8); table(8, -A, 10.8); stand(0, -A, 5.6, 90); stand(1, B, 5.6, 90); stand(2, A, 8.2, 90); open_(0, -B, 8.2); open_(1, A, 3.0); open_(2, B, 10.8)
    x, y = -B, 3.0; K.turn('round', [[0.001, 1.000], [0.36, 1.000], [0.365, 1.006], [0.365, 1.024], [0.36, 1.03], [0.001, 1.03]], x, y, 0, m['black'], 32); K.pipe('round_leg', [(x, y, 0.02), (x, y, 1.0)], 0.03, m['black'], 12, res=1); K.turn('round_foot', [[0.25, 0], [0.25, 0.012], [0.04, 0.03], [0.001, 0.03]], x, y, 0, m['black'], 28); K.block(x - 0.33, y - 0.33, x + 0.33, y + 0.33, 1.03); R = S.Rack(K, 'RT', 'table', x, y - 0.42, 0, 1.03, 0.7, mid=(x, y))      # the high round table beside the way in
    for q in range(9): a = q / 9 * 2 * math.pi; e = small[(q * 4) % len(small)]; R.put(e[0], x + 0.24 * math.cos(a), y + 0.24 * math.sin(a), 1.03, math.degrees(a) + 90, *e[2:])
    R.done(); K.put('vase_branch' if D.have('vase_branch') else 'eb_pot_vase', x, y, 1.03, solid=False)
    for x, y in ((0.0, 4.2), (0.0, 8.9), (-0.72, 12.0)): K.put('rack_cards', x, y)
    x, y = 1.95, 1.05; [K.box('sign', x + a, y - 0.012, 0.02, x + a + 0.03, y + 0.012, 1.62, m['black'], 0.002, 1) for a in (-0.29, 0.26)]; [K.box('sign', x - 0.29, y - 0.012, z, x + 0.29, y + 0.012, z + 0.03, m['black'], 0.002, 1) for z in (0.42, 1.59)]; K.add('sign_print', [(x - 0.26, y - 0.008, 0.45), (x + 0.26, y - 0.008, 0.45), (x + 0.26, y - 0.008, 1.59), (x - 0.26, y - 0.008, 1.59)], [(0, 1, 2, 3)], K.slot('art5', 0.52, 1.14, 0.5)); K.box('sign_back', x - 0.26, y - 0.006, 0.45, x + 0.26, y + 0.006, 1.59, m['black']); K.box('sign_foot', x - 0.30, y - 0.16, 0, x + 0.30, y + 0.16, 0.02, m['black'], 0.003, 1); K.block(x - 0.3, y - 0.14, x + 0.3, y + 0.14, 1.6)      # a poster on a stand


def overhead(K, m, f):
    lens = K.glow('#ffe2b8', 13); lay = lambda x, L: P.track(K, (x, 1.0), (x, 15.6), H - 0.03, [((y - 1.0) / 14.6, (a, b, z), 1.0, d) for y, a, b, z, d in L], m['white'], lens, lm=9800, k=3250, deg=44)
    lay(-4.7, [(1.6 + i * 1.5, -W + 0.3, 1.9 + i * 1.5, (1.5, 0.9, 1.2)[i % 3], 46) for i in range(10)]); lay(4.7, [(1.5 + i * 1.45, W - 0.2, 1.8 + i * 1.45, (1.1, 2.6, 0.9)[i % 3], 46) for i in range(9)])
    lay(-2.8, [q for i, y in enumerate((3.0, 5.6, 8.2, 10.8)) for q in ((y - 0.9, -3.86, y, 0.8, 42), (y + 0.9, -1.80, y, 0.8, 42))]); lay(2.8, [q for i, y in enumerate((3.0, 5.6, 8.2, 10.8)) for q in ((y - 0.9, 1.80, y, 0.8, 42), (y + 0.9, 3.86, y, 0.8, 42))])
    lay(0.0, [(2.2, 0.1, 2.4, 0.0, 56), (3.4, 0.0, 4.2, 1.0, 46), (5.4, 0.1, 5.5, 0.0, 56), (7.9, 0.0, 8.9, 1.0, 46), (10.3, 0.1, 10.6, 0.0, 56), (12.7, -0.2, 13.8, 0.9, 42), (13.0, 0.8, 13.8, 0.9, 42), (13.3, 2.35, 13.8, 0.9, 42), (14.6, 0.4, 16.8, 1.4, 50), (14.9, 2.4, 16.8, 1.4, 50)])
    [D.plank(K, 'slat', 1.7, 0.10 + i * 0.16, H - 0.30, W - 0.05, 0.14 + i * 0.16, H - 0.16, m['pale'], 0.003, axis=0) for i in range(9)]; [K.box('slat_rail', x, 0.08, H - 0.16, x + 0.03, 1.46, H - 0.12, m['wire']) for x in (2.3, 3.8, 5.3)]
    [P.sprinkler(K, f, x, y, H) for x, y in ((-2.6, 5.0), (2.6, 5.4), (-2.6, 9.0), (2.6, 12.4))]; P.camera(K, f, 0.4, 12.6, H); P.smoke(K, f, 0.0, 10.0, H); P.exit_sign(P.At(K, 4.55, DEEP, 180), f, 0, 2.32)


def marks(K):
    K.mark('staff', 0, 0, 0, 0, top='#232325', legs='#2f3136')
    W_ = S.way(K); X, Y = (-4.92, -2.83, -0.85, 0.85, 2.83, 4.92), (1.75, 4.3, 6.9, 9.5, 12.3); W_((0.1, 0), (0.1, 1.75)); [W_(*[(x, y) for y in Y]) for x in X]; W_(*[(x, 1.75) for x in (*X[:3], 0.1, *X[3:])]); [W_(*[(x, y) for x in X[:3]]) for y in Y[1:]]; [W_(*[(x, y) for x in X[3:]]) for y in Y[1:]]; W_((-0.85, 6.9), (-0.7, 5.6), (0.0, 5.5), (0.7, 5.6), (0.85, 6.9)); W_((-0.85, 12.3), (0.0, 12.9), (0.85, 12.3)); W_((-4.92, 12.3), (-4.7, 13.6)); W_((-1.6, 15.6), (3.4, 15.6), staff=1)
    for x, y, h in ((-4.95, 3.6, 270), (-4.95, 7.8, 270), (4.95, 3.9, 90), (4.95, 7.4, 90), (-2.9, 3.2, 90), (1.05, 8.0, 90), (-2.75, 8.4, 90), (-4.8, 12.6, 270), (2.75, 5.4, 270), (0.2, 12.95, 0)): K.mark('idle', x, y, 0, h, role='browse')
    K.mark('idle', 2.35, 12.4, 0, 0, role='queue', n=1); K.mark('stand', -0.75, 1.7, 0, 170, role='clerk')
