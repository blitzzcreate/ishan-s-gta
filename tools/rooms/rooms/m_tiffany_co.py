# The large old jeweler at the corner of the concourse, after a photograph through its window: a tan carpet with darker bands, long runs of glass cases on bases of dark red mahogany, lit white inside; walls of mahogany and of beige panels with small flames of light between them,
# a lit niche with bags, a screen, a cream ceiling full of small lamps with a wooden soffit before the window and a round bright field over the island in the middle, a chandelier of glass drops in it. A tall case stands right behind the window. The store lies askew behind its front, so everything in it stands along its own long wall.
import math, sys
from pathlib import Path
from mathutils import Vector
sys.path.insert(0, str(Path(__file__).resolve().parent.parent)); import parts as P, stores as ST, cases as C, fronts as S
from parts import At
ROOM, Q = C.begin('tiffany_co', None, 3.6, 19, [1.55, 4.35]); LOOKS = [dict(id='corner', suits=['jeweler'], seat='#c9b48f', nameInk='#2a2420')]
O = Vector(Q['P'][3]); E = (Vector(Q['P'][4]) - O).normalized(); N = Vector((-E.y, E.x)); at = lambda u, v: (O.x + E.x * u + N.x * v, O.y + E.y * u + N.y * v); FAR, WIDE = 7.4, 18.28      # u runs along the right long wall into the store, v across it; how far back the hall goes, how wide it is
Q = dict(Q, P=[*Q['P'][:4], [round(c, 3) for c in at(FAR, 0)], [round(c, 3) for c in at(FAR, WIDE)], Q['P'][6]], opened=[0, 2, 6], closed=[1, 3, 4, 5]); ROOM.update(outline=Q['P'], w=round(2 * max(abs(p[0]) for p in Q['P']), 3), d=round(max(p[1] for p in Q['P']), 3)); H = ROOM['h']
SIZES = dict(stool_counter=(0.46, 0.48, 0.92), tablet_stand=(0.26, 0.2, 0.34), chandelier_drops=(1.0, 1.0, 0.8, -0.8), orchid=(0.3, 0.3, 0.6), mirror_table=(0.24, 0.16, 0.38), box_gift=(0.09, 0.09, 0.07), bag_gift=(0.18, 0.1, 0.22))


def build(K):
    f = P.fixtures(K); P.ghosts(K, SIZES); red = C.dye(K, 'wood_mahogany', '#451a14', rough=0.65); m = C.mats(K, body=red, trim=K.paint('#c6c8ca', 0.24, 1.0, name='steel_bright'), deck=C.dye(K, 'plush', '#fbf8f2'), slide=K.paint('#f1e8d6', 0.5, name='slide'), foot=C.dye(K, 'travertine', '#8f7c68', rough=0.8), wall=K.paint('#d2c1a8', 0.62, name='panel_beige'), red=red, cream=K.paint('#f1e5cd', 0.7, name='cream'), tan=C.dye(K, 'carpet', '#cdbfa8'), band=C.dye(K, 'carpet', '#a2917a'), sand=C.dye(K, 'stone_blocks', '#d8cfbd'))
    ST.shell(K, Q['P'], m['tan'], {1: m['sand'], 3: m['red'], 4: m['wall'], 5: m['red']}, m['cream'], Q['closed'], H, m['red'], 0.14); U = S.wall_at(K, at(0, 0), at(5, 0))      # (U: a = u, b = v)
    ring(K, m); edge(K, U, m, f); window(K, m); window_island(K, m); light(K, U, m, f); marks(K, U); C.finish(K, 0.04, staff=('#17181c', '#17181c'))
    K.cam('a', (-6.2, -2.6, 1.62), (-0.2, 7.0, 1.75), 30); K.cam('b', (2.9, 0.6, 1.62), (3.4, 9.0, 1.25), 22); K.cam('c', (*at(-6.4, 15.6), 1.62), (*at(4.5, 6.0), 1.1), 22); K.cam('d', (*at(5.6, 15.4), 1.62), (*at(-3.0, 5.0), 1.1), 22)


