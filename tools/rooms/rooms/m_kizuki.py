# Kizuki Ramen & Izakaya, Bellevue Square, level 2: a dark room of walnut under a black ceiling. Behind the window a long bar of wood where one sits with one's face to the hall, over it a row of golden lanterns; the door on the left, a desk where one is met.
# On the left four booths before black boards, in the middle tables for two under white paper lamps, on the right the counter: behind it the kitchen stands open, white tiles, pots and a boiler for noodles that steam. At the end the pass, a red curtain in the doorway, over them large words.
import math
import dining as D, counters as C

W, DEEP, H, KY = 5.1, 13.6, 3.5, 10.9      # KY: where the kitchen behind begins
ROOM = dict(panes=[], w=2 * W, d=DEEP, h=H, seed=252, outline=[[-W, 0], [W, 0], [W, DEEP], [-W, DEEP]], front=dict(glass=[-4.93, 4.93], sill=0.0, head=2.9, door=[-4.23, -2.53], hinge='l', leaves=0, wall=0.24, filled=1))
LOOKS = [dict(id='kizuki', art1='steam', art2='wave', art3='inkhills', art5='restroom', art6='noren_bowl', word1=dict(text='slow broth.\nloud slurps.', face='bebas', ink='#f3ead8', back='#1c1714', rows=[1, 1]), word3=dict(text='eat.\ndrink.\nslurp.', face='bebas', ink='#f3ead8', back='#2a221c', rows=[1, 1, 1]), word2=dict(text='please wait here,\nwe find you a table', face='cormorant', ink='#2a1d14', back='#efe4cd', rows=[1, 1]))]


def build(K):
    r, P_ = K.rnd, D.plank
    walnut = K.mat('wood_walnut', tint='#a98468'); oak = K.mat('wood_oak', tint='#b98a5c'); boards = K.mat('wood_black', tint='#d6cabb'); clay = K.paint('#3b322b', 0.86); char = K.paint('#171412', 0.9); tan = K.mat('tile_quarry', tint='#e6c49a')
    floor = K.mat('concrete_floor', tint='#8d857c'); slate = K.mat('tile_slate', tint='#d3c8bb'); quarry = K.mat('tile_quarry'); white = K.mat('tile_glazed', tint='#efeade'); black = K.mat('steel_black'); steel = K.mat('steel_brushed'); brass = K.mat('brass', tint='#c79a56'); seat = K.mat('leather', tint='#6e3a2c'); warm = K.glow('#ffc98c', 5); gold = K.mat('plaster', tint='#eab02a')
    m = dict(K=K, P_=P_, walnut=walnut, oak=oak, boards=boards, clay=clay, char=char, tan=tan, slate=slate, white=white, black=black, steel=steel, brass=brass, seat=seat, warm=warm, gold=gold)
    C.shell(K, K.outline, [0], floor, char, {None: clay}, head=2.9); K.box('tiles', W - 0.012, 3.85, 0, W, KY, H, white); K.box('boards_r', W - 0.018, 0.0, 0, W, 3.43, 2.62, boards); K.box('entry', -W, 0.001, 0, -2.2, 2.9, 0.005, slate); K.box('entry_edge', -2.2, 0.001, 0, -2.19, 2.9, 0.0055, brass); K.box('kfloor', -W, KY + 0.06, 0, W, DEEP, 0.005, quarry); K.box('cfloor', 3.24, 3.9, 0, W, KY + 0.06, 0.005, quarry)
    for part in (lanterns, band, window, booths, middle, counter, words, kitchen, behind, entry, above): part(**m)
    small(K); ways(K)
    K.cam('a', (-3.4, 0.5, 1.6), (0.4, 8.0, 1.25), 19); K.cam('b', (0.9, 10.2, 1.6), (0.4, 1.0, 1.25), 19); K.cam('c', (0.9, 3.0, 1.5), (3.6, 7.6, 1.3), 21); K.cam('d', (-2.9, 9.6, 1.45), (-4.6, 5.4, 1.1), 22); K.cam('w', (1.0, -4.6, 1.6), (1.1, 5.0, 1.5), 24)


