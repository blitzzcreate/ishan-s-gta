# A women's store in Bellevue after a photograph of its front: a wall like a white beach house, thick boards laid flat, windows with small panes on top, a double door set back, the name in bent bronze beside it under three small lamps,
# and before it a bench of old plank with two dark troughs. Garlands of red and orange leaves hang behind the panes. Inside it is bright and warm: whitewashed boards, light worn floor, rails of brass, a big branch under the ceiling,
# rough tables, old chests, rugs, woven lamps, and fitting rooms behind velvet in three colors.
# Its real door opens into a shopping mall; here it opens into the street.
import math, random, sys, json
from pathlib import Path
from mathutils import Vector, Matrix
sys.path.insert(0, str(Path(__file__).resolve().parent.parent)); import parts as P, xkit as X
from parts import At
from garments.racks import shade, rail, pile, doll
import bpy
WALL = 0.26; AX0, AX1, BX0, BX1, DX0, DX1 = -5.72, -3.74, 1.50, 5.52, -0.72, 1.36; TOP, ROW = 2.86, 4.35      # the windows left and right, the door between them; how high they are, and how high the white wall goes
DY = 0.42; BARS = [(0.12, 0.20), (0.94, 1.00), (2.28, 2.38)]      # how far the door is set back; the bars across the windows: from, to
ROOM = dict(w=12.0, d=13.2, h=3.9, front=dict(glass=[AX0, BX1], sill=0.0, head=TOP + 0.10, door=[DX0 + 0.14, DX1 - 0.14], hinge='l', wall=WALL, own=True, leaves=2, gate=dict(a=[DX0 + 0.14, DY], b=[DX1 - 0.14, DY])), seed=23,
            panes=[dict(a=[a, 0], b=[b, 0], z0=0.2, z1=2.78) for a, b in ((AX0 + 0.09, AX1 - 0.09), (BX0 + 0.09, BX1 - 0.09))])
LOOKS = [dict(id='house', suits=['women'], stock='women', nameInk='#8a6f35')]
SIZES = dict(plant_anthurium=(0.68, 0.87, 0.5), plant_snake=(0.34, 0.33, 0.85), candle_jar=(0.09, 0.09, 0.1), bag_paper=(0.32, 0.12, 0.46))
CREAM, ROSE, RUST, SEA, MOSS, INK = ['#f1ece2', '#e6dccb', '#d8c9b0'], ['#dcbab2', '#b36b66', '#7a3040'], ['#c98a5a', '#a5533a', '#6d3626'], ['#c3ced6', '#7f98ab', '#33465a'], ['#c3c3aa', '#8b936f', '#46543f'], ['#55534f', '#343436', '#17181b']


def build(K):
    w, d, h = K.w / 2, K.d, K.h; f = P.fixtures(K); P.ghosts(K, SIZES); T = At(K); K.rows = {'hung_blouse', 'hung_dress', 'hung_slip', 'hung_skirt', 'hung_knit', 'hung_cable', 'hung_tee', 'hung_jeans', 'hung_shirt', 'hung_flannel', 'fold_jeans', 'fold_knit', 'fold_cable', 'fold_tee'}
    m = dict(K=K, T=T, f=f, w=w, d=d, h=h, r=K.rnd, white=K.mat('wood_oak', tint='#f3f1ec', plain=1, rough=1.05), boards=K.mat('planks_white', tint='#f6efe2'), floor=K.mat('wood_floor', tint='#f0dcbc', rough=1.1), lime=K.mat('plaster_lime', tint='#f3e9da', bump=0.7), old=K.mat('wood_floor_worn', tint='#d9b78a'), beam=K.mat('wood_ash', tint='#b9956a'), brass=K.paint('#a98547', 0.30, 1.0), bronze=K.paint('#8a6f35', 0.34, 1.0), black=K.paint('#2a2521', 0.6), glass=K.glass(), lens=K.glow('#ffe3bd', 9.0), bulb=K.glow('#ffd9a0', 7.0), mirror=K.paint('#eef0f0', 0.02, 1.0), paint=K.paint('#f3f1ec', 0.5))
    for part in (front, before_it, shell, beams, garlands, branch, window, left, right, middle, till, cabins, corners): part(**m)
    ways(K)
    K.cam('street', (-0.6, -8.4, 1.62), (-0.2, 0, 1.75), 22); K.cam('a', (0.4, 0.75, 1.62), (-0.6, 8.6, 1.42), 20); K.cam('b', (0.2, 9.4, 1.62), (-0.6, 0.4, 1.45), 20); K.cam('c', (0.3, 5.2, 1.6), (-6.0, 5.6, 1.4), 22); K.cam('d', (-0.2, 4.6, 1.6), (6.0, 5.4, 1.35), 22); K.cam('e', (0.2, 7.0, 1.6), (2.6, 13.2, 1.4), 23); K.cam('t', (-1.9, 2.5, 1.5), (0.2, 4.6, 0.85), 30)


