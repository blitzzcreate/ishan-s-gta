# Foot Locker, level 1, after photographs: a corner store in frames of brushed steel, open to both halls. A gray floor, a white ceiling with small lamps; the walls are black boards full of shoes on small ledges, with lit pictures between them,
# one stretch of old brick and one of red; racks of shirts on wheels and a bench made of a wooden crate in the middle.
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from garments import store as G
ROOM = G.room('foot_locker', 15.0, h=3.80, seed=1100, way=3.4, at=0.4)
LOOKS = [dict(id='house', wood='#8a5a34', metal='#1b1c1e', tile='#2a2a2c', seat='#e9e6df', cloth='#8f1d22', stock='sport', nameInk='#ffffff', nameBack='#b8202a')]


def build(K):
    S = G.Shop(K, wall=K.paint('#eceae5', 0.85, slot='wall'), wall2=K.paint('#1c1c1e', 0.7, slot='wall2'), floor=G.ground(K, '#b9b4ab', 0.5), wood=K.mat('wood_slats', tint='#1f1f21', size=1.6), panel=K.paint('#a81e27', 0.55, slot='panel'), metal=K.paint('#1b1c1e', 0.35, 0.7, slot='metal'), stone=K.paint('#2a2a2c', 0.5, slot='tile'), cloth=K.mat('velvet', tint='#8f1d22', slot='cloth'))
    Q = G.OF['foot_locker']; m, w, d, h = S.m, S.w, S.d, S.h; S.shell(Q, hall=75); x0, x1 = min(p[0] for p in Q['P']), max(p[0] for p in Q['P']); black = m['wall2']; T = S.T; G.lid(S, x0, 0, x1, d)
    # right: black boards of shoes from the front to the back, lit pictures between them, brick at the very front
    R = S.right(0.3, 2.3, x1); R.A.face('brick', 0, 0.0, R.L, h, -0.012, K.mat('brick', tint='#c98f74')); R = S.right(2.3, 14.0, x1); R.A.face('boards', 0, 0, R.L, h, -0.014, black)
    for i, (y0, y1) in enumerate(((2.45, 5.2), (6.5, 9.25), (10.55, 13.4))): G.ledges(S.right(y0, y1, x1), 'S%d' % i, (0.46, 0.84, 1.22, 1.60, 1.98, 2.36), wide=1.38, deep=0.24, strip=False, foot=False, skin=m['metal'])
    for i, y0 in enumerate((5.30, 9.35)): r = S.right(y0, y0 + 1.1, x1); r.box('case', 0, 0, 0.35, 1.1, 0.07, 2.75, m['metal'], 0.004); r.A.pic('art%d' % (i + 1), 0.55, 1.55, 1.04, 2.32, -0.072, glow=2); r.lamp(0.55, 0.12, 1.55, (0.55, 2, 1.0), lm=1000, k=5600, w=1.0, d=2.2)
    # the back: red in the middle with the till before it, shoes on both sides
    y = 12.6; T.box('red', -3.2, d - 0.10, 0, 3.2, d - 0.001, h, m['panel'], 0.004); G.desk(S, -1.9, 1.9, y, style='metal', back=d - 0.11, name=2.6, z=2.5); G.ledges(S.rear(3.4, x1 - 0.35), 'U', (0.46, 0.84, 1.22, 1.60, 1.98, 2.36), wide=1.3, deep=0.24, strip=False, foot=False, back=black); G.ledges(S.rear(x0 + 0.5, -3.4), 'V', (0.46, 0.84, 1.22, 1.60, 1.98, 2.36), wide=1.3, deep=0.24, strip=False, foot=False, back=black)
    # clothes on boards with grooves, on a wall that stands free toward the other hall; and in the middle racks, a crate to sit on, tables with shoes
    G.slatwall(S.run(x0 + 1.6, 4.0, x0 + 1.6, 10.4), 'A', ['f', 'rr', 'g:shoes', 'rr', 'f'], high=2.6); T.box('stand', x0 + 1.46, 4.0, 0, x0 + 1.6, 10.4, 2.62, black, 0.004); K.block(x0 + 1.4, 4.0, x0 + 1.62, 10.4, 2.6)
    G.stage(S, 'D', 0.0, 2.45, ((-0.55, 0.05, 172), (0.15, 0.1, 184)), wide=1.9, deep=1.0); [G.four(S, 'R%d' % i, x, y1, 0) for i, (x, y1) in enumerate(((-2.4, 3.6), (2.6, 3.8), (-2.4, 8.2), (2.6, 9.0)))]; [G.table(S, 'M%d' % i, x, y1, h_, 'low', of='shoes', lot='shoes') for i, (x, y1, h_) in enumerate(((-4.4, 2.6, 0), (4.9, 2.6, 0), (0.0, 5.6, 90)))]; crate = K.mat('wood_floor_worn', tint='#a9774a')
    for x, y1 in ((3.4, 6.4), (-2.6, 10.6)): T.box('crate', x - 0.9, y1 - 0.4, 0.02, x + 0.9, y1 + 0.4, 0.46, crate, 0.004, 0); [G.slim(T, 'batten', x + a - 0.045, y1 - 0.415, 0.02, x + a + 0.045, y1 + 0.415, 0.47, crate, 1) for a in (-0.85, 0, 0.85)]; K.block(x - 0.9, y1 - 0.42, x + 0.9, y1 + 0.42, 0.47); [K.mark('seat', x + a, y1, 0.47, 0, sort='bench', at=[round(x + a, 2), round(y1 + 0.7, 2)], role='shoes') for a in (-0.45, 0.45)]
    K.put('shoe_box', -2.2, 10.5, 0.47, 12, solid=False); K.put('mirror_full', x1 - 0.9, 14.55, 0, 205); K.mark('mirror', x1 - 0.95, 14.45, 1.1, 205, w=0.6, hh=1.7)
    G.ceil_cans(S, [x0 + (x1 - x0) * u for u in (0.10, 0.28, 0.46, 0.64)], (1.6, 4.2, 6.8, 9.4, 12.0), lm=1250, k=4300, sheet=False); [G.track(S, (x1 - 2.2, a), (x1 - 2.2, a + 5.2), [(x1 - 0.2, a + 5.2 * (i + 0.5) / 5, 1.5) for i in range(5)], lm=1700, k=4300) for a in (1.6, 7.6)]; G.track(S, (-5.4, 11.2), (5.6, 11.2), [(x, d - 0.2, 1.6) for x in (-5.4, -4.0, -1.2, 1.2, 4.2, 5.6)], lm=1700, k=4300)
    G.paths(S, looks=[(6.4, 4.0, 90), (6.4, 8.0, 90), (4.6, 13.4, 0), (-4.0, 6.6, 270)])
    G.finish(S)
