# The large bookstore at the corner of the lower floor, after a photograph of it: slate at the threshold, then planks the color of honey; bookcases of oak along every wall, over them a board with white letters that says what stands there; two such walls face whoever comes in, new books with their covers to the front, and leave the way open between them.
# Before them dark tables with piles of books, armchairs by the window on the left. Behind them low cases in rows, at the back on the right the corner for children, on the right in its own niche the counter. Overhead the open ceiling, all of it cream: beams, a round duct, pipes, and flat round lamps in rows.
import math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent)); import dining as D, parts as P, stores as S
from dining import to

DEEP, H = 24.0, 4.5; Q = S.store('barnes_noble', DEEP, door=(-1.2, 1.2)); O = Q['P']; X0, X1, X2, Y1 = O[0][0], O[1][0], O[3][0], O[2][1]      # its left wall, the glass on the right up to Y1, the wall on the right behind that
ROOM = dict(w=Q['w'], d=DEEP, h=H, seed=53, front=Q['front'], panes=[], outline=O)
OAK = '#cf9a60'; LOOKS = [dict(id='oak', suits=['books'], letters=0, nameInk='#fbf7ee', st_words=dict(art='st_words', text=''), word=dict(ink='#fffaf0', face='montL', size=0.60))]
BW, ZS, HB, DB = 0.92, (0.15, 0.53, 0.90, 1.26, 1.61, 1.95), 2.28, 0.30      # a bookcase: how wide, its boards, how high, how deep
ONE = [('eb_book_a', 0.172, 'Novel “Low Clouds”', 28), ('eb_book_c', 0.172, 'Thriller “Cold Ferry”', 17), ('eb_book_b', 0.172, 'Novel “What the Tide Kept”', 28), ('eb_book_d', 0.172, 'Paperback “Orbit of Glass”', 19), ('eb_book_f', 0.172, 'Hiking guide “A Hundred Trails”', 22), ('eb_book_e', 0.172, 'Cookbook “Bread, Slowly”', 35), ('eb_book_i', 0.172, 'Comic “Star Courier 1”', 12)]
KIDS = [('eb_book_g', 0.172, 'Picture book “Good Night, Bear”', 18), ('eb_book_h', 0.172, 'Picture book “Fox Finds a Hat”', 18)]
F_ = lambda L: [('eb_faces_' + c, 0.86) for c in L]; B_ = lambda L: [('eb_spines_' + c, 0.43) for c in L]
SECT = {'New fiction': (F_('afagh'), B_('ab')), 'New & noteworthy': (F_('hbcfg'), B_('dg')), 'Fiction': (F_('af'), B_('abg')), 'Mystery': (F_('bg'), B_('bag')), 'Cooking': (F_('ch'), B_('dea')), 'Travel & nature': (F_('hc'), B_('ed')), 'History': (F_('hf'), B_('dcb')), 'Comics & manga': (F_('e'), B_('chh')), 'Kids': (F_('d'), B_('f')), 'Bestsellers': (F_('gafb'), B_('ag')), 'Our staff loves': (F_('fgh'), B_('bd')), 'Magazines': (F_('hgcf'), B_('h'))}


def build(K):
    f = P.fixtures(K); m = dict(oak=K.mat('wood_oak', tint=OAK, rough=0.95), back=K.mat('wood_oak', tint='#a9774a', rough=1.1), floor=K.mat('wood_floor', tint='#ecd5b2', rough=0.75), slate=K.mat('tile_slate', rough=0.9), wall=K.mat('plaster_smooth', tint='#f1e6cd'), cream=K.paint('#ece4d2', 0.7, name='cream'), dark=K.mat('wood_black', rough=0.8), toe=K.paint('#3a2a1e', 0.6), lit=K.glow('#ffe9c8', 3.0), black=K.paint('#1b1a1a', 0.45), metal=K.paint('#d9d9d6', 0.35, 0.4), gray=K.paint('#e6e6e2', 0.45))
    S.shell(K, O, m['floor'], m['wall'], m['cream'], Q['closed'], H=H, skirt=m['oak'], skirt_h=0.12, over=3.3); K.box('slate', -2.4, 0.0, 0.0005, 2.4, 2.30, 0.004, m['slate']); K.box('edge', -2.43, 0.0, 0.0005, 2.43, 2.33, 0.0025, m['black'])
    cases(K, m); tables(K, m); islands(K, m); corner(K, m); desk(K, m); overhead(K, m, f); marks(K); S.knit(K); P.wear(K, 0.07); P.tidy(K)
    K.cam('a', (0.0, -5.5, 1.64), (0.0, 9.0, 1.6), 26); K.cam('b', (-1.6, 1.4, 1.62), (4.6, 9.2, 1.35), 21); K.cam('c', (0.3, 8.7, 1.62), (-5.0, 20.0, 1.35), 21); K.cam('d', (-5.6, 5.8, 1.6), (-6.2, 9.0, 1.45), 26); K.cam('e', (11.6, 15.0, 1.6), (4.0, 23.6, 1.1), 21); K.cam('f', (8.6, 7.6, 1.62), (12.0, 13.0, 1.3), 22)


