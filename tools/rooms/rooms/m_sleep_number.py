# A store for beds that goes through from the great hall of the mall to the corridor behind it, after its photograph: warm brown boards, fields of gray carpet under the beds, walls the color of sand. Straight ahead a high wall with square openings, before it a bed between two dark cubes with chrome lamps, over it a star of bulbs;
# rows of beds along the walls, each with a lit field over its head, a tower of pillows, a dark table with a screen where one is measured. In the middle a second wall with beds on both sides. Pillows and linen on the shelves are put there by the page (87_stocked_home.js).
import math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent)); import larder as L, parts as P, stores as S
from parts import At
s, ROOM = L.store('sleep_number', h=4.0, seed=59, door=(-1.3, 1.3))
LOOKS = [dict(id='own', lamps=0.85, suits=['sleep_number'], art1='photo_lake', art2='photo_pines')]
WY, XL, XR, XB = 5.7, -8.625, 8.625, 11.505      # the wall one looks at from the way in; the walls left and right, and the right one behind the corner, where the store grows wider


def build(K):
    w, d, h = s['w'] / 2, K.d, K.h; f = P.fixtures(K); T = At(K)
    m = dict(K=K, T=T, f=f, w=w, d=d, h=h, r=K.rnd, floor=K.mat('wood_floor', tint='#7b5a40', rough=0.8), carpet=K.mat('carpet', tint='#8d8780'), wall=K.paint('#e4d7c3', 0.75), white=K.paint('#f5f1e8', 0.5), dark=K.paint('#2b2623', 0.35, coat=0.3), black=K.paint('#141416', 0.5), chrome=K.paint('#d6d9dc', 0.08, 1.0), base=K.mat('linen', tint='#b9aea0'), sheet=K.mat('cotton', tint='#efebe3'), band=K.paint('#4c4a4d', 0.7), night=K.mat('cotton', tint='#2b2c30'), glow=K.glow('#fff4e4', 1.7), line=K.glow('#ffe9c8', 6.0), shade=K.glow('#ffe2b4', 1.9), bulb=K.glow('#ffd9a0', 9.0), brass=K.paint('#b08d4f', 0.25, 1.0), lens=K.glow('#fff0da', 12.0))
    m['bed'] = L.bed(K, 'sn_bed', 1.60, m['base'], m['sheet'], m['sheet'], head=m['base'], head_h=1.16, z=0.58, legs=m['dark'], band=m['band'], pillows=m['night']); m['cube'] = P.own(K, 'sn_cube', lambda A: (A.box('cube', -0.27, -0.22, 0.04, 0.27, 0.22, 0.52, m['dark'], 0.004), A.box('gap', -0.255, -0.2215, 0.27, 0.255, -0.2195, 0.278, m['chrome'], 0), A.box('toe', -0.24, -0.19, 0, 0.24, 0.20, 0.04, m['black'], 0)), solid=[[-0.27, -0.22, 0.27, 0.22, 0.52]])
    m['lamp'] = P.own(K, 'sn_lamp', lambda A: (A.turn('foot', [[0.075, 0.0], [0.105, 0.05], [0.112, 0.09], [0.095, 0.14], [0.050, 0.175], [0.018, 0.19], [0.010, 0.23], [0.010, 0.26]], 0, 0, 0, m['chrome'], 20), A.turn('shade', [[0.155, 0.245], [0.135, 0.485]], 0, 0, 0, m['shade'], 24), A.turn('shade_in', [[0.133, 0.485], [0.153, 0.245]], 0, 0, 0, m['shade'], 24)))
    for part in (shell, middle, sides, tower, measure, lamps): part(**m)
    L.ways(K, [(0, 0), (0, 1.5), (-3.4, 2.0), (-3.4, 7.0), (0, 7.3), (3.4, 7.0), (3.4, 3.7), (3.4, 2.0), (0, 1.5)], [(-3.4, 7.0), (-3.6, 9.2), (-3.6, 15.8), (0.9, 15.9), (5.4, 15.8), (5.4, 9.2), (3.4, 7.0)], [(0.9, 15.9), (1.44, 17.0)], [(-3.4, 2.0), (-5.55, 2.0), (-5.55, 15.8), (-3.6, 15.8)], [(5.4, 9.2), (8.35, 9.2), (8.35, 15.8), (5.4, 15.8)], [(3.4, 3.7), (6.6, 3.7)], [(3.4, 2.0), (6.1, 1.0)]); L.about(K, (-3.6, 4.6, 270), (3.5, 6.2, 80), (6.6, 12.2, 90), (-3.8, 12.0, 60)); K.mark('stand', 3.3, 4.8, 0, 240, role='clerk'); K.mark('stand', -3.6, 10.4, 0, 90, role='clerk'); P.tidy(K); P.wear(K, much=0.06)
    K.cam('a', (0.5, 0.4, 1.62), (-0.6, 6.0, 1.25), 17); K.cam('b', (2.4, 2.0, 1.62), (-8.6, 6.4, 0.9), 18); K.cam('c', (-3.2, 7.6, 1.62), (11.0, 12.4, 0.9), 18); K.cam('d', (3.6, 16.6, 1.62), (-2.0, 8.0, 0.9), 18)


