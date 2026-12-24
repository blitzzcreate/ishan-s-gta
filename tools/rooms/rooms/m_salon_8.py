# Salon 8, Bellevue Square, level 1, in a slanted corner beside Nordstrom: dark and calm behind two old plank doors. Gray boards on the floor, walls the color of slate, a long bent desk clad in upright strips of gray under a row of white glass drops, behind it a wall of gray open boxes
# with bottles and cartons; in each window a tall plant in a pot of ribbed silver on a gray step, behind the right one a carved old table and a large picture in a red frame; farther in the places with tall mirrors in old wood, black chairs, and the basins behind the wall of boxes.
import math
import parts as P, stores as S, beauty as B, dining as D, salons as Z
from parts import At
Q = S.store('salon_8', 13.8); PTS = Q['P']; W, DEEP, H = 5.275, 13.8, 3.8; FL, FR = PTS[0], PTS[1]; u = (PTS[2][0] - FR[0]) / math.dist(FR, PTS[2]), (PTS[2][1] - FR[1]) / math.dist(FR, PTS[2]); SR = (W, FR[1] + (W - FR[0]) * u[1] / u[0]); N_ = PTS[-1]
O = [list(FL), list(FR), [round(v, 3) for v in SR], [W, DEEP], [-W, DEEP], [-W, N_[1]], list(N_)]      # what is built of it: the way in, a slanted wall at the right, then a room as wide as two places and the desk
ROOM = dict(w=2 * W, d=DEEP, h=H, front=dict({k: v for k, v in Q['front'].items() if k != 'sides'}, door=[-2.0, -0.1], filled=1), panes=[], seed=97, outline=O)
LOOKS = [dict(id='salon8', cap='#17171a', trim='#b9b2a2', label='#ece8de', ink='#2a2724', art1='strokes', art2='leaves')]
BOX = ['#d9a05a', '#e8c79a', '#ece4d4', '#c98a4a', '#e2b47a', '#c98a4a', '#f4efe4']
WARE = [('box_up', 0.26, BOX, 'Shampoo, boxed', 38), ('box_low', 0.27, BOX, 'Travel set', 45), ('bt_pump', 0.25, ['#2b2622', '#ece4d4', '#8a5a34'], 'Shampoo', 36), ('bt_slim', 0.23, BOX, 'Hair oil', 42), ('jar_low', 0.25, BOX, 'Styling paste', 28), ('bt_mist', 0.23, ['#2b2622', '#d9a05a'], 'Hair spray', 32)]
CX, CY, R0, R1 = -0.13, 9.55, 4.02, 4.67      # the bow of the desk: its middle, its hollow and its outer side


def build(K):
    m = dict(K=K, T=At(K), f=P.fixtures(K), floor=K.mat('wood_floor', tint='#a89f96', rough=0.8), slate=K.paint('#2a2d3a', 0.85), ceil=K.paint('#d3cfc6', 0.9), gray=[K.mat('wood_floor', tint=c, rough=0.8) for c in ('#8f8a82', '#7d7972', '#9c968c', '#716e68')], top=K.paint('#a8a49b', 0.35, coat=0.2), cube=K.paint('#a9abb0', 0.5), old=K.mat('wood_floor_worn', tint='#a87a5c'), black=K.paint('#17171a', 0.45), led=K.glow('#ffeccf', 5.0), dark=K.paint('#1d1c1e', 0.8), step=K.paint('#77756f', 0.7), silver=K.paint('#cfccc4', 0.24, 1.0))
    for part in (shell, windows, desk, wares, places, basins, overhead): part(**m)
    ways(K); B.brighter(K, 1.1, 25, 3100); P.wear(K, 0.10); P.tidy(K)
    K.cam('a', (-0.9, 0.5, 1.6), (-0.9, 8.0, 1.35), 19); K.cam('b', (4.3, 3.6, 1.6), (-3.8, 8.6, 1.2), 19); K.cam('c', (0.6, 12.9, 1.6), (4.4, 6.0, 1.25), 19); K.cam('d', (-4.2, 5.0, 1.6), (-1.0, 9.9, 1.3), 22); K.cam('w', (1.9, -4.3, 1.6), (-0.6, 3.6, 1.45), 25)


