# Aesop, Bellevue Square, level 1: a workshop hall after the plane makers and computer firms of the region. Pale lacquered panels that bend from the walls into the ceiling, square lights between metal tiles, shelves of extruded aluminum on both sides
# full of the same brown bottles; in the middle a round basin of brushed steel under a second disc; behind it an opening between two rows of round lamps, and through that a low dim room under a ceiling that glows: a long bent couch,
# three old wall lamps, a basin that stands on a coil of steel wire.
import math
import parts as P, stores as S, beauty as B, dining as D
from parts import At
Q = S.store('aesop'); W, DEEP, H = Q['w'] / 2, Q['d'], 3.5; YB, R0 = 10.3, 1.05      # where the second room begins; how round the corner under the ceiling is
ROOM = dict(w=Q['w'], d=DEEP, h=H, front=dict(Q['front'], door=[-0.85, 0.85], head=2.9, filled=1), panes=[], seed=9)
LOOKS = [dict(id='aesop', cap='#17150f', label='#efe8d4', ink='#1b1a17', trim='#b9bab6', sheet=dict(art='flask', text='Made for skin,\nkind to everyone\nmixed in small batches\nsince 1987'))]
AMBER, DARK, CREAM = '#40210f', '#24170f', '#e6dcc4'
HAND = [('bt_flask', 0.29, [AMBER, AMBER, DARK], 'Hand wash, 500 ml', 45), ('bt_flask', 0.29, [AMBER], 'Body cleanser', 49)]; SKIN = [('jar_low', 0.25, [AMBER, DARK], 'Face cream', 65), ('bt_drop', 0.25, [AMBER], 'Face oil', 75), ('tube_up', 0.26, [CREAM], 'Hand balm', 33)]


def build(K):
    m = dict(K=K, T=At(K), f=P.fixtures(K), lac=K.paint('#cfd4cd', 0.20, coat=0.35), floor=K.paint('#cfd2cd', 0.32, coat=0.2), alu=K.mat('steel_brushed', tint='#dcdedb', rough=0.9), steel=K.mat('steel_brushed', tint='#c3c5c3', rough=0.8), tile=K.paint('#a3a9a5', 0.36, 0.5), joint=K.paint('#6f7571', 0.7), gray=K.paint('#8d938e', 0.4), dark=K.paint('#2c2b28', 0.6), warm=K.paint('#9c8f78', 0.35, coat=0.2), hide=K.mat('leather', tint='#8a5a34'), oak=K.mat('wood_oak', tint='#8e5a34'), light=K.glow('#fbfdf8', 3.2), white=K.paint('#e9ebe7', 0.35))
    for part in (shell, shelves, basin, front, till, inner): part(**m)
    ways(K); B.brighter(K, 0.62, 8, 4200); P.wear(K, 0.06); P.tidy(K)
    K.cam('a', (0.1, 0.4, 1.62), (0.0, 9.0, 1.45), 20); K.cam('b', (-2.4, 8.9, 1.62), (1.6, 1.2, 1.2), 20); K.cam('c', (-0.4, 3.0, 1.6), (3.7, 5.6, 1.35), 22); K.cam('d', (0.4, 10.0, 1.6), (-1.0, 16.0, 1.0), 20); K.cam('e', (0.3, 3.1, 1.6), (0.0, 5.4, 0.85), 28); K.cam('f', (2.9, 15.9, 1.55), (-2.4, 11.6, 1.1), 20); K.cam('w', (0.0, -4.0, 1.62), (0.0, 5.0, 1.5), 26)


