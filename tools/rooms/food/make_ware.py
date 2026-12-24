# make_ware.py [name ...]      empty tableware for shelves, laid tables and counters: tw_cup, tw_plate ... (all of it, or only what is named) into the library, and one picture of all of it
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); from grill import *; from wares import *

WHITE, STONE, DARK = '#efece4', '#d9d3c6', '#2a2c2e'
def cup(kind, n=20, col=WHITE, handle=None, saucer=None):      # -> [(shape, surface), ...]
    def f(d):
        W = paint(col, 0.13); q = CUPS[kind]; dz = 0.0
        if saucer: S = saucer_(d, saucer, W); dz = 6.6
        c = Cup(d, kind, W, None, n=n, body=True, fine=1.9); c.body.location.z = dz * MM
        if handle: e = ear(d, 'ear', *handle, W, '', n=(14, 5)); e.location.z = dz * MM
    return f
def saucer_(d, R, W, at=(0, 0, 0), n=22): return d.ware('saucer', put_(lathe(np.array([[0, 2.6], [R * 0.36, 2.8], [R * 0.40, 0.2], [R * 0.46, 0], [R * 0.50, 2.4], [R * 0.80, 7.6], [R, 12.6], [R - 0.8, 14.0], [R * 0.80, 10.2], [R * 0.52, 6.2], [R * 0.40, 6.0], [0, 6.4]]) * MM, n), at), W, '', sharp=45)
def put_(S, at): return S[0] + np.asarray(at), S[1]
def plate(kind, col=WHITE, n=26, rough=0.13):
    def f(d):
        v = Vessel(d, kind, col, rough, stages='', n=n, weight=0.1, fine=1.8, back=True); q = v.low[0]; d.L.clear(); d.ware('top', q['S'], paint(col, rough), ''); [bpy.data.objects.remove(o) for o in list(d.C['hi'].objects)]
    return f
def tumbler(kind, n=20): return lambda d: Cup(d, kind, glass(), None, n=n, fine=1.9)
def stack(kind, k, step, col=WHITE, n=24):      # a pile: the top one whole, of the others only the rims
    def f(d):
        plate(kind, col, n)(d); q = SETS[kind]; R, z = q['inner'][-1]; t = q['t']
        for o in d.W: o.location.z = (k - 1) * step * MM
        P = [[R * 0.60, -1.0 + z * 0.35]] + [v for i in range(k - 1) for v in ([R - 9, i * step + z - 5.2], [R + t * 0.25, i * step + z - 0.6], [R - 0.6, i * step + z + 0.9], [R - 6, i * step + z - 0.8])]; d.ware('rims', lathe(np.array(P) * MM, n), d.W[0].data.materials[0], '', sharp=40)
        f0 = q['foot'][0]; d.ware('foot', lathe(np.array([[f0 - 3, 0], [f0, 0], [f0 + 2, q['foot'][1]], [R * 0.60, z * 0.35]]) * MM, n), d.W[0].data.materials[0], '', sharp=40)
    return f

ALL = dict(tw_cup=cup('latte', 20, handle=((48.4, 50), (40, 20), 25), saucer=76), tw_mug=cup('mug', 20, handle=((42.8, 78), (42.0, 24), 27)), tw_espresso=cup('espresso', 20, handle=((31.4, 44), (28, 18), 18), saucer=56), tw_teacup=cup('tea', 20, handle=((49, 46), (41, 19), 23), saucer=74), tw_yunomi=cup('yunomi', 22, '#5d6b5a'),
    tw_water=tumbler('tumbler'), tw_wine=tumbler('wine', 20), tw_wine_white=tumbler('white', 20), tw_pint=tumbler('pint', 20), tw_rocks=tumbler('rocks'), tw_tall=tumbler('tall'),
    tw_plate=plate('dinner'), tw_plate_side=plate('side'), tw_plate_dark=plate('coupe', '#44484a', rough=0.32), tw_bowl=plate('pasta'), tw_bowl_ramen=plate('ramen'), tw_bowl_rice=plate('rice'), tw_bowl_small=plate('small'), tw_plates=stack('dinner', 8, 6.4), tw_plates_side=stack('side', 8, 5.8), tw_bowls=stack('coupebowl', 5, 15.0))

if __name__ == '__main__':
    todo = sys.argv[1:] or list(ALL); r = []
    for name in todo:
        d = Dish(name, 64); ALL[name](d); d.stages = ['']; M = d.save('', full=name, sort='tableware'); d.dir_ = None; h = M['size'][2]; r.append(paint_it(d, '', dist=0.36 + 1.3 * max(M['size']), down=28, aim=(0, 0, h / 2), res=(260, 220), over=1.2))
    w = 6; r += [r[0] * 0 + 255] * (-len(r) % w); save8(np.concatenate([np.concatenate(r[i:i + w], 1) for i in range(0, len(r), w)][::-1], 0), LIB / 'sheets' / 'tableware.png' if len(todo) == len(ALL) else HERE.parent.parent.parent.parent / 't' / 'work' / 'ware.png'); say('done')
