# boards.py <out folder> [size=256] <dish> ...: a picture of each dish for the lit boards over a counter: all from the same side, 30 degrees from above, a little from the left, cut out (transparent). <name>.png; and for a dish whose glaze, drink or fruit comes in several colors that part white in it, and <name>_c.png: the same picture black, only that part white, so that the page can color it.
# How it is cut out: painted twice, before nothing and before a bright ground: where the ground shows through the picture is clear
import sys, time; sys.path.insert(0, str(__import__('pathlib').Path(__file__).resolve().parent)); from oven import *; import grill; from PIL import Image
SLOT = dict(coldcup='liquid', boba='liquid', latte='foam', juice='liquid', mochidonut='glaze', coconutjar='sauce', cone='scoop2')
class Stand: W = []; sunk = 0

def take(n):      # the dish as it lies in the library
    d = LIB / 'props' / f'food_{n}'; bpy.ops.wm.read_factory_settings(use_empty=True); grill.surface.__defaults__[0].clear()
    with bpy.data.libraries.load(str(d / 'prop.blend')) as (src, dst): dst.objects = ['prop']
    o = dst.objects[0]; o.name = 'lo'; bpy.context.scene.collection.objects.link(o); Q = [json.loads(m.get('room', '{}')) for m in o.data.materials]; gone = [i for i, q in enumerate(Q) if q.get('contact')]; bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.material_index in gone], context='FACES'); bm.to_mesh(o.data); bm.free()
    s = Stand(); s.dir_ = LIB / 'props' / (next((q.get('from') or f'food_{n}' for q in Q if 'own' in q), None) or 'food_ramen'); return s, o, json.loads((d / 'meta.json').read_text())

def picture(n, size=256, down=30, side=-14, over=1.4):
    s, o, M = take(n); V = np.empty(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get('co', V); V = V.reshape(-1, 3); mid = (V.min(0) + V.max(0)) / 2; R = float(np.linalg.norm(V - mid, axis=1).max()); kw = dict(dist=R * 3.1 + 0.04, down=down, side=side, aim=tuple(mid), res=(size, size), over=over); slot = SLOT.get(n)
    if slot:      # that part in plain white
        for m in o.data.materials:
            q = json.loads(m.get('room', '{}'))
            if q.get('slot') == slot: q['tint' if 'own' in q else 'color'] = '#f2f2f2'; m['room'] = json.dumps(q)
    B, W = grill.paint_it(s, '', ground=0.0, **kw), grill.paint_it(s, '', ground=1.0, **kw); a = np.clip(1 - (W - B).mean(2), 0, 1); a = np.where(a < 0.02, 0, a); L = np.where(a[..., None] > 0, B / np.maximum(a, 0.02)[..., None], 0) * 0.92
    if slot: S = np.clip(np.clip(grill.paint_it(s, '', ground=0.0, shine=slot, **kw).mean(2), 0, 1) / np.maximum(a, 0.05), 0, 1); y = L @ np.array([0.2126, 0.7152, 0.0722]); g = y / max(1e-6, np.percentile(y[S > 0.6], 88)) * 0.62; L = L * (1 - S[..., None]) + g[..., None] * S[..., None]      # (what the picture of the dish has of its own color goes, its light and shade and pattern stay)
    c = grill.srgb8(grill.film(L)); P = [np.dstack([c, (a * 255).round().astype(np.uint8)])]
    if slot: P.append(np.dstack([(S * 255).round().astype(np.uint8)] * 3 + [np.full(S.shape, 255, np.uint8)]))
    y, x = np.nonzero(a > 0.03); cy, cx, h = (y.min() + y.max()) / 2, (x.min() + x.max()) / 2, max(np.ptp(y), np.ptp(x)) / 2 * 1.04 + 1; out = []
    for i, q in enumerate(P):      # cut square round the thing; what is clear has no color of its own, so it is made smaller with its colors weighed by how much they cover
        q = np.asarray(q)[::-1].astype(np.float32); y0, x0 = (q.shape[0] - 1 - cy) - h, cx - h; box = (x0, y0, x0 + 2 * h, y0 + 2 * h); al = q[..., 3:] / 255; ch = [Image.fromarray(z).resize((size, size), Image.LANCZOS, box=(max(0, box[0]), max(0, box[1]), min(q.shape[1], box[2]), min(q.shape[0], box[3]))) for z in ([*(q[..., :3] * al).transpose(2, 0, 1), al[..., 0]])]; z = np.stack([np.asarray(k) for k in ch], 2); A = np.clip(z[..., 3:], 0, 1); out.append(Image.fromarray(np.dstack([np.clip(z[..., :3] / np.maximum(A, 1e-3), 0, 255), A * 255]).round().astype(np.uint8)))
    return out

if __name__ == '__main__':
    o = dict(q.split('=') for q in sys.argv[1:] if '=' in q); L = [q for q in sys.argv[1:] if '=' not in q]; out = Path(L[0]); out.mkdir(parents=True, exist_ok=True)
    for n in L[1:]: t = time.time(); [p.save(out / f'{n}{e}.png') for p, e in zip(picture(n, int(o.get('size', 256))), ('', '_c'))]; print(n, '%.0f s' % (time.time() - t), flush=True)
