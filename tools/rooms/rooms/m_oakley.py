# The store of sports glasses in the gray steel box, after a photograph through its window: a high white and gray room with a floor of gray concrete. The first thing one sees is a great ring of light under the ceiling; along both walls steel shelves full of glasses that shine from behind, tall pictures over them, at the end the name in blue light over a wall of goggles;
# in the middle low gray blocks with wraparound glasses on angled stands, a bench to sit on, helmets on a shelf. The window, with a figure in winter clothes and a blue flag, belongs to the store front.
import math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent)); import parts as P, stores as ST, cases as C, fronts as S
from parts import At
ROOM, Q = C.begin('oakley', 12.6, 3.8, 89, [-2.90, -1.60], filled=0); H, W, D = ROOM['h'], 3.755, 12.6
LOOKS = [dict(id='ring', suits=['optician'], nameInk='#3fb4ff', word1=dict(text='ORIGINALS', face='mont', ink='#ffffff', back='#23262b'), word2=dict(text='BUILT\nTO MOVE', face='anton', ink='#ffffff', back='#1658b8', rows=[1, 1]))]
SIZES = dict(tablet_stand=(0.26, 0.2, 0.34), mirror_table=(0.24, 0.16, 0.38), glasses_case_row=(0.5, 0.18, 0.08))
WRAP = ('sport', 'rect', 'sport', 'square', 'half')


def build(K):
    f = P.fixtures(K); P.ghosts(K, SIZES); m = C.mats(K, body=K.paint('#8e9296', 0.45, name='gray_block'), trim=K.paint('#5b5f64', 0.35, 0.8, name='gunmetal'), wall=K.paint('#eceded', 0.62, name='wall'), floor=C.dye(K, 'concrete_floor', '#959390'), coal=K.paint('#33363b', 0.45, name='coal'), blue=K.glow('#2f8dff', 2.2), ring=K.glow('#ffffff', 3.0), green=K.glow('#b6ff8a', 1.0))
    ST.shell(K, Q['P'], m['floor'], {1: m['wall'], 2: m['coal'], 3: m['wall']}, m['white'], [1, 2, 3], H, m['trim'], 0.10)
    for s in (-1, 1): side(K, m, s)
    end(K, m, f); middle(K, m); over(K, m, f); marks(K); C.finish(K, 0.06, staff=('#1b1c1e', '#3a3c40'))
    K.cam('a', (1.6, -4.8, 1.75), (-0.6, 6.0, 1.7), 24); K.cam('b', (-2.2, 1.0, 1.62), (1.6, 10.5, 1.5), 19); K.cam('c', (2.0, 10.4, 1.62), (-1.6, 1.0, 1.2), 20); K.cam('d', (0.4, 5.0, 1.6), (-3.7, 6.0, 1.5), 21)


