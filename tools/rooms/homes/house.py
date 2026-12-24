# house.py: what the homes are built with besides the kit: walls with openings in any of them, windows with frames and sashes, doors with panels, cupboards, curtains, frames, paper, cables.
# A place on a wall is (a, out, z): a along the wall (x for front and rear, y for left and right), out: how far into the wall (away from the room), z up.
import math, json, random
import numpy as np
import bpy
from mathutils import Vector, Matrix
D2R = math.pi / 180


def thrift(K):      # no more sides and bends than an eye can tell, whatever is asked for: what is round may be half a millimeter off, small edges are taken off with one cut. (A home has a thousand small things: this halves what they weigh)
    if getattr(K, 'thrifty', 0): return
    K.thrifty = 1; turn, pipe, box = K.turn, K.pipe, K.box; sides = lambda r, off: math.ceil(math.pi / math.acos(1 - off / max(r, off * 1.5)))
    K.turn = lambda name, profile, x, y, z, mat, n=32, col='shell': turn(name, profile, x, y, z, mat, min(n, max(7, sides(max(q[0] for q in profile), 0.0006))), col)
    def thin_pipe(name, pts, r, mat, n=10, cyclic=False, res=6, col='shell'): pts = [tuple(q) for q in pts]; step = sum(math.dist(a, b) for a, b in zip(pts, pts[1:])) / max(1, len(pts) - 1); return pipe(name, pts, r, mat, 4 if r < 0.0035 else 7 if r < 0.009 else n, cyclic, min(res, 2 if step < 0.035 else 3 if step < 0.14 else 5), col)
    K.pipe = thin_pipe; K.box = lambda name, x0, y0, z0, x1, y1, z1, mat, bevel=0.0, seg=2, col='shell': box(name, x0, y0, z0, x1, y1, z1, mat, bevel, 1 if bevel < 0.006 else min(seg, 2) if bevel < 0.02 else seg, col)


