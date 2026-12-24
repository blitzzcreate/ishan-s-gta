# The narrow white store full of earrings, after a photograph: polished cream tiles, a cream ceiling with two white tracks of lamps that run to the back. On the left bay after bay of racks in frames of taupe, dense with cards, a picture or a red sign over each; on the right first a low counter of ribbed oak with trays and mint colored cards above it, then a wall that steps out with a tall mirror with round ends, then more racks;
# at the end a tall lit picture and a niche with a round head, full of cards too. In the middle a square post of cards one walks round, a red head on it, and at the left of the entrance a white chair where ears are pierced.
import math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent)); import parts as P, stores as ST, cases as C, fronts as S
from parts import At
ROOM, Q = C.begin('lovisa', 11.4, 3.3, 59, [-1.45, 1.45]); H, W, D = ROOM['h'], 2.29, 11.4
LOOKS = [dict(id='cards', suits=['jeweler'], nameInk='#3a3330', word1=dict(text='CLEARANCE', face='josefin', ink='#ffffff', back='#d01f2c'), word2=dict(text='free\npiercing', face='dancing', ink='#fffaf2', rows=[1, 1]), word3=dict(text='60%\nOFF', face='josefinB', ink='#ffffff', back='#d01f2c', rows=[1, 0.6]))]
SIZES = dict(tablet_stand=(0.26, 0.2, 0.34), mirror_table=(0.24, 0.16, 0.38), cards_studs=(0.6, 0.02, 0.1, -0.1), cards_hoops=(0.6, 0.02, 0.1, -0.1), cards_drops=(0.6, 0.02, 0.1, -0.1), cards_chains=(0.6, 0.02, 0.1, -0.1), cards_bows=(0.6, 0.02, 0.1, -0.1))
CHEAP = [('ware_ear_hoop', None, None, C.GOLD), ('ware_ear_stud', None, None, C.SILVER), ('ware_ear_drop', None, None, C.GOLD), ('ware_ear_pearl', None, None, C.GOLD), ('ware_ear_gem', None, None, C.SILVER), ('show_bangle', 'Plain bangle', 15, C.GOLD), ('ware_ear_hoops', None, None, C.SILVER), ('show_ring', 'Ring, one of a set', 12, C.GOLD), ('ware_chain', None, None, C.GOLD), ('show_bracelet', 'Sparkling bracelet', 20, C.SILVER)]


def build(K):
    f = P.fixtures(K); P.ghosts(K, SIZES); m = C.mats(K, body=C.dye(K, 'wood_oak', '#d8b98f', rough=0.9), trim=K.paint('#e9e4da', 0.40, name='rail'), wall=K.paint('#f4f0e9', 0.62, name='wall'), taupe=K.paint('#bba78f', 0.6, name='taupe'), board=K.paint('#f7f4ee', 0.6, name='board'), cream=K.paint('#f6f2ea', 0.7, name='cream'), tile=C.dye(K, 'plaster_smooth', '#e8e1d5', rough=0.18), joint=K.paint('#c2b29b', 0.6, name='joint'), red=K.paint('#c8202c', 0.45, name='red'), stone=C.dye(K, 'marble_white', '#e9e5de', rough=0.6))
    ST.shell(K, Q['P'], m['tile'], m['wall'], m['cream'], [1, 2, 3], H, m['wall'], 0.08, slab=(0.9, 0.9), joint=m['joint']); left(K, m); right(K, m); end(K, m, f); middle(K, m); over(K, m, f); marks(K); C.finish(K, 0.04, staff=('#1b1b1d', '#1b1b1d'), light=0.75)
    K.cam('a', (0.0, -4.6, 1.62), (0.0, 6.0, 1.40), 27); K.cam('b', (0.9, 0.9, 1.62), (-1.2, 8.0, 1.2), 20); K.cam('c', (-0.9, 9.6, 1.62), (0.9, 2.0, 1.15), 20); K.cam('d', (-0.7, 4.4, 1.6), (2.2, 5.0, 1.3), 21)


