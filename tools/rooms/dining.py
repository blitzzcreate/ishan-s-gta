# What the smaller restaurants have in common (izakaya, lotus, spice, grill, scoop): wood with its grain the right way, cushions, cloth, slats, tables with their seats, a kitchen behind a pass,
# and the small fittings that hang on every wall and ceiling. Every function takes the kit K first; lengths in meters, headings as in the kit (0 into the room, 90 to the right, 180 to the street).
import bpy, bmesh, kit, math, json
from mathutils import Vector, noise

D2R = math.pi / 180
def fwd(h): return math.sin(h * D2R), math.cos(h * D2R)      # the way a heading looks, on the plan
def side(h): return math.cos(h * D2R), -math.sin(h * D2R)      # to the right of it
def to(x, y, h, f=0.0, r=0.0): a, b = fwd(h), side(h); return x + a[0] * f + b[0] * r, y + a[1] * f + b[1] * r      # f ahead of a point and r to its right


# Slots that all rooms of this kind have, so that a look can give a place its own: floor wall wall2 ceil (ceiling) front, top (of the counter or bar) table (tops) wood (all other joinery) tiles seat accent (metal trim)
# panel (the color the room is known by) lamp; tile and metal are the crockery and the steel of the library's things. A look need not name them all: same says which other slot a missing one goes with
def looks(L, **same):
    for l in L:
        for a, b in same.items():
            if a not in l and b in l: l[a] = l[b]
    return L


# ------------------------------------------------------------------------- pictures on things
def grain(K, o, axis=None, off=None):      # wood: its grain runs along the thing (its longest side, or axis 0, 1, 2), which is upward in the pictures of the library
    me = o.data; u = me.uv_layers.get('uv') or me.uv_layers.new(name='uv'); vs = me.vertices
    if axis is None: d = [max(v.co[i] for v in vs) - min(v.co[i] for v in vs) for i in range(3)]; axis = d.index(max(d))
    a, b = off or (K.rnd.random() * 9, K.rnd.random() * 9)
    for p in me.polygons:
        n = p.normal; ax = max(range(3), key=lambda i: abs(n[i])); r = [i for i in range(3) if i != ax]; g, c = (axis, next(i for i in r if i != axis)) if axis in r else r
        for li in p.loop_indices: v = vs[me.loops[li].vertex_index].co; u.data[li].uv = (v[c] + a + 0.37 * ax, v[g] + b)
    return o


def plank(K, name, x0, y0, z0, x1, y1, z1, mat, bevel=0.002, seg=1, axis=None, **k): return grain(K, K.box(name, x0, y0, z0, x1, y1, z1, mat, bevel, seg, **k), axis)


# ------------------------------------------------------------------------- soft things
def soft(K, name, x0, y0, z0, x1, y1, z1, mat, r=0.03, puff=(0, 0, 0.02), seams=(), n=5, s=2, wob=0.0, col='shell'):
    # a cushion: a box with round edges (r), its sides puffed out by so much along x, y, z; seams: [(axis, where, how deep), ...]: lines sewn in across it; wob: how uneven it is; n: how finely it is cut up between the round corners (one number, or one for x, y, z)
    c = Vector(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)); H = Vector(((x1 - x0) / 2, (y1 - y0) / 2, (z1 - z0) / 2)); r = min(r, *H); q = H - Vector((r, r, r)); L = []
    for ax in range(3):      # the lines of the net along each side: where in the core, and how far round the corner
        a = [(-q[ax], math.tan(-math.pi / 4 * (1 - i / s))) for i in range(s + 1)]; b = [(-u, -t) for u, t in reversed(a)]; m_ = n[ax] if isinstance(n, tuple) else n if q[ax] > 0.04 else 1; mid = [-q[ax] + 2 * q[ax] * i / m_ for i in range(1, m_)]
        for A, w, dp in seams:
            if A == ax: k = w - c[ax]; mid = [m for m in mid if abs(m - k) > 0.022] + [k - 0.012, k, k + 0.012]
        L.append(a + [(m, 0.0) for m in sorted(mid)] + b)
    V, F, at, seed = [], [], {}, K.rnd.random() * 50
    def put(p):
        k = tuple(round(v, 5) for v in p)
        if k not in at: at[k] = len(V); V.append(tuple(p))
        return at[k]
    for ax in range(3):
        A, B = [i for i in range(3) if i != ax]
        for sg in (-1, 1):
            rows = []
            for cu, du in L[A]:
                row = []
                for cv, dv in L[B]:
                    core, d = Vector((0, 0, 0)), Vector((0, 0, 0)); core[ax], core[A], core[B], d[ax], d[A], d[B] = sg * q[ax], cu, cv, sg, du, dv; d.normalize(); p = core + d * r; f = 1.0
                    for i in (A, B): f *= max(0.0, 1 - (p[i] / H[i]) ** 2) ** 0.9
                    dp = sum(dd * math.exp(-((p[SA] - (w - c[SA])) / 0.011) ** 2) for SA, w, dd in seams if SA != ax); p[ax] += sg * (puff[ax] * f - (dp if f > 0.02 else 0))
                    if wob: p += Vector([wob * f * noise.noise(Vector((p[0] * 5 + seed, p[1] * 5, p[2] * 5 + i * 9))) for i in range(3)])
                    row.append(put(p + c))
                rows.append(row)
            for i in range(len(rows) - 1):
                for j in range(len(rows[0]) - 1):
                    f = (rows[i][j], rows[i + 1][j], rows[i + 1][j + 1], rows[i][j + 1]); f = f if (sg > 0) != (ax == 1) else f[::-1]
                    if len(set(f)) > 2: F.append(tuple(dict.fromkeys(f)))
    return K.add(name, V, F, mat, smooth=True, col=col)


