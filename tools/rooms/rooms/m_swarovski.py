# The store of cut crystal at the corner, after a photograph: nearly everything in it is white with a breath of blue and lilac, and everything has its corners cut off like a stone. Along the wall bays with eight sided heads, blue cheeks and lit shelves full of white busts, drawers below; between them a mirror and a lit box of the same shape;
# behind the glass eight sided boxes of light, two over each other on a bronze pole from floor to ceiling, and a tall six sided stand of bronze with shelves; a table on one foot with colored crystals on it, black tracks with many small lamps, and at the far end a wall of yellow, green and orange. The long side is glass only near the corner.
import math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent)); import parts as P, stores as ST, cases as C, fronts as S
from parts import At
ROOM, Q = C.begin('swarovski', None, 3.5, 31, [-0.55, 0.85], sides=[((-1.66, 0), (-1.66, 2.4), 3.2)]); H = ROOM['h']; X0, X1, D, W = -1.66, 2.05, 12.51, -2.37; LOOKS = [dict(id='ice', suits=['jeweler'], nameInk='#26304a')]
SIZES = dict(tablet_stand=(0.26, 0.2, 0.34), mirror_table=(0.24, 0.16, 0.38), stool_counter=(0.46, 0.48, 0.92), box_gift=(0.09, 0.09, 0.07))
GEMS = [('ware_ear_gem', None, None, C.SILVER), ('show_ring_gem', 'Ring with a clear crystal', 99, C.SILVER), ('ware_chain', None, None, C.SILVER), ('show_bracelet', 'Crystal tennis bracelet', 179, C.SILVER), ('ware_ear_drop', None, None, C.ROSE), ('show_ring_halo', 'Halo ring with crystals', 129, C.ROSE), ('ware_ear_stud', None, None, C.SILVER), ('show_bangle', 'Bangle with one crystal', 149, C.ROSE)]


def build(K):
    f = P.fixtures(K); P.ghosts(K, SIZES); m = C.mats(K, body=K.paint('#c3cfe9', 0.42, name='ice'), trim=K.paint('#8b7f6a', 0.34, 0.9, name='bronze'), deck=C.dye(K, 'plush', '#f4f6ff'), slide=K.paint('#d0daef', 0.4), wall=K.paint('#e3e8f0', 0.66, name='wall_ice'), pale=K.paint('#d3dcef', 0.42, name='pale'), blue=K.paint('#5e83bf', 0.46, name='blue'), lilac=K.paint('#bfc5ea', 0.5, name='lilac'), white=K.paint('#f1f3f8', 0.5, name='white'), floor=C.dye(K, 'concrete_floor', '#c9ccd1'))
    ST.shell(K, Q['P'], m['floor'], m['wall'], m['white'], [1, 2, 3, 4], H, m['trim'], 0.08); C.inner(K, Q, 5, m['wall'], [(0.0, 2.4, 0.0, H)], H)
    window(K, m); right(K, m, f); left(K, m); far(K, m, f); over(K, m, f); marks(K); C.finish(K, 0.04, staff=('#15171d', '#15171d'), light=0.65)
    K.cam('a', (-4.4, -3.4, 1.62), (1.4, 5.0, 1.25), 25); K.cam('b', (0.15, 0.7, 1.62), (0.3, 9.0, 1.3), 20); K.cam('c', (-1.0, 8.6, 1.62), (1.4, 1.0, 1.25), 20); K.cam('d', (-1.2, 6.2, 1.6), (2.05, 3.0, 1.35), 20)


def gem(K, A, c, m, skin, w=0.58, h=0.66, show=('show_bust_low', 'show_crystals'), tint=C.SILVER):      # one of the eight sided boxes of light: 0.40 deep, glass before it
    C.shrine(A, C.eight(0, c, w, h, 0.17), C.eight(0, c, w - 0.13, h - 0.13, 0.14), -0.20, 0.20, skin, skin, m['white'], skin, m['glass']); z = c - h / 2 + 0.066; A.box('led', -w / 2 + 0.24, -0.17, c + h / 2 - 0.074, w / 2 - 0.24, 0.12, c + h / 2 - 0.068, m['led'], 0); A.lamp('panel', 0, -0.03, c + h / 2 - 0.09, aim=(0, 0.02, z), lm=420, k=3900, w=0.14, d=0.14)
    if len(show) == 1: C.lay(A, show, -w / 2 + 0.17, w / 2 - 0.17, 0.02, z, tint, gap=0.01)
    else: A.put(show[0], -0.045, 0.06, z, solid=False, tint=tint); A.put(show[1], 0.06, -0.10, z, 172, 0.8, solid=False, tint=tint)


