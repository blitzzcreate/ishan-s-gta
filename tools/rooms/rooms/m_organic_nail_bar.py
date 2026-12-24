# Organic Nail Bar, Bellevue Square, level 2: a narrow room behind glass boxes. Gray boards on the floor, a pressed ceiling, at the back a wall of split wood in many grays and browns with the name in pale green script; on the left hundreds of little bottles of polish on lit shelves and a row of white tables
# with white office chairs, on the right the padded chairs with foot basins; behind the left pane a round white desk and gray cubes to wait on, behind the right one white open boxes with towels and bottles; bare branches with paper leaves hang over both.
import math
import parts as P, stores as S, beauty as B, dining as D, salons as Z
from parts import At
Q = S.store('organic_nail_bar'); PTS = Q['P']; W, DEEP, H, XL = 3.4, Q['d'], 3.5, PTS[3][0]
ROOM = dict(w=Q['w'], d=DEEP, h=H, front=dict(Q['front'], door=[-0.95, 0.95], filled=1), panes=[], seed=89, outline=PTS)
LOOKS = [dict(id='nailbar', cap='#f7f5f1', script=dict(text='Organic\nNail Bar', face='dancing', ink='#d8f0b4'), art1='leaves', bill=dict(on='petals', text='gel\nand every color\nyou can think of', face='cormorant', ink='#5a2438', rows=[1.5, 0.7, 0.7], h=0.34))]


def build(K):
    m = dict(K=K, T=At(K), f=P.fixtures(K), floor=K.mat('wood_floor', tint='#635f61', rough=0.9), wall=K.paint('#e4e1da', 0.8), gray=K.paint('#6f7075', 0.8), white=K.paint('#f6f5f2', 0.3, coat=0.2), steel=K.paint('#c9cbcc', 0.25, 1.0), old=[K.mat('wood_floor', tint=c) for c in ('#6d5a4c', '#8f7a68', '#4d423b', '#a8967f', '#7c6f66', '#5c4a40')], cube=K.mat('cloth', tint='#77787c'), led=K.glow('#fff4e4', 5.0), dark=K.paint('#3a3836', 0.7), tin=K.mat('tin_ceiling', tint='#d2d1cc'))
    for part in (shell, polish, tables, chairs, desk, window, overhead): part(**m)
    ways(K); B.brighter(K, 1.5, 60, 3800); P.wear(K, 0.10); P.tidy(K)
    K.cam('a', (0.0, 0.4, 1.6), (0.0, 9.0, 1.25), 19); K.cam('b', (0.9, 9.4, 1.6), (-1.6, 1.0, 1.2), 19); K.cam('c', (0.3, 3.0, 1.6), (-3.4, 5.4, 1.3), 22); K.cam('w', (0.0, -4.4, 1.6), (0.0, 5.0, 1.4), 24)


def shell(K, floor, wall, white, old, gray, tin, **_):
    S.shell(K, PTS, floor, wall, tin, Q['closed'], H, white, 0.12); B.lintel(K, PTS, Q['opened'], H, wall); R = At(K, 0, DEEP); P.planks(R, 'old', -3.4, 0.0, W - 0.01, H, -0.03, old, 0.09, (0.25, 0.9), look='front', seed=6, tones=(0.55, 1.0)); B.sign(R, 'script', 0.35, 2.35, 2.5, 1.05, -0.05, 1.6)
    R.box('cabinet', -0.9, -0.46, 0, 1.3, -0.031, 0.80, white, 0.004); [R.box('gap', -0.9 + i * 0.55 - 0.002, -0.4612, 0.08, -0.9 + i * 0.55 + 0.002, -0.46, 0.78, gray, 0) for i in (1, 2, 3)]; K.block(-0.9, DEEP - 0.47, 1.3, DEEP, 0.8); [K.put(n, x, DEEP - 0.24, 0.80, h=180, solid=False, tint=c) for n, x, c in (('candle_big', -0.62, '#f7f3ea'), ('bt_pump', 0.0, '#d8e8c8'), ('soap_foam', 0.95, '#f7f3ea'))]; K.put('plant_small_c', 0.5, DEEP - 0.24, 0.80, solid=False)


