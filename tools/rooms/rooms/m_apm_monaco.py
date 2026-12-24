# The jeweler from the south of France in a dark steel front, after a photograph: a floor of honey oak in herringbone, the wall at the end of upright oak slats with the name in golden light, a screen between two pictures under it; across the middle a very long oak table on dark tapered legs that carries a row of glass cases with white busts, a deep blue rug under it;
# left a wall of oak pigeonholes, right one of smoked panels with thin lines of light, a pale ceiling with black slots for the lamps; behind each window two posts of stone in light and dark zigzag with cubes of glass on them.
import math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent)); import parts as P, stores as ST, cases as C, fronts as S
from parts import At
ROOM, Q = C.begin('apm_monaco', None, 3.6, 71, [-1.50, 1.50]); H, W, D = ROOM['h'], 3.70, 8.96; LOOKS = [dict(id='riviera', suits=['jeweler'], nameInk='#ffdf9a')]
SIZES = dict(tablet_stand=(0.26, 0.2, 0.34), mirror_table=(0.24, 0.16, 0.38), box_gift=(0.09, 0.09, 0.07))
SILVERS = [('ware_ear_gem', None, None, C.SILVER), ('show_ring', 'Silver ring with stones', 85, C.SILVER), ('ware_chain', None, None, C.SILVER), ('ware_ear_hoop', None, None, C.SILVER), ('show_bangle', 'Silver bangle', 140, C.SILVER), ('show_ring_gem', 'Ring with a star', 95, C.SILVER), ('show_bracelet', 'Bracelet with stones', 120, C.SILVER), ('ware_ear_drop', None, None, C.GOLD)]


def build(K):
    f = P.fixtures(K); P.ghosts(K, SIZES); m = C.mats(K, body=C.dye(K, 'wood_oak', '#b98148', rough=0.8), trim=K.paint('#19191c', 0.42, 0.4, name='black_frame'), wall=K.paint('#d9d2c6', 0.65, name='wall'), smoke=K.paint('#3a3533', 0.30, name='smoke'), parquet=C.dye(K, 'wood_herringbone', '#c99a5e', rough=0.75), rug=C.dye(K, 'carpet', '#28345c'), light=C.dye(K, 'marble_gray', '#d9d6cf', rough=0.6), dark=K.paint('#141416', 0.55, name='dark'), granite=C.dye(K, 'terrazzo_dark', '#55524f', rough=0.7), cream=K.paint('#ece6da', 0.7, name='cream'))
    ST.shell(K, Q['P'], m['parquet'], {1: m['smoke'], 2: m['body'], 3: m['wall']}, m['cream'], [1, 2, 3], H, m['trim'], 0.10); posts(K, m); table(K, m); end(K, m, f); sides(K, m, f); over(K, m, f); marks(K); C.finish(K, 0.04, staff=('#161618', '#161618'), light=0.85)
    K.cam('a', (0.0, -4.8, 1.62), (0.0, 5.0, 1.45), 26); K.cam('b', (-1.9, 1.9, 1.62), (1.6, 8.0, 1.2), 20); K.cam('c', (2.6, 7.4, 1.62), (-1.8, 1.0, 1.1), 20); K.cam('d', (0.8, 5.6, 1.62), (-3.7, 5.4, 1.45), 22)


def posts(K, m):      # four posts in zigzag, a cube of glass on each
    w, h, n = 0.62, 1.02, 5; rise = 0.17; p = (h + rise) / n
    for i, x in enumerate((-2.98, -2.18, 2.18, 2.98)):
        A = At(K, x, 0.72, 180); C.plinth(A, 0, 0, w - 0.004, w - 0.004, h, m['light'], 0.003)
        for t in (180, 90, 0, 270):
            B = A.at(0, 0, t)
            for j in range(n):      # every second band dark: a V as wide as the post
                if (i + j) % 2: continue
                lo = lambda u, z: min(h, max(0.0, z + rise * abs(2 * u / w)))
                for u0, u1 in ((-w / 2, 0.0), (0.0, w / 2)):
                    z0, z1 = p * j - rise, p * (j + 1) - rise; q = [(u0, lo(u0, z0)), (u1, lo(u1, z0)), (u1, lo(u1, z1)), (u0, lo(u0, z1))]; q = [v for k, v in enumerate(q) if v != q[k - 1]]
                    if len(q) > 2: B.quad('band', [(u, -w / 2 - 0.001, z) for u, z in q], m['granite'])
        C.cube(A, 0, 0, 0.56, 0.56, h, h + 0.46, m, lm=330); A.put(('show_bust', 'show_bust_stones', 'show_bust_tear', 'show_bust_layers')[i], -0.06, 0.08, h + 0.001, 180, 1.25, solid=False, tint=C.SILVER); A.put('show_box', 0.15, -0.12, h + 0.001, 172, solid=False); A.put('show_crystals', -0.12, -0.15, h + 0.001, 180, 0.7, solid=False, tint=C.SILVER)


