# Bath & Body Works, Bellevue Square, level 1: behind a white portal lined with oak a floor of pale oak planks, white walls of lit shelves full of bottles sorted by scent and color, gingham in blue glazed tiles on the piers and over the shelves,
# oak surrounds with white letters, low chests of oak and white with stepped tops in the middle, a tiled island with a basin to wash one's hands, white lamp tracks, and at the back the desk before a large glowing picture.
import math
import parts as P, stores as S, beauty as B, dining as D
from parts import At
Q = S.store('bath_body_works', 18.6); W, DEEP, H = Q['w'] / 2, 18.6, 4.1
ROOM = dict(w=Q['w'], d=DEEP, h=H, front=dict(Q['front'], door=[-3.4, 2.4], filled=1), panes=[], seed=31)
WORD = dict(face='inter', ink='#ffffff', space=0.05)
LOOKS = [dict(id='bathbody', cap='#f6f4ef', trim='#cfa765', label='#fbfaf6', word1=dict(WORD, text='BODY CARE'), word2=dict(WORD, text='CANDLES'), word3=dict(WORD, text='HAND SOAP'), word4=dict(WORD, text='FINE FRAGRANCE'), ging1=dict(art='gingham', n=9), ging2=dict(art='gingham', n=5), ging3=dict(art='gingham', n=3), art1='bloom', art2='petals', art3='drops', glow1='bloom',
    deal=dict(text='MIX & MATCH\nbuy 3\nget 1 free', face='inter', ink='#ffffff', back='#1f9fb4', rows=[0.6, 1.2, 1]))]
SCENT = [['#e8596f', '#f38a9a', '#f9c3cb', '#c9304f'], ['#f2a23c', '#f7c86b', '#e8743a', '#fbe3b0'], ['#7a5bb0', '#a98ad0', '#cdb9e8', '#5a3d8f'], ['#2f7fc0', '#6fb2dd', '#b9dcef', '#1d4f8f'], ['#4f9a55', '#8cc28a', '#cfe5c4', '#2f6b45'], ['#f7f1e3', '#e6d3ae', '#cfa77a', '#fbf8f0'], ['#e06a9a', '#f4b0cb', '#8f2f63', '#fbdde8'], ['#c0392b', '#8f2321', '#e8a28f', '#5a1f1f']]

HILL = ['#d5382f', '#ea7352', '#f6c4b2', '#fbf2ea', '#e45f7c']      # what is new this month, piled up behind the door: red, pink, white


def body(c): return [('bt_pump', 0.25, c, 'Body lotion', 18), ('bt_slim', 0.23, c, 'Shower gel', 15), ('bt_mist', 0.23, c, 'Body mist', 19), ('tube_up', 0.26, c, 'Body cream', 17), ('bt_slim', 0.23, c, 'Shower gel', 15)]
def wash(c): return [('soap_foam', 0.30, c, 'Foaming hand soap', 8), ('soap_foam', 0.30, c, 'Foaming hand soap', 8), ('tube_up', 0.26, c, 'Hand cream', 9)]
def wax(c): return [('candle_big', 0.33, c, 'Candle, three wicks', 27), ('candle_big', 0.33, c, 'Candle, three wicks', 27), ('box_low', 0.27, c, 'Refill for the wall plug', 8)]


def build(K):
    m = dict(K=K, T=At(K), f=P.fixtures(K), floor=K.mat('wood_floor', tint='#efb272', rough=0.9), wall=K.paint('#f1ede5', 0.8), white=K.paint('#f7f5f0', 0.35), oak=K.mat('wood_oak', tint='#c79a66'), brown=K.mat('wood_oak', tint='#5a4030'), led=K.glow('#fff5e6', 5.0), dark=K.paint('#4a4038', 0.8), steel=K.paint('#bfc2c4', 0.28, 1.0), navy=K.paint('#26355c', 0.4), back=K.paint('#fbf9f4', 0.5))
    for part in (shell, walls, chests, basin, desk, overhead): part(**m)
    ways(K); B.brighter(K, 1.2, 90, 3050); P.wear(K, 0.10); P.tidy(K)
    K.cam('a', (-0.8, 0.5, 1.62), (0.4, 9.0, 1.25), 19); K.cam('b', (2.0, 3.0, 1.62), (-3.4, 11.0, 1.3), 20); K.cam('c', (-2.6, 14.4, 1.62), (2.0, 4.0, 1.3), 19); K.cam('d', (-1.3, 8.2, 1.6), (4.5, 8.8, 1.4), 22); K.cam('e', (1.7, 7.2, 1.58), (0.0, 9.6, 0.95), 26); K.cam('f', (0.3, 12.2, 1.6), (0.2, 18.6, 1.5), 21); K.cam('w', (-1.4, -4.0, 1.62), (0.6, 6.0, 1.4), 24)


