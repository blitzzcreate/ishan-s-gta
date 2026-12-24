# A jeweler for engagement rings on a corner plot that stands on its tip, after a photograph: walls of deep blue under a white ceiling, a floor of pale striped travertine, honey oak. On the left behind the entrance an alcove of cream with slim posts of oak and a picture, on the right wall white floating shelves with vases and small boxes of glass round a tall lit screen, the name above it;
# before that a long line of glass cases on oak; near the entrance an oak table with arched legs that carries a glass case, two cream stools with brass legs before it; behind the front glass a second one over a white chest of six drawers; in the right corner on a dark blue carpet a place to choose stones: a desk, chairs, a microscope, white paper lamps two over each other.
import math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent)); import parts as P, stores as ST, cases as C, fronts as S
from parts import At
ROOM, Q = C.begin('blue_nile', None, 3.6, 43, [-1.30, 1.20]); H = ROOM['h']; LOOKS = [dict(id='navy', suits=['jeweler'], seat='#93a1ae', wood='#6d4c33', nameInk='#f4efe4')]
SIZES = dict(tablet_stand=(0.26, 0.2, 0.34), stool_counter=(0.46, 0.48, 0.92), box_gift=(0.09, 0.09, 0.07), orchid=(0.3, 0.3, 0.6))
STONES = [('show_ring_gem', 'Solitaire ring, one carat', 4200, C.SILVER), ('show_ring_halo', 'Halo ring', 3650, C.SILVER), ('show_ring', 'Classic wedding band', 480, C.GOLD), ('ware_ear_gem', None, None, C.SILVER), ('show_bracelet', 'Tennis bracelet, two carats', 2900, C.SILVER), ('ware_chain', None, None, C.SILVER), ('show_ring', 'Platinum band', 890, C.SILVER), ('ware_ear_stud', None, None, C.SILVER)]


def build(K):
    f = P.fixtures(K); P.ghosts(K, SIZES); m = C.mats(K, body=C.dye(K, 'wood_oak', '#e0b07c', rough=0.85), trim=C.dye(K, 'wood_oak', '#b98a56', rough=0.8), deck=C.dye(K, 'plush', '#3b4a6b'), slide=K.paint('#22304f', 0.5, name='slide'), navy=C.dye(K, 'linen', '#33486f'), cream=K.paint('#efe3d6', 0.62, name='cream'), floor=C.dye(K, 'travertine', '#f3e8d6', rough=0.6), rug=C.dye(K, 'carpet', '#3a4864'), wash=C.dye(K, 'wood_oak', '#efe9e0', rough=0.9), white=K.paint('#f4f1ec', 0.55, name='white'), wool=C.dye(K, 'plush', '#f2ebdf'))
    ST.shell(K, Q['P'], m['floor'], m['navy'], m['white'], Q['closed'], H, m['white'], 0.12); L, R = C.side(K, Q, 3), C.side(K, Q, 2)
    alcove(K, m, L, 4.35, 7.35, 'ad:bracelets'); shelves(K, m, R, f); desk(K, m, R); tables(K, m); over(K, m, f); marks(K, R)
    C.column(K, 3.33, 0.34, 0.50, 0.50, H, C.dye(K, 'concrete_wall', '#a68f6c', rough=1.0))      # (a pillar of bare concrete stands at the corner, right behind the glass)
    C.finish(K, 0.04, staff=('#22304d', '#1c2230'), light=1.3)
    K.cam('a', (-3.6, -4.4, 1.62), (1.6, 5.4, 1.35), 24); K.cam('b', (-0.4, 1.4, 1.62), (-0.6, 8.4, 1.4), 20); K.cam('c', (-3.6, 3.6, 1.62), (4.6, 3.4, 1.2), 21); K.cam('d', (1.6, 6.0, 1.62), (-3.4, 2.4, 1.1), 21)


