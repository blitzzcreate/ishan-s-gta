# mall_home.py [name ...]: small things that stores in the mall sell by the hundred: boxes with a ribbon, jars, bins and tubes of candy, soft toys, enamel pots, stacks of bowls, bottles, cushions, and what a Japanese store has for the home. The page lays them out board by board (87_stocked.js),
# so each is made of as few triangles as will do from a step away (20 to 700), stands with its middle at 0, its front toward -y, and what comes in many colors is white and dyed copy by copy (slot tint).
import random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent)); sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from plib import *
import parts as Q
from parts import At
TAU = 2 * math.pi
def start(n): p = P(n); return p, At(p)
def dye(p, r=0.5, coat=0.0, metal=0.0): return p.paint('#ffffff', r, metal, slot='tint', coat=coat, name='dyed')
def brick(A, name, a0, b0, c0, a1, b1, c1, m, under=False):      # a plain body; nobody sees its underside
    a0, a1 = min(a0, a1), max(a0, a1); V = [(a0, b0, c0), (a1, b0, c0), (a1, b1, c0), (a0, b1, c0), (a0, b0, c1), (a1, b0, c1), (a1, b1, c1), (a0, b1, c1)]; return A.mesh(name, V, [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)] + ([(3, 2, 1, 0)] if under else []), m)
def ball(A, name, a, b, c, r, m, n=8, k=5, squash=(1, 1, 1)):      # a round body, wider or flatter if need be
    V = [(a, b, c - r * squash[2])] + [(a + r * squash[0] * math.sin(math.pi * j / k) * math.cos(TAU * i / n), b + r * squash[1] * math.sin(math.pi * j / k) * math.sin(TAU * i / n), c - r * squash[2] * math.cos(math.pi * j / k)) for j in range(1, k) for i in range(n)] + [(a, b, c + r * squash[2])]; e = len(V) - 1
    F = [(0, 1 + (i + 1) % n, 1 + i) for i in range(n)] + [(1 + j * n + i, 1 + j * n + (i + 1) % n, 1 + (j + 1) * n + (i + 1) % n, 1 + (j + 1) * n + i) for j in range(k - 2) for i in range(n)] + [(1 + (k - 2) * n + i, 1 + (k - 2) * n + (i + 1) % n, e) for i in range(n)]; return A.mesh(name, V, F, m, smooth=True, sharp=80)


# ----------------------------------------------------------------------------- boxes, tins, bars
def bow(A, z, m, k=1.0):      # two loops and two ends, each a flat strip bent over
    for s in (-1, 1):
        L = [(0, 0), (0.020, 0.018), (0.040, 0.017), (0.046, 0.006), (0.030, 0.001), (0.0, 0.001)]; w = 0.008 * k; V = [(s * x * k, q * w, z + h * k) for x, h in L for q in (-1, 1)]; A.mesh('bow', V, [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) if s < 0 else (2 * i + 1, 2 * i + 3, 2 * i + 2, 2 * i) for i in range(len(L) - 1)], m, smooth=True, sharp=80)
        A.mesh('end', [(0, -0.004 * k, z + 0.002), (s * 0.044 * k, -0.034 * k, z + 0.002), (s * 0.034 * k, -0.042 * k, z + 0.002), (-s * 0.006 * k, -0.006 * k, z + 0.002)], [(0, 1, 2, 3) if s < 0 else (3, 2, 1, 0)], m)
    ball(A, 'knot', 0, 0, z + 0.004 * k, 0.007 * k, m, 6, 3)
def gift(n, w, d, h, k=1.0, cross=True, what='box with a ribbon'):
    p, A = start(n); m, r = dye(p, 0.42), p.mat('silk', tint='#e2c178', two=1); a, b = w / 2, d / 2; brick(A, 'box', -a, -b, 0, a, b, h * 0.62, m); brick(A, 'lid', -a - 0.0018, -b - 0.0018, h * 0.60, a + 0.0018, b + 0.0018, h, m, True); t, e = 0.0085 * k, 0.0030
    brick(A, 'band', -t, -b - e, 0, t, b + e, h + 0.0012, r); cross and brick(A, 'band', -a - e, -t, 0, a + e, t, h + 0.0012, r); bow(A, h + 0.001, r, k); p.save(what, solid=None, at='table')
def gift_box(n): gift(n, 0.20, 0.14, 0.056)
def gift_cube(n): gift(n, 0.090, 0.090, 0.090, 0.85, what='small box with a ribbon, 9 cm')
def gift_tall(n): gift(n, 0.150, 0.150, 0.190, 1.25, what='tall box with a ribbon')
def box_ware(n):      # what small machines, sheets and lamps are packed in: a colored box with a pale label
    p, A = start(n); m, c = dye(p, 0.5), p.paint('#f4f1ea', 0.6); brick(A, 'box', -0.085, -0.055, 0, 0.085, 0.055, 0.225, m); A.quad('label', [(-0.055, -0.0556, 0.105), (0.055, -0.0556, 0.105), (0.055, -0.0556, 0.180), (-0.055, -0.0556, 0.180)], c); A.quad('line', [(-0.055, -0.0556, 0.045), (0.020, -0.0556, 0.045), (0.020, -0.0556, 0.055), (-0.055, -0.0556, 0.055)], c); p.save('upright box with a label', solid=None, at='table')
def box_cake(n):      # white cardboard, a colored ribbon round it
    p, A = start(n); w, r = p.paint('#f8f6f0', 0.55), dye(p, 0.4); brick(A, 'box', -0.115, -0.115, 0, 0.115, 0.115, 0.115, w); brick(A, 'band', -0.011, -0.1165, 0, 0.011, 0.1165, 0.1163, r); bow(A, 0.116, r, 1.0); p.save('cake box with a ribbon', solid=None, at='table')
