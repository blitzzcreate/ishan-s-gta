# Lemon tea in a long flat store behind glass: white, wooden blocks with small plants on the wall, a row of thin lamps along the panes, brass and black in turns; stools at a ledge on the left, the counter with its steel urns on the right
import math
import counters as C, dining as D, parts as P
from parts import At, own

H, BACK = 3.1, 3.68      # (BACK: not deeper, or a strip of what hangs behind the neighbor's window shows before this wall)
ROOM = dict(panes=[], air=(1.0, 0.8), w=17.8, d=3.8, h=H, seed=41, outline=[[-6.54, 0], [6.74, 0], [6.74, BACK], [-8.9, BACK], [-8.9, 2.83], [-7.98, 2.83], [-6.54, 1.39]], front=dict(glass=[-6.54, 6.54], sill=0.0, head=2.9, door=[2.6, 4.2], hinge='l', leaves=0, wall=0.24))

LOOKS = [dict(id='happy_lemon')]

def build(K):
    M = C.Stuff(K, floor=('concrete_floor', dict(plain=1, tint='#cfccc5')), ceil=('#f7f6f2', 0.9), wall=('#f7f5ef', 0.8), yellow=('#f4cf1c', 0.45), ash=('wood_ash', dict(tint='#ecd2a6')), block=('wood_oak', dict(tint='#c98f56')), pearl=('#1d100c', 0.2), lemon=('#f6d63a', 0.5), jelly=('#f3efe2', 0.3), tea=('#a8531c', 0.25))
    C.shell(K, K.outline, [0, 5, 6], M.floor, M.ceil, M.wall, head=2.9)

    # ---- the counter along the back wall, white with a yellow edge
    Y = 2.37; C.counter(K, [[1.2, Y], [6.2, Y]], M, ('laid', M.white, 0.24), M.snow, deep=0.62, toe_mat=M.yellow, end=M.white, band=[(0.955, 1.0, M.yellow)]); A = At(K, 0, Y); u, s = C.urn(K, M), C.sealer(K, M)
    [A.put(n, a, b, 1.05, h, solid=False) for n, a, b, h in (('till_shop', 2.75, 0.40, 0), ('card_reader', 2.52, 0.14, 190), ('menu_stand', 2.05, 0.18, 180), (s, 4.55, 0.36, 180), ('stack_paper_cups', 4.92, 0.40, 180), ('stack_lids', 5.22, 0.40, 180), ('straws', 3.55, 0.20, 180), ('napkin_dispenser', 3.78, 0.20, 180), ('tip_jar', 3.06, 0.16, 180))]; C.guard(K, [[4.25, Y], [6.18, Y]], M, 1.05, 1.44, out=0.04, every=0.97)
    for i, m in enumerate((M.pearl, M.jelly, M.lemon, M.pearl)): b = At(K, 5.42 + 0.17 * i, Y + 0.40, 180, 1.05); b.box('bin', -0.075, -0.13, 0, 0.075, 0.13, 0.06, M.steel, 0); b.quad('in', [(-0.066, -0.121, 0.0605), (0.066, -0.121, 0.0605), (0.066, 0.121, 0.0605), (-0.066, 0.121, 0.0605)], m)
    # lemons in a glass jar and in a bowl; the wall bench behind with the urns
    lemon = [(1.42, 0.30), (1.50, 0.36), (1.38, 0.40), (1.46, 0.43), (1.44, 0.355)]; A.put('bowl_wood', 1.44, 0.36, 1.05, 180, solid=False); [A.put('fruit_lemon', a, b, 1.075 + (0.05 if i == 4 else 0), 50 * i, solid=False) for i, (a, b) in enumerate(lemon)]
    R = At(K, 0, BACK); D.plank(K, 'ledge', 4.0, BACK - 0.30, 1.36, 6.6, BACK, 1.40, M.ash, 0); [R.put(u, 4.35 + 0.34 * i, -0.16, 1.40, 180, solid=False) for i in range(3)]; C.rows(R, ['jar_beans', 'stack_paper_cups', 'jar_beans'], 5.35, 6.5, -0.15, 1.40, 4, jit=0.0); C.screens(K, (0.75, BACK), (4.05, BACK), 2.12, M, 3, w=1.05, h=0.60, gap=0.05); K.put('blender', 5.95, Y + 0.32, 1.05, h=0, solid=False)

    # ---- the wall: blocks of wood, each with a small plant and its own light; a big slice of lemon drawn in one line
    P_ = ('succulent', 'plant_small_b', 'plant_small_d')
    for i, (a, z) in enumerate(((-6.1, 1.95), (-5.2, 1.75), (-4.3, 1.98), (-3.4, 1.78), (-2.5, 1.96), (-1.6, 1.76))): R.box('block', a - 0.075, -0.05, z - 0.20, a + 0.075, 0, z + 0.22, M.block, 0); R.box('foot', a - 0.075, -0.16, z - 0.20, a + 0.075, -0.05, z - 0.175, M.block, 0); R.put(P_[i % 3], a, -0.105, z - 0.175, 180 + 40 * i, 0.8, solid=False)
    c = (0.0, 1.75); C.line(R, 'slice', [(c[0] + 0.42 * math.cos(t), c[1] + 0.42 * math.sin(t)) for t in [math.tau * i / 30 for i in range(30)]], 0.012, M.yellow, -0.008, True); [C.line(R, 'slice', [(c[0] + 0.07 * math.cos(t), c[1] + 0.07 * math.sin(t)), (c[0] + 0.33 * math.cos(t), c[1] + 0.33 * math.sin(t))], 0.008, M.yellow, -0.008) for t in [math.tau * i / 8 for i in range(8)]]

    # ---- a ledge with stools along the glass, two small tables
    B = At(K, 0, 0.10); B.box('ledge', -6.2, 0, 1.0, -1.9, 0.34, 1.045, M.ash, 0); [B.box('leg', a - 0.02, 0.15, 0, a + 0.02, 0.19, 1.0, M.black, 0, 2) for a in (-6.0, -4.05, -2.1)]; B.block(-6.2, 0, -1.9, 0.34, 1.05); K.mark('table', -4.05, 0.27, 1.045, id='win', w=4.3, d=0.34)
    [D.seat(K, 'stool_metal', a, 0.44, 180, 'win', 0.24, plate=0.17, sort='stool', at=(a, 1.28)) for a in (-5.8, -5.1, -4.4, -3.7, -3.0, -2.3)]; [C.table(K, 't%d' % i, a, 2.75, 'table_round_small', sit=((90, 'chair_shell'), (270, 'chair_shell'))) for i, a in enumerate((-5.6, -3.4))]
    cone = lambda n, m: own(K, n, lambda Q: (Q.turn('cone', [[0.062, 0.0], [0.016, 0.17], [0.014, 0.20]], 0, 0, 0, m, 12), Q.turn('in', [[0.062, 0.0], [0.014, 0.165]][::-1], 0, 0, 0, M.white, 12), Q.turn('bulb', [[0.014, 0.012], [0.018, 0.04]], 0, 0, 0, K.glow('#ffe9c4', 10), 7)))
    c1, c2 = cone('hl_cone', M.brass), cone('hl_cone_b', M.black); [(K.put((c1, c2)[i % 2], a, 0.62, 1.92, solid=False), K.pipe('cord', [(a, 0.62, H), (a, 0.62, 2.12)], 0.003, M.black, 4, res=1), i % 2 == 0 and K.lamp('spot', a, 0.62, 1.95, lm=420, k=3000, deg=95, soft=0.8, r=0.03)) for i, a in enumerate([-6.0 + 0.88 * j for j in range(10)] + [4.9, 5.8])]
    lens = K.glow('#fff0d8', 10); P.track(K, (-6.4, 2.35), (0.6, 2.35), H - 0.08, [((i + 0.5) / 6, [-6.1 + 0.9 * i, BACK, 1.9], 1.0, 34) for i in range(6)] + [(0.99, [0.0, BACK, 1.8], 1.0, 44)], M.white, lens, lm=620, k=3300); C.cans(K, C.grid(-6.4, 6.6, 0.8, 2.2, 6, 1) + C.grid(1.2, 6.6, 2.9, 3.4, 3, 1), lm=900, k=3900); C.small(K, -6.4, 6.6, 0.6, 3.4, 2); C.gain(K, 0.7); C.hall(K, -6.4, 6.4)
    C.serve(K, (2.95, Y - 0.62, 0), (3.30, Y + 0.18), (2.75, Y + 0.95, 180), [(4.6, Y + 0.95, 180, 'barista')], (2.05, Y - 0.66, 90, 3), [[(6.45, 3.35), (4.6, Y + 0.98), (2.75, Y + 0.98), (1.6, Y + 0.98)]], [[(3.4, 0), (3.2, 1.0), (2.95, 1.7)], [(3.2, 1.0), (0.2, 1.45), (-2.0, 1.5), (-4.5, 1.6), (-6.4, 2.1)], [(2.95, 1.7), (5.4, 1.6)]]); K.mark('idle', 5.0, 1.62, h=0, role='wait', n=2)
    K.cam('a', (0.4, -3.4, 1.62), (1.2, 2.6, 1.55), 20); K.cam('b', (3.6, 0.5, 1.62), (-3.0, 2.6, 1.5), 20); K.cam('c', (0.2, 0.8, 1.62), (4.6, 3.0, 1.3), 22)
