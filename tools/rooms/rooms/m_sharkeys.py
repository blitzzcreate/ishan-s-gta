# A salon in the mall that cuts hair for families, after its photograph: walls as green as a lime with an orange stripe, a floor of black and white squares, a black rail of lamps hanging low. Instead of chairs small cars stand there on the pumps of barber chairs, a red one with its pipes outside, a yellow
# one for the mud, a white one with pink, and a plane; before each a black cupboard, a mirror and a screen with a cartoon. By the way in a black counter, behind it shelves with shampoo and small toys, on the right a bench for whoever waits; a whale taller than a man greets one behind the glass.
import math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent)); import larder as L, parts as P, stores as S, beauty as B
from parts import At
s = S.store('sharkeys', cut=True, door=(1.5, 3.4)); s['gate'] = dict(a=[1.5, 0], b=[3.4, 0]); s['P'][1:3] = [(x - 0.40, y) for x, y in s['P'][1:3]]; XL, XR, DEEP, H = s['P'][0][0], s['P'][1][0], s['d'], 3.6
# (its right wall stands in by the depth of the band of concrete that the hall has behind it)
ROOM = dict(w=s['w'], d=DEEP, h=H, front=s['front'], panes=[], air=(1.0, 0.8), outline=s['P'], seed=133)
LOOKS = [dict(id='own', suits=['sharkeys'], art1='cartoon_sea', art2='cartoon_race', nameInk='#f4f8ff', letters=1)]
PLACES = (2.35, 4.25, 6.15, 8.05)      # where along the left wall one is made pretty


def build(K):
    f = P.fixtures(K); T = At(K); gloss = lambda c, r=0.22: K.paint(c, r, coat=0.6)
    m = dict(K=K, T=T, f=f, r=K.rnd, green=K.paint('#78c22b', 0.6), lime=K.paint('#93d441', 0.6), orange=K.paint('#ee6a2a', 0.55), plum=K.paint('#8a1f3c', 0.55), white=K.paint('#f3f3ef', 0.35), black=K.paint('#17181a', 0.35, coat=0.3), dark=K.paint('#101113', 0.6), wood=K.mat('wood_floor', tint='#8a6648', rough=0.8), ceil=K.mat('ceiling_tile', tint='#c9ccca'), chrome=K.paint('#d9dcdf', 0.08, 1.0), steel=K.paint('#b9bcbf', 0.3, 1.0), hide=K.mat('vinyl', tint='#1b1c1f'), red=gloss('#c81e23'), yellow=gloss('#f4c51c'), pink=gloss('#ec6fa3'), cream=gloss('#f6f3ec'), blue=gloss('#2f76c4'), lens=K.glow('#fff0da', 12.0), beam=K.glow('#fff4d8', 2.4), day=K.glow('#e9f2f8', 2.2), glass=K.glass('#eef6f8'))
    for part in (shell, places, rides, counter, shelves, waiting, whale, lamps): part(**m)
    X = -2.15; L.ways(K, [(2.45, 0), (2.45, 1.5), (2.45, 2.5), (2.45, 4.2), (2.45, 6.2), (2.45, 8.0), (0.9, 8.35), (X, 8.35), (X, 7.05), (X, 6.15), (X, 4.25), (X, 3.25), (X, 2.35), (-0.2, 2.45), (0.85, 2.5), (2.45, 2.5)], [(2.45, 6.2), (3.5, 6.6)], [(2.45, 1.5), (3.7, 1.7), (3.7, 3.0), (2.45, 4.2)], [(2.45, 8.0), (2.95, 7.45)], [(X, 3.25), (-2.95, 3.25)], [(X, 7.05), (-2.95, 7.05)], staff=[(2.45, 4.2), (1.9, 4.65), (0.4, 4.65)])
    L.about(K, (2.75, 5.95, 90), (-1.0, 3.2, 300)); [K.mark('stand', XL + 1.62, y + 0.90, 0, 200, role='clerk') for y in (PLACES[0], PLACES[2])]; K.mark('seat', XR - 1.25, 7.85, 0.50, 90, sort='chair', role='client', at=[round(XR - 1.25, 3), 7.13], id='P0'); K.mark('stand', XR - 1.87, 8.30, 0, 115, role='clerk', at_seat='P0'); K.mark('staff', 0, 0, 0, 0, top='#1b1c1f', legs='#1b1c1f', apron='#78c22b'); P.tidy(K); P.wear(K, much=0.05)
    K.cam('a', (2.5, 0.4, 1.6), (-1.6, 6.4, 1.15), 17); K.cam('b', (-0.6, 8.6, 1.6), (-4.4, 2.6, 1.0), 18); K.cam('c', (-2.3, 2.3, 1.6), (3.4, 7.6, 1.2), 18); K.cam('w', (-2.6, -3.0, 1.6), (-2.6, 4.0, 1.25), 24)


