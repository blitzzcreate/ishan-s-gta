# The first home: one furnished room on Lake Ave W, one floor up at the lake end of the house. An old lady's furniture, the brother's room before, and now whoever is looking for him.
# The front is the window over the marina. In the house: the middle one of its three windows there.
import sys, math, random
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'homes'))
from house import House, D2R
from snacks import snack, jar, eggs
from stuff import Stuff, bm_open, laptop, frame_stand, plate_wall, cereal, stool, pizza, remote, keys, hook, cap, drawer_front, hang
from mathutils import Matrix

ROOM = dict(w=5.4, d=6.0, h=2.6, suns=[[175.8, 44], [237.8, 7.6]])
LOOKS = [dict(id='lake')]
WIN = (-0.86, 1.46, 0.20, 2.35); DOOR = (0.62, 1.48, 2.04); BATH = (4.45, 5.21, 2.03)


def fridge(K, H, white, liner, chrome, x, y, h):      # round-shouldered, with a big lever; its door is a thing that moves, and there is something in it
    W, D, T = 0.64, 0.62, 1.42; g = K.paint('#c9d3d2', 0.12); rubber = K.paint('#b9b7ae', 0.7)
    def body(_=None):
        o = K.box('body', -W / 2, -D + 0.075, 0.07, W / 2, 0, T, white, 0.0); K.bevel(o, 0.055, 5); H.cutout(o, K.box('tool', -W / 2 + 0.045, -D - 0.1, 0.20, W / 2 - 0.045, -0.07, T - 0.075, white)); K.box('foot', -W / 2 + 0.03, -D + 0.10, 0.0, W / 2 - 0.03, -0.03, 0.08, K.paint('#4a4844', 0.6)); K.box('grille', -W / 2 + 0.04, -D + 0.082, 0.085, W / 2 - 0.04, -D + 0.09, 0.165, chrome, 0.003, 1)
        x0, x1, y0, y1, z0, z1 = -W / 2 + 0.045, W / 2 - 0.045, -D + 0.075, -0.07, 0.20, T - 0.075; K.add('liner', [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], [(0, 1, 2, 3), (7, 6, 5, 4), (3, 2, 6, 7), (0, 3, 7, 4), (2, 1, 5, 6)], liner)
        K.box('ice', x0 + 0.004, y0 + 0.05, z1 - 0.22, x1 - 0.004, y1, z1 - 0.21, liner, 0.002, 1); K.box('ice_door', x0 + 0.006, y0 + 0.045, z1 - 0.20, x1 - 0.006, y0 + 0.055, z1 - 0.012, K.paint('#d7dedd', 0.35), 0.003, 1); K.box('ice_pull', -0.05, y0 + 0.030, z1 - 0.115, 0.05, y0 + 0.046, z1 - 0.095, chrome, 0.003, 1)
        for z in (0.44, 0.70, 0.93):
            for i in range(15): u = x0 + 0.012 + i * (x1 - x0 - 0.024) / 14; K.pipe('wire', [(u, y0 + 0.055, z), (u, y1 - 0.01, z)], 0.0018, chrome, 4, res=1)
            for v in (y0 + 0.055, y1 - 0.012, (y0 + y1) / 2): K.pipe('wire', [(x0 + 0.002, v, z - 0.002), (x1 - 0.002, v, z - 0.002)], 0.0028, chrome, 5, res=1)
        K.box('crisper', x0 + 0.01, y0 + 0.05, z0 + 0.012, x1 - 0.01, y1 - 0.02, z0 + 0.17, K.paint('#dfe6e4', 0.3), 0.012, 2); K.turn('bulb', [[0.001, -0.03], [0.016, -0.022], [0.02, -0.004], [0.012, 0.012]], 0, y1 - 0.09, z1 - 0.225, K.glow('#ffe9c4', 5))
    b = K.own('fridge_old', body, solid=[[-W / 2, -D, W / 2, 0, T]]); K.put('fridge_old', x, y, h=h)
    def door():
        o = K.box('door', -W / 2, -D, 0.185, W / 2, -D + 0.068, T - 0.002, white, 0.0); K.bevel(o, 0.030, 4); K.box('seal', -W / 2 + 0.02, -D + 0.066, 0.20, W / 2 - 0.02, -D + 0.078, T - 0.03, rubber, 0.004, 1); K.box('inner', -W / 2 + 0.05, -D + 0.07, 0.24, W / 2 - 0.05, -D + 0.083, T - 0.09, liner, 0.004, 1)
        for z in (0.34, 0.66, 0.98): K.box('tray', -W / 2 + 0.06, -D + 0.083, z, W / 2 - 0.06, -D + 0.15, z + 0.008, liner, 0.002, 1); K.box('lip', -W / 2 + 0.06, -D + 0.142, z, W / 2 - 0.06, -D + 0.15, z + 0.055, liner, 0.002, 1)
        K.box('base', -W / 2 + 0.05, -D - 0.016, 0.88, -W / 2 + 0.105, -D + 0.004, 1.06, chrome, 0.008, 2); K.pipe('lever', [(-W / 2 + 0.078, -D - 0.018, 1.03), (-W / 2 + 0.078, -D - 0.05, 0.99), (-W / 2 + 0.080, -D - 0.055, 0.86), (-W / 2 + 0.086, -D - 0.046, 0.76)], 0.0105, chrome, 10); K.box('trim', -W / 2 + 0.03, -D - 0.004, 1.235, W / 2 - 0.03, -D + 0.002, 1.247, chrome, 0.002, 1)
        for u, z in ((W / 2 - 0.012, 0.27), (W / 2 - 0.012, 1.31)): K.box('hinge', u - 0.03, -D - 0.006, z - 0.03, u + 0.012, -D + 0.07, z + 0.03, chrome, 0.005, 1)
    return H.turned(H.new(door), x, y, 0, h), (W, D)


