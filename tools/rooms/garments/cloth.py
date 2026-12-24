# What hangs on the rails and lies on the tables of the clothes stores. A garment is cut out flat, like a real one: panels, in meters. Blender's cloth simulation then sews it together
# and hangs it on its hanger, or lets it settle folded on a table. So every fold is one that cloth makes by itself.
import bpy, bmesh, math, random, os, hashlib
import numpy as np
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt
from mathutils.bvhtree import BVHTree
from pathlib import Path


def curve(*pts, n=12):      # a smooth line through points on the flat (Catmull and Rom's), n steps from one to the next
    P = [Vector(p) for p in pts]; out = []
    for i in range(len(P) - 1):
        a, b, c, d = P[max(0, i - 1)], P[i], P[i + 1], P[min(len(P) - 1, i + 2)]
        for k in range(n): t = k / n; out.append(0.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return [tuple(p) for p in out] + [tuple(P[-1])]


def spaced(pts, n):      # n + 1 points at even steps along a line
    P = np.array(pts, float); L = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))]); t = np.linspace(0, L[-1], n + 1); return np.stack([np.interp(t, L, P[:, 0]), np.interp(t, L, P[:, 1])], 1)


length = lambda pts: float(np.hypot(*np.diff(np.array(pts, float), axis=0).T).sum())


class Cut:
    # panels and what is sewn to what. e: how far the points of the cloth lie apart (m)
    def __init__(C, e=0.018, seed=1): C.e, C.panels, C.seams, C.chains, C.rnd = e, {}, [], [], random.Random(seed)

    # edges: [(name, points), ...] once round, counterclockwise as one looks at its outer side; each begins where the last one ended. place(u, v) -> where a point of it is before it is sewn (how big the cloth is goes by the flat panel, not by this).
    # off: where it lies on the bolt of cloth, so that the weave does not go on across a seam. face: 1, or -1 if its outer side is the one away from the viewer
    def panel(C, name, edges, place, off=(0, 0), face=1): C.panels[name] = dict(edges=edges, place=place, off=off, face=face)
    def sew(C, a, b, turn=False): C.seams.append((a, b, turn))      # 'front.side', 'back.side'. turn: they run opposite ways

    def chain(C, a, b): C.chains.append((a, b))      # the same for a row of edges on either side, each a name or (name, from, to) with parts of it from 0 to 1: every point of b goes to the one of a that lies as far along

    def mesh(C, name='cloth'):
        n = {};
        for p, q in C.panels.items():
            for e, pts in q['edges']: n[f'{p}.{e}'] = max(1, round(length(pts) / C.e))
        for _ in range(3):
            for a, b, _t in C.seams: n[a] = n[b] = max(n[a], n[b])
        V, UV, F, S, at = [], [], [], [], {}; C.of = []
        for p, q in C.panels.items():
            B, names = [], []
            for e, pts in q['edges']: r = spaced(pts, n[f'{p}.{e}']); at[f'{p}.{e}'] = [len(B) + i for i in range(len(r))]; B += list(r[:-1])
            nb = len(B); B = np.array(B); last = q['edges'][-1][0]; at[f'{p}.{last}'][-1] = 0
            # points inside, in rows that stand between each other, a little shaken so that no fold follows the grid
            lo, hi = B.min(0), B.max(0); G = []; h = C.e * 0.866; a, b = B, np.roll(B, -1, 0)
            for j in range(int((hi[1] - lo[1]) / h) + 2):
                for i in range(int((hi[0] - lo[0]) / C.e) + 2): G.append((lo[0] + (i + 0.5 * (j % 2)) * C.e + C.rnd.uniform(-0.12, 0.12) * C.e, lo[1] + j * h + C.rnd.uniform(-0.12, 0.12) * C.e))
            G = np.array(G); d = b - a; L2 = (d ** 2).sum(1); t = np.clip(((G[:, None] - a) * d).sum(2) / L2, 0, 1); near = np.sqrt(((G[:, None] - (a + t[..., None] * d)) ** 2).sum(2)).min(1)
            c = (a[:, 1] > G[:, None, 1]) != (b[:, 1] > G[:, None, 1]); x = (b[:, 0] - a[:, 0]) * (G[:, None, 1] - a[:, 1]) / np.where(b[:, 1] == a[:, 1], 1e-9, b[:, 1] - a[:, 1]) + a[:, 0]; inside = ((c & (G[:, None, 0] < x)).sum(1) % 2) == 1
            pts = [Vector(v) for v in B] + [Vector(v) for v in G[inside & (near > 0.6 * C.e)]]; v, _e, f, ov, _oe, _of = delaunay_2d_cdt(pts, [(i, (i + 1) % nb) for i in range(nb)], [], 1, 1e-6)
            new = {}; base = len(V)
            for i, o in enumerate(ov):
                for k in o: new[k] = base + i
            for w in v: V.append(q['place'](w.x, w.y)); UV.append((w.x + q['off'][0], w.y + q['off'][1])); C.of.append(p)
            for t3 in f: F.append(tuple(base + i for i in (t3 if q['face'] > 0 else reversed(t3))))
            for e, _p in q['edges']: k = f'{p}.{e}'; at[k] = [new[i] for i in at[k]]
        for a, b, turn in C.seams:
            for i, j in zip(at[a], reversed(at[b]) if turn else at[b]):
                if i != j: S.append((i, j))
        def run(L):
            ids = []
            for q in L:
                n, s, t = q if isinstance(q, tuple) else (q, 0, 1); k = at[n]; m = len(k) - 1; k = k[round(min(s, t) * m):round(max(s, t) * m) + 1]; k = k[::-1] if s > t else k; ids += k[1:] if ids else k
            d = [0.0]
            for i, j in zip(ids, ids[1:]): d.append(d[-1] + math.dist(UV[i], UV[j]) if C.of[i] == C.of[j] else d[-1])
            return ids, [x / (d[-1] or 1) for x in d]
        for a, b in C.chains:
            (ia, da), (ib, db) = run(a), run(b); S += [(ia[min(range(len(da)), key=lambda k: abs(da[k] - x))], i) for i, x in zip(ib, db)]
        me = bpy.data.meshes.new(name); me.from_pydata(V, S, F); me.update(); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); C.at, C.uv, C.sewn, C.flatfaces = at, UV, S, F
        o.shape_key_add(name='Basis'); k = o.shape_key_add(name='flat'); k.data.foreach_set('co', [c for u, v in UV for c in (u, v, 0.0)]); k.value = 0; return o


