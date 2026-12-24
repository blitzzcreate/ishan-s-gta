# soft.py: cloth that has really fallen into place: Blender's cloth reckons how a blanket lies, a sheet wrinkles, a pillow is pressed. Everything is a grid of points while it falls (fine), and is
# thinned to every second or fourth point afterwards, keeping the light of the fine one (its normals), so that few triangles look like many.
import bpy, math, time
import numpy as np
from mathutils import Vector, Matrix


class Grid:      # a piece of cloth nx x ny squares; p: its points [(nx + 1) * (ny + 1), 3], row by row
    def __init__(g, w, d, nx, ny, at=(0, 0, 0), turn=0.0):
        g.w, g.d, g.nx, g.ny = w, d, nx, ny; u, v = np.meshgrid(np.linspace(-w / 2, w / 2, nx + 1), np.linspace(-d / 2, d / 2, ny + 1)); a = math.radians(turn); g.u, g.v = u.ravel(), v.ravel()
        g.p = np.stack([at[0] + g.u * math.cos(a) - g.v * math.sin(a), at[1] + g.u * math.sin(a) + g.v * math.cos(a), np.full(g.u.shape, float(at[2]))], 1)

    def faces(g): n = g.nx + 1; i = (np.arange(g.ny)[:, None] * n + np.arange(g.nx)[None, :]).ravel(); return np.stack([i, i + 1, i + n + 1, i + n], 1)
    def square(g, a): return a.reshape(g.ny + 1, g.nx + 1, -1)
    def normals(g): q = g.square(g.p); n = np.cross(np.gradient(q, axis=1), np.gradient(q, axis=0)); return (n / np.maximum(1e-9, np.linalg.norm(n, axis=2, keepdims=True))).reshape(-1, 3)


def mesh(name, V, F):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(map(float, v)) for v in V], [], [tuple(map(int, f)) for f in F]); me.update(); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o


def box(name, x0, y0, z0, x1, y1, z1, r=0.04, seg=4):      # a plain body with round edges for things to fall on
    o = mesh(name, [(x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)])
    if r: m = o.modifiers.new('b', 'BEVEL'); m.width = r; m.segments = seg
    return o


def solid(o, thick=0.006, rub=8.0): o.modifiers.new('hit', 'COLLISION'); c = o.collision; c.thickness_outer = thick; c.thickness_inner = 0.02; c.cloth_friction = rub; c.damping = 0.6; return o      # something the cloth lies on


# lets one piece fall: weight (kg/m2), stiff (how it resists folding), stretch, own: whether it lies on itself, puff: air in it (pillows), grow: how much bigger it is than it was cut (it wrinkles), hold: f(frame) -> {point: [x, y, z]} that are led by hand
def fall(V, F, frames=80, weight=0.35, stiff=1.5, stretch=18, own=True, puff=0.0, grow=0.0, gap=0.006, quality=8, hold=None, drag=1.2, name='cloth', say=True):
    t = time.time(); sc = bpy.context.scene; o = mesh(name, V, F); sc.frame_start, sc.frame_end = 1, frames
    if hold:      # (the points in hand follow the shape the mesh is given from frame to frame)
        first = hold(1); g = o.vertex_groups.new(name='held'); g.add([int(i) for i in first], 1.0, 'REPLACE'); o.shape_key_add(name='Basis')
        for f in range(1, frames + 1, 4):
            k = o.shape_key_add(name='h%d' % f)
            for i, p in hold(f).items(): k.data[int(i)].co = p
            for ff, val in ((f - 4, 0.0), (f, 1.0), (f + 4, 0.0)): k.value = val; k.keyframe_insert('value', frame=ff)
    m = o.modifiers.new('cloth', 'CLOTH'); s = m.settings; q = m.collision_settings; s.quality = quality; s.mass = weight; s.tension_stiffness = s.compression_stiffness = stretch; s.shear_stiffness = stretch * 0.5; s.bending_stiffness = stiff; s.tension_damping = s.compression_damping = 8; s.air_damping = drag
    s.shrink_min = -grow; q.distance_min = gap; q.collision_quality = 4; q.use_self_collision = own; q.self_distance_min = gap; q.self_friction = 6
    if hold: s.vertex_group_mass = 'held'; s.pin_stiffness = 60
    if puff: s.use_pressure = True; s.uniform_pressure_force = puff
    m.point_cache.frame_start, m.point_cache.frame_end = 1, frames
    for f in range(1, frames + 1): sc.frame_set(f)
    e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); me = e.to_mesh(); P = np.empty(len(me.vertices) * 3); me.vertices.foreach_get('co', P); P = P.reshape(-1, 3).copy(); e.to_mesh_clear(); bpy.data.objects.remove(o); sc.frame_set(1)
    if say: print('  %s: %d points, %d frames, %.1f s, from %.2f to %.2f high' % (name, len(P), frames, time.time() - t, P[:, 2].min(), P[:, 2].max()))
    return P


