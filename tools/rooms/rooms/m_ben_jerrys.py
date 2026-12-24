# Ice cream over the counter: a cold case with a bent pane and fourteen tubs, cones in a holder, a waffle iron, walnut, a blue sky over green hills on the walls, three black boards with cones painted between them
import math
import counters as C, dining as D
from parts import At, own

W, H, BACK = 3.98, 3.1, 4.0
ROOM = dict(panes=[], air=(1.0, 0.8), w=W, d=4.1, h=H, seed=19, front=dict(glass=[-1.99, 1.99], sill=0.0, head=3.0, door=[-0.5, 0.5], hinge='l', leaves=0, counter=1, wall=0.24))

LOOKS = [dict(id='ben_jerrys')]

def build(K):
    M = C.Stuff(K, floor=('wood_floor_dark', {}), ceil=('#e9e4d8', 0.9), sky=('#8cc8ec', 0.8), meadow=('#74b04c', 0.85), far_=('#9cc86a', 0.85), walnut=('wood_walnut', dict(tint='#8c6a54')), top=('steel_brushed', {}), cream=('#f2e6cc', 0.8), waffle=('#d59a52', 0.85), ice1=('#f3b6bf', 0.7), ice2=('#f6edd8', 0.7), ice3=('#6b4230', 0.7)); x = W / 2
    C.shell(K, [[-x, 0], [x, 0], [x, BACK], [-x, BACK]], [0], M.floor, M.ceil, M.sky, head=3.0)
    # a plain blue sky over green hills, round all three walls
    for A_, l, k in ((At(K, -x, 0, 90), BACK, 0.0), (At(K, -x, BACK), W, 2.1), (At(K, x, BACK, 270), BACK, 4.4)):
        for m, z, h, w, b in ((M.far_, 1.12, 0.17, 1.35, -0.003), (M.meadow, 0.92, 0.13, 0.95, -0.005)): n = 18; C.flat(A_, [(0, 0), (l, 0)] + [(l * (1 - i / n), z + h * math.sin(k + l * (1 - i / n) * w + 0.6 * math.sin(k + l * (1 - i / n) * 2.3))) for i in range(n + 1)], m, b)
    Y = 0.35; C.counter(K, [[-x, Y], [1.22, Y]], M, ('panels', M.walnut, M.walnut, 4, 0.08), M.steel, z=0.92, deep=0.74, end=M.walnut); K.box('gate', 1.25, Y + 0.05, 0.12, x, Y + 0.09, 0.95, M.walnut, 0); K.block(1.2, Y, x, Y + 0.12, 1.0); A = At(K, 0, Y)
    # the cold case: tubs in two rows under a pane that bends over them
    a0, a1, Z = -1.93, 0.17, 0.92; arc = [(0.03, Z), (0.02, Z + 0.20), (0.05, Z + 0.33), (0.13, Z + 0.41), (0.50, Z + 0.44)]; n = len(arc); A.mesh('pane', [(a, b, c) for a in (a0, a1) for b, c in arc], [(i, n + i, n + i + 1, i + 1) for i in range(n - 1)], M.glass, smooth=True, sharp=60); [A.mesh('cheek', [(a, b, c) for b, c in arc + [(0.70, Z + 0.44), (0.70, Z)]], [tuple(range(n + 2)) if a > 0 else tuple(range(n + 2))[::-1]], M.glass) for a in (a0, a1)]; A.box('lid', a0, 0.40, Z + 0.432, a1, 0.72, Z + 0.462, M.steel, 0); A.box('led', a0 + 0.04, 0.42, Z + 0.424, a1 - 0.04, 0.445, Z + 0.432, M.lit, 0); A.lamp('panel', (a0 + a1) / 2, 0.42, Z + 0.42, lm=640, k=3900, w=a1 - a0 - 0.1, d=0.03, aim=((a0 + a1) / 2, 0.30, Z))
    sorts = ('vanilla', 'berry', 'choc', 'mint', 'coffee', 'mango', 'pistachio', 'lemon')
    for i in range(7):
        for j in range(2): a, b = a0 + 0.17 + i * 0.292, 0.20 + j * 0.27; A.box('tub', a - 0.125, b - 0.122, Z, a + 0.125, b + 0.122, Z + 0.075, M.steel, 0, 2); A.put('gelato_' + sorts[(i * 2 + j * 5) % 8], a, b, Z + 0.075, 90 if (i + j) % 2 else 270, solid=False); j == 0 and A.quad('tag', [(a - 0.05, 0.05, Z + 0.004), (a + 0.05, 0.05, Z + 0.004), (a + 0.05, 0.075, Z + 0.05), (a - 0.05, 0.075, Z + 0.05)], M.cream)
    # cones, toppings, the iron, the register
    cone = own(K, 'bj_cones', lambda Q: (Q.box('stand', -0.13, -0.06, 0, 0.13, 0.06, 0.12, M.walnut, 0), [Q.turn('cone', [[0.006, 0.05 + 0.03 * k], [0.026, 0.13 + 0.03 * k], [0.010, 0.10 + 0.03 * k]], u, 0, 0, M.waffle, 7) for u in (-0.08, 0.0, 0.08) for k in range(3)])); A.put(cone, 0.42, 0.24, Z, solid=False); A.put(cone, 0.42, 0.44, Z, solid=False)
    for k, (n, a, b, h) in enumerate((('jar_cookies', 0.30, 0.62, 180), ('till_shop', 0.90, 0.46, 0), ('card_reader', 0.74, 0.16, 190), ('tip_jar', 1.12, 0.20, 180))): A.put(n, a, b, Z, h, solid=False)
    # ---- behind: a bench of walnut with the iron, jars, a freezer; three black boards and two cones between them
    C.bar(K, (-x, BACK), (0.58, BACK), M, front=M.walnut, top=M.steel, fronts=[(0.6, 'pair')] * 4, things=[('jar_cookies', 0.25), ('jar_beans', 0.50), ('toaster_oven', 0.95), ('blender', 1.40), ('blender', 1.65), ('syrup_bottles', 2.05), ('stack_paper_cups', 2.42)]); K.put('fridge_steel', 1.29, BACK - 0.42, h=180)
    R = At(K, 0, BACK); bw = 0.75
    for i, a in enumerate((-1.45, -0.05, 1.35)): D.picture(K, 'board', 'board%d' % i, (a - bw / 2, BACK), (a + bw / 2, BACK), 1.85, 2.80, 0.03, frame=M.walnut, wide=0.04, deep=0.035)
    for a, m in ((-0.75, (M.ice1, M.ice2)), (0.65, (M.ice3, M.ice2))):
        R.mesh('cone', [(a, -0.006, 1.83), (a + 0.105, -0.006, 2.28), (a - 0.105, -0.006, 2.28)], [(0, 1, 2)], M.waffle)
        for k, (r, c, q) in enumerate(((0.125, 2.33, m[0]), (0.105, 2.50, m[1]))): R.mesh('scoop', [(a + r * math.cos(t), -0.008 - 0.002 * k, c + r * math.sin(t)) for t in [math.tau * i / 20 for i in range(20)]], [tuple(range(20))], q)
    [D.plank(K, 'shelf', -x, BACK - 0.20, z - 0.03, 0.58, BACK, z, M.walnut, 0) for z in (1.50,)]; C.rows(R, [C.canned(K, M, 'bj_jar', M.glass, M.black, 0.05, 0.14), C.canned(K, M, 'bj_jar_b', M.ice3, M.black, 0.045, 0.12), C.canned(K, M, 'bj_jar_c', M.waffle, M.black, 0.045, 0.12)], -1.85, 0.5, -0.10, 1.50, 12)
    lamp = C.dome(K, 'bj_dome', M.black, M.cream, 0.17, 0.19); [C.drop(K, lamp, a, 0.70, 2.02, lm=560, k=2900) for a in (-1.35, -0.35, 0.85)]; C.cans(K, C.grid(-1.9, 1.9, 0.9, 3.9, 3, 2), lm=760, k=3200); [K.lamp('spot', a, 2.7, H - 0.05, lm=420, k=3200, deg=52, r=0.03, aim=(a, BACK, 2.3)) for a in (-1.45, -0.05, 1.35)]; C.small(K, -1.8, 1.8, 0.6, 3.9, 1); C.gain(K, 1.25); C.hall(K, -1.95, 1.95)
    C.serve(K, (-0.50, Y - 0.58, 0), (0.62, Y + 0.18), (0.88, 1.45, 180), [(-0.9, 1.45, 180, 'server')], (0.35, -0.45, 270, 3), [[(1.6, 0.9), (1.55, 1.5), (0.88, 1.5), (-0.9, 1.5), (-1.6, 1.6)], [(0.2, 1.5), (0.2, 3.0), (-1.2, 3.0)]], z=0.92); K.mark('idle', -1.5, -0.45, h=0, role='look', n=1)
    K.cam('a', (0.9, -2.5, 1.62), (-0.2, 1.9, 1.4), 24); K.cam('b', (-1.5, -1.1, 1.62), (0.4, 2.0, 1.15), 24)
