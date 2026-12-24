# Parts that rooms have built in: boards and panels, moldings, doors, windows between rooms, arches, benches, booths, counters, shelves, ducts, lamp tracks, and the small fixtures on walls and ceilings.
# A thing is made in a place of its own (At): x to the right as one stands before it, y away from one into it, z up, its front looking toward -y, just as the props of the library lie in their files.
# Edges are taken off without Blender's modifiers and with as few points as can be (24 for a box): a room has thousands of them, and every point is in the page.
import bpy, math, os, zlib
from mathutils import Vector, Matrix
D2R, TAU = math.pi / 180, math.pi * 2


class At:
    def __init__(A, K, x=0.0, y=0.0, h=180.0, z=0.0, col='shell'):      # h: which way its front looks (180: to the street)
        A.K, A.x, A.y, A.z, A.h, A.col = K, x, y, z, h, col; A.M = Matrix.Translation((x, y, z)) @ Matrix.Rotation((180 - h) * D2R, 4, 'Z')

    def p(A, a, b, c=0.0): return A.M @ Vector((a, b, c))
    def xy(A, a, b): v = A.p(a, b); return [round(v.x, 3), round(v.y, 3)]
    def deg(A, h): return (A.h + h - 180) % 360      # the heading in the room of what looks h here
    def at(A, a, b, h=180.0, c=0.0): v = A.p(a, b, c); return At(A.K, v.x, v.y, A.deg(h), v.z, A.col)      # a place within the place

    # points and faces of this place. nor: a normal for every point (what makes three points at a corner look like a rounded edge); grain: the axis the wood runs along (0 x, 1 y, 2 z): in the pictures of the library it goes up, along v; uv: given ones
    def mesh(A, name, V, F, mat, nor=None, grain=None, smooth=False, uv=None, sharp=35, tone=None):
        K = A.K; me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in V], [], F); me.update(); o = bpy.data.objects.new(name, me); K.col[A.col].objects.link(o)
        for m in (mat if isinstance(mat, (list, tuple)) else [mat]): me.materials.append(m)
        u = me.uv_layers.new(name='uv'); r = K.rnd; oa, ob = (0, 0) if uv else (r.random() * 7, r.random() * 7); base = nor or [None] * len(V)
        def flat(v, n):
            k = max(range(3), key=lambda i: abs(n[i])); i, j = ([q for q in range(3) if q != grain] if k == grain else (3 - grain - k, grain)) if grain is not None else ((1, 2) if k == 0 else (0, 2) if k == 1 else (0, 1)); return v[i] + oa, v[j] + ob
        for p in me.polygons:
            for li in p.loop_indices: i = me.loops[li].vertex_index; u.data[li].uv = uv[i] if uv else flat(V[i], base[i] or p.normal)
        if nor: me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); me.normals_split_custom_set_from_vertices([tuple(n) for n in nor])
        elif smooth: me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); me.set_sharp_from_angle(angle=sharp * D2R)
        if tone: t = me.attributes.new('tone', 'FLOAT', 'POINT'); t.data.foreach_set('value', [min(1.0, max(0.0, v)) for v in tone])      # (0 to 1: a byte in the page)
        me.transform(A.M); me.update(); return o

    def prism(A, name, axis, poly, t0, t1, mat, e=0.003, grain=None, caps=(1, 1)):      # an outline pulled along an axis (0, 1, 2), its edges taken off by e. The outline is in the two other axes, in the order y z, x z, x y
        n = len(poly); P = [Vector((p[0], p[1])) for p in poly]
        if sum(P[i].x * P[(i + 1) % n].y - P[(i + 1) % n].x * P[i].y for i in range(n)) < 0: P.reverse()
        if axis == 1: put = lambda q, t: (q.x, t, q.y)
        elif axis == 0: put = lambda q, t: (t, q.x, q.y)
        else: put = lambda q, t: (q.x, q.y, t)
        V, N, F = [], [], []; flip = axis == 1; d = [(P[(i + 1) % n] - P[i]) for i in range(n)]; L = [v.length for v in d]; d = [v.normalized() for v in d]; out = [Vector((v.y, -v.x)) for v in d]; ee = [min(e, l * 0.4) for l in L]
        vec = lambda q, t: Vector(put(q, t))
        side = []      # for each edge: four points of its flat side
        for i in range(n):
            a, b = P[i] + d[i] * ee[i], P[(i + 1) % n] - d[i] * ee[i]; k = len(V); s = [vec(a, t0 + e * caps[0]), vec(b, t0 + e * caps[0]), vec(b, t1 - e * caps[1]), vec(a, t1 - e * caps[1])]; V += s; N += [vec(out[i], 0) - vec(Vector((0, 0)), 0)] * 4; F.append((k, k + 1, k + 2, k + 3)); side.append(k)
        ends = []
        for c, t in ((0, t0), (1, t1)):
            k = len(V); ends.append(k)
            for i in range(n):
                a, b = out[i - 1], out[i]; q = (a + b); m = q.dot(a); V.append(vec(P[i] - q / (m if abs(m) > 0.2 else 1) * e * caps[c], t)); N.append(vec(Vector((0, 0)), 1 if c else -1) - vec(Vector((0, 0)), 0))
            if caps[c]: F.append(tuple(k + i for i in (range(n) if c else reversed(range(n)))))
        for i in range(n):
            j = (i + 1) % n; a, b = side[i], side[j]; F.append((a + 1, b, b + 3, a + 2))      # the upright edges
            if caps[0]: F.append((ends[0] + i, ends[0] + j, a + 1, a)); F.append((ends[0] + j, b, a + 1))
            if caps[1]: F.append((a + 3, a + 2, ends[1] + j, ends[1] + i)); F.append((a + 2, b + 3, ends[1] + j))
        if flip: F = [tuple(reversed(f)) for f in F]
        if not any(caps): V, N = V[:4 * n], N[:4 * n]
        return A.mesh(name, V, F, mat, nor=N, grain=grain)

    def box(A, name, a0, b0, c0, a1, b1, c1, mat, e=0.003, grain=None, caps=(1, 1)):
        a0, a1, b0, b1, c0, c1 = min(a0, a1), max(a0, a1), min(b0, b1), max(b0, b1), min(c0, c1), max(c0, c1); e = min(e, (a1 - a0) * 0.4, (b1 - b0) * 0.4, (c1 - c0) * 0.4)
        return A.prism(name, 2, [(a0, b0), (a1, b0), (a1, b1), (a0, b1)], c0, c1, mat, e, grain, caps)

    def quad(A, name, pts, mat, uv=None): return A.mesh(name, pts, [tuple(range(len(pts)))], mat, uv=uv)
    def face(A, name, a0, c0, a1, c1, b, mat, uv=None): return A.quad(name, [(a0, b, c0), (a1, b, c0), (a1, b, c1), (a0, b, c1)], mat, uv)      # an upright sheet that looks to the front

    OPEN = ('dome', 'inside', 'shade', 'shade_in', 'in', 'pocket', 'rim', 'well', 'neck', 'foil')      # what has no lid: light has to get out of a lampshade
    def turn(A, name, profile, a, b, c, mat, n=20, axis=2, smooth=40, part=1.0):      # turned on a lathe: [[radius, height], ...]; axis 1: it stands out toward the front (a knob on a door). Its ends are closed, but for those in OPEN
        V, F, m = [], [], len(profile); full = part >= 0.999; k = n if full else n + 1
        for r, h in profile:
            for i in range(k): t = i / n * TAU * part; V.append((a + r * math.cos(t), b + r * math.sin(t), c + h) if axis == 2 else (a + r * math.cos(t), b - h, c + r * math.sin(t)) if axis == 1 else (a + h, b + r * math.cos(t), c + r * math.sin(t)))
        for j in range(m - 1):
            for i in range(n): i2 = (i + 1) % k; f = (j * k + i, j * k + i2, (j + 1) * k + i2, (j + 1) * k + i); F.append(f)
        for j, up in ((0, 0), (m - 1, 1)):
            if profile[j][0] > 1e-4 and full and name not in A.OPEN: F.append(tuple(j * k + i for i in (range(n) if up else reversed(range(n)))))
        return A.mesh(name, V, F, mat, smooth=True, sharp=smooth)

    def pipe(A, name, pts, r, mat, n=8, res=5, cyclic=False, caps=True):      # a tube along points; res: how many pieces from one point to the next, bent smoothly (1: straight)
        P = [Vector(q) for q in pts]; k = len(P)
        if res > 1:
            Q = []; g = lambda i: P[i % k] if cyclic else P[max(0, min(k - 1, i))]
            for i in range(k if cyclic else k - 1):
                a, b, c, d = g(i - 1), g(i), g(i + 1), g(i + 2)
                for j in range(res): t = j / res; Q.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
            P = Q if cyclic else Q + [P[-1]]; k = len(P)
        T = [((P[(i + 1) % k] if cyclic or i < k - 1 else P[i]) - (P[i - 1] if cyclic or i else P[i])).normalized() for i in range(k)]; u = T[0].orthogonal().normalized(); V, F = [], []
        for i in range(k):
            u = (u - T[i] * u.dot(T[i])).normalized(); w = T[i].cross(u); a = (P[i] - P[i - 1]).normalized() if (cyclic or i) else T[i]; f = 1 / max(0.45, a.dot(T[i]))
            rr = r[i * (len(r) - 1) // max(1, k - 1)] if isinstance(r, (list, tuple)) else r
            for j in range(n): t = TAU * j / n; d = u * math.cos(t) + w * math.sin(t); V.append(P[i] + d * rr * (f if res == 1 and 0 < i < k - 1 else 1))
        for i in range(k if cyclic else k - 1):
            for j in range(n): a, b = i * n, ((i + 1) % k) * n; F.append((a + j, a + (j + 1) % n, b + (j + 1) % n, b + j))
        if caps and not cyclic: F += [tuple(reversed(range(n))), tuple(range((k - 1) * n, k * n))]
        return A.mesh(name, V, F, mat, smooth=True, sharp=50)

    # a molding along a line in a plane: profile [[aside, out], ...]: aside to the left of the way it goes as seen from the side the plane looks to (nrm), out toward that side. Corners are mitred
    def mold(A, name, path, nrm, profile, mat, closed=False, grain=None, smooth=30, caps=True):
        P = [Vector(p) for p in path]; Z = Vector(nrm).normalized(); n, m = len(P), len(profile); V, F = [], []; q = [tuple(v) for v in profile] + [(profile[-1][0], 0.0), (profile[0][0], 0.0)]; s = sum(q[i][0] * q[(i + 1) % (m + 2)][1] - q[(i + 1) % (m + 2)][0] * q[i][1] for i in range(m + 2))      # (closed along the wall: a crown bends both ways, its own ends tell nothing)
        if s > 1e-9 or (abs(s) <= 1e-9 and profile[-1][0] < profile[0][0]): profile = profile[::-1]      # (so that it looks away from the wall whichever way it was written down)
        for i, p in enumerate(P):
            a = (p - P[i - 1]).normalized() if (closed or i) else None; b = (P[(i + 1) % n] - p).normalized() if (closed or i < n - 1) else None; a = a or b; b = b or a; na, nb = Z.cross(a), Z.cross(b); q = (na + nb).normalized(); k = 1 / max(0.3, q.dot(na))
            for s, t in profile: V.append(p + q * k * s + Z * t)
        for i in range(n if closed else n - 1):
            for j in range(m - 1): a, b = i * m + j, ((i + 1) % n) * m + j; F.append((a, b, b + 1, a + 1))
        if not closed and caps and m > 2: F += [tuple(range(m)), tuple(reversed(range((n - 1) * m, n * m)))]
        return A.mesh(name, V, F, mat, smooth=True, sharp=smooth, grain=grain)

    def pic(A, slot, a, c, w, h, b=0.0, rough=0.6, glow=0):      # one of the pictures the game draws, its middle at a, c
        return A.quad('slot_' + slot, [(a - w / 2, b, c - h / 2), (a + w / 2, b, c - h / 2), (a + w / 2, b, c + h / 2), (a - w / 2, b, c + h / 2)], A.K.slot(slot, w, h, rough, glow), uv=[(0, 0), (1, 0), (1, 1), (0, 1)])

    # what the kit has, from this place
    def put(A, name, a, b, c=0.0, h=180.0, s=1.0, solid=True, tilt=None, **tag):      # tilt: (degrees about its x, about its y): it leans
        v = A.p(a, b, c); o = A.K.put(name, v.x, v.y, v.z, A.deg(h), s, solid, **tag)
        if tilt: o.rotation_euler = (Matrix.Rotation(o.rotation_euler.z, 3, 'Z') @ Matrix.Rotation(tilt[0] * D2R, 3, 'X') @ Matrix.Rotation(tilt[1] * D2R, 3, 'Y')).to_euler()
        return o
    def lamp(A, kind, a, b, c, aim=None, **k): v = A.p(a, b, c); return A.K.lamp(kind, v.x, v.y, v.z, aim=tuple(A.p(*aim)) if aim else None, **k)
    def mark(A, kind, a, b, c=0.0, h=180.0, **k):
        for q in ('at', 'plate'):
            if q in k: k[q] = A.xy(*k[q])
        v = A.p(a, b, c); A.K.mark(kind, v.x, v.y, v.z, A.deg(h), **k)
    def block(A, a0, b0, a1, b1, z1=1.0, z0=0.0): A.K.solid.append(dict(box=[a0, b0, a1, b1, z1], x=A.x, y=A.y, h=A.h, z=A.z + z0))


def own(K, name, build, **meta):      # something the room makes once and puts many times: build(A) makes it at 0, 0, 0
    if 'prop:' + name in K.kept: return name
    before = set(K.col['shell'].objects); build(At(K)); K.own(name, [o for o in K.col['shell'].objects if o not in before], **meta); return name


# ----------------------------------------------------------------------------- floors, walls and what is in them
def sheet(K, name, x0, y0, x1, y1, z, mat, up=True):      # a flat piece of floor or ceiling
    q = [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)]; return K.add(name, q if up else q[::-1], [(0, 1, 2, 3)], mat)


