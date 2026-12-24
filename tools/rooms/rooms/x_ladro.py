# A true copy: Caffe Ladro in Kirkland, 104 Central Way, after photographs of its front and its room. A small house front at the corner of Market Street: gray-green stucco, one long window of four by three panes, the door beside it as
# high as the window and open all day, over both a long black board with the name; six garden chairs side by side before it. Inside it is long and narrow and slate blue, with a mustard band under a cream ceiling, a stained concrete
# floor, a round window in the left wall, and on the left the bar: black like a blackboard, with a coffee branch in colored chalk along it (ours), a marble top, white glass bells over it, two round pastry cases at its end. On the right a
# butcher's block on turned white legs under big yellow schoolhouse lamps, and shelves with cups over a dark cupboard.
# The measures were worked out from two photographs; the wall in our map (8.45 m) fits them to a few centimeters.
import math, random, sys
from pathlib import Path
from mathutils import Vector
sys.path.insert(0, str(Path(__file__).resolve().parent.parent)); import parts as P, wares as W_, fronts as S
from parts import At
TAU = math.pi * 2
T, H, LOW, STEP = 0.25, 3.55, 3.43, 3.20      # the wall to the street; the ceiling, and its lower part near the front, up to y = STEP
X = lambda v: v - 4.225      # from the left end of the house front to the room's x
WL, WR, D1, D2, HA, HB, DH = X(0.28), X(7.85), 9.0, 8.25, X(4.27), X(5.87), 11.2      # left and right wall; the far wall, the wall with the shelves; the passage between them and how far it goes
SILL, HEAD = 0.74, 2.90; WIN, DOOR = (X(0.40), X(6.45)), (X(6.66), X(7.72)); OPEN = (X(6.56), X(8.14))
RY, RZ, RR = 2.90, 2.43, 0.80      # the round window in the left wall: its middle and its radius
E0, E1, E2, E3, E4 = [Vector(v) for v in ((WL, 1.93), (X(3.01), 2.08), (X(3.56), 2.62), (X(3.56), 4.87), (X(3.56), 5.66))]      # the bar's outer edge: from the left wall round the corner and into the room; from E3 on it is lower
DEEP, TOP, TOP2 = 0.70, 1.06, 0.93
OUTLINE = [[WL, 0], [WR, 0], [WR, D2], [HB, D2], [HB, DH], [HA, DH], [HA, D1], [WL, D1]]
ROOM = dict(w=7.9, d=DH + 0.05, h=H, seed=5, outline=[[round(a, 3), round(b, 3)] for a, b in OUTLINE], front=dict(glass=[round(WIN[0], 3), round(WIN[1], 3)], sill=SILL, head=HEAD, door=[round(v, 3) for v in DOOR], hinge='r', wall=T, own=True, stand=80, at=dict(b='107390089', wall=5, s=4.225), cuts=[[5, 0, 8.46, 4.2], [4, 14.78 - 5.6, 14.8, 4.2]]))
LOOKS = [dict(id='ladro', suits=['cafe'], art1='forest', art2='leaf', art3='bird', nameBack='#24221f', nameInk='#f0a640', letters=2)]
SIZES = dict(coffee_grinder=(0.2, 0.25, 0.55), till=(0.34, 0.19, 0.23))


def build(K):
    f = P.fixtures(K); wood = lambda t, r=1.0, **k: K.mat('wood_oak', tint=t, rough=r, **k)
    m = dict(K=K, f=f, rnd=K.rnd, blue=K.mat('plaster_smooth', tint='#6d7b91', slot='wall'), cream=K.mat('plaster_lime', tint='#dcd4bc', rough=0.8), yellow=K.paint('#d6a62a', 0.5, name='mustard'), floor=K.mat('concrete_floor', tint='#a98463', rough=0.75, slot='floor'), marble=K.mat('marble_gray'), black=K.paint('#17171a', 0.55, name='black'), board=K.paint('#1a1a1c', 0.75, name='board_black'), terra=K.paint('#b5673b', 0.6, name='terra'), steel=K.paint('#bcbfc1', 0.27, 1.0, name='steel_satin'), chrome=K.paint('#c9ccce', 0.16, 1.0, name='chrome'),
        maroon=wood('#4a2326', 0.8), oak=wood('#c7935a'), white=K.paint('#efede7', 0.4, name='white'), green=K.paint('#5b6a63', 0.45, name='frame_green'), stucco=K.mat('out_stucco', tint='#a5a694'), orange=K.paint('#ee8a27', 0.5, name='orange'), dark=K.paint('#101011', 0.8, name='dark'), glass=K.glass('#f3f9f7', 0.0), silver=K.paint('#aeb1b3', 0.42, 0.85, name='zinc'))
    m.update(A=At(K, 0, -T, 180), L=At(K, WL, 0, 90), R=At(K, WR, 0, 270), B=At(K, 0, D1), C=At(K, 0, D2), F0=S.wall_at(K, E0, E1), F1=S.wall_at(K, E1, E2), F2=S.wall_at(K, E2, E3), F3=S.wall_at(K, E3, E4)); P.ghosts(K, SIZES)
    for part in (shell, front, bar, on_bar, cases, behind, right, seats, lamps, passage): part(**m)
    ways(K); P.wear(K, 0.12); S.finish(K); P.tidy(K)
    # the spots of the two photographs: a: the room from the door, s: the front
    K.cam('a', (X(5.74), 1.37, 1.68), (X(5.74) - 2.636, 5.618, 1.772), 15.2); K.cam('s', (X(7.09), -5.58, 1.61), (X(7.09) - 2.10, -1.045, 1.651), 34.6); K.cam('b', (X(2.0), 0.9, 1.62), (X(6.0), 7.0, 1.3), 20); K.cam('c', (0.8, 7.0, 1.62), (-1.2, 0.5, 1.4), 20); K.cam('t', (6.5, -9.5, 1.65), (-0.6, 0, 1.9), 28); K.cam('u', (-9.5, -6.0, 1.65), (-2.8, 1.0, 1.9), 28)


# ------------------------------------------------------------------------- the room itself
def disc(A, a0, a1, z0, z1, c, z, r, mat, b=0.0, n=40, name='wall'):      # a wall with a round hole
    s = r + 0.12; q = [(a0, z0, c - s, z1), (c + s, z0, a1, z1), (c - s, z0, c + s, z - s), (c - s, z + s, c + s, z1)]
    for x0, y0, x1, y1 in q:
        if x1 - x0 > 1e-3 and y1 - y0 > 1e-3: A.face(name, x0, y0, x1, y1, b, mat)
    V, F = [], []
    for i in range(n + 1): t = TAU * i / n; u, v = math.cos(t), math.sin(t); k = s / max(abs(u), abs(v)); V += [(c + r * u, b, z + r * v), (c + k * u, b, z + k * v)]
    # (the corners of the square are met exactly: a corner point for each quarter)
    for i in range(n): a = 2 * i; F.append((a, a + 1, a + 3, a + 2))
    A.mesh(name, V, F, mat)
    for i in range(n):
        t0, t1 = TAU * i / n, TAU * (i + 1) / n; p, q = [(math.cos(t) * s / max(abs(math.cos(t)), abs(math.sin(t))), math.sin(t) * s / max(abs(math.cos(t)), abs(math.sin(t)))) for t in (t0, t1)]
        if abs(abs(p[0]) - s) < 1e-6 and abs(abs(q[1]) - s) < 1e-6 or abs(abs(p[1]) - s) < 1e-6 and abs(abs(q[0]) - s) < 1e-6:
            e = (math.copysign(s, p[0] + q[0]), math.copysign(s, p[1] + q[1]))
            if abs(p[0] - q[0]) > 1e-6 and abs(p[1] - q[1]) > 1e-6: A.mesh(name, [(c + p[0], b, z + p[1]), (c + e[0], b, z + e[1]), (c + q[0], b, z + q[1])], [(0, 1, 2)], mat)

def tube(A, c, z, r, b0, b1, mat, n=40): V = [(c + r * math.cos(TAU * i / n), b, z + r * math.sin(TAU * i / n)) for i in range(n) for b in (b0, b1)]; A.mesh('reveal', V, [(2 * i, 2 * ((i + 1) % n), 2 * ((i + 1) % n) + 1, 2 * i + 1)[::-1] for i in range(n)], mat, smooth=True, sharp=60)      # what one sees looking into a round hole
def ring(A, c, z, r0, r1, b0, b1, mat, n=40): A.mold('ring', [(c + r1 * math.cos(TAU * i / n), b1, z + r1 * math.sin(TAU * i / n)) for i in range(n)], (0, -1, 0), [(0.0, 0.0), (0.0, b1 - b0), (r1 - r0, b1 - b0), (r1 - r0, 0.0)], mat, closed=True, smooth=50)

def shell(K, blue, cream, yellow, floor, white, f, black, dark, L, R, B, C, A, terra, **_):
    for x0, y0, x1, y1 in ((WL, 0, WR, D2), (WL, D2, HB, D1), (HA, D1, HB, DH)): P.sheet(K, 'floor', x0, y0, x1, y1, 0, floor)
    for x0, y0, x1, y1, z in ((WL, 0, WR, STEP, LOW), (WL, STEP, WR, D2, H), (WL, D2, HB, D1, H), (HA, D1, HB, DH, 3.2)): P.sheet(K, 'ceil', x0, y0, x1, y1, z, cream, False)
    At(K, 0, STEP, 0).face('step', -WR, LOW, -WL, H, 0, cream); At(K, 0, D1, 180).face('lintel', HA, 3.2, HB, H, 0, blue)
    disc(L, 0, D1, 0, H, RY, RZ, RR, blue, name='wall_l'); R.face('wall_r', -D2, 0, 0, H, 0, blue); C.face('wall_s', HB, 0, WR, H, 0, blue)
    P.wall(B, 'wall_f', WL, HA, H, blue, [(X(1.45), X(2.44), 1.11, 2.25)], t=0.14, jamb=white, solid=False); I = S.inner(A, T); P.wall(I, 'wall_front', -WR, -WL, H, blue, [(-WIN[1], -WIN[0], SILL, HEAD), (-min(OPEN[1], WR - 0.001), -OPEN[0], 0, HEAD)], solid=False)
    At(K, HA, 0, 90).face('hall', D1, 0, DH, 3.2, 0, blue); At(K, HB, 0, 270).face('hall', -DH, 0, -D2, 3.2, 0, blue); At(K, 0, DH).face('hall', HA, 0, HB, 3.2, 0, blue)
    # the mustard band and skirting, the ledge that runs along the left wall
    L.box('band', 0, -0.022, 3.04, D1, 0, 3.16, yellow, 0.004, 1 if False else 0); R.box('band', -D2, -0.022, 2.93, 0, 0, 3.05, yellow, 0.004, 0)
    for Q, a0, a1 in ((B, WL, HA), (At(K, HA, 0, 90), D1, DH), (At(K, HB, 0, 270), -DH, -D2), (R, -D2, -0.3)): Q.box('skirt', a0, -0.016, 0, a1, 0, 0.14, yellow, 0.004, 0)
    L.box('ledge', RY + RR + 0.25, -0.10, 1.955, D1, 0, 1.99, blue, 0.004); L.box('under', RY + RR + 0.25, -0.03, 1.88, D1, 0, 1.955, blue, 0.004); L.box('ledge', 0.05, -0.05, 1.30, RY - RR - 0.0, 0, 1.33, blue, 0.004) if False else None
    K.wall([(DOOR[1], 0), (WR, 0), (WR, D2), (HB, D2), (HB, DH), (HA, DH), (HA, D1), (WL, D1), (WL, 0), (DOOR[0], 0)])


