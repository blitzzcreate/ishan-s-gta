# xkit.py      what copies of real places (rooms/x_*.py) are built with besides parts.py and dining.py: ways with round corners and what runs along them (benches, moldings, ribs), table tops,
# screens cut out of sheet, letters that stand by themselves, and the outside of the house (what is made within `front` belongs to the street: the page lights it by the sun, the sky and the street lamps).
# A thing is made in a place of its own, like in parts.py (At): x to the right as one stands before it, y away from one, z up.
import bpy, bmesh, json, math
from pathlib import Path
from mathutils import Vector, Matrix
import kit
from parts import At, own, TAU, D2R


# ----------------------------------------------------------------------------- the outside
def made(K, f, col='shell'):      # what f builds, as a list
    before = set(K.col[col].objects); f(); return [o for o in K.col[col].objects if o not in before]

def front(K, f):      # f builds something of the outside of the house. What is of one surface is drawn at once, lit by a lamp or not: so all brick of a house has a glow, and it is nothing where nobody has said how much
    L = made(K, f)
    for o in L:
        o['part'] = 'front'
        if o.type == 'MESH' and 'tone' not in o.data.attributes and any('lib' in q and q.get('glow') for q in [json.loads(m['room']) for m in o.data.materials if m and 'room' in m]): K.tone(o, lambda *p: 0.0)
    return L

def leaf(K, part, x, y, z, f):      # something that turns about the upright line at x, y: f(A) builds it as it is when shut, A: a place at the hinge
    L = made(K, lambda: f(At(K, x, y, 180, z))); me = K.join(L, part); me.transform(Matrix.Translation((-x, -y, -z))); o = bpy.data.objects.new(part, me); K.col['shell'].objects.link(o); o.location = (x, y, z); o['part'] = part; return o


# ----------------------------------------------------------------------------- ways
def way(P, r=0.0, closed=False, n=6, step=9.0, cuts=()):      # a way along points [x, y], its corners rounded (r: one radius or one for each point), as [[x, y, nx, ny, s], ...]: n looks to the left of it, s: how far along. step: no piece longer than that; cuts: places along it that get a point of their own (seams)
    P = [Vector(p) for p in P]; m = len(P); R = list(r) if isinstance(r, (list, tuple)) else [r] * m; out = []; left = lambda d: Vector((-d.y, d.x))
    for i, p in enumerate(P):
        if not closed and i in (0, m - 1): d = (P[1] - P[0] if i == 0 else P[-1] - P[-2]).normalized(); out.append((p, left(d))); continue
        a, b = (p - P[i - 1]).normalized(), (P[(i + 1) % m] - p).normalized(); t = math.atan2(a.x * b.y - a.y * b.x, a.dot(b)); q = R[i] * math.tan(abs(t) / 2)
        if R[i] < 1e-4 or abs(t) < 1e-3: v = (left(a) + left(b)).normalized(); out.append((p, v / max(0.3, v.dot(left(a))))); continue
        s = 1 if t > 0 else -1; c = p - a * q + left(a) * R[i] * s; k = max(2, round(n * abs(t) / (math.pi / 2)))
        for j in range(k + 1): e = t * j / k; u = left(a); u = Vector((u.x * math.cos(e) - u.y * math.sin(e), u.x * math.sin(e) + u.y * math.cos(e))); out.append((c - u * R[i] * s, u))
    L, s = [], 0.0; seq = out + ([out[0]] if closed else [])
    for i, (p, v) in enumerate(seq):
        if i:
            p0, v0 = seq[i - 1]; l = (p - p0).length; k = max(1, math.ceil(l / step)); ts = sorted({j / k for j in range(1, k)} | {(c - s) / l for c in cuts if s + 0.004 < c < s + l - 0.004}) if l > 1e-6 else []
            L += [[*(p0.lerp(p, t)), *(v0.lerp(v, t)), s + l * t] for t in ts]; s += l
        L.append([p.x, p.y, v.x, v.y, s])
    return L