def wall(A, name, a0, a1, z1, mat, holes=(), z0=0.0, b=0.0, back=None, t=0.0, jamb=None, solid=True):      # an upright wall that looks to the front, with holes: (a0, a1, z0, z1) or (a0, a1, z0, z1, 'arch'): round at the top, z1 its highest point. t: how thick; back: what its other side is made of (None: nobody sees it); jamb: the inside of the holes
    V, F, B = [], [], []; add = lambda f, *q: (f.append(tuple(range(len(V), len(V) + len(q)))), V.extend(q)); H = [tuple(h) for h in holes]; J = []
    for side, y in ((0, b),) + (((1, b + t),) if back else ()):
        G = F if side == 0 else B; f = (lambda *q: add(G, *q)) if side == 0 else (lambda *q: add(G, *reversed(q))); xs = sorted({a0, a1} | {x for h in H for x in h[:2]})
        for x, x2 in zip(xs, xs[1:]):
            up = z0
            for h in sorted((h for h in H if h[0] < x2 - 1e-6 and h[1] > x + 1e-6), key=lambda h: h[2]):
                if h[2] > up + 1e-4: f((x, y, up), (x2, y, up), (x2, y, h[2]), (x, y, h[2]))
                if len(h) > 4:
                    m, r = (h[0] + h[1]) / 2, (h[1] - h[0]) / 2; k = 20; rise = h[5] if len(h) > 5 else r; q = [(m - r * math.cos(math.pi * i / k), h[3] - rise + rise * math.sin(math.pi * i / k)) for i in range(k + 1)]      # (all of it in one piece of the wall: no other hole over or under an arch)
                    for (p0, s0), (p1, s1) in zip(q, q[1:]): f((p0, y, s0), (p1, y, s1), (p1, y, z1), (p0, y, z1))
                    up = z1
                else: up = h[3]
            if up < z1 - 1e-4: f((x, y, up), (x2, y, up), (x2, y, z1), (x, y, z1))
    if t:
        for h in H:
            if len(h) > 4: m, r = (h[0] + h[1]) / 2, (h[1] - h[0]) / 2; rise = h[5] if len(h) > 5 else r; k = 20; q = [(h[0], h[2])] + [(m - r * math.cos(math.pi * i / k), h[3] - rise + rise * math.sin(math.pi * i / k)) for i in range(k + 1)] + [(h[1], h[2])]
            else: q = [(h[0], h[2]), (h[0], h[3]), (h[1], h[3]), (h[1], h[2])] + ([(h[0], h[2])] if h[2] > z0 + 1e-3 else [])
            W, G = [], []
            for x, z in q: W += [(x, b, z), (x, b + t, z)]
            for i in range(len(q) - 1): G.append((2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2))
            A.mesh(name + '_jamb', W, G, jamb or mat, smooth=len(h) > 4, sharp=30)
    n = max((i for f in F for i in f), default=-1) + 1; A.mesh(name, V[:n], F, mat)
    if B: A.mesh(name + '_back', V[n:], [tuple(i - n for i in f) for f in B], back)
    if solid:      # nobody walks through it, but through the holes that go to the floor
        x = a0
        for h in sorted((h for h in H if h[2] < z0 + 0.3 and h[3] > 1.7)):
            if h[0] > x + 0.02: A.block(x, b, h[0], b + max(t, 0.05), z1)
            x = h[1]
        if a1 > x + 0.02: A.block(x, b, a1, b + max(t, 0.05), z1)


CASING = [[0, 0], [0, 0.012], [0.008, 0.02], [0.062, 0.02], [0.07, 0.014], [0.078, 0.014], [0.078, 0]]      # round a door
def casing(A, a0, a1, z1, mat, b=0.0, z0=0.0, prof=CASING, sill=False):      # the frame round an opening
    return A.mold('casing', [(a1, b, z0), (a1, b, z1), (a0, b, z1), (a0, b, z0)], (0, -1, 0), [[-s, t] for s, t in prof], mat, closed=sill)

def arch_casing(A, a0, a1, z1, mat, b=0.0, z0=0.0, prof=CASING, k=20, rise=None):
    m, r = (a0 + a1) / 2, (a1 - a0) / 2; rise = rise or r; q = [(a1, b, z0)] + [(m + r * math.cos(math.pi * i / k), b, z1 - rise + rise * math.sin(math.pi * i / k)) for i in range(k + 1)] + [(a0, b, z0)]
    return A.mold('casing', q, (0, -1, 0), [[-s, t] for s, t in prof], mat)