def cases(K, m):
    S.bay(K, 'bn_bay', BW, HB, ZS, m['oak'], m['back'], deep=DB, side=0.024, top=0.03, foot=0.10, toe=m['toe'], board=0.024)
    def row(a, h, n, words, id=None, own=False, lm=900):      # n bookcases from a on, over them the board with letters. words: [(what stands here, how many of them), ...]; id: books one can take
        i = 0
        for w, k in words:
            faces, backs = SECT[w]; L = KIDS if w == 'Kids' else ONE
            for q in range(k):
                x, y = to(a[0], a[1], h, 0, (i + 0.5) * BW); K.put('bn_bay', x, y, h=(h + 180) % 360); R = S.Rack(K, '%s%d' % (id, i), 'shelf', *to(x, y, h, -DB - 0.03), h, 1.26, BW - 0.06) if id else None; at = to(x, y, h, -0.15, -0.43)
                for j, z in enumerate(ZS):
                    if R and j in (2, 3): e = (i * 2 + j) % len(L); S.fill(K, to(x, y, h, -0.19, -0.43), h, z, 0.86, L[e:] + L[:e], rack=R)
                    elif j in ((1, 2, 3, 4) if own else (2, 3) if (i + j) % 3 else (3,)): S.fill(K, at, h, z, 0.87, [faces[(i * 2 + j * 3) % len(faces)]])
                    else: S.fill(K, at, h, z, 0.87, [backs[(i + j) % len(backs)], backs[(i * 2 + j + 1) % len(backs)]], every=0.985)
                R and R.done(); i += 1
            S.heading(K, w, *to(a[0], a[1], h, 0, (i - k / 2) * BW), h, HB + 0.055, 0.30, out=DB + 0.033)
        L = n * BW; p, q = to(a[0], a[1], h, 0, 0), to(a[0], a[1], h, -DB - 0.03, L); D.plank(K, 'board_top', min(p[0], q[0]), min(p[1], q[1]), HB, max(p[0], q[0]), max(p[1], q[1]), HB + 0.41, m['oak'], 0.004, 2, axis=0 if h % 180 == 0 else 1); u = h % 180 == 0
        for g in range(round(L / 2.76)): K.lamp('panel', *to(a[0], a[1], h, -DB - 0.62, (g + 0.5) * 2.76), 3.1, lm=lm * 2, k=3500, w=2.4 if u else 0.08, d=0.08 if u else 2.4, aim=(*to(a[0], a[1], h, -0.1, (g + 0.5) * 2.76), 1.0))
    row((X0, 5.10), 270, 20, [('Magazines', 4), ('Travel & nature', 5), ('Cooking', 5), ('History', 6)]); row((X0 + 0.55, DEEP), 0, 12, [('Fiction', 6), ('Mystery', 6)]); row((3.9, DEEP), 0, 10, [('Kids', 6), ('Comics & manga', 4)], id='K'); row((X2, DEEP - 0.55), 90, 9, [('Kids', 5), ('Comics & manga', 4)]); row((X2, 9.62 + 2 * BW), 90, 2, [('Our staff loves', 2)], own=True)
    # the two walls that face the door, one more row on their backs
    for x, w, id in ((X0 + 1.62, 'New fiction', 'N'), (3.05, 'New & noteworthy', 'W')):
        n = 6; y = 9.05; row((x, y), 0, n, [(w, n)], id=id, own=True, lm=1250); row((x + n * BW, y), 180, n, [(('Bestsellers', 'Our staff loves')[id == 'W'], n)], own=True); K.block(x, y - DB, x + n * BW, y + DB, HB + 0.4)
        for s in (x - 0.028, x + n * BW): D.plank(K, 'cheek', s, y - DB - 0.03, 0, s + 0.028, y + DB + 0.03, HB + 0.41, m['oak'], 0.003, axis=2)


