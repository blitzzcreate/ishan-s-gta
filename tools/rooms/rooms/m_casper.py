# A store for beds in the mall, after its photograph: white terrazzo, a white ceiling with rows of white lamps, and little houses with gables in it. One, only a frame of pale mint, stands in the window on the left with a bed of oak; a yellow and a pink one follow along the wall, each with a curtain in its
# round doorway; a terracotta one at the end is open, with a bed in it to try. On the right a wall of oak with a gray disc as tall as a person, a table on a round felt foot, blue blocks, white shelves with pillows and boxes, and more beds. Small goods are put there by the page.
import math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent)); import larder as L, parts as P, stores as S
from parts import At
s, ROOM = L.store('casper', deep=18.6, h=4.1, seed=53, door=(0.6, 3.6))
LOOKS = [dict(id='own', suits=['casper'])]


def build(K):
    w, d, h = s['w'] / 2, K.d, K.h; f = P.fixtures(K); T = At(K)
    m = dict(K=K, T=T, f=f, w=w, d=d, h=h, r=K.rnd, floor=K.mat('terrazzo', tint='#efe9e0', rough=0.6), wall=K.paint('#f3efe7', 0.75), white=K.paint('#f7f5f0', 0.5), oak=K.mat('wood_oak', tint='#d29a5e'), mint=K.paint('#cfe3d8', 0.6), blue=K.paint('#1f3f8f', 0.55), pale=K.paint('#9db4d6', 0.6), yellow=K.paint('#d3a429', 0.7), pink=K.paint('#d98c86', 0.7), clay=K.paint('#c4703f', 0.7), felt=K.mat('wool', tint='#8f8f93'), gray=K.mat('linen', tint='#cfcbc4'), sheet=K.mat('cotton', tint='#efece6'), navy=K.mat('wool', tint='#4a4f63'), turf=K.mat('carpet', tint='#5f7a34', rough=1.2), lens=K.glow('#fff4e2', 12.0), yarn=K.mat('linen', tint='#f3cf78', two=1), rose=K.mat('linen', tint='#efc4bd', two=1), rust=K.mat('linen', tint='#dd9c74', two=1))
    m['bed'] = L.bed(K, 'cs_bed', 1.55, m['oak'], m['sheet'], m['sheet'], head=m['oak'], head_h=1.02, z=0.56, legs=m['oak'], flat=True, fold=m['navy']); m['plain'] = L.bed(K, 'cs_bed_b', 1.55, m['gray'], m['sheet'], m['sheet'], head=m['gray'], head_h=1.05, z=0.56, legs=m['oak'])
    for part in (shell, window, houses, middle, oakwall, beds, desk, lamps): part(**m)
    L.ways(K, [(2.1, 0), (1.9, 1.6), (0.75, 2.9), (0.95, 4.02), (-1.5, 4.02), (-1.5, 10.6), (1.35, 10.6), (1.35, 4.6), (0.95, 4.02)], [(-1.5, 10.6), (-1.35, 12.4), (-2.55, 13.4), (-2.0, 14.6)], [(1.35, 10.6), (1.35, 16.4)], staff=[(1.35, 16.4), (2.35, 16.75), (2.35, 18.2), (0.5, 18.2)])
    L.about(K, (1.5, 5.6, 270), (-1.2, 8.8, 270), (0.6, 11.2, 40)); K.mark('stand', 1.3, 9.9, 0, 200, role='clerk'); K.mark('staff', 0, 0, 0, 0, top='#1f3f8f', legs='#23252b'); P.tidy(K); P.wear(K, much=0.05)
    K.cam('a', (1.9, 0.35, 1.62), (-0.4, 9.0, 1.25), 17); K.cam('b', (1.6, 3.4, 1.62), (-3.6, 7.6, 1.3), 18); K.cam('c', (-1.6, 5.2, 1.62), (4.2, 9.4, 1.2), 18); K.cam('d', (0.4, 10.4, 1.62), (-2.2, 15.0, 1.2), 19); K.cam('e', (0.6, 9.4, 1.62), (-1.2, 0, 1.2), 17)


