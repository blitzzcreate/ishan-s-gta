# A studio where ears are pierced by nurses: nobody has photographed its inside for the mall's pages, so this is ours, after what the name stands for everywhere: light and friendly. A floor of pale oak, plaster in the color of peaches with a band of white, round forms everywhere; a wall of small framed boards with earrings, a rounded counter of ribbed oak with a glass top,
# two nooks with curtains of linen where one leans back in a soft chair under a round lamp, a round mirror beside it; a bench by the window with cushions, plants, a small table with crayons and a bear to hold on to.
import math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent)); import parts as P, stores as ST, cases as C, fronts as S
from parts import At
ROOM, Q = C.begin('rowan', 10.4, 3.4, 97, [-0.80, 0.80]); H, W, D = ROOM['h'], 3.28, 10.4; LOOKS = [dict(id='peach', suits=['jeweler'], seat='#8fb3b8', tile='#d98668', nameInk='#c9694f', word1=dict(text='pierced by nurses', face='cormorant', ink='#c9694f'), word2=dict(text='hello,\nears', face='dancing', ink='#ffffff', back='#e39a80', rows=[1, 1]))]
SIZES = dict(tablet_stand=(0.26, 0.2, 0.34), mirror_table=(0.24, 0.16, 0.38), chair_exam=(0.7, 1.2, 1.1), cards_studs=(0.6, 0.02, 0.1, -0.1), cards_hoops=(0.6, 0.02, 0.1, -0.1), cards_drops=(0.6, 0.02, 0.1, -0.1), cards_chains=(0.6, 0.02, 0.1, -0.1), box_gift=(0.09, 0.09, 0.07))
FIRST = [('ware_ear_stud', None, None, C.GOLD), ('ware_ear_gem', None, None, C.SILVER), ('ware_ear_hoop', None, None, C.GOLD), ('ware_ear_pearl', None, None, C.GOLD), ('ware_ear_hoops', None, None, C.SILVER), ('ware_ear_drop', None, None, C.GOLD)]


def build(K):
    f = P.fixtures(K); P.ghosts(K, SIZES); m = C.mats(K, body=C.dye(K, 'wood_oak', '#dcb98c', rough=0.9), trim=K.paint('#cba06a', 0.3, 1.0, name='gold_soft'), deck=C.dye(K, 'linen', '#f2e6d8'), slide=C.dye(K, 'wood_oak', '#dcb98c', rough=0.9), wall=K.paint('#f0cbbd', 0.72, name='peach'), white=K.paint('#f8f3ec', 0.6, name='white'), clay=K.paint('#d98668', 0.6, name='clay'), floor=C.dye(K, 'wood_floor', '#ddc09a', rough=0.75), sheer=C.dye(K, 'linen', '#f4e9dc'), blue=C.dye(K, 'velvet', '#8fb3b8'))
    ST.shell(K, Q['P'], m['floor'], m['wall'], m['white'], [1, 2, 3], H, m['white'], 0.12); left(K, m); desk(K, m); nooks(K, m, f); front(K, m); over(K, m, f); marks(K); C.finish(K, 0.04, staff=('#e3b8ac', '#2b2b2e'), light=0.95)
    K.cam('a', (0.6, -4.6, 1.62), (-0.2, 5.6, 1.35), 25); K.cam('b', (0.3, 0.9, 1.62), (0.6, 9.4, 1.2), 19); K.cam('c', (0.2, 9.4, 1.62), (-1.6, 1.4, 1.2), 20); K.cam('d', (-0.6, 4.6, 1.6), (3.0, 6.4, 1.1), 21)


