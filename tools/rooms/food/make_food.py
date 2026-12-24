# make_food.py <dish> [view] [save] [draft] [hi] [lo] [both] [stage=_b,...] [res=720x540] [dist=0.45] [down=40] [side=0] [aim=x,y,z]      cooks dishes/<dish>.py and bakes it. view: pictures of all stages by our own painter (t/work/view_<dish>.png); save: writes it into the library; pack: and into the game's folder (make_food.py pack <dish> ...: only that, from the library); draft: half the dots, half the rays; hi, lo, both: photographs by Cycles of the full thing, the light one, side by side (slow)
import sys, shutil, importlib.util
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); from grill import *

def cook(name):      # dishes/<name>.py has a make(); small things live together in one file, each as a function of its own name
    f = HERE / 'dishes' / f'{name}.py'; what = 'make'
    if not f.exists(): f = next(q for q in sorted((HERE / 'dishes').glob('*.py')) if f'def {name}(' in q.read_text(encoding='utf-8')); what = name
    s = importlib.util.spec_from_file_location('dish_' + f.stem, f); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return getattr(m, what)()

def pack_it(names):      # what the library has of these dishes, all stages and colors, goes into the game's folder
    sys.path.insert(0, str(HERE.parent)); import pack; L = [d.name for d in sorted((pack.kit.LIB / 'props').iterdir()) if (d / 'prop.blend').exists() and any(d.name == p + n or d.name.startswith(p + n + '_') for n in names for p in ('', 'food_'))]; say('packed:', ', '.join(pack.bring(['prop_' + n for n in L])))

TMP = HERE.parent.parent.parent.parent / 't' / 'work' / 'pics'      # pictures of what is being tried out
if __name__ == '__main__':
    if sys.argv[1] == 'pack': pack_it(sys.argv[2:]); sys.exit()
    name, a = sys.argv[1], sys.argv[2:]; o = dict(q.split('=', 1) for q in a if '=' in q); D = cook(name); say(name, 'built:', sum(len(q.data.polygons) for q in D.C['hi'].objects), 'faces in full,', {s: sum(tris(q['S'][1]) for q in D.L if s in q['stages']) for s in D.stages}, 'light')
    if name not in HEROES and 'full' not in a: D.size = min(D.size, 768)      # (what is ordered most has 1024 dots for all its stages, the others 768)
    if 'draft' in a: D.draft = 1; D.size //= 2; o.setdefault('rays', 6)      # (half the dots, half the rays: to see whether it is right)
    st = [s if s else '' for s in o['stage'].split(',')] if 'stage' in o else [s for s in ('', '_b', '_c', '_bite') if s in D.stages]; kw = dict(spp=int(o.get('spp', 16)), res=tuple(int(v) for v in o.get('res', '600x450').split('x')), dist=float(o.get('dist', 0.45)), down=float(o.get('down', 40)), side=float(o.get('side', 0)), light=o.get('light', 'table'), expo=float(o.get('expo', 0)))
    if 'aim' in o: kw['aim'] = tuple(float(v) for v in o['aim'].split(','))
    if 'lens' in o: kw['lens'] = float(o['lens'])
    if 'hi' in a: [D.look(s, 'hi', **kw) for s in st]
    if any(q in a for q in ('lo', 'save', 'both', 'view')): bake(D, int(o.get('rays', 12)), only=None if 'save' in a else st, where=TMP / name)
    if 'save' in a:
        [D.save(s) for s in D.stages if s != '_x']; [shutil.copyfile(q, LIB / 'props' / D.base / q.name) for q in (TMP / name).glob('food_*.png') if D.L]      # (the pictures only once all shapes are through: the two belong together)
        for n, c in getattr(D, 'colors', {}).items():      # (the same in other colors)
            for m in D.mats.values(): q = json.loads(m['room']); q.update(tint=c) if 'tint' in q else None; m['room'] = json.dumps(q)
            D.save('', full=f'{name}_{n}')
    if 'view' in a:      # quick pictures by our own painter, all stages in one
        t = time.time(); k = {**{z: v for z, v in kw.items() if z not in ('spp',)}, 'over': float(o.get('over', 1.0 if 'save' in a else 1.3))}; r = []
        for s in st:
            r.append(paint_it(D, s, **({**k, 'dist': k['dist'] * 0.55, 'aim': (0, 0, 0), 'down': 25} if s == '_bite' else k)))
            if 'save' in a: save8(r[-1], LIB / 'props' / (D.names.get(s) or 'food_' + D.name + s) / 'look.png')
        w = 2 if len(r) > 1 else 1; r += [r[-1] * 0] * (-len(r) % w); g = np.concatenate([np.concatenate(r[i:i + w], 1) for i in range(0, len(r), w)][::-1], 0); save8(g, HERE.parent.parent.parent.parent / 't' / 'work' / f'view_{name}.png'); say('view_%s.png, %.0f s' % (name, time.time() - t))
    if 'lo' in a: [D.look(s, 'lo', **kw) for s in st]
    if 'both' in a: [D.look(s, 'both', **kw) for s in st]
    if 'pack' in a: pack_it(sorted({(D.names.get(s) or 'food_' + D.name) for s in D.stages if s != '_x'}))
    import resource; say('%d MB at most' % (resource.getrusage(resource.RUSAGE_SELF).ru_maxrss // 1024))
