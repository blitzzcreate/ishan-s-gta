# From the dish built in full to the light one with pictures: which pieces a stage has, the light mesh over them, its picture coordinates, the baking, the photographs to compare, and the files in the library.
from stove import *
from mathutils.bvhtree import BVHTree

def shape(name, V, F, mats=(), smooth=True, **attr):      # points and faces -> a mesh of Blender; attr: numbers (n), colors or places (n x 3) at the points
    V = np.asarray(V, np.float32); F = np.asarray(F, np.int32); tri = F[:, 2] == F[:, 3]; k = np.where(tri, 3, 4); s = np.concatenate([[0], np.cumsum(k)[:-1]]).astype(np.int32); keep = np.ones(F.shape, bool); keep[tri, 3] = False; me = bpy.data.meshes.new(name)
    me.vertices.add(len(V)); me.vertices.foreach_set('co', V.ravel()); me.loops.add(int(k.sum())); me.loops.foreach_set('vertex_index', F[keep]); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start', s)
    if smooth: me.polygons.foreach_set('use_smooth', np.ones(len(F), bool))
    me.update(calc_edges=True)
    for m in (mats if isinstance(mats, (list, tuple)) else [mats]): me.materials.append(m)
    for n, a in attr.items(): lay(me, n, a)
    return me

def lay(me, n, a):      # writes numbers on the points of a mesh
    a = np.asarray(a, np.float32)
    if a.ndim == 1: q = me.attributes.new(n, 'FLOAT', 'POINT'); q.data.foreach_set('value', a)
    else: q = me.attributes.new(n, 'FLOAT_COLOR', 'POINT'); q.data.foreach_set('color', np.concatenate([a[:, :3], np.ones((len(a), 1), np.float32)], 1).ravel())

def points(me): a = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', a); return a.reshape(-1, 3).astype(float)
def faces(me):      # as in stove: n x 4
    k = np.empty(len(me.polygons), np.int32); me.polygons.foreach_get('loop_total', k); s = np.empty(len(me.polygons), np.int32); me.polygons.foreach_get('loop_start', s); v = np.empty(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', v)
    if len(k) and k.max() > 4: raise ValueError('a face with more than four corners')
    return np.stack([v[s], v[s + 1], v[s + 2], v[s + np.minimum(3, k - 1)]], 1)

def baked(o): dg = bpy.context.evaluated_depsgraph_get(); return bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=False, depsgraph=dg)      # the mesh of a thing with its modifiers done

def melt(S, voxel, even=0, tris=None):      # (V, F) of anything closed -> one skin round it, of even squares of that size; even: how often it is smoothed; tris: then as few triangles
    me = shape('melt', *S[:2]); o = bpy.data.objects.new('melt', me); bpy.context.scene.collection.objects.link(o)
    m = o.modifiers.new('r', 'REMESH'); m.mode = 'VOXEL'; m.voxel_size = voxel; m.adaptivity = 0
    if even: q = o.modifiers.new('s', 'SMOOTH'); q.iterations = even; q.factor = 0.5
    if tris: r = o.modifiers.new('t', 'TRIANGULATE'); d = o.modifiers.new('d', 'DECIMATE'); d.show_viewport = d.show_render = False; a = baked(o); n = len(a.polygons); bpy.data.meshes.remove(a); d.show_viewport = d.show_render = True; d.ratio = min(1, tris / max(1, n))
    a = baked(o); r = points(a), faces(a); bpy.data.objects.remove(o); bpy.data.meshes.remove(me); bpy.data.meshes.remove(a); return r

def outward(V, F):      # each closed piece with its faces looking out
    V, F = np.asarray(V, float), np.asarray(F); I = islands(len(V), F)[F[:, 0]]; v = np.einsum('ij,ij->i', V[F[:, 0]] - V[F].mean((0, 1)), np.cross(V[F[:, 2]] - V[F[:, 0]], V[F[:, 3]] - V[F[:, 1]])); rim = rimof(V, F); a = np.bincount(I, np.linalg.norm(np.cross(V[F[:, 2]] - V[F[:, 0]], V[F[:, 3]] - V[F[:, 1]]), axis=1) / 2, len(V)); L = islands(len(V), F)[rim[:, 0]] if len(rim) else np.zeros(0, int); l = np.bincount(L, np.linalg.norm(V[rim[:, 0]] - V[rim[:, 1]], axis=1) if len(rim) else None, len(V)); open_ = l > 0.8 * np.sqrt(np.maximum(a, 1e-18)); bad = (np.bincount(I, v, len(V)) < 0)[I] & ~open_[I]      # (a small hole does not count)
    if bad.any(): t = F[:, 2] == F[:, 3]; G = np.where(t[:, None], F[:, [1, 0, 2, 2]], F[:, ::-1]); F = np.where(bad[:, None], G, F)
    return V, F

def tris(F): return int((F[:, 2] != F[:, 3]).sum() + len(F))

def thin(S, n):      # the same shape with as few triangles as asked for
    if n >= tris(S[1]): return S[0], S[1]
    me = shape('thin', *S[:2]); o = bpy.data.objects.new('thin', me); bpy.context.scene.collection.objects.link(o); o.modifiers.new('t', 'TRIANGULATE'); d = o.modifiers.new('d', 'DECIMATE'); d.ratio = min(1, n / tris(S[1])); a = baked(o); r = points(a), faces(a); bpy.data.objects.remove(o); bpy.data.meshes.remove(me); bpy.data.meshes.remove(a); return r