def shell(K, T, w, d, h, f, floor, wall, white, turf, pale, **_):
    L.shell(K, s, floor, {'all': wall, 2: pale}, white, skirt=white, skirt_h=0.12); L.back_door(At(K, 0, d), f, 3.6, white, white); T.box('mat', 0.75, 0.38, 0, 3.45, 1.90, 0.026, turf, 0.006); T.box('sill', 0.55, 0.0, 0, 3.65, 0.30, 0.006, K.mat('tile_white', tint='#22346b'), 0.002); [P.smoke(K, f, 0.4, y, h) for y in (4.0, 12.0)]; P.camera(K, f, 0.6, 0.7, h)


def gable(A, W, D_, H, R, wall, trim, door=None, cloth=None, t=0.09):      # a little house, the side with its gable toward whoever looks: W wide, D_ deep, H to the eaves, R to the ridge. door: (width, height) of a round doorway, cloth: a curtain in it. Without a door it is only a frame
    a = W / 2; l = math.hypot(a, R - H); ux, uz = a / l, (R - H) / l
    def slope(b0, b1, th, mat, over=0.10):      # both halves of the roof, th thick, from b0 to b1
        for q in (-1, 1): p = [(q * (a + over * ux), H - over * uz), (0, R), (0, R + th / ux), (q * (a + over * ux), H - over * uz + th / ux)]; A.prism('roof', 1, p if q < 0 else p[::-1], b0, b1, mat, 0.003)
    if door:
        r, z, n = door[0] / 2, door[1], 14; arch = [(r * math.cos(math.pi * i / n), z - r + r * math.sin(math.pi * i / n)) for i in range(n + 1)]; A.prism('front', 1, [(-a, 0), (-r, 0)] + arch[::-1] + [(r, 0), (a, 0), (a, H), (0, R), (-a, H)], 0, t, wall, 0.002)
        A.mold('ring', [(r, 0, 0)] + [(x, 0, q) for x, q in arch] + [(-r, 0, 0)], (0, -1, 0), [[-0.045, 0], [-0.045, 0.012], [0, 0.012], [0, -t]], trim); [A.box('side', x0, 0, 0, x0 + t, D_, H, wall, 0.002) for x0 in (-a, a - t)]; slope(-0.05, 0.08, 0.10, trim); slope(0.08, D_, 0.05, wall, 0.02)
        if cloth: P.curtain(A.at(0, 0.22), -r - 0.03, r + 0.03, 0.02, z + 0.02, cloth, folds=round(door[0] * 11), deep=0.06)
    else:
        for x0 in (-a, a - 0.13): [A.box('post', x0, y, 0, x0 + 0.13, y + 0.13, H, trim, 0.004) for y in (0, D_ - 0.13)]; A.box('eave', x0, 0.12, H - 0.13, x0 + 0.13, D_ - 0.12, H, trim, 0.004)
        slope(-0.02, 0.12, 0.13, trim); slope(D_ - 0.13, D_, 0.13, trim); A.box('ridge', -0.065, 0.10, R - 0.02, 0.065, D_ - 0.1, R + 0.11, trim, 0.004)


CLOUD = [(-1.0, 0), (1.0, 0), (1.08, 0.20), (0.92, 0.40), (0.66, 0.44), (0.52, 0.72), (0.18, 0.88), (-0.16, 0.76), (-0.32, 0.52), (-0.62, 0.56), (-0.88, 0.40), (-1.04, 0.18)]
def window(K, T, mint, blue, white, bed, **_):      # what one sees from the hall: a bed in the frame of a house, a wall of blue behind it, a lamp, a plant with holes in its leaves, clouds of cardboard along the pane
    A = At(K, -2.92, 0.36); gable(A, 2.95, 2.45, 2.28, 3.05, mint, mint); [K.block(-2.92 + p - 0.08, 0.36 + q, -2.92 + p + 0.08, 0.36 + q + 0.14, 3.0) for p in (-1.40, 1.40) for q in (0, 2.31)]
    T.box('wall', -4.38, 2.66, 0, -1.50, 2.74, 2.28, blue, 0.003); T.box('wall_in', -4.18, 2.645, 0.10, -1.70, 2.66, 2.12, white, 0.002); K.wall([(-4.4, 2.7), (-1.5, 2.7)], 0, 2.3); K.put(bed, -3.10, 1.68, h=90); K.mark('seat', -2.30, 1.66, 0.56, 90, sort='sofa', role='try', at=[-1.62, 1.72])
    K.put('table_side', -4.05, 0.66); K.put('table_lamp_globe', -4.05, 0.66, 0.552, solid=False); K.lamp('bulb', -4.05, 0.66, 0.98, lm=670, k=2700, r=0.07); K.put('plant_monstera', -1.12, 0.80, h=70, s=1.45, solid=False); K.block(-1.35, 0.55, -0.85, 1.05, 1.4)
    [T.prism('cloud', 1, [(x + q * u, v * q) for u, v in CLOUD], 0.245 + 0.004 * i, 0.262 + 0.004 * i, white, 0.003) for i, (x, q) in enumerate(((-4.0, 0.36), (-3.62, 0.26), (-2.6, 0.30), (-2.25, 0.40), (-1.95, 0.24)))]


