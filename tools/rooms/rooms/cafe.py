# A cafe. One comes in on the right and looks slantwise at a long bar with its wall of glazed tile; beside it the bakery works behind a steel window, and on the far right an arch leads into a green room with books,
# the only dark and quiet corner. A bar with stools runs along the window, a long table stands in the middle under two lamps, a bench along the right wall.
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent)); import parts as P, wares as W_
from parts import At

ROOM = dict(w=8.8, d=13.4, h=3.6, front=dict(glass=[-2.9, 2.9], sill=0.45, head=2.85, door=[1.45, 2.45], hinge='r'), seed=7)
LOOKS = [      # the first is what is written in the script
    dict(id='fir', suits=['coffee_shop', 'breakfast', 'american'], wall='#f1ebe0', wall2='#55664f', panel='#6f8474', wood='#d2b28a', floor='#cdb08a', tile='#7fa393', metal='#1c1d1f', seat='#9c5f39', nameBack='#243029', nameInk='#f0e3c6', letters=1, ceil='#f0ece2', trim='#efe9dc', top='#ffffff', floor2='#ffffff', brass='#b08d4f', art1='mountain', art2='cup', art3='leaf', art4='lake', art5='bird', art6='forest'),
    dict(id='mill', suits=['bakery', 'bagel', 'french', 'donut', 'sandwich', 'belgian'], wall='#f5eddc', wall2='#8f4f39', panel='#526b80', wood='#c49c6c', floor='#d8c3a2', tile='#f1ebde', metal='#6f5a34', seat='#3f5468', front='#e8dcc6', table='#b98d5e', top={'lib': 'marble_white', 'tint': '#ffffff', 'size': 0.48}, brass='#a9905a', swap={'cafe_globe': 'pendant_glass'}, nameBack='#f3e9d4', nameInk='#7a2f22', letters=0, art1='wheat', art2='bread', art3='arcs', art4='village', art5='cup', art6='field'),
    dict(id='roast', suits=['coffee_shop', 'turkish', 'vietnamese'], wall='#cdc4b6', wall2='#2c2723', panel='#2f3533', wood='#8a6246', floor='#8f7052', tile='#42514f', metal='#19191a', seat='#6d402a', ceil='#3a3633', beam='#4a3426', front='#33291f', table='#7a5238', top={'lib': 'concrete_floor', 'tint': '#a39c92', 'size': 3.0}, brass='#7d6a4a', swap={'cafe_dome': 'pendant_industrial', 'cafe_globe': 'pendant_bulb'}, nameBack='#1d1c1b', nameInk='#d9a45c', letters=3, art1='beans', art2='arcs', art3='mill', art4='harbor', art5='letters', art6='mountain'),
    dict(id='leaf', suits=['tea', 'dessert', 'asian', 'cafe'], wall='#f4f0e8', wall2='#c39c8e', panel='#b3bfa8', wood='#dcc4a2', floor='#e0d0b6', tile='#ebe4d4', metal='#a88a55', seat='#8b9879', front='#efe4d0', top={'lib': 'marble_white', 'tint': '#f6efe6', 'size': 0.48}, floor2={'lib': 'terrazzo', 'tint': '#f3e9e0', 'size': 1.0}, swap={'cafe_dome': 'pendant_rattan'}, nameBack='#e9e2d2', nameInk='#3f4a38', letters=5, art1='leaf', art2='bird', art3='moon', art4='hills', art5='flower', art6='garden'),
    dict(id='harbor', suits=['coffee_shop', 'breakfast', 'sandwich', 'seafood'], wall='#f0efe9', wall2='#243a4d', panel='#304c63', wood='#c9a57a', floor='#c8b79e', tile='#dbe6e6', metal='#1f262d', seat='#7a4a2c', ceil={'lib': 'planks_white', 'tint': '#ffffff', 'size': 1.8}, front={'lib': 'planks_white', 'tint': '#4d6b82', 'size': 1.8}, table='#b98f62', top='#dfe4e2', swap={'cafe_globe': 'pendant_globe'}, nameBack='#22384a', nameInk='#f2ead6', letters=2, art1='boat', art2='map', art3='gull', art4='harbor', art5='anchor', art6='lake')]

BACK = 10.0      # the wall between the guests and what lies behind: bakery, passage, book room
BAR, FACE = -2.78, -1.95      # the bar from its back to its face

SIZES = dict(chair_cafe=(0.45, 0.48, 0.86), chair_spindle=(0.48, 0.5, 0.79), stool_wood=(0.36, 0.36, 0.75), table_round_small=(0.6, 0.6, 0.74), table_square=(0.7, 0.7, 0.74), armchair=(0.74, 0.78, 0.8), chair_lounge=(0.74, 0.8, 0.83), table_low=(0.6, 1.2, 0.39), table_side=(0.55, 0.45, 0.55),
    espresso_machine=(0.78, 0.56, 0.5), coffee_grinder=(0.2, 0.36, 0.56), pastry_case=(1.2, 0.72, 1.25), till=(0.26, 0.2, 0.3), card_reader=(0.08, 0.16, 0.06), stack_paper_cups=(0.3, 0.2, 0.3), stack_lids=(0.22, 0.12, 0.2), stack_cups=(0.4, 0.3, 0.2), coffee_brewer=(0.3, 0.4, 0.6), blender=(0.2, 0.22, 0.42), drip_stand=(0.5, 0.2, 0.3), kettle=(0.25, 0.14, 0.22),
    jar_beans=(0.14, 0.14, 0.24), jar_cookies=(0.16, 0.16, 0.26), coffee_bag=(0.1, 0.07, 0.22), syrup_bottles=(0.4, 0.1, 0.33), milk_jug=(0.1, 0.12, 0.12), cake_stand=(0.3, 0.3, 0.32), tip_jar=(0.11, 0.11, 0.17), carafe=(0.1, 0.1, 0.26), sugar_caddy=(0.12, 0.08, 0.1), napkins=(0.13, 0.13, 0.06), napkin_holder=(0.16, 0.08, 0.12), vase_small=(0.08, 0.08, 0.24), vase_flowers=(0.2, 0.2, 0.4),
    bus_tub=(0.52, 0.38, 0.16), high_chair=(0.5, 0.52, 0.92), plant_big=(0.8, 0.8, 1.7), plant_hang=(0.34, 0.34, 0.6, -0.5), plant_pot_a=(0.18, 0.18, 0.3), plant_pot_b=(0.2, 0.2, 0.28), plant_snake=(0.4, 0.4, 0.8), extinguisher=(0.17, 0.2, 0.52), umbrella_stand=(0.26, 0.26, 0.8),
    books_stack=(0.24, 0.18, 0.14), magazine=(0.3, 0.26, 0.02), floor_lamp=(0.42, 0.42, 1.6), prep_table=(1.5, 0.7, 0.9), oven_deck=(1.3, 1.0, 1.6), mixer=(0.5, 0.6, 1.1), shelf_wire=(1.2, 0.5, 1.8), sack_flour=(0.5, 0.35, 0.3), dough_box=(0.6, 0.4, 0.3), containers=(0.4, 0.3, 0.2), cutting_board=(0.4, 0.28, 0.04), utensils=(0.12, 0.12, 0.34), clock=(0.32, 0.05, 0.32, -0.16), pillow=(0.45, 0.16, 0.45), candle_votive=(0.07, 0.07, 0.08), wet_floor_sign=(0.3, 0.3, 0.65), boxes=(0.6, 0.26, 0.36))


