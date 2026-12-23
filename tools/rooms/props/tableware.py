# tableware.py [name ...]: what stands and lies on tables, modelled here: cutlery, napkins, salt and pepper, sauces, menus, candles, vases, trays
from plib import *
from lamps import brass, black, rot
from fittings import text, plate
from PIL import Image, ImageDraw, ImageFont
F = '/usr/share/fonts/truetype/liberation/'; font = lambda z, f='LiberationSerif-Regular.ttf': ImageFont.truetype(F + f, z)
def silver(p): return p.paint('#cfcfca', 0.16, 1.0)
lerp = lambda pts, y: float(np.interp(y, [a for a, _ in pts], [b for _, b in pts]))


# ------------------------------------------------------------------------- cutlery: a strip along y, its width, height and thickness given by a few points; the tip toward +y
def strip(p, ys, half, zc, thick, m, cols=(-1, -0.5, 0, 0.5, 1), dish=lambda s, y: 0.0, open_=lambda i, y: False, mid=lambda y: 0.0):
    V, Fc = [], []; nc = len(cols)
    for y in ys:
        w, z, t = half(y), zc(y), thick(y)
        for s in cols: x = mid(y) + s * w; e = 1 - 0.75 * abs(s) ** 6; d = dish(s, y); V += [(x, y, z + d + t * e / 2), (x, y, z + d - t * e / 2)]
    at = lambda j, i, k: (j * nc + i) * 2 + k; n = len(ys)
    ok = lambda j, i: 0 <= j < n - 1 and 0 <= i < nc - 1 and not open_(i, (ys[j] + ys[j + 1]) / 2)
    for j in range(n - 1):
        for i in range(nc - 1):
            if not ok(j, i): continue
            Fc += [(at(j, i, 0), at(j, i + 1, 0), at(j + 1, i + 1, 0), at(j + 1, i, 0)), (at(j, i, 1), at(j + 1, i, 1), at(j + 1, i + 1, 1), at(j, i + 1, 1))]
            for (a, b), nb in ((((j, i), (j, i + 1)), (j - 1, i)), (((j, i + 1), (j + 1, i + 1)), (j, i + 1)), (((j + 1, i + 1), (j + 1, i)), (j + 1, i)), (((j + 1, i), (j, i)), (j, i - 1))):
                if not ok(*nb): Fc.append((at(*a, 0), at(*a, 1), at(*b, 1), at(*b, 0)))
    o = p.add('strip', V, Fc, m, uv=False); me = o.data; bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS'); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); p.smooth(o, 60); return p.grain(o, 'y')

HANDLE = [(-0.095, 0.0070), (-0.092, 0.0088), (-0.084, 0.0096), (-0.060, 0.0080), (-0.020, 0.0056), (0.015, 0.0040), (0.040, 0.0034)]
def fork_(p, k=1.0):
    m = silver(p); y0 = 0.068; cols = (-1, -0.70, -0.43, -0.13, 0.13, 0.43, 0.70, 1); half = lambda y: lerp(HANDLE + [(0.047, 0.0042), (0.056, 0.0105), (0.064, 0.0126), (0.085, 0.0124), (0.105, 0.0118), (0.110, 0.0112)], y); z = lambda y: lerp([(-0.095, 0.0018), (-0.06, 0.0045), (-0.02, 0.0105), (0.015, 0.0150), (0.040, 0.0140), (0.060, 0.0070), (0.075, 0.0042), (0.090, 0.0058), (0.110, 0.0125)], y); t = lambda y: lerp([(-0.095, 0.0022), (-0.02, 0.0030), (0.03, 0.0034), (0.06, 0.0024), (0.10, 0.0018), (0.110, 0.0010)], y)
    ys = [-0.095, -0.092, -0.084, -0.060, -0.030, 0.0, 0.025, 0.040, 0.047, 0.052, 0.058, 0.064, y0, 0.082, 0.096, 0.107, 0.110]; o = strip(p, ys, half, z, t, m, cols, dish=lambda s, y: 0.0016 * (s * s) if 0.05 < y else 0, open_=lambda i, y: y > y0 and i % 2 == 1); return p.move(o, s=k) if k != 1 else o
def spoon_(p, k=1.0):
    m = silver(p); c, a, b = 0.077, 0.033, 0.0205; bowl = lambda y: b * math.sqrt(max(0, 1 - ((y - c) / a) ** 2)) * (1 + 0.10 * (y - c) / -a); half = lambda y: max(lerp(HANDLE + [(0.047, 0.0040), (0.052, 0.0), (0.12, 0)], y), bowl(y) if y > 0.0441 else 0, 0.0012); z = lambda y: lerp([(-0.095, 0.0018), (-0.06, 0.0045), (-0.02, 0.0105), (0.015, 0.0155), (0.040, 0.0135), (0.050, 0.0098), (0.077, 0.0088), (0.110, 0.0110)], y); t = lambda y: lerp([(-0.095, 0.0022), (-0.02, 0.0030), (0.03, 0.0034), (0.06, 0.0016), (0.110, 0.0013)], y)
    ys = [-0.095, -0.092, -0.084, -0.060, -0.030, 0.0, 0.025, 0.040, 0.0450, 0.048, 0.054, 0.062, 0.070, 0.079, 0.088, 0.096, 0.102, 0.1065, 0.1092, 0.1099]; o = strip(p, ys, half, z, t, m, (-1, -0.82, -0.5, 0, 0.5, 0.82, 1), dish=lambda s, y: -0.0072 * max(0, 1 - s * s) * max(0, 1 - ((y - c) / a) ** 2) ** 0.7 if y > 0.0441 else 0); return p.move(o, s=k) if k != 1 else o
def knife_(p, steak=False):
    m = silver(p); h = p.mat('wood_walnut', slot='wood') if steak else m; o = strip(p, [-0.105, -0.103, -0.097, -0.080, -0.050, -0.020, 0.004, 0.010], lambda y: lerp([(-0.105, 0.0062), (-0.103, 0.0082), (-0.097, 0.0092), (-0.06, 0.0084), (-0.02, 0.0070), (0.010, 0.0058)], y), lambda y: 0.0040, lambda y: lerp([(-0.105, 0.0040), (-0.097, 0.0066), (-0.05, 0.0072), (0.004, 0.0060), (0.010, 0.0044)], y), h, (-1, -0.55, 0, 0.55, 1)); p.subdiv(o, 1); p.grain(o, 'y')
    L, R = [(0.010, -0.0052), (0.018, -0.0060), (0.030, -0.0092), (0.060, -0.0100), (0.095, -0.0088), (0.112, -0.0040), (0.120, 0.0040)], [(0.010, 0.0052), (0.030, 0.0066), (0.070, 0.0074), (0.100, 0.0072), (0.115, 0.0062), (0.120, 0.0046)]
    if steak: L = [(0.010, -0.0052), (0.018, -0.0058), (0.028, -0.0086), (0.060, -0.0078), (0.095, -0.0034), (0.114, 0.0030), (0.120, 0.0064)]; R = [(0.010, 0.0052), (0.030, 0.0068), (0.070, 0.0080), (0.105, 0.0080), (0.120, 0.0068)]
    ys = [0.008, 0.014, 0.020, 0.030, 0.045, 0.062, 0.080, 0.095, 0.105, 0.112, 0.117, 0.1198]; b = strip(p, ys, lambda y: (lerp(R, y) - lerp(L, y)) / 2, lambda y: 0.0040, lambda y: lerp([(0.008, 0.0034), (0.02, 0.0024), (0.10, 0.0015), (0.12, 0.0010)], y), m, (-1, -0.45, 0.3, 1), mid=lambda y: (lerp(R, y) + lerp(L, y)) / 2)
    if not steak: p.lathe  # one piece of steel
    return [o, b]
