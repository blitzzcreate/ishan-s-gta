# LUSH, Bellevue Square, level 1: a black room lit like a stage. Black walls with words in white chalk, old dark boards, a warm pale concrete floor; on the left leaning racks of crates full of bath balls, then bays of old wood
# with white tiles behind the shelves; in the middle a block of white tiles with basins under black lamps and an iron window frame that hangs before it, round it tables of crates; at the back the counter.
import math
import parts as P, stores as S, beauty as B, dining as D
from parts import At
Q = S.store('lush', 16.6); W, DEEP, H = Q['w'] / 2, 16.6, 3.95
ROOM = dict(w=Q['w'], d=DEEP, h=H, front=dict(Q['front'], door=[-3.0, 1.5], filled=1), panes=[], seed=23)
CH = dict(face='caveat', up=1, chalk=1, ink='#f3f1ea', back='#161617')
LOOKS = [dict(id='lush', cap='#141416', label='#17181a', ink='#f1efe8', trim='#8b8d8f', chalk1=dict(CH, text='bye bye,\nboring bathtimes...', back='#151515', rows=[0.75, 1]), chalk2=dict(CH, text='gifts\nwrapped by hand', rows=[1, 0.6]), chalk3=dict(CH, text='shampoo\nfor every head', rows=[1, 0.6]), chalk4=dict(CH, text='soap\nby the slice', rows=[1, 0.6]), chalk5=dict(CH, text='good skin\ncare', rows=[0.8, 1]),
    chalk6=dict(CH, text='shower\nup & sing', rows=[1, 0.8]), chalk7=dict(CH, text='fine fragrance', back='#151515'), chalk8=dict(CH, text='fresh, made by hand,\nmade this month', back='#151515'), chalk9=dict(CH, text='welcome!\ncome and try it', rows=[1, 0.55]))]
BOMB = ['#f2a9c4', '#8fd0e2', '#f4d35e', '#9adbb8', '#b79ad8', '#f29a5c', '#e8607e', '#5fa9d6', '#f6e3e6', '#7fc9a8']; SOAP = ['#d9a441', '#6fae7a', '#c96a8a', '#7fb3c9', '#e3c9a0', '#8a5fa0', '#d9773f', '#3f7f78', '#efe6cf']; WRAP = ['#e5486a', '#f2b632', '#3aa6a0', '#8a4fb0', '#e8743a', '#f08fb0', '#5aa84a', '#2f7fc0']
BALLS = ['Bath ball, rose', 'Bath ball, sea', 'Bath ball, lemon', 'Bath ball, mint', 'Bath ball, violet', 'Bath ball, orange', 'Bubble bar, berry', 'Bath ball, blue sky', 'Bath milk ball', 'Bath ball, pine']
HAIR = [('bt_pump', 0.25, ['#17181a'], 'Shampoo, sea salt', 26), ('pot_black', 0.31, ['#f3f1ea', '#f2d7b0', '#cfe3d4'], 'Hair treatment', 24), ('bt_flask', 0.29, ['#1b1c1f', '#3a2418'], 'Shower gel', 22), ('soap_loaf', 0.36, SOAP, 'Shampoo bar', 14)]
SKIN = [('pot_black', 0.31, ['#f3f1ea', '#f6d9de', '#d9e8cf'], 'Face mask, fresh', 17), ('pot_black', 0.31, ['#f3f1ea', '#f1e3b0'], 'Moisturizer', 32), ('bt_flask', 0.29, ['#1b1c1f'], 'Toner water', 14), ('bt_drop', 0.25, ['#1b1c1f'], 'Face oil', 28)]
SHOW = [('bt_flask', 0.29, ['#8a2f4a', '#2f6f6a', '#c98a2a', '#4a3a78', '#a8432f'], 'Shower gel', 22), ('bt_pump', 0.25, ['#17181a'], 'Body lotion', 29), ('soap_loaf', 0.36, SOAP, 'Soap, 100 g', 9)]


