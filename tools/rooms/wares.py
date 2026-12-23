# Small things that lie about in places to eat, made here because they stand there by the dozen and must be light, or because nobody else has them: cups, pastry for the case, a laptop, a newspaper, crumbs, rings of water, a coat over a chair.
# Each is a function (A) that builds it at 0, 0, 0 (parts.own makes a prop of the room out of it): put(K, 'cup', x, y, z, h)
import math, random
import kit, parts as P
from mathutils import Vector
TAU = math.pi * 2


def baked(K, name, tint, rough=0.55): return K.paint(tint, rough, name=name)


def cup(A, saucer=True, drink='#5a3a22', milk='#c79a6a'):      # a coffee cup on its saucer
    K = A.K; c = K.paint('#efece4', 0.16, coat=0.4, name='china'); z = 0.016 if saucer else 0
    if saucer: A.turn('saucer', [[0.0, 0.004], [0.028, 0.004], [0.034, 0.006], [0.058, 0.013], [0.072, 0.019], [0.0725, 0.0205], [0.058, 0.0165], [0.036, 0.0095], [0.0, 0.0085]][::1], 0, 0, 0, c, 20)
    A.turn('cup', [[0.0, 0.0], [0.021, 0.0], [0.022, 0.004], [0.031, 0.016], [0.0385, 0.034], [0.041, 0.054], [0.0398, 0.0545], [0.037, 0.036], [0.030, 0.019], [0.0, 0.010]], 0, 0, z, c, 18); A.turn('coffee', [[0.0, 0.0455], [0.030, 0.0455], [0.0386, 0.0450]][::-1], 0, 0, z, K.paint(drink, 0.12, name='coffee'), 16)
    if milk: A.turn('foam', [[0.0, 0.0459], [0.020, 0.0459]][::-1], 0.004, 0.002, z, K.paint(milk, 0.5, name='foam'), 14)
    A.pipe('ear', [(0.038, 0, z + 0.043), (0.055, 0, z + 0.044), (0.058, 0, z + 0.028), (0.035, 0, z + 0.02)], 0.0036, c, 6, 3)

def used_cup(A): cup(A, True, '#e8e2d6', None); K = A.K; A.turn('ring', [[0.0385, 0.040], [0.0382, 0.047]], 0, 0, 0.016, K.paint('#a5764a', 0.6, name='ring'), 16); A.pipe('spoon', [(-0.05, -0.03, 0.021), (-0.01, -0.052, 0.02), (0.05, -0.045, 0.024)], [0.004, 0.002, 0.003], K.paint('#b9bcbf', 0.25, 1.0, name='steel'), 6, 2)
def mug(A): K = A.K; c = K.paint('#e9e4d8', 0.3, slot='tile', name='mug'); A.turn('mug', [[0.0, 0.0], [0.036, 0.0], [0.039, 0.004], [0.0405, 0.09], [0.039, 0.0915], [0.0375, 0.09], [0.036, 0.008], [0.0, 0.006]], 0, 0, 0, c, 18); A.pipe('ear', [(0.039, 0, 0.074), (0.064, 0, 0.073), (0.066, 0, 0.03), (0.039, 0, 0.022)], 0.0048, c, 6, 3)
def cup_dry(A): K = A.K; c = K.paint('#efece4', 0.16, coat=0.4, name='china'); A.turn('cup', [[0.0, 0.0], [0.021, 0.0], [0.022, 0.004], [0.031, 0.016], [0.0385, 0.034], [0.041, 0.054], [0.0398, 0.0545], [0.037, 0.036], [0.030, 0.019], [0.0, 0.010]], 0, 0, 0, c, 16); A.pipe('ear', [(0.038, 0, 0.043), (0.055, 0, 0.044), (0.058, 0, 0.028), (0.035, 0, 0.02)], 0.0036, c, 6, 2)
# ---- what stands so far off (on high shelves, behind a bar, in a kitchen) that its outline is all one sees of it
def bag(A):      # coffee, a pinched bag with its label
    K = A.K; m, V = K.paint('#1f2022', 0.55, slot='panel', name='bag'), []
    for z, w, d in ((0, 0.044, 0.028), (0.012, 0.047, 0.031), (0.15, 0.047, 0.029), (0.186, 0.047, 0.008), (0.212, 0.047, 0.003)): V += [(-w, -d, z), (w, -d, z), (w, d, z), (-w, d, z)]
    A.mesh('bag', V, [(4 * j + i, 4 * j + (i + 1) % 4, 4 * j + 4 + (i + 1) % 4, 4 * j + 4 + i) for j in range(4) for i in range(4)], m, smooth=True, sharp=35); A.quad('label', [(-0.03, -0.0315, 0.05), (0.03, -0.0315, 0.05), (0.03, -0.0302, 0.125), (-0.03, -0.0302, 0.125)], K.paint('#d9c9a0', 0.7, name='label')); A.quad('line', [(-0.02, -0.0319, 0.088), (0.02, -0.0319, 0.088), (0.02, -0.0316, 0.1), (-0.02, -0.0316, 0.1)], K.paint('#3a2f25', 0.7, name='ink'))