def along(A, name, W, prof, mat, bulge=(), every=0.0, sharp=50, caps=False, flip=False, tone=None, turn=False):      # what runs along a way with the same outline all the way: prof [[o, z], ...], o to the left of it, given so that it goes up on the side one sees from the left. bulge: how much each point of the outline swells between two seams that are `every` apart; turn: the picture turned (wood whose grain runs along it)
    V, F, U, T = [], [], [], []; m = len(prof); l = [0.0]
    for a, b in zip(prof, prof[1:]): l.append(l[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
    r = A.K.rnd; ou, ov = r.random() * 7, r.random() * 7
    for x, y, nx, ny, s in W:
        f = 0.0
        if every: c = (s / every) % 1.0; f = max(0.0, 1 - (2 * c - 1) ** 2) ** 0.5
        for j, (o, z) in enumerate(prof): q = o + (bulge[j] * f if bulge else 0); V.append((x + nx * q, y + ny * q, z)); U.append((l[j] + ov, s + ou) if turn else (s + ou, l[j] + ov)); T.append(tone(s, z) if tone else 1)
    for i in range(len(W) - 1):
        for j in range(m - 1): a, b = i * m + j, (i + 1) * m + j; F.append((a, a + 1, b + 1, b))
    if caps: k = (len(W) - 1) * m; F += [tuple(range(m))[::-1], tuple(k + j for j in range(m))]
    if flip: F = [f[::-1] for f in F]
    return A.mesh(name, V, F, mat, smooth=True, sharp=sharp, uv=U, tone=T if tone else None)


def seams(W, every): L = W[-1][4]; n = max(1, round(L / every)); return n, L / n


def bench(A, P, r, back, seat, shell, toe, high=1.06, every=0.62, n=5, ends=(True, True), deep=0.58, z=0.46, piping=None, body=True, box=0.0):
    # a bench along a way (the line of its back; whoever sits on it looks to the left of the way): cushions with seams, a wooden body, its ends closed with panels. box: the ends are wooden boxes that much lower than the back, which comes round over them
    W0 = way(P, r, n=n); m, e = seams(W0, every); W = way(P, r, n=n, cuts=[e * i for i in range(1, m)] + [e * (i + k) for i in range(m) for k in (0.07, 0.5, 0.93)]); K = A.K
    if body: along(A, 'shell', W0, [[0.05, high - 0.03], [0.0, high - 0.03], [0.0, 0.1]], shell); along(A, 'toe', W0, [[0.02, 0.1], [0.02, 0.0]], toe)
    along(A, 'back', W, [[0.13, z - 0.03], [0.15, z + 0.02], [0.155, 0.72], [0.14, high - 0.10], [0.115, high - 0.018], [0.075, high], [0.03, high - 0.012], [0.0, high - 0.031]], back, (0, 0.012, 0.02, 0.018, 0.012, 0.004, 0, 0), e, 70)
    along(A, 'seat', W, [[deep - 0.04, z - 0.17], [deep - 0.004, z - 0.15], [deep, z - 0.05], [deep - 0.012, z - 0.022], [deep - 0.06, z], [0.3, z + 0.004], [0.12, z - 0.01]], seat, (0, 0.003, 0.006, 0.006, 0.004, 0.0, 0), e, 60)
    along(A, 'base', W0, [[deep - 0.055, 0.1], [deep - 0.055, z - 0.16]], shell); along(A, 'toe', W0, [[deep - 0.08, 0.0], [deep - 0.08, 0.1]], toe)
    if piping: along(A, 'piping', W0, [[0.116, high - 0.018], [0.125, high - 0.006], [0.116, high + 0.002], [0.107, high - 0.004]], piping)
    for on, i, j in ((ends[0], 0, 1), (ends[1], -1, -2)):
        if not on: continue
        x, y, nx, ny, _ = W0[i]; d = (Vector(W0[i][:2]) - Vector(W0[j][:2])).normalized(); h = math.degrees(math.atan2(d.x, d.y)); w = A.p(x, y); B = At(K, w.x, w.y, A.deg(h), w.z); c, s = math.cos((180 - h) * D2R), math.sin((180 - h) * D2R); sg = 1 if nx * c + ny * s > 0 else -1      # (the panel looks outward along the way)
        top = high - 0.03 - box; g = [(0, 0.1), (deep + 0.012, 0.1), (deep + 0.012, top if box else z + 0.03), (0.22 if not box else deep + 0.012, top), (0, top)]; g = g if not box else [(0, 0.1), (deep + 0.012, 0.1), (deep + 0.012, top), (0, top)]
        B.prism('end', 1, [(sg * a, c) for a, c in g], -0.05, 0.0, shell, 0.005, 2); B.box('toe', 0, -0.03, 0, sg * (deep - 0.05), 0.0, 0.1, toe, 0)
        if box: B.prism('wrap', 1, [(sg * a, c) for a, c in ((0.0, top), (0.165, top), (0.155, high - 0.05), (0.11, high), (0.03, high), (0.0, high - 0.03))], -0.052, 0.02, back, 0.012)
    return W0


# ----------------------------------------------------------------------------- tables, sheets
def outline(w, d, r, n=4):      # a rectangle with round corners round 0, 0, counterclockwise
    if r < 1e-4: return [(-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2)]
    P = []
    for cx, cy, a in ((w / 2 - r, d / 2 - r, 0), (-w / 2 + r, d / 2 - r, 90), (-w / 2 + r, -d / 2 + r, 180), (w / 2 - r, -d / 2 + r, 270)): P += [(cx + r * math.cos((a + 90 * i / n) * D2R), cy + r * math.sin((a + 90 * i / n) * D2R)) for i in range(n + 1)]
    return P


def slab(A, name, w, d, r, z0, z1, mat, e=0.004, n=4, x=0.0, y=0.0, P=None):      # a table top or a plate with round corners, or of any outline P (counterclockwise)
    P = P or outline(w, d, r, n); m = len(P); V, F, N = [], [], []
    def ring(o, z, nz):
        k = len(V)
        for i, (px, py) in enumerate(P): t = Vector((P[(i + 1) % m][1] - P[i - 1][1], -(P[(i + 1) % m][0] - P[i - 1][0]))).normalized(); V.append((x + px - t.x * o, y + py - t.y * o, z)); N.append((Vector((t.x, t.y, 0)) * (1 - abs(nz)) + Vector((0, 0, nz))).normalized())
        return k
    a, b, c, f = ring(e, z1, 1), ring(0, z1 - e, 0), ring(0, z0 + e, 0), ring(e, z0, -1); F.append(tuple(a + i for i in range(m))); F.append(tuple(f + i for i in reversed(range(m))))
    for p, q in ((a, b), (b, c), (c, f)): F += [(p + i, q + i, q + (i + 1) % m, p + (i + 1) % m) for i in range(m)]
    return A.mesh(name, V, F, mat, nor=N)


def plate(A, name, outer, holes, y, mat, back=False, uv=None):      # an upright sheet that looks to the front (back: away from it), of any outline [[x, z], ...], with holes of any outline
    b = bmesh.new(); E = []
    for P in [outer, *holes]: q = [b.verts.new((u, y, v)) for u, v in P]; E += [b.edges.new((q[i], q[(i + 1) % len(q)])) for i in range(len(q))]
    bmesh.ops.triangle_fill(b, use_beauty=True, use_dissolve=False, edges=E); b.normal_update(); b.verts.index_update(); V = [tuple(v.co) for v in b.verts]; F = [tuple(v.index for v in (f.verts if (f.normal.y < 0) != back else reversed(f.verts))) for f in b.faces]; b.free(); return A.mesh(name, V, F, mat, uv=[uv(v[0], v[2]) for v in V] if uv else None)


def band(A, name, P, y0, y1, mat, closed=False, out=False, sharp=40, turn=True):      # what runs from depth y0 to y1 along an outline [[x, z], ...] in the upright plane: the inside of an opening (out: the outside of a frame). P: counterclockwise as seen from the front
    m = len(P); V, U, F, s = [], [], [], 0.0; r = A.K.rnd; ou, ov = r.random() * 5, r.random() * 5; Q = P + ([P[0]] if closed else [])
    for i, (u, v) in enumerate(Q):
        if i: s += math.hypot(u - Q[i - 1][0], v - Q[i - 1][1])
        for y in (y0, y1): V.append((u, y, v)); U.append((y - y0 + ou, s + ov) if turn else (s + ov, y - y0 + ou))
    for i in range(len(Q) - 1): f = (2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1); F.append(f if not out else f[::-1])
    return A.mesh(name, V, F, mat, smooth=True, sharp=sharp, uv=U)


def gate(x0, x1, z1, r, z0=0.0, n=8):      # the outline of an opening with round upper corners, counterclockwise as seen from the front: from its right foot up, over to the left and down
    P = [(x1, z0)] + [(x1 - r + r * math.cos(t), z1 - r + r * math.sin(t)) for t in [math.pi / 2 * i / n for i in range(n + 1)]]; return P + [(x0 + r - r * math.cos(t), z1 - r + r * math.sin(t)) for t in [math.pi / 2 * (n - i) / n for i in range(n + 1)]] + [(x0, z0)]


def perforated(A, name, nx, nz, cell, bar, r, deep, mat, x=0.0, z=0.0, cut=None, n=2, frame=0.0):      # a screen cut out of a thick sheet, seen from both sides: nx by nz square holes with round corners, its lower left corner at x, z. cut(cx, cz) -> False: that hole and what is round it is left out
    V, F = [], []; h = cell / 2; w = h - bar / 2; C = [(sx * (w - r) + r * math.cos(a * D2R), sz * (w - r) + r * math.sin(a * D2R)) for sx, sz, a0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)) for a in [a0 + 90 * i / n for i in range(n + 1)]]; m = len(C); q = n + 1
    for i in range(nx):
        for j in range(nz):
            cx, cz = x + (i + 0.5) * cell, z + (j + 0.5) * cell
            if cut and not cut(cx, cz): continue
            for s, y in ((1, 0.0), (-1, deep)):
                k = len(V); V += [(cx + a, y, cz + b) for a, b in ((h, h), (-h, h), (-h, -h), (h, -h))] + [(cx + a, y, cz + b) for a, b in C]
                for c in range(4):
                    f = [(k + c, k + 4 + c * q + e + 1, k + 4 + c * q + e) for e in range(n)]; d = (c + 1) % 4; f += [(k + c, k + d, k + 4 + d * q, k + 4 + c * q + n)]; F += [t if s > 0 else t[::-1] for t in f]
            a, b = len(V) - 2 * m - 4, len(V) - m; F += [(a + e, a + (e + 1) % m, b + (e + 1) % m, b + e) for e in range(m)]; kf, kb = a - 4, b - 4
            if not frame:      # its outer edge, also where part of it was left out
                for di, dj, c, d in ((1, 0, 3, 0), (0, 1, 0, 1), (-1, 0, 1, 2), (0, -1, 2, 3)):
                    if not (0 <= i + di < nx and 0 <= j + dj < nz) or cut and not cut(cx + di * cell, cz + dj * cell): F.append((kf + c, kb + c, kb + d, kf + d))
    o = A.mesh(name, V, F, mat)
    if frame: W, H = nx * cell, nz * cell; [A.box('edge', *q, mat, 0.002) for q in ((x - frame, -0.008, z - frame, x, deep + 0.008, z + H + frame), (x + W, -0.008, z - frame, x + W + frame, deep + 0.008, z + H + frame), (x, -0.008, z + H, x + W, deep + 0.008, z + H + frame), (x, -0.008, z - frame, x + W, deep + 0.008, z))]
    return o


