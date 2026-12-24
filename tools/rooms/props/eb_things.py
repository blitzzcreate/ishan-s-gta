# eb_things.py [names]: props of the library that only the rooms of dining.py use, mostly lamps that take the place of others in some looks (LOOKS: swap), so they have the same size and the same origin as those: the middle of the shade
import sys, json, math
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parent)); import bpy, bmesh, kit, dining as D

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
    o = K.turn('liner', [[prof(i / 10)[0] * 0.93, prof(i / 10)[1] + 0.008] for i in range(11)], 0, 0, 0, K.glow('#ffd6a0', 1.7), 36); b = bmesh.new(); b.from_mesh(o.data); bmesh.ops.delete(b, geom=[f for f in b.faces if len(f.verts) > 4 and f.calc_center_median().z < 0], context='FACES'); b.to_mesh(o.data); b.free()
    K.tone(o, lambda x, y, z: 0.35 + 0.65 * math.exp(-((z + 0.1 * h) / (0.34 * h)) ** 2)); K.turn('bulb', [[0.001, -0.10 * h - 0.05], [0.04, -0.10 * h - 0.025], [0.05, -0.10 * h], [0.03, -0.10 * h + 0.045], [0.014, -0.10 * h + 0.07]], 0, 0, 0, K.glow('#ffe2b8', 7), 16); K.pipe('stem', [(0, 0, -0.02), (0, 0, h / 2)], 0.008, dark, 6, res=1)

def globes(K, r, h, n, metal='brass'):      # a ring of metal with opal globes on it
    m = K.mat('brass', tint='#d8b06a') if metal == 'brass' else K.mat('steel_black'); K.turn('ring', [[r - 0.012, h * 0.28], [r + 0.012, h * 0.28], [r + 0.012, h * 0.28 + 0.03], [r - 0.012, h * 0.28 + 0.03], [r - 0.012, h * 0.28]], 0, 0, 0, m, 48); [K.pipe('arm', [(-r * math.cos(a), -r * math.sin(a), h * 0.32), (r * math.cos(a), r * math.sin(a), h * 0.32)], 0.006, m, 6, res=1) for a in (0, math.pi / 2)]
    K.turn('hub', [[0.001, h * 0.24], [0.035, h * 0.26], [0.035, h * 0.4], [0.012, h * 0.5]], 0, 0, 0, m, 20); g = K.glow('#ffe6c4', 2.4); q = min(0.085, r * 0.24)
    for i in range(n):
        a = i / n * 2 * math.pi + 0.2; x, y, z = r * math.cos(a), r * math.sin(a), h * 0.28 - q - 0.03; o = K.turn('globe', [[max(0.001, q * math.sin(math.pi * k / 10)), -q * math.cos(math.pi * k / 10)] for k in range(11)], x, y, z, g, 18); K.tone(o, lambda u, v, w: 0.7 + 0.3 * math.exp(-((w - z) / (0.7 * q)) ** 2)) ; K.turn('cap', [[0.026, z + q - 0.008], [0.028, z + q + 0.012], [0.01, z + q + 0.034]], x, y, 0, m, 14)

def shade(K, prof, metal, strength=9, bulb=0.05, at=0.0, white=True):      # a shade of sheet metal: colored outside, white inside, a bulb in it
    K.turn('out', prof, 0, 0, 0, metal, 44); K.turn('in', [[max(0.001, r - 0.003), z + 0.001] for r, z in prof], 0, 0, 0, K.paint('#efe9dc', 0.5) if white else metal, 44).data.flip_normals(); q = bulb; K.turn('bulb', [[0.001, at - q], [q * 0.75, at - q * 0.66], [q, at], [q * 0.75, at + q * 0.66], [0.014, at + q * 1.4]], 0, 0, 0, K.glow('#ffe2b8', strength), 18); K.turn('neck', [[0.03, prof[-1][1] - 0.01], [0.03, prof[-1][1] + 0.05], [0.012, prof[-1][1] + 0.07]], 0, 0, 0, K.mat('brass', tint='#c9a25c', slot='accent'), 16)