def lanterns(K, char, **_):      # cream paper on rings round a lamp, its ends drawn in. Each has a drawing of the brush, three times round it, so that one is seen from wherever one stands: a bowl that steams, a red sun over water, bamboo
    cream, ink, red = K.mat('paper_washi', tint='#f8e6c2', glow=0.16), K.paint('#2b1f18', 0.75), K.paint('#b5242a', 0.7); R, N = 0.116, 7
    at = lambda u, z, a0: ((R + 0.003) * math.sin(a0 + u / R), -(R + 0.003) * math.cos(a0 + u / R), z)      # (u: along the paper)
    def stroke(K, P, W, a0, mat):      # along the points P, as wide at each of them as W says
        V = []
        for i, (u, z) in enumerate(P): (u0, z0), (u1, z1) = P[max(0, i - 1)], P[min(len(P) - 1, i + 1)]; d = math.hypot(u1 - u0, z1 - z0); a, b = -(z1 - z0) / d * W[i] / 2, (u1 - u0) / d * W[i] / 2; V += [at(u + a, z + b, a0), at(u - a, z - b, a0)]
        K.add('stroke', V, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(P) - 1)], mat)
    def disc(K, z, r, a0, mat, lo=0, hi=360, n=16, flat=1.0): K.add('disc', [at(0, z, a0)] + [at(r * math.cos(t), z + flat * r * math.sin(t), a0) for t in [math.radians(lo + (hi - lo) * i / n) for i in range(n + 1)]], [(0, i + 1, i + 2) for i in range(n)], mat)
    def bowl(K, a):
        disc(K, -0.040, 0.058, a, ink, 180, 360, 10, 0.86); stroke(K, [(-0.068, -0.034), (0, -0.036), (0.068, -0.034)], [0.007, 0.010, 0.007], a, ink); stroke(K, [(-0.022, -0.094), (0.022, -0.094)], [0.012, 0.012], a, ink)
        for u in (-0.030, 0.0, 0.030): stroke(K, [(u + 0.008 * math.sin(k * 1.25 + u * 40), -0.012 + k * 0.021) for k in range(7)], [0.003, 0.007, 0.009, 0.008, 0.007, 0.004, 0.001], a, ink)
    def sun(K, a):
        disc(K, 0.045, 0.047, a, red)
        for j, z in enumerate((-0.036, -0.068, -0.100)): stroke(K, [(-0.072 + k * 0.020 + j * 0.006, z + 0.007 * math.sin(k * 1.4 + j)) for k in range(8)], [0.002, 0.007, 0.010, 0.008, 0.010, 0.008, 0.005, 0.001], a, ink)
    def bamboo(K, a):
        stroke(K, [(-0.024, -0.145), (-0.013, -0.05), (-0.004, 0.04), (0.014, 0.14)], [0.011, 0.009, 0.007, 0.004], a, ink)
        for u, z, g, l in ((-0.013, -0.050, 32, 0.075), (-0.013, -0.045, 152, 0.055), (-0.004, 0.038, 18, 0.080), (-0.003, 0.044, 142, 0.068), (0.008, 0.105, -28, 0.066), (0.010, 0.112, 158, 0.050)): stroke(K, [(u + l * t * math.cos(math.radians(g)), z + l * t * math.sin(math.radians(g))) for t in (0.04, 0.35, 0.7, 1.0)], [0.003, 0.015, 0.011, 0.001], a, ink)
    def lantern(K, what):
        o = K.turn('paper', [[max(0.062, R * (1 - abs(i / N - 1) ** 7) ** 0.25) - (0.0026 if i % 2 == 0 else 0), (i / N - 1) * 0.212] for i in range(2 * N + 1)], 0, 0, 0, cream, 20); o.data.polygons.foreach_set('use_smooth', [len(f.vertices) == 4 for f in o.data.polygons])
        for z in (-0.222, 0.208): K.turn('ring', [[0.056, z], [0.067, z], [0.067, z + 0.014], [0.056, z + 0.014]], 0, 0, 0, char, 20)
        for a in (0.0, 2.094, 4.189): what(K, a)
    for n, what in zip('abc', (bowl, sun, bamboo)): K.own('kz_lamp_' + n, lambda K, what=what: lantern(K, what))
    D.paper(K, 'kz_white', 0.15, 0.46, 13, 5.0, 0.10, '#ffeed6', 2.2)


def band(K, P_, walnut, boards, black, gold, warm, **_):      # what one sees of the place from far off: over the bar in the window a wall of deep yellow comes down from the ceiling, the lanterns hang before it, and between every two of them a small lamp at its foot throws a fan of light up the yellow
    x0, y0, z0 = -2.36, 0.64, 2.10; K.box('band', x0, y0, z0, W, y0 + 0.02, H, gold)['px'] = 1.8; K.box('band_b', x0, y0 + 0.02, z0, W, y0 + 0.09, H, boards); P_(K, 'band_foot', x0 - 0.012, 0.548, z0 - 0.035, W, y0 + 0.102, z0, walnut, 0.003)
    for y in (0.548, y0 + 0.088): P_(K, 'lip', x0 - 0.012, y, z0 - 0.092, W, y + 0.014, z0 - 0.035, walnut, 0.002)      # (they hide the light that falls on the bar from whoever does not sit right under it)
    def cup(K): K.turn('cup', [[0.014, 0], [0.020, 0.004], [0.021, 0.034], [0.017, 0.034], [0.016, 0.026]], 0, 0, 0, black, 12); K.turn('bulb', [[0.016, 0.0262], [0.0005, 0.0270]], 0, 0, 0, warm, 12)
    K.own('kz_cup', cup)
    for i in range(-2, 15):
        x = -1.12 + i * 0.41; D.hang(K, 'kz_lamp_' + 'abc'[i % 3], x, 0.42, 2.35 + (0.03 if i % 2 else 0), 0.2, 55, k=2700, r=0.05); K.put('kz_cup', x - 0.205, 0.575, z0, solid=False); K.lamp('spot', x - 0.205, 0.575, z0 + 0.045, lm=400, k=2900, deg=60, soft=0.9, r=0.012, aim=(x - 0.205, 0.64, z0 + 0.345))
    K.box('bar_strip', -1.3, 0.60, z0 - 0.043, W - 0.1, 0.625, z0 - 0.035, warm); K.lamp('panel', 1.75, 0.612, z0 - 0.05, lm=1100, k=2900, w=5.9, d=0.03, aim=(1.75, 0.42, 1.0))


def window(K, P_, oak, walnut, black, **_):      # one sits here and looks at who walks by
    x0, x1 = -1.36, 4.78; P_(K, 'wtop', x0, 0.10, 1.02, x1, 0.50, 1.062, oak, 0.008, 2); K.box('wtoe', x0 + 0.05, 0.12, 0, x1 - 0.05, 0.16, 0.10, black); [P_(K, 'wleg', x - 0.03, 0.12, 0, x + 0.03, 0.44, 1.02, walnut, 0.003, axis=2) for x in (x0 + 0.06, 0.68, 2.72, x1 - 0.06)]; K.pipe('wrail', [(x0 + 0.1, 0.454, 0.24), (x1 - 0.1, 0.454, 0.24)], 0.016, black, 10, res=1); K.block(x0, 0.06, x1, 0.50, 1.08)
    K.mark('table', (x0 + x1) / 2, 0.30, 1.062, id='win', w=x1 - x0, d=0.4)
    for i in range(8):
        x = -0.94 + i * 0.76; D.seat(K, 'stool_wood', x, 0.50, 180, 'win', 0.24, 0.75, 'stool', at=[x, 1.38], by=0.03, deg=12, plate=0.20, out={1: (0.14, 28), 6: (0.10, -30)}.get(i)); D.on(K, x, 0.34, 1.062, 180, ('tw_chopsticks', 0.16, -0.05))
        if i % 3 == 1: D.on(K, x + 0.38, 0.26, 1.062, 180, ('sauce_bottles', 0.0, 0.0), ('napkin_holder', 0.16, 0.0))


