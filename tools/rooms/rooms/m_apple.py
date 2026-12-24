# The store for phones and computers at the corner of the upper floor, after photographs of it from inside and from across the hall: glass from the floor to the ceiling in front, on the left and at the slanted corners; the way in is in the middle, under a wide skylight. A floor of middle gray stone, a pale ceiling of boards side by side
# with dark slots between them, in which two boards at a time shine for the length of a man; long tables of pale maple in lanes that lead away from the door, things on them two by two as if drawn with a ruler, under each a black coiled cable. The two walls are of dull steel, a hand thick: shelves with cartons are let into them, and on the right large bright pictures.
# At the back a counter as long as a bus with stools before it, over it three blue screens. The square pillars of the house stand in steel.
import math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent)); import dining as D, parts as P, phones, stores as S
from dining import to

DEEP = 24.0; Q = S.store('apple', DEEP, main=3, door=(-1.2, 1.2)); O = Q['P']; X0, X1, Y1 = O[7][0], O[5][0], O[5][1]; H = 4.0      # X0: the glass on the left, X1: the wall on the right, which begins at Y1
ROOM = dict(w=Q['w'], d=DEEP, h=H, seed=41, front=Q['front'], panes=[], outline=O)
LOOKS = [dict(id='steel', suits=['tech'], art1='ad_phone', art2='ad_laptop', art5='ad_next', letters=0, nameInk='#f4f4f4')]
T = 0.36      # how far the steel stands before the wall
TX, TY, TW, TD, TH = (-14.6, -10.65, -6.4, -2.13, 2.13, 6.4, 10.65, 14.9), (4.9, 9.9, 14.9), 1.42, 3.66, 0.915
COLS = [(-14.75, 12.4), (-6.4, 12.4), (6.4, 12.4), (14.9, 12.4)]; FX = (-12.8, -4.27, 4.27, 12.8)      # the pillars of the house; where the bright fields lie
SKY = (-4.25, 4.8, 4.25, 10.8); PITCH = 1.2      # the skylight; how wide a board of the ceiling is


def build(K):
    m = dict(steel=K.paint('#aeaaa1', 0.42, 0.25, name='steel_dull'), line=K.paint('#64625d', 0.6), white=K.paint('#eeeeec', 0.55, name='white'), black=K.paint('#17181a', 0.6), floor=K.mat('tile_gray', tint='#b4b1aa', size=1.62, rough=1.0), oak=K.mat('wood_oak', tint='#edcfa2', rough=0.95), edge=K.paint('#d9dbdc', 0.35, 0.5), lit=K.glow('#fff7e8', 2.2), led=K.glow('#fff8ec', 3.0), dark=K.paint('#3a3a3b', 0.55, name='niche'), shelf=K.paint('#d9dadb', 0.38, coat=0.2))
    D.sheet(K, 'floor', O, [], lambda u, v: (u, v, 0.0), m['floor'], (0, 0, 1)); D.sheet(K, 'over', O, [[[SKY[0], SKY[1]], [SKY[2], SKY[1]], [SKY[2], SKY[3]], [SKY[0], SKY[3]]]], lambda u, v: (u, v, H + 0.16), m['black'], (0, 0, -1)); ceiling(K, m); walls(K, m); tables(K, m); counter(K, m)
    for x, y in COLS: K.box('column', x - 0.26, y - 0.26, 0, x + 0.26, y + 0.26, H, m['steel'], 0.004); K.block(x - 0.26, y - 0.26, x + 0.26, y + 0.26, H); [K.box('joint', x - 0.2605, y - 0.2605, z - 0.0015, x + 0.2605, y + 0.2605, z + 0.0015, m['line']) for z in (1.3, 2.6)]
    marks(K); S.knit(K); P.tidy(K)
    K.cam('a', (0.0, -4.6, 1.62), (0.6, 12.0, 1.75), 24); K.cam('b', (-1.4, 1.0, 1.62), (13.5, 17.5, 1.6), 20); K.cam('c', (0.0, 11.9, 1.6), (0.0, 24.0, 1.5), 22); K.cam('d', (4.3, 2.6, 1.52), (6.6, 5.2, 0.95), 26); K.cam('e', (8.6, 18.4, 1.62), (19.7, 14.0, 1.6), 22); K.cam('f', (12.6, 18.6, 1.62), (-8.0, 4.0, 1.4), 20)