def dome(K, r, h): shade(K, [[r * math.sin(a), -h / 2 + h * math.cos(a)] for a in [math.pi / 2 * (1 - i / 9 * 0.94) for i in range(10)]], K.paint('#2d3436', 0.32, slot='lamp', coat=0.4), at=-h * 0.18, bulb=min(0.06, r * 0.16))
def cone(K, r, h): shade(K, [[r, -h / 2], [r * 0.99, -h / 2 + 0.006], [r * 0.28, h * 0.30], [r * 0.22, h * 0.42], [r * 0.12, h / 2]], K.paint('#2d3436', 0.32, slot='lamp', coat=0.4), at=-h * 0.12, bulb=min(0.05, r * 0.18))
def linen(K, r, h):      # a drum of cloth, open below
    o = K.turn('linen', [[r, -h / 2 + h * i / 8] for i in range(9)], 0, 0, 0, K.glow('#ffdcb0', 1.9, slot='lamp'), 48); b = bmesh.new(); b.from_mesh(o.data); bmesh.ops.delete(b, geom=[f for f in b.faces if len(f.verts) > 4], context='FACES'); b.to_mesh(o.data); b.free(); K.tone(o, lambda x, y, z: 0.42 + 0.58 * math.exp(-(z / (0.36 * h)) ** 2)); K.turn('low', [[0.001, -h / 2 + 0.012], [r - 0.006, -h / 2 + 0.012]], 0, 0, 0, K.glow('#ffe6c6', 2.6), 48).data.flip_normals()
    for z in (-h / 2, h / 2): K.turn('hem', [[r - 0.002, z - 0.006], [r + 0.003, z - 0.006], [r + 0.003, z + 0.006], [r - 0.002, z + 0.006], [r - 0.002, z - 0.006]], 0, 0, 0, K.paint('#d9c9ac', 0.8), 48)
def opal(K, r): o = K.turn('opal', [[max(0.001, r * math.sin(math.pi * i / 14)), -r * math.cos(math.pi * i / 14)] for i in range(15)], 0, 0, 0, K.glow('#ffe8ca', 2.3, slot='lamp'), 36); K.tone(o, lambda x, y, z: 0.62 + 0.38 * math.exp(-(z / (0.75 * r)) ** 2)); K.turn('cap', [[r * 0.32, r * 0.93], [r * 0.33, r * 1.02], [r * 0.12, r * 1.12]], 0, 0, 0, K.mat('brass', tint='#c9a25c', slot='accent'), 24)
def own(f): return lambda K, *a: (f(K, 'x', *a), K.put('x', 0, 0, solid=False))      # one of those that rooms make themselves (dining.py), as a thing of the library
S = lambda q, k=1.0: [[a * q, (b - 0.5) * q * k] for a, b in [[0.10, 0.0], [0.36, 0.09], [0.5, 0.27], [0.5, 0.5], [0.42, 0.68], [0.26, 0.86], [0.12, 0.98], [0.09, 1.05]]]
# lamps in three sizes, s about 0.42 across, m 0.9, l 1.4, all with their origin in the middle of the shade: any of them can take the place of any lamp the rooms of dining.py hang up themselves
THINGS = {}
for n, f, a, what in (('basket', basket, dict(s=(0.22, 0.28, 22), m=(0.46, 0.44, 34), l=(0.70, 0.60, 44)), 'woven lamp with a linen liner'), ('dome', dome, dict(s=(0.21, 0.19), m=(0.44, 0.34), l=(0.66, 0.48)), 'metal dome, white inside (slot lamp)'), ('cone', cone, dict(s=(0.20, 0.24), m=(0.42, 0.36)), 'metal cone, white inside (slot lamp)'),
        ('linen', linen, dict(s=(0.20, 0.26), m=(0.45, 0.32), l=(0.70, 0.42)), 'drum of linen (slot lamp: its light)'), ('opal', opal, dict(s=(0.15,), m=(0.26,), l=(0.36,)), 'globe of opal glass'), ('globes', globes, dict(m=(0.44, 0.34, 8), l=(0.68, 0.46, 12)), 'ring of brass with opal globes'),
        ('paper', own(D.paper), dict(s=(0.20, 0.40, 13), m=(0.42, 0.74, 17), l=(0.62, 1.05, 21)), 'round paper lamp (slot lamp: its light)'), ('lantern', own(lambda K, n, r, h, k: D.paper(K, n, r, h, k, 3.0, r * 0.42, '#ff5a38', 1.7)), dict(s=(0.18, 0.30, 11), m=(0.34, 0.52, 15), l=(0.55, 0.80, 19)), 'red silk lantern (slot lamp: its light)'),
        ('silk', own(lambda K, n, r, h, k: D.drum(K, n, r, h, K.mat('brass', tint='#d2a85e', slot='accent'), rods=k, n=min(56, k + 8))), dict(s=(0.21, 0.26, 24), m=(0.46, 0.34, 40), l=(0.70, 0.46, 56)), 'drum of silk in a cage of brass rods'), ('pierced', own(lambda K, n, q, k, c: D.pierced(K, n, S(q, k), K.mat('brass', tint='#d8b06a', slot='accent'), c, 0.86)), dict(s=(0.30, 1.35, (14, 10)), m=(0.50, 1.0, (20, 10)), l=(0.80, 1.0, (26, 12))), 'lamp of pierced brass')):
    for z, q in a.items(): THINGS['eb_%s%s' % (n, '' if z == 'm' else '_' + z)] = (f, q, what + {'s': ', small', 'm': '', 'l': ', very large'}[z] + '; origin in the middle of the shade')
if __name__ == '__main__':
    for n in sys.argv[1:] or THINGS: f, a, what = THINGS[n]; K = kit.Kit(n, 1, 1, 1); f(K, *a); save(K, n, what, 'hang', [0, 0, 0])
