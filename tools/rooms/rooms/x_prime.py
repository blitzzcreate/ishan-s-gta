# A steak house in a low brick building, after a real one. Boards of acacia, each of another brown, cover the ceiling; the walls by the bar are the dark brick of the house; the floor is honey-colored concrete, polished. To the left of the door a long black bar with a burnt wooden edge and high leather chairs,
# the bottles on the wall lit from behind; tables with the same burnt edges along half-high walls of old boards. Behind them the quieter room: gray walls, a large photograph, racks of wine, the window to the kitchen in a frame of boards.
# Its measures come from photographs: a door in them is 2.03 m high, and from there every distance on the floor can be told.
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent)); import parts as P, wares as W_, fronts as S
from parts import At

BAYS = [[-6.92, -4.42, 0.45, 2.42, 3, 2], [-4.10, -1.02, 0.45, 2.42, 3, 2], [2.16, 3.18, 0.45, 2.42, 2, 2], [3.50, 4.46, 0.45, 2.42, 2, 2]]      # the windows: from, to, sill, head, panes side by side and one over the other
DOOR = [0.6, 1.55]
T, XL, XR = 0.3, -7.6, 17.66      # how thick the front wall is; the whole front of the house from its left end to its right one, in the measures of the room
ROOM = dict(w=14.0, d=10.2, h=3.05, front=dict(glass=[-6.92, 4.46], sill=0.45, head=2.42, door=DOOR, hinge='r', wall=T, own=True, awn=1.42, at=dict(b='35799356', wall=0, s=-XL), cuts=[[0, 0, round(XR - XL, 2), 99], [3, 0, 18.92, 99], [1, 0, 18.54, 99]]), seed=57)
LOOKS = [dict(id='prime', suits=[], nameBack='#1c1512', nameInk='#d8262a', letters=0, art1='photo_market', art2='photo_alley', art3='bull')]

BAR, BY = -4.22, (0.42, 5.32)      # the edge of the bar the guests sit at; from where to where it goes
YR, XP, RW, XB = 6.95, 0.05, 4.6, -3.68      # the wall behind the bar room; the half-high wall beside it; the right wall, with the kitchen behind it; where the wall behind the bar room ends
HIGH, LOW = 0.92, 0.75      # tables by the bar are high, those in the other room are not

SIZES = dict(P.LAID, liquor_row=(0.95, 0.11, 0.33), wine_row=(0.76, 0.09, 0.32), tv=(1.23, 0.08, 0.72, -0.36), beer_tap=(0.6, 0.22, 0.55), bar_mat=(0.45, 0.13, 0.01), bar_tools=(0.4, 0.25, 0.2), till=(0.34, 0.19, 0.23), shaker=(0.09, 0.09, 0.22), host_stand=(0.6, 0.46, 1.41), stove_range=(0.9, 0.89, 1.06), prep_table=(1.5, 0.7, 0.99), menu_stack=(0.23, 0.32, 0.05), candle_votive=(0.07, 0.07, 0.06), salt_pepper=(0.12, 0.06, 0.17), umbrella_stand=(0.22, 0.25, 0.88), extinguisher=(0.16, 0.19, 0.52), plant_snake=(0.3, 0.33, 0.87), pot_stock=(0.4, 0.34, 0.32), plate_stack=(0.27, 0.27, 0.11), order_rail=(1.0, 0.04, 0.22), heat_lamp=(0.63, 0.23, 0.86, -0.86), napkin_holder=(0.17, 0.09, 0.12), carafe=(0.1, 0.1, 0.24))


def build(K):
    w, d, h = K.w / 2, K.d, K.h; f = P.fixtures(K); wood = lambda n, c, **k: K.mat('wood_' + n, tint=c, rough=0.72, coat=0.12, **k)
    m = dict(K=K, T=At(K), f=f, w=w, d=d, h=h, rnd=K.rnd, acacia=[wood(n, c) for n, c in (('walnut', '#ffdcc4'), ('oak', '#a86d4e'), ('mahogany', '#ffeadb'), ('oak', '#c58660'), ('walnut', '#e6b99c'), ('oak', '#905a43'), ('walnut', '#fff0e4'), ('oak', '#e0ae88'))], old=[wood(n, c) for n, c in (('oak', '#7d5543'), ('oak', '#644539'), ('walnut', '#ffdcc4'), ('oak', '#57453f'), ('oak', '#905a43'))], brick=K.mat('brick', tint='#e8b49c'), black=K.mat('wood_oak', tint='#241c18', rough=0.8), stone=K.paint('#0c0c0e', 0.05, coat=1.0), burnt=K.mat('wood_oak', tint='#cf7d54', rough=0.5, coat=0.55), rim=K.mat('wood_oak', tint='#9a5632', rough=0.45, coat=0.7), leather=K.mat('leather', tint='#3e2b23'), legs=K.mat('wood_oak', plain=1, tint='#331b15', rough=0.7),
        gray=K.mat('plaster_smooth', tint='#d6d8d8'), floor=K.mat('plaster_lime', tint='#d4b27d', rough=0.27, coat=0.5, bump=0.12, size=3.4), iron=K.paint('#141416', 0.4, 0.6), steel=K.paint('#b5b7b9', 0.3, 1.0), dark=K.paint('#0e0d0d', 0.7), tile=K.mat('tile_white'), brass=f['brass'], strip=K.glow('#ffdcae', 7), white=K.paint('#e9e7e1', 0.85))
    P.ghosts(K, SIZES)
    for part in (shell, bar, shelves, boards, high, dining, wine, kitchen, passage, overhead, street): part(**m)
    ways(K); P.wear(K, much=0.08); S.finish(K, [dict(a=[DOOR[1] - 0.14, 0], b=[DOOR[0] + 0.14, 0], z0=0.3, z1=1.95)]); held(**m); P.tidy(K)
    K.cam('a', (-3.48, 3.2, 1.42), (-7.0, 3.35, 1.42), 14); K.cam('b', (1.1, 0.75, 1.6), (-3.6, 5.2, 1.2), 19); K.cam('c', (-1.0, 5.2, 1.3), (-5.6, 1.2, 1.35), 20); K.cam('d', (-3.3, 4.7, 1.4), (-5.9, 2.4, 1.25), 28); K.cam('e', (1.0, 3.4, 1.6), (2.2, 9.8, 1.25), 19); K.cam('f', (-1.4, 8.2, 1.6), (4.2, 5.4, 1.4), 20); K.cam('s', (-9.5, -11.0, 1.6), (1.5, 0, 2.5), 22); K.cam('t', (6.4, -4.6, 1.5), (0.2, 0, 2.9), 20); K.cam('u', (-17.5, -9.5, 1.7), (-6.5, 1.5, 2.4), 22)


