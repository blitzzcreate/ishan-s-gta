# Cinnamon rolls in the corner beside the pretzels: light oak panels each in a thin turquoise line, white tile in herringbone round the cut corner, turquoise boxes, a hood with a double oven under it, four screens hung from the ceiling
import math
import counters as C, dining as D
from parts import At, own

H, BACK = 3.2, 4.6
ROOM = dict(panes=[], air=(1.0, 0.8), w=6.8, d=4.7, h=H, seed=13, outline=[[-2.12, 0], [2.12, 0], [3.34, 1.22], [3.34, BACK], [-2.12, BACK]], front=dict(glass=[-1.0, 2.12], sill=0.0, head=3.0, door=[0.1, 1.1], hinge='l', leaves=0, counter=1, wall=0.24))

LOOKS = [dict(id='cinnabon')]

def build(K):
    M = C.Stuff(K, oak=('wood_oak', dict(tint='#f0d3a6')), blue=('#3fb3b4', 0.4), planks=('wood_floor_worn', dict(tint='#c9c2ba')), stone=('tile_jura', dict(tint='#f6ecdc')), tile=('tile_subway', dict(tint='#fbfaf6')), bone=('tile_finger', dict(tint='#f7f5ee')), ceil=('#f5f4f0', 0.9), wall=('#f3f1eb', 0.8), red=('#b4262a', 0.35), frost=('#f7efe0', 0.4), tray=('butcher_block', dict(tint='#d9b07a')))
    C.shell(K, K.outline, [0, 1], M.stone, M.ceil, {None: [(1.5, M.tile), (H, M.wall)]}, head=3.0); C.patch(K, 'floor2', [[-2.12, 0], [2.12, 0], [3.34, 1.22], [3.34, 1.9], [2.6, 1.9], [1.8, 1.48], [-2.12, 1.48]], 0.003, M.planks)
    F = At(K, 0, 0.012); C.face(At(K, -2.12, 0.02), 1.12, 0, 3.0, ('boards', M.oak, 0.16)); K.box('wall_l', -2.12, 0.02, 0, -1.0, 0.16, H, M.oak); K.block(-2.12, 0, -1.0, 0.17, H)      # (the wall of planks at the left)

    # ---- the counter, following the line: a low gate, two oak panels, then white tile round the corner
    p = [[-0.28, 0.30], [2.0, 0.30], [3.13, 1.43]]; C.counter(K, p, M, [M.oak, ('herring', M.snow, M.toe)], M.quartz, deep=0.68, toe_mat=M.steel); A = At(K, 0, 0.30); B = C.run(K, p[1], p[2]); K.box('gate', -0.98, 0.33, 0.12, -0.30, 0.37, 0.95, M.oak, 0); K.block(-1.0, 0.3, -0.28, 0.4, 1.0)
    for a0, a1 in ((-0.26, 0.34), (0.38, 1.38), (1.42, 1.98)): C.stroke(A, 'inlay', [(a0 + 0.06, 0.20), (a1 - 0.06, 0.20), (a1 - 0.06, 0.92), (a0 + 0.06, 0.92)], 0.014, M.blue, -0.003, True)
    C.guard(K, [[-0.26, 0.30], [1.02, 0.30]], M, 1.05, 1.50, out=0.05, every=0.64); C.tray(A, -0.18, 0.92, 0.12, 0.56, 1.05, M.tray, 0.03); C.rows(A, 'pastry_cinnamon', -0.13, 0.88, 0.34, 1.058, 8, deep=3, step=0.135, turn=30)
    flag = own(K, 'ci_flag', lambda F_: (F_.box('stick', -0.002, -0.002, 0, 0.002, 0.002, 0.07, M.steel, 0), F_.box('flag', -0.035, -0.003, 0.05, 0.035, 0.001, 0.10, M.blue, 0))); [A.put(flag, a, 0.10, 1.05, solid=False) for a in (0.0, 0.35, 0.70)]
    A.put('till_shop', 1.42, 0.42, 1.05, 0, solid=False); A.put('card_reader', 1.24, 0.16, 1.05, 190, solid=False); A.put('napkin_dispenser', 1.84, 0.36, 1.05, 180, solid=False)
    box = own(K, 'ci_box', lambda Q: (Q.box('box', -0.18, -0.15, 0, 0.18, 0.15, 0.065, M.blue, 0), Q.quad('window', [(0.11 * math.cos(t), 0.095 * math.sin(t), 0.0656) for t in [math.tau * i / 18 for i in range(18)]], M.frost))); [C.stack(B, box, 0.36 + 0.40 * i, 0.30, 1.05, n, 0.066, h=180) for i, n in enumerate((3, 4, 3))]

    # ---- the back wall: tile, two oak ledges with a field of fine tile between them, the hood over the double oven, a machine for soft ice as tall as a man, a swing door
    R = At(K, 0, BACK); [D.plank(K, 'ledge', -2.12, BACK - 0.06, z, 2.35, BACK, z + 0.05, M.oak, 0) for z in (1.52, 2.12)]; R.face('field', -2.12, 1.57, 2.35, 2.12, -0.006, M.bone); K.put('range_hood', 0.15, BACK, 2.62, h=180, solid=False); K.put('oven_deck', 0.15, BACK - 0.56, h=180)
    C.bar(K, (-2.12, BACK), (-0.62, BACK), M, front=M.steel, top=M.steel, fronts='plain', things=[('soda_fountain', 0.42), ('blender', 0.95), ('stack_paper_cups', 1.25)])
    S = At(K, 1.35, BACK - 0.72); S.box('ice', -0.29, 0, 0.10, 0.29, 0.68, 1.36, M.steel, 0.01); S.box('icetop', -0.29, 0, 1.36, 0.29, 0.68, 1.62, M.red, 0.012); S.box('icepanel', -0.27, -0.10, 0.92, 0.27, 0.01, 1.30, M.steel, 0); [S.turn('tap', [[0.0, -0.12], [0.022, -0.12], [0.03, -0.03], [0.03, 0.0], [0.0, 0.0]], a, -0.055, 0.92, M.black, 10) for a in (-0.15, 0.0, 0.15)]; S.box('drip', -0.24, -0.16, 0.66, 0.24, 0.0, 0.69, M.steel, 0); S.box('foot', -0.27, 0.03, 0, 0.27, 0.66, 0.10, M.toe, 0); S.block(-0.29, -0.16, 0.29, 0.7, 1.62)
    R.box('col', 1.86, -0.34, 0, 2.20, 0, H, M.tile, 0); K.put('sconce_factory', 2.03, BACK - 0.34, 2.05, h=180, solid=False); K.lamp('spot', 2.03, BACK - 0.55, 2.0, lm=260, k=2900, deg=100, r=0.04)
    C.door(R, 2.42, 3.24, 2.1, M.steel, M.chrome, frame=M.wall, glass=0.13)

    C.screens(K, (-1.95, 2.45), (2.65, 2.45), 2.25, M, 4, w=1.05, h=0.60, gap=0.10, hung=H); C.cans(K, C.grid(-2.0, 3.2, 0.1, 4.5, 4, 3), lm=820, k=3700); K.lamp('panel', 0.5, 0.2, H - 0.1, lm=1300, k=3700, w=3.2, d=0.08); C.small(K, -2.0, 3.2, 0.6, 4.4, 2); C.gain(K, 0.8); C.hall(K, -1.2, 3.2)
    C.serve(K, (0.98, -0.32, 0), (1.05, 0.52), (1.42, 1.30, 180), [(0.15, 3.20, 0, 'cook')], (0.05, -0.62, 90, 3), [[(-0.64, 0.66), (-0.64, 1.42), (0.3, 1.45), (1.42, 1.4), (2.3, 2.0)], [(0.3, 1.45), (0.15, 3.1), (1.35, 3.3), (2.8, 3.8)]]); K.mark('idle', 2.2, -0.55, h=0, role='wait', n=2)
    K.cam('a', (-0.4, -3.3, 1.62), (1.0, 2.4, 1.5), 24); K.cam('b', (4.0, -2.0, 1.62), (0.6, 2.4, 1.45), 22)
