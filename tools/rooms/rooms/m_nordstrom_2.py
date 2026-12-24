# Nordstrom, level 2, behind the bridge, after photographs: white marble with gray veins, black frames far apart with dresses and coats in strong colors, white mannequins in the middle of the way, white columns, coves of light; to the right of
# the entrance a bar: a wall of bottles behind a counter of dark stone.
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from garments import store as G
ROOM = G.room('nordstrom', 22.0, h=4.00, seed=102, way=7.0, x0=-14.0, x1=14.0)
ROOM['front'].update(glass=[-13.5, 9.3])      # (just as wide as the narrower one of its two entrances: that one lies 2.1 m to the left of the room's middle, so that its doors stand over those of level 1)
LOOKS = [dict(id='house', wood='#2a2320', metal='#161618', tile='#f3f1ec', seat='#f3f1ec', cloth='#d9d4c9', stock='women', nameInk='#3a3029', nameBack='#f3f1ec')]


def build(K):
    white = K.paint('#f6f5f1', 0.6); S = G.Shop(K, wall=K.paint('#f5f3ee', 0.86, slot='wall'), wall2=K.paint('#1f1f21', 0.6, slot='wall2'), floor=K.mat('marble_white', tint='#f1efeb', slot='floor'), wood=K.mat('wood_walnut', tint='#6b4a34', slot='wood'), panel=K.paint('#1f1f21', 0.45, slot='panel'), metal=K.paint('#161618', 0.35, 0.7, slot='metal'), stone=K.paint('#f3f1ec', 0.5, slot='tile'), cloth=K.mat('linen', tint='#d9d4c9', slot='cloth'))
    m, w, d, h = S.m, S.w, S.d, S.h; T = S.T; S.shell(G.OF['nordstrom'], hall=80); G.joints(S, 0.61, 0.61, K.paint('#c9c6bf', 0.8)); G.lid(S); S.m['track'] = white
    for x, y in ((-7.4, 6.4), (7.4, 12.4), (-7.4, 14.6), (0.6, 14.6)): G.round_column(S, x, y, 0.32, white, white)
    # the bar on the right behind the entrance
    bx, by = 5.4, 3.2; T.box('counter', bx, by, 0, bx + 7.4, by + 0.62, 1.08, m['panel'], 0.004); T.box('top', bx - 0.05, by - 0.12, 1.08, bx + 7.45, by + 0.68, 1.12, K.mat('marble_dark'), 0.004); K.block(bx, by - 0.1, bx + 7.4, by + 0.66, 1.12); T.box('wall', bx, by + 2.0, 0, bx + 7.4, by + 2.2, 3.1, m['wood'], 0.004, 2); K.block(bx, by + 1.6, bx + 7.4, by + 2.2, 3.1); T.box('chest', bx, by + 1.62, 0, bx + 7.4, by + 2.0, 0.92, m['panel'], 0.004)
    for z in (1.25, 1.70, 2.15): T.box('shelf', bx + 0.1, by + 1.74, z - 0.03, bx + 7.3, by + 2.0, z, m['stone'], 0.002, 0); [K.put('liquor_row' if (i + int(z * 10)) % 3 else 'wine_row', bx + 0.55 + i * 0.70, by + 1.87, z, 180, solid=False) for i in range(10)]; G.slim(T, 'strip', bx + 0.1, by + 1.97, z + 0.33, bx + 7.3, by + 1.985, z + 0.345, m['light']); K.lamp('panel', bx + 3.7, by + 1.93, z + 0.36, lm=1500, k=2900, w=7.2, d=0.03, aim=(bx + 3.7, by + 1.4, z - 0.2))
    for i in range(7): K.put('stool_bar', bx + 0.65 + i * 1.02, by - 0.48, 0, 0); K.mark('seat', bx + 0.65 + i * 1.02, by - 0.48, 0.75, 0, sort='stool', at=[round(bx + 0.65 + i * 1.02, 2), by - 1.2])
    [K.mark('stand', bx + x, by + 1.15, 0, 180, role='bartender', counter=1.12) for x in (2.2, 5.4)]
    # black frames, far apart; mannequins between them
    def frame(id, x, y, lot):      # a tall frame on heavy feet, one rail of 2.0 m
        A = G.At(K, x, y, 270); [G.slim(A, 'post', a - 0.02, -0.02, 0, a + 0.02, 0.02, 1.72, m['metal']) for a in (-1.0, 1.0)]; [A.box('foot', a - 0.06, -0.30, 0, a + 0.06, 0.30, 0.03, m['metal'], 0.002) for a in (-1.0, 1.0)]; G.slim(A, 'bar', -1.0, -0.02, 1.70, 1.0, 0.02, 1.74, m['metal']); K.block(x - 0.28, y - 1.0, x + 0.28, y + 1.0, 1.7); K.mark('rack', x, y, 1.62, 90, id=id, sort='rail', w=2.0, both=1); G.Run(S, G.At(K, x, y, 270), 2.0).goods(id, 'rail', 0, 0, 1.68, 1.9, low=1.6, lot=lot, both=1); S.stand_in(A, -0.85, -0.2, 0.75, 0.85, 0.2, 1.58)
    for i, (x, y, lot) in enumerate(((-9.6, 4.2, 'dresses'), (-5.2, 3.8, 'women'), (-1.6, 8.4, 'dresses'), (3.4, 8.8, 'coats'), (-9.6, 9.4, 'women'), (-5.2, 9.0, 'coats'), (10.4, 9.6, 'women'), (-10.4, 14.6, 'dresses'), (-4.4, 14.4, 'women'), (3.6, 14.2, 'dresses'), (10.4, 15.0, 'coats'))): frame('R%d' % i, x, y, lot)
    G.dolls(S, 'D', [(-0.45, 2.8, 0.0, 178), (0.35, 3.1, 0.0, 188), (-7.4, 11.6, 0.0, 170), (6.9, 9.4, 0.0, 190), (0.6, 11.2, 0.0, 180), (-1.0, 11.5, 0.0, 172)]); [G.table(S, 'M%d' % i, x, y, 0, 'block', of='bags', under=False) for i, (x, y) in enumerate(((-2.0, 13.2), (6.6, 15.6)))]
    # round the walls niches of black, clothes lit in them; tills and fitting rooms at the back
    G.niches(S.left(1.6, 18.8), 'A', ['r:dresses', 'r:coats', 'rr:women', 'r:dresses', 'm', 'rr:women', 'r:coats', 'r:dresses', 'rr:women', 's:knit', 'r:dresses', 'm', 'rr:women'], deep=0.6, high=2.6, fin=0.10, head=0.5, back=m['wall'], skin=m['panel'], k=3700); G.niches(S.right(7.0, 18.8), 'B', ['r:coats', 'rr:women', 'r:dresses', 's:knit', 'm', 'r:dresses', 'rr:women', 'r:coats', 'rr:women'], deep=0.6, high=2.6, fin=0.10, head=0.5, back=m['wall'], skin=m['panel'], k=3700)
    G.desk(S, -2.2, 2.2, 19.4, style='stone', back=d, name=2.8, z=2.8)
    for a, b in ((-w, -3.4), (3.4, w)): y0 = G.cabins(S, a, b, 6, deep=1.9, wall=m['wall'], head=m['wall'], k=3700); K.wall([(b if a < 0 else a, y0), (b if a < 0 else a, d)])
    G.lit_panels(S, (-11.4, -7.6, -3.8, 0.0, 3.8, 7.6, 11.4), (2.0, 8.0, 13.2, 17.6), lm=2200, k=3800); G.track(S, (-1.4, 1.4), (1.6, 1.4), [(-0.45, 2.8, 1.2), (0.35, 3.1, 1.2), (-0.45, 2.8, 0.7), (0.35, 3.1, 0.7)], lm=1600, k=3700, deg=32); [G.track(S, (x, 3.0), (x, 16.6), [(x + (0.9 if i % 2 else -0.9), 3.0 + 13.6 * (i + 0.5) / 8, 1.2) for i in range(8)], lm=1600, k=3700, deg=44) for x in (-7.4, -3.4, 2.0, 8.6)]
    G.paths(S, looks=[(-11.6, 6.0, 270), (11.6, 12.0, 90), (-1.9, 3.4, 60), (3.6, 11.6, 0)])
    G.finish(S)
