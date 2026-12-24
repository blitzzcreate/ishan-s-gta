# The jeweler from the beach behind white walls, after a photograph: a floor of pale oak, white plaster, everything that carries something of light oak. Along the left wall low chests of drawers and on them two tall open shelves lit from above, a screen between them; a doorway with a round head, sand colored tub chairs at a small table by the corner window, plants;
# the room bends round the corner into a second part with mirrors, blue gray armchairs and a vase on a post. Only the front, a strip of glass round its corner and one narrow window are open: the long side is a white wall, whatever the plan says of it.
import math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent)); import parts as P, stores as ST, cases as C, fronts as S
from parts import At
ROOM, Q = C.begin('gorjana', None, 3.3, 47, [0.0, 1.35], sides=[((2.33, 0.75), (2.33, 0.0), 2.9), ((3.35, 5.68), (2.45, 5.68), 2.4)]); H = ROOM['h']; X0, X1, Y1, X2, D = -2.72, 2.33, 5.68, 7.75, 8.96; LOOKS = [dict(id='sand', suits=['jeweler'], seat='#c9b092', wood='#a87f52', tile='#e9e2d6', nameInk='#b08a4e')]
SIZES = dict(tablet_stand=(0.26, 0.2, 0.34), mirror_table=(0.24, 0.16, 0.38), box_gift=(0.09, 0.09, 0.07), stool_counter=(0.46, 0.48, 0.92))
SHORE = [('ware_chain', None, None, C.GOLD), ('ware_ear_hoop', None, None, C.GOLD), ('show_ring', 'Slim gold ring', 48, C.GOLD), ('show_bracelet', 'Beaded gold bracelet', 65, C.GOLD), ('ware_ear_stud', None, None, C.GOLD), ('show_bangle', 'Gold cuff', 75, C.GOLD), ('ware_ear_pearl', None, None, C.GOLD), ('show_ring_gem', 'Ring with a small stone', 70, C.GOLD)]


def build(K):
    f = P.fixtures(K); P.ghosts(K, SIZES); m = C.mats(K, body=C.dye(K, 'wood_oak', '#e6c49a', rough=0.9), trim=K.paint('#c9a35c', 0.28, 1.0, name='gold_metal'), deck=C.dye(K, 'linen', '#f1e7d8'), slide=C.dye(K, 'wood_oak', '#e6c49a', rough=0.9), wall=K.paint('#f7f0e4', 0.72, name='wall'), oak=C.dye(K, 'wood_floor', '#ecd2ab', rough=0.75), stone=C.dye(K, 'travertine', '#efe3d0'))
    ST.shell(K, Q['P'], m['oak'], m['wall'], m['white'], [4, 5], H, m['white'], 0.10); C.inner(K, Q, 1, m['wall'], [(4.93, 5.67, 0.0, 2.9)], H); C.inner(K, Q, 2, m['wall'], [(4.40, 5.30, 0.0, 2.4)], H); C.inner(K, Q, 3, m['wall'], [], H)
    leftwall(K, m); back(K, m, f); arm(K, m, f); middle(K, m); over(K, m, f); marks(K); C.finish(K, 0.05, staff=('#f1ede4', '#5a748e'))
    K.cam('a', (2.6, -4.0, 1.62), (-1.6, 4.8, 1.3), 25); K.cam('b', (0.8, 0.8, 1.62), (-0.6, 8.0, 1.25), 19); K.cam('c', (-2.0, 7.4, 1.62), (4.6, 7.4, 1.25), 20); K.cam('d', (0.8, 6.6, 1.62), (-2.4, 2.4, 1.2), 20)


def chest(K, A, a0, a1, m, z=0.90, d=0.50, cols=None):      # low chests of drawers along a wall
    B = A.at(0, -d); n = cols or max(1, round((a1 - a0) / 0.85)); B.box('chest', a0, 0.018, 0.07, a1, d, z - 0.03, m['body'], 0.003, 0); B.box('toe', a0 + 0.02, 0.05, 0, a1 - 0.02, d, 0.07, m['body'], 0); B.box('top', a0 - 0.01, -0.012, z - 0.03, a1 + 0.01, d, z, m['body'], 0.004, 0); C.drawers(B, a0 + 0.01, a1 - 0.01, 0.08, z - 0.04, 0.018, m, m['body'], 3, n, m['trim']); B.block(a0, 0, a1, d, z); return B