def left(K, m):      # the wall of small boards, three rows of round headed frames with cards in them, a ledge of oak with what one can try
    A = At(K, -W, 0, 90); A.box('band', 1.2, -0.012, 0.98, 8.8, 0, 2.62, m['white'], 0.004, 0)
    for i in range(9):
        a = 1.62 + 0.82 * i
        for j, c in enumerate((1.62, 2.24)): n = 8; w, h = 0.66, 0.52; q = [(a - w / 2, c - h / 2), (a + w / 2, c - h / 2), (a + w / 2, c + h / 2), (a - w / 2, c + h / 2)]; A.box('board', a - w / 2, -0.04, c - h / 2, a + w / 2, -0.012, c + h / 2, (m['clay'], m['blue'], m['body'])[(i + j) % 3], 0.02, 2); C.card_rows(A, a - 0.30, a + 0.30, (c + 0.20, c - 0.02), m, -0.041, i + j, rail=False)
    B = A.at(0, -0.34); B.box('ledge', 1.2, 0, 0.90, 8.8, 0.34, 0.94, m['body'], 0.006, 0); [B.box('bracket', a, 0.02, 0.70, a + 0.04, 0.34, 0.90, m['body'], 0.004, 1) for a in (1.5, 3.3, 5.1, 6.9, 8.5)]; B.block(1.2, 0, 8.8, 0.34, 0.94); [C.goods(B, 'L%d' % i, 1.4 + 1.5 * i, 2.5 + 1.5 * i, 0.10, 0.94, C.trinkets(i, 5, 1.0, None, FIRST), sort='shelf') for i in range(5)]; [B.put(('show_ears', 'show_hoops', 'show_box')[i % 3], 2.72 + 1.5 * i, 0.17, 0.94, solid=False, tint=C.GOLD) for i in range(4)]
    K.put('mirror_round', -W + 0.004, 9.4, 1.62, 90, solid=False); K.mark('mirror', -W + 0.03, 9.4, 1.62, 90, w=0.6, hh=0.6)


def ribbed(K, A, w, d, z, r, m, name='desk'):      # a counter with round ends, ribbed all round
    L = []; n = 7
    for cx, cy, t0 in ((w / 2 - r, -d / 2 + r, -90), (w / 2 - r, d / 2 - r, 0), (-w / 2 + r, d / 2 - r, 90), (-w / 2 + r, -d / 2 + r, 180)): L += [(cx + r * math.cos(math.radians(t0 + 90 * i / n)), cy + r * math.sin(math.radians(t0 + 90 * i / n))) for i in range(n + 1)]
    P0 = []; per = [math.dist(L[i], L[(i + 1) % len(L)]) for i in range(len(L))]; T = sum(per); N = int(T / 0.045); k = 0; s = 0.0
    for i in range(N):
        t = T * i / N
        while s + per[k] < t - 1e-9: s += per[k]; k += 1
        u = (t - s) / max(1e-9, per[k]); a, b = L[k], L[(k + 1) % len(L)]; P0.append((a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u))
    V, M = [], N * 3
    for z0 in (0.07, z - 0.04):
        for i in range(N): a, b = P0[i], P0[(i + 1) % N]; dx, dy = b[0] - a[0], b[1] - a[1]; l = math.hypot(dx, dy); nx, ny = dy / l, -dx / l; V += [(a[0], a[1], z0), (a[0] + dx * 0.25 + nx * 0.013, a[1] + dy * 0.25 + ny * 0.013, z0), (a[0] + dx * 0.75 + nx * 0.013, a[1] + dy * 0.75 + ny * 0.013, z0)]
    A.mesh(name, V, [(i, (i + 1) % M, M + (i + 1) % M, M + i) for i in range(M)], m['body'], smooth=True, sharp=80); g = lambda o: [(x * (1 + o / (w / 2)), y * (1 + o / (d / 2))) for x, y in L]; q = len(L); T1 = g(0.02); A.mesh(name + '_top', [(*p, z - 0.04) for p in T1] + [(*p, z) for p in T1], [(i, (i + 1) % q, q + (i + 1) % q, q + i) for i in range(q)] + [tuple(range(q, 2 * q)), tuple(reversed(range(q)))], m['white']); T2 = g(-0.04); A.mesh(name + '_toe', [(*p, 0) for p in T2] + [(*p, 0.07) for p in T2], [(i, (i + 1) % q, q + (i + 1) % q, q + i) for i in range(q)], m['dark']); A.block(-w / 2, -d / 2, w / 2, d / 2, z)


