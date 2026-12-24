# SkinSpirit, Bellevue Square, level 2: a clinic for skin that looks like a good hotel. A long desk of gray veined marble over white boards, behind it a wall of moss green grass cloth with the name in silver, a pressed tin ceiling, glass tubes that hang over the desk,
# white cabinets with lit glass shelves, thick white pillars, white hydrangeas, pale chairs to wait in, a table to talk at, white doors to the treatment rooms; tall lit pictures look out through the panes.
import math
import parts as P, stores as S, beauty as B, dining as D, salons as Z
from parts import At
Q = S.store('skinspirit', 8.6); W, DEEP, H = 8.6, 8.6, 3.5
ROOM = dict(w=2 * W, d=DEEP, h=H, front=dict(Q['front'], door=[-1.5, 1.5], filled=1), panes=[], seed=101)
LOOKS = [dict(id='skinspirit', cap='#e9ebec', trim='#b9bcbf', brand=dict(text='SKINSPIRIT', face='josefinB', ink='#e6e8e4', space=0.10), art1='petals', art2='water', tall1=dict(on='petals', text='your best skin', face='cormorant', ink='#5a4a4a', h=0.05), tall2=dict(on='bloom', text='softer, brighter', face='cormorant', ink='#5a3a2a', h=0.05))]
CALM = ['#ffffff', '#e4ecf0', '#c3d3de', '#f3efe6', '#3a5a7a', '#dfe6d6']
CARE = [('bt_drop', 0.25, CALM, 'Vitamin C serum', 166), ('bt_pump', 0.25, CALM, 'Gentle cleanser', 44), ('box_up', 0.26, CALM, 'Retinol cream', 88), ('jar_low', 0.25, CALM, 'Repair cream', 130), ('tube_up', 0.26, CALM, 'Mineral sunscreen', 42)]


def build(K):
    m = dict(K=K, T=At(K), f=P.fixtures(K), floor=K.mat('wood_floor', tint='#b3a18c', rough=0.85), wall=K.paint('#eeebe3', 0.8), green=K.mat('linen', tint='#6b7440', size=0.8), white=K.paint('#f8f7f3', 0.35), marble=K.mat('marble_white', tint='#a8b4c2', rough=0.7), tin=K.mat('tin_ceiling', tint='#c9c8c2'), silver=K.paint('#cfd2d3', 0.2, 1.0), glass=K.paint('#e4eeec', 0.05, coat=0.8), led=K.glow('#fffaf0', 5.0), dark=K.paint('#3a3a3a', 0.7), seat=K.mat('wool', tint='#d9d4c8'))
    for part in (shell, desk, cabinets, waiting, windows, doors, overhead): part(**m)
    ways(K); B.brighter(K, 1.45, 55, 3600); P.wear(K, 0.08); P.tidy(K)
    K.cam('a', (1.2, 1.0, 1.6), (-3.0, 6.0, 1.45), 20); K.cam('b', (6.6, 1.4, 1.6), (-4.6, 7.0, 1.3), 18); K.cam('c', (-6.8, 2.0, 1.6), (3.0, 7.6, 1.3), 18); K.cam('w', (0.0, -4.0, 1.6), (0.0, 5.0, 1.4), 22)


def shell(K, floor, wall, tin, white, **_): B.hall(K, [[-W, 0], [W, 0], [W, DEEP], [-W, DEEP]], floor, wall, tin, white, 0.16, closed=[1, 2, 3], H=H); P.along(At(K, 0, DEEP), 'crown', -W, W, H - 0.10, P.CROWN, white); [B.column(K, x, 4.28, 0.72, 0.72, H, white) for x in (0.95, -5.70)]