def build(K):
    m = dict(K=K, T=At(K), f=P.fixtures(K), black=K.paint('#1b1b1c', 0.75), jet=K.paint('#141415', 0.45), floor=K.mat('concrete_floor', tint='#c6ae86', rough=0.5), ceil=K.paint('#241f1c', 0.9), old=K.mat('wood_floor_worn', tint='#ffffff', rough=0.95), dark=K.mat('wood_floor_worn', tint='#bfa090', rough=0.95), pale=K.mat('wood_oak', tint='#dcae78', rough=0.95), tile=K.mat('tile_white', tint='#f3efe6'), steel=K.paint('#b9bcbf', 0.3, 1.0), white=K.paint('#eceae4', 0.4))
    for part in (goods, shell, racks, bays, right, basin, crates, tables, counter, overhead): part(**m)
    ways(K); B.brighter(K, 1.55); P.wear(K, 0.12); P.tidy(K)
    K.cam('a', (-0.6, 0.5, 1.62), (0.6, 9.0, 1.25), 19); K.cam('b', (4.4, 1.6, 1.62), (-5.4, 7.2, 1.3), 20); K.cam('c', (-4.2, 13.2, 1.62), (3.0, 3.5, 1.2), 19); K.cam('d', (-3.5, 3.6, 1.55), (-6.0, 3.9, 1.1), 22); K.cam('e', (0.9, 8.1, 1.62), (5.9, 6.6, 1.35), 20); K.cam('f', (-0.6, 10.4, 1.6), (0.6, 16.6, 1.5), 21); K.cam('w', (-1.2, -4.0, 1.62), (0.2, 6.0, 1.4), 24); K.cam('g', (0.6, 10.2, 1.5), (2.35, 11.6, 0.85), 28)


def goods(K, steel, **_):      # what only this store has: a present tied in a cloth, a steel bowl
    def knot(A):
        c = K.paint('#ffffff', 0.7, slot='tint'); a, h = 0.085, 0.105; A.mesh('cloth', [(sx * a * k, sy * a * k, z) for k, z in ((1, 0), (1.02, h * 0.72), (0.62, h), (0.16, h * 1.16)) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [(j * 4 + i, j * 4 + (i + 1) % 4, j * 4 + 4 + (i + 1) % 4, j * 4 + 4 + i) for j in range(3) for i in range(4)], c, smooth=True, sharp=50)
        for t in (0.4, 2.0, 3.5, 5.1): x, y = math.cos(t), math.sin(t); A.mesh('ear', [(0, 0, h * 1.10), (x * 0.075 - y * 0.026, y * 0.075 + x * 0.026, h * 1.42), (x * 0.100, y * 0.100, h * 1.22), (x * 0.075 + y * 0.026, y * 0.075 - x * 0.026, h * 1.30)], [(0, 1, 2), (0, 2, 3), (2, 1, 0), (3, 2, 0)], c)
    P.own(K, 'gift_knot', knot, lm=0)
    P.own(K, 'bowl_steel', lambda A: A.turn('well', [[0.055, 0.0], [0.10, 0.012], [0.155, 0.06], [0.175, 0.115], [0.180, 0.118], [0.172, 0.115], [0.150, 0.062], [0.095, 0.018], [0.0, 0.012]], 0, 0, 0, steel, 22), lm=0)


def shell(K, floor, black, ceil, jet, **_):
    B.hall(K, Q['P'], floor, black, ceil, jet, 0.12, closed=Q['closed'], H=H); B.sign(At(K, -W, 0, 90), 'chalk1', 3.35, 2.86, 3.5, 1.25, -0.004); B.sign(At(K, W, 0, 270), 'chalk7', -9.9, 3.10, 2.9, 0.62, -0.004)


def racks(K, old, dark, **_):      # two ladders that lean on the wall, five boards for crates between them
    def lean(A):
        for x in (-0.47, 0.47): A.mesh('rail', [(x + s * 0.020, y + b, z) for z, y in ((0.0, -0.56), (2.02, -0.09)) for s, b in ((-1, -0.045), (1, -0.045), (1, 0.045), (-1, 0.045))], [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)], old)
        for z in (0.28, 0.63, 0.98, 1.33, 1.66): y = -0.56 + (z / 2.02) * 0.47; A.box('board', -0.45, y - 0.13, z - 0.022, 0.45, y + 0.24, z, dark, 0.002, 0)
    P.own(K, 'rack_lean', lean, solid=[[-0.5, -0.66, 0.5, 0, 2.0]])
    for n in range(3):
        y = 2.05 + n * 1.18; K.put('rack_lean', -W + 0.04, y, h=90); R = S.Rack(K, 'A%d' % n, 'shelf', -W + 0.74, y, 270, 1.0, 0.95)
        for i, z in ((2, 0.98), (3, 1.33), (1, 0.63), (4, 1.66), (0, 0.28)):
            x = -W + 0.04 + 0.56 - (z / 2.02) * 0.47 - 0.02
            for s in (-1, 1): k = (n * 4 + i * 2 + (s > 0)) % 10; R.put('bomb_crate', x, y + s * 0.215, z, 90, BALLS[k], 7 + k % 3, BOMB[k], s=0.98)
        R.done()


