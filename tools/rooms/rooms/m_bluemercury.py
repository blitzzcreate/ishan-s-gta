# Bluemercury, Bellevue Square, level 2: a long pale store behind a navy band. Whitewashed oak planks, both walls one row of white cabinets, wide bays lit from their sides before a golden oak back with boards of glass, narrow white towers between them;
# in the middle a horseshoe of navy ribs under a white stone top, over it three clouds of folded white shells; low white ribbed islands with round ends on both sides, a long navy counter for make-up with stools behind it, two glowing pictures of water at the back.
import math
import parts as P, stores as S, beauty as B, dining as D
from parts import At
Q = S.store('bluemercury', 17.2); W, DEEP, H = Q['w'] / 2, 17.2, 3.9
ROOM = dict(w=Q['w'], d=DEEP, h=H, front=dict(Q['front'], door=[-1.75, 1.75], filled=1), panes=[], seed=17)
WORD = dict(face='montL', ink='#8a8476', space=0.22)
LOOKS = [dict(id='bluemercury', cap='#1c1c1f', trim='#c8a468', glow1=dict(art='water'), glow2=dict(art='water'), word1=dict(WORD, text='SKIN CARE'), word2=dict(WORD, text='FRAGRANCE'), word3=dict(WORD, text='HAIR'), word4=dict(WORD, text='MAKEUP'), word5=dict(WORD, text='BATH & BODY'), wave1=dict(on='water', text='what does\nbeauty\nlook like?', face='josefin', ink='#ffffff', h=0.26), wave2=dict(on='water', text='it looks\nlike you', face='josefin', ink='#ffffff', h=0.18), cube1='drops', cube2=dict(art='water'))]
PALE, SKINS, GOLD, NIGHT, COLOR = ['#ffffff', '#f4efe6', '#e6ecf0', '#efe3d6'], ['#e8c8aa', '#d3a27a', '#b57d55', '#f0dcc8'], ['#c9a15e', '#e3c48a', '#a8763a', '#efe0bd'], ['#1a1a1e', '#1d2a4a', '#2f2436', '#3a2415'], ['#d8412f', '#1f9fb4', '#e58fa6', '#6b2a4a', '#e8a23a', '#2f6b5a']
CARE = [('bt_drop', 0.25, PALE + GOLD, 'Face serum', 98), ('jar_low', 0.25, PALE + ['#1d2a4a'], 'Night cream', 145), ('bt_pump', 0.25, PALE, 'Gentle cleanser', 42), ('box_up', 0.26, PALE + COLOR[1:2], 'Eye cream', 85), ('tube_up', 0.26, PALE + GOLD[1:2], 'Sunscreen', 44)]
SCENT = [('flacon_a', 0.25, GOLD + PALE[1:2], 'Eau de parfum, neroli', 210), ('flacon_c', 0.25, NIGHT + GOLD, 'Eau de parfum, oud', 295), ('flacon_b', 0.28, GOLD + ['#e6c9c9', '#cfe0dc'], 'Eau de parfum, fig', 180), ('candle_big', 0.33, NIGHT + PALE[:2], 'Scented candle', 78)]
HAIR = [('bt_pump', 0.25, NIGHT + PALE, 'Shampoo', 52), ('bt_mist', 0.23, NIGHT + COLOR[:3], 'Hair spray', 46), ('tube_up', 0.26, NIGHT + PALE, 'Hair mask', 68)]
MAKE = [('jar_low', 0.25, SKINS + NIGHT[:1], 'Powder', 58), ('flacon_c', 0.25, SKINS, 'Foundation', 65), ('box_low', 0.27, NIGHT + SKINS, 'Eye palette', 72), ('lip_tray', 0.27, None, 'Lipstick', 39)]
BATH = [('candle_big', 0.33, PALE + NIGHT, 'Scented candle', 78), ('soap_foam', 0.30, PALE + NIGHT[3:], 'Hand wash', 45), ('box_low', 0.27, COLOR, 'Gift set', 95), ('bt_flask', 0.29, ['#5a2f14', '#1a1a1e'], 'Bath oil', 88)]


