# peek.py name ...: draws up things of the library, whoever made them, so that preview.py and inout.py can look at them; and says what they are made of
from plib import *
def one(n):
    p = P('_p'); d = LIB / 'props' / n; M = json.loads((d / 'meta.json').read_text()); p.name = n
    with bpy.data.libraries.load(str(d / 'prop.blend')) as (src, dst): dst.objects = [q for q in src.objects if q == 'prop']
    o = dst.objects[0]; p.col['shell'].objects.link(o); bpy.context.view_layer.update(); M.setdefault('at', 'floor'); o.data.calc_loop_triangles(); p.draft(o, M); v = np.array([q.co[:] for q in o.data.vertices])
    print(n, v.min(0).round(3), v.max(0).round(3), len(o.data.loop_triangles)); [print('   ', i, m.name, m.get('room', '')[:150], sum(f.material_index == i for f in o.data.polygons)) for i, m in enumerate(o.data.materials)]
class All(dict):
    def __contains__(s, n): return True
    def __getitem__(s, n): return one
L = All()
if __name__ == '__main__': [one(n) for n in sys.argv[1:]]