def stripes(o, mat, f):      # some of a thing's faces in a second surface: where f(x, y, z) of their middle says so
    me = o.data; me.materials.append(mat); k = len(me.materials) - 1
    for p in me.polygons: c = p.center; p.material_index = k if f(c.x, c.y, c.z) else p.material_index
    return o


def cloth(K, name, w, h, mat, folds=5, deep=0.02, nx=24, nz=8, thick=0.0015, hem=0.0, phase=0.0, col='shell'):      # a cloth that hangs from z = 0 down, w wide along x, seen from both sides: its folds are shallow at the rod and deep at the foot
    V, F = [], []; f = lambda x, z: deep * (0.35 + 0.65 * z) * (math.sin(x * folds * 2 * math.pi + phase) + 0.35 * math.sin(x * folds * 4.7 * math.pi + phase * 2.3 + z)) + 0.012 * z * math.sin(phase * 3 + x * 3)
    for sd in (0, 1):
        o = len(V)
        for j in range(nz + 1):
            for i in range(nx + 1): u, v = i / nx, j / nz; V.append(((u - 0.5) * w * (1 - 0.02 * v), f(u, v) + (thick if sd else -thick), -v * h - hem * math.sin(u * math.pi) * v))
        for j in range(nz):
            for i in range(nx): a = o + j * (nx + 1) + i; q = (a, a + nx + 1, a + nx + 2, a + 1); F.append(q if not sd else q[::-1])
    ob = K.add(name, V, F, mat, smooth=True, col=col); me = ob.data; u = me.uv_layers['uv']
    for p in me.polygons:
        for li in p.loop_indices: v = me.vertices[me.loops[li].vertex_index].co; u.data[li].uv = (v.x + w / 2, v.z + h)
    return ob


# ------------------------------------------------------------------------- walls inside a room
def partition(K, name, a, b, t, holes, front, back=None, reveal=None, z0=0.0, z1=None, solid=True):
    # a wall from a to b ([x, y]), t thick, its front on the right hand as one goes from a to b, with holes [(from, to, foot, head), ...] in meters along it. What is a doorway can be walked through
    ax, ay = a; L = math.hypot(b[0] - ax, b[1] - ay); ux, uy = (b[0] - ax) / L, (b[1] - ay) / L; nx, ny = uy, -ux; z1 = z1 or K.h; back = back or front; reveal = reveal or front
    us = sorted({0.0, L, *[u for h in holes for u in h[:2]]}); zs = sorted({z0, z1, *[max(z0, z) for h in holes for z in h[2:]]}); hole = lambda u, z: any(h[0] < u < h[1] and h[2] < z < h[3] for h in holes); at = lambda u, z, o: (ax + ux * u + nx * o, ay + uy * u + ny * o, z)
    for sg, m in ((0.5, front), (-0.5, back)):
        V, F, ix = [], [], {}
        def v(i, j):
            if (i, j) not in ix: ix[i, j] = len(V); V.append(at(us[i], zs[j], sg * t))
            return ix[i, j]
        for i in range(len(us) - 1):
            for j in range(len(zs) - 1):
                if not hole((us[i] + us[i + 1]) / 2, (zs[j] + zs[j + 1]) / 2): f = (v(i, j), v(i + 1, j), v(i + 1, j + 1), v(i, j + 1)); F.append(f if sg > 0 else f[::-1])
        K.add(name + ('_f' if sg > 0 else '_b'), V, F, m)
    R = lambda n, q: K.add(n, q, [(0, 1, 2, 3)], reveal); h = t / 2
    for i, (p, q, lo, hi) in enumerate(holes):      # the inside of each hole
        R('rev_l%d' % i, [at(p, lo, h), at(p, lo, -h), at(p, hi, -h), at(p, hi, h)]); R('rev_r%d' % i, [at(q, lo, -h), at(q, lo, h), at(q, hi, h), at(q, hi, -h)]); R('rev_t%d' % i, [at(p, hi, h), at(p, hi, -h), at(q, hi, -h), at(q, hi, h)])
        if lo > z0: R('rev_b%d' % i, [at(p, lo, -h), at(p, lo, h), at(q, lo, h), at(q, lo, -h)])
    if solid:
        s = 0.0
        for p, q, lo, hi in sorted(holes) + [(L, L, 0, 9)]:
            if lo < 0.3 and hi > 1.7:
                if p - s > 0.01: x0, y0, _ = at(s, 0, -h); x1, y1, _ = at(p, 0, h); K.block(min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1), z1)
                s = q