def build(K):
    m = dict(K=K, T=At(K), f=P.fixtures(K), floor=K.mat('wood_floor', tint='#e4d2b8', rough=0.95), wall=K.paint('#f6efe2', 0.85), white=K.paint('#fbf9f5', 0.28, coat=0.2), oak=K.mat('wood_oak', tint='#cfa675'), navy=K.paint('#141d4a', 0.25, coat=0.3), stone=K.mat('marble_white', tint='#ffffff', rough=0.7), brass=K.paint('#b8935a', 0.26, 1.0), glass=K.paint('#dfeeec', 0.06, coat=0.8), led=K.glow('#fff3df', 6.0), dark=K.paint('#8a7f70', 0.7))
    for part in (shell, walls, horseshoe, cloud, islands, bar, rear, overhead): part(**m)
    ways(K); B.brighter(K, 0.4, 45, 3000); P.wear(K, 0.08); P.tidy(K)
    K.cam('a', (0.1, 0.5, 1.62), (0.0, 9.0, 1.35), 19); K.cam('b', (-3.2, 2.2, 1.62), (3.6, 9.5, 1.3), 20); K.cam('c', (2.9, 14.6, 1.62), (-2.0, 4.0, 1.3), 19); K.cam('d', (2.6, 5.8, 1.6), (4.9, 7.4, 1.4), 26); K.cam('e', (-1.5, 9.4, 1.6), (0.3, 11.8, 1.0), 24); K.cam('w', (0.0, -4.4, 1.62), (0.0, 6.0, 1.5), 24)


def shell(K, floor, wall, white, **_): B.hall(K, Q['P'], floor, wall, K.paint('#faf6ee', 0.9), white, 0.12, closed=Q['closed'], H=H)


ZS = (0.80, 1.12, 1.43, 1.74, 2.05); TOP, BW, NW = 2.42, 1.26, 0.52


