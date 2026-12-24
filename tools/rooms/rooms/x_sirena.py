# Sirena Gelato on Park Lane in Kirkland, after photographs of it: a tiny shop under a thin white roof that juts far out over the sidewalk, its oval sign at the edge, a black door, two tall panes down to blue mosaic, green stools outside.
# Inside a long dark case, warm light in it, the ice heaped and combed in two rows of steel tubs with round tags; over it four price boards in olive frames across the whole wall, and under them dark mahogany cabinets
# with round tops, papered white with small green cones, and between them an open door to a white kitchen. By the entrance a freezer with a glass door: tubs, bars on sticks, cookies with ice cream between.
import math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent)); import dining as D, parts as P, fronts as S

T, H, L_ = 0.18, 3.0, 7.676; SX = 3.72      # how thick the front is, how high the room, how long the side of the house; where the middle of the room is along it
DA, DB = 2.18, 3.14      # the door, along the front as seen from the street
u = lambda a: round(a - SX, 3)      # from there to the x of the room
ROOM = dict(w=6.0, d=9.0, h=H, seed=23, front=dict(glass=[u(DA), 2.94], sill=0.35, head=2.82, door=[u(DA) + 0.05, u(DB) - 0.05], hinge='l', wall=T, own=True, at=dict(b='1350299781', wall=6, s=SX), gate=dict(a=[u(DA) + 0.05, 0.0], b=[u(DB) - 0.05, 0.0]), cuts=[[6, 0, L_, 3.62]]))
LOOKS = [dict(id='house', suits=['gelato'], art1='gull', art2='one_cone', art3='conepaper', art4='boat', art5='restroom', letters=1, nameInk='#4a6480', nameBack='#efd9c0')]