# two squares sewn round the edge and blown up, dropped (tip: leaning back by so many degrees, against whatever stands behind) -> points, faces, uv (the upper side in the left half of the picture, the lower in the right)
def pillow(w, d, n=26, at=(0, 0, 0), tip=0.0, turn=0.0, puff=3.2, frames=50, **more):
    m = max(8, round(n * d / w)); idx = {}; V, F, U = [], [], []
    for s in (1, -1):
        for j in range(m + 1):
            for i in range(n + 1):
                if s < 0 and (i in (0, n) or j in (0, m)): idx[s, i, j] = idx[1, i, j]; continue
                x, y = i / n - 0.5, j / m - 0.5; a, b = abs(2 * x), abs(2 * y); idx[s, i, j] = len(V); V.append((x * w * (1 - 0.09 * b * b * a ** 6), y * d * (1 - 0.09 * a * a * b ** 6), s * 0.012 * (1 - a ** 4) * (1 - b ** 4)))
        for j in range(m):
            for i in range(n):
                q = [idx[s, i, j], idx[s, i + 1, j], idx[s, i + 1, j + 1], idx[s, i, j + 1]]; u = [(i / n, j / m), ((i + 1) / n, j / m), ((i + 1) / n, (j + 1) / m), (i / n, (j + 1) / m)]
                F.append(q if s > 0 else q[::-1]); U.append([(a * 0.5 if s > 0 else 0.5 + a * 0.5, b) for a, b in (u if s > 0 else u[::-1])])
    R = Matrix.Translation(at) @ Matrix.Rotation(math.radians(turn), 4, 'Z') @ Matrix.Rotation(math.radians(tip), 4, 'X'); V = [tuple(R @ Vector(v)) for v in V]
    more = dict(dict(weight=0.25, stiff=0.6, stretch=14, own=False, name='pillow'), **more); return fall(V, F, frames=frames, puff=puff, **more), np.array(F), np.array(U)


def smooth_normals(P, F):
    n = np.zeros_like(P); q = P[F]; a = np.cross(q[:, 2] - q[:, 0], q[:, 3] - q[:, 1])
    for k in range(4): np.add.at(n, F[:, k], a)
    return n / np.maximum(1e-9, np.linalg.norm(n, axis=1, keepdims=True))


def lay(K, name, P, F, mat, uv, normals=None, thick=0.0, col='shell', back=None):      # points and four-sided faces with picture coordinates per corner -> a thing of the room; thick: a second side under it, closed at the rim (back: the picture coordinates of that)
    P, F, uv = np.asarray(P, float), np.asarray(F), np.asarray(uv, float); back = uv if back is None else np.asarray(back, float); ids, F = np.unique(F, return_inverse=True); P, F, normals = P[ids], F.reshape(-1, 4), None if normals is None else normals[ids]      # (points that no face uses have fallen through the floor)
    N = smooth_normals(P, F) if normals is None else normals; V, FF, U, X = [P], [F], [uv], [N[F]]
    if thick:
        n = len(P); V.append(P - N * thick); FF.append(F[:, ::-1] + n); U.append(back[:, ::-1]); X.append(-N[F][:, ::-1]); E = {(int(F[f, k]), int(F[f, (k + 1) % 4])): (f, k) for k in range(4) for f in range(len(F))}; R, RU, RX = [], [], []
        for (a, b), (f, k) in E.items():
            if (b, a) in E: continue
            d = np.cross(P[b] - P[a], N[a]); d /= max(1e-9, np.linalg.norm(d)); ua, ub = uv[f][k], uv[f][(k + 1) % 4]; R.append((b, a, a + n, b + n)); RU.append([ub, ua, ua, ub]); RX.append([(d + N[b]) / 1.42, (d + N[a]) / 1.42, (d - N[a]) / 1.42, (d - N[b]) / 1.42])
        FF.append(np.array(R)); U.append(np.array(RU, float)); X.append(np.array(RX, float))
    V, FF, U, X = np.concatenate(V), np.concatenate(FF), np.concatenate(U), np.concatenate(X); o = K.add(name, V, [tuple(map(int, f)) for f in FF], mat, smooth=True, col=col, uv=False); u = o.data.uv_layers.new(name='uv'); u.data.foreach_set('uv', U.reshape(-1).astype('f4')); o.data.normals_split_custom_set(X.reshape(-1, 3).astype('f4')); return o