def sink_unit(K, H, white, enamel, chrome, x, y, h, W=1.20):      # a steel cabinet with an enamelled top, the bowl to the right, the drainer to the left
    D, T = 0.60, 0.90
    def f(_=None):
        K.box('carcass', 0, -D + 0.03, 0.10, W, 0, T - 0.03, white, 0.004, 1); K.box('plinth', 0.02, -D + 0.09, 0, W - 0.02, -0.02, 0.10, K.paint('#57534b', 0.7)); y0 = -D + 0.03
        for i in range(3): a, b = 0.012 + i * (W - 0.012) / 3, (i + 1) * (W - 0.012) / 3; drawer_front(K, a, b, y0, 0.735, T - 0.05, white, chrome) if i == 0 else K.box('blind', a, y0 - 0.019, 0.735, b, y0, T - 0.05, white, 0.006, 2); drawer_front(K, a, b, y0, 0.125, 0.725, white, chrome, vertical=1 if i % 2 else -1)
        u0, u1, v0, v1 = W * 0.50, W - 0.07, -D + 0.10, -0.12; top = K.box('top', -0.006, -D - 0.012, T - 0.032, W + 0.006, 0, T, enamel, 0.012, 3); H.cutout(top, K.box('tool', u0, v0, T - 0.1, u1, v1, T + 0.1, enamel, 0.03, 3)); K.uv(top); K.box('back', -0.006, -0.022, T - 0.01, W + 0.006, 0, T + 0.085, enamel, 0.010, 3)
        z = T - 0.19; r = 0.03; bowl = K.box('bowl', u0, v0, z, u1, v1, T - 0.004, enamel, 0.0); K.bevel(bowl, 0.04, 4); bowl.data.flip_normals(); bm_open(bowl, T - 0.05); K.turn('drain', [[0.001, 0.002], [0.026, 0.002], [0.034, 0.005], [0.038, 0.001]], (u0 + u1) / 2, (v0 + v1) / 2, z, chrome, 20)
        for i in range(9): a = 0.07 + i * (W * 0.42) / 9; K.box('rib', a, -D + 0.09, T - 0.001, a + 0.012, -0.10, T + 0.004, enamel, 0.0035, 2)
        c = (u0 + u1) / 2; K.pipe('spout', [(c, -0.055, T), (c, -0.055, T + 0.16), (c, -0.075, T + 0.235), (c, -0.15, T + 0.25), (c, -0.205, T + 0.215), (c, -0.21, T + 0.17)], 0.0105, chrome, 10); K.turn('foot', [[0.03, 0], [0.03, 0.006], [0.016, 0.016], [0.013, 0.03]], c, -0.055, T, chrome, 18)
        for s in (-1, 1): q = c + s * 0.10; K.turn('tap', [[0.022, 0], [0.022, 0.006], [0.013, 0.015], [0.012, 0.045], [0.017, 0.05], [0.017, 0.062], [0.001, 0.068]], q, -0.055, T, chrome, 16); K.pipe('cross', [(q - 0.032, -0.055, T + 0.057), (q + 0.032, -0.055, T + 0.057)], 0.0055, chrome, 8, res=1); K.pipe('cross', [(q, -0.087, T + 0.057), (q, -0.023, T + 0.057)], 0.0055, chrome, 8, res=1)
    K.own('sink_old', f, solid=[[0, -D, W, 0, T]]); K.put('sink_old', x, y, h=h)


def wall_cupboard(K, H, white, knob, x, y, z, h, W=1.20, T=0.62, D=0.32):
    def f(_=None):
        K.box('carcass', 0, -D, 0, W, 0, T, white, 0.004, 1); n = 3
        for i in range(n):
            a, b = 0.008 + i * (W - 0.008) / n, (i + 1) * (W - 0.008) / n; K.box('door', a, -D - 0.019, 0.008, b, -D, T - 0.008, white, 0.005, 2); K.box('panel', a + 0.05, -D - 0.024, 0.06, b - 0.05, -D - 0.018, T - 0.06, white, 0.005, 1); u = b - 0.028 if i % 2 == 0 else a + 0.028; o = K.turn('knob', [[0.006, 0], [0.006, 0.012], [0.013, 0.02], [0.013, 0.026], [0.001, 0.03]], 0, 0, 0, knob, 14); o.data.transform(Matrix.Translation((u, -D - 0.019, 0.07)) @ Matrix.Rotation(90 * D2R, 4, 'X'))
        K.box('shelf', 0, -D + 0.03, -0.20, W, 0, -0.182, white, 0.004, 1); [K.box('cheek', u, -D + 0.05, -0.20, u + 0.016, 0, 0, white, 0.004, 1) for u in (0, W - 0.016)]; K.box('cornice', -0.012, -D - 0.032, T, W + 0.012, 0, T + 0.022, white, 0.007, 2)
    K.own('cupboard_old', f); K.put('cupboard_old', x, y, z, h, solid=False)


def wardrobe(K, H, wood, dark, brass, x, y, h, W=1.16, D=0.56, T=2.02):      # two doors: a plain one that opens, and one with a tall mirror in it
    inner = K.paint('#5b4636', 0.8); out = {}
    def body(_=None):
        K.box('foot', -W / 2 + 0.01, -D + 0.01, 0, W / 2 - 0.01, 0, 0.115, wood, 0.006); K.box('drawer', -W / 2 + 0.05, -D - 0.008, 0.125, W / 2 - 0.05, -D + 0.02, 0.325, wood, 0.006); [K.turn('knob', [[0.009, 0], [0.009, 0.012], [0.018, 0.024], [0.016, 0.034], [0.001, 0.038]], 0, 0, 0, brass, 16).data.transform(Matrix.Translation((s * 0.30, -D - 0.008, 0.225)) @ Matrix.Rotation(90 * D2R, 4, 'X')) for s in (-1, 1)]
        for s in (-1, 1): K.box('side', s * (W / 2 - 0.012) - 0.012, -D + 0.022, 0.115, s * (W / 2 - 0.012) + 0.012, 0, T - 0.10, wood, 0.004); K.box('stile', s * (W / 2 - 0.022) - 0.022, -D, 0.115, s * (W / 2 - 0.022) + 0.022, -D + 0.024, T - 0.10, wood, 0.004); K.pipe('column', [(s * (W / 2 - 0.022), -D - 0.004, 0.36), (s * (W / 2 - 0.022), -D - 0.004, T - 0.14)], 0.011, wood, 10, res=1)
        K.box('rail', -W / 2, -D, 0.33, W / 2, -D + 0.024, 0.365, wood, 0.004); K.box('head', -W / 2, -D, T - 0.17, W / 2, -D + 0.024, T - 0.095, wood, 0.004); K.box('back', -W / 2 + 0.01, -0.016, 0.115, W / 2 - 0.01, -0.002, T - 0.10, inner); K.box('floor', -W / 2 + 0.02, -D + 0.02, 0.335, W / 2 - 0.02, -0.01, 0.355, inner); K.box('post', -0.02, -D, 0.365, 0.02, -D + 0.024, T - 0.17, wood, 0.004)
        K.sweep('cornice', [(W / 2, 0), (W / 2, -D), (-W / 2, -D), (-W / 2, 0)], [[0.0, T - 0.115], [0.006, T - 0.11], [0.010, T - 0.085], [0.030, T - 0.05], [0.036, T - 0.038], [0.050, T - 0.03], [0.050, T - 0.004], [0.044, T], [-0.02, T]][::-1], wood); K.box('top', -W / 2, -D, T - 0.03, W / 2, 0, T - 0.002, wood)
        z0, z1, a, b = 0.375, T - 0.18, 0.024, W / 2 - 0.05; f = K.box('mdoor', a, -D - 0.004, z0, b, -D + 0.018, z1, wood, 0.005); H.cutout(f, K.box('tool', a + 0.062, -D - 0.1, z0 + 0.075, b - 0.062, -D + 0.1, z1 - 0.075, wood)); K.uv(f)
        for (u0, v0, u1, v1) in ((a + 0.052, z0 + 0.062, b - 0.052, z0 + 0.076), (a + 0.052, z1 - 0.076, b - 0.052, z1 - 0.062), (a + 0.052, z0 + 0.062, a + 0.066, z1 - 0.062), (b - 0.066, z0 + 0.062, b - 0.052, z1 - 0.062)): K.box('bead', u0, -D - 0.010, v0, u1, -D + 0.004, v1, dark, 0.004, 1)
        out['mirror'] = (a + 0.062, b - 0.062, z0 + 0.075, z1 - 0.075, -D + 0.002)
        for i, c in enumerate(('#3f4a5c', '#8a8d8f', '#5a2f2b', '#2b2c2f', '#c9c2b2')): u = -0.46 + i * 0.075; hang(K, H, K.mat('cotton', tint=c), u, -D / 2 - 0.01, T - 0.27, i)
        K.pipe('bar', [(-W / 2 + 0.02, -D / 2, T - 0.24), (0.0, -D / 2, T - 0.24)], 0.011, brass, 8, res=1)
    K.own('wardrobe_old', body, solid=[[-W / 2, -D, W / 2, 0, T]]); K.put('wardrobe_old', x, y, h=h)
    def door():
        z0, z1, a, b = 0.375, T - 0.18, -W / 2 + 0.05, -0.024; f = K.box('door', a, -D - 0.004, z0, b, -D + 0.018, z1, wood, 0.005); H.cutout(f, K.box('tool', a + 0.062, -D - 0.1, z0 + 0.075, b - 0.062, -D + 0.004, z1 - 0.075, wood)); K.uv(f); K.box('field', a + 0.082, -D, z0 + 0.095, b - 0.082, -D + 0.006, z1 - 0.095, wood, 0.005, 1); K.box('lock', b - 0.045, -D - 0.008, 1.08, b - 0.018, -D - 0.003, 1.16, brass, 0.002, 1); K.pipe('key', [(b - 0.031, -D - 0.006, 1.12), (b - 0.031, -D - 0.034, 1.12)], 0.0032, brass, 8, res=1); K.turn('bow', [[0.012, -0.0025], [0.016, 0], [0.012, 0.0025]], b - 0.031, -D - 0.04, 1.12, brass, 14)
    return H.turned(H.new(door), x, y, 0, h), out['mirror'], (W, D)


