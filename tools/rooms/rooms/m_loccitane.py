# L'Occitane, Bellevue Square, level 1: a corner store behind yellow painted wood, warm as a morning in the south, its right side all glass. In the large window left of the door a table with blocks of wood, dried flowers under it, a tall lit picture behind it. Pale tiles, walls the color of the sun with a line of script under the ceiling, thin black iron frames that carry boards of oak before a white lit wall,
# chests of drawers of oak and a red-brown counter, tables on iron legs, bunches of lavender in crates, an olive tree, black gratings with white lamps that hang under the ceiling.
import math
import parts as P, stores as S, beauty as B, dining as D
from parts import At
Q = S.store('loccitane'); PTS = Q['P']; XL, XR, DEEP, H = PTS[0][0], PTS[1][0], Q['d'], 3.55
ROOM = dict(w=Q['w'], d=DEEP, h=H, front=dict(Q['front'], door=[0.56, 2.46], filled=1), panes=[], seed=53, outline=PTS)
LOOKS = [dict(id='loccitane', cap='#f7f3e6', trim='#c99a4a', label='#f8f3e2', ink='#4a3a1e', word1=dict(text='sun, olive oil, lavender and a little time', face='dancing', ink='#8a4f12', back='#d9993a'), word2=dict(text='hand care', face='cormorant', ink='#3a2c18', back='#f6ecd2', space=0.04), word3=dict(text='almond', face='cormorant', ink='#3a2c18', back='#f6ecd2', space=0.04), word4=dict(text='verbena', face='cormorant', ink='#3a2c18', back='#f6ecd2', space=0.04), word5=dict(text='shea butter', face='cormorant', ink='#3a2c18', back='#f6ecd2', space=0.04), word6=dict(text='lavender', face='cormorant', ink='#3a2c18', back='#f6ecd2', space=0.04), art1='lavender', art2='bloom', tall1=dict(on='leaves', text='good\nto the skin,\ngood to the land', face='cormorant', ink='#f7f1e0', rows=[1.5, 0.6, 0.6], h=0.24), tall2='lavender', plate=dict(text='skin care\nbody care\nperfumes of the south', face='cormorant', ink='#4a3216', back='#efb748', line='#1d1b19'), pick=dict(text='mix & match\nthree for the\nprice of two', face='cormorant', ink='#f3e7cf', back='#4a2e22', rows=[1.2, 0.8, 0.8]), gift1=dict(text='a gift\nfor every order\nover 60', face='cormorant', ink='#4a3216', back='#f3ead2', rows=[1.4, 0.8, 0.8]))]
SUN, MILK, SKY, LEAF, LILAC, ROSE = ['#f2b632', '#f6cd62', '#e79a2a', '#f9e2a6'], ['#f7f1e0', '#efe2c4', '#ffffff', '#e6d3ae'], ['#2f5fa0', '#7fa6cf', '#c6d8e8'], ['#5a8a4a', '#9cbc7a', '#2f6b45', '#d6e2b8'], ['#7a5fa8', '#a58cc8', '#d3c5e4'], ['#e3a3a6', '#c9606a', '#f3d3cc']
HAND = [('tube_up', 0.26, MILK + SUN[:2] + ROSE + LILAC[:2], 'Hand cream', 13), ('tube_up', 0.26, SUN + SKY, 'Hand cream', 13), ('jar_low', 0.25, MILK + SUN, 'Hand balm', 28)]
ALMOND = [('bt_flask', 0.29, ['#e9b06a', '#f0c88a', '#f7e3bf'], 'Almond shower oil', 25), ('jar_low', 0.25, MILK, 'Almond cream', 52), ('bt_pump', 0.25, MILK + SUN[3:], 'Almond milk', 46)]
VERB = [('bt_slim', 0.23, LEAF + SUN[1:2], 'Verbena shower gel', 22), ('bt_mist', 0.23, LEAF, 'Verbena mist', 34), ('soap_loaf', 0.36, LEAF + SUN[3:], 'Olive oil soap', 8), ('bt_pump', 0.25, LEAF, 'Verbena hand wash', 24)]
SHEA = [('jar_low', 0.25, SKY[2:] + MILK, 'Shea butter', 45), ('bt_pump', 0.25, SKY + MILK, 'Shea body lotion', 34), ('bt_slim', 0.23, SKY, 'Shampoo', 24)]
LAV = [('bt_flask', 0.29, LILAC, 'Lavender bath foam', 32), ('flacon_a', 0.25, LILAC + MILK[1:2], 'Eau de toilette', 62), ('candle_big', 0.33, LILAC + MILK, 'Scented candle', 48), ('box_low', 0.27, LILAC + SUN, 'Gift set', 58)]


