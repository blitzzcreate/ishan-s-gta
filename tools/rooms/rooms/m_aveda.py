# Aveda, Bellevue Square, level 2: a corner store all of glass, the corner cut off, the way in through a black gate in the cut. A pale seamless floor, walls the color of sand. Straight ahead a round white table on a black ribbed drum, behind it
# a block whose corner is one large curve, with a round mirror ringed with light and a small counter; on its front, and on the rear wall beside it, white lit shelves with thin black boards under a dark green band with small white words. Two black drums, tall lit pictures
# that look out through the panes, bare concrete columns; the left half is a salon: a white bar with two chairs, mirrors in black frames, black chairs, basins before a dark green wall.
import math
import parts as P, stores as S, beauty as B, dining as D
from parts import At
Q = S.store('aveda'); PTS = Q['P']; XL, XR, DEEP, H = PTS[0][0], PTS[2][0], Q['d'], 3.7
CUT = ((PTS[2][0] - PTS[1][0]) / math.dist(PTS[1], PTS[2]), (PTS[2][1] - PTS[1][1]) / math.dist(PTS[1], PTS[2])); post = lambda s: [round(PTS[1][0] + CUT[0] * s, 3), round(PTS[1][1] + CUT[1] * s, 3)]      # along the cut corner
ROOM = dict(w=Q['w'], d=DEEP, h=H, front=dict(Q['front'], gate=dict(a=post(1.0), b=post(2.9)), filled=1), panes=[], seed=61, outline=PTS)
WORD = dict(face='josefin', ink='#f4f4ee', back='#24402f')
LOOKS = [dict(id='aveda', cap='#1b1b1c', trim='#b9bab8', label='#f2f1ea', word1=dict(WORD, text='hair care'), word2=dict(WORD, text='gifting'), word3=dict(WORD, text='skin and body'), word4=dict(text='ROOTED IN NATURE', face='bebas', ink='#0f1f15', back='#35603f', space=0.06), word5=dict(WORD, text='styling'), art1='leaves', art2='leaves', art3='leaves', art4='bloom', tv1='drops',
    note1=dict(text='complimentary\nfor every guest\na cup of tea, a hand massage,\na talk about your hair', face='josefin', ink='#f4f4ee', back='#1d2320', rows=[1.2, 1.2, 0.62, 0.62]), note2=dict(text='20% off\nyour next visit', face='josefin', ink='#f4f4ee', back='#24402f', rows=[1.4, 0.7]))]
GREEN, BROWN, TEAL, SAND = ['#2f5a43', '#5f8a5a', '#c9d8bf', '#1f3a2c'], ['#4a2f22', '#7a4b2f', '#2b2320'], ['#1f7f7a', '#4fa8a0', '#bfe0da'], ['#efe6d6', '#ffffff', '#dccbb0', '#f6f2ea']
HAIR = [('bt_pump', 0.25, TEAL + GREEN[:2] + BROWN[:1], 'Shampoo, rosemary mint', 24), ('bt_slim', 0.23, BROWN + ['#7a2f4a', '#c9582f'], 'Conditioner', 28), ('tube_up', 0.26, SAND + TEAL + ['#d9773a'], 'Hair cream', 32), ('bt_mist', 0.23, BROWN + SAND[:2], 'Hair spray', 36)]
STYLE = [('bt_mist', 0.23, BROWN + ['#1b1b1c'], 'Hair spray', 36), ('jar_low', 0.25, BROWN + SAND, 'Styling clay', 30), ('bt_slim', 0.23, ['#1b1b1c', '#4a2f22'], 'Smoothing oil', 42)]
SKIN = [('bt_pump', 0.25, SAND + ['#e6c3bd'], 'Body lotion', 38), ('jar_low', 0.25, SAND + GREEN[2:3], 'Face cream', 55), ('bt_drop', 0.25, BROWN[1:2] + SAND, 'Face oil', 48), ('candle_big', 0.33, SAND + GREEN[:1], 'Soy candle', 44)]
GIFT = [('box_low', 0.27, GREEN + SAND + ['#c9582f'], 'Gift set', 65), ('box_up', 0.26, SAND + GREEN, 'Travel set', 39), ('brush_cups', 0.27, ['#1b1b1c'], 'Paddle brush', 32)]