def cut(R, ax, lo, hi):      # the part of an outline between two lines across it
    for k, s in ((lo, 1), (hi, -1)):
        N = []
        for i in range(len(R)):
            a, b = R[i], R[(i + 1) % len(R)]; p, q = (a[ax] - k) * s, (b[ax] - k) * s
            if p >= 0: N.append(a)
            if p * q < 0: t = p / (p - q); N.append([a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t])
        R = N
        if len(R) < 3: return []
    return R


def ceiling(K, m):
    g = 0.035; n = round(DEEP / PITCH); sx0, sy0, sx1, sy1 = SKY
    for i in range(n):      # the boards, with the skylight cut out of them
        y0, y1 = i * PITCH + (g if i else 0), (i + 1) * PITCH - (g if i < n - 1 else 0); R = cut(O, 1, y0, y1)
        for q in ([cut(R, 0, -99, sx0), cut(R, 0, sx1, 99)] if sy0 - 0.1 < y0 and y1 < sy1 + 0.1 else [R]):
            if len(q) > 2: D.sheet(K, 'board', q, [], lambda u, v: (u, v, H), m['white'], (0, 0, -1))
    def field(K):      # two boards that shine, the slot between them
        for s in (-1, 1): a, b = sorted((s * (g + 0.012), s * (PITCH - g - 0.012))); K.box('pane', -1.22, a, -0.004, 1.22, b, 0.012, m['lit']); [K.box('frame', *q, m['edge']) for q in ((-1.232, a, -0.005, -1.22, b, 0.01), (1.22, a, -0.005, 1.232, b, 0.01))]
    K.own('ap_field', field)
    for y in (3.6, 8.4, 13.2, 18.0, 22.8):
        for x in FX:
            if abs(x) > 5 or not sy0 - 0.6 < y < sy1 + 0.6: K.put('ap_field', x, y, H, solid=False); K.lamp('panel', x, y, H - 0.02, lm=12600, k=3850, w=2.4, d=2.2)
    K.own('ap_spot', lambda K: K.turn('eye', [[0.001, -0.004], [0.026, -0.004], [0.030, 0.002], [0.030, 0.05]], 0, 0, 0, K.glow('#fff6e6', 7), 12))
    for i in (2, 4, 9, 10, 12, 14, 16, 18):      # small lamps in the slots
        for x in (-12.6, -8.5, -4.27, 0.0, 4.27, 8.5, 12.7):
            if not (abs(x) < sx1 + 0.3 and sy0 - 0.2 < i * PITCH < sy1 + 0.2): K.put('ap_spot', x, i * PITCH, H, solid=False); K.lamp('spot', x, i * PITCH, H - 0.01, lm=1200, k=3700, deg=52, soft=0.8, r=0.03, aim=(x, i * PITCH + 0.01, 0))
    z = H + 1.25; [K.add('well', [(*a, H), (*b, H), (*b, z), (*a, z)], [(0, 1, 2, 3)], m['white']) for a, b in (((sx1, sy0), (sx0, sy0)), ((sx0, sy1), (sx1, sy1)), ((sx0, sy0), (sx0, sy1)), ((sx1, sy1), (sx1, sy0)))]; K.add('sky', [(sx0, sy0, z), (sx1, sy0, z), (sx1, sy1, z), (sx0, sy1, z)], [(3, 2, 1, 0)], K.glow('#eef2f6', 2.8))
    for i in range(1, 6): x = sx0 + (sx1 - sx0) * i / 6; K.box('bar', x - 0.03, sy0, z - 0.09, x + 0.03, sy1, z - 0.002, m['white'])
    for i in range(1, 4): y = sy0 + (sy1 - sy0) * i / 4; K.box('bar', sx0, y - 0.03, z - 0.09, sx1, y + 0.03, z - 0.002, m['white'])
    K.lamp('panel', 0.0, (sy0 + sy1) / 2, z - 0.11, lm=52000, k=4200, w=sx1 - sx0 - 0.1, d=sy1 - sy0 - 0.1)


ZS = (0.44, 0.84, 1.24, 1.64, 2.04)
def niche(K, m):      # shelves let into the steel, 1.4 wide: a dark back, five boards with a line of light under each
    a = 0.70; [K.box('jamb', x0, -T, 0.42, x0 + 0.012, 0, 2.42, m['edge']) for x0 in (-a, a - 0.012)]; K.box('back', -a + 0.012, -0.03, 0.42, a - 0.012, -0.02, 2.42, m['dark']); K.box('head', -a, -T, 2.408, a, 0, 2.42, m['edge']); K.box('led', -a + 0.03, -T + 0.03, 2.403, a - 0.03, -T + 0.045, 2.4075, m['led'])
    for i, z in enumerate(ZS): K.box('shelf', -a + 0.012, -T + 0.012, z - 0.018, a - 0.012, -0.03, z, m['shelf'], 0.0015, 1); i and K.box('led', -a + 0.03, -T + 0.035, z - 0.0225, a - 0.03, -T + 0.050, z - 0.0185, m['led'])