# ------------------------------------------------------------------------------------------------ the picture coordinates of a light mesh: it is cut into a few charts by where its faces look, each is laid flat
def charts(V, F, sharp=None, up=1.35, small=0.012):      # -> a chart number for each face
    n = np.cross(V[F[:, 2]] - V[F[:, 0]], V[F[:, 3]] - V[F[:, 1]]); A = np.linalg.norm(n, axis=1) / 2 + 1e-15; n = unit(n); E = {}
    for i, f in enumerate(F.tolist()):
        f = f[:3] if f[2] == f[3] else f
        for a, b in zip(f, f[1:] + f[:1]): E.setdefault((a, b) if a < b else (b, a), []).append(i)
    nb = [[] for _ in F]
    for (a, b), q in E.items():
        if len(q) == 2 and (sharp is None or n[q[0]] @ n[q[1]] > sharp): l = float(np.linalg.norm(V[a] - V[b])); nb[q[0]].append((q[1], l)); nb[q[1]].append((q[0], l))
    m = n.copy()
    for _ in range(2): m = unit(m * A[:, None] + 0.5 * np.stack([sum((m[j] * A[j] for j, _ in q), np.zeros(3)) for q in nb]))
    D = unit(np.array([[0, 0, 1], [0, 0, -1]] + [[math.cos(a), math.sin(a), 0.12] for a in np.arange(5) / 5 * TAU + math.pi * 1.5])); w = np.array([up, 1] + [1] * 5); L = np.argmax(m @ D.T * w, 1)
    for _ in range(4):      # a face goes with most of its neighbors
        P = L.copy()
        for i, q in enumerate(nb):
            if len(q) > 1:
                c = {}; [c.__setitem__(P[j], c.get(P[j], 0) + l) for j, l in q]; b = max(c, key=c.get)
                if b != P[i] and c[b] > c.get(P[i], 0) * 1.01 and n[i] @ D[b] > 0.1: L[i] = b
    def parts():
        C = np.full(len(F), -1); k = 0
        for i in range(len(F)):
            if C[i] >= 0: continue
            C[i] = k; st = [i]
            while st:
                for j, _ in nb[st.pop()]:
                    if C[j] < 0 and L[j] == L[i]: C[j] = k; st.append(j)
            k += 1
        return C, k
    tot = A.sum()
    for _ in range(40):      # little ones go to the neighbor they touch most
        C, k = parts(); S = np.bincount(C, A, k); mm = [i for i in range(k) if S[i] < small * tot]; done = 0; gone = set()
        for c in sorted(mm, key=lambda c: S[c]):
            t = {}; near = set()
            for i in np.where(C == c)[0]:
                for j, l in nb[i]:
                    if L[j] != L[i]: t[L[j]] = t.get(L[j], 0) + l * max(0.05, n[i] @ D[L[j]] + 0.4); near.add(C[j])
            if t and not (near & gone) and c not in gone: L[C == c] = max(t, key=t.get); done += 1; gone |= near | {c}
        if not done: break
    return parts()[0]

def unwrap(V, F, C=None, weight=1.0, method='ANGLE_BASED'):      # -> picture coordinates of each corner of each face (n x 4 x 2), all charts at the same scale (meters x weight), not yet packed
    if C is None: C = charts(V, F)
    me = shape('uv', V, F); o = bpy.data.objects.new('uv', me); bpy.context.scene.collection.objects.link(o); [q.select_set(False) for q in bpy.context.selected_objects]; bpy.context.view_layer.objects.active = o; o.select_set(True); me.uv_layers.new(name='uv'); E = {}
    for i, f in enumerate(F.tolist()):
        f = f[:3] if f[2] == f[3] else f
        for a, b in zip(f, f[1:] + f[:1]): E.setdefault((min(a, b), max(a, b)), []).append(C[i])
    s = [bool(len(q) != 2 or q[0] != q[1]) for q in (E.get((min(e.vertices), max(e.vertices)), [0]) for e in me.edges)]; me.edges.foreach_set('use_seam', s)
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.unwrap(method=method, margin=0.0, fill_holes=True, correct_aspect=False); bpy.ops.object.mode_set(mode='OBJECT')
    u = np.empty(len(me.loops) * 2, np.float32); me.uv_layers['uv'].data.foreach_get('uv', u); u = u.reshape(-1, 2).astype(float); k = np.where(F[:, 2] == F[:, 3], 3, 4); st = np.concatenate([[0], np.cumsum(k)[:-1]]); U = np.stack([u[st], u[st + 1], u[st + 2], u[st + k - 1]], 1); bpy.data.objects.remove(o); bpy.data.meshes.remove(me); return level(V, F, U, C, weight)

def level(V, F, U, C, weight=1.0):      # brings each chart to the size it has in space (times weight, a number or one per face)
    U = np.array(U, float); a3 = np.linalg.norm(np.cross(V[F[:, 2]] - V[F[:, 0]], V[F[:, 3]] - V[F[:, 1]]), axis=1); d1, d2 = U[:, 2] - U[:, 0], U[:, 3] - U[:, 1]; a2 = np.abs(d1[:, 0] * d2[:, 1] - d1[:, 1] * d2[:, 0]); w = np.broadcast_to(np.asarray(weight, float), (len(F),))
    for c in np.unique(C): m = C == c; q = U[m]; o = q.reshape(-1, 2).mean(0); U[m] = (q - o) * math.sqrt((w[m] ** 2 * a3[m]).sum() / max(1e-18, a2[m].sum())) + o
    return U

