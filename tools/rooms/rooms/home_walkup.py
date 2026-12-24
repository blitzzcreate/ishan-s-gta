# The third home: an old apartment over the shops of Old Main in Bellevue, one flight up, done up well: moldings, a marble fireplace, green velvet, a kitchen in the color of sage, the bed behind an arch.
# Somebody lives here who has learned to wait and to plan: a suit on the door, records, and on the round table the drawings of a tower.
# The front is the south, three windows over the trees of Main Street.
import sys, math, random
from pathlib import Path
sys.path[:0] = [str(Path(__file__).resolve().parent.parent / 'homes'), str(Path(__file__).resolve().parent)]
from house import House, D2R
from snacks import snack, jar, eggs
from stuff import Stuff, keys, frame_stand, hook, bm_open, drawer_front, plate_wall
from mathutils import Matrix, Vector

ROOM = dict(w=8.6, d=8.8, h=3.05, suns=[[221.6, 44], [283.6, 7.6]])
LOOKS = [dict(id='walkup')]
R = lambda x0, y0, x1, y1: (x0 / 1024, 1 - y1 / 1024, x1 / 1024, 1 - y0 / 1024)
SHEETS = dict(map=R(0, 0, 740, 500), pier=R(750, 0, 1024, 183), car=R(750, 190, 1024, 373), kart=R(750, 380, 880, 575), names=R(570, 510, 740, 790), mag=R(570, 800, 740, 1024), receipt=R(750, 585, 820, 860), card=R(830, 700, 1024, 829), ticket=R(830, 585, 1024, 690), paper=R(0, 510, 300, 860), note1=R(890, 490, 955, 555), note2=R(959, 490, 1024, 555))
WINS = [(-3.44, -2.36), (-0.54, 0.54), (2.36, 3.44)]; Z0, Z1 = 0.62, 2.42; DOOR = (-0.46, 0.44, 2.12); PY = 5.65; ARCH = (1.45, 3.75, 2.02)      # PY: where the rear part begins; the arch in its wall: from, to, where it begins to bend


def sash_window(K, H, a0, a1, z0, z1, frame, brass):      # two sashes that slide past each other, six small panes over one large one
    g = K.glass('#f0f6f4'); wall = 'front'; b = lambda n, u0, u1, v0, v1, o0, o1, e=0.004: H.box(n, wall, u0, u1, o0, o1, v0, v1, frame, e, 1); m = (z0 + z1) / 2; f = 0.036; b('frame', a0, a0 + f, z0, z1, 0.07, 0.19); b('frame', a1 - f, a1, z0, z1, 0.07, 0.19); b('frame', a0 + f, a1 - f, z1 - f, z1, 0.07, 0.19); b('frame', a0 + f, a1 - f, z0, z0 + f, 0.07, 0.19)
    def sash(v0, v1, o, nx, nz):
        s = 0.042; u0, u1 = a0 + f, a1 - f; b('sash', u0, u0 + s, v0, v1, o - 0.018, o + 0.018); b('sash', u1 - s, u1, v0, v1, o - 0.018, o + 0.018); b('sash', u0 + s, u1 - s, v0, v0 + s, o - 0.018, o + 0.018); b('sash', u0 + s, u1 - s, v1 - s, v1, o - 0.018, o + 0.018); p0, p1, q0, q1 = u0 + s, u1 - s, v0 + s, v1 - s
        for i in range(1, nx): u = p0 + (p1 - p0) * i / nx; b('bar', u - 0.009, u + 0.009, q0, q1, o - 0.013, o + 0.013, 0.003)
        for j in range(1, nz): v = q0 + (q1 - q0) * j / nz; b('bar', p0, p1, v - 0.009, v + 0.009, o - 0.0129, o + 0.0129, 0.003)
        K.add('glass', [H.at(wall, p0, o, q0), H.at(wall, p1, o, q0), H.at(wall, p1, o, q1), H.at(wall, p0, o, q1)], [(3, 2, 1, 0)], g); K.panes = (getattr(K, 'panes', None) or []) + [dict(a=[round(p1, 3), -o], b=[round(p0, 3), -o], z0=round(q0, 3), z1=round(q1, 3), nx=nx, nz=nz, bar=0.018)]
    sash(m - 0.021, z1 - f, 0.155, 3, 2); sash(z0 + f, m + 0.021, 0.112, 1, 1); c = (a0 + a1) / 2; H.box('lock', wall, c - 0.03, c + 0.03, 0.085, 0.10, m + 0.021, m + 0.034, brass, 0.004, 1); [H.box('lift', wall, c + q - 0.03, c + q + 0.03, 0.078, 0.095, z0 + f + 0.012, z0 + f + 0.026, brass, 0.004, 1) for q in (-0.22, 0.22)]


def paneling(K, H, S, wall, a0, a1, z0, z1, mat, n):      # raised frames on the lower wall
    w = (a1 - a0) / n
    for i in range(n):
        u0, u1, t = a0 + i * w + 0.07, a0 + (i + 1) * w - 0.07, 0.024
        for p in ((u0, u1, z0, z0 + t), (u0, u1, z1 - t, z1), (u0, u0 + t, z0 + t, z1 - t), (u1 - t, u1, z0 + t, z1 - t)): H.box('mold', wall, p[0], p[1], -0.014, 0, p[2], p[3], mat, 0.006, 2)