# ------------------------------------------------------------------------- lamps
def paper(K, name, r, h, ribs=14, shape=2.0, mouth=0.09, color='#ffcf9a', strength=2.6, frame=None, n=40, low=0.0):
    # a paper lamp as a prop: round (shape 2), or flatter (3) and boxier (5); mouth: how wide it is open at top and bottom; its origin is the middle. The paper is brightest round the bulb and darker on the ribs and toward the rims
    frame = frame or K.paint('#1a1816', 0.6); glow = K.glow(color, strength, slot='lamp')
    def build(K):
        P = []
        for i in range(ribs * 2 + 1):
            v = i / (ribs * 2); s = 2 * v - 1; e = max(mouth, r * max(0.0, 1 - abs(s) ** shape) ** (1 / shape)); P.append([e + (0.012 * r if i % 2 else 0), -h / 2 + h * v])
        o = K.turn(name, P, 0, 0, 0, glow, n); b = bmesh.new(); b.from_mesh(o.data); bmesh.ops.delete(b, geom=[f for f in b.faces if len(f.verts) > 4], context='FACES'); b.to_mesh(o.data); b.free()      # (open at both ends)
        def f(x, y, z): v = (z / h + 0.5) * ribs * 2; rib = 0.80 if round(v) % 2 == 0 else 1.0; return rib * (0.42 + 0.58 * math.exp(-((z - low * h) / (0.36 * h)) ** 2))
        K.tone(o, f)
        for z in (-h / 2, h / 2): K.turn('rim', [[mouth - 0.004, z - 0.004], [mouth + 0.004, z - 0.004], [mouth + 0.004, z + 0.004], [mouth - 0.004, z + 0.004]], 0, 0, 0, frame, 20)
        K.pipe('wire', [(-mouth, 0, h / 2), (mouth, 0, h / 2)], 0.0025, frame, 4, res=1); K.pipe('stem', [(0, 0, h / 2), (0, 0, h / 2 - 0.1)], 0.012, frame, 8, res=1)
    return K.own(name, build)


def hang(K, name, x, y, z, up, lm=700, k=2700, r=0.09, cord=None, group='main', drop=0.0, **tag):      # a lamp of the kind above at height z on its cord from the ceiling, with the light that belongs to it. (The cord goes on into the shade: in some looks a lamp of another height hangs there)
    o = K.put(name, x, y, z, solid=False, h=K.rnd.uniform(0, 360), **tag); o.visible_shadow = False; cord = cord or K.paint('#141313', 0.6); K.pipe('cord', [(x, y, K.h), (x, y, z + min(up, 0.05))], 0.0032, cord, 6, res=1); K.turn('rose', [[0.05, K.h - 0.022], [0.052, K.h - 0.004], [0.052, K.h]], x, y, 0, cord, 20)
    K.lamp('bulb', x, y, z - drop, lm=lm, k=k, r=r, group=group); return o


# ------------------------------------------------------------------------- doors, slats, tables
def door(K, x, y, h, w=0.86, high=2.1, leaf=None, frame=None, metal=None, sign=None, kick=False, name='door'):      # a closed door in a wall: x, y the middle of its foot on the face of the wall, h: which way that face looks. sign: a picture (K.slot) on a small plate at eye height
    leaf = leaf or K.paint('#3a3531', 0.5); frame = frame or K.paint('#26221f', 0.5); metal = metal or K.mat('steel_brushed')
    key = '%s_%d_%d' % (name, w * 1000, high * 1000)
    if 'prop:' + key not in K.kept:
        def build(K):      # its front toward -y
            K.box('leaf', -w / 2 + 0.004, -0.022, 0.008, w / 2 - 0.004, 0.0, high - 0.004, leaf, 0.002, 1)
            for s in (-1, 1): K.box('jamb', s * (w / 2 + 0.06), -0.036, 0, s * w / 2, 0, high + 0.06, frame, 0.003, 1)
            K.box('head', -w / 2 - 0.06, -0.036, high, w / 2 + 0.06, 0, high + 0.06, frame, 0.003, 1); x = w / 2 - 0.07; K.turn('rose', [[0.001, 0], [0.026, 0], [0.026, 0.008], [0.001, 0.008]], 0, 0, 0, metal, 18).data.transform(turnx(90, (x, -0.022, 1.02))); K.pipe('lever', [(x, -0.03, 1.02), (x, -0.07, 1.02), (x - 0.02, -0.078, 1.02), (x - 0.12, -0.078, 1.02)], 0.009, metal, 10, res=4)
            for z in (0.25, 1.05, high - 0.25): K.box('hinge', -w / 2 - 0.004, -0.03, z - 0.05, -w / 2 + 0.008, -0.02, z + 0.05, metal, 0.002, 1)
            if kick: K.box('kick', -w / 2 + 0.03, -0.0245, 0.02, w / 2 - 0.03, -0.022, 0.24, metal, 0.0008, 1)
            if sign: K.box('plate', -0.085, -0.028, 1.45, 0.085, -0.022, 1.62, metal, 0.002, 1); K.add('sign', [(-0.075, -0.0285, 1.46), (0.075, -0.0285, 1.46), (0.075, -0.0285, 1.61), (-0.075, -0.0285, 1.61)], [(0, 1, 2, 3)], sign)
        K.own(key, build)
    return K.put(key, x, y, h=h, solid=False)


def turnx(deg, at=(0, 0, 0)): from mathutils import Matrix; return Matrix.Translation(at) @ Matrix.Rotation(deg * D2R, 4, 'X')


def slats(K, name, w, z0, z1, mat, pitch=0.06, wide=0.022, deep=0.04, rail=0.035, solid=()):      # a screen of upright slats as a prop, w wide along x, from z0 to z1, a rail over and under them
    def build(K):
        n = max(2, round(w / pitch)); p = w / n
        for i in range(n): x = -w / 2 + p * (i + 0.5); plank(K, 'slat', x - wide / 2, -deep / 2, z0 + rail, x + wide / 2, deep / 2, z1 - rail, mat, 0.0015)
        for a, b in ((z0, z0 + rail), (z1 - rail, z1)): plank(K, 'rail', -w / 2, -deep / 2 - 0.006, a, w / 2, deep / 2 + 0.006, b, mat, 0.002)
    return K.own(name, build, solid=solid)