def table(K, m):      # the long table with the cases on it
    A = At(K, 0, 4.15, 180); L, w, z = 4.4, 0.95, 0.90; A.box('top', -L / 2, -w / 2, z - 0.06, L / 2, w / 2, z, m['body'], 0.02, 0); [A.turn('leg', [[0.026, 0.0], [0.055, 0.60], [0.060, z - 0.06]], a, b, 0, m['trim'], 14) for a in (-1.95, -0.65, 0.65, 1.95) for b in (-0.33, 0.33)]; A.block(-L / 2, -w / 2, L / 2, w / 2, z + 0.24); K.box('rug', -2.75, 2.75, 0.0, 2.75, 5.75, 0.012, m['rug'], 0.004)
    n = 5; u = (L - 0.16) / n; sets = [['show_bust_low', 'show_bangles', 'show_bust_low'], ['show_cones', 'show_rings', 'show_ears'], ['show_bust_low', 'show_crystals', 'show_cuffs'], ['show_hoops', 'show_bands', 'show_bust_low'], ['show_bangles', 'show_ringline', 'show_bust_low']]
    for i in range(n):
        a0 = -L / 2 + 0.08 + u * i
        for s, h in ((-1, 180), (1, 0)): B = A.at(0, 0, h); x0 = a0 if s < 0 else -(a0 + u); C.box_of_glass(B, x0 + 0.02, x0 + u - 0.02, z, z + 0.24, 0.40, m, b=-0.43, back='glass', t=0.012, lm=230); B.box('deck', x0 + 0.032, -0.418, z, x0 + u - 0.032, -0.042, z + 0.008, m['deck'], 0.001, 0); C.lay(B, sets[(i + (s > 0) * 2) % 5], x0 + 0.05, x0 + u - 0.05, -0.17, z + 0.009, (C.SILVER, C.GOLD)[(i + (s > 0)) % 2], fit=0.23); C.goods(B, 'T%d%d' % (s > 0, i), x0 + 0.08, x0 + u - 0.08, -0.34, z + 0.009, C.trinkets(i * 2 + (s > 0), 4, 1.0, None, SILVERS), stand=0.92)


def end(K, m, f):
    B = C.side(K, Q, 2); L = B.long; n = 74; [B.box('slat', L * i / n + 0.012, -0.045, 0.10, L * (i + 1) / n - 0.012, 0, H - 0.18, m['body'], 0.004, 2) for i in range(n)]; B.box('ledge', 0, -0.05, H - 0.18, L, 0, H, m['trim'], 0.004, 0); C.name(B, L / 2, 2.62, 0.95, 0.42, -0.065); B.lamp('panel', L / 2, -0.12, 2.6, aim=(L / 2, 0, 2.4), lm=160, k=2400, w=0.8, d=0.3)
    C.screen(B, L / 2, 1.72, 1.60, 0.90, m, -0.045, 'ad:watch', m['black'], 1.2); B.lamp('panel', L / 2, -0.16, 1.7, aim=(L / 2, -3, 1.2), lm=600, k=5000, w=1.5, d=0.8); [C.framed(B, L / 2 + s * 1.42, 1.72, 0.62, 0.78, m, m['black'], b=-0.045, pic='ad:' + p, deep=0.03, wide=0.02) for s, p in ((-1, 'hoops'), (1, 'rings'))]
    E = At(K, 0, 7.35, 180); E.box('body', -1.5, 0.0, 0.08, 1.5, 0.62, 0.95, m['smoke'], 0.004, 0); E.box('top', -1.52, -0.02, 0.95, 1.52, 0.64, 1.0, m['light'], 0.004, 0); E.box('toe', -1.45, 0.05, 0, 1.45, 0.58, 0.08, m['dark'], 0); E.block(-1.5, 0, 1.5, 0.62, 1.0); C.pay(K, E, 0.7, 1.0, 1.0); E.put('box_gift', -0.8, 0.3, 1.0, 170, 1.3, solid=False); P.door(B.at(0, -0.05), L - 1.15, L - 0.30, 2.15, m['body'], m['steel'], frame=m['trim'], rows=((0.03, 0.97),)); P.exit_sign(B.at(0, -0.05), f, L - 0.72, 2.45)