def build(K):
    W, r = K.w / 2, K.rnd; P_ = D.plank; pi, cs, sn = math.pi, math.cos, math.sin; f = P.fixtures(K)
    white = K.mat('plaster_smooth', tint='#f4f2ee', slot='wall'); ceil = K.paint('#8d8a87', 0.85, slot='ceil'); tiles = K.mat('tile_gray', tint='#a3988b', slot='floor'); mahog = K.mat('wood_mahogany', tint='#c49a90', slot='wood'); dark = K.mat('wood_walnut', tint='#3c312c'); trim = K.paint('#eeece6', 0.5); olive = K.paint('#7f8f55', 0.55, slot='accent')
    black = K.mat('steel_black'); steel = K.mat('steel_brushed'); ink = K.paint('#1b1a19', 0.45, slot='panel'); subway = K.mat('tile_glazed', tint='#f5f3ee'); chrome = K.paint('#c4c6c8', 0.25, 1.0); green = K.paint('#2aa383', 0.4, 0.2, slot='seat'); glass = K.glass(); warm = K.glow('#ffd9a0', 7); cool = K.glow('#f4f6ff', 6)
    RY = 6.35      # the wall with the boards

    # ================================================================= the shell; a white wall with a door to the kitchen
    K.room(tiles, white, ceil, None); D.floor(K, tiles, lanes=[([[u(2.7), 0], [-0.9, 1.6], [-0.4, 3.4], [2.0, 3.45]], 0.4)], step=0.25)
    for a, b in (((-W, RY), (-W, 0)), ((-W, 0), (u(DA), 0)), ((W, 0), (W, RY))): K.sweep('skirt', [a, b], [[0.012, 0], [0.012, 0.09], [0.004, 0.10], [0, 0.10]], trim)
    X0, X1, DZ = -0.72, 0.42, 2.06; D.partition(K, 'back', (-W, RY), (W, RY), 0.14, [(X0 + W, X1 + W, 0, DZ)], white, subway, trim); [K.box('jamb', x - 0.05, RY - 0.075, 0, x + 0.05, RY + 0.0, DZ + 0.07, trim, 0.003) for x in (X0 - 0.03, X1 + 0.03)]; K.box('lintel', X0 - 0.08, RY - 0.075, DZ, X1 + 0.08, RY, DZ + 0.07, trim, 0.003)

    # ================================================================= the boards over the whole width, and a picture at each end
    K.box('beam', -W, RY - 0.34, 2.15, W, RY - 0.06, 2.19, trim, 0.003); K.box('band', -W, RY - 0.30, 2.19, W, RY - 0.06, H, white); y = RY - 0.302
    for i in range(4): x = -2.18 + i * 1.09; D.picture(K, 'board', 'board', (x + 0.04, y), (x + 1.05, y), 2.235, 2.93, 0.004, frame=olive, wide=0.032, deep=0.006); K.box('sheet', x + 0.012, y - 0.0035, 2.205, x + 1.078, y, 2.96, trim)
    for x0, x1, s in ((-2.96, -2.2, 'art2'), (2.22, 2.96, 'art2')): D.picture(K, s, s, (x0, y), (x1, y), 2.22, 2.94, 0.004)
    # the cabinets under them: a wide low arch, a shelf, paper with little cones; one in red-brown wood, one in black
    def cabinet(x0, x1, m, seed):
        z0, z1, w = 0.92, 2.13, 0.10; A = D.arch(x0 + w, x1 - w, 1.74, 0.24, 24, z0 + 0.02); yb = RY - 0.075
        D.sheet(K, 'cface', [[x0, z0], [x1, z0], [x1, z1], [x0, z1]], [A], lambda a, z: (a, yb - 0.30, z), m, (0, -1, 0)); D.hoop(K, 'cedge', A, yb - 0.30, yb - 0.27, lambda a, z, q: (a, q, z), m); [K.box('cside', a, yb - 0.30, z0, a + 0.02, yb, z1, m, 0.002) for a in (x0, x1 - 0.02)]
        for a0, a1, z, d in ((x0 - 0.02, x1 + 0.02, z1 - 0.055, 0.325), (x0 - 0.012, x1 + 0.012, z1 - 0.085, 0.312), (x0 + 0.012, x1 - 0.012, z0 + 0.0, 0.31)): P_(K, 'crown', a0, yb - d, z, a1, yb - 0.27, z + 0.03, m, 0.003)
        K.add('paper', [(x0 + 0.02, yb - 0.004, z0), (x1 - 0.02, yb - 0.004, z0), (x1 - 0.02, yb - 0.004, z1), (x0 + 0.02, yb - 0.004, z1)], [(0, 1, 2, 3)], K.slot('art3', x1 - x0 - 0.04, z1 - z0)); P_(K, 'cshelf', x0 + 0.02, yb - 0.25, 1.40, x1 - 0.02, yb - 0.005, 1.425, m, 0.002)
        K.box('cled', x0 + 0.15, yb - 0.262, 2.03, x1 - 0.15, yb - 0.25, 2.036, warm); K.lamp('panel', (x0 + x1) / 2, yb - 0.20, 2.02, lm=420, k=3000, w=x1 - x0 - 0.3, d=0.03, aim=((x0 + x1) / 2, yb - 0.05, 1.2))
    cabinet(-2.92, -0.90, mahog, 1); cabinet(0.62, 2.92, dark, 2)
    # the bench before them
    for x0, x1 in ((-2.98, X0 - 0.10), (X1 + 0.10, 2.98)): K.box('btop', x0, RY - 0.66, 0.88, x1, RY - 0.075, 0.92, steel, 0.004); K.box('blow', x0 + 0.01, RY - 0.62, 0.10, x1 - 0.01, RY - 0.08, 0.88, trim); K.box('btoe', x0 + 0.03, RY - 0.56, 0, x1 - 0.03, RY - 0.08, 0.10, ink); K.block(x0, RY - 0.66, x1, RY, 0.92); [K.box('bgap', a, RY - 0.623, 0.12, a + 0.004, RY - 0.619, 0.86, ink) for a in [x0 + (x1 - x0) * i / 3 for i in (1, 2)]]
    def cones(K):      # waffle cones stacked in one another, points up, in a jar
        c = K.paint('#c98f4d', 0.7); [K.turn('cn', [[0.030, 0.10 + i * 0.028], [0.033, 0.104 + i * 0.028], [0.004, 0.23 + i * 0.028], [0.001, 0.231 + i * 0.028]], x, y, 0, c, 12) for x, y, n in ((-0.045, 0.01, 4), (0.035, -0.03, 5), (0.03, 0.045, 3)) for i in range(n)]
        K.turn('jar', [[0.085, 0.002], [0.092, 0.01], [0.092, 0.20], [0.088, 0.205]], 0, 0, 0, glass, 20)
    K.own('si_cones', cones); [K.put('si_cones', x, RY - 0.24, z, solid=False) for x, z in ((0.95, 0.92), (1.25, 0.92), (2.62, 1.425), (-1.15, 1.425))]
    for n, x, z, h in (('espresso_machine', -1.62, 0.92, 180), ('coffee_grinder', -2.28, 0.92, 180), ('stack_paper_cups', -2.45, 1.425, 180), ('stack_paper_cups', 1.05, 1.425, 180), ('syrup_bottles', -1.75, 1.425, 180), ('jar_cookies', 1.55, 1.425, 180), ('jar_beans', 1.85, 1.425, 180), ('stack_paper_cups', 2.25, 1.425, 176), ('blender', 1.62, 0.92, 180), ('stack_cups', -2.62, 0.92, 180), ('containers', 2.55, 0.92, 180)): K.put(n, x, RY - (0.36 if z < 1 else 0.20), z, h=h, solid=False)
    K.put('sink_hand', 2.1, RY - 0.36, 0.93, h=180, solid=False) if False else None

    # ================================================================= the case: black below, a steel edge, a leaning pane, two rows of tubs in warm light
    C0, C1, CY = -2.45, 1.18, 4.02; K.box('kick', C0 + 0.03, CY + 0.07, 0, C1, CY + 0.86, 0.10, ink); K.box('body', C0, CY, 0.10, C1, CY + 0.90, 0.80, ink, 0.006); K.box('edge', C0 - 0.004, CY - 0.012, 0.80, C1, CY + 0.91, 0.86, chrome, 0.004); K.block(C0, CY, C1, CY + 0.92, 1.3)
    for i in range(1, 4): x = C0 + (C1 - C0) * i / 4; K.box('seam', x - 0.002, CY - 0.002, 0.11, x + 0.002, CY + 0.001, 0.79, black)
    arc = [(CY + 0.0, 0.86), (CY + 0.03, 1.02), (CY + 0.09, 1.17), (CY + 0.17, 1.27), (CY + 0.28, 1.315)]; n = len(arc); K.add('pane', [(x, a, z) for x in (C0 + 0.02, C1 - 0.02) for a, z in arc], [(i, i + 1, n + i + 1, n + i)[::-1] for i in range(n - 1)], glass, smooth=True); K.box('lid', C0, CY + 0.27, 1.31, C1, CY + 0.62, 1.34, chrome, 0.004); K.box('lidw', C0 + 0.04, CY + 0.29, 1.302, C1 - 0.04, CY + 0.32, 1.31, warm)
    for x in (C0, C1): K.box('cheek', x - 0.008, CY + 0.02, 0.86, x + 0.008, CY + 0.06, 0.95, chrome, 0.002); [K.box('post', x - 0.012, a, 0.86, x + 0.012, a + 0.024, 1.31, chrome, 0.003) for a in (CY + 0.57,)]; K.add('cheekg', [(x, a, z) for a, z in arc + [(CY + 0.57, 1.31), (CY + 0.57, 0.86)]], [tuple(range(n + 2))[::1 if x > C0 else -1]], glass)
    K.lamp('panel', (C0 + C1) / 2, CY + 0.33, 1.29, lm=1500, k=2900, w=C1 - C0 - 0.1, d=0.03, aim=((C0 + C1) / 2, CY + 0.36, 0.8)); sorts = ('berry', 'choc', 'pistachio', 'vanilla', 'mango', 'coffee', 'lemon', 'mint'); N = 15; px = (C1 - C0 - 0.10) / N
    def tag(K):      # a round tag on a stick: a dark rim, cream inside, two lines
        K.pipe('st', [(0, 0, 0), (0, 0.004, 0.05)], 0.0015, chrome, 4, res=1); K.turn('rim', [[0.0, 0.0035], [0.026, 0.0035], [0.0275, 0.0]], 0, 0, 0.066, K.paint('#2a2523', 0.5), 18).data.transform(D.turnx(90, (0, 0, 0.066)) @ __import__('mathutils').Matrix.Translation((0, 0, -0.066)))
        K.turn('in', [[0.0, 0.0042], [0.0225, 0.0042]], 0, 0, 0.066, K.paint('#f1e6d2', 0.6), 18).data.transform(D.turnx(90, (0, 0, 0.066)) @ __import__('mathutils').Matrix.Translation((0, 0, -0.066))); [K.box('ln', -a, -0.0052, z, a, -0.0044, z + 0.004, K.paint(c, 0.6)) for a, z, c in ((0.013, 0.070, '#b8453a'), (0.016, 0.060, '#3a3431'))]
    K.own('si_tag', tag); K.box('well', C0 + 0.03, CY + 0.06, 0.79, C1 - 0.03, CY + 0.565, 0.865, K.paint('#8f9294', 0.35, 0.9))
    for i in range(N):
        for j in range(2):
            x, y = C0 + 0.05 + px * (i + 0.5), CY + 0.185 + j * 0.255; K.box('tub', x - 0.112, y - 0.125, 0.86, x + 0.112, y + 0.125, 0.905, chrome, 0.003, 1); q = 'gelato_' + sorts[(i * 3 + j * 5 + (i // 5)) % 8]
            if D.have(q): K.put(q, x, y, 0.905, h=180 if (i + j) % 3 else 0, solid=False, tint='#ffffff')
            K.put('si_tag', x + r.uniform(-0.05, 0.05), y - 0.112, 0.895, h=180 + r.uniform(-12, 12), solid=False)
    # beside it the till on a dark cupboard with a steel top
    K.box('tkick', C1 + 0.02, CY + 0.07, 0, 2.2, CY + 0.62, 0.10, ink); K.box('tbody', C1 + 0.005, CY, 0.10, 2.22, CY + 0.66, 0.98, dark, 0.004); K.box('ttop', C1 + 0.002, CY - 0.03, 0.98, 2.25, CY + 0.70, 1.02, steel, 0.005); K.block(C1, CY - 0.03, 2.25, CY + 0.7, 1.02); K.put('till', 1.72, CY + 0.34, 1.02, h=0, solid=False); K.put('card_reader', 1.70, CY + 0.08, 1.02, h=180, solid=False); K.put('tip_jar', 1.36, CY + 0.12, 1.02, solid=False); K.put('napkin_dispenser', 2.08, CY + 0.14, 1.02, h=180, solid=False)
    K.box('flap', W - 0.035, CY + 0.06, 1.02, W, CY + 0.62, 1.74, steel, 0.004); K.put('si_cones', 1.42, CY + 0.42, 1.02, solid=False); K.put('spoons_jar' if D.have('spoons_jar') else 'straws', 2.06, CY + 0.42, 1.02, solid=False)

    # ================================================================= by the door a freezer: a lit cupboard with a glass door, wire shelves, what one takes home
    def freezer(K):
        w, d, h = 0.38, 0.36, 2.02; [K.box('side', a, -d, 0.06, b, d, h, black, 0.004) for a, b in ((-w, -w + 0.05), (w - 0.05, w))]; K.box('fback', -w + 0.05, d - 0.05, 0.06, w - 0.05, d, h, K.paint('#eef0f0', 0.5)); K.box('foot', -w + 0.02, -d + 0.03, 0, w - 0.02, d - 0.02, 0.06, ink); K.box('low', -w + 0.05, -d, 0.06, w - 0.05, d - 0.05, 0.26, black, 0.004); K.box('head', -w + 0.05, -d, 1.74, w - 0.05, d - 0.05, h, K.paint('#eef0f0', 0.5)); [K.box('inn', a, -d + 0.06, 0.26, b, d - 0.05, 1.74, K.paint('#eef0f0', 0.5)) for a, b in ((-w + 0.05, -w + 0.06), (w - 0.06, w - 0.05))]
        K.add('banner', [(-w + 0.01, -d - 0.002, 1.76), (w - 0.01, -d - 0.002, 1.76), (w - 0.01, -d - 0.002, h - 0.02), (-w + 0.01, -d - 0.002, h - 0.02)], [(0, 1, 2, 3)], K.slot('name', 2 * w - 0.02, h - 1.78, glow=0.7)); [K.box('tube', a, -d + 0.03, 0.30, a + 0.018, -d + 0.05, 1.70, cool) for a in (-w + 0.062, w - 0.080)]
        for a0, z0, a1, z1 in ((-w + 0.01, 0.27, -w + 0.055, 1.74), (w - 0.055, 0.27, w - 0.01, 1.74), (-w + 0.055, 0.27, w - 0.055, 0.31), (-w + 0.055, 1.70, w - 0.055, 1.74)): K.box('door', a0, -d - 0.03, z0, a1, -d, z1, black, 0.004)
        K.add('dglass', [(-w + 0.055, -d - 0.012, 0.31), (w - 0.055, -d - 0.012, 0.31), (w - 0.055, -d - 0.012, 1.70), (-w + 0.055, -d - 0.012, 1.70)], [(0, 1, 2, 3)], glass); K.pipe('pull', [(w - 0.03, -d - 0.075, 0.85), (w - 0.03, -d - 0.075, 1.30)], 0.011, chrome, 8, res=1); [K.pipe('arm', [(w - 0.03, -d - 0.03, z), (w - 0.03, -d - 0.075, z)], 0.007, chrome, 6, res=1) for z in (0.89, 1.26)]
        wire = K.paint('#f3f3f0', 0.4); a, y0, y1 = w - 0.066, -d + 0.07, d - 0.07
        for z in (0.33, 0.70, 0.98, 1.34): D.strand(K, 'wires', [([(-a, y, z), (a, y, z)], False) for y in (y0, (y0 + y1) / 2, y1)] + [([(x, y0, z + 0.004), (x, y1, z + 0.004)], False) for x in [-a + 2 * a * i / 16 for i in range(17)]], 0.0028, wire); K.box('lip', -a, y0 - 0.004, z - 0.012, a, y0, z + 0.022, wire)
        cook = K.paint('#b9793a', 0.75); spr = [K.paint(c, 0.6) for c in ('#5a3320', '#e7dcc6', '#c9566a', '#4a2a1a')]
        for i, x in enumerate((-0.19, 0.01, 0.20)):      # cookies with ice cream between them, three and one on top, on green trays
            K.box('tray', x - 0.088, y0 + 0.02, 1.346, x + 0.088, y0 + 0.24, 1.354, K.paint('#1e4a40', 0.4), 0.002)
            for px_, py_, pz, t in ((-0.042, 0.07, 1.354, 0), (0.042, 0.075, 1.354, 0), (0.0, 0.155, 1.354, 0), (0.0, 0.09, 1.405, 0)): K.turn('sand', [[0.001, 0], [0.036, 0.0], [0.041, 0.006], [0.040, 0.012]], x + px_, y0 + py_, pz, cook, 12); K.turn('ice', [[0.040, 0.012], [0.0415, 0.024], [0.040, 0.036]], x + px_, y0 + py_, pz, spr[i], 12); K.turn('sand', [[0.040, 0.036], [0.041, 0.042], [0.034, 0.050], [0.001, 0.052]], x + px_, y0 + py_, pz, cook, 12)
        for i in range(9): x = -0.255 + i * 0.064; m = K.paint(('#3a2116', '#3a2116', '#4a2c1c', '#e9d9bd', '#3a2116', '#7a4a2c', '#3a2116', '#d98a9a', '#3a2116')[i], 0.35); D.soft(K, 'bar', x - 0.024, y0 + 0.03, 0.99, x + 0.024, y0 + 0.052, 1.085, m, 0.011, (0, 0.002, 0.003), n=1, s=2); K.box('stick', x - 0.005, y0 + 0.038, 1.085, x + 0.005, y0 + 0.043, 1.135, K.paint('#d9b98a', 0.7))
        for z in (0.338, 0.708):      # tubs to take home, two high
            for i in range(6):
                for j in range(2 if z > 0.5 else 3):
                    c = ('#c9483f', '#2f9a9a', '#d9628a', '#f1efe9', '#f1efe9', '#e9e6de')[i]; x, y = -0.265 + i * 0.106, y0 + 0.055 + 0.0; q = z + j * 0.094
                    if z > 0.5 and i in (2,) and j: continue
                    K.turn('tub', [[0.001, 0.0], [0.038, 0.0], [0.046, 0.076]], x, y, q, K.paint(c, 0.5), 14); K.turn('lid', [[0.046, 0.076], [0.049, 0.077], [0.049, 0.088], [0.001, 0.089]], x, y, q, K.paint(('#f3f1ec', '#f3f1ec', '#f3f1ec', '#f7f6f2', '#f7f6f2', '#f7f6f2')[i], 0.45), 14)
    K.own('si_freezer', freezer, solid=[[-0.38, -0.4, 0.38, 0.36, 2.02]]); K.put('si_freezer', -W + 0.38, 1.45, h=90); K.lamp('panel', -W + 0.70, 1.45, 1.66, lm=420, k=5200, w=0.03, d=0.5, aim=(-W + 0.4, 1.45, 0.8))

    # ================================================================= where one eats it: a narrow board along the right wall, small round tables at the panes, green stools
    def stool(K):      # pressed steel: a square seat with round corners, a skirt, four legs that spread, a cross of straps
        q = 0.150; R_ = lambda s, z, c=0.035: [(x * (s - c) + c * cs(a * pi / 8 + b * pi / 2) * (1), y * (s - c) + c * sn(a * pi / 8 + b * pi / 2), z) for b, (x, y) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))) for a in range(5)]; L = [R_(0.02, 0.4495, 0.01), R_(q - 0.03, 0.450), R_(q - 0.012, 0.455), R_(q, 0.449), R_(q + 0.004, 0.435), R_(q + 0.012, 0.385)]; m = 20
        K.smooth(K.add('seat', [p for l in L for p in l], [tuple(range(m))] + [(i * m + j, (i + 1) * m + j, (i + 1) * m + (j + 1) % m, i * m + (j + 1) % m) for i in range(len(L) - 1) for j in range(m)], two(green)), 50)
        for sx in (-1, 1):
            for sy in (-1, 1):
                t, b = 0.150, 0.198; V = [(sx * (e - o), sy * (e - i), z) for e, z in ((t, 0.40), (b, 0.0)) for o, i in ((0, 0), (0.045 if z else 0.026, 0), (0, 0.045 if z else 0.026))]; K.add('leg', V, [(0, 1, 4, 3), (0, 3, 5, 2)], two(green)); K.box('cap', *(sorted((sx * b, sx * (b - 0.028)))[0], sorted((sy * b, sy * (b - 0.028)))[0], 0), *(sorted((sx * b, sx * (b - 0.028)))[1], sorted((sy * b, sy * (b - 0.028)))[1], 0.012), ink)
        for s in (-1, 1): K.add('strap', [(-0.165 * s, -0.165, 0.27), (0.165 * s, 0.165, 0.27), (0.165 * s, 0.165, 0.292), (-0.165 * s, -0.165, 0.292)], [(0, 1, 2, 3)], two(green))
    import json
    def two(m): q = json.loads(m['room']); q['two'] = 1; m['room'] = json.dumps(q); return m
    K.own('stool_si', stool, solid=[[-0.19, -0.19, 0.19, 0.19, 0.45]], seat=dict(x=0, y=0, z=0.452, h=180))
    for i, (x, y) in enumerate(((1.06, 1.02), (2.36, 0.98))):
        t = 't%d' % i; K.put('table_marble', x, y); K.mark('table', x, y, 0.74, id=t, r=0.3)
        for h in ((90, 270) if i == 0 else (180,)): e = D.to(x, y, h, -0.30); D.seat(K, 'chair_metal' if h != 90 else 'stool_si', e[0], e[1], h, t, 0.22, 0.452, at=D.to(x, y, h, -0.55, {90: -0.62, 270: 0.62, 180: 0.55}[h]), by=0.03, deg=12, plate=0.17, out=(0.08, 24) if (i, h) == (0, 270) else None)
        D.on(K, x, y, 0.745, 200, ('napkin_dispenser' if i else 'menu_stand', 0.0, 0.10), *([('napkin_crumpled', 0.12, -0.05, 20)] if i else []))
    P_(K, 'ledge', W - 0.30, 1.95, 0.72, W, 3.55, 0.755, dark, 0.005, 2); [K.box('lb', W - 0.26, y, 0.52, W, y + 0.03, 0.72, black, 0.003) for y in (2.1, 3.35)]; K.block(W - 0.3, 1.95, W, 3.55, 0.76); K.mark('table', W - 0.15, 2.75, 0.755, id='ledge', w=0.3, d=1.6)
    for i, y in enumerate((2.3, 2.85)): D.seat(K, 'stool_si', W - 0.30, y, 90, 'ledge', 0.17, 0.452, 'stool', at=[1.95, y], by=0.03, deg=20, plate=0.15)
    # pictures: a wave, a boat; hooks, a bin, a mat, a folding board
    D.picture(K, 'art1', 'art1', (-W, 2.35), (-W, 3.55), 1.25, 2.05, 0.02, frame=olive, wide=0.03, deep=0.025); K.lamp('spot', -1.9, 2.95, H - 0.14, lm=520, k=3000, deg=44, soft=0.7, r=0.03, aim=(-W, 2.95, 1.65)); D.picture(K, 'art4', 'art4', (W, 3.35), (W, 2.15), 1.22, 2.02, 0.02, frame=olive, wide=0.03, deep=0.025); K.lamp('spot', 1.9, 2.75, H - 0.14, lm=520, k=3000, deg=44, soft=0.7, r=0.03, aim=(W, 2.75, 1.6))
    K.put('trash_cabinet', W - 0.32, 0.45, h=270) if False else K.put('trash_can' if D.have('trash_can') else 'trash_cabinet', -W + 0.36, 0.62, h=90); K.box('mat', u(DA) + 0.02, 0.12, 0, u(DB) - 0.02, 0.95, 0.008, K.paint('#26272a', 0.95), 0.003); K.put('plant_rubber', 0.36, 0.42, s=0.8)

    # ================================================================= light: a black track before the boards, white panels, the kitchen
    for y, xs in ((3.05, (-2.2, -1.2, -0.2, 0.8, 1.8)),): K.box('track', -2.6, y - 0.018, H - 0.03, 2.4, y + 0.018, H, black, 0.002); [(K.put('track_lamp', x, y, H - 0.02, h=0, solid=False), K.lamp('spot', x, y + 0.08, H - 0.14, lm=1050, k=3000, deg=46, soft=0.6, r=0.03, aim=(x, CY + 0.5 if i % 2 else RY - 0.3, 0.9 if i % 2 else 2.5))) for i, x in enumerate(xs)]
    for x, y in ((-1.2, 1.2), (1.4, 1.5), (-0.9, 5.2), (1.4, 5.2)): K.box('panel', x - 0.3, y - 0.3, H - 0.022, x + 0.3, y + 0.3, H - 0.001, trim, 0.003); K.box('panelg', x - 0.28, y - 0.28, H - 0.024, x + 0.28, y + 0.28, H - 0.0215, K.glow('#fff6ea', 3.2)); K.lamp('panel', x, y, H - 0.03, lm=1500, k=3600, w=0.56, d=0.56)
    K.put('fridge_steel', -2.1, 8.55, h=180); K.put('prep_table', 0.35, 8.62, h=180); K.put('shelf_wall_steel', 0.35, 8.985, 1.5, h=180, solid=False); K.put('stack_cups', 0.0, 8.8, 1.53, h=180, solid=False); K.put('shelf_wire', 1.9, 8.6, h=180); K.put('extinguisher', -0.95, 8.99, 1.0, h=180, solid=False); K.put('containers', 0.6, 8.6, 0.9, h=180, solid=False); K.lamp('panel', -0.2, 7.7, H - 0.04, lm=2300, k=4000, w=1.1, d=0.25); K.box('kl', -0.75, 7.58, H - 0.02, 0.35, 7.82, H - 0.004, K.glow('#f6f6ff', 6))

    D.fittings(K, [('exit', u((DA + DB) / 2), 0.0, 0, 2.62), ('switch', u(DA) - 0.14, 0.0, 0, 1.14, 2), ('thermostat', u(DA) - 0.14, 0.0, 0, 1.5), ('notice', u(DA) - 0.62, 0.0, 0, 1.35, 0.21, 0.28), ('outlet', W, 1.2, 270), ('outlet', -W, 2.6, 90), ('speaker', -W, 3.85, 90, 2.6), ('speaker', W, 3.85, 270, 2.6), ('vent', -W, 0.75, 90, 2.7, 0.5, 0.18)],
        [('sprinkler', -1.9, 1.9), ('sprinkler', 1.8, 2.4), ('sprinkler', 0.2, 5.4), ('smoke', 0.3, 1.9), ('camera', 2.6, 3.7), ('vent', 0.4, 3.6)])

    # ================================================================= who stands and walks where
    way = lambda *p, **k: K.mark('way', 0, 0, pts=[list(q) for q in p], **k); xd = u((DA + DB) / 2)
    way((xd, 0), (xd, 1.0), (-0.75, 2.2), (-0.6, 3.45), (1.7, 3.45), (1.75, 1.95), (0.3, 1.8), (-0.75, 2.2)); way((xd, 1.0), (-1.75, 2.3), (-1.9, 3.45), (-0.6, 3.45)); way((1.7, 3.45), (2.2, 3.62)); way((-0.6, 7.6), (-0.15, 6.5), (-0.15, 5.32), (1.7, 5.3)); way((-0.15, 5.32), (-2.2, 5.3), staff=1); way((2.2, 3.62), (2.62, 3.9), (2.62, 5.1), (1.7, 5.3), staff=1)
    K.mark('order', 1.70, 3.6, 1.02, 0, at=[1.70, CY + 0.05]); K.mark('order', -0.7, 3.6, 1.1, 0, at=[-0.7, CY]); K.mark('idle', 0.5, 3.3, h=20, role='queue', n=3); K.mark('idle', -1.9, 3.5, h=0, role='browse')
    K.mark('stand', 1.70, 5.12, h=180, role='cashier'); K.mark('stand', -0.7, 5.3, h=180, role='server'); K.mark('stand', -1.65, 5.32, h=0, role='barista')
    K.cam('a', (xd, 0.45, 1.6), (-0.1, 5.6, 1.55), 18); K.cam('b', (-0.2, 5.6, 1.6), (0.3, 0.2, 1.35), 19); K.cam('c', (2.1, 2.3, 1.15), (-1.4, 4.6, 1.35), 20); K.cam('d', (-0.9, 3.2, 1.55), (0.3, 4.4, 0.95), 26)

    outside(K, f, dict(white=trim, mahog=mahog, green=green, ink=ink, chrome=chrome, olive=olive))


