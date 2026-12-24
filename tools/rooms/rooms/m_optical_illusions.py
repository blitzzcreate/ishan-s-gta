# The optician behind the gate of brown boards, after a photograph: a store that lies askew behind its front, a floor of warm brown hardwood, cream walls and one wall of deep green. Along the right wall tall cases of glass on black chests, lit from above, five shelves of glasses in each under a black cornice; left of the way a black counter bent in a wide bow with a glass case on top;
# a small chandelier of crystal over it, a desk with a screen behind, a golden post with sunglasses, in the window at the left a table and two chairs where eyes are measured.
import math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent)); import parts as P, stores as ST, cases as C, fronts as S
from parts import At
ROOM, Q = C.begin('optical_illusions', None, 3.5, 83, [-2.40, 1.55]); H = ROOM['h']; LOOKS = [dict(id='bow', suits=['optician'], seat='#2b2b2d', wood='#2a2320', nameInk='#f3efe6')]
Q = dict(Q, P=[*Q['P'][:3], [-4.17, 8.13], [-9.445, 2.855], Q['P'][5]], opened=[0, 5], closed=[1, 2, 3, 4]); ROOM.update(outline=Q['P'], w=18.89, d=8.13)      # (what lies farther back is the workshop)
SIZES = dict(tablet_stand=(0.26, 0.2, 0.34), mirror_table=(0.24, 0.16, 0.38), glasses_case_row=(0.5, 0.18, 0.08), chandelier_drops=(1.0, 1.0, 0.8, -0.8), phoropter=(0.35, 0.2, 0.3), lens_bench=(1.0, 0.6, 0.9))


def build(K):
    f = P.fixtures(K); P.ghosts(K, SIZES); m = C.mats(K, body=K.paint('#1a1a1b', 0.34, name='black_gloss'), trim=K.paint('#1d1d1f', 0.4, 0.3, name='black_edge'), deck=C.dye(K, 'plush', '#e9e6e0'), slide=K.paint('#2a2a2b', 0.4, name='slide'), wall=K.paint('#ece2cd', 0.66, name='cream_wall'), green=K.paint('#26332c', 0.55, name='green'), floor=C.dye(K, 'wood_floor_dark', '#7a5136'), gold=K.paint('#b98a3e', 0.3, 1.0, name='gold'), white=K.paint('#f2efe8', 0.5, name='white'))
    ST.shell(K, Q['P'], m['floor'], {2: m['wall'], 3: m['green'], 4: m['wall'], 1: m['wall']}, m['white'], [1, 2, 3, 4], H, m['body'], 0.10); wall(K, m); bow(K, m); back(K, m, f); corner(K, m); over(K, m, f); marks(K); C.finish(K, 0.06, staff=('#2a2a2e', '#2a2a2e'), light=1.2)
    K.cam('a', (0.6, -4.8, 1.62), (-2.2, 4.4, 1.3), 24); K.cam('b', (0.9, 0.8, 1.62), (-5.4, 4.6, 1.2), 20); K.cam('c', (-6.6, 3.6, 1.62), (1.4, 1.6, 1.15), 20); K.cam('d', (-2.6, 3.6, 1.6), (0.0, 4.0, 1.35), 22)


def wall(K, m):      # the glass cases along the right wall
    A = C.side(K, Q, 2); L = A.long; w, n, d = 1.62, 5, 0.42; a1 = L - 0.55; a0 = a1 - n * w; A.box('chest', a0, -d - 0.06, 0.08, a1, 0, 0.74, m['body'], 0.004, 0); A.box('toe', a0, -d, 0, a1, 0, 0.08, m['dark'], 0); A.box('cornice', a0 - 0.03, -d - 0.05, 2.32, a1 + 0.03, 0, 2.56, m['body'], 0.006, 0); A.block(a0, -d - 0.06, a1, 0, 2.5)
    for i in range(n):
        x = a0 + w * i; [A.box('post', a, -d, 0.74, a + 0.022, -d + 0.022, 2.32, m['trim'], 0.002, 2) for a in ((x, a1 - 0.022) if i == n - 1 else (x,))]; A.face('back', x, 0.74, x + w, 2.32, -0.014, m['white']); [A.box('gap', x + w * j / 2 - 0.0015, -d - 0.062, 0.12, x + w * j / 2 + 0.0015, -d - 0.058, 0.70, m['trim'], 0) for j in (0, 1)]; [A.turn('knob', [[0.0, 0.0], [0.011, 0.0], [0.013, 0.012], [0.0, 0.018]], x + w * (0.25 + 0.5 * j), -d - 0.06, 0.60, m['steel'], 9, 1) for j in (0, 1)]
        for j, z in enumerate((0.76, 1.08, 1.40, 1.72, 2.02)):
            if j: A.box('glass_shelf', x + 0.01, -0.32, z - 0.008, x + w - 0.01, -0.02, z, m['glass'], 0.001); A.box('lip', x + 0.01, -0.323, z - 0.009, x + w - 0.01, -0.317, z + 0.001, m['trim'], 0.001, 0)
            if j == 2: C.goods(A.at(0, -d), 'W%d' % i, x + 0.10, x + w - 0.10, 0.16, z + 0.001, C.specs(i * 3, 7, i % 3 == 1), sort='shelf', stand=0.45)
            else: A.put(('frames_a', 'frames_c', 'frames_sun_a', 'frames_b', 'frames_d')[(i + j) % 5], x + w * 0.5, -0.24, z + 0.001, solid=False, s=1.0); A.put(('frames_sun_b', 'frames_b', 'frames_a', 'frames_d', 'frames_c')[(i * 2 + j) % 5], x + w * 0.5, -0.12, z + 0.001, solid=False) if j in (1, 3) else None
        A.box('led', x + 0.05, -d + 0.05, 2.305, x + w - 0.05, -d + 0.065, 2.318, m['led'], 0); A.lamp('panel', x + w / 2, -d + 0.06, 2.29, aim=(x + w / 2, -0.06, 0.9), lm=900, k=3500, w=w - 0.2, d=0.03); A.lamp('spot', x + w / 2, -1.7, H - 0.04, aim=(x + w / 2, 0, 1.3), lm=900, k=3200, deg=56, soft=0.9, r=0.04)
    C.framed(A, L - 0.27, 1.45, 0.40, 1.6, m, m['trim'], pic='mirror', deep=0.03, wide=0.02)


