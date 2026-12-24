# The red and black store of glasses, after photographs: a floor of dark boards, a black ceiling. Along both walls black steel frames that carry thin white shelves full of glasses, upright tubes of light between them, a band of red pierced metal above, black chests below with white blocks in ranks on them, a pair of glasses on each;
# down the middle black riveted cubes and low red ones that glow, behind them a black post with a ring of neon; at the end a wall of weathered boards with the name in red neon and a red box of shelves. In the window a red pillar with waving lines, glass cases on red feet, a huge pair of glasses drawn in neon that hangs in the entrance.
import math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent)); import parts as P, stores as ST, cases as C, fronts as S
from parts import At
ROOM, Q = C.begin('ray_ban', 11.8, 3.7, 73, [-1.05, 1.05]); H, W, D = ROOM['h'], 2.935, 11.8
LOOKS = [dict(id='red', suits=['optician'], nameInk='#ff3a2a', word1=dict(text='NEW', face='anton', ink='#ffffff', back='#d8201c'), word2=dict(text='KEEP\nYOUR\nCOOL', face='anton', ink='#ffd9d2', back='#b91a17', rows=[1, 1, 1, 1]))]
SIZES = dict(tablet_stand=(0.26, 0.2, 0.34), mirror_table=(0.24, 0.16, 0.38), glasses_case_row=(0.5, 0.18, 0.08))


def build(K):
    f = P.fixtures(K); P.ghosts(K, SIZES); m = C.mats(K, body=K.paint('#1b1b1e', 0.42, name='black_steel'), trim=K.paint('#1b1b1e', 0.42, 0.3, name='black_edge'), red=K.paint('#cf1f1b', 0.40, name='red'), mesh=C.dye(K, 'metal_pierced', '#c51c18'), wall=K.paint('#aaa59c', 0.65, name='wall'), black=K.paint('#17171a', 0.45, name='black'), floor=C.dye(K, 'wood_floor_dark', '#4a3b33'), boards=C.dye(K, 'wood_barn', '#5a4f49'), neon=K.glow('#ff3a22', 5.0), glowred=K.glow('#ff2a18', 1.7), tube=K.glow('#ffffff', 3.2), track=K.paint('#101012', 0.5, name='track'))
    ST.shell(K, Q['P'], m['floor'], {1: m['wall'], 2: m['boards'], 3: m['wall']}, m['black'], [1, 2, 3], H, m['black'], 0.10)
    for s in (-1, 1): side(K, m, s)
    middle(K, m); end(K, m, f); window(K, m); over(K, m, f); marks(K); C.finish(K, 0.05, staff=('#1c1c1e', '#2f3a4a'), light=1.5)
    K.cam('a', (0.1, -4.8, 1.62), (0.0, 6.0, 1.45), 25); K.cam('b', (-0.5, 1.1, 1.62), (1.3, 10.0, 1.3), 19); K.cam('c', (0.9, 9.4, 1.62), (-1.4, 1.0, 1.15), 20); K.cam('d', (0.9, 4.2, 1.6), (-2.9, 5.6, 1.3), 21)


