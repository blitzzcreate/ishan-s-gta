# Indian, Persian, Afghan, Turkish, the Levant, Mexican, Latin. Thick limewashed walls and a row of deep arches: in each a bench and a table, tiles behind it, light from the crown. At the end an arch as wide as a stage, and in it the fire,
# under a copper hood. A bar of patterned tile on the right, more small arches behind it for bottles and jars; a wall of pierced blocks by the door; lamps of pierced brass that throw their pattern on everything.
import bpy, math
import dining as D

ROOM = dict(w=9.0, d=12.5, h=3.5, front=dict(glass=[-2.9, 2.9], sill=0.45, head=2.85, door=[1.45, 2.45], hinge='r'))
LOOKS = [
    dict(id='saffron', suits=['indian', 'pakistani', 'nepalese', 'bangladeshi'], wall='#e8cfb0', panel='#6e2d45', wood={'lib': 'wood_walnut', 'tint': '#c9a88a'}, seat='#1f5d63', tiles='#2f7a80', cement={'lib': 'tile_pattern', 'tint': '#dfe6d6'}, accent='#c9994f', cloth='#a63a2e', floor='#d9b49c', art1='arches', art2='blocks', art3='stars', art5='restroom', letters=5, nameInk='#f3dcae'),
    dict(id='turquoise', suits=['persian', 'arab', 'lebanese', 'middle_eastern', 'mediterranean', 'afghan'], wall='#f0e9dc', panel='#1d7078', wood={'lib': 'wood_walnut', 'tint': '#b99676'}, seat='#7c2b33', tiles='#2a5f94', cement={'lib': 'tile_pattern_blue', 'tint': '#efe6d8'}, accent='#c49a55', cloth='#1d7078', floor='#cfc4b4', art1='stars', art2='inkhills', art3='blocks', art5='restroom', letters=3, nameInk='#f0dfb8'),
    dict(id='kilim', front={'lib': 'wood_walnut', 'tint': '#a5856a'}, suits=['turkish', 'afghan', 'kebab', 'arab', 'mediterranean', 'moroccan', 'hookah'], wall='#d9c5a8', panel='#5b2f24', wood={'lib': 'wood_walnut', 'tint': '#a5856a'}, seat='#97402f', tiles='#b3572f', accent='#b9774a', cloth='#97402f', floor='#c79f88', art1='blocks', art2='stars', art3='dunes', art5='restroom', letters=0, nameInk='#f2dcb0'),
    dict(id='casa', suits=['mexican', 'latin', 'tex-mex', 'spanish', 'southwestern'], wall='#f3e8d6', panel='#c9583a', wood={'lib': 'wood_oak', 'tint': '#a8743f'}, seat='#2c6a5a', tiles={'lib': 'tile_white', 'tint': '#5f93a8'}, accent='#8f8a80', cloth='#d0567a', floor='#e2a98c', art1='agave', art2='dunes', art3='arches', art5='restroom', letters=1, nameInk='#fff0d4', cement={'lib': 'tile_pattern_blue', 'tint': '#f3ead8'}, swap={'chair_velvet': 'chair_cane', 'mortar': 'tortilla_press'}),
    dict(id='andes', front={'lib': 'wood_oak', 'tint': '#a87f50'}, suits=['peruvian', 'latin', 'mexican', 'southwestern', 'brazilian'], wall='#e8dcc6', panel='#2c4d48', wood={'lib': 'wood_oak', 'tint': '#b88a55'}, seat='#bf7f35', tiles='#dcd2bc', accent='#b98b52', cloth='#bf7f35', floor='#cbb9a4', art1='dunes', art2='agave', art3='patches', art5='restroom', letters=1, nameInk='#f6e6c2', swap={'chair_velvet': 'chair_leather'}),
]
D.looks(LOOKS, top='wood', table='wood', wall2='wall', front='cement', floor2='cement')