RING = (-2.9, 3.3, 4.6, 9.0)      # the island in the middle stands along the front, not along the walls: from x to x, from y to y
def ring(K, m):      # cases on its four sides, those who serve stand inside
    x0, x1, y0, y1 = RING; F = At(K); kw = dict(z=1.00, deep=0.58, glass=0.30, toe=0.12, shoe=m['foot'], k=3150); n = 0
    for u0, v0, u1, v1 in ((x0 - 1.9, 2.9, x0 - 1.3, y1 + 1.7), (x1 + 1.3, 2.9, x1 + 1.9, y1 + 1.7), (x0 - 1.3, y1 + 1.1, x1 + 1.3, y1 + 1.7), (x0 - 1.3, 2.9, x1 + 1.3, 3.5)): F.quad('band', [(u0, v0, 0.003), (u1, v0, 0.003), (u1, v1, 0.003), (u0, v1, 0.003)], m['band'])
    for (a, b, h, l) in ((x0, y0, 180, x1 - x0), (x1, y0, 90, y1 - y0), (x1, y1, 0, x1 - x0), (x0, y1, 270, y1 - y0)):
        A = F.at(a, b, h); C.run(A, 0.60 if n < 3 else 1.30, l - (0.60 if n != 2 else 0.72), m, 'R%d_' % n, 1.75, n * 2, 1.6, clerk_at=1.0, **kw); n += 1
        if n == 4: continue      # (at one corner they go in and out)
        A.box('corner', 0, 0, 0.10, 0.60, 0.58, 0.985, m['red'], 0.004, 2); A.box('top', -0.006, -0.006, 0.985, 0.60, 0.59, 1.005, m['trim'], 0.002, 0); A.block(0, 0, 0.60, 0.60, 1.0)
    for x, y, h in ((-0.55, y0 - 0.42, 0), (1.05, y0 - 0.42, 0), (x1 + 0.42, 6.75, 270), (x0 - 0.42, 6.85, 90)): K.put('stool_counter', x, y, h=h + K.rnd.uniform(-9, 9))
    K.put('orchid', x1 - 0.30, y0 + 0.30, 1.005, h=40, solid=False); tower(K, m, x0 + 0.30, y0 + 0.30, 1.005)


def tower(K, m, x, y, z):      # three plates one over the other with little boxes, tied with ribbons
    box = C.again(K, 'box_gift', 'tf_gift', panel='#8ed2cc', cloth='#f8f6f0'); P0 = At(K, x, y, 0, z); L = ((0.235, 0.165, 8), (0.165, 0.098, 4), (0.075, 0.0, 1))
    for i, (r, q, n) in enumerate(L):
        c = 0.02 + 0.150 * i; P0.turn('plate', [[0.012, c], [r - 0.01, c], [r, c + 0.005], [r - 0.002, c + 0.008], [0.0, c + 0.008]], 0, 0, 0, m['cream'], 28)
        for j in range(n): t = 2 * math.pi * (j + 0.5 * i) / n; K.put(box, x + q * math.cos(t), y + q * math.sin(t), z + c + 0.008, h=-math.degrees(t) + K.rnd.uniform(-6, 6), solid=False)
    P0.turn('pole', [[0.07, 0.0], [0.068, 0.006], [0.010, 0.012], [0.008, 0.32]], 0, 0, 0, m['trim'], 16)


def panel(K, A, a0, a1, m, mat, z1=2.9): A.box('panel', a0, -0.035, 0.14, a1, 0, z1, mat, 0.006, 2)
def flame(K, A, a, m, c=1.95):      # a small lamp that throws its light up the wall
    A.put(P.own(K, 'tf_flame', lambda B: (B.turn('cup', [[0.0, 0.0], [0.030, 0.012], [0.058, 0.085], [0.052, 0.085], [0.026, 0.018]], 0, -0.075, 0, m['trim'], 14), B.turn('lens', [[0.050, 0.070], [0.0, 0.070]][::-1], 0, -0.075, 0, K.glow('#ffd9a0', 9), 12), B.box('arm', -0.012, -0.07, 0.02, 0.012, 0, 0.044, m['trim'], 0.002))), a, -0.035, c, solid=False); A.lamp('spot', a, -0.11, c + 0.09, aim=(a, -0.03, c + 0.9), lm=420, k=2400, deg=100, soft=0.9, r=0.03)


