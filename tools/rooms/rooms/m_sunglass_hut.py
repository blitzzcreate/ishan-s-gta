# The store of sunglasses, after a photograph taken straight through its door: white and full of light, a floor of long planks of pale warm stone that shines. On both sides shining fields with ten rows of glasses each, on the left between panels of honey colored slats, on the right in a wall of tall gray slats; the wall at the end in golden burr wood with the name in white letters and a large screen below it;
# in the middle two tables one behind the other, each a block of that golden wood with a chest of brushed steel growing out of it, trays of glasses, mirrors and small leaning signs on them, and posts with red lit sides; black tracks with lamps near the entrance. At the right behind the window a wall of yellow light, at the left posters on black frames.
import math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent)); import parts as P, stores as ST, cases as C, fronts as S
from parts import At
ROOM, Q = C.begin('sunglass_hut', 11.6, 3.5, 53, [-1.40, 1.40]); H, W, D = ROOM['h'], 4.57, 11.6
LOOKS = [dict(id='sale', suits=['optician'], nameInk='#ffffff', word1=dict(text='SUNNY\nDAYS\nSALE', face='anton', ink='#e01b62', back='#f8e27a', rows=[1, 1, 1]), word2=dict(text='SALE\nup to 50% off\nselected styles', face='anton', ink='#ffffff', back='#ee7a22', rows=[1, 0.32, 0.26]), word3=dict(text='50%\noff', face='anton', ink='#ffffff', back='#d6232f', rows=[1, 0.6]))]
SIZES = dict(tablet_stand=(0.26, 0.2, 0.34), mirror_table=(0.24, 0.16, 0.38), glasses_case_row=(0.5, 0.18, 0.08))


def build(K):
    f = P.fixtures(K); P.ghosts(K, SIZES); m = C.mats(K, body=C.dye(K, 'wood_oak', '#d7a660', rough=0.75), trim=K.paint('#c9ccce', 0.28, 1.0, name='chrome'), burr=C.dye(K, 'wood_slab', '#dcae6a', rough=0.75), slats=C.dye(K, 'wood_oak', '#8d8478', rough=0.9), gray=K.paint('#76736e', 0.55, name='gray'), wall=K.paint('#f4f3f0', 0.6, name='wall'), stone=C.dye(K, 'concrete_floor', '#dccfbd', rough=0.45), joint=K.paint('#bfb3a2', 0.8, name='joint'), red=K.glow('#ff4a22', 1.3), brushed=K.paint('#b7b9ba', 0.36, 1.0, name='brushed'))
    ST.shell(K, Q['P'], m['stone'], m['wall'], m['white'], [1, 2, 3], H, m['gray'], 0.08, slab=(1.2, 0.2), joint=m['joint']); right(K, m); left(K, m); end(K, m, f); tables(K, m); window(K, m); over(K, m, f); marks(K); C.finish(K, 0.03, staff=('#19191b', '#19191b'), light=1.25)
    K.cam('a', (0.0, -5.2, 1.62), (0.1, 6.0, 1.42), 25); K.cam('b', (-0.6, 1.0, 1.62), (1.6, 11.0, 1.4), 19); K.cam('c', (3.0, 10.2, 1.62), (-3.4, 2.0, 1.2), 20); K.cam('d', (0.9, 6.4, 1.62), (4.5, 5.0, 1.45), 22)


def slats(A, a0, a1, z0, z1, mat, w=0.075, d=0.045):
    n = max(1, round((a1 - a0) / w)); w = (a1 - a0) / n; [A.box('slat', a0 + w * i + 0.006, -d, z0, a0 + w * (i + 1) - 0.006, 0, z1, mat, 0.003, 2) for i in range(n)]


