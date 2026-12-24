# The jeweler in the black steel box, after a photograph: walls of warm gray plaster, a white raft of ceiling between black strips with three tracks of black lamps, a floor of pale concrete. In the wall at the end two sage green recesses with round heads and between them a tall white picture of golden rings piled up;
# along the left wall a long counter of pale wood with a row of leaning boards and oval mirrors above it, a tall mirror with a round head, a black lounge chair between plants, and a pile of golden balls as high as a child; on the right a wall of rosy boards with the name in raised letters, a narrow bar with two black stools and a cluster of small white globes.
import math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent)); import parts as P, stores as ST, cases as C, fronts as S
from parts import At
ROOM, Q = C.begin('mejuri', 8.6, 3.6, 41, [0.80, 2.15]); H, W, D = ROOM['h'], 2.96, 8.6; LOOKS = [dict(id='sage', suits=['jeweler'], seat='#1d1d1f', wood='#1b1b1d', metal='#1a1a1c', tile='#2b2b2d', nameInk='#f3efe8')]
SIZES = dict(tablet_stand=(0.26, 0.2, 0.34), box_gift=(0.09, 0.09, 0.07), mirror_table=(0.24, 0.16, 0.38))
FINE = [('ware_ear_hoop', None, None, C.GOLD), ('show_ring', 'Thin gold ring', 118, C.GOLD), ('ware_chain', None, None, C.GOLD), ('ware_ear_stud', None, None, C.GOLD), ('show_ring_gem', 'Ring with a small diamond', 348, C.GOLD), ('show_bangle', 'Slim gold cuff', 298, C.GOLD), ('ware_ear_hoops', None, None, C.GOLD), ('ware_ear_pearl', None, None, C.GOLD), ('show_bracelet', 'Fine chain bracelet', 178, C.GOLD)]


def build(K):
    f = P.fixtures(K); P.ghosts(K, SIZES); m = C.mats(K, wood=C.dye(K, 'wood_oak', '#ecd5b8', rough=0.9), wall=K.paint('#e8e0d5', 0.72, name='plaster'), top=K.paint('#f4f1ec', 0.35, name='top'), sage=K.paint('#86ac84', 0.62, name='sage'), blush=K.paint('#eadbd0', 0.55, name='blush'), rosy=C.dye(K, 'wood_oak', '#d0bbac', rough=1.0), floor=C.dye(K, 'concrete_floor', '#d4d2cd'), night=K.paint('#121213', 0.8, name='night'), gold=K.paint('#e2b04a', 0.14, 1.0, name='gold'), silver=K.paint('#d6d8da', 0.2, 1.0, name='silver'))
    ST.shell(K, Q['P'], m['floor'], m['wall'], m['night'], [1, 2, 3], H, m['wall'], 0.09); T = At(K); T.box('raft', -1.55, 0.25, 3.12, 2.35, D - 0.45, 3.24, m['white'], 0.004); own(K, m)
    end(K, m, f); leftside(K, m); rightside(K, m, f); middle(K, m); over(K, m, f); marks(K); C.finish(K, 0.04, staff=('#e6ded0', '#1f1f22'), light=1.6)
    K.cam('a', (-0.34, -9.0, 2.2), (-0.55, 0.0, 2.0), 56); K.cam('b', (1.4, 0.7, 1.62), (-1.4, 6.0, 1.2), 20); K.cam('c', (-1.6, 7.7, 1.62), (1.4, 1.0, 1.2), 20); K.cam('d', (0.6, 3.0, 1.62), (-2.9, 5.6, 1.3), 22)


def own(K, m):      # the stands of this place: a slab with a round head and a disc on it, and pegs of several heights
    def arch(A, s=1.0): n = 10; q = [(-0.075 * s, 0.0), (0.075 * s, 0.0)] + [(0.075 * s * math.cos(math.pi * i / n), 0.225 * s + 0.075 * s * math.sin(math.pi * i / n)) for i in range(n + 1)]; A.mesh('arch', [(x, -0.012, z) for x, z in q] + [(x, 0.012, z) for x, z in q], [tuple(range(len(q))), tuple(reversed(range(len(q), 2 * len(q))))] + [((i + 1) % len(q), i, len(q) + i, len(q) + (i + 1) % len(q)) for i in range(len(q))], m['blush'], smooth=True); A.box('foot', -0.085 * s, -0.045, 0, 0.085 * s, 0.045, 0.012, m['blush'], 0.002); A.turn('disc', [[0.0, 0.0], [0.043 * s, 0.0], [0.043 * s, 0.018], [0.0, 0.018]], 0, -0.03, 0.222 * s, m['white'], 18, 1); A.pipe('chain', [(0.040 * s * math.cos(t), -0.034, 0.215 * s - 0.095 * s * max(0.0, math.sin(t))) for t in (math.pi * i / 8 for i in range(9))], 0.0014, m['gold'], 4, 1)
    def pegs(A): [(A.turn('peg', [[0.0, 0.0], [r, 0.0], [r, h - 0.004], [r - 0.004, h], [0.0, h]], x, y, 0, (m['blush'], m['white'], m['wood'])[i % 3], 14), A.pipe('ring', [(x + 0.010 * math.cos(t), y, h + 0.010 + 0.010 * math.sin(t)) for t in (math.tau * j / 8 for j in range(8))], 0.0016, m['gold'], 4, 1, cyclic=True)) for i, (x, y, r, h) in enumerate(((-0.075, 0.0, 0.028, 0.15), (0.0, -0.03, 0.030, 0.09), (0.07, 0.015, 0.026, 0.20)))]
    P.own(K, 'mj_arch', arch); P.own(K, 'mj_pegs', pegs)


