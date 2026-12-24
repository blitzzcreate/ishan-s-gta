# What the rooms behind the shop fronts are built with: a small language on top of Blender. A room is a script of its own (rooms/<name>.py) with a function build(K) that uses the kit K.
#
# The space of a room, in meters: x to the right as one stands in the street and looks at the shop, y into the room, z up. 0, 0, 0 is the middle of the front, on the inner face of the
# front wall, on the floor. So the street is at y < 0. A heading h is in degrees: 0 looks into the room (+y), 90 to the right (+x), 180 out to the street.
# Everything is as big as it is in life.
import bpy, bmesh, math, os, json, random, sys
import numpy as np
from mathutils import Vector, Matrix
from pathlib import Path

LIB = Path(os.environ.get('ROOMLIB') or Path(__file__).resolve().parents[2] / 'lib')      # props/<name>/, mats/<name>/, hdri/: too big for the repository. README.md says where all of it comes from
D2R = math.pi / 180


def srgb(c):      # '#rrggbb' or three numbers as on a screen -> linear
    if isinstance(c, str): c = [int(c[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return tuple(v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in c)


# the light outside for test pictures, as the page has it (53_interior.js): what a white wall gives off that looks out of the front into the open street (the sky), what the sun gives to one that faces it, where the sun stands (heading in the room: 180 is straight in through the front; height), and how far the eye is open
OUTSIDE = dict(day=((0.84, 0.93, 1.06), (5.05, 4.58, 3.93), (162, 44), 0.3), dusk=((0.54, 0.45, 0.40), (3.6, 2.2, 1.1), (224, 7.6), 0.6), night=((0.013, 0.010, 0.010), None, None, 0.7))
WHITE = 3700      # what an eye that has got used to a room takes for white (kelvin): a lamp of 2800 looks warm by this, not orange, and the daylight a little blue
def kelvin(t, white=WHITE):      # the color of a lamp of so many kelvin, linear, its brightest part 1
    if white: a, b = kelvin(t, 0), kelvin(white, 0); q = [u / v for u, v in zip(a, b)]; m = max(q); return tuple(v / m for v in q)
    t /= 100; r = 255 if t <= 66 else 329.7 * (t - 60) ** -0.1332; g = 99.47 * math.log(t) - 161.12 if t <= 66 else 288.12 * (t - 60) ** -0.0755; b = 255 if t >= 66 else 0 if t <= 19 else 138.52 * math.log(t - 10) - 305.04
    q = srgb([min(1, max(0, v / 255)) for v in (r, g, b)]); m = max(q); return tuple(v / m for v in q)


# a mesh as plain arrays (co: points, n: how many corners each side has, v: the point of each corner, nor uv: of each corner, mi: the material of each side, tone piece), such arrays moved to another place, and several of them as one mesh
def arrays(me):
    nv, nl, np_ = len(me.vertices), len(me.loops), len(me.polygons); g = lambda c, k, n, t='f4': (lambda a: (c.foreach_get(k, a), a)[1])(np.empty(n, t)); co = g(me.vertices, 'co', nv * 3).reshape(-1, 3); n = g(me.polygons, 'loop_total', np_, 'i4'); v = g(me.loops, 'vertex_index', nl, 'i4'); nor = g(me.corner_normals, 'vector', nl * 3).reshape(-1, 3); mi = g(me.polygons, 'material_index', np_, 'i4')
    u = me.uv_layers.get('uv') or (me.uv_layers[0] if len(me.uv_layers) else None); uv = g(u.data, 'uv', nl * 2).reshape(-1, 2) if u else np.zeros((nl, 2), 'f4'); at = lambda k, d, m, t: g(me.attributes[k].data, 'value', m, t) if k in me.attributes else np.full(m, d, t)
    return dict(co=co, n=n, v=v, nor=nor, uv=uv, mi=mi, tone=at('tone', 1, nv, 'f4'), piece=at('piece', 0, np_, 'i4'))


def shift(a, M):
    a = dict(a); m = np.array(M, 'f8'); n = a['n']; a['co'] = (a['co'] @ m[:3, :3].T + m[:3, 3]).astype('f4'); q = a['nor'] @ np.linalg.inv(m[:3, :3]); a['nor'] = (q / np.maximum(1e-9, np.linalg.norm(q, axis=1, keepdims=True))).astype('f4')
    if np.linalg.det(m[:3, :3]) < 0:      # a mirrored copy: every side turns the other way
        s = np.concatenate([[0], np.cumsum(n)[:-1]]); f = np.repeat(np.arange(len(n)), n); r = 2 * s[f] + n[f] - 1 - np.arange(len(f)); a.update({k: a[k][r] for k in ('v', 'nor', 'uv', 'lm', 'lb') if k in a})
        if 'tri' in a: t = (2 * s + n - 1)[a['trif']][:, None] - a['tri']; a['tri'] = t[:, ::-1]
    return a


def meld(parts, name, layers=('uv',)):      # parts: [(arrays, [materials]), ...]; more layers of picture coordinates than 'uv' under their name in the arrays
    mats, V, N, C, X, MI, T, P, U, off = [], [], [], [], [], [], [], [], {k: [] for k in layers}, 0; dye = any('dye' in a for a, _ in parts)
    for a, ms in parts:
        ix = [];
        for m in ms or [None]:
            if m not in mats: mats.append(m)
            ix.append(mats.index(m))
        V.append(a['co']); N.append(a['n']); C.append(a['v'] + off); off += len(a['co']); X.append(a['nor']); MI.append(np.array(ix, 'i4')[np.minimum(a['mi'], len(ix) - 1)]); T.append(a['tone']); P.append(a['piece']); [U[k].append(a[k]) for k in layers]
    V, N, C, X, MI, T, P = [np.concatenate(q) for q in (V, N, C, X, MI, T, P)]; me = bpy.data.meshes.new(name); me.vertices.add(len(V)); me.vertices.foreach_set('co', V.ravel()); me.loops.add(len(C)); me.loops.foreach_set('vertex_index', C); me.polygons.add(len(N)); me.polygons.foreach_set('loop_start', np.concatenate([[0], np.cumsum(N)[:-1]]).astype('i4')); me.polygons.foreach_set('material_index', MI)
    for k in layers: me.uv_layers.new(name=k).data.foreach_set('uv', np.concatenate(U[k]).ravel())
    if (T < 1).any(): me.attributes.new('tone', 'FLOAT', 'POINT').data.foreach_set('value', T)
    if P.any(): me.attributes.new('piece', 'INT', 'FACE').data.foreach_set('value', P)
    if dye: me.attributes.new('dye', 'FLOAT_COLOR', 'POINT').data.foreach_set('color', np.concatenate([np.broadcast_to(np.array(a.get('dye', (1, 1, 1, 1)), 'f4'), (len(a['co']), 4)) for a, _ in parts]).ravel())      # (the color each copy has of its own)
    [me.materials.append(m) for m in mats]; me.update(calc_edges=True); me.polygons.foreach_set('use_smooth', np.ones(len(N), bool)); me.normals_split_custom_set(X); return me


def named(names): return ([n for n in names if n == 'prop'] or [n for n in names if n.split('.')[0] == 'prop'])[:1]      # the one object of a prop.blend (Blender may have made it 'prop.001')


class Kit:
    def __init__(K, name, w, d, h, front=None, seed=1, panes=None, suns=None, outline=None, box=None, air=None):
        # front: the opening in the front wall (False: it has none, one comes in elsewhere). glass: [x0, x1] from the first pane to the last, with the door in it; sill, head: from what height to what height the panes go (a door goes to the floor); door: [x0, x1]; hinge: 'l' or 'r'
        # panes: all glazed openings, if there are others than the front: [dict(a=[x, y], b=[x, y], z0=, z1=), ...], a and b its left and right end as seen from inside. suns: [[heading, height], ...] in degrees: where the sun stands for this room by day and at sunset (180: it shines straight in through the front), if that is known ([]: it never gets in). outline: [[x, y], ...] of the floor, if the room is no plain box
        # A hall with skylights and several floors: box: [x0, y0, x1, y1], where it lies, if its origin is not the middle of a front. air: [along, up], meters from one point in the air to the next (0.6 and 0.45 in a room). A pane may lie overhead: dict(quad=[four corners [x, y, z] in turn]) or dict(disc=[x, y, z, radius]), milky glass that shines evenly down; k: how bright against the open sky (1)
        # What stands in a hall says to which arm of it it belongs: o['cell'] = 'N1.2' (each is drawn by itself, so that the page can leave out what nobody sees; none longer than 65 m), o['z0'] = 5.4: how high its floor lies, o['px'] = 1.6: how much finer its light is than that of the rest. K.arms: what the page has to know of the arms, handed on as it is
        # panes=[]: no daylight at all (a store in a hall): then its points in the air are a meter apart if it says nothing else, and what it makes itself with K.own is lit no finer than the rest of it. o['shade'] = 1 on a thing, or K.put(..., shade=1): it is there for the light only, it throws its shadow and its color, but the page never sees it: a stand-in for what the page puts there itself
        bpy.ops.wm.read_factory_settings(use_empty=True); K.name, K.w, K.d, K.h = name, w, d, h; K.area = [float(v) for v in box or (-w / 2, 0, w / 2, d)]; K.rnd = random.Random(seed); K.panes, K.suns, K.outline, K.air, K.arms = panes, suns, outline, air or ((1.0, 0.8) if panes == [] else None), None
        if box: K.w, K.d = K.area[2] - K.area[0], K.area[3] - K.area[1]
        K.front = None if front is False else dict(dict(glass=[-2.9, 2.9], sill=0.45, head=2.85, door=[1.45, 2.45], hinge='r', wall=0.24), **(front or {}))
        K.sc = bpy.context.scene; K.marks, K.solid, K.cams, K.lamps, K.slots = [], [], {}, [], {}; K.mats = {}; K.lost = set(); K.kept = {}
        K.col = {};
        for n in ('shell', 'props', 'lamps', 'out'): c = bpy.data.collections.new(n); K.sc.collection.children.link(c); K.col[n] = c

    # ------------------------------------------------------------------------- what things are made of
    # a surface from the library (mats/<name>/: color.*, normal.*, rough.*, meta.json with "size": how many meters one picture is wide). over: tint (a color it is multiplied with), rough (times), size, slot (see paint), metal, coat, bump (times the relief), turn (degrees the picture is turned: wood has its grain along v, a board that runs left to right needs 90), plain=1 (only relief and roughness of the picture, the color is the tint: painted brick)
    def mat(K, name, **over):
        key = name + json.dumps(over, sort_keys=True, default=str);
        if key in K.mats: return K.mats[key]
        d = LIB / 'mats' / name; m = bpy.data.materials.new(over.get('id') or name); K.mats[key] = m; m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; b = N['Principled BSDF']; meta = {}
        if not (d / 'meta.json').exists():
            if name not in K.lost: K.lost.add(name); print('(no surface "%s" in the library yet: plain gray)' % name)
            b.inputs['Base Color'].default_value = (*srgb(over.get('tint', '#9a958c')), 1); b.inputs['Roughness'].default_value = 0.6 * over.get('rough', 1)
        else:
            meta = json.loads((d / 'meta.json').read_text()); pic = lambda k: next((p for e in ('jpg', 'png', 'webp') if (p := d / f'{k}.{e}').exists()), None)
            uv = N.new('ShaderNodeUVMap'); uv.uv_map = 'uv'; mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1 / over.get('size', meta.get('size', 1)),) * 3; mp.inputs['Rotation'].default_value[2] = over.get('turn', 0) * D2R; L.new(uv.outputs[0], mp.inputs[0])      # (the picture coordinates are in meters)
            def tex(k, data):
                p = pic(k)
                if not p: return None
                t = N.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(str(p), check_existing=True); t.image.colorspace_settings.name = 'Non-Color' if data else 'sRGB'; L.new(mp.outputs[0], t.inputs[0]); return t
            c, n, r = None if over.get('plain') else tex('color', False), tex('normal', True), tex('rough', True)
            if not c: b.inputs['Base Color'].default_value = (*srgb(over.get('tint', '#ffffff')), 1)
            else:
                mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 1; L.new(c.outputs[0], mx.inputs[6]); mx.inputs[7].default_value = (*srgb(over.get('tint', '#ffffff')), 1); L.new(mx.outputs[2], b.inputs['Base Color'])
            if n: q = N.new('ShaderNodeNormalMap'); q.inputs['Strength'].default_value = over.get('bump', 1); L.new(n.outputs[0], q.inputs['Color']); L.new(q.outputs[0], b.inputs['Normal'])
            if r: q = N.new('ShaderNodeMath'); q.operation = 'MULTIPLY'; q.inputs[1].default_value = over.get('rough', 1); L.new(r.outputs[0], q.inputs[0]); L.new(q.outputs[0], b.inputs['Roughness'])
        b.inputs['Metallic'].default_value = over.get('metal', meta.get('metal', 0)); b.inputs['Coat Weight'].default_value = over.get('coat', 0)
        m['room'] = json.dumps(dict(lib=name, size=over.get('size', meta.get('size', 1)), **{k: v for k, v in over.items() if k not in ('size', 'id')})); return K.dye(m, over.get('slot'))

    # slot 'tint': every copy of a prop may have a color of its own (K.put(..., tint='#8a2f35')), these materials are multiplied with it
    def times(K, m, socket, out):      # multiplies what goes into a socket of the shader (or what is set there) with a color
        N, L = m.node_tree.nodes, m.node_tree.links; b = N['Principled BSDF']; s = b.inputs[socket]; mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 1
        if s.is_linked: L.new(s.links[0].from_socket, mx.inputs[6])
        else: mx.inputs[6].default_value = s.default_value
        L.new(out, mx.inputs[7]); L.new(mx.outputs[2], s); return m
    def dye(K, m, slot): return K.times(m, 'Base Color', m.node_tree.nodes.new('ShaderNodeObjectInfo').outputs['Color']) if slot == 'tint' else m

    # f(x, y, z) -> 0..1 in the thing's own space: multiplies the color, or the strength of a glow, point by point: a lampshade brighter near its bulb, dirt toward the floor, pale edges. (Give it points enough to follow)
    def tone(K, o, f):
        me = o.data; a = me.attributes.get('tone') or me.attributes.new('tone', 'FLOAT', 'POINT'); a.data.foreach_set('value', [min(1.0, max(0.0, f(*v.co))) for v in me.vertices])
        for i, m in enumerate(me.materials):
            if m is None or 'room' not in m or (q := json.loads(m['room'])).get('tone'): continue
            key = ('tone', m.name)
            if key not in K.mats: t = m.copy(); K.mats[key] = t; t['room'] = json.dumps(dict(q, tone=1)); n = t.node_tree.nodes.new('ShaderNodeAttribute'); n.attribute_name = 'tone'; K.times(t, 'Emission Color' if 'glow' in q else 'Base Color', n.outputs['Color'])
            me.materials[i] = K.mats[key]
        return o

    # a plain color. slot: a name under which the game may put another color in some places ('wall', 'wood', 'seat'...), so that no two places with the same room look the same; 'front|wood': the front, which goes with the wood where nothing is said of it
    def paint(K, color, rough=0.55, metal=0.0, slot=None, coat=0.0, name=None):
        key = ('paint', str(color), rough, metal, slot, coat);
        if key in K.mats: return K.mats[key]
        m = bpy.data.materials.new(name or 'paint'); K.mats[key] = m; m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*srgb(color), 1); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal; b.inputs['Coat Weight'].default_value = coat
        m['room'] = json.dumps(dict(color=color, rough=rough, metal=metal, slot=slot, coat=coat)); return K.dye(m, slot)

    def glass(K, tint='#ffffff', rough=0.0):
        key = ('glass', tint, rough)
        if key in K.mats: return K.mats[key]
        m = bpy.data.materials.new('glass'); K.mats[key] = m; m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*srgb(tint), 1); b.inputs['Roughness'].default_value = rough; b.inputs['Transmission Weight'].default_value = 1; b.inputs['IOR'].default_value = 1.5; m['room'] = json.dumps(dict(glass=1, color=tint, rough=rough)); return K.through(m, ('Is Camera Ray', 'Is Glossy Ray', 'Is Transmission Ray'), [0.92 * math.sqrt(v) for v in srgb(tint)])

    def glow(K, color='#ffd9a8', strength=6.0, slot=None):      # a thing that shines itself: a bulb, a lit sign. It throws no light in the bake (put a lamp there)
        key = ('glow', str(color), strength, slot)
        if key in K.mats: return K.mats[key]
        m = bpy.data.materials.new('glow'); K.mats[key] = m; m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (0, 0, 0, 1); b.inputs['Emission Color'].default_value = (*srgb(color), 1); b.inputs['Emission Strength'].default_value = strength; m['room'] = json.dumps(dict(glow=strength, color=color, slot=slot)); return K.through(m, ('Is Camera Ray', 'Is Glossy Ray', 'Is Transmission Ray'), (1, 1, 1))

    def through(K, m, seen, color):      # glass and bulbs are there for the eye; the light of the room goes through them as if they were not (else every pane and every bulb would throw a shadow)
        N, L = m.node_tree.nodes, m.node_tree.links; p, t, x, o = N.new('ShaderNodeLightPath'), N.new('ShaderNodeBsdfTransparent'), N.new('ShaderNodeMixShader'), next(n for n in N if n.type == 'OUTPUT_MATERIAL'); t.inputs[0].default_value = (*color, 1); s = None
        for k in seen:
            if s is None: s = p.outputs[k]; continue
            q = N.new('ShaderNodeMath'); q.operation = 'MAXIMUM'; L.new(s, q.inputs[0]); L.new(p.outputs[k], q.inputs[1]); s = q.outputs[0]
        L.new(s, x.inputs[0]); L.new(t.outputs[0], x.inputs[1]); L.new(N['Principled BSDF'].outputs[0], x.inputs[2]); L.new(x.outputs[0], o.inputs[0]); return m

    # a picture the game draws itself: 'name' (the name of the place, in its letters), 'menu', 'board', 'art1'... w, h: how big it is in meters
    def slot(K, slot, w, h, rough=0.6, glow=0):
        m = bpy.data.materials.new('slot_' + slot); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (0.5, 0.48, 0.44, 1); b.inputs['Roughness'].default_value = rough; m['room'] = json.dumps(dict(pic=slot, w=w, h=h, rough=rough, glow=glow)); return m

    # ------------------------------------------------------------------------- shapes
    # The page draws only the outer side of things (Blender's pictures show both): the corners of a side go round counterclockwise as seen from outside. A closed thing that is inside out is turned by itself
    def add(K, name, verts, faces, mat, smooth=False, col='shell', uv=True):
        if len(faces) > 3 and K.inward(verts, faces): faces = [tuple(reversed(f)) for f in faces]
        me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in verts], [], faces); me.update(); o = bpy.data.objects.new(name, me); K.col[col].objects.link(o)
        for m in (mat if isinstance(mat, (list, tuple)) else [mat]): me.materials.append(m)
        if smooth: me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
        if uv: K.uv(o)
        return o

    def inward(K, verts, faces):      # closed, and its sides look inward?
        e = {}
        for f in faces:
            for a, b in zip(f, f[1:] + f[:1]): e[a, b] = e.get((a, b), 0) + 1
        if any(n != 1 or (b, a) not in e for (a, b), n in e.items()): return False
        V = [Vector(v) for v in verts]; return sum(V[f[0]].dot(V[f[i]].cross(V[f[i + 1]])) for f in faces for i in range(1, len(f) - 1)) < 0

    def uv(K, o, off=None):      # the picture on it lies flat on each side, in meters (the size of the surface is applied when it is drawn), a little elsewhere on each thing, and never mirrored as seen from the front. A picture of the game's (K.slot) fills the thing from edge to edge
        me = o.data; u = me.uv_layers.get('uv') or me.uv_layers.new(name='uv'); off = off or (K.rnd.random() * 7, K.rnd.random() * 7); me.update()
        if not len(me.polygons): return
        g = lambda c, k, n, t='f4': (lambda a: (c.foreach_get(k, a), a)[1])(np.empty(n, t)); M = np.array(o.matrix_basis); co = g(me.vertices, 'co', len(me.vertices) * 3).reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]; fn = g(me.polygons, 'normal', len(me.polygons) * 3).reshape(-1, 3) @ M[:3, :3].T
        f = np.repeat(np.arange(len(me.polygons)), g(me.polygons, 'loop_total', len(me.polygons), 'i4')); c = co[g(me.loops, 'vertex_index', len(me.loops), 'i4')]; ax = np.abs(fn).argmax(1)[f]; s = np.sign(fn[f, ax]); s[s == 0] = 1
        q = np.where((ax == 0)[:, None], np.stack([c[:, 1] * s, c[:, 2]], 1), np.where((ax == 1)[:, None], np.stack([-c[:, 0] * s, c[:, 2]], 1), np.stack([c[:, 0], c[:, 1] * s], 1))) + np.array(off)
        for i, m in enumerate(me.materials):
            if m and 'pic' in json.loads(m.get('room', '{}')):
                for d in range(6):      # (each side has all of it)
                    k = (g(me.polygons, 'material_index', len(me.polygons), 'i4')[f] == i) & (ax * 2 + (s > 0) == d)
                    if k.any(): lo, hi = q[k].min(0), q[k].max(0); q[k] = (q[k] - lo) / np.maximum(hi - lo, 1e-6)
        u.data.foreach_set('uv', q.astype('f4').ravel())

    def box(K, name, x0, y0, z0, x1, y1, z1, mat, bevel=0.0, seg=2, col='shell'):      # from corner to corner; bevel: how much is taken off the edges (nothing real has a sharp edge: 0.002 to 0.006)
        (x0, x1), (y0, y1), (z0, z1) = sorted((x0, x1)), sorted((y0, y1)), sorted((z0, z1)); v = [(x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)]; o = K.add(name, v, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], mat, col=col)
        if bevel: K.bevel(o, bevel, seg)
        return o

    def bevel(K, o, w=0.003, seg=2, angle=35):
        m = o.modifiers.new('bevel', 'BEVEL'); m.width = w; m.segments = seg; m.limit_method = 'ANGLE'; m.angle_limit = angle * D2R; m.harden_normals = True; K.apply(o); K.smooth(o); return o

    def smooth(K, o, angle=40):
        me = o.data; me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); me.set_sharp_from_angle(angle=angle * D2R); return o

    def apply(K, o):
        dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); old = o.data; o.modifiers.clear(); o.data = me; bpy.data.meshes.remove(old) if old.users == 0 else None; return o

    def turn(K, name, profile, x, y, z, mat, n=32, col='shell'):      # turned on a lathe: profile [[radius, height], ...] from below up (a bowl: up its outer side and down its inner one)
        if sum((a[0] ** 2 + a[0] * b[0] + b[0] ** 2) * (b[1] - a[1]) for a, b in zip(profile, profile[1:])) < 0: profile = profile[::-1]      # (so that it looks outward whichever way it is given)
        V, F = [], []
        for r, h in profile:
            for i in range(n): a = i / n * 2 * math.pi; V.append((x + r * math.cos(a), y + r * math.sin(a), z + h))
        for j in range(len(profile) - 1):
            for i in range(n): F.append((j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i))
        for j, up in ((0, 0), (len(profile) - 1, 1)):
            if profile[j][0] > 1e-4: F.append(tuple(j * n + i for i in (range(n) if up else reversed(range(n)))))
        return K.smooth(K.add(name, V, F, mat, col=col))

    def pipe(K, name, pts, r, mat, n=10, cyclic=False, res=6, col='shell'):      # a tube along points, bent smoothly
        cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = r; cu.bevel_resolution = max(1, n // 4); cu.use_fill_caps = True; cu.resolution_u = res; s = cu.splines.new('BEZIER' if res > 1 else 'POLY')
        if res > 1:
            s.bezier_points.add(len(pts) - 1)
            for p, q in zip(s.bezier_points, pts): p.co = q; p.handle_left_type = p.handle_right_type = 'AUTO'
        else:
            s.points.add(len(pts) - 1)
            for p, q in zip(s.points, pts): p.co = (*q, 1)
        s.use_cyclic_u = cyclic; o = bpy.data.objects.new(name, cu); K.sc.collection.objects.link(o); dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); bpy.data.objects.remove(o); bpy.data.curves.remove(cu)
        q = bpy.data.objects.new(name, me); K.col[col].objects.link(q); me.materials.clear(); me.materials.append(mat); K.uv(q); return K.smooth(q)

    def sweep(K, name, path, profile, mat, closed=False, col='shell'):      # a molding: profile [[out, up], ...] from below up along a path of [x, y] on the floor plan, out to the left of the way it goes; z comes from the profile. Corners are mitred
        if sum((a[0] + b[0]) * (b[1] - a[1]) for a, b in zip(profile, profile[1:])) < 0: profile = profile[::-1]
        P = [Vector((p[0], p[1])) for p in path]; n = len(P); V, F = [], []; m = len(profile)
        for i, p in enumerate(P):
            a = (p - P[i - 1]).normalized() if (closed or i) else None; b = (P[(i + 1) % n] - p).normalized() if (closed or i < n - 1) else None; a = a or b; b = b or a; na, nb = Vector((-a.y, a.x)), Vector((-b.y, b.x)); q = (na + nb).normalized(); k = 1 / max(0.3, q.dot(na))
            for o, z in profile: V.append((p.x + q.x * k * o, p.y + q.y * k * o, z))
        for i in range(n if closed else n - 1):
            for j in range(m - 1): a, b = i * m + j, ((i + 1) % n) * m + j; F.append((a, a + 1, b + 1, b))
        return K.smooth(K.add(name, V, F, mat, col=col), 30)

    # ------------------------------------------------------------------------- the room itself
    # floor, ceiling, four walls with the opening of the front in one of them, a skirting board. back: how high the ceiling is (h) and what the walls are made of; more: 'floor', 'ceil', 'left', 'right', 'rear', 'front' -> a surface of their own
    def room(K, floor, wall, ceil, skirt=None, skirt_h=0.12, **more):
        w, d, h = K.w / 2, K.d, K.h; f = K.front; (a, b), s, e, (p, q) = f['glass'], f['sill'], f['head'], f['door']; t = 0.02
        quad = lambda n, v, m: K.add(n, v, [(0, 1, 2, 3)], m)
        quad('floor', [(-w, 0, 0), (w, 0, 0), (w, d, 0), (-w, d, 0)], floor); quad('ceil', [(-w, d, h), (w, d, h), (w, 0, h), (-w, 0, h)], ceil)
        quad('left', [(-w, 0, 0), (-w, d, 0), (-w, d, h), (-w, 0, h)], more.get('left', wall)); quad('right', [(w, d, 0), (w, 0, 0), (w, 0, h), (w, d, h)], more.get('right', wall)); quad('rear', [(-w, d, 0), (w, d, 0), (w, d, h), (-w, d, h)], more.get('rear', wall))
        fw = more.get('front', wall); R = lambda n, x0, x1, z0, z1: x1 - x0 > 1e-3 and z1 - z0 > 1e-3 and quad(n, [(x1, 0, z0), (x0, 0, z0), (x0, 0, z1), (x1, 0, z1)], fw)
        R('front_l', -w, a, 0, h); R('front_r', b, w, 0, h); R('front_t', a, b, e, h); R('front_s1', a, p, 0, s); R('front_s2', q, b, 0, s)      # beside the panes, over them, and the sill left and right of the door. The reveals, the frames, the glass and the door are the game's (they differ from place to place)
        if skirt: K.sweep('skirt', [(b, 0), (w, 0), (w, d), (-w, d), (-w, 0), (a, 0)], [[0.014, 0], [0.014, skirt_h - 0.012], [0.006, skirt_h], [0, skirt_h]], skirt)
        K.wall([(q, 0), (w, 0), (w, d), (-w, d), (-w, 0), (p, 0)])

    # ------------------------------------------------------------------------- things from the library
    # props/<name>/prop.blend with one object "prop" (origin on the floor, in the middle; its front toward -y) and meta.json: size, solid (boxes nobody walks through: [[x0, y0, x1, y1, z1], ...]), seat ({x, y, z, h}, for a chair), tris, source. All copies share one mesh
    # more: tint='#8a2f35' (see dye), id='r1_07' (so that the game can take this one away), part='...' (it moves); anything else is kept with it
    def put(K, name, x, y, z=0.0, h=0.0, s=1.0, solid=True, **tag):
        d = LIB / 'props' / name; key = 'prop:' + name
        if key not in K.kept:
            if (d / 'prop.blend').exists():
                with bpy.data.libraries.load(str(d / 'prop.blend')) as (src, dst): dst.objects = named(src.objects)
                if not dst.objects: raise SystemExit('props/%s/prop.blend has no object called "prop" (it may just be written anew: try again)' % name)
                K.kept[key] = (K.one(dst.objects[0].data, name), json.loads((d / 'meta.json').read_text()))
            else:
                if name not in K.lost: K.lost.add(name); print('(no "%s" in the library yet: a gray box)' % name)
                q = K.box('ghost', -0.25, -0.25, 0, 0.25, 0.25, 0.8, K.paint('#8a8a8a')); me = q.data; bpy.data.objects.remove(q); K.kept[key] = (me, {})
        me, meta = K.kept[key]; o = bpy.data.objects.new(name, me); K.col['props'].objects.link(o); o.location = (x, y, z); o.rotation_euler = (0, 0, (180 - h) * D2R); o.scale = (s, s, s); o['prop'] = name
        for k, v in tag.items(): o[k] = v
        if tag.get('tint'): o.color = (*srgb(tag['tint']), 1)
        if solid:
            for q in meta.get('solid', []): K.solid.append(dict(box=[v * s for v in q], x=x, y=y, h=h, z=z))
        return o      # (h: which way its front looks: 180 = toward the street, as it lies in its own file)

    # a thing this room makes itself and uses many times (a booth, a screen of slats, a beam): what = a function f(K) that builds it at 0, 0, 0 with its front toward -y, or a list of things built already. It becomes one mesh; K.put(name, ...) puts copies of it like one from the library, and it is packed with the room
    def own(K, name, what, solid=(), seat=None, **meta):
        if callable(what): have = set(bpy.data.objects); what(K); what = [o for o in bpy.data.objects if o not in have]
        me = K.join(what, name); K.kept['prop:' + name] = (me, dict(meta, solid=[list(q) for q in solid], seat=seat, own=1)); return me

    def join(K, objs, name):      # several things as one mesh, in the space of the room; the things themselves are gone after that
        objs = [o for o in objs if o.type == 'MESH']; me = meld([(shift(arrays(o.data), o.matrix_basis), list(o.data.materials)) for o in objs], name); [bpy.data.objects.remove(o) for o in objs]; return me

    def one(K, me, home):      # every prop brings copies of its materials and their pictures along: all that say the same of themselves become one
        for i, m in enumerate(me.materials):
            if m is None or 'room' not in m: continue
            q = json.loads(m['room'])
            if 'own' in q and 'from' not in q: q['home'] = home; m['room'] = json.dumps(q)      # (whose pictures they are)
            key = ('one', m.name.split('.')[0], m['room'])
            if key not in K.mats: K.mats[key] = K.mat(q['lib'], **{k: v for k, v in q.items() if k != 'lib'}) if 'lib' in q and not q.get('tone') else m
            me.materials[i] = K.mats[key]
            if K.mats[key] != m and not m.users: bpy.data.materials.remove(m)
        return me

    def slack(K, x, y, h, by=0.03, deg=4): r = K.rnd; return x + r.uniform(-by, by), y + r.uniform(-by, by), h + r.uniform(-deg, deg)      # nobody puts chairs back quite straight

    # ------------------------------------------------------------------------- light
    # kind: 'bulb' (all round, r: how big), 'spot' (deg: how wide), 'panel' (w x d, facing down unless aim), 'strip' (from a to b: use panel with d 0.02). lm: lumens; k: kelvin. aim: a point it looks at
    def lamp(K, kind, x, y, z, lm=800, k=2900, r=0.03, deg=60, soft=0.35, w=0.3, d=0.3, aim=None, group='main'):      # deg: how far a spot is open. It only cuts: a narrower one of as many lumens is no brighter here (in life it would be), it needs more of them
        lt = bpy.data.lights.new(kind, {'bulb': 'POINT', 'spot': 'SPOT', 'panel': 'AREA'}[kind]); c = kelvin(k); lt.color = c; lum = 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]
        lt.energy = lm / 683 / lum * (4 if kind == 'spot' else 1) * 10      # (Blender's watts are light, not electricity. Ten times the real thing: a room lit like a real one, some 150 lux, then looks right without any other exposure)
        if kind == 'panel': lt.shape = 'RECTANGLE'; lt.size, lt.size_y = w, d
        else: lt.shadow_soft_size = r
        if kind == 'spot': lt.spot_size = deg * D2R; lt.spot_blend = soft
        o = bpy.data.objects.new('lamp_' + group, lt); K.col['lamps'].objects.link(o); o.location = (x, y, z)
        if aim: o.rotation_euler = (Vector(aim) - Vector((x, y, z))).to_track_quat('-Z', 'Y').to_euler()
        K.lamps.append(dict(kind=kind, at=[x, y, z], lm=lm, k=k, aim=aim, group=group, **(dict(deg=deg, soft=soft, r=r) if kind == 'spot' else dict(w=w, d=d) if kind == 'panel' else dict(r=r)))); return o

    # ------------------------------------------------------------------------- what the game has to know
    def mark(K, kind, x, y, z=0.0, h=0.0, **more): K.marks.append(dict(kind=kind, x=round(x, 3), y=round(y, 3), z=round(z, 3), h=round(h, 1), **more))      # kinds: seat, table, stand, way, door, mirror, rack, bed, ... (PLAN3.md)
    def wall(K, pts, z0=0.0, z1=None): K.solid.append(dict(wall=[[round(a, 3), round(b, 3)] for a, b in pts], z0=z0, z1=z1 or K.h))      # a line nobody walks through
    def block(K, x0, y0, x1, y1, z1=1.0, z0=0.0): K.solid.append(dict(box=[x0, y0, x1, y1, z1], x=0, y=0, h=180, z=z0))
    def cam(K, name, at, look, lens=24): K.cams[name] = dict(at=list(at), look=list(look), lens=lens)

    # ------------------------------------------------------------------------- a picture of it
    def shot(K, cam, out, light='day', spp=48, res=(960, 540), threads=None):
        sc = K.sc; sc.render.engine = 'CYCLES'; cy = sc.cycles; cy.device = 'CPU'; cy.samples = spp; cy.use_denoising = True; cy.max_bounces = 7; cy.diffuse_bounces = 5; cy.caustics_reflective = cy.caustics_refractive = False; cy.sample_clamp_indirect = 6; cy.use_adaptive_sampling = True
        sc.render.threads_mode = 'FIXED'; sc.render.threads = int(threads or os.environ.get('BL_THREADS', 2)); w = sc.world or bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; N, L = w.node_tree.nodes, w.node_tree.links; N.clear(); o = N.new('ShaderNodeOutputWorld'); b = N.new('ShaderNodeBackground'); L.new(b.outputs[0], o.inputs[0])
        pic = LIB / 'hdri' / 'street.hdr'; sky, sun, way, expo = OUTSIDE[light]; turn = float(os.environ.get('SKYTURN', 90)); b.inputs[1].default_value = 1; K.front_of_test(); [bpy.data.objects.remove(x) for x in list(sc.objects) if x.name.startswith('test_sun')]
        if pic.exists():      # a photographed street, made as bright and of such a color that a white wall opposite gives off what it does in the page; its own sun is taken out
            t = N.new('ShaderNodeTexEnvironment'); t.image = im = bpy.data.images.load(str(pic), check_existing=True); q = N.new('ShaderNodeTexCoord'); m = N.new('ShaderNodeMapping'); m.inputs['Rotation'].default_value[2] = turn * D2R; L.new(q.outputs['Generated'], m.inputs[0]); L.new(m.outputs[0], t.inputs[0])
            if 'card' not in K.kept: K.kept['card'] = K.card(im, turn)
            top, card = K.kept['card']; a, c = [N.new('ShaderNodeVectorMath') for _ in 'ab']; a.operation, c.operation = 'MINIMUM', 'MULTIPLY'; a.inputs[1].default_value = (top,) * 3; c.inputs[1].default_value = [u / v for u, v in zip(sky, card)]; L.new(t.outputs[0], a.inputs[0]); L.new(a.outputs[0], c.inputs[0]); L.new(c.outputs[0], b.inputs[0])
        else: b.inputs[0].default_value = (*sky, 1)
        seen = LIB.parent / 'baked' / (K.name + '.json')      # what the eye does with the lamps' light, as in the page: it takes away part of its color and opens or closes a little. Known once the room has been baked
        if seen.exists():
            e = json.loads(seen.read_text())['eye']; lum = 0.2126 * e[0] + 0.7152 * e[1] + 0.0722 * e[2]; g = min(1.7, max(0.85, (0.36 / (lum * 2 ** expo)) ** 0.6)); g = [g * (lum / max(v, 1e-6)) ** 0.4 for v in e]
            for x in K.col['lamps'].objects:
                if 'as_built' not in x: x['as_built'] = [*x.data.color, x.data.energy]
                c = [v * w for v, w in zip(x['as_built'], g)]; x.data.color = [v / max(c) for v in c]; x.data.energy = x['as_built'][3] * max(c)
        if sun:
            if K.suns: way = K.suns[min(len(K.suns) - 1, light == 'dusk')]
            az, el = way[0] * D2R, way[1] * D2R; sl = bpy.data.lights.new('test_sun', 'SUN'); top = max(sun); sl.energy = top * math.pi; sl.color = [v / top for v in sun]; sl.angle = 0.01; so = bpy.data.objects.new('test_sun', sl); sc.collection.objects.link(so); so.rotation_euler = Vector((math.sin(az) * math.cos(el), math.cos(az) * math.cos(el), math.sin(el))).to_track_quat('Z', 'Y').to_euler()
        c = K.cams[cam]; cd = bpy.data.cameras.new(cam); co = bpy.data.objects.new(cam, cd); sc.collection.objects.link(co); cd.lens = c['lens']; cd.clip_start = 0.02; co.location = c['at']; co.rotation_euler = (Vector(c['look']) - Vector(c['at'])).to_track_quat('-Z', 'Y').to_euler(); sc.camera = co
        vs = sc.view_settings; vs.view_transform = 'AgX'; vs.look = 'AgX - Medium High Contrast'; vs.exposure = expo; sc.render.resolution_x, sc.render.resolution_y = res; sc.render.filepath = str(out); sc.render.image_settings.file_format = 'PNG'; bpy.ops.render.render(write_still=True); bpy.data.objects.remove(co)

    def card(K, im, turn):      # what the photographed street does to a white wall that looks out of the front (its sun taken out) -> the brightness from which on it is cut, the color of the wall
        w, h = im.size; a = np.empty(w * h * 4, 'f4'); im.pixels.foreach_get(a); a = a.reshape(h, w, 4)[..., :3]; k = 8; a = a[:h // k * k, :w // k * k].reshape(h // k, k, w // k, k, 3); top = float(np.percentile(a.max(4), 99.3)); a = np.minimum(a, top).mean((1, 3)); h, w = a.shape[:2]
        v, u = (np.arange(h) + 0.5) / h * math.pi - math.pi / 2, (np.arange(w) + 0.5) / w * 2 * math.pi - math.pi; v, u = np.meshgrid(v, u, indexing='ij'); x, y = -np.cos(u) * np.cos(v), np.sin(u) * np.cos(v); t = -turn * D2R; y1 = math.sin(t) * x + math.cos(t) * y; q = np.maximum(0, -y1) * np.cos(v) * (math.pi / h) * (2 * math.pi / w) / math.pi; return top, [float(z) for z in (a * q[..., None]).sum((0, 1))]

    def front_of_test(K):      # a plain front for test pictures, where the game puts its own: the wall's thickness round the opening, frames, a door
        if not K.front or K.panes or K.kept.get('front'): return
        K.kept['front'] = 1; f = K.front; (a, b), s, e, (p, q) = f['glass'], f['sill'], f['head'], f['door']; t = f['wall']; W, D = K.paint('#b8a794', 0.8), K.paint('#1d1f21', 0.4); B = lambda *v, m=D: K.box('test_front', *v, m, col='out'); y0, y1 = -t / 2 - 0.03, -t / 2 + 0.03; w = max(K.w / 2, abs(a), abs(b)) + 0.3
        B(-w, -t, 0, a, -0.003, K.h, m=W); B(b, -t, 0, w, -0.003, K.h, m=W); B(a, -t, e, b, -0.003, K.h, m=W); B(a, -t, 0, p, -0.003, s, m=W); q < b and B(q, -t, 0, b, -0.003, s, m=W); B(a, y0, e - 0.05, b, y1, e); B(a, y0, s, p, y1, s + 0.05); q < b and B(q, y0, s, b, y1, s + 0.05); [B(x, y0, 0, x + 0.05, y1, e) for x in (a, p - 0.05, q, b - 0.05)]; n = max(1, round((p - a) / 1.6)); [B(a + (p - a) * i / n - 0.02, y0, s, a + (p - a) * i / n + 0.02, y1, e) for i in range(1, n)]; B(-w - 3, -8, -0.03, w + 3, -t, -0.012, m=K.paint('#8f8b84', 0.9))

    def count(K): return sum(len(o.data.loop_triangles) or (o.data.calc_loop_triangles() or len(o.data.loop_triangles)) for c in ('shell', 'props') for o in K.col[c].objects if o.type == 'MESH' and not o.get('shade'))