def packed(L, dots, G=256, tries=8):      # L: [(F, U, C), ...]: all charts of all of them laid into one square, sizes kept to each other, close together (each is tried in every place of a raster and in eight turns), a few dots apart
    from PIL import Image, ImageDraw
    K = [(i, c, C == c) for i, (F, U, C) in enumerate(L) for c in np.unique(C)]; P = []; A = []
    for i, c, m in K:      # each chart stands upright in its smallest box
        F, U, _ = L[i]; q = U[m]; T = F[m][:, 2] == F[m][:, 3]; X = q.reshape(-1, 2); X = X - X.mean(0); a = np.arange(0, 90, 3) * D2R; w = [(np.ptp(X @ [math.cos(t), math.sin(t)]) * np.ptp(X @ [-math.sin(t), math.cos(t)]), t) for t in a]; t = min(w)[1]; X = X @ np.array([[math.cos(t), -math.sin(t)], [math.sin(t), math.cos(t)]]); P.append((X.reshape(-1, 4, 2), T)); A.append(area2(F[m], q))
    order = sorted(range(len(K)), key=lambda k: -A[k]); turn = [np.array([[math.cos(t), math.sin(t)], [-math.sin(t), math.cos(t)]]) for t in np.arange(tries) * TAU / tries]; W = np.fft.rfft2; I = np.fft.irfft2
    def mask(X, T, s):
        Y = X.reshape(-1, 2) * s * G; lo = Y.min(0); Y = (Y - lo).reshape(X.shape) + 1; w, h = np.ceil(Y.reshape(-1, 2).max(0)).astype(int) + 2
        if w > G or h > G: return None
        im = Image.new('L', (int(w), int(h))); d = ImageDraw.Draw(im); [d.polygon([(x, y) for x, y in (f[:3] if t else f)], fill=1, outline=1) for f, t in zip(Y.tolist(), T)]; M = np.asarray(im).astype(np.float32); D = M.copy()
        for dy, dx in ((0, 1), (1, 0), (1, 1)): D = np.maximum(D, np.roll(M, (dy, dx), (0, 1)))
        return D, lo, int(w), int(h)
    def lay_(s):
        occ = np.zeros((G, G), np.float32); R = {}; yy, xx = np.mgrid[0:G, 0:G]; low = (np.maximum(xx, yy) * 1.0 + 0.35 * np.minimum(xx, yy)) / G
        for k in order:
            X, T = P[k]; best = None; O = W(occ); round_ = A[k] * s * s * G * G < 6
            for t in turn[:(2 if round_ else tries)]:
                Z = X @ t; q = mask(Z, T, s)
                if q is None: continue
                M, lo, w, h = q; B = np.zeros((G, G), np.float32); B[:h, :w] = M; free = I(O * np.conj(W(B)), (G, G)) < 0.5; free[G - h + 1:] = False; free[:, G - w + 1:] = False
                if not free.any(): continue
                far = np.where(free, np.maximum(xx + w, yy + h) + 0.35 * np.minimum(xx + w, yy + h), 1e9); j = int(np.argmin(far)); v = far.flat[j]
                if best is None or v < best[0]: best = (v, j // G, j % G, M, lo, w, h, Z)
            if best is None: return None
            _, y, x, M, lo, w, h, Z = best; occ[y:y + h, x:x + w] = np.maximum(occ[y:y + h, x:x + w], M); R[k] = (Z.reshape(-1, 2) * s * G - lo + 1 + [x, y]).reshape(X.shape) / G
        return R
    s1 = math.sqrt(1 / max(1e-12, sum(A))); s0, best = 0.0, None; s = s1 * 0.8
    for _ in range(8):
        r = lay_(s)
        if r: s0, best = s, r; s = (s + s1) / 2 if s1 - s > 0.06 * s else s * 1.02
        else: s1 = s; s = (s0 + s1) / 2 if s0 else s * 0.88
        if s0 and s1 - s0 < 0.02 * s1: break
    out = [np.array(U) for _, U, _ in L]
    for k, (i, c, m) in enumerate(K): out[i][m] = best[k]
    return out


# ------------------------------------------------------------------------------------------------ pictures as numbers
def img(name, n, data=False): i = bpy.data.images.new(name, n, n, alpha=True, float_buffer=True); i.colorspace_settings.name = 'Non-Color' if data else 'Linear Rec.709'; i.generated_color = (0, 0, 0, 0); return i
def pix(i): a = np.empty(i.size[0] * i.size[1] * 4, np.float32); i.pixels.foreach_get(a); return a.reshape(i.size[1], i.size[0], 4)
def srgb8(a): a = np.clip(a, 0, 1); return (np.where(a <= 0.0031308, a * 12.92, 1.055 * a ** (1 / 2.4) - 0.055) * 255 + 0.5).astype(np.uint8)
def save8(a, path):      # rows from below up, as Blender has them
    from PIL import Image
    Image.fromarray(a[::-1]).save(path)
def fill(U, F, n):      # the dots of a picture n x n that these faces cover
    from PIL import Image, ImageDraw
    i = Image.new('L', (n, n)); d = ImageDraw.Draw(i)
    for u, f in zip(U, F): d.polygon([(x * n - 0.5, y * n - 0.5) for x, y in (u[:3] if f[2] == f[3] else u)], fill=1, outline=1)
    return np.asarray(i).astype(bool)
def spread(a, mask, n):      # what is at the rim of a chart goes on outside it, n dots wide, so that nothing foreign comes in at its seams; the rest gets the mean
    a = a.copy(); m = mask.copy()
    for _ in range(n):
        s = np.zeros_like(a); w = np.zeros(m.shape, np.float32)
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0), (1, 1), (1, -1), (-1, 1), (-1, -1)): k = np.roll(m, (dy, dx), (0, 1)).astype(np.float32); s += np.roll(a, (dy, dx), (0, 1)) * k[..., None]; w += k
        g = ~m & (w > 0); a[g] = s[g] / w[g][:, None]; m |= g
        if m.all(): break
    if not m.all() and mask.any(): a[~m] = a[mask].mean(0)
    return a
def calm(a, guides, steps=3, k=0.12):      # takes the grain out of a picture of light, but not across edges in the guides [(picture, how much of a step counts), ...]
    for s in range(steps):
        d = 2 ** s; t = np.zeros_like(a); w = np.zeros(a.shape[:2], np.float32); l = np.log(a.mean(-1) + 1e-3)
        for y in range(-2, 3):
            for x in range(-2, 3):
                r = lambda q: np.roll(q, (y * d, x * d), (0, 1)); e = np.zeros(a.shape[:2], np.float32)
                for g, c in guides: e += ((r(g) - g) ** 2).sum(-1) / c ** 2
                e += (r(l) - l) ** 2 / (k * 3 / (s + 1)) ** 2; q = np.exp(-e) * (0.375, 0.25, 0.0625)[abs(x)] * (0.375, 0.25, 0.0625)[abs(y)]; t += r(a) * q[..., None]; w += q
        a = t / np.maximum(w, 1e-6)[..., None]
    return a


