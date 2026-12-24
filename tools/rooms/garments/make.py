# make.py <name ...> [--quick] [--big]      makes garments for the library (props/<name>/): prop.blend, meta.json, look.png. The first time each takes half a minute, the cloth has to fall; after that its settled shape is known (lib/cloth/)
import sys, time, math, json, os, tempfile
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path[:0] = [str(HERE), str(HERE.parent)]
import bpy, kit, pieces as P, cloth
from kit import LIB

S = dict(side=True); JEANS = dict(w=0.34, d=0.290, high=0.052, parts=3, roll=False, neck=0, seed=17, fabric='denim_raw', jeans=True); TEE = dict(w=0.250, d=0.310, high=0.024, neck=0.017, seed=18, fabric='jersey')
MAKE = {      # name in the library: (what, function, settings, color it is shown in)
    'hung_shirt': ('cotton shirt on a hanger', P.shirt, {}, '#b9c8da'), 'hung_shirt_side': ('the same, one of many on a rail', P.shirt, S, '#b9c8da'),
    'hung_stripe': ('striped shirt on a hanger', P.shirt, dict(fabric='shirting'), '#f0efe9'), 'hung_stripe_side': ('the same, one of many', P.shirt, dict(fabric='shirting', side=True), '#f0efe9'), 'hung_flannel': ('flannel shirt on a hanger', P.shirt, dict(fabric='flannel'), '#a32a2c'), 'hung_flannel_side': ('the same, one of many', P.shirt, dict(fabric='flannel', side=True), '#a32a2c'),
    'hung_cable': ('cable sweater on a hanger', P.sweater, dict(fabric='cable'), '#e9dfc9'), 'hung_cable_side': ('the same, one of many', P.sweater, dict(fabric='cable', side=True), '#e9dfc9'), 'hung_roll': ('turtleneck on a hanger', P.sweater, dict(neck='turtle', L=0.63), '#17181b'), 'hung_roll_side': ('the same, one of many', P.sweater, dict(neck='turtle', L=0.63, side=True), '#17181b'),
    'hung_blouse': ('silk blouse on a hanger', P.blouse, {}, '#5d6b52'), 'hung_blouse_side': ('the same, one of many', P.blouse, S, '#5d6b52'),
    'hung_knit': ('sweater on a hanger', P.sweater, {}, '#cbb79c'), 'hung_knit_side': ('the same, one of many', P.sweater, S, '#cbb79c'),
    'hung_slip': ('silk slip dress on a hanger', P.slip, {}, '#6d2a35'), 'hung_slip_side': ('the same, one of many', P.slip, S, '#6d2a35'),
    'hung_dress': ('day dress on a hanger', P.dress, {}, '#36495c'), 'hung_dress_side': ('the same, one of many', P.dress, S, '#36495c'),
    'hung_coat': ('wool coat on a hanger', P.coat, {}, '#b08a5e'), 'hung_coat_side': ('the same, one of many', P.coat, S, '#b08a5e'),
    'hung_blazer': ('blazer on a hanger', P.blazer, {}, '#36495c'), 'hung_blazer_side': ('the same, one of many', P.blazer, S, '#36495c'),
    'hung_trousers': ('trousers on a clip hanger', P.trousers, {}, '#4b563e'), 'hung_trousers_side': ('the same, one of many', P.trousers, S, '#4b563e'),
    'hung_skirt': ('satin skirt on a clip hanger', P.skirt, {}, '#93533a'), 'hung_skirt_side': ('the same, one of many', P.skirt, S, '#93533a'),
    'hung_joggers_side': ('the same, one of many', P.trousers, dict(kind='jersey', seed=16, fabric='jersey', jeans=True, side=True), '#8c8d8e'), 'hung_tee': ('T-shirt on a hanger', P.tee, {}, '#e9e4d8'), 'hung_tee_side': ('the same, one of many', P.tee, S, '#e9e4d8'),
    'hung_jeans': ('jeans on a clip hanger', P.trousers, dict(kind='denim', jeans=True, seed=12, fabric='denim_raw'), '#3d5676'), 'hung_jeans_side': ('the same, one of many', P.trousers, dict(kind='denim', jeans=True, seed=12, fabric='denim_raw', side=True), '#3d5676'),
    'hung_hoodie': ('hoodie on a hanger', P.hoodie, {}, '#8c8d8e'), 'hung_hoodie_side': ('the same, one of many', P.hoodie, S, '#8c8d8e'), 'hung_jacket': ('zipped jacket on a hanger', P.jacket, {}, '#36495c'), 'hung_jacket_side': ('the same, one of many', P.jacket, S, '#36495c'),
    'hung_trucker': ('denim jacket on a hanger', P.trucker, {}, '#3d5676'), 'hung_trucker_side': ('the same, one of many', P.trucker, S, '#3d5676'),
    'hung_puffer': ('down jacket on a hanger', P.puffer, {}, '#d0632a'), 'hung_puffer_side': ('the same, one of many', P.puffer, S, '#d0632a'), 'hung_joggers': ('sweatpants on a clip hanger', P.trousers, dict(kind='jersey', seed=16, fabric='jersey', jeans=True), '#8c8d8e'),
    'fold_cable': ('folded cable sweater', P.folded, dict(fabric='cable', high=0.064, seed=21), '#e9dfc9'), 'fold_cable_side': ('the same, one of a pile', P.folded, dict(fabric='cable', high=0.064, seed=21, side=True), '#e9dfc9'),
    'ware_scarf': ('folded wool scarf', P.folded, dict(fabric='coating', w=0.205, d=0.265, high=0.044, neck=0, seed=31), '#b08a5e'),
    'fold_knit': ('folded sweater', P.folded, {}, '#cbb79c'), 'fold_knit_side': ('the same, one of a pile', P.folded, S, '#cbb79c'),
    'fold_jeans': ('folded jeans', P.folded, JEANS, '#3d5676'), 'fold_jeans_side': ('the same, one of a pile', P.folded, dict(JEANS, side=True), '#3d5676'), 'fold_tee': ('folded T-shirt', P.folded, TEE, '#d9d7d2'), 'fold_tee_side': ('the same, one of a pile', P.folded, dict(TEE, side=True), '#d9d7d2'),
}