def dress(A, a0, a1, b, z, k=0):      # stands in a loose row on a counter
    n = max(2, round((a1 - a0) / 0.46)); w = (a1 - a0) / n; r = A.K.rnd
    for i in range(n): A.put(('mj_arch', 'mj_pegs', 'show_box', 'mj_arch', 'mj_pegs', 'show_ears')[(i + k) % 6], a0 + w * (i + 0.5) + r.uniform(-0.04, 0.04), b + r.uniform(-0.03, 0.05), z, 180 + r.uniform(-12, 12), solid=False, **(dict(tint=C.GOLD) if (i + k) % 3 == 2 else {}))


def counter(K, A, a0, a1, m, id=None, z=0.96, deep=0.62, k=0):
    A.box('body', a0 + 0.01, 0.02, 0, a1 - 0.01, deep - 0.01, z - 0.04, m['wood'], 0.004, 2); A.box('top', a0, 0.0, z - 0.04, a1, deep, z, m['top'], 0.004, 0); A.block(a0, 0, a1, deep, z); dress(A, a0 + 0.1, a1 - 0.1, 0.40, z, k); n = max(1, round((a1 - a0) / 1.6)); w = (a1 - a0) / n
    if id: [C.goods(A, '%s%d' % (id, i), a0 + w * i + 0.18, a0 + w * (i + 1) - 0.18, 0.13, z, C.trinkets(i + k * 2, 5, 1.0, None, FINE), sort='table') for i in range(n)]


def end(K, m, f):      # the picture of rings is as tall as a person: one sees it from far down the hall
    B = C.side(K, Q, 2).at(0, -0.24); L = 2 * W; P.wall(B, 'end', 0, L, H, m['wall'], holes=[(0.38, 1.54, 0.0, 2.44, 'arch'), (4.38, 5.54, 0.0, 2.44, 'arch')], t=0.24); [B.quad('sage', [(a0, 0.232, 0), (a1, 0.232, 0), (a1, 0.232, 2.44), (a0, 0.232, 2.44)], m['sage']) for a0, a1 in ((0.38, 1.54), (4.38, 5.54))]; K.wall([(-W, D - 0.24), (W, D - 0.24)]); C.framed(B, W, 1.27, 2.30, 2.50, m, m['white'], pic='ad:rings', deep=0.02, wide=0.004); P.exit_sign(B, f, 0.96, 2.72); [B.lamp('spot', a, -0.9, H - 0.4, aim=(a, 0.1, 1.3), lm=700, k=3400, deg=50, soft=0.9, r=0.04) for a in (0.96, 4.96)]; B.lamp('spot', W, -1.3, H - 0.4, aim=(W, 0.0, 1.35), lm=1500, k=3600, deg=80, soft=0.9, r=0.06)


