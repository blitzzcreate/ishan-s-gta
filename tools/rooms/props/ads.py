# ads.py [ads_jewel] [ads_optic]      the pictures jewelers and opticians hang on their walls and show on their screens: their own goods, large, on colored paper, as if photographed. Nothing here is a copy of anybody's picture.
# Nine square pictures to a sheet, each taken with a small Blender camera; a sheet is a surface of the library like any other (mats/ads_jewel, mats/ads_optic; cases.ad() cuts one picture out of it). In the order of cases.ADS.
import sys, bpy
from shows import *
SIZE, SPP = 320, 14
GOLDEN = '#e8bd6e'


def sheet_(p, color, rough=0.85, lib=None):      # paper that runs under the things and up behind them
    n = 10; prof = [(-1.2, 0.0), (0.16, 0.0)] + [(0.16 + 0.14 * math.sin(math.pi / 2 * i / n), 0.14 - 0.14 * math.cos(math.pi / 2 * i / n)) for i in range(1, n + 1)] + [(0.30, 1.6)]; V = [(x, y, z) for y, z in prof for x in (-1.5, 1.5)]; p.add('paper', V, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(prof) - 1)], p.mat(lib, tint=color) if lib else p.paint(color, rough, name='paper'), smooth=True)


def take(build, out):      # builds one scene and photographs it
    p = P('ads'); q = dict(cam=(0.0, -0.42, 0.10), look=(0, 0, 0.02), lens=85, sky=0.55, key=(-0.35, -0.30, 0.55, 5.5, 0.35), rim=(0.45, 0.10, 0.35, 3.0, 0.18), sun=None); q.update(build(p) or {}); sc = p.sc
    def area(x, y, z, e, s): l = bpy.data.lights.new('area', 'AREA'); l.shape = 'SQUARE'; l.size = s; l.energy = e; o = bpy.data.objects.new('area', l); sc.collection.objects.link(o); o.location = (x, y, z); o.rotation_euler = (Vector(q['look']) - Vector((x, y, z))).to_track_quat('-Z', 'Y').to_euler()
    [area(*q[k]) for k in ('key', 'rim') if q[k]]
    if q['sun']: l = bpy.data.lights.new('sun', 'SUN'); l.energy = q['sun'][2]; l.angle = 0.012; o = bpy.data.objects.new('sun', l); sc.collection.objects.link(o); h, up = (math.radians(v) for v in q['sun'][:2]); o.rotation_euler = Vector((-math.sin(h) * math.cos(up), -math.cos(h) * math.cos(up), -math.sin(up))).to_track_quat('-Z', 'Y').to_euler()
    w = sc.world or bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; b = w.node_tree.nodes.get('Background') or w.node_tree.nodes.new('ShaderNodeBackground'); b.inputs[0].default_value = (1, 0.98, 0.95, 1); b.inputs[1].default_value = q['sky']; c = bpy.data.cameras.new('c'); c.lens = q['lens']; c.clip_start = 0.005; o = bpy.data.objects.new('c', c); sc.collection.objects.link(o); o.location = q['cam']; o.rotation_euler = (Vector(q['look']) - Vector(q['cam'])).to_track_quat('-Z', 'Y').to_euler(); sc.camera = o
    r = sc.render; r.engine = 'CYCLES'; cy = sc.cycles; cy.device = 'CPU'; cy.samples = q.get('spp', SPP); cy.use_denoising = True; cy.max_bounces = q.get('deep', 6); cy.transmission_bounces = q.get('deep', 6); cy.sample_clamp_indirect = 5; cy.caustics_reflective = cy.caustics_refractive = False; r.threads_mode = 'FIXED'; r.threads = int(__import__('os').environ.get('BL_THREADS', 2)); r.resolution_x = r.resolution_y = SIZE; r.resolution_percentage = 100; sc.view_settings.view_transform = 'Standard'; r.image_settings.file_format = 'PNG'; r.filepath = str(out); bpy.ops.render.render(write_still=True)


