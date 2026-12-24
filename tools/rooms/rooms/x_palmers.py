# A neighborhood bar in a building with a western front, after a real one. A low black ceiling with silver lamp tracks, posts and walls clad in gray weathered boards, blue-gray carpet. From the door a black railing with a narrow cherry-colored counter along it
# leads to the bar: corrugated metal in front, honey-colored wood on top, red chairs before it, the bottles lit on glass behind. High tables with chromed stools in rows, screens, a corner for karaoke.
# Its measures come from a photograph: where the railing's edges would meet lies the horizon, and a post shows floor and ceiling, so the eye stood 1.6 m high and every distance follows.
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent)); import parts as P, wares as W_, fronts as S
from mathutils import Matrix, Vector
from parts import At

BAYS = [[-5.95, -3.95, 0.95, 2.42, 1, 1], [-3.65, -1.65, 0.95, 2.42, 1, 1], [-1.35, 0.35, 0.95, 2.42, 1, 1], [3.35, 5.55, 0.95, 2.42, 2, 1]]      # the windows: from, to, sill, head, panes side by side and one over the other
DOOR = [1.55, 2.5]
T, XL, XR = 0.28, -6.58, 6.62      # how thick the front wall is; the house from its left end to its right one, in the measures of the room
ROOM = dict(w=12.6, d=11.6, h=2.78, front=dict(glass=[-5.95, 5.55], sill=0.95, head=2.42, door=DOOR, hinge='r', wall=T, own=True, awn=1.0, at=dict(b='35993649', wall=1, s=25.9), cuts=[[1, round(25.9 + XL, 2), round(25.9 + XR, 2), 99]]), seed=61)
LOOKS = [dict(id='palmers', suits=[], nameBack='#1d3f73', nameInk='#f4f1ea', letters=2, art1='photo_market', art2='photo_stadium', art3='mountain', art4='pint', art5='photo_boats', art6='hops')]

YB, X0, X1, TOP = 6.05, -0.72, 5.1, 1.08      # the front of the bar's top; its left and right end; how high it is
REAR = 9.7      # the wall behind the bar

SIZES = dict(P.LAID, liquor_row=(0.95, 0.11, 0.33), tv=(1.23, 0.08, 0.72, -0.36), beer_tap=(0.6, 0.22, 0.55), bar_mat=(0.45, 0.13, 0.01), bar_tools=(0.4, 0.25, 0.2), till=(0.34, 0.19, 0.23), tip_jar=(0.1, 0.1, 0.14), napkin_holder=(0.17, 0.09, 0.12), squeeze_bottles=(0.13, 0.07, 0.2), menu_stand=(0.12, 0.08, 0.2), speaker=(0.2, 0.2, 0.3), extinguisher=(0.16, 0.19, 0.52), table_square=(0.7, 0.7, 0.74), chair_metal=(0.45, 0.5, 0.85), crate_bottles=(0.4, 0.3, 0.25), dartboard=(0.62, 0.12, 0.62, -0.31), bin=(0.3, 0.3, 0.6), ware_hat_cap=(0.2, 0.25, 0.12))


def build(K):
    w, d, h = K.w / 2, K.d, K.h; f = P.fixtures(K); oak = lambda c, **k: K.mat('wood_oak', tint=c, **k)
    m = dict(K=K, T=At(K), f=f, w=w, d=d, h=h, rnd=K.rnd, barn=[oak(c, rough=1.2, bump=1.6) for c in ('#b08e64', '#967352', '#7d6248', '#c39f70', '#8a6c50')], cherry=oak('#a2461f', coat=0.7, rough=0.5), honey=oak('#c98a4a', coat=0.75, rough=0.45), brown=oak('#7b4a2a', coat=0.3), black=K.paint('#17181a', 0.42, 0.4), rail=K.paint('#1b1c1f', 0.5, 0.6), chrome=K.paint('#d9dcdf', 0.08, 1.0), zinc=K.mat('steel_brushed', tint='#c9c5bb', rough=1.25), silver=K.paint('#c4c6c8', 0.3, 0.9),
        red=K.paint('#7f1826', 0.3, coat=0.4), vinyl=K.paint('#161514', 0.32, coat=0.35), carpet=[K.mat('carpet', tint=c) for c in ('#656d7e', '#5b6273', '#6c7485')], ceil=K.mat('ceiling_tile', tint='#2b2927', rough=0.8), wall=K.mat('plaster_smooth', tint='#8b857a'), dark=K.paint('#0d0d0e', 0.7), white=K.paint('#d9d5cb', 0.8), strip=K.glow('#fff0d8', 6), felt=K.mat('wool', plain=1, tint='#1f5f86', size=0.3, rough=1.2), steel=K.paint('#b5b7b9', 0.3, 1.0))
    P.ghosts(K, SIZES)
    for part in (shell, posts, bar, bottles, rows, stage, pool, booths, back, overhead, street): part(**m)
    ways(K); S.finish(K, [dict(a=[DOOR[1] - 0.14, 0], b=[DOOR[0] + 0.14, 0], z0=0.3, z1=1.95)]); P.tidy(K)
    K.cam('a', (2.2, 0.9, 1.6), (0.4, 4.9, 1.42), 26); K.cam('b', (2.0, 0.6, 1.62), (-1.6, 7.0, 1.2), 19); K.cam('c', (-1.4, 5.3, 1.3), (3.4, 9.6, 1.5), 21); K.cam('d', (0.6, 5.5, 1.5), (2.9, 9.6, 1.55), 30); K.cam('e', (-0.4, 1.4, 1.6), (-5.6, 8.6, 1.3), 20); K.cam('f', (4.7, 5.2, 1.6), (-0.4, 0.9, 1.1), 19); K.cam('s', (0.4, -13.0, 1.7), (0.0, 0, 3.4), 24); K.cam('t', (4.6, -5.2, 1.6), (1.0, 0, 2.4), 20)


def shell(K, T, w, d, h, barn, carpet, ceil, wall, white, black, dark, rail, **_):
    P.planks(T, 'floor', -w, 0, w, 6.62, 0, carpet, 0.5, (0.5, 0.5001), look='up', tones=(0.9, 1.04), back=dark, seed=2); P.sheet(K, 'floor_bar', X0, 6.62, w, REAR, 0, K.mat('rubber', tint='#3a3a3c')); P.planks(T, 'floor', -w, 6.62, X0, REAR, 0, carpet, 0.5, (0.5, 0.5001), look='up', tones=(0.9, 1.04), back=dark, seed=3); P.planks(T, 'floor', -3.36, REAR, -1.55, d, 0, carpet, 0.5, (0.5, 0.5001), look='up', tones=(0.9, 1.04), back=dark, seed=4)
    P.sheet(K, 'ceil', -w, 0, w, REAR, h, ceil, False); P.sheet(K, 'ceil_way', -3.36, REAR, -1.55, d, 2.4, white, False)
    G, L, R, A = At(K, 0, 0, 0), At(K, -w, 0, 90), At(K, w, 0, 270), At(K, 0, REAR); p, q = DOOR
    P.wall(G, 'front', -w, w, h, wall, [(-q, -p, 0, 2.1)] + [(-b, -a, s, e) for a, b, s, e, *_ in BAYS], solid=False); P.planks(G, 'dado', -w, 0.1, w, 0.93, -0.012, barn, 0.14, (0.6, 2.0), holes=[(-q - 0.06, 0, -p + 0.06, 1.0)], seed=5)
    P.planks(L, 'left', 0, 0.1, REAR, h, 0, barn, 0.15, (0.8, 2.4), up=False, seed=6); R.face('right', -REAR, 1.05, 0, h, 0, wall); P.planks(R, 'right', -REAR, 0.1, 0, 1.05, -0.01, barn, 0.15, (0.8, 2.4), seed=7); R.box('rail', -REAR, -0.04, 1.05, 0, 0, 1.09, rail, 0.004, 0)
    P.planks(A, 'back', -w, 0, w, h, 0, barn, 0.15, (0.8, 2.4), holes=[(-3.36, 0, -1.55, 2.3)], seed=8); K.wall([(p, 0), (-w, 0), (-w, REAR), (-3.36, REAR), (-3.36, d), (-1.55, d), (-1.55, REAR), (w, REAR), (w, 0), (q, 0)])
    [q_.box('skirt', a, -0.02, 0, b, 0, 0.1, black, 0.003, 0) for q_, a, b in ((G, -w, -q), (G, -p, w), (L, 0, REAR), (R, -REAR, 0), (A, -w, -3.36))]; A.box('jamb', -3.4, -0.02, 0, -3.34, 0.12, 2.3, black, 0.003, 2); A.box('jamb', -1.57, -0.02, 0, -1.51, 0.12, 2.3, black, 0.003, 2); A.box('jamb', -3.4, -0.02, 2.3, -1.51, 0.12, 2.36, black, 0.003, 0)
    At(K, -3.36, 0, 90).face('way', REAR, 0, d, 2.4, 0, wall); At(K, -1.55, 0, 270).face('way', -d, 0, -REAR, 2.4, 0, wall); At(K, 0, d).face('way', -3.36, 0, -1.55, 2.4, 0, wall); T.box('mat', 1.4, 0.1, 0, 2.65, 1.1, 0.01, K.paint('#1a1a1b', 0.95), 0.004)


