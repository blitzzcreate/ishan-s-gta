# fittings.py [name ...]: what hangs on the walls and ceilings of every place: switches, outlets, signs, sprinklers, vents, cameras. Modelled here. Things for the wall have their back on y = 0, things for the ceiling hang below z = 0
from plib import *
from PIL import Image, ImageDraw, ImageFont
FONT = '/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf'
WHITE, CREAM, BLACK, GRAY = '#eceae5', '#e4dfd3', '#17181a', '#8d8f91'


def plate(p, w, h, t, m, r=0.008, bevel=0.0018, y=0.0, x=0.0, z=0.0, name='plate', seg=2):      # a plate on the wall: w wide, h high, t thick, its back at y
    o = p.slab(name, w, h, t, m, r=r, n=5, bevel=bevel, seg=seg); p.move(o, rx=90); return p.move(o, x=x, y=y, z=z)

def screw(p, x, y, z, m, r=0.0032): p.move(p.lathe('sc', [[r, 0], [r, 0.0006], [r * 0.6, 0.0012], [0, 0.0013]], m, n=10), rx=90, x=x, y=y, z=z); p.move(p.box('sl', -r * 0.8, -0.0003, 0.0012, r * 0.8, 0.0003, 0.00145, p.paint('#55534e', 0.6)), rx=90, ry=20, x=x, y=y, z=z)

def switch(n, gangs=2):
    p = P(n); m = p.paint(WHITE, 0.35); w = 0.070 + 0.046 * (gangs - 1); plate(p, w, 0.114, 0.0055, m, r=0.006)
    for g in range(gangs):
        x = (g - (gangs - 1) / 2) * 0.046; plate(p, 0.0345, 0.068, 0.0008, p.paint('#8f8d88', 0.8), r=0.002, bevel=0, y=-0.0053, x=x); o = plate(p, 0.0325, 0.066, 0.0030, m, r=0.0022, bevel=0.0007); p.move(o, rx=(3.2 if g % 2 else -3.2)); p.move(o, x=x, y=-0.0058)
        for s in (-1, 1): screw(p, x, -0.0055, s * 0.0485, m)
    p.save('light switch, two rockers' if gangs == 2 else 'light switch', solid=None, at='wall')
def switch_one(n): switch(n, 1)

def outlet(n):
    p = P(n); m = p.paint(WHITE, 0.35); dk = p.paint('#1b1a19', 0.8); plate(p, 0.070, 0.114, 0.0055, m, r=0.006); plate(p, 0.0345, 0.068, 0.0008, p.paint('#8f8d88', 0.8), r=0.002, bevel=0, y=-0.0053); plate(p, 0.0325, 0.066, 0.0026, m, r=0.0022, bevel=0.0007, y=-0.0055)
    for s in (-1, 1):
        z = s * 0.0175
        for x, h in ((-0.0063, 0.0082), (0.0063, 0.0066)): plate(p, 0.0022, h, 0.0002, dk, r=0.0004, bevel=0, y=-0.0081, x=x, z=z + 0.0025)
        o = p.disk('gr', 0.0026, 0.0002, dk, n=12, bevel=0); p.move(o, rx=90); p.move(o, y=-0.0081, z=z - 0.0068)
    for s in (-1, 1): screw(p, 0, -0.0055, s * 0.0485, m)
    p.save('wall outlet', solid=None, at='wall')

def outlet_floor(n): p = P(n); b = p.mat('brass', slot='metal'); p.lathe('r', [[0, 0], [0.058, 0], [0.056, 0.003], [0.050, 0.0042], [0, 0.0042]], b, n=36); [p.box('s', x - 0.018, -0.001, 0.0042, x + 0.018, 0.001, 0.0046, p.paint('#3a2f1c', 0.7)) for x in (-0.024, 0.024)]; p.save('brass floor outlet', solid=None, at='table')

def text(p, s, size, m, x=0, y=0, z=0, depth=0.0006, font=FONT, align='CENTER', stand=True):      # letters as shapes; stand: upright on a wall
    cu = bpy.data.curves.new('t', 'FONT'); cu.body = s; cu.size = size; cu.extrude = depth / 2; cu.align_x = align; cu.align_y = 'CENTER'; cu.resolution_u = 3; cu.font = bpy.data.fonts.load(font, check_existing=True); o = bpy.data.objects.new('t', cu); p.sc.collection.objects.link(o); dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); bpy.data.objects.remove(o); q = bpy.data.objects.new('text', me); p.col['shell'].objects.link(q); me.materials.clear(); me.materials.append(m); p.uv(q); me.polygons.foreach_set('use_smooth', [False] * len(me.polygons))
    if stand: p.move(q, rx=90)
    return p.move(q, x=x, y=y, z=z)

