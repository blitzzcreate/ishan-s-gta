# Levi's, level 1, after photographs: it goes through from one hall to the other, open at both ends behind frames of upright fins. A polished floor, a white ceiling with small lamps, black frames full of jeans and jackets along both walls under lit
# pictures, an island of folded jeans with mannequins to each side of each entrance, in the middle under a panel of light the tailor's shop in a cage of black steel, behind it the fitting rooms in a box of oak.
import sys, math
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from garments import store as G
ROOM = G.room('levis', 29.0, h=3.70, seed=163, way=6.0)
LOOKS = [dict(id='house', wood='#c9975f', metal='#1a1b1d', tile='#c9b79a', seat='#e9e4da', cloth='#4a6488', stock='denim', nameInk='#f6f4ef', nameBack='#8e1b22')]


def build(K):
    oak = K.mat('wood_oak', tint='#d9ae78', slot='wood'); black = K.paint('#1c1d1f', 0.5); S = G.Shop(K, wall=K.paint('#eceae5', 0.86, slot='wall'), wall2=K.paint('#eceae5', 0.86, slot='wall2'), floor=G.ground(K, '#d6c4a6', 0.42), wood=oak, panel=black, metal=K.paint('#1a1b1d', 0.40, 0.6, slot='metal'), stone=K.paint('#c9b79a', 0.6, slot='tile'), cloth=K.mat('denim', tint='#4a6488', slot='cloth'))
    m, w, d, h = S.m, S.w, S.d, S.h; T = S.T; S.shell(G.OF['levis'], hall=78); G.lid(S)
    # the walls: black frames, jeans folded and hung, jackets; over them lit pictures between stretches of cloth
    for R, id, L in ((S.left(1.5, 10.6), 'A', ['s:jeans', 'rr:jackets', 's:jeans', 'rr:tops', 's:jeans', 'r:jeans', 'rr:tops']), (S.left(18.2, 27.3), 'B', ['rr:tops', 's:jeans', 'r:jeans', 's:jeans', 'rr:tops', 's:jeans', 'rr:jackets']), (S.right(1.5, 10.6), 'C', ['rr:women', 's:women2', 'r:jeans', 's:women2', 'rr:women', 's:women2', 'rr:jackets']), (S.right(18.2, 27.3), 'E', ['s:women2', 'rr:women', 's:women2', 'r:jeans', 'rr:women', 'rr:jackets', 's:women2'])):
        G.frames(R, id, L, deep=0.50, high=2.30); G.posters(R, ('art1', None, 'art2', 'art3', None, 'art4'), 2.46, 3.45, black, glow=2, gap=0.08); n = 6; [R.box('cloth', i * R.L / n + 0.05, 0, 2.46, (i + 1) * R.L / n - 0.05, 0.04, 3.45, m['cloth'], 0.002) for i in (1, 4)]
    G.frames(S.left(10.9, 13.4), 'F', ['m', 'rr:tops'], deep=0.50, high=2.30); G.frames(S.right(10.9, 13.4), 'G', ['rr:women', 'm'], deep=0.50, high=2.30)
    # the islands, open to both halls
    for k, (y, q) in enumerate(((3.5, 1), (d - 3.5, -1))):
        for s in (-1, 1): x = s * 3.35; i = k * 2 + (s > 0); T.box('stage', x - 1.5, y - 0.95, 0, x + 1.5, y + 0.95, 0.12, black, 0.004); T.box('stage', x - s * 2.2 - 0.62, y - 0.8, 0, x - s * 2.2 + 0.62, y + 0.8, 0.22, oak, 0.004); K.block(x - 1.5, y - 0.95, x + 1.5, y + 0.95, 0.8); K.block(x - s * 2.2 - 0.62, y - 0.8, x - s * 2.2 + 0.62, y + 0.8, 0.22); G.table(S, 'M%d' % i, x, y - 0.42, 0, 'table', lot='jeans' if s < 0 else 'women2'); G.table(S, 'N%d' % i, x, y + 0.42, 0, 'table', lot='jeans' if s < 0 else 'women2', under=False); G.dolls(S, 'D%d' % i, [(x - s * 2.2 - 0.25, y - 0.1 * q, 0.22, 180 if q > 0 else 0), (x - s * 2.2 + 0.28, y + 0.15 * q, 0.22, 190 if q > 0 else 10)])
    [G.rail(S, 'R%d' % i, x, y, 90, lot=lot) for i, (x, y, lot) in enumerate(((-3.0, 6.6, 'tops'), (3.0, 6.6, 'women'), (-3.0, 8.9, 'jackets'), (3.0, 8.9, 'tops'), (-3.0, d - 6.6, 'tops'), (3.0, d - 6.6, 'women'), (-3.0, d - 8.9, 'jackets'), (3.0, d - 8.9, 'tops')))]
    # the tailor's shop: a cage of black steel, a workbench of patches and threads, two stools; over it a panel of light. One pays there
    y0, y1, a = 9.4, 12.2, 1.9; Z = 3.0; [T.box('post', x - 0.03, y - 0.03, 0, x + 0.03, y + 0.03, Z, m['metal'], 0.002) for x in (-a, -a / 3, a / 3, a) for y in (y0, y1)]; [T.box('beam', -a - 0.03, y - 0.03, z, a + 0.03, y + 0.03, z + 0.06, m['metal'], 0.002) for y in (y0, y1) for z in (2.2, Z - 0.06)]; [T.box('beam', x - 0.03, y0, z, x + 0.03, y1, z + 0.06, m['metal'], 0.002) for x in (-a, a) for z in (2.2, Z - 0.06)]
    [G.slim(T, 'bar', -a + i * 0.19, y1 - 0.008, 0.95, -a + i * 0.19 + 0.012, y1 + 0.008, 2.2, m['metal']) for i in range(1, 20)]
    T.box('bench', -a + 0.1, y0 + 0.02, 0.05, a - 0.1, y0 + 0.72, 0.92, oak, 0.004, 0); T.box('top', -a + 0.06, y0 - 0.02, 0.92, a - 0.06, y0 + 0.76, 0.96, K.mat('butcher_block', tint='#d9ae78'), 0.004, 0); K.block(-a, y0 - 0.05, a, y0 + 0.76, 0.96); K.wall([(-a, y0), (-a, y1), (a, y1), (a, y0)]); r = S.r; cols = ['#c8202c', '#2b4f8a', '#e0b23c', '#f1ead9', '#2f6b4a', '#1b1b1d', '#d0632a']
    [G.slim(T, 'patch', x, y0 + 0.012, z, x + 0.13, y0 + 0.018, z + 0.10 + 0.04 * (i % 2), K.paint(cols[(i * 3 + int(z * 10)) % 7], 0.8)) for z in (0.30, 0.55) for i, x in enumerate([-a + 0.25 + j * 0.24 for j in range(14)])]
    for i in range(48): x, z = -a + 0.25 + (i % 16) * 0.215, 1.30 + (i // 16) * 0.22; K.add('spool', [(x - 0.03, y1 - 0.052, z), (x + 0.03, y1 - 0.052, z), (x + 0.03, y1 - 0.052, z + 0.12), (x - 0.03, y1 - 0.052, z + 0.12)], [(0, 1, 2, 3)], K.paint(cols[(i * 5 + i // 16) % 7], 0.6)); K.add('spool', [(x + 0.03, y1 - 0.05, z), (x - 0.03, y1 - 0.05, z), (x - 0.03, y1 - 0.05, z + 0.12), (x + 0.03, y1 - 0.05, z + 0.12)], [(0, 1, 2, 3)], K.paint(cols[(i * 5 + i // 16) % 7], 0.6))
    K.put('till_shop', 0.9, y0 + 0.40, 0.96, h=4, solid=False); K.put('card_reader', 0.5, y0 + 0.16, 0.96, h=172, solid=False); K.put('bag_paper', -1.4, y0 + 0.42, 0.96, h=166, s=0.86, solid=False); [K.put('stool_metal', x, y0 - 0.42, 0, 10 * x) for x in (-1.2, -0.5)]; K.mark('order', 0.6, y0 - 0.5, 0.96, 0, at=[0.6, round(y0 + 0.2, 2)]); K.mark('stand', 0.9, y0 + 1.2, 0, 180, role='clerk', counter=0.96); K.mark('idle', 0.6, y0 - 0.65, 0, 0, role='queue', n=1); K.mark('idle', 0.7, y0 - 1.5, 0, 0, role='queue', n=2)
    P0, P1 = y0 - 1.2, y1 + 1.0; K.add('panel', [(-2.3, P0, h - 0.02), (2.3, P0, h - 0.02), (2.3, P1, h - 0.02), (-2.3, P1, h - 0.02)], [(3, 2, 1, 0)], K.glow('#fffaf2', 4.2)); K.lamp('panel', 0, (P0 + P1) / 2, h - 0.05, lm=9000, k=4300, w=4.4, d=P1 - P0 - 0.2)
    # the fitting rooms: two rows back to back in a box of oak, each looks to its own hall
    G.cabins(S, -2.6, 2.6, 4, deep=1.6, top=2.3, wall=oak, head=oak, k=3300, y1=15.0); T.box('back', -2.65, 15.0, 0, 2.65, 15.08, 2.72, oak, 0.003, 2); K.wall([(-2.65, 15.04), (2.65, 15.04)]); T.at(0, 15.09, 0).pic('art5', 0, 1.5, 4.6, 2.0, -0.012, glow=2); K.lamp('panel', 0, 15.3, 1.5, lm=1600, k=5200, w=4.4, d=1.8, aim=(0, 20, 1.2))
    G.table(S, 'O0', 0, 17.4, 0, 'gondola', lot='jeans'); G.table(S, 'O1', 0, 20.2, 0, 'round', lot='tee')
    G.ceil_cans(S, (-w + 1.5, -2.9, 2.9, w - 1.5), [1.4 + 2.36 * i for i in range(12)], lm=1250, k=3700, sheet=False); [G.can(S, x, y, h, lm=1300, k=3700) for x in (-0.9, 0.9) for y in (2.0, 4.6, 7.0, 16.4, 18.8, 21.4, 24.4, 26.8)]
    G.paths(S, looks=[(-4.4, 5.6, 270), (4.7, 7.6, 90), (-4.7, 21.0, 270), (4.7, 24.0, 90)])
    G.finish(S)