def jar(A, what='#2a1810'):      # beans in a glass jar with a wooden lid
    K = A.K; o = A.turn('beans', [[0.0, 0.006], [0.05, 0.006], [0.0515, 0.012], [0.0515, 0.125], [0.03, 0.137], [0.0, 0.133]], 0, 0, 0, K.paint(what, 0.6, name='beans'), 10); K.tone(o, lambda x, y, z: 0.72 + 0.28 * math.sin(x * 640 + z * 410) * math.sin(y * 590 - z * 530)); A.turn('glass', [[0.05, 0.0], [0.056, 0.006], [0.056, 0.158], [0.05, 0.17]], 0, 0, 0, K.glass('#ffffff', 0.02), 12); A.turn('lid', [[0.053, 0.168], [0.057, 0.17], [0.057, 0.19], [0.053, 0.193], [0.0, 0.193]], 0, 0, 0, K.mat('wood_oak', plain=1, tint='#c9a27a'), 12)
def jar_b(A): jar(A, '#c99a5a')
def paper_cups(A):      # two sleeves of paper cups, upside down
    K = A.K; m = K.paint('#ece8df', 0.6, name='paper_cup')
    for x, n in ((-0.05, 9), (0.05, 6)): q = [[0.0375, 0.0]]; [q.extend(([0.0425, i * 0.014 + 0.001], [0.0425, i * 0.014 + 0.007], [0.039, i * 0.014 + 0.009])) for i in range(n)]; t = n * 0.014; A.turn('cups', q[1:] + [[0.0395, t], [0.029, t + 0.088], [0.026, t + 0.089], [0.0, t + 0.086]], x, 0, 0, m, 12, smooth=30)
def plates(A, n=10, r=0.135, up=0.0085):      # a stack of plates: of all but the topmost one sees the rim
    q = [[r * 0.56, 0.0]]
    for i in range(n): z = 0.012 + i * up; q += [[r * (0.985 + 0.02 * ((i * 7) % 3) / 2), z], [r * (0.985 + 0.02 * ((i * 7) % 3) / 2), z + up * 0.45], [r * 0.94, z + up * 0.5]]
    A.turn('plates', q[:-1] + [[r * 0.70, z - 0.004], [r * 0.6, z - 0.008], [0.0, z - 0.008]], 0, 0, 0, A.K.paint('#efece4', 0.14, coat=0.3, name='china'), 16, smooth=35)
def plates_s(A): plates(A, 9, 0.096, 0.0075)
def bowls(A): plates(A, 6, 0.085, 0.021)
def can(A):      # tomatoes, the big one that kitchens buy
    K = A.K; A.turn('can', [[0.0, 0.001], [0.0755, 0.0], [0.0775, 0.004], [0.0755, 0.008], [0.0755, 0.170], [0.0775, 0.174], [0.0755, 0.178], [0.072, 0.174], [0.0, 0.174]], 0, 0, 0, K.paint('#b9bcbf', 0.3, 1.0, name='tin'), 16); A.turn('label', [[0.0762, 0.012], [0.0762, 0.166]], 0, 0, 0, K.paint('#a8261c', 0.45, name='label_red'), 16, smooth=80); A.turn('band', [[0.0766, 0.062], [0.0766, 0.116]], 0, 0, 0, K.paint('#efe3c4', 0.5, name='label_cream'), 16, smooth=80)