# somebody's place at a table: the chair a little out of line, and the marks that go with it. tx, ty: the edge of the table in front of them; back: how far behind the edge the seat is
def seat(K, prop, tx, ty, h, table, back=0.24, z=0.45, sort='chair', at=None, off=0.52, by=0.03, deg=6, plate=0.2, out=None, **tag):      # out: (how far it has been left standing back, how far it is turned): the mark stays where one sits
    x, y = to(tx, ty, h, -back); q = K.slack(x, y, h, by, deg); c = (*to(q[0], q[1], h, -out[0]), q[2] + out[1]) if out else q; o = K.put(prop, c[0], c[1], h=c[2], **tag) if prop else None; at = at or to(x, y, h, 0.0, off); at = to(at[0], at[1], h, -out[0] - 0.09) if out else at; p = to(tx, ty, h, plate)
    s = K.kept['prop:' + prop][1].get('seat') if prop else None; e = to(q[0], q[1], h, -s['y'], 0) if s else q; z = s['z'] if s else z      # (where one sits on it, and how high, is known of the chairs of the library)
    K.mark('seat', e[0], e[1], z, h, table=table, sort=sort, at=[round(at[0], 3), round(at[1], 3)], plate=[round(p[0], 3), round(p[1], 3)]); return o


def bench(K, name, w, seat, base, toe, high=1.0, channels=0.32, cap=None, z=0.455, deep=0.47, puff=0.012, lean=0.03, solid=True):
    # one side of a booth as a prop: w wide along x, whoever sits on it looks toward -y; its back stands on the line y = 0 (put two of them back to back 0.17 m apart). channels: how far apart the seams of the back are
    def build(K):
        h = w / 2; K.box('toe', -h + 0.03, -deep + 0.11, 0, h - 0.03, 0.02, 0.07, toe); plank(K, 'base', -h + 0.01, -deep + 0.04, 0.07, h - 0.01, 0.03, z - 0.105, base, 0.004); soft(K, 'pad', -h + 0.015, -deep, z - 0.105, h - 0.015, 0.0, z, seat, 0.028, (0.0, 0.008, 0.016), [(0, 0.0, 0.010)] if w > 0.9 else [], n=6, wob=0.004)
        n = max(1, round(w / channels)); s = [(0, -h + w * i / n, 0.012) for i in range(1, n)]; o = soft(K, 'back', -h + 0.015, -0.035, z + 0.045, h - 0.015, 0.035, high - 0.03, seat, 0.028, (0, puff, 0.004), s, n=max(5, n + 1))
        for v in o.data.vertices: v.co.y += lean * (v.co.z - z) / (high - z)      # (it leans back a little)
        if cap: plank(K, 'cap', -h, -0.05 + lean, high - 0.025, h, 0.05 + lean, high + 0.01, cap, 0.004)
        for s in (-1, 1): plank(K, 'cheek', s * h - 0.009, -deep + 0.06, 0.07, s * h + 0.009, 0.05, z - 0.09, base, 0.003, axis=1)
    return K.own(name, build, solid=[[-w / 2, -deep, w / 2, 0.05, high]] if solid else [])


def strand(K, name, ways, r, mat):      # thin wires as one thing, each with three sides (nobody sees more): ways: [(points, whether it closes), ...]
    V, F = [], []
    for P, closed in ways:
        P = [Vector(p) for p in P]; n = len(P); b = len(V); up = Vector((0.31, 0.17, 0.93))
        for i, p in enumerate(P):
            t = ((P[(i + 1) % n] if closed or i < n - 1 else p) - (P[i - 1] if closed or i else p)).normalized(); s = t.cross(up); s = (s if s.length > 0.05 else t.cross(Vector((1, 0, 0)))).normalized(); q = s.cross(t); up = q if s.length else up
            V += [tuple(p + (s * math.cos(a) + q * math.sin(a)) * r) for a in (0.0, 2.0944, 4.18879)]
        F += [(b + 3 * i + j, b + 3 * ((i + 1) % n) + j, b + 3 * ((i + 1) % n) + (j + 1) % 3, b + 3 * i + (j + 1) % 3) for i in range(n if closed else n - 1) for j in range(3)]
    return K.add(name, V, F, mat, smooth=True)


def ribbon(K, name, pts, r, mat, n=8, **k): return K.pipe(name, pts, r, mat, n, res=1, **k)


def picture(K, name, slot, a, b, z0, z1, out=0.012, frame=None, wide=0.02, deep=0.025, glow=0, rough=0.6):      # a picture the game paints, flat on a wall, from a to b ([x, y], left to right as one looks at it); frame: what its frame is made of
    L = math.hypot(b[0] - a[0], b[1] - a[1]); u = ((b[0] - a[0]) / L, (b[1] - a[1]) / L); n = (u[1], -u[0]); P = lambda s, z, o: (a[0] + u[0] * s + n[0] * o, a[1] + u[1] * s + n[1] * o, z)
    m = slot if not isinstance(slot, str) else K.slot(slot, round(L, 3), round(z1 - z0, 3), rough=rough, glow=glow); K.add(name, [P(0, z0, out), P(L, z0, out), P(L, z1, out), P(0, z1, out)], [(0, 1, 2, 3)], m)
    if frame:
        for s0, s1, y0, y1 in ((-wide, 0, z0 - wide, z1 + wide), (L, L + wide, z0 - wide, z1 + wide), (0, L, z0 - wide, z0), (0, L, z1, z1 + wide)):
            q = [P(s, z, o) for s in (s0, s1) for o in (0.001, deep) for z in (y0, y1)]; o = K.add(name + '_f', q, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], frame); o.data.flip_normals() if o.data.polygons[3].normal.dot(Vector((n[0], n[1], 0))) < 0 else None; K.bevel(o, 0.0025, 1)