def booths(K, P_, walnut, oak, boards, black, seat, warm, **_):      # benches back to back in a frame of posts with a low ceiling of its own; light runs down the boards from a groove
    Y0, P, BX, X = 3.15, 1.74, -3.70, -4.42
    D.bench(K, 'kz_bench', 1.30, seat, walnut, black, cap=walnut); D.slats(K, 'kz_screen', 1.3, 1.0, 2.16, walnut, 0.062)
    def table(K): P_(K, 'top', -0.61, -0.36, 0.70, 0.61, 0.36, 0.742, oak, 0.007, 3); K.box('foot', -0.12, -0.24, 0, 0.12, 0.24, 0.015, black, 0.003); K.box('leg', -0.03, -0.03, 0.015, 0.03, 0.03, 0.69, black, 0.004); K.box('head', -0.3, -0.2, 0.69, 0.3, 0.2, 0.70, black)
    K.own('kz_table_booth', table, solid=[[-0.61, -0.36, 0.61, 0.36, 0.74]])
    for i in range(5):
        y = Y0 + i * P; P_(K, 'post', BX - 0.045, y - 0.045, 0, BX + 0.045, y + 0.045, 2.5, walnut, 0.004); P_(K, 'joist', -W, y - 0.03, 2.42, BX - 0.045, y + 0.03, 2.5, walnut, 0.003); K.block(BX - 0.05, y - 0.05, BX + 0.05, y + 0.05, 2.5); K.put('kz_screen', X, y, h=180, solid=False)
        if i < 4: K.put('kz_bench', X, y + 0.085, h=0)
        if i: K.put('kz_bench', X, y - 0.085, h=180)
        if i in (0, 4): P_(K, 'end', -W, y - 0.035, 0, BX - 0.045, y + 0.035, 1.0, walnut, 0.003); K.block(-W, y - 0.05, BX, y + 0.05, 1.05)
    Y4 = Y0 + 4 * P; P_(K, 'beam', BX - 0.05, Y0 - 0.12, 2.5, BX + 0.05, Y4 + 0.12, 2.64, walnut, 0.004); P_(K, 'soffit', -W + 0.16, Y0 - 0.06, 2.5, BX - 0.05, Y4 + 0.06, 2.54, walnut, 0); P_(K, 'groove', -W, Y0 - 0.06, 2.56, -W + 0.16, Y4 + 0.06, 2.58, walnut, 0); K.box('wall_b', -W, Y0, 0, -W + 0.018, Y4, 2.56, boards)
    K.box('strip', -W + 0.09, Y0, 2.545, -W + 0.12, Y4, 2.559, warm); K.lamp('panel', -W + 0.10, (Y0 + Y4) / 2, 2.54, lm=5200, k=2800, w=0.03, d=Y4 - Y0 - 0.1, aim=(-W + 0.02, (Y0 + Y4) / 2, 0.9)); K.lamp('panel', -W + 0.25, (Y0 + Y4) / 2, 2.62, lm=3200, k=2800, w=0.04, d=Y4 - Y0 - 0.2, aim=(-W, (Y0 + Y4) / 2, 3.4))
    for i in range(4):
        y = Y0 + (i + 0.5) * P; t = 'b%d' % i; K.put('kz_table_booth', X - 0.03, y); K.mark('table', X - 0.03, y, 0.742, id=t, w=1.22, d=0.72)
        for h, s in ((0, -1), (180, 1)):
            for x in (X - 0.32, X + 0.26): K.mark('seat', x, y + s * 0.6, 0.46, h, table=t, sort='booth', at=[-3.36, round(y + s * 0.34, 3)], plate=[round(x, 3), round(y + s * 0.17, 3)])
        K.lamp('spot', X + 0.02, y, 2.49, lm=1500, k=2900, deg=62, soft=0.7, r=0.025, aim=(X, y, 0.74)); K.put('downlight', X + 0.02, y, 2.5, solid=False)
        D.on(K, -4.92, y, 0.742, 270, ('chopstick_jar', 0.20, 0.0), *([('sauce_bottles', -0.02, 0.02, 90)] if i % 2 else [('napkin_holder', -0.1, 0.0, 90)])); i in (0, 3) and D.on(K, -4.8, y + 0.05, 0.742, 270, ('menu', 0.05, -0.08, 80 + 20 * i))
    for i, s, w, h in ((0, 'art2', 0.56, 0.72), (1, 'art3', 0.62, 0.50), (2, 'art1', 0.62, 0.62), (3, 'art2', 0.56, 0.72)): y = Y0 + (i + 0.5) * P; D.picture(K, s, s, (-W + 0.018, y - w / 2), (-W + 0.018, y + w / 2), 1.28, 1.28 + h, 0.014, frame=oak, wide=0.018)


def middle(K, P_, oak, walnut, black, **_):      # six tables for two, each with a white lamp low over it
    def table(K): P_(K, 'top', -0.34, -0.34, 0.70, 0.34, 0.34, 0.74, oak, 0.007, 3); K.box('foot', -0.24, -0.24, 0, 0.24, 0.24, 0.012, black, 0.003); K.box('leg', -0.03, -0.03, 0.012, 0.03, 0.03, 0.69, black, 0.004); K.box('head', -0.2, -0.2, 0.69, 0.2, 0.2, 0.70, black)
    K.own('kz_table_two', table, solid=[[-0.34, -0.34, 0.34, 0.34, 0.74]])
    for i, x in enumerate((-1.95, -0.05)):
        s = -1 if i == 0 else 1      # (one gets to them from the aisle outside)
        for j, y in enumerate((4.55, 6.75, 8.95)):
            t = 't%d%d' % (i, j); K.put('kz_table_two', x, y); K.mark('table', x, y, 0.74, id=t, w=0.68, d=0.68); D.hang(K, 'kz_white', x, y, 2.16 + 0.10 * ((i + j) % 2), 0.23, 1600, k=2750)
            for h, q in ((0, -1), (180, 1)): D.seat(K, 'chair_curve', x, y + q * 0.34, h, t, 0.22, at=[round(x + s * 0.62, 3), round(y + q * 0.60, 3)], by=0.03, deg=7, out={(0, 1, 0): (0.12, 16), (1, 2, 180): (0.14, -20)}.get((i, j, h)))
            D.on(K, x, y, 0.74, 90, ('chopstick_jar', 0.0, 0.10 * s), (('sauce_bottles', 'napkin_holder', 'candle_votive')[(i + j) % 3], 0.0, -0.10 * s)); (i + 2 * j) % 3 == 0 and D.on(K, x, y - 0.2, 0.74, 0, ('menu', 0.0, 0.0, 14))


