# things.py [names]: what only the homes want of the models that come from outside (props/take.py): old furniture for the room by the lake, and so on. Names of makers are taken off.
import math, os, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path[:0] = [os.environ.get('PLIB', str(HERE.parent / 'props')), str(HERE.parent), str(HERE)]
from take import *

def rub(*spots, sharp=None):      # paints over what is written on the pictures of a thing (names, labels): (which picture, x0, y0, x1, y1), shares of its width and height from the upper left, filled with the color round about
    def fix(p, o):
        for k, x0, y0, x1, y1 in spots:
            for what in ('color', 'normal', 'rough'):
                f = next((LIB / 'props' / p.name).glob('%s_%s.*' % (k, what)), None)
                if not f: continue
                im = Image.open(f).convert('RGBA' if f.suffix == '.png' and what == 'color' else 'RGB' if what != 'rough' else 'L'); a = np.asarray(im).copy(); h, w = a.shape[:2]; X0, Y0, X1, Y1 = int(x0 * w), int(y0 * h), int(np.ceil(x1 * w)), int(np.ceil(y1 * h)); rim = np.concatenate([a[Y0 - 1:Y0, X0:X1].reshape(-1, *a.shape[2:]), a[Y1:Y1 + 1, X0:X1].reshape(-1, *a.shape[2:]), a[Y0:Y1, X0 - 1:X0].reshape(-1, *a.shape[2:]), a[Y0:Y1, X1:X1 + 1].reshape(-1, *a.shape[2:])]); a[Y0:Y1, X0:X1] = np.median(rim, 0).astype('u1'); Image.fromarray(a).save(f, **({} if f.suffix == '.png' else dict(quality=93)))
        for i in bpy.data.images:
            if i.filepath: i.reload()
        if sharp: p.smooth(o, sharp)
    return fix


screen = lambda w, h: (lambda p: p.slot('screen', w, h, rough=0.08, glow=1))
def shown(*first):      # the picture of a slot lies flat over the whole of its glass, as seen from in front (after whatever else there is to mend)
    def fix(p, o):
        for f in first: f(p, o)
        me = o.data; on = [i for i, m in enumerate(me.materials) if m and '"pic"' in m.get('room', '')]; F = [f for f in me.polygons if f.material_index in on]
        if not F: print('  (no slot on it)'); return
        P = [me.vertices[v].co for f in F for v in f.vertices]; x0, x1, z0, z1 = min(q.x for q in P), max(q.x for q in P), min(q.z for q in P), max(q.z for q in P); uv = me.uv_layers.active.data
        for f in F:
            for l in f.loop_indices: q = me.vertices[me.loops[l].vertex_index].co; uv[l].uv = ((q.x - x0) / (x1 - x0), (q.z - z0) / (z1 - z0))
    return fix
def lying(p, o):      # modeled standing on its end: laid down on its flat side, its length along y
    from mathutils import Matrix; me = o.data; me.transform(Matrix.Rotation(-math.pi / 2, 4, 'X')); V = [v.co for v in me.vertices]; w, h = max(q.x for q in V) - min(q.x for q in V), max(q.z for q in V) - min(q.z for q in V)
    if h > w: me.transform(Matrix.Rotation(math.pi / 2, 4, 'Y')); V = [v.co for v in me.vertices]
    me.transform(Matrix.Translation((-(max(q.x for q in V) + min(q.x for q in V)) / 2, -(max(q.y for q in V) + min(q.y for q in V)) / 2, -min(q.z for q in V))))


