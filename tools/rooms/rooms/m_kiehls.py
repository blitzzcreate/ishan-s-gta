# Kiehl's, Bellevue Square, level 1: a small corner store, only four meters deep, glass on two sides between posts of brushed steel. Reddish oak planks, white shelves between black posts up to one's reach, full of white bottles with plain labels, a brass chandelier,
# an oak table with a black top where one sits and tries things, framed photographs over the shelves, one wall in bold blocks of green, red and yellow, and an old motorcycle in the window.
import math
import parts as P, stores as S, beauty as B, dining as D
from parts import At
Q = S.store('kiehls'); PTS = Q['P']; XL, XR, DEEP, H = PTS[0][0], PTS[3][0], Q['d'], 3.45; XB = 1.62      # its left and right end; where on the front the glass ends and the brick wall begins
ROOM = dict(w=Q['w'], d=DEEP, h=H, front=dict(Q['front'], glass=[XL, XB], door=[-3.0, -0.9], filled=1), panes=[], seed=41, outline=PTS)
LOOKS = [dict(id='kiehls', seat='#1b1b1d', cap='#f4f3ef', trim='#c9a767', label='#f6f4ec', ink='#22252b', art1='photo_alley', art2='photo_market', art3='photo_wharf', word1=dict(text='SINCE\n1851', face='slab', ink='#ffffff', back='#c3202c', rows=[0.5, 1]), word2=dict(text='FACE', face='inter', ink='#1c1c1e', back='#f4f2ec', space=0.15), word3=dict(text='BODY', face='inter', ink='#1c1c1e', back='#f4f2ec', space=0.15), word4=dict(text='HAIR', face='inter', ink='#1c1c1e', back='#f4f2ec', space=0.15), word5=dict(text='MEN', face='inter', ink='#1c1c1e', back='#f4f2ec', space=0.15),
    word6=dict(text='fine skin and\nhair care', face='pacifico', ink='#ffffff', rows=[1, 1]), word7=dict(text='open late', face='pacifico', ink='#ff4a4a'))]
WHITE, TINT = ['#f6f5f0', '#ffffff', '#eef1ec', '#f3ead8'], ['#cfe0d2', '#c3d6e6', '#f0dfae', '#e6c9b8']
FACE = [('jar_low', 0.25, WHITE + TINT[:2], 'Face cream', 38), ('bt_drop', 0.25, ['#6b3416', '#24407a'], 'Night oil', 58), ('bt_slim', 0.23, WHITE + TINT[1:2], 'Toner, herbal', 32), ('tube_up', 0.26, WHITE + TINT[2:], 'Eye balm', 36), ('jar_low', 0.25, WHITE, 'Face mask, clay', 42)]
BODY = [('bt_pump', 0.25, WHITE, 'Body cream', 39), ('bt_flask', 0.29, WHITE + ['#f0c46a'], 'Bath soap, liquid', 28), ('tube_up', 0.26, WHITE + TINT, 'Hand salve', 19), ('bt_pump', 0.25, WHITE + TINT[2:], 'Body lotion', 32)]
HAIR = [('bt_flask', 0.29, WHITE + TINT[:1], 'Shampoo, amino', 24), ('bt_slim', 0.23, WHITE, 'Conditioner', 24), ('tube_up', 0.26, WHITE + ['#d97a3a'], 'Styling cream', 22)]
MEN = [('tube_up', 0.26, ['#24407a', '#1c1c1e', '#f6f5f0'], 'Shave cream', 26), ('bt_slim', 0.23, ['#24407a', '#1c1c1e'], 'Face wash', 25), ('jar_low', 0.25, ['#24407a', '#f6f5f0'], 'Face balm', 34)]