def build(K):
    m = dict(K=K, T=At(K), f=P.fixtures(K), floor=K.paint('#d3b69b', 0.42), sand=K.paint('#e4d3b9', 0.85), white=K.paint('#faf8f3', 0.45), black=K.paint('#18181a', 0.4), green=K.paint('#24402f', 0.6), deep=K.paint('#1c3325', 0.6), led=K.glow('#fff3e0', 5.0), stone=K.paint('#f4f2ec', 0.3, coat=0.2), concrete=K.mat('concrete_wall', tint='#d8d6d0'), chrome=K.paint('#cfd1d2', 0.15, 1.0), dark=K.paint('#26241f', 0.7))
    for part in (shell, shelves, block, table, pictures, bar, salon, overhead): part(**m)
    ways(K); B.brighter(K, 0.79, 40, 3400); P.wear(K, 0.07); P.tidy(K)
    K.cam('a', (5.55, 1.75, 1.6), (2.3, 5.4, 1.35), 20); K.cam('b', (-3.9, 1.0, 1.6), (4.9, 6.0, 1.25), 18); K.cam('c', (3.0, 1.9, 1.6), (-3.6, 5.6, 1.2), 18); K.cam('d', (4.6, 2.9, 1.55), (5.8, 7.0, 1.3), 22); K.cam('e', (4.9, 5.5, 1.5), (2.3, 6.6, 1.25), 24); K.cam('w', (9.0, -2.0, 1.55), (3.2, 4.0, 1.5), 24)


BL, BF, XB = -0.90, 5.05, 1.84      # the block in the middle of the rear wall: its left side, its front, where its curved corner begins
ZS = (0.62, 0.98, 1.32, 1.65, 1.96); BW, TOP = 1.32, 2.22


def shell(K, floor, sand, black, concrete, **_):
    S.shell(K, PTS, floor, sand, K.paint('#f8f5ee', 0.9), Q['closed'], H, black, 0.10); B.lintel(K, PTS, Q['opened'], H, sand); [B.column(K, x, 0.96, 0.40, 0.40, H, concrete) for x in (3.23, -1.34)]


def shelves(K, white, black, green, deep, led, **_):      # white, lit from above and behind; thin black boards; a green band over them with what it is
    def bay(A):
        a = BW / 2; A.box('toe', -a, -0.34, 0, a, 0, 0.08, black, 0, caps=(0, 0)); [A.box('drawer', x0 + 0.002, -0.40, 0.085, x1 - 0.002, 0, 0.59, white, 0.002, 0) for x0, x1 in ((-a, 0), (0, a))]; A.box('board', -a, -0.41, 0.59, a, 0, 0.62, black, 0.001, 0); A.face('back', -a, 0.62, a, TOP, -0.005, white); [A.box('side', s * a - (0.018 if s > 0 else 0), -0.34, 0.62, s * a + (0.018 if s < 0 else 0), 0, TOP, white, 0.001, 2) for s in (-1, 1)]
        for z in ZS[1:]: A.box('board', -a + 0.018, -0.34, z - 0.028, a - 0.018, -0.004, z, black, 0.001, 0); A.box('led', -a + 0.03, -0.05, z - 0.034, a - 0.03, -0.03, z - 0.028, led, 0)
        A.box('band', -a, -0.36, TOP, a, 0, TOP + 0.36, green, 0.001, 0); A.box('led', -a + 0.03, -0.33, TOP - 0.006, a - 0.03, -0.31, TOP, led, 0)
    P.own(K, 'bay_green', bay, solid=[[-BW / 2, -0.41, BW / 2, 0, TOP]])
    for n, (x0, y, k, L, W_) in enumerate(((3.55, DEEP, 3, (HAIR, HAIR, GIFT), (1, 5, 2)), (XB - 2 * BW - 0.02, BF + 0.40, 2, (SKIN, HAIR), (3, 1)))):
        B.run(K, 'bay_green', (x0, y), 0, k, BW, ZS, lambda i, j: L[i], 0.34, 0.41, 'AB'[n], inner=0.03); R = At(K, 0, y); [B.sign(R, 'word%d' % W_[i], x0 + (i + 0.5) * BW, TOP + 0.18, 0.78, 0.17, -0.3625) for i in range(k)]
        for z, lm in ((TOP - 0.02, 2100), (1.62, 700), (1.29, 600), (0.95, 500)): B.line(K, x0, y - 0.26, x0 + k * BW, y - 0.26, z, lm * k / 3, 3400, aim=(0, 0.22, -0.7))