def walls(K, white, oak, led, glass, brass, dark, stone, **_):
    def wide(A):      # a white cabinet with two doors, a golden back between two upright lines of light, boards of glass
        a = BW / 2; A.box('toe', -a, -0.40, 0, a, 0, 0.07, dark, 0, caps=(0, 0)); A.box('foot', -a, -0.45, 0.07, a, 0, 0.10, brass, 0.001, 0); A.box('body', -a, -0.435, 0.10, a, 0, 0.77, white, 0, caps=(0, 0)); [A.box('door', x0 + 0.002, -0.452, 0.105, x1 - 0.002, -0.434, 0.765, white, 0.0015) for x0, x1 in ((-a, 0), (0, a))]; A.box('pull', -0.008, -0.458, 0.30, 0.008, -0.450, 0.765, brass, 0); A.box('counter', -a, -0.46, 0.77, a, 0, 0.80, white, 0.002, 0)
        [A.box('side', s * a - (0.045 if s > 0 else 0), -0.34, 0.80, s * a + (0.045 if s < 0 else 0), 0, TOP - 0.10, white, 0.002, 2) for s in (-1, 1)]; A.face('back', -a + 0.045, 0.80, a - 0.045, TOP - 0.10, -0.012, oak); [A.box('ray', s * (a - 0.075) - 0.008, -0.030, 0.82, s * (a - 0.075) + 0.008, -0.013, TOP - 0.12, led, 0) for s in (-1, 1)]; A.box('head', -a, -0.36, TOP - 0.10, a, 0, TOP + 0.10, white, 0.002, 0); A.box('led', -a + 0.05, -0.32, TOP - 0.106, a - 0.05, -0.30, TOP - 0.10, led, 0)
        for z in ZS[1:]: A.box('board', -a + 0.047, -0.31, z - 0.010, a - 0.047, -0.03, z, glass, 0.001, 0)
    P.own(K, 'bay_wide', wide, solid=[[-BW / 2, -0.46, BW / 2, 0, TOP]])
    def tower(A):      # four open white boxes, one over the other
        a = NW / 2; A.box('body', -a, -0.50, 0.07, a, 0, 0.62, white, 0.002, 2); A.box('foot', -a, -0.50, 0.04, a, 0, 0.07, brass, 0, 0); [A.box('side', x, -0.42, 0.62, x + 0.03, 0, TOP + 0.10, white, 0.002, 2) for x in (-a, a - 0.03)]; A.face('back', -a + 0.03, 0.62, a - 0.03, TOP, -0.01, white); n = 4
        for i in range(n + 1): z = 0.62 + i * (TOP + 0.07 - 0.62) / n; A.box('board', -a + 0.03, -0.42, z - 0.0, a - 0.03, 0, z + 0.03, white, 0.002, 0); i and A.box('led', -a + 0.05, -0.38, z - 0.006, a - 0.05, -0.36, z, led, 0)
    P.own(K, 'bay_tower', tower, solid=[[-NW / 2, -0.50, NW / 2, 0, TOP]]); U = 2 * BW + NW; n = 5; y0 = 1.55
    for s, h, a, L in ((1, 90, (W, y0 + n * U), (BATH, HAIR, CARE, SCENT, SCENT)), (-1, 270, (-W, y0), (CARE, CARE, SCENT, MAKE, BATH))):      # (the right wall runs from the back to the front)
        A = At(K, a[0], a[1], (h + 180) % 360); side = 'RL'[s < 0]
        for i in range(n):
            for q in (0, 1):
                u = i * U + (q + 0.5) * BW; x, y = D.to(a[0], a[1], h, 0, u); K.put('bay_wide', x, y, h=(h + 180) % 360); R = S.Rack(K, '%s%d%d' % (side, i, q), 'shelf', *D.to(x, y, h, -0.50), h, 1.43, BW)
                for z in (1.43, 1.12, 1.74, 0.80, 2.05): B.stock(K, D.to(x, y, h, -0.31 if z > 0.9 else -0.40, -BW / 2 + 0.055), h, z, BW - 0.11, L[i], R, 0.05, (1, 2), (0.02, 0.07), 0.95)
                R.done()
            u = i * U + 2 * BW + NW / 2; x, y = D.to(a[0], a[1], h, 0, u); K.put('bay_tower', x, y, h=(h + 180) % 360)
            for j in range(4): z = 0.65 + j * (TOP + 0.07 - 0.62) / 4; p = ('box_low', 'candle_big', 'jar_low', 'flacon_a')[(i + j) % 4]; K.put(p, *D.to(x, y, h, -0.20), z, h=(h + 180) % 360, solid=False, tint=(COLOR + PALE + NIGHT)[(i * 5 + j * 3) % 14])
            B.sign(A, 'word%d' % ((5, 3, 1, 2, 2) if s > 0 else (1, 1, 2, 4, 5))[i], i * U + BW, TOP, 0.9, 0.09, -0.3605); p, q_ = A.p(i * U, -0.27), A.p((i + 1) * U, -0.27); B.line(K, p.x, p.y, q_.x, q_.y, TOP - 0.13, 2100, 3000, aim=(s * 0.24, 0, -0.7)); [K.lamp('panel', *A.p(i * U + (q + 0.5) * BW, -0.05, 1.55), lm=300, k=3200, w=0.04, d=1.4, aim=tuple(A.p(i * U + (q + 0.5) * BW, -1.0, 1.35))) for q in (0, 1)]
            v = A.p(i * U + U / 2, -1.5); K.lamp('spot', v.x, v.y, H - 0.03, lm=1500, k=3050, deg=64, soft=0.8, aim=tuple(A.p(i * U + U / 2, -0.2, 1.4)))


