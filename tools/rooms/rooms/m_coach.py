# COACH, level 1, on the corner of the center court, after photographs: a black steel front with lit lanterns of milky glass over the panes; behind it a warm room that stands at a slant: black open shelves nearly to the ceiling, full of bags, each
# board lit; a floor of small brown and cream tiles, a long black table of bags in the middle, counters of dark leather, a tall screen at the back.
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from garments import store as G
ROOM = G.room('coach', 20.0, h=3.80, seed=155, way=2.4, at=0.25, x0=-12.6)
LOOKS = [dict(id='house', wood='#2a2320', metal='#141415', tile='#3a2a22', seat='#c9b79c', cloth='#5b3320', stock='women', nameInk='#f3ead9', nameBack='#1a1716')]


def build(K):
    S = G.Shop(K, wall=K.paint('#e9dfcd', 0.85, slot='wall'), wall2=K.paint('#e2d3ba', 0.85, slot='wall2'), ceil=K.paint('#efe8db', 0.9, slot='ceiling'), floor=K.mat('tile_hex', tint='#a28a72', slot='floor'), wood=K.paint('#1f1c1b', 0.4, slot='wood'), panel=K.mat('leather', tint='#6b3a24', slot='panel'), metal=K.paint('#141415', 0.35, 0.7, slot='metal'), stone=K.mat('leather', tint='#5b3320', slot='tile'), cloth=K.mat('velvet', tint='#5b3320', slot='cloth'), skirt=K.paint('#1f1c1b', 0.5))
    m, h = S.m, S.h; Q = G.OF['coach']; T = S.T; S.shell(Q, hall=70); G.lid(S); warm = K.paint('#d9bd92', 0.8); zs = (0.46, 0.88, 1.30, 1.72, 2.14, 2.56)
    # sides 2 and 3 to the right, 5 at the back, 6 to the left (counted along the outline)
    S.shelves(S.side(2, 0.5, 7.9), 'A', zs, 6, back=warm, lm=145, k=2800); S.shelves(S.side(3, 0.5, -0.9), 'B', zs, 4, back=warm, lm=145, k=2800); S.shelves(S.side(5, 1.0, 5.9), 'C', zs, 4, back=warm, lm=145, k=2800); S.shelves(S.side(5, 11.0, -0.8), 'E', zs, 4, back=warm, lm=145, k=2800); S.shelves(S.side(6, 1.3, 6.1), 'F', zs, 4, back=warm, lm=145, k=2800); G.frames(S.side(6, 6.4, 10.4), 'G', ['r:coats', 'rr:clothes', 'm'], deep=0.46, high=2.4)
    # the back in the middle: a tall screen, the counter before it
    R = S.side(5, 6.2, 10.7); R.box('panel', 0, 0, 0, R.L, 0.10, h, m['panel'], 0.004); R.A.pic('screen', R.L / 2, 2.1, 1.2, 2.5, -0.112, glow=2); R.A.pic('name', 0.95, 2.6, 1.3, 0.28, -0.112); R.lamp(R.L / 2, 0.2, 2.1, (R.L / 2, 3, 1.2), lm=900, k=5200, w=1.1, d=2.4)
    B = G.Run(S, R.A.at(0, -1.45, 180), R.L); c0, c1, z = 0.6, 3.9, 0.95; B.box('counter', c0, 0, 0.06, c1, 0.62, z - 0.03, m['stone'], 0.006); B.box('top', c0 - 0.02, -0.02, z - 0.03, c1 + 0.02, 0.64, z, m['wood'], 0.003); B.slim('foot', c0 + 0.03, 0.03, 0, c1 - 0.03, 0.59, 0.06, m['black']); K.wall([tuple(B.A.xy(c0, 0)), tuple(B.A.xy(c1, 0)), tuple(B.A.xy(c1, -0.62)), tuple(B.A.xy(c0, -0.62)), tuple(B.A.xy(c0, 0))], z1=z)
    B.put('till_shop', 2.9, 0.30, z, 180); B.put('card_reader', 2.4, 0.46, z, 0); B.put('bag_paper', 1.0, 0.30, z, 10); p = B.A.xy(2.5, -1.12); K.mark('order', *p, z, B.A.deg(0), at=B.A.xy(2.5, -0.4)); K.mark('stand', *B.A.xy(2.7, 0.45), 0, B.A.deg(180), role='clerk', counter=z); K.mark('stand', *B.A.xy(1.5, 0.45), 0, B.A.deg(180), role='clerk', counter=z)
    # the middle: long tables on slender legs, a board below, bags in two rows; leather stools, mannequins with a coat and a bag
    turn = R.A.deg(0) % 360
    [G.table(S, 'M%d' % i, x, y, 0, k, of='bags', under=False) for i, (x, y, k) in enumerate(((-3.2, 6.2, 'table'), (-6.4, 8.6, 'round'), (-1.6, 9.6, 'round'), (1.6, 13.0, 'table')))]; [G.dolls(S, 'D%d' % i, [(x, y, 0.02, q)]) for i, (x, y, q) in enumerate(((2.2, 2.2, 176), (-3.4, 2.0, 170), (3.4, 14.2, 120)))]
    K.put('rug_kilim', 0.0, 2.9, 0.002, 0, s=1.2, solid=False); G.big_table(S, 'M9', 0.0, 2.75, wide=2.6, deep=0.95, of='bags', baskets=0, leg=0.05)
    K.put('ottoman_leather', -4.6, 8.0, 0, 20); K.put('mirror_full', -8.7, 7.2, 0, 125); K.mark('mirror', -8.55, 7.1, 1.1, 125, w=0.6, hh=1.7)
    for (x0, y0), (x1, y1), n, aims in (((-2.4, 1.6), (-8.6, 9.6), 8, 'l'), ((2.6, 2.6), (-1.0, 7.6), 6, 'r'), ((-0.6, 8.6), (4.2, 12.0), 5, 's'), ((-8.4, 10.4), (-0.6, 16.0), 8, 'b')):
        mid = lambda t: (x0 + (x1 - x0) * t, y0 + (y1 - y0) * t); nx, ny = (y1 - y0), -(x1 - x0); L = (nx * nx + ny * ny) ** 0.5; q = dict(l=-2.2, r=2.0, s=2.0, b=-2.2)[aims]; G.track(S, (x0, y0), (x1, y1), [((mid((i + 0.5) / n)[0] + nx / L * q, mid((i + 0.5) / n)[1] + ny / L * q, 1.2) if i % 3 else (*mid((i + 0.5) / n), 0.8)) for i in range(n)], lm=1950, k=3050)
    G.paths(S, looks=[(2.0, 4.4, 60), (-6.6, 5.2, 235), (0.8, 10.2, 145), (-7.6, 10.6, 325)])
    G.finish(S)
