# Burritos of the coast: open toward two sides of the hall, red and orange walls, a painted sun, chilies and lemons, a surfboard; a counter of turquoise boards with everything that goes into a tortilla under glass, a steel column in the middle of it
import math
import counters as C, dining as D, parts as P, xkit as X
from parts import At, own

W, DEEP, H = 10.8, 7.0, 3.3; x = W / 2
ROOM = dict(panes=[], air=(1.0, 0.8), w=W, d=DEEP, h=H, seed=53, outline=[[-x, 0], [-1.0, 0], [5.2, 0], [x, 0], [x, DEEP], [-x, DEEP]], front=dict(glass=[-1.0, 5.2], sill=0.0, head=3.0, door=[-0.9, 5.1], gates=[dict(a=[5.4, 0.15], b=[5.4, 6.7])], hinge='l', leaves=0, wall=0.24))

LOOKS = [dict(id='taco_del_mar')]

def build(K):
    M = C.Stuff(K, floor=('tile_cotto', dict(tint='#f3d9c4')), ceil=('#f2e9da', 0.9), red=('#b5301f', 0.8), orange=('#ee8a2c', 0.8), sun=('#f7c52e', 0.7), aqua=('wood_slab', dict(tint='#4fc6c6', turn=90)), teal=('#1f9a9c', 0.5), wood=('wood_oak', dict(tint='#e2b47c')), green=('#3f8a3c', 0.7), cream=('#f7ecd4', 0.7), chili=('#cc2418', 0.45))
    C.shell(K, K.outline, [1, 3], M.floor, M.ceil, {None: M.orange, 4: M.red, 5: M.red}, head=3.0) if False else C.shell(K, K.outline, [1, 3], M.floor, M.ceil, {None: M.orange, 5: M.red}, head=3.0)

    # ---- the counter across the store with a pane before the pans; in its middle a column clad in steel
    Y = 2.95; wood = ('boards', M.aqua, 0.15); C.counter(K, [[-4.2, Y], [3.35, Y]], M, wood, M.quartz, z=1.0, deep=0.78, end=M.aqua, toe_mat=M.steel); A = At(K, 0, Y); C.pans(K, At(K, -3.55, Y), 4.2, M, ['pan_rice', 'pan_beans', 'pan_meat', 'pan_beef', 'pan_meat', 'topping_lettuce', 'topping_tomato', 'topping_cheese', 'topping_corn', 'topping_olive', 'topping_onion', 'pan_salsa'], b=0.40, z=1.0, w=0.325, d=0.50); C.guard(K, [[-3.7, Y], [0.72, Y]], M, 1.0, 1.42, out=0.05, every=1.1, lid=0.34)
    K.box('column', 0.95, Y + 0.18, 0, 1.33, Y + 0.56, H, M.steel, 0); K.block(0.95, Y + 0.18, 1.33, Y + 0.56, H); [A.put(n, a, b, 1.0, h, solid=False) for n, a, b, h in (('till_shop', 2.15, 0.46, 0), ('card_reader', 1.92, 0.16, 190), ('sauce_hot', 2.62, 0.26, 180), ('squeeze_row', 2.88, 0.30, 180), ('napkin_dispenser', 3.14, 0.30, 180), ('tortilla_press', -4.0, 0.42, 180), ('basket_bread', 1.62, 0.36, 180))]
    # ---- the wall behind: red, five screens, a griddle, rice and beans in pots; the sun
    R = At(K, 0, DEEP); C.screens(K, (-3.3, DEEP), (2.45, DEEP), 2.12, M, 5, w=1.05, h=0.60, gap=0.07); C.bar(K, (-4.6, DEEP), (2.9, DEEP), M, front=M.steel, top=M.steel, fronts='plain', things=[('griddle', 0.7), ('griddle', 1.7), ('pot_stock', 2.6), ('pot_stock', 3.1), ('containers', 3.8), ('sink_hand', 4.7), ('stack_paper_cups', 5.4), ('soda_fountain', 6.3), ('stack_lids', 7.0)]); K.box('hood', -4.55, DEEP - 0.85, 2.02 if False else 2.80, -2.3, DEEP, 3.05, M.steel, 0); K.put('fridge_steel', -4.62, 4.6, h=90)
    C.door(R, 3.35, 4.2, 2.1, M.wood, M.steel, frame=M.wood)

    # ---- the left wall: a painted sun, chilies and lemons, a surfboard that leans there
    L = At(K, -x, 0, 90); c = (1.55, 1.85)      # (seen from inside: a runs to the right)
    disc = lambda A, u, v, r, m, b=-0.004, n=24: A.mesh('disc', [(u + r * math.cos(t), b, v + r * math.sin(t)) for t in [math.tau * i / n for i in range(n)]], [tuple(range(n))], m)
    L.face('field', 0.2, 0.5, 2.78, 2.85, -0.003, M.cream); L.box('frame', 0.16, -0.02, 0.46, 2.82, 0, 0.5, M.teal, 0); L.box('frame', 0.16, -0.02, 2.85, 2.82, 0, 2.89, M.teal, 0); disc(L, *c, 0.40, M.sun, -0.006); [L.mesh('ray', [(c[0] + math.cos(t - 0.10) * 0.47, -0.005, c[1] + math.sin(t - 0.10) * 0.47), (c[0] + math.cos(t + 0.10) * 0.47, -0.005, c[1] + math.sin(t + 0.10) * 0.47), (c[0] + math.cos(t + 0.05 * (-1) ** i) * (0.82 if i % 2 else 0.68), -0.005, c[1] + math.sin(t + 0.05 * (-1) ** i) * (0.82 if i % 2 else 0.68))], [(0, 2, 1)], M.sun) for i, t in enumerate([math.tau * i / 16 for i in range(16)])]
    def chili(A, u, v, a, s=1.0): c_, s_ = math.cos(a) * s, math.sin(a) * s; q = C.smooth([(0, 0), (0.10, -0.03), (0.22, -0.02), (0.33, 0.05)], 5); C.stroke(A, 'chili', [(u + x_ * c_ - y_ * s_, v + x_ * s_ + y_ * c_) for x_, y_ in q], [s * 0.075 * (1 - (i / (len(q) - 1)) ** 2) + 0.004 for i in range(len(q))], M.chili, -0.006); C.stroke(A, 'stem', [(u, v), (u - 0.05 * c_ - 0.03 * s_, v - 0.05 * s_ + 0.03 * c_)], 0.022 * s, M.green, -0.007)
    [chili(L, 0.55 + 0.42 * (i % 3), 0.75 + 0.35 * (i // 3) + 0.12 * (i % 2), 0.5 + 1.1 * i, 0.9) for i in range(5)]; [(disc(L, u, v, 0.13, M.sun, -0.006, 16), disc(L, u, v, 0.105, M.cream, -0.0065, 16), [L.mesh('slice', [(u + 0.02 * math.cos(t), -0.007, v + 0.02 * math.sin(t)), (u + 0.092 * math.cos(t - 0.3), -0.007, v + 0.092 * math.sin(t - 0.3)), (u + 0.092 * math.cos(t + 0.3), -0.007, v + 0.092 * math.sin(t + 0.3))], [(0, 1, 2)], M.sun) for t in [math.tau * i / 8 for i in range(8)]]) for u, v in ((2.35, 1.15), (0.6, 2.5), (2.55, 2.45))]
    n = 14; w = lambda t: 0.29 * math.sin(math.pi * min(1, max(0, t))) ** 0.55; out = [(w(i / n), 2.3 * i / n) for i in range(n + 1)] + [(-w(i / n), 2.3 * i / n) for i in range(n - 1, 0, -1)]; B = At(K, 4.45, DEEP - 0.10 - 0.20, 180); board = own(K, 'td_board', lambda Q: (X.plate(Q, 'top', out, [], -0.02, M.cream), X.band(Q, 'edge', out, -0.02, 0.03, M.cream, closed=True, out=True), X.plate(Q, 'stripe', [(u * 0.26, 0.08 + v * 0.93) for u, v in out], [], -0.0215, M.teal), X.plate(Q, 'stripe2', [(u * 0.10, 0.10 + v * 0.915) for u, v in out], [], -0.0225, M.sun))); K.put(board, 4.72, DEEP - 0.34, 0.0, h=180, solid=False, tilt=(-7, 0)) if False else K.put(board, 4.78, DEEP - 0.06, 0.02, h=180, solid=False)

    # ---- five small tables
    for i, (u, v) in enumerate(((-4.45, 0.95), (-2.62, 0.95), (4.35, 1.0), (4.35, 3.5), (4.35, 5.5))): C.table(K, 't%d' % i, u, v, 'table_square', r=0.35, sit=((90, 'chair_wood'), (270, 'chair_wood')) if i < 2 else ((0, 'chair_wood'), (180, 'chair_wood')))
    lamp = C.dome(K, 'td_dome', M.teal, M.cream, 0.19, 0.20); [C.drop(K, lamp, a, Y + 0.30, 2.08, lm=560, k=2900) for a in (-3.0, -1.6, -0.2, 2.2)]; [C.drop(K, lamp, *p, 1.95, lm=480, k=2900) for p in ((-4.45, 0.95), (-2.62, 0.95), (4.35, 1.0), (4.35, 3.5), (4.35, 5.5))]
    C.cans(K, C.grid(-5.2, 5.2, 0.2, 2.5, 5, 1) + C.grid(-4.4, 2.9, 4.4, 6.2, 4, 1), lm=900, k=3300); C.small(K, -5.0, 5.0, 0.4, 6.6, 2); C.hall(K, -1.0, 5.2); C.hall_at(K, (x, 0.3), (x, 6.7))
    C.serve(K, (1.75, Y - 0.62, 0), (2.42, Y + 0.17), (2.15, Y + 1.18, 180), [(-1.4, Y + 1.18, 180, 'server')], (0.95, Y - 0.64, 90, 3), [[(-3.55, Y + 1.3), (-1.4, Y + 1.25), (0.4, Y + 1.25), (2.15, Y + 1.25), (3.66, Y + 1.6), (3.66, 6.7)]], [[(2.1, 0), (2.0, 1.1), (1.75, 2.25)], [(2.0, 1.1), (-0.6, 2.2), (-3.4, 2.2)], [(2.0, 1.1), (3.6, 2.25), (3.69, 3.0), (3.69, 5.9)], [(3.6, 2.25), (5.2, 2.25)]], z=1.0); K.mark('idle', 3.0, 2.2, h=0, role='wait', n=2)
    K.cam('a', (2.6, -3.0, 1.62), (0.2, 3.6, 1.5), 20); K.cam('b', (4.6, 0.6, 1.62), (-2.6, 3.2, 1.5), 18)
