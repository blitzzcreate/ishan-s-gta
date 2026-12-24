# A trattoria. At the end of the room the oven glows, with the people who work at it behind a counter of marble; on the left a wall of old brick with three arches full of bottles, lit from above, and a long bench below them;
# on the right plaster, pictures and tables for four that stand out from the wall. Dark beams overhead, terracotta underfoot, a candle on every table.
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent)); import parts as P, wares as W_
from parts import At

ROOM = dict(w=9.2, d=13.9, h=3.7, front=dict(glass=[-2.9, 2.9], sill=0.45, head=2.85, door=[1.45, 2.45], hinge='r'), seed=11)
LOOKS = [      # the first is what is written in the script
    dict(id='toscana', suits=['italian', 'pizza', 'mediterranean'], wall='#f0dcb6', wood='#a5774c', floor='#f4e2d2', panel='#3d4a3c', tile='#f4efe4', metal='#1d1c1b', seat='#6a2f22', nameBack='#3a2418', nameInk='#efd9a8', letters=2, ceil='#f3ecdf', beam='#5c4030', top='#ffffff', oven='#b4643a', brass='#b08d4f', art1='village', art2='photo_canal', art3='lemon', art4='scooter', art5='photo_arena', art6='pasta'),
    dict(id='bistro', suits=['french', 'fondue', 'belgian'], wall='#efe6d2', wall2={'lib': 'plaster_lime', 'tint': '#7c2f2c', 'size': 2.0}, wood='#5e3b28', floor={'lib': 'wood_herringbone', 'tint': '#a87f58', 'size': 3.4}, panel='#1f3a34', tile='#efeadd', metal='#6d5836', seat='#5c2024', ceil='#efe7d6', beam='#e8decb', front='#1f3a34', table='#7a5038', top={'lib': 'marble_gray', 'tint': '#ffffff', 'size': 0.64}, oven='#1f3a34', brass='#a88a4e', swap={'trat_dome': 'pendant_glass', 'trat_shade': 'pendant_brass_dome'}, nameBack='#1c332e', nameInk='#e9d49a', letters=0, art1='still', art2='photo_market', art3='flower', art4='arcs', art5='photo_wharf', art6='cup'),
    dict(id='egeo', suits=['greek', 'mediterranean', 'lebanese', 'seafood'], wall='#f5f2ea', wall2={'lib': 'plaster_lime', 'tint': '#f4f0e6', 'size': 2.0}, wood='#b08a62', floor={'lib': 'tile_cotto', 'tint': '#efe0d2', 'size': 2.08}, panel='#2f5d7c', tile='#e6eef0', metal='#2a2d30', seat='#2f5873', ceil={'lib': 'planks_white', 'tint': '#ffffff', 'size': 1.8}, beam='#cdb492', front={'lib': 'planks_white', 'tint': '#ffffff', 'size': 1.8}, table='#c49c70', oven='#f4f1ea', brass='#b7a27a', swap={'trat_dome': 'pendant_rattan'}, nameBack='#f3efe4', nameInk='#22557a', letters=1, art1='boat', art2='photo_boats', art3='olive', art4='gull', art5='harbor', art6='lemon'),
    dict(id='milano', suits=['italian', 'pizza', 'wine'], wall='#d9d4ca', wall2={'lib': 'brick', 'flat': 1, 'tint': '#3a3a3b', 'size': 2.0}, wood='#a57a50', floor={'lib': 'concrete_floor', 'tint': '#d8d2c8', 'size': 3.0}, panel='#2b2d30', tile='#2f4a44', metal='#141416', seat='#8a5a34', ceil='#e8e4dc', beam='#26272a', front='#2b2d30', table='#a57a50', top={'lib': 'marble_dark', 'tint': '#ffffff', 'size': 0.64}, oven='#17181a', brass='#8b8f94', swap={'trat_dome': 'pendant_dome'}, nameBack='#17181a', nameInk='#f1ece0', letters=3, art1='photo_square', art2='scooter', art3='arcs', art4='pasta', art5='photo_alley', art6='photo_sicily'),
    dict(id='iberia', suits=['spanish', 'tapas', 'peruvian', 'mediterranean'], wall='#efe0c4', wall2='#c9a27e', wood='#6b4128', floor={'lib': 'tile_pattern', 'tint': '#f2e6d6', 'size': 0.8}, panel='#7a2a20', tile='#e3c06a', metal='#231c17', seat='#7c3a1e', ceil='#f3e6cf', beam='#3f2a1e', front={'lib': 'tile_pattern', 'tint': '#ffffff', 'size': 0.8}, table='#7d5234', top={'lib': 'tile_cotto', 'tint': '#e7c8ae', 'size': 2.08}, oven='#e3c06a', brass='#8a6a3a', swap={'trat_dome': 'lantern_iron'}, nameBack='#7a2a20', nameInk='#f4dfae', letters=4, art1='photo_sicily', art2='bull', art3='olive', art4='still', art5='photo_rome', art6='flower')]

BRICK = -4.28      # the face of the brick wall: behind it there is room for the bottles
PASS, BACK, KIT = 9.8, 10.2, 1.4      # the counter before the kitchen; the wall beside it; the right end of the kitchen

SIZES = dict(chair_wood=(0.44, 0.48, 0.88), chair_bent=(0.42, 0.46, 0.85), stool_leather=(0.42, 0.46, 0.98), table_square=(0.7, 0.7, 0.74), table_cloth_round=(1.1, 1.1, 0.75), table_cloth_square=(0.9, 0.9, 0.75), host_stand=(0.55, 0.45, 1.15), candle_votive=(0.07, 0.07, 0.08), candle_taper=(0.1, 0.1, 0.28), oil_bottle=(0.14, 0.08, 0.2), salt_pepper=(0.11, 0.06, 0.12), bread_basket=(0.26, 0.2, 0.09), vase_small=(0.08, 0.08, 0.24), vase_branch=(0.4, 0.4, 0.9), menu=(0.23, 0.32, 0.01), menu_stack=(0.24, 0.33, 0.06),
    wine_bottle=(0.076, 0.076, 0.3), wine_bottle_b=(0.082, 0.082, 0.3), wine_bottle_c=(0.076, 0.076, 0.32), tw_wine=(0.08, 0.08, 0.21), tw_water=(0.07, 0.07, 0.12), tw_plate=(0.27, 0.27, 0.03), napkin=(0.1, 0.2, 0.02), tw_fork=(0.03, 0.2, 0.02), tw_knife=(0.02, 0.23, 0.01), plate_stack=(0.28, 0.28, 0.2), plate_stack_small=(0.2, 0.2, 0.16), bowl_stack=(0.2, 0.2, 0.2), pan_copper=(0.3, 0.45, 0.08, -0.45), pot_stock=(0.34, 0.34, 0.3), pot_sauce=(0.22, 0.34, 0.14),
    stove_range=(0.9, 0.8, 0.95), prep_table=(1.5, 0.7, 0.9), fridge_steel=(1.3, 0.8, 2.05), sink_steel=(1.2, 0.6, 0.95), dough_box=(0.6, 0.4, 0.3), pizza_peel=(0.35, 0.05, 1.6), sack_flour=(0.5, 0.35, 0.3), containers=(0.4, 0.3, 0.2), cutting_board=(0.4, 0.28, 0.04), utensils=(0.12, 0.12, 0.34), knife_strip=(0.5, 0.05, 0.3), shelf_wall_steel=(1.2, 0.3, 0.5), till=(0.26, 0.2, 0.3), plant_olive=(0.9, 0.9, 1.8), plant_pot_a=(0.18, 0.18, 0.3), herbs=(0.35, 0.12, 0.2),
    extinguisher=(0.17, 0.2, 0.52), umbrella_stand=(0.26, 0.26, 0.8), coat_stand=(0.45, 0.45, 1.75), high_chair=(0.5, 0.52, 0.92), bench_wood=(1.2, 0.4, 0.46), wine_barrel=(0.6, 0.6, 0.9), crate=(0.5, 0.34, 0.28), mirror_round=(0.7, 0.05, 0.7, -0.35), tray=(0.36, 0.36, 0.02), pillow=(0.45, 0.16, 0.45), radiator=(0.9, 0.2, 0.75))