def thin(g, step):      # every step-th point of a grid -> a smaller grid, and the normals of the fine one at its points
    n = g.square(g.normals())[::step, ::step].reshape(-1, 3); q = Grid(g.w, g.d, g.nx // step, g.ny // step); q.p = g.square(g.p)[::step, ::step].reshape(-1, 3); return q, n


def patches(g, k, rnd, cells=4, inset=0.012, pick=None):      # picture coordinates of a patchwork: k squares of the grid a side to one patch, each patch a random one of cells x cells little pictures, turned at random
    U = np.empty((g.nx * g.ny, 4, 2)); pi = {}
    for j in range(g.ny):
        for i in range(g.nx):
            a, b = i // k, j // k
            while (a, b) not in pi:
                c = pick(a, b) if pick else rnd.randrange(cells * cells)
                if pick or c not in (pi.get((a - 1, b), (-1,))[0], pi.get((a, b - 1), (-1,))[0]): pi[a, b] = (c, rnd.randrange(4))
            c, r = pi[a, b]; s, t, e = (i % k) / k, (j % k) / k, 1 / k
            for m, (x, y) in enumerate(((s, t), (s + e, t), (s + e, t + e), (s, t + e))):
                for _ in range(r): x, y = 1 - y, x
                x, y = inset + x * (1 - 2 * inset), inset + y * (1 - 2 * inset); U[j * g.nx + i, m] = ((c % cells + x) / cells, (c // cells + y) / cells)
    return U


def flat(g, scale=1.0, off=(0, 0)): q = g.square(np.stack([g.u, g.v], 1)); return np.stack([q[:-1, :-1], q[:-1, 1:], q[1:, 1:], q[1:, :-1]], 2).reshape(-1, 4, 2) * scale + np.array(off)      # ... of a plain cloth: in meters


def cull(o, far=0.7, rays=28, seed=1, also=()):      # takes away the faces nobody can ever see: from their middle no way leads out into the room (also: other things that are in the way) -> how many are gone. The light on what stays is the light it had
    from mathutils.bvhtree import BVHTree; from kit import arrays, meld
    V, F = [], []
    for q in [o] + list(also): n = len(V); V += [q.matrix_world @ v.co for v in q.data.vertices]; F += [tuple(i + n for i in f.vertices) for f in q.data.polygons]
    tree = BVHTree.FromPolygons(V, F); r = np.random.default_rng(seed); D = r.normal(size=(rays, 3)); D /= np.linalg.norm(D, axis=1, keepdims=True); D = [Vector(d) for d in D]; M = o.matrix_world; R = M.to_3x3(); see = np.zeros(len(o.data.polygons), bool)
    for f in o.data.polygons:
        n = (R @ f.normal).normalized(); at = [M @ f.center + n * 0.0015]
        if f.area > 0.003: at += [M @ o.data.vertices[i].co.lerp(f.center, 0.05) + n * 0.0015 for i in f.vertices] + [M @ o.data.vertices[i].co.lerp(o.data.vertices[j].co, 0.5).lerp(f.center, 0.05) + n * 0.0015 for i, j in f.edge_keys]      # (of a large one also its corners and edges)
        for c in at:
            for d in [n] + D:
                e = d if d.dot(n) > 0 else -d
                if e.dot(n) < 0.05 or e.z < -0.35: continue
                h = tree.ray_cast(c, e, far)
                while h[0] is not None and h[2] == f.index: h = tree.ray_cast(h[0] + e * 1e-4, e, far)      # (a bent face lies a little above its own middle: that does not hide it)
                if h[0] is None: see[f.index] = True; break
            if see[f.index]: break
    a = arrays(o.data); at = np.repeat(see, a['n']); ids, v = np.unique(a['v'][at], return_inverse=True); b = dict(co=a['co'][ids], n=a['n'][see], v=v.astype('i4').ravel(), nor=a['nor'][at], uv=a['uv'][at], mi=a['mi'][see], tone=a['tone'][ids], piece=a['piece'][see]); o.data = meld([(b, list(o.data.materials))], o.data.name); return int((~see).sum())
