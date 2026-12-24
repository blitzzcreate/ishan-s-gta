# looks.py [name ...]: takes the studio pictures (look.png) of things that have none, or one older than the thing itself
from plib import *
def todo(): return [d.name for d in sorted((LIB / 'props').iterdir()) if (d / 'prop.blend').exists() and (d / 'meta.json').exists() and d.name[0] != '_' and (not (d / 'look.png').exists() or (d / 'look.png').stat().st_mtime < (d / 'prop.blend').stat().st_mtime - 60)]
class All(dict):
    def __contains__(s, n): return True
    def __getitem__(s, n): return one
def one(n):
    p = P('_look'); d = LIB / 'props' / n; M = json.loads((d / 'meta.json').read_text())
    with bpy.data.libraries.load(str(d / 'prop.blend')) as (src, dst): dst.objects = [q for q in src.objects if q == 'prop']
    o = dst.objects[0]; p.col['shell'].objects.link(o); bpy.context.view_layer.update(); with_ = M.get('on')
    if with_:      # shown on the chair it was made for
        with bpy.data.libraries.load(str(LIB / 'props' / with_ / 'prop.blend')) as (src, dst): dst.objects = [q for q in src.objects if q == 'prop']
        p.col['shell'].objects.link(dst.objects[0]); a, b = o.data.copy(), o; q = dst.objects[0].copy(); q.data = q.data.copy(); p.col['shell'].objects.link(q); bpy.data.objects.remove(dst.objects[0]); o = p.join([o, q], 'both')
    p.look(o, d / 'look.png', M.get('at', 'floor'), M.get('view')); print('%-20s look' % n)
L = All((n, one) for n in todo())
if __name__ == '__main__': [one(n) for n in sys.argv[1:] or todo()]
