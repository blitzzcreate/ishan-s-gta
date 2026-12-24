# bake.py <room> [--px 18] [--spp 10] [--nolight] [--again] [-v]
# bake.py <hall> [--arms N1,C.2] [--sets sky,sun] [--later]      a hall in arms: only these are lit (all, if none is named), the light of the others stays; and only these sets (lamps, sky, sun). --later: without packing it; that takes as long as an arm, and is done with --keep when all arms are through
# Builds rooms/<room>.py, works out in Blender how every spot of it is lit, and writes src/data/rooms/room_<room>.bin, with the surfaces and props it needs (pack.py).
# FULL=1: the bake that counts, finer and with less noise. --nolight: only the shapes, in seconds. --again: work the light out even if nothing has changed. -v: what all packs cost.
#
# How: everything that stands in the room becomes one mesh, laid out flat in pieces (pack.pieces), and Cycles works out the light that reaches each dot of it, once for each set: the lamps, the sky in the windows, the sun's patch on the floor.
# What light meets on its way throws it back evenly in its own color (no gloss: gloss makes noise and hardly changes how a room is lit); what it is worked out for counts as white, so that the game may paint the room anew.
import sys, os, argparse, math, time, json, warnings, hashlib, io, resource, ctypes
from pathlib import Path
warnings.filterwarnings('ignore'); HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); import bpy, bmesh, kit, make, pack
import numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
from PIL import Image
NEW = 4      # one more whenever the same room would now be lit otherwise
GAP = 3      # empty dots round each piece while it is baked, so that the denoiser does not carry light from one to the next
THREADS = int(os.environ.get('BL_THREADS', 2))
cpu = lambda: sum(os.times()[:2])
most = lambda: resource.getrusage(resource.RUSAGE_SELF).ru_maxrss // 1024      # the greatest memory so far (MB)
def give_back():      # memory that is free goes back to the system at once: over a whole bake that is a third less
    try: ctypes.CDLL('libc.so.6').malloc_trim(0)
    except (OSError, AttributeError): pass
SKY = (0.38, 0.21)      # the street as the sky's light sees it: housefronts across the street, and the ground; the sky itself is 1
SUN = [[205, 38]]      # where the sun stands if nobody says: over the street, a little from the left, by day
LUM = np.array([0.2126, 0.7152, 0.0722], 'f4')


# ------------------------------------------------------------------------- what the light meets
def solid(m): q = pack.says(m); return 0 if 'glass' in q or 'flame' in q or 'contact' in q or 'glow' in q and 'color' in q else 1 if q.get('two') or q.get('alpha') else 2      # 0: light goes through; 1: opaque and thin; 2: opaque, with an inside


MEAN = {}
def mean_color(d, s=''):      # of a picture, linear
    k = (str(d), s)
    if k not in MEAN:
        f = next((f for e in ('png', 'jpg', 'jpeg', 'webp') if (f := d / f'{s}color.{e}').exists()), None); a = np.asarray(Image.open(f).convert('RGBA').resize((64, 64), Image.Resampling.BOX)).astype('f4') / 255 if f else np.full((1, 1, 4), 0.6, 'f4'); c = np.where(a[..., :3] <= 0.04045, a[..., :3] / 12.92, ((a[..., :3] + 0.055) / 1.055) ** 2.4); MEAN[k] = (c * a[..., 3:]).sum((0, 1)) / max(1e-6, a[..., 3].sum())
    return MEAN[k]


def albedo(m, prop=None):      # how much light a thing throws back, in which color: the mean of its picture will do. (A material may name another one, m['back']: of a floor that lies half under things the room is not built with)
    if m and m.get('back'): return np.clip(np.array(kit.srgb(m['back'])), 0.015, 0.9)
    q = pack.says(m); tint = np.array(kit.srgb(q.get('tint', '#ffffff'))); d = kit.LIB / 'mats' / str(q.get('lib'))
    if 'lib' in q: c = (1 if q.get('plain') else mean_color(d)) * tint if (d / 'meta.json').exists() else np.array(kit.srgb(q.get('tint', '#9a958c')))
    elif 'own' in q: c = mean_color(kit.LIB / 'props' / str(q.get('from') or q.get('home') or prop), str(q['own']) + '_') * tint
    elif 'color' in q: c = np.array(kit.srgb(q['color']))
    elif 'pic' in q: c = np.full(3, 0.2)
    else: b = m and m.use_nodes and m.node_tree.nodes.get('Principled BSDF'); c = np.array(b.inputs['Base Color'].default_value[:3]) if b else np.full(3, 0.5)
    return np.clip(c, 0.015, 0.9)


def thin(m): q = pack.says(m); return dict(shade=0.6, leaf=0.35).get(q.get('sort') or pack.lib_meta(q.get('lib')).get('sort'), 0.6 if q.get('glow') and ('own' in q or 'lib' in q) else 0)      # how much of the light on its back comes through


def surface(name, im):      # what everything is made of in the bake: at the dot itself white, for light on its way its own color, evenly; a lampshade lets some through
    m = bpy.data.materials.new(name); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; N.clear(); at, path, mx, bs, bt, sc, add, out, n = [N.new('ShaderNode' + k) for k in ('Attribute', 'LightPath', 'Mix', 'BsdfDiffuse', 'BsdfTranslucent', 'VectorMath', 'AddShader', 'OutputMaterial', 'TexImage')]; at.attribute_name = 'alb'; mx.data_type = 'RGBA'; mx.inputs[7].default_value = (1, 1, 1, 1); sc.operation = 'SCALE'
    L.new(path.outputs['Is Camera Ray'], mx.inputs[0]); L.new(at.outputs['Color'], mx.inputs[6]); L.new(mx.outputs[2], bs.inputs[0]); L.new(mx.outputs[2], sc.inputs[0]); a2 = N.new('ShaderNodeAttribute'); a2.attribute_name = 'thin'; L.new(a2.outputs['Fac'], sc.inputs[3]); L.new(sc.outputs[0], bt.inputs[0]); L.new(bs.outputs[0], add.inputs[0]); L.new(bt.outputs[0], add.inputs[1])
    L.new((add if name == 'thin' else bs).outputs[0], out.inputs[0]); n.image = im; N.active = n; return m