def polish(K, white, led, gray, wall, **_):
    n = Z.polish(K); A = At(K, -W, 0, 90); A.face('gray', 1.6, 0, 6.97, H, -0.003, gray)
    for c in (2.45, 4.15, 5.85):
        [A.box('side', c + s * 0.74 - 0.012, -0.13, 1.08, c + s * 0.74 + 0.012, 0, 2.36, white, 0.001, 2) for s in (-1, 1)]; A.box('head', c - 0.752, -0.13, 2.36, c + 0.752, 0, 2.40, white, 0.001, 0)
        for j in range(6): z = 1.12 + j * 0.20; A.box('board', c - 0.728, -0.12, z - 0.012, c + 0.728, 0, z, white, 0.001, 0); A.box('led', c - 0.70, -0.018, z - 0.018, c + 0.70, -0.008, z - 0.012, led, 0); [A.put(n, c - 0.56 + i * 0.28, -0.055, z, solid=False, s=0.93) for i in range(5)]
        A.lamp('panel', c, -0.16, 2.34, lm=420, k=3600, w=1.4, d=0.05, aim=(c, 0, 1.4))


def office(K, white, steel, dark):      # a white office chair: ribbed seat and back, bent arms, a star of five legs on wheels; its front toward -y
    def f(A):
        for i in range(5): t = math.tau * i / 5 + 0.3; c, s = math.cos(t), math.sin(t); A.pipe('leg', [(0, 0, 0.12), (0.27 * c, 0.27 * s, 0.065)], 0.013, steel, 5, 1); A.box('wheel', 0.27 * c - 0.018, 0.27 * s - 0.018, 0, 0.27 * c + 0.018, 0.27 * s + 0.018, 0.05, dark, 0.004)
        A.pipe('stem', [(0, 0, 0.10), (0, 0, 0.42)], 0.022, steel, 8, 1); n = 7; [A.box('rib', -0.23, -0.22 + i * 0.062, 0.42, 0.23, -0.16 + i * 0.062, 0.475, white, 0.010, 0) for i in range(n)]
        for i in range(7): z = 0.55 + i * 0.066; y = 0.235 + 0.02 * i / 6 + 0.012 * math.cos(i); A.box('rib', -0.22, y, z, 0.22, y + 0.035, z + 0.062, white, 0.010, 0)
        for s in (-1, 1): A.pipe('arm', [(s * 0.23, 0.20, 0.45), (s * 0.27, 0.22, 0.66), (s * 0.27, 0.0, 0.70), (s * 0.27, -0.17, 0.66), (s * 0.23, -0.14, 0.45)], 0.011, steel, 6, 3)
    return P.own(K, 'chair_office', f, solid=[[-0.27, -0.24, 0.27, 0.28, 0.9]])


YT = (3.70, 4.75, 5.80, 6.85)
def tables(K, white, steel, dark, **_):
    office(K, white, steel, dark)
    for i, y in enumerate(YT): K.put('table_nail', -W + 0.80, y, h=90); K.put('chair_office', -W + 1.36, y, h=270 + (8, -6, 12, -10)[i]); K.mark('seat', -W + 1.36, y, 0.48, 270, sort='chair', role='client', at=[round(-W + 1.95, 3), round(y + 0.35, 3)], id='N%d' % i); i % 2 == 0 and (K.mark('stand', -W + 0.24, y, 0, 90, role='clerk', at_seat='N%d' % i, counter=0.76))
    A = At(K, XL, 0, 90); A.pic('art1', 8.7, 1.7, 1.8, 1.2, -0.02); K.put('plant_big', XL + 0.6, 9.8, h=120); K.put('trolley_salon', -5.95, 8.45, h=100)
    for y in (7.85, 9.1): K.put('table_treat', -5.2, y, h=90)