# ------------------------------------------------------------------------- floors
def floor(K, mat, x0=None, y0=0.0, x1=None, y1=None, z=0.0, lanes=(), rough=(), step=0.22, edge=0.16, lane=0.10, blot=0.05, name='floor', slabs=None, joint=None):
    # a floor that has been walked on: darker toward the walls where no mop gets, duller along the lanes people take ([[x, y], ...], how wide) and where chairs are pushed about (x, y, how far), with blotches. It takes the place of the kit's own.
    # slabs: how big the slabs of a concrete floor are, about: each has the picture turned another way, so that it does not repeat, and a sawn joint (joint: its surface) round it
    x0, x1, y1 = -K.w / 2 if x0 is None else x0, K.w / 2 if x1 is None else x1, y1 or K.d; old = bpy.data.objects.get(name)
    if old: bpy.data.objects.remove(old)
    nx, ny = max(1, round((x1 - x0) / step)), max(1, round((y1 - y0) / step)); V = [(x0 + (x1 - x0) * i / nx, y0 + (y1 - y0) * j / ny, z) for j in range(ny + 1) for i in range(nx + 1)]; F = [(j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i) for j in range(ny) for i in range(nx)]
    o = K.add(name, V, F, mat); s = K.rnd.random() * 40
    if slabs:
        a, b = max(1, round((x1 - x0) / slabs)), max(1, round((y1 - y0) / slabs)); cx, cy = [round(nx * i / a) for i in range(a + 1)], [round(ny * i / b) for i in range(b + 1)]; T = {(i, j): (K.rnd.randrange(4), K.rnd.random() * 5, K.rnd.random() * 5) for i in range(a) for j in range(b)}; u = o.data.uv_layers['uv'].data
        for p in o.data.polygons:
            i, j = p.index % nx, p.index // nx; t, du, dv = T[max(k for k in range(a) if cx[k] <= i), max(k for k in range(b) if cy[k] <= j)]
            for li in p.loop_indices: v = o.data.vertices[o.data.loops[li].vertex_index].co; w = ((v.x, v.y), (-v.y, v.x), (-v.x, -v.y), (v.y, -v.x))[t]; u[li].uv = (w[0] + du, w[1] + dv)
        joint = joint or K.paint('#2b2a28', 0.9); [K.box('joint', x0 + (x1 - x0) * k / nx - 0.002, y0, z, x0 + (x1 - x0) * k / nx + 0.002, y1, z + 0.0006, joint) for k in cx[1:-1]]; [K.box('joint', x0, y0 + (y1 - y0) * k / ny - 0.002, z, x1, y0 + (y1 - y0) * k / ny + 0.002, z + 0.0006, joint) for k in cy[1:-1]]
    def near(x, y, P):
        d = 9.0
        for (ax, ay), (bx, by) in zip(P, P[1:]): L = (bx - ax) ** 2 + (by - ay) ** 2 or 1e-9; u = max(0, min(1, ((x - ax) * (bx - ax) + (y - ay) * (by - ay)) / L)); d = min(d, math.hypot(x - ax - u * (bx - ax), y - ay - u * (by - ay)))
        return d
    def f(x, y, _):
        q = min(x - x0, x1 - x, y - y0, y1 - y); t = 1 - edge * math.exp(-q / 0.18)
        for P, w in lanes: t -= lane * math.exp(-(near(x, y, P) / w) ** 2) * (0.75 + 0.5 * noise.noise(Vector((x * 1.7 + s, y * 1.7, 3))))
        for cx, cy, w in rough: t -= 0.06 * math.exp(-((x - cx) ** 2 + (y - cy) ** 2) / w ** 2)
        return t - blot * (0.5 + 0.5 * noise.noise(Vector((x * 0.9 + s, y * 0.9, 1)))) - 0.03 * noise.noise(Vector((x * 4 + s, y * 4, 2)))
    return K.tone(o, f)


# ------------------------------------------------------------------------- sheets with round holes, lattices, lamps of cloth and cane
def sheet(K, name, outer, holes, place, mat, toward=None):      # a flat sheet with holes: outlines as [[u, v], ...]; place(u, v) -> where that is in the room; toward: the way it looks
    b = bmesh.new(); E = []
    for P in [outer, *holes]: q = [b.verts.new(place(u, v)) for u, v in P]; E += [b.edges.new((q[i], q[(i + 1) % len(q)])) for i in range(len(q))]
    bmesh.ops.triangle_fill(b, use_beauty=True, use_dissolve=False, edges=E); b.normal_update(); b.verts.index_update(); V = [tuple(v.co) for v in b.verts]; F = [tuple(v.index for v in f.verts) for f in b.faces]; N = [f.normal.copy() for f in b.faces]; b.free()
    if toward: t = Vector(toward); F = [f if n.dot(t) > 0 else f[::-1] for f, n in zip(F, N)]
    return K.add(name, V, F, mat)


def arc(cx, cy, r, a0=0.0, a1=360.0, n=48): full = abs(a1 - a0) >= 359.9; return [[cx + r * math.cos((a0 + (a1 - a0) * i / n) * D2R), cy + r * math.sin((a0 + (a1 - a0) * i / n) * D2R)] for i in range(n if full else n + 1)]


