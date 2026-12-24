# Anthropologie, level 1, a corner store with panes on five sides, after photographs: terracotta plaster and old dark boards outside. Inside a floor of light oak, cream columns on dark wooden feet; six meters behind the door a wall of strong blue
# with clothes on it and a screen of hundreds of painted discs hanging over them, before it a long dark table; old dark tables, brass lamps, carpets, dishes and candles among the clothes.
import sys, math
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from garments import store as G
ROOM = G.room('anthropologie', 18.0, h=3.80, seed=1070, way=3.0, at=5.6, x0=-19.485)
LOOKS = [dict(id='house', wood='#6b4a30', metal='#3a2f26', tile='#d9c9ae', seat='#efe6d6', cloth='#b9643f', stock='women', nameInk='#f3e6cf', nameBack='#5a3a26')]


def build(K):
    dark = K.mat('wood_floor_worn', tint='#8a6344', slot='wood'); S = G.Shop(K, wall=K.paint('#f0e6d4', 0.86, slot='wall'), wall2=K.paint('#1f5f94', 0.8, slot='wall2'), floor=K.mat('wood_floor', tint='#e6cba0', rough=0.5, slot='floor'), wood=dark, panel=K.mat('wood_oak', tint='#7a5638', slot='panel'), metal=K.paint('#3a2f26', 0.4, 0.7, slot='metal'), stone=K.paint('#d9c9ae', 0.7, slot='tile'), cloth=K.mat('velvet', tint='#b9643f', slot='cloth'), skirt=dark)
    Q = G.OF['anthropologie']; m, d, h = S.m, S.d, S.h; T = S.T; clay = K.mat('plaster_lime', tint='#c9704a'); S.shell(Q, hall=70, walls={2: m['wall2']}); G.lid(S); x0, x1 = -19.485, 8.995; r = S.r
    # right wall and back wall: old boards with rods and shelves; blue from x = -4 to 4 with the screen of discs
    G.rods(S.right(1.6, 6.2, x1), 'A', ['rr', 'r:dresses', 's:knit', 'rr'], deep=0.36, over=2.2); G.niches(S.right(8.6, 14.4, x1), 'B', ['x', 'rr', 'm', 'r:coats'], deep=0.52, high=2.5, fin=0.10, head=0.10, back=clay, skin=dark, foot=dark, k=2900); G.rods(S.rear(-4.6, 3.6, d), 'C', ['r:dresses', 'rr', 'rr', 'rr', 'rr', 'r:dresses'], deep=0.36, over=0); G.niches(S.rear(-12.6, -5.0, d), 'E', ['x', 's:knit', 'rr', 'r:coats', 'rr'], deep=0.52, high=2.5, fin=0.10, head=0.10, back=clay, skin=dark, foot=dark, k=2900)
    ink = [K.paint(c, 0.6) for c in ('#d8b04a', '#c4502e', '#e9dcc0', '#3f7f7a', '#8f2f3a', '#e59a5a', '#5f86a8')]
    wy = 6.5; T.box('blue', 2.5, wy, 0, x1, wy + 0.16, h, m['wall2'], 0.004); K.block(2.5, wy, x1, wy + 0.16, h); G.rods(S.run(2.6, wy, x1 - 0.5, wy), 'G', ['r:dresses', 'rr', 'rr', 'r:dresses', 'rr'], deep=0.36, over=0); G.rods(S.run(x1 - 0.5, wy + 0.16, 2.6, wy + 0.16), 'J', ['rr', 's:knit', 'rr', 'r:coats'], deep=0.36, over=2.2)
    for i in range(27):      # discs on threads, five rows of them
        for j in range(5): x = 2.75 + i * 0.235 + 0.11 * (j % 2); z = 2.42 + j * 0.235; q = 0.105; V = [(x + q * math.cos(math.tau * k / 8), wy - 0.46 - 0.02 * (i % 2), z + q * math.sin(math.tau * k / 8)) for k in range(8)]; K.add('disc', V, [tuple(range(8))], ink[(i * 3 + j * 5 + (i * j) % 4) % 7])
    for x, y in ((-6.4, 5.8), (1.8, 6.6), (-13.6, 8.2)): T.turn('column', [[0.30, 0.0], [0.30, h]], x, y, 0, m['wall'], 24); T.turn('foot', [[0.36, 0.0], [0.36, 0.34], [0.32, 0.37], [0.30, 0.37]], x, y, 0, dark, 24); K.block(x - 0.33, y - 0.33, x + 0.33, y + 0.33, h)
    # a wall of boards that stands free and parts the clothes from the things for the home
    T.box('boards', -10.6, 9.4, 0, -10.44, 14.6, 2.7, dark, 0.004, 2); K.block(-10.62, 9.4, -10.42, 14.6, 2.7); G.rods(S.run(-10.44, 9.6, -10.44, 14.4), 'F', ['rr', 'r:dresses', 'rr', 'rr'], deep=0.34, over=2.1); R = S.run(-10.6, 14.4, -10.6, 9.6)
    for z in (0.5, 0.95, 1.40, 1.85, 2.3): R.box('board', 0.1, 0, z - 0.03, R.L - 0.1, 0.32, z, dark, 0.003, 0); [R.shelf('H%d' % i, 0.15 + i * 1.5, 0.15 + (i + 1) * 1.5, 0.31, z + 0.001, 0.29, 0.40, of='thing', lot='home', shade=0.4) for i in range(3)]
    [R.rack('H%d' % i, 0.9 + i * 1.5, 0.36, 1.3, 1.5, 'shelf') for i in range(3)]
    # tables, each another one; rails of brass; carpets under them
    for x, y, q, s in ((5.5, 4.2, 0, 1.25), (-2.6, 10.4, 90, 1.2), (-15.2, 13.2, 0, 1.2)): K.put(('rug_persian', 'rug_kilim', 'rug_blue')[int(abs(x)) % 3], x, y, 0.002, q, s=s, solid=False)
    [G.table(S, 'M%d' % i, x, y, q, k, lot=lot, of=of) for i, (x, y, q, k, lot, of) in enumerate(((5.5, 4.2, 0, 'table', 'red', 'fold'), (-2.4, 4.6, 0, 'round', 'home', 'thing'), (-2.6, 10.4, 90, 'table', 'knit', 'fold'), (4.4, 9.8, 0, 'round', 'bags', 'bags'), (-15.2, 13.2, 0, 'table', 'home', 'thing'), (-15.6, 9.6, 0, 'round', 'home', 'thing')))]
    [G.rail(S, 'R%d' % i, x, y, q, lot=lot) for i, (x, y, q, lot) in enumerate(((0.8, 3.6, 90, 'dresses'), (6.6, 10.4, 90, 'tops'), (1.4, 9.8, 90, 'dresses'), (-0.2, 13.0, 90, 'tops'), (3.6, 12.6, 0, 'tops'), (-5.8, 9.6, 90, 'dresses'), (-7.6, 7.6, 0, 'tops'), (-8.2, 12.4, 90, 'tops')))]; G.dolls(S, 'D', [(3.4, 2.9, 0.02, 186), (7.5, 2.7, 0.02, 172), (-4.6, 8.0, 0.02, 200), (-3.8, 3.2, 0.02, 170)])
    K.put('chair_velvet', 5.9, 11.6, 0, 250); K.put('plant_olive', 7.9, 15.2, 0, 40, s=1.3); K.put('plant_palm', -17.8, 15.6, 0, 40, s=1.3); K.put('vase_pampas', -2.4, 4.6, 0.76, 0, solid=False)
    # tills to the right of the blue wall, fitting rooms at the back on the right
    G.desk(S, -16.8, -13.4, 15.6, style='panel', back=d, name=1.9, z=2.7, shelves=(1.3, 1.8)); y0 = G.cabins(S, 4.2, x1, 4, deep=1.8, wall=m['wall'], head=dark, k=2950); K.wall([(4.2, y0), (4.2, d)])
    for x, y, n in ((5.5, 4.2, 'chandelier_globes'), (-2.6, 10.4, 'chandelier_arms'), (-15.2, 13.2, 'chandelier_globes')): K.put(n, x, y, h, 0, solid=False); K.lamp('bulb', x, y, h - 0.9, lm=1900, k=2700, r=0.08)
    G.ceil_cans(S, (-17.6, -14.6, -11.8, -8.6, -5.4, -2.2, 1.0, 4.2, 7.4), (4.6, 7.4, 10.2, 13.0, 15.6), lm=1150, k=2950, sheet=False); [G.can(S, x, 1.7, h, lm=1150, k=2950) for x in (-7.4, -4.4, -1.2, 2.0, 5.2, 7.8)]
    G.paths(S, looks=[(7.6, 4.6, 90), (0.0, 16.2, 0), (-12.0, 12.0, 90), (4.4, 5.6, 0)])
    G.finish(S)