def shell(K, T, w, d, h, acacia, old, brick, black, gray, floor, tile, white, dark, **_):
    P.sheet(K, 'floor', -w, 0, RW, d, 0, floor); P.sheet(K, 'floor_kitchen', RW + 0.14, 3.7, w, 7.9, 0, K.mat('tile_quarry')); P.planks(T, 'ceil', -w, 0, RW, d, h, acacia, 0.12, (0.5, 1.35), up=True, look='down', back=dark, seed=3); P.sheet(K, 'ceil_kitchen', RW + 0.14, 3.7, w, 7.9, 2.75, white, False)
    L, G, R = At(K, -w, 0, 90), At(K, 0, 0, 0), At(K, RW, 0, 270); p, q = DOOR
    # to the street: the brick of the house up to the half-high wall, gray plaster in the other room (along this wall the place's x is minus the room's)
    P.wall(G, 'front', -XP, w, h, brick, [(-b, -a, s, e) for a, b, s, e, *_ in BAYS[:2]], solid=False); P.wall(G, 'front', -RW, -XP, h, gray, [(-q, -p, 0, 2.08)] + [(-b, -a, s, e) for a, b, s, e, *_ in BAYS[2:]], solid=False)
    K.wall([(p, 0), (-w, 0), (-w, d), (RW, d), (RW, 0), (q, 0)]); P.along(G, 'skirt', -XP, w, 0, P.SKIRT, black); P.along(G, 'skirt', -p, -XP, 0, P.SKIRT, black); P.along(G, 'skirt', -RW, -q, 0, P.SKIRT, black)
    # left: brick behind the bottles, a door to the yard with the day in its two panes
    P.wall(L, 'left', 0, YR, h, brick, [(5.62, 6.42, 0, 2.06)], solid=False); P.reveal(L, 5.62, 6.42, 0, 2.06, 0, 0.12, black, foot=False); P.casing(L, 5.62, 6.42, 2.06, black); P.door(L, 5.62, 6.42, 2.06, black, K.paint('#b5b7b9', 0.3, 1.0), None, b=0.04, lever=True)
    for z0, z1 in ((0.2, 0.86), (1.06, 1.92)): L.face('pane', 5.78, z0, 6.26, z1, 0.052, K.glow('#dfe8ee', 0.9)); [L.box('bar', *q, black, 0.003, 0) for q in ((5.74, 0.036, z0 - 0.04, 6.30, 0.054, z0), (5.74, 0.036, z1, 6.30, 0.054, z1 + 0.04), (5.74, 0.036, z0, 5.78, 0.054, z1), (6.26, 0.036, z0, 6.30, 0.054, z1))]
    # behind the bar room: gray over black boards, a door under the slate
    A = At(K, 0, YR); P.wall(A, 'back', -w, XB, h, gray, [(-4.75, -3.95, 0, 2.05)], t=0.14, jamb=black, back=gray, solid=False); P.casing(A, -4.75, -3.95, 2.05, black); P.door(A, -4.75, -3.95, 2.05, K.mat('wood_oak', tint='#7a5236'), K.paint('#8c7a5a', 0.3, 1.0), None, b=0.03); K.wall([(-w, YR), (XB, YR), (XB, d)]); T.box('end', XB - 0.002, YR, 0, XB + 0.02, YR + 0.16, h, gray, 0.004, 2)
    for a0, a1 in ((-w, -4.84), (-3.86, XB)): P.panels(A, a0, a1, 0, 0.98, black, 2 if a1 - a0 > 1 else 1, ((0.14, 0.86),), rail=0.09, thick=0.018); P.along(A, 'rail', a0, a1, 0.97, P.RAIL, black)
    # the other room
    E = At(K, 0, d); E.face('rear', XB, 0, RW, h, 0, gray); C = At(K, XB + 0.02, 0, 90); C.face('side', YR + 0.16, 0, d, h, 0, gray); P.wall(R, 'right', -d, 0, h, gray, [(-6.72, -4.78, 1.02, 2.14)], t=0.14, jamb=black, back=tile, solid=False); P.along(R, 'skirt', -4.2, 0, 0, P.SKIRT, black); P.along(E, 'skirt', XB, RW, 0, P.SKIRT, black)
    y0, y1 = 3.7, 7.9; At(K, w, 0, 270).face('inner', -y1, 0, -y0, 2.75, 0, tile); At(K, 0, y1).face('inner', RW + 0.14, 0, w, 2.75, 0, tile); At(K, 0, y0, 0).face('inner', -w, 0, -RW - 0.14, 2.75, 0, tile); T.box('mat', DOOR[0] - 0.15, 0.1, 0, DOOR[1] + 0.15, 1.0, 0.008, K.paint('#1d1c1b', 0.95), 0.004); T.box('mat', -3.6, 6.5, 0, -2.5, 7.9, 0.008, K.paint('#1d1c1b', 0.95), 0.004)


def chair(A, z, leather, legs):      # a leather chair with a full back; the same one high and low
    for x in (-0.19, 0.19):
        A.box('leg', x - 0.021, -0.21, 0, x + 0.021, -0.168, z - 0.08, legs, 0.004, 2); A.prism('leg', 0, [(0.165, z - 0.08), (0.207, z - 0.08), (0.243, 0), (0.205, 0)], x - 0.021, x + 0.021, legs, 0.004, 2)
        if z > 0.6: A.box('rung', x - 0.012, -0.17, 0.27, x + 0.012, 0.2, 0.305, legs, 0.003, 1)
    if z > 0.6: A.box('rung', -0.17, -0.2, 0.2, 0.17, -0.178, 0.24, legs, 0.003, 0); A.box('rung', -0.17, 0.2, 0.3, 0.17, 0.222, 0.335, legs, 0.003, 0)
    A.box('frame', -0.215, -0.215, z - 0.115, 0.215, 0.205, z - 0.055, legs, 0.005, 0); P.pillow(A, 'pad', -0.23, -0.235, z - 0.06, 0.23, 0.2, z + 0.028, leather, 0.028, (0.0, 0.004, 0.012), (5, 5, 1))
    A.prism('back', 0, [(0.150, z - 0.01), (0.222, z - 0.03), (0.298, z + 0.43), (0.232, z + 0.452)], -0.232, 0.232, leather, 0.02); A.box('seam', -0.002, 0.223, z + 0.0, 0.002, 0.226, z + 0.02, legs, 0)


def seats(K, leather, legs): return [P.own(K, n, lambda A, z=z: chair(A, z, leather, legs), seat=dict(x=0, y=-0.02, z=z, h=180), solid=[[-0.23, -0.23, 0.23, 0.28, z + 0.44]]) for n, z in (('prime_high', 0.67), ('prime_low', 0.47))]


