# Smoothies: white and bright, a counter of oak with orange and lime-green fields, five blenders in a row, crates of fruit, one wall in orange
import math
import counters as C, dining as D, parts as P
from parts import At, own

W, DEEP, H = 6.93, 7.5, 3.3; x = W / 2
ROOM = dict(panes=[], air=(1.0, 0.8), w=W, d=DEEP, h=H, seed=37, front=dict(glass=[-3.3, 3.3], sill=0.0, head=3.0, door=[-1.2, 1.2], hinge='l', leaves=0, wall=0.24))

LOOKS = [dict(id='jamba')]

def build(K):
    M = C.Stuff(K, floor=('concrete_floor', dict(plain=1, tint='#cbc8c0')), ceil=('#f7f6f2', 0.9), wall=('#f6f4ee', 0.8), tile=('tile_subway', dict(tint='#fbfaf6')), orange=('#f07f22', 0.55), lime=('#a8c43c', 0.55), oak=('wood_oak', dict(tint='#efcf9f')), peel=('#ef8c1e', 0.6), leaf=('#4f8a34', 0.8), pink=('#e8577a', 0.5), crate=('wood_ash', dict(tint='#d9b88a')), cream=('#fdf3dc', 0.6), juice=('#f9a637', 0.5), green=('#c6db74', 0.5))
    C.shell(K, [[-x, 0], [x, 0], [x, DEEP], [-x, DEEP]], [0], M.floor, M.ceil, {None: M.wall, 1: M.orange, 2: [(2.0, M.tile), (H, M.wall)]}, head=3.0)
    Y = 4.6; r = x - 1.32; C.counter(K, [[-x, Y], [r, Y]], M, M.oak, M.quartz, deep=0.72, toe_mat=M.white, end=M.oak); A = At(K, 0, Y); n = 9; w = (r + x) / n
    for i in range(n): m = (M.orange, None, M.lime, None, M.white, None, M.orange, None, M.lime)[i]; m and A.box('field', -x + i * w + 0.05, -0.014, 0.18, -x + (i + 1) * w - 0.05, 0.0, 0.94, m, 0)
    K.box('gate', r + 0.04, Y + 0.10, 0.12, x, Y + 0.14, 0.95, M.oak, 0); K.block(r, Y + 0.05, x, Y + 0.18, 1.0)
    # on the counter: the register, cups, fruit in bowls, a glass over the place where they are filled
    [A.put(n_, a, b, 1.05, h, solid=False) for n_, a, b, h in (('till_shop', -0.55, 0.46, 0), ('card_reader', -0.78, 0.16, 190), ('napkin_dispenser', 1.15, 0.30, 180), ('straws', 1.42, 0.28, 180), ('stack_paper_cups', 0.40, 0.50, 180), ('stack_paper_cups', 0.72, 0.50, 180), ('menu_stand', -1.15, 0.22, 180), ('bowl_wood', 1.78, 0.34, 180))]; C.guard(K, [[-3.44, Y], [-1.45, Y]], M, 1.05, 1.42, out=0.05, every=1.0)
    fruit = own(K, 'ja_orange', lambda Q: (Q.turn('peel', [[0.037 * math.sin(math.pi * i / 7), 0.037 - 0.037 * math.cos(math.pi * i / 7)] for i in range(8)], 0, 0, 0, M.peel, 8), Q.quad('stem', [(-0.005, -0.005, 0.0745), (0.005, -0.005, 0.0745), (0.005, 0.005, 0.0745), (-0.005, 0.005, 0.0745)], M.leaf)))
    def heap(B, a, b, z, w=0.42, d=0.26, k=0):      # a crate with a heap of fruit in it
        B.put('crate', a, b, z, 180 + 3 * k, solid=False); m, c = ((fruit, 0.076), ('fruit_banana', 0.2), ('fruit_lime', 0.062), (fruit, 0.076))[k % 4]
        if k % 4 == 1: [B.put(m, a - 0.12 + 0.12 * i, b + 0.02 * (i % 2), z + 0.15 + 0.03 * (i % 2), 90 * (i % 2) + 12 * i, solid=False) for i in range(3)]; return
        for lay in range(2):
            u, v = 5 - lay, 3 - lay; [B.put(m, a + (i - (u - 1) / 2) * c * 1.04, b + (j - (v - 1) / 2) * c * 1.04, z + 0.15 + lay * c * 0.72, 37 * (i + j * 5), solid=False) for i in range(u) for j in range(v)]
    [A.put(fruit, 1.78 + 0.07 * math.cos(t), 0.34 + 0.07 * math.sin(t), 1.085, 40 * t, solid=False) for t in (0.3, 1.6, 2.9, 4.2, 5.4)]; A.put(fruit, 1.78, 0.34, 1.13, solid=False)
    # ---- behind: blenders, sinks, a juicer, crates on two shelves, the freezer; screens over it
    B = C.bar(K, (-x, DEEP), (1.35, DEEP), M, front=M.steel, top=M.steel, fronts='plain', things=[*[('blender', 0.40 + 0.34 * i) for i in range(5)], ('sink_steel' if False else 'sink_hand', 2.35), ('juice_dispenser', 2.95), ('juice_dispenser', 3.45), ('containers', 4.0), ('stack_lids', 4.45)])
    for z in (1.42,): D.plank(K, 'shelf', -3.3, DEEP - 0.34, z - 0.035, 1.2, DEEP, z, M.oak, 0); [heap(At(K, 0, DEEP), -2.95 + 0.62 * i, -0.18, z, k=i) for i in range(7)]
    K.put('fridge_steel', 2.20, DEEP - 0.42, h=180); C.screens(K, (-3.2, DEEP), (1.35, DEEP), 2.12, M, 4, w=1.05, h=0.60, gap=0.06); [heap(At(K, -x, 5.9, 90), 0, -0.22, 0.0 + 0.225 * i, k=(0, 3)[i]) for i in range(2)]
    # ---- before it: a cooler, two small tables by the window, round lamps
    C.grab(K, M, -x + 0.40, 2.7, 90, 1.2, M.white); [C.table(K, 't%d' % i, 2.62, y, 'table_round_small', sit=((0, 'chair_shell'), (180, 'chair_shell'))) for i, y in enumerate((1.25, 3.05))]; K.put('plant_rubber', -2.95, 0.62, h=30)
    globe = own(K, 'ja_globe', lambda Q: Q.turn('globe', [[0.16 * math.sin(math.pi * i / 7), 0.16 - 0.16 * math.cos(math.pi * i / 7)] for i in range(8)], 0, 0, 0, K.glow('#fff6e6', 2.4), 13)); [(K.put(globe, a, Y + 0.30, 2.18, solid=False), K.pipe('cord', [(a, Y + 0.30, H), (a, Y + 0.30, 2.5)], 0.004, M.white, 5, res=1), K.lamp('bulb', a, Y + 0.30, 2.32, lm=520, k=3500, r=0.16)) for a in (-2.6, -1.2, 0.2, 1.6)]
    C.panels_lit(K, [(-1.8, 1.4), (1.2, 1.4), (-1.8, 3.4), (1.2, 3.4), (-1.6, 6.1), (1.4, 6.1)], 0.6, 1.2, 2300, 3900); C.small(K, -3.2, 3.2, 0.4, 6.8, 2); C.gain(K, 0.32); C.hall(K, -3.2, 3.2)
    C.slice_of(At(K, x, 6.1, 270), 2.2, 1.72, 0.62, M.peel, M.cream, M.juice); C.slice_of(At(K, x, 6.1, 270), 3.05, 2.32, 0.30, M.lime, M.cream, M.green)
    C.serve(K, (-0.50, Y - 0.62, 0), (-0.12, Y + 0.18), (-0.55, Y + 1.15, 180), [(-2.4, Y + 1.55, 0, 'cook')], (-0.52, Y - 1.45, 0, 3), [[(2.8, Y + 0.9), (1.2, Y + 1.25), (-0.55, Y + 1.25), (-2.4, Y + 1.4)]], [[(0, 0), (0, 1.4), (-0.4, 2.4), (-0.5, 3.9), (1.5, 3.9)], [(0, 1.4), (1.7, 2.1)], [(-0.4, 2.4), (-2.3, 2.7)]]); K.mark('idle', 1.45, 3.9, h=0, role='wait', n=2)
    K.cam('a', (0.6, -2.4, 1.62), (-0.3, 4.6, 1.5), 22); K.cam('b', (2.6, 0.5, 1.62), (-1.4, 5.6, 1.35), 20)
