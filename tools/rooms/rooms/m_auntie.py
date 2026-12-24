# Pretzels at the head of the escalator: one orders from the hall, round a cut corner. White tile with a blue band, glass before the table where the dough is rolled, dark blue enamel lamps, the oven under four black screens
import math
import counters as C, dining as D
from parts import At, own

H, BACK = 2.95, 3.4
ROOM = dict(panes=[], air=(1.0, 0.8), w=9.3, d=3.5, h=H, seed=9, outline=[[-2.43, 0], [2.44, 0], [3.68, 1.22], [4.63, 1.22], [4.63, BACK], [-2.43, BACK]], front=dict(glass=[-2.43, 2.44], sill=0.0, head=2.8, door=[-0.5, 0.5], hinge='l', leaves=0, counter=1, wall=0.24))

LOOKS = [dict(id='auntie')]

def build(K):
    M = C.Stuff(K, floor=('tile_quarry', dict(tint='#c9b7a4')), wall=('tile_subway', dict(tint='#f6f4ee')), ceil=('#f4f3ef', 0.9), blue=('#1f3a7a', 0.32), tile=('tile_subway', dict(tint='#fbfaf5')), sand=('#c48a4c', 0.9), dough=('#efdcb4', 0.75), flour=('#fbf8ef', 0.95), pin=('wood_ash', dict(tint='#d9b27c')), plain=('#f3f1ea', 0.85))
    C.shell(K, K.outline, [0, 1], M.floor, M.ceil, {None: M.wall, 5: M.plain}, head=2.8)

    # ---- the counter goes round the corner; its left end is a gate
    path = [[-1.72, 0.30], [2.318, 0.30], [3.47, 1.433]]; C.counter(K, path, M, M.tile, M.quartz, deep=0.68, band=[(0.66, 0.78, M.blue)], toe_mat=M.steel); K.box('gate', -2.42, 0.34, 0.12, -1.74, 0.385, 0.95, M.blue, 0); K.block(-2.43, 0.3, -1.7, 0.42, 1.0)
    C.guard(K, [[0.30, 0.30], [2.318, 0.30], [3.47, 1.433]], M, 1.05, 1.52, out=0.06, every=1.1); A = At(K, 0, 0.30); B = C.run(K, path[1], path[2])
    # where the dough is rolled: flour, ropes of dough, one twist half made, the pin; finished ones on a sheet round the corner
    A.quad('flour', [(0.55 + 0.62 * math.cos(t) * (1 + 0.18 * math.sin(3 * t)), 0.36 + 0.21 * math.sin(t) * (1 + 0.15 * math.cos(4 * t)), 1.0512) for t in [math.tau * i / 26 for i in range(26)]], M.flour); [A.pipe('rope', [(0.10 + 0.05 * i, 0.22 + 0.075 * i, 1.065), (0.45, 0.225 + 0.075 * i, 1.066), (0.95 - 0.06 * i, 0.215 + 0.08 * i, 1.065)], 0.0135, M.dough, 8, 3) for i in range(3)]
    A.pipe('twist', [(1.42 + x * 1.25, 0.36 + y * 1.25, 1.066 + (0.012 if i % 9 == 4 else 0)) for i, (x, y) in enumerate(C.pretzel(0.001, 1)[10:])], 0.0135, M.dough, 7, 1); A.turn('pin', [[0.0, -0.24], [0.013, -0.24], [0.013, -0.15], [0.027, -0.145], [0.027, 0.145], [0.013, 0.15], [0.013, 0.24], [0.0, 0.24]], 1.42, 0.55, 1.079, M.pin, 12, 0); A.turn('lump', [[0.0, 0.0], [0.09, 0.0], [0.105, 0.03], [0.075, 0.07], [0.0, 0.085]], 1.93, 0.40, 1.05, M.dough, 16)
    C.tray(B, 0.22, 1.42, 0.12, 0.56, 1.05, M.steel); C.rows(B, 'pastry_pretzel' if D.have('pastry_pretzel') else 'pastry_bagel', 0.24, 1.40, 0.34, 1.057, 8, deep=3, step=0.137, turn=9)
    # a warmer beside the register, cups of bites
    C.put_warmer(A, -0.10, 0.40, 1.05, M, 0.62); [D.have('pastry_pretzel') and A.put('pastry_pretzel', -0.315 + 0.143 * i, 0.32 + 0.15 * j, 1.05 + s + 0.012, 180 + (9 * i + 5 * j) % 13, solid=False, tilt=(16, 0)) for s in (0.05, 0.30) for j in range(2) for i in range(4)]; [D.have('food_bites') and A.put('food_bites', -0.62 + 0.10 * i, 0.20 + 0.08 * (i % 2), 1.05, solid=False) for i in range(2)]
    for n, a, b, h in (('till_shop', -1.05, 0.42, 0), ('card_reader', -0.92, 0.16, 200), ('tip_jar', -1.42, 0.24, 180), ('napkin_dispenser', -1.52, 0.46, 180)): A.put(n, a, b, 1.05, h, solid=False)

    # ---- behind: screens, the oven, lemonade, a sink; three ears of wheat painted on the left wall
    C.screens(K, (-1.95, BACK), (2.45, BACK), 1.98, M, 4, w=0.95, h=0.54, gap=0.14); K.put('oven_deck', 1.55, BACK - 0.55, h=180); K.put('range_hood', 1.55, BACK - 0.50, 1.80, h=180, solid=False) if False else None
    C.bar(K, (-2.43, BACK), (0.85, BACK), M, front=M.steel, top=M.steel, fronts='plain', things=[('sink_hand', 0.42), ('stack_paper_cups', 0.85), ('juice_dispenser', 1.35), ('juice_dispenser', 1.85), ('stack_lids', 2.28), ('containers', 2.75)]); K.put('prep_table', 3.35, BACK - 0.42, h=180); K.put('mixer', 3.05, BACK - 0.40, 0.90, h=180, solid=False); K.put('sack_flour', 4.25, BACK - 0.45, h=200)
    L = At(K, -2.43, 0, 90); [C.wheat(L, 1.72 + u, 1.08, h, M.sand, lean=q) for u, h, q in ((-0.30, 1.15, -12), (0.0, 1.35, 0), (0.30, 1.15, 12))]; K.box('line', -2.43, 0.0, 0.92, -2.424, BACK, 1.0, M.blue)

    lamp = C.dome(K, 'au_dome', M.blue, M.snow, 0.19, 0.20); [C.drop(K, lamp, x, 0.62, 1.98, lm=620, k=3000) for x in (-1.35, 0.35, 2.02)]
    C.cans(K, C.grid(-2.4, 4.4, 1.2, 3.3, 5, 2), lm=800, k=3700); K.lamp('panel', 0, 0.22, H - 0.14, lm=1300, k=3700, w=4.6, d=0.08); C.small(K, -2.3, 4.5, 1.1, 3.3, 2); C.gain(K, 0.65); C.hall(K, -2.4, 3.6)
    C.serve(K, (-0.60, -0.42, 0), (-0.62, 0.52), (-0.95, 1.30, 180), [(1.0, 1.32, 180, 'cook')], (-1.45, -0.62, 90, 3), [[(-2.08, 0.75), (-2.08, 1.42), (-0.95, 1.4), (1.0, 1.4), (2.3, 1.8), (3.0, 2.3)], [(-0.95, 1.4), (0.2, 2.1), (1.5, 1.85)]]); K.mark('idle', 1.3, -0.62, h=0, role='wait', n=2)
    K.cam('a', (-1.3, -3.2, 1.62), (0.7, 1.9, 1.45), 24); K.cam('b', (3.9, -2.2, 1.62), (0.4, 2.0, 1.4), 24)
