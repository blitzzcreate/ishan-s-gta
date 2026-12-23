# goods.py <name ...>      small things of a store that are neither cloth nor out of the game: paper bags. Into the library (props/<name>/)
import sys, math, random
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path[:0] = [str(HERE), str(HERE.parent)]
import bpy, kit
from mathutils import Vector


def bag_paper(K, w=0.30, d=0.115, h=0.34):      # a stiff paper bag that stands open, two cords, tissue paper looking out
    paper, inside, cord, tissue = K.paint('#e9e2d4', 0.72, slot='tint'), K.paint('#cfc7b7', 0.85), K.paint('#2b2622', 0.8), K.paint('#f6f2ea', 0.85); r = random.Random(4); nx, nz = 14, 12; V, F = [], []; ring = []
    for s, (x0, y0, x1, y1) in enumerate(((-w / 2, -d / 2, w / 2, -d / 2), (w / 2, -d / 2, w / 2, d / 2), (w / 2, d / 2, -w / 2, d / 2), (-w / 2, d / 2, -w / 2, -d / 2))): n = nx if s % 2 == 0 else 6; ring += [(x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n, s, i / n) for i in range(n)]
    m = len(ring); bend = lambda s, t, z: (0.0035 * math.sin(math.pi * t) * math.sin(math.pi * z) * (1 if s % 2 == 0 else -2.6 * z) + 0.0009 * math.sin(t * 17 + z * 11 + s * 3))
    out = [(0, -1), (1, 0), (0, 1), (-1, 0)]
    for j in range(nz + 1):
        z = j / nz
        for x, y, s, t in ring: b = bend(s, t, z); k = 1 - 0.03 * z; V.append((x * k + out[s][0] * b, y * (1 - 0.10 * z) + out[s][1] * b, z * h))
    for j in range(nz): F += [(j * m + i, j * m + (i + 1) % m, (j + 1) * m + (i + 1) % m, (j + 1) * m + i) for i in range(m)]
    F.append(tuple(reversed(range(m)))); K.smooth(K.add('bag', V, F, paper), 40)
    top = [Vector(V[nz * m + i]) for i in range(m)]; c = sum(top, Vector()) / m; W = [p + (c - p).normalized() * 0.0012 for p in top] + [Vector((p.x * 0.985, p.y * 0.96, p.z - 0.10)) for p in top]; K.smooth(K.add('inner', top + W, [(i, (i + 1) % m, m + (i + 1) % m, m + i) for i in range(m)] + [(m + i, m + (i + 1) % m, 2 * m + (i + 1) % m, 2 * m + i) for i in range(m)], inside), 40)
    # crumpled tissue
    n = 13; T = [((i / (n - 1) - 0.5) * w * 0.90, (j / 6 - 0.5) * d * 0.80, h - 0.035 + 0.030 * r.random() + 0.026 * (1 if (i + j) % 2 else 0)) for j in range(7) for i in range(n)]; K.smooth(K.add('tissue', T, [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(6) for i in range(n - 1)], tissue), 30)
    for s in (-1, 1): y = s * d * 0.45; K.pipe('cord', [(-0.062, y, h - 0.030), (-0.062, y * 1.02, h + 0.004), (-0.056, y * 0.75, h + 0.070), (-0.020, y * 0.55, h + 0.108), (0.020, y * 0.55, h + 0.108), (0.056, y * 0.75, h + 0.070), (0.062, y * 1.02, h + 0.004), (0.062, y, h - 0.030)], 0.0026, cord, 6, res=3)


MAKE = dict(bag_paper=(bag_paper, 'paper bag with cord handles'))
if __name__ == '__main__':
    import wares
    for n in sys.argv[1:]:
        K = kit.Kit(n, 1, 1, 1); have = set(bpy.data.objects); MAKE[n][0](K); wares.save(K, n, [o for o in bpy.data.objects if o not in have], MAKE[n][1])
