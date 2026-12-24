# The small store on the upper floor for a machine one trains with on the wall at home, after a photograph of it: more a living room than a store. Pale oak planks, walnut boards on both sides of the way in, right behind the glass a white wall with the machine on it, a tall dark mirror with two arms that swing out;
# on the left tall leaves in gray green before a room to train in, a second machine on its side; at the back cupboards without handles in gray brown, and in the middle a cream armchair, a wooden shell, a low table with plants.
import math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent)); import dining as D, parts as P, stores as S
from dining import to

DEEP, H = 8.9, 3.5; Q = S.store('tonal', DEEP, door=(-3.5, -1.3)); W = Q['P'][1][0]
ROOM = dict(w=Q['w'], d=DEEP, h=H, seed=73, front=Q['front'], panes=[], outline=Q['P'])
SHOW, SX = 1.12, -1.35      # where the white wall behind the glass stands, where the training room on the left ends
LOOKS = [dict(id='walnut', lamps=0.6, suits=['tech'], art1='ad_move', art2='ad_move_b', letters=0, nameInk='#ffffff')]


def build(K):
    f = P.fixtures(K); m = dict(dim=K.mat('plaster_smooth', tint='#a89f94'), dim_white=K.paint('#cfcac2', 0.6), floor=K.mat('wood_floor', tint='#e2c199', rough=0.9), white=K.paint('#f3f1ed', 0.55, name='white'), wall=K.mat('plaster_smooth', tint='#f1ede6'), walnut=K.mat('wood_walnut', tint='#d8b59a', rough=0.95), taupe=K.paint('#8b8174', 0.6, name='taupe'), glass=K.paint('#07080a', 0.05, coat=0.6), body=K.paint('#17181b', 0.42), metal=K.paint('#2a2b2f', 0.35, 0.6), rope=K.paint('#d9d9d6', 0.6), grip=K.paint('#1d1d20', 0.7), rubber=K.paint('#2b2c30', 0.9), lit=K.glow('#fff1dc', 9), oak=K.mat('wood_oak', tint='#d3a878', rough=0.95), slot=K.glow('#fff3e0', 2.6), black=K.paint('#141416', 0.5), show=K.paint('#efebe4', 0.55, name='show'), sage=K.paint('#6d7268', 0.5, name='sage'))
    S.shell(K, Q['P'], m['floor'], {1: m['wall'], 2: m['dim'], 3: m['dim']}, m['dim_white'], Q['closed'], H=H, skirt=m['white'], skirt_h=0.09); machine(K, m); walls(K, m); lounge(K, m); overhead(K, m, f); marks(K); S.knit(K); P.wear(K, 0.04); P.tidy(K)
    K.cam('a', (0.0, -5.6, 1.6), (0.0, 6.0, 1.5), 27); K.cam('b', (-2.3, 0.8, 1.58), (1.8, 6.4, 1.2), 21); K.cam('c', (-0.9, 4.0, 1.55), (4.2, 5.6, 1.3), 24); K.cam('d', (3.2, 7.4, 1.58), (-1.3, 3.0, 1.0), 21)