# ------------------------------------------------------------------------------------------------ a dish
class Dish:
    def __init__(d, name, size=1024, seed=1, base=None):      # base: the prop whose folder gets the pictures
        bpy.ops.wm.read_factory_settings(use_empty=True); d.name, d.size = name, size; d.base = base or 'food_' + name; d.names = {}; d.sc = bpy.context.scene; d.L, d.W = [], []; d.meta = {}; d.r = rng(seed); d.stages = []; d.C = {}
        for n in ('hi', 'lo', 'ware', 'set'): c = bpy.data.collections.new(n); d.sc.collection.children.link(c); d.C[n] = c

    def _obj(d, me, col, stages):
        o = bpy.data.objects.new(me.name, me); d.C[col].objects.link(o); st = [stages] if isinstance(stages, str) else list(stages); o['stages'] = json.dumps(st); [d.stages.append(s) for s in st if s != '*' and s not in d.stages]; return o

    # a thing in full. stages: '' whole, '_b' half eaten, '_c' finished, '_bite'; '*' in all of them
    def hi(d, name, S, mat, stages='', smooth=True, **attr): return d._obj(shape(name, S[0], S[1], mat, smooth, **attr), 'hi', stages)

    # what needs no pictures and is light as it is: the plate, a glass. It goes into the finished prop as it stands
    def ware(d, name, S, mat, stages='*', smooth=True, sharp=40, piece=0):
        o = d._obj(shape(name, S[0], S[1], mat, smooth), 'ware', stages); o['piece'] = piece
        if sharp: o.data.set_sharp_from_angle(angle=sharp * D2R)
        d.W.append(o); return o

    # the light mesh over some things (src; none: over all of the stage). S: its shape, or None to have one made: the things melted into one skin (voxel, even) with so many triangles. piece: in what order it is eaten (0 stays); weight: more or fewer dots for it;
    # out: how far outside its own skin the baking starts, in mm, deep: how far in it looks; back: keep the faces nobody at the table sees; sharp: edges with a greater angle (degrees) stay edges; tint: (name, color) for a part the game may color: its picture becomes light and neutral;
    # borrow: crumbs and flakes need no dots of their own: each piece of the shape takes a spot of the picture of another light mesh; U: its picture coordinates, if it brings its own (one chart, or as C says); flat: (color, rough) of something so even that only the shade on it needs to be baked; aa: 2 where more happens than the dots can show (noodles, rice, smears): four looks for each
    def lo(d, name, S=None, src=None, tris=2000, voxel=0.0015, even=2, stages='', piece=0, weight=1.0, out=1.5, deep=6.0, back=False, sharp=None, up=1.35, small=0.012, chart=None, tint=None, borrow=None, U=None, C=None, flat=None, aa=1, lift=1.0):      # lift: brighter than reckoned, for what lies in deep folds and would look black
        src = None if src is None else src if isinstance(src, (list, tuple)) else [src]
        if S is None: S = merge(*[(points(o.data), faces(o.data)) for o in (src or [o for o in d.C['hi'].objects if on(o, stages if isinstance(stages, str) else stages[0])])]); S = melt(S, voxel, even, tris)
        if not len(S[1]): say('(%s: nothing of it is to be seen, no light mesh)' % name); return dict(name=name, src=[], stages=[], S=S)
        S = outward(*S) if U is None else S; q = dict(name=name, S=(np.asarray(S[0], float), np.asarray(S[1])), src=src, stages=[stages] if isinstance(stages, str) else list(stages), piece=piece, weight=weight, out=out, deep=deep, back=back, sharp=sharp, up=up, small=small, chart=chart, tint=tint, borrow=borrow, flat=flat, aa=aa, lift=lift, **({'U': U, 'C': C if C is not None else np.zeros(len(S[1]), int)} if U is not None else {})); d.L.append(q); [d.stages.append(s) for s in q['stages'] if s not in d.stages]; return q

    # something that comes more than once (a chip, a dumpling, a basil leaf): built and baked once, by itself, far from the table; again() then puts it where it is wanted, as often as it is wanted. parts: [((V, F), surface, {numbers}), ...] and low: (V, F), all round its own origin
    def unit(d, name, parts, low, **kw):
        home = d.spot(); obs = []
        for i, q in enumerate(parts): o = d.hi('%s_%d' % (name, i), q[0], q[1], stages='_x', **(q[2] if len(q) > 2 else {})); o.location = home; obs.append(o)
        q = d.lo(name, (np.asarray(low[0], float) + home, low[1]), src=obs, stages='_x', **{'back': True, **kw}); q['home'] = home; return q

    # the same for what has been built far from the table already, round the place `home`: its things (src) and their light mesh S, both where they stand
    def spot(d): k = d.units = getattr(d, 'units', -1) + 1; return np.array([0.35 * (k % 8) - 1.2, 5 + 0.35 * (k // 8), 1.0])
    def settle(d, name, src, S, home, **kw):
        for o in src:
            if o.location.length < 0.5: o.data.transform(Matrix.Translation((-home).tolist())); o.location = home
        q = d.lo(name, S, src=src, stages='_x', **{'back': True, **kw}); q['home'] = home; return q

    def again(d, q, T, stages='', piece=0, dark=0.8):      # T: [(R 3x3, place, size), ...]; piece: one number or one each; dark: how much of the shade of its neighbors it gets
        st = [stages] if isinstance(stages, str) else list(stages); V, F = q['S'][0] - q['home'], q['S'][1]; r = []
        for i, (R, t, s) in enumerate(T):
            M = Matrix(np.block([[np.asarray(R) * s, np.asarray(t, float).reshape(3, 1)], [np.zeros((1, 3)), np.ones((1, 1))]]).tolist())
            for o in q['src']: c = bpy.data.objects.new(o.name + 'c', o.data); d.C['hi'].objects.link(c); c['stages'] = json.dumps(st); c.matrix_world = M
            c = dict(name='%s_%d' % (q['name'], i), S=((V * s) @ np.asarray(R).T + t, F), src=None, stages=st, piece=int(piece[i] if hasattr(piece, '__len__') else piece), of=q, mask=np.arange(len(F)), dark=dark, back=False, tint=q['tint'], borrow=None, sharp=q['sharp']); d.L.append(c); r.append(c); [d.stages.append(s) for s in st if s not in d.stages]
        return r

    def tones(d):      # how dark it is at each point of the copies, between the things round them
        a = np.arange(48); z = 1 - (a + 0.5) / 48; f = a * 2.39996; H = np.stack([np.sqrt(1 - z * z) * np.cos(f), np.sqrt(1 - z * z) * np.sin(f), z], 1)
        for st in d.stages:
            Q0 = [q for q in d.L if st in q['stages']]; todo = [q for q in Q0 if 'of' in q and 'tone' not in q and q['dark']]
            if not todo: continue
            V, F, _ = merge(*[q['S'] for q in Q0], *[(points(o.data), faces(o.data)) for o in d.W if on(o, st) and o.data.materials[0].get('solid', 1)]); T = BVHTree.FromPolygons(V.tolist(), [f[:3] if f[2] == f[3] else f for f in F.tolist()])
            for q in todo:
                V, F = q['S']; N = normals(V, F); t = np.ones(len(V))
                for i in range(len(V)):
                    p, m = Vector(V[i] + N[i] * 0.0006), N[i]; w = np.maximum(0, H @ m if m[2] > -0.2 else H @ m); D = np.where((H @ m)[:, None] < 0, -H, H); c = np.abs(H @ m); s = 0
                    for v, k in zip(D.tolist(), c):
                        h = T.ray_cast(p, v, 0.05); s += k * (1.0 if h[0] is None else 0.25 + 0.4 * min(1, h[3] / 0.05))
                    t[i] = s / c.sum()
                q['tone'] = np.clip(1 - q['dark'] * (1 - t), 0.12, 1)

    def cull(d, elev=8, n=(5, 14)):      # leaves out faces of the light meshes that nobody can see from above the table: under things, inside them, against the plate
        dirs = [Vector((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e))) for e in np.linspace(elev, 82, n[0]) * D2R for a in np.arange(n[1]) / n[1] * TAU]
        for st in d.stages:
            Q0 = [q for q in d.L if st in q['stages']]; todo = [q for q in Q0 if not q['back'] and not q.get('culled')]
            if not todo: continue
            split = lambda f: (f[:3],) if f[2] == f[3] else (f[:3], [f[0], f[2], f[3]])      # (a bent square is two triangles: its middle need not lie on it)
            V, F, _ = merge(*[q['S'] for q in Q0], *[(points(o.data), faces(o.data)) for o in d.W if on(o, st) and o.data.materials[0].get('solid', 1)]); T = BVHTree.FromPolygons(V.tolist(), [t for f in F.tolist() for t in split(f)])
            for q in todo:
                V, F = q['S']; keep = np.zeros(len(F), bool)
                for i, f in enumerate(F.tolist()):
                    for t in split(f):
                        A = V[t]; N = Vector(unit(np.cross(A[1] - A[0], A[2] - A[0]))); C = A.mean(0); pts = [Vector(C) + N * 0.0002] + [Vector(C * 0.35 + a * 0.65) + N * 0.0002 for a in A]; keep[i] = keep[i] or any(N.dot(v) >= 0.03 and any(T.ray_cast(p, v)[0] is None for p in pts) for v in dirs)
                q['S'] = compact(V, F[keep]); q['culled'] = True
                if 'of' in q: q['mask'] = q['mask'][keep]
                elif 'U' in q: q['U'], q['C'] = q['U'][keep], q['C'][keep]

    def wrap(d):      # picture coordinates for all light meshes, in one square
        own = [q for q in d.L if not q['borrow'] and 'of' not in q]
        for q in own:
            V, F = q['S']; w = q['weight'](V, F) if callable(q['weight']) else q['weight']
            if 'U' in q: q['C'] = q.get('C', np.zeros(len(F), int)); q['U'] = level(V, F, q['U'], q['C'], w); continue      # (it came with its own)
            q['C'] = q['chart'](V, F) if callable(q['chart']) else charts(V, F, None if q['sharp'] is None else math.cos(q['sharp'] * D2R), q['up'], q['small']); q['U'] = unwrap(V, F, q['C'], w)
        for q, u in zip(own, packed([(q['S'][1], q['U'], q['C']) for q in own], d.size)): q['U'] = u
        k = [(area2(z['S'][1], z['U']) / max(1e-12, area3(*z['S']))) ** 0.5 / (z['weight'] if not callable(z['weight']) else 1) for z in own]; say('%d charts, %.0f %% of the picture used, %.2f mm a dot at weight 1' % (sum(len(np.unique(z['C'])) for z in own), 100 * sum(area2(z['S'][1], z['U']) for z in own), 1000 / d.size / float(np.median(k))))
        for q in d.L:
            if 'of' in q: q['U'], q['C'] = q['of']['U'][q['mask']], q['of']['C'][q['mask']]

    def borrow(d, col):      # crumbs take spots of the picture (col: how light it is) that are neither dark nor pale
        for q in d.L:
            if not q['borrow']: continue
            V, F = q['S']; b = q['borrow']; k = math.sqrt(area2(b['S'][1], b['U']) / max(1e-12, area3(*b['S']))); C = islands(len(V), F)[F[:, 0]]; U = np.zeros((len(F), 4, 2)); r = rng(5); mid = b['U'].mean(1); n = len(col); l = col[np.clip((mid[:, 1] * n).astype(int), 0, n - 1), np.clip((mid[:, 0] * n).astype(int), 0, n - 1)]; good = np.argsort(l)[int(len(l) * 0.55):max(int(len(l) * 0.55) + 1, int(len(l) * 0.95))]
            for c in np.unique(C): m = C == c; j = good[r.integers(len(good))]; a = r.uniform(0, TAU); P = V[F[m]]; P = P - P.reshape(-1, 3).mean(0); x, y = P[..., 0] + P[..., 2] * 0.5, P[..., 1] - P[..., 2] * 0.5; U[m] = mid[j] + np.stack([x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a)], -1) * k * 0.6
            q['U'] = np.clip(U, 0.002, 0.998); q['C'] = np.zeros(len(F), int)

    def mesh(d, L, name, mats=None):      # light meshes joined into one of Blender's; mats: {name of the tint or None: surface}
        V, F, I = merge(*[q['S'] for q in L]); U = np.concatenate([q['U'] for q in L]); me = shape(name, V, F); k = np.where(F[:, 2] == F[:, 3], 3, 4); st = np.concatenate([[0], np.cumsum(k)[:-1]]); uv = np.empty((int(k.sum()), 2), np.float32)
        for i in range(3): uv[st + i] = U[:, i]
        uv[st[k == 4] + 3] = U[k == 4, 3]; me.uv_layers.new(name='uv').data.foreach_set('uv', uv.ravel()); a = me.attributes.new('piece', 'INT', 'FACE'); a.data.foreach_set('value', np.concatenate([np.full(len(q['S'][1]), q['piece']) for q in L]).astype(np.int32))
        if mats: names = list(dict.fromkeys(q['tint'][0] if q['tint'] else None for q in L)); [me.materials.append(mats[n]) for n in names]; me.polygons.foreach_set('material_index', np.concatenate([np.full(len(q['S'][1]), names.index(q['tint'][0] if q['tint'] else None)) for q in L]).astype(np.int32))
        if mats: lay(me, 'tone', np.concatenate([q.get('tone', np.ones(len(q['S'][0]))) for q in L]))
        if any(q['sharp'] for q in L): me.set_sharp_from_angle(angle=min(q['sharp'] for q in L if q['sharp']) * D2R)
        return me

    def show(d, st, what):      # what is to be seen in the next picture: 'hi' or 'lo' of a stage
        for o in d.C['hi'].objects: o.hide_render = not (what == 'hi' and on(o, st))
        for o in d.C['lo'].objects: o.hide_render = not (what == 'lo' and o.name == 'lo' + st)
        for o in d.C['ware'].objects: o.hide_render = not on(o, st)

    # the pictures. shade: how much of the shade between things goes into the color (0..1); far: over how many mm things shade each other
    # the dish built in full, its light meshes laid out: kept in a file, so that baking and photographs need no second building
    def save(d, st='', full=None, **meta):      # joins the light mesh and the ware of a stage into one "prop" and writes it into the library. full: its name there, if it is not food_<name>
        full = full or d.names.get(st) or 'food_' + d.name + st; f = LIB / 'props' / full; f.mkdir(parents=True, exist_ok=True); P = [bpy.data.objects['lo' + st]] if 'lo' + st in bpy.data.objects else []; P += [o for o in d.W if on(o, st)]; Q1 = []
        for o in P:
            me = o.data.copy(); me.transform(o.matrix_basis); q = bpy.data.objects.new('part', me); d.sc.collection.objects.link(q); Q1.append(q)
            if 'piece' not in me.attributes: a = me.attributes.new('piece', 'INT', 'FACE'); a.data.foreach_set('value', np.full(len(me.polygons), int(o.get('piece', 0)), np.int32))
            if 'uv' not in me.uv_layers: me.uv_layers.new(name='uv')
            if 'tone' not in me.attributes: lay(me, 'tone', np.ones(len(me.vertices)))
        [o.select_set(False) for o in bpy.context.selected_objects]; [q.select_set(True) for q in Q1]; bpy.context.view_layer.objects.active = Q1[0]
        if len(Q1) > 1: bpy.ops.object.join()
        for q in [q for q in bpy.data.objects if q.name == 'prop']: q.name = 'laid by'      # (cutlery out of the library has that name too)
        o = Q1[0]; o.name = 'prop'; me = o.data; me.name = full; me.calc_loop_triangles(); V = points(me); lo, hi = V.min(0), V.max(0); M = dict(size=[round(float(v), 4) for v in hi - lo], solid=[], tris=len(me.loop_triangles), source=sorted(getattr(d, 'srcs', {}).get(st if st not in ('_b', '_c', '_bite') else '', ())) or 'own', **{k: v for k, v in {**d.meta, **meta}.items() if v is not None})
        if full == d.base and d.L: M['pics'] = getattr(d, 'dots', None) or {'color': [d.size, 60], 'nr': [min(512 if d.name in HEROES else 384, d.size), 58]}      # (dots and quality in the pack: all food together is to stay near 4 MB; those that are ordered most are baked with more, make_food.py)
        (f / 'meta.json').write_text(json.dumps(called(full, M), default=lambda a: np.round(np.asarray(a, float), 4).tolist())); bpy.data.libraries.write(str(f / 'prop.blend'), {o}, compress=True); o.name = 'saved'; bpy.data.objects.remove(o); say('%s: %d triangles, %d points, %s' % (full, M['tris'], len(V), M['size'])); return M

    # a photograph: from the eater's eye unless told otherwise. what: 'hi', 'lo' or 'both' (side by side)
    def look(d, st='', what='both', out=None, dist=0.45, down=40, side=0, lens=48, aim=(0, 0, 0.015), res=(640, 480), spp=16, light='table', expo=0.0):
        table(d, light); d.sc.render.resolution_x, d.sc.render.resolution_y = res; r = []; cam = d.sc.camera
        if not cam: cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); d.sc.camera = cam; d.sc.collection.objects.link(cam)
        cam.data.lens = lens; cam.data.clip_start = 0.01; a = np.asarray(aim, float); e = a + dist * np.array([math.sin(side * D2R) * math.cos(down * D2R), -math.cos(side * D2R) * math.cos(down * D2R), math.sin(down * D2R)]); cam.location = e; cam.rotation_euler = (Vector(a) - Vector(e)).to_track_quat('-Z', 'Y').to_euler(); f = Path(out or HERE.parent.parent.parent.parent / 't' / 'work').resolve(); f = f if f.suffix else f / f'food_{d.name}{st}_{what}.png'; f.parent.mkdir(parents=True, exist_ok=True)
        for w in (('hi', 'lo') if what == 'both' else (what,)): d.show(st, w); r.append(photo(d.sc, spp, expo))
        a = np.concatenate(r, 1); save8(a, f); say('picture', f.name); return a