def tumbler(A, fill=0.0): K = A.K; g = K.glass('#eef6f4', 0.02); A.turn('glass', [[0.0, 0.0], [0.028, 0.0], [0.031, 0.004], [0.036, 0.115], [0.0345, 0.115], [0.030, 0.01], [0.0, 0.009]], 0, 0, 0, g, 18)


# ---- out of the oven. Browner on top and at the edges (tone)
def lump(A, name, rings, n, mat, f, wob=0.0, seed=1):      # turned, then made uneven; f(x, y, z) -> 0..1: how brown
    r = random.Random(seed); o = A.turn(name, rings, 0, 0, 0, mat, n, smooth=80)
    if wob: ph = [r.uniform(0, 6) for _ in range(4)]; [setattr(v, 'co', Vector((v.co.x * (1 + wob * math.sin(3 * math.atan2(v.co.y, v.co.x) + ph[0]) + wob * 0.6 * math.sin(7 * math.atan2(v.co.y, v.co.x) + ph[1])), v.co.y * (1 + wob * math.sin(2 * math.atan2(v.co.y, v.co.x) + ph[2])), v.co.z * (1 + wob * 0.8 * math.sin(5 * math.atan2(v.co.y, v.co.x) + ph[3]))))) for v in o.data.vertices]
    A.K.tone(o, f); return o

def muffin(A, dark=False):
    K = A.K; paper = K.paint('#d9cdb2' if not dark else '#4a3427', 0.8, name='paper'); n = 20; V, F = [], []
    for z, r0, d in ((0.0, 0.024, 0.0), (0.0, 0.026, 0.0012), (0.036, 0.034, 0.0022)):
        for i in range(n): a = TAU * i / n; q = r0 + (d if i % 2 else -d); V.append((q * math.cos(a), q * math.sin(a), z))
    for j in range(2):
        for i in range(n): F.append((j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i))
    A.mesh('paper', V, F, paper, smooth=True, sharp=20); top = [[0.033, 0.034], [0.041, 0.041], [0.043, 0.049], [0.037, 0.06], [0.022, 0.069], [0.0, 0.072]]; lump(A, 'top', top, 14, K.paint('#d29a55' if not dark else '#5c3a28', 0.6, name='crumb'), lambda x, y, z: 0.62 + 0.38 * min(1, math.hypot(x, y) / 0.045) if z > 0.045 else 0.95, 0.05, 3 + dark); r = random.Random(5 + dark)
    for i in range(9): a, q = r.uniform(0, TAU), r.uniform(0.004, 0.032); z = 0.071 - (q / 0.041) ** 2 * 0.022; A.turn('berry', [[0.0, -0.004], [0.0042, -0.001], [0.0042, 0.002], [0.0, 0.005]], q * math.cos(a), q * math.sin(a), z, K.paint('#2c2a4a' if not dark else '#2a1710', 0.4, name='berry'), 6)

def cookie(A): K = A.K; lump(A, 'cookie', [[0.03, 0.0], [0.043, 0.004], [0.044, 0.009], [0.036, 0.014], [0.018, 0.015], [0.0, 0.0145]], 16, K.paint('#c98f4e', 0.7, name='crumb'), lambda x, y, z: 1 - 0.35 * max(0, math.hypot(x, y) / 0.044 - 0.55) / 0.45, 0.05, 8); r = random.Random(2); [A.box('chip', q * math.cos(a) - 0.004, q * math.sin(a) - 0.004, 0.012, q * math.cos(a) + 0.004, q * math.sin(a) + 0.003, 0.0185, K.paint('#33201a', 0.35, name='chocolate'), 0.0012) for a, q in [(r.uniform(0, TAU), r.uniform(0.006, 0.034)) for _ in range(9)]]

def ring(A, name, R, r, mat, f, n=20, m=9, squash=0.85):      # bagels and donuts
    V = [((R + r * math.cos(b)) * math.cos(a), (R + r * math.cos(b)) * math.sin(a), r * squash * (1 + math.sin(b))) for a in [TAU * i / n for i in range(n)] for b in [TAU * j / m for j in range(m)]]; F = [(i * m + j, ((i + 1) % n) * m + j, ((i + 1) % n) * m + (j + 1) % m, i * m + (j + 1) % m) for i in range(n) for j in range(m)]; o = A.mesh(name, V, F, mat, smooth=True, sharp=80); A.K.tone(o, f); return o