def fringed(K, H, x, y, z0, brass, silk, trim, stand=1.42, r=0.23):      # a standing lamp with a bell shade and a fringe
    if stand > 0.6: K.turn('stand', [[0.135, 0], [0.14, 0.012], [0.12, 0.028], [0.05, 0.04], [0.022, 0.07], [0.014, 0.12], [0.013, 0.55], [0.022, 0.57], [0.028, 0.60], [0.020, 0.63], [0.013, 0.65], [0.012, stand - 0.10], [0.02, stand - 0.08], [0.012, stand - 0.05]], x, y, z0, brass, 24)
    n = 48; V, F = [], []; prof = [(0.36, 0.25), (0.42, 0.22), (0.56, 0.15), (0.74, 0.07), (0.94, 0.012), (1.0, 0.0)]; zt = z0 + stand - 0.05
    for q, zz in prof:
        for i in range(n): a = i / n * 2 * math.pi; rr = r * q * (1 + 0.012 * math.cos(a * 12)) * (1 + (0.03 * abs(math.sin(a * 4)) if q > 0.9 else 0)); V.append((x + rr * math.cos(a), y + rr * math.sin(a), zt + zz))
    for j in range(len(prof) - 1):
        for i in range(n): F.append((j * n + (i + 1) % n, j * n + i, (j + 1) * n + i, (j + 1) * n + (i + 1) % n))
    s = K.add('shade', V, F, silk); K.smooth(s, 60); K.tone(s, lambda px, py, pz: 0.45 + 0.55 * math.exp(-((pz - zt - 0.10) / 0.075) ** 2))
    for q, zz in ((0.36, 0.25), (1.0, 0.0)): K.pipe('piping', [(x + r * q * math.cos(i / 24 * 2 * math.pi), y + r * q * math.sin(i / 24 * 2 * math.pi), zt + zz) for i in range(24)], 0.0045, trim, 6, cyclic=True, res=1)
    V, F = [], []; m = 150; rnd = random.Random(3)
    for i in range(m): a = i / m * 2 * math.pi; b = a + 0.026; l = 0.062 + rnd.uniform(-0.006, 0.006); k = len(V); V += [(x + r * math.cos(a), y + r * math.sin(a), zt), (x + r * math.cos(b), y + r * math.sin(b), zt), (x + r * 1.004 * math.cos((a + b) / 2), y + r * 1.004 * math.sin((a + b) / 2), zt - l)]; F += [(k, k + 1, k + 2), (k + 2, k + 1, k)]
    K.add('fringe', V, F, trim); K.turn('bulb', [[0.001, 0.0], [0.02, 0.008], [0.028, 0.035], [0.02, 0.06], [0.012, 0.08]], x, y, zt + 0.055, K.glow('#ffd9a0', 8), 14); return zt