def tin_round(n): p, A = start(n); A.turn('tin', [[0.052, 0.0], [0.054, 0.004], [0.054, 0.090]], 0, 0, 0, dye(p, 0.3, 0.3), 12); A.turn('lid', [[0.0555, 0.086], [0.0555, 0.102], [0.050, 0.107], [0.0, 0.107]], 0, 0, 0, p.paint('#c7a052', 0.28, 1.0), 12); A.turn('foil', [[0.0545, 0.022], [0.0545, 0.066]], 0, 0, 0, p.paint('#f3eddd', 0.6), 12); p.save('round tin', solid=None, at='table')
def bars_row(n):      # nine bars of chocolate standing like books, a pale label round each
    p, A = start(n); m, c = dye(p, 0.45), p.paint('#f1e9d8', 0.6); r = random.Random(4)
    for i in range(9): x, y = -0.0775 + i * 0.0172, r.uniform(-0.003, 0.003); brick(A, 'bar', x, y - 0.040, 0, x + 0.0146, y + 0.040, 0.156, m); A.quad('label', [(x, y - 0.0403, 0.050), (x + 0.0146, y - 0.0403, 0.050), (x + 0.0146, y - 0.0403, 0.112), (x, y - 0.0403, 0.112)], c)
    p.save('nine bars of chocolate in a row', solid=None, at='table')


# ----------------------------------------------------------------------------- candy
def crumbs(A, n, place, mats, size, long=1.0, seed=1, sides=4):      # candy one sees: n pieces, place(r, i) -> (point, the way outward); each a little hill of four sides
    r = random.Random(seed); V, F, M = [], [], []
    for i in range(n):
        c, nx = place(r, i); c = Vector(c); w = Vector(nx).normalized(); u = w.cross(Vector((0.3, 0.9, 0.2))).normalized(); v = w.cross(u); q = r.uniform(0, math.pi); u, v = u * math.cos(q) + v * math.sin(q), v * math.cos(q) - u * math.sin(q); k = len(V); V.append(tuple(c + w * size * 0.62)); V += [tuple(c + u * (math.cos(TAU * t / sides) * size * 0.62 * long) + v * (math.sin(TAU * t / sides) * size * 0.62)) for t in range(sides)]; F += [(k, k + 1 + t, k + 1 + (t + 1) % sides) for t in range(sides)]; M += [r.randrange(len(mats))] * sides
    o = A.mesh('candy', V, F, mats, smooth=True, sharp=80); o.data.polygons.foreach_set('material_index', M); return o
