# The toy store on the upper floor, after a photograph of it: narrow and deep like a drawer full of toys. Slate behind the threshold, then planks of red oak; white shelves on both sides up to where nobody reaches, full from the floor to the top and boxes piled on them as well; two rails with warm spots run the whole length under a ceiling of cream panels.
# Small bikes on the left behind the glass, a yellow rack of books on the right, in the middle a white block of shelves with games, behind it bins and stands with soft animals, low tables with wooden toys; at the far end the counter under an oval board.
import math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent)); import dining as D, parts as P, stores as S, toys as T
from dining import to

DEEP, H = 18.0, 3.35; Q = S.store('snapdoodle', DEEP, door=(-3.2, 3.2)); W = Q['P'][1][0]
ROOM = dict(w=Q['w'], d=DEEP, h=H, seed=83, front=Q['front'], panes=[], outline=Q['P'])
LOOKS = [dict(id='toys', suits=['toys'], letters=0, nameInk='#3c5a78', nameBack='#f6f4ee', st_words=dict(art='st_words', text=''), word=dict(ink='#3c7a4c', face='round', size=0.62, up=False))]
BW, DB, ZS = 1.20, 0.42, (0.12, 0.47, 0.82, 1.17, 1.50, 1.82, 2.13)


def build(K):
    f = P.fixtures(K); m = dict(slate=K.mat('out_lime', tint='#83766c', size=2.6), floor=K.mat('wood_floor', tint='#e6a56c', rough=0.7), wall=K.mat('plaster_smooth', tint='#f2dfbb'), ceil=K.mat('ceiling_tile', tint='#f9e6c6'), white=K.paint('#f6f4ee', 0.42, coat=0.15, name='white'), back=K.paint('#efeade', 0.6), black=K.paint('#232325', 0.5), pale=K.mat('wood_oak', tint='#ddb889', rough=0.95), yellow=K.paint('#f4c81f', 0.4, coat=0.2), metal=K.paint('#d2d4d6', 0.3, 0.8), red=K.paint('#cf3a2c', 0.4, coat=0.2), green=K.paint('#3c8a52', 0.45))
    S.shell(K, Q['P'], m['floor'], m['wall'], m['ceil'], Q['closed'], H=H); K.box('slate', -W, 0, 0.0005, W, 1.95, 0.004, m['slate']); K.box('strip', -W, 1.95, 0.0005, W, 1.985, 0.0055, m['metal'])
    shelves(K, m); front(K, m); middle(K, m); desk(K, m); overhead(K, m, f); marks(K); S.knit(K); P.wear(K, 0.06); P.tidy(K)
    K.cam('a', (0.0, -4.6, 1.6), (0.0, 8.0, 1.5), 25); K.cam('b', (-0.4, 1.0, 1.58), (-3.4, 7.0, 1.2), 22); K.cam('c', (2.5, 5.2, 1.55), (-0.2, 11.8, 1.05), 22); K.cam('d', (1.4, 3.4, 1.5), (3.7, 4.4, 1.2), 27); K.cam('e', (1.8, 15.0, 1.6), (-1.4, 2.0, 1.2), 22)