def wash(A, name, a0, a1, c0, c1, b, mat, f, na=24, nc=8, flat=None):      # a piece of wall on which lamps shine: mat has a glow, f(a, c) -> 0..1 says how much of it there is where. Nothing else lights a front by night but the street lamps. flat: it lies, at that height, c0 and c1 are its depth, and looks down
    V, T, U = [], [], []
    for j in range(nc + 1):
        for i in range(na + 1): a, c = a0 + (a1 - a0) * i / na, c0 + (c1 - c0) * j / nc; V.append((a, b, c) if flat is None else (a, c, flat)); T.append(min(1.0, max(0.0, f(a, c)))); U.append((a, c))
    F = [(j * (na + 1) + i, j * (na + 1) + i + 1, (j + 1) * (na + 1) + i + 1, (j + 1) * (na + 1) + i) for j in range(nc) for i in range(na)]; return A.mesh(name, V, F if flat is None else [q[::-1] for q in F], mat, uv=U, tone=T)


# ----------------------------------------------------------------------------- letters
FONTS = Path(kit.LIB) / 'fonts'
def spare(K, me, deep, tol):      # the same letters with as few points as their outline needs: what lies less than tol beside the straight line between two others is left out (letters drawn with a brush have hundreds)
    top = [p for p in me.polygons if p.normal.z > 0.9]; use = {}
    for p in top:
        v = list(p.vertices)
        for a, b in zip(v, v[1:] + v[:1]): use[(a, b)] = 1
    nxt = {a: b for a, b in use if (b, a) not in use}; loops = []
    while nxt:
        a0, a = next(iter(nxt)), None; L = [a0]; a = nxt.pop(a0)
        while a != a0 and a in nxt: L.append(a); a = nxt.pop(a)
        loops.append([me.vertices[i].co.xy.copy() for i in L])
    def thin(P):
        if len(P) < 3: return P
        a, b = P[0], P[-1]; d = b - a; l = d.length; far, k = max(((abs(d.x * (p.y - a.y) - d.y * (p.x - a.x)) / l if l > 1e-9 else (p - a).length), i) for i, p in enumerate(P[1:-1], 1)); return thin(P[:k + 1])[:-1] + thin(P[k:]) if far > tol else [a, b]
    cu = bpy.data.curves.new('letters', 'CURVE'); cu.dimensions = '2D'; cu.fill_mode = 'FRONT' if deep <= 0 else 'BOTH'; cu.extrude = deep / 2
    for L in loops:
        k = max(range(len(L)), key=lambda i: (L[i] - L[0]).length); P = thin(L[:k + 1])[:-1] + thin(L[k:] + [L[0]])[:-1]
        if len(P) > 2: s = cu.splines.new('POLY'); s.points.add(len(P) - 1); s.use_cyclic_u = True; [setattr(q, 'co', (p.x, p.y, 0, 1)) for q, p in zip(s.points, P)]
    o = bpy.data.objects.new('letters', cu); K.sc.collection.objects.link(o); new = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o); bpy.data.curves.remove(cu); bpy.data.meshes.remove(me); return new


