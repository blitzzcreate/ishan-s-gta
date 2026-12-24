# beauty_things.py [name ...]: what stands on the shelves of stores for beauty and bath: bottles, jars, tubes, cartons, flacons, lipsticks, trays of testers, soaps, candles. Without a name: all of them.
# Most are not one thing but a facing: the same product a few times side by side, as wide as a piece of shelf, the way a store sets it out. The middle of the front row stands at 0, 0, the front looks toward -y.
# A store may have hundreds of them, so they have few points: no undersides, and the row behind only as much as one sees over the first.
# What is in the slot 'tint' takes the color of the copy. cap, label, ink and trim (bright metal) may be told by the look of a store: black caps in one, white ones in the next.
import sys, math
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path[:0] = [str(HERE), str(HERE.parent)]
import plib, parts as Q
from mathutils import Matrix
TAU = math.tau; T = {}
SKIN = ['#f1d9c3', '#e6c3a3', '#d6a981', '#bd875c', '#936141', '#5f3c28']; LIPS = ['#8f1d2c', '#b8323f', '#c9566a', '#d98a8c', '#a3443c', '#6b1f33', '#d2445c', '#b5705f']


def thing(what, **k):      # puts the function into the list under its own name; k goes to save
    def f(b): T[b.__name__] = (what, b, k); return b
    return f


class Shelf(Q.At):      # a place with the stuffs these things are made of
    def __init__(A, p):
        super().__init__(p); A.body = p.paint('#ffffff', 0.30, slot='tint', coat=0.35); A.card = p.paint('#ffffff', 0.55, slot='tint'); A.cap = p.paint('#f3f1ec', 0.35, slot='cap'); A.label = p.paint('#f4f1ea', 0.5, slot='label'); A.ink = p.paint('#2b2b2e', 0.6, slot='ink'); A.trim = p.paint('#c9a767', 0.24, 1.0, slot='trim'); A.clear = p.paint('#dbe2e6', 0.06, coat=1.0, name='clear'); A.black = p.paint('#17171a', 0.25, coat=0.4); A.white = p.paint('#f3f2ee', 0.35)

    def rev(A, prof, x, y, z, mat, n=10, top=True, turn=0.0, name='rev'):      # turned, without an underside
        V = [(x + r * math.cos(TAU * (i + turn) / n), y + r * math.sin(TAU * (i + turn) / n), z + h) for r, h in prof for i in range(n)]; m = len(prof)
        F = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(m - 1) for i in range(n)] + ([tuple((m - 1) * n + i for i in range(n))] if top and prof[-1][0] > 1e-4 else []); return A.mesh(name, V, F, mat, smooth=True, sharp=44)

    def band(A, r, x, y, z0, z1, mat, deg=150, k=3, out=0.0006):      # a label round the front of something round
        a = [math.radians(-90 + deg * (i / k - 0.5)) for i in range(k + 1)]; V = [(x + (r + out) * math.cos(t), y + (r + out) * math.sin(t), z) for z in (z0, z1) for t in a]; return A.mesh('band', V, [(i, i + 1, k + 2 + i, k + 1 + i) for i in range(k)], mat, smooth=True, sharp=80)

    def carton(A, x, y, w, d, h, z, mat, seen='flrbt'):      # seen: which of its sides one can see: front, left, right, back, top
        a, b = w / 2, d / 2; V = [(x + sx * a, y + sy * b, z + q * h) for q in (0, 1) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; F = dict(f=(0, 1, 5, 4), r=(1, 2, 6, 5), b=(2, 3, 7, 6), l=(3, 0, 4, 7), t=(4, 5, 6, 7)); return A.mesh('carton', V, [F[q] for q in seen], mat)

    def sheet(A, x, y, w, z0, z1, mat): return A.face('print', x - w / 2, z0, x + w / 2, z1, y, mat)

    def words(A, r, x, y, z0, z1, wide=70):      # two lines of writing on a round label: a name and something small under it (flat pieces that just clear the round of it)
        h = z1 - z0
        for u0, u1, k in ((0.56, 0.72, 1.0), (0.32, 0.38, 0.72)): d = math.radians(wide * k / 2); A.sheet(x, y - r - 0.0014, 2 * r * math.sin(d) * 0.9, z0 + h * u0, z0 + h * u1, A.ink)


def bottle(A, x, y, r, h, front=True, neck=0.42, label=(0.18, 0.66)):      # straight sides, round shoulders. Of one in the row behind only the shoulders
    q = r * neck
    if not front: A.rev([[r, h * 0.62], [r, h - r * 0.62], [q, h]], x, y, 0, A.body, 5, top=False); return
    A.rev([[r, 0], [r, h - r * 0.62], [r * 0.78, h - r * 0.22], [q, h]], x, y, 0, A.body, 8, top=False)
    if label: A.band(r, x, y, h * label[0], h * label[1], A.label); A.words(r, x, y, h * label[0], h * label[1])


def pump(A, x, y, z, r=0.013, mat=None, front=True):      # the head of a pump, its spout toward whoever stands before it
    m = mat or A.cap; front and A.rev([[r, 0], [r, 0.018]], x, y, z, m, 6); A.rev([[0.0046, 0.017 if front else 0], [0.0046, 0.041]], x, y, z, m, 4 if front else 3, top=False)
    w = r * 0.80; P = [(-w * 0.42, -0.036), (w * 0.42, -0.036), (w, w), (-w, w)]; V = [(x + a, y + b, z + (0.038 if b > 0 else 0.0415)) for a, b in P] + [(x + a, y + b, z + (0.0535 if b > 0 else 0.0500)) for a, b in P]; A.mesh('pump', V, [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)], m)


