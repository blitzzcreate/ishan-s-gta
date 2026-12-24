# A chocolate store at a corner of the mall, after its photograph: black ceiling, light oak floor, warm gray walls. Behind the window on the left stands a long counter of dark wood with slabs of fresh chocolate under glass, and turns white toward the way in; on the wall behind it hang a pale panel
# with the name in a relief of flowing lines, and lit pictures of chocolate falling through the air. To the right a wall of shelves in the color of milk chocolate, with drawers under it. The way in lies on the slant between two windows. What lies on shelves and counter is put there by the page.
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent)); import larder as L, parts as P, stores as S
from parts import At
s, ROOM = L.store('laderach', h=3.7, seed=43, gate=(1, 2.43, 3.0))
LOOKS = [dict(id='own', lamps=0.7, suits=['laderach'], nameInk='#241812', letters=1)]
CY, CD, C0, C1 = 2.75, 0.78, -2.3, 1.72      # the counter: its front, how deep it is, from where to where


def build(K):
    w, d, h = s['w'] / 2, K.d, K.h; f = P.fixtures(K); T = At(K); G = s['gate']; g = ((G['a'][0] + G['b'][0]) / 2, (G['a'][1] + G['b'][1]) / 2)
    m = dict(K=K, T=T, f=f, w=w, d=d, h=h, r=K.rnd, floor=K.mat('wood_floor', tint='#a78563', rough=0.9), wall=K.paint('#cdbfb1', 0.8), black=K.paint('#141416', 0.7), dark=K.mat('wood_walnut', tint='#7a4f3a'), white=K.paint('#f1eeea', 0.4), clay=K.paint('#b07f68', 0.55), top=K.mat('marble_dark'), stone=K.paint('#e9e2d8', 0.6), iron=K.paint('#1a1a1c', 0.45, 0.5), line=K.glow('#ffe6c4', 6.0), pic=K.glow('#eef1fb', 1.7), choc=K.paint('#241009', 0.30, coat=0.4), milk=K.paint('#5c3018', 0.32, coat=0.3))
    for part in (shell, counter, behind, shelves, lamps): part(**m)
    L.ways(K, [g, (3.2, 2.9), (3.3, 4.6), (7.9, 4.75), (8.6, 4.9)], [(3.2, 2.9), (0.2, 1.85), (-1.7, 1.85)], staff=[(3.3, 4.6), (1.6, 4.35), (-2.0, 4.35)]); L.about(K, (4.9, 4.55, 20), (2.5, 1.6, 300)); P.tidy(K); P.wear(K, much=0.07)
    K.cam('a', (3.9, 1.75, 1.60), (0.6, 5.4, 1.25), 17); K.cam('b', (4.0, 2.2, 1.60), (6.6, 6.1, 1.2), 18); K.cam('c', (0.2, 0.9, 1.60), (-0.6, 5.0, 1.2), 18); K.cam('d', (8.8, 4.6, 1.60), (0.2, 3.4, 1.2), 18)


def shell(K, T, w, d, h, f, floor, wall, black, white, **_):
    L.shell(K, s, floor, wall, black, skirt=black, skirt_h=0.10); A = At(K, 0, d); L.back_door(A, f, -2.25, wall, wall); P.smoke(K, f, 2.8, 3.0, h); P.camera(K, f, 1.9, 0.9, h); P.speaker(At(K, -2.855, 3.0, 90), f, 0, 3.2)


def counter(K, T, r, dark, white, top, black, iron, line, stone, f, **_):
    # two thirds of dark wood toward the window, the last third white, with filled chocolates in it
    A = At(K, 0, CY, 180); cut = 0.45; A.box('body', C0, 0.05, 0.10, cut, CD, 0.86, dark, 0.004); P.slats(A, C0, cut, 0.10, 0.86, dark, black, wide=0.085, gap=0.008, deep=0.018, b=0.05); A.box('body', cut, 0.02, 0.08, C1, CD, 0.86, white, 0.004); A.box('toe', C0 + 0.03, 0.10, 0, C1 - 0.03, CD - 0.05, 0.10, black, 0)
    A.box('slab', C0 - 0.02, 0.0, 0.86, C1 + 0.02, CD + 0.02, 0.90, top, 0.004, 0); A.box('line', C0 + 0.02, 0.022, 0.845, cut - 0.02, 0.034, 0.859, line, 0); K.block(C0 - 0.03, CY - 0.02, C1 + 0.03, CY + CD + 0.03, 1.25); K.wall([(C0 - 0.6, CY + 0.4), (C0, CY + 0.4)], 0, 0.95)
    n = L.case(K, 'la_case', 1.18, iron, line, deep=0.56, high=0.30); [A.put(n, C0 + 0.04 + 1.18 * (i + 0.5), 0.05, 0.90, solid=False) for i in range(2)]; q = L.case(K, 'la_case_b', 1.16, iron, line, deep=0.62, high=0.36, shelf=0.19); A.put(q, 1.08, 0.05, 0.90, solid=False)
    for i in range(2): a0 = C0 + 0.04 + 1.18 * i; [L.goods(A, 'C%d' % i, a0 + 0.03 + 0.373 * j, a0 + 0.40 + 0.373 * j, 0.12, 0.902, 0.44, 0.24, 'slabs') for j in range(3)]; L.rack(A, 'C%d' % i, a0 + 0.59, -0.02, 0.95, 1.18, 'case')
    L.goods(A, 'C2', 0.54, 1.62, 0.14, 0.902, 0.46, 0.15, 'pralines'); L.goods(A, 'C2', 0.54, 1.62, 0.16, 1.092, 0.40, 0.14, 'pralines'); L.rack(A, 'C2', 1.08, -0.02, 0.95, 1.16, 'case')
    A.put('till_shop', 0.24, 0.45, 0.901, 0, solid=False); A.put('card_reader', 0.30, 0.12, 0.901, 172, solid=False); A.mark('order', 0.28, -0.50, 0.90, 0, at=[0.28, 0.12]); A.mark('stand', 0.28, CD + 0.46, 0, 180, role='clerk', counter=0.90); A.mark('stand', -1.35, CD + 0.46, 0, 180, role='clerk', counter=1.2); L.queue(K, 0.28, CY - 0.5, 0, 1)
    K.mark('staff', 0, 0, 0, 0, top='#f2f0ec', legs='#1b1b1d', apron='#4a2c1e')