def desk(K, m):
    A = At(K, -0.35, 6.1, 180); ribbed(K, A, 2.3, 0.80, 0.98, 0.30, m); C.lay(A, ['show_ears', 'show_ringline', 'show_hoops'], -0.95, 0.1, 0.08, 0.98, C.GOLD); C.pay(K, A.at(0, -0.40), 0.55, 0.98, 1.2); C.goods(A.at(0, -0.40), 'D', -0.85, -0.05, 0.14, 0.98, C.trinkets(2, 4, 1.0, None, FIRST), sort='table')
    B = At(K, -0.6, 3.2, 180); ribbed(K, B, 1.1, 1.1, 0.80, 0.54, m, 'round'); C.lay(B, ['show_ears', 'show_box', 'show_hoops'], -0.4, 0.4, 0.10, 0.80, C.GOLD); B.put('vase_flowers', 0, 0.28, 0.80, solid=False, s=0.8); C.goods(B.at(0, -0.55), 'R', -0.30, 0.30, 0.18, 0.80, C.trinkets(4, 4, 1.0, None, FIRST), sort='table')


def nooks(K, m, f):      # two places to be pierced along the right wall, a wall of clay between them, curtains drawn half
    A = At(K, W, 0, 270); T = At(K)
    for i, y in enumerate((3.3, 6.1)):
        y1 = y + 2.5; [T.box('cheek', 1.35, v - 0.05, 0, W, v + 0.05, 2.55, m['white'], 0.03, 2) for v in ((y, y1 + 0.3) if i else (y,))]; K.block(1.35, y - 0.05, W, y + 0.05, 2.5); K.block(1.35, y1 + 0.25, W, y1 + 0.35, 2.5) if i else None
        K.put('chair_exam', 2.35, y + 1.35, h=262); K.mark('seat', 2.35, y + 1.35, 0.55, 262, sort='chair', role='client', id='S%d' % i, at=[1.12, y + 1.35]); K.mark('stand', 2.3, y + 0.62, 0, 0 if i else 5, role='clerk', at_seat='S%d' % i); x = 2.95; B = At(K, x, y + 2.25, 270); B.box('cart', -0.22, -0.20, 0.10, 0.22, 0.20, 0.82, m['white'], 0.02, 2); B.put('show_box', 0.0, 0.0, 0.82, solid=False); B.block(-0.22, -0.2, 0.22, 0.2, 0.82); K.put('mirror_round', W - 0.004, y + 1.35, 1.72, 270, solid=False); K.mark('mirror', W - 0.03, y + 1.35, 1.72, 270, w=0.6, hh=0.6)
        g = K.glow('#fff0dd', 1.7); K.turn('drum', [[0.0, 2.52], [0.26, 2.52], [0.28, 2.54], [0.28, 2.66], [0.26, 2.68], [0.0, 2.68]], 2.3, y + 1.35, 0, g, 30); K.lamp('panel', 2.3, y + 1.35, 2.50, lm=1700, k=3300, w=0.45, d=0.45); K.pipe('cord', [(2.3, y + 1.35, 2.68), (2.3, y + 1.35, H)], 0.004, m['trim'], 6, res=1); n = 26; V = [(1.36 + 0.030 * math.sin(k * 1.7), y + 0.06 + 0.72 * k / n, z) for z in (0.04, 2.40) for k in range(n + 1)]; T.mesh('curtain', V + [(vx + 0.004, vy, vz) for vx, vy, vz in V], [(k + 1, k, n + 1 + k, n + 2 + k) for k in range(n)] + [(2 * n + 2 + k, 2 * n + 3 + k, 3 * n + 4 + k, 3 * n + 3 + k) for k in range(n)], m['sheer'], smooth=True); T.pipe('rod', [(1.36, y + 0.03, 2.42), (1.36, y1 + 0.02, 2.42)], 0.012, m['trim'], 8, 1)
    A.pic('word1', -(4.6), 2.86, 2.2, 0.26, -0.012); B = C.side(K, Q, 2); C.framed(B, 1.5, 1.55, 0.95, 1.25, m, m['body'], pic='ad:hoops', deep=0.03); B.pic('word2', 3.05, 1.62, 1.15, 0.95, -0.012); P.door(B, 4.6, 5.45, 2.15, m['white'], m['trim'], frame=m['white'], rows=((0.03, 0.97),)); P.exit_sign(B, f, 5.02, 2.45)


