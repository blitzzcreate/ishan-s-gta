# CHANEL Fragrance and Beauty, Bellevue Square, level 1: black and white and nothing between but skin. A polished white floor with a black line round it, black lacquer frames that hold white glowing shelves, on the left the perfumes, on the right the make-up,
# two long black islands with white tops, mirrors with lamps and trays of testers, black stools, a long panel of light over them in a black ceiling field, and at the end the name on black.
import math
import parts as P, stores as S, beauty as B, dining as D
from parts import At
Q = S.store('chanel_beauty', 13.6); W, DEEP, H = Q['w'] / 2, 13.6, 3.6
ROOM = dict(w=Q['w'], d=DEEP, h=H, front=dict(Q['front'], door=[-1.3, 1.3], filled=1), panes=[], seed=71)
LOOKS = [dict(id='chanel', cap='#131315', trim='#cfb27a', label='#f6f4ef', ink='#17171a', brand=dict(text='CHANEL', face='mont', ink='#ffffff', back='#0f0f11', space=0.10, h=0.5), art1=dict(art='petals', colors=['#ffffff', '#f6f2ec', '#efe6da', '#ffffff'], deep='#b9aa98', back=['#0f0f11', '#1c1b1b', '#2a2724']), art2=dict(art='strokes'), art3=dict(art='smear', colors=['#a3182a', '#c9394a', '#7a1424', '#d9777a', '#8f2a3a', '#e0a08f'], back=['#f4ece4', '#eadfd3', '#dccab8']),
    word1=dict(text='FRAGRANCE', face='mont', ink='#ffffff', back='#0f0f11', space=0.25), word2=dict(text='MAKEUP', face='mont', ink='#ffffff', back='#0f0f11', space=0.25), word3=dict(text='SKIN CARE', face='mont', ink='#ffffff', back='#0f0f11', space=0.25))]
INK, MILK, GOLD, SKINS = ['#151517', '#1d1d20'], ['#ffffff', '#f4f1ea', '#ece6dc'], ['#e6cf9f', '#efdcb8', '#d9b878', '#f3e6cf'], ['#e8c8aa', '#d3a27a', '#b57d55', '#f0dcc8']
SCENT = [('flacon_a', 0.25, GOLD, 'Eau de parfum, 100 ml', 172), ('flacon_a', 0.25, GOLD + ['#f0c9c6', '#d9e4e6'], 'Eau de parfum, 50 ml', 128), ('flacon_c', 0.25, GOLD + INK[:1], 'Eau de toilette', 112), ('box_up', 0.26, MILK, 'Eau de parfum, boxed', 172)]
MAKE = [('lip_tray', 0.27, None, 'Lipstick', 50), ('jar_low', 0.25, INK, 'Loose powder', 58), ('box_low', 0.27, INK, 'Eye shadow, four shades', 68), ('flacon_c', 0.25, SKINS, 'Foundation', 65), ('tube_up', 0.26, INK + MILK[:1], 'Mascara base', 38)]
CARE = [('jar_low', 0.25, MILK + INK[:1], 'Cream', 135), ('bt_slim', 0.23, MILK, 'Toner', 75), ('bt_drop', 0.25, MILK + GOLD[:1], 'Serum', 150), ('bt_pump', 0.25, MILK, 'Hand cream', 65), ('box_up', 0.26, MILK, 'Cream, boxed', 135)]


def build(K):
    m = dict(K=K, T=At(K), f=P.fixtures(K), floor=K.mat('marble_white', tint='#ffffff', size=0.96, rough=0.55), black=K.paint('#0f0f11', 0.14, coat=0.7), satin=K.paint('#151517', 0.45), white=K.paint('#fbfaf6', 0.35), wall=K.paint('#f3f0ea', 0.7), led=K.glow('#fffaf0', 5.0), pane=K.glow('#fffaf2', 1.15), glass=K.paint('#e6efee', 0.05, coat=0.8), brass=K.paint('#cfb27a', 0.22, 1.0), seat=K.mat('leather', tint='#1c1c1e'))
    for part in (shell, walls, islands, rear, overhead): part(**m)
    ways(K); B.brighter(K, 0.68, 45, 3700); P.wear(K, 0.05); P.tidy(K)
    K.cam('a', (0.0, 0.4, 1.62), (0.0, 9.0, 1.4), 19); K.cam('b', (-1.7, 1.6, 1.62), (3.4, 8.2, 1.35), 20); K.cam('c', (1.9, 10.8, 1.62), (-2.6, 3.0, 1.35), 19); K.cam('d', (-1.6, 5.2, 1.58), (0.4, 6.4, 1.1), 26); K.cam('w', (0.0, -4.0, 1.62), (0.0, 5.0, 1.5), 24)