def splash(A, a, c, W, H, choc, milk, seed, pic, black, lean=0.6):      # a lit panel: slabs, halves and crumbs of chocolate that fall through white air
    A.box('panel', a - W / 2 - 0.015, -0.075, c - H / 2 - 0.015, a + W / 2 + 0.015, 0, c + H / 2 + 0.015, black, 0.003); A.face('air', a - W / 2, c - H / 2, a + W / 2, c + H / 2, -0.0755, pic); r = random.Random(seed)
    for i in range(15 if W * H < 0.7 else 24):
        t = r.random(); u = a + (t - 0.5) * W * 0.62 * (1 if lean > 0 else -1) + r.uniform(-0.16, 0.16) * W; v = c + (0.5 - t) * H * 0.80 + r.uniform(-0.08, 0.08) * H; q = r.uniform(0.022, 0.062) * min(1.4, max(W, H)); k = r.randint(5, 8); ph = r.uniform(0, 6.28); st = r.uniform(0.45, 0.9); pts = [(q * math.cos(ph + j / k * L.TAU) * r.uniform(0.82, 1.1), q * st * math.sin(ph + j / k * L.TAU)) for j in range(k)]; tw = r.uniform(-0.8, 0.8); pts = [(u + x * math.cos(tw) - y * math.sin(tw), v + x * math.sin(tw) + y * math.cos(tw)) for x, y in pts]
        if all(abs(x - a) < W / 2 - 0.01 and abs(y - c) < H / 2 - 0.01 for x, y in pts): A.quad('piece', [(x, -0.0765 - 0.0004 * i, y) for x, y in pts], choc if r.random() < 0.7 else milk)


def behind(K, d, stone, dark, white, pic, choc, milk, black, line, top, **_):      # the wall behind the counter: low cupboards, the pale panel with the name, two lit pictures
    A = At(K, 0, d); P.cabinet(A, -1.55, 1.9, 0, 0.86, 0.48, dark, black, [(1, 'pair')] * 4, b=-0.48, pull='bar'); A.box('slab', -1.57, -0.50, 0.86, 1.92, 0, 0.89, top, 0.003, 0); K.block(-1.57, d - 0.5, 1.92, d, 0.9); L.goods(A, 'W0', -1.45, -0.2, -0.46, 0.891, 0.40, 0.4, 'boxes'); L.goods(A, 'W0', 0.9, 1.8, -0.46, 0.891, 0.40, 0.4, 'boxes')
    a0, a1, c0, c1 = -1.52, 0.28, 1.32, 2.62; n, k = 9, 34; V, F, z = [], [], lambda u, v: 0.010 * math.sin(v * 9.0 + 2.2 * math.sin(u * 2.7 + 0.6) + 1.1 * math.sin(u * 6.1))      # (lines that flow like hills on a map: thin ridges on a pale board)
    A.box('board', a0, -0.032, c0, a1, 0, c1, stone, 0.004)
    for j in range(n):      # one ridge each: a narrow band, raised in its middle
        base = len(V)
        for i in range(k + 1):
            u = i / k; v = c0 + (c1 - c0) * ((j + 0.5) / n + 0.055 * math.sin(u * 5.2 + 0.7 * j) + 0.03 * math.sin(u * 11 + 1.9 * j)); x = a0 + (a1 - a0) * u; v = min(c1 - 0.012, max(c0 + 0.012, v)); V += [(x, -0.0325, v - 0.009), (x, -0.0385, v), (x, -0.0325, v + 0.009)]
        F += [(base + 3 * i + e, base + 3 * i + 3 + e, base + 3 * i + 4 + e, base + 3 * i + 1 + e) for i in range(k) for e in (0, 1)]
    A.mesh('ridges', V, F, stone, smooth=True); A.pic('name', (a0 + a1) / 2, 2.02, 1.42, 0.36, -0.044); splash(A, 0.86, 1.97, 0.72, 1.30, choc, milk, 5, pic, black); splash(A, 2.52, 1.62, 0.62, 2.05, choc, milk, 8, pic, black, lean=1)
    P.strip_light(A, -1.5, 1.7, -0.62, 2.9, lm=690, k=3000, aim=22)