# ------------------------------------------------------------------------- the front
# The name on the board, drawn with a broad pen of our own: a line of swinging letters, uncial, with long f's. In heights of a small letter; each stroke: points, and how it is pressed
GLYPHS = {
    'C': (1.52, [[(1.36, 1.86), (1.20, 1.98), (0.92, 1.90), (0.52, 1.62), (0.18, 1.08), (0.14, 0.52), (0.42, 0.08), (0.88, -0.02), (1.22, 0.22), (1.26, 0.56), (1.02, 0.74), (0.80, 0.62), (0.84, 0.44)], [(1.24, 2.06), (1.30, 1.92), (1.16, 1.70)]]),
    'a': (0.98, [[(0.10, 0.80), (0.28, 0.98), (0.52, 0.92), (0.62, 0.66), (0.62, 0.24), (0.76, 0.03), (0.98, 0.10)], [(0.62, 0.58), (0.36, 0.52), (0.12, 0.32), (0.16, 0.06), (0.38, 0.0), (0.60, 0.18)]]),
    'f': (0.72, [[(-0.26, -0.40), (-0.10, -0.52), (0.08, -0.42), (0.22, 0.0), (0.30, 0.62), (0.42, 1.24), (0.62, 1.60), (0.86, 1.58), (0.92, 1.42)], [(0.02, 0.88), (0.36, 0.92), (0.70, 1.00)]]),
    'e': (0.92, [[(0.86, 0.94), (0.60, 1.00), (0.28, 0.86), (0.10, 0.50), (0.20, 0.14), (0.52, 0.00), (0.86, 0.14)], [(0.12, 0.50), (0.44, 0.52), (0.78, 0.58)], [(0.80, 0.70), (0.86, 0.56), (0.78, 0.46)]]),
    'L': (1.28, [[(0.02, 1.78), (0.24, 1.90), (0.52, 1.88), (0.72, 1.94)], [(0.46, 1.88), (0.42, 1.10), (0.36, 0.22)], [(0.00, 0.00), (0.20, 0.16), (0.46, 0.14), (0.78, 0.00), (1.08, 0.04), (1.24, 0.30)]]),
    'd': (1.10, [[(0.94, 0.62), (0.70, 0.94), (0.34, 0.90), (0.12, 0.52), (0.24, 0.12), (0.58, 0.00), (0.88, 0.22), (0.98, 0.72), (0.92, 1.30), (0.72, 1.64), (0.42, 1.66), (0.18, 1.88), (0.02, 1.72)], [(0.66, 1.78), (0.86, 1.68), (0.96, 1.96)]]),
    'r': (0.86, [[(0.06, 0.90), (0.24, 0.88), (0.26, 0.46), (0.24, 0.02)], [(0.10, 0.00), (0.40, 0.00)], [(0.26, 0.60), (0.46, 0.92), (0.70, 0.96), (0.82, 0.76)]]),
    'o': (1.00, [[(0.50, 0.98), (0.16, 0.80), (0.10, 0.36), (0.36, 0.01), (0.72, 0.10), (0.90, 0.54), (0.76, 0.90), (0.48, 0.98)]])}
def penned(A, text, a, c, high, mat, deep=0.03, b=0.0, thick=0.215, fine=0.085, pen=38):      # text written from a on, on the line c; high: a small letter; -> how long it is
    x = a
    for ch in text:
        if ch == ' ': x += 0.42 * high; continue
        w, strokes = GLYPHS[ch]
        for q in strokes:
            q = [Vector(p) for p in q]; q = [2 * q[0] - q[1]] + q + [2 * q[-1] - q[-2]]; L = []
            for i in range(1, len(q) - 2):
                for k in range(5): t = k / 5; p0, p1, p2, p3 = q[i - 1:i + 3]; L.append(0.5 * (2 * p1 + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (3 * p1 - p0 - 3 * p2 + p3) * t ** 3))
            L.append(q[-2]); n = len(L); lo, hi = [], []
            for i, p in enumerate(L):
                d = (L[min(n - 1, i + 1)] - L[max(0, i - 1)]).normalized(); s = Vector((-d.y, d.x)); an = math.atan2(d.y, d.x) - math.radians(pen); w_ = fine + (thick - fine) * abs(math.sin(an)) ** 0.9; e = min(i, n - 1 - i); w_ *= 0.55 + 0.45 * min(1, e / 2.5); lo.append(p - s * w_ / 2); hi.append(p + s * w_ / 2)
            at = lambda p, d: (x + p.x * high, d, c + p.y * high); V = [at(p, b - deep) for p in lo] + [at(p, b - deep) for p in hi]; A.mesh('letter', V, [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)], mat)
            rim = lo + hi[::-1]; k = len(rim); V = [at(p, d) for p in rim for d in (b - deep, b)]; A.mesh('letter', V, [(2 * i, 2 * i + 1, 2 * ((i + 1) % k) + 1, 2 * ((i + 1) % k)) for i in range(k)], mat, smooth=True, sharp=40)
        x += w * high
    return x - a

def garden_chair(A, m, dark):      # a garden chair with a high back like a fan and wide arms, of brown boards; it looks to the front
    for s in (-1, 1):
        A.prism('leg', 0, [(-0.40, 0.0), (-0.31, 0.0), (-0.31, 0.545), (-0.40, 0.545)], s * 0.315 - 0.013, s * 0.315 + 0.013, m, 0.004, 2); A.prism('side', 0, [(-0.415, 0.24), (-0.415, 0.36), (-0.30, 0.375), (0.42, 0.10), (0.50, 0.0), (0.38, 0.0)], s * 0.275 - 0.013, s * 0.275 + 0.013, m, 0.004, 1)
        A.prism('arm', 2, [(s * 0.24, -0.46), (s * 0.30, -0.475), (s * 0.40, -0.44), (s * 0.42, -0.30), (s * 0.37, 0.10), (s * 0.30, 0.28), (s * 0.24, 0.28)], 0.545, 0.570, m, 0.006, 1); A.prism('brace', 0, [(-0.36, 0.42), (-0.33, 0.545), (-0.22, 0.545)], s * 0.335 - 0.012, s * 0.335 + 0.012, m, 0.003)
    for i in range(6): t = i / 5; y, z = -0.40 + 0.46 * t, 0.375 - 0.155 * t; A.prism('slat', 0, [(y - 0.037, z + 0.012), (y - 0.037, z + 0.033), (y + 0.037, z + 0.008), (y + 0.037, z - 0.013)], -0.275, 0.275, m, 0.004, 0)
    tops = (0.955, 1.045, 1.085, 1.045, 0.955)
    for i, zt in enumerate(tops):      # the back: five boards spread like fingers, each with a round top
        u = i - 2; x0, x1 = u * 0.092, u * 0.124; w0, w1 = 0.043, 0.0585; b = lambda z: 0.085 + (z - 0.20) * 0.36; out = [(x0 - w0, 0.19), (x0 + w0, 0.19), (x1 + w1, zt - 0.10 - 0.035 * max(0, u)), (x1 + w1 * 0.80, zt - 0.03 - 0.028 * max(0, u)), (x1 + 0.0 - u * 0.012, zt), (x1 - w1 * 0.80, zt - 0.03 - 0.028 * max(0, -u)), (x1 - w1, zt - 0.10 - 0.035 * max(0, -u))]; n = len(out)
        V = [(x, b(z), z) for x, z in out] + [(x, b(z) + 0.022, z) for x, z in out]; A.mesh('back', V, [tuple(range(n)), tuple(reversed(range(n, 2 * n)))] + [(j, n + j, n + (j + 1) % n, (j + 1) % n) for j in range(n)], m, grain=2)
    for z in (0.40, 0.70): A.box('rail', -0.27, 0.085 + (z - 0.20) * 0.36 + 0.024, z - 0.035, 0.27, 0.085 + (z - 0.20) * 0.36 + 0.046, z + 0.035, m, 0.004, 0)
    A.box('front', -0.30, -0.422, 0.235, 0.30, -0.402, 0.37, m, 0.004, 0); [A.turn('bolt', [[0.0, 0.004], [0.006, 0.003], [0.007, 0.0]], x, -0.402 if False else -0.4005, z, dark, 6, 1) for x in (-0.315, 0.315) for z in (0.27, 0.33)]