def frame_of(A, a0, a1, z0, z1, m, t=0.055, d=0.06, rail=None):      # slim posts and rails of oak before a field of cream
    A.quad('field', [(a0, -0.012, 0), (a1, -0.012, 0), (a1, -0.012, z1), (a0, -0.012, z1)], m['cream']); [A.box('post', a, -d, 0, a + t, -0.01, z1, m['trim'], 0.003, 2) for a in (a0 + 0.32, a1 - 0.32 - t)]; A.box('rail', a0, -d - 0.004, rail or z0, a1, -0.01, (rail or z0) + t, m['trim'], 0.003, 0); A.box('skirt', a0 + 0.32 + t, -0.03, 0, a1 - 0.32 - t, -0.01, 0.13, m['white'], 0.003, 0)


def paper_lamps(K, x, y, z, m):      # two flat lamps of white paper, one over the other
    g = K.glow('#ffe9dc', 1.5); A = At(K, x, y)
    for i, (r, h) in enumerate(((0.20, 0.17), (0.17, 0.15))): A.turn('dome', [[0.02, z + 0.19 * i - h / 2]] + [[r * math.sin(t) ** 0.7, z + 0.19 * i - h / 2 * math.cos(t)] for t in (0.35 + (math.pi - 0.7) * j / 8 for j in range(9))] + [[0.02, z + 0.19 * i + h / 2]], 0, 0, 0, g, 24)
    K.pipe('cord', [(x, y, z + 0.27), (x, y, H)], 0.003, m['trim'], 5, res=1); K.lamp('bulb', x, y, z - 0.02, lm=700, k=3000, r=0.17)


def alcove(K, m, A, a0, a1, pic):      # the cream alcove on the left
    frame_of(A, a0, a1, 2.02, 2.62, m); C.framed(A, (a0 + a1) / 2 - 0.05, 1.32, 1.22, 1.06, m, m['trim'], b=-0.012, pic=pic, deep=0.03, wide=0.03); A.box('rug', a0 + 0.1, -1.5, 0.0, a1 - 0.1, -0.02, 0.010, m['rug'], 0.003); x, y = A.xy((a0 + a1) / 2 - 0.3, -0.85); paper_lamps(K, x, y, 1.92, m); A.put('armchair', a0 + 0.95, -0.85, 0.01, 190); T = A.at((a0 + a1) / 2, -0.75); T.turn('table', [[0.0, 0.0], [0.13, 0.0], [0.13, 0.02], [0.02, 0.03], [0.02, 0.48], [0.20, 0.485], [0.20, 0.505], [0.0, 0.505]], 0, 0, 0, m['brass'], 24)
    C.framed(A, 2.2, 1.36, 0.80, 1.80, m, m['trim'], pic='mirror', deep=0.03)