def side(K, m, s):      # five bays of a wall: a steel frame, a shining field with rows of glasses, drawers of steel below, a tall picture or a word above
    A = At(K, s * W, 0, 270 if s > 0 else 90); n, w, y0 = 5, 1.86, 1.9; lo = -(y0 + n * w) if s > 0 else y0
    for i in range(n):
        a, j = lo + w * i, (n - 1 - i if s > 0 else i); [A.box('post', *q, m['trim'], 0.004, 2) for q in ((a, -0.32, 0, a + 0.05, 0, 3.30), (a + w - 0.05, -0.32, 0, a + w, 0, 3.30))]; [A.box('beam', a + 0.05, -0.32, z, a + w - 0.05, 0, z + 0.04, m['trim'], 0.004, 0) for z in (0.78, 2.26, 3.26)]; C.lit_field(A.at(0, 0), a + 0.08, a + w - 0.08, 0.86, 2.22, m, 8, ('R' if s > 0 else 'L') + str(j), j * 2 + (s > 0), sun=j % 2 == 0, deep=0.15, lm=430, k=4200, only=WRAP, kinds=('frames_sport', 'frames_sun_a', 'frames_sport', 'frames_sun_b'))
        [A.box('drawer', a + 0.055, -0.33, 0.10 + 0.225 * k, a + w - 0.055, -0.02, 0.10 + 0.225 * (k + 1) - 0.006, m['body'], 0.004, 0) for k in range(3)]; A.box('light', a + 0.05, -0.325, 0.770, a + w - 0.05, -0.31, 0.780, m['blue'] if s > 0 else m['green'], 0)
        if j % 2: A.pic('word1' if s < 0 else 'word2', a + w / 2, 2.78, w - 0.2, 0.86, -0.05, 0.5, 0.35)
        else: C.framed(A, a + w / 2, 2.78, w - 0.2, 0.86, m, m['trim'], b=-0.03, pic='ad:' + ('sport', 'beach', 'sun')[j // 2], deep=0.02, wide=0.01, glow=0.4)
    A.block(lo, -0.34, lo + n * w, 0, 3.3)


def end(K, m, f):
    B = C.side(K, Q, 2); L = B.long; C.name(B, L / 2, 3.02, 3.0, 0.52, -0.03); B.lamp('panel', L / 2, -0.2, 3.0, aim=(L / 2, 0, 2.7), lm=700, k=9000, w=2.8, d=0.3); C.lit_field(B, 1.0, 3.6, 1.0, 2.5, m, 7, None, 2, sun=True, deep=0.2, lm=430, k=4200, kinds=('frames_sport', 'frames_sun_a')); C.lit_field(B, 3.9, 6.4, 1.0, 2.5, m, 7, None, 5, sun=True, deep=0.2, lm=430, k=4200, kinds=('frames_sun_b', 'frames_sport')); E = At(K, 0.1, D - 2.2, 180); E.box('body', -1.4, 0, 0.08, 1.4, 0.66, 0.96, m['body'], 0.004, 0); E.box('top', -1.42, -0.02, 0.96, 1.42, 0.68, 1.0, m['coal'], 0.004, 0); E.box('toe', -1.35, 0.05, 0, 1.35, 0.6, 0.08, m['dark'], 0); E.box('line', -1.4, -0.004, 0.92, 1.4, 0.0, 0.935, m['blue'], 0); E.block(-1.4, 0, 1.4, 0.66, 1.0); C.pay(K, E, 0.5, 1.0, 1.05); E.put('glasses_case_row', -0.8, 0.3, 1.0, solid=False)
    P.door(B, 0.10, 0.90, 2.15, m['coal'], m['steel'], frame=m['coal'], rows=((0.03, 0.97),)); P.exit_sign(B, f, 0.5, 2.45); A = At(K, W, 0, 270); C.framed(A, -11.85, 1.45, 0.75, 1.75, m, m['trim'], pic='mirror', deep=0.03, wide=0.03)


def middle(K, m):      # gray blocks with sloping stands, a bench
    for i, (x, y, w, h) in enumerate(((0.75, 3.55, 1.7, 0.88), (-0.55, 5.45, 1.9, 0.78), (0.75, 7.35, 1.7, 0.88))):
        A = At(K, x, y, 180); C.plinth(A, 0, 0, w, 0.78, h, m['body'], 0.006); A.box('line', -w / 2 - 0.002, -0.392, h - 0.09, w / 2 + 0.002, 0.392, h - 0.075, m['ring'], 0)
        for s, t in ((-1, 180), (1, 0)):
            B = A.at(0, 0, t); V = [(-w / 2 + 0.10, -0.33, h), (w / 2 - 0.10, -0.33, h), (w / 2 - 0.10, -0.03, h), (-w / 2 + 0.10, -0.03, h), (-w / 2 + 0.10, -0.33, h + 0.03), (w / 2 - 0.10, -0.33, h + 0.03), (w / 2 - 0.10, -0.05, h + 0.17), (-w / 2 + 0.10, -0.05, h + 0.17), (w / 2 - 0.10, -0.03, h + 0.17), (-w / 2 + 0.10, -0.03, h + 0.17)]; B.mesh('stand', V, [(0, 1, 5, 4), (4, 5, 6, 7), (7, 6, 8, 9), (9, 8, 2, 3), (1, 2, 8, 6, 5), (0, 4, 7, 9, 3)], m['white']); n = 5; L = C.specs(i * 3 + (s > 0), n, i != 1, WRAP); u = (w - 0.3) / n
            C.goods(B.at(0, -0.39), 'M%d%d' % (i, s > 0), -w / 2 + 0.15, w / 2 - 0.15, 0.15, h + 0.077, L, sort='table')
    A = At(K, -1.15, 7.75, 180); A.box('seat', -0.55, -0.20, 0.36, 0.55, 0.20, 0.45, C.dye(K, 'leather', '#2a2b2e'), 0.02, 0); [A.box('leg', a, -0.18, 0, a + 0.04, 0.18, 0.36, m['trim'], 0.003, 1) for a in (-0.48, 0.44)]; A.block(-0.55, -0.2, 0.55, 0.2, 0.45); [K.mark('seat', *A.xy(a, 0), 0.45, 180, sort='bench', at=A.xy(a, -0.55)) for a in (-0.28, 0.28)]


def over(K, m, f):      # the great ring of light, tracks
    A = At(K, 0.65, 3.4); R, r, z, n = 1.05, 0.93, 3.10, 48; c = [(math.cos(math.tau * i / n), math.sin(math.tau * i / n)) for i in range(n)]; V = [(a * q, b * q, h) for q, h in ((R, z), (r, z), (r, z + 0.10), (R, z + 0.10)) for a, b in c]; ring = lambda i, j: [(i * n + (k + 1) % n, i * n + k, j * n + k, j * n + (k + 1) % n) for k in range(n)]; A.mesh('ring', V, ring(0, 1), m['ring'], smooth=True); A.mesh('ring_side', V, ring(1, 2) + ring(2, 3) + ring(3, 0), m['white'], smooth=True); [A.pipe('wire', [(R * 0.94 * math.cos(t), R * 0.94 * math.sin(t), z + 0.1), (R * 0.94 * math.cos(t), R * 0.94 * math.sin(t), H)], 0.0025, m['steel'], 4, 1) for t in (0.4, 2.5, 4.6)]; [K.lamp('panel', 0.65 + math.cos(t), 3.4 + math.sin(t), z - 0.01, lm=850, k=3800, w=0.35, d=0.35) for t in (math.tau * i / 6 for i in range(6))]
    C.heads(K, (-1.9, 1.2), (-1.9, 10.8), H - 0.06, [(t, (-3.6, 1.2 + 9.6 * t, 1.6), 1.0) for t in (0.10, 0.30, 0.50, 0.70, 0.90)] + [(0.40, (-0.6, 5.4, 0.8), 1.0), (0.98, (-1.2, 12.5, 1.8), 1.1)], m, 1300, 3800, 48, H); C.heads(K, (1.9, 1.2), (1.9, 10.8), H - 0.06, [(t, (3.6, 1.2 + 9.6 * t, 1.6), 1.0) for t in (0.10, 0.30, 0.50, 0.70, 0.90)] + [(0.62, (0.8, 7.3, 0.9), 1.0), (0.98, (1.5, 12.5, 1.8), 1.1)], m, 1300, 3800, 48, H); C.cans(K, [(-0.4, 6.0), (0.4, 8.6), (-2.2, 0.8), (0.0, 0.8)], H, m, 1200, 3800, 80)
    P.sprinkler(K, f, -0.8, 2.4, H); P.sprinkler(K, f, -0.4, 7.0, H); P.camera(K, f, -1.0, 1.0, H)


def marks(K):
    a, b = -2.35, 2.45; C.ways(K, [(-2.25, 0), (-2.2, 2.0), (-1.1, 3.4), (-1.9, 5.4), (a, 7.0), (-1.9, 9.2), (0.1, 9.6), (b, 9.0), (b, 7.2), (b, 5.4), (b, 3.4), (0.6, 2.2), (-2.2, 2.0)], [(-1.9, 5.4), (-0.4, 6.4), (0.9, 5.6), (b, 5.4)], [(-1.1, 3.4), (0.6, 4.45), (b, 4.4)]); C.staff_way(K, [(-1.8, 11.6), (1.9, 11.6)], [(-1.8, 11.6), (-1.95, 9.6), (-1.9, 9.2)]); C.clerk(K, 1.25, 9.2, 215); C.clerk(K, -0.7, 2.4, 190)
    for x, y, h in ((-2.6, 5.9, 270), (2.6, 8.0, 90), (0.8, 4.4, 180), (-0.5, 6.3, 180)): K.mark('idle', x, y, 0, h, role='stand')