FIVE = ('#d8242c', '#f3bf1c', '#46a94a', '#2a7fd0', '#ee7aa8')
def bin_(n, mats, long, seed, what):      # a clear bin with a lid that leans; the candy in it rises to the back
    p, A = start(n); M = mats(p); clear, steel = p.glass('#f6fbfc'), p.paint('#c9ccd0', 0.25, 1.0); nx, ny = 11, max(6, round(12 / long)); a, b = 0.136, 0.165
    crumbs(A, nx * ny, lambda r, i: ((-a + 0.012 + (i % nx + 0.5 + r.uniform(-0.28, 0.28)) * (2 * a - 0.024) / nx, -b + 0.02 + (i // nx + 0.5 + r.uniform(-0.28, 0.28)) * (2 * b - 0.03) / ny, 0.052 + 0.110 * (i // nx) / ny + r.uniform(-0.004, 0.006)), (r.uniform(-0.2, 0.2), -0.35, 1)), M, 0.0235, long, seed)
    A.quad('bed', [(-a, -b, 0.046), (a, -b, 0.046), (a, b, 0.160), (-a, b, 0.160)], M[0]); A.quad('bed', [(-a, -b, 0.0), (a, -b, 0.0), (a, -b, 0.046), (-a, -b, 0.046)], M[0]); A.quad('pane', [(-0.139, -0.1675, 0), (0.139, -0.1675, 0), (0.139, -0.1675, 0.135), (-0.139, -0.1675, 0.135)], clear); A.quad('lid', [(-0.139, -0.1675, 0.138), (0.139, -0.1675, 0.138), (0.139, 0.165, 0.245), (-0.139, 0.165, 0.245)], clear); brick(A, 'lip', -0.139, -0.170, 0.128, 0.139, -0.160, 0.140, steel); p.save(what, solid=None, at='table')
def bin_candy(n): bin_(n, lambda p: [dye(p, 0.2, 0.5)], 1.0, 2, 'clear bin of round candy')
def bin_candy_long(n): bin_(n, lambda p: [dye(p, 0.25, 0.4)], 1.75, 6, 'clear bin of long candy')
def bin_candy_mix(n): bin_(n, lambda p: [p.paint(c, 0.2, coat=0.5) for c in FIVE], 1.15, 9, 'clear bin of mixed candy')
def tube_(n, mats, seed, what):      # an upright tube with a spout at its foot; one looks at its front
    p, A = start(n); M = mats(p); clear, dark = p.glass('#f6fbfc'), p.paint('#1c1c1f', 0.5); a, b, h = 0.060, 0.070, 0.700; nx, nz = 5, 24
    crumbs(A, nx * nz, lambda r, i: ((-a + 0.006 + (i % nx + 0.5 + r.uniform(-0.3, 0.3)) * (2 * a - 0.012) / nx, -b + 0.006 + r.uniform(0, 0.004), 0.115 + (i // nx + 0.5 + r.uniform(-0.3, 0.3)) * 0.555 / nz), (r.uniform(-0.3, 0.3), -1, r.uniform(-0.1, 0.4))), M, 0.0225, 1.1, seed); A.quad('fill', [(-a, -b + 0.009, 0.10), (a, -b + 0.009, 0.10), (a, -b + 0.009, 0.68), (-a, -b + 0.009, 0.68)], M[0]); [A.quad('side', [(x, b, 0.10), (x, -b + 0.009, 0.10), (x, -b + 0.009, 0.68), (x, b, 0.68)] if x < 0 else [(x, -b + 0.009, 0.10), (x, b, 0.10), (x, b, 0.68), (x, -b + 0.009, 0.68)], M[0]) for x in (-a, a)]
    A.quad('pane', [(-a - 0.003, -b - 0.004, 0.09), (a + 0.003, -b - 0.004, 0.09), (a + 0.003, -b - 0.004, h), (-a - 0.003, -b - 0.004, h)], clear); A.prism('spout', 0, [(b, 0.10), (-b - 0.004, 0.10), (-b + 0.02, 0.015), (-b + 0.06, 0.0), (b, 0.0)], -a, a, dark, 0.004); p.save(what, solid=None, at='table')
def tube_candy(n): tube_(n, lambda p: [dye(p, 0.2, 0.5)], 3, 'clear tube of candy with a spout')
def tube_candy_mix(n): tube_(n, lambda p: [p.paint(c, 0.2, coat=0.5) for c in FIVE], 8, 'clear tube of mixed candy with a spout')
def rows(n, off=0.0): return lambda i: TAU * (i % n + 0.5 * (i // n % 2) + off) / n      # places round a jar, every other row between those of the one below
def jar_candy(n):      # a glass jar full of candy, a golden lid
    p, A = start(n); m = dye(p, 0.2, 0.5); A.turn('inside', [[0.058, 0.0], [0.062, 0.006], [0.062, 0.150], [0.048, 0.168], [0.048, 0.178]], 0, 0, 0, p.glass('#f5faf8'), 12); r, t = 0.0565, rows(12); crumbs(A, 60, lambda q, i: ((r * math.cos(t(i)), r * math.sin(t(i)), 0.020 + 0.0285 * (i // 12)), (math.cos(t(i)), math.sin(t(i)), 0.1)), [m], 0.026, 1.0, 5)
    A.turn('fill', [[0.0555, 0.003], [0.0555, 0.148], [0.030, 0.156], [0.0, 0.158]], 0, 0, 0, m, 12); A.turn('lid', [[0.051, 0.176], [0.052, 0.180], [0.052, 0.198], [0.046, 0.203], [0.0, 0.204]], 0, 0, 0, p.paint('#c7a052', 0.26, 1.0), 12); p.save('jar of candy with a golden lid', solid=None, at='table')
def bag_candy(n):      # clear foil full of candy, tied with a ribbon, its end spread like a fan
    p, A = start(n); m, foil, r, t = dye(p, 0.2, 0.5), p.glass('#f4f8fa'), p.mat('silk', tint='#e2c178', two=1), rows(10); crumbs(A, 50, lambda q, i: ((0.046 * math.cos(t(i)), 0.032 * math.sin(t(i)), 0.014 + 0.0225 * (i // 10)), (0.046 * math.cos(t(i)), 0.032 * math.sin(t(i)), 0.01)), [m], 0.025, 1.15, 4)
    def ring(z, a, b, wave=0.0): return [((a + wave * (i % 2)) * math.cos(TAU * i / 12), (b + wave * (i % 2)) * math.sin(TAU * i / 12), z + wave * 0.6 * (i % 2)) for i in range(12)]
    V = ring(0, 0.044, 0.030) + ring(0.11, 0.052, 0.036) + ring(0.140, 0.009, 0.008) + ring(0.200, 0.040, 0.016, 0.010); A.mesh('foil', V, [(j * 12 + i, j * 12 + (i + 1) % 12, (j + 1) * 12 + (i + 1) % 12, (j + 1) * 12 + i) for j in range(3) for i in range(12)], foil, smooth=True, sharp=70); bow(A.at(0, -0.012, 180, 0.138), 0, r, 0.75); p.save('bag of candy tied with a ribbon', solid=None, at='table')


# ----------------------------------------------------------------------------- soft toys: sitting, 17 cm high, no animal of anybody's
def toy(n, ears, snout, what):
    p, A = start(n); m, pale, dark = p.mat('plush', tint='#ffffff', slot='tint'), p.mat('plush', tint='#efe6d8'), p.paint('#1a1614', 0.2, coat=0.6); ball(A, 'body', 0, 0.006, 0.055, 0.052, m, 9, 6, (1.0, 0.92, 1.12)); ball(A, 'belly', 0, -0.012, 0.050, 0.040, pale, 8, 5, (0.92, 0.92, 1.05)); ball(A, 'head', 0, -0.004, 0.128, 0.044, m, 9, 6, (1.08, 0.95, 0.95))
    for s in (-1, 1): ball(A, 'arm', s * 0.050, -0.012, 0.074, 0.018, m, 7, 4, (0.85, 1.0, 1.7)); ball(A, 'leg', s * 0.034, -0.050, 0.020, 0.022, m, 7, 4, (0.95, 1.5, 0.95)); ball(A, 'sole', s * 0.034, -0.080, 0.021, 0.013, pale, 6, 3, (1, 0.35, 1)); ball(A, 'eye', s * 0.017, -0.043, 0.136, 0.0052, dark, 6, 4)
    ball(A, 'snout', 0, -0.040, 0.117, 0.018 * snout, pale, 7, 4, (1.15, 0.9, 0.85)); ball(A, 'nose', 0, -0.040 - 0.0165 * snout, 0.122, 0.0062, dark, 6, 3, (1.3, 0.8, 0.9))
    for s in (-1, 1):
        if ears == 'round': ball(A, 'ear', s * 0.036, 0.0, 0.166, 0.018, m, 7, 4, (1, 0.55, 1))
        elif ears == 'hang': ball(A, 'ear', s * 0.050, -0.004, 0.120, 0.020, m, 7, 4, (0.55, 0.9, 1.7))
        elif ears == 'tall': ball(A, 'ear', s * 0.019, 0.004, 0.200, 0.018, m, 7, 5, (0.72, 0.5, 2.2))
        else: A.mesh('ear', [(s * 0.012, 0.006, 0.160), (s * 0.044, 0.006, 0.150), (s * 0.036, 0.0, 0.192), (s * 0.028, -0.014, 0.156)], [(0, 1, 2), (1, 3, 2), (3, 0, 2)] if s < 0 else [(1, 0, 2), (3, 1, 2), (0, 3, 2)], m)
    p.save(what, solid=None, at='table')
def plush_dog(n): toy(n, 'hang', 1.15, 'soft dog')
def plush_cat(n): toy(n, 'point', 0.75, 'soft cat')


# ----------------------------------------------------------------------------- the kitchen
def loop(A, x, z, m, s, w=0.034, out=0.030, r=0.0055): A.pipe('ear', [(x, -w, z), (x + s * out, -w * 0.8, z + 0.004), (x + s * out, w * 0.8, z + 0.004), (x, w, z)], r, m, 5, 2)
def dutch_oven(n):      # heavy, enameled, with a lid and a knob of steel
    p, A = start(n); m, steel = dye(p, 0.14, 0.6), p.paint('#d4d6d8', 0.18, 1.0); A.turn('pot', [[0.100, 0.0], [0.112, 0.012], [0.120, 0.050], [0.121, 0.112]], 0, 0, 0, m, 16); A.turn('foil', [[0.124, 0.112], [0.124, 0.120], [0.112, 0.134], [0.060, 0.148], [0.0, 0.151]], 0, 0, 0, m, 16); A.turn('knob', [[0.010, 0.150], [0.010, 0.160], [0.021, 0.164], [0.021, 0.172], [0.0, 0.176]], 0, 0, 0, steel, 10); [loop(A, s * 0.117, 0.094, m, s) for s in (-1, 1)]; p.save('enameled pot with a lid', solid=None, at='table')
def dutch_small(n): p, A = start(n); m, steel = dye(p, 0.14, 0.6), p.paint('#d4d6d8', 0.18, 1.0); A.turn('pot', [[0.052, 0.0], [0.060, 0.008], [0.064, 0.030], [0.064, 0.060]], 0, 0, 0, m, 12); A.turn('foil', [[0.067, 0.060], [0.066, 0.066], [0.034, 0.078], [0.0, 0.080]], 0, 0, 0, m, 12); A.turn('knob', [[0.006, 0.079], [0.012, 0.087], [0.0, 0.093]], 0, 0, 0, steel, 8); [loop(A, s * 0.062, 0.050, m, s, 0.018, 0.016, 0.0036) for s in (-1, 1)]; p.save('small enameled pot with a lid', solid=None, at='table')
def skillet_enamel(n):      # stands on its rim against the wall behind, so that one sees into it
    p, A = start(n); m, dark = dye(p, 0.16, 0.6), p.paint('#1d1c1c', 0.6); B = A.at(0, 0.0, 180, 0.128); B.M = B.M @ Matrix.Rotation(math.radians(78), 4, 'X'); B.turn('foil', [[0.098, 0.044], [0.122, 0.0], [0.126, 0.0], [0.103, 0.048]], 0, 0, 0, m, 18); B.turn('floor', [[0.0, 0.043], [0.100, 0.043]], 0, 0, 0, dark, 18); B.prism('grip', 2, [(-0.013, 0.118), (0.013, 0.118), (0.017, 0.20), (0.010, 0.235), (-0.010, 0.235), (-0.017, 0.20)], 0.002, 0.012, m, 0.003); p.save('enameled skillet, standing', solid=None, at='table')
def dish_bake(n):      # three dishes for the oven, one in the other
    p, A = start(n); m = dye(p, 0.15, 0.6)
    for i, k in enumerate((1.0, 0.86, 0.73)):
        z = i * 0.022; a, b, h = 0.165 * k, 0.115 * k, 0.062; V = [(s * x, t * y, z + q) for x, y, q in ((a * 0.86, b * 0.84, 0), (a, b, h), (a - 0.008, b - 0.008, h), (a * 0.84, b * 0.82, 0.008)) for s, t in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; A.mesh('dish', V, [(j * 4 + e, j * 4 + (e + 1) % 4, (j + 1) * 4 + (e + 1) % 4, (j + 1) * 4 + e) for j in range(3) for e in range(4)] + [(12, 13, 14, 15)], m, smooth=True, sharp=40); [brick(A, 'ear', s * a, -0.034 * k, z + h - 0.012, s * (a + 0.022), 0.034 * k, z + h - 0.002, m, True) for s in (-1, 1)]
    p.save('three baking dishes one in the other', solid=None, at='table')
def bowls_color(n):      # four bowls one in the other
    p, A = start(n); m = dye(p, 0.18, 0.5); A.turn('foot', [[0.036, 0.0], [0.040, 0.009], [0.064, 0.032], [0.076, 0.062]], 0, 0, 0, m, 14); [A.turn('rim', [[0.071, 0.056 + 0.018 * i], [0.077, 0.063 + 0.018 * i], [0.074, 0.066 + 0.018 * i]], 0, 0, 0, m, 14) for i in range(1, 4)]; A.turn('inside', [[0.074, 0.120], [0.060, 0.092], [0.030, 0.074], [0.0, 0.072]], 0, 0, 0, m, 14); p.save('four bowls one in the other', solid=None, at='table')
def plates_color(n):      # five plates
    p, A = start(n); m = dye(p, 0.18, 0.5); prof = [[0.075, 0.0], [0.082, 0.007]]
    for i in range(5): z = 0.0105 * i; prof += [[0.135, z + 0.0195], [0.123, z + 0.0225]] if i < 4 else [[0.135, z + 0.0200], [0.133, z + 0.0225], [0.093, z + 0.013], [0.088, z + 0.011], [0.0, z + 0.011]]
    A.turn('plates', prof, 0, 0, 0, m, 16); p.save('five plates', solid=None, at='table')
def mug_color(n): p, A = start(n); m, w = dye(p, 0.18, 0.5), p.paint('#f3efe6', 0.25, coat=0.4); A.turn('mug', [[0.034, 0.0], [0.038, 0.004], [0.041, 0.020], [0.041, 0.090]], 0, 0, 0, m, 12); A.turn('inside', [[0.041, 0.090], [0.037, 0.088], [0.034, 0.020], [0.0, 0.014]], 0, 0, 0, w, 12); A.pipe('ear', [(0.039, 0, 0.074), (0.064, 0, 0.072), (0.066, 0, 0.034), (0.039, 0, 0.024)], 0.0045, m, 5, 2); p.save('mug', solid=None, at='table')
def glasses_six(n):      # two rows of three
    p, A = start(n); g, f = p.glass('#eef6f6'), p.paint('#e8f0f0', 0.1); [(A.turn('shade', [[0.028, 0.0], [0.034, 0.105]], x, y, 0, g, 10), A.turn('floor', [[0.0, 0.006], [0.028, 0.006]], x, y, 0, f, 10)) for x in (-0.076, 0.0, 0.076) for y in (-0.038, 0.038)]; p.save('six glasses', solid=None, at='table')
def cookbook(n):      # its cover to the front: a field of color with a plate on it
    p, A = start(n); m, c, w = dye(p, 0.4), p.paint('#f5f0e4', 0.6), p.paint('#ece5d6', 0.8); B = A.at(0, 0, 180); B.M = B.M @ Matrix.Rotation(math.radians(-9), 4, 'X'); brick(B, 'pages', -0.095, 0.002, 0.004, 0.092, 0.024, 0.248, w); B.quad('cover', [(-0.098, 0, 0), (0.098, 0, 0), (0.098, 0, 0.253), (-0.098, 0, 0.253)], m); B.turn('plate', [[0.056, 0.0], [0.056, 0.0012], [0.0, 0.0012]], 0, 0, 0.105, c, 18, 1); B.turn('dish', [[0.034, 0.0014], [0.0, 0.0018]], 0, 0, 0.105, m, 12, 1); B.quad('title', [(-0.066, -0.0008, 0.196), (0.066, -0.0008, 0.196), (0.066, -0.0008, 0.214), (-0.066, -0.0008, 0.214)], c); B.quad('title', [(-0.040, -0.0008, 0.178), (0.040, -0.0008, 0.178), (0.040, -0.0008, 0.185), (-0.040, -0.0008, 0.185)], c); p.save('cookbook, standing', solid=None, at='table')
def bottle_oil(n): p, A = start(n); m = dye(p, 0.1, 0.6); A.turn('bottle', [[0.028, 0.0], [0.030, 0.004], [0.030, 0.150], [0.012, 0.192], [0.012, 0.225]], 0, 0, 0, m, 10); A.turn('cap', [[0.014, 0.222], [0.014, 0.250], [0.0, 0.252]], 0, 0, 0, p.paint('#2a2420', 0.4), 8); A.turn('foil', [[0.0306, 0.040], [0.0306, 0.115]], 0, 0, 0, p.paint('#f0e8d2', 0.7), 10); p.save('slender bottle with a label', solid=None, at='table')
def jar_small(n): p, A = start(n); m = dye(p, 0.12, 0.6); A.turn('jar', [[0.030, 0.0], [0.034, 0.005], [0.034, 0.066], [0.029, 0.074]], 0, 0, 0, m, 10); A.turn('lid', [[0.032, 0.073], [0.032, 0.088], [0.0, 0.090]], 0, 0, 0, p.paint('#3a332c', 0.35, 0.6), 10); A.turn('foil', [[0.0346, 0.016], [0.0346, 0.054]], 0, 0, 0, p.paint('#f3ecda', 0.7), 10); p.save('small jar with a label', solid=None, at='table')
def bag_goods(n):      # a paper bag of pasta or spices, folded over at the top, a clear window in its front
    p, A = start(n); m, c = p.paint('#cbb48c', 0.8), dye(p, 0.5); A.mesh('bag', [(-0.050, -0.030, 0), (0.050, -0.030, 0), (0.050, 0.030, 0), (-0.050, 0.030, 0), (-0.052, -0.026, 0.130), (0.052, -0.026, 0.130), (0.052, 0.026, 0.130), (-0.052, 0.026, 0.130), (-0.052, -0.004, 0.175), (0.052, -0.004, 0.175), (0.052, 0.004, 0.175), (-0.052, 0.004, 0.175)], [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 9, 8), (5, 6, 10, 9), (6, 7, 11, 10), (7, 4, 8, 11), (8, 9, 10, 11)], m); A.quad('window', [(-0.032, -0.0296, 0.030), (0.032, -0.0296, 0.030), (0.032, -0.0280, 0.095), (-0.032, -0.0280, 0.095)], c); p.save('paper bag with a window', solid=None, at='table')


# ----------------------------------------------------------------------------- rooms
def puffed(A, w, h, thick, m, e=0.0):      # a cushion sewn from two cloths: thick in the middle, thin where they meet; it lies with its middle at height 0. e: how much deeper its sides are drawn in than its corners
    U = [-1, -0.84, -0.45, 0, 0.45, 0.84, 1]; n = len(U); V, F = [], []
    for s in (1, -1):
        b = len(V)
        for v in U:
            for u in U: k = (max(0.0, 1 - u ** 4) * max(0.0, 1 - v ** 4)) ** 0.45; V.append((u * w / 2 * (1 - e * (1 - v * v)), v * h / 2 * (1 - e * (1 - u * u)), s * thick / 2 * k))
        F += [q if s > 0 else q[::-1] for j in range(n - 1) for i in range(n - 1) for q in [(b + j * n + i, b + j * n + i + 1, b + (j + 1) * n + i + 1, b + (j + 1) * n + i)]]
    return A.mesh('cushion', V, F, m, smooth=True, sharp=100)
def cushion(n): p, A = start(n); puffed(A.at(0, 0, 180, 0.070), 0.47, 0.34, 0.140, p.mat('linen', tint='#ffffff', slot='tint'), 0.05); p.save('cushion, lying', solid=None, at='table')
def cushion_up(n):      # leaning back, as on a shelf or a bed
    p, A = start(n); B = A.at(0, 0.02, 180, 0.215); B.M = B.M @ Matrix.Rotation(math.radians(76), 4, 'X'); puffed(B, 0.46, 0.46, 0.150, p.mat('linen', tint='#ffffff', slot='tint'), 0.06); p.save('cushion, standing', solid=None, at='table')
def vase_plain(n): p, A = start(n); A.turn('foil', [[0.045, 0.0], [0.058, 0.010], [0.082, 0.085], [0.078, 0.145], [0.040, 0.215], [0.034, 0.245], [0.044, 0.265], [0.038, 0.262], [0.028, 0.240]], 0, 0, 0, dye(p, 0.55), 14); p.save('vase', solid=None, at='table')
def vase_low(n): p, A = start(n); A.turn('foil', [[0.050, 0.0], [0.088, 0.030], [0.098, 0.075], [0.080, 0.120], [0.050, 0.135], [0.046, 0.132], [0.070, 0.112]], 0, 0, 0, dye(p, 0.6), 14); p.save('low round vase', solid=None, at='table')
def candles_three(n):      # thick candles of three heights on a small tray
    p, A = start(n); wax, dark = p.sort(p.paint('#f3ead6', 0.5), 'wax'), p.paint('#2a2622', 0.5); A.turn('tray', [[0.105, 0.0], [0.115, 0.004], [0.115, 0.014], [0.108, 0.012], [0.0, 0.010]], 0, 0, 0, dark, 16)
    for x, y, h in ((-0.045, 0.02, 0.150), (0.045, 0.03, 0.105), (0.005, -0.050, 0.070)): A.turn('candle', [[0.034, 0.010], [0.034, 0.010 + h], [0.030, 0.013 + h], [0.0, 0.009 + h]], x, y, 0, wax, 10); A.pipe('wick', [(x, y, 0.008 + h), (x + 0.001, y, 0.020 + h)], 0.0014, dark, 4, 1)
    p.save('three candles on a tray', solid=None, at='table')
def snow_scene(n):      # what stands on the first table in the weeks before Christmas: heaps of snow, cones of glass, two silver trees full of small lights, a small fir in a pot, a cone wound of twigs, and a card that says what it costs
    p, A = start(n); r = random.Random(5); snow, glass, silver, lit = p.paint('#f6f8fb', 0.95), p.glass('#edf4f1'), p.paint('#dfe5ea', 0.28, 0.35), p.glow('#ffe2ae', 7.0); W, D, nx, ny = 0.95, 0.40, 20, 8
    bump = lambda x, y, a, b, w, h: h * math.exp(-((x - a) ** 2 + (y - b) ** 2) / w); edge = lambda q: max(0.0, 1 - abs(q) ** 5)
    def hill(x, y): return edge(x / W) * edge(y / D) * (0.045 + bump(x, y, -0.42, 0.02, 0.09, 0.10) + bump(x, y, 0.30, 0.08, 0.12, 0.13) + bump(x, y, 0.72, -0.05, 0.05, 0.06))
    V = [(x, y, hill(x, y) + (0.012 * r.random() if hill(x, y) > 0.01 else 0.0)) for y in [D * (2 * j / ny - 1) for j in range(ny + 1)] for x in [W * (2 * i / nx - 1) for i in range(nx + 1)]]; V = [(x * (0.93 + 0.07 * math.cos(9 * y + 1)), y * (0.80 + 0.14 * math.cos(6.5 * x + 0.6) + 0.06 * math.cos(17 * x)), z) for x, y, z in V]; A.mesh('snow', V, [(j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i) for j in range(ny) for i in range(nx)], snow, smooth=True, sharp=80)
    for x, y, R, H in ((-0.62, 0.12, 0.085, 0.62), (-0.46, -0.10, 0.095, 0.44), (0.10, -0.14, 0.095, 0.46), (0.66, 0.14, 0.085, 0.66), (0.60, -0.16, 0.080, 0.40)): z = hill(x, y); A.turn('shade', [[R, z], [R * 0.97, z + 0.012], [0.010, z + H - 0.008], [0.0, z + H]], x, y, 0, glass, 14)
    for x, y, H in ((-0.02, 0.10, 1.02), (0.36, 0.16, 0.92)):
        z = hill(x, y); A.pipe('trunk', [(x, y, z - 0.01), (x, y, z + H)], 0.007, silver, 5, 1)
        for j in range(11):
            c, l = z + H * (0.12 + 0.86 * j / 10.5), 0.245 * H * (1 - j / 11.6) + 0.022
            for k in range(8 if j < 7 else 5):
                a = k * TAU / (8 if j < 7 else 5) + j * 0.45; u, v = (math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a)); q = lambda f, s, h: (x + u[0] * l * f + v[0] * l * s, y + u[1] * l * f + v[1] * l * s, c + l * h); T_ = [(q(0, 0, 0), q(0.5, 0.035, 0.20), q(1.0, 0, 0.36)), (q(0, 0, 0), q(1.0, 0, 0.36), q(0.5, -0.035, 0.20)), (q(0.38, 0, 0.15), q(0.74, 0.26, 0.40), q(0.52, 0.02, 0.22)), (q(0.38, 0, 0.15), q(0.52, -0.02, 0.22), q(0.74, -0.26, 0.40)), (q(0.66, 0, 0.25), q(0.92, 0.16, 0.50), q(0.76, 0.0, 0.30))]
                A.mesh('twig', [w for t_ in T_ for w in t_], [f for i in range(5) for f in ((3 * i, 3 * i + 1, 3 * i + 2), (3 * i + 2, 3 * i + 1, 3 * i))], silver)
                if (j * 3 + k) % 3 == 0: s_, (e, g, h) = 0.006, q(0.82, 0.0, 0.33); A.mesh('light', [(e - s_, g, h), (e, g - s_, h), (e + s_, g, h), (e, g + s_, h), (e, g, h - s_), (e, g, h + s_)], [(0, 1, 5), (1, 2, 5), (2, 3, 5), (3, 0, 5), (1, 0, 4), (2, 1, 4), (3, 2, 4), (0, 3, 4)], lit)
    z = hill(-0.24, 0.16); A.turn('wound', [[0.085, z], [0.082, z + 0.02], [0.010, z + 0.80], [0.0, z + 0.81]], -0.24, 0.16, 0, p.mat('wood_weave', tint='#8a5f35'), 14)
    z = hill(-0.80, -0.04); A.turn('pot', [[0.035, z], [0.048, z + 0.075], [0.044, z + 0.075], [0.0, z + 0.066]], -0.80, -0.04, 0, p.paint('#b98f74', 0.8), 10); green = p.paint('#33523a', 0.85); [A.turn('branches', [[0.0, z + 0.09 + 0.085 * i], [0.115 - 0.020 * i, z + 0.075 + 0.085 * i], [0.0, z + 0.215 + 0.085 * i]], -0.80, -0.04, 0, green, 9) for i in range(5)]
    for x, y in ((-0.60, -0.29), (-0.14, -0.30), (0.40, -0.30)): z = hill(x, y); A.turn('small', [[0.050, z], [0.052, z + 0.010], [0.006, z + 0.165], [0.0, z + 0.170]], x, y, 0, p.paint('#b7c6c3', 0.35, coat=0.4), 11)
    B = A.at(0.82, -0.30, 180); B.M = B.M @ Matrix.Rotation(math.radians(-14), 4, 'X'); brick(B, 'card', -0.075, 0.0, 0.03, 0.075, 0.008, 0.25, p.paint('#5a1820', 0.4)); B.quad('paper', [(-0.064, -0.001, 0.041), (0.064, -0.001, 0.041), (0.064, -0.001, 0.239), (-0.064, -0.001, 0.239)], p.paint('#dfe6ec', 0.7)); p.save('snow, glass cones and silver trees with lights', solid=None, at='table')
def lantern_table(n):      # black iron and glass, a candle in it
    p, A = start(n); m, g, a = p.paint('#201d1a', 0.5, 0.6), p.glass('#f3f6f4'), 0.095; [brick(A, 'post', x - 0.006, y - 0.006, 0.02, x + 0.006, y + 0.006, 0.285, m) for x in (-a + 0.006, a - 0.006) for y in (-a + 0.006, a - 0.006)]; brick(A, 'foot', -a - 0.008, -a - 0.008, 0, a + 0.008, a + 0.008, 0.022, m)
    ring = lambda k, z: [(-k, -k, z), (k, -k, z), (k, k, z), (-k, k, z)]; A.mesh('roof', ring(a + 0.01, 0.285) + ring(0.022, 0.335), [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7), (3, 2, 1, 0)], m); R = ring(a, 0); [A.quad('pane', [(*R[i][:2], 0.022), (*R[(i + 1) % 4][:2], 0.022), (*R[(i + 1) % 4][:2], 0.285), (*R[i][:2], 0.285)], g) for i in range(4)]
    A.turn('candle', [[0.032, 0.022], [0.032, 0.140], [0.0, 0.138]], 0, 0, 0, p.sort(p.paint('#f3ead6', 0.5), 'wax'), 12); A.pipe('ring', [(0.026 * math.cos(TAU * i / 8), 0, 0.358 + 0.026 * math.sin(TAU * i / 8)) for i in range(8)], 0.003, m, 4, 1, cyclic=True); p.save('iron lantern with a candle', solid=None, at='table')
def basket_plain(n):      # woven, open, a cloth in it
    p, A = start(n); m, c = p.mat('wood_weave', tint='#b08d62'), p.paint('#8a7a64', 0.9); V = lambda k, z: [(-0.165 * k, -0.12 * k, z), (0.165 * k, -0.12 * k, z), (0.165 * k, 0.12 * k, z), (-0.165 * k, 0.12 * k, z)]; A.mesh('basket', V(0.90, 0) + V(1.0, 0.165) + V(0.955, 0.170) + V(0.87, 0.10), [(j * 4 + i, j * 4 + (i + 1) % 4, (j + 1) * 4 + (i + 1) % 4, (j + 1) * 4 + i) for j in range(3) for i in range(4)], m); A.quad('cloth', V(0.88, 0.105), c); [A.pipe('ear', [(s * 0.160, -0.035, 0.160), (s * 0.172, -0.030, 0.205), (s * 0.172, 0.030, 0.205), (s * 0.160, 0.035, 0.160)], 0.006, m, 5, 2) for s in (-1, 1)]; p.save('open basket', solid=None, at='floor')


# ----------------------------------------------------------------------------- a Japanese store
def kettle_iron(n):      # cast, round and low, with a high bail over it
    p, A = start(n); m = dye(p, 0.55); A.turn('body', [[0.048, 0.0], [0.072, 0.012], [0.082, 0.036], [0.0835, 0.040], [0.082, 0.044], [0.076, 0.066], [0.046, 0.084]], 0, 0, 0, m, 18); A.turn('lid', [[0.045, 0.083], [0.040, 0.090], [0.012, 0.095], [0.008, 0.100], [0.012, 0.108], [0.0, 0.112]], 0, 0, 0, m, 14)
    A.pipe('spout', [(0.074, 0, 0.040), (0.100, 0, 0.054), (0.112, 0, 0.078)], 0.0105, m, 7, 2); A.pipe('bail', [(-0.060, 0, 0.074), (-0.066, 0, 0.130), (0.0, 0, 0.170), (0.066, 0, 0.130), (0.060, 0, 0.074)], 0.0042, p.paint('#1b1a19', 0.6), 5, 3); p.save('iron pot for tea', solid=None, at='table')
def striped(A, prof, a, b, n=20):      # turned, its sides in stripes of two colors that run from the foot to the rim
    m = len(prof); V = [(r * math.cos(TAU * i / n), r * math.sin(TAU * i / n), z) for r, z in prof for i in range(n)]; F = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(m - 1) for i in range(n)]; [A.mesh('stripe', V, [f for q, f in enumerate(F) if (q % n) % 2 == k], x, smooth=True, sharp=70) for k, x in ((0, a), (1, b))]
def bowl_stripe(n): p, A = start(n); w, m = p.paint('#f3f0e8', 0.2, coat=0.5), dye(p, 0.2, 0.5); A.turn('foot', [[0.030, 0.0], [0.030, 0.010]], 0, 0, 0, w, 16); striped(A, [[0.030, 0.009], [0.056, 0.024], [0.072, 0.052], [0.075, 0.070]], w, m); A.turn('inside', [[0.075, 0.070], [0.071, 0.068], [0.052, 0.028], [0.0, 0.016]], 0, 0, 0, w, 20); p.save('bowl with stripes', solid=None, at='table')
def cup_stripe(n): p, A = start(n); w, m = p.paint('#f3f0e8', 0.2, coat=0.5), dye(p, 0.2, 0.5); striped(A, [[0.030, 0.0], [0.034, 0.006], [0.036, 0.078]], w, m, 16); A.turn('inside', [[0.036, 0.078], [0.033, 0.076], [0.031, 0.018], [0.0, 0.014]], 0, 0, 0, w, 16); p.save('cup with stripes', solid=None, at='table')
def cloth_dots(n):      # four cloths folded small, one on the other, with white dots
    p, A = start(n); m, w = dye(p, 0.9), p.paint('#f4f0e6', 0.9); r = random.Random(3)
    for i in range(4): x, y, z = r.uniform(-0.003, 0.003), r.uniform(-0.003, 0.003), 0.013 * i; brick(A, 'cloth', x - 0.085, y - 0.060, z, x + 0.085, y + 0.060, z + 0.0118, m); [A.quad('dot', [(x - 0.0795 + 0.017 * j, y - 0.0604, z + 0.003), (x - 0.0735 + 0.017 * j, y - 0.0604, z + 0.003), (x - 0.0735 + 0.017 * j, y - 0.0604, z + 0.009), (x - 0.0795 + 0.017 * j, y - 0.0604, z + 0.009)], w) for j in range(10)]
    [A.quad('dot', [(x - 0.004, y - 0.004, 0.0512), (x + 0.004, y - 0.004, 0.0512), (x + 0.004, y + 0.004, 0.0512), (x - 0.004, y + 0.004, 0.0512)], w) for x in (-0.066 + 0.033 * i for i in range(5)) for y in (-0.040, 0.0, 0.040)]; p.save('four folded cloths with dots', solid=None, at='table')
def doll_wood(n):      # a round head, a body like a post, painted hair and a painted dress
    p, A = start(n); wood, m, dark, red = p.paint('#e8cfa6', 0.35, coat=0.3), dye(p, 0.35, 0.3), p.paint('#1b1614', 0.3, coat=0.4), p.paint('#c23b2c', 0.4); A.turn('dress', [[0.024, 0.0], [0.026, 0.004], [0.024, 0.040], [0.018, 0.078], [0.012, 0.088]], 0, 0, 0, m, 12); ball(A, 'head', 0, 0, 0.108, 0.026, wood, 12, 7, (1.0, 1.0, 0.92)); ball(A, 'hair', 0, 0.0025, 0.111, 0.0265, dark, 12, 7, (1.0, 0.98, 0.93)); A.turn('sash', [[0.0245, 0.042], [0.0232, 0.050]], 0, 0, 0, red, 12); [ball(A, 'eye', s * 0.0085, -0.0245, 0.106, 0.0022, dark, 5, 3) for s in (-1, 1)]; p.save('wooden doll', solid=None, at='table')
def cat_lucky(n):      # white china: it sits, one paw up, a red collar with a bell
    p, A = start(n); w, red, gold, dark, spot = p.paint('#f7f4ec', 0.16, coat=0.6), p.paint('#c22a26', 0.3, coat=0.4), p.paint('#d3a33c', 0.25, 1.0), p.paint('#1c1917', 0.3), p.paint('#c98236', 0.25, coat=0.5); ball(A, 'body', 0, 0, 0.050, 0.046, w, 11, 7, (1.0, 0.92, 1.10)); ball(A, 'head', 0, -0.004, 0.124, 0.040, w, 11, 7, (1.12, 0.95, 0.92)); A.turn('collar', [[0.030, 0.088], [0.034, 0.092], [0.030, 0.097]], 0, -0.002, 0, red, 12); ball(A, 'bell', 0, -0.036, 0.086, 0.0085, gold, 7, 4); ball(A, 'paw', 0.040, -0.018, 0.128, 0.013, w, 7, 5, (0.9, 0.9, 1.5)); ball(A, 'arm', 0.041, -0.012, 0.096, 0.014, w, 7, 5, (0.85, 0.9, 1.9)); [ball(A, 'paw', x, -0.038, 0.014, 0.015, w, 7, 4, (0.9, 1.2, 0.9)) for x in (-0.022, 0.022)]; ball(A, 'spot', 0.018, 0.004, 0.146, 0.022, spot, 7, 4, (1.0, 0.9, 0.75)); A.quad('coin', [(-0.026, -0.0445, 0.040), (0.004, -0.0465, 0.040), (0.004, -0.0440, 0.074), (-0.026, -0.0420, 0.074)], gold)
    for s in (-1, 1): A.mesh('ear', [(s * 0.010, 0.004, 0.156), (s * 0.038, 0.004, 0.144), (s * 0.031, 0.0, 0.180), (s * 0.024, -0.014, 0.150)], [(0, 1, 2), (1, 3, 2), (3, 0, 2)] if s < 0 else [(1, 0, 2), (3, 1, 2), (0, 3, 2)], w); A.pipe('eye', [(s * 0.024, -0.0385, 0.126), (s * 0.017, -0.0415, 0.131), (s * 0.010, -0.0415, 0.126)], 0.0014, dark, 4, 2)
    p.save('china cat that waves', solid=None, at='table')
def notebooks(n):      # a stack of six, their covers a little askew
    p, A = start(n); m, c = dye(p, 0.6), p.paint('#f3eddd', 0.8); r = random.Random(6)
    for i in range(6): x, y, z = r.uniform(-0.004, 0.004), r.uniform(-0.004, 0.004), 0.0095 * i; brick(A, 'pages', x - 0.071, y - 0.101, z + 0.0012, x + 0.071, y + 0.101, z + 0.0080, c); brick(A, 'cover', x - 0.074, y - 0.104, z + 0.0080, x + 0.074, y + 0.104, z + 0.0095, m, True)
    A.quad('label', [(-0.034, -0.066, 0.0573), (0.034, -0.066, 0.0573), (0.034, -0.026, 0.0573), (-0.034, -0.026, 0.0573)], c); p.save('stack of notebooks', solid=None, at='table')


L = {k: v for k, v in list(globals().items()) if callable(v) and getattr(v, '__module__', '') == __name__ and hasattr(v, '__code__') and v.__code__.co_varnames[:v.__code__.co_argcount] == ('n',) and k != 'start'}
if __name__ == '__main__':
    for n in sys.argv[1:] or L:
        try: L[n](n)
        except Exception as e: import traceback; print(n, 'FAILED'); traceback.print_exc()