def leftside(K, m):
    A = At(K, -W + 0.62, 0, 90); counter(K, A, 3.7, 7.6, m, 'L', k=0); B = At(K, -W, 0, 90)      # (a = the room's y)
    for i in range(4): x = 4.25 + 0.62 * i; C2 = B.at(x, -0.14); C2.mesh('board', [(-0.26, 0.0, 1.12), (0.26, 0.0, 1.12), (0.26, 0.11, 1.62), (-0.26, 0.11, 1.62), (-0.26, 0.02, 1.12), (0.26, 0.02, 1.12), (0.26, 0.13, 1.62), (-0.26, 0.13, 1.62)], [(0, 1, 2, 3), (3, 2, 6, 7), (4, 0, 3, 7), (1, 5, 6, 2)], m['blush'] if i % 2 else m['wood'])
    B.box('ledge', 3.94, -0.17, 1.09, 6.42, 0, 1.12, m['wood'], 0.003, 0)
    for i in range(3): a = 4.56 + 0.62 * i; n = 20; q = [(a + 0.085 * math.cos(math.tau * j / n), -0.155, 1.40 + 0.30 * math.sin(math.tau * j / n)) for j in range(n)]; B.quad('oval', q, m['mirror']); B.mesh('oval_edge', q + [(x + (x - a) * 0.09, y + 0.012, 1.40 + (z - 1.40) * 1.03) for x, y, z in q], [((j + 1) % n, j, n + j, n + (j + 1) % n) for j in range(n)], m['sage'], smooth=True)
    v = B.p(5.18, -0.16, 1.40); K.mark('mirror', v.x, v.y, v.z, B.deg(180), w=0.5, hh=0.6); C.screen(B, 7.10, 1.62, 0.52, 0.92, m, 0, 'ad:hoops', m['black'], 0.8); B.box('rod', 4.2, -0.62, 2.10, 6.2, -0.595, 2.125, K.glow('#ffffff', 3.0), 0.004, 0); B.lamp('panel', 5.2, -0.6, 2.09, lm=1500, k=3600, w=0.03, d=2.0); [B.pipe('cord', [(a, -0.608, 2.12), (a, -0.608, H)], 0.002, m['black'], 4, 1) for a in (4.3, 6.1)]
    n = 14; w, z1 = 0.62, 2.12; q = [(-w / 2, 0.06), (w / 2, 0.06)] + [(w / 2 * math.cos(math.pi * i / n), z1 - w / 2 + w / 2 * math.sin(math.pi * i / n)) for i in range(n + 1)]; M = B.at(2.95, 0); O = [(x * 1.06, 0.03 + (z - 0.03) * 1.012) for x, z in q]; k = len(q); M.quad('mirror', [(x, -0.035, z) for x, z in q], m['mirror']); M.mesh('mirror_edge', [(x, -0.036, z) for x, z in q] + [(x, -0.036, z) for x, z in O] + [(x, 0.0, z) for x, z in O], [(k + i, k + (i + 1) % k, (i + 1) % k, i) for i in range(k)] + [(2 * k + i, 2 * k + (i + 1) % k, k + (i + 1) % k, k + i) for i in range(k)], m['brass']); v = M.p(0, -0.04, 1.2); K.mark('mirror', v.x, v.y, v.z, M.deg(180), w=0.6, hh=2.0)
    K.put('chair_lounge', -2.32, 0.72, h=155); K.put('plant_rubber', -2.64, 2.15, h=20); K.put('plant_monstera', -2.4, 3.30, h=200, s=0.75)
    A = At(K, -1.22, 1.50, 180); z = 0.0      # the pile of golden balls, a silver crown on top
    for r in (0.185, 0.19, 0.185, 0.175): A.turn('ball', [[r * math.sin(t), z + r - r * math.cos(t)] for t in (0.32 + (math.pi - 0.64) * i / 10 for i in range(11))], 0, 0, 0, m['gold'], 24); z += 2 * r * 0.93
    A.turn('crown', [[0.14, z], [0.165, z + 0.02], [0.165, z + 0.12], [0.15, z + 0.12], [0.15, z + 0.02], [0.0, z + 0.02]], 0, 0, 0, m['silver'], 26); A.block(-0.18, -0.18, 0.18, 0.18, 1.5)


def rightside(K, m, f):
    A = At(K, W, 0, 270); L = [0.3, D - 0.28]; n = 52; w = (L[1] - L[0]) / n      # rosy boards, the name on them
    for i in range(n): A.box('board', -L[1] + w * i, -0.022, 0.09, -L[1] + w * (i + 1) - 0.004, 0, H, m['rosy'], 0.002, 2)
    C.name(A, -4.45, 1.64, 2.05, 0.36, -0.045); E = At(K, W - 0.50, 0, 270); E.box('bar', -4.1, 0, 1.00, -1.5, 0.47, 1.04, m['wood'], 0.004, 0); [E.box('leg', a, 0.03, 0, a + 0.05, 0.44, 1.0, m['wood'], 0.003, 2) for a in (-4.08, -1.57)]; E.block(-4.1, 0, -1.5, 0.47, 1.04); dress(E, -3.6, -2.0, 0.24, 1.04, 2); [K.put('stool_leather', W - 0.78, y, h=90 + d) for y, d in ((2.35, 4), (3.2, -5))]
    B = At(K, 1.42, 0, 270); counter(K, B, -7.4, -4.6, m, 'R', k=1); C.pay(K, B, -5.1, 0.96, 1.05); r = K.rnd
    g = P.own(K, 'mj_globe', lambda A: A.turn('dome', [[0.0, -0.085]] + [[0.085 * math.sin(a), -0.085 * math.cos(a)] for a in (math.pi * i / 7 for i in range(1, 7))] + [[0.0, 0.085]], 0, 0, 0, K.glow('#ffffff', 1.9), 14))
    for i in range(9): x, y, z = 1.72 + 0.16 * math.cos(i * 2.4) * math.sqrt(i / 2), 5.6 + 0.26 * math.sin(i * 2.4) * math.sqrt(i / 2), 2.05 + 0.13 * (i % 3); K.put(g, x, y, z, solid=False); K.pipe('cord', [(x, y, z + 0.08), (x, y, H)], 0.0016, m['white'], 4, res=1)
    K.lamp('bulb', 1.72, 5.6, 2.18, lm=1500, k=3500, r=0.22); K.put('plant_olive', 2.5, 7.95, h=70, s=0.85)