def bathroom(K, H, tile, floor, wall, white, chrome, trim):      # only what one sees through the gap of the door
    x0, x1, y0, y1, h = -4.45, -2.82, 3.95, 5.75, 2.35; zt = 1.25
    K.add('b_floor', [(x0, y0, 0.012), (x1, y0, 0.012), (x1, y1, 0.012), (x0, y1, 0.012)], [(0, 1, 2, 3)], floor); K.add('b_ceil', [(x0, y1, h), (x1, y1, h), (x1, y0, h), (x0, y0, h)], [(0, 1, 2, 3)], wall)
    for z0, z1, m in ((0, zt, tile), (zt, h, wall)): K.add('b_wall', [(x0, y0, z0), (x0, y1, z0), (x0, y1, z1), (x0, y0, z1), (x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x0, y1, z1), (x1, y0, z0), (x0, y0, z0), (x0, y0, z1), (x1, y0, z1)], [(0, 1, 2, 3), (4, 5, 6, 7), (8, 9, 10, 11)], m)
    a, b, t = BATH; K.add('b_door', [(x1, a, 0), (x1, y0, 0), (x1, y0, h), (x1, a, h), (x1, y1, 0), (x1, b, 0), (x1, b, h), (x1, y1, h), (x1, b, t), (x1, a, t), (x1, a, h), (x1, b, h)], [(0, 1, 2, 3), (4, 5, 6, 7), (8, 9, 10, 11)], wall)
    K.box('b_cap', x0, y0, zt, x0 + 0.018, y1, zt + 0.04, K.paint('#6f8a86', 0.25, coat=0.4), 0.004)
    # a washbasin on a foot
    cy = 4.72; n = 40; P = []
    for q, z, dy in ((0.10, 0.62, 0), (0.17, 0.70, 0), (0.25, 0.80, 0), (0.275, 0.835, 0), (0.28, 0.855, 0), (0.265, 0.862, 0), (0.235, 0.852, 0), (0.20, 0.80, 0.0), (0.13, 0.745, 0), (0.03, 0.73, 0)): P.append((q, z))
    V, F = [], []
    for q, z in P:
        for i in range(n): u = i / n * 2 * math.pi; c, s = math.cos(u), math.sin(u); e = 0.72; V.append((x0 + 0.25 + 0.80 * q * math.copysign(abs(c) ** e, c), cy + 1.02 * q * math.copysign(abs(s) ** e, s), z))
    for j in range(len(P) - 1):
        for i in range(n): F.append((j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i))
    F.append(tuple((len(P) - 1) * n + i for i in range(n))); K.smooth(K.add('basin', V, F, white), 50); K.turn('column', [[0.13, 0], [0.125, 0.03], [0.095, 0.08], [0.08, 0.30], [0.085, 0.55], [0.12, 0.68]], x0 + 0.21, cy, 0.012, white, 24); K.box('ledge', x0, cy - 0.27, 0.845, x0 + 0.10, cy + 0.27, 0.885, white, 0.014, 3)
    for s in (-1, 1): K.turn('tap', [[0.018, 0], [0.018, 0.02], [0.012, 0.03], [0.012, 0.05], [0.02, 0.055], [0.02, 0.066], [0.001, 0.07]], x0 + 0.055, cy + s * 0.12, 0.885, chrome, 14); K.pipe('spout', [(x0 + 0.055, cy + s * 0.12, 0.915), (x0 + 0.10, cy + s * 0.12, 0.925), (x0 + 0.135, cy + s * 0.12, 0.905)], 0.008, chrome, 8)
    K.box('cabinet', x0, cy - 0.24, 1.32, x0 + 0.115, cy + 0.24, 1.94, white, 0.006); K.box('b_mirror', x0 + 0.115, cy - 0.225, 1.335, x0 + 0.119, cy + 0.225, 1.925, K.paint('#aab4b6', 0.04, 1.0), 0.001, 1); K.turn('b_lamp', [[0.05, 0], [0.05, 0.02], [0.062, 0.03], [0.075, 0.06], [0.078, 0.10], [0.06, 0.14], [0.001, 0.155]], x0 + 0.10, cy, 2.02, K.glow('#ffeccf', 7), 20); K.lamp('bulb', x0 + 0.16, cy, 2.08, lm=700, k=3000, r=0.07, group='bath')
    # a glass with a brush, soap, a towel, a shower curtain at the side
    K.turn('glass', [[0.028, 0], [0.033, 0.09], [0.031, 0.09], [0.026, 0.004], [0.001, 0.004]], x0 + 0.06, cy + 0.205, 0.886, K.glass('#dfeeea'), 16); K.pipe('brush', [(x0 + 0.055, cy + 0.20, 0.895), (x0 + 0.075, cy + 0.228, 1.04)], 0.0035, K.paint('#d0563f', 0.35), 6, res=1); K.box('soap', x0 + 0.02, cy - 0.23, 0.886, x0 + 0.075, cy - 0.15, 0.908, K.paint('#d9cf9e', 0.45), 0.009, 3)
    terry = K.mat('terry', tint='#c08578'); K.pipe('ring', [(x0 + 0.012, 4.17, 1.20), (x0 + 0.05, 4.17, 1.20), (x0 + 0.05, 4.33, 1.20), (x0 + 0.012, 4.33, 1.20)], 0.006, chrome, 8, res=1)
    from soft import Grid, lay; import numpy as np
    g = Grid(0.15, 0.95, 8, 22); P = np.stack([x0 + 0.05 + 0.017 * np.sin(np.clip((g.v + 0.475) / 0.95, 0, 1) * math.pi * 2 - math.pi / 2 + 0) * 0 + np.where(g.v > 0, 0.013, -0.011) + 0.004 * np.sin(g.u * 60 + g.v * 7), 4.25 + g.u * (1 + 0.06 * np.sin(g.v * 9)), 1.206 - np.abs(g.v) * 1.02 + 0.0 * g.u], 1); from soft import flat; lay(K, 'towel', P, g.faces(), terry, flat(g), thick=0.006)
    H.K.pipe('b_rod', [(x1 - 0.02, 5.32, 2.02), (x0 + 0.01, 5.32, 2.02)], 0.011, chrome, 8, res=1); c = H.curtain('rear', -4.40, -3.45, 0.12, 2.0, K.mat('cotton', tint='#dfe3dc'), out=5.32 - K.d, folds=8, amp=0.028, seed=4, nz=8, per=6)


# where things are on the one picture that the page paints for this room (87_dwell.js, LAKE): shares of it, from the lower left corner: x0, y0, x1, y1
def R(x0, y0, x1, y1): return (x0 / 1024, 1 - y1 / 1024, x1 / 1024, 1 - y0 / 1024)
SHEETS = dict(map=R(0, 0, 740, 500), pier=R(750, 0, 1024, 183), car=R(750, 190, 1024, 373), kart=R(750, 380, 880, 575), still=R(890, 380, 1024, 480), note1=R(890, 490, 955, 555), note2=R(959, 490, 1024, 555), paper=R(0, 510, 300, 860), missing=R(310, 510, 560, 860), names=R(570, 510, 740, 790), receipt=R(750, 585, 820, 860), ticket=R(830, 585, 1024, 690), card=R(830, 700, 1024, 829), box=R(0, 870, 300, 1024), days=R(310, 870, 560, 1024), mag=R(570, 800, 740, 1024), cereal=R(750, 870, 850, 1024), stitch=R(860, 840, 1024, 1024))


