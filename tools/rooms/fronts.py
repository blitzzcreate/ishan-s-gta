# The outside of a true copy (rooms/x_*.py): window bays, doors, letters, tiles, all that stands in the street. The page draws what is made here with the light of the street (parts 'front', 'door_l', 'door_r' of the room);
# what one sees of a window from inside belongs to the room and gets its baked light. So a bay is made in two halves that meet at the glass.
#   wall_at(K, p, q)      a place along a wall whose outer face runs from p to q (as seen from the street, left to right): a along it, b from the outer face inward, z up, like every At of parts.py
#   bay(A, ...)           one window with its bars and glass, its sill and its reveal, the casing inside. It is also one of the panes the sky and the sun come in by
#   leaves(A, ...)        a door of one or two leaves; letters(A, 'NAME', ...) a sign in a real typeface; roof(A, ...) a strip of clay tiles; props(K, ...) things of the library that stand outside
#   slat(A, ...)          a strip or a board on a wall with few points
#   picture(K, name)      a picture of our own that belongs to this one place (twin_art.py)
#   dyed(K, lib, want)    a surface of the library that has a color as one sees it in a photograph
#   understudy(K)         what stands for the room behind the glass as long as the room is not there (pack.py calls it)
#   finish(K)             at the end of build(K): puts all of it together
import bpy, json, math, os, random
from pathlib import Path
from mathutils import Vector, Matrix
import kit, parts as P
from parts import At
TAU = math.pi * 2


class Out:      # what is made inside of `with Out(K):` stands in the street
    def __init__(o, K, part='front'): o.K, o.part = K, part
    def __enter__(o): o.had = set(o.K.col['shell'].objects); return o
    def __exit__(o, *_): o.K.kept.setdefault('street', {}).setdefault(o.part, []).extend(q for q in o.K.col['shell'].objects if q not in o.had)


def wall_at(K, p, q, z=0.0): d = Vector((q[0] - p[0], q[1] - p[1])); A = At(K, p[0], p[1], 180 - math.degrees(math.atan2(d.y, d.x)), z); A.long = d.length; return A
def inner(A, T): B = A.at(0, T, 0); B.long = getattr(A, 'long', 0); return B      # the same wall as seen from the room: its a runs the other way (a room's a = minus the street's), its front looks inward