def cap(A, x, y, z, r, h, mat, front=True): return A.rev([[r, 0], [r * 0.985, h]], x, y, z, mat, 8 if front else 5)


@thing('three pump bottles, two deep: body wash, lotion, shampoo 0.24')
def bt_pump(A):
    for i in (-1, 0, 1): x = i * 0.080; bottle(A, x, 0, 0.032, 0.150); pump(A, x, 0, 0.150); bottle(A, x, 0.078, 0.032, 0.150, False); pump(A, x, 0.078, 0.150, front=False)


@thing('four pharmacy bottles with screw caps, two deep 0.28')
def bt_flask(A):
    for i in range(4):
        x = (i - 1.5) * 0.070; bottle(A, x, 0, 0.0305, 0.128, neck=0.40, label=(0.10, 0.64)); cap(A, x, 0, 0.126, 0.0145, 0.028, A.cap); A.band(0.0305, x, 0, 0.128 * 0.10, 0.128 * 0.24, A.ink, out=0.0011); bottle(A, x, 0.070, 0.0305, 0.128, False, 0.40); cap(A, x, 0.070, 0.126, 0.0145, 0.028, A.cap, False)


@thing('four slim bottles, two deep: toner, cleanser 0.22')
def bt_slim(A):
    for i in range(4): x = (i - 1.5) * 0.054; A.rev([[0.0215, 0], [0.0215, 0.112], [0.0175, 0.117]], x, 0, 0, A.body, 8, top=False); cap(A, x, 0, 0.115, 0.0165, 0.038, A.cap); A.band(0.0215, x, 0, 0.022, 0.098, A.label, 140); A.words(0.0215, x, 0, 0.022, 0.098, 80); A.rev([[0.0215, 0.070], [0.0215, 0.112], [0.0165, 0.117]], x, 0.054, 0, A.body, 5, top=False); cap(A, x, 0.054, 0.115, 0.0165, 0.038, A.cap, False)


@thing('five small bottles with droppers, their cartons behind them: serum 0.24')
def bt_drop(A):
    A.carton(0, 0.045, 0.232, 0.036, 0.108, 0, A.card); [A.sheet((i - 1.5) * 0.047, 0.0265, 0.0014, 0.0, 0.108, A.black) for i in range(4)]      # (the cartons stand close together: one box, dark lines between them)
    for i in range(5):
        x = (i - 2) * 0.047; A.rev([[0.0165, 0], [0.0165, 0.048], [0.0075, 0.059]], x, 0, 0, A.body, 7, top=False); A.rev([[0.0090, 0], [0.0090, 0.015], [0.0056, 0.018], [0.0058, 0.034], [0.0030, 0.041]], x, 0, 0.058, A.cap, 6); A.band(0.0165, x, 0, 0.008, 0.043, A.label, 130, 2); A.words(0.0165, x, 0, 0.006, 0.046, 66)
        A.sheet(x, 0.0264, 0.026, 0.050, 0.098, A.label)


@thing('four mist bottles under clear caps, two deep 0.22')
def bt_mist(A):
    for i in range(4): x = (i - 1.5) * 0.054; A.rev([[0.0210, 0], [0.0210, 0.104], [0.0172, 0.110]], x, 0, 0, A.body, 8, top=False); cap(A, x, 0, 0.108, 0.0172, 0.046, A.clear); A.words(0.0210, x, 0, 0.014, 0.096, 88); A.rev([[0.0210, 0.060], [0.0210, 0.104], [0.0172, 0.110]], x, 0.054, 0, A.body, 5, top=False); cap(A, x, 0.054, 0.108, 0.0172, 0.046, A.clear, False)