def thermostat(n):
    p = P(n); plate(p, 0.116, 0.116, 0.004, p.paint(WHITE, 0.4), r=0.012); plate(p, 0.092, 0.092, 0.021, p.paint(WHITE, 0.3), r=0.014, bevel=0.004, seg=3, y=-0.004); plate(p, 0.074, 0.074, 0.0008, p.paint('#101214', 0.12), r=0.008, bevel=0, y=-0.0249); text(p, '70', 0.036, p.glow('#dfe9ee', 1.6), y=-0.0260, z=0.006); text(p, 'HEAT', 0.008, p.glow('#e8a25c', 1.4), y=-0.0260, z=-0.022); p.save('thermostat', solid=None, at='wall')

def exit_sign(n, color='#ff3b28'):
    p = P(n); m = p.paint(WHITE, 0.45); plate(p, 0.305, 0.195, 0.042, m, r=0.010, bevel=0.005, seg=3); plate(p, 0.275, 0.165, 0.0006, p.paint('#f3f1ec', 0.55), r=0.004, bevel=0, y=-0.0419); g = p.glow(color, 3.2); text(p, 'EXIT', 0.168, g, y=-0.0430, depth=0.0004); 
    for s in (-1, 1): h = p.lathe('eye', [[0.0, 0.034], [0.022, 0.034], [0.030, 0.026], [0.032, 0.0], [0.030, -0.004], [0.0, -0.004]], m, n=20); p.move(h, rx=62, x=s * 0.105, y=-0.030, z=0.118); q = p.lathe('lens', [[0.0, 0.0365], [0.018, 0.0345], [0.0225, 0.0335]], p.paint('#dfe3e4', 0.08), n=18); p.move(q, rx=62, x=s * 0.105, y=-0.030, z=0.118)
    p.box('bar', -0.12, -0.036, 0.0965, 0.12, -0.010, 0.106, m, 0.003); p.save('lit exit sign with two emergency lamps', solid=None, at='wall')
def exit_sign_hung(n):
    p = P(n); m = p.paint(WHITE, 0.45); g = p.glow('#ff3b28', 3.2); p.lathe('can', [[0, 0], [0.055, 0], [0.055, -0.010], [0.045, -0.018], [0, -0.018]], m, n=24); p.pipe('rod', [(0, 0, -0.01), (0, 0, -0.10)], 0.006, m, 8, res=1); o = p.slab('b', 0.305, 0.195, 0.044, m, r=0.010, n=4, bevel=0.005, seg=3, at=(0, 0, -0.022)); p.move(o, rx=90, z=-0.1975)
    text(p, 'EXIT', 0.168, g, y=-0.0226, z=-0.1975, depth=0.0004); t = text(p, 'EXIT', 0.168, g, depth=0.0004); p.move(t, rz=180, y=0.0226, z=-0.1975); p.save('lit exit sign hanging from the ceiling, seen from both sides', solid=None, at='ceiling')

def sprinkler(n):
    p = P(n); c = p.paint('#c9c9c6', 0.22, 1.0); w = p.paint(WHITE, 0.4); p.lathe('ros', [[0.0, 0], [0.036, 0.0], [0.035, -0.003], [0.024, -0.007], [0.012, -0.009], [0, -0.009]], w, n=28); p.lathe('body', [[0.0095, -0.006], [0.0095, -0.018], [0.012, -0.018], [0.012, -0.025], [0.0065, -0.026], [0, -0.026]], c, n=12)
    for s in (-1, 1): p.bar('arm', [(s * 0.009, 0, -0.024), (s * 0.014, 0, -0.034), (s * 0.012, 0, -0.045), (s * 0.003, 0, -0.053)], [[0.004, 0.0045]] * 4, c, n=6, res=2)
    p.lathe('bulb', [[0, -0.026], [0.0022, -0.028], [0.0026, -0.036], [0.0020, -0.046], [0, -0.048]], p.paint('#c0281c', 0.08), n=8); p.lathe('scr', [[0.0032, -0.047], [0.0038, -0.053], [0, -0.056]], c, n=8); V, F = [], []; k = 24
    for i in range(k * 2): a = i / (k * 2) * 2 * math.pi; r = 0.0145 if i % 2 else 0.0100; V += [(r * math.cos(a), r * math.sin(a), -0.0552 - (0.0014 if i % 2 else 0)), (r * math.cos(a), r * math.sin(a), -0.0562 - (0.0014 if i % 2 else 0))]
    V += [(0, 0, -0.0550), (0, 0, -0.0562)]; m = len(V)
    for i in range(k * 2): j = (i + 1) % (k * 2); F += [(2 * i, 2 * j, m - 2), (2 * j + 1, 2 * i + 1, m - 1), (2 * i, 2 * i + 1, 2 * j + 1, 2 * j)]
    p.add('defl', V, F, c); p.save('ceiling sprinkler', solid=None, at='ceiling')