def hoop(K, name, path, a, b, place, mat, closed=True, look='in'):      # a band along an outline [[u, v], ...], from depth a to depth b: the inside of a round hole, a rim. place(u, v, w) -> where; look: 'in' (toward the middle), 'out', or a direction
    n = len(path); V = [Vector(place(u, v, w)) for u, v in path for w in (a, b)]; F = [(2 * i, 2 * ((i + 1) % n), 2 * ((i + 1) % n) + 1, 2 * i + 1) for i in range(n if closed else n - 1)]; c = sum(V, Vector()) / len(V); s = 0.0
    for f in F: m = sum((V[i] for i in f), Vector()) / 4; e = (V[f[2]] - V[f[0]]).cross(V[f[3]] - V[f[1]]); s += e.dot((c - m) * (1 if look == 'in' else -1) if isinstance(look, str) else Vector(look))
    return K.smooth(K.add(name, V, F if s > 0 else [f[::-1] for f in F], mat), 50)


def lattice(K, name, w, h, mat, cells=(4, 7), bar=0.016, deep=0.028, frame=0.034, seed=3):      # a panel of thin bars as a prop: a grid whose squares are broken by shorter bars, by one rule and not at random. Its foot at z = 0
    def build(K):
        nx, nz = cells; W, Z = w - 2 * frame, h - 2 * frame; X = lambda i: -w / 2 + frame + W * i / nx; Y = lambda j: frame + Z * j / nz; B = lambda n, x0, z0, x1, z1, t=bar, d=deep: plank(K, n, x0 - t / 2, -d / 2, z0 - t / 2, x1 + t / 2, d / 2, z1 + t / 2, mat, 0.0012)
        for x0, z0, x1, z1 in ((-w / 2 + frame / 2, frame / 2, -w / 2 + frame / 2, h - frame / 2), (w / 2 - frame / 2, frame / 2, w / 2 - frame / 2, h - frame / 2), (-w / 2 + frame, frame / 2, w / 2 - frame, frame / 2), (-w / 2 + frame, h - frame / 2, w / 2 - frame, h - frame / 2)): B('fr', x0, z0, x1, z1, frame, deep + 0.012)
        for i in range(1, nx): B('v', X(i), Y(0), X(i), Y(nz))
        for j in range(nz):
            for i in range(nx):
                k = (i + 2 * j) % 4      # (each square: a bar across low, a bar across high, both, or open)
                if k in (0, 2): B('a', X(i) + bar / 2, Y(j + (0.28 if k else 0.72)), X(i + 1) - bar / 2, Y(j + (0.28 if k else 0.72)), bar * 0.8, deep * 0.8)
                if k == 1: B('b', X(i + 0.5), Y(j), X(i + 0.5), Y(j + 1), bar * 0.8, deep * 0.8)
                if j and k != 3: B('c', X(i) + bar / 2, Y(j), X(i + 1) - bar / 2, Y(j))
    return K.own(name, build)


def drum(K, name, r, h, frame, color='#ffd6a6', strength=2.2, rods=40, taper=1.0, n=40, inner=0.86):      # a lamp shade as a prop: a glowing drum of silk inside a cage of thin upright rods between two rings; its origin is the middle
    glow = K.glow(color, strength, slot='lamp')
    def build(K):
        q = r * inner; P = [[q * (1 + (taper - 1) * (0.5 - i / 10)), -h / 2 + 0.012 + (h - 0.024) * i / 10] for i in range(11)]; o = K.turn('silk', P, 0, 0, 0, glow, n); b = bmesh.new(); b.from_mesh(o.data); bmesh.ops.delete(b, geom=[f for f in b.faces if len(f.verts) > 4 and f.calc_center_median().z > 0], context='FACES'); b.to_mesh(o.data); b.free()
        K.tone(o, lambda x, y, z: (0.5 + 0.5 * math.exp(-(z / (0.36 * h)) ** 2)) * (0.9 if math.hypot(x, y) < q * 0.5 else 1))
        for z, k in ((-h / 2, 1 + (taper - 1) * 0.5), (h / 2, 1 - (taper - 1) * 0.5), (0.0, 1.0)): K.turn('ring', [[r * k - 0.006, z - 0.005], [r * k + 0.004, z - 0.005], [r * k + 0.004, z + 0.005], [r * k - 0.006, z + 0.005], [r * k - 0.006, z - 0.005]], 0, 0, 0, frame, n)
        for i in range(rods): a = i / rods * 2 * math.pi; k0, k1 = r * (1 + (taper - 1) * 0.5), r * (1 - (taper - 1) * 0.5); K.pipe('rod', [(k0 * math.cos(a), k0 * math.sin(a), -h / 2), (k1 * math.cos(a), k1 * math.sin(a), h / 2)], 0.0035, frame, 4, res=1)
        for a in (0, 1): c, s = math.cos(a * math.pi / 2), math.sin(a * math.pi / 2); K.pipe('spoke', [(-r * c, -r * s, h / 2), (r * c, r * s, h / 2)], 0.003, frame, 4, res=1)
    return K.own(name, build)


# ------------------------------------------------------------------------- arches, pierced lamps
def arch(a0, a1, spring, rise=None, n=20, foot=0.0, point=0.0):      # the outline of an opening, from its left foot up, round and down again: [[u, z], ...]. rise: how high the round part is; point: 0 a half circle, 0.15 two arcs that meet in a soft point
    c, w = (a0 + a1) / 2, (a1 - a0) / 2; P = [[a0, foot]] if spring > foot + 1e-4 else []; R = 1 + point; top = math.sqrt(R * R - point * point); k = (rise / w if rise else top) / top
    for i in range(n + 1): u = i / n * 2 - 1; t = math.asin(top / R) * (1 - abs(u)); P.append([c + math.copysign(w * (R * math.cos(t) - point), u) if abs(u) > 1e-9 else c, spring + w * k * R * math.sin(t)])
    return P + ([[a1, foot]] if spring > foot + 1e-4 else [])