def horseshoe(K, navy, stone, white, brass, **_):      # a ring of navy ribs, open at the back, where two people stand in it
    x, y, r0, r1, h = 0.0, 5.95, 0.80, 1.45, 0.95; O = B.ring(r1, 44, 0, 0, 0.80, math.radians(-90 - 144)); I = B.ring(r0, 44, 0, 0, 0.80, math.radians(-90 - 144)); L = O + I[::-1]; A = At(K, x, y)      # (counterclockwise: along the outside, back along the inside)
    q = B.grow(L, -0.015); B.skin(A, 'foot', B.grow(q, -0.04), 0, 0.05, navy); B.skin(A, 'base', B.grow(q, 0.004), 0.05, 0.10, brass); B.skin(A, 'smooth', q, 0.10, h - 0.04, navy); B.flutes(A, 'ribs', B.ring(r1 - 0.013, 44, 0, 0, 0.80, math.radians(-90 - 144)), lambda t: 0.34 + 0.20 * math.sin(t * math.tau * 1.25 + 0.6), h - 0.04, navy, 0.045, 0.014, closed=False); B.plate(A, 'top', B.grow(L, 0.012), h - 0.04, h, stone, 0.006)
    for t in range(-225, 46, 30): c, s_ = math.cos(math.radians(t)), math.sin(math.radians(t)); g = (90 - t) % 180; K.solid.append(dict(box=[-0.36, -0.33, 0.36, 0.33, h], x=x + 1.12 * c, y=y + 1.12 * s_, h=(90 - t) % 360, z=0))
    B.till(K, x - 0.42, y - 1.03, h, 0, 0.62, 0.72); K.put('card_stand', x + 0.05, y - 1.32, h, h=180, solid=False)
    for t, n, c in ((-20, 'flacon_a', GOLD[1]), (5, 'candle_big', NIGHT[1]), (28, 'box_low', COLOR[1]), (-160, 'bt_drop', PALE[0]), (-185, 'jar_low', PALE[2]), (-208, 'box_low', COLOR[2]), (-52, 'tube_up', PALE[3])): a = math.radians(t); K.put(n, x + 1.22 * math.cos(a), y + 1.22 * math.sin(a), h, h=(90 - t) % 360, solid=False, tint=c)
    K.put('bag_paper', x + 0.85, y - 0.72, h, h=140, solid=False)


def cloud(K, white, brass, **_):      # shells of folded white cloth, close together, lit from within
    glow = K.glow('#fff2e0', 1.35)
    def one(A):
        import random; r = random.Random(4); V, F, N = [], [], []
        for i in range(46):
            t, u = r.uniform(0, math.tau), r.uniform(-1, 1); q = math.sqrt(1 - u * u); c = (0.52 * q * math.cos(t), 0.40 * q * math.sin(t), 0.17 * u); s = r.uniform(0.15, 0.24); a = r.uniform(0, math.tau); k = len(V); up = r.uniform(-0.4, 0.5)
            for y in range(4):
                for x in range(4): p, w = (x / 3 - 0.5) * 2, (y / 3 - 0.5) * 2; e = s * (1 - 0.25 * p * p); X, Y, Z = p * s, w * e, 0.055 * math.sin(p * 4.5) + 0.35 * s * (p * p + w * w) * up; V.append((c[0] + X * math.cos(a) - Y * math.sin(a), c[1] + X * math.sin(a) + Y * math.cos(a), c[2] + Z))
            for y in range(3):
                for x in range(3): b = k + y * 4 + x; F += [(b, b + 4, b + 5, b + 1), (b, b + 1, b + 5, b + 4)]
        T = [0.55 + 0.45 * max(0, 1 - math.hypot(v[0] / 0.7, v[1] / 0.55, v[2] / 0.28)) for v in V]; o = A.mesh('shells', V, F, glow, smooth=True, sharp=180); A.K.tone(o, lambda x, y, z: 0.62 + 0.38 * max(0, 1 - math.hypot(x / 0.75, y / 0.6, z / 0.3)))
    P.own(K, 'cloud', one)
    for x, y, z, h in ((-0.62, 5.75, 2.62, 0), (0.62, 5.95, 2.70, 50), (0.02, 6.55, 2.58, 100), (0.05, 5.25, 2.76, 20)): K.put('cloud', x, y, z, h=h, solid=False); A = At(K, x, y); A.pipe('rod', [(0, 0, z), (0, 0, H)], 0.009, white, 6, 1); A.turn('rose', [[0.0, -0.05], [0.06, -0.05], [0.065, -0.04], [0.065, 0]], 0, 0, H, white, 18); K.lamp('bulb', x, y, z - 0.05, lm=1100, k=3000, r=0.22)