def shell(K, floor, slate, ceil, black, **_): S.shell(K, O, floor, slate, ceil, [1, 2, 3, 4, 5, 6], H, black, 0.12); B.lintel(K, O, [0], H, slate)


def windows(K, step, silver, old, black, dark, **_):      # in each window a step with a pot of ribbed silver, a tall plant in it
    def pot(A):
        prof = [[0.20, 0.0]]; n = 11
        for i in range(n): t = (i + 0.5) / n; r = 0.215 + 0.085 * math.sin(math.pi * min(1.0, t * 1.12)) ** 0.8; prof += [[r - 0.012, 0.72 * i / n + 0.004], [r + 0.006, 0.72 * (i + 0.5) / n], [r - 0.012, 0.72 * (i + 1) / n - 0.004]]
        A.turn('pot', prof + [[0.22, 0.72], [0.20, 0.70], [0.0, 0.66]], 0, 0, 0, silver, 24, smooth=70)
    P.own(K, 'pot_silver', pot, solid=[[-0.30, -0.30, 0.30, 0.30, 0.72]])
    for x0, x1, x, y in ((FL[0] + 0.06, -2.10, -2.50, 0.62), (0.02, FR[0] - 0.12, 1.55, 0.66)): K.box('step', x0, 0.06, 0, x1, 1.22, 0.26, step); K.block(x0, 0.06, x1, 1.22, 0.4); K.put('pot_silver', x, y, 0.26, solid=False); K.put('plant_dracaena', x, y, 0.90, h=50 if x < 0 else 200, s=1.05, solid=False); K.lamp('spot', x - 0.3, 0.3, H - 0.1, lm=1500, k=3200, deg=44, soft=0.6, aim=(x, y, 1.5))
    A = At(K, 2.55, 2.30, 180 - 46); A.box('board', -0.85, -0.30, 0.44, 0.85, 0.30, 0.50, old, 0.012, 0); [A.box('leg', a - 0.045, b - 0.045, 0, a + 0.045, b + 0.045, 0.44, old, 0.006, 2) for a in (-0.72, 0.72) for b in (-0.22, 0.22)]      # an old table with a carved apron
    [A.mesh('apron', [(x, s * 0.262 - 0.012 * s, z) for x, z in E_] + [(x, s * 0.262 + 0.012 * s, z) for x, z in E_], [tuple(range(len(E_)))[::s], tuple(range(len(E_), 2 * len(E_)))[::-s]] + [(i, (i + 1) % len(E_), len(E_) + (i + 1) % len(E_), len(E_) + i)[::-s] for i in range(len(E_))], old) for s in (-1, 1) for E_ in ([(-0.68, 0.44), (-0.68, 0.24), (-0.60, 0.30), (-0.45, 0.24), (-0.25, 0.33), (0.0, 0.27), (0.25, 0.33), (0.45, 0.24), (0.60, 0.30), (0.68, 0.24), (0.68, 0.44)],)]
    K.solid.append(dict(box=[-0.85, -0.30, 0.85, 0.30, 0.5], x=2.55, y=2.30, h=134, z=0)); K.put('bowl_wood', *D.to(2.55, 2.30, 44, 0.25), 0.50, solid=False)
    G = At(K, FR[0] + u[0] * 2.05, FR[1] + u[1] * 2.05, math.degrees(math.atan2(-u[1], u[0])) % 360); P.board(G, 'art1', 0, 1.78, 1.05, 1.66, K.paint('#8f2f22', 0.5), 0.0, 0.05, 0.05); K.lamp('spot', *G.p(0, -1.2, 0).xy, H - 0.08, lm=1000, k=2900, deg=46, soft=0.6, aim=tuple(G.p(0, 0, 1.8)))