def shelves(K, m):
    S.bay(K, 'sd_bay', BW, 2.45, ZS, m['white'], m['back'], deep=DB, side=0.028, top=0.035, foot=0.10, toe=m['white'], board=0.026)
    # every board one kind, box beside box and box on box, red, yellow and orange above all; at the height of one's hands what one takes down
    LOUD = [('eb_set_h', 0.395), ('eb_set_b', 0.395), ('eb_games_d', 0.56), ('eb_set_d', 0.395), ('eb_games_g', 0.56), ('eb_set_g', 0.395), ('eb_games_c', 0.56), ('eb_set_b', 0.395), ('eb_set_e', 0.395), ('eb_set_h', 0.395), ('eb_sets_d', 0.80), ('eb_games_e', 0.56), ('eb_set_c', 0.395)]; n = len(LOUD)
    def menu(side):
        def f(i, j):
            k = (i + side * 5) % 7
            if j == 3: return [T.ONE * 3, T.WOOD * 2, T.PLUSH, T.ONE[2:] * 3][(i + side) % 4]
            if k == 3: return T.DOLLS if j in (2, 4) else [LOUD[(i * 3 + j) % n]]
            if k == 5: return T.PLUSH if j in (4, 5) else T.KIDS if j == 2 else [LOUD[(i + j) % n]]
            return [LOUD[(i * 4 + side * 3 + (j + (j > 3)) // 2) % n]]
        return f
    up = (2.45, [('eb_set_h', 0.395), ('eb_sets_b', 0.80), ('eb_games_d', 0.56), ('eb_set_b', 0.395), ('eb_pile_c', 0.32), ('eb_set_g', 0.395), ('eb_sets_d', 0.80)], 0.60)
    T.wall_of(K, 'sd_bay', (-W, 2.15), 270, 12, BW, ZS, menu(0), 'L', DB, top=up, full=True); T.wall_of(K, 'sd_bay', (W, 2.15 + 12 * BW), 90, 12, BW, ZS, menu(1), 'R', DB, top=up, full=True)


def front(K, m):      # what stands on the slate: small bikes on the left, the yellow rack on the right, between them the white block that greets one
    for x, y, h, c in ((-3.35, 0.62, 20, '#18a5a0'), (-3.25, 1.12, 12, '#d8342b'), (-3.40, 1.60, 4, '#18a5a0'), (-2.45, 0.85, 40, '#3f7fc4')): K.put('eb_bike', x, y, 0.004, h=h, solid=False, tint=c, s=0.86)
    K.block(-W, 0.35, -2.75, 1.85, 0.6); x0, y0 = 3.45, 1.55; K.box('rack_foot', x0 - 0.30, y0 - 0.30, 0.004, x0 + 0.30, y0 + 0.30, 0.10, m['yellow'], 0.006); K.box('rack', x0 - 0.05, y0 - 0.05, 0.10, x0 + 0.05, y0 + 0.05, 1.78, m['yellow'], 0.004); K.box('rack_head', x0 - 0.30, y0 - 0.02, 1.62, x0 + 0.30, y0 + 0.02, 1.86, m['yellow'], 0.01, 2); K.block(x0 - 0.3, y0 - 0.3, x0 + 0.3, y0 + 0.3, 1.8); S.heading(K, 'Kids', x0, y0 - 0.02, 0, 1.70, 0.07, out=0.003)
    for h in (0, 90, 180, 270):
        for j, z in enumerate((0.16, 0.46, 0.76, 1.06, 1.34)): K.box('rack_tray', *[sorted((a, b))[0] for a, b in zip(to(x0, y0, h, -0.17, -0.27), to(x0, y0, h, -0.05, 0.27))], z - 0.012, *[sorted((a, b))[1] for a, b in zip(to(x0, y0, h, -0.17, -0.27), to(x0, y0, h, -0.05, 0.27))], z, m['yellow']); [K.put('eb_book_' + 'ghghj'[(j + q + h // 90) % 5], *to(x0, y0, h, -0.12, (q - 1) * 0.172), z, h=(h + 180) % 360, solid=False) for q in range(3)]
    x, y, w, d, z = 0.0, 2.85, 1.94, 0.46, 0.98; K.box('block_back', x - w / 2, y - 0.01, 0.06, x + w / 2, y + 0.01, z - 0.03, m['back']); K.box('block_toe', x - w / 2 + 0.03, y - d / 2 + 0.04, 0, x + w / 2 - 0.03, y + d / 2 - 0.04, 0.06, m['white']); [D.plank(K, 'block', x + a - 0.018, y - d / 2, 0.0, x + a + 0.018, y + d / 2, z - 0.03, m['white'], 0.003, axis=2) for a in (-w / 2 + 0.018, 0.0, w / 2 - 0.018)]; [K.box('block_board', x - w / 2 + 0.03, y - d / 2 + 0.005, a - 0.028, x + w / 2 - 0.03, y + d / 2 - 0.005, a, m['white'], 0.002, 1) for a in (0.085, 0.53)]; K.box('block_top', x - w / 2 - 0.01, y - d / 2 - 0.01, z - 0.03, x + w / 2 + 0.01, y + d / 2 + 0.01, z, m['white'], 0.004); K.block(x - w / 2, y - d / 2, x + w / 2, y + d / 2, z)
    for h in (0, 180): S.fill(K, to(x, y, h, -0.12, -w / 2 + 0.05), h, 0.085, 0.90, [('eb_set_b', 0.395), ('eb_set_h', 0.395)]); S.fill(K, to(x, y, h, -0.12, 0.03), h, 0.085, 0.90, T.SETS[2:]); S.fill(K, to(x, y, h, -0.12, -w / 2 + 0.06), h, 0.53, 0.88, [('eb_games_d', 0.56), ('eb_pile_c', 0.29)]); S.fill(K, to(x, y, h, -0.12, 0.05), h, 0.53, 0.88, T.GAMES[3:])
    T.heap(K, x, y, z, 1.8, 0.40, [T.WOOD[2], T.ONE[0], T.WOOD[1], T.ONE[1], T.WOOD[0], T.ONE[0]], 'F', 0, 2)


def middle(K, m):      # stands and bins down the middle: soft animals on steps, a table with wooden toys, a shelf one walks round
    def steps(K, w=1.30, n=4):      # a stand with steps on both sides
        for j in range(n): a = 0.62 - j * 0.15; K.box('step', -w / 2 + j * 0.05, -a, j * 0.27, w / 2 - j * 0.05, a, (j + 1) * 0.27, m['white'], 0.006, 2)
    K.own('sd_steps', steps, solid=[[-0.65, -0.62, 0.65, 0.62, 1.08]])
    for i, y in enumerate((5.25,)):
        K.put('sd_steps', 0.0, y); R = [S.Rack(K, 'S%d%d' % (i, s), 'shelf', *to(0.0, y, h, -0.66), h, 0.8, 1.2) for s, h in enumerate((0, 180))]
        for s, h in enumerate((0, 180)):
            for j in range(4):
                n = 5 if j < 3 else 4
                for q in range(n): t = T.PLUSH[(i * 4 + s * 2 + j * 3 + q) % 15]; R[s].put(t[0], *to(0.0, y, h, -(0.62 - j * 0.15) + 0.085, (q - (n - 1) / 2) * 0.245), (j + 1) * 0.27, (h + 180) % 360 + K.rnd.uniform(-16, 16), *t[2:])
            if s: R[s].done()      # (before its front stands the table)
    def t(K, w=1.5, d=0.9, h=0.62): D.plank(K, 'top', -w / 2, -d / 2, h - 0.04, w / 2, d / 2, h, m['pale'], 0.006, 2, axis=0); [K.pipe('leg', [(x * (w / 2 - 0.12), y * (d / 2 - 0.12), h - 0.04), (x * (w / 2 - 0.05), y * (d / 2 - 0.05), 0)], 0.024, m['pale'], 10, res=1) for x in (-1, 1) for y in (-1, 1)]; D.plank(K, 'rim', -w / 2, -d / 2, h, w / 2, -d / 2 + 0.02, h + 0.035, m['pale'], 0.003, axis=0); D.plank(K, 'rim', -w / 2, d / 2 - 0.02, h, w / 2, d / 2, h + 0.035, m['pale'], 0.003, axis=0)
    K.own('sd_table', t, solid=[[-0.75, -0.45, 0.75, 0.45, 0.66]])
    K.put('sd_table', 0.0, 3.95, h=180); T.heap(K, 0.0, 3.95, 0.62, 0.80, 1.36, [T.WOOD[0], T.WOOD[2], T.WOOD[1], ('eb_model_house', 0.28), T.ONE[2], T.WOOD[2]], 'W', 90, 3); K.put('toy_horse', 1.12, 3.35, 0.0, h=150, solid=False)
    # from there to the counter two rows of white shelves, back to back, full on both sides, soft animals and boxes piled on them
    IW, IZ = 2.44, (0.10, 0.42, 0.72, 1.02); S.island(K, 'sd_island', IW, 1.30, IZ, m['white'], m['back'], deep=0.36, toe=m['white']); LOUD = [('eb_set_b', 0.395), ('eb_set_h', 0.395), ('eb_games_c', 0.56), ('eb_set_d', 0.395), ('eb_games_g', 0.56), ('eb_set_g', 0.395), ('eb_games_d', 0.56), ('eb_set_e', 0.395)]
    for i, (x, y) in enumerate([(x, y) for y in (7.15, 9.85, 12.55) for x in (-0.94, 0.94)]):
        S.put_island(K, 'sd_island', x, y, 90, IW, IZ, [[LOUD[(i * 3 + q) % 8]] for q in range(4)] + [T.ONE * 4, T.PLUSH], lambda s, j: 4 + (i + s) % 2 if j == 3 else (s + j + i) % 4, deep=0.36, rack='I%d' % i)
        if i % 3 == 1: T.heap(K, x, y, 1.30, 2.3, 0.62, T.turn(T.PLUSH, i * 4), None, 90, 2)
        else: [T.packed(K, to(x, y, h, -0.14, -IW / 2 + 0.06), h, 1.30, IW - 0.1, 0.30, [LOUD[(i * 5 + s) % 8]], i) for s, h in enumerate((90, 270))]
    for x, y in ((-1.35, 4.35), (1.45, 4.75), (-1.30, 5.60)):      # tall wire stands with small things
        K.turn('stand_foot', [[0.24, 0], [0.245, 0.012], [0.03, 0.03]], x, y, 0, m['black'], 24); K.pipe('stand', [(x, y, 0.02), (x, y, 1.72)], 0.014, m['black'], 10, res=1); K.block(x - 0.2, y - 0.2, x + 0.2, y + 0.2, 1.7)
        for j in range(5): z = 0.36 + j * 0.27; K.turn('stand_tray', [[0.05, z - 0.008], [0.20, z - 0.008], [0.21, z + 0.02], [0.205, z + 0.02], [0.196, z], [0.05, z]], x, y, 0, m['metal'], 24); [K.put('eb_blind_' + 'abcdef'[(j + q) % 6], x + 0.14 * math.sin(a), y + 0.14 * math.cos(a), z, h=math.degrees(a), solid=False) for q, a in enumerate((0.3 + j, 1.87 + j, 3.44 + j, 5.01 + j))]


def desk(K, m):      # across the far end: a white counter, shelves behind it, the oval board on two chains
    S.desk(K, -1.5, 15.6, 1.5, 16.2, 0, m['white'], m['pale'], m['black'], tills=(-0.75, 0.75), high=0.98); T.heap(K, 0.05, 15.75, 0.98, 0.7, 0.2, [T.ONE[0], T.ONE[1]], None, 0, 1)
    S.bay(K, 'sd_back', 1.20, 2.10, (0.90, 1.28, 1.66), m['white'], m['back'], deep=0.34, side=0.028, foot=0.10); [(K.put('sd_back', x, DEEP, h=180), [S.fill(K, (x - 0.56, DEEP - 0.20), 0, z, 1.12, T.turn((T.PLUSH, T.GAMES, T.DOLLS)[(i + j) % 3], i + j)) for j, z in enumerate((0.90, 1.28, 1.66))]) for i, x in enumerate((-2.45, -1.25, -0.05, 1.15))]; P.door(P.At(K, 2.85, DEEP, 180), -0.46, 0.46, 2.10, m['white'], m['metal'], frame=m['white'])
    n = 40; E = [(0.86 * math.cos(i / n * 2 * math.pi), 0.30 * math.sin(i / n * 2 * math.pi)) for i in range(n)]; y, z = 14.9, 2.66
    for s, c, a, b in ((1.0, m['green'], 0.0, 0.05), (0.93, m['white'], -0.006, 0.0)): V = [(x * s, y + a, z + v * s) for x, v in E] + [(x * s, y + b, z + v * s) for x, v in E]; K.add('oval', V, [tuple(range(n)), tuple(reversed(range(n, 2 * n)))] + [(i, n + i, n + (i + 1) % n, (i + 1) % n) for i in range(n)], c, uv=False)
    K.add('oval_name', [(-0.66, y - 0.0068, z - 0.15), (0.66, y - 0.0068, z - 0.15), (0.66, y - 0.0068, z + 0.15), (-0.66, y - 0.0068, z + 0.15)], [(0, 1, 2, 3)], K.slot('name', 1.32, 0.30, 0.5)); [K.pipe('chain', [(x, y + 0.02, z + 0.26), (x, y + 0.02, H)], 0.004, m['metal'], 5, res=1) for x in (-0.45, 0.45)]


def overhead(K, m, f):
    lens = K.glow('#ffe6c0', 13)
    for x, s in ((-1.75, -1), (1.75, 1)): P.track(K, (x, 0.7), (x, 9.0), H - 0.03, [((i + 0.5) / 9, (s * (W - 0.45), 1.5 + i * 0.92, (0.9, 1.7, 1.3)[i % 3]), 1.0, 58) for i in range(9)], m['white'], lens, lm=5800, k=3250, deg=58); P.track(K, (x, 9.1), (x, 17.3), H - 0.03, [((i + 0.5) / 9, (s * (W - 0.45), 9.6 + i * 0.90, (1.3, 0.9, 1.7)[i % 3]), 1.0, 58) for i in range(9)], m['white'], lens, lm=5800, k=3250, deg=58)
    for y in (3.0, 5.2, 7.8, 10.6, 13.2, 15.6): K.lamp('spot', 0.0, y, H - 0.02, lm=9000, k=3300, deg=96, soft=0.8, r=0.05, aim=(0.0, y + 0.01, 0.6)); S.lathe(K, 'can', [[0.001, H - 0.004], [0.062, H - 0.004]], 0.0, y, 0, K.glow('#ffeccf', 9), 24); S.lathe(K, 'can_rim', [[0.062, H - 0.006], [0.082, H - 0.005], [0.084, H]], 0.0, y, 0, m['white'], 24)
    [K.box('grille', -0.30, y - 0.30, H - 0.008, 0.30, y + 0.30, H, m['white'], 0.003, 1) for y in (4.1, 9.2, 14.4)]; [P.sprinkler(K, f, x, y, H) for x, y in ((0.9, 3.6), (-0.9, 7.0), (0.9, 11.9), (-0.9, 16.4))]; P.camera(K, f, 0.8, 15.0, H); P.exit_sign(P.At(K, 2.85, DEEP, 180), f, 0, 2.32)


def marks(K):
    K.mark('staff', 0, 0, 0, 0, top='#e9e4d8', legs='#3a4a5e', apron='#2f7d4a')
    W_ = S.way(K); [W_((0, 0), (s * 0.4, 1.4), (s * 1.6, 2.2), (s * 2.3, 3.4), (s * 2.4, 5.0), (s * 2.35, 6.3), (s * 2.35, 8.5), (s * 2.35, 11.2), (s * 2.3, 14.45), (s * 0.75, 14.6), (0, 14.45)) for s in (-1, 1)]; W_((0, 14.45), (0, 11.2), (0, 8.5), (0, 6.3)); [W_((-2.35, y), (0, y), (2.35, y)) for y in (6.3, 8.5, 11.2)]; W_((-2.9, 16.75), (1.9, 16.75), staff=1)
    for x, y, h in ((-2.8, 5.0, 270), (-2.8, 10.3, 270), (2.8, 6.9, 90), (2.8, 12.6, 90), (-1.75, 7.3, 90), (0.0, 9.8, 90), (1.75, 10.2, 270), (-2.8, 13.6, 270)): K.mark('idle', x, y, 0, h, role='browse')
    K.mark('idle', -0.75, 14.25, 0, 0, role='queue', n=1); K.mark('idle', -0.8, 13.95, 0, 20, role='queue', n=2); K.mark('stand', 1.9, 3.3, 0, 200, role='clerk')