def shell(K, T, f, green, lime, orange, plum, white, black, dark, wood, ceil, day, steel, **_):
    L.shell(K, s, white, green, ceil, skirt=black, skirt_h=0.10, brow=green); q, x1 = 0.305, 1.05; n, k = int((x1 - XL) / q) + 1, int(DEEP / q) + 1; V, F = [], []
    for i in range(n):
        for j in range(k):
            if (i + j) % 2: continue
            a, b, c, d = XL + i * q, j * q, min(x1, XL + (i + 1) * q), min(DEEP, (j + 1) * q)
            if c - a > 0.01 and d - b > 0.01: V += [(a, b, 0.003), (c, b, 0.003), (c, d, 0.003), (a, d, 0.003)]; F.append(tuple(range(len(V) - 4, len(V))))
    T.mesh('squares', V, F, K.paint('#1a1a1c', 0.18, coat=0.5)); T.quad('planks', [(x1, 0, 0.003), (XR, 0, 0.003), (XR, DEEP, 0.003), (x1, DEEP, 0.003)], wood); T.box('strip', x1 - 0.015, 0, 0, x1 + 0.015, DEEP, 0.006, steel, 0.001)
    for i in s['closed']:      # a stripe round the room, a band of plum under the ceiling
        A, l = L.side(K, s, i); A.box('stripe', -l / 2, -0.006, 2.62, l / 2, 0, 2.80, orange, 0); A.box('band', -l / 2, -0.008, H - 0.26, l / 2, 0, H, plum, 0)
    # round the corner on the left there is a narrow pane more, to the side hall: from inside a piece of wall stands before it
    x0, x1_, y1 = XL, XL + 0.15, s['P'][-1][1] + 0.02; K.box('pier', x0, 0.13, 0, x1_, y1, H, green); K.box('skirt', x1_, 0.13, 0, x1_ + 0.012, y1, 0.10, black); K.box('stripe', x1_, 0.13, 2.62, x1_ + 0.006, y1, 2.80, orange); K.box('band', x1_, 0.13, H - 0.26, x1_ + 0.008, y1, H, plum); K.block(x0, 0.0, x1_, y1, H)
    # at the back a wide window with its blinds half down: it is bright behind them. Beside it two posts striped like the pole of a barber
    A = At(K, 0, DEEP); a0, a1 = 1.35, 4.40; A.box('frame', a0 - 0.06, -0.05, 0.62, a1 + 0.06, 0, 2.52, white, 0.004); A.face('day', a0, 0.68, a1, 2.46, -0.052, day)
    for a in (a0, (2 * a0 + a1) / 3, (a0 + 2 * a1) / 3, a1): A.box('post', a - 0.025, -0.075, 0.62, a + 0.025, -0.05, 2.52, white, 0.003)
    for i in range(17): z = 2.44 - i * 0.062; A.quad('slat', [(a0, -0.090, z - 0.030), (a1, -0.090, z - 0.030), (a1, -0.066, z), (a0, -0.066, z)], white)
    K.lamp('panel', (a0 + a1) / 2, DEEP - 0.12, 1.55, lm=2250, k=5200, w=a1 - a0, d=1.6, aim=((a0 + a1) / 2, DEEP - 2.0, 1.0))
    for x in (0.98, 4.74): barber(At(K, x, DEEP - 0.18), 0.17, H, white, black); K.block(x - 0.17, DEEP - 0.35, x + 0.17, DEEP, H)
    L.back_door(At(K, 0, DEEP), f, -0.55, green, white); P.smoke(K, f, -1.4, 5.0, H); P.camera(K, f, 1.2, 1.0, H)


def barber(A, r, h, white, black):      # a square post, white, with black bands that climb round it
    A.box('post', -r, -r, 0, r, r, h, white, 0.003, caps=(0, 0)); e = r + 0.0015; w, p, up = 2 * r, 0.62, 0.24
    for j, (X, Y) in enumerate((((-1, -1), (1, -1)), ((1, -1), (1, 1)), ((1, 1), (-1, 1)), ((-1, 1), (-1, -1)))):
        for i in range(-1, int(h / p) + 1):
            z0 = i * p + j * up; c = lambda z: max(0.0, min(h, z)); Q = [(X[0] * e, X[1] * e, c(z0)), (Y[0] * e, Y[1] * e, c(z0 + up)), (Y[0] * e, Y[1] * e, c(z0 + up + 0.31)), (X[0] * e, X[1] * e, c(z0 + 0.31))]
            if Q[2][2] - Q[0][2] > 0.02: A.quad('band', Q, black)