def islands(K, white, stone, brass, dark, led, **_):      # low white islands: a wide ribbed foot with a shelf all round it, a smaller block on it that carries the upper top
    def f(A):
        q = B.rr(0.98, 2.05, 0.46, 7); B.skin(A, 'toe', B.grow(q, -0.05), 0, 0.05, dark); B.skin(A, 'base', B.grow(q, 0.002), 0.05, 0.09, brass); B.flutes(A, 'ribs', q, 0.09, 0.44, white, 0.05, 0.014); B.plate(A, 'shelf', B.grow(q, 0.012), 0.44, 0.47, white); i = B.rr(0.52, 1.60, 0.24, 6); B.skin(A, 'block', i, 0.47, 0.84, white); B.plate(A, 'top', B.rr(0.92, 1.98, 0.44, 7), 0.84, 0.87, stone, 0.004, True)
    P.own(K, 'isle_white', f, solid=[[-0.5, -1.04, 0.5, 1.04, 0.87]])
    for n, (x, y) in enumerate(((-2.45, 3.7), (2.45, 3.7), (-2.45, 7.55), (2.45, 7.55), (-2.45, 13.6), (2.45, 13.6))):
        K.put('isle_white', x, y); M = (BATH, SCENT, CARE, BATH, HAIR, CARE)[n]
        for h in (90, 270): R = S.Rack(K, 'I%d%s' % (n, 'ab'[h > 180]), 'table', *D.to(x, y, h, -0.54), h, 0.87, 1.6, (x, y)); B.stock(K, D.to(x, y, h, -0.40, -0.80), h, 0.87, 1.6, M, R, 0.02, (1, 2), (0.04, 0.10)); B.stock(K, D.to(x, y, h, -0.43, -0.78), h, 0.47, 1.56, [('box_low', 0.27, COLOR + NIGHT, 'Gift set', 95), ('box_up', 0.26, PALE + NIGHT, 'Refill', 48)], R, 0.02, (1, 2), (0.05, 0.12)); R.done()
        K.put(('vase_branch' if n == 1 else 'mirror_table') if n < 2 else 'card_stand', x, y + (0.1 if n < 2 else 0.0), 0.87, h=90 if n % 2 else 270, solid=False, **(dict(s=0.6) if n == 1 else {}))