def contact(me):      # the soft shade a thing lays on the table it stands on: a flat ring from under its foot to 4 cm outside it, whose points say in their tone how much of the light from above still gets there (rays against the thing itself; glass holds back little). -> (V, F, tone)
    V, F = points(me), faces(me); n = len(me.polygons); mi = np.empty(n, np.int32); me.polygons.foreach_get('material_index', mi); clear = np.array(['glass' in json.loads(m.get('room', '{}')) for m in me.materials] or [False])[mi]; T = BVHTree.FromPolygons(V.tolist(), [f[:3] if f[2] == f[3] else f for f in F.tolist()]); E = np.concatenate([V[F[:, a]] * (1 - k) + V[F[:, b]] * k for a, b in ((0, 1), (1, 2), (2, 3), (3, 0)) for k in (0.0, 0.17, 0.33, 0.5, 0.67, 0.83)]); E = E[E[:, 2] < 0.30]; q, a = np.hypot(E[:, 0], E[:, 1]), np.arctan2(E[:, 1], E[:, 0])
    def out(sel, m, none): A = np.arange(m) / m * TAU; R = np.array([(lambda w: q[w].max() if w.any() else none)(sel & (np.abs(np.angle(np.exp(1j * (a - b)))) < math.pi / m * 1.15)) for b in A]); return A, np.maximum(R, (np.roll(R, 1) + np.roll(R, -1)) / 2 * 0.98)      # how far out it reaches, all round
    low = E[:, 2] < E[:, 2].min() + 0.003; _, R = out(q > 0, 24, 0.03); _, f0 = out(low, 24, 0.02); square = f0.max() > f0.min() * 1.3; m = 16 if R.max() < R.min() * 1.25 else 24; A, R = out(q > 0, m, 0.03); _, f0 = out(low, m, 0.02); near = np.minimum(np.minimum(np.roll(R, 1), np.roll(R, -1)), R); f0 = np.minimum(np.full(m, np.median(f0)), R); see = clear.mean() > 0.25; rad = np.stack([f0 * 0.05 if see else np.maximum(np.minimum(f0 - 0.004, near * 0.72), 0.004), np.minimum((f0 + R) / 2, R - 0.004), R - 0.001, R + 0.006, R + 0.018, R + 0.038]); fade = np.array([1, 1, 1, 0.94, 0.60, 0])
    X, Y = np.cos(A) * rad, np.sin(A) * rad
    if square:      # a tray, a board: the ring follows its outline instead of a circle
        P = sorted(set(map(tuple, np.round(E[:, :2], 4).tolist()))); half = lambda L: (lambda H: [(H.append(p), [H.pop(-2) for _ in iter(lambda: len(H) > 2 and (H[-2][0] - H[-3][0]) * (H[-1][1] - H[-3][1]) - (H[-2][1] - H[-3][1]) * (H[-1][0] - H[-3][0]) <= 0, False)]) for p in L] and H[:-1])([]); H = np.array(half(P) + half(P[::-1])); m = 44; H = np.concatenate([H, H[:1]]); s_ = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(H, axis=0).T))]); at = np.arange(m) / m * s_[-1]; Q = np.stack([np.interp(at, s_, H[:, j]) for j in (0, 1)], 1); t_ = np.roll(Q, -1, 0) - np.roll(Q, 1, 0); N = unit(np.stack([t_[:, 1], -t_[:, 0]], 1)); L = [Q * 0.6, Q - N * 0.010] + [Q + N * k_ for k_ in (-0.001, 0.006, 0.018, 0.038)]; X, Y = np.stack([l[:, 0] for l in L]), np.stack([l[:, 1] for l in L])
    k = np.arange(72); z = np.sqrt(1 - (k + 0.5) / 72); s = np.sqrt(1 - z * z); D = np.stack([s * np.cos(k * 2.39996), s * np.sin(k * 2.39996), z], 1); W = np.stack([X, Y, 0 * X + 0.0004], 2).reshape(-1, 3); dark = np.zeros(len(W))
    for i, p in enumerate(W):
        if fade[i // m] == 0: continue
        for d in D:
            c, _, f, h = T.ray_cast(Vector(p) + Vector((0, 0, 0.0004)), Vector(d), 0.22)
            if f is not None: dark[i] += (0.15 if clear[f] else 1.0) / (1 + (h / 0.13) ** 2)
    dark = (dark / len(D)).reshape(X.shape); dark = (dark * 2 + np.roll(dark, 1, 1) + np.roll(dark, -1, 1)) / 4 * fade[:, None]; return W, grid(len(rad), m, False, True), 1 - np.clip(dark * 1.12, 0, 0.92).ravel()
def shaded(o):      # puts that ring into a finished thing, as a surface of its own that the page draws as nothing but shade (one that is there already is taken out first)
    old = [i for i, m in enumerate(o.data.materials) if 'contact' in json.loads(m.get('room', '{}'))]
    if old: bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.material_index in old], context='FACES'); bm.to_mesh(o.data); bm.free()
    W, F, tone = contact(o.data); m = bpy.data.materials.get('contact') or bpy.data.materials.new('contact'); m['room'] = json.dumps(dict(contact=1)); n = np.cross(W[F[:, 2]] - W[F[:, 0]], W[F[:, 3]] - W[F[:, 1]])[:, 2].mean(); me = shape('contact', W, F if n > 0 else F[:, ::-1], [m]); me.uv_layers.new(name='uv') if 'uv' not in me.uv_layers else None; lay(me, 'tone', tone); a = me.attributes.new('piece', 'INT', 'FACE'); a.data.foreach_set('value', np.zeros(len(me.polygons), np.int32)); c = bpy.data.objects.new('contact', me); o.users_collection[0].objects.link(c); [q.select_set(False) for q in bpy.context.selected_objects]; o.select_set(True); c.select_set(True); bpy.context.view_layer.objects.active = o; bpy.ops.object.join(); return o