ZS = (0.78, 1.16, 1.50, 1.84); BW = 1.30      # the shelves of a bay of old boards, over a cupboard; a field for the chalk above them; how wide a bay is


def bays(K, old, dark, tile, jet, **_):
    B.case(K, 'bay_tile', BW, 2.78, list(ZS), old, tile, deep=0.36, side=0.045, thick=0.04, base=dict(h=0.78, deep=0.44, mat=dark, top=old, doors=2, toe=0.08, dark=dark)); y0 = 5.95; A = At(K, -W, 0, 90)
    gift = [('gift_knot', 0.20, WRAP, 'Gift, wrapped', 45), ('gift_knot', 0.20, WRAP, 'Gift, wrapped', 45), ('box_low', 0.27, WRAP, 'Gift box', 38)]; B.run(K, 'bay_tile', (-W, y0), 270, 6, BW, ZS, lambda i, j: (gift, HAIR, HAIR, SKIN, SKIN, SHOW)[i], 0.36, 0.44, 'L', inner=0.05)
    for i in range(6): c = y0 + (i + 0.5) * BW; B.sign(A, 'chalk%d' % (2, 3, 6, 5, 4, 3)[i], c, 2.45, BW - 0.13, 0.52, -0.33, 0, jet, 0.015); K.put('card_wire', -W + 0.33, c - 0.2 + 0.1 * (i % 4), 0.78, h=90, solid=False); K.lamp('spot', -W + 1.35, c, H - 0.03, lm=1700, k=3000, deg=52, soft=0.6, aim=(-W + 0.2, c, 1.35))
    for z, lm in ((2.14, 3600), (1.795, 1500), (1.455, 1400), (1.115, 1300)): B.line(K, -W + 0.30, y0, -W + 0.30, y0 + 6 * BW, z, lm, 2800, aim=(-0.2, 0, -0.7))