def bagel(A):
    K = A.K; ring(A, 'bagel', 0.034, 0.021, K.paint('#c68a48', 0.42, name='crust'), lambda x, y, z: 0.72 + 0.28 * abs(z - 0.018) / 0.018); r = random.Random(4)
    for _ in range(44): a, b = r.uniform(0, TAU), r.uniform(0.35, 2.7); q = 0.034 + 0.0214 * math.cos(b); X, Y, Z = q * math.cos(a), q * math.sin(a), 0.0179 * (1 + math.sin(b)) + 0.0004; t = Vector((-math.sin(a), math.cos(a), 0)) * 0.0011; u = Vector((-math.sin(b) * math.cos(a), -math.sin(b) * math.sin(a), 0.85 * math.cos(b))) * 0.0019; c = Vector((X, Y, Z)); A.quad('seed', [c - t - u, c - t + u, c + t + u, c + t - u][::-1], K.paint('#eadfc2' if r.random() < 0.6 else '#2a2420', 0.6, name='seed'))
def donut(A, ice='#e7a3ad'):
    K = A.K; ring(A, 'donut', 0.029, 0.0185, K.paint('#d09a58', 0.6, name='crust'), lambda x, y, z: 0.7 + 0.3 * min(1, abs(z - 0.016) / 0.012)); n, m = 20, 6; w = random.Random(3); d = [w.uniform(-0.25, 0.25) for _ in range(n)]
    V = [((0.029 + 0.0197 * math.cos(b)) * math.cos(TAU * i / n), (0.029 + 0.0197 * math.cos(b)) * math.sin(TAU * i / n), 0.0163 * (1 + math.sin(b)) + 0.0006) for i in range(n) for b in [-0.05 + d[i] + (math.pi + 0.1 - 2 * d[i]) * j / (m - 1) for j in range(m)]]; A.mesh('icing', V, [(i * m + j, ((i + 1) % n) * m + j, ((i + 1) % n) * m + j + 1, i * m + j + 1) for i in range(n) for j in range(m - 1)], K.paint(ice, 0.22, name='icing'), smooth=True, sharp=80)
def donut_b(A): donut(A, '#4a2a1c')
def roll(A):      # a cinnamon roll: a band of dough wound up
    K = A.K; n = 40; V, F = [], []
    for i in range(n + 1):
        t = i / n; a = t * TAU * 2.6; R = 0.006 + 0.036 * t
        for q, z in ((0, 0.0), (0, 0.03), (0.35, 0.036), (0.8, 0.034), (1, 0.026), (1, 0.0)): r = R + 0.012 * q; V.append((r * math.cos(a), r * math.sin(a), z))
    for i in range(n):
        for j in range(5): F.append((i * 6 + j, i * 6 + j + 1, (i + 1) * 6 + j + 1, (i + 1) * 6 + j))
    o = A.mesh('roll', V, F, K.paint('#cf9350', 0.5, name='crust'), smooth=True, sharp=70); K.tone(o, lambda x, y, z: 0.45 + 0.55 * min(1, max(0, (z - 0.012) / 0.02))); r = random.Random(6)
    for _ in range(5): a = r.uniform(0, TAU); A.pipe('icing', [(0.034 * math.cos(a), 0.034 * math.sin(a), 0.0365), (0.012 * math.cos(a + 0.6), 0.012 * math.sin(a + 0.6), 0.0385), (0.036 * math.cos(a + 2.6), 0.036 * math.sin(a + 2.6), 0.0362)], 0.0028, K.paint('#f3eddf', 0.25, name='sugar'), 5, 3)
def croissant(A):
    K = A.K; n, m = 26, 10; V, F = [], []
    for i in range(n + 1):
        t = i / n * 2 - 1; a = t * 1.25; fat = 0.030 * (1 - abs(t) ** 1.8) + 0.007; step = (abs(t) * 5) % 1; q = fat * (0.86 + 0.2 * step); cx, cy = 0.062 * math.sin(a), 0.062 * (1 - math.cos(a)) - 0.02; nx, ny = math.sin(a), -math.cos(a)
        for j in range(m): b = TAU * j / m; V.append((cx + nx * q * math.cos(b), cy + ny * q * math.cos(b), max(0.0, fat * 0.8 + q * 0.92 * math.sin(b))))
    for i in range(n): F += [(i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j) for j in range(m)]
    F += [tuple(reversed(range(m))), tuple(range(n * m, n * m + m))]; o = A.mesh('croissant', V, F, K.paint('#d08c44', 0.38, coat=0.15, name='crust'), smooth=True, sharp=70); K.tone(o, lambda x, y, z: 0.58 + 0.42 * (0.5 + 0.5 * math.sin(math.hypot(x, y) * 260 + z * 90)) * min(1, 0.4 + z / 0.05))
