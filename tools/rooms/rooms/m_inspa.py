# inSpa, Bellevue Square, level 2: a day spa behind large panes in cream frames. Slate gray boards, cream walls and one the color of dark teal with small shelves on it. Behind the left panes the curved white desk and a tall white counter; straight ahead a white cupboard with round arches and a chest of dark red wood,
# beside the way in white ladders of shelves full of jars before a white pillar, a board that says welcome; behind the right panes a sheet of milky glass, before it white open boxes and a screen; at the back doors to the quiet rooms.
import math
import parts as P, stores as S, beauty as B, dining as D, salons as Z
from parts import At
Q = S.store('inspa', 8.4); W, DEEP, H = 6.93, 8.4, 3.5; XG, YG, YW = 3.45, 2.70, 3.70      # the milky glass: from where on, how far behind the panes
O = [[-W, 0], [W, 0], [W, YG], [XG, YG], [XG, DEEP], [-W, DEEP]]
ROOM = dict(w=2 * W, d=DEEP, h=H, front=dict(Q['front'], door=[-0.2, 2.5], filled=1), panes=[], seed=103, outline=O)
LOOKS = [dict(id='inspa', cap='#f7f5ef', trim='#c9b48a', welcome=dict(text='Welcome Back!\nfacials\nmassage\nwaxing\npeels', face='cormorant', ink='#3a3f45', back='#ffffff', rows=[1.3, 0.9, 0.9, 0.9, 0.9]), art1='drops', art2='leaves', tv1='water')]
SPA = ['#ffffff', '#5b7fa6', '#2f4a6b', '#e8a23a', '#8fb39a', '#f3ead8', '#c9d8e4', '#b5533f']
CARE = [('jar_low', 0.25, SPA, 'Body scrub', 38), ('bt_pump', 0.25, SPA, 'Body lotion', 32), ('bt_slim', 0.23, SPA, 'Massage oil', 28), ('box_up', 0.26, SPA, 'Face peel', 54), ('tube_up', 0.26, SPA, 'Foot cream', 22), ('candle_big', 0.33, SPA[:1] + SPA[5:7], 'Scented candle', 30)]


def build(K):
    m = dict(K=K, T=At(K), f=P.fixtures(K), floor=K.mat('wood_floor', tint='#5a564d', rough=0.9), cream=K.paint('#f0e7d2', 0.8), slate=K.paint('#2f5663', 0.8), white=K.paint('#f7f4ec', 0.4), silver=K.paint('#cfd2d3', 0.2, 1.0), led=K.glow('#fff6e8', 5.0), dark=K.paint('#4a443c', 0.7), red=K.mat('wood_oak', tint='#7a2f2a'), milk=K.glow('#dff0ee', 0.9), black=K.paint('#1b1c1e', 0.4))
    for part in (shell, desk, ladders, cupboard, glassed, lounge, doors, overhead): part(**m)
    ways(K); B.brighter(K, 1.7, 60, 3400); P.wear(K, 0.08); P.tidy(K)
    K.cam('a', (1.1, 0.4, 1.6), (-0.6, 8.0, 1.3), 18); K.cam('b', (-6.0, 4.9, 1.6), (3.0, 4.6, 1.3), 18); K.cam('c', (2.4, 7.6, 1.6), (-5.0, 1.6, 1.3), 18); K.cam('d', (3.4, 0.5, 1.6), (6.0, 2.7, 1.2), 20); K.cam('w', (-3.4, -5.6, 1.6), (0.6, 5.0, 1.4), 23)


def shell(K, floor, cream, slate, white, **_): S.shell(K, O, floor, {1: cream, 2: cream, 3: cream, 4: cream, 5: slate, 'all': cream}, K.paint('#faf6ea', 0.9), [1, 2, 3, 4, 5], H, white, 0.16); B.lintel(K, O, [0], H, cream); P.along(At(K, 0, DEEP), 'crown', -W, XG, H - 0.10, P.CROWN, white)