def walls(K, m):      # the steel: a sheet a hand before the wall with openings for shelves and pictures, and its joints
    K.own('ap_niche', lambda K: niche(K, m))
    def side(a, b, bays, pics, id):      # a, b: the wall from left to right as one looks at it; bays: where rows of shelves begin and how many; pics: (where, how wide, from, to what height, which picture)
        L = math.hypot(b[0] - a[0], b[1] - a[1]); d = ((b[0] - a[0]) / L, (b[1] - a[1]) / L); n = (d[1], -d[0]); h = (math.degrees(math.atan2(-n[0], -n[1]))) % 360; q = h % 180 == 0; at = lambda u, v, o=0.0: (a[0] + d[0] * u + n[0] * (T + o), a[1] + d[1] * u + n[1] * (T + o), v)
        holes = [[[u, 0.42], [u + 1.4 * k, 0.42], [u + 1.4 * k, 2.42], [u, 2.42]] for u, k in bays]; D.sheet(K, 'steel', [[0, 0], [L, 0], [L, H], [0, H]], holes, at, m['steel'], (n[0], n[1], 0)); K.wall([at(0, 0)[:2], at(L, 0)[:2]], z1=H); V, F = [], []
        def line(p, q, r, s): i = len(V); V.extend((at(p, q, 0.0006), at(r, q, 0.0006), at(r, s, 0.0006), at(p, s, 0.0006))); F.append((i, i + 1, i + 2, i + 3))
        for v in (0.42, 2.42, 3.21): line(0, v - 0.0015, L, v + 0.0015)
        u = bays[0][0] % 2.8 if bays else 1.4
        while u < L - 0.1: u > 0.1 and [line(u - 0.0015, v0, u + 0.0015, v1) for v0, v1 in ((0.004, 0.42), (2.42, 3.21), (3.21, H))]; u += 2.8
        K.add('joints', V, F, m['line'])
        for u, k in bays:
            for i in range(k):
                x, y = a[0] + d[0] * (u + 1.4 * (i + 0.5)), a[1] + d[1] * (u + 1.4 * (i + 0.5)); K.put('ap_niche', x, y, h=(h + 180) % 360, solid=False); R = S.Rack(K, '%s%d' % (id, round(u * 10) + i), 'shelf', *to(x, y, h, -T - 0.03), h, 1.2, 1.3)
                for j, z in enumerate(ZS): c = (i * 3 + j * 5 + round(u)) % 8; S.fill(K, to(x, y, h, -T + 0.10, -0.62), h, z, 1.24, [('eb_cartons_' + 'abcdefgh'[c], 0.61), ('eb_cartons_' + 'abcdefgh'[(c + j % 2) % 8], 0.61)], every=0.985)
                R.put('eb_buds', *to(x, y, h, -T + 0.055, 0.40), 1.24, (h + 180) % 360, 'Earbuds in their case', 129); R.put('eb_watch_a', *to(x, y, h, -T + 0.055, -0.36), 1.24, (h + 180) % 360, 'Watch band, sport', 49, tint=('#e4572e', '#33404f', '#8fb996')[i % 3]); R.done(); K.lamp('panel', *to(x, y, h, -T - 0.02), 2.36, lm=950, k=3850, w=1.2 if q else 0.04, d=0.04 if q else 1.2, aim=(x, y, 0.9))
        for u, w, v0, v1, art in pics:      # a flat box, its front bright all over
            e = 0.012; p, r = at(u - e, 0, 0.0), at(u + w + e, 0, 0.022); K.box('picture_box', min(p[0], r[0]), min(p[1], r[1]), v0 - e, max(p[0], r[0]), max(p[1], r[1]), v1 + e, m['black'] if v0 > 1.5 else m['edge'], 0.002, 1); K.add('picture', [at(u, v0, 0.023), at(u + w, v0, 0.023), at(u + w, v1, 0.023), at(u, v1, 0.023)], [(0, 1, 2, 3)], K.slot(art, w, round(v1 - v0, 2), 0.3, 1.25))
            K.lamp('panel', *at(u + w / 2, (v0 + v1) / 2, 0.08), lm=260 * w, k=5000, w=w * 0.9 if q else v1 - v0 - 0.1, d=v1 - v0 - 0.1 if q else w * 0.9, aim=at(u + w / 2, 1.2, 2.4))
    side((X1, DEEP - T), (X1, Y1), [(1.94, 4)], [(7.94, 2.8, 0.95, 2.51, 'art1'), (11.14, 2.8, 0.95, 2.51, 'art2')], 'R'); mid = -X0; side((X0, DEEP), (X1 - T, DEEP), [(1.2, 5), (mid + 8.6, 6)], [(mid + x - 0.80, 1.60, 1.95, 2.85, 'art5') for x in (-5.2, 0.0, 5.2)], 'B')
    K.box('return', O[4][0], Y1, 0, X1, Y1 + 0.02, H, m['steel']); K.wall([(O[4][0], Y1), (X1, Y1)])


