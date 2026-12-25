# A steak house. Dark wood, white cloths, small pools of light: along the left a bar before a wall of lit bottles, then an open fire with two leather chairs; along the right round booths under large pictures;
# at the end a glass room full of wine shines between the doors of the kitchen and the way to the restrooms.
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent)); import parts as P, wares as W_
from parts import At

ROOM = dict(w=9.2, d=13.6, h=3.6, front=dict(glass=[-2.9, 2.9], sill=0.45, head=2.85, door=[1.45, 2.45], hinge='r'), seed=23)
LOOKS = [      # the first is what is written in the script
    dict(id='prime', suits=['steak_house', 'american', 'brazilian'], wall='#3a4038', wall2='#3a4038', rug='#4a2a26', wood='#6b4128', floor='#8a6446', metal='#17171a', seat='#5c2422', ceil='#d9cfbd', top='#ffffff', cloth='#f4f1ea', brass='#b08d4f', curtain='#5a1f22', nameBack='#17120f', nameInk='#d8b26a', letters=0, art1='prairie', art2='horses', art3='bull', art4='still', art5='cuts', art6='photo_fields'),
    dict(id='harbor', suits=['seafood', 'american', 'hawaiian'], wall='#dfe3df', wall2='#24384a', rug='#24384a', wood='#7d5a41', floor='#a07c5c', metal='#1c2126', seat='#22384a', ceil='#eef0ea', beam='#e6e4da', panel='#e9e7dd', front='#24384a', top={'lib': 'marble_white', 'tint': '#ffffff', 'size': 0.48}, curtain='#1f3346', swap={'steak_ring': 'chandelier_iron'}, nameBack='#1d3142', nameInk='#f0e6cc', letters=2, art1='ship', art2='map', art3='anchor', art4='harbor', art5='gull', art6='photo_quay'),
    dict(id='chop', suits=['steak_house', 'american', 'diner', 'breakfast'], wall='#2c3a33', wall2='#6a4a30', rug='#33241c', wood='#7a5236', floor='#96704e', metal='#1a1918', seat='#2f4a3a', ceil={'lib': 'tin_ceiling', 'tint': '#b79a68', 'size': 0.61}, brass='#a37c3e', curtain='#2f4a3a', swap={'steak_ring': 'chandelier_old'}, nameBack='#22302a', nameInk='#e6d3a0', letters=4, art1='horses', art2='dogs', art3='cuts', art4='prairie', art5='bull', art6='photo_summit'),
    dict(id='modern', suits=['american', 'seafood', 'steak_house', 'cafe'], wall='#c9c3b8', wall2={'lib': 'concrete_wall', 'tint': '#a9a59e', 'size': 2.16}, rug='#3b3a3a', wood='#4a3a30', floor={'lib': 'wood_floor_dark', 'tint': '#b9a48c', 'size': 1.7}, metal='#121214', seat='#9a5f36', ceil='#ded9cf', beam='#2b2623', front='#26211e', top={'lib': 'marble_gold', 'tint': '#ffffff', 'size': 0.344}, brass='#6f7276', curtain='#3a3a3c', swap={'steak_ring': 'chandelier_globes'}, nameBack='#141416', nameInk='#f2ede2', letters=3, art1='photo_wharf', art2='photo_pines', art3='arcs', art4='photo_lake', art5='photo_alley', art6='photo_grove')]

BACK = 10.2      # the wall with the kitchen, the wine and the way out
FACE, TOP = -2.5, 1.09      # the front of the bar, how high it is
BAR = (2.35, 7.1)      # from where to where it goes
BOOTHS = (2.75, 5.2, 7.65)

SIZES = dict(chair_tufted=(0.43, 0.58, 0.97), stool_leather=(0.46, 0.56, 1.04), armchair_leather=(0.82, 0.84, 0.86), table_side=(0.4, 0.4, 0.5), host_stand=(0.55, 0.45, 1.15), candle_lamp=(0.09, 0.09, 0.2), salt_pepper=(0.11, 0.06, 0.12), menu_stack=(0.24, 0.33, 0.06), tw_wine=(0.09, 0.09, 0.22), tw_rocks=(0.08, 0.08, 0.09), tw_water=(0.07, 0.07, 0.12), napkin=(0.1, 0.2, 0.02), tw_knife_steak=(0.02, 0.23, 0.01), tw_fork=(0.03, 0.2, 0.02), vase_small=(0.08, 0.08, 0.24), vase_flowers=(0.25, 0.25, 0.45),
    liquor_row=(0.9, 0.12, 0.33), wine_row=(0.8, 0.1, 0.32), shaker=(0.09, 0.09, 0.24), bar_tools=(0.4, 0.25, 0.2), bar_mat=(0.45, 0.2, 0.01), beer_tap=(0.5, 0.2, 0.5), glass_rack=(0.6, 0.3, 0.2, -0.2), till=(0.26, 0.2, 0.3), decanter=(0.2, 0.2, 0.3), ice_bucket=(0.24, 0.24, 0.85), plate_stack=(0.28, 0.28, 0.2), bowl_stack=(0.2, 0.2, 0.2), heat_lamp=(0.6, 0.15, 0.4, -0.4), stove_range=(0.9, 0.8, 0.95), griddle=(0.8, 0.7, 0.95), prep_table=(1.5, 0.7, 0.9), pot_stock=(0.34, 0.34, 0.3), carafe=(0.1, 0.1, 0.26), bread_basket=(0.26, 0.2, 0.09),
    chandelier=(0.9, 0.9, 0.5, -0.5), sconce_shade=(0.2, 0.2, 0.3), plant_palm=(0.9, 0.9, 1.8), extinguisher=(0.17, 0.2, 0.52), umbrella_stand=(0.26, 0.26, 0.8), high_chair=(0.5, 0.52, 0.92), mirror_round=(0.7, 0.05, 0.7, -0.35), books_stack=(0.24, 0.18, 0.14), rug_persian=(1.7, 2.4, 0.01), marble_bust=(0.3, 0.3, 0.5), clock=(0.32, 0.05, 0.32, -0.16), sideboard_dark=(1.02, 0.53, 0.9), lamp_ball=(0.15, 0.14, 0.25))