def rack(K, A, a, m, k, w=1.35, z0=0.90, z1=2.55, d=0.34):      # a tall open shelf of oak standing on the chest, lit from above
    B = A.at(a, -d); t = 0.035; [B.box('side', *q, m['body'], 0.003, 2) for q in ((-w / 2, 0, z0, -w / 2 + t, d, z1), (w / 2 - t, 0, z0, w / 2, d, z1))]; B.box('top', -w / 2, 0, z1 - t, w / 2, d, z1, m['body'], 0.003, 0); B.face('back', -w / 2 + t, z0, w / 2 - t, z1 - t, d - 0.012, m['wall'])
    for i, z in enumerate((1.32, 1.72, 2.12)): B.box('shelf', -w / 2 + t, 0.02, z - 0.028, w / 2 - t, d - 0.01, z, m['body'], 0.003, 0); B.box('led', -w / 2 + 0.06, d - 0.03, z - 0.036, w / 2 - 0.06, d - 0.02, z - 0.028, m['led'], 0)
    L = [['show_bust_layers', 'show_bangles', 'show_bust', 'show_ears'], ['show_ears', 'show_cones', 'show_hoops', 'show_bust_low'], ['show_cuffs', 'show_bust_low', 'show_box', 'show_bangles']]; [C.lay(B, L[(i + k) % 3], -w / 2 + 0.07, w / 2 - 0.07, 0.18, z, C.GOLD, fit=0.36) for i, z in enumerate((z0, 1.32, 1.72))]; [B.put(q, x, 0.17, 2.12, 180, 0.7, solid=False) for q, x in (('vase_a', -0.38), ('books_stack', 0.02), ('vase_d', 0.36))]
    [B.lamp('panel', 0, 0.06, z, aim=(0, d * 0.8, z - 0.4), lm=340, k=3200, w=w - 0.2, d=0.02) for z in (z1 - 0.05, 2.08, 1.68, 1.28)]


def leftwall(K, m):      # (a = the room's y)
    A = At(K, X0, 0, 90); B = chest(K, A, 2.1, 7.5, m); rack(K, A, 3.0, m, 0); rack(K, A, 6.2, m, 1); C.screen(A, 4.6, 1.78, 1.12, 0.66, m, 0, 'ad:chains', m['black'], 1.1); C.lay(B, ['show_ringline', 'show_bust_low', 'show_bracelet', 'show_ringline'], 4.0, 5.2, 0.34, 0.90, C.GOLD)
    [C.goods(B, 'L%d' % i, a - 0.52, a + 0.52, 0.10, 0.90, C.trinkets(i * 2, 5, 1.0, None, SHORE), sort='table') for i, a in enumerate((3.0, 4.6, 6.2))]


def back(K, m, f):      # the wall at the end: a doorway with a round head to the back room, a mirror, the counter one pays at
    B = C.side(K, Q, 4); at = lambda x: x - X0; n = 12; a, w, z = at(0.2), 1.05, 2.35; q = [(a - w / 2, 0.0), (a + w / 2, 0.0)] + [(a + w / 2 * math.cos(math.pi * i / n), z - w / 2 + w / 2 * math.sin(math.pi * i / n)) for i in range(n + 1)]; B.quad('dusk', [(x, -0.006, v) for x, v in q], K.paint('#b9a88e', 0.8, name='dusk')); k = len(q); O = [(a + (x - a) * 1.10, v * 1.022) for x, v in q]; B.mesh('arch', [(x, -0.02, v) for x, v in q] + [(x, -0.02, v) for x, v in O] + [(x, 0, v) for x, v in O], [(k + i, k + (i + 1) % k, (i + 1) % k, i) for i in range(1, k)] + [(2 * k + i, 2 * k + (i + 1) % k, k + (i + 1) % k, k + i) for i in range(1, k)], m['body'])
    C.framed(B, at(-1.55), 1.35, 0.80, 1.80, m, m['body'], pic='mirror', deep=0.03); E = At(K, 0, 7.35, 180); C.case(E, -1.0, 0.9, m, ['show_rings', 'show_ringline', 'show_bracelet', 'show_bands', 'show_cones'], z=0.98, deep=0.56, glass=0.16, toe=0.07); C.pay(K, E, 0.35, 0.98, 1.0); P.exit_sign(B, f, a, 2.72)


