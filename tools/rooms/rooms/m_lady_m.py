# A cake shop in the mall where nearly everything is white, after its photographs: a polished white floor, walls in quiet panels, light that comes from a cove under the ceiling, a chandelier of crystal over a round table, white quilted chairs on legs of bronze, a long bench of dark gray green along the walls,
# cream flowers on every table. On the right the counter: a low white wall, a case of glass with whole cakes in it, orchids, a black machine for coffee, four small lamps of cut glass; the name on the wall behind. What stands in the case and on the shelves is put there by the page.
import math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent)); import larder as L, parts as P, stores as S
from parts import At
s, ROOM = L.store('lady_m', deep=12.4, h=3.8, seed=61, door=(-1.7, 1.7))
LOOKS = [dict(id='own', suits=['lady_m'], nameInk='#23205a', letters=1)]
CX0, CX1, CY, WY = 2.7, 7.3, 8.05, 10.75      # the counter: from where to where, its front; the wall behind it


def build(K):
    w, d, h = s['w'] / 2, K.d, K.h; f = P.fixtures(K); T = At(K)
    m = dict(K=K, T=T, f=f, w=w, d=d, h=h, r=K.rnd, floor=K.paint('#f0eee9', 0.10, coat=0.6), joint=K.paint('#dcd8d0', 0.4), wall=K.paint('#f5f1e9', 0.6), white=K.paint('#f8f6f1', 0.35), gloss=K.paint('#fbfaf7', 0.14, coat=0.5), bronze=K.paint('#8d7c63', 0.3, 1.0), green=K.mat('leather', tint='#4d5a55'), quilt=K.paint('#f3efe6', 0.45), line=K.glow('#fff1d8', 6.0), glass=K.glass('#f6fafa'), crystal=K.glass('#eef4f8'), lit=K.glow('#ffe9c6', 8.0), black=K.paint('#17171a', 0.35), silver=K.paint('#cfd2d4', 0.14, 1.0))
    for part in (shell, tables, counter, niche, flowers, lamps): part(**m)
    X, Y = -6.6, (3.12, 4.92, 6.72, 8.52, 9.28); L.ways(K, [(0, 0), (0, 1.6), (1.6, 3.2), (1.6, 7.2), (4.2, 7.35), (6.6, 7.35)], [(0, 1.6), (-2.3, 3.4), (-3.24, 3.42), (-5.76, 3.47), (X, 3.5), (X, 4.4), (X, 4.92), (X, 6.72), (X, 7.6), (X, 8.52), (X, 9.28), (X, 9.55), (-3.4, 8.65), (-1.3, 8.65), (1.6, 7.2)], [(-2.3, 3.4), (-2.2, 4.9), (-1.95, 7.45), (-1.3, 8.65)], [(1.6, 3.2), (3.2, 3.26), (5.74, 3.36), (6.9, 3.4), (7.9, 5.9), (6.6, 7.35)],
           # and in between the tables to every seat: along the bench, to the back wall, round the big table, on the right
           [(X, 3.5), (X, 3.12), (X, 2.5)], *([(X, y), (-8.15, y)] for y in Y), [(X, 9.55), (-6.35, 10.05), (-5.65, 10.07), (-4.28, 10.07), (-3.4, 10.05), (-2.98, 10.25), (-2.98, 11.6)], [(-5.65, 10.07), (-5.65, 11.6)], [(-4.28, 10.07), (-4.28, 11.6)], [(X, 4.4), (-4.85, 4.36), (-3.2, 4.55), (-2.2, 4.9)], [(X, 7.6), (-5.46, 7.55), (-3.85, 7.75), (-1.95, 7.45)], [(-5.76, 3.47), (-5.76, 2.4)], [(-3.24, 3.42), (-3.24, 2.4)], [(5.74, 3.36), (5.84, 1.95)], [(6.9, 3.4), (8.36, 3.2), (8.36, 1.95)], [(3.2, 3.26), (3.2, 5.9)], [(5.74, 3.36), (5.74, 5.15)], staff=[(1.6, 7.2), (2.1, 9.6), (7.6, 9.6)]); L.about(K, (7.6, 5.0, 90), (1.5, 6.0, 40)); K.mark('staff', 0, 0, 0, 0, top='#f5f3ee', legs='#2a2a2e', apron='#23205a'); P.tidy(K)
    K.cam('a', (0.6, 0.4, 1.62), (-2.4, 8.0, 1.15), 17); K.cam('b', (-1.8, 3.0, 1.62), (6.4, 9.6, 1.25), 18); K.cam('c', (1.8, 7.0, 1.62), (-8.0, 4.0, 1.1), 17); K.cam('d', (1.6, 4.2, 1.62), (8.6, 5.2, 1.2), 19)