def counter(K, P_, oak, walnut, tan, black, steel, brass, warm, **_):      # small tan tiles in front, a thick board on top, the cooks' bench behind it. Its end toward the door is where one pays, or orders to take away
    B0, B1 = 3.45, 9.95
    P_(K, 'bartop', 2.18, B0 - 0.02, 1.0, 2.70, B1, 1.062, oak, 0.012, 3); K.box('barfront', 2.42, B0 + 0.06, 0.10, 2.47, B1, 1.0, tan); K.box('bartoe', 2.47, B0 + 0.04, 0, 2.5, B1, 0.10, black); K.box('barback', 3.18, B0 + 0.4, 0, 3.22, B1, 0.88, steel); K.box('barend', 2.42, B1 - 0.03, 0, 3.22, B1, 0.88, walnut)
    K.box('bench', 2.70, B0 + 0.4, 0.88, 3.24, B1, 0.905, steel, 0.003); P_(K, 'curb', 2.66, B0 + 0.4, 1.0, 2.76, B1, 1.24, walnut, 0.004); P_(K, 'curbtop', 2.62, B0 + 0.4, 1.24, 2.90, B1, 1.268, oak, 0.005); K.block(2.2, B0, 3.24, B1, 1.27)
    P_(K, 'endtop', 2.70, B0 - 0.02, 1.0, W, B0 + 0.42, 1.062, oak, 0.012, 3); K.box('endfront', 2.42, B0 + 0.03, 0.10, W, B0 + 0.08, 1.0, tan); K.box('endtoe', 2.47, B0 + 0.08, 0, W, B0 + 0.11, 0.10, black); K.box('endback', 3.24, B0 + 0.36, 0, 4.20, B0 + 0.4, 1.0, walnut); K.block(2.2, B0, W, B0 + 0.42, 1.1)
    K.pipe('rail', [(2.22, B0 + 0.3, 0.2), (2.22, B1 - 0.1, 0.2)], 0.019, brass, 14, res=1); [K.pipe('bracket', [(2.22, y, 0.2), (2.42, y, 0.2)], 0.009, brass, 8, res=1) for y in [B0 + 0.5 + i * (B1 - B0 - 0.9) / 5 for i in range(6)]]
    K.lamp('panel', 2.35, (B0 + B1) / 2, 0.985, lm=900, k=2900, w=0.02, d=B1 - B0 - 0.3, aim=(2.43, (B0 + B1) / 2, 0.4)); K.box('noseled', 2.335, B0 + 0.12, 0.992, 2.36, B1 - 0.05, 0.9995, warm)
    K.mark('table', 2.43, (B0 + B1) / 2, 1.062, id='bar', w=0.5, d=B1 - B0)
    for i in range(9):
        y = B0 + 0.62 + i * 0.68; D.seat(K, 'stool_wood', 2.18, y, 90, 'bar', 0.24, 0.75, 'stool', at=[1.32, y], by=0.04, deg=12, plate=0.22, out={2: (0.17, 24), 7: (0.06, 60)}.get(i)); D.on(K, 2.40, y, 1.062, 90, ('tw_chopsticks', 0.16, -0.05)); i in (1, 4, 7) and D.on(K, 2.54, y + 0.34, 1.062, 90, ('sauce_bottles', 0.0, 0.0))
        D.hang(K, 'kz_lamp_' + 'abc'[i % 3], 2.52, y, 2.36, 0.2, 90, k=2700, r=0.05)
    K.lamp('panel', 2.50, (B0 + B1) / 2, 2.10, lm=1000, k=2850, w=0.05, d=6.0, aim=(2.44, (B0 + B1) / 2, 1.0))      # (what falls out of the lanterns below: through the paper comes only so much that its drawings stay dark)
    D.crockery(K); y = B0 + 0.62      # bowls wait on the board between guest and cook
    while y < B1 - 0.2: K.put(('tw_bowls', 'dn_bowls', 'dn_bowls_b', 'tw_bowls', 'dn_plates')[r_(K, 5)], 2.77, y, 1.268, h=K.rnd.uniform(0, 360), solid=False); y += K.rnd.uniform(0.26, 0.52)
    K.put('till', 3.60, B0 + 0.2, 1.062, h=0, solid=False); K.put('menu_stack', 2.85, B0 + 0.18, 1.062, h=170, solid=False); K.put('vase_branch', 4.55, B0 + 0.2, 1.062, solid=False); K.put('bag_paper', 4.95, B0 + 0.2, 1.062, h=10, solid=False) if D.have('bag_paper') else None
    K.lamp('panel', 3.7, B0 - 0.005, 0.985, lm=420, k=2900, w=2.4, d=0.02, aim=(3.7, B0 + 0.03, 0.4)); K.box('endled', 2.5, B0 - 0.018, 0.992, W - 0.02, B0 + 0.006, 0.9995, warm); K.lamp('spot', 3.7, 2.5, H - 0.12, lm=900, k=2900, deg=52, soft=0.7, r=0.03, aim=(3.8, B0 + 0.1, 1.06)); K.put('track_lamp', 3.7, 2.5, H - 0.022, h=0, solid=False)