def desk(K, T, white, dark, slate, black, **_):      # a bow of white panels, a taller plain counter at its left end; on the teal wall two narrow shelves with pink jars
    A = At(K, -4.15, 2.75); r0, r1 = 1.05, 1.62; t0, t1, n = math.radians(188), math.radians(300), 16; pt = lambda r, i: (r * math.cos(t0 + (t1 - t0) * i / n), r * math.sin(t0 + (t1 - t0) * i / n)); L = [pt(r1, i) for i in range(n + 1)] + [pt(r0, i) for i in range(n, -1, -1)]; h = 1.02
    B.skin(A, 'toe', B.grow(L, -0.05), 0, 0.08, dark); B.skin(A, 'body', B.grow(L, -0.01), 0.08, h - 0.04, white); B.plate(A, 'top', B.grow(L, 0.03), h - 0.04, h, white, 0.005)
    for i in range(0, n, 4): A.mesh('field', [(*pt(r1 + e, i + u), z) for e, k in ((0.0, 0), (0.012, 1)) for u, z in ((0.35, 0.20), (3.65, 0.20), (3.65, 0.86), (0.35, 0.86))], [(4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], white)
    at = lambda deg, r=(r0 + r1) / 2: (-4.15 + r * math.cos(math.radians(deg)), 2.75 + r * math.sin(math.radians(deg)))
    for i in range(0, n, 2): t = 188 + 112 * (i + 1) / n; K.solid.append(dict(box=[-0.22, -0.29, 0.22, 0.29, h], x=at(t)[0], y=at(t)[1], h=(90 - t) % 360, z=0))
    B.till(K, *at(262), h, 8, 0.72, 0.72); K.put('vase_flowers', *at(218), h, solid=False); K.put('candle_big', *at(288), h, h=200, solid=False, tint='#e8b8a8')
    T.box('tall', -6.35, 1.35, 0.0, -5.85, 1.95, 1.22, white, 0.004); K.block(-6.35, 1.35, -5.85, 1.95, 1.22); K.put('candle_big', -6.1, 1.65, 1.22, h=180, solid=False, tint='#c98a5a'); K.put('plant_small_a', -6.12, 1.82, 1.22, solid=False)
    C = At(K, -W, 0, 90); [C.box('ledge', a - 0.45, -0.18, z - 0.03, a + 0.45, 0, z, white, 0.002, 0) for a, z in ((3.0, 1.62), (4.3, 1.62), (3.65, 2.05))]; [C.put('jar_low', a, -0.08, z, solid=False, tint=c, s=0.9) for a, z, c in ((2.85, 1.62, '#e79aa8'), (4.2, 1.62, '#f3d9c8'), (4.5, 1.62, '#e79aa8'), (3.65, 2.05, '#ffffff'))]; C.pic('art1', 6.4, 1.75, 1.6, 1.1, -0.02)


def ladders(K, white, cream, **_):      # white ladders that lean on a short wall across the way in and on the wall behind it, a board on every rung
    def ladder(A):
        for x in (-0.44, 0.44): A.mesh('rail', [(x + s * 0.017, y + b, z) for z, y in ((0.0, -0.42), (2.12, -0.06)) for s, b in ((-1, -0.035), (1, -0.035), (1, 0.035), (-1, 0.035))], [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)], white)
        for z in (0.25, 0.62, 0.98, 1.33, 1.67, 1.98): y = -0.42 + z / 2.12 * 0.36; A.box('board', -0.425, y - 0.10, z - 0.022, 0.425, 0.0, z, white, 0.002, 0)
    P.own(K, 'ladder_white', ladder, solid=[[-0.46, -0.50, 0.46, 0, 2.1]])
    for n, y in enumerate((None, None, 5.35, 6.60)):
        a, h = ((1.97 + n * 0.98 - 0.02, YW), 0) if y is None else ((XG, y), 90); K.put('ladder_white', *a, h=(h + 180) % 360); R = S.Rack(K, 'L%d' % n, 'shelf', *D.to(*a, h, -0.56), h, 1.3, 0.9)
        for z in (1.33, 0.98, 1.67, 0.62, 1.98, 0.25): B.stock(K, D.to(*a, h, -(0.42 - z / 2.12 * 0.36) - 0.10, -0.41), h, z, 0.82, CARE, R, 0.06, (1, 2), (0.01, 0.06))
        R.done()
    Z.partition(K, 1.44, YW, XG, YW + 0.14, H, cream); [K.lamp('spot', x, YW - 1.5, H - 0.03, lm=1000, k=3200, deg=52, soft=0.7, aim=(x, YW, 1.2)) for x in (1.95, 2.9)]; A = At(K, 2.62, 2.30); A.box('foot', -0.26, -0.18, 0, 0.26, 0.18, 0.02, white, 0.003); A.box('post', -0.02, -0.02, 0.02, 0.02, 0.02, 1.0, white, 0.002, 2); A.box('board', -0.30, -0.05, 0.95, 0.30, -0.02, 1.80, white, 0.004); B.sign(A, 'welcome', 0, 1.375, 0.54, 0.80, -0.052); K.block(2.32, 2.10, 2.92, 2.50, 1.75)