def block(K, sand, white, black, led, stone, green, **_):      # the rooms behind: their right corner is one large curve, on it a round mirror with a ring of light, a small counter, a chair before it
    C_ = [(XB, BF), (2.00, 5.12), (2.13, 5.26), (2.22, 5.46), (2.28, 5.75), (2.31, 6.10), (2.31, DEEP)]; A = At(K); n = len(C_); B.skin(A, 'block', [(BL, DEEP), (BL, BF + 0.40)], 0, H, sand, False); B.skin(A, 'block', C_, 0, H, sand, False); B.skin(A, 'skirt', B.grow(C_, 0.006, False), 0, 0.10, black, False); A.quad('side', [(XB, BF + 0.40, 0), (XB, BF, 0), (XB, BF, H), (XB, BF + 0.40, H)], sand)
    F = At(K, 0, BF + 0.04); F.box('green', BL, 0, TOP + 0.36, XB, 0.36, H, green, 0); B.sign(F, 'word4', 0.45, 3.32, 2.5, 0.40, -0.003); F.pic('art1', 0.45, 2.86, 2.6, 0.44, -0.004); K.block(BL, BF, 2.31, DEEP, H)
    M = At(K, 2.31, 6.56, 90)
    def ringed(A): n = 40; A.mesh('ring', [(r * math.cos(math.tau * i / n), b, r * math.sin(math.tau * i / n)) for r, b in ((0.33, -0.030), (0.275, -0.030)) for i in range(n)], [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], K.glow('#fff0d8', 5.0)); A.turn('rim', [[0.335, 0.0], [0.335, 0.032], [0.33, 0.032]], 0, 0, 0, black, 40, axis=1)
    P.own(K, 'mirror_ring', ringed); M.put('mirror_ring', 0, 0, 1.36, solid=False); B.looking(M, 0, 1.36, 0.54, 0.54, -0.012, None, 0.02, mark=False, form=[(0.27 * math.cos(math.tau * i / 36), 0.27 * math.sin(math.tau * i / 36)) for i in range(36)]); M.lamp('panel', 0, -0.05, 1.36, lm=650, k=3200, w=0.6, d=0.6, aim=(0, -1.5, 1.3))
    B.plate(M, 'counter', [(-0.60, 0.0), (-0.55, -0.20), (-0.35, -0.36), (0, -0.42), (0.30, -0.40), (0.45, -0.38), (0.45, 0.0)], 0.80, 0.84, stone, 0.004, True); M.put('brush_cups', -0.28, -0.16, 0.84, solid=False, tint='#1b1b1c'); M.put('bt_slim', 0.24, -0.14, 0.84, solid=False, tint=BROWN[0]); p = M.p(0, -0.92); K.block(2.31, 5.96, 2.73, DEEP, 0.84)
    K.put('chair_styling', p.x, p.y, h=278); K.mark('seat', p.x, p.y, 0.50, 270, sort='chair', role='client', at=[round(p.x, 3), round(p.y - 0.70, 3)], id='P0'); K.mark('stand', 2.85, 5.62, 0, 330, role='clerk', at_seat='P0')