def right(K, old, dark, jet, pale, **_):
    A = At(K, W, 0, 270); y1 = 7.55; B.run(K, 'bay_tile', (W, y1), 90, 4, BW, ZS, lambda i, j: (SHOW, SHOW, HAIR, SKIN)[i], 0.36, 0.44, 'R', inner=0.05)
    for i in range(4): c = y1 - (i + 0.5) * BW; B.sign(A, 'chalk%d' % (6, 4, 3, 5)[i], -c, 2.45, BW - 0.13, 0.52, -0.33, 0, jet, 0.015); K.lamp('spot', W - 1.35, c, H - 0.03, lm=1700, k=3000, deg=52, soft=0.6, aim=(W - 0.2, c, 1.35))
    for z, lm in ((2.14, 2400), (1.795, 1000), (1.455, 950), (1.115, 900)): B.line(K, W - 0.30, y1 - 4 * BW, W - 0.30, y1, z, lm, 2800, aim=(0.2, 0, -0.7))
    P.planks(A, 'barn', -2.25, 0.0, -0.02, H, -0.012, [old, pale, dark], 0.14, (0.5, 1.2), look='front', seed=4)      # (beside the show window the wall is boarded)
    y0, y2 = 8.55, 11.25; A.box('frame', -y2, -0.24, 0.62, -y0, 0, 0.66, old, 0.002, 0); A.box('frame', -y2, -0.24, 2.44, -y0, 0, 2.48, old, 0.002, 0); n, m = 9, 6      # perfumes in pigeonholes
    for i in range(n + 1): x = -y2 + i * (y2 - y0) / n; A.box('post', x - 0.011, -0.235, 0.66, x + 0.011, 0, 2.44, old, 0.001, 2)
    for j in range(1, m): z = 0.66 + j * 1.78 / m; A.box('shelf', -y2, -0.23, z - 0.018, -y0, 0, z, old, 0.001, 0)
    A.face('back', -y2, 0.66, -y0, 2.44, -0.004, dark); K.block(W - 0.26, y0, W, y2, 2.5); RR = [S.Rack(K, 'F%d' % q, 'shelf', W - 0.28, y0 + (q + 0.5) * 1.35, 90, 1.4, 1.3) for q in (0, 1)]
    for j in (2, 1, 3, 0, 4, 5):
        for i in range(n):
            y = y2 - (i + 0.5) * (y2 - y0) / n; z = 0.66 + j * 1.78 / m + 0.001; r = K.rnd.random(); k = (i + j) % 4
            if r < 0.85: RR[0 if y < y0 + 1.35 else 1].put('flacon_c' if r < 0.5 else 'flacon_a', W - 0.17, y, z, 270, 'Perfume, ' + ('smoke', 'jasmine', 'rain', 'orange blossom')[k], 60 + k * 15, ['#1b1c1f', '#3a2a20', '#d9c9a8', '#5a2f3a'][k], s=0.98)
    [r.done() for r in RR]; [K.lamp('spot', W - 1.3, y, H - 0.03, lm=1500, k=3000, deg=54, soft=0.6, aim=(W - 0.1, y, 1.6)) for y in (9.2, 10.6)]


