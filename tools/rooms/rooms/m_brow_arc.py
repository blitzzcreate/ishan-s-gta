# Brow Arc, Bellevue Square, level 1: a bright room between two windows framed in black and pale stone. Reddish oak floor, white walls, flat round lamps. Behind the door the white desk with the name in script, over it rows of small pictures, beside it black curtains; along the wall
# at the right a row of white places with lit mirrors and black chairs. In each window a tall poster with four black labels, black armchairs round a little black table; behind the right window a wall of white boards with two pots of grass, behind the left one shelves and a ficus.
import math
import parts as P, stores as S, beauty as B, dining as D, salons as Z
from parts import At
Q = S.store('brow_arc', 8.25); W, DEEP, H = 7.56, 8.25, 3.4; XM, YM = 2.95, 2.45      # where the wall with the mirrors stands, and the one of boards behind the right window
O = [[-W, 0], [W, 0], [W, YM], [XM, YM], [XM, DEEP], [-W, DEEP]]
ROOM = dict(w=2 * W, d=DEEP, h=H, front=dict({k: v for k, v in Q['front'].items() if k != 'sides'}, door=[-0.95, 0.95], filled=1), panes=[], seed=83, outline=O)
LAB = dict(face='mont', ink='#ffffff', back='#232326', space=0.04)
LOOKS = [dict(id='browarc', cap='#f7f5f1', trim='#c9a767', script=dict(text='Brow Arc', face='dancing', ink='#1c2a4a', back='#fbfaf7'), face1=dict(art='brow'), face2=dict(art='brow', turn=1, back='#e9b299'), lab1=dict(LAB, text='THREADING'), lab2=dict(LAB, text='FACE & BODY WAXING'), lab3=dict(LAB, text='HENNA'), lab4=dict(LAB, text='EYEBROW TINTING'), henna=dict(text='henna\ntattoos', face='dancing', ink='#7a2f1f', back='#f6e6d4'), wax=dict(text='waxing\nfor face\nand body', face='cormorant', ink='#8a3a4a', back='#fbeeee'), sheet=dict(text='brows 18\nlip 10\nfull face 45\nhenna 25', face='mont', ink='#2a2a2e', back='#d9ecf2'))]
PINK = ['#f29ab0', '#f7c6d0', '#ffffff', '#e8607e', '#fbe6e6', '#d9c3b0']


def build(K):
    m = dict(K=K, T=At(K), f=P.fixtures(K), floor=K.mat('wood_floor', tint='#d49465', rough=0.85), wall=K.mat('planks_white', tint='#f6f3ec'), plain=K.paint('#f4f1ea', 0.8), white=K.paint('#f8f7f3', 0.35), black=K.paint('#1b1b1d', 0.45), cloth=K.mat('velvet', tint='#26262a'), led=K.glow('#fff6e8', 5.0), dark=K.paint('#3a332c', 0.7))
    for part in (shell, places, desk, waiting, windows, overhead): part(**m)
    ways(K); B.brighter(K, 1.2, 60, 3800); P.wear(K, 0.10); P.tidy(K)
    K.cam('a', (0.0, 0.4, 1.6), (0.6, 7.0, 1.3), 18); K.cam('b', (-6.6, 1.0, 1.6), (1.6, 6.0, 1.2), 18); K.cam('c', (1.4, 7.0, 1.6), (-5.0, 2.0, 1.2), 18); K.cam('d', (2.0, 0.9, 1.6), (6.4, 2.4, 1.2), 20); K.cam('w', (0.0, -5.4, 1.6), (0.0, 4.0, 1.4), 22)


def shell(K, floor, wall, plain, white, **_): S.shell(K, O, floor, {1: plain, 2: wall, 3: plain, 4: plain, 5: plain, 'all': plain}, K.paint('#faf8f3', 0.9), [1, 2, 3, 4, 5], H, white, 0.12); B.lintel(K, O, [0], H, plain)


def places(K, white, black, led, cloth, **_):
    A = At(K, XM, 0, 270); [Z.place(K, A, -y, white, white, 0.80, 0.96, 1.10, id='B%d' % i, clerk=i in (0, 2), led=led, mark=i == 0) for i, y in enumerate((3.05, 4.40, 5.75, 7.05))]; A.box('cabinet', -7.75, -0.40, 0, -2.55, 0, 0.78, white, 0.004); K.block(XM - 0.40, 2.55, XM, 7.75, 0.86)
    R = At(K, 0, DEEP); P.curtain(R, 0.15, 2.5, 0.03, 2.75, cloth, 18, 0.05, b=-0.42); R.box('rail', 0.05, -0.44, 2.75, 2.6, -0.40, 2.78, black, 0.002); K.block(0.15, DEEP - 0.50, XM, DEEP, 2.7)


