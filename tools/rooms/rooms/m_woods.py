# Coffee among old planks: a corner of glass in black bars, one enters through the slant; dark concrete, walls and beams of reclaimed wood, three black boards under a row of dome lamps, a black column in the middle, a cooler, a stand with bags of coffee
import math
import counters as C, dining as D, parts as P, xkit as X
from parts import At, own

H, BACK = 3.2, 9.53; x0, x1 = -4.06, 5.89      # (BACK: not deeper, or a strip of what hangs behind the neighbor's window shows before this wall)
ROOM = dict(panes=[], air=(1.0, 0.8), w=11.78, d=BACK, h=H, seed=67, outline=[[x0, 0], [4.06, 0], [x1, 1.83], [x1, BACK], [x0, BACK]], front=dict(glass=[-4.06, 4.06], sill=0.0, head=2.9, door=[3.1, 4.0], gate=dict(a=[4.08, 0.02], b=[5.24, 1.18]), hinge='l', leaves=0, wall=0.24))
LOOKS = [dict(id='woods', metal='#17181a', wood='#9a6a44', lamps=0.7)]

def build(K):
    M = C.Stuff(K, floor=('concrete_floor', dict(tint='#77736e')), ceil=('#2b2a2a', 0.9), plank=('wood_slab', dict(tint='#a96f43', turn=90)), beam=('wood_slab', dict(tint='#9c6237')), straw=('#d9bd86', 0.85), black=('#161719', 0.45), top=('#2a2725', 0.35), bag=('#2f6f6a', 0.7), hide=('leather', dict(tint='#4a3324')))
    C.shell(K, K.outline, [0, 1, 2], M.floor, M.ceil, {None: M.straw}, head=2.9); L = At(K, x0, 0, 90); C.shiplap(L, 1.9, BACK - 0.02, 0, H, M.plank, 0.19); R = At(K, 0, BACK); C.shiplap(R, x0, x1, 0, 1.42, M.plank, 0.19); C.shiplap(R, 1.9, x1, 1.42, H, M.plank, 0.19)
    for y in (2.1, 4.6, 7.1): K.box('beam', x0, y - 0.09, H - 0.24, x1, y + 0.09, H - 0.005, M.beam, 0)
    for x in (-1.6, 1.62): K.box('beam', x - 0.09, 0.1, H - 0.235, x + 0.09, BACK, H - 0.006, M.beam, 0)
    # the black column with a shelf round it
    c = (1.62, 4.6); K.box('column', c[0] - 0.24, c[1] - 0.24, 0, c[0] + 0.24, c[1] + 0.24, H, M.black, 0); K.block(c[0] - 0.24, c[1] - 0.24, c[0] + 0.24, c[1] + 0.24, H)

    # ---- the counter: planks laid, a dark top; the case with what is baked at its right end
    Y = 7.0; C.counter(K, [[x0, Y], [0.35, Y]], M, ('laid', M.plank, 0.19), M.top, z=1.06, deep=0.72, end=M.plank); A1, l1, lay = C.case(K, (0.37, Y - 0.03), (1.78, Y - 0.03), M, 0.42, 1.34, 0.78, (0.74, 1.02), kind='square'); A = At(K, 0, Y)
    for (h, d, _), n3 in zip(lay, (('pastry_muffin', 'pastry_croissant'), ('pastry_bagel', 'pastry_cinnamon'), ('pastry_cookie', 'pastry_donut'))):
        for i, n in enumerate(n3): a = 0.06 + (l1 - 0.12) * i / 2; C.tray(A1, a + 0.01, a + 0.63, d - 0.15, d + 0.15, h, M.black, 0.01); C.rows(A1, n, a + 0.02, a + 0.62, d, h + 0.006, 5, deep=2, step=0.14)
    [A.put(n, a, b, 1.06, h, solid=False) for n, a, b, h in (('till', -0.62, 0.44, 0), ('card_reader', -0.80, 0.16, 190), ('tip_jar', -0.30, 0.18, 180), ('espresso_machine', -2.05, 0.38, 0), ('coffee_grinder', -2.64, 0.42, 0), ('coffee_grinder', -1.46, 0.42, 0), ('stack_paper_cups', -3.2, 0.44, 180), ('stack_lids', -3.55, 0.44, 180), ('jar_cookies', 0.12, 0.40, 180))]; A.put('stack_cups', -2.05, 0.38, 1.502, 180, solid=False)
    C.bar(K, (x0, BACK), (1.75, BACK), M, front=M.black, top=M.top, fronts=[(0.62, 'pair')] * 9, things=[('sink_hand', 0.5), ('syrup_bottles', 1.1), ('syrup_bottles', 1.5), ('blender', 2.0), ('blender', 2.3), ('coffee_brewer', 2.9), ('coffee_brewer', 3.35), ('microwave', 4.2), ('containers', 5.1)])
    [D.picture(K, 'board', 'board%d' % i, (-3.55 + 1.62 * i, BACK), (-2.45 + 1.62 * i, BACK), 1.55, 2.62, 0.02, frame=M.beam, wide=0.05, deep=0.035) for i in range(3)]; lamp = C.dome(K, 'wo_dome', M.black, M.snow, 0.13, 0.13)
    for i in range(6): a = -3.55 + 0.98 * i; K.put(lamp, a, BACK - 0.42, 2.72, solid=False); K.pipe('arm', [(a, BACK, 2.98), (a, BACK - 0.30, 3.0), (a, BACK - 0.42, 2.94), (a, BACK - 0.42, 2.88)], 0.009, M.black, 6, res=3); K.lamp('spot', a, BACK - 0.42, 2.76, lm=420, k=2800, deg=105, r=0.05, aim=(a, BACK - 0.12, 1.9))

    # ---- a cooler, a stand of three round shelves with bags, plants
    K.put('fridge_glass', 2.32, BACK - 0.40, h=180); stand = own(K, 'wo_stand', lambda Q: (Q.turn('foot', [[0.24, 0.0], [0.24, 0.02]], 0, 0, 0, M.black, 14), Q.box('post', -0.025, -0.025, 0.02, 0.025, 0.025, 1.45, M.black, 0, 2), [Q.turn('shelf', [[r, z - 0.03], [r, z]], 0, 0, 0, M.beam, 16) for z, r in ((0.42, 0.34), (0.82, 0.30), (1.20, 0.26))])); s = (3.0, 5.9) if False else (0.55, 5.2); K.put(stand, *s); K.block(s[0] - 0.3, s[1] - 0.3, s[0] + 0.3, s[1] + 0.3, 1.4)
    for z, r in ((0.42, 0.26), (0.82, 0.22), (1.20, 0.17)): n = round(r * 30); [K.put('coffee_bag', s[0] + r * math.sin(t), s[1] + r * math.cos(t), z, h=math.degrees(t), solid=False) for t in [math.tau * i / n for i in range(n)]]
    K.put('plant_rubber', -3.55, 2.35, h=50); [K.put('plant_trail', x, BACK - 0.2, 1.5, h=180, solid=False) for x in (3.4, 4.9)] if D.have('plant_trail') else None

    # ---- some twenty seats along the glass, a long table for six in the middle
    for i, y in enumerate((2.95, 4.7, 6.45, 8.2)): C.table(K, 'g%d' % i, x1 - 0.62, y, 'table_square', r=0.35, sit=((0, 'chair_wood'), (180, 'chair_wood')))
    for i, x in enumerate((-3.05, -1.3, 0.45, 2.2)): C.table(K, 'm%d' % i, x, 0.72, 'table_square', r=0.35, turn=90, sit=((90, 'chair_wood'), (270, 'chair_wood')))
    T = At(K, -1.35, 3.55); T.box('top', -1.1, -0.42, 0.70, 1.1, 0.42, 0.75, M.beam, 0); [T.box('leg', s_ * 0.92 - 0.035, t_ * 0.30 - 0.035, 0, s_ * 0.92 + 0.035, t_ * 0.30 + 0.035, 0.70, M.black, 0, 2) for s_ in (-1, 1) for t_ in (-1, 1)]; T.block(-1.1, -0.42, 1.1, 0.42, 0.75); K.mark('table', -1.35, 3.55, 0.75, id='long', w=2.2, d=0.84); [D.seat(K, 'chair_wood', -1.35 + dx, 3.55 - s_ * 0.42, 0 if s_ > 0 else 180, 'long', 0.24, at=(-1.35 + dx, 3.55 - s_ * 1.30)) for s_ in (1, -1) for dx in (-0.7, 0.0, 0.7)]
    [D.pendant(K, 'pendant_bulb', x, y, 2.18, lm=380, k=2600, lamp='bulb') for x, y in ((-2.0, 3.55), (-1.35, 3.55), (-0.7, 3.55), (-3.05, 0.72), (-1.3, 0.72), (0.45, 0.72), (2.2, 0.72), *[(x1 - 0.62, y) for y in (2.95, 4.7, 6.45, 8.2)])]
    C.cans(K, C.grid(-3.8, 5.0, 1.2, 6.4, 4, 3) + C.grid(-3.6, 1.6, 7.9, 9.0, 3, 1), lm=900, k=3000); C.small(K, -3.8, 5.4, 1.0, 9.0, 2); C.gain(K, 1.8); C.hall(K, -4.0, 4.0); C.hall_at(K, (4.06, 0), (x1, 1.83)); C.hall_at(K, (x1, 2.0), (x1, 9.3))
    C.serve(K, (-0.60, Y - 0.62, 0), (0.0, Y + 0.16), (-0.62, Y + 1.12, 180), [(-2.05, Y + 1.12, 180, 'barista')], (-1.42, Y - 0.66, 90, 3), [[(-3.2, Y + 1.2), (-2.05, Y + 1.15), (-0.62, Y + 1.15), (1.0, Y + 1.3), (2.2, 8.4)]], [[(4.6, 0.9), (3.6, 2.1), (2.9, 3.6), (2.6, 5.6), (1.0, 6.3), (-0.6, 6.3), (-3.0, 6.3)], [(3.6, 2.1), (1.0, 2.0), (-2.6, 2.0)], [(2.9, 3.6), (4.1, 4.9), (4.1, 7.8), (2.8, 7.9)], [(1.0, 2.0), (0.2, 3.9), (-0.35, 5.3), (-0.6, 6.3)]]); K.mark('idle', -2.6, 6.2, h=0, role='wait', n=2)
    K.cam('a', (6.6, -1.6, 1.62), (0.6, 5.0, 1.5), 22); K.cam('b', (3.6, 2.6, 1.62), (-1.6, 8.6, 1.4), 22)
