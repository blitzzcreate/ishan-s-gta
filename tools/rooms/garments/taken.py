# Things to wear that come out of the game itself (page.js: TAKE), made into props: the shoes on the shelves, bags, hats, and whole outfits on mannequins are the very ones that can be bought.
# load(file) -> the pieces, each as Blender has them: x to the wearer's left as one looks at them from the front (the figure looks to -y), z up, soles at 0.
import bpy, bmesh, json, math, io, base64
import numpy as np
from mathutils import Vector
from PIL import Image
from cloth import solid
KIND = ['skin', 'cloth', 'knit', 'denim', 'leather', 'shiny', 'hair', 'rubber', 'plastic', 'metal', 'eye', 'lens', 'rib', 'fleece', 'wool', 'nylon', 'canvas', 'suede']
ROUGH = dict(skin=0.5, cloth=0.88, knit=0.94, denim=0.86, leather=0.44, shiny=0.28, rubber=0.62, plastic=0.32, metal=0.28, lens=0.08, rib=0.94, fleece=0.97, wool=0.95, nylon=0.5, canvas=0.88, suede=0.95)
LIBS = dict(knit='knit', rib='rib', denim='denim_raw', leather='leather', suede='leather_worn', nylon='nylon', canvas='canvas', fleece='terry', wool='coating', cloth='cotton')      # which surface of the library stands for each kind of cloth (by relief only, when the thing has its own colors)


class Taken:
    def __init__(T, path):
        d = json.loads(open(path, encoding='utf-8').read()); T.sheet, T.sole = d['sheet'], d['sole']; pic = lambda s: Image.open(io.BytesIO(base64.b64decode(s.split(',')[1]))); T.color = pic(d['color']).convert('RGBA'); T.relief = pic(d['relief']).convert('RGB').transpose(Image.FLIP_TOP_BOTTOM); T.pieces = {}
        for q in d['pieces']:
            n = len(q['p']) // 3; a = dict(layer=q['layer'], p=np.array(q['p'], float).reshape(n, 3) / 1e5, n=np.array(q['n'], float).reshape(n, 3) / 1e3, ix=np.array(q['ix'], int).reshape(-1, 3)); a['p'] = np.stack([-a['p'][:, 0], -a['p'][:, 2], a['p'][:, 1] + T.sole], 1); a['n'] = np.stack([-a['n'][:, 0], -a['n'][:, 2], a['n'][:, 1]], 1)      # (the figure's right side is at +x and it is drawn mirrored; seen from the front that is the left of the picture)
            a['c'] = np.array(q['c'], float).reshape(n, 4) / 1e4 if q['c'] else np.ones((n, 4)); k = np.array(q['k'], float).reshape(n, 4) if q['k'] else np.zeros((n, 4)); a['kind'] = np.floor(k[:, 0] + 0.01).astype(int); a['on'] = k[:, 1] > 0.5; a['uv'] = k[:, 2:] / 1e5; T.pieces.setdefault(q['id'], []).append(a)


def lin2hex(c): f = lambda v: 12.92 * v if v <= 0.0031308 else 1.055 * v ** (1 / 2.4) - 0.055; return '#' + ''.join('%02x' % max(0, min(255, round(f(max(0.0, float(v))) * 255))) for v in c[:3])


def near(c, main):      # is it `main`, only lighter or darker? -> how much of it, else None
    if main is None: return None
    a, m = np.array(c[:3], float), np.array(main[:3], float); k = float(a @ m / (m @ m)); return min(1.0, k) if k > 0.03 and np.linalg.norm(a - k * m) < 0.14 * np.linalg.norm(a) else None


