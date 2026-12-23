# plib.py: the workbench on which the things of the library are made. P is the kit of the rooms (kit.py) for one single thing: begin, build with the kit's shapes and the few more below, save.
#   p = P('stool_wood'); ...; p.save('wooden bar stool', seat=(0, 0, 0.75), solid=[[-.2, -.2, .2, .2, .76]], source='own')
# A thing is one object "prop" in props/<name>/prop.blend: meters, origin on the floor in the middle (or where it is fixed), front toward -y. meta.json tells its size, look.png shows it.
import sys, os, json, math, time
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path[:0] = [str(HERE.parent), str(HERE)]
import bpy, bmesh, numpy as np
from mathutils import Vector, Matrix
import kit
from kit import LIB, D2R, srgb
WORK = Path(os.environ.get('PROPWORK', HERE.parents[2].parent / 'work')); WORK.mkdir(exist_ok=True)


# how finely round things are made: 1 as told; less for what stands in the background or many times over in a room
FINE = dict(shelf_wire=0.55, shelf_wire_empty=0.7, fridge_glass=0.55, jar_beans=0.7, coffee_grinder=0.7, stack_cups=0.55, stack_paper_cups=0.6, stack_lids=0.5, liquor_row=0.6, wine_row=0.6, plate_stack=0.45, plate_stack_small=0.45, bowl_stack=0.5, bowl_stack_big=0.5, stove_wok=0.5, stove_range=0.5, shelf_wall_steel=0.55, sauce_bottles=0.6, glass_rack=0.55, chandelier=0.65, sink_steel=0.6, pans_hanging=0.6,
            jar_cookies=0.65, pendant_rattan=0.8, syrup_bottles=0.65, drip_stand=0.65, soda_fountain=0.6, fryer=0.55, bottles_plain=0.7, squeeze_row=0.65, string_lights=0.8, bar_tools=0.7, ice_bucket=0.7, juice_dispenser=0.7, tray_stack=0.6, menu_stack=0.6, napkins=0.7, sugar_caddy=0.8, espresso_machine=0.8, containers=0.7, boxes=0.6, dough_box=0.7, chopstick_jar=0.8, straws=0.8, tip_jar=0.75, salt_pepper=0.45, salt_pepper_glass=0.85, bread_basket=0.8, candelabra=0.8, fridge_steel=0.8, oven_deck=0.7, griddle=0.8, utensils=0.75, heat_lamp=0.75, coat_hooks=0.8, order_rail=0.8, floor_lamp=0.8, floor_lamp_arc=0.85, pendant_paper=0.8, oil_bottle=0.6, extinguisher=0.62, table_cloth_round=0.6, table_cloth_square=0.6, table_cloth_two=0.6)