@thing('jars of cream with lids, two high, their cartons behind them 0.24')
def jar_low(A):
    for i in range(3):
        x = (i - 1) * 0.080
        for z in (0, 0.052)[: 2 if i != 2 else 1]: A.rev([[0.0335, 0], [0.0345, 0.030]], x, 0, z, A.body, 9, top=False); cap(A, x, 0, z + 0.029, 0.0355, 0.021, A.cap); A.band(0.0345, x, 0, z + 0.006, z + 0.025, A.label, 110); A.sheet(x, -0.0362, 0.026, z + 0.013, z + 0.018, A.ink)
        A.carton(x, 0.082, 0.074, 0.074, 0.062, 0, A.card, 'flrb'); A.carton(x, 0.082, 0.074, 0.074, 0.062, 0.0625, A.card); A.sheet(x, 0.0444, 0.040, 0.082, 0.106, A.label)


@thing('five tubes standing on their caps: hand cream, sunscreen 0.25')
def tube_up(A):
    for i in range(5):
        x = (i - 2) * 0.050
        for y in (0, 0.045):
            f = y == 0; n = 6 if f else 4; f and A.rev([[0.0155, 0], [0.0155, 0.021]], x, y, 0, A.cap, 6, top=False)
            V = [(x + w * math.cos(TAU * k / n), y + d * math.sin(TAU * k / n), z) for w, d, z in ((0.0185, 0.0170, 0.020), (0.0215, 0.0020, 0.142)) for k in range(n)]; A.mesh('tube', V, [(k, (k + 1) % n, n + (k + 1) % n, n + k) for k in range(n)], A.body, smooth=True, sharp=70)
        A.quad('label', [(x - 0.0090, -0.0148, 0.036), (x + 0.0090, -0.0148, 0.036), (x + 0.0100, -0.0077, 0.104), (x - 0.0100, -0.0077, 0.104)], A.label); A.quad('ink', [(x - 0.0066, -0.0121, 0.070), (x + 0.0066, -0.0121, 0.070), (x + 0.0068, -0.0111, 0.080), (x - 0.0068, -0.0111, 0.080)], A.ink)


@thing('five upright cartons, two deep 0.25')
def box_up(A):
    for i in range(5):
        x = (i - 2) * 0.050; A.carton(x, 0.010, 0.0455, 0.0455, 0.138, 0, A.card, 'flrt'); A.sheet(x, -0.0134, 0.030, 0.080, 0.112, A.label); A.sheet(x, -0.0134, 0.024, 0.060, 0.065, A.label); A.sheet(x, -0.0139, 0.018, 0.094, 0.100, A.ink); i or A.carton(0, 0.060, 0.2455, 0.0455, 0.138, 0, A.card, 'blrt')


@thing('small wide cartons, stacked 0.26')
def box_low(A):
    for i in range(2):
        x = (i - 0.5) * 0.130
        for j in range(3 - i): z = j * 0.0565; A.carton(x, 0.030, 0.120, 0.090, 0.056, z, A.card, 'flrb' + 't' * (j == 2 - i)); A.sheet(x, -0.0156, 0.070, z + 0.018, z + 0.040, A.label); A.sheet(x, -0.0161, 0.044, z + 0.027, z + 0.032, A.ink)


@thing('three square flacons of perfume, their cartons behind them 0.24')
def flacon_a(A):
    for i in range(3):
        x = (i - 1) * 0.080; A.box('flacon', x - 0.029, -0.013, 0, x + 0.029, 0.013, 0.076, A.body, 0.004, caps=(0, 1)); A.box('neck', x - 0.008, -0.008, 0.076, x + 0.008, 0.008, 0.082, A.trim, 0, caps=(0, 0)); A.box('cap', x - 0.014, -0.012, 0.081, x + 0.014, 0.012, 0.108, A.cap, 0, caps=(0, 1)); A.sheet(x, -0.0136, 0.034, 0.026, 0.048, A.label); A.sheet(x, -0.0141, 0.022, 0.034, 0.039, A.ink)
        A.carton(x, 0.055, 0.066, 0.040, 0.118, 0, A.card); A.sheet(x, 0.0344, 0.030, 0.080, 0.100, A.label)


@thing('three round flacons of perfume 0.27')
def flacon_b(A):
    for i in range(3):
        x = (i - 1) * 0.090; n = 10; V = [(x + r * math.cos(TAU * k / n), y, 0.040 + r * math.sin(TAU * k / n)) for r, y in ((0.031, -0.015), (0.039, -0.007), (0.039, 0.007)) for k in range(n)]
        A.mesh('flacon', V, [(j * n + (k + 1) % n, j * n + k, (j + 1) * n + k, (j + 1) * n + (k + 1) % n) for j in range(2) for k in range(n)] + [tuple(range(n)), tuple(reversed(range(2 * n, 3 * n)))], A.body, smooth=True, sharp=46); A.rev([[0.009, 0], [0.009, 0.008]], x, 0, 0.076, A.trim, 6, top=False); A.rev([[0.0125, 0], [0.0140, 0.026]], x, 0, 0.083, A.cap, 7); A.sheet(x, -0.0156, 0.030, 0.030, 0.050, A.label); A.sheet(x, -0.0161, 0.020, 0.038, 0.042, A.ink)