def build(K):
    w, d, h = K.w / 2, K.d, K.h; f = P.fixtures(K)
    m = dict(K=K, T=At(K), f=f, w=w, d=d, h=h, rnd=K.rnd, wall=K.mat('plaster_smooth', tint='#3a4038', slot='wall', rough=0.9), wood=K.mat('wood_oak', tint='#6b4128', slot='wood', coat=0.35, rough=0.8), floor=K.mat('wood_herringbone', tint='#8a6446', rough=0.9, slot='floor'), rug=K.mat('wool', tint='#4a2a26', size=0.5, slot='rug'), white=K.paint('#d9cfbd', 0.85), ceil=K.paint('#d9cfbd', 0.85, slot='ceil'), wall2=K.mat('plaster_smooth', tint='#3a4038', slot='wall2|wall', rough=0.9), beam=K.mat('wood_oak', tint='#6b4128', slot='beam|wood', coat=0.35, rough=0.8), panel=K.mat('wood_oak', tint='#6b4128', slot='panel|wood', coat=0.35, rough=0.8), front=K.mat('wood_oak', tint='#6b4128', slot='front|wood', coat=0.35, rough=0.8), seat=K.mat('leather', tint='#5c2422', slot='seat'), brass=f['brass'], iron=K.paint('#17171a', 0.4, 0.6, slot='metal'), dark=K.paint('#0e0d0d', 0.7),
        marble=K.mat('marble_dark', slot='top'), pale=K.mat('marble_white'), steel=K.paint('#b5b7b9', 0.3, 1.0), cloth=K.mat('linen', tint='#f4f1ea', slot='cloth'), strip=K.glow('#ffc987', 7), tile=K.mat('tile_glazed', tint='#eeeae0', slot='tile'), glass=K.glass('#f0f6f3', 0.01), mirror=K.paint('#d8d3c8', 0.06, 1.0))
    P.ghosts(K, dict(P.LAID, **SIZES))
    for part in (shell, bar, fire, booths, middle, entry, cellar, kitchen, passage, overhead): part(**m)
    ways(K); P.wear(K); P.tidy(K)
    K.cam('a', (1.75, 0.5, 1.6), (-0.6, 8.0, 1.25), 19); K.cam('b', (1.35, 9.3, 1.6), (-1.2, 0.6, 1.15), 19); K.cam('c', (3.75, 5.75, 1.18), (-2.8, 5.4, 1.35), 22); K.cam('d', (-1.6, 6.4, 1.5), (-4.4, 3.9, 1.55), 28); K.cam('e', (-1.6, 6.9, 1.35), (-4.3, 9.0, 1.1), 26); K.cam('f', (0.4, 6.8, 1.5), (0.6, 11.4, 1.5), 26)


def shell(K, T, w, d, h, wall, wall2, wood, panel, ceil, floor, rug, white, tile, dark, **_):
    for n, x0, y0, x1, y1, mat in (('floor', -w, 0, w, BACK, floor), ('floor_way', 2.3, BACK, 3.6, d, floor), ('floor_kitchen', -w, BACK, -1.15, d, K.mat('tile_cotto', tint='#8d8078', size=1.4)), ('floor_cellar', -1.15, BACK, 2.3, 11.7, floor)): P.sheet(K, n, x0, y0, x1, y1, 0, mat)
    T.box('rug', -0.72, 2.1, 0, 1.72, 8.75, 0.009, rug, 0.004); [T.quad('border', [(x0, y0, 0.0095), (x1, y0, 0.0095), (x1, y1, 0.0095), (x0, y1, 0.0095)], K.mat('wool', tint='#a5865a', size=0.5)) for x0, y0, x1, y1 in ((-0.6, 2.22, 1.6, 2.27), (-0.6, 8.58, 1.6, 8.63), (-0.6, 2.27, -0.55, 8.58), (1.55, 2.27, 1.6, 8.58))]
    for n, x0, y0, x1, y1, z in (('ceil', -w, 0, w, BACK, h), ('ceil_kitchen', -w, BACK, -1.15, d, 3.0), ('ceil_cellar', -1.15, BACK, 2.3, 11.7, 2.75), ('ceil_way', 2.3, BACK, 3.6, d, 2.7)): P.sheet(K, n, x0, y0, x1, y1, z, white if 'kitchen' in n else ceil, False)
    P.front_wall(K, wall); L, R = At(K, -w, 0, 90), At(K, w, 0, 270); A = At(K, 0, BACK)
    P.wall(A, 'back', -w, w, h, wall2, [(-4.05, -2.75, 1.08, 1.78), (-2.42, -1.32, 0, 2.12), (-0.98, 2.14, 0.0, 2.6), (2.5, 3.4, 0, 2.3)], back=white, t=0.18, jamb=wood)
    # paneling to the height of the doors, a rail and wall above it
    side = [(0.1, 0.42), (0.47, 0.93)]
    P.panels(R, -BACK, 0, 0, 2.3, panel, 12, side, rail=0.13, thick=0.03, mold=0.022); R.face('right', -BACK, 2.3, 0, h, 0, wall); P.along(R, 'rail', -BACK, 0, 2.28, P.RAIL, panel, -0.02); P.along(R, 'skirt', -BACK, 0, 0, SKIRT, panel, -0.03)
    L.face('left', 0, 0, BACK, h, 0, wall); P.panels(L, 0, BAR[0] - 0.35, 0, 2.3, panel, 2, side, rail=0.13, thick=0.03, mold=0.022); P.along(L, 'rail', 0, BAR[0] - 0.35, 2.28, P.RAIL, panel, -0.02); P.along(L, 'skirt', 0, BAR[0] - 0.35, 0, SKIRT, panel, -0.03)
    for a0, a1, n in ((-w, -4.14, 1), (3.49, w, 1)): P.panels(A, a0, a1, 0, 2.3, panel, n, side, rail=0.11, thick=0.03, mold=0.022)
    P.panels(A, -4.14, -2.66, 0, 1.0, panel, 2, ((0.14, 0.88),), rail=0.11, thick=0.03, mold=0.022); P.panels(A, -4.14, -2.66, 1.86, 2.3, panel, 1, ((0.2, 0.82),), rail=0.11, thick=0.03, mold=0.022); [P.panels(A, a0, a1, 0, 2.3, panel, 1, side, rail=0.05, thick=0.03, mold=0.01) for a0, a1 in ((-2.66, -2.51), (-1.23, -1.07), (2.23, 2.41))]
    P.casing(A, -4.05, -2.75, 1.78, wood, -0.0, 1.08, sill=True); P.casing(A, -2.42, -1.32, 2.12, wood, -0.0); P.casing(A, 2.5, 3.4, 2.3, wood, -0.0)
    [P.along(q, 'crown', *r, h - 0.13, CROWN, wood) for q, r in ((L, (0, BACK)), (R, (-BACK, 0)), (A, (-w, w)), (At(K, 0, 0, 0), (-w, w)))]; p, q = K.front['door']; G = At(K, 0, 0, 0); P.along(G, 'skirt', -w, -q, 0, SKIRT, wood); P.along(G, 'skirt', -p, w, 0, SKIRT, wood)
    y = BACK + 0.18; K.wall([(q, 0), (w, 0), (w, d), (-w, d), (-w, 0), (p, 0)])
    for x, hh, y1, z1, mat in ((-1.15, 270, d, 3.0, white), (2.3, 90, d, 2.7, wall2), (3.6, 270, d, 2.7, wall2)): s = 1 if hh == 90 else -1; a = sorted((s * y, s * y1)); At(K, x, 0, hh).face('inner', a[0], 0, a[1], z1, 0, mat); K.wall([(x, y), (x, y1)])
    L.face('inner', BACK, 0, d, 3.0, 0, tile); E = At(K, 0, d); E.face('rear', -w, 0, -1.15, 3.0, 0, tile); E.face('rear', 2.3, 0, 3.6, 2.7, 0, wall2); T.box('mat', 1.3, 0.12, 0, 2.6, 1.02, 0.008, K.paint('#1e1c1b', 0.95), 0.004)