def one(name, pics=True):
    what, f, a, tint = MAKE[name]; a = dict(a); t = time.time(); K = kit.Kit(name, 4, 4, 3); K.front_of_test = lambda: None      # (a test picture without a front)
    if 'fabric' in a: a['cloth'] = K.mat(a.pop('fabric'), slot='tint')
    o = f(K, **a); me = o.data
    if name.startswith('hung') and (not a.get('side') or 'hoodie' in name): [m.__setitem__('room', json.dumps(dict(q, two=1))) for m, q in ((m, json.loads(m['room'])) for m in me.materials if m and 'room' in m) if q.get('slot') == 'tint']      # (one looks into its neck and its sleeves)
    side = a.get('side'); lying = not name.startswith('hung'); cloth.shade(K, o, between=0.040 if side else 0); me.calc_loop_triangles(); tris = len(me.loop_triangles); d = LIB / 'props' / name; d.mkdir(parents=True, exist_ok=True); o.name = 'prop'; o.location = (0, 0, 0)
    c = [v.co for v in me.vertices]; lo, hi = [min(p[i] for p in c) for i in range(3)], [max(p[i] for p in c) for i in range(3)]; size = [round(b - a_, 3) for a_, b in zip(lo, hi)]
    for q in list(o.keys()): del o[q]
    bpy.data.libraries.write(str(d / 'prop.blend'), {o}, fake_user=True, compress=True); (d / 'meta.json').write_text(json.dumps(dict(what=what, size=size, z=[round(lo[2], 3), round(hi[2], 3)], solid=[], tris=tris, source='own', hangs=not lying)))
    print('%s: %d triangles, %s m, %.0f s' % (name, tris, size, time.time() - t), flush=True)
    if not pics: return
    o.color = (*kit.srgb(tint), 1); z = (lo[2] + hi[2]) / 2; big = max(size); K.box('wall', -3, 1.3, -3, 3, 1.35, 2, K.paint('#d8d2c6', 0.9)); K.lamp('spot', -0.9, -1.8, 1.4, lm=1700, k=3300, deg=60, soft=0.6, r=0.06, aim=(0, 0, z)); K.lamp('panel', 1.8, -1.2, 0.7, lm=1100, k=4200, w=1.2, d=1.2, aim=(0, 0, z))
    if lying: K.box('table', -1, -1, -0.03, 1, 1, 0, K.paint('#b9a78f', 0.6))
    else: K.pipe('rail', [(0, -0.8, 0), (0, 0.8, 0)], 0.0125, K.paint('#b08a4a', 0.25, 1.0), 12, res=1)
    k = big * 1.9; K.cam('f', (0, -k * 1.25, z + 0.05), (0, 0, z), 50); K.cam('q', (k * 0.95, -k * 0.75, z + 0.2 * big), (0, 0, z), 50); K.cam('c', (0.28, -0.72, hi[2] + 0.02), (0.02, 0, hi[2] - 0.20), 45); K.cam('l', (0.32, -0.42, 0.26), (0, 0, 0.03), 45); K.cam('s', (k * 1.2, 0, z), (0, 0, z), 50)
    if side:      # among its like
        r = K.rnd
        for i in range(-6, 7):
            if i: q = bpy.data.objects.new('n', me); K.col['props'].objects.link(q); q.location = (r.uniform(-0.006, 0.006), i * 0.045 + r.uniform(-0.006, 0.006), 0); q.rotation_euler[2] = math.radians(r.uniform(-6, 6)); q.color = (*[v * r.uniform(0.6, 1.5) for v in kit.srgb(tint)], 1)
    from PIL import Image
    im = []
    for v in (('l',) if lying else ('q',) if side else ('f', 'c') if '--big' not in sys.argv else ('f', 'q', 'c')): p = os.path.join(tempfile.gettempdir(), '_g_%s_%d.png' % (name, os.getpid())); K.shot(v, p, 'night', 20 if '--big' in sys.argv else 10, ((360, 480) if '--big' in sys.argv else (270, 360)) if not lying else (480, 360)); im.append(Image.open(p).convert('RGB').copy()); os.remove(p)
    s = Image.new('RGB', (sum(i.width for i in im), im[0].height)); x = 0
    for i in im: s.paste(i, (x, 0)); x += i.width
    s.save(d / 'look.png')


