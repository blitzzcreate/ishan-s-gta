# Potted plants of a true copy (rooms/x_*.py), made to weigh little: a leaf is one sheet that is drawn from both sides and lets light through, and an old pothos is one head of leaves and a few copies of the same hanging strands, each turned another way.
#   pot(A, m)                     a pot with earth in it
#   head(A) strand(A) snake(A) fronds(A)      what grows in it, each for P.own(K, name, ...)
#   Greens(K, pot).vines(A, a, b, z, long=1.0, n=7)      puts pot, head and strands at a, b on a shelf of height z; .put(A, what, a, b, z) a pot with one of the others
import json, math, random
from mathutils import Vector
import parts as P
TAU = math.pi * 2
POTHOS = ('#437a2a', '#5a9335', '#336326', '#73a844')


def leafy(K, color, rough=0.36): m = K.paint(color, rough, name='leaf_' + color[1:]); m['room'] = json.dumps(dict(json.loads(m['room']), two=1, sort='leaf')); return m

def heart(V, F, o, f, side, s, up=Vector((0, 0, 1))):      # one heart-shaped leaf: from its stalk at o toward f, half as wide as long, its upper side to `up`
    n = side.cross(f).normalized(); side = -side if n.dot(up) < 0 else side; n = -n if n.dot(up) < 0 else n; k = len(V)
    for a, b, h in ((0, 0.72, -0.05), (0, 0.10, 0), (0.50, 0.12, 0.07), (0.62, 0.70, 0.05), (0, 1.75, -0.16), (-0.62, 0.70, 0.05), (-0.50, 0.12, 0.07)): V.append(tuple(o + side * (a * s) + f * (b * s) + n * (h * s)))
    F += [(k, k + j, k + j % 6 + 1) for j in range(1, 7)]

def pot(A, m, r=0.10, h=0.17, dish=None):      # a little wider above
    A.turn('pot', [[0.0, 0.0], [r * 0.72, 0.0], [r * 0.75, 0.005], [r, h * 0.86], [r * 1.07, h * 0.87], [r * 1.09, h], [r * 0.98, h], [r * 0.94, h * 0.86]], 0, 0, 0, m, 22); A.turn('earth', [[0.0, h * 0.87], [r * 0.95, h * 0.86]][::-1], 0, 0, 0, A.K.paint('#2e231b', 0.95, name='earth'), 14)
    if dish: A.turn('dish', [[0.0, 0.0], [r * 1.1, 0.0], [r * 1.35, 0.018], [r * 1.38, 0.026], [r * 1.28, 0.026], [r * 1.05, 0.008], [0.0, 0.008]], 0, 0, -0.008, dish, 22)

def head(A, seed=5, n=44, r0=0.10, z=0.17, size=0.054):      # a thick head of heart-shaped leaves, the outer ones hang over the rim
    K = A.K; r = random.Random(seed); G = [leafy(K, c, 0.34) for c in POTHOS]; B = [([], []) for _ in G]
    for i in range(n):
        t = i * 2.39996 + r.uniform(-0.3, 0.3); low = i / n > 0.70; q = r0 * (0.3 + 1.2 * math.sqrt(i / n / 0.70)) if not low else r0 * r.uniform(1.2, 1.65); up = z + 0.19 * (1 - (q / (r0 * 1.7)) ** 2) * r.uniform(0.6, 1.15) + 0.02 if not low else z - 0.08 * r.random(); c, d = math.cos(t), math.sin(t); tilt = r.uniform(-0.1, 0.9) + 0.7 * low
        heart(*B[r.randrange(4)], Vector((c * q, d * q, up)), Vector((c * math.cos(tilt), d * math.cos(tilt), -math.sin(tilt))), (Vector((-d, c, 0)) + Vector((0, 0, r.uniform(-0.35, 0.35)))).normalized(), size * r.uniform(0.75, 1.25))
    for g, (V, F) in zip(G, B): A.mesh('leaf', V, F, g, smooth=True, sharp=80)

def strand(A, seed=1, long=0.9, size=0.050):      # one vine: over the rim at 0, 0, 0 and down before the shelf (its front toward -y), leaves left and right by turns
    K = A.K; r = random.Random(seed); G = [leafy(K, c, 0.34) for c in POTHOS[:3]]; B = [([], []) for _ in G]; x = 0.0; pts = [(0, 0.05, 0.0), (0, 0.0, 0.03), (0, -0.045, -0.02)]; m = max(3, round(long / 0.052))
    for j in range(m):
        x += r.uniform(-0.014, 0.014); z = -0.05 - long * (j + 0.5) / m; y = -0.055 - 0.012 * math.sin(j * 0.9); pts.append((x, y, z)); a = (1 if j % 2 else -1) * r.uniform(0.5, 1.35); f = Vector((math.sin(a) * 0.80, -0.30, -math.cos(a) * 0.75)).normalized(); s = Vector((math.cos(a), r.uniform(-0.3, 0.3), math.sin(a))).normalized(); heart(*B[r.randrange(3)], Vector((x, y, z)), f, (s - f * s.dot(f)).normalized(), size * r.uniform(0.75, 1.2) * (1 - 0.40 * j / m), Vector((0, -1, 0.35)))
    A.pipe('vine', pts[::2] + ([pts[-1]] if len(pts) % 2 == 0 else []), 0.0019, G[2], 4, 1); [A.mesh('leaf', V, F, g, smooth=True, sharp=80) for g, (V, F) in zip(G, B) if F]