def words(K, P_, walnut, oak, black, gold, **_):      # on the dark boards beside the window, as large as a door; and the bottles at the end of the counter
    K.add('words_r', [(W - 0.0225, 2.95, 1.12), (W - 0.0225, 1.15, 1.12), (W - 0.0225, 1.15, 2.42), (W - 0.0225, 2.95, 2.42)], [(0, 1, 2, 3)], K.slot('word3', 1.8, 1.3)); K.lamp('spot', 3.2, 2.0, H - 0.12, lm=1100, k=3000, deg=46, soft=0.7, r=0.03, aim=(W, 2.05, 1.8)); K.put('track_lamp', 3.2, 2.0, H - 0.003, h=90, solid=False)
    def sake(K):      # tall bottles side by side, each with a paper label, nothing written on it
        for i in range(5):
            c = ('#1c3a2a', '#3b2413', '#16293f', '#2a4a35', '#d9ddd6')[i]; x = -0.24 + i * 0.12; q = (1, 0.96, 1, 0.8, 0.9)[i]; K.turn('b', [[0.001, 0], [0.047, 0], [0.051, 0.008], [0.0515, 0.2 * q], [0.046, 0.245 * q], [0.02, 0.3 * q], [0.0155, 0.335 * q], [0.0155, 0.372 * q]], x, 0, 0, K.paint(c, 0.08, coat=1.0), 14)
            K.turn('cap', [[0.017, 0.352 * q], [0.0185, 0.356 * q], [0.0185, 0.385 * q], [0.001, 0.388 * q]], x, 0, 0, K.paint(('#c9a24a', '#8e1f1f', '#1b1b1d', '#c9a24a', '#e8e4da')[i], 0.35), 12)
            V = [(x + 0.0545 * math.sin(a), -0.0545 * math.cos(a), z * q) for a in [(-0.5 + k / 6) * 2.0 for k in range(7)] for z in (0.055, 0.17)]; K.add('label', V, [(2 * k, 2 * k + 2, 2 * k + 3, 2 * k + 1) for k in range(6)], K.paint(('#efe7d6', '#e4d6b8', '#f1ede4', '#d8c7a2', '#efe7d6')[i], 0.8), smooth=True)
    K.own('kz_sake', sake); x0, x1 = 1.72, 3.14
    for z in (1.12, 1.62, 2.12): P_(K, 'shelf', x0, KY - 0.24, z - 0.03, x1, KY, z, oak, 0.003)
    for x in (x0, x1 - 0.03): P_(K, 'side', x, KY - 0.24, 0.0, x + 0.03, KY, 2.12, walnut, 0.003, axis=2)
    K.box('sake_back', x0 + 0.03, KY - 0.012, 1.09, x1 - 0.03, KY - 0.002, 2.12, gold); K.box('glow_s', x0 + 0.05, KY - 0.03, 1.575, x1 - 0.05, KY - 0.015, 1.588, K.glow('#ffd09a', 6)); K.lamp('panel', (x0 + x1) / 2, KY - 0.12, 2.08, lm=260, k=2800, w=1.3, d=0.03); K.lamp('panel', (x0 + x1) / 2, KY - 0.12, 1.58, lm=260, k=2800, w=1.3, d=0.03); K.block(x0, KY - 0.25, x1, KY, 2.2)
    for x, z, n in ((2.08, 1.12, 'kz_sake'), (2.78, 1.12, 'kz_sake'), (2.08, 1.62, 'dn_bowls'), (2.32, 1.62, 'sake_set'), (2.78, 1.62, 'kz_sake'), (1.92, 1.62, 'dn_bowls_b')): K.put(n, x, KY - 0.12, z, h=180, solid=False)


def r_(K, n): return K.rnd.randrange(n)