def letters(A, text, font, size, x, y, z, deep, face, side=None, grow=0.0, fine=3, space=1.0, mid=True, sides=True, thin=0.0):      # letters that stand by themselves, `size` as printers have it (a capital is some two thirds of that), their feet on z, their middle at x, from depth y - deep to y. grow: fatter by so much. The back is left out
    K = A.K; cu = bpy.data.curves.new('letters', 'FONT'); cu.body = text; cu.font = bpy.data.fonts.load(str(FONTS / (font + '.ttf')), check_existing=True); cu.size = size; cu.extrude = deep / 2; cu.offset = grow; cu.resolution_u = fine; cu.space_character = space; cu.align_x = 'CENTER' if mid else 'LEFT'
    o = bpy.data.objects.new('letters', cu); K.sc.collection.objects.link(o); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o); bpy.data.curves.remove(cu)
    if thin: me = spare(K, me, deep, thin)
    V = [(x + v.co.x, y - deep / 2 - v.co.z, z + v.co.y) for v in me.vertices]; Q = [(tuple(p.vertices), p.normal.z) for p in me.polygons]; bpy.data.meshes.remove(me); F = [f for f, nz in Q if nz > 0.9]; S = [f for f, nz in Q if abs(nz) <= 0.9]
    def part(name, F, m): ix = sorted({i for f in F for i in f}); at = {i: k for k, i in enumerate(ix)}; return A.mesh(name, [V[i] for i in ix], [tuple(at[i] for i in f) for f in F], m)
    part('letter_face', F, face); S and sides and part('letter_side', S, side or face)


