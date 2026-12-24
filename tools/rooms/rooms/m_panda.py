# Wok cooking to take along: the line moves past a table of steel pans under glass and warm lamps, two woks at the tiled wall behind it; on the other side tables before a red wall with thin rails of wood, round paper lamps
import math
import counters as C, dining as D, parts as P
from parts import At, own

W, DEEP, H = 8.72, 11.0, 3.35; x = W / 2
ROOM = dict(panes=[], air=(1.0, 0.8), w=W, d=DEEP, h=H, seed=43, front=dict(glass=[-4.2, 4.2], sill=0.0, head=3.0, door=[-1.6, 1.6], hinge='l', leaves=0, wall=0.24))

LOOKS = [dict(id='panda', metal='#17181a', wood='#7a4f36')]

def build(K):
    M = C.Stuff(K, floor=('tile_gray', dict(tint='#efe9df')), ceil=('#efece4', 0.9), tile=('tile_subway', dict(tint='#f8f5ee')), red=('#9c1f1b', 0.6), redtile=('tile_glazed', dict(tint='#8f1f1c')), walnut=('wood_walnut', dict(tint='#d9b08c')), wall=('#e9e2d4', 0.8), black=('#17181a', 0.42), hide=('leather', dict(tint='#2c2523')))
    C.shell(K, [[-x, 0], [x, 0], [x, DEEP], [-x, DEEP]], [0], M.floor, M.ceil, {None: M.wall, 1: M.red, 3: M.tile}, head=3.0)

    # ---- the steam table: one walks along it from the hall inward; ten pans, a pane before them, a warm lamp over them, the register at its far end
    p, q = (-1.6, 3.5), (-1.6, 9.7); C.counter(K, [p, q], M, ('panels', M.walnut, M.redtile, 6, 0.09), M.quartz, z=0.98, deep=0.80, end=M.walnut, toe_mat=M.black); A = C.run(K, p, q); n = 10; l = 3.62
    B = C.run(K, C.pt(p, q, 0.32), C.pt(p, q, 0.32 + l)); C.pans(K, B, l, M, ['pan_noodles', 'pan_rice', 'pan_greens', 'pan_orange', 'pan_beef', 'pan_shrimp', 'pan_orange', 'pan_beef', 'pan_noodles', 'pan_greens'], b=0.42, z=0.98); C.guard(K, [C.pt(p, q, 0.28), C.pt(p, q, 0.36 + l)], M, 0.98, 1.44, out=0.05, every=0.93, lid=0.34)
    [A.box('leg', a - 0.012, 0.70, 0.98, a + 0.012, 0.724, 1.50, M.steel, 0, 2) for a in (0.30, 2.13, 3.94)]; A.box('lamp', 0.26, 0.34, 1.50, 3.98, 0.74, 1.55, M.steel, 0); A.box('led', 0.32, 0.50, 1.492, 3.92, 0.56, 1.50, K.glow('#ffd09a', 9), 0); [A.lamp('panel', a, 0.53, 1.485, lm=520, k=2700, w=1.1, d=0.06) for a in (0.95, 2.13, 3.3)]
    [A.put(n_, a, b, 0.98, h, solid=False) for n_, a, b, h in (('till_shop', 5.0, 0.46, 0), ('card_reader', 4.75, 0.16, 190), ('napkin_dispenser', 5.55, 0.30, 180), ('straws', 5.80, 0.30, 180), ('stack_paper_cups', 5.72, 0.56, 180), ('sauce_bottles', 4.34, 0.24, 180), ('chopstick_jar', 5.42, 0.52, 180), ('tray_stack', 0.10, 0.40, 90))]
    box = own(K, 'pa_box', lambda Q: (Q.mesh('box', [(s * w, t * w, z) for z, w in ((0, 0.034), (0.08, 0.046)) for s, t in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], M.red), [Q.mesh('flap', [(-0.046, s * 0.046, 0.08), (0.046, s * 0.046, 0.08), (0.03, s * 0.07, 0.112), (-0.03, s * 0.07, 0.112)], [(0, 1, 2, 3), (3, 2, 1, 0)], M.white) for s in (-1, 1)], Q.quad('in', [(-0.045, -0.045, 0.076), (0.045, -0.045, 0.076), (0.045, 0.045, 0.076), (-0.045, 0.045, 0.076)], M.white))); [A.put(box, 4.40 + 0.12 * (i % 3), 0.50 + 0.12 * (i // 3), 0.98, 90 * (i % 2), solid=False) for i in range(6)]
    a0, a1 = C.pt(p, q, 0.15, 0.5), C.pt(p, q, 4.9, 0.5); C.screens(K, a0, a1, 2.18, M, 4, w=1.05, h=0.60, gap=0.08, hung=H)

    # ---- the kitchen at the wall behind it: two woks under a hood, a table, a cold box, a door
    [K.put('stove_wok', -x + 0.46, y, h=90) for y in (4.75, 6.22)]; K.put('range_hood_long', -x, 5.48, 2.62, h=90, solid=False); K.put('prep_table', -x + 0.40, 7.72, h=90); K.put('sink_steel', -x + 0.36, 9.1, h=90) if D.have('sink_steel') else None; K.put('containers', -x + 0.40, 7.6, 0.90, h=90, solid=False); K.put('fridge_steel', -3.67, DEEP - 0.42, h=180); R = At(K, 0, DEEP); C.door(R, -2.35, -1.50, 2.1, M.steel, M.steel, frame=M.black, glass=0.14); K.lamp('panel', -x + 0.6, 5.48, 2.05, lm=700, k=3300, w=0.3, d=1.6)
    # ---- a soda fountain at the back wall
    C.bar(K, (0.2, DEEP), (2.9, DEEP), M, front=M.walnut, top=M.quartz, fronts='plain', things=[('soda_fountain', 0.6), ('stack_paper_cups', 1.25), ('stack_lids', 1.55), ('straws', 1.85), ('napkin_dispenser', 2.1), ('sauce_hot', 2.4)])

    # ---- where one sits: a bench along the red wall with its thin rails, tables for four in the middle
    G = At(K, x, 9.6, 270); [G.box('rail', 0.4 + 0.24 * i, -0.028, 1.12, 0.425 + 0.24 * i, 0, 2.85, M.walnut, 0, 2) for i in range(38)]; [G.box('rail', 0.3, -0.034, z, 9.6, -0.004, z + 0.05, M.walnut, 0) for z in (1.08, 2.85)]
    C.bench(K, 'pa_bench', 3.1, M.hide, M.walnut, M.black, high=0.98, channels=0.52); [K.put('pa_bench', x - 0.05, y, h=270) for y in (2.2, 5.32, 8.44)]
    for i, y in enumerate((1.25, 2.55, 3.95, 5.25, 6.6, 8.1)): C.table(K, 'b%d' % i, x - 0.90, y, 'table_square', r=0.35, turn=90, sit=((270, None) if False else (90, 'chair_metal'), (270, None)))
    for i, y in enumerate((3.2, 5.6, 8.0)): C.table(K, 'f%d' % i, 0.95, y, 'table_square', r=0.35, turn=0, sit=((0, 'chair_metal'), (180, 'chair_metal'), (90, 'chair_metal'), (270, 'chair_metal')))
    [D.pendant(K, 'pendant_paper', 0.95, y, 2.15, lm=950, k=2900) for y in (3.2, 5.6, 8.0)]; [D.pendant(K, 'pendant_paper', x - 0.90, y, 2.25, lm=700, k=2900) for y in (1.9, 4.6, 7.35)]
    C.cans(K, C.grid(-4.0, 3.9, 0.4, 3.2, 4, 1) + C.grid(-2.6, 0.2, 3.6, 10.6, 2, 4) + C.grid(2.0, 3.9, 3.4, 10.6, 1, 3), lm=850, k=3300); C.small(K, -2.0, 4.0, 1.0, 10.5, 3); C.hall(K, -4.1, 4.1); K.put('plant_rubber', 3.9, 0.5, h=20)

    f = C.faces(p, q); C.serve(K, (*C.pt(p, q, 4.05, -0.62), f), C.pt(p, q, 4.35, 0.14), (*C.pt(p, q, 5.0, 1.22), (f + 180) % 360), [(*C.pt(p, q, 1.6, 1.22), (f + 180) % 360, 'server'), (-x + 1.32, 5.5, 270, 'cook')], (*C.pt(p, q, 3.2, -0.64), 0, 3), [[C.pt(p, q, 0.5, 1.3), C.pt(p, q, 1.6, 1.3), C.pt(p, q, 3.1, 1.3), C.pt(p, q, 5.0, 1.3), (-2.95, 9.53), (-2.45, 10.28), (-1.95, 10.5)]], [[(0.0, 0.0), (0.0, 1.5), (-0.85, 3.0), (-0.9, 5.4), (-0.9, 7.6), (-0.9, 9.0), (0.4, 9.7), (2.2, 9.7)], [(0.0, 1.5), (2.2, 1.7), (2.2, 4.6), (2.2, 7.3), (2.2, 9.7)], [(0.0, 1.5), (-0.36, 2.6), (-0.36, 4.4), (-0.36, 8.6), (0.4, 9.7)]], z=0.98); K.mark('idle', -0.88, 9.3, h=270, role='wait', n=1)
    K.cam('a', (1.4, -2.6, 1.62), (-0.6, 5.6, 1.35), 22); K.cam('b', (0.2, 2.4, 1.62), (-2.4, 6.6, 1.15), 20); K.cam('c', (-0.6, 8.6, 1.62), (3.6, 3.0, 1.2), 20)