def beads(A, a0, a1, z0, z1, mat, wide=0.095, b=0.0, deep=0.004, thick=0.012):      # tongue and groove boards, upright: every joint a little V
    n = max(1, round((a1 - a0) / wide)); w = (a1 - a0) / n; V, F, N = [], [], []; g = 0.005; y = b - thick; f = Vector((0, -1, 0)); l, r = Vector((0.62, -0.78, 0)), Vector((-0.62, -0.78, 0))
    def col(x, d, m):
        for z in (z0, z1): V.append((x, y + d, z)); N.append(m)
    for i in range(n + 1):
        x = a0 + i * w
        if i: col(x - g, 0, f); col(x - g, 0, l)
        col(x, deep, f)
        if i < n: col(x + g, 0, r); col(x + g, 0, f)
    for i in range(len(V) // 2 - 1):
        if (V[2 * i][0], V[2 * i][1]) != (V[2 * i + 2][0], V[2 * i + 2][1]): F.append((2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1))
    return A.mesh('beads', V, F, mat, nor=N, grain=2)


def panels(A, a0, a1, z0, z1, mat, cols, rows=((0.1, 0.9),), b=0.0, rail=0.09, raised=True, thick=0.02, mold=0.018, deep=0.012, grain=2):      # paneling in one sheet: cols: how many side by side (or the widths, any unit); rows: [(from, to), ...] as parts of the height
    ws = cols if isinstance(cols, (list, tuple)) else [1] * cols; s = (a1 - a0 - rail) / sum(ws); V, F = [], []; y = b - thick; X = [a0]; x = a0
    def q(*p): F.append(tuple(range(len(V), len(V) + len(p)))); V.extend(p)
    H = z1 - z0; Z = [(z0 + H * r[0], z0 + H * r[1]) for r in rows]; cx = []
    for w in ws: cx.append((x + rail, x + s * w)); x += s * w
    q((a0, y, z0), (a1, y, z0), (a1, y, Z[0][0]), (a0, y, Z[0][0]))
    for i, (u, v) in enumerate(Z): t = Z[i + 1][0] if i + 1 < len(Z) else z1; q((a0, y, v), (a1, y, v), (a1, y, t), (a0, y, t))
    for u, v in Z:
        e = a0
        for l, r in cx + [(a1, a1)]: l > e + 1e-5 and q((e, y, u), (l, y, u), (l, y, v), (e, y, v)); e = r
        for l, r in cx:
            def ring(d0, y0, d1, y1):
                p0, p1 = [(l + d0, y0, u + d0), (r - d0, y0, u + d0), (r - d0, y0, v - d0), (l + d0, y0, v - d0)], [(l + d1, y1, u + d1), (r - d1, y1, u + d1), (r - d1, y1, v - d1), (l + d1, y1, v - d1)]
                for i in range(4): j = (i + 1) % 4; q(p0[i], p0[j], p1[j], p1[i])
            ring(0, y, mold, y + deep); g = mold; f = y + deep
            if raised and min(r - l, v - u) > 0.2: ring(mold, f, mold + 0.012, f); ring(mold + 0.012, f, mold + 0.05, y + 0.003); g, f = mold + 0.05, y + 0.003
            q((l + g, f, u + g), (r - g, f, u + g), (r - g, f, v - g), (l + g, f, v - g))
    return A.mesh('panels', V, F, mat, grain=grain)


SKIRT = [[0, 0.014], [0.1, 0.014], [0.112, 0.006], [0.12, 0]]
RAIL = [[0, 0], [0, 0.012], [0.012, 0.03], [0.034, 0.034], [0.044, 0.026], [0.044, 0]]      # a rail along the wall at the height of the chairs
CROWN = [[0, 0], [0, 0.012], [0.01, 0.014], [0.022, 0.028], [0.05, 0.06], [0.08, 0.085], [0.088, 0.1], [0.1, 0.1]]      # up to the ceiling
def along(A, name, a0, a1, z, prof, mat, b=0.0, grain=0): return A.mold(name, [(a0, b, z), (a1, b, z)], (0, -1, 0), prof, mat, grain=grain)      # a molding along a wall, z: its lower edge


# ----------------------------------------------------------------------------- doors and windows inside
def door(A, a0, a1, z1, mat, metal, frame=None, b=0.0, glass=None, kick=None, lever=True, hinge='l', ajar=0, closer=True, cols=1, rows=((0.09, 0.42), (0.5, 0.93)), plate=None):      # a door in its opening, seen from the front (the leaf lies back a little). glass: a swing door with a round window, so wide
    s = 1 if hinge == 'l' else -1; name = own(A.K, 'door_%x' % zlib.crc32(repr((round(a1 - a0, 3), z1, mat.name, metal.name, bool(glass), kick, lever, s, closer, cols, rows)).encode()), lambda L: leaf(L, a1 - a0, z1, mat, metal, glass, kick, lever, s, closer, cols, rows, plate)); A.at(a0 if s > 0 else a1, b + 0.03, 180).put(name, 0, 0, 0, 180 + s * ajar, solid=False)
    if frame: casing(A, a0, a1, z1, frame, b)
    if not ajar: A.block(a0, b, a1, b + 0.1, z1)


def leaf(L, w, z1, mat, metal, glass, kick, lever, s, closer, cols, rows, plate):      # its hinge at 0, 0; s: -1: it hangs on the right
    x0, x1 = sorted((s * 0.003, s * (w - 0.003))); t = 0.044; e = x1 - 0.065 if s > 0 else x0 + 0.065
    if glass:
        cx, cz, r, k = (x0 + x1) / 2, 1.5, glass, 24; ring = [(cx + r * math.cos(TAU * i / k), cz + r * math.sin(TAU * i / k)) for i in range(k)]; L.box('leaf', x0, 0, 0.008, x1, t, z1 - 0.003, mat, 0.002, 2)
        for y in (-0.001, t + 0.001): q = ring if y < 0 else ring[::-1]; L.mold('port', [(x, y, z) for x, z in q], (0, -1 if y < 0 else 1, 0), [[0.014, 0], [0.014, 0.008], [-0.014, 0.008], [-0.014, 0]], metal, closed=True); L.quad('pane', [(x, y - 0.002 if y < 0 else y + 0.002, z) for x, z in q], L.K.glow('#dfe6e4', 0.55))      # (light behind it)
    else:
        q = [(x0, 0.008), (x1, 0.008), (x1, z1 - 0.003), (x0, z1 - 0.003)]; L.mesh('leaf', [(x, y, z) for x, z in q for y in (0, t)], [(2 * i, 2 * i + 1, 2 * ((i + 1) % 4) + 1, 2 * ((i + 1) % 4)) for i in range(4)], mat, grain=2); panels(L, x0, x1, 0.008, z1 - 0.003, mat, cols, rows, b=0.02, rail=0.11, thick=0.02); panels(L.at((x0 + x1) / 2, t / 2, 0), -(x1 - x0) / 2, (x1 - x0) / 2, 0.008, z1 - 0.003, mat, cols, rows, b=-t / 2 + 0.02, rail=0.11, thick=0.02)
    if kick: [L.box('kick', x0 + 0.03, y - 0.0025, 0.04, x1 - 0.03, y + 0.0025, kick, metal, 0.001) for y in (0, t)]
    if lever:
        for d in (1, -1): y = 0 if d > 0 else t; L.turn('rose', [[0.026, 0], [0.026, 0.006], [0.024, 0.009], [0, 0.009]] if d > 0 else [[0.0, -t - 0.009], [0.024, -t - 0.009], [0.026, -t - 0.006], [0.026, -t]], e, 0, 1.0, metal, 14, 1); L.pipe('lever', [(e, y, 1.0), (e, y - d * 0.05, 1.0), (e - s * 0.02, y - d * 0.056, 1.0), (e - s * 0.12, y - d * 0.054, 1.002)], 0.0085, metal, 8, 3)
    elif not plate: L.box('push', e - 0.045, -0.002, 0.95, e + 0.045, 0, 1.3, metal, 0.001)
    for z in (0.25, z1 / 2, z1 - 0.25): L.turn('hinge', [[0.0, 0], [0.006, 0], [0.006, 0.09], [0, 0.09]], 0, 0.0, z, metal, 8)
    if closer: L.box('closer', *((x0 + 0.05, -0.045, z1 - 0.1, x0 + 0.27, 0, z1 - 0.045) if s > 0 else (x1 - 0.27, -0.045, z1 - 0.1, x1 - 0.05, 0, z1 - 0.045)), metal, 0.004)


def grid_window(A, a0, a1, z0, z1, mat, cols, rows, b=0.0, bar=0.03, deep=0.05, glass=None, frame=0.045):      # a steel window between two rooms: bars, and one sheet of glass
    for q in ((a0, z0, a1, z0 + frame), (a0, z1 - frame, a1, z1), (a0, z0 + frame, a0 + frame, z1 - frame), (a1 - frame, z0 + frame, a1, z1 - frame)): A.box('frame', q[0], b, q[1], q[2], b + deep, q[3], mat, 0.003)
    cs = cols if isinstance(cols, (list, tuple)) else [i / cols for i in range(1, cols)]; rs = rows if isinstance(rows, (list, tuple)) else [i / rows for i in range(1, rows)]
    for c in cs: x = a0 + (a1 - a0) * c; A.box('bar', x - bar / 2, b + 0.006, z0 + frame, x + bar / 2, b + deep - 0.006, z1 - frame, mat, 0.003, caps=(0, 0))
    for r in rs: z = z0 + (z1 - z0) * r; A.box('bar', a0 + frame, b + 0.008, z - bar / 2, a1 - frame, b + deep - 0.008, z + bar / 2, mat, 0.003)
    if glass is not False: A.face('pane', a0 + frame / 2, z0 + frame / 2, a1 - frame / 2, z1 - frame / 2, b + deep / 2, glass or A.K.glass('#f3f8f7', 0.02))


# ----------------------------------------------------------------------------- overhead
def duct(A, pts, r, mat, strap, hang=None, grilles=()):      # a round duct along the way (points [a, b, c]); a joint every 1.5 m; hang: how high the ceiling is; grilles: (how far along, 'l' or 'r')
    for p, q in zip(pts, pts[1:]):
        p, q = Vector(p), Vector(q); d = q - p; L = d.length; d.normalize(); up = Vector((0, 0, 1)) if abs(d.z) < 0.9 else Vector((1, 0, 0)); e = d.cross(up).normalized(); f = e.cross(d); n = 20
        def rings(prof, mat, name):
            V = [p + d * s + (e * math.cos(TAU * i / n) + f * math.sin(TAU * i / n)) * w for s, w in prof for i in range(n)]; F = [(j * n + (i + 1) % n, j * n + i, (j + 1) * n + i, (j + 1) * n + (i + 1) % n) for j in range(len(prof) - 1) for i in range(n)]; A.mesh(name, V, F, mat, smooth=True, sharp=30)
        k = max(1, round(L / 1.5)); prof = [(0, r)]
        for i in range(1, k): s = L * i / k; prof += [(s - 0.03, r), (s - 0.026, r + 0.006), (s + 0.026, r + 0.006), (s + 0.03, r)]
        rings(prof + [(L, r)], mat, 'duct')
        if hang and abs(d.z) < 0.5:
            for i in range(k): s = L * (i + 0.5) / k; c = p + d * s; rings([(s - 0.012, r + 0.002), (s - 0.012, r + 0.005), (s + 0.012, r + 0.005), (s + 0.012, r + 0.002)], strap, 'strap'); [A.pipe('rod', [c + e * w * (r + 0.004), Vector((*(c + e * w * (r + 0.004)).xy, hang))], 0.003, strap, 4, 1) for w in (-1, 1)]
        for s, side in grilles:
            if s > L or s < 0: continue
            w = 1 if side == 'l' else -1; t = -0.5; o = e * w * math.cos(t) + f * math.sin(t); c = p + d * s + o * (r * 0.985); u = o.cross(d).normalized(); H, W = 0.055, 0.26
            def bx(x0, x1, z0, z1, y0, y1, m, nm):
                P = [c + d * x + u * z + o * y for x in (x0, x1) for z in (z0, z1) for y in (y0, y1)]; A.mesh(nm, P, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], m)
            bx(-W, W, -H, H, 0, 0.012, strap, 'grille'); [bx(-W + 0.02, W - 0.02, z - 0.003, z + 0.003, 0.01, 0.018, mat, 'fin') for z in (-0.036, -0.018, 0, 0.018, 0.036)]