def right(K, m):      # tall gray slats, the shining fields let into them, a slat of oak between every two
    A = At(K, W, 0, 270); y0, n, w = 2.0, 6, 1.52; A.box('ground', -(y0 + n * w), -0.02, 0.08, -y0, 0, H, m['gray'], 0)
    for i in range(n):
        a1 = -(y0 + w * i); a0 = a1 - w; B = A.at(0, -0.02); slats(B, a0 + 0.10, a1, 2.24, H, m['slats'], 0.19); slats(B, a0 + 0.10, a1, 0.08, 0.70, m['slats'], 0.19); B.box('oak', a0, -0.10, 0.08, a0 + 0.10, 0, H, m['body'], 0.004, 2); C.lit_field(B, a0 + 0.13, a1 - 0.03, 0.74, 2.20, m, 10, 'R%d' % i, i * 2, sun=True, lm=380)


def left(K, m):
    A = At(K, -W, 0, 90); y0, n, w = 2.7, 5, 1.70
    for i in range(n):
        a0 = y0 + w * i; B = A.at(0, -0.02); slats(B, a0, a0 + 0.42, 0.08, H, m['body'], 0.07); C.lit_field(B, a0 + 0.45, a0 + w - 0.03, 0.74, 2.20, m, 10, 'L%d' % i, 1 + i * 2, sun=True, lm=380); B.box('base', a0 + 0.42, -0.14, 0.08, a0 + w, 0, 0.70, m['white'], 0.004, 0)
    C.framed(A, 1.85, 1.40, 1.05, 2.05, m, m['black'], pic='mirror', deep=0.05, wide=0.035)


def end(K, m, f):      # golden wood in tall sheets, the name, the screen, one more shining field
    B = C.side(K, Q, 2); L = B.long; n = 7; w = L / n
    for i in range(n): B.box('sheet', w * i + 0.002, -0.03, 0.08, w * (i + 1) - 0.002, 0, H, m['burr'], 0.003, i % 2 * 2)
    C.name(B, L / 2 + 0.1, 2.72, 2.7, 0.44, -0.045); C.screen(B, L / 2 + 0.1, 1.55, 2.60, 1.46, m, -0.03, 'ad:beach', m['black'], 1.2, deep=0.05); B.lamp('panel', L / 2 + 0.1, -0.14, 1.55, aim=(L / 2 + 0.1, -3, 1.2), lm=1300, k=4300, w=2.4, d=1.3); C.lit_field(B.at(0, -0.03), 1.55, 3.10, 0.80, 2.24, m, 9, 'E', 5, sun=True, lm=420); P.door(B.at(0, -0.03), L - 1.35, L - 0.45, 2.2, m['burr'], m['brushed'], frame=m['burr'], rows=((0.03, 0.97),)); P.exit_sign(B, f, L - 0.9, 2.55)


def leaning(A, a, b, z, w, h, slot, m): B = A.at(a, b, c=z); B.box('foot', -w / 2, -0.03, 0, w / 2, 0.07, 0.012, m['steel'], 0.002, 0); B.mesh('sign_back', [(-w / 2, 0.0, 0.01), (w / 2, 0.0, 0.01), (w / 2, 0.06, h), (-w / 2, 0.06, h), (-w / 2, 0.02, 0.01), (w / 2, 0.02, 0.01), (w / 2, 0.08, h), (-w / 2, 0.08, h)], [(4, 7, 6, 5), (3, 2, 6, 7), (4, 0, 3, 7), (1, 5, 6, 2)], m['black']); B.quad('slot_' + slot if slot[:3] != 'ad:' else 'ad', [(-w / 2, 0.0, 0.01), (w / 2, 0.0, 0.01), (w / 2, 0.06, h), (-w / 2, 0.06, h)], *((A.K.slot(slot, w, h, 0.4, 0.4), [(0, 0), (1, 0), (1, 1), (0, 1)]) if slot[:3] != 'ad:' else C.ad(A.K, slot[3:], w, h, 0.5)))