def machine(K, m):      # its back on the wall at y = 0, its middle at the origin's height 1.24: a slab of black glass, two arms on sliders, a cable and a handle on each
    w, h, z0 = 0.546, 1.29, 0.60
    def f(K):
        K.box('slab', -w / 2, -0.125, z0, w / 2, 0, z0 + h, m['body'], 0.012, 3); K.box('glass', -w / 2 + 0.006, -0.129, z0 + 0.006, w / 2 - 0.006, -0.124, z0 + h - 0.006, m['glass'], 0.002, 1); a, b, c = 0.17, z0 + 0.62, z0 + 1.02; K.add('screen', [(-a, -0.1295, b), (a, -0.1295, b), (a, -0.1295, c), (-a, -0.1295, c)], [(0, 1, 2, 3)], K.slot('art1', 0.34, 0.40, 0.08, 1.0))
        for s in (-1, 1):
            x = s * (w / 2 + 0.022); K.box('rail', x - 0.016, -0.10, z0 + 0.03, x + 0.016, -0.02, z0 + h - 0.03, m['metal'], 0.004); p, q = (x + s * 0.02, -0.075, z0 + 1.12), (x + s * 0.20, -0.52, z0 + 0.62); K.pipe('arm', [p, q], 0.021, m['body'], 12, res=1); K.turn('joint', [[0.001, -0.04], [0.036, -0.036], [0.038, 0.036], [0.001, 0.04]], p[0], p[1], p[2], m['metal'], 16); K.turn('wheel', [[0.001, -0.03], [0.030, -0.028], [0.030, 0.028], [0.001, 0.03]], q[0], q[1], q[2], m['metal'], 16)
            g = (q[0] + s * 0.02, q[1] - 0.03, z0 + 0.20); K.pipe('rope', [(q[0], q[1] - 0.02, q[2] - 0.02), (g[0], g[1], g[2] + 0.10)], 0.004, m['rope'], 6, res=1); K.pipe('strap', [(g[0], g[1], g[2] + 0.10), (g[0] - 0.055, g[1], g[2])], 0.006, m['grip'], 6, res=1); K.pipe('strap', [(g[0], g[1], g[2] + 0.10), (g[0] + 0.055, g[1], g[2])], 0.006, m['grip'], 6, res=1); K.pipe('handle', [(g[0] - 0.062, g[1], g[2]), (g[0] + 0.062, g[1], g[2])], 0.016, m['grip'], 12, res=1)
    K.own('tn_machine', f, solid=[[-0.32, -0.15, 0.32, 0, 1.9]])
    K.own('tn_mat', lambda K: K.box('mat', -0.55, -0.95, 0.0, 0.55, 0.95, 0.012, m['rubber'], 0.004, 2))
    for i, (x, y, h, mat) in enumerate(((2.95, SHOW, 0, 0), (SX, 5.05, 270, 1), (W, 5.3, 90, 1))):
        g = (h + 180) % 360; K.put('tn_machine', x, y, h=g); mat and K.put('tn_mat', *to(x, y, h, -1.25), 0.0005, h=g, solid=False)
        if not mat: continue
        R = S.Rack(K, 'M%d' % i, 'shelf', *to(x, y, h, -0.72), h, 1.3, 0.8); R.name('tn_machine', *to(x, y, h, -0.1), 0.6, 'Trainer for the wall'); a = to(x, y, h, -0.45, 0.86); R.put('eb_buds', *a, 0.46, g, 'Earbuds in their case', 129); K.box('stool', a[0] - 0.17, a[1] - 0.17, 0, a[0] + 0.17, a[1] + 0.17, 0.46, m['oak'], 0.006); K.block(a[0] - 0.17, a[1] - 0.17, a[0] + 0.17, a[1] + 0.17, 0.46); R.done()