def build(K):
    m = dict(K=K, T=At(K), f=P.fixtures(K), floor=K.mat('wood_floor', tint='#a5673a', rough=0.85), wall=K.paint('#f3f0ea', 0.8), white=K.paint('#f6f5f1', 0.4), black=K.paint('#17171a', 0.4), oak=K.mat('wood_oak', tint='#b98350'), brick=K.mat('brick', tint='#c98a76'), chrome=K.paint('#d3d5d6', 0.12, 1.0), steel=K.mat('steel_brushed', tint='#d5d7d8'), led=K.glow('#fff4e4', 5.0), dark=K.paint('#2a2725', 0.7), rubber=K.paint('#1a1a1a', 0.85), maroon=K.paint('#a3264f', 0.18, coat=0.7))
    for part in (shell, shelves, table, colors, cycle, overhead): part(**m)
    ways(K); B.brighter(K, 0.58, 40, 3500); P.wear(K, 0.12); P.tidy(K)
    K.cam('a', (-2.0, 0.35, 1.6), (0.6, 3.8, 1.35), 18); K.cam('b', (3.4, 3.2, 1.6), (-2.6, 1.6, 1.25), 18); K.cam('c', (-3.3, 3.2, 1.6), (3.0, 1.5, 1.25), 18); K.cam('w', (-2.4, -3.4, 1.6), (0.2, 3.0, 1.45), 22); K.cam('m', (1.9, 2.8, 1.35), (0.35, 0.8, 0.6), 24)


def shell(K, floor, wall, white, brick, black, **_):
    S.shell(K, PTS, floor, wall, K.paint('#f7f5f0', 0.9), Q['closed'], H, white, 0.12); K.add('front_r', [(PTS[1][0], 0, 0), (XB, 0, 0), (XB, 0, H), (PTS[1][0], 0, H)], [(0, 1, 2, 3)], brick); K.wall([(XB, 0), (PTS[1][0], 0)]); B.lintel(K, [(XL, 0), (XB, 0), (XB, DEEP), (XL, DEEP)], [0, 3], H, wall)
    B.sign(At(K, PTS[1][0] - 0.02, 0.0, 0), 'word7', 1.1, 2.25, 1.5, 0.42, -0.06, 4.0)      # (a red neon line on the inner side of the brick wall)


ZS = (0.44, 0.78, 1.10, 1.41, 1.71, 2.00); BW, TOP = 1.16, 2.30


def shelves(K, T, white, black, led, dark, oak, **_):      # black posts, white boards, a drawer of oak at the foot; what it is stands over each bay
    def bay(A):
        a = BW / 2; [A.box('post', s * a - 0.018, -0.34, 0, s * a + 0.018, -0.29, TOP, black, 0.002, 2) for s in (-1, 1)]; [A.box('side', s * (a - 0.009) - 0.009, -0.29, 0.10, s * (a - 0.009) + 0.009, 0, TOP - 0.02, white, 0, 2, caps=(0, 1)) for s in (-1, 1)]; A.face('back', -a + 0.018, 0.4, a - 0.018, TOP, -0.004, white); A.box('drawer', -a + 0.02, -0.335, 0.07, a - 0.02, 0, 0.42, oak, 0.003, 0); A.box('toe', -a, -0.28, 0, a, 0, 0.07, dark, 0, caps=(0, 0)); A.box('pull', -0.10, -0.345, 0.30, 0.10, -0.335, 0.315, black, 0)
        for z in ZS: A.box('board', -a + 0.018, -0.32, z - 0.020, a - 0.018, -0.004, z, white, 0.0015, 0); z > 0.5 and A.box('led', -a + 0.03, -0.30, z - 0.026, a - 0.03, -0.285, z - 0.020, led, 0)
        A.box('head', -a + 0.018, -0.335, TOP - 0.02, a - 0.018, 0, TOP + 0.14, black, 0.002, 0); A.box('led', -a + 0.03, -0.30, TOP - 0.026, a - 0.03, -0.285, TOP - 0.02, led, 0)
    P.own(K, 'bay_black', bay, solid=[[-BW / 2, -0.34, BW / 2, 0, TOP]]); n = 6; x0 = -3.35; B.run(K, 'bay_black', (x0, DEEP), 0, n, BW, ZS, lambda i, j: (FACE, FACE, BODY, BODY, HAIR, MEN)[i], 0.32, 0.34, 'A', inner=0.03); R = At(K, 0, DEEP)
    for i in range(n): B.sign(R, 'word%d' % (2, 2, 3, 3, 4, 5)[i], x0 + (i + 0.5) * BW, TOP + 0.06, 0.62, 0.11, -0.3355)
    for z, lm in ((TOP - 0.03, 2000), (1.68, 700), (1.38, 600), (1.07, 500), (0.75, 400)): B.line(K, x0, DEEP - 0.26, x0 + n * BW, DEEP - 0.26, z, lm, 3600, aim=(0, 0.22, -0.7))
    for x, w, h, k in ((-2.3, 1.15, 0.74, 1), (-0.75, 0.80, 0.74, 2), (0.65, 1.15, 0.74, 3)): P.board(R, 'art%d' % k, x, 2.90, w, h, black, 0.0, 0.035, 0.03, passe=0.05)      # photographs in black frames over them
    A = At(K, 2.05, DEEP - 0.06); A.turn('disc', [[0.33, 0.0], [0.34, 0.015], [0.34, 0.05]], 0, 0, 2.88, black, 32, axis=1); B.sign(A, 'word1', 0, 2.88, 0.62, 0.62, -0.052, 1.6, form=[(0.31 * math.cos(math.tau * i / 32), 0.31 * math.sin(math.tau * i / 32)) for i in range(32)]); [K.lamp('spot', x, DEEP - 1.5, H - 0.03, lm=900, k=3500, deg=58, soft=0.7, aim=(x, DEEP, 2.7)) for x in (-2.3, -0.4, 1.6)]