def front(K, A, L, green, stucco, cream, black, white, yellow, blue, oak, marble, f, rnd, orange, dark, **_):
    pale = K.paint('#c9c0a8', 0.7, name='soffit'); I = S.inner(A, T); wood_in = K.paint('#5b6a63', 0.45, name='frame_green')
    S.bay(A, WIN[0], WIN[1], SILL, HEAD, T, 0.07, 4, 3, green, wood_in, stucco, blue, sill=(0.045, 0.06, green), frame=0.065, bar=0.045, deep=0.05, case=0.07)
    a0, a1 = OPEN
    with S.Out(K):
        P.wall(A, 'wall', X(0), X(8.45), 4.2, stucco, [(*WIN, SILL, HEAD), (*OPEN, 0, HEAD)], solid=False)
        [A.box('surround', *q, green, 0.004) for q in ((WIN[0] - 0.05, -0.022, SILL - 0.05, WIN[0] + 0.004, 0.03, HEAD + 0.05), (WIN[1] - 0.004, -0.022, SILL - 0.05, WIN[1] + 0.05, 0.03, HEAD + 0.05), (WIN[0] + 0.004, -0.022, HEAD - 0.004, WIN[1] - 0.004, 0.03, HEAD + 0.05), (a0 - 0.05, -0.022, 0, a0 + 0.004, 0.03, HEAD + 0.05), (a1 - 0.004, -0.022, 0, a1 + 0.05, 0.03, HEAD + 0.05), (a0 + 0.004, -0.022, HEAD - 0.004, a1 - 0.004, 0.03, HEAD + 0.05))]
        for x, d in ((a0, 1), (a1, -1)): A.quad('reveal', [(x, 0, 0), (x, T, 0), (x, T, HEAD), (x, 0, HEAD)][::d], green)
        A.quad('reveal', [(a0, 0, HEAD), (a0, T, HEAD), (a1, T, HEAD), (a1, 0, HEAD)], green)
        [A.box('frame', *q, green, 0.004) for q in ((a0, 0.05, 0, DOOR[0], 0.16, HEAD), (DOOR[1], 0.05, 0, DOOR[1] + 0.06, 0.16, HEAD), (a1 - 0.06, 0.05, 0, a1, 0.16, HEAD), (DOOR[0], 0.05, HEAD - 0.07, a1 - 0.06, 0.16, HEAD), (DOOR[1] + 0.06, 0.05, 0, a1 - 0.06, 0.16, 0.42), (DOOR[1] + 0.06, 0.05, 1.55, a1 - 0.06, 0.16, 1.60))]; A.face('pane', DOOR[1] + 0.05, 0.40, a1 - 0.05, HEAD - 0.05, 0.10, K.glass('#f2f7f5', 0.0))
        A.box('saddle', a0, 0.0, 0, a1, T, 0.012, K.paint('#9b9d9e', 0.4, 1.0, name='saddle'), 0.004)
        # the board, the name on it, what is to be had left and right of it
        A.box('board', X(0.58), -0.035, 3.04, X(6.20), 0, 3.60, K.paint('#26241f', 0.55, name='sign_board'), 0.004); y = -0.035
        S.letters(A, 'ESPRESSO', X(1.22), 3.315, 0.145, white, 'mont_400', 0.022, 0.07, b=y, res=3, wide=1.16); penned(A, 'Caffe', X(1.84), 3.245, 0.245, orange_sign(K), 0.03, y); penned(A, 'Ladro', X(3.41), 3.245, 0.245, orange_sign(K), 0.03, y); S.letters(A, 'BAKERY', X(5.50), 3.355, 0.150, white, 'mont_400', 0.022, 0.07, b=y, res=3, wide=1.0)
        # the ceiling of the walk before it
        A.box('soffit', X(0) - 0.0, -1.15, 3.80, X(8.45), 0.0, 4.20, pale, 0.01); A.box('fascia', X(0), -1.17, 3.76, X(8.45), -1.13, 4.21, stucco, 0.006)
        for x in (1.6, 4.4, 7.2): A.turn('light', [[0.0, -0.012], [0.07, -0.012], [0.085, 0.0]], X(x), -0.62, 3.80, K.glow('#ffe6c0', 3.0), 18)
        A.box('base', X(0), -0.02, 0, WIN[1] + 0.03, 0, 0.10, K.paint('#7f8173', 0.8, name='base'), 0.006)
        bowl = [[0.0, 0.012], [0.075, 0.014], [0.088, 0.052], [0.095, 0.054], [0.115, 0.0], [0.108, 0.0]]; A.turn('bowl', bowl[::-1], X(6.07), -0.36, -0.16, K.paint('#b9bcbf', 0.28, 1.0, name='bowl'), 22); A.turn('water', [[0.0, 0.040], [0.083, 0.040]][::-1], X(6.07), -0.36, -0.16, K.paint('#5e7078', 0.05, name='water'), 18)
        # round the corner: the wall to Market Street with the round window
        G = S.wall_at(K, (X(0), 5.35), (X(0), -T)); c = 5.35 - RY; disc(G, 0, 5.6, 0, 4.2, c, RZ, RR, stucco); tube(G, c, RZ, RR, 0, 0.12, stucco); ring(G, c, RZ, RR - 0.05, RR, 0.08, 0.14, green); gl = [(c + (RR - 0.03) * math.cos(TAU * i / 32), 0.12, RZ + (RR - 0.03) * math.sin(TAU * i / 32)) for i in range(32)]; G.mesh('pane', gl, [tuple(range(32))], K.glass('#f2f7f5', 0.0))
        for q in (-0.27, 0.27): w = math.sqrt((RR - 0.04) ** 2 - q * q); G.box('muntin', c + q - 0.012, 0.09, RZ - w, c + q + 0.012, 0.118, RZ + w, green, 0.002); G.box('muntin', c - w, 0.088, RZ + q - 0.012, c + w, 0.116, RZ + q + 0.012, green, 0.002)
        ring(G, c, RZ, RR + 0.0, RR + 0.10, -0.03, 0.0, stucco); G.box('base', 0, -0.02, 0, 5.6, 0, 0.10, K.paint('#7f8173', 0.8, name='base'), 0.006)
    tube(L, RY, RZ, RR, 0, 0.16, yellow); [L.box('muntin', RY + q - 0.011, 0.165, RZ - w, RY + q + 0.011, 0.185, RZ + w, oak, 0.002) or L.box('muntin', RY - w, 0.163, RZ + q - 0.011, RY + w, 0.183, RZ + q + 0.011, oak, 0.002) for q in (-0.27, 0.27) for w in [math.sqrt((RR - 0.04) ** 2 - q * q)]]; ring(L, RY, RZ, RR - 0.045, RR, 0.14, 0.20, oak)
    r_ = RR * 0.86; K.kept.setdefault('panes', []).append(dict(a=L.xy(RY - r_, 0.12), b=L.xy(RY + r_, 0.12), z0=round(RZ - r_, 3), z1=round(RZ + r_, 3)))
    # inside of the door's opening, and the door: a tall leaf with one pane, open all day
    for x, d in ((-OPEN[0], -1), (-min(OPEN[1], WR), 1)): I.box('jamb', x - (0.03 if d < 0 else 0), 0, 0, x + (0.03 if d > 0 else 0), 0.09, HEAD, green, 0.003)
    S.leaves(A, DOOR[0], DOOR[1], HEAD - 0.07, 0.105, green, green, K.paint('#8b7a55', 0.35, 1.0, name='brass_old'), False, 0.12, 0.42, 0.14, 0.0, pull='thumb', panel=True); K.kept['panes'].append(dict(a=I.xy(-OPEN[1] + 0.35, 0.02), b=I.xy(-OPEN[0] - 0.03, 0.02), z0=0.05, z1=HEAD - 0.06))
    I.box('mat', -DOOR[1] - 0.1, -1.0, 0, -DOOR[0] + 0.1, -0.12, 0.009, K.paint('#1f2226', 0.95, name='mat'), 0.004)
    chair = P.own(K, 'garden_chair', lambda B: garden_chair(B, K.paint('#a8816f', 0.62, name='board_brown'), dark), solid=[[-0.4, -0.47, 0.4, 0.45, 0.9]])
    for x in (0.62, 1.55, 2.49, 3.43, 4.37, 5.31): q = K.slack(X(x), -T - 0.62, 180, 0.03, 4); K.put(chair, q[0], q[1], -0.16, h=q[2], part='front')

def orange_sign(K): return K.paint('#f0a53c', 0.5, name='sign_orange')


# ------------------------------------------------------------------------- the bar
def rim(d):      # the bar's outline d behind its front edge
    P_ = [E0, E1, E2, E3, E4]; N = []; L = []
    for a, b in zip(P_, P_[1:]): u = (b - a).normalized(); N.append((a + Vector((-u.y, u.x)) * d, u))
    out = [Vector((WL, (N[0][0] + N[0][1] * ((WL - N[0][0].x) / N[0][1].x)).y))]
    for (p, u), (q, v) in zip(N, N[1:]): k = u.x * v.y - u.y * v.x; out.append(p + u * (((q.x - p.x) * v.y - (q.y - p.y) * v.x) / k) if abs(k) > 1e-6 else q)
    out.append(N[-1][0] + N[-1][1] * (P_[-1] - P_[-2]).length); return out