def pierced(K, name, profile, metal, cells=(18, 9), hole=0.66, cord_top=None, glow=('#ffcf90', 9), bulb=0.035, bulb_z=0.0):
    # a lamp of sheet metal as a prop, turned to the profile [[radius, height], ...] and cut through all over with four-cornered holes: its light falls in patterns on walls and ceiling. Its origin is the middle; the bulb hangs at bulb_z
    def build(K):
        nx, nz = cells; L = [0.0]
        for (r0, z0), (r1, z1) in zip(profile, profile[1:]): L.append(L[-1] + math.hypot(r1 - r0, z1 - z0))
        def at(t):
            s = t * L[-1]
            for i in range(len(L) - 1):
                if s <= L[i + 1] + 1e-9: k = (s - L[i]) / max(1e-9, L[i + 1] - L[i]); return profile[i][0] + (profile[i + 1][0] - profile[i][0]) * k, profile[i][1] + (profile[i + 1][1] - profile[i][1]) * k
            return profile[-1]
        P = lambda i, j, o=0.0: (lambda q, a: ((q[0] - o) * math.cos(a), (q[0] - o) * math.sin(a), q[1]))(at(j / nz), i / nx * 2 * math.pi)
        for sd, o in ((0, 0.0), (1, 0.0016)):
            V, F, ix = [], [], {}
            def v(i, j):
                k = (round(i * 1000) % (nx * 1000), round(j * 1000))
                if k not in ix: ix[k] = len(V); V.append(P(i, j, o))
                return ix[k]
            for j in range(nz):
                for i in range(nx):
                    c = [v(i, j), v(i + 1, j), v(i + 1, j + 1), v(i, j + 1)]; solid_ = j in (0, nz - 1); q = []
                    if solid_: q = [tuple(c)]
                    else:
                        h = hole / 2 * (0.62 if (i + j) % 2 else 1.0); d = [v(i + 0.5, j + 0.5 - h), v(i + 0.5 + h, j + 0.5), v(i + 0.5, j + 0.5 + h), v(i + 0.5 - h, j + 0.5)]
                        q = [(c[0], c[1], d[0]), (c[1], d[1], d[0]), (c[1], c[2], d[1]), (c[2], d[2], d[1]), (c[2], c[3], d[2]), (c[3], d[3], d[2]), (c[3], c[0], d[3]), (c[0], d[0], d[3])]
                    F += q if not sd else [f[::-1] for f in q]
            K.smooth(K.add(name, V, F, metal), 60)
        o = K.turn('bulb', [[0.001, bulb_z - bulb], [bulb * 0.7, bulb_z - bulb * 0.7], [bulb, bulb_z], [bulb * 0.7, bulb_z + bulb * 0.7], [0.012, bulb_z + bulb * 1.3], [0.012, bulb_z + bulb * 1.8]], 0, 0, 0, K.glow(*glow), 14); top = profile[-1][1]; K.pipe('stem', [(0, 0, bulb_z + bulb * 1.7), (0, 0, top + 0.02)], 0.006, metal, 6, res=1)
    return K.own(name, build)


# ------------------------------------------------------------------------- the small things on walls and ceilings
def fittings(K, walls=(), ceiling=(), z=None, white=None):      # walls: (what, x, y, the way that wall looks, height, ...); ceiling: (what, x, y, height or None)
    import parts as T
    m = T.fixtures(K); m = dict(m, white=white) if white else m
    for w, x, y, h, *a in walls:
        A = T.At(K, x, y, h); c = a[0] if a else None
        if w == 'outlet': T.outlet(A, m, 0, c or 0.32)
        elif w == 'switch': T.switch(A, m, 0, c or 1.14, a[1] if len(a) > 1 else 2)
        elif w == 'thermostat': T.thermostat(A, m, 0, c or 1.5)
        elif w == 'vent': T.vent(A, m, 0, c, *(a[1:] or (0.5, 0.2)))
        elif w == 'speaker': T.speaker(A, m, 0, c)
        elif w == 'exit': T.exit_sign(A, m, 0, c)
        elif w == 'hooks':
            for i in range(a[1]): T.hook(A, m, (i - (a[1] - 1) / 2) * 0.17, c)
        elif w in ('extinguisher', 'fire_alarm', 'clock', 'camera_dome'): K.put(w, x, y, c or 1.1, h=h, solid=False)
        elif w == 'notice': p = K.paint('#f2efe6', 0.7); A.box('notice', -a[1] / 2, -0.004, c, a[1] / 2, 0, c + a[2], p, 0.0005); [A.face('text', -a[1] / 2 + 0.02, c + a[2] - 0.03 - i * 0.018, a[1] / 2 - 0.02 - 0.03 * (i % 3), c + a[2] - 0.026 - i * 0.018, -0.0045, m['hole']) for i in range(int((a[2] - 0.05) / 0.018))]
    for w, x, y, *a in ceiling:
        t = a[0] if a and a[0] else (z or K.h)
        if w == 'sprinkler': T.sprinkler(K, m, x, y, t)
        elif w == 'smoke': T.smoke(K, m, x, y, t)
        elif w == 'camera': T.camera(K, m, x, y, t)
        elif w == 'vent':
            A = T.At(K, x, y, 180, t); s = (a[1] if len(a) > 1 else 0.5) / 2; A.box('vent', -s, -s, -0.008, s, s, 0, m['white'], 0.002)
            for i in range(9): q = -s + 0.03 + (2 * s - 0.06) * i / 8; A.quad('gap', [(-s + 0.03, q - 0.012, -0.0085), (s - 0.03, q - 0.012, -0.0085), (s - 0.03, q + 0.006, -0.0085), (-s + 0.03, q + 0.006, -0.0085)][::-1], m['hole'])
        elif w == 'speaker': T.At(K, x, y, 180, t).turn('spk', [[0.001, -0.004], [0.075, -0.004], [0.09, -0.002], [0.092, 0]], 0, 0, 0, m['white'], 24)


