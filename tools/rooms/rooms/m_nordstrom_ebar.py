# The coffee bar at the doors of the department store: oak and a gray slab, white tiles, three upright screens, lamps like eggs. One steps in at the left; the long counter stands close to the line of the hall, a short one farther in, a cooler to take from beside it. The room goes on to the left behind the stone of the front
import counters as C, dining as D
from parts import At, own

DEEP, H, F = 4.6, 3.12, 1.585; L, R0 = -3.535, 1.665; s = -0.935      # F: half the opening, x = 0 in its middle; L, R0: the side walls; s: from the middle of the room to the middle of the opening
ROOM = dict(panes=[], air=(1.0, 0.8), w=7.1, d=DEEP, h=H, seed=3, outline=[[L, 0], [-F, 0], [F, 0], [R0, 0], [R0, DEEP], [L, DEEP]], front=dict(glass=[-F, F], sill=0.0, head=2.95, door=[-1.535, -0.535], gates=[dict(a=[-F + 0.05, 0], b=[F - 0.05, 0])], hinge='l', leaves=0, wall=0.24))
LOOKS = [dict(id='nordstrom_ebar')]

def build(K):
    M = C.Stuff(K, oak=('wood_oak', dict(tint='#f4d3a2', rough=0.9)), slab=('#7f807e', 0.28), tile=('tile_finger', dict(tint='#fbfaf6', turn=90)), floor=('tile_jura', dict(tint='#f8e8cf')), wall=('#e9e7e2', 0.8), gray=('#a9a8a4', 0.8), ceil=('#f1efea', 0.9))
    C.shell(K, K.outline, [1], M.floor, M.ceil, {None: M.wall, 4: M.tile}, head=2.95); K.box('bulk', L, 2.75, 2.28, s - 0.42, DEEP - 0.01, H, M.gray)      # (the gray box hangs over the way to the back)

    # ---- the long counter with frosted glass, the short one behind it, a low gate between them
    Y, S = 0.95, 2.35; C.counter(K, [[s + 0.45, Y], [R0, Y]], M, ('boards', M.oak, 0.14), M.slab, z=1.06, deep=0.70, toe=0.12, toe_mat=M.gray, end=M.oak); C.counter(K, [[s - 1.1, S], [s + 0.45, S]], M, ('boards', M.oak, 0.14), M.slab, z=0.92, deep=0.70, toe=0.12, toe_mat=M.gray, end=M.oak); K.box('gate', s + 0.46, Y + 0.72, 0.12, s + 0.50, S - 0.02, 0.92, M.oak, 0); K.block(s + 0.44, Y + 0.7, s + 0.52, S, 0.95)
    C.guard(K, [[s + 1.36, Y], [R0, Y]], M, 1.06, 1.56, out=0.30, every=1.24, frost=0.30); A, B = At(K, s, Y), At(K, s, S)
    for n, a, b, c, h in (('till', 0.98, 0.46, 0, 0), ('card_reader', 1.20, 0.16, 0, 190), ('tip_jar', 0.56, 0.52, 0, 180), ('succulent', 0.60, 0.30, 0, 180), ('coffee_grinder', 1.48, 0.52, 0, 0), ('espresso_machine', 2.02, 0.52, 0, 0), ('stack_cups', 2.02, 0.52, 0.432, 0), ('stack_lids', 2.48, 0.50, 0, 180)): A.put(n, a, b, 1.06 + c, h, solid=False)
    for n, a, b, c, h in (('basket_wicker', -0.84, 0.34, 0, 170), ('fruit_lime', -0.91, 0.33, 0.014, 20), ('fruit_lime', -0.78, 0.40, 0.014, 90), ('fruit_pear', -0.82, 0.27, 0.012, 140), ('fruit_lime', -0.85, 0.36, 0.055, 200), ('basket_bread', -0.40, 0.32, 0, 180), ('fruit_banana', -0.40, 0.30, 0.027, 200), ('toaster_oven', 0.10, 0.44, 0, 180)): B.put(n, a, b, 0.92 + c, h, solid=False)
    C.grab(K, M, s - 1.64, 2.72, 180, 1.0)

    # ---- the back wall: screens, two oak shelves with tins and bottles to their right, a work bench under them
    C.screens(K, (s - 0.92, DEEP), (s + 1.16, DEEP), 1.62, M, 3, w=0.56, h=1.05, gap=0.05); R = At(K, s, DEEP); tin, flask = C.canned(K, M, 'eb_tin', M.ink, M.black, 0.045, 0.12), C.canned(K, M, 'eb_flask', K.paint('#e9e6de', 0.35), M.oak, 0.036, 0.19)
    for z, n in ((2.05, tin), (1.62, flask)): D.plank(K, 'shelf', s + 1.28, DEEP - 0.24, z - 0.04, s + 2.56, DEEP, z, M.oak, 0); C.rows(R, n, 1.34, 2.5, -0.12, z, 8, jit=0.004)
    C.bar(K, (s - 0.95, DEEP), (R0, DEEP), M, front=M.oak, top=M.slab, fronts='plain', things=[('coffee_brewer', 0.35), ('stack_paper_cups', 0.85), ('syrup_bottles', 1.3), ('blender', 1.72), ('juice_dispenser', 2.18), ('milk_jug', 2.52), ('sink_hand', 3.05)]); K.box('kdoor', s - 2.10, DEEP - 0.02, 0, s - 1.27, DEEP, 2.1, M.gray, 0)

    # ---- three lamps like eggs over the long counter, small ones in the ceiling
    egg = own(K, 'eb_egg', lambda A: (A.turn('egg', [[0.03, 0.003], [0.078, 0.035], [0.098, 0.09], [0.092, 0.15], [0.03, 0.245]], 0, 0, 0, K.glow('#ffe2b4', 3.4), 14), A.turn('cap', [[0.034, 0.235], [0.034, 0.30], [0.012, 0.31], [0.012, 0.36]], 0, 0, 0, M.brass, 8)))
    for q in (s + 0.80, s + 1.52, s + 2.24): K.put(egg, q, Y + 0.38, 2.05, solid=False); K.pipe('cord', [(q, Y + 0.38, H), (q, Y + 0.38, 2.4)], 0.004, M.brass, 5, res=1); K.lamp('bulb', q, Y + 0.38, 2.0, lm=420, k=2800, r=0.09)
    C.cans(K, C.grid(s - 2.4, s + 2.4, 0.4, 4.2, 3, 3), lm=1050, k=3900); C.small(K, s - 2.4, s + 2.4, 0.3, 4.3, 1); C.gain(K, 0.6); C.hall(K, -F, F)

    C.serve(K, (s + 0.90, Y - 0.60, 0), (s + 0.72, Y + 0.18), (s + 1.02, Y + 1.06, 180), [(s + 1.98, Y + 1.06, 180, 'barista')], (s + 0.10, Y - 0.55, 90, 3), [[(s + 1.02, 2.02), (s + 1.98, 2.02), (s + 2.1, 3.45), (s + 0.3, 3.5), (s - 1.7, 3.5), (s - 1.68, 4.3)]], [[(s - 0.1, 0), (s - 0.1, 0.35), (s - 0.15, 1.72)], [(s - 0.1, 0.35), (s + 0.90, 0.36), (s + 2.0, 0.36)]], z=1.06); K.mark('idle', s - 0.35, 1.70, h=0, role='wait', n=1)
    K.cam('a', (s + 0.5, -2.7, 1.6), (s + 0.95, 2.6, 1.42), 24); K.cam('b', (s - 1.9, 0.6, 1.62), (s + 1.5, 3.0, 1.2), 20)