SKIRT = [[0, 0.02], [0.13, 0.02], [0.15, 0.008], [0.16, 0]]
CROWN = [[0, 0.02], [0.018, 0.024], [0.03, 0.045], [0.07, 0.07], [0.1, 0.115], [0.115, 0.13], [0.13, 0.13]]


def bar(K, T, w, wood, front, brass, dark, marble, strip, mirror, seat, glass, steel, iron, rnd, **_):
    y0, y1 = BAR; F = At(K, FACE, 0, 90); deep = 0.66; c = (y0 + y1) / 2
    n = 6; s = (y1 - y0) / n; piece = P.own(K, 'steak_front', lambda A: (P.panels(A, -s / 2, s / 2, 0.12, TOP - 0.05, front, 1, ((0.1, 0.88),), rail=0.12, thick=0.02, mold=0.022), A.box('pilaster', -s / 2 - 0.05, -0.05, 0.0, -s / 2 + 0.05, 0, TOP - 0.05, front, 0.006, 2), A.box('cap', -s / 2 - 0.065, -0.07, TOP - 0.14, -s / 2 + 0.065, 0, TOP - 0.05, front, 0.006, 0), A.box('foot', -s / 2 - 0.065, -0.07, 0.0, -s / 2 + 0.065, 0, 0.14, front, 0.006, 0)))
    [F.put(piece, y0 + (i + 0.5) * s, 0, solid=False) for i in range(n)]; F.box('pilaster', y1 - 0.05, -0.05, 0, y1 + 0.05, 0, TOP - 0.05, front, 0.006, 2); F.box('base', y0, -0.03, 0, y1, 0.02, 0.12, front, 0.004, 0); F.box('back', y0, deep - 0.05, 0.05, y1, deep - 0.02, TOP - 0.05, dark, 0.002)
    for y, hh in ((y0, 180), (y1, 0)): P.panels(At(K, FACE - deep / 2, y, hh), -deep / 2, deep / 2, 0.0, TOP - 0.05, front, 1, ((0.18, 0.88),), rail=0.12, thick=0.02, mold=0.022)
    F.box('top', y0 - 0.1, -0.2, TOP - 0.05, y1 + 0.1, deep, TOP, marble, 0.008); F.box('edge', y0 - 0.1, -0.215, TOP - 0.06, y1 + 0.1, -0.2, TOP + 0.006, brass, 0.004); F.box('strip', y0, -0.06, TOP - 0.058, y1, -0.045, TOP - 0.05, strip, 0); P.strip_light(F, y0, y1, -0.075, TOP - 0.062, 190, 2700, n=3); P.foot_rail(F, y0 + 0.1, y1 - 0.1, 0.17, 0.16, brass)
    T.block(FACE - deep, y0, FACE + 0.1, y1, TOP); T.block(-w, y0 - 0.12, FACE - deep, y0, TOP); T.block(-w, y1, FACE - deep, y1 + 0.12, TOP); G = At(K, (-w + FACE - deep) / 2, y0 - 0.02); g = (FACE - deep + w) / 2; P.panels(G, -g, g, 0, TOP - 0.05, front, 2, ((0.18, 0.88),), rail=0.12, thick=0.03, mold=0.022); G.box('flap', -g, -0.05, TOP - 0.05, g, 0.06, TOP, front, 0.004, 0)
    H = At(K, (-w + FACE - deep) / 2, y1 + 0.02, 0); P.panels(H, -g, g, 0, TOP - 0.05, front, 2, ((0.18, 0.88),), rail=0.12, thick=0.03, mold=0.022); H.box('flap', -g, -0.05, TOP - 0.05, g, 0.06, TOP, front, 0.004, 0)
    for i, y in enumerate((2.72, 3.5, 4.2, 5.0, 5.72, 6.42)): t = 'c%d' % (i + 1); K.mark('table', FACE - 0.02, y, TOP, 0, id=t, w=0.4, d=0.6); P.seat(K, 'stool_leather', FACE + 0.46, y, 270 + (0, 0, 14, 0, -4, 24)[i], t, [FACE - 0.0, y], [FACE + 1.02, y], 'stool', 0.76, (0.02, 5)); K.put('bar_mat', FACE + 0.02, y, TOP, h=270, solid=False) if i in (1, 4) else None
    # behind: a cupboard as long as the bar, three bays with mirrors, and steps of light under the bottles
    B = At(K, -w, 0, 90); P.cabinet(At(K, -w + 0.55, 0, 90), y0, y1, 0, 0.9, 0.55, wood, brass, [(1, 'pair'), (0.7, 'drawers'), (1, 'pair'), (0.7, 'drawers'), (1, 'pair')], toe_mat=dark, pull='knob'); B.box('top', y0 - 0.02, -0.575, 0.9, y1 + 0.02, 0, 0.94, marble, 0.004); B.block(y0, -0.55, y1, 0, 0.94); xs = [y0 + 0.02, y0 + 1.6, y1 - 1.6, y1 - 0.02]
    for x in xs: B.box('post', x - 0.07, -0.3, 0.94, x + 0.07, 0, 2.72, wood, 0.006, 2); B.box('capital', x - 0.1, -0.33, 2.58, x + 0.1, 0, 2.72, wood, 0.008, 0); B.box('plinth', x - 0.09, -0.32, 0.94, x + 0.09, 0, 1.06, wood, 0.006, 0)
    B.box('beam', y0 - 0.12, -0.36, 2.72, y1 + 0.12, 0, 2.95, wood, 0.008, 0); P.along(B, 'crown', y0 - 0.12, y1 + 0.12, 2.92, CROWN, wood, -0.34)
    for a, b in zip(xs, xs[1:]):
        a, b = a + 0.07, b - 0.07; B.face('mirror', a, 0.94, b, 2.72, -0.012, mirror)
        for j, z in enumerate((1.0, 1.42, 1.84, 2.26)):
            dp = 0.27; B.box('shelf', a, -dp, z - 0.02, b, -0.014, z, glass_shelf(K), 0.002); B.box('glow', a, -dp - 0.004, z - 0.02, b, -dp + 0.004, z - 0.002, strip, 0); P.strip_light(B, a, b, -0.16, z + 0.002, 330, 2750, down=False, n=1)
            if j == 3: continue
            B.put('liquor_row', (a + b) / 2, -0.15, z, 180, solid=False); [B.put('liquor_' + rnd.choice('acegj'), q, -0.13 + rnd.uniform(-0.04, 0.03), z, rnd.uniform(160, 200), solid=False) for q in (a + 0.07, a + 0.165, b - 0.165, b - 0.07) if rnd.random() < 0.55]
    [B.put('wine_row', (a + b) / 2 + q, -0.15, 2.26, 180, solid=False) for a, b in ((xs[0], xs[1]), (xs[2], xs[3])) for q in (-0.3,)]
    # what lies about on a bar
    for n, y, o, z, hh in (('bar_tools', 4.8, 0.45, TOP, 90), ('shaker', 4.42, 0.5, TOP, 0), ('till', 6.8, 0.42, TOP, 270), ('beer_tap', 3.3, 0.36, TOP, 270), ('napkin', 5.24, 0.02, TOP, 262)): K.put(n, FACE - o, y, z, h=hh, solid=False)
    for n, y, o, hh in (('decanter', 3.0, 0.3, 0), ('carafe', 5.5, 0.28, 0), ('tw_rocks', 4.2, 0.34, 0), ('tw_rocks', 4.3, 0.28, 0), ('tw_rocks', 4.4, 0.35, 0), ('tw_wine', 6.4, 0.3, 0), ('tw_wine', 6.52, 0.36, 0), ('tw_wine', 6.54, 0.24, 0)): B.put(n, y, -o, 0.94, hh, solid=False)
    [K.put('glass_rack', FACE - 0.34, y, 2.4, h=90, solid=False) for y in (3.2, 3.9, 5.5, 6.2)]; F.box('canopy', y0 + 0.2, 0.12, 2.4, y1 - 0.2, 0.58, 2.52, wood, 0.008, 0); [F.pipe('rod', [(y, 0.35, 2.52), (y, 0.35, 3.6)], 0.012, brass, 8, 1) for y in (y0 + 0.5, c, y1 - 0.5)]
    [P.candle(K, FACE - 0.1, y, TOP, 'candle_lamp') for y in (3.1, 5.36)]; K.mark('stand', -3.6, 3.7, 0, 90, role='bartender'); K.mark('stand', -3.6, 5.9, 0, 270, role='bartender'); K.mark('idle', FACE + 1.35, 4.8, 0, 270, role='bar'); K.mark('order', FACE + 0.62, 7.02, TOP, 270, at=[FACE - 0.1, 6.95])