def build(K):
    w, d, h = K.w / 2, K.d, K.h; f = P.fixtures(K)
    m = dict(K=K, T=At(K), f=f, w=w, d=d, h=h, rnd=K.rnd, brick=K.mat('brick', slot='wall2'), wall=K.mat('plaster_lime', tint='#f0dcb6', slot='wall'), white=K.paint('#f3ecdf', 0.85), ceil=K.paint('#f3ecdf', 0.85, slot='ceil'), panel=K.paint('#3d4a3c', 0.4, slot='panel', coat=0.2), wood=K.mat('wood_oak', tint='#a5774c', slot='wood'), front=K.mat('wood_oak', tint='#a5774c', slot='front|wood'), table=K.mat('wood_oak', tint='#a5774c', slot='table|wood'), beam=K.mat('wood_oak', tint='#5c4030', rough=1.2, slot='beam'), cotto=K.mat('tile_cotto', tint='#f4e2d2', slot='floor'), tile=K.mat('tile_glazed', tint='#f4efe4', slot='tile'),
        marble=K.mat('marble_white', slot='top'), iron=K.paint('#1d1c1b', 0.5, 0.6, slot='metal'), brass=f['brass'], copper=K.paint('#b5653a', 0.28, 1.0), steel=K.paint('#b5b7b9', 0.3, 1.0), dark=K.paint('#141312', 0.8), seat=K.mat('leather', tint='#6a2f22', slot='seat'), strip=K.glow('#ffcf92', 6), gray=K.paint('#6f6a63', 0.5))
    P.ghosts(K, dict(P.LAID, **SIZES))
    for part in (shell, wine, bench, middle, right, entry, kitchen, oven, passage, overhead): part(**m)
    ways(K); P.wear(K); P.tidy(K)
    K.cam('a', (1.75, 0.5, 1.6), (-0.75, 8.0, 1.3), 19); K.cam('b', (1.2, 8.9, 1.6), (-1.6, 0.5, 1.15), 19); K.cam('c', (3.6, 3.9, 1.15), (-1.8, 9.0, 1.35), 22); K.cam('d', (-1.5, 5.6, 1.5), (-4.3, 7.6, 1.55), 30); K.cam('e', (-0.4, 7.9, 1.55), (-1.8, 12.0, 1.35), 24); K.cam('f', (-3.9, 8.6, 1.2), (1.8, 2.4, 1.2), 20)


def shell(K, T, w, d, h, brick, wall, white, panel, wood, cotto, tile, gray, iron, ceil, **_):
    P.sheet(K, 'floor', BRICK, 0, w, PASS + 0.4, 0, cotto); P.sheet(K, 'floor_way', KIT, PASS + 0.4, 2.9, d, 0, cotto); P.sheet(K, 'floor_kitchen', -w, PASS + 0.4, KIT, d, 0, K.mat('tile_cotto', tint='#8d8078', size=1.4))
    P.sheet(K, 'ceil', -w, 0, w, BACK, h, ceil, False); P.sheet(K, 'ceil_kitchen', -w, BACK, KIT, d, 3.3, white, False); P.sheet(K, 'ceil_way', KIT, BACK, 2.9, d, 2.75, ceil, False); P.front_wall(K, wall)
    # left: brick, with three deep arches
    L = At(K, BRICK, 0, 90); P.wall(L, 'brick', 0, PASS + 0.42, h, brick, [(y - 0.72, y + 0.72, 1.16, 2.62, 'arch', 0.5) for y in ARCHES], t=0.31, jamb=brick, solid=False)
    # right: plaster over a paneled dado
    R = At(K, w, 0, 270); R.face('right', -BACK, 1.02, 0, h, 0, wall); P.panels(R, -BACK, 0, 0.12, 1.0, panel, 13, ((0.1, 0.9),), rail=0.1); P.along(R, 'rail', -BACK, 0, 0.99, P.RAIL, panel); P.along(R, 'skirt', -BACK, 0, 0, P.SKIRT, panel, -0.018); P.along(R, 'crown', -BACK, 0, h - 0.1, P.CROWN, white)
    # the wall at the back: open to the kitchen over the counter, an arch to the passage
    A = At(K, 0, BACK); P.wall(A, 'back', -w, w, h, wall, [(BRICK + 0.12, KIT - 0.12, 0, 2.72), (1.82, 2.78, 0, 2.55, 'arch')], back=white, t=0.16, jamb=wood); P.arch_casing(A, 1.82, 2.78, 2.55, wood); A.box('lintel', BRICK, -0.05, 2.7, KIT, 0.2, 2.98, wood, 0.008, 0)
    P.along(A, 'skirt', 2.86, w, 0, P.SKIRT, panel); P.along(A, 'skirt', KIT, 1.74, 0, P.SKIRT, panel)
    y = BACK + 0.16; At(K, KIT, 0, 270).face('inner', -d, 0, -y, 3.3, 0, tile); At(K, KIT + 0.12, 0, 90).face('inner', y, 0, d, 2.75, 0, wall); At(K, 2.9, 0, 270).face('inner', -d, 0, -y, 2.75, 0, wall); At(K, -w, 0, 90).face('inner', PASS + 0.42, 0, d, 3.3, 0, tile)
    [K.wall([(x, y), (x, d)]) for x in (KIT + 0.06, 2.9)]; E = At(K, 0, d); E.face('rear', -w, 0, KIT, 3.3, 0, tile); E.face('rear', KIT, 0, 2.9, 2.75, 0, wall); p, q = K.front['door']; K.wall([(q, 0), (w, 0), (w, d), (-w, d), (-w, BACK)]); K.wall([(BRICK, BACK), (BRICK, 0), (p, 0)])
    G = At(K, 0, 0, 0); P.along(G, 'skirt', -w, -q, 0, P.SKIRT, panel); P.along(G, 'skirt', -p, -BRICK, 0, P.SKIRT, panel); T.box('mat', 1.3, 0.12, 0, 2.6, 1.02, 0.008, K.paint('#33302c', 0.95), 0.004)