# ------------------------------------------------------------------------- the front and what stands before it
def outside(K, f, m):
    A = S.wall_at(K, (-SX, -T), (L_ - SX, -T)); I = S.inner(A, T); r = K.rnd; gray = K.paint('#c3c6c4', 0.55, name='si_gray'); post = K.paint('#eceae4', 0.5, name='si_white'); frame = K.paint('#8f9391', 0.4, 0.7, name='si_alu'); blk = K.paint('#1f2122', 0.4, 0.3, name='si_black'); boards = K.mat('planks_white', tint='#f3f1ea'); mosaic = K.mat('mosaic_brick', tint='#8fa3b8') if False else K.mat('tile_glazed', tint='#6f87a0', size=0.42)
    WA, WB, WC = 4.34, 5.52, 6.70; Z = 2.88      # the panes: from, between, to; how high they go
    S.bay(A, WA, WB, 0.35, Z, T, 0.07, 1, 1, frame, frame, gray, m['white'], frame=0.035, deep=0.045, case=0.0); S.bay(A, WB, WC, 0.35, Z, T, 0.07, 1, 1, frame, frame, gray, m['white'], frame=0.035, deep=0.045, case=0.0); S.bay(A, DB + 0.10, WA - 0.08, 2.20, Z - 0.04, T, 0.07, 1, 1, frame, frame, gray, m['white'], frame=0.03, deep=0.04, case=0.0); S.bay(A, DA + 0.05, DB - 0.05, 2.24, Z - 0.04, T, 0.07, 1, 1, frame, frame, gray, m['white'], frame=0.03, deep=0.04, case=0.0, pane=False)
    # from inside: the piece between door and panes
    I.box('pier', -WA, 0, 0, -DB, T - 0.02, 2.2, m['white'], 0.0); [I.box('jamb', -a - 0.03, -0.02, 0, -a + 0.03, 0.02, Z, m['white'], 0.003) for a in (DA, DB, WA)]; I.box('sillb', -WC, -0.10, 0.31, -WA, 0.02, 0.35, m['white'], 0.004)
    with S.Out(K):
        # the wall of the house: thin upright grooves in gray panels, white posts
        P.wall(A, 'wall', 0, L_, 3.62, gray, [(1.05, 1.93, 0, Z), (DA, DB, 0, Z), (DB + 0.10, WA - 0.08, 2.20, Z - 0.04), (WA, WC, 0.0, Z)], solid=False); [A.box('rib', a, -0.008, 0, a + 0.035, 0, z, gray, 0.003, caps=(0, 0)) for a, z in [(0.05 + 0.088 * i, 2.95) for i in range(11)] + [(DB + 0.14 + 0.088 * i, 2.17) for i in range(12)]]
        for a, w in ((1.93, 0.13), (DA - 0.13, 0.13), (DB, 0.10), (WA - 0.08, 0.08), (WC, 0.10)): A.box('post', a, -0.06, 0, a + w, 0.02, 3.0, post, 0.005, caps=(0, 0))
        A.box('low', WA, -0.012, -0.05, WC, 0.05, 0.31, mosaic, 0.0); A.box('sill', WA - 0.02, -0.05, 0.31, WC + 0.02, 0.07, 0.35, frame, 0.004); A.box('side', WC + 0.10, -0.02, 0, L_, 0, 3.0, boards, 0.0)
        # the neighbor's narrow door, dark behind its glass
        A.box('nd', 1.05, 0.05, 0, 1.93, 0.08, Z, K.paint('#22282b', 0.10, coat=1.0, name='si_dark'), 0.0)
        for a0, a1, z0, z1 in ((1.05, 1.13, 0, Z), (1.85, 1.93, 0, Z), (1.13, 1.85, 2.10, 2.18), (1.13, 1.85, 0.0, 0.28), (1.13, 1.85, 2.46, 2.50), (1.13, 1.85, Z - 0.06, Z)): A.box('nf', a0, 0.0, z0, a1, 0.06, z1, frame, 0.004)
        S.letters(A, '111', 1.49, 2.24, 0.10, post, 'josefin_600', 0.004, 0.04, b=0.045, res=2); A.pipe('npull', [(1.80, -0.03, 0.95), (1.80, -0.03, 1.25)], 0.010, m['chrome'], 8, 1)
        # over the door a dark lintel; the pane with the number, and the neon ring
        A.box('head', DA, 0.0, 2.14, DB, 0.10, 2.24, blk, 0.004); S.letters(A, '109', (DB + WA) / 2 + 0.0, 2.27, 0.10, post, 'josefin_600', 0.004, 0.04, b=0.066, res=2)
        cx, cz = (DB + WA) / 2 + 0.01, 2.60; ring = [(cx + 0.30 * math.cos(2 * math.pi * i / 36), 0.055, cz + 0.135 * math.sin(2 * math.pi * i / 36)) for i in range(36)]; A.pipe('neon', ring, 0.0065, K.glow('#3f6bff', 7), 6, 1, cyclic=True); S.letters(A, 'OPEN', cx, cz - 0.055, 0.11, K.glow('#ff3a2a', 7), 'josefin_600', 0.012, 0.05, b=0.06, res=2)
        # papers stuck to the panes
        for a, z, w, h, c in ((WA + 0.16, 1.55, 0.18, 0.42, '#f4f2ec'), (WB + 0.40, 1.60, 0.22, 0.46, '#e0663f'), (WA + 0.08, 1.02, 0.13, 0.30, '#f4f2ec')): A.box('paper', a, 0.060, z, a + w, 0.063, z + h, K.paint(c, 0.7), 0.0); A.box('pline', a + 0.03, 0.0585, z + h * 0.55, a + w - 0.03, 0.0599, z + h * 0.62, K.paint('#8a3f2c' if c != '#e0663f' else '#f6efe2', 0.7), 0.0)
        # the roof: thin, white, a little higher at the right, far out over the sidewalk, boards under it, two spots
        a0, a1, b0, b1 = -0.12, L_ + 0.10, -1.52, 0.35; z = lambda a: 2.98 + 0.34 * (a - a0) / (a1 - a0); t = 0.24
        top = [(a0, b0, z(a0) + t), (a1, b0, z(a1) + t), (a1, b1, z(a1) + t + 0.05), (a0, b1, z(a0) + t + 0.05)]; A.mesh('roof', top, [(0, 1, 2, 3)], K.paint('#d9d7d0', 0.8, name='si_roof')); A.mesh('roofe', [(a0, b0, z(a0)), (a1, b0, z(a1)), (a1, b0, z(a1) + t), (a0, b0, z(a0) + t), (a0, b1, z(a0)), (a0, b1, z(a0) + t + 0.05), (a1, b1, z(a1)), (a1, b1, z(a1) + t + 0.05)], [(0, 1, 2, 3), (4, 0, 3, 5), (1, 6, 7, 2)], post)
        n = 12; bw = (0.02 - b0) / n
        for i in range(n): q0, q1 = b0 + bw * i + 0.004, b0 + bw * (i + 1); A.mesh('soffit', [(a0, q0, z(a0) + 0.006), (a0, q1, z(a0) + 0.006), (a1, q1, z(a1) + 0.006), (a1, q0, z(a1) + 0.006)], [(0, 1, 2, 3)], post); A.mesh('groove', [(a0, q0 - 0.004, z(a0) + 0.012), (a0, q0, z(a0) + 0.012), (a1, q0, z(a1) + 0.012), (a1, q0 - 0.004, z(a1) + 0.012)], [(0, 1, 2, 3)], K.paint('#9a9890', 0.8))
        A.box('drip', a0 - 0.01, b0 - 0.02, z(a0) + t - 0.02, a0 + 0.02, b1, z(a0) + t + 0.02, post, 0.003)
        for a in (1.55, 4.7): A.pipe('arm', [(a, -1.05, z(a)), (a, -1.05, z(a) - 0.10)], 0.012, post, 8, 1); A.pipe('spot', [(a + 0.02, -1.03, z(a) - 0.10), (a - 0.05, -1.16, z(a) - 0.17)], [0.035, 0.05], post, 12, 1); A.pipe('bulb', [(a - 0.05, -1.158, z(a) - 0.169), (a - 0.052, -1.163, z(a) - 0.172)], 0.042, K.glow('#fff0d6', 5), 12, 1)
        sign(A.at(2.98, b0 - 0.03, 180, 2.66), K)
    # the door stands before a black frame
    S.leaves(A, DA + 0.05, DB - 0.05, 2.13, 0.09, blk, blk, m['chrome'], False, 0.075, 0.24, 0.09, pull='bar', lock=1.0)
    with S.Out(K): A.box('saddle', DA, -0.02, -0.02, DB, T, 0.012, K.paint('#9b9d9e', 0.4, 1.0, name='saddle'), 0.003); [A.box('djamb', a, 0.03, 0, a + 0.05, 0.13, 2.14, blk, 0.003) for a in (DA, DB - 0.05)]
    # on the sidewalk: a white folding board, small tables, green stools, chairs
    y = lambda b: -T + b
    def fold(K):
        w = K.paint('#f1efe9', 0.5)
        for s in (-1, 1): q = K.box('leaf', -0.30, -0.012, 0.0, 0.30, 0.012, 1.02, w, 0.004); [setattr(v.co, 'y', v.co.y + s * (0.22 * (1 - v.co.z / 1.02) + 0.012)) for v in q.data.vertices]
        [K.box('ln', -a, -0.0, z, a, 0.001, z + h, K.paint('#5a6f86', 0.6)) for a, z, h in ()]; V = lambda a, z: (a, -0.2465 * (1 - z / 1.02) - 0.0125 - 0.013, z)
        for a, z0, z1 in ((0.17, 0.80, 0.86), (0.20, 0.42, 0.45), (0.21, 0.34, 0.37), (0.16, 0.26, 0.29)): K.add('ln', [V(-a, z0), V(a, z0), V(a, z1), V(-a, z1)], [(0, 1, 2, 3)], K.paint('#6a7f94', 0.6))
        D.strand(K, 'cone', [([V(0.12 * math.cos(t), 0.62 + 0.10 * math.sin(t)) for t in [math.pi * 2 * i / 24 for i in range(24)]], True)], 0.004, K.paint('#c98a94', 0.6))
    K.own('si_fold', fold); S.props(K, ('si_fold', 0.2 - SX + 0.55, y(-2.0), 200, -0.16), ('table_marble', 4.75 - SX, y(-0.85), 180, -0.16), ('stool_si', 4.15 - SX, y(-0.95), 120, -0.16), ('stool_si', 4.45 - SX, y(-1.40), 150, -0.16), ('chair_metal', 5.42 - SX, y(-0.92), 262, -0.16), ('table_marble', 1.35 - SX, y(-0.72), 180, -0.16), ('chair_metal', 0.72 - SX, y(-0.68), 95, -0.16), ('chair_metal', 1.95 - SX, y(-0.90), 285, -0.16))
    S.finish(K)