def bar(K, navy, stone, white, brass, led, dark, **_):      # the counter for make-up: navy ribs, trays of testers, round mirrors, stools on both sides
    x, y = 0.0, 11.2; B.isle(K, 'bar_navy', 1.0, 3.4, 0.93, navy, stone, 0.42, 0.05, dark, 0.012, 0.035, 0.045, base=brass, n=7); K.put('bar_navy', x, y); A = At(K, x, y, 180, 0.93); A.box('spine', -0.05, -1.05, 0, 0.05, 1.05, 0.30, white, 0.004); [A.box('led', s * 0.052 - 0.002, -1.0, 0.28, s * 0.052 + 0.002, 1.0, 0.29, led, 0) for s in (-1, 1)]
    for h in (90, 270):
        for i in range(3): K.put(('test_face', 'test_color', 'test_color')[(i + (h > 180)) % 3], *D.to(x, y, h, -0.20, (i - 1) * 0.68), 0.93, h=(h + 180) % 360, solid=False)
        for i, v in enumerate((-0.68, 0.68)):
            g = h; p = D.to(x, y, h, -0.92, v); K.put('stool_counter', *p, h=g + (8, -12)[i]); K.mark('seat', *p, 0.66, g, sort='stool', role='client', at=[round(w_, 3) for w_ in D.to(x, y, h, -1.45, v)], id='M%d%d' % (h > 180, i)); K.lamp('panel', *D.to(x, y, h, -0.05, v), 1.22, lm=160, k=3000, w=0.6 if False else 0.03, d=0.6, aim=(*D.to(x, y, h, -0.4, v), 0.95))
        R = S.Rack(K, 'B%s' % 'ab'[h > 180], 'table', *D.to(x, y, h, -0.56), h, 0.95, 2.2, (x, y)); [R.put(n, *D.to(x, y, h, -0.36, v), 0.93, (h + 180) % 360, lab, pr, c) for n, v, lab, pr, c in (('lip_tray', -1.34, 'Lipstick', 39, '#ffffff'), ('jar_low', 1.32, 'Powder', 58, SKINS[0]))]; R.done()
    for s, v in ((180, -1.28), (0, 1.28)): K.put('mirror_table', x, y + v, 0.93, h=s, solid=False); K.mark('mirror', x, y + v + (-0.014 if s == 180 else 0.014), 1.23, s, w=0.22, hh=0.22, round=1)
    [K.lamp('spot', x + a, y + b, H - 0.03, lm=1700, k=3050, deg=46, soft=0.7, aim=(x + a * 0.6, y + b, 0.95)) for a in (-0.9, 0.9) for b in (-1.0, 1.0)]


def rear(K, f, white, wall, oak, brass, led, dark, **_):
    R = At(K, 0, DEEP); n = 5; x0 = -n * BW / 2 - 0.4
    for i in range(n):
        x = x0 + (i + 0.5) * BW; K.put('bay_wide', x, DEEP, h=180); [B.stock(K, (x - BW / 2 + 0.055, DEEP - (0.31 if z > 0.9 else 0.40)), 0, z, BW - 0.11, (HAIR, MAKE, MAKE, CARE, HAIR)[i], None, 0.05, (1, 2), (0.02, 0.07)) for z in (0.80, 1.12, 1.43, 1.74, 2.05)]
    B.line(K, x0, DEEP - 0.27, x0 + n * BW, DEEP - 0.27, TOP - 0.13, 2300, 3000, aim=(0, 0.24, -0.7))
    for i, x in enumerate((-1.65, 0.85)): R.box('frame', x - 0.98, -0.06, 2.72, x + 0.98, 0, 3.52, K.paint('#1a1b1e', 0.4), 0.003); B.sign(R, 'glow%d' % (i + 1), x, 3.12, 1.90, 0.74, -0.061, 1.4); K.lamp('panel', x, DEEP - 0.10, 3.12, lm=260, k=7500, w=1.8, d=0.7, aim=(x, DEEP - 2, 2.6))
    P.door(At(K, 3.95, DEEP), -0.42, 0.42, 2.1, wall, f['steel'], white); P.exit_sign(At(K, 3.95, DEEP), f, 0, 2.36)