def bow(K, m):      # the counter bent in a bow at the left of the way in, its round front toward the door, black below, a case of glass above
    A = At(K, -3.45, 3.10, 180); R0, R1, z, zg = 1.95, 1.40, 0.80, 1.06; t0, t1, n = -128.0, 8.0, 20; p = lambda r, t: (r * math.cos(math.radians(t)), r * math.sin(math.radians(t))); T = [t0 + (t1 - t0) * i / n for i in range(n + 1)]
    def skin(name, r, za, zb, mat, out): V = [(*p(r, t), c) for c in (za, zb) for t in T]; A.mesh(name, V, [(i, i + 1, n + 2 + i, n + 1 + i) if out else (i + 1, i, n + 1 + i, n + 2 + i) for i in range(n)], mat, smooth=True)
    def flat(name, r0, r1, c, mat): V = [(*p(r, t), c) for r in (r0, r1) for t in T]; A.mesh(name, V, [(i, i + 1, n + 2 + i, n + 1 + i) for i in range(n)], mat)
    skin('front', R0, 0.08, z - 0.05, m['body'], True); skin('toe', R0 - 0.05, 0, 0.08, m['dark'], True); skin('back', R1, 0, z, m['body'], False); skin('rim', R0 + 0.015, z - 0.05, z, m['trim'], True); flat('deck', R0 + 0.015, R1, z - 0.001, m['deck']); skin('pane', R0, z, zg, m['glass'], True); skin('slide', R1 + 0.01, z, zg, m['slide'], False); skin('slide', R1 + 0.012, z, zg, m['slide'], True); flat('pane', R0, R1, zg, m['glass']); skin('edge', R0 + 0.004, zg - 0.012, zg, m['trim'], True)
    for t in (t0, t1): q0, q1 = p(R1, t), p(R0, t); F = S.wall_at(K, A.xy(*(q0 if t == t0 else q1)), A.xy(*(q1 if t == t0 else q0))); w = R0 - R1; F.box('end', 0, 0, 0, w, 0.03, z, m['body'], 0.003, 2); F.face('pane', 0, z, w, zg, 0, m['glass'])
    for i, t in enumerate((-112, -86, -60, -34, -8)):
        c = p(R0, t); F = At(K, *A.xy(*c), (90 - t) % 360); F.lamp('panel', 0, 0.05, zg - 0.03, aim=(0, 0.35, z), lm=200, k=3500, w=0.6, d=0.014); (C.lay(F, ['show_watches', 'show_box'], -0.26, 0.26, 0.40, z, C.SILVER) if i % 2 else F.put('frames_sun_a', 0, 0.38, z, solid=False, s=0.55)); C.goods(F, 'B%d' % i, -0.24, 0.24, 0.16, z, C.specs(i * 2 + 1, 3, i % 2 == 0), stand=0.45)
    k = [A.xy(*p(R0, t)) for t in T]; K.wall(k, 0, 1.0); K.wall([A.xy(*p(R1, t)) for t in T], 0, 1.0); [K.wall([A.xy(*p(R0, t)), A.xy(*p(R1, t))], 0, 1.0) for t in (t0, t1)]