ARCHES = (2.75, 4.95, 7.15)


def wine(K, wood, brick, strip, iron, **_):      # the bottles in the arches
    L = At(K, BRICK, 0, 90); rows = [P.own(K, 'rack_row_%d' % i, lambda A, n=n: P.lying(A, n)) for i, n in enumerate((9, 9, 7))]; W = 1.44; own = P.own(K, 'rack_shelf', lambda A: (A.box('board', -W / 2, 0.0, -0.018, W / 2, 0.29, 0, wood, 0.002, 0), [A.box('stop', x - 0.006, 0.01, 0, x + 0.006, 0.28, 0.014, wood, 0.001) for x in [(i - 4) * 0.137 + 0.0685 for i in range(8)]]))
    for k, y in enumerate(ARCHES):
        B = L.at(y, 0.02); L.face('behind', y - 0.72, 1.16, y + 0.72, 2.62, 0.31, K.paint('#5a3f2c', 0.7)); L.box('sill', y - 0.78, -0.035, 1.12, y + 0.78, 0.31, 1.165, wood, 0.005, 0)
        for j in range(8):
            z = 1.185 + j * 0.152
            if j and j != 4: B.put(own, 0, 0, z - 0.003, solid=False)
            if (k, j) in ((1, 5),): continue      # (one shelf is empty: somebody ordered it)
            n = 2 if j == 7 else (k + j) % 2; B.put(rows[n], 0, 0.115, z, solid=False)
        for s in (-1, 1): L.box('strip', y + s * 0.7 - 0.006, 0.035, 1.18, y + s * 0.7 + 0.006, 0.047, 2.0, strip, 0); K.lamp('panel', BRICK - 0.05, y + s * 0.685, 1.6, lm=170, k=2650, w=0.02, d=0.8, aim=(BRICK - 0.2, y - s * 0.4, 1.6))      # light from both sides, along the shelves
        K.lamp('panel', BRICK + 0.06, y, 2.52, lm=620, k=2700, w=1.1, d=0.03, aim=(BRICK - 0.18, y, 1.2))


def bench(K, wood, seat, panel, w, **_):      # along the brick
    y0, y1 = 1.9, 8.36; L = At(K, BRICK, 0, 90); L.box('front', y0, -0.55, 0, y1, -0.525, 0.4, wood, 0.003, 0); [L.box('end', u - 0.025, -0.56, 0, u + 0.025, 0, 1.0, wood, 0.005, 2) for u in (y0, y1)]; L.box('lid', y0, -0.565, 0.4, y1, -0.02, 0.42, wood, 0.003, 0)
    n = 5; s = (y1 - y0 - 0.05) / n; pad = P.own(K, 'trat_pad', lambda A: P.pillow(A, 'pad', -s / 2 + 0.003, -0.54, 0.42, s / 2 - 0.003, -0.1, 0.5, seat, 0.03, (0, 0.005, 0.014), (8, 4, 1))); back = P.own(K, 'trat_back', lambda A: P.channels(A, -s / 2 + 0.002, s / 2 - 0.002, 0.5, 1.02, -0.12, -0.02, seat, 0.105, 0.017, 0.03))
    for i in range(n): L.put(pad, y0 + 0.025 + (i + 0.5) * s, 0, solid=False); L.put(back, y0 + 0.025 + (i + 0.5) * s, 0, solid=False)
    L.block(y0, -0.55, y1, 0, 1.0); x = BRICK + 1.02
    def table(t, y, four, *things):
        for q in ((-0.352, 0.352) if four else (0,)): K.put('table_square', x, y + q, h=90); P.seat(K, 'chair_wood', x + 0.64, y + q, 270, t, [x + 0.19, y + q]); P.seat(K, None, BRICK + 0.34, y + q, 90, t, [x - 0.19, y + q], [x - 0.02, y + (0.66 if not q else 1.05 if q > 0 else -1.05)], 'bench', 0.5)
        K.mark('table', x, y, 0.745, 0, id=t, w=0.7, d=1.4 if four else 0.7); P.scatter(K, x, y, 0.745, list(things))
    K.put('used_plate', x + 0.17, 6.1, 0.745, h=80, solid=False); K.put('used_plate', x - 0.18, 6.14, 0.745, h=250, solid=False); K.put('used_glass', x + 0.05, 6.33, 0.745, solid=False); K.put('used_glass', x - 0.12, 5.92, 0.745, solid=False); W_.put(K, 'napkin_used', x + 0.22, 6.3, 0.745, 20); W_.put(K, 'crumbs', x + 0.05, 6.1, 0.745)      # nobody has cleared this one yet
    [P.laid(K, x + s * 0.19, 4.35 + q, 0.745, 270 if s > 0 else 90, glasses=('tw_wine',)) for s in (-1, 1) for q in (-0.352, 0.352)]
    P.board(L, 'board', 8.93, 1.72, 0.72, 1.05, wood, frame=0.05, deep=0.035)
    table('l1', 2.6, False, ('candle_votive', 0.0, 0.2), ('oil_bottle', -0.02, -0.22, 80)); table('l2', 4.35, True, ('candle_votive', 0.02, 0.0), ('salt_pepper_glass', -0.02, -0.12, 90), ('vase_small', 0.0, 0.14)); table('l3', 6.12, False, ('candle_votive', 0.03, -0.18), ('salt_pepper_glass', 0.0, 0.2, 70)); table('l4', 7.6, False, ('candle_votive', -0.02, 0.2), ('salt_pepper_glass', 0.0, -0.2, 95))