def shelves(K, d, clay, iron, line, pic, choc, milk, black, dark, **_):      # from the lit picture to the corner: six bays between thin black posts, drawers below, a picture over two of them
    A = At(K, 0, d); zs = [0.60, 0.97, 1.34, 1.71]; a0, n, W = 3.18, 6, 1.03
    def bay(B):
        a = W / 2; [B.box('post', x - 0.012, -0.36, 0, x + 0.012, 0, 2.30, iron, 0.002) for x in (-a + 0.012, a - 0.012)]; B.box('back', -a + 0.024, -0.014, 0.05, a - 0.024, 0, 2.30, clay, 0, caps=(0, 0)); B.box('top', -a, -0.36, 2.26, a, 0, 2.30, clay, 0.003, 0); B.box('toe', -a + 0.02, -0.31, 0, a - 0.02, -0.02, 0.06, black, 0)
        for s_ in (-1, 1): x = s_ * a / 2; B.box('drawer', x - a / 2 + 0.014, -0.352, 0.065, x + a / 2 - 0.014, -0.02, 0.555, clay, 0.003); B.box('grip', x - 0.09, -0.3535, 0.492, x + 0.09, -0.351, 0.520, black, 0)
        for z in zs: B.box('board', -a + 0.024, -0.35, z - 0.034, a - 0.024, -0.014, z, clay, 0.002, 0); z > 0.7 and B.box('line', -a + 0.04, -0.33, z - 0.039, a - 0.04, -0.318, z - 0.034, line, 0)
        B.box('line', -a + 0.04, -0.33, 2.255, a - 0.04, -0.318, 2.260, line, 0)
    P.own(K, 'la_bay', bay, solid=[[-W / 2, -0.36, W / 2, 0, 2.3]]); L.bays(A, 'la_bay', a0, n, W, zs, 2.30, 'A', deep=0.36, lots=lambda i, j: 'boxes' if j == 0 else None)
    splash(A, a0 + 2.5 * W, 2.62, 1.5, 0.56, choc, milk, 13, pic, black); P.strip_light(A, a0 + 0.1, a0 + n * W - 0.1, -0.62, 2.52, lm=920, k=3000, aim=26)


def globes(A, cord, milk):      # five balls of milky glass on black cords, each at its own height
    for x, y, z, r in ((0.0, 0.02, -0.62, 0.115), (0.17, -0.10, -0.98, 0.105), (-0.16, 0.10, -1.12, 0.115), (-0.09, -0.16, -0.80, 0.095), (0.13, 0.14, -1.34, 0.105)): A.pipe('cord', [(x * 0.3, y * 0.3, 0.0), (x, y, -0.10), (x, y, z + r)], 0.0035, cord, 5, 1); A.turn('globe', [[0.0, z - r]] + [[r * math.sin(math.pi * i / 8), z - r * math.cos(math.pi * i / 8)] for i in range(1, 8)] + [[0.0, z + r]], x, y, 0, milk, 14); A.turn('cap', [[0.024, z + r - 0.008], [0.020, z + r + 0.030], [0.0, z + r + 0.034]], x, y, 0, cord, 8)
    A.turn('rose', [[0.0, -0.030], [0.085, -0.026], [0.09, 0.0]], 0, 0, 0, cord, 16)


def lamps(K, h, d, black, line, **_):
    K.put(P.own(K, 'la_globes', lambda A: globes(A, black, K.glow('#fff0d8', 2.6))), 1.55, 3.5, h, solid=False); K.lamp('bulb', 1.55, 3.5, h - 0.85, lm=750, k=2900, r=0.12); lens = K.glow('#fff0da', 12.0); L.heads(K, [(-2.3, 2.1, 1.9, 2.1), (3.6, 4.2, 9.0, 4.2)], h - 0.16, black, lens, lambda x, y: (x, y + (1.05 if y < 3 else 1.6), 0.95 if y < 3 else 1.2), lm=1170, k=3000, deg=50, every=0.85); S.spots(K, [(-1.6, 0.9), (0.4, 0.9), (3.3, 1.9), (4.5, 3.1), (-1.4, 4.4), (0.6, 4.4), (6.2, 4.3), (8.2, 4.4)], h, black, lm=1090, k=3000, deg=70)
    K.lamp('panel', 1.6, 3.0, h - 0.3, lm=1290, k=3000, w=3.5, d=2.0)