def walls(K, m):
    r = K.rnd      # walnut boards beside the way in, laid like bricks, each from another piece of the tree
    for s in (-1, 1):
        y, k = 0.0, 0
        for j in range(20):
            z0, z1 = 0.09 + j * 0.1705, 0.09 + (j + 1) * 0.1705; y = 0.0
            while y < 1.10 - 0.001: l = (0.55, 0.95, 0.75, 1.15)[(j * 3 + k) % 4]; b = min(1.10, y + l); D.plank(K, 'board', *sorted((s * W, s * (W - 0.018 - 0.004 * ((j + k) % 3))))[:1], y + 0.001, z0 + 0.001, *sorted((s * W, s * (W - 0.018 - 0.004 * ((j + k) % 3))))[1:], b - 0.001, z1 - 0.001, m['walnut'], 0.0015, axis=1); y = b; k += 1
        S.lit_picture(K, ('art1', 'art2')[s > 0], s * (W - 0.03), 0.60, 90 if s > 0 else 270, 0.62, 2.42, 0.92, m['black'], out=0.05, glow=1.4, lm=380, k=4300)
    K.box('show', 1.62, SHOW, 0, W, SHOW + 0.16, H, m['show'], 0.003, 1); K.block(1.62, SHOW, W, SHOW + 0.16, H); S.lit_picture(K, 'art2', 2.95, SHOW + 0.16, 180, 0.95, 2.35, 1.9, m['black'], out=0.05, glow=1.1, lm=420, k=4000)      # the wall one sees first
    y0 = 3.55; K.box('room', -W, y0, 0, SX, y0 + 0.14, H, m['wall']); K.wall([(-W, y0), (SX, y0), (SX, DEEP)]); [K.box('panel', a + 0.003, y0 - 0.022, z0 + 0.003, b - 0.003, y0, z1 - 0.003, m['sage'], 0.002, 1) for a, b in ((-3.92, -2.98), (-2.98, -2.04)) for z0, z1 in ((0.02, 2.90),)]; K.box('panel_edge', -3.95, y0 - 0.03, 0, -3.92, y0, 2.93, m['black']); K.box('panel_edge', -2.04, y0 - 0.03, 0, -2.01, y0, 2.93, m['black']); K.box('panel_edge', -3.95, y0 - 0.03, 2.90, -2.01, y0, 2.93, m['black']); K.box('pull', -3.05, y0 - 0.055, 0.95, -3.03, y0 - 0.022, 1.55, m['black'], 0.004)      # a closed training room, its tall leaves in gray green
    [K.box('slat', SX, y, 0.09, SX + 0.030, y + 0.038, H, m['oak'], 0.002, 1) for i in range(76) for y in [y0 + 0.02 + i * 0.066] if not 4.30 < y < 5.80]; K.box('slat_back', SX, y0, 0.0, SX + 0.004, DEEP, H, m['black']); K.box('clear', SX, 4.32, 0.09, SX + 0.012, 5.80, H, m['show'])      # upright slats of oak on its side, plain where the machine hangs
    for i in range(5):      # cupboards without handles across the back on the right, a niche with towels and weights in them
        a, b = 0.35 + i * 0.77, 0.35 + (i + 1) * 0.77; [K.box('leaf', a + 0.002, DEEP - 0.55, z0 + 0.002, b - 0.002, DEEP, z1 - 0.002, m['taupe'], 0.003) for z0, z1 in ((0.08, 2.35), (2.35, H - 0.02)) if not (i == 2 and z0 < 1)]
    a, b = 0.35 + 2 * 0.77, 0.35 + 3 * 0.77; K.box('niche', a, DEEP - 0.03, 0.08, b, DEEP, 2.35, m['walnut']); [K.box('niche_board', a, DEEP - 0.52, z - 0.03, b, DEEP - 0.03, z, m['oak'], 0.003) for z in (0.10, 0.62, 1.14, 1.66)]; K.box('niche_led', a + 0.03, DEEP - 0.50, 2.342, b - 0.03, DEEP - 0.48, 2.3495, m['slot']); K.lamp('panel', (a + b) / 2, DEEP - 0.40, 2.32, lm=300, k=3000, w=0.6, d=0.05, aim=((a + b) / 2, DEEP - 0.1, 0.8)); K.block(0.35, DEEP - 0.55, W, DEEP, H)
    for i, z in enumerate((0.62, 1.14, 1.66)): S.fill(K, (a + 0.05, DEEP - 0.28), 0, z, 0.68, [('towels', 0.34), ('books_stack', 0.34)] if i % 2 else [('plant_small_b', 0.25), ('eb_tins_c', 0.30)])
    P.door(P.At(K, -0.62, DEEP, 180), -0.45, 0.45, 2.10, m['taupe'], m['metal'], frame=m['white']); x0, x1, y0 = -1.2, 0.35, 6.75; K.box('counter', x0, y0, 0.0, x1, y0 + 0.58, 0.90, m['walnut'], 0.005); K.box('counter_top', x0 - 0.02, y0 - 0.02, 0.90, x1 + 0.02, y0 + 0.60, 0.935, m['white'], 0.005, 2); K.block(x0, y0, x1, y0 + 0.6, 0.94); K.put('eb_laptop_a', -0.55, y0 + 0.30, 0.935, h=0, solid=False); K.put('plant_small_d', 0.16, y0 + 0.30, 0.935, solid=False); K.mark('order', -0.45, y0 - 0.5, 0.935, 0, at=[-0.45, round(y0 + 0.14, 3)]); K.mark('stand', -0.45, y0 + 1.05, 0, 180, role='clerk', counter=0.935)