def build(K):
    w, d, h = K.w / 2, K.d, K.h; f = P.fixtures(K)
    m = dict(K=K, T=At(K), f=f, w=w, d=d, h=h, rnd=K.rnd, wall=K.mat('plaster_smooth', tint='#f1ebe0', slot='wall'), wall2=K.mat('plaster_lime', tint='#55664f', slot='wall2'), panel=K.paint('#6f8474', 0.42, slot='panel', coat=0.15), wood=K.mat('wood_oak', tint='#d2b28a', slot='wood'), front=K.mat('wood_oak', tint='#d2b28a', slot='front|wood'), table=K.mat('wood_oak', tint='#d2b28a', slot='table|wood'), floor=K.mat('wood_floor', tint='#cdb08a', slot='floor'), hexa=K.mat('tile_hex', slot='floor2'), ceil=K.paint('#f0ece2', 0.85, slot='ceil'), beam=K.mat('wood_ash', plain=1, tint='#efe9dc', slot='beam|trim'),
        tile=K.mat('tile_glazed', tint='#7fa393', slot='tile'), top=K.mat('terrazzo', slot='top'), black=K.paint('#1c1d1f', 0.42, 0.55, slot='metal'), brass=f['brass'], white=K.paint('#f0ece2', 0.85), cream=K.mat('wood_ash', plain=1, tint='#efe9dc', slot='trim'), steel=K.paint('#b5b7b9', 0.3, 1.0), dark=K.paint('#17181a', 0.7), seat=K.mat('leather', tint='#9c5f39', slot='seat'), gray=K.paint('#8b8881', 0.5), glow=K.glow('#ffd7a0', 5), strip=K.glow('#ffdcae', 7), glass=K.glass('#f4faf8', 0.0))
    P.ghosts(K, SIZES)
    for part in (shell, bar, window, middle, bench, nook, bakery, passage, overhead): part(**m)
    ways(K); P.wear(K); P.tidy(K)
    K.cam('a', (1.62, 0.5, 1.6), (-0.95, 7.2, 1.25), 19); K.cam('b', (0.95, 9.6, 1.6), (-0.6, 0.4, 1.15), 19); K.cam('c', (3.8, 3.5, 1.15), (-2.6, 5.7, 1.2), 22); K.cam('d', (-0.7, 5.0, 1.45), (-3.6, 6.9, 1.25), 30); K.cam('e', (2.3, 7.4, 1.5), (3.0, 13.0, 1.15), 22); K.cam('f', (-3.3, 9.3, 1.62), (-1.2, 1.2, 1.1), 19)


def shell(K, T, w, d, h, wall, wall2, panel, wood, floor, hexa, tile, white, brass, gray, cream, black, ceil, **_):
    e = -0.74      # where the oak floor ends and the tiles before the bar begin
    for n, x0, y0, x1, y1, mat in (('floor', e, 0, w, BACK, floor), ('floor', -w, 0, e, 2.7, floor), ('floor_tile', -w, 2.7, e, BACK, hexa), ('floor_nook', 1.6, BACK, w, d, floor), ('floor_way', -0.75, BACK, 0.35, d, hexa), ('floor_bakery', -w, BACK, -0.85, d, gray)): P.sheet(K, n, x0, y0, x1, y1, 0, mat)
    for q in ((e - 0.006, 2.7, e + 0.006, BACK), (-w, 2.694, e, 2.706)): T.box('strip', q[0], q[1], -0.002, q[2], q[3], 0.002, brass, 0)
    for n, x0, y0, x1, y1, z in (('ceil', -w, 0, w, BACK, h), ('ceil_nook', 1.6, BACK, w, d, 2.95), ('ceil_way', -0.75, BACK, 0.35, d, 2.7), ('ceil_bakery', -w, BACK, -0.85, d, 3.0)): P.sheet(K, n, x0, y0, x1, y1, z, white if 'bakery' in n else ceil, False)
    P.front_wall(K, wall)
    # left: the wall of the bar, tiled as high as one reaches
    L = At(K, -w, 0, 90)      # (along a wall on the left the place's x is the room's y)
    for n, y0, y1, z0, z1, mat in (('left', 0, 2.94, 0, h, wall), ('left_tile', 2.94, 9.62, 0, 2.42, tile), ('left', 2.94, 9.62, 2.42, h, wall), ('left', 9.62, BACK, 0, h, wall), ('left', BACK, d, 0, 3.0, white)): L.face(n, y0, z0, y1, z1, 0, mat)
    for q in ((2.932, -0.004, 0, 2.94, 0, 2.42), (2.932, -0.004, 2.42, 9.628, 0, 2.428), (9.62, -0.004, 0, 9.628, 0, 2.42)): L.box('edge', *q, brass, 0)
    P.along(L, 'skirt', 0, 2.93, 0, P.SKIRT, cream)
    # right: boards as high as the backs of the chairs, plaster above
    R = At(K, w, 0, 270); R.face('right', -BACK, 1.16, 0, h, 0, wall); R.face('right_nook', -d, 0, -BACK, 2.95, 0, wall2); P.beads(R, -BACK, 0, 0.1, 1.16, panel); P.along(R, 'rail', -BACK, 0, 1.14, P.RAIL, panel); P.along(R, 'skirt', -BACK, 0, 0, P.SKIRT, panel, -0.006)
    # the wall at the back with its four openings, and the walls behind it
    A = At(K, 0, BACK); P.wall(A, 'back', -w, w, h, wall, [(-3.74, -2.86, 0, 2.15), (-2.56, -1.02, 0.98, 2.5), (-0.68, 0.28, 0, 2.3), (1.86, 4.14, 0, 2.78, 'arch')], back=wall2, t=0.17, jamb=cream)
    P.casing(A, -3.74, -2.86, 2.15, cream); P.casing(A, -0.68, 0.28, 2.3, cream); P.arch_casing(A, 1.86, 4.14, 2.78, cream); P.casing(A, -2.56, -1.02, 2.5, cream, z0=0.98, sill=True); P.grid_window(A.at(0, 0.07), -2.56, -1.02, 0.98, 2.5, black, [0.34, 0.67], [0.34, 0.67])
    for a0, a1 in ((-w, -3.82), (-2.78, -0.76), (0.36, 1.78), (4.22, w)): P.along(A, 'skirt', a0, a1, 0, P.SKIRT, cream)
    y = BACK + 0.17
    for x, hh, z1, mat in ((-0.85, 270, 3.0, white), (-0.75, 90, 2.7, wall), (0.35, 270, 2.7, wall), (1.6, 90, 2.95, wall2)): s = 1 if hh == 90 else -1; At(K, x, 0, hh).face('inner', *sorted((s * y, s * d))[:1], 0, sorted((s * y, s * d))[1], z1, 0, mat); K.wall([(x, y), (x, d)])
    E = At(K, 0, d); [E.face('rear', a, 0, b, z1, 0, mat) for a, b, z1, mat in ((-w, -0.85, 3.0, white), (-0.75, 0.35, 2.7, wall), (1.6, w, 2.95, wall2))]
    p, q = K.front['door']; K.wall([(q, 0), (w, 0), (w, d), (-w, d), (-w, 0), (p, 0)]); G = At(K, 0, 0, 0); P.along(G, 'skirt', -w, -q, 0, P.SKIRT, cream); P.along(G, 'skirt', -p, w, 0, P.SKIRT, cream)
    T.box('mat', 1.3, 0.12, 0, 2.6, 1.02, 0.008, K.paint('#2a2a29', 0.95), 0.004)      # inside the door