def fork(n): p = P(n); fork_(p); p.save('fork, held at the origin, tip toward +y', solid=None, at='table')
def spoon(n): p = P(n); spoon_(p); p.save('spoon, held at the origin, tip toward +y', solid=None, at='table')
def teaspoon(n): p = P(n); spoon_(p, 0.70); p.save('teaspoon, held at the origin, tip toward +y', solid=None, at='table')
def knife(n): p = P(n); knife_(p); p.save('table knife, held at the origin, tip toward +y', solid=None, at='table')
def knife_steak(n): p = P(n); knife_(p, True); p.save('steak knife with a wooden handle, held at the origin, tip toward +y', solid=None, at='table')
def flat(n, f, what, tris=390):
    p = P(n); f(p); o = p.join(); b = [v.co for v in o.data.vertices]; lo, hi = min(v.y for v in b), max(v.y for v in b); p.move(o, y=-(lo + hi) / 2, z=-min(v.z for v in b)); p.thin(o, tris); p.save(what + ' to lay down, origin in the middle, tip toward +y', solid=None, at='table')
def tw_fork(n): flat(n, fork_, 'fork')
def tw_spoon(n): flat(n, spoon_, 'spoon')
def tw_knife(n): flat(n, knife_, 'knife')
def tw_knife_steak(n): flat(n, lambda p: knife_(p, True), 'steak knife')
def tw_teaspoon(n): flat(n, lambda p: spoon_(p, 0.70), 'teaspoon', 300)

def stick(p, m, y0=-0.12, y1=0.12, x=0, z=0, lift=0.0): return p.bar('st', [(x, y0, z + 0.0038 + lift), (x, 0, z + 0.0035 + lift * 0.6), (x, y1, z + 0.0026 + lift * 0.1)], [[0.0074, 0.0074], [0.0062, 0.0062], [0.0042, 0.0042]], m, up=(0, 0, 1), n=8, res=1, round_=0.35)
def chopstick(n): p = P(n); stick(p, p.mat('wood_walnut', tint='#8a5a45', rough=0.6, slot='wood'), -0.13, 0.11); p.save('one chopstick, held at the origin, tip toward +y', solid=None, at='table')
def tw_chopsticks(n):
    p = P(n); m = p.mat('wood_walnut', tint='#8a5a45', rough=0.6, slot='wood'); a, b = stick(p, m, x=-0.0055), stick(p, m, x=0.0055); p.move(a, rz=1.4); p.move(b, rz=-0.6); [p.move(o, rx=2.4, z=0.0068) for o in (a, b)]; p.bar('rest', [(-0.021, 0.082, 0.0055), (0, 0.082, 0.0042), (0.021, 0.082, 0.0055)], [[0.013, 0.011], [0.013, 0.0085], [0.013, 0.011]], p.paint('#dfe3df', 0.15, coat=0.4), up=(0, 0, 1), n=10, res=3, round_=0.6); p.save('a pair of chopsticks on its rest, tips toward +y', solid=None, at='table')

# ------------------------------------------------------------------------- cloth and paper
def napkin(n):      # folded in three and once across: a ribbon through its layers, pressed flat
    p = P(n); m = p.mat('linen', tint='#f4f1ea', slot='cloth'); w, d, t = 0.105, 0.215, 0.0026; path = []; layers = 5; r = p.rnd
    for k in range(layers):
        z = 0.0012 + k * t; s = 1 if k % 2 == 0 else -1; e = w / 2 - 0.0012 * (k % 3); path += [(-s * e, z), (-s * e * 0.4, z + 0.0002), (s * e * 0.4, z + 0.0002), (s * e, z)]
        if k < layers - 1: path.append((s * (e + t * 0.62), z + t / 2))
    V, Fc = [], []; ny = 9
    for j in range(ny):
        y = (j / (ny - 1) - 0.5) * d; sag = 0.0012 * math.sin(j * 1.1) + 0.0010 * r.uniform(-1, 1)
        for i, (x, z) in enumerate(path): k = z / (layers * t); V.append((x + 0.0014 * math.sin(j * 0.9 + z * 700) * k, y * (1 - 0.012 * k), z + sag * k + 0.0016 * k * (1 - (2 * y / d) ** 2)))
    m_ = len(path)
    for j in range(ny - 1):
        for i in range(m_ - 1): Fc.append((j * m_ + i, j * m_ + i + 1, (j + 1) * m_ + i + 1, (j + 1) * m_ + i))
    o = p.add('nap', V, Fc, m, uv=False); q = o.modifiers.new('s', 'SOLIDIFY'); q.thickness = 0.0011; q.offset = 0; p.apply(o); p.smooth(o, 55); p.grain(o, 'y'); p.save('folded cloth napkin', solid=None, at='table')
def napkins(n):
    p = P(n); r = p.rnd; m = p.paint('#f2efe8', 0.9)
    for i in range(11): o = p.slab('s', 0.165, 0.165, 0.0043, m, r=0.004, n=2, bevel=0.0016, seg=1, at=(r.uniform(-1, 1) * 0.0012, r.uniform(-1, 1) * 0.0012, i * 0.0044)); p.move(o, rz=r.uniform(-1.2, 1.2))
    p.save('stack of paper napkins', solid=None, at='table')
def napkin_holder(n):
    p = P(n); w, k = p.mat('wood_oak', tint='#80593c', slot='wood'), p.paint('#f2efe8', 0.9); p.slab('b', 0.17, 0.085, 0.012, w, r=0.006, n=3, along='x')
    for s in (-1, 1): o = p.slab('s', 0.15, 0.085, 0.010, w, r=0.018, n=5, along='x'); p.move(o, rx=90); p.move(o, y=s * 0.032 + 0.005, z=0.012 + 0.0425)
    r = p.rnd
    for i in range(12): o = p.slab('n', 0.158, 0.105, 0.0026, k, r=0.004, n=2, bevel=0.001, seg=1); p.move(o, rx=90 + r.uniform(-2.5, 2.5)); p.move(o, y=-0.0205 + i * 0.0038, z=0.012 + 0.0535 + r.uniform(0, 0.004), x=r.uniform(-0.002, 0.002))
    p.save('paper napkins in a wooden holder', solid=None, at='table')
