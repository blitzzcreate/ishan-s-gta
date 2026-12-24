# A showroom for cars in the mall, after its photograph: a polished gray floor, a black ceiling with fields of light hanging under it in rows, white walls with wide screens, white columns, and three cars turned toward the hall. The cars are of the game's own fleet:
# a mark says where each stands, and the page puts them there (87_stocked_home.js). At the side a long white table to choose a color at, and a wall with what one hangs in a garage.
import math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent)); import larder as L, parts as P, stores as S
from parts import At
s, ROOM = L.store('tesla', deep=20.5, h=4.55, seed=41, door=(-8.7, 8.7))
LOOKS = [dict(id='own', suits=['tesla'], art1='drive_home', art2='drive_road', art3='drive_night', art4='drive_coast', art5='drive_inside', art6='drive_red')]
CARS = [(-5.45, 7.2, 194, 'sedan', '#2b2e33'), (0.25, 7.6, 186, 'coupe', '#a3161d'), (5.85, 7.1, 172, 'suv', '#eceef0')]      # where they stand, which way they look


def build(K):
    w, d, h = s['w'] / 2, K.d, K.h; f = P.fixtures(K); T = At(K)
    m = dict(K=K, T=T, f=f, w=w, d=d, h=h, r=K.rnd, floor=K.paint('#706e6b', 0.10, coat=0.6), wall=K.paint('#f3f4f4', 0.6), black=K.paint('#101113', 0.7), white=K.paint('#f6f6f5', 0.35), red=K.paint('#c3121f', 0.4), gray=K.paint('#54585c', 0.45), steel=K.mat('steel_brushed'), oak=K.mat('wood_oak', tint='#c69a6c'), glow=K.glow('#ffffff', 5.0), line=K.glow('#ffffff', 6.0), dark=K.paint('#1c1d20', 0.3), glass=K.glass('#eef6f6'))
    for part in (shell, lights, cars, wall_left, wall_right, rear, choose): part(**m)
    L.ways(K, [(0, 0), (0, 2.4), (-1.62, 3.6), (-1.62, 11.4), (0.3, 11.4), (1.98, 11.4), (1.98, 3.6), (0, 2.4)], [(-1.62, 3.6), (-8.3, 3.6), (-8.3, 11.4), (-1.62, 11.4)], [(1.98, 3.6), (8.2, 3.2), (8.2, 11.4), (1.98, 11.4)], [(0.3, 11.4), (0.3, 12.3)], [(-8.3, 11.4), (-8.3, 16.6), (-3.0, 16.6)], [(1.98, 11.4), (4.5, 13.2), (6.2, 14.7)], staff=[(1.98, 11.4), (4.5, 13.2), (4.5, 17.2), (6.4, 17.2)])
    L.about(K, (-1.7, 6.4, 260), (2.0, 7.4, 280), (-8.4, 8.0, 100), (2.4, 4.0, 330)); K.mark('stand', 3.2, 5.2, 0, 220, role='clerk'); K.mark('stand', -1.7, 11.0, 0, 160, role='clerk'); K.mark('staff', 0, 0, 0, 0, top='#1b1c1f', legs='#1b1c1f'); P.tidy(K)
    K.cam('a', (0.4, 0.4, 1.62), (-0.6, 9.0, 1.1), 18); K.cam('b', (-8.6, 12.0, 1.62), (2.0, 5.0, 0.9), 18); K.cam('c', (8.6, 11.8, 1.62), (-3.0, 5.4, 0.9), 18); K.cam('d', (0.4, 11.0, 1.62), (-2.0, 19.0, 1.3), 19)


def shell(K, T, w, d, h, f, floor, wall, black, white, gray, **_):
    L.shell(K, s, floor, wall, black, skirt=gray, skirt_h=0.10); [L.column(K, x, y, 0.62, h, white, cap=False, panel=False) for x, y in ((-2.75, 5.6), (2.95, 9.7), (-2.75, 12.9))]; L.column(K, -6.05, 0.62, 0.60, h, K.mat('concrete_wall', tint='#b7ab9a'), cap=False, panel=False)      # (the foremost one, at the edge to the hall, was left as it was built)
    for y in (3.4, 9.2, 15.0): P.beam(K, -w, y - 0.15, w, y + 0.15, h - 0.34, h + 0.01, black, 0.004)
    for x in (-7.2, 7.2): L.tube(K, x, 0.8, x, d - 1.2, h - 0.42, 0.21, black, h)
    L.back_door(At(K, 0, d), f, w - 1.5, wall, white, z1=2.15); [P.camera(K, f, x, 1.0, h) for x in (-4.4, 4.4)]; P.smoke(K, f, 0, 5.8, h)