# One bay. a0, a1, z0, z1: the opening in the wall. T: how thick the wall is, set: how far behind its outer face the glass lies. cols, rows: how the window is divided: a number, or the places of the bars (parts of the width, of the height).
# mat: the frame outside, mat_in: inside; wall: what the reveal is made of outside, wall_in: inside. frame, bar, deep: how wide and deep they are. sill: (how far it stands out, how high, what of) or None; case: how wide the casing inside is, stool: how deep the board inside is
def bay(A, a0, a1, z0, z1, T=0.3, set=0.12, cols=1, rows=1, mat=None, mat_in=None, wall=None, wall_in=None, frame=0.06, bar=0.045, deep=0.05, sill=None, case=0.085, stool=0.0, glass=None, pane=True, k=None):
    K = A.K; mat_in = mat_in or mat; wall = wall or mat; wall_in = wall_in or mat_in; I = inner(A, T); g = T - set; glass = glass or K.glass('#f2f7f5', 0.0); c = lambda n: [i / n for i in range(1, n)] if isinstance(n, int) else list(n)
    def half(B, s, m, w):      # s: 1 the outer half (b from the glass outward), -1 the inner one
        x0, x1 = (a0, a1) if s > 0 else (-a1, -a0); y = set if s > 0 else g; f0, f1 = y - deep, y - 0.002      # (b of its front, b of its back)
        q = [(x0, 0, z0), (x0, y, z0), (x0, y, z1), (x0, 0, z1)]; B.quad('reveal', q, w); B.quad('reveal', [(x1, b, z) for _, b, z in q][::-1], w); B.quad('reveal', [(x0, 0, z1), (x0, y, z1), (x1, y, z1), (x1, 0, z1)], w); B.quad('reveal', [(x0, 0, z0), (x0, y, z0), (x1, y, z0), (x1, 0, z0)][::-1], w)
        for u0, v0, u1, v1 in ((x0, z0, x1, z0 + frame), (x0, z1 - frame, x1, z1), (x0, z0 + frame, x0 + frame, z1 - frame), (x1 - frame, z0 + frame, x1, z1 - frame)): B.box('frame', u0, f0, v0, u1, f1, v1, m, 0.004, 2 if v1 - v0 > u1 - u0 else 0, caps=(0, 0)) if v1 - v0 > u1 - u0 else B.prism('frame', 0, [(f0, v0), (f1, v0), (f1, v1), (f0, v1)], u0, u1, m, 0.004, 0, caps=(0, 0))
        for u in c(cols): x = x0 + (x1 - x0) * (u if s > 0 else 1 - u); B.box('bar', x - bar / 2, f0 + 0.004, z0 + frame, x + bar / 2, f1, z1 - frame, m, 0.004, caps=(0, 0))
        for v in c(rows): z = z0 + (z1 - z0) * v; B.prism('bar', 0, [(f0 + 0.006, z - bar / 2), (f1, z - bar / 2), (f1, z + bar / 2), (f0 + 0.006, z + bar / 2)], x0 + frame, x1 - frame, m, 0.004, 0, caps=(0, 0))
    with Out(K):
        half(A, 1, mat, wall); A.face('pane', a0 + frame * 0.6, z0 + frame * 0.6, a1 - frame * 0.6, z1 - frame * 0.6, set, glass)
        if sill: out, high, ms = sill; A.prism('sill', 0, [(-out, z0 - high), (-out, z0 - high * 0.35), (set - deep, z0 + 0.004), (set - deep, z0 - high)], a0 - 0.05, a1 + 0.05, ms, 0.006)
    half(I, -1, mat_in, wall_in)
    if case: I.mold('casing', [(-a0, 0, z0), (-a0, 0, z1), (-a1, 0, z1), (-a1, 0, z0)], (0, -1, 0), [[-s, t] for s, t in ((0, 0), (0, 0.016), (0.006, 0.02), (case - 0.006, 0.02), (case, 0.014), (case, 0))], mat_in, closed=not stool)
    if stool: I.box('stool', -a1 - case - 0.02, -stool, z0 - 0.034, -a0 + case + 0.02, g - deep, z0 - 0.002, mat_in, 0.005, 0); I.box('apron', -a1 - case, -0.016, z0 - 0.034 - case, -a0 + case, 0, z0 - 0.034, mat_in, 0.004, 0)
    if pane: a, b = I.xy(-a1 + 0.03, g - deep - 0.01), I.xy(-a0 - 0.03, g - deep - 0.01); q = dict(a=a, b=b, z0=round(z0 + 0.03, 3), z1=round(z1 - 0.03, 3)); k and q.update(k=k); K.kept.setdefault('panes', []).append(q)
    return I


# small lights over a big window: n0, n1, ... thin bars between the thick ones: thins(A, ...) after bay(...)
def thins(A, a0, a1, z0, z1, at, T, set, mat, mat_in=None, thin=0.024, frame=0.06):
    I = inner(A, T); g = T - set
    with Out(A.K): [A.box('muntin', a0 + (a1 - a0) * u - thin / 2, set - 0.022, z0 + frame, a0 + (a1 - a0) * u + thin / 2, set - 0.002, z1 - frame, mat, 0.003, caps=(0, 0)) for u in at]
    [I.box('muntin', -(a0 + (a1 - a0) * u) - thin / 2, g - 0.022, z0 + frame, -(a0 + (a1 - a0) * u) + thin / 2, g - 0.002, z1 - frame, mat_in or mat, 0.003, caps=(0, 0)) for u in at]