def front(K, m):      # a bench by the window, a low table for the small ones
    A = At(K, 2.35, 1.15, 270); A.box('bench', -1.0, -0.45, 0.0, 0.75, 0.42, 0.38, m['body'], 0.02, 0); A.box('pad', -1.0, -0.45, 0.38, 0.75, 0.42, 0.46, m['clay'], 0.03, 0); [A.put('pillow', a, 0.26, 0.46, 180, solid=False, tint=t) for a, t in ((-0.6, '#8fb3b8'), (0.1, '#f4e9dc'))]; A.block(-1.0, -0.45, 0.75, 0.42, 0.46); [K.mark('seat', *A.xy(a, -0.12), 0.46, A.deg(180), sort='bench', at=A.xy(a, -0.85)) for a in (-0.6, 0.2)]
    B = At(K, -2.35, 0.85, 180); C.plinth(B, 0, 0, 0.5, 0.5, 0.95, m['clay'], 0.02); B.put('show_ears', -0.08, 0.02, 0.951, solid=False, tint=C.GOLD); B.put('show_hoops', 0.12, -0.10, 0.951, 170, solid=False, tint=C.GOLD); K.put('plant_olive', -1.55, 0.85, h=20); K.put('plant_monstera', 2.6, 2.6, h=60, s=0.7)


def over(K, m, f):
    C.cans(K, [(x, y) for y in (1.4, 3.2, 5.0, 6.9, 8.8) for x in (-2.4, -0.7)] + [(1.0, 1.4), (1.0, 9.6), (2.4, 9.4)], H, m, 950, 3150, 72); C.heads(K, (-1.7, 1.2), (-1.7, 8.8), H - 0.05, [(t, (-3.2, 1.2 + 7.6 * t, 1.5), 1.0) for t in (0.08, 0.29, 0.5, 0.71, 0.92)], dict(m, track=m['white']), 1100, 3150, 50); C.globes(K, [(-0.6, 3.2), (-0.95, 6.1), (0.25, 6.1)], 2.35, H, m, 0.17, 420, 3000); P.sprinkler(K, f, 0.4, 2.3, H); P.sprinkler(K, f, 0.4, 7.4, H); P.camera(K, f, 0.8, 0.6, H)


def marks(K):
    C.ways(K, [(0, 0), (0.15, 1.6), (0.55, 3.0), (0.6, 4.6), (-0.4, 4.9), (-2.1, 4.8), (-2.2, 2.6), (-1.5, 1.6), (0.15, 1.6)], [(0.6, 4.6), (1.05, 5.4), (1.12, 7.4), (0.9, 9.0), (-2.0, 9.2), (-2.2, 7.4), (-2.1, 4.8)]); C.staff_way(K, [(-1.2, 7.3), (0.9, 7.4), (0.9, 9.0)], [(1.05, 5.4), (1.25, 4.05), (2.1, 3.9)])
    for x, y, h in ((-2.25, 3.7, 270), (-2.25, 7.8, 270), (0.4, 3.6, 260)): K.mark('idle', x, y, 0, h, role='stand')