def bar(K, T, w, old, black, stone, rim, white, leather, legs, iron, steel, dark, strip, **_):
    y0, y1 = BY; F = At(K, BAR, 0, 90); high, _low = seats(K, leather, legs); z = 1.06
    P.planks(F, 'bar', y0 + 0.03, 0.1, y1 - 0.02, z - 0.06, 0.2, old, 0.105, (0.5, 1.4), back=dark, tones=(0.5, 0.95), seed=11); F.box('toe', y0 + 0.03, 0.24, 0, y1 - 0.02, 0.3, 0.1, dark, 0); F.box('back', y0, 0.76, 0.08, y1, 0.8, z - 0.05, dark, 0)
    P.planks(At(K, BAR - 0.5, y0, 180), 'bar', -0.3, 0.1, 0.3, z - 0.06, 0.03, old, 0.105, (0.3, 0.6), back=dark, seed=12); P.planks(At(K, BAR - 0.5, y1, 0), 'bar', -0.3, 0.1, 0.3, z - 0.06, 0.02, old, 0.105, (0.3, 0.6), back=dark, seed=13)
    F.box('top', y0, 0.09, z - 0.05, y1, 0.82, z, stone, 0.004); F.box('top', y1 - 0.78, 0.82, z - 0.05, y1, 1.24, z, stone, 0.004); P.slab(F, 'rim', y0 - 0.05, -0.02, y1 + 0.06, 0.11, z - 0.066, z + 0.004, rim, 4, 0.004, 0.95, step=(0.03, 0.07)); P.slab(F, 'rim', y1 - 0.04, 0.1, y1 + 0.075, 1.27, z - 0.066, z + 0.004, rim, 6, 0.004, 0.95, 1, step=(0.03, 0.07)); F.box('leg', y1 - 0.78, 1.18, 0, y1, 1.22, z - 0.05, black, 0.004, 2)
    F.pipe('rail', [(y0 + 0.1, 0.1, 0.19), (y1 - 0.1, 0.1, 0.19)], 0.017, steel, 10, 1); [F.pipe('arm', [(y, 0.1, 0.19), (y, 0.21, 0.23)], 0.009, steel, 6, 1) for y in (0.8, 2.1, 3.5, 4.9)]; P.strip_light(F, y0 + 0.2, y1 - 0.2, 0.06, z - 0.07, 110, 2700, n=3)
    T.block(BAR - 0.82, y0, BAR + 0.02, y1, z); T.block(BAR - 1.25, y1 - 0.78, BAR - 0.8, y1, z)
    for i in range(8): y = 0.78 + i * 0.612; t = 'c%d' % (i + 1); K.mark('table', BAR - 0.18, y, z, 0, id=t, w=0.36, d=0.58); P.seat(K, high, BAR + 0.36, y, 270 + (0, 0, 0, -9, 0, 0, 13, 0)[i], t, [BAR - 0.2, y], [BAR + 0.96, y], 'stool', 0.67, (0.02, 4))
    for n, o, y, hh in (('bar_mat', 0.62, 1.7, 270), ('bar_mat', 0.62, 3.9, 270), ('beer_tap', 0.6, 2.8, 270), ('napkin_holder', 0.24, 2.2, 268), ('napkin_holder', 0.26, 4.7, 262), ('menu_stack', 0.95, 5.0, 184), ('till', 0.98, 4.72, 260), ('carafe', 0.72, 5.12, 0), ('carafe', 0.62, 5.16, 30)): K.put(n, BAR - o, y, z, h=hh, solid=False)
    bin_ = At(K, BAR - 0.32, y1 + 0.24, 0); bin_.box('bin', -0.17, -0.12, 0, 0.17, 0.12, 0.40, K.paint('#19191b', 0.5), 0.02); bin_.box('liner', -0.176, -0.126, 0.34, 0.176, 0.126, 0.43, white, 0.012); bin_.block(-0.18, -0.13, 0.18, 0.13, 0.43)      # (by the end of it a bin, its bag turned over the edge)
    [K.put('tw_rocks', BAR - 0.62 + (i % 2) * 0.09, 3.2 + i * 0.07, z, solid=False) for i in range(5)]; W_.put(K, 'water_ring', BAR - 0.3, 3.3, z + 0.001, 0); K.put('used_glass', BAR - 0.25, 3.72, z, solid=False)
    K.mark('stand', -5.6, 1.7, 0, 90, role='bartender'); K.mark('stand', -5.6, 4.0, 0, 270, role='bartender'); K.mark('order', BAR + 0.42, 5.74, z, 235, at=[BAR - 0.2, 5.15]); K.mark('idle', -2.75, 4.35, 0, 270, role='bar')


def shelves(K, w, black, dark, stone, iron, strip, rnd, **_):      # black shelves on the boards; behind the three in the middle the wall itself is lit
    B = At(K, -w, 0, 90); xs = [0.32, 1.27, 2.22, 3.30, 4.25, 5.20]; zs = (1.3, 1.7, 2.1, 2.48); z = 0.93; P.cabinet(At(K, -w + 0.62, 0, 90), xs[0], xs[-1], 0, 0.89, 0.62, black, iron, [(1, 'pair'), (0.7, 'drawers'), (1, 'steel'), (0.7, 'drawers'), (1, 'pair')], toe_mat=dark); B.box('top', xs[0] - 0.02, -0.65, 0.89, xs[-1] + 0.02, 0, z, stone, 0.004); B.block(xs[0], -0.63, xs[-1], 0, z)
    lit = K.glow('#f0f1ee', 0.95)
    for i, (a, b) in enumerate(zip(xs, xs[1:])):
        mid = 0 < i < 4; top = 2.86 if mid else 2.5; B.box('post', a - 0.022, -0.3, z, a + 0.022, 0, top, black, 0.003, 2)
        if mid: B.face('lit', a + 0.03, z + 0.06, b - 0.03, 2.06, -0.006, lit); [B.lamp('panel', (a + b) / 2, -0.03, q, lm=120, k=4600, w=b - a - 0.1, d=0.3, aim=((a + b) / 2, -3.0, q)) for q in (1.15, 1.9)]
        for j, q in enumerate(zs[: 4 if mid else 3]):
            B.box('shelf', a + 0.02, -0.27, q - 0.028, b - 0.02, -0.01, q, black, 0.003, 0)
            if i in (1, 3) and j == 0: [B.put('tw_wine' if i == 1 else 'tw_rocks', a + 0.12 + k * 0.1, -0.1 - (k % 2) * 0.09, q, solid=False) for k in range(8)]; continue
            B.put('liquor_row', (a + b) / 2, -0.14, q, 180 + rnd.uniform(-1, 1), solid=False)
        if i != 2: B.put('liquor_row', (a + b) / 2, -0.24, z, 180, solid=False)
    B.box('post', xs[-1] - 0.022, -0.3, z, xs[-1] + 0.022, 0, 2.5, black, 0.003, 2); B.put('shaker', 2.5, -0.3, z, solid=False); B.put('shaker', 2.63, -0.36, z, solid=False); B.put('bar_tools', 3.0, -0.35, z, 180, solid=False)
    for y, hh, x in ((0.42, 128, -w + 0.42), (5.62, 72, -w + 0.16)): K.put('tv', x, y, 2.42, h=hh, s=0.78, solid=False); a = math.radians(hh); K.mark('screen', x + 0.06 * math.sin(a), y + 0.06 * math.cos(a), 2.42, hh)
    P.track(K, [-6.05, 0.9], [-6.05, 4.7], 3.0, [(0.1, [-w, 1.2, 2.3], 0.8), (0.5, [-w, 2.8, 2.2], 0.9), (0.9, [-w, 4.5, 2.3], 0.8)], iron, K.glow('#ffe0b4', 14), lm=1000, k=2900, deg=52, top=3.05)


def boards(K, T, old, black, acacia, **_):      # half-high walls of old boards round the tables by the bar
    y0 = 1.62; z = 1.27
    for A, a0, a1, s in ((At(K, XP - 0.07, 0, 270), -YR - 0.07, -y0, 21), (At(K, XP + 0.07, 0, 90), y0, YR + 0.07, 22), (At(K, 0, YR - 0.07), -2.42, XP - 0.07, 23), (At(K, 0, YR + 0.07, 0), -XP - 0.07, 2.42, 24)): P.planks(A, 'half', a0, 0.02, a1, z, 0, old, 0.135, (0.5, 1.6), back=K.paint('#0e0d0d', 0.7), tones=(0.6, 1.15), seed=s)
    T.box('cap', XP - 0.1, y0 - 0.03, z, XP + 0.1, YR + 0.1, z + 0.04, black, 0.005, 1); T.box('cap', -2.45, YR - 0.1, z, XP - 0.1, YR + 0.1, z + 0.04, black, 0.005, 0); T.box('post', XP - 0.075, y0 - 0.02, 0, XP + 0.075, y0 + 0.04, z, black, 0.005, 2); T.box('post', -2.44, YR - 0.075, 0, -2.38, YR + 0.075, z, black, 0.005, 2); T.block(XP - 0.08, y0, XP + 0.08, YR + 0.08, z); T.block(-2.44, YR - 0.08, XP, YR + 0.08, z)
    # over them a beam in the boards of the ceiling, and the post that carries it
    for A, u0, u1, s in ((At(K, 0, YR - 0.09), XB, XP + 0.09, 25), (At(K, 0, YR + 0.09, 0), -XP - 0.09, -XB, 26)): P.planks(A, 'beam', u0, 2.72, u1, 3.05, 0, acacia, 0.11, (0.5, 1.4), tones=(0.6, 1.05), seed=s)
    T.box('beam_under', XB, YR - 0.09, 2.712, XP + 0.09, YR + 0.09, 2.722, acacia[3], 0.002, 0); T.quad('beam_end', [(XP + 0.09, YR - 0.09, 2.72), (XP + 0.09, YR + 0.09, 2.72), (XP + 0.09, YR + 0.09, 3.05), (XP + 0.09, YR - 0.09, 3.05)], acacia[1]); T.box('post', XP - 0.05, YR - 0.05, z + 0.03, XP + 0.05, YR + 0.05, 2.72, acacia[4], 0.006, 2)


