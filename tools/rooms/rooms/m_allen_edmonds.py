# Allen Edmonds, level 1, after photographs: a charcoal front with a black sign; behind it a bright room with a floor of light oak, white walls, slender open shelves of black steel with leather shoes on them, a black wall of belts at the back,
# two gray armchairs on a large gray rug, black tables with shoes, two mannequins.
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from garments import store as G
ROOM = G.room('allen_edmonds', 13.74, h=3.80, seed=135, way=2.7, at=-0.1)
LOOKS = [dict(id='house', wood='#1c1c1e', metal='#161618', tile='#232326', seat='#d9d6cf', cloth='#2b2c30', stock='men', nameInk='#ffffff', nameBack='#1c1c1e')]


def build(K):
    black = K.paint('#1c1c1e', 0.45); S = G.Shop(K, wall=K.paint('#f3f0e9', 0.86, slot='wall'), wall2=K.paint('#202023', 0.6, slot='wall2'), floor=K.mat('wood_floor', tint='#e0bd8f', rough=0.42, slot='floor'), wood=black, panel=K.paint('#26262a', 0.5, slot='panel'), metal=K.paint('#161618', 0.35, 0.6, slot='metal'), stone=K.paint('#232326', 0.45, slot='tile'), cloth=K.mat('velvet', tint='#2b2c30', slot='cloth'))
    m, w, d, h = S.m, S.w, S.d, S.h; T = S.T; S.shell(G.OF['allen_edmonds'], hall=75); G.ceil_cans(S, (-w + 1.5, -1.3, 1.3, w - 1.5), (1.3, 3.2, 5.1, 7.0, 8.9, 10.8, 12.4), lm=1050, k=3300)
    def rack(R, id, n):      # an open shelf of black steel tube, taller than one is, shoes on its five boards
        for a in [R.L * i / n for i in range(n + 1)]: a = min(R.L - 0.011, max(0.011, a)); [R.slim('post', a - 0.011, b, 0, a + 0.011, b + 0.022, 2.30, m['metal']) for b in (0.02, 0.36)]
        [R.slim('bar', 0, b, 2.278, R.L, b + 0.022, 2.30, m['metal']) for b in (0.02, 0.36)]; G.ledges(R, id, (0.42, 0.84, 1.26, 1.68, 2.04), wide=R.L / n, deep=0.37, strip=False, foot=False, skin=m['wood'])
    rack(S.left(1.5, 4.1), 'A', 2); rack(S.left(5.0, 7.6), 'B', 2); rack(S.left(8.4, 11.0), 'C', 2); rack(S.right(5.4, 8.0), 'E', 2)
    for R in (S.right(1.4, 4.7), S.right(8.8, 11.6)): G.frames(R, 'G' if R.L > 3 else 'H', ['r:coats', 'x', 'rr'] if R.L > 3 else ['x', 'rr'], deep=0.46, high=2.24, top=False)
    # the back: black, with shoes in lit niches to the left, belts hanging in a row over the till, two fitting rooms to the right
    G.niches(S.rear(-w, -1.7), 'N', ['g:shoes', 'g:shoes'], deep=0.42, high=2.4, fin=0.05, head=0.10, skin=black, k=3100); G.desk(S, -1.3, 1.3, d - 2.1, style='wood', back=d, name=1.9, z=3.0); belt = [K.mat('leather', tint=c) for c in ('#5b3320', '#2a211b', '#8a5a34')]; R = S.rear(-1.4, 1.4); R.slim('rail', 0, 0.02, 2.30, 2.8, 0.06, 2.33, m['metal']); [R.slim('belt', 0.12 + i * 0.13, 0.03, 1.24 - 0.02 * (i % 3), 0.155 + i * 0.13, 0.038, 2.30, belt[(i * 2 + i // 5) % 3]) for i in range(20)]
    y0 = G.cabins(S, 1.7, w, 2, deep=1.7, wall=m['wall'], head=black, k=3200); K.wall([(1.7, y0), (1.7, d)])
    # the middle: chairs on a rug, low black tables with shoes
    K.put('rug_gray', 0.3, 7.6, 0.002, 0, s=1.05, solid=False); [(K.put('chair_lounge', x, y, 0, q), K.mark('seat', x, y, 0.42, q, sort='chair', at=[round(x + (0.7 if q == 90 else -0.7), 2), y], role='shoes')) for x, y, q in ((-0.9, 7.1, 90), (-0.9, 8.3, 90), (1.75, 7.7, 270))]; K.put('stool_try', 0.35, 7.7, 0, 0)
    [G.table(S, 'M%d' % i, x, y, q, k, of=of, lot=lot) for i, (x, y, q, k, of, lot) in enumerate(((0.0, 2.9, 0, 'low', 'shoes', 'shoes'), (-1.9, 2.4, 90, 'block_low', 'shoes', 'shoes'), (2.1, 2.5, 90, 'block_low', 'shoes', 'shoes'), (0.2, 9.7, 0, 'low', 'shoes', 'shoes')))]; [K.put('shoe_box', x, y, 0, q, solid=False) for x, y, q in ((-0.3, 2.9, 8), (0.15, 2.92, -6))]
    G.dolls(S, 'D', [(-2.9, 2.0, 0.02, 178), (3.1, 2.1, 0.02, 184)]); K.put('shoe_care', 0.7, 9.75, 0.52, 10, solid=False); K.put('foot_gauge', 1.1, 8.7, 0, 30, solid=False)
    G.paths(S, looks=[(-3.0, 6.2, 270), (2.9, 6.7, 90), (-2.9, 9.8, 270)])
    G.finish(S)