def arm(K, m, f):      # the part round the corner
    B = C.side(K, Q, 4); at = lambda x: x - X0; chest(K, B, at(2.6), at(5.4), m); rack(K, B, at(3.4), m, 2, 1.2); C.framed(B, at(4.75), 1.72, 0.80, 1.15, m, m['body'], pic='mirror', deep=0.03); C.framed(B, at(6.6), 1.62, 0.95, 1.25, m, m['body'], pic='ad:hoops', deep=0.03); R = C.side(K, Q, 3); C.framed(R, R.long / 2, 1.55, 0.72, 1.70, m, m['body'], pic='mirror', deep=0.03)
    blue = C.again(K, 'armchair', 'gj_chair', seat='#8d9aa3'); K.put(blue, 4.05, 6.45, h=20); K.put(blue, 6.75, 6.5, h=330); T = At(K, 2.95, 6.12); C.plinth(T, 0, 0, 0.26, 0.26, 0.86, m['stone'], 0.01); T.put('vase_flowers', 0, 0, 0.861, solid=False); T = At(K, 5.4, 6.45); T.turn('table', [[0.0, 0.0], [0.17, 0.0], [0.17, 0.02], [0.03, 0.04], [0.03, 0.50], [0.24, 0.505], [0.24, 0.53], [0.0, 0.53]], 0, 0, 0, m['body'], 26); T.put('mirror_table', 0, 0.02, 0.531, 0, solid=False); K.put('plant_olive', 7.25, 8.4, h=100)


def middle(K, m):
    A = At(K, -0.35, 2.75, 180); C.table(A, 0, 0, 1.35, 0.72, 0.90, m['body'], m['body'], 0.045, 0.06); C.lay(A, ['show_bust_layers', 'show_bangles', 'show_bust_low', 'show_ears'], -0.6, 0.6, 0.16, 0.90, C.GOLD); C.goods(A.at(0, -0.36), 'T', -0.52, 0.52, 0.12, 0.90, C.trinkets(5, 5, 1.0, None, SHORE), sort='table')
    A = At(K, 1.45, 3.7); A.turn('table', [[0.0, 0.0], [0.20, 0.0], [0.20, 0.02], [0.04, 0.05], [0.04, 0.50], [0.30, 0.51], [0.30, 0.54], [0.0, 0.54]], 0, 0, 0, m['stone'], 28); A.block(-0.3, -0.3, 0.3, 0.3, 0.54); A.put('magazine_one', 0.05, 0.02, 0.541, 200, solid=False); K.put('armchair', 1.62, 2.65, h=5); K.put('armchair', 1.60, 4.75, h=182); K.put('plant_strelitzia', -1.95, 1.0, h=40)
    A = At(K, -1.0, 0.62, 180); C.plinth(A, 0, 0, 0.62, 0.44, 0.72, m['body'], 0.004); C.lay(A, ['show_bust_layers', 'show_bangles'], -0.28, 0.28, 0.0, 0.72, C.GOLD)      # (in the window)


def over(K, m, f):
    C.cans(K, [(-1.6, 1.0), (0.6, 1.0), (-1.4, 2.9), (0.3, 2.9), (1.6, 3.4), (-1.4, 4.8), (0.6, 4.8), (-1.4, 6.6), (0.4, 6.4), (0.0, 8.1), (-1.9, 8.2), (3.0, 7.2), (4.6, 7.2), (6.2, 7.2), (3.4, 8.2), (6.6, 8.2)], H, m, 950, 3250, 70); C.heads(K, (-1.35, 2.0), (-1.35, 7.4), H - 0.05, [(t, (-2.6, y, 1.3), 1.0) for t, y in ((0.06, 2.5), (0.26, 3.5), (0.48, 4.6), (0.70, 5.8), (0.92, 6.7))], dict(m, track=m['white']), 1000, 3250, 46)
    [P.sprinkler(K, f, x, y, H) for x, y in ((0.0, 3.8), (0.2, 7.0), (5.2, 7.6))]; P.camera(K, f, 1.9, 0.5, H); P.smoke(K, f, 1.0, 5.6, H)


def marks(K):
    C.ways(K, [(0.68, 0), (0.68, 1.6), (0.75, 3.0), (0.45, 4.6), (0.2, 6.4), (-1.5, 6.4), (-1.7, 4.6), (-1.7, 3.0), (-1.2, 1.8), (0.68, 1.6)], [(0.2, 6.4), (2.0, 7.3), (3.6, 7.5), (5.6, 7.5), (6.9, 7.6)]); C.staff_way(K, [(-0.9, 8.35), (0.9, 8.35), (1.5, 7.6)]); C.clerk(K, -1.1, 5.4, 150); C.clerk(K, 5.0, 7.7, 250)
    for x, y, h in ((-1.75, 5.3, 270), (0.5, 3.6, 300), (4.2, 7.6, 0)): K.mark('idle', x, y, 0, h, role='stand')