def lounge(K, m):
    if D.have('rug_round'): K.put('rug_round', 1.25, 3.55, 0.001, s=1.25, solid=False)
    for p, x, y, h in (('armchair', 0.55, 2.75, 25), ('chair_shell', 1.95, 2.95, 330), ('ottoman', 2.05, 4.45, 0)): K.put(p, x, y, h=h); q = to(x, y, h, 0.60 if p != 'ottoman' else -0.6); K.mark('seat', x, y, 0.42, h, sort='sofa' if p == 'armchair' else 'chair', at=[round(q[0], 3), round(q[1], 3)])
    K.put('coffee_table_round', 1.25, 3.90, s=0.72); z = 0.72 * 0.491; K.put('plant_small_a', 1.10, 4.00, z, solid=False); K.put('books_stack', 1.44, 3.78, z, h=20, solid=False); K.put('plant_snake', -0.35, 2.45, s=0.95); K.put('plant_snake', 3.75, 1.75, h=80, s=0.9); K.put('plant_leaves', 3.72, 3.1, h=40)


def overhead(K, m, f):      # small square lamps let into the ceiling, one thin line over the machine
    pts = [(x, y) for y in (0.55, 2.4) for x in (-3.2, -1.7)] + [(x, y) for y in (2.2, 3.8, 5.4, 7.0) for x in (-0.3, 1.3, 2.9)] + [(1.6, 8.0), (2.9, 8.0)]
    for x, y in pts: K.box('can', x - 0.055, y - 0.055, H - 0.004, x + 0.055, y + 0.055, H + 0.02, m['lit']); [K.box('can_rim', x + a, y + b, H - 0.006, x + c, y + d, H + 0.001, m['white']) for a, b, c, d in ((-0.07, -0.07, 0.07, -0.055), (-0.07, 0.055, 0.07, 0.07), (-0.07, -0.055, -0.055, 0.055), (0.055, -0.055, 0.07, 0.055))]; K.lamp('spot', x, y, H - 0.01, lm=1500, k=3150, deg=78, soft=0.8, r=0.05, aim=(x, y + 0.01, 0))
    for a, b, c, d, aim, lm in ((2.05, SHOW - 0.97, 3.85, SHOW - 0.93, (2.95, SHOW, 0.9), 3400), (SX + 0.93, 4.35, SX + 0.97, 5.75, (SX, 5.05, 0.9), 3000), (W - 0.97, 4.3, W - 0.93, 6.3, (W, 5.3, 0.9), 3400)): K.box('line', a, b, H - 0.003, c, d, H + 0.02, m['slot']); K.lamp('panel', (a + c) / 2, (b + d) / 2, H - 0.01, lm=lm, k=3600, w=c - a, d=d - b, aim=aim)
    P.sprinkler(K, f, 0.5, 4.6, H); P.sprinkler(K, f, -2.4, 1.6, H); P.camera(K, f, 3.9, 8.0, H); P.smoke(K, f, 1.0, 6.2, H); P.exit_sign(P.At(K, -0.62, DEEP, 180), f, 0, 2.30)


def marks(K):
    K.mark('staff', 0, 0, 0, 0, top='#1c1c1e', legs='#3a3d42')
    W_ = S.way(K); W_((-2.4, 0), (-2.4, 1.8), (-0.9, 1.9), (-0.45, 3.3), (0.0, 4.9), (0.9, 5.6), (2.6, 5.7), (2.9, 7.4), (1.5, 7.6), (0.9, 5.6)); W_((-0.9, 1.9), (0.6, 1.7), (2.6, 1.85), (2.95, 3.4), (2.6, 5.7)); W_((0.0, 4.9), (-0.45, 6.1)); W_((0.75, 7.0), (0.5, 7.9), (-0.45, 7.85), staff=1)
    for x, y, h in ((-0.35, 5.0, 270), (3.1, 5.4, 90), (-2.3, 2.5, 60)): K.mark('idle', x, y, 0, h, role='browse')
    K.mark('stand', 1.7, 6.2, 0, 200, role='clerk')