def glass_shelf(K): return K.paint('#e9dcc2', 0.15, coat=0.4, name='shelf_glass')


def fire(K, T, w, wood, pale, brass, dark, seat, iron, rnd, **_):      # an open fire, and two chairs before it
    y = 8.62; B = At(K, -w + 0.34, y, 90); W = 0.84; stone = pale; B.box('breast', -W, 0.0, 0.86, W, 0.34, 2.9, wood, 0.006, 2, caps=(1, 0)); [B.box('breast', s * 0.5, 0.0, 0, s * W, 0.34, 0.86, wood, 0.0, 2, caps=(0, 0)) for s in (-1, 1)]; P.panels(B, -W, W, 1.3, 2.9, wood, 1, ((0.08, 0.92),), rail=0.12, thick=0.012, mold=0.02)
    for s in (-1, 1): B.box('jamb', s * 0.5, -0.05, 0.05, s * 0.74, 0, 1.08, stone, 0.006)
    B.box('head', -0.74, -0.05, 0.86, 0.74, 0, 1.08, stone, 0.006); B.box('mantel', -0.92, -0.17, 1.12, 0.92, 0, 1.18, wood, 0.008, 0); [B.box('cornice', -a, -b, z0, a, 0, z1, wood, 0.004, 0) for a, b, z0, z1 in ((0.77, 0.07, 1.03, 1.062), (0.81, 0.1, 1.062, 1.092), (0.86, 0.135, 1.092, 1.122))]; B.box('hearth', -0.86, -0.42, 0, 0.86, 0, 0.05, stone, 0.006)
    q = [(-0.5, 0.05), (0.5, 0.05), (0.5, 0.86), (-0.5, 0.86)]; B.mesh('box', [(x, -0.002, z) for x, z in q] + [(x * 0.74, 0.26, z if z < 0.1 else 0.74) for x, z in q], [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)], K.paint('#1a1412', 0.95))
    [B.turn('log', [[0.0, -0.24], [0.045, -0.235], [0.05, 0.22], [0.0, 0.23]], dx, 0.12 + dy, z, K.paint('#2d1c13', 0.95), 9, 0) for dx, dy, z in ((0.0, 0.03, 0.13), (0.04, -0.06, 0.12), (-0.02, -0.01, 0.21))]; [B.box('ember', a - 0.03, 0.12 + b, 0.055, a + 0.03, 0.17 + b, 0.085, K.glow('#ff5a12', 7), 0.004) for a, b in [(rnd.uniform(-0.25, 0.25), rnd.uniform(-0.08, 0.05)) for _ in range(9)]]
    B.pipe('bar', [(-0.32, 0.02, 0.1), (0.32, 0.02, 0.1)], 0.01, iron, 8, 1); [B.pipe('dog', [(s * 0.28, 0.2, 0.1), (s * 0.28, 0.0, 0.1), (s * 0.28, -0.01, 0.26)], 0.011, iron, 8, 1) for s in (-1, 1)]; B.block(-0.92, -0.3, 0.92, 0.34, 3.0); v = B.p(0, 0.1); P.fire(K, v.x, v.y, 0.12, 90, 0.62, 0.42); v = B.p(0, -0.06); K.lamp('panel', v.x, v.y, 0.42, lm=900, k=1900, w=0.6, d=0.3, aim=(0.5, y, 0.5))
    P.board(B, 'art2', 0, 2.05, 0.86, 1.06, brass, b=-0.012, frame=0.06, deep=0.05); light(B, 0, 2.7, brass, K); [P.candle(K, *B.xy(a, -0.09), 1.18, 'candle_taper') for a in (-0.7, 0.62)]; B.put('clock', 0.0, -0.05, 1.36, solid=False)
    K.mark('table', -3.02, y + 0.02, 0.55, 0, id='f1', w=0.55, d=0.45); K.put('table_side', -3.02, y + 0.02); W_.put(K, 'book_open', -3.0, y + 0.03, 0.551, 40)
    for s, hh in ((-1, 292), (1, 248)): P.seat(K, 'armchair_leather', -2.72, y + s * 0.74, hh, 'f1', [-3.16, y + 0.02 + s * 0.15], [-2.05, y + s * 0.9], 'sofa', 0.44, (0.03, 3))


