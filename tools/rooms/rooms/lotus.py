# Chinese, Taiwanese, Vietnamese, Thai, hot pot. A pale, quiet hall in front of one wall of fluted lacquer with a round opening in it: through that one sees the big table of the private room, its lamp, and hills painted on the wall behind.
# On the right a kitchen behind glass, where dumplings are folded and steamed, bright as a shop window; along the left wall a bench before lit lattices; round tables under round hollows in the ceiling.
import math
import dining as D

ROOM = dict(w=9.5, d=14.0, h=3.6, front=dict(glass=[-2.9, 2.9], sill=0.45, head=2.85, door=[1.45, 2.45], hinge='r'))
LOOKS = [      # (panel: the lacquer. The script paints it a grayish green, so that its light fits every one of them)
    dict(id='jade', suits=['chinese', 'taiwanese', 'dim_sum', 'cantonese', 'asian'], wall='#ebe5d9', panel='#1f4d42', wood={'lib': 'wood_walnut', 'tint': '#c9ae92'}, seat='#b5703f', tiles='#dfe6dc', accent='#d2a85e', floor={'lib': 'terrazzo'}, art1='inkhills', art5='restroom', letters=5, nameInk='#f0dcae'),
    dict(id='vermilion', suits=['dumpling', 'chinese', 'taiwanese', 'noodle'], wall='#f4f0e7', panel='#a4301f', wood={'lib': 'wood_oak', 'tint': '#cfa877'}, seat='#33363a', tiles='#f6f3ec', accent='#c9a25c', floor={'lib': 'concrete_floor', 'tint': '#e2ddd4'}, front={'lib': 'wood_oak', 'tint': '#cfa877'}, art1='steam', art5='restroom', letters=1, nameInk='#fbe6bb', swap={'lo_lamp': 'eb_globes', 'lo_lamp_l': 'eb_globes_l', 'chair_curve': 'chair_wood'}),
    dict(id='porcelain', suits=['chinese', 'taiwanese', 'dumpling', 'cantonese'], wall='#f3f1ea', panel='#23457a', wood={'lib': 'wood_oak', 'tint': '#c79c69'}, seat='#5f7795', tiles='#eef1f0', tile='#e9edf0', accent='#c9a25c', floor={'lib': 'terrazzo', 'tint': '#f6f8fa'}, art1='pond', art5='restroom', letters=3, nameInk='#f4e7c6', swap={'chair_curve': 'chair_wood'}),
    dict(id='ember', suits=['hot_pot', 'hotpot', 'chinese', 'mongolian', 'sichuan'], wall={'lib': 'concrete_wall', 'tint': '#b9b5ae'}, panel='#1b1c1f', wood={'lib': 'wood_walnut', 'tint': '#8f7864'}, seat={'lib': 'leather', 'tint': '#6d2a24'}, tiles='#3a3d40', accent='#b9774a', floor={'lib': 'tile_slate', 'tint': '#d9d6d0'}, art1='ginkgo', wall2='#2a2320', art5='restroom', letters=1, nameInk='#e9b98a', swap={'chair_curve': 'chair_leather'}),
    dict(id='lemongrass', suits=['thai', 'lao', 'malaysian', 'indonesian', 'asian'], wall='#ece5cf', panel='#28605a', wood={'lib': 'wood_oak', 'tint': '#a8743f'}, seat='#c08a3a', tiles='#c9d9c6', accent='#b98b52', floor={'lib': 'wood_floor', 'tint': '#b98a5e'}, art1='palms', art5='restroom', letters=3, nameInk='#f3e2b4', swap={'lo_lamp': 'eb_basket', 'lo_lamp_s': 'eb_basket_s', 'lo_lamp_l': 'eb_basket_l', 'chair_curve': 'chair_cane', 'chair_chinese': 'chair_cane'}),
    dict(id='saigon', suits=['vietnamese', 'pho', 'asian'], wall='#e9d9ae', panel='#3f6f62', wood={'lib': 'wood_walnut', 'tint': '#a8876b'}, seat='#8a4a35', tiles='#efe9da', accent='#a88a55', floor={'lib': 'tile_pattern'}, art1='terraces', art5='restroom', letters=0, nameInk='#fbf0cf', swap={'lo_lamp': 'eb_basket', 'lo_lamp_s': 'eb_basket_s', 'lo_lamp_l': 'eb_basket_l', 'chair_curve': 'chair_spindle', 'chair_chinese': 'chair_spindle'}),
]
D.looks(LOOKS, front='tiles', top='wood', table='wood', wall2='wall')