def table(K, oak, black, white, chrome, **_):      # the table where one tries things, a small round one by the way in
    x, y, w, d, h = -1.35, 1.72, 1.75, 0.80, 0.93
    def f(A): [A.box('leg', a, b, 0, a + 0.11, b + 0.11, h - 0.05, oak, 0.004, 2) for a in (-w / 2, w / 2 - 0.11) for b in (-d / 2, d / 2 - 0.11)]; [A.box('apron', -w / 2 + 0.11, b, h - 0.17, w / 2 - 0.11, b + 0.03, h - 0.05, oak, 0.002, 0) for b in (-d / 2 + 0.02, d / 2 - 0.05)]; [A.box('apron', a, -d / 2 + 0.11, h - 0.17, a + 0.03, d / 2 - 0.11, h - 0.05, oak, 0.002, 1) for a in (-w / 2 + 0.02, w / 2 - 0.05)]; A.box('top', -w / 2 - 0.01, -d / 2 - 0.01, h - 0.05, w / 2 + 0.01, d / 2 + 0.01, h, black, 0.004)
    P.own(K, 'table_try', f, solid=[[-w / 2, -d / 2, w / 2, d / 2, h]]); K.put('table_try', x, y); R = S.Rack(K, 'T0', 'table', x + 0.35, y - d / 2 - 0.05, 0, h, 1.4, (x, y))
    for a, b, n, c, t, p, g in ((-0.62, 0.05, 'mirror_table', None, None, 0, 180), (0.62, 0.05, 'mirror_table', None, None, 0, 180), (-0.20, -0.20, 'jar_low', WHITE[0], 'Face cream', 38, 180), (0.15, -0.20, 'bt_slim', TINT[1], 'Toner, herbal', 32, 180), (-0.02, 0.16, 'bt_flask', WHITE[1], 'Bath soap, liquid', 28, 0), (0.30, 0.14, 'tube_up', TINT[2], 'Hand salve', 19, 0)): R.put(n, x + a, y + b, h, g, t, p, c) if t else K.put(n, x + a, y + b, h, h=g, solid=False)
    R.done(); K.put('napkin_holder', x - 0.32, y + 0.18, h, h=180, solid=False)
    for a, s, g in ((-0.42, 1, 180), (0.42, 1, 180)): p = (x + a, y + s * 0.72); K.put('stool_counter', *p, h=g + 7 * s); K.mark('seat', *p, 0.66, g, sort='stool', role='client', at=[round(p[0], 3), round(p[1] + s * 0.42, 3)], id='S%d%d' % (a > 0, s > 0))
    K.mark('mirror', x - 0.62, y + 0.036, h + 0.30, 180, w=0.22, hh=0.22, round=1); K.mark('mirror', x + 0.62, y + 0.036, h + 0.30, 180, w=0.22, hh=0.22, round=1); K.put('chandelier_crystal', x, y, H, s=1.45, solid=False); K.lamp('bulb', x, y, 2.55, lm=1900, k=2700, r=0.35)
    A = At(K, -3.35, 0.62); [A.pipe('leg', [(0.20 * math.cos(t), 0.20 * math.sin(t), 0.70), (0.25 * math.cos(t), 0.25 * math.sin(t), 0.35), (0.22 * math.cos(t), 0.22 * math.sin(t), 0.0)], [0.022, 0.018, 0.010], black, 8, 4) for t in (0.5, 2.1, 3.7, 5.3)]; A.turn('disc', [[0.30, 0.68], [0.31, 0.69], [0.31, 0.72], [0.30, 0.73]], 0, 0, 0, white, 28); K.block(-3.65, 0.32, -3.05, 0.92, 0.73); K.put('bt_pump', -3.38, 0.57, 0.73, h=200, solid=False, tint=WHITE[0]); K.put('plant_small_a', -3.26, 0.75, 0.73, solid=False)