def tables(K, m):      # dark tables: books in piles, one of them standing on top of each second pile
    def t(K, w=1.52, d=0.86, h=0.76): D.plank(K, 'top', -w / 2, -d / 2, h - 0.045, w / 2, d / 2, h, m['dark'], 0.004, 2, axis=0); [D.plank(K, 'leg', x, y, 0, x + 0.07, y + 0.07, h - 0.045, m['dark'], 0.003, axis=2) for x in (-w / 2, w / 2 - 0.07) for y in (-d / 2, d / 2 - 0.07)]; D.plank(K, 'low', -w / 2 + 0.02, -d / 2 + 0.02, 0.20, w / 2 - 0.02, d / 2 - 0.02, 0.235, m['dark'], 0.003, axis=0)
    K.own('bn_table', t, solid=[[-0.76, -0.43, 0.76, 0.43, 0.76]]); r = K.rnd; ST = 'abcdef'; k = 0
    for i, (x, y, h) in enumerate(((-3.55, 4.10, 8), (3.45, 4.20, -7), (-3.35, 6.35, -5), (3.35, 6.40, 6), (6.65, 4.55, 0), (6.60, 6.75, -9), (0.0, 6.0, 0), (0.0, 11.7, 0), (0.1, 14.2, 90), (0.1, 17.2, 90), (0.2, 20.2, 90))):
        K.put('bn_table', x, y, h=180 + h); R = S.Rack(K, 'T%d' % i, 'table', *to(x, y, h, -0.47), h % 360, 0.76, 1.4, mid=(x, y))
        for a in range(4):
            for b in (-1, 1):
                s = ST[(a + i * 2 + (b > 0) * 3) % 6]; p = to(x, y, h, b * 0.20, (a - 1.5) * 0.355); K.put('eb_stack_' + s, *p, 0.76, h=(h + 180) % 360 + r.uniform(-4, 4), solid=False); g = (4 + ST.index(s) % 3) * 0.027
                if (a + b + i) % 3 == 0: q = ONE[(k + i) % 7]; R.put(q[0], *p, 0.76 + g - 0.002, (h + 180) % 360 + r.uniform(-6, 6), q[2], q[3]); k += 1
        for a in range(3): K.put('eb_spines_' + 'abdeg'[(a + i) % 5], *to(x, y, h, -0.20, (a - 1) * 0.45), 0.235, h=(h + 180) % 360, solid=False)
        R.done()
    for i, (x, y, h, p) in enumerate(((-8.65, 1.95, 40, 'chair_lounge'), (-6.15, 1.95, 320, 'chair_lounge'), (-7.40, 4.55, 184, 'armchair_leather'))): K.put(p, x, y, h=h); s = to(x, y, h, 0.62); K.mark('seat', x, y, 0.42, h % 360, sort='sofa', at=[round(s[0], 3), round(s[1], 3)])
    if D.have('table_side'): K.put('table_side', -7.40, 2.85)
    for x in (-1.36, 1.36):      # what rings when a book has not been paid for
        K.box('gate', x - 0.03, 0.62, 0, x + 0.03, 1.12, 0.09, m['gray'], 0.01, 2); [K.box('gate', x - 0.018, y - 0.028, 0.08, x + 0.018, y + 0.028, 1.50, m['gray'], 0.012, 2) for y in (0.66, 1.08)]; K.box('gate', x - 0.018, 0.64, 1.42, x + 0.018, 1.10, 1.50, m['gray'], 0.012, 2); K.block(x - 0.03, 0.62, x + 0.03, 1.12, 1.5)
    if D.have('basket_big'): K.put('basket_big', -2.05, 0.95, solid=False)