def build(K):
    L = LOOKS[0]; W, H, r = K.w / 2, K.h, K.rnd; P_ = D.plank
    wall = K.mat('plaster_lime', tint='#dcc3a6', slot='wall'); wood = K.mat('wood_walnut', tint='#c9a88a', slot='wood'); tile = K.mat('tile_glazed', tint='#5c8286', slot='tiles'); pattern = K.mat('tile_pattern', tint='#efe3d2', slot='floor2'); front = K.mat('tile_pattern', tint='#efe3d2', slot='front'); top = K.mat('wood_walnut', tint='#c9a88a', slot='top'); tab = K.mat('wood_walnut', tint='#c9a88a', slot='table'); inside = K.mat('plaster_lime', tint='#dcc3a6', slot='wall2'); cotto = K.mat('tile_cotto', tint='#e0c0ae', slot='floor'); seat = K.mat('velvet', tint='#4f6a6c', slot='seat')
    black = K.mat('steel_black'); steel = K.mat('steel_brushed'); brass = K.mat('brass', tint='#d8b06a', slot='accent'); copper = K.mat('copper', tint='#e0a37c'); deep = K.paint('#6a5650', 0.7, slot='panel'); quarry = K.mat('tile_quarry'); subway = K.mat('tile_glazed', tint='#efe9dd'); warm = K.glow('#ffc78a', 5); soot = K.paint('#1d1a18', 0.9)
    D.crockery(K, ('#d9c7a6', '#2f6f74', '#8f3b34', '#c9853a')); AX, RY = -3.75, 9.9      # the face of the arches, the wall with the fire

    # ---- the shell, wooden beams under the ceiling
    K.room(cotto, wall, K.paint('#efe6d6', 0.9, slot='ceil'), None, rear=subway, left=inside); K.box('kfloor', -W, RY + 0.1, 0, W, K.d, 0.005, quarry)
    D.floor(K, cotto, y1=RY + 0.1, lanes=[([[1.8, 0], [1.75, 9.5]], 0.36), ([[1.7, 9.4], [-2.05, 9.4], [-2.05, 1.3], [1.7, 1.2]], 0.3)]); D.floor(K, pattern, -1.72, 1.75, 1.18, 9.05, 0.004, lanes=[([[1.6, 0], [1.6, 9]], 0.3)], edge=0.05, name='carpet')
    for a, b in (((-1.76, 1.71), (1.22, 1.75)), ((-1.76, 9.05), (1.22, 9.09)), ((-1.76, 1.75), (-1.72, 9.05)), ((1.18, 1.75), (1.22, 9.05))): K.box('edge', *a, 0, *b, 0.005, K.paint('#2a2320', 0.4))
    for i in range(7): y = 0.75 + i * 1.4; P_(K, 'beam', -W, y - 0.07, H - 0.2, W, y + 0.07, H, wood, 0.012, 2)
    for a, b in (((-W, 1.15), (-W, 0)), ((-W, 0), (-2.9, 0)), ((2.9, 0), (W, 0)), ((W, 0), (W, RY))): K.sweep('skirt', [a, b], [[0.014, 0], [0.014, 0.11], [0.004, 0.12], [0, 0.12]], tile)

    # ---- four deep arches along the left wall
    N0, NP, NW, SP = 1.35, 2.08, 1.74, 1.36; out = [[N0 - 0.2, 0]]; paths = []
    for i in range(4): c = N0 + NP * (i + 0.5); A = D.arch(c - NW / 2, c + NW / 2, SP, point=0.16); paths.append((c, A)); out += A
    N1 = N0 + 4 * NP + 0.2; out += [[N1, 0], [N1, H], [N0 - 0.2, H]]; D.sheet(K, 'arcade', out, [], lambda u, v: (AX, u, v), wall, (1, 0, 0)); K.add('arc_end', [(-W, N0 - 0.2, 0), (AX, N0 - 0.2, 0), (AX, N0 - 0.2, H), (-W, N0 - 0.2, H)], [(0, 1, 2, 3)], wall); K.add('arc_end2', [(AX, N1, 0), (-W, N1, 0), (-W, N1, H), (AX, N1, H)], [(0, 1, 2, 3)], wall)
    def ibench(K):      # the bench in an arch: a wall of plaster with a wooden seat, thick cushions, loose pillows
        h = NW / 2; K.box('mass', -h + 0.002, -0.56, 0, h - 0.002, 0, 0.33, wall); P_(K, 'lip', -h + 0.002, -0.58, 0.33, h - 0.002, 0, 0.36, wood, 0.004); D.soft(K, 'pad', -h + 0.01, -0.57, 0.36, h - 0.01, -0.02, 0.46, seat, 0.03, (0, 0.01, 0.02), [(0, 0.0, 0.012)], n=8, wob=0.005); D.soft(K, 'back', -h + 0.01, -0.1, 0.5, h - 0.01, 0.0, 0.93, seat, 0.03, (0, 0.016, 0.006), [(0, x, 0.014) for x in (-0.52, -0.17, 0.17, 0.52)], n=10, wob=0.004)
    K.own('sp_bench', ibench)
    def ptable(K): P_(K, 'top', -0.4, -0.58, 0.705, 0.4, 0.58, 0.745, tab, 0.008, 3); K.turn('foot', [[0.24, 0], [0.24, 0.012], [0.05, 0.03], [0.036, 0.06], [0.036, 0.66], [0.1, 0.705]], 0, 0, 0, black, 24)
    K.own('sp_table', ptable, solid=[[-0.4, -0.58, 0.4, 0.58, 0.75]])
    def pillow(K): D.soft(K, 'p', -0.2, -0.06, 0, 0.2, 0.06, 0.38, K.mat('linen', slot='tint'), 0.05, (0.0, 0.05, 0.0), n=5, wob=0.012)
    K.own('sp_pillow', pillow)
    for i, (c, A) in enumerate(paths):
        D.hoop(K, 'soffit', A, AX, -W, lambda u, v, w: (w, u, v), inside, False); q = [[(u - c) * 1.055 + c, SP + (v - SP) * 1.055 if v > SP else v] for u, v in A]; D.hoop(K, 'trim', q, AX + 0.016, AX, lambda u, v, w: (w, u, v), wall, False, 'out'); D.sheet(K, 'trim_f', q + A[::-1], [], lambda u, v: (AX + 0.016, u, v), wall, (1, 0, 0)); K.block(-W, c - NP / 2 - 0.02, AX, c - NW / 2, H); K.block(-W, c + NW / 2, AX, c + NP / 2 + 0.02, H); K.block(-W, c - NW / 2, -W + 0.6, c + NW / 2, 0.95)
        K.box('ntile', -W + 0.001, c - NW / 2, 0.9, -W + 0.012, c + NW / 2, SP + 0.02, tile); K.put('sp_bench', -W + 0.012, c, h=90, solid=False)
        t = 'n%d' % i; K.put('sp_table', -3.45, c); K.mark('table', -3.45, c, 0.745, id=t, w=0.8, d=1.16)
        for d in (-0.29, 0.29): K.mark('seat', -4.12, c + d, 0.47, 90, table=t, sort='bench', at=[-2.95, round(c + (0.82 if d > 0 else -0.82), 3)], plate=[-3.66, round(c + d, 3)]); D.seat(K, 'chair_velvet', -3.05, c + d, 270, t, 0.22, at=[-2.3, c + d], by=0.03, deg=6, out={(0, 1): (0.13, 18), (2, 0): (0.17, -24), (3, 1): (0.07, 12)}.get((i, int(d > 0))))
        K.lamp('panel', AX - 0.12, c, SP + NW / 2 - 0.02, lm=1000, k=2800, w=0.03, d=0.7, aim=(-W + 0.1, c, 0.9)); K.box('led', AX - 0.16, c - 0.35, SP + NW / 2 * 1.02 + 0.02, AX - 0.13, c + 0.35, SP + NW / 2 * 1.02 + 0.028, warm)
        for d, col, a in ((-0.62, '#c9803a', 14), (0.55, '#8f3b34', -10), (0.25, '#d9c08a', 5) if i % 2 else (-0.3, '#3f6b63', 8)): o = K.put('sp_pillow', -W + 0.24, c + d, 0.475, h=90 + a, solid=False, tint=col); o.rotation_euler[0] = -0.25

    # ---- the fire: a wide arch with the grill in it under a hood of copper
    FX = -1.2; A = D.arch(FX - 1.45, FX + 1.45, 1.55, rise=1.12, n=28, point=0.16); A = [[u, max(v, 1.02)] for u, v in A]; hole = A[1:-1] if A[0][1] == A[1][1] else A; D1 = D.arch(2.25, 3.15, 1.65, point=0.16); small = [D.arch(x, x + 0.44, z, n=12, foot=z - 0.34, point=0.16) for x in (0.72, 1.36) for z in (1.42, 2.12)]
    o = [[-W, 0], *D1, [W, 0], [W, H], [-W, H]]; D.sheet(K, 'fire_f', o, [hole, *small], lambda u, v: (u, RY, v), wall, (0, -1, 0)); D.sheet(K, 'fire_b', o, [hole], lambda u, v: (u, RY + 0.3, v), subway, (0, 1, 0)); D.hoop(K, 'fire_r', hole, RY, RY + 0.3, lambda u, v, w: (u, w, v), tile); D.hoop(K, 'door_r', D1, RY, RY + 0.3, lambda u, v, w: (u, w, v), wall, False); K.block(-W, RY, 2.25, RY + 0.3, H); K.block(3.15, RY, W, RY + 0.3, H)
    for q in small: D.hoop(K, 'small_r', q, RY, RY + 0.2, lambda u, v, w: (u, w, v), wall); D.sheet(K, 'small_b', q, [], lambda u, v: (u, RY + 0.2, v), tile, (0, -1, 0)); m = q[len(q) // 2]; K.lamp('panel', m[0], RY + 0.05, m[1] - 0.02, lm=70, k=2700, w=0.2, d=0.02)
    for (x, z), n in zip([(x + 0.22, z - 0.34) for x in (0.72, 1.36) for z in (1.42, 2.12)], ('pot_brass', 'vase_b', 'vase_brass_c', 'jug_metal')): K.put(n, x, RY + 0.1, z, h=180 + r.uniform(-30, 30), solid=False)
    P_(K, 'ledge', FX - 1.5, RY - 0.16, 1.0, FX + 1.5, RY + 0.32, 1.04, wood, 0.006, 2); hood = [(-0.85, -0.5, 0), (0.85, -0.5, 0), (0.85, 0.5, 0), (-0.85, 0.5, 0), (-0.85, -0.5, 0.16), (0.85, -0.5, 0.16), (0.85, 0.5, 0.16), (-0.85, 0.5, 0.16), (-0.26, -0.2, 1.05), (0.26, -0.2, 1.05), (0.26, 0.3, 1.05), (-0.26, 0.3, 1.05), (-0.26, -0.2, 1.6), (0.26, -0.2, 1.6), (0.26, 0.3, 1.6), (-0.26, 0.3, 1.6)]
    o = K.add('hood', [(FX + a, 11.05 + b, 1.92 + c) for a, b, c in hood], [(4 * j + i, 4 * j + (i + 1) % 4, 4 * j + 4 + (i + 1) % 4, 4 * j + 4 + i) for j in range(3) for i in range(4)], copper); K.bevel(o, 0.012, 2, 20); K.add('hood_in', [(FX + a, 11.05 + b, 1.94) for a, b in ((-0.83, -0.48), (0.83, -0.48), (0.83, 0.48), (-0.83, 0.48))], [(3, 2, 1, 0)], soot)
    K.box('hearth', FX - 0.95, 10.55, 0, FX + 0.95, 11.6, 0.86, tile); K.box('grate', FX - 0.85, 10.62, 0.86, FX + 0.85, 11.5, 0.95, black, 0.004, 1); K.box('pit', FX - 0.8, 10.68, 0.9, FX + 0.8, 11.44, 0.952, soot); K.block(FX - 0.95, 10.55, FX + 0.95, 11.6, 0.95)
    emb = K.glow('#ff5a1c', 4); hot = K.glow('#ffa045', 8)
    for i in range(46): x, y, s = FX + r.uniform(-0.74, 0.74), r.uniform(10.72, 11.4), r.uniform(0.02, 0.045); D.soft(K, 'coal', x - s, y - s, 0.945, x + s, y + s * r.uniform(.6, 1), 0.955 + s, hot if r.random() < 0.18 else emb if r.random() < 0.55 else soot, 0.012, (0, 0, 0), n=1, s=1)
    for i in range(15): x = FX - 0.78 + i * 0.111; K.pipe('bar', [(x, 10.64, 1.02), (x, 11.48, 1.02)], 0.006, black, 5, res=1)
    K.lamp('bulb', FX, 11.0, 1.08, lm=900, k=1900, r=0.25); K.lamp('spot', FX, 11.0, 1.9, lm=700, k=2700, deg=100, soft=0.6, r=0.05); [K.mark('flame', FX + a, 11.05 + b, 0.96, 180, w=0.06 + 0.05 * r.random(), hh=0.08 + 0.1 * r.random()) for a, b in ((-0.5, 0.1), (-0.22, -0.12), (0.05, 0.15), (0.3, -0.05), (0.55, 0.12), (-0.05, -0.2))]; K.mark('steam', FX, 11.05, 1.1); K.mark('steam', 0.7, 11.9, 1.1)
    D.door(K, 3.9, RY, 180, 0.7, 2.0, leaf=wood, frame=wood, metal=brass, sign=K.slot('art5', 0.15, 0.15)); K.put('exit_sign', 2.7, RY - 0.01, 2.62, h=180, solid=False)

    # ---- the bar: tile in front, a thick wooden top, three lit arches behind it
    B0, B1 = 4.35, 9.0; P_(K, 'btop', 2.78, B0 - 0.06, 1.03, 3.42, B1 + 0.04, 1.085, top, 0.014, 3); K.box('bfront', 3.02, B0, 0.12, 3.08, B1, 1.03, front); K.box('btoe', 3.08, B0 + 0.03, 0, 3.12, B1, 0.12, black); K.box('bback', 3.34, B0, 0, 3.38, B1, 1.03, wood); [K.box('bend', 3.02, y, 0, 3.38, y + 0.05, 1.03, tile) for y in (B0, B1 - 0.05)]; K.block(2.8, B0 - 0.06, 3.42, B1, 1.09)
    K.pipe('brail', [(2.82, B0 + 0.05, 0.2), (2.82, B1 - 0.05, 0.2)], 0.018, brass, 12, res=1); [K.pipe('brk', [(2.82, y, 0.2), (3.02, y, 0.2)], 0.009, brass, 6, res=1) for y in (4.7, 6.1, 7.4, 8.7)]; K.lamp('panel', 2.96, (B0 + B1) / 2, 1.02, lm=700, k=2900, w=0.02, d=B1 - B0 - 0.2, aim=(3.03, (B0 + B1) / 2, 0.4)); K.box('bled', 2.94, B0 + 0.05, 1.022, 2.965, B1 - 0.05, 1.03, warm)
    for i in range(6): y = B0 + 0.42 + i * 0.75; D.seat(K, 'stool_leather', 2.78, y, 90, 'bar', 0.22, 0.75, 'stool', at=[1.98, y], by=0.025, deg=8, plate=0.2, out={1: (0.13, 26), 4: (0.09, -34)}.get(i))
    K.mark('table', 3.05, (B0 + B1) / 2, 1.085, id='bar', w=0.55, d=B1 - B0); BB = 4.14; q = [D.arch(4.5 + i * 1.5, 5.82 + i * 1.5, 1.95, n=16, foot=1.0, rise=0.62, point=0.16) for i in range(3)]; D.sheet(K, 'bbf', [[B0, 0], [B1, 0], [B1, H], [B0, H]], q, lambda u, v: (BB, u, v), wall, (-1, 0, 0)); [K.add('bb_e', [(BB, y, 0), (W, y, 0), (W, y, H), (BB, y, H)], [(0, 1, 2, 3)], wall) for y in (B0, B1)]; K.block(BB - 0.02, B0, W, B1, H); P_(K, 'bbtop', BB - 0.02, B0, 0.96, BB + 0.02, B1, 1.0, wood, 0.003)
    for i, p in enumerate(q):
        D.hoop(K, 'bb_r', p, BB, W, lambda u, v, w: (w, u, v), deep); D.sheet(K, 'bb_b', p, [], lambda u, v: (W - 0.01, u, v), deep, (-1, 0, 0)); y0, y1 = p[0][0], p[-1][0]
        for z in (1.0, 1.42, 1.84): P_(K, 'bshelf', BB + 0.03, y0, z - 0.02, W, y1, z, wood, 0.002); K.lamp('panel', W - 0.06, (y0 + y1) / 2, z + 0.40, lm=140, k=2800, w=0.02, d=1.1); K.box('bsl', W - 0.05, y0 + 0.08, z + 0.378, W - 0.035, y1 - 0.08, z + 0.386, warm)
        for j, z in enumerate((1.0, 1.42, 1.84)): [K.put(n, 4.3, y0 + a, z, h=270, solid=False) for n, a in ((('liquor_row', 0.5), ('vase_b', 1.13)), (('bottles_plain', 0.35), ('pot_brass', 0.82), ('dn_bowls_b', 1.12)), (('dn_bowls', 0.18), ('dn_plates_b', 0.42), ('vase_brass_c', 0.62), ('bottles_plain', 0.95)))[(i + j) % 3]]

    # ---- by the door: a wall of pierced blocks, a bench before it, the host
    def block(K):      # 0.3 square: a frame, and a four-leaved opening
        w, d = 0.15, 0.05; O = [[-w, -w], [w, -w], [w, w], [-w, w]]; holes = [[[0.048 * math.cos(t) + a * 0.062, 0.048 * math.sin(t) + b * 0.062] for t in [2 * math.pi * k / 10 for k in range(10)]] for a, b in ((1, 1), (-1, 1), (1, -1), (-1, -1))]
        for y, s in ((-d, -1), (d, 1)): D.sheet(K, 'bf', O, holes, lambda u, v: (u, y, v), wall, (0, s, 0))
        for q in holes: D.hoop(K, 'bh', q, -d, d, lambda u, v, w: (u, w, v), wall)
        K.box('mort', -w, -d + 0.008, -w - 0.004, w, d - 0.008, -w, wall)
    K.own('sp_block', block); me = K.kept['prop:sp_block'][0]
    def blocks(K):      # three columns of them as one thing
        for i in range(3):
            for j in range(11): o = bpy.data.objects.new('b', me.copy()); K.col['shell'].objects.link(o); o.location = ((i - 1) * 0.304, 0, 0.15 + j * 0.304)
    K.own('sp_blocks', blocks); [K.put('sp_blocks', 3.164 + i * 0.912, 3.62, h=180, solid=False) for i in range(2)]
    K.block(2.7, 3.55, W, 3.69, H); P_(K, 'wait', 2.75, 3.08, 0.38, W, 3.52, 0.44, wood, 0.006, 2); K.box('wmass', 2.85, 3.14, 0, W, 3.52, 0.38, wall); K.block(2.75, 3.08, W, 3.52, 0.45); [K.put('sp_pillow', x, 3.42, 0.445, h=180 + a, solid=False, tint=c) for x, a, c in ((3.2, 8, '#8f3b34'), (3.6, -6, '#c9803a'), (4.2, 4, '#3f6b63'))]
    P_(K, 'htop', 0.35, 1.0, 1.06, 0.95, 1.4, 1.1, wood, 0.006, 2); K.box('hbody', 0.4, 1.05, 0, 0.9, 1.36, 1.06, tile, 0.004, 1); K.block(0.35, 1.0, 0.95, 1.4, 1.1); K.mark('stand', 0.62, 1.72, h=180, role='host'); K.put('menu_stack', 0.55, 1.2, 1.1, h=170, solid=False); D.on(K, 0.82, 1.18, 1.1, 0, ('candle_lamp', 0, 0))
    D.picture(K, 'sign', 'name', (W, 2.85), (W, 0.85), 1.75, 2.3, 0.02); K.lamp('spot', 3.0, 1.85, H - 0.3, lm=800, k=2900, deg=56, soft=0.7, r=0.03, aim=(W, 1.85, 2.0)); D.picture(K, 'art1', 'art1', (-W, 0.18), (-W, 0.98), 1.25, 2.3, 0.02, frame=wood); K.lamp('spot', -3.4, 0.6, H - 0.3, lm=380, k=2900, deg=44, soft=0.7, r=0.03, aim=(-W, 0.58, 1.75))

    # ---- tables in the middle, on the carpet of tiles, and by the window
    for i, (x, y, p, a, four) in enumerate(((-0.45, 2.75, 'sp_table', 0, 1), (0.15, 4.62, 'table_round', 65, 0), (-0.5, 6.35, 'sp_table', 0, 1), (0.2, 8.2, 'table_round', 70, 0))):
        t = 'm%d' % i; K.put(p, x, y, h=180); K.mark('table', x, y, 0.745, id=t, **(dict(w=0.8, d=1.16) if four else dict(r=0.375)))
        for k, (h, d) in enumerate(((90, -0.29), (90, 0.29), (270, -0.29), (270, 0.29)) if four else ((a, 0), (a + 180, 0))): e = D.to(x, y + (d if four else 0), h, -0.4 if four else -0.375); D.seat(K, 'chair_velvet', e[0], e[1], h, t, 0.22, at=D.to(e[0], e[1], h, -0.72), by=0.035, deg=8, out={(0, 2): (0.13, 20), (1, 0): (0.08, 16), (2, 1): (0.17, -20), (3, 1): (0.10, 26)}.get((i, k)))
    for i, (x, y) in enumerate(((-2.35, 0.75), (-0.75, 0.72))):
        t = 'w%d' % i; K.put('table_round', x, y); K.mark('table', x, y, 0.74, id=t, r=0.375)
        for h in (90, 270): e = D.to(x, y, h, -0.375); D.seat(K, 'chair_velvet', e[0], e[1], h, t, 0.22, at=D.to(x, y, h, -0.6, 0.55 if h > 180 else -0.55), by=0.03, deg=9, out=(0.12, -22) if i and h == 270 else None)

    # ---- the lamps
    s = lambda q, k=1.0: [[a * q, (b - 0.5) * q * k] for a, b in [[0.10, 0.0], [0.36, 0.09], [0.5, 0.27], [0.5, 0.5], [0.42, 0.68], [0.26, 0.86], [0.12, 0.98], [0.09, 1.05]]]
    D.pierced(K, 'sp_lamp_a', s(0.46, 1.0), brass, (20, 10), 0.86); D.pierced(K, 'sp_lamp_b', s(0.30, 1.35), brass, (14, 10), 0.86); D.pierced(K, 'sp_lamp_c', [[0.30, -0.12], [0.30, -0.09], [0.27, 0.02], [0.19, 0.12], [0.09, 0.18], [0.03, 0.2]], brass, (20, 6))
    for n, x, y, z, u, lm in (('sp_lamp_a', -0.45, 2.75, 2.1, 0.24, 1700), ('sp_lamp_b', 0.15, 4.35, 2.45, 0.22, 900), ('sp_lamp_b', -0.35, 4.95, 2.1, 0.22, 900), ('sp_lamp_a', -0.5, 6.35, 2.15, 0.24, 1700), ('sp_lamp_b', 0.3, 7.6, 2.5, 0.22, 900), ('sp_lamp_a', 0.2, 8.2, 2.05, 0.24, 1700), ('sp_lamp_c', 3.05, 5.2, 1.95, 0.2, 800), ('sp_lamp_c', 3.05, 6.7, 1.95, 0.2, 800), ('sp_lamp_c', 3.05, 8.2, 1.95, 0.2, 800), ('sp_lamp_b', 3.6, 2.2, 2.3, 0.22, 900)): o = D.hang(K, n, x, y, z, u, lm, k=2800, r=0.018, cord=brass); o.visible_shadow = True
    for x, y in ((1.75, 1.3), (1.75, 3.6), (1.8, 6.2), (1.75, 8.6), (-2.05, 4.4), (-2.05, 8.0)): K.lamp('spot', x, y, H - 0.22, lm=950, k=3000, deg=76, soft=0.8, r=0.03); K.put('track_lamp', x, y, H - 0.1, h=180, solid=False)

    for x, y in ((-3.45, 2.39), (-3.45, 4.47), (-3.45, 6.55), (-3.45, 8.63), (-0.45, 2.75), (0.15, 4.62), (-0.5, 6.35), (0.2, 8.2), (-2.35, 0.75), (-0.75, 0.72)): K.lamp('spot', x + 0.25, y + 0.1, H - 0.2, lm=520, k=3000, deg=34, soft=0.6, r=0.025, aim=(x, y, 0.75))      # a narrow light on every table
    K.lamp('spot', 1.3, 8.9, H - 0.2, lm=900, k=3000, deg=60, soft=0.7, r=0.03, aim=(1.1, RY, 1.7)); K.lamp('spot', -3.2, 8.9, H - 0.2, lm=700, k=3000, deg=60, soft=0.7, r=0.03, aim=(-3.4, RY, 1.8)); K.lamp('spot', 3.3, 2.4, H - 0.2, lm=900, k=3000, deg=70, soft=0.7, r=0.03, aim=(3.6, 3.6, 1.6))

    # ---- the kitchen behind the fire
    for x, lm in ((-3.3, 1300), (1.6, 1700)): K.lamp('panel', x, 11.4, 2.95, lm=lm, k=3800, w=1.2, d=0.3); K.box('klight', x - 0.6, 11.25, 2.96, x + 0.6, 11.55, 2.985, K.glow('#fff4e6', 7))
    D.line(K, K.d, [('prep_table', -3.4), ('stove_wok', 0.75), ('fridge_steel', 2.3), ('sink_steel', 3.75), ('range_hood_long', 0.9, 2.72), ('shelf_wall_steel', -3.4, 1.55), ('pans_hanging', -1.5, 1.95)]); D.on(K, -3.4, 12.12, 0.9, 180, ('cutting_board', 0.3, 0.0), ('containers', -0.3, 0.0)); [K.put(n, x, 12.42, 1.62, h=180, solid=False) for n, x in ()]

    # ---- what stands on the tables
    for c, _ in paths: D.on(K, -3.72, c, 0.745, 270, ('candle_votive', 0.0, 0.02), ('salt_pepper', 0.14, 0.0), *([('menu', -0.3, -0.2, 40)] if c < 4 else []))
    for x, y in ((-0.45, 2.75), (-0.5, 6.35)): D.on(K, x, y, 0.745, 0, ('candle_votive', 0.0, 0.1), ('salt_pepper', 0.08, -0.05), ('vase_brass_d', -0.1, -0.02))
    for x, y in ((0.15, 4.62), (0.2, 8.2), (-2.35, 0.75), (-0.75, 0.72)): D.on(K, x, y, 0.745, 30, ('candle_votive', 0.02, 0.05), ('salt_pepper', -0.08, 0.0))
    D.on(K, 3.2, 4.65, 1.085, 90, ('vase_branch', 0.0, 0.0)); D.on(K, 3.2, 7.1, 1.085, 90, ('spice_bowls', 0.0, 0.05), ('mortar', 0.36, 0.02)); D.on(K, 3.2, 8.75, 1.085, 90, ('till', 0.0, 0.0, 180)); [D.on(K, 3.0, 4.77 + i * 0.75, 1.085, 90, ('napkin', 0.2, 0.0)) for i in (0, 2, 3, 5)]
    # what people have put down
    K.put('ware_handbag', -4.22, paths[1][0] + 0.7, 0.475, h=78, solid=False); K.put('ware_tote', -4.3, paths[3][0] - 0.72, 0.475, h=96, solid=False, tint='#8a7350'); K.put('umbrella_stand', 2.55, 0.32); D.on(K, 3.0, 5.52, 1.085, 90, ('napkin_crumpled', 0.1, 0.05, 30))

    # ---- the small things
    D.fittings(K, [('exit', 1.95, 0.0, 0, 3.02), ('switch', 3.2, 0.0, 0, 1.14, 3), ('thermostat', 3.2, 0.0, 0, 1.5), ('notice', 3.55, 0.0, 0, 1.35, 0.21, 0.28), ('notice', 3.82, 0.0, 0, 1.42, 0.15, 0.21), ('extinguisher', W, 0.5, 270, 0.95), ('outlet', W, 2.7, 270), ('outlet', -3.4, 0.0, 0), ('outlet', -3.4, RY, 180), ('switch', 3.36, RY, 180, 1.14), ('vent', -3.6, RY, 180, 2.95, 0.6, 0.2), ('vent', 3.9, RY, 180, 2.95, 0.6, 0.2), ('speaker', AX, 1.27, 90, 2.75), ('speaker', AX, 9.75, 90, 2.75), ('hooks', W, 3.0, 270, 1.6, 3)],
        [('sprinkler', -2.6, 1.45), ('sprinkler', 0.8, 2.85), ('sprinkler', -1.3, 4.2), ('sprinkler', 1.0, 7.05), ('sprinkler', -1.6, 8.4), ('sprinkler', 3.6, 1.4), ('smoke', 0.9, 1.4), ('smoke', 1.2, 5.6), ('camera', 1.3, 2.9), ('vent', -2.7, 2.85), ('vent', 1.9, 4.2), ('vent', 1.9, 8.4)])

    # ---- who stands and walks where
    way = lambda *p, **k: K.mark('way', 0, 0, pts=[list(q) for q in p], **k)
    way((1.95, 0), (1.75, 1.3), (1.72, 3.6), (1.72, 9.4), (-0.5, 9.42), (-2.02, 9.4), (-2.02, 1.55), (0.0, 1.66), (1.05, 1.8), (1.74, 1.8)); way((1.75, 1.3), (3.3, 2.0), (3.4, 2.7)); way((1.72, 9.4), (2.7, 9.45), (2.7, 10.85), (0.75, 11.05), staff=1); way((2.7, 9.45), (3.78, 9.42), (3.78, 4.7), staff=1); way((0.75, 11.05), (0.2, 10.5), staff=1)
    K.mark('stand', 3.74, 5.6, h=270, role='bartender'); K.mark('stand', 3.74, 7.6, h=270, role='bartender'); K.mark('stand', 0.12, 11.0, h=270, role='cook'); K.mark('stand', 1.1, 11.02, h=0, role='cook'); K.mark('stand', 1.4, 9.5, h=200, role='server')
    K.mark('order', 2.4, 8.95, 1.085, 90, at=[2.95, 8.9]); K.mark('idle', 3.0, 2.3, h=300, role='queue', n=3); K.mark('idle', 2.35, 4.15, h=30, role='bar')

    K.cam('a', (1.9, 0.45, 1.6), (-0.6, 8.0, 1.4), 20); K.cam('b', (0.9, 9.45, 1.6), (0.2, 1.0, 1.35), 20); K.cam('c', (-4.0, 5.95, 1.15), (0.8, 8.4, 1.4), 22); K.cam('d', (0.9, 6.8, 1.5), (-1.2, 11.0, 1.55), 30)