def back(K, m, f):      # the deep green wall at the end with white frames, the desk before it, a golden post; the wall on the left
    B = C.side(K, Q, 3); L = B.long; [C.framed(B, a, 1.55, w, h, m, m['white'], pic='ad:' + q, deep=0.03, wide=0.03) for a, w, h, q in ((1.5, 1.0, 1.3, 'glasses'), (3.1, 0.8, 1.05, 'tortoise'))]; C.name(B, 5.3, 2.35, 1.8, 0.36); P.door(B, 6.3, 7.15, 2.15, m['green'], m['steel'], frame=m['body'], rows=((0.03, 0.97),)); P.exit_sign(B, f, 6.72, 2.45)
    E = B.at(0, -2.0); E.box('body', 1.0, 0.0, 0.08, 4.0, 0.62, 0.98, m['body'], 0.004, 0); E.box('top', 0.98, -0.02, 0.98, 4.02, 0.64, 1.02, m['body'], 0.004, 0); E.box('toe', 1.05, 0.05, 0, 3.95, 0.58, 0.08, m['dark'], 0); E.block(1.0, 0, 4.0, 0.62, 1.02); C.pay(K, E, 2.9, 1.02, 1.0); E.put('glasses_case_row', 1.7, 0.28, 1.02, solid=False)
    A = C.side(K, Q, 4); M = A.long; [C.lit_field(A, 0.8 + 1.7 * i, 2.35 + 1.7 * i, 0.95, 2.05, m, 7, 'L%d' % i if i else None, i * 3 + 2, sun=i == 1, edge=m['body'], lm=420, k=3600) for i in range(2)]; C.framed(A, 4.75, 1.45, 0.70, 1.70, m, m['gold'], pic='mirror', deep=0.03, wide=0.04)
    G = At(K, -4.75, 4.65, 170); G.box('post', -0.20, -0.20, 0.06, 0.20, 0.20, 1.98, m['gold'], 0.004, 2); G.box('foot', -0.24, -0.24, 0, 0.24, 0.24, 0.06, m['body'], 0.004, 0); [(G.at(0, 0, t).face('field', -0.15, 0.62, 0.15, 1.72, -0.202, m['shine']), G.at(0, 0, t).put('frames_rod_sun', 0, -0.205, 0.64, solid=False)) for t in (180, 90, 270)]; G.block(-0.24, -0.24, 0.24, 0.24, 2.0)


def corner(K, m):      # the table in the window on the left
    A = At(K, -5.55, 0.55, 225); C.table(A, 0, 0, 1.15, 0.65, 0.75, m['body'], m['body'], 0.04, 0.05); A.put('mirror_table', 0.35, 0.08, 0.751, 190, solid=False); A.put('phoropter', -0.32, 0.12, 0.751, 180, solid=False); [A.put('chair_velvet', a, -0.62, 0, 5 * a) for a in (-0.30, 0.34)]; A.put('chair_velvet', 0, 0.62, 0, 183)


def over(K, m, f):
    K.put('chandelier_drops', -2.9, 2.3, H, solid=False, s=0.75); K.lamp('bulb', -2.9, 2.3, H - 0.45, lm=900, k=2800, r=0.2); C.cans(K, [(-1.5, 0.8), (0.6, 0.8), (2.2, 0.9), (-3.6, 0.6), (0.7, 2.3), (-0.8, 2.9), (-2.4, 3.6), (-3.6, 5.2), (-5.2, 5.0), (-5.2, 3.2), (-6.8, 3.2), (-7.6, 2.4), (-4.6, 1.4), (-6.2, 1.4), (-2.0, 5.0), (-4.0, 6.6)], H, m, 900, 3200, 70)
    [P.sprinkler(K, f, x, y, H) for x, y in ((-0.4, 1.8), (-4.2, 4.2))]; P.camera(K, f, 1.2, 0.5, H); P.smoke(K, f, -1.4, 4.0, H); P.vent(C.side(K, Q, 2), f, 1.2, 3.05, 0.6, 0.16)


def marks(K):
    C.ways(K, [(-0.4, 0), (-0.5, 1.4), (-0.7, 2.8), (-1.5, 4.0), (-2.6, 5.0), (-3.6, 5.4), (-5.0, 3.9), (-5.8, 3.0), (-6.8, 2.2)], [(-0.5, 1.4), (0.9, 1.6), (0.3, 2.2), (-0.7, 2.8)], [(-3.6, 5.4), (-4.0, 6.4)], [(-0.5, 1.4), (-2.4, 0.6), (-4.4, 0.5)]); C.staff_way(K, [(-3.4, 2.6), (-3.8, 3.6), (-5.0, 3.9)], [(-7.4, 4.2), (-6.0, 5.6), (-5.3, 6.4), (-4.0, 6.4)]); C.clerk(K, -3.2, 2.5, 160, 1.06)
    for x, y, h in ((-1.9, 4.4, 45), (0.0, 2.1, 45), (-2.3, 0.75, 340)): K.mark('idle', x, y, 0, h, role='stand')