def build(K, T, ids, name, main=None, size=512, fit=1.0, flat=False, keep=None, plain=False):      # one object of these pieces. main: the color (linear) that every copy may have its own instead of: those parts are white and take the tint. What is painted on the sheet comes along as a picture of its own
    V, N, F, uv, mi, tone, mats = [], [], [], [], [], [], []; at = 0; islands = []; key = {}
    def slot(m, k):
        if k not in key: key[k] = len(mats); mats.append(m)
        return key[k]
    for id in ids:
        for a in T.pieces.get(id, []):
            if a['layer'] not in ('solid', 'clear'): continue
            tri = a['ix']
            if keep is not None: ok = np.array([keep(p) for p in a['p']]); tri = tri[ok[tri].all(1)]
            if not len(tri): continue
            e1, e2 = a['p'][tri[:, 1]] - a['p'][tri[:, 0]], a['p'][tri[:, 2]] - a['p'][tri[:, 0]]; turned = (np.cross(e1, e2) * a['n'][tri].sum(1)).sum(1) < 0; tri = np.where(turned[:, None], tri[:, ::-1], tri)
            for t in tri:
                kd = KIND[min(len(KIND) - 1, a['kind'][t[0]])]; on = a['on'][t].all(); c = a['c'][t].mean(0)
                if on: k = ('pic', kd); m = slot(None, k)
                else:
                    part = near(c, main); tinted = part is not None; h = lin2hex([round(part * 12) / 12] * 3) if tinted else lin2hex(c); k = (kd, h if tinted else tuple(round(float(v) * 24) for v in c[:3]), tinted)
                    if k not in key: lib = LIBS.get(kd); s = dict(slot='tint') if tinted else {}; m = K.mat(lib, tint=h, plain=1, rough=1.0, **s) if lib and not flat else K.paint(h, ROUGH.get(kd, 0.6), 1.0 if kd == 'metal' else 0.0, **s); slot(m, k)
                    m = key[k]
                F.append(tuple(int(i) + at for i in t)); mi.append(m)
            V += list(a['p']); N += list(a['n']); uv += [(u, v) for u, v in a['uv']]; tone += [min(1.0, float(s)) for s in a['c'][:, 3]]; islands += [bool(b) for b in a['on']]; at += len(a['p'])
    # only what is used
    used = sorted({i for f in F for i in f}); new = {o: i for i, o in enumerate(used)}; F = [tuple(new[i] for i in f) for f in F]; V, N, uv, tone, islands = [[q[i] for i in used] for q in (V, N, uv, tone, islands)]
    pics = None
    if any(islands):
        uv, pics, other = repack(T, F, mi, uv, islands, key, size, main, plain); kinds = {i: k[1] for k, i in key.items() if k[0] == 'pic'}; MASK[name] = other
        for kd in set(kinds.values()): slot(None, ('pic', kd, True)); slot(None, ('pic', kd, False))
        for j, k in enumerate(mi):      # (what is painted in another color is cut out later: cut)
            if k in kinds: mi[j] = slot(None, ('pic', kinds[k], main is not None))
    for k, i in key.items():
        if k[0] == 'pic': mats[i] = own(K, name, pics, k[1], k[2] if len(k) > 2 else False)
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in V], [], F); u = me.uv_layers.new(name='uv')
    for p in me.polygons:
        p.material_index = mi[p.index]
        for li in p.loop_indices: u.data[li].uv = uv[me.loops[li].vertex_index]
    [me.materials.append(m) for m in mats]; me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); me.normals_split_custom_set_from_vertices([Vector(n).normalized() for n in N]); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    if min(tone) < 0.98: it = iter(tone); K.tone(o, lambda x, y, z: next(it))
    return o


MASK = {}      # for each thing: which dots of its picture have a color of their own