def shell(K, T, floor, wall, black, satin, **_):
    B.hall(K, Q['P'], floor, wall, K.paint('#f7f5f0', 0.9), black, 0.10, closed=Q['closed'], H=H); o = 0.62; b = 0.07
    for x0, y0, x1, y1 in ((-W + o, 1.3, -W + o + b, DEEP - 1.4), (W - o - b, 1.3, W - o, DEEP - 1.4), (-W + o, 1.3 - b, W - o, 1.3), (-W + o, DEEP - 1.4, W - o, DEEP - 1.4 + b)): T.box('line', x0, y0, 0, x1, y1, 0.0012, black, 0)


ZS = (0.80, 1.16, 1.50, 1.84); BW, TOP = 1.62, 2.30


def walls(K, black, satin, white, led, pane, glass, brass, **_):      # black frames; behind the boards of glass a white wall that glows
    def bay(A):
        a = BW / 2; A.box('toe', -a, -0.36, 0, a, 0, 0.07, satin, 0, caps=(0, 0)); [A.box('door', x0 + 0.0015, -0.42, 0.07, x1 - 0.0015, 0, 0.77, black, 0.002, 2) for x0, x1 in ((-a, -a / 3), (-a / 3, a / 3), (a / 3, a))]; A.box('top', -a, -0.43, 0.77, a, 0, 0.80, white, 0.002, 0); [A.box('frame', s * a - (0.055 if s > 0 else 0), -0.36, 0.80, s * a + (0.055 if s < 0 else 0), 0, TOP, black, 0.002, 2) for s in (-1, 1)]; A.box('frame', -a, -0.36, TOP - 0.05, a, 0, TOP + 0.16, black, 0.002, 0); A.face('pane', -a + 0.055, 0.80, a - 0.055, TOP - 0.05, -0.012, pane); A.box('edge', -a + 0.055, -0.36, 0.80, a - 0.055, -0.352, 0.812, brass, 0)
        for z in ZS[1:]: A.box('board', -a + 0.057, -0.32, z - 0.012, a - 0.057, -0.03, z, glass, 0.001, 0); A.box('edge', -a + 0.057, -0.326, z - 0.012, a - 0.057, -0.320, z, brass, 0)
    P.own(K, 'bay_lacquer', bay, solid=[[-BW / 2, -0.43, BW / 2, 0, TOP]]); n, y0 = 6, 1.65
    for s, a, h, L, w in ((-1, (-W, y0), 270, (SCENT, SCENT, SCENT, SCENT, CARE, CARE), (1, 1, 1, 1, 3, 3)), (1, (W, y0 + n * BW), 90, (CARE, CARE, MAKE, MAKE, MAKE, MAKE), (3, 3, 2, 2, 2, 2))):
        B.run(K, 'bay_lacquer', a, h, n, BW, ZS, lambda i, j: L[i], 0.32, 0.43, 'LR'[s > 0], inner=0.075); A = At(K, a[0], a[1], (h + 180) % 360)
        for i in range(n):
            if i % 2 == 0: B.sign(A, 'word%d' % w[i], (i + 1) * BW, TOP + 0.055, 1.1, 0.10, -0.3605)
            q = A.p((i + 0.5) * BW, -0.05); K.lamp('panel', q.x, q.y, 1.52, lm=950, k=3900, w=BW - 0.2, d=1.3, aim=tuple(A.p((i + 0.5) * BW, -2, 1.45)))
        for i in range(3): c = (i * 2 + 1) * BW; A.box('frame', c - BW + 0.06, -0.03, TOP + 0.24, c + BW - 0.06, 0, H - 0.10, black, 0.002); A.pic('art%d' % ((1, 1, 3) if s < 0 else (1, 2, 3))[i], c, (TOP + H) / 2 + 0.07, 2 * BW - 0.20, H - TOP - 0.42, -0.0335)
        p, q = A.p(0, -0.26), A.p(n * BW, -0.26); B.line(K, p.x, p.y, q.x, q.y, TOP - 0.06, 2600, 3700, aim=(s * 0.2, 0, -0.7))


