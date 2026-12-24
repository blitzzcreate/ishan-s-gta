# lululemon, level 2, after photographs: a long front of terracotta bricks with round corners; behind it a warm white room with white columns, a floor of light stone, a white ceiling with small lamps, slender rails all along the walls, round tables
# of pale wood, large plants in terracotta pots and a blue screen far at the back.
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from garments import store as G
ROOM = G.room('lululemon', 21.0, h=3.95, seed=208, way=5.4, at=3.6)
LOOKS = [dict(id='house', wood='#e3cfae', metal='#d9d4c9', tile='#efe9de', seat='#f1ede4', cloth='#d6c7b2', stock='sport', nameInk='#ffffff', nameBack='#c8202c')]


def build(K):
    S = G.Shop(K, wall=K.paint('#f4e9d7', 0.86, slot='wall'), wall2=K.paint('#f1e4cf', 0.86, slot='wall2'), ceil=K.paint('#f6eee0', 0.9, slot='ceiling'), floor=K.mat('terrazzo', tint='#f0e6d6', rough=0.75, slot='floor'), wood=K.mat('wood_oak', tint='#e3cfae', slot='wood'), panel=K.paint('#efe6d6', 0.7, slot='panel'), metal=K.paint('#d9d4c9', 0.4, 0.6, slot='metal'), stone=K.paint('#efe9de', 0.7, slot='tile'), cloth=K.mat('linen', tint='#d6c7b2', slot='cloth'))
    m, w, d, h = S.m, S.w, S.d, S.h; T = S.T; S.shell(G.OF['lululemon'], hall=80)
    # slender rails on the walls, two high, with a board of pale wood over them; now and then a lit niche of folded tights
    G.frames(S.left(1.4, 7.7), 'A', ['rr', 'rr:legs', 'rr', 'f', 'rr:legs'], deep=0.44, high=2.30); G.niches(S.left(7.9, 10.6), 'N', ['s:tights', 's:tights'], deep=0.42, high=2.62, fin=0.08, k=3100); G.frames(S.left(10.8, 17.1), 'C', ['rr', 'rr:legs', 'f', 'rr', 'rr:legs'], deep=0.44, high=2.30)
    G.frames(S.right(1.4, 7.7), 'B', ['rr', 'f', 'rr:legs', 'rr', 'rr'], deep=0.44, high=2.30); G.niches(S.right(7.9, 10.6), 'O', ['s:tights', 's:tights'], deep=0.42, high=2.62, fin=0.08, k=3100); G.frames(S.right(10.8, 17.1), 'E', ['rr:legs', 'rr', 'f', 'rr:legs', 'rr'], deep=0.44, high=2.30)
    for x, y in ((-3.9, 6.6), (3.9, 6.6), (-3.9, 13.4), (3.9, 13.4)): T.turn('column', [[0.31, 0.0], [0.31, h]], x, y, 0, m['wall'], 28); T.turn('base', [[0.33, 0.0], [0.33, 0.10], [0.31, 0.105]], x, y, 0, m['stone'], 28); K.block(x - 0.3, y - 0.3, x + 0.3, y + 0.3, h)
    # the middle: round tables of folded tops, rails of jackets, mannequins on low round plinths among large plants
    [G.table(S, 'M%d' % i, x, y, 0, 'round', lot=lot) for i, (x, y, lot) in enumerate(((4.6, 2.5, 'tights'), (6.3, 2.9, 'tops'), (-0.4, 5.4, 'tops'), (6.0, 9.4, 'tights'), (-6.0, 9.4, 'tights'), (0.0, 11.6, 'tops'), (-6.0, 15.4, 'tops'), (6.0, 15.4, 'tops')))]
    [G.rail(S, 'R%d' % i, x, y, 90, lot=lot) for i, (x, y, lot) in enumerate(((-5.4, 3.6, 'jackets'), (6.3, 4.4, 'jackets'), (-1.5, 8.6, 'jackets'), (1.5, 8.6, 'tops2'), (-5.6, 12.4, 'jackets'), (5.6, 12.4, 'tops2'), (0.0, 14.6, 'jackets')))]
    for i, (x, y, L) in enumerate(((0.9, 2.7, ((-0.35, 0.05, 170), (0.40, -0.1, 192))), (-3.0, 10.2, ((0.0, 0.0, 150),)), (3.0, 10.2, ((0.0, 0.0, 205),)))): r = 0.85 if len(L) > 1 else 0.5; T.turn('plinth', [[0.0, 0.0], [r, 0.0], [r, 0.16], [r - 0.01, 0.17], [0.0, 0.17]], x, y, 0, m['stone'], 32); K.block(x - r * 0.8, y - r * 0.8, x + r * 0.8, y + r * 0.8, 0.17); G.dolls(S, 'D%d' % i, [(x + a, y + b, 0.17, q) for a, b, q in L])
    clay = K.paint('#b5623f', 0.8)
    for x, y, n, s in ((2.5, 1.75, 'plant_ficus', 1.05), (3.1, 2.15, 'plant_olive', 1.0), (-2.7, 3.3, 'plant_rubber', 0.9), (4.6, 7.3, 'plant_ficus', 1.0), (-4.7, 14.2, 'plant_strelitzia', 0.95)): G.tree(S, x, y, n, s, clay)
    # the back: the screen over the tills, fitting rooms on both sides
    T.box('wall', -3.2, 18.6, 0, 3.2, 18.74, h, m['wall2'], 0.004); K.wall([(-3.2, 18.67), (3.2, 18.67)]); T.pic('screen', 0, 2.75, 3.4, 1.7, 18.6 - 0.02, glow=2); K.lamp('panel', 0, 18.45, 2.75, lm=1200, k=8000, w=3.3, d=1.6, aim=(0, 10, 1.5)); G.desk(S, -2.4, 2.4, 16.9, style='laths')
    for a, b in ((-w, -3.3), (3.3, w)): y0 = G.cabins(S, a, b, 4, deep=1.9, wall=m['wall'], head=m['wall2'], k=3200)
    G.ceil_cans(S, [w * u for u in (-0.86, -0.5, 0.0, 0.5, 0.86)], [1.4 + 2.3 * i for i in range(8)], lm=1350, k=3100); [G.band(S, x, 1.8, x, 16.6, h, 6500, k=3150, wide=0.06) for x in (-w * 0.30, w * 0.30)]
    G.paths(S, looks=[(-7.2, 4.0, 270), (7.2, 5.4, 90), (-1.5, 6.6, 180), (1.6, 12.0, 270)])
    G.finish(S)