def cut(o, name):      # two colors on one sheet meet along a clean line: the triangles that lie across it are cut there, and each side gets its material (with the tint of the copy, or as it is painted)
    me = o.data; info = [json.loads(m.get('room') or '{}') if m else {} for m in me.materials]; pair = {i: j for i, p in enumerate(info) for j, q in enumerate(info) if i != j and p.get('own') == q.get('own') == name and p.get('rough') == q.get('rough') and (p.get('slot') == 'tint') != (q.get('slot') == 'tint')}
    if name not in MASK or not pair: return o
    other = MASK[name]; S = other.shape[0]; at = lambda u: bool(other[min(S - 1, max(0, int((1 - u[1]) * S))), min(S - 1, max(0, int(u[0] * S)))]); mix = lambda a, b, t: (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
    bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table(); nl = bm.verts.layers.float_vector.new('n0'); uv = bm.loops.layers.uv.active; cn = me.corner_normals; sums = {}
    for l in me.loops: sums[l.vertex_index] = sums.get(l.vertex_index, Vector()) + cn[l.index].vector
    for v in bm.verts: v[nl] = sums.get(v.index, v.normal).normalized()
    for _ in range(3):      # (what is narrower than a triangle first gets smaller ones)
        E = set()
        for f in bm.faces:
            if f.material_index not in pair: continue
            a, b, c = [tuple(l[uv].uv) for l in f.loops][:3]; s = at(a); often = False; seen = 0
            for p, q in ((a, b), (b, c), (c, a)): w = [at(mix(p, q, k / 8)) for k in range(9)]; n = sum(1 for x, y in zip(w, w[1:]) if x != y); often |= n > 1; seen += n
            if often or seen == 0 and any(at(mix(mix(a, b, 0.5), c, k)) != s for k in (0.2, 0.34, 0.6)): E.update(f.edges)
        if not E: break
        bmesh.ops.subdivide_edges(bm, edges=list(E), cuts=1, use_grid_fill=True); bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
    X, new = {}, set()
    for f in bm.faces:
        if f.material_index not in pair: continue
        for l in f.loops:
            a, b = tuple(l[uv].uv), tuple(l.link_loop_next[uv].uv)
            if l.edge in X or at(a) == at(b): continue
            lo = 0.0; s = at(a); hi = next((k / 24 for k in range(1, 25) if at(mix(a, b, k / 24)) != s), 1.0); lo = hi - 1 / 24
            for _ in range(5): m = (lo + hi) / 2; lo, hi = (m, hi) if at(mix(a, b, m)) == s else (lo, m)
            X[l.edge] = (l.vert, (lo + hi) / 2)
    for e, (v, t) in X.items(): new.add(bmesh.utils.edge_split(e, v, min(0.97, max(0.03, t)))[1])
    for f in list(bm.faces):
        q = [v for v in f.verts if v in new]
        if len(q) == 2 and not any({q[0], q[1]} == set(e.verts) for e in f.edges): bmesh.utils.face_split(f, q[0], q[1])
    for f in bm.faces:
        if f.material_index in pair:
            L = [l[uv].uv for l in f.loops]; s = at((sum(u[0] for u in L) / len(L), sum(u[1] for u in L) / len(L)))
            if s == (info[f.material_index].get('slot') == 'tint'): f.material_index = pair[f.material_index]
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3]); N = [Vector(v[nl]).normalized() for v in bm.verts]; bm.verts.layers.float_vector.remove(nl); bm.to_mesh(me); bm.free(); me.normals_split_custom_set_from_vertices(N); return o


def filled(k, w):      # the cloth goes on where something was printed: what lies round it is drawn in from its edges, wider and wider
    a, b = [np.fft.fftfreq(n) for n in w.shape[:2]]; soft = lambda v, r: np.fft.ifft2(np.fft.fft2(v) * np.exp(-2 * (math.pi * r) ** 2 * (a[:, None] ** 2 + b[None] ** 2))).real; keep = (soft((w[..., 0] > 0.02).astype(float), 1.5) < 0.02).astype(float); out, have = k[..., 0] * keep, keep
    for r in (2, 5, 12, 30, 70): s = soft(have, r); q = soft(out * have, r) / np.maximum(s, 1e-5); out = np.where((have < 0.5) & (s > 0.02), q, out); have = np.where(s > 0.02, 1.0, have)
    return out[..., None]