def cupboard(K, white, cream, red, led, dark, **_):      # white, with an arched head over each of its two halves, shelves above and doors below; beside it a chest of dark red wood
    R = At(K, -1.55, DEEP); a, h = 0.95, 2.55; R.box('base', -a, -0.44, 0, a, 0, 0.78, white, 0.004); [R.box('door', x0 + 0.03, -0.452, 0.10, x0 + a / 2 - 0.03, -0.44, 0.72, white, 0.004) for x0 in (-a, -a / 2, 0, a / 2)]; [R.box('side', x - 0.02, -0.34, 0.78, x + 0.02, 0, h, white, 0.002, 2) for x in (-a + 0.02, 0, a - 0.02)]; R.face('back', -a, 0.78, a, h, -0.004, cream); K.block(-1.55 - a, DEEP - 0.45, -1.55 + a, DEEP, 1.0); RR = S.Rack(K, 'C0', 'shelf', -1.55, DEEP - 0.46, 0, 1.3, 1.8)
    for x0 in (-a + 0.04, 0.02):
        w = a - 0.06; n = 12; r = w / 2; [R.box('board', x0, -0.33, z - 0.02, x0 + w, 0, z, white, 0.001, 0) for z in (1.15, 1.50, 1.85)]; [B.stock(K, (-1.55 + x0, DEEP - 0.31), 0, z, w, CARE, RR, 0.06, (1, 2), (0.01, 0.05)) for z in (1.50, 1.15, 1.85, 0.78)]
        V = [(x0 + r + r * math.cos(math.pi * i / n), 2.12 + 0.30 * math.sin(math.pi * i / n)) for i in range(n + 1)]; R.mesh('arch', [(x, -0.34, z) for x, z in V] + [(x, -0.34, h) for x, z in V], [(i + 1, i, n + 1 + i, n + 2 + i) for i in range(n)], white)
    RR.done(); R.box('head', -a - 0.03, -0.38, h, a + 0.03, 0, h + 0.09, white, 0.006, 0); K.lamp('panel', -1.55, DEEP - 0.30, h - 0.04, lm=520, k=3300, w=1.7, d=0.05, aim=(-1.55, DEEP, 1.4)); B.line(K, -2.4, DEEP - 0.27, -0.7, DEEP - 0.27, 1.82, 360, 3300, aim=(0, 0.2, -0.7))
    C = At(K, 0.35, DEEP); C.box('chest', -0.52, -0.44, 0.06, 0.52, -0.02, 0.86, red, 0.006, 0); [C.box('drawer', -0.50, -0.455, 0.10 + j * 0.25, 0.50, -0.44, 0.33 + j * 0.25, red, 0.003, 0) for j in range(3)]; K.block(-0.17, DEEP - 0.46, 0.87, DEEP, 0.9); C.put('vase_flowers', -0.2, -0.24, 0.86, solid=False); C.put('candle_big', 0.25, -0.24, 0.86, solid=False, tint='#ffffff'); P.board(C, 'art2', 0, 1.75, 0.8, 0.95, white, 0.0, 0.03, 0.05)


def glassed(K, white, milk, silver, black, cream, **_):      # behind the right panes: milky glass in cream frames, open boxes with jars, a screen
    A = At(K, 0, YG); A.quad('milk', [(XG + 0.02, -0.02, 0.10), (W - 0.02, -0.02, 0.10), (W - 0.02, -0.02, 2.75), (XG + 0.02, -0.02, 2.75)], milk); [A.box('bar', x - 0.025, -0.05, 0, x + 0.025, -0.021, 2.80, white, 0.002, 2) for x in [XG + 0.03 + i * (W - XG - 0.06) / 4 for i in range(5)]]; [A.box('bar', XG, -0.05, z, W, -0.021, z + 0.05, white, 0.002, 0) for z in (0.05, 2.75)]
    B_ = At(K, 5.05, 2.35); L = Z.cubes(B_, -1.05, 1.05, 0.06, 1.30, 5, 3, 0.34, white, cream); [B.stock(K, (5.05 + a0, 2.35 - 0.32), 0, z, a1 - a0, CARE[:4] + CARE[5:], None, 0.06, (1, 1), (0.03, 0.08)) for a0, a1, z in L]; B_.box('screen', -0.52, -0.22, 1.42, 0.52, -0.18, 2.02, black, 0.004); B_.box('foot', -0.12, -0.28, 1.31, 0.12, -0.10, 1.42, black, 0.002); B.sign(B_, 'tv1', 0, 1.72, 0.98, 0.55, -0.222, 1.0)
    K.put('plant_monstera', 6.25, 1.05, h=40); K.put('armchair', 4.05, 1.15, h=110); K.mark('seat', 4.05, 1.15, 0.44, 110, sort='sofa', role='client', at=[3.30, 0.75])


