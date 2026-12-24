# The purple store of hair bows and first earrings, after a photograph: one looks between two windows with slanted cheeks into a room where every wall is full from knee to head: white boards of cards between uprights, a purple band above with lit ceiling fields over it, a floor of grayish purple with a strip of strong purple at the door;
# posts of cards and stands with bags and hats close together in the middle, boxes of soft rings for the hair in all colors, a doorway with a purple curtain at the back; at the right behind the window the place where ears are pierced: a chair, a small counter, a neon sign in pink.
import math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent)); import parts as P, stores as ST, cases as C, fronts as S
from parts import At
ROOM, Q = C.begin('claires', 11.8, 3.2, 61, [-1.70, 1.70]); H, W, D = ROOM['h'], 4.53, 11.8
LOOKS = [dict(id='purple', suits=['jeweler'], seat='#5b36a8', metal='#d9d9de', nameInk='#5b36a8', word1=dict(text='ear\npiercing', face='pacifico', ink='#ff8fd0', rows=[1, 1]), word2=dict(text='buy 3\nget 3 free', face='josefinB', ink='#ffffff', back='#e23b8f', rows=[1, 0.7]), word3=dict(text='$5\nand up', face='josefinB', ink='#ffffff', back='#5b36a8', rows=[1, 0.5]))]
SIZES = dict(tablet_stand=(0.26, 0.2, 0.34), mirror_table=(0.24, 0.16, 0.38), cards_studs=(0.6, 0.02, 0.1, -0.1), cards_hoops=(0.6, 0.02, 0.1, -0.1), cards_drops=(0.6, 0.02, 0.1, -0.1), cards_chains=(0.6, 0.02, 0.1, -0.1), cards_bows=(0.6, 0.02, 0.1, -0.1))
CANDY = ('#ef7fb4', '#8fd0e8', '#b79be6', '#f6d15a', '#7fd0a6', '#ef6a6a', '#f3f0f5'); ALL = (*C.CARDS, 'cards_bows', 'cards_bows')
CHEAP = [('ware_ear_stud', None, None, '#ef7fb4'), ('ware_ear_hoop', None, None, C.SILVER), ('show_bangle', 'Bangle in a bright color', 8, '#8fd0e8'), ('ware_ear_gem', None, None, '#b79be6'), ('show_ring', 'Ring for a small finger', 5, C.GOLD), ('ware_chain', None, None, C.GOLD), ('ware_ear_drop', None, None, '#ef6a6a'), ('show_bracelet', 'Friendship bracelet', 9, C.SILVER)]


def build(K):
    f = P.fixtures(K); P.ghosts(K, SIZES); m = C.mats(K, body=K.paint('#5b36a8', 0.42, name='purple'), trim=K.paint('#d8d8de', 0.35, 0.7, name='wire'), wall=K.paint('#f2eff6', 0.55, name='board'), purple=K.paint('#5b36a8', 0.42, name='purple'), carpet=C.dye(K, 'carpet', '#7d718f'), mat=C.dye(K, 'linoleum', '#4f2f99', rough=0.5), tiles=C.dye(K, 'ceiling_tile', '#eeedf0'), lilac=K.paint('#a98fe0', 0.5, name='lilac'), pink=K.paint('#ef8fbe', 0.45, name='pink'))
    ST.shell(K, Q['P'], m['carpet'], {'all': m['purple']}, m['tiles'], [1, 2, 3], H, m['purple'], 0.12); At(K).quad('strip', [(-1.9, 0.02, 0.003), (1.9, 0.02, 0.003), (1.9, 1.7, 0.003), (-1.9, 1.7, 0.003)], m['mat']); own(K, m)
    walls(K, m, f); floor(K, m); piercing(K, m); over(K, m, f); marks(K); C.finish(K, 0.05, staff=('#6a4a9a', '#1f1f22'), light=0.65)
    K.cam('a', (0.2, -5.0, 1.62), (0.0, 6.0, 1.35), 25); K.cam('b', (-0.8, 1.2, 1.62), (1.6, 10.0, 1.2), 19); K.cam('c', (2.6, 10.6, 1.62), (-2.6, 2.0, 1.1), 20); K.cam('d', (1.0, 3.6, 1.6), (4.2, 1.4, 1.25), 21)