# A door of one leaf ('door') or two ('door_l', 'door_r' as seen from the street), its glass with a round top if rise: how much higher its middle is than its sides. a0, a1: from post to post, z1: its head; b: how far behind the outer face its middle lies
def leaves(A, a0, a1, z1, b, mat, mat_in, metal, two=True, stile=0.11, foot=0.30, top=0.14, rise=0.0, thick=0.046, glass=None, pull='bar', lock=0.0, panel=None, hinge='r'):      # (hinge: on which side a single leaf hangs, as seen from the street)
    K = A.K; glass = glass or K.glass('#eef4f2', 0.0); w = (a1 - a0) / (2 if two else 1); g = 0.004; m = (a0 + a1) / 2; full = (a1 - a0) / 2 - stile
    arch = lambda x: z1 - top - rise * min(1.0, abs(x - m) / full) ** 2      # the lower edge of the top rail
    for side in ((-1, 1) if two else (1,)):
        name = ('door_l' if side < 0 else 'door_r') if two else 'door'; l, r = (a0, m) if side < 0 else (m if two else a0, a1); l, r = l + g, r - g; n = 10; xs = [l + stile + (r - l - 2 * stile) * i / n for i in range(n + 1)]
        with Out(K, name):
            for B, s, mt in ((A.at(0, b - thick / 2), 1, mat), (A.at(0, b + thick / 2, 0), -1, mat_in)):      # each side of the leaf has a color of its own
                X = (lambda x: x) if s > 0 else (lambda x: -x); bx = lambda x0, z0, x1, z2, d=0.0, mm=mt, e=0.004: B.box('leaf', min(X(x0), X(x1)), d, z0, max(X(x0), X(x1)), thick / 2, z2, mm, e)
                bx(l, 0.012, l + stile, z1 - g); bx(r - stile, 0.012, r, z1 - g); bx(l + stile, 0.012, r - stile, foot)
                if panel: B.box('panel', min(X(l + stile + 0.05), X(r - stile - 0.05)), -0.006, 0.09, max(X(l + stile + 0.05), X(r - stile - 0.05)), 0.004, foot - 0.06, mt, 0.008)
                if lock: bx(l + stile, lock - 0.05, r - stile, lock + 0.05)
                V = [(X(x), 0, arch(x)) for x in xs] + [(X(x), 0, z1 - g) for x in xs]; F = [(i, i + 1, n + 2 + i, n + 1 + i) for i in range(n)]; B.mesh('leaf', V, F if s > 0 else [f[::-1] for f in F], mt, grain=0)
                V = [(X(x), d, arch(x)) for x in xs for d in (0, thick / 2)]; F = [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(n)]; B.mesh('leaf', V, F if s > 0 else [f[::-1] for f in F], mt)
                for x0, x1, z0, z2 in ((l + stile, l + stile + 0.012, foot, arch(l + stile)), (r - stile - 0.012, r - stile, foot, arch(r - stile)), (l + stile, r - stile, foot, foot + 0.012)): bx(x0, z0, x1, z2, 0.009, mt, 0.002)      # the bead that holds the glass
                left = side < 0 or not two and hinge == 'l'; h = (r - stile / 2) if left else (l + stile / 2)      # the handle by the edge that opens
                if pull == 'bar': B.pipe('pull', [(X(h), -0.052, 0.92), (X(h), -0.052, 1.38)], 0.0125, metal, 10, 1); [B.pipe('arm', [(X(h), 0, z), (X(h), -0.052, z)], 0.008, metal, 8, 1) for z in (0.98, 1.32)]
                elif pull == 'thumb': B.box('plate', X(h) - 0.03, -0.004, 0.92, X(h) + 0.03, 0, 1.26, metal, 0.0015); B.pipe('pull', [(X(h), -0.002, 0.95), (X(h), -0.05, 0.98), (X(h), -0.056, 1.07), (X(h), -0.05, 1.16), (X(h), -0.002, 1.19)], 0.010, metal, 8, 4)
                if s > 0 and side > 0: B.turn('lock', [[0.0, 0.007], [0.014, 0.006], [0.0165, 0.003], [0.0165, 0]], X(h), 0, 0.86, metal, 16, 1)
            V = [(x, b, foot) for x in xs] + [(x, b, arch(x)) for x in xs]; A.mesh('pane', V, [(i, i + 1, n + 2 + i, n + 1 + i) for i in range(n)], glass); hx = l - g if left else r + g
            for z in (0.24, z1 * 0.5, z1 - 0.24): A.turn('hinge', [[0.0, 0], [0.007, 0], [0.007, 0.1], [0.0, 0.1]], hx, b - thick / 2 - 0.004, z - 0.05, metal, 8)
        K.kept.setdefault('hinges', {})[name] = tuple(A.p(hx, b, 0))