def houses(K, w, yellow, pink, clay, white, yarn, rose, rust, plain, **_):
    A = At(K, -w + 2.25, 5.45, 90); gable(A, 2.6, 2.24, 2.15, 2.98, yellow, white, (1.25, 2.02), yarn); K.block(-w, 4.15, -w + 2.27, 6.75, 2.9); B = At(K, -w + 2.05, 8.15, 90); gable(B, 2.6, 2.04, 2.10, 2.90, pink, white, (0.95, 1.95), rose); K.block(-w, 6.85, -w + 2.07, 9.45, 2.9)
    # the open one, at the end on the left: one goes in and lies down
    C = At(K, -2.55, 13.9); gable(C, 3.9, 3.4, 2.2, 3.18, clay, white, (1.55, 2.1)); C.prism('rear', 1, [(-1.95, 0), (1.95, 0), (1.95, 2.2), (0, 3.18), (-1.95, 2.2)], 3.32, 3.40, clay, 0.002); [K.wall(p, 0, 3) for p in ([(-w, 13.94), (-3.35, 13.94)], [(-1.75, 13.94), (-0.6, 13.94), (-0.6, 17.3), (-w, 17.3)])]; P.curtain(C.at(-0.70, 0.24), -0.14, 0.12, 0.02, 2.0, rust, folds=5, deep=0.06)
    K.put(plain, -2.95, 16.1, h=180); K.mark('seat', -2.38, 15.9, 0.56, 90, sort='sofa', role='try', at=[-1.75, 15.9]); K.put('table_side', -1.62, 16.85, h=180); K.put('table_lamp_globe', -1.62, 16.85, 0.552, solid=False); K.lamp('bulb', -1.62, 16.85, 0.98, lm=770, k=2700, r=0.07); K.lamp('bulb', -2.4, 15.2, 2.35, lm=1330, k=3500, r=0.10)


def middle(K, T, oak, white, pale, **_):      # a slim table by the way in, blocks of oak and of pale blue, and white shelves to both sides, all for what is small
    t = P.own(K, 'cs_table', lambda A: (A.box('top', -0.75, -0.30, 0.86, 0.75, 0.30, 0.90, oak, 0.004, 0), [A.box('leg', x0, -0.30, 0, x0 + 0.06, 0.30, 0.86, white, 0.003, 2) for x0 in (-0.75, 0.69)]), solid=[[-0.75, -0.3, 0.75, 0.3, 0.9]]); K.put(t, -0.75, 3.35); L.top(At(K, -0.75, 3.35), 'G0', 1.5, 0.6, 0.90, 0.4, lot='small')
    b = P.own(K, 'cs_block', lambda A: A.box('block', -0.62, -0.36, 0, 0.62, 0.36, 0.56, oak, 0.006, 0), solid=[[-0.62, -0.36, 0.62, 0.36, 0.56]]); K.put(b, 0.05, 4.76); L.top(At(K, 0.05, 4.76), 'G1', 1.24, 0.72, 0.56, 0.6, lot='boxes')
    zs = [0.16, 0.60, 1.04, 1.48]; S.island(K, 'cs_shelves', 1.24, 1.92, zs, white, white, deep=0.30, top=white); K.put('cs_shelves', 0.05, 6.35)
    for q in (0, 1):
        A = At(K, 0.05, 6.35, 180 - 180 * q); L.rack(A, 'I%d' % q, 0, -0.34, 1.1, 1.24)
        for j, z in enumerate(zs): L.goods(A, 'I%d' % q, -0.56, 0.56, -0.28, z, 0.25, 0.38, 'pillows' if (j + q) % 2 else 'boxes')
    p = P.own(K, 'cs_plinth', lambda A: A.box('plinth', -0.26, -0.26, 0, 0.26, 0.26, 0.92, pale, 0.004), solid=[[-0.26, -0.26, 0.26, 0.26, 0.92]])
    for x in (-0.25, 0.36): K.put(p, x, 9.0); L.goods(At(K, x, 9.0), 'I2', -0.2, 0.2, -0.2, 0.921, 0.4, 0.4, 'small')
    L.rack(At(K, 0.05, 9.0), 'I2', 0, -0.30, 0.95, 1.1, 'table', (0, 0)); K.put('plant_snake', 0.05, 7.6, h=30)