def table(K, high, burnt, iron, w=0.72, d=0.72):      # a slab with a living edge on a black foot
    z = HIGH if high else LOW; n = 'prime_top_%d_%d' % (z * 100, w * 100)
    return P.own(K, n, lambda A: (P.slab(A, 'top', -w / 2, -d / 2, w / 2, d / 2, z - 0.055, z, burnt, 9 + round(w * 10), 0.012, 0.85), A.box('foot', -0.24, -0.24, 0, 0.24, 0.24, 0.02, iron, 0.006), A.turn('post', [[0.045, 0.02], [0.036, 0.05], [0.036, z - 0.09]], 0, 0, 0, iron, 12), A.box('plate', -0.18, -0.18, z - 0.075, 0.18, 0.18, z - 0.055, iron, 0.003)), solid=[[-w / 2, -d / 2, w / 2, d / 2, z]])


def bench(A, a0, a1, z, leather, old, black, steel, seed, foot=True):      # along a wall behind it (A): a box of boards, black leather on it
    P.planks(A, 'base', a0, 0.03, a1, z - 0.09, -0.5, old, 0.13, (0.5, 1.5), back=black, seed=seed); A.box('side', a0, -0.5, 0, a0 + 0.03, 0, z - 0.09, black, 0.003, 2); A.box('side', a1 - 0.03, -0.5, 0, a1, 0, z - 0.09, black, 0.003, 2); A.box('lid', a0, -0.52, z - 0.09, a1, -0.02, z - 0.07, black, 0.003, 0); n = max(1, round((a1 - a0) / 1.3)); s = (a1 - a0) / n
    for i in range(n): P.pillow(A, 'pad', a0 + i * s + 0.004, -0.515, z - 0.07, a0 + (i + 1) * s - 0.004, -0.09, z + 0.005, leather, 0.03, (0, 0.004, 0.012), (7, 4, 1)); P.pillow(A, 'rest', a0 + i * s + 0.004, -0.115, z + 0.04, a0 + (i + 1) * s - 0.004, -0.015, z + 0.44, leather, 0.028, (0, 0.012, 0), (7, 1, 4))
    if foot: A.pipe('foot', [(a0 + 0.06, -0.62, 0.2), (a1 - 0.06, -0.62, 0.2)], 0.016, steel, 8, 1); [A.pipe('arm', [(a, -0.62, 0.2), (a, -0.5, 0.2)], 0.01, steel, 6, 1) for a in (a0 + 0.2, (a0 + a1) / 2, a1 - 0.2)]
    A.block(a0, -0.5, a1, 0, z + 0.4)


def high(K, T, burnt, iron, leather, legs, old, black, steel, **_):      # by the bar: high tables, on one side a bench, on the other a chair
    hi, _lo = seats(K, leather, legs); top = table(K, True, burnt, iron); B = At(K, XP - 0.07, 0, 270); bench(B, -YR + 0.07, -1.72, 0.67, leather, old, black, steel, 31); C = At(K, 0, YR - 0.07); bench(C, -2.36, -0.62, 0.67, leather, old, black, steel, 32)
    x = XP - 0.99
    for i, y in enumerate((2.35, 3.68)):
        t = 'h%d' % (i + 1); K.put(top, x, y, h=0 if i % 2 else 180); K.mark('table', x, y, HIGH, 0, id=t, w=0.72, d=0.72); P.seat(K, hi, x - 0.62, y, 90, t, [x - 0.19, y], sort='stool', z=0.67, loose=(0.03, 7)); P.seat(K, None, XP - 0.38, y, 270, t, [x + 0.19, y], [x - 0.66, y + 0.67], 'booth', 0.67); P.scatter(K, x, y, HIGH, [('candle_votive', 0.06, 0.2), ('salt_pepper', -0.04, -0.22, 80)])
    for i, qx in enumerate((-1.95, -1.05)):
        y = YR - 0.99; t = 'h%d' % (i + 3); K.put(top, qx, y, h=90 if i else 270); K.mark('table', qx, y, HIGH, 0, id=t, w=0.72, d=0.72); P.seat(K, hi, qx, y - 0.62, 0, t, [qx, y - 0.19], sort='stool', z=0.67, loose=(0.03, 7)); i or P.seat(K, None, qx, YR - 0.38, 180, t, [qx, y + 0.19], [-2.74, y - 0.2], 'booth', 0.67); P.scatter(K, qx, y, HIGH, [('candle_votive', -0.18, 0.05), ('salt_pepper', 0.2, 0.0, 10)])
    x, y = -2.0, 0.98; K.put(top, x, y, h=180); K.mark('table', x, y, HIGH, 0, id='h5', w=0.72, d=0.72); [P.seat(K, hi, x + s * 0.62, y, 270 if s > 0 else 90, 'h5', [x + s * 0.19, y], [x + s * 0.62, y + 0.62], 'stool', 0.67, (0.03, 8)) for s in (-1, 1)]; P.scatter(K, x, y, HIGH, [('candle_votive', 0.0, -0.2), ('salt_pepper', 0.1, -0.22, 100)])
    W_.put(K, 'phone', XP - 1.1, 2.42, HIGH + 0.001, 74); K.put('used_plate', XP - 0.86, 3.8, HIGH, h=60, solid=False); K.put('used_glass', XP - 1.14, 3.5, HIGH, solid=False)