def window(K, m):
    for x, h, skins in ((-1.02, 205, ('white', 'white')), (1.36, 170, ('pale', 'blue'))):      # two poles, two boxes on each
        A = At(K, x, 0.62, h); A.turn('pole', [[0.028, 0.0], [0.028, H]], 0, 0.0, 0, m['trim'], 14); A.turn('foot', [[0.0, 0.022], [0.19, 0.020], [0.20, 0.0]][::-1], 0, 0, 0, m['trim'], 28); A.turn('cap', [[0.10, H - 0.02], [0.10, H]], 0, 0, 0, m['trim'], 20); gem(K, A, 1.66, m, m[skins[0]]); gem(K, A, 0.98, m, m[skins[1]], show=('show_cones',), tint=C.ROSE); A.block(-0.30, -0.2, 0.30, 0.2, 2.0)
    A = At(K, -1.22, 1.72, 90); w, z1 = 1.02, 2.62      # the six sided stand: two bent frames, four shelves of white glass between them
    for b in (-0.20, 0.20): A.pipe('frame', [(-w / 2 + 0.16, b, 0.0), (-w / 2, b, 0.42), (-w / 2, b, z1 - 0.46), (-w / 2 + 0.24, b, z1), (w / 2 - 0.24, b, z1), (w / 2, b, z1 - 0.46), (w / 2, b, 0.42), (w / 2 - 0.16, b, 0.0)], 0.022, m['trim'], 6, 1)
    for i, z in enumerate((0.42, 0.92, 1.42, 1.94)): A.box('shelf', -w / 2, -0.20, z - 0.02, w / 2, 0.20, z, m['white'], 0.002, 0); A.box('edge', -w / 2, -0.212, z - 0.03, w / 2, -0.196, z + 0.004, m['trim'], 0.001, 0); C.lay(A, [['show_bangles', 'show_bust_low', 'show_cuffs'], ['show_bust_stones', 'show_crystals', 'show_bust'], ['show_bust_layers', 'show_ears', 'show_bust_tear'], ['show_bust_low', 'show_crystals', 'show_cones']][i], -w / 2 + 0.05, w / 2 - 0.05, 0.0, z, (C.SILVER, C.ROSE, C.SILVER, C.GOLD)[i])
    A.block(-w / 2, -0.21, w / 2, 0.21, 2.4)


def bay(K, A, a, m, k, id=None, w=1.06, h=2.30, d=0.36):      # a bay with a cut head: drawers, a shelf at the height of the hand with what one can take, two more above it
    B = A.at(a, -d); O, I = C.eight(0, h / 2, w, h, 0.24, 0), C.eight(0, 0.90 + (h - 0.96) / 2, w - 0.12, h - 0.96, 0.20, 0); C.shrine(B, O, I, 0.0, d, m['pale'], m['blue'], m['lilac'])
    for i in range(2):
        for j in range(2): x0 = -w / 2 + 0.05 + (w - 0.10) / 2 * i; z0 = 0.10 + 0.38 * j; B.box('drawer', x0 + 0.004, -0.014, z0 + 0.004, x0 + (w - 0.10) / 2 - 0.004, 0.0, z0 + 0.376, m['pale'], 0.004, 0); B.box('pull', x0 + (w - 0.10) / 4 - 0.03, -0.026, z0 + 0.300, x0 + (w - 0.10) / 4 + 0.03, -0.012, z0 + 0.312, m['trim'], 0.002, 0)
    B.box('desk', -w / 2 + 0.055, -0.03, 0.876, w / 2 - 0.055, d - 0.02, 0.902, m['white'], 0.003, 0)
    for i, z in enumerate((1.32, 1.72)): B.box('shelf', -w / 2 + 0.06, 0.05, z - 0.018, w / 2 - 0.06, d - 0.012, z, m['white'], 0.002, 0); B.box('led', -w / 2 + 0.09, 0.07, z - 0.024, w / 2 - 0.09, 0.08, z - 0.018, m['led'], 0)
    for i, z in enumerate((0.902, 1.32, 1.72)): C.lay(B, [['show_bust_stones', 'show_crystals', 'show_bust'], ['show_bust_low', 'show_bangles', 'show_bust_low'], ['show_bust_tear', 'show_crystals', 'show_bust_layers'], ['show_ears', 'show_bust_low', 'show_cuffs']][(k + i) % 4], -w / 2 + 0.09, w / 2 - 0.09, 0.24, z, (C.SILVER, C.ROSE)[(k + i) % 2], fit=0.36)
    B.lamp('panel', 0, 0.06, h - 0.10, aim=(0, d * 0.8, 0.95), lm=520, k=3900, w=0.05, d=0.05); B.lamp('panel', 0, 0.02, 1.30, aim=(0, d * 0.7, 0.90), lm=260, k=3900, w=0.05, d=0.05)
    if id: C.goods(B, id, -w / 2 + 0.12, w / 2 - 0.12, 0.07, 0.903, C.trinkets(k * 2, 5, 1.0, None, GEMS), sort='shelf')
    B.block(-w / 2, 0, w / 2, d, h)