def kitchen(K, white, steel, black, walnut, **_):      # what one sees over the counter: stoves with tall pots, a boiler with its baskets, a hood of steel, white tiles, everything lit
    pale = K.paint('#e9dcb4', 0.06, coat=1.0)
    def boiler(K):      # six round wells of boiling water, a basket in each
        K.box('body', -0.40, -0.33, 0.08, 0.40, 0.40, 0.86, steel, 0.004); K.box('toe', -0.36, -0.28, 0, 0.36, 0.38, 0.08, black); K.box('top', -0.41, -0.345, 0.86, 0.41, 0.41, 0.90, steel, 0.005); K.box('knobs', -0.38, -0.345, 0.74, 0.38, -0.33, 0.83, black)
        for i in range(3):
            K.turn('knob', [[0.001, 0.0], [0.022, 0.0], [0.022, 0.02], [0.001, 0.02]], -0.25 + i * 0.25, 0, 0, steel, 12).rotation_euler = (math.pi / 2, 0, 0)
            for j in range(2):
                x, y = -0.26 + i * 0.26, -0.13 + j * 0.30; K.turn('ring', [[0.088, 0.895], [0.104, 0.900], [0.104, 0.916], [0.092, 0.916], [0.088, 0.895]], x, y, 0, steel, 20); K.turn('water', [[0.001, 0.905], [0.090, 0.905]], x, y, 0, pale, 20)
                (i + j) % 3 and (K.pipe('handle', [(x, y - 0.05, 0.915), (x + 0.02, y - 0.15, 1.00), (x + 0.03, y - 0.27, 1.03)], 0.007, black, 7, res=1), K.turn('basket', [[0.070, 0.900], [0.078, 0.935], [0.074, 0.935], [0.066, 0.902]], x, y, 0, steel, 16))
    K.own('kz_boiler', boiler, solid=[[-0.41, -0.35, 0.41, 0.41, 0.92]])
    # along the right wall, seen from the counter from left to right
    K.put('kz_boiler', 4.66, 8.95, h=270); K.put('stove_range', 4.66, 7.95, h=270); K.put('stove_range', 4.66, 7.0, h=270); K.put('kz_boiler', 4.66, 6.05, h=270); K.put('prep_table', 4.72, 4.75, h=270)
    for y in (8.245, 7.655, 7.0): K.put('pot_stock', 4.485, y, 0.89, h=270, solid=False)      # (on the grates, each over a burner of the front row: over the back one lies the shelf of the stove)
    for y in (8.0, 6.1): K.put('range_hood_long', W, y, 2.18, h=270, solid=False)
    K.box('hoodtop', 4.55, 4.98, 2.86, W, 9.15, H, steel, 0.004); K.box('hoodend', 4.55, 4.96, 2.86, W, 4.98, H, steel); P = K.lamp; [P('panel', 4.45, y, 2.17, lm=2300, k=3700, w=0.24, d=1.4) for y in (8.0, 6.1)]; P('panel', 4.55, 4.6, 2.9, lm=1500, k=3700, w=0.24, d=0.9); K.box('klight', 4.43, 4.15, 2.92, 4.67, 5.05, 2.95, K.glow('#fff4e2', 7)); [K.pipe('kstem', [(4.55, y, 2.95), (4.55, y, H)], 0.006, black, 6, res=1) for y in (4.3, 4.9)]
    K.put('shelf_wall_steel', W, 4.75, 1.55, h=270, solid=False); D.on(K, 4.72, 4.75, 0.90, 90, ('cutting_board', -0.30, 0.0), ('containers', 0.25, 0.12), ('bowl_stack', -0.62, 0.10)); D.on(K, 4.93, 4.75, 1.55 + 0.03, 90, ('dn_bowls', -0.40, 0.0), ('dn_bowls_b', -0.12, 0.0), ('dn_plates', 0.20, 0.0), ('tea_pot', 0.48, 0.0))
    for i, n in enumerate(('pan_noodles', 'pan_greens', 'pan_meat', 'pan_noodles', 'pan_shrimp', 'pan_greens')):      # on the cooks' side of the bench: noodles, greens, meat
        y = 4.75 + i * 0.82; K.box('pan', 2.92, y - 0.17, 0.905, 3.20, y + 0.17, 0.93, steel, 0.002); D.have(n) and K.put(n, 3.06, y, 0.925, h=0, solid=False, s=0.60)
    K.box('heat_rail', 3.042, 4.95, 2.30, 3.078, 9.21, 2.336, black, 0.002)      # the lamps that keep the bowls warm hang from a rail, and the rail from the ceiling
    for y in (5.05, 7.08, 9.11): K.pipe('rail_rod', [(3.06, y, 2.33), (3.06, y, H - 0.01)], 0.007, black, 8, res=1); K.turn('rail_rose', [[0.034, H - 0.022], [0.036, H - 0.004], [0.036, H]], 3.06, y, 0, black, 18)
    for i in range(7): K.put('heat_lamp', 3.06, 4.5 + i * 0.86, 2.30, h=270, solid=False) if i % 2 else None; K.lamp('spot', 3.0, 4.5 + i * 0.86, 2.28, lm=330, k=3100, deg=70, soft=0.7, r=0.03, aim=(2.96, 4.5 + i * 0.86, 0.9))
    for x, y, z in ((4.62, 9.02, 1.02), (4.485, 8.245, 1.25), (4.485, 7.0, 1.25), (4.62, 6.12, 1.02), (4.72, 5.90, 1.02)): K.mark('steam', x, y, z)


def behind(K, P_, walnut, oak, boards, white, black, steel, char, clay, **_):      # the pass, the doorway for whoever carries, the way through for the cooks; a plain kitchen behind
    D.partition(K, 'pass', (-W, KY + 0.06), (W, KY + 0.06), 0.12, [(2.35, 5.05, 1.02, 2.0), (5.60, 6.60, 0, 2.2), (8.35, 9.20, 0, 2.2)], boards, white, black)
    P_(K, 'ledge', -2.87, KY - 0.18, 1.0, 0.07, KY + 0.2, 1.03, oak, 0.004); w, h = 4.30, 1.04; K.add('words', [(-2.85, KY - 0.0035, 2.30), (-2.85 + w, KY - 0.0035, 2.30), (-2.85 + w, KY - 0.0035, 2.30 + h), (-2.85, KY - 0.0035, 2.30 + h)], [(0, 1, 2, 3)], K.slot('word1', w, h)); [(K.lamp('spot', x, 9.2, H - 0.12, lm=900, k=3000, deg=48, soft=0.8, r=0.03, aim=(x, KY, 2.8)), K.put('track_lamp', x, 9.2, H - 0.022, h=0, solid=False)) for x in (-1.9, 0.4)]
    K.add('card', [(1.75, KY - 0.0035, 2.32), (4.75, KY - 0.0035, 2.32), (4.75, KY - 0.0035, 3.0), (1.75, KY - 0.0035, 3.0)], [(0, 1, 2, 3)], K.slot('board', 3.0, 0.68)); K.lamp('spot', 3.1, 9.5, H - 0.12, lm=600, k=3000, deg=56, soft=0.8, r=0.03, aim=(3.2, KY, 2.6))
    noren = K.slot('art6', 0.99, 0.78, rough=0.95)
    def curtain(K):      # (one picture goes across all three cloths)
        for i in range(3):
            o = D.cloth(K, 'noren', 0.325, 0.78, noren, 1.2, 0.022, 10, 7, phase=i * 1.7 + 0.4); u = o.data.uv_layers['uv'].data; o.location.x = (i - 1) * 0.33
            for p in o.data.polygons:
                for li in p.loop_indices: v = o.data.vertices[o.data.loops[li].vertex_index].co; u[li].uv = ((i + 0.5 + v.x / 0.33) / 3, 1 + v.z / 0.78)
    K.own('kz_noren', curtain); K.put('kz_noren', 1.0, KY - 0.03, 2.1, h=180, solid=False); K.pipe('nrod', [(0.47, KY - 0.03, 2.115), (1.53, KY - 0.03, 2.115)], 0.013, walnut, 10, res=1); [K.box('nholder', x - 0.011, KY - 0.047, 2.096, x + 0.011, KY + 0.002, 2.134, black, 0.002) for x in (0.49, 1.51)]
    D.door(K, -4.25, KY, 180, leaf=walnut, frame=black, sign=K.slot('art5', 0.15, 0.15)); K.lamp('spot', -4.2, 9.95, H - 0.1, lm=500, k=2900, deg=60, soft=0.8, r=0.03)
    K.box('pass_rail', -2.60, KY + 0.322, 2.50, -0.20, KY + 0.358, 2.536, black, 0.002); [K.pipe('pass_rod', [(x, KY + 0.34, 2.53), (x, KY + 0.34, 2.986)], 0.007, black, 8, res=1) for x in (-2.50, -1.40, -0.30)]
    for i in range(3): K.put('heat_lamp', -2.25 + i * 0.85, KY + 0.34, 2.50, h=180, solid=False); K.lamp('spot', -2.25 + i * 0.85, KY + 0.1, 1.7, lm=260, k=2600, deg=80, soft=0.6, r=0.03)
    for x, y, lm in ((-1.5, 12.5, 2600), (2.0, 12.4, 2000)): K.lamp('panel', x, y, 2.95, lm=lm, k=3800, w=1.2, d=0.3); K.box('klight', x - 0.6, y - 0.15, 2.96, x + 0.6, y + 0.15, 2.985, K.glow('#fff6e8', 7))
    K.box('kceil', -W, KY + 0.12, 2.985, W, DEEP, 3.03, K.paint('#d9d9d6', 0.8)); D.line(K, DEEP, [('stove_wok', -2.65), ('stove_range', -1.45), ('fryer', -0.75), ('prep_table', 0.60), ('fridge_steel', 2.35), ('fridge_steel', 3.25), ('range_hood_long', -1.95, 2.72), ('shelf_wall_steel', 0.60, 1.55), ('pans_hanging', -3.95, 1.95)]); K.put('prep_table', -2.05, 11.55, h=0); K.put('prep_table', -0.55, 11.55, h=0)
    D.on(K, -2.05, 11.53, 0.9, 0, ('cutting_board', -0.35, 0.0), ('dn_plates', 0.1, 0.1), ('dn_plates', 0.38, 0.08), ('containers', 0.55, -0.1)); D.on(K, -0.55, 11.53, 0.9, 0, ('dn_bowls', -0.5, 0.1), ('dn_bowls', -0.3, 0.12), ('dn_bowls_b', -0.08, 0.05), ('cutting_board', 0.35, -0.05)); D.on(K, 0.60, 13.2, 0.9, 180, ('pot_stock', 0.4, 0.0), ('containers', -0.2, 0.0))
    for x, z in ((-2.65, 1.15), (-1.45, 1.12), (0.20, 1.25)): K.mark('steam', x, 13.05, z)