def track_can(A, mat, lens):      # hangs from 0, 0, 0 by its joint and looks straight down
    prof = [[0.0, 0.055], [0.026, 0.055], [0.033, 0.045], [0.034, -0.075], [0.031, -0.075], [0.027, -0.05]]; n = 14; V = [(r * math.cos(TAU * i / n), r * math.sin(TAU * i / n), z) for r, z in prof for i in range(n)]
    A.mesh('can', V, [(j * n + (i + 1) % n, j * n + i, (j + 1) * n + i, (j + 1) * n + (i + 1) % n) for j in range(len(prof) - 1) for i in range(n)], mat, smooth=True, sharp=35); A.mesh('lens', [(0.027 * math.cos(TAU * i / n), 0.027 * math.sin(TAU * i / n), -0.05) for i in range(n)], [tuple(reversed(range(n)))], lens)


def track(K, p, q, z, aims, mat, lens, lm=900, k=2900, deg=34, soft=0.5, top=None, group='main'):      # a lamp track from p to q ([x, y]), z: its underside; aims: [(how far along 0..1, [x, y, z] it looks at, more or less light, how wide)]. Each head throws its own light
    d = Vector((q[0] - p[0], q[1] - p[1])); L = d.length; d.normalize(); A = At(K, p[0], p[1], 180 - math.degrees(math.atan2(d.y, d.x)), z); A.box('track', 0, -0.018, 0, L, 0.018, 0.03, mat, 0.002); can = own(K, 'track_can', lambda B: track_can(B, mat, lens)); gear = own(K, 'track_gear', lambda B: (B.box('gear', -0.02, -0.05, -0.028, 0.02, 0.05, 0, mat, 0.002), B.turn('stem', [[0.006, -0.085], [0.006, -0.028]], 0, 0, 0, mat, 6)))
    if top: [A.pipe('wire', [(x, 0, 0.03), (x, 0, top - z)], 0.002, mat, 4, 1) for x in (0.15, L / 2, L - 0.15)]
    for u, aim, *more in aims:
        x, y = p[0] + d.x * L * u, p[1] + d.y * L * u; v = Vector(aim) - Vector((x, y, z - 0.09)); h = math.degrees(math.atan2(v.x, v.y)) % 360; tilt = min(80, math.degrees(math.atan2(math.hypot(v.x, v.y), -v.z))); K.put(gear, x, y, z, h=h, solid=False); At(K, x, y, h, z - 0.09).put(can, 0, 0, 0, solid=False, tilt=(-tilt, 0)); g = v.normalized() * 0.05
        K.lamp('spot', x + g.x, y + g.y, z - 0.09 + g.z, lm=lm * (more[0] if more else 1), k=k, deg=more[1] if len(more) > 1 else deg, soft=soft, r=0.025, aim=tuple(aim), group=group)


def beam(K, x0, y0, x1, y1, z0, z1, mat, e=0.008):      # a beam along x or y
    A = At(K); return A.box('beam', x0, y0, z0, x1, y1, z1, mat, e, 0 if abs(x1 - x0) > abs(y1 - y0) else 1)


# ----------------------------------------------------------------------------- small fixtures. m: their materials (fixtures(K))
def fixtures(K): return dict(white=K.paint('#e9e7e0', 0.42, name='plastic'), dark=K.paint('#26272a', 0.45, name='plastic_dark'), steel=K.paint('#b9bcbf', 0.32, 1.0, name='steel'), brass=K.paint('#b08d4f', 0.3, 1.0, slot='brass', name='brass_small'), hole=K.paint('#0c0c0d', 0.8, name='hole'), red=K.paint('#a81e1c', 0.35, name='red'), green=K.glow('#5cff8d', 2.2), exit=K.glow('#ff4a35', 5.0))

def outlet(A, m, a=0, c=0.32):
    A.box('plate', a - 0.035, -0.006, c - 0.057, a + 0.035, 0, c + 0.057, m['white'], 0.002)
    for d in (-0.024, 0.024):
        A.box('face', a - 0.017, -0.0075, c + d - 0.014, a + 0.017, -0.005, c + d + 0.014, m['white'], 0.0005)
        for x in (-0.006, 0.006): A.face('slot', a + x - 0.001, c + d - 0.004, a + x + 0.001, c + d + 0.005, -0.0078, m['hole'])
def switch(A, m, a=0, c=1.12, n=2):
    w = 0.035 + 0.023 * (n - 1); A.box('plate', a - w, -0.006, c - 0.057, a + w, 0, c + 0.057, m['white'], 0.002)
    for i in range(n): x = a + (i - (n - 1) / 2) * 0.046; A.prism('key', 0, [(-0.005, c - 0.033), (-0.0115, c - 0.033), (-0.0065, c), (-0.0075, c + 0.033), (-0.005, c + 0.033)], x - 0.0165, x + 0.0165, m['white'], 0.0006)
def thermostat(A, m, a=0, c=1.45): A.box('thermostat', a - 0.05, -0.024, c - 0.05, a + 0.05, 0, c + 0.05, m['white'], 0.006); A.face('glass', a - 0.034, c - 0.024, a + 0.034, c + 0.034, -0.0245, m['dark'])
def vent(A, m, a, c, w=0.5, h=0.2, mat='white'):      # a grille in a wall: a frame with slats
    A.mold('vent', [(a + w / 2, 0, c - h / 2), (a + w / 2, 0, c + h / 2), (a - w / 2, 0, c + h / 2), (a - w / 2, 0, c - h / 2)], (0, -1, 0), [[0, 0], [0, 0.008], [0.02, 0.008], [0.022, 0.002]], m[mat], closed=True); A.face('dark', a - w / 2, c - h / 2, a + w / 2, c + h / 2, -0.0008, m['hole']); n = max(3, round(h / 0.022))
    for i in range(n): z = c - h / 2 + h * (i + 0.5) / n; A.quad('fin', [(a - w / 2 + 0.018, -0.001, z + 0.006), (a - w / 2 + 0.018, -0.008, z - 0.005), (a + w / 2 - 0.018, -0.008, z - 0.005), (a + w / 2 - 0.018, -0.001, z + 0.006)], m[mat])
def sprinkler(K, m, x, y, z): K.put(own(K, 'sprinkler_', lambda A: (A.turn('rosette', [[0.0, -0.012], [0.016, -0.012], [0.034, -0.002], [0.036, 0]], 0, 0, 0, m['steel'], 12), A.turn('head', [[0.0, -0.05], [0.014, -0.05], [0.014, -0.047], [0.004, -0.045], [0.006, -0.03], [0.01, -0.012]], 0, 0, 0, m['steel'], 8))), x, y, z, solid=False)
def smoke(K, m, x, y, z): A = At(K, x, y, 180, z); A.turn('smoke', [[0.0, -0.045], [0.032, -0.045], [0.04, -0.036], [0.054, -0.03], [0.058, -0.006], [0.058, 0]], 0, 0, 0, m['white'], 18)
def camera(K, m, x, y, z): A = At(K, x, y, 180, z); A.turn('base', [[0.05, -0.03], [0.056, -0.02], [0.056, 0]], 0, 0, 0, m['white'], 18); A.turn('dome', [[0.0, -0.072], [0.02, -0.068], [0.034, -0.056], [0.042, -0.03]], 0, 0, 0, m['dark'], 16)
def speaker(A, m, a, c, mat='dark', tilt=12): B = A.at(a, 0, 180, c); B.box('arm', -0.02, -0.06, -0.02, 0.02, 0, 0.02, m['dark'], 0.002); B.prism('speaker', 0, [(-0.06, 0.14), (-0.2, 0.11), (-0.17, -0.13), (-0.05, -0.13)], -0.08, 0.08, m[mat], 0.012); B.quad('cloth', [(-0.066, -0.174, -0.115), (0.066, -0.174, -0.115), (0.066, -0.2015, 0.098), (-0.066, -0.2015, 0.098)], m['hole'])
def exit_sign(A, m, a, c, two=False, hang=0):      # the word itself is lit
    if hang: A.pipe('rod', [(a, 0.012, c + 0.1), (a, 0.012, hang)], 0.006, m['dark'], 6, 1)
    A.box('sign', a - 0.155, -0.008, c - 0.095, a + 0.155, 0.032, c + 0.095, m['white'], 0.004); S = {'E': ((0, 0, .22, 1), (0, 0, 1, .18), (0, .41, .85, .59), (0, .82, 1, 1)), 'X': ((0, 0, 1, 1), (1, 0, 0, 1)), 'I': ((.36, 0, .64, 1),), 'T': ((.38, 0, .62, 1), (0, .82, 1, 1))}
    for d in ((1, -1) if two else (1,)):
        B = A.at(a, 0 if d > 0 else 0.024, 180 if d > 0 else 0, c)
        for i, ch in enumerate('EXIT'):
            x, w, hh = -0.118 + i * 0.062, 0.048, 0.1; y = -0.0092
            for s in S[ch]:
                if ch == 'X': sx, ex = (0, 1) if s[0] == 0 else (1, 0); t = 0.13; q = [((sx - t) if ex else (sx - t), 0), (sx + t, 0), (ex + t, 1), (ex - t, 1)]; B.quad('exit', [(x + min(1.1, max(-0.1, u)) * w, y, -hh / 2 + v * hh) for u, v in q], m['exit'])
                else: B.face('exit', x + s[0] * w, -hh / 2 + s[1] * hh, x + s[2] * w, -hh / 2 + s[3] * hh, y, m['exit'])