def lived_in(K, H, S, m, art):      # who has been living here: his brother, before that an old lady, and now him
    W = K.w / 2; china = [K.paint('#ece8dc', 0.12, coat=0.7), K.paint('#8fa6b5', 0.14, coat=0.7), K.paint('#dfd5bd', 0.14, coat=0.7), K.paint('#b9563f', 0.16, coat=0.6)]; steel = K.paint('#c4c7ca', 0.2, 1.0); black = K.paint('#1e1f21', 0.4); wool = K.paint('#b02a30', 0.8); card = K.paint('#b08a5e', 0.85); tape = K.paint('#c9a873', 0.25, coat=0.4); paper = K.paint('#e6dfcf', 0.8); P = lambda n, *a, **q: S.lib(n, *a, **q)
    # ----- the wall over the desk: everything he knows so far
    B, a0 = 'rear', -0.52; pins = [K.paint(c, 0.3, coat=0.5) for c in ('#c22f2c', '#2f62b5', '#e0b13a', '#e9e6de')]
    q = dict(map=S.sheet(B, a0, 1.58, 0.90, 0.61, art, SHEETS['map'], 0.4, 0.012), pier=S.sheet(B, a0 - 0.66, 1.74, 0.18, 0.12, art, SHEETS['pier'], -4, pin=pins[0]), car=S.sheet(B, a0 - 0.63, 1.56, 0.18, 0.12, art, SHEETS['car'], 3, pin=pins[1]), kart=S.sheet(B, a0 + 0.60, 1.80, 0.12, 0.18, art, SHEETS['kart'], 5, pin=pins[0]), still=S.sheet(B, a0 + 0.62, 1.56, 0.19, 0.142, art, SHEETS['still'], -3, pin=pins[2]), missing=S.sheet(B, a0 - 0.62, 1.27, 0.215, 0.301, art, SHEETS['missing'], 2, 0.016, pin=pins[0]), paper=S.sheet(B, a0 + 0.68, 1.28, 0.20, 0.235, art, SHEETS['paper'], -2, 0.012, pin=pins[1]), names=S.sheet(B, a0 + 0.42, 1.205, 0.14, 0.23, art, SHEETS['names'], 3, 0.014, lift=0.004, pin=pins[3]), n1=S.sheet(B, a0 - 0.40, 1.93, 0.076, 0.076, art, SHEETS['note1'], -6, 0.012), n2=S.sheet(B, a0 + 0.30, 1.945, 0.076, 0.076, art, SHEETS['note2'], 4, 0.012), ticket=S.sheet(B, a0 - 0.40, 1.21, 0.15, 0.081, art, SHEETS['ticket'], -5, pin=pins[2]))
    c = [S.pin(B, a0 + u, 1.58 + v, pins[k], 0.004) for u, v, k in ((-0.24, 0.16, 0), (-0.17, 0.05, 0), (0.20, 0.13, 1), (0.05, -0.16, 0), (0.13, -0.21, 2), (-0.43, 0.28, 3), (0.43, 0.28, 3), (-0.43, -0.28, 3), (0.43, -0.28, 3))]; [S.string(L, wool) for L in ([q['pier'], c[0], c[1], q['car']], [c[1], c[3], q['missing']], [q['kart'], c[2], c[3]], [c[3], c[4], q['paper']], [c[2], q['still']])]
    # ----- the desk
    T = 0.751; laptop(K, S, -0.50, 5.70, T, 176, black, art); S.mug(-0.08, 5.60, T, china[3], 200, full=K.paint('#2a1a12', 0.05)); S.on(-0.86, 5.62, T, 0.21, 0.145, art, SHEETS['mag'], 78); S.on(-0.12, 5.80, T, 0.16, 0.22, art, SHEETS['paper'], -14); S.on(-0.21, 5.52, T + 0.001, 0.055, 0.20, art, SHEETS['receipt'], 24, 0.012); P('desk_lamp', -0.93, 5.86, T, h=150, solid=False)
    pen = [K.box('pen', -0.07, -0.004, 0, 0.07, 0.004, 0.008, K.paint(k, 0.35), 0.0035, 2) for k in ('#23407a', '#b02a30')]; S.move(pen[:1], -0.24, 5.66, T, 35); S.move(pen[1:], -0.03, 5.70, T, -62); K.turn('tapeball', [[0.018, 0], [0.024, 0], [0.024, 0.018], [0.018, 0.018], [0.018, 0]], 0.09, 5.86, T, wool, 20); H.cable([(-0.50, 5.86, T + 0.01), (-0.56, 5.93, T + 0.004), (-0.72, 5.965, T - 0.03), (-0.80, 5.975, 0.35)], black)
    # ----- beside the desk: what was his brother's
    S.moving_box(-1.62, 5.72, 0, 0.46, 0.36, 0.34, card, tape, 8, open_=(100, 128, 112, 95), text=(art, SHEETS['box'], 0.22, 0.113)); P('row_books', -1.66, 5.72, 0.09, h=188, solid=False); K.turn('cup', [[0.035, 0], [0.036, 0.012], [0.012, 0.03], [0.011, 0.09], [0.03, 0.12], [0.045, 0.17], [0.05, 0.22], [0.047, 0.22], [0.04, 0.17], [0.001, 0.13]], -1.46, 5.80, 0.16, m['brass'], 24); S.moving_box(-2.22, 5.66, 0, 0.52, 0.40, 0.36, card, tape, -5, open_=None); S.moving_box(-2.20, 5.69, 0.362, 0.42, 0.34, 0.28, card, tape, 7, open_=None, text=(art, SHEETS['box'], 0.20, 0.103)); K.block(-2.5, 5.42, -1.36, 6.0, 0.6); P('ukulele', -1.20, 5.86, 0, h=184, solid=False)
    # ----- the bed's side: a lamp, a phone that charges, a book, the two of them in a frame
    T = 0.702; x, y = 2.45, 0.70; S.lamp_small(x + 0.02, y + 0.12, T, china[1], K.glow('#efc48c', 1.5), m['trim']); K.lamp('bulb', x - 0.02, y + 0.10, T + 0.25, lm=135, k=2600, r=0.10, group='bed'); ph = K.box('phone', -0.037, -0.076, 0, 0.037, 0.076, 0.008, black, 0.004, 2); sc = K.box('glow', -0.034, -0.072, 0.0078, 0.034, 0.072, 0.0084, K.glow('#7f9ad0', 0.5)); S.move([ph, sc], x - 0.13, y - 0.06, T, 74); H.cable([(x - 0.055, y - 0.04, T + 0.004), (x + 0.02, y - 0.10, T + 0.003), (x + 0.16, y - 0.13, T + 0.002), (x + 0.235, y - 0.12, T - 0.06), (x + 0.236, y - 0.10, 0.32)], paper)
    o = H.book(0.125, 0.19, 0.022, K.paint('#2f5a55', 0.55), paper, stand=False); S.move(o, x - 0.10, y + 0.10, T, 205); g = S.glass(x + 0.02, y - 0.14, T, fill=0.55); frame_stand(K, S, x + 0.13, y - 0.02, T, 0.105, 0.075, m['brass'], art, SHEETS['pier'], 250)
    # ----- pictures on the old wallpaper
    dk = K.paint('#3b2a1e', 0.35, coat=0.3); gold = K.paint('#9c7d42', 0.35, 0.8); mount = K.paint('#e9e2d2', 0.8)
    S.frame('right', 1.72, 1.62, 0.27, 0.303, gold, art, 0.024, 0.02, None, SHEETS['stitch'], 0.8); P('picture_frame_gold', W, 2.98, 1.62, h=270, solid=False, art='art2'); S.frame('front', 2.14, 1.62, 0.22, 0.148, dk, art, 0.016, 0.016, (0.018, mount), SHEETS['card'], -1.2); [plate_wall(K, S, 'left', u, v, q_, china[k]) for u, v, q_, k in ((5.62, 1.58, 0.105, 1), (5.78, 1.36, 0.085, 0))]
    # ----- the kitchen: what was eaten off yesterday, what will be cooked tomorrow
    X = -W; T = 0.902; S.rack(X + 0.33, 2.38, T + 0.004, steel, china[:3], 90); S.mug(X + 0.42, 2.70, T, china[1], 100); S.move([K.turn('soap', [[0.026, 0], [0.028, 0.01], [0.028, 0.12], [0.012, 0.145], [0.011, 0.165], [0.015, 0.166], [0.015, 0.185], [0.001, 0.187]], 0, 0, 0, K.paint('#7fb06a', 0.15, coat=0.5), 18)], X + 0.07, 3.20, T); S.move([K.box('sponge', -0.05, -0.034, 0, 0.05, 0.034, 0.026, K.paint('#d7b63f', 0.9), 0.006, 2), K.box('scour', -0.05, -0.034, 0.026, 0.05, 0.034, 0.033, K.paint('#4d7a4a', 0.95), 0.004, 1)], X + 0.12, 3.06, T, 70)
    S.kettle(X + 0.46, 1.68, 0.862, K.paint('#a53a2c', 0.18, coat=0.7), black, 200); S.pan(X + 0.22, 1.90, 0.862, m['iron'], -28); [S.tin(X + 0.12, 2.16 + i * 0.125, 1.375, c, 0.050 - i * 0.004, 0.155 - i * 0.02) for i, c in enumerate(('#8e4a3a', '#7f8f74', '#c2a35a'))]
    [S.mug(X + 0.16, 2.60 + i * 0.105, 1.375, china[i % 4], 40 + i * 77) for i in range(4)]; cereal(K, S, X + 0.17, 3.10, 1.376, art, SHEETS['cereal'], 78); S.carton(X + 0.14, 3.30, T, 0.10, 0.10, 0.19, '#e4ded0', 12, ((0.35, 0.75, '#5a7f9c'),));  S.towel(X + 0.688, 1.79, 0.712, K.mat('gingham', tint='#c9d2c4'), 0.30, 0.52, 90, 0.42)
    S.bowl(X + 0.40, 3.55, 1.424, china[0], 0.10, 0.055); [S.move([K.turn('fruit', [[0.004, 0.0], [0.024, 0.008], [0.035, 0.03], [0.030, 0.056], [0.010, 0.064], [0.002, 0.058]], 0, 0, 0, K.paint(c, 0.35, coat=0.2), 18)], X + 0.40 + u, 3.55 + v, 1.424 + 0.018) for u, v, c in ((0.03, 0.02, '#b8402c'), (-0.035, 0.015, '#c9a13a'), (0.0, -0.045, '#a8522c'))]
    H.box('days', 'left', 1.70, 1.90, -0.004, -0.001, 1.50, 1.80, paper, 0.0008, 1); S.sheet('left', 1.80, 1.65, 0.196, 0.292, art, SHEETS['days'], 0, 0.005, 0.0048, pin=pins[0]);
    # ----- in front of the television: supper
    x, y = -1.52, 1.86; stool(K, S, x, y, m['walnut']); T = 0.452; pizza(K, S, x, y, T, card, art, 24); S.can(-0.62, 1.95, 0.003, '#2f6f86'); S.can(-1.20, 1.60, 0.003, '#a8322c', lie=35); S.bottle(-1.92, 2.35, 0.002, '#4a2f18', '#d9c79a'); remote(K, S, -0.83, 2.52, 0.455, black, 40)
    # ----- on the windowsill, on the floor under it
    green = K.paint('#5f7f45', 0.55); S.plant(-0.62, 0.055, WIN[2] + 0.001, K.paint('#a8583a', 0.8), green, K.paint('#c9403f', 0.6), 0.060, 3, 26, 0.17); P('plant_pot_b', 1.30, 0.40, 0, h=20, solid=False); P('binoculars', 0.62, 0.045, WIN[2] + 0.001, h=205, solid=False); P('jug', 1.02, 0.03, WIN[2] + 0.001, h=30, solid=False); [S.move([K.turn('stone', [[0.003, 0], [0.8 * e, 0.12 * e], [e, 0.42 * e], [0.7 * e, 0.75 * e], [0.003, 0.82 * e]], 0, 0, 0, K.paint(c, 0.55), 14)], u, 0.05 + 0.02 * (i % 2), WIN[2], 40 * i, 0, 8) for i, (u, e, c) in enumerate(((0.20, 0.022, '#8b8f90'), (0.255, 0.017, '#b9a58c'), (0.31, 0.025, '#5f666b'), (0.36, 0.014, '#d5cfc2')))]
    # ----- by the door: keys in a bowl, coats, shoes, the mail
    H.box('ledge', 'right', 5.02, 5.52, -0.16, 0, 1.02, 1.045, m['walnut'], 0.005, 2); [H.box('bracket', 'right', u, u + 0.018, -0.12, 0, 0.94, 1.02, m['walnut'], 0.004, 1) for u in (5.10, 5.42)]; P('keys_bowl', W - 0.085, 5.36, 1.046, h=250, solid=False); [S.on(W - 0.085, 5.15 + 0.012 * i, 1.0455 + 0.0012 * i, 0.10, 0.19, art, SHEETS['receipt'] if i == 2 else SHEETS['ticket'], 90 + 7 * i - 8) for i in range(3)]
    H.box('board', 'right', 4.98, 5.80, -0.022, 0, 1.60, 1.69, m['walnut'], 0.006, 2); [hook(K, S, H, 'right', 5.08 + 0.21 * i, 1.645, m['brass']) for i in range(4)]; P('hung_coat_side', W - 0.10, 5.09, 1.66, h=270, solid=False); P('hung_knit', W - 0.09, 5.50, 1.66, h=270, solid=False); P('ware_hat_cap', W - 0.12, 5.71, 1.57, h=250, solid=False); P('ware_sneakers', W - 0.24, 5.12, 0, h=262, solid=False); P('ware_boots', W - 0.24, 5.52, 0, h=278, solid=False); P('umbrella_stand', W - 0.16, 4.86, 0, h=270); P('doormat', 1.05, 5.58, 0, h=180, solid=False); P('switch', 1.72, 6.0, 1.18, h=180, solid=False)
    # ----- half unpacked
    P('duffel', 0.35, 4.30, h=300); P('backpack', 2.40, 2.92, h=250); P('books_stack', -2.20, 5.42, 0, h=205, solid=False); P('magazine', 0.42, 3.05, 0.016, h=230, solid=False); P('hoodie_floor', -0.35, 4.15, 0.002, h=40, solid=False); P('granny_on_chair', -1.02, 2.72, h=222, solid=False); P('jeans_floor', 1.75, 3.05, 0.002, h=120, solid=False); P('rug_persian_big', -0.55, 2.16, h=93, solid=False); P('smoke_detector', 1.0, 4.6, K.h, h=180, solid=False); P('clock', -W, 3.72, 1.96, h=90, solid=False); K.mark('clock', -W, 3.72, 1.96, 90); P('broom', -2.50, 4.24, 0, h=70, solid=False); P('bin', -2.44, 1.22, 0, h=90); P('basket_wicker', 2.36, 4.72, 0, h=250, solid=False); [P('outlet', *q_, solid=False) for q_ in ((-1.0, 6.0, 0.32, 180), (W, 0.40, 0.32, 270), (-W, 1.30, 0.32, 90))]