def middle(K, T, table, **_):      # round tables under cloth, and a long one for a family
    x = 0.02
    for t, y, turn in (('m1', 2.9, 45), ('m3', 7.3, 48)):
        K.put('table_cloth_round', x, y); K.mark('table', x, y, 0.755, 0, id=t, r=0.55); P.candle(K, x + 0.08, y - 0.05, 0.755); K.put('vase_small', x - 0.06, y + 0.07, 0.755, solid=False)
        for i in range(4): a = math.radians(turn + i * 90); P.seat(K, 'chair_wood', x - math.sin(a) * 0.86, y - math.cos(a) * 0.86, (turn + i * 90) % 360, t, [x - math.sin(a) * 0.34, y - math.cos(a) * 0.34], loose=(0.04, 7)); P.laid(K, x - math.sin(a) * 0.34, y - math.cos(a) * 0.34, 0.755, turn + i * 90) if t == 'm1' or i != 2 else None
    y, L, W, z = 5.08, 1.76, 0.92, 0.76; n = 5; b = W / n
    for i in range(n): T.box('board', x - W / 2 + i * b + 0.001, y - L / 2, z - 0.05, x - W / 2 + (i + 1) * b - 0.001, y + L / 2, z, table, 0.004, 1)
    for s in (-1, 1): T.box('cleat', x - W / 2 + 0.04, y + s * (L / 2 - 0.2) - 0.045, z - 0.13, x + W / 2 - 0.04, y + s * (L / 2 - 0.2) + 0.045, z - 0.05, table, 0.005, 0); [T.prism('leg', 1, [(x + q * 0.36 - 0.045, z - 0.13), (x + q * 0.36 + 0.045, z - 0.13), (x + q * 0.41 + 0.035, 0), (x + q * 0.41 - 0.035, 0)], y + s * (L / 2 - 0.2) - 0.04, y + s * (L / 2 - 0.2) + 0.04, table, 0.005, 2) for q in (-1, 1)]
    T.box('rail', x - 0.05, y - L / 2 + 0.22, 0.2, x + 0.05, y + L / 2 - 0.22, 0.25, table, 0.005, 1); T.block(x - W / 2, y - L / 2, x + W / 2, y + L / 2, z); K.mark('table', x, y, z, 0, id='m2', w=W, d=L)
    for s in (-1, 1):
        for q in (-0.54, 0.0, 0.55): P.seat(K, 'chair_wood', x + s * 0.77, y + q, 270 if s > 0 else 90, 'm2', [x + s * 0.27, y + q], loose=(0.035, 7))
    P.scatter(K, x, y, z, [('candle_taper', 0.02, -0.3), ('candle_taper', -0.03, 0.34), ('bread_basket', 0.0, 0.02, 20), ('wine_bottle_b', 0.1, -0.1, 0), ('oil_bottle', 0.06, 0.55, 100), ('salt_pepper_glass', -0.05, -0.56, 80)])


def right(K, w, wall, iron, brass, wood, panel, **_):      # tables for four that stand out from the wall
    for t, y in (('r1', 2.95), ('r2', 5.12), ('r3', 7.25)):
        x = w - 0.79
        for q in (-0.31, 0.31): K.put('table_square', x + q * 1.1, y, h=0)
        K.mark('table', x, y, 0.745, 0, id=t, w=1.38, d=0.7); P.scatter(K, x, y, 0.745, [('candle_votive', 0.02, 0.02), ('salt_pepper_glass', 0.52, 0.12, 10)] + ([('oil_bottle', 0.5, -0.12, 0)] if t == 'r1' else []))
        for s in (-1, 1):
            for q in (-0.36, 0.28): t != 'r2' or P.laid(K, x + q, y + s * 0.18, 0.745, 180 if s > 0 else 0, glasses=('tw_wine',)); P.seat(K, 'chair_wood', x + q, y + s * 0.64, 180 if s > 0 else 0, t, [x + q, y + s * 0.18], [x - 0.94, y + s * 0.66], loose=(0.03, 5))
    R = At(K, w, 0, 270)
    for sl, u, c, pw, ph, mt, ps, tl in (('art1', -2.95, 1.85, 1.1, 0.78, wood, 0.0, 0.3), ('art2', -4.35, 2.1, 0.42, 0.56, brass, 0.05, -0.5), ('art3', -4.0, 1.5, 0.36, 0.36, iron, 0.04, 0.4), ('art4', -5.35, 1.9, 0.62, 0.86, brass, 0.06, 0), ('art5', -7.25, 1.88, 1.2, 0.8, wood, 0.0, -0.3), ('art6', -8.75, 1.95, 0.6, 0.8, iron, 0.06, 0.2)): P.board(R, sl, u, c, pw, ph, mt, frame=0.045, deep=0.035, passe=ps, tilt=tl)
    lamp = P.own(K, 'trat_sconce', lambda A: (A.turn('rose', [[0.045, 0], [0.045, 0.01], [0.035, 0.018], [0, 0.02]], 0, 0, 0, brass, 16, 1), A.pipe('arm', [(0, -0.01, 0), (0, -0.07, -0.03), (0, -0.12, 0.0), (0, -0.12, 0.06)], 0.006, brass, 8, 4), A.turn('cup', [[0.0, 0.05], [0.026, 0.056], [0.03, 0.066], [0.012, 0.07]], 0, -0.12, 0, brass, 14), A.turn('shade', [[0.085, 0.1], [0.055, 0.215]], 0, -0.12, 0, K.glow('#ffd9a2', 2.2), 20), A.turn('shade_in', [[0.054, 0.214], [0.084, 0.101]], 0, -0.12, 0, K.glow('#fff0d2', 4.5), 20)))
    for y in (1.75, 4.02, 6.2, 8.2): K.put(lamp, w, y, 1.72, h=270, solid=False); K.lamp('bulb', w - 0.13, y, 1.88, lm=620, k=2800, r=0.04)