def places(K, f, black, dark, chrome, steel, white, hide, lime, r, **_):      # along the left wall and one on the right: a black cupboard with drawers, over it a mirror and a screen, curtains between the places
    def drape(A):
        n = 14; Z = ((0.62, 0.15), (1.30, 0.10), (1.62, 0.055), (1.95, 0.12), (2.55, 0.17)); V = [(w * (2 * i / n - 1), -0.07 - (0.035 if i % 2 else -0.012) * w / 0.17, z) for z, w in Z for i in range(n + 1)]; F = [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(len(Z) - 1) for i in range(n)]
        A.mesh('cloth', V + [(x, y + 0.004, z) for x, y, z in V], F + [tuple(q + len(V) for q in f_[::-1]) for f_ in F], hide, smooth=True, sharp=80); A.box('tie', -0.06, -0.115, 1.60, 0.06, -0.02, 1.65, black, 0.004); A.pipe('rail', [(-0.20, -0.07, 2.56), (0.20, -0.07, 2.56)], 0.010, steel, 8, 1)
    d = P.own(K, 'sh_drape', drape)
    def one(A, a, k, art):
        P.cabinet(A, a - 0.66, a + 0.66, 0.0, 0.84, 0.42, black, chrome, [(1, 'drawers'), (1, 'pair')], b=-0.42, pull='bar'); A.box('slab', a - 0.68, -0.44, 0.84, a + 0.68, 0, 0.87, dark, 0.004, 0); A.block(a - 0.68, -0.44, a + 0.68, 0, 0.9); B.looking(A, a - 0.32, 1.42, 0.62, 0.94, -0.004, white, 0.03)
        A.box('screen', a + 0.10, -0.115, 1.28, a + 0.72, -0.045, 1.68, dark, 0.005); A.pic(art, a + 0.41, 1.48, 0.58, 0.345, -0.1165, 0.2, glow=1.3); A.box('arm', a + 0.38, -0.05, 1.42, a + 0.44, 0, 1.54, dark, 0.003)
        for n, u, c in (('brush_cups', -0.50, '#1b1b1c'), ('bt_mist', -0.22, '#e8641f'), ('bt_pump', 0.02, '#2f76c4'), ('bt_mist', 0.20, '#78c22b'), ('jar_low', 0.36, '#f4c51c')): A.put(n, a + u, -0.20 + 0.05 * ((k + int(u * 10)) % 3), 0.871, solid=False, tint=c)
        A.pipe('cord', [(a + 0.55, -0.08, 0.90), (a + 0.62, -0.30, 0.89), (a + 0.70, -0.45, 0.60), (a + 0.60, -0.46, 0.42)], 0.006, dark, 5, 4); A.lamp('panel', a, -0.10, 2.05, lm=780, k=3600, w=1.2, d=0.05, aim=(a, -1.2, 0.9))
    A = At(K, XL, 0, 90); [one(A, y, i, 'art1' if i % 2 == 0 else 'art2') for i, y in enumerate(PLACES)]; [A.put(d, a, 0, 0, solid=False) for a in (1.42, 3.30, 5.20, 7.10)]; R = At(K, XR, 0, 270); one(R, -7.85, 1, 'art1'); K.put('chair_styling', XR - 1.25, 7.85, h=90); K.put('trolley_salon', XL + 0.34, 9.05, h=60); K.put('trolley_salon', XR - 0.75, 6.75, h=250)


def wheel(A, x, y, z, r, w, tire, wall, hub):      # x: how far out on its side; it looks outward
    b = A.at(x, y, 90 if x > 0 else 270, z); o = 0; b.turn('tire', [[0.0, o], [r - 0.018, o], [r, o + 0.014], [r, o + w - 0.014], [r - 0.018, o + w], [0.0, o + w]], 0, 0, 0, tire, 20, 1); b.turn('wall', [[r * 0.60, o + w + 0.001], [r * 0.84, o + w + 0.001], [r * 0.84, o + w + 0.003], [r * 0.60, o + w + 0.003]], 0, 0, 0, wall, 20, 1); b.turn('hub', [[0.0, o + w], [r * 0.56, o + w + 0.0035], [r * 0.34, o + w + 0.007], [r * 0.20, o + w + 0.016], [0.0, o + w + 0.018]], 0, 0, 0, hub, 14, 1)


def ring(A, y, z, r, mat, lean=0.5): A.pipe('steering', [(r * math.cos(t), y + r * math.sin(t) * math.sin(lean), z + r * math.sin(t) * math.cos(lean)) for t in (L.TAU * i / 14 for i in range(14))], 0.011, mat, 6, 1, cyclic=True); A.pipe('column', [(0, y, z), (0, y - 0.12, z - 0.10)], 0.010, mat, 6, 1)


def pump(A, chrome, dark, steel):      # the foot of a barber chair
    A.turn('foot', [[0.0, 0.0], [0.33, 0.0], [0.33, 0.018], [0.13, 0.050], [0.085, 0.075], [0.0, 0.075]], 0, 0, 0, steel, 30); A.turn('sleeve', [[0.060, 0.07], [0.060, 0.34], [0.045, 0.355], [0.0, 0.355]], 0, 0, 0, chrome, 18); A.turn('rod', [[0.034, 0.34], [0.034, 0.56]], 0, 0, 0, chrome, 14); A.pipe('lever', [(0.05, 0, 0.33), (0.20, 0.03, 0.30), (0.34, 0.05, 0.31)], 0.009, chrome, 7, 3); A.turn('knob', [[0.0, -0.018], [0.018, 0.0], [0.0, 0.018]], 0.345, 0.05, 0.31, dark, 9)