def loaf(A, cut=False):
    K = A.K; L = 0.115; n = 14; prof = [(-0.044, 0.0), (-0.047, 0.03), (-0.05, 0.052), (-0.036, 0.074), (-0.012, 0.085), (0.012, 0.085), (0.036, 0.074), (0.05, 0.052), (0.047, 0.03), (0.044, 0.0)]; V, F, m = [], [], len(prof); r = random.Random(9)
    for i in range(n + 1): x = -L + 2 * L * i / n; k = 1 - 0.13 * abs(2 * i / n - 1) ** 5; b = r.uniform(0.985, 1.015); V += [(x, y * k * b, z * k * b) for y, z in prof]
    for i in range(n): F += [(i * m + j + 1, i * m + j, (i + 1) * m + j, (i + 1) * m + j + 1) for j in range(m - 1)]
    F += [tuple(range(m)), tuple(reversed(range(n * m, n * m + m)))]; o = A.mesh('loaf', V, F, K.paint('#c4854a', 0.55, name='crust'), smooth=True, sharp=50); K.tone(o, lambda x, y, z: 0.55 + 0.45 * min(1, abs(z - 0.03) / 0.05) if z < 0.07 else 0.62 + 0.3 * abs(math.sin(x * 60)))
def cake(A):      # two layers, a slice gone
    K = A.K; R, H = 0.115, 0.085; part = 0.86; n = 26; cream, sponge = K.paint('#f3ecdd', 0.45, name='cream'), K.paint('#b9824c', 0.8, name='sponge'); A.turn('side', [[R, 0.0], [R + 0.002, 0.004], [R + 0.001, H - 0.004], [R - 0.004, H]], 0, 0, 0, cream, n, smooth=60, part=part); ang = [TAU * part * i / n for i in range(n + 1)]; A.mesh('top', [(0, 0, H)] + [((R - 0.004) * math.cos(a), (R - 0.004) * math.sin(a), H) for a in ang], [(0, i + 1, i + 2) for i in range(n)], cream)
    for a, s in ((0.0, 1), (TAU * part, -1)):
        c, d = math.cos(a), math.sin(a)
        for z0, z1, m in ((0.0, 0.036, sponge), (0.036, 0.044, cream), (0.044, H - 0.005, sponge), (H - 0.005, H, cream)): q = [(0, 0, z0), (R * c, R * d, z0), (R * c, R * d, z1), (0, 0, z1)]; A.quad('cut', q if s > 0 else q[::-1], m)
    for i in range(9): a = TAU * part * (i + 0.5) / 9; A.turn('berry', [[0.0, 0.0], [0.009, 0.003], [0.0095, 0.009], [0.006, 0.015], [0.0, 0.017]], 0.092 * math.cos(a), 0.092 * math.sin(a), H, K.paint('#a3202a', 0.25, name='berry_red'), 8)