def smoke_detector(n):
    p = P(n); m = p.paint(WHITE, 0.45); d = p.paint('#5f5e5b', 0.8); p.lathe('b', [[0, 0], [0.070, 0], [0.071, -0.004], [0.069, -0.014], [0.0665, -0.016]], m, n=40); p.lathe('slot', [[0.0655, -0.015], [0.0635, -0.023]], d, n=40); p.lathe('cap', [[0.066, -0.0225], [0.0665, -0.026], [0.062, -0.034], [0.050, -0.040], [0.025, -0.0435], [0, -0.044]], m, n=40)
    for i in range(24): a = i / 24 * 2 * math.pi; o = p.box('rib', 0.0610, -0.0011, -0.0232, 0.0672, 0.0011, -0.0150, m); p.move(o, rz=i * 15)
    p.lathe('led', [[0.0018, -0.0385], [0.0016, -0.0398], [0, -0.0402]], p.glow('#ff4030', 3), at=(0.046, 0, 0), n=8); p.lathe('btn', [[0.010, -0.0428], [0.0095, -0.0448], [0, -0.0452]], m, n=16); p.save('ceiling smoke detector', solid=None, at='ceiling')

def vent(n):      # a square diffuser: frames stepped one in the other
    p = P(n); m = p.paint(WHITE, 0.45); dk = p.paint('#2a2a2a', 0.9)
    def ring(a, b, z0, z1, name='r'): V = [(sx * r, sy * r, z) for r, z in ((a, z0), (b, z1)) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; o = p.add(name, V, [(i, i + 4, (i + 1) % 4 + 4, (i + 1) % 4) for i in range(4)], m); return o
    p.box('frame', -0.298, -0.298, -0.006, 0.298, 0.298, 0.0, m, 0.0015, 1); q = p.box('hole', -0.262, -0.262, -0.0064, 0.262, 0.262, -0.0060, dk)
    for a, b in ((0.262, 0.222), (0.205, 0.165), (0.148, 0.108), (0.091, 0.051)): ring(a, b, -0.0066, 0.022 - 0.0066 - 0.030); 
    for a, b in ((0.262, 0.222), (0.205, 0.165), (0.148, 0.108), (0.091, 0.051)):
        for s in (-1, 1): p.box('lip', -a, s * a - 0.0015, -0.0100, a, s * a + 0.0015, -0.0062, m); p.box('lip', s * a - 0.0015, -a, -0.0100, s * a + 0.0015, a, -0.0062, m)
    p.box('c', -0.040, -0.040, -0.0155, 0.040, 0.040, -0.0125, m, 0.001, 1); p.save('square ceiling air diffuser 0.6', solid=None, at='ceiling')

def vent_round(n):
    p = P(n); m = p.paint(WHITE, 0.45); p.lathe('dark', [[0, -0.002], [0.16, -0.002]], p.paint('#242424', 0.9), n=40)
    for r0, r1, z0, z1 in ((0.200, 0.150, 0.0, -0.030), (0.142, 0.098, -0.012, -0.040), (0.090, 0.050, -0.022, -0.048)): p.lathe('cone', [[r1, z0], [r1 + (r0 - r1) * 0.45, z0 - 0.010 - 0.4 * (z0 - z1) * 0], [r0 - 0.004, z1 + 0.003], [r0, z1], [r0 - 0.003, z1 - 0.0015], [r1 + (r0 - r1) * 0.42, z0 - 0.0125], [r1 - 0.001, z0 - 0.002]], m, n=48, angle=60)
    p.lathe('mid', [[0, -0.052], [0.040, -0.050], [0.043, -0.047], [0.034, -0.036], [0, -0.034]], m, n=32); p.save('round ceiling air diffuser 0.4', solid=None, at='ceiling')

def vent_wall(n, w=0.5, h=0.25):
    p = P(n); m = p.paint(WHITE, 0.45); dk = p.paint('#1f1f1f', 0.9); plate(p, w - 0.03, h - 0.03, 0.0005, dk, r=0, bevel=0, y=-0.0005)
    for a, b, c, d in ((-w / 2, h / 2 - 0.024, w / 2, h / 2), (-w / 2, -h / 2, w / 2, -h / 2 + 0.024), (-w / 2, -h / 2 + 0.024, -w / 2 + 0.024, h / 2 - 0.024), (w / 2 - 0.024, -h / 2 + 0.024, w / 2, h / 2 - 0.024)): p.box('fr', a, -0.012, b, c, 0, d, m, 0.0015, 1)
    k = int((h - 0.05) / 0.014)
    for i in range(k): z = -h / 2 + 0.031 + i * (h - 0.062) / (k - 1); o = p.box('bl', -w / 2 + 0.022, -0.0065, -0.0006, w / 2 - 0.022, 0.0065, 0.0006, m); p.move(o, rx=38); p.move(o, y=-0.0075, z=z)
    p.save('wall air grille 0.5 x 0.25', solid=None, at='wall')
def vent_floor(n):
    p = P(n); m = p.mat('steel_black', slot='metal'); p.box('b', -0.15, -0.06, 0, 0.15, 0.06, 0.0025, m, 0.001, 1); [p.box('s', -0.13 + i * 0.0105, -0.045, 0.0025, -0.1265 + i * 0.0105, 0.045, 0.0030, p.paint('#050505', 0.95)) for i in range(25)]; p.save('floor register 0.3 x 0.12', solid=None, at='table')

def speaker(n):
    p = P(n); m = p.paint(BLACK, 0.5); o = p.slab('box', 0.16, 0.13, 0.24, m, r=0.018, n=5, bevel=0.006, seg=3, along='z'); g = p.slab('gr', 0.146, 0.006, 0.226, p.mat('canvas', tint='#1c1c1d', rough=0.9), r=0.002, n=2, bevel=0.0015, at=(0, -0.0655, 0.007), along='z'); [p.move(q, rx=14, about=(0, 0, 0.12)) for q in (o, g)]; [p.move(q, y=-0.135, z=-0.12) for q in (o, g)]
    p.box('pl', -0.035, -0.006, -0.05, 0.035, 0, 0.05, m, 0.002); p.bar('arm', [(0, -0.004, 0), (0, -0.05, 0), (0, -0.09, 0.0)], 0.018, m, n=8, res=1); p.save('wall speaker, tilted down', solid=None, at='wall')
def speaker_ceiling(n):
    p = P(n); m = p.paint(WHITE, 0.45); p.lathe('rim', [[0.103, -0.002], [0.106, -0.005], [0.114, -0.004], [0.116, 0.0]], m, n=48); d, k = p.paint('#8b8a86', 0.8), 0
    p.lathe('mesh', [[0.0, -0.0062], [0.06, -0.0055], [0.1035, -0.0025]], p.paint('#d9d7d2', 0.6), n=48)
    for k in range(9): r = 0.012 + k * 0.0105; z = -0.0063 + (r / 0.1035) ** 2 * 0.0036; p.lathe('g', [[r - 0.0012, z - 0.0001], [r + 0.0012, z - 0.0001]], d, n=40)
    p.save('round ceiling speaker', solid=None, at='ceiling')

def camera_dome(n):
    p = P(n); m = p.paint(WHITE, 0.4); p.lathe('b', [[0, 0], [0.055, 0], [0.056, -0.004], [0.055, -0.026], [0.050, -0.032], [0.0415, -0.034]], m, n=40); p.lathe('dome', [[0.041, -0.033], [0.0405, -0.040], [0.037, -0.052], [0.029, -0.063], [0.016, -0.070], [0, -0.0725]], p.paint('#0b0c0e', 0.04), n=32); p.save('small ceiling camera', solid=None, at='ceiling')

def coat_hook(n):
    p = P(n); b = p.mat('brass', slot='metal'); plate(p, 0.022, 0.075, 0.004, b, r=0.010, bevel=0.0012); p.bar('up', [(0, -0.002, 0.012), (0, -0.030, 0.010), (0, -0.056, 0.030), (0, -0.064, 0.056)], [[0.012, 0.010], [0.010, 0.009], [0.009, 0.008], [0.008, 0.007]], b, n=10); p.bar('dn', [(0, -0.002, -0.015), (0, -0.022, -0.030), (0, -0.038, -0.022), (0, -0.041, -0.006)], [[0.011, 0.009], [0.009, 0.008], [0.008, 0.007], [0.007, 0.0065]], b, n=10)
    for q in ((0, -0.064, 0.060), (0, -0.041, -0.003)): s = p.lathe('ball', [[0, -0.009], [0.006, -0.007], [0.009, 0], [0.006, 0.007], [0, 0.009]], b, n=14); p.move(s, x=q[0], y=q[1], z=q[2])
    for z in (0.028, -0.028): screw(p, 0, -0.004, z, b)
    p.save('brass coat hook', solid=None, at='wall')
def coat_hooks(n):
    p = P(n); w, b = p.mat('wood_oak', tint='#80593c', slot='wood'), p.mat('steel_black', slot='metal'); o = p.box('board', -0.45, -0.018, -0.055, 0.45, 0, 0.055, w, 0.004); p.grain(o, 'x')
    for i in range(5):
        x = (i - 2) * 0.18; plate(p, 0.026, 0.07, 0.003, b, r=0.008, bevel=0.001, y=-0.018, x=x); p.bar('hk', [(x, -0.020, 0.018), (x, -0.052, 0.012), (x, -0.074, 0.030), (x, -0.078, 0.052)], [[0.012, 0.009], [0.011, 0.008], [0.010, 0.007], [0.010, 0.007]], b, n=8); p.bar('h2', [(x, -0.020, -0.014), (x, -0.040, -0.030), (x, -0.054, -0.022), (x, -0.056, -0.008)], [[0.010, 0.008], [0.009, 0.007], [0.008, 0.006], [0.008, 0.006]], b, n=8)
    p.save('board with five hooks', solid=None, at='wall')

def extinguisher(n):
    p = P(n); red = p.paint('#b3160f', 0.22, coat=0.6); k = p.paint('#141414', 0.45); s = p.mat('steel_brushed'); R = 0.064; z0 = 0.0
    p.lathe('cyl', [[0, 0.004], [R - 0.012, 0.0], [R - 0.004, 0.004], [R, 0.014], [R, 0.345], [R - 0.004, 0.368], [R - 0.020, 0.392], [0.026, 0.408], [0.019, 0.418], [0.019, 0.430], [0, 0.430]], red, n=36); p.lathe('neck', [[0.021, 0.426], [0.021, 0.440], [0.015, 0.443], [0.015, 0.470], [0.010, 0.474], [0, 0.474]], s, n=16)
    p.bar('hd1', [(0, 0.012, 0.468), (0, -0.03, 0.476), (0, -0.075, 0.470), (0, -0.115, 0.452)], [[0.022, 0.006], [0.024, 0.006], [0.022, 0.005], [0.018, 0.005]], k, up=(0, 0, 1), n=8); p.bar('hd2', [(0, 0.012, 0.482), (0, -0.03, 0.502), (0, -0.075, 0.516), (0, -0.118, 0.522)], [[0.022, 0.006], [0.024, 0.006], [0.022, 0.005], [0.018, 0.005]], k, up=(0, 0, 1), n=8)
    g = p.lathe('ga', [[0, 0], [0.017, 0], [0.018, 0.003], [0.018, 0.011], [0.016, 0.013], [0, 0.013]], s, n=20); p.move(g, ry=90, x=0.013, y=0, z=0.456); f = p.lathe('gf', [[0.0155, 0.0132], [0, 0.0132]], p.paint('#e9e7e0', 0.3), n=20); p.move(f, ry=90, x=0.013, y=0, z=0.456); q = p.box('gn', -0.0010, 0, 0.0134, 0.0010, 0.012, 0.0137, p.paint('#1a1a1a', 0.5)); p.move(q, ry=90, rx=30, x=0.013, z=0.456)
    p.pipe('hose', [(-0.013, 0, 0.456), (-0.05, -0.01, 0.462), (-0.082, -0.02, 0.42), (-0.080, -0.02, 0.30), (-0.076, -0.018, 0.16)], 0.0085, k, 10); p.lathe('noz', [[0.0095, 0.13], [0.013, 0.095], [0.019, 0.04], [0.021, 0.035], [0.017, 0.035], [0.010, 0.10]], k, at=(-0.076, -0.018, 0.0), n=16); r = p.lathe('ring', [[0.0125, 0], [0.0142, 0.0016], [0.0159, 0], [0.0142, -0.0016], [0.0125, 0]], s, n=16); p.move(r, ry=90, rz=20, x=0.024, y=-0.02, z=0.488)
    W, H = 512, 384; im = Image.new('RGB', (W, H), '#eceae4'); d = ImageDraw.Draw(im); F = lambda z: ImageFont.truetype(FONT, z); d.rectangle((0, 0, W, 62), fill='#b3160f'); d.text((W / 2, 31), 'FIRE EXTINGUISHER', font=F(40), fill='#ffffff', anchor='mm')
    for i, t in enumerate(('1  PULL PIN', '2  AIM AT BASE OF FIRE', '3  SQUEEZE HANDLE', '4  SWEEP SIDE TO SIDE')): d.text((24, 92 + i * 42), t, font=F(27), fill='#222222', anchor='lm')
    for i, (c, t) in enumerate((('#2e7d3a', 'A'), ('#c33024', 'B'), ('#2456a4', 'C'))): d.rounded_rectangle((60 + i * 140, 268, 160 + i * 140, 360), 10, fill=c); d.text((110 + i * 140, 314), t, font=F(64), fill='#ffffff', anchor='mm')
    m = p.pics('label', im, rough=Image.new('L', (8, 8), 90)); a0, a1, n_ = -150, -30, 16; V, Fc = [], []
    for i in range(n_ + 1): a = (a0 + (a1 - a0) * i / n_) * D2R; V += [((R + 0.0004) * math.cos(a), (R + 0.0004) * math.sin(a), z) for z in (0.13, 0.13 + 0.10 * 1.0)]
    for i in range(n_): Fc.append((2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1))
    o = p.add('label', V, Fc, m, smooth=True, uv=False); u = o.data.uv_layers.new(name='uv'); [setattr(u.data[l.index], 'uv', ((l.vertex_index // 2) / n_, l.vertex_index % 2)) for l in o.data.loops]
    p.box('br', -0.022, 0.058, 0.28, 0.022, 0.074, 0.46, s, 0.002); p.box('br2', -0.012, 0.0, 0.452, 0.012, 0.070, 0.458, s, 0.001, 1); [p.move(o, y=-0.074, z=-0.25) for o in p.all()]
    p.save('fire extinguisher on its bracket (origin at the wall, middle of it: hang it at 0.95)', solid=None, at='wall')

def hand_dryer(n):
    p = P(n); m = p.mat('steel_brushed', slot='metal'); o = p.slab('b', 0.28, 0.17, 0.30, m, r=0.05, n=8, bevel=0.02, seg=4, along='z'); p.move(o, y=-0.080, z=-0.15); p.box('sl', -0.07, -0.150, -0.1512, 0.07, -0.090, -0.1490, p.paint('#0c0c0c', 0.9)); plate(p, 0.05, 0.05, 0.001, p.paint('#16181a', 0.2), r=0.024, bevel=0, y=-0.1648, z=-0.03); q = p.lathe('l', [[0, 0], [0.003, 0], [0, 0.001]], p.glow('#5bc2ff', 3), n=8); p.move(q, rx=90, y=-0.1658, z=-0.03); p.save('hand dryer', solid=None, at='wall')

def tv(n, w=1.23, h=0.71):
    p = P(n); k = p.paint('#0d0d0e', 0.3); o = p.box('body', -w / 2, -0.062, -h / 2, w / 2, -0.036, h / 2, k, 0.003, 2); p.box('back', -w * 0.33, -0.038, -h * 0.38, w * 0.33, 0, h * 0.20, p.paint('#151516', 0.6), 0.01); s = p.add('screen', [(-w / 2 + 0.008, -0.0626, -h / 2 + 0.014), (w / 2 - 0.008, -0.0626, -h / 2 + 0.014), (w / 2 - 0.008, -0.0626, h / 2 - 0.008), (-w / 2 + 0.008, -0.0626, h / 2 - 0.008)], [(0, 1, 2, 3)], p.slot('screen', w - 0.016, h - 0.022, rough=0.12, glow=1), uv=False); u = s.data.uv_layers.new(name='uv'); [setattr(u.data[i], 'uv', q) for i, q in enumerate(((0, 0), (1, 0), (1, 1), (0, 1)))]
    p.save('television 55 in on the wall (slot screen)', solid=None, at='wall')

def framed(p, w, h, slot, frame, fw=0.022, fd=0.024, mat=0.055, glass=True):      # a picture in its frame on the wall
    for a, b, c, d in ((-w / 2, h / 2 - fw, w / 2, h / 2), (-w / 2, -h / 2, w / 2, -h / 2 + fw), (-w / 2, -h / 2 + fw, -w / 2 + fw, h / 2 - fw), (w / 2 - fw, -h / 2 + fw, w / 2, h / 2 - fw)): o = p.box('fr', a, -fd, b, c, 0, d, frame, 0.0012, 1); p.grain(o)
    iw, ih = w - 2 * fw, h - 2 * fw; q = lambda x0, z0, x1, z1, y, m, n: (lambda s: ([setattr(s.data.uv_layers.new(name='uv').data[i], 'uv', c) for i, c in enumerate(((0, 0), (1, 0), (1, 1), (0, 1)))], s)[1])(p.add(n, [(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)], [(0, 1, 2, 3)], m, uv=False))
    if mat:
        mm = p.paint('#f1eee6', 0.85); d = 0.0018
        for a, b, c, e in ((-iw / 2, ih / 2 - mat, iw / 2, ih / 2), (-iw / 2, -ih / 2, iw / 2, -ih / 2 + mat), (-iw / 2, -ih / 2 + mat, -iw / 2 + mat, ih / 2 - mat), (iw / 2 - mat, -ih / 2 + mat, iw / 2, ih / 2 - mat)): p.box('mat', a, -0.0105, b, c, -0.0105 + d, e, mm)
    q(-iw / 2 + mat, -ih / 2 + mat, iw / 2 - mat, ih / 2 - mat, -0.0088, p.slot(slot, iw - 2 * mat, ih - 2 * mat, rough=0.25 if glass else 0.7), 'pic')
def picture_frame(n): p = P(n); framed(p, 0.5, 0.7, 'art1', p.paint('#17161a', 0.4)); p.save('black frame 0.5 x 0.7 (slot art1)', solid=None, at='wall')
def picture_frame_wide(n): p = P(n); framed(p, 0.9, 0.6, 'art2', p.paint('#17161a', 0.4), mat=0.06); p.save('black frame 0.9 x 0.6 (slot art2)', solid=None, at='wall')
def picture_frame_oak(n): p = P(n); framed(p, 0.6, 0.6, 'art3', p.mat('wood_oak', tint='#c9a27a', slot='wood'), fw=0.018, mat=0.07); p.save('oak frame 0.6 x 0.6 (slot art3)', solid=None, at='wall')
def picture_small(n): p = P(n); framed(p, 0.24, 0.32, 'art5', p.paint('#17161a', 0.4), fw=0.014, fd=0.018, mat=0.03); p.save('small black frame 0.24 x 0.32 (slot art5)', solid=None, at='wall')
def canvas_big(n):
    p = P(n); w, h = 1.4, 1.0; o = p.box('b', -w / 2, -0.034, -h / 2, w / 2, 0, h / 2, p.mat('linen', tint='#e9e4d8'), 0.0025); s = p.add('pic', [(-w / 2 + 0.0022, -0.0344, -h / 2 + 0.0022), (w / 2 - 0.0022, -0.0344, -h / 2 + 0.0022), (w / 2 - 0.0022, -0.0344, h / 2 - 0.0022), (-w / 2 + 0.0022, -0.0344, h / 2 - 0.0022)], [(0, 1, 2, 3)], p.slot('art6', w, h, rough=0.75), uv=False); u = s.data.uv_layers.new(name='uv'); [setattr(u.data[i], 'uv', q) for i, q in enumerate(((0, 0), (1, 0), (1, 1), (0, 1)))]
    p.save('canvas 1.4 x 1.0 (slot art6)', solid=None, at='wall')

def mirror(p, w, h, frame, fw=0.02, fd=0.025, m=None):
    for a, b, c, d in ((-w / 2, h / 2 - fw, w / 2, h / 2), (-w / 2, -h / 2, w / 2, -h / 2 + fw), (-w / 2, -h / 2 + fw, -w / 2 + fw, h / 2 - fw), (w / 2 - fw, -h / 2 + fw, w / 2, h / 2 - fw)): o = p.box('fr', a, -fd, b, c, 0, d, frame, 0.0015, 1); p.grain(o)
    p.box('gl', -w / 2 + fw * 0.8, -0.010, -h / 2 + fw * 0.8, w / 2 - fw * 0.8, -0.006, h / 2 - fw * 0.8, m or silver(p))
def silver(p): m = p.paint('#e8ebea', 0.015, 1.0, name='mirror'); r = json.loads(m['room']); r['mirror'] = 1; m['room'] = json.dumps(r); return m
def mirror_wall(n): p = P(n); mirror(p, 0.6, 1.8, p.mat('steel_black', slot='metal')); p.save('wall mirror 0.6 x 1.8', solid=None, at='wall', mirror=[0, -0.0105, 0, 0.568, 1.768])
def mirror_full(n):
    p = P(n); w = p.mat('wood_oak', tint='#c9a27a', slot='wood'); mirror(p, 0.6, 1.7, w, fw=0.032, fd=0.03); b = p.box('bk', -0.27, -0.004, -0.82, 0.27, 0.002, 0.82, p.paint('#8c7a64', 0.8)); [p.move(o, z=0.86) for o in p.all()]; p.bar('leg', [(0, 0.006, 1.45), (0, 0.36, 0.0)], [[0.05, 0.022], [0.05, 0.022]], w, res=1, n=8, round_=0.1)
    p.save('standing mirror 0.6 x 1.7', solid=[[-0.3, -0.05, 0.3, 0.36, 1.7]])
def mirror_round(n):
    p = P(n); b = p.mat('brass', slot='metal'); o = p.lathe('f', [[0.335, 0.0], [0.350, 0.0], [0.352, 0.004], [0.352, 0.022], [0.349, 0.025], [0.340, 0.025], [0.338, 0.010]], b, n=72); g = p.lathe('g', [[0.339, 0.011], [0, 0.011]], silver(p), n=72); [p.move(q, rx=90) for q in (o, g)]; p.save('round mirror 0.7, brass rim', solid=None, at='wall', mirror=[0, -0.011, 0, 0.676, 0.676])

def chalkboard_frame(n):
    p = P(n); w, h = 1.2, 0.8; f = p.mat('wood_oak', tint='#80593c', slot='wood')
    for a, b, c, d in ((-w / 2, h / 2 - 0.045, w / 2, h / 2), (-w / 2, -h / 2, w / 2, -h / 2 + 0.045), (-w / 2, -h / 2 + 0.045, -w / 2 + 0.045, h / 2 - 0.045), (w / 2 - 0.045, -h / 2 + 0.045, w / 2, h / 2 - 0.045)): p.grain(p.box('fr', a, -0.024, b, c, 0, d, f, 0.003))
    s = p.add('board', [(-w / 2 + 0.04, -0.012, -h / 2 + 0.04), (w / 2 - 0.04, -0.012, -h / 2 + 0.04), (w / 2 - 0.04, -0.012, h / 2 - 0.04), (-w / 2 + 0.04, -0.012, h / 2 - 0.04)], [(0, 1, 2, 3)], p.slot('board', w - 0.08, h - 0.08, rough=0.85), uv=False); u = s.data.uv_layers.new(name='uv'); [setattr(u.data[i], 'uv', q) for i, q in enumerate(((0, 0), (1, 0), (1, 1), (0, 1)))]
    p.save('framed blackboard 1.2 x 0.8 (slot board)', solid=None, at='wall')
def menu_board(n):
    p = P(n); w, h = 1.0, 0.6; p.box('b', -w / 2, -0.045, -h / 2, w / 2, 0, h / 2, p.mat('steel_black', slot='metal'), 0.003); s = p.add('board', [(-w / 2 + 0.012, -0.0456, -h / 2 + 0.012), (w / 2 - 0.012, -0.0456, -h / 2 + 0.012), (w / 2 - 0.012, -0.0456, h / 2 - 0.012), (-w / 2 + 0.012, -0.0456, h / 2 - 0.012)], [(0, 1, 2, 3)], p.slot('board', w - 0.024, h - 0.024, rough=0.3, glow=1), uv=False); u = s.data.uv_layers.new(name='uv'); [setattr(u.data[i], 'uv', q) for i, q in enumerate(((0, 0), (1, 0), (1, 1), (0, 1)))]
    p.save('lit menu board 1.0 x 0.6 (slot board)', solid=None, at='wall')

def clock(n):
    p = P(n); k = p.mat('steel_black', slot='metal'); f = p.lathe('rim', [[0.150, 0], [0.163, 0], [0.165, 0.004], [0.165, 0.032], [0.162, 0.036], [0.154, 0.036], [0.152, 0.014]], k, n=56); d = p.lathe('face', [[0.153, 0.013], [0, 0.013]], p.paint('#f0ede5', 0.5), n=56); ink = p.paint('#1a1a1a', 0.5); L = [f, d]
    for i in range(60):
        a = i * 6 * D2R; big = i % 5 == 0; o = p.box('t', -0.0028 if big else -0.0009, 0.118 if big else 0.132, 0.0132, 0.0028 if big else 0.0009, 0.141, 0.0135, ink); p.move(o, rz=i * 6); L.append(o)
    for ang, ln, wd, z in ((-(10 * 30 + 4), 0.078, 0.0045, 0.0165), (-9 * 6, 0.118, 0.0032, 0.0185)): o = p.box('h', -wd, -0.022, z, wd, ln, z + 0.0012, ink); p.move(o, rz=ang); L.append(o)
    o = p.box('s', -0.0008, -0.03, 0.0205, 0.0008, 0.128, 0.0210, p.paint('#b32a1c', 0.4)); p.move(o, rz=-150); L.append(o); L.append(p.lathe('c', [[0.006, 0.013], [0.006, 0.0225], [0, 0.023]], ink, n=14)); [p.move(q, rx=90) for q in L]; p.save('wall clock 0.33', solid=None, at='wall')

def light_strip(n):
    p = P(n); m = p.paint(WHITE, 0.45); p.box('b', -0.6, -0.075, -0.05, 0.6, 0.075, 0, m, 0.004); p.lathe  # housing
    V, F = [], []; k = 10
    for i in range(k + 1):
        a = math.pi * i / k; V += [(x, -0.066 * math.cos(a), -0.05 - 0.028 * math.sin(a)) for x in (-0.59, 0.59)]
    F = [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(k)] + [tuple(2 * i for i in range(k + 1)), tuple(2 * i + 1 for i in reversed(range(k + 1)))]; p.add('lens', V, [f[::-1] for f in F], p.glow('#fff1de', 5), smooth=True); p.save('office ceiling light 1.2 m', solid=None, at='ceiling')
def light_panel(n): p = P(n); m = p.paint(WHITE, 0.45); [p.box('f', *q, m, 0.001, 1) for q in ((-0.6, -0.3, -0.010, 0.6, -0.282, 0), (-0.6, 0.282, -0.010, 0.6, 0.3, 0), (-0.6, -0.282, -0.010, -0.582, 0.282, 0), (0.582, -0.282, -0.010, 0.6, 0.282, 0))]; p.box('g', -0.583, -0.283, -0.006, 0.583, 0.283, -0.002, p.glow('#fff4e4', 4)); p.save('flat ceiling light panel 1.2 x 0.6', solid=None, at='ceiling')
def downlight(n): p = P(n); m = p.paint(WHITE, 0.45); p.lathe('r', [[0.052, 0.0], [0.050, -0.004], [0.040, -0.0045], [0.036, 0.0]], m, n=36); o = p.lathe('c', [[0.036, 0.0], [0.030, 0.030]], m, n=36); o.data.flip_normals(); p.lathe('g', [[0, 0.018], [0.0335, 0.018]], p.glow('#ffe2bd', 9), n=28); [p.move(o, z=-0.0) for o in p.all()]; p.save('recessed ceiling light, seen from below (cut no hole: its cup goes up into the ceiling)', solid=None, at='ceiling')
def downlight_flat(n): p = P(n); m = p.paint(WHITE, 0.45); p.lathe('r', [[0.0, 0.0], [0.062, 0.0], [0.061, -0.004], [0.052, -0.007], [0.048, -0.006], [0.046, -0.003]], m, n=36); p.lathe('g', [[0, -0.0032], [0.047, -0.0032]], p.glow('#ffe2bd', 7), n=28); p.save('flat ceiling light 0.12', solid=None, at='ceiling')

NAMES = [k for k, v in list(globals().items()) if callable(v) and getattr(v, '__module__', '') == __name__ and v.__code__.co_varnames[:1] == ('n',)]
if __name__ == '__main__':
    for n in sys.argv[1:] or NAMES:
        try: globals()[n](n)
        except Exception as e: import traceback; print(n, 'FAILED'); traceback.print_exc()