def tables(K, m):      # long pale tables, their long side into the room, whoever uses them stands left or right
    S.parsons(K, 'ap_table', TW, TD, TH, m['oak'], 0.066, 0.125); k = 0
    K.own('ap_coil', lambda K: K.pipe('coil', [(0.026 * math.cos(i / 7 * 2 * math.pi), 0.026 * math.sin(i / 7 * 2 * math.pi), 0.015 + 0.84 * i / 98) for i in range(99)], 0.0065, m['black'], 4, res=1))
    KIND = [(6, -0.40, 0.13, ['eb_phone_a', 'eb_phone_b', 'eb_phone_c'], 'Phone, 6.3 inch'), (4, -0.40, 0.24, ['eb_laptop_a', 'eb_laptop_b', 'eb_laptop_c'], 'Laptop, 13 inch'), (4, -0.42, 0.22, ['eb_tablet_a', 'eb_tablet_b', 'eb_tablet_c'], 'Tablet, 11 inch'), (3, -0.22, 0.36, ['eb_desktop_a', 'eb_desktop_b'], 'Computer, 24 inch'), (7, -0.40, 0.10, ['eb_watch_a', 'eb_watch_b', 'eb_watch_c', 'eb_watch_d'], 'Watch, 42 mm'), (5, -0.40, 0.17, ['headphones_stand', 'eb_buds', 'speaker_home'], 'Sound')]      # how many on each side, how far from the middle, where its card stands, which
    PLAN = [[1, 2, 0, 0, 0, 2, 1, 4], [3, 1, 2, 0, 4, 0, 5, 1], [2, 3, 1, 2, 0, 1, 3, 5]]; BAND = ('#f2f0ea', '#33404f', '#e4572e', '#8fb996', '#d9b7ae', '#2a2c31'); SOUND = dict(headphones_stand='Headphones', eb_buds='Earbuds', speaker_home='Speaker')
    for j, y in enumerate(TY):
        for i, x in enumerate(TX):
            K.put('ap_table', x, y); K.put('ap_coil', x + 0.50 * (1 if (i + j) % 2 else -1), y - TD / 2 + 0.30, solid=False); n, e, c, L, label = KIND[PLAN[j][i]]; step = (TD - 0.44) / n
            for h in (90, 270):      # laid out alike on both long sides
                R = S.Rack(K, 'T%d%s' % (k, 'a' if h == 90 else 'b'), 'table', *to(x, y, h, -TW / 2 - 0.05), h, TH, 3.0, mid=to(x, y, h, -0.35))
                for q in range(n):
                    dy = (q - (n - 1) / 2) * step; a = L[(q + k + h // 90) % len(L)]; R.put(a, *to(x, y + dy, h, e), TH, (h + 180) % 360 + K.rnd.uniform(-1.4, 1.4), SOUND.get(a, label), phones.PRICE[a], tint=BAND[(q + k) % 6] if 'watch' in a else None); K.put('eb_tag', *to(x, y + dy, h, min(e, -0.40) - 0.10, c), TH, h=(h + 180) % 360, solid=False)
                R.done()
            k += 1


def counter(K, m):      # where people are helped: fifteen meters of pale wood, stools before it, those who help behind it
    x0, x1, y0, y1, z = -7.7, 7.7, 20.5, 21.25, 0.94; n = 7; w = (x1 - x0) / n; K.block(x0, y0, x1, y1, z)
    for i in range(n): a = x0 + i * w; D.plank(K, 'bar_top', a + 0.001, y0, z - 0.066, a + w - 0.001, y1, z, m['oak'], 0.004, 2, axis=0); D.plank(K, 'bar_front', a + 0.001, y0 + 0.24, 0.07, a + w - 0.001, y0 + 0.27, z - 0.066, m['oak'], 0.002, 1, axis=0)
    K.box('bar_toe', x0 + 0.04, y0 + 0.29, 0, x1 - 0.04, y1 - 0.06, 0.07, m['black']); [D.plank(K, 'bar_end', a, y0 + 0.24, 0, a + 0.05, y1, z - 0.066, m['oak'], 0.003, axis=2) for a in (x0, x1 - 0.05)]; st = K.mat('steel_brushed')
    def stool(K): K.turn('seat', [[0.001, 0.628], [0.165, 0.628], [0.172, 0.634], [0.172, 0.664], [0.166, 0.671], [0.001, 0.668]], 0, 0, 0, m['oak'], 24); [K.pipe('leg', [(0.115 * math.cos(a), 0.115 * math.sin(a), 0.63), (0.185 * math.cos(a), 0.185 * math.sin(a), 0.0)], 0.0095, st, 8, res=1) for a in [math.pi / 4 + i * math.pi / 2 for i in range(4)]]; K.pipe('ring', [(0.163 * math.cos(a), 0.163 * math.sin(a), 0.20) for a in [i / 16 * 2 * math.pi for i in range(16)]], 0.0065, st, 6, cyclic=True, res=1)
    K.own('stool_ap', stool, solid=[[-0.19, -0.19, 0.19, 0.19, 0.67]], seat=dict(x=0, y=0, z=0.67, h=180)); K.mark('table', 0.0, (y0 + y1) / 2, z, 0, id='BAR', w=x1 - x0, d=y1 - y0)
    for i in range(13):
        if i in (8, 9): continue      # (there one pays)
        x = -6.9 + i * 1.15; out = (0.02, 0.16, 0.06, 0.0)[(i * 3) % 4]; K.put('stool_ap', x, y0 - 0.16 - out, h=K.rnd.uniform(-40, 40)); K.mark('seat', x, y0 - 0.16 - out, 0.67, 0, sort='stool', table='BAR', at=[round(x, 3), round(y0 - 0.80, 3)], plate=[round(x, 3), round(y0 + 0.24, 3)])
        if i % 3 != 1: K.put(('eb_laptop_a', 'phone', 'eb_laptop_c', 'eb_tablet_c')[i % 4], x + K.rnd.uniform(-0.1, 0.1), y0 + 0.30, z, h=(0 if i % 4 else 180) + K.rnd.uniform(-14, 14), solid=False)
    for x in (-5.2, 0.0, 5.2): K.mark('stand', x, y1 + 0.45, 0, 180, role='clerk', counter=z)
    K.put('till', 2.9, y0 + 0.46, z, h=0, solid=False); K.mark('order', 2.88, y0 - 0.55, z, 0, at=[2.88, round(y0 + 0.14, 3)])


def marks(K):
    K.mark('staff', 0, 0, 0, 0, top='#2a5fae', legs='#2c3444'); W = S.way(K); X = (-12.62, -8.52, -4.27, 0.0, 4.27, 8.52, 12.77); Y = (1.9, 7.4, 12.4, 18.2)
    W((0, 0), *[(0, y) for y in Y]); [W(*[(x, y) for y in (Y if abs(x) < 12 else Y[1:])]) for x in X if x]; [W(*[(x, y) for x in X if not (y == 1.9 and abs(x) > 12)]) for y in Y]
    W((12.77, 7.4), (16.9, 7.6), (17.9, 11.0), (17.9, 16.6), (17.2, 19.6), (12.0, 22.4)); W((-12.62, 18.2), (-12.62, 22.3), (-9.0, 22.4)); W((-7.0, 22.4), (0.0, 22.4), (7.0, 22.4), staff=1); W((12.77, 18.2), (17.2, 19.6))
    for x, y, h in ((-3.2, 4.2, 90), (-1.05, 5.6, 270), (3.25, 4.0, 270), (5.3, 5.8, 90), (7.5, 4.6, 270), (-5.3, 9.2, 270), (1.05, 10.6, 90), (-7.5, 10.4, 90), (9.55, 9.6, 90), (11.8, 10.6, 270), (-1.05, 14.2, 270), (5.3, 15.4, 90), (7.5, 14.4, 270), (-9.55, 14.8, 270), (-11.75, 9.0, 90), (13.8, 14.6, 90), (17.9, 17.4, 90), (-12.4, 22.6, 0), (12.6, 22.6, 0)): K.mark('idle', x, y, 0, h, role='browse')
    for x, y, h in ((1.3, 2.3, 180), (-4.3, 7.4, 190), (4.3, 12.3, 160), (-8.5, 12.4, 150), (8.5, 17.9, 200), (0.4, 17.6, 180)): K.mark('stand', x, y, 0, h, role='clerk')