def entry(K, T, w, wood, brass, f, panel, **_):      # who greets one, where one waits; two tables at the window
    K.put('host_stand', 0.72, 1.0, h=96); K.mark('stand', 0.2, 1.04, 0, 92, role='host'); K.mark('idle', 1.32, 1.3, 0, 262, role='queue', n=0); K.mark('idle', 2.0, 1.25, 0, 280, role='queue', n=1); K.put('menu_stack', 0.72, 0.88, 1.16, h=98, solid=False)
    for t, x in (('w1', -3.0), ('w2', -1.12)):
        K.put('table_square', x, 1.0); K.mark('table', x, 1.0, 0.745, 0, id=t, w=0.7, d=0.7); P.scatter(K, x, 1.0, 0.745, [('candle_votive', 0.02, -0.2), ('vase_small', -0.06, -0.24)])
        for s in (-1, 1): P.seat(K, 'chair_wood', x + s * 0.62, 1.02, 270 if s > 0 else 90, t, [x + s * 0.19, 1.0], [x + s * 0.62, 1.62])
    R = At(K, w, 0, 270); K.put('bench_wood', w - 0.24, 0.98, h=270); R.box('hooks', -1.62, -0.05, 1.66, -0.4, -0.02, 1.78, wood, 0.005, 0); [P.hook(R.at(0, -0.05), f, u, 1.71) for u in (-1.5, -1.28, -1.05, -0.8, -0.55)]; K.put('umbrella_stand', 3.2, 0.26); K.put('plant_olive', -3.85, 0.62, h=60)
    # the corner before the counter: a barrel with what is poured today, a crate that has just come up from the cellar; a high chair waits on the other side
    x, y = -3.8, 9.2; K.put('wine_barrel', x, y); [K.put(n, x + a, y + b, 0.872, solid=False) for n, a, b in (('wine_bottle', -0.12, 0.08), ('wine_bottle_b', -0.02, 0.14), ('wine_bottle_c', 0.08, 0.1), ('tw_wine', 0.12, -0.08), ('tw_wine', 0.03, -0.14))]; P.candle(K, x - 0.1, y - 0.12, 0.872)
    K.put('crate', -3.12, 9.42, h=172); [K.put(n, -3.12 + a, 9.42 + b, 0.02, solid=False) for n, a, b in (('wine_bottle_c', -0.15, 0.04), ('wine_bottle', -0.05, -0.05), ('wine_bottle_c', 0.06, 0.05), ('wine_bottle_b', 0.16, -0.03))]; K.put('high_chair', 4.26, 8.76, h=262)
    # the sideboard for those who serve, on the wall beside the arch
    C = At(K, 3.78, BACK - 0.46); P.cabinet(C, -0.76, 0.76, 0, 0.92, 0.46, panel, brass, [(1, 'pair'), (1, 'pair')], pull='knob'); C.box('top', -0.79, -0.025, 0.92, 0.79, 0.46, 0.955, wood, 0.005, 0); C.block(-0.76, 0, 0.76, 0.46, 0.95)
    for n, a, b, hh in ((W_.name(K, 'plates_s'), -0.62, 0.28, 0), (W_.name(K, 'plates_s'), -0.6, 0.1, 0), ('bread_basket', -0.28, 0.2, 170), ('bread_basket', -0.27, 0.22, 184), ('menu_stack', 0.08, 0.26, 175), ('carafe', 0.4, 0.3, 0), ('carafe', 0.53, 0.26, 50), ('candle_votive', 0.36, 0.12, 0), ('till', 0.62, 0.12, 190)): C.put(n, a, b, 0.955, hh, solid=False)
    [C.put('tw_wine', -0.02 + i * 0.09, 0.4, 0.955, solid=False) for i in range(3)]


def kitchen(K, T, w, d, wood, front, marble, tile, steel, copper, iron, panel, dark, f, rnd, strip, **_):
    x0, x1 = BRICK, KIT; F = At(K, 0, PASS); z = 1.08      # the counter one can sit at
    P.panels(F, x0, x1, 0.12, 1.0, front, 7, ((0.09, 0.91),), rail=0.11, thick=0.03, b=0.03); F.box('toe', x0, 0.05, 0, x1, 0.1, 0.12, dark, 0); F.box('end', x1 - 0.03, 0.0, 0, x1, 0.6, 1.03, front, 0.004, 2); F.box('back', x0, 0.55, 0.1, x1, 0.58, 0.88, steel, 0.002)
    F.box('ledge', x0, -0.12, z - 0.045, x1 + 0.05, 0.3, z, marble, 0.006); F.box('riser', x0, 0.27, 0.9, x1, 0.3, z - 0.045, marble, 0.002); F.box('bench', x0, 0.3, 0.88, x1, 0.95, 0.92, marble, 0.004); F.pipe('rail', [(x0 + 0.05, -0.1, 0.2), (x1 - 0.05, -0.1, 0.2)], 0.018, K.paint('#b08d4f', 0.3, 1.0), 10, 1); F.box('glow', x0 + 0.1, -0.05, z - 0.053, x1, -0.038, z - 0.045, strip, 0); P.strip_light(F, x0 + 0.1, x1, -0.07, z - 0.057, 50, 2900, n=3); T.block(x0, PASS - 0.1, x1, PASS + 0.95, z)
    for i, x in enumerate((-0.95, -0.2, 0.55)): t = 'p%d' % (i + 1); K.mark('table', x, PASS + 0.08, z, 0, id=t, w=0.6, d=0.4); P.seat(K, 'stool_leather', x, PASS - 0.5, 0 + (12 if i == 2 else 0), t, [x, PASS + 0.06], [x, PASS - 1.05], 'stool', 0.75, (0.02, 5)); K.put('napkin', x + 0.17, PASS + 0.04, z, h=6, solid=False)
    # what lies on it: dough, toppings in their steel tubs, boards, plates that wait
    for n, x, b, zz, hh in (('dough_box', -3.95, 0.66, 0.92, 176), ('cutting_board', -0.7, 0.62, 0.92, 172), ('oil_bottle', -1.28, 0.42, 0.92, 0), ('utensils', -1.42, 0.5, 0.92, 0), (W_.name(K, 'plates'), -3.42, 0.62, 0.92, 0), (W_.name(K, 'plates'), -3.1, 0.68, 0.92, 40), (W_.name(K, 'plates_s'), -2.84, 0.6, 0.92, 0), (W_.name(K, 'bowls'), -1.62, 0.7, 0.92, 0), (W_.name(K, 'bowls'), -1.84, 0.62, 0.92, 20), ('till', 1.12, 0.55, 0.92, 0), ('herbs', -2.55, 0.12, z, 180), ('plant_small_a', 1.2, 0.08, z, 0), ('menu_stack', -1.72, 0.08, z, 172)): F.put(n, x, b, zz, hh, solid=False)
    inks = [K.paint(c, 0.55, name='topping') for c in ('#a92c1c', '#efe6d0', '#4d6a2c', '#7a3d24', '#d9b04a', '#2c2a24')]
    for i in range(6): x = -0.28 + i * 0.185; F.box('tub', x, 0.55, 0.915, x + 0.175, 0.82, 0.952, steel, 0.002); F.mesh('fill', [(x + 0.012 + a * 0.151, 0.562 + b * 0.246, 0.953 + (0.016 if (a, b) == (0.5, 0.5) else rnd.uniform(0, 0.006))) for b in (0, 0.5, 1) for a in (0, 0.5, 1)], [(j * 3 + i2, j * 3 + i2 + 1, j * 3 + i2 + 4, j * 3 + i2 + 3) for j in range(2) for i2 in range(2)], inks[i], smooth=True, sharp=80)
    for x in (-3.55, -2.95, -2.35): lampshade(K, x, PASS + 0.35, 1.86, copper, K.h); K.lamp('spot', x, PASS + 0.35, 1.9, lm=520, k=2500, deg=110, soft=0.6, r=0.05)      # they keep the plates warm
    # the back of the kitchen: stoves under a hood, shelves, pans on a rail
    B = At(K, 0, d); [K.put(n, x, d - q, h=180) for n, x, q in (('stove_range', 0.72, 0.42), ('stove_range', -0.2, 0.42), ('prep_table', -3.8, 0.38))]; K.put('fridge_steel', -w + 0.42, 11.35, h=90); B.prism('hood', 0, [(-1.0, 1.95), (-1.0, 2.12), (-0.35, 2.75), (0, 2.75), (0, 1.95)], -0.75, 1.3, steel, 0.006); K.lamp('panel', 0.25, d - 0.5, 1.93, lm=1800, k=3700, w=1.4, d=0.25)
    for n, x, q, zz in (('pot_stock', 0.55, 0.5, 0.95), ('pot_sauce', 0.95, 0.32, 0.95), ('pot_sauce', -0.35, 0.5, 0.95), ('pan_iron', -0.02, 0.35, 0.95)): K.put(n, x, d - q, zz, h=rnd.uniform(0, 360), solid=False)
    # flat boxes for what is taken away, big cans of tomatoes, the slips with the orders, a cloth at the stove
    pz = P.own(K, 'pizza_boxes', lambda A: [A.box('carton', -0.17 + q, -0.17 + v, i * 0.042, 0.17 + q, 0.17 + v, i * 0.042 + 0.04, K.paint(('#b58a5c', '#c39a6c')[i % 2], 0.85, name='carton'), 0.002, 0) for i in range(9) for q, v in [(K.rnd.uniform(-0.008, 0.008), K.rnd.uniform(-0.008, 0.008))]]); F.put(pz, -2.42, 0.62, 0.92, 176, solid=False); F.put(pz, -2.05, 0.66, 0.92, 183, solid=False)
    tin = W_.name(K, 'can'); [B.put(tin, x, -0.2, zz, rnd.uniform(0, 360), solid=False) for x, zz in ((-3.2, 0.99), (-3.37, 0.99), (-3.54, 0.99))]; F.put('order_rail', 0.72, 0.29, 1.62, 180, solid=False); [F.pipe('post', [(x, 0.29, z), (x, 0.29, 1.64)], 0.008, iron, 6, 1) for x in (0.24, 1.2)]; B.put('towel_hung', 0.28, -0.84, 0.74, 180, solid=False)
    K.mark('steam', 0.55, d - 0.5, 1.3); B.pipe('rail', [(-1.1, -0.12, 2.35), (-0.85, -0.12, 2.35)], 0.008, iron, 8, 1); B.put('shelf_wall_steel', -3.6, -0.0, 1.45, solid=False); B.put('knife_strip', -4.2, 0, 1.25, solid=False); K.mark('stand', 0.3, d - 1.15, 0, 0, role='cook'); K.mark('stand', -0.75, PASS + 1.3, 0, 180, role='cook')
    Q = At(K, -3.0, PASS + 0.78, 180, 2.55); Q.pipe('rail', [(-1.0, 0, 0), (3.6, 0, 0)], 0.011, iron, 8, 1); [Q.pipe('hang', [(x, 0, 0), (x, 0, 0.55)], 0.006, iron, 6, 1) for x in (-0.9, 1.3, 3.5)]
    for x, n in ((1.55, 'pan_copper'), (1.95, 'pan_copper'), (2.32, 'pan_copper'), (2.7, 'pan_copper'), (3.1, 'pan_copper')): Q.put(n, x, -0.02, -0.24, rnd.uniform(165, 195), rnd.choice((0.8, 0.9, 1.0)), solid=False, tilt=(90, 0))
    for x, make in ((0.55, garlic), (0.85, salami), (1.02, salami), (-0.75, ham)): Q.put(P.own(K, make.__name__, lambda A, make=make: make(A, K)), x, 0, -0.01, rnd.uniform(150, 210), solid=False)
    for x in (-3.4, -1.0): T.box('panel', x - 0.6, 11.0, 3.27, x + 0.6, 11.3, 3.3, K.glow('#fff1dc', 3.5), 0); K.lamp('panel', x, 11.15, 3.26, lm=2200, k=3400, w=1.2, d=0.3)
    K.mark('order', 1.7, PASS - 0.35, z, 340, at=[1.3, PASS + 0.05])