def table(K, stone, black, **_):      # one sees it through the gate: a round white top on a black ribbed drum; two plain black drums farther right
    def round_(A): B.flutes(A, 'drum', B.ring(0.22, 32), 0.0, 0.80, black, 0.045, 0.012); B.plate(A, 'top', B.ring(0.44, 40), 0.80, 0.85, stone, 0.005, True)
    P.own(K, 'table_drum', round_, solid=[[-0.36, -0.36, 0.36, 0.36, 0.85]]); x, y = 4.26, 3.43; K.put('table_drum', x, y); R = S.Rack(K, 'T0', 'table', x + 0.36, y - 0.36, 315, 0.85, 0.9, (x, y))
    for a, r, p, c, t, pr in ((135, 0.26, 'box_low', BROWN[2], 'Gift set', 65), (75, 0.27, 'jar_low', BROWN[0], 'Styling clay', 30), (195, 0.27, 'brush_cups', '#4a2f22', 'Paddle brush', 32), (300, 0.24, 'bt_drop', BROWN[1], 'Face oil', 48)): R.put(p, *D.to(x, y, a, r), 0.85, a, t, pr, c)
    A = At(K, x - 0.02, y + 0.10, 135); A.box('stand', -0.16, -0.008, 0.85, 0.16, 0.008, 1.33, black, 0.002); B.sign(A, 'note2', 0, 1.10, 0.30, 0.42, -0.010); R.done(); K.lamp('spot', x + 0.7, y - 0.7, H - 0.1, lm=1700, k=3300, deg=40, soft=0.7, aim=(x, y, 0.85))
    x, y = 5.72, 3.12; K.put('table_drum', x, y); R = S.Rack(K, 'T1', 'table', x - 0.10, y - 0.50, 0, 0.85, 0.9, (x, y)); K.put('plant_small_c', x + 0.02, y + 0.04, 0.85, solid=False)      # a second one, in the light of the right panes
    for a, r, p, c, t, pr in ((180, 0.29, 'candle_big', SAND[1], 'Soy candle', 44), (105, 0.29, 'bt_pump', GREEN[1], 'Body lotion', 38), (255, 0.29, 'jar_low', SAND[2], 'Face cream', 55), (0, 0.30, 'bt_drop', BROWN[1], 'Face oil', 48)): R.put(p, *D.to(x, y, a, r), 0.85, a, t, pr, c)
    R.done(); K.lamp('spot', x, y - 0.9, H - 0.1, lm=1500, k=3300, deg=38, soft=0.7, aim=(x, y, 0.85)); K.put('plant_olive', 2.62, 1.00, h=70, s=0.82)
    T = At(K)
    for x, y, r, h, p, c in ((6.08, 4.72, 0.19, 0.97, 'candle_big', SAND[0]), (5.60, 4.86, 0.19, 0.97, 'bt_pump', GREEN[1])): B.skin(T, 'plinth', B.ring(r, 28, x, y), 0, h - 0.004, black); B.plate(T, 'plinth', B.ring(r, 28, x, y), h - 0.004, h, black, 0.002); K.block(x - r, y - r, x + r, y + r, h); K.put(p, x, y, h, h=140, solid=False, s=0.95, tint=c)


