# Tea from Taiwan, in from the narrow side: white tile and pale oak, a counter of stone across the room with six small steel machines in a row, drawers for tea up to the ceiling behind them, three upright screens
import math
import counters as C, dining as D, parts as P
from parts import At, own

x, DEEP, H = 2.64, 7.2, 3.2
ROOM = dict(panes=[], air=(1.0, 0.8), w=2 * x, d=DEEP, h=H, seed=61, front=dict(glass=[-2.54, 2.54], sill=0.0, head=3.0, door=[-1.6, 1.6], hinge='l', leaves=0, wall=0.24))
LOOKS = [dict(id='chicha')]

def build(K):
    M = C.Stuff(K, floor=('terrazzo', dict(tint='#efe9dd')), ceil=('#f6f3ec', 0.9), tile=('tile_white', dict(tint='#fbfaf5')), oak=('wood_oak', dict(tint='#ecd1a4')), ash=('wood_ash', dict(tint='#ecd6b0')), stone=('marble_gray', dict(tint='#efe8da', size=1.2)), ink=('#1b1a18', 0.5), tea=('#8a4a1a', 0.3))
    C.shell(K, [[-x, 0], [x, 0], [x, DEEP], [-x, DEEP]], [0], M.floor, M.ceil, {None: M.tile, 2: M.ash}, head=3.0)

    # ---- the counter of stone, its end square, oak at its foot
    Y = 4.4; C.counter(K, [[-1.70, Y], [x, Y]], M, M.stone, M.stone, z=1.05, deep=0.74, lip=0.0, thick=0.06, end=M.stone, toe_mat=M.oak); A = At(K, 0, Y); K.box('gate', -x, Y + 0.10, 0.12, -1.74, Y + 0.14, 0.95, M.ash, 0); K.block(-x, Y + 0.06, -1.70, Y + 0.18, 1.0)
    brew = own(K, 'ch_brew', lambda Q: (Q.box('body', -0.15, -0.16, 0.03, 0.15, 0.18, 0.12, M.steel, 0), Q.box('back', -0.15, 0.06, 0.12, 0.15, 0.18, 0.46, M.steel, 0), Q.box('head', -0.15, -0.16, 0.38, 0.15, 0.18, 0.52, M.steel, 0.01), Q.box('face', -0.10, -0.163, 0.41, 0.10, -0.16, 0.49, M.ink, 0), Q.turn('cup', [[0.0, 0.13], [0.050, 0.13], [0.056, 0.25], [0.056, 0.258]], 0, -0.05, 0, M.glass, 10), Q.turn('tea', [[0.046, 0.135], [0.050, 0.205]], 0, -0.05, 0, M.tea, 10), Q.turn('neck', [[0.012, 0.335], [0.02, 0.38]], 0, -0.05, 0, M.steel, 7), [Q.box('foot', s * 0.12 - 0.015, t, 0, s * 0.12 + 0.015, t + 0.03, 0.03, M.black, 0) for s in (-1, 1) for t in (-0.13, 0.12)]))
    [A.put(brew, 0.10 + 0.45 * i, 0.42, 1.05, 180, solid=False) for i in range(6)]; [A.put(n, a, b, 1.05, h, solid=False) for n, a, b, h in (('till_shop', -0.92, 0.46, 0), ('card_reader', -1.14, 0.16, 190), ('menu_stand', -1.50, 0.22, 180), ('stack_paper_cups', -0.36, 0.50, 180), ('succulent', -1.52, 0.46, 180), ('straws', -0.30, 0.22, 180))]
    # ---- drawers for tea from the bench to the ceiling, each with a brass knob and a slip of paper; screens to their left
    R = At(K, 0, DEEP); a0, a1 = -0.30, 2.58; nx, nz = 7, 6; w = (a1 - a0) / nx; z0, z1 = 1.28, 2.96; h = (z1 - z0) / nz; R.box('chest', a0 - 0.03, -0.30, z0 - 0.03, a1 + 0.03, 0, z1 + 0.03, M.oak, 0)
    drawer = own(K, 'ch_drawer', lambda Q: (Q.box('front', -w / 2 + 0.008, -0.016, 0.008, w / 2 - 0.008, 0, h - 0.008, M.ash, 0), Q.turn('knob', [[0.008, -0.045], [0.011, -0.036], [0.004, -0.016]], 0, 0, h * 0.34, M.brass, 6, 1), Q.box('slip', -0.055, -0.0175, h * 0.56, 0.055, -0.016, h * 0.80, M.paper, 0))); [R.put(drawer, a0 + (i + 0.5) * w, -0.30, z0 + j * h, 180, solid=False) for i in range(nx) for j in range(nz)]
    C.bar(K, (-x + 0.02, DEEP), (x - 0.02, DEEP), M, front=M.ash, top=M.stone, fronts=[(0.62, 'pair')] * 8, things=[('sink_hand', 0.5), ('blender', 1.15), ('blender', 1.42), ('containers', 2.0), ('jar_beans', 2.7), ('jar_beans', 2.95), ('kettle', 3.45), ('stack_paper_cups', 3.95), ('syrup_bottles', 4.4)]); C.line_of_light(K, [[a0, DEEP - 0.22], [a1, DEEP - 0.22]], M, 0.0, 1.235, 260, 3300)
    K.put(C.sealer(K, M, 'ch_sealer'), 2.32, DEEP - 0.34, 0.92, h=180, solid=False); C.screens(K, (-2.52, DEEP), (-0.42, DEEP), 1.62, M, 3, w=0.60, h=1.06, gap=0.08)
    # ---- before it: small tables of oak along the right wall, a branch in a vase, lamps of paper and oak
    [C.table(K, 't%d' % i, x - 0.42, y, 'table_round_small', sit=((180, 'chair_curve'), (0, 'chair_curve', -0.52))) for i, y in enumerate((1.05, 2.95))]; K.put('vase_branch', -x + 0.35, 0.5, h=20)
    drum = own(K, 'ch_drum', lambda Q: (Q.turn('paper', [[0.11, 0.0], [0.115, 0.02], [0.115, 0.26], [0.11, 0.28]], 0, 0, 0, K.glow('#ffeccb', 2.2), 14), [Q.turn('rim', [[0.108, z], [0.118, z], [0.118, z + 0.014], [0.108, z + 0.014]], 0, 0, 0, M.oak, 14) for z in (0.0, 0.266)])); [(K.put(drum, a, Y + 0.30, 2.06, solid=False), K.pipe('cord', [(a, Y + 0.30, H), (a, Y + 0.30, 2.32)], 0.003, M.ink, 4, res=1), K.lamp('bulb', a, Y + 0.30, 2.18, lm=430, k=2900, r=0.11)) for a in (-1.2, 0.0, 1.2, 2.3)]
    C.cans(K, C.grid(-2.5, 2.5, 0.3, 4.1, 3, 3) + C.grid(-2.4, 2.4, 5.4, 6.4, 3, 1), lm=950, k=3600); C.small(K, -2.4, 2.4, 0.4, 6.8, 2); C.gain(K, 0.55); C.hall(K, -2.5, 2.5); C.ropes(K, [(0.05, 2.85), (1.15, 2.85)], M)
    C.serve(K, (-0.92, Y - 0.62, 0), (-0.60, Y + 0.17), (-0.95, Y + 1.12, 180), [(1.3, Y + 1.12, 180, 'barista')], (-0.10, Y - 0.64, 270, 3), [[(-2.2, Y + 0.55), (-2.2, Y + 1.0), (-0.95, Y + 1.15), (1.3, Y + 1.15)]], [[(0, 0), (-0.4, 1.4), (-0.92, 3.7), (-2.0, 3.7)], [(-0.4, 1.4), (1.2, 1.95)]]); K.mark('idle', -1.95, 3.6, h=0, role='wait', n=1)
    K.cam('a', (0.4, -2.8, 1.62), (0.0, 5.0, 1.5), 24); K.cam('b', (1.6, 1.0, 1.62), (-0.9, 6.0, 1.45), 22)