def right(K, m, f):      # along the right wall, from the front to the back
    A = At(K, X1, 0, 270)
    for i, v in enumerate((1.95, 3.03)): bay(K, A, -v, m, i, 'A%d' % i)
    B = A.at(-4.06, -0.10); q = C.eight(0, 1.12, 0.76, 2.14, 0.17, 0); C.shrine(B, C.eight(0, 1.12, 0.86, 2.24, 0.20, 0), q, 0.0, 0.10, m['pale'], m['blue'], m['white']); B.quad('mirror', [(x, 0.05, z) for x, z in q], m['mirror']); v = B.p(0, 0.045, 1.35); K.mark('mirror', v.x, v.y, v.z, B.deg(180), w=0.70, hh=2.0)
    E = At(K, X1 - 0.56, 0, 270); C.case(E, -6.15, -4.70, m, C.LOW[1], z=1.02, deep=0.54, glass=0.20, drawers=3, tint=C.SILVER, lm=300); C.goods(E, 'B', -6.05, -4.80, 0.13, 0.821, C.trinkets(1, 5, 1.0, None, GEMS)); gem(K, A.at(-5.42, -0.20), 1.72, m, m['pale'], 0.74, 0.98)
    C.screen(A, -7.05, 1.42, 0.92, 1.96, m, 0, 'ad:stones', m['trim'], 1.5); A.lamp('panel', -7.05, -0.10, 1.4, lm=700, k=5200, w=0.9, d=1.8, aim=(-7.05, -2, 1.2)); bay(K, A, -8.35, m, 2, 'A2'); bay(K, A, -9.45, m, 3, 'A3'); P.exit_sign(At(K, 0, 0.02, 0), f, -0.15, 3.36)


def left(K, m):      # an island near the glass, a table on one foot, and the counter one pays at
    A = At(K, -1.02, 0, 90); C.run(A, 4.05, 6.35, m, 'I', 1.2, 0, 1.0, C.SILVER, pool=GEMS, z=1.0, deep=0.56, glass=0.20, toe=0.08)
    B = At(K, 0.0, 3.50, 180); r = K.rnd; B.turn('foot', [[0.0, 0.0], [0.30, 0.0], [0.30, 0.016], [0.10, 0.030], [0.085, 0.10], [0.085, 0.86]], 0, 0, 0, m['trim'], 28); B.turn('top', [[0.0, 0.86], [0.50, 0.86], [0.52, 0.875], [0.52, 0.895], [0.50, 0.91], [0.0, 0.91]], 0, 0, 0, m['white'], 40); B.block(-0.5, -0.5, 0.5, 0.5, 0.91)
    for i in range(16):      # colored crystals big and small on it, as if fruit had been poured out
        a = i * 2.4; q = 0.42 * math.sqrt((i + 0.5) / 16); c = ('#f2b21e', '#e8622a', '#7fb52c', '#f0d23a', '#e04f6a')[i % 5]; n = 6 + i % 3; s = r.uniform(0.028, 0.055); B.turn('stone', [[0.0, 0.0], [s, s * 0.55], [s * 0.94, s * 1.05], [s * 0.5, s * 1.35], [0.0, s * 1.38]], q * math.cos(a), 0.06 + q * math.sin(a) * 0.8, 0.911, K.paint(c, 0.06, name='stone%d' % (i % 5)), n, smooth=5)
    C.goods(B.at(0, -0.40), 'T', -0.26, 0.26, 0.02, 0.911, C.trinkets(4, 3, 1.0, None, GEMS), sort='table', stand=0.50)
    E = At(K, 0, 8.9, 180); C.run(E, -2.30, -0.45, m, 'P', 1.85, 3, 1.0, C.ROSE, pool=GEMS, z=1.0, deep=0.60, glass=0.16, toe=0.08); C.pay(K, E, -0.78, 1.0, 0.98)
    G = C.side(K, Q, 3); bay(K, G, G.long - 0.75, m, 1, None)