def shell(K, T, w, d, h, f, floor, carpet, wall, white, glow, line, **_):
    L.shell(K, s, floor, wall, white, skirt=white, skirt_h=0.12)
    for x0, y0, x1, y1 in ((XL + 0.05, 1.6, -6.2, 16.2), (9.1, 7.5, XB - 0.05, 16.2), (-1.2, 8.9, 3.0, 14.9), (-1.75, 2.75, 1.75, WY - 0.05)): T.box('carpet', x0, y0, 0.001, x1, y1, 0.012, carpet, 0.004)
    L.back_door(At(K, XR, 0, 270), f, -6.1, wall, white); [P.smoke(K, f, x, 7.6, h) for x in (-4.0, 4.4)]; P.camera(K, f, 1.8, 0.8, h)
    # a band of the ceiling hangs lower and glows along its edge, in one long sweep from the way in to the other hall
    n = 24; pts = [(-1.9 + 1.5 * math.sin(i / n * 2.6) + 0.2, 1.2 + (d - 2.4) * i / n) for i in range(n + 1)]; ring = [(x - 1.5, y) for x, y in pts] + [(x + 2.9, y) for x, y in pts[::-1]]; T.prism('sweep', 2, ring, h - 0.16, h + 0.01, white, 0.004, caps=(1, 0)); [K.sweep('line', side, [[0.0, h - 0.13], [0.018, h - 0.13], [0.018, h - 0.10], [0.0, h - 0.10]], line) for side in ([(x - 1.5, y) for x, y in pts], [(x + 2.9, y) for x, y in pts][::-1])]


def spread(K, bed, cube, lamp, x, y, q, by='r', lit=True):      # a bed with its cubes and lamps, its foot toward q
    L.lie(K, bed, x, y, q, 1.60, 0.58, by=by); A = At(K, x, y, q)
    for a in (-1.14, 1.14): A.put(cube, a, 0.80, 0); A.put(lamp, a, 0.80, 0.521, solid=False); lit and A.lamp('bulb', a, 0.80, 0.90, lm=790, k=2650, r=0.09)


def middle(K, T, h, wall, white, glow, brass, bulb, bed, cube, lamp, **_):
    # the wall ahead: three square openings in a row at the top, one looks through them to the lamps behind
    A = At(K, 0, WY); holes = [(a - 0.62, a + 0.62, 2.02, 3.02) for a in (-1.55, 0.0, 1.55)]; P.wall(A, 'ahead', -2.6, 2.6, 3.35, wall, holes=holes, t=0.24, jamb=white, back=wall); A.box('cap', -2.6, 0, 3.35, 2.6, 0.24, 3.37, white, 0.002); [A.at(q * 2.6, 0.12, 90 if q < 0 else 270).box('end', -0.12, -0.001, 0, 0.12, 0.002, 3.36, wall, 0) for q in (-1, 1)]
    K.block(-2.6, WY, 2.6, WY + 0.24, 3.4); spread(K, bed, cube, lamp, 0, WY - 1.12, 180); star(K, brass, bulb, 0, WY - 1.35, h)
    # behind it a lower wall down the middle, beds on both sides
    B = At(K, 0.9, 8.9); B.box('spine', -0.11, 0, 0, 0.11, 6.0, 1.75, white, 0.004); K.block(0.79, 8.9, 1.01, 14.9, 1.75); [spread(K, bed, cube, lamp, 0.9 + q * 1.22, y, 90 if q > 0 else 270, by='l' if (q > 0) == (y < 12) else 'r', lit=y < 12) for q in (-1, 1) for y in (10.4, 13.4)]


def star(K, brass, bulb, x, y, h):      # a ball with rods of brass to all sides, a bulb at the end of each
    A = At(K, x, y, 180, h - 0.95); A.turn('ball', [[0.0, -0.06], [0.042, -0.042], [0.06, 0.0], [0.042, 0.042], [0.0, 0.06]], 0, 0, 0, brass, 14); A.pipe('rod', [(0, 0, 0.05), (0, 0, 0.95)], 0.006, brass, 6, 1); A.turn('rose', [[0.0, 0.92], [0.055, 0.92], [0.055, 0.95]], 0, 0, 0, brass, 14); n = 30; g = math.pi * (3 - math.sqrt(5))
    for i in range(n):
        z = 1 - 2 * (i + 0.5) / n; r = math.sqrt(1 - z * z); v = (r * math.cos(i * g), r * math.sin(i * g), z); e = 0.40 if i % 2 else 0.33; A.pipe('ray', [tuple(q * 0.05 for q in v), tuple(q * e for q in v)], 0.0035, brass, 4, 1); B = A.at(v[0] * (e + 0.018), v[1] * (e + 0.018), 180, v[2] * (e + 0.018)); B.turn('bulb', [[0.0, -0.020], [0.016, -0.012], [0.020, 0.002], [0.012, 0.016], [0.0, 0.020]], 0, 0, 0, bulb, 7)
    K.lamp('bulb', x, y, h - 0.95, lm=3300, k=2700, r=0.30)


