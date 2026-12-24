# Sephora, Bellevue Square, level 1: 18 m wide, open to the concourse beside a pier striped black and white like the columns inside. Dark shiny tiles, white ceiling full of small square lamps;
# right behind the door a black console with three upright screens between two black towers of small things; at the left, behind the glass, the studio: black frames with a lit head, in which mirrors ringed with light hang over white tables;
# along both walls white shelves over a pale cabinet, a black band above them and over that lit pictures and stripes by turns; black gondolas with black trays of testers; at the back the desk before a striped wall.
import math
import parts as P, stores as S, beauty as B, dining as D
from parts import At
Q = S.store('sephora', 17.6); W, DEEP, H = Q['w'] / 2, 17.6, 4.2
ROOM = dict(w=Q['w'], d=DEEP, h=H, front=dict(Q['front'], door=[-1.35, 1.75], filled=1), panes=[], seed=11)
LOOKS = [dict(id='sephora', cap='#17171a', trim='#d4b06c', art1='smear', art2='powder', art3='petals', art4='drops', art5='strokes', brand=dict(text='SEPHORA', face='josefinB', ink='#ffffff', back='#131315', space=0.12), cat1=dict(text='MAKEUP', face='josefinB', ink='#ffffff', back='#131315', space=0.2), cat2=dict(text='SKIN CARE', face='josefinB', ink='#ffffff', back='#131315', space=0.2),
    cat3=dict(text='FRAGRANCE', face='josefinB', ink='#ffffff', back='#131315', space=0.2), cat4=dict(text='HAIR', face='josefinB', ink='#ffffff', back='#131315', space=0.2), cat5=dict(text='BEST SELLERS', face='josefinB', ink='#c8102e', back='#ffffff', space=0.12), cat6=dict(text='TRAVEL SIZE', face='josefinB', ink='#131315', back='#ffffff', space=0.12), cat7=dict(text='beauty studio', face='didone', ink='#17171a', back='#ffffff'), scr1='petals', scr2='haze', scr3='bloom', easel=dict(text='this week\nin the studio', face='dancing', ink='#c8102e', back='#fbf6f3', rows=[1, 0.72]))]
PALE, SKIN, ROSE, DEEP_, SEA, HOT = ['#f4f1ec', '#e9e4da', '#ffffff', '#dfe6ea'], ['#e8c8aa', '#d3a27a', '#b57d55', '#f0dcc8'], ['#f0c9c9', '#e8a9ad', '#d98a94', '#f6e3e0'], ['#1b1b1f', '#2b2430', '#3a1c28', '#20242e'], ['#9ec3cc', '#7fa8b8', '#c8dcd6', '#5f8f8c'], ['#d8412f', '#e8743a', '#e9b53c', '#c2275a']
LIPS = [('lip_tray', 0.27, ['#ffffff'], 'Lipstick, rose', 26), ('bt_drop', 0.25, SKIN, 'Foundation', 42), ('box_low', 0.27, DEEP_ + ROSE, 'Eye palette', 52), ('jar_low', 0.25, ROSE + SKIN, 'Setting powder', 34), ('flacon_c', 0.25, SKIN + ROSE, 'Lip gloss', 22)]
CARE = [('bt_pump', 0.25, PALE + SEA, 'Gentle cleanser', 32), ('jar_low', 0.25, PALE + SEA, 'Night cream', 58), ('bt_drop', 0.25, PALE + ['#d9a93f', '#c98f52'], 'Face serum', 68), ('bt_slim', 0.23, SEA + PALE + ROSE, 'Toner', 29), ('tube_up', 0.26, PALE + ROSE + ['#f0b23c'], 'Sunscreen', 36), ('box_up', 0.26, PALE + SEA, 'Eye cream', 48)]
SCENT = [('flacon_a', 0.25, ['#e8cfae', '#e6b9a8', '#c9a15e', '#f1e3cf'], 'Eau de parfum, amber', 128), ('flacon_b', 0.28, ['#f0c4c8', '#e9d6b0', '#cfe0e6'], 'Eau de parfum, rose', 98), ('flacon_c', 0.25, ['#1d2436', '#6b2a3a', '#e6d6bd'], 'Eau de toilette', 84), ('candle_big', 0.33, PALE + DEEP_, 'Candle, three wicks', 45)]
HAIR = [('bt_pump', 0.25, SEA + HOT + DEEP_, 'Shampoo', 31), ('bt_mist', 0.23, HOT + ROSE + PALE, 'Hair mist', 28), ('tube_up', 0.26, HOT + SEA, 'Hair mask', 34), ('bt_slim', 0.23, DEEP_ + HOT, 'Hair oil', 38)]
KINDS = [LIPS, CARE, SCENT, HAIR]