def tables(K, m):
    for k, y in enumerate((4.0, 6.9)):
        A = At(K, 0.05, y, 180); z = 0.94; A.box('block', -1.12, -0.42, 0, -0.42, 0.42, z - 0.05, m['burr'], 0.004, 2); A.box('top', -1.14, -0.44, z - 0.05, 1.16, 0.44, z, m['white'], 0.005, 0); A.box('chest', -0.42, -0.40, 0.50, 1.10, 0.40, z - 0.05, m['brushed'], 0.004, 0); [A.box('gap', -0.40, s * 0.401 - 0.001, 0.70, 1.08, s * 0.401 + 0.001, 0.703, m['dark'], 0) for s in (-1, 1)]; [A.box('leg', 1.10 - 0.03, b, 0, 1.10, b + 0.03, 0.50, m['trim'], 0.002, 2) for b in (-0.40, 0.37)]; A.box('foot', 1.07, -0.37, 0, 1.10, 0.37, 0.03, m['trim'], 0.002, 1); A.block(-1.14, -0.44, 1.16, 0.44, z)
        for s, h in ((-1, 180), (1, 0)):
            B = A.at(0, s * 0.44, h); [B.box('riser', a - 0.33, 0.07, z, a + 0.33, 0.25, z + 0.05 + 0.03 * (j % 2), m['white'], 0.003, 0) for j, a in enumerate((-0.72, 0.0, 0.72))]; [C.goods(B, 'T%d%d%d' % (k, s > 0, j), a - 0.31, a + 0.31, 0.11, z + 0.051 + 0.03 * (j % 2), C.specs(j * 3 + k + 4 * (s > 0), 4, True), sort='table') for j, a in enumerate((-0.72, 0.0, 0.72))]
        leaning(A, -0.45, 0.0, z, 0.42, 0.42, 'ad:sport', m); leaning(A, 0.42, 0.0, z, 0.40, 0.44, 'word3', m); A.put('mirror_table', 0.95, 0.0, z, 200, solid=False)
    for x in (-1.75, 1.85): A = At(K, x, 5.45, 180); A.box('post', -0.21, -0.21, 0, 0.21, 0.21, 1.04, m['white'], 0.004, 2); [A.at(0, 0, h).face('red', -0.17, 0.10, 0.17, 0.94, -0.212, m['red']) for h in (0, 90, 180, 270)]; A.lamp('panel', 0, -0.24, 0.5, aim=(0, -2, 0.2), lm=160, k=2000, w=0.3, d=0.8); A.block(-0.21, -0.21, 0.21, 0.21, 1.04); C.goods(A.at(0, -0.21), 'P%d' % (x > 0), -0.19, 0.19, 0.12, 1.041, C.specs(6 + (x > 0), 2, True), sort='table')
    E = At(K, 0.1, 9.35, 180); E.box('body', -1.1, 0.0, 0.08, 1.1, 0.62, 0.96, m['burr'], 0.004, 0); E.box('top', -1.12, -0.02, 0.96, 1.12, 0.64, 1.0, m['white'], 0.004, 0); E.box('toe', -1.05, 0.04, 0, 1.05, 0.58, 0.08, m['dark'], 0); E.block(-1.1, 0, 1.1, 0.62, 1.0); C.pay(K, E, 0.4, 1.0, 1.05); E.put('glasses_case_row', -0.5, 0.30, 1.0, solid=False)