def repack(T, F, mi, uv, on, key, size, main, plain=False):      # the patches of the sheet that this thing uses, laid side by side on a small picture. What is painted in `main` becomes white (only its light and dark stay), for the tint; also gives back which dots have another color
    par = list(range(len(uv)))
    def root(i):
        while par[i] != i: par[i] = par[par[i]]; i = par[i]
        return i
    for f in F:
        if all(on[i] for i in f): par[root(f[0])] = root(f[1]); par[root(f[1])] = root(f[2])
    G = {}
    for i in range(len(uv)):
        if on[i]: G.setdefault(root(i), []).append(i)
    W, H = T.color.size; R = []      # the patches that lie on one another are one
    for g in G.values(): q = np.array([uv[i] for i in g]); R.append([q[:, 0].min() * W - 3, (1 - q[:, 1].max()) * H - 3, q[:, 0].max() * W + 3, (1 - q[:, 1].min()) * H + 3, g])
    again = True
    while again:
        again = False
        for a in range(len(R)):
            for b in range(a + 1, len(R)):
                p, q = R[a], R[b]
                if p[0] < q[2] and q[0] < p[2] and p[1] < q[3] and q[1] < p[3]: R[a] = [min(p[0], q[0]), min(p[1], q[1]), max(p[2], q[2]), max(p[3], q[3]), p[4] + q[4]]; R.pop(b); again = True; break
            if again: break
    R.sort(key=lambda r: r[1] - r[3]); s = 1.0
    while True:      # rows of them, smaller until they fit
        x = y = row = 0; put = []; ok = True
        for r in R:
            w, h = (r[2] - r[0]) * s + 4, (r[3] - r[1]) * s + 4
            if x + w > size: x = 0; y += row; row = 0
            if w > size or y + h > size: ok = False; break
            put.append((x, y)); x += w; row = max(row, h)
        if ok: break
        s *= 0.94
    col, rel = Image.new('RGB', (size, size), '#808080'), Image.new('RGB', (size, size), '#808080'); base = Image.new('RGBA', T.color.size, '#ffffff'); full = Image.alpha_composite(base, T.color).convert('RGB'); rf = T.relief.resize(T.color.size, Image.BILINEAR)
    for r, (x, y) in zip(R, put):
        box = [int(math.floor(r[0])), int(math.floor(r[1])), int(math.ceil(r[2])), int(math.ceil(r[3]))]; to = (max(1, round((box[2] - box[0]) * s)), max(1, round((box[3] - box[1]) * s)))
        for src, dst in ((full, col), (rf, rel)): dst.paste(src.crop(box).resize(to, Image.LANCZOS), (int(x) + 1, int(y) + 1))
        for i in r[4]: u, v = uv[i]; uv[i] = ((int(x) + 1 + (u * W - box[0]) * s) / size, 1 - (int(y) + 1 + ((1 - v) * H - box[1]) * s) / size)
    q = np.asarray(rel, float) / 255; g = (q[..., :2] - 0.50196) * 2.4; n = np.stack([-g[..., 0], -g[..., 1], np.ones(g.shape[:2])], 2); n /= np.linalg.norm(n, axis=2, keepdims=True); light = np.clip(q[..., 2:3] * 2, 0, 1.25); c = np.asarray(col, float) / 255; c = np.clip(c * np.sqrt(light), 0, 1)
    other = np.ones(c.shape[:2], bool)
    if main is not None:
        lit, m = np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4), np.array(main[:3], float); k = lit @ m / (m @ m); off = np.linalg.norm(lit - k[..., None] * m, axis=2) / (np.linalg.norm(lit, axis=2) + 0.012); w = np.clip((off - 0.16) / 0.22, 0, 1); w = (w * w * (3 - 2 * w))[..., None]; k = np.clip(k / max(1.0, float(np.percentile(k[w[..., 0] < 0.5], 97)) if (w < 0.5).any() else 1.0), 0, 1); k = np.where(k <= 0.0031308, 12.92 * k, 1.055 * k ** (1 / 2.4) - 0.055)[..., None]; c = np.repeat(filled(k, w), 3, 2) if plain else k * (1 - w) + c * w; other = w[..., 0] > (2 if plain else 0.5)      # (plain: whatever is printed on it is left out)
    return uv, (Image.fromarray((c * 255).round().astype('uint8')), Image.fromarray(((n * 0.5 + 0.5) * 255).round().astype('uint8'))), other


def own(K, name, pics, kind, tinted):      # a material with pictures of its own, saved beside the prop as the packer finds them: <set>_color, <set>_normal (a name of its own for each prop: Blender takes things of one name for one thing)
    from kit import LIB
    sett = name; d = LIB / 'props' / name; d.mkdir(parents=True, exist_ok=True); [q.unlink() for q in d.glob('cloth_*.png')]; pics[0].save(d / f'{sett}_color.png'); pics[1].save(d / f'{sett}_normal.png'); m = bpy.data.materials.new(sett + '_' + kind + ('' if tinted else '_as_is')); m.use_nodes = True; n, L = m.node_tree.nodes, m.node_tree.links; b = n['Principled BSDF']; rough = ROUGH.get(kind, 0.8); b.inputs['Roughness'].default_value = rough
    for k, data in (('color', False), ('normal', True)):
        t = n.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(str(d / f'{sett}_{k}.png'), check_existing=True); t.image.colorspace_settings.name = 'Non-Color' if data else 'sRGB'
        if data: q = n.new('ShaderNodeNormalMap'); L.new(t.outputs[0], q.inputs['Color']); L.new(q.outputs[0], b.inputs['Normal'])
        else: L.new(t.outputs[0], b.inputs['Base Color'])
    m['room'] = json.dumps(dict(own=sett, tint='#ffffff', metal=0, rough=rough, alpha=0, two=0, slot='tint' if tinted else None))
    return K.dye(m, 'tint' if tinted else None)      # (in Blender as well)