def shell(K, T, w, d, h, f, floor, joint, wall, white, line, **_):
    L.shell(K, s, floor, wall, white, skirt=white, skirt_h=0.14, slab=(1.2, 1.2), joint=joint)
    # panels of thin moldings on every wall, a cove under the ceiling with its light behind it
    for i in s['closed']:
        A, l = L.side(K, s, i)
        if l < 1.0: continue
        n = max(1, round(l / 1.55)); u = l / n
        for k in range(n):
            a0, a1 = -l / 2 + u * k + 0.13, -l / 2 + u * (k + 1) - 0.13
            for c0, c1 in ((0.30, 0.86), (1.10, 2.72)): A.mold('panel', [(a0, 0, c0), (a1, 0, c0), (a1, 0, c1), (a0, 0, c1)], (0, -1, 0), [[-0.030, 0], [-0.026, 0.010], [-0.010, 0.014], [0, 0.0]], white, closed=True)
        A.box('cove', -l / 2, -0.62, h - 0.44, l / 2, 0, h - 0.36, white, 0.004); A.box('lip', -l / 2, -0.62, h - 0.36, l / 2, -0.59, h - 0.27, white, 0.003); A.box('line', -l / 2 + 0.05, -0.54, h - 0.36, l / 2 - 0.05, -0.51, h - 0.345, line, 0); P.strip_light(A, -l / 2 + 0.2, l / 2 - 0.2, -0.50, h - 0.33, lm=310, k=3800, down=False, aim=14)
    # behind the counter a wall of its own, with a passage at its left end
    T.box('wall', 2.05, WY, 0, w, WY + 0.16, h + 0.01, wall, 0.003, caps=(0, 0)); K.block(2.05, WY, w, WY + 0.16, h); T.box('column', -2.95, 9.3, 0, -2.35, 9.9, h, white, 0.08); K.block(-2.95, 9.3, -2.35, 9.9, h); L.back_door(At(K, 0, d), f, 0.6, white, white); P.smoke(K, f, 1.2, 5.0, h); P.camera(K, f, 1.2, 0.8, h)


def chair(A, quilt, bronze):      # a shell that runs round the back into two low arms, stitched in squares, on four thin legs that lean outward
    P.pillow(A, 'seat', -0.245, -0.25, 0.40, 0.245, 0.20, 0.475, quilt, 0.032, (0, 0, 0.010), (4, 4, 1)); n, k = 12, 4; V, F = [], []
    for side in (0, 1):
        for i in range(n + 1):
            t = math.pi * (-0.04 + 1.08 * i / n); c, q = math.cos(t), math.sin(t); r = 0.275 - 0.040 * side; top = 0.66 + 0.18 * max(0.0, q) ** 1.5
            for j in range(k + 1): z = 0.40 + (top - 0.40) * j / k; lean = 0.05 * (z - 0.40) / 0.44 * max(0, q); V.append((c * (r + 0.01), q * (r - 0.02) + lean - 0.015, z))
    m_ = (n + 1) * (k + 1)
    for i in range(n):
        for j in range(k): a, b = i * (k + 1) + j, (i + 1) * (k + 1) + j; F += [(a, b, b + 1, a + 1), (m_ + a + 1, m_ + b + 1, m_ + b, m_ + a)]
        a, b = i * (k + 1) + k, (i + 1) * (k + 1) + k; F += [(a, b, m_ + b, m_ + a), (m_ + a - k, m_ + b - k, b - k, a - k)]
    for i in (0, n): F += [tuple(q[::-1] if i else q) for q in [((i * (k + 1) + j), (i * (k + 1) + j + 1), (m_ + i * (k + 1) + j + 1), (m_ + i * (k + 1) + j)) for j in range(k)]]
    A.mesh('shell', V, F, quilt, smooth=True, sharp=60); [A.pipe('leg', [(x * 0.19, y * 0.17 - 0.02, 0.41), (x * 0.235, y * 0.235 - 0.02, 0.0)], 0.013, bronze, 7, 1) for x in (-1, 1) for y in (-1, 1)]