def islands(K, black, satin, white, led, brass, seat, **_):
    B.isle(K, 'isle_lacquer', 0.92, 3.2, 0.93, black, white, 0.10, 0.07, satin, 0.010, 0.03, n=3, glow=led, seams=0.80)
    def mirror(A):
        A.box('foot', -0.20, -0.07, 0, 0.20, 0.07, 0.014, black, 0.003); [A.box('frame', *q, black, 0.003) for q in ((-0.33, -0.024, 0.014, -0.23, 0.024, 0.78), (0.23, -0.024, 0.014, 0.33, 0.024, 0.78), (-0.23, -0.024, 0.70, 0.23, 0.024, 0.78), (-0.23, -0.024, 0.014, 0.23, 0.024, 0.09))]
        for s in (0, 180): C = A.at(0, 0, 180 - s); C.face('mirror', -0.23, 0.09, 0.23, 0.70, -0.014, K.paint('#eef0f0', 0.02, 1.0, name='mirror')); [C.turn('bulb', [[0.024, 0.024], [0.022, 0.034], [0.012, 0.044], [0.0, 0.047]], a, 0, z, K.glow('#fff2dc', 6.0), 12, axis=1) for a in (-0.28, 0.28) for z in (0.16, 0.30, 0.44, 0.58, 0.70)]
    P.own(K, 'mirror_bulbs', mirror)
    def stool(A): A.turn('foot', [[0.0, 0.0], [0.20, 0.0], [0.20, 0.010], [0.05, 0.022], [0.022, 0.05], [0.022, 0.56]], 0, 0, 0, satin, 24); A.turn('rim', [[0.135, 0.20], [0.145, 0.20], [0.145, 0.215], [0.135, 0.215], [0.135, 0.20]], 0, 0, 0, brass, 24); A.turn('seat', [[0.16, 0.56], [0.185, 0.57], [0.190, 0.60], [0.185, 0.635], [0.15, 0.655], [0.0, 0.66]], 0, 0, 0, seat, 24)
    P.own(K, 'stool_black', stool, solid=[[-0.2, -0.2, 0.2, 0.2, 0.66]])
    for n, y in enumerate((3.75, 8.05)):
        K.put('isle_lacquer', 0, y)
        for i in (-1, 1): K.put('mirror_bulbs', 0, y + i * 0.95, 0.93, h=90, solid=False)
        for s, g in ((-1, 90), (1, 270)):
            R = S.Rack(K, 'I%d%s' % (n, 'ab'[s > 0]), 'table', s * 0.52, y, g, 0.95, 2.4, (0, y))
            for i in (-1, 1): v = y + i * 0.95; K.put('stool_black', s * 0.86, v - 0.14); K.mark('seat', s * 0.86, v - 0.14, 0.66, g, sort='stool', role='client', at=[round(s * 1.36, 3), round(v - 0.14, 3)], id='M%d%s%d' % (n, 'ab'[s > 0], i > 0)); K.lamp('panel', s * 0.05, v, 1.34, lm=230, k=3700, w=0.03, d=0.6, aim=(s * 0.9, v, 1.3)); K.put('lip_tray', s * 0.31, v + 0.36, 0.93, h=(g + 180) % 360, solid=False)
            K.put('test_face' if n == (s > 0) else 'test_color', s * 0.26, y, 0.93, h=(g + 180) % 360, solid=False); [R.put(p, s * 0.32, y + d_, 0.93, (g + 180) % 360, t, pr, c) for p, d_, t, pr, c in (('flacon_a', -1.42, 'Eau de parfum, 100 ml', 172, GOLD[0]), ('jar_low', 1.42, 'Cream', 135, MILK[0]))]; R.done(); K.mark('mirror', s * 0.015, y - 0.95, 0.93 + 0.395, 270 if s < 0 else 90, w=0.46, hh=0.61)