def collider(o, thick=0.003, grip=30):
    o.modifiers.new('hard', 'COLLISION'); c = o.collision; c.thickness_outer = thick; c.thickness_inner = 0.02; c.cloth_friction = grip; c.damping = 0.4; return o


KEEP = Path(os.environ.get('ROOMLIB') or Path(__file__).resolve().parents[3] / 'lib') / 'cloth'      # how cloth has settled, so that it has to fall only once
KINDS = {      # how a cloth behaves: weight (kg for each point), how hard it is to stretch, to shear and to bend
    'cotton': dict(mass=0.25, tension=20, shear=8, bend=0.10), 'silk': dict(mass=0.16, tension=15, shear=2, bend=0.01), 'wool': dict(mass=0.45, tension=26, shear=10, bend=0.9), 'knit': dict(mass=0.42, tension=11, shear=2.5, bend=0.06), 'denim': dict(mass=0.45, tension=34, shear=20, bend=1.4), 'jersey': dict(mass=0.28, tension=11, shear=3, bend=0.03), 'nylon': dict(mass=0.30, tension=20, shear=6, bend=0.16)}


def settle(o, frames=80, kind='cotton', pins=None, near=0.003, selfnear=0.0035, quality=8, sew=30.0, air=1.0, pressure=0, each=None, **more):
    # lets time pass. pins: the points that are held, or how firmly each is (0 to 1); each(frame): called before every picture (to move a hanger or a wall). It is done once: the settled shape is kept under a name made of all it depends on
    k = dict(KINDS[kind]); k.update(more); co = np.empty(len(o.data.vertices) * 3, 'f4'); o.data.vertices.foreach_get('co', co); q = hashlib.md5(); [q.update(repr(v).encode()) for v in (len(o.data.edges), frames, sorted(k.items()), sorted(pins.items() if isinstance(pins, dict) else pins or []), near, selfnear, quality, sew, air, pressure)]; q.update(np.round(co, 4).tobytes()); q.update(b''.join(np.round(np.array([v.co for v in c.data.vertices], 'f4'), 4).tobytes() for c in bpy.data.objects if any(m.type == 'COLLISION' for m in c.modifiers))); known = KEEP / (o.name.split('.')[0] + '_' + q.hexdigest()[:12] + '.npy')
    if known.exists(): me = o.data.copy(); q = np.load(known); w = bpy.data.objects.new('settled', me); w.shape_key_clear(); me.vertices.foreach_set('co', q.ravel()); me.update(); bpy.data.objects.remove(w); return me
    m = o.modifiers.new('cloth', 'CLOTH'); s, c = m.settings, m.collision_settings; s.quality = quality; s.mass = k['mass']; s.air_damping = air
    s.tension_stiffness = s.compression_stiffness = k['tension']; s.shear_stiffness = k['shear']; s.bending_stiffness = k['bend']; s.tension_damping = s.compression_damping = 5; s.shear_damping = 5; s.bending_damping = 0.6; s.use_sewing_springs = True; s.sewing_force_max = sew; s.rest_shape_key = o.data.shape_keys.key_blocks['flat'] if o.data.shape_keys else None
    if pressure: s.use_pressure = True; s.uniform_pressure_force = pressure
    if pins:
        g = o.vertex_groups.new(name='pin'); [g.add([i], w, 'REPLACE') for i, w in (pins.items() if isinstance(pins, dict) else ((i, 1.0) for i in pins))]; s.vertex_group_mass = 'pin'; s.pin_stiffness = 5
    c.use_collision = True; c.distance_min = near; c.collision_quality = 4; c.friction = 12; c.use_self_collision = selfnear > 0; c.self_distance_min = max(0.001, selfnear); c.self_friction = 3
    sc = bpy.context.scene; sc.frame_start, sc.frame_end = 1, frames; m.point_cache.frame_start, m.point_cache.frame_end = 1, frames
    for f in range(1, frames + 1):
        if each: each(f)
        sc.frame_set(f)
    me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); me.vertices.foreach_get('co', co); KEEP.mkdir(parents=True, exist_ok=True); np.save(known, co.reshape(-1, 3)); return me