def hook(A, m, a, c, mat='brass'): A.put(own(A.K, 'hook_' + mat, lambda B: (B.turn('rose', [[0.014, 0], [0.014, 0.004], [0.0, 0.006]], 0, 0, 0, m[mat], 10, 1), B.pipe('hook', [(0, 0, 0), (0, -0.03, -0.005), (0, -0.045, -0.03), (0, -0.06, -0.012)], 0.004, m[mat], 6, 3), B.pipe('hook', [(0, -0.002, 0.004), (0, -0.035, 0.03), (0, -0.06, 0.055)], 0.004, m[mat], 6, 3))), a, 0, c, solid=False)



def bracket(A, mat, deep=0.22, high=0.18, t=0.012, w=0.03): A.box('arm', -w / 2, -deep, -t, w / 2, 0, 0, mat, 0.002); A.box('leg', -w / 2, -t, -high, w / 2, 0, -t, mat, 0.002); A.pipe('brace', [(0, -deep * 0.85, -t), (0, -deep * 0.45, -high * 0.32), (0, -t, -high * 0.9)], 0.005, mat, 6, 4)

def shelf(A, a0, a1, c, deep, mat, metal=None, thick=0.035, every=0.9, b=0.0, strip=None):      # c: its top. strip: a glowing line under its front edge (put the light there yourself: strip_light)
    A.box('shelf', a0, b - deep, c - thick, a1, b, c, mat, 0.003, 0)
    if metal:
        name = own(A.K, 'bracket_%d' % round(deep * 100), lambda B: bracket(B, metal, deep * 0.85, deep * 0.7)); n = max(2, round((a1 - a0) / every) + 1)
        for i in range(n): A.put(name, a0 + 0.12 + (a1 - a0 - 0.24) * i / (n - 1), b, c - thick, solid=False)
    if strip: A.box('strip', a0 + 0.02, b - deep + 0.03, c - thick - 0.006, a1 - 0.02, b - deep + 0.045, c - thick, strip, 0)

def rack(A, mat, w=1.2, d=0.46, h=1.86, zs=(0.18, 0.72, 1.25, 1.76), wires=7):      # wire shelving against a wall behind (A: the middle of its back edge), light enough for a kitchen one only looks into
    for x in (-w / 2, w / 2):
        for y in (-0.02, -d + 0.02): A.box('post', x - 0.012, y - 0.012, 0, x + 0.012, y + 0.012, h, mat, 0, 0, caps=(0, 1))
    for z in zs:
        for y in (-0.02, -d + 0.02): A.box('rail', -w / 2, y - 0.004, z - 0.03, w / 2, y + 0.004, z, mat, 0, 0)
        for i in range(wires): y = -0.06 - i * (d - 0.12) / (wires - 1); A.box('wire', -w / 2, y - 0.004, z - 0.008, w / 2, y + 0.004, z, mat, 0, 0)
        for x in (-w / 2, -w / 6, w / 6, w / 2): A.box('wire', x - 0.004, -d + 0.02, z - 0.016, x + 0.004, -0.02, z - 0.006, mat, 0, 0)
    A.block(-w / 2, -d, w / 2, 0, h)

UP = 0.9
def pendant(K, name, make, x, y, z, h, cord, r=0.004):      # a lamp on its cord: its lower edge at z, the ceiling at h. make(A) builds it with that edge at 0. The thing hangs from a point 0.9 m over the edge, for so long are the library's pendants: a look can put one of those in its place (swap)
    own(K, name, lambda A: (make(A.at(0, 0, 180, -UP)), A.pipe('cord', [(0, 0, 0), (0, 0, 0.3 - UP)], r, cord, 5, 1))); K.put(name, x, y, z + UP, solid=False)
    if h - z - UP > 0.01: At(K, x, y).pipe('cord', [(0, 0, h), (0, 0, z + UP)], r, cord, 5, 1)
    At(K, x, y, 180, h).turn('rose', [[0.0, -0.024], [0.045, -0.024], [0.052, -0.016], [0.052, 0]], 0, 0, 0, cord, 14)

def planks(A, name, u0, v0, u1, v1, b, mats, wide=0.11, long=(0.45, 1.5), up=False, look='front', holes=(), tones=(0.62, 1.08), back=None, seed=1, gap=0.001):
    # boards laid one by one, each with a tone and a piece of grain of its own, joints here and there: a wall that looks to the front (u aside, v up, b how deep), or look 'down' (a ceiling) or 'up' (a floor): u aside, v into the room, b its height.
    # gap: half the joint between two rows (boards outside overlap and throw a line of shade: 0.004). up: they run along v instead of u. holes: [(u0, v0, u1, v1), ...] left open. mats: one of them for each board
    r = __import__('random').Random(seed); tones = [v / max(1.0, *tones) for v in tones]; s0, s1, t0, t1 = (v0, v1, u0, u1) if up else (u0, u1, v0, v1); n = max(1, round((t1 - t0) / wide)); w = (t1 - t0) / n; G = [([], [], [], []) for _ in mats]; H = [(q[1], q[0], q[3], q[2]) if up else q for q in holes]
    put = (lambda s, t: (t, b, s) if up else (s, b, t)) if look == 'front' else (lambda s, t: (t, s, b) if up else (s, t, b)); flip = up != (look == 'down')
    for i in range(n):
        a, z = t0 + i * w + gap, t0 + (i + 1) * w - gap; m = (a + z) / 2; s = s0 - r.uniform(0, long[1])
        while s < s1:
            e = s + r.uniform(*long); cut = [(max(s, s0) + 0.001, min(e, s1) - 0.001)]; s = e
            for h0, k0, h1, k1 in H:
                if k0 < m < k1: cut = [q for p, d in cut for q in ((p, min(d, h0)), (max(p, h1), d)) if q[1] > q[0]]
            for p, d in cut:
                if d - p < 0.015: continue
                V, F, T, U = G[r.randrange(len(mats))]; k = len(V); q = [(p, a), (d, a), (d, z), (p, z)]; V += [put(*c) for c in q]; F.append(tuple(k + j for j in ((3, 2, 1, 0) if flip else (0, 1, 2, 3)))); T += [r.uniform(*tones)] * 4; x, y = r.uniform(0, 9), r.uniform(0, 9); U += [(c[1] - a + x, c[0] - p + y) for c in q]
    back = back or A.K.paint('#120e0b', 0.95, name='joint')      # what one sees in the joints
    if holes and look == 'front': wall(A, name + '_back', u0, u1, v1, back, [(q[0], q[2], q[1], q[3]) for q in holes], z0=v0, b=b + 0.004, solid=False)
    else:
        c = 0.004 * (-1 if look == 'up' else 1); q = [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]; A.quad(name + '_back', [(x, b + c, y) if look == 'front' else (x, y, b + c) for x, y in (q[::-1] if look == 'down' else q)], back)
    return [A.mesh(name, V, F, m, uv=U, tone=T) for m, (V, F, T, U) in zip(mats, G) if V]

def slab(A, name, x0, y0, x1, y1, z0, z1, mat, seed=1, live=0.012, burnt=0.75, along=0, step=(0.028, 0.16)):      # a thick piece of wood with an edge as it grew, darker and lighter in streaks along its grain (along: 0 x, 1 y), burnt black here and there (burnt: how much)
    r = __import__('random').Random(seed); ph = [r.uniform(0, 6.28) for _ in range(9)]; L, W = (x1 - x0, y1 - y0) if not along else (y1 - y0, x1 - x0); n, m = max(3, round(L / step[1])), max(4, round(W / step[0])); mid = ((x0 + x1) / 2, (y0 + y1) / 2)
    def edge(s, q): return live * (math.sin(s * 9 + ph[q]) + 0.6 * math.sin(s * 23 + ph[q + 1]) + 0.4 * math.sin(s * 51 + ph[q + 2]))
    def tone(s, t): k = 0.5 + 0.5 * math.sin(t * 46 + 2.4 * math.sin(s * 2.3 + ph[6]) + ph[7]); k2 = 0.5 + 0.5 * math.sin(t * 131 + 1.7 * math.sin(s * 5.1 + ph[8])); d = min(1, max(0, (0.5 - abs(t / W)) / 0.10)) * min(1, max(0, (0.5 - abs(s / L)) / 0.07)); return max(0.12, (1.08 - burnt * (k ** 2.2) * 0.75 - 0.16 * k2) * (0.45 + 0.55 * d))
    put = lambda s, t, z: (mid[0] + (t if along else s), mid[1] + (s if along else t), z); V, T, F = [], [], []; flip = bool(along)
    for i in range(n + 1):
        s = (i / n - 0.5) * L
        for j in range(m + 1): t = (j / m - 0.5) * W; t += (edge(s, 0) if j == 0 else edge(s, 3) if j == m else 0); V.append(put(s, t, z1)); T.append(tone(s, t))
    add = lambda f: F.append(tuple(reversed(f)) if flip else f); c = m + 1
    for i in range(n):
        for j in range(m): add((i * c + j, (i + 1) * c + j, (i + 1) * c + j + 1, i * c + j + 1))
    rim = [i * c for i in range(n + 1)] + [n * c + j for j in range(1, m + 1)] + [i * c + m for i in range(n - 1, -1, -1)] + [j for j in range(m - 1, 0, -1)]; k = len(V)
    for q in rim: x, y, _ = V[q]; V += [(x, y, z1), (x + (mid[0] - x) * 0.012, y + (mid[1] - y) * 0.012, z0)]; T += [T[q] * 0.9, T[q] * 0.55]
    for i in range(len(rim)): a, b = k + 2 * i, k + 2 * ((i + 1) % len(rim)); add((a, a + 1, b + 1, b))
    return A.mesh(name, V, F, mat, grain=along, tone=T)