def bar(K, T, w, wood, front, top, tile, panel, black, brass, dark, steel, strip, rnd, **_):
    y0, y1 = 2.95, 9.2; F = At(K, FACE, 0, 90); deep = FACE - BAR; mid = (BAR + FACE) / 2
    rods = P.own(K, 'bar_front', lambda A: P.tambour(A, -0.305, 0.305, 0.1, 0.985, front))
    # the case with the pastry stands at the street end, then the bar itself
    F.box('end', y0, 0.02, 0, y0 + 0.05, deep, 1.03, front, 0.003, 2); K.put('pastry_case', mid - 0.02, y0 + 0.72, h=90); K.lamp('panel', FACE - 0.3, y0 + 0.72, 1.18, lm=900, k=3100, w=0.1, d=1.1); pastry(K, mid - 0.02, y0 + 0.72); s = y0 + 1.4
    n = round((y1 - s) / 0.61); [K.put(rods, FACE, s + (i + 0.5) * (y1 - s) / n, h=90, solid=False) for i in range(n)]
    F.box('toe', s, 0.06, 0, y1, 0.1, 0.1, dark, 0); F.box('back', s, deep - 0.03, 0.08, y1, deep, 0.985, panel, 0.002, 2); F.box('end', y1 - 0.02, 0, 0, y1 + 0.03, deep, 0.985, front, 0.003, 2); F.box('end', s - 0.03, 0, 0, s, deep, 0.985, front, 0.003, 2)
    F.box('top', s - 0.05, -0.07, 0.985, y1 + 0.06, deep + 0.03, 1.03, top, 0.005); F.box('glow', s, -0.03, 0.978, y1, -0.018, 0.985, strip, 0); P.strip_light(F, s, y1, -0.045, 0.975, 170, 2800, n=3)
    T.block(BAR, y0, FACE + 0.05, y1, 1.03); T.block(BAR, y1, FACE - 0.05, BACK, 1.0)
    G = At(K, FACE - 0.06, (y1 + BACK) / 2 + 0.015, 90); g = (BACK - y1) / 2 - 0.05; P.panels(G, -g, g, 0.12, 0.96, front, 1, ((0.12, 0.88),), rail=0.1, thick=0.0175); P.panels(G.at(0, 0, 0), -g, g, 0.12, 0.96, front, 1, ((0.12, 0.88),), rail=0.1, thick=0.0175)      # the little gate for the staff
    G.box('edge', -g, -0.0175, 0.96, g, 0.0175, 0.965, front, 0)
    z = 1.03
    for n, x, y, hh in (('till', mid + 0.02, 5.0, 270), ('card_reader', FACE - 0.12, 4.82, 80), ('tip_jar', FACE - 0.14, 5.28, 0), ('cake_stand', mid + 0.12, 4.55, 0), ('espresso_machine', mid - 0.04, 6.35, 270), ('coffee_grinder', mid - 0.02, 7.0, 270), ('coffee_grinder', mid - 0.03, 7.24, 265), ('drip_stand', mid + 0.1, 7.85, 90), ('kettle', mid - 0.2, 8.15, 200),
        ('stack_lids', FACE - 0.2, 8.95, 90), ('napkins', FACE - 0.16, 8.68, 84), ('stack_paper_cups', mid - 0.2, 5.62, 270)): K.put(n, x, y, z, h=hh, solid=False)
    K.put('stack_cups', mid - 0.02, 6.35, z + 0.5, h=270, solid=False)
    # behind: cupboards, the tiles, two shelves with light under them
    L = At(K, -w, 0, 90); D = 0.62; C = At(K, -w + D, 0, 90)
    P.cabinet(C, 3.1, 9.5, 0, 0.9, D, panel, brass, [(0.62, 'drawers'), (0.9, 'pair'), (0.9, 'pair'), (0.62, 'drawers'), (0.95, 'pair'), (0.62, 'door'), (0.9, 'pair'), (0.7, 'drawers')], toe_mat=dark); C.box('top', 3.08, -0.03, 0.9, 9.52, D, 0.935, top, 0.004); C.block(3.1, 0, 9.5, D, 0.94)
    a0, a1 = 3.75, 7.35; [P.shelf(L, a0, a1, z, 0.23, wood, brass, strip=strip, every=0.9) for z in (1.5, 1.93)]; [P.strip_light(L, a0, a1, -0.17, z, l, 2700, n=2) for z, l in ((1.45, 320), (1.88, 280))]
    zc = 0.937; bx = -w + 0.3; far, jr, jb = [W_.name(K, n) for n in ('bag', 'jar', 'jar_b')]; W_.name(K, 'paper_cups')      # (nobody comes nearer to these shelves than two meters: light copies will do)
    for n, y, x, hh in (('coffee_brewer', 9.05, 0.02, 90), ('jar_beans', 8.62, -0.1, 0), ('syrup_bottles', 7.75, -0.1, 90), ('blender', 7.2, 0, 90), ('w_paper_cups', 6.6, -0.05, 90), ('milk_jug', 6.2, 0.05, 20), ('milk_jug', 6.05, -0.05, 130), ('w_paper_cups', 5.62, 0.0, 70), ('coffee_brewer', 4.2, 0, 90)): K.put(n, bx + x, y, zc, h=hh, solid=False)
    wide = dict(coffee_bag=0.115, plant_small_a=0.24, plant_small_b=0.17, plant_small_d=0.21, herbs=0.42, pot=0.24); u, g, b = W_.name(K, 'cup_dry'), P.own(K, 'w_mug', W_.mug), 'coffee_bag'; wide.update({u: 0.13, g: 0.12, far: 0.115, jr: 0.145, jb: 0.145})
    for z, row in ((1.5, [u, u, u, u, 0, jr, jr, jb, 0, far, far, far, far, 0, g, g, g, g, g, 0, 'herbs', 0, jb, jr]), (1.93, ['plant_small_a', 0, far, far, far, far, far, 0, 0, jr, jr, jb, 0, 'plant_small_b', 0, u, u, 0, g, g, g, 0, 'pot', 0, far, far, far])):
        y = a0 + 0.1
        for n in row:
            if n: K.put(n, -w + 0.12 + rnd.uniform(-0.01, 0.015), y + wide[n] / 2, z, h=90 + rnd.uniform(-14, 14) + (rnd.uniform(-40, 40) if n in (u, g) or 'plant' in n else 0), solid=False)
            y += wide.get(n, 0.12)
    K.put('plant_trail', -w + 0.13, 7.14, 1.93, h=90, solid=False)
    # what there is, over the shelves, and the name of the house on the wall at the end
    P.board(L, 'board', 5.35, 2.93, 3.3, 0.74, black, frame=0.035, deep=0.03, rough=0.55); P.board(At(K, 0, BACK), 'name', -1.79, 2.93, 2.3, 0.46, wood, frame=0.03, deep=0.035)
    K.mark('order', FACE + 0.48, 5.0, 1.03, 270, at=[FACE - 0.25, 5.12]); K.mark('idle', FACE + 0.95, 8.75, 0, 270, role='bar'); [K.mark('idle', x, y, 0, hh, role='queue', n=i) for i, (x, y, hh) in enumerate(((-1.36, 4.15, 2), (-1.42, 3.35, 356), (-1.05, 2.5, 330), (-0.3, 1.95, 300)))]
    K.mark('stand', -3.26, 5.0, 0, 90, role='cashier'); K.mark('stand', -3.22, 6.5, 0, 90, role='barista'); K.mark('stand', -3.3, 8.2, 0, 270, role='barista'); K.mark('steam', mid - 0.2, 6.2, 1.2)

    S = At(K, (-w + BAR) / 2, 2.94); a = (BAR + w) / 2 - 0.015; [S.box('side', q, -0.3, 0, q + 0.025, 0, 1.42, wood, 0.003, 2) for q in (-a, -0.0125, a - 0.025)]; S.box('rear', -a, -0.012, 0.06, a, 0, 1.42, wood, 0.002, 2); S.box('toe', -a, -0.27, 0, a, -0.02, 0.06, dark, 0); S.box('lid', -a - 0.01, -0.315, 1.42, a + 0.01, 0, 1.45, wood, 0.003, 0); S.block(-a, -0.3, a, 0, 1.45)      # what is for sale stands before the street end, so nobody gets behind the bar there
    for z in (0.06, 0.52, 0.97): S.box('shelf', -a, -0.295, z, a, -0.012, z + 0.022, wood, 0.002, 0)
    for z, row in ((1.45, ['plant_small_d', 0, 0, far, far, 0, g, g, g, 0, 0, 'plant_small_a']), (0.992, [b] * 5 + [0] + [b] * 5), (0.542, [g, g, g, 0, g, g, g, 0, 0, b, b, b]), (0.082, ['basket_wicker', 0, far, far, far, far])):
        x = -a + 0.06
        for n in row:
            q = wide.get(n, 0.1 if n == 0 else 0.42)
            if n: S.put(n, x + q / 2, -0.15 + rnd.uniform(-0.02, 0.02), z, 180 + rnd.uniform(-10, 10), solid=False)
            x += q + 0.012