def side(K, m, s):      # one long wall: six bays in black frames
    A = At(K, s * W, 0, 270 if s > 0 else 90); n, w, y0 = 6, 1.42, 1.9; at = (lambda i: -(y0 + w * (i + 1))) if s > 0 else (lambda i: y0 + w * i); lo, hi = at(n - 1) if s > 0 else y0, -y0 if s > 0 else y0 + n * w; A.box('band', lo, -0.24, 2.62, hi, 0, 3.32, m['mesh'], 0.004, 0); A.box('bandlight', lo, -0.235, 2.60, hi, -0.20, 2.615, m['led'], 0); A.box('chest', lo, -0.50, 0.08, hi, 0, 0.74, m['black'], 0.004, 0); A.box('toe', lo, -0.46, 0, hi, 0, 0.08, m['dark'], 0); A.block(lo, -0.50, hi, 0, 0.9)
    for i in range(n + 1): a = lo + w * i; [A.box('post', a - 0.02, b, 0.74, a + 0.02, b + 0.04, 2.62, m['body'], 0.003, 2) for b in (-0.24, -0.04)]; A.box('tie', a - 0.02, -0.24, 2.40, a + 0.02, 0.0, 2.44, m['body'], 0.003, 1); (A.box('tube', a + 0.035, -0.13, 0.98, a + 0.065, -0.10, 2.38, m['tube'], 0.008, 2), A.lamp('panel', a + 0.05, -0.20, 1.7, aim=(a + 0.05, -2.4, 1.0), lm=430, k=4300, w=0.05, d=1.4)) if i < n else None
    for i in range(n):
        a = lo + w * i; j = n - 1 - i if s > 0 else i; id = ('R' if s > 0 else 'L') + str(j); C.rows_of(A, a + 0.10, a + w - 0.04, [1.02 + 0.165 * k for k in range(8)], m, 0.13, -0.03, first=j * 2 + (s > 0), real=2 if j < 5 else None, id=id, sun=j % 3 != 2); q = 6
        for r in range(2): [A.box('block', a + 0.14 + (w - 0.24) * (k + 0.5) / q - 0.075, -0.46 + 0.17 * r, 0.74, a + 0.14 + (w - 0.24) * (k + 0.5) / q + 0.075, -0.33 + 0.17 * r, 0.80 + 0.06 * r, m['white'], 0.003, 0) for k in range(q)]; A.put(('frames_sun_a', 'frames_sport', 'frames_sun_b', 'frames_a')[(j + r) % 4], a + 0.14 + (w - 0.24) / 2, -0.395 + 0.17 * r, 0.80 + 0.06 * r, solid=False, s=1.04)
        C.framed(A, a + w / 2, 2.24, w - 0.3, 0.30, m, m['black'], b=-0.10, pic='ad:' + ('sun', 'beach', 'sport', 'pile', 'round', 'case')[j], deep=0.02, wide=0.01)


def cube(K, A, w, h, m, mat, glow=False):
    if glow: A.box('frame', -w / 2, -w / 2, 0, w / 2, w / 2, h, m['red'], 0.006, 2); [A.at(0, 0, t).face('mesh', -w / 2 + 0.04, 0.05, w / 2 - 0.04, h - 0.05, -w / 2 - 0.002, m['glowred']) for t in (180, 90, 0, 270)]; A.lamp('bulb', 0, -w / 2 - 0.06, h / 2, lm=120, k=1500, r=0.1)
    else: A.box('cube', -w / 2, -w / 2, 0, w / 2, w / 2, h, mat, 0.006, 2); [A.at(0, 0, t).turn('rivet', [[0.0, 0.0], [0.008, 0.0], [0.007, 0.005], [0.0, 0.006]], a, -w / 2, c, m['steel'], 7, 1) for t in (180, 0) for a in (-w / 2 + 0.035, w / 2 - 0.035) for c in (0.05, h / 2, h - 0.05)]
    A.block(-w / 2, -w / 2, w / 2, w / 2, h)


def middle(K, m):
    for i, (x, y, w, h, red) in enumerate(((-0.28, 3.6, 0.60, 0.92, 0), (0.36, 3.45, 0.56, 0.62, 1), (0.02, 4.25, 0.56, 0.52, 1), (0.35, 4.75, 0.58, 1.02, 0), (-0.30, 7.45, 0.60, 0.86, 0), (0.34, 7.6, 0.56, 0.58, 1))):
        A = At(K, x, y, {2: 270, 3: 90}.get(i, 180) + (i * 7) % 9 - 4); cube(K, A, w, h, m, m['black'], red); A.box('block', -0.12, -0.09, h, 0.12, 0.09, h + 0.06, m['white'], 0.003, 0); A.pic('word1', 0, h + 0.03, 0.14, 0.04, -0.0915) if i % 2 == 0 else None; B = A.at(0, -w / 2); C.goods(B, 'M%d' % i, -0.10, 0.10, w / 2 - 0.05, h + 0.061, C.specs(i * 3 + 1, 1, True), sort='table', stand=0.38)
    A = At(K, 0.05, 5.75, 180); A.box('post', -0.32, -0.10, 0.10, 0.32, 0.10, 2.35, m['black'], 0.006, 2); A.box('foot', -0.36, -0.22, 0, 0.36, 0.22, 0.10, m['dark'], 0.004, 0); A.block(-0.36, -0.22, 0.36, 0.22, 2.35)
    for t in (180, 0): B = A.at(0, 0, t); B.pipe('ring', [(0.17 * math.cos(math.tau * j / 28), -0.115, 1.78 + 0.17 * math.sin(math.tau * j / 28)) for j in range(28)], 0.011, m['neon'], 7, 1, cyclic=True); B.lamp('bulb', 0, -0.30, 1.78, lm=130, k=1900, r=0.16); C.screen(B, 0, 1.32, 0.34, 0.46, m, -0.10, 'ad:round', m['steel'], 1.1); [B.box('line', a, -0.106, 0.2, a + 0.008, -0.101, 2.25, m['neon'], 0) for a in (-0.30, 0.292)]