def reveal(A, a0, a1, c0, c1, b0, b1, mat, foot=True):      # the four sides of an opening in a wall, from b0 to b1 deep
    q = [((a0, b0, c0), (a0, b1, c0), (a0, b1, c1), (a0, b0, c1)), ((a1, b0, c1), (a1, b1, c1), (a1, b1, c0), (a1, b0, c0)), ((a0, b0, c1), (a0, b1, c1), (a1, b1, c1), (a1, b0, c1))] + ([((a1, b0, c0), (a1, b1, c0), (a0, b1, c0), (a0, b0, c0))] if foot else []); [A.quad('reveal', v, mat) for v in q]
def blind(A, a0, a1, c0, c1, b, frame, dark, cols=1, rows=(), wall=None, f=0.055, bar=0.045):      # a window of somebody else: frame, bars, dark glass b deep in the wall, and nothing behind it
    reveal(A, a0, a1, c0, c1, 0, b, wall or frame); A.face('dark', a0, c0, a1, c1, b, dark)
    for q in ((a0, c0, a1, c0 + f), (a0, c1 - f, a1, c1), (a0, c0 + f, a0 + f, c1 - f), (a1 - f, c0 + f, a1, c1 - f)): A.box('frame', q[0], b - 0.05, q[1], q[2], b - 0.002, q[3], frame, 0.004)
    for i in range(1, cols): x = a0 + (a1 - a0) * i / cols; A.box('bar', x - bar / 2, b - 0.045, c0 + f, x + bar / 2, b - 0.002, c1 - f, frame, 0.004, caps=(0, 0))
    for u in rows: z = c0 + (c1 - c0) * u; A.box('bar', a0 + f, b - 0.042, z - bar / 2, a1 - f, b - 0.002, z + bar / 2, frame, 0.004)

def strip_light(A, a0, a1, b, c, lm, k=2800, down=True, n=None, aim=None, group='main'):      # the light of a glowing line: long thin lamps
    n = n or max(1, round((a1 - a0) / 1.6)); w = (a1 - a0) / n; t = A.deg(180)
    for i in range(n): o = A.lamp('panel', a0 + w * (i + 0.5), b, c, lm=lm * w, k=k, w=w * 0.96, d=0.012, group=group); o.rotation_euler = (Matrix.Rotation((180 - A.h) * D2R, 3, 'Z') @ Matrix.Rotation(((0 if down else math.pi) + (aim or 0) * D2R), 3, 'X')).to_euler()


# ----------------------------------------------------------------------------- upholstery
def pillow(A, name, a0, b0, c0, a1, b1, c1, mat, r=0.035, puff=(0, 0, 0.012), n=(6, 5, 2), sag=0.0):      # a cushion: a box with round edges that bulges a little; puff: how much on the sides across x, y, z; n: how fine
    S = Vector(((a1 - a0) / 2, (b1 - b0) / 2, (c1 - c0) / 2)); C = Vector(((a0 + a1) / 2, (b0 + b1) / 2, (c0 + c1) / 2)); r = min(r, *S); V, F, key = [], [], {}
    def grid(k, sgn):
        i, j = [q for q in range(3) if q != k]; ni, nj = n[i], n[j]
        def line(m, ax): e = min(0.42, r / S[ax]); inner = [-1 + e + (2 - 2 * e) * q / m for q in range(m + 1)]; return [-1, -1 + e * 0.35] + inner + [1 - e * 0.35, 1]
        U, W = line(ni, i), line(nj, j); idx = []
        for u in U:
            row = []
            for w in W:
                v = Vector((0, 0, 0)); v[k], v[i], v[j] = sgn, u, w; q = tuple(round(x, 5) for x in v)
                if q not in key:
                    p = Vector([v[x] * S[x] for x in range(3)]); inn = Vector([max(-(S[x] - r), min(S[x] - r, p[x])) for x in range(3)]); d = p - inn; p = inn + d.normalized() * r if d.length > 1e-9 else p
                    for x in range(3): o = [y for y in range(3) if y != x]; f = (1 - v[o[0]] ** 2) * (1 - v[o[1]] ** 2); p[x] += (p[x] / S[x]) * puff[x] * f
                    if sag and k == 2 and sgn > 0: p.z -= sag * (1 - v.x ** 2) * (1 - v.y ** 2) ** 2
                    key[q] = len(V); V.append(C + p)
                row.append(key[q])
            idx.append(row)
        for x in range(len(U) - 1):
            for y in range(len(W) - 1): q = (idx[x][y], idx[x + 1][y], idx[x + 1][y + 1], idx[x][y + 1]); F.append(q if (sgn > 0) == (k != 1) else q[::-1])
    for k in range(3): grid(k, 1); grid(k, -1)
    return A.mesh(name, V, F, mat, smooth=True, sharp=80)

def channels(A, a0, a1, c0, c1, b0, b1, mat, wide=0.12, bulge=0.022, lean=0.0, top=0.03):      # a back in upright channels, each a soft roll. b0: its front at the seat, b1: its back; lean: how much farther back it is at the top
    n = max(1, round((a1 - a0) / wide)); w = (a1 - a0) / n; V, F = [], []; U = [0.0, 0.14, 0.5, 0.86, 1.0]; H = [0, 0.03, 0.5, 0.9, 0.97, 1.0]; m = len(H) + 1
    for i in range(n):
        for u in (U if i == n - 1 else U[:-1]):
            f = (1 - (2 * u - 1) ** 2) ** 0.6 if 0 < u < 1 else 0; x = a0 + (i + u) * w
            for h in H: k = max(0, (h - 0.9) / 0.1); V.append((x, b0 + lean * h - bulge * f * (1 - 0.6 * k) + k * k * 0.03, c0 + (c1 - c0) * h - (0.012 * (1 - f) if h == 1 else 0)))
            V.append((x, b1 + lean, c1 - 0.004))
    k = len(V) // m
    for i in range(k - 1):
        for j in range(m - 1): F.append((i * m + j, (i + 1) * m + j, (i + 1) * m + j + 1, i * m + j + 1))
    for i, r in ((0, 0), (k - 1, 1)): V.append((V[i * m][0], b1, c0)); q = [i * m + j for j in range(m)] + [len(V) - 1]; F.append(tuple(q[::-1] if r else q))
    return A.mesh('channels', V, F, mat, smooth=True, sharp=60)


# ----------------------------------------------------------------------------- fronts of counters
def tambour(A, a0, a1, c0, c1, mat, rod=0.026, b=0.0, seg=4):      # half round rods side by side
    n = max(1, round((a1 - a0) / rod)); w = (a1 - a0) / n; V, F, N = [], [], []; r = w / 2 * 0.96
    for i in range(n):
        x = a0 + (i + 0.5) * w; k = len(V)
        for j in range(seg + 1):
            t = math.pi * j / seg; d = Vector((-math.cos(t), -math.sin(t), 0))
            for z in (c0, c1): V.append((x + d.x * r, b + d.y * r * 0.8, z)); N.append(d)
        for j in range(seg): F.append((k + 2 * j, k + 2 * j + 2, k + 2 * j + 3, k + 2 * j + 1))
    A.face('behind', a0, c0, a1, c1, b, mat); return A.mesh('tambour', V, F, mat, nor=N, grain=2)

def slats(A, a0, a1, c0, c1, mat, back, wide=0.04, gap=0.018, deep=0.022, b=0.0):      # flat strips over something dark
    n = max(1, round((a1 - a0 + gap) / (wide + gap))); w = (a1 - a0 - gap * (n - 1)) / n; A.face('behind', a0, c0, a1, c1, b, back)
    for i in range(n): x = a0 + i * (w + gap); A.box('slat', x, b - deep, c0, x + w, b - 0.001, c1, mat, 0.002, 2, caps=(0, 1))


def cabinet(A, a0, a1, c0, c1, deep, mat, metal, fronts, gap=0.003, toe=0.09, toe_mat=None, b=0.0, pull='bar'):      # a row of cupboards: fronts: (width, 'door' 'pair' 'drawers' 'open' 'steel'); it stands from b back to b + deep
    s = (a1 - a0) / sum(f[0] for f in fronts); x = a0; A.box('body', a0, b + 0.02, c0 + toe, a1, b + deep, c1, mat, 0.001, 0); toe and A.box('toe', a0 + 0.02, b + 0.07, c0, a1 - 0.02, b + deep, c0 + toe, toe_mat or mat, 0)
    def leaf(l, r, u, v, side):
        A.box('leaf', l + gap, b, u + gap, r - gap, b + 0.02, v - gap, mat, 0.002, 2)
        c = A.K; hang = own(c, 'pull_', lambda B: B.pipe('pull', [(0, 0, 0.07), (0, -0.026, 0.07), (0, -0.026, -0.07), (0, 0, -0.07)], 0.0045, metal, 6, 1)) if pull == 'bar' else own(c, 'knob_', lambda B: B.turn('knob', [[0.006, 0], [0.006, 0.012], [0.014, 0.018], [0.013, 0.026], [0, 0.029]], 0, 0, 0, metal, 10, 1)) if pull == 'knob' else None
        if hang: q = l + 0.05 if side == 'l' else r - 0.05 if side == 'r' else (l + r) / 2; A.put(hang, q, b, v - (0.16 if pull == 'bar' else 0.1) if side in 'lr' else v - 0.045 if pull == 'bar' else (u + v) / 2, solid=False, tilt=(0, 90) if side == 'm' and pull == 'bar' else None)
    for w, what in fronts:
        r = x + w * s; z = c0 + toe
        if what == 'door': leaf(x, r, z, c1, 'r')
        elif what == 'pair': leaf(x, (x + r) / 2, z, c1, 'r'); leaf((x + r) / 2, r, z, c1, 'l')
        elif what == 'drawers': h = c1 - z; leaf(x, r, c1 - h * 0.22, c1, 'm'); leaf(x, r, c1 - h * 0.6, c1 - h * 0.22, 'm'); leaf(x, r, z, c1 - h * 0.6, 'm')
        x = r