# A surface of the library that is to look like that color from some way off: `want` is what one would pick out of a photograph taken in white light. (Its tint is multiplied with a picture that is darker than white, some of them far darker.)
# Where no tint can make it light enough, it keeps only its relief and its gloss
def dyed(K, lib, want, **over):
    import numpy as np
    from PIL import Image
    d = kit.LIB / 'mats' / lib; f = next((p for e in ('jpg', 'png', 'webp') if (p := d / ('color.' + e)).exists()), None)
    if f is None: return K.mat(lib, tint=want, **over)
    if lib not in MEANS: a = np.asarray(Image.open(f).convert('RGB').resize((64, 64), Image.BOX)).astype('f8') / 255; MEANS[lib] = np.where(a <= 0.04045, a / 12.92, ((a + 0.055) / 1.055) ** 2.4).mean((0, 1))
    t = np.array(kit.srgb(want)) / MEANS[lib]; screen = lambda x: 12.92 * x if x < 0.0031308 else 1.055 * x ** (1 / 2.4) - 0.055
    return K.mat(lib, tint=want, plain=1, **over) if t.max() > 1.12 else K.mat(lib, tint='#%02x%02x%02x' % tuple(int(255 * min(1, screen(v)) + 0.5) for v in t), **over)
MEANS = {}

def both(K, color, rough=0.5): m = K.paint(color, rough, name='both_' + color[1:]); m['room'] = json.dumps(dict(json.loads(m['room']), two=1)); return m      # a paint that is seen from both sides

FACES = {}
def face_of(name):      # a typeface of the game (src/data/rooms/font_*.bin) or a file, as Blender takes it
    if (q := bpy.data.fonts.get(FACES.get(name, ''))): return q
    f = Path(name)
    if not f.exists():
        f = kit.LIB / 'src' / 'type' / (name + '.ttf')
        if not f.exists(): from fontTools.ttLib import TTFont; f.parent.mkdir(parents=True, exist_ok=True); t = TTFont(str(Path(__file__).resolve().parents[2] / 'src/data/rooms' / ('font_%s.bin' % name))); t.flavor = None; t.save(str(f))
    q = bpy.data.fonts.load(str(f)); FACES[name] = q.name; return q


