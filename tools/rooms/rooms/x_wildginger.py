# Wild Ginger in Bellevue, after photographs of it. By the windows the bar: a long board of honey-colored teak that falls to the floor at its end, olive stools, and over it a gilded vault, open like a shell toward the door,
# with bottles on lit shelves and a column of dark rods that stands in it; before the panes high tables under three great shades, black ribs outside and cane within. Behind it a long hall like a nave: booths with tall wooden backs
# on both sides under white ceilings, dark lattices hanging over them, small tables along a dark carpet, globes of amber glass under a black ceiling; at its end, behind strings, a room for one party under a swarm of wire balls.
import math, json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent)); import dining as D, parts as P, fronts as S

W_, FH, CH, T = 5.4, 4.3, 3.2, 0.26      # half the width, the height of the house, the white ceilings over the booths; how thick the front is
DX, SILL, HEAD, T0, T1 = (-4.75, -3.62), 0.72, 2.95, 3.14, 3.95; BAYS = ((-3.15, -1.52), (-0.50, 1.58), (2.60, 5.22)); SX, HALF = 9.35, 5.95      # the door; the panes and the row over them; where the middle of the room is along the house, and how far to each side the front is ours
ROOM = dict(w=2 * W_, d=21.2, h=FH, seed=41, front=dict(glass=[DX[0], 5.25], sill=SILL, head=T1, door=[DX[0], DX[1]], hinge='l', wall=T, own=True, at=dict(b='1326151868', wall=11, s=SX), gate=dict(a=[DX[0] + 0.05, 0.0], b=[DX[1] - 0.05, 0.0]), cuts=[[11, SX - HALF, SX + HALF, 4.58]]))
LOOKS = [dict(id='house', suits=['asian'], art1='dunes', art2='palms', art3='terraces', art5='restroom', letters=2, nameInk='#f2d488')]