# ----------------------------------------------------------------------------- jewelry
def gold(p): return p.paint(GOLDEN, 0.13, 1.0, name='gold')
def cut(p, at, r, m, tilt=(0, 0, 1), n=8, long=1.0):      # a brilliant: table, crown, girdle and the point below
    u, v, w = frame_(tilt); at = Vector(at); V, F = [], []; rings = [(0.56, 0.32, 0.5), (0.84, 0.20, 0.0), (1.0, 0.03, 0.5), (1.0, -0.03, 0.5), (0.50, -0.45, 0.0)]
    for q, h, o in rings: V += [at + u * (r * q * long * math.cos(TAU * (i + o) / n)) + v * (r * q * math.sin(TAU * (i + o) / n)) + w * (r * h) for i in range(n)]
    V.append(at - w * r * 0.86); F.append(tuple(range(n)))
    for k in range(len(rings) - 1):
        a, b = k * n, (k + 1) * n; s = rings[k][2] - rings[k + 1][2]
        for i in range(n):
            j = (i + 1) % n
            if s > 0.1: F += [(a + i, b + j, a + j)[::-1], (a + i, b + i, b + j)]
            elif s < -0.1: F += [(a + i, b + i, a + j), (a + j, b + i, b + j)]
            else: F.append((a + i, b + i, b + j, a + j))
    F += [(len(V) - 1, (len(rings) - 1) * n + (i + 1) % n, (len(rings) - 1) * n + i) for i in range(n)]; p.add('stone', V, F, m)
def band(p, z, R, h, t, kind, m, g, at=(0, 0), tilt=(0, 0, 1)):      # one ring lying flat in a pile: h high, t thick. 0 plain, 1 like a rope, 2 ribbed like a pastry, 3 with a row of stones, 4 with small balls
    N, K = 120, 16; u, v, w = frame_(tilt); c = Vector((*at, z)); V = []
    for i in range(N):
        a = TAU * i / N; d = u * math.cos(a) + v * math.sin(a); s = 1.0 + (0.30 * abs(math.sin(9 * a)) - 0.15 if kind == 2 else 0.0)
        for j in range(K): b = TAU * j / K; e = 0.72 if kind in (0, 3) else 1.0; k = s + (0.16 * math.cos(3 * b - 26 * a) if kind == 1 else 0.0); V.append(c + d * (R + t * k * math.copysign(abs(math.cos(b)) ** e, math.cos(b))) + w * (h / 2 * k * math.copysign(abs(math.sin(b)) ** e, math.sin(b))))
    p.add('band', V, [(i * K + j, ((i + 1) % N) * K + j, ((i + 1) % N) * K + (j + 1) % K, i * K + (j + 1) % K) for i in range(N) for j in range(K)], m, smooth=True)
    if kind == 3: n = int(TAU * R / (h * 0.92)); [cut(p, c + (u * math.cos(a) + v * math.sin(a)) * (R + t * 0.86), h * 0.42, g, u * math.cos(a) + v * math.sin(a)) for a in (TAU * i / n for i in range(n)) if math.sin(a) > -0.25]
    if kind == 4: n = int(TAU * R / (h * 1.02)); [ball_(p, c + (u * math.cos(a) + v * math.sin(a)) * (R + t * 0.7), h * 0.50, m, 14, 9) for a in (TAU * i / n for i in range(n)) if math.sin(a) > -0.3]


def rings(p):
    sheet_(p, '#f6f4f0'); m, g = gold(p), stone(p); z = 0.0; r = random.Random(4)
    for R, h, t, k in ((0.0115, 0.0042, 0.0014, 2), (0.0109, 0.0026, 0.0011, 3), (0.0116, 0.0038, 0.0013, 0), (0.0110, 0.0028, 0.0012, 1), (0.0117, 0.0042, 0.0014, 2), (0.0110, 0.0024, 0.0011, 3), (0.0113, 0.0036, 0.0015, 1)): a = r.uniform(0, 6); q = 0.05; band(p, z + h / 2 + 0.0002, R, h, t, k, m, g, (r.uniform(-0.0014, 0.0014), r.uniform(-0.0006, 0.0006)), (q * math.cos(a), q * math.sin(a), 1)); z += h * 1.03
    return dict(cam=(0.0, -0.20, 0.048), look=(0, 0, 0.0118), lens=200, sky=0.75, key=(-0.12, -0.16, 0.22, 0.9, 0.16), rim=(0.20, -0.02, 0.12, 0.5, 0.08))
