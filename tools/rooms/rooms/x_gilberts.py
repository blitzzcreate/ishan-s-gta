# A deli on an old main street, after a real one. High and sunny: walls yellow as yolk under an open ceiling of brown beams, black trusses and shimmering foil, a floor of black-gray concrete. Tall cream windows along the sidewalk with small red-topped tables before them;
# across from them the counter: thin upright slats of cherry, a long glass case, over it a beam with painted scrolls and black enamel lamps, blackboards written all over and the open kitchen behind. At the end wall a large framed G over two white garden chairs.
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent)); import parts as P, wares as W_, fronts as S
from parts import At

BAYS = [[-6.15, -4.85, 0.5, 2.85, 1, 1], [-4.65, -3.35, 0.5, 2.85, 1, 1], [-3.15, -1.85, 0.5, 2.85, 1, 1], [-1.65, -0.35, 0.5, 2.85, 1, 1], [-0.15, 1.15, 0.5, 2.85, 1, 1], [1.35, 2.65, 0.5, 2.85, 1, 1], [4.75, 6.05, 0.5, 2.85, 1, 1]]      # the windows: from, to, sill, head, panes side by side and one over the other; over each a small one
LIGHTS = (2.98, 3.7)      # sill and head of the small ones
DOOR = [3.2, 4.15]
T, XL, XR, HI = 0.28, -6.7, 6.9, 4.6      # how thick the front wall is; the shop from its left end to its right one, in the measures of the room; how high its story is
ROOM = dict(w=13.0, d=9.4, h=4.1, front=dict(glass=[-6.15, 6.05], sill=0.5, head=2.85, door=DOOR, hinge='r', wall=T, own=True, awn=1.75, at=dict(b='192567186', wall=0, s=7.0), cuts=[[0, round(7.0 + XL, 2), round(7.0 + XR, 2), HI]]), seed=73)
LOOKS = [dict(id='gilberts', suits=[], wood='#c08a52', seat='#6d2329', nameBack='#e3e0c8', nameInk='#1f1c18', letters=0, art1='bread', art2='photo_market', art3='olive', art4='photo_rome')]

YC, X0, X1, X2 = 4.55, -3.6, -1.35, 3.35      # the front of the counter; where the slats begin, where the glass case begins and where it ends
ZB = 2.72      # the underside of the beam over it

SIZES = dict(P.LAID, till=(0.34, 0.19, 0.23), card_reader=(0.07, 0.15, 0.04), tip_jar=(0.1, 0.1, 0.14), basket_wicker=(0.38, 0.29, 0.12), basket_wicker_b=(0.35, 0.25, 0.2), basket_bread=(0.22, 0.17, 0.09), ware_hat_flat=(0.3, 0.3, 0.12), stove_range=(0.9, 0.89, 1.06), griddle=(0.8, 0.7, 0.95), prep_table=(1.5, 0.7, 0.99), shelf_wall_steel=(1.4, 0.32, 0.83), pastry_loaf=(0.24, 0.23, 0.12), pastry_bagel=(0.11, 0.11, 0.035), napkin_dispenser=(0.12, 0.11, 0.19), salt_pepper_glass=(0.09, 0.04, 0.09), menu_stand=(0.12, 0.08, 0.2), extinguisher=(0.16, 0.19, 0.52), stool_wood=(0.41, 0.32, 0.77), sauce_hot=(0.05, 0.05, 0.16), tw_bowl_small=(0.14, 0.14, 0.045), pastry_cake=(0.25, 0.24, 0.08), pastry_cake_carrot=(0.23, 0.23, 0.1), fridge_glass=(0.9, 0.55, 0.88), straws=(0.1, 0.1, 0.25), plate_stack=(0.27, 0.27, 0.11), umbrella_stand=(0.22, 0.25, 0.88))


def build(K):
    w, d, h = K.w / 2, K.d, K.h; f = P.fixtures(K); oak = lambda c, **k: K.mat('wood_oak', tint=c, **k)
    m = dict(K=K, T=At(K), f=f, w=w, d=d, h=h, rnd=K.rnd, yolk=K.mat('plaster_smooth', tint='#f7ac24'), cream=K.paint('#ecebe0', 0.45, coat=0.2), floor=K.mat('concrete_floor', tint='#7a7570', rough=1.05), beam=oak('#b77c4a', rough=1.1, bump=1.3), slats=oak('#c08e63', coat=0.25), beech=oak('#d9a469', coat=0.3), wine=K.paint('#5a1f22', 0.4, coat=0.25), black=K.paint('#141416', 0.35, 0.5), steel=K.paint('#b9bbbd', 0.28, 1.0), chrome=K.paint('#d6d9dc', 0.1, 1.0), red=oak('#b3492d', coat=0.45, rough=0.7), dark=K.paint('#0e0d0d', 0.75), white=K.paint('#f2f0ea', 0.5), gold=K.paint('#9a7430', 0.34, 0.9), glass=K.glass('#eef6f3', 0.0), strip=K.glow('#fff2dc', 7), enamel=K.paint('#121213', 0.16, coat=0.7), inside=K.paint('#f3efe6', 0.4), tile=K.mat('tile_white'))
    P.ghosts(K, SIZES)
    for part in (shell, sky, counter, case, over, cook, end, tables, rack, overhead, street): part(**m)
    ways(K); P.wear(K, much=0.10); S.finish(K, [dict(a=[DOOR[1] - 0.14, 0], b=[DOOR[0] + 0.14, 0], z0=0.3, z1=2.05)]); P.tidy(K)
    K.cam('a', (3.05, 1.2, 1.5), (-3.4, 2.85, 1.55), 19); K.cam('b', (3.7, 0.6, 1.6), (-1.4, 5.4, 1.5), 18); K.cam('c', (-4.6, 0.75, 1.2), (3.2, 5.2, 1.6), 20); K.cam('d', (0.4, 3.2, 1.5), (1.4, 5.4, 1.1), 28); K.cam('e', (-1.0, 2.3, 1.5), (-6.4, 2.3, 1.5), 24); K.cam('f', (-2.4, 1.2, 1.6), (4.8, 7.4, 1.8), 19); K.cam('s', (0.0, -10.5, 1.7), (0.0, 0, 2.3), 24); K.cam('t', (6.2, -1.9, 1.6), (-3.0, -0.9, 1.95), 20)