def overhead(K, f, white, **_):
    pts = [p for p in B.grid(-3.3, 1.4, 3.3, 15.8, 4, 8) if not (abs(p[0]) < 1.4 and 4.6 < p[1] < 7.4)]; B.cans(K, [(x + o, y) for x, y in pts for o in (-0.17, 0, 0.17)], H, 420, 3050, 78, white, True, 3, 0.9, 11); [K.lamp('panel', x, y, H - 0.04, lm=750, k=3050, w=2.6, d=3.2) for x in (-2.2, 2.2) for y in (3.4, 8.4, 13.6)]; [P.sprinkler(K, f, x, y, H) for x, y in ((0, 3.2), (0, 9.0), (0, 14.0))]; P.camera(K, f, 1.2, 1.8, H)
    K.put('basket_shop', -2.28, 0.62, h=180); ice, dark = K.paint('#bfe4ea', 0.35), K.paint('#22262c', 0.4)      # behind the glass: a tall picture of water on a stand and a pile of pale blue boxes at either side of the way in
    def cube(A): s = 0.24; [A.box('side', *q, ice, 0.002) for q in ((-s, -s, 0, -s + 0.02, s, 2 * s), (s - 0.02, -s, 0, s, s, 2 * s), (-s + 0.02, -s, 0, s - 0.02, s, 0.02), (-s + 0.02, -s, 2 * s - 0.02, s - 0.02, s, 2 * s), (-s + 0.02, -0.01, 0.02, s - 0.02, 0.01, 2 * s - 0.02))]
    P.own(K, 'cube_ice', cube)
    for n, s in enumerate((-1, 1)):
        A = At(K, s * 3.75, 0.45); A.box('foot', -0.34, -0.17, 0, 0.34, 0.17, 0.015, dark, 0.002); [A.box('post', a - 0.012, -0.012, 0.015, a + 0.012, 0.012, 1.86, dark, 0, 2) for a in (-0.33, 0.33)]; A.box('case', -0.318, -0.014, 0.42, 0.318, 0.014, 1.84, dark, 0.002); B.sign(A, 'wave%d' % (n + 1), 0, 1.13, 0.60, 1.38, -0.016, 0.8); K.block(s * 3.75 - 0.35, 0.27, s * 3.75 + 0.35, 0.63, 1.86)
        for i in range(4):
            x, z = s * 2.86 + (0, 0.03, -0.025, 0.015)[i], i * 0.481; K.put('cube_ice', x, 0.50, z, h=180 + (3, -7, 5, -4)[i], solid=False)
            if i % 2 == n: B.sign(At(K, x, 0.50, 180 + (3, -7, 5, -4)[i], z), 'cube%d' % (i // 2 + 1), 0, 0.24, 0.47, 0.47, -0.243)
            else: K.put(('jar_low', 'bt_pump', 'flacon_a', 'candle_big')[(i + n) % 4], x, 0.36, z + 0.021, h=180, solid=False, tint=('#ffffff', '#16305a')[i > 1], s=0.95)
        K.block(s * 2.86 - 0.27, 0.23, s * 2.86 + 0.27, 0.77, 1.93)


def ways(K):
    W_ = S.way(K); W_((0, 0.0), (0, 1.6), (0, 3.6)); W_((0, 1.6), (-3.55, 1.75), (-3.65, 3.7), (-3.65, 5.6), (-3.65, 7.6), (-3.6, 9.6), (-3.4, 11.4), (-3.65, 13.6), (-3.3, 15.4), (-1.2, 15.6), (1.0, 15.6), (3.3, 15.4), (3.65, 13.6), (3.4, 11.4), (3.6, 9.6), (3.65, 7.6), (3.65, 5.6), (3.65, 3.7), (3.55, 1.75), (0, 1.6))
    for s in (-1, 1): W_((0, 3.6), (s * 1.25, 3.7), (s * 1.50, 4.6), (s * 2.1, 5.6), (s * 3.65, 5.6)); W_((s * 3.6, 9.6), (s * 1.45, 9.1), (s * 1.62, 11.2), (s * 1.45, 13.3), (0, 14.0))
    W_((0, 14.0), (0, 15.6)); K.mark('way', 0, 0, pts=[[-0.42, 5.7], [0.0, 6.2], [0.0, 7.9], [-1.45, 9.1]], staff=1)
    for x, y, h in ((-3.6, 6.4, 270), (3.6, 4.6, 90), (0.1, 3.9, 0), (3.6, 12.4, 90)): K.mark('idle', x, y, 0, h, role='browse')
    for x, y, h in ((1.5, 13.0, 200), (-3.5, 10.4, 60)): K.mark('stand', x, y, 0, h, role='clerk')
    K.mark('staff', 0, 0, 0, 0, top='#17171a', legs='#17171a')
