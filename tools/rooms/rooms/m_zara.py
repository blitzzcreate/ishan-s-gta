# ZARA, level 2, after photographs: a white front with deep windows and tall doors of black steel between them. Behind it one large dim hall: a floor of dark gray polished tiles, a black ceiling with rows of small lamps that throw pools of warm light,
# long straight lines of black rails with coats and dresses, mannequins at the head of every line; around it all black niches lit from above.
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from garments import store as G
ROOM = G.room('zara', 23.0, h=3.80, seed=2120, way=5.6, x1=14.4)
LOOKS = [dict(id='house', wood='#2a2a2b', metal='#141415', tile='#3b3a39', seat='#e9e6e0', cloth='#2c2b2a', stock='women', nameInk='#1b1b1c', nameBack='#e9e6e0')]


def build(K):
    S = G.Shop(K, wall=K.paint('#cbc8c2', 0.85, slot='wall'), wall2=K.paint('#bdb9b2', 0.85, slot='wall2'), ceil=K.paint('#1f1e1d', 0.95, slot='ceiling'), floor=G.ground(K, '#5d5a57', 0.32), wood=K.paint('#2a2a2b', 0.5, slot='wood'), panel=K.paint('#232324', 0.5, slot='panel'), metal=K.paint('#141415', 0.35, 0.6, slot='metal'), stone=K.mat('marble_dark', slot='tile'), cloth=K.mat('velvet', tint='#2c2b2a', slot='cloth'), skirt=K.paint('#2a2a2b', 0.6))
    m, d, h = S.m, S.d, S.h; T = S.T; Q = G.OF['zara']; x0, x1 = min(p[0] for p in Q['P']), max(p[0] for p in Q['P']); S.shell(Q, hall=60, tone=3600); G.lid(S); G.joints(S, 0.9, 0.9, K.paint('#3f3d3b', 0.7), x0, 0, x1)
    G.niches(S.left(1.6, 18.2, x0), 'A', ['r', 'rr', 'm', 'r:long', 'rr', 'r', 'rr', 'r:long', 'm', 'rr'], deep=0.62, high=2.62, fin=0.05, back=m['wall2'], skin=m['panel'], k=3100, glow=1.25); G.niches(S.right(0.3, 18.6, x1), 'B', ['rr', 'r', 'rr', 'r:long', 'rr', 'm', 'rr', 'r', 'r:long', 'rr'], deep=0.62, high=2.62, fin=0.05, back=m['wall2'], skin=m['panel'], k=3100, glow=1.25)
    # lines of rails, a table of folded knitwear between, a mannequin or two at the head of each
    n = 0
    for x, L in ((-6.2, ('coats', 'women', 'knit', 'women', 'shoes')), (-2.2, (None, 'coats', 'women', 'women', 'men')), (2.2, (None, 'women', 'knit', 'men', 'men')), (6.2, ('women', 'women', 'men', 'shoes', 'men')), (10.6, ('men', 'coats', 'men', 'knit', 'men'))):
        for i, lot in enumerate(L):
            y = 3.9 + i * 2.9; n += 1
            if not lot: continue
            if lot in ('knit', 'shoes'): G.table(S, 'M%d' % n, x, y, 90, 'low' if lot == 'shoes' else 'table', of='shoes' if lot == 'shoes' else 'fold', lot=lot)
            else: G.rail(S, 'R%d' % n, x - 0.62, y, 90, lot=lot); G.rail(S, 'Q%d' % n, x + 0.62, y + 0.2, 90, lot=lot)
    for i, (x, y, L) in enumerate(((-0.2, 2.6, ((-0.55, 0, 176), (0.2, -0.15, 190), (0.95, 0.1, 172))), (-2.6, 3.6, ((-0.3, 0, 170), (0.45, 0.1, 186))), (2.7, 3.8, ((-0.3, 0, 180), (0.45, 0.1, 196))), (-4.2, 9.6, ((0, 0, 150),)), (4.2, 10.4, ((0, 0, 205),)), (8.4, 2.6, ((0, 0, 190),)))): G.dolls(S, 'D%d' % i, [(x + a, y + b, 0.02, q) for a, b, q in L])
    # the back: tills behind a long counter of dark stone, fitting rooms on both sides
    T.box('screen', -3.4, 21.0, 0, 7.4, 21.16, h, m['panel'], 0.004); K.wall([(-3.4, 21.08), (7.4, 21.08)]); G.desk(S, -1.4, 5.4, 19.3, style='stone', back=21.0, name=2.4, z=2.7)
    for a, b in ((x0, -3.5), (7.5, x1)): y0 = G.cabins(S, a, b, 5, deep=1.9, wall=m['wall'], head=m['panel'], k=3300)
    G.ceil_cans(S, (-8.2, -4.2, 0.0, 4.2, 8.4, 12.6), [1.8 + 2.9 * i for i in range(7)], lm=1500, k=3100, sheet=False); [G.can(S, x + q, 3.9 + i * 2.9 + 0.8, h, to=(x, 3.9 + i * 2.9, 1.0), lm=1900, k=3050, deg=40) for x in (-6.2, -2.2, 2.2, 6.2, 10.6) for i in range(5) for q in (-1.3, 1.3)]
    G.paths(S, looks=[(-8.0, 4.4, 270), (-4.2, 7.0, 90), (4.2, 8.6, 90), (12.8, 12.0, 90), (-8.0, 13.4, 270)])
    G.finish(S)