def light(A, a, c, brass, K, wide=0.42, lm=700):      # a brass lamp over a picture
    A.pipe('arm', [(a, 0.034, c), (a, -0.1, c + 0.05), (a, -0.17, c + 0.02)], 0.006, brass, 8, 4); A.turn('hood', [[0.0, -wide / 2], [0.02, -wide / 2], [0.02, wide / 2], [0, wide / 2]], a, -0.18, c, brass, 12, 0); A.box('tube', a - wide / 2 + 0.01, -0.186, c - 0.021, a + wide / 2 - 0.01, -0.174, c - 0.016, K.glow('#ffd9a0', 7), 0); A.lamp('spot', a, -0.19, c - 0.025, aim=(a, 0.0, c - 0.75), lm=lm, k=2800, deg=130, soft=0.8, r=0.03)


def booths(K, w, seat, wood, dark, brass, cloth, rnd, **_):
    u = P.own(K, 'booth_round', lambda A: P.booth_u(A, 2.16, 1.58, seat, wood, dark), solid=[[-1.08, -0.6, 1.08, 0, 1.25], [-1.08, -1.6, -0.5, -0.6, 1.25], [0.5, -1.6, 1.08, -0.6, 1.25]]); table = P.own(K, 'booth_table', lambda A: (P.cloth_drop(A, 0.54, 0.76, cloth, 0.26, 9), A.turn('foot', [[0.27, 0], [0.27, 0.015], [0.05, 0.05], [0.045, 0.7]], 0, 0, 0, dark, 18)), solid=[[-0.42, -0.42, 0.42, 0.42, 0.76]])
    R = At(K, w - 0.035, 0, 270); q = 1.08
    for i, y in enumerate(BOOTHS):
        R.put(u, -y, 0); c = -q; x, _y = R.xy(-y, c); K.put(table, x, y, h=90); t = 'b%d' % (i + 1); K.mark('table', x, y, 0.76, 0, id=t, r=0.54)
        for a in (-100, -52, 52, 100): t0 = math.radians(a); dx, dy = math.cos(t0), -math.sin(t0); P.seat(K, None, x + 0.78 * dx, y + 0.78 * dy, (270 + a) % 360, t, [x + 0.36 * dx, y + 0.36 * dy], [w - 1.96, y + (0.6 if dy > 0 else -0.6)], 'booth', 0.49)
        P.scatter(K, x, y, 0.763, [('candle_lamp', 0.05, 0.0), ('salt_pepper', 0.14, 0.12, 60)])
        P.board(R, ('art1', 'art3', 'art4')[i], -y, 1.83, (1.2, 0.92, 1.2)[i], (0.8, 0.92, 0.8)[i], (brass, wood, brass)[i], b=-0.03, frame=0.06, deep=0.05); light(R, -y, 2.42, brass, K, 0.5, 850)
    # between the last booth and the way out: a sideboard for those who serve
    R.put('sideboard_dark', -9.48, -0.3, solid=True); [R.put(n, a, b, 0.9, hh, solid=False) for n, a, b, hh in (('menu_stack', -9.82, -0.3, 176), ('bread_basket', -9.45, -0.32, 0), ('carafe', -9.18, -0.36, 0), ('carafe', -9.1, -0.24, 0), ('lamp_ball', -9.62, -0.18, 0))]; v = R.p(-9.62, -0.18); K.lamp('bulb', v.x, v.y, 1.09, lm=90, k=2500, r=0.05)
    lamp = sconce(K, brass)
    for y in (1.35, 3.97, 6.42, 8.86): R.put(lamp, -y, 0.0, 1.78, solid=False); v = R.p(-y, -0.12); K.lamp('bulb', v.x, v.y, 1.94, lm=560, k=2750, r=0.04)


def sconce(K, brass): return P.own(K, 'steak_sconce', lambda A: (A.turn('rose', [[0.05, 0], [0.05, 0.01], [0.03, 0.02], [0, 0.022]], 0, 0, 0, brass, 18, 1), A.pipe('arm', [(0, -0.01, 0), (0, -0.08, -0.035), (0, -0.12, 0.0), (0, -0.12, 0.07)], 0.007, brass, 8, 4), A.turn('cup', [[0.0, 0.06], [0.028, 0.066], [0.032, 0.078], [0.012, 0.082]], 0, -0.12, 0, brass, 16), A.turn('shade', [[0.092, 0.11], [0.062, 0.24]], 0, -0.12, 0, K.glow('#ffcf94', 1.7), 22), A.turn('shade_in', [[0.061, 0.239], [0.091, 0.111]], 0, -0.12, 0, K.glow('#fff0d2', 4.5), 22)))