def shelves(K, m, A, f):      # the wall with the floating shelves, the screen and the name; the line of cases before it
    A.box('panel', 0.18, -0.02, 0.95, 4.50, 0, 2.58, m['navy'], 0.004, 2); C.name(A, 2.30, 2.86, 2.1, 0.42, -0.012); C.screen(A, 2.30, 1.72, 0.98, 1.72, m, -0.02, 'ad:pearls', m['trim'], 1.3, wide=0.02); A.lamp('panel', 2.30, -0.10, 1.7, lm=700, k=5200, w=0.9, d=1.6, aim=(2.30, -2, 1.2))
    def shelf(a, z, w, things): A.box('shelf', a - w / 2, -0.24, z - 0.055, a + w / 2, -0.02, z, m['white'], 0.004, 0); [A.put(n, a + d, -0.13, z, 180 + 9 * d, s, solid=False, **k) for n, d, s, k in things]
    def cabinet(a, z, w, h, show, tint): B = A.at(a, -0.13); C.box_of_glass(B, -w / 2, w / 2, z, z + h, 0.22, dict(m, trim=m['white']), b=-0.11, back=None, t=0.012, led=1, lm=120); B.box('bottom', -w / 2, -0.11, z - 0.012, w / 2, 0.11, z, m['white'], 0.002, 0); C.lay(B, show, -w / 2 + 0.01, w / 2 - 0.01, 0.0, z + 0.001, tint, gap=0.01, fit=h)
    shelf(0.62, 2.02, 0.80, [('vase_a', -0.24, 0.7, {}), ('vase_c', -0.02, 0.7, {}), ('succulent', 0.22, 0.8, {})]); shelf(1.25, 1.62, 0.72, [('vase_small', -0.2, 0.9, {}), ('books_stack', 0.10, 0.8, {})]); shelf(1.05, 1.22, 0.86, [('plant_small_b', -0.28, 0.8, {}), ('vase_b', 0.02, 0.6, {}), ('vase_d', 0.27, 0.6, {})]); cabinet(0.42, 1.20, 0.34, 0.60, ['show_bust'], C.SILVER); cabinet(1.28, 1.72, 0.32, 0.56, ['show_bust_stones'], C.GOLD)
    shelf(3.95, 2.05, 0.86, [('vase_e', -0.27, 0.7, {}), ('vase_a', 0.0, 0.6, {}), ('plant_small_d', 0.27, 0.9, {})]); shelf(3.42, 1.22, 0.80, [('succulent', -0.26, 0.8, {}), ('vase_d', 0.0, 0.7, {}), ('vase_small', 0.26, 0.8, {})]); cabinet(3.20, 1.60, 0.32, 0.64, ['show_bust_layers'], C.GOLD); cabinet(3.78, 1.56, 0.34, 0.26, ['show_bust_low'], C.SILVER); cabinet(4.26, 1.20, 0.36, 0.60, ['show_bust_tear'], C.SILVER)
    E = A.at(0, -1.85); C.run(E, 1.5, 4.5, m, 'N', 1.5, 0, 1.0, C.SILVER, clerk_at=1.05, pool=STONES, z=1.02, deep=0.58, glass=0.17, toe=0.08); [E.box('door', 1.5 + 0.6 * i + 0.004, 0.004, 0.10, 1.5 + 0.6 * (i + 1) - 0.004, 0.012, 0.82, m['body'], 0.002, 2) for i in range(5)]; C.pay(K, E, 4.15, 1.02, 1.05)


def desk(K, m, A):      # the corner where one chooses a stone, at the right end of that wall
    a0, a1 = 4.95, 8.85; frame_of(A, a0, a1, 2.02, 2.62, m); A.box('band', a0, -0.03, 2.075, a1, -0.012, 2.62, m['white'], 0.002, 0); n = 34; [A.box('rib', a0 + (a1 - a0) * i / n + 0.012, -0.044, 2.09, a0 + (a1 - a0) * (i + 1) / n - 0.012, -0.03, 2.60, m['cream'], 0.006, 2) for i in range(n)]; A.box('rug', a0, -2.05, 0.0, a1 - 0.35, -0.02, 0.010, m['rug'], 0.003)
    C.screen(A, 6.05, 1.36, 1.15, 0.70, m, -0.012, 'ad:stones', m['trim'], 1.2, wide=0.02); C.framed(A, 7.75, 1.40, 1.30, 1.20, m, m['trim'], b=-0.012, pic='ad:box', deep=0.03, wide=0.025); T = A.at(7.05, -1.05); T.box('top', -0.95, -0.38, 0.715, 0.95, 0.38, 0.76, m['body'], 0.005, 0); [T.box('end', a, -0.36, 0.01, a + 0.07, 0.36, 0.715, m['body'], 0.004, 2) for a in (-0.93, 0.86)]; T.block(-0.95, -0.38, 0.95, 0.38, 0.76); x, y = A.xy(7.3, -1.05); paper_lamps(K, x, y, 1.72, m)
    for i, a in enumerate((-0.40, 0.42)): T.put('chair_shell', a, -0.72, 0.01, 0 + 5 * i); x, y = T.xy(a, -0.72); K.mark('seat', x, y, 0.44, T.deg(0), sort='chair', role='client', id='S%d' % i, at=T.xy(a, -1.28))
    x, y = T.xy(-0.62, 0.72); K.mark('stand', x, y, 0, T.deg(170), role='clerk', at_seat='S0')
    T.put('chair_shell', 0.0, 0.66, 0.01, 184); microscope(T.at(-0.62, 0.02), m); C.goods(T.at(0, -0.38), 'D', -0.30, 0.34, 0.20, 0.761, [STONES[0], STONES[1], STONES[2]], sort='table', stand=0.5); T.put('show_box', 0.62, 0.08, 0.761, 200, solid=False)


