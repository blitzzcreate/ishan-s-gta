# H&M, level 1, after photographs: white all over. A white front of large panes, a pale stone floor, a white ceiling with long black tracks, white walls full of black rails; dense racks everywhere, a pale wooden table of jeans, white mannequins.
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from garments import store as G
ROOM = G.room('h_m', 19.0, h=3.80, seed=1120, way=4.4, x0=-10.0, x1=10.0)
LOOKS = [dict(id='house', wood='#e6d3b4', metal='#1a1b1c', tile='#f1efea', seat='#f3f1ec', cloth='#e9e4da', stock='women', nameInk='#d1121f', nameBack='#ffffff')]


def build(K):
    white = K.paint('#f5f4f0', 0.7); S = G.Shop(K, wall=K.paint('#f5f4f0', 0.86, slot='wall'), wall2=K.paint('#f1efea', 0.86, slot='wall2'), floor=G.ground(K, '#ded8cc', 0.5), wood=K.mat('wood_oak', tint='#e6d3b4', slot='wood'), panel=K.paint('#ece9e2', 0.7, slot='panel'), metal=K.paint('#1a1b1c', 0.4, 0.6, slot='metal'), stone=K.paint('#f1efea', 0.6, slot='tile'), cloth=K.mat('canvas', tint='#e9e4da', slot='cloth'))
    m, w, d, h = S.m, S.w, S.d, S.h; T = S.T; S.shell(G.OF['h_m'], hall=85); G.lid(S)
    G.rods(S.left(1.4, 14.4), 'A', ['rr:women', 'rr:women', 'r:long', 'rr:women', 'rr:women', 'm', 'rr:women', 'r:long', 'rr:women', 'rr:women'], deep=0.34, over=0); G.rods(S.right(1.4, 14.4), 'B', ['rr:men', 'rr:men', 'rr:men', 'm', 'rr:men', 'r:legs', 'rr:men', 'rr:men', 'r:legs', 'rr:men'], deep=0.34, over=0)
    for s in (-1, 1): G.posters(S.left(1.4, 14.4) if s < 0 else S.right(1.4, 14.4), ('art1', None, None, 'art2', None, 'art3'), 2.45, 3.45, white, gap=0.5)
    n = 0
    for y, L in ((3.4, ((-6.0, 'four', 'women'), (-3.4, 'rail', 'women'), (3.4, 'rail', 'men'), (6.0, 'four', 'men'))), (5.8, ((-6.0, 'rail', 'long'), (-2.6, 'table', 'jeans'), (2.6, 'table', 'knit'), (6.0, 'rail', 'men'))), (8.2, ((-6.0, 'four', 'women'), (-3.0, 'four', 'women'), (0.0, 'ring', 'sale'), (3.0, 'four', 'men'), (6.0, 'rail', 'legs'))), (10.7, ((-6.0, 'rail', 'women'), (-2.8, 'rail', 'women'), (0.0, 'table', 'tee'), (2.8, 'rail', 'men'), (6.0, 'four', 'men'))), (13.0, ((-6.0, 'four', 'women'), (-3.0, 'rail', 'long'), (3.0, 'table', 'jeans'), (6.0, 'rail', 'legs')))):
        for x, k, lot in L: n += 1; (G.four(S, 'F%d' % n, x, y, 45, lot=lot) if k == 'four' else G.ring(S, 'O%d' % n, x, y, lot=lot) if k == 'ring' else G.rail(S, 'R%d' % n, x, y, 90, lot=lot) if k == 'rail' else G.table(S, 'M%d' % n, x, y, 0, 'table', lot=lot))
    G.dolls(S, 'D', [(-1.1, 2.5, 0.22, 176), (-0.35, 2.75, 0.22, 182), (0.4, 2.5, 0.22, 190)], dais=(-1.65, 2.0, 0.95, 3.2, 0.22), mat=white); G.dolls(S, 'E', [(0.0, 13.2, 0.02, 180), (-4.6, 6.9, 0.02, 200), (4.5, 6.9, 0.02, 160)])
    G.desk(S, -3.2, 3.2, 15.6, style='stone', back=17.2, name=1.5, z=2.7); T.box('screen', -3.8, 17.2, 0, 3.8, 17.32, h, m['wall2'], 0.004); K.wall([(-3.8, 17.26), (3.8, 17.26)])
    for a, b in ((-w, -3.9), (3.9, w)): G.cabins(S, a, b, 4, deep=1.7, wall=white, head=white, k=3700)
    for x in (-7.6, -4.6, -1.2, 1.2, 4.6, 7.6): [G.track(S, (x, y0), (x, y0 + 6.2), [((x + (0.9, -0.9)[(i + (x > 0)) % 2]) if abs(x) < 7 else (w - 0.3) * (1 if x > 0 else -1), y0 + 6.2 * (i + 0.5) / 5, 1.1) for i in range(5)], lm=2300, k=3900, deg=46) for y0 in (1.2, 8.2)]
    G.paths(S, looks=[(-7.8, 4.0, 270), (7.8, 6.2, 90), (-4.4, 10.6, 90), (4.5, 12.4, 270)])
    G.finish(S)