def build(K):
    m = dict(K=K, T=At(K), f=P.fixtures(K), floor=K.mat('tile_white', tint='#dcc3a2', size=1.6, rough=2.2, bump=0.7), sun=K.paint('#eeb23e', 0.75), white=K.paint('#fbf6ea', 0.6), iron=K.paint('#1d1b19', 0.5), oak=K.mat('wood_oak', tint='#cf9f64'), red=K.mat('wood_oak', tint='#8a4a2a'), dark=K.paint('#211c18', 0.7), led=K.glow('#ffeccb', 5.0), stone=K.mat('plaster_lime', tint='#e6d8bf'), copper=K.paint('#b8713f', 0.3, 1.0), lampw=K.paint('#f1ede3', 0.4))
    for part in (goods, shell, shelves, chests, tables, windows, fountain, gratings): part(**m)
    ways(K); B.brighter(K, 1.15, 50, 3200); P.wear(K, 0.10); P.tidy(K)
    K.cam('a', (1.5, 0.4, 1.6), (-0.4, 6.4, 1.3), 18); K.cam('b', (-2.9, 3.2, 1.6), (2.6, 7.4, 1.3), 18); K.cam('c', (2.9, 7.6, 1.6), (-1.9, 1.6, 1.3), 18); K.cam('d', (0.0, 5.6, 1.55), (-1.6, 8.8, 1.3), 24); K.cam('w', (-2.6, -4.2, 1.6), (0.4, 3.0, 1.45), 24)


def goods(K, iron, oak, **_):      # a crate of lavender, cut and bound
    def lav(A):
        g = K.paint('#7f8a5a', 0.8); v = K.paint('#7a5aa6', 0.85); u = K.paint('#9a7cc4', 0.85); import random; r = random.Random(3); A.box('crate', -0.20, -0.12, 0, 0.20, 0.12, 0.15, oak, 0.003, 0, caps=(0, 0)); A.quad('soil', [(-0.198, -0.118, 0.147), (0.198, -0.118, 0.147), (0.198, 0.118, 0.147), (-0.198, 0.118, 0.147)], g)
        for i in range(34):
            x, y = r.uniform(-0.16, 0.16), r.uniform(-0.09, 0.09); a = r.uniform(0, math.tau); l = r.uniform(0.17, 0.27); t = 0.10 + 0.9 * math.hypot(x, y); X, Y, Z = x * (1 + t), y * (1 + t) + 0.02 * math.cos(a), 0.13 + l; A.mesh('stem', [(x - 0.0015, y, 0.13), (x + 0.0015, y, 0.13), (X + 0.0015, Y, Z), (X - 0.0015, Y, Z)], [(0, 1, 2, 3), (3, 2, 1, 0)], g)
            w = 0.0095; P_ = [(X + w * math.cos(a + k * math.tau / 3), Y + w * math.sin(a + k * math.tau / 3), Z + 0.018) for k in range(3)]; A.mesh('head', [(X, Y, Z - 0.012), *P_, (X + (X - x) * 0.25, Y + (Y - y) * 0.25, Z + 0.075)], [(0, 2, 1), (0, 3, 2), (0, 1, 3), (1, 2, 4), (2, 3, 4), (3, 1, 4)], v if i % 3 else u, smooth=True, sharp=180)
    P.own(K, 'crate_lavender', lav, lm=0)


def shell(K, floor, sun, white, iron, **_):
    S.shell(K, PTS, floor, sun, K.paint('#faf3e2', 0.9), Q['closed'], H, white, 0.12); B.lintel(K, PTS, Q['opened'], H, sun); B.sign(At(K, (XL + XR) / 2, DEEP), 'word1', 0, 3.275, 5.6, 0.33, -0.004); P.along(At(K, 0, DEEP), 'crown', XL, XR, H - 0.10, P.CROWN, white); P.along(At(K, XL, 0, 90), 'crown', 0, DEEP, H - 0.10, P.CROWN, white)


ZS = (0.42, 0.80, 1.14, 1.46, 1.78, 2.08); BW, TOP = 1.36, 2.38


