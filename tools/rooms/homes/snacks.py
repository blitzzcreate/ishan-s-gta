# What one can take out of a fridge at home, and eat or drink standing in front of it (87_dwell.js, SNACK): each is a thing of its own, so that it can leave its shelf; what is bitten into also as it is after one bite and after two.
# In the hand it is held as 87_manners.js holds what one takes with both hands: its front (-y) toward the mouth. A slice is drawn with its tip to +y and turned round at the end (hand).
import math, random
import bpy
from mathutils import Matrix
D2R = math.pi / 180


def wedge(K, name, cut, half, L, z0, z1, top, side, under, bump=0.0015, seed=3):      # a slice, its tip toward +y; cut: how much of it is gone from the tip, with the marks of teeth along the edge. -> how far it reaches, how wide it is there
    r = random.Random(seed); lo, hi = -L / 2, L / 2; edge = lambda t: hi - 0.004 * (1 - abs(t)) if not cut else hi - L * cut + 0.010 * abs(math.sin(1.5 * math.pi * (t + 1) + 0.4)) - 0.006 * t * t; wide = lambda y: max(0.0035, half * (hi - y) / L); n, m = 14, 12; V, F = [], []
    for j in range(m + 1):
        for i in range(n + 1): t = -1 + 2 * i / n; y = lo + (edge(t) - lo) * j / m; rim = min(1, 4 * (1 - abs(t))) * min(1, 4 * (1 - j / m) + 0.25); V.append((t * wide(y), y, z1 - 0.002 * (1 - rim) + bump * rim * (r.random() * 2 - 1)))
    F = [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(m) for i in range(n)]; K.smooth(K.add(name, V, F, top), 60); ring = [(n + 1) * j for j in range(m + 1)] + [m * (n + 1) + i for i in range(1, n + 1)] + [j * (n + 1) + n for j in range(m - 1, -1, -1)]; W = [V[i] for i in ring] + [(V[i][0] * 0.97, V[i][1], z0) for i in ring]; k = len(ring)
    K.smooth(K.add(name, W, [(i, i + 1, i + 1 + k, i + k) for i in range(k - 1)], side), 50); K.add(name, [(V[i][0] * 0.97, V[i][1], z0) for i in ring], [tuple(range(k))], under); return edge(0)


def hand(make, L):      # as the hands want it: the tip 45 mm in front of its middle, toward the mouth; what has been eaten of it does not move the rest
    have = set(bpy.data.objects); make(); [o.data.transform(Matrix.Translation((0, L / 2 - 0.045, 0)) @ Matrix.Rotation(math.pi, 4, 'Z')) for o in bpy.data.objects if o not in have]


def pizza(K, cut):
    crust, base, cheese, brown, red, dark = K.paint('#b97f3e', 0.7), K.paint('#c99a58', 0.8), K.paint('#dba63f', 0.34, coat=0.25), K.paint('#b8662a', 0.4, coat=0.2), K.paint('#a13a25', 0.36, coat=0.35), K.paint('#6f2418', 0.45); L, h = 0.165, 0.060; end = wedge(K, 'slice', cut, h, L, 0.0, 0.010, cheese, base, base); r = random.Random(11)
    K.pipe('crust', [(u * h * 1.02, -L / 2 + 0.004 - 0.007 * (1 - u * u), 0.010 + 0.002 * math.sin(u * 5)) for u in [i / 5 - 1 for i in range(11)]], 0.0105, crust, 10, res=2)
    for u, v in ((-0.030, -0.045), (0.026, -0.052), (0.004, -0.004), (-0.004, 0.040)):
        if v + 0.012 < end: K.turn('salami', [[0.0162, 0.0094], [0.0166, 0.0116], [0.0150, 0.0126], [0.0135, 0.0122], [0.001, 0.0118]], u, v, 0, red, 18); K.turn('rim', [[0.0167, 0.0100], [0.0170, 0.0121], [0.0152, 0.0130]], u, v, 0, dark, 18)
    for i in range(16):
        v = r.uniform(-L / 2 + 0.012, end - 0.012); u = r.uniform(-1, 1) * h * (L / 2 - v) / L * 0.8; K.turn('spot', [[r.uniform(0.003, 0.007), 0.0098], [0.002, 0.0125], [0.0005, 0.0127]], u, v, 0, brown, 9)