def lights(K, T, h, glow, black, **_):      # over every car a field of light as large as the car, slanted like a leaf in the wind, on thin wires under the black; small lamps between them for the paint to sparkle
    z = h - 0.46
    for x in (-5.5, 0.3, 6.0):
        P_ = [(x - 1.55, 5.2), (x + 0.55, 5.2), (x + 1.65, 9.6), (x - 0.45, 9.6)]; T.prism('case', 2, P_, z, z + 0.06, black, 0.004); T.quad('field', [(a, b, z - 0.001) for a, b in [(x + (p - x) * 0.965, 7.4 + (q - 7.4) * 0.975) for p, q in P_][::-1]], glow); [T.pipe('wire', [(a, b, z + 0.05), (a, b, h)], 0.003, black, 4, 1) for a, b in ((x - 1.2, 5.6), (x + 0.4, 5.6), (x + 1.3, 9.2), (x - 0.3, 9.2))]; K.lamp('panel', x, 7.4, z - 0.02, lm=18500, k=4000, w=2.2, d=4.2)
    S.lightbox(K, 0.2, 13.6, 4.6, 0.9, z, glow, black, lm=7070, k=3900, deep=0.05); S.lightbox(K, 5.6, 16.6, 3.0, 0.9, z, glow, black, lm=5980, k=3900, deep=0.05); S.lightbox(K, -5.8, 17.6, 3.0, 0.9, z, glow, black, lm=5980, k=3900, deep=0.05); S.spots(K, [(x, y) for y in (2.4, 7.8, 13.4) for x in (-8.0, -3.0, 2.9, 7.9)], h - 0.05, black, lm=2230, k=4000, deg=52); K.lamp('panel', 0, 8, h - 0.25, lm=4080, k=4000, w=12.0, d=9.0)


def cars(K, T, white, gray, **_):
    for i, (x, y, q, car, color) in enumerate(CARS): K.mark('car', x, y, 0, q, car=car, color=color, id='C%d' % i); K.solid.append(dict(box=[-1.0, -2.35, 1.0, 2.35, 1.5], x=x, y=y, h=q, z=0))
    n = P.own(K, 'tl_post', lambda A: (A.turn('foot', [[0.16, 0], [0.16, 0.012], [0.02, 0.018], [0.014, 0.98]], 0, 0, 0, white, 20), A.box('plate', -0.15, -0.012, 0.98, 0.15, 0.012, 1.19, white, 0.004), A.face('ink', -0.13, 1.0, 0.13, 1.17, -0.0125, gray)), solid=[[-0.16, -0.16, 0.16, 0.16, 1.2]])      # what a car is and what it costs, on a post beside it
    for x, y, q in ((-3.75, 4.7, 205), (1.22, 4.75, 185), (4.35, 4.45, 165)): K.put(n, x, y, h=q)


def screen(A, slot, a, c, W, H, black): A.box('screen', a - W / 2 - 0.02, -0.055, c - H / 2 - 0.02, a + W / 2 + 0.02, 0, c + H / 2 + 0.02, black, 0.004); A.pic(slot, a, c, W, H, -0.056, 0.25, glow=1.6)


def wall_left(K, w, black, white, red, gray, oak, line, steel, **_):      # screens as wide as a car, then what hangs in a garage: a charger with its cable, a battery as big as a door
    A = At(K, -w, 0, 90); screen(A, 'art1', 5.1, 1.92, 3.9, 1.95, black); A.box('field', 8.75, -0.03, 0.0, 11.15, 0, 2.9, black, 0.004); screen(A, 'art5', 2.10, 1.92, 1.95, 1.95, black); A.box('field', 7.16, -0.03, 0.0, 8.68, 0, 2.9, red, 0.004)
    for a in (9.35, 10.55): P.pillow(A, 'battery', a - 0.38, -0.20, 0.42, a + 0.38, -0.03, 1.56, white, 0.03, (0, 0, 0), (2, 2, 2)); A.box('light', a - 0.36, -0.203, 0.52, a - 0.352, -0.199, 1.46, line, 0)
    for a in (11.7, 12.4): A.box('charger', a - 0.075, -0.13, 1.05, a + 0.075, -0.03, 1.42, white, 0.02); A.pipe('cable', [(a, -0.10, 1.06), (a + 0.05, -0.13, 0.62), (a + 0.24, -0.13, 0.52), (a + 0.33, -0.12, 0.80), (a + 0.30, -0.08, 1.18)], 0.013, black, 7, 5); A.box('grip', a + 0.27, -0.12, 1.16, a + 0.33, -0.04, 1.30, black, 0.012)
    P.strip_light(A, 1.2, 8.3, -0.5, 3.6, lm=1140, k=3900, aim=24)