def napkin_dispenser(n):
    p = P(n); s = p.mat('steel_brushed', slot='metal'); p.slab('b', 0.115, 0.10, 0.185, s, r=0.012, n=4, bevel=0.004, along='z', at=(0, 0, 0.004)); p.box('f', -0.05, -0.045, 0, 0.05, 0.045, 0.004, p.paint('#151515', 0.7))
    for y in (-1, 1): plate(p, 0.078, 0.140, 0.0008, p.paint('#0b0b0b', 0.7), r=0.010, bevel=0, y=-0.0500 if y < 0 else 0.0508, z=0.098); [p.slab('n', 0.072, 0.0016, 0.128, p.paint('#f2efe8', 0.9), at=(0, y * (0.0512 + 0.0012 * i), 0.034), along='z', bevel=0) for i in range(2)]
    p.save('steel napkin dispenser', solid=None, at='table')

# ------------------------------------------------------------------------- salt, sugar, sauces
def salt_pepper(n):
    p = P(n); prof = [[0, 0], [0.026, 0], [0.028, 0.003], [0.028, 0.012], [0.024, 0.020], [0.0185, 0.040], [0.0175, 0.060], [0.021, 0.085], [0.0245, 0.100], [0.0245, 0.106], [0.021, 0.109], [0.0205, 0.112], [0.025, 0.117], [0.0265, 0.128], [0.023, 0.141], [0.012, 0.149], [0, 0.151]]
    for x, t in ((-0.032, '#d8b88c'), (0.032, '#4a3022')): o = p.lathe('m', prof, p.mat('wood_oak', tint=t, rough=0.8), at=(x, 0.0, 0), n=28); p.grain(o, 'z'); p.lathe('k', [[0, 0.150], [0.004, 0.150], [0.007, 0.155], [0.007, 0.160], [0.004, 0.165], [0, 0.166]], p.mat('steel_brushed'), at=(x, 0, 0), n=14)
    p.save('salt and pepper mills', solid=None, at='table')
def salt_pepper_glass(n):
    p = P(n); s = p.paint('#c9c9c6', 0.2, 1.0)
    for x, c in ((-0.024, '#f1efea'), (0.024, '#3c332c')):
        p.lathe('g', [[0, 0], [0.018, 0], [0.020, 0.002], [0.0205, 0.012], [0.0185, 0.045], [0.0175, 0.062], [0.0165, 0.064]], p.glass(), at=(x, 0, 0), n=10, angle=30); p.lathe('f', [[0, 0.004], [0.0165, 0.004], [0.0165, 0.010], [0.0158, 0.040], [0, 0.041]], p.paint(c, 0.95), at=(x, 0, 0), n=10); p.lathe('c', [[0.0178, 0.062], [0.0182, 0.064], [0.0182, 0.072], [0.0165, 0.078], [0.010, 0.0835], [0, 0.085]], s, at=(x, 0, 0), n=24); [p.disk('h', 0.0008, 0.0002, p.paint('#1a1a1a', 0.8), n=5, bevel=0, at=(x + 0.005 * math.cos(a), 0.005 * math.sin(a), 0.0841)) for a in (0.2, 1.4, 2.7, 3.9, 5.2)]
    p.save('glass salt and pepper with steel tops', solid=None, at='table')