def far(K, m, f):      # the wall at the end: tall fields of yellow, green and orange, shelves of white boxes before them
    B = C.side(K, Q, 2); w = 0.5
    for i, q in enumerate(('#f2c22e', '#6fae3a', '#f08a2c', '#ef9fb0', '#f2c22e')): B.box('field', 0.55 + w * i, -0.05 - 0.02 * (i % 2), 0.55, 0.55 + w * (i + 1) - 0.01, 0, 2.55 - 0.18 * (i % 2), K.paint(q, 0.45, name='field%d' % i), 0.004, 2)
    for z in (0.95, 1.40, 1.85): B.box('shelf', 0.55, -0.30, z - 0.022, 3.05, -0.05, z, m['white'], 0.002, 0); C.lay(B, ['show_crystals', 'show_bust_low', 'show_box', 'show_bangles', 'show_crystals', 'show_bust_stones', 'show_box', 'show_ears'], 0.62, 2.98, -0.18, z, C.SILVER)
    P.door(B, 3.45, 4.25, 2.15, m['wall'], m['trim'], frame=m['wall'], rows=((0.03, 0.97),))


def over(K, m, f):
    L = lambda *q: [(t, (x, y, z), 1.0) for t, x, y, z in q]
    C.heads(K, (-1.05, 0.9), (-1.05, 6.4), H - 0.10, L((0.06, -1.0, 0.62, 1.5), (0.20, -1.2, 1.7, 1.2), (0.62, -1.3, 4.6, 0.9), (0.90, -1.3, 5.9, 0.9)), m, 1500, 3600, 40, H); C.heads(K, (0.30, 1.2), (0.30, 6.4), H - 0.10, L((0.10, 1.36, 0.62, 1.4), (0.28, 2.0, 2.0, 1.2), (0.44, 0.0, 3.50, 0.9), (0.60, 2.0, 3.2, 1.2), (0.78, 2.0, 5.4, 1.2), (0.95, 2.0, 7.0, 1.4)), m, 1500, 3600, 40, H); C.heads(K, (-0.4, 7.4), (-0.4, 11.4), H - 0.10, L((0.05, 1.9, 8.4, 1.2), (0.25, 1.9, 9.5, 1.2), (0.5, -1.2, 9.0, 0.9), (0.75, -0.6, 12.4, 1.4), (0.97, 0.9, 12.4, 1.4)), m, 1500, 3600, 42, H)
    C.cans(K, [(x, y) for y in (1.6, 4.4, 7.2, 10.2) for x in (-0.55, 1.15)], H, m, 1000, 3600, 80); P.sprinkler(K, f, -0.3, 2.9, H); P.sprinkler(K, f, 0.2, 8.3, H); P.camera(K, f, 1.6, 0.4, H)


def marks(K):
    C.ways(K, [(0.15, 0), (0.15, 1.6), (-0.95, 2.7), (-0.85, 3.8), (0.0, 4.6), (0.6, 5.0), (0.6, 7.4), (0.75, 8.6), (0.75, 10.4)], [(0.15, 1.6), (1.08, 2.4), (1.08, 4.2), (0.6, 5.0)]); C.staff_way(K, [(-1.5, 9.9), (-1.5, 11.2), (0.2, 11.4), (0.75, 10.4)], [(0.6, 7.4), (-1.9, 7.6)]); C.clerk(K, 0.9, 7.6, 200)
    for x, y, h in ((0.9, 2.5, 90), (-0.3, 5.3, 270), (0.8, 9.2, 90)): K.mark('idle', x, y, 0, h, role='stand')