# ---- what guests bring and leave
def laptop(A, on='#dfe8f2'):
    K = A.K; shell, dark = K.paint('#a9acb0', 0.35, 0.9, name='alu'), K.paint('#1b1c1f', 0.4, name='plastic_dark'); A.box('base', -0.155, -0.11, 0.002, 0.155, 0.11, 0.016, shell, 0.003); A.quad('keys', [(-0.135, -0.03, 0.0163), (0.135, -0.03, 0.0163), (0.135, 0.09, 0.0163), (-0.135, 0.09, 0.0163)], dark); A.quad('pad', [(-0.045, -0.1, 0.0163), (0.045, -0.1, 0.0163), (0.045, -0.04, 0.0163), (-0.045, -0.04, 0.0163)], K.paint('#94979b', 0.3, 0.8, name='pad'))
    c, s = math.cos(0.33), math.sin(0.33); S = lambda x, u, d: (x, 0.108 + u * s + d * c, 0.016 + u * c - d * s); A.mesh('lid', [S(-0.155, 0, 0), S(0.155, 0, 0), S(0.155, 0.205, 0), S(-0.155, 0.205, 0), S(-0.155, 0, 0.006), S(0.155, 0, 0.006), S(0.155, 0.205, 0.006), S(-0.155, 0.205, 0.006)], [(0, 1, 2, 3), (5, 4, 7, 6), (3, 2, 6, 7), (1, 5, 6, 2), (4, 0, 3, 7)], shell); A.quad('rim', [S(-0.15, 0.006, -0.0006), S(0.15, 0.006, -0.0006), S(0.15, 0.2, -0.0006), S(-0.15, 0.2, -0.0006)], dark); A.quad('screen', [S(-0.144, 0.014, -0.0011), S(0.144, 0.014, -0.0011), S(0.144, 0.194, -0.0011), S(-0.144, 0.194, -0.0011)], K.glow(on, 1.3))
    A.quad('page', [S(-0.09, 0.03, -0.0015), S(0.05, 0.03, -0.0015), S(0.05, 0.17, -0.0015), S(-0.09, 0.17, -0.0015)], K.glow('#ffffff', 1.6)); [A.quad('line', [S(-0.08, 0.155 - i * 0.017, -0.0019), S(-0.08 + w, 0.155 - i * 0.017, -0.0019), S(-0.08 + w, 0.160 - i * 0.017, -0.0019), S(-0.08, 0.160 - i * 0.017, -0.0019)], K.glow('#5a636e', 0.6)) for i, w in enumerate((0.07, 0.115, 0.11, 0.12, 0.09, 0.115, 0.05))]
def newspaper(A):      # folded once, one corner up
    K = A.K; paper, ink, pic = K.paint('#dcd8cc', 0.85, name='newsprint'), K.paint('#77756f', 0.9, name='ink'), K.paint('#8d8a83', 0.9, name='halftone'); w, d = 0.15, 0.19; up = lambda x, y: 0.007 + 0.02 * max(0, (x / w + y / d) / 2 - 0.35) ** 1.5 * 3
    g = [(x, y) for y in [-d + 2 * d * j / 4 for j in range(5)] for x in [-w + 2 * w * i / 4 for i in range(5)]]; V = [(x, y, up(x, y)) for x, y in g]; F = [(j * 5 + i, j * 5 + i + 1, j * 5 + i + 6, j * 5 + i + 5) for j in range(4) for i in range(4)]; A.mesh('sheet', V, F, paper, smooth=True, sharp=80); A.mesh('under', [(x * 1.01 + 0.003, y * 1.005 - 0.002, 0.0035) for x, y in g], F, paper); A.box('fold', -w, -d, 0, w - 0.02, d - 0.03, 0.003, paper, 0.001)
    def bar(x0, y0, x1, y1, m): z = lambda x, y: up(x, y) + 0.0007; A.quad('print', [(x0, y0, z(x0, y0)), (x1, y0, z(x1, y0)), (x1, y1, z(x1, y1)), (x0, y1, z(x0, y1))], m)
    bar(-0.12, 0.145, 0.10, 0.168, K.paint('#2c2b29', 0.9, name='ink_dark')); bar(-0.135, 0.0, 0.02, 0.11, pic)
    for c in range(3): [bar(-0.135 + c * 0.093, -0.025 - i * 0.0155, -0.135 + c * 0.093 + (0.082 if (i * 7 + c) % 5 else 0.05), -0.018 - i * 0.0155, ink) for i in range(9)]
    [bar(0.035, 0.105 - i * 0.0155, 0.117, 0.112 - i * 0.0155, ink) for i in range(7)]
def phone(A): K = A.K; A.box('phone', -0.036, -0.074, 0.0, 0.036, 0.074, 0.0085, K.paint('#1b1c1f', 0.25, name='phone'), 0.003); A.quad('glass', [(-0.033, -0.07, 0.0087), (0.033, -0.07, 0.0087), (0.033, 0.07, 0.0087), (-0.033, 0.07, 0.0087)], K.paint('#0b0c0f', 0.05, coat=1.0, name='screen_off'))
def napkin_used(A):      # crumpled
    K = A.K; r = random.Random(12); n = 7; V = [((i / (n - 1) - 0.5) * 0.11 * r.uniform(0.6, 1), (j / (n - 1) - 0.5) * 0.1 * r.uniform(0.6, 1), r.uniform(0.0, 0.03) * (1 - abs(i / (n - 1) - 0.5) * 1.4) + 0.002) for j in range(n) for i in range(n)]; A.mesh('napkin', V, [(j * n + i, j * n + i + 1, j * n + n + i + 1, j * n + n + i) for j in range(n - 1) for i in range(n - 1)], K.paint('#ece8de', 0.9, name='tissue'), smooth=True, sharp=50)
