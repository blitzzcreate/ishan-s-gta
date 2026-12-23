# Ice cream, bubble tea, juice, dessert. Small and bright: terrazzo underfoot, the walls in two colors that meet in one long wave, a counter with round corners in upright tiles. The cold case with its tubs stands to the left of the till,
# boards hang over it, cups and syrups on shelves under three round arches behind; across from it a bench runs into the wall, with small tables and a row of round lamps.
import math
import dining as D

ROOM = dict(w=6.0, d=9.0, h=3.3, front=dict(glass=[-2.2, 2.2], sill=0.45, head=2.85, door=[0.75, 1.75], hinge='r'))
LOOKS = [      # (panel: below the wave)
    dict(id='sorbet', suits=['ice_cream', 'gelato', 'dessert', 'frozen_yogurt'], wall='#fbf3e6', panel='#eda3a4', wood='#e6c79c', seat='#c9565b', tiles='#f7efe4', accent='#d2aa62', floor={'lib': 'terrazzo'}, art1='drips', art2='one_cone', art3='one_berry', art5='restroom', letters=6, nameInk='#c9484f'),
    dict(id='mint', suits=['ice_cream', 'gelato', 'frozen_yogurt', 'dessert'], wall='#f7f4ea', panel='#8fc4b0', wood='#e6c79c', seat='#2f6f63', tiles='#e6f1ea', accent='#c9a25c', floor={'lib': 'terrazzo'}, art1='wall_cones', art2='one_cone', art3='one_citrus', art5='restroom', letters=1, nameInk='#2f6f63'),
    dict(id='milktea', suits=['bubble_tea', 'tea', 'asian', 'dessert'], wall='#f4ead9', panel='#b98a63', wood={'lib': 'wood_oak', 'tint': '#c99f6e'}, seat='#5b3a29', tiles='#efe4d2', accent='#b5914f', floor={'lib': 'concrete_floor', 'tint': '#dfd8cc'}, front={'lib': 'wood_oak', 'tint': '#c99f6e'}, art1='pearls', art2='one_cup', art3='inkhills', art5='restroom', letters=1, nameInk='#5b3a29', swap={'stool_wire': 'stool_wood', 'chair_shell': 'chair_curve'}),
    dict(id='matcha', suits=['bubble_tea', 'tea', 'dessert', 'japanese'], wall='#f3f0e2', panel='#7d9460', wood={'lib': 'wood_ash', 'tint': '#dcc197'}, seat='#4a5b38', tiles='#e9ebd9', accent='#b5914f', floor={'lib': 'concrete_floor', 'tint': '#d9d6cd'}, front={'lib': 'wood_ash', 'tint': '#dcc197'}, art1='ginkgo', art2='bamboo', art3='one_cup', art5='restroom', letters=3, nameInk='#3e4d2f', swap={'chair_shell': 'chair_curve', 'stool_wire': 'stool_wood'}),
    dict(id='citrus', suits=['juice', 'smoothie', 'healthy', 'fast_food'], wall='#fbf5e2', panel='#f0a63a', wood='#e6c79c', seat='#3f7f4f', tiles='#fbf3dc', accent='#c9cac9', floor={'lib': 'terrazzo'}, art1='wall_fruit', art2='one_citrus', art3='one_avocado', art5='restroom', letters=1, nameInk='#d9572b'),
    dict(id='berry', suits=['dessert', 'donut', 'bakery', 'chocolate'], wall='#f6eef0', panel='#8c4a6b', wood={'lib': 'wood_walnut', 'tint': '#c9a88a'}, seat='#d98a9c', tiles='#f3e4e6', accent='#d2aa62', floor={'lib': 'tile_check'}, art1='drips', art2='one_berry', art3='one_cone', art5='restroom', letters=5, nameInk='#7a3557', swap={'chair_shell': 'chair_velvet'}),
]
D.looks(LOOKS, front='tiles', table='tile')