def shelves(K, iron, oak, white, led, sun, **_):      # iron frames with an arch at the top, boards of oak, a white wall behind them that is lit
    def bay(A):
        a = BW / 2; [A.box('post', s * a - 0.011, b, 0, s * a + 0.011, b + 0.022, TOP, iron, 0.001, 2) for s in (-1, 1) for b in (-0.34, -0.03)]; A.face('back', -a, 0, a, TOP, -0.005, white); [A.box('rail', -a, b, TOP - 0.02, a, b + 0.02, TOP, iron, 0, 0) for b in (-0.34, -0.03)]; A.pipe('arch', [(-a + 0.01, -0.33, TOP), (-a * 0.55, -0.33, TOP + 0.13), (0, -0.33, TOP + 0.18), (a * 0.55, -0.33, TOP + 0.13), (a - 0.01, -0.33, TOP)], 0.010, iron, 6, 4)
        for z in ZS: A.box('board', -a + 0.012, -0.32, z - 0.026, a - 0.012, -0.02, z, oak, 0.002, 0); z > 0.5 and A.box('led', -a + 0.03, -0.29, z - 0.032, a - 0.03, -0.275, z - 0.026, led, 0)
        A.box('board', -a + 0.012, -0.32, TOP - 0.022, a - 0.012, -0.02, TOP, oak, 0.002, 0); A.box('brace', -a + 0.012, -0.325, 0.10, a - 0.012, -0.305, 0.12, iron, 0, 0)
    P.own(K, 'bay_iron', bay, solid=[[-BW / 2, -0.36, BW / 2, 0, TOP]]); L = (LAV, HAND, ALMOND, VERB, SHEA, HAND); R = At(K, 0, DEEP); x0 = -3.60
    B.run(K, 'bay_iron', (x0, DEEP), 0, 5, BW, ZS, lambda i, j: L[i], 0.32, 0.34, 'A', inner=0.03); [B.sign(R, 'word%d' % k, x0 + (i + 0.5) * BW, TOP + 0.02, 0.52, 0.12, -0.345, 0, iron, 0.008) for i, k in enumerate((6, 2, 3, 4, 5))]
    B.run(K, 'bay_iron', (XL, 3.72), 270, 3, BW, ZS, lambda i, j: (HAND, SHEA, VERB)[i], 0.32, 0.34, 'B', inner=0.03)
    for z, lm in ((TOP - 0.02, 2200), (1.75, 800), (1.43, 700), (1.11, 600), (0.77, 450)): B.line(K, x0, DEEP - 0.25, x0 + 5 * BW, DEEP - 0.25, z, lm * 0.85, 3100, aim=(0, 0.22, -0.7)); B.line(K, XL + 0.25, 3.72, XL + 0.25, 3.72 + 3 * BW, z, lm * 0.52, 3100, aim=(-0.22, 0, -0.7))
    for x, k, w in ((-1.9, 1, 1.5), (1.2, 2, 1.1)): P.board(R, 'art%d' % k, x, 2.83, w, 0.46, sun, 0.0, 0.03, 0.03)
    for i, x in enumerate((-3.2, -0.55, 0.1, 2.1, 2.8)): K.put('crate_lavender', x, DEEP - 0.17, TOP, h=180, solid=False) if i % 2 == 0 else K.put('box_low', x, DEEP - 0.15, TOP, h=180, solid=False, tint=SUN[i % 4])