def lampshade(K, x, y, z, mat, top):      # a small metal shade on a cord, its bulb showing
    P.pendant(K, 'trat_shade', lambda A: (A.turn('shade', [[0.115, 0.0], [0.118, 0.004], [0.1, 0.05], [0.055, 0.1], [0.028, 0.118], [0.026, 0.165], [0.008, 0.175]], 0, 0, 0, mat, 24), A.turn('inside', [[0.115, 0.0], [0.097, 0.048], [0.053, 0.097], [0.0, 0.11]][::-1], 0, 0, 0, K.paint('#e9c9a0', 0.4), 24), A.turn('bulb', [[0.0, 0.012], [0.022, 0.02], [0.03, 0.042], [0.022, 0.07], [0.012, 0.09]], 0, 0, 0, K.glow('#ffbe78', 10), 12)), x, y, z, top, K.paint('#1d1c1b', 0.5, 0.6, slot='metal'), 0.003)


def garlic(A, K):
    c, r = K.paint('#e6dcc8', 0.6), random.Random(3); A.pipe('braid', [(0, 0, 0), (0.005, 0, -0.2), (0, 0, -0.42)], [0.006, 0.013, 0.01], K.paint('#b7a27a', 0.8), 6, 3)
    for i in range(9): z = -0.12 - i * 0.036; a = i * 2.4; A.turn('bulb', [[0.0, -0.026], [0.02, -0.018], [0.026, -0.002], [0.016, 0.014], [0.005, 0.026], [0.003, 0.036]], 0.026 * math.cos(a), 0.026 * math.sin(a), z, c, 9)