def pearls(p):
    sheet_(p, '#e7c7bb', lib='silk'); m = p.paint('#f3ebe0', 0.14, 0.0, coat=1.0, name='pearl_big'); g = gold(p); n = 34
    for i in range(n): t = i / (n - 1); ball_(p, (0.075 * math.cos(3.6 * t + 0.4) * (1 - 0.25 * t), 0.045 * math.sin(3.6 * t + 0.4) - 0.01 + 0.02 * t, 0.0046), 0.0044, m, 26, 14)
    for x in (-0.012, 0.018): hoop_(p, (x, -0.028, 0.0145), 0.0052, 0.0007, g, (0.3, 1, 0), n=30, k=8); ball_(p, (x, -0.030, 0.0050), 0.0050, m, 28, 16)
    return dict(cam=(0.05, -0.24, 0.17), look=(0.0, -0.002, 0.004), lens=95, key=(-0.25, 0.10, 0.35, 2.2, 0.20), rim=(0.3, -0.1, 0.25, 0.9, 0.12))
def hoops(p):
    sheet_(p, '#cbb39c'); m = gold(p)
    for at, R, r, ax, k in (((-0.020, 0.012, 0.0185), 0.0155, 0.0032, (0.5, 1, 0.1), 1.0), ((0.018, 0.004, 0.0150), 0.0125, 0.0026, (-0.6, 1, 0.0), 1.0), ((0.002, -0.022, 0.0100), 0.0078, 0.0022, (0.15, 1, 0.25), 1.0), ((0.034, -0.026, 0.0024), 0.0085, 0.0022, (0.05, 0.12, 1), 1.0)): hoop_(p, at, R, r, m, ax, n=72, k=18)
    return dict(cam=(0.03, -0.26, 0.12), look=(0.004, -0.004, 0.012), lens=115, sky=0.35, sun=(230, 34, 3.0), key=(-0.2, -0.2, 0.3, 0.8, 0.12), rim=(0.25, 0.1, 0.2, 0.7, 0.10))
def bracelets(p):
    sheet_(p, '#a98d79'); m, g = gold(p), stone(p); s = p.mat('travertine', tint='#e2c9b0', size=0.35); R = 0.030; n = 48; L = 0.062; V = [(x, R * math.cos(TAU * i / n), R + R * math.sin(TAU * i / n)) for x in (-L, L) for i in range(n)]; p.add('stone', V, [(i, n + i, n + (i + 1) % n, (i + 1) % n)[::-1] for i in range(n)] + [tuple(range(n)), tuple(reversed(range(n, 2 * n)))], s); c = lambda x, a, o=0.0: (x + 0.004 * math.sin(a * 2), (R + o) * math.cos(a), R + (R + o) * math.sin(a))
    [ball_(p, c(-0.034, TAU * i / 84, 0.0016), 0.00115 * 1.15, m, 12, 8) for i in range(84)]; [ball_(p, c(-0.020, TAU * i / 60, 0.0019), 0.0018, m, 14, 9) for i in range(60)]; [cut(p, c(-0.004, TAU * i / 66, 0.0012), 0.0015, g, (0, math.cos(TAU * i / 66), math.sin(TAU * i / 66))) for i in range(66)]; [ball_(p, c(0.013, TAU * i / 52, 0.0022), 0.0021, pearl(p), 14, 9) for i in range(52)]
    for i in range(40): a = TAU * i / 40; hoop_(p, c(0.029, a, 0.0014), 0.0030, 0.0006, m, (1, 0, 0) if i % 2 else (0.0, math.cos(a), math.sin(a)), n=16, k=6, squash=0.62)
    return dict(cam=(0.12, -0.27, 0.19), look=(0.0, 0, 0.026), lens=95, sky=0.4, sun=(215, 40, 2.4), key=(-0.25, -0.2, 0.3, 1.2, 0.16), rim=(0.3, 0.1, 0.2, 0.8, 0.12))