HEROES = 'croissant latte burger pizza pasta ramen sushi steak curry cake'.split()
def called(full, M):      # what it is, in words, for the index (names.txt)
    T = dict([v.strip() for v in l.split('|', 1)] for l in (HERE / 'names.txt').read_text(encoding='utf-8').splitlines() if '|' in l and l[0] != '#'); n = full.removeprefix('food_'); k = next((s for s in ('_bite', '_b', '_c') if n not in T and n.endswith(s)), ''); w = T.get(n.removesuffix(k) if k else n)
    if w: M['what'] = w + {'': '', '_b': ': half eaten', '_c': ': finished', '_bite': ': in the hand'}[k]
    return M
def on(o, st): s = json.loads(o['stages']); return st in s or ('*' in s and st != '_bite')
def area2(F, U): d1, d2 = U[:, 2] - U[:, 0], U[:, 3] - U[:, 1]; return float(np.abs(d1[:, 0] * d2[:, 1] - d1[:, 1] * d2[:, 0]).sum() / 2)
def area3(V, F): return float(np.linalg.norm(np.cross(V[F[:, 2]] - V[F[:, 0]], V[F[:, 3]] - V[F[:, 1]]), axis=1).sum() / 2)
def islands(n, F):      # which piece each point belongs to
    L = np.arange(n)
    while 1:
        m = L[F].min(1); K = L.copy(); [np.minimum.at(K, F[:, i], m) for i in range(4)]; K = K[K]
        if (K == L).all(): return L
        L = K
