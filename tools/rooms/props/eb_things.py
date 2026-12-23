# eb_things.py [names]: props of the library that only the rooms of dining.py use, mostly lamps that take the place of others in some looks (LOOKS: swap), so they have the same size and the same origin as those: the middle of the shade
import sys, json, math
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parent)); import bpy, kit, dining as D

def save(K, name, what, at, light=None, **more):
    objs = [o for o in bpy.data.objects if o.type == 'MESH']; me = K.join(objs, name); me.calc_loop_triangles(); o = bpy.data.objects.new('prop', me); K.sc.collection.objects.link(o); c = [v.co for v in me.vertices]; lo, hi = [[round(f(v[i] for v in c), 3) for i in range(3)] for f in (min, max)]
    d = kit.LIB / 'props' / name; d.mkdir(parents=True, exist_ok=True); bpy.data.libraries.write(str(d / 'prop.blend'), {o}, fake_user=True, path_remap='ABSOLUTE'); (d / 'meta.json').write_text(json.dumps(dict(what=what, size=[round(b - a, 3) for a, b in zip(lo, hi)], box=[lo, hi], solid=[], tris=len(me.loop_triangles), source='own', at=at, **({'light': light} if light else {}), **more))); print(name, len(me.loop_triangles), 'triangles', lo, hi)

def basket(K, r, h, strands, liner=True):      # a woven bell: strips of cane that cross each other, rings above and below, a linen liner that glows behind them
    cane = K.paint('#c79a5b', 0.55, slot='lamp'); dark = K.paint('#8c6536', 0.6); prof = lambda t: (r * (0.30 + 0.70 * math.sin(math.pi * 0.5 * min(1, (1 - t) * 1.12 + 0.02)) ** 0.8), -h / 2 + h * t); m = 9
    for s in (-1, 1):
        for sd in (0, 1):
            V, F = [], []
            for i in range(strands):
                o = len(V)
                for j in range(m + 1):
                    t = j / m; q, z = prof(t); a = i / strands * 2 * math.pi + s * t * 1.15; w = 0.5 * 0.30 * 2 * math.pi / strands * (0.7 + 0.3 * q / r); e = 0.0035 * s * (1 if (i + j) % 2 else -1) + (0 if sd else -0.0012)
                    for k in (-1, 1): V.append(((q + e) * math.cos(a + k * w), (q + e) * math.sin(a + k * w), z))
                F += [(o + 2 * j, o + 2 * j + 1, o + 2 * j + 3, o + 2 * j + 2)[::1 if sd else -1] for j in range(m)]
            K.smooth(K.add('strand', V, F, cane), 60)
    for t in (0.0, 0.33, 0.66, 1.0): q, z = prof(t); K.turn('ring', [[q - 0.007, z - 0.007], [q + 0.007, z - 0.007], [q + 0.007, z + 0.007], [q - 0.007, z + 0.007], [q - 0.007, z - 0.007]], 0, 0, 0, dark, 40)
    o = K.turn('liner', [[prof(i / 10)[0] * 0.93, prof(i / 10)[1] + 0.008] for i in range(11)], 0, 0, 0, K.glow('#ffd6a0', 1.7), 36); b = __import__('bmesh').new(); b.from_mesh(o.data); __import__('bmesh').ops.delete(b, geom=[f for f in b.faces if len(f.verts) > 4 and f.calc_center_median().z < 0], context='FACES'); b.to_mesh(o.data); b.free()
    K.tone(o, lambda x, y, z: 0.35 + 0.65 * math.exp(-((z + 0.1 * h) / (0.34 * h)) ** 2)); K.turn('bulb', [[0.001, -0.10 * h - 0.05], [0.04, -0.10 * h - 0.025], [0.05, -0.10 * h], [0.03, -0.10 * h + 0.045], [0.014, -0.10 * h + 0.07]], 0, 0, 0, K.glow('#ffe2b8', 7), 16); K.pipe('stem', [(0, 0, -0.02), (0, 0, h / 2)], 0.008, dark, 6, res=1)

def globes(K, r, h, n, metal='brass'):      # a ring of metal with opal globes on it
    m = K.mat('brass', tint='#d8b06a') if metal == 'brass' else K.mat('steel_black'); K.turn('ring', [[r - 0.012, h * 0.28], [r + 0.012, h * 0.28], [r + 0.012, h * 0.28 + 0.03], [r - 0.012, h * 0.28 + 0.03], [r - 0.012, h * 0.28]], 0, 0, 0, m, 48); [K.pipe('arm', [(-r * math.cos(a), -r * math.sin(a), h * 0.32), (r * math.cos(a), r * math.sin(a), h * 0.32)], 0.006, m, 6, res=1) for a in (0, math.pi / 2)]
    K.turn('hub', [[0.001, h * 0.24], [0.035, h * 0.26], [0.035, h * 0.4], [0.012, h * 0.5]], 0, 0, 0, m, 20); g = K.glow('#ffe6c4', 2.4); q = min(0.085, r * 0.24)
    for i in range(n):
        a = i / n * 2 * math.pi + 0.2; x, y, z = r * math.cos(a), r * math.sin(a), h * 0.28 - q - 0.03; o = K.turn('globe', [[max(0.001, q * math.sin(math.pi * k / 10)), -q * math.cos(math.pi * k / 10)] for k in range(11)], x, y, z, g, 18); K.tone(o, lambda u, v, w: 0.7 + 0.3 * math.exp(-((w - z) / (0.7 * q)) ** 2)) ; K.turn('cap', [[0.026, z + q - 0.008], [0.028, z + q + 0.012], [0.01, z + q + 0.034]], x, y, 0, m, 14)

THINGS = dict(eb_basket=lambda: (basket, (0.46, 0.44, 34), 'large woven lamp; its origin is the middle of the shade', [0, 0, -0.04]), eb_basket_s=lambda: (basket, (0.22, 0.28, 22), 'small woven lamp, the same way', [0, 0, -0.03]), eb_basket_l=lambda: (basket, (0.70, 0.60, 44), 'very large woven lamp, the same way', [0, 0, -0.06]),
    eb_globes=lambda: (globes, (0.44, 0.34, 8), 'brass ring with opal globes; origin in the middle', [0, 0, 0]), eb_globes_l=lambda: (globes, (0.68, 0.46, 12), 'large brass ring with opal globes', [0, 0, 0]))
if __name__ == '__main__':
    for n in sys.argv[1:] or THINGS: f, a, what, light = THINGS[n](); K = kit.Kit(n, 1, 1, 1); f(K, *a); save(K, n, what, 'hang', light)