def colors(K, T, f, white, black, oak, wall, **_):      # the end wall in blocks of color with a line of script, the desk before it
    A = At(K, XR, 0, 270); C = {k: K.paint(c, 0.5) for k, c in dict(g='#2f9a4a', r='#c8202f', y='#f0c52e', w='#f4f2ec', b='#2a56a8', l='#b9cf3a').items()}; Y = [-3.97, -2.9, -1.75, -0.55, 0.98]; Z = [0, 1.0, 1.85, 2.6, H]; M = ['gylw', 'lgry', 'rwbg', 'ybgl']
    for i in range(4):
        for j in range(4): A.face('block', Y[i], Z[j], Y[i + 1], Z[j + 1], -0.003, C[M[j][i]])
    B.sign(A, 'word6', -1.75, 2.25, 2.7, 0.95, -0.02, 1.2); x0, x1, y0, y1, h = 2.72, 3.32, 0.95, 2.75, 0.95; T.box('desk', x0, y0, 0.08, x1, y1, h - 0.04, white, 0.004); T.box('toe', x0 + 0.05, y0 + 0.05, 0, x1 - 0.05, y1 - 0.05, 0.08, black, 0); T.box('desk_top', x0 - 0.02, y0 - 0.02, h - 0.04, x1 + 0.02, y1 + 0.02, h, black, 0.004); K.block(x0 - 0.02, y0 - 0.02, x1 + 0.02, y1 + 0.02, h); B.till(K, 3.0, 1.95, h, 90, 0.72, 0.72); K.put('bag_paper', 3.0, 1.25, h, h=265, solid=False); K.put('lip_tray', 2.86, 2.45, h, h=270, solid=False)
    K.lamp('spot', 3.2, 1.6, H - 0.03, lm=1300, k=3500, deg=74, soft=0.8, aim=(XR, 1.6, 1.9)); K.lamp('spot', 3.0, 1.9, H - 0.03, lm=900, k=3500, deg=50, soft=0.8, aim=(3.0, 1.9, 0.9)); P.door(At(K, 4.12, DEEP), -0.40, 0.40, 2.05, wall, f['steel'], white); P.exit_sign(At(K, 4.12, DEEP), f, 0, 2.28)


