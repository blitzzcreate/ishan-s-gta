# A room to try things out in: no place in the towns uses it. It shows how a room is written down.
ROOM = dict(w=8.4, d=11.0, h=3.5, front=dict(glass=[-2.9, 2.9], sill=0.45, head=2.85, door=[1.45, 2.45], hinge='r'))

def build(K):
    oak, wall, dark, black = K.mat('wood_floor', tint='#c9a27a'), K.paint('#e9e3d6', 0.7, slot='wall'), K.paint('#2f3b36', 0.5, slot='panel'), K.paint('#1b1b1c', 0.45, 0.6)
    K.room(oak, wall, K.paint('#f3f1ec', 0.85), K.paint('#f3f1ec', 0.5))
    # a paneled dado round three sides
    for x, s in ((-K.w / 2, 1), (K.w / 2, -1)):
        for i in range(9): K.box('panel', x, 0.35 + i * 1.18, 0.16, x + s * 0.02, 0.35 + i * 1.18 + 1.06, 1.06, dark, 0.006)
        K.box('rail', x, 0.02, 1.08, x + s * 0.045, K.d, 1.13, dark, 0.004)
    # the counter across the back
    K.box('counter', -2.6, 8.2, 0, 2.6, 8.8, 1.02, dark, 0.004); K.box('top', -2.68, 8.12, 1.02, 2.68, 8.92, 1.06, K.mat('wood_oak', tint='#d8b48a', rough=0.7), 0.004); K.block(-2.7, 8.1, 2.7, 8.95, 1.06)
    for i in range(3):
        for s in (-1, 1):
            x, y = s * 2.6, 2.4 + i * 1.9; K.put('table_round', x, y); K.mark('table', x, y, 0.74, id='t%d%d' % (i, s > 0))
            for h, dx in ((90, -0.62), (270, 0.62)): a = K.slack(x + dx, y, h); o = K.put('chair_wood', *a[:2], h=a[2]); K.mark('seat', *a[:2], 0.45, a[2], table='t%d%d' % (i, s > 0))
            K.pipe('cord', [(x, y, K.h), (x, y, 2.15)], 0.004, black, 6, res=1); K.turn('shade', [[0.02, 0.24], [0.05, 0.22], [0.19, 0.03], [0.2, 0.0], [0.185, 0.02], [0.045, 0.2]], x, y, 1.95, black); K.turn('bulb', [[0.001, 0], [0.03, 0.012], [0.035, 0.04], [0.02, 0.08]], x, y, 2.0, K.glow()); K.lamp('spot', x, y, 2.04, lm=700, k=2800, deg=125, soft=0.7, r=0.04)
    K.lamp('panel', 0, 8.3, 3.3, lm=1600, k=3000, w=4.5, d=0.3)
    K.cam('a', (-0.4, 0.5, 1.6), (0.3, 9, 1.1), 20); K.cam('b', (3.4, 7.6, 1.6), (-1.6, 0.6, 1.0), 20)