def islands(K, m):      # low cases one can look over, open to both sides, in two blocks behind the walls of new books
    zs = (0.15, 0.52, 0.88); S.island(K, 'bn_island', 2.66, 1.24, zs, m['oak'], m['back'], deep=0.29, toe=m['toe'], top=m['oak']); n = 0; T = [B_('abdeg'), F_('afbghc')]
    for x in (-6.55, -3.35):
        for y in (12.6, 14.7, 16.8, 18.9, 21.0):
            S.put_island(K, 'bn_island', x, y, 0, 2.66, zs, T, lambda s, j, n=n: 1 if j == 2 or (j == 1 and (s + n) % 2) else 0, deep=0.29); [K.put('eb_book_' + 'abcdefij'[(n * 3 + q * 2) % 8], x - 0.9 + q * 0.62, y + (0.10 if q % 2 else -0.10), 1.24, h=180 * (q % 2) + K.rnd.uniform(-10, 10), solid=False) for q in range(4)]; n += 1
    for y in (12.9, 15.0): S.put_island(K, 'bn_island', 4.3, y, 0, 2.66, zs, [B_('dea'), F_('chf')], lambda s, j: 1 if j == 2 else 0, deep=0.29); [K.put('eb_heap_' + 'abc'[q], 3.5 + q * 0.75, y, 1.24, h=180 + 9 * q, solid=False) for q in range(3)]


def corner(K, m):      # for children: a round rug, a low table with small stools, shelves no higher than a child, toys on them
    x, y = 8.0, 19.4; c = K.paint('#ffffff', 0.45, slot='tint'); four = (0.8, 2.37, 3.94, 5.51)
    if D.have('rug_round'): K.put('rug_round', x, y, 0.001, s=1.7, solid=False)
    K.own('bn_low', lambda K: (K.turn('top', [[0.001, 0.47], [0.46, 0.47], [0.475, 0.478], [0.475, 0.492], [0.46, 0.50], [0.001, 0.50]], 0, 0, 0, m['oak'], 40), [K.pipe('leg', [(0.30 * math.cos(a), 0.30 * math.sin(a), 0.48), (0.38 * math.cos(a), 0.38 * math.sin(a), 0.0)], 0.020, m['oak'], 10, res=1) for a in four]), solid=[[-0.42, -0.42, 0.42, 0.42, 0.5]])
    K.own('bn_tiny', lambda K: (K.turn('seat', [[0.001, 0.27], [0.145, 0.27], [0.155, 0.28], [0.155, 0.295], [0.145, 0.30], [0.001, 0.30]], 0, 0, 0, c, 28), [K.pipe('leg', [(0.09 * math.cos(a), 0.09 * math.sin(a), 0.275), (0.13 * math.cos(a), 0.13 * math.sin(a), 0.0)], 0.013, m['oak'], 8, res=1) for a in four]), solid=[[-0.14, -0.14, 0.14, 0.14, 0.3]])
    for i, (a, b) in enumerate(((x - 0.75, y + 0.1), (x + 0.95, y - 0.35))):
        K.put('bn_low', a, b); [K.put('bn_tiny', a + 0.68 * math.cos(q), b + 0.68 * math.sin(q), tint=('#e4572e', '#3f8fb5', '#f2b134', '#5cab6b')[j]) for j, q in enumerate((0.4 + i, 2.2 + i, 4.1 + i, 5.4 + i)) if (i, j) != (1, 2)]; K.put('book_open', a, b - 0.08, 0.50, h=170, solid=False); K.put('toy_blocks' if D.have('toy_blocks') else 'eb_book_h', a + 0.12, b + 0.2, 0.50, h=200, solid=False)
    zs = (0.12, 0.46); S.island(K, 'bn_child', 1.90, 0.80, zs, m['oak'], m['back'], deep=0.27, toe=m['toe'])
    for i, (a, b, h) in enumerate(((5.2, 18.0, 90), (5.2, 20.6, 90), (8.3, 16.9, 0), (11.0, 17.4, 0))):
        S.put_island(K, 'bn_child', a, b, h, 1.90, zs, [B_('f'), F_('d'), KIDS], lambda s, j: 2 if j else 0, deep=0.27, rack='C%d' % i)
        for q in range(4): K.put(('plush_bear', 'plush_rabbit', 'plush_orca', 'plush_dino')[(q + i) % 4], *to(a, b, h, 0.02, (q - 1.5) * 0.44), 0.80, h=(h + 180) % 360 + K.rnd.uniform(-25, 25), solid=False, tint=('#b9825a', '#f1e9df', '#3b4a5c', '#6cae75')[(q + i) % 4])