def seat(A, hide): P.pillow(A, 'seat', -0.18, 0.02, 0.60, 0.18, 0.36, 0.69, hide, 0.03, (0, 0, 0.010), (3, 3, 1)); P.pillow(A, 'back', -0.18, 0.31, 0.66, 0.18, 0.40, 0.98, hide, 0.03, (0, 0.012, 0), (3, 1, 3))


def rides(K, chrome, dark, hide, red, yellow, pink, cream, blue, white, black, orange, beam, glass, steel, **_):      # all look toward -y; under the floor of each the pump
    def lamps_(A, x, y, z, r=0.045): [(A.turn('lamp', [[0.0, -0.05], [r * 0.7, -0.045], [r, 0.0], [r, 0.012], [0.0, 0.012]], q * x, y, z, chrome, 14, 1), A.turn('light', [[0.0, 0.017], [r * 0.86, 0.013], [0.0, 0.0125]], q * x, y, z, beam, 14, 1)) for q in (-1, 1)]
    def rod(A):      # red, low, its engine in the open
        pump(A, chrome, dark, steel); A.box('frame', -0.17, -0.60, 0.555, 0.17, 0.56, 0.60, dark, 0.004); A.prism('hood', 0, [(-0.56, 0.60), (-0.56, 0.78), (-0.50, 0.825), (-0.08, 0.86), (-0.08, 0.60)], -0.15, 0.15, red, 0.018)
        for q in (-1, 1):
            A.prism('side', 0, [(-0.09, 0.60), (-0.09, 0.87), (0.02, 0.90), (0.30, 0.85), (0.50, 0.80), (0.58, 0.70), (0.54, 0.60)], *sorted((q * 0.200, q * 0.245)), red, 0.010)
            for i in range(3): y = -0.46 + 0.11 * i; A.pipe('pipe', [(q * 0.145, y, 0.76), (q * 0.215, y + 0.01, 0.755), (q * 0.245, y + 0.04, 0.69), (q * 0.245, y + 0.10, 0.62)], 0.018, chrome, 8, 3)
            b = A.at(q * 0.2455, 0.24, 90 if q > 0 else 270, 0.74); b.turn('disc', [[0.0, 0.0], [0.085, 0.0], [0.085, 0.003], [0.0, 0.003]], 0, 0, 0, yellow, 20, 1); b.box('seven', -0.036, -0.0045, 0.028, 0.036, -0.003, 0.046, black, 0); b.quad('seven', [(-0.022, -0.0045, -0.050), (0.000, -0.0045, -0.050), (0.036, -0.0045, 0.030), (0.014, -0.0045, 0.030)], black)
            b.mesh('flame', [(-q * 0.13, -0.0035, -0.10), (-q * 0.33, -0.0035, -0.03), (-q * 0.20, -0.0035, -0.045), (-q * 0.31, -0.0035, 0.045), (-q * 0.16, -0.0035, 0.01), (-q * 0.24, -0.0035, 0.09), (-q * 0.10, -0.0035, 0.04)], [(0, 1, 2)[::q], (0, 2, 4)[::q], (2, 3, 4)[::q], (0, 4, 6)[::q], (4, 5, 6)[::q]], yellow)
            wheel(A, q * 0.20, -0.44, 0.60, 0.145, 0.085, dark, white, red); wheel(A, q * 0.25, 0.40, 0.62, 0.175, 0.11, dark, white, red)
        A.box('dash', -0.20, -0.115, 0.60, 0.20, -0.075, 0.87, red, 0.008); A.prism('tail', 0, [(0.40, 0.60), (0.40, 0.83), (0.50, 0.80), (0.58, 0.70), (0.54, 0.60)], -0.20, 0.20, red, 0.010); A.box('grille', -0.12, -0.585, 0.61, 0.12, -0.556, 0.80, chrome, 0.008, 2); [A.box('slot', -0.10 + 0.036 * i, -0.588, 0.63, -0.08 + 0.036 * i, -0.584, 0.78, dark, 0) for i in range(6)]; A.pipe('axle', [(-0.22, -0.44, 0.60), (0.22, -0.44, 0.60)], 0.016, chrome, 7, 1)
        lamps_(A, 0.175, -0.53, 0.84); seat(A, hide); ring(A, -0.02, 0.98, 0.085, K.paint('#e8a020', 0.3, coat=0.4)); A.quad('pane', [(-0.17, -0.10, 0.87), (0.17, -0.10, 0.87), (0.15, -0.06, 0.99), (-0.15, -0.06, 0.99)], glass)
    def jeep(A):      # yellow, square, for the mud
        pump(A, chrome, dark, steel); A.box('frame', -0.18, -0.58, 0.555, 0.18, 0.54, 0.60, dark, 0.004); A.box('hood', -0.17, -0.55, 0.60, 0.17, -0.10, 0.83, yellow, 0.014, 2); [A.box('slot', -0.105 + 0.042 * i, -0.553, 0.66, -0.085 + 0.042 * i, -0.549, 0.78, dark, 0) for i in range(6)]
        for q in (-1, 1):
            A.prism('side', 0, [(-0.10, 0.60), (-0.10, 0.84), (0.0, 0.84), (0.05, 0.72), (0.26, 0.72), (0.31, 0.84), (0.52, 0.84), (0.52, 0.60)], *sorted((q * 0.200, q * 0.240)), yellow, 0.007); A.prism('guard', 0, [(-0.60, 0.70), (-0.56, 0.78), (-0.30, 0.78), (-0.20, 0.68), (-0.20, 0.655), (-0.32, 0.755), (-0.55, 0.755), (-0.585, 0.69)], *sorted((q * 0.165, q * 0.32)), black, 0.005); wheel(A, q * 0.21, -0.43, 0.60, 0.150, 0.10, dark, dark, steel); wheel(A, q * 0.235, 0.38, 0.60, 0.150, 0.10, dark, dark, steel)
        A.box('dash', -0.20, -0.125, 0.60, 0.20, -0.085, 0.85, yellow, 0.007); A.box('back', -0.20, 0.49, 0.60, 0.20, 0.525, 0.84, yellow, 0.007); A.pipe('screen', [(-0.20, -0.10, 0.84), (-0.20, -0.06, 1.06), (0.20, -0.06, 1.06), (0.20, -0.10, 0.84)], 0.012, black, 7, 1); A.quad('pane', [(-0.19, -0.095, 0.86), (0.19, -0.095, 0.86), (0.19, -0.062, 1.05), (-0.19, -0.062, 1.05)], glass); A.pipe('bar', [(-0.21, 0.42, 0.84), (-0.21, 0.42, 1.10), (0.21, 0.42, 1.10), (0.21, 0.42, 0.84)], 0.018, black, 8, 2)
        b = A.at(0, 0.53, 0, 0.74); b.turn('spare', [[0.0, 0.0], [0.13, 0.0], [0.145, 0.015], [0.145, 0.07], [0.13, 0.085], [0.0, 0.085]], 0, 0, 0, dark, 20, 1); b.turn('cap', [[0.0, 0.10], [0.05, 0.095], [0.085, 0.086]], 0, 0, 0, steel, 14, 1); lamps_(A, 0.115, -0.55, 0.80, 0.036); A.box('bumper', -0.24, -0.62, 0.575, 0.24, -0.585, 0.625, black, 0.006); seat(A, hide); ring(A, 0.0, 0.96, 0.085, black)
    def cute(A):      # white and round, with pink
        pump(A, chrome, dark, steel); O = [(-0.60, 0.62), (-0.585, 0.72), (-0.52, 0.80), (-0.36, 0.86), (-0.14, 0.88), (-0.10, 0.60)]; A.box('frame', -0.17, -0.56, 0.555, 0.17, 0.54, 0.60, dark, 0.004); A.prism('nose', 0, O, -0.21, 0.21, cream, 0.030); A.prism('stripe', 0, [(y - 0.002, z + 0.004) for y, z in O[1:5]] + [(-0.14, 0.86), (-0.36, 0.84), (-0.51, 0.78), (-0.57, 0.71)], -0.05, 0.05, pink, 0.002)
        for q in (-1, 1):
            A.prism('side', 0, [(-0.12, 0.60), (-0.12, 0.88), (-0.02, 0.89), (0.06, 0.78), (0.26, 0.78), (0.36, 0.87), (0.50, 0.84), (0.60, 0.72), (0.58, 0.60)], *sorted((q * 0.200, q * 0.250)), cream, 0.014); wheel(A, q * 0.215, -0.41, 0.60, 0.140, 0.085, dark, white, pink); wheel(A, q * 0.225, 0.38, 0.60, 0.140, 0.085, dark, white, pink)
            b = A.at(q * 0.2505, 0.16, 90 if q > 0 else 270, 0.69); c = [(0.0032 * 16 * math.sin(t) ** 3, 0.0032 * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t))) for t in (L.TAU * i / 18 for i in range(18))]; b.prism('heart', 1, c, -0.004, 0.0, pink, 0)
        A.box('dash', -0.20, -0.135, 0.60, 0.20, -0.095, 0.88, cream, 0.008); A.prism('tail', 0, [(0.40, 0.60), (0.40, 0.86), (0.50, 0.84), (0.60, 0.72), (0.58, 0.60)], -0.20, 0.20, cream, 0.014); lamps_(A, 0.135, -0.565, 0.77, 0.056); A.box('bumper', -0.20, -0.625, 0.60, 0.20, -0.595, 0.64, pink, 0.010, 2); P.pillow(A, 'seat', -0.18, 0.02, 0.60, 0.18, 0.36, 0.69, pink, 0.03, (0, 0, 0.010), (3, 3, 1)); P.pillow(A, 'back', -0.18, 0.31, 0.66, 0.18, 0.40, 0.98, pink, 0.03, (0, 0.012, 0), (3, 1, 3)); ring(A, -0.02, 0.98, 0.085, pink); A.quad('pane', [(-0.18, -0.12, 0.88), (0.18, -0.12, 0.88), (0.15, -0.07, 1.00), (-0.15, -0.07, 1.00)], glass)
    def plane(A):      # blue, two pairs of wings
        pump(A, chrome, dark, steel); A.box('frame', -0.12, -0.40, 0.555, 0.12, 0.30, 0.60, dark, 0.004); A.prism('nose', 0, [(-0.52, 0.64), (-0.52, 0.84), (-0.42, 0.90), (-0.12, 0.92), (-0.12, 0.60), (-0.42, 0.60)], -0.17, 0.17, blue, 0.030)
        for q in (-1, 1):
            A.prism('side', 0, [(-0.13, 0.60), (-0.13, 0.92), (0.0, 0.93), (0.06, 0.84), (0.30, 0.84), (0.40, 0.90), (0.74, 0.86), (0.74, 0.78), (0.42, 0.62)], *sorted((q * 0.165, q * 0.205)), blue, 0.010); A.box('strut', q * 0.42 - 0.010, -0.26, 0.70, q * 0.42 + 0.010, -0.24, 1.16, white, 0.002); A.box('strut', q * 0.42 - 0.010, 0.0, 0.70, q * 0.42 + 0.010, 0.02, 1.16, white, 0.002); b = A.at(q * 0.206, 0.40, 90 if q > 0 else 270, 0.75); b.turn('disc', [[0.0, 0.0], [0.062, 0.0], [0.062, 0.003], [0.0, 0.003]], 0, 0, 0, yellow, 18, 1)
        A.box('wing', -0.60, -0.30, 0.670, 0.60, 0.06, 0.700, yellow, 0.010, 2); A.box('wing', -0.60, -0.30, 1.155, 0.60, 0.02, 1.185, yellow, 0.010, 2); A.prism('fin', 0, [(0.56, 0.86), (0.66, 1.06), (0.76, 1.06), (0.76, 0.84)], -0.012, 0.012, red, 0.004); A.box('tail', -0.24, 0.60, 0.835, 0.24, 0.76, 0.857, yellow, 0.006); A.prism('deck', 0, [(0.40, 0.62), (0.40, 0.89), (0.74, 0.85), (0.74, 0.78), (0.42, 0.62)], -0.165, 0.165, blue, 0.006); A.box('dash', -0.165, -0.14, 0.60, 0.165, -0.10, 0.92, blue, 0.007)
        A.turn('spinner', [[0.0, 0.0], [0.055, 0.0], [0.040, 0.05], [0.0, 0.075]], 0, -0.52, 0.745, red, 14, 1); [A.mesh('blade', [(0.030 * math.cos(t + 1.57), -0.535, 0.745 + 0.030 * math.sin(t + 1.57)), (0.27 * math.cos(t) + 0.022 * math.cos(t + 1.57), -0.545, 0.745 + 0.27 * math.sin(t) + 0.022 * math.sin(t + 1.57)), (0.27 * math.cos(t) - 0.022 * math.cos(t + 1.57), -0.535, 0.745 + 0.27 * math.sin(t) - 0.022 * math.sin(t + 1.57)), (-0.030 * math.cos(t + 1.57), -0.545, 0.745 - 0.030 * math.sin(t + 1.57))], [(0, 1, 2, 3), (3, 2, 1, 0)], steel) for t in (0.5, 0.5 + L.TAU / 3, 0.5 + 2 * L.TAU / 3)]; seat(A, hide); ring(A, -0.02, 1.00, 0.080, black)
    box = [[-0.32, -0.60, 0.32, 0.62, 1.0]]
    for (n, f_), y, h in zip((('rod', rod), ('jeep', jeep), ('cute', cute), ('plane', plane)), PLACES, (112, 284, 158, 236)): K.put(P.own(K, 'sh_' + n, f_, solid=box), XL + 1.52, y, h=h)      # (they turn on their pumps, so each looks another way)