def clad(K, x, y, s, h, barn, seed):      # a post in weathered boards
    for i, hh in enumerate((180, 90, 0, 270)): a = math.radians(hh); A = At(K, x + math.sin(a) * s, y + math.cos(a) * s, hh); P.planks(A, 'post', -s, 0, s, h, 0, barn, s * 0.67, (1.2, 3.2), up=True, tones=(0.75, 1.15), seed=seed + i)
    At(K).block(x - s, y - s, x + s, y + s, h)


def posts(K, T, h, barn, rail, cherry, white, vinyl, chrome, **_):
    clad(K, 1.22, 4.95, 0.145, h, barn, 71); clad(K, -2.28, 6.5, 0.25, h, barn, 81)
    # the railing beside the way to the bar, and the narrow counter along it
    x, y0, y1 = 1.3, 2.1, 4.8; T.box('hand', x - 0.022, y0, 1.1, x + 0.022, y1, 1.135, rail, 0.006, 1); T.box('foot', x - 0.015, y0, 0.12, x + 0.015, y1, 0.15, rail, 0.003, 1); n = 23
    for i in range(n): y = y0 + 0.03 + i * (y1 - y0 - 0.06) / (n - 1); T.pipe('bar', [(x, y, 0.13), (x, y, 1.11)], 0.0075, rail, 6, 1)
    [T.box('post', x - 0.02, y - 0.02, 0, x + 0.02, y + 0.02, 1.12, rail, 0.003, 2) for y in (y0 + 0.02, (y0 + y1) / 2, y1 - 0.02)]; T.block(x - 0.05, y0, x + 0.05, y1, 1.13)
    T.box('counter', 0.9, y0 - 0.12, 1.03, x - 0.03, y1, 1.07, cherry, 0.012, 1); T.box('edge', 0.892, y0 - 0.128, 1.032, x - 0.03, y1, 1.062, rail, 0.008, 1); [(T.pipe('leg', [(1.08, y, 0.012), (1.08, y, 1.03)], 0.038, rail, 14, 1), T.box('base', 0.86, y - 0.05, 0, 1.28, y + 0.05, 0.014, rail, 0.004)) for y in (y0 + 0.12, 3.45, y1 - 0.25)]; T.block(0.9, y0 - 0.12, x, y1, 1.07); K.mark('table', 1.08, 3.4, 1.07, 0, id='rail', w=0.4, d=2.7)
    for i, y in enumerate((2.42, 3.1, 3.78, 4.44)): P.seat(K, ring(K, vinyl, chrome), 0.7, y, 90 + (0, 14, 0, -8)[i], 'rail', [1.06, y], [0.24, y], 'stool', 0.76, (0.03, 10))
    # notices, a hockey stick, a lamp that nobody has straightened
    for (x, y, hh, s, a, c, ww, hhh, col) in ((1.22, 4.95, 180, 0.145, 0.0, 1.86, 0.2, 0.26, '#3f8fb0'), (1.22, 4.95, 180, 0.145, 0.01, 1.58, 0.24, 0.18, '#8fc4a8'), (1.22, 4.95, 180, 0.145, 0.0, 1.28, 0.2, 0.3, '#b8342c'), (-2.28, 6.5, 180, 0.25, 0.08, 1.45, 0.18, 0.22, '#d9cfb8')): A = At(K, x, y - s, hh); A.quad('note', [(a - ww / 2, -0.004, c - hhh / 2), (a + ww / 2, -0.004, c - hhh / 2), (a + ww / 2, -0.007, c + hhh / 2), (a - ww / 2, -0.007, c + hhh / 2)], K.paint(col, 0.7, name='note')); [A.box('line', a - ww * 0.36, -0.009, c + hhh * (0.32 - j * 0.16) - 0.006, a + ww * (0.36 if j % 3 else 0.2), -0.0075, c + hhh * (0.32 - j * 0.16) + 0.006, K.paint('#f3efe4' if col != '#d9cfb8' else '#4a443a', 0.8, name='print'), 0) for j in range(5)]
    A = At(K, -2.28, 6.25, 180); A.prism('stick', 1, [(-0.12, 1.42), (-0.095, 1.42), (0.075, 2.3), (0.05, 2.31)], -0.03, -0.012, K.paint('#d8b98a', 0.5), 0.003); A.prism('blade', 1, [(-0.122, 1.42), (-0.095, 1.45), (-0.02, 1.36), (0.03, 1.36), (0.02, 1.3), (-0.06, 1.29)], -0.03, -0.014, K.paint('#d8b98a', 0.5), 0.003)


def ring_stool(A, vinyl, chrome):      # a chromed stool of the kind milk bars had: a round black seat over a band of three rolls, four legs that bend outward under the lower of two rings
    A.turn('seat', [[0.0, 0.695], [0.178, 0.695], [0.192, 0.71], [0.194, 0.73], [0.182, 0.75], [0.12, 0.76], [0.0, 0.762]], 0, 0, 0, vinyl, 24, smooth=60); A.turn('band', [[0.15, 0.628], [0.184, 0.63], [0.189, 0.638], [0.184, 0.647], [0.180, 0.65], [0.184, 0.653], [0.189, 0.661], [0.184, 0.67], [0.180, 0.673], [0.184, 0.676], [0.189, 0.684], [0.184, 0.693], [0.17, 0.696]], 0, 0, 0, chrome, 24, smooth=60)
    for q in range(4): a = math.radians(45 + q * 90); c, s = math.cos(a), math.sin(a); A.pipe('leg', [(r * c, r * s, z) for r, z in ((0.155, 0.635), (0.158, 0.3), (0.163, 0.25), (0.232, 0.13), (0.24, 0.105), (0.241, 0.0))], 0.0115, chrome, 7, 1)
    for r, z in ((0.146, 0.47), (0.172, 0.262)): A.pipe('ring', [(r * math.cos(t), r * math.sin(t), z) for t in [math.pi * 2 * i / 22 for i in range(22)]], 0.0085, chrome, 6, 1, cyclic=True)


def ring(K, vinyl, chrome): return P.own(K, 'palmers_stool', lambda A: ring_stool(A, vinyl, chrome), seat=dict(x=0, y=0, z=0.76, h=180), solid=[[-0.23, -0.23, 0.23, 0.23, 0.76]])