def lounge(K, T, white, slate, **_):      # the middle: a white table of two boards with what the house sells, two armchairs with a small table to wait in, a blue mat before the desk, a tall plant
    x, y, a, b, h = -0.45, 5.72, 0.85, 0.40, 0.78; A = At(K, x, y); A.box('top', -a, -b, h - 0.035, a, b, h, white, 0.003); A.box('low', -a + 0.05, -b + 0.05, 0.24, a - 0.05, b - 0.05, 0.265, white, 0.002); [A.box('leg', u - 0.025, v - 0.025, 0, u + 0.025, v + 0.025, h - 0.035, white, 0.002, 2) for u in (-a + 0.04, a - 0.04) for v in (-b + 0.04, b - 0.04)]; A.box('step', -0.42, -0.15, h, 0.42, 0.15, h + 0.12, white, 0.003, 0); K.block(x - a, y - b, x + a, y + b, h)
    for n, g in enumerate((0, 180)): R = S.Rack(K, 'T%d' % n, 'table', *D.to(x, y, g, -b - 0.36), g, h + 0.2, 1.5); B.stock(K, D.to(x, y, g, -b + 0.03, -a + 0.04), g, h, 2 * a - 0.08, CARE, R, 0.06, (1, 2), (0.02, 0.10)); R.done()
    K.put('vase_hydrangea', x, y, h + 0.12, h=20, solid=False, s=0.8); [K.put('candles_three' if i % 2 else 'candle_big', x + u, y, h + 0.12, solid=False, s=0.8, **({} if i % 2 else dict(tint='#f3ead8'))) for i, u in enumerate((-0.31, 0.32))]; [K.put('towels', x + u, y + v, 0.265, h=q, solid=False, tint=c) for u, v, q, c in ((-0.58, 0.02, 0, '#ffffff'), (-0.14, -0.03, 4, '#c9d8e4'), (0.32, 0.02, 356, '#ffffff'), (0.62, -0.04, 90, '#5b7fa6'))]
    for u, g, to in ((-4.25, 90, [-3.80, 5.52]), (-2.60, 270, [-3.02, 5.42])): K.put('armchair', u, 6.20, h=g); K.mark('seat', u, 6.20, 0.44, g, sort='sofa', role='client', at=to)
    K.put('table_side', -3.42, 6.50); K.put('candle_big', -3.42, 6.50, 0.5, solid=False, tint='#c9d8e4'); K.put('plant_ficus', -6.40, 4.85, h=70); K.put('rug_blue', -1.30, 2.45, 0.001, h=8, solid=False, s=0.55)


def doors(K, f, white, silver, **_): R = At(K, 0, DEEP); [(P.door(R, x - 0.45, x + 0.45, 2.15, white, silver, white), P.casing(R, x - 0.45, x + 0.45, 2.15, white)) for x in (-5.7, -3.9, 1.95)]; P.exit_sign(R, f, 1.95, 2.5)


def overhead(K, f, white, **_): B.cans(K, [p for p in B.grid(-6.0, 1.3, 2.4, 7.4, 5, 4)] + [(4.2, 1.3), (6.0, 1.3)], H, 760, 3300, 72, white, glow=12); [K.lamp('panel', x, 4.0, H - 0.05, lm=1000, k=3300, w=4, d=6) for x in (-4.4, 0.6)]; K.lamp('panel', 5.0, 1.3, H - 0.05, lm=700, k=3600, w=3.4, d=2.0); [K.lamp('spot', x, DEEP - 1.6, H - 0.03, lm=1000, k=3300, deg=58, soft=0.7, aim=(x, DEEP, 1.6)) for x in (-1.6, 0.4)]; [K.lamp('spot', XG - 1.7, y, H - 0.03, lm=900, k=3300, deg=56, soft=0.7, aim=(XG, y, 1.4)) for y in (5.35, 6.6)]; P.sprinkler(K, f, 0.4, 3.6, H)


def ways(K):
    W_ = S.way(K); W_((1.1, 0.0), (1.1, 1.5), (0.7, 3.4), (0.85, 4.2), (1.95, 4.9), (2.05, 6.0), (2.05, 7.2), (0.35, 7.25), (-1.55, 7.2), (-3.9, 7.4), (-5.7, 7.4), (-5.9, 5.8), (-4.2, 5.1), (-1.9, 4.6), (0.7, 3.4)); W_((1.1, 1.5), (-1.2, 1.4), (-2.4, 1.0), (-4.0, 0.62), (-1.2, 1.4)); W_((-1.9, 4.6), (-1.7, 3.0), (-1.2, 1.4)); W_((1.1, 1.5), (2.7, 0.62), (3.30, 0.70))
    K.mark('way', 0, 0, pts=[[-4.2, 5.1], [-4.0, 3.6], [-4.25, 2.15]], staff=1); K.mark('idle', 2.1, 5.6, 0, 90, role='browse'); K.mark('staff', 0, 0, 0, 0, top='#3a4a58', legs='#26282c')