def finish(C, me, name, mats, fine=1, calm=2, still=()):      # the seams closed for good, picture coordinates as it was cut; then every triangle is parted into smaller ones on a smooth surface, so that folds are round. calm: how often the smallest crumples are evened out before that
    P = np.empty(len(me.vertices) * 3); me.vertices.foreach_get('co', P); P = P.reshape(-1, 3); par = list(range(len(P)))
    def root(i):
        while par[i] != i: par[i] = par[par[i]]; i = par[i]
        return i
    for a, b in C.sewn: par[root(a)] = root(b)
    G = {}; [G.setdefault(root(i), []).append(i) for i in range(len(P))]; new = {}; V = []
    for g in G.values():
        for i in g: new[i] = len(V)
        V.append(P[g].mean(0))
    F, W, O, names = [], [], [], list(C.panels)
    for f in C.flatfaces:
        t = [new[i] for i in f]
        if len(set(t)) == 3: F.append(t); W.append([C.uv[i] for i in f]); O.append(names.index(C.of[f[0]]))
    V = np.array(V); nb = [set() for _ in V]; edge = {}
    for t in F:
        for a, b in ((0, 1), (1, 2), (2, 0)): nb[t[a]].add(t[b]); nb[t[b]].add(t[a]); k = (min(t[a], t[b]), max(t[a], t[b])); edge[k] = edge.get(k, 0) + 1
    rim = {i for k, n in edge.items() if n == 1 for i in k} | {new[i] for i in still}; nb = [list(n) for n in nb]
    for _ in range(calm): V = np.array([v if i in rim or not nb[i] else v * 0.62 + V[nb[i]].mean(0) * 0.38 for i, v in enumerate(V)])
    q = bpy.data.meshes.new(name); q.from_pydata([tuple(v) for v in V], [], F); u = q.uv_layers.new(name='uv'); u.data.foreach_set('uv', [c for w in W for p in w for c in p]); q.attributes.new('panel', 'INT', 'FACE').data.foreach_set('value', O)
    for m in (mats if isinstance(mats, (list, tuple)) else [mats]): q.materials.append(m)
    q.polygons.foreach_set('use_smooth', [True] * len(q.polygons)); q.update(); o = bpy.data.objects.new(name, q); bpy.context.scene.collection.objects.link(o); C.new = new; C.coarse = [Vector(v) for v in V]
    if still:      # (the ridge on top of the hanger stays as sharp as it is, or the cloth would sink into it)
        s = {new[i] for i in still}; k = q.attributes.new('crease_edge', 'FLOAT', 'EDGE'); [setattr(k.data[e.index], 'value', 1.0) for e in q.edges if e.vertices[0] in s and e.vertices[1] in s]
    if fine: m = o.modifiers.new('fine', 'SUBSURF'); m.levels = m.render_levels = fine; m.uv_smooth = 'PRESERVE_BOUNDARIES'; m.boundary_smooth = 'ALL'; dg = bpy.context.evaluated_depsgraph_get(); q = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); o.data = q
    return o