class P(kit.Kit):
    def __init__(p, name, seed=None):
        p.fine = FINE.get(name, 1.0)
        import zlib; super().__init__(name, 1, 1, 1, seed=zlib.crc32(name.encode()) if seed is None else seed); p.t = time.time(); p.own = {}

    def mat(p, name, **over):      # as the kit's, with the size of the surface in the test pictures as well
        new = name + json.dumps(over, sort_keys=True, default=str) not in p.mats; m = super().mat(name, **over)
        if new and not any(n.type == 'MAPPING' for n in m.node_tree.nodes) and (LIB / 'mats' / name).is_dir():
            s = json.loads(m['room'])['size']; N, L = m.node_tree.nodes, m.node_tree.links; u = N.new('ShaderNodeUVMap'); u.uv_map = 'uv'; q = N.new('ShaderNodeMapping'); q.inputs['Scale'].default_value = (1 / s, 1 / s, 1); L.new(u.outputs[0], q.inputs[0])
            for n in list(N):
                if n.type == 'TEX_IMAGE': L.new(q.outputs[0], n.inputs[0])
        if new and over.get('alpha'): t = next((n for n in m.node_tree.nodes if n.type == 'TEX_IMAGE' and Path(n.image.filepath).stem == 'color'), None); t and m.node_tree.links.new(t.outputs[1], m.node_tree.nodes['Principled BSDF'].inputs['Alpha'])      # (a surface with holes)
        return m

    # a surface with pictures of this thing's own, lying beside it as <set>_color / _normal / _rough. Give Pillow pictures or paths; coordinates run 0..1 over them
    def pics(p, sett, color=None, normal=None, rough=None, tint='#ffffff', metal=0.0, k=1.0, alpha=0, two=0, slot=None, src=None, q=92, glow=None):
        d = LIB / 'props' / (src or p.name); d.mkdir(parents=True, exist_ok=True); m = bpy.data.materials.new(sett); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; b = N['Principled BSDF']; b.inputs['Metallic'].default_value = metal; b.inputs['Roughness'].default_value = 0.6 * k
        def tex(what, im, data):
            f = d / f'{sett}_{what}.{"png" if (what == "color" and alpha) or what == "normal" else "jpg"}'
            if im is not None:
                for o in d.glob(f'{sett}_{what}.*'): o.unlink()
                im.save(f, **({} if f.suffix == '.png' else dict(quality=q)))
            if not f.exists(): return None
            t = N.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(str(f)); t.image.colorspace_settings.name = 'Non-Color' if data else 'sRGB'; return t
        c, n, r = tex('color', color, False), tex('normal', normal, True), tex('rough', rough, True)
        if c:
            mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 1; L.new(c.outputs[0], mx.inputs[6]); mx.inputs[7].default_value = (*srgb(tint), 1); L.new(mx.outputs[2], b.inputs['Base Color'])
            if alpha: g = N.new('ShaderNodeMath'); g.operation = 'GREATER_THAN'; g.inputs[1].default_value = 0.5; L.new(c.outputs[1], g.inputs[0]); L.new(g.outputs[0], b.inputs['Alpha'])
        if n: s = N.new('ShaderNodeNormalMap'); L.new(n.outputs[0], s.inputs['Color']); L.new(s.outputs[0], b.inputs['Normal'])
        if r: s = N.new('ShaderNodeMath'); s.operation = 'MULTIPLY'; s.inputs[1].default_value = k; L.new(r.outputs[0], s.inputs[0]); L.new(s.outputs[0], b.inputs['Roughness'])
        w = dict(own=sett, tint=tint, metal=metal, rough=k, alpha=alpha, two=two, slot=slot)
        if src and src != p.name: w['from'] = src
        else: w['home'] = p.name      # (whose pictures they are: rooms make one of all materials that say the same)
        if glow: b.inputs['Emission Strength'].default_value = glow; L.new(c.outputs[0], b.inputs['Emission Color']); w['glow'] = glow
        m['room'] = json.dumps(w); return m

    # ------------------------------------------------------------------------- more shapes
    # picture coordinates in meters with the grain (v) along the length of a piece: along = 'x' 'y' 'z', a vector, or None: its longest side. Each side of the piece gets the picture flat on it
    def grain(p, o, along=None, off=None):
        me = o.data; n = len(me.vertices); co = np.empty(n * 3); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
        if along is None: c = co - co.mean(0); w, V = np.linalg.eigh(c.T @ c); a = V[:, 2]
        else: a = np.array({'x': (1, 0, 0), 'y': (0, 1, 0), 'z': (0, 0, 1)}.get(along, along) if isinstance(along, str) else along, float)
        a = a / np.linalg.norm(a); t = np.eye(3)[int(np.argmin(abs(a)))]; b = np.cross(a, t); b /= np.linalg.norm(b); c = np.cross(a, b); u = me.uv_layers.get('uv') or me.uv_layers.new(name='uv'); r = p.rnd; o0, o1 = off or (r.random() * 5, r.random() * 5)
        k = len(me.loops); li = np.empty(k, int); me.loops.foreach_get('vertex_index', li); fn = np.empty(len(me.polygons) * 3); me.polygons.foreach_get('normal', fn); fn = fn.reshape(-1, 3); lt = np.empty(len(me.polygons), int); me.polygons.foreach_get('loop_total', lt); ln = np.repeat(fn, lt, 0)
        # which of the two sides across the grain a face looks to; an end face gets the end of the wood: both ways across
        db, dc, da = abs(ln @ b), abs(ln @ c), abs(ln @ a); q = co[li]; A, B, C = q @ a, q @ b, q @ c; end = (da > db) & (da > dc); U = np.where(end, B, np.where(db > dc, C, B)); Vv = np.where(end, C, A); uv = np.stack([U + o0, Vv + o1], 1); u.data.foreach_set('uv', uv.ravel()); return o

    def pipe(p, name, pts, r, mat, n=10, cyclic=False, res=6, col='shell'):      # a tube along points, bent smoothly (res 1: straight from point to point), with n sides
        n = max(3, round(n * p.fine)); P_ = [Vector(q) for q in pts]; m = len(P_)
        if res > 1 and m > 2:
            k = max(2, round(min(res, 5) * p.fine)); Q = []; at = (lambda i: P_[i % m]) if cyclic else (lambda i: P_[min(max(i, 0), m - 1)])
            for i in range(m if cyclic else m - 1):
                a, b, c, d = at(i - 1), at(i), at(i + 1), at(i + 2)
                for j in range(k): t = j / k; Q.append(0.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
            if not cyclic: Q.append(P_[-1])
            P_ = Q; m = len(P_)
        V, F, U = [], [], []; L = 0.0; x = None
        for i in range(m):
            t = ((P_[(i + 1) % m] if cyclic or i < m - 1 else P_[i]) - (P_[i - 1] if cyclic or i else P_[i])).normalized(); x = (x - t * x.dot(t)) if x else t.orthogonal(); x = x.normalized() if x.length > 1e-6 else t.orthogonal().normalized(); y = t.cross(x); L += (P_[i] - P_[i - 1]).length if i else 0
            k = 1.0
            if 0 < i < m - 1 and res == 1: a, b = (P_[i] - P_[i - 1]).normalized(), (P_[i + 1] - P_[i]).normalized(); k = min(1.5, 1 / max(0.5, math.cos(a.angle(b, 0) / 2)))
            for j in range(n): a = j / n * 2 * math.pi; V.append(P_[i] + (x * math.cos(a) + y * math.sin(a)) * r * k); U.append(L)
        for i in range(m if cyclic else m - 1): F += [(i * n + j, i * n + (j + 1) % n, ((i + 1) % m) * n + (j + 1) % n, ((i + 1) % m) * n + j) for j in range(n)]
        if not cyclic and r > 0.0015: F += [tuple(reversed(range(n))), tuple((m - 1) * n + j for j in range(n))]
        o = p.add(name, V, F, mat, uv=False, col=col); p.outward(o); u = o.data.uv_layers.new(name='uv'); a0 = p.rnd.random() * 5
        for f in o.data.polygons:
            k = [l for l in f.loop_indices]; js = [o.data.loops[l].vertex_index % n for l in k]; wrap_ = max(js) - min(js) > n / 2
            for l, j in zip(k, js): u.data[l].uv = ((j + (n if wrap_ and j < n / 2 else 0)) / n * 2 * math.pi * r + a0, U[o.data.loops[l].vertex_index] + a0)
        return p.smooth(o, 60 if n > 4 else 180)

    def slab(p, name, w, d, h, mat, r=0.0, n=8, bevel=0.003, seg=2, at=(0, 0, 0), along='y'):      # a flat piece w x d x h standing on z = 0 of "at", corners rounded with r
        n = max(2, round(n * p.fine))
        if r <= 0: pts = [(-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2)]
        else: pts = [(sx * (w / 2 - r) + r * math.cos(a), sy * (d / 2 - r) + r * math.sin(a)) for sx, sy, a0 in ((1, -1, -90), (1, 1, 0), (-1, 1, 90), (-1, -1, 180)) for i in range(n + 1) for a in [(a0 + 90 * i / n) * D2R]]
        return p.plate(name, pts, h, mat, bevel, seg, at, along)

    def plate(p, name, pts, h, mat, bevel=0.003, seg=2, at=(0, 0, 0), along='y'):      # an outline [[x, y], ...] (counterclockwise) made h thick
        m = len(pts); V = [(x + at[0], y + at[1], at[2]) for x, y in pts] + [(x + at[0], y + at[1], at[2] + h) for x, y in pts]; F = [tuple(reversed(range(m))), tuple(range(m, 2 * m))] + [(i, (i + 1) % m, (i + 1) % m + m, i + m) for i in range(m)]
        o = p.outward(p.add(name, V, F, mat, uv=False))
        if bevel: p.bevel(o, bevel, seg if p.fine > 0.85 else 1, 50)
        return p.grain(o, along)

    def disk(p, name, r, h, mat, n=48, bevel=0.003, seg=2, at=(0, 0, 0), along='y'): return p.plate(name, [(r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n)) for i in range(n)], h, mat, bevel, seg, at, along)

    # a bar along points, its section w x d (or round: r) changing on the way: secs [[w, d], ...], one per point. up: where the d side looks
    def bar(p, name, pts, secs, mat, up=(0, -1, 0), round_=0.3, n=12, res=4, cap=True, grain=True):
        n, res = max(4, round(n * p.fine)) if n > 4 else n, max(2, round(res * p.fine)) if res > 1 else 1; P_ = [Vector(q) for q in pts]; S = [tuple(s) if hasattr(s, '__len__') else (s, s) for s in (secs if isinstance(secs, list) else [secs] * len(pts))]
        if res > 1 and len(P_) > 2:      # smooth through the points
            Q, T = [], []
            for i in range(len(P_) - 1):
                a, b, c, d = P_[max(0, i - 1)], P_[i], P_[i + 1], P_[min(len(P_) - 1, i + 2)]
                for k in range(res): t = k / res; Q.append(0.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3)); e = t * t * (3 - 2 * t); T.append(tuple(S[i][j] * (1 - e) + S[i + 1][j] * e for j in (0, 1)))
            Q.append(P_[-1]); T.append(S[-1]); P_, S = Q, T
        up = Vector(up).normalized(); V, F = [], []; m = len(P_)
        for i, q in enumerate(P_):
            t = (P_[min(i + 1, m - 1)] - P_[max(i - 1, 0)]).normalized(); x = t.cross(up); x = x.normalized() if x.length > 1e-4 else t.orthogonal().normalized(); y = x.cross(t).normalized(); w, d = S[i]
            for k in range(n):
                a = (k + 0.5) / n * 2 * math.pi; ca, sa = math.cos(a), math.sin(a); e = 2 / (2 + (1 - round_) * 10); u, v = math.copysign(abs(ca) ** e, ca), math.copysign(abs(sa) ** e, sa); V.append(q + x * u * w / 2 + y * v * d / 2)
        for i in range(m - 1):
            for k in range(n): F.append((i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k))
        if cap: F.append(tuple(reversed(range(n)))); F.append(tuple((m - 1) * n + k for k in range(n)))
        if not cap: a, b, c = V[F[0][0]], V[F[0][1]], V[F[0][2]]; F = [f[::-1] for f in F] if (b - a).cross(c - a).dot((a + b) / 2 - P_[0]) < 0 else F      # (a tube without ends does not turn outward by itself)
        o = p.add(name, V, F, mat, uv=False); p.outward(o) if cap else None; p.smooth(o, 50); return p.grain(o) if grain else o

    def cushion(p, name, w, d, h, mat, r=0.04, puff=0.35, at=(0, 0, 0), n=10, pipe=None):      # a stuffed cushion lying on "at": swollen in the middle, soft at the edges; pipe: a welt along its seams
        nx, ny = max(6, round(n * w / max(w, d))), max(6, round(n * d / max(w, d))); V, F = [], []; idx = {}
        def h_(x, y): a = (1 - abs(2 * x / w) ** 4) * (1 - abs(2 * y / d) ** 4); return h * (1 - puff) / 2 + h * puff / 2 * max(0, a) ** 0.5
        def edge(s, half): return math.copysign(half - (half - abs(s)) ** 1.0, s)
        for side in (1, -1):
            for i in range(nx + 1):
                for j in range(ny + 1):
                    x, y = math.sin((i / nx - 0.5) * math.pi) * w / 2, math.sin((j / ny - 0.5) * math.pi) * d / 2; rr = r * (1 - 0.0); ax, ay = max(0, abs(x) - (w / 2 - rr)) / rr, max(0, abs(y) - (d / 2 - rr)) / rr; k = min(1, math.hypot(ax, ay))
                    if math.hypot(ax, ay) > 1: x = math.copysign(w / 2 - rr + rr * ax / math.hypot(ax, ay), x) if ax else x; y = math.copysign(d / 2 - rr + rr * ay / math.hypot(ax, ay), y) if ay else y
                    z = h_(x, y) * math.sqrt(max(0, 1 - k * k * 0.75)); idx[side, i, j] = len(V); V.append((at[0] + x, at[1] + y, at[2] + h / 2 + side * z))
            for i in range(nx):
                for j in range(ny): q = [idx[side, i, j], idx[side, i + 1, j], idx[side, i + 1, j + 1], idx[side, i, j + 1]]; F.append(tuple(q if side > 0 else reversed(q)))
        rim = [(i, 0) for i in range(nx)] + [(nx, j) for j in range(ny)] + [(i, ny) for i in range(nx, 0, -1)] + [(0, j) for j in range(ny, 0, -1)]
        for a, b in zip(rim, rim[1:] + rim[:1]): F.append((idx[-1, a[0], a[1]], idx[-1, b[0], b[1]], idx[1, b[0], b[1]], idx[1, a[0], a[1]]))
        o = p.add(name, V, F, mat, uv=False); p.smooth(o, 180); p.grain(o, 'y')
        if pipe: 
            for side in (1, -1): p.pipe(name + '_welt', [V[idx[side, a, b]] for a, b in rim], 0.0035, pipe, 6, cyclic=True, res=1)
        return o

    def lathe(p, name, prof, mat, at=(0, 0, 0), n=32, angle=40):      # turned: profile [[radius, height], ...]; open where it begins and ends off the middle. The picture runs round it, upright
        V, F, R = [], [], []; n = max(8, 2 * round(n * p.fine / 2))
        for r, h in prof:
            if r < 1e-6: R.append([len(V)] * n); V.append((at[0], at[1], at[2] + h))
            else: R.append(list(range(len(V), len(V) + n))); V += [(at[0] + r * math.cos(i / n * 2 * math.pi), at[1] + r * math.sin(i / n * 2 * math.pi), at[2] + h) for i in range(n)]
        for a, b in zip(R, R[1:]):
            for i in range(n):
                k = (i + 1) % n; f = [a[i], a[k], b[k], b[i]]; f = [v for q, v in enumerate(f) if v not in f[:q]]
                if len(f) > 2: F.append(tuple(f))
        s = sum((a[0] + b[0]) * (b[1] - a[1]) for a, b in zip(prof, prof[1:])); F = [f[::-1] for f in F] if s < -1e-12 else F      # (told from above down: turned the right way out)
        o = p.add(name, V, F, mat, uv=False); p.wrap(o, at); return p.smooth(o, angle)

    def outward(p, o):      # every closed shape shows its outside
        bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free(); return o

    def two(p, m): w = json.loads(m['room']); w['two'] = 1; m['room'] = json.dumps(w); return m      # a thin thing seen from both sides: leaves, paper, cloth

    def sort(p, m, s): w = json.loads(m['room']); w['sort'] = s; m['room'] = json.dumps(w); return m      # how light goes along or through it: 'cloth', 'leaf', 'shade' (of a lamp), 'wax'

    def wrap(p, o, at=(0, 0, 0)):      # picture coordinates in meters round an upright axis
        me = o.data; u = me.uv_layers.get('uv') or me.uv_layers.new(name='uv'); r0 = max(0.005, max(math.hypot(v.co.x - at[0], v.co.y - at[1]) for v in me.vertices)); a0 = p.rnd.random() * 5
        for f in me.polygons:
            c = f.center; ca = math.atan2(c.y - at[1], c.x - at[0]); flat = abs(f.normal.z) > 0.92
            for l in f.loop_indices:
                v = me.vertices[me.loops[l].vertex_index].co
                if flat: u.data[l].uv = (v.x + a0, v.y + a0)
                else: a = math.atan2(v.y - at[1], v.x - at[0]); a += -2 * math.pi if a - ca > math.pi else 2 * math.pi if ca - a > math.pi else 0; u.data[l].uv = (a * r0 + a0, v.z + a0)
        return o

    def move(p, o, x=0, y=0, z=0, rx=0, ry=0, rz=0, s=1, about=(0, 0, 0)):      # moves the points themselves (degrees; about: the point it turns on)
        a = Matrix.Translation(about); S = s if hasattr(s, '__len__') else (s, s, s); M = Matrix.Translation((x, y, z)) @ a @ Matrix.Rotation(rz * D2R, 4, 'Z') @ Matrix.Rotation(ry * D2R, 4, 'Y') @ Matrix.Rotation(rx * D2R, 4, 'X') @ Matrix.Diagonal((*S, 1)) @ a.inverted()
        for q in (o if isinstance(o, (list, tuple)) else [o]):
            q.data.transform(M)
            if S[0] * S[1] * S[2] < 0: q.data.flip_normals()
        return o

    def copy(p, o): q = o.copy(); q.data = o.data.copy(); (o.users_collection[0] if o.users_collection else p.col['shell']).objects.link(q); return q

    def twin(p, o, axis='x', about=0.0):      # the same on the other side
        r = []
        for q in (o if isinstance(o, (list, tuple)) else [o]):
            c = p.copy(q); i = 'xyz'.index(axis); s = [1, 1, 1]; s[i] = -1; t = [0, 0, 0]; t[i] = 2 * about; c.data.transform(Matrix.Translation(t) @ Matrix.Diagonal((*s, 1))); c.data.flip_normals(); r.append(c)
        return r if isinstance(o, (list, tuple)) else r[0]

    def cut(p, o, tool, keep=False):      # takes one shape out of another
        m = o.modifiers.new('cut', 'BOOLEAN'); m.object = tool; m.operation = 'DIFFERENCE'; m.solver = 'EXACT'; p.apply(o)
        if not keep: bpy.data.objects.remove(tool)
        return o

    def subdiv(p, o, n=2):
        m = o.modifiers.new('s', 'SUBSURF'); m.levels = m.render_levels = n; p.apply(o); return p.smooth(o, 60)

    def thin(p, o, tris):      # fewer triangles, the outline kept; the light on it stays as on the fine one
        n = sum(len(f.vertices) - 2 for f in o.data.polygons)
        if n <= tris: return o
        fine = p.copy(o); m = o.modifiers.new('d', 'DECIMATE'); m.ratio = tris / n; m.use_collapse_triangulate = True; p.apply(o); o.data.polygons.foreach_set('use_smooth', [True] * len(o.data.polygons)); p.light_from(o, fine); bpy.data.objects.remove(fine); return o

    def round_(p, me):      # for every corner of every face: the way it would look if the shape were smooth there: the mean of the faces around that lie within 50 degrees of its own, large ones count more. -> these, the faces' own ways, which face
        nl, nf = len(me.loops), len(me.polygons); fn = np.empty(nf * 3, np.float32); me.polygons.foreach_get('normal', fn); fn = fn.reshape(-1, 3); ar = np.empty(nf, np.float32); me.polygons.foreach_get('area', ar); lt = np.empty(nf, np.int32); me.polygons.foreach_get('loop_total', lt); vi = np.empty(nl, np.int32); me.loops.foreach_get('vertex_index', vi); lf = np.repeat(np.arange(nf), lt); co = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', co)
        _, w = np.unique(np.round(co.reshape(-1, 3), 5), axis=0, return_inverse=True); w = w.ravel()[vi]; order = np.argsort(w, kind='stable'); s = np.searchsorted(w[order], np.arange(w.max() + 2)); own = np.zeros((nl, 3))
        for v in range(len(s) - 1): q = order[s[v]:s[v + 1]]; N = fn[lf[q]]; own[q] = ((N @ N.T > 0.64) * ar[lf[q]][None]) @ N
        own /= np.maximum(1e-12, np.linalg.norm(own, axis=1, keepdims=True)); return own, fn[lf], lf

    def light_from(p, o, fine):      # normals taken over from a finer shape. Where another side lies closer than the right one the normal points somewhere else: there the shape's own is kept
        n = len(o.data.loops); own, fn, lf = p.round_(o.data); m = o.modifiers.new('n', 'DATA_TRANSFER'); m.object = fine; m.use_loop_data = True; m.data_types_loops = {'CUSTOM_NORMAL'}; m.loop_mapping = 'POLYINTERP_NEAREST'; p.apply(o); me = o.data; got = np.empty(n * 3, np.float32); me.corner_normals.foreach_get('vector', got); got = got.reshape(-1, 3).astype(float); got /= np.maximum(1e-6, np.linalg.norm(got, axis=1, keepdims=True))
        bad = ((got * fn).sum(1) < 0.72) | ((got * own).sum(1) < 0.80); got[bad] = own[bad]; me.normals_split_custom_set(got.tolist()); return o

    def level(p, o):      # on flat ground a normal stands upright. Models that come with a relief of their own lean theirs over the edges, and the relief makes up for it: under another surface that would show as a sheen in every corner
        me = o.data; nl = len(me.loops); got = np.empty(nl * 3, np.float32); me.corner_normals.foreach_get('vector', got); got = got.reshape(-1, 3).astype(float); own, fn, lf = p.round_(me); mi = np.empty(len(me.polygons), np.int32); me.polygons.foreach_get('material_index', mi); free = np.array(['own' not in json.loads(m.get('room', '{}')) if m and getattr(p, 'relief', True) else True for m in me.materials] or [True])[mi]
        bad = ((own * fn).sum(1) > 0.9985) & ((got * fn).sum(1) < 0.994) & free[lf]
        if bad.any(): got[bad] = fn[bad]; me.normals_split_custom_set(got.tolist())
        return o

    def all(p): return [o for c in ('shell', 'props') for o in p.col[c].objects if o.type == 'MESH']

    def unbury(p, o, slack=0.0016):      # what lies inside something solid is never seen. It costs triangles, and its light is black, which shows where two surfaces nearly touch (the end of a leg in an arm made with fewer triangles). -> how many faces went
        from mathutils.bvhtree import BVHTree
        me = o.data; nv = len(me.vertices); V = np.empty(nv * 3); me.vertices.foreach_get('co', V); V = V.reshape(-1, 3); F = [tuple(f.vertices) for f in me.polygons]; W = [json.loads(m.get('room', '{}')) if m else {} for m in me.materials] or [{}]; clear = {i for i, w in enumerate(W) if 'glass' in w or 'liquid' in w or w.get('alpha') or w.get('two')}
        E = np.array([(e.vertices[0], e.vertices[1]) for e in me.edges]); L = np.arange(nv)
        while len(E):
            k = np.minimum(L[E[:, 0]], L[E[:, 1]]); M = L.copy(); np.minimum.at(M, E[:, 0], k); np.minimum.at(M, E[:, 1], k); M = M[M]; M = M[M]
            if (M == L).all(): break
            L = M
        piece = np.array([L[f[0]] for f in F]); ids = np.unique(piece); area = np.array([f.area for f in me.polygons]); mi = [f.material_index for f in me.polygons]; B = {}
        for i in ids:
            fs = np.flatnonzero(piece == i); v = V[np.unique(np.concatenate([F[k] for k in fs]))]; sol = [k for k in fs if mi[k] not in clear]; B[i] = (v.min(0) - 1e-4, v.max(0) + 1e-4, sol, area[fs].sum(), fs)
        tree = {}; D = [Vector(d).normalized() for d in ((0.03, 0.05, 1), (0.04, -0.03, -1), (1, 0.06, 0.02), (-1, 0.03, 0.05), (0.05, 1, 0.04), (0.02, -1, -0.06), (0.6, 0.55, 0.5), (-0.55, -0.6, 0.5))]
        def shape(j):
            if j not in tree: fs = [F[k] for k in B[j][2]]; u = np.unique(np.concatenate(fs)); at = {int(x): k for k, x in enumerate(u)}; tree[j] = BVHTree.FromPolygons([tuple(x) for x in V[u]], [[at[x] for x in f] for f in fs])
            return tree[j]
        def inside(q, js):
            for j in js:
                b = B[j]
                if len(b[2]) < 4 or (q < b[0]).any() or (q > b[1]).any(): continue
                v, T = Vector(q), shape(j)
                for d in D:
                    c, n, _, _ = T.ray_cast(v, d)
                    if c is None or n.dot(d) <= 0: break
                else: return True
            return False
        def under(q, n, m, js):      # just below lies the same surface of a bigger piece, and it stays
            for j in js:
                c, w, k, _ = shape(j).ray_cast(Vector(q + n * 0.0002), Vector(-n), slack + 0.0002)
                if c is not None and w.dot(Vector(n)) > 0.3 and not gone[B[j][2][k]] and mi[B[j][2][k]] == m: return True
            return False
        def spots(k): v = V[list(F[k])]; v = np.concatenate([v, (v + np.roll(v, 1, 0)) / 2]); return [C[k], *(C[k] + (v - C[k]) * 0.996), *(C[k] + (v - C[k]) * 0.7), *(C[k] + (v - C[k]) * 0.36)]      # places all over a face
        gone = np.zeros(len(F), bool); N = np.array([f.normal[:] for f in me.polygons]); C = np.array([f.center[:] for f in me.polygons]); near = {}
        for i in ids:
            a = B[i]; near[i] = [j for j in ids if j != i and (B[j][0] <= a[1]).all() and (B[j][1] >= a[0]).all() and len(B[j][2]) >= 4]
            if near[i]:
                for k in a[4]: gone[k] = all(inside(q + N[k] * 0.0003, near[i]) for q in spots(k))
        if gone.any():      # and the rest of an end that peeps out by a hair
            v = np.zeros(nv, bool); v[np.concatenate([F[k] for k in np.flatnonzero(gone)])] = True
            for i in ids:
                big = [j for j in near[i] if B[j][3] > B[i][3]]
                if big:
                    for k in B[i][4]:
                        if not gone[k] and v[list(F[k])].any() and area[k] < 0.004: gone[k] = all(under(q, N[k], mi[k], big) for q in spots(k))
        if gone.any() and not gone.all(): bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table(); keep = [me.corner_normals[l].vector.copy() for k, f in enumerate(me.polygons) if not gone[k] for l in f.loop_indices]; bmesh.ops.delete(bm, geom=[bm.faces[k] for k in np.flatnonzero(gone)], context='FACES'); bm.to_mesh(me); bm.free(); me.normals_split_custom_set([tuple(n) for n in keep])
        return int(gone.sum())

    def join(p, objs=None, name='prop'):
        objs = objs or p.all(); dg = bpy.context.evaluated_depsgraph_get()
        for o in objs:
            if o.modifiers: p.apply(o)
            if o.matrix_basis != Matrix.Identity(4): o.data = o.data.copy() if o.data.users > 1 else o.data; o.data.transform(o.matrix_basis); o.matrix_basis = Matrix.Identity(4)
            if o.data.uv_layers and 'uv' not in o.data.uv_layers: o.data.uv_layers[0].name = 'uv'
        a = objs[0]
        if len(objs) > 1:
            with bpy.context.temp_override(active_object=a, object=a, selected_objects=objs, selected_editable_objects=objs): bpy.ops.object.join()
        a.name = a.data.name = name; return a

    # ------------------------------------------------------------------------- done: into the library
    # solid: 'box' (its own outline), None, or boxes [[x0, y0, x1, y1, z1], ...]; seat: (x, y, z) or (x, y, z, h); at: 'floor' 'table' 'wall' 'ceiling' says how the picture of it is taken
    def save(p, what, solid='box', seat=None, source='own', at='floor', look=True, weld=True, view=None, **more):
        q = sorted({*getattr(p, 'srcs', []), *([source] if isinstance(source, str) else source)} - {'own'}); source = q[0] if len(q) == 1 else q or 'own'      # (whatever was built in from outside is named)
        o = p.join(); k = p.turnout(o); k and print('   (%s: %d faces were inside out)' % (p.name, k)); p.unbury(o); me = o.data; me.calc_loop_triangles(); V = np.empty(len(me.vertices) * 3); me.vertices.foreach_get('co', V); V = V.reshape(-1, 3); a, b = V.min(0), V.max(0); d = LIB / 'props' / p.name; d.mkdir(parents=True, exist_ok=True); used = {f.material_index for f in me.polygons}
        for i in reversed(range(len(me.materials))):
            if i not in used: me.materials.pop(index=i)
        bpy.context.view_layer.update(); o.name = 'prop'; bpy.data.libraries.write(str(d / 'prop.blend'), {o}, fake_user=False, compress=True)
        r = lambda v: [round(float(q), 3) for q in v]; box = [r([a[0], a[1], b[0], b[1], b[2]])] if solid == 'box' else [r(q) for q in solid] if solid else []
        slots = sorted({s for m in me.materials if m and (s := json.loads(m.get('room', '{}')).get('slot'))}); M = dict(what=what, size=r(b - a), box=[r(a), r(b)], solid=box, tris=len(me.loop_triangles), mats=len(me.materials), slots=slots, source=source, at=at, **{**({} if 'light' in more or 'lights' in more else p.shines(o)), **more})
        if seat: M['seat'] = dict(zip('xyzh', list(seat) + [180] * (4 - len(seat))))
        if view: M['view'] = list(view)
        (d / 'meta.json').write_text(json.dumps(M)); p.draft(o, M)
        if look and not os.environ.get('NOLOOK'): p.look(o, d / 'look.png', at, view)
        print('%-20s %5d triangles, %d surfaces, %s m, %.1f s' % (p.name, M['tris'], M['mats'], ' x '.join('%.2f' % q for q in b - a), time.time() - p.t)); return o

    def burn(p): m = p.glow('#ffb04e', 22); w = json.loads(m['room']); w['flame'] = 1; m['room'] = json.dumps(w); return m      # the flame of a candle

    def turnout(p, o):      # no closed piece may be inside out: the page does not draw the inner side of things
        me = o.data; bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table(); seen = set(); wrong = []
        for f0 in bm.faces:
            if f0.index in seen: continue
            L, S, ok = [f0], [f0], True; seen.add(f0.index)
            while S:
                f = S.pop()
                for e in f.edges:
                    if len(e.link_faces) != 2: ok = False
                    for g in e.link_faces:
                        if g.index not in seen: seen.add(g.index); L.append(g); S.append(g)
            if ok and len(L) > 3 and sum(l.vert.co.dot(l.link_loop_next.vert.co.cross(f.loops[0].vert.co)) for f in L for l in f.loops) < 0: wrong += [f.index for f in L]
        bm.free()
        if wrong:
            w = np.zeros(len(me.polygons), bool); w[wrong] = True; lt = np.empty(len(me.polygons), np.int32); me.polygons.foreach_get('loop_total', lt); n = np.empty(len(me.loops) * 3, np.float32); me.corner_normals.foreach_get('vector', n); n = n.reshape(-1, 3).copy(); ls = np.concatenate([[0], np.cumsum(lt)]); [me.polygons[k].flip() for k in wrong]; me.update()
            for k in wrong: n[ls[k]:ls[k + 1]] = -n[ls[k]:ls[k + 1]][::-1] if False else -np.roll(n[ls[k]:ls[k + 1]][::-1], 1, 0)
            me.normals_split_custom_set(n.tolist())
        return len(wrong)

    def shines(p, o):      # where a thing shines, where its candles burn, where its looking glass is: read off the thing itself, for whoever puts lamps and marks into a room
        me = o.data; W = [json.loads(m.get('room', '{}')) if m else {} for m in me.materials]; out = {}
        def lumps(ks, near):      # the faces of these surfaces as loose pieces, near ones as one: [(area, middle, lowest corner's height)]
            fs = [f for f in me.polygons if f.material_index in ks]; up = {}; 
            def root(i):
                while up.setdefault(i, i) != i: i = up[i]
                return i
            for f in fs:
                for v in f.vertices[1:]: up[root(v)] = root(f.vertices[0])
            g = {}
            for f in fs: g.setdefault(root(f.vertices[0]), []).append(f)
            L = [(sum(f.area for f in q), sum((f.center * f.area for f in q), Vector()) / max(1e-9, sum(f.area for f in q)), min(me.vertices[v].co.z for f in q for v in f.vertices)) for q in g.values()]; L.sort(key=lambda q: -q[0]); res = []
            for a, c, z in L:
                k = next((r for r in res if (r[1] / r[0] - c).length < near), None)
                if k: k[0] += a; k[1] += c * a; k[2] = min(k[2], z)
                else: res.append([a, c * a, z])
            return [(a, c / a, z) for a, c, z in res]
        r3 = lambda v: [round(float(q), 3) for q in v]; size = max(o.dimensions) or 1
        fl = {i for i, w in enumerate(W) if w.get('flame')}; gl = {i for i, w in enumerate(W) if 'glow' in w and w.get('glow', 0) >= 0.7 and i not in fl and 'pic' not in w}
        if fl: out['flame'] = [r3((c.x, c.y, z)) for _, c, z in lumps(fl, 0.012)][:12]
        if gl: L = lumps(gl, max(0.05, size * 0.09)); L = [q for q in L if q[0] > L[0][0] * 0.12] if L else []; out.update(dict(light=r3(L[0][1])) if len(L) == 1 else dict(lights=[r3(q[1]) for q in L]) if 1 < len(L) <= 12 else dict(light=r3(sum((q[1] * q[0] for q in L), Vector()) / sum(q[0] for q in L))) if L else {})
        mi = {i for i, w in enumerate(W) if w.get('mirror')}
        if mi: V = np.array([me.vertices[v].co[:] for f in me.polygons if f.material_index in mi and f.normal.y < -0.9 for v in f.vertices]); out['mirror'] = r3([*(V.min(0) + V.max(0)) / 2, *np.ptp(V, 0)[[0, 2]]]) if len(V) else None
        return {k: v for k, v in out.items() if v}

    def draft(p, o, M):      # what preview.py needs to draw it roughly without Blender: work/prev/<name>.npz
        me = o.data; n = len(me.loop_triangles); li = np.empty(n * 3, np.int32); me.loop_triangles.foreach_get('loops', li); vi = np.empty(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', vi); co = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', co); no = np.empty(len(me.loops) * 3, np.float32); me.corner_normals.foreach_get('vector', no); mi = np.empty(n, np.int32); me.loop_triangles.foreach_get('material_index', mi); uv = np.zeros(len(me.loops) * 2, np.float32)
        if me.uv_layers: me.uv_layers['uv' if 'uv' in me.uv_layers else 0].data.foreach_get('uv', uv)
        d = WORK / 'prev'; d.mkdir(exist_ok=True); np.savez(d / (p.name + '.npz'), p=co.reshape(-1, 3)[vi[li]].reshape(-1, 3, 3), n=no.reshape(-1, 3)[li].reshape(-1, 3, 3), uv=uv.reshape(-1, 2)[li].reshape(-1, 3, 2), m=mi, mats=json.dumps([json.loads(m.get('room', '{}')) if m else {} for m in me.materials]), at=M['at'], view=json.dumps(M.get('view')))

    def look(p, o, out, at="floor", view=None, size=400, spp=int(os.environ.get("LOOKSPP", 16))):      # a picture in a quiet studio
        sc = p.sc; V = [Vector(c) for c in o.bound_box]; lo = Vector([min(v[i] for v in V) for i in range(3)]); hi = Vector([max(v[i] for v in V) for i in range(3)]); mid = (lo + hi) / 2; R = max(0.02, (hi - lo).length / 2); view = view or {'floor': (-32, 16), 'table': (-28, 30), 'wall': (-30, 8), 'ceiling': (-30, -14)}[at]; az, el = view[0] * D2R, view[1] * D2R
        keep = []; back = bpy.data.materials.get('_back') or bpy.data.materials.new('_back'); back.use_nodes = True; b = back.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (0.46, 0.455, 0.445, 1); b.inputs['Roughness'].default_value = 0.8
        def obj(name, data): q = bpy.data.objects.new(name, data); sc.collection.objects.link(q); keep.append(q); return q
        def flat(P4): me = bpy.data.meshes.new('_b'); me.from_pydata(P4, [], [(0, 1, 2, 3)]); me.materials.append(back); return obj('_b', me)
        S = 14 * R
        if at in ('floor', 'table'): flat([(-S, -S, lo.z - 1e-4), (S, -S, lo.z - 1e-4), (S, S, lo.z - 1e-4), (-S, S, lo.z - 1e-4)])
        elif at == 'wall': flat([(S, hi.y + 1e-4, -S), (-S, hi.y + 1e-4, -S), (-S, hi.y + 1e-4, S), (S, hi.y + 1e-4, S)])
        else: flat([(-S, S, hi.z + 1e-4), (S, S, hi.z + 1e-4), (S, -S, hi.z + 1e-4), (-S, -S, hi.z + 1e-4)])
        def area(at_, w, h, e, k=(1, 1, 1)):
            l = bpy.data.lights.new('_l', 'AREA'); l.shape = 'RECTANGLE'; l.size, l.size_y = w * R, h * R; l.energy = e * R * R; l.color = k; q = obj('_l', l); q.location = mid + Vector(at_) * R; q.rotation_euler = (mid - q.location).to_track_quat('-Z', 'Y').to_euler()
        up = -1 if at == 'ceiling' else 1
        area((-3.2, -2.6, 3.4 * up), 2.6, 2.6, 150, (1, 0.97, 0.93)); area((3.6, -1.6, 1.4 * up), 1.0, 3.4, 60, (0.9, 0.95, 1)); area((0.5, -0.5 if at == 'wall' else 2.6, 4.2 * up), 3.4, 1.4, 70)
        w = sc.world or bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; N, L = w.node_tree.nodes, w.node_tree.links; N.clear(); q = N.new('ShaderNodeOutputWorld'); b = N.new('ShaderNodeBackground'); L.new(b.outputs[0], q.inputs[0]); t = N.new('ShaderNodeTexGradient'); m = N.new('ShaderNodeMapping'); c = N.new('ShaderNodeTexCoord'); m.inputs['Rotation'].default_value = (0, 90 * D2R, 0); m.inputs['Location'].default_value = (0.5, 0, 0); m.inputs['Scale'].default_value = (0.5, 0.5, 0.5); L.new(c.outputs['Generated'], m.inputs[0]); L.new(m.outputs[0], t.inputs[0]); rp = N.new('ShaderNodeValToRGB'); rp.color_ramp.elements[0].color = (0.1, 0.1, 0.1, 1); rp.color_ramp.elements[1].color = (0.75, 0.78, 0.82, 1); L.new(t.outputs[0], rp.inputs[0]); L.new(rp.outputs[0], b.inputs[0]); b.inputs[1].default_value = 0.8
        cd = bpy.data.cameras.new('_c'); cd.lens = 85; cd.sensor_width = 36; cam = obj('_c', cd); D = Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el))); q = (-D).to_track_quat('-Z', 'Y'); cam.rotation_euler = q.to_euler(); Rm = q.to_matrix(); X, Y = Rm.col[0], Rm.col[1]
        me = o.data; W = [o.matrix_world @ v.co for v in me.vertices]; W = W[::max(1, len(W) // 4000)]; xs, ys = [v.dot(X) for v in W], [v.dot(Y) for v in W]; half = max(max(xs) - min(xs), max(ys) - min(ys)) / 2 * 1.14; c0 = X * (max(xs) + min(xs)) / 2 + Y * (max(ys) + min(ys)) / 2 + D * mid.dot(D); near = max(v.dot(D) for v in W) - mid.dot(D); cam.location = c0 + D * (half / math.tan(math.atan(18 / 85)) + near * 0.8); cd.clip_start = 0.001; cd.clip_end = 1000; sc.camera = cam
        sc.render.engine = 'CYCLES'; cy = sc.cycles; cy.device = 'CPU'; cy.samples = spp; cy.use_denoising = True; cy.max_bounces = 8; cy.transmission_bounces = 8; cy.transparent_max_bounces = 16; cy.caustics_reflective = cy.caustics_refractive = False; cy.use_adaptive_sampling = True; sc.render.threads_mode = 'FIXED'; sc.render.threads = int(os.environ.get('BL_THREADS', 2)); vs = sc.view_settings; vs.view_transform = 'AgX'; vs.look = 'AgX - Medium High Contrast'; vs.exposure = 0; sc.render.resolution_x = sc.render.resolution_y = size; sc.render.resolution_percentage = 100; sc.render.film_transparent = False; sc.render.filepath = str(out); sc.render.image_settings.file_format = 'PNG'; bpy.ops.render.render(write_still=True)
        for q in keep: bpy.data.objects.remove(q)