def sign(A, K):      # a board with round ends and a stepped rim: the name in blue-gray, a cone with three scoops
    w, h, n = 0.66, 0.36, 10; E = lambda g: [(s * (w - h + (h + g) * math.cos(t)) if True else 0, (h + g) * math.sin(t)) for s, T in ((1, range(-n, n + 1)), (-1, range(n, -n - 1, -1))) for t in [math.pi / 2 * i / n for i in T]]
    for g, d, c, nm in ((0.045, 0.030, '#8a6a50', 'si_rim'), (0.022, 0.044, '#e9c7b0', 'si_step'), (0.0, 0.050, '#efd3bd', 'si_face')): P_ = E(g); A.prism('board', 1, [(x, z) for x, z in P_], -d, 0.0, K.paint(c, 0.5, name=nm), 0.004)
    blue = K.paint('#4a6480', 0.45, name='si_blue'); S.letters(A, 'S', -0.265, -0.13, 0.36, blue, 'cinzel_600', 0.012, 0.0, b=-0.050, res=4); S.letters(A, 'IRENA', 0.165, -0.015, 0.205, blue, 'cinzel_600', 0.012, 0.06, b=-0.050, res=4); S.letters(A, 'GELATO', 0.17, -0.195, 0.115, K.paint('#8a6a50', 0.45, name='si_rim'), 'cinzel_600', 0.010, 0.10, b=-0.050, res=3)
    A.prism('wafer', 1, [(-0.555, 0.02), (-0.475, -0.24), (-0.395, 0.02)], -0.072, -0.05, K.paint('#d49a55', 0.6), 0.004)
    for x, z, q, c in ((-0.515, 0.055, 0.062, '#f3ead8'), (-0.435, 0.055, 0.062, '#8a4a34'), (-0.475, 0.135, 0.064, '#e9a0a8')): A.turn('scoop', [[0.0, 0.052], [q * 0.55, 0.045], [q * 0.88, 0.025], [q, 0.0]], x, -0.05, z, K.paint(c, 0.6), 18, 1)
    for x in (-0.45, 0.45): A.box('hang', x - 0.012, -0.03, 0.34, x + 0.012, 0.0, 0.62, K.paint('#8f9391', 0.4, 0.7, name='si_alu'), 0.002)