def table(A, W, D_, gloss, bronze, round_=False):
    if round_: A.turn('top', [[0.0, 0.715], [W / 2 - 0.02, 0.715], [W / 2, 0.725], [W / 2, 0.745], [W / 2 - 0.008, 0.752], [0.0, 0.752]], 0, 0, 0, gloss, 44); A.turn('foot', [[0.36, 0.0], [0.36, 0.014], [0.12, 0.022], [0.10, 0.05], [0.10, 0.716]], 0, 0, 0, bronze, 28)
    else: A.box('top', -W / 2, -D_ / 2, 0.715, W / 2, D_ / 2, 0.752, gloss, 0.004); A.box('post', -0.06, -0.06, 0.012, 0.06, 0.06, 0.716, bronze, 0.004); A.box('foot', -0.24, -0.22, 0, 0.24, 0.22, 0.014, bronze, 0.004)


def posy(K):      # a tight bunch of white roses in a low white vase, as on every table there
    def f(A):
        petal, core, leaf, vase = K.paint('#f6f2ea', 0.8), K.paint('#efe6cf', 0.8), K.paint('#5d7a4a', 0.7), K.paint('#fbfaf7', 0.2, coat=0.5); A.turn('vase', [[0.0, 0.0], [0.050, 0.0], [0.058, 0.03], [0.055, 0.07], [0.043, 0.110], [0.047, 0.122]], 0, 0, 0, vase, 14)
        for i in range(12):
            u = (i + 0.5) / 12; e = math.acos(1 - u * 0.95); a = i * 2.39996; q = 0.088; x, y, z = q * math.sin(e) * math.cos(a), q * math.sin(e) * math.sin(a), 0.135 + q * 0.92 * math.cos(e); r = 0.036
            A.turn('dome', [[0.0, z - r * 0.9], [r * 0.72, z - r * 0.55], [r, z], [r * 0.86, z + r * 0.52], [r * 0.45, z + r * 0.74], [0.0, z + r * 0.62]], x, y, 0, core if i % 5 == 2 else petal, 8)
        for i in range(7): a = i * 0.8976 + 0.3; c, n = math.cos(a), math.sin(a); V = [(c * 0.045 - n * 0.016, n * 0.045 + c * 0.016, 0.118), (c * 0.045 + n * 0.016, n * 0.045 - c * 0.016, 0.118), (c * 0.135, n * 0.135, 0.105 + 0.02 * (i % 3))]; A.mesh('leaf', V + [(x, y, z - 0.001) for x, y, z in V], [(0, 1, 2), (5, 4, 3)], leaf)
    return P.own(K, 'lm_posy', f)