def pictures(K, black, led, **_):      # tall lit pictures that look out through the panes, a dark sheet with what is free, a stand with a board beside the gate, a screen in the salon
    for n, (x, y, h, key) in enumerate(((0.40, 0.32, 180, 'art3'), (7.24, 4.25, 90, 'art4'))): A = At(K, x, y, h); A.box('case', -0.48, 0.0, 0.27, 0.48, 0.12, 2.52, black, 0.004); [A.box('pole', a - 0.012, 0.05, z0, a + 0.012, 0.074, z1, black, 0, 2, (0, 0)) for a in (-0.36, 0.36) for z0, z1 in ((0, 0.27), (2.52, H))]; B.sign(A, key, 0, 1.395, 0.90, 2.17, -0.002, 1); p = A.p(0, 0.06); K.block(p.x - (0.48 if n == 0 else 0.07), p.y - (0.07 if n == 0 else 0.48), p.x + (0.48 if n == 0 else 0.07), p.y + (0.07 if n == 0 else 0.48), 2.5)
    A = At(K, -3.55, 0.30); A.box('sheet', -0.56, 0.0, 0.72, 0.56, 0.02, 1.95, black, 0.002); [A.box('pole', a - 0.01, 0.005, 0, a + 0.01, 0.025, 0.72, black, 0, 2, (0, 0)) for a in (-0.4, 0.4)]; B.sign(A, 'note1', 0, 1.335, 1.06, 1.17, -0.003); K.block(-4.11, 0.28, -2.99, 0.34, 1.95)
    A = At(K, 7.04, 2.96, 135); A.box('foot', -0.18, -0.14, 0, 0.18, 0.14, 0.012, black, 0.002); A.box('post', -0.012, -0.012, 0.012, 0.012, 0.012, 0.55, black, 0, 2, (0, 0)); A.box('board', -0.15, -0.010, 0.55, 0.15, 0.010, 1.42, black, 0.002); K.block(6.88, 2.80, 7.20, 3.12, 1.4)
    L = At(K, XL, 0, 90); L.box('screen', 2.52, -0.05, 1.30, 3.58, 0, 2.48, black, 0.004); B.sign(L, 'tv1', 3.05, 1.89, 1.0, 1.12, -0.052, 1.2); K.lamp('panel', XL + 0.12, 3.05, 1.9, lm=350, k=6500, w=0.05, d=0.9, aim=(XL + 1.5, 3.05, 1.6))


def bar(K, stone, black, dark, **_):      # where one pays and where one sits down to talk: a white top on black ribs, two chairs before it, a cluster of small bulbs over it
    B.isle(K, 'desk_ribs', 2.3, 0.64, 0.96, black, stone, 0.28, 0.05, dark, 0.012, 0.035, 0.05, n=6); x, y = 1.45, 3.30; K.put('desk_ribs', x, y, h=180); B.till(K, x + 0.78, y + 0.02, 0.96, 0, 0.75, 0.66); K.put('vase_flowers', x + 0.36, y + 0.10, 0.96, solid=False); K.put('test_face', x - 0.62, y + 0.06, 0.96, h=180, solid=False, tint='#1b1b1c'); K.put('mirror_table', x - 0.10, y - 0.02, 0.96, h=165, solid=False)
    for i, a in enumerate((-0.55, 0.12)): K.put('chair_styling', x + a, y - 0.86, h=(8, -10)[i]); K.mark('seat', x + a, y - 0.86, 0.50, 0, sort='chair', role='client', at=[round(x + a, 3), round(y - 1.62, 3)], id='B%d' % i)
    K.mark('stand', x - 0.62, y + 0.70, 0, 180, role='clerk', at_seat='B0'); K.put('chandelier_globes', x, y, H, solid=False); K.lamp('bulb', x, y, 2.6, lm=1100, k=2800, r=0.3)


