# Thick square pizza in long narrow pieces: concrete, white and hot pink, three screens on posts where one orders oneself, a counter with a pane lit violet, a net of small lamps, black high tables along both windows
import math
import counters as C, dining as D, parts as P
from parts import At, own

W, DEEP, H = 7.1, 11.0, 3.4; x = W / 2
ROOM = dict(panes=[], air=(1.0, 0.8), w=W, d=DEEP, h=H, seed=47, outline=[[-x, 0], [-1.35, 0], [1.35, 0], [x, 0], [x, DEEP], [-x, DEEP]], front=dict(glass=[-3.4, 3.4], sill=0.0, head=3.0, door=[-1.2, 1.2], hinge='l', leaves=0, wall=0.24))

LOOKS = [dict(id='moto', metal='#17181a', wood='#1c1c1f', lamps=0.85)]

def build(K):
    M = C.Stuff(K, floor=('concrete_floor', dict(tint='#f4f1ea')), ceil=('#f3f2ef', 0.9), wall=('#f5f3f0', 0.75), pink=('#e0177d', 0.5), rose=('#f2a5cc', 0.7), violet=('#5a3bd6', 0.4), black=('#141416', 0.4), box=('#e33a3a', 0.5), crust=('#a8682f', 0.8), cheese=('#e9b04a', 0.55), sauce=('#b5321f', 0.5), paper=('#f6f2ea', 0.8))
    C.shell(K, [[-x, 0], [x, 0], [x, DEEP], [-x, DEEP]], [0], M.floor, M.ceil, {None: M.wall, 1: [(H, M.wall)]}, head=3.0)

    # ---- the counter: black, its middle a pane with violet light behind it; to the right a pink one
    Y = 7.0; C.counter(K, [[-1.9, Y], [0.45, Y]], M, M.black, M.black, z=1.05, deep=0.72, end=M.black); C.counter(K, [[0.47, Y], [2.35, Y]], M, M.pink, M.quartz, z=1.05, deep=0.72, end=M.pink); A = At(K, 0, Y); A.box('glow', -1.78, -0.012, 0.20, 0.33, -0.004, 0.92, K.glow('#6a43ff', 1.7), 0); A.face('pane', -1.80, 0.18, 0.35, 0.94, -0.02, M.glass); [A.box('bar', a - 0.012, -0.026, 0.16, a + 0.012, 0, 0.96, M.black, 0) for a in (-1.80, -1.09, -0.37, 0.35)]
    C.colored(K, K.lamp('panel', -0.72, Y - 0.05, 0.56, lm=520, k=6500, w=2.0, d=0.7, aim=(-0.72, Y - 1.0, 0.25)), '#7d4dff', 3.0); C.line(A, 'neon', C.smooth([(0.75, 0.42), (0.98, 0.68), (1.2, 0.40), (1.45, 0.68), (1.68, 0.40), (1.92, 0.66), (2.1, 0.48)], 5), 0.009, K.glow('#ffd9ee', 6), -0.012)
    # long narrow pizzas under warm lamps, their boxes
    slab = lambda n, top: own(K, n, lambda Q: (Q.box('crust', -0.15, -0.055, 0, 0.15, 0.055, 0.03, M.crust, 0), Q.box('cheese', -0.143, -0.048, 0.026, 0.143, 0.048, 0.036, M.cheese, 0), [Q.turn('bit', [[0.013, 0.036], [0.012, 0.0395], [0.0, 0.040]], -0.115 + 0.038 * i, 0.022 * (-1) ** i, 0, top, 8) for i in range(7)], [Q.box('stripe', -0.13 + 0.09 * i, -0.044, 0.036, -0.115 + 0.09 * i, 0.044, 0.0385, M.sauce, 0) for i in range(4)])); long = [slab('mo_pizza', M.sauce), slab('mo_pizza_b', K.paint('#4f8a34', 0.7))]
    C.tray(A, -1.72, 0.30, 0.12, 0.52, 1.05, M.steel); C.rows(A, 'pastry_square' if D.have('pastry_square') else long, -1.68, 0.26, 0.32, 1.057, 9, deep=3, step=0.115, turn=2); C.guard(K, [[-1.8, Y], [0.4, Y]], M, 1.05, 1.46, out=0.04, every=1.1, post=M.black, lid=0.28)
    lamp = C.dome(K, 'mo_dome', M.chrome, M.white, 0.12, 0.17); [C.drop(K, lamp, a, Y + 0.32, 1.74, lm=330, k=2600, deg=80) for a in (-1.45, -0.72, 0.0)]
    flat = own(K, 'mo_box', lambda Q: (Q.box('box', -0.18, -0.085, 0, 0.18, 0.085, 0.05, M.box, 0), Q.box('lid', -0.182, -0.087, 0.036, 0.182, 0.087, 0.055, M.paper, 0))); pink = own(K, 'mo_box_b', lambda Q: (Q.box('box', -0.18, -0.085, 0, 0.18, 0.085, 0.05, M.pink, 0), Q.box('lid', -0.182, -0.087, 0.036, 0.182, 0.087, 0.055, M.black, 0))); C.stack(A, flat, 2.08, 0.30, 1.05, 6, 0.056); C.stack(A, pink, 2.08, 0.52, 1.05, 8, 0.056)
    [A.put(n, a, b, 1.05, h, solid=False) for n, a, b, h in (('till_shop', 1.15, 0.46, 0), ('card_reader', 0.92, 0.16, 190), ('napkin_dispenser', 1.62, 0.30, 180), ('sauce_hot', 1.80, 0.24, 180))]

    # ---- the pink bulkhead over it, the kitchen behind: ovens, a table, a cold box
    K.box('bulk', -2.0, Y - 0.1, 2.45, x, Y + 0.75, H, M.pink, 0); C.line_of_light(K, [[-2.0, Y - 0.06], [x, Y - 0.06]], M, 0.0, 2.44, 260, 3300); C.line(At(K, 0, Y - 0.1), 'square', [(0.35, 2.62), (0.95, 2.62), (0.95, 3.22), (0.35, 3.22)], 0.016, K.glow('#ffe3f2', 6), -0.02, True); K.box('back_l', -x, 9.2, 0, -1.1, 9.32, H, M.wall); K.block(-x, 9.2, -1.1, 9.32, H)
    K.put('oven_deck', 0.35, DEEP - 0.55, h=180); K.put('oven_deck', 1.65, DEEP - 0.55, h=180); K.put('fridge_steel', 2.85, DEEP - 0.42, h=180); K.put('prep_table', 0.9, 8.85, h=180); K.put('dough_box', 0.9, 8.85, 0.90, h=180, solid=False); C.bar(K, (-1.05, DEEP), (-0.35, DEEP), M, front=M.steel, top=M.steel, fronts='plain', things=[('sink_hand', 0.35)]); K.box('hood', -0.35, DEEP - 0.95, 2.2, 2.35, DEEP, 2.75, M.steel, 0)

    # ---- the left wall: three wall screens in a row, under them three screens on posts where one orders
    a, b = (-x, 1.9), (-x, 5.9); C.screens(K, a, b, 2.05, M, 3, w=1.25, h=0.70, gap=0.06)
    post = own(K, 'mo_post', lambda Q: (Q.box('foot', -0.19, -0.19, 0, 0.19, 0.19, 0.02, M.black, 0), Q.box('post', -0.04, -0.02, 0.02, 0.04, 0.03, 1.08, M.black, 0), Q.box('case', -0.19, -0.05, 1.02, 0.19, 0.0, 1.62, M.black, 0.01), Q.box('glass', -0.17, -0.0515, 1.05, 0.17, -0.05, 1.59, K.glow('#f3e9f2', 0.9), 0), Q.box('head', -0.17, -0.0525, 1.47, 0.17, -0.051, 1.59, M.pink, 0), [Q.box('card', -0.15 + 0.105 * (i % 3), -0.0525, 1.09 + 0.12 * (i // 3), -0.06 + 0.105 * (i % 3), -0.051, 1.19 + 0.12 * (i // 3), (M.rose, M.violet, M.cheese, M.box)[(i * 3 + i // 3) % 4], 0) for i in range(9)])); [(K.put(post, -x + 0.42, y, h=90, solid=False), K.block(-x + 0.2, y - 0.2, -x + 0.62, y + 0.2, 1.6)) for y in (2.6, 3.9, 5.2)]

    # ---- black high tables along both windows, stools of black steel; a net of small lamps
    for i, s in enumerate((-1, 1)):
        a0, a1 = (-x + 0.15, -1.55) if s < 0 else (1.55, x - 0.15); T = At(K, 0, 0.42); T.box('top', a0, 0, 1.01, a1, 0.42, 1.05, M.black, 0); [T.box('leg', q - 0.03, 0.18, 0, q + 0.03, 0.24, 1.01, M.black, 0, 2) for q in (a0 + 0.12, a1 - 0.12)]; T.block(a0, 0, a1, 0.42, 1.05); K.mark('table', (a0 + a1) / 2, 0.63, 1.05, id='w%d' % i, w=a1 - a0, d=0.42)
        [D.seat(K, 'stool_metal', a0 + (a1 - a0) * (j + 0.5) / 3, 0.84, 180, 'w%d' % i, 0.26, plate=0.18, sort='stool', at=(a0 + (a1 - a0) * (j + 0.5) / 3, 1.70)) for j in range(3)]
    for i, y in enumerate((2.6, 4.9)): t = 'h%d' % i; K.put('table_bar', 2.55, y); K.mark('table', 2.55, y, 1.06, id=t, r=0.3); [D.seat(K, 'stool_metal', 2.55 - math.sin(math.radians(h)) * 0.3, y - math.cos(math.radians(h)) * 0.3, h, t, 0.24, plate=0.15, sort='stool') for h in (0, 180)]
    bulb = own(K, 'mo_bulb', lambda Q: (Q.turn('sock', [[0.0, 0.0], [0.014, 0.0], [0.014, -0.05], [0.0, -0.05]][::-1], 0, 0, 0, M.black, 8), Q.turn('bulb', [[0.0, -0.135], [0.026, -0.12], [0.032, -0.095], [0.02, -0.06], [0.012, -0.05]], 0, 0, 0, K.glow('#ffe1b0', 9), 7)))
    for j in range(3):
        y = 1.8 + 1.7 * j; q = [(-x + 7.1 * i / 12, y + 0.3 * math.sin(i * 1.3 + j), 3.02 - 0.24 * abs(math.sin(i * math.pi / 4))) for i in range(13)]; K.pipe('wire', q, 0.005, M.black, 4, res=1); [K.put(bulb, *q[i], solid=False) for i in range(1, 12, 2)]; [K.lamp('bulb', q[i][0], q[i][1], q[i][2] - 0.1, lm=190, k=2600, r=0.06) for i in (1, 5, 9)]
    C.stroke(At(K, x, 9.2, 270), 'mural', C.smooth([(4.6 + 0.65 * math.cos(t) * (1 + 0.3 * math.sin(5 * t)), 1.85 + 0.55 * math.sin(t) * (1 + 0.3 * math.cos(3 * t))) for t in [math.tau * i / 16 for i in range(16)]], 4, True), 0.07, M.pink, closed=True); C.stroke(At(K, x, 9.2, 270), 'mural', C.smooth([(4.6 + 0.38 * math.cos(t) * (1 + 0.25 * math.sin(4 * t)), 1.85 + 0.32 * math.sin(t)) for t in [math.tau * i / 12 for i in range(12)]], 4, True), 0.05, M.violet, closed=True)
    C.ropes(K, [(-0.4, 5.75), (0.62, 5.75)], M); C.cans(K, C.grid(-3.3, 3.3, 0.3, 6.6, 3, 4) + C.grid(-0.6, 3.3, 8.2, 10.0, 2, 1), lm=900, k=3800); C.small(K, -3.2, 3.2, 0.5, 6.6, 2); C.gain(K, 0.85); C.hall(K, -3.4, 3.4)
    C.serve(K, (1.15, Y - 0.62, 0), (1.42, Y + 0.17), (1.18, Y + 1.12, 180), [(-0.7, Y + 1.12, 180, 'cook')], (0.35, Y - 0.64, 90, 3), [[(3.0, Y + 1.0), (1.18, Y + 1.15), (-0.7, Y + 1.15), (-1.5, Y + 1.15)], [(1.18, Y + 1.15), (2.05, 8.2), (2.05, 9.55), (1.0, 9.55)]], [[(0, 0), (0, 1.6), (0, 4.2), (0.9, 5.0), (1.15, 6.3)], [(0, 1.6), (-2.0, 1.9), (-2.2, 3.9), (-2.2, 5.2), (0, 4.2)], [(0, 1.6), (1.6, 1.7), (1.6, 3.8), (0.9, 5.0)], [(1.15, 6.3), (-1.4, 6.3)]]); K.mark('idle', -1.3, 6.25, h=0, role='wait', n=2)
    [K.mark('idle', -x + 1.02, y, h=270, role='look', n=1) for y in (2.6, 3.9)]
    K.box('low', -1.55, 0.02, 2.98, 1.55, 1.75, H, M.black, 0); C.cans(K, C.grid(-1.3, 1.3, 0.25, 1.6, 3, 2), lm=420, k=3300, z=2.98)      # (right behind the door the ceiling is low and dark)
    K.cam('a', (0.1, -2.6, 1.6), (0.1, 6.0, 1.45), 22); K.cam('b', (1.9, 1.7, 1.62), (-1.0, 7.0, 1.35), 20)