def tables(K, T, w, d, gloss, bronze, quilt, green, white, r, **_):
    c = P.own(K, 'lm_chair', lambda A: chair(A, quilt, bronze), solid=[[-0.27, -0.27, 0.27, 0.29, 0.8]]); two = P.own(K, 'lm_two', lambda A: table(A, 0.68, 0.68, gloss, bronze), solid=[[-0.34, -0.34, 0.34, 0.34, 0.75]]); big = P.own(K, 'lm_big', lambda A: table(A, 1.5, 1.5, gloss, bronze, True), solid=[[-0.62, -0.62, 0.62, 0.62, 0.75]]); n = 0
    def place(x, y, t, seats, vase=True):
        nonlocal n; n += 1; K.put(t, x, y, solid=True); K.mark('table', x, y, 0.75, 0, id='T%d' % n, r=0.30); vase and K.put(posy(K), x, y, 0.753, h=r.uniform(0, 360), s=0.9, solid=False)
        for a, b, hd in seats: K.put(c, x + a, y + b, h=hd + r.uniform(-5, 5)); f_ = (math.sin(hd * L.D2R), math.cos(hd * L.D2R)); K.mark('seat', x + a, y + b, 0.47, hd, sort='chair', at=[round(x + a - f_[0] * 0.62, 2), round(y + b - f_[1] * 0.62, 2)], plate=[round(x + a + f_[0] * 0.40, 2), round(y + b + f_[1] * 0.40, 2)], table='T%d' % n)
    # the bench along the left wall and round the corner; tables for two before it, chairs across
    sofa = P.own(K, 'lm_bench', lambda A: (A.box('base', -1.17, -0.52, 0.0, 1.17, -0.02, 0.30, white, 0.004), P.pillow(A, 'seat', -1.17, -0.56, 0.30, 1.17, -0.06, 0.46, green, 0.04, (0, 0, 0.012), (3, 1, 1)), P.pillow(A, 'back', -1.17, -0.15, 0.44, 1.17, -0.01, 0.92, green, 0.04, (0, 0.012, 0), (3, 1, 1))), solid=[[-1.17, -0.56, 1.17, 0, 0.92]])
    A = At(K, -w, 0, 90); [A.put(sofa, a, 0, 0) for a in (2.88, 5.23, 7.58, 9.93)]
    for i, y in enumerate((2.5, 4.3, 6.1, 7.9, 9.9)): x = -w + 0.98; place(x, y, two, [(0.66, 0, 270)]); K.mark('seat', -w + 0.32, y, 0.46, 90, sort='bench', at=[round(-w + 0.75, 2), round(y + (0.62 if i < 4 else -0.62), 2)], plate=[round(x - 0.08, 2), y], table='T%d' % n)
    B = At(K, 0, d); [B.put(sofa, a, 0, 0) for a in (-w + 1.78, -w + 4.13, -w + 6.48)]
    for x in (-6.35, -4.95, -3.6): place(x, d - 0.98, two, [(0, -0.66, 0)]); K.mark('seat', x, d - 0.32, 0.46, 180, sort='bench', at=[round(x + 0.62, 2), round(d - 0.75, 2)], plate=[x, round(d - 0.90, 2)], table='T%d' % n)
    place(-4.35, 6.0, big, [(1.02 * math.sin(a), 1.02 * math.cos(a), (math.degrees(a) + 180) % 360) for a in (L.TAU * i / 6 + 0.3 for i in range(6))], vase=False); K.put(posy(K), -4.35, 6.0, 0.753, s=0.95, solid=False)
    for x, y in ((-4.5, 2.35), (4.6, 2.55), (7.1, 1.9), (4.5, 5.2), (-0.32, 3.6), (-0.28, 4.7), (-0.32, 5.8), (-0.28, 6.9)): place(x, y, two, [(-0.64, 0, 90), (0.64, 0, 270)])      # (the last four one behind the other down the middle)
    place(6.4, 5.1, two, [(0, -0.64, 0), (0, 0.64, 180)])


def counter(K, T, r, white, gloss, glass, silver, line, black, crystal, lit, h, f, **_):      # a low wall, then the case; the name on the wall behind it
    A = At(K, 0, CY); A.box('body', CX0, 0.03, 0.10, CX1, 0.72, 0.90, white, 0.004); P.panels(A.at(0, 0.03), CX0, CX1, 0.10, 0.90, white, 6, b=-0.002); A.box('toe', CX0 + 0.03, 0.08, 0, CX1 - 0.03, 0.68, 0.10, silver, 0); A.box('top', CX0 - 0.03, -0.01, 0.90, CX1 + 0.03, 0.75, 0.94, gloss, 0.004, 0); K.block(CX0 - 0.03, CY - 0.02, CX1 + 0.03, CY + 0.75, 1.3); K.wall([(CX1, CY + 0.3), (s['w'] / 2, CY + 0.3)], 0, 0.95)
    n = L.case(K, 'lm_case', 1.40, silver, line, deep=0.62, high=0.40, lean=0.02); [A.put(n, 4.36 + 1.40 * i, 0.06, 0.94, solid=False) for i in range(2)]
    for i in range(2):      # four flavors side by side: slices in front, behind them on a low step the whole cake they are cut from
        a = 3.70 + 1.40 * i; A.box('step', a, 0.285, 0.941, a + 1.32, 0.625, 0.99, gloss, 0.003); L.rack(A, 'C%d' % i, a + 0.66, -0.02, 0.98, 1.4, 'case')
        for q in range(4): L.goods(A, 'C%d' % i, a + 0.33 * q, a + 0.33 * q + 0.33, 0.10, 0.942, 0.17, 0.15, 'slices'); L.goods(A, 'C%d' % i, a + 0.33 * q, a + 0.33 * q + 0.33, 0.31, 0.992, 0.28, 0.16, 'cakes')
    A.put('till_shop', 3.15, 0.40, 0.941, 0, solid=False); A.put('card_reader', 3.42, 0.16, 0.941, 172, solid=False); A.mark('order', 3.2, -0.50, 0.94, 0, at=[3.2, 0.14]); A.mark('stand', 3.2, 1.18, 0, 180, role='clerk', counter=0.94); A.mark('stand', 5.3, 1.18, 0, 180, role='clerk', counter=1.3); L.queue(K, 3.2, CY - 0.5, 0, 2)
    B = At(K, 0, WY); P.cabinet(B, 3.3, 8.9, 0, 0.88, 0.55, white, silver, [(1, 'pair')] * 5, b=-0.55, pull='bar'); B.box('slab', 3.28, -0.57, 0.88, 8.95, 0, 0.92, gloss, 0.003, 0); K.block(3.28, WY - 0.57, 8.95, WY, 0.95); B.put('espresso_machine', 4.0, -0.30, 0.921, 0, solid=False); B.put('tea_pot_white', 7.9, -0.30, 0.921, 200, solid=False); B.put('tw_plates', 7.2, -0.28, 0.921, solid=False); L.goods(B, 'B0', 4.7, 6.8, -0.48, 0.921, 0.40, 0.35, 'boxes'); B.pic('name', 5.9, 2.24, 1.9, 0.62, -0.012); P.strip_light(B, 3.4, 8.6, -0.9, 3.2, lm=230, k=3800, aim=24)
    n = P.own(K, 'lm_drop', lambda B: (B.pipe('cord', [(0, 0, -1.10), (0, 0, 0)], 0.003, silver, 5, 1), B.turn('cap', [[0.05, -1.15], [0.05, -1.13], [0.03, -1.10]], 0, 0, 0, silver, 12), B.turn('shade', [[0.048, -1.30], [0.060, -1.26], [0.064, -1.20], [0.052, -1.15]], 0, 0, 0, crystal, 8, smooth=5), B.turn('bulb', [[0.0, -1.27], [0.020, -1.25], [0.022, -1.21], [0.0, -1.18]], 0, 0, 0, lit, 8)))
    for x in (3.3, 4.4, 5.5, 6.6): K.put(n, x, CY + 0.35, h, solid=False); K.lamp('spot', x, CY + 0.35, h - 1.30, lm=260, k=3800, deg=110, soft=0.9, r=0.05)


