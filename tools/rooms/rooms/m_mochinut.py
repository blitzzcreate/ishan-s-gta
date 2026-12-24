# Donuts of rice dough and corn dogs: white all over, a counter half in upright slats with the glass case on it, half in marble with a wavy edge that glows, yellow boxes on a shelf, drawings on the walls in one gray line
import math
import counters as C, dining as D, xkit as X
from parts import At, own

W, DEEP, H = 6.83, 6.4, 3.35
ROOM = dict(panes=[], air=(1.0, 0.8), w=W, d=DEEP, h=H, seed=5, front=dict(glass=[-1.95, 1.95], sill=0.0, head=3.1, door=[-1.95, 1.95], hinge='l', leaves=0, wall=0.24))

LOOKS = [dict(id='mochinut')]

def build(K):
    M = C.Stuff(K, floor=('#eceae5', 0.32), wall=('#f3ecdb', 0.85), ceil=('#f3f1ec', 0.9), boards=('#f1efe8', 0.6), oak=('wood_oak', dict(tint='#dda877')), yellow=('#f2d21f', 0.5), pink=('#e3b3ab', 0.9), felt=('#9d9a97', 0.9), tray=('#c7a06c', 0.6), marble=('marble_white', dict(size=1.3)), kitchen=('tile_subway', dict(tint='#f3f1ec'))); x = W / 2; BACK = 6.3
    C.shell(K, [[-x, 0], [-1.95, 0], [1.95, 0], [x, 0], [x, BACK], [-x, BACK]], [1], M.floor, M.ceil, M.wall, head=3.1)
    # at the left a broad pier of white boards; a ring of pink felt on it, lit from behind
    L = At(K, -x, 1.0); L.box('pier', 0, 0.012, 0, 0.92, 1.9, H, M.boards, 0); C.shiplap(L, 0, 0.92, 0, H, M.boards, b=0.012); S = At(K, -x + 0.92, 1.0, 90); C.shiplap(S, 0, 1.9, 0, H, M.boards); K.block(-x, 1.0, -x + 0.94, 2.9, H)
    C.cut_out(S, 'ring', C.lobes(0.42), [[(0.15 * math.cos(-t), 0.15 * math.sin(-t)) for t in [math.tau * i / 20 for i in range(20)]]], 0.95, 1.75, -0.055, M.pink, M.felt); C.line(S, 'halo', [(0.95 + u * 0.93, 1.75 + v * 0.93) for u, v in C.lobes(0.42)][::2], 0.012, M.lit, -0.03, True)
    for i in range(16): t, q = i * 2.4, 0.22 + 0.11 * ((i * 7) % 5) / 4; c, s = math.cos(t * 1.7), math.sin(t * 1.7); a, z = 0.95 + q * math.cos(t), 1.75 + q * math.sin(t); S.mesh('sprinkle', [(a + u * c - v * s, -0.0865, z + u * s + v * c) for u, v in ((-0.026, -0.006), (0.026, -0.006), (0.026, 0), (-0.026, 0))], [(0, 1, 2, 3)], M.felt)
    K.lamp('panel', -x + 1.0, 1.95, 1.75, lm=120, k=3000, w=0.05, d=0.8, aim=(-x + 0.9, 1.95, 1.75))

    # ---- the counter: slats under the glass case, then lower, marble that hangs down in a wave with light behind it
    Y = 2.9; C.counter(K, [[-1.75, Y], [0.12, Y]], M, ('slats', M.oak, M.ink, 0.032, 0.022), M.quartz, z=1.12, deep=0.72, toe=0.14, toe_mat=M.white, end=M.oak); C.counter(K, [[0.13, Y + 0.05], [2.35, Y + 0.05]], M, M.oak, M.marble, z=0.98, deep=0.70, toe=0.14, toe_mat=M.white, ends=False); A = At(K, 0, Y)
    n = 44; wave = [(0.13 + 2.22 * i / n, 0.70 + 0.028 * math.sin(i / n * math.tau * 4.5)) for i in range(n + 1)]; X.plate(A, 'wave', wave + [(2.35, 0.945), (0.13, 0.945)], [], 0.0, M.marble); X.band(A, 'wave_u', wave, 0.0, 0.03, M.marble, out=True); A.box('glow', 0.16, 0.034, 0.74, 2.32, 0.046, 0.755, M.lit, 0); A.lamp('panel', 1.24, 0.03, 0.72, lm=240, k=2900, w=2.1, d=0.02, aim=(1.24, 0.05, 0.2)); K.box('steel_end', 2.36, Y + 0.02, 0, 2.95, Y + 0.75, 0.93, M.steel, 0); K.block(2.36, Y, 2.95, Y + 0.76, 0.95)
    C.line(A, 'neon', [(0.62 + 1.25 * i / 40, 0.46 + 0.05 * math.sin(i / 40 * math.tau * 3.5) * (1 - 0.4 * i / 40)) for i in range(41)], 0.006, K.glow('#f3fbff', 9), 0.028); A.lamp('panel', 1.24, -0.02, 0.46, lm=60, k=5000, w=1.2, d=0.05, aim=(1.24, 0.05, 0.4))
    # the case: panes standing on the counter, donuts in rows on racks; boxes at its right end
    Z = 1.12; w0, w1 = -1.68, -0.02
    for p, q in (((w0, 0.05), (w1, 0.05)),): A.face('pane', w0, Z, w1, Z + 0.36, 0.05, M.glass)
    for a in (w0, w1): A.quad('side', [(a, 0.60, Z), (a, 0.05, Z), (a, 0.05, Z + 0.36), (a, 0.60, Z + 0.36)], M.glass); A.box('edge', a - 0.004, 0.046, Z, a + 0.004, 0.054, Z + 0.36, M.chrome, 0)
    A.quad('lid', [(w0, 0.05, Z + 0.36), (w1, 0.05, Z + 0.36), (w1, 0.60, Z + 0.36), (w0, 0.60, Z + 0.36)], M.glass); A.box('edge', w0, 0.046, Z + 0.354, w1, 0.054, Z + 0.362, M.chrome, 0); glaze = ['#f0a9b4', '#4a2a1c', '#f3ead9', '#d9a05c', '#c7b4d8', '#b9cf8c']
    for i in range(3): a = w0 + 0.06 + i * 0.40; C.tray(A, a, a + 0.37, 0.10, 0.56, Z, M.chrome, 0.012); D.have('pastry_mochi') and C.rows(A, 'pastry_mochi', a + 0.01, a + 0.36, 0.33, Z + 0.012, 3, deep=4, step=0.112, tint=[glaze[i * 2], glaze[i * 2 + 1]], turn=40)
    box = C.boxes(K, 'mc_box_y', M.yellow, 0.30, 0.20, 0.085); [C.stack(A, box, -0.24, 0.24 + 0.22 * j, Z, 3 + j, 0.086, h=180) for j in range(2)]
    for n, a, b, h in (('till_shop', 1.30, 0.40, 0), ('succulent', 0.42, 0.22, 180), ('succulent', 0.98, 0.20, 160), ('menu_stand', 0.68, 0.30, 180), ('menu_stand', 1.86, 0.30, 180), ('napkin_dispenser', 2.18, 0.45, 180)): A.put(n, a, b, 0.98, h, solid=False)
    C.tray(A, 2.42, 2.90, 0.10, 0.50, 0.93, M.black)

    # ---- the wall behind: a shelf of yellow boxes, one wide screen, a doorway with a short curtain, a corn dog in one line; to the left it goes on into the kitchen
    R = At(K, 0, BACK); C.screens(K, (-0.72, BACK), (1.86, BACK), 1.92, M, 4, w=0.62, h=0.95, gap=0.0); R.box('box', -2.35, -0.30, 2.18, -0.95, 0, 2.60, M.oak, 0); R.box('in', -2.31, -0.305, 2.22, -0.99, -0.02, 2.56, K.glow('#ffe39a', 0.9), 0); [R.put(box, -2.12 + 0.235 * i, -0.17, 2.225 , 90, solid=False) for i in range(5)]; R.lamp('panel', -1.65, -0.30, 2.52, lm=200, k=2900, w=1.2, d=0.03, aim=(-1.65, -0.5, 2.0))
    d0, d1 = 2.05, 2.95; R.face('way', d0, 0, d1, 2.12, -0.004, M.felt); [R.box('frame', *q, M.white, 0) for q in ((d0 - 0.06, -0.03, 0, d0, 0, 2.18), (d1, -0.03, 0, d1 + 0.06, 0, 2.18), (d0, -0.03, 2.12, d1, 0, 2.18))]; [R.box('cloth', d0 + 0.02 + i * 0.435, -0.02, 1.38, d0 + 0.445 + i * 0.435, -0.012, 2.10, M.pink, 0) for i in range(2)]
    c = [(2.42 + u * 0.80 - v * 0.55, 2.72 + u * 0.55 + v * 0.80) for u, v in C.capsule(0.17, 0.52)]; C.line(R, 'dog', c, 0.009, M.felt, -0.008, True); C.line(R, 'dog', [(2.42 + (0.045 * (-1) ** i) * 0.80 - (-0.19 + 0.055 * i) * 0.55, 2.72 + (0.045 * (-1) ** i) * 0.55 + (-0.19 + 0.055 * i) * 0.80) for i in range(8)], 0.007, M.felt, -0.008); C.line(R, 'dog', [(2.42 + 0.26 * 0.55, 2.72 - 0.26 * 0.80), (2.42 + 0.42 * 0.55, 2.72 - 0.42 * 0.80)], 0.009, M.felt, -0.008)
    Q = At(K, x, BACK - 1.4, 270); C.line(Q, 'ring', [(0.9 + u, 2.45 + v) for u, v in C.lobes(0.50)], 0.012, M.felt, -0.008, True); C.line(Q, 'ring', [(0.9 + 0.17 * math.cos(t), 2.45 + 0.17 * math.sin(t)) for t in [math.tau * i / 18 for i in range(18)]], 0.012, M.felt, -0.008, True); T = At(K, x, 4.6, 270); [T.put(box, 0.3 + 0.32 * (i % 3), -0.12, 1.52 + 0.30 * (i // 3), 180, solid=False) for i in range(6)]; [T.box('ledge', 0.08, -0.24, 1.50 + 0.30 * i, 1.16, 0, 1.52 + 0.30 * i, M.oak, 0) for i in range(2)]
    C.bar(K, (-0.95, BACK), (2.0, BACK), M, front=M.steel, top=M.steel, fronts='plain', things=[('fryer', 9)] and [('sink_hand', 0.4), ('stack_paper_cups', 0.85), ('syrup_bottles', 1.25), ('blender', 1.7), ('microwave', 2.3)])
    # the kitchen corner at the left, behind a low gate of oak
    N = At(K, -x, BACK, 90); N.put('shelf_wire', -0.75, -0.02, 0, 90, solid=False) if False else None; K.box('ktile', -x + 0.002, 2.9, 0.9, -x + 0.006, BACK, 1.9, M.kitchen); K.put('fryer', -2.95, 5.75, h=180); K.put('fryer', -2.50, 5.75, h=180); C.bar(K, (-x, 3.0), (-x, 5.2), M, front=M.steel, top=M.steel, fronts='plain', things=[('stack_lids', 0.5), ('containers', 1.2), ('squeeze_bottles', 1.8)]); K.box('gate', -2.48, Y + 0.10, 0.12, -1.78, Y + 0.14, 0.92, M.oak, 0); K.block(-2.5, Y + 0.08, -1.75, Y + 0.16, 0.95)

    C.cans(K, C.grid(-3.2, 3.2, 0.3, 6.2, 4, 4), lm=820, k=3900); K.lamp('panel', 0, 0.3, H - 0.3, lm=1500, k=3900, w=5.6, d=0.1); C.small(K, -3.0, 3.0, 0.4, 6.0, 3); C.gain(K, 0.55); C.hall(K, -1.95, 1.95)
    C.ropes(K, [(-1.95, 1.0), (-0.75, 1.0), (0.45, 1.0)], M)
    C.serve(K, (1.30, Y - 0.62, 0), (0.90, Y + 0.36), (1.35, Y + 1.10, 180), [(-0.5, Y + 1.15, 180, 'server'), (-2.45, 4.95, 0, 'cook')], (0.55, 1.70, 90, 3), [[(1.35, Y + 1.15), (-0.5, Y + 1.15), (-1.9, Y + 1.15), (-2.42, 4.7)], [(1.35, Y + 1.15), (2.5, 4.9), (2.5, 6.0)]], [[(1.2, 0), (1.2, 1.4), (1.3, 2.2)], [(1.3, 2.2), (0.2, 2.2), (-1.2, 2.2)]], z=0.98); K.mark('idle', -1.1, 2.0, h=0, role='wait', n=2)
    K.cam('a', (-2.2, 0.35, 1.65), (0.9, 5.0, 1.35), 19); K.cam('b', (0, -3.6, 1.6), (0, 3.4, 1.55), 24)