def dining(K, T, d, burnt, iron, leather, legs, old, black, steel, gray, **_):      # the other room: tables for four, a bench along the rear wall under a large photograph
    _hi, lo = seats(K, leather, legs); four, half = table(K, False, burnt, iron, 1.24, 0.8), table(K, False, burnt, iron, 0.74, 0.76); x = 3.02
    for i, y in enumerate((2.25, 4.35, 6.45)):
        t = 'd%d' % (i + 1); K.put(four, x, y, h=180 if i % 2 else 0); K.mark('table', x, y, LOW, 0, id=t, w=1.24, d=0.8); P.candle(K, x, y, LOW); K.put('salt_pepper', x + 0.12, y + 0.03, LOW, h=20, solid=False)
        for s in (-1, 1):
            for q in (-0.3, 0.3): P.seat(K, lo, x + q, y + s * 0.66, 180 if s > 0 else 0, t, [x + q, y + s * 0.2], [x - 0.9, y + s * 0.66], loose=(0.025, 6)); P.laid(K, x + q, y + s * 0.2, LOW, 180 if s > 0 else 0, 'tw_knife_steak', ('tw_wine',)) if i != 1 else None
    E = At(K, 0, d); bench(E, -3.3, 2.62, 0.47, leather, old, black, steel, 33, False)
    for i, qx in enumerate((-2.5, -0.36, 1.78)):
        t = 'e%d' % (i + 1); y = d - 0.94; [K.put(half, qx + s * 0.385, y, h=180 if s > 0 else 0) for s in (-1, 1)]; K.mark('table', qx, y, LOW, 0, id=t, w=1.52, d=0.76); P.candle(K, qx + 0.05, y - 0.02, LOW); K.put('salt_pepper', qx - 0.08, y + 0.04, LOW, h=100, solid=False)
        for s in (-1, 1): P.seat(K, lo, qx + s * 0.385, y - 0.66, 0, t, [qx + s * 0.385, y - 0.19], loose=(0.03, 6)); P.seat(K, None, qx + s * 0.385, d - 0.34, 180, t, [qx + s * 0.385, y + 0.19], [(-1.47, -1.43 if s < 0 else 0.71, 0.71 if s < 0 else 2.86)[i], y - 0.1], 'booth', 0.48); P.laid(K, qx + s * 0.385, y - 0.19, LOW, 0, 'tw_knife_steak', ('tw_wine',)); P.laid(K, qx + s * 0.385, y + 0.19, LOW, 180, 'tw_knife_steak', ('tw_wine',))
    P.board(E, 'art1', -0.95, 1.95, 2.0, 1.12, black, frame=0.05, deep=0.04, passe=0.06); P.board(E, 'art2', 1.75, 1.85, 0.7, 0.9, black, frame=0.035, passe=0.06)
    # a barn door of old boards on its rail
    R = At(K, RW, 0, 270); D = R.at(-2.5, -0.06); P.planks(D, 'barn', -0.56, 0.05, 0.56, 2.2, -0.02, old, 0.14, (2.2, 2.4), up=True, tones=(0.7, 1.1), back=black, seed=41); [D.box('brace', -0.56, -0.036, q, 0.56, -0.02, q + 0.12, black, 0.003, 0) for q in (0.12, 1.05, 2.03)]; D.box('leaf', -0.56, -0.019, 0.05, 0.56, 0.03, 2.2, black, 0); D.pipe('pull', [(0.44, -0.03, 0.9), (0.44, -0.08, 0.9), (0.44, -0.08, 1.3), (0.44, -0.03, 1.3)], 0.011, iron, 8, 1)
    R.box('rail', -3.75, -0.085, 2.3, -1.85, -0.075, 2.345, iron, 0.002, 0); [(R.box('strap', -2.5 + s - 0.02, -0.095, 2.06, -2.5 + s + 0.02, -0.085, 2.36, iron, 0.002, 2), R.turn('wheel', [[0.0, 0.0], [0.045, 0.0], [0.045, 0.014], [0.0, 0.016]], -2.5 + s, -0.085, 2.37, iron, 14, 1)) for s in (-0.4, 0.4)]
    K.put('host_stand', 0.5, 2.1, h=180); K.mark('stand', 0.5, 2.68, 0, 180, role='host'); K.mark('idle', 1.0, 1.3, 0, 330, role='queue', n=0); K.mark('idle', 1.6, 0.95, 0, 310, role='queue', n=1); K.put('umbrella_stand', 0.32, 0.26); K.put('plant_snake', RW - 0.32, 0.42, h=20)


def wine(K, black, iron, rnd, strip, **_):      # racks on the right wall: bottles standing, and lying in a lattice
    R = At(K, RW, 0, 270); a0, a1, a2 = -9.86, -9.24, -7.42; D = 0.34; R.block(a0, -D, a2, 0, 2.5); R.box('behind', a0, -0.012, 0.0, a2, 0, 2.56, black, 0, 0)
    for a in (a0, a1, (a1 + a2) / 2, a2): R.box('post', a - 0.02, -D, 0, a + 0.02, 0, 2.6, black, 0.003, 2)
    R.box('head', a0 - 0.03, -D - 0.01, 2.56, a2 + 0.03, 0, 2.62, black, 0.004, 0); R.box('base', a0, -D, 0.0, a2, -0.01, 0.12, black, 0.003, 0); own = P.own(K, 'prime_lying', lambda A: P.lying(A, 4, 0.125, 3))
    for i, z in enumerate((0.12, 0.55, 0.98, 1.41, 1.84, 2.2)):
        for a, b in ((a1, (a1 + a2) / 2), ((a1 + a2) / 2, a2)):
            if i: R.box('shelf', a + 0.02, -D + 0.01, z - 0.024, b - 0.02, -0.01, z, black, 0.002, 0)
            R.put('wine_row', (a + b) / 2 + rnd.uniform(-0.02, 0.02), -0.2, z, 180, solid=False); R.box('strip', a + 0.04, -D + 0.02, z + (0.40 if i < 5 else 0.355), b - 0.04, -D + 0.03, z + (0.405 if i < 5 else 0.36), strip, 0) if i % 2 else None
    for j in range(4):
        z = 0.12 + j * 0.61; c = (a0 + a1) / 2; [R.pipe('lattice', [(a0 + 0.03, -q, z + (0 if s > 0 else 0.6)), (a1 - 0.03, -q, z + (0.6 if s > 0 else 0))], 0.011, black, 4, 1) for s in (-1, 1) for q in (0.05, 0.3)]; [R.put(own, c, -0.17, z + q, solid=False) for q in (0.02, 0.34)]
    K.lamp('panel', RW - 0.75, 8.55, 2.98, lm=1100, k=2900, w=2.2, d=0.08, aim=(RW - 0.1, 8.55, 1.1))


def kitchen(K, T, w, acacia, black, steel, tile, iron, dark, **_):      # the window to it, framed in boards
    R = At(K, RW, 0, 270); P.planks(R, 'round', -7.24, 0, -4.24, 3.05, -0.02, acacia, 0.115, (0.4, 1.2), holes=[(-6.72, 1.02, -4.78, 2.14)], tones=(0.55, 1.0), seed=51); P.casing(R, -6.72, -4.78, 2.14, black, -0.02, 1.02, sill=False); R.box('sill', -6.8, -0.16, 0.98, -4.7, 0.42, 1.02, steel, 0.004); R.block(-6.8, -0.14, -4.7, 0, 1.0)
    P.board(R, 'name', -5.75, 2.56, 1.9, 0.42, black, b=-0.024, frame=0.03, deep=0.03); [R.put('heat_lamp', a, 0.28, 2.74, solid=False) for a in (-6.2, -5.3)]; [K.lamp('spot', RW + 0.28, -a, 1.92, lm=420, k=2600, deg=100, soft=0.6, r=0.04, aim=(RW + 0.28, -a, 0)) for a in (-6.2, -5.3)]; [R.put('plate_stack', a, 0.3, 1.02, solid=False) for a in (-6.45, -5.02)]; R.put('order_rail', -5.75, 0.16, 2.1, 180, solid=False)
    [K.put('stove_range', w - 0.45, y, h=270) for y in (5.0, 5.95)]; K.put('prep_table', w - 0.4, 7.1, h=270); K.put('pot_stock', w - 0.4, 5.1, 1.0, solid=False); E = At(K, w, 0, 270); E.prism('hood', 0, [(-0.95, 1.9), (-0.95, 2.06), (-0.4, 2.6), (0, 2.6), (0, 1.9)], -6.5, -4.4, steel, 0.006); K.lamp('panel', w - 0.5, 5.45, 1.88, lm=1500, k=3700, w=0.25, d=1.6)
    T.box('panel', 5.5, 5.4, 2.72, 5.8, 6.6, 2.75, K.glow('#f3f6ff', 4.2), 0); K.lamp('panel', 5.65, 6.0, 2.71, lm=2600, k=4000, w=0.3, d=1.2); K.mark('stand', 5.5, 5.4, 0, 270, role='cook'); K.mark('stand', 5.75, 6.1, 0, 90, role='cook'); K.mark('steam', w - 0.4, 5.1, 1.35)