def build(K):
    L = LOOKS[0]; W, H, r = K.w / 2, K.h, K.rnd; P_ = D.plank
    wall = K.mat('plaster_smooth', tint='#f4efe4', slot='wall'); low = K.mat('plaster_smooth', tint='#c4b9ae', slot='panel'); oak = K.mat('wood_ash', tint=L['wood'], slot='wood'); tile = K.mat('tile_finger', tint=L['tiles'], slot='tiles'); floor = K.mat('terrazzo', slot='floor'); seat = K.mat('velvet', tint='#a08078', slot='seat')
    black = K.mat('steel_black'); steel = K.mat('steel_brushed'); brass = K.mat('brass', tint=L['accent'], slot='accent'); stone = K.mat('terrazzo', tint='#fbf7ef', slot='top'); white = K.paint('#f6f3ec', 0.8, slot='ceil'); front = K.mat('tile_finger', tint=L['front'], slot='front'); glass = K.glass(); warm = K.glow('#ffe0b8', 6)
    RY = 7.0      # the wall behind which things are made

    # ---- the shell: the wave runs round the room at the height of one's chest, higher toward the back
    K.room(floor, wall, white, None); D.floor(K, floor, lanes=[([[1.25, 0], [0.9, 2.0], [-0.7, 2.9], [-0.7, 5.9]], 0.4)], slabs=1.55, joint=brass, lane=0.06); wave = lambda s: 1.30 + 0.05 * s + 0.16 * math.sin(s * 1.15 + 0.6) + 0.05 * math.sin(s * 2.7)
    def band(name, a, b, s0, n):      # the lower color, as a sheet just before the wall
        Lx, Ly = b[0] - a[0], b[1] - a[1]; V = [(a[0] + Lx * i / n, a[1] + Ly * i / n, z) for i in range(n + 1) for z in (0.0, wave(s0 + math.hypot(Lx, Ly) * i / n))]; K.add(name, V, [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(n)], low)
    band('low_l', (-W + 0.004, 0), (-W + 0.004, RY), 0, 60); band('low_b', (-W, RY - 0.004), (-0.6, RY - 0.004), 7.0, 20); band('low_r', (W - 0.004, RY), (W - 0.004, 0), 14, 60); band('low_f', (W, 0.004), (2.2, 0.004), 21, 8); band('low_f2', (-2.2, 0.004), (-W, 0.004), 23, 8)
    for a, b in (((-W, RY), (-W, 0)), ((-W, 0), (-2.2, 0)), ((2.2, 0), (W, 0)), ((W, 0), (W, 2.5))): K.sweep('skirt', [a, b], [[0.01, 0], [0.01, 0.06], [0.004, 0.07], [0, 0.07]], brass)
    q = [D.arch(x, x + 0.98, 1.95, n=18, foot=1.02) for x in (-0.28, 0.86, 2.0 - 0.06)]; o = [[-W, 0], [-2.15, 0], [-2.15, 2.1], [-1.35, 2.1], [-1.35, 0], [W, 0], [W, H], [-W, H]]; D.sheet(K, 'back', o, q, lambda u, v: (u, RY, v), wall, (0, -1, 0)); K.block(-W, RY, -2.15, RY + 0.2, H); K.block(-1.35, RY, W, RY + 0.3, H)
    for p in q:
        D.hoop(K, 'niche', p, RY, RY + 0.26, lambda u, v, w: (u, w, v), low); D.sheet(K, 'niche_b', p, [], lambda u, v: (u, RY + 0.26, v), tile, (0, -1, 0)); x0, x1 = p[0][0], p[-1][0]; m = (x0 + x1) / 2
        D.hoop(K, 'nrim', p, 0, 1, lambda u, v, w: (u + (u - m) * 0.045 * w, RY - 0.006, v + max(0, v - 1.95) * 0.05 * w), brass, False, (0, -1, 0))
        for z in (1.02, 1.42, 1.82): P_(K, 'nshelf', x0, RY + 0.02, z - 0.02, x1, RY + 0.25, z, oak, 0.002); K.lamp('panel', m, RY + 0.06, z + (0.38 if z < 1.8 else 0.5), lm=130, k=3100, w=0.8, d=0.02); K.box('nled', x0 + 0.06, RY + 0.05, z + 0.372, x1 - 0.06, RY + 0.065, z + 0.38, warm) if z < 1.8 else None
    things = [('stack_paper_cups', 0.2), ('syrup_bottles', 0.62), ('jar_cookies', 0.25), ('stack_cups', 0.7), ('vase_a', 0.2), ('stack_paper_cups', 0.5), ('jar_beans', 0.8), ('fruit_lemon', 0.3), ('syrup_bottles', 0.65), ('plant_small_b', 0.3), ('stack_lids', 0.7), ('jar_cookies', 0.45), ('bowl_stack', 0.25), ('vase_c', 0.7), ('stack_paper_cups', 0.3), ('plant_small_d', 0.72)]
    for i in range(18): n, a = things[i % len(things)]; K.put(n, q[i // 6][0][0] + 0.06 + a * 0.86 * (0.5 if i % 2 == 0 else 1), RY + 0.13, (1.02, 1.42, 1.82)[(i // 2) % 3], h=180 + r.uniform(-12, 12), solid=False)
    # what is behind: a small workroom seen through the doorway
    K.box('kwall', -W, 8.99, 0, W, 9.0, H, K.mat('tile_glazed', tint='#f4f2ec')); K.put('fridge_steel', -2.0, 8.55, h=180); K.put('shelf_wire', -0.6, 8.6, h=180); K.lamp('panel', -1.6, 8.0, 3.1, lm=1500, k=4000, w=0.9, d=0.25); K.box('klight', -2.05, 7.88, 3.13, -1.15, 8.12, 3.16, K.glow('#f6f6ff', 7)); D.hoop(K, 'dway', [[-1.35, 0], [-1.35, 2.1], [-2.15, 2.1], [-2.15, 0]], RY, RY + 0.12, lambda u, v, w: (u, w, v), oak, False)

    # ---- the counter: a rounded corner toward the door, upright tiles, a stone top; first the cold case, then the till
    CX, C0, C1, R = 0.72, 2.75, 5.2, 0.42      # its face, from where to where, how round its corner is
    path = [[CX, C1 + 0.4]] + [[CX, C0 + R]] + [[CX + R - R * math.cos(t), C0 + R - R * math.sin(t)] for t in [math.pi / 2 * k / 10 for k in range(1, 11)]] + [[W, C0]]
    def run(name, off, z0, z1, m, cap=None):
        P = [[u + (off if v > C0 + R - 1e-6 else 0), v + (off if u >= CX + R - 1e-6 and v <= C0 + 1e-6 else 0)] for u, v in path]; c = (CX + R, C0 + R)
        P = [[c[0] - (R - off) * math.cos(t), c[1] - (R - off) * math.sin(t)] if 0 < k < 12 else None for k, t in enumerate([0] + [math.pi / 2 * j / 10 for j in range(0, 11)] + [0])]; P = [[CX + off, C1 + 0.4]] + [p for p in P if p] + [[W, C0 + off]]
        V = [(u, v, z) for u, v in P for z in (z0, z1)]; o = K.add(name, V, [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(len(P) - 1)], m); s = 0; u_ = o.data.uv_layers['uv'].data; D_ = [0]
        for a, b in zip(P, P[1:]): s += math.hypot(b[0] - a[0], b[1] - a[1]); D_.append(s)
        for p in o.data.polygons:
            for li in p.loop_indices: vi = o.data.loops[li].vertex_index; u_[li].uv = (D_[vi // 2], V[vi][2])      # (the tiles go round the corner)
        return K.smooth(o, 60), P
    run('cfront', 0.0, 0.1, 0.98, front); run('ctoe', 0.05, 0, 0.1, black); _, T0 = run('cnose', -0.03, 0.98, 1.03, stone); D.sheet(K, 'ctop', T0 + [[W, C0 + 0.62], [CX + 0.62, C0 + 0.62 + 0.0], [CX + 0.62, C1 + 0.4]], [], lambda u, v: (u, v, 1.03), stone, (0, 0, 1)); D.sheet(K, 'cunder', T0 + [[W, C0 + 0.1], [CX + 0.1, C0 + 0.5], [CX + 0.1, C1 + 0.4]], [], lambda u, v: (u, v, 0.98), stone, (0, 0, -1))
    K.box('cback', CX + 0.58, C0 + 0.6, 0, CX + 0.62, C1 + 0.4, 1.0, oak); K.box('cback2', CX + 0.62, C0 + 0.58, 0, W, C0 + 0.62, 1.0, oak); K.block(CX - 0.03, C0 - 0.03, CX + 0.62, C1 + 0.4, 1.03); K.block(CX, C0 - 0.03, W, C0 + 0.62, 1.03)
    for a, b, w, d in ((CX - 0.02, (C0 + R + C1 + 0.4) / 2, 0.02, C1 - C0 - 0.2), ((CX + R + W) / 2, C0 - 0.02, W - CX - R - 0.1, 0.02)): K.lamp('panel', a, b, 0.965, lm=520, k=3100, w=w, d=d, aim=(a + (0.04 if w < d else 0), b + (0.04 if d < w else 0), 0.3))
    # the case: a bent pane, tubs in two rows, each with its own swirl
    S0, S1 = 3.55, 5.55; K.box('cbase', CX + 0.05, S0, 1.03, CX + 0.62, S1, 1.07, steel, 0.003); arc = [(CX + 0.05, 1.07), (CX + 0.04, 1.24), (CX + 0.07, 1.35), (CX + 0.15, 1.41), (CX + 0.5, 1.43)]; n = len(arc); K.add('cpane', [(a, y, z) for y in (S0, S1) for a, z in arc], [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)], glass, smooth=True); K.box('clid', CX + 0.38, S0, 1.425, CX + 0.62, S1, 1.45, steel, 0.003)
    for y in (S0, S1): K.add('cheek', [(a, y, z) for a, z in arc + [(CX + 0.62, 1.43), (CX + 0.62, 1.07)]], [tuple(range(n + 2)) if y == S1 else tuple(range(n + 2))[::-1]], glass)
    K.box('cled', CX + 0.4, S0 + 0.03, 1.416, CX + 0.43, S1 - 0.03, 1.425, K.glow('#fff3e0', 9)); K.lamp('panel', CX + 0.36, (S0 + S1) / 2, 1.41, lm=620, k=3800, w=0.03, d=S1 - S0 - 0.1, aim=(CX + 0.26, (S0 + S1) / 2, 1.0))
    flav = ['#f7ecd4', '#5a3424', '#e98a9a', '#a9cfa5', '#f2c65a', '#c98a55', '#f4b8a4', '#7d5a86', '#efe3c9', '#8f5f3f', '#d9576a', '#b9d3df', '#efd9a0', '#3f2a22']; sorts = ('vanilla', 'berry', 'pistachio', 'choc', 'mango', 'coffee', 'mint', 'lemon')
    for i in range(7):
        for j in range(2):
            y, x = S0 + 0.16 + i * 0.28, CX + 0.2 + j * 0.24; c = K.paint(flav[(i * 2 + j * 5) % 14], 0.55); K.box('tub', x - 0.11, y - 0.13, 1.06, x + 0.11, y + 0.13, 1.135, steel, 0.003, 1); a0 = r.random() * 6; k = r.uniform(0.6, 1.1); j == 0 and K.box('tag', x - 0.03, y - 0.004, 1.15, x + 0.03, y - 0.002, 1.18, K.paint('#fbf8f0', 0.6)); ice = 'gelato_' + sorts[(i * 2 + j * 3) % 8]
            if D.have(ice): K.put(ice, x, y, 1.135, h=270 if r.random() < 0.5 else 90, solid=False); continue
            o = D.soft(K, 'ice', x - 0.102, y - 0.122, 1.07, x + 0.102, y + 0.122, 1.13, c, 0.02, (0, 0, 0.03 + 0.02 * r.random()), n=13, s=1, wob=0.004); sg = 1 if r.random() < 0.5 else -1
            for v in o.data.vertices:      # drawn up with a spatula, in waves that lean to one side
                if v.co.z > 1.12: u, w = (v.co.x - x) / 0.1, (v.co.y - y) / 0.12; e = max(0, 1 - u * u) * max(0, 1 - w * w); v.co.z += 0.013 * k * (1 - abs(math.sin(w * 4.2 + u * 1.3 * sg + a0))) ** 1.4 * e ** 0.5 + 0.012 * sg * u * e
            K.tone(o, lambda x_, y_, z_: 0.80 + 0.20 * min(1, max(0, (z_ - 1.13) / 0.045)))
    K.put('till', 1.75, C0 + 0.3, 1.03, h=0, solid=False); K.put('card_reader', 1.78, C0 + 0.06, 1.03, h=180, solid=False); K.put('tip_jar', 2.2, C0 + 0.14, 1.03, solid=False); K.put('napkin_dispenser', 2.55, C0 + 0.2, 1.03, h=180, solid=False); K.put('straws', 1.3, C0 + 0.2, 1.03, solid=False); K.put('vase_flowers', 2.78, C0 + 0.35, 1.03, solid=False)
    # the bench behind, under the arches
    P_(K, 'btop', -0.6, RY - 0.6, 0.9, W, RY, 0.94, stone, 0.004); K.box('blow', -0.58, RY - 0.56, 0.08, W, RY, 0.9, oak); K.box('btoe', -0.55, RY - 0.5, 0, W, RY, 0.08, black); K.block(-0.6, RY - 0.6, W, RY, 0.94); [K.box('bgap', -0.58 + k * 0.6 - 0.002, RY - 0.563, 0.09, -0.58 + k * 0.6 + 0.002, RY - 0.557, 0.89, black) for k in range(1, 6)]
    for n, x in (('blender', 0.1), ('blender', 0.4), ('juice_dispenser', 1.05), ('sink_hand', 1.8), ('espresso_machine', 2.45)): K.put(n, x, RY - 0.32, 0.94, h=180, solid=False)
    for i in range(3): x = 0.2 + i * 1.02; D.picture(K, 'board', 'board', (x - 0.47, RY - 0.02), (x + 0.47, RY - 0.02), 2.56, 3.14, 0.012, frame=oak, wide=0.018, glow=0.2)

    # ---- across from it: a bench along the wall, small round tables, a row of lamps; the picture over it follows the wave
    P_(K, 'sbase', -W, 1.55, 0.07, -2.5, 6.2, 0.34, oak, 0.004); K.box('stoe', -W, 1.58, 0, -2.55, 6.17, 0.07, black); K.block(-W, 1.5, -2.46, 6.25, 0.46)
    for i in range(4): D.soft(K, 'spad', -W + 0.06, 1.56 + i * 1.16, 0.34, -2.46, 1.56 + i * 1.16 + 1.152, 0.455, seat, 0.03, (0.008, 0, 0.02), [], n=6, wob=0.004); D.soft(K, 'sback', -W + 0.004, 1.56 + i * 1.16, 0.5, -W + 0.09, 1.56 + i * 1.16 + 1.152, 0.92, seat, 0.034, (0.018, 0, 0.006), [], n=6, wob=0.004)
    for i, y in enumerate((2.1, 3.25, 4.5, 5.6)):
        t = 's%d' % i; K.put('table_marble', -2.1, y); K.mark('table', -2.1, y, 0.74, id=t, r=0.3); K.mark('seat', -2.66, y, 0.46, 90, table=t, sort='bench', at=[-1.15, round(y + (0.56 if i else -0.5), 3)], plate=[-2.24, y]); D.seat(K, 'chair_shell', -1.8, y, 270, t, 0.24, at=[-1.1, y], by=0.03, deg=10, plate=0.17, out={1: (0.12, 24)}.get(i))
        D.pendant(K, 'pendant_globe', -2.1, y, 1.86, lm=620, k=3000, lamp='bulb', r=0.1, up=0.14)
    D.picture(K, 'art1', 'art1', (-W, 2.2), (-W, 5.4), 1.95, 2.95, 0.02, frame=oak, wide=0.025, deep=0.03); [K.lamp('spot', -1.9, y, H - 0.08, lm=420, k=3200, deg=58, soft=0.8, r=0.03, aim=(-W, y, 2.4)) for y in (2.9, 4.7)]
    # the bar in the window
    P_(K, 'wbar', -2.16, 0.03, 1.0, 0.5, 0.36, 1.04, oak, 0.005, 2); K.block(-2.16, 0, 0.5, 0.36, 1.05); [K.box('wl', x - 0.018, 0.05, 0, x + 0.018, 0.086, 1.0, brass, 0.002, 1) for x in (-2.0, 0.36)]; K.mark('table', -0.83, 0.2, 1.04, id='win', w=2.6, d=0.33)
    for i in range(4): x = -1.8 + i * 0.66; D.seat(K, 'stool_wire', x, 0.36, 180, 'win', 0.18, 0.75, 'stool', at=[x, 1.1], by=0.04, deg=25, plate=0.16, out={2: (0.14, 30)}.get(i))
    # to wait by the door, bins, the name in light over the bench behind the counter
    K.put('trash_cabinet', W - 0.32, 0.55, h=270); K.put('high_chair', W - 0.35, 1.25, h=250); K.put('plant_rubber', -2.6, 0.8)
    D.picture(K, 'sign', 'name', (W, 5.9), (W, 3.7), 1.95, 2.6, 0.03); K.lamp('spot', 1.4, 4.8, H - 0.06, lm=650, k=3100, deg=60, soft=0.7, r=0.03, aim=(W, 4.8, 2.25)); D.picture(K, 'art2', 'art2', (W, 2.3), (W, 1.75), 1.62, 2.3, 0.01, frame=oak); D.picture(K, 'art3', 'art3', (W, 1.55), (W, 1.0), 1.62, 2.3, 0.01, frame=oak)

    # ---- light from the ceiling: one long bent line of light that follows the counter, a few spots
    B = [(-0.25, 6.2), (-0.25, 3.0), (0.2, 2.1), (1.1, 1.75), (2.6, 1.75)]; import bpy
    P = [];
    for i in range(len(B) - 1):
        for k in range(10): t = k / 10; p0, p1, p2, p3 = B[max(0, i - 1)], B[i], B[i + 1], B[min(len(B) - 1, i + 2)]; P.append(tuple(0.5 * (2 * p1[c] + (p2[c] - p0[c]) * t + (2 * p0[c] - 5 * p1[c] + 4 * p2[c] - p3[c]) * t * t + (3 * p1[c] - p0[c] - 3 * p2[c] + p3[c]) * t ** 3) for c in (0, 1)))
    P.append(B[-1]); D.ribbon(K, 'line', [(x, y, 2.78) for x, y in P], 0.017, K.glow('#fff0dc', 8), 8); D.ribbon(K, 'line_b', [(x, y, 2.8) for x, y in P], 0.02, brass, 8); [D.ribbon(K, 'lw', [(x, y, 2.8), (x, y, H)], 0.0016, black, 4) for x, y in P[2::7]]
    for a, b in zip(P[::4], P[4::4]): m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2); K.lamp('panel', m[0], m[1], 2.76, lm=620, k=3300, w=0.03 + abs(b[0] - a[0]), d=0.03 + abs(b[1] - a[1]))
    for x, y in ((1.4, 0.9), (1.75, 3.0), (1.6, 5.4)): K.lamp('spot', x, y, H - 0.03, lm=460, k=3300, deg=64, soft=0.8, r=0.03); K.put('downlight', x, y, H, solid=False)

    # ---- what stands on the tables
    for y, q in ((2.1, 'vase_small'), (3.25, 'napkin_dispenser'), (4.5, 'menu_stand'), (5.6, 'cup_used')): D.on(K, -2.1, y, 0.745, 270, (q, -0.14, 0.05))
    D.on(K, -0.1, 0.2, 1.04, 180, ('succulent', 0.0, 0.04)); D.on(K, -2.0, 0.2, 1.04, 180, ('napkin_dispenser', 0.0, 0.04))

    # ---- the small things
    D.fittings(K, [('exit', 1.25, 0.0, 0, 3.02), ('switch', 2.55, 0.0, 0, 1.14, 2), ('thermostat', 2.55, 0.0, 0, 1.5), ('notice', 2.8, 0.0, 0, 1.4, 0.21, 0.28), ('outlet', W, 2.5, 270), ('outlet', -W, 1.2, 90), ('outlet', -2.6, 0.0, 0), ('outlet', 0.75, RY, 180, 1.05), ('outlet', 1.5, RY, 180, 1.05), ('vent', -W, 6.6, 90, 2.9, 0.5, 0.18), ('speaker', -W, 0.35, 90, 2.7), ('speaker', W, 6.7, 270, 2.7)],
        [('sprinkler', -1.2, 1.3), ('sprinkler', 1.9, 1.3), ('sprinkler', -1.2, 5.0), ('sprinkler', 1.4, 4.4), ('smoke', 0.6, 1.0), ('camera', 0.4, 6.4), ('vent', -1.4, 3.0), ('vent', 1.9, 6.0)])

    # ---- who stands and walks where
    way = lambda *p, **k: K.mark('way', 0, 0, pts=[list(q) for q in p], **k)
    way((1.25, 0), (1.25, 1.2), (0.95, 1.95), (0.0, 2.3), (-0.7, 2.9), (-0.7, 5.9), (-1.75, 6.5), (-1.75, 7.6)); way((1.25, 1.2), (-0.6, 1.5), (-1.0, 1.55), (-0.7, 2.9)); way((-0.7, 5.9), (0.35, 5.98), (1.72, 5.95), (1.72, 3.9), (2.4, 3.8), staff=1)
    K.mark('order', 1.75, 2.25, 1.03, 0, at=[1.5, C0 + 0.18]); K.mark('order', 0.25, 4.6, 1.03, 90, at=[CX + 0.02, 4.6]); K.mark('idle', 0.7, 2.05, h=90, role='queue', n=3); K.mark('idle', 0.2, 5.2, h=90, role='browse')
    K.mark('stand', 1.78, 3.72, h=180, role='cashier'); K.mark('stand', 1.72, 4.7, h=270, role='server'); K.mark('stand', 1.6, 5.98, h=0, role='barista')

    K.cam('a', (1.2, 0.4, 1.6), (-0.1, 6.0, 1.35), 19); K.cam('b', (-1.75, 6.75, 1.6), (0.6, 0.6, 1.3), 19); K.cam('c', (-2.6, 4.5, 1.15), (1.8, 3.9, 1.35), 20); K.cam('d', (-0.35, 3.0, 1.55), (1.3, 5.2, 1.25), 28)