YC = (3.05, 4.50, 5.95, 7.40)
def chairs(K, **_):
    for i, y in enumerate(YC): K.put('chair_pedicure', W - 0.72, y, h=270); K.mark('seat', W - 0.62, y, 0.57, 270, sort='sofa', role='client', at=[round(W - 1.35, 3), round(y + 0.70, 3)], id='P%d' % i); i % 2 and K.mark('stand', W - 1.78, y, 0, 90, role='clerk', at_seat='P%d' % i)


def desk(K, T, white, steel, dark, cube, **_):
    O = [(-0.62, 0.30), (-0.62, -0.12), (-0.45, -0.32), (-0.20, -0.42), (0.20, -0.42), (0.45, -0.32), (0.62, -0.12), (0.62, 0.30)]; x, y = -2.42, 1.72; A = At(K, x, y, 90); B.skin(A, 'toe', B.grow(O, -0.04), 0, 0.08, dark); B.skin(A, 'front', O, 0.08, 0.98, white, sharp=60); [B.skin(A, 'band', B.grow(O, 0.004), z, z + 0.03, steel, sharp=60) for z in (0.30, 0.62, 0.90)]; B.plate(A, 'top', B.grow(O, 0.03), 0.98, 1.02, steel); K.block(x - 0.45, y - 0.62, x + 0.30, y + 0.62, 1.02); B.till(K, x + 0.02, y, 1.02, 270, 0.76, 0.66)
    P.own(K, 'cube_gray', lambda A: (P.pillow(A, 'cube', -0.21, -0.21, 0.02, 0.21, 0.21, 0.43, cube, 0.025, (0.004, 0.004, 0.012), (3, 3, 2)), A.box('lid', -0.212, -0.212, 0.345, 0.212, 0.212, 0.352, dark, 0)), solid=[[-0.21, -0.21, 0.21, 0.21, 0.44]])
    for i, (x, y) in enumerate(((-2.95, 0.52), (-2.35, 0.48), (-1.70, 0.55))): K.put('cube_gray', x, y, h=(4, -6, 10)[i]); i == 2 and K.mark('seat', x, y, 0.44, 90, sort='bench', role='client', at=[round(x + 0.55, 3), round(y + 0.1, 3)])


