# Macy's, after photographs of its front and its inside: a white arch between tall brown panels of glass; behind it a very large, bright hall: a white ceiling with square panels of light and one long raised part with light round its edge, columns
# clad in beige, aisles of cream stone laid askew with darker squares in it between fields of gray carpet, on them more racks than one can count; groups of white mannequins in the middle of the way; an escalator. Level 1, where it begins with
# cosmetics; level 2 (m_macys_2.py) with clothes.
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from garments import store as G
ROOM = G.room('macys', 27.0, h=4.20, seed=400, way=6.4, x0=-13.0, x1=13.0)
LOOKS = [dict(id='house', wood='#d2b48c', metal='#c3c5c7', tile='#f1efe9', seat='#f1eee6', cloth='#b9b4ab', stock='women', nameInk='#e21a2c', nameBack='#ffffff')]
try: import beauty; LOOKS[0].update(beauty.hall_words('macys'))      # (what stands on the towers of the counters)
except (ImportError, AttributeError): pass


def build(K, first=True):
    S = G.Shop(K, wall=K.paint('#f3f1ec', 0.86, slot='wall'), wall2=K.paint('#ebe7df', 0.86, slot='wall2'), floor=G.ground(K, '#efe3cd', 0.42), wood=K.mat('wood_oak', tint='#d2b48c', slot='wood'), panel=K.paint('#d9d5cc', 0.6, slot='panel'), metal=K.paint('#c3c5c7', 0.3, 1.0, slot='metal'), stone=K.paint('#f1efe9', 0.55, slot='tile'), cloth=K.mat('canvas', tint='#b9b4ab', slot='cloth'))
    m, w, d, h = S.m, S.w, S.d, S.h; T = S.T; S.shell(G.OF['macys'], hall=80); gray = K.mat('carpet', tint='#8f8c88'); steel = K.paint('#a9acae', 0.4, 0.9); beige = K.paint('#d2ab7c', 0.55); stone = [G.ground(K, c, 0.42, slot=None) for c in ('#e3cfb1', '#ecdcc2', '#d8bf9b')]; [G.diamonds(S, *q, 0.92, stone) for q in ((-4.4, 0.3, 4.4, 11.4), (-12.4, 11.3, 12.4, 13.3), (-2.6, 13.3, 2.6, 23.4))]
    [G.carpet(S, *q, gray, steel) for q in ((-12.2, 2.4, -4.4, 11.2), (4.4, 2.4, 12.2, 11.2), (-12.2, 13.4, -2.6, 23.2), (2.6, 13.4, 12.2, 23.2), *(() if first else ((-2.9, 3.4, 2.9, 11.2),)))]
    for i, (x, y) in enumerate(((-3.7, 2.2), (3.7, 2.2), (-3.7, 12.3), (3.7, 12.3), (-8.6, 12.3), (8.6, 12.3))): G.column(S, x, y, 0.66, beige, beige); T.box('cap', x - 0.40, y - 0.40, h - 0.42, x + 0.40, y + 0.40, h, beige, 0.01)
    # round the walls: rails in niches, shelves of folded things; over them white panels with the names of the departments
    G.niches(S.left(1.6, 23.4), 'A', ['rr:a', 's:folded', 'rr:a', 'f:a', 'm', 'rr:a', 'r:long', 'rr:b', 's:folded', 'rr:b', 'f:b', 'rr:b', 'm', 'r:long', 'rr:b', 's:folded'], deep=0.50, high=2.5, fin=0.05, head=0.5, skin=m['wall'], k=3900); G.niches(S.right(1.6, 23.4), 'B', ['rr:c', 's:folded', 'rr:c', 'r:legs', 'rr:c', 'm', 'f:c', 'rr:c', 's:folded', 'r:legs', 'rr:c', 'f:c', 's:folded', 'rr:c', 'm', 'rr:c'], deep=0.50, high=2.5, fin=0.05, head=0.5, skin=m['wall'], k=3900)
    n = 0; put = lambda k, x, y, lot: (G.four(S, 'F%d' % n, x, y, 45, lot=lot) if k == 'f' else G.ring(S, 'O%d' % n, x, y, lot=lot) if k == 'o' else G.rail(S, 'R%d' % n, x, y, 90, lot=lot) if k == 'r' else G.table(S, 'M%d' % n, x, y, 0, 'table' if k == 't' else 'gondola', lot='folded'))
    rows = [(3.8, 'rftf'), (6.4, 'frfr'), (9.0, 'tfrf')], [(14.6, 'frtr'), (17.2, 'rfrf'), (19.8, 'orft'), (22.2, 'frfr')]
    for L in rows:
        for y, kinds in L:
            for side in (-1, 1):
                for i, k in enumerate(kinds):
                    x = side * (5.55 + i * 1.90 if y < 12 else 3.9 + i * 2.30) + (0.12 if i % 2 else -0.1) - 0.1; n += 1; put(k, x, y + (0.25 if i % 2 else -0.1), ('a' if y < 12 else 'b') if side < 0 else 'c')
    if not first:
        for y, L in ((4.6, 'tt'), (7.2, 'ff'), (9.8, 'rr')):
            for i, k in enumerate(L): n += 1; put(k, (-1.5, 1.5)[i], y, 'c')
        G.dolls(S, 'D', [(-0.5, 2.6, 0.2, 176), (0.45, 2.5, 0.2, 186)], dais=(-1.0, 2.2, 1.0, 2.95, 0.2), mat=m['wood'])
    else:
        try:
            import beauty; beauty.hall_counters(K, -3.3, 3.2, 3.3, 11.4, look='macys')
        except (ImportError, AttributeError): [(T.box('counter', x - 1.0, y - 0.35, 0, x + 1.0, y + 0.35, 1.0, m['stone'], 0.006), K.block(x - 1.0, y - 0.35, x + 1.0, y + 0.35, 1.0)) for x in (-1.6, 1.6) for y in (5.4, 9.2)]
    G.dolls(S, 'E', [(-4.9, 5.1, 0.25, 160), (4.9, 7.8, 0.25, 200), (-3.4, 16.0, 0.25, 165), (3.4, 18.6, 0.25, 195)]); [T.box('plinth', x - 0.4, y - 0.4, 0, x + 0.4, y + 0.4, 0.25, m['wood'], 0.004) for x, y in ((-4.9, 5.1), (4.9, 7.8), (-3.4, 16.0), (3.4, 18.6))]
    # an escalator in the middle, going up (level 1) into its opening; at the back tills and fitting rooms
    cove = (-3.0, 1.4, 3.0, 11.2); G.tray(S, *cove, up=0.42, lm=16000, k=3500, around=False, base=h)
    if first: G.escalator(S, -0.75, 13.6); G.escalator(S, 0.75, 13.6); G.hole(S, -1.9, 16.8, 1.9, 24.6, k=3900, others=[cove])
    else: G.lid_with(S, [cove])
    T.box('screen', -4.2, 25.2, 0, 4.2, 25.34, h, m['wall2'], 0.004); K.wall([(-4.2, 25.27), (4.2, 25.27)]) if not first else K.wall([(-4.2, 25.27), (-1.9, 25.27), (4.2, 25.27)])
    [(G.desk(S, x0, x0 + 3.0, 11.9, style='stone', back=None)) for x0 in ((-7.6, 4.6) if first else (4.6,))]
    for a, b in ((-w, -4.3), (4.3, w)): G.cabins(S, a, b, 6, deep=1.8, wall=m['wall'], head=m['wall2'], k=3900)
    S.m['track'] = K.paint('#f3f2ee', 0.5); G.lit_panels(S, (-11.0, -7.2, 7.2, 11.0), [1.6 + 3.05 * i for i in range(8)], lm=2300, k=3700); G.lit_panels(S, (-3.8, 3.8), [13.8 + 3.05 * i for i in range(4)], lm=2200, k=3700); first or G.lit_panels(S, (0.0,), [13.8 + 3.05 * i for i in range(4)], lm=2200, k=3700); [G.track(S, (x, 2.2), (x, 11.0), [(x + (1.6 if x > 0 else -1.6), 2.2 + 8.8 * (i + 0.5) / 6, 1.2) for i in range(6)], z=h - 0.10, lm=1500, k=3700) for x in (-3.7, 3.7)]
    G.paths(S, looks=[(-12.0, 5.0, 270), (12.0, 9.0, 90), (-12.0, 20.0, 270), (12.0, 16.0, 90), (-6.4, 7.7, 200), (6.2, 18.5, 160)])
    G.finish(S)