def bay(K, A, a0, a1, m, i, id=None, head='ad', deep=0.10):      # racks in a frame of taupe: a lower one that stands out, rows of cards above it, a ledge with what one can take, a picture on top
    B = A.at(0, -deep); t = 0.045; [B.box('frame', *q, m['taupe'], 0.012, 2) for q in ((a0, 0, 0.26, a0 + t, deep, 2.62), (a1 - t, 0, 0.26, a1, deep, 2.62))]; [B.box('frame', a0 + t, 0, z, a1 - t, deep, z + t, m['taupe'], 0.012, 0) for z in (0.26, 2.575)]; A.box('board', a0 + t, -0.02, 0.30, a1 - t, 0, 2.58, m['board'], 0); A.box('led', a0 + 0.08, -deep + 0.01, 2.005, a1 - 0.08, -deep + 0.03, 2.015, m['led'], 0)
    C.card_rows(A, a0 + t + 0.02, a1 - t - 0.02, [0.46 + 0.150 * j for j in range(3, 11) if j != 4 or not id], m, -0.022, i); A.box('low', a0 + 0.07, -0.21, 0.20, a1 - 0.07, -0.02, 0.875, m['board'], 0.004, 0); A.box('lowfoot', a0 + 0.07, -0.30, 0.16, a1 - 0.07, -0.02, 0.20, m['trim'], 0.003, 0); C.card_rows(A, a0 + 0.08, a1 - 0.08, (0.36, 0.52, 0.68, 0.84), m, -0.212, i + 1); A.lamp('panel', (a0 + a1) / 2, -deep - 0.02, 2.02, aim=((a0 + a1) / 2, -0.02, 1.2), lm=420, k=3700, w=a1 - a0 - 0.2, d=0.03)
    if id: A.box('ledge', a0 + t, -0.12, 1.005, a1 - t, -0.02, 1.02, m['trim'], 0.002, 0); C.goods(A, id, a0 + 0.10, a1 - 0.10, -0.07, 1.02, C.trinkets(i, 5, 1.0, None, CHEAP), sort='rail', stand=0.50)
    if head == 'ad': C.framed(A, (a0 + a1) / 2, 2.30, a1 - a0 - 0.14, 0.48, m, m['taupe'], b=-0.02, pic='ad:' + ('pearls', 'hoops', 'chains', 'rings', 'bracelets')[i % 5], deep=0.012, wide=0.01)
    else: A.pic(head, (a0 + a1) / 2, 2.30, a1 - a0 - 0.14, 0.48, -0.03, 0.5, 0.15)


def left(K, m):      # (a = the room's y)
    A = At(K, -W, 0, 90); y0, w = 2.0, 1.32; [bay(K, A, y0 + w * i + 0.03, y0 + w * (i + 1) - 0.03, m, i, 'L%d' % i if i < 6 else None) for i in range(6)]; K.block(-W, y0, -W + 0.31, y0 + 6 * w, 2.6)
    x, y = -1.62, 1.18; T = At(K, x, y, 150); T.turn('foot', [[0.0, 0.0], [0.24, 0.0], [0.24, 0.018], [0.04, 0.035], [0.035, 0.40], [0.0, 0.40]], 0, 0, 0, m['white'], 26); T.turn('seat', [[0.0, 0.40], [0.22, 0.41], [0.25, 0.45], [0.24, 0.485], [0.0, 0.50]], 0, 0, 0, m['white'], 26); n = 9; V = [(0.25 * math.sin(t), 0.02 + 0.23 * math.cos(t), z) for z in (0.52, 0.92) for t in (-1.15 + 2.3 * i / n for i in range(n + 1))]; T.mesh('back', V + [(p[0] * 0.90, p[1] * 0.90 - 0.005, p[2]) for p in V], [(i + 1, i, n + 1 + i, n + 2 + i) for i in range(n)] + [(2 * n + 2 + i, 2 * n + 3 + i, 3 * n + 4 + i, 3 * n + 3 + i) for i in range(n)] + [(n + 2 + i, n + 1 + i, 3 * n + 3 + i, 3 * n + 4 + i) for i in range(n)], m['white'], smooth=True); T.block(-0.26, -0.26, 0.26, 0.26, 0.9)


