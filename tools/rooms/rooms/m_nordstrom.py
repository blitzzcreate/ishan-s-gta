# Nordstrom, level 1, the first hall behind the entrance from the mall, after photographs of it: cream stone in large tiles from wall to wall, round white columns, a white ceiling with square panels of light and long coves. To the left of the way in
# rounded gray armchairs and a sofa stand on a dark carpet; behind them a row of dresses on mannequins before a white wall, over which two escalators cross. To the right hats on black blocks and the counters for cosmetics. Handbags along the left wall;
# behind the wall shoes with rows of chairs, clothes for women and for men.
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from garments import store as G
ROOM = G.room('nordstrom', 30.0, h=4.20, seed=100, way=7.0, x0=-17.31, x1=17.31)
ROOM['front'].update(glass=[-5.5, 5.5])      # (it stands behind both entrances, and the one at the end of the long north concourse is only so wide: beside it a wall of its own closes the room)
LOOKS = [dict(id='house', wood='#cda776', metal='#1c1c1e', tile='#efe8db', seat='#1b1b1c', cloth='#cdb999', stock='women', nameInk='#3a3029', nameBack='#efe8db')]
try: import beauty; LOOKS[0].update(beauty.hall_words('nordstrom'))      # (what stands on the towers of the counters)
except (ImportError, AttributeError): pass