def sugar_caddy(n):
    p = P(n); m, r = p.paint('#26282b', 0.35, slot='metal'), p.rnd; w, d, h, t = 0.105, 0.062, 0.050, 0.003
    for q in ((-w / 2, -d / 2, 0, w / 2, -d / 2 + t, h), (-w / 2, d / 2 - t, 0, w / 2, d / 2, h), (-w / 2, -d / 2 + t, 0, -w / 2 + t, d / 2 - t, h), (w / 2 - t, -d / 2 + t, 0, w / 2, d / 2 - t, h), (-w / 2, -d / 2, 0, w / 2, d / 2, t)): p.box('b', *q, m, 0.0012, 1)
    cols = ['#f2efe6', '#b98d5a', '#f2efe6', '#e8c55a', '#d98a93', '#8fb6cf']
    for i in range(18): c = cols[(i // 3) % 6]; o = p.box('pk', -0.0011, -0.0245, 0, 0.0011, 0.0245, 0.062, p.paint(c, 0.75), 0.0008, 1); p.move(o, ry=r.uniform(-6, 6), rx=r.uniform(-2.5, 2.5)); p.move(o, x=-w / 2 + 0.0085 + i * 0.0052, z=0.004 + r.uniform(0, 0.003))
    p.save('sugar packets in a holder', solid=None, at='table')
def squeeze(p, x, c, h=0.165, r=0.0285, full=None):
    m = p.paint(c, 0.38); p.lathe('b', [[0, 0], [r - 0.004, 0], [r, 0.004], [r, h * 0.66], [r * 0.97, h * 0.72], [r * 0.80, h * 0.76], [r * 0.74, h * 0.77]], m, at=(x, 0, 0), n=30); p.lathe('c', [[r * 0.80, h * 0.755], [r * 0.82, h * 0.765], [r * 0.82, h * 0.835], [r * 0.6, h * 0.87], [0.0085, h * 0.92], [0.0055, h * 1.10], [0.0030, h * 1.22], [0, h * 1.222]], m, at=(x, 0, 0), n=24)
def squeeze_bottles(n): p = P(n); squeeze(p, -0.034, '#b8231a'); squeeze(p, 0.034, '#dda317'); p.save('red and yellow squeeze bottles', solid=None, at='table')
def squeeze_row(n): p = P(n); [squeeze(p, (i - 2.5) * 0.068, c, 0.19, 0.031) for i, c in enumerate(('#e9e4d4', '#c9c0a4', '#5d3a22', '#e6dcc0', '#3a2417', '#b8492a'))]; p.save('six kitchen squeeze bottles', solid=None, at='table')
def sauce_bottles(n):
    p = P(n); w = p.mat('wood_walnut', slot='wood'); p.slab('tr', 0.20, 0.085, 0.012, w, r=0.010, n=4, along='x'); g = p.glass()
    for x, c, cap in ((-0.060, '#1b0d07', '#8f1f18'), (0.0, '#c9a35a', '#1a1a1a')): p.lathe('g', [[0, 0.012], [0.022, 0.012], [0.024, 0.015], [0.024, 0.075], [0.020, 0.088], [0.011, 0.098], [0.010, 0.106]], g, at=(x, 0, 0), n=24); p.lathe('l', [[0, 0.0145], [0.0215, 0.0145], [0.0222, 0.018], [0.0222, 0.066], [0, 0.066]], p.paint(c, 0.06), at=(x, 0, 0), n=20); p.lathe('c', [[0.0125, 0.102], [0.0130, 0.104], [0.0130, 0.120], [0.0100, 0.124], [0.004, 0.126], [0.0035, 0.133], [0, 0.134]], p.paint(cap, 0.35), at=(x, 0, 0), n=20)
    p.lathe('j', [[0, 0.012], [0.024, 0.012], [0.027, 0.016], [0.028, 0.038], [0.025, 0.050], [0.024, 0.052], [0.022, 0.050], [0.022, 0.044], [0, 0.044]], p.paint('#2b2c2e', 0.25), at=(0.060, 0, 0), n=26); p.lathe('ch', [[0.0225, 0.0445], [0, 0.045]], p.paint('#8c1d10', 0.35), at=(0.060, 0, 0), n=18); p.bar('sp', [(0.060, 0.006, 0.043), (0.072, 0.02, 0.062), (0.088, 0.036, 0.074)], [[0.006, 0.002], [0.004, 0.002], [0.007, 0.002]], silver(p), up=(0, 0, 1), n=6); p.save('soy, vinegar and chili on a small tray', solid=None, at='table')
def oil_bottle(n):
    p = P(n); g = p.glass('#eef2e2')
    for x, c, z in ((-0.034, '#b59a22', 0.135), (0.034, '#33120c', 0.120)): p.lathe('g', [[0, 0], [0.027, 0], [0.029, 0.003], [0.029, 0.150], [0.026, 0.168], [0.014, 0.188], [0.0125, 0.222], [0.0145, 0.224], [0.0145, 0.230]], g, at=(x, 0, 0), n=28); p.lathe('l', [[0, 0.004], [0.0262, 0.004], [0.0268, 0.006], [0.0268, z], [0, z]], p.paint(c, 0.05), at=(x, 0, 0), n=22); p.lathe('ck', [[0.012, 0.226], [0.013, 0.236], [0.006, 0.240], [0, 0.240]], p.paint('#1a1a1a', 0.5), at=(x, 0, 0), n=14); p.pipe('sp', [(x, 0, 0.238), (x, -0.004, 0.252), (x, -0.018, 0.268)], 0.0032, p.paint('#c9c9c6', 0.2, 1.0), 8)
    p.save('olive oil and vinegar with pourers', solid=None, at='table')
def sauce_hot(n):
    p = P(n); p.lathe('g', [[0, 0], [0.018, 0], [0.0195, 0.002], [0.0195, 0.078], [0.017, 0.090], [0.0095, 0.102], [0.0085, 0.118]], p.paint('#a5240f', 0.06), n=24); p.lathe('c', [[0.0100, 0.114], [0.0104, 0.116], [0.0104, 0.134], [0.0085, 0.137], [0, 0.1375]], p.paint('#1c3a24', 0.4), n=18); p.lathe('lb', [[0.0198, 0.020], [0.0198, 0.070]], p.paint('#efe7d2', 0.7), n=24); p.lathe('lr', [[0.02, 0.058], [0.02, 0.064]], p.paint('#9c2415', 0.6), n=24); p.save('small hot sauce bottle, blank label', solid=None, at='table')
def chopstick_jar(n):
    p = P(n); r = p.rnd; p.lathe('j', [[0, 0], [0.040, 0], [0.043, 0.003], [0.044, 0.110], [0.043, 0.114], [0.040, 0.112], [0.0395, 0.02], [0, 0.018]], p.mat('wood_walnut', slot='wood'), n=36); w = [p.mat('wood_walnut', tint='#8a5a45', rough=0.6), p.mat('bamboo', tint='#d9b27a')]
    for i in range(16): a, q = r.uniform(0, 6.28), r.uniform(0.004, 0.030); b = a + r.uniform(-0.6, 0.6); t = q + r.uniform(0.002, 0.012); h = 0.225 + r.uniform(-0.006, 0.01); p.bar('c', [(q * 0.5 * math.cos(a), q * 0.5 * math.sin(a), 0.02), (t * math.cos(b), t * math.sin(b), h)], [[0.0042, 0.0042], [0.0070, 0.0070]], w[i % 2], n=6, res=1, round_=0.3)
    p.save('jar of chopsticks', solid=None, at='table')

# ------------------------------------------------------------------------- tea, sake, carafes
def tea_pot(n):      # cast iron, with its small bumps
    p = P(n); m = p.mat('steel_black', tint='#ffffff', rough=1.25); prof = [[0, 0], [0.044, 0], [0.050, 0.004], [0.068, 0.022], [0.076, 0.046], [0.070, 0.066], [0.052, 0.080], [0.040, 0.084], [0.038, 0.088]]; p.lathe('b', prof, m, n=44, angle=80); p.lathe('lid', [[0.041, 0.086], [0.042, 0.090], [0.034, 0.096], [0.012, 0.101], [0.008, 0.104], [0.012, 0.112], [0.008, 0.119], [0, 0.120]], m, n=32)
    for j, z in enumerate((0.030, 0.039, 0.048, 0.057)):
        R = lerp([(0.022, 0.068), (0.046, 0.076), (0.066, 0.070)], z)
        for i in range(30): a = (i + 0.5 * (j % 2)) / 30 * 2 * math.pi; o = p.lathe('d', [[0.0030, -0.0002], [0.0016, 0.0016], [0, 0.0020]], m, n=5); p.move(o, ry=90); p.move(o, x=R - 0.0004); p.move(o, z=z); p.move(o, rz=a / D2R)
    p.bar('sp', [(0.062, 0, 0.040), (0.090, 0, 0.055), (0.104, 0, 0.082)], [[0.026, 0.030], [0.017, 0.018], [0.013, 0.012]], m, up=(0, 1, 0), n=12, res=4, round_=1.0); p.bar('ha', [(-0.052, 0, 0.076), (-0.062, 0, 0.130), (-0.030, 0, 0.166), (0.030, 0, 0.166), (0.062, 0, 0.130), (0.052, 0, 0.076)], [[0.008, 0.005]] * 6, m, up=(0, 1, 0), n=8, res=4); p.save('cast iron tea pot', solid=None, at='table')
def tea_pot_white(n):
    p = P(n); m = p.paint('#eeebe3', 0.10, coat=0.6, slot='tile'); p.lathe('b', [[0, 0], [0.040, 0], [0.043, 0.003], [0.043, 0.008], [0.062, 0.026], [0.074, 0.055], [0.072, 0.080], [0.056, 0.104], [0.040, 0.114], [0.038, 0.118]], m, n=48, angle=80); p.lathe('lid', [[0.041, 0.115], [0.043, 0.118], [0.036, 0.126], [0.014, 0.133], [0.008, 0.136], [0.013, 0.145], [0.010, 0.153], [0, 0.155]], m, n=36, angle=70); p.bar('sp', [(0.062, 0, 0.040), (0.092, 0, 0.062), (0.102, 0, 0.096), (0.122, 0, 0.118)], [[0.034, 0.036], [0.022, 0.022], [0.015, 0.015], [0.013, 0.010]], m, up=(0, 1, 0), n=14, res=4, round_=1.0); p.pipe('ha', [(-0.062, 0, 0.100), (-0.100, 0, 0.108), (-0.118, 0, 0.075), (-0.098, 0, 0.040), (-0.066, 0, 0.036)], 0.0058, m, 10); p.save('porcelain tea pot', solid=None, at='table')
def cup_(p, x, y, m, inner=None, s=1.0): p.lathe('c', [[0, 0], [0.018 * s, 0], [0.020 * s, 0.002], [0.020 * s, 0.006], [0.032 * s, 0.024], [0.0375 * s, 0.058], [0.0372 * s, 0.0592], [0.0355 * s, 0.058], [0.030 * s, 0.026], [0.016 * s, 0.010], [0, 0.0095]], m, at=(x, y, 0), n=30, angle=70)
def tea_cups(n):
    p = P(n); a, b = p.paint('#51645e', 0.18, coat=0.4, slot='tile'), p.paint('#e6e2d8', 0.15, coat=0.4); [cup_(p, x, y, m) for x, y, m in ((-0.045, 0.02, a), (0.045, 0.03, b), (0.005, -0.045, a))]; p.save('three cups without handles', solid=None, at='table')
def sake_set(n):
    p = P(n); m = p.paint('#34474f', 0.2, coat=0.5, slot='tile'); p.lathe('b', [[0, 0], [0.030, 0], [0.033, 0.003], [0.036, 0.030], [0.034, 0.062], [0.020, 0.092], [0.013, 0.108], [0.013, 0.122], [0.020, 0.134], [0.0185, 0.1345], [0.011, 0.122], [0.0105, 0.110], [0, 0.109]], m, at=(-0.03, 0.02, 0), n=36, angle=80); [p.lathe('c', [[0, 0], [0.014, 0], [0.015, 0.002], [0.024, 0.022], [0.0265, 0.036], [0.0250, 0.036], [0.021, 0.020], [0, 0.007]], m, at=(x, y, 0), n=26, angle=70) for x, y in ((0.045, 0.03), (0.025, -0.035))]; p.save('sake bottle and two small cups', solid=None, at='table')
def carafe(n): p = P(n); p.lathe('g', [[0, 0], [0.040, 0], [0.044, 0.003], [0.049, 0.030], [0.047, 0.080], [0.034, 0.140], [0.022, 0.180], [0.021, 0.205], [0.030, 0.238], [0.0285, 0.2385], [0.0195, 0.206], [0.0205, 0.180], [0.0325, 0.140], [0.0455, 0.080], [0.0475, 0.030], [0.042, 0.006], [0, 0.005]], p.glass('#f4faf9'), n=40, angle=80); p.lathe('w', [[0, 0.0055], [0.0415, 0.0065], [0.0470, 0.030], [0.0450, 0.080], [0.0365, 0.125], [0, 0.125]], p.glass('#e9f5f4'), n=36, angle=60); p.save('water carafe, two thirds full', solid=None, at='table')
def decanter(n): p = P(n); p.lathe('g', [[0, 0], [0.080, 0], [0.092, 0.006], [0.096, 0.022], [0.084, 0.048], [0.044, 0.088], [0.020, 0.140], [0.0165, 0.200], [0.026, 0.248], [0.0245, 0.2485], [0.0150, 0.200], [0.0185, 0.140], [0.042, 0.090], [0.082, 0.049], [0.0935, 0.022], [0.090, 0.009], [0, 0.006]], p.glass(), n=44, angle=80); p.lathe('w', [[0, 0.0068], [0.0885, 0.0095], [0.0925, 0.022], [0.0835, 0.042], [0, 0.042]], p.paint('#2c0509', 0.04), n=40, angle=50); p.save('wine decanter with red wine', solid=None, at='table')
def milk_jug(n): p = P(n); s = p.mat('steel_brushed'); p.lathe('b', [[0, 0], [0.043, 0], [0.046, 0.003], [0.047, 0.040], [0.043, 0.075], [0.037, 0.096], [0.036, 0.108], [0.0345, 0.108], [0.0355, 0.095], [0.0415, 0.074], [0.0450, 0.040], [0.0430, 0.005], [0, 0.004]], s, n=36, angle=60); p.bar('sp', [(0.030, 0, 0.090), (0.043, 0, 0.104), (0.053, 0, 0.113)], [[0.030, 0.010], [0.020, 0.008], [0.008, 0.003]], s, up=(-1, 0, 1), n=10, res=3, round_=1.0); p.bar('h', [(-0.036, 0, 0.096), (-0.070, 0, 0.094), (-0.076, 0, 0.060), (-0.066, 0, 0.026)], [[0.012, 0.004]] * 4, s, up=(1, 0, 0), n=8, res=4); p.save('small steel jug', solid=None, at='table')

# ------------------------------------------------------------------------- menus, bills, trays
def quad(p, a, b, c, d, m, name='q'): s = p.add(name, [a, b, c, d], [(0, 1, 2, 3)], m, uv=False); u = s.data.uv_layers.new(name='uv'); [setattr(u.data[i], 'uv', q) for i, q in enumerate(((0, 0), (1, 0), (1, 1), (0, 1)))]; return s
def menu(n):
    p = P(n); c = p.mat('leather', tint='#2f3a35', slot='panel'); w, h = 0.215, 0.305; p.slab('b', w, h, 0.0022, c, r=0.004, n=3, bevel=0.0008, seg=1); p.slab('pg', w - 0.012, h - 0.010, 0.0024, p.paint('#efe9db', 0.85), at=(0.002, 0, 0.0022), bevel=0.0004, seg=1); o = p.slab('t', w, h, 0.0022, c, r=0.004, n=3, bevel=0.0008, seg=1); p.move(o, ry=0.6, z=0.0052); q = quad(p, (-0.05, 0.02, 0.0076), (0.05, 0.02, 0.0076), (0.05, 0.055, 0.0076), (-0.05, 0.055, 0.0076), p.slot('name', 0.10, 0.035, rough=0.4), 'name'); p.move(q, ry=0.6); s = p.pipe('sp', [(-w / 2, -h / 2 + 0.004, 0.0038), (-w / 2, h / 2 - 0.004, 0.0038)], 0.0038, c, 8, res=1); p.save('closed menu, lying (slot name on its cover)', solid=None, at='table')
def menu_stand(n):
    p = P(n); w = p.mat('wood_oak', tint='#80593c', slot='wood'); p.slab('b', 0.12, 0.045, 0.018, w, r=0.004, n=3, along='x'); quad(p, (-0.0525, -0.0006, 0.014), (0.0525, -0.0006, 0.014), (0.0525, -0.0006, 0.162), (-0.0525, -0.0006, 0.162), p.slot('menu', 0.105, 0.148, rough=0.5)); b = quad(p, (0.0525, 0.0006, 0.014), (-0.0525, 0.0006, 0.014), (-0.0525, 0.0006, 0.162), (0.0525, 0.0006, 0.162), p.slot('menu', 0.105, 0.148, rough=0.5)); p.save('small menu in a wooden stand (slot menu, both sides)', solid=None, at='table')
def menu_stack(n):
    p = P(n); c = p.mat('leather', tint='#2f3a35', slot='panel'); r = p.rnd
    for i in range(7):
        for z, m, w, h, t in ((0, c, 0.215, 0.305, 0.0020), (0.0020, p.paint('#efe9db', 0.85), 0.205, 0.297, 0.0026), (0.0046, c, 0.215, 0.305, 0.0020)): o = p.slab('m', w, h, t, m, r=0.004 if m is c else 0, n=2, bevel=0.0006, seg=1); a = (i * 37 % 9 - 4) * 0.5; p.move(o, rz=a, x=(i * 13 % 5 - 2) * 0.0016, y=(i * 7 % 5 - 2) * 0.002, z=z + i * 0.0072)
    p.save('stack of menus', solid=None, at='table')
def check_tray(n):
    p = P(n); c = p.mat('leather', tint='#26231f', rough=0.85); w, h = 0.125, 0.225; p.slab('b', w, h, 0.0026, c, r=0.006, n=4, bevel=0.0010, seg=1); o = p.slab('t', w, h, 0.0026, c, r=0.006, n=4, bevel=0.0010, seg=1); p.move(o, ry=3.2, about=(-w / 2, 0, 0)); p.move(o, z=0.0040); p.pipe('sp', [(-w / 2, -h / 2 + 0.006, 0.0036), (-w / 2, h / 2 - 0.006, 0.0036)], 0.0036, c, 8, res=1); s = p.paint('#5a5046', 0.8)
    for x0, y0, x1, y1 in ((-w / 2 + 0.006, -h / 2 + 0.005, w / 2 - 0.005, -h / 2 + 0.0056), (-w / 2 + 0.006, h / 2 - 0.0056, w / 2 - 0.005, h / 2 - 0.005), (w / 2 - 0.0056, -h / 2 + 0.005, w / 2 - 0.005, h / 2 - 0.005)): q = p.box('st', x0, y0, 0.0026, x1, y1, 0.0029, s); p.move(q, ry=3.2, about=(-w / 2, 0, 0)); p.move(q, z=0.0040)
    sl = quad(p, (-0.03, 0.02, 0.0033), (0.052, 0.02, 0.0033), (0.052, h / 2 + 0.028, 0.0036), (-0.03, h / 2 + 0.028, 0.0036), p.paint('#f3f0e8', 0.8), 'slip'); p.save('black folder the bill comes in, a slip looking out', solid=None, at='table')
def check_tray_open(n):
    p = P(n); m = p.paint('#17181a', 0.3); p.slab('b', 0.115, 0.17, 0.004, m, r=0.010, n=5, bevel=0.001, seg=1); [p.box('r', *q, m, 0.0015, 1) for q in ((-0.0575, -0.075, 0.002, -0.0535, 0.075, 0.012), (0.0535, -0.075, 0.002, 0.0575, 0.075, 0.012), (-0.048, -0.085, 0.002, 0.048, -0.081, 0.012), (-0.048, 0.081, 0.002, 0.048, 0.085, 0.012))]; p.save('small black tray for the bill and the change', solid=None, at='table')
def receipt(n):      # curled a little at its ends
    p = P(n); w, h = 0.080, 0.180; N = 12; V = [(x, -h / 2 + h * j / N, 0.0006 + 0.010 * max(0, abs(2 * j / N - 1) - 0.45) ** 1.6 * (1 if j > N / 2 else 0.5)) for j in range(N + 1) for x in (-w / 2, w / 2)]; o = p.add('r', V, [(2 * j, 2 * j + 1, 2 * j + 3, 2 * j + 2) for j in range(N)], p.two(p.slot('list', w, h, rough=0.75)), smooth=True, uv=False); u = o.data.uv_layers.new(name='uv'); [setattr(u.data[l.index], 'uv', (l.vertex_index % 2, (l.vertex_index // 2) / N)) for l in o.data.loops]; p.save('receipt 80 x 180 mm (slot list)', solid=None, at='table')
def tray(n): p = P(n); m = p.paint('#201e1c', 0.55, slot='panel'); p.lathe('t', [[0, 0], [0.170, 0], [0.175, 0.002], [0.1835, 0.0195], [0.1830, 0.021], [0.1812, 0.0205], [0.1730, 0.0042], [0.169, 0.0030], [0, 0.0030]], m, n=64, angle=50); p.lathe('rb', [[0.164, 0.0034], [0, 0.0034]], p.mat('rubber'), n=48); p.save('round serving tray 0.36', solid=None, at='table')
def tray_sq(p, z, m, w=0.42, d=0.32):
    def ring(e, zz, r): return [(sx * (w / 2 - e - r) + r * math.cos(a), sy * (d / 2 - e - r) + r * math.sin(a), z + zz) for sx, sy, a0 in ((1, -1, -90), (1, 1, 0), (-1, 1, 90), (-1, -1, 180)) for i in range(6) for a in [(a0 + 18 * i) * D2R]]
    R = [ring(0.030, 0.0, 0.02), ring(0.004, 0.017, 0.035), ring(0.0, 0.0175, 0.038), ring(0.0, 0.0150, 0.038), ring(0.006, 0.0145, 0.033), ring(0.031, -0.0025, 0.02)]; k = len(R[0]); V = [v for q in R for v in q]; Fc = [tuple(range(k))] + [((j + 1) * k + i, (j + 1) * k + (i + 1) % k, j * k + (i + 1) % k, j * k + i) for j in range(5) for i in range(k)] + [tuple(5 * k + i for i in reversed(range(k)))]; Fc = [tuple(reversed(f)) if 0 < q <= 5 * k else f for q, f in enumerate(Fc)]; o = p.add('tr', V, Fc, m); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free(); return p.smooth(o, 50)
def tray_square(n): p = P(n); tray_sq(p, 0.0025, p.paint('#7b2f26', 0.5, slot='panel')); p.save('cafeteria tray 0.42 x 0.32', solid=None, at='table')
def tray_stack(n): p = P(n); m = p.paint('#7b2f26', 0.5, slot='panel'); [p.move(tray_sq(p, 0.0025 + i * 0.0072, m), rz=(i * 29 % 7 - 3) * 0.25) for i in range(9)]; p.save('stack of cafeteria trays', solid=None, at='table')
def table_number(n): p = P(n); s = p.mat('steel_brushed', slot='metal'); p.lathe('b', [[0, 0], [0.034, 0], [0.035, 0.002], [0.035, 0.008], [0.032, 0.010], [0.004, 0.012]], s, n=30); p.pipe('r', [(0, 0, 0.01), (0, 0, 0.235)], 0.0024, s, 8, res=1); plate(p, 0.085, 0.085, 0.003, p.paint('#17181a', 0.4, slot='panel'), r=0.0424, bevel=0.0006, y=0.0015, z=0.275); text(p, '7', 0.062, p.paint('#f1eee6', 0.5), y=-0.0018, z=0.275); p.save('table number on a stand', solid=None, at='table')

# ------------------------------------------------------------------------- candles, vases
def candle_votive(n):
    p = P(n); p.lathe('g', [[0, 0], [0.024, 0], [0.026, 0.002], [0.033, 0.060], [0.0315, 0.060], [0.0250, 0.006], [0, 0.005]], p.glass('#fff3e2'), n=28, angle=60); p.lathe('w', [[0, 0.0055], [0.0245, 0.0065], [0.0275, 0.032], [0.020, 0.0315], [0, 0.030]], p.glow('#ffb873', 0.55), n=24); p.pipe('wk', [(0, 0, 0.029), (0.0004, 0, 0.0365)], 0.0007, p.paint('#1a120c', 0.9), 4, res=1); p.lathe('f', [[0, 0.0360], [0.0030, 0.0400], [0.0036, 0.0440], [0.0024, 0.0520], [0, 0.0600]], p.burn(), n=8, angle=90); p.save('candle in a small glass, lit', solid=None, at='table', light=[0, 0, 0.046])
def candle_taper(n): p = P(n); b = brass(p); p.lathe('b', [[0, 0], [0.040, 0], [0.042, 0.003], [0.040, 0.007], [0.012, 0.012], [0.007, 0.022], [0.010, 0.040], [0.007, 0.055], [0.012, 0.070], [0.016, 0.074], [0.016, 0.078], [0.0125, 0.080], [0.0125, 0.098], [0.0112, 0.098]], b, n=28); p.lathe('c', [[0, 0.09], [0.0108, 0.09], [0.0092, 0.262], [0.006, 0.266], [0, 0.265]], p.sort(p.paint('#efe7d6', 0.45), 'wax'), n=16); p.pipe('wk', [(0, 0, 0.264), (0.0005, 0, 0.274)], 0.0008, p.paint('#1a120c', 0.9), 4, res=1); p.lathe('f', [[0, 0.271], [0.0040, 0.277], [0.0046, 0.283], [0.0030, 0.296], [0, 0.309]], p.burn(), n=8, angle=90); p.save('candle in a brass holder, lit', solid=None, at='table', light=[0, 0, 0.285])

def leaf(p, V, Fc, base, dirn, L, w, bend=0.4, up=(0, 0, 1), n=4, fold=0.25):      # one leaf into lists: from base along dirn, L long, w wide, bent down on its way
    d = Vector(dirn).normalized(); u = Vector(up); s = d.cross(u); s = s.normalized() if s.length > 1e-4 else d.orthogonal().normalized(); q = s.cross(d).normalized(); k0 = len(V); b = Vector(base)
    for i in range(n + 1):
        t = i / n; c = b + d * (L * t) - q * (bend * L * t * t); ww = w / 2 * math.sin(math.pi * min(1, 0.06 + 0.94 * t) ** 0.75) if i < n else 0.0004
        V += [tuple(c - s * ww + q * fold * ww), tuple(c), tuple(c + s * ww + q * fold * ww)]
    for i in range(n): a = k0 + i * 3; Fc += [(a, a + 1, a + 4, a + 3), (a + 1, a + 2, a + 5, a + 4)]
def leaves(p, items, m, name='leaves'):
    V, Fc = [], []; [leaf(p, V, Fc, *i[:4], **(i[4] if len(i) > 4 else {})) for i in items]; o = p.add(name, V, Fc, p.two(m), uv=False); p.smooth(o, 180); return o
def vase_small(n):
    p = P(n); r = p.rnd; p.lathe('v', [[0, 0], [0.026, 0], [0.030, 0.003], [0.036, 0.024], [0.033, 0.046], [0.016, 0.066], [0.011, 0.084], [0.013, 0.102], [0.0115, 0.1022], [0.0092, 0.084]], p.paint('#d9d2c3', 0.4, slot='tile'), n=36, angle=80); st, lf = p.paint('#5d6f42', 0.6), p.paint('#6f8455', 0.55); I = []
    for k in range(5):
        a = k * 2.4 + 0.3; h, o_ = r.uniform(0.17, 0.25), r.uniform(0.025, 0.06); tip = (o_ * math.cos(a), o_ * math.sin(a), h); p.pipe('s', [(0, 0, 0.06), (tip[0] * 0.25, tip[1] * 0.25, 0.115), tip], 0.0009, st, 4, res=3)
        for j in range(5): t = 0.45 + 0.13 * j; q = (tip[0] * (0.25 + 0.75 * (t - 0.3) / 0.7), tip[1] * (0.25 + 0.75 * (t - 0.3) / 0.7), 0.115 + (h - 0.115) * (t - 0.3) / 0.7); b = a + (1.2 if j % 2 else -1.2); I.append((q, (math.cos(b), math.sin(b), 0.9), 0.022, 0.011, dict(bend=0.3)))
        if k < 3: [p.move(p.lathe('fl', [[0, 0], [0.0045, 0.002], [0.006, 0.006], [0.004, 0.010], [0, 0.011]], p.paint('#e9dfc6', 0.8), n=8), x=tip[0] + r.uniform(-0.006, 0.006), y=tip[1] + r.uniform(-0.006, 0.006), z=tip[2] + r.uniform(-0.012, 0.004)) for _ in range(3)]
    leaves(p, I, lf); p.save('bud vase with a few stems', solid=None, at='table')
def vase_branch(n):
    p = P(n); r = p.rnd; p.lathe('v', [[0, 0], [0.050, 0], [0.056, 0.004], [0.078, 0.060], [0.086, 0.130], [0.076, 0.200], [0.045, 0.245], [0.030, 0.262], [0.030, 0.285], [0.036, 0.296], [0.034, 0.297], [0.026, 0.284]], p.paint('#2e2f31', 0.62, slot='tile'), n=48, angle=80); bk, lf = p.paint('#5a4636', 0.85), p.paint('#66794a', 0.5); I = []
    def grow(q, d, L, th, lev):
        pts, c = [q], Vector(q); d = Vector(d).normalized()
        for i in range(4): d = (d + Vector((r.uniform(-1, 1), r.uniform(-1, 1), r.uniform(-0.4, 0.6))) * 0.22).normalized(); c = c + d * L / 4; pts.append(tuple(c))
        p.bar('b', pts, [[th * (1 - 0.6 * i / 4)] * 2 for i in range(5)], bk, n=5, res=2, round_=1)
        for i in range(1, 5):
            if lev < 2 and (i % 2 or lev == 0): s = Vector((r.uniform(-1, 1), r.uniform(-1, 1), r.uniform(0.1, 0.9))); grow(pts[i], d * 0.6 + s * 0.8, L * r.uniform(0.42, 0.6), th * 0.55, lev + 1)
            if lev > 0:
                for _ in range(2): s = Vector((r.uniform(-1, 1), r.uniform(-1, 1), r.uniform(-0.2, 0.8))); I.append((pts[i], s, r.uniform(0.028, 0.045), r.uniform(0.014, 0.021), dict(bend=0.35, n=3)))
    grow((0, 0, 0.24), (0.25, -0.1, 1), 0.62, 0.0085, 0); grow((0.01, 0, 0.24), (-0.45, 0.15, 1), 0.48, 0.0070, 0); leaves(p, I, lf); p.save('tall vase with a branch, 0.9 high', solid=None, at='table')
def tip_jar(n):
    p = P(n); r = p.rnd; p.lathe('g', [[0, 0], [0.048, 0], [0.052, 0.004], [0.052, 0.110], [0.044, 0.124], [0.044, 0.140], [0.0425, 0.140], [0.0425, 0.124], [0.0502, 0.110], [0.0502, 0.006], [0, 0.005]], p.glass(), n=36, angle=50); g = p.two(p.paint('#6d7d62', 0.85))
    for i in range(5): V = []; a = r.uniform(0, 6.28); c = r.uniform(-0.01, 0.01); N = 9; [V.extend([(0.030 * math.cos(a + t * 3.2) * (1 - 0.3 * t) + c, 0.030 * math.sin(a + t * 3.2) * (1 - 0.3 * t), z0) for z0 in (0.012 + i * 0.012, 0.012 + i * 0.012 + 0.062)]) for t in [j / (N - 1) for j in range(N)]]; o = p.add('bill', V, [(2 * j, 2 * j + 2, 2 * j + 3, 2 * j + 1) for j in range(N - 1)], g, smooth=True); p.move(o, rx=r.uniform(-14, 14), ry=r.uniform(-14, 14), about=(0, 0, 0.05))
    for i in range(16): a, q = r.uniform(0, 6.28), r.uniform(0, 0.036); o = p.lathe('c', [[0, 0], [0.0115, 0], [0.0120, 0.0008], [0.0115, 0.0016], [0, 0.0016]], p.paint('#b9b7b0' if i % 4 else '#9c6240', 0.3, 1.0), n=14); p.move(o, rx=r.uniform(-20, 20), ry=r.uniform(-20, 20)); p.move(o, x=q * math.cos(a), y=q * math.sin(a), z=0.0065 + i * 0.0008)
    plate(p, 0.060, 0.034, 0.0006, p.paint('#efe9da', 0.8), r=0.004, bevel=0, y=-0.0523, z=0.062); text(p, 'Tips', 0.021, p.paint('#2a2a2a', 0.7), y=-0.0531, z=0.063, depth=0.0002, font=F + 'LiberationSerif-Italic.ttf'); p.save('glass jar with bills and coins', solid=None, at='table')
def placemat(n): p = P(n); p.slab('m', 0.44, 0.32, 0.0025, p.mat('hessian', tint='#d9cfb8', slot='cloth'), r=0.006, n=3, bevel=0.0008, seg=1, along='x'); p.save('woven placemat', solid=None, at='table')
def bread_basket(n):
    p = P(n); m = p.paint('#2a2521', 0.5, slot='metal'); R0, R1, H = 0.085, 0.120, 0.075; [p.pipe('r', [(r_ * math.cos(a), r_ * math.sin(a), z) for a in np.linspace(0, 2 * math.pi, 25)[:-1]], 0.0021, m, 5, cyclic=True, res=1) for r_, z in ((R0, 0.003), ((R0 + R1) / 2, H * 0.5), (R1, H))]; [p.pipe('u', [(R0 * math.cos(a), R0 * math.sin(a), 0.003), (R1 * math.cos(a), R1 * math.sin(a), H)], 0.0014, m, 4, res=1) for a in [i / 26 * 2 * math.pi for i in range(26)]]
    V, Fc, N, S = [], [], 7, 40; r = p.rnd; ph = [r.uniform(0, 6.28) for _ in range(4)]
    for j in range(N + 1):
        t = j / N
        for i in range(S): a = i / S * 2 * math.pi; w = 0.5 + 0.5 * math.cos(4 * a); f = max(0, (t - 0.62) / 0.38); R = (0.002 + (R0 - 0.004) * min(1, t / 0.45)) if t < 0.45 else R0 - 0.004 + (R1 - R0) * (t - 0.45) / 0.55; R += f * (0.012 + 0.035 * w) + 0.0035 * math.sin(9 * a + ph[0]) * min(1, t * 1.6); z = 0.005 + max(0, (t - 0.42) / 0.58) * H * 1.08 - f * f * 0.055 * w + 0.003 * math.sin(5 * a + ph[1]) * t; V.append((R * math.cos(a), R * math.sin(a), z))
    [Fc.append((j * S + i, j * S + (i + 1) % S, (j + 1) * S + (i + 1) % S, (j + 1) * S + i)) for j in range(N) for i in range(S)]; Fc.append(tuple(reversed(range(S)))); c = p.add('cloth', V, Fc, p.two(p.mat('linen', tint='#f4f1ea', slot='cloth')), smooth=True); p.save('wire basket lined with a cloth, empty', solid=None, at='table')

NAMES = [k for k, v in list(globals().items()) if callable(v) and getattr(v, '__module__', '') == __name__ and hasattr(v, '__code__') and v.__code__.co_varnames[:1] == ('n',) and v.__code__.co_argcount == 1]
if __name__ == '__main__':
    for n in sys.argv[1:] or NAMES:
        try: globals()[n](n)
        except Exception as e: import traceback; print(n, 'FAILED'); traceback.print_exc()