def shell(K, T, w, d, h, yolk, cream, floor, dark, white, tile, black, **_):
    P.sheet(K, 'floor', -w, 0, w, d, 0, floor); G, L, R, A = At(K, 0, 0, 0), At(K, -w, 0, 90), At(K, w, 0, 270), At(K, 0, d); p, q = DOOR
    P.wall(G, 'front', -w, w, h, yolk, [(-q, -p, 0, 2.15), (-q, -p, *LIGHTS)] + [(-b, -a, s, e) for a, b, s, e, *_ in BAYS] + [(-b, -a, *LIGHTS) for a, b, *_ in BAYS], solid=False); L.face('left', 0, 0, d, h, 0, yolk); R.face('right', -d, 0, 0, h, 0, yolk); A.face('rear', -w, 0, w, 2.0, 0, tile); A.face('rear', -w, 2.0, w, h, 0, yolk)
    K.wall([(p, 0), (-w, 0), (-w, d), (w, d), (w, 0), (q, 0)]); [T.quad('joint', [(x0 - 0.004, y0, 0.0008), (x0 + 0.004, y0, 0.0008), (x1 + 0.004, y1, 0.0008), (x1 - 0.004, y1, 0.0008)], dark) for x0, y0, x1, y1 in [(q, 0.02, q + 4.4, 4.42) for q in (-6.4, -3.6, -0.8, 2.0)] + [(q, 0.02, q - 4.4, 4.42) for q in (-2.0, 0.8, 3.6, 6.4)]]; [q_.box('skirt', a, -0.014, 0, b, 0, 0.13, black, 0.003, 0) for q_, a, b in ((G, -w, -q), (G, -p, w), (L, 0, d), (R, -d, 0))]; T.box('mat', DOOR[0] - 0.15, 0.1, 0, DOOR[1] + 0.15, 1.05, 0.01, K.paint('#1b1a19', 0.95), 0.004)


YM = 4.15      # where the great beam lies: behind it joists and foil, before it, along the windows, black trusses under a dark roof


def sky(K, T, w, d, h, beam, black, gold, dark, **_):      # the open ceiling
    r = random.Random(9); n, m = 52, 26; V = [(-w + 2 * w * i / n, YM + (d - YM) * j / m, h - r.uniform(0.0, 0.07)) for j in range(m + 1) for i in range(n + 1)]; F = [q for j in range(m) for i in range(n) for a in [j * (n + 1) + i] for q in ((a, a + n + 1, a + n + 2), (a, a + n + 2, a + 1))]; T.mesh('foil', V, F, gold, tone=[r.uniform(0.3, 1.0) for _ in V])
    T.quad('deck', [(-w, 0, h), (-w, YM, h), (w, YM, h), (w, 0, h)], K.paint('#1a1613', 0.85, name='deck')); T.box('beam', -4.2, YM - 0.1, h - 0.72, w, YM + 0.1, h - 0.38, beam, 0.012, 0); T.box('strap', -4.12, YM - 0.11, h - 0.78, -3.98, YM + 0.11, h - 0.2, black, 0.004, 2)
    for i in range(13): x = -3.4 + i * 0.79; T.box('joist', x - 0.045, YM - 0.42, h - 0.38, x + 0.045, d, h - 0.12, beam, 0.006, 1, caps=(1, 0))
    for i in range(12):      # trusses of round bar between two chords, from the front to the beam
        x = -5.95 + i * 1.08; z0, z1 = h - 0.66, h - 0.12; [T.box('chord', x - 0.022, 0, z - 0.02, x + 0.022, YM + (0.0 if x > -3.7 else 1.6), z + 0.02, black, 0.002, 1) for z in (z0, z1)]; k = 8 if x > -3.7 else 11; s = (YM - 0.1 if x > -3.7 else YM + 1.5) / k
        for q in range(k): T.pipe('web', [(x, 0.05 + q * s, z0), (x, 0.05 + (q + 0.5) * s, z1), (x, 0.05 + (q + 1) * s, z0)], 0.0105, black, 5, 1)
    for y in (0.9, 2.3): T.box('bridge', -w, y - 0.02, h - 0.4, w, y + 0.02, h - 0.37, black, 0.002, 0)
    tin = K.paint('#a39d90', 0.5, 0.75, name='tin'); T.box('duct', -w, 0.32, 3.18, -5.35, 0.82, 3.62, tin, 0.012, 0); T.mesh('flare', [(-5.35, 0.32, 3.18), (-5.35, 0.82, 3.18), (-5.35, 0.82, 3.62), (-5.35, 0.32, 3.62), (-4.85, 0.17, 3.02), (-4.85, 0.97, 3.02), (-4.85, 0.97, 3.62), (-4.85, 0.17, 3.62)], [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], tin); T.quad('mouth', [(-4.86, 0.18, 3.03), (-4.86, 0.96, 3.03), (-4.86, 0.96, 3.61), (-4.86, 0.18, 3.61)], dark)


def tambour(A, a0, a1, c0, c1, mat, back, pitch=0.041):      # thin upright slats with a gap between them
    n = round((a1 - a0) / pitch); s = (a1 - a0) / n; A.face('dark', a0, c0, a1, c1, 0.0, back); [A.box('slat', a0 + (i + 0.2) * s, -0.024, c0, a0 + (i + 0.8) * s, 0, c1, mat, 0.003, 2, caps=(0, 0)) for i in range(n)]


def counter(K, T, slats, steel, chrome, black, dark, white, **_):      # first the order counter behind slats, turned a little toward the room
    F = At(K, 0, YC); A = At(K, X1, YC, 180 - 9); L = 2.3; z = 1.12
    tambour(A, -L, 0.0, 0.08, z - 0.05, slats, dark); A.box('toe', -L, 0.03, 0, 0, 0.06, 0.08, dark, 0); A.box('top', -L - 0.02, -0.05, z - 0.05, 0.03, 0.62, z, steel, 0.006); A.box('edge', -L - 0.025, -0.058, z - 0.055, 0.03, -0.045, z + 0.004, chrome, 0.002, 0); A.box('back', -L, 0.56, 0.08, 0, 0.6, z - 0.05, steel, 0.003); E = A.at(-L, 0.3, 270); tambour(E, -0.3, 0.3, 0.08, z - 0.05, slats, dark); A.block(-L - 0.02, -0.05, 0.03, 0.62, z)
    for a in (-L + 0.03, -0.03): A.box('post', a - 0.012, -0.03, z, a + 0.012, -0.006, z + 0.33, chrome, 0.002, 2)
    A.box('shelf', -L, -0.03, z + 0.32, 0, 0.27, z + 0.335, steel, 0.003, 0); [A.box('post', a - 0.012, 0.24, z, a + 0.012, 0.264, z + 0.33, chrome, 0.002, 2) for a in (-L + 0.03, -0.03)]
    for i, (a, s) in enumerate(((-1.75, 0.26), (-1.42, 0.24), (-1.12, 0.22))): B = A.at(a, 0.07 + i * 0.012, 180 + (6, -4, 8)[i], z + 0.336); B.quad('card', [(-s / 2, -0.03, 0.002), (s / 2, -0.03, 0.002), (s / 2, 0.03, s * 1.15), (-s / 2, 0.03, s * 1.15)], white); B.quad('card', [(-s / 2, 0.032, s * 1.15), (s / 2, 0.032, s * 1.15), (s / 2, -0.028, 0.002), (-s / 2, -0.028, 0.002)], white); [B.box('print', -s * 0.36, -0.0305 + 0.06 * q, s * 1.15 * q - 0.003, s * (0.36 if j % 3 else 0.12), -0.0315 + 0.06 * q, s * 1.15 * q + 0.004, K.paint('#4a4640', 0.8, name='print'), 0) for j, q in enumerate((0.86, 0.74, 0.62, 0.5, 0.38, 0.26, 0.14))]
    for n, a, b, c, hh in (('till', -0.42, 0.34, z, 176), ('card_reader', -0.72, 0.1, z, 190), ('tip_jar', -0.94, 0.12, z, 0), ('basket_bread', -2.0, 0.1, z + 0.336, 20), ('napkin_dispenser', -0.3, 0.1, z + 0.336, 180), ('straws', -2.18, 0.16, z + 0.336, 0), ('plate_stack', -1.6, 0.42, z, 0)): A.put(n, a, b, c, hh, solid=False)
    v, u = A.p(-0.75, -0.55), A.p(-0.75, 0.15); K.mark('order', v.x, v.y, z, 351, at=[round(u.x, 3), round(u.y, 3)]); q = A.p(-0.6, 1.1); K.mark('stand', q.x, q.y, 0, 171, role='cashier'); [K.mark('idle', x, y, 0, hh, role='queue', n=i) for i, (x, y, hh) in enumerate(((-1.0, 3.2, 330), (-0.3, 2.85, 300), (0.55, 2.75, 285)))]