def middle(K, m):      # an island before the wall at the end, and a tall block nearer the window
    A = At(K, 0, 5.85, 180); counter(K, A, -1.05, 0.35, m, 'M', k=2, deep=0.80); A.put('mirror_table', 0.1, 0.55, 0.96, solid=False)
    for x, y, w, d, h, k in ((-0.72, 2.42, 0.56, 0.56, 0.90, 0), (0.02, 4.00, 1.0, 0.56, 0.86, 1)): T = At(K, x, y, 180 if k else 8); C.plinth(T, 0, 0, w, d, h, m['top'], 0.005); C.goods(T.at(0, -d / 2), 'P%d' % k, -w / 2 + 0.08, w / 2 - 0.08, 0.13, h, C.trinkets(3 + k, 3 + 2 * k, 1.0, None, FINE), sort='table') if k == 0 else C.lay(T, ['show_box', 'show_ringline', 'show_bangle', 'show_ears'], -w / 2 + 0.06, w / 2 - 0.06, -0.10, h, C.GOLD); dress(T, -w / 2 + 0.04, w / 2 - 0.04, 0.12, h, k)
    for x, w, k in ((-1.95, 0.94, 3), (-0.25, 0.94, 0)): T = At(K, x, 1.55, 180); C.plinth(T, 0, 0, w, 0.52, 0.52, m['top'], 0.005); dress(T, -w / 2 + 0.05, w / 2 - 0.05, -0.02, 0.52, k)      # two low ones right behind the glass


def over(K, m, f):
    z = 3.02; L = lambda *q: [(t, p, 1.0) for t, p in q]
    C.heads(K, (-1.05, 0.9), (-1.05, 7.8), z, L((0.05, (-1.22, 1.5, 0.9)), (0.14, (-1.95, 1.55, 0.6)), (0.40, (-2.6, 4.2, 1.0)), (0.55, (-2.6, 5.2, 1.0)), (0.72, (-2.6, 6.2, 1.0)), (0.86, (-2.6, 7.2, 1.0))), m, 1300, 3450, 40, 3.12)
    C.heads(K, (0.35, 0.9), (0.35, 7.8), z, L((0.06, (-0.25, 1.55, 0.6)), (0.18, (-0.72, 2.42, 0.95)), (0.34, (0.0, 4.0, 0.8)), (0.62, (-0.3, 6.2, 1.0)), (0.86, (-0.2, 8.3, 1.9)), (0.95, (0.8, 8.3, 1.5))), m, 1500, 3450, 42, 3.12)
    C.heads(K, (1.75, 0.9), (1.75, 7.8), z, L((0.08, (2.9, 2.2, 1.7)), (0.24, (2.9, 3.3, 1.4)), (0.40, (2.9, 4.45, 1.65)), (0.52, (1.6, 5.0, 0.95)), (0.68, (1.6, 6.0, 0.95)), (0.84, (1.6, 7.0, 0.95)), (0.97, (2.5, 7.9, 0.8))), m, 1300, 3450, 42, 3.12)
    P.sprinkler(K, f, -0.3, 2.4, 3.12); P.sprinkler(K, f, 1.0, 6.4, 3.12); P.camera(K, f, 0.2, 0.6, 3.12)


def marks(K):
    C.ways(K, [(1.48, 0), (1.35, 1.4), (0.85, 2.4), (0.88, 4.0), (0.88, 5.6), (0.88, 7.0), (0.3, 7.6), (-1.2, 7.6), (-1.6, 6.4), (-1.6, 4.4), (-1.1, 3.3), (0.88, 3.3)], [(1.35, 1.4), (1.42, 2.6), (1.42, 3.9)]); C.staff_way(K, [(2.50, 4.8), (2.50, 7.0)]); C.clerk(K, -0.3, 5.1, 190)
    for x, y, h in ((-1.6, 5.3, 270), (0.92, 4.6, 90), (0.3, 7.5, 0)): K.mark('idle', x, y, 0, h, role='stand')