# ----------------------------------------------------------------------------- a chair of straight pieces
def slat_chair(seat, back, wood, wide=0.43, pad=None, slats=5):      # its back leans and has upright slats in it; seat, back: how high; pad: a cushion of that on the seat -> f(A)
    def f(A):
        w, d = wide / 2, 0.21; t = 0.021; lean = 0.10; bx = lambda n, x0, y0, z0, x1, y1, z1, e=0.004: A.box(n, x0, y0, z0, x1, y1, z1, wood, e, 2 if abs(z1 - z0) > max(abs(x1 - x0), abs(y1 - y0)) else 0 if abs(x1 - x0) > abs(y1 - y0) else 1, (1, 1))
        for s in (-1, 1): bx('leg', s * w - t, -d, 0, s * w + t, -d + 0.04, seat - 0.03); bx('leg', s * w - t, d - 0.03, 0, s * w + t, d + 0.012, seat); A.prism('post', 0, [(d - 0.03, seat - 0.02), (d + 0.012, seat - 0.02), (d + 0.012 + lean, back), (d - 0.018 + lean, back)], s * w - t, s * w + t, wood, 0.004, 1)
        slab(A, 'seat', wide + 0.05, 2 * d + 0.07, 0.03, seat - 0.032 - (0.03 if pad else 0), seat - (0.03 if pad else 0), wood, 0.008, 3, 0, -0.012); pad and slab(A, 'pad', wide + 0.01, 2 * d + 0.03, 0.05, seat - 0.032, seat + 0.012, pad, 0.016, 3, 0, -0.012); z0 = seat + 0.10; P_ = lambda z, y: (y + lean * (z - seat) / (back - seat), z)
        for a, b in ((back - 0.085, back + 0.012), (z0, z0 + 0.045)): A.prism('rail', 0, [P_(a, d - 0.022), P_(a, d + 0.004), P_(b, d + 0.004), P_(b, d - 0.022)], -w + 0.012, w - 0.012, wood, 0.004, 0)
        for i in range(slats): x = (i - (slats - 1) / 2) * (wide - 0.11) / slats; A.prism('slat', 0, [P_(z0 + 0.04, d - 0.015), P_(z0 + 0.04, d - 0.003), P_(back - 0.08, d - 0.003), P_(back - 0.08, d - 0.015)], x - 0.016, x + 0.016, wood, 0.002, 1)
        for y, z in ((-d + 0.02, seat * 0.30), (d - 0.01, seat * 0.42)): bx('rung', -w, y - 0.011, z, w, y + 0.011, z + 0.03, 0.002)
        for s in (-1, 1): bx('rung', s * w - 0.010, -d + 0.03, seat * 0.36, s * w + 0.010, d - 0.01, seat * 0.36 + 0.03, 0.002)
    return f
