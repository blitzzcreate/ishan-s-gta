# light.py [rows] [slim] [folds] [shoes] [bags] [dolls] [head] [things] [name ...]: once more what a store has by the hundred, with a fraction of its triangles (what the player takes in hand is always the fine one):
#   hung_<x>_row    the garments from the side that had none yet, half as fine as <x>_side        hung_<x>_slim    between its neighbors on a rail, where only its edge shows: a quarter
#   fold_<x>_slim   the same within a pile, under others
#   doll_<x>_light  the mannequins with a third of their triangles, their bodies in any color; doll_head: a smooth head for them, it stands on the neck (where that is stands in 87_stocked.js, NECK)
#   <x>_light       other things of which a store has a hundred (THINGS)
#   ware_<x>_one    one shoe of a pair, for walls of them        ware_<x>_light    a bag or a hat on a shelf
import sys, json, math
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path[:0] = [str(HERE), str(HERE.parent)]
import bpy, bmesh, numpy as np, kit, cloth, make
from kit import LIB
SHOES = 'loafers oxfords ankle flats heels chunky tall sneakers hightops runners skate hikers boots platform sandals slides'.split(); BAGS = 'tote handbag messenger backpack sling hat_wide hat_fedora hat_beret hat_flat hat_cap hat_beanie hat_bucket hat_cowboy hat_visor'.split(); THINGS = dict(ware_scarf=110, candle_jar=150, tw_mug=210, candlestick_wood=240, vase_c=300)


def load(n):
    with bpy.data.libraries.load(str(LIB / 'props' / n / 'prop.blend')) as (a, b): b.objects = kit.named(a.objects)
    o = b.objects[0]; bpy.context.scene.collection.objects.link(o); return o, json.loads((LIB / 'props' / n / 'meta.json').read_text())


def save(o, name, m, what, **more):
    o.name = 'prop'; me = o.data; me.calc_loop_triangles(); c = [v.co for v in me.vertices]; lo, hi = [min(p[i] for p in c) for i in range(3)], [max(p[i] for p in c) for i in range(3)]; d = LIB / 'props' / name; d.mkdir(parents=True, exist_ok=True); m = {k: v for k, v in m.items() if k not in ('look', 'lm')}; m.update(what=what, tris=len(me.loop_triangles), size=[round(b - a, 3) for a, b in zip(lo, hi)], box=[[round(v, 3) for v in lo], [round(v, 3) for v in hi]], **more)
    bpy.data.libraries.write(str(d / 'prop.blend'), {o}, fake_user=True, compress=True); (d / 'meta.json').write_text(json.dumps(m)); print('%s: %d triangles' % (name, m['tris']), flush=True); bpy.data.objects.remove(o)


def plain(o, home):      # pictures of its own become the color they have on the whole: from three meters nobody reads them
    for i, m in enumerate(o.data.materials):
        q = json.loads(m.get('room', '{}')) if m else {}
        if 'own' not in q: continue
        f = next(iter((LIB / 'props' / (q.get('from') or q.get('home') or home)).glob('%s_color.*' % q['own'])), None); c = '#8c8c8c'
        if f: im = bpy.data.images.load(str(f)); a = np.empty(len(im.pixels), 'f4'); im.pixels.foreach_get(a); a = a.reshape(-1, 4); a = a[a[:, 3] > 0.5][:, :3]; v = a.mean(0) if len(a) else [0.5] * 3; c = '#' + ''.join('%02x' % round(255 * min(1, max(0, float(x)))) for x in v)
        n = bpy.data.materials.new(m.name + '_plain'); n.use_nodes = True; w = dict(color=c, rough=round(float(q.get('rough', 0.6)) * 0.6 + 0.2, 2)); q.get('slot') and w.update(slot=q['slot']); n['room'] = json.dumps(w); n.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (*kit.srgb(c), 1); o.data.materials[i] = n


def slim(n, tris=190): o, m = load(n + '_row' if (LIB / 'props' / (n + '_row') / 'prop.blend').exists() else n + '_side'); save(cloth.thin(o, tris), n + '_slim', m, m['what'].split(', of')[0] + ', between others on a rail')
def fold(n, tris=46): o, m = load(n + '_row'); save(cloth.thin(o, tris), n + '_slim', m, m['what'].split(', of')[0] + ', under others in a pile')
def shoe(n, tris=340):
    o, m = load('ware_' + n); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.calc_center_median().x > 0], context='FACES'); bm.to_mesh(o.data); bm.free(); x = [v.co.x for v in o.data.vertices]; y = [v.co.y for v in o.data.vertices]; dx, dy = -(min(x) + max(x)) / 2, -(min(y) + max(y)) / 2
    for v in o.data.vertices: v.co.x += dx; v.co.y += dy
    plain(o, 'ware_' + n); save(cloth.thin(cloth.lighter(o, int(tris * 1.4)), tris), 'ware_' + n + '_one', m, 'one of these: ' + m['what'], solid=[])
def bag(n, tris=400): o, m = load('ware_' + n); plain(o, 'ware_' + n); save(cloth.thin(cloth.lighter(o, int(tris * 1.4)), tris), 'ware_' + n + '_light', m, m['what'] + ', one of many')

def thing(n, tris): o, m = load(n); plain(o, n); save(cloth.thin(cloth.lighter(o, int(tris * 1.5)), tris), n + '_light', m, m['what'] + ', one of many')
def doll(n, tris):
    o, m = load(n); body = n.endswith('_body')
    if body: q = o.data.materials[0]; w = json.loads(q['room']); w.update(slot='tint', color='#ffffff'); q['room'] = json.dumps(w); c = [v.co for v in o.data.vertices]; top = max(p.z for p in c); r = [p for p in c if p.z > top - 0.012]; print('NECK', n, [round(sum(p[i] for p in r) / len(r), 3) for i in range(2)], round(top, 3), flush=True)
    else: plain(o, n)
    save(cloth.thin(o, tris), n + '_light', m, m['what'] + ', from farther away')