def salami(A, K): A.pipe('string', [(0, 0, 0), (0, 0, -0.1)], 0.0015, K.paint('#d9cbb0', 0.9), 4, 1); A.turn('salami', [[0.0, -0.44], [0.02, -0.432], [0.03, -0.41], [0.033, -0.28], [0.031, -0.14], [0.02, -0.11], [0.006, -0.1]], 0, 0, 0, K.paint('#6e4236', 0.75), 12); [A.pipe('net', [(0.034 * math.cos(q), 0.034 * math.sin(q), z) for q in (0, 1.05, 2.1, 3.14, 4.19, 5.24)], 0.0012, K.paint('#d9cbb0', 0.9), 3, 1, cyclic=True) for z in (-0.17, -0.24, -0.31, -0.38)]
def ham(A, K):      # a leg of ham on a string: its bone at the top, flat from the salt it lay in, bent a little, in a net of twine
    cord, rind, bone = K.paint('#d9cbb0', 0.9), K.paint('#74452c', 0.62), K.paint('#d8c8a8', 0.6); R = [(-0.72, 0.0), (-0.715, 0.04), (-0.68, 0.085), (-0.6, 0.118), (-0.52, 0.124), (-0.42, 0.108), (-0.32, 0.08), (-0.22, 0.05), (-0.15, 0.036), (-0.1, 0.034), (-0.085, 0.0)]
    bend = lambda x, y, z: (x + 0.045 * math.sin(max(0, -0.1 - z) * 4.6) - 0.02, y * 0.7, z); wide = lambda z: next((r0 + (r1 - r0) * (z - z0) / (z1 - z0) for (z0, r0), (z1, r1) in zip(R, R[1:]) if z0 <= z <= z1), 0.0)
    o = A.turn('ham', [[r, z] for z, r in R], 0, 0, 0, rind, 16)
    for v in o.data.vertices: v.co = bend(*v.co)
    K.tone(o, lambda x, y, z: (0.66 + 0.34 * (0.5 + 0.5 * math.sin(x * 47 + z * 19) * math.sin(z * 29 - y * 61))) * (1.0 if x < 0.03 else 0.72)); b = A.turn('bone', [[0.0, -0.1], [0.016, -0.095], [0.014, -0.075], [0.022, -0.058], [0.02, -0.044], [0.0, -0.038]], 0, 0, 0, bone, 10)
    for v in b.data.vertices: v.co = bend(*v.co)
    A.pipe('string', [(0, 0, 0), bend(0, 0, -0.04)], 0.002, cord, 4, 1); A.pipe('knot', [bend(0.021 * math.cos(q), 0.021 * math.sin(q), -0.072) for q in [math.pi * i / 4 for i in range(8)]], 0.003, cord, 4, 1, cyclic=True)
    for q in range(6):
        for tw in (1, -1): A.pipe('net', [bend((wide(z) + 0.002) * math.cos(q * math.pi / 3 + tw * (z + 0.7) * 3), (wide(z) + 0.002) * math.sin(q * math.pi / 3 + tw * (z + 0.7) * 3), z) for z in (-0.69, -0.6, -0.5, -0.4, -0.3, -0.2, -0.11)], 0.0016, cord, 3, 1)


def oven(K, T, w, d, brick, tile, copper, iron, dark, steel, wood, rnd, **_):      # it is round, clad in small copper-colored tiles, and its mouth looks at the guests
    x, y = -2.35, d - 0.98; O = At(K, x, y); R = 0.96; clad = K.mat('tile_glazed', tint='#b4643a', size=0.42, rough=1.3, slot='oven')
    O.turn('base', [[R - 0.06, 0], [R - 0.06, 0.9], [R + 0.02, 0.9], [R + 0.02, 0.98], [R - 0.02, 0.98]], 0, 0, 0, brick, 28); O.turn('dome', [[R - 0.02, 0.98]] + [[(R - 0.02) * math.cos(t) ** 0.85, 0.98 + 1.02 * math.sin(t)] for t in [math.pi / 2 * i / 9 for i in range(1, 9)]] + [[0.0, 2.0]], 0, 0, 0, clad, 32); O.block(-R, -R - 0.3, R, R, 2.0)
    # the mouth: an arch of stone before the dome, black within, the fire at its end
    k = 12; W, sill, spring = 0.34, 1.0, 1.12; arc = lambda r, dy: [(-r, dy, sill)] + [(-r * math.cos(math.pi * i / k), dy, spring + r * 0.72 * math.sin(math.pi * i / k)) for i in range(k + 1)] + [(r, dy, sill)]; f0, f1 = -R - 0.22, -0.3; out, inn = arc(W + 0.14, f0), arc(W, f0); n = len(out); stone = K.mat('plaster_lime', tint='#cdbfa8')
    O.mesh('face', out + inn, [(i, n + i, n + i + 1, i + 1) for i in range(n - 1)], stone); O.mesh('hood', out + arc(W + 0.14, f1), [(i + 1, n + i + 1, n + i, i) for i in range(n - 1)], stone, smooth=True, sharp=40); O.mesh('throat', inn + arc(W, f1), [(i, n + i, n + i + 1, i + 1) for i in range(n - 1)], K.paint('#241a14', 0.9), smooth=True, sharp=40)
    O.box('ledge', -W - 0.24, f0 - 0.2, sill - 0.07, W + 0.24, f0 + 0.2, sill, K.mat('marble_white'), 0.006); O.quad('hearth', [(-W, f0, sill + 0.002), (W, f0, sill + 0.002), (W, f1, sill + 0.002), (-W, f1, sill + 0.002)], K.paint('#3a2a20', 0.9)); O.quad('deep', [(-W, f1, sill), (W, f1, sill), (W, f1, sill + 0.5), (-W, f1, sill + 0.5)], K.glow('#ff7a26', 2.2))
    for i in range(4): a = -0.2 + i * 0.13; O.turn('log', [[0.0, -0.16], [0.032, -0.155], [0.035, 0.15], [0.0, 0.16]], a - 0.02, f1 - 0.12 - (i % 2) * 0.05, sill + 0.04 + (i % 2) * 0.045, K.paint('#2a1a12', 0.9), 8, 0)
    for i in range(9): a, b = rnd.uniform(-0.24, 0.24), rnd.uniform(-0.2, 0.0); O.box('ember', a - 0.025, f1 + b - 0.03, sill + 0.005, a + 0.02, f1 + b, sill + 0.03 + rnd.uniform(0, 0.02), K.glow('#ff5a12', 7), 0.004)
    P.fire(K, x, y + f1 - 0.1, sill + 0.05, 180, 0.46, 0.3); K.lamp('panel', x, y + f0 + 0.28, sill + 0.16, lm=900, k=1850, w=0.5, d=0.2, aim=(x, y + f0 - 2.0, 0.9)); K.lamp('bulb', x, y + f1 - 0.25, sill + 0.2, lm=260, k=1800, r=0.08)
    O.prism('flue_hood', 1, [(-0.42, 1.5), (0.42, 1.5), (0.14, 1.98), (-0.14, 1.98)], f0 - 0.1, f0 + 0.24, copper, 0.004); P.duct(T, [(x, y + f0 + 0.07, 1.96), (x, y + f0 + 0.07, 3.3)], 0.12, copper, copper)
    K.put('pizza_peel', x + 1.12, y - 0.5, h=250, solid=False); K.mark('stand', x + 0.25, y + f0 - 0.5, 0, 0, role='cook')