def cycle(K, chrome, rubber, maroon, black, dark, steel, **_):      # an old motorcycle on its stand; it looks to the left
    A = At(K, 0.42, 0.72, 180); R0 = 0.32; W1, W2 = -0.72, 0.68; tau = math.tau
    def wheel(x):
        n, m = 26, 7; V = [(x + (R0 - 0.055 + 0.055 * math.cos(tau * j / m)) * math.cos(tau * i / n), 0.055 * math.sin(tau * j / m), R0 + (R0 - 0.055 + 0.055 * math.cos(tau * j / m)) * math.sin(tau * i / n)) for i in range(n) for j in range(m)]; A.mesh('tire', V, [(i * m + j, i * m + (j + 1) % m, (i + 1) % n * m + (j + 1) % m, (i + 1) % n * m + j)[::-1] for i in range(n) for j in range(m)], rubber, smooth=True, sharp=180)
        A.pipe('rim', [(x + 0.215 * math.cos(tau * i / 24), 0, R0 + 0.215 * math.sin(tau * i / 24)) for i in range(24)], 0.018, chrome, 6, 1, cyclic=True); A.turn('hub', [[0.0, -0.05], [0.045, -0.05], [0.045, 0.05], [0.0, 0.05]], x, 0, R0, chrome, 12, axis=1); [A.pipe('spoke', [(x + 0.04 * math.cos(t), s * 0.035, R0 + 0.04 * math.sin(t)), (x + 0.21 * math.cos(t + 0.25), 0, R0 + 0.21 * math.sin(t + 0.25))], 0.0028, chrome, 3, 1, caps=False) for k in range(12) for t in (tau * k / 12,) for s in (-1, 1)]
    wheel(W1); wheel(W2)
    def fender(x, a0, a1, r=0.355, w=0.075): n = 12; V = [(x + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)), b, R0 + (r - 0.018 * abs(b) / w) * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1) for b in (-w, -w * 0.5, 0, w * 0.5, w)]; F = [(i * 5 + j, i * 5 + j + 1, (i + 1) * 5 + j + 1, (i + 1) * 5 + j) for i in range(n) for j in range(4)]; A.mesh('fender', V, F + [f[::-1] for f in F], maroon, smooth=True, sharp=180)
    fender(W1, 40, 165); fender(W2, 0, 150); pipe = lambda P_, r, m, n=7, res=4: A.pipe('tube', P_, r, m, n, res)
    for s in (-1, 1):
        pipe([(W1, s * 0.085, R0), (W1 + 0.16, s * 0.085, 0.72), (W1 + 0.24, s * 0.085, 0.96)], 0.020, chrome, 8, 1); pipe([(W1 + 0.25, 0, 0.93), (W1 + 0.27, s * 0.18, 1.02), (W1 + 0.33, s * 0.32, 1.06), (W1 + 0.45, s * 0.38, 1.03)], 0.011, chrome); pipe([(W1 + 0.42, s * 0.37, 1.035), (W1 + 0.54, s * 0.40, 1.015)], 0.017, rubber, 7, 1); pipe([(W1 + 0.28, s * 0.03, 0.88), (-0.25, s * 0.11, 0.36), (0.20, s * 0.12, 0.26), (0.45, s * 0.10, 0.36), (W2, s * 0.09, R0)], 0.016, black); pipe([(0.10, s * 0.10, 0.68), (0.38, s * 0.11, 0.60), (W2, s * 0.10, 0.36)], 0.015, black); pipe([(0.42, s * 0.115, 0.62), (0.60, s * 0.12, 0.36)], 0.028, chrome, 8, 1)
    V = []; n, m = 12, 9      # the tank, a drop that lies over the frame
    for i in range(m): t = i / (m - 1); r = math.sin(math.pi * min(1, 0.06 + 0.92 * t) ** 0.72) ** 0.62; V += [(-0.40 + 0.52 * t, 0.155 * r * math.cos(tau * k / n), 0.80 - 0.06 * t + (0.105 if math.sin(tau * k / n) > 0 else 0.075) * r * math.sin(tau * k / n)) for k in range(n)]
    A.mesh('tank', V, [(i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k)[::-1] for i in range(m - 1) for k in range(n)] + [tuple(range(n)), tuple(reversed(range((m - 1) * n, m * n)))], maroon, smooth=True, sharp=60); A.turn('cap', [[0.03, 0.0], [0.03, 0.02], [0.0, 0.024]], -0.20, 0, 0.895, chrome, 12)
    P.pillow(A, 'saddle', 0.10, -0.15, 0.665, 0.48, 0.15, 0.755, black, 0.05, (0.01, 0.01, 0.02), (6, 5, 2)); P.pillow(A, 'saddle', 0.47, -0.12, 0.70, 0.76, 0.12, 0.775, black, 0.05, (0.01, 0.01, 0.015), (5, 4, 2))
    A.box('motor', -0.14, -0.10, 0.26, 0.20, 0.10, 0.46, steel, 0.012); A.turn('case', [[0.0, -0.13], [0.085, -0.13], [0.095, -0.115], [0.095, 0.115], [0.085, 0.13], [0.0, 0.13]], 0.02, 0, 0.36, chrome, 18, axis=1)
    for x, t in ((-0.10, -0.30), (0.10, 0.30)):      # two cylinders in a V, with fins
        for k in range(7): c = (x + math.sin(t) * (0.05 + k * 0.032), 0.45 + math.cos(t) * (0.03 + k * 0.032)); a, b = 0.062 if k < 6 else 0.05, 0.007 if k < 6 else 0.02; q = [(-a, -b), (a, -b), (a, b), (-a, b)]; A.prism('fin', 1, [(c[0] + u * math.cos(t) + v * math.sin(t), c[1] - u * math.sin(t) + v * math.cos(t)) for u, v in q], -0.068, 0.068, chrome if k % 2 else steel, 0.001)
    for d, s in ((0.0, 1), (0.07, 1)): pipe([(-0.17 + d * 3.2, 0.07, 0.60), (-0.22 + d * 3.2, 0.17, 0.48), (-0.06 + d * 2, 0.19, 0.28 + d), (0.30, 0.19, 0.24 + d), (0.98, 0.18, 0.27 + d)], [0.018, 0.018, 0.020, 0.030, 0.030], chrome, 8, 4)
    A.turn('lamp', [[0.0, -0.10], [0.070, -0.10], [0.088, -0.085], [0.080, -0.02], [0.03, 0.05], [0.0, 0.055]], W1 + 0.13, 0, 0.90, chrome, 18, axis=0); K.block(-0.75, 0.40, 1.60, 1.04, 1.05); pipe([(0.02, -0.10, 0.28), (-0.02, -0.26, 0.01)], 0.012, black, 6, 1); A.box('plate', W2 + 0.30, -0.09, 0.62, W2 + 0.312, 0.09, 0.74, K.paint('#e9e6da', 0.5), 0.001)