def niche(K, w, white, glass, line, silver, **_):      # in the wall on the right, a deep frame with boards of glass: tins and white boxes, and more flowers on top
    A = At(K, w, 0, 270); a0, a1 = -6.9, -3.6; [A.box('frame', *q, white, 0.006) for q in ((a0 - 0.14, -0.38, 0, a0, 0, 2.9), (a1, -0.38, 0, a1 + 0.14, 0, 2.9), (a0, -0.38, 2.62, a1, 0, 2.9))]; P.cabinet(A, a0, a1, 0, 0.88, 0.36, white, silver, [(1, 'pair')] * 4, b=-0.36, pull='knob'); A.box('slab', a0, -0.38, 0.88, a1, 0, 0.90, white, 0.003, 0); A.block(a0 - 0.14, -0.38, a1 + 0.14, 0, 2.9)
    for z in (0.901, 1.30, 1.70, 2.10):
        z > 1 and (A.box('glass', a0, -0.34, z - 0.012, a1, -0.02, z, glass, 0), A.box('line', a0 + 0.02, -0.03, z - 0.03, a1 - 0.02, -0.015, z - 0.018, line, 0))
        for i in range(3): u = (a1 - a0) / 3; L.goods(A, 'A%d' % i, a0 + u * i + 0.04, a0 + u * (i + 1) - 0.04, -0.33, z + 0.001, 0.30, 0.36)
    for i in range(3): L.rack(A, 'A%d' % i, a0 + (a1 - a0) / 3 * (i + 0.5), -0.40, 1.2, 1.1)
    P.strip_light(A, a0 + 0.1, a1 - 0.1, -0.60, 2.75, lm=290, k=3800, aim=24)