def window(K, m):      # the wall of yellow light on the right, black frames with posters and white posts on the left, one more on the right
    A = At(K, W, 0, 270); A.box('case', -1.72, -0.10, 0.10, -0.22, 0, 3.1, m['black'], 0.004); A.pic('word1', -0.97, 1.60, 1.40, 2.90, -0.105, 0.5, 1.0); A.lamp('panel', -0.97, -0.16, 1.6, aim=(-0.97, -3, 1.0), lm=1500, k=3500, w=1.3, d=2.8)
    B = At(K, -2.95, 0.62, 180); [B.box('post', a, -0.012, 0, a + 0.022, 0.012, 2.0, m['black'], 0.002, 2) for a in (-0.78, 0.758)]; B.box('bar', -0.78, -0.012, 1.98, 0.78, 0.012, 2.0, m['black'], 0.002, 0); B.box('board', -0.72, -0.008, 1.12, 0.74, 0.010, 1.96, m['white'], 0.002, 0); B.pic('word2', 0.01, 1.54, 1.40, 0.78, -0.010, 0.5, 0.25); B.at(0, 0.012, 0).pic('word2', -0.01, 1.54, 1.40, 0.78, 0.0, 0.5, 0.25); B.block(-0.8, -0.1, 0.8, 0.25, 1.0)
    for i, a in enumerate((-0.52, 0.0, 0.52)): B.box('stand', a - 0.17, -0.10, 0, a + 0.17, 0.20, 0.86 + 0.05 * i, m['white'], 0.004, 2); B.face('orange', a - 0.15, 0.03, a + 0.15, 0.80 + 0.05 * i, -0.102, K.paint('#ee8a2c', 0.5, name='orange')); B.put('ware_sun_' + ('big', 'aviator', 'cat')[i], a, -0.02, 0.861 + 0.05 * i, solid=False, tint=C.DYE[i * 3 % 8])
    D = At(K, 2.35, 0.55, 180); D.box('stand', -0.30, -0.05, 0.05, 0.30, 0.05, 1.72, m['black'], 0.006, 2); D.box('foot', -0.34, -0.16, 0, 0.34, 0.16, 0.05, m['brushed'], 0.004, 0); D.pic('word2', 0, 1.22, 0.54, 0.80, -0.053, 0.5, 0.2); D.block(-0.34, -0.16, 0.34, 0.16, 1.7)


def over(K, m, f):
    T = At(K); L = lambda *q: [(t, p, 1.0) for t, p in q]; C.heads(K, (-4.0, 1.5), (4.0, 1.5), 3.32, L((0.06, (-3.3, 0.6, 1.2)), (0.16, (-2.7, 0.6, 1.0)), (0.38, (-0.7, 3.7, 0.9)), (0.62, (0.8, 3.7, 0.9)), (0.84, (2.4, 0.6, 1.2)), (0.94, (4.5, 2.6, 1.4))), m, 1300, 3350, 42, H); C.heads(K, (-2.4, 3.0), (-2.4, 10.4), 3.32, L((0.08, (-4.5, 3.6, 1.5)), (0.30, (-4.5, 5.6, 1.5)), (0.55, (-4.5, 7.4, 1.5)), (0.78, (-4.5, 9.2, 1.5)), (0.95, (-2.4, 11.6, 1.8))), m, 1200, 3350, 46, H)
    T.box('slot', 2.30, 2.8, H - 0.012, 2.46, 10.6, H, m['dark'], 0); C.cans(K, [(2.38, 3.2 + 1.45 * i) for i in range(6)], H - 0.012, m, 1100, 3300, 70); C.cans(K, [(x, y) for y in (2.6, 5.4, 8.2, 10.4) for x in (-0.9, 0.9)], H, m, 1000, 3300, 76); C.cans(K, [(-0.6, 0.6), (0.6, 0.6)], H, m, 900, 3300, 80); [P.sprinkler(K, f, x, y, H) for x, y in ((0, 3.4), (0, 7.4))]; P.camera(K, f, 0.0, 2.2, H); P.smoke(K, f, 0.3, 9.4, H)


def marks(K):
    a, b = -2.55, 2.65; C.ways(K, [(0, 0), (0, 2.6), (b, 3.0), (b, 5.4), (b, 8.0), (0.5, 8.3), (a, 8.0), (a, 5.4), (a, 3.0), (0, 2.6)], [(b, 5.4), (0.1, 5.45), (a, 5.4)]); C.staff_way(K, [(-1.6, 10.6), (1.6, 10.6), (3.7, 10.6)], [(-1.6, 10.6), (-1.9, 8.6)]); C.clerk(K, -1.5, 8.2, 200); C.clerk(K, 1.9, 3.1, 215)
    for x, y, h in ((3.5, 4.6, 90), (-3.4, 6.2, 270), (0.4, 3.2, 0), (0.2, 7.7, 180)): K.mark('idle', x, y, 0, h, role='stand')