def passage(K, d, black, brass, gray, f, **_):      # the slate over the door behind the bar room; the restrooms behind that wall
    A = At(K, 0, YR); P.board(A, 'board', -4.68, 2.52, 1.96, 0.84, black, frame=0.045, deep=0.03, rough=0.7); C = At(K, XB + 0.02, 0, 90); [P.door(C, a, a + 0.84, 2.05, K.mat('wood_oak', tint='#7a5236'), K.paint('#8c7a5a', 0.3, 1.0), black, b=-0.02) for a in (7.62, 8.9)]; P.exit_sign(At(K, 0, 0, 0), f, -(DOOR[0] + DOOR[1]) / 2, 2.32); q = At(K, 0, 0, 0); q.box('alarm', -1.95, -0.045, 1.2, -1.83, 0, 1.33, K.paint('#b3202a', 0.35, coat=0.3, name='alarm'), 0.006); q.box('bar', -1.925, -0.05, 1.24, -1.855, -0.04, 1.262, f['white'], 0.002); A.put('extinguisher', -3.84, -0.02, 0.92, 180, solid=False)
    P.switch(A, f, -3.78, 1.2, 2); P.outlet(A, f, -5.6, 1.12); P.thermostat(At(K, 0, d), f, 2.75, 1.5); P.outlet(At(K, 0, d), f, 3.1, 0.32); P.board(At(K, 0, 0, 0), 'art3', -1.86, 1.72, 0.34, 0.44, black, frame=0.02, passe=0.03)


def overhead(K, T, h, iron, dark, f, **_):
    lens, rim = K.glow('#ffe6c4', 16), K.paint('#d9d6cd', 0.5); can = P.own(K, 'prime_can', lambda A: (A.turn('rim', [[0.05, 0.002], [0.052, -0.004], [0.07, -0.005], [0.073, 0]], 0, 0, 0, rim, 18), A.turn('well', [[0.052, -0.003], [0.044, 0.02]][::-1], 0, 0, 0, rim, 18), A.turn('lens', [[0.0, 0.006], [0.047, 0.0061]][::-1], 0, 0, 0, lens, 14)))
    for x, y, lm in [(-5.55, y, 900) for y in (1.0, 2.9, 4.8)] + [(-3.1, y, 1150) for y in (1.0, 2.9, 4.8, 6.4)] + [(-1.0, y, 1100) for y in (1.0, 2.35, 3.68, 5.0, 6.0)] + [(1.05, y, 1000) for y in (1.0, 3.2, 5.4, 7.6)] + [(3.02, y, 1200) for y in (2.25, 4.35, 6.45)] + [(x, 9.0, 1200) for x in (-2.45, -0.45, 1.55, 3.4)] + [(-3.0, 7.8, 800)]: K.put(can, x, y, h, solid=False); K.lamp('spot', x, y, h - 0.02, lm=lm * 1.9, k=2950, deg=104, soft=0.8, r=0.04, aim=(x, y, 0))
    for x, lm in ((-1.7, 700), (-0.2, 700)): K.lamp('spot', x, 8.9, h - 0.03, lm=lm, k=2950, deg=46, soft=0.5, aim=(x, 10.2, 1.9))
    for x, y, lm in ((-5.55, 1.7, 1100), (-5.55, 4.1, 1100), (-3.0, 1.7, 1500), (-2.9, 4.6, 1500), (1.4, 2.2, 1300), (1.6, 5.6, 1300), (3.4, 3.4, 900), (-0.8, 8.4, 1300), (2.6, 8.6, 1000)): K.lamp('panel', x, y, 1.5, lm=lm, k=3100, w=1.8, d=1.8, aim=(x, y, h))      # what the polished floor gives back to the boards of the ceiling: more than the bake's rough one
    # glasses of amber over the bar, a thread of light in each
    amber, thread = K.glass('#f0c690', 0.02), K.glow('#ffc477', 16); jar = lambda A: (A.turn('glass', [[0.082, 0.0], [0.094, 0.008], [0.098, 0.05], [0.097, 0.235], [0.082, 0.275], [0.05, 0.305], [0.042, 0.34]], 0, 0, 0, amber, 20), A.turn('cap', [[0.044, 0.325], [0.046, 0.365], [0.02, 0.385], [0.006, 0.40]], 0, 0, 0, iron, 14), [A.pipe('thread', [(q * 0.004, 0, 0.28), (q * 0.005, 0, 0.085)], 0.0022, thread, 5, 1) for q in (-1, 1)], A.turn('bulb', [[0.0, 0.066], [0.012, 0.07], [0.016, 0.08], [0.016, 0.29], [0.012, 0.31]], 0, 0, 0, K.glass('#fff1dc', 0.02), 10))
    for x, y in ((BAR - 0.4, 1.51), (BAR - 0.4, 3.0), (BAR - 0.4, 4.28), (3.02, 3.3), (3.02, 5.4)): P.pendant(K, 'prime_jar', jar, x, y, 1.79, h, iron, 0.004); K.lamp('bulb', x, y, 1.95, lm=330, k=2300, r=0.03)
    for x, y in ((-4.75, 2.2), (-0.35, 6.25), (2.0, 5.5)): T.box('grille', x - 0.27, y - 0.27, h - 0.012, x + 0.27, y + 0.27, h, iron, 0.003); [T.box('blade', x - 0.24, y + q - 0.012, h - 0.03, x + 0.24, y + q + 0.012, h - 0.012, dark, 0.002, 0) for q in (-0.19, -0.115, -0.04, 0.04, 0.115, 0.19)]
    [P.sprinkler(K, f, x, y, h) for x, y in ((-2.2, 1.7), (-5.0, 5.9), (1.8, 2.6), (2.2, 8.0), (-1.6, 8.1))]; P.smoke(K, f, -4.2, 3.7, h); P.camera(K, f, -3.95, 6.6, h); P.speaker(At(K, 0, 10.2), f, 4.2, 2.7); P.speaker(At(K, 0, YR), f, -6.6, 2.7)