def pastry(K, x, y):      # on the three shelves of the case, on boards and plates: rows with gaps in them
    A = At(K, x, y, 90); slate, china, card = K.paint('#2b2b2c', 0.6, name='slate'), K.paint('#efece4', 0.2, name='china'), K.paint('#f2efe6', 0.8, name='card')
    for z, items in ((1.008, (('croissant', -0.37, 5), ('roll', 0.03, 4), ('donut', 0.4, 4))), (0.768, (('muffin', -0.42, 6), ('muffin_b', -0.14, 4), ('cookie', 0.14, 6), ('donut_b', 0.42, 4))), (0.525, (('bagel', -0.4, 6), ('loaf', -0.02, 2), ('cake', 0.38, 1)))):
        z += 0.006
        for n, c, many in items:
            f = 0.13 if n in ('croissant', 'loaf', 'cake') else 0.115; A.box('tray', c - f - 0.02, -0.21, z, c + f + 0.02, 0.24, z + 0.008, slate if n in ('muffin', 'bagel', 'croissant') else china, 0.003); A.quad('tag', [(c - 0.03, -0.215, z), (c + 0.03, -0.215, z), (c + 0.03, -0.205, z + 0.035), (c - 0.03, -0.205, z + 0.035)], card)
            for i in range(many):
                if n in ('loaf', 'cake'): a, b, hh = c, (-0.09 + i * 0.2) if n == 'loaf' else 0, 4 * i
                elif n == 'croissant': a, b, hh = c - 0.075 + (i % 2) * 0.15, -0.12 + (i // 2) * 0.13, K.rnd.uniform(60, 120)
                else: a, b, hh = c - 0.06 + (i % 2) * 0.12, -0.13 + (i // 2) * 0.125, K.rnd.uniform(0, 360)
                v = A.p(a, b, z + 0.008); W_.put(K, n, v.x, v.y, v.z, hh)


def window(K, T, table, black, **_):      # a ledge along the glass, and stools
    z = 1.06; T.box('ledge', -4.32, 0.01, z - 0.045, 1.12, 0.38, z, table, 0.004, 0)
    leg = P.own(K, 'ledge_leg', lambda A: (A.pipe('leg', [(0, 0.3, 0), (0, 0.3, 1.01)], 0.017, black, 10, 1), A.pipe('leg', [(0, 0.3, 0.32), (0, 0.02, 0.32)], 0.009, black, 8, 1), A.turn('foot', [[0.05, 0], [0.05, 0.006], [0.02, 0.012]], 0, 0.3, 0, black, 14), A.box('arm', -0.012, 0.02, 0.99, 0.012, 0.33, 1.014, black, 0.002)))
    [K.put(leg, x, 0, h=180, solid=False) for x in (-4.15, -2.95, -1.3, -0.2, 1.0)]; T.block(-4.32, 0, 1.12, 0.36, z)
    for i, (x, hh, y) in enumerate(((-3.62, 182, 0.78), (-2.62, 176, 0.72), (-1.92, 196, 0.86), (-0.72, 180, 0.74), (0.26, 160, 0.9))): t = 'w%d' % (i + 1); K.mark('table', x, 0.2, z, 0, id=t, w=0.6, d=0.36); P.seat(K, 'stool_wood', x, y, hh, t, [x, 0.2], [x, y + 0.52], 'stool', 0.75, None, guest={1: 'cup', 3: 'laptop'}.get(i))
    [W_.put(K, *q) for q in (('cup', -2.62, 0.22, z, 200), ('newspaper', -2.2, 0.21, z, 172), ('laptop', -0.72, 0.2, z, 184), ('cup', -0.45, 0.15, z, 120), ('used_cup', 0.52, 0.2, z, 40), ('napkin_used', 0.62, 0.13, z, 0), ('water_ring', -1.75, 0.24, z, 0))]; P.scatter(K, 0, 0.12, z, [('plant_small_c', -4.08, 0.08), ('sugar_caddy', -1.2, 0, 178), ('napkin_holder', -3.12, 0.0, 180), ('plant_small_b', 0.9, 0.04)])


def middle(K, T, table, black, rnd, **_):      # the long table
    x, y, z = 0.42, 5.3, 0.75; n = 5; b = 0.9 / n
    for i in range(n): T.box('board', x - 0.45 + i * b + 0.0015, y - 1.32 + rnd.uniform(-0.004, 0.004), z - 0.045, x - 0.45 + (i + 1) * b - 0.0015, y + 1.32 + rnd.uniform(-0.004, 0.004), z, table, 0.003, 1)
    for s in (-1, 1): T.pipe('leg', [(x - 0.36, y + s, 0.0), (x - 0.3, y + s, z - 0.06), (x + 0.3, y + s, z - 0.06), (x + 0.36, y + s, 0.0)], 0.02, black, 8, 1); T.box('plate', x - 0.4, y + s - 0.03, z - 0.05, x + 0.4, y + s + 0.03, z - 0.044, black, 0.001)
    T.box('rail', x - 0.02, y - 1.0, z - 0.1, x + 0.02, y + 1.0, z - 0.062, black, 0.002); T.block(x - 0.45, y - 1.32, x + 0.45, y + 1.32, z); K.mark('table', x, y, z, 0, id='long', w=0.9, d=2.64)
    for s, ys in ((-1, (4.42, 5.28, 6.12)), (1, (4.5, 5.36, 6.2))):
        for i, q in enumerate(ys): out = (s, i) == (1, 2); P.seat(K, 'chair_spindle', x + s * (0.88 if out else 0.74), q, 270 if s > 0 else 90, 'long', [x + s * 0.26, q], loose=(0.05, 22 if out else 9), guest='laptop' if (s, i) == (-1, 1) else None)      # (one of them left as somebody got up)
    P.scatter(K, x, y, z, [('vase_flowers', 0.03, 0.1), ('sugar_caddy', -0.03, -0.42, 80), ('napkin_holder', 0.05, 0.55, 20)]); [W_.put(K, *q) for q in (('laptop', x - 0.2, y - 0.02, z, 92), ('cup', x - 0.12, y + 0.27, z, 30), ('phone', x - 0.33, y - 0.27, z, 80), ('newspaper', x + 0.14, y - 0.86, z, 250), ('used_cup', x + 0.24, y + 0.98, z, 210), ('crumbs', x + 0.26, y + 0.8, z, 0), ('napkin_used', x + 0.12, y + 1.1, z, 50), ('water_ring', x + 0.2, y + 0.18, z, 0), ('water_ring', x - 0.26, y - 0.9, z, 0))]


def bench(K, w, wood, panel, seat, black, brass, f, **_):      # along the right wall
    y0, y1 = 1.72, 7.92; R = At(K, w, 0, 270); u0, u1 = -y1, -y0      # (its x runs toward the street)
    R.box('front', u0, -0.555, 0, u1, -0.53, 0.405, wood, 0.003, 0); [R.box('end', u - 0.02, -0.56, 0, u + 0.02, 0, 0.95, wood, 0.004, 2) for u in (u0, u1)]; R.box('lid', u0, -0.57, 0.405, u1, -0.02, 0.425, wood, 0.003, 0)
    n = 5; s = (u1 - u0 - 0.05) / n; pad = P.own(K, 'bench_pad', lambda A: P.pillow(A, 'pad', -s / 2 + 0.003, -0.54, 0.425, s / 2 - 0.003, -0.1, 0.495, seat, 0.026, (0, 0.004, 0.012), (8, 4, 1))); back = P.own(K, 'bench_roll', lambda A: P.channels(A, -s / 2 + 0.002, s / 2 - 0.002, 0.5, 0.93, -0.115, -0.03, seat, 0.155, 0.018, 0.03))
    for i in range(n): v = R.p(u0 + 0.025 + (i + 0.5) * s, 0); K.put(pad, v.x, v.y, 0, h=270, solid=False); K.put(back, v.x, v.y, 0, h=270, solid=False)
    R.block(u0, -0.55, u1, 0, 0.9); x = w - 1.03
    def two(t, y, chair, clutter, hh=90): K.put('table_round_small', x, y, h=90); K.mark('table', x, y, 0.74, 0, id=t, r=0.3); P.seat(K, chair, x - 0.6, y, hh, t, [x - 0.17, y]); P.seat(K, None, w - 0.34, y, 270, t, [x + 0.17, y], [x + 0.02, y + 0.63], 'bench', 0.5); P.scatter(K, x, y, 0.745, clutter)
    two('b1', 2.27, 'chair_curve', [('vase_small', 0.0, -0.2), ('sugar_caddy', 0.02, 0.2, 100)], 90); two('b2', 3.53, 'chair_curve', [('vase_small', 0.02, 0.19)], 77); [W_.put(K, *q) for q in (('used_cup', x + 0.04, 3.46, 0.742, 70), ('crumbs', x - 0.05, 3.54, 0.742, 0), ('napkin_used', x - 0.1, 3.4, 0.742, 0), ('cup', x + 0.1, 5.42, 0.742, 200), ('book_open', x - 0.06, 4.9, 0.742, 268), ('water_ring', x + 0.05, 6.75, 0.742, 0))]; two('b4', 6.9, 'chair_curve', [('sugar_caddy', 0.05, 0.19, 60)], 112)
    y = 5.24; K.mark('table', x, y, 0.74, 0, id='b3', w=0.7, d=1.4)      # two square ones pushed together for four
    for s in (-1, 1): K.put('table_square', x, y + s * 0.352, h=90); P.seat(K, 'chair_cafe', x - 0.66 - (0.1 if s > 0 else 0), y + s * 0.35, 90, 'b3', [x - 0.18, y + s * 0.35], guest='book' if s < 0 else None, over='jacket_on_chair' if s > 0 else None); P.seat(K, None, w - 0.34, y + s * 0.35, 270, 'b3', [x + 0.18, y + s * 0.35], [x + 0.02, y + s * 1.02], 'bench', 0.5, guest='cup' if s > 0 else None)
    P.scatter(K, x, y, 0.745, [('vase_small', 0.0, 0.03), ('napkin_holder', -0.02, -0.14, 85)]); R.put('pillow', -2.95, -0.21, 0.71, 174, solid=False, tilt=(70, 0)); R.put('pillow_b', -6.2, -0.21, 0.66, 188, solid=False, tilt=(68, 0)); K.put('backpack', w - 1.75, 4.42, 0, h=250, solid=False)
    # pictures, not in rank and file, and lamps between them
    for sl, u, c, pw, ph, mt, ps, tl in (('art1', -2.98, 1.98, 0.86, 1.08, black, 0.09, 0.3), ('art2', -4.1, 2.18, 0.5, 0.62, wood, 0.07, -0.4), ('art3', -4.14, 1.5, 0.42, 0.42, black, 0.05, 0), ('art4', -5.95, 1.92, 1.15, 0.8, wood, 0.08, 0.3), ('art5', -7.22, 2.12, 0.42, 0.56, black, 0.06, -0.5)): P.board(R, sl, u, c, pw, ph, mt, frame=0.022, deep=0.028, passe=ps, tilt=tl)
    ball = P.own(K, 'cafe_sconce', lambda A: (A.turn('rose', [[0.05, 0], [0.05, 0.012], [0.044, 0.018], [0, 0.018]], 0, 0, 0, brass, 18, 1), A.pipe('arm', [(0, -0.01, 0), (0, -0.09, 0.005), (0, -0.12, 0.04), (0, -0.12, 0.06)], 0.006, brass, 8, 4), A.turn('cup', [[0.0, 0.055], [0.03, 0.058], [0.034, 0.075], [0.028, 0.08]], 0, -0.12, 0, brass, 16), A.turn('ball', [[0.024, 0.074], [0.046, 0.088], [0.062, 0.115], [0.066, 0.142], [0.06, 0.172], [0.043, 0.196], [0.02, 0.208], [0.0, 0.21]], 0, -0.12, 0, K.glow('#ffe2b8', 3.2), 18)))
    for y in (1.98, 5.02, 6.88): K.put(ball, w, y, 1.62, h=270, solid=False); K.lamp('bulb', w - 0.15, y, 1.76, lm=480, k=2850, r=0.07)
    # toward the street: a big plant that leans to the light, hooks with a coat, umbrellas
    K.put('plant_big', 3.8, 0.75, h=200); K.put('umbrella_stand', 2.95, 0.3); R.box('hooks', -1.62, -0.034, 1.62, -1.0, 0, 1.72, wood, 0.004, 0); [P.hook(R.at(0, -0.024), f, u, 1.665) for u in (-1.52, -1.38, -1.24, -1.1)]; W_.put(K, 'tote', w - 0.085, 1.24, 1.655, 270)
    # after the bench: water, glasses, the tub for what has been used, and where the cups go
    C = At(K, w - 0.5, 8.98, 270); P.cabinet(C, -0.75, 0.75, 0, 0.92, 0.48, panel, brass, [(0.5, 'door'), (0.5, 'door'), (0.5, 'door')], toe_mat=black); C.box('top', -0.77, -0.02, 0.92, 0.77, 0.49, 0.95, wood, 0.004, 0); C.block(-0.75, 0, 0.75, 0.5, 0.95); C.box('flap', 0.32, -0.006, 0.66, 0.68, 0.0, 0.8, black, 0.004)
    for n, a, b, hh in (('bus_tub', 0.42, 0.24, 180), ('carafe', -0.55, 0.2, 0), ('carafe', -0.4, 0.26, 40), ('sugar_caddy', -0.1, 0.14, 180), ('napkins', 0.05, 0.3, 170), ('plant_small_d', 0.66, 0.36, 40), (W_.name(K, 'tumbler'), -0.66, 0.36, 0), (W_.name(K, 'tumbler'), -0.57, 0.38, 0), (W_.name(K, 'tumbler'), -0.66, 0.27, 0), (W_.name(K, 'tumbler'), -0.29, 0.38, 0), (W_.name(K, 'tumbler'), -0.3, 0.12, 0)): C.put(n, a, b, 0.95, hh, solid=False)
    K.put('high_chair', 1.35, 9.6, h=170)


def nook(K, w, d, wall2, brass, black, strip, panel, rnd, **_):      # the room with the books
    N = At(K, 0, d); x0, x1 = 1.6, w; D = 0.3; cols = [x0, 2.46, 3.4, x1]; rows = [0.62, 0.98, 1.34, 1.7, 2.08, 2.44]
    N.box('base', x0, -D - 0.06, 0.08, x1, 0, 0.6, panel, 0.003, 0); N.box('toe', x0, -D, 0, x1, 0, 0.08, black, 0); N.box('ledge', x0, -D - 0.075, 0.6, x1, 0, 0.625, panel, 0.004, 0); N.box('head', x0, -D - 0.01, 2.44, x1, 0, 2.95, panel, 0.003, 0); P.along(N, 'crown', x0, x1, 2.85, P.CROWN, panel, -D - 0.01)
    for a, b in zip(cols, cols[1:]): P.panels(N, a + 0.01, b - 0.01, 0.1, 0.58, panel, 2 if b - a > 0.9 else 1, ((0.1, 0.9),), b=-D - 0.06, rail=0.06, thick=0.012, raised=False)
    for x in cols: N.box('side', max(x0, x - 0.02), -D - 0.01, 0.625, min(x1, x + 0.02), 0, 2.44, panel, 0.002, 2)
    N.face('behind', x0, 0.62, x1, 2.44, -0.006, panel)
    inks = [K.paint(c, 0.7, name='book') for c in ('#7d2f2a', '#2e4a5b', '#c9b68d', '#e6dfd0', '#475339', '#a8622f', '#2b2b2d', '#8a8f86')]; kinds = [P.own(K, 'books_%d' % i, lambda A, i=i: P.books(A, -0.2, 0.2, 0, 0.2, inks, random.Random(40 + i), high=(0.18, 0.28))) for i in range(4)]
    for i, (a, b) in enumerate(zip(cols, cols[1:])):
        for j, z in enumerate(rows[:-1]):
            if j: N.box('shelf', a + 0.02, -D + 0.005, z - 0.022, b - 0.02, 0, z, panel, 0.002, 0)
            t = rows[j + 1]; N.box('strip', a + 0.03, -D + 0.02, t - 0.028, b - 0.03, -D + 0.03, t - 0.022, strip, 0); N.lamp('panel', (a + b) / 2, -D + 0.03, t - 0.032, lm=95, k=2800, w=b - a - 0.1, d=0.012)
            x = a + 0.04 + rnd.uniform(0, 0.03); full = [1.0, 0.62, 0.85, 0.5, 0.9, 0.7][(i * 5 + j * 3) % 6]
            while x + 0.4 < a + 0.06 + (b - a - 0.08) * full: N.put(kinds[rnd.randrange(4)], x + 0.2, -0.03, z, 180, solid=False); x += 0.405
            if b - 0.04 - x > 0.3: N.put(['plant_small_b', 'pot', 'vase_c', 'plant_small_d', 'pot'][(i + j * 2) % 5], (x + b - 0.04) / 2, -0.15, z, rnd.uniform(150, 210), solid=False)
    N.block(x0, -D - 0.07, x1, 0, 2.4)
    y = BACK + 0.17; W = At(K, x0, 0, 90); P.along(At(K, w, 0, 270), 'skirt', -d + D, -y, 0, P.SKIRT, wall2); P.along(W, 'skirt', y, d - D, 0, P.SKIRT, wall2)
    P.board(W, 'art6', 11.75, 1.72, 1.2, 0.86, brass, frame=0.03, deep=0.03, rough=0.5); W.pipe('arm', [(11.75, 0, 2.33), (11.75, -0.14, 2.37)], 0.007, brass, 8, 1); W.turn('hood', [[0.0, -0.2], [0.02, -0.2], [0.02, 0.2], [0, 0.2]], 11.75, -0.15, 2.37, brass, 12, 0); W.lamp('spot', 11.75, -0.17, 2.35, aim=(11.75, 0.02, 1.68), lm=420, k=2800, deg=125, soft=0.8)
    P.own(K, 'rug_books', rug); K.put('rug_books', 2.95, 11.85, 0.0, h=90, solid=False)
    m = 11.86; K.mark('table', 3.2, m, 0.55, 0, id='n1', w=0.45, d=0.55); K.put('table_side', 3.2, m, h=92); [P.seat(K, 'chair_lounge', w - 0.52, m + q, hh, 'n1', [3.3, m + q * 0.26], at, 'sofa', 0.42, (0.02, 3)) for q, hh, at in ((-0.66, 296, [3.12, 11.0]), (0.62, 246, [3.14, 12.72]))]
    K.mark('table', 1.9, 11.28, 0.55, 0, id='n2', w=0.5, d=0.42); K.put('table_side', 1.9, 11.28, h=90); P.seat(K, 'armchair', 2.03, 10.62, 8, 'n2', [1.94, 11.17], [2.72, 10.72], 'sofa', 0.43, (0.02, 4))
    K.put('floor_lamp', 4.12, 11.86, h=200); K.lamp('bulb', 4.12, 11.86, 1.42, lm=950, k=2700, r=0.09); P.candle(K, 3.14, m + 0.02, 0.551); W_.put(K, 'book_open', 1.86, 11.3, 0.551, 25)
    K.lamp('spot', 2.9, 11.6, 2.9, lm=800, k=2900, deg=95, soft=0.9, aim=(2.98, 11.8, 0)); K.put('plant_snake', 1.9, 12.72, h=30)


def rug(A, w=2.0, d=1.6):
    K = A.K; a, b = K.mat('wool', tint='#b6a180', rough=1.2), K.mat('wool', tint='#6a3b2c', rough=1.2); w, d = w / 2, d / 2; A.box('rug', -w, -d, 0.001, w, d, 0.012, a, 0.004)
    for x0, y0, x1, y1 in ((-w + 0.1, -d + 0.1, w - 0.1, -d + 0.16), (-w + 0.1, d - 0.16, w - 0.1, d - 0.1), (-w + 0.1, -d + 0.16, -w + 0.16, d - 0.16), (w - 0.16, -d + 0.16, w - 0.1, d - 0.16)): A.quad('line', [(x0, y0, 0.0126), (x1, y0, 0.0126), (x1, y1, 0.0126), (x0, y1, 0.0126)], b)


def bakery(K, T, w, d, steel, **_):      # behind the steel window
    for n, x, y, hh in (('oven_deck', -3.62, d - 0.55, 180), ('prep_table', -2.0, 11.35, 180), ('mixer', -4.0, 11.0, 90), ('sack_flour', -2.62, d - 0.3, 170)): K.put(n, x, y, h=hh)
    P.rack(At(K, -1.6, d - 0.05), steel, 1.3, 0.46); [K.put(n, x, d - 0.3, z, h=hh, s=s, solid=False) for n, x, z, hh, s in (('boxes', -1.72, 0.2, 176, 1), ('containers', -1.7, 0.74, 182, 1), ('w_paper_cups', -1.16, 0.74, 20, 1), ('w_jar_b', -2.02, 1.27, 0, 1.2), ('w_jar', -1.84, 1.27, 0, 1.2), ('w_jar_b', -1.66, 1.27, 0, 1.2), ('basket_bread', -1.24, 1.27, 170, 1.3), ('boxes', -1.55, 1.78, 184, 0.8))]; [K.put(n, x, y, 0.9, h=hh, solid=False) for n, x, y, hh in (('dough_box', -2.45, 11.42, 180), ('cutting_board', -1.75, 11.25, 170), ('containers', -1.45, 11.5, 180), ('utensils', -2.15, 11.6, 0))]
    A = At(K, 0, d); A.face('splash', -w, 0, -0.85, 1.9, -0.012, K.mat('tile_glazed')); A.box('lip', -w, -0.014, 1.9, -0.85, 0, 1.91, steel, 0); A.box('hood', -4.35, -1.15, 2.05, -2.9, 0, 2.5, steel, 0.004); K.lamp('panel', -3.62, d - 1.1, 1.15, lm=60, k=1900, w=0.8, d=0.12, aim=(-3.62, d - 2.5, 0.8))
    for x in (-3.5, -1.8): T.box('panel', x - 0.6, 11.55, 2.97, x + 0.6, 11.85, 3.0, K.glow('#f3f6ff', 4.5), 0); K.lamp('panel', x, 11.7, 2.96, lm=3400, k=4200, w=1.2, d=0.3)
    K.mark('stand', -2.05, 12.15, 0, 180, role='cook'); K.mark('stand', -3.35, 11.6, 0, 0, role='cook')


def passage(K, d, wood, cream, black, brass, panel, f, rnd, **_):      # to the restrooms and the back door
    R = At(K, 0.35, 0, 270)
    for u in (-12.35, -11.05): P.door(R, u - 0.42, u + 0.42, 2.05, panel, brass, cream, b=-0.05); R.box('plate', u - 0.055, -0.056, 1.5, u + 0.055, -0.05, 1.61, black, 0.002)
    E = At(K, -0.2, d); P.door(E, -0.45, 0.45, 2.05, panel, black, cream, b=-0.05); P.exit_sign(E, f, 0, 2.38); L = At(K, -0.75, 0, 90); P.outlet(L, f, 10.6); L.box('notes', 11.0, -0.018, 1.15, 12.1, 0, 1.85, wood, 0.003, 0); L.face('cork', 11.03, 1.18, 12.07, 1.82, -0.0185, K.paint('#a9804f', 0.95))
    for i in range(9): a, c = 11.1 + (i % 5) * 0.2 + rnd.uniform(-0.03, 0.03), 1.33 + (i // 5) * 0.29 + rnd.uniform(-0.04, 0.04); q, s = rnd.uniform(0.05, 0.075), rnd.uniform(0.07, 0.1); L.quad('note', [(a - q, -0.0195, c - s), (a + q, -0.0205, c - s), (a + q, -0.022, c + s), (a - q, -0.0195, c + s)], K.paint(['#f2efe6', '#e8c95a', '#d98a6a', '#8fb3c4', '#f2efe6'][i % 5], 0.8, name='note'))
    K.put('wet_floor_sign', -0.55, 12.75, h=100)
    for y in (11.0, 12.6): At(K, -0.2, y, 180, 2.7).turn('light', [[0.0, -0.002], [0.042, -0.002], [0.045, -0.006], [0.06, -0.004], [0.062, 0]], 0, 0, 0, K.glow('#ffe9cc', 6), 18); K.lamp('spot', -0.2, y, 2.66, lm=700, k=3200, deg=100, soft=0.8, aim=(-0.2, y, 0))


def overhead(K, T, w, h, beam, white, black, brass, f, **_):
    for i in range(9): y = 0.62 + i * 1.075; T.box('beam', -w, y - 0.055, h - 0.25, w, y + 0.055, h, beam, 0.006, 0, caps=(1, 0))
    zinc = K.paint('#d9d8d3', 0.38, 0.75); P.duct(T, [(1.62, BACK, 3.13), (1.62, 1.5, 3.13)], 0.165, zinc, black, hang=h, grilles=[(1.2, 'l'), (3.0, 'r'), (4.9, 'l'), (6.8, 'r')]); At(K, 1.62, 1.5, 180, 3.13).turn('cap', [[0.171, -0.03], [0.171, 0.003], [0.0, 0.005]], 0, 0, 0, zinc, 20, 1)
    lens = K.glow('#ffe6c4', 14); x = -1.25; P.track(K, [x, 3.0], [x, 9.3], 3.2, [(0.05, [FACE - 0.3, 3.5, 1.0], 0.8), (0.17, [-w, 4.1, 2.92], 1.0), (0.30, [-w, 5.35, 2.92], 1.0), (0.42, [-w, 6.5, 2.92], 0.9), (0.5, [FACE - 0.35, 6.3, 1.1], 0.8), (0.66, [-w, 7.6, 1.6], 0.8), (0.80, [-2.4, BACK, 2.9], 0.9), (0.9, [-1.2, BACK, 2.9], 0.9), (0.97, [FACE - 0.3, 8.7, 1.03], 0.7)], black, lens, lm=1700, k=3300, deg=44, top=h)
    x = 2.55; P.track(K, [x, 1.6], [x, 8.8], 3.2, [(0.06, [3.8, 0.8, 1.2], 0.9), (0.2, [w, 3.0, 1.95], 1.0), (0.36, [w, 4.14, 1.9], 0.8), (0.52, [3.35, 5.2, 0.7], 0.8), (0.6, [w, 5.95, 1.9], 1.0), (0.78, [w, 7.2, 2.1], 0.8), (0.95, [w - 0.3, 8.95, 0.9], 0.8)], black, lens, lm=1700, k=3300, deg=44, top=h)
    ball = lambda A: (A.turn('cap', [[0.03, 0.233], [0.034, 0.253], [0.02, 0.288], [0.006, 0.308]], 0, 0, 0, brass, 18), A.turn('globe', [[0.0, 0.0], [0.045, 0.006], [0.085, 0.029], [0.112, 0.066], [0.122, 0.113], [0.115, 0.161], [0.092, 0.201], [0.06, 0.227], [0.03, 0.236]], 0, 0, 0, K.glow('#ffe4bd', 3.4), 24))
    x, z = (BAR + FACE) / 2 + 0.05, h - 1.523
    for y in (5.35, 6.75, 8.1, 9.0): P.pendant(K, 'cafe_globe', ball, x, y, z, h, brass, 0.005); K.lamp('bulb', x, y, z + 0.113, lm=1100, k=3000, r=0.11)
    dome = lambda A: (A.turn('dome', [[0.225, 0.0], [0.228, 0.004], [0.215, 0.05], [0.185, 0.115], [0.135, 0.17], [0.075, 0.205], [0.034, 0.215], [0.03, 0.27], [0.012, 0.3]], 0, 0, 0, black, 32), A.turn('inside', [[0.225, 0.0], [0.211, 0.048], [0.181, 0.112], [0.131, 0.166], [0.07, 0.2], [0.0, 0.205]][::-1], 0, 0, 0, white, 32), A.turn('bulb', [[0.0, 0.075], [0.024, 0.082], [0.034, 0.105], [0.028, 0.135], [0.016, 0.16], [0.014, 0.2]], 0, 0, 0, K.glow('#ffe0b4', 12), 14))      # enamel, black outside and white within
    for y in (4.62, 5.98): x, z = 0.42, 1.78; P.pendant(K, 'cafe_dome', dome, x, y, z, h, black); K.lamp('spot', x, y, z + 0.11, lm=1300, k=3000, deg=128, soft=0.6, r=0.05)
    # what nobody looks at and everybody would miss
    [P.sprinkler(K, f, x, y, h) for x, y in ((-2.9, 1.7), (0.2, 2.2), (3.2, 2.2), (-0.4, 5.9), (3.2, 5.9), (-3.3, 6.6), (0.4, 9.1), (3.1, 9.1))]; P.smoke(K, f, 0.9, 3.35, h); P.smoke(K, f, -3.0, 9.55, h); P.camera(K, f, -3.3, 4.9, h); A, R = At(K, 0, BACK), At(K, w - 0.012, 0, 270)
    P.speaker(A, f, 0.95, 3.0); P.speaker(At(K, 0, 0, 0), f, -3.3, 3.05); P.exit_sign(A, f, -0.2, 2.62); P.thermostat(A, f, 0.62, 1.46); P.switch(A, f, 0.62, 1.15, 3); P.outlet(A, f, 1.2); A.put('extinguisher', 0.62, 0, 0.92, 180, solid=False); [P.outlet(R, f, u, 0.72) for u in (-8.05, -1.66)]; P.vent(A, f, 1.0, 3.32, 0.55, 0.16); K.put('clock', 1.12, BACK, 2.35, h=180, solid=False)
    for x, z in ((-2.35, 0), (-1.2, 0.1), (0.55, -0.06)): K.put('plant_hang', x, 0.42, h + z, h=K.rnd.uniform(0, 360), solid=False)


def ways(K):
    W = lambda *p, **k: K.mark('way', 0, 0, pts=[list(q) for q in p], **k); right, back, bar, gate = (2.02, 9.0), (-0.2, 9.5), (-1.1, 9.55), (-3.26, 9.7); x = 2.02
    W((1.95, 0.4), (1.95, 1.6), (x, 2.93), (x, 4.15), (x, 6.22), (x, 7.53), right); [W((x, y), (3.39, y)) for y in (2.93, 4.15, 6.22, 7.53)]; W((1.95, 1.6), (0.28, 1.68), (-0.95, 1.72), (-1.9, 1.56), (-2.62, 1.5), (-3.62, 1.5)); W((-0.95, 1.72), (-1.3, 2.6), (-1.35, 4.2), (-1.4, 5.0), (-1.2, 6.4), (-1.15, 7.3), (-1.1, 8.75), bar)
    W(bar, back, (0.9, 9.0), right); W(back, (-0.2, 11.0), (-0.2, 12.4)); W((-1.3, 2.6), (0.42, 3.4), (x, 2.93)); W((-1.15, 7.3), (0.5, 7.4), (x, 7.53)); W(right, (3.0, 9.65), (3.0, 10.6), (3.12, 11.0)); W((3.0, 10.6), (2.78, 10.95), (2.62, 11.86), (2.7, 12.6), (3.14, 12.72))
    W(bar, (-2.4, 9.62), gate, (-3.26, 8.2), (-3.26, 6.5), (-3.26, 5.0), (-3.26, 3.3), staff=1); W(gate, (-3.3, 10.6), (-3.35, 12.0), (-2.8, 12.2), (-2.05, 12.2), staff=1)      # (staff: only those who work here)