def flowers(K, w, white, silver, h, r, **_):      # a tall bunch on a pedestal, at the way to the counter and beside the way in: cream roses in a dome, green hanging over the edge, spikes and bent twigs above
    def bunch(A):
        petal, cream, yolk, leaf, twig, clear = K.paint('#f8f5ee', 0.8), K.paint('#f3e9c9', 0.8), K.paint('#ecd98a', 0.8), K.paint('#5f7f45', 0.7), K.paint('#8a7a66', 0.8), K.glass('#eef6f4'); A.turn('vase', [[0.0, 0.0], [0.085, 0.0], [0.075, 0.03], [0.090, 0.26], [0.115, 0.34]], 0, 0, 0, clear, 18); A.turn('stems', [[0.0, 0.02], [0.055, 0.02], [0.075, 0.33], [0.0, 0.33]], 0, 0, 0, leaf, 10)
        for i in range(58):
            e = math.acos(1 - 1.42 * (i + 0.5) / 58); a = i * 2.39996; q = 0.27 + 0.02 * (i % 3); x, y, z = q * math.sin(e) * math.cos(a), q * math.sin(e) * math.sin(a), 0.52 + 0.30 * math.cos(e); u = 0.056 + 0.010 * (i * 7 % 3)
            A.turn('dome', [[0.0, z - u * 0.8], [u * 0.8, z - u * 0.45], [u, z + u * 0.1], [u * 0.72, z + u * 0.62], [u * 0.30, z + u * 0.56], [0.0, z + u * 0.40]], x, y, 0, (petal, cream, petal, yolk, petal, cream)[i % 6], 9)
        for i in range(22): a = i * 2.39996; c, n = math.cos(a), math.sin(a); d0, z0, L0 = 0.22, 0.40 - 0.02 * (i % 4), 0.20 + 0.05 * (i % 5); V = [(c * d0 - n * 0.03, n * d0 + c * 0.03, z0), (c * d0 + n * 0.03, n * d0 - c * 0.03, z0), (c * (d0 + 0.09) + n * 0.022, n * (d0 + 0.09) - c * 0.022, z0 - L0 * 0.55), (c * (d0 + 0.07), n * (d0 + 0.07), z0 - L0), (c * (d0 + 0.09) - n * 0.022, n * (d0 + 0.09) + c * 0.022, z0 - L0 * 0.55)]; A.mesh('leaf', V + [(x * 0.99, y * 0.99, z) for x, y, z in V], [(0, 1, 2, 3, 4), (9, 8, 7, 6, 5)], leaf)
        for i in range(5): a = 0.6 + i * 1.257; c, n = math.cos(a), math.sin(a); A.turn('spike', [[0.0, 0.0], [0.034, 0.03], [0.030, 0.16], [0.012, 0.30], [0.0, 0.33]], c * 0.11, n * 0.11, 0.80 + 0.05 * (i % 2), yolk if i % 2 else leaf, 7)
        for i in range(9): a = i * 0.698 + 0.2; c, n = math.cos(a), math.sin(a); o = 0.16 * (1 if i % 2 else -1); A.pipe('twig', [(c * 0.08, n * 0.08, 0.70), (c * 0.20 - n * o * 0.4, n * 0.20 + c * o * 0.4, 0.98), (c * 0.30 + n * o, n * 0.30 - c * o, 1.16 + 0.05 * (i % 3)), (c * 0.46 - n * o * 0.6, n * 0.46 + c * o * 0.6, 1.30 + 0.06 * (i % 4))], 0.006, twig, 4, 3)
    b = P.own(K, 'lm_bunch', bunch)
    for x, y, q in ((8.35, 7.6, 140), (2.45, 0.62, 20)): A = At(K, x, y); A.box('stone', -0.22, -0.22, 0, 0.22, 0.22, 0.95, white, 0.004); K.block(x - 0.22, y - 0.22, x + 0.22, y + 0.22, 1.0); K.put(b, x, y, 0.951, h=q, solid=False)
    K.put('orchid', 6.95, CY + 0.46, 0.941, h=195, s=0.95, solid=False)