def desk(K, gray, top, black, dark, **_):      # a bow of upright gray strips, the hollow side toward those who stand in it
    A = At(K, CX, CY); t0, t1, n = math.radians(221), math.radians(292), 34; pt = lambda r, i: (r * math.cos(t0 + (t1 - t0) * i / n), r * math.sin(t0 + (t1 - t0) * i / n)); o, q = [pt(R1, i) for i in range(n + 1)], [pt(R0, i) for i in range(n + 1)]; L = o + q[::-1]; h = 1.02; r = K.rnd
    B.skin(A, 'toe', B.grow(L, -0.05), 0, 0.09, dark); B.skin(A, 'body', B.grow(L, -0.02), 0.09, h - 0.04, black)
    for i in range(n): B.skin(A, 'strip', [o[i], o[i + 1]], 0.09, h - 0.06, gray[r.randrange(4)], closed=False)
    B.plate(A, 'top', B.grow(L, 0.03), h - 0.06, h, top, 0.006); at = lambda deg, rr_=(R0 + R1) / 2: (CX + rr_ * math.cos(math.radians(deg)), CY + rr_ * math.sin(math.radians(deg)))
    for i in range(0, n, 3): t = math.degrees(t0 + (t1 - t0) * (i + 1.5) / n); K.solid.append(dict(box=[-0.33, -0.33, 0.33, 0.33, h], x=at(t)[0], y=at(t)[1], h=(90 - t) % 360, z=0))
    for a in (245, 268): B.till(K, *at(a), h, (270 - a) % 360, 0.80, 0.78)
    K.put('orchid', *at(229), h, h=200, solid=False); K.put('orchid', *at(286), h, h=120, solid=False); K.put('card_stand', *at(256, R0 + 0.45), h, h=(180 + 14) % 360, solid=False)
    drop = lambda B_: (B_.turn('shade', [[0.0, 0.0], [0.050, 0.010], [0.076, 0.055], [0.072, 0.11], [0.044, 0.17], [0.020, 0.195]], 0, 0, 0, K.glow('#fff6ea', 3.4), 16), B_.turn('cup', [[0.020, 0.19], [0.020, 0.235], [0.006, 0.245]], 0, 0, 0, black, 10))
    for i in range(7): x, y = at(227 + i * 10.0); P.pendant(K, 'lamp_drop', drop, x, y, 2.03, H, black, 0.003); K.lamp('bulb', x, y, 2.12, lm=430, k=3100, r=0.06)


def wares(K, cube, slate, led, **_):      # gray open boxes, ten by four, on the wall behind the desk
    x0, x1, y = -W, 0.35, 10.10; Z.partition(K, x0, y, x1, y + 0.14, H, slate); A = At(K, 0, y); L = Z.cubes(A, x0 + 0.10, x1 - 0.12, 0.55, 2.30, 10, 4, 0.32, cube, slate); R = [S.Rack(K, 'S%d' % i, 'shelf', x0 + 0.95 + i * 1.8, y - 0.36, 0, 1.4, 1.6) for i in range(3)]
    for a0, a1, z in L: B.stock(K, (a0, y - 0.30), 0, z, a1 - a0, WARE, R[min(2, int((a0 - x0) / 1.85))], 0.05, (1, 2), (0.01, 0.05))
    [q.done() for q in R]; B.line(K, x0 + 0.2, y - 0.9, x1 - 0.2, y - 0.9, H - 0.25, 3000, 3300, aim=(0, 0.40, -0.6))


def places(K, old, black, led, **_):      # along the right wall and at the back: tall mirrors in frames of old wood
    A = At(K, W, 0, 270); [Z.place(K, A, -y, old, old, 0.92, 0.72, 1.62, id='C%d' % i, clerk=i % 2 == 0, led=None, lm=620, k=3100) for i, y in enumerate((4.5, 6.0, 7.5, 9.0, 10.5, 12.0))]; R = At(K, 0, DEEP); [Z.place(K, R, x, old, old, 0.92, 0.72, 1.62, id='E%d' % i, clerk=i == 1, lm=620, k=3100) for i, x in enumerate((1.05, 2.65))]