def salon(K, T, black, white, deep, green, stone, led, **_):      # mirrors back to back on a long black frame, two places on each side, one more before a column; basins at the rear wall to lean back in
    x0, x1, y = -4.05, -1.75, 3.05; [T.box('frame', x - 0.02, y - 0.03, 0, x + 0.02, y + 0.03, 2.15, black, 0.002, 2) for x in (x0, (x0 + x1) / 2, x1)]; [T.box('frame', x0, y - 0.03, z - 0.02, x1, y + 0.03, z + 0.02, black, 0.002, 0) for z in (0.74, 2.13)]; K.block(x0, y - 0.32, x1, y + 0.32, 1.0)
    for i in range(2):
        xm = x0 + (i + 0.5) * (x1 - x0) / 2; w = (x1 - x0) / 2 - 0.04
        for s in (-1, 1):
            C = At(K, xm, y + s * 0.006, 180 if s < 0 else 0); B.looking(C, 0, 1.44, w, 1.34, 0.004, None, 0.016, mark=i == 0); C.box('shelf', -w / 2, -0.31, 0.74, w / 2, -0.02, 0.77, stone, 0.003); C.box('led', -w / 2 + 0.05, -0.028, 2.10, w / 2 - 0.05, -0.024, 2.112, led, 0); [C.put(n, a, -0.13, 0.77, solid=False, tint=c, s=0.95) for a, n, c in ((-0.34, 'bt_mist', BROWN[0]), (0.34, 'brush_cups', '#1b1b1c'))]; g = 0 if s < 0 else 180; cy = y + s * 0.98; K.put('chair_styling', xm, cy, h=g + (7, -9)[(i + (s > 0)) % 2]); ident = 'H%d%s' % (i, 'ab'[s > 0]); K.mark('seat', xm, cy, 0.50, g, sort='chair', role='client', at=[round(xm + 0.30, 3), round(cy + s * 0.70, 3)], id=ident)
            if (i + (s > 0)) % 2 == 0: K.mark('stand', xm + 0.45, cy + s * 0.60, 0, (g + 25) % 360, role='clerk', at_seat=ident)
            C.lamp('panel', 0, -0.06, 2.08, lm=420, k=3500, w=w * 0.9, d=0.04, aim=(0, -0.9, 1.1))
    A = At(K, -1.13, 0.96, 90); A.box('frame', -0.34, 0.0, 0.72, 0.34, 0.03, 2.12, black, 0.003); B.looking(A, 0, 1.42, 0.60, 1.32, 0.012, None, 0.02, mark=False); A.box('shelf', -0.34, -0.26, 0.74, 0.34, 0, 0.77, stone, 0.003); A.put('bt_pump', 0.12, -0.12, 0.77, solid=False, tint=TEAL[0]); K.put('chair_styling', -0.12, 1.0, h=262); K.mark('seat', -0.12, 1.0, 0.50, 270, sort='chair', role='client', at=[-0.12, 1.72], id='C0')
    L = At(K, XL, 0, 90); L.face('green', 0.6, 0.10, DEEP, H, -0.003, deep); L.pic('art2', 5.45, 2.2, 2.6, 1.5, -0.02); R = At(K, 0, DEEP); R.face('green', XL, 0.10, BL, H, -0.003, deep); [R.box('shelf', -4.7, -0.20, z - 0.028, BL - 0.04, 0, z, black, 0.001, 0) for z in (1.45, 1.80)]; [B.stock(K, (-4.65, DEEP - 0.19), 0, z, 3.6, STYLE + HAIR[:2], None, 0.05, (2, 4), (0.02, 0.08)) for z in (1.45, 1.80)]
    for i, x in enumerate((-4.12, -2.97, -1.82)): K.put('chair_wash', x, DEEP - 0.85, h=180); K.mark('seat', x, DEEP - 0.95, 0.46, 180, sort='chair', role='client', at=[round(x, 3), round(DEEP - 1.95, 3)], id='W%d' % i)
    K.put('plant_strelitzia', XL + 0.42, 0.66, h=60, s=0.85); K.put('trolley_salon', -1.42, 3.98, h=200); [K.lamp('spot', x, DEEP - 1.6, H - 0.1, lm=1000, k=3200, deg=56, soft=0.7, aim=(x, DEEP, 1.5)) for x in (-4.0, -2.9, -1.7)]; K.lamp('spot', XL + 1.5, 5.4, H - 0.1, lm=1100, k=3300, deg=60, soft=0.7, aim=(XL, 5.4, 2.0))