THINGS = {
    # the old lady's furniture
    'armchair_old': lambda: take('armchair_old', 'ph:ArmChair_01', 'tub chair of an old lady, carved wood and gray velvet', tris=4200, pic=512, seat=(0, -0.04, 0.44), solid=[[-0.40, -0.36, 0.40, 0.36, 0.9]]),
    'chair_old': lambda: take('chair_old', 'ph:GreenChair_01', 'carved chair with arms, worn green velvet', tris=3400, pic=512, seat=(0, -0.05, 0.46)),
    'nightstand_old': lambda: take('nightstand_old', 'ph:ClassicNightstand_01', 'dark carved nightstand, open in front', tris=2000, pic=512),
    'dresser_old': lambda: take('dresser_old', 'ph:vintage_wooden_drawer_01', 'oak chest with six drawers, some of them half open', tris=3600, pic=512, height=0.62),
    'cabinet_worn': lambda: take('cabinet_worn', 'ph:WoodenTable_03', 'worn cabinet of wood and steel, a door and four drawers', tris=1700, pic=384, npic=192, height=0.80, sharp=35),
    'stove_old': lambda: take('stove_old', 'ph:electric_stove', 'small electric stove, white enamel', tris=5200, pic=512, fix=rub(('a', 0.663, 0.966, 0.672, 0.989), sharp=32)),
    'tv_old': lambda: take('tv_old', 'ph:Television_01', 'television with a tube, wood grain', tris=1918, pic=512, fix=shown(rub(('a', 0.372, 0.692, 0.464, 0.714), ('a', 0.503, 0.735, 0.519, 0.830), ('a', 0.831, 0.045, 0.862, 0.118), sharp=32)), skin={'*': 'own', 3: screen(0.383, 0.290)}, at='table'),
    # for the penthouse
    'chair_swivel': lambda: take('chair_swivel', 'ph:mid_century_lounge_chair', 'worn leather lounge chair, a wooden shell on a steel star', tris=3600, pic=384, npic=192, seat=(0, -0.05, 0.42)),
    'cabinet_slats': lambda: take('cabinet_slats', 'ph:modern_wooden_cabinet', 'long low cabinet with slatted doors', tris=2800, pic=384, npic=192),
    'binoculars': lambda: take('binoculars', 'ph:binoculars', 'binoculars with their strap', tris=1400, pic=256, npic=128, at='table'),
    'chess_set': lambda: take('chess_set', 'ph:chess_set', 'chess board with its men, a game under way', tris=3400, pic=384, npic=192, at='table'),
    'gamepad': lambda: take('gamepad', 'ph:gamepad', 'gamepad', tris=1100, pic=256, npic=128, at='table'),
    'horse_statue': lambda: take('horse_statue', 'ph:horse_statue_01', 'horse of dark bronze', tris=2200, pic=256, npic=128, at='table'),
    # for the bench in the loft
    'wrench': lambda: take('wrench', 'ph:adjustable_wrench', 'adjustable wrench', tris=500, pic=256, npic=128, at='table', fix=lying),
    'wrench_b': lambda: take('wrench_b', 'ph:combination_wrench', 'combination wrench', tris=400, pic=256, npic=128, at='table'),
    'hammer': lambda: take('hammer', 'ph:cross_pein_hammer', 'hammer', tris=450, pic=256, npic=128, at='table', fix=lying),
    'pliers': lambda: take('pliers', 'ph:pliers', 'pliers', tris=500, pic=256, npic=128, at='table', fix=lying),
    'screwdriver': lambda: take('screwdriver', 'ph:flathead_screwdriver', 'screwdriver', tris=400, pic=256, npic=128, at='table', fix=lying),
    'vise': lambda: take('vise', 'ph:bench_vice_01', 'bench vise', tris=1800, pic=256, npic=128, at='table'),
    'toolbox': lambda: take('toolbox', 'ph:metal_toolbox', 'metal toolbox', tris=1300, pic=384, npic=192),
    'tool_cart': lambda: take('tool_cart', 'ph:tool_cart', 'tool cart on wheels', tris=2800, pic=384, npic=192),
    'boombox': lambda: take('boombox', 'ph:boombox', 'boombox', tris=2000, pic=384, npic=192, at='table', fix=rub(('a', 0.535, 0.370, 0.665, 0.502), ('a', 0.715, 0.492, 0.838, 0.625), ('a', 0.695, 0.750, 0.828, 0.875))),
}
if __name__ == '__main__':
    for n in sys.argv[1:] or list(THINGS): THINGS[n]()