def board(A, slot, a, c, w, h, mat, b=0.0, frame=0.03, deep=0.025, rough=0.6, glow=0, mat_in=None, passe=0.0, tilt=0.0):      # a picture the game draws, in a frame that hangs on the wall. passe: how wide the paper round it is; tilt: degrees it hangs crooked
    B = A.at(a, b, 180, c)
    if tilt: B.M = B.M @ Matrix.Rotation(tilt * D2R, 4, 'Y')
    W, H = w / 2 + passe, h / 2 + passe; B.mold('frame', [(W, 0, -H), (W, 0, H), (-W, 0, H), (-W, 0, -H)], (0, -1, 0), [[0.004, 0.0], [0.004, deep * 0.55], [0, deep * 0.6], [-frame * 0.3, deep], [-frame, deep], [-frame, 0]], mat, closed=True)
    if passe: B.face('paper', -W, -H, W, H, -deep * 0.35, mat_in or A.K.paint('#efece4', 0.9))
    return B.pic(slot, 0, 0, w, h, -deep * 0.35 - (0.001 if passe else 0), rough, glow)


def curtain(A, a0, a1, c0, c1, mat, folds=9, deep=0.05, rod=None, b=0.0):      # cloth that hangs in folds
    n = folds * 6; V, F = [], []; rnd = A.K.rnd; ph = [rnd.uniform(0.75, 1.25) for _ in range(folds + 1)]
    rows = [1, 0.97, 0.6, 0.0]
    for j, h in enumerate(rows):
        for i in range(n + 1): u = i / n * folds; k = int(min(u, folds - 1e-6)); s = math.sin(u * TAU) * deep * ph[k] * (0.55 + 0.45 * (1 - h)); V.append((a0 + (a1 - a0) * i / n + math.cos(u * TAU) * 0.012 * (1 - h), b - deep - s, c0 + (c1 - c0) * h))
    for j in range(len(rows) - 1):
        for i in range(n): F.append((j * (n + 1) + i + 1, j * (n + 1) + i, (j + 1) * (n + 1) + i, (j + 1) * (n + 1) + i + 1))
    o = A.mesh('curtain', V, F, mat, smooth=True, sharp=80)
    if rod: A.pipe('rod', [(a0 - 0.08, b - deep, c1 + 0.02), (a1 + 0.08, b - deep, c1 + 0.02)], 0.012, rod, 10, 1); [A.turn('end', [[0.0, -0.02], [0.018, -0.014], [0.022, 0], [0.018, 0.014], [0, 0.02]], x, b - deep, c1 + 0.02, rod, 10, 0) for x in (a0 - 0.09, a1 + 0.09)]
    return o


def books(A, a0, a1, c, deep, mats, rnd, b=0.0, lean=0.12, high=(0.17, 0.27)):      # a row of books on a shelf, from a0 to a1, their backs to the front. Some gaps, some leaning
    x = a0
    while x < a1 - 0.02:
        w = rnd.uniform(0.014, 0.045); h = rnd.uniform(*high); d = min(deep, h * rnd.uniform(0.66, 0.8)); m = rnd.choice(mats)
        if x + w > a1: break
        t = 0
        if rnd.random() < lean and x + w + h * 0.25 < a1: t = rnd.uniform(6, 14) * D2R
        y0 = b - deep + rnd.uniform(0.0, 0.025); q = [(x, c), (x + w * math.cos(t), c - 0), (x + w * math.cos(t) + h * math.sin(t), c + h * math.cos(t)), (x + h * math.sin(t), c + h * math.cos(t) + w * math.sin(t) * 0)]
        A.prism('book', 1, q, y0, y0 + d, m, 0.0015); x += w * math.cos(t) + h * math.sin(t) + 0.001
        if rnd.random() < 0.06: x += rnd.uniform(0.03, 0.12)


# ----------------------------------------------------------------------------- the front wall, things of the library, places to sit
def front_wall(K, mat):      # the wall to the street from inside, round the opening of the front. The reveals, the frames, the glass and the door are the game's (they differ from place to place)
    w, h, f = K.w / 2, K.h, K.front; (a, b), s, e, (p, q) = f['glass'], f['sill'], f['head'], f['door']
    for n, x0, x1, z0, z1 in (('front_l', -w, a, 0, h), ('front_r', b, w, 0, h), ('front_t', a, b, e, h), ('front_s1', a, p, 0, s), ('front_s2', q, b, 0, s)):
        if x1 - x0 > 1e-3 and z1 - z0 > 1e-3: K.add(n, [(x1, 0, z0), (x0, 0, z0), (x0, 0, z1), (x1, 0, z1)], [(0, 1, 2, 3)], mat)

def ghosts(K, sizes):      # how big a prop is meant to be ('name': (w, d, h) or (w, d, h, z0)): stands in as a gray box as long as the library does not have it
    for n, q in sizes.items():
        if 'prop:' + n in K.kept or (__import__('kit').LIB / 'props' / n / 'prop.blend').exists(): continue
        z = q[3] if len(q) > 3 else 0; o = K.box('ghost', -q[0] / 2, -q[1] / 2, z, q[0] / 2, q[1] / 2, z + q[2], K.paint('#8f8a84', 0.7), min(q[:3]) * 0.12, 2); me = o.data; bpy.data.objects.remove(o); K.kept['prop:' + n] = (me, dict(ghost=1, solid=[[-q[0] / 2, -q[1] / 2, q[0] / 2, q[1] / 2, z + q[2]]] if q[2] > 0.4 and z == 0 else []))

def wear(K, much=0.13, wide=0.5, cell=0.34):      # after the ways are drawn: the floor is a little darker and duller where people walk, most of all inside the door; and nowhere quite even
    segs = [(p, q) for m in K.marks if m['kind'] == 'way' for p, q in zip(m['pts'], m['pts'][1:])]; r = __import__('random').Random(5); ph = [r.uniform(0, 6) for _ in range(6)]; dx = sum(K.front['door']) / 2
    def off(x, y): return min((math.hypot(x - p[0] - (q[0] - p[0]) * u, y - p[1] - (q[1] - p[1]) * u) for p, q in segs for u in [max(0.0, min(1.0, ((x - p[0]) * (q[0] - p[0]) + (y - p[1]) * (q[1] - p[1])) / ((q[0] - p[0]) ** 2 + (q[1] - p[1]) ** 2 or 1)))]), default=9)
    def f(x, y, z): c = 0.5 + 0.25 * math.sin(x * 1.7 + ph[0] + math.sin(y * 0.9 + ph[1])) + 0.25 * math.sin(y * 2.3 + ph[2] + math.sin(x * 1.3 + ph[3])); return 1 - 0.05 * c - much * math.exp(-(off(x, y) / wide) ** 2) * (0.7 + 0.6 * c) * 0.8 - 0.10 * math.exp(-math.hypot(x - dx, y - 0.6) ** 2 / 1.2)
    for o in [o for o in K.col['shell'].objects if o.name.split('.')[0].startswith('floor') and len(o.data.polygons) == 1]:
        V = [v.co.copy() for v in o.data.vertices]; x0, x1, y0, y1, z = min(v.x for v in V), max(v.x for v in V), min(v.y for v in V), max(v.y for v in V), V[0].z; n, m = max(1, round((x1 - x0) / cell)), max(1, round((y1 - y0) / cell)); mat, name = o.data.materials[0], o.name; bpy.data.objects.remove(o)
        q = K.add(name, [(x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * j / m, z) for j in range(m + 1) for i in range(n + 1)], [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(m) for i in range(n)], mat); K.tone(q, f)

def tidy(K):      # at the very end: what is still missing in the library is left out (GHOSTS=1 leaves the gray boxes in, to plan with)
    gone = {n for n in K.kept if n.startswith('prop:') and K.kept[n][1].get('ghost')}
    if os.environ.get('GHOSTS') or not gone: return
    for o in list(K.col['props'].objects):
        if 'prop:' + o['prop'] in gone: x, y = round(o.location.x, 4), round(o.location.y, 4); K.solid = [q for q in K.solid if 'x' not in q or (round(q['x'], 4), round(q['y'], 4)) != (x, y)]; bpy.data.objects.remove(o)
    print('left out: %s' % ' '.join(sorted(n[5:] for n in gone)))

def seat(K, prop, x, y, h, table=None, plate=None, at=None, sort='chair', z=0.46, loose=(0.03, 5), back=None, guest=None, over=None, **tag):      # a chair put down as people leave them, and its mark. over: what hangs on it (a jacket). guest: whose things are in front of it already ('laptop', 'cup', 'book'). at: where one stands before sitting down (behind it, if nothing is said). prop None: only the mark (a place on a bench)
    if prop:
        if loose: x, y, h = K.slack(x, y, h, *loose)
        K.put(prop, x, y, h=h, **tag); over and K.put(over, x, y, h=h, solid=False); s = K.kept['prop:' + prop][1].get('seat') or {}; z = s.get('z', z)
        if s: t = (180 - h) * D2R; x, y = x + math.cos(t) * s.get('x', 0) - math.sin(t) * s.get('y', 0), y + math.sin(t) * s.get('x', 0) + math.cos(t) * s.get('y', 0)
        q = K.kept['prop:' + prop][1].get('solid'); back = back or (q[0][3] + 0.31 - (s or {}).get('y', 0) if q else None)
    back = back or 0.56; d = (math.sin(h * D2R), math.cos(h * D2R)); m = dict(sort=sort, at=[round(v, 3) for v in (at or (x - d[0] * back, y - d[1] * back))])
    if table: m['table'] = table
    if guest: m['guest'] = guest
    if plate: m['plate'] = [round(v, 3) for v in plate]
    K.mark('seat', x, y, z, h % 360, **m)