def microscope(A, m): z = 0.76; A.box('foot', -0.07, -0.09, z, 0.07, 0.09, z + 0.03, m['dark'], 0.006); A.box('arm', -0.018, 0.04, z + 0.03, 0.018, 0.075, z + 0.26, m['dark'], 0.005); A.box('stage', -0.055, -0.06, z + 0.09, 0.055, 0.04, z + 0.10, m['steel'], 0.002); A.pipe('tube', [(0, -0.02, z + 0.13), (0, -0.02, z + 0.27)], 0.022, m['white'], 10, 1); [A.pipe('eye', [(s * 0.02, -0.02, z + 0.25), (s * 0.028, -0.10, z + 0.33)], 0.013, m['dark'], 8, 1) for s in (-1, 1)]; A.turn('knob', [[0.0, 0.0], [0.018, 0.0], [0.018, 0.02], [0.0, 0.02]], 0.03, 0.055, z + 0.15, m['steel'], 10, 1)


def oak_table(A, w, d, h, m, legs=0.075):      # an oak table whose legs run into its apron in an arch
    n = 8; x0, x1, y0, y1, r = -w / 2, w / 2, -d / 2, d / 2, 0.17; A.box('top', x0 - 0.02, y0 - 0.02, h - 0.055, x1 + 0.02, y1 + 0.02, h, m['body'], 0.005, 0)
    for b, s in ((y0 + 0.02, 1), (y1 - 0.02, -1)):
        q = [(x0, 0.0), (x0 + legs, 0.0)] + [(x0 + legs + r - r * math.cos(math.pi / 2 * i / n), h - 0.13 - r + r * math.sin(math.pi / 2 * i / n)) for i in range(n + 1)]; q2 = [(-x, z) for x, z in reversed(q)]; O = q + q2 + [(x1, h - 0.055), (x0, h - 0.055)]
        A.mesh('arch', [(x, b, z) for x, z in O] + [(x, b + s * 0.06, z) for x, z in O], [tuple(range(len(O))) if s > 0 else tuple(reversed(range(len(O)))), tuple(reversed(range(len(O), 2 * len(O)))) if s > 0 else tuple(range(len(O), 2 * len(O)))] + [((i + 1) % len(O), i, len(O) + i, len(O) + (i + 1) % len(O)) if s > 0 else (i, (i + 1) % len(O), len(O) + (i + 1) % len(O), len(O) + i) for i in range(len(O))], m['body'], grain=2)
    [A.box('side', a, y0 + 0.08, h - 0.16, a + 0.05, y1 - 0.08, h - 0.055, m['body'], 0.003, 1) for a in (x0 + 0.02, x1 - 0.07)]; A.block(x0, y0, x1, y1, h + 0.2)


