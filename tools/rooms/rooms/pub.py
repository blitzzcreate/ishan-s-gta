# A pub. A long old bar on the left under a ceiling of pressed tin, its back wall three arches of mirror and bottles; on the right brick and high-backed snugs; barrels to stand at in the middle;
# at the end a pool table under three green lamps, a dartboard, a screen with the game on.
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent)); import parts as P, wares as W_
from parts import At

ROOM = dict(w=8.9, d=13.9, h=3.5, front=dict(glass=[-2.9, 2.9], sill=0.45, head=2.85, door=[1.45, 2.45], hinge='r'), seed=31)
LOOKS = [      # the first is what is written in the script
    dict(id='irish', suits=['pub', 'irish', 'british', 'bar'], wall='#c9b48c', panel='#23372c', wood='#6a3a22', floor='#ffffff', ceil='#c7b48f', metal='#17171a', seat='#5a231d', lamp='#1c5638', floor2='#ffffff', felt='#1d6b45', brass='#b08d4f', nameBack='#1b2c23', nameInk='#e3c578', letters=2, art1='arms', art2='photo_market', art3='horses', art4='hops', art5='dogs', art6='photo_stadium'),
    dict(id='tavern', suits=['pub', 'american', 'burger', 'bar'], wall='#b9b4a8', wall2={'lib': 'brick', 'tint': '#d8c8bc', 'size': 2.0}, panel='#26323f', wood='#7a5236', floor='#e8dccb', ceil='#8f8f8b', metal='#141518', seat='#6d4227', lamp='#22384a', front='#26323f', table='#8a6242', felt='#2a4a6a', swap={'pub_pendant': 'pendant_brass_dome'}, nameBack='#1d2733', nameInk='#f0e3c2', letters=4, art1='photo_stadium', art2='pint', art3='map', art4='letters', art5='photo_wharf', art6='bull'),
    dict(id='taproom', suits=['pub', 'brewery', 'bar', 'pizza'], wall='#e6e1d6', wall2={'lib': 'brick_white', 'tint': '#f0ece2', 'size': 2.0}, panel='#5b6a63', wood='#b98f62', floor='#f2e2c8', ceil='#ece8de', metal='#1d1f21', seat='#8a5c36', lamp='#c9702e', front={'lib': 'tile_subway', 'tint': '#ffffff', 'size': 0.9}, top={'lib': 'concrete_floor', 'tint': '#b9b2a8', 'size': 3.0}, floor2={'lib': 'concrete_floor', 'tint': '#cfc9bf', 'size': 3.0}, table='#c49c6c', brass='#6d7276', felt='#3a5a50', swap={'pub_pendant': 'pendant_industrial'}, nameBack='#22292a', nameInk='#f2b45c', letters=1, art1='hops', art2='wheat', art3='mountain', art4='pint', art5='forest', art6='photo_pines'),
    dict(id='lounge', suits=['bar', 'wine', 'lounge', 'tapas', 'hookah_lounge'], wall='#4a3b4c', wall2={'lib': 'plaster_lime', 'tint': '#3b2f45', 'size': 2.0}, panel='#2a2433', wood='#4b2f26', floor='#b7a58f', ceil='#4a4248', metal='#b08d4f', seat='#6b2f4a', lamp='#b08d4f', front='#2a2433', top={'lib': 'marble_dark', 'tint': '#ffffff', 'size': 0.64}, floor2={'lib': 'terrazzo_dark', 'tint': '#ffffff', 'size': 1.0}, felt='#5a2440', swap={'pub_pendant': 'pendant_globe'}, nameBack='#1c1722', nameInk='#e8b9a0', letters=6, art1='photo_square', art2='moon', art3='still', art4='photo_canal', art5='photo_alley', art6='arcs')]

FACE, TOP, DEEP = -2.32, 1.08, 0.68      # the front of the bar, how high and how deep it is
BAR = (2.1, 9.5)
SNUGS = (3.55, 5.55, 7.55)
BACK = 10.35      # the bar and what is behind it end here; the games go on to the rear wall

SIZES = dict(stool_pub=(0.36, 0.36, 0.75), stool_low=(0.34, 0.34, 0.65), chair_wood=(0.44, 0.48, 0.88), wine_barrel=(0.6, 0.6, 0.9), table_bar=(0.6, 0.6, 1.05), beer_tap=(0.62, 0.22, 0.55), liquor_row=(0.9, 0.12, 0.33), bar_mat=(0.45, 0.2, 0.01), bar_tools=(0.4, 0.25, 0.2), till=(0.26, 0.2, 0.3), glass_rack=(0.6, 0.3, 0.2, -0.2), tw_pint=(0.09, 0.09, 0.15), tw_water=(0.07, 0.07, 0.12), tw_rocks=(0.08, 0.08, 0.09), napkin_holder=(0.16, 0.08, 0.12), salt_pepper_glass=(0.1, 0.05, 0.1), squeeze_bottles=(0.13, 0.07, 0.2), sauce_hot=(0.05, 0.05, 0.16), menu=(0.23, 0.32, 0.01), menu_stand=(0.12, 0.08, 0.2), candle_votive=(0.07, 0.07, 0.08),
    tv=(1.23, 0.08, 0.72, -0.36), dartboard=(0.62, 0.12, 0.62, -0.31), fridge_glass=(0.9, 0.55, 0.88), plate_stack=(0.28, 0.28, 0.2), bus_tub=(0.52, 0.38, 0.16), extinguisher=(0.17, 0.2, 0.52), umbrella_stand=(0.26, 0.26, 0.8), coat_stand=(0.45, 0.45, 1.75), clock=(0.32, 0.05, 0.32, -0.16), crate_bottles=(0.4, 0.3, 0.28), plant_pot_a=(0.18, 0.18, 0.3), books_stack=(0.24, 0.18, 0.14), high_chair=(0.5, 0.52, 0.92), fan_ceiling=(1.3, 1.3, 0.35, -0.35), tip_jar=(0.11, 0.11, 0.17))