def end(K, m, f):
    B = C.side(K, Q, 2); L = B.long; C.name(B, L / 2 + 0.1, 2.62, 1.5, 0.50, -0.03); B.lamp('bulb', L / 2 + 0.1, -0.25, 2.6, lm=260, k=1700, r=0.2); a0, a1 = 1.55, 3.35; B.box('case', a0, -0.26, 1.05, a1, 0, 2.18, m['red'], 0.004, 0); B.face('in', a0 + 0.05, 1.10, a1 - 0.05, 2.13, -0.262, m['black']); [B.box('shelf', a0 + 0.05, -0.40, z - 0.02, a1 - 0.05, -0.26, z, m['red'], 0.003, 0) for z in (1.32, 1.68)]; [B.put(q, (a0 + a1) / 2, -0.33, z, solid=False, s=1.1) for q, z in (('frames_sun_a', 1.32), ('frames_sun_b', 1.68))]; B.pic('word1', (a0 + a1) / 2, 1.96, 0.7, 0.22, -0.266, 0.5, 0.3)
    E = At(K, 0, 9.55, 180); E.box('body', -0.95, 0, 0.08, 0.95, 0.60, 0.95, m['red'], 0.004, 0); E.box('top', -0.97, -0.02, 0.95, 0.97, 0.62, 1.0, m['black'], 0.004, 0); E.box('toe', -0.9, 0.05, 0, 0.9, 0.56, 0.08, m['dark'], 0); E.block(-0.95, 0, 0.95, 0.6, 1.0); C.pay(K, E, 0.3, 1.0, 1.0); E.put('glasses_case_row', -0.55, 0.28, 1.0, solid=False); P.door(B, L - 1.15, L - 0.30, 2.15, m['black'], m['steel'], frame=m['black'], rows=((0.03, 0.97),)); P.exit_sign(B, f, L - 0.72, 2.42); C.framed(At(K, -W, 0, 90), 11.05, 1.45, 0.70, 1.70, m, m['black'], pic='mirror', deep=0.03, wide=0.03)


def glasses(A, a, c, w, m, b=0.0):      # a pair of glasses drawn in neon: two lenses, a bridge, the ends turned up
    r = w * 0.20; L = lambda s: [(a + s * (w * 0.25 + r * 1.08 * math.copysign(abs(math.cos(t)) ** 0.72, math.cos(t))), b, c + r * 0.80 * math.copysign(abs(math.sin(t)) ** 0.8, math.sin(t)) * (1.0 if math.sin(t) > 0 else 1.12)) for t in (math.tau * j / 26 for j in range(26))]
    for s in (-1, 1): A.pipe('neon', L(s), 0.012, m['neon'], 6, 1, cyclic=True); A.pipe('neon', [(a + s * (w * 0.25 + r * 0.9), b, c + r * 0.62), (a + s * (w * 0.5 + 0.02), b, c + r * 0.95), (a + s * (w * 0.5 + 0.05), b + 0.02, c + r * 0.5)], 0.012, m['neon'], 6, 3)
    A.pipe('neon', [(a - w * 0.045, b, c + r * 0.30), (a, b, c + r * 0.48), (a + w * 0.045, b, c + r * 0.30)], 0.012, m['neon'], 6, 3)