def compact(V, F): u = np.unique(F); m = np.full(len(V), -1); m[u] = np.arange(len(u)); return V[u], m[F]

def own(f, name, tint=None, color=None):      # the surface of the light mesh: its three pictures; tint: the name of a part the game may color, color: what it has if nobody does
    s = Surf(tint or 'food'); c = s.image(bpy.data.images.load(str(f / 'food_color.png'), check_existing=True)); n = s.image(bpy.data.images.load(str(f / 'food_normal.png'), check_existing=True), data=True); r = s.image(bpy.data.images.load(str(f / 'food_rough.png'), check_existing=True), data=True); [i.image.reload() for i in s.N if i.type == 'TEX_IMAGE']; a = s.N.new('ShaderNodeAttribute'); a.attribute_name = 'tone'; c = s.mix(c, Q(s, a.outputs['Color'], 'c'), 1.0, 'MULTIPLY'); s.put(s.b.inputs['Base Color'], s.mix(c, color, 1.0, 'MULTIPLY') if tint else c); s.put(s.b.inputs['Roughness'], r)
    q = s.N.new('ShaderNodeNormalMap'); q.uv_map = 'uv'; s.L.new(n.o, q.inputs['Color']); s.L.new(q.outputs[0], s.b.inputs['Normal']); s.m['room'] = json.dumps({'own': 'food', 'from': name, 'rough': 1, 'tone': 1, 'two': 1, **({'tint': color, 'slot': tint} if tint else {})}); return s.m

def paint(color, rough=0.55, metal=0.0, coat=0.0, slot=None):      # as in the kit of the rooms
    m = bpy.data.materials.new('paint'); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF'].inputs; b['Base Color'].default_value = (*lin(color), 1); b['Roughness'].default_value = rough; b['Metallic'].default_value = metal; b['Coat Weight'].default_value = coat; m['room'] = json.dumps(dict(color=color, rough=rough, metal=metal, slot=slot, coat=coat)); return m

def glass(tint='#ffffff', rough=0.0): m = bpy.data.materials.new('glass'); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF'].inputs; b['Base Color'].default_value = (*lin(tint), 1); b['Roughness'].default_value = rough; b['Transmission Weight'].default_value = 1; b['IOR'].default_value = 1.5; m['room'] = json.dumps(dict(glass=1, color=tint, rough=rough)); m['solid'] = 0; return m


