# contact.py [name ...]: gives the ring of shade (oven.py, contact) to the dishes in the library that have none yet; to those named anew. The last step before they are packed
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); from oven import *

def main(names):
    n = 0
    for d in sorted((LIB / 'props').iterdir()):
        f = d / 'prop.blend'
        if not f.exists() or not d.name.startswith('food_') or d.name.endswith('_bite') or d.name.startswith('food_cone') or names and not any(d.name in ('food_' + a, 'food_' + a + '_b', 'food_' + a + '_c') for a in names): continue
        bpy.ops.wm.read_factory_settings(use_empty=True)
        with bpy.data.libraries.load(str(f)) as (src, dst): dst.objects = [q for q in src.objects if q == 'prop']
        o = dst.objects[0]
        if not o or not names and any('contact' in json.loads(m.get('room', '{}')) for m in o.data.materials): continue
        bpy.context.scene.collection.objects.link(o); k = len(o.data.polygons); shaded(o); g = f.with_name('prop.new'); bpy.data.libraries.write(str(g), {o}, compress=True); os.replace(g, f); M = json.loads((d / 'meta.json').read_text()); M['lm'] = 0; (d / 'meta.json').write_text(json.dumps(M)); n += 1; print(d.name, k, '+', len(o.data.polygons) - k, 'faces', flush=True)      # (lm 0: its light comes from six sides, however wide the ring makes it)
    print(n, 'things got their shade')
if __name__ == '__main__': main(sys.argv[1:])