def build(K):
    m = dict(K=K, T=At(K), f=P.fixtures(K), black=K.paint('#141416', 0.22, coat=0.4), white=K.paint('#f3f2ee', 0.30), wall=K.paint('#efede8', 0.8), pale=K.paint('#d9d5cc', 0.45), floor=K.mat('concrete_floor', tint='#857b76', rough=0.24, bump=0.3), joint=K.paint('#171413', 0.8), led=K.glow('#fff4e4', 5.0), red=K.paint('#c2101f', 0.4), steel=K.paint('#c4c6c8', 0.28, 1.0), dark=K.paint('#1d1c1c', 0.7))
    for part in (shell, walls, gondolas, studio, console, desk, entry, lamps): part(**m)
    ways(K); B.brighter(K, 0.95, 60, 3800); P.wear(K, 0.10); P.tidy(K)
    K.cam('a', (0.4, 0.5, 1.62), (-0.6, 9.0, 1.35), 20); K.cam('b', (-7.4, 1.6, 1.62), (4.0, 12.0, 1.3), 20); K.cam('c', (7.0, 15.2, 1.62), (-4.0, 3.0, 1.35), 20); K.cam('d', (7.1, 4.9, 1.6), (9.2, 8.6, 1.5), 20); K.cam('e', (-3.9, 7.1, 1.58), (-6.6, 3.0, 1.2), 22); K.cam('f', (0.3, 10.9, 1.62), (0, 17.6, 1.5), 22); K.cam('w', (1.0, -3.2, 1.62), (-0.4, 6.0, 1.5), 22); K.cam('g', (4.75, 6.2, 1.5), (6.3, 7.4, 1.0), 26); K.cam('h', (-0.9, 1.6, 1.6), (0.6, 4.4, 1.15), 24)


COLS = [(-3.3, 4.9), (3.3, 4.9), (-3.3, 11.9), (3.3, 11.9)]; BAY, N, Y0 = 1.2, 11, 1.75; TOP = 2.10      # where the columns stand; how wide a bay of the walls is, how many there are and where they begin; how high they are


def shell(K, T, floor, wall, joint, black, white, **_):
    B.hall(K, Q['P'], floor, wall, K.paint('#f4f2ed', 0.9), None, slab=(0.6, 0.6), joint=joint, closed=Q['closed']); [B.column(K, x, y, 0.66, 0.66, H, [black, white], 0.232) for x, y in COLS]; B.column(K, -1.78, 0.52, 0.46, 0.46, H, K.paint('#a3a5a4', 0.35))


