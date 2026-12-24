# Abercrombie & Fitch, level 2, after photographs: oak laths and white plaster outside, with two entrances; inside as light as a house by the sea: walls of oak and white, black slender rails, framed pictures high on the walls, tables of oak with
# folded jeans, a rug and chairs in the middle, large green plants.
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from garments import store as G
ROOM = G.room('abercrombie_fitch', 19.0, h=3.80, seed=240, way=2.4, at=-3.9)
LOOKS = [dict(id='house', wood='#c99e68', metal='#1b1b1c', tile='#e9e2d4', seat='#e9e2d6', cloth='#cbb89a', stock='basics', nameInk='#ffffff', nameBack='#1d2430')]


def build(K):
    oak = K.mat('wood_oak', tint='#cfa36e', slot='wood'); S = G.Shop(K, wall=K.paint('#f3eee4', 0.86, slot='wall'), wall2=K.paint('#ece4d6', 0.86, slot='wall2'), floor=K.mat('wood_floor', tint='#d9b88a', rough=0.5, slot='floor'), wood=oak, panel=K.mat('wood_slats', tint='#cfa36e', size=1.6), metal=K.paint('#1b1b1c', 0.4, 0.6, slot='metal'), stone=K.paint('#e9e2d4', 0.7, slot='tile'), cloth=K.mat('linen', tint='#cbb89a', slot='cloth'))
    m, w, d, h = S.m, S.w, S.d, S.h; T = S.T; S.shell(G.OF['abercrombie_fitch'], hall=78)
    G.lid(S, z=h); [T.box('beam', -w, y - 0.09, h - 0.22, w, y + 0.09, h, oak, 0.006, 0) for y in (2.4, 5.2, 8.0, 10.8, 13.6)]
    # the walls: oak niches and white stretches with black rails by turns, pictures over them
    G.niches(S.left(1.5, 5.4), 'A', ['s:jeans', 'rr', 's:knit'], deep=0.50, high=2.5, fin=0.06, head=0.08, skin=oak, foot=oak, k=3100); G.rods(S.left(5.6, 9.4), 'B', ['rr', 'rr:legs', 'rr'], deep=0.34, over=2.2); G.niches(S.left(9.6, 14.6), 'C', ['s:jeans', 's:jeans', 'rr', 's:knit'], deep=0.50, high=2.5, fin=0.06, head=0.08, skin=oak, foot=oak, k=3100)
    G.rods(S.right(1.5, 5.4), 'E', ['rr:women', 'r:dresses', 'rr:women'], deep=0.34, over=2.2); G.niches(S.right(5.6, 10.6), 'F', ['s:jeans', 'rr:women', 's:tee', 'm'], deep=0.50, high=2.5, fin=0.06, head=0.08, skin=oak, foot=oak, k=3100); G.rods(S.right(10.8, 14.6), 'G', ['rr:women', 'r:dresses', 'rr:women'], deep=0.34, over=2.2)
    for R, L in ((S.left(5.6, 9.4), ('art1', 'art2', 'art3')), (S.right(1.5, 5.4), ('art4', 'art1', 'art5')), (S.right(10.8, 14.6), ('art2', 'art3', 'art4'))): G.posters(R, L, 2.52, 3.35, m['metal'], gap=0.35)
    # the middle: oak tables, rails, a place to sit
    [G.table(S, 'M%d' % i, x, y, 0, k, lot=lot) for i, (x, y, k, lot) in enumerate(((-3.5, 5.0, 'round', 'tee'), (3.6, 3.0, 'table', 'jeans'), (0.0, 6.2, 'table', 'knit'), (-3.8, 10.4, 'table', 'jeans'), (3.8, 11.8, 'table', 'tee'), (0.0, 12.6, 'round', 'knit')))]
    [G.rail(S, 'R%d' % i, x, y, 90, lot=lot) for i, (x, y, lot) in enumerate(((0.4, 3.4, 'tops'), (-5.2, 6.9, 'tops'), (5.4, 6.6, 'women'), (-1.8, 8.8, 'tops'), (5.6, 9.2, 'women'), (-5.4, 12.6, 'tops')))]
    K.put('rug_wool', 1.8, 9.2, 0.002, 90, s=1.0, solid=False); [(K.put('armchair_leather', x, y, 0, q), K.mark('seat', x, y, 0.42, q, sort='chair', at=[round(x + (0.55 if q == 60 else -0.55), 2), round(y + 0.75, 2)])) for x, y, q in ((0.75, 8.8, 60), (3.05, 8.8, 300))]; K.put('side_table_wood', 1.9, 8.6, 0, 0)
    for x, y, n in ((-6.2, 2.0, 'plant_ficus'), (6.0, 2.2, 'plant_ficus'), (-4.9, 2.5, 'plant_ficus'), (-2.0, 2.3, 'plant_ficus'), (0.6, 2.4, 'plant_olive'), (-1.6, 5.2, 'plant_olive'), (2.6, 13.8, 'plant_ficus')): G.tree(S, x, y, n, 1.2, m['stone'])
    G.dolls(S, 'D', [(2.9, 5.6, 0.02, 190), (3.7, 5.75, 0.02, 176), (-3.9, 2.5, 0.02, 176), (-3.1, 2.65, 0.02, 190)])
    # the back: the till before laths of oak, fitting rooms on both sides
    T.box('laths', -3.0, 16.6, 0, 3.0, 16.74, h, m['panel'], 0.003, 2); K.wall([(-3.0, 16.67), (3.0, 16.67)]); G.desk(S, -2.2, 2.2, 14.9, style='panel', back=16.6, name=2.3, z=2.75)
    for a, b in ((-w, -3.1), (3.1, w)): G.cabins(S, a, b, 4, deep=1.8, wall=m['wall'], head=oak, k=3100)
    G.ceil_cans(S, [w * u for u in (-0.84, -0.42, 0.0, 0.42, 0.84)], (1.2, 3.8, 6.6, 9.4, 12.2, 15.2), lm=1500, k=3150, sheet=False); [K.put('pendant_rattan', x, y, h, 0, solid=False) for x, y in ((1.9, 9.2),)]; K.lamp('bulb', 1.9, 9.2, 2.3, lm=900, k=2700, r=0.05)
    G.paths(S, looks=[(-7.2, 3.6, 270), (7.2, 7.6, 90), (-7.2, 11.4, 270), (1.2, 5.2, 0)])
    G.finish(S)