@thing('four tall flacons 0.24')
def flacon_c(A):
    for i in range(4): x = (i - 1.5) * 0.060; A.rev([[0.0175, 0], [0.0175, 0.092], [0.0140, 0.098]], x, 0, 0, A.body, 8); A.rev([[0.0080, 0], [0.0080, 0.006]], x, 0, 0.097, A.trim, 6, top=False); cap(A, x, 0, 0.102, 0.0140, 0.032, A.cap); A.band(0.0175, x, 0, 0.030, 0.066, A.label, 110); A.sheet(x, -0.0192, 0.016, 0.046, 0.051, A.ink)


@thing('lipsticks standing open in a black tray 0.26')
def lip_tray(A):
    M = [A.K.paint(c, 0.32) for c in LIPS]; A.box('tray', -0.130, -0.040, 0, 0.130, 0.055, 0.022, A.black, 0, caps=(0, 1))
    for i in range(7):
        for j in range(2): x, y, z = (i - 3) * 0.036, -0.018 + j * 0.044, 0.020; A.rev([[0.0088, 0], [0.0088, 0.026]], x, y, z, A.cap if j else A.trim, 6); r, n = 0.0058, 6; V = [(x + r * math.cos(TAU * k / n), y + r * math.sin(TAU * k / n), z + (0.024 if t == 0 else 0.052 + 0.007 * math.sin(TAU * k / n))) for t in (0, 1) for k in range(n)]; A.mesh('stick', V, [(k, (k + 1) % n, n + (k + 1) % n, n + k) for k in range(n)] + [tuple(range(n, 2 * n))], M[(i * 3 + j * 5) % 8], smooth=True, sharp=40)


def slope(A, w, d, h0, h1, mat, lip=0.012):      # a tray that leans toward whoever stands before it. -> where something lies on it: f(u from -1 to 1, v from 0 at the front to 1) -> x, y, z
    V = [(-w / 2, -d / 2, 0), (w / 2, -d / 2, 0), (w / 2, d / 2, 0), (-w / 2, d / 2, 0), (-w / 2, -d / 2, h0), (w / 2, -d / 2, h0), (w / 2, d / 2, h1), (-w / 2, d / 2, h1)]; A.mesh('tray', V, [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)], mat); A.box('lip', -w / 2, -d / 2 - 0.004, 0, w / 2, -d / 2, h0 + lip, A.clear, 0.001, caps=(0, 1)); return lambda u, v: (u * w / 2, -d / 2 + v * d, h0 + (h1 - h0) * v + 0.0006)


def chip(A, at, u, v, a, b, mat, lift=0.0, sides=0):      # something flat that lies on the tray: a wide, b deep; sides: round, with so many corners
    x, y, z = at(u, v); q, p = at(0, 1), at(0, 0); l = math.hypot(q[1] - p[1], q[2] - p[2]); c, s = (q[1] - p[1]) / l, (q[2] - p[2]) / l
    P = [(math.cos(TAU * k / sides) * a / 2, math.sin(TAU * k / sides) * b / 2) for k in range(sides)] if sides else [(-a / 2, -b / 2), (a / 2, -b / 2), (a / 2, b / 2), (-a / 2, b / 2)]; A.quad('chip', [(x + e, y + r * c - lift * s, z + r * s + lift * c) for e, r in P], mat)