def desk(K, T, white, black, plain, dark, led, **_):      # the desk, the name on its front; behind it small pictures of brows and faces, only shapes and colors
    x0, x1, y0, y1, h = -2.6, -0.5, 5.75, 6.35, 1.04; T.box('desk', x0, y0, 0.06, x1, y1, h - 0.04, white, 0.006); T.box('toe', x0 + 0.05, y0 + 0.04, 0, x1 - 0.05, y1 - 0.04, 0.06, dark, 0); T.box('top', x0 - 0.03, y0 - 0.03, h - 0.04, x1 + 0.03, y1 + 0.03, h, white, 0.005); K.block(x0, y0, x1, y1, h); B.sign(At(K, (x0 + x1) / 2, y0), 'script', 0, 0.58, 1.5, 0.42, -0.002); B.till(K, -1.10, 6.08, h, 0, 0.72, 0.72); K.put('vase_flowers', -2.25, 6.05, h, solid=False)
    R = At(K, 0, DEEP); r = K.rnd; C = [K.paint(c, 0.6) for c in ('#d9a08a', '#a8432f', '#e8c8b0', '#7a3a2f', '#c98a7a', '#f0d9c8', '#5a3228', '#e29aa0')]
    for i in range(7):
        for j in range(5): R.box('tile', -2.95 + i * 0.42, -0.02, 1.25 + j * 0.36, -2.60 + i * 0.42, 0, 1.56 + j * 0.36, C[r.randrange(8)], 0.002)
    L = Z.cubes(At(K, -W, 0, 90), 3.1, 5.6, 0.45, 2.35, 3, 5, 0.30, white, plain); R1 = S.Rack(K, 'S0', 'shelf', -W + 0.34, 4.35, 270, 1.3, 2.4)
    for a0, a1, z in L: B.stock(K, (-W + 0.28, a0), 270, z, a1 - a0, [('jar_low', 0.25, PINK, 'Brow powder', 24), ('bt_drop', 0.25, PINK[:3], 'Brow serum', 38), ('box_up', 0.26, PINK, 'Brow kit', 32), ('tube_up', 0.26, PINK, 'Brow gel', 19)], R1, 0.05, (1, 2), (0.02, 0.08))
    R1.done(); B.line(K, -W + 0.22, 3.1, -W + 0.22, 5.6, 2.9, 900, 3700, aim=(-0.1, 0, -0.6))


def waiting(K, white, black, **_):      # black armchairs with round backs, little black tables on one leg
    def chair(A):      # its front toward -y
        n = 14; arc = [(0.26 * math.cos(math.pi * i / n) * 1.0, -0.02 + 0.25 * math.sin(math.pi * i / n)) for i in range(n + 1)]; [A.box('leg', a - 0.016, b - 0.016, 0, a + 0.016, b + 0.016, 0.40, black, 0.002, 2, (0, 0)) for a in (-0.22, 0.22) for b in (-0.21, 0.17)]; A.box('seat', -0.25, -0.25, 0.38, 0.25, 0.20, 0.47, black, 0.02)
        V = [(x * k, y * k, z) for z, k in ((0.62, 1.0), (0.78, 1.04), (0.78, 0.90), (0.62, 0.86)) for x, y in arc]; m = n + 1; A.mesh('back', V, [(j * m + i, j * m + i + 1, ((j + 1) % 4) * m + i + 1, ((j + 1) % 4) * m + i) for j in range(4) for i in range(n)] + [(3 * m, 2 * m, m, 0), (n, m + n, 2 * m + n, 3 * m + n)], black, smooth=True, sharp=60); [A.box('post', x - 0.012, y - 0.012, 0.44, x + 0.012, y + 0.012, 0.64, black, 0, 2, (0, 0)) for x, y in (arc[1], arc[4], arc[7], arc[10], arc[13])]
    P.own(K, 'chair_round', chair, solid=[[-0.27, -0.26, 0.27, 0.25, 0.8]]); P.own(K, 'table_leg', lambda A: (A.turn('foot', [[0.20, 0.0], [0.19, 0.02], [0.03, 0.05], [0.025, 0.40], [0.035, 0.55], [0.025, 0.70]], 0, 0, 0, black, 16), A.turn('disc', [[0.29, 0.70], [0.30, 0.715], [0.29, 0.73], [0.0, 0.73]], 0, 0, 0, black, 26)), solid=[[-0.24, -0.24, 0.24, 0.24, 0.73]])
    for n, (x, y, h) in enumerate(((-5.55, 1.45, 100), (-3.55, 1.50, 262), (3.55, 1.45, 95), (5.35, 1.45, 265))): K.put('chair_round', x, y, h=h); K.mark('seat', x, y, 0.47, h, sort='chair', role='client', at=[round(x, 3), round(y - 0.72 if n > 1 else y + 0.72, 3)], id='A%d' % n)
    for x, k in ((-4.55, 0), (4.45, 1)):
        K.put('table_leg', x, 1.48); A = At(K, x + 0.06, 1.44); A.box('stand', -0.09, 0, 0.73, 0.09, 0.012, 0.99, white, 0.001); B.sign(A, 'sheet', 0, 0.87, 0.165, 0.23, -0.002)
        if k: K.put('vase_flowers', x - 0.10, 1.55, 0.73, solid=False, s=0.7)
        else: K.put('magazine', x - 0.12, 1.56, 0.73, h=30, solid=False)
    K.put('plant_ficus', -6.55, 6.6, h=20, s=1.15); R = At(K, 0, YM); R.box('ledge', 4.2, -0.24, 1.42, 6.9, 0, 1.46, white, 0.002, 0); [K.put('plant_leaves', x, YM - 0.13, 1.46, h=h, s=0.62, solid=False) for x, h in ((4.75, 10), (5.55, 130))]; B.sign(R, 'henna', 4.6, 1.02, 0.62, 0.52, -0.012, 0, white, 0.01); B.sign(R, 'wax', 5.5, 1.00, 0.80, 0.58, -0.012, 0, white, 0.01); K.put('trolley_salon', 1.75, 7.35, h=250)