def desk(K, m):      # in its own niche on the right, seen from the concourse too
    x0, x1, y0, y1 = 9.95, 13.0, 12.1, 12.75; S.desk(K, x0, y0, x1, y1, 0, m['oak'], m['dark'], m['toe'], tills=(10.75, 12.15), high=0.97); [K.box('rib', x0 + 0.2 + i * 0.38, y0 - 0.006, 0.10, x0 + 0.205 + i * 0.38, y0, 0.92, m['toe']) for i in range(8)]; K.put('eb_cards_a', 11.45, y0 + 0.12, 0.97, h=180, solid=False, s=0.8); yb = 14.55
    K.box('screen', 9.55, yb, 0, X2, yb + 0.10, 2.70, m['oak'], 0.004); K.block(9.55, yb, X2, yb + 0.10, 2.7); S.heading(K, 'Cashier', 11.45, yb, 0, 2.30, 0.30, out=0.003)
    zs = (0.90, 1.30, 1.70); S.bay(K, 'bn_gift', 1.18, 2.10, zs, m['oak'], m['back'], deep=0.28, side=0.024, foot=0.10, toe=m['toe']); G = [[('eb_cards_a', 0.575), ('eb_cards_b', 0.575)], [('eb_calendars_a', 0.88)], [('eb_puzzles_b', 0.715)]]
    for i in range(3): x = 10.2 + i * 1.18; K.put('bn_gift', x, yb, h=180); [S.fill(K, (x - 0.55, yb - 0.15), 0, z, 1.12, G[(i + j) % 3]) for j, z in enumerate(zs)]


def overhead(K, m, f):      # all painted in one color: beams, a duct, pipes; under them flat round lamps on thin rods
    for i in range(10): y = 1.2 + i * 2.5; w = X1 if y < Y1 else X2; [K.box('beam', X0, y - a, z0, w, y + a, z1, m['cream']) for a, z0, z1 in ((0.045, H - 0.34, H - 0.32), (0.012, H - 0.32, H - 0.02), (0.045, H - 0.02, H))]
    A = P.At(K, 0, 0, 180, 0); [P.duct(A, [(-x, -0.9, 3.86), (-x, -23.2, 3.86)], r, m['cream'], m['cream'], hang=H) for x, r in ((-5.2, 0.23), (6.9, 0.19))]; [K.pipe('pipe', [(x, 0.4, H - 0.42), (x, DEEP - 0.1, H - 0.42)], r, m['cream'], 10, res=1) for x, r in ((-1.9, 0.024), (-1.78, 0.016), (2.4, 0.030))]
    def lamp(K): S.lathe(K, 'lit', [[0.001, 0.002], [0.246, 0.002]], 0, 0, 0, m['lit'], 28); S.lathe(K, 'pan', [[0.245, 0.0], [0.262, 0.0], [0.266, 0.004], [0.266, 0.040], [0.258, 0.050], [0.05, 0.062], [0.006, 0.075]], 0, 0, 0, m['gray'], 28); K.pipe('rod', [(0, 0, 0.07), (0, 0, 1.02)], 0.006, m['gray'], 8, res=1)
    K.own('bn_lamp', lamp)
    for i in range(7):
        for x in (-8.0, -3.4, 0.0, 3.4, 8.2, 11.6):
            y = 2.3 + i * 3.4
            if x < 9 or y > 10: K.put('bn_lamp', x, y, H - 1.02, solid=False); K.lamp('panel', x, y, H - 1.04, lm=3900, k=3600, w=0.4, d=0.4)
    lens = K.glow('#ffe7c4', 13); [P.track(K, (a, 6.6), (b, 6.6), 3.72, [((i + 0.5) / 4, (a + (b - a) * (i + 0.5) / 4, 8.7, 1.3), 1.0, 40) for i in range(4)], m['gray'], lens, lm=2700, k=3500, deg=40, top=H) for a, b in ((X0 + 1.9, -2.9), (3.3, 8.3))]
    P.track(K, (-4.2, 2.9), (4.2, 2.9), 3.72, [(0.08, (-3.55, 4.1, 0.8), 1.1, 38), (0.30, (-3.3, 6.2, 0.8), 1.0, 34), (0.50, (0.0, 6.0, 0.8), 1.2, 34), (0.70, (3.3, 6.2, 0.8), 1.0, 34), (0.92, (3.45, 4.2, 0.8), 1.1, 38)], m['gray'], lens, lm=2700, k=3500, deg=38, top=H)
    [P.sprinkler(K, f, x, y, H - 0.42) for x, y in ((-1.9, 4.0), (-1.9, 9.8), (-1.9, 16.0), (2.4, 12.6), (2.4, 19.0))]; P.camera(K, f, 9.2, 10.4, H - 0.34); P.exit_sign(P.At(K, 2.45, DEEP, 180), f, 0, 2.9); P.door(P.At(K, 2.45, DEEP, 180), -0.46, 0.46, 2.12, m['oak'], m['metal'], frame=m['oak'])


