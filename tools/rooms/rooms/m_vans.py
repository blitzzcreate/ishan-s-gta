# Vans, level 2, after photographs: a front of weathered gray boards with a black sign; behind it a narrow, dark, long room full to the ceiling: black walls, shelves of raw wood with rows of shoes, shirts and checked jackets on arms under them,
# old skateboards over everything, a white-and-black checked floor at the back, warm small lamps.
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from garments import store as G
ROOM = G.room('vans', 18.0, h=3.80, seed=242, way=2.6, at=0.6)
LOOKS = [dict(id='house', wood='#a07a50', metal='#17181a', tile='#1d1d1f', seat='#1d1d1f', cloth='#a81e27', stock='sport', nameInk='#ffffff', nameBack='#161618')]


def build(K):
    raw = K.mat('wood_floor_worn', tint='#b08a5e', slot='wood'); black = K.paint('#1b1b1d', 0.7, slot='wall2'); S = G.Shop(K, wall=K.paint('#29282a', 0.85, slot='wall'), wall2=black, ceil=K.paint('#1a1a1b', 0.95, slot='ceiling'), floor=G.ground(K, '#8d867c', 0.6), wood=raw, panel=K.mat('planks_white', tint='#7d766c', slot='panel'), metal=K.paint('#17181a', 0.4, 0.6, slot='metal'), stone=K.paint('#1d1d1f', 0.5, slot='tile'), cloth=K.mat('velvet', tint='#a81e27', slot='cloth'), skirt=black)
    m, w, d, h = S.m, S.w, S.d, S.h; T = S.T; S.shell(G.OF['vans'], hall=70); G.ceil_open(S, duct=0.17, side=1, joists=2.0); G.P.sheet(K, 'check', -w, 11.6, w, d, 0.002, K.mat('tile_check'))
    # left: clothes on arms and rails between boards, backpacks on the board above; right: the wall of shoes, with a stretch of jackets
    G.pipes(S.left(1.5, 11.4), 'A', ['f', 'rr', 'f:tees', 'x', 'rr:legs', 'f', 'rr:tees', 'f'], deep=0.44, high=2.9); R = S.right(1.4, 14.2); R.A.face('boards', 0, 0.1, R.L, 2.95, -0.012, m['panel']); G.ledges(S.right(1.5, 6.9), 'S', (0.40, 0.76, 1.12, 1.48, 1.84, 2.20), wide=1.35, deep=0.26, strip=False, skin=raw); G.pipes(S.right(7.1, 9.6), 'B', ['rr', 'f'], deep=0.44, high=2.9); G.ledges(S.right(9.8, 14.1), 'U', (0.40, 0.76, 1.12, 1.48, 1.84, 2.20), wide=1.43, deep=0.26, strip=False, skin=raw)
    r = S.r; cols = ('#c4342c', '#e9e2d2', '#1f4f7a', '#d9a441', '#2f6b4a', '#17181a', '#e58fb0', '#6b4a9a')
    for R in (S.left(1.7, 11.2), S.right(1.7, 13.9)):      # skateboards, upright, side by side over the shelves
        for i in range(int(R.L / 0.42)): p = R.A.p(0.2 + i * 0.42, -0.05, 3.02 + 0.03 * (i % 2)); K.put('skate_deck', p.x, p.y, p.z, R.A.deg(180), solid=False, tint=cols[(i * 5 + i // 3) % len(cols)])
    [G.table(S, 'M%d' % i, x, y, h_, k, of=of, lot=lot) for i, (x, y, h_, k, of, lot) in enumerate(((-1.4, 3.6, 90, 'low', 'shoes', 'shoes'), (0.2, 7.2, 0, 'table', 'fold', 'tees'), (0.2, 12.4, 0, 'low', 'shoes', 'shoes')))]; G.four(S, 'F0', 0.4, 5.2, 0); G.four(S, 'F1', -0.6, 9.2, 45); G.rail(S, 'R0', 1.0, 9.4, 90); G.dolls(S, 'D', [(-0.5, 2.4, 0.02, 172)]); [G.seats(S, x, y, h_) for x, y, h_ in ((2.0, 11.3, 90), (-2.2, 12.6, 270))]
    G.desk(S, -3.9, -1.2, 14.6, style='wood', back=d, name=1.7, z=2.6); y0 = G.cabins(S, 0.2, w, 3, deep=1.6, wall=black, head=raw, k=3000); K.wall([(0.2, y0), (0.2, d)])
    G.washes(S, 1, 1.4, 6.8, 5, z=1.4, off=2.0, lm=2000, k=3100); G.washes(S, 1, 7.4, 13.6, 6, z=1.4, off=2.0, lm=2000, k=3100); G.washes(S, -1, 1.4, 6.8, 5, z=1.3, off=2.0, lm=1900, k=3100); G.washes(S, -1, 7.2, 13.4, 5, z=1.3, off=2.0, lm=1900, k=3100); G.track(S, (0.0, 1.2), (0.0, 14.4), [(0.2, 1.2 + 13.2 * (i + 0.5) / 8, 0.5) for i in range(8)], lm=1600, k=3100)
    G.paths(S, looks=[(2.8, 4.0, 90), (-2.8, 5.0, 270), (2.8, 11.6, 90)])
    G.finish(S)
