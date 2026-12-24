# Free People, level 1, after photographs: white boards outside, white-framed panes. Inside a bright room like an old barn: a floor of warm planks, white boards on the walls, garlands of red and pink leaves hanging from the beams, iron rails full of
# dresses and embroidered blouses, wicker lamps, old tables, a couch.
import sys, math
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from garments import store as G
ROOM = G.room('free_people', 16.0, h=4.00, seed=1056, way=2.2, at=-0.7)
LOOKS = [dict(id='house', wood='#a9774c', metal='#2b2623', tile='#e6dcc8', seat='#efe6d8', cloth='#d9c3a0', stock='women', nameInk='#8a6f35', nameBack='#f3f0e8')]


def build(K):
    old = K.mat('wood_floor_worn', tint='#b98a5c', slot='wood'); boards = K.mat('planks_white', tint='#f3eee3', slot='wall'); S = G.Shop(K, wall=boards, wall2=K.paint('#efe7d8', 0.88, slot='wall2'), ceil=K.mat('planks_white', tint='#f1ebdf', slot='ceiling'), floor=K.mat('wood_floor', tint='#c4905e', rough=0.55, slot='floor'), wood=old, panel=K.mat('wood_oak', tint='#a9774c', slot='panel'), metal=K.paint('#2b2623', 0.45, 0.6, slot='metal'), stone=K.paint('#e6dcc8', 0.75, slot='tile'), cloth=K.mat('linen', tint='#d9c3a0', slot='cloth'))
    m, w, d, h = S.m, S.w, S.d, S.h; T = S.T; S.shell(G.OF['free_people'], hall=75); G.lid(S); G.beams(S, (2.6, 5.6, 8.6, 11.6), xs=(-3.0, 3.0), high=0.26, wide=0.16, mat=old)
    G.pipes(S.left(1.6, 12.4), 'A', ['r:dresses', 'rr', 'x', 'r:dresses', 'rr', 'm', 'rr', 'r:dresses'], deep=0.44, high=h); G.pipes(S.right(1.6, 12.4), 'B', ['rr', 'r:dresses', 'y', 'rr', 'r:dresses', 'rr', 'x', 'm'], deep=0.44, high=h)
    # garlands of leaves from the beams, in front and over the middle
    r = S.r; leaf = [G.two(K.paint(c, 0.7)) for c in ('#b3283a', '#d8607a', '#8f1f33', '#e39aa6', '#c4502e')]
    for i in range(46):
        x, y = r.uniform(-w + 0.6, w - 0.6), (r.uniform(0.9, 2.6) if i < 30 else r.choice((5.6, 8.6)) + r.uniform(-0.1, 0.1)); L = r.uniform(0.5, 1.5); K.pipe('string', [(x, y, h - 0.05), (x + r.uniform(-0.05, 0.05), y, h - L)], 0.002, m['metal'], 3, res=1); V, F, M = [], [], []
        for k in range(int(L / 0.055)):
            z = h - 0.10 - k * 0.055; a = r.uniform(0, 6.28); s = r.uniform(0.05, 0.085); dx, dy = math.cos(a), math.sin(a); n = len(V); V += [(x, y, z), (x + dx * s * 0.6 - dy * s * 0.4, y + dy * s * 0.6 + dx * s * 0.4, z - s * 0.45), (x + dx * s * 1.2, y + dy * s * 1.2, z - s * 0.7), (x + dx * s * 0.6 + dy * s * 0.4, y + dy * s * 0.6 - dx * s * 0.4, z - s * 0.35)]; F.append((n, n + 1, n + 2, n + 3))
        K.add('leaves', V, F, leaf[i % 5])
    for x, y, q, s in ((-3.0, 5.0, 90, 1.15), (3.4, 9.6, 0, 1.15)): K.put('rug_persian' if x < 0 else 'rug_kilim', x, y, 0.002, q, s=s, solid=False)
    [G.table(S, 'M%d' % i, x, y, q, k, lot=lot, of=of) for i, (x, y, q, k, lot, of) in enumerate(((-1.1, 2.55, 0, 'table', 'knit', 'fold'), (3.0, 4.2, 0, 'round', 'tops', 'fold'), (0.0, 10.2, 0, 'table', 'shoes', 'shoes'), (-5.0, 11.0, 0, 'round', 'bags', 'bags')))]
    [G.rail(S, 'R%d' % i, x, y, q, lot=lot) for i, (x, y, q, lot) in enumerate(((1.0, 3.5, 90, 'dresses'), (-3.6, 4.7, 90, 'dresses'), (5.2, 5.9, 90, 'tops'), (-5.6, 7.4, 90, 'dresses'), (-0.8, 6.8, 90, 'tops'), (1.4, 7.0, 90, 'dresses'), (-2.4, 9.0, 90, 'jackets'), (5.6, 11.6, 0, 'tops')))]; G.dolls(S, 'D', [(-3.0, 2.4, 0.02, 170), (4.4, 2.4, 0.02, 188), (5.1, 2.7, 0.02, 176), (-4.8, 2.7, 0.02, 176)])
    K.put('sofa', 3.4, 10.3, 0, 180, s=0.95); [K.mark('seat', 3.4 + a, 10.2, 0.44, 180, sort='sofa', at=[3.4 + a, 9.5], role='shoes') for a in (-0.5, 0.5)]; K.put('table_low', 3.4, 9.0, 0, 0); K.put('plant_olive', 7.6, 13.0, 0, 0, s=1.3); K.put('plant_palm', -7.6, 13.0, 0, 0, s=1.2)
    for x, y in ((-3.0, 4.9), (0.0, 10.2), (3.4, 9.4)): K.put('pendant_rattan', x, y, h - 0.2, 0, solid=False); K.lamp('bulb', x, y, h - 1.4, lm=1600, k=2700, r=0.06)
    G.desk(S, -2.0, 1.8, 13.1, style='wood', back=d, name=2.0, z=2.8, shelves=(1.4,))
    for a, b in ((-w, -2.8), (2.6, w)): y0 = G.cabins(S, a, b, 4, deep=1.7, wall=boards, head=old, k=2900); K.wall([(b if a < 0 else a, y0), (b if a < 0 else a, d)])
    G.ceil_cans(S, (-7.4, -4.6, -1.4, 1.4, 4.6, 7.4), (1.3, 4.1, 7.1, 10.1, 12.9), lm=1350, k=2950, sheet=False)
    G.paths(S, looks=[(-7.0, 4.0, 270), (7.0, 7.4, 90), (0.0, 9.3, 0), (3.0, 5.3, 180)])
    G.finish(S)