def sides(K, m, f):
    A = At(K, -W, 0, 90); y0, y1, n, w = 1.7, 7.7, 5, 1.2      # (left: pigeonholes of oak, every one lit)
    for i in range(n):
        a = y0 + w * i; [A.box('side', x, -0.34, 0.10, x + 0.03, 0, 2.75, m['body'], 0.003, 2) for x in ((a, a + w - 0.03) if i == n - 1 else (a,))]; A.box('foot', a, -0.36, 0, a + w, 0, 0.72, m['body'], 0.003, 0); [A.box('board', a + 0.03, -0.34, z - 0.03, a + w, 0, z, m['body'], 0.003, 0) for z in (1.20, 1.62, 2.04, 2.75)]; A.face('back', a + 0.03, 0.72, a + w, 2.72, -0.01, m['cream']); [A.box('led', a + 0.06, -0.05, z - 0.036, a + w - 0.03, -0.035, z - 0.030, m['led'], 0) for z in (1.20, 1.62, 2.04, 2.75)]; [A.lamp('panel', a + w / 2, -0.27, z - 0.05, aim=(a + w / 2, -0.03, z - 0.42), lm=170, k=3000, w=w - 0.2, d=0.02) for z in (1.20, 1.62, 2.04, 2.75)]
        for j, z in enumerate((1.20, 1.62)): C.lay(A, [['show_bust', 'show_bangles', 'show_bust_stones', 'show_ears'], ['show_box', 'show_bust_layers', 'show_cones', 'show_cuffs'], ['show_hoops', 'show_bust_tear', 'show_crystals', 'show_box']][(i + j) % 3], a + 0.08, a + w - 0.05, -0.18, z, C.SILVER, fit=0.37)
        C.goods(A.at(0, -0.36), 'L%d' % i, a + 0.10, a + w - 0.07, 0.08, 0.721, C.trinkets(i * 3, 5, 1.0, None, SILVERS), sort='shelf'); A.put(('books_stack', 'vase_b', 'box_card')[i % 3], a + 0.45, -0.18, 2.041, 185, 0.8, solid=False)
    K.block(-W, y0, -W + 0.36, y1, 2.75); C.framed(A, 0.95, 1.5, 0.80, 1.9, m, m['black'], pic='mirror', deep=0.03, wide=0.02)
    B = At(K, W, 0, 270); [B.box('panel', -(1.5 + 1.25 * (i + 1)) + 0.006, -0.03, 0.10, -(1.5 + 1.25 * i) - 0.006, 0, H - 0.18, m['smoke'], 0.004, 2) for i in range(6)]; g = K.glow('#ffe9c8', 3.0); [B.box('line', -y - 0.008, -0.036, 0.4 + 0.3 * (i % 3), -y + 0.008, -0.030, 2.0 + 0.4 * (i % 2), g, 0) for i, y in enumerate((2.1, 3.0, 4.4, 5.2, 6.7, 7.9))]; [B.lamp('panel', -y, -0.10, 1.4, aim=(-y, -2, 1.2), lm=170, k=2800, w=0.03, d=1.6) for y in (2.1, 3.0, 4.4, 5.2, 6.7)]; C.framed(B, -3.72, 1.55, 0.86, 1.80, m, m['trim'], b=-0.03, pic='mirror', deep=0.03, wide=0.02); C.screen(B, -5.95, 1.55, 0.95, 1.55, m, -0.03, 'ad:pearls', m['black'], 1.0)


def over(K, m, f):
    T = At(K); L = [(x + (0.55 if k % 2 else 0.0), y) for k, y in enumerate((0.85, 2.3, 3.7, 4.7, 6.1, 7.7)) for x in (-2.85, -1.65, -0.45, 0.75, 1.95)]      # (short black slots, two lamps in each)
    for x, y in L: T.box('slot', x - 0.24, y - 0.07, H - 0.012, x + 0.24, y + 0.07, H, m['dark'], 0); C.cans(K, [(x - 0.11, y), (x + 0.11, y)], H - 0.012, m, 640, 3300, 60, only=2)
    P.sprinkler(K, f, 0.6, 2.5, H); P.sprinkler(K, f, -0.6, 6.0, H); P.camera(K, f, -1.2, 2.2, H); P.vent(At(K, W, 0, 270), f, -8.4, 3.1, 0.6, 0.18)


def marks(K):
    C.ways(K, [(0, 0), (0, 2.6), (-2.1, 2.75), (-2.75, 4.1), (-2.1, 5.65), (0, 5.8), (2.1, 5.65), (2.75, 4.1), (2.1, 2.75), (0, 2.6)], [(0, 5.8), (0.3, 6.4)]); C.staff_way(K, [(-1.4, 8.35), (1.3, 8.35), (2.3, 8.0), (2.6, 6.2)]); C.clerk(K, -1.9, 6.6, 160); C.clerk(K, 1.9, 1.9, 200)
    for x, y, h in ((-0.9, 3.05, 0), (1.2, 5.2, 180), (-2.8, 5.0, 270)): K.mark('idle', x, y, 0, h, role='stand')