def edge(K, U, m, f):      # the cases before the walls, and the walls
    kw = dict(z=1.00, deep=0.56, glass=0.30, toe=0.12, shoe=m['foot'], k=3150); A = U.at(7.3, 0.0 + 1.65, 0)      # before the right wall, looking into the hall
    C.run(A, 0.3, 6.1, m, 'E', 1.95, 1, 1.0, clerk_at=0.95, **kw); B = U.at(FAR - 1.65, 2.9, 270); L = 12.4; C.run(B.at(-L, 0), 0.2, L - 0.4, m, 'W', 2.0, 3, 1.2, clerk_at=0.95, every=2, **kw)
    D = U.at(-6.6, WIDE - 1.65, 180); C.run(D, 0.2, 8.4, m, 'S', 2.05, 0, 0.8, clerk_at=0.95, every=2, **kw)
    F = C.side(K, Q, 4); n = 6; w = F.long / n      # the far wall: beige panels between posts of mahogany, a screen, a niche with bags, two pictures
    for i in range(n):
        panel(K, F, w * i + 0.16, w * (i + 1) - 0.16, m, m['wall']); F.box('post', w * i - 0.16, -0.06, 0, w * i + 0.16, 0, H, m['red'], 0.006, 2); flame(K, F, w * i + 0.0001, m) if 0 < i else None; F.lamp('spot', w * (i + 0.5), -0.55, H - 0.05, aim=(w * (i + 0.5), 0, 1.9), lm=900, k=3300, deg=52, soft=0.9, r=0.04)
    C.screen(F, w * 1.5, 1.95, 1.25, 0.72, m, -0.035, 'ad:stones', m['trim']); C.screen(F, w * 4.5, 1.95, 0.80, 1.10, m, -0.035, 'ad:pearls', m['trim'], 0.35); bags(K, F, w * 2.5, m); bags(K, F, w * 3.5, m, 1)
    G = C.side(K, Q, 5); n = 5; w = G.long / n
    for i in range(n): panel(K, G, w * i + 0.10, w * (i + 1) - 0.10, m, m['red']); flame(K, G, w * i + 0.0001, m) if 0 < i else None
    bags(K, G, w * 1.5, m, 1, 1.7); bags(K, G, w * 3.5, m, 0, 1.7); R = C.side(K, Q, 3); w = R.long / 4; [panel(K, R, w * i + 0.08, w * (i + 1) - 0.08, m, m['wall'] if i % 2 else m['red']) for i in range(4)]; [flame(K, R, w * i, m) for i in (1, 2, 3)]; P.exit_sign(R, f, w * 0.5, 2.75)
    P.door(C.side(K, Q, 5), 0.6, 1.5, 2.2, m['red'], m['trim'], frame=m['red'], rows=((0.04, 0.97),))


def window_island(K, m):      # a small island between the tall case in the window and the great one, along the slanting window
    A = S.wall_at(K, (-8.1, 4.95), (-5.0, 1.55)).at(0, 1.55); L = 3.6; kw = dict(z=1.00, deep=0.56, glass=0.30, toe=0.12, shoe=m['foot'], k=3150); C.run(A.at(0.1, 0), 0.0, L, m, 'V', 1.8, 2, 1.0, every=1, **kw); C.run(A.at(0.1 + L, 1.13, 0), 0.0, L, m, 'Z', 1.8, 4, 1.0, C.SILVER, every=2, **kw)


def bags(K, A, a, m, k=0, w=1.9):      # a lit white niche with leather goods on glass shelves
    z0, z1 = 1.12, 2.24; x0, x1 = a - w / 2, a + w / 2; A.face('white', x0, z0, x1, z1, -0.05, m['shine']); [A.box('side', *q, m['trim'], 0.002) for q in ((x0 - 0.03, -0.32, z0 - 0.03, x0, 0, z1 + 0.03), (x1, -0.32, z0 - 0.03, x1 + 0.03, 0, z1 + 0.03), (x0, -0.32, z1, x1, 0, z1 + 0.03), (x0, -0.32, z0 - 0.03, x1, 0, z0))]
    for z in (z0 + 0.40, z0 + 0.78): A.box('plate', x0, -0.31, z - 0.01, x1, -0.05, z, m['white'], 0.002, 0)
    col = ('#1c1c1e', '#7c2a3a', '#26415a', '#8a5a34', '#c9bda8', '#2f4a42'); n = int(w / 0.42)
    for j, z in enumerate((z0, z0 + 0.40, z0 + 0.78)):
        for i in range(n): x = x0 + w * (i + 0.5) / n; A.put(('ware_handbag', 'ware_sling', 'ware_tote')[(i + j + k) % 3] if (i + j) % 2 == 0 else 'show_box', x, -0.18, z + 0.001, 180 + (i * 7 + j * 5) % 11 - 5, 0.86 if (i + j) % 2 == 0 else 1.6, solid=False, tint=col[(i * 2 + j + k) % 6])
    A.lamp('panel', a, -0.5, (z0 + z1) / 2, aim=(a, -2.5, 1.0), lm=900, k=3600, w=1.0, d=1.0)


def window(K, m):      # what stands right behind the window: a tall case on a base of mahogany, white inside
    A = At(K, -2.75, 1.75, 180); A.box('base', -0.36, -0.30, 0, 0.36, 0.30, 0.86, m['red'], 0.004, 2); A.box('slab', -0.40, -0.34, 0.86, 0.40, 0.34, 0.93, m['sand'], 0.006); C.cube(A, 0, 0, 0.68, 0.56, 0.93, 1.62, m, lm=420); A.box('step', -0.20, -0.10, 0.93, 0.04, 0.16, 1.09, m['white'], 0.003); A.put('show_bust_stones', -0.08, 0.03, 1.091, solid=False, tint=C.SILVER); A.put('show_cones', 0.17, -0.12, 0.931, 172, solid=False, tint=C.GOLD); A.block(-0.40, -0.34, 0.40, 0.34, 1.6)