def overhead(K, f, white, **_):      # white lamps on tracks along the panes and before the shelves
    lens = K.glow('#fff0dc', 10.0); z = H - 0.12
    def rail(p, q, L): l = math.dist(p, q); P.track(K, p, q, z, [(math.dist(p, a) / l, b, k, deg) for a, b, k, deg in L], white, lens, 1500, 3400)
    rail((3.2, 4.9), (7.2, 4.9), [((x, 4.9), (x + 0.1, DEEP - 0.1, 1.45), 1.0, 46) for x in (3.9, 4.9, 5.9, 6.9)]); rail((-3.9, 1.15), (4.2, 1.15), [((x, 1.15), b, 0.9, 50) for x, b in ((-3.4, (-3.4, 2.3, 0.6)), (-2.2, (-2.3, 2.3, 0.6)), (-0.5, (-0.2, 1.0, 0.7)), (0.8, (0.9, 2.6, 0.7)), (2.1, (2.0, 3.2, 0.95)), (3.6, (4.1, 3.3, 0.85)))])
    rail((-0.7, 3.95), (2.2, 3.95), [((x, 3.95), (x, BF + 0.35, 1.4), 1.0, 46) for x in (-0.3, 0.7, 1.6)]); rail((5.2, 1.7), (6.9, 3.4), [((5.5, 2.0), (4.9, 2.6, 0.0), 0.8, 60), ((6.6, 3.1), (6.0, 4.7, 0.95), 0.9, 44)])
    [K.lamp('panel', x, y, H - 0.05, lm=950, k=3400, w=3.2, d=w) for x, y, w in ((-3.0, 3.5, 5.0), (0.6, 2.7, 3.8), (4.4, 3.7, 4.2))]; P.sprinkler(K, f, 3.3, 2.6, H); P.sprinkler(K, f, -2.9, 4.6, H); P.camera(K, f, 4.6, 1.6, H)


def ways(K):
    W_ = S.way(K); g = (5.96, 1.38); W_(g, (5.25, 2.10), (4.95, 2.65), (5.05, 3.55), (4.85, 4.35), (4.55, 5.75), (3.70, 5.70), (3.55, 4.55), (3.35, 3.60), (3.60, 2.55), (4.95, 2.65)); W_((5.05, 3.55), (5.10, 4.15), (4.85, 4.35)); W_(g, (6.12, 2.00), (6.45, 2.75), (6.62, 3.50), (6.78, 4.30), (6.72, 5.75), (5.60, 5.85), (4.55, 5.75))      # (round the table, round the two drums)
    W_((3.60, 2.55), (2.95, 2.35), (2.17, 2.12), (2.08, 1.66), (1.55, 1.46), (1.25, 1.42), (0.60, 1.60), (0.10, 1.95), (-0.30, 2.05), (-0.75, 2.10), (-1.05, 3.10), (-0.70, 4.25), (0.60, 4.45), (1.60, 4.50), (2.95, 4.60), (3.55, 4.55)); W_((-0.70, 4.25), (-1.35, 4.95), (-2.95, 5.00), (-4.35, 5.00), (-4.45, 3.2)); W_((-3.2, 1.05), (-2.0, 1.20), (-0.75, 2.10)); W_((2.17, 2.12), (2.23, 2.50)); K.mark('way', 0, 0, pts=[[3.55, 4.55], [2.75, 4.95], [2.85, 5.62]], staff=1); K.mark('way', 0, 0, pts=[[1.60, 4.50], [2.23, 4.05]], staff=1)
    for x, y, h in ((5.0, 5.75, 0), (0.7, 4.42, 0), (4.95, 2.75, 315)): K.mark('idle', x, y, 0, h, role='browse')
    K.mark('staff', 0, 0, 0, 0, top='#18181a', legs='#18181a')