def middle(K, T, cloth, dark, brass, rnd, **_):      # tables under white cloths, each in its own pool of light
    table = P.own(K, 'cloth_square', lambda A: (P.cloth_drop(A, 0.45, 0.755, cloth, 0.3, 10, True), A.box('foot', -0.2, -0.2, 0, 0.2, 0.2, 0.03, dark, 0.008), A.box('post', -0.045, -0.045, 0.03, 0.045, 0.045, 0.7, dark, 0.004)), solid=[[-0.45, -0.45, 0.45, 0.45, 0.76]]); x = 0.5
    for t, y in (('m1', 2.93), ('m3', 8.17)):
        K.put(table, x, y, h=180); K.mark('table', x, y, 0.757, 0, id=t, w=0.9, d=0.9); P.candle(K, x, y, 0.757, 'candle_lamp')
        for a in (0, 90, 180, 270): s, c = math.sin(math.radians(a)), math.cos(math.radians(a)); P.seat(K, 'chair_tufted', x - s * 0.72, y - c * 0.72, a, t, [x - s * 0.27, y - c * 0.27], loose=(0.02, 4)); P.laid(K, x - s * 0.27, y - c * 0.27, 0.757, a, 'tw_knife_steak')
    y = 5.57; [K.put(table, x, y + s * 0.45, h=180) for s in (-1, 1)]; K.mark('table', x, y, 0.757, 0, id='m2', w=0.9, d=1.8); P.scatter(K, x, y, 0.757, [('candle_lamp', 0.0, -0.42), ('candle_lamp', 0.03, 0.44), ('vase_flowers', 0.0, 0.02), ('salt_pepper', 0.0, 0.24, 80)])      # two of them put together for six; one chair was left as its guest got up
    for s in (-1, 1):
        for q in (-0.6, 0.0, 0.6): out = (s, q) == (-1, 0.6); P.seat(K, 'chair_tufted', x + s * (0.84 if out else 0.72), y + q, 270 if s > 0 else 90, 'm2', [x + s * 0.27, y + q], loose=(0.025, 20 if out else 5)); None if out else P.laid(K, x + s * 0.27, y + q, 0.757, 270 if s > 0 else 90, 'tw_knife_steak')


def entry(K, T, w, wood, brass, f, seat, iron, **_):
    K.put('host_stand', 0.72, 1.0, h=96); K.mark('stand', 0.14, 1.02, 0, 92, role='host'); K.mark('idle', 1.32, 1.3, 0, 262, role='queue', n=0); K.mark('idle', 2.0, 1.25, 0, 280, role='queue', n=1); K.put('menu_stack', 0.72, 0.88, 1.16, h=98, solid=False)
    x = -3.0; K.put('table_side', x, 0.92); K.mark('table', x, 0.92, 0.55, 0, id='w1', w=0.55, d=0.45); P.candle(K, x + 0.02, 0.98, 0.551, 'candle_lamp')
    for s, hh in ((-1, 78), (1, 284)): P.seat(K, 'armchair_leather', x + s * 0.82, 0.86, hh, 'w1', [x + s * 0.12, 0.9], [x + s * (0.8 if s > 0 else -0.1), 1.64], 'sofa', 0.44, (0.03, 4))
    x, y = -1.32, 0.92; K.put('cloth_square', x, y, h=180); K.mark('table', x, y, 0.757, 0, id='w2', w=0.9, d=0.9); P.candle(K, x, y - 0.1, 0.757, 'candle_lamp'); [P.seat(K, 'chair_tufted', x + s * 0.7, y, 270 if s > 0 else 90, 'w2', [x + s * 0.27, y], [x + s * 0.72, y + 0.62] if s < 0 else [x + s * 0.78, y + 0.68], loose=(0.02, 4)) for s in (-1, 1)]
    R = At(K, w - 0.03, 0, 270); R.box('bench', -1.75, -0.45, 0.38, -0.4, 0, 0.42, wood, 0.004, 0); [R.box('leg', q - 0.03, -0.43, 0, q + 0.03, -0.02, 0.38, wood, 0.004, 2) for q in (-1.7, -0.45)]; P.pillow(R, 'pad', -1.74, -0.44, 0.42, -0.41, -0.01, 0.49, seat, 0.03, (0, 0.003, 0.012), (8, 4, 1)); R.block(-1.75, -0.45, -0.4, 0, 0.5); [P.hook(R.at(0, 0), f, q, 1.72) for q in (-1.5, -1.2, -0.9, -0.6)]; K.put('umbrella_stand', 3.15, 0.28); K.put('plant_palm', -4.12, 1.76, h=40)


def cellar(K, T, w, iron, strip, wood, glass, brass, floor, rnd, **_):      # the room of the wine, behind glass
    A = At(K, 0, BACK); x0, x1, y1 = -1.15, 2.3, 11.7; P.grid_window(A.at(0, 0.03), -0.98, 0.2, 0.0, 2.6, iron, 2, [0.36, 0.72], glass=K.glass('#eef5f2', 0.01)); P.grid_window(A.at(0, 0.03), 0.2, 0.96, 0.0, 2.6, iron, 1, [0.36, 0.72], glass=K.glass('#eef5f2', 0.01), frame=0.055); P.grid_window(A.at(0, 0.03), 0.96, 2.14, 0.0, 2.6, iron, 2, [0.36, 0.72], glass=K.glass('#eef5f2', 0.01)); A.pipe('pull', [(0.88, 0.03, 0.85), (0.88, -0.07, 0.85), (0.88, -0.07, 1.35), (0.88, 0.03, 1.35)], 0.011, brass, 8, 1); A.block(-0.98, 0, 2.14, 0.18, 2.6)
    B = At(K, 0, y1); B.face('rear', x0, 0, x1, 2.75, 0, wood); At(K, x0, 0, 90).face('side', BACK + 0.18, 0, y1, 2.75, 0, wood); At(K, x1, 0, 270).face('side', -y1, 0, -BACK - 0.18, 2.75, 0, wood)
    rows = [P.own(K, 'cellar_row_%d' % i, lambda C, i=i: (P.lying(C, 9, 0.12, i), C.box('slat', -0.545, -0.06, -0.012, 0.545, -0.04, 0, wood, 0.002, 0), C.box('slat', -0.545, 0.0, -0.012, 0.545, 0.02, 0, wood, 0.002, 0))) for i in range(3)]
    for k in range(3):
        c = x0 + 0.6 + k * 1.125; [B.box('post', c + s * 0.555 - 0.012, -0.3, 0, c + s * 0.555 + 0.012, 0, 2.6, wood, 0.002, 2) for s in (-1, 1)]
        for j in range(15):
            z = 0.1 + j * 0.162
            if rnd.random() < 0.07: continue
            B.put(rows[(k * 2 + j) % 3], c, -0.12, z, solid=False)
    for x, hh, s in ((x0, 90, 1), (x1, 270, -1)):
        S = At(K, x, 0, hh)
        for j in range(15):
            if j % 5 != 3: S.put(rows[j % 3], s * (BACK + 0.72), -0.12, 0.1 + j * 0.162, solid=False)
    for x in (-0.6, 0.55, 1.75): B.box('strip', x - 0.45, -0.36, 2.735, x + 0.45, -0.345, 2.745, strip, 0); K.lamp('panel', x, y1 - 0.42, 2.72, lm=1400, k=3000, w=0.9, d=0.03, aim=(x, y1 - 0.02, 0.9))
    for x in (0.2, 0.96): K.lamp('panel', x, BACK + 0.2, 1.25, lm=650, k=2900, w=0.03, d=2.1, aim=(x + (0.3 if x > 0.5 else -0.3), y1, 1.2))      # upright strips behind the frames of the glass: the necks shine down to the lowest row
    K.lamp('spot', 0.58, BACK + 0.75, 2.7, lm=600, k=2900, deg=95, soft=0.8, aim=(0.58, BACK + 0.8, 0)); T.turn('stand', [[0.2, 0], [0.2, 0.02], [0.04, 0.05], [0.035, 0.98], [0.26, 1.0], [0.26, 1.04], [0.0, 1.04]], 0.58, BACK + 0.8, 0, wood, 20); K.put('decanter', 0.5, BACK + 0.8, 1.04, solid=False); [K.put('tw_wine', 0.68, BACK + 0.72 + q * 0.1, 1.04, solid=False) for q in (0, 1)]