def oakwall(K, w, oak, felt, white, h, **_):      # half as high as the room, with a disc of felt, and the table where one is asked how one sleeps
    A = At(K, w, 0, 270); A.box('wall', -10.9, -0.10, 0, -6.2, 0, 2.62, oak, 0.003); A.box('cap', -10.95, -0.14, 2.62, -6.15, 0, 2.70, white, 0.003); A.at(-8.55, -0.10, 180, 1.55).turn('disc', [[0.86, 0.0], [0.86, 0.045], [0.845, 0.055], [0.0, 0.055]], 0, 0, 0, felt, 48, 1)
    x, y = 2.55, 8.55; oval = [(0.78 * math.copysign(abs(math.cos(a)) ** 0.5, math.cos(a)), 0.46 * math.copysign(abs(math.sin(a)) ** 0.5, math.sin(a))) for a in (L.TAU * i / 36 for i in range(36))]; t = P.own(K, 'cs_round', lambda B: (B.prism('top', 2, oval, 0.70, 0.745, oak, 0.006), B.turn('foot', [[0.30, 0.0], [0.30, 0.70]], 0, 0, 0, felt, 28)), solid=[[-0.7, -0.42, 0.7, 0.42, 0.75]]); K.put(t, x, y, h=90)
    for q, hd in ((-0.98, 0), (0.98, 180)): K.put('stool_low', x, y + q, h=hd, s=0.72); K.mark('seat', x, y + q, 0.46, hd, sort='chair', at=[x - 0.65, y + q], plate=[x, y + q * 0.5])
    K.put('laptop', x + 0.05, y + 0.05, 0.746, h=270, solid=False); K.put('plant_small_b', x + 0.30, y - 0.42, 0.746, solid=False); L.light_over(K, 'pendant_globe', x - 0.1, y - 0.1, h, 0.55, lm=1460, k=3500); K.put('plant_rubber', w - 0.45, 5.7, h=300, s=0.95)


def beds(K, w, plain, bed, blue, pale, **_):      # three more along the wall on the right
    A = At(K, w, 0, 270)
    for i, y in enumerate((3.4, 12.9, 15.6)): L.lie(K, (plain, bed, plain)[i], w - 1.14, y, 270, 1.55, 0.56, by='r' if i else 'l'); A.box('field', -y - 1.12, -0.02, 0, -y + 1.12, 0, 2.3, (pale, blue, pale)[i], 0.003); K.put('table_side', w - 0.30, y + 1.10, h=270); K.put('table_lamp_globe', w - 0.30, y + 1.10, 0.552, solid=False); K.lamp('bulb', w - 0.32, y + 1.10, 0.98, lm=670, k=2700, r=0.07)


def desk(K, white, oak, pale, **_): S.desk(K, -0.3, 17.2, 1.9, 17.75, 0, white, oak, pale, tills=(0.5,), high=0.94); L.queue(K, 0.5, 16.7, 0, 1)


def lamps(K, h, d, w, white, lens, **_):
    aim = lambda x, y: (-w + 1.6, y, 1.5) if x < -1.5 else (w - 0.5, y, 1.2) if x > 1.5 else (x, y + 0.7, 0.9); L.heads(K, [(-1.95, 3.4, -1.95, 13.0), (0.15, 1.9, 0.15, d - 1.2), (2.35, 1.9, 2.35, d - 1.2)], h - 0.32, white, lens, aim, lm=2230, k=3500, deg=56, every=1.35, top=h); L.cans(K, [(-3.0, 1.2), (-3.0, 2.1), (-0.6, 0.9), (1.3, 0.9), (3.2, 0.9)], h, lm=2320, k=3500); K.lamp('panel', 0.4, 8.5, h - 0.4, lm=5670, k=3500, w=4.0, d=11.0)