def sides(K, w, wall, white, glow, line, bed, cube, lamp, black, r, **_):      # rows along the walls; over every head a field of light with a picture in the middle one
    for x, q, ys in ((XL + 1.12, 90, (3.1, 6.0, 8.9, 11.8, 14.7)), (XB - 1.12, 270, (8.9, 11.8, 14.7))):
        A = At(K, XL if q == 90 else XB, 0, q)
        for i, y in enumerate(ys):
            spread(K, bed, cube, lamp, x, y, q, by='r' if (q == 90) else 'l', lit=i % 2 == 0); a = y if q == 90 else -y; A.box('frame', a - 0.84, -0.045, 1.45, a + 0.84, 0, 2.55, white, 0.004)
            if i == 1: A.pic('art1' if q == 90 else 'art2', a, 2.0, 1.60, 1.02, -0.047, glow=1.2)
            else: A.face('field', a - 0.80, 1.49, a + 0.80, 2.51, -0.0465, glow)
        m = (ys[0] + ys[-1]) / 2 * (1 if q == 90 else -1); A.lamp('panel', m, -0.35, 2.6, lm=530 * (ys[-1] - ys[0] + 1), k=3150, w=ys[-1] - ys[0] + 1, d=0.05, aim=(m, -1.6, 0.4))


def tower(K, T, white, line, chrome, **_):      # right of the way in a tower of pillows; behind the corner on the right shelves with linen
    x, y = 4.6, 2.55; A = At(K, x, y); A.box('foot', -0.42, -0.42, 0, 0.42, 0.42, 0.10, white, 0.004); [A.pipe('post', [(p, q, 0.10), (p, q, 1.72)], 0.012, chrome, 8, 1) for p in (-0.38, 0.38) for q in (-0.38, 0.38)]; [A.box('board', -0.40, -0.40, z - 0.02, 0.40, 0.40, z, white, 0.003, 0) for z in (0.62, 1.14, 1.72)]; K.block(x - 0.42, y - 0.42, x + 0.42, y + 0.42, 1.72); [L.goods(A, 'T0', -0.38, 0.38, -0.38, z, 0.76, 0.48, 'pillows') for z in (0.10, 0.62, 1.14)]; L.rack(A, 'T0', 0, -0.44, 1.0, 0.9)
    zs = [0.10, 0.52, 0.94, 1.36, 1.78]; S.bay(K, 'sn_bay', 1.2, 2.25, zs, white, white, deep=0.38, side=0.03, top=0.05, foot=0.10, led=line); B = At(K, (XR + XB) / 2, 6.83, 0); L.bays(B, 'sn_bay', -1.2, 2, 1.2, zs, 2.25, 'A', deep=0.38)


def measure(K, T, dark, black, white, chrome, f, **_):      # to the right behind the glass: a dark table with a screen, two chairs before it; there one pays as well
    S.desk(K, 5.6, 1.62, 7.1, 2.32, 0, dark, dark, black, tills=(6.2,), high=0.90, bag=None)
    A = At(K, 6.45, 5.25); A.box('table', -0.95, -0.42, 0.70, 0.95, 0.42, 0.745, dark, 0.005, 0); [A.box('leg', a, -0.38, 0, a + 0.05, 0.38, 0.70, dark, 0.004, 1) for a in (-0.90, 0.85)]; K.block(5.5, 4.83, 7.4, 5.67, 0.75); K.put('laptop', 6.2, 5.3, 0.746, h=180, solid=False)
    for a in (-0.4, 0.4): K.put('chair_velvet', 6.45 + a, 4.52, h=0); K.mark('seat', round(6.45 + a, 2), 4.52, 0.47, 0, sort='chair', at=[round(6.45 + a, 2), 3.9], plate=[round(6.45 + a, 2), 5.0])
    K.put('plant_rubber', 8.1, 1.2, h=20); K.put('plant_rubber', 11.0, 16.6, h=200)


def lamps(K, w, d, h, white, lens, **_):
    L.cans(K, [(x, 1.0) for x in (-7.4, -4.6, -1.8, 1.0, 3.8, 6.6)] + [(x, y) for y in (4.0, 7.4, 10.8, 14.0) for x in (-5.0, 5.4)] + [(x, 15.9) for x in (-6.4, -3.2, 0.0, 3.2, 6.4, 9.6)] + [(8.6, y) for y in (9.0, 12.2)], h, lm=1890, k=3100); S.spots(K, [(-1.1, WY - 2.4), (1.1, WY - 2.4)], h - 0.16, white, lm=1980, k=3050, deg=52, at=lambda x, y: (x * 0.6, WY - 0.6, 0.8)); K.lamp('panel', 1.0, 8.2, h - 0.4, lm=5720, k=3150, w=10.0, d=9.0)