def kitchen(K, T, w, d, wood, brass, steel, tile, f, iron, strip, rnd, **_):      # two doors that swing, and a window where the plates come through
    A = At(K, 0, BACK); steel_ = steel
    for a0, a1, hg in ((-2.42, -1.87, 'l'), (-1.87, -1.32, 'r')): P.door(A, a0, a1, 2.12, wood, steel_, None, b=0.04, glass=0.13, kick=0.32, lever=False, plate=True, hinge=hg, closer=False)
    A.box('sill', -4.09, -0.16, 1.04, -2.71, 0.5, 1.08, steel_, 0.004); [A.put('heat_lamp', x, 0.42, 2.4, solid=False) for x in (-3.75, -3.05)]; A.box('lamp_rail', -4.08, 0.402, 2.4, -2.72, 0.438, 2.436, iron, 0.002); [A.pipe('lamp_rod', [(x, 0.42, 2.43), (x, 0.42, 3.0)], 0.007, iron, 8, 1) for x in (-4.0, -2.8)]; [K.lamp('spot', x, BACK + 0.42, 1.56, lm=420, k=2500, deg=100, soft=0.6, r=0.04, aim=(x, BACK + 0.42, 0)) for x in (-3.75, -3.05)]; [A.put('plate_stack', x, 0.32, 1.08, solid=False) for x in (-3.95, -3.62)]; A.put('bowl_stack', -2.9, 0.34, 1.08, solid=False)
    E = At(K, 0, d); [E.put(n, x, -q) for n, x, q in (('griddle', -4.0, 0.4), ('stove_range', -3.05, 0.42), ('stove_range', -2.12, 0.42))]; E.prism('hood', 0, [(-1.0, 1.95), (-1.0, 2.12), (-0.35, 2.7), (0, 2.7), (0, 1.95)], -4.5, -1.6, steel_, 0.006); K.lamp('panel', -3.1, d - 0.5, 1.93, lm=2600, k=3900, w=2.4, d=0.25); K.put('pot_stock', -2.755, d - 0.595, 0.89, solid=False); K.mark('steam', -2.755, d - 0.595, 1.24); K.mark('steam', -4.0, d - 0.45, 1.05)
    T.box('panel', -3.6, 11.6, 2.97, -2.2, 11.9, 3.0, K.glow('#f3f6ff', 4.5), 0); K.lamp('panel', -2.9, 11.75, 2.96, lm=4200, k=4200, w=1.4, d=0.3); K.mark('stand', -3.45, BACK + 0.85, 0, 180, role='cook'); K.mark('stand', -2.95, d - 1.15, 0, 0, role='cook')


def passage(K, T, d, wood, brass, f, seat, **_):
    R, L, E = At(K, 3.6, 0, 270), At(K, 2.3, 0, 90), At(K, 2.95, d); [P.door(R, u - 0.4, u + 0.4, 2.05, wood, brass, wood, b=-0.05) for u in (-12.8, -11.5)]; P.board(E, 'art5', 0, 1.6, 0.7, 0.9, brass, frame=0.05, deep=0.04); light(E, 0, 2.18, brass, K, 0.36, 600); P.board(L, 'art6', 12.0, 1.6, 0.9, 0.6, brass, frame=0.04, deep=0.04)
    velvet = K.mat('velvet', tint='#5a1f22', slot='curtain|seat', two=1); A = At(K, 0, BACK - 0.07); P.curtain(A, 2.2, 2.52, 0.03, 2.42, velvet, 4, 0.045); P.curtain(A, 3.38, 3.7, 0.03, 2.42, velvet, 4, 0.045); A.pipe('rod', [(2.12, -0.05, 2.44), (3.78, -0.05, 2.44)], 0.014, brass, 10, 1); [A.box('holder', x - 0.012, -0.068, 2.418, x + 0.012, 0.072, 2.462, brass, 0.002) for x in (2.15, 3.75)]; K.lamp('spot', 2.95, 11.2, 2.66, lm=560, k=2800, deg=100, soft=0.8, aim=(2.95, 11.2, 0)); K.lamp('spot', 2.95, 12.6, 2.66, lm=560, k=2800, deg=100, soft=0.8, aim=(2.95, 12.6, 0))


