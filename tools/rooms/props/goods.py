# goods.py [name ...]: the things for the stores of the mall, shaped in goods.js, made into things of the library (all of them, or those named). Node works out their corners, Blender puts on the surfaces.
#   NOLOOK=1 python tools/rooms/props/goods.py shoe_box trolley_case
import sys, json, subprocess, io, struct, zlib
from pathlib import Path
from plib import P, HERE, bpy
import numpy as np
from PIL import Image
import fittings
ASK = [a for a in sys.argv[1:] if a[0] != '-']; TMP = Path(__import__('tempfile').mkdtemp()) / 'goods.json'
subprocess.run(['node', str(HERE / 'goods.js'), '--dump', str(TMP), *ASK], check=True); J = json.loads(TMP.read_text())


def fir():      # the twig of fir from the leaves of the streets (pic_green.bin): what is cut out keeps its color underneath
    b = (HERE.parents[2] / 'src/data/rooms/pic_green.bin').read_bytes(); z = struct.unpack('<I', b[4:8])[0]; r = zlib.decompress(b[8:8 + z], -15); G = json.loads(r[4:4 + struct.unpack('<I', r[:4])[0]]); q = G['pics'][0]; a = np.asarray(Image.open(io.BytesIO(b[8 + z + q[1]:8 + z + q[1] + q[2]])).convert('RGBA'))
    h, k = a.shape[0] // 5, a.shape[1] // 8; a = a[a.shape[0] - 4 * h:a.shape[0] - 2 * h, 2 * k:4 * k][::-1].copy(); m = a[..., 3] > 128; a[~m, :3] = a[m][:, :3].mean(0); return Image.fromarray(a, 'RGBA').resize((384, 384), Image.LANCZOS)


def surface(p, q):
    s, c, r = q.get('s'), q.get('c', '#ffffff'), q.get('r', 0.5)
    if q.get('sheet'): m = p.pics('fir', color=fir(), tint='#7d9870', alpha=1, two=1)
    elif q.get('glass'): m = p.glass(c)
    elif q.get('mirror'): m = fittings.silver(p)
    elif q.get('pic'): m = p.slot('screen', *q['pic'], rough=0.12, glow=q['glow'])
    elif q.get('glow'): m = p.glow(c, q['glow'], **({'slot': s} if s else {}))
    elif q.get('lib'): m = p.mat(q['lib'], tint=c, rough=r, **({'slot': s} if s else {}))
    else: m = p.paint(c, r, q.get('k', 0), slot=s)
    return p.two(m.copy()) if q.get('two') and not q.get('sheet') else m


def make(name, g):
    p = P(name); V = np.array(g['P'], 'f8').reshape(-1, 3)[:, [0, 2, 1]] * [1, -1, 1]; N = np.array(g['N'], 'f8').reshape(-1, 3)[:, [0, 2, 1]] * [1, -1, 1]; U = np.array(g['U'], 'f8').reshape(-1, 2); T = np.array(g['I']).reshape(-1, 3); M = np.array(g['M'])[T[:, 0]]
    _, first, own = np.unique(np.round(V, 5), axis=0, return_index=True, return_inverse=True); own = own.ravel(); t = own[T]; good = (t[:, 0] != t[:, 1]) & (t[:, 1] != t[:, 2]) & (t[:, 0] != t[:, 2]); good &= np.linalg.norm(np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]), axis=1) > 1e-11; T, t, M = T[good], t[good], M[good]
    me = bpy.data.meshes.new(name); me.from_pydata(V[first].tolist(), [], t.tolist()); used = sorted(set(M.tolist())); [me.materials.append(surface(p, J['mats'][i])) for i in used]; me.polygons.foreach_set('material_index', [used.index(i) for i in M.tolist()]); me.polygons.foreach_set('use_smooth', [True] * len(t)); u = me.uv_layers.new(name='uv'); u.data.foreach_set('uv', U[T.ravel()].ravel()); me.normals_split_custom_set(N[T.ravel()].tolist()); me.update()
    o = bpy.data.objects.new(name, me); p.col['shell'].objects.link(o); s = g.get('seat'); extra = dict(seat=(s[0], -s[1], s[2])) if s else {}; p.save(g['what'], solid=g['solid'] if 'solid' in g else 'box', at=g.get('at', 'floor'), **extra)


for n, g in J['things'].items(): make(n, g)
