# UNIQLO, level 2, after photographs of its front and its inside: large white panels with an opening from pier to pier; behind it pale oak boards on the floor, a white ceiling with rows of white lamps on tracks, a band of bright red letters that runs round the
# whole room under the ceiling, white shelves with boards of pale wood up to the ceiling, folded knitwear and down jackets sorted by color like a box of paints, mannequins standing on top of the shelves and on wooden platforms, small red boards with the prices.
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from garments import store as G
ROOM = G.room('uniqlo', 22.0, h=4.00, seed=2110, way=5.0, at=1.0, x1=10.1)
LOOKS = [dict(id='house', wood='#dfc296', metal='#c4c6c8', tile='#dfc296', seat='#f3f1ec', cloth='#d9d4c9', stock='basics', nameInk='#ffffff', nameBack='#d8141c', ticker='WELCOME TO UNIQLO    SOFT KNITS $39.90    LIGHT DOWN $79.90    FLEECE $19.90', prices=['$39.90', '$19.90', '$79.90', '$49.90'])]


def build(K):
    white = K.paint('#f3f2ee', 0.6); oak = K.mat('wood_oak', tint='#dfc296', slot='wood'); S = G.Shop(K, wall=K.paint('#f3f1ec', 0.86, slot='wall'), wall2=K.paint('#f3f1ec', 0.86, slot='wall2'), ceil=K.paint('#f3f2ee', 0.9, slot='ceiling'), floor=K.mat('wood_floor', tint='#d3a673', rough=0.48, slot='floor'), wood=oak, panel=K.paint('#3a3a3c', 0.6, slot='panel'), metal=K.paint('#c4c6c8', 0.35, 0.9, slot='metal'), stone=oak, cloth=K.mat('canvas', tint='#d9d4c9', slot='cloth'))
    m, w, d, h = S.m, S.w, S.d, S.h; T = S.T; S.shell(G.OF['uniqlo'], hall=78); S.m['track'] = white; red = K.paint('#d8141c', 0.5); G.lid(S)
    # round the room: white shelves to 2.6, every bay another color; on top of them mannequins; over it the band of letters
    G.niches(S.left(1.4, 18.6), 'A', ['s:k1', 's:k2', 'rr', 's:k3', 'x', 's:k1', 'rr', 's:k2', 's:tee', 's:k3', 'x', 's:tee', 'rr', 's:jeans'], deep=0.50, high=2.62, fin=0.04, head=0.06, skin=white, foot=white, k=3900); G.niches(S.right(1.4, 18.6), 'B', ['f:down', 's:down1', 'f:down', 's:down1', 'rr:down', 's:k2', 's:shirts', 'rr:shirts', 's:shirts', 's:jeans', 's:jeans', 'x', 's:tee', 's:tee'], deep=0.50, high=2.62, fin=0.04, head=0.06, skin=white, foot=white, k=3900)
    dark = K.paint('#1b1b1d', 0.6)
    for A, L in ((G.At(K, -w + 0.72, 0.9, 90, 0), 17.9), (G.At(K, w - 0.72, 18.8, 270, 0), 17.9), (G.At(K, -w + 0.72, 18.8, 180, 0), 2 * w - 1.44)):
        A.box('band', 0, 0, 3.20, L, 0.07, 3.54, dark, 0.003); n = max(1, round(L / 4.5)); [A.pic('ticker', L * (i + 0.5) / n, 3.37, L / n - 0.01, 0.27, -0.003, glow=9) for i in range(n)]; [A.pipe('wire', [(a, 0.03, 3.54), (a, 0.03, h)], 0.004, m['metal'], 4, res=1) for a in (0.3, L / 2, L - 0.3)]; p, q = A.p(L / 2, -0.15, 3.37), A.p(L / 2, -2, 2.4); K.lamp('panel', p.x, p.y, p.z, lm=1100, k=1300, w=L, d=0.2, aim=(q.x, q.y, q.z))
    r = S.r
    def price(A, a, z, k): A.box('price', a - 0.29, -0.02, z - 0.19, a + 0.29, 0, z + 0.19, red, 0.002); A.pic('price%d' % k, a, z, 0.56, 0.36, -0.023)      # red boards with the prices in white, between the goods and over the racks
    for s, ys in ((-1, (3.0, 6.7, 11.6, 15.3)), (1, (2.6, 5.1, 9.4, 14.2))): [price(G.At(K, s * (w - 0.47), y, 90 if s < 0 else 270), 0, 2.44, 1 + (i + (s > 0)) % 4) for i, y in enumerate(ys)]
    for i, (x, y) in enumerate(((4.2, 3.4), (-1.2, 7.4), (6.4, 6.0), (-6.4, 6.4), (1.3, 7.4), (-6.4, 11.8), (6.4, 11.8), (1.4, 14.8))): T.pipe('post', [(x + 0.2, y, 0.8), (x + 0.2, y, 1.62)], 0.008, m['metal'], 5, res=1); [price(G.At(K, x + 0.2, y - 0.011 * (1 if q == 180 else -1), q), 0, 1.80, 1 + (i + q // 180) % 4) for q in (0, 180)]
    G.dolls(S, 'E', [(-w + 0.27, y, 2.68, 90) for y in (4.2, 9.1, 14.0)] + [(w - 0.27, y, 2.68, 270) for y in (3.9, 7.6, 12.4)])
    for x, y in ((-3.6, 5.6), (3.6, 5.6), (-3.6, 13.0), (3.6, 13.0)): G.column(S, x, y, 0.55, white, white)
    # the middle: wooden platforms with mannequins on a step in their midst, piles of jeans round them; high shelves open to both sides, tables of knitwear in every color, long rails
    n = 0
    for x, y, L_ in ((0.9, 2.55, (0, 1, 2)), (0.2, 11.0, (0, 1))): T.box('platform', x - 1.5, y - 0.85, 0, x + 1.5, y + 0.85, 0.42, oak, 0.004, 0); T.box('step', x - 0.95, y - 0.32, 0.42, x + 0.95, y + 0.32, 0.86, white, 0.004); K.block(x - 1.5, y - 0.85, x + 1.5, y + 0.85, 0.9); K.mark('rack', x, y - 0.87, 0.7, 0, id='P%d' % n, sort='table', w=3.0, mid=[x, y]); [G.Run(S, G.At(K, x, y, q), 3.0).goods('P%d' % n, 'shelf', 0, 0.80, 0.421, 2.8, deep=0.42, up=0.32, of='fold', lot='jeans') for q in (0, 180)]; G.dolls(S, 'Q%d' % n, [(x + (i - (len(L_) - 1) / 2) * 0.62, y, 0.86, 170 + 10 * i) for i in L_]); n += 1
    def high(id, x, y, lots):      # shelves 2.0 high, 1.5 wide, open to front and back
        G.slim(T, 'back', x - 0.73, y - 0.012, 0.1, x + 0.73, y + 0.012, 1.98, white); [G.slim(T, 'side', x + s * 0.75 - 0.012, y - 0.40, 0, x + s * 0.75 + 0.012, y + 0.40, 2.0, white) for s in (-1, 1)]; [G.slim(T, 'board', x - 0.74, y - 0.39, z - 0.025, x + 0.74, y + 0.39, z, oak, 0) for z in (0.12, 0.50, 0.88, 1.26, 1.64, 2.0)]; K.block(x - 0.76, y - 0.4, x + 0.76, y + 0.4, 2.0)
        for q, lot in zip((0, 180), lots):
            R = G.Run(S, G.At(K, x, y, (q + 180) % 360), 1.5); R.rack(id + str(q // 180), 0, 0.43, 1.2, 1.5, 'shelf')
            for z in (0.12, 0.50, 0.88, 1.26, 1.64): R.goods(id + str(q // 180), 'shelf', 0, 0.38, z + 0.001, 1.44, deep=0.36, up=0.34, of='fold', lot=lot); S.stand_in(R.A, -0.68, -0.36, z, 0.68, -0.04, z + 0.2)
    for i, (x, y, a, b) in enumerate(((-6.4, 4.0, 'k1', 'k2'), (6.4, 3.2, 'down1', 'k3'), (-6.4, 9.0, 'k3', 'tee'), (6.4, 9.0, 'shirts', 'jeans'), (-6.4, 14.4, 'tee', 'k1'), (6.4, 14.6, 'jeans', 'tee'))): high('H%d_' % i, x, y, (a, b))
    for i, (x, y, k, lot) in enumerate(((4.2, 3.4, 'table', 'k2'), (-2.4, 3.2, 'table', 'k3'), (-6.4, 6.4, 'rail', 'coats'), (-1.2, 7.4, 'table', 'k1'), (1.3, 7.4, 'table', 'k3'), (6.4, 6.0, 'rail', 'down'), (-1.2, 9.2, 'rail', 'legs'), (1.3, 9.2, 'rail', 'coats'), (-6.4, 11.8, 'rail', 'legs'), (6.4, 11.8, 'rail', 'legs'), (-1.2, 14.8, 'table', 'tee'), (1.4, 14.8, 'table', 'k2'), (0.1, 16.4, 'rail', 'tops'), (-3.6, 16.2, 'rail', 'tops'), (3.6, 16.2, 'rail', 'coats'))): G.rail(S, 'R%d' % i, x, y, 0, lot=lot) if k == 'rail' else G.table(S, 'M%d' % i, x, y, 0, k, lot=lot)
    G.desk(S, -8.4, -1.6, 19.4, style='wood', back=d, name=1.6, z=2.6, shelves=(1.2, 1.7)); K.put('till_shop', -7.2, 19.76, 0.92, 4, solid=False); y0 = G.cabins(S, 1.6, w, 6, deep=1.7, wall=white, head=white, k=3700); K.wall([(1.6, y0), (1.6, d)])
    for x in (-7.6, -4.8, -2.0, 0.8, 3.6, 6.4): [G.track(S, (x, y1), (x, y1 + 8.4), [((-w + 0.3, y1 + 8.4 * (i + 0.5) / 7, 1.2) if x < -7 and i % 2 else (w - 0.3, y1 + 8.4 * (i + 0.5) / 7, 1.2) if x > 6 and i % 2 else (x + (0.8 if i % 2 else -0.8), y1 + 8.4 * (i + 0.5) / 7, 0.7)) for i in range(7)], z=h - 0.12, lm=1500, k=3700, deg=33) for y1 in (1.0, 10.0)]
    G.paths(S, looks=[(-7.8, 5.2, 270), (7.8, 5.6, 90), (-2.9, 9.0, 90), (3.0, 12.4, 270), (-7.8, 12.6, 270), (0.4, 5.0, 180)])
    G.finish(S)