def crumbs(A, n=26, wide=0.09):
    K = A.K; r = random.Random(7); m = [K.paint(c, 0.8, name='crumbs') for c in ('#c89a5e', '#a8733c', '#e0c090')]
    for i in range(n): a, q = r.uniform(0, TAU), wide * r.random() ** 0.7; x, y, s = q * math.cos(a), q * math.sin(a) * 0.7, r.uniform(0.0008, 0.0026); A.mesh('crumb', [(x - s, y - s, 0), (x + s, y - s * 0.6, 0), (x, y + s, 0), (x, y, s * 1.2)], [(0, 1, 3), (1, 2, 3), (2, 0, 3)], m[i % 3])
def water_ring(A):      # where a glass has stood
    K = A.K; n = 22; r = random.Random(1); V = []
    for i in range(n): a = TAU * i / n; w = r.uniform(0.6, 1.2); V += [((0.032 + 0.0012 * w) * math.cos(a), (0.032 + 0.0012 * w) * math.sin(a), 0.0004), ((0.032 - 0.0012 * w) * math.cos(a), (0.032 - 0.0012 * w) * math.sin(a), 0.0004)]
    A.mesh('ring', V, [(2 * i + 1, 2 * i, 2 * ((i + 1) % n), 2 * ((i + 1) % n) + 1) for i in range(n) if i % 9 != 4], K.paint('#7d5f41', 0.12, name='wet'))
def book_open(A):
    K = A.K; paper = K.paint('#efe9da', 0.85, name='page'); V, F = [], []; n = 9
    for s in (-1, 1):
        k = len(V)
        for i in range(n): t = i / (n - 1); V += [(s * t * 0.13, y, 0.006 + 0.016 * math.sin(math.pi * min(1, t * 1.15)) * (1 - t * 0.6)) for y in (-0.1, 0.1)]
        for i in range(n - 1): q = (k + 2 * i, k + 2 * i + 2, k + 2 * i + 3, k + 2 * i + 1); F.append(q if s > 0 else q[::-1])
    A.mesh('pages', V, F, paper, smooth=True, sharp=60); A.box('cover', -0.135, -0.104, 0.0, 0.135, 0.104, 0.005, K.paint('#7d2f2a', 0.6, name='book'), 0.001); ink = K.paint('#8f8b82', 0.9, name='ink')
    for s in (-1, 1):
        for i in range(11): x0, x1 = (0.025, 0.115) if s > 0 else (-0.115, -0.025); z = lambda x: 0.0066 + 0.016 * math.sin(math.pi * min(1, abs(x) / 0.13 * 1.15)) * (1 - abs(x) / 0.13 * 0.6); y = 0.075 - i * 0.014; xm = (x0 + x1) / 2; A.mesh('line', [(x0, y, z(x0)), (xm, y, z(xm) + 0.0003), (x1, y, z(x1)), (x1, y + 0.004, z(x1)), (xm, y + 0.004, z(xm) + 0.0003), (x0, y + 0.004, z(x0))], [(0, 1, 4, 5), (1, 2, 3, 4)], ink)