def front(K, T, white, paint, glass, bronze, brass, bulb, black, **_):      # boards one over the other, each a little proud of the next, round windows and door
    had = set(K.col['shell'].objects); y0 = -WALL; r = random.Random(5); X0, X1 = -6.12, 6.12; holes = [(AX0, AX1, 0.0, TOP), (DX0 - 0.16, DX1 + 0.16, 0.0, TOP + 0.02), (BX0, BX1, 0.0, TOP)]; z = 0.0; k = 0
    while z < ROW - 0.02:
        z1 = min(ROW, z + 0.178); cut = sorted((a, b) for a, b, p, q in holes if p < z1 - 0.004 and q > z + 0.004); x = X0; run = []
        for a, b in cut: run.append((x, a)); x = b
        run.append((x, X1)); o = r.uniform(-0.003, 0.003)
        for a, b in run:
            joints = [a] + ([a + (b - a) * r.uniform(0.35, 0.65)] if b - a > 3.2 else []) + [b]
            for p, q in zip(joints, joints[1:]): t = y0 - 0.026 + o; e = r.uniform(-0.0015, 0.0015); T.mesh('board', [(p + 0.001, y0 + 0.002, z), (q - 0.001, y0 + 0.002, z), (q - 0.001, t - 0.012, z + e), (p + 0.001, t - 0.012, z - e), (p + 0.001, y0 + 0.002, z1 + 0.012), (q - 0.001, y0 + 0.002, z1 + 0.012), (q - 0.001, t, z1 + e), (p + 0.001, t, z1 - e)], [(3, 2, 6, 7), (0, 1, 2, 3), (0, 3, 7, 4), (1, 5, 6, 2), (7, 6, 5, 4)], white)
        z = z1; k += 1
    T.box('cap', X0 - 0.02, y0 - 0.075, ROW, X1 + 0.02, y0 + 0.10, ROW + 0.045, paint, 0.004, 0); T.box('back', X0, y0 + 0.001, TOP + 0.1, X1, y0 + 0.02, ROW, paint, 0)
    def frame(A, a, b, z0, z1, n, bars, deep=0.075, y=-0.02, kick=0.12):      # a window: its casing, n panes side by side, bars across
        s = 0.085; [A.box('casing', *q, paint, 0.004, 2) for q in ((a, y - 0.045, z0, a + s, y + deep + 0.10, z1), (b - s, y - 0.045, z0, b, y + deep + 0.10, z1))]; A.box('casing', a, y - 0.045, z1 - s, b, y + deep + 0.10, z1, paint, 0.004, 0); A.box('hood', a - 0.03, y - 0.070, z1, b + 0.03, y + deep, z1 + 0.035, paint, 0.004, 0); A.box('kick', a + s, y, z0, b - s, y + deep, z0 + kick, paint, 0.003, 0); wd = (b - a - 2 * s) / n
        for i in range(1, n): A.box('mullion', a + s + i * wd - 0.032, y, z0 + kick, a + s + i * wd + 0.032, y + deep, z1 - s, paint, 0.005, 2)
        for p, q in bars: A.box('bar', a + s, y + 0.004, p, b - s, y + deep - 0.004, q, paint, 0.005, 0)
        zs = [z0 + kick] + [v for q in bars for v in q] + [z1 - s]
        for i in range(n):
            for p, q in zip(zs[::2], zs[1::2]): u, v = a + s + i * wd + (0.032 if i else 0), a + s + (i + 1) * wd - (0.032 if i < n - 1 else 0); A.box('pane', u - 0.004, y + deep * 0.5 - 0.003, p - 0.004, v + 0.004, y + deep * 0.5 + 0.003, q + 0.004, glass, 0)
    W = At(K, 0, y0); frame(W, AX0, AX1, 0.0, TOP, 2, BARS[1:]); frame(W, BX0, BX1, 0.0, TOP, 4, BARS[1:])
    # the doorway: slanting sides with narrow panes, a pane over each leaf
    for s, x in ((1, DX0 - 0.16), (-1, DX1 + 0.16)):
        a, b = Vector((x, y0 - 0.02)), Vector((x + s * 0.26, DY - 0.02)); u = (b - a); L = u.length; h = math.degrees(math.atan2(u.y, u.x)); S = At(K, *((a.x, a.y) if s > 0 else (a.x, a.y)), 180 + (-h if s > 0 else -h), 0)
        for q in ((0.0, 0.055), (L - 0.055, L)):
            p0, p1 = a + u * (q[0] / L), a + u * (q[1] / L); n = Vector((-u.y, u.x)) / L * 0.03; T.prism('jamb', 0.0, [(p0.x - n.x, p0.y - n.y), (p1.x - n.x, p1.y - n.y), (p1.x + n.x, p1.y + n.y), (p0.x + n.x, p0.y + n.y)], 0, 0, paint, 0) if False else K.box('jamb', min(p0.x, p1.x) - 0.03, min(p0.y, p1.y) - 0.012, 0, max(p0.x, p1.x) + 0.03, max(p0.y, p1.y) + 0.012, TOP, paint, 0.004)
        n = Vector((-u.y, u.x)) / L * 0.012; quad = lambda z0, z1, m, t=1.0: T.mesh('side', [(p.x + g * n.x * t, p.y + g * n.y * t, z) for z in (z0, z1) for g in (-1, 1) for p in (a, b)], [(0, 1, 5, 4), (3, 2, 6, 7), (4, 5, 7, 6), (1, 0, 2, 3)], m)
        quad(0.0, 0.30, paint); quad(0.94, 1.00, paint); quad(2.28, 2.38, paint); quad(TOP - 0.08, TOP, paint); quad(0.30, 0.94, glass, 0.3); quad(1.00, 2.28, glass, 0.3); quad(2.38, TOP - 0.08, glass, 0.3)
    T.box('soffit', DX0 - 0.20, y0 - 0.02, TOP - 0.02, DX1 + 0.20, DY + 0.05, TOP + 0.02, paint, 0.002, 0); T.box('head', DX0 + 0.06, DY - 0.03, 2.28, DX1 - 0.06, DY + 0.05, 2.38, paint, 0.004, 0); T.box('head', DX0 + 0.06, DY - 0.03, TOP - 0.09, DX1 - 0.06, DY + 0.05, TOP, paint, 0.004, 0); xm = (DX0 + DX1) / 2; T.box('post', xm - 0.03, DY - 0.03, 2.38, xm + 0.03, DY + 0.05, TOP - 0.09, paint, 0.003); T.box('pane', DX0 + 0.10, DY + 0.006, 2.37, DX1 - 0.10, DY + 0.012, TOP - 0.08, glass, 0); [T.box('sill', DX0 - 0.16, y0 - 0.02, 0, DX1 + 0.16, DY + 0.05, 0.012, K.mat('stone_blocks', tint='#cfc6b8'), 0.002, 0)]
    # the name in bent bronze, standing off the boards, and three small lamps over it
    X.letters(W, 'free people', 'caveat_600', 0.80, -2.26, -0.066, 1.72, 0.022, bronze, grow=0.010, fine=2); [W.pipe('pin', [(-2.26 + dx, -0.068, 1.72 + dz), (-2.26 + dx, -0.03, 1.72 + dz)], 0.003, bronze, 5, 1) for dx, dz in ((-0.95, 0.18), (-0.30, 0.14), (0.35, 0.16), (0.95, 0.20))]
    for x in (-3.10, -2.25, -1.40):
        yb = -0.038; W.turn('rose', [[0.0, 0.0], [0.036, 0.0], [0.036, 0.010], [0.018, 0.016], [0.0, 0.017]], x, yb, 2.50, paint, 18) if False else W.box('rose', x - 0.035, yb - 0.014, 2.47, x + 0.035, yb, 2.54, paint, 0.006); W.pipe('arm', [(x, yb - 0.01, 2.505), (x, yb - 0.10, 2.545), (x, yb - 0.22, 2.55), (x, yb - 0.29, 2.50)], 0.0075, paint, 8, 3); W.turn('shade', [[0.052, -0.085], [0.054, -0.080], [0.030, -0.020], [0.016, 0.0], [0.0, 0.004]], x, yb - 0.30, 2.50, paint, 20); W.turn('bulb', [[0.0, -0.070], [0.020, -0.062], [0.024, -0.045], [0.014, -0.025]], x, yb - 0.30, 2.50, bulb, 12)
    for o in K.col['shell'].objects:
        if o not in had: o['part'] = 'front'
    # its two leaves: glass in white wood, a bar across at the height of the hand, brass to pull by
    for s, part, x in ((1, 'door_l', DX0 + 0.10), (-1, 'door_r', DX1 - 0.10)):
        had = set(K.col['shell'].objects); wd = xm - 0.004 - x if s > 0 else x - xm - 0.004; y1 = DY - 0.022; g = lambda a, b: (min(x + s * a, x + s * b), max(x + s * a, x + s * b)); H = 2.27; q = 0.098
        for (a, b), z0, z1 in ((g(0, q), 0.008, H), (g(wd - q, wd), 0.008, H), (g(q, wd - q), 0.008, 0.30), (g(q, wd - q), 0.93, 1.00), (g(q, wd - q), H - 0.10, H)): T.box('leaf', a, y1, z0, b, y1 + 0.044, z1, paint, 0.004, 2 if z1 - z0 > 1 else 0)
        a, b = g(q - 0.004, wd - q + 0.004); [T.box('pane', a, y1 + 0.019, z0, b, y1 + 0.025, z1, glass, 0) for z0, z1 in ((0.296, 0.934), (0.996, H - 0.096))]; u = x + s * (wd - q / 2)
        for t, yy in ((-1, y1), (1, y1 + 0.044)): K.pipe('pull', [(u, yy, 1.16), (u, yy + t * 0.045, 1.16), (u, yy + t * 0.052, 1.10), (u, yy + t * 0.052, 0.88), (u, yy + t * 0.045, 0.82), (u, yy, 0.82)], 0.0085, brass, 8, res=2)
        [T.box('hinge', *g(-0.012, 0.010), y1 - 0.004, zz, y1 + 0.012, zz + 0.09, brass, 0.001) if False else K.box('hinge', g(-0.012, 0.010)[0], y1 - 0.004, zz, g(-0.012, 0.010)[1], y1 + 0.012, zz + 0.09, brass, 0.001) for zz in (0.22, 1.10, 1.98)]
        L = [o for o in K.col['shell'].objects if o not in had]; me = K.join(L, part); me.transform(Matrix.Translation((-x, -y1, 0))); o = bpy.data.objects.new(part, me); K.col['shell'].objects.link(o); o.location = (x, y1, 0); o['part'] = part