def entry(K, P_, walnut, oak, black, seat, char, **_):      # the desk where one is met, a bench to wait on, a word on a stand
    def host(K):
        P_(K, 'htop', -0.3, -0.24, 1.06, 0.3, 0.22, 1.095, oak, 0.005, 2); K.box('hbox', -0.26, -0.17, 0.05, 0.26, 0.18, 1.06, char, 0.002, 1); K.box('htoe', -0.24, -0.14, 0, 0.24, 0.16, 0.05, black); K.box('hled', -0.27, -0.222, 1.052, 0.27, -0.205, 1.06, K.glow('#ffd9a8', 6)); [P_(K, 'hslat', x - 0.012, -0.192, 0.05, x + 0.012, -0.17, 1.05, oak, 0.002) for x in [-0.252 + i * 0.042 for i in range(13)]]
        K.box('book', -0.17, -0.1, 1.095, 0.1, 0.12, 1.112, K.paint('#1c2230', 0.6), 0.002, 1); K.box('page', -0.16, -0.094, 1.112, 0.094, 0.114, 1.116, K.paint('#ece6d8', 0.8))
    K.own('kz_host', host, solid=[[-0.3, -0.24, 0.3, 0.22, 1.1]]); K.put('kz_host', -1.75, 2.58, h=225); D.on(K, -1.62, 2.65, 1.095, 0, ('candle_lamp', 0, 0)); K.mark('stand', -1.36, 2.96, h=225, role='host'); K.lamp('spot', -2.2, 1.7, H - 0.1, lm=2800, k=2900, deg=66, soft=0.8, r=0.03, aim=(-1.9, 2.3, 1.0))
    for y in (0.9, 2.2): K.lamp('spot', -3.4, y, H - 0.02, lm=1800, k=2900, deg=80, soft=0.8, r=0.03); K.put('downlight', -3.4, y, H, solid=False)      # (whoever looks in from the bright hall sees a floor there, and somebody who waits)
    D.slats(K, 'kz_fence', 1.1, 0.05, 2.25, walnut, 0.10, 0.02, 0.045, solid=[[-0.55, -0.04, 0.55, 0.04, 2.2]]); K.put('kz_fence', -1.25, 3.42, h=180); [K.box('fence_foot', x - 0.03, 3.29, 0, x + 0.03, 3.55, 0.052, walnut, 0.003) for x in (-1.76, -0.74)]
    P_(K, 'bwait', -W, 0.95, 0.36, -4.66, 2.75, 0.42, walnut, 0.005, 2); [K.box('bleg', -W, y, 0, -4.70, y + 0.05, 0.36, black, 0.002) for y in (1.07, 2.58)]; K.block(-W, 0.95, -4.66, 2.75, 0.44); D.soft(K, 'bpad', -W + 0.02, 0.97, 0.42, -4.67, 2.73, 0.475, seat, 0.02, (0, 0, 0.012), n=5, wob=0.004)
    D.picture(K, 'art1b', 'art3', (-W, 1.10), (-W, 2.60), 1.10, 2.30, 0.02, frame=oak, wide=0.022, deep=0.035); K.lamp('spot', -3.5, 1.8, H - 0.12, lm=1500, k=2900, deg=46, soft=0.7, r=0.025, aim=(-W, 1.85, 1.6)); K.put('track_lamp', -3.5, 1.8, H - 0.022, h=270, solid=False); K.put('plant_snake', -4.78, 0.45); K.put('umbrella_stand', -1.72, 0.30)
    def stand(K): K.box('foot', -0.16, -0.13, 0, 0.16, 0.13, 0.015, black, 0.003); K.pipe('post', [(0, 0, 0.01), (0, 0, 1.10)], 0.011, black, 10, res=1); K.box('plate', -0.17, -0.012, 1.08, 0.17, 0.006, 1.36, black, 0.003); K.add('word', [(-0.155, -0.0155, 1.095), (0.155, -0.0155, 1.095), (0.155, -0.0155, 1.345), (-0.155, -0.0155, 1.345)], [(0, 1, 2, 3)], K.slot('word2', 0.31, 0.25))
    K.own('kz_wait', stand, solid=[[-0.16, -0.13, 0.16, 0.13, 1.3]]); K.put('kz_wait', -2.15, 0.95, h=228)