def street(K, black, iron, rnd, **_):      # the house from outside: brick piers and black windows under a deep band of rough dark boards, which is higher over the entrance and carries the name
    A = S.wall_at(K, (XL, -T), (XR, -T)); X = lambda x: x - XL; L = XR - XL; frame = K.paint('#17130f', 0.4, 0.5, name='frame'); brick, sill, foot = K.mat('brick', tint='#dcb8a8', size=2.4), K.paint('#17130f', 0.5, 0.4, name='sill'), K.paint('#97938a', 0.9, name='foot'); steel = K.paint('#6f6d64', 0.5, 0.5, name='trim'); dark = K.paint('#0d0e10', 0.08, coat=0.9, name='night'); under = K.paint('#121110', 0.8, name='under')
    band = [K.mat('wood_oak', tint=c, rough=1.25, bump=1.7) for c in ('#6e5844', '#7a634d', '#5f4b3a', '#75604a', '#67533f')]; walnut = K.mat('wood_oak', tint='#4a2c20', coat=0.3); box = [K.mat('wood_oak', tint=c, rough=0.9) for c in ('#4a2f26', '#3c2720', '#553a2e')]; more = [(8.2, 10.6), (11.3, 13.7)]; z0, zb = -0.2, 2.72; split = 0.3; red = K.glow('#e0262c', 1.3)
    for a, b, s, e, n, _r in BAYS:
        S.bay(A, X(a), X(b), s, e, T, 0.14, n, [split], frame, frame, brick, black, sill=(0.05, 0.08, sill), frame=0.055, bar=0.045, case=0.07, pane=False); z = s + split * (e - s); K.kept.setdefault('panes', []).append(dict(a=[b - 0.05, -0.12], b=[a + 0.05, -0.12], z0=round(z, 3), z1=round(e - 0.05, 3)))      # (the lower panes are painted black)
        S.inner(A, T).face('dark', -X(b) + 0.05, s + 0.05, -X(a) - 0.05, z, T - 0.155, K.paint('#0d0d0e', 0.2, coat=0.6, name='painted'))
        with S.Out(K): A.face('dark', X(a) + 0.05, s + 0.05, X(b) - 0.05, z, 0.135, dark); S.letters(A, 'PRIME', X((a + b) / 2), s + 0.23, 0.11, K.paint('#c9232a', 0.4, name='red'), 'playfair_700', 0.003, 0.06, b=0.132, res=2)
    S.leaves(A, X(DOOR[0]), X(DOOR[1]), 2.08, 0.17, walnut, walnut, iron, two=False, stile=0.13, foot=0.26, top=0.13, lock=1.02, pull='bar')
    with S.Out(K):
        P.wall(A, 'wall', 0, L, zb, brick, [(X(a), X(b), s, zb) for a, b, s, e, *_ in BAYS] + [(X(a), X(b), 0.45, zb) for a, b in more] + [(X(DOOR[0]), X(DOOR[1]), 0, 2.08)], z0=z0, solid=False); [A.box('lintel', X(a), 0.03, 2.42, X(b), T - 0.03, zb, frame, 0.004, 0) for a, b, *_ in BAYS + more]
        for a, b in ((XL - 0.24, -7.0), (-4.42, -4.10), (-0.96, -0.62), (1.84, 2.12), (3.2, 3.48), (4.5, 4.86), (7.84, 8.16), (10.66, 11.24), (13.76, 14.1), (17.16, XR + 0.24)): A.box('pier', X(a), -0.24, z0, X(b), 0.02, zb, brick, 0.01, 2); A.box('foot', X(a) - 0.008, -0.248, z0, X(b) + 0.008, 0, z0 + 0.09, foot, 0.006, 0)
        [P.blind(A, X(a), X(b), 0.45, 2.42, 0.14, frame, dark, 3, [split], brick) for a, b in more]; [A.prism('sill', 0, [(-0.05, 0.37), (-0.05, 0.42), (0.09, 0.454), (0.09, 0.37)], X(a) - 0.05, X(b) + 0.05, sill, 0.006) for a, b in more]
        P.reveal(A, X(DOOR[0]), X(DOOR[1]), 0, 2.08, 0, T, frame, foot=False); A.box('step', X(DOOR[0]) - 0.12, -0.32, z0, X(DOOR[1]) + 0.12, T, 0.0, K.mat('concrete_floor', tint='#b5b0a8'), 0.01, 0); A.box('foot', 0, -0.012, z0, X(DOOR[0]) - 0.12, 0, z0 + 0.1, foot, 0.004, 0); A.box('foot', X(DOOR[1]) + 0.12, -0.012, z0, L, 0, z0 + 0.1, foot, 0.004, 0)
        # the band goes round three sides of the house, 1.2 m before its walls; over the entrance it is higher and a little further out
        lo, hi, x0, x1, out = 4.38, 5.3, X(-1.35), X(8.9), 1.2; west, east = S.wall_at(K, (XL + 0.2, 18.62), (XL, -T)), S.wall_at(K, (XR, -T), (XR + 0.7, 18.22))
        def run(B, a0, a1, deep, top, sd):      # boards on a frame of steel; behind them the dark back of the parapet and a strip of roof
            F = B.at(0, -deep); P.planks(F, 'band', a0, zb + 0.16, a1, top - 0.09, 0, band, 0.122, (2.4, 4.8), back=under, tones=(0.82, 1.1), seed=sd, gap=0.004); F.box('trim', a0, -0.025, zb, a1, 0.05, zb + 0.17, steel, 0.006, 0); F.box('coping', a0 - 0.02, -0.045, top - 0.1, a1 + 0.02, 0.34, top, steel, 0.006, 0)
            F.at(0, 0.3, 0).face('behind', -a1, zb, -a0, top - 0.09, 0, under); B.quad('soffit', [(a0, 0, zb), (a1, 0, zb), (a1, -deep, zb), (a0, -deep, zb)], under); B.quad('gutter', [(a0, -deep, 4.12), (a1, -deep, 4.12), (a1, 0.3, 4.12), (a0, 0.3, 4.12)], under); return F
        edge = lambda F, a0, a1, top: F.box('edge', a0, -0.03, zb, a1, 0.03, top, steel, 0.004, 2)
        F = run(A, -out, x0, out, lo, 3); edge(F, -out - 0.03, -out + 0.24, lo); F = run(A, x1, L + out, out, lo, 4); edge(F, L + out - 0.24, L + out + 0.03, lo); F = run(west, 0, west.long + out, out, lo, 6); edge(F, west.long + out - 0.24, west.long + out + 0.03, lo); F = run(east, -out, east.long, out, lo, 7); edge(F, -out - 0.03, -out + 0.24, lo)
        west.box('cap', -0.02, -out, zb, 0.02, 0.3, lo, steel, 0.004, 0); east.box('cap', east.long - 0.02, -out, zb, east.long + 0.02, 0.3, lo, steel, 0.004, 0); F = run(A, x0, x1, 1.42, hi, 5); edge(F, x0 - 0.012, x0 + 0.1, hi); edge(F, x1 - 0.1, x1 + 0.012, hi)
        for a, s in ((x0, 1), (x1, -1)):      # where the higher part begins and ends
            E = A.at(a, 0, 270 if s > 0 else 90); r = lambda p, q: sorted((-s * p, -s * q)); u0, u1 = r(-1.42, 0.95); P.planks(E, 'band', u0, lo - 0.12, u1, hi - 0.09, 0, band, 0.122, (0.9, 2.4), back=under, tones=(0.82, 1.1), seed=8 + s, gap=0.004); u0, u1 = r(-1.42, -1.2); P.planks(E, 'band', u0, zb + 0.16, u1, lo, 0.0, band, 0.122, (0.3, 0.4), back=under, tones=(0.82, 1.1), seed=11 + s, gap=0.004)
        # the walls round the corners: the same piers of brick with black windows between them
        for B, L2, at in ((west, west.long, [west.long - 3.75 - k * 1.85 for k in range(7)]), (east, east.long, [2.5 + k * 2.6 for k in range(6)])):
            W = [(a, a + 1.3) for a in at]; P.wall(B, 'wall', 0, L2, zb, brick, [(a, b, 0.45, zb) for a, b in W], z0=z0, solid=False); B.box('foot', 0, -0.012, z0, L2, 0, z0 + 0.1, foot, 0.004, 0)
            for a, b in W: P.blind(B, a, b, 0.45, 2.42, 0.14, frame, dark, 2, [split], brick); B.box('lintel', a, 0.03, 2.42, b, T - 0.03, zb, frame, 0.004, 0); B.prism('sill', 0, [(-0.05, 0.37), (-0.05, 0.42), (0.09, 0.454), (0.09, 0.37)], a - 0.05, b + 0.05, sill, 0.006); [B.box('pier', c - 0.19, -0.24, z0, c + 0.19, 0.02, zb, brick, 0.01, 2) for c in (a - 0.275, b + 0.275)]
        west.box('pier', west.long - 0.6, -0.24, z0, west.long, 0.02, zb, brick, 0.01, 2); east.box('pier', 0, -0.24, z0, 0.5, 0.02, zb, brick, 0.01, 2)
        for a in (west.long - 1.6, west.long - 5.7, west.long - 9.4, west.long - 13.1): west.at(a, -0.42, 180, zb - 0.115).turn('globe', [[0.0, -0.085], [0.045, -0.073], [0.075, -0.042], [0.086, 0.0], [0.075, 0.042], [0.045, 0.073], [0.03, 0.082]], 0, 0, 0, K.glow('#ffcf8c', 3.2), 16, smooth=60)
        for x in (-4.26, -0.79, 4.68, 11.0): A.at(X(x), -0.42, 180, zb - 0.115).turn('globe', [[0.0, -0.085], [0.045, -0.073], [0.075, -0.042], [0.086, 0.0], [0.075, 0.042], [0.045, 0.073], [0.03, 0.082]], 0, 0, 0, K.glow('#ffcf8c', 3.2), 16, smooth=60); A.at(X(x), -0.42, 180, zb).turn('cap', [[0.045, -0.035], [0.06, -0.03], [0.062, 0.0]], 0, 0, 0, frame, 14)
        for x in (-6.4, -2.6, 1.08, 2.7, 7.4, 9.4, 15.4): A.at(X(x), -0.62, 180, zb).turn('can', [[0.0, -0.012], [0.05, -0.012], [0.052, -0.004]], 0, 0, 0, K.glow('#ffd9a0', 5), 12); A.at(X(x), -0.62, 180, zb).turn('ring', [[0.052, -0.014], [0.07, -0.014], [0.072, 0.0]], 0, 0, 0, steel, 14)
        F = A.at(0, -1.42); F.box('board', X(1.5), -0.07, 3.24, X(6.8), 0, 4.94, K.mat('wood_oak', tint='#3a322d', rough=1.1), 0.006, 0); S.letters(F, 'PRIME', X(4.15), 3.68, 0.84, red, 'playfair_700', 0.15, 0.19, b=-0.13, side=K.paint('#d3cfca', 0.3, 0.75, name='silver')); S.letters(A, '16330', X(sum(DOOR) / 2), 2.24, 0.11, frame, 'inter_700', 0.012, 0.05, b=-0.002, res=2)
        # a lamp of amber glass by the door, the long box of dark boards with three shrubs
        x = X(DOOR[1]) + 0.42; A.box('lamp', x - 0.13, -0.17, 1.98, x + 0.13, -0.02, 2.16, K.glow('#ffb765', 2.4), 0.004); [A.box('cage', x - 0.145 + i * 0.09, -0.185, 1.97, x - 0.128 + i * 0.09, -0.005, 2.17, frame, 0.002) for i in range(4)]; A.box('cap', x - 0.17, -0.21, 2.165, x + 0.17, 0, 2.19, frame, 0.003); A.box('cap', x - 0.15, -0.19, 1.95, x + 0.15, 0, 1.972, frame, 0.003)
        B = A.at(X(-1.15), -1.0, 180, z0); P.planks(B, 'box', -0.85, 0.03, 0.85, 0.7, -0.3, box, 0.13, (0.9, 1.7), back=under, seed=31); [P.planks(B.at(s * 0.85, 0, 270 if s < 0 else 90), 'box', -0.3, 0.03, 0.3, 0.7, 0, box, 0.13, (0.6, 0.7), back=under, seed=32 + s) for s in (-1, 1)]; P.planks(B.at(0, 0.3, 0), 'box', -0.85, 0.03, 0.85, 0.7, 0, box, 0.13, (0.9, 1.7), back=under, seed=35); [B.box('rim', *q, frame, 0.004) for q in ((-0.88, -0.33, 0.69, 0.88, -0.27, 0.75), (-0.88, 0.27, 0.69, 0.88, 0.33, 0.75), (-0.88, -0.27, 0.69, -0.82, 0.27, 0.75), (0.82, -0.27, 0.69, 0.88, 0.27, 0.75))]; B.quad('soil', [(-0.82, -0.27, 0.7), (0.82, -0.27, 0.7), (0.82, 0.27, 0.7), (-0.82, 0.27, 0.7)], K.paint('#2e241c', 0.95, name='soil'))
    for i in range(5): K.put('plant_small_c', -1.15 + (i - 2) * 0.33, -T - 1.0 + (0.1 if i % 2 else -0.1), z0 + 0.36, h=rnd.uniform(0, 360), s=2.3 + 0.35 * (i % 2), solid=False, part='front')      # (their pots are down in the box)