def basins(K, slate, led, **_):      # behind the wall of boxes
    for i, x in enumerate((-4.3, -3.0, -1.7)): K.put('chair_wash', x, 12.75, h=180); K.mark('seat', x, 12.65, 0.46, 180, sort='chair', role='client', at=[x, 11.55], id='W%d' % i)
    R = At(K, 0, DEEP); R.box('line', -5.0, -0.02, 1.95, -0.9, 0, 1.965, led, 0); K.lamp('panel', -3.0, DEEP - 0.1, 1.95, lm=800, k=2800, w=3.9, d=0.05, aim=(-3.0, DEEP - 1.0, 0.8)); R.pic('art2', -3.0, 2.75, 2.6, 0.95, -0.02); K.put('trolley_salon', 2.25, 9.7, h=30); K.put('trolley_salon', 2.45, 5.6, h=100)


def overhead(K, f, black, **_):
    lens = K.glow('#ffe9c8', 11.0); v = lambda y, a, b: (y - a) / (b - a)
    P.track(K, (2.9, 3.0), (2.9, 13.0), H - 0.15, [(v(y, 3.0, 13.0), (4.3, y + 0.1, 0.9), 1.0, 44) for y in (4.5, 6.0, 7.5, 9.0, 10.5, 12.0)] + [(v(y, 3.0, 13.0), (1.6, y, 0.0), 0.7, 60) for y in (3.4, 7.0)], black, lens, 1500, 3000, top=H); P.track(K, (-4.6, 3.2), (1.6, 3.2), H - 0.15, [((x + 4.6) / 6.2, (x + 0.2, 5.4, 0.8), 1.0, 50) for x in (-3.9, -2.2, -0.6, 0.9)], black, lens, 1500, 3000, top=H)
    [K.lamp('panel', x, y, H - 0.05, lm=lm, k=3100, w=w, d=d) for x, y, w, d, lm in ((-0.4, 2.2, 3.6, 2.6, 800), (-2.8, 4.6, 3.8, 2.4, 700), (-2.2, 8.0, 3.6, 2.6, 700), (2.6, 8.4, 3.2, 6.5, 1000), (-2.8, 12.0, 3.8, 2.6, 600))]; P.sprinkler(K, f, -1.0, 3.2, H); P.sprinkler(K, f, 1.6, 10.8, H); P.exit_sign(At(K, 0, DEEP), f, 4.4, 2.6)


def ways(K):
    W_ = S.way(K); W_((-1.05, 0.0), (-1.05, 1.5), (-0.95, 3.1), (0.35, 3.75), (1.95, 3.95), (3.36, 3.90), (3.36, 5.25), (3.36, 6.75), (3.36, 8.25), (3.36, 9.75), (3.36, 11.20), (3.05, 11.90), (1.85, 11.95), (0.85, 11.8), (-0.3, 11.2), (-1.7, 11.35), (-3.0, 11.35), (-4.3, 11.35)); W_((-0.95, 3.1), (-2.40, 3.75), (-1.85, 4.25), (-0.95, 3.1)); W_((-2.40, 3.75), (-3.85, 4.75), (-4.55, 6.4), (-4.45, 8.3), (-3.9, 9.35), (-2.5, 9.35), (-0.8, 9.35)); W_((-1.85, 4.25), (-0.30, 4.05), (0.35, 3.75))
    K.mark('way', 0, 0, pts=[[3.36, 8.25], [1.4, 8.0], [-0.15, 6.35], [-1.75, 6.55]], staff=1); K.mark('idle', -4.5, 5.2, 0, 90, role='stand'); K.mark('idle', -2.5, 9.35, 0, 0, role='browse'); K.mark('staff', 0, 0, 0, 0, top='#1b1b1d', legs='#1b1b1d')