YD, YB = 3.75, 6.25      # the front of the desk; the wall behind it, with the treatment rooms on its other side
def desk(K, T, marble, white, green, silver, dark, led, wall, **_):      # veined marble over narrow white boards, two big bunches of hydrangeas on it
    x0, x1, y0, y1, h = -4.95, 0.35, YD, YD + 0.78, 1.10; T.box('body', x0, y0 + 0.05, 0.08, x1, y1, h - 0.26, white, 0.003); P.beads(At(K, 0, y0 + 0.049), x0, x1, 0.12, h - 0.26, white, 0.085); P.beads(At(K, x1 + 0.001, 0, 90), y0 + 0.05, y1, 0.12, h - 0.26, white, 0.085); T.box('toe', x0 + 0.05, y0 + 0.10, 0, x1 - 0.05, y1 - 0.05, 0.08, dark, 0); T.box('slab', x0 - 0.05, y0 - 0.03, h - 0.26, x1 + 0.05, y0 + 0.10, h, marble, 0.004); T.box('slab_top', x0 - 0.05, y0 + 0.10, h - 0.04, x1 + 0.05, y0 + 0.40, h, marble, 0.004); T.box('work', x0, y0 + 0.40, h - 0.34, x1, y1 + 0.02, h - 0.30, white, 0.003); [T.box('slab_end', a, y0 + 0.10, h - 0.26, b, y1 + 0.02, h, marble, 0.004) for a, b in ((x0 - 0.05, x0), (x1, x1 + 0.05))]; K.block(x0 - 0.05, y0 - 0.03, x1 + 0.05, y1 + 0.02, h)
    for x in (-3.55, -1.15): B.till(K, x, y0 + 0.24, h, 0, 0.74, 1.02); K.put('chair_styling', x + 0.75, y1 + 0.40, h=170)
    for x, g in ((-2.45, 20), (-0.12, 200)): K.put('vase_hydrangea', x, y0 + 0.20, h, h=g, s=1.12, solid=False)
    Z.partition(K, -6.05, YB, 1.20, YB + 0.14, H, wall); R = At(K, 0, YB); R.box('cloth', -6.05, -0.02, 0.16, 0.25, 0, H - 0.02, green, 0.002); B.sign(R, 'brand', -3.7, 1.98, 2.9, 0.42, -0.024); V = [(-3.62 + 0.16 * math.sin(t * 1.0) * (1 - 0.1 * t), -0.035, 2.42 + 0.42 * t / 3.1) for t in [i * 6.2 / 14 for i in range(15)]]; R.pipe('mark', V, [0.012, 0.030, 0.034, 0.026, 0.010], silver, 8, 2)      # (a bent silver line, ours)
    R.box('drawers', -6.0, -0.42, 0, -2.9, -0.02, 0.74, white, 0.004); [R.box('gap', -6.0 + i * 0.775 - 0.002, -0.4212, 0.05, -6.0 + i * 0.775 + 0.002, -0.42, 0.72, dark, 0) for i in (1, 2, 3)]; K.block(-6.0, YB - 0.43, -2.9, YB, 0.75)
    tube = lambda A: (A.turn('in', [[0.055, 0.0], [0.055, 0.42]], 0, 0, 0, K.glow('#fff4e0', 2.2), 18), A.turn('rim_', [[0.060, 0.17], [0.061, 0.25]], 0, 0, 0, dark, 18), A.turn('cap', [[0.056, 0.42], [0.058, 0.44], [0.01, 0.46]], 0, 0, 0, silver, 18))
    for x in (-4.3, -2.9, -1.5, -0.1): P.pendant(K, 'lamp_tube', tube, x, y0 + 0.25, 1.98, H, silver, 0.004); K.lamp('bulb', x, y0 + 0.25, 2.18, lm=520, k=3300, r=0.09)


def cabinets(K, white, glass, led, dark, silver, wall, **_):
    zs = [0.70, 1.06, 1.40, 1.74, 2.06]; B.case(K, 'bay_clinic', 1.10, 2.38, zs, white, K.paint('#fdfcf8', 0.5), deep=0.30, side=0.04, thick=0.012, board=glass, base=dict(h=0.70, deep=0.42, mat=white, top=white, doors=2, toe=0.10, dark=dark, pull=silver), led=led); B.run(K, 'bay_clinic', (1.75, DEEP), 0, 4, 1.10, zs, lambda i, j: CARE, 0.30, 0.42, 'A', inner=0.055); B.run(K, 'bay_clinic', (-W, 2.6), 270, 3, 1.10, zs, lambda i, j: CARE, 0.30, 0.42, 'B', inner=0.055)
    for z, lm in ((2.33, 1700), (1.70, 600), (1.36, 500)): B.line(K, 1.75, DEEP - 0.24, 6.15, DEEP - 0.24, z, lm, 3700, aim=(0, 0.2, -0.7)); B.line(K, -W + 0.24, 2.6, -W + 0.24, 5.9, z, lm * 0.8, 3700, aim=(-0.2, 0, -0.7))