def wall_right(K, w, black, white, oak, line, **_):      # one more screen, and shelves with small things: caps, cups, a car as big as a hand
    A = At(K, w, 0, 270); screen(A, 'art2', -4.45, 1.92, 3.9, 1.95, black); screen(A, 'art6', -1.42, 1.92, 1.95, 1.95, black); screen(A, 'art5', -7.48, 1.92, 1.95, 1.95, black); S.bay(K, 'tl_bay', 1.5, 2.5, [0.62, 1.06, 1.50, 1.94], white, white, deep=0.34, side=0.03, top=0.05, foot=0.10, led=line, board=0.03); L.bays(A, 'tl_bay', -13.0, 3, 1.5, [0.62, 1.06, 1.50, 1.94], 2.5, 'A', deep=0.34)


def rear(K, T, w, d, h, black, white, red, oak, gray, f, **_):      # a white wall across, with two pictures to the front; behind it the corner where one signs
    T.box('wall', -7.0, 15.2, 0, 2.8, 15.42, 3.7, white, 0.003); K.block(-7.0, 15.2, 2.8, 15.42, 3.7); A = At(K, -2.1, 15.2); screen(A, 'art3', -2.40, 1.98, 4.3, 2.4, black); screen(A, 'art4', 2.40, 1.98, 4.3, 2.4, black)
    S.desk(K, 5.2, 16.0, 8.2, 16.7, 0, red, white, gray, tills=(6.4,), high=1.02, bag=None); L.queue(K, 6.4, 15.5, 0, 1)
    for x, q in ((-6.8, 120), (-4.9, 240)): K.put('chair_lounge', x, 18.2, h=q); K.mark('seat', x, 18.2, 0.42, q, sort='chair', at=[x, 17.4])
    K.put('table_side', -5.85, 18.5); K.put('plant_strelitzia', -8.9, 19.6, h=40); K.put('plant_strelitzia', 1.6, 13.9, h=120, s=0.9)


def choose(K, T, white, black, gray, oak, **_):      # a long table with stools, on it a screen, tiles in every color a car can have, a wheel
    t = P.own(K, 'tl_table', lambda A: (A.box('top', -1.5, -0.45, 0.92, 1.5, 0.45, 0.965, white, 0.006, 0), A.box('leg', -1.42, -0.40, 0, -1.34, 0.40, 0.92, white, 0.004, 1), A.box('leg', 1.34, -0.40, 0, 1.42, 0.40, 0.92, white, 0.004, 1)), solid=[[-1.5, -0.45, 1.5, 0.45, 0.97]]); x, y = 0.3, 13.6; K.put(t, x, y); A = At(K, x, y, 180, 0.966)
    B = A.at(-0.7, 0.05, 180); B.box('stand', -0.09, -0.02, 0, 0.09, 0.10, 0.012, gray, 0.003); B.box('stand', -0.015, 0.03, 0.01, 0.015, 0.05, 0.20, gray, 0.003); B.box('case', -0.30, -0.012, 0.12, 0.30, 0.010, 0.48, black, 0.004); B.pic('screen', 0, 0.30, 0.57, 0.33, -0.0125, 0.2, glow=1.6)
    for i, c in enumerate(('#eceef0', '#9ea3a8', '#2b2e33', '#0e0f11', '#a3161d', '#1d3f7a')): a = 0.05 + i * 0.20; A.box('tile', a - 0.085, -0.20, 0, a + 0.085, -0.03, 0.022, K.paint(c, 0.18, 0.35, coat=0.8), 0.008)
    for a in (-0.7, 0.35): K.put('stool_wire', x + a, y - 0.72, h=0, solid=False); K.mark('seat', x + a, y - 0.72, 0.75, 0, sort='bar', at=[x + a, y - 1.25])