def light(K, U, m, f):
    W = At(K); W.box('soffit', -5.1, 0.02, 3.30, 5.3, 1.9, H, m['red'], 0); [(W.box('frame', x - 0.17, 0.78, 3.292, x + 0.17, 1.12, 3.30, m['trim'], 0.002, 0), W.box('pit', x - 0.145, 0.805, 3.290, x + 0.145, 1.095, 3.2925, m['black'], 0)) for x in (-3.6, -2.0, -0.4, 1.2, 2.8, 4.2)]; C.cans(K, [(x, 0.95) for x in (-3.6, -2.0, -0.4, 1.2, 2.8, 4.2)], 3.289, m, 800, 3200, 66)
    pts = [U.xy(u, v) for u in (-6.2, -3.4, 0.0, 3.4, 6.0) for v in (1.0, 4.6, 6.7, 9.1, 11.5, 14.3, 16.9) if not (u < -0.5 and v < 9.5 - (u + 8.5) * 0.91 + 0.6)]; C.cans(K, [p for p in pts if math.dist(p, (0.2, 6.8)) > 2.1], H, m, 1000, 3300, 74)
    D = At(K, 0.2, 6.8); D.turn('dome', [[0.0, H - 0.010], [1.70, H - 0.010]], 0, 0, 0, K.glow('#ffe2b0', 1.5), 48); D.turn('rim', [[1.70, H - 0.002], [1.70, H - 0.07], [1.86, H - 0.07], [1.86, H]], 0, 0, 0, m['cream'], 48); K.lamp('panel', 0.2, 6.8, H - 0.03, lm=4200, k=3300, w=2.4, d=2.4)      # (a round bright field over the island)
    K.put('chandelier_drops', 0.2, 6.8, H, solid=False); K.lamp('bulb', 0.2, 6.8, H - 0.55, lm=900, k=3300, r=0.25); [P.sprinkler(K, f, *U.xy(u, v), H) for u, v in ((-2.0, 4.8), (3.0, 5.2), (-4.8, 13.0), (3.2, 13.6))]; [P.camera(K, f, x, y, H) for x, y in ((-1.6, 2.6), (1.9, 3.5), (-3.6, 9.6))]; P.camera(K, f, *U.xy(5.6, 2.0), H); P.camera(K, f, *U.xy(-6.8, 16.0), H)


def marks(K, U):
    w = lambda *L: [U.xy(u, v) for u, v in L]; x0, x1, y0, y1 = RING; C.ways(K, [(2.95, 0.0), (2.95, 1.8), (x1 + 1.0, 3.7), (x1 + 1.05, 6.8), (x1 + 0.9, y1 + 1.0), (0.2, y1 + 1.1), (x0 - 1.0, y1 + 0.9), (x0 - 1.1, 6.8), (x0 - 0.9, 3.9), (0.2, 3.3), (2.95, 1.8)], [(0.2, y1 + 1.1), (-0.6, 11.6)], [(x0 - 1.0, y1 + 0.9), (-6.4, 9.6)])
    C.staff_way(K, [(0.2, 5.9), (0.2, 7.7), (x0 + 1.0, y1 - 0.94), (x0 + 0.34, y1 - 0.90), (x0 + 0.30, y1 - 0.30), (x0 - 0.5, y1 + 0.5), (x0 - 1.0, y1 + 0.9)], w((6.6, 4.0), (6.6, 14.0)), w((-6.0, 17.5), (1.2, 17.5)), w((4.6, 2.9), (6.7, 2.9))); C.pay(K, At(K, x1, y1, 0), (x1 - x0) / 2, 1.0, 1.0); C.clerk(K, 1.6, 2.6, 200)
    for x, y, h in ((-1.4, 3.75, 0), (x0 - 0.9, 5.4, 90), (1.8, y1 + 0.75, 180), (x1 + 0.8, 5.3, 270)): K.mark('idle', x, y, 0, h, role='stand')
    v = C.side(K, Q, 5); v = v.at(v.long * 0.5, -0.04); v.face('mirror', -0.42, 0.55, 0.42, 2.15, -0.002, m_mirror(K)); q = v.p(0, -0.004, 1.35); K.mark('mirror', q.x, q.y, q.z, v.deg(180), w=0.84, hh=1.6)


def m_mirror(K): return K.paint('#eef0f0', 0.02, 1.0, name='mirror')