def shelf_of(K, x, y0, y1, z, h, things, top=9.0, gap=(0.03, 0.1), deep=0.0):      # things on a shelf along the wall x, one beside the other from y0 to y1, as long as there is room. things: [[prop, how wide, how high], ...]: the first that fits is taken and goes to the end of the list, so that the next shelf goes on where this one stopped
    y = y0
    while True:
        i = next((i for i, q in enumerate(things) if q[2] <= top and y + q[1] <= y1), None)
        if i is None: break
        q = things.pop(i); things.append(q); K.put(q[0], x + K.rnd.uniform(-deep, deep), y + q[1] / 2, z, h=h + K.rnd.uniform(-9, 9), solid=False); y += q[1] + K.rnd.uniform(*gap)
        if K.rnd.random() < 0.18: y += 0.12      # (a gap where something has been taken away)


def on(K, x, y, z, h, *items):      # small things on a table or counter, as seen by somebody who looks along h: (prop, to the right, away from them, turned by), a little out of line
    for n, a, b, *t in items: q = to(x, y, h, b, a); K.put(n, q[0] + K.rnd.uniform(-.008, .008), q[1] + K.rnd.uniform(-.008, .008), z, h=h + 180 + (t[0] if t else 0) + K.rnd.uniform(-6, 6), solid=False); n in ('candle_lamp', 'candle_votive') and K.lamp('bulb', q[0], q[1], z + (0.19 if n == 'candle_lamp' else 0.05), lm=70 if n == 'candle_lamp' else 14, k=2400, r=0.02)


def have(n): return (kit.LIB / 'props' / n / 'prop.blend').exists()      # is it in the library already? Food for the cases comes from there, a room makes something simpler of its own until it is


# ------------------------------------------------------------------------- crockery for shelves that nobody comes near: few points, the right outline
def crockery(K, colors=('#e9e5da', '#6f8c93', '#3b4a5c', '#c9b79a')):      # dn_bowls, dn_bowls_b, dn_plates, dn_plates_b: stacks, each a turned outline with a little lip for every piece
    g = [K.paint(c, 0.28, coat=0.3) for c in colors]
    def stack(n, r, lip, step, foot, m, slip=0.004):
        def f(K):
            z = 0.0
            for i in range(n):
                x, y = K.rnd.uniform(-slip, slip), K.rnd.uniform(-slip, slip); last = i == n - 1; P = [[foot, z], [r * 0.82, z + lip * 0.45], [r, z + lip], [r - 0.004, z + lip + 0.002]]
                if last: P += [[r * 0.8, z + lip * 0.52], [foot, z + lip * 0.16], [0.001, z + lip * 0.14]]
                K.turn('d', P, x, y, 0, m[i % len(m)], 15); z += step
        return f
    K.own('dn_bowls', stack(5, 0.075, 0.062, 0.023, 0.034, g[:1])); K.own('dn_bowls_b', stack(4, 0.088, 0.075, 0.026, 0.04, g[1:3])); K.own('dn_plates', stack(6, 0.115, 0.018, 0.0105, 0.062, g[:1], 0.003)); K.own('dn_plates_b', stack(5, 0.095, 0.02, 0.011, 0.05, g[2:4], 0.003))


# ------------------------------------------------------------------------- lamps of the library on their cords, a kitchen's back wall
def low(K, name, ax=2): m = K.kept['prop:' + name][1]; return (m.get('box') or [[0, 0, 0], [0, 0, 0]])[0][ax]      # how far a prop that was put down before reaches below its origin


def pendant(K, name, x, y, z, top=None, lm=600, k=2900, lamp='spot', deg=120, r=0.04, up=0.06, cord=None, **tag):      # a hanging lamp of the library with its lower rim at height z, a cord from there to the ceiling (or top), and its light
    o = K.put(name, x, y, 0, h=K.rnd.uniform(0, 360) if name in ('pendant_rattan', 'pendant_paper') else 180, solid=False, **tag); b = low(K, name); o.location.z = z - b; top = top or K.h
    if top - (z - b) > 0.02: K.pipe('cord', [(x, y, top), (x, y, z - b - 0.01)], 0.0032, cord or K.paint('#141313', 0.6), 6, res=1)
    at = K.kept['prop:' + name][1].get('light'); up = at[2] - b if at else up
    if lamp: K.lamp(lamp, x, y, z + up, lm=lm, k=k, r=r, **(dict(deg=deg, soft=0.7) if lamp == 'spot' else {}))
    return o


def line(K, y, things, h=180, z=0.0):      # appliances side by side with their backs along y: [(prop, x of its middle, ...), ...]
    for n, x, *a in things:
        o = K.put(n, x, y, a[0] if a else z, h=h, solid=not a); m = K.kept['prop:' + n][1]
        if m.get('at') == 'floor' or not m.get('at'): b = (m.get('box') or [[0, 0, 0], [0, 0.4, 0]])[1][1]; o.location.y = y - b - 0.02 if h == 180 else y + b + 0.02; [s.update(y=o.location.y) for s in K.solid[-len(m.get('solid', [])):] if 'box' in s and s.get('x') == x] if not a else None