def counter(K, black, dark, lime, green, white, chrome, f, **_):      # where one pays: black boards, a top of lime
    S.desk(K, 0.05, 3.30, 1.55, 3.92, 0, black, lime, dark, tills=(0.85,), high=1.02, bag=None); L.queue(K, 0.85, 2.72, 0, 1); A = At(K, 0, 3.30); [A.box('groove', 0.06, -0.012, z, 1.54, 0, z + 0.05, dark, 0.004) for z in (0.16, 0.30, 0.44, 0.58, 0.72, 0.86)]
    L.goods(A, 'D0', 1.12, 1.50, 0.06, 1.021, 0.34, 0.5, 'pops'); L.rack(A, 'D0', 1.30, -0.04, 1.05, 0.7, 'table')


def shelves(K, black, white, dark, lens, lime, **_):      # behind the counter two bays back to back; on the right wall three more
    line = K.glow('#fff4e0', 5.0); zs = [0.14, 0.52, 0.90, 1.26, 1.60]; S.bay(K, 'sh_bay', 1.20, 2.05, zs, white, lime, deep=0.34, side=0.025, top=0.04, foot=0.10, led=line)
    L.bays(At(K, 0.62, 0, 90), 'sh_bay', 5.25, 2, 1.20, zs, 2.05, 'A', deep=0.34); L.bays(At(K, 0.60, 0, 270), 'sh_bay', -7.65, 2, 1.20, zs, 2.05, 'B', deep=0.34); L.bays(At(K, XR, 0, 270), 'sh_bay', -6.35, 2, 1.20, zs, 2.05, 'C', deep=0.34); [L.goods(At(K, 0.60, 0, 270), 'B%d' % i, -7.62 + 1.2 * i, -6.48 + 1.2 * i, -0.30, 2.052, 0.28, 0.5, 'top') for i in range(2)]