def chests(K, T, oak, red, iron, dark, white, **_):      # two chests of drawers beside the counter where one pays
    def chest(A):
        a, d, h = 0.56, 0.31, 0.88; A.box('toe', -a + 0.02, -d + 0.03, 0, a - 0.02, d - 0.03, 0.09, dark, 0, caps=(0, 0)); A.box('body', -a, -d + 0.02, 0.09, a, d, h - 0.03, oak, 0.003, 0, caps=(1, 0)); A.box('top', -a - 0.015, -d - 0.015, h - 0.03, a + 0.015, d + 0.015, h, oak, 0.004, 0)
        for j in range(3): z0 = 0.10 + j * 0.25; A.box('drawer', -a + 0.02, -d, z0 + 0.005, a - 0.02, -d + 0.02, z0 + 0.245, oak, 0.002, 0); [A.box('pull', s * 0.26 - 0.05, -d - 0.018, z0 + 0.125, s * 0.26 + 0.05, -d, z0 + 0.14, iron, 0.001) for s in (-1, 1)]
    P.own(K, 'chest_drawers', chest, solid=[[-0.58, -0.33, 0.58, 0.33, 0.88]]); y = 4.35
    for n, x in enumerate((-1.62, -0.46)):
        K.put('chest_drawers', x, y, h=180); R = S.Rack(K, 'C%d' % n, 'table', x, y - 0.37, 0, 0.88, 1.0, (x, y)); A = At(K, x, y, 180, 0.88); B.step(A, 0.92, 0.26, 0, 0.12, oak, 0.004, 0, 0.10); B.stock(K, (x - 0.53, y - 0.31), 0, 0.88, 1.06, (HAND, ALMOND)[n], R, 0.09, (2, 3)); B.stock(K, (x - 0.42, y - 0.03), 0, 1.00, 0.84, (LAV, SHEA)[n], R, 0.07, (1, 2)); R.done()
    x0, x1, y0, y1, h = 0.34, 2.34, 4.05, 4.70, 0.95; T.box('counter', x0, y0 + 0.02, 0.08, x1, y1, h - 0.05, red, 0.003, 0); T.box('toe', x0 + 0.04, y0 + 0.06, 0, x1 - 0.04, y1 - 0.04, 0.08, dark, 0); T.box('top', x0 - 0.03, y0 - 0.02, h - 0.05, x1 + 0.03, y1 + 0.03, h, red, 0.006, 0); K.block(x0 - 0.03, y0 - 0.02, x1 + 0.03, y1 + 0.03, h)
    [T.box('door', x0 + i * 0.5 + 0.006, y0, 0.095, x0 + (i + 1) * 0.5 - 0.006, y0 + 0.02, h - 0.06, red, 0.002, 2) for i in range(4)]; [T.turn('knob', [[0.012, 0.0], [0.014, 0.015], [0.0, 0.022]], x0 + i * 0.5 + 0.44, y0, 0.60, iron, 10, axis=1) for i in range(4)]; B.till(K, 0.84, y0 + 0.36, h, 0, 0.72, 0.72); B.till(K, 1.84, y0 + 0.36, h, 0, 0.72, 0.72); K.put('bag_paper', 1.35, y0 + 0.42, h, h=175, solid=False); K.put('crate_lavender', 0.56, y0 + 0.44, h, h=180, s=0.8, solid=False)
    for x in (0.70, 1.34, 1.98): P.pendant(K, 'lamp_bulb', lambda A: (A.turn('bulb', [[0.0, 0.0], [0.030, 0.012], [0.045, 0.045], [0.040, 0.075], [0.018, 0.115], [0.016, 0.130]], 0, 0, 0, K.glow('#ffd9a0', 6.0), 14), A.turn('cup', [[0.018, 0.125], [0.020, 0.18], [0.008, 0.20]], 0, 0, 0, iron, 12)), x, 4.38, 2.02, H, iron, 0.003); K.lamp('bulb', x, 4.38, 2.06, lm=330, k=2600, r=0.045)


def tables(K, iron, oak, **_):      # tables on iron legs with a lower board
    def table(A): [A.box('leg', a, b, 0, a + 0.028, b + 0.028, 0.80, iron, 0.001, 2) for a in (-0.72, 0.692) for b in (-0.34, 0.312)]; [A.box('rail', -0.692, b, 0.16, 0.692, b + 0.02, 0.18, iron, 0) for b in (-0.336, 0.316)]; A.box('top', -0.75, -0.37, 0.80, 0.75, 0.37, 0.845, oak, 0.004, 0); A.box('low', -0.70, -0.32, 0.18, 0.70, 0.32, 0.20, oak, 0.002, 0)
    P.own(K, 'table_iron', table, solid=[[-0.75, -0.37, 0.75, 0.37, 0.85]])
    for n, (x, y, h) in enumerate(((2.45, 2.52, 90), (-1.55, 2.55, 180), (-1.45, 6.62, 180), (1.05, 6.62, 180))):
        K.put('table_iron', x, y, h=h); g = (h + 180) % 360; R = S.Rack(K, 'T%d' % n, 'table', *D.to(x, y, g, -0.41), g, 0.85, 1.3, (x, y)); A = At(K, x, y, h, 0.845); B.step(A, 0.62, 0.30, 0, 0.14, oak, 0.004)
        for q, back in ((g, 0.10), ((g + 180) % 360, 0.10)): B.stock(K, D.to(x, y, q, -0.37, -0.70), q, 0.845, 1.40, (VERB, HAND, LAV, ALMOND)[n] if q == g else (LAV, SHEA, HAND, VERB)[n], R if q == g else None, back, (1, 3), (0.02, 0.05))
        R.done(); A.put('crate_lavender', 0, 0, 0.14, solid=False); A.put('basket_wicker_b', -0.35, 0.0, -0.645, h=0, solid=False); A.put('basket_wicker_b', 0.32, 0.02, -0.645, h=10, solid=False)
    K.put('plant_olive', XL + 0.45, 1.28, h=40)