def fireplace(K, H, S, y, marble, black, brass, wood):      # on the right wall: a marble mantel, the hearth, a fire that burns
    W = K.w / 2; w = 1.50; b = lambda n, u0, u1, o0, o1, z0, z1, m=marble, e=0.005, s=2: H.box(n, 'right', y + u0, y + u1, -o1, -o0, z0, z1, m, e, s)
    K.box('breast', W - 0.26, y - 0.98, 0, W, y + 0.98, K.h, K.kept_wall, 0.003, 1); o = 0.26; [b('leg', s * 0.60 - 0.13, s * 0.60 + 0.13, o, o + 0.11, 0.0, 0.98) for s in (-1, 1)]; [b('legf', s * 0.60 - 0.08, s * 0.60 + 0.08, o + 0.11, o + 0.122, 0.22, 0.90) for s in (-1, 1)]; [b('plinth', s * 0.60 - 0.15, s * 0.60 + 0.15, o, o + 0.13, 0.0, 0.15) for s in (-1, 1)]; b('frieze', -0.73, 0.73, o, o + 0.11, 0.98, 1.17); b('fieldf', -0.44, 0.44, o + 0.11, o + 0.122, 1.02, 1.13); b('under', -0.77, 0.77, o, o + 0.15, 1.17, 1.20); b('mantel', -0.85, 0.85, o - 0.02, o + 0.22, 1.20, 1.24, marble, 0.010, 3); b('slip', -0.47, -0.38, o, o + 0.03, 0, 0.90, black, 0.002, 1); b('slip', 0.38, 0.47, o, o + 0.03, 0, 0.90, black, 0.002, 1); b('slip', -0.38, 0.38, o, o + 0.03, 0.78, 0.90, black, 0.002, 1)
    x0, x1 = W - 0.27, W + 0.10; fb = K.paint('#1c1a18', 0.9); K.add('firebox', [(x0, y - 0.38, 0.02), (x1, y - 0.30, 0.02), (x1, y + 0.30, 0.02), (x0, y + 0.38, 0.02), (x0, y - 0.38, 0.78), (x1, y - 0.30, 0.70), (x1, y + 0.30, 0.70), (x0, y + 0.38, 0.78)], [(0, 1, 2, 3), (1, 5, 6, 2), (0, 4, 5, 1), (3, 2, 6, 7), (4, 7, 6, 5)], fb); K.box('hearth', W - 0.92, y - 0.85, 0, W - 0.26, y + 0.85, 0.02, marble, 0.004, 1)
    [K.pipe('grate', [(W - 0.24 + 0.06 * i, y - 0.26, 0.11), (W - 0.24 + 0.06 * i, y + 0.26, 0.11)], 0.008, black, 6, res=1) for i in range(4)]; [K.pipe('gfoot', [(W - 0.22, y + s * 0.22, 0.11), (W - 0.24, y + s * 0.22, 0.02)], 0.009, black, 6, res=1) for s in (-1, 1)]; bark = K.paint('#4a3a2c', 0.95); r = random.Random(4)
    for i in range(5): a = r.uniform(-18, 18); q = K.turn('log', [[0.001, -0.24], [0.040, -0.235], [0.045, 0.0], [0.040, 0.235], [0.001, 0.24]], 0, 0, 0, bark, 10); q.data.transform(Matrix.Translation((W - 0.17 + 0.055 * (i % 3), y + r.uniform(-0.03, 0.03), 0.165 + 0.075 * (i // 3))) @ Matrix.Rotation(a * D2R, 4, 'Z') @ Matrix.Rotation(90 * D2R, 4, 'X'))
    [K.mark('flame', W - 0.14, y + u, 0.20, 270, size=q) for u, q in ((-0.14, 0.22), (0.0, 0.30), (0.13, 0.24))]; K.lamp('bulb', W - 0.20, y, 0.36, lm=330, k=1950, r=0.10, group='fire'); K.block(W - 0.42, y - 0.98, W, y + 0.98, 1.24); K.block(W - 0.92, y - 0.85, W - 0.26, y + 0.85, 0.05); return 1.241


def bookcase(K, H, S, y0, y1, paint, books, paper, deep=0.26):      # let into the wall beside the chimney, cupboards below
    W = K.w / 2; x = W - deep; K.box('bc_back', W - 0.012, y0, 0, W, y1, 2.55, paint); [K.box('bc_side', x, v, 0, W, v + 0.025, 2.55, paint, 0.003, 1) for v in (y0, y1 - 0.025)]; K.box('bc_top', x - 0.02, y0 - 0.0, 2.55, W, y1, 2.60, paint, 0.006, 2); K.box('bc_low', x - 0.10, y0, 0.0, W, y1, 0.74, paint, 0.003, 1); K.box('bc_board', x - 0.12, y0, 0.74, W, y1, 0.77, paint, 0.006, 2); m = (y0 + y1) / 2
    for a, b in ((y0 + 0.03, m - 0.004), (m + 0.004, y1 - 0.03)): K.box('bc_door', x - 0.118, a, 0.09, x - 0.10, b, 0.71, paint, 0.003, 1); [K.box('bc_mold', x - 0.126, q[0], q[1], x - 0.118, q[2], q[3], paint, 0.003, 1) for q in ((a + 0.05, 0.14, b - 0.05, 0.155), (a + 0.05, 0.645, b - 0.05, 0.66), (a + 0.05, 0.155, a + 0.065, 0.645), (b - 0.065, 0.155, b - 0.05, 0.645))]
    zs = (0.77, 1.14, 1.49, 1.84, 2.19); [K.box('bc_shelf', x, y0 + 0.025, z - 0.022, W - 0.012, y1 - 0.025, z, paint, 0.002, 1) for z in zs[1:]]; K.block(x - 0.12, y0, W, y1, 2.6)
    for i, z in enumerate(zs):      # books, spines into the room, with gaps where other things stand
        v = y0 + 0.04; end = y1 - 0.04; n = 0
        while v < end - 0.30:
            wide = v < end - 0.55 and (i + n) % 2 == 0; L = 0.53 if wide else 0.32; S.lib('row_books_b' if wide else 'row_books', x + 0.115, v + L / 2, z, h=270 if (i + n) % 3 else 90, solid=False); v += L + 0.012; n += 1
            if (i * 2 + n) % 5 == 2: S.lib(('vase_small', 'bust', 'elephant_wood', 'vase_c')[(i + n) % 4], x + 0.12, v + 0.10, z, h=270, solid=False) if v < end - 0.25 else None; v += 0.24


def kitchen(K, H, S, sage, marble, brass, white, china, black, chrome, art, P):      # left at the rear: along the left and the rear wall, and a counter that parts it from the room
    W, D = K.w / 2, K.d; x0, T, dp = -W, 0.91, 0.60
    def run(name, L, n, doors, sink=None):      # base cabinets built at 0 with their front to -y
        def f(_=None):
            K.box('c', 0, -dp + 0.02, 0.10, L, 0, T - 0.03, sage, 0.003, 1); K.box('k', 0.0, -dp + 0.07, 0, L, 0, 0.10, black); w = L / n
            for i in range(n):
                a, b = i * w + 0.004, (i + 1) * w - 0.004; y = -dp + 0.02
                if i in doors: K.box('d', a, y - 0.019, 0.115, b, y, 0.865, sage, 0.003, 1); [K.box('m', *q, sage, 0.004, 1) for q in ((a + 0.065, y - 0.0205, 0.18, b - 0.065, y - 0.016, 0.80),)]; [K.box('r', *q, sage, 0.003, 1) for q in ((a, y - 0.026, 0.115, a + 0.062, y - 0.018, 0.865), (b - 0.062, y - 0.026, 0.115, b, y - 0.018, 0.865), (a + 0.062, y - 0.026, 0.115, b - 0.062, y - 0.018, 0.177), (a + 0.062, y - 0.026, 0.803, b - 0.062, y - 0.018, 0.865))]; o = K.turn('k', [[0.006, 0], [0.006, 0.012], [0.014, 0.020], [0.013, 0.028], [0.001, 0.031]], 0, 0, 0, brass, 14); o.data.transform(Matrix.Translation((b - 0.032 if i % 2 == 0 else a + 0.032, y - 0.026, 0.74)) @ Matrix.Rotation(90 * D2R, 4, 'X'))
                else:
                    for z0, z1 in ((0.115, 0.40), (0.405, 0.66), (0.665, 0.865)): K.box('d', a, y - 0.024, z0, b, y, z1, sage, 0.004, 1); c, z = (a + b) / 2, (z0 + z1) / 2 + 0.03; K.pipe('p', [(c - 0.07, y - 0.022, z), (c - 0.065, y - 0.05, z), (c + 0.065, y - 0.05, z), (c + 0.07, y - 0.022, z)], 0.0052, brass, 8, res=2)
            top = K.box('t', -0.01, -dp - 0.012, T - 0.03, L + 0.01, 0, T, marble, 0.005, 2)
            if sink: H.cutout(top, K.box('tool', sink - 0.30, -dp + 0.09, T - 0.1, sink + 0.30, -0.13, T + 0.1, marble)); K.uv(top); bowl = K.box('bowl', sink - 0.30, -dp + 0.09, T - 0.22, sink + 0.30, -0.13, T - 0.028, white, 0.0); K.bevel(bowl, 0.03, 4); bowl.data.flip_normals(); bm_open(bowl, T - 0.07); K.pipe('tap', [(sink, -0.07, T), (sink, -0.07, T + 0.24), (sink, -0.10, T + 0.33), (sink, -0.20, T + 0.345), (sink, -0.25, T + 0.29), (sink, -0.25, T + 0.25)], 0.011, brass, 10); [K.turn('h', [[0.018, T], [0.018, T + 0.01], [0.010, T + 0.02], [0.010, T + 0.05], [0.020, T + 0.055], [0.020, T + 0.065], [0.001, T + 0.07]], sink + q, -0.07, 0, brass, 14) for q in (-0.11, 0.11)]
        K.own(name, f, solid=[[0, -dp, L, 0, T]])
    fy = PY + 0.10; run('base_left', 1.62, 3, (0, 2), None); K.put('base_left', x0, fy + 0.02, h=90); run('base_rear', 2.40, 4, (0, 1, 3), 0.98); K.put('base_rear', x0 + 0.60 + 0.02, D, h=180); 
    # the stove in the left run, a hood over it; the fridge at the end of the rear one, cream and round as in the first home
    K.box('splash', x0, fy, T, x0 + 0.010, D, 1.46, K.mat('tile_subway', tint='#e9ece2'), 0.001, 1); K.box('splash', x0, D - 0.010, T, x0 + 3.02, D, 1.46, K.mat('tile_subway', tint='#e9ece2'), 0.001, 1); sy = 8.02; P('stove_range', x0 + 0.40, 7.72, 0, h=90) or K.box('stove', x0, 7.40, 0, x0 + 0.62, 8.18, T, black, 0.004, 1); K.box('hood', x0, 7.34, 1.62, x0 + 0.48, 8.10, 1.74, sage, 0.006, 2); K.box('hood2', x0, 7.46, 1.74, x0 + 0.34, 7.98, K.h, sage, 0.004, 1); K.lamp('spot', x0 + 0.28, 7.72, 1.60, lm=300, k=3000, deg=110, soft=0.6, group='kitchen')
    for z in (1.50, 1.86): K.box('shelf', x0 + 0.60, D - 0.25, z, x0 + 3.0, D - 0.01, z + 0.028, K.mat('wood_oak', tint='#b98d62'), 0.003, 1); [K.pipe('br', [(u, D - 0.01, z - 0.10), (u, D - 0.02, z - 0.012), (u, D - 0.23, z - 0.008)], 0.007, brass, 8, res=2) for u in (x0 + 0.80, x0 + 1.80, x0 + 2.80)]
    [S.plate(x0 + 0.92, D - 0.13, 1.529 + 0.012 * i, china[0], 0.13) for i in range(6)]; [S.bowl(x0 + 1.24, D - 0.13, 1.529 + 0.022 * i, china[1], 0.075, 0.055) for i in range(4)]; [S.mug(x0 + 1.52 + 0.11 * i, D - 0.13, 1.529, china[i % 3], 250 + 25 * i) for i in range(5)]; [S.glass(x0 + 2.16 + 0.085 * i, D - 0.12, 1.529, 0.036, 0.10) for i in range(4)]; P('vase_a', x0 + 2.72, D - 0.13, 1.529, h=180, solid=False); [S.tin(x0 + 0.92 + 0.13 * i, D - 0.13, 1.889, q, 0.05, 0.17 - 0.02 * i, '#d9d2c0') for i, q in enumerate(('#5f7360', '#8a9a7a', '#c2a35a'))]; P('plant_trail', x0 + 1.58, D - 0.13, 1.889, h=180, solid=False); P('jug', x0 + 2.05, D - 0.13, 1.889, h=180, solid=False); P('pot_brass', x0 + 2.55, D - 0.13, 1.889, h=180, solid=False)
    K.box('strip', x0 + 0.65, D - 0.20, 1.488, x0 + 2.95, D - 0.17, 1.496, K.glow('#ffe2b8', 7)); K.lamp('panel', x0 + 1.80, D - 0.18, 1.48, lm=640, k=2850, w=2.2, d=0.03, group='kitchen'); P('knife_block', x0 + 0.85, D - 0.16, T, h=180, solid=False); P('cutting_board', x0 + 2.50, D - 0.30, T, h=170, solid=False); P('kettle', x0 + 0.42, 7.60, T + 0.045, h=60, solid=False); S.bowl(x0 + 2.75, D - 0.28, T, china[0], 0.13, 0.075); P('fruit_lemon', x0 + 2.72, D - 0.26, T + 0.045, h=20, solid=False); P('fruit_pear', x0 + 2.80, D - 0.31, T + 0.045, h=80, solid=False); P('herbs', x0 + 0.24, fy + 0.35, T, h=90, solid=False); P('coffee_grinder', x0 + 0.22, fy + 0.95, T, h=90, solid=False); S.pot(x0 + 0.50, 7.90, T + 0.045, K.paint('#d9d2c4', 0.2, coat=0.6), black, 0.11, 0.12, 40); S.towel(x0 + 0.655, 7.72, 0.74, K.mat('linen', tint='#c9b98f'), 0.34, 0.5, 90, 0.42)
    return x0 + 3.06


def fridge_cream(K, H, S, x, y, h, cream, liner, chrome):      # the one of the first home, once more (home_lake.py)
    import home_lake; door, (w, d) = home_lake.fridge(K, H, cream, liner, chrome, x, y, h); return door, w, d


def stocked(K, S, x, y, china):      # what is in it: little, and good
    tin, dark = K.paint('#c9a94a', 0.3, 0.7), K.paint('#1b1b1c', 0.4); [K.lamp('bulb', x, y - 0.40, z, lm=q, k=3400, r=0.02, group='fridge') for z, q in ((1.085, 70), (0.66, 26))]
    snack(K, S, 'soda', x - 0.14, y - 0.46, 0.932); jar(K, x + 0.02, y - 0.42, 0.932, '#5a2a1c', tin); jar(K, x + 0.14, y - 0.38, 0.932, '#6f7f2f', tin, 0.032, 0.10); snack(K, S, 'cake', x + 0.09, y - 0.42, 0.702, 160, china[0]); eggs(K, x - 0.13, y - 0.42, 0.702); snack(K, S, 'milk', x - 0.15, y - 0.44, 0.442, 200); S.pot(x + 0.09, y - 0.33, 0.442, K.paint('#d9d2c4', 0.2, coat=0.6), dark, 0.115, 0.11, 70)


def record_player(K, S, x, y, z, wood, black, chrome): S.move([K.box('case', -0.22, -0.17, 0.012, 0.22, 0.17, 0.085, wood, 0.006, 2), K.box('plate', -0.21, -0.16, 0.085, 0.21, 0.16, 0.088, black, 0.001, 1), K.turn('platter', [[0.145, 0.088], [0.148, 0.092], [0.148, 0.104], [0.001, 0.104]], -0.04, 0, 0, chrome, 40), K.turn('record', [[0.146, 0.1042], [0.146, 0.1068], [0.052, 0.1066]], -0.04, 0, 0, K.paint('#101112', 0.22, coat=0.5), 48), K.turn('label', [[0.052, 0.1067], [0.001, 0.1070]], -0.04, 0, 0, K.paint('#b9563f', 0.5), 32), K.turn('pivot', [[0.018, 0.088], [0.018, 0.115], [0.001, 0.117]], 0.165, 0.10, 0, chrome, 16), K.pipe('arm', [(0.165, 0.10, 0.120), (0.150, -0.02, 0.122), (0.095, -0.10, 0.112)], 0.0038, chrome, 8), K.box('head', 0.078, -0.120, 0.106, 0.102, -0.092, 0.116, black, 0.002, 1)] + [K.turn('foot', [[0.016, 0], [0.018, 0.012]], u, v, 0, black, 12) for u in (-0.19, 0.19) for v in (-0.14, 0.14)], x, y, z, 90)


def model_tower(K, S, x, y, z, card, art):      # the tower of 108th Avenue in cardboard, with a pin on its top floor
    o = [K.box('base', -0.20, -0.16, 0, 0.20, 0.16, 0.012, card, 0.001, 1), K.box('podium', -0.13, -0.11, 0.012, 0.12, 0.10, 0.055, card, 0.001, 1), K.box('tower', -0.07, -0.06, 0.055, 0.05, 0.065, 0.36, card, 0.001, 1)] + [K.box('floor', -0.0715, -0.0615, 0.075 + 0.0155 * i, 0.0515, 0.0665, 0.0775 + 0.0155 * i, K.paint('#8a6a48', 0.85)) for i in range(18)] + [K.box('block', *q, card, 0.001, 1) for q in ((-0.19, -0.15, 0.012, -0.145, -0.04, 0.10), (0.14, -0.15, 0.012, 0.19, -0.06, 0.16), (0.14, 0.02, 0.012, 0.19, 0.14, 0.07))] + [K.turn('pin', [[0.001, 0.360], [0.0012, 0.385], [0.005, 0.388], [0.006, 0.394], [0.001, 0.400]], 0.0, 0.0, 0, K.paint('#c22f2c', 0.25, coat=0.5), 10)]; S.move(o, x, y, z, -18)


def build(K):
    H = House(K); S = Stuff(K, H); K.H = H; K.suns = ROOM['suns']; P = S.lib; W, D = K.w / 2, K.d; art = K.slot('art1', 1.2, 1.2, 0.7)
    trim = K.paint('#eeeae0', 0.38, coat=0.2); wall = K.paint('#c8cdbd', 0.75); K.kept_wall = wall; upper = K.paint('#e9e5da', 0.8); ceil = K.paint('#f1eee6', 0.85); floor = K.mat('wood_herringbone', tint='#a9794f', rough=0.8, coat=0.2); sage = K.paint('#7d8c76', 0.42); marble = K.mat('marble_white', rough=0.85); mgray = K.mat('marble_gray'); brass = K.mat('brass'); black = K.paint('#1b1b1c', 0.4); chrome = K.paint('#c9ccd0', 0.14, 1.0); walnut = K.mat('wood_walnut', tint='#a37f66', rough=0.85); oak = K.mat('wood_oak', tint='#a97f57'); white = K.paint('#f1f0ea', 0.14, coat=0.6); cream = K.paint('#e6dcc0', 0.22, coat=0.6); liner = K.paint('#eef0ec', 0.35); green = K.mat('velvet', tint='#2f5a48'); china = [K.paint('#efece3', 0.12, coat=0.7), K.paint('#5f7a72', 0.16, coat=0.6), K.paint('#c98f5a', 0.16, coat=0.6)]; paper = K.paint('#e6dfcf', 0.8); books = ['#7a2f2a', '#2f4a6b', '#d9cdb0', '#4b5a3f', '#c98a3a', '#2a2a2c', '#8a8f94', '#5a3a4a', '#b9b09a', '#3f5f5a', '#a05a3a']
    # ----- the shell
    low = (trim, wall, 0.86); d0, d1, dz = DOOR; H.floor(floor, ceil); H.walls({'front': low, 'left': low, 'right': low, 'rear': low}, [dict(wall='front', a0=a, a1=b, z0=Z0, z1=Z1, deep=0.26) for a, b in WINS] + [dict(wall='rear', a0=d0, a1=d1, z0=0, z1=dz, deep=0.12)], reveal=trim)
    for a, b in WINS: sash_window(K, H, a, b, Z0, Z1, trim, brass); H.casing('front', a, b, Z0, Z1, trim, w=0.10, t=0.022, sill=0.06)
    rear_parts(K, H, S, trim, wall, ceil, low); gaps = [('rear', d0 - 0.10, d1 + 0.10)]; wg = [('front', a - 0.10, b + 0.10) for a, b in WINS]; chimney = [('right', 1.72, 3.68)]; H.along('skirt', [[0.020, 0], [0.020, 0.15], [0.014, 0.172], [0.005, 0.185], [0, 0.185]], trim, gaps + chimney); H.along('rail', [[0, 0], [0.014, 0], [0.020, 0.014], [0.034, 0.030], [0.034, 0.042], [0.008, 0.050], [0, 0.050]], trim, gaps + wg + chimney, z=0.86); H.along('crown', [[0, -0.14], [0.012, -0.14], [0.018, -0.122], [0.030, -0.110], [0.078, -0.045], [0.096, -0.036], [0.100, -0.020], [0.112, -0.012], [0.112, 0], [0, 0]], trim, z=K.h)
    for (w_, a, b, n) in (('front', -W + 0.06, WINS[0][0] - 0.12, 1), ('front', WINS[0][1] + 0.12, WINS[1][0] - 0.12, 2), ('front', WINS[1][1] + 0.12, WINS[2][0] - 0.12, 2), ('front', WINS[2][1] + 0.12, W - 0.06, 1), ('left', 0.06, PY - 0.02, 6), ('right', 3.90, PY - 0.02, 2)): paneling(K, H, S, w_, a, b, 0.27, 0.78, trim, n)
    [H.box('mold', 'front', a + 0.03, b - 0.03, -0.014, 0, z0, z1, trim, 0.006, 2) for a, b in WINS for z0, z1 in ((0.25, 0.272), (0.46, 0.482))]
    # ----- a rose of plaster and the lamp under it
    K.turn('medallion', [[0.02, -0.035], [0.10, -0.035], [0.13, -0.020], [0.22, -0.026], [0.26, -0.012], [0.33, -0.018], [0.36, 0.0]][::-1], 0.1, 2.9, K.h, trim, 48); lamp_arms(K, 0.1, 2.9, K.h, brass)
    # ----- the sitting part: green velvet before the fire
    fy = 2.70; mz = fireplace(K, H, S, fy, mgray, black, brass, oak); bookcase(K, H, S, 0.42, 1.68, trim, books, paper); bookcase(K, H, S, 3.72, 5.10, trim, books, paper); P('mirror_ornate', W - 0.27, fy, 1.98, h=270, solid=False, s=1.25); P('candelabra', W - 0.38, fy - 0.60, mz, h=270, solid=False); P('clock_b', W - 0.36, fy + 0.05, mz, h=270, solid=False); P('vase_e', W - 0.37, fy + 0.62, mz, h=270, solid=False); frame_stand(K, S, W - 0.36, fy + 0.38, mz, 0.14, 0.095, brass, art, SHEETS['pier'], 262)
    P('rug_persian_big', 2.05, 2.72, 0, h=90, s=1.22, solid=False); P('sofa', 0.62, 2.72, 0, h=90) or velvet_sofa(K, 0.62, 2.72, 90, green, walnut); K.mark('sofa', 0.70, 2.72, 0.45, 90, sort='sofa', at=[1.37, 2.72]); K.block(0.16, 1.62, 1.08, 3.82, 0.8); P('armchair_leather', 2.20, 4.12, 0, h=196); P('coffee_table_marble', 1.98, 2.72, 0, h=90); S.on(1.92, 2.44, 0.412, 0.21, 0.145, art, SHEETS['mag'], 60); S.mug(2.10, 2.70, 0.412, china[1], 120, full=K.paint('#3a2416', 0.05)); P('vase_flowers', 1.96, 3.12, 0.412, h=40, solid=False)
    P('floor_lamp', 0.42, 4.15, 0, h=200); K.lamp('bulb', 0.42, 4.15, 1.50, lm=560, k=2700, r=0.08, group='sofa'); P('pillows', 0.62, 2.10, 0.46, h=100, solid=False)
    # the television stands low by the window, as if it was ashamed of itself
    tx, ty = 2.62, 0.62; K.box('tvlow', tx - 0.62, ty - 0.20, 0.16, tx + 0.62, ty + 0.20, 0.50, walnut, 0.005, 2); [K.pipe('tvleg', [(tx + u, ty + v, 0.16), (tx + u * 1.06, ty + v * 1.15, 0)], 0.012, brass, 8, res=1) for u in (-0.54, 0.54) for v in (-0.15, 0.15)]; K.box('tvgap', tx - 0.004, ty + 0.199, 0.17, tx + 0.004, ty + 0.203, 0.49, black); o = [K.box('tv', -0.50, -0.02, 0, 0.50, 0.01, 0.585, black, 0.004, 1), K.box('tvfoot', -0.14, -0.09, -0.018, 0.14, 0.09, -0.010, black, 0.002, 1), K.box('tvneck', -0.03, -0.012, -0.012, 0.03, 0.008, 0.01, black)]; q = K.add('screen', [(-0.49, -0.0205, 0.011), (0.49, -0.0205, 0.011), (0.49, -0.0205, 0.575), (-0.49, -0.0205, 0.575)], [(0, 1, 2, 3)], K.slot('screen', 0.98, 0.564, 0.06, 1)); S.move(o + [q], 0, 0, 0.519); H.turned(o + [q], tx - 0.08, ty, 0, 318); K.mark('tv', tx - 0.08, ty, 0.82, 318, w=0.98, hh=0.56); K.block(tx - 0.64, ty - 0.22, tx + 0.64, ty + 0.24, 1.0)
    # ----- the round table by the window: the drawings, the model, the names; supper has to wait
    rx, ry = -2.55, 2.05; K.turn('rtop', [[0.60, 0.715], [0.615, 0.722], [0.615, 0.742], [0.605, 0.75], [0.001, 0.75]], rx, ry, 0, walnut, 64); K.turn('rfoot', [[0.26, 0], [0.27, 0.012], [0.20, 0.035], [0.07, 0.07], [0.045, 0.14], [0.055, 0.30], [0.075, 0.45], [0.045, 0.60], [0.09, 0.70], [0.12, 0.715]], rx, ry, 0, walnut, 40); K.block(rx - 0.5, ry - 0.5, rx + 0.5, ry + 0.5, 0.75); T = 0.751
    for a in (35, 130, 215, 312): b = a * D2R; e = 0.88 if a != 130 else 1.08; q = K.slack(rx + e * math.sin(b), ry + e * math.cos(b), a + 180, 0.02, 5); P('chair_cane', q[0], q[1], 0, h=q[2])
    S.on(rx - 0.05, ry - 0.05, T, 0.62, 0.42, art, SHEETS['map'], 8, 0.02); S.on(rx + 0.32, ry + 0.22, T + 0.001, 0.14, 0.23, art, SHEETS['names'], -24, 0.012); S.on(rx - 0.40, ry + 0.24, T + 0.001, 0.18, 0.12, art, SHEETS['car'], 30); S.on(rx + 0.36, ry - 0.24, T + 0.001, 0.15, 0.081, art, SHEETS['ticket'], 12); S.on(rx - 0.10, ry + 0.02, T + 0.004, 0.076, 0.076, art, SHEETS['note2'], 14, 0.010); model_tower(K, S, rx + 0.02, ry + 0.24, T + 0.002, K.paint('#c9a57a', 0.85), art); S.mug(rx - 0.34, ry - 0.26, T, china[2], 70, full=K.paint('#2a1a12', 0.05)); K.mark('desk', rx, ry, 0.75, 0, at=[rx + 1.12, ry + 0.06], text='Look over the plans'); [S.move([K.box('radio', -0.028, -0.016, 0, 0.028, 0.016, 0.115, black, 0.004, 2), K.turn('aerial', [[0.006, 0.115], [0.005, 0.20], [0.001, 0.202]], -0.016, 0, 0, black, 10), K.box('grille', -0.020, -0.0172, 0.060, 0.020, -0.0158, 0.100, K.paint('#3a3c3f', 0.7))], rx + 0.44 + 0.02 * i, ry + 0.02 - 0.10 * i, T, 200 + 40 * i) for i in range(2)]
    K.pipe('cord', [(rx, ry, K.h), (rx, ry, 1.95)], 0.0035, black, 6, res=1); K.turn('dome', [[0.016, 0.22], [0.05, 0.215], [0.13, 0.16], [0.20, 0.06], [0.215, 0.0], [0.211, 0.0], [0.127, 0.155], [0.045, 0.206]], rx, ry, 1.74, brass, 40); K.turn('bulb', [[0.001, 0.0], [0.034, 0.016], [0.038, 0.045], [0.02, 0.08]], rx, ry, 1.80, K.glow('#ffe0b0', 7), 14); K.lamp('spot', rx, ry, 1.83, lm=640, k=2700, deg=128, soft=0.7, r=0.04, group='table')
    # ----- records along the left wall, pictures over them
    cx, cy = -W + 0.24, 4.28; K.box('side', cx - 0.23, cy - 0.80, 0.14, cx + 0.23, cy + 0.80, 0.72, walnut, 0.005, 2); [K.pipe('leg', [(cx + u, cy + v, 0.14), (cx + u * 1.1, cy + v * 1.04, 0)], 0.013, brass, 8, res=1) for u in (-0.17, 0.17) for v in (-0.70, 0.70)]; [K.box('sdoor', cx + 0.229, cy - 0.79 + 0.527 * i, 0.155, cx + 0.236, cy - 0.79 + 0.527 * (i + 1) - 0.006, 0.705, walnut, 0.002, 1) for i in range(3)]; [K.turn('sk', [[0.010, 0], [0.012, 0.010], [0.001, 0.014]], 0, 0, 0, brass, 12).data.transform(Matrix.Translation((cx + 0.236, cy - 0.31 + 0.527 * i, 0.60)) @ Matrix.Rotation(90 * D2R, 4, 'Y')) for i in range(2)]; K.block(cx - 0.24, cy - 0.8, cx + 0.24, cy + 0.8, 0.72)
    record_player(K, S, cx + 0.01, cy - 0.36, 0.721, walnut, black, chrome); r = random.Random(9); [K.box('sleeve', cx - 0.15, cy + 0.10 + 0.0052 * i, 0.721, cx + 0.165, cy + 0.1042 + 0.0052 * i, 1.036, K.paint(r.choice(books), 0.6)) for i in range(34)]; K.box('stop', cx - 0.12, cy + 0.285, 0.721, cx + 0.12, cy + 0.30, 0.88, brass, 0.003, 1); P('table_lamp', cx, cy + 0.62, 0.721, h=90, solid=False); K.lamp('bulb', cx + 0.03, cy + 0.62, 1.08, lm=170, k=2700, r=0.11, group='records'); gold, dk = K.paint('#a5864a', 0.35, 0.8), K.paint('#2c2622', 0.35, coat=0.3); mount = K.paint('#f1ede2', 0.8)
    for a, z, w, h, k, f in ((3.62, 1.72, 0.34, 0.23, 'pier', dk), (4.10, 1.86, 0.20, 0.30, 'kart', gold), (4.52, 1.66, 0.42, 0.28, 'map', dk), (4.98, 1.90, 0.30, 0.20, 'card', gold), (4.06, 1.42, 0.24, 0.16, 'car', dk), (5.02, 1.50, 0.18, 0.24, 'paper', dk)): S.frame('left', a, z, w, h, f, art, 0.018, 0.018, (0.03, mount), SHEETS[k])
    # ----- the kitchen, the fridge, the counter between
    end = kitchen(K, H, S, sage, marble, brass, white, china, black, chrome, art, P); door, w, d = fridge_cream(K, H, S, end + 0.34, D - 0.01, 180, cream, liner, chrome); H.part(door, 'fridge_door', (end + 0.34 - w / 2 + 0.012, D - d + 0.02, 0)); K.mark('fridge', end + 0.34, D - d, 1.0, 0, at=[end + 0.30, D - 1.52], swing=-1.75); stocked(K, S, end + 0.34, D - 0.01, china)
    # ----- the arch and the bed behind it; a wardrobe with a mirror; the suit on its door
    bx, by = 2.62, 7.72; P('bed_walkup', bx, by, 0, h=180) or P('bed_king', bx, by, 0, h=180); K.mark('bed', bx, by - 0.02, 0.60, 180, at=[1.42, 7.02], w=1.6, l=2.0); P('nightstand_old', 3.92, D - 0.24, 0, h=180) ; S.lamp_small(3.92, D - 0.24, 0.702, china[1], K.glow('#efc48c', 1.8), brass); K.lamp('bulb', 3.92, D - 0.27, 0.95, lm=150, k=2650, r=0.10, group='bed'); P('sconce_shade', 1.40, D, 1.45, h=180, solid=False); K.lamp('bulb', 1.40, D - 0.19, 1.52, lm=95, k=2650, r=0.09, group='bed'); P('rug_plain', bx, 6.62, 0, h=180, solid=False); wardrobe_painted(K, H, S, W, 6.42, 270, K.paint('#5f7360', 0.4), brass, black, P)
    # ----- by the door
    K.turn('stand', [[0.12, 0], [0.13, 0.02], [0.05, 0.04]], 0.72, D - 0.24, 0, brass, 24); P('coat_hooks', 0.66, D, 1.62, h=180, solid=False); P('hung_coat', 0.60, D - 0.07, 1.58, h=180, solid=False); P('switch', d1 + 0.16, D, 1.15, h=180, solid=False); P('rug_runner', -0.02, 7.2, 0, h=90, solid=False); P('ware_oxfords', 0.66, D - 0.30, 0, h=188, solid=False); P('umbrella_stand', -0.74, D - 0.20, 0, h=180, solid=False); K.mark('exit', (d0 + d1) / 2, D, 0, 180, at=[(d0 + d1) / 2, D - 0.72])
    H.casing('rear', d0, d1, 0, dz, trim, w=0.10, t=0.022, floor=True); H.turned(H.leaf(d1 - d0 - 0.008, dz - 0.008, K.paint('#2f4a42', 0.32, coat=0.3), panels=((.15, .06, .46, .36), (.54, .06, .85, .36), (.15, .43, .46, .76), (.54, .43, .85, .76), (.15, .82, .46, .94), (.54, .82, .85, .94)), knob=brass, plate=brass), d0 + 0.004, D + 0.035, 0.006, 180)
    # ----- green things, curtains
    P('plant_big', -W + 0.42, 0.55, 0, h=120); P('plant_pot_a', -0.30, 0.02, Z0, h=0, solid=False); P('plant_pot_c', 0.22, 0.02, Z0, h=60, solid=False); [H.rod('front', a - 0.40, b + 0.40, Z1 + 0.20, brass, out=-0.11) for a, b in WINS]; cloth = K.mat('linen', tint='#cdbf9f', two=1); [(H.curtain('front', a - 0.36, a - 0.02, 0.02, Z1 + 0.20, cloth, out=-0.11, folds=5, amp=0.036, seed=3 * i + 1), H.curtain('front', b + 0.02, b + 0.36, 0.02, Z1 + 0.20, cloth, out=-0.11, folds=5, amp=0.036, seed=3 * i + 2)) for i, (a, b) in enumerate(WINS)]
    K.mark('window', 0, 0, 1.5, 180, at=[0.0, 0.62]); K.wall([(-W, 0), (W, 0), (W, D), (-W, D), (-W, 0)])
    K.mark('way', 0, 0, pts=[[-0.02, D - 0.72], [-0.1, 6.0], [-0.35, 4.4], [-0.5, 1.2], [0.0, 0.7]]); K.mark('way', 0, 0, pts=[[-0.1, 5.4], [1.9, 5.15], [2.1, 6.15], [1.42, 6.4], [1.40, 7.0]]); K.mark('way', 0, 0, pts=[[-0.35, 4.4], [-1.6, 6.3], [-2.2, 7.4]]); K.mark('way', 0, 0, pts=[[-0.5, 1.2], [1.35, 1.2], [1.38, 2.7]])
    K.cam('see_in', (-0.05, 8.2, 1.62), (0.35, 0.0, 1.10), 18); K.cam('see_fire', (-1.3, 4.9, 1.5), (4.1, 1.9, 1.05), 20); K.cam('see_arch', (0.4, 4.6, 1.55), (2.9, 8.4, 0.95), 22); K.cam('kitchen', (0.2, 4.7, 1.55), (-3.9, 8.6, 1.15), 21); K.cam('table', (-0.5, 3.6, 1.5), (-3.3, 0.6, 0.95), 24); K.cam('back', (0.0, 0.6, 1.6), (0.0, 8.8, 1.2), 18); K.cam('c_window', (0.0, 0.30, 1.62), (0.8, -12, -0.6), 20); K.cam('c_bed', (1.35, 6.05, 1.5), (2.75, 8.3, 0.55), 24); K.cam('c_sofa', (0.72, 2.72, 1.20), (3.6, 1.55, 0.80), 20); K.cam('c_desk', (rx + 0.62, ry - 0.86, 1.62), (rx - 0.02, ry + 0.06, 0.74), 24)


def lamp_arms(K, x, y, z, brass):      # a lamp with five arms and glass globes, hanging low enough to be seen
    K.pipe('stem', [(x, y, z - 0.03), (x, y, z - 0.62)], 0.009, brass, 10, res=1); K.turn('hub', [[0.001, -0.72], [0.02, -0.70], [0.035, -0.66], [0.022, -0.62], [0.010, -0.58]], x, y, z, brass, 20)
    for i in range(5): a = i * 1.2566 + 0.3; c, s = math.cos(a), math.sin(a); K.pipe('arm', [(x + 0.02 * c, y + 0.02 * s, z - 0.66), (x + 0.14 * c, y + 0.14 * s, z - 0.70), (x + 0.27 * c, y + 0.27 * s, z - 0.62), (x + 0.30 * c, y + 0.30 * s, z - 0.55)], 0.0065, brass, 8); K.turn('cup', [[0.012, -0.555], [0.030, -0.545], [0.032, -0.53]], x + 0.30 * c, y + 0.30 * s, z, brass, 16); K.turn('globe', [[0.028, -0.535], [0.055, -0.505], [0.066, -0.465], [0.055, -0.425], [0.028, -0.402], [0.001, -0.398]], x + 0.30 * c, y + 0.30 * s, z, K.glow('#ffe6c4', 2.6), 20); K.lamp('bulb', x + 0.30 * c, y + 0.30 * s, z - 0.465, lm=210, k=2750, r=0.06)


def rear_parts(K, H, S, trim, wall, ceil, low):      # the wall with the arch, the one between the bed and the way in
    W, D = K.w / 2, K.d; a0, a1, zs = ARCH; x0 = 0.92; t = 0.16; r = (a1 - a0) / 2; c = (a0 + a1) / 2; rise = 0.62; n = 20; top = [(c - r * math.cos(i / n * math.pi), zs + rise * math.sin(i / n * math.pi)) for i in range(n + 1)]
    for y, s in ((PY, -1), (PY + t, 1)):
        V, F, M = [], [], []
        def quad(p, m): i = len(V); V.extend([(u, y, v) for u, v in (p if s < 0 else p[::-1])]); F.append(tuple(range(i, i + len(p)))); M.append(m)
        for u0, u1 in ((x0, a0), (a1, W)): quad([(u0, 0), (u1, 0), (u1, 0.86), (u0, 0.86)], 1); quad([(u0, 0.86), (u1, 0.86), (u1, zs), (u0, zs)], 0); quad([(u0, zs), (u1, zs), (u1, K.h), (u0, K.h)], 0)
        for (p, q) in zip(top, top[1:]): quad([p, q, (q[0], K.h), (p[0], K.h)], 0)
        o = K.add('arch_wall', V, F, [wall, trim]); o.data.polygons.foreach_set('material_index', M); K.uv(o)
    P_ = [(a0, 0.0)] + top + [(a1, 0.0)]; V, F = [], []
    for u, v in P_: V += [(u, PY, v), (u, PY + t, v)]
    F = [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(P_) - 1)]; K.smooth(K.add('arch_in', V, F, trim), 40)
    for y, s in ((PY, -1), (PY + t, 1)):      # the molding round it
        V, F = [], []; prof = [(0.0, 0.0), (0.0, 0.020), (0.030, 0.026), (0.070, 0.018), (0.095, 0.018), (0.095, 0.0)]; m = len(prof)
        for i, (u, v) in enumerate(P_):
            nx, nz = ((-1, 0) if i in (0,) else (1, 0) if i == len(P_) - 1 else (-math.cos((i - 1) / n * math.pi), math.sin((i - 1) / n * math.pi)))
            for a, b in prof: V.append((u + nx * a, y + s * b, v + nz * a))
        for i in range(len(P_) - 1):
            for j in range(m - 1): q = (i * m + j, (i + 1) * m + j, (i + 1) * m + j + 1, i * m + j + 1); F.append(q if s < 0 else q[::-1])
        K.smooth(K.add('arch_mold', V, F, trim), 35)
    K.wall([(x0, PY + t / 2), (a0, PY + t / 2)]); K.wall([(a1, PY + t / 2), (W, PY + t / 2)]); x1 = x0 + 0.12
    for x, s in ((x0, -1), (x1, 1)):
        o = K.add('mid_wall', [(x, PY, 0), (x, D, 0), (x, D, 0.86), (x, PY, 0.86), (x, PY, 0.86), (x, D, 0.86), (x, D, K.h), (x, PY, K.h)], [(3, 2, 1, 0), (7, 6, 5, 4)] if s < 0 else [(0, 1, 2, 3), (4, 5, 6, 7)], [wall, trim]); o.data.polygons.foreach_set('material_index', [1, 0]); K.uv(o)
    K.add('mid_end', [(x0, PY, 0), (x1, PY, 0), (x1, PY, K.h), (x0, PY, K.h)], [(0, 1, 2, 3)], trim); K.wall([(x0 + 0.06, PY), (x0 + 0.06, D)])
    # the way in is lower, with a paneled ceiling of its own; and a door to the bath stands open in it
    y0, y1, t_ = 6.35, 7.13, 2.05; bath(K, H, S, x0, y0, y1, t_, trim)


def bath(K, H, S, x0, y0, y1, t, trim):      # in the wall between the way in and the bed there is a cupboard of a bath: only its door is seen, ajar, with light behind
    leaf = H.leaf(y1 - y0, t, trim, panels=((.16, .07, .84, .42), (.16, .49, .84, .93)), knob=K.mat('brass'), plate=K.mat('brass')); H.turned(leaf, x0 - 0.024, y0, 0.006, 270); [K.box('casing', x0 - 0.022, a, 0, x0, b, t + 0.10, trim, 0.004, 1) for a, b in ((y0 - 0.10, y0), (y1, y1 + 0.10))]; K.box('casing', x0 - 0.024, y0 - 0.11, t, x0, y1 + 0.11, t + 0.11, trim, 0.004, 1)


def velvet_sofa(K, x, y, h, velvet, wood):      # three seats, rolled arms, a button here and there
    from home_top import cushion
    def f(_=None):
        w, d = 2.16, 0.92; K.box('rail', -w / 2 + 0.05, -d / 2 + 0.05, 0.14, w / 2 - 0.05, d / 2 - 0.05, 0.27, velvet, 0.02, 3); [K.turn('leg', [[0.012, 0], [0.016, 0.02], [0.024, 0.10], [0.030, 0.145]], u * (w / 2 - 0.12), v * (d / 2 - 0.12), 0, wood, 14) for u in (-1, 1) for v in (-1, 1)]; cushion(K, 'back', w - 0.10, 0.22, 0.58, velvet, 0.09, 0.02, (0, d / 2 - 0.13, 0.25), rx=-7)
        for s in (-1, 1): cushion(K, 'arm', 0.19, d - 0.04, 0.38, velvet, 0.075, 0.015, (s * (w / 2 - 0.10), 0, 0.25))
        for i in (-1, 0, 1): cushion(K, 'seat', (w - 0.42) / 3 - 0.006, d - 0.24, 0.17, velvet, 0.05, 0.022, (i * (w - 0.42) / 3, -0.09, 0.27))
        for i in range(6):
            for j in range(2): q = K.turn('button', [[0.013, -0.004], [0.010, 0.003], [0.001, 0.005]], 0, 0, 0, velvet, 10); q.data.transform(Matrix.Translation((-0.80 + 0.32 * i + (0.16 if j else 0) - 0.08, d / 2 - 0.262 + 0.03 * j, 0.52 + 0.16 * j)) @ Matrix.Rotation(83 * D2R, 4, 'X'))
    K.own('sofa_velvet', f, solid=[[-1.08, -0.46, 1.08, 0.46, 0.8]], seat=dict(x=0, y=-0.1, z=0.45, h=180)); K.put('sofa_velvet', x, y, h=h)


def wardrobe_painted(K, H, S, x, y, h, paint, brass, black, P):      # let into the corner by the bed: two doors, one with a mirror from top to bottom
    W_, D_, T = 1.24, 0.58, 2.42
    def body(_=None): K.box('case', -W_ / 2, -D_ + 0.022, 0.08, W_ / 2, 0, T, paint, 0.003, 1); K.box('foot', -W_ / 2 + 0.02, -D_ + 0.05, 0, W_ / 2 - 0.02, 0, 0.08, black); K.box('cornice', -W_ / 2 - 0.03, -D_ - 0.03, T, W_ / 2 + 0.03, 0, T + 0.07, paint, 0.014, 3); K.box('mdoor', 0.003, -D_, 0.085, W_ / 2 - 0.003, -D_ + 0.021, T - 0.005, paint, 0.003, 1); [K.box('rim', *q, brass, 0.002, 1) for q in ((0.055, -D_ - 0.004, 0.15, W_ / 2 - 0.055, -D_ + 0.001, 0.158), (0.055, -D_ - 0.004, T - 0.078, W_ / 2 - 0.055, -D_ + 0.001, T - 0.070), (0.055, -D_ - 0.004, 0.158, 0.063, -D_ + 0.001, T - 0.078), (W_ / 2 - 0.063, -D_ - 0.004, 0.158, W_ / 2 - 0.055, -D_ + 0.001, T - 0.078))]
    K.own('wardrobe_green', body, solid=[[-W_ / 2, -D_, W_ / 2, 0, T]]); K.put('wardrobe_green', x, y, h=h); d = [K.box('door', -W_ / 2 + 0.003, -D_, 0.085, -0.003, -D_ + 0.021, T - 0.005, paint, 0.003, 1), K.box('field', -W_ / 2 + 0.075, -D_ - 0.003, 0.16, -0.075, -D_ + 0.002, 1.10, paint, 0.005, 1), K.box('field', -W_ / 2 + 0.075, -D_ - 0.003, 1.20, -0.075, -D_ + 0.002, T - 0.08, paint, 0.005, 1)]; k = K.turn('knob', [[0.007, 0], [0.007, 0.014], [0.016, 0.024], [0.015, 0.033], [0.001, 0.037]], 0, 0, 0, brass, 16); k.data.transform(Matrix.Translation((-0.035, -D_, 1.15)) @ Matrix.Rotation(90 * D2R, 4, 'X')); H.turned(d + [k], x, y, 0, h); H.part(d + [k], 'closet_door', (x - D_ + 0.02, y + W_ / 2 - 0.006, 0)); K.mark('mirror', x - D_ - 0.0035, y - W_ / 4, T / 2 + 0.04, 270, w=W_ / 2 - 0.128, hh=T - 0.238); K.mark('closet', x - D_, y - W_ / 4, 1.0, 90, at=[x - D_ - 1.15, y - W_ / 4], swing=-1.9)