def window(K, white, steel, gray, **_):      # white open boxes behind the right pane, a poster over them, branches with paper leaves
    A = At(K, 2.32, 0.92); L = Z.cubes(A, -0.68, 0.68, 0.06, 1.20, 3, 3, 0.36, white); r = K.rnd; G = [('towels', 1.0, None), ('bt_pump', 0.95, '#ffffff'), ('soap_foam', 0.95, '#cfe0b8'), ('jar_low', 0.95, '#f3e6da'), ('box_up', 0.9, '#e9d8c0'), ('bt_slim', 0.95, '#d8c4dc'), ('plant_small_a', 0.9, None), ('candle_big', 0.9, '#f4efe4'), ('bt_mist', 0.95, '#ffffff')]
    for i, (a0, a1, z) in enumerate(L): n, s, c = G[(i * 4 + 1) % 9]; A.put(n, (a0 + a1) / 2, -0.17, z, solid=False, s=s, **(dict(tint=c) if c else {}))
    A.put('vase_flowers', -0.42, -0.17, 1.21, solid=False); [A.put('card_stand', a, -0.20, 1.21, solid=False, h=180) for a in (0.02, 0.42)]; C = At(K, 2.32, 1.06); C.box('sheet', -0.62, 0, 1.55, 0.62, 0.012, 2.65, white, 0.001); B.sign(C, 'bill', 0, 2.10, 1.20, 1.06, -0.002); [C.pipe('wire', [(a, 0.006, 2.65), (a, 0.006, H)], 0.002, steel, 4, 1) for a in (-0.5, 0.5)]
    def twig(A):
        b, l = K.paint('#6f5a48', 0.9), K.paint('#e9dcc2', 0.8); A.pipe('twig', [(-0.75, 0.0, 0.0), (-0.3, 0.05, 0.07), (0.2, -0.02, 0.04), (0.75, 0.06, 0.14)], [0.014, 0.011, 0.007], b, 5, 2)
        for x, d, z in ((-0.5, 1, 0.03), (-0.2, -1, 0.07), (0.1, 1, 0.05), (0.35, -1, 0.07), (0.55, 1, 0.11)): A.pipe('twig', [(x, 0.02, z), (x + 0.12, 0.10 * d, z + 0.08), (x + 0.26, 0.16 * d, z + 0.20)], [0.007, 0.003], b, 4, 2)
        for i, (x, z, t) in enumerate(((-0.6, 0.26, 0.4), (-0.25, 0.44, 1.2), (0.05, 0.30, 2.1), (0.30, 0.50, 0.9), (0.62, 0.28, 2.6))): c, s = math.cos(t), math.sin(t); A.pipe('thread', [(x, 0, 0.05), (x, 0, -z)], 0.0012, l, 3, 1, caps=False); V = [(x + c * u, s * u, -z - v) for u, v in ((0, 0), (0.05, 0.02), (0.10, 0.01), (0.075, 0.07), (0.09, 0.12), (0.03, 0.11), (0, 0.18), (-0.03, 0.11), (-0.09, 0.12), (-0.075, 0.07), (-0.10, 0.01), (-0.05, 0.02))]; A.mesh('leaf', V, [tuple(range(12)), tuple(reversed(range(12)))], l)
    P.own(K, 'twig_leaves', twig); [K.put('twig_leaves', x, 0.62, 2.78, h=h, solid=False) for x, h in ((-2.25, 175), (2.20, 8))]


def overhead(K, f, white, **_):
    B.cans(K, B.grid(-2.5, 1.2, 2.5, 9.6, 4, 7), H, 620, 3700, 76, white, glow=12); [K.lamp('panel', 0, y, H - 0.04, lm=900, k=3800, w=5, d=3) for y in (2.5, 5.5, 8.7)]; [K.lamp('spot', x, DEEP - 1.4, H - 0.04, lm=1100, k=3400, deg=56, soft=0.7, aim=(x, DEEP, 1.9)) for x in (-2.0, 0.4, 2.4)]; [K.lamp('panel', -5.0, 8.7, H - 0.04, lm=700, k=3600, w=1.6, d=2.4)]; P.sprinkler(K, f, 0.3, 4.4, H); P.exit_sign(At(K, W, 0, 270), f, -9.7, 2.5)


def ways(K):
    W_ = S.way(K); W_((0, 0.0), (0, 1.1), (0, 2.5), (-0.55, 3.3), (-0.55, 4.6), (-0.55, 5.7), (-0.75, 7.0), (-0.35, 8.0), (-0.2, 9.1), (1.2, 9.1), (1.20, 8.0), (1.20, 6.6), (1.20, 5.1), (1.20, 3.7), (0, 2.5)); W_((0, 1.1), (-1.10, 0.8), (-1.30, 1.72), (0, 2.5)); W_((-0.35, 8.0), (-1.7, 8.55), (-2.35, 8.9)); K.mark('way', 0, 0, pts=[[-0.55, 3.3], [-1.55, 2.95], [-3.10, 2.95], [-3.16, 3.70], [-3.16, 5.80], [-3.10, 7.70], [-1.7, 8.55]], staff=1); K.mark('way', 0, 0, pts=[[-3.10, 2.95], [-3.06, 1.72]], staff=1); K.mark('idle', 0.9, 9.2, 0, 0, role='browse'); K.mark('staff', 0, 0, 0, 0, top='#2a2a2d', legs='#2a2a2d')