def waiting(K, black, hide, orange, lime, white, red, yellow, blue, steel, **_):      # beside the way in a bench for whoever waits, a low table with toys to play at
    A = At(K, XR, 0, 270); a0, a1 = -3.35, -1.15; A.box('bench', a0, -0.50, 0.06, a1, 0, 0.36, white, 0.004); [P.pillow(A, 'cushion', a0 + (a1 - a0) * i / 3 + 0.008, -0.52, 0.36, a0 + (a1 - a0) * (i + 1) / 3 - 0.008, -0.04, 0.46, (orange, lime, orange)[i], 0.03, (0, 0, 0.012), (3, 3, 1)) for i in range(3)]; P.pillow(A, 'back', a0, -0.10, 0.50, a1, -0.004, 0.86, hide, 0.03, (0, 0.010, 0), (6, 1, 2)); A.block(a0, -0.52, a1, 0, 0.9)
    A.box('hooks', -3.30, -0.030, 1.92, -1.20, 0, 2.00, white, 0.003)      # capes in all colors on a row of hooks
    for i, c in enumerate((red, yellow, blue, lime, orange)):
        a = -3.06 + 0.405 * i; A.pipe('hook', [(a, -0.03, 1.94), (a, -0.075, 1.93), (a, -0.080, 1.965)], 0.006, steel, 6, 2); V = [(a + x, -0.045 - y, z) for x, y, z in ((-0.05, 0.02, 1.94), (0.05, 0.02, 1.94), (0.13, 0.03, 1.66), (0.19, 0.055, 1.10), (0.09, 0.025, 1.08), (0.0, 0.060, 1.09), (-0.09, 0.025, 1.08), (-0.19, 0.055, 1.10), (-0.13, 0.03, 1.66), (0.0, 0.045, 1.62))]; F = [(0, 9, 1), (1, 9, 2), (0, 8, 9), (8, 7, 6), (8, 6, 9), (9, 6, 5), (9, 5, 4), (9, 4, 2), (2, 4, 3)]; A.mesh('cape', V + [(x, y + 0.012, z) for x, y, z in V], F + [tuple(q + 10 for q in f_[::-1]) for f_ in F], c, smooth=True, sharp=60)
    for i in range(3): y = 1.52 + 0.733 * i; K.mark('seat', XR - 0.30, round(y, 2), 0.46, 270, sort='bench', at=[round(XR - 0.92, 2), round(y, 2)])
    t = P.own(K, 'sh_table', lambda B_: (B_.turn('top', [[0.0, 0.40], [0.42, 0.40], [0.44, 0.415], [0.44, 0.435], [0.0, 0.44]], 0, 0, 0, yellow, 30), [B_.pipe('leg', [(0.26 * math.cos(q), 0.26 * math.sin(q), 0.40), (0.34 * math.cos(q), 0.34 * math.sin(q), 0.0)], 0.022, c, 9, 1) for q, c in ((0.6, red), (2.17, blue), (3.74, red), (5.31, blue))]), solid=[[-0.40, -0.40, 0.40, 0.40, 0.45]]); x, y = 3.42, 4.62; K.put(t, x, y); K.put('toy_blocks', x - 0.12, y - 0.10, 0.441, h=20, solid=False); K.put('toy_rings', x + 0.20, y + 0.05, 0.441, solid=False); K.put('toy_train', x - 0.02, y + 0.22, 0.441, h=80, solid=False)


