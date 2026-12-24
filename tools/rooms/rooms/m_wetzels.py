# Pretzels and dogs in dough between two yellow cheeks: blue tile under a white top, five screens in one row on an orange wall
import math
import counters as C, dining as D
from parts import At, own

H, BACK = 3.1, 4.2
ROOM = dict(panes=[], air=(1.0, 0.8), w=6.7, d=4.3, h=H, seed=17, front=dict(glass=[-3.3, 3.3], sill=0.0, head=3.0, door=[-0.5, 0.5], hinge='l', leaves=0, counter=1, wall=0.24))

LOOKS = [dict(id='wetzels')]

def build(K):
    M = C.Stuff(K, floor=('tile_quarry', dict(tint='#b9a08c')), ceil=('#f5f4f0', 0.9), yellow=('#f6c21c', 0.5), orange=('#e8742a', 0.6), blue=('tile_subway', dict(tint='#2f64c0')), white=('#f5f3ee', 0.45), deep=('#22489a', 0.4)); x = 3.3
    C.shell(K, [[-x, 0], [x, 0], [x, BACK], [-x, BACK]], [0], M.floor, M.ceil, {None: M.yellow, 2: M.orange}, head=3.0)

    # ---- the counter; at its right end a low gate
    Y = 0.9; C.counter(K, [[-x, Y], [2.45, Y]], M, M.blue, M.quartz, deep=0.70, toe_mat=M.steel, end=M.white, band=[(0.90, 0.935, M.yellow)]); K.box('gate', 2.48, Y + 0.05, 0.12, x, Y + 0.09, 0.95, M.deep, 0); K.block(2.45, Y, x, Y + 0.12, 1.0); A = At(K, 0, Y)
    C.put_warmer(A, -2.35, 0.36, 1.05, M, 0.92, lm=260); C.put_warmer(A, -1.38, 0.36, 1.05, M, 0.92, lm=260); C.guard(K, [[-0.80, Y], [0.95, Y]], M, 1.05, 1.46, out=0.05, every=0.9)
    if D.have('pastry_pretzel'):
        for a0 in (-2.35, -1.38):
            for s in (0.05, 0.30): dogs = a0 > -2 and s < 0.2 and D.have('pastry_dog'); [A.put('pastry_dog' if dogs else 'pastry_pretzel', a0 - 0.34 + 0.17 * i, 0.24 + 0.075 * j, 1.05 + s + 0.002, 180 + (i * 37 + j * 5) % 9, solid=False) if dogs else A.put('pastry_pretzel', a0 - 0.36 + 0.144 * i, 0.27 + 0.15 * j, 1.05 + s + 0.014, 180 + (i * 37 + j * 5) % 11, solid=False, tilt=(18, 0)) for j in range(4 if dogs else 2) for i in range(5 if dogs else 6)]      # (full from side to side, two rows leaning one before the other)
    C.tray(A, -0.74, 0.04, 0.12, 0.56, 1.05, M.steel); C.tray(A, 0.10, 0.88, 0.12, 0.56, 1.05, M.steel); C.rows(A, 'pastry_pretzel' if D.have('pastry_pretzel') else 'pastry_bagel', -0.71, 0.01, 0.34, 1.058, 5, deep=3, step=0.137, turn=9); C.rows(A, 'pastry_dog' if D.have('pastry_dog') else 'pastry_donut', 0.12, 0.86, 0.34, 1.058, 8, deep=3, step=0.14, h=90, turn=6)
    for n, a, b, h in (('till_shop', 1.45, 0.44, 0), ('card_reader', 1.22, 0.16, 190), ('tip_jar', 1.02, 0.62, 180), ('napkin_dispenser', 1.95, 0.40, 180), ('straws', 2.20, 0.34, 180), ('squeeze_row', 2.30, 0.56, 180)): A.put(n, a, b, 1.05, h, solid=False)
    [D.have('food_bites') and A.put('food_bites', 1.00 + 0.10 * i, 0.22 + 0.07 * (i % 2), 1.05, solid=False) for i in range(1)]

    # ---- behind: five screens, ovens, lemonade, the table where the dough is twisted
    C.screens(K, (-2.75, BACK), (2.75, BACK), 2.0, M, 5, w=1.0, h=0.58, gap=0.06); K.put('oven_deck', -2.45, BACK - 0.56, h=180); K.put('oven_deck', -1.12, BACK - 0.56, h=180); R = At(K, 0, BACK); R.box('band', -x, -0.012, 1.90, x, 0, 1.94, M.yellow, 0)
    C.bar(K, (-0.40, BACK), (x, BACK), M, front=M.steel, top=M.steel, fronts='plain', things=[('juice_dispenser', 0.35), ('juice_dispenser', 0.85), ('stack_paper_cups', 1.25), ('stack_lids', 1.50), ('soda_fountain', 2.05), ('sink_hand', 2.85), ('containers', 3.35)]); K.put('prep_table', -0.2, 2.72, h=0); K.put('sack_flour', 2.95, 2.4, h=250)
    [K.lamp('panel', a, BACK - 0.5, H - 0.03, lm=650, k=3600, w=1.6, d=0.05, aim=(a, BACK, 1.6)) for a in (-1.7, 1.7)]; C.cans(K, C.grid(-3.1, 3.1, 0.2, 4.0, 5, 3), lm=760, k=3700); C.small(K, -3.0, 3.0, 0.6, 4.0, 2); C.gain(K, 0.75); C.hall(K, -3.3, 3.3)
    C.serve(K, (1.42, Y - 0.60, 0), (1.38, Y + 0.22), (1.45, 2.05, 180), [(-0.9, 2.05, 180, 'server')], (0.4, 0.05, 90, 3), [[(2.85, 2.0), (1.45, 2.1), (-0.9, 2.05), (-2.7, 2.1)], [(1.45, 2.1), (1.4, 3.1), (0.95, 3.22)]], [[(-2.8, 0.2), (0.4, 0.2), (2.8, 0.2)]]); K.mark('idle', 2.6, 0.1, h=0, role='wait', n=2)
    K.cam('a', (-1.2, -3.6, 1.62), (0.3, 3.0, 1.5), 22); K.cam('b', (2.9, -0.6, 1.62), (-1.0, 2.6, 1.3), 20)