def waiting(K, white, silver, seat, **_):
    for x, y, h, p, q in ((3.45, 2.35, 100, 3.45, 3.25), (6.35, 2.45, 262, 6.75, 3.50), (4.9, 3.75, 180, 5.75, 4.15)): K.put('armchair', x, y, h=h); K.mark('seat', x, y, 0.44, h, sort='sofa', role='client', at=[p, q])
    K.put('coffee_table_marble', 4.9, 2.2); K.put('vase_flowers', 4.85, 2.25, 0.405, solid=False, s=0.9); K.put('rug_plain', 4.9, 2.4, 0.001, solid=False); K.put('plant_olive', 7.7, 1.1, h=30); At(K, W, 0, 270).pic('art1', -2.6, 1.8, 1.8, 1.2, -0.02)


def windows(K, white, silver, **_):      # tall lit pictures on slim stands behind the panes; at the left a round table with two chairs where one talks first
    for n, x in enumerate((-7.2, 7.2)): A = At(K, x, 0.42); A.box('foot', -0.42, -0.16, 0, 0.42, 0.16, 0.02, silver, 0.003); A.box('case', -0.56, -0.02, 0.10, 0.56, 0.05, 2.42, white, 0.004); B.sign(A, 'tall%d' % (n + 1), 0, 1.26, 1.04, 2.24, -0.0225, 1); K.block(x - 0.56, 0.26, x + 0.56, 0.58, 2.4)
    K.put('table_drum_white', -5.2, 2.15) if P.own(K, 'table_drum_white', lambda A: (B.skin(A, 'drum', B.ring(0.18, 24), 0, 0.70, white), B.plate(A, 'top', B.ring(0.42, 36), 0.70, 0.74, white, 0.005, True)), solid=[[-0.34, -0.34, 0.34, 0.34, 0.74]]) else None; K.put('mirror_table', -5.12, 2.22, 0.74, h=150, solid=False); K.put('test_face', -5.32, 2.05, 0.74, h=180, s=0.7, solid=False, tint='#f4f2ec')
    for i, (x, h) in enumerate(((-6.1, 95), (-4.3, 268))): K.put('armchair', x, 2.15, h=h); K.mark('seat', x, 2.15, 0.44, h, sort='sofa', role='client', at=[x, 3.05], id='T%d' % i)


def doors(K, f, white, silver, wall, **_): A = At(K, W, 0, 270); [(P.door(A, y - 0.45, y + 0.45, 2.15, white, silver, white), P.casing(A, y - 0.45, y + 0.45, 2.15, white)) for y in (-5.1, -7.0)]; R = At(K, 0, DEEP); P.door(R, 6.75, 7.65, 2.15, white, silver, white); P.casing(R, 6.75, 7.65, 2.15, white); P.exit_sign(R, f, 7.2, 2.5)


def overhead(K, f, white, **_): B.cans(K, B.grid(-7.2, 1.3, 7.2, 7.3, 7, 4), H, 800, 3500, 72, white, glow=12); [K.lamp('panel', x, 3.8, H - 0.05, lm=1100, k=3500, w=5, d=5) for x in (-5.4, 0, 5.4)]; [K.lamp('spot', x, YB - 1.4, H - 0.03, lm=1100, k=3300, deg=58, soft=0.7, aim=(x, YB, 1.9)) for x in (-5.0, -3.4, -1.4)]; P.sprinkler(K, f, 1.5, 3.4, H)


def ways(K):
    W_ = S.way(K); W_((0, 0.0), (0, 1.6), (-1.15, 2.9), (-3.55, 2.95), (-4.15, 3.25), (-6.4, 3.25), (-7.45, 3.6), (-7.5, 5.4), (-7.4, 7.2)); W_((0, 1.6), (1.80, 2.9), (1.95, 4.4), (2.0, 5.8), (2.4, 7.25), (3.9, 7.35), (5.5, 7.3), (7.2, 7.1), (7.45, 5.6), (6.6, 4.35), (5.75, 4.55), (3.9, 4.5), (2.75, 3.6), (1.80, 2.9)); W_((6.6, 4.35), (7.2, 3.6))
    K.mark('way', 0, 0, pts=[[2.0, 5.8], [0.95, 5.50], [-1.15, 5.48], [-3.55, 5.48]], staff=1); K.mark('idle', 3.6, 7.3, 0, 0, role='browse'); K.mark('stand', 2.1, 5.2, 0, 200, role='clerk'); K.mark('staff', 0, 0, 0, 0, top='#e9ecee', legs='#2f3a44')