def shell(K, T, floor, wall, white, oak, brown, **_):
    B.hall(K, Q['P'], floor, wall, K.paint('#f6f4ee', 0.9), white, 0.12, closed=Q['closed'], H=H)
    for a0, b0, a1, b1 in ((2.95, 0.55, W, 1.95), (W - 0.95, 8.55, W, 9.35), (-W, 8.05, -W + 0.80, 8.85)):      # piers in gingham tiles; the first stands just inside
        w, d = a1 - a0, b1 - b0; K.block(a0, b0, a1, b1, H); key = 'ging1'
        for A, l in ((At(K, a0, b0), w), (At(K, a0, b1, 270), d), (At(K, a1, b0, 90), d), (At(K, a1, b1, 0), w)): A.quad('slot_' + key, [(0, 0, 0), (l, 0, 0), (l, 0, H), (0, 0, H)], K.slot(key, H, H, 0.25), uv=[(0, 0), (l / H, 0), (l / H, 1), (0, 1)])


ZS = (0.70, 1.08, 1.42, 1.74); BW = 1.20; TOP = 2.42


def walls(K, T, white, oak, back, led, dark, steel, wall, **_):
    B.case(K, 'bay_white', BW, TOP, list(ZS), white, back, deep=0.32, side=0.03, thick=0.03, base=dict(h=0.70, deep=0.46, mat=white, top=white, doors=2, rows=2, toe=0.08, dark=dark, pull=steel), led=led)
    runs = ((1, (W, 8.45), 90, 5, 'word1', lambda i, j: body(SCENT[(i * 2 + j // 2) % 8])), (1, (W, 14.65), 90, 4, 'word3', lambda i, j: wash(SCENT[(i * 3 + j) % 8])), (-1, (-W, 1.65), 270, 5, 'word4', lambda i, j: body(SCENT[(i * 3 + j // 2 + 2) % 8])), (-1, (-W, 9.05), 270, 5, 'word2', lambda i, j: wax(SCENT[(i * 2 + j) % 8])))
    for n, (s, a, h, k, word, menu) in enumerate(runs):
        B.run(K, 'bay_white', a, h, k, BW, ZS, menu, 0.32, 0.46, 'ABCD'[n], inner=0.045); A = At(K, a[0], a[1], (h + 180) % 360); L = k * BW      # (A runs along the bays from their left end)
        for i in range(k): A.pic('art%d' % ((i + n) % 3 + 1), (i + 0.5) * BW, 2.225, BW - 0.10, 0.30, -0.030)
        for z, lm in ((2.38, 2100), (1.70, 800), (1.38, 700), (1.04, 600)): p, q = A.p(0, -0.27), A.p(L, -0.27); B.line(K, p.x, p.y, q.x, q.y, z, lm * L / 6, 3050, aim=(s * 0.26, 0, -0.7))
        m0 = (k // 2) * BW; A.box('surround', m0 - 0.16, -0.50, 0, m0, 0, 3.05, oak, 0.003, 2); A.box('surround', m0 + BW, -0.50, 0, m0 + BW + 0.16, 0, 3.05, oak, 0.003, 2); A.box('surround', m0 - 0.16, -0.50, TOP + 0.004, m0 + BW + 0.16, 0, 3.05, oak, 0.003, 0); B.sign(A, word, m0 + BW / 2, 2.76, 1.30, 0.20, -0.505); v = A.p(m0 + BW / 2, -1.1); K.lamp('spot', v.x, v.y, H - 0.1, lm=900, k=2950, deg=40, soft=0.7, aim=tuple(A.p(m0 + BW / 2, -0.4, 2.4)))
        for a0, a1 in ((0, m0 - 0.16), (m0 + BW + 0.16, L)):      # gingham over the shelves
            A.box('ledge', a0, -0.32, TOP, a1, 0, TOP + 0.03, white, 0.002, 0); A.quad('slot_ging2', [(a0, -0.03, TOP + 0.03), (a1, -0.03, TOP + 0.03), (a1, -0.03, H), (a0, -0.03, H)], K.slot('ging2', H - TOP - 0.03, H - TOP - 0.03, 0.25), uv=[(0, 0), ((a1 - a0) / (H - TOP - 0.03), 0), ((a1 - a0) / (H - TOP - 0.03), 1), (0, 1)])


CHESTS = [(-0.35, 3.25, 0), (-2.1, 5.9, 1), (1.45, 5.9, 2), (-2.1, 12.3, 3), (1.55, 12.3, 4)]


def chests(K, T, white, oak, dark, led, **_):      # a low chest of oak before a higher one, white tops, goods in steps, a picture that stands up in the middle
    def chest(front, h, w, d):
        def f(A):
            A.box('toe', -w / 2 + 0.04, -d / 2 + 0.05, 0, w / 2 - 0.04, d / 2 - 0.05, 0.07, dark, 0, caps=(0, 0)); A.box('body', -w / 2, -d / 2 + 0.018, 0.07, w / 2, d / 2 - 0.018, h - 0.03, front, 0.002, 2, caps=(1, 0)); A.box('top', -w / 2 - 0.012, -d / 2 - 0.012, h - 0.03, w / 2 + 0.012, d / 2 + 0.012, h, white, 0.003, 0)
            for s in (180, 0):
                C = A.at(0, 0, s)
                for i in range(2):
                    for j in range(2): x0, x1, z0, z1 = -w / 2 + i * w / 2 + 0.002, -w / 2 + (i + 1) * w / 2 - 0.002, 0.07 + j * (h - 0.10) / 2 + 0.002, 0.07 + (j + 1) * (h - 0.10) / 2 - 0.002; C.box('drawer', x0, -d / 2, z0, x1, -d / 2 + 0.018, z1, front, 0.002, 0)
        return f
    P.own(K, 'chest_oak', chest(oak, 0.55, 1.62, 0.56), solid=[[-0.82, -0.29, 0.82, 0.29, 0.55]]); P.own(K, 'chest_high', chest(oak, 0.86, 1.62, 0.62), solid=[[-0.82, -0.32, 0.82, 0.32, 0.86]]); P.own(K, 'cube_white', chest(white, 0.90, 1.05, 0.62), solid=[[-0.54, -0.32, 0.54, 0.32, 0.9]])
    def riser(A): B.step(A, 1.30, 0.34, 0, 0.13, white, 0.005); B.step(A, 0.90, 0.16, 0.13, 0.12, white, 0.005)
    P.own(K, 'riser_white', riser)
    def load(x, y, h, z, w, back, menu, R): B.stock(K, D.to(x, y, h, -back, -w / 2), h, z, w, menu, R, 0.0, (2, 4), (0.0, 0.02))
    for x, y, n in CHESTS:
        c = SCENT[(n * 3) % 8]; M = (wash, wax, body, wax, wash)[n](c + SCENT[(n * 3 + 1) % 8][:2])
        if n == 0:      # the one by the way in: two low chests before two high ones, on both long sides
            for s in (-1, 1): K.put('chest_high', x + s * 0.83, y, h=180); K.put('chest_oak', x + s * 0.83, y - 0.60, h=180); K.put('riser_white', x + s * 0.83, y + 0.02, 0.86, h=180, s=1.0, solid=False)
            A = At(K, x, y + 0.03, 180, 0.86); A.box('board', -0.95, -0.012, 0.0, 0.95, 0.012, 0.98, white, 0.004); [A.at(0, s * 0.0155 * -1, 180 if s > 0 else 0).pic('art1', 0, 0.50, 1.86, 0.92, 0) for s in (1, -1)]; R = S.Rack(K, 'T0', 'table', x, y - 0.93, 0, 0.8, 2.6, (x, y - 0.4)); RR = S.Rack(K, 'T1', 'table', x, y + 0.36, 180, 0.9, 2.6, (x, y))
            for s in (-1, 1): load(x + s * 0.83, y - 0.60, 0, 0.55, 1.5, 0.14, body(HILL) + wax(HILL)[:1], R); load(x + s * 0.83, y, 0, 0.86, 1.5, 0.24, wash(HILL) + wax(HILL), R); load(x + s * 0.83, y + 0.02, 0, 0.99, 1.24, 0.10, wax(HILL[:3]), R); load(x + s * 0.83, y, 180, 0.86, 1.5, 0.24, body(HILL), RR); load(x + s * 0.83, y + 0.02, 180, 0.99, 1.24, 0.10, wash(HILL[1:]), RR)
            R.done(); RR.done(); continue
        for i in range(4):      # two by two white cubes, or oak ones
            u, v = x + (i % 2 - 0.5) * 1.09, y + (i // 2 - 0.5) * 1.62; K.put('cube_white', u, v, h=180); K.put('riser_white', u, v, 0.90, h=180, s=0.78, solid=False); R = S.Rack(K, 'U%d%d' % (n, i), 'table', *D.to(u, v, 180 * (i // 2), -0.38), 180 * (i // 2), 0.95, 1.0, (u, v)); k = SCENT[(n * 2 + i) % 8]; M = (wash, wax, body, wax, wash)[n](k)
            for h in (0, 180): load(u, v, h, 0.90, 0.98, 0.25, M, R if h == 180 * (i // 2) else None); load(u, v, h, 1.00, 0.95, 0.10, M, R if h == 180 * (i // 2) else None)
            K.put('candle_big' if n % 2 else 'soap_foam', u, v, 1.10, h=180, s=0.95, solid=False, tint=k[0]); R.done()
        K.put('card_stand', x - 0.55, y - 0.81 - 0.27, 0.90, h=180, solid=False)
    def easel(A): A.box('foot', -0.24, -0.16, 0, 0.24, 0.16, 0.02, white, 0.003); A.box('box', -0.22, -0.05, 0.02, 0.22, 0.05, 1.22, white, 0.004)
    P.own(K, 'sign_box', easel, solid=[[-0.24, -0.16, 0.24, 0.16, 1.2]])
    for x, y in ((3.25, 2.35),): K.put('sign_box', x, y, h=180); A = At(K, x, y - 0.0505); A.pic('art1', 0, 0.86, 0.40, 0.62, -0.003); B.sign(A, 'deal', 0, 0.36, 0.40, 0.34, 0)


def basin(K, T, white, steel, oak, navy, **_):      # an island in gingham tiles with a white basin and a tall tap, soaps to try round it
    x, y, w, d, h = -0.30, 9.35, 1.75, 1.05, 0.90; A = At(K, x, y); K.block(x - w / 2, y - d / 2, x + w / 2, y + d / 2, h); A.box('toe', -w / 2 + 0.05, -d / 2 + 0.05, 0, w / 2 - 0.05, d / 2 - 0.05, 0.08, navy, 0, caps=(0, 0))
    for s, l, o in ((180, w, d / 2), (0, w, d / 2), (90, d, w / 2), (270, d, w / 2)): v = D.to(x, y, s, o); C = At(K, *v, s); C.quad('slot_ging3', [(-l / 2, 0, 0.08), (l / 2, 0, 0.08), (l / 2, 0, h - 0.04), (-l / 2, 0, h - 0.04)], K.slot('ging3', h - 0.12, h - 0.12, 0.25), uv=[(0, 0), (l / (h - 0.12), 0), (l / (h - 0.12), 1), (0, 1)])
    hx, hy, e = 0.33, 0.22, 0.03; [A.box('top', *q, white, 0.003) for q in ((-w / 2 - e, -d / 2 - e, h - 0.04, -hx, d / 2 + e, h), (hx, -d / 2 - e, h - 0.04, w / 2 + e, d / 2 + e, h), (-hx, -d / 2 - e, h - 0.04, hx, -hy, h), (-hx, hy, h - 0.04, hx, d / 2 + e, h))]
    V = [(sx * hx * k, sy * hy * k, z) for k, z in ((1, h), (0.9, h - 0.18)) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; A.mesh('basin', V, [(i, 4 + i, 4 + (i + 1) % 4, (i + 1) % 4)[::-1] for i in range(4)] + [(4, 5, 6, 7)], white); A.turn('drain', [[0.024, 0.0], [0.022, 0.003], [0.0, 0.003]], 0, 0, h - 0.18 + 0.0004, steel, 12)
    A.turn('foot', [[0.030, 0], [0.030, 0.014], [0.016, 0.022]], 0, hy + 0.10, h, steel, 14); A.pipe('tap', [(0, hy + 0.10, h), (0, hy + 0.10, h + 0.30), (0, hy + 0.04, h + 0.38), (0, hy - 0.08, h + 0.38), (0, hy - 0.12, h + 0.30)], 0.013, steel, 10, 4); A.box('lever', 0.02, hy + 0.09, h + 0.10, 0.09, hy + 0.11, h + 0.115, steel, 0.002)
    for a, g, c in ((-0.62, 180, SCENT[0]), (0.62, 180, SCENT[3])): K.put('soap_foam', x + a, y - 0.30, h, h=g, solid=False, tint=c[1]); K.put('soap_foam', x - a, y + 0.32, h, h=0, solid=False, tint=c[2])
    K.put('towels', x + 0.62, y + 0.02, h, h=90, solid=False); K.put('plant_small_c', x - 0.64, y + 0.02, h, solid=False); K.mark('idle', x, y - 0.95, 0, 0, role='browse')


def desk(K, T, f, white, oak, brown, dark, led, steel, wall, **_):
    R = At(K, 0, DEEP); P.planks(R, 'panel', -W + 0.02, 0.0, W - 0.02, H, -0.02, [brown], 0.30, (1.6, 3.0), up=True, look='front', seed=3, tones=(0.8, 1.05)); R.box('frame', -2.15, -0.10, 1.30, 2.35, -0.02, 2.78, K.paint('#17171a', 0.4), 0.004); B.sign(R, 'glow1', 0.1, 2.04, 4.36, 1.38, -0.101, 1.5)      # a wall of brown boards, the glowing picture on it
    [K.lamp('panel', 0.1 + o, DEEP - 0.14, 2.04, lm=900, k=4300, w=2.0, d=1.2, aim=(0.1 + o, DEEP - 3, 1.6)) for o in (-1.1, 1.1)]; y0 = 15.75; T.box('desk', -2.5, y0 + 0.02, 0.08, 2.5, y0 + 0.66, 0.90, white, 0.003); T.box('toe', -2.45, y0 + 0.07, 0, 2.45, y0 + 0.6, 0.08, dark, 0); T.box('desk_top', -2.54, y0 - 0.02, 0.90, 2.54, y0 + 0.70, 0.94, white, 0.004); K.block(-2.54, y0 - 0.02, 2.54, y0 + 0.70, 0.95); [T.box('oak', x, y0, 0.08, x + 1.0, y0 + 0.02, 0.90, oak, 0.002, 2) for x in (-2.5, -0.5, 1.5)]
    for i, x in enumerate((-1.6, 0.05, 1.7)): B.till(K, x, y0 + 0.36, 0.94, 0); i != 1 and K.put('bag_paper', x - 0.62, y0 + 0.40, 0.94, h=176, solid=False)
    for x, c in ((-0.80, SCENT[5]), (0.88, SCENT[2])): K.put('tube_up', x, y0 + 0.14, 0.94, h=180, solid=False, tint=c[1]); K.put('tube_up', x, y0 + 0.30, 0.94, h=180, solid=False, tint=c[0])
    P.door(At(K, 3.75, DEEP), -0.45, 0.45, 2.1, brown, f['steel'], brown); P.exit_sign(At(K, 3.75, DEEP), f, 0, 2.36); K.put('basket_shop', -3.7, 3.0 - 1.0, h=90)


def overhead(K, f, white, oak, **_):      # four lamp tracks along the store, small square lamps between them
    lens = K.glow('#fff1de', 10.0); z = H - 0.22; y0, y1 = 1.0, 15.4; u = lambda y: (y - y0) / (y1 - y0)
    for x, to in ((-2.9, -W + 0.2), (2.75, W - 0.2)): P.track(K, (x, y0), (x, y1), z, [(u(y), (to, y + 0.15, 1.35), 1.0, 50) for y in (2.4, 3.9, 5.4, 6.9, 9.8, 11.3, 12.8, 14.3)], white, lens, 1500, 2950, top=H)
    for x in (-1.0, 0.85): P.track(K, (x, y0), (x, y1), z, [(u(y), (tx, ty, 0.95), 1.0, 42) for y, tx, ty in ((2.2, x * 0.9 - 0.3, 3.0), (3.6, x * 0.9 - 0.3, 3.4), (5.2, x * 1.9, 5.2), (6.6, x * 1.9, 6.6), (8.8, -0.3 + x * 0.4, 9.3), (11.6, x * 1.9, 11.6), (13.0, x * 1.9, 13.0), (14.9, x * 1.5, 16.0))], white, lens, 1400, 2950, top=H)
    B.cans(K, [(x, y) for x in (-1.95, -0.08, 1.8) for y in (2.0, 4.6, 7.4, 10.4, 13.2, 16.4)], H, 700, 3050, 80, white, True, 2, 0.9, 11); [K.lamp('panel', x, y, H - 0.05, lm=800, k=3100, w=2.6, d=3.4) for x in (-2.0, 2.0) for y in (4.0, 9.0, 14.0)]; [P.sprinkler(K, f, x, y, H) for x, y in ((0, 5.6), (0, 11.4))]; P.camera(K, f, 0.5, 1.6, H)


def ways(K):
    W_ = S.way(K); W_((-0.5, 0.0), (-0.5, 1.4), (-2.6, 1.8), (-3.40, 3.4), (-3.58, 5.9), (-3.45, 7.45), (-2.2, 8.0), (-2.0, 9.4), (-2.6, 10.5), (-3.58, 10.9), (-3.58, 13.6), (-2.75, 14.5), (-1.6, 15.0), (0.05, 15.0), (1.7, 15.0), (3.0, 14.5), (3.3, 12.6), (3.3, 10.4), (2.0, 9.6), (1.75, 8.0), (3.3, 7.4), (3.35, 4.6), (2.35, 3.3), (2.1, 1.5), (-0.5, 1.4))
    W_((-3.40, 3.4), (-1.9, 4.2), (-0.35, 4.2), (1.4, 4.2), (3.35, 4.6)); W_((-0.35, 4.2), (-0.3, 5.9), (-0.3, 7.7), (-2.2, 8.0)); W_((-0.3, 7.7), (1.75, 8.0)); W_((-2.0, 9.4), (-1.75, 10.6), (-0.3, 10.7), (1.4, 10.6), (2.0, 9.6)); W_((-0.3, 10.7), (-0.27, 12.4), (-0.2, 14.3), (0.05, 15.0)); K.mark('way', 0, 0, pts=[[-2.75, 14.5], [-3.3, 16.2], [-3.1, 16.95], [-1.6, 17.1], [0.05, 17.1], [1.7, 17.1], [3.75, 17.9]], staff=1)
    for x, y, h in ((-0.3, 6.6, 90), (3.3, 6.0, 90), (-3.4, 12.2, 270), (0.4, 10.6, 180)): K.mark('idle', x, y, 0, h, role='browse')
    for x, y, h in ((-2.0, 8.2, 150), (2.6, 9.9, 250)): K.mark('stand', x, y, 0, h, role='clerk')
    K.mark('staff', 0, 0, 0, 0, top='#1c1c1e', legs='#1c1c1e', apron='#2f5fa8')