def clear(o, hard, gap=0.0045):      # out of what it lies on
    me = hard.data; T = BVHTree.FromPolygons([hard.matrix_basis @ v.co for v in me.vertices], [tuple(p.vertices) for p in me.polygons])
    for _ in range(2):
        for v in o.data.vertices:
            q, n, _i, d = T.find_nearest(v.co, 0.035)
            if q is not None and (h := (v.co - q).dot(n)) < gap: v.co += n * (gap - h)
    o.data.update(); return o


class Skin:      # the finished cloth, found again by where a spot was when it was still flat: so that pockets, strips, collars and buttons can be laid on it
    def __init__(S, C, o):
        S.C, S.o = C, o; me = o.data; me.update(); S.co = [v.co.copy() for v in me.vertices]; S.no = [v.normal.copy() for v in me.vertices]; S.tree, S.tri = {}, {}; names = list(C.panels); by = {p: [] for p in names}; of = me.attributes['panel'].data; uv = me.uv_layers['uv'].data
        for p in me.polygons:
            n, off = names[of[p.index].value], C.panels[names[of[p.index].value]]['off']; L = list(p.loop_indices)
            for k in range(1, len(L) - 1): t = (L[0], L[k], L[k + 1]); by[n].append(([Vector((uv[l].uv[0] - off[0], uv[l].uv[1] - off[1], 0)) for l in t], [me.loops[l].vertex_index for l in t]))
        for n, F in by.items(): S.tri[n] = F; S.tree[n] = BVHTree.FromPolygons([w for t, _i in F for w in t], [(3 * k, 3 * k + 1, 3 * k + 2) for k in range(len(F))])

    def at(S, panel, u, v, lift=0.0):      # -> where that spot of the cloth is now, and which way it faces
        hit = S.tree[panel].find_nearest(Vector((u, v, 0))); w, n = S.tri[panel][hit[2]]; a, b, c = w; p = Vector((u, v, 0)); d = (b - a).cross(c - a).z or 1e-12; k = ((b - p).cross(c - p).z / d, (c - p).cross(a - p).z / d, (a - p).cross(b - p).z / d)
        q = sum((S.co[i] * t for i, t in zip(n, k)), Vector()); m = sum((S.no[i] * t for i, t in zip(n, k)), Vector()).normalized(); return q + m * lift, m

    def patch(S, panel, outline, mat, lift=0.0022, e=0.012, name='patch', off=(5, 5), rim=True, puff=0.0, seed=2):      # a piece of cloth sewn on: its outline on the flat panel, counterclockwise
        C = Cut(e, seed); C.panel('p', [('e%d' % i, [a, b]) for i, (a, b) in enumerate(zip(outline, outline[1:] + outline[:1]))], lambda u, v: (u, v, 0), off); o = C.mesh(name); o.shape_key_clear(); me = o.data; P = np.array(outline, float); a, b = P, np.roll(P, -1, 0); d = b - a; L2 = (d ** 2).sum(1); V = []
        for v in me.vertices:
            u, w = v.co.x, v.co.y; t = np.clip(((np.array([u, w]) - a) * d).sum(1) / L2, 0, 1); r = float(np.sqrt(((np.array([u, w]) - (a + t[:, None] * d)) ** 2).sum(1)).min()); V.append(S.at(panel, u, w, (lift(u, w) if callable(lift) else lift) + puff * min(1, r / 0.012))[0])
        F = [tuple(p.vertices) for p in me.polygons]; uv = [C.uv[i] for i in range(len(V))]
        if rim:      # its edge goes down to the cloth
            E = {}
            for f in F:
                for i in range(3): k = (f[i], f[(i + 1) % 3]); E.pop((k[1], k[0]), None) if (k[1], k[0]) in E else E.__setitem__(k, 1)
            low = {}
            for i, j in E:
                for q in (i, j):
                    if q not in low: u, w = me.vertices[q].co.x, me.vertices[q].co.y; low[q] = len(V); V.append(S.at(panel, u, w, -0.0008)[0]); uv.append((uv[q][0], uv[q][1] - 0.003))
                F.append((j, i, low[i], low[j]))
        q = solid(name, V, F, uv, mat); n = [S.at(panel, v.co.x, v.co.y)[1] for v in me.vertices]; bpy.data.objects.remove(o)
        if sum(p.normal.dot(n[p.vertices[0]]) for p in q.data.polygons if p.vertices[0] < len(n)) < 0: q.data.flip_normals()      # (on the back, and on one of the sleeves, the panel is seen from its other side)
        return q

    def line(S, panel, pts, lift=0.001, e=0.01): return [S.at(panel, *p, lift)[0] for p in spaced(pts, max(2, round(length(pts) / e)))]