def coat(A, mat=None, wide=0.40, top=0.86, back=0.30):      # a coat over the back of a chair (its front toward -y like the chair's): it hangs down behind, its collar and shoulders over the edge, a sleeve on each side
    K = A.K; m = mat or K.mat('wool', plain=1, tint='#4a4f57', rough=1.1); r = random.Random(21); n, W = 18, wide; ph = [r.uniform(0, 6) for _ in range(5)]; V, F = [], []
    rows = [(-0.03, 0.30, 0.9), (-0.045, 0.16, 0.95), (-0.05, 0.05, 1.0), (-0.035, 0.005, 1.02), (0.0, -0.012, 1.04), (0.04, 0.004, 1.05), (0.055, 0.05, 1.05), (0.062, 0.2, 1.06), (0.07, 0.42, 1.12), (0.075, 0.62, 1.2)]      # how far behind the edge, how far below it, how wide
    for j, (dy, dz, k) in enumerate(rows):
        for i in range(n + 1): u = i / n * 2 - 1; hang = min(1, dz / 0.3); f = 0.016 * hang * (math.sin(u * 7 + ph[0]) + 0.6 * math.sin(u * 13 + ph[1])) * (1 if dy > 0 else 0.5); V.append((u * W / 2 * k, back + dy + (f if dy > 0 else -f) + 0.012 * hang * (1 if dy > 0 else -1), top - dz - 0.03 * u * u * (1 if dz < 0.08 else 0) + (0.012 * math.sin(u * 5 + ph[2]) if j in (0, len(rows) - 1) else 0)))
    for j in range(len(rows) - 1):
        for i in range(n): a = j * (n + 1) + i; F.append((a + 1, a, a + n + 1, a + n + 2))
    A.mesh('coat', V, F, m, smooth=True, sharp=80)
    for s in (-1, 1): A.pipe('sleeve', [(s * W * 0.5, back + 0.02, top - 0.03), (s * (W * 0.56), back + 0.05, top - 0.14), (s * (W * 0.58), back + 0.06 + 0.01 * s, top - 0.34), (s * (W * 0.56), back + 0.05, top - 0.55)], [0.055, 0.058, 0.05, 0.045], m, 10, 3)
    A.pipe('collar', [(-0.09, back - 0.03, top - 0.03), (-0.07, back + 0.025, top + 0.018), (0.0, back + 0.04, top + 0.026), (0.07, back + 0.025, top + 0.018), (0.09, back - 0.03, top - 0.03)], 0.017, m, 8, 3)
def tote(A):      # a cloth bag that hangs from a hook at 0, 0, 0
    K = A.K; m = K.mat('canvas', tint='#d9cba9'); V, F = [], []; n = 10
    for s in (-1, 1):
        k = len(V)
        for z, w, d in ((-0.36, 0.17, 0.006), (-0.5, 0.18, 0.045), (-0.68, 0.18, 0.05), (-0.74, 0.165, 0.012)):
            for i in range(n + 1): u = i / n * 2 - 1; V.append((u * w, -0.05 + s * d * (1 - u * u) - 0.01 * math.sin(u * 6 + z * 9) * (1 - u * u), z))
        for j in range(3):
            for i in range(n): a = k + j * (n + 1) + i; q = (a, a + n + 1, a + n + 2, a + 1); F.append(q if s < 0 else q[::-1])
    A.mesh('bag', V, F, m, smooth=True, sharp=80); [A.pipe('strap', [(-0.08, -0.05 + s * 0.008, -0.37), (-0.05, -0.05 + s * 0.006, -0.18), (0.0, -0.045, -0.006), (0.05, -0.05 + s * 0.006, -0.18), (0.08, -0.05 + s * 0.008, -0.37)], 0.0075, m, 6, 3) for s in (-1, 1)]


ALL = {f.__name__: f for f in (cup, used_cup, mug, cup_dry, tumbler, bag, jar, jar_b, paper_cups, plates, plates_s, bowls, can, muffin, cookie, bagel, donut, donut_b, roll, croissant, loaf, cake, laptop, newspaper, phone, napkin_used, crumbs, water_ring, book_open, coat, tote)}; ALL['muffin_b'] = lambda A: muffin(A, True)
THEIRS = dict(mug='tw_mug', tumbler='tw_water', used_cup='used_cup', croissant='pastry_croissant', muffin='pastry_muffin', cookie='pastry_cookie', bagel='pastry_bagel', donut='pastry_donut', donut_b='pastry_donut_choc', roll='pastry_cinnamon', loaf='pastry_loaf', cake='pastry_cake', laptop='laptop', newspaper='newspaper', book_open='book_open', phone='phone')      # what takes its place as soon as the library has it
def name(K, n):      # the prop to put for one of these: the library's, or ours, made now
    q = THEIRS.get(n)
    if q and (kit.LIB / 'props' / q / 'prop.blend').exists(): return q
    return P.own(K, 'w_' + n, ALL[n])
def put(K, n, x, y, z=0.0, h=0.0, s=1.0, **tag): return K.put(name(K, n), x, y, z, h=h, s=s, solid=False, **tag)