def held(K, w, black, iron, **_):      # what the sliding door's rail and the two screens hang from. Built last: every piece draws from the row of numbers that also moves the chairs a little, and those are to stay where they are
    R = At(K, RW, 0, 270); [R.pipe('spacer', [(q, -0.078, 2.322), (q, 0.002, 2.322)], 0.012, iron, 10, 1) for q in (-3.65, -3.1, -2.5, -1.95)]
    for y, x in ((0.42, -w + 0.42), (5.62, -w + 0.16)): K.pipe('tv_arm', [(-w, y, 2.42), (x, y, 2.42)], 0.016, black, 10, res=1); K.box('tv_plate', -w, y - 0.06, 2.34, -w + 0.012, y + 0.06, 2.50, black, 0.002)


def ways(K):
    W = lambda *p, **k: K.mark('way', 0, 0, pts=[list(q) for q in p], **k); a, b, c = -2.75, 1.3, 7.66
    W((1.08, 0.4), (b, 1.1), (b, 3.4), (b, 5.6), (b, c)); W((b, 1.1), (-0.5, 1.05), (-0.9, 1.6), (a, 1.7)); W((a, 1.7), (a - 0.45, 1.3), (-3.3, 0.8)); W((b, 3.4), (0.62, 3.3), (0.52, 2.7)); W((a, 1.7), (a, 3.0), (a, 4.35), (a, 5.3), (a - 0.1, 6.3), (-3.05, 7.0), (-3.0, c), (-1.5, c), (0.4, c), (b, c))
    W((b, c), (2.3, 7.72), (3.4, 7.85), (3.62, 8.6)); W((a, 4.35), (-1.72, 4.42)); W((a, 3.0), (-1.72, 3.02)); W((-3.0, c), (-1.43, 8.1), (-1.43, 9.1)); W((0.4, c), (0.71, 8.1), (0.71, 9.1)); W((3.62, 8.6), (2.95, 9.1)); W((a, 5.3), (-3.72, 5.8)); W((a, 5.3), (-4.6, 5.92), (-5.62, 5.86), (-5.62, 4.0), (-5.62, 1.7), staff=1); W((3.4, 7.85), (4.1, 7.6), (5.5, 7.3), (5.65, 6.1), (5.5, 5.4), staff=1)
