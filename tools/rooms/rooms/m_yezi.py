# Coconut jelly in jars: white and light wood, the whole back wall a cooler with glass doors full of them, a counter of upright slats at the line
import math
import counters as C, dining as D
from parts import At, own

W, H, BACK = 4.13, 3.1, 3.4
ROOM = dict(panes=[], air=(1.0, 0.8), w=W, d=3.5, h=H, seed=21, front=dict(glass=[-2.06, 2.06], sill=0.0, head=3.0, door=[-0.5, 0.5], hinge='l', leaves=0, counter=1, wall=0.24))

LOOKS = [dict(id='yezi')]

def jar(K, M, name, low, high):      # a glass jar: white jelly below, something of another color on it
    return own(K, name, lambda A: (A.turn('low', [[0.036, 0.002], [0.036, 0.055]], 0, 0, 0, low, 9), A.turn('high', [[0.036, 0.055], [0.036, 0.080], [0.02, 0.088], [0.0, 0.089]], 0, 0, 0, high, 9), A.turn('lid', [[0.037, 0.090], [0.037, 0.102], [0.0, 0.103]], 0, 0, 0, M.steel, 9)))

def build(K):
    M = C.Stuff(K, floor=('terrazzo', dict(tint='#f4f0e8')), ceil=('#f7f6f2', 0.9), wall=('#f6f3ec', 0.85), ash=('wood_ash', dict(tint='#f0dab6')), jelly=('#faf8f2', 0.3), mango=('#f3b431', 0.3), rose=('#ef8f9c', 0.3), leaf=('#a9c66a', 0.35), taro=('#a58bc4', 0.35), cold=('#eef3f4', 0.5)); x = W / 2
    C.shell(K, [[-x, 0], [x, 0], [x, BACK], [-x, BACK]], [0], M.floor, M.ceil, M.wall, head=3.0)
    Y = 0.35; C.counter(K, [[-x, Y], [1.32, Y]], M, ('slats', M.ash, M.toe, 0.034, 0.02), M.quartz, deep=0.62, toe_mat=M.white, end=M.ash); K.box('gate', 1.35, Y + 0.05, 0.12, x, Y + 0.09, 0.95, M.ash, 0); K.block(1.3, Y, x, Y + 0.12, 1.0); A = At(K, 0, Y)
    J = [jar(K, M, 'ye_' + n, M.jelly, getattr(M, n)) for n in ('mango', 'rose', 'leaf', 'taro')]
    # on the counter: a small stand of jars in two steps, a coconut, the register
    [A.box('step', -1.72, 0.14 + 0.13 * i, 1.05, -0.86, 0.27 + 0.13 * i, 1.10 + 0.06 * i, M.ash, 0) for i in range(2)]; [C.rows(A, J[i * 2:] + J[:i * 2], -1.70, -0.88, 0.205 + 0.13 * i, 1.10 + 0.06 * i, 8, jit=0.002) for i in range(2)]
    shell_, meat = K.paint('#6b4a30', 0.95), K.paint('#fbf9f3', 0.6); A.turn('coco', [[0.0, 0.0], [0.05, 0.012], [0.072, 0.05], [0.074, 0.07], [0.062, 0.072], [0.05, 0.045], [0.0, 0.03]], -0.55, 0.26, 1.05, [shell_][0], 20); A.turn('inside', [[0.066, 0.0715], [0.052, 0.046], [0.0, 0.031]][::-1], -0.55, 0.26, 1.05, meat, 20)
    for n, a, b, h in (('till_shop', 0.45, 0.38, 0), ('card_reader', 0.22, 0.15, 190), ('stack_paper_cups', 0.95, 0.40, 180), ('succulent', 1.15, 0.20, 180)): A.put(n, a, b, 1.05, h, solid=False)

    # ---- the cooler: four doors of glass from wall to wall, six shelves behind them, a line of light over every door
    F = At(K, 0, BACK - 0.62); F.box('body', -x, 0, 0, x, 0.02, 0.22, M.white, 0); F.box('head', -x, 0, 2.18, x, 0.62, H, M.white, 0); F.box('inner', -x, 0.55, 0.22, x, 0.60, 2.18, M.cold, 0); n = 4; w = W / n
    for i in range(n):
        a = -x + i * w; [F.box('stile', a + (0 if s < 0 else w - 0.045), -0.03, 0.22, a + (0.045 if s < 0 else w), 0.01, 2.18, M.white, 0, 2) for s in (-1, 1)]; F.face('pane', a + 0.045, 0.26, a + w - 0.045, 2.14, -0.012, M.glass); F.pipe('grip', [(a + (w - 0.07 if i % 2 == 0 else 0.07), -0.03, 0.95), (a + (w - 0.07 if i % 2 == 0 else 0.07), -0.065, 0.97), (a + (w - 0.07 if i % 2 == 0 else 0.07), -0.065, 1.33), (a + (w - 0.07 if i % 2 == 0 else 0.07), -0.03, 1.35)], 0.008, M.ash, 6, 1); F.box('led', a + 0.06, 0.05, 2.155, a + w - 0.06, 0.08, 2.165, M.lit, 0); F.lamp('panel', a + w / 2, 0.06, 2.14, lm=330, k=4300, w=w - 0.15, d=0.03, aim=(a + w / 2, 0.30, 0.6))
        for s in range(6): z = 0.34 + 0.30 * s; F.box('shelf', a + 0.03, 0.06, z - 0.012, a + w - 0.03, 0.54, z, M.chrome, 0); C.rows(F, [J[(i + s) % 4]] if (i + s) % 3 else [J[(i + s) % 4], J[(i + s + 1) % 4]], a + 0.06, a + w - 0.06, 0.13, z, 9, jit=0.003, turn=0)
    K.block(-x, BACK - 0.64, x, BACK, H)
    C.screens(K, (-1.25, BACK - 0.62), (1.25, BACK - 0.62), 2.30, M, 2, w=1.05, h=0.60, gap=0.14); [C.drop(K, C.dome(K, 'ye_dome', M.ash, M.snow, 0.15, 0.15), a, 0.66, 2.05, lm=480, k=3300) for a in (-1.2, 0.0, 1.1)]
    [D.plank(K, 'ledge', -x, 1.2, z - 0.03, -x + 0.20, 2.5, z, M.ash, 0) for z in (1.45, 1.85)]; [K.put(n_, -x + 0.10, 1.35 + 0.28 * i, z, h=90, solid=False) for z, L in ((1.45, ('plant_small_b', 'stack_paper_cups', 'jar_beans', 'succulent')), (1.85, ('succulent', 'bowl_stack', 'plant_small_d', 'stack_lids'))) for i, n_ in enumerate(L)]
    C.cans(K, C.grid(-2.0, 2.0, 0.8, 2.7, 3, 2), lm=780, k=3900); C.small(K, -1.9, 1.9, 0.7, 2.7, 1); C.gain(K, 0.5); C.hall(K, -2.0, 2.0)
    C.serve(K, (0.35, Y - 0.58, 0), (0.0, Y + 0.26), (0.45, 1.45, 180), [(-1.1, 1.5, 180, 'server')], (-0.55, -0.45, 90, 3), [[(1.7, 0.9), (1.6, 1.5), (0.45, 1.5), (-1.1, 1.55), (-1.5, 1.9)]]); K.mark('idle', 1.4, -0.45, h=0, role='wait', n=1)
    K.cam('a', (0.9, -2.5, 1.62), (-0.2, 1.9, 1.4), 24); K.cam('b', (-1.5, -0.9, 1.62), (0.4, 2.0, 1.2), 24)