def above(g, objs, lift=0.0012):      # after the cloth has been thinned: what lies on it is lifted out of it again where the two cross
    me = g.data; T = BVHTree.FromPolygons([v.co for v in me.vertices], [tuple(p.vertices) for p in me.polygons])
    for o in objs:
        for v in o.data.vertices:
            q, n, _i, d = T.find_nearest(v.co, 0.03)
            if q is not None and v.index not in o.get('low', ()):
                h = (v.co - q).dot(n)
                if h < lift: v.co += n * (lift - h)
        o.data.update()


def flatten(o, half=0.030, soft=0.045, wave=0.0, seed=1, top=-0.05):      # pressed between its neighbors on the rail
    r = random.Random(seed); a, b, c = r.uniform(0, 6), r.uniform(5, 9), r.uniform(0, 6)
    for v in o.data.vertices:
        p = v.co; k = min(1, max(0, (top - p.z) / 0.06)); p.y += (half * math.tanh(p.y / soft) - p.y) * k + wave * k * math.sin(p.z * b + a) * math.sin(p.x * 5 + c) * min(1, -p.z)
    o.data.update(); return o


def solid(name, V, F, uv, mat, smooth=True):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in V], [], F); u = me.uv_layers.new(name='uv')
    for p in me.polygons:
        for li in p.loop_indices: u.data[li].uv = uv[me.loops[li].vertex_index]
    me.materials.append(mat); me.polygons.foreach_set('use_smooth', [smooth] * len(me.polygons)); me.update(); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    if smooth: me.set_sharp_from_angle(angle=math.radians(50))
    return o