def right(K, m):      # the counter of ribbed oak, trays on it and mint cards above; the wall that steps out; two more bays
    A = At(K, W - 0.52, 0, 270); y0, y1 = 1.9, 4.9; A.box('body', -y1, 0.02, 0.08, -y0, 0.52, 0.80, m['body'], 0.003, 0); n = 46; [A.box('rib', -y1 + (y1 - y0) * i / n + 0.008, 0.0, 0.08, -y1 + (y1 - y0) * (i + 1) / n - 0.008, 0.024, 0.80, m['body'], 0.008, 2) for i in range(n)]; A.box('toe', -y1 + 0.02, 0.05, 0, -y0 - 0.02, 0.5, 0.08, m['dark'], 0); A.box('top', -y1, -0.015, 0.80, -y0, 0.52, 0.84, m['stone'], 0.005, 0); A.block(-y1, 0, -y0, 0.52, 0.84)
    C.lay(A, ['show_ringline', 'show_bands', 'show_ears', 'show_charms', 'show_ringline', 'show_hoops', 'show_bands', 'show_bangles', 'show_ringline', 'show_rings', 'show_ears'], -y1 + 0.1, -y0 - 0.1, 0.33, 0.841, (C.GOLD, C.SILVER)); [C.goods(A, 'C%d' % i, -y1 + 0.12 + i, -y1 + 0.88 + i, 0.12, 0.841, C.trinkets(i * 3 + 1, 5, 1.0, None, CHEAP), sort='table') for i in range(3)]
    B = At(K, W, 0, 270); mint = '#8fc9b4'
    for i in range(5): u, v = -y1 + 0.6 * i, -y1 + 0.6 * (i + 1); B.box('board', u + 0.01, -0.02, 1.02, v - 0.01, 0, 1.98, m['board'], 0.002, 0); C.card_rows(B, u + 0.01, v - 0.01, [1.18 + 0.155 * j for j in range(6)], m, -0.022, i, (mint,) if i in (1, 2) else (C.GOLD, C.SILVER), ('cards_bows',) if i == 2 else C.CARDS); (B.pic('word3', (u + v) / 2, 2.24, 0.40, 0.44, -0.012, 0.5, 0.15) if i % 3 == 1 else C.framed(B, (u + v) / 2, 2.24, 0.50, 0.44, m, m['white'], pic='ad:' + ('pearls', 'rings', 'hoops')[i % 3], deep=0.012, wide=0.01))
    B.lamp('panel', -(y0 + y1) / 2, -0.30, 2.05, aim=(-(y0 + y1) / 2, 0, 1.2), lm=900, k=3700, w=2.8, d=0.03); x0 = W - 0.62; K.box('step', x0, 5.25, 0, W, 6.35, H, m['wall'], 0.01, 2); K.block(x0, 5.25, W, 6.35, H)
    E = At(K, x0, 0, 270); n = 9; w, h, c = 0.62, 1.90, 1.22; L = [(w / 2 * math.cos(t), h / 2 - w / 2 + w / 2 * math.sin(t)) for t in (math.pi * i / n for i in range(n + 1))] + [(w / 2 * math.cos(t), -h / 2 + w / 2 + w / 2 * math.sin(t)) for t in (math.pi + math.pi * i / n for i in range(n + 1))]; k = len(L); I = [(-5.8 + x, -0.022, c + z) for x, z in L]; O = [(-5.8 + x * 1.05, -0.022, c + z * 1.016) for x, z in L]; E.quad('mirror', I, m['mirror']); E.mesh('mirror_edge', I + O + [(x, 0.0, z) for x, _, z in O], [(k + i, k + (i + 1) % k, (i + 1) % k, i) for i in range(k)] + [(2 * k + i, 2 * k + (i + 1) % k, k + (i + 1) % k, k + i) for i in range(k)], m['taupe']); v = E.p(-5.8, -0.025, 1.35); K.mark('mirror', v.x, v.y, v.z, E.deg(180), w=w, hh=h)
    R = At(K, x0, 0, 270); [bay(K, R, -9.25 + 1.42 * i, -9.25 + 1.42 * (i + 1) - 0.05, m, 7 + i, 'R%d' % i, 'word3' if i else 'ad') for i in range(2)]; K.box('step', x0, 6.35, 0, W, 9.3, H, m['wall'], 0.01, 2); K.block(x0 - 0.31, 6.35, W, 9.3, H)