def build(K):
    L = LOOKS[0]
    W, H, r = K.w / 2, K.h, K.rnd; P_ = D.plank
    wall = K.mat('plaster_lime', tint='#ebe5d9', slot='wall'); wood = K.mat('wood_walnut', tint='#c9ae92', slot='wood'); lac = K.paint('#4a5a52', 0.22, slot='panel', coat=0.6); base = K.mat('terrazzo', slot='floor'); tile = K.mat('tile_glazed', slot='tiles'); subway = K.mat('tile_glazed', tint='#f4f2ec')
    black = K.mat('steel_black'); steel = K.mat('steel_brushed'); brass = K.mat('brass', slot='accent'); seat = K.mat('velvet', tint='#8c7a66', slot='seat'); white = K.paint('#efece4', 0.85, slot='ceil'); top = K.mat('wood_walnut', tint='#c9ae92', slot='top'); tab = K.mat('wood_walnut', tint='#c9ae92', slot='table'); front = K.mat('tile_glazed', tint='#e6eae2', slot='front'); room2 = K.mat('plaster_lime', tint='#e8e1d3', slot='wall2'); quarry = K.mat('tile_quarry'); glass = K.glass(); warm = K.glow('#ffd29c', 5)
    MY, MX, MZ, MR = 9.85, -1.55, 1.26, 1.32      # the lacquer wall, and the round opening in it: its middle, how big
    GX, G0, G1 = 2.55, 3.6, 8.8      # the kitchen behind glass: its front, from where to where

    # ---- the shell
    K.room(base, wall, white, None); D.floor(K, base, lanes=[([[1.95, 0], [1.6, 3.0], [1.6, 9.4], [MX, 9.4]], 0.4), ([[-2.6, 9.4], [-2.55, 2.5], [1.6, 2.6]], 0.3)], slabs=2.4, joint=brass, lane=0.07); K.box('kfloor', GX, G0, 0, W, MY, 0.005, quarry)
    DX = GX + 0.06; hole = D.arc(MX, MZ, MR, n=72); cut = [p for p in hole if p[1] > 0]; i0 = next(i for i in range(len(hole)) if hole[i][1] <= 0 and hole[(i + 1) % len(hole)][1] > 0); run = [hole[(i0 + 1 + k) % len(hole)] for k in range(len(cut))]; half = math.sqrt(MR ** 2 - MZ ** 2)
    out = [[-W, 0], [MX - half, 0], *run[::-1], [MX + half, 0], [W, 0], [W, H], [-W, H]]
    D.sheet(K, 'moon_b', out, [], lambda u, v: (u, MY + 0.24, v), wall, (0, 1, 0)); core = K.paint('#1a1c1b', 0.6); D.sheet(K, 'moon_f', out, [], lambda u, v: (u, MY + 0.028, v), core, (0, -1, 0))
    ring = [[MX + half, 0], *run, [MX - half, 0]]; D.hoop(K, 'lining', ring, -0.02, 0.26, lambda u, v, w: (u, MY + w, v), brass, False)
    for s, w0, l in ((0.035, -0.02, -1), (0.035, 0.26, 1)): D.hoop(K, 'rim', ring, 0, 1, lambda u, v, w: (u + (u - MX) / MR * s * w, MY + w0, v + (v - MZ) / MR * s * w), brass, False, (0, l, 0)); D.hoop(K, 'rim_o', [[u + (u - MX) / MR * s, v + (v - MZ) / MR * s] for u, v in ring], w0, w0 + 0.045 * -l, lambda u, v, w: (u, MY + w, v), brass, False, 'out')
    # flutes of lacquer, each a half round rod from the floor to the ceiling, or to the edge of the opening
    pitch, V, F = 0.052, [], []; x = -W + pitch / 2
    while x < DX:
        n = 5; L = [(x - math.cos(math.pi * k / (n - 1)) * pitch * 0.48, MY + 0.028 - math.sin(math.pi * k / (n - 1)) * 0.024) for k in range(n)]; cut_ = lambda px: math.sqrt(max(0, (MR + 0.012) ** 2 - (px - MX) ** 2)); hit = any(cut_(p) > 0 for p, _ in L)
        for up in ((1, 0) if hit else (2,)):      # (over the opening, under it, or all the way; cut along its curve)
            o = len(V)
            for px, py in L: q = cut_(px); V += [(px, py, 0 if up == 2 else MZ + q if up else 0), (px, py, H if up else max(0, MZ - q))]
            F += [(o + 2 * k, o + 2 * k + 2, o + 2 * k + 3, o + 2 * k + 1) for k in range(n - 1)]
        x += pitch
    K.smooth(K.add('flutes', V, F, lac), 80); K.block(-W, MY - 0.02, MX - 0.62, MY + 0.26, H); K.block(MX + 0.62, MY - 0.02, W, MY + 0.26, H)
    for a, b in (((-W, 2.35), (-W, 0)), ((-W, 0), (-2.9, 0)), ((2.9, 0), (W, 0)), ((W, 0), (W, G0))): K.sweep('skirt', [a, b], [[0.012, 0], [0.012, 0.085], [0.004, 0.095], [0, 0.095]], wood)

    # ---- the ceiling comes down over the tables, with a round hollow over each of the big ones, lit from its rim
    CZ, C0 = 3.22, 2.95; T = [(-0.55, 4.35, 1.18), (-0.35, 7.45, 1.0)]
    D.sheet(K, 'low', [[-W, C0], [DX, C0], [DX, MY], [-W, MY]], [D.arc(x, y, q, n=56) for x, y, q in T], lambda u, v: (u, v, CZ), white, (0, 0, -1)); K.add('low_f', [(-W, C0, CZ), (DX, C0, CZ), (DX, C0, H), (-W, C0, H)], [(0, 1, 2, 3)], white)
    for x, y, q in T:
        o = D.hoop(K, 'hollow', D.arc(x, y, q, n=56)[::-1], CZ, H - 0.01, lambda u, v, w: (u, v, w), white); D.hoop(K, 'lip', D.arc(x, y, q - 0.05, n=56)[::-1], CZ + 0.04, CZ + 0.10, lambda u, v, w: (u, v, w), white); D.hoop(K, 'lip_b', D.arc(x, y, 1, n=56), q - 0.05, q, lambda u, v, w: (x + (u - x) * w, y + (v - y) * w, CZ + 0.04), white, True, (0, 0, -1)); D.hoop(K, 'led', D.arc(x, y, 1, n=56), q - 0.04, q - 0.012, lambda u, v, w: (x + (u - x) * w, y + (v - y) * w, CZ + 0.085), warm, True, (0, 0, 1))
        for k in range(8): a = k * math.pi / 4; K.lamp('panel', x + math.cos(a) * (q - 0.03), y + math.sin(a) * (q - 0.03), CZ + 0.12, lm=260, k=3000, w=0.6 * q, d=0.03, aim=(x + math.cos(a) * q * 0.55, y + math.sin(a) * q * 0.55, H))

    # ---- the kitchen behind glass
    D.partition(K, 'kend', (GX, G0), (W, G0), 0.12, [], wall, subway); D.partition(K, 'kside', (GX, G1), (GX, MY), 0.12, [(0.12, 1.0, 0, 2.2)], subway, wall, brass)
    K.box('kbase', GX - 0.03, G0 + 0.06, 0.08, GX + 0.03, G1, 0.9, front); K.box('ktoe', GX - 0.01, G0 + 0.06, 0, GX + 0.03, G1, 0.08, black); P_(K, 'ksill', GX - 0.07, G0, 0.9, GX + 0.05, G1, 0.94, top, 0.004); K.block(GX - 0.06, G0, GX + 0.06, G1, H)
    K.box('khead', GX - 0.05, G0, 2.48, GX + 0.05, G1, 2.56, black, 0.003, 1); K.add('kup', [(GX - 0.03, G1, 2.56), (GX - 0.03, G0, 2.56), (GX - 0.03, G0, CZ), (GX - 0.03, G1, CZ)], [(0, 1, 2, 3)], lac); K.add('kup_b', [(GX + 0.03, G0, 2.56), (GX + 0.03, G1, 2.56), (GX + 0.03, G1, H), (GX + 0.03, G0, H)], [(0, 1, 2, 3)], subway)
    n = 5
    for i in range(n + 1): y = G0 + 0.03 + (G1 - G0 - 0.06) * i / n; K.box('mull', GX - 0.022, y - 0.02, 0.94, GX + 0.022, y + 0.02, 2.48, black, 0.002, 1)
    for i in range(n): y0, y1 = [G0 + 0.03 + (G1 - G0 - 0.06) * k / n for k in (i, i + 1)]; K.add('kpane', [(GX, y1 - 0.02, 0.94), (GX, y0 + 0.02, 0.94), (GX, y0 + 0.02, 2.48), (GX, y1 - 0.02, 2.48)], [(0, 1, 2, 3)], glass)
    K.box('kwall', W - 0.01, G0 + 0.06, 0, W, MY, H, subway); K.box('kwall2', GX + 0.06, MY - 0.012, 0, W, MY, H, subway)
    P_(K, 'bench', GX + 0.05, G0 + 0.1, 0.86, GX + 0.62, G1 - 0.1, 0.9, steel, 0.003); [K.box('bleg', GX + 0.56, y - 0.02, 0, GX + 0.6, y + 0.02, 0.86, steel) for y in (G0 + 0.2, 5.4, 7.3, G1 - 0.2)]; P_(K, 'blow', GX + 0.1, G0 + 0.15, 0.3, GX + 0.58, G1 - 0.15, 0.32, steel, 0); K.block(GX, G0, GX + 0.62, G1, 0.9)
    bam = K.mat('wood_ash', tint='#dcb87e'); dough = K.paint('#efe4d0', 0.55)
    def steamer(K):      # four baskets on top of each other, a woven lid
        for i in range(4): z = i * 0.062; K.turn('b', [[0.128, z + 0.004], [0.15, z], [0.153, z + 0.004], [0.153, z + 0.054], [0.148, z + 0.058], [0.138, z + 0.058]], 0, 0, 0, bam, 28)
        K.turn('lid', [[0.153, 0.248], [0.154, 0.268], [0.13, 0.285], [0.07, 0.297], [0.02, 0.3], [0.018, 0.312], [0.0, 0.314]], 0, 0, 0, bam, 28)
    K.own('lo_steamer', steamer)
    def tray(K):      # dumplings in rows on a steel sheet
        K.box('sheet', -0.3, -0.2, 0, 0.3, 0.2, 0.012, steel, 0.003, 1)
        for i in range(6):
            for j in range(4):
                x, y, a = -0.25 + i * 0.1 + r.uniform(-.008, .008), -0.15 + j * 0.1 + r.uniform(-.008, .008), r.random() * 6; q = K.turn('d', [[0.027, 0.012], [0.035, 0.02], [0.034, 0.03], [0.02, 0.043], [0.008, 0.05], [0.009, 0.056], [0.0, 0.057]], x, y, 0, dough, 12); [setattr(v, 'co', v.co + v.normal * 0.0022 * math.sin(math.atan2(v.co.y - y, v.co.x - x) * 6 + a)) for v in q.data.vertices if v.co.z > 0.03]
    K.own('lo_tray', tray)
    for y, m in ((4.05, 0), (4.42, 1), (5.0, 2), (5.65, 2), (6.35, 0), (6.7, 0), (7.6, 2), (8.3, 1)): K.put('lo_steamer' if m == 0 else 'lo_tray' if m == 2 else 'cutting_board', GX + 0.33 + r.uniform(-0.03, 0.03), y, 0.9, h=90 + r.uniform(-6, 6), solid=False)
    for dy in (0.0, 0.33): K.put('lo_steamer', GX + 0.24, 6.42 + dy, 0.9 + (0.0 if dy else 0.31), solid=False) if dy else None
    K.put('stove_wok', W - 0.43, 7.75, h=270); K.put('prep_table', W - 0.38, 6.05, h=270); K.put('fridge_steel', W - 0.42, 4.5, h=270); K.put('range_hood_long', W - 0.012, 7.55, 2.7, h=270, solid=False); [K.put('lo_steamer', W - 0.35, y, 0.9, solid=False) for y in (5.7, 6.05)]; K.put('shelf_wall_steel', W - 0.012, 5.75, 1.6, h=270, solid=False); K.put('pans_hanging', W - 0.012, 9.05, 1.95, h=270, solid=False); K.put('containers', W - 0.35, 6.5, 0.9, h=270, solid=False)
    for y, lm in ((4.7, 2200), (6.5, 2600), (8.3, 2200)): K.lamp('panel', 3.65, y, CZ - 0.05, lm=lm, k=4100, w=0.3, d=1.2); K.box('klight', 3.5, y - 0.6, CZ - 0.045, 3.8, y + 0.6, CZ - 0.02, K.glow('#f4f6ff', 7))
    K.add('kceil', [(GX, G0, CZ - 0.02), (W, G0, CZ - 0.02), (W, MY, CZ - 0.02), (GX, MY, CZ - 0.02)], [(3, 2, 1, 0)], white)

    # ---- where one is received: a low lacquer counter, the name behind it
    P_(K, 'htop', 3.0, 2.12, 1.02, 4.35, 2.62, 1.06, top, 0.006, 2); K.box('hbody', 3.05, 2.17, 0.08, 4.3, 2.58, 1.02, lac, 0.006); K.box('htoe', 3.09, 2.21, 0, 4.26, 2.54, 0.08, black); K.block(3.0, 2.12, 4.35, 2.62, 1.06); K.put('till', 3.95, 2.4, 1.06, h=0, solid=False); K.put('menu_stack', 3.3, 2.36, 1.06, h=170, solid=False); K.put('vase_branch', 4.2, 2.3, 1.06, solid=False)
    K.put('plant_rubber', 4.35, 3.2)
    K.lamp('panel', 3.68, 2.14, 0.985, lm=260, k=2900, w=1.2, d=0.02, aim=(3.68, 2.2, 0.2)); K.box('hled', 3.1, 2.135, 1.012, 4.25, 2.15, 1.02, warm)
    K.box('signb', 2.78, G0 - 0.075, 1.86, 4.6, G0 - 0.06, 2.56, lac, 0.004, 1); D.picture(K, 'sign', 'name', (2.9, G0 - 0.076), (4.48, G0 - 0.076), 1.98, 2.44, 0.002, glow=0.9); K.lamp('spot', 3.7, 2.3, H - 0.1, lm=800, k=3000, deg=55, soft=0.7, r=0.03, aim=(3.7, G0, 2.1)); K.lamp('spot', 3.7, 1.4, H - 0.1, lm=520, k=3000, deg=60, soft=0.7, r=0.03, aim=(3.7, 2.3, 1.0))
    P_(K, 'wait', 4.25, 0.4, 0.34, W, 1.85, 0.41, wood, 0.006, 2); [K.box('wleg', 4.3, y, 0, W, y + 0.05, 0.34, black) for y in (0.5, 1.7)]; K.block(4.25, 0.4, W, 1.85, 0.42)

    # ---- the bench along the wall, lattices over it with light behind them
    L0, L1 = 2.6, 9.7; P_(K, 'lbase', -W, L0, 0.08, -4.27, L1, 0.35, wood, 0.004); K.box('ltoe', -W, L0 + 0.03, 0, -4.33, L1 - 0.03, 0.08, black); K.block(-W, L0, -4.23, L1, 0.46); n = 6; q = (L1 - L0) / n
    for i in range(n): D.soft(K, 'lpad', -W + 0.08, L0 + i * q + 0.004, 0.35, -4.22, L0 + (i + 1) * q - 0.004, 0.455, seat, 0.028, (0.008, 0, 0.018), [], n=6, wob=0.004); D.soft(K, 'lback', -W + 0.02, L0 + i * q + 0.004, 0.5, -W + 0.1, L0 + (i + 1) * q - 0.004, 0.98, seat, 0.028, (0.014, 0, 0.004), [], n=6, wob=0.003)
    P_(K, 'lcap', -W, L0, 0.99, -W + 0.12, L1, 1.02, wood, 0.003); D.lattice(K, 'lo_lattice', q - 0.02, 1.5, wood, (5, 6)); P_(K, 'lhead', -W, L0, 2.54, -W + 0.14, L1, 2.6, wood, 0.003)
    for i in range(n): K.put('lo_lattice', -W + 0.09, L0 + (i + 0.5) * q, 1.03, h=90, solid=False)
    for z, a in ((1.03, 2.2), (2.53, 1.4)): K.lamp('panel', -W + 0.03, (L0 + L1) / 2, z, lm=1500, k=2900, w=0.02, d=L1 - L0 - 0.1, aim=(-W, (L0 + L1) / 2, a)); K.box('lled', -W + 0.02, L0 + 0.02, z - 0.004, -W + 0.035, L1 - 0.02, z + 0.004, warm)
    for i, (y, four) in enumerate(((3.2, 0), (4.4, 0), (5.85, 1), (7.55, 0), (8.85, 0))):
        t = 'l%d' % i
        for dy in ((-0.355, 0.355) if four else (0,)): K.put('table_square', -3.88, y + dy, h=90)
        K.mark('table', -3.88, y, 0.74, id=t, w=0.7, d=1.41 if four else 0.7)
        for dy in ((-0.36, 0.36) if four else (0,)): K.mark('seat', -4.42, y + dy, 0.46, 90, table=t, sort='bench', at=[-2.86, round(y + (0.6 if not four else (0.96 if dy > 0 else -0.96)), 3)], plate=[-4.06, round(y + dy, 3)]); D.seat(K, 'chair_curve', -3.53, y + dy, 270, t, 0.22, at=[-2.85, y + dy], by=0.035, deg=8, out={1: (0.14, 22), 3: (0.08, -14)}.get(i))
        K.lamp('spot', -3.7, y, CZ - 0.02, lm=420, k=3000, deg=46, soft=0.7, r=0.025, aim=(-3.88, y, 0.74)); K.put('downlight', -3.7, y, CZ, solid=False)

    # ---- round tables: a plate that turns in the middle, chairs all round, one large lamp low over each
    def round_(name, q, turn):
        def f(K):
            K.turn('top', [[0.001, 0.708], [q - 0.03, 0.708], [q - 0.004, 0.72], [q, 0.733], [q - 0.003, 0.744], [q - 0.012, 0.747], [0.001, 0.747]], 0, 0, 0, tab, 56); K.turn('drum', [[q * 0.42, 0.0], [q * 0.42, 0.03], [q * 0.36, 0.05], [q * 0.2, 0.36], [q * 0.3, 0.68], [q * 0.4, 0.708]], 0, 0, 0, wood, 32)
            if turn: K.turn('plate', [[0.001, 0.747], [0.08, 0.747], [0.08, 0.768], [turn - 0.008, 0.768], [turn, 0.773], [turn - 0.002, 0.780], [0.001, 0.781]], 0, 0, 0, K.paint('#16181a', 0.08, coat=0.5), 48)
        K.own(name, f, solid=[[-q * 0.72, -q * 0.72, q * 0.72, q * 0.72, 0.75], [-q, -q * 0.4, q, q * 0.4, 0.75], [-q * 0.4, -q, q * 0.4, q, 0.75]])
    round_('lo_round6', 0.66, 0.0); round_('lo_round4', 0.56, 0); round_('lo_round8', 0.80, 0.38)
    def ringof(x, y, q, n, t, a0, at=0.75, skip=(), prop='chair_curve', z=0.45, out={}):
        for i in range(n):
            if i in skip: continue
            h = (a0 + i * 360 / n) % 360; e = D.to(x, y, h, -q); D.seat(K, prop, e[0], e[1], h, t, 0.2, z, at=D.to(x, y, h, -q - at), by=0.03, deg=7, plate=0.19, out=out.get(i))
    x, y, _ = T[0]; K.put('lo_round6', x, y); K.mark('table', x, y, 0.747, id='r0', r=0.66); ringof(x, y, 0.66, 5, 'r0', 18, out={1: (0.15, 22), 3: (0.07, -14)}); x1, y1, _ = T[1]; K.put('lo_round4', x1, y1); K.mark('table', x1, y1, 0.747, id='r1', r=0.56); ringof(x1, y1, 0.56, 4, 'r1', 40, out={2: (0.12, -26)})
    D.drum(K, 'lo_lamp', 0.46, 0.34, brass); D.drum(K, 'lo_lamp_s', 0.21, 0.26, brass, rods=24, n=28); D.drum(K, 'lo_lamp_l', 0.70, 0.46, brass, rods=56, n=56)
    D.hang(K, 'lo_lamp', x, y, 2.02, 0.17, 1300, k=2900, r=0.12, cord=brass); D.hang(K, 'lo_lamp', x1, y1, 1.95, 0.17, 1100, k=2900, r=0.12, cord=brass)
    # by the window: two small ones and one for four
    for i, (x, y, p) in enumerate(((-3.3, 1.42, 'table_square'), (-1.75, 1.2, 'table_round'), (-0.1, 1.15, 'table_round'))):
        t = 'w%d' % i; K.put(p, x, y); K.mark('table', x, y, 0.74, id=t, **(dict(w=0.7, d=0.7) if i == 0 else dict(r=0.375)))
        for h in ((90, 270) if i else (90, 180, 270)): e = D.to(x, y, h, -0.36); D.seat(K, 'chair_curve', e[0], e[1], h, t, 0.21, at=D.to(x, y, h, -0.62, 0.62 if h in (90, 180) else -0.62), by=0.03, deg=8, out={(0, 90): (0.12, 18), (2, 270): (0.15, -26)}.get((i, h)))
        D.hang(K, 'lo_lamp_s', x, y, 2.0, 0.13, 420, k=2900, r=0.08, cord=brass)

    # ---- through the opening: the big table, its lamp, hills on the wall
    PX = 1.3; D.partition(K, 'pside', (PX, MY + 0.24), (PX, K.d), 0.12, [], room2, room2); K.box('p_rear', -W, K.d - 0.008, 0, PX, K.d, H, room2); K.box('p_left', -W, MY + 0.24, 0, -W + 0.008, K.d, H, room2); TX, TY = MX, 12.05; K.put('lo_round8', TX, TY); K.mark('table', TX, TY, 0.747, id='big', r=0.80); ringof(TX, TY, 0.80, 8, 'big', 0, 0.67, (0,), 'chair_chinese', 0.47, {3: (0.10, 12), 6: (0.14, -16)})
    D.hang(K, 'lo_lamp_l', TX, TY, 2.12, 0.23, 2300, k=2900, r=0.16, cord=brass); D.picture(K, 'inkhills', 'art1', (-4.2, K.d), (1.0, K.d), 0.75, 2.75, 0.03, frame=wood, wide=0.03, deep=0.04)
    for i in range(4): x = -3.4 + i * 1.2; K.lamp('spot', x, 12.75, H - 0.08, lm=620, k=3100, deg=62, soft=0.8, r=0.03, aim=(x, K.d, 1.9)); K.put('downlight', x, 12.75, H, solid=False)
    for k in range(9): a = (200 - k * 27.5) * D.D2R; K.lamp('panel', MX + math.cos(a) * (MR + 0.05), MY - 0.03, MZ + math.sin(a) * (MR + 0.05), lm=110, k=2900, w=0.6, d=0.02, aim=(MX + math.cos(a) * (MR + 0.6), MY + 0.03, MZ + math.sin(a) * (MR + 0.6)))
    D.hoop(K, 'halo', ring, 0.0, 1.0, lambda u, v, w: (u + (u - MX) / MR * (0.036 + 0.014 * w), MY - 0.012, v + (v - MZ) / MR * (0.036 + 0.014 * w)), warm, False, (0, -1, 0))
    K.put('vase_pampas', -4.3, 10.6); K.put('vase_e', PX - 0.45, 13.3)
    D.door(K, 1.85, MY - 0.03, 180, leaf=lac, frame=brass, metal=brass, sign=K.slot('art5', 0.15, 0.15)); K.put('exit_sign', 1.85, MY - 0.05, 2.45, h=180, solid=False)

    # ---- lamps for the way in and along the glass
    for x, y in ((1.75, 1.2), (1.6, 3.6), (1.6, 5.6), (1.6, 7.6), (1.5, 9.3), (-2.3, 6.0), (-2.4, 9.3)): z = H if y < C0 else CZ; K.lamp('spot', x, y, z - 0.02, lm=480, k=3000, deg=70, soft=0.8, r=0.03); K.put('downlight', x, y, z, solid=False)

    # ---- what stands on the tables
    x, y, _ = T[0]; D.on(K, x, y, 0.747, 20, ('chopstick_jar', 0.05, 0.05), ('sauce_bottles', -0.08, 0.0), ('tea_pot', 0.02, -0.12)); x, y, _ = T[1]; D.on(K, x, y, 0.747, 70, ('chopstick_jar', 0.03, 0.08), ('sauce_bottles', -0.06, -0.02), ('tea_cups', 0.16, -0.1))
    for y, q in ((3.2, 'sauce_bottles'), (4.4, 'tea_pot_white'), (5.5, 'chopstick_jar'), (6.2, 'sauce_bottles'), (7.55, 'chopstick_jar'), (8.85, 'sauce_bottles')): D.on(K, -3.88, y, 0.745, 270, (q, -0.24, 0.02))
    D.on(K, TX, TY, 0.781, 0, ('tea_pot_white', 0.1, 0.12), ('sauce_bottles', -0.14, 0.02), ('tea_cups', 0.08, -0.16), ('vase_small', -0.05, 0.2)); D.on(K, -3.4, 1.35, 0.745, 0, ('chopstick_jar', 0.0, 0.05)); D.on(K, -1.75, 1.2, 0.745, 90, ('vase_small', 0.0, 0.0)); D.on(K, -0.1, 1.15, 0.745, 90, ('candle_votive', 0.05, 0.0), ('menu', -0.1, 0.05, 30))
    K.put('ware_handbag', -4.42, 6.88, 0.474, h=84, solid=False); K.put('umbrella_stand', 2.98, 0.32); D.on(K, *T[1][:2], 0.747, 200, ('napkin_crumpled', 0.28, -0.3, 20))      # what people have put down

    # ---- the small things
    D.fittings(K, [('exit', 1.95, 0.0, 0, 3.05), ('switch', 3.2, 0.0, 0, 1.14, 3), ('thermostat', 3.2, 0.0, 0, 1.5), ('notice', 3.6, 0.0, 0, 1.35, 0.21, 0.28), ('notice', 3.86, 0.0, 0, 1.42, 0.15, 0.21), ('fire_alarm', 4.2, 0.0, 0, 1.2), ('extinguisher', W, 2.15, 270, 0.95), ('outlet', W, 1.0, 270), ('outlet', -W, 0.9, 90), ('outlet', -3.4, 0.0, 0), ('vent', -W, 1.4, 90, 3.15, 0.6, 0.2), ('speaker', -W, 2.2, 90, 2.85), ('hooks', -W, 2.25, 90, 1.62, 3), ('switch', PX - 0.06, MY + 0.8, 270), ('outlet', -W, 12.0, 90)],
        [('sprinkler', -2.2, 1.5), ('sprinkler', 1.6, 2.2), ('sprinkler', -2.4, 4.4, CZ), ('sprinkler', 1.5, 6.6, CZ), ('sprinkler', -2.4, 8.4, CZ), ('sprinkler', -3.6, 11.4), ('smoke', 0.6, 2.4), ('smoke', 1.2, 8.6, CZ), ('camera', 2.2, 3.3, CZ), ('vent', -3.2, 0.7), ('vent', 1.0, 0.9), ('vent', 1.55, 4.6, CZ), ('vent', 1.55, 8.6, CZ), ('vent', -2.35, 7.2, CZ), ('speaker', 0.9, 5.8, CZ)])

    # ---- who stands and walks where
    way = lambda *p, **k: K.mark('way', 0, 0, pts=[list(q) for q in p], **k)
    way((1.95, 0), (1.9, 1.3), (1.7, 3.0), (1.6, 6.0), (1.6, 9.4), (0.2, 9.45), (MX, 9.5), (MX, 10.56)); way((MX, 9.5), (-2.65, 9.4), (-2.6, 6.0), (-2.5, 2.55), (-1.0, 2.3), (1.7, 3.0)); way((1.9, 1.3), (0.85, 0.5), (-0.9, 0.42), (-2.6, 0.45), (-3.95, 0.5)); way((-2.5, 2.55), (-3.1, 2.42), (-3.9, 2.3)); way((1.9, 1.3), (3.2, 1.45)); way((MX, 10.56), (-2.75, 10.58), (-3.2, 11.2), (-3.26, 12.6), (-2.95, 13.35), (-2.3, 13.69), (-0.85, 13.69), (-0.1, 13.4), (0.27, 12.6), (0.27, 11.4), (-0.25, 10.6), (MX, 10.56)); way((1.6, 6.0), (-2.6, 6.0)); way((1.6, 9.4), (2.55, 9.42), (3.4, 9.3), (3.5, 8.7), (3.5, 4.4), staff=1); way((1.7, 3.0), (2.8, 3.1), (3.6, 3.08), staff=1)
    K.mark('stand', 3.6, 3.05, h=180, role='host'); K.mark('stand', 3.55, 5.0, h=270, role='cook'); K.mark('stand', 3.55, 6.1, h=270, role='cook'); K.mark('stand', 3.52, 7.7, h=90, role='cook'); K.mark('stand', 1.35, 9.6, h=180, role='server')
    for x, y, z in ((GX + 0.36, 4.05, 1.24), (GX + 0.36, 6.42, 1.24), (W - 0.35, 5.88, 1.24), (W - 0.45, 7.5, 1.1)): K.mark('steam', x, y, z)
    K.mark('order', 3.6, 1.7, 1.06, 0, at=[3.5, 2.3]); K.mark('idle', 2.9, 1.15, h=30, role='queue', n=3)

    K.cam('a', (1.95, 0.45, 1.6), (-0.6, 8.0, 1.35), 20); K.cam('b', (-1.55, 9.7, 1.6), (0.6, 1.0, 1.3), 20); K.cam('c', (-4.3, 5.4, 1.15), (0.8, 8.0, 1.3), 22); K.cam('d', (-0.4, 7.0, 1.5), (-1.6, 12.0, 1.35), 30)