def build(K):
    W, H, r = K.w / 2, K.h, K.rnd; P_ = D.plank; pi, cs, sn = math.pi, math.cos, math.sin
    def two(m): q = json.loads(m['room']); q['two'] = 1; m['room'] = json.dumps(q); return m      # (seen from both sides)
    def B_(name, x0, y0, z0, x1, y1, z1, *a): return K.box(name, min(x0, x1), min(y0, y1), z0, max(x0, x1), max(y0, y1), z1, *a)      # (a box that does not mind which side comes first)
    pale = K.mat('plaster_smooth', tint='#c3cbcd', slot='wall'); white = K.mat('plaster_smooth', tint='#eceae4', slot='ceil'); conc = K.mat('concrete_wall', tint='#c9c4ba', slot='wall2'); floor = K.mat('concrete_floor', tint='#aaa8a3', slot='floor', rough=0.8); carpet = K.mat('carpet', tint='#4a4c42', size=0.6)
    teak = K.mat('wood_oak', tint='#c99254', slot='top', rough=0.75); table = K.mat('wood_oak', tint='#b47a45', slot='table', rough=0.8); booth = K.mat('wood_oak', tint='#a78058', slot='wood'); nut = K.mat('wood_walnut', tint='#6f5a4c'); ebony = K.mat('wood_walnut', tint='#4a3c34')
    olive = K.mat('leather', tint='#6f7d43', slot='seat'); sea = K.mat('leather', tint='#1f3f42'); hide = K.mat('leather', tint='#26272b'); wool = K.mat('tweed', tint='#4b4a47'); cane = K.mat('cane', alpha=1, two=1, tint='#e2a45c')
    black = K.mat('steel_black'); steel = K.mat('steel_brushed'); iron = K.paint('#25272a', 0.5, 0.4); gold = K.paint('#b08c50', 0.38, 0.78, slot='accent'); rods = K.paint('#6b5a49', 0.42, 0.55); dark = K.paint('#262628', 0.85); ink = K.paint('#17181a', 0.5); toe = K.paint('#3c4552', 0.6); wire = K.paint('#e6e0d2', 0.45); china = K.paint('#f0ede6', 0.22, coat=0.4)
    warm = K.glow('#ffc27a', 6); opal = K.glow('#ffe6c4', 2.6); fil = K.glow('#ffcf8c', 16)
    NX, Y0, YF, ZN, RV = -2.55, 2.75, 6.35, 3.05, 1.15; CV = YF - RV      # the shell over the bar: where it begins, its face toward the panes, the foot of its vault, how high it is, the radius of the vault and where that starts
    HB, HE, PY = 6.75, 17.4, 19.45      # the hall from its front wall to its end; the middle of the long table behind it

    # ================================================================= the shell of the house
    K.room(floor, pale, dark, None, rear=pale); K.box('lid', -W, 0, H - 0.012, W, HB, H - 0.002, white)
    D.floor(K, floor, y1=K.d, lanes=[([[-4.2, 0], [-4.1, 2.0], [4.2, 1.9]], 0.4), ([[-4.1, 2.0], [-4.1, 5.6], [-2.65, 7.6], [-2.65, 17.0], [2.65, 17.0], [2.65, 7.6], [-2.65, 7.6]], 0.36)], slabs=2.7)
    for a, b in (((-W, HE), (-W, 0)), ((W, 0), (W, HE))): K.sweep('skirt', [a, b], [[0.012, 0], [0.012, 0.10], [0.004, 0.11], [0, 0.11]], pale)
    D.partition(K, 'mid', (NX, HB), (W, HB), 0.15, [], pale, nut, ebony)

    # ================================================================= the gilded shell over the bar
    vz = lambda y: ZN if y <= CV else ZN - RV + math.sqrt(max(0.0, RV * RV - (y - CV) ** 2))      # how high its ceiling is there
    arc = [pi / 2 * i / 14 for i in range(15)]; pv = [(CV + RV * sn(a), ZN - RV + RV * cs(a)) for a in arc] + [(YF, 0.9)]; X = [NX + 0.02 + (W - NX - 0.02) * i / 24 for i in range(25)]; n = len(pv)
    K.smooth(K.add('vault', [(x, y, z) for x in X for y, z in pv], [(i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j) for i in range(24) for j in range(n - 1)], gold), 60)
    R0 = 0.8; edge = [[NX, CV], [NX, Y0 + R0]] + [[NX + R0 - R0 * cs(pi / 20 * i), Y0 + R0 - R0 * sn(pi / 20 * i)] for i in range(1, 11)] + [[W, Y0]]; out = [(-1, 0), (-1, 0)] + [(-cs(pi / 20 * i), -sn(pi / 20 * i)) for i in range(1, 11)] + [(0, -1)]      # its edge on the plan: round the corner by the door, along the bar; and which way is outward there
    D.sheet(K, 'shell_c', edge + [[W, CV]], [], lambda u, v: (u, v, ZN), gold, (0, 0, -1)); D.sheet(K, 'shell_w', [[Y0, 0], [YF, 0]] + [[y, z] for y, z in pv[:-1]][::-1] + [[Y0, ZN]], [], lambda u, v: (W - 0.004, u, v), gold, (-1, 0, 0))
    def band(name, off, z0, z1, m, turn=1):      # a strip that follows that edge
        q = [[u + off * a, v + off * b] for (u, v), (a, b) in zip(edge, out)]; s = [0.0]
        for a, b in zip(q, q[1:]): s.append(s[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
        o = K.add(name, [(u, v, z) for u, v in q for z in (z0, z1)], [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1)[::turn] for i in range(len(q) - 1)], m); uv = o.data.uv_layers['uv'].data
        for p in o.data.polygons:
            for li in p.loop_indices: vi = o.data.loops[li].vertex_index; uv[li].uv = (s[vi // 2], o.data.vertices[vi].co.z)
        K.smooth(o, 60); return q
    qo = band('fascia', 0.05, ZN - 0.03, H, white); qi = band('lip', 0.0, ZN - 0.03, ZN, white, -1); n = len(qo); K.add('rim', [(u, v, ZN - 0.03) for u, v in qo + qi], [(i, n + i, n + i + 1, i + 1) for i in range(n - 1)], white)
    end = [[HB, 0], [HB, H], [CV, H], [CV, ZN - 0.03]] + [[CV + RV * sn(a), ZN - RV + (RV - 0.03) * cs(a)] for a in arc[1:]] + [[YF, 0]]      # the white face at its end, cut out along the vault
    D.sheet(K, 'shell_e', end, [], lambda u, v: (NX - 0.05, u, v), white, (-1, 0, 0)); D.hoop(K, 'shell_r', end[3:], NX - 0.05, NX + 0.03, lambda u, v, w: (w, u, v), white, False); K.block(NX - 0.05, YF, NX + 0.05, HB, H)
    # the column in it: dark rods side by side, a ring of light where it goes into the vault
    CX, CY, CR, m = 1.15, 5.62, 0.48, 62; V = []; N_ = m * 6; hits = [r.uniform(0.5, 1.0) for _ in range(m)]
    for i in range(N_):
        a = 2 * pi * i / N_; u = (i % 6) / 6; q = CR + 0.024 * math.sqrt(max(0, 1 - (2 * u - 1) ** 2)) - 0.012; V += [(CX + q * cs(a), CY + q * sn(a), z) for z in (0.0, 0.9, 1.9, vz(CY + q * sn(a)) + 0.01)]
    o = K.smooth(K.add('column', V, [(i * 4 + j, ((i + 1) % N_) * 4 + j, ((i + 1) % N_) * 4 + j + 1, i * 4 + j + 1) for i in range(N_) for j in range(3)], rods), 50); K.tone(o, lambda x, y, z: hits[int((math.atan2(y - CY, x - CX) / (2 * pi) % 1) * m + 1e-4) % m] * (0.5 if math.hypot(x - CX, y - CY) < CR - 0.008 else 1))
    ring = (0.02, 0.07, 0.13, 0.20)
    def on_vault(x, y, o=0.012): z = vz(y); return (x, y, z - o) if y <= CV else (x, y - (y - CV) / RV * o, z - (z - ZN + RV) / RV * o)      # (a little before the vault, square to it)
    o = K.add('halo', [on_vault(CX + (CR + d) * cs(pi / 24 * i), min(YF - 0.01, CY + (CR + d) * sn(pi / 24 * i))) for i in range(48) for d in ring], [(i * 4 + j, ((i + 1) % 48) * 4 + j, ((i + 1) % 48) * 4 + j + 1, i * 4 + j + 1) for i in range(48) for j in range(3)], K.glow('#ffd35e', 4.5)); K.tone(o, lambda x, y, z: max(0.0, 1 - (math.hypot(x - CX, y - CY) - CR - 0.03) / 0.17) ** 1.5)
    if sum(p.normal.z for p in o.data.polygons) > 0: o.data.flip_normals()
    for i in range(6): a = pi / 3 * i + 0.4; K.lamp('bulb', CX + 0.62 * cs(a), CY + 0.62 * sn(a), vz(CY + 0.62 * sn(a)) - 0.10, lm=85, k=2600, r=0.03)
    K.block(CX - 0.45, CY - 0.45, CX + 0.45, CY + 0.45, 3.0)

    # ================================================================= the bar
    B0, B1, BY = -2.3, 4.35, 3.05; P_(K, 'top', B0 - 0.09, BY, 0.98, B1, BY + 0.66, 1.07, teak, 0.007, 3); P_(K, 'fall', B0 - 0.09, BY, 0, B0, BY + 0.66, 0.98, teak, 0.006, 3, axis=2)      # (it is one board, and its end goes down to the floor)
    K.box('bfront', B0, BY + 0.30, 0.0, B1, BY + 0.34, 0.98, iron); K.box('under', B0, BY + 0.66, 0.0, B1, BY + 1.06, 0.86, iron, 0.003); K.box('under_t', B0, BY + 0.62, 0.86, B1, BY + 1.07, 0.885, black, 0.003); K.box('mat', B0 + 0.02, BY + 0.66, 0.885, B1, BY + 0.80, 0.93, ink, 0.003); K.block(B0 - 0.09, BY, B1, BY + 1.07, 1.07); K.box('bend', B1, BY + 0.02, 0, B1 + 0.02, BY + 1.06, 0.98, iron)
    for i in range(6): x = B0 + 0.7 + i * 1.02; K.box('sink', x, BY + 0.84, 0.886, x + 0.42, BY + 1.03, 0.8875, steel if i % 2 else ink)
    K.pipe('rail', [(B0 + 0.05, BY + 0.10, 0.22), (B1, BY + 0.10, 0.22)], 0.016, black, 10, res=1); [K.pipe('rl', [(x, BY + 0.10, 0.22), (x, BY + 0.31, 0.22)], 0.008, black, 6, res=1) for x in (-2.0, -0.4, 1.2, 2.8, 4.2)]
    K.box('uend', B0 - 0.09, BY + 0.66, 0, B0, BY + 1.07, 0.885, iron, 0.004); [K.box('gr', B0 - 0.093, BY + 0.72 + i * 0.045, 0.30, B0 - 0.0895, BY + 0.74 + i * 0.045, 0.72, ink) for i in range(7)]

    def bucket(K, name, leather, legs, z, R=0.262, foot=0.30, spread=0.205):      # a round shell of leather that comes forward as arms, on four thin legs; a white thread sews it up behind
        def make(K):
            m, A, n = 18, 2.12, 9; V = []; top = lambda t: z + 0.115 + 0.135 * (0.5 + 0.5 * cs(t / A * pi)) ** 0.8
            for i in range(m + 1):
                t = -A + 2 * A * i / m; h = top(t); s_, c_ = sn(t), cs(t); k = 0.96 if c_ > 0 else 1.04
                V += [(q * s_, q * c_ * k, u) for q, u in ((0.12, z - 0.085), (0.205, z - 0.055), (R - 0.01, z + 0.035), (R + 0.012, h - 0.035), (R + 0.004, h - 0.006), (R - 0.016, h), (R - 0.034, h - 0.010), (R - 0.050, z + 0.06), (R - 0.075, z + 0.005))]
            K.add('hull', V, [(i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j) for i in range(m) for j in range(n - 1)] + [tuple(range(n))[::-1], tuple(m * n + j for j in range(n))], leather, smooth=True)
            K.turn('pan', [[0.001, z - 0.088], [0.12, z - 0.088], [0.206, z - 0.056], [0.222, z - 0.02], [0.216, z + 0.014], [0.19, z + 0.030], [0.10, z + 0.038], [0.001, z + 0.036]], 0, -0.004, 0, leather, 26)
            for sx in (-1, 1):
                for sy in (-1, 1): K.pipe('leg', [(sx * 0.125, sy * 0.115, z - 0.08), (sx * spread, sy * spread * 0.96, 0)], 0.0125, legs, 8, res=1)
            q = 0.125 + (spread - 0.125) * (1 - foot / z); [K.pipe('fr', [(a * q, b * q, foot), (c * q, d * q, foot)], 0.007, black, 6, res=1) for a, b, c, d in ((-1, -1, 1, -1), (-1, 1, 1, 1), (-1, -1, -1, 1), (1, -1, 1, 1))]
            K.pipe('thread', [(0.016 if i % 2 else -0.016, (R + 0.0125) * 0.96 + 0.0015, z + 0.028 + i * 0.0195) for i in range(10)], 0.0022, K.paint('#e9e6da', 0.7), 4, res=1)
        K.own(name, make, solid=[[-0.24, -0.24, 0.24, 0.25, z + 0.2]], seat=dict(x=0, y=-0.02, z=z + 0.036, h=180))
    bucket(K, 'stool_wg', olive, nut, 0.74); bucket(K, 'stool_wg_b', sea, ebony, 0.74)
    for i in range(7): x = B0 + 0.42 + i * 0.80; D.seat(K, 'stool_wg', x, BY, 0, 'bar', 0.27, 0.776, 'stool', at=[x, 2.02], by=0.02, deg=7, plate=0.22, out={1: (0.12, 24), 5: (0.07, -30), 6: (0.16, 18)}.get(i))
    K.mark('table', (B0 + B1) / 2, BY + 0.33, 1.07, id='bar', w=B1 - B0, d=0.66)

    # behind it: cupboards of black steel, two shelves with light under them, bottles; they stop at the column
    K.box('cab', NX + 0.12, 5.68, 0.08, W, YF, 0.90, iron, 0.004); K.box('cabt', NX + 0.10, 5.64, 0.90, W, YF, 0.935, ink, 0.004); K.box('cabk', NX + 0.14, 5.74, 0, W, YF, 0.08, ink); K.block(NX + 0.1, 5.64, W, YF, 0.95)
    for i in range(11): x = NX + 0.12 + (i + 1) * 0.66; K.box('gap', x - 0.002, 5.676, 0.1, x + 0.002, 5.682, 0.88, ink); K.box('pull', x + 0.05, 5.655, 0.30, x + 0.062, 5.667, 0.72, steel, 0.002) if i < 10 else None
    for x0, x1 in ((NX + 0.18, CX - 0.60), (CX + 0.60, W - 0.05)):
        for z in (1.36, 1.78):
            P_(K, 'shelf', x0, YF - 0.30, z, x1, YF, z + 0.05, ebony, 0.004); K.box('sled', x0 + 0.03, YF - 0.06, z - 0.006, x1 - 0.03, YF - 0.045, z - 0.0005, warm); K.lamp('panel', (x0 + x1) / 2, YF - 0.09, z - 0.012, lm=230 * (x1 - x0), k=2800, w=x1 - x0 - 0.1, d=0.03, aim=((x0 + x1) / 2, YF, z - 0.32))
        K.box('sled', x0 + 0.03, YF - 0.30, 1.832, x1 - 0.03, YF - 0.285, 1.838, warm); K.lamp('panel', (x0 + x1) / 2, YF - 0.27, 1.85, lm=360 * (x1 - x0), k=2800, w=x1 - x0 - 0.1, d=0.03, aim=((x0 + x1) / 2, CV - 0.1, ZN))      # (it runs up the vault)
        n = int((x1 - x0) / 0.99); g = (x1 - x0 - n * 0.955) / (n + 1)
        for i in range(n): x = x0 + g + 0.478 + i * (0.955 + g); K.put('liquor_row', x, YF - 0.14, 1.83, h=180 + r.uniform(-1, 1), solid=False); K.put('wine_row' if i == 1 else 'liquor_row', x + r.uniform(-0.02, 0.02), YF - 0.15, 1.41, h=180, solid=False)
    def tumblers(K):      # glasses upside down on a cloth, close together
        g = K.glass(); K.box('cloth', -0.42, -0.16, 0, 0.42, 0.16, 0.004, ink)
        for i in range(9):
            for j in range(3): K.turn('gl', [[0.037, 0.004], [0.031, 0.112], [0.001, 0.112]], -0.36 + i * 0.088 + (0.02 if j % 2 else 0), -0.10 + j * 0.092, 0, g, 10)
    K.own('wg_tumblers', tumblers); [K.put('wg_tumblers', x, YF - 0.22, 0.935, h=180, solid=False) for x in (-1.75, -0.8, 2.35, 3.3, 4.7)]
    K.put('till', 0.05, 5.92, 0.935, h=0, solid=False); K.put('till', 4.02, 5.92, 0.935, h=0, solid=False)
    for x in (-1.2, 1.4, 3.75): K.put('candle_votive', x, BY + 0.50, 1.07, solid=False); K.lamp('bulb', x, BY + 0.5, 1.12, lm=16, k=2300, r=0.02)
    for x, y in ((0.15, 0.53), (0.27, 0.50), (0.21, 0.42)): K.put('shaker', x, BY + y, 1.07, solid=False)
    K.put('bar_tools', 2.6, BY + 0.72, 0.93, h=0, solid=False); K.put('bar_mat', -0.6, BY + 0.55, 1.07, solid=False); K.put('menu_stack', -1.95, BY + 0.2, 1.07, h=20, solid=False); K.put('napkin', 1.75, BY + 0.2, 1.07, h=160, solid=False); K.put('used_glass', 2.12, BY + 0.24, 1.07, solid=False)
    def fruit(K):      # oranges and limes in a low basket
        K.turn('bask', [[0.105, 0], [0.135, 0.005], [0.145, 0.11], [0.15, 0.115], [0.146, 0.12], [0.135, 0.112], [0.12, 0.02], [0.001, 0.02]], 0, 0, 0, K.paint('#5a3a22', 0.7), 24)
        for i in range(11): a = i * 2.4; q = 0.085 * math.sqrt((i % 7) / 6) if i < 7 else 0.045; K.turn('f', [[0.036 * sn(pi * j / 8) + 1e-4, -0.036 * cs(pi * j / 8)] for j in range(9)], q * cs(a), q * sn(a), 0.10 if i < 7 else 0.155, K.paint(('#e08a24', '#d9781d', '#8fa83a', '#e6a02c')[i % 4], 0.5), 12)
    K.own('wg_fruit', fruit); K.put('wg_fruit', B0 + 0.12, BY + 0.38, 1.07, solid=False)
    # thin rails under the shell with small black spots at their ends
    def spot(K): K.pipe('rl', [(0, -0.05, 0.10), (0, 1.0, 0.10)], 0.007, black, 6, res=1); K.pipe('st', [(0, 0, 0.10), (0, 0, 0.0)], 0.005, black, 6, res=1); K.pipe('can', [(0, -0.075, -0.045), (0, 0.075, 0.015)], 0.027, black, 14, res=1); K.pipe('lens', [(0, -0.0765, -0.0456), (0, -0.074, -0.0446)], 0.022, K.glow('#ffe0b4', 10), 12, res=1)
    K.own('wg_spot', spot)
    for i in range(9): x = B0 + 0.25 + i * 0.80; K.put('wg_spot', x, Y0 + 1.15, ZN - 0.13, h=0, solid=False); K.lamp('spot', x, Y0 + 1.05, ZN - 0.17, lm=640, k=2800, deg=38, soft=0.6, r=0.02, aim=(x, BY + 0.30, 1.0))

    # ================================================================= before the panes: high tables, a bench in the corner, great shades
    def high(K): K.turn('top', [[0.001, 1.045], [0.325, 1.045], [0.335, 1.05], [0.335, 1.07], [0.33, 1.075], [0.001, 1.075]], 0, 0, 0, ink, 40); K.turn('up', [[0.032, 0.52], [0.036, 1.045]], 0, 0, 0, teak, 18); K.turn('low', [[0.001, 0.0], [0.215, 0.0], [0.22, 0.012], [0.03, 0.024], [0.03, 0.52]], 0, 0, 0, black, 32)
    K.own('wg_high', high, solid=[[-0.25, -0.25, 0.25, 0.25, 1.07]])
    for i, (x, hs) in enumerate(((-2.28, (90, 270)), (0.02, (90, 270)), (1.98, (90, 270)))):
        t = 'h%d' % i; K.put('wg_high', x, 0.78); K.mark('table', x, 0.78, 1.075, id=t, r=0.33); D.on(K, x, 0.78, 1.075, 0, ('candle_votive', 0.02, 0.06), *([('menu', -0.1, -0.08, 30)] if i != 1 else []))
        for j, h in enumerate(hs): e = D.to(x, 0.78, h, -0.30); D.seat(K, 'stool_wg_b', e[0], e[1], h, t, 0.25, 0.776, 'stool', at=D.to(x, 0.78, h, -0.62, 0.62 if h > 180 else -0.62), by=0.02, deg=9, out={(0, 1): (0.10, 22), (1, 0): (0.06, -18)}.get((i, j)))
    P_(K, 'wbench', 3.05, 0.02, 0.07, W, 0.50, 0.35, ebony, 0.004); K.box('wtoe', 3.1, 0.06, 0, W, 0.44, 0.07, ink); K.block(3.05, 0, W, 0.52, 0.46); D.soft(K, 'wpad', 3.06, 0.03, 0.35, W - 0.01, 0.52, 0.455, hide, 0.028, (0, 0.006, 0.016), [(0, 4.2, 0.01)], n=7, wob=0.004)
    def bolster(K): D.stripes(K.pipe('bol', [(-0.29, 0, 0), (0.29, 0, 0)], 0.085, K.mat('linen', tint='#e6e2d6'), 18, res=8), K.mat('linen', tint='#33363a'), lambda x, y, z: (round(x / 0.0725) + round(math.atan2(z, y) / 0.349)) % 2 == 0)
    K.own('wg_bolster', bolster); [K.put('wg_bolster', x, 0.13, 0.55, h=180 + r.uniform(-3, 3), solid=False) for x in (3.42, 4.08, 4.74)]
    for i, x in enumerate((3.65, 4.72)):
        t = 'c%d' % i; K.put('table_square', x, 0.89); K.mark('table', x, 0.89, 0.74, id=t, w=0.7, d=0.7); K.mark('seat', x, 0.30, 0.46, 0, table=t, sort='bench', at=[round(x - 0.54, 3), 2.05], plate=[x, 0.71]); D.seat(K, 'chair_leather', x, 1.24, 180, t, 0.22, at=[x - 0.1, 2.0], by=0.03, deg=9, out=(0.06, 20) if i == 0 else None); D.on(K, x, 0.89, 0.74, 180, ('candle_votive', 0.0, 0.08), ('salt_pepper', 0.1, 0.05))

    def dome(K):      # black ribs side by side with slits between them, bent like a bowl; within it a wide ring of cane, and a globe of opal glass. Its origin is the middle
        n, R = 84, 0.62; prof = [(R, -0.17), (R * 0.985, -0.08), (R * 0.93, 0.02), (R * 0.80, 0.11), (R * 0.58, 0.175), (R * 0.30, 0.205), (R * 0.10, 0.212)]; V, F = [], []; ribs = K.paint('#1f2023', 0.6); q = len(prof)
        for i in range(n):
            a = 2 * pi * i / n; w = 2 * pi / n * 0.37; b = len(V)
            for s_ in (-1, 0, 1): V += [((p + (0 if s_ else 0.012)) * cs(a + s_ * w), (p + (0 if s_ else 0.012)) * sn(a + s_ * w), z) for p, z in prof]
            F += [(b + k * q + j, b + (k + 1) * q + j, b + (k + 1) * q + j + 1, b + k * q + j + 1) for k in (0, 1) for j in range(q - 1)]
        K.smooth(K.add('ribs', V, F, two(ribs)), 60); loop = lambda nm, p, z, t, m, k: K.pipe(nm, [(p * cs(2 * pi * i / 40), p * sn(2 * pi * i / 40), z) for i in range(40)], t, m, k, cyclic=True, res=1); straw = K.paint('#b9803e', 0.6)
        for z, p in ((-0.17, R), (-0.04, R * 0.965), (0.07, R * 0.86), (0.15, R * 0.68)): loop('hoop', p, z, 0.006, K.paint('#1f2023', 0.6), 5)
        c = K.turn('cane', [[R * 0.905, -0.285], [R * 0.90, -0.02]], 0, 0, 0, cane, 56); u = c.data.uv_layers['uv'].data; [loop('crim', R * 0.903, z, 0.008, straw, 6) for z in (-0.285, -0.02)]
        for p in c.data.polygons:
            am = math.atan2(p.center.y, p.center.x)
            for li in p.loop_indices: v = c.data.vertices[c.data.loops[li].vertex_index].co; a = math.atan2(v.y, v.x); a += 2 * pi * round((am - a) / (2 * pi)); u[li].uv = (a * R * 0.9, v.z)
        K.turn('globe', [[max(0.001, 0.19 * sn(pi * i / 12)), -0.07 - 0.19 * cs(pi * i / 12)] for i in range(13)], 0, 0, 0, opal, 30); K.turn('cap', [[0.001, 0.21], [0.07, 0.21], [0.02, 0.30], [0.016, 0.34], [0.001, 0.34]], 0, 0, 0, wire, 20)
        for i in range(3): a = 2 * pi * i / 3; K.pipe('w', [(0.42 * cs(a), 0.42 * sn(a), 0.15), (0.0, 0.0, 0.62)], 0.0022, black, 4, res=1)
    K.own('wg_dome', dome)
    for x, z in ((-1.75, 2.62), (0.85, 2.50), (3.4, 2.66)):
        K.put('wg_dome', x, 1.45, z, solid=False); K.pipe('cord', [(x, 1.45, z + 0.3), (x, 1.45, 3.52)], 0.004, wire, 6, res=1); K.turn('can', [[0.001, 3.52], [0.085, 3.52], [0.095, 3.53], [0.095, 3.82], [0.001, 3.82]], x, 1.45, 0, black, 22); K.pipe('cable', [(x, 1.45, 3.82), (x, 1.45, H)], 0.012, black, 8, res=1); K.lamp('bulb', x, 1.45, z - 0.07, lm=2300, k=2900, r=0.16)
    for x in (-2.9, -0.6, 1.9, 4.2): K.lamp('spot', x, 1.72, H - 0.06, lm=900, k=2900, deg=50, soft=0.8, r=0.03, aim=(x, 2.35, 0.3)); K.put('downlight', x, 1.72, H - 0.012, solid=False)      # (on the floor before the bar and the backs of the stools)
    # a fat duct in gray cloth under the ceiling, tied up every so often; tall panels of dark bars between teak posts where the wall stands between the panes
    V, nx, na = [], 90, 18; ph = [r.random() * 6 for _ in range(3)]
    for i in range(nx + 1):
        x = -W + 2 * W * i / nx; t = 1 - 0.13 * math.exp(-((((x + 10) % 1.35) - 0.675) / 0.06) ** 2)
        for j in range(na): a = 2 * pi * j / na; q = 0.31 * t * (1 + 0.035 * sn(5 * a + x * 7 + ph[0]) + 0.03 * sn(3 * a - x * 11 + ph[1]) + 0.03 * sn(x * 23 + 2 * a + ph[2])); V.append((x, 2.24 + q * cs(a), 3.93 + q * sn(a) * 0.86))
    o = K.add('duct', V, [(i * na + j, i * na + (j + 1) % na, (i + 1) * na + (j + 1) % na, (i + 1) * na + j) for i in range(nx) for j in range(na)], K.paint('#8f8e8a', 0.8)); K.smooth(o, 70); K.tone(o, lambda x, y, z: 0.78 + 0.22 * sn(x * 9 + z * 14) ** 2)
    def bars(K):      # (0.95 wide)
        for s_ in (-1, 1): P_(K, 'post', s_ * 0.43 - 0.045, -0.05, 0, s_ * 0.43 + 0.045, 0, 3.05, teak, 0.004, 2)
        P_(K, 'head', -0.385, -0.05, 2.96, 0.385, 0, 3.05, teak, 0.004); K.box('back', -0.385, -0.008, 0, 0.385, 0, 2.96, dark)
        for i in range(11): x = -0.35 + i * 0.07; K.box('bv', x - 0.009, -0.036, 0.02, x + 0.009, -0.022, 2.95, iron)
        for j in range(15): z = 0.16 + j * 0.193; K.box('bh', -0.385, -0.046, z, 0.385, -0.036, z + 0.014, iron)
    K.own('wg_bars', bars)
    for x in (-1.01, 2.09): K.put('wg_bars', x, 0.0, 0.02, h=0, solid=False)

    # ================================================================= by the door: the desk, pictures, a bench to wait
    def host(K):
        P_(K, 'htop', -0.62, -0.30, 1.05, 0.62, 0.28, 1.09, teak, 0.005, 2); K.box('hb', -0.58, -0.25, 0.06, 0.58, 0.25, 1.05, iron, 0.004); K.box('ht', -0.54, -0.21, 0, 0.54, 0.22, 0.06, ink)
        for i in range(19): x = -0.54 + i * 0.06; P_(K, 'hs', x - 0.018, -0.268, 0.08, x + 0.018, -0.25, 1.03, ebony, 0.002)
        K.box('book', -0.34, -0.12, 1.09, -0.06, 0.10, 1.105, K.paint('#23262b', 0.6), 0.002, 1)
    K.own('wg_host', host, solid=[[-0.62, -0.3, 0.62, 0.28, 1.1]]); K.put('wg_host', -3.35, 4.25, h=180); K.mark('stand', -3.35, 4.85, h=180, role='host'); D.on(K, -3.05, 4.2, 1.09, 0, ('candle_lamp', 0, 0)); K.put('menu_stack', -3.75, 4.22, 1.09, h=175, solid=False); K.put('vase_branch', -2.92, 4.32, 1.09, solid=False)
    D.picture(K, 'art1', 'art1', (-W, 2.55), (-W, 3.75), 1.18, 2.72, 0.02, frame=ebony, wide=0.03, deep=0.035); K.lamp('spot', -3.9, 3.15, H - 0.2, lm=900, k=2900, deg=38, soft=0.7, r=0.03, aim=(-W, 3.15, 1.9)); D.picture(K, 'art2', 'art2', (-W, 4.65), (-W, 5.55), 1.25, 2.45, 0.02, frame=ebony, wide=0.03, deep=0.035); K.lamp('spot', -3.9, 5.1, H - 0.2, lm=700, k=2900, deg=36, soft=0.7, r=0.03, aim=(-W, 5.1, 1.8))
    P_(K, 'wait', -W, 2.45, 0.38, -4.98, 4.0, 0.44, teak, 0.006, 2); [K.box('wl', -W, y, 0, -5.02, y + 0.05, 0.38, black, 0.003) for y in (2.55, 3.85)]; K.block(-W, 2.4, -4.96, 4.05, 0.46); K.put('plant_big', -4.95, 6.25); K.put('umbrella_stand', -3.25, 0.34)
    for x, y, a in ((-4.1, 1.3, (-4.1, 1.8, 0)), (-3.35, 3.4, (-3.35, 4.2, 1.0)), (-4.1, 6.2, (-4.1, 6.6, 0))): K.lamp('spot', x, y, H - 0.15, lm=1400, k=3000, deg=64, soft=0.7, r=0.03, aim=a); K.put('downlight', x, y, H - 0.012, solid=False)

    # ================================================================= the hall
    YA, PB, N = 7.55, 1.88, 5      # the middle of the first back, how far apart the backs are, how many booths there are on each side
    for s_ in (-1, 1): B_('soff', s_ * W, HB, CH, s_ * 3.2, HE, CH + 0.03, white); B_('sofe', s_ * 3.2, HB, CH, s_ * 3.16, HE, H, white); B_('wallc', s_ * W, HB, 0, s_ * (W - 0.012), HE, CH, conc)
    K.box('runner', -0.88, HB + 0.08, 0, 0.88, HE, 0.012, carpet, 0.003, 1); [B_('rib', s_ * 0.88, HB + 0.08, 0, s_ * 0.893, HE, 0.0125, black) for s_ in (-1, 1)]
    def half(K, sg):      # half of a back with its bench: whoever sits on it looks toward -y; sg: on which side it ends toward the hall
        a, b = sorted((-sg * 0.83, sg * 0.70)); B_('toe', -sg * 0.83, -0.52, 0, sg * 0.72, 0, 0.10, toe); P_(K, 'wood', a, -0.105, 0.10, b, 0, 1.33, booth, 0.003, axis=2); P_(K, 'cap', a, -0.115, 1.33, b, 0, 1.355, teak, 0.004)
        D.soft(K, 'back', a + 0.015, -0.205, 0.50, b - 0.005, -0.105, 1.09, hide, 0.026, (0, 0.012, 0.004), [(0, (a + b) / 2, 0.008)], n=(6, 1, 3), wob=0.004); D.soft(K, 'pad', a + 0.015, -0.60, 0.345, b - 0.002, -0.10, 0.462, hide, 0.03, (0, 0.008, 0.016), [(0, (a + b) / 2, 0.008)], n=(6, 3, 1), wob=0.005); K.box('base', a, -0.53, 0.10, b, -0.10, 0.345, ink)
        g = [(0, 0.10), (-0.30, 0.10), (-0.30, 0.74), (-0.262, 0.80), (-0.262, 0.86), (-0.245, 0.90), (-0.165, 1.37), (0, 1.37)]; n = len(g)      # the board at its end, wide at the foot, stepped, narrow on top
        D.grain(K, K.add('end', [(x, y, z) for x in (sg * 0.70, sg * 0.785) for y, z in g], [tuple(range(n))[::sg], tuple(range(n, 2 * n))[::-sg]] + [(i, (i + 1) % n, n + (i + 1) % n, n + i)[::sg] for i in range(n)], teak), 2); B_('strap', sg * 0.699, -0.27, 0.815, sg * 0.786, -0.02, 0.835, hide); B_('endt', sg * 0.70, -0.295, 0, sg * 0.78, 0, 0.10, toe)
    K.own('wg_booth_r', lambda K: half(K, 1), solid=[[-0.83, -0.60, 0.785, 0.0, 1.37]]); K.own('wg_booth_l', lambda K: half(K, -1), solid=[[-0.785, -0.60, 0.83, 0.0, 1.37]])
    def top(K, w, d): P_(K, 'top', -w / 2, -d / 2, 0.70, w / 2, d / 2, 0.742, table, 0.006, 3, axis=0 if w > d else 1); K.box('tile', -0.085, -0.085, 0.7421, 0.085, 0.085, 0.7432, ink); K.box('foot', -0.24, -0.24, 0, 0.24, 0.24, 0.014, black, 0.004); K.box('leg', -0.035, -0.035, 0.014, 0.035, 0.035, 0.69, black, 0.004); K.box('head', -0.2, -0.2, 0.69, 0.2, 0.2, 0.70, black)
    K.own('wg_table', lambda K: top(K, 1.30, 0.74), solid=[[-0.65, -0.37, 0.65, 0.37, 0.74]]); K.own('wg_table_s', lambda K: top(K, 0.76, 0.74), solid=[[-0.38, -0.37, 0.38, 0.37, 0.74]])
    def chair(K):      # square legs, a wide bent board to lean on, a dark cushion
        for sx in (-1, 1):
            P_(K, 'fl', sx * 0.205 - 0.019, -0.225, 0, sx * 0.205 + 0.019, -0.187, 0.43, booth, 0.004, axis=2); m, V = 6, []; X = (sx * 0.205 - 0.018, sx * 0.205 + 0.018)
            for i in range(m): z = 0.84 * i / (m - 1); y = 0.185 + max(0, z - 0.44) * 0.20 + max(0, 0.40 - z) * 0.12; V += [(X[0], y, z), (X[1], y, z), (X[1], y + 0.038, z), (X[0], y + 0.038, z)]
            D.grain(K, K.smooth(K.add('bl', V, [(4 * i + j, 4 * i + (j + 1) % 4, 4 * i + 4 + (j + 1) % 4, 4 * i + 4 + j) for i in range(m - 1) for j in range(4)] + [(3, 2, 1, 0), tuple(4 * (m - 1) + j for j in range(4))], booth), 30), 2); P_(K, 'sr', sx * 0.205 - 0.011, -0.19, 0.37, sx * 0.205 + 0.011, 0.19, 0.425, booth, 0.002)
        for y in (-0.206, 0.205): P_(K, 'cr', -0.19, y - 0.011, 0.365, 0.19, y + 0.011, 0.425, booth, 0.002)
        P_(K, 'st', -0.19, 0.0, 0.18, 0.19, 0.022, 0.21, booth, 0.002); D.soft(K, 'pad', -0.222, -0.232, 0.425, 0.222, 0.20, 0.468, wool, 0.018, (0.003, 0.003, 0.010), n=(4, 4, 1), s=1, wob=0.003); m = 9; V = []
        for i in range(m): u = i / (m - 1) * 2 - 1; y = 0.246 + 0.032 * (1 - u * u); V += [(u * 0.225, y - 0.014, 0.60), (u * 0.225, y + 0.040, 0.86), (u * 0.225, y + 0.062, 0.86), (u * 0.225, y + 0.008, 0.60)]
        D.grain(K, K.smooth(K.add('board', V, [(4 * i + j, 4 * i + 4 + j, 4 * i + 4 + (j + 1) % 4, 4 * i + (j + 1) % 4) for i in range(m - 1) for j in range(4)] + [(0, 1, 2, 3), tuple(4 * (m - 1) + j for j in (3, 2, 1, 0))], booth), 50), 0)
    K.own('chair_wg', chair, solid=[[-0.23, -0.24, 0.23, 0.28, 0.86]], seat=dict(x=0, y=-0.03, z=0.472, h=180))
    def screen(K):      # hung over a back: a frame, thin upright bars close together, others across them
        for a in ((-0.60, 0, -0.55, 1.50), (0.55, 0, 0.60, 1.50), (-0.55, 0, 0.55, 0.05), (-0.55, 1.45, 0.55, 1.50)): P_(K, 'fr', a[0], -0.028, a[1], a[2], 0.028, a[3], ebony, 0.003, axis=2 if a[3] - a[1] > 1 else 0)
        for i in range(25): x = -0.55 + (i + 0.5) * 0.044; K.box('v', x - 0.007, -0.014, 0.05, x + 0.007, 0.0, 1.45, ebony)
        for j in range(13): z = 0.05 + (j + 0.5) * 1.40 / 13 + (0.02 if j % 2 else -0.02); K.box('h', -0.55, 0.0, z - 0.008, 0.55, 0.012, z + 0.008, ebony)
        for x in (-0.5, 0.5): K.box('hk', x - 0.012, -0.004, 1.50, x + 0.012, 0.004, 1.54, black)
    K.own('wg_screen', screen)
    def cage(prof, nm, rings, q, w):      # a cage of white wire: meridians and hoops
        return lambda K: D.strand(K, 'cage', [([(p * cs(2 * pi * i / nm), p * sn(2 * pi * i / nm), z) for p, z in prof], False) for i in range(nm)] + [([(prof[k][0] * cs(2 * pi * i / q), prof[k][0] * sn(2 * pi * i / q), prof[k][1]) for i in range(q)], True) for k in rings], w, wire)
    pear = [(0.012, 0.19), (0.03, 0.17), (0.05, 0.145), (0.078, 0.105), (0.100, 0.066), (0.118, 0.022), (0.129, -0.022), (0.129, -0.078), (0.115, -0.120), (0.088, -0.153), (0.040, -0.180), (0.004, -0.186)]; K.own('wg_pear', cage(pear, 12, (2, 4, 6, 7, 9), 24, 0.0021)); K.own('wg_ball', cage([(max(0.004, 0.3 * sn(pi * i / 14)), 0.3 * cs(pi * i / 14)) for i in range(15)], 14, (3, 4, 6, 7, 8, 10, 11), 24, 0.0036))
    def place(K):      # what lies ready: a white plate that is not quite round, a gray napkin rolled up, chopsticks on it
        m = 22; q = lambda k, a: k * (1 + 0.10 * cs(2 * a + 0.5) + 0.035 * cs(3 * a)); L = ((0.085, 0.003), (0.118, 0.016), (0.121, 0.0175), (0.117, 0.0185), (0.086, 0.0085)); V = [(q(k, 2 * pi * i / m) * cs(2 * pi * i / m), q(k, 2 * pi * i / m) * sn(2 * pi * i / m), z) for k, z in L for i in range(m)]
        K.add('plate', V, [(j * m + i, j * m + (i + 1) % m, (j + 1) * m + (i + 1) % m, (j + 1) * m + i) for j in range(len(L) - 1) for i in range(m)] + [tuple(range(4 * m, 5 * m)), tuple(range(m))[::-1]], china, smooth=True)
        D.soft(K, 'roll', -0.105, -0.026, 0.010, 0.105, 0.026, 0.036, K.paint('#a3a6a8', 0.9), 0.012, (0.002, 0.004, 0.004), n=(4, 1, 1), s=1, wob=0.006); [K.pipe('stick', [(-0.13, y, 0.043), (0.115, y * 0.6, 0.0445)], 0.0032, K.paint('#1b1412', 0.35), 6, res=1) for y in (-0.007, 0.006)]
    K.own('wg_place', place); lay = lambda x, y, z, h, t: K.put('wg_place', x, y, z, h=h + 180 + 62 + r.uniform(-7, 7), solid=False, id='set_' + t)

    for s_ in (-1, 1):
        cx, near, far = s_ * (W - 0.83), *(('wg_booth_r', 'wg_booth_l') if s_ < 0 else ('wg_booth_l', 'wg_booth_r'))      # (the bench before a back, toward the street, and the one behind it)
        for i in range(N + 1):
            y = YA + i * PB; K.put('wg_screen', s_ * (W - 0.98), y, 1.66, h=180, solid=False)
            if i < N: K.put(far, cx, y, h=0)
            if i: K.put(near, cx, y, h=180)
            if i in (0, N): q = P_(K, 'plain', min(s_ * W, s_ * (W - 1.53)), y - (0.02 if i == 0 else 0), 0.0, max(s_ * W, s_ * (W - 1.53)), y + (0 if i == 0 else 0.02), 1.355, booth, 0.003, axis=2)
        for i in range(N):
            y = YA + (i + 0.5) * PB; t = '%s%d' % ('l' if s_ < 0 else 'r', i); tx = s_ * (W - 0.72); K.put('wg_table', tx, y); K.mark('table', tx, y, 0.743, id=t, w=1.3, d=0.74)
            for h, q in ((0, -1), (180, 1)):
                for j, x in enumerate((s_ * (W - 0.40), s_ * (W - 1.05))): K.mark('seat', x, y + q * 0.60, 0.46, h, table=t, sort='booth', at=[round(s_ * 3.28, 3), round(y + q * 0.28, 3)], plate=[round(x, 3), round(y + q * 0.17, 3)]); j == (q > 0) and i != 3 and lay(x, y + q * 0.19, 0.743, h, '%s_%d%d' % (t, j, q > 0))
            K.lamp('spot', s_ * 4.45, y, CH - 0.03, lm=1500, k=3000, deg=68, soft=0.75, r=0.03, aim=(s_ * 4.6, y, 0.74)); K.put('downlight', s_ * 4.45, y, CH, solid=False)
            z = 1.98 + (0.05 if i % 2 else 0); K.put('wg_pear', s_ * 4.02, y, z, solid=False); D.strand(K, 'hw', [([(s_ * 4.02 + 0.045 * cs(a), y + 0.045 * sn(a), z + 0.15), (s_ * 4.02 + 0.03 * cs(a), y + 0.03 * sn(a), CH)], False) for a in (0.5, 2.6, 4.7)], 0.0014, wire)
        # small tables along the carpet
        for i in range(5):
            x, y = s_ * 1.30, 8.92 + i * 1.72; t = '%s%d' % ('m' if s_ < 0 else 'n', i); K.put('wg_table_s', x, y); K.mark('table', x, y, 0.743, id=t, w=0.76, d=0.74)
            for h, q in ((0, -1), (180, 1)): D.seat(K, 'chair_wg', x, y + q * 0.37, h, t, 0.21, at=[round(s_ * 1.98, 3), round(y + q * 0.60, 3)], by=0.02, deg=5, out={(-1, 1, -1): (0.06, 14), (1, 3, 1): (0.05, -16), (1, 0, -1): (0.12, 15)}.get((s_, i, q))); (s_, i) != (1, 3) and lay(x, y + q * 0.20, 0.743, h, '%s_%d' % (t, q > 0))
            K.lamp('spot', x, y, H - 0.35, lm=1250, k=3000, deg=40, soft=0.7, r=0.03, aim=(x, y, 0.74)); K.pipe('cs', [(x, y, H - 0.33), (x, y, H - 0.20)], 0.032, black, 12, res=1); K.pipe('csr', [(x, y, H - 0.2), (x, y, H)], 0.006, black, 6, res=1)

    # ---- over it: black pipes and ducts, globes of amber glass at different heights
    for x, z, q in ((-1.9, 4.05, 0.045), (-1.6, 4.12, 0.03), (0.35, 4.16, 0.055), (2.5, 4.08, 0.04)): K.pipe('pp', [(x, HB, z), (x, HE, z)], q, dark, 10, res=1)
    K.box('dct', 0.9, HB, 3.86, 1.75, HE, 4.2, dark, 0.004); [K.box('cr', -3.16, y, 4.02, 3.16, y + 0.06, 4.10, dark) for y in (8.4, 10.9, 13.4, 15.9)]
    def amber(K): K.turn('glass', [[0.001, -0.14], [0.045, -0.133], [0.09, -0.107], [0.127, -0.06], [0.14, 0.0], [0.127, 0.06], [0.09, 0.105], [0.042, 0.115]], 0, 0, 0, K.glass('#d6963f'), 26); K.turn('bulb', [[0.001, -0.085], [0.030, -0.082], [0.036, -0.07], [0.036, 0.055], [0.03, 0.07], [0.001, 0.07]], 0, 0, 0, fil, 14); K.turn('cap', [[0.044, 0.112], [0.05, 0.112], [0.05, 0.14], [0.03, 0.155], [0.03, 0.20], [0.012, 0.21], [0.001, 0.21]], 0, 0, 0, black, 20)
    K.own('wg_amber', amber)
    for x, y, z in ((-0.55, 7.9, 3.18), (0.55, 8.55, 2.82), (-0.3, 9.3, 2.55), (0.75, 9.95, 3.05), (-0.75, 10.5, 2.92), (0.2, 11.15, 2.62), (0.7, 12.0, 2.88), (-0.5, 12.4, 3.10), (-0.15, 13.2, 2.66), (0.6, 13.9, 3.0), (-0.7, 14.45, 2.78), (0.25, 15.2, 2.94), (-0.35, 16.0, 2.62), (0.65, 16.55, 3.05)): K.put('wg_amber', x, y, z, solid=False); K.pipe('ac', [(x, y, z + 0.2), (x, y, H)], 0.004, black, 5, res=1); K.lamp('bulb', x, y, z - 0.01, lm=560, k=2500, r=0.035)

    # ---- its front wall, behind the bar: walnut boards, a case with glasses, a picture, the staff's door
    FY = HB + 0.075; P_(K, 'case', -1.85, FY, 0, -0.35, FY + 0.33, 0.86, ebony, 0.005, 2); K.block(-1.85, HB, -0.35, FY + 0.34, 0.9); [P_(K, 'csh', -1.85, FY, z, -0.35, FY + 0.30, z + 0.03, ebony, 0.003) for z in (1.22, 1.62, 2.02)]; [P_(K, 'cp', x - 0.02, FY, 0.86, x + 0.02, FY + 0.30, 2.05, ebony, 0.003) for x in (-1.83, -1.10, -0.37)]
    for x in (-1.465, -0.735):
        for z in (0.86, 1.25, 1.65): K.put('wg_tumblers', x, FY + 0.16, z, h=0, s=0.8, solid=False)
    D.picture(K, 'art3', 'art3', (1.55, FY), (0.25, FY), 1.12, 2.12, 0.02, frame=ebony, wide=0.035, deep=0.035); K.lamp('spot', 0.9, 8.0, H - 0.4, lm=600, k=2800, deg=34, soft=0.7, r=0.03, aim=(0.9, HB, 1.65)); K.lamp('spot', -1.10, 8.0, H - 0.4, lm=600, k=2800, deg=36, soft=0.7, r=0.03, aim=(-1.10, HB, 1.4)); D.door(K, 2.65, FY, 0, leaf=iron, frame=black, name='door_s')

    # ================================================================= the end of the hall: strings between dark frames, behind them the room for one party
    GX = 0.62; K.box('ehm', -GX, HE, 2.45, GX, HE + 0.09, CH, iron, 0.003); K.box('etop', -W, HE, CH, W, HE + 0.09, H, dark)
    for s_ in (-1, 1):
        a, b = sorted((s_ * GX, s_ * 3.2)); K.box('eh', a, HE, CH - 0.10, b, HE + 0.09, CH, iron, 0.003); K.box('es', a, HE, 0, b, HE + 0.09, 0.10, iron, 0.003); [K.box('ef', x - 0.04, HE, 0, x + 0.04, HE + 0.09, CH, iron, 0.003) for x in (a, b)]; K.block(a - 0.04, HE, b + 0.04, HE + 0.09, CH); B_('ew', s_ * 3.2, HE, 0, s_ * W, HE + 0.09, CH, pale); K.block(min(s_ * 3.2, s_ * W), HE, max(s_ * 3.2, s_ * W), HE + 0.09, H)
    def strings(K):      # a curtain of cords, 1.2 m of it
        V, F = [], []
        for i in range(44): x = -0.6 + (i + 0.5) * 1.2 / 44 + r.uniform(-0.004, 0.004); y = 0.012 * sn(i * 0.9); q = r.uniform(-0.004, 0.004); b = len(V); V += [(x - 0.0035, y, 0), (x + 0.0035, y, 0), (x + 0.0035 + q, y, 2.98), (x - 0.0035 + q, y, 2.98)]; F.append((b, b + 1, b + 2, b + 3))
        K.add('cords', V, F, two(K.paint('#cfc3a8', 0.8)))
    K.own('wg_strings', strings); [K.put('wg_strings', s_ * (GX + 0.68 + j * 1.24), HE + 0.045, 0.10, solid=False) for s_ in (-1, 1) for j in (0, 1)]
    K.box('pcarpet', -W, HE + 0.09, 0, W, K.d, 0.012, carpet); B_('pw', W, HE + 0.09, 0, W - 0.01, K.d, H, conc)
    def ltop(K):      # a long red-brown board on two feet
        P_(K, 'top', -1.75, -0.52, 0.695, 1.75, 0.52, 0.745, K.mat('wood_oak', tint='#a85c36', rough=0.65), 0.007, 3)
        for s_ in (-1, 1): K.box('f', s_ * 1.05 - 0.3, -0.26, 0, s_ * 1.05 + 0.3, 0.26, 0.016, black, 0.004); K.box('l', s_ * 1.05 - 0.04, -0.04, 0.016, s_ * 1.05 + 0.04, 0.04, 0.695, black, 0.004)
    K.own('wg_table_l', ltop, solid=[[-1.75, -0.52, 1.75, 0.52, 0.75]]); K.put('wg_table_l', 0, PY); K.mark('table', 0, PY, 0.745, id='party', w=3.5, d=1.04)
    for h, q in ((0, -1), (180, 1)):
        for i in range(5): x = -1.36 + i * 0.68; D.seat(K, 'chair_wg', x, PY + q * 0.52, h, 'party', 0.22, at=[x, PY + q * 1.36], by=0.02, deg=6, plate=0.2, out=(0.13, 17) if (q, i) == (-1, 3) else None); lay(x, PY + q * 0.32, 0.745, h, 'party_%d%d' % (i, q > 0))
    for x, y, z, k in ((-1.9, 18.6, 3.3, 1.2), (-1.05, 19.2, 3.0, 0.95), (-1.45, 20.0, 3.45, 1.35), (-0.35, 18.7, 3.5, 1.3), (-0.2, 19.7, 2.95, 0.8), (0.5, 19.25, 3.25, 1.15), (0.95, 20.05, 3.0, 0.9), (1.25, 18.65, 3.05, 0.75), (1.75, 19.45, 3.4, 1.3), (-2.45, 19.45, 2.85, 0.6), (2.4, 18.85, 2.9, 0.62), (2.55, 19.9, 3.2, 1.0), (0.15, 20.25, 3.6, 0.7), (-0.75, 20.35, 2.8, 0.5), (-2.7, 20.3, 3.4, 0.9), (3.1, 19.4, 3.5, 0.7)): K.put('wg_ball', x, y, z, h=r.uniform(0, 360), s=k, solid=False); D.strand(K, 'bw', [([(x, y, z + 0.3 * k), (x, y, H)], False)], 0.0014, wire)
    for x, y, a in ((-1.3, PY, (-1.0, PY, 0.7)), (0.0, PY, (0.0, PY, 0.7)), (1.3, PY, (1.0, PY, 0.7)), (-3.6, 19.1, (-3.6, K.d, 1.5)), (3.0, 19.1, (3.0, K.d, 1.6)), (0.0, 18.9, (0.0, K.d, 1.7))): K.lamp('spot', x, y, H - 0.05, lm=1500, k=3000, deg=60, soft=0.75, r=0.03, aim=a); K.put('downlight', x, y, H, solid=False)
    D.picture(K, 'art3b', 'art3', (-1.0, K.d), (1.0, K.d), 1.15, 2.55, 0.02, frame=ebony, wide=0.04, deep=0.04); P_(K, 'psb', 2.3, K.d - 0.42, 0.08, 4.1, K.d, 0.88, ebony, 0.005, 2); K.block(2.3, K.d - 0.42, 4.1, K.d, 0.9); K.put('vase_branch', 2.55, K.d - 0.2, 0.88, solid=False); K.put('tw_plates', 3.6, K.d - 0.2, 0.88, solid=False); K.put('wg_tumblers', 3.05, K.d - 0.2, 0.88, s=0.9, solid=False); K.put('plant_big', -4.6, 20.5); D.door(K, W - 0.01, 18.6, 270, leaf=iron, frame=black, sign=K.slot('art5', 0.15, 0.15))

    # ================================================================= the small things
    D.fittings(K, [('exit', 0.0, HE, 180, 2.62), ('switch', NX - 0.05, 6.56, 270, 1.14, 2), ('thermostat', NX - 0.05, 6.56, 270, 1.5), ('outlet', -W, 1.2, 90), ('outlet', -W, 4.3, 90), ('notice', -3.38, 0.0, 0, 1.45, 0.15, 0.21), ('extinguisher', -W, 1.75, 90, 0.95), ('speaker', -W, 0.5, 90, 3.3), ('speaker', W, 0.6, 270, 3.3), ('vent', -W, 6.1, 90, 3.6, 0.6, 0.2), ('speaker', -3.16, 9.0, 90, 3.55), ('speaker', 3.16, 13.0, 270, 3.55)],
        [('sprinkler', -4.0, 2.6), ('sprinkler', 0.0, 0.7), ('sprinkler', 3.2, 0.7), ('smoke', -4.2, 4.6), ('camera', -4.9, 1.0), ('sprinkler', -4.2, 9.2, CH), ('sprinkler', 4.2, 9.2, CH), ('sprinkler', -4.2, 13.0, CH), ('sprinkler', 4.2, 13.0, CH), ('vent', -4.3, 11.3, CH), ('vent', 4.3, 15.1, CH), ('smoke', 4.4, 7.95, CH)])

    # ================================================================= who stands and walks where
    way = lambda *p, **k: K.mark('way', 0, 0, pts=[list(q) for q in p], **k)
    way((-4.18, 0), (-4.18, 1.95), (-3.0, 1.92), (-0.4, 1.95), (2.6, 1.95), (3.3, 2.15), (4.9, 2.35)); way((-4.18, 1.95), (-4.2, 3.35), (-4.25, 5.6), (-3.25, 6.9), (-2.68, 7.62), (-2.6, 12.0), (-2.6, 17.02), (0.0, 17.02), (2.6, 17.02), (2.6, 12.0), (2.6, 7.62), (0.0, 7.62), (-2.68, 7.62)); way((0.0, 7.62), (0.0, 12.0), (0.0, 17.02), (0.0, 17.95), (-2.25, 17.98), (-2.55, 19.45), (-2.25, 20.86), (0.0, 20.88), (2.0, 20.86)); way((0.0, 17.95), (2.25, 17.98), (2.5, 19.45))
    way((-4.2, 3.35), (-3.35, 3.35)); way((-4.25, 5.6), (-3.35, 4.9), staff=1); way((-3.35, 4.9), (-2.45, 4.75), (-1.0, 4.87), (4.3, 4.87), staff=1)
    for x, h in ((-0.9, 180), (2.4, 180), (3.4, 0)): K.mark('stand', x, 4.87, h=h, role='bartender')
    K.mark('stand', 3.05, 7.45, h=20, role='server'); K.mark('stand', -2.2, 7.3, h=60, role='server'); K.mark('order', -3.35, 3.55, 1.09, 0, at=[-3.35, 4.3]); K.mark('idle', -4.45, 3.2, h=60, role='queue', n=2); K.mark('idle', 4.75, 2.55, h=330, role='bar')

    K.cam('a', (-4.3, 0.6, 1.62), (1.2, 4.6, 1.55), 20); K.cam('b', (4.9, 2.35, 1.6), (-3.0, 3.6, 1.5), 22); K.cam('c', (0.0, 7.5, 1.6), (0.0, 17.0, 1.5), 22); K.cam('d', (-4.3, 3.0, 1.55), (3.0, 4.3, 1.75), 26); K.cam('e', (-2.4, 17.9, 1.6), (1.6, 19.9, 1.6), 20); K.cam('f', (0.0, 17.0, 1.6), (0.0, 6.0, 1.5), 22); K.cam('street', (1.2, -11.0, 1.65), (0.6, 0.0, 2.3), 22)
    outside(K, pale, black)


# ------------------------------------------------------------------------- the front: piers of rough blocks on a gray stone foot, bands of panes in blue-gray metal, a canopy of steel and glass with the name on its edge
def outside(K, pale, black):
    A = S.wall_at(K, (-HALF, -T), (HALF, -T)); I = S.inner(A, T); a = lambda x: x + HALF; metal = K.paint('#59626b', 0.45, 0.5, name='wg_frame'); beam = K.paint('#4a5258', 0.5, 0.5, name='wg_steel'); block = K.mat('stone_blocks', tint='#c2997d'); foot = K.mat('concrete_wall', tint='#b4b7b8'); red = K.mat('wood_mahogany', tint='#d08a6a', rough=0.6); clear = K.glass('#dfe9ea', 0.0); r = K.rnd
    for i, (x0, x1) in enumerate(BAYS):
        n = (2, 2, 3)[i]; S.bay(A, a(x0), a(x1), SILL, HEAD, T, 0.09, n, 1, metal, metal, metal, pale, frame=0.06, bar=0.09, deep=0.06, case=0.0); S.bay(A, a(x0), a(x1), T0, T1, T, 0.09, n, 1, metal, metal, metal, pale, frame=0.05, bar=0.07, deep=0.06, case=0.0)
    S.bay(A, a(DX[0]), a(DX[1]), 2.42, T1, T, 0.09, 1, 1, metal, metal, metal, pale, frame=0.05, deep=0.06, case=0.0)
    # the wall between the panes as seen from the room
    for x0, x1, z0, z1 in ((DX[1], BAYS[0][0], 0, T1), (BAYS[0][1], BAYS[1][0], 0, T1), (BAYS[1][1], BAYS[2][0], 0, T1), (BAYS[0][0], BAYS[0][1], HEAD, T0), (BAYS[1][0], BAYS[1][1], HEAD, T0), (BAYS[2][0], BAYS[2][1], HEAD, T0), (BAYS[2][1], 5.25, 0, T1), (DX[0], DX[1], 2.30, 2.42)): I.box('mid', -a(x1), 0, z0, -a(x0), T - 0.02, z1, pale, 0.0)
    with S.Out(K):
        P.wall(A, 'house', 0, 2 * HALF, 4.58, block, [(a(DX[0]), a(DX[1]), 0, T1)] + [(a(x0), a(x1), SILL, T1) for x0, x1 in BAYS], solid=False)
        for x0, x1 in BAYS: A.box('band', a(x0) - 0.10, -0.03, HEAD, a(x1) + 0.10, 0.10, T0, metal, 0.005); [A.box('side', a(q) - 0.05, -0.03, SILL - 0.02, a(q) + 0.05, 0.02, T1 + 0.05, metal, 0.005) for q in (x0 - 0.04, x1 + 0.04)]; A.box('top', a(x0) - 0.10, -0.03, T1, a(x1) + 0.10, 0.10, T1 + 0.07, metal, 0.005); A.box('board', a(x0) - 0.09, -0.10, SILL - 0.07, a(x1) + 0.09, 0.04, SILL + 0.004, red, 0.006, 0)
        q = [0.0, a(DX[0]) - 0.06, a(DX[1]) + 0.06, 2 * HALF]      # the foot, in slabs
        for l, h in ((q[0], q[1]), (q[2], q[3])):
            n = max(1, round((h - l) / 1.25)); [A.box('foot', l + (h - l) * i / n + 0.004, -0.035, -0.17, l + (h - l) * (i + 1) / n - 0.004, 0, 0.52, foot, 0.006, 0) for i in range(n)]
        for x in (DX[0], DX[1] - 0.05): A.box('jamb', a(x), 0.0, 0, a(x) + 0.05, 0.16, 2.42, metal, 0.004)
        A.box('head', a(DX[0]), 0.0, 2.32, a(DX[1]), 0.16, 2.42, metal, 0.004); A.box('saddle', a(DX[0]), -0.02, -0.03, a(DX[1]), T, 0.012, K.paint('#9b9d9e', 0.4, 1.0, name='saddle'), 0.003)
        # the canopy: a deep front beam, bars back to the wall, glass on them, rods that hold it
        Z, B0 = 3.30, -1.62; A.box('beam', 0.05, B0 - 0.06, Z - 0.06, 2 * HALF - 0.05, B0 + 0.06, Z + 0.30, beam, 0.006, 0); A.box('back', 0.05, -0.07, Z + 0.02, 2 * HALF - 0.05, 0, Z + 0.20, beam, 0.005, 0); n = 10
        for i in range(n + 1): p = 0.10 + (2 * HALF - 0.2) * i / n; A.box('rib', p - 0.03, B0 + 0.06, Z + 0.08, p + 0.03, -0.07, Z + 0.20, beam, 0.004, 1)
        for b in (-1.24, -0.86, -0.48): A.box('purl', 0.10, b - 0.018, Z + 0.20, 2 * HALF - 0.10, b + 0.018, Z + 0.235, beam, 0.003, 0)
        A.quad('cglass', [(0.10, B0 + 0.06, Z + 0.24), (2 * HALF - 0.10, B0 + 0.06, Z + 0.24), (2 * HALF - 0.10, -0.02, Z + 0.245), (0.10, -0.02, Z + 0.245)], clear)
        for p in (1.6, 6.0, 10.4): A.pipe('rod', [(p, -0.03, 4.46), (p, B0 + 0.16, Z + 0.26)], 0.018, beam, 10, 1); A.turn('eye', [[0.0, 0.05], [0.05, 0.045], [0.055, 0.0]], p, 0, 4.46, beam, 14, 1)
        S.letters(A, 'WILD GINGER', 7.75, Z + 0.06, 0.56, K.glow('#fff0c8', 5), 'josefin_600', 0.10, 0.07, b=B0 - 0.065, side=K.paint('#151617', 0.5, name='wg_black'), res=4)
        # small lamps on the piers: light up and down
        for x in (-5.15, -1.01, 2.09): A.box('lamp', a(x) - 0.055, -0.13, 1.96, a(x) + 0.055, 0, 2.18, beam, 0.004); [A.box('lampg', a(x) - 0.035, -0.11, z, a(x) + 0.035, -0.03, z + 0.004, K.glow('#ffdfae', 9), 0.0) for z in (1.955, 2.181)]
    S.leaves(A, a(DX[0]) + 0.05, a(DX[1]) - 0.05, 2.32, 0.09, metal, metal, K.paint('#c4c6c8', 0.25, 1.0, name='wg_chrome'), False, 0.10, 0.26, 0.11, pull='bar')
    S.props(K, ('plant_olive', -5.2, -T - 0.42, 200, -0.16) if D.have('plant_olive') else ('plant_big', -5.2, -T - 0.42, 200, -0.16)); S.finish(K)