def picture(K, name, rough=0.8):
    import kit; from importlib import import_module; z = import_module('rooms_x_zoka') if 'rooms_x_zoka' in sys.modules else None; import bpy, json
    file = kit.LIB / 'src' / 'twins' / (name + '.png'); m = bpy.data.materials.new(name); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; b = N['Principled BSDF']; t = N.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(str(file), check_existing=True); u = N.new('ShaderNodeUVMap'); u.uv_map = 'uv'; L.new(u.outputs[0], t.inputs[0]); L.new(t.outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = rough; m['room'] = json.dumps(dict(own=str(file), rough=rough, size=1)); return m

def bar(K, F0, F1, F2, F3, board, marble, terra, black, oak, rnd, **_):
    Z = At(K); lo, hi = rim(0.035), rim(DEEP - 0.04); o, i = rim(-0.03), rim(DEEP)
    Z.prism('body', 2, [tuple(v) for v in lo[:4] + hi[:4][::-1]], 0, TOP - 0.04, black, 0.002); Z.prism('body', 2, [tuple(v) for v in lo[3:] + hi[3:][::-1]], 0, TOP2 - 0.04, black, 0.002)
    Z.prism('top', 2, [tuple(v) for v in o[:4] + i[:4][::-1]], TOP - 0.04, TOP, marble, 0.004); Z.prism('top', 2, [tuple(v) for v in o[3:] + i[3:][::-1]], TOP2 - 0.04, TOP2, marble, 0.004); F3.box('step', -0.02, -0.03, TOP2, 0.0, DEEP, TOP - 0.04, black, 0.002)
    art, end = picture(K, 'ladro_front'), picture(K, 'ladro_end'); L2, L3 = (E3 - E2).length, (E4 - E3).length; W = L2 + L3; z0 = 0.15; hh = TOP - 0.04 - z0; L0, L1 = (E1 - E0).length, (E2 - E1).length
    q = lambda A, a0, a1, z1, u0, u1, m: A.quad('chalk', [(a0, 0.024, z0), (a1, 0.024, z0), (a1, 0.024, z1), (a0, 0.024, z1)], m, uv=[(u0, 0), (u1, 0), (u1, (z1 - z0) / hh), (u0, (z1 - z0) / hh)])
    q(F2, 0, L2, TOP - 0.04, 0, L2 / W, art); q(F3, 0, L3, TOP2 - 0.04, L2 / W, 1, art); W = 1.9 + L1; q(F0, max(0, L0 - 1.9), L0, TOP - 0.04, 0, 1.9 / W, end); q(F1, 0, L1, TOP - 0.04, 1.9 / W, 1, end)
    for A, l in ((F0, L0), (F1, L1), (F2, L2), (F3, L3)): A.box('foot', 0, 0.006, 0, l, 0.035, 0.15, terra, 0.004, 0)
    for v in (E1, E2, E4): B = At(K, v.x, v.y, 135 if v is not E4 else 90); B.box('corner', -0.016, 0.004, 0, 0.016, 0.05, (TOP if v is not E4 else TOP2) - 0.04, terra, 0.004, 2)
    for A, l in ((F0, L0), (F1, L1), (F2, L2), (F3, L3)): A.block(0, -0.02, l, DEEP, TOP)

def bell(A, white, metal):      # a small glass bell on a cloth cord, under a rose of plaster; it hangs 1.19 m down
    z = -1.19; A.turn('rose', [[0.0, -0.030], [0.05, -0.030], [0.062, -0.022], [0.07, -0.024], [0.10, -0.016], [0.13, -0.018], [0.15, -0.006], [0.155, 0.0]], 0, 0, 0, A.K.paint('#e7e0cd', 0.7, name='plaster_rose'), 28, smooth=30); A.turn('cap', [[0.0, -0.075], [0.020, -0.070], [0.045, -0.045], [0.05, -0.030]], 0, 0, 0, metal, 18)
    A.pipe('cord', [(0, 0, -0.07), (0, 0, z + 0.16)], 0.0045, metal, 6, 1); A.turn('neck', [[0.0, 0.17], [0.024, 0.165], [0.03, 0.12], [0.036, 0.085], [0.02, 0.08]][::-1], 0, 0, z, metal, 16); A.turn('shade', [[0.072, -0.07], [0.082, -0.066], [0.080, -0.02], [0.066, 0.045], [0.040, 0.088], [0.0, 0.092]], 0, 0, z, A.K.glow('#fff0d2', 3.6), 22)

def school(A, brass):      # a schoolhouse lamp: a broad shade of yellow glass, white where the light comes through, on a rod; 1.02 m down
    z = -1.02; K = A.K; A.turn('rose', [[0.0, -0.02], [0.10, -0.02], [0.115, -0.028], [0.19, -0.022], [0.215, -0.008], [0.22, 0.0]], 0, 0, 0, K.paint('#e7e0cd', 0.7, name='plaster_rose'), 32, smooth=30); A.turn('cup', [[0.0, -0.085], [0.03, -0.080], [0.055, -0.045], [0.058, -0.022]], 0, 0, 0, brass, 20); A.pipe('rod', [(0, 0, -0.08), (0, 0, z + 0.13)], 0.011, brass, 10, 1); A.turn('gallery', [[0.0, 0.14], [0.03, 0.135], [0.055, 0.10], [0.085, 0.086], [0.088, 0.070], [0.0, 0.068]][::-1], 0, 0, z, brass, 24)
    o = A.turn('shade', [[0.0, -0.145], [0.06, -0.135], [0.098, -0.108], [0.108, -0.088], [0.176, -0.066], [0.190, -0.050], [0.206, 0.020], [0.204, 0.034], [0.150, 0.058], [0.088, 0.074]], 0, 0, z, K.glow('#ffd838', 2.6), 32); A.turn('white', [[0.0, -0.1462], [0.061, -0.1362], [0.099, -0.1092]], 0, 0, z, K.glow('#fff1c4', 3.6), 28)

def on_bar(K, F0, F1, F2, F3, steel, chrome, black, white, orange, marble, oak, rnd, dark, f, glass, **m):
    own = lambda n, g: P.own(K, 'l_' + n, g); w = lambda A, n, a, b, h=0, s=1.0, z=TOP, **k: A.put(n, a, b, z, h, s, solid=False, **k); L0, L1, L2 = (E1 - E0).length, (E2 - E1).length, (E3 - E2).length
    cup = own('cup_orange', lambda A: (A.turn('cup', [[0.0, 0.0], [0.024, 0.0], [0.026, 0.004], [0.040, 0.022], [0.047, 0.046], [0.0475, 0.066], [0.046, 0.0665], [0.044, 0.046], [0.036, 0.024], [0.0, 0.013]], 0, 0, 0, orange, 20), A.pipe('ear', [(0.045, 0, 0.055), (0.068, 0, 0.056), (0.072, 0, 0.036), (0.043, 0, 0.028)], 0.0045, orange, 6, 3))); K.kept['l_cup'] = cup
    stack = own('stack_orange', lambda A: tumblers(A, orange, 14)); jar = own('jar_sugar', lambda A: (A.turn('jar', [[0.0, 0.0], [0.038, 0.0], [0.042, 0.006], [0.042, 0.07], [0.036, 0.08]], 0, 0, 0, K.paint('#dfe6e6', 0.15, coat=0.4, name='china_blue'), 16), A.turn('lid', [[0.0, 0.10], [0.03, 0.098], [0.038, 0.082], [0.038, 0.076]][::-1], 0, 0, 0, steel, 16)))
    # the machine: long, low and steel, its back to the guests; the orange cups warm on it
    mach = own('machine', lambda A: machine(A, steel, chrome, black, dark)); w(F2, mach, 1.02, 0.42, 180); [w(F2, cup, 0.70 + i * 0.105, 0.30 + 0.02 * (i % 2), rnd.uniform(0, 360), 1.0, TOP + 0.375) for i in range(7)]; [w(F2, cup, 0.72 + i * 0.105, 0.48, rnd.uniform(0, 360), 1.0, TOP + 0.375) for i in range(5)]; K.mark('steam', *F2.xy(1.3, 0.62), TOP + 0.2)
    w(F2, 'coffee_grinder', 1.74, 0.42, 180, 1.05); w(F2, 'coffee_grinder', 1.98, 0.42, 176, 1.05)
    # plants and small blackboards along the edge
    pt = own('pot_celadon', lambda A: (A.turn('pot', [[0.0, 0.0], [0.075, 0.0], [0.105, 0.05], [0.115, 0.11], [0.108, 0.16], [0.118, 0.175], [0.105, 0.178], [0.10, 0.15]], 0, 0, 0, K.paint('#8fa9a6', 0.3, coat=0.3, name='celadon'), 26), A.turn('earth', [[0.0, 0.152], [0.10, 0.15]][::-1], 0, 0, 0, K.paint('#2e231b', 0.95, name='earth'), 16))); sp = own('spider', lambda A: fronds(A, 11, 54, 0.16, 0.34, 0.013, '#7fa34a')); w(F1, pt, 0.36, 0.24, 0); w(F1, sp, 0.36, 0.24, 20, 1.05)
    bowl = own('bowl_white', lambda A: (A.turn('bowl', [[0.0, 0.0], [0.05, 0.0], [0.085, 0.03], [0.092, 0.075], [0.086, 0.076], [0.078, 0.04]], 0, 0, 0, white, 24), A.turn('earth', [[0.0, 0.062], [0.082, 0.062]][::-1], 0, 0, 0, K.paint('#2e231b', 0.95, name='earth'), 16))); po = own('pothos', lambda A: pothos(A, 8, 40, 0.09, 0.06, 0.03, 0.046)); w(F2, bowl, 0.86, 0.13, 0); w(F2, po, 0.86, 0.13, 60)
    def slate(A, W, Hh, m): A.prism('back', 0, [(0.0, 0.0), (0.016, 0.0), (0.016 + Hh * 0.34, Hh * 0.94), (Hh * 0.34, Hh * 0.95)], -W / 2, W / 2, m, 0.003); A.quad('slot_list', [(-W / 2 + 0.022, 0.002, 0.026), (W / 2 - 0.022, 0.002, 0.026), (W / 2 - 0.022, Hh * 0.34 - 0.012, Hh * 0.95 - 0.024), (-W / 2 + 0.022, Hh * 0.34 - 0.012, Hh * 0.95 - 0.024)], K.slot('list', W - 0.044, Hh - 0.05), uv=[(0, 0), (1, 0), (1, 1), (0, 1)])
    w(F2, own('slate_orange', lambda A: slate(A, 0.34, 0.26, K.paint('#d08a2c', 0.5, name='frame_orange'))), 0.34, 0.14, 176); w(F2, own('slate_black', lambda A: slate(A, 0.18, 0.27, black)), 1.18, 0.12, 184); [w(F2, jar, 1.40 + i * 0.105, 0.12, 0) for i in range(2)]
    [w(F2, stack, 1.66 + i * 0.09, 0.16 + 0.07 * (i % 2), 0, 0.62) for i in range(4)]; card = own('card', lambda A: A.prism('card', 0, [(-0.05, 0), (0.0, 0.18), (0.05, 0)], -0.06, 0.06, K.paint('#e9dfc4', 0.7, name='card'), 0.001)); w(F2, card, 2.12, 0.13, 172)
    # the till on the lower part
    Z3 = TOP2; w(F3, 'till', 0.30, 0.40, 0, 1.0, Z3); w(F3, 'card_reader', 0.52, 0.16, 184, 1.0, Z3); w(F3, card, 0.68, 0.18, 190, 0.9, Z3); [w(F3, stack, 0.12 + i * 0.092, 0.56, 0, 1.0, Z3) for i in range(3)]; w(F3, 'tip_jar', 0.16, 0.14, 0, 1.0, Z3)
    # the end toward the street: what one takes along to the cup
    for n, a, b, h, s in (('straws', L0 - 2.35, 0.22, 0, 1.1), ('utensils', L0 - 2.2, 0.34, 0, 0.7), ('syrup_bottles', L0 - 1.55, 0.48, 180, 1.0), ('carafe', L0 - 1.18, 0.30, 0, 1.1), ('milk_jug', L0 - 0.95, 0.40, 40, 1.3), ('coffee_brewer', L0 - 0.62, 0.42, 180, 0.95), ('napkins', L0 - 1.85, 0.18, 10, 1.0), ('sugar_caddy', L0 - 1.42, 0.18, 0, 1.2)): w(F0, n, a, b, h, s)
    w(F0, own('bowl_dish', lambda A: A.turn('bowl', [[0.0, 0.0], [0.04, 0.0], [0.075, 0.02], [0.088, 0.055], [0.082, 0.056], [0.066, 0.024], [0.0, 0.012]], 0, 0, 0, white, 22)), L0 - 0.30, 0.16)
    # the wire rack with beans in front of the corner
    B = At(K, X(2.62), 1.62, 196); wire = K.paint('#1b1b1d', 0.45, 0.4, name='wire_black')
    for x in (-0.24, 0.24): B.pipe('post', [(x, 0.17, 0), (x, 0.17, 1.50)], 0.008, wire, 6, 1); B.pipe('post', [(x, -0.17, 0), (x, -0.17, 0.10), (x, 0.17, 0.42)], 0.007, wire, 6, 2)
    bags = [own('bag_%d' % i, lambda A, c=c: bean_bag(A, c)) for i, c in enumerate(('#e8892b', '#ece7da', '#a9cbd6'))]
    for j, z in enumerate((0.12, 0.44, 0.76, 1.08)):
        for y in (-0.17, 0.0, 0.17): B.pipe('wire', [(-0.24, y, z), (0.24, y, z)], 0.004, wire, 4, 1)
        [B.pipe('wire', [(x, -0.17, z), (x, 0.17, z)], 0.003, wire, 4, 1) for x in (-0.24, -0.12, 0.0, 0.12, 0.24)]; B.pipe('wire', [(-0.24, -0.17, z + 0.05), (0.24, -0.17, z + 0.05)], 0.004, wire, 4, 1)
        for i in range(3): B.put(bags[(i + j) % 3 if j < 3 else 2], -0.155 + i * 0.155 + rnd.uniform(-0.01, 0.01), -0.07, z + 0.004, 180 + rnd.uniform(-6, 6), solid=False); B.put(bags[(i + j + 1) % 3], -0.155 + i * 0.155, 0.07, z + 0.004, 180 + rnd.uniform(-6, 6), solid=False)
    B.box('sign', -0.21, 0.10, 1.32, 0.21, 0.115, 1.56, orange, 0.003); S.letters(B, 'LOCALLY ROASTED', 0, 1.42, 0.032, K.paint('#2a1c12', 0.6, name='ink_brown'), 'mont_700', 0.002, 0.06, b=0.10, res=1, wide=0.38); B.block(-0.26, -0.2, 0.26, 0.2, 1.5)
    # marks
    v = F3.p(0.42, -0.46); K.mark('order', v.x, v.y, Z3, F3.deg(0), at=F3.xy(0.60, 0.22)); [K.mark('idle', x, y, 0, h, role='queue', n=i) for i, (x, y, h) in enumerate(((0.05, 4.35, 330), (0.18, 3.55, 350), (0.45, 2.75, 340), (0.95, 2.05, 320)))]; K.mark('idle', 0.22, 6.35, 0, 262, role='bar')
    a, b = F3.xy(0.3, DEEP + 0.40), F2.xy(1.05, DEEP + 0.42); K.mark('stand', a[0], a[1], 0, 90, role='cashier'); K.mark('stand', b[0], b[1], 0, 90, role='barista'); K.mark('stand', -1.85, 6.75, 0, 90, role='server')

def bean_bag(A, c):      # beans in a paper bag, its top folded over, a plain label
    K = A.K; m = K.paint(c, 0.6, name='bag'); V = []
    for z, w, d in ((0, 0.050, 0.034), (0.012, 0.054, 0.038), (0.16, 0.054, 0.036), (0.205, 0.054, 0.012), (0.225, 0.054, 0.006)): V += [(-w, -d, z), (w, -d, z), (w, d, z), (-w, d, z)]
    A.mesh('bag', V, [(4 * j + i, 4 * j + (i + 1) % 4, 4 * j + 4 + (i + 1) % 4, 4 * j + 4 + i) for j in range(4) for i in range(4)] + [(16, 17, 18, 19)], m, smooth=True, sharp=35); A.quad('label', [(-0.040, -0.0385, 0.03), (0.040, -0.0385, 0.03), (0.040, -0.0372, 0.115), (-0.040, -0.0372, 0.115)], K.paint('#f3efe4', 0.7, name='label')); A.quad('line', [(-0.026, -0.0388, 0.066), (0.026, -0.0388, 0.066), (0.026, -0.0386, 0.076), (-0.026, -0.0386, 0.076)], K.paint('#2a1c12', 0.6, name='ink_brown'))

def machine(A, steel, chrome, black, dark):      # 1.0 m wide, low, of two groups; plain steel at the back, black ends
    w, d = 0.47, 0.27; prof = [(-d, 0.09), (-d - 0.02, 0.12), (-d - 0.02, 0.30), (-d + 0.02, 0.345), (0.20, 0.345), (0.23, 0.32), (0.21, 0.25), (0.10, 0.21), (0.10, 0.09)]; A.prism('body', 0, prof, -w, w, steel, 0.006, None)
    for s in (-1, 1): A.prism('side', 0, [(-d - 0.03, 0.06), (-d - 0.03, 0.32), (-d + 0.02, 0.37), (0.24, 0.37), (0.30, 0.31), (0.24, 0.21), (0.30, 0.06)], s * w, s * (w + 0.04), black, 0.010); [A.turn('foot', [[0.028, 0], [0.032, 0.01], [0.02, 0.025], [0.02, 0.09]], s * (w - 0.05), y, 0, black, 12) for y in (-0.20, 0.20)]
    A.box('tray', -w + 0.01, -0.24, 0.05, w - 0.01, 0.30, 0.09, steel, 0.006, 0); A.box('grate', -w + 0.03, 0.08, 0.09, w - 0.03, 0.29, 0.096, dark, 0.001); [A.pipe('rail', [(-w + 0.01, y, 0.345), (-w + 0.01, y, 0.39), (w - 0.01, y, 0.39), (w - 0.01, y, 0.345)], 0.0055, chrome, 8, 1) for y in (-0.255, 0.19)]; A.box('plate', -w, -0.26, 0.345, w, 0.20, 0.372, steel, 0.002, 0)
    for x in (-0.22, 0.22): A.turn('group', [[0.0, 0.13], [0.036, 0.13], [0.044, 0.17], [0.044, 0.21], [0.03, 0.22]], x, 0.17, 0, chrome, 18); A.pipe('handle', [(x, 0.21, 0.145), (x, 0.30, 0.14), (x, 0.36, 0.132)], [0.012, 0.014, 0.017], black, 8, 2)

def tumblers(A, m, n): q = [[0.0375, 0.0]]; [q.extend(([0.0425, i * 0.0125 + 0.001], [0.0425, i * 0.0125 + 0.007], [0.0395, i * 0.0125 + 0.0085])) for i in range(n)]; t = n * 0.0125; A.turn('cups', q[1:] + [[0.0395, t], [0.030, t + 0.092], [0.0265, t + 0.093], [0.0, t + 0.090]], 0, 0, 0, m, 14, smooth=30)

def pothos(A, seed=1, n=46, r0=0.11, z=0.17, trail=0.16, size=0.052, vines=0, long=0.6):      # a bushy pot plant, heart-shaped leaves on thin stalks; vines: how many hang down in front, so long
    K = A.K; r = random.Random(seed); greens = [K.paint(c, 0.34, name='leaf_pothos') for c in ('#4f8a33', '#6aa43e', '#3f7430', '#83b94e')]; B = {i: ([], []) for i in range(4)}
    def leaf(o, f, side, s):
        nn = side.cross(f).normalized(); nn = nn if nn.z - nn.y > 0 else -nn; V, F = B[r.randrange(4)]; k = len(V)
        for a, b, h in ((0, 0, 0), (-0.55, 0.30, 0.10), (-0.62, 0.75, 0.06), (-0.36, 1.25, -0.02), (0, 1.75, -0.16), (0.36, 1.25, -0.02), (0.62, 0.75, 0.06), (0.55, 0.30, 0.10), (0, 0.72, -0.04)): V.append(tuple(o + side * (a * s) + f * (b * s) + nn * (h * s)))
        F += [(k + 8, k + j, k + (j + 1) % 8) for j in range(8)] + [(k + 8, k + (j + 1) % 8, k + j) for j in range(8)]
    for i in range(n):
        t = r.uniform(0, TAU); q = r0 * (0.35 + 1.25 * math.sqrt(r.random())); up = z + 0.20 * (1 - (q / (r0 * 1.7)) ** 2) * r.uniform(0.5, 1.15) + 0.02; low = i / n > 0.75
        if low: q = r0 * r.uniform(1.15, 1.6); up = z - trail * r.random()
        c, d = math.cos(t), math.sin(t); tilt = r.uniform(-0.2, 0.9) + (0.7 if low else 0); leaf(Vector((c * q, d * q, up)), Vector((c * math.cos(tilt), d * math.cos(tilt), -math.sin(tilt))), (Vector((-d, c, 0)) + Vector((0, 0, r.uniform(-0.35, 0.35)))).normalized(), size * r.uniform(0.7, 1.25))
    for _ in range(vines):
        t = -math.pi / 2 + r.uniform(-1.2, 1.2); L = long * r.uniform(0.4, 1.05); x, y, k = math.cos(t) * r0 * 1.4, math.sin(t) * r0 * 1.4, z - 0.03; pts = [(math.cos(t) * r0 * 0.6, math.sin(t) * r0 * 0.6, z + 0.03), (x, y, k)]; m_ = max(3, round(L / 0.055))
        for j in range(m_): x += r.uniform(-0.012, 0.012); k -= L / m_; pts.append((x, y, k)); a = -math.pi / 2 + r.uniform(-1.3, 1.3); leaf(Vector((x, y, k)), Vector((math.cos(a) * 0.75, math.sin(a) * 0.75, -0.62)).normalized(), Vector((-math.sin(a), math.cos(a), r.uniform(-0.25, 0.25))).normalized(), size * r.uniform(0.7, 1.1))
        A.pipe('vine', pts, 0.0019, greens[2], 4, 1)
    for i, (V, F) in B.items(): F and A.mesh('leaf', V, F, greens[i], smooth=True, sharp=80)

def fronds(A, seed=1, n=26, z=0.15, long=0.34, wide=0.021, green='#3c6d35'):      # long narrow leaves in a fountain
    K = A.K; r = random.Random(seed); m1, V, F = K.paint(green, 0.4, name='leaf_frond'), [], []
    for i in range(n):
        t = TAU * i / n * 2.4 + r.uniform(-0.3, 0.3); L = long * r.uniform(0.7, 1.1); rise = r.uniform(0.25, 1.15); c, s = math.cos(t), math.sin(t); k = len(V); m = 6
        for j in range(m + 1): u = j / m; x = L * u * math.cos(rise) * (1 + 0.15 * u); y = z + L * (math.sin(rise) * u - 0.85 * u * u * math.cos(rise) * 0.9); w = wide * (0.4 + 1.2 * u) * (1 - u) ** 0.5 + 0.0008; V += [(c * x - s * w, s * x + c * w, y), (c * x, s * x, y - w * 0.35), (c * x + s * w, s * x - c * w, y)]
        for j in range(m): a = k + 3 * j; F += [(a, a + 1, a + 4, a + 3), (a + 1, a + 2, a + 5, a + 4), (a + 3, a + 4, a + 1, a), (a + 4, a + 5, a + 2, a + 1)]
    A.mesh('leaf', V, F, m1, smooth=True, sharp=80)


def case(A, black, steel, glass, white, w=0.70):      # a pastry case with a round front: 0.72 deep, 1.30 high
    K = A.K; h = w / 2; n = 10; arc = [(-0.36 + 0.40 * (1 - math.cos(math.pi / 2 * i / n)), 0.62 + 0.62 * math.sin(math.pi / 2 * i / n)) for i in range(n + 1)] + [(0.30, 1.24)]
    A.box('base', -h, -0.36, 0.06, h, 0.36, 0.58, black, 0.004); A.box('toe', -h + 0.02, -0.33, 0, h - 0.02, 0.34, 0.06, black, 0); A.box('sill', -h, -0.37, 0.58, h, 0.36, 0.62, steel, 0.003); A.box('grille', -h + 0.06, -0.366, 0.12, h - 0.06, -0.358, 0.20, K.paint('#2b2b2d', 0.6, name='grille'), 0.001)
    for s in (-1, 1):      # its ends: black, as high as the glass, with an edge as wide as a thumb
        q = [(y, z) for y, z in arc] + [(0.36, 1.24), (0.36, 0.62)]; A.prism('end', 0, [(y - 0.012 if i < n + 1 else y, z + 0.012) for i, (y, z) in enumerate(arc)] + [(0.36, 1.252), (0.36, 1.21), (0.29, 1.21)] + [(y + 0.030 * math.cos(math.pi / 2 * min(i, n) / n), z - 0.030 * math.sin(math.pi / 2 * min(i, n) / n)) for i, (y, z) in list(enumerate(arc))[n::-1]], s * h - 0.012 if s > 0 else -h, s * h if s > 0 else -h + 0.012, black, 0.002); A.quad('side', [(s * (h - 0.006), y, z) for y, z in arc] + [(s * (h - 0.006), 0.36, 1.24), (s * (h - 0.006), 0.36, 0.62)], glass)
    V = [(x, y, z) for y, z in arc for x in (-h + 0.01, h - 0.01)]; A.mesh('front', V, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(arc) - 1)], glass, smooth=True, sharp=60); A.box('top', -h, 0.04, 1.24, h, 0.36, 1.262, black, 0.003); A.box('rear', -h, 0.335, 0.62, h, 0.36, 1.24, black, 0.002)
    for z, y0 in ((0.80, -0.27), (1.00, -0.16)): A.box('shelf', -h + 0.02, y0, z, h - 0.02, 0.32, z + 0.008, glass, 0.001); A.box('light', -h + 0.03, y0 + 0.004, z - 0.010, h - 0.03, y0 + 0.018, z - 0.001, K.glow('#fff0cf', 5), 0)
    A.box('light', -h + 0.03, 0.02, 1.215, h - 0.03, 0.05, 1.232, K.glow('#fff0cf', 5), 0)