def hems(o, edges, thick=0.0024, deep=0.018):      # cloth has two sides and a turned-in edge: from each open edge a strip goes inward and a little way up again
    bm = bmesh.new(); bm.from_mesh(o.data); bm.verts.ensure_lookup_table(); uv = bm.loops.layers.uv.active; bm.normal_update(); no = {v: v.normal.copy() for v in bm.verts}
    E = [e for e in bm.edges if e.is_boundary and (edges is None or edges(e))]; low, up = {}, {}
    def inward(v):      # into the cloth, away from the edge
        d = Vector()
        for e in v.link_edges:
            if not e.is_boundary: d += (e.other_vert(v).co - v.co).normalized()
        d -= no[v] * d.dot(no[v]); return d.normalized() if d.length > 1e-6 else d
    V = {v for e in E for v in e.verts}; dirs = {v: inward(v) for v in V}
    for v in V: low[v] = bm.verts.new(v.co - no[v] * thick); up[v] = bm.verts.new(v.co - no[v] * thick * 1.6 + dirs[v] * deep) if deep else None
    for e in E:
        f = e.link_faces[0]; l = next(l for l in f.loops if l.edge == e); a, b = l.vert, l.link_loop_next.vert; ua, ub = l[uv].uv.copy(), l.link_loop_next[uv].uv.copy()
        for q, w in (((b, a, low[a], low[b]), (ub, ua, ua, ub)), ((low[b], low[a], up[a], up[b]), (ub, ua, ua, ub)))[:2 if deep else 1]:
            try: g = bm.faces.new(q)
            except ValueError: continue
            g.smooth = True; g.material_index = f.material_index
            for lo, c in zip(g.loops, w): lo[uv].uv = c
    bm.to_mesh(o.data); bm.free(); o.data.update(); return o


def join(name, objs):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]; bpy.ops.object.join(); o = bpy.context.view_layer.objects.active; o.name = name; o.data.name = name; return o


def thin(o, tris):      # fewer triangles, where the cloth is flat; how it is shaded stays as it was
    n = sum(len(p.vertices) - 2 for p in o.data.polygons)
    if n <= tris: return o
    ref = o.copy(); ref.data = o.data.copy(); bpy.context.scene.collection.objects.link(ref); m = o.modifiers.new('d', 'DECIMATE'); m.ratio = tris / n; m.use_collapse_triangulate = True; t = o.modifiers.new('n', 'DATA_TRANSFER'); t.object = ref; t.use_loop_data = True; t.data_types_loops = {'CUSTOM_NORMAL'}; t.loop_mapping = 'POLYINTERP_NEAREST'
    me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); o.modifiers.clear(); o.data = me; bpy.data.objects.remove(ref); return o