def own(K, m):
    def rings(A):      # soft rings for the hair, eight on two pegs
        for i in range(8): x, z = -0.10 + 0.20 * (i % 2), 0.0; b = -0.03 - 0.042 * (i // 2); n = 8; A.pipe('ring', [(x + 0.045 * math.cos(math.tau * j / n), b, z - 0.045 + 0.045 * math.sin(math.tau * j / n)) for j in range(n)], 0.018, K.paint(CANDY[i % 7], 0.8, name='soft%d' % (i % 7)), 4, 1, cyclic=True)
        [A.pipe('peg', [(x, 0, -0.004), (x, -0.21, 0.0)], 0.003, m['trim'], 5, 1) for x in (-0.10, 0.10)]
    P.own(K, 'cl_rings', rings)


def bay(K, A, a0, a1, m, i, id=None, soft=False):      # one board of cards between two uprights, 1.24 wide, from 0.3 to 2.15; or pegs with soft rings for the hair
    A.box('board', a0 + 0.02, -0.03, 0.26, a1 - 0.02, 0, 2.20, m['wall'], 0.002, 0); A.box('post', a0 - 0.018, -0.05, 0.12, a0 + 0.018, 0, 2.42, m['trim'], 0.002, 2); A.box('head', a0 + 0.02, -0.05, 2.22, a1 - 0.02, 0, 2.42, m['lilac'] if i % 3 else m['pink'], 0.003, 0); A.box('base', a0 + 0.02, -0.30, 0.0, a1 - 0.02, 0, 0.24, m['purple'], 0.004, 0)
    if soft: [A.put('cl_rings', a0 + 0.24 + 0.39 * j, -0.03, 0.62 + 0.30 * k, solid=False) for j in range(3) for k in range(5) if k != 1 or not id]
    else: C.card_rows(A, a0 + 0.03, a1 - 0.03, [0.44 + 0.158 * j for j in range(11) if j != 3 or not id], m, -0.032, i, CANDY, ALL)
    A.lamp('panel', (a0 + a1) / 2, -0.55, H - 0.06, aim=((a0 + a1) / 2, -0.03, 1.2), lm=520, k=4000, w=a1 - a0 - 0.2, d=0.06)
    A.put(('ware_hat_bucket', 'ware_handbag', 'ware_sling')[i % 3], a0 + 0.36 + 0.24 * (i % 3), -0.16, 0.241, 180 + 10 * (i % 3 - 1), 0.72, solid=False, tint=CANDY[(i * 2) % 7])
    if id: A.box('ledge', a0 + 0.04, -0.13, 0.955, a1 - 0.04, -0.03, 0.97, m['trim'], 0.002, 0); C.goods(A, id, a0 + 0.10, a1 - 0.10, -0.075, 0.97, C.trinkets(i, 5, 1.0, None, CHEAP), sort='rail', stand=0.50)


def walls(K, m, f):
    A, B, E = At(K, -W, 0, 90), At(K, W, 0, 270), C.side(K, Q, 2); w = 1.26
    for i in range(7): bay(K, A, 2.2 + w * i, 2.2 + w * (i + 1), m, i, 'L%d' % i if i < 5 else None, i == 5)
    for i in range(6): bay(K, B, -(3.5 + w * (i + 1)), -(3.5 + w * i), m, i + 2, 'R%d' % i if i > 1 else None, i in (0, 3))
    [K.block(*q) for q in ((-W, 2.2, -W + 0.32, 2.2 + 7 * w, 2.4), (W - 0.32, 3.5, W, 3.5 + 6 * w, 2.4), (-W, D - 0.32, -1.0, D, 2.4), (0.6, D - 0.32, W, D, 2.4))]
    for i, a in enumerate((0.3, 1.56, 5.2, 6.46, 7.72)): bay(K, E, a, a + w, m, i + 4, None, i == 3)
    a0, a1 = 3.6, 4.65; E.box('jamb', a0 - 0.06, -0.05, 0, a0, 0, 2.2, m['wall'], 0.003, 2); E.box('jamb', a1, -0.05, 0, a1 + 0.06, 0, 2.2, m['wall'], 0.003, 2); E.box('jamb', a0 - 0.06, -0.05, 2.14, a1 + 0.06, 0, 2.2, m['wall'], 0.003, 0); n = 40; V = [(a0 + (a1 - a0) * i / n, -0.03 - 0.022 * math.sin(i * 1.55), z) for z in (0.03, 2.14) for i in range(n + 1)]; E.mesh('curtain', V, [(i, i + 1, n + 2 + i, n + 1 + i) for i in range(n)], C.dye(K, 'velvet', '#6a45b8'), smooth=True); P.exit_sign(E, f, (a0 + a1) / 2, 2.5)
    for F, L in ((A, D), (B, D)): s = 1 if F is A else -1; F.box('band', min(0.0, s * L), -0.10, 2.62, max(0.0, s * L), 0, H, m['purple'], 0.004, 0); [F.pic('word2' if i % 2 else 'word3', s * (2.8 + 2.6 * i), 2.80, 0.78, 0.30, -0.105, 0.5, 0.1) for i in range(4)]


def stand(K, x, y, m, k, h=0):      # a round stand with bags on hooks and hats on top
    A = At(K, x, y, h); A.turn('foot', [[0.0, 0.0], [0.26, 0.0], [0.26, 0.02], [0.03, 0.05], [0.022, 0.08], [0.022, 1.52], [0.0, 1.53]], 0, 0, 0, m['trim'], 20)
    for z, r, n in ((1.42, 0.22, 5), (0.92, 0.22, 5)):
        A.pipe('ring', [(r * math.cos(math.tau * j / 14), r * math.sin(math.tau * j / 14), z) for j in range(14)], 0.007, m['trim'], 5, 1, cyclic=True)
        for j in range(n): t = math.tau * (j + 0.3 * (z > 1)) / n; q = 'ware_handbag' if (j + k) % 3 == 0 else 'ware_sling' if (j + k) % 3 == 1 else 'ware_tote'; A.at(r * math.sin(t), -r * math.cos(t), 180 - math.degrees(t)).put(q, 0, -0.04, z - 0.42, solid=False, s=0.78, tint=CANDY[(j * 2 + k) % 7])
    A.put('ware_hat_wide', 0, 0, 1.50, 180, solid=False, tint='#e9cf97'); A.block(-0.30, -0.30, 0.30, 0.30, 1.6)


def floor(K, m):
    kw = dict(body=m['purple'], rows=8, tints=CANDY, kinds=ALL, foot=m['dark'])
    for i, (x, y, h) in enumerate(((-2.55, 2.6, 170), (-1.15, 4.6, 185), (1.55, 5.0, 176), (-2.45, 6.4, 180), (0.3, 6.8, 190), (2.35, 7.6, 175))): C.tower(K, x, y, h, m, z1=1.62, first=i * 3, head=('word3', 'word2')[i % 2], id='T%d' % i if i < 4 else None, pool=C.trinkets(i * 2, 3, 1.0, None, CHEAP), **kw)
    stand(K, 0.35, 2.9, m, 0); stand(K, 2.75, 5.0, m, 2, 30); r = K.rnd
    for x, y in ((-0.2, 4.55), (-1.1, 7.6)):      # low bins of soft balls
        A = At(K, x, y, 180); A.box('bin', -0.34, -0.34, 0.06, 0.34, 0.34, 0.62, m['pink'], 0.01, 0); A.box('foot', -0.30, -0.30, 0, 0.30, 0.30, 0.06, m['dark'], 0); A.block(-0.34, -0.34, 0.34, 0.34, 0.7); [A.turn('ball', [[0.0, z - s]] + [[s * math.sin(t), z - s * math.cos(t)] for t in (0.6, 1.2, 1.9, 2.5)] + [[0.0, z + s]], -0.24 + 0.16 * (i % 4) + r.uniform(-0.02, 0.02), -0.24 + 0.16 * (i // 4) + r.uniform(-0.02, 0.02), 0, K.paint(CANDY[(i * 3) % 7], 0.85, name='soft%d' % ((i * 3) % 7)), 9) for i in range(16) for s, z in ((r.uniform(0.07, 0.085), 0.63 + r.uniform(0, 0.05)),)]
    E = At(K, 0.2, 9.35, 180); E.box('body', -1.1, 0.0, 0.08, 1.1, 0.62, 0.94, m['purple'], 0.004, 0); E.box('top', -1.12, -0.02, 0.94, 1.12, 0.64, 0.98, m['white'], 0.005, 0); E.box('toe', -1.05, 0.05, 0, 1.05, 0.58, 0.08, m['dark'], 0); E.block(-1.1, 0, 1.1, 0.62, 0.98); C.pay(K, E, 0.4, 0.98, 1.0); E.put('show_ears', -0.6, 0.2, 0.98, solid=False, tint=C.GOLD); C.card_rows(E, -1.05, -0.45, [0.80, 0.64, 0.48], m, -0.003, 1, CANDY, ALL)


def piercing(K, m):      # behind the right window
    A = At(K, W, 0, 270); A.box('wall', -3.4, -0.03, 0.12, -0.2, 0, 2.55, m['wall'], 0.003, 0); [C.framed(A, a, 1.75, 0.56, 0.80, m, m['white'], b=-0.03, pic='ad:' + p, deep=0.015, wide=0.012) for a, p in ((-0.75, 'hoops'), (-1.45, 'pearls'))]; C.framed(A, -2.55, 1.50, 0.62, 0.86, m, m['purple'], b=-0.03, pic='mirror', deep=0.03, wide=0.03)
    E = At(K, W - 0.42, 0, 270); E.box('counter', -3.05, 0.0, 0.08, -2.05, 0.40, 0.92, m['white'], 0.004, 0); E.box('top', -3.06, -0.01, 0.92, -2.04, 0.40, 0.95, m['purple'], 0.004, 0); E.block(-3.05, 0, -2.05, 0.4, 0.95); E.put('show_ears', -2.8, 0.2, 0.951, solid=False, tint=C.GOLD); E.put('show_box', -2.3, 0.18, 0.951, solid=False)
    x, y = 3.15, 1.75; K.put('stool_leather', x, y, h=300); K.mark('seat', x, y, 0.76, 300, sort='stool', role='client', id='S0', at=[2.62, 2.15]); K.mark('stand', 3.55, 2.30, 0, 200, role='clerk', at_seat='S0'); T = At(K, 2.55, 0.55, 180); T.pic('word1', 0, 2.25, 1.25, 0.62, 0.0, 0.5, 2.6); T.at(0, 0.004, 0).pic('word1', 0, 2.25, 1.25, 0.62, 0.0, 0.5, 2.6); [T.pipe('wire', [(a, 0.002, 2.55), (a, 0.002, H)], 0.0015, m['trim'], 4, 1) for a in (-0.5, 0.5)]; T.lamp('bulb', 0, -0.12, 2.2, lm=120, k=9000, r=0.2)
    B = At(K, 2.35, 0.75, 180); B.box('sign', -0.33, 0, 0.12, 0.33, 0.02, 1.12, m['white'], 0.003, 2); q, t = C.ad(K, 'pearls', 0.60, 0.72); B.face('ad', -0.30, 0.36, 0.30, 1.08, -0.003, q, t); B.pic('word3', 0, 0.24, 0.60, 0.18, -0.003); [B.box('foot', a - 0.02, -0.15, 0, a + 0.02, 0.17, 0.12, m['trim'], 0.002, 1) for a in (-0.28, 0.28)]
    G = At(K, -W, 0, 90); G.box('light', 0.35, -0.05, 0.40, 1.95, 0, 2.3, m['white'], 0.004, 0); C.card_rows(G, 0.42, 1.88, [0.62 + 0.17 * j for j in range(10)], m, -0.052, 5, CANDY, ALL); C.tower(K, -3.0, 0.95, 160, m, m['wall'], 1.5, rows=7, first=2, tints=('#8fd0e8', '#b79be6'), kinds=ALL)


def over(K, m, f):
    g = K.glow('#ffffff', 2.0); T = At(K)
    for x in (-2.55, 0.0, 2.55):
        for y in (1.5, 3.9, 6.3, 8.7, 11.0): T.quad('field', [(x - 0.60, y + 0.30, H - 0.006), (x + 0.60, y + 0.30, H - 0.006), (x + 0.60, y - 0.30, H - 0.006), (x - 0.60, y - 0.30, H - 0.006)], g); K.lamp('panel', x, y, H - 0.02, lm=2300, k=4100, w=1.2, d=0.6)
    [P.sprinkler(K, f, x, y, H) for x, y in ((-1.25, 2.7), (1.25, 5.1), (-1.25, 7.5))]; P.camera(K, f, 1.25, 0.8, H); P.smoke(K, f, 1.3, 9.9, H); P.vent(C.side(K, Q, 2), f, 2.2, 2.95, 0.6, 0.15)


def marks(K):
    a, b = -3.45, 3.45; C.ways(K, [(0, 0), (-0.6, 1.8), (-0.6, 3.6), (-1.95, 3.7), (-1.9, 5.5), (-0.5, 5.7), (0.7, 5.7), (0.8, 4.0), (-0.6, 3.6)], [(-1.95, 3.7), (a, 3.9), (a, 6.6), (a, 8.4), (-1.6, 8.6), (0.2, 8.6), (1.4, 8.5), (3.3, 8.8), (b, 6.6), (b, 4.3), (1.8, 3.9), (0.8, 4.0)], [(1.8, 3.9), (2.2, 2.2)], [(1.4, 8.5), (1.3, 6.2), (0.7, 5.7)]); C.staff_way(K, [(-0.8, 10.6), (1.2, 10.6), (2.0, 10.4), (1.4, 8.5)], [(2.2, 2.2), (2.5, 2.9), (3.62, 2.85), (3.6, 2.45)]); C.clerk(K, 2.35, 2.35, 70); C.clerk(K, -1.9, 5.3, 200)
    for x, y, h in ((-3.45, 5.2, 270), (3.4, 7.4, 90), (0.7, 5.6, 180), (-0.6, 2.7, 60), (-3.4, 7.8, 270)): K.mark('idle', x, y, 0, h, role='stand')