def case(K, T, slats, steel, chrome, black, dark, glass, inside, strip, rnd, **_):      # the long glass case on the same slats: salads in bowls, meat, cakes
    F = At(K, 0, YC); a0, a1 = X1 + 0.02, X2; z0, z1, dp = 0.46, 1.24, 0.82; tambour(F, a0, a1, 0.08, z0 - 0.04, slats, dark); F.box('toe', a0, 0.03, 0, a1, 0.06, 0.08, dark, 0); F.box('bed', a0, -0.03, z0 - 0.04, a1, dp, z0, chrome, 0.006, 0); F.box('rear', a0, dp - 0.04, 0.05, a1, dp, z1, inside, 0.003, 0); F.box('top', a0, 0.27, z1 - 0.03, a1, dp + 0.02, z1, steel, 0.006, 0); F.block(a0, -0.04, a1, dp, z1)
    sl = lambda z: 0.0 + 0.27 * (z - z0) / (z1 - z0)      # the front glass leans back
    F.quad('pane', [(a0 + 0.02, 0.0, z0), (a1 - 0.02, 0.0, z0), (a1 - 0.02, 0.27, z1), (a0 + 0.02, 0.27, z1)], glass); [F.quad('pane', q if s > 0 else q[::-1], glass) for a, s in ((a0 + 0.012, 1), (a1 - 0.012, -1)) for q in [[(a, dp - 0.04, z0), (a, 0.0, z0), (a, 0.27, z1), (a, dp - 0.04, z1)]]]
    n = 4; [F.pipe('frame', [(a0 + 0.012 + (a1 - a0 - 0.024) * i / n, -0.004, z0), (a0 + 0.012 + (a1 - a0 - 0.024) * i / n, 0.266, z1)], 0.009, chrome, 6, 1) for i in range(n + 1)]; F.pipe('frame', [(a0, 0.266, z1), (a1, 0.266, z1)], 0.012, chrome, 8, 1)
    for z in (0.74, 1.0): F.box('shelf', a0 + 0.03, sl(z) + 0.03, z - 0.008, a1 - 0.03, dp - 0.05, z, K.paint('#dfeeea', 0.08, coat=0.5, name='shelf_glass'), 0.002, 0)
    F.box('tube', a0 + 0.05, 0.30, z1 - 0.045, a1 - 0.05, 0.325, z1 - 0.032, strip, 0); K.lamp('panel', (a0 + a1) / 2, YC + 0.34, z1 - 0.05, lm=850, k=3600, w=a1 - a0 - 0.2, d=0.05, aim=((a0 + a1) / 2, YC + 0.42, z0))
    salads = [K.paint(c, 0.5, coat=0.3, name='salad') for c in ('#d9c069', '#7a9a3e', '#e6dcc0', '#b8472e', '#c98a3a', '#5d7a34', '#efe4cc', '#8e3a4a')]
    for i in (0, 2, 3, 4, 6, 7, 8):      # bowls below: a heap in each
        x = a0 + 0.3 + i * (a1 - a0 - 0.6) / 8; F.turn('bowl', [[0.06, 0.0], [0.105, 0.012], [0.145, 0.075], [0.15, 0.085], [0.14, 0.078], [0.1, 0.02]], x, 0.42, z0 + 0.002, inside, 18); o = F.turn('heap', [[0.142, 0.06], [0.12, 0.09], [0.07, 0.118], [0.0, 0.126]], x, 0.42, z0, salads[i % 8], 14, smooth=20); K.tone(o, lambda X, Y, Z: 0.72 + 0.28 * math.sin(X * 95 + Y * 40) * math.sin(Y * 88 - X * 31))
    for n_, x, z, s in (('pastry_cake', a0 + 0.35, 0.74, 1), ('pastry_cake_carrot', a0 + 0.75, 0.74, 1), ('pastry_loaf', a0 + 1.2, 0.74, 1), ('pastry_loaf', a0 + 1.5, 0.74, 1), ('pastry_cake_carrot', a1 - 0.45, 0.74, 1)): F.put(n_, x, 0.46, z, rnd.uniform(0, 360), s, solid=False)
    [F.put('pastry_bagel', a0 + 1.95 + (i % 7) * 0.13, 0.36 + (i // 7) * 0.13, 0.742, rnd.uniform(0, 360), solid=False) for i in range(14)]
    for i, n_ in enumerate(('food_sandwich', 'food_bagel', 'food_sandwich', 'food_sandwich', 'food_bagel', 'food_sandwich', 'food_cheesecake')): F.put(n_, a0 + 0.36 + i * 0.6, 0.5, 1.0, 180 + rnd.uniform(-25, 25), 0.92, solid=False)      # what one can have at once on the upper shelf
    [F.put('food_salad', a0 + x, 0.44, z0 + 0.004, rnd.uniform(0, 360), 1.15, solid=False) for x in (0.81, 2.85)]
    # on top of it: a second till, bags to take things home in, a small slate with the dish of the day
    F.put('till', a1 - 0.62, 0.52, z1, 176, solid=False); F.put('card_reader', a1 - 0.98, 0.4, z1, 186, solid=False); [F.put(W_.name(K, 'bag'), a1 - 1.5 - i * 0.24, 0.62, z1, 180 + (6, -12)[i], solid=False) for i in range(2)]; F.put('basket_bread', a0 + 1.7, 0.5, z1, 24, 1.3, solid=False)
    B = F.at(a0 + 0.62, 0.42, 176, z1); tilt = lambda c, d=0.0: 0.09 * c / 0.32 - d; B.quad('slate', [(-0.2, 0.0, 0.004), (0.2, 0.0, 0.004), (0.2, tilt(0.32), 0.32), (-0.2, tilt(0.32), 0.32)], K.paint('#17191a', 0.8, name='slate')); B.quad('slate', [(0.2, 0.004, 0.004), (-0.2, 0.004, 0.004), (-0.2, tilt(0.32) + 0.004, 0.32), (0.2, tilt(0.32) + 0.004, 0.32)], black); chalk = [K.paint(c, 0.95, name='chalk') for c in ('#efe9da', '#e8b9c4', '#efe9da', '#bfe0c8', '#f0d98a')]
    for j, (c, l, r_, h_) in enumerate(((0.265, -0.13, 0.12, 0.022), (0.21, -0.16, 0.15, 0.026), (0.155, -0.12, 0.14, 0.026), (0.105, -0.15, 0.05, 0.018), (0.055, -0.03, 0.09, 0.024))):
        n = 9; [B.quad('chalk', [(l + (r_ - l) * i / n, tilt(c, 0.0015), c + h_ * (0.2 if i % 3 else 0.0)), (l + (r_ - l) * (i + 0.62) / n, tilt(c, 0.0015), c + h_ * (0.0 if i % 2 else 0.25)), (l + (r_ - l) * (i + 0.7) / n, tilt(c + h_, 0.0015), c + h_ * (1.0 if i % 2 else 0.75)), (l + (r_ - l) * (i + 0.1) / n, tilt(c + h_, 0.0015), c + h_ * (0.8 if i % 3 else 1.0))], chalk[j]) for i in range(n) if (i * 7 + j) % 5]
    q = F.p((a0 + a1) / 2 + 0.6, dp + 0.55); K.mark('stand', q.x, q.y, 0, 180, role='cook')


def scrolls(A, a0, a1, c0, c1, b, ink, line):      # our own running scroll: a wave of a stem, a curl in every bend, leaves on it
    H = c1 - c0; mid = (c0 + c1) / 2; step = H * 1.06; n = max(1, round((a1 - a0) / step)); step = (a1 - a0) / n
    def ribbon(pts, wide, m, d):
        V, F = [], []
        for i, (x, z) in enumerate(pts):
            x0, z0 = pts[max(0, i - 1)]; x1, z1 = pts[min(len(pts) - 1, i + 1)]; L = math.hypot(x1 - x0, z1 - z0) or 1; nx, nz = -(z1 - z0) / L, (x1 - x0) / L; q = wide * (0.35 + 0.65 * math.sin(math.pi * (i + 0.6) / (len(pts) + 0.2))); V += [(x + nx * q, b - d, z + nz * q), (x - nx * q, b - d, z - nz * q)]
        for i in range(len(pts) - 1): F.append((2 * i + 1, 2 * i + 3, 2 * i + 2, 2 * i))
        A.mesh('scroll', V, F, m)
    for i in range(n):
        s = 1 if i % 2 else -1; x = a0 + (i + 0.5) * step
        for m, k, d in ((line, 1.45, 0.001), (ink, 1.0, 0.002)):
            ribbon([(x - step / 2 + step * t / 8, mid + s * H * 0.36 * math.sin(math.pi * t / 8)) for t in range(9)], H * 0.06 * k, m, d); ribbon([(x + (H * 0.30 - H * 0.034 * t) * math.cos(-0.4 + t * 0.62) * s, mid - s * H * 0.07 + (H * 0.30 - H * 0.034 * t) * math.sin(-0.4 + t * 0.62)) for t in range(9)], H * 0.066 * k, m, d + 0.0005)
            for q, u, turn, long in ((-0.34, 0.30, 0.9, 1.3), (0.33, 0.28, -0.7, 1.3), (0.02, -0.37, 1.6, 0.9), (-0.17, -0.27, 2.4, 1.1), (0.20, -0.30, 0.6, 1.1), (0.0, 0.08, 1.1, 0.8), (-0.45, -0.12, 0.2, 0.9)): cx, cz = x + q * step, mid + s * H * u; ribbon([(cx + math.cos(turn + 0.18 * t) * t * H * 0.045 * long, cz + s * math.sin(turn + 0.18 * t) * t * H * 0.045 * long) for t in range(-2, 3)], H * 0.07 * k, m, d + 0.001)


def over(K, T, w, yolk, white, black, enamel, gold, d, **_):      # the beam over the counter with its scrolls, the wall it ends in, the blackboards
    y0, y1 = YC - 0.28, YC + 0.3; z1 = ZB + 0.52; T.box('beam', X0 - 0.35, y0, ZB, w, y1, z1, yolk, 0.004); F = At(K, 0, y0); F.box('band', X0 - 0.3, -0.012, ZB + 0.07, w, 0, z1 - 0.03, white, 0.002, 0); scrolls(F, X0 - 0.25, w - 0.05, ZB + 0.1, z1 - 0.06, -0.012, K.paint('#c38a2c', 0.5, name='scroll'), K.paint('#3a2a14', 0.6, name='scroll_line'))
    T.box('pier', X0 - 0.55, y0 - 0.25, 0, X0 - 0.33, y1 + 0.35, K.h - 0.72, yolk, 0.006, 1); T.box('foot', X0 - 0.555, y0 - 0.255, 0, X0 - 0.325, y1 + 0.355, 0.13, black, 0.004, 2); T.block(X0 - 0.55, y0 - 0.15, X0 - 0.33, y1 + 0.35, 3)
    shade = lambda A: (A.turn('shade', [[0.165, 0.0], [0.17, 0.006], [0.15, 0.045], [0.10, 0.085], [0.055, 0.115], [0.05, 0.17], [0.03, 0.19], [0.022, 0.24]], 0, 0, 0, enamel, 28), A.turn('in', [[0.165, 0.0], [0.146, 0.043], [0.096, 0.082], [0.0, 0.11]][::-1], 0, 0, 0, white, 28), A.turn('bulb', [[0.0, 0.0], [0.03, 0.012], [0.038, 0.04], [0.026, 0.075], [0.014, 0.1]], 0, 0, 0, K.glow('#ffe9c4', 11), 12))
    for x in (-3.0, -1.7, -0.4, 0.9, 2.2, 3.4): y = YC - 0.05; P.own(K, 'gil_lamp', lambda A: (shade(A), A.pipe('rod', [(0, 0, 0.2), (0, 0, 0.62)], 0.006, black, 6, 1), A.turn('rose', [[0.0, 0.62], [0.05, 0.62], [0.12, 0.64], [0.125, 0.645], [0.0, 0.645]], 0, 0, 0, black, 20))); K.put('gil_lamp', x, y, ZB - 0.645, solid=False); K.lamp('spot', x, y, ZB - 0.6, lm=1000, k=3000, deg=130, soft=0.6, r=0.05)
    B = At(K, 0, d); [P.board(B, 'board', x, 3.05, 1.3, 1.45, black, frame=0.03, deep=0.03, rough=0.75) for x in (-0.6, 0.85, 2.3, 3.75)]; P.board(B, 'name', -2.75, 3.1, 2.1, 0.5, black, frame=0.03, deep=0.03); P.board(B, 'art2', -4.75, 2.85, 1.3, 0.95, black, frame=0.035)


def cook(K, T, w, d, steel, chrome, black, tile, white, rnd, **_):      # the open kitchen under the blackboards
    for n, x in (('griddle', -0.2), ('stove_range', 0.8), ('prep_table', 2.2), ('fridge_glass', 3.6), ('prep_table', -1.6)): K.put(n, x, d - 0.42, h=180)
    B = At(K, 0, d); [B.put('shelf_wall_steel', x, 0, 1.35, 180, solid=False) for x in (-1.6, 2.35)]; T.box('hood', -0.75, d - 0.95, 1.9, 1.35, d, 2.12, steel, 0.008, 0); K.lamp('panel', 0.3, d - 0.5, 1.88, lm=1500, k=3800, w=1.6, d=0.25); K.mark('stand', 0.4, d - 1.25, 0, 0, role='cook'); K.mark('steam', 0.9, d - 0.45, 1.25)
    y = YC + 2.35; T.box('table', -1.2, y - 0.35, 0.86, 2.6, y + 0.35, 0.9, steel, 0.005, 0); [T.box('leg', x - 0.02, y + q - 0.02, 0, x + 0.02, y + q + 0.02, 0.86, chrome, 0.003, 2) for x in (-1.12, 0.7, 2.52) for q in (-0.28, 0.28)]; T.block(-1.2, y - 0.35, 2.6, y + 0.35, 0.9)
    for n, x, q, hh in (('pastry_loaf', -0.9, 0.1, 20), ('pastry_loaf', -0.6, 0.12, 60), ('cutting_board', 0.0, -0.05, 176), ('containers', 0.75, 0.1, 180), ('plate_stack', 1.35, 0.1, 0), ('plate_stack', 1.7, 0.08, 0), ('basket_wicker_b', 2.25, 0.05, 90)): K.put(n, x, y + q, 0.9, h=hh, solid=False)
    # a rack of wire to the left, full of bags, jars and bread
    P.rack(At(K, -3.0, d - 0.02), chrome, 1.4, 0.46, 1.9); [K.put(n, x, d - 0.27, z, h=rnd.uniform(160, 200), solid=False) for n, x, z in ((W_.name(K, 'can'), -3.5, 0.18), (W_.name(K, 'can'), -3.3, 0.18), (W_.name(K, 'can'), -3.1, 0.18), ('containers', -2.7, 0.18), ('basket_wicker', -3.4, 0.72), ('basket_wicker_b', -2.9, 0.72), (W_.name(K, 'jar_b'), -2.5, 0.72), (W_.name(K, 'jar'), -3.55, 1.25), (W_.name(K, 'jar_b'), -3.38, 1.25), (W_.name(K, 'jar'), -3.2, 1.25), ('pastry_loaf', -2.8, 1.25), ('pastry_loaf', -2.5, 1.25), ('basket_wicker', -3.1, 1.76))]


def beech_chair(A, beech, wine):      # a plain chair of bent beech: a round seat covered in dark red, two hoops for legs, three curved slats between the posts of the back
    A.turn('seat', [[0.0, 0.415], [0.196, 0.415], [0.206, 0.425], [0.206, 0.44]], 0, -0.01, 0, beech, 22); A.turn('pad', [[0.194, 0.438], [0.199, 0.452], [0.188, 0.468], [0.12, 0.478], [0.0, 0.48]], 0, -0.01, 0, wine, 22, smooth=60)
    for s in (-1, 1): A.pipe('leg', [(s * 0.135, -0.14, 0.43), (s * 0.165, -0.19, 0.2), (s * 0.18, -0.215, 0.0)], 0.0145, beech, 8, 2); A.pipe('post', [(s * 0.2, 0.25, 0.0), (s * 0.182, 0.19, 0.25), (s * 0.176, 0.165, 0.44), (s * 0.178, 0.2, 0.66), (s * 0.172, 0.255, 0.86)], 0.0145, beech, 8, 2)
    A.pipe('hoop', [(0.158 * math.cos(t), -0.01 + 0.158 * math.sin(t), 0.225) for t in [math.pi * 2 * i / 20 for i in range(20)]], 0.0085, beech, 6, 1, cyclic=True)
    for z, y, hh in ((0.56, 0.182, 0.045), (0.685, 0.206, 0.045), (0.815, 0.24, 0.062)):      # (a slat: hollow toward the back that leans on it)
        n = 6; V = [(-0.176 + 0.352 * i / n, y + t + 0.03 * (1 - (2 * i / n - 1) ** 2), z + q) for i in range(n + 1) for t, q in ((-0.007, -hh / 2), (0.007, -hh / 2), (0.007, hh / 2), (-0.007, hh / 2))]; A.mesh('slat', V, [(4 * i + k, 4 * i + (k + 1) % 4, 4 * i + 4 + (k + 1) % 4, 4 * i + 4 + k) for i in range(n) for k in range(4)], beech, smooth=True, sharp=50)


def beech_of(K, beech, wine): return P.own(K, 'gil_chair', lambda A: beech_chair(A, beech, wine), seat=dict(x=0, y=-0.02, z=0.47, h=180), solid=[[-0.21, -0.23, 0.21, 0.28, 0.88]])


def garden_chair(A, white):      # a white slatted garden chair, low and leaning back
    for i in range(7): y = -0.36 + i * 0.075; z = 0.37 - i * 0.024; A.box('seat', -0.26, y, z - 0.02, 0.26, y + 0.066, z, white, 0.005, 0)
    for i in range(7):      # the fan of the back
        x = (i - 3) * 0.082; top = 0.98 - 0.022 * (i - 3) ** 2; c = 0.011 * (i - 3); lean = lambda z: 0.13 + (z - 0.22) * 0.36; V = [(x + s * 0.034 + c * (z - 0.22) * 2.2, lean(z) + t, z) for z in (0.22, top - 0.03, top) for s, t in ((-1 if z < top else -0.45, 0), (1 if z < top else 0.45, 0), (1 if z < top else 0.45, 0.02), (-1 if z < top else -0.45, 0.02))]; A.mesh('slat', V, [(4 * j + k, 4 * j + (k + 1) % 4, 4 * j + 4 + (k + 1) % 4, 4 * j + 4 + k) for j in (0, 1) for k in range(4)] + [(8, 9, 10, 11)], white)
    for s in (-1, 1): A.box('arm', s * 0.27, -0.42, 0.53, s * 0.40, 0.32, 0.555, white, 0.008, 1); A.box('leg', s * 0.27, -0.38, 0, s * 0.31, -0.29, 0.53, white, 0.005, 2); A.prism('side', 0, [(-0.38, 0.27), (-0.38, 0.37), (0.42, 0.10), (0.42, 0.0), (0.30, 0.0)], min(s * 0.24, s * 0.27), max(s * 0.24, s * 0.27), white, 0.004)
    A.box('rail', -0.27, 0.27, 0.42, 0.27, 0.295, 0.5, white, 0.004, 0)


def end(K, T, w, white, black, gold, red, slats, **_):      # the end wall: the big G, two garden chairs, a high table in the niche
    L = At(K, -w, 0, 90); y, z, s = 1.95, 2.02, 0.78; L.box('panel', y - s, -0.03, z - s, y + s, 0, z + s, white, 0.003, 0); [L.box('frame', *q, black, 0.003) for q in ((y - s - 0.03, -0.045, z - s - 0.03, y + s + 0.03, 0, z - s), (y - s - 0.03, -0.045, z + s, y + s + 0.03, 0, z + s + 0.03), (y - s - 0.03, -0.045, z - s, y - s, 0, z + s), (y + s, -0.045, z - s, y + s + 0.03, 0, z + s))]
    def g(k, b, m):      # a plain big G with thick and thin, our own
        V, F = [], []; n = 26
        for i in range(n + 1): t = math.radians(48 + 292 * i / n); th = 0.05 + 0.085 * abs(math.cos(t)) ** 1.5 + k; r = 0.44; V += [(y - 0.06 + (r + k) * math.cos(t), b, z + (r + k) * 1.05 * math.sin(t)), (y - 0.06 + (r - th) * math.cos(t), b, z + (r - th * 0.7) * 1.05 * math.sin(t))]
        F += [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(n)]; L.mesh('letter', V, F, m); L.quad('letter', [(y + 0.18 - k, b, z - 0.42 - k), (y + 0.32 + k, b, z - 0.36 - k), (y + 0.32 + k, b, z - 0.02 + k), (y + 0.18 - k, b, z - 0.02 + k)], m); L.quad('letter', [(y + 0.07 - k, b, z - 0.045 - k), (y + 0.43 + k, b, z - 0.045 - k), (y + 0.43 + k, b, z - 0.005 + k), (y + 0.07 - k, b, z - 0.005 + k)], m)
    g(0.014, -0.0315, black); g(0.0, -0.033, gold); stem = K.paint('#5a4632', 0.7, name='twig'); L.pipe('twig', [(y + 0.56, -0.034, z - 0.7), (y + 0.6, -0.034, z - 0.2), (y + 0.55, -0.034, z + 0.3), (y + 0.62, -0.034, z + 0.66)], 0.006, stem, 5, 3)
    for i in range(9): c = z - 0.55 + i * 0.13; sgn = 1 if i % 2 else -1; L.mesh('leaf', [(y + 0.58, -0.036, c), (y + 0.58 + sgn * 0.05, -0.036, c + 0.06), (y + 0.58 + sgn * 0.09, -0.036, c + 0.16), (y + 0.58 + sgn * 0.02, -0.036, c + 0.09)], [(0, 1, 2, 3) if sgn > 0 else (3, 2, 1, 0)], stem)
    ch = P.own(K, 'garden_chair', lambda A: garden_chair(A, white), solid=[[-0.4, -0.42, 0.4, 0.45, 0.98]], seat=dict(x=0, y=0.02, z=0.33, h=180))
    for i, (yy, hh) in enumerate(((1.45, 84), (2.42, 97))): P.seat(K, ch, -w + 0.56, yy, hh, None, None, [-w + 1.5, yy], 'sofa', 0.33, (0.02, 3))
    y = 3.75; x = -w + 0.95; T.box('high', x - 0.36, y - 0.36, 1.02, x + 0.36, y + 0.36, 1.06, red, 0.008, 0); T.pipe('post', [(x, y, 0.01), (x, y, 1.02)], 0.035, black, 12, 1); T.turn('foot', [[0.26, 0.0], [0.26, 0.012], [0.05, 0.03]], x, y, 0, black, 20); T.block(x - 0.36, y - 0.36, x + 0.36, y + 0.36, 1.06); K.mark('table', x, y, 1.06, 0, id='h1', w=0.72, d=0.72); [P.seat(K, 'stool_wood', x + a, y + b, hh, 'h1', [x + a * 0.35, y + b * 0.35], at, 'stool', 0.75, (0.02, 6)) for a, b, hh, at in ((0.62, 0.0, 270, None), (0.0, 0.62, 180, [x + 0.62, y + 0.75]))]; P.scatter(K, x, y, 1.06, [('napkin_dispenser', -0.2, 0.05, 90), ('salt_pepper_glass', -0.05, -0.18, 10)])


def tables(K, T, w, red, black, beech, wine, **_):      # small tables with worn red tops along the windows, two larger ones in the room
    ch = beech_of(K, beech, wine); leg = K.mat('wood_oak', tint='#8a3f26'); top = lambda n, a, b: P.own(K, n, lambda A: (A.box('top', -a, -b, 0.715, a, b, 0.75, red, 0.006, 0), A.box('apron', -a + 0.06, -b + 0.06, 0.62, a - 0.06, b - 0.06, 0.715, leg, 0.004, 0), [A.prism('leg', 0, [(q * (b - 0.05) - 0.026, 0.66), (q * (b - 0.05) + 0.026, 0.66), (q * (b - 0.05) + 0.017, 0), (q * (b - 0.05) - 0.017, 0)], s * (a - 0.05) - 0.024, s * (a - 0.05) + 0.024, leg, 0.004, 2) for s in (-1, 1) for q in (-1, 1)]), solid=[[-a, -b, a, b, 0.75]]); two, four = top('gil_two', 0.36, 0.36), top('gil_four', 0.6, 0.38)
    for i, x in enumerate((-4.35, -2.45, -0.55, 5.4)):
        t = 'w%d' % (i + 1); y = 0.68; K.put(two, x, y, h=0); K.mark('table', x, y, 0.75, 0, id=t, w=0.72, d=0.72); [P.seat(K, ch, x + s * 0.6, y, 270 if s > 0 else 90, t, [x + s * 0.19, y], [x + s * 0.62, y + 0.62], loose=(0.035, 9)) for s in (-1, 1)]; P.scatter(K, x, y, 0.75, [('napkin_dispenser', 0.02, -0.22, 180), ('salt_pepper_glass', 0.16, -0.2, 30)])
    for i, (x, y) in enumerate(((-3.15, 2.92), (5.35, 2.72), (5.3, 4.74))):
        t = 'm%d' % (i + 1); K.put(four, x, y, h=0); K.mark('table', x, y, 0.75, 0, id=t, w=1.2, d=0.76); P.scatter(K, x, y, 0.75, [('napkin_dispenser', 0.05, 0.02, 90), ('salt_pepper_glass', -0.12, 0.04, 70), ('sauce_hot', -0.05, -0.08)])
        for s in (-1, 1): [P.seat(K, ch, x + q, y + s * 0.62, 180 if s > 0 else 0, t, [x + q, y + s * 0.19], [x + (-0.95 if q < 0 or i else 0.95), y + s * 0.62], loose=(0.03, 7)) for q in (-0.29, 0.29)]
    K.put('used_plate', -2.36, 0.78, 0.75, h=50, solid=False); K.put('used_cup', -2.1, 0.6, 0.75, h=120, solid=False); W_.put(K, 'newspaper', 5.05, 2.78, 0.751, 176); W_.put(K, 'cup', -0.42, 0.74, 0.75, 200)


def rack(K, w, black, rnd, **_):      # by the window near the door: a black wire shelf with baskets, bread and straw hats
    P.rack(At(K, 1.72, 0.03, 0), black, 1.15, 0.42, 1.92, (0.2, 0.62, 1.05, 1.48, 1.86)); z = (0.2, 0.62, 1.05, 1.48, 1.86); X, Y = 1.72, 0.25
    for n, a, i, hh, s in (('magazine', -0.35, 0, 20, 1), ('magazine', 0.05, 0, 160, 1), ('basket_wicker_b', 0.38, 0, 90, 1), ('basket_wicker', -0.3, 1, 4, 1.05), ('basket_wicker', 0.25, 1, 176, 1.05), ('basket_wicker', -0.28, 2, 182, 1.05), ('basket_bread', 0.2, 2, 20, 1.4), ('basket_wicker_b', -0.3, 3, 84, 1), ('straws', 0.05, 3, 0, 1.2), ('ware_hat_flat', 0.35, 3, 30, 1), ('ware_hat_flat', -0.25, 4, 70, 1.05), ('ware_hat_wide', 0.25, 4, 10, 0.9)): K.put(n, X + a, Y, z[i] + 0.002, h=hh, s=s, solid=False)
    [K.put('pastry_loaf', X - 0.32 + i * 0.13, Y + 0.02, z[1] + 0.05, h=rnd.uniform(0, 360), s=0.8, solid=False) for i in range(2)]; [K.put('pastry_bagel', X - 0.36 + (i % 4) * 0.07, Y - 0.04 + (i // 4) * 0.08, z[2] + 0.06, h=rnd.uniform(0, 360), solid=False) for i in range(8)]


def overhead(K, T, w, d, h, black, f, yolk, **_):
    lens = K.glow('#ffe6c4', 15)
    P.track(K, [-5.8, 1.25], [2.6, 1.25], 3.25, [(0.04, [-w, 1.95, 2.0], 1.0), (0.2, [-4.2, 0.7, 0.75], 0.9), (0.36, [-3.5, 2.6, 0.75], 1.0), (0.44, [-2.2, 0.7, 0.75], 0.9), (0.62, [-0.3, 0.7, 0.75], 0.9), (0.8, [0.2, 2.6, 0.0], 0.8), (0.95, [1.7, 0.7, 0.75], 0.9)], black, lens, lm=2100, k=3100, deg=54, top=h - 0.12)
    P.track(K, [4.4, 1.2], [4.4, 5.6], 3.25, [(0.05, [5.4, 0.3, 1.2], 0.9), (0.3, [5.35, 2.72, 0.75], 1.0), (0.55, [w, 3.2, 2.0], 0.9), (0.75, [5.3, 4.74, 0.75], 1.0)], black, lens, lm=2100, k=3100, deg=54, top=h - 0.12)
    P.track(K, [-0.8, 7.6], [4.0, 7.6], 3.45, [(q, [-0.6 + i * 1.45, d, 3.0], 1.0) for i, q in enumerate((0.05, 0.35, 0.65, 0.95))], black, lens, lm=1400, k=3100, deg=54, top=h - 0.12); [K.lamp('panel', x, 6.6, 3.3, lm=2600, k=3900, w=1.2, d=0.3) for x in (-1.2, 2.2)]; [T.box('panel', x - 0.6, 6.45, 3.31, x + 0.6, 6.75, 3.36, K.glow('#f6f6ff', 4), 0.004) for x in (-1.2, 2.2)]; [T.pipe('wire', [(x + q, 6.6, 3.36), (x + q, 6.6, h - 0.1)], 0.003, black, 4, 1) for x in (-1.2, 2.2) for q in (-0.5, 0.5)]
    [K.lamp('spot', x, 2.75, 3.55, lm=1300, k=3300, deg=64, soft=0.7, r=0.06, aim=(x, YC - 0.28, 2.98)) for x in (-3.0, -0.6, 1.8, 4.2)]      # what falls on the painted band from the front
    R = At(K, w, 0, 270); [P.board(R, sl, a, c, pw, ph, black, frame=0.03, deep=0.03, passe=0.05, tilt=tl) for sl, a, c, pw, ph, tl in (('art3', -2.35, 1.95, 0.7, 0.9, 0.3), ('art4', -4.3, 1.9, 1.0, 0.7, -0.4))]; P.exit_sign(At(K, 0, 0, 0), f, -(DOOR[0] + DOOR[1]) / 2, 2.45); R.put('extinguisher', -6.2, 0, 0.92, 180, solid=False); P.thermostat(R, f, -5.6, 1.5); P.switch(R, f, -5.6, 1.2, 2); P.outlet(At(K, 0, 0, 0), f, 1.75, 0.3); [P.sprinkler(K, f, x, y, h - 0.12) for x, y in ((-3.8, 2.2), (0.4, 2.2), (4.4, 3.2), (0.6, 7.0))]; P.speaker(At(K, -w, 0, 90), f, 4.6, 3.0)


def street(K, cream, black, white, rnd, **_):      # the shop from outside: cream wooden windows to the ground, a long awning of brown-red cloth with a round hood over the door, a small board that hangs across the sidewalk
    A = S.wall_at(K, (XL, -T), (XR, -T)); X = lambda x: x - XL; L = XR - XL; z0 = -0.2; board = K.paint('#e2dfcf', 0.5, coat=0.15, name='boards'); cloth, inside = K.mat('canvas', tint='#6f2e27'), K.paint('#57271f', 0.85, name='cloth_under'); iron = K.paint('#1b1918', 0.45, 0.4, name='iron')
    for a, b, s, e, *_r in BAYS:
        S.bay(A, X(a), X(b), s, e, T, 0.12, 1, 1, cream, cream, cream, cream, sill=(0.06, 0.06, cream), frame=0.075, case=0.09, stool=0.06); S.bay(A, X(a), X(b), *LIGHTS, T, 0.12, 2, 1, cream, cream, cream, cream, frame=0.065, bar=0.04, case=0.09)
    S.bay(A, X(DOOR[0]), X(DOOR[1]), *LIGHTS, T, 0.12, 1, 1, cream, cream, cream, cream, frame=0.065, case=0.09); S.leaves(A, X(DOOR[0]), X(DOOR[1]), 2.15, 0.15, cream, cream, K.paint('#8c7440', 0.3, 1.0), two=False, stile=0.12, foot=0.32, top=0.13, pull='thumb', panel=True)
    with S.Out(K):
        holes = [(X(a), X(b), s, e) for a, b, s, e, *_ in BAYS] + [(X(a), X(b), *LIGHTS) for a, b, *_ in BAYS] + [(X(DOOR[0]), X(DOOR[1]), 0, 2.15), (X(DOOR[0]), X(DOOR[1]), *LIGHTS)]; P.wall(A, 'wall', 0, L, HI, board, holes, z0=z0, solid=False)
        P.reveal(A, X(DOOR[0]), X(DOOR[1]), 0, 2.15, 0, T, cream, foot=False); A.box('step', X(DOOR[0]) - 0.1, -0.28, z0, X(DOOR[1]) + 0.1, T, 0.0, K.mat('concrete_floor', tint='#b0aaa0'), 0.01, 0)
        # joiners' work: posts between the windows, panels under them, a beam over the large panes and a cornice over the small ones
        P.panels(A, X(-6.25), X(2.75), 0.0, 0.44, board, 6, ((0.12, 0.88),), rail=0.07, thick=0.02, b=-0.004); P.panels(A, X(4.65), X(6.15), 0.0, 0.44, board, 1, ((0.12, 0.88),), rail=0.07, thick=0.02, b=-0.004); [A.box('post', X(x) - 0.095, -0.05, 0, X(x) + 0.095, 0.0, 3.8, board, 0.01, 2) for x in (-6.25, -4.75, -3.25, -1.75, -0.25, 1.25, 2.95, 4.45, 6.15)]; A.box('beam', X(-6.35), -0.07, 2.86, X(6.25), 0, 2.97, board, 0.01, 0)
        A.mold('cornice', [(X(-6.38), 0, 3.78), (X(6.28), 0, 3.78)], (0, -1, 0), [[0.0, 0.0], [0.0, 0.05], [0.04, 0.06], [0.08, 0.10], [0.12, 0.13], [0.16, 0.14], [0.18, 0.14], [0.18, 0.0]], board); A.box('foot', 0, -0.015, z0, X(DOOR[0]) - 0.1, 0, 0.0, K.paint('#8d8474', 0.8, name='foot'), 0.004, 0); A.box('foot', X(DOOR[1]) + 0.1, -0.015, z0, L, 0, 0.0, K.paint('#8d8474', 0.8, name='foot'), 0.004, 0)
        # the awning, its iron ribs, the hood over the door
        out, zf, zt = 1.75, 2.82, 3.74; h0, h1 = X(2.98), X(4.38)
        for a0, a1 in ((X(-6.45), h0), (h1, X(6.35))):
            n = max(1, round((a1 - a0) / 1.5)); step = (a1 - a0) / n
            for i in range(n): p, q = a0 + i * step, a0 + (i + 1) * step; A.quad('cloth', [(p, -out, zf), (q, -out, zf), (q, -0.02, zt), (p, -0.02, zt)], cloth); A.quad('under', [(p, -0.02, zt - 0.012), (q, -0.02, zt - 0.012), (q, -out, zf - 0.012), (p, -out, zf - 0.012)], inside)
            for i in range(n + 1): x = a0 + i * step; A.pipe('rib', [(x, -out, zf - 0.02), (x, -0.02, zt - 0.02)], 0.012, iron, 6, 1); A.pipe('rib', [(x, -out, zf - 0.02), (x, -0.8, zf + 0.12), (x, -0.02, zf + 0.02)], 0.009, iron, 5, 4)
            m_ = 40 if a1 - a0 > 4 else 9; k = (a1 - a0) / m_; V = [(a0 + i * k / 2, -out - 0.004, zf - (0.0 if j else 0.17 + (0.045 if i % 2 else 0.0))) for i in range(2 * m_ + 1) for j in (0, 1)]; F = [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(2 * m_)]; A.mesh('valance', V, F, cloth); A.mesh('valance', [(x, y + 0.004, z) for x, y, z in V], [f[::-1] for f in F], inside)
            for x, f in ((a0, -1), (a1, 1)): q = [(x, -0.02, zt), (x, -out, zf), (x, -out, zf - 0.17), (x, -0.02, zf - 0.17)]; A.quad('cheek', q[::f], cloth); A.quad('cheek', q[::-f], inside)
        m, rx, rz, od = (h0 + h1) / 2, (h1 - h0) / 2, 0.74, 1.95; k = 14; arc = [(m - rx * math.cos(math.pi * i / k), zf + rz * math.sin(math.pi * i / k)) for i in range(k + 1)]; hood = [(x, b, z) for x, z in arc for b in (-od, -0.02)]; A.mesh('hood', hood, [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(k)], cloth, smooth=True, sharp=60); A.mesh('hood', hood, [(2 * i + 1, 2 * i + 3, 2 * i + 2, 2 * i) for i in range(k)], inside, smooth=True, sharp=60); A.pipe('hoop', [(x, -od, z) for x, z in arc], 0.014, iron, 6, 1); [A.pipe('hoop', [(x, b, z - 0.015) for x, z in arc], 0.010, iron, 5, 1) for b in (-1.3, -0.65)]
        # the small board across the sidewalk, one face to each side
        B = A.at(X(1.6), -0.95, 90); r, top = 0.52, 2.56; q = [(-r, 2.2)] + [(-r + 2 * r * i / 12, top + 0.10 * math.sin(math.pi * i / 12)) for i in range(13)] + [(r, 2.2)]; B.prism('sign', 1, q, -0.02, 0.02, K.paint('#d9dcc3', 0.5, coat=0.2, name='sign'), 0.005); ink = K.paint('#1f1c1a', 0.5, name='sign_ink')
        for F in (B.at(0, -0.021), B.at(0, 0.021, 0)): S.letters(F, 'GILBERT\'S', 0, 2.41, 0.115, ink, 'playfair_700', 0.004, 0.05, b=0.0, res=2, wide=0.9); S.letters(F, 'On Main', 0, 2.27, 0.062, ink, 'playfair_700', 0.004, 0.04, b=0.0, res=2); [F.box('dot', x - 0.012, -0.004, 2.29, x + 0.012, 0, 2.314, ink, 0.001) for x in (-0.27, 0.27)]
        [B.pipe('chain', [(x, 0, top + 0.03), (x, 0, zf + 0.26)], 0.006, iron, 5, 1) for x in (-0.36, 0.36)]
        for x in (-5.0, -2.0, 0.9, 5.4): A.at(X(x), -0.9, 180, 3.18).turn('lamp', [[0.0, -0.02], [0.07, -0.02], [0.075, 0.0], [0.05, 0.05], [0.0, 0.06]], 0, 0, 0, K.glow('#ffdca8', 3), 12)


def ways(K):
    W = lambda *p, **k: K.mark('way', 0, 0, pts=[list(q) for q in p], **k); y = 1.62
    W((3.68, 0.4), (3.65, 1.4), (3.2, y), (1.0, y), (-0.95, y), (-2.0, y), (-2.6, y), (-4.35, 1.62), (-4.3, 2.6), (-4.28, 3.3), (-4.5, 4.3)); W((3.2, y), (3.2, 3.3), (1.0, 3.4), (-0.75, 3.35), (-1.75, 3.62)); W((-0.75, 3.35), (-0.95, y)); W((-1.75, 3.62), (-1.98, 2.6), (-2.0, y)); W((3.65, 1.4), (4.2, 1.75), (4.25, 3.0), (4.2, 4.9)); W((3.2, 3.3), (4.25, 3.0)); W((4.2, 1.75), (4.75, 1.45), (5.95, 1.42))
    W((4.2, 4.9), (4.1, 5.9), (2.0, 5.95), (-1.0, 5.95), (-1.9, 5.8), staff=1); W((2.0, 5.95), (3.3, 6.9), (1.5, 7.8), (0.4, 8.05), staff=1)