def rear(K, T, f, black, satin, white, led, wall, brass, pane, **_):
    R = At(K, 0, DEEP); R.box('field', -2.7, -0.08, 0, 2.7, 0, H - 0.10, black, 0.004); B.sign(R, 'brand', 0, 2.58, 3.0, 0.62, -0.081, 1.6); [R.box('ray', *q, led, 0) for q in ((-2.55, -0.086, 0.98, 2.55, -0.081, 0.99), (-2.55, -0.086, 3.30, 2.55, -0.081, 3.31), (-2.55, -0.086, 0.99, -2.54, -0.081, 3.30), (2.54, -0.086, 0.99, 2.55, -0.081, 3.30))]      # a thin white line round the name
    y0 = 11.55; T.box('desk', -1.7, y0, 0.07, 1.7, y0 + 0.62, 0.92, black, 0.004); T.box('toe', -1.64, y0 + 0.05, 0, 1.64, y0 + 0.57, 0.07, satin, 0); T.box('desk_top', -1.73, y0 - 0.03, 0.92, 1.73, y0 + 0.65, 0.955, white, 0.004); T.box('edge', -1.7, y0 - 0.004, 0.90, 1.7, y0, 0.906, brass, 0); K.block(-1.73, y0 - 0.03, 1.73, y0 + 0.65, 0.96); B.till(K, -0.85, y0 + 0.36, 0.955, 0, 0.75, 0.72); B.till(K, 0.85, y0 + 0.36, 0.955, 0, 0.75, 0.72); K.put('vase_flowers', 0.0, y0 + 0.32, 0.955, solid=False)
    P.door(At(K, 3.22, DEEP), -0.38, 0.38, 2.05, wall, f['steel'], white); P.exit_sign(At(K, 3.22, DEEP), f, 0, 2.26); [K.lamp('spot', x, DEEP - 1.6, H - 0.03, lm=800, k=3700, deg=54, soft=0.7, aim=(x, DEEP, 1.7)) for x in (-1.5, 1.5)]


def overhead(K, f, black, satin, white, led, **_):      # a black field with a long panel of light in it, small lamps on both sides
    q = B.rr(2.5, 9.4, 0.02, 1, 0, 5.95); B.raft(K, 'raft', q, H - 0.14, 0.13, black, None); T = At(K); z = H - 0.1405; T.quad('panel', [(-0.36, 10.2, z), (0.36, 10.2, z), (0.36, 1.7, z), (-0.36, 1.7, z)], K.glow('#fffaf0', 2.4)); [K.lamp('panel', 0, y, z - 0.01, lm=1900, k=3900, w=0.7, d=2.0) for y in (2.8, 4.9, 7.0, 9.1)]
    B.cans(K, [(s * 0.85, y) for s in (-1, 1) for y in (2.4, 3.75, 5.1, 6.7, 8.05, 9.4)], H - 0.14, 700, 3700, 50, satin, glow=12); B.cans(K, [(s * 2.55, y) for s in (-1, 1) for y in (1.4, 3.0, 4.6, 6.2, 7.8, 9.4, 11.0)] + [(x, 12.3) for x in (-1.4, 0, 1.4)], H, 700, 3700, 66, white, glow=12); P.sprinkler(K, f, -1.8, 5.6, H); P.sprinkler(K, f, 1.8, 10.4, H); P.camera(K, f, 1.8, 1.0, H)


def ways(K):
    W_ = S.way(K); W_((0, 0.0), (0, 1.35)); L = lambda s: [(0, 1.35), (s * 1.6, 1.75), (s * 2.1, 3.7), (s * 2.1, 5.9), (s * 2.1, 8.0), (s * 1.9, 10.2), (s * 0.85, 10.7), (0, 10.7)]
    for s in (-1, 1): W_(*L(s)); W_((s * 2.1, 5.9), (0, 5.9))
    K.mark('way', 0, 0, pts=[[1.9, 10.2], [2.3, 12.5], [0.85, 12.6], [-0.85, 12.6]], staff=1)
    for x, y, h in ((-2.15, 4.8, 270), (2.15, 6.8, 90), (0.0, 1.8, 0)): K.mark('idle', x, y, 0, h, role='browse')
    for x, y, h in ((1.75, 4.6, 240), (-1.8, 9.6, 100)): K.mark('stand', x, y, 0, h, role='clerk')
    K.mark('staff', 0, 0, 0, 0, top='#111113', legs='#111113')