def cake(K, cut):
    sponge, cream, choc = K.paint('#6b4128', 0.85), K.paint('#efe4cf', 0.5), K.paint('#2f1a10', 0.3, coat=0.4); L, h = 0.115, 0.036
    for a, b, m in ((0.0, 0.018, sponge), (0.018, 0.024, cream), (0.024, 0.042, sponge), (0.042, 0.050, choc)): end = wedge(K, 'layer', cut, h, L, a, b, m, m, m, 0.0006, 5)
    K.box('back', -h * 1.02, -L / 2 - 0.006, 0, h * 1.02, -L / 2, 0.050, choc, 0.003, 2); K.turn('berry', [[0.001, 0.046], [0.009, 0.050], [0.011, 0.058], [0.008, 0.066], [0.001, 0.069]], 0, -L / 2 + 0.018, 0, K.paint('#8e1f2c', 0.2, coat=0.6), 16)


def carton(K):      # milk, with its folded top
    w, h, t = 0.0425, 0.185, 0.226; paper, blue = K.paint('#eef0ee', 0.5), K.paint('#3f7fc0', 0.45); K.box('body', -w, -w, 0, w, w, h, paper, 0.0012, 1); K.box('band', -w - 0.0003, -w - 0.0003, h * 0.10, w + 0.0003, w + 0.0003, h * 0.46, blue); K.add('roof', [(-w, -w, h), (w, -w, h), (w, w, h), (-w, w, h), (-w, 0, t), (w, 0, t)], [(0, 1, 5, 4), (2, 3, 4, 5), (1, 2, 5), (3, 0, 4)], paper)
    K.box('fin', -w, -0.0016, t - 0.002, w, 0.0016, t + 0.016, paper); K.turn('lid', [[0.013, 0], [0.013, 0.009], [0.001, 0.010]], 0, 0, 0, blue, 18).data.transform(Matrix.Translation((0, -w * 0.55, h + 0.020)) @ Matrix.Rotation(42 * D2R, 4, 'X'))


KINDS = dict(soda=(['snack_soda'], (0.0, 0.0)), milk=(['snack_milk'], (0, 0)), water=(['snack_water'], (0, 0)), pizza=(['snack_pizza', 'snack_pizza_b', 'snack_pizza_c'], (0, 0)), cake=(['snack_cake', 'snack_cake_b', 'snack_cake_c'], (0, 0)))
def snack(K, S, what, x, y, z, h=180, plate=None):      # puts one where it stands, and says what it is
    names = KINDS[what][0]
    if 'prop:' + names[0] not in K.kept:
        make = dict(soda=lambda _=None: S.can(0, 0, 0, '#b8322c', '#f0ece2'), milk=lambda _=None: carton(K), water=lambda _=None: S.bottle(0, 0, 0, '#7fae9c', '#e9ecea', '#2f5f55', h=0.225, r=0.031))
        for i, n in enumerate(names): K.own(n, make[what] if what in make else (lambda _=None, i=i: hand(lambda: (pizza if what == 'pizza' else cake)(K, (0, 0.34, 0.62)[i]), 0.165 if what == 'pizza' else 0.115)))
    if plate: S.plate(x, y, z, plate, 0.105); z += 0.010
    K.put(names[0], x, y, z, h=h, solid=False, id='snack_' + what)
    for n in names[1:]: K.put(n, x, y, z - 0.004, h=h, s=0.02, solid=False)      # (what it looks like later has to be in the pack: a crumb of it, under the first)
    K.mark('snack', x, y, z, h, id='snack_' + what, what=what, prop=names[0], then=names[1:])


def jar(K, x, y, z, what, lid, r=0.038, h=0.115): K.turn('jar', [[0.001, 0], [r, 0.003], [r, h * 0.86], [r * 0.86, h]], x, y, z, K.paint(what, 0.10, coat=0.7), 22); K.turn('lid', [[r * 0.90, h * 0.90], [r * 0.92, h * 1.06], [r * 0.88, h * 1.09], [0.001, h * 1.09]], x, y, z, lid, 22)
def eggs(K, x, y, z, h=0):      # a carton of six, one gone
    g = K.paint('#a9a296', 0.95); shell = K.paint('#d9b48f', 0.55); K.box('tray', x - 0.075, y - 0.05, z, x + 0.075, y + 0.05, z + 0.032, g, 0.006, 2); [K.turn('egg', [[0.001, 0.004], [0.014, 0.010], [0.021, 0.028], [0.018, 0.045], [0.009, 0.056], [0.001, 0.059]], x - 0.05 + 0.05 * i, y - 0.024 + 0.048 * j, z + 0.010, shell, 14) for i in range(3) for j in range(2) if (i, j) != (2, 0)]