def marks(K):
    K.mark('staff', 0, 0, 0, 0, top='#3c4a40', legs='#34363c')
    W_ = S.way(K); W_((0, 0), (0, 2.4), (-1.75, 4.4), (-1.55, 7.6), (0.0, 9.0), (0.0, 10.4), (-1.35, 10.55), (-1.35, 14.2), (-1.35, 17.2), (-1.35, 21.0), (-1.35, 22.9)); W_((0, 2.4), (1.75, 4.4), (1.55, 7.6), (0.0, 9.0)); W_((-1.75, 4.4), (-1.6, 5.2), (-5.2, 5.2), (-5.4, 7.8)); W_((-5.2, 5.2), (-8.3, 5.4), (-8.75, 8.0), (-8.85, 11.0)); W_((1.75, 4.4), (1.6, 5.3), (4.95, 5.5), (8.3, 5.6), (8.6, 7.9), (8.95, 9.9), (10.75, 10.4)); W_((4.95, 5.5), (5.0, 7.7), (1.55, 7.6)); W_((-5.4, 7.8), (-1.55, 7.6))
    W_((-1.35, 10.55), (-4.8, 10.6), (-8.45, 10.9)); [W_((-1.35, y), (-4.8, y), (-8.45, y)) for y in (13.65, 15.75, 17.85, 19.95)]; W_((-8.45, 10.9), (-8.45, 22.6), (-4.8, 22.6), (-1.35, 22.9)); W_((0.0, 10.4), (1.6, 10.6), (1.6, 11.4), (1.6, 14.2), (1.6, 17.0), (1.9, 22.8), (-1.35, 22.9)); W_((1.6, 11.4), (6.6, 11.3), (8.95, 9.9)); W_((1.6, 17.0), (6.6, 16.0), (9.7, 15.9), (12.6, 15.9)); W_((6.6, 11.3), (6.6, 16.0)); W_((9.7, 15.9), (9.7, 17.6), (9.9, 21.3), (6.9, 21.6), (4.0, 22.3), (1.9, 22.8)); W_((9.9, 21.3), (12.4, 21.3), (12.4, 18.6)); W_((9.75, 13.6), (13.1, 13.6), staff=1)
    for x, y, h in ((-4.6, 8.2, 0), (-6.8, 8.2, 0), (4.5, 8.2, 0), (7.2, 8.2, 0), (-3.4, 5.25, 0), (3.4, 5.3, 180), (-8.9, 9.5, 270), (-8.9, 15.0, 270), (-8.9, 19.2, 270), (-3.4, 13.5, 180), (-6.4, 17.7, 180), (-4.0, 23.0, 0), (4.3, 13.9, 180), (6.0, 23.0, 0), (9.0, 21.9, 180), (12.5, 17.8, 90), (0.0, 10.85, 0)): K.mark('idle', x, y, 0, h, role='browse')
    K.mark('idle', 10.75, 10.85, 0, 0, role='queue', n=1); K.mark('idle', 10.70, 10.0, 0, 0, role='queue', n=2); K.mark('stand', 2.1, 9.9, 0, 200, role='clerk'); K.mark('stand', -1.15, 13.0, 0, 170, role='clerk'); K.mark('stand', 6.9, 18.05, 0, 40, role='clerk')
