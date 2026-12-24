# Coffee behind a screen of walnut slats: a long counter in a flat curve, its front of upright slats with a line of warm light under the stone, a bulkhead of walnut boards in the same curve over it, sand-colored plaster and small tiles
import math
import counters as C, dining as D, parts as P, xkit as X
from parts import At, own

W, DEEP, H = 11.08, 8.0, 3.4; x = W / 2
ROOM = dict(panes=[], air=(1.0, 0.8), w=W, d=DEEP, h=H, seed=31, outline=[[-x, 0], [-2.6, 0], [3.5, 0], [x, 0], [x, DEEP], [-x, DEEP]], front=dict(glass=[-2.6, 3.5], sill=0.0, head=3.0, door=[-1.05, 3.4], hinge='l', leaves=0, wall=0.24))

LOOKS = [dict(id='starbucks', lamps=1.1, warm='#ffd4ab')]      # (warm: golden, as one sees it from the hall; the page takes part of the warm light for white)

def build(K):
    M = C.Stuff(K, lit='#ffcd8e', floor=('tile_jura', dict(tint='#fbf4e8')), ceil=('#f3ece0', 0.9), plaster=('plaster_lime', dict(tint='#efdcbd')), walnut=('wood_walnut', dict(tint='#ffe9d2')), dark=('#3a2a20', 0.8), sand=('tile_finger', dict(tint='#f0dcba')), top=('#e9e1d2', 0.22), cup=('#f7f5ef', 0.5), hide=('leather', dict(tint='#7b5a40')), oak=('wood_oak', dict(tint='#d6a878')))
    C.shell(K, K.outline, [1], M.floor, M.ceil, {None: M.plaster, 4: M.sand, 0: M.walnut}, head=3.0)

    # ---- the counter: a flat curve that comes toward one at the left, there with a case of glass in it
    q = [[-3.86, 4.22], [-3.4, 4.35], [-0.4, 5.0], [1.9, 5.3], [4.25, 5.35]]; A1, l1, lay = C.case(K, (-5.50, 3.74), (-3.88, 4.21), M, 0.42, 1.32, 0.80, (0.72, 1.0), body=M.dark, kind='square'); C.counter(K, q, M, ('slats', M.walnut, M.dark, 0.036, 0.022), M.top, z=1.05, deep=0.74, r=1.2, ends=True, toe_mat=M.dark)
    C.line_of_light(K, q, M, 0.004, 0.992, 170); L = [('pastry_croissant', 'pastry_muffin', 'pastry_donut'), ('pastry_bagel', 'pastry_cookie', 'pastry_donut_choc'), ('pastry_cookie', 'pastry_croissant', 'pastry_cinnamon')]
    for (h, d, _), n3 in zip(lay, L):
        for i, n in enumerate(n3): a = 0.06 + (l1 - 0.12) * i / 3; big = 'cake' in n or 'loaf' in n; C.tray(A1, a + 0.01, a + 0.48, d - 0.15, d + 0.15, h, M.black, 0.01); C.rows(A1, n, a + 0.02, a + 0.47, d, h + 0.006, 1 if big else 3, deep=1 if big else 2, step=0.14)
    a, b = q[1], q[2]; on = lambda n, u, v, h=180, z=1.05: C.run(K, a, b).put(n, u, v, z, h, solid=False); c, d = q[2], q[3]; on2 = lambda n, u, v, h=180, z=1.05: C.run(K, c, d).put(n, u, v, z, h, solid=False); e, f = q[3], q[4]; on3 = lambda n, u, v, h=180, z=1.05: C.run(K, e, f).put(n, u, v, z, h, solid=False)
    [on(*s) for s in (('till', 1.05, 0.44, 0), ('card_reader', 0.86, 0.16, 190), ('till', 2.45, 0.44, 0), ('card_reader', 2.26, 0.16, 190), ('tip_jar', 1.45, 0.16, 180), ('menu_stand', 0.35, 0.22, 180), ('jar_cookies', 0.55, 0.50, 180), ('coffee_bag', 2.86, 0.20, 175), ('coffee_bag', 2.97, 0.21, 185))]
    [on2(*s) for s in (('espresso_machine', 0.85, 0.38, 0), ('coffee_grinder', 0.28, 0.42, 0), ('stack_cups', 0.85, 0.38, 0, 1.492), ('stack_paper_cups', 1.55, 0.50, 180), ('stack_lids', 1.95, 0.46, 180))]; [on3(*s) for s in (('espresso_machine', 0.55, 0.38, 0), ('coffee_grinder', 1.12, 0.42, 0), ('stack_paper_cups', 0.55, 0.38, 0, 1.492), ('napkin_dispenser', 1.6, 0.24, 180), ('straws', 1.85, 0.24, 180))]; [on3('food_togo', 1.42 + 0.11 * i, 0.44 + 0.05 * (i % 2)) for i in range(3)]

    # ---- the bulkhead of boards over it, light behind both of its edges, three screens on it
    B = C.aside([[-x, 3.80], *q[1:], [x, 5.35]], 0.10); [C.face(C.run(K, u, v), C.far(u, v), 2.36, 3.22, ('boards', M.walnut, 0.13)) for u, v in C.legs(B)]; X.along(At(K), 'soffit', X.way(B), [[0.0, 2.36], [0.95, 2.36], [0.95, H]], M.ceil); X.along(At(K), 'ledge', X.way(B), [[0.10, 3.22], [0.0, 3.22]], M.walnut)
    C.line_of_light(K, B, M, 0.03, 2.345, 260); C.line_of_light(K, B, M, 0.05, 3.225, 190, up=True); C.screens(K, B[1], B[2], 2.46, M, 3, w=0.98, h=0.56, gap=0.02)
    # a lower ceiling behind the front with a round edge, a line of light along it that shines on the higher one
    S = C.smooth([(-x, 1.55), (-3.4, 2.15), (-0.6, 2.55), (2.4, 2.45), (x, 2.0)], 5); z = 3.06; D.sheet(K, 'soffit', [[-x, 0.0], [x, 0.0]] + [list(q_) for q_ in S[::-1]], [], lambda u, v: (u, v, z), M.ceil, (0, 0, -1)); X.along(At(K), 'soffit_edge', X.way([list(q_) for q_ in S]), [[0.0, z], [0.0, H]], M.ceil); C.line_of_light(K, [list(q_) for q_ in S], M, -0.045, z - 0.010, 0.01, w=0.04); [K.lamp('panel', (p_[0] + q_[0]) / 2, (p_[1] + q_[1]) / 2 + 0.10, z + 0.06, lm=430 * C.far(p_, q_), k=2700, w=C.far(p_, q_), d=0.05, aim=((p_[0] + q_[0]) / 2, (p_[1] + q_[1]) / 2 + 0.8, H)) for p_, q_ in zip(S[::5], S[5::5])]
    cloud = own(K, 'sb_cloud', lambda A: [(A.turn('opal', [[r * math.sin(math.pi * i / 6), z_ - t_ * math.cos(math.pi * i / 6)] for i in range(7)], u, v, 0, K.glow('#fff0d8', 2.6), 12), A.pipe('cord', [(u, v, z_ + t_), (u, v, 1.36)], 0.004, M.brass, 5, res=1)) for u, v, z_, r, t_ in ((-0.27, 0.05, 0.21, 0.165, 0.09), (0.0, -0.04, 0.13, 0.105, 0.13), (0.20, 0.06, 0.34, 0.12, 0.11))]); K.put(cloud, 2.35, 4.95, 2.03, h=180, solid=False); [K.lamp('bulb', 2.35 + u, 4.95, 2.03 + z_, lm=360, k=2900, r=0.12) for u, z_ in ((-0.27, 0.21), (0.0, 0.13), (0.20, 0.34))]

    # ---- behind: small tiles in warm light, white cupboards above and below
    C.bar(K, (-3.7, DEEP), (4.4, DEEP), M, front=M.snow, top=M.top, fronts=[(0.62, 'pair')] * 13, things=[('coffee_brewer', 0.5), ('coffee_brewer', 0.95), ('syrup_bottles', 1.5), ('syrup_bottles', 1.9), ('blender', 2.4), ('blender', 2.7), ('microwave', 3.6), ('sink_hand', 4.4), ('stack_paper_cups', 5.1), ('milk_jug', 5.6), ('containers', 6.2), ('stack_lids', 6.9), ('toaster_oven', 7.5)]); R = At(K, 0, DEEP); C.cupboard(R, 0.2, 4.3, 1.72, 2.36, 0.34, M.snow, 10, M.gray, b=-0.34, toe=0); C.line_of_light(K, [[-3.7, DEEP - 0.30], [4.4, DEEP - 0.30]], M, 0.0, 1.70, 330, 2700, show=False)
    D.plank(K, 'shelf', -3.6, DEEP - 0.24, 1.68, 0.0, DEEP, 1.71, M.walnut, 0); C.rows(R, ['coffee_bag', 'coffee_bag', 'coffee_bag', 'jar_beans'], -3.5, -0.1, -0.12, 1.71, 16, jit=0.01); C.door(R, 4.55, 5.40, 2.1, M.walnut, M.brass, frame=M.dark)

    # ---- where one sits: a bench behind the slats, round tables; two more at the right wall
    C.bench(K, 'sb_bench', 2.9, M.hide, M.walnut, M.dark, high=0.98, channels=0.36); K.put('sb_bench', -x + 0.02, 1.86, h=90)
    [C.table(K, 's%d' % i, -4.62, y, 'table_marble', sit=((90, None), (270, 'chair_curve'))) for i, y in enumerate((1.05, 2.60))]; [C.table(K, 't%d' % i, 4.62, y, 'table_marble', sit=((0, 'chair_curve'), (180, 'chair_curve')) if i else ((90, 'chair_curve'), (180, 'chair_curve'))) for i, y in enumerate((1.05, 3.1))]; K.put('plant_rubber', 5.0, 0.45, h=40)
    C.ropes(K, [(-0.25, 1.20), (-0.30, 2.35), (-0.35, 3.50)], M, 'rope', post=M.brass)
    C.cans(K, C.grid(-5.0, 5.2, 0.3, 4.2, 5, 2), lm=1000, k=2750); C.cans(K, [(u, v) for u, v in ((-4.4, 6.2), (-1.8, 6.6), (1.0, 6.7), (3.6, 6.7))], lm=850, k=2750); C.small(K, -5.0, 5.0, 0.5, 4.0, 2); C.gain(K, 0.42); C.hall(K, -1.1, 3.4, 2900)
    g = C.faces(a, b); C.serve(K, (*C.pt(a, b, 1.5, -0.62), g), C.pt(a, b, 1.70, 0.17), (*C.pt(a, b, 1.05, 1.12), (g + 180) % 360), [(*C.pt(c, d, 0.85, 1.12), (C.faces(c, d) + 180) % 360, 'barista'), (*C.pt(e, f, 0.55, 1.12), (C.faces(e, f) + 180) % 360, 'barista')], (*C.pt(a, b, 1.45, -1.45), 0, 3), [[C.pt(a, b, 0.2, 1.2), C.pt(a, b, 1.05, 1.2), C.pt(c, d, 0.85, 1.2), C.pt(e, f, 0.55, 1.2), (4.8, 6.6), (4.95, 7.6)]], [[(-0.72, 0.0), (-0.95, 1.4), (-1.5, 2.7), C.pt(a, b, 1.5, -0.7), (0.4, 4.3), (1.4, 4.45), (3.2, 4.5)], [(1.6, 0.0), (1.4, 1.4), (1.4, 4.45)], [(1.4, 1.4), (3.4, 1.9), (3.2, 4.5)], [(-0.95, 1.4), (-3.35, 1.3), (-3.35, 3.3)]]); K.mark('idle', 2.9, 4.55, h=0, role='wait', n=2)
    K.cam('a', (1.2, -4.6, 1.6), (0.2, 4.4, 1.65), 24); K.cam('b', (3.0, 0.4, 1.62), (-2.4, 5.2, 1.4), 20); K.cam('c', (-4.0, 0.5, 1.62), (1.2, 5.4, 1.4), 20)
