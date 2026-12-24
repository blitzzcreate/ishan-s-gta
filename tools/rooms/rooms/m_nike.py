# Nike, level 1, after photographs: a wide black frame of glass; behind it one large hall under a black open ceiling full of small lamps. A pale concrete floor, tall gray panels along both walls with rails before them, in the middle of the way
# in a portal with a large screen and mannequins on a round stage, then steel tables and plinths; the wall at the back is all shoes.
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from garments import store as G
ROOM = G.room('nike', 21.0, h=4.30, seed=116, way=4.6)
LOOKS = [dict(id='house', wood='#c9c7c2', metal='#b9bbbd', tile='#c9c8c4', seat='#1b1b1d', cloth='#2a2b2e', stock='sport', nameInk='#ffffff', nameBack='#1b1b1d')]


def build(K):
    S = G.Shop(K, wall=K.paint('#c7c7c5', 0.8, slot='wall'), wall2=K.paint('#d9d8d4', 0.8, slot='wall2'), ceil=K.paint('#17181a', 0.95, slot='ceiling'), floor=G.ground(K, '#d3cdc3', 0.55), wood=K.paint('#c9c7c2', 0.5, slot='wood'), panel=K.paint('#dcdad5', 0.6, slot='panel'), metal=K.paint('#b9bbbd', 0.32, 1.0, slot='metal'), stone=K.paint('#c9c8c4', 0.6, slot='tile'), cloth=K.mat('velvet', tint='#2a2b2e', slot='cloth'), skirt=K.paint('#8f8f8e', 0.6))
    m, w, d, h = S.m, S.w, S.d, S.h; S.shell(G.OF['nike'], hall=70); G.ceil_open(S, duct=0.24, side=-1, joists=2.6); joint = K.paint('#8c8c8b', 0.8); dark = K.paint('#1b1b1d', 0.5)
    # tall panels, now lighter, now darker, with fine joints
    for R in (S.left(0.3, 16.6), S.right(0.3, 16.6)): n = 11; [(R.A.face('panel', a0 + 0.008, 0.12, a1 - 0.008, 3.75, -0.03, K.paint(('#bfc0c0', '#cfcfcd', '#b3b5b6', '#d6d5d2')[(i * 7 + 1) % 4], 0.75)), R.slim('joint', a1 - 0.008, 0, 0.12, a1 + 0.008, 0.026, 3.75, joint)) for i, (a0, a1) in enumerate(R.bays(n))]
    G.frames(S.left(1.5, 12.0), 'A', ['rr', 'rr:tops', 'f', 'rr', 'rr:legs', 'f:tops', 'rr', 'rr:tops'], deep=0.46, high=2.24, top=False); G.frames(S.right(1.5, 12.0), 'B', ['rr', 'f', 'rr:tops', 'rr:legs', 'rr', 'f:tops', 'rr', 'rr:tops'], deep=0.46, high=2.24, top=False)
    # the portal with the screen, mannequins before it on a round stage
    y = 4.55; T = S.T; T.box('portal', -1.75, y, 0, 1.75, y + 0.9, 3.35, m['panel'], 0.006); T.box('door', 0.55, y - 0.02, 0, 1.45, y + 0.0, 2.9, m['wall'], 0.003); T.pic('screen', -0.62, 1.55, 1.9, 2.7, y - 0.012, glow=3); K.lamp('panel', -0.62, y - 0.10, 1.55, lm=1500, k=7500, w=1.8, d=2.5, aim=(-0.62, 0, 1.0)); K.block(-1.75, y, 1.75, y + 0.9, 3.35)
    T.turn('stage', [[0.0, 0.0], [1.62, 0.0], [1.62, 0.10], [1.60, 0.115], [0.0, 0.115]], 0.1, y - 1.75, 0, m['stone'], 40); K.block(-1.35, y - 3.0, 1.55, y - 0.4, 0.115); G.dolls(S, 'D', [(0.50, y - 1.65, 0.115, 172), (1.10, y - 1.95, 0.115, 190), (-0.55, y - 1.7, 0.115, 200)]); T.box('back', -1.75, y + 0.9, 0.10, 1.75, y + 0.92, 3.2, dark, 0.002); G.niches(S.free(1.65, y + 0.93, 0, 3.3), 'P', ['rr:tops', 'rr'], deep=0.5, high=2.4, fin=0.05, head=0.08, skin=m['panel'])
    # the middle: steel tables and plinths, shoes and piles on them, racks between
    for i, (x, y1, k, of, lot) in enumerate(((-4.6, 3.2, 'block_low', 'shoes', 'shoes'), (4.6, 3.2, 'block_low', 'shoes', 'shoes'), (-4.7, 5.6, 'table', 'fold', None), (4.7, 5.6, 'table', 'fold', None), (-4.6, 10.6, 'table', 'fold', None), (4.6, 10.6, 'table', 'shoes', 'shoes'), (0.0, 11.4, 'block', 'fold', None), (0.0, 13.6, 'block_low', 'shoes', 'shoes'))): G.table(S, 'M%d' % i, x, y1, 0, k, of=of, lot=lot)
    [G.four(S, 'R%d' % i, x, y1, 45) for i, (x, y1) in enumerate(((-4.7, 7.6), (4.7, 7.6), (-2.6, 9.4), (2.6, 9.4), (-4.7, 12.9), (4.7, 12.9), (-2.6, 12.6), (2.6, 12.6)))]; G.dolls(S, 'E', [(-6.6, 3.0, 0.32, 150), (6.6, 3.0, 0.32, 210)]); [(T.box('plinth', x - 0.5, 2.6, 0, x + 0.5, 3.4, 0.32, m['stone'], 0.005), K.block(x - 0.5, 2.6, x + 0.5, 3.4, 0.32)) for x in (-6.6, 6.6)]
    # shoes, from wall to wall, and benches before them; tills to the left of it, fitting rooms to the right
    G.ledges(S.rear(-4.6, 4.6), 'S', (0.42, 0.82, 1.22, 1.62, 2.02, 2.42), wide=1.54, deep=0.27, back=m['panel'], lm=190); [G.seats(S, x, 18.6, 0, s=1.1) for x in (-2.6, 0.0, 2.6)]; K.put('foot_gauge', 1.3, 18.5, 0, 20, solid=False)
    G.desk(S, -8.9, -5.6, 17.6, style='metal', high=0.95, back=d, name=1.9, z=2.7); y0 = G.cabins(S, 5.2, w, 3, deep=1.8, wall=m['panel'], head=dark); K.wall([(5.2, y0), (5.2, d)])
    # lamps: long tracks, the outer ones turned to the walls
    for s in (-1, 1): G.washes(S, s, 1.2, 8.6, 6, z=1.5, off=2.3, lm=2000, k=4000); G.washes(S, s, 9.0, 16.4, 6, z=1.5, off=2.3, lm=2000, k=4000); [G.track(S, (s * 4.0, y0_), (s * 4.0, y1_), [(s * 4.6, y0_ + (y1_ - y0_) * (i + 0.5) / 5, 0.6) for i in range(5)], lm=1700, k=4000) for y0_, y1_ in ((1.6, 7.6), (8.6, 14.6))]
    G.track(S, (-1.6, 1.4), (1.8, 1.4), [(0.5, y - 1.65, 1.2), (1.1, y - 1.95, 1.2), (-0.55, y - 1.7, 1.2), (0.1, 2.4, 0)], lm=1900, k=4000, deg=34); [G.track(S, (x0, 17.4), (x1, 17.4), [(x0 + (x1 - x0) * (i + 0.5) / 4, d - 0.2, 1.5) for i in range(4)], lm=1900, k=4200) for x0, x1 in ((-4.4, -0.2), (0.2, 4.4))]; G.track(S, (-1.4, 9.6), (-1.4, 15.6), [(0.0, 10.2, 0.6), (0.0, 11.6, 0.6), (0.0, 13.0, 0.4), (0.0, 13.8, 0.4), (0.4, 15.6, 0)], lm=1700, k=4000)
    G.paths(S, looks=[(-7.4, 5.0, 270), (7.4, 8.0, 90), (0.6, 17.6, 0), (-3.4, 4.4, 80)])
    G.finish(S)