def windows(K, black, white, **_):      # tall posters that stand behind the panes
    for n, (x, s) in enumerate(((-6.45, 1), (6.45, -1))):
        A = At(K, x, 0.30); A.box('sheet', -0.62, 0, 0.42, 0.62, 0.02, 2.55, white, 0.001); [A.box('foot', a - 0.02, -0.12, 0, a + 0.02, 0.14, 0.42, white, 0.002) for a in (-0.45, 0.45)]; B.sign(A, 'face%d' % (n + 1), 0, 1.485, 1.22, 2.10, -0.002); [B.sign(A, 'lab%d' % (i + 1), s * 0.24, 1.42 - i * 0.24, 0.72, 0.18, -0.006) for i in range(4)]; K.block(x - 0.62, 0.18, x + 0.62, 0.44, 2.5)


def overhead(K, f, white, led, **_):
    P.own(K, 'disc_flat', lambda A: (A.turn('rim_', [[0.0, -0.018], [0.15, -0.018], [0.165, -0.010], [0.165, 0]], 0, 0, 0, white, 24), A.quad('lens', [(0.148 * math.cos(-math.tau * i / 20), 0.148 * math.sin(-math.tau * i / 20), -0.0186) for i in range(20)], K.glow('#fff8ee', 6.0)))); [(K.put('disc_flat', x, y, H, solid=False), K.lamp('panel', x, y, H - 0.03, lm=1050, k=3900, w=0.3, d=0.3)) for x, y in [*B.grid(-6.2, 1.4, 1.4, 6.9, 4, 4), (4.0, 1.35), (6.2, 1.35)]]; P.sprinkler(K, f, 0.6, 3.4, H); P.exit_sign(At(K, 0, DEEP), f, -4.6, 2.6)


def ways(K):
    W_ = S.way(K); W_((0, 0.0), (0, 1.4), (-0.3, 3.2), (-0.7, 4.6), (-1.1, 5.2)); W_((0, 1.4), (-2.2, 2.35), (-3.5, 2.45), (-5.4, 2.55), (-6.55, 3.1), (-6.55, 4.9), (-4.6, 5.2), (-3.2, 4.8), (-0.7, 4.6)); W_((0, 1.4), (1.2, 0.72), (3.5, 0.72), (5.3, 0.72)); W_((0, 1.4), (1.18, 2.30), (1.18, 3.65), (1.18, 5.0), (1.18, 6.3)); W_((-0.3, 3.2), (1.18, 3.65)); K.mark('way', 0, 0, pts=[[-3.2, 4.8], [-3.35, 6.8], [-1.1, 6.95]], staff=1)
    K.mark('idle', -6.5, 4.2, 0, 270, role='browse'); K.mark('staff', 0, 0, 0, 0, top='#1b1b1d', legs='#1b1b1d')