# Letters that stand on a wall: text, a, c: the middle of the line and its foot; high: of the capitals; deep: how thick; face: a name of fonts.py; k: how far apart; arc: the radius of the circle they stand on (over it), if they do; b: where their back is; side: another material for their edges. deep=0: only their faces, as they stick on glass (take a color of both(K, ...) for these: one sees them from inside too)
def letters(A, text, a, c, high, mat, face='mont_700', deep=0.03, k=0.0, arc=None, b=0.0, side=None, res=3, bevel=0.0, wide=None, fill=True):
    K = A.K; f = face_of(face); size = high / 0.7; glyphs, x = [], 0.0
    def body(s, extrude=0.0):
        cu = bpy.data.curves.new('letter', 'FONT'); cu.body = s; cu.font = f; cu.size = size; cu.extrude = extrude; cu.resolution_u = res; cu.fill_mode = 'BOTH' if fill else 'NONE'; o = bpy.data.objects.new('letter', cu); K.sc.collection.objects.link(o); dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); bpy.data.objects.remove(o); bpy.data.curves.remove(cu); return me
    def width(s): me = body(s); w = (min(v.co.x for v in me.vertices), max(v.co.x for v in me.vertices)) if len(me.vertices) else (0, size * 0.28); bpy.data.meshes.remove(me); return w
    lone = {ch: width(ch) for ch in set(text) if ch != ' '}; gap = {}
    for i, ch in enumerate(text):
        if ch == ' ': x += size * 0.30 + k * high; continue
        if i and text[i - 1] != ' ': pair = text[i - 1] + ch; gap[pair] = gap.get(pair) or width(pair)[1] - (lone[ch][1] - lone[ch][0]); x += gap[pair] - lone[text[i - 1]][1] + k * high      # (kerned as the typeface wants it)
        glyphs.append((ch, x)); x += lone[ch][1] - lone[ch][0]
    total = x; s = min(1.0, wide / total) if wide else 1.0
    for ch, x in glyphs:
        me = body(ch, deep / 2); mid = (lone[ch][0] + lone[ch][1]) / 2; V, F = [], []; at = (x + (lone[ch][1] - lone[ch][0]) / 2 - total / 2) * s
        t = -at / arc if arc else 0; ox, oz = (arc * math.sin(-t), arc * math.cos(t) - arc) if arc else (at, 0); cs, sn = math.cos(t), math.sin(t)
        for v in me.vertices: u, w = (v.co.x - mid) * s, v.co.y * s; V.append((a + ox + u * cs - w * sn, b - deep / 2 - v.co.z, c + oz + u * sn + w * cs))
        keep = [p for p in me.polygons if deep or p.normal.z > 0.5]; F = [tuple(p.vertices) for p in keep]; front = [abs(p.normal.z) > 0.5 for p in keep]; bpy.data.meshes.remove(me); q = A.mesh('letter', V, F, [mat, side or mat])
        for p, fr in zip(q.data.polygons, front): p.material_index = 0 if fr else 1
    return total * s


# A strip of clay barrel tiles that leans back: from the foot (b0, z0) to the top (b1, z1) of the slope, a0 to a1. mats: a few colors of clay; step: how far apart the rows of barrels are; skew: (left, right) how far the ends run in where the strip turns a corner (tangent of half the angle)
def roof(A, a0, a1, b0, z0, b1, z1, mats, step=0.225, rows=4, r=0.078, rnd=None, skew=(0, 0)):
    rnd = rnd or random.Random(4); n = max(2, round((a1 - a0) / step)); w = (a1 - a0) / n; L = math.hypot(b1 - b0, z1 - z0); ub, uz = (b1 - b0) / L, (z1 - z0) / L; nb, nz = -uz, ub; parts_ = {i: ([], []) for i in range(len(mats))}
    def tile(x, s0, s1, rad, up, lift, m, seg, thick=0, dx=0.0):      # a half round tile along the slope: up 1: a cap (round side out), -1: a pan (hollow side out)
        V, F = parts_[m]; k = len(V); at = lambda s, u, d: (min(max(x + u + dx, a0 + skew[0] * s * abs(ub)), a1 - skew[1] * s * abs(ub)), b0 + ub * s + nb * d, z0 + uz * s + nz * d)
        for s, rr, h in ((s0, rad * 1.06, lift), (s1, rad * 0.9, lift - 0.012)): V.extend(at(s, -math.cos(math.pi * j / seg) * rr, math.sin(math.pi * j / seg) * rr * up * (1 if up > 0 else 0.55) + h) for j in range(seg + 1))
        F.extend((k + j, k + j + 1, k + seg + 2 + j, k + seg + 1 + j) if up > 0 else (k + j + 1, k + j, k + seg + 1 + j, k + seg + 2 + j) for j in range(seg))
        if thick: q = len(V); V.extend(at(s0, -math.cos(math.pi * j / seg) * rad * 0.86, math.sin(math.pi * j / seg) * rad * 0.86 + lift) for j in range(seg + 1)); F.extend((k + j + 1, k + j, q + j, q + j + 1) for j in range(seg))      # its thickness at the lower end
    h = L / rows
    for i in range(n + 1):
        x = a0 + w * i
        for j in range(rows):
            s0, s1 = h * j - (0.05 if j == 0 else 0.03) + rnd.uniform(-0.012, 0.012), h * (j + 1) + 0.03; pick = lambda: rnd.choices(range(len(mats)), [5, 4, 3, 2, 1.4, 1][:len(mats)])[0]
            if i < n: tile(x + w / 2, s0 + 0.02, s1, w * 0.5, -1, 0.024, pick(), 2)
            tile(x, s0, s1, r, 1, 0.022, pick(), 4, j == 0, rnd.uniform(-0.004, 0.004))
    for i, (V, F) in parts_.items():
        if F: A.mesh('tiles', V, F, mats[i], smooth=True, sharp=62)