def windows(K, oak, iron, red, white, led, **_):      # left of the door a wide one, right of it a narrow one: blocks of wood with what is new, flowers under the table, a tall lit picture in a frame of oak
    P.own(K, 'block_wood', lambda A: A.box('block', -0.10, -0.08, 0, 0.10, 0.08, 0.24, oak, 0.004, 2), lm=0)
    def bush(A):      # dried heads of hydrangea in a box
        import random; r = random.Random(4); M = [K.paint(c, 0.9) for c in ('#c9b23a', '#3f3f58', '#8f9a4a', '#6a5a7a')]; A.box('box', -0.55, -0.16, 0, 0.55, 0.16, 0.24, red, 0.003, 0, caps=(0, 0)); A.quad('soil', [(-0.548, -0.158, 0.236), (0.548, -0.158, 0.236), (0.548, 0.158, 0.236), (-0.548, 0.158, 0.236)], M[2])
        for i in range(15): x, y, q = -0.50 + i * 0.0715, r.uniform(-0.07, 0.07), r.uniform(0.060, 0.085); A.turn('head', [[0.0, 0.0], [q * 0.8, q * 0.35], [q, q * 0.9], [q * 0.72, q * 1.5], [0.0, q * 1.75]], x, y, 0.22 + r.uniform(0, 0.04), M[(i * 3 + i // 4) % 4], 8, smooth=180)
    P.own(K, 'box_hydrangea', bush, lm=0)
    for n, (x, w, tall, px) in enumerate(((-1.22, 2.0, 1.18, -1.72), (2.86, 0.80, 0.80, 2.86))):
        A = At(K, x, 0.56); a = w / 2; [A.box('leg', u, v, 0, u + 0.028, v + 0.028, 0.80, iron, 0.001, 2) for u in (-a, a - 0.028) for v in (-0.28, 0.252)]; A.box('top', -a - 0.03, -0.31, 0.80, a + 0.03, 0.31, 0.845, oak, 0.004, 0); A.box('low', -a + 0.02, -0.27, 0.10, a - 0.02, 0.27, 0.12, oak, 0.002, 0); K.block(x - a, 0.27, x + a, 0.86, 0.85)
        [K.put('box_hydrangea', x + u, 0.56, 0.12, h=180, s=0.86 if n == 0 else 0.70, solid=False) for u in ((-0.49, 0.49) if n == 0 else (0,))]; A.box('plate', *((-0.225, 0.325) if n == 0 else (-0.27, 0.27))[:1], -0.291, 0.22, ((-0.225, 0.325) if n == 0 else (-0.27, 0.27))[1], -0.283, 0.58, iron, 0); B.sign(A, 'plate', 0.05 if n == 0 else 0, 0.40, 0.52, 0.34, -0.293)
        L = ((-0.72, 'block_wood', 0, None), (-0.72, 'jar_low', 0.24, SKY[0]), (-0.30, 'jar_low', 0, SKY[0]), (0.08, 'block_wood', 0, None), (0.08, 'bt_pump', 0.24, MILK[0]), (0.46, 'card_stand', 0, None), (0.80, 'bt_flask', 0, SUN[0])) if n == 0 else ((-0.18, 'block_wood', 0, None), (-0.18, 'jar_low', 0.24, SKY[0]), (0.20, 'bt_pump', 0, MILK[0]))
        [K.put(q, x + u, 0.50 + (0.06 if q == 'block_wood' else 0), 0.845 + z, h=180, solid=False, **(dict(tint=c) if c else {})) for u, q, z, c in L]
        C = At(K, px, 1.06); C.box('frame', -tall / 2, 0, 0.62, tall / 2, 0.10, 2.78, oak, 0.004, 2); B.sign(C, 'tall%d' % (n + 1), 0, 1.70, tall - 0.10, 2.06, -0.002, 1); [C.box('post', u - 0.012, 0.03, z0, u + 0.012, 0.06, z1, iron, 0, 2) for u in (-tall * 0.32, tall * 0.32) for z0, z1 in ((0, 0.62), (2.78, H))]; K.block(px - tall / 2, 1.05, px + tall / 2, 1.17, 2.8); K.lamp('spot', x, 0.75, H - 0.1, lm=900, k=3000, deg=60, soft=0.7, aim=(x, 0.5, 0.85))
    A = At(K, -0.28, 1.12); A.box('foot', -0.14, -0.12, 0, 0.14, 0.12, 0.012, iron, 0.002); A.box('post', -0.010, -0.010, 0.012, 0.010, 0.010, 1.05, iron, 0, 2); A.box('sheet', -0.17, -0.010, 1.05, 0.17, 0.010, 1.60, iron, 0.002); B.sign(A, 'pick', 0, 1.325, 0.32, 0.53, -0.012); K.block(-0.42, 1.0, -0.14, 1.24, 1.6)
    E = At(K, 0.36, 1.72); [E.pipe('leg', [(u0, v0, 0), (u1, v1, 1.62)], 0.014, oak, 6, 1) for u0, v0, u1, v1 in ((-0.32, 0, -0.10, 0.08), (0.32, 0, 0.10, 0.08), (0, 0.46, 0, 0.10))]; E.box('ledge', -0.34, -0.03, 0.80, 0.34, 0.05, 0.825, oak, 0.002, 0); E.box('board', -0.36, 0.004, 0.825, 0.36, 0.030, 1.36, oak, 0.003, 0); B.sign(E, 'gift1', 0, 1.09, 0.64, 0.46, 0.002); K.block(0.02, 1.66, 0.70, 2.10, 1.5)


def fountain(K, stone, copper, sun, white, iron, **_):      # by the left wall: a trough of pale stone with a copper tap, to wash one's hands
    A = At(K, XL, 2.62, 90); w, d, h = 0.95, 0.52, 0.88; e = 0.07; A.box('foot', -0.30, -0.42, 0, 0.30, 0, h - 0.24, stone, 0.01); [A.box('trough', *q, stone, 0.012) for q in ((-w / 2, -d, h - 0.24, w / 2, -d + e, h), (-w / 2, -e, h - 0.24, w / 2, 0, h), (-w / 2, -d + e, h - 0.24, -w / 2 + e, -e, h), (w / 2 - e, -d + e, h - 0.24, w / 2, -e, h), (-w / 2 + e, -d + e, h - 0.24, w / 2 - e, -e, h - 0.17))]; A.block(-w / 2, -d, w / 2, 0, h)
    A.turn('rose', [[0.035, 0.0], [0.035, 0.012], [0.016, 0.02]], 0, 0, 1.18, copper, 16, axis=1); A.pipe('tap', [(0, -0.01, 1.18), (0, -0.14, 1.20), (0, -0.22, 1.18), (0, -0.24, 1.11)], 0.012, copper, 8, 4); [A.turn('knob', [[0.020, 0.0], [0.022, 0.03], [0.0, 0.035]], s * 0.13, 0, 1.18, copper, 12, axis=1) for s in (-1, 1)]; A.face('tiles', -0.62, 0.88, 0.62, 1.62, -0.006, K.mat('tile_glazed', tint='#f3e6c8')); A.box('ledge', -0.64, -0.10, 1.62, 0.64, 0, 1.65, iron, 0.001, 0)
    [A.put(n, a, -0.055, 1.65, solid=False, tint=c, s=0.8) for a, n, c in ((-0.45, 'soap_foam', SUN[0]), (-0.05, 'soap_foam', LEAF[1]), (0.40, 'tube_up', ROSE[0]))]; K.mark('idle', XL + 1.0, 2.62, 0, 270, role='browse'); K.lamp('spot', XL + 1.0, 2.62, H - 0.03, lm=800, k=3000, deg=50, soft=0.7, aim=(XL + 0.1, 2.62, 1.0))


def gratings(K, f, iron, lampw, **_):      # black gratings that hang under the ceiling, white lamps stand on them and look down through
    lens = K.glow('#ffe9c8', 11.0); z = 2.86
    def grate(A): [A.box('bar', -0.80, b - 0.008, 0, 0.80, b + 0.008, 0.028, iron, 0, 0) for b in (-0.45, 0.45)]; [A.box('bar', a - 0.008, -0.45, 0, a + 0.008, 0.45, 0.028, iron, 0, 1) for a in (-0.80, 0.80)]; [A.box('bar', a - 0.004, -0.45, 0.004, a + 0.004, 0.45, 0.022, iron, 0, 1) for a in (-0.60, -0.40, -0.20, 0, 0.20, 0.40, 0.60)]; [A.pipe('rod', [(a, b, 0.02), (a, b, H - z)], 0.004, iron, 4, 1) for a in (-0.78, 0.78) for b in (-0.43, 0.43)]
    P.own(K, 'grating', grate); can = P.own(K, 'can_white', lambda A: P.track_can(A, lampw, lens))
    for x, y, h, aims in ((-1.45, 1.72, 0, ((-2.0, 0.55, 0.9), (-1.2, 0.55, 0.9), (-1.9, 2.5, 0.85), (-1.1, 2.5, 0.85))), (1.50, 2.30, 0, ((0.9, 4.3, 0.95), (1.8, 4.3, 0.95), (1.4, 1.6, 0.0), (2.4, 2.8, 0.85))), (-1.0, 3.55, 0, ((-1.7, 4.3, 0.9), (-0.5, 4.3, 0.9), (-3.4, 4.5, 1.3), (-0.4, 4.4, 0.9))), (-1.55, 5.75, 0, ((-3.4, 6.2, 1.3), (-2.6, 8.7, 1.4), (-1.4, 6.6, 0.85), (-1.2, 8.7, 1.4))), (1.15, 5.75, 0, ((0.2, 8.7, 1.4), (1.2, 6.6, 0.85), (1.6, 8.7, 1.4), (2.8, 8.7, 1.3)))):
        K.put('grating', x, y, z, h=h, solid=False); A = At(K, x, y, h, z)
        for i, aim in enumerate(aims): a, b = (-0.55 + 0.37 * i, (-0.15, 0.15)[i % 2]); p = A.p(a, b, 0.12); v = (aim[0] - p.x, aim[1] - p.y, aim[2] - p.z); g = math.degrees(math.atan2(v[0], v[1])) % 360; t = min(75, math.degrees(math.atan2(math.hypot(v[0], v[1]), -v[2]))); At(K, p.x, p.y, g, p.z).put(can, 0, 0, 0, solid=False, tilt=(-t, 0)); K.lamp('spot', p.x, p.y, p.z - 0.05, lm=1050, k=3000, deg=48, soft=0.7, r=0.03, aim=aim)
    [K.lamp('panel', x, y, H - 0.05, lm=650, k=3000, w=2.6, d=3.4) for x in (-1.9, 1.5) for y in (2.4, 6.4)]; P.sprinkler(K, f, 0.2, 3.4, H); P.smoke(K, f, 1.2, 5.2, H)


def ways(K):
    W_ = S.way(K); W_((1.5, 0.0), (1.5, 1.4), (1.35, 2.5), (1.25, 3.33), (0.10, 3.40), (-1.05, 3.45), (-2.40, 3.55), (-2.72, 4.6), (-2.75, 5.6), (-1.45, 5.62), (0.0, 5.62), (1.05, 5.62), (2.5, 5.6), (2.55, 6.6), (2.45, 7.75), (1.05, 7.78), (-0.20, 7.78), (-1.45, 7.78), (-2.65, 7.7), (-2.75, 5.6)); W_((-0.20, 7.78), (-0.20, 6.6), (0.0, 5.62))
    W_((1.25, 3.33), (1.7, 3.66), (2.82, 3.68), (2.84, 4.6), (2.5, 5.6)); W_((-2.40, 3.55), (-2.72, 2.62), (-2.65, 1.75), (-1.55, 1.72), (-0.30, 1.75), (-0.35, 2.7), (0.10, 3.40)); K.mark('way', 0, 0, pts=[[0.0, 5.62], [0.84, 5.13], [1.84, 5.13], [2.5, 5.6]], staff=1)
    for x, y, h in ((-0.2, 7.75, 0), (-2.65, 5.2, 270), (2.55, 6.2, 270)): K.mark('idle', x, y, 0, h, role='browse')
    K.mark('stand', 0.15, 3.0, 0, 160, role='clerk'); K.mark('staff', 0, 0, 0, 0, top='#1f1d1b', legs='#1f1d1b', apron='#e0a02e')