def fridge_door_notes(K, S, X, art):      # held by magnets, on the door itself: they go along with it
    pins, out = [K.paint(c, 0.3, coat=0.5) for c in ('#c22f2c', '#2f62b5', '#e0b13a')], []
    for (v, z, w, h, k, a) in ((3.62, 1.12, 0.076, 0.076, 'note2', 5), (3.83, 1.13, 0.10, 0.067, 'car', -4), (3.80, 0.98, 0.055, 0.15, 'receipt', 3)): o = S.H.paper(art, w, h, v, 0, z, a, 0.006, wall='left', lift=0.0015, name='magnet'); S.clip(o, SHEETS[k]); o.data.transform(Matrix.Translation((0.632, 0, 0))); q = K.turn('magnet', [[0.011, 0], [0.011, 0.004], [0.001, 0.0045]], 0, 0, 0, pins[S.r.randrange(3)], 14); q.data.transform(Matrix.Translation((X + 0.634, v, z + h / 2 - 0.012)) @ Matrix.Rotation(90 * D2R, 4, 'Y')); out += [o, q]
    return out
def in_door(K, S, X): x = X + 0.522; return S.bottle(x, 3.56, 0.350, '#8e2a1f', '#e9e2cf', '#e9e6de', h=0.20, r=0.026) + S.bottle(x, 3.64, 0.350, '#c9a23a', '#f2ead0', '#a8322c', h=0.17, r=0.024) + S.bottle(x, 3.86, 0.350, '#3a2418', '#d9c79a') + S.can(x, 3.60, 0.668, '#6f9a55')      # (bottles in the trays of the door: they go along with it)
def stocked(K, S, X, cream):      # what is in the fridge: hers in glass and enamel, his in cardboard and tin
    red, tin = K.paint('#a8322c', 0.35, coat=0.3), K.paint('#c9a94a', 0.3, 0.7); snack(K, S, 'soda', X + 0.47, 3.60, 0.932); S.can(X + 0.41, 3.53, 0.932, '#b8322c', '#f0ece2'); jar(K, X + 0.42, 3.74, 0.932, '#6f7f2f', red); jar(K, X + 0.33, 3.84, 0.932, '#7a2433', tin, 0.032, 0.09); jar(K, X + 0.44, 3.88, 0.932, '#b5762a', tin, 0.030, 0.10)
    K.lamp('bulb', X + 0.40, 3.72, 1.085, lm=70, k=3400, r=0.02, group='fridge'); K.lamp('bulb', X + 0.40, 3.72, 0.66, lm=26, k=3400, r=0.02, group='fridge')      # (its own light, shut in with it; another one stands for what the shelves let through)
    snack(K, S, 'pizza', X + 0.42, 3.60, 0.702, 215, K.paint('#e4e2d8', 0.2, coat=0.5)); eggs(K, X + 0.42, 3.83, 0.702); S.bowl(X + 0.22, 3.60, 0.702, K.paint('#5f7f8f', 0.2, coat=0.6), 0.08, 0.06); snack(K, S, 'milk', X + 0.46, 3.88, 0.442, 75); S.pot(X + 0.36, 3.62, 0.442, K.paint('#b9563f', 0.2, coat=0.7), K.paint('#1b1b1c', 0.4), 0.115, 0.105, 60)