# ------------------------------------------------------------------------- the points in the air, and round small things
AXES = [(1, 0, 0), (-1, 0, 0), (0, 0, 1), (0, 0, -1), (0, -1, 0), (0, 1, 0)]      # the six sides in the order of the pack (the page's +x, -x, up, down, street, in), in room coordinates
def points(K):      # -> how the net of points lies (fine: every 0.6 m, 0.45 m upward; an odd number each way, so that every second one makes the coarse net), its points in room coordinates
    if K.air:      # (a hall: one net for all of it, as wide as it says; the first a quarter of a meter over the lowest floor)
        (s, u), (x0, y0, x1, y1) = K.air, K.area; n = int((x1 - x0) / s) + 1, max(2, int((K.h - 0.25) / u) + 1), int((y1 - y0) / s) + 1; at = (x0 + x1 - (n[0] - 1) * s) / 2, 0.25, -(y0 + y1 + (n[2] - 1) * s) / 2; say = dict(at=pack.R3(at), step=pack.R4((s, u, s)), n=list(n)); k, j, i = [q.ravel() for q in np.meshgrid(*[np.arange(v) for v in n[::-1]], indexing='ij')]; return say, say, np.stack([at[0] + i * s, -at[2] - k * s, at[1] + j * u], 1)
    n = lambda a, s: max(2, int(round(a / s / 2))) * 2 + 1; W, D, H = K.w - 0.5, K.d - 0.5, K.h - 0.5; n = n(W, 0.6), n(H, 0.45), n(D, 0.6); d = W / (n[0] - 1), H / (n[1] - 1), D / (n[2] - 1); at = -W / 2, 0.22, 0.25 - K.d
    say = lambda k: dict(at=pack.R3(at), step=pack.R4([v * k for v in d]), n=[(v - 1) // k + 1 for v in n]); return say(1), say(2), np.array([(at[0] + i * d[0], -at[2] - k * d[2], at[1] + j * d[1]) for k in range(n[2]) for j in range(n[1]) for i in range(n[0])])


def probes(places, wide, k, y0):      # places: [six points, one for each side] -> small squares that look the six ways, a millimeter out from their point (so that they do not see each other), each on k x k dots of its own from line y0 on; how many lines
    s = 0.0007; co, lb = [], []; row = wide // k
    for i, six in enumerate(places):
        for j, (p, n) in enumerate(zip(six, AXES)): n = Vector(n); a = n.orthogonal().normalized(); b = n.cross(a); p = Vector(p) + n * 0.001; q = [tuple(p + a * u * s + b * v * s) for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; co += [q[0], q[1], q[2], q[0], q[2], q[3]]; x, y = (i * 6 + j) % row * k, (i * 6 + j) // row * k + y0; q = [(x, y), (x + k, y), (x + k, y + k), (x, y + k)]; lb += [q[0], q[1], q[2], q[0], q[2], q[3]]
    return np.array(co, 'f4').reshape(-1, 3), np.repeat(np.tile(np.array(AXES, 'f4'), (len(places), 1)), 6, 0), np.array(lb, 'f8').reshape(-1, 2), (len(places) * 6 + row - 1) // row * k


# ------------------------------------------------------------------------- the room as one mesh, ready to be baked
class Bake:
    def __init__(B, K, plan, wide=2048, cells=None, near=None):      # cells: only these arms of a hall are lit (the others stand round them); near: which panes are near enough to count
        mine = lambda o: cells is None or o.get('cell') in cells; B.K, B.plan, B.near = K, plan, near; S, C = plan['shell'], plan['copies']; g = GAP; T = B.T = [c for c in C if c['t']['W'] and mine(c['o'])]; B.S = [s for s in S if mine(s['o'])]; B.C = [c for c in C if 'cube' in c['say'] and mine(c['o'])]; dark = lambda a: dict(a, lb=np.full((len(a['v']), 2), -1.0))
        for t in {id(c['t']): c['t'] for c in T}.values():      # tiles with room between their pieces, and where each dot of the narrow tile is found in them
            r = t['wh'] + 2 * g; t['bw'] = max(int(r[:, 0].max()), int(math.ceil(math.sqrt(r.prod(1).sum() * 1.08)))); t['ab'], t['bh'] = pack.lay(r, t['bw']); t['lb'] = pack.coords(t['P'], t['wh'], t['ab'] + g); t['go'] = B.way(t, t['ab'])
        at, h = pack.lay(np.concatenate([s['wh'] + 2 * g for s in B.S] + [np.array([[c['t']['bw'], c['t']['bh']] for c in T], 'i8').reshape(-1, 2)]), wide); B.w, B.h = wide, int((h + 7) // 8 * 8); B.ids = np.full((B.h, B.w), -1, 'i4'); parts, B.thing, dots = [], [], []; i = n = 0      # parts: (arrays, materials, color of its own, which prop)
        for s in S:
            if not mine(s['o']): parts.append((dark(s['a']), list(s['o'].data.materials), None, None)); continue
            s['ab'] = at[i:i + len(s['wh'])]; i += len(s['wh']); parts.append((dict(s['a'], lb=pack.coords(s['P'], s['wh'], s['ab'] + g) / (B.w, B.h)), list(s['o'].data.materials), None, None))
            for (w, h), (x, y) in zip(s['wh'] + 2 * g, s['ab']): B.ids[y:y + h, x:x + w] = n; n += 1
            B.thing += [len(parts)] * len(s['wh']); dots.append((s['P']['size'] / s['wh']).max(1))
        for c in C:
            t, o = c['t'], c['o']; a = dict(t['a'])
            if t['how'] == 'street': continue
            if t['W'] and mine(o):
                c['ab'] = at[i]; i += 1; a['lb'] = (t['lb'] + c['ab']) / (B.w, B.h)
                for (w, h), (x, y) in zip(t['wh'] + 2 * g, t['ab'] + c['ab']): B.ids[y:y + h, x:x + w] = n; n += 1
                B.thing += [len(parts) + 1] * len(t['wh']); dots.append((t['P']['size'] / t['wh']).max(1))
            else: a['lb'] = np.full((len(a['v']), 2), -1.0)
            a = kit.shift(a, np.array(o.matrix_world)); c['box'] = (a['co'].min(0), a['co'].max(0)); parts.append((a, list(o.data.materials), o.color[:3], o['prop']))
        for q in plan['shade']: o = q['o']; parts.append((dark(q['a']), list(o.data.materials), o.color[:3] if o.get('prop') else None, o.get('prop')))
        B.thing, B.dot = np.array(B.thing), np.concatenate(dots); B.fine, B.grid, P = points(K); B.over = B.floor(parts, P) if K.air else None; B.over = B.over & np.isin(cell_of(K, plan, P), cells) if cells else B.over; P = P if B.over is None else P[B.over]; B.air_at = P; places = []; e = 0.012; B.ng = len(P)
        for c in B.C: (x0, y0, z0), (x1, y1, z1) = c['box']; x, y, z = (x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2; places.append([(x1 + e, y, z), (x0 - e, y, z), (x, y, z1 + e), (x, y0 - e, z), (x, y0 - e, z), (x, y1 + e, z)])
        B.nc = len(places); a, b, c, B.hg = probes([[p] * 6 for p in P], 768, 2, 0); d, e, f, h = probes(places, 768, 4, B.hg); B.im = bpy.data.images.new('light', B.w, B.h, float_buffer=True, alpha=True); B.pim = bpy.data.images.new('air', 768, max(4, B.hg + h), float_buffer=True, alpha=True); B.solid(parts, np.concatenate([a, d]), np.concatenate([b, e]), np.concatenate([c, f]) / (768, B.pim.size[1]))
        sc = K.sc; sc.render.engine = 'CYCLES'; cy = sc.cycles; cy.device = 'CPU'; cy.use_denoising = False; cy.caustics_reflective = cy.caustics_refractive = False; cy.sample_clamp_indirect = 12; cy.use_adaptive_sampling = False; sc.render.threads_mode = 'FIXED'; sc.render.threads = THREADS; B.windows(); B.thick = B.thick.tolist()

    def floor(B, parts, P):      # which points in the air lie in the hall: straight below them is a floor (and not the back of a ceiling, or nothing)
        V, T, k = [], [], 0
        for a, ms, _, _ in parts: V.append(a['co']); s = np.array([solid(m) for m in ms or [None]])[np.minimum(a['mi'], len(ms or [None]) - 1)[a['trif']]] > 0; T.append(a['v'][a['tri']][s] + k); k += len(a['co'])
        t = BVHTree.FromPolygons(np.concatenate(V).tolist(), np.concatenate(T).tolist(), all_triangles=True); r = [t.ray_cast(p, (0, 0, -1), 40.0) for p in P.tolist()]; return np.array([n is not None and n[2] > 0.3 for _, n, _, _ in r], bool)
    def spread(B, a, none=0): n = B.fine['n']; o = np.full((n[0] * n[1] * n[2], *a.shape[1:]), none, a.dtype); o[slice(None) if B.over is None else B.over] = a; return o.reshape(*n[::-1], *a.shape[1:])      # what is known of the points of the net, as a block; what lies outside the hall is `none`

    # What the sky, the housefronts across the street and the ground send in comes out of the opening itself, as from a lamp as large as it that is brighter upward: so none of it can get in anywhere else, and the path tracer finds it at once. (a pane's a and b: its left and right end as seen from inside)
    def windows(B):
        K = B.K; f = K.front; sc = K.sc; w = bpy.data.worlds.new('dark'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[1].default_value = 0; B.win = []; h, g = SKY
        for p in [dict(a=[f['glass'][1], 0], b=[f['glass'][0], 0], z0=0, z1=f['head'])] if K.panes is None else K.panes:
            if B.near and not B.near(p['quad'] if 'quad' in p else [p['disc'][:3]] if 'disc' in p else [[*p['a'], p['z0']], [*p['b'], p['z1']]]): continue
            if 'quad' in p or 'disc' in p: B.win.append(B.overhead(p)); continue
            a, b = Vector((*p['a'], 0)), Vector((*p['b'], 0)); u = (b - a).normalized(); n = Vector((u.y, -u.x, 0)); q = np.array([(a + b) / 2 + n * d for d in (0.3, -0.3)]); on = within(q, K.outline) if K.outline else (np.abs(q[:, 0]) < K.w / 2) & (q[:, 1] > 0) & (q[:, 1] < K.d)
            if on[1] and not on[0]: print('  (a pane is told the wrong way round, a and b are left and right as seen from inside: %s)' % p); a, b = b, a; u, n = -u, -n
            lt = bpy.data.lights.new('window', 'AREA'); lt.shape = 'RECTANGLE'; lt.size, lt.size_y = (b - a).length, p['z1'] - p['z0']; lt.energy = math.pi * lt.size * lt.size_y; o = bpy.data.objects.new('window', lt); sc.collection.objects.link(o); B.win.append(o)
            o.location = (a + b) / 2 + Vector((0, 0, (p['z0'] + p['z1']) / 2)) - n * 0.02; o.rotation_euler = n.to_track_quat('-Z', 'Y').to_euler(); lt.use_nodes = True; N, L = lt.node_tree.nodes, lt.node_tree.links; geo, sep, mr, ramp = [N.new('ShaderNode' + k) for k in ('NewGeometry', 'SeparateXYZ', 'MapRange', 'ValToRGB')]; mr.inputs[1].default_value, mr.inputs[2].default_value = 1, -1
            L.new(geo.outputs['Incoming'], sep.inputs[0]); L.new(sep.outputs[2], mr.inputs[0]); L.new(mr.outputs[0], ramp.inputs[0]); em = next(x for x in N if x.type == 'EMISSION'); L.new(ramp.outputs[0], em.inputs[0]); e = ramp.color_ramp.elements; e[0].position, e[0].color = 0.49, (g, g, g, 1); e[1].position, e[1].color = 0.5, (h, h, h, 1)
            for q, v in ((0.655, h), (0.69, 1.0)): e.new(q).color = (v, v, v, 1)
        if K.panes is not None: return
        (x0, _, z0), (x1, y1, z1) = B.ends; x0, x1, y1, z0, z1 = x0 - 0.05, x1 + 0.05, y1 + 0.05, z0 - 0.05, z1 + 0.05; y0 = -0.012; a, b = f['glass']; e = f['head']; V, F = [], []
        for q in ([(x0, y0, z0), (x0, y1, z0), (x0, y1, z1), (x0, y0, z1)], [(x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1)], [(x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x0, y1, z1)], [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)], [(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], *[[(s, y0, u), (t, y0, u), (t, y0, v), (s, y0, v)] for s, t, u, v in ((x0, a, z0, z1), (b, x1, z0, z1), (a, b, e, z1), (a, b, z0, 0))]): F.append(tuple(range(len(V), len(V) + 4))); V += q
        me = bpy.data.meshes.new('box'); me.from_pydata(V, [], F); m = bpy.data.materials.new('box'); m.use_nodes = True; m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0, 0, 0, 1); me.materials.append(m); sc.collection.objects.link(bpy.data.objects.new('box', me))

    def get(B, im): a = np.empty(im.size[0] * im.size[1] * 4, 'f4'); im.pixels.foreach_get(a); return a.reshape(im.size[1], im.size[0], 4)
    def air(B): a = B.get(B.pim)[..., :3]; f = lambda q, k, n: q.reshape(-1, k, 768 // k, k, 3).mean((1, 3)).reshape(-1, 3)[:n * 6]; return np.concatenate([f(a[:B.hg], 2, B.ng), f(a[B.hg:], 4, B.nc)]).reshape(-1, 6, 3)      # the net of points, then the small things

    def overhead(B, p):      # a skylight of milky glass: as bright from wherever one looks at it. It lies just below its pane
        lt = bpy.data.lights.new('skylight', 'AREA'); o = bpy.data.objects.new('skylight', lt); B.K.sc.collection.objects.link(o)
        if 'disc' in p: x, y, z, r = p['disc']; lt.shape = 'DISK'; lt.size = 2 * r; at, n, area = Vector((x, y, z)), Vector((0, 0, -1)), math.pi * r * r; o.rotation_euler = n.to_track_quat('-Z', 'Y').to_euler()
        else:
            a, b, c, d = [Vector(q) for q in p['quad']]; u, v = (b - a + c - d) / 2, (d - a + c - b) / 2; n = u.cross(v).normalized(); at = (a + b + c + d) / 4
            if n.z > 0: u, n = -u, -n
            if abs(u.normalized().dot(v.normalized())) > 0.05 or ((b - a) - (c - d)).length > 0.05 * u.length: print('  (a pane overhead is no rectangle: its light comes from one as large: %s)' % p['quad'])
            lt.shape = 'RECTANGLE'; lt.size, lt.size_y = u.length, v.length; area = u.length * v.length; x = u.normalized(); o.rotation_euler = Matrix((x, (-n).cross(x), -n)).transposed().to_euler()
        lt.energy = math.pi * area * p.get('k', 1); o.location = at + n * 0.02
        if B.K.air:      # (a hall has clear glass: one sees the sky itself through it, which is three times as bright straight up as at its edge. So most of it goes down to the floors, little into the roof across)
            lt.use_nodes = True; N, L = lt.node_tree.nodes, lt.node_tree.links; geo, sep, mr = [N.new('ShaderNode' + k) for k in ('NewGeometry', 'SeparateXYZ', 'MapRange')]; [setattr(mr.inputs[i], 'default_value', v) for i, v in ((1, 0), (2, -1), (3, 3 / 7), (4, 9 / 7))]; L.new(geo.outputs['Incoming'], sep.inputs[0]); L.new(sep.outputs[2], mr.inputs[0]); L.new(mr.outputs[0], next(x for x in N if x.type == 'EMISSION').inputs[1])
        return o

    # dots that nobody ever sees, because they lie inside something (the floor under the counter) or right under it (the wall behind a panel), would make dark rims along whatever covers them. Rays find them
    def solid(B, parts, pc, pn, plb):      # one mesh of all that is opaque, with its color on every side, and a tree to find with rays what lies where
        V, T, X, U, A, Z, Q, off = [], [], [], [], [], [], [], 0
        for a, ms, dye, name in parts:
            ms = ms or [None]; mi = np.minimum(a['mi'], len(ms) - 1)[a['trif']]; s = np.array([solid(m) for m in ms])[mi]; k = s > 0; t = a['tri'][k]; c = np.array([albedo(m, name) * (np.array(dye) if dye and pack.says(m).get('slot') == 'tint' else 1) for m in ms])[mi[k]]; v = a['v'][t]
            V.append(a['co']); T.append(v + off); X.append(a['nor'][t]); U.append(a['lb'][t]); A.append(c * a['tone'][v].mean(1)[:, None]); Z.append(s[k]); Q.append(np.array([thin(m) for m in ms])[mi[k]]); off += len(a['co'])
        n = len(pc) // 3; V, T, X, U = np.concatenate(V + [pc]), np.concatenate(T + [np.arange(len(pc)).reshape(-1, 3) + off]), np.concatenate(X + [pn.reshape(-1, 3, 3)]), np.concatenate(U + [plb.reshape(-1, 3, 2)]); A = np.concatenate(A + [np.zeros((n, 3))]); B.thick = np.concatenate(Z + [np.zeros(n)]) == 2; Q = np.concatenate(Q + [np.zeros(n)]); m = len(T); B.tris = m; B.ends = V[:off].min(0), V[:off].max(0)
        me = bpy.data.meshes.new('all'); me.vertices.add(len(V)); me.vertices.foreach_set('co', V.astype('f4').ravel()); me.loops.add(m * 3); me.loops.foreach_set('vertex_index', T.astype('i4').ravel()); me.polygons.add(m); me.polygons.foreach_set('loop_start', np.arange(0, m * 3, 3, dtype='i4')); me.uv_layers.new(name='lb').data.foreach_set('uv', U.astype('f4').ravel()); me.attributes.new('alb', 'FLOAT_COLOR', 'FACE').data.foreach_set('color', np.concatenate([A, np.ones((m, 1))], 1).astype('f4').ravel())
        me.attributes.new('thin', 'FLOAT', 'FACE').data.foreach_set('value', Q.astype('f4')); me.polygons.foreach_set('material_index', np.where(np.arange(m) >= m - n, 1, np.where(Q > 0, 2, 0)).astype('i4')); [me.materials.append(surface(a, b)) for a, b in (('all', B.im), ('air', B.pim), ('thin', B.im))]; me.update(calc_edges=True); bm = bmesh.new(); bm.from_mesh(me); B.bvh = BVHTree.FromBMesh(bm); bm.free(); me.polygons.foreach_set('use_smooth', np.ones(m, bool)); me.normals_split_custom_set(X.astype('f4').reshape(-1, 3)); B.o = bpy.data.objects.new('all', me); B.K.sc.collection.objects.link(B.o); [B.K.sc.collection.children.unlink(B.K.col[n]) for n in ('shell', 'props')]

    def inside(B, p, d, far=20.0, near=0.0): p, n, i, r = B.bvh.ray_cast(p, d, far); return i is not None and (r < near or B.thick[i] and n[0] * d[0] + n[1] * d[1] + n[2] * d[2] > 0)

    def hidden(B):      # -> how much of each dot is hidden (h x w), which points in the air are inside something, which dots there are
        t = time.time(); sc = B.K.sc; sc.cycles.samples = 1; bpy.context.view_layer.objects.active = B.o; B.o.select_set(True); r = []
        for kind in ('POSITION', 'NORMAL'): bpy.ops.object.bake(type=kind, normal_space='OBJECT', uv_layer='lb', margin=0, use_clear=True); r.append((B.get(B.im), B.air()))
        hit = r[0][0][..., 3] > 0.5; P, N = r[0][0][..., :3].reshape(-1, 3), r[1][0][..., :3].reshape(-1, 3) * 2 - 1; N /= np.maximum(1e-6, np.linalg.norm(N, axis=1, keepdims=True)); B.P, B.N = P, N; ids, w, inside = B.ids.ravel(), B.w, B.inside
        def ask(p, n): return np.concatenate([some(p[i:i + 20000], n[i:i + 20000]) for i in range(0, len(p), 20000)] or [np.zeros(0, bool)])      # (a few at a time: as lists they take a lot of memory)
        def some(p, n):      # the way the dot looks, and if there is the back of something, three more ways
            q = p + n * 0.0003; a = np.where(np.abs(n[:, 2:]) < 0.9, [[0, 0, 1.0]], [[1.0, 0, 0]]); u = np.cross(n, a); u /= np.linalg.norm(u, axis=1, keepdims=True); v = np.cross(n, u); s = [(n * 0.6 + u * 0.8 * math.cos(x) + v * 0.8 * math.sin(x)).tolist() for x in (0.3, 2.4, 4.5)]
            return np.array([inside(a, b, near=0.004) and (inside(a, c, near=0.004) + inside(a, d, near=0.004) + inside(a, e, near=0.004) > 1) for a, b, c, d, e in zip(q.tolist(), n.tolist(), *s)], bool)
        on = np.nonzero(hit.ravel())[0]; bad = np.zeros(len(ids), 'f4'); bad[on] = ask(P[on], N[on]); H = hit.ravel(); k = np.zeros(len(ids), bool)
        for d in (1, -1, w, -w): j = np.clip(on + d, 0, len(ids) - 1); k[on] |= H[j] & (ids[j] == ids[on]) & (bad[j] != bad[on])
        e = np.nonzero(k)[0]      # along its rim a dot is hidden in part
        if len(e):
            def step(d): a, b = np.clip(e + d, 0, len(ids) - 1), np.clip(e - d, 0, len(ids) - 1); f, g = H[a] & (ids[a] == ids[e]), H[b] & (ids[b] == ids[e]); return np.where(f[:, None], P[a] - P[e], np.where(g[:, None], P[e] - P[b], 0))
            dx, dy = step(1), step(w); bad[e] = np.mean([ask(P[e] + dx * a + dy * b, N[e]) for a in (-0.33, 0, 0.33) for b in (-0.33, 0, 0.33)], axis=0)
        A = r[0][1].reshape(-1, 3).tolist(); air = np.array([sum(inside(p, d) for d in AXES) > 2 for p in A]).reshape(-1, 6); print('  hidden: %.0f%% of the dots, %d of %d points in the air; %.1f s' % (100 * bad[on].mean(), air.all(1).sum(), len(air), time.time() - t), '%d MB' % most(), flush=True); give_back(); return bad.reshape(hit.shape), air, hit

    # The noise that is left is averaged away over the thing the light falls on, whichever pieces it is laid out in: over half a meter where the light changes slowly, over a few centimeters where it does not (at the edge of a shadow).
    # net: for one distance r, which dots belong together: those of the same thing in the same cell of a net r wide, for each of the three ways a spot may look (as in the grid), shared out between neighboring cells
    def join(B, ok):      # what lies side by side in one plane (two pieces of a wall, the slats of a counter) counts as one thing, so that no seam shows between
        k = np.nonzero(ok.ravel())[0]; q = B.ids.ravel()[k]; n = B.ids.max() + 1; P, N = B.P[k], B.N[k]; lo, hi, s = np.full((n, 3), 1e9), np.full((n, 3), -1e9), np.zeros((n, 3)); np.minimum.at(lo, q, P); np.maximum.at(hi, q, P); np.add.at(s, q, N); c = np.bincount(q, minlength=n); s /= np.maximum(c, 1)[:, None]; ax = np.abs(s).argmax(1); i = np.arange(n); flat = (c > 0) & (np.abs(s[i, ax]) > 0.98) & (hi[i, ax] - lo[i, ax] < 0.004); d = (lo[i, ax] + hi[i, ax]) / 2; way = ax * 2 + (s[i, ax] > 0)
        root = {v: v for v in np.unique(B.thing).tolist()}
        def top(v):
            while root[v] != v: root[v] = root[root[v]]; v = root[v]
            return v
        for w in range(6):
            g = np.nonzero(flat & (way == w))[0]; g = g[np.argsort(d[g], kind='stable')]; u, v = [a for a in (0, 1, 2) if a != w // 2]
            for run in np.split(g, np.nonzero(np.diff(d[g]) > 0.0015)[0] + 1):
                if len(run) < 2: continue
                run = run[np.argsort(lo[run, u] - B.dot[run] / 2, kind='stable')]; e = B.dot[run, None] / 2; a, b = lo[run] - e, hi[run] + e      # (their edges: half a dot beyond the middle of the outermost dots)
                for j in range(len(run)):      # (sorted from left to right: only those that begin before this one ends)
                    e = np.searchsorted(a[:, u], b[j, u] + 0.012); m = np.arange(j + 1, e); m = m[(a[m, v] < b[j, v] + 0.012) & (b[m, v] > a[j, v] - 0.012)]
                    for x in B.thing[run[m]].tolist(): root[top(x)] = top(int(B.thing[run[j]]))
        B.thing = np.array([top(v) for v in B.thing.tolist()])

    def net(B, ok, r):
        k = np.nonzero(ok.ravel())[0]; n = B.N[k]; c = B.P[k] / r; i0 = np.floor(c).astype('i8'); f = (c - i0).astype('f4'); own = np.unique(B.thing, return_inverse=True)[1].ravel()[B.ids.ravel()[k]].astype('i8'); W, K, T = [], [], []; side = n ** 2; side[side < 0.02] = 0; side /= side.sum(1, keepdims=True)
        for a in (0, 1, 2):
            on = np.nonzero(side[:, a] > 0)[0]; way = a * 2 + (n[on, a] > 0)
            for q in range(8): d = np.array([q & 1, q >> 1 & 1, q >> 2]); w = np.where(d, f[on], 1 - f[on]).prod(1) * side[on, a]; c3 = i0[on] + d + 512; W.append(w); K.append((((own[on] * 6 + way) * 1024 + c3[:, 0]) * 1024 + c3[:, 1]) * 1024 + c3[:, 2]); T.append(on)
        W, K, T = np.concatenate(W).astype('f4'), np.concatenate(K), np.concatenate(T).astype('i4'); g = W > 1e-3; W, K, T = W[g], K[g], T[g]; _, K = np.unique(K, return_inverse=True); K = K.ravel().astype('i4'); wk, wt = np.bincount(K, W), np.bincount(T, W); return dict(k=k, W=W, K=K, T=T, wk=wk, wt=wt, many=np.bincount(T, W * (wk ** 2 / np.bincount(K, W ** 2))[K]) / wt)
    def mean(B, q, n): return np.stack([np.bincount(n['T'], n['W'] * (np.bincount(n['K'], n['W'] * v[n['T']]) / n['wk'])[n['K']]) / n['wt'] for v in q.T], 1).astype('f4')
    def sparks(B, L, ok):      # a single dot far brighter than all those around it is a path that hit a lamp by a rare chance: it is brought down to its neighbors
        y = (L @ LUM).ravel(); y = np.where(ok.ravel(), y, 0); ids, w, n = B.ids.ravel(), B.w, len(y); top, c = np.zeros(n, 'f4'), np.zeros(n, 'i4')
        for d in (1, -1, w, -w, w + 1, w - 1, 1 - w, -w - 1): j = np.clip(np.arange(n) + d, 0, n - 1); g = (ids[j] == ids) & ok.ravel()[j]; top = np.maximum(top, np.where(g, y[j], 0)); c += g
        return L * np.where((c > 2) & (y > 2.2 * top + 1e-6), (1.5 * top + 1e-6) / np.maximum(y, 1e-9), 1).reshape(*L.shape[:2], 1)

    def soft(B, L, nets, sharp=False):      # of the means over wider and wider areas the widest that agrees with the narrower ones, as far as noise lets one tell. sharp: down to the single dot (the edges of shadows)
        k = nets[0]['k']; q = L.reshape(-1, 3)[k]; m = B.mean(q, nets[2]) @ LUM; q = q * np.minimum(1, 10 * m / np.maximum(q @ LUM, 1e-9))[:, None]; M = ([q] if sharp else []) + [B.mean(q, n) for n in nets]; many = ([1.0] if sharp else []) + [n['many'] for n in nets]; Y = [m @ LUM for m in M]; y = q @ LUM; mid, wide = Y[-3], np.maximum(Y[-2], 1e-7)
        v = B.mean(((y - mid) ** 2)[:, None], nets[-2])[:, 0] / wide ** 2; g = np.median(v); v = np.clip(v, g / 3, g * 3); out, o = M[-1], Y[-1]      # (v: how noisy one dot is, in parts of its light)
        for m, yy, n in list(zip(M, Y, many))[-2::-1]:
            e = np.sqrt(v / n); s = (e + 0.004) * np.maximum(o, 1e-7); w = np.clip((np.abs(o - yy) / s - 2.5) / 2, 0, 1) * np.clip(2 - e / 0.15, 0, 1);      # (a narrow mean counts only where enough paths stand behind it)
            out = out * (1 - w)[:, None] + m * w[:, None]; o = o * (1 - w) + yy * w
        r = L.reshape(-1, 3).copy(); r[k] = out; return r.reshape(L.shape)

    def run(B, kind, spp, bounces=5, sun=None, part=None):      # part: DIRECT (straight from the lamp, or the sky) or INDIRECT (thrown back by the room) -> light on the pieces (h x w x 3), light in the air (points x 6 x 3)
        K, sc = B.K, B.K.sc; t, u = time.time(), cpu(); [setattr(o, 'hide_render', kind != 'lamps') for o in K.col['lamps'].objects]; [setattr(o, 'hide_render', kind != 'sky') for o in B.win]; lamp = None
        if kind == 'sun': az, el = [v * kit.D2R for v in sun]; lt = bpy.data.lights.new('sun', 'SUN'); lt.energy = math.pi; lt.angle = 0.01; lamp = bpy.data.objects.new('sun', lt); sc.collection.objects.link(lamp); lamp.rotation_euler = Vector((math.sin(az) * math.cos(el), math.cos(az) * math.cos(el), math.sin(el))).to_track_quat('Z', 'Y').to_euler()
        cy = sc.cycles; cy.samples = spp; cy.max_bounces = cy.diffuse_bounces = 0 if part == 'DIRECT' else bounces; bpy.context.view_layer.objects.active = B.o; B.o.select_set(True); bpy.ops.object.bake(type='DIFFUSE', pass_filter={part} if part else {'DIRECT', 'INDIRECT'}, uv_layer='lb', margin=0, use_clear=True)
        a, p = B.get(B.im), B.air(); lamp and bpy.data.objects.remove(lamp); print('  %-6s %-8s at %d: %.1f s, %.1f of one processor, %d MB at most so far' % (kind, (part or '').lower(), spp, time.time() - t, cpu() - u, most()), flush=True); give_back(); return a[..., :3], p

    def fill(B, L, ok):      # dots that were not reached, or that lie inside something, take from their neighbors in the same piece
        L = np.where(ok[..., None], L, 0).reshape(-1, 3).astype('f4'); ok = ok.ravel().copy(); ids = B.ids.ravel(); w, n = B.w, len(ids); L[ids < 0] = L[ok].mean(0); todo = np.nonzero(~ok & (ids >= 0))[0]
        for r in range(60):
            s, c = np.zeros((len(todo), 3), 'f4'), np.zeros(len(todo), 'f4')
            for d, q in ((1, 1), (-1, 1), (w, 1), (-w, 1), (w + 1, .7), (w - 1, .7), (-w + 1, .7), (-w - 1, .7)): j = np.clip(todo + d, 0, n - 1); g = (ok[j] & (ids[j] == ids[todo])) * q; s += L[j] * g[:, None]; c += g
            hit = c > 0
            if not hit.any(): break
            L[todo[hit]] = s[hit] / c[hit][:, None]; ok[todo[hit]] = True; todo = todo[~hit]
        B.known = ok.reshape(B.h, w); return L.reshape(B.h, w, 3)      # (known: the rest are pieces nobody ever sees)

    def narrow(B, L, none=0.0):      # out of the wide layout of the bake into that of the game
        p = B.plan; out = np.full((p['h'], p['w'], 3), none, 'f4')
        for go, (x, y), (u, v) in [(B.way(s, s['ab']), (0, 0), (0, 0)) for s in B.S] + [(c['t']['go'], c['at'], c['ab']) for c in B.T]:
            to, fr, start = go; q = L[fr[0] + v, fr[1] + u]; out[to[0] + y, to[1] + x] = np.add.reduceat(q, start, axis=0) / np.diff(np.append(start, len(q)))[:, None]
        return out
    def way(B, t, ab):      # for each dot of the game's layout the dots of the bake it comes from (several where crumbs share it): places there, places here, where each begins
        T, F = [], []
        for (w, h), (u, v), k in zip(t['wh'], ab + GAP, t['slot']): (W, H), (x, y) = t['sw'][k], t['at'][k]; a, b = np.meshgrid(np.arange(h), np.arange(w), indexing='ij'); F.append(np.stack([a.ravel() + v, b.ravel() + u])); T.append(np.stack([np.minimum(a.ravel(), H - 1) + y, np.minimum(b.ravel(), W - 1) + x]))
        T, F = np.concatenate(T, 1), np.concatenate(F, 1); o = np.lexsort((T[1], T[0])); T, F = T[:, o], F[:, o]; start = np.nonzero(np.concatenate([[True], (np.diff(T, axis=1) != 0).any(0)]))[0]; return T[:, start], F, start


    def look(B, got, out, res=(640, 360)):      # what the page will show of it, but for pictures, gloss and glass: the mean color of each thing x its packed light, from the room's own cameras, by night and by day. Seconds; shows blotches, leaks and seams
        K, sc, p = B.K, B.K.sc, B.plan; [setattr(o, 'hide_render', True) for o in [*K.col['lamps'].objects, *B.win]]; r = sc.render; r.resolution_x, r.resolution_y = res; r.image_settings.file_format = 'JPEG'; r.image_settings.quality = 88; cy = sc.cycles; cy.samples = 5; cy.max_bounces = 0; vs = sc.view_settings; vs.view_transform = 'AgX'; vs.look = 'AgX - Medium High Contrast'; vs.exposure = 0.7
        m = bpy.data.materials.new('look'); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; N.clear(); at, uv, tx, mu, em, o = [N.new('ShaderNode' + k) for k in ('Attribute', 'UVMap', 'TexImage', 'VectorMath', 'Emission', 'OutputMaterial')]; at.attribute_name, uv.uv_map, mu.operation, tx.image = 'alb', 'lb', 'MULTIPLY', B.im; B.im.colorspace_settings.name = 'Non-Color'
        L.new(uv.outputs[0], tx.inputs[0]); L.new(tx.outputs[0], mu.inputs[0]); L.new(at.outputs['Color'], mu.inputs[1]); L.new(mu.outputs[0], em.inputs[0]); L.new(em.outputs[0], o.inputs[0]); [B.o.data.materials.__setitem__(i, m) for i in (0, 2)]; g = 0.42 / max(1e-6, float(np.array(B.eye) @ LUM)) / 2 ** 0.7; g = min(1.7, max(0.85, g ** 0.6))
        for tod, w in [('night', dict(lamps=g))] + [('day', dict(lamps=g * 0.45, sky=2.0, sun=10) if K.air and K.panes else dict(lamps=g, sky=0.93, sun=4.5))] * ('sky' in got):      # (a hall lit from above: by day its lamps hardly count, and the eye opens until what is in the shade looks right)
            Q = sum(got[k] * v for k, v in w.items() if k in got); W, ok = np.zeros((B.h, B.w, 3), 'f4'), np.zeros((B.h, B.w), bool)
            for go, (x, y), (u, v) in [(B.way(s, s['ab']), (0, 0), (0, 0)) for s in B.S] + [(c['t']['go'], c['at'], c['ab']) for c in B.T]: to, fr, start = go; i = np.repeat(np.arange(len(start)), np.diff(np.append(start, fr.shape[1]))); W[fr[0] + v, fr[1] + u] = Q[(to[0] + y)[i], (to[1] + x)[i]]; ok[fr[0] + v, fr[1] + u] = True
            a = np.ones((B.h, B.w, 4), 'f4'); a[..., :3] = B.fill(W, ok); B.im.pixels.foreach_set(a.ravel()); B.im.update()
            for n, c in list(K.cams.items())[:2 if tod == 'day' or K.panes == [] else 4]:
                cd = bpy.data.cameras.new(n); co = bpy.data.objects.new(n, cd); sc.collection.objects.link(co); cd.lens = c['lens']; cd.clip_start = 0.02; co.location = c['at']; co.rotation_euler = (Vector(c['look']) - Vector(c['at'])).to_track_quat('-Z', 'Y').to_euler(); sc.camera = co; r.filepath = str(out / f'{K.name}_{n}_{tod}.jpg'); bpy.ops.render.render(write_still=True)


def denoise(a, n=256, over=48):      # in strips that run into each other: the denoiser takes half a gigabyte for a million dots
    h = len(a)
    if h <= n * 1.5: return calm(a)
    out, sum_ = np.zeros_like(a), np.zeros((h, 1, 1), 'f4')
    for y in range(0, h, n):
        y0, y1 = max(0, y - over), min(h, y + n + over); k = np.arange(y0, y1); w = np.minimum(1, np.minimum(np.where(y0 > 0, (k - y0 + 1) / (2 * over), 1), np.where(y1 < h, (y1 - k) / (2 * over), 1))).astype('f4')[:, None, None]; out[y0:y1] += calm(a[y0:y1]) * w; sum_[y0:y1] += w
    return out / sum_


def calm(a):      # the denoiser that comes with Blender, by way of its compositor
    h, w = a.shape[:2]; sc = bpy.data.scenes.new('dn'); r = sc.render; r.engine = 'CYCLES'; r.compositor_device = 'CPU'; r.resolution_x, r.resolution_y = w, h; r.threads_mode = 'FIXED'; r.threads = THREADS; g = bpy.data.node_groups.new('dn', 'CompositorNodeTree'); sc.compositing_node_group = g; g.interface.new_socket('Image', in_out='OUTPUT', socket_type='NodeSocketColor'); N, L = g.nodes, g.links; im = bpy.data.images.new('dn', w, h, float_buffer=True, alpha=True); im.colorspace_settings.name = 'Non-Color'
    b = np.ones((h, w, 4), 'f4'); b[..., :3] = a; im.pixels.foreach_set(b.ravel()); im.update(); n, d, out = N.new('CompositorNodeImage'), N.new('CompositorNodeDenoise'), N.new('NodeGroupOutput'); n.image = im; L.new(n.outputs[0], d.inputs[0]); L.new(d.outputs[0], out.inputs[0]); sc.view_settings.view_transform = 'Raw'; s = r.image_settings; s.file_format = 'OPEN_EXR'; s.color_depth = '32'; s.exr_codec = 'NONE'
    f = Path(bpy.app.tempdir or '/tmp') / ('dn%d.exr' % os.getpid()); r.filepath = str(f); bpy.ops.render.render(write_still=True, scene=sc.name); q = bpy.data.images.load(str(f)); q.colorspace_settings.name = 'Non-Color'; o = np.empty(w * h * 4, 'f4'); q.pixels.foreach_get(o); [bpy.data.images.remove(i) for i in (im, q)]; bpy.data.scenes.remove(sc); bpy.data.node_groups.remove(g); f.unlink(); give_back(); return np.maximum(0, o.reshape(h, w, 4)[..., :3])


# ------------------------------------------------------------------------- into the pack
# The light on each piece of the shell is put together from a few points spread evenly over it from edge to edge (how bright, as a logarithm, and of what color), between which it changes smoothly, and a picture in eight bits that says how each dot differs from that: light = points x (picture / 128) squared.
# So plain walls show no steps, and no piece takes anything from its neighbors in the map. A copy of a prop has one point for all of it. The page puts the two together (53_pack.js, blend).
def spots(n): return 1 if n < 6 else max(2, int((n - 1) / 12 + 0.5) + 1)      # how many points along a side of n dots
HAT = {}
def hat(n):      # how much each point says at each dot; and the points that come nearest to given dots
    if n not in HAT: m = spots(n); x = np.arange(n) * (m - 1) / max(1, n - 1); a = np.maximum(0, 1 - np.abs(x[:, None] - np.arange(m))); HAT[n] = (a, np.linalg.solve(a.T @ a + np.eye(m) * 1e-6, a.T))
    return HAT[n]


def even(L, rects):      # one dot that stands out from all its neighbors, where these are alike, is what is left of a stray path
    L = L.copy(); y = L @ LUM
    for x0, y0, W, H in rects.tolist():
        if W < 3 or H < 3: continue
        s = np.s_[y0:y0 + H, x0:x0 + W]; q = y[s]; p = np.pad(q, 1, 'reflect'); n = np.stack([p[1 + a:H + 1 + a, 1 + b:W + 1 + b] for a in (-1, 0, 1) for b in (-1, 0, 1) if a or b]); hi, lo = n.max(0), n.min(0); odd = (hi < 1.5 * lo) & ((q > 1.04 * hi) | (q < 0.96 * lo))
        if odd.any(): L[s] *= np.where(odd, np.median(n, 0) / np.maximum(q, 1e-9), 1)[..., None]
    return L


def points_of(L, rects, copies, color, known, low=0.0, rough=1):      # -> how bright (in 64ths of a stop), of what color (red and blue against the whole, in 32nds), the picture, and the light as the page will put it together. rough: in so much coarser steps (a hall has fifty thousand points; what the steps lose in brightness the picture makes good)
    h, w = L.shape[:2]; y = L @ LUM; mid = float(np.median(y[known])) if known.any() else 1.0; y = np.maximum(y, max(low, mid * 1e-4 + 1e-7)); L = np.maximum(L, 0); dim = max(low, mid * 0.01); L = np.where((y < 4 * dim)[..., None], (L * y[..., None] + L[known].mean(0) / max(1e-9, float(L[known].mean(0) @ LUM)) * dim * y[..., None]) / (y + dim)[..., None], L); ly, c = np.log2(y), np.log2(np.maximum(L[..., [0, 2]], 1e-9) / y[..., None]).clip(-3.9, 3.9);      # (what is nearly dark has the color of the room, not that of a few stray paths)
    Y, C = [], []; f = np.full((h, w, 3), 128, 'f4'); out = np.zeros((h, w, 3), 'f4')
    for i, (x0, y0, W, H) in enumerate(np.concatenate([rects, copies]).tolist()):
        s = np.s_[y0:y0 + H, x0:x0 + W]; k = known[s]
        if not k.any(): n = spots(W) * spots(H) if i < len(rects) else 1; Y.append(np.full(n, Y[-1][-1] if Y else 0)); C.append(np.repeat(C[-1][-1:] if C else np.zeros((1, 2)), n, 0)); continue      # (nobody sees it: whatever costs least)
        if i < len(rects): (au, pu), (av, pv) = hat(W), hat(H); t = np.maximum(ly[s], np.median(ly[s]) - 6); Q = pv @ t @ pu.T; K = np.stack([pv @ c[s][..., j] @ pu.T for j in (0, 1)], -1)
        else: au, av = np.ones((W, 1)), np.ones((H, 1)); m = y[s][k]; Q = np.array([[math.log2(m.mean())]]); K = np.log2(np.maximum(L[s][k].sum(0)[[0, 2]] / m.sum(), 1e-6)).reshape(1, 1, 2)
        for _ in range(6):      # no dot may be more than nearly four times what the points say: those near it go up
            over = np.where(k, ly[s] - av @ Q @ au.T - 1.93, 0)
            if over.max() <= 0.001: break
            Q = Q + np.maximum(0, np.array([[over[np.ix_(av[:, a] > 0.02, au[:, b] > 0.02)].max(initial=0) for b in range(Q.shape[1])] for a in range(Q.shape[0])]))
        Q = np.round(Q * 64 / rough ** 2) * rough ** 2; n = (1 if color else 2) * rough; K = np.round(K * 32 / n).clip(-126 // n, 126 // n) * n; Y.append(Q.ravel()); C.append(K.reshape(-1, 2)); b = 2 ** (av @ Q @ au.T / 64); g = 2 ** (np.stack([av @ K[..., j] @ au.T for j in (0, 1)], -1) / 32); g = np.stack([g[..., 0], np.maximum(0, 1 - 0.2126 * g[..., 0] - 0.0722 * g[..., 1]) / 0.7152, g[..., 1]], -1) * b[..., None]
        q = np.repeat((y[s] / b)[..., None], 3, -1); q = np.clip(L[s] / np.maximum(g, 1e-9), q * 0.7, q * 1.4) if color and i >= len(rects) else q; r = np.round(128 * np.sqrt(q)).clip(0, 255);      # (only copies have color in the picture: they have but one point)
        r = np.where(k[..., None], r, 128); f[s] = r; out[s] = g * (r / 128) ** 2
    return np.concatenate(Y).astype('i2'), np.concatenate(C).astype('i1'), f.astype('u1'), out


def wider(g, say):      # the lamps' net of points with half as many of them, every 0.75 m: enough for people and what they carry
    for ax, k in ((0, 2), (1, 1), (2, 0)):
        n = g.shape[ax]; m = max(2, round((n - 1) * 0.78) + 1); t = np.linspace(0, n - 1, m); i = np.minimum(t.astype(int), n - 2); f = (t - i).reshape([-1 if a == ax else 1 for a in range(g.ndim)]).astype('f4'); g = g.take(i, ax) * (1 - f) + g.take(i + 1, ax) * f; say = dict(say, step=[v * (n - 1) / (m - 1) if j == k else v for j, v in enumerate(say['step'])], n=[m if j == k else v for j, v in enumerate(say['n'])])
    return g, dict(say, step=pack.R4(say['step']))


def thrift(v, over, n):      # the light in the air of a hall: how bright on each of the six sides (a root, in 60 steps) and one color for all of them (red and blue against the whole, in 12ths of a stop), each as the difference from the mean of the points beside, below and behind it that were there before. wide() in 53_pack.js reads it
    y = v @ LUM; top = float(min(v.max(), 12 * v.mean())) + 1e-6; m = v.sum(1); c = np.maximum(m[:, [0, 2]], 1e-9) / np.maximum(m @ LUM, 1e-9)[:, None]; q = np.concatenate([np.round(np.sqrt(np.clip(y / top, 0, 1)) * 60), np.round(np.clip(np.log2(c), -2, 2) * 12)], 1).astype('i4')
    at = np.nonzero(over)[0]; who = np.full(len(over), -1); who[at] = np.arange(len(at)); s, k = np.zeros_like(q), np.zeros((len(q), 1), 'i4')
    for d, ok in ((1, at % n[0] > 0), (n[0], at // n[0] % n[1] > 0), (n[0] * n[1], at >= n[0] * n[1])): i = np.where(ok, who[np.maximum(at - d, 0)], -1); h = i >= 0; s[h] += q[i[h]]; k[h] += 1
    return top, q - np.floor(s / np.maximum(k, 1) + 0.5).astype('i4')
def turns(on):      # how many points there are not, how many there are, how many not...: numbers of 16 bits
    e = np.flatnonzero(np.diff(on.astype('i1'), prepend=0, append=1 - on[-1])); n, out = np.diff(e, prepend=0), []; [out.extend([65535, 0] * int((v - 1) // 65535) + [int(v - max(0, v - 1) // 65535 * 65535)]) for v in n.tolist()]; return out


def pack_light(p, fine, grid, sets, known, F, got=None, home=False, over=None):      # home: a room that daylight alone may light; over: which points of the net lie in the hall (all, in a room)
    rects = np.concatenate(F.rects).astype('i8').reshape(-1, 4); copies = np.array([(*c['at'], c['t']['W'], c['t']['H']) for c in p['copies'] if c['t']['W']], 'i8').reshape(-1, 4); J = F.J['light'] = dict(w=p['w'], h=p['h'], grid=grid if over is None else dict(grid, on=F.run('u16', turns(over))), sets={}); y = sets['lamps'][0] @ LUM if 'lamps' in sets else None; low = 0.01 * float(np.median(y[known])) if y is not None and known.any() else 0.0      # (what is less than a hundredth of what the lamps give in most places is not told apart: far from the windows that is nearly all of the daylight, and it would cost as much as the rest)
    for k, (L, g, cubes) in sets.items():
        if k == 'lamps' and over is None: g, fine = wider(g, fine)
        gray = k != 'lamps'; a, c, f, out = points_of(even(L, rects), rects, copies, not gray, known, low * (0.3 if k == 'lamps' else (1 if k == 'sky' else 0.25) * (0.2 if home else 1)), 1 if over is None else 2); g = g if over is None else g.reshape(-1, 6, 3)[over]; v = np.concatenate([g.reshape(-1, 6, 3), cubes]); top = float(min(v.max(), 12 * v.mean())) + 1e-6; b = lambda x: (np.round(np.sqrt(np.clip(x / top, 0, 1)) * 85) * 3).clip(0, 255).reshape(-1, 18); g = g if k == 'lamps' or over is not None else g[::2, ::2, ::2]; S = J['sets'][k] = dict(y=F.run('i16', a), k=F.run('i8', c, 2), f=F.pic(Image.fromarray(f[..., 0] if gray else f), dict(lamps=76, sky=72).get(k, 66), flip=False), top=round(top, 5), grid=F.run('u8', b(g), 18) if over is None else None)
        if over is not None: S['top'], q = thrift(g, over, fine['n']); S['top'] = round(S['top'], 5); S['grid'] = F.diff('i8', q, 8)
        if k == 'lamps' and over is None: S['net'] = fine      # (the lamps' own net of points: twice as fine as `grid`)
        if len(cubes): S['cubes'] = F.run('u8', b(cubes), 18)
        if got is not None: r = np.asarray(Image.open(io.BytesIO(F.pics[S['f']])).convert('RGB')).astype('f4'); got[k] = out * (r / np.maximum(f, 1)) ** 2
        on = known & (out.max(2) > 0); e = np.abs(out - L)[on].mean(1) / (L[on].mean(1) + L[on].mean() * 0.1); print('  %-6s brightest %.2f, middle %.3f, in the air %.2f; %d points, picture %.1f KB, off by %.1f%% (one dot in a hundred by %.0f%%) before the picture is packed' % (k, L[on].max(), np.median(L[on]), top, len(a), len(F.pics[S['f']]) / 1000, 100 * e.mean(), 100 * np.percentile(e, 99)))


# ------------------------------------------------------------------------- all of it
def light(K, plan, spp, px=22, sets=('lamps', 'sky', 'sun'), **part):
    t = time.time(); B = Bake(K, plan, **part); print('one mesh: %d triangles, %d pieces, %d + %d points in the air; %.1f s' % (B.tris, B.ids.max() + 1, B.ng, B.nc, time.time() - t), flush=True); f, inside, hit = B.hidden(); ok = hit & (f < 0.6); free = np.maximum(1 - f, 0.3)[..., None]; t = time.time(); B.join(ok); nets = [B.net(ok, r) for r in (1.6 / px, 4 / px, 9 / px, 20 / px)]; give_back(); print('  %d dots to light, %d things; %.1f s' % (ok.sum(), len(set(B.thing.tolist())), time.time() - t), flush=True); res = {}
    for s in B.S:      # said to whoever builds the room: things whose sides look inward
        n = sum((f[y:y + h, x:x + w] > 0.6).sum() for (w, h), (x, y) in zip(s['wh'], s['ab'] + GAP)); a = s['wh'].prod(1).sum(); a > 40 and n > 0.7 * a and print('  (inside something, or inside out: "%s")' % s['o'].name)
    hole = B.spread(inside[:B.ng] | (~within(B.air_at, K.outline))[:, None], True); up = hole.shape[1]
    for k in sets if B.win else ('lamps',):      # (no daylight gets in where there is no pane)
        for i, sun in enumerate((SUN if K.suns is None else K.suns) if k == 'sun' else [None]):
            L, a = B.run(k, spp, sun=sun, part='INDIRECT'); L = denoise(B.fill(B.soft(B.sparks(L / free, ok), nets), ok)); g = steady(whole(B.spread(a[:B.ng]), hole)); c = a[B.ng:]
            if k != 'sun' or part.get('cells'): D, a = B.run(k, spp * 2, sun=sun, part='DIRECT'); L += denoise(B.fill(B.soft(B.sparks(D / free, ok), nets[:3], True), ok)); g = g + whole(B.spread(a[:B.ng]), hole); c = c + a[B.ng:]      # (where the sun itself falls into a room the game works out: it moves with the hour. Into a hall it falls through a hundred panes, so there its patches are in the light)
            b = inside[B.ng:]; m = np.where(b[..., None], 0, c).sum(1) / np.maximum(1, (~b).sum(1))[:, None]; c[b] = np.repeat(m[:, None] * 0.4, 6, 1)[b]; res[k + (str(i + 1) if i else '')] = (B.narrow(L), g, c)
            if k == 'lamps': j = int(np.clip(round((1.6 - B.fine['at'][1]) / B.fine['step'][1]), 0, up - 1)); B.eye = [float(v) for v in g[:, j][~hole[:, j]].mean(0)]      # how bright the lamps make it at the height of the eyes
    arms = {}; [arms.setdefault(s['a']['cell'], []).append(s) for s in B.S if 'cell' in s['a']]; mean = lambda L, A: (lambda q: sum(v.sum() for v in q) / max(1, sum(v.size for v in q)))([L[y:y + h, x:x + w] for s in A for (w, h), (x, y) in zip(s['sw'].tolist(), s['at'].tolist())]); T = {k: v[0] @ LUM for k, v in res.items()}
    if arms: print('  light in each arm (%s): %s' % (', '.join(T), '; '.join('%s %s' % (n, ' '.join('%.2f' % mean(L, A) for L in T.values())) for n, A in sorted(arms.items()))))
    B.done = res; return B


def within(P, O):      # which points stand on the floor of the room
    x, y = P[:, 0], P[:, 1]; r = np.zeros(len(P), bool)
    for (x0, y0), (x1, y1) in zip(O or [], (O or [])[1:] + (O or [])[:1]): r ^= ((y0 > y) != (y1 > y)) & (x < (x1 - x0) * (y - y0) / ((y1 - y0) or 1e-9) + x0)
    return r if O else ~r


def whole(g, bad):      # points of the net that lie inside furniture take from those around them
    g, bad = g.copy(), bad.copy()
    while bad.any() and not bad.all():
        G, W = np.zeros_like(g), np.zeros(bad.shape)
        for ax in (0, 1, 2):
            for d in (1, -1): r = np.roll(~bad, d, ax); np.moveaxis(r, ax, 0)[0 if d == 1 else -1] = False; G += np.roll(g, d, ax) * r[..., None]; W += r
        n = bad & (W > 0)
        if not n.any(): break
        g[n] = G[n] / W[n][:, None]; bad &= ~n
    return g
def steady(g):      # and are averaged a little with their neighbors
    for ax in (0, 1, 2): p = np.concatenate([g.take([0], ax), g, g.take([-1], ax)], ax); n = g.shape[ax]; g = (p.take(range(n), ax) + 2 * p.take(range(1, n + 1), ax) + p.take(range(2, n + 2), ax)) / 4
    return g


# A hall is lit arm by arm, because all of it at once takes too long and too much memory, and because most of it stays as it is when one arm changes. What was worked out is kept thing by thing (baked/<hall>/<arm>.npz), so that it holds wherever the thing comes to lie in the light map. What has changed since has the mean light of its arm until that arm is lit again
def boxes(K, plan):      # how far each arm of a hall reaches
    L = {}; [L.setdefault(s['a']['cell'], []).append(s['a']['co']) for s in plan['shell'] if 'cell' in s['a'] and len(s['a']['co'])]; B = {n: (np.concatenate(P).min(0), np.concatenate(P).max(0)) for n, P in L.items()}
    for q in K.arms or []: B[q['id']] = (np.array(q['box'][:3], 'f8'), np.array(q['box'][3:], 'f8')) if q['id'] in B else B.pop(q['id'], None)
    return {n: b for n, b in B.items() if b}
def off(P, b): return np.linalg.norm(np.maximum(np.maximum(b[0] - P, P - b[1]), 0), axis=-1)      # how far points are from a box
def cell_of(K, plan, P): B = boxes(K, plan); n = list(B); return np.array(n)[np.stack([off(P, B[k]) for k in n]).argmin(0)]      # the arm each point belongs to


def again(c): return hashlib.sha1((c['o']['prop'] + (pack.fit(c['t']) if c['t']['W'] else '')).encode() + np.array(c['o'].matrix_world).round(3).tobytes()).hexdigest()[:16]      # by this a copy of a prop is known again
def things(plan, cell):      # what of an arm has a place in the light map: a mark by which it is known again, its rectangles there. The mark says where its surfaces lie and how far they reach, not how they are cut up: a floor may get another pattern and keep its light
    for s in plan['shell']:
        if s['a'].get('cell') != cell: continue
        c, q = s['P']['c'], s['a']['co'][s['a']['v']]; n = len(s['P']['way']); lo, hi = np.full((n, 3), 1e9), np.full((n, 3), -1e9); np.minimum.at(lo, c, q); np.maximum.at(hi, c, q); yield hashlib.sha1((np.concatenate([lo, hi], 1) * 50).round().astype('i4').tobytes() + s['slot'].astype('i4').tobytes() + s['sw'].tobytes()).hexdigest()[:16], [(*p, *w) for p, w in zip(s['at'].tolist(), s['sw'].tolist())]
    for c in plan['copies']:
        if c['o'].get('cell') == cell and c['t']['W']: yield again(c), [(*c['at'].tolist(), c['t']['W'], c['t']['H'])]


def keep(K, plan, B, folder, spp):      # what has just been worked out, arm by arm
    known = B.narrow(np.repeat(B.known[..., None], 3, -1).astype('f4'))[..., 0] > 0.5; P = np.nonzero(B.over)[0]; home = cell_of(K, plan, B.air_at); folder.mkdir(parents=True, exist_ok=True); cube = np.array([c['o'].get('cell') for c in B.C])
    cut = lambda L, T: np.concatenate([L[y:y + h, x:x + w].reshape(w * h, -1) for _, R in T for x, y, w, h in R]) if T else np.zeros((0, 3), 'f4')
    for n in sorted({s['a']['cell'] for s in B.S}):
        T = list(things(plan, n)); on = home == n; out = dict(spp=spp, sets=list(B.done), marks=[m for m, _ in T], sizes=[sum(w * h for *_, w, h in R) for _, R in T], known=cut(known[..., None], T)[:, 0] if T else [], net=json.dumps(B.fine), at=P[on], cubes=np.array([again(c) for c, q in zip(B.C, cube) if q == n], 'U16'))
        for k, (L, g, c) in B.done.items(): out.update({k: cut(L, T).astype('f2'), k + '_net': g.reshape(-1, 6, 3)[P[on]].astype('f2'), k + '_cubes': c[cube == n].astype('f2')})
        f = folder / f'{n}.npz'; z = dict(np.load(f, allow_pickle=False)) if f.exists() else None      # (sets that were not worked out this time stay as they are)
        for k in [str(k) for k in z['sets'] if str(k) not in B.done] if z else []:      # (thing by thing: what is new since then has the mean light of the arm)
            m = np.median(z[k][z['known']], 0) if z['known'].any() else np.zeros(3); i = np.cumsum([0, *z['sizes']]); has = {q: j for j, q in enumerate(z['marks'].tolist())}; at, cu = {a: j for j, a in enumerate(z['at'].tolist())}, {q: j for j, q in enumerate(z['cubes'].tolist())}; g, c = z[k + '_net'], z[k + '_cubes']; mg = np.median(g, 0) if len(g) else np.zeros((6, 3))
            out[k] = np.concatenate([z[k][i[has[q]]:i[has[q] + 1]] if q in has and i[has[q] + 1] - i[has[q]] == s else np.repeat(m[None], s, 0) for q, s in zip(out['marks'], out['sizes'])] or [np.zeros((0, 3))]).astype('f2'); out[k + '_net'] = np.array([g[at[a]] if a in at else mg for a in out['at'].tolist()], 'f2').reshape(-1, 6, 3); out[k + '_cubes'] = np.array([c[cu[q]] if q in cu else mg for q in out['cubes'].tolist()], 'f2').reshape(-1, 6, 3); out['sets'].append(k)
        np.savez_compressed(f, **out)


def plates(plan):      # the flat surfaces of a hall, as they lie in the light map: arm, way, how far out, from where to where (in the page's axes), and their rectangle there
    R = []
    for s in plan['shell']:
        P, a = s['P'], s['a']; n = len(P['way'])
        if 'cell' not in a or not n: continue
        q = a['co'][a['v']].astype('f8') * [1, -1, 1]; c = P['c']; ax = (P['way'] // 2)[c]; k = np.arange(len(c)); uvd = np.stack([q[k, np.where(ax == 0, 1, 0)], q[k, np.where(ax == 2, 1, 2)], q[k, ax]], 1); lo, hi = np.full((n, 3), 1e9), np.full((n, 3), -1e9); np.minimum.at(lo, c, uvd); np.maximum.at(hi, c, uvd); r = np.concatenate([s['at'][s['slot']], s['sw'][s['slot']]], 1)
        R += [(a['cell'], int(P['way'][i]), (lo[i, 2] + hi[i, 2]) / 2, lo[i, :2], hi[i, :2], r[i].tolist()) for i in np.nonzero((hi[:, 2] - lo[:, 2] < 0.004) & (r[:, 2:].min(1) > 3) & (r[:, 2:] == s['wh']).all(1))[0]]
    return R
def heal(L, known, R, reach=3.0):      # two arms are lit one after the other, each by itself: where a floor or a wall goes on from one into the next, both sides go half the way toward each other, less and less as far as `reach` meters
    for i, (ci, wi, di, li, hi, ri) in enumerate(R):
        for cj, wj, dj, lj, hj, rj in R[i + 1:]:
            if ci == cj or wi != wj or abs(di - dj) > 0.003: continue
            for u in (0, 1):      # side by side along u, touching along v
                v = 1 - u; one, two = ((li, hi, ri), (lj, hj, rj)) if abs(hi[u] - lj[u]) < 0.02 else ((lj, hj, rj), (li, hi, ri)) if abs(hj[u] - li[u]) < 0.02 else (None, None); a, b = max(li[v], lj[v]), min(hi[v], hj[v])
                if one is None or b - a < 0.3: continue
                t = np.linspace(a, b, max(3, int((b - a) / 0.1))); E = []
                for (l, h, (x, y, w, z)), end in ((one, -1), (two, 0)): S = np.s_[y:y + z, x:x + w]; M, k = (L[S], known[S]) if u == 0 else (L[S].transpose(1, 0, 2), known[S].T); at = (t - l[v]) / max(1e-9, h[v] - l[v]) * (len(M) - 1); E.append((np.stack([np.interp(at, np.arange(len(M)), M[:, end, c]) for c in range(3)], 1), np.interp(at, np.arange(len(M)), k[:, end] * 1.0) > 0.99, M, l, h))
                ok = (E[0][1] & E[1][1] & (E[0][0].min(1) > 0) & (E[1][0].min(1) > 0)).astype('f8')
                if ok.sum() < 3: continue
                g = np.exp(-0.5 * (np.arange(-20, 21) / 7) ** 2); soft = lambda q: np.convolve(np.pad(q, 20), g, 'valid'); w = np.maximum(soft(ok), 1e-6); r = np.stack([soft(np.where(ok, np.log(np.maximum(E[1][0][:, c], 1e-9) / np.maximum(E[0][0][:, c], 1e-9)), 0)) / w for c in range(3)], 1).clip(-0.7, 0.7)
                for (_, _, M, l, h), end in ((E[0], 1), (E[1], -1)):
                    p = np.linspace(l[v], h[v], len(M)); q = np.linspace(l[u], h[u], M.shape[1]); d = np.abs(q - (h[u] if end > 0 else l[u])); f = np.clip(1 - d / reach, 0, 1) ** 2; o = np.maximum(np.maximum(a - p, p - b), 0); f = f[None] * (np.clip(1 - o / 1.5, 0, 1) ** 2)[:, None]; M *= np.exp(end * 0.5 * np.stack([np.interp(p, t, r[:, c]) for c in range(3)], 1)[:, None] * f[..., None])


def together(K, plan, folder):      # -> the light of the whole hall as pack_light wants it: sets, which dots are known, which points of the net
    fine = points(K)[0]; n = fine['n'][0] * fine['n'][1] * fine['n'][2]; W, H = plan['w'], plan['h']; Z = {}; new, none = [], []; known, over = np.zeros((H, W), bool), np.zeros(n, bool); cells = sorted({s['a']['cell'] for s in plan['shell'] if 'cell' in s['a']})
    for c in cells: f = folder / f'{c}.npz'; Z[c] = dict(np.load(f, allow_pickle=False)) if f.exists() else none.append(c)
    names = list(dict.fromkeys(str(k) for z in Z.values() if z for k in z['sets'])); out = {k: [np.zeros((H, W, 3), 'f4'), np.zeros((n, 6, 3), 'f4'), np.zeros((plan['cubes'], 6, 3), 'f4')] for k in names}; mid = {k: np.median(np.concatenate([z[k][z['known']] for z in Z.values() if z and k in z] or [np.full((1, 3), 0.1)]), 0) for k in names}
    for c in cells:
        z = Z[c]; own = {}; i = 0
        if z:
            for m, s in zip(z['marks'].tolist(), z['sizes'].tolist()): own[m] = i; i += s
            same = json.loads(str(z['net'])) == json.loads(json.dumps(fine)); over[z['at']] |= same
        mean = {k: np.median(z[k][z['known']], 0) if z and k in z and z['known'].any() else mid[k] * (z is None) for k in names}      # (an arm that has been lit, but without daylight, has none)
        for m, R in things(plan, c):
            i = own.get(m); i is None and z and new.append(c)
            for x, y, w, h in R:
                s = np.s_[y:y + h, x:x + w]; known[s] = True if i is None else z['known'][i:i + w * h].reshape(h, w)
                for k in names: out[k][0][s] = mean[k] if i is None or k not in z else z[k][i:i + w * h].reshape(h, w, 3)
                i = None if i is None else i + w * h
        for k in names:
            if not z or k not in z: continue
            if same: out[k][1][z['at']] = z[k + '_net']
            has = dict(zip(z['cubes'].tolist(), z[k + '_cubes'])); [out[k][2].__setitem__(q['say']['cube'], has[again(q)]) for q in plan['copies'] if 'cube' in q['say'] and q['o'].get('cell') == c and again(q) in has]
    R = plates(plan); [heal(L, known, R) for L, _, _ in out.values()]
    if none: print('  (no light yet in: %s)' % ' '.join(none))
    if new: print('  (changed since they were lit, with the mean light of their arm for now: %s)' % ', '.join('%s %d' % (c, new.count(c)) for c in dict.fromkeys(new)))
    return {k: (L, g, c) for k, (L, g, c) in out.items()}, known, over


def from_hall(K):      # a store in a hall gets light from there through its glass: without it whatever looks out (the back of a show box, a mannequin) is black from there. For each square meter of glass three tenths of what its own lamps give for each square meter of floor, since the game shows all stores equally bright, but at least 70 lumens, about what falls on the fronts in the hall, and at most 140. It stands a hand before the glass, counts as one of the lamps, and the page is told nothing of it. Where the store's script has set such a lamp itself, that one counts
    f = K.front
    if K.panes != [] or not f: return
    O = K.outline or [[-K.w / 2, 0], [K.w / 2, 0], [K.w / 2, K.d], [-K.w / 2, K.d]]; area = abs(sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(O, O[1:] + O[:1]))) / 2; own = sum(l['lm'] * (2 * (1 - math.cos(math.radians(l['deg']) / 2)) if l['kind'] == 'spot' else 1) for l in K.lamps) / max(area, 1); lm = min(140, max(70, 0.3 * own))      # (a spot gives only what falls into its cone)
    for p in f.get('sides') or [dict(a=[f['glass'][1], 0], b=[f['glass'][0], 0], z0=f.get('sill') or 0, z1=f['head'])]:
        a, b = Vector((*p['a'], 0)), Vector((*p['b'], 0)); w, h = (b - a).length, p['z1'] - p['z0']; u = (b - a).normalized(); n = Vector((u.y, -u.x, 0)); c = kit.kelvin(3800)
        if any(o.data.type == 'AREA' and (o.location - a).dot(n) < 0.12 and -0.5 < (o.location - a).dot(u) < w + 0.5 and o.data.size * o.data.size_y > 0.2 * w for o in K.col['lamps'].objects): continue
        lt = bpy.data.lights.new('hall', 'AREA'); lt.shape = 'RECTANGLE'; lt.size, lt.size_y = w, h; lt.color = c; lt.energy = lm * w * h / 683 / float(np.array(c) @ LUM) * 10; o = bpy.data.objects.new('lamp_hall', lt); K.col['lamps'].objects.link(o); o.location = (a + b) / 2 + Vector((0, 0, (p['z0'] + p['z1']) / 2)) - n * 0.25; o.rotation_euler = n.to_track_quat('-Z', 'Y').to_euler(); bpy.context.view_layer.update()


def mark_of(K, plan, px):      # two rooms with the same mark are lit alike: what stands where, of what color, which lamps, which windows
    h = hashlib.sha1(repr((NEW, px, plan['w'], plan['h'], K.w, K.d, K.h, K.front, K.panes, K.suns, *([K.area, K.air] if K.air else []), [(o.data.type, *[round(v, 4) for v in (o.data.energy, *o.data.color, *sum(map(list, o.matrix_world), []))], *[round(getattr(o.data, k), 4) for k in ('shadow_soft_size', 'spot_size', 'spot_blend', 'size', 'size_y') if hasattr(o.data, k)]) for o in K.col['lamps'].objects])).encode()); seen = {}
    def add(a, ms, name, *more):
        k = id(a)
        if k not in seen: seen[k] = hashlib.sha1(b''.join(np.ascontiguousarray(a[q]).tobytes() for q in ('co', 'nor', 'v', 'tri', 'mi', 'tone') if q in a) + np.concatenate([[*albedo(m, name), solid(m), thin(m)] for m in ms or [None]]).round(4).tobytes()).digest()
        h.update(seen[k] + repr(more).encode())
    [add(s['a'], list(s['o'].data.materials), None, s['at'].tolist()) for s in plan['shell']]; [add(c['t']['a'], list(c['o'].data.materials), c['o']['prop'], np.array(c['o'].matrix_world).round(4).tolist(), [round(v, 3) for v in c['o'].color], c['say']) for c in plan['copies'] if c['t']['how'] != 'street']; [add(q['a'], list(q['o'].data.materials), q['o'].get('prop'), 'shade', [round(v, 3) for v in q['o'].color]) for q in plan['shade']]; return h.hexdigest()


def same_layout(K, plan):      # whether the room's pack as it stands is laid out like this plan, dot for dot: then nothing has changed its shape since
    p = pack.OUT / f'room_{K.name}.bin'
    if not p.exists(): return False
    J, num, _ = pack.read(p); old = {tuple(q) for m in J['meshes'] if 'pt' in m for q in pack.runs(num, m['pt']).tolist()}; new = {tuple(q) for s in plan['shell'] for q in s['a']['pt'].tolist()}; lm = sorted(tuple(c['lm']) for c in J['copies'] if 'lm' in c); print('  (%d of %d pieces of the pack lie where they lay)' % (len(old & new), len(old)))
    return old <= new and lm == sorted(tuple(c['say']['lm']) for c in plan['copies'] if 'lm' in c['say']) and [J['light']['w'], J['light']['h']] == [plan['w'], plan['h']]


if __name__ == '__main__':
    full = bool(os.environ.get('FULL')); p = argparse.ArgumentParser(); p.add_argument('room'); p.add_argument('--px', type=float, default=28 if full else 18); p.add_argument('--spp', type=int, default=24 if full else 10); p.add_argument('--wide', type=int, default=1024); p.add_argument('--nolight', action='store_true'); p.add_argument('--arms', default=''); p.add_argument('--sets', default='lamps,sky,sun'); p.add_argument('--again', action='store_true'); p.add_argument('--keep', action='store_true', help='only pack it again, with the light it has, as long as nothing has changed its shape'); p.add_argument('--later', action='store_true', help='a hall: only work out the light of these arms, pack it another time (--keep)'); p.add_argument('--blind', action='store_true', help='no pictures of the light'); p.add_argument('--look', action='store_true', help='pictures of the light, even if it has not changed'); p.add_argument('-v', action='store_true'); a = p.parse_args(); t = time.time()
    K = make.build(a.room); from_hall(K); plan = pack.layout(K, a.px, a.wide); print('%s: %d triangles, light map %d x %d (%.0f%% used), %.1f s' % (a.room, K.count(), plan['w'], plan['h'], plan['fill'] * 100, time.time() - t), flush=True); put = B = None; got = {}
    cells = sorted({s['a']['cell'] for s in plan['shell'] if 'cell' in s['a']}); todo = [c for c in cells if not a.arms or c in a.arms.split(',') or c.split('.')[0] in a.arms.split(',')]
    if cells and not a.nolight:
        kept = kit.LIB.parent / 'baked' / a.room
        if not a.keep:
            X = boxes(K, plan); near = lambda co: min(float(np.linalg.norm(np.maximum(np.maximum(X[c][0] - np.max(co, 0), np.min(co, 0) - X[c][1]), 0))) for c in todo) < 30; [bpy.data.objects.remove(o) for o in list(K.col['lamps'].objects) if not near([o.location])]      # (a lamp or a pane more than 30 m off gives an arm nothing that counts)
            print('  %s: %d of %d lamps' % (' '.join(todo), len(K.col['lamps'].objects), len(K.lamps))); B = light(K, plan, a.spp, a.px, cells=todo, near=near, sets=tuple(a.sets.split(','))); keep(K, plan, B, kept, a.spp)
            if a.later: print('%s: the light of %s is kept; %.1f s' % (a.room, ' '.join(todo), time.time() - t)); sys.exit()
        kept.mkdir(parents=True, exist_ok=True); L = together(K, plan, kept); put = lambda F: pack_light(plan, *points(K)[:2], L[0], L[1], F, got if B else None, True, L[2]); kept = kept.parent
        eye = kept / f'{a.room}.json'
        if a.keep and a.look: B = Bake(K, plan)
        if B and 'lamps' in getattr(B, 'done', ()): eye.write_text(json.dumps(dict(eye=B.eye)))
        elif B: B.eye = json.loads(eye.read_text())['eye']
    elif not a.nolight:      # what was worked out is kept: when only marks, looks, names have changed, or the way of packing, it holds
        kept = kit.LIB.parent / 'baked'; kept.mkdir(exist_ok=True); f = kept / f'{a.room}.npz'; mark = mark_of(K, plan, a.px); z = np.load(f, allow_pickle=False) if f.exists() and not a.again else None
        if z is not None and str(z['mark']) == mark and int(z['spp']) >= a.spp: print('  (nothing that light depends on has changed since it was last worked out)'); B = Bake(K, plan) if a.look else None; B and setattr(B, 'eye', json.loads((kept / f'{a.room}.json').read_text())['eye'])
        elif a.keep:
            if z is None or not same_layout(K, plan): sys.exit(f'{a.room}: its light is out of date (left as it is)')
        else:
            B = light(K, plan, a.spp, a.px); np.savez(f, mark=mark, spp=a.spp, sets=list(B.done), known=B.narrow(np.repeat(B.known[..., None], 3, -1).astype('f4'))[..., 0] > 0.5, **({} if B.over is None else dict(over=B.over)), **{k + s: v.astype('f2') for k, q in B.done.items() for s, v in zip(('', '_net', '_cubes'), q)}); (kept / f'{a.room}.json').write_text(json.dumps(dict(eye=B.eye))); z = np.load(f, allow_pickle=False)      # (eye: for test pictures, kit.shot)
        sets = {str(k): tuple(z[str(k) + s].astype('f4') for s in ('', '_net', '_cubes')) for k in z['sets']}; put = lambda F: pack_light(plan, *points(K)[:2], sets, z['known'], F, got if B else None, bool(K.panes), z['over'] if 'over' in z.files else None)
    t1 = time.time(); f = pack.pack_room(K, getattr(K.mod, 'LOOKS', []), plan, put); g = (plan['outer'] or any(c['t']['how'] == 'street' for c in plan['copies'])) and pack.pack_room(K, getattr(K.mod, 'LOOKS', []), plan, front=True); t2 = time.time(); new = pack.bring(pack.read(f)[0]['need'] + (pack.read(g)[0]['need'] if g else [])); a.v and pack.table(); t3 = time.time()
    if B and not a.blind: d = kept / 'look'; d.mkdir(exist_ok=True); B.look(got, d); print('  pictures of the light alone: %s/%s_*.jpg' % (d, a.room))
    print('%s: %.1f KB%s; %.1f s (packed in %.1f, what it needs in %.1f, pictures in %.1f)' % (f, f.stat().st_size / 1000, ', packed as well: ' + ', '.join(new) if new else '', time.time() - t, t2 - t1, t3 - t2, time.time() - t3))