def build(K):
    w, d, h = K.w / 2, K.d, K.h; f = P.fixtures(K)
    m = dict(K=K, T=At(K), f=f, w=w, d=d, h=h, rnd=K.rnd, brick=K.mat('brick_old', size=1.3, slot='wall2'), wall=K.mat('plaster', tint='#c9b48c', slot='wall'), wood=K.mat('wood_oak', tint='#6a3a22', slot='wood', coat=0.35, rough=0.85), front=K.mat('wood_oak', tint='#6a3a22', slot='front|wood', coat=0.35, rough=0.85), top=K.mat('wood_oak', tint='#6a3a22', slot='top|wood', coat=0.5, rough=0.7), table=K.mat('wood_oak', tint='#6a3a22', slot='table|wood', coat=0.35, rough=0.85), beam=K.mat('wood_oak', tint='#6a3a22', slot='beam|wood', coat=0.35, rough=0.85), panel=K.paint('#23372c', 0.38, slot='panel', coat=0.25), floor=K.mat('wood_floor_old', rough=1.1, slot='floor'), hexa=K.mat('tile_hex', slot='floor2'), tin=K.mat('tin_ceiling', tint='#c7b48f', slot='ceil'), seat=K.mat('leather', tint='#5a231d', slot='seat'), brass=f['brass'], iron=K.paint('#17171a', 0.42, 0.6, slot='metal'), dark=K.paint('#0f0d0c', 0.75),
        strip=K.glow('#ffc583', 7), mirror=K.paint('#cfc8ba', 0.08, 1.0), felt=K.mat('wool', plain=1, tint='#1d6b45', size=0.3, rough=1.2, slot='felt'), steel=K.paint('#b5b7b9', 0.3, 1.0), white=K.paint('#d8cdb6', 0.85), ash=K.mat('wood_ash', tint='#d9b98a'), green=K.paint('#1c5638', 0.18, coat=0.5, slot='lamp'), cream=K.paint('#efe8d6', 0.4))
    P.ghosts(K, SIZES)
    for part in (shell, bar, snugs, middle, window, games, passage, overhead): part(**m)
    ways(K); P.wear(K); P.tidy(K)
    K.cam('a', (1.75, 0.5, 1.6), (-0.75, 8.0, 1.3), 19); K.cam('b', (0.6, 9.7, 1.62), (-0.9, 0.6, 1.2), 19); K.cam('c', (3.6, 5.05, 1.18), (-3.4, 5.6, 1.5), 21); K.cam('d', (-1.2, 6.9, 1.5), (-4.2, 4.3, 1.55), 28); K.cam('e', (-0.1, 9.3, 1.6), (2.4, 13.6, 1.1), 21); K.cam('f', (0.2, 3.3, 1.55), (4.4, 5.9, 1.2), 24)


def shell(K, T, w, d, h, brick, wall, wood, panel, floor, hexa, tin, white, **_):
    e = -1.05
    for n, x0, y0, x1, y1, mat in (('floor', e, 0, w, d, floor), ('floor', -w, 0, e, 1.6, floor), ('floor_tile', -w, 1.6, e, BACK, hexa), ('floor_way', -w, BACK, e, d, hexa)): P.sheet(K, n, x0, y0, x1, y1, 0, mat)
    T.box('strip', e - 0.02, 1.6, -0.002, e + 0.02, d, 0.004, wood, 0.001, 1); T.box('strip', -w, 1.58, -0.002, e, 1.62, 0.004, wood, 0.001, 0)
    for n, x0, y0, x1, y1, z, mat in (('ceil', -w, 0, w, BACK, h, tin), ('ceil', -0.95, BACK, w, d, h, tin), ('ceil_way', -w, BACK, -0.95, d, 2.7, white)): P.sheet(K, n, x0, y0, x1, y1, z, mat, False)
    P.front_wall(K, brick); L, R, E, G, A, S = At(K, -w, 0, 90), At(K, w, 0, 270), At(K, 0, d), At(K, 0, 0, 0), At(K, 0, BACK), At(K, -0.95, 0, 90); L.face('left', 0, 0, BACK, h, 0, wall); L.face('left_way', BACK, 0, d, 2.7, 0, wall)
    def dado(q, a0, a1, n): P.panels(q, a0, a1, 0.1, 1.2, panel, n, ((0.08, 0.9),), rail=0.1, thick=0.025); P.along(q, 'rail', a0, a1, 1.18, P.RAIL, wood, -0.015); P.along(q, 'skirt', a0, a1, 0, P.SKIRT, panel, -0.025)
    for q, a0, a1, n in ((R, -d, 0, 15), (E, -0.95, w, 6), (S, BACK, d, 5)): q.face('brick', a0, 0 if q is S else 1.2, a1, h, 0, brick); dado(q, a0, a1, n); P.along(q, 'crown', a0, a1, h - 0.1, P.CROWN, wood)
    P.along(L, 'crown', 0, BACK, h - 0.1, P.CROWN, wood); P.along(G, 'crown', -w, w, h - 0.1, P.CROWN, wood); dado(L, 0, 1.62, 2); p, q = K.front['door']; P.along(G, 'skirt', -w, -q, 0, P.SKIRT, panel); P.along(G, 'skirt', -p, w, 0, P.SKIRT, panel)
    # behind the end of the bar: the kitchen door and the passage to the restrooms
    P.wall(A, 'back', -w, -0.95, h, wall, [(-4.1, -3.25, 0, 2.1), (-2.05, -1.17, 0, 2.25)], back=wall, t=0.16, jamb=wood); P.casing(A, -4.1, -3.25, 2.1, wood); P.casing(A, -2.05, -1.17, 2.25, wood); dado(A, -3.17, -2.13, 1); A.box('corner', -1.07, -0.012, 0, -0.94, 0.02, h, wood, 0.004, 2)
    At(K, -1.07, 0, 270).face('inner', -d, 0, -BACK - 0.16, 2.7, 0, wall); At(K, -2.15, 0, 90).face('inner', BACK + 0.16, 0, d, 2.7, 0, wall); E.face('rear', -2.15, 0, -1.07, 2.7, 0, wall)
    K.wall([(q, 0), (w, 0), (w, d), (-w, d), (-w, 0), (p, 0)]); [K.wall([(x, BACK), (x, d)]) for x in (-1.0, -2.15)]; T.box('mat', 1.3, 0.12, 0, 2.6, 1.02, 0.008, K.paint('#22211f', 0.95), 0.004)