def crystal_lamp(A, glass, cut, silver, lit, white):      # a chandelier of cut glass: two tiers of curved arms with a candle on each, a crown above them, strings of drops from arm to arm and from the crown down. cut: gray enough to stand out from the white ceiling
    A.pipe('rod', [(0, 0, -0.36), (0, 0, 0)], 0.010, silver, 7, 1); A.turn('rose', [[0.0, -0.05], [0.09, -0.03], [0.09, 0.0]], 0, 0, 0, silver, 16); A.turn('stem', [[0.0, -1.42], [0.035, -1.39], [0.055, -1.33], [0.024, -1.24], [0.085, -1.12], [0.075, -1.08], [0.028, -1.00], [0.055, -0.86], [0.022, -0.78], [0.070, -0.66], [0.022, -0.54], [0.040, -0.46], [0.016, -0.38], [0.0, -0.36]], 0, 0, 0, cut, 12)
    def drop(x, y, z, s=0.022): A.mesh('drop', [(x, y, z), (x + s * 0.5, y, z - s), (x, y + s * 0.5, z - s), (x - s * 0.5, y, z - s), (x, y - s * 0.5, z - s), (x, y, z - s * 2.6)], [(0, 1, 2), (0, 2, 3), (0, 3, 4), (0, 4, 1), (5, 2, 1), (5, 3, 2), (5, 4, 3), (5, 1, 4)], cut)
    for n, R, z, t0 in ((12, 0.74, -1.10, 0.0), (8, 0.46, -0.80, 0.2)):
        P_ = lambda i, r, e: (r * math.cos(t0 + L.TAU * i / n), r * math.sin(t0 + L.TAU * i / n), e)
        for i in range(n):
            A.pipe('arm', [P_(i, 0.04, z - 0.01), P_(i, R * 0.40, z - 0.13), P_(i, R * 0.82, z - 0.09), P_(i, R, z + 0.03)], 0.0125, cut, 7, 3); x, y, _z = P_(i, R, 0); B = A.at(x, y, 180, z + 0.03); B.turn('cup', [[0.012, -0.030], [0.030, -0.012], [0.058, 0.010], [0.054, 0.018], [0.0, 0.004]], 0, 0, 0, cut, 11); B.turn('candle', [[0.014, 0.004], [0.014, 0.105]], 0, 0, 0, white, 8); B.turn('bulb', [[0.0, 0.105], [0.015, 0.125], [0.011, 0.150], [0.0, 0.182]], 0, 0, 0, lit, 7)
            drop(x, y, z - 0.004, 0.034); a, b = P_(i, R, 0), P_(i + 1, R, 0)
            for j in range(1, 6): u = j / 6; drop(a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u, z - 0.01 - 0.11 * math.sin(math.pi * u), 0.017)
            for j in range(1, 7): u = j / 7; drop(x * u, y * u, z + 0.03 + (0.42 if n == 12 else 0.34) * (1 - u) ** 1.6 + 0.01, 0.016)
    for i in range(8): t = L.TAU * i / 8; A.pipe('crown', [(0.02 * math.cos(t), 0.02 * math.sin(t), -0.50), (0.12 * math.cos(t), 0.12 * math.sin(t), -0.58), (0.21 * math.cos(t), 0.21 * math.sin(t), -0.50)], 0.008, cut, 5, 3); drop(0.21 * math.cos(t), 0.21 * math.sin(t), -0.50, 0.028)


def lamps(K, w, d, h, bronze, lit, glass, crystal, silver, white, **_):
    n = P.own(K, 'lm_crystal', lambda A: crystal_lamp(A, glass, K.paint('#a9b1b5', 0.06, 0.7), silver, lit, white)); K.put(n, -4.35, 6.0, h, solid=False); K.lamp('bulb', -4.35, 6.0, h - 0.92, lm=1300, k=2900, r=0.45); L.cans(K, [(x, y) for y in (1.4, 3.6, 7.9) for x in (-7.2, -4.8, -2.0, 0.6, 3.2, 6.0) if not (y > 7 and x > 1)] + [(2.2, 6.4), (7.6, 4.2), (4.4, 9.5), (6.6, 9.5)], h, lm=430, k=3800)
    A = P.own(K, 'lm_sconce', lambda B: (B.turn('plate', [[0.045, 0], [0.045, 0.012], [0.0, 0.016]], 0, 0, 0, bronze, 14, 1), B.pipe('arm', [(0, -0.01, 0), (0, -0.09, -0.02), (0, -0.10, 0.05)], 0.007, bronze, 7, 3), B.turn('shade', [[0.034, 0.05], [0.050, 0.17]], 0, -0.10, 0, glass, 14), B.turn('bulb', [[0.0, 0.06], [0.018, 0.08], [0.018, 0.12], [0.0, 0.14]], 0, -0.10, 0, lit, 8)))
    for x, y, q in [(-w, y, 90) for y in (1.55, 4.65, 7.75, 10.85)] + [(x, d, 180) for x in (-7.45, -5.90, -4.35)] + [(w, y, 270) for y in (1.55, 9.6)]:      # (in pairs)
        B = At(K, x, y, q); [B.put(A, a, 0, 1.86, solid=False) for a in (-0.13, 0.13)]; B.lamp('bulb', 0, -0.16, 1.98, lm=160, k=2850, r=0.07)
    K.lamp('panel', -1.0, 5.4, h - 0.3, lm=1260, k=3800, w=9.0, d=6.0)