def chains(p):
    sheet_(p, '#bfa58e'); m = gold(p)
    for q, (x0, R, k, bend) in enumerate(((-0.058, 0.0034, 0.60, 0.012), (-0.026, 0.0062, 0.52, -0.010), (0.004, 0.0024, 0.8, 0.016), (0.030, 0.0048, 0.55, -0.012), (0.056, 0.0030, 0.75, 0.010))):
        s, L = 0.0, 0.17; n = int(L / (R * 1.32))
        for i in range(n): t = i / n; y = -0.085 + L * t; x = x0 + 0.040 * (t - 0.5) + bend * math.sin(4.2 * t + q); hoop_(p, (x, y, 0.0009 + R * (0.30 if i % 2 else 0.05)), R, R * 0.20, m, (0.95, 0.1, 0.30) if i % 2 else (0.05, 0.0, 1.0), n=18, k=7, squash=k if i % 2 else 1.0, flat=1.0)
    return dict(cam=(0.0, -0.12, 0.30), look=(0.0, 0.0, 0.0), lens=80, sky=0.4, sun=(235, 32, 2.6), key=(-0.25, 0.1, 0.25, 1.2, 0.14), rim=(0.3, 0.0, 0.2, 0.6, 0.10))
def watch(p):
    sheet_(p, '#20262f'); s = p.paint('#d9dcdf', 0.16, 1.0, name='case'); d = p.paint('#142a52', 0.22, 0.6, name='dial'); w = p.paint('#eef1f4', 0.2, 1.0, name='index'); l = p.paint('#2c2019', 0.5, coat=0.25, name='strap'); T = lambda pts: [tuple(M @ Vector(v)) for v in pts]; M = Matrix.Translation((0, 0, 0.0205)) @ Matrix.Rotation(math.radians(62), 4, 'X') @ Matrix.Rotation(math.radians(14), 4, 'Z'); have = set(bpy.data.objects)
    p.lathe('case', [[0.0, -0.0045], [0.0185, -0.0045], [0.0202, -0.002], [0.0202, 0.0022], [0.0192, 0.0036], [0.0178, 0.0040], [0.0172, 0.0030]], s, at=(0, 0, 0), n=96, angle=30); p.lathe('dial', [[0.0, 0.0026], [0.0174, 0.0026]], d, at=(0, 0, 0), n=72)
    for i in range(60):
        a = TAU * i / 60; r0, k = (0.0128, 0.00055) if i % 5 == 0 else (0.0156, 0.00014); c, q = math.cos(a), math.sin(a); V = [(c * r - q * e, q * r + c * e, z) for z in (0.0027, 0.0034 if i % 5 == 0 else 0.0029) for r, e in ((r0, -k), (0.0166, -k), (0.0166, k), (r0, k))]; p.add('index', V, [(4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], w)
    for a, L, k in ((math.radians(60), 0.0088, 0.0007), (math.radians(-54 + 180), 0.0135, 0.00052), (math.radians(-90), 0.0150, 0.00014)): c, q = math.cos(a), math.sin(a); V = [(c * r - q * e, q * r + c * e, z) for z in (0.0036, 0.0040) for r, e in ((-0.002, -k), (L, -k * 0.5), (L, k * 0.5), (-0.002, k))]; p.add('hand', V, [(4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], w)
    for y0, y1, z1 in ((0.0185, 0.052, -0.010), (-0.0185, -0.056, -0.018)): n = 14; V = [(x, y0 + (y1 - y0) * i / n, -0.0010 + (z1 + 0.001) * (i / n) ** 1.8 + dz) for dz in (0.0012, -0.0012) for i in range(n + 1) for x in (-0.0092 + 0.0016 * i / n, 0.0092 - 0.0016 * i / n)]; k = 2 * (n + 1); f = y1 > y0; F = [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(n)]; p.add('strap', V, [q if f else q[::-1] for q in F] + [(2 * i, 2 * i + 2, k + 2 * i + 2, k + 2 * i) if f else (2 * i + 2, 2 * i, k + 2 * i, k + 2 * i + 2) for i in range(n)] + [(2 * i + 3, 2 * i + 1, k + 2 * i + 1, k + 2 * i + 3) if f else (2 * i + 1, 2 * i + 3, k + 2 * i + 3, k + 2 * i + 1) for i in range(n)], l, smooth=True)
    for o in set(bpy.data.objects) - have: o.matrix_world = M @ o.matrix_world
    return dict(cam=(0.0, -0.26, 0.055), look=(0, 0, 0.022), lens=140, sky=0.25, key=(-0.20, -0.12, 0.30, 1.6, 0.16), rim=(0.22, 0.05, 0.16, 1.4, 0.10))
def stones(p):
    sheet_(p, '#121a2c', 0.35); r = random.Random(8); g = bpy.data.materials.new('diamond'); g.use_nodes = True; b = g.node_tree.nodes['Principled BSDF']; b.inputs['Transmission Weight'].default_value = 1; b.inputs['IOR'].default_value = 2.42; b.inputs['Roughness'].default_value = 0; b.inputs['Base Color'].default_value = (1, 1, 1, 1)      # (clear, as the light goes through it many times)
    for i, (x, y, s, n, k) in enumerate(((-0.026, 0.010, 0.0105, 8, 1.0), (0.004, 0.020, 0.0090, 8, 1.35), (0.030, 0.006, 0.0100, 6, 1.0), (-0.010, -0.012, 0.0092, 4, 1.25), (0.018, -0.020, 0.0082, 8, 1.7), (-0.036, -0.024, 0.0070, 8, 1.0), (0.044, -0.024, 0.0062, 8, 1.0))): t = r.uniform(0, 6); q = 0.42; cut(p, (x, y, s * 0.62), s, g, (q * math.cos(t), q * math.sin(t) - 0.35, 1), n, k)
    return dict(cam=(0.0, -0.20, 0.20), look=(0.002, -0.004, 0.005), lens=95, sky=0.45, key=(-0.16, 0.04, 0.24, 1.8, 0.07), rim=(0.18, -0.08, 0.20, 1.6, 0.05), deep=14, spp=40)
def box(p):
    sheet_(p, '#cfdbe2'); v = p.mat('velvet', tint='#223a63'); m, g = p.paint('#dfe2e4', 0.12, 1.0, name='white_gold'), stone(p); w = 0.026
    p.add('base', [(x, y, z) for z in (0.0, 0.024) for x, y in ((-w, -w), (w, -w), (w, w), (-w, w))], [(4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], v); T = Matrix.Translation((0, w, 0.024)) @ Matrix.Rotation(math.radians(72), 4, 'X'); p.add('lid', [tuple(T @ Vector(q)) for q in [(x, y, z) for z in (0.0, 0.016) for x, y in ((-w, 0), (w, 0), (w, 2 * w), (-w, 2 * w))]], [(4, 5, 6, 7), (0, 3, 2, 1), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], v)
    hoop_(p, (0, -0.002, 0.0265), 0.0098, 0.0011, m, (0, 1, 0), n=72, k=14); cut(p, (0, -0.002, 0.0415), 0.0052, g, (0, -0.35, 1)); [p.add('claw', [tuple(Vector((0, -0.002, 0.0345)) + Vector(q)) for q in ((sx * 0.0008, sy * 0.0008, 0), (sx * 0.0044, sy * 0.0044, 0.0066), (sx * 0.0044 + 0.0008, sy * 0.0044, 0.0066), (sx * 0.0008 + 0.0008, sy * 0.0008, 0))], [(0, 1, 2, 3), (3, 2, 1, 0)], m) for sx in (-1, 1) for sy in (-1, 1)]
    return dict(cam=(0.10, -0.24, 0.115), look=(0.0, 0.006, 0.034), lens=100, sky=0.6, key=(-0.2, -0.16, 0.30, 1.8, 0.12), rim=(0.22, 0.0, 0.2, 0.9, 0.08))
def layers(p): sheet_(p, '#d9c8b8'); o = p.put('show_bust_layers', 0, 0, 0, 180, tint=GOLDEN); return dict(cam=(0.10, -0.62, 0.22), look=(0.0, -0.02, 0.145), lens=110, sky=0.45, sun=(225, 38, 1.8), key=(-0.35, -0.3, 0.45, 3.0, 0.22), rim=(0.4, 0.0, 0.3, 1.6, 0.14))


# ----------------------------------------------------------------------------- glasses
def two(p, q, at=(0, 0, 0), turn=0.0): k, t, *d = q.split(); c, rough, me = TONES[t]; return pair_(p, k, p.paint(c, rough, float(me), coat=0.0 if me else 0.6, name='frame'), p.paint(DARK[d[0]], 0.04, 0.0, coat=1.0, name='dark_lens') if d else None, at=at, turn=turn, n=44)
def step_(p, x, y, w, d, h, c): p.add('step', [(a, b, z) for z in (0.0, h) for a, b in ((x - w / 2, y - d / 2), (x + w / 2, y - d / 2), (x + w / 2, y + d / 2), (x - w / 2, y + d / 2))], [(4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], p.paint(c, 0.6, name='step' + c[1:]))
HARD = dict(cam=(0.10, -0.46, 0.20), look=(0.0, 0.03, 0.020), lens=85, sky=0.5, sun=(222, 36, 3.2), key=(-0.4, -0.3, 0.5, 2.0, 0.25), rim=None)
def glasses(p):      # on three old books
    sheet_(p, '#e9e4da'); paper = p.paint('#efe6d2', 0.8, name='pages'); z = 0.0
    for w, d, h, c, t in ((0.235, 0.165, 0.031, '#c98a2e', 4), (0.215, 0.150, 0.024, '#2f5f57', -6), (0.195, 0.138, 0.020, '#27324a', 3)):
        m = p.paint(c, 0.6, name='cover' + c); x, y = w / 2, d / 2; L = [p.box('pages', -x + 0.004, -y + 0.003, z + 0.003, x - 0.004, y - 0.004, z + h - 0.003, paper), *[p.box('cover', -x, -y, q, x, y, q + 0.003, m, 0.001, 1) for q in (z, z + h - 0.003)], p.box('spine', -x, -y, z, x, -y + 0.004, z + h, m, 0.0015, 2)]; p.move(L, rz=t); z += h
    two(p, 'square black', (0.0, -0.01, z), 14); return dict(HARD, cam=(0.10, -0.62, 0.27), look=(0.0, 0.0, 0.072))
def tortoise(p): sheet_(p, '#8fc4e2'); two(p, 'round tortoise', (0, 0, 0), 24); return HARD
def sun(p): sheet_(p, '#f2c53c'); two(p, 'big black smoke', (0, 0, 0), 20); return HARD
def beach(p):
    sheet_(p, '#49b4d8'); [step_(p, x, y, 0.20, 0.16, h, '#f7f4ee') for x, y, h in ((-0.20, 0.02, 0.05), (0.0, 0.05, 0.11), (0.21, 0.0, 0.03))]; two(p, 'aviator gold green', (-0.20, -0.01, 0.05), 16); two(p, 'square black smoke', (0.0, 0.02, 0.11), 0); two(p, 'cat blush rose', (0.21, -0.03, 0.03), -18); c = (0.36, 0.16, 0.10); n = 48
    for i in range(6): p.add('ball', [(c[0] + 0.1 * math.sin(b) * math.cos(a), c[1] + 0.1 * math.sin(b) * math.sin(a), c[2] + 0.1 * math.cos(b)) for b in (math.pi * j / 20 for j in range(21)) for a in (TAU * (i + k / 8) / 6 for k in range(9))], [(j * 9 + k, (j + 1) * 9 + k, (j + 1) * 9 + k + 1, j * 9 + k + 1) for j in range(20) for k in range(8)], p.paint(('#f6f3ec', '#ef5a3c', '#f6f3ec', '#f4c23a', '#f6f3ec', '#ee7fa6')[i], 0.35, name='ball%d' % i), smooth=True)
    return dict(HARD, cam=(0.05, -1.05, 0.34), look=(0.03, 0.03, 0.075), lens=75)
def round_(p): sheet_(p, '#c22d22'); two(p, 'round gold', (0, 0, 0), 18); return HARD
def sport(p): sheet_(p, '#2b5d9e'); step_(p, 0, 0.02, 0.30, 0.2, 0.06, '#8d9298'); two(p, 'sport black orange', (0, 0.0, 0.06), 26); return dict(HARD, look=(0, 0.03, 0.075), cam=(0.10, -0.52, 0.22))
def pile(p):
    sheet_(p, '#f0c3bd'); L = ('square black', 'round tortoise', 'cat wine', 'round gold', 'square navy', 'big honey', 'rect crystal', 'aviator gold', 'square olive', 'cat blush', 'round crystal', 'rect gun')
    for i, q in enumerate(L): two(p, q, (-0.255 + 0.17 * (i % 4), -0.13 + 0.13 * (i // 4), 0.0), 8 * (-1) ** (i // 4 + i))
    return dict(HARD, cam=(0.0, -0.75, 0.95), look=(0.0, 0.03, 0.0), lens=75)
def case(p): sheet_(p, '#5f8f6d'); n = 24; prof = [(0.082 * math.copysign(abs(math.cos(t)) ** 0.5, math.cos(t)), 0.036 * math.copysign(abs(math.sin(t)) ** 0.6, math.sin(t))) for t in (TAU * i / 40 for i in range(40))]; V = [(x * k, 0.07 + y * k, z) for z, k in ((0.0, 0.94), (0.008, 1.0), (0.030, 1.0), (0.044, 0.90), (0.048, 0.70)) for x, y in prof]; p.add('case', V, [(j * 40 + i, j * 40 + (i + 1) % 40, (j + 1) * 40 + (i + 1) % 40, (j + 1) * 40 + i) for j in range(4) for i in range(40)] + [tuple(range(160, 200))], p.mat('leather', tint='#8a4a26'), smooth=True); two(p, 'square crystal', (0.0, -0.035, 0), -14); return HARD
def red(p): sheet_(p, '#e2563a'); p.add('post', [(0.06 * math.cos(TAU * i / 48), 0.02 + 0.06 * math.sin(TAU * i / 48), z) for z in (0.0, 0.10) for i in range(48)], [(i, (i + 1) % 48, 48 + (i + 1) % 48, 48 + i) for i in range(48)] + [tuple(range(48, 96))], p.paint('#f3c64a', 0.6, name='post'), smooth=False); two(p, 'square navy', (0, 0.0, 0.10), 16); return dict(HARD, look=(0, 0.03, 0.095), cam=(0.10, -0.56, 0.24))


SHEETS = dict(ads_jewel=(rings, pearls, hoops, bracelets, chains, watch, stones, box, layers), ads_optic=(glasses, tortoise, sun, beach, round_, sport, pile, case, red))
def make(name, only=()):      # only: just these pictures anew, the others as they lie there from the last time (ADS_TMP)
    from PIL import Image
    import json, os, pathlib, tempfile
    d = kit.LIB / 'mats' / name; d.mkdir(parents=True, exist_ok=True); S = Image.new('RGB', (3 * SIZE, 3 * SIZE)); T = pathlib.Path(os.environ.get('ADS_TMP') or tempfile.gettempdir()); T.mkdir(parents=True, exist_ok=True)
    left = int(os.environ.get('ADS_N', 99))      # (so many at a time, where the machine is shared)
    for i, f in enumerate(SHEETS[name]):
        o = T / ('%s_%d.png' % (name, i))
        if not o.exists() or f.__name__ in only:
            if not left: return
            take(f, o); left -= 1; print(name, i, f.__name__, flush=True)
        S.paste(Image.open(o).convert('RGB').resize((SIZE, SIZE)), ((i % 3) * SIZE, (i // 3) * SIZE))
    S.save(d / 'color.jpg', quality=93); S.resize((256, 256), Image.LANCZOS).save(d / 'look.jpg'); (d / 'meta.json').write_text(json.dumps(dict(size=1, what='nine pictures of goods for the walls of jewelers and opticians', source='made by tools/rooms/props/ads.py', license='own')))
if __name__ == '__main__': A = sys.argv[1:]; [make(q, A) for q in ([a for a in A if a in SHEETS] or SHEETS)]