def above(K, P_, walnut, black, steel, **_):      # battens that catch the light, a duct, tracks
    for i in range(24): x = -2.95 + i * 0.19; P_(K, 'batten', x - 0.017, 3.7, 2.96, x + 0.017, 10.2, 3.05, walnut, 0.002)
    for y in (4.0, 7.0, 10.0): P_(K, 'bearer', -3.02, y - 0.02, 3.05, 1.50, y + 0.02, 3.12, walnut, 0.002); [K.pipe('rod', [(x, y, 3.11), (x, y, H)], 0.005, black, 6, res=1) for x in (-2.8, 1.3)]
    K.pipe('duct', [(-4.4, 2.2, 3.22), (4.4, 2.2, 3.22)], 0.15, black, 20, res=1); [K.pipe('track', [(x0, y, H - 0.0118), (x1, y, H - 0.0118)], 0.012, black, 6, res=1) for x0, x1, y in ((-3.6, 4.2, 1.8), (-2.4, 4.0, 2.5), (-2.3, 0.8, 9.2))]
    for x in (-3.6, -1.2, 1.2, 3.6): K.pipe('duct_band', [(x, 2.2 + 0.151 * math.cos(a), 3.22 + 0.151 * math.sin(a)) for a in [math.tau * i / 18 for i in range(18)]], 0.007, black, 6, cyclic=True, res=1); K.pipe('duct_rod', [(x, 2.2, 3.365), (x, 2.2, H - 0.002)], 0.006, black, 6, res=1)
    for x in (0.6, 2.6): K.lamp('spot', x, 1.8, H - 0.12, lm=700, k=2900, deg=70, soft=0.8, r=0.03, aim=(x, 1.7, 0)); K.put('track_lamp', x, 1.8, H - 0.022, h=180, solid=False)
    for y in (4.2, 6.4, 8.6): K.lamp('spot', 0.95, y, 2.95, lm=800, k=2900, deg=74, soft=0.8, r=0.03, aim=(0.95, y, 0)); K.lamp('spot', -2.95, y + 0.6, 2.95, lm=1000, k=2900, deg=74, soft=0.8, r=0.03, aim=(-2.95, y + 0.6, 0))


def small(K):
    D.fittings(K, [('switch', 0.20, KY, 180, 1.14, 3), ('exit', 1.0, KY, 180, 2.24), ('exit', -3.38, 0.0, 0, 3.12), ('extinguisher', -W, 3.12, 90, 0.95), ('outlet', -W, 0.75, 90), ('speaker', -W, 0.35, 90, 2.75), ('speaker', W, 3.1, 270, 2.75), ('hooks', W - 0.018, 0.62, 270, 1.66, 3), ('vent', -3.35, KY, 180, 2.75, 0.5, 0.2)],
        [('sprinkler', -3.2, 2.6), ('sprinkler', 1.0, 2.9), ('sprinkler', 3.9, 1.3), ('sprinkler', 1.7, 5.6), ('sprinkler', 1.7, 8.6), ('sprinkler', -4.0, 5.9, 2.5), ('sprinkler', -4.0, 9.3, 2.5), ('smoke', 0.2, 2.8), ('smoke', 1.7, 7.0), ('camera', 1.4, 3.1), ('vent', -4.2, 1.2), ('vent', 1.8, 4.4), ('vent', 1.8, 9.9)])


def ways(K):
    way = lambda *p, **k: K.mark('way', 0, 0, pts=[list(q) for q in p], **k)
    way((-3.38, 0), (-3.38, 1.6), (-2.95, 3.1), (-2.95, 10.3), (0.95, 10.3)); way((-3.38, 1.6), (-0.9, 1.68), (0.95, 1.72), (0.95, 10.3)); way((0.95, 1.72), (3.6, 1.72), (4.4, 1.72)); way((3.6, 1.72), (3.6, 2.75)); way((-2.95, 10.3), (-3.3, 10.5), (-4.2, 10.5))
    way((0.95, 10.3), (1.0, 11.0), (1.0, 12.2), (-0.8, 12.35), (-3.6, 12.35)); way((1.0, 12.2), (3.68, 12.1), (3.68, 10.9), (3.72, 10.1), (3.72, 4.3), staff=1); way((-3.38, 1.6), (-2.35, 2.75), (-1.36, 2.96), staff=1)
    for y, h in ((5.4, 270), (7.5, 90), (9.0, 270)): K.mark('stand', 3.72, y, h=h, role='cook')
    K.mark('stand', -1.6, 12.35, h=180, role='cook'); K.mark('stand', 0.55, 10.35, h=200, role='server'); K.mark('stand', -2.95, 3.6, h=180, role='server'); K.mark('stand', 3.70, 4.30, h=180, role='cashier')
    K.mark('order', 3.60, 2.92, 1.062, 0, at=[3.45, 3.65]); K.mark('idle', 3.6, 2.15, h=0, role='queue', n=2); K.mark('idle', 1.25, 9.9, h=90, role='bar')