def scroll(A, x, wood): A.box('pilaster', x - 0.055, -0.04, 0, x + 0.055, 0, TOP - 0.05, wood, 0.006, 2); A.prism('scroll', 0, [(-0.04, TOP - 0.05), (-0.16, TOP - 0.05), (-0.165, TOP - 0.1), (-0.12, TOP - 0.17), (-0.07, TOP - 0.24), (-0.05, TOP - 0.34), (-0.04, TOP - 0.36)], x - 0.04, x + 0.04, wood, 0.008, 2); A.box('foot', x - 0.07, -0.055, 0, x + 0.07, 0, 0.17, wood, 0.006, 0)      # it carries the top of the bar


def bar(K, T, w, wood, front, top, brass, dark, iron, strip, mirror, f, **_):
    y0, y1 = BAR; F = At(K, FACE, 0, 90); n = 8; s = (y1 - y0) / n; back = -w + 0.55
    piece = P.own(K, 'pub_front', lambda A: (P.panels(A, -s / 2, s / 2, 0.14, TOP - 0.05, front, 1, ((0.1, 0.9),), rail=0.13, thick=0.02, mold=0.026), scroll(A, -s / 2, front)))
    [F.put(piece, y0 + (i + 0.5) * s, 0, solid=False) for i in range(n)]; scroll(F, y1, front); F.box('base', y0, -0.035, 0, y1, 0.02, 0.14, front, 0.006, 0); F.box('back', y0, DEEP - 0.05, 0.05, y1, DEEP - 0.02, TOP - 0.05, dark, 0.002)
    F.box('top', y0 - 0.12, -0.2, TOP - 0.05, y1 + 0.12, DEEP, TOP, top, 0.01, 0); F.pipe('roll', [(y0 - 0.12, -0.2, TOP - 0.012), (y1 + 0.12, -0.2, TOP - 0.012)], 0.03, top, 12, 1); P.foot_rail(F, y0 + 0.1, y1 - 0.1, 0.17, 0.16, brass)
    for y, hh in ((y0, 180), (y1, 0)): P.panels(At(K, FACE - DEEP / 2, y, hh), -DEEP / 2, DEEP / 2, 0, TOP - 0.05, front, 1, ((0.2, 0.88),), rail=0.12, thick=0.02, mold=0.022)
    x0 = FACE - DEEP; T.block(x0, y0, FACE + 0.12, y1, TOP); g = (x0 + w) / 2; c = (-w + x0) / 2
    for y, hh in ((y0 + 0.02, 180), (y1 - 0.02, 0)): G = At(K, c, y, hh); P.panels(G, -g, g, 0, TOP - 0.05, front, 2, ((0.2, 0.88),), rail=0.12, thick=0.03, mold=0.022); G.box('flap', -g, -0.05, TOP - 0.05, g, 0.08, TOP, top, 0.005, 0); G.box('back', -g, 0.002, 0.02, g, 0.02, TOP - 0.05, dark, 0.002, 0); G.block(-g, -0.05, g, 0.1, TOP)
    for i, (y, out, turn) in enumerate(((2.75, 0, 0), (3.5, 0, 0), (4.32, 0, 12), (5.02, 0.12, 40), (5.82, 0, 0), (6.62, 0, 0), (7.34, 0, -10), (8.2, 0, 0), (8.95, 0, 0))): t = 'c%d' % (i + 1); K.mark('table', FACE - 0.02, y, TOP, 0, id=t, w=0.4, d=0.6); P.seat(K, 'stool_pub', FACE + 0.44 + out, y, 270 + turn, t, [FACE, y], [FACE + (1.02 if not out else 1.12), y], 'stool', 0.75, (0.03, 8))
    [P.hook(F.at(y, -0.022), f, 0, 0.86) for y in (3.1, 4.7, 6.2, 7.8)]
    # three arches of dark wood with mirrors in them; cupboards and fridges under them
    B = At(K, -w, 0, 90); C = At(K, back, 0, 90); C.box('top', y0 + 0.1, -0.03, 0.9, y1 - 0.1, 0.55, 0.94, wood, 0.005, 0); [P.cabinet(C, a, b, 0, 0.9, 0.55, wood, brass, fr, toe_mat=dark, pull='knob') for a, b, fr in ((y0 + 0.1, 3.9, [(1, 'pair'), (0.6, 'drawers')]), (5.75, 6.6, [(1, 'pair')]), (8.45, y1 - 0.1, [(1, 'pair')]))]
    for y in (4.36, 5.28, 7.06, 7.98): K.put(P.own(K, 'bar_fridge', lambda A: fridge(A, K)), -w + 0.55, y, h=90, solid=False); K.lamp('panel', back + 0.02, y, 0.7, lm=320, k=4000, w=0.7, d=0.1, aim=(0, y, 0.2))
    T.block(-w, y0, back, y1, 0.94); xs = [y0 + 0.15 + (y1 - y0 - 0.3) * i / 3 for i in range(4)]; zt = 2.62
    for x in xs: B.box('post', x - 0.09, -0.3, 0.94, x + 0.09, 0, zt, wood, 0.008, 2); B.box('plinth', x - 0.115, -0.325, 0.94, x + 0.115, 0, 1.08, wood, 0.008, 0); B.turn('column', [[0.045, 0], [0.05, 0.02], [0.038, 0.05], [0.034, 0.6], [0.036, 1.0], [0.05, 1.04], [0.052, 1.08]], x, -0.33, 1.12, wood, 14); B.box('capital', x - 0.125, -0.4, zt - 0.42, x + 0.125, 0, zt - 0.32, wood, 0.01, 0)
    B.box('beam', y0 + 0.02, -0.38, zt, y1 - 0.02, 0, zt + 0.24, wood, 0.01, 0); P.along(B, 'crown', y0 - 0.02, y1 + 0.02, zt + 0.2, [[0, 0.0], [0.02, 0.03], [0.05, 0.05], [0.09, 0.1], [0.11, 0.12], [0.13, 0.12]], wood, -0.38)
    for a, b in zip(xs, xs[1:]):
        a, b = a + 0.09, b - 0.09; m = (a + b) / 2; P.wall(B, 'arch', a, b, zt, wood, [(a + 0.07, b - 0.07, 0.94, zt - 0.08, 'arch', 0.62)], z0=0.94, b=-0.16, t=0.14, solid=False); B.face('mirror', a, 0.94, b, zt, -0.015, mirror)
        for z in (1.2, 1.58, 1.95): B.box('step', a + 0.07, -0.29, z - 0.022, b - 0.07, -0.02, z, wood, 0.003, 0); B.box('glow', a + 0.09, -0.285, z - 0.028, b - 0.09, -0.275, z - 0.022, strip, 0); P.strip_light(B, a + 0.1, b - 0.1, -0.27, z - 0.032, 300, 2750, n=1); [B.put('liquor_row', m + (i - 0.5) * 0.95, -0.17, z, 180, solid=False) for i in range(2)]
    # taps, a till, wet mats, glasses that dry, a jar for the tips
    for name, y, o, hh in (('beer_tap', 4.66, 0.4, 270), ('beer_tap', 7.75, 0.4, 270), ('bar_mat', 3.9, 0.06, 270), ('bar_mat', 6.2, 0.05, 270), ('bar_mat', 8.55, 0.06, 270), ('bar_tools', 6.95, 0.48, 90), ('tip_jar', 5.35, 0.12, 0), ('napkin_holder', 3.15, 0.22, 270), ('napkin_holder', 7.0, 0.1, 264), ('menu', 5.62, 0.1, 255)): K.put(name, FACE - o, y, TOP, h=hh, solid=False)
    B.put('till', 5.95, -0.36, 0.94, 180, solid=False); [B.put('tw_pint', 6.25 + (i % 4) * 0.1, -0.2 - (i // 4) * 0.1, 0.94, solid=False) for i in range(8)]; [B.put('tw_rocks', 3.0 + (i % 3) * 0.1, -0.2 - (i // 3) * 0.1, 0.94, solid=False) for i in range(5)]; [K.put('tw_pint', FACE - 0.56 + (i % 2) * 0.1, 3.55 + (i // 2) * 0.1, TOP, solid=False) for i in range(6)]
    # a shelf over the bar on brass rods, with glasses hanging
    F.box('canopy', y0 + 0.4, 0.14, 2.42, y1 - 0.4, 0.6, 2.46, wood, 0.006, 0); [F.box('rim', y0 + 0.4, q, 2.42, y1 - 0.4, q + 0.025, 2.56, wood, 0.005, 0) for q in (0.13, 0.585)]; [F.pipe('rod', [(y, q, 2.46), (y, q, 3.5)], 0.01, brass, 8, 1) for y in (y0 + 0.7, (y0 + y1) / 2, y1 - 0.7) for q in (0.17, 0.57)]; [K.put('glass_rack', FACE - 0.37, y, 2.42, h=90, solid=False) for y in (3.0, 3.7, 5.2, 6.1, 7.0, 8.5)]
    K.mark('stand', -3.45, 4.5, 0, 90, role='bartender'); K.mark('stand', -3.45, 7.6, 0, 90, role='bartender'); K.mark('order', FACE + 0.62, 2.35, TOP, 270, at=[FACE - 0.1, 2.4]); [K.mark('idle', FACE + 1.3, y, 0, hh, role='bar') for y, hh in ((3.9, 270), (6.3, 262))]


def fridge(A, K):      # two glass doors, bottles of beer in rows, a cold light
    dark, rim = K.paint('#1a1b1d', 0.4, 0.4, name='fridge'), K.paint('#6e7276', 0.35, 0.8, name='fridge_rim'); W, H = 0.45, 0.88; V = [(-W, 0.02, 0.1), (W, 0.02, 0.1), (W, 0.02, H), (-W, 0.02, H), (-W, 0.5, 0.1), (W, 0.5, 0.1), (W, 0.5, H), (-W, 0.5, H)]; A.mesh('inside', V, [(4, 5, 6, 7), (0, 1, 5, 4), (3, 7, 6, 2), (0, 4, 7, 3), (1, 2, 6, 5)], K.paint('#cfd3d4', 0.4, name='fridge_in')); A.box('foot', -W, 0.04, 0, W, 0.5, 0.1, dark, 0)
    for s in (-1, 1): x0, x1 = (-W, -0.004) if s < 0 else (0.004, W); [A.box('frame', *q, rim, 0.002) for q in ((x0, 0, 0.1, x1, 0.02, 0.14), (x0, 0, H - 0.04, x1, 0.02, H), (x0, 0, 0.14, x0 + 0.03, 0.02, H - 0.04), (x1 - 0.03, 0, 0.14, x1, 0.02, H - 0.04))]; A.face('pane', x0 + 0.02, 0.12, x1 - 0.02, H - 0.02, 0.012, K.glass('#e6f2f2', 0.0)); A.box('grip', s * 0.03 - 0.006, -0.02, 0.4, s * 0.03 + 0.006, 0, 0.62, rim, 0.002)
    inks = [K.paint(c, 0.1, coat=0.6, name='beer') for c in ('#4a2a12', '#1e3a1e', '#5a3416', '#2a1a10')]; caps = [K.paint(c, 0.35, 0.6, name='cap') for c in ('#c9a14a', '#a3201c', '#d8d4c8', '#1f4a7a')]; label = [K.paint(c, 0.6, name='label') for c in ('#efe6d0', '#c7432c', '#e3c25a', '#2e5b7c')]
    for j, z in enumerate((0.14, 0.39, 0.63)):
        A.box('grid', -W + 0.01, 0.04, z - 0.012, W - 0.01, 0.48, z - 0.004, rim, 0)
        for i in range(12): x = -0.41 + i * 0.0745; k = (i // 3 + j * 2) % 4; A.turn('bottle', [[0.027, 0.0], [0.028, 0.115], [0.012, 0.165], [0.0115, 0.19]], x, 0.09, z, inks[k], 9); A.turn('label', [[0.0284, 0.04], [0.0284, 0.09]], x, 0.09, z, label[k], 9); A.turn('cap', [[0.0135, 0.186], [0.0135, 0.196], [0.0, 0.197]], x, 0.09, z, caps[(k + j) % 4], 9)


def snugs(K, w, wood, table, seat, brass, iron, **_):      # two benches with high backs, face to face, a table between them
    e = 0.67
    def settle(A):
        P.panels(A.at(0, -0.045), -e, e, 0.5, 1.42, wood, 2, ((0.06, 0.94),), rail=0.09, thick=0.02); P.panels(A.at(0, 0, 0), -e, e, 0.06, 1.42, wood, 2, ((0.05, 0.42), (0.47, 0.95)), rail=0.09, thick=0.02); A.box('cap', -e - 0.02, -0.085, 1.42, e + 0.02, 0.03, 1.46, wood, 0.008, 0)
        for x in (-e, e): A.prism('end', 0, [(0.02, 0), (-0.5, 0), (-0.5, 0.62), (-0.44, 0.68), (-0.2, 0.74), (-0.12, 1.1), (-0.08, 1.42), (0.02, 1.42)], x - 0.022, x + 0.022, wood, 0.006, 2)
        A.box('skirt', -e, -0.47, 0.08, e, -0.44, 0.4, wood, 0.003, 0); A.box('board', -e, -0.49, 0.4, e, -0.06, 0.425, wood, 0.003, 0); P.pillow(A, 'pad', -e + 0.03, -0.485, 0.425, e - 0.03, -0.07, 0.49, seat, 0.026, (0, 0.003, 0.012), (10, 4, 1)); P.pillow(A, 'rest', -e + 0.05, -0.105, 0.7, e - 0.05, -0.05, 1.12, seat, 0.02, (0, 0.012, 0), (10, 2, 4))
    P.own(K, 'settle', settle, solid=[[-e - 0.02, -0.5, e + 0.02, 0.03, 1.46]]); P.own(K, 'snug_table', lambda A: (A.box('top', -0.6, -0.33, 0.715, 0.6, 0.33, 0.755, table, 0.008, 0), A.turn('foot', [[0.2, 0], [0.21, 0.02], [0.08, 0.06], [0.04, 0.12], [0.035, 0.6], [0.1, 0.7]], 0.12, 0, 0, iron, 16)), solid=[[-0.6, -0.33, 0.6, 0.33, 0.755]]); x = w - 0.7
    for i, y in enumerate(SNUGS):
        t = 's%d' % (i + 1); K.put('snug_table', x + 0.06, y, h=180); K.mark('table', x + 0.06, y, 0.755, 0, id=t, w=1.2, d=0.66)
        for s in (-1, 1): K.put('settle', x, y + s * 0.88, h=180 if s > 0 else 0); [P.seat(K, None, x + q, y + s * 0.6, 180 if s > 0 else 0, t, [x + q, y + s * 0.18], [x - 0.98, y + s * 0.2], 'booth', 0.49) for q in (-0.34, 0.28)]
        P.scatter(K, x + 0.06, y, 0.755, [('menu_stand', 0.5, 0.1, 20), ('squeeze_bottles', 0.48, -0.12, 80), ('napkin_holder', 0.36, 0.02, 90), ('candle_votive', 0.2, 0.0)][:3 if i == 1 else 4])
    R = At(K, w, 0, 270)
    for sl, u, c, pw, ph, mt, ps, tl in (('art1', -3.3, 2.1, 0.78, 0.56, wood, 0.05, -0.5), ('art2', -4.02, 2.3, 0.42, 0.56, brass, 0.03, 0.6), ('art3', -5.32, 2.15, 1.0, 0.68, iron, 0.0, 0.2), ('art4', -6.25, 2.32, 0.4, 0.4, wood, 0.04, -0.4), ('art5', -7.3, 2.12, 0.66, 0.86, wood, 0.05, 0.4), ('art6', -8.1, 2.3, 0.5, 0.36, brass, 0.03, 0)): P.board(R, sl, u, c, pw, ph, mt, frame=0.035, deep=0.035, passe=ps, tilt=tl)
    lamp = P.own(K, 'pub_sconce', lambda A: (A.turn('rose', [[0.05, 0], [0.05, 0.012], [0.03, 0.02], [0, 0.022]], 0, 0, 0, brass, 18, 1), A.pipe('arm', [(0, -0.01, 0), (0, -0.09, 0.05), (0, -0.16, 0.03), (0, -0.17, -0.02)], 0.007, brass, 8, 4), A.turn('cup', [[0.028, -0.05], [0.032, -0.03], [0.012, -0.018]], 0, -0.17, 0, brass, 14), A.turn('shade', [[0.085, -0.15], [0.09, -0.145], [0.08, -0.1], [0.05, -0.06], [0.028, -0.045]], 0, -0.17, 0, K.glow('#ffd9a0', 1.6), 20), A.turn('in', [[0.027, -0.047], [0.048, -0.063], [0.077, -0.102], [0.084, -0.149]], 0, -0.17, 0, K.glow('#ffefd0', 4), 20)))
    for y in (2.4, 4.55, 6.55, 8.6): R.put(lamp, -y, 0, 1.92, solid=False); K.lamp('bulb', w - 0.17, y, 1.76, lm=600, k=2750, r=0.035)


def middle(K, T, table, **_):      # barrels to stand at, and one table
    for t, x, y, seats in (('k1', 0.55, 3.35, (60, 200)), ('k2', 0.35, 8.15, (30, 150, 285))):
        K.put('wine_barrel', x, y); T.turn('lid', [[0.0, 0.9], [0.37, 0.9], [0.375, 0.905], [0.375, 0.93], [0.37, 0.935], [0.0, 0.935]], x, y, 0, table, 28); K.mark('table', x, y, 0.935, 0, id=t, r=0.37); P.candle(K, x + 0.03, y - 0.02, 0.935)
        for a in seats: s, c = math.sin(math.radians(a)), math.cos(math.radians(a)); P.seat(K, 'stool_low', x + 0.66 * s, y + 0.66 * c, (a + 180) % 360, t, [x + 0.21 * s, y + 0.21 * c], sort='stool', z=0.65, back=0.46)
    x, y = 0.42, 5.75; T.box('top', x - 0.42, y - 0.75, 0.72, x + 0.42, y + 0.75, 0.76, table, 0.008, 1); [T.box('leg', x + a * 0.34 - 0.035, y + b * 0.66 - 0.035, 0, x + a * 0.34 + 0.035, y + b * 0.66 + 0.035, 0.72, table, 0.006, 2) for a in (-1, 1) for b in (-1, 1)]; [T.box('apron', x + a * 0.34 - 0.012, y - 0.63, 0.62, x + a * 0.34 + 0.012, y + 0.63, 0.72, table, 0.003, 1) for a in (-1, 1)]; T.block(x - 0.42, y - 0.75, x + 0.42, y + 0.75, 0.76); K.mark('table', x, y, 0.76, 0, id='k3', w=0.84, d=1.5)
    for s in (-1, 1): [P.seat(K, 'chair_wood', x + s * 0.7, y + q, 270 if s > 0 else 90, 'k3', [x + s * 0.24, y + q], loose=(0.04, 9)) for q in (-0.36, 0.38)]
    P.scatter(K, x, y, 0.76, [('squeeze_bottles', 0.05, 0.0, 30), ('napkin_holder', -0.08, 0.05, 70), ('menu_stand', 0.02, -0.14, 200), ('tw_pint', 0.2, 0.3), ('tw_pint', -0.24, -0.42)])


def window(K, T, w, table, **_):      # a ledge along the window, a high table beside the door
    z = 1.06; T.box('ledge', -4.3, 0.01, z - 0.045, 1.1, 0.36, z, table, 0.006, 0); [T.prism('bracket', 0, [(0.02, z - 0.045), (0.3, z - 0.045), (0.3, z - 0.08), (0.06, 0.62), (0.02, 0.6)], x - 0.02, x + 0.02, table, 0.005, 2) for x in (-4.1, -2.98, -1.4, 0.0, 1.0)]; T.block(-4.3, 0, 1.1, 0.34, z)
    for i, (x, hh, y) in enumerate(((-3.55, 180, 0.72), (-2.4, 170, 0.76), (-1.72, 188, 0.7), (-0.35, 184, 0.74), (0.42, 200, 0.82))): t = 'w%d' % (i + 1); K.mark('table', x, 0.19, z, 0, id=t, w=0.6, d=0.34); P.seat(K, 'stool_pub', x, y, hh, t, [x, 0.19], [x, y + 0.52], 'stool', 0.75, None)
    P.scatter(K, 0, 0.12, z, [('squeeze_bottles', -2.95, 0.02, 170), ('menu_stand', -1.1, 0.02, 190), ('napkin_holder', -3.1, 0.0, 180), ('tw_pint', -1.62, 0.08), ('newspaper', -2.35, 0.09, 176)]); c = w - 0.75; K.put('table_bar', c, 1.3); K.mark('table', c, 1.3, 1.05, 0, id='h1', r=0.3); [P.seat(K, 'stool_pub', c + a, 1.3 + b, hh, 'h1', [c + a * 0.3, 1.3 + b * 0.3], at, 'stool', 0.75) for a, b, hh, at in ((-0.6, 0.1, 96, None), (0.12, -0.62, 350, [c - 0.64, 0.74]))]
    K.put('coat_stand', w - 0.42, 2.12, h=30); K.put('umbrella_stand', 2.86, 0.2); P.candle(K, c + 0.03, 1.33, 1.06)


def games(K, T, w, d, wood, felt, brass, iron, dark, ash, green, cream, rnd, **_):
    x, y = 1.95, 12.15; hx, hy, z = 1.1, 0.61, 0.8; A = At(K, x, y); A.box('bed', -hx + 0.1, -hy + 0.1, z - 0.06, hx - 0.1, hy - 0.1, z - 0.03, felt, 0.001); r = 0.062
    cushion = lambda s, q: [(s * (q - 0.1), z - 0.03), (s * (q - 0.145), z - 0.012), (s * (q - 0.145), z - 0.004), (s * (q - 0.1), z)]
    for s in (-1, 1):      # rails between the pockets, their cushions
        for a, b in ((-hx + 0.19, -0.08), (0.08, hx - 0.19)): A.box('rail', a, s * hy, z - 0.05, b, s * (hy - 0.1), z, wood, 0.012, 0); A.prism('cushion', 0, cushion(s, hy), a, b, felt, 0.002)
        A.box('rail', s * hx, -hy + 0.19, z - 0.05, s * (hx - 0.1), hy - 0.19, z, wood, 0.012, 1); A.prism('cushion', 1, cushion(s, hx), -hy + 0.19, hy - 0.19, felt, 0.002)
    for px, py in [(a * (hx - 0.105), b * (hy - 0.105)) for a in (-1, 1) for b in (-1, 1)] + [(0, b * (hy - 0.085)) for b in (-1, 1)]: A.turn('pocket', [[r + 0.034, -0.05], [r + 0.034, 0.002], [r + 0.022, 0.006], [r + 0.004, 0.006], [r, -0.01], [r * 0.9, -0.1], [0.0, -0.11]], px, py, z - 0.004, dark, 16)
    for q in ((-hx, -hy, hx, -hy + 0.05), (-hx, hy - 0.05, hx, hy), (-hx, -hy + 0.05, -hx + 0.05, hy - 0.05), (hx - 0.05, -hy + 0.05, hx, hy - 0.05)): A.box('frame', q[0], q[1], z - 0.26, q[2], q[3], z - 0.05, wood, 0.006, 0 if q[2] - q[0] > 1 else 1)
    leg = P.own(K, 'pool_leg', lambda B: B.turn('leg', [[0.05, 0], [0.06, 0.03], [0.045, 0.06], [0.065, 0.16], [0.075, 0.26], [0.05, 0.33], [0.07, 0.38], [0.085, 0.42], [0.085, 0.55]], 0, 0, 0, wood, 18)); [A.put(leg, a * (hx - 0.22), b * (hy - 0.2), solid=False) for a in (-1, 1) for b in (-1, 1)]; A.block(-hx, -hy, hx, hy, z)
    inks = ('#e8e2d2', '#d9a514', '#1d3f8f', '#a3201c', '#4a2a6e', '#c85a16', '#1f6b3c', '#6a1f22', '#141414'); spots = ((-0.62, 0.05), (0.42, 0.12), (0.5, -0.18), (0.71, 0.21), (0.2, -0.3), (-0.1, 0.33), (0.62, 0.02), (-0.45, -0.28), (0.33, 0.3)); ball = [[0.0286 * math.sin(math.pi * j / 7), 0.0286 - 0.0286 * math.cos(math.pi * j / 7)] for j in range(8)]
    for c, (bx, by) in zip(inks, spots): A.turn('ball', ball, bx, by, z - 0.03, K.paint(c, 0.08, coat=0.8, name='ball'), 12)
    At(K, x - 0.2, y + 0.1, 205, z + 0.012).turn('cue', [[0.0, -0.72], [0.006, -0.72], [0.0065, -0.69], [0.014, 0.66], [0.0145, 0.74], [0.0, 0.742]], 0, 0, 0, ash, 10, 0)
    # the long lamp over it, cues on the wall, darts, what is on tap, the screen, stools by the wall
    zl = 1.72; T.pipe('bar', [(x - 0.75, y, zl + 0.3), (x + 0.75, y, zl + 0.3)], 0.014, brass, 10, 1); [T.pipe('chain', [(x + s * 0.55, y, zl + 0.3), (x + s * 0.55, y, 3.5)], 0.006, brass, 6, 1) for s in (-1, 1)]
    shade = P.own(K, 'pool_shade', lambda B: (B.turn('shade', [[0.2, 0.0], [0.203, 0.004], [0.185, 0.05], [0.13, 0.105], [0.06, 0.135], [0.03, 0.15], [0.02, 0.3]], 0, 0, 0, green, 28), B.turn('in', [[0.2, 0.0], [0.181, 0.048], [0.126, 0.102], [0.0, 0.13]][::-1], 0, 0, 0, cream, 28), B.turn('bulb', [[0.0, 0.03], [0.028, 0.038], [0.036, 0.062], [0.026, 0.09], [0.014, 0.12]], 0, 0, 0, K.glow('#ffe2b4', 10), 12)))
    for s in (-0.6, 0, 0.6): T.put(shade, x + s, y, zl, solid=False); K.lamp('spot', x + s, y, zl + 0.07, lm=1400, k=3000, deg=120, soft=0.6, r=0.05)
    E, R, S = At(K, 0, d - 0.0), At(K, w, 0, 270), At(K, -0.95, 0, 90); E.put('dartboard', 0.25, -0.03, 1.73, solid=False); K.lamp('spot', 0.25, d - 0.95, 2.9, lm=900, k=3000, deg=34, soft=0.4, aim=(0.25, d, 1.73)); P.board(E, 'board', 1.75, 2.25, 1.5, 0.95, wood, frame=0.05, deep=0.035); E.put('tv', 3.45, -0.05, 2.3, solid=False); K.mark('screen', 3.45, d - 0.08, 2.3, 180)
    [S.box('rack', 11.0, -0.05, a, 11.9, -0.02, b, wood, 0.004, 0) for a, b in ((0.96, 1.0), (1.62, 1.67))]; S.box('foot', 11.0, -0.09, 0.28, 11.9, -0.02, 0.32, wood, 0.004, 0); cue = P.own(K, 'cue', lambda B: B.turn('cue', [[0.0, 0], [0.0145, 0.0], [0.014, 0.08], [0.0065, 1.43], [0.006, 1.46], [0.0, 1.462]], 0, 0, 0, ash, 10)); [S.put(cue, 11.1 + i * 0.1, -0.065, 0.32, rnd.uniform(0, 360), solid=False) for i in (0, 1, 2, 4, 6, 7)]
    for q, u, lx, ly in ((E, 0.79, 0.79, d - 0.17), (S, 12.65, -0.78, 12.65)): q.put('pub_sconce', u, 0, 1.95, solid=False); K.lamp('bulb', lx, ly, 1.79, lm=600, k=2750, r=0.035)
    R.box('shelf', -13.6, -0.24, 1.0, -10.6, 0, 1.04, wood, 0.006, 0); R.block(-13.6, -0.24, -10.6, 0, 1.04)
    for i, q in enumerate((11.0, 12.9)): t = 'g%d' % (i + 1); K.mark('table', w - 0.12, q, 1.04, 0, id=t, w=0.24, d=0.6); P.seat(K, 'stool_pub', w - 0.52, q, 90, t, [w - 0.13, q], [w - 0.72, q + (0.5 if i == 0 else -0.5)], 'stool', 0.75, None)
    K.put('crate_bottles', -0.66, 13.62, h=182); K.put('crate_bottles', -0.67, 13.61, 0.252, h=176, solid=False); K.put('crate_bottles', -0.24, 13.63, h=179); K.mark('idle', 0.35, 11.4, 0, 0, role='browse')


def passage(K, d, wood, panel, brass, steel, f, **_):
    R, L, E, A = At(K, -1.07, 0, 270), At(K, -2.15, 0, 90), At(K, -1.6, d), At(K, 0, BACK); [P.door(R, u - 0.4, u + 0.4, 2.05, panel, brass, wood, b=-0.05) for u in (-12.9, -11.6)]; P.board(L, 'art2', 11.9, 1.6, 0.8, 0.6, wood, frame=0.03, deep=0.03); P.door(E, -0.43, 0.43, 2.05, panel, brass, wood, b=-0.05); P.exit_sign(E, f, 0, 2.35)
    P.door(A, -4.1, -3.25, 2.1, panel, steel, None, b=0.03, glass=0.14, kick=0.34, lever=False, plate=True); [K.lamp('spot', -1.6, y, 2.66, lm=600, k=2900, deg=100, soft=0.8, aim=(-1.6, y, 0)) for y in (11.3, 12.8)]; K.lamp('panel', -3.67, BACK + 0.5, 2.6, lm=1400, k=4000, w=0.8, d=0.3)


def overhead(K, T, w, d, h, wood, beam, brass, iron, green, cream, f, **_):
    lens = K.glow('#ffdcae', 14); P.track(K, [2.75, 2.2], [2.75, 9.2], h - 0.18, [(0.1, [w, 3.3, 2.0], 0.8), (0.26, [w, 4.02, 2.2], 0.5), (0.45, [w, 5.32, 2.1], 0.9), (0.72, [w, 7.3, 2.0], 0.9), (0.85, [w, 8.1, 2.2], 0.6), (0.2, [3.75, 3.55, 0.75], 0.45), (0.5, [3.75, 5.55, 0.75], 0.45), (0.78, [3.75, 7.55, 0.75], 0.45)], iron, lens, lm=1800, k=3000, deg=36, top=h)
    P.track(K, [0.6, 10.6], [3.6, 10.6], h - 0.18, [(0.4, [1.75, d, 2.2], 0.9, 40), (0.95, [w, 12.0, 1.6], 0.6, 50), (0.05, [-0.95, 11.45, 1.3], 0.6, 44)], iron, lens, lm=1800, k=3000, deg=36, top=h)
    pend = lambda A: (A.turn('shade', [[0.15, 0.0], [0.153, 0.004], [0.142, 0.045], [0.105, 0.09], [0.05, 0.12], [0.028, 0.135], [0.024, 0.19], [0.008, 0.2]], 0, 0, 0, green, 26), A.turn('in', [[0.15, 0.0], [0.138, 0.043], [0.1, 0.087], [0.0, 0.115]][::-1], 0, 0, 0, cream, 26), A.turn('bulb', [[0.0, 0.02], [0.024, 0.028], [0.032, 0.05], [0.024, 0.078], [0.012, 0.1]], 0, 0, 0, K.glow('#ffdca8', 10), 12))
    for x, y, z, l in [(FACE - 0.05, y, 2.05, 1250) for y in (2.75, 4.0, 5.25, 6.5, 7.75, 9.0)] + [(0.55, 3.35, 1.95, 1250), (0.42, 5.75, 1.95, 1300), (0.35, 8.15, 1.95, 1250)]: P.pendant(K, 'pub_pendant', pend, x, y, z, h, brass); K.lamp('spot', x, y, z + 0.05, lm=l, k=2850, deg=125, soft=0.6, r=0.04)
    for y in (2.6, 7.2): K.put('fan_ceiling', 1.55, y, h, solid=False, part='fan_%d' % round(y)); K.mark('fan', 1.55, y, h - 0.3, part='fan_%d' % round(y), speed=5)
    for y in (5.92, 10.27): T.box('beam', -w, y - 0.08, h - 0.16, w, y + 0.08, h, beam, 0.01, 0, caps=(1, 0))
    A, R, L = At(K, 0, BACK), At(K, w, 0, 270), At(K, -w, 0, 90); P.board(A, 'name', -2.66, 2.78, 2.5, 0.52, wood, frame=0.04, deep=0.04)
    for q, a, x, y, hh in ((L, 0.86, -w + 0.08, 0.86, 90), (R, -9.55, w - 0.08, 9.55, 270)): q.put('tv', a, -0.05, 2.35, solid=False); K.mark('screen', x, y, 2.35, hh)
    for x, y in ((-2.0, 1.2), (2.0, 1.2), (-0.6, 4.8), (2.9, 4.8), (-0.6, 8.6), (2.9, 8.6), (0.8, 11.0), (3.4, 11.0)): P.sprinkler(K, f, x, y, h)
    P.smoke(K, f, 1.2, 4.2, h); P.camera(K, f, -3.4, 2.4, h); P.exit_sign(A, f, -1.61, 2.5); P.speaker(At(K, 0, 0, 0), f, -3.5, 3.0); P.speaker(At(K, 0, d), f, 4.1, 3.0); P.thermostat(A, f, -2.35, 1.5); P.switch(A, f, -2.35, 1.3, 3); A.put('extinguisher', -2.75, -0.03, 0.92, 180, solid=False); P.vent(R, f, -10.6, 3.0, 0.5, 0.2, 'dark')


def ways(K):
    W = lambda *p, **k: K.mark('way', 0, 0, pts=[list(q) for q in p], **k); L, R, M, end = -0.95, 2.05, -1.2, 9.75
    W((1.95, 0.4), (1.98, 1.5), (R, 2.5), (R, 3.55), (R, 4.55), (R, 5.55), (R, 6.7), (R, 7.55), (R, 8.9), (2.0, end)); W((1.98, 1.5), (0.4, 1.62), (L, 1.6), (-1.7, 1.42), (-2.4, 1.4), (-3.55, 1.38)); W((L, 1.6), (-1.15, 2.4), (M, 3.5), (M, 4.6), (M, 5.8), (M, 7.0), (M, 8.2), (M, 9.2), (-1.1, end), (0.4, end), (2.0, end))
    W((M, 4.6), (0.42, 4.55), (R, 4.55)); W((M, 7.0), (0.42, 7.05), (R, 6.7)); W((1.98, 1.5), (2.6, 1.18)); W((0.4, end), (0.35, 11.0), (0.35, 12.2)); W((0.35, 11.0), (2.0, 10.95), (3.35, 11.1), (3.4, 11.6)); W((0.35, 12.2), (0.5, 13.2), (2.0, 13.28), (3.3, 13.2), (3.4, 12.4)); W((-1.1, end), (-1.58, 10.2), (-1.6, 11.5), (-1.6, 13.0))
    W((-1.1, end), (-2.6, 9.95), (-3.45, 9.9), (-3.45, 7.6), (-3.45, 4.5), staff=1); W((-3.45, 9.9), (-3.67, 10.6), staff=1)
