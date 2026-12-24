# SUKOSHI, Bellevue Square, level 1, next to Macy's: a long store of Asian beauty in pastels. White terrazzo; everything overhead, trusses and ducts too, painted cream, with round pink discs and lamps like flowers hanging in it;
# on the right a wall of green ribs with white shelves, lit oval signs and tall round-headed mirrors, on the left green arches and a pink wall full of sheet masks; pink islands with round ends, drums of oak ribs with white shelves on green tubes;
# at the back the desk, a stack of pink rolls under a white slab, before green ribs with lines of light between them.
import math
import parts as P, stores as S, beauty as B, dining as D
from parts import At
Q = S.store('sukoshi', 20.4); W, DEEP, H = Q['w'] / 2, 20.4, 4.7
ROOM = dict(w=Q['w'], d=DEEP, h=H, front=dict(Q['front'], door=[0.35, 3.55], filled=1), panes=[], seed=5)
OVAL = dict(face='mont', ink='#2b2c2a', back='#fffdf4', space=0.06)
LOOKS = [dict(id='sukoshi', cap='#f7f5f0', trim='#e9e6de', perf1=dict(art='perf', back='#eebfc6', ink='#d89ba6'), perf2=dict(art='perf', back='#eadfb2', ink='#c9bb84'), glow1=dict(art='haze', back='#6a63d8', ink='#e58ad0'), neon1=dict(text='a little beauty, every day', face='josefin', ink='#fffdf2', space=0.08),
    **{'ov%d' % (i + 1): dict(OVAL, text=t) for i, t in enumerate(('TONERS', 'SERUMS', 'SUN CARE', 'CREAMS', 'CLEANSERS', 'LIPS', 'TRAVEL', 'GIFTS', 'CUSHIONS'))})]
MINT, PINK, CREAM, BLUE, WARM, INK = ['#cfe6cf', '#b7dcc6', '#e8f1df', '#9fcbb4'], ['#f6cdd3', '#efb0bd', '#fae4e4', '#e58fa6'], ['#fbf8f0', '#f5ecd6', '#ffffff', '#efe7dc'], ['#bcd6ea', '#8fb4d8', '#dcebf4', '#5f86c4'], ['#e8894f', '#d9653f', '#f2b665', '#b5482f'], ['#20222a', '#3b2a4a', '#1d2b3d', '#4a2430']
CARE = [('bt_slim', 0.23, MINT + CREAM + BLUE, 'Rice toner', 22), ('bt_drop', 0.25, CREAM + PINK + WARM[2:3], 'Vitamin serum', 26), ('jar_low', 0.25, MINT + PINK + CREAM, 'Water cream', 28), ('box_up', 0.26, CREAM + MINT + PINK + BLUE, 'Snail essence', 25), ('tube_up', 0.26, CREAM + BLUE + PINK, 'Sun gel, SPF 50', 18), ('bt_pump', 0.25, MINT + CREAM, 'Cleansing oil', 24)]
MAKE = [('jar_low', 0.25, PINK + CREAM + INK, 'Cushion foundation', 32), ('box_low', 0.27, PINK + CREAM + BLUE, 'Eye palette, ten shades', 29), ('flacon_c', 0.25, PINK + WARM, 'Lip tint', 14), ('lip_tray', 0.27, None, 'Lipstick, velvet', 17), ('bt_mist', 0.23, PINK + BLUE, 'Setting mist', 16)]
BODY = [('bt_pump', 0.25, INK, 'Black sesame shampoo', 21), ('bt_pump', 0.25, WARM, 'Body wash, yuzu', 18), ('bt_flask', 0.29, WARM + CREAM, 'Bath milk', 23), ('tube_up', 0.26, PINK + WARM, 'Hand cream, peach', 9), ('bt_mist', 0.23, BLUE + INK, 'Hair mist', 15)]


def build(K):
    cream = K.paint('#efc863', 0.85); m = dict(K=K, T=At(K), f=P.fixtures(K), cream=cream, floor=K.mat('terrazzo', tint='#fffdf9', rough=0.8, size=0.5), green=K.paint('#a3bf5f', 0.6), leaf=K.paint('#b3cd78', 0.5), tube=K.paint('#b2d27f', 0.35), pink=K.paint('#eeb4bd', 0.42), rose=K.paint('#f3c9cc', 0.6), white=K.paint('#f6f4ee', 0.4), oak=K.mat('wood_oak', tint='#d8b98f', rough=0.95), led=K.glow('#fff2b8', 4.0), line=K.glow('#fffbe6', 6.0), dark=K.paint('#5b5148', 0.8))
    for part in (shell, overhead, right, left, islands, drum, bins, desk): part(**m)
    ways(K); B.brighter(K, 0.95, 50, 4200); P.wear(K, 0.07); P.tidy(K)
    K.cam('a', (1.9, 0.5, 1.62), (-0.4, 9.0, 1.5), 19); K.cam('b', (3.1, 11.9, 1.62), (-1.6, 20.0, 1.5), 19); K.cam('c', (-2.7, 15.2, 1.62), (1.4, 6.5, 1.5), 19); K.cam('d', (-0.2, 6.9, 1.6), (4.3, 4.0, 1.45), 22); K.cam('e', (2.7, 9.6, 1.6), (-4.3, 7.0, 1.4), 20); K.cam('w', (-0.8, -4.2, 1.62), (0.4, 6.0, 1.7), 24); K.cam('f', (0.6, 15.9, 1.6), (-0.1, 20.4, 1.5), 22)