def before_it(K, old, black, **_):      # on the sidewalk: a rough plank on two blocks, two dark troughs with plants
    had = set(K.col['shell'].objects); x0, x1, y0, y1 = -1.62, 0.02, -2.02, -1.60; V, F = [], []; r = random.Random(3); n = 12
    for i in range(n + 1): t = i / n; x = x0 + (x1 - x0) * t; a = 0.014 * math.sin(t * 9) + r.uniform(-0.006, 0.006); V += [(x, y0 + a, 0.36), (x, y0 + a - 0.004, 0.43), (x, y0 + a + 0.012, 0.446), (x, y1 - a * 0.7 - 0.012, 0.446), (x, y1 - a * 0.7 + 0.004, 0.43), (x, y1 - a * 0.7, 0.36)]
    for i in range(n): F += [(i * 6 + j, (i + 1) * 6 + j, (i + 1) * 6 + (j + 1) % 6, i * 6 + (j + 1) % 6) for j in range(6)]
    F += [tuple(range(5, -1, -1)), tuple(n * 6 + j for j in range(6))]; K.smooth(K.add('plank', V, F, old), 40); [K.box('block', x, y0 + 0.07, 0, x + 0.17, y1 - 0.07, 0.36, old, 0.012) for x in (x0 + 0.20, x1 - 0.37)]
    dark = K.paint('#3a2a24', 0.55)
    for x in (-1.16, -0.44):
        K.add('trough', [(x + sx * a, (y0 + y1) / 2 + 0.44 + sy * b, z) for a, b, z in ((0.26, 0.20, 0.0), (0.33, 0.26, 0.42), (0.31, 0.24, 0.42), (0.30, 0.23, 0.36)) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [(j * 4 + i, j * 4 + (i + 1) % 4, (j + 1) * 4 + (i + 1) % 4, (j + 1) * 4 + i) for j in range(3) for i in range(4)], dark); K.box('earth', x - 0.30, (y0 + y1) / 2 + 0.21, 0.34, x + 0.30, (y0 + y1) / 2 + 0.67, 0.365, black, 0)
    r = random.Random(8); green, edge = K.mat('plant_big_leaf', tint='#ffffff') if False else K.paint('#3f6a36', 0.5), K.paint('#9aa94a', 0.5); red = K.paint('#b3202a', 0.35)
    for q in range(26):      # tall leaves in the one
        a, l = r.uniform(0, math.tau), r.uniform(0.34, 0.66); bx, by = -1.16 + r.uniform(-0.22, 0.22), (y0 + y1) / 2 + 0.44 + r.uniform(-0.16, 0.16); lean = r.uniform(0.05, 0.30); tw = r.uniform(0, math.pi); V = []
        for j in range(6): t = j / 5; wd = 0.028 * (1 - t ** 3) * (0.7 + 0.5 * t); cx, cy = bx + math.cos(a) * lean * t * t * l, by + math.sin(a) * lean * t * t * l; ux, uy = math.cos(tw + t * 0.8), math.sin(tw + t * 0.8); V += [(cx - ux * wd, cy - uy * wd, 0.36 + l * t), (cx + ux * wd * 0.2 - uy * 0.006, cy + uy * wd * 0.2 + ux * 0.006, 0.36 + l * t), (cx + ux * wd, cy + uy * wd, 0.36 + l * t)]
        o = K.smooth(K.add('leaf', V, [(j * 3 + k, j * 3 + k + 1, j * 3 + k + 4, j * 3 + k + 3) for j in range(5) for k in range(2)], two(green)), 60)
    for q in range(38):      # broad ones and red flowers in the other
        a, u = r.uniform(0, math.tau), r.uniform(0.05, 0.30); l = r.uniform(0.10, 0.17); z = 0.46 + (0.30 - u) * 0.9 + r.uniform(-0.05, 0.10); cx, cy = -0.44 + math.cos(a) * u, (y0 + y1) / 2 + 0.44 + math.sin(a) * u * 0.85; tip = r.uniform(-0.5, 0.25); c, s = math.cos(a), math.sin(a); m = red if q % 4 == 0 else green; z += 0.10 if q % 4 == 0 else 0
        P0 = [(0, 0), (0.25, 0.42), (0.55, 0.40), (0.85, 0.18), (1.0, 0.0), (0.85, -0.18), (0.55, -0.40), (0.25, -0.42)]; V = [(cx + l * (u2 * c - v2 * s), cy + l * (u2 * s + v2 * c), z + l * (u2 * tip + 0.25 * abs(v2))) for u2, v2 in P0]; K.add('leaf', V, [tuple(range(8))], two(m)); K.pipe('stem', [(cx * 0.5 - 0.22, (y0 + y1) / 2 + 0.44 + (cy - (y0 + y1) / 2 - 0.44) * 0.4, 0.36), (cx, cy, z)], 0.0035, two(green), 4, res=1)
    for o in K.col['shell'].objects:
        if o not in had: o['part'] = 'front'


def two(m): q = json.loads(m['room']); q['two'] = 1; m['room'] = json.dumps(q); return m      # (a leaf has two sides)


def shell(K, T, w, d, h, floor, boards, lime, white, paint, f, **_):
    P.sheet(K, 'floor', -w, 0, w, d, 0, floor); P.sheet(K, 'ceil', -w, 0, w, d, h, K.paint('#f4efe6', 0.9), False); At(K, -w, 0, 90).face('left', 0, 0, d, h, 0, boards); At(K, w, 0, 270).face('right', -d, 0, 0, h, 0, lime); At(K, 0, d).face('rear', -w, 0, w, h, 0, lime)
    G = At(K, 0, 0.0, 0)      # the inner side of the front, round its openings
    for a, b, z0, z1 in ((-w, AX0, 0, h), (AX1, DX0 - 0.16, 0, h), (DX1 + 0.16, BX0, 0, h), (BX1, w, 0, h), (AX0, AX1, TOP, h), (DX0 - 0.16, DX1 + 0.16, TOP, h), (BX0, BX1, TOP, h)): G.face('front', -b, z0, -a, z1, 0, boards)
    for a, b in ((AX0, AX1), (BX0, BX1)):
        for x in (a, b): s = 1 if x == a else -1; K.box('reveal', min(x, x - s * 0.02), -WALL + 0.12, 0, max(x, x - s * 0.02), 0.012, TOP, paint, 0.001)
        K.box('reveal', a, -WALL + 0.12, TOP, b, 0.012, TOP + 0.02, paint, 0.001); [G.box('trim', *q, paint, 0.003, 0) for q in ((-b - 0.09, -0.018, 0, -b, 0, TOP + 0.09), (-a, -0.018, 0, -a + 0.09, 0, TOP + 0.09), (-b, -0.018, TOP, -a, 0, TOP + 0.09))]
    K.wall([(DX1 - 0.10, DY), (DX1 + 0.16, 0), (w, 0), (w, d), (-w, d), (-w, 0), (DX0 - 0.16, 0), (DX0 + 0.10, DY)]); skirt = [[0, 0], [0.014, 0], [0.014, 0.12], [0.004, 0.135], [0, 0.135]]
    P.along(At(K, -w, 0, 90), 'skirt', 0, d, 0, skirt, paint); P.along(At(K, w, 0, 270), 'skirt', -d, 0, 0, skirt, paint); K.box('mat', DX0 + 0.2, DY + 0.12, 0, DX1 - 0.2, DY + 0.98, 0.010, K.mat('hessian', tint='#a98a5e'), 0.003)


def beams(K, T, w, d, h, beam, lens, black, brass, f, r, **_):
    for y in (2.35, 4.95, 7.55, 10.15): K.box('beam', -w, y - 0.09, h - 0.24, w, y + 0.09, h, beam, 0.010)
    for x in (-4.4, 4.4): pass
    zt = h - 0.32
    P.track(K, (-3.95, 0.9), (-3.95, 9.4), zt, [(0.06, (-5.7, 1.9, 1.3), 1.0), (0.20, (-5.7, 3.2, 1.2), 1.0), (0.36, (-5.7, 4.6, 1.3), 1.0), (0.52, (-5.7, 6.0, 1.2), 1.0), (0.68, (-5.7, 7.4, 1.3), 1.0), (0.84, (-5.6, 8.8, 1.1), 1.0), (0.96, (-4.6, 0.8, 1.2), 0.9)], black, lens, 4000, 3550, 44, top=h); P.track(K, (3.95, 0.9), (3.95, 9.4), zt, [(0.04, (4.6, 0.8, 1.2), 1.0), (0.16, (2.5, 0.85, 1.2), 1.0), (0.30, (5.7, 3.4, 1.2), 1.0), (0.46, (5.7, 4.9, 1.3), 1.0), (0.62, (5.7, 6.4, 1.2), 1.0), (0.78, (5.7, 7.9, 1.3), 1.0), (0.94, (4.4, 9.9, 1.0), 0.9)], black, lens, 4000, 3550, 44, top=h)
    for y in (1.55, 4.35, 7.15, 9.6): [K.lamp('panel', x, y, h - 0.06, lm=3600, k=3700, w=2.6, d=0.10, aim=(x, y, 0)) for x in (-3.0, 3.0)]      # (and more light than its lamps would give: it is as bright in there as in the arcade before it)
    P.track(K, (0.0, 2.6), (0.0, 9.8), zt, [(0.04, (-1.2, 3.4, 0.8), 0.9), (0.18, (0.2, 4.4, 0.8), 1.1, 40), (0.34, (0.9, 4.9, 0.8), 0.9), (0.52, (-1.7, 6.5, 1.0), 1.0), (0.66, (1.8, 6.7, 1.0), 1.0), (0.82, (-2.7, 10.4, 1.0), 1.1), (0.96, (0.4, 10.6, 1.4), 1.0)], black, lens, 4000, 3550, 44, top=h)
    for x, y in ((-2.5, 1.5), (2.5, 1.5), (-2.5, 6.2), (2.5, 6.2), (0, 11.0)): P.sprinkler(K, f, x, y, h)
    P.smoke(K, f, 1.0, 5.6, h); P.camera(K, f, 5.6, 0.5, h); P.exit_sign(At(K, 0, 0, 0), f, 0.32, 3.12)


LEAVES = ['#a3182a', '#c8332c', '#d9622b', '#e08a34', '#b52a4a', '#e0a63c', '#7a2348', '#d24a3a']


def strand(K, i, long, n, seed):      # a string with leaves cut out of paper; its origin is where it is tied
    r = random.Random(seed); P0 = [(0, -0.036), (0.012, -0.018), (0.0175, 0.001), (0.011, 0.017), (0.0, 0.027), (-0.011, 0.017), (-0.0175, 0.001), (-0.012, -0.018)]; mats = [two(K.paint(c, 0.82)) for c in LEAVES]
    def make(A):
        A.pipe('string', [(0, 0, 0), (0.004, 0, -long / 2), (0, 0, -long)], 0.0008, K.paint('#d9cdb8', 0.9), 3, 1); by = {}
        for k in range(n):
            z = -long * (k + r.uniform(0.2, 0.9)) / n; a, b = r.uniform(0, math.tau), r.uniform(-0.9, 0.9); s = r.uniform(0.8, 1.45); c, q = math.cos(a), math.sin(a); V, F = by.setdefault((k * 7 + seed) % 8 if r.random() < 0.85 else r.randrange(8), ([], [])); m = len(V); o = Vector((c * 0.020, q * 0.020, 0))
            for x, y in P0: x, y = x * s, y * s; V.append((o.x + c * x - q * y * math.sin(b), o.y + q * x + c * y * math.sin(b), z + y * math.cos(b) + abs(x) * 0.35))
            F += [(m, m + 1, m + 7), (m + 1, m + 2, m + 6, m + 7), (m + 2, m + 3, m + 5, m + 6), (m + 3, m + 4, m + 5)]
        for j, (V, F) in by.items(): A.mesh('leaves', V, F, mats[j])
    return P.own(K, 'strand%d' % i, make)


def garlands(K, T, r, brass, **_):      # behind the panes, long ones at the sides, short ones in the middle
    S = [strand(K, i, long, n, 40 + i) for i, (long, n) in enumerate(((0.55, 13), (0.95, 22), (1.35, 32), (1.85, 44)))]; K.S = S
    for a, b, n, deep in ((AX0 + 0.12, AX1 - 0.12, 34, lambda t: 1 - 0.75 * abs(t - 0.35)), (BX0 + 0.1, BX1 - 0.1, 62, lambda t: 1.0 - 0.95 * t ** 0.7)):
        for y in (0.20, 0.38): K.pipe('rod', [(a - 0.1, y, 3.18), (b + 0.1, y, 3.18)], 0.006, brass, 8, res=1)
        for i in range(n): t = (i + r.uniform(0, 0.9)) / n; q = deep(t) * r.uniform(0.35, 1.15); K.put(S[min(3, max(0, int(q * 4)))], a + (b - a) * t, r.choice((0.20, 0.38)) + r.uniform(-0.02, 0.02), 3.18, r.uniform(0, 360), solid=False)


def branch(K, T, w, h, r, beam, bulb, black, **_):      # a big bare branch under the ceiling, leaves at its ends and small bulbs in it
    bark = K.mat('wood_ash', tint='#6b513a'); R = random.Random(12); tips = []
    def grow(p, v, l, rad, n):
        pts = [p]
        for i in range(5): v = (v + Vector((R.uniform(-0.28, 0.28), R.uniform(-0.28, 0.28), R.uniform(-0.12, 0.12)))).normalized(); q = pts[-1] + v * l / 5; q.z = min(h - 0.30, max(2.62, q.z)); pts.append(q)
        for i in range(5): K.pipe('branch', [pts[i], pts[i + 1]], rad * (1 - 0.13 * i), bark, 7 if n > 1 else 5, res=1)
        tips.append(pts[-1])
        if n:
            for i in (2, 3, 4): k = R.choice((-1, 1)); a = Vector((v.x * 0.6 - v.y * k * 0.8, v.y * 0.6 + v.x * k * 0.8, R.uniform(-0.25, 0.25))).normalized(); grow(pts[i], a, l * R.uniform(0.42, 0.62), rad * 0.52, n - 1)
    grow(Vector((-3.7, 1.35, 3.15)), Vector((1, 0.42, 0.05)), 5.4, 0.042, 2); [K.pipe('wire', [(x, y, z), (x, y, h)], 0.0015, black, 4, res=1) for x, y, z in ((-3.0, 1.7, 3.18), (-0.9, 2.6, 3.2), (0.9, 3.4, 3.2))]
    for i, p in enumerate(tips):
        for _q in range(2): K.put(K.S[R.choice((0, 0, 1, 1, 2))], p.x + R.uniform(-0.12, 0.12), p.y + R.uniform(-0.12, 0.12), p.z, R.uniform(0, 360), solid=False)
        if i % 3 == 0: K.pipe('wire', [(p.x, p.y, p.z), (p.x + 0.02, p.y, p.z - 0.28)], 0.0015, black, 4, res=1); K.turn('bulb', [[0.0, -0.075], [0.022, -0.060], [0.026, -0.040], [0.012, -0.010], [0.010, 0.0], [0.0, 0.0]], p.x + 0.02, p.y, p.z - 0.28, bulb, 12); K.lamp('bulb', p.x + 0.02, p.y, p.z - 0.34, lm=170, k=2500, r=0.03)


def window(K, T, old, r, **_):      # who stands in the windows
    doll(K, 'M1', 'doll_m', 2.35, 0.98, 0.0, 172, (CREAM[0], RUST[2])); doll(K, 'M2', 'doll_n', 3.75, 1.05, 0.0, 190, (CREAM[1], RUST[1], RUST[2])); doll(K, 'M3', 'doll_a', 4.95, 0.95, 0.0, 200, (CREAM[0], INK[2], RUST[0])); doll(K, 'M4', 'doll_d', -4.65, 1.00, 0.0, 166, (CREAM[1], RUST[2], RUST[2]))
    K.put('vase_pampas', 5.55, 1.25, s=0.86, h=40); K.put('basket_big', -5.42, 0.95, h=70)


def pipe_rail(K, T, brass, s, w, y0, y1, z, out=0.34):      # a rail of brass pipe that comes out of the wall
    x = s * (w - out); K.pipe('rail', [(s * w, y0, z), (x, y0, z), (x, y1, z), (s * w, y1, z)], 0.0125, brass, 10, res=1)
    for y in (y0, y1): K.pipe('rose', [(s * w, y, z), (s * (w - 0.012), y, z)], 0.036, brass, 16, res=1); K.pipe('knee', [(x, y, z - 0.001), (x, y, z + 0.001)], 0.019, brass, 10, res=1)
    return x


def left(K, T, w, r, brass, old, paint, **_):      # rails between old furniture, shelves of rough board over them
    goods = [[('dress', 3, CREAM[1]), ('blouse', 3, CREAM[0]), ('slip', 3, ROSE[1]), ('dress', 3, RUST[0])], [('knit', 3, CREAM[2]), ('cable', 3, CREAM[0]), ('roll', 3, RUST[1]), ('knit', 3, MOSS[1])], [('blouse', 3, SEA[0]), ('dress', 3, SEA[2]), ('skirt', 3, ROSE[0]), ('blouse', 3, ROSE[2])]]
    for i, (y0, y1) in enumerate(((1.75, 3.85), (4.75, 6.65), (7.35, 9.25))):
        z = 1.74; x = pipe_rail(K, T, brass, -1, w, y0, y1, z); K.mark('rack', -w + 0.62, (y0 + y1) / 2, z, 270, id='R%d' % (i + 1), sort='rail', w=y1 - y0, holds=rail(K, 'R%d' % (i + 1), x, y0 + 0.02, y1 - 0.02, z, goods[i], 0.052, out=((2, 90), None, (1, 90))[i], first=False)); K.block(-w, y0 - 0.03, -w + 0.58, y1 + 0.03, 1.8)
        K.box('board', -w, y0 - 0.05, 2.10, -w + 0.30, y1 + 0.05, 2.145, old, 0.008); [K.box('iron', -w, y - 0.012, 1.94, -w + 0.26, y + 0.012, 1.955, brass, 0.001) for y in (y0 + 0.25, y1 - 0.25)]; [K.box('iron', -w, y - 0.012, 1.94, -w + 0.012, y + 0.012, 2.10, brass, 0.001) for y in (y0 + 0.25, y1 - 0.25)]
        for k, (n, t, c) in enumerate(((('hat_wide', 0.14, CREAM[2]), ('plant_trail', 0.42, None), ('handbag', 0.68, RUST[0]), ('hat_fedora', 0.90, RUST[2])), (('tote', 0.16, CREAM[1]), ('scarf', 0.55, ROSE[1]), ('plant_small_a', 0.90, None)), (('hat_beret', 0.12, ROSE[2]), ('messenger', 0.42, RUST[1]), ('plant_trail', 0.74, None)))[i]): K.put(n if n.startswith('plant') else 'ware_' + n, -w + 0.16, y0 + (y1 - y0) * t, 2.146, 90 + r.uniform(-16, 16), solid=False, **(dict(tint=c) if c else {}))
        for k, (n, t, c) in enumerate((('tall', 0.22, RUST[2]), ('ankle', 0.7, INK[2])) if i == 0 else (('chunky', 0.3, CREAM[1]),) if i == 1 else (('flats', 0.6, ROSE[0]),)): K.put('ware_' + n, -w + 0.30, y0 + (y1 - y0) * t, 0.0, 90 + r.uniform(-20, 20), solid=False, tint=c, id=f'Z{i}_{k}_0')
    K.put('dresser_old', -w + 0.31, 4.30, h=90); K.put('candle_jar', -w + 0.30, 4.12, 0.62, solid=False); K.put('plant_small_a', -w + 0.30, 4.46, 0.62, solid=False); K.put('mirror_ornate', -w + 0.02, 4.30, 1.62, h=90, s=1.35, solid=False)
    K.put('chair_old', -w + 0.42, 7.00, h=80); K.put('ware_tote', -w + 0.46, 7.0, 0.47, 96, solid=False, tint=ROSE[2])


def right(K, T, w, r, brass, old, boards, **_):
    goods = [[('slip', 3, CREAM[0]), ('dress', 3, MOSS[1]), ('blouse', 3, RUST[0]), ('dress', 3, INK[2])], [('trousers', 3, CREAM[1]), ('jeans', 4, SEA[1]), ('jeans', 3, CREAM[0]), ('skirt', 3, RUST[1])], [('coat', 3, RUST[0]), ('knit', 3, ROSE[0]), ('coat', 3, CREAM[2]), ('cable', 3, MOSS[2])]]
    for i, (y0, y1) in enumerate(((2.15, 4.05), (4.55, 6.45), (6.95, 8.85))):
        z = 1.74; x = pipe_rail(K, T, brass, 1, w, y0, y1, z); K.mark('rack', w - 0.62, (y0 + y1) / 2, z, 90, id='Q%d' % (i + 1), sort='rail', w=y1 - y0, holds=rail(K, 'Q%d' % (i + 1), x, y0 + 0.02, y1 - 0.02, z, goods[i], 0.054, out=((1, 270), None, (0, 270))[i], first=False)); K.block(w - 0.58, y0 - 0.03, w, y1 + 0.03, 1.8)
        for k, (n, t, c) in enumerate(((('heels', 0.35, ROSE[1]),), (('tall', 0.55, INK[2]),), (('flats', 0.7, CREAM[1]),))[i]): K.put('ware_' + n, w - 0.30, y0 + (y1 - y0) * t, 0.0, 270 + r.uniform(-20, 20), solid=False, tint=c, id=f'Y{i}_{k}_0')
    # cloths and hoops of string on the plaster over them
    A = At(K, w, 0, 270); cream = two(K.paint('#efe6d4', 0.92))
    for i, (y, R) in enumerate(((2.75, 0.24), (3.35, 0.17), (5.10, 0.19), (5.75, 0.27), (7.55, 0.25), (8.20, 0.18))):
        z = 2.62 + 0.10 * (i % 2); K.pipe('hoop', [(w - 0.03, y + R * math.cos(t), z + R * math.sin(t)) for t in (math.tau * k / 28 for k in range(29))], 0.0065, brass, 6, res=1); n = 14
        for k in range(n): a = math.pi * k / n; K.pipe('string', [(w - 0.03, y + R * math.cos(a), z + R * math.sin(a)), (w - 0.026, y + R * 0.10 * math.cos(a * 3 + i), z + R * 0.10 * math.sin(a * 3 + i)), (w - 0.03, y - R * math.cos(a + 0.4), z - R * math.sin(a + 0.4))], 0.0016, cream, 3, res=1)
        for k in range(17): u = -0.8 + 1.6 * k / 16; K.pipe('fringe', [(w - 0.03, y + R * u, z - R * math.sqrt(1 - u * u)), (w - 0.028, y + R * u * 0.96, z - R - 0.34 + 0.20 * abs(u) + r.uniform(-0.02, 0.02))], 0.0022, cream, 3, res=1)


def middle(K, T, w, r, old, brass, beam, **_):      # two tables of rough wood, a free rail on either side, rugs
    K.put('rug_persian_big', -0.35, 4.45, 0.001, h=90, s=1.25, solid=False); x0, x1, y0, y1, z = -0.75, 0.75, 3.35, 5.65, 0.80
    for i in range(6): a = x0 + (x1 - x0) * i / 6; K.box('plank', a + 0.002, y0 + r.uniform(-0.02, 0.02), z - 0.05, a + (x1 - x0) / 6 - 0.002, y1 + r.uniform(-0.02, 0.02), z + r.uniform(-0.002, 0.002), old, 0.006)
    for x in (x0 + 0.12, x1 - 0.12): [K.box('leg', x - 0.05, y - 0.05, 0, x + 0.05, y + 0.05, z - 0.05, old, 0.008) for y in (y0 + 0.18, y1 - 0.18)]; K.box('rail', x - 0.02, y0 + 0.2, z - 0.17, x + 0.02, y1 - 0.2, z - 0.05, old, 0.004)
    K.block(x0, y0, x1, y1, z); hold = []
    for k, (px, py, a, n, c, kind) in enumerate(((-0.45, 3.68, 180, 5, CREAM[1], 'fold_knit'), (0.02, 3.66, 176, 4, RUST[1], 'fold_cable'), (0.46, 3.72, 186, 5, ROSE[0], 'fold_knit'), (-0.46, 5.32, 2, 4, MOSS[1], 'fold_knit'), (0.02, 5.34, 356, 5, SEA[1], 'fold_jeans'), (0.47, 5.30, 4, 4, CREAM[0], 'fold_cable'), (0.47, 4.50, 92, 4, SEA[2], 'fold_jeans'), (-0.46, 4.52, 268, 3, ROSE[2], 'fold_knit'))): pile(K, 'T1', k, px, py, z + 0.003, a, n, c, kind, 0.047 if kind == 'fold_jeans' else 0.050 if kind == 'fold_knit' else 0.058); hold.append([dict(fold_knit='knit', fold_cable='cable', fold_jeans='jeans')[kind], px, py, z + 0.2, c])
    K.put('vase_branch', 0.0, 4.52, z + 0.002, h=30, s=0.82, solid=False); K.put('candle_jar', -0.12, 4.22, z + 0.002, solid=False); K.put('candle_jar', 0.05, 4.12, z + 0.002, s=0.85, solid=False); K.mark('rack', x0, 4.5, z, 90, id='T1', sort='table', w=2.0, mid=[0, 4.5], holds=hold)
    K.put('eb_basket', 0.0, 4.5, 2.75, solid=False); K.pipe('cord', [(0, 4.5, 2.95), (0, 4.5, 3.9)], 0.0035, brass, 6, res=1); K.lamp('bulb', 0, 4.5, 2.68, lm=1500, k=2900, r=0.06)
    for i, (x, goods) in enumerate(((-2.65, [('dress', 4, ROSE[1]), ('slip', 4, INK[2]), ('blouse', 4, CREAM[1]), ('skirt', 4, SEA[2])]), (2.65, [('knit', 4, RUST[0]), ('roll', 4, CREAM[0]), ('jeans', 4, SEA[2]), ('blouse', 4, MOSS[0])]))):
        a, b, z = 5.45, 7.35, 1.62
        for y in (a, b): K.pipe('post', [(x - 0.28, y, 0.02), (x, y, 0.02), (x, y, z)], 0.0125, brass, 10, res=1); K.pipe('foot', [(x - 0.28, y, 0.0125), (x + 0.28, y, 0.0125)], 0.0125, brass, 10, res=1)
        K.pipe('rail', [(x, a - 0.03, z), (x, b + 0.03, z)], 0.0125, brass, 10, res=1); K.pipe('low', [(x, a, 0.20), (x, b, 0.20)], 0.009, brass, 8, res=1); K.mark('rack', x, (a + b) / 2, z, 270, id='B%d' % i, sort='rail', both=1, w=b - a, holds=rail(K, 'B%d' % i, x, a + 0.02, b - 0.02, z, goods, 0.052, out=None if i else (2, 270), first=False)); K.block(x - 0.26, a, x + 0.26, b, 1.7)
    # a round one with shoes and bags
    x, y = 0.05, 7.35; K.turn('top', [[0.0, 0.52], [0.54, 0.52], [0.555, 0.53], [0.555, 0.56], [0.54, 0.572], [0.0, 0.572]], x, y, 0, old, 40); K.turn('foot', [[0.30, 0.0], [0.31, 0.03], [0.14, 0.07], [0.09, 0.16], [0.08, 0.34], [0.16, 0.48], [0.22, 0.52]], x, y, 0, beam, 28); K.block(x - 0.42, y - 0.42, x + 0.42, y + 0.42, 0.58); hold = []
    for k, (n, a, q, c) in enumerate((('ankle', 210, 0.30, RUST[1]), ('handbag', 330, 0.30, CREAM[2]), ('tall', 90, 0.28, RUST[2]))): t = math.radians(a); px, py = x + q * math.cos(t), y + q * math.sin(t); K.put('ware_' + n, px, py, 0.573, 180 - 10 * k, solid=False, tint=c, id=f'P1_{k}_0'); hold.append([n, round(px, 3), round(py - 0.08, 3), 0.62, c])
    K.mark('rack', x, y, 0.57, 0, id='P1', sort='table', w=1.0, holds=hold); K.put('rug_kilim', 0.05, 7.4, 0.001, h=12, solid=False)


def till(K, T, w, d, r, old, brass, paint, lime, black, **_):      # at the back on the left: a counter of old boards, a white top; behind it baskets, plants and the name on the wall
    x0, x1, y0, y1 = -4.55, -1.85, 10.05, 10.70; K.box('body', x0 + 0.02, y0 + 0.03, 0.06, x1 - 0.02, y1, 0.94, paint, 0.002); n = 15
    for i in range(n): a = x0 + (x1 - x0) * i / n; K.box('board', a + 0.001, y0 + r.uniform(0.004, 0.012), 0.05, a + (x1 - x0) / n - 0.001, y0 + 0.032, 0.94, old, 0.004)
    K.box('foot', x0 + 0.05, y0 + 0.05, 0, x1 - 0.05, y1 - 0.02, 0.06, black, 0); K.box('top', x0 - 0.02, y0 - 0.02, 0.94, x1 + 0.02, y1 + 0.02, 0.985, K.mat('marble_white', tint='#f6f3ee'), 0.005); K.block(x0, y0, x1, y1, 0.99); z = 0.986
    K.put('till_shop', -2.55, 10.42, z, h=5, solid=False); K.put('card_reader', -2.98, 10.22, z, h=172, solid=False); K.put('vase_flowers', -4.22, 10.42, z, solid=False); K.put('candle_jar', -3.92, 10.48, z, solid=False); K.put('bag_paper', -2.08, 10.46, z, h=168, s=0.8, solid=False); pile(K, 'X1', 0, -3.45, 10.42, z, 178, 2, CREAM[1]); K.mark('order', -3.2, y0 - 0.5, 0.985, 0, at=[-3.2, y0 + 0.2]); K.mark('stand', -3.05, y1 + 0.46, 0, 180, role='clerk')
    A = At(K, 0, d); [A.box('shelf', -5.2, -0.27, zz, -1.3, 0, zz + 0.042, old, 0.006) for zz in (1.30, 1.74)]; [A.box('iron', x - 0.012, -0.24, zz - 0.014, x + 0.012, 0, zz, brass, 0.001) for zz in (1.30, 1.74) for x in (-4.9, -3.25, -1.6)]
    for k, (n, x, zz, c) in enumerate((('bag_paper', -4.95, 1.343, None), ('bag_paper', -4.62, 1.343, None), ('basket_wicker', -4.05, 1.343, None), ('plant_trail', -3.55, 1.343, None), ('ware_tote', -2.95, 1.343, RUST[0]), ('basket_wicker', -2.35, 1.343, None), ('ware_handbag', -1.75, 1.343, ROSE[2]), ('plant_small_c', -4.95, 1.783, None), ('ware_hat_wide', -4.45, 1.783, CREAM[2]), ('candle_jar', -4.0, 1.783, None), ('candle_jar', -3.88, 1.783, None), ('plant_trail', -2.5, 1.783, None), ('ware_hat_fedora', -1.85, 1.783, RUST[2]))): K.put(n, x, d - 0.15, zz, 180 + r.uniform(-15, 15), solid=False, **(dict(tint=c) if c else {}))
    A.pic('name', -3.25, 2.62, 1.9, 0.46, -0.010); K.lamp('panel', -3.25, d - 0.55, 3.45, lm=1900, k=3300, w=2.6, d=0.06, aim=(-3.25, d, 2.2)); [K.turn('shade', [[0.125, -0.10], [0.130, -0.095], [0.115, 0.02], [0.030, 0.10], [0.012, 0.105]], x, 10.35, 2.38, two(K.mat('linen', tint='#efe2c8')), 24) for x in (-3.95, -2.45)]; [K.pipe('cord', [(x, 10.35, 2.48), (x, 10.35, 3.9)], 0.003, brass, 6, res=1) for x in (-3.95, -2.45)]; [K.lamp('bulb', x, 10.35, 2.30, lm=900, k=2900, r=0.05) for x in (-3.95, -2.45)]


def cabins(K, T, w, d, h, r, boards, lime, brass, mirror, lens, paint, old, bulb, f, **_):      # at the back on the right: three behind velvet
    y0, z1 = 10.75, 2.75; xs = [0.55, 2.55, 4.72]; a = 0.94; ED = [-0.55, 1.55, 3.55, w]
    A = At(K, 0, y0); posts = [(-0.60, -0.44), (1.47, 1.63), (3.47, 3.63), (5.86, w)]
    for u, v in posts: A.box('post', u, 0, 0, v, 0.16, z1, paint, 0.004, 2)
    A.box('head', -0.60, 0, z1 - 0.20, w, 0.16, z1 + 0.05, old, 0.006, 0); A.box('ledge', -0.64, -0.04, z1 + 0.05, w, 0.20, z1 + 0.09, old, 0.005, 0); A.face('over', -0.60, z1 + 0.09, w, h, 0.02, boards); K.box('back', -0.60, y0 + 0.14, z1 + 0.09, w, y0 + 0.141, h, paint, 0)
    for x in ED[:-1]: K.box('between', x - 0.04, y0 + 0.16, 0, x + 0.04, d, h, lime, 0.002); K.wall([(x, y0), (x, d)])
    for i, (x, c) in enumerate(zip(xs, ('#a4502e', '#b98a32', '#2c5a58'))):
        m, e = (ED[i] + ED[i + 1]) / 2, (ED[i + 1] - ED[i]) / 2 - 0.04; B = At(K, m, d); B.mold('frame', [(0.42, 0, 0.10), (0.42, 0, 2.06), (-0.42, 0, 2.06), (-0.42, 0, 0.10)], (0, -1, 0), [[0, 0], [0, 0.030], [0.010, 0.040], [0.035, 0.040], [0.052, 0.024], [0.054, 0.010]], old, closed=True); B.face('mirror', -0.42, 0.10, 0.42, 2.06, -0.012, mirror); K.mark('mirror', m, d - 0.012, 1.08, 180, w=0.84, hh=1.96)
        K.turn('shade', [[0.125, -0.10], [0.130, -0.095], [0.115, 0.02], [0.030, 0.10], [0.012, 0.105]], m, y0 + 0.95, 2.45, two(K.mat('linen', tint='#efe2c8')), 24); K.pipe('cord', [(m, y0 + 0.95, 2.55), (m, y0 + 0.95, h)], 0.003, brass, 6, res=1); K.lamp('bulb', m, y0 + 0.95, 2.40, lm=1900, k=3300, r=0.06); [K.lamp('panel', m + s * 0.62, d - 0.06, 1.35, lm=330, k=3200, w=0.05, d=1.3, aim=(m + s * 0.2, d - 1.0, 1.2)) for s in (-1, 1)]; K.put('stool_low', m + 0.62, d - 0.42, h=200)
        S = At(K, ED[i] + 0.04, 0, 90); [S.pipe('hook', [(y0 + 0.6 + j * 0.2, 0, 1.72), (y0 + 0.6 + j * 0.2, -0.05, 1.71), (y0 + 0.6 + j * 0.2, -0.065, 1.74)], 0.006, brass, 6, 2) for j in range(3)]; K.put('rug_round', m, y0 + 1.05, 0.001, s=0.62, solid=False)
        u0, u1 = (posts[i][1], posts[i + 1][0]); c0 = u0 + 0.02; g = At(K, c0, y0 + 0.10); K.pipe('rod', [(u0, y0 + 0.10, 2.50), (u1, y0 + 0.10, 2.50)], 0.013, brass, 10, res=1); n, fold = 72, 9; V = []; rr = random.Random(31 + i); ph = [rr.uniform(0.75, 1.25) for _ in range(fold + 1)]; W0 = 0.50
        for q in (1.0, 0.985, 0.9, 0.62, 0.32, 0.03, 0.0):
            for k in range(n + 1): u = k / n * fold; b = int(min(u, fold - 1e-6)); t = u * math.tau; V.append((W0 * k / n + math.cos(t) * 0.006 * (1 - q), -math.sin(t) * (0.034 + 0.022 * (1 - q)) * ph[b] + 0.012 * math.sin(u * 0.7 + q * 2) * (1 - q), 0.012 + 2.48 * q))
        o = g.mesh('curtain', V, [(j * (n + 1) + k + 1, j * (n + 1) + k, (j + 1) * (n + 1) + k, (j + 1) * (n + 1) + k + 1) for j in range(6) for k in range(n)], two(K.mat('plush', tint=c)), smooth=True, sharp=80); o['part'] = 'curtain%d' % (i + 1); o.data.transform(Matrix.Translation((-c0, -(y0 + 0.10), 0))); o.location = (c0, y0 + 0.10, 0)
        K.mark('fit', m, y0 + 1.10, 0, 0, id='F%d' % (i + 1), w=2 * e, d=d - y0 - 0.1, curtain='curtain%d' % (i + 1), shut=round((u1 - u0 - 0.04) / W0, 2))
    K.put('armchair_old', 5.25, 9.72, h=300); K.put('sofa_tufted', 2.6, 9.55, h=0, s=0.92) if False else K.put('ottoman_big', 2.62, 9.55, s=0.95); K.put('ware_handbag', 2.75, 9.60, 0.378, 30, solid=False, tint=RUST[0]); K.put('pillow_b', 5.25, 9.72, 0.42, h=300, s=0.8, solid=False); K.mark('seat', 5.25, 9.72, 0.44, 300, sort='sofa', at=[4.62, 9.36]); K.put('rug_persian_big', 2.7, 9.6, 0.001, h=0, solid=False); K.put('chandelier_crystal', 2.6, 9.5, 3.9, solid=False); K.lamp('bulb', 2.6, 9.5, 3.15, lm=1700, k=2900, r=0.09)


def corners(K, w, d, f, **_):
    K.put('plant_big', -w + 0.62, 9.85, h=40, s=0.95); K.put('plant_monstera', w - 0.72, 1.45, h=200, s=0.72) if False else None; K.put('extinguisher', w - 0.10, 9.15, 0.35, h=270, solid=False); P.switch(At(K, w, 0, 270), f, -9.3, 1.12, 2); P.outlet(At(K, -w, 0, 90), f, 9.55); K.put('plant_hang', -1.15, 9.9, 2.9 - 1.55 + 0.4, solid=False) if False else None


def ways(K):
    W = lambda *p: K.mark('way', 0, 0, pts=[list(q) for q in p]); a, b, c, e = (0.32, 1.55), (-1.55, 2.55), (1.60, 2.55), (0.05, 8.55)
    W((0.32, 0.42), a); W(a, b, (-1.60, 5.0), (-1.45, 7.4), (-1.35, 8.6)); W(a, c, (1.60, 5.0), (1.45, 7.4), (1.45, 8.6)); W((-1.35, 8.6), e, (1.45, 8.6)); W(b, (-3.9, 2.6), (-3.95, 4.8), (-3.95, 7.5), (-3.3, 9.0), (-1.35, 8.6)); W(c, (3.9, 2.6), (3.95, 4.8), (3.95, 7.5), (3.7, 8.4), (1.45, 8.6)); W(e, (0.5, 9.6), (0.55, 10.4), (0.5, 11.85)); W((0.55, 10.4), (2.6, 10.42), (2.55, 11.85)); W((2.6, 10.42), (4.7, 10.45), (4.77, 11.85)); W((3.7, 8.4), (4.40, 9.20), (4.45, 9.75), (4.7, 10.45)); W((-1.35, 8.6), (-1.3, 10.6), (-1.35, 11.25), (-3.05, 11.2))
    for x, y, h in ((-4.6, 2.9, 270), (-4.6, 5.7, 270), (4.6, 3.1, 90), (4.6, 7.9, 90), (-1.05, 2.72, 0), (-1.95, 6.3, 270), (1.95, 6.3, 90)): K.mark('idle', x, y, 0, h, role='browse')
    K.mark('idle', -3.2, 9.4, 0, 0, role='queue', n=1); K.mark('idle', -2.2, 9.1, 0, 0, role='queue', n=2); K.mark('stand', 1.4, 3.0, 0, 200, role='clerk')