def window(K, m):
    A = At(K, -2.35, 1.42, 180); A.box('pillar', -0.30, -0.12, 0, 0.30, 0.12, 3.45, m['red'], 0.004, 2); n = 30; o = K.paint('#ff8a3c', 0.45, name='line'); V, F = [], []
    for k in range(34):
        z = 0.10 + 0.098 * k
        for i in range(n + 1): x = -0.295 + 0.59 * i / n; y = z + 0.10 * math.sin(3.4 * x + 0.55 * k * 0.4) * math.exp(-((z - 1.75) / 1.1) ** 2) * 1.6 + 0.03 * math.sin(9 * x + k * 0.5); y = min(3.42, max(0.02, y)); V += [(x, -0.1215, y), (x, -0.1215, y + 0.022)]
        F += [(q, q + 2, q + 3, q + 1) for q in (k * 2 * (n + 1) + 2 * i for i in range(n))]
    A.mesh('waves', V, F, o); A.block(-0.30, -0.12, 0.30, 0.12, 3.4)
    for i, (x, y) in enumerate(((-2.45, 0.62), (-1.62, 0.62), (2.35, 0.62))): B = At(K, x, y, 180); C.case(B.at(0, -0.24), -0.36, 0.36, dict(m, body=m['red'], trim=m['black']), None, z=0.98, deep=0.48, glass=0.30, lm=420); B.box('block', -0.26, -0.08, 0.681, 0.26, 0.10, 0.74, m['white'], 0.003, 0); [B.put('ware_sun_' + q, a, 0.0, 0.741, solid=False, tint=C.DYE[(i + k) * 2 % 8]) for k, (q, a) in enumerate(((('big', 'round', 'aviator')[i], -0.13), (('square', 'cat', 'oval')[i], 0.13)))]; B.pic('word1', 0, 0.34, 0.40, 0.16, -0.236, 0.5, 0.2)
    D = At(K, 2.45, 1.45, 180); D.box('board', -0.36, -0.03, 0, 0.36, 0.03, 2.75, m['red'], 0.004, 2); D.pic('word2', 0, 1.98, 0.62, 1.20, -0.032, 0.5, 0.25); q, t = C.ad(K, 'round', 0.62, 0.72, 0.3); D.face('ad', -0.31, 0.60, 0.31, 1.32, -0.032, q, t); D.block(-0.36, -0.05, 0.36, 0.05, 2.75)
    G = At(K, 0, 2.35, 180); glasses(G, 0.0, 2.72, 1.75, m); G.lamp('bulb', 0, -0.2, 2.65, lm=300, k=1700, r=0.3); [G.pipe('wire', [(a, 0, 2.95), (a, 0, H)], 0.002, m['steel'], 4, 1) for a in (-0.45, 0.45)]


def over(K, m, f):
    T = At(K); [T.box('slot', x - 0.09, 1.2, H - 0.02, x + 0.09, 10.8, H, m['dark'], 0) for x in (-1.35, 1.35)]; C.heads(K, (-1.35, 1.6), (-1.35, 10.4), H - 0.06, [(t, (-2.7, 1.6 + 8.8 * t + 0.1, 1.3), 1.0) for t in (0.05, 0.21, 0.37, 0.53, 0.69, 0.85)] + [(0.98, (-0.4, 11.7, 1.8), 1.0)], m, 1100, 3900, 50, H); C.heads(K, (1.35, 1.6), (1.35, 10.4), H - 0.06, [(t, (2.7, 1.6 + 8.8 * t + 0.1, 1.3), 1.0) for t in (0.05, 0.21, 0.37, 0.53, 0.69, 0.85)] + [(0.98, (0.6, 11.7, 1.8), 1.0)], m, 1100, 3900, 50, H)
    C.heads(K, (0.0, 1.0), (0.0, 9.2), H - 0.06, [(t, p, 1.0) for t, p in ((0.02, (-1.9, 0.6, 0.9)), (0.06, (2.2, 0.6, 0.9)), (0.33, (-0.2, 3.6, 0.9)), (0.45, (0.2, 4.6, 0.8)), (0.78, (0.0, 7.5, 0.8)), (0.97, (0.0, 9.8, 1.0)))], m, 1200, 3900, 44, H); P.sprinkler(K, f, 0.7, 3.0, H); P.sprinkler(K, f, 0.7, 7.0, H); P.camera(K, f, -0.7, 2.0, H)


def marks(K):
    a, b = -1.45, 1.45; C.ways(K, [(0, 0), (0, 1.7), (b, 3.0), (b, 5.7), (b, 8.0), (0.3, 8.8), (a, 8.0), (a, 5.7), (a, 3.0), (0, 1.7)], [(b, 6.4), (0.0, 6.55), (a, 6.4)]); C.staff_way(K, [(-1.5, 10.7), (0.4, 10.6), (1.6, 10.8)], [(-1.5, 10.7), (-1.55, 8.4)]); C.clerk(K, 1.1, 8.3, 230); C.clerk(K, -1.0, 2.5, 160)
    for x, y, h in ((-1.5, 4.4, 270), (1.5, 6.9, 90), (0.75, 2.9, 200)): K.mark('idle', x, y, 0, h, role='stand')