def build(K):
    S = G.Shop(K, wall=K.paint('#efe8da', 0.86, slot='wall'), wall2=K.paint('#efe6d6', 0.86, slot='wall2'), floor=G.ground(K, '#e2d1b2', 0.40), wood=K.mat('wood_oak', tint='#cda776', slot='wood'), panel=K.paint('#d9c8ab', 0.6, slot='panel'), metal=K.paint('#1c1c1e', 0.35, 0.7, slot='metal'), stone=K.paint('#efe8db', 0.55, slot='tile'), cloth=K.mat('linen', tint='#cdb999', slot='cloth'))
    m, w, d, h = S.m, S.w, S.d, S.h; T = S.T; S.shell(G.OF['nordstrom'], hall=80); G.joints(S, 0.61, 0.61, K.paint('#c9b48f', 0.8)); dark = K.mat('carpet', tint='#5d544b'); black = K.paint('#1b1b1c', 0.35); white = K.paint('#f6f4ee', 0.6); felt = K.mat('wool', tint='#6b6259'); sand = K.mat('linen', tint='#cbbda3')
    for x, y in ((-8.6, 11.8), (1.6, 11.8), (10.9, 11.8), (-8.6, 21.6), (1.6, 21.6), (10.9, 21.6)): G.round_column(S, x, y, 0.34, white, white)
    # by the way in: tub chairs and a sofa round low white tables
    G.carpet(S, -8.4, 2.6, -2.6, 7.4, dark); G.tub(S, -7.1, 3.9, 40, felt); G.tub(S, -3.9, 3.9, 320, felt); G.tub(S, -5.5, 6.75, 180, felt, wide=2.6, name='tub_sofa')
    [T.turn('table', [[r * 0.55, 0.0], [r * 0.55, z - 0.05], [r, z - 0.045], [r, z], [0.0, z]], x, y, 0, white, 28) for x, y, r, z in ((-5.65, 4.75, 0.42, 0.36), (-5.0, 5.02, 0.24, 0.42), (-7.8, 6.3, 0.20, 0.50))]; K.block(-6.05, 4.35, -4.78, 5.2, 0.4); K.block(-7.95, 6.15, -7.65, 6.45, 0.5); K.put('vase_branch', -5.75, 4.85, 0.36, 0, solid=False); K.put('books_stack', -5.45, 4.6, 0.36, 20, solid=False)
    # a row of dresses before the white wall of the escalators, which cross behind it
    G.dolls(S, 'D', [(-10.4 + i * 1.02, 10.2 + 0.12 * (i % 2), 0.0, 180 + (i % 3 - 1) * 9) for i in range(9)]); T.box('wall', -11.4, 15.9, 0, 3.4, 16.05, h, white, 0.004); K.wall([(-11.4, 15.97), (3.4, 15.97)])
    L = G.escalator(S, -9.6, 12.9, 270, under=white); G.escalator(S, 1.6, 14.7, 90, under=white); G.hole(S, -7.9, 11.9, 0.6, 15.8, top=7.2)
    # hats on black blocks, and the field for cosmetics (beauty.py)
    G.carpet(S, 2.8, 7.2, 6.0, 12.4, dark)
    for i, (x, y, z) in enumerate(((3.7, 8.6, 0.62), (5.0, 9.9, 0.95), (3.8, 11.2, 0.78))): V = [(x + r * q, y + s * r * 0.86, zz) for zz, r in ((0.0, 0.42), (z * 0.62, 0.60), (z, 0.47)) for q, s in ((-1, -0.5), (0, -1), (1, -0.5), (1, 0.5), (0, 1), (-1, 0.5))]; K.add('block', V, [tuple(range(12, 18))] + [(j * 6 + k, j * 6 + (k + 1) % 6, (j + 1) * 6 + (k + 1) % 6, (j + 1) * 6 + k) for j in (0, 1) for k in range(6)], black); K.block(x - 0.5, y - 0.45, x + 0.5, y + 0.45, z); K.mark('rack', x, round(y - 0.62, 2), z + 0.2, 0, id='H%d' % i, sort='table', w=1.0, mid=[x, y]); G.Run(S, G.At(K, x, y, 180), 1.0).goods('H%d' % i, 'shelf', 0, 0.26, z + 0.001, 0.92, deep=0.5, up=0.4, of='bags', lot='hats')
    try:
        import beauty; beauty.hall_counters(K, 6.6, 3.0, 16.4, 11.0, look='nordstrom')
    except (ImportError, AttributeError): [(T.box('counter', x - 1.2, y - 0.35, 0, x + 1.2, y + 0.35, 1.0, m['stone'], 0.006), K.block(x - 1.2, y - 0.35, x + 1.2, y + 0.35, 1.0)) for x in (8.8, 13.6) for y in (4.8, 8.8)]
    # left: handbags; lit shelves all along the wall, white blocks before them
    S.shelves(S.left(1.6, 11.0), 'A', (0.46, 0.90, 1.34, 1.78, 2.22), 8, deep=0.36, high=2.66, back=m['wall2'], lm=170, k=3400); T.box('soffit', -w, 1.2, 2.9, -w + 0.7, 11.4, h, m['wall'], 0.004); [G.table(S, 'M%d' % i, x, y, 90, 'block', of='bags', under=False) for i, (x, y) in enumerate(((-14.2, 3.6), (-14.2, 6.4), (-14.2, 9.2), (-11.6, 5.0), (-11.6, 7.9)))]
    # behind on the right: shoes; a long wall of panels in brushed gray, on each four slender shelves with light behind them, low white tables, chairs back to back on a gray carpet
    gray = K.paint('#a3a19c', 0.38, 0.5)
    G.ledges(S.right(14.0, 26.8), 'S', (0.52, 0.94, 1.36, 1.78), wide=1.42, deep=0.30, back=gray, lm=230, k=3700, skin=K.mat('wood_walnut', tint='#8a6a50')); T.box('soffit', w - 0.7, 13.6, 2.9, w, 27.2, h, m['wall'], 0.004); G.carpet(S, 5.6, 14.4, 15.6, 26.6, K.mat('carpet', tint='#988d80'))
    [G.table(S, 'N%d' % i, x, y, 0, k, of='shoes', lot='shoes', under=False) for i, (x, y, k) in enumerate(((7.4, 15.4, 'block_low'), (11.0, 15.4, 'round'), (14.4, 15.4, 'block_low'), (7.4, 20.4, 'round'), (14.2, 20.4, 'block_low'), (7.4, 25.6, 'block_low'), (11.0, 25.4, 'round'), (14.2, 25.6, 'block_low')))]
    for x, y, q in [(x, y, q) for y, q in ((17.5, 0), (18.55, 180), (22.6, 0), (23.65, 180)) for x in (7.0, 8.3, 9.6, 12.2, 13.5)]: G.tub(S, x, y, (q + 180) % 360, sand, name='shoe_chair')
    [K.put('foot_gauge', x, y, 0.004, 15, solid=False) for x, y in ((10.9, 17.2), (10.9, 23.0))]; K.put('mirror_full', 11.0, 20.6, 0, 200); K.mark('mirror', 10.95, 20.45, 1.1, 200, w=0.6, hh=1.7)
    # behind on the left: clothes, on black frames that stand free
    G.niches(S.left(13.0, 26.8), 'E', ['r:dresses', 'rr:women', 'r:coats', 'rr:women', 'm', 'r:dresses', 'rr:women', 's:knit', 'rr:suits', 'r:coats', 's:shirts'], deep=0.52, high=2.5, fin=0.08, head=0.10, back=m['wall2'], k=3500)
    [G.rail(S, 'R%d' % i, x, y, 90, lot=lot) for i, (x, y, lot) in enumerate([(x, y, lot) for y, L_ in ((18.6, ('dresses', 'women', 'coats', 'women', 'suits')), (21.6, ('women', 'dresses', 'women', 'dresses', 'suits')), (24.6, ('coats', 'women', 'dresses', 'women', 'shirts'))) for x, lot in zip((-14.0, -11.4, -6.4, -3.8, -1.2), L_)])]; G.dolls(S, 'Q', [(-8.8, 18.2, 0.0, 176), (-8.1, 18.5, 0.0, 190), (-8.6, 24.4, 0.0, 180), (2.2, 18.4, 0.0, 180), (2.9, 18.2, 0.0, 170)]); [G.table(S, 'O%d' % i, x, y, 0, k, lot=lot) for i, (x, y, k, lot) in enumerate(((1.8, 24.4, 'table', 'shirts'), (3.4, 21.6, 'round', 'knit')))]
    # tills, fitting rooms, a screen before the rest of the store
    G.desk(S, -4.9, -2.1, 27.4, style='panel', back=None); G.desk(S, 1.9, 4.7, 27.4, style='panel', back=None); T.box('screen', -5.2, 29.2, 0, 5.2, 29.32, 3.2, m['wood'], 0.004, 2); K.wall([(-5.2, 29.26), (5.2, 29.26)]); T.pic('art1', -2.6, 1.75, 2.6, 1.9, 29.19); T.pic('art2', 2.6, 1.75, 2.6, 1.9, 29.19)
    for a, b in ((-w, -5.3), (5.3, w)): G.cabins(S, a, b, 6, deep=1.9, wall=m['wall'], head=m['panel'], k=3500)
    # light: square panels, a long cove over the front, lamps on tracks turned to what is to be seen
    G.lit_panels(S, (-15.0, -11.6, 4.0, 7.4, 10.8, 14.2), (2.0, 5.4, 8.8), lm=2000, k=3050); G.lit_panels(S, (-15.0, 4.0, 7.4, 10.8, 14.2), (13.8, 17.2, 20.6, 24.0), lm=1950, k=3000); G.lit_panels(S, (-11.6, -8.2, -4.8, -1.4), (18.4, 21.6, 24.8), lm=1950, k=3000); G.lit_panels(S, (-8.2, -4.8, -1.4), (2.0, 5.4, 8.6), lm=1950, k=3000)
    S.m['track'] = white; G.track(S, (-10.8, 8.2), (-1.8, 8.2), [(-10.4 + i * 1.02, 10.2, 1.1) for i in range(9)], lm=1500, k=3500, deg=30); G.track(S, (2.6, 7.0), (6.2, 7.0), [(3.7, 8.6, 0.7), (5.0, 9.9, 1.0), (3.8, 11.2, 0.8)], lm=1500, k=3500, deg=34); T.box('cove', -w, 0.9, h - 0.30, w, 1.02, h, white, 0.004); K.add('glow', [(-w, 1.03, h - 0.03), (w, 1.03, h - 0.03), (w, 1.35, h - 0.012), (-w, 1.35, h - 0.012)], [(3, 2, 1, 0)], K.glow('#fff8ec', 3.0)); K.lamp('panel', 0, 1.2, h - 0.05, lm=6000, k=3100, w=2 * w, d=0.25)
    G.paths(S, looks=[(-15.9, 7.0, 270), (15.7, 19.0, 90), (-15.3, 21.0, 270), (-6.0, 9.0, 0), (4.4, 6.6, 0), (4.7, 20.0, 90)])
    G.finish(S)