# ------------------------------------------------------------------------------------------------ light
def world(sc, kind, sky=0.45):
    w = sc.world or bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; N, L = w.node_tree.nodes, w.node_tree.links; N.clear(); o = N.new('ShaderNodeOutputWorld'); b = N.new('ShaderNodeBackground'); L.new(b.outputs[0], o.inputs[0]); g = N.new('ShaderNodeTexCoord'); s = N.new('ShaderNodeSeparateXYZ'); L.new(g.outputs['Generated'], s.inputs[0]); m = N.new('ShaderNodeMapRange'); L.new(s.outputs[2], m.inputs[0])
    if kind == 'dome': m.inputs[1].default_value = -1; m.inputs[2].default_value = 1; m.inputs[3].default_value = 1 - sky; m.inputs[4].default_value = 1 + sky; L.new(m.outputs[0], b.inputs[1]); b.inputs[0].default_value = (1, 1, 1, 1)      # white all round, a little more from above: the light of the room itself is the game's, only what things take from each other belongs into the picture
    else:      # a dim warm room round the table, lighter above
        r = N.new('ShaderNodeValToRGB'); m.inputs[1].default_value = -1; m.inputs[2].default_value = 1; L.new(m.outputs[0], r.inputs[0]); e = r.color_ramp.elements; e[0].position = 0.45; e[0].color = (0.05, 0.038, 0.03, 1); e[1].position = 1; e[1].color = (0.34, 0.31, 0.27, 1); q = e.new(0.6); q.color = (0.14, 0.115, 0.09, 1); L.new(r.outputs[0], b.inputs[0]); b.inputs[1].default_value = 1.0

def picture(path, data=False): i = bpy.data.images.load(str(path), check_existing=True); i.colorspace_settings.name = 'Non-Color' if data else i.colorspace_settings.name; return i

def table(d, kind='table'):      # the table the dish stands on for its photograph, in a real restaurant (a panorama), a lamp above it and a window to the left. kind: 'table', 'cloth', 'night'
    S = d.C['set']; ph = LIB / 'src' / 'ph'; sc = d.sc; w = sc.world or bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; N, L = w.node_tree.nodes, w.node_tree.links; N.clear(); o = N.new('ShaderNodeOutputWorld'); b = N.new('ShaderNodeBackground'); L.new(b.outputs[0], o.inputs[0]); t = N.new('ShaderNodeTexEnvironment'); t.image = picture(ph / ('warm_restaurant_night' if kind == 'night' else 'warm_restaurant') / ('warm_restaurant_night.hdr' if kind == 'night' else 'warm_restaurant.hdr')); L.new(t.outputs[0], b.inputs[0]); b.inputs[1].default_value = 0.55
    if not S.objects:
        s = Surf('wood'); f = ph / ('rough_linen' if kind == 'cloth' else 'walnut_veneer'); k = 0.27 if kind == 'cloth' else 1.6; me = shape('table', [[-1.2, -0.7, -0.0002], [1.2, -0.7, -0.0002], [1.2, 0.9, -0.0002], [-1.2, 0.9, -0.0002]], [[0, 1, 2, 3]], s.m); me.uv_layers.new(name='uv').data.foreach_set('uv', (np.array([[-1.2, -0.7], [1.2, -0.7], [1.2, 0.9], [-1.2, 0.9]]) / k + 0.37).ravel()); c = s.image(picture(f / 'color.jpg')); r = s.image(picture(f / 'rough.jpg', True), data=True); [setattr(n, 'extension', 'REPEAT') for n in s.N if n.type == 'TEX_IMAGE']; s.out(s.mix(c, '#efe9dc', 0.85) if kind == 'cloth' else c, s.xyz(r)[0] * 0.9, coat=0.0 if kind == 'cloth' else 0.25, coat_rough=0.2); d._obj(me, 'set', '*')
        def area(n, at, aim, w, h, e, c): l = bpy.data.lights.new(n, 'AREA'); l.shape = 'RECTANGLE'; l.size, l.size_y = w, h; l.energy = e; l.color = c; o = bpy.data.objects.new(n, l); S.objects.link(o); o.location = at; o.rotation_euler = (Vector(aim) - Vector(at)).to_track_quat('-Z', 'Y').to_euler(); return o
        area('window', (-1.7, 0.5, 0.95), (0, 0, 0.0), 1.5, 1.3, 3 if kind == 'night' else 60, (0.80, 0.90, 1.0)); l = area('lamp', (0.12, 0.22, 0.85), (0, 0.02, 0), 0.2, 0.2, 15 if kind == 'night' else 9, (1.0, 0.74, 0.48)); l.data.shape = 'DISK'
    for o in S.objects: o.hide_render = False

def photo(sc, spp, expo=0.0):
    from PIL import Image; import tempfile
    sc.render.engine = 'CYCLES'; cy = sc.cycles; cy.device = 'CPU'; cy.samples = spp; cy.use_denoising = True; cy.max_bounces = 6; cy.diffuse_bounces = 2; cy.glossy_bounces = 2; cy.transmission_bounces = 6; cy.caustics_reflective = cy.caustics_refractive = False; cy.sample_clamp_indirect = 5; cy.use_adaptive_sampling = True; cy.adaptive_threshold = 0.05; [setattr(m.node_tree.nodes['Principled BSDF'], 'subsurface_method', 'BURLEY') for m in bpy.data.materials if m.node_tree and 'Principled BSDF' in m.node_tree.nodes]; sc.render.threads_mode = 'FIXED'; sc.render.threads = THREADS
    vs = sc.view_settings; vs.view_transform = 'AgX'; vs.look = 'AgX - Medium High Contrast'; vs.exposure = expo; f = tempfile.mktemp(suffix='.png'); sc.render.filepath = f; sc.render.image_settings.file_format = 'PNG'; bpy.ops.render.render(write_still=True); a = np.asarray(Image.open(f).convert('RGB'))[::-1].copy(); os.unlink(f); return a


# ------------------------------------------------------------------------------------------------ scans: photographed things of Poly Haven (CC0), taken into a dish as if they were built here
def scan(d, name, stages='', keep=None):      # -> (V, F, object): everything in it as one thing in full, standing on the table
    d.srcs = getattr(d, 'srcs', {}); [d.srcs.setdefault(s, set()).add('ph:' + name) for s in ([stages] if isinstance(stages, str) else stages)]      # (for the credits)
    f = LIB / 'src' / 'ph' / name; old = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=str(f / f'{name}.gltf')); new = [o for o in bpy.data.objects if o not in old]; M = [o for o in new if o.type == 'MESH' and (keep is None or keep(o.name))]; r = []
    for o in M:
        me = o.data; W = np.array(o.matrix_world); V = points(me) @ W[:3, :3].T + W[:3, 3]; me.vertices.foreach_set('co', V.astype(np.float32).ravel()); me.update(); q = d._obj(me, 'hi', stages); r.append((V, faces(me), q))
    for o in new: bpy.data.objects.remove(o)
    return r