def walls(K, T, black, white, wall, pale, led, steel, dark, **_):
    zs = [0.50, 0.86, 1.17, 1.46, 1.74]; B.case(K, 'bay_wall', BAY, TOP, zs, white, white, deep=0.34, side=0.018, thick=0.02, base=dict(h=0.50, deep=0.46, mat=pale, top=white, doors=1, toe=0.07, dark=dark), led=led, lip=K.paint('#141416', 0.3))
    for s, a, h in ((1, (W, Y0 + N * BAY), 90), (-1, (-W, Y0), 270)):      # the right wall runs from the back to the front as one stands before it, the left one the other way
        kind = lambda i: KINDS[(i // 3 if s > 0 else 3 - i // 3) % 4]; B.run(K, 'bay_wall', a, h, N, BAY, zs, lambda i, j: kind(i), out=0.46, rack='RL'[s < 0], gap=(0.03, 0.17))
        A = At(K, s * W, 0, 270 if s > 0 else 90); y = lambda v: -v if s > 0 else v; L0, L1 = sorted((y(Y0), y(Y0 + N * BAY))); A.box('band', L0, -0.36, TOP, L1, 0, TOP + 0.26, black, 0.002); A.box('shelf', L0, -0.30, TOP + 1.42, L1, 0, TOP + 1.50, white, 0.002); A.box('line', L0 + 0.02, -0.27, TOP + 1.412, L1 - 0.02, -0.24, TOP + 1.42, led, 0)
        for i in range(4):
            c, u = L0 + (i + 0.5) * (L1 - L0) / 4, (L1 - L0) / 8
            if (i + (s < 0)) % 2: [A.face('stripe', c - u, TOP + 0.27 + k * 0.23, c + u, TOP + 0.27 + (k + 1) * 0.23, -0.012, black if k % 2 == 0 else white) for k in range(5)]
            else: A.pic('art%d' % (i // 2 * 2 + (1 if s > 0 else 2)), c, TOP + 0.84, 2 * u - 0.02, 1.12, -0.03)
            B.sign(A, 'cat%d' % ((KINDS.index(kind(round((c - L0) / BAY - 0.5))) + 1)), c, TOP + 0.13, 1.5, 0.17, -0.3605)
        for b0, b1 in ((L0 - 0.02, L0), (L1, L1 + 0.02)): A.box('end', b0, -0.47, 0, b1, 0, TOP + 0.26, black, 0.002)
        K.block(*sorted((s * W, s * (W - 0.47)))[:1], Y0, max(s * W, s * (W - 0.47)), Y0 + N * BAY, TOP); x = s * (W - 0.32)
        for z, lm in ((TOP - 0.05, 5200), (1.44, 1500), (1.15, 1300), (0.84, 1100)): B.line(K, x + (0 if z > 2 else s * 0.01), Y0, x, Y0 + N * BAY, z, lm, 3600, aim=(s * 0.30, 0, -0.7))
        B.line(K, s * (W - 0.255), Y0, s * (W - 0.255), Y0 + N * BAY, TOP + 1.40, 5200, 3300, aim=(s * 0.16, 0, -0.6))


GON = [(-6.25, 8.75), (-6.25, 11.75), (0.0, 8.4), (6.25, 3.75), (6.25, 7.15), (6.25, 10.55), (-3.3, 8.4), (3.3, 8.4)]      # the gondolas: all of them long along y


def gondolas(K, black, white, pale, led, dark, red, steel, **_):
    w, d, top = 2.4, 0.96, 0.80
    def f(A):      # both sides alike: a cabinet, trays that lean on it, a lit back with one shelf, a black head
        A.box('toe', -w / 2 + 0.04, -d / 2 + 0.06, 0, w / 2 - 0.04, d / 2 - 0.06, 0.09, dark, 0, caps=(0, 0)); A.box('body', -w / 2 + 0.02, -d / 2, 0.09, w / 2 - 0.02, d / 2, top - 0.03, white, 0.002, caps=(1, 0)); A.box('top', -w / 2 + 0.02, -d / 2 - 0.012, top - 0.03, w / 2 - 0.02, d / 2 + 0.012, top, black, 0.002)
        for x in (-w / 2, w / 2 - 0.022): A.prism('end', 0, [(-d / 2 - 0.014, 0), (d / 2 + 0.014, 0), (d / 2 + 0.014, 0.92), (0.17, 1.42), (-0.17, 1.42), (-d / 2 - 0.014, 0.92)], x, x + 0.022, black, 0.002); A.box('end', x, -0.17, 1.42, x + 0.022, 0.17, 1.60, black, 0.002)
        A.box('spine', -w / 2 + 0.02, -0.02, top, w / 2 - 0.02, 0.02, 1.44, K.paint('#fbfaf6', 0.5), 0, caps=(0, 0)); A.box('head', -w / 2 + 0.02, -0.17, 1.42, w / 2 - 0.02, 0.17, 1.60, black, 0.002)
        for s in (-1, 1):
            C = A.at(0, 0, 180 if s < 0 else 0); C.box('shelf', -w / 2 + 0.022, -0.185, 1.145, w / 2 - 0.022, -0.02, 1.165, white, 0.001); C.box('led', -w / 2 + 0.03, -0.165, 1.414, w / 2 - 0.03, -0.145, 1.42, led, 0); C.box('led', -w / 2 + 0.03, -0.175, 1.139, w / 2 - 0.03, -0.160, 1.145, led, 0); [C.box('gap', x - 0.0012, -d / 2 - 0.0008, 0.10, x + 0.0012, -d / 2 + 0.001, top - 0.035, dark, 0) for x in (-0.4, 0.4)]
    P.own(K, 'gondola', f, solid=[[-w / 2, -d / 2, w / 2, d / 2, 1.6]])
    for n, (x, y) in enumerate(GON):
        K.put('gondola', x, y, h=90); k = KINDS[(0, 3, 0, 1, 1, 2, 0, 1)[n]]
        for h in (90, 270):      # whoever stands left of it looks to the right
            R = S.Rack(K, 'G%d%s' % (n, 'ab'[h > 180]), 'shelf', *D.to(x, y, h, -d / 2 - 0.03), h, 1.0, 2.2); a = D.to(x, y, h, -d / 2, -w / 2 + 0.03)
            B.stock(K, D.to(x, y, h, -0.185, -w / 2 + 0.03), h, 1.165, w - 0.06, [q for q in k if q[0] not in ('candle_big', 'lip_tray')], R, 0.05, (1, 2))
            for i in range(4):      # black trays of testers: four of them where there is make-up, elsewhere two with goods between them
                if k is LIPS or i % 2: t = ('test_face', 'test_color', 'test_liner', 'test_lacquer')[(i * (3 if h > 180 else 1) + n) % 4] if k is LIPS else ('test_face', 'test_color')[n % 2] if k is CARE and i == 3 else 'mirror_table'; K.put(t, *D.to(a[0], a[1], h, 0.155, 0.29 + i * 0.585), top, h=(h + 180) % 360, solid=False, **(dict(tint='#17171a') if t != 'mirror_table' else {}))
            if k is not LIPS: [B.stock(K, D.to(a[0], a[1], h, 0.03, i * 0.585), h, top, 0.56, [q for q in k if q[0] != 'lip_tray'], R, 0.06, (1, 2)) for i in (0, 2)]
            R.done(); B.sign(At(K, *D.to(x, y, h, -0.1705), (h + 180) % 360), 'cat%d' % (1, 4, 5, 2, 5, 3, 1, 2)[n], 0, 1.51, 1.3, 0.14)
        for s in (-1, 1): K.lamp('panel', x + s * 0.155, y, 1.41, lm=560, k=3700, w=0.03, d=2.2, aim=(x + s * 0.10, y, 0.9)); K.lamp('panel', x + s * 0.168, y, 1.135, lm=300, k=3700, w=0.03, d=2.2, aim=(x + s * 0.22, y, 0.8))


def studio(K, black, white, **_):      # where one is made up: two black frames with a lit head, in each of them two mirrors ringed with light that hang over a long white table and are looked into from both sides
    w, d, top, x = 2.60, 1.30, 2.36, -6.0; A_ = lambda y, g: At(K, x, y, g)
    def bay(A):
        [A.box('post', a - 0.028, b - 0.028, 0, a + 0.028, b + 0.028, 2.05, black, 0.002, 2, (0, 0)) for a in (-w / 2 + 0.03, w / 2 - 0.03) for b in (-d / 2 + 0.03, d / 2 - 0.03)]; A.box('head', -w / 2, -d / 2, 2.05, w / 2, d / 2, top, black, 0.002); [A.box('leg', a - 0.03, -0.25, 0, a + 0.03, 0.25, 0.72, white, 0.002, caps=(0, 0)) for a in (-0.98, 0.98)]; A.box('table', -1.16, -0.32, 0.72, 1.16, 0.32, 0.76, white, 0.003)
    P.own(K, 'studio_bay', bay, solid=[[-1.16, -0.32, 1.16, 0.32, 0.76], *[[a - 0.03, b - 0.03, a + 0.03, b + 0.03, 2.05] for a in (-w / 2 + 0.03, w / 2 - 0.03) for b in (-d / 2 + 0.03, d / 2 - 0.03)]])
    def mirror(A):
        lit = K.glow('#fff6ea', 6.0); A.box('back', -0.27, -0.016, 0.86, 0.27, 0.016, 1.78, black, 0.002); [A.box('rod', a - 0.006, -0.006, 1.78, a + 0.006, 0.006, 2.05, black, 0, caps=(0, 0)) for a in (-0.2, 0.2)]
        for g in (0, 180): C = A.at(0, 0, g); C.quad('mirror', [(-0.205, -0.0175, 0.925), (0.205, -0.0175, 0.925), (0.205, -0.0175, 1.715), (-0.205, -0.0175, 1.715)], K.paint('#eef0f0', 0.02, 1.0, name='mirror')); [C.face('light', *q, -0.0172, lit) for q in ((-0.25, 0.88, -0.21, 1.76), (0.21, 0.88, 0.25, 1.76), (-0.21, 0.88, 0.21, 0.92), (-0.21, 1.72, 0.21, 1.76))]
    P.own(K, 'studio_mirror', mirror); B.perch(K, 'perch_black', black, K.paint('#1b1b1e', 0.6))
    for n, y in enumerate((2.65, 5.75)):
        K.put('studio_bay', x, y); K.lamp('panel', x, y, 2.04, lm=1500, k=3700, w=2.2, d=0.8)
        for g in (0, 180): B.sign(A_(y, g), 'cat7', 0, 2.205, w - 0.09, 0.235, -d / 2 - 0.002, 1)
        for i, a in enumerate((-0.55, 0.55)):
            K.put('studio_mirror', x + a, y, solid=False)
            for s, g in ((-1, 0), (1, 180)):
                b = y + s * 0.74; K.put('perch_black', x + a, b, h=(g + 180 + (9, -12, 6, -4)[(i + n + (s > 0)) % 4]) % 360); K.mark('seat', x + a, b, 0.48, g, sort='chair', role='client', at=[round(x + a, 3), round(y + s * 1.22, 3)], id='M%d%d%s' % (n, i, 'ab'[s > 0])); K.lamp('panel', x + a, y + s * 0.05, 1.32, lm=240, k=3900, w=0.4, d=0.8, aim=(x + a, y + s * 1.0, 1.2))
                q = ('brush_cups', 'lip_tray', 'jar_low', 'bt_drop'); [K.put(q[(i + n + (s > 0) + 2 * m) % 4], x + a + e, y + s * 0.20, 0.76, h=(g + 180) % 360, solid=False, tint=('#1b1b1f', '#f0dcc8')[m]) for m, e in enumerate((-0.34, 0.33))]
        K.mark('mirror', x + 0.55, y - 0.0175, 1.32, 180, w=0.41, hh=0.79)


def console(K, black, white, steel, red, dark, **_):      # what one sees first: three screens on a black console, a tower of small things at either side
    x, y = 0.2, 4.25
    def f(A):
        A.box('top', -1.2, -0.30, 0.90, 1.2, 0.30, 0.95, black, 0.003); [A.box('leg', a - 0.016, b - 0.016, 0, a + 0.016, b + 0.016, 0.90, steel, 0.001, 2, (0, 0)) for a in (-1.14, -0.4, 0.4, 1.14) for b in (-0.25, 0.25)]; A.box('shelf', -1.14, -0.24, 0.20, 1.14, 0.24, 0.225, black, 0.002)
        for i in range(3):
            a = (i - 1) * 0.76; A.box('screen', a - 0.245, 0.02, 0.985, a + 0.245, 0.065, 1.865, black, 0.004); A.box('foot', a - 0.10, -0.04, 0.95, a + 0.10, 0.12, 0.985, black, 0.002); c = K.glow(('#ff8fbe', '#8fc4f2', '#a9e07a')[i], 1.5); T_ = A.at(a + 0.10, -0.12); T_.box('pad', -0.075, 0.0, 0.95, 0.075, 0.03, 1.13, black, 0.003); T_.face('glow_pad', -0.066, 0.96, 0.066, 1.12, -0.002, c)
    P.own(K, 'console', f, solid=[[-1.2, -0.30, 1.2, 0.30, 1.86]]); K.put('console', x, y, h=180); A = At(K, x, y); [B.sign(A, 'scr%d' % (i + 1), (i - 1) * 0.76, 1.425, 0.45, 0.82, 0.0175, 1) for i in range(3)]
    R = S.Rack(K, 'C0', 'table', x, y - 0.34, 0, 0.95, 2.3); B.stock(K, (x - 1.17, y - 0.30), 0, 0.95, 2.34, [LIPS[1], LIPS[3], LIPS[4]], R, 0.05, (1, 1), (0.18, 0.30)); R.done(); B.stock(K, (x - 1.10, y - 0.24), 0, 0.225, 2.2, [SCENT[0], CARE[5]], None, 0.06, (2, 3), (0.02, 0.08)); B.stock(K, (x + 1.17, y + 0.30), 180, 0.95, 2.34, [CARE[2], HAIR[3], CARE[5]], None, 0.05, (2, 3), (0.04, 0.12)); K.lamp('spot', x, y - 1.3, H - 0.05, lm=2100, k=3600, deg=44, soft=0.7, aim=(x, y, 1.0))
    zs = (0.24, 0.62, 0.97, 1.30, 1.60); a = 0.26
    def tower(A): [A.box('post', u - 0.012, v - 0.012, 0, u + 0.012, v + 0.012, 1.86, black, 0.001, 2, (0, 0)) for u in (-a, a) for v in (-a, a)]; [A.box('board', -a, -a, z - 0.022, a, a, z, black, 0.001) for z in zs]; A.box('head', -a - 0.012, -a - 0.012, 1.86, a + 0.012, a + 0.012, 1.98, red, 0.002); A.box('toe', -a + 0.03, -a + 0.03, 0, a - 0.03, a - 0.03, 0.10, dark, 0, caps=(0, 1))
    P.own(K, 'tower', tower, solid=[[-a - 0.012, -a - 0.012, a + 0.012, a + 0.012, 1.98]])
    for n, tx in enumerate((-2.36, 2.76)):
        K.put('tower', tx, y); k = (HAIR, CARE)[n]; K.lamp('spot', tx + (0.5 if n == 0 else -0.5), y - 1.5, H - 0.05, lm=1300, k=3600, deg=34, soft=0.7, aim=(tx, y, 1.1))
        for h in (0, 90, 270):
            R = S.Rack(K, 'W%d%d' % (n, h // 90), 'shelf', *D.to(tx, y, h, -a - 0.05), h, 1.1, 0.5) if h == 0 else None; [B.stock(K, D.to(tx, y, h, -a, -0.13 if h else -0.24), h, z, 0.28 if h else 0.50, k[:4] + SCENT[1:2], R, 0.05, (1, 1), (0.0, 0.01)) for z in zs]; R and R.done()


def desk(K, T, f, black, white, pale, dark, red, led, steel, wall, **_):      # a striped wall, the name on it, a long desk with four tills; before it two low rows of small things, between which people wait
    R = At(K, 0, DEEP); x1, z1 = 4.4, 3.46; n = 15; [R.face('stripe', -x1, i * z1 / n, x1, (i + 1) * z1 / n, -0.012, black if i % 2 == 0 else white) for i in range(n)]; [R.box('jamb', a, -0.05, 0, b, 0, z1, black, 0.002) for a, b in ((-x1 - 0.06, -x1), (x1, x1 + 0.06))]; R.box('lintel', -x1 - 0.06, -0.05, z1, x1 + 0.06, 0, z1 + 0.10, black, 0.002)
    B.sign(R, 'brand', 0, 2.62, 3.4, 0.62, -0.013, 0, black, 0.05); y0, y1 = 14.30, 15.05; T.box('desk', -3.2, y0, 0.08, 3.2, y1, 0.93, white, 0.004); T.box('desk_toe', -3.14, y0 + 0.05, 0, 3.14, y1 - 0.05, 0.08, dark, 0); T.box('desk_top', -3.24, y0 - 0.03, 0.93, 3.24, y1 + 0.03, 0.965, black, 0.004); T.box('line', -3.2, y0 - 0.006, 0.885, 3.2, y0, 0.900, led, 0); K.block(-3.24, y0 - 0.03, 3.24, y1 + 0.03, 0.965)
    for i in range(4): x = -2.4 + i * 1.6; B.till(K, x, y0 + 0.40, 0.965, 0, 0.75, 0.80); i % 2 == 0 and K.put('bag_paper', x + 0.72, y0 + 0.45, 0.965, h=170, solid=False)
    for a, b in ((-3.6, -1.2), (1.2, 3.6)):      # the low rows: bins with small sizes
        x = (a + b) / 2; T.box('bin', a, 12.75, 0.06, b, 13.17, 0.84, white, 0.003); T.box('toe', a + 0.04, 12.79, 0, b - 0.04, 13.13, 0.06, dark, 0); T.box('rim', a - 0.01, 12.74, 0.84, b + 0.01, 13.18, 0.87, black, 0.002); K.block(a, 12.75, b, 13.17, 0.9)
        for h, y in ((0, 12.75), (180, 13.17)): RR = S.Rack(K, 'M%d%d' % (a > 0, h > 0), 'shelf', *D.to(x, y, h, -0.03), h, 0.9, 1.2, (x, 12.96)); B.stock(K, D.to(x, y, h, 0, -1.18), h, 0.87, 2.36, [(n_, q, c, l + ', travel size', max(8, p // 3)) for n_, q, c, l, p in CARE[1:5] + HAIR[1:3]], RR, 0.06, (1, 2)); RR.done()
        B.sign(At(K, x, 12.7495), 'cat6', 0, 0.45, 1.5, 0.16)
    for s in (-1, 1):      # beside the striped wall: cabinets with perfume, lit from behind
        zs = [0.60, 1.00, 1.36, 1.70, 2.02]; 'prop:bay_scent' in K.kept or B.case(K, 'bay_scent', 1.05, 2.36, zs, black, K.paint('#f6efe2', 0.6), deep=0.30, side=0.03, thick=0.02, base=dict(h=0.60, deep=0.40, mat=black, top=black, doors=2, toe=0.07, dark=dark), led=led, board=K.paint('#26262a', 0.25)); a = (s * 6.45 - 1.05, DEEP); B.run(K, 'bay_scent', a, 0, 2, 1.05, zs, lambda i, j: SCENT, 0.30, 0.40, 'P' if s < 0 else 'Q', inner=0.04); RR = At(K, s * 6.45, DEEP); RR.pic('art%d' % (3 if s < 0 else 5), 0, 2.98, 2.06, 1.16, -0.03); B.line(K, s * 6.45 - 1.0, DEEP - 0.27, s * 6.45 + 1.0, DEEP - 0.27, 2.31, 1700, 3200, aim=(0, 0.25, -0.8)); B.line(K, s * 6.45 - 1.0, DEEP - 0.27, s * 6.45 + 1.0, DEEP - 0.27, 1.33, 700, 3200, aim=(0, 0.25, -0.8)); K.lamp('spot', s * 6.45, DEEP - 1.4, H - 0.1, lm=1500, k=3300, deg=60, soft=0.8, aim=(s * 6.45, DEEP, 2.9))
    P.door(At(K, 8.25, DEEP), -0.45, 0.45, 2.1, wall, f['steel'], f['white']); [K.lamp('spot', x, DEEP - 1.7, H - 0.05, lm=1700, k=3500, deg=50, soft=0.8, aim=(x, DEEP, 2.4)) for x in (-2.6, 0, 2.6)]


def entry(K, T, black, white, pale, dark, red, steel, **_):      # what is new, on a square table beside the way in, the baskets, an easel behind the glass
    for n, (x, y) in ((1, (3.85, 2.35)),):
        def table(A): [A.box('leg', a, b, 0, a + 0.035, b + 0.035, 0.80, black, 0.002) for a in (-0.6, 0.565) for b in (-0.6, 0.565)]; A.box('top', -0.62, -0.62, 0.80, 0.62, 0.62, 0.84, white, 0.003); A.box('tray', -0.58, -0.58, 0.22, 0.58, 0.58, 0.25, black, 0.002); B.step(A, 0.62, 0.62, 0.84, 0.16, black, 0.01)
        P.own(K, 'table_new', table, solid=[[-0.62, -0.62, 0.62, 0.62, 1.0]]); K.put('table_new', x, y); R = S.Rack(K, 'T%d' % n, 'table', x, y - 0.66, 0, 0.84, 1.24, (x, y)); C = (HOT, SEA)[n]
        for h in (0, 90, 180, 270): B.stock(K, D.to(x, y, h, -0.60, -0.56), h, 0.84, 1.12, [(('tube_up', 0.26), ('box_up', 0.26), ('bt_slim', 0.23), ('jar_low', 0.25))[h // 90] + (C, ('Hand cream', 'Gift set', 'Cleansing water', 'Body butter')[h // 90], (14, 45, 26, 39)[h // 90])], R, 0.07, (4, 5), (0, 0.01))
        [K.put('flacon_a' if n else 'candle_big', x + a, y + b, 1.0, h=180, solid=False, tint=C[k]) for k, (a, b) in enumerate(((-0.13, -0.16), (0.14, -0.14)))]; K.put('card_stand', x, y + 0.12, 1.0, h=180, solid=False); R.done(); K.lamp('spot', x, y - 0.3, H - 0.05, lm=2200, k=3600, deg=36, soft=0.7, aim=(x, y, 0.9))
    K.put('basket_shop', 2.55, 1.55, h=90)
    def easel(A): [A.box('leg', a - 0.012, b - 0.012, 0, a + 0.012, b + 0.012, 1.52, black, 0.001, 2, (0, 1)) for a, b in ((-0.31, 0.0), (0.31, 0.0), (0, 0.30))]; A.box('board', -0.35, -0.034, 0.62, 0.35, -0.012, 1.60, black, 0.003)
    P.own(K, 'easel', easel, solid=[[-0.35, -0.04, 0.35, 0.31, 1.6]]); K.put('easel', -3.05, 0.55, h=180); B.sign(At(K, -3.05, 0.55), 'easel', 0, 1.11, 0.64, 0.92, -0.0345)


def lamps(K, white, **_):
    pts = [p for p in B.grid(-7.6, 1.5, 7.6, 16.1, 7, 7) if math.dist(p, (-6.0, 2.65)) > 0.9 and math.dist(p, (-6.0, 5.75)) > 0.9]; B.cans(K, [(x + o, y) for x, y in pts for o in (-0.10, 0.10)], H, 520, 3600, 78, white, True, 2, 0.9, 12, 0.06)
    for x, y in B.grid(-6.6, 2.6, 6.6, 15.0, 4, 4): K.lamp('panel', x, y, H - 0.04, lm=900, k=3700, w=2.2, d=2.2)
    [P.sprinkler(K, P.fixtures(K), x, y, H) for x, y in ((-4.6, 6.0), (4.6, 6.0), (0, 13.2))]; P.camera(K, P.fixtures(K), 1.6, 2.6, H); P.exit_sign(At(K, 8.25, DEEP), P.fixtures(K), 0, 2.34)


def ways(K):
    W_ = S.way(K); a, b = (0.2, 0.0), (0.2, 2.5); W_(a, b); m = (0.0, 13.55)
    for s, x in ((-1, -1.56), (1, 1.96)):
        W_(b, (x, 3.2), (x, 5.2), (s * 1.62, 6.4), (s * 1.62, 8.4), (s * 1.62, 10.6), (s * 0.9, 12.0), (0, 12.2)); W_((s * 1.62, 6.4), (0, 6.2), (-s * 1.62, 6.4)); W_((s * 1.62, 10.6), (0, 10.4))      # (past the towers, along the gondolas in the middle)
    W_((0, 12.2), m)
    W_(b, (-1.0, 1.55), (-2.6, 1.6), (-4.15, 1.5), (-4.17, 4.2), (-4.35, 7.1), (-4.75, 8.75), (-4.75, 11.75), (-4.70, 13.6), (-2.4, 13.72), m); W_((-4.15, 1.5), (-6.0, 1.15), (-7.9, 1.3), (-7.9, 4.2), (-7.85, 7.1), (-7.75, 8.75), (-7.75, 11.75), (-7.6, 13.8), (-4.70, 13.6)); W_((-7.9, 4.2), (-6.0, 4.2), (-4.17, 4.2)); W_((-7.85, 7.1), (-6.0, 7.14), (-4.35, 7.1), (-2.4, 6.6), (-1.62, 6.4))      # (round the studio)
    W_(b, (2.4, 3.6), (4.75, 3.7), (4.78, 5.45), (4.80, 8.85), (4.75, 10.8), (4.70, 13.6), (2.4, 13.72), m); W_((4.75, 3.7), (5.0, 1.75), (7.6, 1.95), (7.75, 5.45), (7.75, 8.85), (7.75, 12.6), (7.4, 14.9), (4.70, 13.6)); W_((7.75, 5.45), (4.78, 5.45)); W_((7.75, 8.85), (4.80, 8.85))
    K.mark('way', 0, 0, pts=[[-2.4, 15.85], [2.4, 15.85], [4.4, 15.2], [4.7, 13.6]], staff=1); K.mark('way', 0, 0, pts=[[4.4, 15.2], [8.2, 16.6]], staff=1)
    for x, y, h in ((0.2, 3.2, 0), (-7.75, 10.2, 270), (7.7, 7.8, 90), (-1.6, 8.0, 90), (4.8, 6.3, 270)): K.mark('idle', x, y, 0, h, role='browse')
    K.mark('stand', -5.45, 3.95, 0, 200, role='clerk', at_seat='M01b'); K.mark('stand', -6.55, 7.05, 0, 160, role='clerk', at_seat='M10b')
    for x, y, h in ((5.0, 12.6, 200), (7.4, 3.2, 230)): K.mark('stand', x, y, 0, h, role='clerk')
    K.mark('staff', 0, 0, 0, 0, top='#17171a', legs='#17171a')