def whale(K, blue, white, dark, red, black, **_):      # it stands upright on its tail, waves one fin and holds a comb in the other, water leaps from its head
    skin, belly, comb, water, rose = K.paint('#3a86c0', 0.42, coat=0.25), K.paint('#f1f5f6', 0.45, coat=0.2), K.paint('#ee6a2a', 0.3, coat=0.4), K.paint('#bfe6f5', 0.25, coat=0.4), K.paint('#ee93a6', 0.5); O = [[0.0, 0.10], [0.12, 0.12], [0.19, 0.22], [0.26, 0.40], [0.315, 0.62], [0.345, 0.88], [0.352, 1.10], [0.336, 1.30], [0.310, 1.41], [0.268, 1.52], [0.20, 1.63], [0.11, 1.705], [0.0, 1.735]]
    def wide(z): k = next(i for i in range(1, len(O)) if O[i][1] >= z); (r0, z0), (r1, z1) = O[k - 1], O[k]; return r0 + (r1 - r0) * (z - z0) / (z1 - z0)
    on = lambda x, z, out=0.0: (x, -math.sqrt(max(0.0, wide(z) ** 2 - x * x)) - out, z); under = lambda x, z: (x, -0.075 - 0.302 * math.sqrt(max(0.0, 1 - (x / 0.285) ** 2 - ((z - 0.78) / 0.43) ** 2)), z)
    def f(A):
        A.turn('stand', [[0.0, 0.0], [0.34, 0.0], [0.34, 0.09], [0.32, 0.11], [0.0, 0.11]], 0, 0, 0, dark, 36); A.turn('body', O, 0, 0, 0, skin, 44, smooth=180); L.egg(A, 'belly', (0, -0.075, 0.78), (0.285, 0.30, 0.43), belly, 44, 24); [A.pipe('pleat', [under(x * (1 - 0.35 * abs(t)), 0.74 + 0.30 * t * (1 - 0.6 * abs(x))) for t in (-1, -0.6, -0.2, 0.2, 0.6, 1)], 0.0035, skin, 5, 3) for x in (-0.16, -0.08, 0.0, 0.08, 0.16)]
        A.pipe('smile', [on(x, 1.235 + 1.7 * x * x, 0.002) for x in (-0.23, -0.16, -0.08, 0.0, 0.08, 0.16, 0.23)], 0.009, dark, 7, 4)
        for q in (-1, 1): x, y, z = on(q * 0.150, 1.405); L.egg(A, 'eye', (x, y + 0.010, z), (0.047, 0.030, 0.057), white, 18, 10); L.egg(A, 'pupil', (x - q * 0.006, y - 0.012, z - 0.004), (0.028, 0.019, 0.036), dark, 14, 8); L.egg(A, 'glint', (x - q * 0.006 + 0.008, y - 0.029, z + 0.012), (0.008, 0.005, 0.010), white, 8, 5); x, y, z = on(q * 0.255, 1.275); L.egg(A, 'cheek', (x, y + 0.004, z), (0.036, 0.022, 0.028), rose, 14, 7)
        L.egg(A, 'fin', (0.462, -0.045, 1.185), (0.088, 0.036, 0.245), skin, 22, 12, 0, 40); L.egg(A, 'fin', (-0.415, -0.075, 0.800), (0.086, 0.036, 0.225), skin, 22, 12, -14, 26)
        A.prism('comb', 1, [(-0.665, 0.545), (-0.660, 0.605), (-0.620, 0.632), (-0.420, 0.632), (-0.380, 0.605), (-0.375, 0.545)], -0.150, -0.128, comb, 0.004); [A.box('tooth', -0.662 + 0.0237 * i, -0.147, 0.440, -0.650 + 0.0237 * i, -0.131, 0.548, comb, 0) for i in range(13)]
        T_ = [(0.0, -0.20), (0.07, -0.33), (0.17, -0.40), (0.29, -0.42), (0.40, -0.39), (0.36, -0.30), (0.29, -0.22), (0.20, -0.15), (0.10, -0.10)]; A.prism('tail', 2, [(x, y) for x, y in reversed(T_)] + [(-x, y) for x, y in T_[1:]], 0.112, 0.168, skin, 0.020)
        for i in range(5): t = L.TAU * i / 5 + 0.3; A.pipe('water', [(0.012 * math.cos(t), 0.012 * math.sin(t), 1.72), (0.030 * math.cos(t), 0.030 * math.sin(t), 1.84), (0.085 * math.cos(t), 0.085 * math.sin(t), 1.895), (0.135 * math.cos(t), 0.135 * math.sin(t), 1.840)], 0.011, water, 7, 4); L.egg(A, 'drop', (0.140 * math.cos(t), 0.140 * math.sin(t), 1.822), (0.017, 0.017, 0.024), water, 10, 6)
    K.put(P.own(K, 'sh_whale', f, solid=[[-0.36, -0.40, 0.36, 0.36, 1.75]]), -1.15, 1.15, h=176)


def lamps(K, black, lens, **_):      # black rails that hang low, a head at every step; flat lamps in the ceiling do the rest
    z = 2.92; L.heads(K, [(XL + 1.9, 0.9, XL + 1.9, 8.7)], z, black, lens, lambda x, y: (XL + 1.0, y, 0.7), lm=1875, k=3300, deg=60, every=0.95, top=H); L.heads(K, [(2.0, 0.9, 2.0, 8.7)], z, black, lens, lambda x, y: ((0.6 if int(y / 0.95) % 2 else 4.6), y + 0.1, 0.9), lm=1875, k=3300, deg=60, every=0.95, top=H)
    L.cans(K, [(x, y) for x in (-3.4, -0.9, 1.6, 4.1) for y in (1.3, 3.6, 5.9, 8.2)], H, lm=1320, k=3700)