def shell(K, T, floor, cream, **_): B.hall(K, Q['P'], floor, cream, cream, closed=Q['closed'], H=H)


def wave(a0, a1, z, up, n=26, k=1.6, ph=0.4): return [(a0 + (a1 - a0) * i / n, z + up * math.sin(k * math.tau * i / n + ph)) for i in range(n + 1)]      # an upper edge that goes up and down


def overhead(K, T, f, cream, pink, rose, white, led, **_):      # joists and ducts in the color of the walls, tracks with white lamps, pink discs and flowers of light
    def joist(A):
        for z0, z1 in ((0.0, 0.05), (0.42, 0.47)): A.box('chord', -W, -0.03, z0, W, 0.03, z1, cream, 0, caps=(1, 1))
        n = 18; [A.pipe('web', [(-W + 2 * W * i / n, 0, 0.45 if i % 2 else 0.03), (-W + 2 * W * (i + 1) / n, 0, 0.03 if i % 2 else 0.45)], 0.012, cream, 4, 1, caps=False) for i in range(n)]
    P.own(K, 'joist', joist); [K.put('joist', 0, y, H - 0.47, solid=False) for y in (2.0, 4.6, 7.2, 9.8, 12.4, 15.0)]; [T.box('purlin', x - 0.02, 0, H - 0.04, x + 0.02, DEEP, H, cream, 0) for x in (-3.3, -2.0, -0.7, 0.7, 2.0, 3.3)]
    P.duct(T, [(-2.55, 0.0, 3.78), (-2.55, 16.6, 3.78)], 0.21, cream, cream, H, ((3.0, 'r'), (7.5, 'r'), (12.0, 'r'))); P.duct(T, [(2.95, 6.4, 3.86), (2.95, 16.8, 3.86)], 0.15, cream, cream, H); [T.pipe('pipe', [(x, 0.3, z), (x, 17.0, z)], 0.025, cream, 6, 1) for x, z in ((1.15, 4.12), (-0.95, 4.18))]
    def disc(A):
        A.turn('disc', [[0.0, 0.0], [0.97, 0.0], [1.0, 0.012], [1.0, 0.05], [0.97, 0.06], [0.0, 0.06]], 0, 0, 0, pink, 44); A.mesh('ring', [(r * math.cos(-math.tau * i / 40), r * math.sin(-math.tau * i / 40), -0.002) for r in (0.60, 0.63) for i in range(40)], [(i, (i + 1) % 40, 40 + (i + 1) % 40, 40 + i) for i in range(40)], led); [A.pipe('rod', [(0.6 * math.cos(t), 0.6 * math.sin(t), 0.05), (0.6 * math.cos(t), 0.6 * math.sin(t), 1.25)], 0.006, cream, 5, 1) for t in (0.5, 2.6, 4.7)]
    P.own(K, 'disc_pink', disc)
    for x, y, s in ((1.55, 4.9, 1.0), (0.2, 10.3, 1.15)): K.put('disc_pink', x, y, 3.38, h=30, s=s, solid=False); [K.lamp('spot', x + 0.4 * s * math.cos(t), y + 0.4 * s * math.sin(t), 3.36, lm=1500, k=3500, deg=58, soft=0.8, aim=(x + 0.8 * math.cos(t), y + 0.8 * math.sin(t), 0.9)) for t in (0.6, 2.7, 4.8)]
    def flower(c0, c1):
        def f(A):
            n = 48; o = lambda k, z: [(k * (0.30 + 0.17 * abs(math.cos(2.5 * t)) ** 0.8) * math.cos(t), k * (0.30 + 0.17 * abs(math.cos(2.5 * t)) ** 0.8) * math.sin(t), z) for t in (math.tau * i / n for i in range(n))]; V = o(0.90, 0.0) + o(1.0, 0.035) + o(0.93, 0.08); A.mesh('flower', V, [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(2) for i in range(n)] + [tuple(reversed(range(n))), tuple(range(2 * n, 3 * n))], K.glow(c0, 1.25), smooth=True, sharp=60); A.quad('heart', [(0.15 * math.cos(-math.tau * i / 20), 0.15 * math.sin(-math.tau * i / 20), -0.003) for i in range(20)], K.glow(c1, 2.0)); [A.pipe('wire', [(x, 0, 0.08), (x, 0, 1.2)], 0.003, cream, 4, 1) for x in (-0.2, 0.2)]
        return f
    P.own(K, 'flower_a', flower('#a99bf0', '#d9ecff')); P.own(K, 'flower_b', flower('#74c7ea', '#e6fbff'))
    for n, x, y, z, s, h in (('a', -1.2, 3.1, 3.44, 0.72, 10), ('b', -2.0, 6.6, 3.36, 0.56, 40), ('a', -0.4, 7.4, 3.50, 0.62, 70), ('b', 2.2, 8.0, 3.42, 0.56, 20), ('a', 1.0, 14.5, 3.12, 1.36, 50), ('b', -1.7, 12.6, 3.46, 0.60, 0), ('b', 2.6, 11.9, 3.52, 0.50, 30)): K.put('flower_' + n, x, y, z, h=h, s=s, solid=False); K.lamp('panel', x, y, z - 0.03, lm=260, k=7500 if n == 'a' else 8500, w=0.7 * s, d=0.7 * s)
    lens = K.glow('#fff1de', 10.0); u = lambda y, y0, y1: (y - y0) / (y1 - y0)
    P.track(K, (1.95, 1.2), (1.95, 12.8), 3.66, [(u(y, 1.2, 12.8), (4.1, y + 0.1, 1.45), 1.0, 46) for y in (1.9, 3.3, 4.7, 6.1, 7.5, 8.9, 10.3, 11.7)] + [(u(y, 1.2, 12.8), (0.9, y, 0.9), 0.8, 40) for y in (3.0, 5.6, 8.2)], white, lens, 1500, 3500, top=H)
    P.track(K, (-1.55, 1.2), (-1.55, 15.6), 3.66, [(u(y, 1.2, 15.6), (-4.2, y + 0.1, 1.45), 1.0, 46) for y in (2.4, 4.0, 5.5, 7.0, 8.5, 10.0, 11.5, 13.0, 14.5)] + [(u(y, 1.2, 15.6), (-1.3, y, 0.9), 0.8, 40) for y in (4.6, 9.2)], white, lens, 1500, 3500, top=H)
    P.track(K, (2.2, 13.2), (2.2, 17.2), 3.66, [(q, (4.2, 13.2 + q * 4, 1.5), 1.0, 50) for q in (0.15, 0.5, 0.85)] + [(q, (1.2, 13.2 + q * 4 + 0.2, 0.9), 0.9, 44) for q in (0.3, 0.7)], white, lens, 1400, 3500, top=H); [P.sprinkler(K, f, x, y, H - 0.05) for x, y in ((-1.0, 5.8), (1.2, 11.0), (-1.0, 16.2))]; P.camera(K, f, 0.1, 1.9, H - 0.04)