def build(K):
    H = House(K); r = random.Random(3); K.H = H
    trim = K.paint('#e4ddcb', 0.36, coat=0.2, name='trim'); white = K.paint('#ece6d6', 0.28, coat=0.4, name='enamel'); cream = K.paint('#e6dcc0', 0.22, coat=0.6, name='fridge'); liner = K.paint('#eef0ec', 0.35); chrome = K.paint('#c9ccd0', 0.14, 1.0); brass = K.paint('#a98645', 0.32, 1.0); dark = K.paint('#2f2620', 0.45); iron = K.paint('#3a3a3a', 0.5, 0.6)
    floor = K.mat('wood_floor_worn', tint='#c9bda8', rough=1.1); paper = K.mat('wallpaper_rose'); dado = K.mat('planks_white', tint='#ddd6c3'); ceil = K.mat('plaster', tint='#ebe5d6'); walnut = K.mat('wood_walnut', tint='#c9a68c', rough=0.8); K.suns = ROOM['suns']
    # ----- the shell
    zd = 0.90; low = (dado, paper, zd); a0, a1, z0, z1 = WIN; d0, d1, dz = DOOR; b0, b1, bz = BATH
    H.floor(floor, ceil); H.walls({'front': low, 'left': low, 'rear': low, 'right': low}, [dict(wall='front', a0=a0, a1=a1, z0=z0, z1=z1, deep=0.24), dict(wall='rear', a0=d0, a1=d1, z0=0, z1=dz, deep=0.10), dict(wall='left', a0=b0, a1=b1, z0=0, z1=bz, deep=0.12)], reveal=trim)
    gaps = [('rear', d0 - 0.09, d1 + 0.09), ('left', b0 - 0.09, b1 + 0.09)]; H.along('skirt', [[0.016, 0], [0.016, 0.10], [0.011, 0.118], [0.004, 0.126], [0, 0.126]], trim, gaps); H.along('dado', [[0, 0], [0.012, 0.0], [0.016, 0.012], [0.030, 0.026], [0.030, 0.038], [0.006, 0.046], [0, 0.046]], trim, gaps + [('front', a0 - 0.09, a1 + 0.09)], z=zd); H.along('cove', [[0, -0.075], [0.010, -0.075], [0.016, -0.060], [0.045, -0.022], [0.058, -0.016], [0.062, 0], [0, 0]], trim, z=K.h)
    H.window('front', a0, a1, z0, z1, trim, cols=(0.5,), rows=(0.27,), opens=((0, 0), (1, 0), (0, 1)), latch=brass); H.casing('front', a0, a1, z0, z1, trim, sill=0.055)
    H.casing('rear', d0, d1, 0, dz, trim, floor=True); H.casing('left', b0, b1, 0, bz, trim, floor=True)
    H.turned(H.leaf(d1 - d0 - 0.008, dz - 0.008, trim, panels=((.15, .06, .46, .42), (.54, .06, .85, .42), (.15, .49, .46, .93), (.54, .49, .85, .93)), knob=brass, plate=brass), d0 + 0.004, K.d + 0.035, 0.006, 180);
    leaf = H.leaf(b1 - b0 - 0.008, bz - 0.008, trim, panels=((.16, .07, .84, .42), (.16, .49, .84, .93)), knob=brass, plate=brass); H.turned(leaf, -K.w / 2 - 0.10, b1 - 0.006, 0.014, 180 - 197)      # (the bathroom door stands ajar, inward)
    bathroom(K, H, K.mat('tile_glazed', tint='#dfe8e4'), K.mat('tile_hex'), K.paint('#cfd8cd', 0.6), K.paint('#f0f1ee', 0.12, coat=0.6), chrome, trim); K.wall([(-K.w / 2, b0), (-K.w / 2, b1)])
    H.box('heater', 'front', a0 + 0.06, a1 - 0.10, -0.066, -0.002, 0.025, 0.165, white, 0.010, 2); H.box('heater', 'front', a0 + 0.07, a1 - 0.11, -0.070, -0.060, 0.045, 0.075, dark, 0.003, 1)      # an electric heater along the foot of the window
    # ----- the kitchen corner, along the left wall
    X = -K.w / 2; tile = K.mat('tile_glazed', tint='#cfdccb'); K.box('splash', X, 1.50, 0.90, X + 0.010, 3.36, 1.36, tile, 0.002, 1); sink_unit(K, H, cream, white, chrome, X, 2.08, 90); wall_cupboard(K, H, cream, chrome, X, 2.08, 1.56, 90); K.put('stove_old', X + 0.34, 1.79, h=90)
    art = K.slot('art1', 1.2, 1.2, 0.72); S = Stuff(K, H); door, (fw, fd) = fridge(K, H, cream, liner, chrome, X + 0.01, 3.72, 90); H.part(door + in_door(K, S, X) + fridge_door_notes(K, S, X, art), 'fridge_door', (X + fd - 0.02, 3.72 + fw / 2 - 0.012, 0)); K.mark('fridge', X + fd, 3.72, 1.0, 270, at=[X + 1.18, 3.66], swing=1.75); stocked(K, S, X, cream)
    # ----- the bed under the wall with the map, the window beside it
    K.put('bed_iron', 1.625, 1.72, h=270); K.mark('bed', 1.60, 1.72, 0.57, 270, at=[1.55, 2.72], w=1.16, l=1.9); K.put('nightstand_old', 2.45, 0.70, h=270); K.block(2.2, 0.40, 2.7, 1.02, 0.72)
    # ----- the wardrobe with its mirror
    door, (m0, m1, mz0, mz1, my), (ww, wd) = wardrobe(K, H, walnut, dark, brass, K.w / 2, 3.96, 270); H.part(door, 'closet_door', (K.w / 2 - wd - 0.004, 3.96 + ww / 2 - 0.05, 0)); c = (m0 + m1) / 2; K.mark('mirror', K.w / 2 + my, 3.96 - c, (mz0 + mz1) / 2, 270, w=round(m1 - m0, 3), hh=round(mz1 - mz0, 3)); K.mark('closet', K.w / 2 - wd, 3.96 - c, 1.0, 90, at=[K.w / 2 - wd - 1.05, 3.96 - c - 0.05], swing=-1.9)
    # ----- a chair in front of the television, a lamp behind it
    K.put('armchair_old', -1.02, 2.72, h=222); K.mark('sofa', -1.02, 2.72, 0.44, 222, sort='sofa', at=[-0.74, 1.94]); fringed(K, H, -0.50, 3.24, 0, brass, K.glow('#e9b27a', 1.6), K.paint('#8c4f42', 0.7)); K.lamp('bulb', -0.50, 3.24, 1.47, lm=520, k=2600, r=0.05, group='sofa'); K.block(-0.62, 3.12, -0.38, 3.36, 1.6)
    K.put('dresser_old', -2.06, 0.50, h=36); K.put('tv_old', -2.07, 0.52, 0.622, h=38, solid=False); K.mark('tv', -2.07, 0.52, 0.86, 38)
    # ----- the desk where the looking for him goes on
    S.table(-0.42, 5.69, 1.24, 0.58, 0.75, walnut, 180, drawer=0.46, knob=brass, name='desk_plain'); K.put('chair_old', -0.62, 4.86, h=28); K.mark('desk', -0.42, 5.69, 0.75, 0, at=[-0.02, 5.08])
    lived_in(K, H, S, dict(trim=trim, white=white, cream=cream, chrome=chrome, brass=brass, dark=dark, iron=iron, walnut=walnut), art)
    # ----- curtains
    gold = K.mat('jacquard', tint='#a98a4c'); H.rod('front', a0 - 0.52, a1 + 0.50, z1 + 0.125, brass, out=-0.10); H.curtain('front', a0 - 0.46, a0 + 0.06, 0.03, z1 + 0.13, gold, out=-0.10, folds=7, amp=0.036, seed=2); H.curtain('front', a1 - 0.04, a1 + 0.44, 0.03, z1 + 0.13, gold, out=-0.10, folds=7, amp=0.036, seed=5)
    # ----- light
    K.turn('rose', [[0.075, 0], [0.075, -0.012], [0.06, -0.03], [0.05, -0.036]][::-1], 0.05, 3.35, K.h, trim, 24); g = K.turn('globe', [[0.001, -0.24], [0.05, -0.235], [0.10, -0.205], [0.125, -0.16], [0.12, -0.115], [0.085, -0.07], [0.052, -0.05], [0.05, -0.035]], 0.05, 3.35, K.h, K.glow('#ffe8c6', 2.6), 32); K.lamp('bulb', 0.05, 3.35, K.h - 0.16, lm=900, k=2750, r=0.11)
    K.mark('exit', (d0 + d1) / 2, K.d, 0, 180, at=[(d0 + d1) / 2 - 0.02, 5.35]); K.mark('window', 0.1, 0, 1.4, 180, at=[0.12, 0.62])
    K.wall([(-K.w / 2, 0), (K.w / 2, 0), (K.w / 2, K.d), (-K.w / 2, K.d), (-K.w / 2, 0)])
    K.mark('way', 0, 0, pts=[[1.03, 5.35], [1.2, 4.4], [0.6, 3.75]]); K.mark('way', 0, 0, pts=[[0.6, 3.75], [-1.45, 3.7]]); K.mark('way', 0, 0, pts=[[0.6, 3.75], [0.05, 2.6], [-0.1, 1.0], [0.12, 0.62]])
    K.cam('see_in', (1.12, 5.72, 1.60), (-0.35, 0.0, 1.02), 19); K.cam('see_back', (0.05, 0.42, 1.60), (0.10, 6.0, 1.05), 19); K.cam('see_kitchen', (0.9, 3.9, 1.55), (-2.7, 2.5, 0.95), 22); K.cam('desk', (0.2, 3.2, 1.5), (-0.7, 6.0, 1.15), 26); K.cam('mirror', (0.3, 3.0, 1.5), (2.7, 4.2, 1.0), 24)
    K.cam('c_window', (0.16, 0.30, 1.60), (0.6, -14.0, 0.1), 20); K.cam('c_bed', (0.05, 2.95, 1.50), (1.85, 1.45, 0.62), 25); K.cam('c_sofa', (-0.99, 2.70, 1.17), (-2.05, 0.55, 0.84), 24); K.cam('c_desk', (-0.34, 4.32, 1.58), (-0.42, 6.0, 1.47), 21)      # (c_: where one looks from while doing something there)