def tables(K, m):
    A = At(K, -2.55, 3.55, 180); oak_table(A, 2.2, 0.86, 0.86, m); A.box('core', -0.72, -0.16, 0, 0.92, 0.34, 0.80, m['body'], 0.004, 2); B = A.at(0, -0.40); C.box_of_glass(B, -1.04, 1.04, 0.865, 1.04, 0.80, m, lm=300); B.box('deck', -1.035, 0.005, 0.860, 1.035, 0.795, 0.866, m['deck'], 0.001, 0); C.lay(B, ['show_ringline', 'show_rings', 'show_bracelet', 'show_ringline', 'show_bands', 'show_cones', 'show_rings'], -1.0, 1.0, 0.52, 0.867, C.SILVER, fit=0.17); C.goods(B, 'T', 0.22, 0.94, 0.18, 0.867, C.trinkets(2, 4, 1.0, None, STONES), stand=0.50)
    for i, a in enumerate((-0.72, -0.10)): A.put(C.again(K, 'stool_counter', 'bn_stool', seat=C.dye(K, 'plush', '#efe8db'), metal='#c9a052'), a, -0.74, 0, 4 - 8 * i)
    A = At(K, 2.05, 0.95, 180); oak_table(A, 2.0, 0.70, 0.86, m); B = A.at(0, -0.33); C.box_of_glass(B, -0.96, 0.96, 0.865, 1.06, 0.66, m, lm=300, back='glass'); B.box('deck', -0.955, 0.005, 0.860, 0.955, 0.655, 0.866, m['deck'], 0.001, 0); C.lay(B, ['show_bust_low', 'show_rings', 'show_cones', 'show_bands', 'show_bust_low'], -0.9, 0.9, 0.20, 0.867, C.SILVER, fit=0.19); C.lay(B, ['show_ringline', 'show_bracelet', 'show_box', 'show_ringline'], -0.8, 0.8, 0.50, 0.867, C.GOLD, fit=0.19)
    A.box('chest', -0.84, -0.20, 0.05, 0.84, 0.26, 0.76, m['wash'], 0.005, 0); A.box('toe', -0.80, -0.16, 0, 0.80, 0.22, 0.05, m['dark'], 0); C.drawers(A, -0.83, 0.83, 0.07, 0.75, -0.20, m, m['wash'], 3, 2, m['brass']); C.drawers(A.at(0, 0, 0), -0.83, 0.83, 0.07, 0.75, -0.26, m, m['wash'], 3, 2, m['brass'])


def over(K, m, f):
    C.cans(K, [(-3.6, 2.0), (-1.8, 1.6), (0.0, 1.6), (1.6, 2.6), (3.2, 1.6), (-4.4, 3.4), (-2.6, 3.4), (-0.8, 3.6), (1.0, 4.2), (2.8, 3.6), (4.2, 2.6), (-3.2, 4.8), (-1.4, 5.2), (0.4, 5.6), (-1.6, 6.8), (-0.4, 7.2)], H, m, 900, 3500, 74); A = C.side(K, Q, 2); [A.lamp('spot', a, -0.9, H - 0.04, aim=(a, 0, 1.7), lm=700, k=3400, deg=54, soft=0.9, r=0.04) for a in (0.7, 2.3, 3.9, 6.9)]
    [P.sprinkler(K, f, x, y, H) for x, y in ((-2.2, 2.4), (1.6, 3.4), (-0.6, 6.2))]; P.camera(K, f, 0.9, 0.5, H); P.camera(K, f, -1.2, 7.6, H); P.smoke(K, f, 0.2, 4.4, H); P.vent(C.side(K, Q, 3), f, 1.0, 3.05, 0.6, 0.18)


def marks(K, A):
    p = lambda a, b: A.xy(a, b); C.ways(K, [(-0.05, 0), (-0.1, 1.8), (-0.4, 3.4), p(2.9, -2.6), p(1.6, -2.75), (-2.8, 4.9), (-4.4, 4.1), (-4.5, 3.0), (-4.1, 1.95), (-2.4, 1.75), (-0.1, 1.8)], [(-0.4, 3.4), p(5.2, -2.7), p(6.4, -2.35), p(7.5, -2.35)]); C.staff_way(K, [p(1.7, -0.8), p(5.35, -0.8), p(5.4, -2.7)], [p(5.35, -0.8), p(5.6, -0.36), p(6.43, -0.33)]); C.clerk(K, 0.85, 2.9, 190)
    for x, y, h in ((*p(2.2, -2.45), A.deg(0)), (-4.45, 3.4, 90), (1.3, 2.0, 180)): K.mark('idle', x, y, 0, h, role='stand')