def lighter(o, tris):      # the same for things of many parts: where two materials meet the line between them stays, and straps, laces and cords are thinned far less than what is wide
    me = o.data
    if sum(len(p.vertices) - 2 for p in me.polygons) <= tris: return o
    bm = bmesh.new(); bm.from_mesh(me); nl = bm.verts.layers.float_vector.new('n0'); sums = {}; cn = me.corner_normals
    for l in me.loops: sums[l.vertex_index] = sums.get(l.vertex_index, Vector()) + cn[l.index].vector
    for v in bm.verts: v[nl] = sums.get(v.index, v.normal).normalized()
    bmesh.ops.split_edges(bm, edges=[e for e in bm.edges if len({f.material_index for f in e.link_faces}) > 1]); bm.faces.ensure_lookup_table(); part = [-1] * len(bm.faces); kinds = []; bm.faces.index_update()
    for f in bm.faces:
        if part[f.index] >= 0: continue
        k = len(kinds); L = [f]; part[f.index] = k; lo, hi, area, n = list(f.verts[0].co), list(f.verts[0].co), 0.0, 0
        while L:
            q = L.pop(); area += q.calc_area(); n += len(q.verts) - 2
            for v in q.verts:
                for i in range(3): lo[i] = min(lo[i], v.co[i]); hi[i] = max(hi[i], v.co[i])
            for e in q.edges:
                for g in e.link_faces:
                    if part[g.index] < 0: part[g.index] = k; L.append(g)
        kinds.append((area / (math.dist(lo, hi) + 1e-6) < 0.035, n))
    n = sum(m for s, m in kinds if s); share = min(1.0, max(0.40, 0.35 * tris / n)) if n else 0; out = []
    for slim in (True, False):
        b = bm.copy(); b.faces.ensure_lookup_table(); bmesh.ops.delete(b, geom=[f for f in b.faces if kinds[part[f.index]][0] != slim], context='FACES')
        if not len(b.faces): b.free(); continue
        l2 = b.verts.layers.float_vector['n0']; N = [Vector(v[l2]).normalized() for v in b.verts]; b.verts.layers.float_vector.remove(l2); m = bpy.data.meshes.new('part'); b.to_mesh(m); b.free(); [m.materials.append(x) for x in me.materials]; m.normals_split_custom_set_from_vertices(N); q = bpy.data.objects.new('part', m); bpy.context.scene.collection.objects.link(q); out.append(thin(q, int(n * share) if slim else max(300, tris - int(n * share))))
    bm.free(); bpy.data.objects.remove(o); return join('prop', out) if len(out) > 1 else out[0]


def shade(K, o, reach=0.16, rays=40, low=0.30, between=0.0, seed=1):      # how much of the light around gets to each point: folds and the inside are darker. between: the neighbors on the rail stand that far away before and behind, and only what reaches out from between them is lit in full
    me = o.data; T = BVHTree.FromPolygons([v.co for v in me.vertices], [tuple(p.vertices) for p in me.polygons]); r = random.Random(seed); D = []
    for i in range(rays): z = 1 - (i + 0.5) / rays; a = i * 2.399963; q = math.sqrt(1 - z * z); D.append(Vector((q * math.cos(a), q * math.sin(a), z)))
    wide = {}; out = []
    if between:      # the outline of its neighbors: how far they reach to each side at each height
        for v in me.vertices: k = round(v.co.z / 0.03); a, b = wide.get(k, (0, 0)); wide[k] = (min(a, v.co.x), max(b, v.co.x))
    on = [[] for _ in me.vertices]
    for g in me.polygons: [on[i].append(g.normal) for i in g.vertices]
    def light(co, n):
        q = n.to_track_quat('Z', 'Y'); p = co + n * 0.0015; s = w = 0
        for d in D:
            u = q @ d; w += d.z; hit = T.ray_cast(p, u, reach)
            if hit[0] is not None: s += d.z * 0.5 * hit[3] / reach; continue
            if between and abs(u.y) > 0.05:
                t = ((between if u.y > 0 else -between) - p.y) / u.y
                if t < 0: continue
                x, z = p.x + u.x * t, p.z + u.z * t; a = wide.get(round(z / 0.03))
                if a and a[0] < x < a[1]: s += d.z * 0.10; continue
            s += d.z
        return s / w
    for v in me.vertices:      # (a point on an edge counts for the side of it that gets more: a hem is not dark because its inside is)
        n = v.normal; edge = [q for q in on[v.index] if q.dot(n) < 0.72]; out.append(low + (1 - low) * min(1, max(light(v.co, q) for q in [n] + edge[:6]) * 1.08))
    # evened out a little from point to point
    nb = [[] for _ in out]
    for e in me.edges: a, b = e.vertices; nb[a].append(b); nb[b].append(a)
    for _ in range(2): out = [0.5 * c + 0.5 * sum(out[j] for j in n) / len(n) if n else c for c, n in zip(out, nb)]
    it = iter(out); K.tone(o, lambda x, y, z: next(it)); return o