def overhead(K, T, w, h, beam, white, brass, f, iron, **_):
    ys, xs = [1.55, 3.35, 5.2, 7.05, 8.85], [-2.55, -0.85, 1.85]      # a coffered ceiling
    for y in ys: T.box('beam', -w, y - 0.09, h - 0.2, w, y + 0.09, h, beam, 0.01, 0, caps=(1, 0))
    for x in xs: [T.box('beam', x - 0.09, a + 0.09, h - 0.2, x + 0.09, b - 0.09, h, beam, 0.01, 1, caps=(1, 0)) for a, b in zip([-0.09] + ys, ys + [BACK + 0.09])]
    lens, rim = K.glow('#ffe0b4', 16), K.paint('#15130f', 0.5)
    can = P.own(K, 'steak_spot', lambda A: (A.turn('rim', [[0.034, 0.004], [0.036, -0.004], [0.052, -0.005], [0.054, 0]], 0, 0, 0, brass, 18), A.turn('well', [[0.036, -0.003], [0.03, 0.03]][::-1], 0, 0, 0, rim, 18), A.turn('lens', [[0.0, 0.012], [0.032, 0.0121]][::-1], 0, 0, 0, lens, 14)))
    def spot(x, y, lm, aim=None, deg=34, k=2650): K.put(can, x, y, h - 0.0, solid=False); K.lamp('spot', x, y, h - 0.02, lm=lm * 2.6, k=k + 200, deg=deg, soft=0.55, r=0.03, aim=aim or (x, y, 0))
    for y in (2.93, 5.12, 6.02, 8.17): spot(0.5, y, 620 if y in (2.93, 8.17) else 480, (0.5, y, 0.75), 27)
    for y in BOOTHS: spot(2.75, y, 520, (w - 1.12, y, 0.75), 26)
    for x, y, lm, aim, dg in ((-1.32, 1.0, 420, (-1.32, 0.92, 0.75), 28), (-3.0, 1.0, 320, (-3.0, 0.92, 0.5), 36), (0.72, 0.75, 360, (0.72, 1.12, 1.1), 26), (1.95, 2.2, 300, None, 50), (2.35, 4.2, 260, None, 50), (2.35, 6.4, 260, None, 50), (2.0, 9.3, 380, None, 60), (-1.7, 9.3, 340, None, 60), (-1.7, 8.0, 260, (-2.7, 8.62, 0.4), 44)): spot(x, y, lm, aim, dg)
    for y in (2.9, 3.9, 4.9, 5.9, 6.7): spot(FACE + 0.55, y, 230, (FACE - 0.1, y, TOP), 30)
    for y in (4.05, 6.75): x = 0.5; K.put(chandelier(K, brass), x, y, h, solid=False); [K.lamp('bulb', x + 0.36 * math.cos(a), y + 0.36 * math.sin(a), h - 0.86, lm=300, k=2750, r=0.05) for a in [i * math.pi / 3 for i in range(6)]]
    P.board(At(K, 0, BACK), 'name', 0.58, 2.98, 2.6, 0.5, brass, frame=0.03, deep=0.035); A = At(K, 0, BACK)
    for x, y in ((-3.6, 2.4), (-0.0, 2.4), (3.2, 2.4), (-1.7, 6.1), (3.2, 6.1), (0.0, 9.5), (3.2, 9.5)): P.sprinkler(K, f, x, y, h)
    P.smoke(K, f, 1.2, 4.6, h); P.exit_sign(A, f, 2.95, 2.62); P.speaker(At(K, w, 0, 270), f, -9.8, 3.1); P.speaker(At(K, -w, 0, 90), f, 0.5, 3.1); P.camera(K, f, -3.4, 2.0, h); S = At(K, w - 0.03, 0, 270); P.thermostat(S, f, -9.75, 1.5); P.switch(S, f, -9.75, 1.16, 3); A.put('extinguisher', 4.1, -0.03, 0.92, 180, solid=False); P.vent(At(K, w, 0, 270), f, -1.0, 2.95, 0.6, 0.2, 'dark')


def chandelier(K, brass):      # a ring with six shaded lights
    def make(A):
        A.turn('rose', [[0.0, -0.03], [0.05, -0.03], [0.065, -0.012], [0.065, 0]], 0, 0, 0, brass, 20); A.pipe('rod', [(0, 0, -0.02), (0, 0, -0.95)], 0.008, brass, 8, 1); A.pipe('ring', [(0.36 * math.cos(a), 0.36 * math.sin(a), -0.95) for a in [i * TAU / 24 for i in range(24)]], 0.009, brass, 8, 1, cyclic=True); A.turn('hub', [[0.0, -1.0], [0.02, -0.99], [0.035, -0.965], [0.035, -0.94], [0.014, -0.9]], 0, 0, 0, brass, 16)
        for i in range(6): a = i * math.pi / 3; c, s = math.cos(a), math.sin(a); A.pipe('arm', [(0.02 * c, 0.02 * s, -0.95), (0.36 * c, 0.36 * s, -0.95)], 0.006, brass, 6, 1); A.turn('cup', [[0.012, -0.945], [0.022, -0.935], [0.022, -0.92], [0.01, -0.915]], 0.36 * c, 0.36 * s, 0, brass, 12); A.turn('shade', [[0.06, -0.905], [0.042, -0.79]], 0.36 * c, 0.36 * s, 0, K.glow('#ffcf94', 1.8), 16); A.turn('shade_in', [[0.041, -0.791], [0.059, -0.904]], 0.36 * c, 0.36 * s, 0, K.glow('#fff0d2', 5), 16)
    TAU = 2 * math.pi; return P.own(K, 'steak_ring', make)


def ways(K):
    W = lambda *p, **k: K.mark('way', 0, 0, pts=[list(q) for q in p], **k); L, R, end = -1.3, 2.12, 9.5
    W((1.95, 0.4), (1.98, 1.35), (2.05, 2.0), (R, 3.98), (R, 6.64), (R, 8.5), (2.1, end)); W((1.98, 1.35), (1.4, 1.66), (0.12, 1.62), (L, 1.7), (-2.2, 1.68), (-3.1, 1.68)); W((0.12, 1.62), (0.12, 1.08)); W((L, 1.7), (L, 2.7), (L, 4.2), (L, 5.4), (L, 6.5), (L, 7.7), (L, end), (0.5, end), (2.1, end))
    W((R, 3.98), (0.52, 4.3), (L, 4.2)); W((R, 6.64), (0.52, 6.88), (L, 6.5)); W((2.1, end), (2.95, 9.75), (2.95, 10.8), (2.95, 12.8)); W((L, end), (-1.87, 9.7), (-1.87, 10.7), (-2.4, 11.2), (-3.0, 11.5), (-2.95, 12.4), staff=1); W((-3.0, 11.5), (-3.45, 11.1), staff=1)
    W((L, 7.7), (-3.62, 7.55), (-3.62, 5.9), (-3.62, 3.7), staff=1)