def corrugated(A, name, a0, a1, c0, c1, b, mat, pitch=0.076, deep=0.009):      # a sheet in waves, upright, a little rusty at its foot
    n = max(4, round((a1 - a0) / pitch)) * 6; V, T, r = [], [], random.Random(7); drift = [r.uniform(0.86, 1.06) for _ in range(n // 6 + 2)]
    for i in range(n + 1):
        a = a0 + (a1 - a0) * i / n; y = b + deep * math.sin(2 * math.pi * i / 6)
        for c, k in ((c0, 0.55), (c0 + 0.1, 0.9), (c1, 1.0)): V.append((a, y, c)); T.append(k * drift[i // 6])
    return A.mesh(name, V, [(3 * i + j, 3 * (i + 1) + j, 3 * (i + 1) + j + 1, 3 * i + j + 1) for i in range(n) for j in (0, 1)], mat, smooth=True, sharp=80, tone=T)


def red_chair(A, red, legs):      # a swivel chair for a bar: red vinyl, its back wrapped round, on four slanted legs with a ring
    z = 0.74; P.pillow(A, 'pad', -0.225, -0.235, z - 0.09, 0.225, 0.2, z + 0.02, red, 0.045, (0.004, 0.008, 0.014), (7, 7, 2)); V, T, n = [], [], 18      # (its front toward -y; the back reaches round from one side to the other, a hand clear of the cushion, on a strap behind)
    A.prism('strap', 0, [(0.17, z - 0.075), (0.262, z - 0.06), (0.292, z + 0.02), (0.296, z + 0.2), (0.276, z + 0.2), (0.268, z + 0.03), (0.244, z - 0.03), (0.17, z - 0.045)], -0.07, 0.07, red, 0.008)
    for i in range(n + 1):
        t = math.radians(-22 + 224 * i / n); u = abs(i / n * 2 - 1); top = z + 0.43 - 0.215 * min(1, u * 1.08) ** 1.7; low = z + 0.115 + 0.012 * u; c, s = math.cos(t), math.sin(t); lean = 0.05 * (1 - u); mid = (low + top) / 2      # (the wing: high behind, falling toward the ends of the arms)
        for rr, q in ((0.232, low + 0.012), (0.258, low), (0.282, low + 0.02), (0.288 + lean * 0.5, mid), (0.282 + lean, top - 0.018), (0.262 + lean, top), (0.242 + lean, top - 0.018), (0.236 + lean * 0.5, mid)): V.append((rr * c, rr * s * 0.95, q))
    m = 8; F = [(i * m + j, (i + 1) * m + j, (i + 1) * m + (j + 1) % m, i * m + (j + 1) % m) for i in range(n) for j in range(m)] + [tuple(range(m)), tuple(reversed(range(n * m, n * m + m)))]; A.mesh('wrap', V, F, red, smooth=True, sharp=70)
    A.turn('hub', [[0.07, z - 0.13], [0.09, z - 0.12], [0.09, z - 0.075]], 0, 0, 0, legs, 14)
    for q in range(4): a = math.radians(45 + q * 90); c, s = math.cos(a), math.sin(a); A.pipe('leg', [(0.075 * c, 0.075 * s, z - 0.1), (0.27 * c, 0.27 * s, 0)], 0.0125, legs, 8, 1)
    A.pipe('ring', [(0.205 * math.cos(a), 0.205 * math.sin(a), 0.235) for a in [math.pi * 2 * i / 20 for i in range(20)]], 0.0095, legs, 6, 1, cyclic=True)


def bar(K, T, w, zinc, honey, black, red, chrome, dark, steel, brown, **_):
    F = At(K, 0, YB + 0.22); z = TOP; chair = P.own(K, 'palmers_chair', lambda A: red_chair(A, red, K.paint('#a3937c', 0.35, 0.8)), seat=dict(x=0, y=-0.02, z=0.76, h=180), solid=[[-0.27, -0.24, 0.27, 0.29, 1.12]])
    corrugated(F, 'sheet', X0, X1, 0.1, z - 0.05, 0, zinc); F.box('toe', X0, 0.03, 0, X1, 0.07, 0.1, dark, 0); F.box('back', X0, 0.42, 0.08, X1, 0.45, z - 0.05, dark, 0); F.box('trim', X0, -0.016, z - 0.09, X1, 0.012, z - 0.05, honey, 0.004, 0)
    E = At(K, X0, 0, 270); corrugated(E, 'sheet', -7.6, -YB - 0.2, 0.1, z - 0.05, 0.2, zinc); E.box('toe', -7.6, 0.23, 0, -YB - 0.2, 0.27, 0.1, dark, 0); E.box('back', -7.6, 0.62, 0.08, -YB - 0.66, 0.65, z - 0.05, dark, 0)      # its short end goes back toward the wall
    F.box('top', X0 - 0.0, -0.22, z - 0.05, X1 + 0.06, 0.46, z, honey, 0.012, 0); E.box('top', -7.66, 0.0, z - 0.05, -YB - 0.68, 0.66, z, honey, 0.012, 0); F.box('lip', X0 - 0.01, -0.235, z - 0.062, X1 + 0.07, -0.21, z + 0.012, honey, 0.01, 0); E.box('lip', -7.68, -0.012, z - 0.062, -YB + 0.01, 0.014, z + 0.012, honey, 0.01, 0); F.box('end', X1, -0.02, 0, X1 + 0.03, 0.45, z - 0.05, brown, 0.004, 2); E.box('end', -7.63, 0.2, 0, -7.6, 0.65, z - 0.05, brown, 0.004, 2)
    P.foot_rail(F, X0 + 0.1, X1 - 0.1, 0.17, 0.13, chrome, 1.5); T.block(X0, YB, X1 + 0.05, YB + 0.67, z); T.block(X0, YB, X0 + 0.66, 7.66, z)
    for i, (x, hh) in enumerate(((-0.32, 0), (0.35, 8), (2.08, 0), (2.74, -12), (3.4, 0), (4.06, 0), (4.72, 16))): t = 'c%d' % (i + 1); K.mark('table', x, YB + 0.18, z, 0, id=t, w=0.6, d=0.36); P.seat(K, chair, x, YB - 0.26, hh, t, [x, YB + 0.2], [x, YB - 0.86], 'stool', 0.76, (0.03, 8))
    for i, (y, hh) in enumerate(((6.62, 90), (7.28, 100))): t = 'c%d' % (i + 8); K.mark('table', X0 + 0.18, y, z, 0, id=t, w=0.36, d=0.6); P.seat(K, chair, X0 - 0.26, y, hh, t, [X0 + 0.2, y], [X0 - 0.86, y], 'stool', 0.76, (0.03, 8))
    for n, x, b, hh in (('bar_mat', 1.2, 0.3, 180), ('bar_mat', 3.7, 0.3, 180), ('napkin_holder', 0.1, 0.02, 178), ('napkin_holder', 2.35, 0.0, 184), ('squeeze_bottles', 3.05, 0.02, 175), ('menu_stand', 4.4, 0.02, 190), ('tip_jar', 1.55, 0.05, 0), ('till', 4.75, 0.28, 0), ('bar_tools', 0.75, 0.3, 0)): F.put(n, x, b, z, hh, solid=False)
    [F.put('tw_pint', 2.0 + (i % 5) * 0.09, 0.26 + (i // 5) * 0.09, z, solid=False) for i in range(10)]; F.put('used_glass', 2.62, -0.06, z, solid=False); F.put('tw_pint', 0.5, -0.05, z, solid=False); W_.put(K, 'phone', 3.42, YB + 0.13, z + 0.001, 14);
    K.mark('stand', 1.4, 7.55, 0, 180, role='bartender'); K.mark('stand', 3.6, 7.55, 0, 180, role='bartender'); K.mark('order', 1.2, YB - 0.4, z, 0, at=[1.2, YB + 0.15]); K.mark('idle', 2.75, 4.72, 0, 0, role='bar')


def bottles(K, T, w, brown, strip, dark, steel, black, silver, barn, rnd, **_):      # behind the bar: a cupboard with the cups that were won, a screen over it, glass shelves lit from below, a row of taps
    A = At(K, 0, REAR); C = At(K, 0, REAR - 0.58); z = 0.92; P.cabinet(C, -0.6, 5.9, 0, 0.88, 0.58, brown, steel, [(1, 'pair'), (0.7, 'steel'), (1, 'pair'), (1, 'steel'), (0.8, 'drawers'), (1, 'pair')], toe_mat=dark); C.box('top', -0.64, -0.03, 0.88, 5.94, 0.58, z, K.mat('butcher_block', tint='#c9a37a'), 0.004, 0); C.block(-0.6, 0, 5.9, 0.58, z)
    x0, x1 = -1.42, -0.1; A.box('chest', x0, -0.42, 0.0, x1, 0, 2.02, brown, 0.005, 2); P.panels(At(K, 0, REAR - 0.42), x0 + 0.03, x1 - 0.03, 0.95, 1.98, brown, 2, ((0.08, 0.92),), rail=0.07, thick=0.02, mold=0.014); [A.turn('knob', [[0.012, 0], [0.018, 0.012], [0.0, 0.02]], (x0 + x1) / 2 + s * 0.045, -0.44, 1.42, steel, 10, 1) for s in (-1, 1)]; A.box('crown', x0 - 0.03, -0.46, 2.02, x1 + 0.03, 0, 2.07, brown, 0.006, 0); A.block(x0, -0.42, x1, 0, 2.0)
    for i in range(5): x = x0 + 0.17 + i * 0.25; A.turn('cup', [[0.045, 0.0], [0.05, 0.012], [0.014, 0.03], [0.012, 0.075], [0.05, 0.11], [0.062, 0.18], [0.056, 0.185], [0.045, 0.12], [0.0, 0.1]], x, -0.2, 2.07, K.paint('#c9a24e', 0.2, 1.0) if i % 2 else silver, 12)
    A.put('tv', -0.62, -0.5, 2.44, 180, 0.9, solid=False); K.mark('screen', -0.62, REAR - 0.56, 2.44, 180)
    X = [0.2, 1.42, 2.64, 3.86, 5.08]; glass = K.paint('#dff0ee', 0.06, coat=0.6, name='shelf_glass'); A.box('mirror', X[0], -0.008, 1.28, X[-1], 0, 2.42, K.paint('#c9ccca', 0.07, 1.0), 0, 0)
    for a in X: A.box('post', a - 0.016, -0.24, z, a + 0.016, 0, 2.5, black, 0.003, 2)
    for a, b in zip(X, X[1:]):
        for j, q in enumerate((1.3, 1.68, 2.05)): A.box('shelf', a + 0.016, -0.22, q - 0.014, b - 0.016, -0.01, q, glass, 0.002, 0); A.put('liquor_row', (a + b) / 2 + rnd.uniform(-0.06, 0.06), -0.12, q, 180, solid=False)
        A.box('tube', a + 0.03, -0.05, 2.44, b - 0.03, -0.03, 2.455, K.glow('#a8ffc4', 4), 0); A.box('tube', a + 0.03, -0.04, 1.25, b - 0.03, -0.025, 1.262, strip, 0); K.lamp('panel', (a + b) / 2, REAR - 0.1, 2.42, lm=420, k=3600, w=b - a - 0.1, d=0.03, aim=((a + b) / 2, REAR - 0.05, 1.2)); K.lamp('panel', (a + b) / 2, REAR - 0.05, 1.27, lm=260, k=3400, w=b - a - 0.1, d=0.03, aim=((a + b) / 2, REAR - 0.16, 2.6))
    # boards between the shelves, on them the old round sign of the house
    [P.planks(A, 'panel', x - 0.15, z + 0.38, x + 0.15, 2.78, -0.25, barn, 0.1, (1.2, 2.2), up=True, seed=int(x * 10)) for x in (X[1], X[3])]; [A.box('side', x + s * 0.15 - 0.006, -0.25, z + 0.38, x + s * 0.15 + 0.006, 0, 2.78, barn[2], 0.002, 2) for x in (X[1], X[3]) for s in (-1, 1)]
    for x in (X[1], X[3]): n = 28; q = [(x + 0.2 * math.cos(2 * math.pi * i / n), -0.262, 2.3 + 0.2 * math.sin(2 * math.pi * i / n)) for i in range(n)]; A.mesh('sign', q, [tuple(range(n))], K.slot('name', 0.4, 0.4, 0.5), uv=[(0.5 + 0.5 * math.cos(2 * math.pi * i / n), 0.5 + 0.5 * math.sin(2 * math.pi * i / n)) for i in range(n)]); A.pipe('hoop', q, 0.011, K.paint('#5a4a3a', 0.4, 0.8), 6, 1, cyclic=True)
    # the taps in one long row, every handle another color
    A.box('font', 1.35, -0.42, 1.12, 3.95, -0.32, 1.22, steel, 0.02, 0); [A.pipe('leg', [(x, -0.37, z), (x, -0.37, 1.13)], 0.022, steel, 10, 1) for x in (1.6, 2.65, 3.7)]; inks = ('#b3261c', '#e3b23c', '#1f4a7a', '#efe9da', '#2f6b3c', '#c9702e', '#141416', '#7a2a5a')
    for i in range(16): x = 1.46 + i * 0.159; A.pipe('spout', [(x, -0.42, 1.17), (x, -0.5, 1.165), (x, -0.515, 1.1)], 0.009, steel, 6, 2); A.prism('handle', 0, [(-0.455, 1.23), (-0.425, 1.23), (-0.415, 1.44), (-0.44, 1.46), (-0.468, 1.44)], x - 0.02, x + 0.02, K.paint(inks[(i * 5) % 8], 0.3, coat=0.4, name='tap'), 0.006, 2)
    [A.put('tw_pint', 4.15 + (i % 4) * 0.1, -0.3 - (i // 4) * 0.1, z, solid=False) for i in range(8)]; A.put('till', 5.4, -0.3, z, 180, solid=False); A.put('crate_bottles', 5.62, -0.3, z, 176, solid=False)


def rows(K, T, cherry, rail, black, vinyl, chrome, **_):      # high tables in two rows, chromed stools half under them
    L = 2.1; top = P.own(K, 'palmers_high', lambda A: (A.box('top', -0.3, -L / 2, 1.03, 0.3, L / 2, 1.07, cherry, 0.014, 1), A.box('edge', -0.306, -L / 2 - 0.006, 1.032, 0.306, L / 2 + 0.006, 1.062, rail, 0.01, 1), [(A.pipe('post', [(0, q, 0.012), (0, q, 1.03)], 0.038, rail, 14, 1), A.box('base', -0.26, q - 0.045, 0, 0.26, q + 0.045, 0.014, rail, 0.004), A.box('base', -0.045, q - 0.2, 0, 0.045, q + 0.2, 0.013, rail, 0.004)) for q in (-0.7, 0.7)]), solid=[[-0.3, -L / 2, 0.3, L / 2, 1.07]])
    for t, x in (('t1', -0.92), ('t2', -2.95)):
        y = 3.48; K.put(top, x, y, h=180); K.mark('table', x, y, 1.07, 0, id=t, w=0.6, d=L)
        for s in (-1, 1): [P.seat(K, ring(K, vinyl, chrome), x + s * (0.41 if (i + s) % 2 else 0.46), y + q, (270 if s > 0 else 90) + K.rnd.uniform(-12, 12), t, [x + s * 0.17, y + q], [x + s * 1.01, y + q], 'stool', 0.76, (0.015, 3)) for i, q in enumerate((-0.68, 0.0, 0.68))]
        P.scatter(K, x, y, 1.07, [('napkin_holder', 0.02, 0.1, 85), ('squeeze_bottles', -0.03, -0.1, 95), ('menu_stand', 0.05, 0.32, 100)])
    K.put('used_glass', -0.78, 4.12, 1.07, solid=False); K.put('tw_pint', -2.83, 2.86, 1.07, solid=False); K.put('used_plate', -3.08, 4.16, 1.07, h=40, solid=False); W_.put(K, 'napkin_used', -1.04, 2.8, 1.071, 30)


def stage(K, T, w, black, dark, silver, steel, f, white, chrome, **_):      # the corner for karaoke: a low platform, two loudspeakers, a stand with a microphone, screens on the wall
    x0, x1, y0 = -6.28, -3.75, 8.2; T.box('deck', x0, y0, 0, x1, REAR, 0.2, black, 0.006, 0); T.box('nose', x0, y0 - 0.012, 0.16, x1 + 0.012, y0 + 0.02, 0.205, steel, 0.003, 0); T.block(x0, y0, x1, REAR, 0.2)
    for x, hh in ((-5.95, 150), (-4.05, 205)): A = At(K, x, 9.25, hh); A.box('box', -0.2, -0.17, 0.95, 0.2, 0.17, 1.6, dark, 0.012); A.face('grille', -0.185, 0.965, 0.185, 1.585, -0.172, K.paint('#2a2b2e', 0.8, name='grille')); A.pipe('pole', [(0, 0, 0.2), (0, 0, 0.95)], 0.018, black, 8, 1); [A.pipe('leg', [(0, 0, 0.62), (0.3 * math.cos(q), 0.3 * math.sin(q), 0.2)], 0.012, black, 6, 1) for q in (0.5, 2.6, 4.7)]
    A = At(K, -5.0, 8.62, 180, 0.2); A.turn('base', [[0.0, 0.0], [0.15, 0.0], [0.15, 0.012], [0.02, 0.03], [0.0, 0.03]], 0, 0, 0, black, 18); A.pipe('stand', [(0, 0, 0.02), (0, 0, 1.36)], 0.009, chrome, 8, 1); A.pipe('mic', [(0, 0.02, 1.36), (0, -0.09, 1.44)], [0.012, 0.018], dark, 10, 1); A.turn('head', [[0.0, -0.028], [0.02, -0.022], [0.028, 0.0], [0.02, 0.022], [0.0, 0.028]], 0, -0.11, 1.455, silver, 12); A.pipe('cable', [(0, -0.02, 1.38), (0.05, 0.05, 0.9), (0.03, 0.03, 0.3), (0.2, 0.3, 0.02), (0.7, 0.5, 0.012)], 0.004, dark, 5, 4)
    D = At(K, -6.0, 7.1, 90); D.box('desk', -0.62, -0.42, 0.0, 0.62, 0.22, 0.86, black, 0.008, 0); D.box('mixer', -0.3, -0.3, 0.86, 0.3, 0.1, 0.93, K.paint('#2c2d31', 0.5), 0.006); [D.box('fader', -0.26 + i * 0.045, -0.24 + (i * 7 % 5) * 0.03, 0.93, -0.245 + i * 0.045, -0.21 + (i * 7 % 5) * 0.03, 0.94, silver, 0) for i in range(12)]; D.box('screen', -0.55, 0.0, 0.92, -0.18, 0.02, 1.16, dark, 0.004); D.face('lit', -0.535, 0.935, -0.195, 1.145, -0.001, K.glow('#9fc4ff', 1.2)); D.block(-0.62, -0.42, 0.62, 0.22, 1.0); D.put('cup_used', 0.45, -0.2, 0.86, 30, solid=False)
    R = At(K, 0, REAR); R.put('tv', -5.42, -0.06, 1.95, 180, 1.15, solid=False); K.mark('screen', -5.42, REAR - 0.1, 1.95, 180); R.put('tv', -4.02, -0.06, 1.9, 180, 0.9, solid=False); K.mark('screen', -4.02, REAR - 0.1, 1.9, 180)
    # the round sign of the house on the left wall
    L = At(K, -w, 0, 90); y, z, r = 6.75, 1.72, 0.56; n = 32; L.mesh('sign', [(y + r * math.cos(2 * math.pi * i / n), -0.035, z + r * math.sin(2 * math.pi * i / n)) for i in range(n)], [tuple(range(n))], K.slot('name', 1.12, 1.12, 0.5), uv=[(0.5 + 0.5 * math.cos(2 * math.pi * i / n), 0.5 + 0.5 * math.sin(2 * math.pi * i / n)) for i in range(n)]); L.pipe('hoop', [(y + r * math.cos(2 * math.pi * i / n), -0.035, z + r * math.sin(2 * math.pi * i / n)) for i in range(n)], 0.018, K.paint('#8a8f96', 0.35, 0.9), 8, 1, cyclic=True); L.lamp('spot', y, -0.9, 2.7, aim=(y, 0, z), lm=700, k=3000, deg=50, soft=0.6)
    for i, (x, y, c) in enumerate(((-5.9, 7.7, '#d04a9a'), (-5.0, 7.7, '#4a7ad0'), (-4.1, 7.7, '#d0a04a'))): A = At(K, x, y, 0, 2.72); A.turn('par', [[0.05, 0.0], [0.075, 0.02], [0.075, 0.17], [0.05, 0.2], [0.0, 0.2]], 0, 0.0, -0.12, dark, 14, 1); A.turn('gel', [[0.0, 0.005], [0.07, 0.005]], 0, 0, -0.12, K.glow(c, 3), 14, 1); A.pipe('yoke', [(-0.09, -0.1, -0.12), (-0.09, -0.1, 0.03), (0.09, -0.1, 0.03), (0.09, -0.1, -0.12)], 0.006, dark, 5, 1); K.lamp('spot', x, y + 0.1, 2.58, lm=260, k=3000, deg=40, soft=0.6, aim=(x + 0.3, 9.0, 0.9))


def pool(K, T, felt, brown, black, dark, rnd, h, silver, **_):      # a pool table with blue cloth, lengthwise, a lamp of green glass over it
    x, y = -4.98, 3.45; hx, hy, z = 0.62, 1.12, 0.8; A = At(K, x, y); wood = K.mat('wood_oak', tint='#5a3320', coat=0.5, rough=0.6); A.box('bed', -hx + 0.1, -hy + 0.1, z - 0.06, hx - 0.1, hy - 0.1, z - 0.03, felt, 0.001)
    cushion = lambda s, q: [(s * (q - 0.1), z - 0.03), (s * (q - 0.145), z - 0.012), (s * (q - 0.145), z - 0.004), (s * (q - 0.1), z)]
    for s in (-1, 1):
        for a, b in ((-hy + 0.19, -0.08), (0.08, hy - 0.19)): A.box('rail', s * hx, a, z - 0.05, s * (hx - 0.1), b, z, wood, 0.012, 1); A.prism('cushion', 1, cushion(s, hx), a, b, felt, 0.002)
        A.box('rail', -hx + 0.19, s * hy, z - 0.05, hx - 0.19, s * (hy - 0.1), z, wood, 0.012, 0); A.prism('cushion', 0, cushion(s, hy), -hx + 0.19, hx - 0.19, felt, 0.002)
    r = 0.062
    for px, py in [(a * (hx - 0.105), b * (hy - 0.105)) for a in (-1, 1) for b in (-1, 1)] + [(a * (hx - 0.085), 0) for a in (-1, 1)]: A.turn('pocket', [[r + 0.034, -0.05], [r + 0.034, 0.002], [r + 0.022, 0.006], [r + 0.004, 0.006], [r, -0.01], [r * 0.9, -0.1], [0.0, -0.11]], px, py, z - 0.004, dark, 16)
    for q in ((-hx, -hy, -hx + 0.05, hy), (hx - 0.05, -hy, hx, hy), (-hx + 0.05, -hy, hx - 0.05, -hy + 0.05), (-hx + 0.05, hy - 0.05, hx - 0.05, hy)): A.box('frame', q[0], q[1], z - 0.3, q[2], q[3], z - 0.05, wood, 0.006, 0 if q[2] - q[0] > 1 else 1)
    [A.box('leg', a * (hx - 0.2) - 0.09, b * (hy - 0.25) - 0.09, 0, a * (hx - 0.2) + 0.09, b * (hy - 0.25) + 0.09, z - 0.28, wood, 0.01, 2) for a in (-1, 1) for b in (-1, 1)]; A.block(-hx, -hy, hx, hy, z); K.mark('idle', x + 0.98, y + 0.3, 0, 270, role='browse')
    ball = [[0.0286 * math.sin(math.pi * j / 7), 0.0286 - 0.0286 * math.cos(math.pi * j / 7)] for j in range(8)]
    for c, bx, by in (('#e8e2d2', 0.05, -0.62), ('#d9a514', 0.12, 0.42), ('#1d3f8f', -0.18, 0.5), ('#a3201c', 0.21, 0.71), ('#4a2a6e', -0.3, 0.2), ('#c85a16', 0.33, -0.1), ('#1f6b3c', 0.02, 0.62), ('#141414', -0.28, -0.45)): A.turn('ball', ball, bx, by, z - 0.03, K.paint(c, 0.08, coat=0.8, name='ball'), 12)
    At(K, x + 0.12, y - 0.3, 118, z + 0.012).turn('cue', [[0.0, -0.72], [0.006, -0.72], [0.0065, -0.69], [0.014, 0.66], [0.0145, 0.74], [0.0, 0.742]], 0, 0, 0, K.paint('#d9b98a', 0.4), 10, 0)
    green, cream = K.paint('#1c5638', 0.18, coat=0.5), K.paint('#efe8d6', 0.4); shade = lambda B: (B.turn('shade', [[0.2, 0.0], [0.203, 0.004], [0.185, 0.05], [0.13, 0.105], [0.06, 0.135], [0.03, 0.15], [0.02, 0.22]], 0, 0, 0, green, 26), B.turn('in', [[0.2, 0.0], [0.181, 0.048], [0.126, 0.102], [0.0, 0.13]][::-1], 0, 0, 0, cream, 26), B.turn('bulb', [[0.0, 0.03], [0.028, 0.038], [0.036, 0.062], [0.026, 0.09], [0.014, 0.12]], 0, 0, 0, K.glow('#ffe2b4', 10), 12))
    for q in (-0.5, 0.5): P.pendant(K, 'palmers_shade', shade, x, y + q, 1.72, h, black, 0.005); K.lamp('spot', x, y + q, 1.79, lm=1300, k=3000, deg=122, soft=0.6, r=0.05)
    L = At(K, -K.w / 2, 0, 90); [L.box('rack', 1.3, -0.05, a, 2.1, -0.02, b, wood, 0.004, 0) for a, b in ((0.96, 1.0), (1.62, 1.67))]; L.box('foot', 1.3, -0.09, 0.28, 2.1, -0.02, 0.32, wood, 0.004, 0); cue = P.own(K, 'cue', lambda B: B.turn('cue', [[0.0, 0], [0.0145, 0.0], [0.014, 0.08], [0.0065, 1.43], [0.006, 1.46], [0.0, 1.462]], 0, 0, 0, K.paint('#d9b98a', 0.4), 10)); [L.put(cue, 1.4 + i * 0.1, -0.065, 0.32, rnd.uniform(0, 360), solid=False) for i in (0, 1, 3, 4, 6)]


def booths(K, T, w, red, black, cherry, rail, brown, **_):      # on the right: two booths in red under the window side, two low tables
    R = At(K, w, 0, 270); u = P.own(K, 'palmers_bench', lambda A: (A.box('base', -0.58, -0.44, 0, 0.58, 0.04, 0.36, black, 0.006, 0), P.pillow(A, 'pad', -0.6, -0.5, 0.36, 0.6, -0.04, 0.48, red, 0.035, (0, 0.004, 0.015), (8, 4, 1)), P.channels(A, -0.6, 0.6, 0.5, 1.08, -0.08, 0.05, red, 0.12, 0.02, 0.035), A.box('shell', -0.6, 0.03, 0.1, 0.6, 0.06, 1.1, black, 0.004, 0), A.box('cap', -0.6, -0.02, 1.08, 0.6, 0.07, 1.12, black, 0.006, 0)), solid=[[-0.6, -0.5, 0.6, 0.07, 1.12]])
    top = P.own(K, 'palmers_low', lambda A: (A.box('top', -0.58, -0.36, 0.71, 0.58, 0.36, 0.75, cherry, 0.012, 0), A.box('edge', -0.586, -0.366, 0.712, 0.586, 0.366, 0.742, rail, 0.01, 0), A.pipe('post', [(0.1, 0, 0.012), (0.1, 0, 0.71)], 0.04, rail, 14, 1), A.box('base', -0.18, -0.28, 0, 0.38, 0.28, 0.014, rail, 0.004)), solid=[[-0.58, -0.36, 0.58, 0.36, 0.75]]); x = w - 0.62
    for i, y in enumerate((1.75, 3.75)):
        t = 'b%d' % (i + 1); K.put(top, x, y, h=0); K.mark('table', x, y, 0.75, 0, id=t, w=1.16, d=0.72)
        for s in (-1, 1): K.put(u, x, y + s * 0.88, h=180 if s > 0 else 0); [P.seat(K, None, x + q, y + s * 0.58, 180 if s > 0 else 0, t, [x + q, y + s * 0.2], [x - 0.98, y + s * 0.3], 'booth', 0.49) for q in (-0.32, 0.26)]
        P.scatter(K, x, y, 0.75, [('napkin_holder', 0.42, 0.05, 90), ('squeeze_bottles', 0.4, -0.12, 85), ('menu_stand', 0.3, 0.14, 60)])
    for i, (x, y) in enumerate(((3.55, 1.85), (3.6, 3.9))):
        t = 'd%d' % (i + 1); K.put('table_square', x, y, h=90 * i); K.mark('table', x, y, 0.745, 0, id=t, w=0.7, d=0.7); P.scatter(K, x, y, 0.745, [('squeeze_bottles', 0.05, 0.1, 40), ('napkin_holder', -0.08, 0.04, 20)])
        for a in ((0, 90, 270), (90, 180, 270))[i]: s, c = math.sin(math.radians(a)), math.cos(math.radians(a)); P.seat(K, 'chair_metal', x - s * 0.6, y - c * 0.6, a, t, [x - s * 0.18, y - c * 0.18], loose=(0.04, 10))
    [P.board(R, sl, u_, c, pw, ph, brown, frame=0.03, deep=0.03, passe=ps, tilt=tl) for sl, u_, c, pw, ph, ps, tl in (('art1', -1.75, 1.75, 0.9, 0.62, 0.05, 0.4), ('art2', -3.75, 1.8, 0.95, 0.64, 0.0, -0.5), ('art4', -2.75, 1.95, 0.42, 0.56, 0.04, 0.6))]; R.put('dartboard', -5.35, -0.02, 1.73, solid=False)


def back(K, d, wall, brown, white, black, f, steel, silver, **_):      # the way to the restrooms, a banner over it
    A = At(K, 0, REAR); P.board(A, 'art3', -2.45, 2.55, 1.9, 0.36, black, b=-0.01, frame=0.02, deep=0.02); L, R, E = At(K, -3.36, 0, 90), At(K, -1.55, 0, 270), At(K, 0, d); [P.door(q, u - 0.41, u + 0.41, 2.03, K.paint('#3a3f45', 0.45), steel, black, b=-0.02) for q, u in ((L, 10.85), (R, -10.85))]; P.board(E, 'art5', -2.46, 1.6, 0.9, 0.62, brown, frame=0.03, passe=0.05); P.board(L, 'art6', 10.05, 1.65, 0.4, 0.5, brown, frame=0.025, passe=0.04); P.board(R, 'art4', -10.08, 1.65, 0.4, 0.52, brown, frame=0.025, passe=0.04)
    P.exit_sign(At(K, 0, 0, 0), f, -(DOOR[0] + DOOR[1]) / 2, 2.32); At(K, K.w / 2, 0, 270).put('extinguisher', -5.62, -0.012, 0.92, 180, solid=False); P.thermostat(At(K, K.w / 2, 0, 270), f, -5.95, 1.5); P.switch(At(K, 0, 0, 0), f, -2.75, 1.2, 3); K.lamp('spot', -2.45, 10.7, 2.36, lm=700, k=3000, deg=110, soft=0.8, aim=(-2.45, 10.7, 0))


def neon(A, a, c, s, text, color):      # OPEN and the like, bent out of one glass tube a letter
    S = dict(O=[[(0.15, 0), (0.03, 0.1), (0, 0.35), (0.03, 0.6), (0.15, 0.7), (0.3, 0.7), (0.42, 0.6), (0.45, 0.35), (0.42, 0.1), (0.3, 0), (0.15, 0)]], P=[[(0, 0), (0, 0.7), (0.28, 0.7), (0.4, 0.62), (0.4, 0.42), (0.28, 0.34), (0.02, 0.34)]], E=[[(0.38, 0), (0, 0), (0, 0.7), (0.38, 0.7)], [(0, 0.36), (0.3, 0.36)]], N=[[(0, 0), (0, 0.7), (0.4, 0), (0.4, 0.7)]]); g = A.K.glow(color, 5)
    for i, ch in enumerate(text): [A.pipe('neon', [(a + (i * 0.58 + x) * s, -0.02, c + z * s) for x, z in L], 0.0065, g, 6, 1) for L in S[ch]]


def overhead(K, T, w, h, silver, dark, f, rail, black, **_):
    lens = K.glow('#ffd9a4', 15)
    P.track(K, [0.1, 1.3], [0.1, 4.9], h - 0.1, [(0.06, [0.9, 1.6, 1.0], 0.9), (0.28, [0.9, 2.5, 1.0], 1.0), (0.5, [-0.9, 3.2, 1.0], 1.0), (0.72, [1.0, 4.0, 1.0], 1.0), (0.84, [1.22, 4.8, 1.75], 0.8), (0.94, [-0.9, 4.6, 1.0], 0.9)], silver, lens, lm=1650, k=2850, deg=58, top=h)
    P.track(K, [-1.9, 1.5], [-1.9, 5.3], h - 0.1, [(0.08, [-2.7, 2.2, 1.0], 0.9), (0.35, [-2.8, 3.2, 1.0], 1.0), (0.62, [-2.7, 4.2, 1.0], 0.9), (0.92, [-2.1, 6.3, 1.4], 0.9)], silver, lens, lm=1650, k=2850, deg=58, top=h)
    P.track(K, [0.4, 5.0], [4.9, 5.0], h - 0.1, [(0.05, [0.2, 6.2, 1.0], 0.9), (0.3, [1.6, 6.2, 1.0], 0.9), (0.55, [2.9, 6.2, 1.0], 0.9), (0.8, [4.2, 6.2, 1.0], 0.9)], silver, lens, lm=1650, k=2850, deg=56, top=h)
    P.track(K, [4.4, 1.2], [4.4, 4.6], h - 0.1, [(0.08, [5.7, 1.75, 0.8], 0.8), (0.32, [w, 1.75, 1.8], 0.7), (0.55, [3.6, 3.0, 0.8], 0.8), (0.78, [5.7, 3.75, 0.8], 0.8), (0.95, [w, 3.75, 1.8], 0.7)], silver, lens, lm=1650, k=2850, deg=54, top=h)
    can = P.own(K, 'palmers_can', lambda A: (A.turn('rim', [[0.045, 0.002], [0.047, -0.003], [0.062, -0.004], [0.065, 0]], 0, 0, 0, silver, 16), A.turn('lens', [[0.0, 0.004], [0.044, 0.0041]][::-1], 0, 0, 0, lens, 12)))
    for x, y, lm in ((2.05, 1.2, 700), (2.05, 3.0, 600), (-3.9, 6.0, 600), (-0.6, 5.4, 500), (1.0, 7.5, 650), (3.0, 7.5, 650), (4.9, 7.5, 600), (-1.6, 8.6, 500), (3.5, 5.4, 400)): K.put(can, x, y, h, solid=False); K.lamp('spot', x, y, h - 0.02, lm=lm * 1.7, k=2900, deg=105, soft=0.8, aim=(x, y, 0))
    P.track(K, [-4.9, 0.9], [-4.9, 7.0], h - 0.1, [(0.03, [-w, 1.0, 1.5], 0.9), (0.3, [-w, 2.9, 1.5], 0.9), (0.57, [-w, 4.8, 1.5], 0.9), (0.9, [-w, 6.75, 1.72], 1.0)], silver, lens, lm=1300, k=2850, deg=70, top=h)      # along the boards of the left wall
    # paper balls over the bar from the last feast, the neon in the window, what every ceiling has
    for x, y, z, c in ((0.3, 6.3, 2.36, '#d9808a'), (0.95, 6.25, 2.44, '#3a2f7a'), (1.75, 6.3, 2.4, '#c8262c'), (2.55, 6.25, 2.34, '#c23a1e'), (4.2, 6.3, 2.42, '#c8262c')): A = At(K, x, y, 180, z); A.turn('ball', [[0.0, -0.075], [0.045, -0.06], [0.072, -0.02], [0.072, 0.02], [0.045, 0.06], [0.0, 0.075]], 0, 0, 0, K.paint(c, 0.8, name='paper'), 14, smooth=20); A.pipe('thread', [(0, 0, 0.07), (0, 0, h - z)], 0.0012, dark, 3, 1)
    # neon in the windows, to be read from the street: a clover, a mug, OPEN in an orange frame
    G = At(K, 0, 0.05, 180); C = lambda x, z, r, t0=0, t1=360, n=14: [(x + r * math.cos(math.radians(t0 + (t1 - t0) * i / n)), -0.02, z + r * math.sin(math.radians(t0 + (t1 - t0) * i / n))) for i in range(n + (t1 - t0 < 360))]; tube = lambda q, c, s=3.5, ring=False, r=0.0065: G.pipe('neon', q, r, K.glow(c, s), 6, 1, cyclic=ring)
    [tube(C(-4.95 + 0.105 * math.cos(q), 1.78 + 0.105 * math.sin(q), 0.092, n=12), '#38e06a', ring=True) for q in [math.radians(v) for v in (0, 90, 180, 270)]]; tube([(-4.95, -0.02, 1.66), (-4.93, -0.02, 1.56), (-4.88, -0.02, 1.47)], '#38e06a'); tube(C(-4.95, 1.74, 0.31, n=26), '#ffe9c4', 2.4, True)
    x = -2.65; tube([(x - 0.13, -0.02, 1.86), (x - 0.12, -0.02, 1.5), (x + 0.12, -0.02, 1.5), (x + 0.13, -0.02, 1.86)], '#4a8cff'); tube(C(x + 0.13, 1.69, 0.1, -80, 80, 8), '#4a8cff'); [tube(C(x - 0.1 + i * 0.066, 1.89, 0.045, 0, 180, 6), '#fff4e0') for i in range(4)]; [tube([(x + q, -0.02, 1.57), (x + q, -0.02, 1.8)], '#ffb03a', 3) for q in (-0.055, 0.0, 0.055)]
    neon(G, -1.0, 1.62, 0.4, 'OPEN', '#ff3a2a'); tube([(-0.55 + sx * (0.56 - 0.07 * (1 - q[0])), -0.02, 1.765 + sz * (0.23 - 0.07 * (1 - q[1]))) for sx, sz, order in ((1, 1, 1), (-1, 1, -1), (-1, -1, 1), (1, -1, -1)) for q in ((1.0, 0.0), (0.92, 0.62), (0.62, 0.92), (0.0, 1.0))[::order]], '#ff8a2a', 3, True); K.lamp('panel', -0.55, 0.14, 1.8, lm=50, k=2000, w=1.0, d=0.4, aim=(-0.55, 2.0, 1.2)); K.lamp('panel', -4.95, 0.14, 1.75, lm=25, k=4500, w=0.5, d=0.4, aim=(-4.95, 2.0, 1.2))
    [P.sprinkler(K, f, x, y, h) for x, y in ((-4.6, 1.6), (-0.6, 1.9), (3.0, 3.0), (-3.6, 5.6), (1.6, 5.5), (-4.6, 7.4), (3.0, 8.4))]; P.smoke(K, f, 0.75, 3.95, h); P.camera(K, f, 1.02, 4.7, h); P.camera(K, f, -2.0, 6.05, h); P.speaker(At(K, 0, REAR), f, 0.05, 2.5); P.speaker(At(K, 0, 0, 0), f, 5.7, 2.5)
    for x, y in ((-1.4, 2.0), (2.6, 5.6)): T.box('grille', x - 0.29, y - 0.29, h - 0.01, x + 0.29, y + 0.29, h, dark, 0.003); [T.box('blade', x - 0.26, y + q - 0.012, h - 0.024, x + 0.26, y + q + 0.012, h - 0.01, rail, 0.002, 0) for q in (-0.2, -0.12, -0.04, 0.04, 0.12, 0.2)]


def shutter(A, a0, a1, c0, c1, mat):      # a wooden shutter with slats, fixed open
    [A.box('stile', *q, mat, 0.004) for q in ((a0, -0.045, c0, a0 + 0.05, 0, c1), (a1 - 0.05, -0.045, c0, a1, 0, c1), (a0 + 0.05, -0.045, c0, a1 - 0.05, 0, c0 + 0.07), (a0 + 0.05, -0.045, c1 - 0.07, a1 - 0.05, 0, c1), (a0 + 0.05, -0.045, (c0 + c1) / 2 - 0.06, a1 - 0.05, 0, (c0 + c1) / 2 + 0.06))]
    n = 24; [A.quad('slat', [(a0 + 0.05, -0.036, z), (a1 - 0.05, -0.036, z), (a1 - 0.05, -0.006, z + (c1 - c0 - 0.14) / n * 1.15), (a0 + 0.05, -0.006, z + (c1 - c0 - 0.14) / n * 1.15)], mat) for z in [c0 + 0.07 + (c1 - c0 - 0.14) * i / n for i in range(n)] if abs(z - (c0 + c1) / 2) > 0.05]


def street(K, black, rnd, **_):      # the house from outside: a false front of cedar boards, higher at the right, under it a black awning that swells to a hood over the door, brick below the windows
    A = S.wall_at(K, (XL, -T), (XR, -T)); X = lambda x: x - XL; L = XR - XL; z0, za = -0.2, 2.62; frame, maroon = K.paint('#15100f', 0.4, 0.3, name='frame'), K.paint('#451b19', 0.5, coat=0.2, name='maroon'); brick, cap = K.mat('brick', tint='#e1adb0'), K.paint('#5b2a25', 0.7, name='cap'); cedar = [K.mat('wood_oak', tint=c, rough=0.9, bump=1.2) for c in ('#e69759', '#d88747', '#f0a86a', '#df9052')]
    cloth, coal, white, glass2, under = K.mat('canvas', tint='#1b1c1f', two=1), K.paint('#4b4c4e', 0.6, name='shutter'), K.paint('#eeece6', 0.5, name='sash'), K.paint('#27333f', 0.06, coat=1.0, name='sky_glass'), K.paint('#17110e', 0.8, name='under'); xm, top0, top1 = X(-1.35), 4.75, 7.25
    for a, b, s, e, n, r_ in BAYS: S.bay(A, X(a), X(b), s, e, T, 0.1, n, 1, maroon, black, maroon, black, sill=(0.05, 0.07, cap), frame=0.07, bar=0.06, case=0.06, k=0.7)
    S.leaves(A, X(DOOR[0]), X(DOOR[1]), 2.1, 0.15, frame, frame, K.paint('#a9acb0', 0.25, 1.0), two=False, stile=0.12, foot=0.3, top=0.13, pull='bar')
    with S.Out(K):
        holes = [(X(a), X(b), s, e) for a, b, s, e, *_ in BAYS] + [(X(DOOR[0]), X(DOOR[1]), 0, 2.1)]; P.wall(A, 'wall', 0, X(DOOR[0]) - 0.16, 0.86, brick, z0=z0, solid=False); P.wall(A, 'wall', X(DOOR[1]) + 0.16, L, 0.86, brick, z0=z0, solid=False); P.wall(A, 'wood', 0, L, za + 0.9, maroon, holes, z0=0.0, b=0.012, solid=False)
        [A.box('cap', p, -0.045, 0.83, q, 0.02, 0.875, cap, 0.006, 0) for p, q in ((0, X(DOOR[0]) - 0.16), (X(DOOR[1]) + 0.16, L))]; [A.box('post', X(x) - 0.07, -0.04, 0.87, X(x) + 0.07, 0.02, za, maroon, 0.008, 2) for x in (-6.42, -3.8, -1.5, 0.62, 3.1, 5.9)]; [A.box('post', x - 0.08, -0.05, z0, x + 0.08, 0.02, za, frame, 0.008, 2) for x in (X(DOOR[0]) - 0.08, X(DOOR[1]) + 0.08)]
        P.reveal(A, X(DOOR[0]), X(DOOR[1]), 0, 2.1, 0, T, frame, foot=False); A.box('step', X(DOOR[0]) - 0.1, -0.3, z0, X(DOOR[1]) + 0.1, T, 0.0, K.mat('concrete_floor', tint='#a9a49c'), 0.01, 0)
        for i, ch in enumerate('7853'): S.letters(A, ch, X(DOOR[1]) + 0.36, 1.86 - i * 0.17, 0.12, white, 'inter_700', 0.006, b=0.004, res=2)
        # cedar boards above, the right part two floors high, with two sash windows and their shutters
        W = ((X(0.55), X(1.5)), (X(4.35), X(5.3))); P.planks(A, 'cedar', 0, za + 0.6, xm, top0 - 0.1, 0, cedar, 0.15, (2.2, 4.8), back=under, tones=(0.88, 1.08), seed=3, gap=0.0045); P.planks(A, 'cedar', xm, za + 0.6, L, top1 - 0.1, 0, cedar, 0.15, (2.2, 4.8), holes=[(a, 4.85, b, 6.55) for a, b in W], tones=(0.88, 1.08), seed=4, gap=0.0045)
        for a, b in W: P.blind(A, a, b, 4.85, 6.55, 0.06, white, glass2, 1, [0.5], white, 0.07, 0.06); A.mold('casing', [(a, 0, 4.85), (a, 0, 6.55), (b, 0, 6.55), (b, 0, 4.85)], (0, -1, 0), [[0.0, 0.0], [0.0, 0.03], [0.09, 0.03], [0.09, 0.0]], coal, closed=True); shutter(A, a - 0.52, a - 0.09, 4.8, 6.6, coal); shutter(A, b + 0.09, b + 0.52, 4.8, 6.6, coal)
        for a0, a1, t in ((0, xm, top0), (xm, L, top1)):      # flat black eaves on small brackets
            A.box('eave', a0 - 0.12, -0.42, t - 0.08, a1 + 0.12, 0.5, t + 0.05, frame, 0.01, 0); A.box('frieze', a0, -0.03, t - 0.3, a1, 0.02, t - 0.08, frame, 0.006, 0); n = max(3, round((a1 - a0) / 1.05)); [A.prism('bracket', 0, [(-0.30, t - 0.08), (-0.03, t - 0.08), (-0.03, t - 0.42), (-0.09, t - 0.4)], x - 0.045, x + 0.045, frame, 0.008) for x in [a0 + 0.12 + (a1 - a0 - 0.24) * i / n for i in range(n + 1)]]
        for x, t in ((0.0, top0), (xm, top1), (L, top1)): A.box('corner', x - 0.06, -0.035, za + 0.6 if x != xm else top0, x + 0.06, 0.03, t - 0.08, frame, 0.006, 2)
        deep = 5.2
        for hh, x, sgn in ((270, xm, 1), (90, L, -1)):      # its sides go back over the roof
            B = A.at(x, 0, hh); u = (-deep, 0) if sgn > 0 else (0, deep); P.planks(B, 'cedar', min(u), 4.4, max(u), top1 - 0.1, 0, cedar, 0.15, (2.0, 4.2), back=under, tones=(0.88, 1.08), seed=6 + sgn, gap=0.0045); B.box('eave', min(u), -0.12, top1 - 0.08, max(u), 0.1, top1 + 0.05, frame, 0.008, 0)
        A.quad('roof', [(xm, 0, top1), (L, 0, top1), (L, deep, top1), (xm, deep, top1)], under); A.at(0, deep, 0).face('rear', -L, 4.4, -xm, top1, 0, under); E = A.at(0, 0, 270); E.face('end', -0.9, 2.6, 0, top0, 0, cedar[0]); E = A.at(L, 0, 90); E.face('end', 0, 2.6, 0.9, top0, 0, cedar[0])
        # the awning along the whole front, its edge hanging down; the hood over the door with the name on it
        h0, h1 = X(0.62), X(3.44); zf, zt, out = 2.56, 3.42, 1.0
        for a0, a1 in ((0.05, h0), (h1, L - 0.05)):
            n = max(1, round((a1 - a0) / 1.6)); [A.quad('cloth', [(p, -out, zf), (q, -out, zf), (q, 0, zt), (p, 0, zt)], cloth) for p, q in [(a0 + (a1 - a0) * i / n, a0 + (a1 - a0) * (i + 1) / n) for i in range(n)]]; A.box('valance', a0, -out - 0.008, zf - 0.24, a1, -out + 0.004, zf + 0.004, cloth, 0.002, 0); [A.pipe('rib', [(a0 + (a1 - a0) * i / n, -out, zf + 0.004), (a0 + (a1 - a0) * i / n, 0, zt + 0.004)], 0.012, frame, 6, 1) for i in range(n + 1)]
            for x, f in ((a0, -1), (a1, 1)): q = [(x, 0, zt), (x, -out, zf), (x, -out, zf - 0.24), (x, 0, zf - 0.24)]; A.quad('cheek', q[::f], cloth)
        m, rx, rz, od = (h0 + h1) / 2, (h1 - h0) / 2, 1.18, 1.36; k = 18; arc = [(m - rx * math.cos(math.pi * i / k), zf + rz * math.sin(math.pi * i / k)) for i in range(k + 1)]; A.mesh('hood', [(x, b, z) for x, z in arc for b in (-od, 0)], [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(k)], cloth, smooth=True, sharp=60); A.mesh('hood_front', [(x, -od, z) for x, z in arc], [tuple(reversed(range(k + 1)))], cloth); A.box('valance', h0, -od - 0.008, zf - 0.26, h1, -od + 0.004, zf + 0.002, cloth, 0.002, 0)
        for x, hh in ((h0, -1), (h1, 1)): A.quad('cheek', [(x, 0, zf), (x, -od, zf), (x, -od, zf - 0.26), (x, 0, zf - 0.26)][::hh], cloth)
        A.pipe('hoop', [(x, -od - 0.004, z) for x, z in arc], 0.013, frame, 6, 1); S.letters(A, 'Palmers', m, zf + 0.33, 0.62, K.glow('#fff6dc', 0.8), 'pacifico', 0.02, 0.0, b=-od - 0.004, wide=1.95); [(A.pipe('rod', [(m + s * 1.02, 0, 4.72), (m + s * 0.66, -od + 0.02, zf + 0.97)], 0.013, frame, 6, 1), A.box('plate', m + s * 1.02 - 0.05, -0.012, 4.66, m + s * 1.02 + 0.05, 0, 4.78, frame, 0.003, 0)) for s in (-1, 1)]
        had = set(K.col['shell'].objects); B = S.wall_at(K, (0, 0), (1, 0)); S.letters(B, 'EST. 1956', 0, -0.13, 0.27, white, 'cormorant_600', 0.004, 0.12, b=-0.010, res=2); sl = math.atan2(out, zt - zf); M = A.M @ Matrix.Translation((X(-4.35), -0.62, zf + 0.38 / out * (zt - zf))) @ Matrix.Rotation(-sl, 4, 'X') @ B.M.inverted()      # on the slope of the cloth
        for o in K.col['shell'].objects:
            if o not in had: o.data.transform(M)
        # a box of sheet metal hangs out between the windows, neon on both its faces
        c = X(2.93); D = A.at(c, -0.9, 90); tin, plate, blue, rose = K.paint('#8b8f94', 0.45, 0.7, name='tin'), K.paint('#8f786d', 0.4, coat=0.3, name='sign_face'), K.glow('#5a7dff', 1.8), K.glow('#ff4a35', 1.8); D.box('blade', -0.6, -0.17, 4.98, 0.6, 0.17, 6.46, tin, 0.008); m2 = 5.72
        for F in (D.at(0, -0.171), D.at(0, 0.171, 0)):
            F.box('plate', -0.565, -0.006, 5.015, 0.565, 0.0, 6.425, plate, 0.002); [F.pipe('hoop', [(r_ * math.cos(2 * math.pi * i / 30), -0.022, m2 + r_ * math.sin(2 * math.pi * i / 30)) for i in range(30)], 0.008, g_, 5, 1, cyclic=True) for r_, g_ in ((0.5, rose), (0.36, rose))]; S.letters(F, 'Palmers', 0, m2 - 0.07, 0.2, blue, 'pacifico', 0.012, 0.0, b=-0.026, wide=1.02, res=2)
            [F.pipe('dash', [(0.43 * math.cos(q + t), -0.022, m2 + 0.43 * math.sin(q + t)) for t in (-0.09, 0, 0.09)], 0.009, blue, 5, 1) for q in [math.radians(v) for v in (40, 65, 90, 115, 140, 220, 245, 270, 295, 320)]]
        [A.pipe('arm', [(c, 0, z), (c, -0.32, z)], 0.025, frame, 8, 1) for z in (5.25, 6.2)]; A.box('alarm', X(5.78), -0.06, 5.5, X(5.92), 0, 5.66, K.paint('#b3202a', 0.4, name='flag_red'), 0.01, 0)
        # the flag at the left corner
        r_, w_, b_ = K.paint('#a92332', 0.75, name='flag_red'), K.paint('#eeebe4', 0.75, name='flag_white'), K.paint('#2f3560', 0.75, name='flag_blue'); fx, fw, ft, fl = X(-6.5), 1.45, 4.5, 2.85; wave = lambda u, v: -1.12 - 0.05 * math.sin(u * 6 + v * 2.2) * (0.3 + v)
        for i in range(13):
            for j in range(8):
                u0, u1, v0, v1 = i / 13, (i + 1) / 13, j / 8, (j + 1) / 8; mt = b_ if i < 7 and j < 3 else (r_ if i % 2 == 0 else w_); p = [(fx + fw * u, wave(u, v), ft - fl * v) for u, v in ((u0, v1), (u1, v1), (u1, v0), (u0, v0))]; A.quad('flag', p, mt); A.quad('flag', p[::-1], mt)
        for i in range(6):
            for j in range(8): u, v = (0.62 + i * 1.15) / 13, (0.3 + j * 0.33) / 8; x, y, z, s = fx + fw * u, wave(u, v) - 0.004, ft - fl * v, 0.017; A.quad('star', [(x - s, y, z), (x, y, z - s), (x + s, y, z), (x, y, z + s)], w_)
        A.pipe('pole', [(fx - 0.06, -1.1, ft + 0.02), (fx + fw + 0.06, -1.1, ft + 0.02)], 0.014, frame, 6, 1); [A.pipe('pole', [(x, 0, ft + 0.3), (x, -1.1, ft + 0.02)], 0.01, frame, 6, 1) for x in (fx + 0.1, fx + fw - 0.1)]


def ways(K):
    W = lambda *p, **k: K.mark('way', 0, 0, pts=[list(q) for q in p], **k); y = 5.2
    W((2.02, 0.4), (2.0, 1.3), (2.05, 2.6), (2.1, 4.0), (2.15, 5.1), (1.58, 5.31), (1.2, 5.52), (0.86, 5.31), (0.5, y), (-0.6, y), (-1.93, y), (-3.75, y)); W((2.0, 1.3), (0.5, 1.45), (-0.9, 1.5), (-1.93, 1.55), (-2.9, 1.55), (-4.0, 1.7), (-4.0, 3.6), (-3.75, y))
    W((0.5, 1.45), (0.14, 2.3), (0.12, 3.5), (0.12, 4.6), (0.5, y)); W((-1.93, 1.55), (-1.93, 2.5), (-1.93, 3.5), (-1.93, 4.5), (-1.93, y)); W((-1.93, y), (-1.64, 6.0), (-1.64, 7.9), (-2.45, 8.9), (-2.46, 10.2)); W((-3.75, y), (-3.4, 6.7), (-3.2, 7.7), (-2.45, 8.9)); W((2.15, 5.1), (3.5, 5.05), (4.85, 5.0), (4.76, 3.95), (4.76, 2.95), (4.76, 1.75), (4.5, 0.72), (3.5, 0.6), (2.45, 0.75), (2.0, 1.3)); W((4.76, 2.95), (3.55, 2.88), (2.05, 2.6))
    W((4.85, 5.0), (5.7, 5.7), (5.72, 7.2), (3.6, 7.55), (1.4, 7.55), (0.4, 7.9), staff=1)