def basin(K, T, tile, dark, jet, steel, white, **_):      # a block of white tiles, two basins with black taps, black lamps over it, an iron frame of a window between it and the way in
    x0, x1, y0, y1, h = -1.75, 1.35, 6.35, 7.55, 0.92; T.box('block', x0, y0, 0.10, x1, y1, h - 0.03, tile, 0.003); T.box('toe', x0 + 0.05, y0 + 0.05, 0, x1 - 0.05, y1 - 0.05, 0.10, dark, 0); K.block(x0, y0, x1, y1, h); S0 = [(-1.05, 6.95), (0.55, 6.95)]; hx, hy = 0.27, 0.20      # (the top is laid round the basins)
    xs = [x0 - 0.02] + [v for c, _ in S0 for v in (c - hx, c + hx)] + [x1 + 0.02]
    for a, b in zip(xs[::2], xs[1::2]): T.box('top', a, y0 - 0.02, h - 0.03, b, y1 + 0.02, h, white, 0.002)
    for c, v in S0:
        T.box('top', c - hx, y0 - 0.02, h - 0.03, c + hx, v - hy, h, white, 0.002); T.box('top', c - hx, v + hy, h - 0.03, c + hx, y1 + 0.02, h, white, 0.002); d = 0.17; V = [(c + sx * hx * k, v + sy * hy * k, z) for k, z in ((1, h), (0.86, h - d)) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; T.mesh('basin', V, [(i, 4 + i, 4 + (i + 1) % 4, (i + 1) % 4)[::-1] for i in range(4)] + [(4, 5, 6, 7)], white)
        T.turn('drain', [[0.0, 0.003], [0.022, 0.003], [0.024, 0.0]][::-1], c, v, h - d + 0.0004, steel, 12); A = At(K, c, v + hy + 0.06, 180, h); A.turn('foot', [[0.028, 0], [0.028, 0.012], [0.014, 0.018]], 0, 0, 0, jet, 12); A.pipe('tap', [(0, 0, 0.01), (0, 0, 0.26), (0, -0.05, 0.33), (0, -0.14, 0.33), (0, -0.17, 0.27)], 0.011, jet, 8, 4); [A.box('lever', s * 0.07 - 0.008, -0.05, 0.03, s * 0.07 + 0.008, 0.01, 0.045, jet, 0.002) for s in (-1, 1)]; [A.turn('lever', [[0.014, 0], [0.014, 0.03]], s * 0.07, 0, 0, jet, 10) for s in (-1, 1)]
    for x, n, c in ((-0.45, 'bomb_crate', BOMB[1]), (-0.02, 'bomb_crate', BOMB[8]), (1.10, 'soap_round', SOAP[0])): K.put(n, x, 6.55, h, h=180, solid=False, tint=c)
    K.put('vase_flowers', -0.25, 7.10, h, h=30, solid=False); K.put('towels', 1.12, 7.25, h, h=0, solid=False); K.put('bowl_steel', -1.52, 6.65, h, solid=False); K.put('bt_pump', -1.48, 7.25, h, h=180, solid=False, tint='#17181a')
    fx0, fx1, fz0, fz1, fy = -1.75, 1.35, 1.42, 2.62, 7.95; bar = lambda *q: T.box('iron', *q, jet, 0.001); px = lambda i: fx0 + (fx1 - fx0) * i / 4      # the frame: four by two panes, hung from the ceiling, a few of them of reeded glass
    [bar(px(i) - 0.014, fy - 0.014, fz0, px(i) + 0.014, fy + 0.014, fz1) for i in range(5)]; [bar(fx0, fy - 0.012, z - 0.014, fx1, fy + 0.012, z + 0.014) for z in (fz0, (fz0 + fz1) / 2, fz1)]; [T.pipe('rod', [(x, fy, fz1), (x, fy, H)], 0.008, jet, 6, 1) for x in (fx0, fx1, (fx0 + fx1) / 2)]
    [T.quad('pane', [(px(i) + 0.014, fy, z), (px(i + 1) - 0.014, fy, z), (px(i + 1) - 0.014, fy, z + 0.572), (px(i) + 0.014, fy, z + 0.572)], K.glass('#dfe6e2', 0.2)) for i, z in ((0, fz0 + 0.614), (2, fz0 + 0.614), (3, fz0 + 0.014))]
    lamp = lambda A: (A.turn('shade', [[0.150, 0.0], [0.146, 0.012], [0.050, 0.120], [0.030, 0.150], [0.026, 0.19]], 0, 0, 0, jet, 22), A.turn('inside', [[0.030, 0.140], [0.050, 0.112], [0.142, 0.010], [0.148, 0.0]], 0, 0, 0, white, 22), A.turn('bulb', [[0.0, 0.035], [0.024, 0.045], [0.030, 0.068], [0.018, 0.100]], 0, 0, 0, K.glow('#ffe2b8', 9), 12))
    for x in (-1.15, -0.20, 0.75): P.pendant(K, 'lamp_black', lamp, x, 6.95, 1.98, H, jet); K.lamp('spot', x, 6.95, 2.0, lm=900, k=2800, deg=95, soft=0.7, aim=(x, 6.951, 0.9))
    K.mark('idle', -0.3, 5.75, 0, 0, role='browse'); K.mark('stand', -0.25, 8.35, 0, 180, role='clerk', counter=0.92)


def crates(K, dark, old, pale, tile, jet, **_):      # just inside: a low stage of dark boards, a tiled block on it, boxes with bath balls, a blackboard
    x, y = -0.55, 3.55; A = At(K, x, y); A.box('stage', -1.05, -0.70, 0.0, 1.45, 0.70, 0.36, dark, 0.004, 0); [A.box('gap', -1.02, -0.702, z, 1.42, -0.699, z + 0.006, jet, 0) for z in (0.11, 0.23)]; A.box('block', -1.05, -0.62, 0.36, -0.15, 0.62, 0.84, dark, 0.003, 2); A.box('tiles', -1.02, -0.58, 0.84, -0.18, 0.58, 1.06, tile, 0.003); K.block(x - 1.05, y - 0.7, x + 1.45, y + 0.7, 1.06)
    [A.box('groove', a - 0.002, -0.622, 0.37, a + 0.002, -0.6195, 0.83, jet, 0) for a in (-0.90, -0.75, -0.60, -0.45, -0.30)]
    for a, b, z1, m in ((0.02, -0.45, 0.62, old), (0.52, -0.45, 0.54, pale), (0.02, 0.10, 0.78, pale), (0.62, 0.10, 0.70, old), (1.02, -0.36, 0.58, dark)): A.box('box', a, b, 0.36, a + 0.41, b + 0.42, z1, m, 0.003, 0)
    R = S.Rack(K, 'S0', 'table', x + 0.5, y - 0.74, 0, 0.7, 1.6, (x + 0.4, y))
    for n, a, b, z, h, k in (('bomb_crate', -0.60, -0.40, 1.06, 180, 6), ('soap_round', -0.60, 0.28, 1.06, 200, 1), ('bomb_crate', 0.23, -0.30, 0.62, 180, 2), ('bomb_crate', 0.73, -0.30, 0.54, 180, 4), ('soap_loaf', 0.23, 0.32, 0.78, 180, 2), ('soap_loaf', 0.83, 0.32, 0.70, 180, 5), ('bomb_crate', 1.23, -0.18, 0.58, 180, 3)): b_ = n == 'bomb_crate'; R.put(n, x + a, y + b, z, h, BALLS[k] if b_ else 'Soap, 100 g', 8 if b_ else 9, (BOMB if b_ else SOAP)[k])
    R.done(); [K.put('card_wire', x + a, y + b, z, h=180, solid=False) for a, b, z in ((-0.30, -0.42, 1.06), (0.36, 0.14, 0.78), (0.98, 0.14, 0.70))]; B.sign(At(K, x + 0.72, y - 0.725, 172), 'chalk9', 0, 0.20, 0.62, 0.36, 0, 0, old, 0.02)
    [K.lamp('spot', x + a, y - 1.1, H - 0.03, lm=3600, k=2900, deg=28, soft=0.7, aim=(x + a, y, 0.8)) for a in (-0.6, 0.55)]


def tables(K, old, dark, pale, **_):      # tables of old boards with soap in loaves and rounds
    def table(A): [A.box('leg', a, b, 0, a + 0.14, b + 0.14, 0.76, dark, 0.004, 2) for a in (-1.02, 0.88) for b in (-0.50, 0.36)]; [A.box('board', -1.10, -0.56 + i * 0.187, 0.76, 1.10, -0.56 + (i + 1) * 0.187 - 0.003, 0.82, (old, pale, old, dark, old, pale)[i], 0.003, 0) for i in range(6)]; [A.box('apron', -0.90, b, 0.64, 0.90, b + 0.04, 0.76, dark, 0.002, 0) for b in (-0.46, 0.42)]
    P.own(K, 'table_old', table, solid=[[-1.1, -0.56, 1.1, 0.56, 0.82]]); SAY = dict(soap_loaf=('Soap, 100 g', 9), soap_round=('Soap, 100 g', 10), bomb_crate=('Bath ball', 8), gift_knot=('Gift, wrapped', 45)); COL = dict(soap_loaf=SOAP, soap_round=SOAP, bomb_crate=BOMB, gift_knot=WRAP)
    for n, (x, y, h) in enumerate(((-2.35, 11.15, 180), (2.35, 11.55, 180), (3.05, 4.30, 90))):
        g = (h + 180) % 360; K.put('table_old', x, y, h=h); R = S.Rack(K, 'T%d' % n, 'table', *D.to(x, y, g, -0.60), g, 0.82, 2.0, (x, y)); A = At(K, x, y, h, 0.82); A.box('riser', -0.52, -0.10, 0, 0.52, 0.46, 0.14, dark, 0.003, 0); A.box('riser', -0.24, 0.12, 0.14, 0.24, 0.44, 0.27, old, 0.003, 0)
        L = [('soap_loaf', -0.80, -0.30, 0, 0), ('soap_loaf', -0.36, -0.33, 0, 1), ('soap_loaf', 0.10, -0.31, 0, 2), ('soap_round', 0.62, -0.26, 0, 3), ('soap_loaf', -0.28, 0.02, 0.14, 4), ('soap_loaf', 0.26, 0.02, 0.14, 5), ('soap_round', 0, 0.28, 0.27, 6), ('soap_loaf', -0.82, 0.24, 0, 7), ('soap_round', 0.84, 0.24, 0, 8)] if n < 2 else [('bomb_crate', -0.86, -0.30, 0, 0), ('bomb_crate', -0.42, -0.30, 0, 1), ('bomb_crate', 0.02, -0.30, 0, 5), ('bomb_crate', 0.46, -0.30, 0, 3), ('bomb_crate', 0.88, -0.30, 0, 4), ('gift_knot', -0.3, 0.05, 0.14, 0), ('gift_knot', 0.05, 0.05, 0.14, 3), ('gift_knot', 0.34, 0.04, 0.14, 5), ('soap_round', 0, 0.28, 0.27, 6), ('gift_knot', -0.80, 0.25, 0, 1), ('gift_knot', 0.80, 0.25, 0, 6)]
        for p, a, b, z, k in L: v = A.p(a, b, z); R.put(p, v.x, v.y, v.z, (h + (8 if k % 2 else -6)) % 360, *SAY[p], COL[p][(k + n * 3) % len(COL[p])])
        R.done(); [A.put('card_wire', a, b, z, solid=False) for a, b, z in ((-0.58, -0.14, 0), (0.36, -0.12, 0), (0.14, 0.06, 0.14), (-0.62, 0.36, 0))]; [K.lamp('spot', *D.to(x, y, g, -0.9, o), H - 0.03, lm=3200, k=2900, deg=30, soft=0.7, aim=(*D.to(x, y, g, 0, o * 0.8), 0.85)) for o in (-0.55, 0.55)]


def counter(K, T, f, dark, old, jet, black, tile, **_):
    y0 = 14.0; T.box('counter', -1.9, y0, 0.0, 2.3, y0 + 0.62, 0.93, dark, 0.004, 0); [T.box('groove', -1.9 + i * 0.21 - 0.002, y0 - 0.002, 0.05, -1.9 + i * 0.21 + 0.002, y0 + 0.001, 0.92, jet, 0) for i in range(1, 20)]; T.box('counter_top', -1.95, y0 - 0.03, 0.93, 2.35, y0 + 0.66, 0.98, old, 0.004, 0); K.block(-1.95, y0 - 0.03, 2.35, y0 + 0.66, 0.98); B.till(K, -0.9, y0 + 0.34, 0.98, 0); B.till(K, 1.1, y0 + 0.34, 0.98, 0); K.put('bag_paper', 0.15, y0 + 0.35, 0.98, h=175, solid=False); K.put('gift_knot', 2.0, y0 + 0.3, 0.98, h=20, solid=False, tint=WRAP[0]); K.put('plant_small_a', -1.6, y0 + 0.3, 0.98, solid=False)
    R = At(K, 0, DEEP); B.sign(R, 'chalk8', 0.2, 3.02, 4.6, 0.9, -0.004); zs = (0.95, 1.35, 1.75); [R.box('shelf', -2.4, -0.26, z - 0.045, 2.8, 0, z, old, 0.003, 0) for z in zs]; [R.box('bracket', x - 0.012, -0.22, z - 0.09, x + 0.012, 0, z - 0.045, jet, 0) for z in zs for x in (-2.2, -0.9, 0.4, 1.7, 2.6)]; R.face('tiles', -2.4, 0.55, 2.8, 2.15, -0.004, tile)
    for z in zs: B.stock(K, (-2.35, DEEP - 0.22), 0, z, 5.1, SKIN + HAIR[:3], None, 0.05, (2, 4))
    P.door(At(K, 4.7, DEEP), -0.45, 0.45, 2.1, black, f['steel'], jet); P.exit_sign(At(K, 4.7, DEEP), f, 0, 2.36); [K.lamp('spot', x, DEEP - 1.3, H - 0.03, lm=1700, k=3000, deg=58, soft=0.6, aim=(x, DEEP, 1.9)) for x in (-1.6, 0.2, 2.0)]; [K.lamp('spot', x, y0 - 0.2, H - 0.03, lm=1400, k=3000, deg=44, soft=0.6, aim=(x, y0 + 0.3, 0.95)) for x in (-0.9, 1.1)]


def overhead(K, f, white, **_):
    pts = [p for p in B.grid(-4.6, 1.5, 4.6, 14.6, 5, 7) if not (abs(p[0] + 0.2) < 1.4 and 6.2 < p[1] < 8.4)]; B.cans(K, pts, H, 900, 3000, 74, white, glow=14); [P.sprinkler(K, f, x, y, H) for x, y in ((-2.0, 5.2), (2.4, 9.4), (-2.0, 13.0))]; P.smoke(K, f, 0.6, 9.6, H); K.lamp('panel', 0, 6.0, H - 0.05, lm=800, k=3000, w=8, d=9); K.lamp('panel', 0, 13.0, H - 0.05, lm=500, k=3000, w=8, d=5)


def ways(K):
    W_ = S.way(K); W_((-0.8, 0.0), (-0.8, 1.5), (-2.4, 2.1), (-2.9, 4.6), (-3.9, 6.5), (-4.1, 8.6), (-4.4, 11.0), (-3.9, 12.75), (-0.9, 12.95), (1.1, 12.95), (3.9, 12.9), (4.3, 10.6), (4.2, 8.9), (2.9, 7.4), (2.05, 5.95), (1.65, 3.4), (1.2, 1.7), (-0.8, 1.5)); W_((-2.9, 4.6), (-2.6, 5.35), (-0.3, 5.35), (2.05, 5.95))
    W_((-4.1, 8.6), (-1.6, 9.35), (0.1, 9.6), (2.4, 9.3), (4.2, 8.9)); W_((0.1, 9.6), (0.05, 11.4), (-0.9, 12.95)); W_((0.1, 9.6), (-0.25, 8.55)); W_((1.2, 1.7), (3.0, 1.75), (4.6, 2.4), (4.55, 5.8), (4.3, 7.4), (4.2, 8.9)); W_((4.55, 5.8), (2.05, 5.95)); K.mark('way', 0, 0, pts=[[3.9, 12.9], [3.4, 15.2], [1.1, 15.25], [-0.9, 15.25]], staff=1); K.mark('way', 0, 0, pts=[[3.4, 15.2], [4.7, 15.9]], staff=1)
    for x, y, h in ((-4.6, 8.0, 270), (4.75, 4.0, 90), (0.6, 5.5, 180), (-2.4, 12.3, 180), (4.7, 9.9, 90)): K.mark('idle', x, y, 0, h, role='browse')
    for x, y, h in ((-3.9, 12.4, 120), (3.9, 7.7, 200)): K.mark('stand', x, y, 0, h, role='clerk')
    K.mark('staff', 0, 0, 0, 0, top='#1b1b1c', legs='#26272b', apron='#1b1b1c')