def arch(w, h, n=14): r = w / 2; return [(-r, 0), (r, 0)] + [(r * math.cos(math.pi * i / n), h - r + r * math.sin(math.pi * i / n)) for i in range(n + 1)]


def right(K, T, green, leaf, white, line, led, tube, dark, **_):      # green ribs up to a line of light, a white cabinet, shelves between round-headed mirrors, an oval sign over each piece
    A = At(K, W, 0, 270); y0, y1, z1 = 1.30, 12.80, 3.02; A.face('ground', -y1, 0.7, -y0, z1, -0.004, leaf); P.tambour(A, -y1, -y0, 0.70, z1, green, 0.055, 0.0, 3); A.box('cove', -y1, -0.10, z1, -y0, 0, z1 + 0.03, green, 0.002); A.box('line', -y1 + 0.02, -0.085, z1 + 0.03, -y0 - 0.02, -0.06, z1 + 0.042, led, 0); B.line(K, W - 0.07, y0, W - 0.07, y1, z1 + 0.06, 5200, 2900, aim=(-0.10, 0, 0.5))
    q = B.rr(0.46, y1 - y0, (0.18, 0.0, 0.0, 0.18), 5, W - 0.23, (y0 + y1) / 2); B.skin(T, 'toe', B.grow(q, -0.04), 0, 0.09, dark); B.skin(T, 'cabinet', q, 0.09, 0.70, white); B.plate(T, 'top', B.grow(q, 0.012), 0.70, 0.725, white); K.block(W - 0.47, y0, W, y1, 1.0); n = 8; bw = (y1 - y0) / n
    for i in range(1, 16): y = y0 + i * (y1 - y0) / 16; T.box('seam', W - 0.4612, y - 0.001, 0.10, W - 0.46, y + 0.001, 0.695, dark, 0)
    for i in range(n):
        ya, yb = y0 + i * bw, y0 + (i + 1) * bw; m = (ya + yb) / 2; glass = i % 3 == 1; b0, b1 = -yb + 0.02, -ya - 0.02
        if glass: B.looking(A, -yb + 0.27, 0.745 + 0.85, 0.42, 1.70, -0.03, white, 0.03, form=[(x, z - 0.85) for x, z in arch(0.42, 1.70)]); b0 = -yb + 0.54
        for z in (1.09, 1.45, 1.81): A.box('shelf', b0, -0.27, z - 0.035, b1, 0, z, white, 0.004, 0); A.box('led', b0 + 0.02, -0.05, z - 0.041, b1 - 0.02, -0.03, z - 0.035, line, 0)
        [A.pipe('post', [(x, -0.275, 0.72), (x, -0.275, 2.25), (x, -0.10, 2.42), (x, -0.02, 2.42)], 0.011, tube, 6, 3) for x in ((b1 + 0.02,) if i else (b1 + 0.01,))]; c = (b0 + b1) / 2; B.sign(A, 'ov%d' % (i % 6 + 1), c, 2.52, 0.62, 0.185, -0.03, 1.5, white, 0.05, B.pill(0.62, 0.185)); A.pipe('hanger', [(c, -0.055, 2.61), (c, -0.055, 2.80), (c, -0.02, 2.80)], 0.005, white, 5, 1)
        R = S.Rack(K, 'A%d' % i, 'shelf', W - 0.50, (ya + yb) / 2, 90, 1.25, 1.3); M = CARE if i % 6 < 5 else MAKE
        for z in (1.45, 1.09, 1.81, 0.725): B.stock(K, (W - (0.265 if z > 1 else 0.40), -b0), 90, z, b1 - b0, M, R, 0.05, (2, 4))
        R.done()
    for y in (4.05, 8.4): K.put('plant_trail', W - 0.13, y, 2.02, h=270, s=0.8, solid=False); T.box('ledge', W - 0.24, y - 0.13, 1.99, W, y + 0.13, 2.02, white, 0.003)
    for z, lm in ((2.28, 2600), (1.40, 1100), (1.04, 900)): B.line(K, W - 0.20, y0, W - 0.20, y1, z, lm, 3700, aim=(0.12, 0, -0.7))
    a0, a1, z2 = -17.7, -13.05, 2.95; O = [(a1, 0.62), *reversed(wave(a0, a1, z2, 0.22, 26, 1.1, 0.9)), (a0, 0.62)]; panel(A, 'perf2', O, -0.05, a0, a1, 0.62, 3.2, white); K.block(W - 0.10, 13.05, W, 17.7, 3.0); shine(K, A, O, led, 1, W)      # a cream board with a wavy top, hair ties and clips on it
    for r in range(4):
        for i in range(13): K.put('tie_hook', W - 0.052, 13.35 + i * 0.335, 1.92 - r * 0.24, h=270, solid=False, tint=[INK[0], CREAM[1], PINK[1], '#8a6a4f', MINT[0], CREAM[2], '#5b3f33', BLUE[0]][(i // 2 + r * 3) % 8])


def panel(A, key, O, b, a0, a1, z0, z1, edge):      # a board on a wall, its outline O (a, z), a picture of the game's on it
    n = len(O); w, h = a1 - a0, z1 - z0; A.mesh('slot_' + key, [(x, b, z) for x, z in O], [tuple(range(n))], A.K.slot(key, w, h, 0.7), uv=[((x - a0) / w, (z - z0) / h) for x, z in O]); A.mesh('edge', [(x, y, z) for y in (b, 0) for x, z in O], [(i, n + i, n + (i + 1) % n, (i + 1) % n) for i in range(n)], edge, smooth=True, sharp=50)
def shine(K, A, O, led, s, x):      # the line of light behind its wavy top
    T_ = [p for p in O if p[1] > 1.5]; T_.sort(); A.mesh('line', [(a, y, z + 0.004) for y in (-0.035, -0.012) for a, z in T_], [(i, i + 1, len(T_) + i + 1, len(T_) + i) for i in range(len(T_) - 1)], led); n = 5
    for i in range(n): a, z = T_[round((i + 0.5) * (len(T_) - 1) / n)]; p = A.p(a, -0.05, z + 0.04); K.lamp('panel', p.x, p.y, p.z, lm=700, k=2900, w=0.05, d=abs(T_[-1][0] - T_[0][0]) / n, aim=(p.x - s * 0.12, p.y, p.z + 0.5))


def left(K, T, green, leaf, pink, rose, white, line, led, tube, dark, **_):
    A = At(K, -W, 0, 90); A.box('screen', 1.35, -0.09, 0.0, 4.25, 0, 3.0, white, 0.004); B.sign(A, 'glow1', 2.8, 1.62, 2.5, 2.4, -0.091, 1.6); K.block(-W, 1.35, -W + 0.12, 4.25, 3.0)      # a wall that glows, with a pink stand before it
    [K.lamp('panel', -W + 0.14, y, 1.7, lm=700, k=9000, w=0.05, d=1.0, aim=(-W + 1.5, y, 1.4)) for y in (2.2, 3.4)]
    def stand(A):      # a leaning stand of boards between two round-topped sides
        for x in (-0.55, 0.55): O = [(-0.40, 0), (0.0, 0), (0.0, 1.62)] + [(-0.17 + 0.17 * math.cos(math.pi * i / 8), 1.62 + 0.17 * math.sin(math.pi * i / 8)) for i in range(1, 9)]; A.prism('side', 0, O, x - 0.018, x + 0.018, pink, 0.004)
        for i, z in enumerate((0.30, 0.66, 1.00, 1.32)): A.box('board', -0.535, -0.37 + i * 0.045, z - 0.022, 0.535, -0.01, z, pink, 0.003); A.box('lip', -0.535, -0.375 + i * 0.045, z - 0.022, 0.535, -0.368 + i * 0.045, z + 0.018, pink, 0.001)
    P.own(K, 'stand_pink', stand, solid=[[-0.57, -0.40, 0.57, 0, 1.8]])
    for n, y in enumerate((2.1, 3.45)):
        K.put('stand_pink', -W + 0.10, y, h=90); R = S.Rack(K, 'B%d' % n, 'shelf', -W + 0.54, y, 270, 1.1, 1.1)
        for i, z in enumerate((0.30, 0.66, 1.00, 1.32)): B.stock(K, (-W + 0.10 + 0.365 - i * 0.045, y - 0.53), 270, z, 1.06, MAKE, R, 0.05, (2, 3))
        R.done()
    y0, bw = 4.62, 1.46; A.face('green', y0 - 0.1, 0.70, y0 + 3 * bw + 0.1, 3.02, -0.03, leaf); [A.box('edge', a, -0.03, 0.7, a + 0.02, 0, 3.02, leaf, 0.001) for a in (y0 - 0.12, y0 + 3 * bw + 0.1)]; A.box('edge', y0 - 0.12, -0.03, 3.0, y0 + 3 * bw + 0.12, 0, 3.02, leaf, 0.001); A.box('line', y0, -0.025, 3.02, y0 + 3 * bw, -0.01, 3.032, led, 0); B.line(K, -W + 0.05, y0, -W + 0.05, y0 + 3 * bw, 3.06, 1800, 2900, aim=(0.1, 0, 0.5))
    q = B.rr(0.46, 3 * bw + 0.24, (0, 0.18, 0.18, 0), 5, -W + 0.23, y0 + 1.5 * bw); B.skin(T, 'toe', B.grow(q, -0.04), 0, 0.09, dark); B.skin(T, 'cabinet', q, 0.09, 0.70, white); B.plate(T, 'top', B.grow(q, 0.012), 0.70, 0.725, white); K.block(-W, y0 - 0.12, -W + 0.47, y0 + 3 * bw + 0.12, 1.0)
    for i in range(3):
        c = y0 + (i + 0.5) * bw; O = arch(bw - 0.12, 2.18); A.mesh('niche', [(c + x, -0.034, 0.73 + z) for x, z in O], [tuple(range(len(O)))], green); A.pipe('rim', [(c + x, -0.045, 0.73 + z) for x, z in O[1:] + O[:1]], 0.014, tube, 6, 1); B.sign(A, 'ov%d' % (7 + i), c, 2.42, 0.50, 0.32, -0.05, 1.5, white, 0.05, [(0.25 * math.cos(math.tau * k / 24), 0.16 * math.sin(math.tau * k / 24)) for k in range(24)])
        R = S.Rack(K, 'C%d' % i, 'shelf', -W + 0.50, c, 270, 1.25, 1.3)
        for z in (1.12, 1.50, 1.88): A.box('shelf', c - bw / 2 + 0.075, -0.29, z - 0.035, c + bw / 2 - 0.075, -0.03, z, white, 0.004, 0); A.box('led', c - bw / 2 + 0.1, -0.07, z - 0.041, c + bw / 2 - 0.1, -0.05, z - 0.035, line, 0); B.stock(K, (-W + 0.285, c - bw / 2 + 0.09), 270, z, bw - 0.18, [('box_low', 0.27, PINK + MINT + BLUE, 'Gift set', 48), ('box_up', 0.26, CREAM + PINK, 'Travel set', 24), ('jar_low', 0.25, MINT + CREAM, 'Sleeping mask', 27)] if i else [('tube_up', 0.26, BLUE + PINK, 'Hand cream, small', 6), ('bt_slim', 0.23, MINT + CREAM, 'Travel toner', 9), ('bt_mist', 0.23, BLUE + PINK, 'Face mist, small', 8)], R, 0.05, (2, 3))
        R.done(); K.lamp('spot', -W + 1.0, c, 3.5, lm=900, k=3500, deg=50, soft=0.8, aim=(-W, c, 1.6))
    B.line(K, -W + 0.20, y0, -W + 0.20, y0 + 3 * bw, 1.83, 700, 3700, aim=(-0.12, 0, -0.7)); B.line(K, -W + 0.20, y0, -W + 0.20, y0 + 3 * bw, 1.45, 600, 3700, aim=(-0.12, 0, -0.7)); K.put('plant_trail', -W + 0.14, y0 + 2 * bw, 1.90, h=90, s=0.75, solid=False)
    a0, a1 = 9.35, 16.4; O = [(a0, 0.25), (a1, 0.25), *reversed(wave(a0, a1, 2.86, 0.24, 34, 1.4, 0.2))]; panel(A, 'perf1', O, -0.05, a0, a1, 0.25, 3.12, rose); K.block(-W, a0, -W + 0.16, a1, 2.9); shine(K, A, O, led, -1, -W)      # the pink wall: sheet masks from the knee to above one's head
    C = [PINK[1], '#d9483b', BLUE[1], MINT[1], '#f0b23c', INK[1], CREAM[0], '#e5708f', '#5fa58c', BLUE[3]]; L = ['Sheet mask, rose', 'Sheet mask, ginseng', 'Sheet mask, hyaluronic', 'Sheet mask, green tea', 'Sheet mask, honey', 'Sheet mask, charcoal', 'Sheet mask, rice', 'Sheet mask, peach', 'Sheet mask, aloe', 'Sheet mask, sea']
    for b in range(5):
        R = S.Rack(K, 'D%d' % b, 'shelf', -W + 0.18, 10.05 + b * 1.36, 270, 1.4, 1.3)
        for r in (1, 2, 0, 3, 4):
            for i in range(3): k = (b * 2 + r + i // 2 * 3) % 10; R.put('mask_hook', -W + 0.052, 9.66 + b * 1.36 + i * 0.40, 2.06 - r * 0.345, 90, L[k], 3 + k % 3, C[k])
        R.done()


def islands(K, T, pink, white, dark, line, **_):      # two pink islands with round ends, a light under them, goods on steps
    top = K.paint('#f8e6e4', 0.12, coat=0.6); B.isle(K, 'isle_pink', 1.02, 3.1, 0.92, pink, top, 0.50, 0.09, dark, 0.012, 0.03, seams=0.62, glow=line, n=7)
    for n, (x, y) in enumerate(((-1.45, 4.55), (1.25, 5.15))):
        K.put('isle_pink', x, y); B.skin(At(K, x, y), 'glow_foot', B.grow(B.rr(1.0, 3.08, 0.5, 7), -0.028), 0.004, 0.082, K.glow('#ffd27a', 4.0)); A = At(K, x, y, 180, 0.92); B.step(A, 0.46, 2.3, 0, 0.13, pink, 0.06); B.step(A, 0.20, 2.0, 0.13, 0.12, pink, 0.05); M = (CARE, MAKE)[n]
        for h in (90, 270):
            R = S.Rack(K, 'E%d%s' % (n, 'ab'[h > 180]), 'table', *D.to(x, y, h, -0.55), h, 1.0, 2.2, (x, y)); B.stock(K, D.to(x, y, h, -0.50, -1.15), h, 0.92, 2.3, [m for m in M if m[0] in ('box_up', 'tube_up', 'bt_slim', 'lip_tray', 'jar_low')], R, 0.09, (2, 3)); B.stock(K, D.to(x, y, h, -0.23, -1.05), h, 1.05, 2.1, [m for m in M if m[0] not in ('lip_tray', 'box_low')], R, 0.06, (1, 2)); R.done()
        for v, s in ((-1.25, 180), (1.25, 0)): K.put('mirror_table', x, y + v, 0.92, h=s, solid=False); K.mark('mirror', x, y + v + (-0.014 if s == 180 else 0.014), 1.22, s, w=0.22, hh=0.22, round=1)
        for s in (-1, 1): K.lamp('panel', x + s * 0.47, y, 0.075, lm=420, k=3300, w=0.03, d=2.6, aim=(x + s * 0.75, y, 0))


def drum(K, T, oak, white, tube, dark, line, **_):      # oak ribs with white shelves on green tubes, and a small round one beside it; one white board runs from the one to the other
    B.isle(K, 'drum_front', 1.10, 1.10, 0.96, oak, white, 0.55, 0.06, dark, 0.006, 0.02, 0.04, n=10); B.sentry(K, (0.55, 0.30), (3.35, 0.30), h=90); K.put('drum_front', -0.86, 2.12); K.put('plant_trail', -0.98, 1.92, 0.96, h=180, solid=False); K.put('plant_small_c', -0.62, 2.20, 0.96, solid=False); K.put('plant_small_a', -1.08, 2.30, 0.96, solid=False)
    x, y = -0.15, 10.35; R0 = 1.42; O = [(x + R0 * math.cos(math.radians(t)), y + 0.62 * R0 * math.sin(math.radians(t))) for t in range(180, 361, 12)]; O += [(x + R0 - 0.02, y + 0.34), (x - R0 + 0.02, y + 0.34)]; A = At(K); B.skin(A, 'toe', B.grow(O, -0.05), 0, 0.07, dark); B.flutes(A, 'drum', O, 0.07, 0.84, oak, 0.045, 0.012); B.plate(A, 'top', B.grow(O, 0.014), 0.84, 0.865, white); K.block(x - R0, y - 0.86, x + R0, y + 0.36, 2.2)
    for z in (1.22, 1.58): B.plate(A, 'shelf', B.grow(O, -0.10), z - 0.035, z, white, 0.003, True)
    P2 = [(x + (R0 + 0.12) * math.cos(math.radians(t)), y + 0.62 * (R0 + 0.12) * math.sin(math.radians(t))) for t in range(180, 331, 10)] + [(1.75, 10.6), (2.15, 11.4), (2.42, 12.1), (2.30, 12.62), (1.9, 12.7), (1.55, 12.35), (1.42, 11.6), (1.0, 11.0), (0.4, 10.82), (-1.2, 10.82)]; B.plate(A, 'canopy', P2, 2.12, 2.17, white, 0.004, True)
    for t in (195, 235, 270, 305, 345): c, s = math.cos(math.radians(t)), math.sin(math.radians(t)); px, py = x + (R0 + 0.03) * c, y + 0.62 * (R0 + 0.03) * s; A.pipe('tube', [(px, py, 0.0), (px, py, 2.30), (px - 0.10 * c, py - 0.08 * s, 2.52), (px - 0.36 * c, py - 0.28 * s, 2.58), (px - 0.60 * c, py - 0.46 * s, 2.46), (px - 0.66 * c, py - 0.50 * s, 2.17)], 0.015, tube, 7, 4)
    for t in (205, 225, 245, 262, 278, 295, 315, 335):      # goods stand along the round front, each looking outward
        c, s = math.cos(math.radians(t)), math.sin(math.radians(t)); h = (90 - math.degrees(math.atan2(s / 0.62, c))) % 360; i = (205, 225, 245, 262, 278, 295, 315, 335).index(t)
        for z, n, C, o in ((0.865, ('tube_up', 'box_up')[i // 2 % 2], WARM + PINK, 0.06), (1.22, 'bt_pump', [WARM[i // 3]] if i < 6 else MINT, 0.16), (1.58, 'bt_pump', [INK[i // 4]], 0.16)): K.put(n, x + (R0 - o - 0.02) * c, y + 0.62 * (R0 - o - 0.02) * s - 0.01, z, h=h, solid=False, tint=C[i % len(C)], id='J0_%d_%d' % ({0.865: 0, 1.22: 1, 1.58: 2}[z], i))
    K.mark('rack', x, y - 0.94, 1.2, 0, id='J0', sort='shelf', w=2.2, holds=[['tube_up', x - 0.4, y - 0.8, 0.865, None, 'Hand cream, peach', 9], ['bt_pump', x, y - 0.75, 1.22, None, 'Body wash, yuzu', 18], ['bt_pump', x + 0.4, y - 0.75, 1.58, None, 'Black sesame shampoo', 21]])
    RR = S.Rack(K, 'J1', 'shelf', x, y + 0.42, 180, 1.2, 2.4); [B.stock(K, (x + 1.25, y + 0.33 - (0.10 if z > 1 else 0)), 180, z, 2.5, BODY, RR, 0.05, (2, 3)) for z in (1.22, 0.865, 1.58)]; RR.done()
    tx, ty, r = 1.95, 12.2, 0.31; B.isle(K, 'drum_small', 2 * r, 2 * r, 0.86, oak, white, r, 0.06, dark, 0.006, 0.02, 0.04, n=8); K.put('drum_small', tx, ty); [B.plate(A, 'shelf', B.ring(r - 0.02, 28, tx, ty), z - 0.03, z, white, 0.003, True) for z in (1.20, 1.54)]; [A.pipe('tube', [(tx + (r + 0.01) * math.cos(t), ty + (r + 0.01) * math.sin(t), 0), (tx + (r + 0.01) * math.cos(t), ty + (r + 0.01) * math.sin(t), 2.32), (tx + 0.2 * math.cos(t), ty + 0.2 * math.sin(t), 2.5), (tx, ty, 2.55)], 0.013, tube, 6, 3) for t in (0.8, 2.37, 3.94, 5.5)]
    for z, n, C in ((0.86, 'bt_slim', BLUE), (1.20, 'bt_pump', WARM), (1.54, 'tube_up', PINK)): [K.put(n, tx + 0.215 * math.sin(math.radians(g)), ty + 0.215 * math.cos(math.radians(g)), z, h=g, solid=False, tint=C[k % 4], s=0.9) for k, g in enumerate((0, 90, 180, 270))]
    K.lamp('panel', x, y - 0.35, 2.10, lm=900, k=3600, w=2.0, d=0.3)


def bins(K, T, oak, white, dark, **_):      # long tubs of oak with round ends, open above, small packets sorted in them
    for n, (x, y, w) in enumerate(((0.75, 14.55, 2.5), (0.30, 16.15, 2.0))):
        d, h = 0.86, 0.84; A = At(K, x, y); O = B.rr(w, d, 0.42, 7); I = B.grow(O, -0.035); B.skin(A, 'toe', B.grow(O, -0.05), 0, 0.06, dark); B.skin(A, 'tub', O, 0.06, h, oak); B.skin(A, 'inside', I, h - 0.16, h, oak, inside=True); m = len(O); A.mesh('rim', [(*p, h) for p in O] + [(*p, h) for p in I], [(i, (i + 1) % m, m + (i + 1) % m, m + i) for i in range(m)], oak); A.mesh('floor', [(*p, h - 0.16) for p in I], [tuple(range(m))], oak); K.block(x - w / 2, y - d / 2, x + w / 2, y + d / 2, h); k = round((w - 0.1) / 0.36); C = [BLUE[3], PINK[1], WARM[2], CREAM[0], MINT[1], INK[1], '#d9483b', BLUE[1]]; holds = []
        A.box('rail', -w / 2 + 0.05, -0.006, h - 0.16, w / 2 - 0.05, 0.006, h - 0.01, oak, 0.001)
        for i in range(k):
            a = -w / 2 + 0.05 + (i + 0.5) * (w - 0.1) / k; i and A.box('rail', a - (w - 0.1) / k / 2 - 0.005, -d / 2 + 0.06, h - 0.16, a - (w - 0.1) / k / 2 + 0.005, d / 2 - 0.06, h - 0.01, oak, 0.001)
            for s in (-1, 1): c = C[(i + (s > 0) * 3 + n * 2) % 8]; K.put('box_low', x + a, y + s * 0.20 - 0.02, h - 0.155, h=180, s=0.95, solid=False, tint=c, id='K%d_%d_0' % (n, len(holds))); holds.append(['box_low', x + a, y + s * 0.2, h, c, ('Eye patches', 'Pore strips', 'Lip mask', 'Sheet mask set', 'Foot mask')[len(holds) % 5], 6 + len(holds) % 5 * 2])
        K.mark('rack', x, y - d / 2 - 0.03, h, 0, id='K%d' % n, sort='table', w=w - 0.4, mid=[x, y], holds=holds[:12])


def desk(K, T, f, pink, white, green, leaf, line, led, dark, cream, **_):      # pink rolls under a white slab, green ribs with lines of light behind it, a white field over it with three lamps
    y0 = 17.95; [T.pipe('roll', [(a, y0 + 0.07, 0.10 + (i + 0.5) * 0.132), (b, y0 + 0.07, 0.10 + (i + 0.5) * 0.132)], 0.066, pink, 12, 1) for i in range(6) for a, b in ((-2.1, -0.06), (0.06, 2.1))]; T.box('body', -2.08, y0 + 0.09, 0, 2.08, y0 + 0.66, 0.90, pink, 0.003); T.box('toe', -2.0, y0 + 0.05, 0, 2.0, y0 + 0.2, 0.10, dark, 0); T.box('slab', -2.16, y0 - 0.02, 0.90, 2.16, y0 + 0.70, 0.965, white, 0.008); K.block(-2.16, y0 - 0.02, 2.16, y0 + 0.70, 0.97)
    for i, x in enumerate((-1.35, 0.05, 1.35)): B.till(K, x, y0 + 0.36, 0.965, 0, 0.78, 0.72); i != 1 and K.put('card_stand', x + 0.55, y0 + 0.14, 0.965, h=180, solid=False)
    B.stock(K, (-0.95, y0 + 0.02), 0, 0.965, 0.56, [('lip_tray', 0.27, None)], None, 0.10); R = At(K, 0, DEEP); x1 = 2.35; R.face('ground', -x1, 0, x1, 3.02, -0.004, leaf); P.tambour(R, -x1, x1, 0, 3.02, green, 0.055, 0.0, 3); [R.box('jamb', s * x1 - 0.02, -0.06, 0, s * x1 + 0.02, 0, 3.02, green, 0.003) for s in (-1, 1)]; r = K.rnd
    for i in range(17): a = -x1 + 0.2 + i * (2 * x1 - 0.4) / 16; z = r.uniform(1.15, 2.6); l = r.uniform(0.18, 0.55); abs(z + l / 2 - 1.98) < 0.34 + l / 2 and abs(a) < 1.55 and (z := 2.22 if i % 2 else 1.18, l := 0.3); R.box('ray', a - 0.010, -0.062, z, a + 0.010, -0.030, z + l, line, 0)
    B.sign(R, 'neon1', 0, 1.98, 2.9, 0.26, -0.07, 3.0); T.box('soffit', -2.55, 17.3, 3.08, 2.75, DEEP, 3.62, cream, 0.004); T.box('line', -2.5, 17.32, 3.62, 2.7, 17.36, 3.632, led, 0); B.cans(K, [(x, y) for x in (-1.7, 0.1, 1.9) for y in (17.9, 19.4)], 3.08, 1000, 3500, 70, white, glow=12)
    for x in (-1.35, 0.05, 1.35): P.pendant(K, 'lamp_roll', lambda A: (A.turn('shade', [[0.055, 0.0], [0.055, 0.34]], 0, 0, 0, pink, 18), A.quad('lens', [(0.052 * math.cos(-math.tau * i / 16), 0.052 * math.sin(-math.tau * i / 16), 0.02) for i in range(16)], K.glow('#ffe9cc', 9)), A.turn('rim', [[0.13, 0.17], [0.135, 0.175], [0.13, 0.18]], 0, 0, 0, white, 24)), x, y0 + 0.3, 2.12, 3.08, white, 0.003); K.lamp('spot', x, y0 + 0.3, 2.11, lm=520, k=3000, deg=70, soft=0.8, aim=(x, y0 + 0.3, 0.9))
    K.lamp('panel', 0.1, DEEP - 0.10, 3.0, lm=1500, k=3300, w=4.2, d=0.06, aim=(0.1, DEEP, 1.6))
    L = At(K, -3.35, DEEP); P.door(L, -0.45, 0.45, 2.1, cream, f['steel'], leaf); P.exit_sign(L, f, 0, 2.36); B.looking(At(K, 3.45, DEEP), 0, 1.32, 0.9, 2.1, -0.01, pink, 0.03, form=[(x, z - 1.05) for x, z in arch(0.9, 2.1)])


def ways(K):
    W_ = S.way(K); W_((1.95, 0.0), (1.95, 1.6), (2.75, 2.9), (2.75, 5.2), (2.70, 7.4), (2.75, 9.4), (2.95, 11.2), (2.95, 13.4), (2.75, 15.4), (2.6, 17.1), (1.35, 17.15), (0.05, 17.15), (-1.35, 17.15), (-2.7, 16.9)); W_((1.95, 1.6), (0.75, 1.40), (0.05, 3.3), (-0.1, 5.0), (-0.2, 7.2), (-0.1, 8.35)); W_((0.75, 1.40), (-1.6, 1.25), (-2.95, 1.7), (-2.95, 4.6), (-2.90, 7.6), (-2.65, 9.0), (-2.65, 12.0), (-2.7, 14.6), (-2.7, 16.9)); W_((2.70, 7.4), (-0.2, 7.2), (-2.90, 7.6)); W_((-2.65, 12.0), (-1.2, 12.3), (0.5, 12.9), (2.95, 13.4)); W_((-2.7, 14.6), (-1.2, 13.4), (-1.2, 12.3)); K.mark('way', 0, 0, pts=[[-2.7, 16.9], [-2.9, 19.0], [-1.35, 19.0], [0.05, 19.0], [1.35, 19.0]], staff=1); K.mark('way', 0, 0, pts=[[-2.9, 19.0], [-3.35, 19.7]], staff=1)
    for x, y, h in ((0.0, 6.6, 0), (-2.9, 6.1, 270), (2.75, 8.7, 90), (-1.0, 12.9, 40), (-2.6, 12.9, 270)): K.mark('idle', x, y, 0, h, role='browse')
    for x, y, h in ((-0.1, 8.0, 200), (2.6, 13.6, 250)): K.mark('stand', x, y, 0, h, role='clerk')
    K.mark('staff', 0, 0, 0, 0, top='#1c1c1e', legs='#1c1c1e')