def shell(K, T, floor, lac, tile, joint, light, gray, warm, dark, steel, white, **_):
    P.sheet(K, 'floor', -W, 0, W, DEEP, 0, floor); K.wall([(W, 0), (W, DEEP), (-W, DEEP), (-W, 0)]); prof = [(0, 0.0), (0, H - R0)] + [(R0 - R0 * math.cos(math.radians(9 * i)), H - R0 + R0 * math.sin(math.radians(9 * i))) for i in range(1, 11)]      # (from the wall inward, up)
    for s in (-1, 1):
        n = len(prof); arc = [0.0]; [arc.append(arc[-1] + math.dist(prof[i], prof[i + 1])) for i in range(n - 1)]; V = [(s * (W - a), y, z) for y in (0, YB) for a, z in prof]; F = [(i, n + i, n + i + 1, i + 1) if s < 0 else (i, i + 1, n + i + 1, n + i) for i in range(n - 1)]; T.mesh('cove', V, F, lac, smooth=True, sharp=60, uv=[(y, a) for y in (0, YB) for a in arc])
        for k in range(1, 9):      # joints between the panels, up the wall and round the bend
            y = 0.12 + k * 1.16; q = [(s * (W - a - 0.0012), y + d, z - (0.0012 if z > H - R0 else 0)) for d in (-0.002, 0.002) for a, z in prof]; T.mesh('joint', q, [(i, n + i, n + i + 1, i + 1) if s < 0 else (i, i + 1, n + i + 1, n + i) for i in range(n - 1)], joint)
        T.quad('joint', [(s * (W - 0.0012), y, z) for y, z in (((0, H - R0 - 0.002), (YB, H - R0 - 0.002), (YB, H - R0 + 0.002), (0, H - R0 + 0.002)) if s < 0 else ((YB, H - R0 - 0.002), (0, H - R0 - 0.002), (0, H - R0 + 0.002), (YB, H - R0 + 0.002)))], joint)
    c = W - R0; P.sheet(K, 'ceil', -c, 0, c, YB, H, tile, False); [T.box('joint', x - 0.002, 0, H - 0.002, x + 0.002, YB, H, joint, 0) for x in [-c + 2 * c * i / 9 for i in range(10)]]; [T.box('joint', -c, y - 0.002, H - 0.002, c, y + 0.002, H, joint, 0) for y in [0.6 * i for i in range(1, 18)]]; t = 2 * c / 9
    for x, y in [(sx * t * 3, y) for y in (1.5, 4.5, 7.5) for sx in (-1, 1)] + [(0, y) for y in (2.7, 5.7, 8.7)]: q = t - 0.01; T.quad('panel', [(x - q / 2, y + 0.3 - 0.005, H - 0.004), (x + q / 2, y + 0.3 - 0.005, H - 0.004), (x + q / 2, y - 0.3 + 0.005, H - 0.004), (x - q / 2, y - 0.3 + 0.005, H - 0.004)], light); K.lamp('panel', x, y, H - 0.01, lm=2300, k=4200, w=q, d=0.59)
    A = At(K, -1.85, 0.16); A.box('sheet', -0.525, 0.0, 0.59, 0.525, 0.004, 2.01, white, 0); B.sign(A, 'sheet', 0, 1.30, 1.05, 1.42, -0.001)      # (a sheet that hangs behind the left pane)
    B.lintel(K, [(-W, 0), (W, 0), (W, YB), (-W, YB)], [0], H, lac, 2.9); B_ = At(K, 0, YB); P.wall(B_, 'rear', -W, W, H, lac, [(-1.08, 1.08, 0, 2.72)], t=0.20, jamb=steel, back=warm); [B_.box('joint', x - 0.002, -0.0015, 0, x + 0.002, 0, H, joint, 0) for x in (-2.35, 2.35)]; B_.box('joint', -W, -0.0015, 2.72, W, 0, 2.724, joint, 0); [B_.box('frame', *q, steel, 0.002) for q in ((-1.12, -0.02, 0, -1.08, 0.0, 2.76), (1.08, -0.02, 0, 1.12, 0.0, 2.76), (-1.08, -0.02, 2.72, 1.08, 0.0, 2.76))]
    for s in (-1, 1):      # two rows of round lamps beside the opening
        for z in (1.52, 1.94, 2.36): B.bulbs(B_, [(s * 1.42, -0.115, z)], 0.088, 3300, 260, 5.0); B_.turn('cup', [[0.060, 0.0], [0.060, 0.03], [0.045, 0.045]], s * 1.42, 0, z, steel, 18, axis=1)


ZS = (0.72, 1.03, 1.34, 1.65, 1.96); TOP, BAY, DP = 2.28, 0.62, 0.30