def slat(A, name, a0, c0, a1, c1, out, mat, e=0.0015, b=0.0, grain=0):      # a flat strip or board on a wall: its face and four narrow sides, nothing of its back. out: how far it stands out
    V = [(a0, b, c0), (a1, b, c0), (a1, b, c1), (a0, b, c1), (a0 + e, b - out, c0 + e), (a1 - e, b - out, c0 + e), (a1 - e, b - out, c1 - e), (a0 + e, b - out, c1 - e)]; return A.mesh(name, V, [(4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], mat, grain=grain)


# A picture of the room's own as a material, laid out by the corners given (0..1): one of twin_art.py, or im, a PIL image the script has just drawn. It lies in $ROOMLIB/props/twins/<name>/. cut: where it is clear, nothing is; fine: how many dots of it the page gets, and how good
def picture(K, name, im=None, rough=0.6, cut=False, glow=0, fine=None):
    d = kit.LIB / 'props' / 'twins' / name; f = d / 'pic_color.png'
    if im is not None: d.mkdir(parents=True, exist_ok=True); im.save(f)
    if fine: (d / 'meta.json').write_text(json.dumps(dict(pics=dict(color=list(fine)))))
    m = bpy.data.materials.new(name); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; b = N['Principled BSDF']; t = N.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(str(f), check_existing=False); u = N.new('ShaderNodeUVMap'); u.uv_map = 'uv'; L.new(u.outputs[0], t.inputs[0]); L.new(t.outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = rough
    if cut: L.new(t.outputs['Alpha'], b.inputs['Alpha'])
    if glow: L.new(t.outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = glow
    m['room'] = json.dumps(dict(own='pic', home='twins/' + name, rough=rough, size=1, **(dict(alpha=1) if cut else {}), **(dict(glow=glow) if glow else {}))); return m


def props(K, *L):      # things of the library that stand in the street: (name, x, y, heading, z, size, tint)
    for n, x, y, h, *m in L: K.put(n, x, y, m[0] if m else 0.0, h=h, s=m[1] if len(m) > 1 else 1.0, solid=len(m) < 4 or m[3], part='front', **(dict(tint=m[2]) if len(m) > 2 and m[2] else {}))


# What one sees of the room through its windows from across the street, where the room itself is not there yet: its walls, floor and counter in plain colors, as bright as its lamps make them, and a spark for every lamp. It goes into the
# front's pack as the part 'back' (pack.py), and is put away when the room comes. cell: how far apart (m) the points are that have a brightness of their own; bright: what a white wall gives off, on the average
def understudy(K, least=0.14, cell=1.5, bright=0.17):
    import numpy as np
    from PIL import Image
    means, V, F, C, B = {}, [], [], [], []; lin = lambda c: c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    def color(m):
        q = json.loads(m['room']) if m and 'room' in m else {}
        if 'glass' in q or 'flame' in q: return None
        if 'glow' in q and 'color' in q: return ('glow', q['color'], min(4.0, q['glow']))
        t = kit.srgb(q.get('tint') or q.get('color') or '#8a857c') if 'pic' not in q else (0.10, 0.11, 0.13); d = kit.LIB / 'mats' / q['lib'] if 'lib' in q else kit.LIB / 'props' / str(q.get('home')) if 'own' in q and q.get('home') else None
        if d and not q.get('plain'):
            if d not in means: p = next((p for e in ('jpg', 'png', 'webp') for p in d.glob('*color.' + e)), None); means[d] = tuple(lin(v / 255) for v in Image.open(p).convert('RGB').resize((1, 1), Image.BOX).getpixel((0, 0))) if p else (0.5, 0.5, 0.5)
            t = tuple(a * b for a, b in zip(t, means[d]))
        return tuple(t)
    def add(P, c):      # a side of a thing, cut into cells if it is wide
        n = len(P); w, h = (P[1] - P[0]).length, (P[-1] - P[0]).length; i, j = (max(1, round(w / cell)), max(1, round(h / cell))) if n == 4 else (1, 1)
        if i == j == 1: k = len(V); V.extend(P); F.append(tuple(range(k, k + n))); C.append(c); return
        g = lambda u, v: P[0].lerp(P[1], u).lerp(P[3].lerp(P[2], u), v); k = len(V); V.extend(g(a / i, b / j) for b in range(j + 1) for a in range(i + 1)); [(F.append((k + b * (i + 1) + a, k + b * (i + 1) + a + 1, k + (b + 1) * (i + 1) + a + 1, k + (b + 1) * (i + 1) + a)), C.append(c)) for b in range(j) for a in range(i)]
    ground = None
    for o in K.col['shell'].objects:
        if o.type != 'MESH' or o.get('part'): continue
        mats = [color(m) for m in o.data.materials] or [None]; M = o.matrix_world
        if o.name.startswith('floor'): ground = ground or mats[0]; continue
        for p in o.data.polygons:
            c = mats[min(p.material_index, len(mats) - 1)]
            if c and p.area >= least and len(p.vertices) <= 8: add([M @ o.data.vertices[i].co for i in p.vertices], c)
    O = K.outline or [[-K.w / 2, 0], [K.w / 2, 0], [K.w / 2, K.d], [-K.w / 2, K.d]]; x0, x1, y0, y1 = min(p[0] for p in O), max(p[0] for p in O), min(p[1] for p in O), max(p[1] for p in O); within = lambda x, y: sum((a[1] > y) != (b[1] > y) and x < (b[0] - a[0]) * (y - a[1]) / ((b[1] - a[1]) or 1e-9) + a[0] for a, b in zip(O, O[1:] + O[:1])) % 2; n, m = max(1, round((x1 - x0) / cell)), max(1, round((y1 - y0) / cell)); dx, dy = (x1 - x0) / n, (y1 - y0) / m
    for i in range(n):
        for j in range(m):
            x, y = x0 + dx * i, y0 + dy * j
            if within(x + dx / 2, y + dy / 2): add([Vector((x, y, 0.004)), Vector((x + dx, y, 0.004)), Vector((x + dx, y + dy, 0.004)), Vector((x, y + dy, 0.004))], ground or (0.2, 0.17, 0.14))
    [add([Vector((k['x'] + a, k['y'] + b, k['z'])) for a, b in ((-w, -d), (w, -d), (w, d), (-w, d))], (0.16, 0.10, 0.06)) for k in K.marks if k['kind'] == 'table' for w, d in ((k.get('w', 0.7) / 2, k.get('d', 0.7) / 2),)]
    # how bright each point is: the lamps without shadows, and a little of all of it from everywhere
    P = np.array([tuple(v) for v in V]); N = np.zeros((len(V), 3))
    for f in F: a, b, c = [V[i] for i in f[:3]]; q = (b - a).cross(c - a).normalized(); N[list(f)] = tuple(q)
    L = np.zeros((len(V), 3))
    for l in K.lamps: e = np.array(l['at']) - P; d2 = np.maximum((e * e).sum(1), 0.12); u = e / np.sqrt(d2)[:, None]; w = np.maximum((N * u).sum(1), 0) * (np.clip(u[:, 2], 0, 1) * 2.5 if l['kind'] != 'bulb' and not l.get('aim') else 1.0); L += (w / d2 * l['lm'])[:, None] * np.array(kit.kelvin(l['k']))
    L += L.mean(0) * 0.45; g = L.max(1); g = g / g.mean() * bright; hue = L.mean(0) / L.mean(0).max(); top = 0.75; K.kept['understudy'] = 1; A = At(K); by = {}
    for f, c in zip(F, C): by.setdefault(c if c[0] == 'glow' else tuple(round(round(v * w, 3) * 40) / 40 if v * w > 0.06 else round(v * w, 2) for v, w in zip(c, hue)), []).append(f)
    out = []; screen = lambda x: 12.92 * x if x < 0.0031308 else 1.055 * max(x, 0) ** (1 / 2.4) - 0.055
    for c, fs in by.items():
        ids = sorted({i for f in fs for i in f}); at = {i: k for k, i in enumerate(ids)}
        if c[0] == 'glow': mt, tone = K.glow(c[1], round(c[2] * 0.6, 2)), None
        else: t = max(max(c), 0.004); mt = K.glow('#%02x%02x%02x' % tuple(int(255 * min(1, screen(v / t)) + 0.5) for v in c), round(top * t, 3)); tone = [float(min(1.0, g[i] / top)) for i in ids]
        o = A.mesh('back', [V[i] for i in ids], [tuple(at[i] for i in f) for f in fs], mt)
        if tone: val = {tuple(round(q, 4) for q in v.co): t for v, t in zip(o.data.vertices, tone)}; K.tone(o, lambda x, y, z: val.get((round(x, 4), round(y, 4), round(z, 4)), 0.3))
        out.append(o)
    S_ = {}
    for l in K.lamps:
        if l['kind'] == 'panel': continue
        x, y, z = l['at']; r = 0.055 if l['kind'] == 'bulb' else 0.03; q = S_.setdefault(round(l['k'] / 300), ([], [])); k = len(q[0]); q[0].extend([(x - r, y, z), (x, y, z - r), (x + r, y, z), (x, y, z + r), (x, y - r, z), (x, y + r, z)]); q[1].extend([(k, k + 1, k + 2, k + 3), (k + 3, k + 2, k + 1, k), (k + 4, k + 1, k + 5, k + 3), (k + 3, k + 5, k + 1, k + 4)])
    for w, (v, f) in S_.items(): c = kit.kelvin(w * 300); out.append(A.mesh('back', v, f, K.glow('#%02x%02x%02x' % tuple(int(255 * screen(q) + 0.5) for q in c), 5.0)))
    for o in out: o['part'] = 'back'
    return out


def finish(K, extra=()):      # everything of the street as one mesh for each part, the doors on their hinges; the panes
    for part, L in K.kept.get('street', {}).items():
        L = [o for o in L if o.name in bpy.data.objects]
        if not L: continue
        me = K.join(L, part); o = bpy.data.objects.new(part, me); K.col['shell'].objects.link(o); o['part'] = part; h = K.kept.get('hinges', {}).get(part)
        if h: me.transform(Matrix.Translation(-Vector(h))); o.location = h
    if K.kept.get('panes') and not K.panes: K.panes = K.kept['panes'] + list(extra)
    K.kept['front'] = 1      # (no other front for test pictures)