def head(rings=17, round_=22):      # from the neck up: the skull an egg, narrower toward the chin; brow, nose, lips and chin no more than hinted at. It looks to -y, its origin is the top of the neck
    V, F = [], []; g = lambda v, m, w: math.exp(-((v - m) / w) ** 2)
    for j in range(rings + 1):
        t = j / rings; z = 0.232 * (1 - math.cos(math.pi * (0.04 + 0.96 * t))) / 2; e = z / 0.232; up = math.sqrt(max(0, 1 - ((e - 0.56) / 0.44) ** 2)) if e > 0.56 else 1; low = max(0, (0.56 - e) / 0.56)
        end = math.sqrt(min(1, max(0.02, e) / 0.13)); wide = 0.0745 * up * (1 - 0.36 * low ** 1.7) * (0.55 + 0.45 * end); front = 0.094 * up * (1 - 0.10 * low ** 2.0) * (0.72 + 0.28 * end); back = 0.098 * up * (1 - 0.60 * low ** 1.1)
        for i in range(round_):
            a = 2 * math.pi * (i / round_); a -= 0.58 * math.sin(a); x, y = math.sin(a), -math.cos(a); f = max(0, -y); face = g(x, 0, 0.16) * f; k = 0.0
            k += 0.018 * g(z, 0.093, 0.013) * g(x, 0, 0.15) * f + 0.010 * g(z, 0.115, 0.022) * g(x, 0, 0.12) * f - 0.0085 * g(z, 0.128, 0.014) * (g(x, 0.40, 0.20) + g(x, -0.40, 0.20)) * f + 0.004 * g(z, 0.148, 0.016) * g(x, 0, 0.6) * f + 0.0055 * g(z, 0.060, 0.011) * g(x, 0, 0.26) * f - 0.003 * g(z, 0.042, 0.007) * g(x, 0, 0.3) * f + 0.006 * g(z, 0.022, 0.013) * g(x, 0, 0.28) * f
            V.append((x * wide, y * ((front if y < 0 else back)) - k - 0.010, z - 0.004))
    n = round_; F = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(rings) for i in range(n)] + [tuple(range(n))[::-1], tuple(rings * n + i for i in range(n))]; b = len(V); m = 14
    for z, r, y in ((-0.030, 0.056, 0.006), (0.0, 0.0535, 0.006), (0.045, 0.0530, 0.014), (0.085, 0.0500, 0.026)): V += [(math.sin(2 * math.pi * i / m) * r, y - math.cos(2 * math.pi * i / m) * r, z) for i in range(m)]
    F += [(b + j * m + i, b + j * m + (i + 1) % m, b + (j + 1) * m + (i + 1) % m, b + (j + 1) * m + i) for j in range(3) for i in range(m)]
    me = bpy.data.meshes.new('head'); me.from_pydata(V, [], F); o = bpy.data.objects.new('head', me); bpy.context.scene.collection.objects.link(o); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); [setattr(p, 'use_smooth', True) for p in me.polygons]
    q = bpy.data.materials.new('mannequin'); q['room'] = json.dumps(dict(color='#ffffff', rough=0.5, slot='tint')); me.materials.append(q); me.uv_layers.new(name='uv'); save(o, 'doll_head', dict(source='own', solid=[]), "a mannequin's head")


if __name__ == '__main__':
    a = sys.argv[1:]; bpy.ops.wm.read_factory_settings(use_empty=True); have = lambda n: (LIB / 'props' / n / 'prop.blend').exists(); K = sorted({n[:-5] for n in make.MAKE if n.startswith('hung_') and n.endswith('_side')}); only = [n for n in a if n not in ('rows', 'slim', 'folds', 'shoes', 'bags', 'dolls', 'head', 'things')]
    def tried(f, n):
        try: f(n)
        except Exception as e: import traceback; print(n, 'FAILED', e); traceback.print_exc()
    if 'rows' in a:
        for n in K:
            if n + '_row' not in make.MAKE or not have(n + '_row'): make.MAKE[n + '_row'] = ('the same, one of hundreds', make.MAKE[n][1], dict(make.MAKE[n][2], side=2), make.MAKE[n][3]); tried(lambda q: make.one(q, False), n + '_row')
        bpy.ops.wm.read_factory_settings(use_empty=True)
    if 'slim' in a: [tried(slim, n) for n in only or K]
    if 'folds' in a: [tried(fold, n) for n in ('fold_knit', 'fold_cable', 'fold_tee', 'fold_jeans')]
    if 'shoes' in a: [tried(shoe, n) for n in only or SHOES if have('ware_' + n)]
    if 'bags' in a: [tried(bag, n) for n in only or BAGS if have('ware_' + n)]
    if 'head' in a: head()
    if 'dolls' in a:
        for d in sorted((LIB / 'props').glob('doll_?_*')):
            n = d.name; w = json.loads((d / 'meta.json').read_text())
            if n.endswith('_light'): continue
            tried(lambda q: doll(q, max(260, round(w['tris'] * (0.36 if n.endswith('_body') else 0.34 if w['tris'] < 5000 else 0.22)))), n)
    if 'things' in a: [tried(lambda q: thing(q, THINGS[q]), n) for n in THINGS if have(n)]