def overhead(K, f, white, black, **_): B.cans(K, B.grid(-3.0, 0.75, 4.2, 3.0, 6, 3), H, 700, 3500, 72, white, glow=12); K.lamp('panel', 0.4, 1.9, H - 0.05, lm=1300, k=3500, w=7.5, d=2.6); P.sprinkler(K, f, 0.4, 2.0, H); P.smoke(K, f, 2.4, 2.2, H)


def ways(K):
    W_ = S.way(K); W_((-1.95, 0.0), (-1.95, 0.72), (-2.70, 0.85), (-2.72, 1.75), (-2.42, 2.80), (-1.9, 3.20), (-0.75, 3.20), (0.0, 2.9), (0.9, 2.4), (1.6, 1.9), (2.28, 1.95)); W_((0.0, 2.9), (0.05, 1.75), (0.9, 2.4)); K.mark('way', 0, 0, pts=[[0.9, 2.4], [2.2, 3.05], [3.75, 3.05], [3.75, 1.95]], staff=1); K.mark('way', 0, 0, pts=[[3.75, 3.05], [4.12, 3.5]], staff=1)
    for x, y, h in ((0.4, 2.75, 0), (-2.8, 1.6, 90)): K.mark('idle', x, y, 0, h, role='browse')
    K.mark('stand', 1.9, 2.9, 0, 230, role='clerk'); K.mark('staff', 0, 0, 0, 0, top='#f4f4f1', legs='#22252b')      # (they wear white coats like druggists)