class House:
    def __init__(H, K): H.K = K; H.rnd = random.Random(7); thrift(K)

    # ------------------------------------------------------------------------- where things go
    def at(H, wall, a, out, z): K = H.K; return {'front': (a, -out, z), 'rear': (a, K.d + out, z), 'left': (-K.w / 2 - out, a, z), 'right': (K.w / 2 + out, a, z)}[wall]
    def box(H, name, wall, a0, a1, o0, o1, z0, z1, mat, bevel=0.0, seg=2, col='shell'): p, q = H.at(wall, a0, o0, z0), H.at(wall, a1, o1, z1); return H.K.box(name, *[min(u, v) for u, v in zip(p, q)], *[max(u, v) for u, v in zip(p, q)], mat, bevel, seg, col)
    def turned(H, objs, x=0, y=0, z=0, h=180, rx=0, ry=0, s=1.0):      # things built at 0, 0, 0 with their front to -y are set down here, looking to h (the points themselves move, so that nothing of it is left to do later)
        M = Matrix.Translation((x, y, z)) @ Matrix.Rotation((180 - h) * D2R, 4, 'Z') @ Matrix.Rotation(rx * D2R, 4, 'X') @ Matrix.Rotation(ry * D2R, 4, 'Y') @ Matrix.Scale(s, 4)
        for o in objs if isinstance(objs, (list, tuple)) else [objs]: o.data.transform(M)
        return objs
    def part(H, objs, name, pivot, cut=None):      # several things as one that moves about a point
        K = H.K; me = K.join(objs, name); me.transform(Matrix.Translation(-Vector(pivot))); o = bpy.data.objects.new(name, me); K.col['shell'].objects.link(o); o.location = pivot; o['part'] = name; return o
    def new(H, f):      # what a function has built
        have = set(bpy.data.objects); f(); return [o for o in bpy.data.objects if o not in have]
    def cutout(H, o, tool): m = o.modifiers.new('cut', 'BOOLEAN'); m.object = tool; m.operation = 'DIFFERENCE'; m.solver = 'EXACT'; H.K.apply(o); bpy.data.objects.remove(tool); return o

    # ------------------------------------------------------------------------- the shell
    # mats: {'front': m or (lower, upper, height), ...}; holes: [dict(wall, a0, a1, z0, z1, deep, reveal: what the sides of the opening are made of), ...]
    def walls(H, mats, holes=(), reveal=None, deep=0.24):      # (every wall runs a little past its neighbors, the floor and the ceiling, behind them: where two only meet, a dot here and there stays open between them and the bright day shines through)
        K = H.K; w, d, h = K.w / 2, K.d, K.h
        for wall, m in mats.items():
            lo, hi, zs = m if isinstance(m, tuple) else (m, m, None); a0, a1 = (-w - 0.012, w + 0.012) if wall in ('front', 'rear') else (-0.012, d + 0.012); mine = [q for q in holes if q['wall'] == wall]; A = sorted({a0, a1, *[q[k] for q in mine for k in ('a0', 'a1')]}); Z = sorted({-0.012, h + 0.012, *([zs] if zs else []), *[q[k] for q in mine for k in ('z0', 'z1')]}); V, F, M = [], [], []
            for i in range(len(A) - 1):
                for j in range(len(Z) - 1):
                    u, v = (A[i] + A[i + 1]) / 2, (Z[j] + Z[j + 1]) / 2
                    if any(q['a0'] < u < q['a1'] and q['z0'] < v < q['z1'] for q in mine): continue
                    s = (A[i], A[i + 1]) if wall in ('rear', 'left') else (A[i + 1], A[i]); n = len(V); V += [H.at(wall, s[0], 0, Z[j]), H.at(wall, s[1], 0, Z[j]), H.at(wall, s[1], 0, Z[j + 1]), H.at(wall, s[0], 0, Z[j + 1])]; F.append((n, n + 1, n + 2, n + 3)); M.append(0 if zs is None or v > zs else 1)
            o = K.add('wall_' + wall, V, F, [hi] if hi is lo else [hi, lo]); o.data.polygons.foreach_set('material_index', M); K.uv(o)
            for q in mine:      # the four sides of an opening
                e, r = q.get('deep', deep), q.get('reveal', reveal) or hi; c = [(q['a0'], q['z0']), (q['a1'], q['z0']), (q['a1'], q['z1']), (q['a0'], q['z1'])]; V, F = [], []
                for i in range(4):
                    if i == 0 and q['z0'] <= 0: continue
                    (a, z), (b, y) = c[i], c[(i + 1) % 4]; n = len(V); V += [H.at(wall, a, 0, z), H.at(wall, b, 0, y), H.at(wall, b, e, y), H.at(wall, a, e, z)]; F.append((n, n + 1, n + 2, n + 3) if wall in ('rear', 'left') else (n + 3, n + 2, n + 1, n))
                K.add('reveal', V, F, r)

    def floor(H, mat, ceil, x0=None, x1=None, y0=0.0, y1=None):
        K = H.K; x0, x1, y1 = -K.w / 2 if x0 is None else x0, K.w / 2 if x1 is None else x1, K.d if y1 is None else y1; K.add('floor', [(x0, y0, 0), (x1, y0, 0), (x1, y1, 0), (x0, y1, 0)], [(0, 1, 2, 3)], mat)
        if ceil: K.add('ceil', [(x0, y1, K.h), (x1, y1, K.h), (x1, y0, K.h), (x0, y0, K.h)], [(0, 1, 2, 3)], ceil)

    def along(H, name, prof, mat, gaps=(), z=0.0):      # a molding all round the room, left out where a door is: prof [[out from the wall, up], ...]; gaps [(wall, a0, a1), ...]
        K = H.K; w, d = K.w / 2, K.d
        for wall, p, q in (('front', (w, 0), (-w, 0)), ('left', (-w, 0), (-w, d)), ('rear', (-w, d), (w, d)), ('right', (w, d), (w, 0))):
            i = 0 if wall in ('front', 'rear') else 1; g = sorted([(min(b, c), max(b, c)) for a, b, c in gaps if a == wall]); lo, hi = min(p[i], q[i]), max(p[i], q[i]); at, runs = lo, []
            for b, c in g: runs.append((at, b)); at = c
            runs.append((at, hi))
            for b, c in runs:
                if c - b < 0.02: continue
                P = [(b, p[1]), (c, p[1])] if i == 0 else [(p[0], b), (p[0], c)]
                if (q[i] - p[i]) < 0: P.reverse()
                e = 0.0005; ends = [(b <= lo + e, c >= hi - e)]; o = K.sweep(name, [(-x, y) if False else (x, y) for x, y in P][::-1], [[u, v + z] for u, v in prof], mat); n = len(prof)
                for k, corner in ((0, (c if (q[i] - p[i]) > 0 else b)), (1, (b if (q[i] - p[i]) > 0 else c))):      # where two walls meet the molding is mitred, elsewhere it ends square
                    if min(abs(corner - lo), abs(corner - hi)) > e: continue
                    s = 1 if abs(corner - lo) < e else -1
                    for m in range(n): v = o.data.vertices[k * n + m]; (v.co.__setitem__(i, corner + s * prof[m][0]))

    # ------------------------------------------------------------------------- windows: cols, rows: where it is divided, 0..1; out: how far into the wall the glass is
    def window(H, wall, a0, a1, z0, z1, frame, cols=(), rows=(), out=0.13, fw=0.05, sash=0.042, deep=0.07, glass=None, opens=(), latch=None, pane=True):
        K = H.K; g = glass or K.glass(); b = lambda n, u0, u1, v0, v1, o0, o1, e=0.004: H.box(n, wall, u0, u1, o0, o1, v0, v1, frame, e, 1)
        b('frame', a0, a0 + fw, z0, z1, out - deep / 2, out + deep / 2); b('frame', a1 - fw, a1, z0, z1, out - deep / 2, out + deep / 2); b('frame', a0 + fw, a1 - fw, z1 - fw, z1, out - deep / 2, out + deep / 2); b('frame', a0 + fw, a1 - fw, z0, z0 + fw, out - deep / 2, out + deep / 2); A = [a0 + fw] + [a0 + (a1 - a0) * c for c in cols] + [a1 - fw]
        for c in A[1:-1]: b('mullion', c - fw / 2, c + fw / 2, z0 + fw, z1 - fw, out - deep / 2, out + deep / 2)
        for i in range(len(A) - 1):
            u0, u1 = A[i] + (fw / 2 if i else 0), A[i + 1] - (fw / 2 if i < len(A) - 2 else 0); Z = [z0 + fw] + [z0 + (z1 - z0) * r for r in (rows[i] if rows and isinstance(rows[0], (list, tuple)) else rows)] + [z1 - fw]
            for v in Z[1:-1]: b('transom', u0, u1, v - fw / 2, v + fw / 2, out - deep / 2, out + deep / 2)
            for j in range(len(Z) - 1):
                v0, v1 = Z[j] + (fw / 2 if j else 0), Z[j + 1] - (fw / 2 if j < len(Z) - 2 else 0); s = sash if (i, j) in opens else 0; o0, o1 = out - 0.026, out + 0.02
                if s:
                    b('sash', u0 + .003, u0 + s, v0 + .003, v1 - .003, o0, o1, 0.005); b('sash', u1 - s, u1 - .003, v0 + .003, v1 - .003, o0, o1, 0.005); b('sash', u0 + s, u1 - s, v0 + .003, v0 + s, o0, o1, 0.005); b('sash', u0 + s, u1 - s, v1 - s, v1 - .003, o0, o1, 0.005)
                    if latch: m = (u0 + u1) / 2; H.box('latch', wall, m - 0.022, m + 0.022, o0 - 0.012, o0, v1 - s + 0.008, v1 - s + 0.024, latch, 0.003); H.box('latch', wall, m - 0.007, m + 0.007, o0 - 0.03, o0 - 0.01, v1 - s + 0.006, v1 - s + 0.075, latch, 0.003)
                p = [(u0 + s, v0 + s), (u1 - s, v0 + s), (u1 - s, v1 - s), (u0 + s, v1 - s)]; V = [H.at(wall, a, out, z) for a, z in p]; K.add('glass', V, [(3, 2, 1, 0)] if wall in ('front', 'right') else [(0, 1, 2, 3)], g)
                if pane: K.panes = K.panes if getattr(K, 'panes', None) else []; l, r = (u1 - s, u0 + s) if wall in ('front', 'right') else (u0 + s, u1 - s); K.panes.append(dict(a=[round(q, 3) for q in H.at(wall, l, out, 0)[:2]], b=[round(q, 3) for q in H.at(wall, r, out, 0)[:2]], z0=round(v0 + s, 3), z1=round(v1 - s, 3)))

    def casing(H, wall, a0, a1, z0, z1, mat, w=0.085, t=0.018, sill=None, floor=False):      # the boards round an opening; sill: how far a windowsill comes into the room
        b = lambda u0, u1, v0, v1, q=t, e=0.004: H.box('casing', wall, u0, u1, -q, 0, v0, v1, mat, e)
        b(a0 - w, a0, 0 if floor else z0, z1 + w * 0.0); b(a1, a1 + w, 0 if floor else z0, z1); b(a0 - w - 0.012, a1 + w + 0.012, z1, z1 + w * 1.12, t + 0.004); b(a0 - w - 0.022, a1 + w + 0.022, z1 + w * 1.12, z1 + w * 1.12 + 0.016, t + 0.016)
        if sill: H.box('sill', wall, a0 - w - 0.03, a1 + w + 0.03, -sill, 0.10, z0 - 0.028, z0, mat, 0.007, 3); b(a0 - w, a1 + w, z0 - 0.10, z0 - 0.028)

    # a door leaf at 0, 0, 0 (hinges at x = 0 when hinge is 'l', it goes to +x; front to -y), panels: [(x0, z0, x1, z1), ...] as shares of the leaf
    def leaf(H, w, h, mat, panels=((.16, .07, .84, .40), (.16, .47, .84, .93)), t=0.038, knob=None, plate=None, hinge='l', knob_z=0.95):
        K = H.K; o = []; X = sorted({0, 1, *[q[0] for q in panels], *[q[2] for q in panels]}); P = [(a * w, b * h, c * w, d * h) for a, b, c, d in panels]
        def solid(name, x0, z0, x1, z1, y0, y1, e): o.append(K.box(name, x0, y0, z0, x1, y1, z1, mat, e))
        # stiles and rails as one slab with the panels let into both sides
        slab = K.box('leaf', 0, -t / 2, 0, w, t / 2, h, mat, 0.003); o.append(slab)
        for x0, z0, x1, z1 in P:
            for s in (-1, 1):
                m = 0.011; tool = K.box('tool', x0, s * t / 2 - m if s > 0 else s * t / 2 - 0.02, z0, x1, s * t / 2 + 0.02 if s > 0 else s * t / 2 + m, z1, mat); H.cutout(slab, tool); y = s * (t / 2 - m); f = K.box('field', x0 + 0.03, min(y, y + s * 0.007), z0 + 0.03, x1 - 0.03, max(y, y + s * 0.007), z1 - 0.03, mat, 0.0065, 1); o.append(f)
        K.uv(slab)
        if knob:
            kx = (w - 0.065) if hinge == 'l' else 0.065
            for s in (-1, 1):
                if plate: o.append(K.box('plate', kx - 0.024, s * t / 2 - (0.003 if s < 0 else 0), knob_z - 0.10, kx + 0.024, s * t / 2 + (0.003 if s > 0 else 0), knob_z + 0.08, plate, 0.0015))
                q = K.turn('knob', [[0.011, 0], [0.011, 0.022], [0.016, 0.03], [0.026, 0.042], [0.028, 0.054], [0.022, 0.066], [0.001, 0.071]], 0, 0, 0, knob, 20); q.data.transform(Matrix.Translation((kx, s * t / 2, knob_z)) @ Matrix.Rotation((90 if s < 0 else -90) * D2R, 4, 'X')); o.append(q)
        if hinge == 'r': [q.data.transform(Matrix.Translation((-w, 0, 0))) for q in o]
        return o

    # ------------------------------------------------------------------------- cloth that hangs: a curtain from x0 to x1 along a wall, gathered (full: how much more cloth than width)
    def curtain(H, wall, a0, a1, z0, z1, mat, out=-0.09, folds=9, amp=0.035, seed=1, flare=1.0, tie=None, nz=14, per=8, uv=1.0, thick=0.0):
        from soft import Grid, lay
        K = H.K; r = random.Random(seed); nx = folds * per; g = Grid(a1 - a0, z1 - z0, nx, nz); ph = [r.uniform(-0.5, 0.5) for _ in range(folds + 2)]; am = [r.uniform(0.75, 1.25) for _ in range(folds + 2)]; P = []
        for j in range(nz + 1):
            v = j / nz; low = 1 - v; k = 0.55 + 0.45 * low * flare; pin = 1.0
            if tie: q = (v - tie[0]) / 0.5; pin = 1 - (1 - tie[1]) * math.exp(-q * q * 9) if v > tie[0] else 1 - (1 - tie[1]) * math.exp(-q * q * 26)
            for i in range(nx + 1):
                u = i / nx; f = u * folds; n = int(min(f, folds - 1e-6)); t = f - n; a = am[n] * (1 - t) + am[n + 1] * t; q = f * 2 * math.pi + 0.55 * low * (ph[n] * (1 - t) + ph[n + 1] * t) + 0.25 * math.sin(3.1 * low + n); s = math.sin(q); s = math.copysign(abs(s) ** 0.8, s); x = u + 0.22 / folds * math.cos(q) * k
                c = 0.0 if not tie else tie[2]; x = c + (x - c) * pin; P.append(H.at(wall, a0 + (a1 - a0) * x, out + amp * a * k * s * (0.6 + 0.4 * pin), z0 + (z1 - z0) * v + (0.004 * s if j == 0 else 0)))
        cloth = (a1 - a0) * 1.9; F = g.faces(); q = g.square(np.stack([(g.u / g.w + 0.5) * cloth, g.v - g.v.min()], 1)); U = np.stack([q[:-1, :-1], q[:-1, 1:], q[1:, 1:], q[1:, :-1]], 2).reshape(-1, 4, 2) * uv
        if wall in ('rear', 'left'): F, U = F, U
        else: F, U = F[:, ::-1], U[:, ::-1]
        return lay(K, 'curtain', np.array(P), F, mat, U, thick=thick)
    def rod(H, wall, a0, a1, z, mat, out=-0.09, r=0.011, ball=True):
        K = H.K; K.pipe('rod', [H.at(wall, a0, out, z), H.at(wall, a1, out, z)], r, mat, 10, res=1)
        for a in (a0, a1): o = K.turn('ball', [[0.001, -0.026], [0.018, -0.018], [0.024, 0], [0.018, 0.018], [0.001, 0.026]], *H.at(wall, a, out, z), mat, 14)
        for a in (a0 + 0.12, a1 - 0.12): K.pipe('arm', [H.at(wall, a, 0, z + 0.02), H.at(wall, a, out * 0.6, z + 0.015), H.at(wall, a, out, z - 0.004)], r * 0.7, mat, 8, res=3); H.box('foot', wall, a - 0.014, a + 0.014, -0.006, 0, z - 0.02, z + 0.055, mat, 0.003)

    # ------------------------------------------------------------------------- small things
    def paper(H, mat, w, h, x, y, z, rz=0.0, curl=0.006, up=(0, 0, 1), wall=None, tilt=0.0, n=3, lift=0.0012, name='paper'):      # a sheet lying on something (or pinned to a wall: a, z), its corners not quite flat; the picture fills it
        K = H.K; V, F, U = [], [], []; r = H.rnd; c = [r.uniform(0.2, 1) * curl for _ in range(4)]; a = rz * D2R; ca, sa = math.cos(a), math.sin(a)
        for j in range(n + 1):
            for i in range(n + 1): u, v = i / n, j / n; k = lift + sum(q * (s ** 3) * (t ** 3) for q, s, t in zip(c, (1 - u, u, u, 1 - u), (1 - v, 1 - v, v, v))); p, q = (u - 0.5) * w, (v - 0.5) * h; p, q = p * ca - q * sa, p * sa + q * ca; V.append(H.at(wall, x + (p if wall in ('rear', 'left') else -p), -k, z + q) if wall else (x + p, y + q, z + k))
        for j in range(n):
            for i in range(n): b = j * (n + 1) + i; F.append((b, b + 1, b + n + 2, b + n + 1)); U += [(i / n, j / n), ((i + 1) / n, j / n), ((i + 1) / n, (j + 1) / n), (i / n, (j + 1) / n)]
        o = K.add(name, V, F, mat, smooth=True, uv=False); o.data.uv_layers.new(name='uv').data.foreach_set('uv', np.array(U, 'f4').ravel()); return o
    def cable(H, pts, mat, r=0.0024): return H.K.pipe('cable', pts, r, mat, 5, res=4)
    def book(H, w, h, t, cover, paper, x=0, y=0, z=0, rz=0, stand=True):      # stands on z with its spine to -y (or lies, spine to -y)
        K = H.K; o = []; c = 0.0022; e = 0.004
        if stand: o += [K.box('b', -t / 2, 0, 0, -t / 2 + c, w, h, cover, 0.0008, 1), K.box('b', t / 2 - c, 0, 0, t / 2, w, h, cover, 0.0008, 1), K.box('b', -t / 2, -0.001, 0, t / 2, c, h, cover, 0.001, 1), K.box('p', -t / 2 + c, c, e, t / 2 - c, w - e, h - e, paper)]
        else: o += [K.box('b', -h / 2, 0, 0, h / 2, w, c, cover, 0.0008, 1), K.box('b', -h / 2, 0, t - c, h / 2, w, t, cover, 0.0008, 1), K.box('b', -h / 2, -0.001, 0, h / 2, c, t, cover, 0.001, 1), K.box('p', -h / 2 + e, c, c, h / 2 - e, w - e, t - c, paper)]
        M = Matrix.Translation((x, y, z)) @ Matrix.Rotation(rz * D2R, 4, 'Z'); [q.data.transform(M) for q in o]; return o
    def shelf_of_books(H, x0, x1, y, z, colors, paper, h=(0.17, 0.25), d=(0.12, 0.18), lean=True):      # books side by side from x0 to x1, spines to -y
        K, r = H.K, H.rnd; x = x0; out = []
        while x < x1 - 0.012:
            t = r.uniform(0.014, 0.045); hh = r.uniform(*h); w = min(r.uniform(*d), d[1])
            if x + t > x1: break
            q = H.book(w, hh, t, K.paint(r.choice(colors), 0.55), paper); a = -r.uniform(5, 13) if lean and r.random() < 0.05 else 0; M = Matrix.Translation((x + t / 2 + (0.03 if a else 0), y + r.uniform(0, 0.012), z)) @ Matrix.Rotation(a * D2R, 4, 'Y'); [o.data.transform(M) for o in q]; out += q; x += t + 0.0008 + (0.05 if a else 0)
        return out