@thing('tray of testers: foundation in twelve shades, compacts before it 0.60')
def test_face(A):
    at = slope(A, 0.60, 0.26, 0.030, 0.105, A.card); M = [A.K.paint(c, 0.3, coat=0.4) for c in SKIN]; S = [A.K.paint(c, 0.8) for c in SKIN]
    for i in range(12): x, y, z = at((i - 5.5) / 6.1, 0.84); A.carton(x, y, 0.030, 0.022, 0.072, z - 0.004, M[i // 2]); A.box('cap', x - 0.012, y - 0.009, z + 0.068, x + 0.012, y + 0.009, z + 0.094, A.cap, 0, caps=(0, 1))
    for i in range(9): u = (i - 4) / 4.7; chip(A, at, u, 0.46, 0.052, 0.052, A.black, 0.004, 10); chip(A, at, u, 0.46, 0.042, 0.042, S[i * 5 % 6], 0.0055, 10)
    for i in range(14): chip(A, at, (i - 6.5) / 7.2, 0.14, 0.030, 0.034, S[i * 6 // 14], 0.0012)


@thing('tray of testers: lipsticks and open palettes 0.60')
def test_color(A):
    at = slope(A, 0.60, 0.26, 0.030, 0.105, A.card); M = [A.K.paint(c, 0.32) for c in LIPS]; E = [A.K.paint(c, 0.75) for c in ('#5a4038', '#9c7360', '#c9a58c', '#e7d3c0', '#7b4a5a', '#b98a94', '#3b3a44', '#8a7f6a')]
    for i in range(14): x, y, z = at((i - 6.5) / 7.2, 0.86); A.rev([[0.0095, 0], [0.0095, 0.030]], x, y, z - 0.004, A.black, 5); A.rev([[0.0066, 0], [0.0056, 0.026]], x, y, z + 0.024, M[i * 3 % 8], 5)
    for i in range(3):
        u = (i - 1) / 1.55; chip(A, at, u, 0.44, 0.176, 0.090, A.black, 0.006)
        for a in range(6):
            for b in range(3): chip(A, at, u + (a - 2.5) * 0.090, 0.44 + (b - 1) * 0.098, 0.023, 0.022, E[(a + b * 3 + i * 2) % 8], 0.0072)
    for i in range(16): chip(A, at, (i - 7.5) / 8.2, 0.10, 0.026, 0.026, M[(i * 5 + 2) % 8], 0.0015)


@thing('tray of testers: pencils for eyes and lips standing upright by color 0.60')
def test_liner(A):      # only the halves of them that one sees
    at = slope(A, 0.60, 0.26, 0.030, 0.150, A.card); C = [A.K.paint(c, 0.4) for c in ('#1c1c22', '#5a3b2a', '#26407c', '#2f6f5c', '#b98a3c', '#8a3f6a', '#b8323f', '#d98a8c')]; n = 4; row = lambda x, y, z, q: [(x + q * math.cos(math.pi * k / (n - 1) + math.pi), y + q * math.sin(math.pi * k / (n - 1) + math.pi), z) for k in range(n)]
    for j in range(4):
        for i in range(15): x, y, z = at((i - 7 + (j % 2) * 0.5 - 0.25) / 7.9, 0.14 + j * 0.235); l = 0.084 + 0.012 * ((i * 7 + j * 5) % 4) / 3; F = [(k, k + 1, n + k + 1, n + k) for k in range(n - 1)]; A.mesh('pen', row(x, y, z - 0.004, 0.0052) + row(x, y, z + l * 0.62, 0.0052), F, A.black, smooth=True, sharp=70); A.mesh('pen', row(x, y, z + l * 0.62, 0.0054) + row(x, y, z + l, 0.0050), F + [tuple(range(n, 2 * n))], C[(i // 2 + j * 3) % 8], smooth=True, sharp=60)


@thing('tray of testers: bottles of nail lacquer by color 0.60')
def test_lacquer(A):
    at = slope(A, 0.60, 0.26, 0.030, 0.120, A.card); C = [A.K.paint(c, 0.12, coat=0.6) for c in ('#b3122a', '#d9304f', '#ef7f8f', '#f0b7a8', '#e8622d', '#7a1f4b', '#8f7cc0', '#2d6fae', '#2f8f7a', '#c9b48f', '#3a2430', '#f1e6dd')]
    for j in range(3):
        for i in range(10): x, y, z = at((i - 4.75 + (j % 2) * 0.5) / 5.3, 0.17 + j * 0.31); A.rev([[0.0135, 0], [0.0140, 0.024], [0.0062, 0.034]], x, y, z - 0.003, C[(i + j * 4) % 12], 5, top=False); A.rev([[0.0076, 0], [0.0058, 0.040]], x, y, z + 0.030, A.black, 4)


@thing('brushes standing in cups 0.26')
def brush_cups(A):
    H = [A.K.paint(c, 0.9) for c in ('#2a2220', '#6e4a36', '#d9c3b2')]; r = A.K.rnd
    for i in range(3):
        x = (i - 1) * 0.086; A.rev([[0.031, 0], [0.034, 0.088]], x, 0, 0, A.body, 9, top=False); A.rev([[0.0325, 0], [0.0324, 0.0002]], x, 0, 0.078, A.black, 8)
        for k in range(5): a = TAU * k / 5 + i; dx, dy = 0.019 * math.cos(a), 0.019 * math.sin(a); l = 0.10 + 0.035 * r.random(); tx, ty = x + dx * 2.0, dy * 2.0; A.mesh('stem', [(x + dx - 0.003, dy, 0.078), (x + dx + 0.003, dy, 0.078), (tx + 0.003, ty, 0.078 + l), (tx - 0.003, ty, 0.078 + l)], [(0, 1, 2, 3), (3, 2, 1, 0)], A.black if k % 2 else A.trim); A.rev([[0.0045, 0], [0.0095, 0.018], [0.0040, 0.040]], tx, ty, 0.076 + l, H[(k + i) % 3], 5)


def peg(A, x, l): A.mesh('peg', [(x - 0.002, 0, 0.004), (x + 0.002, 0, 0.004), (x + 0.002, -l, 0.006), (x - 0.002, -l, 0.006)], [(0, 1, 2, 3), (3, 2, 1, 0)], A.trim)


@thing('sheet masks in flat sachets, a row of three on pegs 0.36', at='wall')
def mask_hook(A):      # its origin is the board they hang from, at the height of the pegs
    for i in range(3):
        x = (i - 1) * 0.120; peg(A, x, 0.082); [A.carton(x, y, 0.106, 0.010, 0.146, -0.140, A.card, q) for y, q in ((-0.030, 'lrt'), (-0.052, 'lrt'), (-0.074, 'flrt'))]; A.sheet(x, -0.0796, 0.070, -0.050, -0.022, A.label); A.sheet(x, -0.0801, 0.048, -0.040, -0.034, A.ink); A.quad('print', [(x + 0.026 * math.cos(TAU * k / 14), -0.0796, -0.092 + 0.026 * math.sin(TAU * k / 14)) for k in range(14)], A.label)


@thing('hair ties, a row of three on pegs 0.30', at='wall')
def tie_hook(A):
    n, m = 8, 4
    for i in range(3):
        x = (i - 1) * 0.100; peg(A, x, 0.080)
        for y in (-0.028, -0.060): V = [(x + (0.030 + 0.011 * math.cos(TAU * j / m)) * math.cos(TAU * k / n), y + 0.013 * math.sin(TAU * j / m), -0.032 + (0.030 + 0.011 * math.cos(TAU * j / m)) * math.sin(TAU * k / n)) for k in range(n) for j in range(m)]; A.mesh('tie', V, [(k * m + j, k * m + (j + 1) % m, (k + 1) % n * m + (j + 1) % m, (k + 1) % n * m + j) for k in range(n) for j in range(m)], A.card, smooth=True, sharp=180)


@thing('candles with three wicks under lids, two high 0.32')
def candle_big(A):
    for i in range(3):
        x = (i - 1) * 0.107
        for z in ((0, 0.092) if i < 2 else (0,)): A.rev([[0.0500, 0], [0.0500, 0.074]], x, 0, z, A.body, 10, top=False); A.rev([[0.0515, 0], [0.0515, 0.013], [0.0480, 0.0165]], x, 0, z + 0.074, A.trim, 10); A.band(0.0500, x, 0, z + 0.014, z + 0.062, A.label, 118); A.words(0.0500, x, 0, z + 0.010, z + 0.066, 56)


@thing('four hand soaps with foam pumps, two deep 0.29')
def soap_foam(A):
    for i in range(4): x = (i - 1.5) * 0.072; A.rev([[0.0305, 0], [0.0305, 0.108], [0.0230, 0.120]], x, 0, 0, A.body, 8, top=False); pump(A, x, 0, 0.120, 0.016); A.band(0.0305, x, 0, 0.026, 0.092, A.label, 130); A.words(0.0305, x, 0, 0.026, 0.092, 72); A.rev([[0.0305, 0.070], [0.0305, 0.108], [0.0230, 0.120]], x, 0.075, 0, A.body, 5); pump(A, x, 0.075, 0.120, 0.016, front=False)


@thing('black pots with a colored label, two high 0.30')
def pot_black(A):
    for i in range(4):
        x = (i - 1.5) * 0.074
        for z in ((0, 0.057) if i % 3 else (0,)): A.rev([[0.0300, 0], [0.0335, 0.046]], x, 0, z, A.black, 9, top=False); A.rev([[0.0350, 0], [0.0350, 0.010]], x, 0, z + 0.045, A.black, 9); A.band(0.0325, x, 0, z + 0.010, z + 0.038, A.body, 120, 3, 0.0016); A.sheet(x, -0.0352, 0.030, z + 0.021, z + 0.027, A.black)


def ball(A, x, y, z, r, mat, n=7, m=4, squash=0.92): return A.rev([[r * math.sin(math.pi * j / m), r - r * math.cos(math.pi * j / m)] for j in range(1, m)] + [[0.00005, 2 * r * squash]], x, y, z, mat, n, top=False, name='ball')


@thing('wooden crate of bath balls that leans toward the front 0.40')
def bomb_crate(A):
    w = A.K.mat('wood_oak', tint='#a98055', slot='wood'); d, hb, hf, a, t = 0.32, 0.20, 0.09, 0.20, 0.014; b0, b1 = -0.10, d - 0.10; r = A.K.rnd
    A.quad('floor', [(-a, b0, 0.02), (a, b0, 0.02), (a, b1, 0.10), (-a, b1, 0.10)], w); A.box('front', -a, b0 - t, 0, a, b0, hf, w, 0.002, 0); A.box('back', -a, b1, 0, a, b1 + t, hb + 0.02, w, 0.002, 0); [A.prism('side', 0, [(b0 - t, 0), (b1 + t, 0), (b1 + t, hb + 0.02), (b0 - t, hf)], x - t / 2, x + t / 2, w, 0.002, 1) for x in (-a, a)]
    for j in range(4):
        for i in range(5 - j % 2): ball(A, (i - 2 + 0.5 * (j % 2)) * 0.076 + r.uniform(-0.004, 0.004), b0 + 0.042 + j * 0.076, 0.036 + j * 0.020, 0.036, A.card if (i + j) % 4 else A.white)


@thing('a loaf of soap, slices cut from it 0.34')
def soap_loaf(A):
    Z = [(-0.05, 0), (0.05, 0), (0.05, 0.060), (0.034, 0.078), (0.004, 0.084), (-0.030, 0.076), (-0.05, 0.058)]; A.prism('loaf', 0, Z, -0.170, 0.030, A.card, 0.003); [A.prism('slice', 0, Z, x, x + 0.022, A.card, 0.002) for x in (0.046, 0.082, 0.120)]
    for x in (0.0304, 0.0684, 0.1044, 0.1424): A.mesh('swirl', [(x, -0.032, 0.012), (x, 0.030, 0.012), (x, 0.034, 0.030), (x, -0.012, 0.040), (x, 0.028, 0.056), (x, -0.030, 0.062)], [(0, 1, 2, 3), (3, 2, 4, 5)], A.label)


@thing('a round of soap like a cheese, a wedge cut out of its front 0.30')
def soap_round(A):
    R, h, n = 0.145, 0.085, 22; a0, a1 = math.radians(-60), math.radians(258); t = [a0 + (a1 - a0) * k / n for k in range(n + 1)]; m = n + 1; V = [(R * math.cos(q), R * math.sin(q), z) for z in (0, h) for q in t] + [(0, 0, 0), (0, 0, h)]; c0, c1 = 2 * m, 2 * m + 1
    A.mesh('round', V, [(k, k + 1, m + k + 1, m + k) for k in range(n)] + [(m + k, m + k + 1, c1) for k in range(n)] + [(c0, 0, m, c1), (m - 1, c0, c1, 2 * m - 1)], A.card, smooth=True, sharp=40)
    for q, s in ((a0, 1), (a1, -1)):
        nx, ny = math.sin(q) * s * 0.0006, -math.cos(q) * s * 0.0006
        for z0, z1 in ((0.016, 0.030), (0.052, 0.068)): P = [(R * u * math.cos(q) + nx, R * u * math.sin(q) + ny, z) for u, z in ((0.10, z0), (0.90, z0), (0.90, z1), (0.10, z1))]; A.quad('heart', P if s > 0 else P[::-1], A.label)


@thing('price card on a wire foot, black, written by hand 0.13')
def card_wire(A):
    A.rev([[0.026, 0], [0.026, 0.004]], 0, 0.004, 0, A.trim, 10); A.box('wire', -0.0014, 0.0026, 0.004, 0.0014, 0.0054, 0.150, A.trim, 0); A.box('card', -0.055, -0.0010, 0.100, 0.055, 0.0010, 0.225, A.black, 0.0004)
    for x, z, h in ((0.040, 0.194, 0.014), (0.030, 0.174, 0.007), (0.034, 0.160, 0.007), (0.018, 0.116, 0.022)): A.face('ink', -x, z, x, z + h, -0.0016, A.white); A.quad('ink', [(x, 0.0016, z), (-x, 0.0016, z), (-x, 0.0016, z + h), (x, 0.0016, z + h)], A.white)


@thing('a sign that stands on a shelf: a few words 0.20')
def card_stand(A): A.box('card', -0.100, -0.002, 0, 0.100, 0.002, 0.140, A.label, 0.0006, caps=(0, 1)); [A.face('ink', -x, z, x, z + h, -0.0026, A.ink) for x, z, h in ((0.070, 0.098, 0.016), (0.050, 0.074, 0.006), (0.056, 0.060, 0.006), (0.030, 0.026, 0.018))]


@thing('round make-up mirror on a foot 0.26')
def mirror_table(A):
    n = 24; ring = lambda r, y: [(r * math.cos(TAU * k / n), y, 0.300 + r * math.sin(TAU * k / n)) for k in range(n)]; A.rev([[0.070, 0], [0.070, 0.008], [0.012, 0.014], [0.009, 0.176]], 0, 0, 0, A.trim, 16)
    A.mesh('rim', ring(0.110, -0.012) + ring(0.130, -0.012) + ring(0.130, 0.012), [(j * n + (k + 1) % n, j * n + k, (j + 1) * n + k, (j + 1) * n + (k + 1) % n) for j in range(2) for k in range(n)] + [tuple(reversed(range(2 * n, 3 * n)))], A.trim, smooth=True, sharp=50); A.quad('mirror', ring(0.111, -0.0118), A.K.paint('#eef0f0', 0.02, 1.0, name='mirror'))


@thing('a big bunch of white and green hydrangeas in a vase of cut glass 0.55')
def vase_hydrangea(A):
    import random; r = random.Random(5); two = getattr(A.K, 'two', lambda m: m); W, G, L = [A.K.paint('#fbfaf3', 0.8), A.K.paint('#eef0dc', 0.8)], [A.K.paint('#b9d36a', 0.8), A.K.paint('#9cc04c', 0.8)], two(A.K.paint('#3f6b33', 0.5)); core = A.K.paint('#7f9a4c', 0.9); g = A.K.paint('#dfe8e6', 0.06, coat=0.8)
    A.rev([[0.055, 0], [0.075, 0.05], [0.070, 0.16], [0.085, 0.24], [0.080, 0.245]], 0, 0, 0, g, 12, top=False); A.rev([[0.074, 0], [0.074, 0.001]], 0, 0, 0.19, L, 10)
    for i, (x, y, z, s, q) in enumerate(((0, 0, 0.44, 0.092, 0), (0.12, -0.03, 0.38, 0.088, 0), (-0.12, -0.02, 0.39, 0.090, 0), (0.03, -0.12, 0.36, 0.090, 1), (-0.05, 0.12, 0.37, 0.088, 0), (0.16, 0.08, 0.31, 0.078, 1), (-0.17, 0.07, 0.31, 0.080, 1), (-0.13, -0.12, 0.30, 0.080, 0), (0.15, -0.12, 0.29, 0.082, 0), (0.02, 0.03, 0.51, 0.070, 1))):
        A.rev([[s * 0.55, -s * 0.62], [s * 0.86, 0], [s * 0.55, s * 0.62], [0.0, s * 0.86]], x, y, z, core, 7, top=False); n = 30
        for k in range(n):      # small flat flowers all over the ball
            t = 1 - 1.7 * (k + 0.5) / n; c = math.sqrt(max(0, 1 - t * t)); a = k * 2.39996 + i; N = (c * math.cos(a), c * math.sin(a), t); U = (-math.sin(a), math.cos(a), 0); V_ = (N[1] * U[2] - N[2] * U[1], N[2] * U[0] - N[0] * U[2], N[0] * U[1] - N[1] * U[0]); w = s * 0.34; b = r.uniform(0, 1.5); cb, sb = math.cos(b) * w, math.sin(b) * w; o = s * r.uniform(0.94, 1.04)
            A.mesh('petal', [(x + N[0] * o + U[0] * p + V_[0] * e, y + N[1] * o + U[1] * p + V_[1] * e, z + N[2] * o + V_[2] * e) for p, e in ((cb, sb), (-sb, cb), (-cb, -sb), (sb, -cb))], [(0, 1, 2, 3)], (G if q else W)[k % 2])
    for i in range(9): a = i * 0.7 + 0.2; c, s = math.cos(a), math.sin(a); A.mesh('leaf', [(0.08 * c, 0.08 * s, 0.25), (0.17 * c - 0.045 * s, 0.17 * s + 0.045 * c, 0.27), (0.27 * c, 0.27 * s, 0.22), (0.17 * c + 0.045 * s, 0.17 * s - 0.045 * c, 0.27)], [(0, 3, 2, 1)], L)


@thing('dracaena: three canes with tufts of long leaves, as it stands in a pot 0.95')
def plant_dracaena(A):
    import random; r = random.Random(12); two = getattr(A.K, 'two', lambda m: m); G = [two(A.K.paint(c, 0.42)) for c in ('#3c8a35', '#2f7230', '#8dbd45')]; bark = A.K.paint('#8b7a5c', 0.9)
    for x, y, h, n, l in ((0.03, 0.02, 1.06, 34, 0.50), (-0.09, -0.04, 0.68, 30, 0.52), (0.09, -0.07, 0.34, 28, 0.48)):
        A.rev([[0.026, 0], [0.022, h + 0.05]], x, y, 0, bark, 7)
        for i in range(n):
            t, a, L = i / n, i * 2.39996 + r.uniform(-0.15, 0.15), l * r.uniform(0.82, 1.08); up, fall = 1.45 - 1.35 * t, 0.75 + 0.35 * t; c, s = math.cos(a), math.sin(a); z = h + 0.10 - 0.16 * t; V = []
            for u, w in ((0.0, 0.024), (0.30, 0.041), (0.66, 0.036), (1.0, 0.004)): o = L * (0.30 + 0.62 * t) * u ** 0.9 + 0.012; e = L * (up * u - fall * u * u); V += [(x + o * c - w * s, y + o * s + w * c, z + e), (x + o * c + w * s, y + o * s - w * c, z + e)]
            A.mesh('leaf', V, [(2 * k + 1, 2 * k, 2 * k + 2, 2 * k + 3) for k in range(3)], G[2 if i % 5 == 0 else i % 2], smooth=True, sharp=180)


if __name__ == '__main__':
    for name in sys.argv[1:] or T: what, f, k = T[name]; p = plib.P(name); f(Shelf(p)); p.save(what, **{**dict(solid=(), lm=0, look=False), **k})