# <name>_row: once more, for walls with hundreds of them: the cloth from the side with half its triangles, a folded one with just enough to be round
for n in ('hung_jeans', 'hung_trucker', 'hung_jacket', 'hung_tee', 'hung_shirt', 'hung_flannel', 'hung_hoodie', 'hung_blouse', 'hung_dress', 'hung_slip', 'hung_skirt', 'hung_knit', 'hung_cable'): MAKE[n + '_row'] = ('the same, one of hundreds', MAKE[n][1], dict(MAKE[n][2], side=2), MAKE[n][3])
def row(n):
    s = LIB / 'props' / (n + '_side')
    with bpy.data.libraries.load(str(s / 'prop.blend')) as (a, b): b.objects = list(a.objects)
    o = b.objects[0]; bpy.context.scene.collection.objects.link(o); o = cloth.thin(o, 140); o.name = 'prop'; o.data.calc_loop_triangles(); d = LIB / 'props' / (n + '_row'); d.mkdir(parents=True, exist_ok=True); m = json.loads((s / 'meta.json').read_text()); m.update(what=m['what'] + ', of hundreds', tris=len(o.data.loop_triangles))
    bpy.data.libraries.write(str(d / 'prop.blend'), {o}, fake_user=True, compress=True); (d / 'meta.json').write_text(json.dumps(m)); print('%s_row: %d triangles' % (n, m['tris']), flush=True); bpy.data.objects.remove(o)


if __name__ == '__main__':
    if '--rows' in sys.argv: [one(n, False) for n in MAKE if n.endswith('_row')]; [row(n) for n in ('fold_jeans', 'fold_tee', 'fold_knit', 'fold_cable')]; sys.exit()
    names = [m for a in sys.argv[1:] if not a.startswith('--') for m in (a, a + '_side') if m in MAKE]      # (the one for the rail, seen from the side, is made of the same settled cloth)
    for n in names:
        try: one(n, '--quick' not in sys.argv)
        except Exception as e: import traceback; print(n, 'FAILED', e); traceback.print_exc()