def end(K, m, f):
    B = C.side(K, Q, 2); C.screen(B, 1.05, 1.55, 1.10, 2.15, m, 0, 'ad:pearls', m['steel'], 1.4, wide=0.015); B.lamp('panel', 1.05, -0.1, 1.5, aim=(1.05, -3, 1.2), lm=700, k=4800, w=1.0, d=2.0); A = B.at(0, -0.22); P.wall(A, 'niche', 1.95, 3.70, H, m['wall'], holes=[(2.05, 3.45, 0.42, 2.45, 'arch')], t=0.22); A.quad('back', [(2.05, 0.205, 0.42), (3.45, 0.205, 0.42), (3.45, 0.205, 2.45), (2.05, 0.205, 2.45)], m['board']); C.card_rows(A, 2.12, 3.38, [0.60 + 0.15 * j for j in range(9)], m, 0.19, 3); A.pic('word3', 2.75, 2.14, 0.40, 0.44, 0.17, 0.5, 0.15); A.lamp('panel', 2.75, 0.03, 2.25, aim=(2.75, 0.2, 1.2), lm=420, k=3700, w=0.7, d=0.03); K.wall([(-W + 1.95, D - 0.22), (-W + 3.70, D - 0.22)]); P.door(B, 3.78, 4.50, 2.1, m['wall'], m['steel'], frame=m['wall'], rows=((0.03, 0.97),)); P.exit_sign(B, f, 4.12, 2.45)


def middle(K, m):
    C.tower(K, -0.15, 2.95, 180, m, m['white'], 1.70, 0.64, 8, 0, (C.GOLD, C.SILVER, C.ROSE), 'word1', 'T', C.trinkets(4, 3, 1.0, None, CHEAP), foot=m['steel']); C.tower(K, -0.25, 5.25, 180, m, m['white'], 1.45, 0.64, 7, 3, (C.SILVER, C.GOLD), None, 'U', C.trinkets(8, 3, 1.0, None, CHEAP), foot=m['steel'])
    E = At(K, -0.35, 8.25, 180); E.box('body', -0.75, 0.0, 0.08, 0.75, 0.62, 0.94, m['body'], 0.004, 0); E.box('top', -0.77, -0.02, 0.94, 0.77, 0.64, 0.98, m['stone'], 0.005, 0); E.box('toe', -0.7, 0.05, 0, 0.7, 0.58, 0.08, m['dark'], 0); E.block(-0.75, 0, 0.75, 0.62, 0.98); C.pay(K, E, 0.25, 0.98, 1.0); E.put('show_ears', -0.45, 0.2, 0.98, solid=False, tint=C.GOLD)


def over(K, m, f):
    w = dict(m, track=m['white']); y = lambda t: 1.6 + 8.0 * t
    for x, s in ((-0.75, -1), (0.75, 1)): C.heads(K, (x, 1.6), (x, 9.6), H - 0.05, [(t, (s * 2.2, y(t) + 0.15, 1.3), 1.0) for t in (0.05, 0.19, 0.33, 0.47, 0.61, 0.75, 0.89)], w, 1150, 3650, 48)
    C.cans(K, [(x, y) for y in (0.8, 4.1, 7.2, 10.2) for x in (-1.2, 0.0, 1.2)], H, m, 700, 3700, 78); P.sprinkler(K, f, 0, 3.2, H); P.sprinkler(K, f, 0, 6.6, H); P.camera(K, f, 1.2, 5.0, H)


def marks(K):
    C.ways(K, [(0.35, 0), (0.55, 1.6), (0.75, 3.0), (0.70, 4.9), (0.62, 6.8), (0.88, 8.2), (0.2, 7.6), (-1.3, 7.4), (-1.35, 5.2), (-1.3, 3.0), (-0.6, 1.7), (0.35, 0)]); C.staff_way(K, [(-1.4, 9.6), (0.88, 9.6), (1.0, 10.6)]); C.clerk(K, -1.35, 8.0, 160)
    for x, y, h in ((-1.35, 4.4, 270), (0.75, 3.7, 90), (0.6, 7.6, 90)): K.mark('idle', x, y, 0, h, role='stand')