CANDLES = dict(candle_votive=(0.05, 16, 1900, 1), candle_taper=(0.31, 20, 1900, 1), candle_lamp=(0.19, 60, 2500, 0), candelabra=(0.4, 45, 1900, 3))      # how high its light sits, how much (lm), what color, how many flames
def candle(K, x, y, z, kind='candle_votive', h=0):      # a small light on a table, with the pool it throws
    up, lm, k, n = CANDLES[kind]; K.put(kind, x, y, z, h=h, solid=False); K.lamp('bulb', x, y, z + up + 0.012, lm=lm, k=k, r=0.012); q = K.kept.get('prop:' + kind)      # (the library's candles bring their own flame along)
    if not (q and q[1].get('flame')): [K.mark('flame', x + (i - (n - 1) / 2) * 0.1, y, z + up) for i in range(n)]

def fire(K, x, y, z, h, wide=0.5, high=0.34):      # an open fire: flames of different sizes side by side, across the way it looks (h)
    c, s = math.cos((180 - h) * D2R), math.sin((180 - h) * D2R)
    for u, k, d in ((0.0, 1.0, 0.0), (-0.24, 0.74, 0.03), (0.23, 0.82, 0.02), (-0.42, 0.45, -0.02), (0.41, 0.5, -0.01), (0.1, 0.6, -0.05)): a = u * wide; K.mark('flame', x + a * c - d * s, y + a * s + d * c, z, h, w=round(wide * 0.36 * k, 3), hh=round(high * k, 3), k=1.3)

def laid(K, x, y, z, h, knife='tw_knife', glasses=('tw_wine', 'tw_water'), napkin=None):      # a place that waits for somebody who looks toward h: fork, knife and glasses round where the plate will stand
    A = At(K, x, y, (h + 180) % 360, z); r = K.rnd; w = lambda n, a, b, hh=180, t=3: A.put(n, a + r.uniform(-0.006, 0.006), b + r.uniform(-0.006, 0.006), 0, hh + r.uniform(-t, t), solid=False)
    if napkin: w(napkin, 0.0, -0.02)
    w('tw_fork', -0.16, -0.03); w(knife, 0.158, -0.03); [w(n, 0.13 - 0.078 * i, 0.155 + 0.03 * i, 0, 180) for i, n in enumerate(glasses)]      # (close to the plate and to the edge: at a table for four the knife of one lies beside the fork of the next)
LAID = dict(tw_fork=(0.03, 0.2, 0.02), tw_knife=(0.02, 0.23, 0.01), tw_knife_steak=(0.02, 0.23, 0.01), tw_wine=(0.09, 0.09, 0.22), tw_water=(0.07, 0.07, 0.12), napkin=(0.1, 0.2, 0.02), used_plate=(0.27, 0.27, 0.05), used_glass=(0.08, 0.08, 0.2), used_cup=(0.14, 0.14, 0.07), tw_plate_side=(0.18, 0.18, 0.02), tw_pint=(0.09, 0.09, 0.15), tw_rocks=(0.08, 0.08, 0.09))      # (for ghosts)

def scatter(K, x, y, z, items, solid=False):      # small things on a table: (name, dx, dy, heading)
    for n, dx, dy, *h in items:
        if n in CANDLES: candle(K, x + dx, y + dy, z, n)
        else: K.put(n, x + dx, y + dy, z, h=(h[0] if h else K.rnd.uniform(0, 360)), solid=solid)


# ----------------------------------------------------------------------------- for rooms where one eats and drinks
def booth_u(A, W, D, mat, wood, dark, high=1.22, roll=0.14, seat=0.48):      # a bench in the shape of a horseshoe, open to the front; its back at y = 0 is W wide, it reaches to y = -D. The middle of its round part: (0, -W / 2)
    R = W / 2; S = D - R; L = 2 * S + math.pi * R; n = max(8, round(L / roll)); m = n * 4
    def at(s):      # from the front end on the right round the back to the left: a point and the way inward
        if s < S: return Vector((R, -D + s, 0)), Vector((-1, 0, 0))
        if s > L - S: return Vector((-R, -D + (L - s), 0)), Vector((1, 0, 0))
        t = (s - S) / R; return Vector((R * math.cos(t), -R + R * math.sin(t), 0)), Vector((-math.cos(t), -math.sin(t), 0))
    def swept(name, prof, mat, bulge=(), k=m, sharp=60):
        V, F, q = [], [], len(prof)
        for i in range(k + 1):
            u = i / k; p, v = at(L * u); c = (u * n) % 1.0; f = max(0.0, 1 - (2 * c - 1) ** 2) ** 0.6 if k == m else 0
            for j, (o, z) in enumerate(prof): V.append(p + v * (o + (bulge[j] * f if bulge else 0)) + Vector((0, 0, z)))
        for i in range(k):
            for j in range(q - 1): F.append((i * q + j, i * q + j + 1, (i + 1) * q + j + 1, (i + 1) * q + j))
        return A.mesh(name, V, F, mat, smooth=True, sharp=sharp)
    swept('back', [(0.17, seat - 0.02), (0.165, 0.8), (0.14, high - 0.05), (0.1, high), (0.05, high + 0.005)], mat, (0.004, 0.02, 0.018, 0.012, 0.0)); swept('seat', [(0.555, 0.33), (0.585, 0.36), (0.595, seat - 0.045), (0.575, seat - 0.012), (0.5, seat), (0.32, seat + 0.006), (0.15, seat - 0.01)], mat, (), 28)
    swept('base', [(0.53, 0), (0.53, 0.1), (0.545, 0.1), (0.545, 0.33), (0.56, 0.33)], dark, (), 28, 30); swept('shell', [(0.06, high + 0.03), (0.06, high + 0.045), (-0.012, high + 0.045), (-0.012, high + 0.012), (0, high + 0.012), (0, 0)], wood, (), 28, 30); swept('lip', [(0.06, high), (0.06, high + 0.03)], wood, (), 28)
    for s in (-1, 1): q = [(0, 0), (0.6, 0), (0.6, seat - 0.06), (0.56, seat + 0.02), (0.3, seat + 0.1), (0.2, 0.8), (0.17, high - 0.02), (0.12, high + 0.045), (0, high + 0.045)]; A.prism('end', 1, [(s * (R - x), z) for x, z in q], -D - 0.035, -D, wood, 0.004, 2)


def lying(A, n=9, gap=0.137, seed=0):      # a row of bottles lying in a rack, their necks to the front: only what one sees of them, few points
    K = A.K; glass = [K.paint(c, 0.12, coat=0.6, name='bottle') for c in ('#10160f', '#1a1410', '#141b12')]; foil = [K.paint(c, 0.35, 0.5, name='foil') for c in ('#6e1b1b', '#b08d4f', '#1b1b1d', '#2f3b2c', '#7c7468')]; r = __import__('random').Random(n * 7 + seed)
    for i in range(n): x = (i - (n - 1) / 2) * gap; a = r.uniform(-0.012, 0.012); A.turn('neck', [[0.038, -0.02], [0.037, 0.036], [0.017, 0.086], [0.0145, 0.1]], x, 0.0, 0.039, r.choice(glass), 9, 1); A.turn('foil', [[0.0148, 0.1 + a], [0.0158, 0.168 + a], [0.0158, 0.177 + a], [0.0, 0.178 + a]], x, 0.0, 0.039, r.choice(foil), 8, 1)


def foot_rail(A, a0, a1, z, out, mat, every=1.2):      # brass, before a bar
    A.pipe('rail', [(a0, -out, z), (a1, -out, z)], 0.024, mat, 12, 1); n = max(2, round((a1 - a0) / every) + 1)
    for i in range(n): x = a0 + 0.1 + (a1 - a0 - 0.2) * i / (n - 1); A.pipe('arm', [(x, -out, z), (x, -0.0, z + 0.05)], 0.011, mat, 8, 1); A.turn('rose', [[0.032, 0], [0.03, 0.01], [0.012, 0.016]], x, 0, z + 0.05, mat, 12, 1); A.turn('ring', [[0.03, -0.018], [0.03, 0.018]], x, -out, z, mat, 12, 0)
    for x, s in ((a0, -1), (a1, 1)): A.turn('knob', [[0.024, 0.0], [0.03, 0.008], [0.03, 0.02], [0.018, 0.034], [0.0, 0.038]] if s > 0 else [[0.0, -0.038], [0.018, -0.034], [0.03, -0.02], [0.03, -0.008], [0.024, 0.0]], x, -out, z, mat, 12, 0)


def cloth_drop(A, r, z, mat, drop=0.28, waves=9, square=False):      # a cloth over a table: round (r) or square (half a side), hanging in folds
    n = waves * 8; V, F = [(0, 0, z)], []; rnd = A.K.rnd; ph = rnd.random() * 6
    def edge(t):
        if not square: return r
        c, s = abs(math.cos(t)), abs(math.sin(t)); return r / max(c, s)
    for i in range(n):
        t = TAU * i / n; e = edge(t); c, s = math.cos(t), math.sin(t); w = math.sin(t * waves + ph + 0.6 * math.sin(3 * t))
        for q, h, k in ((e - 0.03, z, 0), (e, z - 0.006, 0), (e + 0.012, z - 0.03, 0.004), (e + 0.02, z - drop * 0.5, 0.014), (e + 0.03, z - drop, 0.028)): V.append(((q + k * w) * c, (q + k * w) * s, h))
    m = 5
    for i in range(n):
        j = (i + 1) % n; F.append((0, 1 + i * m, 1 + j * m))
        for k in range(m - 1): F.append((1 + i * m + k, 1 + i * m + k + 1, 1 + j * m + k + 1, 1 + j * m + k))
    return A.mesh('cloth', V, F, mat, smooth=True, sharp=70)