def cases(K, black, steel, glass, white, rnd, oak, **_):
    c = P.own(K, 'l_case', lambda A: case(A, black, steel, glass, white)); tray = P.own(K, 'l_tray', lambda A: A.box('tray', -0.15, -0.11, 0, 0.15, 0.11, 0.010, K.paint('#2b2b2c', 0.6, name='slate'), 0.003)); plate = P.own(K, 'l_plate', lambda A: A.box('tray', -0.15, -0.11, 0, 0.15, 0.11, 0.010, white, 0.004))
    for j, y in enumerate((6.08, 6.82)):
        A = At(K, X(3.50) - 0.36, y + 0.02, 90); A.put(c, 0, 0, 0, 180, solid=False); A.block(-0.36, -0.37, 0.36, 0.37, 1.26); K.lamp('panel', *A.p(0, 0.0, 1.205), lm=420, k=3300, w=0.05, d=0.6)
        for z, y0, L in ((0.622, 0.0, (('muffin', 6), ('muffin_b', 5)) if j else (('loaf', 2), ('cake', 1))), (0.808, 0.03, (('croissant', 4), ('roll', 5)) if j else (('cookie', 6), ('bagel', 5))), (1.008, 0.10, (('donut', 4), ('donut_b', 4)) if j else (('croissant', 3), ('muffin', 4)))):
            for i, (n, k) in enumerate(L):
                a = -0.165 + i * 0.33; A.put(tray if (i + j) % 2 else plate, a, y0, z, 180, solid=False)
                for q in range(k): v = A.p(a - 0.075 + (q % 3) * 0.075 if n not in ('loaf', 'cake', 'croissant') else a - 0.06 * (k > 1) + (q % 2) * 0.13, y0 - 0.05 + (q // 3) * 0.095 if n not in ('loaf', 'cake', 'croissant') else y0 - 0.04 + (q // 2) * 0.10, z + 0.010); W_.put(K, n, v.x, v.y, v.z, rnd.uniform(0, 360) if n != 'loaf' else 90)

def behind(K, L, B, blue, white, black, marble, maroon, steel, chrome, f, rnd, orange, dark, yellow, terra, **_):      # the wall behind the bar: the ledge with plants, stars of tin, the menu, and the work top under it
    P.cabinet(L.at(0, -0.62), 2.45, 7.7, 0, 0.90, 0.62, black, f['steel'], [(0.8, 'pair'), (0.6, 'drawers'), (0.8, 'pair'), (0.7, 'steel'), (0.8, 'pair'), (0.6, 'drawers'), (0.9, 'pair')], toe_mat=dark); L.box('top', 2.43, -0.65, 0.90, 7.72, 0, 0.93, steel, 0.004); L.block(2.45, -0.62, 7.7, 0, 0.93)
    for n, a, b, h, s in (('w_jar_b', 2.75, -0.28, 0, 1.4), ('syrup_bottles', 3.05, -0.22, 180, 1.0), ('coffee_brewer', 3.55, -0.30, 180, 1.0), ('toaster_oven', 4.35, -0.30, 180, 1.0), ('blender', 4.95, -0.28, 180, 0.95), ('blender', 5.22, -0.28, 180, 0.95), ('w_paper_cups', 5.6, -0.25, 0, 1.0), ('coffee_brewer', 6.05, -0.30, 180, 1.0), ('containers', 6.6, -0.26, 180, 0.9), ('stack_cups', 7.15, -0.28, 180, 1.0)): L.put(W_.name(K, n[2:]) if n[:2] == 'w_' else n, a, b, 0.932, h, s, solid=False)
    P.board(L, 'board', 4.51, 2.52, 1.40, 1.02, black, b=0.0, frame=0.03, deep=0.035, rough=0.5); L.box('lamp', 3.95, -0.16, 3.075, 5.05, -0.12, 3.10, black, 0.003) if False else None
    star = P.own(K, 'l_star', lambda A: tin_star(A)); [L.put(star, a, 0, z, 180, s, solid=False) for a, z, s in ((4.95 - 2.23 + 1.5 + 1.55 - 1.0 - 1.22, 2.50, 1.0),)] if False else None
    for a, z, s in ((6.10, 2.50, 0.85), (8.35, 2.42, 0.8)): L.put(star, a, 0, z, 180, s, solid=False); L.pipe('cord', [(a, -0.006, z + 0.17 * s), (a, -0.006, 3.05)], 0.0015, white, 4, 1)
    pt, pw = P.own(K, 'l_pot_clay', lambda A: (A.turn('pot', [[0.0, 0.0], [0.050, 0.0], [0.066, 0.085], [0.073, 0.086], [0.075, 0.115], [0.066, 0.115], [0.064, 0.09]], 0, 0, 0, terra, 20), A.turn('earth', [[0.0, 0.10], [0.066, 0.10]][::-1], 0, 0, 0, K.paint('#2e231b', 0.95, name='earth'), 14))), P.own(K, 'l_vines', lambda A: pothos(A, 21, 34, 0.066, 0.10, 0.05, 0.044, 7, 0.55)); ps = P.own(K, 'l_bush', lambda A: pothos(A, 25, 30, 0.066, 0.10, 0.03, 0.040))
    for a, k, s in ((3.98 - 0.22, pw, 1.15), (5.55, ps, 1.1), (5.95, pw, 0.95), (6.45, ps, 0.9), (7.5, ps, 0.6), (7.66, ps, 0.55), (7.82, ps, 0.6), (8.0, ps, 0.5)): L.put(pt, a, -0.055, 1.991, rnd.uniform(0, 360), s * 0.85, solid=False); L.put(k, a, -0.055, 1.991, 180 + rnd.uniform(-12, 12), s * 0.85, solid=False)
    # pictures in pale frames near the round window (ours)
    P.board(L, 'art3', 1.02, 2.02, 0.62, 0.90, K.paint('#d9cda9', 0.6, name='frame_pale'), frame=0.03, deep=0.025, passe=0.05)
    # the far wall: a hatch to the kitchen with small lamps round it, a picture of birches (ours), a green box for first aid
    h0, h1 = X(1.45), X(2.44); G = At(K, 0, D1 + 1.15); K.add('kitchen', [(h0 - 0.8, D1 + 0.14, 0.9), (h1 + 0.8, D1 + 0.14, 0.9), (h1 + 0.8, D1 + 1.15, 0.9), (h0 - 0.8, D1 + 1.15, 0.9)], [(0, 1, 2, 3)], steel); G.face('kitchen', h0 - 0.8, 0.9, h1 + 0.8, 2.7, 0, white); At(K, h0 - 0.8, 0, 90).face('kitchen', D1 + 0.14, 0.9, D1 + 1.15, 2.7, 0, white); At(K, h1 + 0.8, 0, 270).face('kitchen', -D1 - 1.15, 0.9, -D1 - 0.14, 2.7, 0, white); K.add('kitchen', [(h0 - 0.8, D1 + 1.15, 2.7), (h1 + 0.8, D1 + 1.15, 2.7), (h1 + 0.8, D1 + 0.14, 2.7), (h0 - 0.8, D1 + 0.14, 2.7)], [(0, 1, 2, 3)], white); K.lamp('panel', (h0 + h1) / 2, D1 + 0.65, 2.66, lm=900, k=3600, w=0.9, d=0.3)
    G.put('shelf_wall_steel', (h0 + h1) / 2, 0, 1.45, 180, 0.95, solid=False); K.put('containers', h0 + 0.25, D1 + 0.75, 0.901, h=178, solid=False); K.put('plate_stack', h1 - 0.2, D1 + 0.6, 0.901, solid=False); P.casing(B, h0, h1, 2.25, black, z0=1.11, sill=True, prof=[[0, 0], [0, 0.012], [0.035, 0.012], [0.035, 0]])
    pts = [(h0 - 0.05, 1.2), (h0 - 0.07, 1.8), (h0 - 0.02, 2.31), (h0 + 0.45, 2.27), (h1 - 0.1, 2.33), (h1 + 0.06, 2.0), (h1 + 0.05, 1.3)]; B.pipe('string', [(x, -0.02, z) for x, z in pts], 0.0018, dark, 4, 4); [B.turn('bulb', [[0.0, -0.012], [0.007, -0.006], [0.006, 0.006], [0.0, 0.01]], x0 + (x1 - x0) * k / 4, -0.026, z0 + (z1 - z0) * k / 4, K.glow('#ffd890', 8), 6) for (x0, z0), (x1, z1) in zip(pts, pts[1:]) for k in range(4)]
    B.box('aid', X(1.02), -0.10, 1.72, X(1.32), 0, 1.98, K.paint('#3aa648', 0.45, name='aid_green'), 0.008); [B.box('cross', X(1.17) - q, -0.104, 1.85 - r_, X(1.17) + q, -0.1, 1.85 + r_, white, 0) for q, r_ in ((0.05, 0.016), (0.016, 0.05))]; P.board(B, 'art1', X(3.70), 1.48, 0.70, 1.02, K.paint('#d8d4c8', 0.7, name='canvas'), frame=0.004, deep=0.035); P.thermostat(B, f, X(2.75), 1.62); P.switch(B, f, X(4.17), 1.62, 1); P.outlet(B, f, X(3.72), 0.42)

def tin_star(A):      # five points beaten out of an old license plate
    K = A.K; m1, m2 = K.paint('#aeb8c0', 0.35, 0.8, name='tin'), K.paint('#8697a8', 0.4, 0.7, name='tin_blue'); q = [((0.17 if i % 2 == 0 else 0.066) * math.sin(TAU * i / 10), (0.17 if i % 2 == 0 else 0.066) * math.cos(TAU * i / 10)) for i in range(10)]
    for i in range(10): a, b = q[i], q[(i + 1) % 10]; A.mesh('star', [(0, -0.045, 0), (a[0], -0.004, a[1]), (b[0], -0.004, b[1])], [(0, 2, 1)], m1 if i % 2 else m2)


# ------------------------------------------------------------------------- the other side
def right(K, C, R, white, black, marble, maroon, oak, orange, steel, f, rnd, glass, dark, **_):
    c0 = X(5.50); D = C.at(0, -0.62); P.cabinet(D, c0 + 0.66, WR, 0, 0.89, 0.62, maroon, f['steel'], [(0.5, 'door'), (0.5, 'door'), (0.5, 'door')], toe_mat=dark, pull='bar'); C.box('top', c0 - 0.03, -0.65, 0.89, WR, 0, 0.93, marble, 0.004); C.block(c0, -0.62, WR, 0, 0.93)
    for q in ((c0, 0, c0 + 0.02), (c0 + 0.64, 0, c0 + 0.66)): C.box('side', q[0], -0.62, 0, q[2], 0, 0.89, maroon, 0.002, 2)      # the open part at its end: a tub and a basket
    for z in (0.08, 0.46): C.box('shelf', c0 + 0.02, -0.60, z, c0 + 0.64, 0, z + 0.02, maroon, 0.002, 0)
    C.box('rear', c0, -0.01, 0, c0 + 0.66, 0, 0.89, dark, 0); C.put('bus_tub', c0 + 0.33, -0.32, 0.482, 180, 1.0, solid=False, tint='#1c1c1e'); C.put('basket_wicker', c0 + 0.33, -0.32, 0.102, 180, 1.3, solid=False)
    for n, a, h, s in (('carafe', 5.72, 0, 1.3), ('w_jar_b', 5.62, 0, 1.4), ('napkin_holder', 6.00, 175, 1.1), ('napkin_dispenser', 6.32, 180, 1.0), ('sugar_caddy', 6.50, 0, 1.2), ('straws', 6.62, 0, 1.0), ('stack_lids', 6.84, 0, 1.1), ('stack_lids', 7.06, 90, 1.0)): C.put(W_.name(K, n[2:]) if n[:2] == 'w_' else n, X(a), -0.30 + rnd.uniform(-0.03, 0.03), 0.931, h, s, solid=False)
    air = P.own(K, 'l_airpot', lambda A: (A.turn('pot', [[0.0, 0.0], [0.060, 0.0], [0.064, 0.006], [0.064, 0.24], [0.052, 0.28], [0.0, 0.29]], 0, 0, 0, black, 18), A.pipe('spout', [(0, -0.05, 0.27), (0, -0.085, 0.275), (0, -0.09, 0.25)], 0.008, black, 6, 2))); [C.put(air, X(7.22 + i * 0.145), -0.34 + 0.05 * (i % 2), 0.931, 180, 0.95, solid=False) for i in range(4)]; C.box('box', X(7.42), -0.60, 0.931, X(7.62), -0.46, 1.03, orange, 0.004)
    # shelves of white steel with what one can take home
    for z, a0, a1 in ((2.25, 5.90, 7.24), (1.82, 5.90, 7.24), (1.41, 6.22, 7.72)): C.box('shelf', X(a0), -0.22, z - 0.018, X(a1), 0, z, white, 0.002)
    for a in (6.02, 6.60, 7.15): C.box('rail', X(a) - 0.012, -0.012, 1.05, X(a) + 0.012, 0, 2.32, white, 0.001); [C.box('arm', X(a) - 0.008, -0.20, z - 0.045, X(a) + 0.008, -0.01, z - 0.018, white, 0.001) for z in (2.25, 1.82, 1.41)]
    mugk = P.own(K, 'l_mug_black', lambda A: (A.turn('mug', [[0.0, 0.0], [0.040, 0.0], [0.042, 0.004], [0.042, 0.095], [0.039, 0.095], [0.038, 0.008]], 0, 0, 0, black, 16), A.pipe('ear', [(0.041, 0, 0.078), (0.068, 0, 0.076), (0.070, 0, 0.03), (0.041, 0, 0.022)], 0.005, black, 6, 3), A.turn('dot', [[0.0, 0.0425], [0.022, 0.0425]][::-1], 0, 0, 0.05, orange, 12, 1) if False else None)); mugw = W_.name(K, 'mug')
    [C.put(mugk, X(6.98 + (i % 4) * 0.095), -0.11, 1.821 + (i // 4) * 0.097, 180 + rnd.uniform(-30, 30), solid=False) for i in range(8)]; tum = [P.own(K, 'l_tumbler%d' % i, lambda A, c=c: A.turn('cup', [[0.0, 0.0], [0.030, 0.0], [0.038, 0.13], [0.040, 0.135], [0.036, 0.145], [0.0, 0.148]], 0, 0, 0, K.paint(c, 0.35, coat=0.2, name='tumbler'), 16)) for i, c in enumerate(('#26272b', '#e9e7e2', '#d98c92', '#d8b36a', '#c9a24f'))]; [C.put(t, X(5.98 + i * 0.165), -0.11, 1.821, solid=False) for i, t in enumerate(tum)]
    [C.box('card', X(a) - w / 2, -0.10, 2.251, X(a) + w / 2, -0.092, 2.251 + h, K.paint(c, 0.6, name='card'), 0.001) for a, w, h, c in ((6.02, 0.15, 0.17, '#e8dfd2'), (6.21, 0.17, 0.10, '#d9b9a4'), (6.42, 0.15, 0.17, '#bfd0a8'), (6.62, 0.16, 0.09, '#e5c8bd'))]; C.put(mugw, X(6.98), -0.11, 2.251, 200, 1.5, solid=False)
    [C.put(mugw, X(6.72 + i * 0.13), -0.11, 1.411, 200, 1.35, solid=False) for i in range(2)]; C.put(mugk, X(7.0), -0.11, 1.411, 160, 1.2, solid=False); C.box('bags', X(7.10), -0.18, 1.411, X(7.42), -0.04, 1.49, black, 0.008); C.put('vase_small', X(6.42), -0.11, 1.411, 0, 0.8, solid=False); C.prism('tote', 0, [(-0.18, 1.411), (-0.04, 1.411), (-0.06, 1.60), (-0.14, 1.62)], X(7.44), X(7.72), K.paint('#e9e3d2', 0.85, name='canvas'), 0.012)
    P.speaker(R, f, -D2 + 0.35, 3.25, 'white'); P.outlet(R, f, -5.9)

def ladder_chair(A, black, seat):      # a black steel chair with four curved bars in its back and a padded seat
    for s in (-1, 1): A.pipe('leg', [(s * 0.205, 0.235, 0.0), (s * 0.20, 0.205, 0.44), (s * 0.195, 0.255, 0.86)], 0.0135, black, 8, 3); A.pipe('leg', [(s * 0.20, -0.21, 0.0), (s * 0.19, -0.19, 0.43)], 0.0135, black, 8, 1); A.pipe('rail', [(s * 0.198, -0.20, 0.20), (s * 0.202, 0.22, 0.20)], 0.009, black, 6, 1)
    A.pipe('rail', [(-0.198, -0.20, 0.26), (0.198, -0.20, 0.26)], 0.009, black, 6, 1); A.box('frame', -0.195, -0.20, 0.415, 0.195, 0.205, 0.44, black, 0.006); P.pillow(A, 'seat', -0.205, -0.21, 0.44, 0.205, 0.20, 0.485, seat, 0.020, (0, 0, 0.010), (6, 5, 1))
    for i in range(4):
        z = 0.555 + i * 0.090; V, F = [], []; n = 6
        for j in range(n + 1): u = 2 * j / n - 1; y = 0.205 + (z - 0.44) * 0.12 + 0.030 * (1 - u * u); V += [(u * 0.192, y - 0.004, z - 0.027), (u * 0.192, y - 0.004, z + 0.027), (u * 0.192, y + 0.004, z + 0.027), (u * 0.192, y + 0.004, z - 0.027)]
        F = [(4 * j + k, 4 * j + 4 + k, 4 * j + 4 + (k + 1) % 4, 4 * j + (k + 1) % 4)[::-1] for j in range(n) for k in range(4)]; A.mesh('bar', V, F, black, smooth=True, sharp=50)

def seats(K, black, white, oak, rnd, f, marble, A, dark, **_):
    vinyl = K.mat('vinyl', tint='#1b1b1d'); chair = P.own(K, 'chair_ladder', lambda B: ladder_chair(B, K.paint('#1c1c1e', 0.42, 0.3, name='steel_dark'), vinyl), solid=[[-0.23, -0.23, 0.23, 0.28, 0.9]], seat=dict(x=0, y=0, z=0.485, h=180)); block = K.mat('butcher_block', tint='#dba368')
    leg = P.own(K, 'l_leg', lambda B: (B.turn('leg', [[0.0, 0.0], [0.040, 0.0], [0.046, 0.02], [0.040, 0.06], [0.030, 0.09], [0.044, 0.12], [0.058, 0.20], [0.060, 0.30], [0.050, 0.42], [0.036, 0.48], [0.048, 0.50], [0.048, 0.52], [0.036, 0.54]], 0, 0, 0, K.paint('#d9d6c9', 0.6, name='leg_white'), 18, smooth=45), B.box('post', -0.05, -0.05, 0.54, 0.05, 0.05, 0.69, K.paint('#d9d6c9', 0.6, name='leg_white'), 0.004)))
    x0, x1, y0, y1 = X(6.18), WR - 0.04, 4.36, 5.44; Z = At(K); Z.box('block', x0, y0, 0.69, x1, y1, 0.765, block, 0.008, 0); [K.put(leg, x, y, solid=False) for x in (x0 + 0.13, x1 - 0.13) for y in (y0 + 0.13, y1 - 0.13)]; Z.block(x0, y0, x1, y1, 0.765); K.mark('table', (x0 + x1) / 2, (y0 + y1) / 2, 0.765, 0, id='block', w=round(x1 - x0, 2), d=round(y1 - y0, 2))
    for i, x in enumerate((x0 + 0.42, x0 + 1.12)):
        for s in (-1, 1): y = (y0 - 0.20) if s < 0 else (y1 + 0.20); P.seat(K, chair, x, y, 0 if s < 0 else 180, 'block', [x, (y0 + 0.20) if s < 0 else (y1 - 0.20)], [x - 0.08, y + s * 0.62] if i == 0 else [x + 0.02, y + s * 0.62], loose=(0.03, 6), guest='laptop' if (i, s) == (1, -1) else None)
    K.put('napkin_holder', x0 + 0.76, 4.92, 0.766, h=88, solid=False); K.put('vase_small', x0 + 0.95, 4.80, 0.766, solid=False); W_.put(K, 'laptop', x0 + 1.12, y0 + 0.27, 0.766, 0); K.put(K.kept['l_cup'], x0 + 0.35, y1 - 0.30, 0.766, h=40, solid=False); Z.box('mat', x0 + 0.42, y0 + 0.62, 0.7655, x0 + 0.98, y0 + 0.98, 0.770, K.paint('#8f8a7c', 0.9, name='mat_gray'), 0.001) if False else None
    # a board of the same wood along the window, stools before it
    b0, b1, z = X(0.42), X(5.55), 0.93; Z.box('ledge', b0, 0.02, z - 0.05, b1, 0.40, z, K.mat('wood_oak', tint='#d6a563'), 0.006, 0); [Z.box('arm', x - 0.012, 0.0, 0.62, x + 0.012, 0.34, z - 0.05, black, 0.002) for x in (b0 + 0.3, b0 + 1.5, b0 + 2.7, b0 + 3.9, b1 - 0.2)]; Z.block(b0, 0, b1, 0.38, z)
    for i, a in enumerate((1.05, 2.15, 3.35, 4.65)): x = X(a); t = 'w%d' % (i + 1); K.mark('table', x, 0.22, z, 0, id=t, w=0.6, d=0.36); P.seat(K, 'stool_wire', x, 0.78, 180, t, [x, 0.22], [x, 1.26], 'stool', 0.77, (0.03, 12), guest={1: 'cup'}.get(i))
    K.put(K.kept['l_cup'], X(2.15), 0.24, z + 0.001, h=200, solid=False); W_.put(K, 'newspaper', X(2.62), 0.21, z + 0.001, 176); K.put('sugar_caddy', X(3.9), 0.12, z, h=180, solid=False); K.put('plant_small_a', X(5.2), 0.16, z, solid=False)
    # a small table for two at the right wall, between the door and the block
    x, y = WR - 0.34, 2.98; K.put('table_two', x, y, h=90); K.mark('table', x, y, 0.74, 0, id='two', w=0.7, d=0.6); [P.seat(K, chair, x, y + s * 0.62, 180 if s > 0 else 0, 'two', [x, y + s * 0.18], [x - 0.60, y + s * 0.60], loose=(0.02, 5)) for s in (-1, 1)]
    Z.box('runner', X(3.86), 3.22, 0, X(4.74), 6.42, 0.009, K.mat('carpet', tint='#39424f'), 0.003)


# ------------------------------------------------------------------------- overhead, and the way to the back
def lamps(K, white, black, silver, f, L, cream, dark, **_):
    metal, nickel = K.paint('#5b4a35', 0.4, 0.8, name='bronze_cord'), K.paint('#a9a69f', 0.3, 1.0, name='nickel'); b, s = P.own(K, 'l_bell', lambda A: bell(A, white, metal)), P.own(K, 'l_school', lambda A: school(A, nickel))
    for x, y in ((2.07, 2.39), (2.78, 3.51), (2.82, 4.94), (2.82, 6.33), (2.84, 7.66)): h = LOW if y < STEP else H; K.put(b, X(x), y, h, solid=False); K.lamp('bulb', X(x), y, h - 1.22, lm=420, k=2700, r=0.07)
    for x, y in ((6.50, 3.75), (6.52, 5.43), (6.49, 7.27), (1.9, 1.15), (3.85, 1.15), (5.75, 1.15)): h = LOW if y < STEP else H; K.put(s, X(x), y, h, solid=False); K.lamp('bulb', X(x), y, h - 1.10, lm=780, k=2750, r=0.15)
    # a thin rail with small white heads over the menu
    z = H - 0.05; At(K).pipe('rail', [(WL + 0.42, STEP + 0.1, z), (WL + 0.42, D1 - 0.2, z)], 0.006, white, 6, 1)
    for i, y in enumerate((3.75, 4.35, 5.0, 6.2, 7.2, 8.2)): A = At(K, WL + 0.42, y, 90, z); A.pipe('arm', [(0, 0, 0), (0, 0.02, -0.07), (0, 0.06, -0.15)], 0.005, white, 6, 3); A.turn('head', [[0.0, 0.03], [0.018, 0.028], [0.030, -0.02], [0.030, -0.035], [0.024, -0.03]], 0, 0.075, -0.18, white, 12); A.turn('bulb', [[0.0, -0.032], [0.023, -0.030]][::-1], 0, 0.075, -0.18, K.glow('#ffe9c6', 10), 10); K.lamp('spot', WL + 0.36, y, z - 0.22, lm=620, k=2950, deg=70, soft=0.6, r=0.03, aim=(WL + 0.05, y + 0.1, 2.3))
    # the duct of silver spiral pipe with its boxes, its near end shut with a black lid
    x, z, r = X(4.93), 3.10, 0.175; A = At(K); n = 22; V, F = [], []; L_ = 7.0; k = 0
    turns = [3.62 + i * 0.05 for i in range(int(L_ / 0.05))]
    for i, y in enumerate(turns): q = r + (0.004 if i % 2 else 0.0); V += [(x + q * math.cos(TAU * j / n), y, z + q * math.sin(TAU * j / n)) for j in range(n)]
    F = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j)[::-1] for i in range(len(turns) - 1) for j in range(n)]; A.mesh('duct', V, F, silver, smooth=True, sharp=60)
    At(K, x, 3.62, 180, z).turn('lid', [[0.0, 0.035], [r + 0.01, 0.035], [r + 0.012, 0.0], [r + 0.012, -0.10]], 0, 0, 0, K.paint('#1a1a1c', 0.4, 0.4, name='lid'), 24, 1)
    for y in (3.98, 7.35):
        for d in (-1, 1): B = At(K, x, y, 180, z); B.prism('box', 1, [(d * 0.10, 0.05), (d * 0.30, -0.10), (d * 0.22, -0.26), (d * 0.0, -0.13)], -0.15, 0.15, silver, 0.004); q = [(d * 0.302, -0.102), (d * 0.222, -0.262)]; B.quad('grille', [(q[0][0], -0.12, q[0][1]), (q[1][0], -0.12, q[1][1]), (q[1][0], 0.12, q[1][1]), (q[0][0], 0.12, q[0][1])][::-d], dark)
    [A.pipe('strap', [(x + d * r, y, z), (x + d * r, y, H if y < D1 else 3.2)], 0.0025, silver, 4, 1) for y in (4.6, 6.2, 8.6) for d in (-1, 1)]
    [P.sprinkler(K, f, a, y, h) for a, y, h in ((X(1.4), 1.6, LOW), (X(5.4), 2.4, LOW), (X(4.2), 5.0, H), (X(7.2), 6.4, H))]; P.smoke(K, f, X(5.3), 6.9, H); P.camera(K, f, X(7.3), 0.5, LOW)

def passage(K, dark, f, black, white, blue, **_):      # a dark passage with a brown curtain at its end, two small lamps with shades
    cl = K.mat('velvet', tint='#4a2a22') if False else K.mat('linen', tint='#4b2c25', rough=1.2); P.curtain(At(K, 0, DH - 0.12), HA + 0.03, HB - 0.03, 0.02, 2.36, cl, 13, 0.055, rod=black); A = At(K, HA, 0, 90)
    for y in (9.62, 10.45): A.put('sconce_shade', y, 0, 1.78, 180, 0.9, solid=False); K.lamp('bulb', HA + 0.15, y, 1.92, lm=160, k=2500, r=0.04)
    A.put('coat_hooks', 10.0, 0, 1.45, 180, 0.8, solid=False); P.exit_sign(At(K, 0, DH), f, (HA + HB) / 2, 2.72)


def ways(K):
    W = lambda *p, **k: K.mark('way', 0, 0, pts=[[round(float(a), 2), round(float(b), 2)] for a, b in p], **k); d = ((DOOR[0] + DOOR[1]) / 2, 0.45); a, b, c, e, g = (2.30, 1.55), (1.05, 2.55), (0.92, 4.10), (0.80, 5.70), (0.80, 7.10)
    W(d, a, b, c, e, g, (0.62, 8.3), (0.80, 9.6), (0.80, 10.6)); W(a, (0.6, 1.30), (-0.9, 1.26), (-2.1, 1.26), (-3.1, 1.26)); W(e, (1.40, 6.15), (2.4, 6.25), (3.1, 6.3)); W(b, (2.55, 2.6)); W(c, (1.45, 3.75), (2.3, 3.55))
    W((0.62, 8.3), (-1.2, 8.35), (-2.05, 7.4), (-2.0, 5.6), (-1.95, 4.2), (-2.05, 3.3), staff=1)