def passage(K, T, d, wood, brass, panel, white, f, iron, **_):
    L, R = At(K, KIT + 0.12, 0, 90), At(K, 2.9, 0, 270); steel = K.paint('#b5b7b9', 0.3, 1.0); P.door(L, 10.75, 11.6, 2.05, panel, steel, wood, b=-0.05, glass=0.14, kick=0.34, lever=False, plate=True)
    for u in (-12.9, -11.7): P.door(R, u - 0.4, u + 0.4, 2.05, panel, brass, wood, b=-0.05)
    E = At(K, 2.2, d); P.board(E, 'art3', 0, 1.6, 0.6, 0.8, brass, frame=0.04, passe=0.05); E.box('shelf', -0.5, -0.22, 0.82, 0.5, 0, 0.86, wood, 0.004, 0); E.put('vase_d', 0.24, -0.12, 0.86, solid=False); E.put('vase_c', 0.02, -0.1, 0.86, solid=False)
    for y in (11.0, 12.6): K.lamp('spot', 2.2, y, 2.7, lm=600, k=2900, deg=100, soft=0.8, aim=(2.2, y, 0)); At(K, 2.2, y, 180, 2.75).turn('light', [[0.0, -0.002], [0.042, -0.002], [0.045, -0.006], [0.06, -0.004], [0.062, 0]], 0, 0, 0, K.glow('#ffe2bd', 6), 18)
    K.lamp('spot', 2.2, d - 0.9, 2.7, lm=600, k=2900, deg=40, soft=0.5, aim=(2.2, d, 1.6))


def overhead(K, T, w, h, beam, white, iron, brass, f, wood, **_):
    for i in range(7): y = 0.75 + i * 1.42; T.box('beam', BRICK - 0.1, y - 0.085, h - 0.26, w, y + 0.085, h, beam, 0.012, 0, caps=(1, 0)); [T.prism('corbel', 1, [(x, h - 0.26), (x + s * 0.3, h - 0.26), (x + s * 0.24, h - 0.32), (x + s * 0.08, h - 0.46), (x, h - 0.48)], y - 0.07, y + 0.07, beam, 0.006, 0) for x, s in ((BRICK, 1), (w, -1))]
    lens = K.glow('#ffdcae', 14)
    P.track(K, [BRICK + 0.75, 1.4], [BRICK + 0.75, 8.9], 3.3, [(u, [BRICK - 0.1, y, z], g, w_) for u, y, z, g, w_ in ((0.05, 1.45, 2.0, 0.55, 42), (0.13, 2.75, 1.75, 1.25, 40), (0.33, 3.85, 2.1, 0.5, 40), (0.42, 4.95, 1.75, 1.25, 40), (0.62, 6.05, 2.1, 0.5, 40), (0.71, 7.15, 1.75, 1.25, 40), (0.96, 8.6, 1.8, 0.6, 42))] + [(0.18, [BRICK + 1.0, 2.7, 0.74], 0.45, 30), (0.45, [BRICK + 1.0, 4.4, 0.74], 0.5, 36), (0.75, [BRICK + 1.0, 7.0, 0.74], 0.5, 36)], iron, lens, lm=1900, k=3000, deg=42, top=h)
    P.track(K, [2.35, 1.6], [2.35, 9.0], 3.3, [(0.17, [w, 2.95, 1.85], 0.8), (0.33, [w, 4.25, 1.9], 0.55), (0.5, [w, 5.35, 1.9], 0.8), (0.75, [w, 7.25, 1.9], 0.8), (0.95, [w, 8.75, 1.9], 0.7), (0.03, [0.72, 1.0, 1.1], 0.5), (0.9, [3.78, BACK, 1.3], 0.6), (0.98, [-0.5, BACK - 0.02, 3.3], 0.8, 50)], iron, lens, lm=1900, k=3000, deg=40, top=h)
    # shades of brass over the tables in the middle, white inside
    dome = lambda A: (A.turn('dome', [[0.27, 0.0], [0.273, 0.005], [0.258, 0.06], [0.215, 0.13], [0.15, 0.185], [0.075, 0.215], [0.03, 0.222], [0.026, 0.27], [0.01, 0.29]], 0, 0, 0, brass, 32), A.turn('inside', [[0.27, 0.0], [0.254, 0.058], [0.211, 0.127], [0.146, 0.181], [0.07, 0.21], [0.0, 0.214]][::-1], 0, 0, 0, K.paint('#f3e7cf', 0.5), 32), A.turn('bulb', [[0.0, 0.07], [0.026, 0.078], [0.036, 0.102], [0.03, 0.135], [0.016, 0.16], [0.014, 0.21]], 0, 0, 0, K.glow('#ffd59b', 10), 14))
    for y in (2.9, 4.63, 5.53, 7.3): x = 0.02; P.pendant(K, 'trat_dome', dome, x, y, 1.86, h, iron); K.lamp('spot', x, y, 1.96, lm=1400 if 4 < y < 6 else 1700, k=2850, deg=128, soft=0.65, r=0.05)
    P.board(At(K, 0, BACK), 'name', -1.6, 3.32, 2.6, 0.5, wood, frame=0.035, deep=0.04)
    for x, y in ((-2.6, 1.5), (1.6, 1.5), (-2.6, 5.7), (2.4, 5.7), (-1.5, 9.0), (3.3, 9.0)): P.sprinkler(K, f, x, y, h)
    P.smoke(K, f, 1.2, 4.3, h); P.smoke(K, f, 2.2, 10.6, 2.75); A = At(K, 0, BACK); P.exit_sign(A, f, 2.3, 2.86); P.speaker(At(K, w, 0, 270), f, -9.4, 3.05); P.speaker(At(K, BRICK, 0, 90), f, 0.6, 3.05); P.thermostat(A, f, 3.1, 1.5); P.switch(A, f, 3.1, 1.18, 3); A.put('extinguisher', 1.6, 0, 0.92, 180, solid=False); P.vent(At(K, w, 0, 270), f, -0.7, 3.2, 0.5, 0.2)


def ways(K):
    W = lambda *p, **k: K.mark('way', 0, 0, pts=[list(q) for q in p], **k); L, R, end = -1.76, 2.1, 8.72
    W((1.95, 0.4), (1.98, 1.35), (R, 2.0), (R, 4.02), (R, 6.18), (R, 8.05), (2.05, end)); W((1.98, 1.35), (1.4, 1.62), (0.3, 1.62), (L, 1.66), (-2.4, 1.64), (-3.0, 1.64)); W((L, 1.66), (L, 3.28), (L, 5.41), (L, 6.8), (L, 8.3), (-1.6, 8.7), (-0.95, end), (0.55, end), (2.05, end))
    W((0.3, 1.62), (0.22, 1.12))
    for y in (3.28, 5.41, 6.8, 8.3): W((L, y), (BRICK + 1.0, y))
    for y in (2.0, 4.02, 6.18, 8.05): W((R, y), (2.87, y))
    W((R, 4.02), (1.2, 4.06)); W((R, 6.18), (1.24, 6.2)); W((2.05, end), (2.3, BACK - 0.3), (2.26, BACK + 0.5), (2.26, 11.2), (2.26, 12.9)); W((2.26, 11.2), (1.1, 11.2), (0.3, 11.6), (0.3, 12.6), staff=1); W((1.1, 11.2), (-0.75, 11.15), (-2.1, 11.2), staff=1)