def shelves(K, alu, gray, joint, dark, **_):      # frames of square aluminum profile; closed drawers below, the same bottles in every field
    def bay(A):
        a = BAY / 2; [A.box('post', -a - 0.02, b, 0, -a + 0.02, b + 0.04, TOP, alu, 0.002, 2) for b in (-DP, -0.05)]; [A.box('rail', -a + 0.02, b, z - 0.03, a - 0.02, b + 0.03, z, alu, 0, 0) for z in (*ZS, TOP) for b in (-DP + 0.005, -0.04)]; [A.box('board', -a + 0.02, -DP + 0.035, z - 0.006, a - 0.02, -0.04, z - 0.0005, alu, 0, 0, caps=(1, 1)) for z in (*ZS, TOP)]
        for i in range(2): A.box('drawer', -a + 0.024, -DP + 0.008, 0.10 + i * 0.295, a - 0.024, -0.05, 0.385 + i * 0.295, gray, 0.002, 0); A.box('pull', -0.03, -DP + 0.002, 0.34 + i * 0.295, 0.03, -DP + 0.008, 0.352 + i * 0.295, dark, 0)
    P.own(K, 'bay_alu', bay, solid=[[-BAY / 2, -DP, BAY / 2, 0, TOP]]); r = K.rnd
    for s, a, h, n in ((1, (W - 0.03, 9.15), 90, 11), (-1, (-W + 0.03, 3.35), 270, 9)):
        for i in range(n):
            x, y = D.to(a[0], a[1], h, 0, (i + 0.5) * BAY); K.put('bay_alu', x, y, h=(h + 180) % 360)
            if i % 2 == 0: R = S.Rack(K, '%s%d' % ('RL'[s < 0], i // 2), 'shelf', *D.to(a[0], a[1], h, -DP - 0.03, (i + 1) * BAY), h, 1.34, 1.2)
            for j in (2, 1, 3, 0, 4):
                kind = HAND[0] if (i // 2 + j // 2) % 3 else HAND[1] if j % 2 else SKIN[(i // 2) % 3]; c = kind[2][(i // 2 + j) % len(kind[2])]
                for k in range(2): R.put(kind[0], *D.to(a[0], a[1], h, -DP + 0.075, i * BAY + 0.165 + k * 0.29), ZS[j], (h + 180) % 360, kind[3], kind[4], c)
            if i % 2 or i == n - 1: R.done()
        A = At(K, a[0], a[1], (h + 180) % 360); A.box('post', n * BAY - 0.02, -DP, 0, n * BAY + 0.02, -DP + 0.04, TOP, alu, 0.002, 2); A.box('post', n * BAY - 0.02, -0.05, 0, n * BAY + 0.02, -0.01, TOP, alu, 0.002, 2)


def ringof(A, name, r0, r1, z0, z1, mat, n=56): A.turn(name, [[r1, z0], [r1, z1], [r0, z1]] if r0 > 0 else [[r1, z0], [r1, z1]], 0, 0, 0, mat, n)


def basin(K, steel, alu, dark, oak, hide, gray, **_):      # a foot, two steel rings with a dark gap, a drum of brown panels with taps, a disc over it
    x, y = 0.0, 5.45; A = At(K, x, y); n = 60; K.block(x - 0.80, y - 0.80, x + 0.80, y + 0.80, 1.16); K.solid.append(dict(box=[-0.80, -0.80, 0.80, 0.80, 1.16], x=x, y=y, h=135, z=0))
    A.turn('foot', [[0.50, 0.0], [0.50, 0.02], [0.46, 0.03], [0.46, 0.56]], 0, 0, 0, steel, 40); A.turn('dish', [[0.46, 0.555], [1.00, 0.56], [1.02, 0.57], [1.02, 0.675], [1.00, 0.685]], 0, 0, 0, steel, n); A.turn('gap', [[0.965, 0.680], [0.965, 0.715]], 0, 0, 0, dark, n); A.turn('dish', [[0.965, 0.712], [1.00, 0.712], [1.02, 0.722], [1.02, 0.835], [1.005, 0.845], [0.965, 0.845], [0.950, 0.800], [0.66, 0.800], [0.655, 0.800]], 0, 0, 0, steel, n)
    m = 12; r = 0.655      # the drum: panels of brown leather and dark steel in turn
    for i in range(m): t = [math.tau * (i + k / 4) / m for k in range(5)]; A.mesh('drum', [(r * math.cos(a), r * math.sin(a), z) for z in (0.80, 1.095) for a in t], [(k, k + 1, 6 + k, 5 + k) for k in range(4)], (hide, dark, oak)[(0, 1, 1)[i % 3]], smooth=True, sharp=60)
    A.turn('disc', [[0.62, 1.092], [0.875, 1.095], [0.885, 1.102], [0.885, 1.145], [0.875, 1.152], [0.84, 1.152], [0.835, 1.140], [0.0, 1.140]], 0, 0, 0, steel, n)
    for i in range(4): t = math.tau * (i + 0.5) / 4 - 0.26; c, s = math.cos(t), math.sin(t); A.pipe('tap', [(r * c, r * s, 1.0), ((r + 0.09) * c, (r + 0.09) * s, 1.01), ((r + 0.15) * c, (r + 0.15) * s, 0.985), ((r + 0.16) * c, (r + 0.16) * s, 0.94)], 0.012, steel, 8, 4); [At(K, x + r * math.cos(t + d), y + r * math.sin(t + d), (90 - math.degrees(t + d)) % 360).turn('knob', [[0.018, 0.0], [0.018, 0.035], [0.0, 0.037]], 0, 0, 1.0, steel, 12, axis=1) for d in (-0.12, 0.12)]
    RR = S.Rack(K, 'S0', 'table', x, y - 1.07, 0, 0.85, 1.4, (x, y)); say = [('Hand wash, 500 ml', 45), ('Hand balm, 120 ml', 41), ('Face cleanser', 49)]
    for i in range(14):
        t = math.tau * i / 14 + 0.22; g = (90 - math.degrees(t)) % 360
        if any(abs((t - (math.tau * (k + 0.5) / 4 - 0.26) + math.pi) % math.tau - math.pi) < 0.20 for k in range(4)): continue
        k = i % 3; RR.put(('bt_flask', 'bt_drop', 'bt_flask')[k], x + 0.845 * math.cos(t), y + 0.845 * math.sin(t), 0.800, g, *say[k], (AMBER, AMBER, DARK)[k], s=(0.72, 0.8, 0.72)[k])
    RR.done(); K.lamp('spot', x, y - 0.4, H - 0.02, lm=1500, k=3900, deg=60, soft=0.8, aim=(x, y, 0.9))


def front(K, alu, white, **_):      # two low steps of white boards on aluminum legs beside the way in, bottles in rows on them
    for n, (x, y, h) in enumerate(((2.45, 0.62, 0.44), (2.45, 1.08, 0.76))):
        A = At(K, x, y); [A.box('leg', a, b, 0, a + 0.03, b + 0.03, h - 0.02, alu, 0.002, 2) for a in (-0.50, 0.47) for b in (-0.20, 0.17)]; [A.box('rail', -0.47, b, h - 0.05, 0.47, b + 0.02, h - 0.02, alu, 0) for b in (-0.195, 0.175)]; A.box('top', -0.51, -0.21, h - 0.02, 0.51, 0.21, h, white, 0.002); K.block(x - 0.51, y - 0.21, x + 0.51, y + 0.21, h)
        for b in (-0.10, 0.06): [K.put('bt_flask', x + (i - 1) * 0.29, y + b, h, h=180, solid=False, tint=AMBER) for i in range(3)]
    A = At(K, -W, 0, 90); A.box('shelf', 2.35, -0.20, 1.55, 3.05, 0, 1.575, alu, 0.002, 0); K.put('box_low', -W + 0.12, 2.58, 1.575, h=90, solid=False, tint='#7fb2c9'); K.put('box_low', -W + 0.12, 2.85, 1.575, h=90, solid=False, tint='#a9cbd6')


def till(K, alu, white, oak, gray, f, **_):      # a table of the same profile, the drawer unit under it, a dark oak top
    x0, x1, y0, y1, h = 1.55, 3.10, 8.35, 8.95, 0.93; T = At(K); [T.box('leg', a, b, 0, a + 0.04, b + 0.04, h - 0.04, alu, 0.002, 2) for a in (x0, x1 - 0.04) for b in (y0, y1 - 0.04)]; T.box('box', x0 + 0.05, y0 + 0.02, 0.32, x1 - 0.05, y1 - 0.02, h - 0.045, gray, 0.003); T.box('top', x0 - 0.02, y0 - 0.02, h - 0.04, x1 + 0.02, y1 + 0.02, h, oak, 0.003, 0); K.block(x0, y0, x1, y1, h); B.till(K, 2.15, 8.63, h, 0, 0.85, 0.62); K.put('bag_paper', 2.82, 8.66, h, h=176, solid=False)


def inner(K, T, f, warm, steel, dark, hide, alu, joint, lac, **_):      # the second room: walls the color of clay, a low ceiling that glows
    HB, y0, c = 2.46, YB + 0.20, DEEP; x1 = W; [At(K, *q).face('wall', a0, 0, a1, H, 0, warm) for q, a0, a1 in (((-W, 0, 90), y0, c), ((W, 0, 270), -c, -y0), ((0, DEEP), -W, W))]; gl = K.glow('#ffdcae', 1.25); m = 0.55; P.sheet(K, 'ceil', -W, y0, W, c, HB, K.paint('#5b5347', 0.7), False)
    cols, rows = 4, 4; gx, gy = (2 * x1 - 2 * m) / cols, (c - y0 - 2 * m) / rows
    for i in range(cols):
        for j in range(rows): a, b = -x1 + m + i * gx + 0.012, y0 + m + j * gy + 0.012; T.quad('panel', [(a, b + gy - 0.024, HB - 0.004), (a + gx - 0.024, b + gy - 0.024, HB - 0.004), (a + gx - 0.024, b, HB - 0.004), (a, b, HB - 0.004)], gl)
    for i in range(2):
        for j in range(2): K.lamp('panel', -x1 + m + (i + 0.5) * 2 * gx, y0 + m + (j + 0.5) * 2 * gy, HB - 0.02, lm=900, k=2700, w=2 * gx - 0.1, d=2 * gy - 0.1)
    [At(K, *q).box('joint', a - 0.002, -0.0015, 0, a + 0.002, 0, HB, joint, 0) for q, L in (((-W, 0, 90), (12.0, 13.6, 15.2)), ((W, 0, 270), (-12.0, -13.6, -15.2)), ((0, DEEP), (-2.2, -0.7, 0.8, 2.3))) for a in L]
    seg = [(-2.95, 12.45, 82), (-2.92, 13.37, 90), (-2.93, 14.29, 96), (-2.56, 15.10, 132), (-1.80, 15.64, 160), (-0.90, 15.82, 178)]; cloth = K.mat('wool', tint='#7d6a4a')      # a couch of six pieces that goes round the corner
    def piece(A): A.box('plinth', -0.42, -0.36, 0.0, 0.42, 0.36, 0.10, dark, 0.004); P.pillow(A, 'seat', -0.455, -0.44, 0.10, 0.455, 0.40, 0.43, cloth, 0.06, (0.004, 0.012, 0.02), (6, 6, 3)); P.pillow(A, 'back', -0.455, 0.16, 0.40, 0.455, 0.42, 0.74, cloth, 0.07, (0.004, 0.02, 0.012), (6, 4, 3))
    P.own(K, 'couch_piece', piece, solid=[[-0.45, -0.44, 0.45, 0.42, 0.74]])
    for i, (x, y, h) in enumerate(seg): K.put('couch_piece', x, y, h=h)
    for i, g in ((0, 82), (2, 96), (4, 160)): x, y, _h = seg[i]; K.mark('seat', *D.to(x, y, g, 0.02), 0.43, g, sort='sofa', at=[round(v, 3) for v in D.to(x, y, g, 0.95)])
    K.put('coffee_table_drum', -0.88, 13.85, solid=True) if (__import__('kit').LIB / 'props/coffee_table_drum/prop.blend').exists() else None; A = At(K, 0, DEEP)
    for x in (-1.35, -0.55, 0.25): A.turn('plate', [[0.075, 0.0], [0.075, 0.012], [0.02, 0.018]], x, 0, 1.62, steel, 20, axis=1); A.pipe('arm', [(x, -0.01, 1.62), (x, -0.10, 1.64), (x, -0.15, 1.70)], 0.008, steel, 6, 4); At(K, x, DEEP - 0.16, 180, 1.70).turn('shade', [[0.10, 0.0], [0.105, 0.01], [0.075, 0.10], [0.035, 0.13]], 0, 0, 0, K.paint('#ead9b4', 0.5), 22); At(K, x, DEEP - 0.16, 180, 1.70).quad('light', [(0.095 * math.cos(-math.tau * i / 16), 0.095 * math.sin(-math.tau * i / 16), 0.006) for i in range(16)], K.glow('#ffdca8', 6)); K.lamp('spot', x, DEEP - 0.16, 1.69, lm=420, k=2500, deg=120, soft=0.9, aim=(x, DEEP - 0.20, 0.3)); K.lamp('bulb', x, DEEP - 0.16, 1.86, lm=90, k=2500, r=0.05)      # three old wall lamps
    bx, by = 2.75, 13.4; C = At(K, bx, by); C.turn('core', [[0.235, 0.0], [0.235, 0.80]], 0, 0, 0, dark, 24); n = 30; k = 26      # the basin on its coil of wire
    V, F = [], []
    for i in range(k * n + 1):
        t = math.tau * i / n; z = 0.012 + 0.80 * i / (k * n); r_ = 0.255
        for q in range(5): a = math.tau * q / 5; V.append(((r_ + 0.0125 * math.cos(a)) * math.cos(t), (r_ + 0.0125 * math.cos(a)) * math.sin(t), z + 0.0125 * math.sin(a)))
    F = [(i * 5 + q, (i + 1) * 5 + q, (i + 1) * 5 + (q + 1) % 5, i * 5 + (q + 1) % 5) for i in range(k * n) for q in range(5)]; C.mesh('coil', V, F, steel, smooth=True, sharp=180); C.turn('well', [[0.26, 0.815], [0.345, 0.835], [0.352, 0.90], [0.345, 0.905], [0.335, 0.90], [0.322, 0.845], [0.03, 0.825], [0.0, 0.825]], 0, 0, 0, steel, 40); K.block(bx - 0.33, by - 0.33, bx + 0.33, by + 0.33, 0.9)
    E = At(K, W, by, 270); E.pipe('tap', [(0, 0.0, 1.16), (0, -0.44, 1.16), (0, -0.60, 1.16), (0, -0.64, 1.10)], 0.012, steel, 8, 3); B.looking(E, 0, 1.62, 0.60, 0.78, -0.01, steel, 0.02); K.lamp('spot', W - 1.0, by, HB - 0.03, lm=700, k=2800, deg=60, soft=0.8, aim=(W - 0.4, by, 0.95)); K.mark('idle', bx - 0.85, by, 0, 90, role='browse')
    F_ = At(K, W, 11.6, 270); [F_.box('shelf', -0.75, -0.22, z - 0.02, 0.75, 0, z, alu, 0.002, 0) for z in (0.95, 1.30, 1.65)]; RR = S.Rack(K, 'P0', 'shelf', W - 0.26, 11.6, 90, 1.3, 1.5); [B.stock(K, (W - 0.22, 12.33), 90, z, 1.46, [('flacon_c', 0.25, [AMBER, DARK, CREAM], 'Eau de parfum', 205), ('box_up', 0.26, [CREAM, '#c9b489'], 'Eau de parfum, 50 ml', 205), ('candle_big', 0.33, [AMBER, CREAM], 'Scented candle', 118)], RR, 0.05, (1, 2), (0.05, 0.12)) for z in (1.30, 0.95, 1.65)]; RR.done(); B.line(K, W - 0.2, 10.9, W - 0.2, 12.3, HB - 0.06, 500, 2800, aim=(0.12, 0, -0.8))
    P.door(At(K, 2.55, DEEP), -0.42, 0.42, 2.05, warm, f['steel'], warm); P.exit_sign(At(K, 2.55, DEEP), f, 0, 2.24)


def ways(K):
    W_ = S.way(K); W_((0, 0.0), (0, 1.6), (0, 3.7), (1.75, 4.2), (1.95, 5.5), (1.70, 6.9), (1.2, 7.3), (0, 7.4), (-1.6, 7.0), (-1.95, 5.5), (-1.75, 4.2), (0, 3.7)); W_((0, 7.4), (0, 9.4), (0, 10.4), (0.3, 11.4), (0.9, 12.6), (1.5, 13.4), (1.3, 14.5), (1.9, 15.6)); W_((0.9, 12.6), (0.2, 12.8), (-0.6, 12.6), (-1.9, 12.35), (-1.95, 13.3), (-1.95, 14.2), (-1.45, 14.85), (-0.2, 14.85), (1.3, 14.5)); W_((0, 1.6), (1.6, 2.1), (2.35, 3.0), (2.3, 4.6), (1.95, 5.5)); W_((0, 1.6), (-1.7, 2.2), (-2.3, 3.4), (-1.95, 5.5)); W_((1.2, 7.3), (2.15, 7.45)); W_((-1.6, 7.0), (-2.3, 8.0), (-1.6, 9.2), (0, 9.4)); K.mark('way', 0, 0, pts=[[0, 9.4], [1.2, 9.55], [2.15, 9.5]], staff=1)
    for x, y, h in ((-2.45, 6.4, 270), (2.4, 5.2, 90), (0.1, 4.0, 0)): K.mark('idle', x, y, 0, h, role='browse')
    K.mark('stand', -1.7, 8.75, 0, 160, role='clerk'); K.mark('staff', 0, 0, 0, 0, top='#4a4a44', legs='#2b2b2b')