def snake(A, seed=1, n=17, high=0.36, wide=0.046, spread=0.11, z=0.14, out_=1.0):      # stiff broad leaves with a pale edge that lean outward and arch (out_: how much; 0.25: a tall one that stands upright)
    K = A.K; r = random.Random(seed); leaf, edge = leafy(K, '#3f6242', 0.40), leafy(K, '#7d9058', 0.45); V, F, G = [], [], []; m = 4
    for i in range(n):
        t = i * 2.39996 + r.uniform(-0.3, 0.3); q = spread * math.sqrt((i + 0.3) / n); hh = high * r.uniform(0.65, 1.05) * (1.15 - 0.4 * q / spread); lean = out_ * r.uniform(0.25, 0.85) * (0.4 + q / spread); w = wide * r.uniform(0.85, 1.15); c, s = math.cos(t), math.sin(t); tw = t + math.pi / 2 + r.uniform(-0.5, 0.5); tx, ty = math.cos(tw), math.sin(tw); k0 = len(V)
        for j in range(m + 1):
            u = j / m; ww = max(w * (0.50 + 1.15 * u) * (1 - u ** 3.0), 0.0006); out = q + lean * hh * u ** 1.7; X, Y, Z = c * out, s * out, z + hh * u * (1 - 0.14 * lean * u); fold = 0.22 * ww
            for k in (-1, -0.80, 0, 0.80, 1): V.append((X + tx * ww * k + c * fold * (1 - abs(k)), Y + ty * ww * k + s * fold * (1 - abs(k)), Z))
        for j in range(m):
            for k in range(4): a = k0 + j * 5 + k; (G if k in (0, 3) else F).append((a, a + 1, a + 6, a + 5))
    A.mesh('leaf', V, F, leaf, smooth=True, sharp=80); A.mesh('leaf', V, G, edge, smooth=True, sharp=80)

def fronds(A, seed=1, n=26, z=0.15, long=0.34, wide=0.021, green='#3c6d35', m=5):      # long narrow leaves in a fountain (dracaena, spider plant, fern)
    K = A.K; r = random.Random(seed); V, F = [], []
    for i in range(n):
        t = TAU * i / n * 2.4 + r.uniform(-0.3, 0.3); L = long * r.uniform(0.7, 1.1); rise = r.uniform(0.25, 1.15); c, s = math.cos(t), math.sin(t); k = len(V)
        for j in range(m + 1): u = j / m; x = L * u * math.cos(rise) * (1 + 0.15 * u); y = z + L * (math.sin(rise) * u - 0.85 * u * u * math.cos(rise) * 0.9); w = wide * (0.4 + 1.2 * u) * (1 - u) ** 0.5 + 0.0008; V += [(c * x - s * w, s * x + c * w, y), (c * x, s * x, y - w * 0.35), (c * x + s * w, s * x - c * w, y)]
        for j in range(m): a = k + 3 * j; F += [(a + 3, a + 4, a + 1, a), (a + 4, a + 5, a + 2, a + 1)]
    A.mesh('leaf', V, F, leafy(K, green, 0.4), smooth=True, sharp=80)


class Greens:
    def __init__(g, K, m, tag='g', r=0.10, h=0.17):      # m: what the pots are made of
        g.K, g.r, g.h, g.tag, g.rnd = K, r, h, tag, random.Random(31); P.own(K, tag + '_pot', lambda A: pot(A, m, r, h)); P.own(K, tag + '_head', lambda A: head(A, 5, 44, r, h)); [P.own(K, tag + '_strand' + q, lambda A, L=L, s=s: strand(A, s, L)) for q, L, s in (('a', 0.95, 3), ('b', 0.52, 8))]
    def vines(g, A, a, b, z, long=1.0, n=7, s=1.0, h=180, wide=78, stay=None):      # long: how far the longest of n strands hangs down (m); h: which way most of them go; wide: how far to both sides of it; stay: how far they may stand out before b
        A.put(g.tag + '_pot', a, b, z, 0, s, solid=False); A.put(g.tag + '_head', a, b, z, g.rnd.uniform(0, 360), s, solid=False)
        for i in range(n): w = h + wide * (2 * (i + 0.5) / n - 1) + g.rnd.uniform(-8, 8); L = long * (1 - 0.55 * abs(2 * (i + 0.5) / n - 1) ** 1.5) * g.rnd.uniform(0.70, 1.02); q = 'a' if L > 0.60 else 'b'; k = L / (0.95 if q == 'a' else 0.52); r = g.r * 1.02 * s; A.put(g.tag + '_strand' + q, a + math.sin(math.radians(w)) * r, b + math.cos(math.radians(w)) * r, z + g.h * s, w, max(0.55, min(1.35, k)), solid=False)
    def put(g, A, what, a, b, z, s=1.0, h=0, t=1.0, pot=True): pot and A.put(g.tag + '_pot', a, b, z, h, s, solid=False); A.put(what, a, b, z, h, s * t, solid=False)
