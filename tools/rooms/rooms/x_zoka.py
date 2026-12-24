# A true copy: Zoka Coffee in Kirkland, 129 Central Way, after photographs. A corner house: the door is in the cut corner between Lake Street (the room's front, y = 0) and Central Way, two bays of tall windows look to the one street, three
# to the other, each with a row of small panes above. One comes in at the corner. On the left the long black bar, clad in staggered strips of oak, bends once on its way into the room; behind it a wall of dark boards with the menu on
# rails, left of that shelves with plants, right of it a big old mirror in a wooden frame. In the middle the table everybody remembers: slabs of one tree on a piece of its trunk. The floor is split slate, the ceiling nearly black.
# The measures come from four photographs that agree within a few centimeters; only the far end (from y = 8.5 on) is shorter than in life, so that the neighbors in Central Way keep their places.
import math, random, sys
from pathlib import Path
from mathutils import Vector
sys.path.insert(0, str(Path(__file__).resolve().parent.parent)); import parts as P, wares as W_, fronts as S
from parts import At

T, H = 0.30, 4.45      # how thick the walls to the streets are; the ceiling
CX = 1.60      # the corner of the house in the room's x: Lake Street's wall ends there
N0, ND, NN = Vector((2.725 + CX, 1.818 - T)), Vector((0.17117, 0.98524)), Vector((-0.98524, 0.17117))      # the wall to Central Way: where it begins (outer face), which way it runs, which way is in
C0 = Vector((CX, -T)); CD = (N0 - C0).normalized(); CN = Vector((-CD.y, CD.x))      # the cut corner between the two
cw = lambda n, b=0.0: N0 + ND * n + NN * b      # n meters along Central Way, b behind the outer face
def cross(p, u, q, v): d = u.x * v.y - u.y * v.x; t = ((q.x - p.x) * v.y - (q.y - p.y) * v.x) / d; return p + u * t
K1, K2, K3 = cross(C0 + CN * T, CD, Vector((0, 0)), Vector((1, 0))), cross(C0 + CN * T, CD, cw(0, T), ND), cw(11.0, T); K4 = Vector((0.60, K3.y + (K3.x - 0.60) * 0.17374))      # the inner corners
B0, B1 = Vector((-5.72, 0.0)), Vector((-3.95, 7.34))      # the boards behind the bar
M1, O1 = Vector((-1.50, 8.56)), Vector((0.60, 8.50))      # the mirror hangs between B1 and M1, the poster between M1 and O1
R0, R1, R2 = Vector((-1.31, 1.40)), Vector((0.56, 4.68)), Vector((1.25, 8.30))      # the outer edge of the bar: from the till end to the bend, and on to the wall
DEEP = 0.78
SILL, HEAD, T0, T1 = 0.60, 2.65, 2.92, 3.95      # window, and the row of small panes over it
EB = ((-5.58, -2.48), (-1.74, 1.22)); NB = ((0.80, 3.75), (4.40, 8.20), (8.85, 10.80)); LONG = 11.25; DOOR = (0.708, 2.568)      # the bays; how far the house goes along Central Way; the door in the corner
cc = lambda a, b=0.0: C0 + CD * a + CN * b
GA, GB = cc(DOOR[0], T), cc(DOOR[1], T)
OUTLINE = [[round(v.x, 3), round(v.y, 3)] for v in (Vector((-5.88, 0)), K1, K2, K3, K4, O1, M1, B1 + Vector((-0.02, 0)), Vector((-5.72 + 0.241 * 2.9 - 0.16, 2.9)))]
ROOM = dict(w=11.84, d=13.55, h=H, seed=11, outline=OUTLINE, front=dict(glass=[EB[0][0], EB[1][1]], sill=SILL, head=HEAD, door=[round(GA.x, 3), round(GB.x, 3)], hinge='r', wall=T, own=True, leaves=2, at=dict(b='58598974', wall=2, s=round(90.1416 - CX, 3)),
    gate=dict(a=[round(GA.x, 3), round(GA.y, 3)], b=[round(GB.x, 3), round(GB.y, 3)]), cuts=[[2, round(90.1416 - CX - 6.03, 2), 90.15, 99], [3, 0, 3.3, 99], [4, 0, LONG, 99]],
    cut=[[round(-CN.x, 4), round(-CN.y, 4), round(-CN.dot(C0 + CN * T), 4)], [round(-NN.x, 4), round(-NN.y, 4), round(-NN.dot(cw(0, T)), 4)]]))
LOOKS = [dict(id='zoka', suits=['coffee_shop'], art1='mountain', art2='arcs', art3='lake', art4='photo_lake', nameBack='', nameInk='#f4efe4', letters=0)]

SIZES = dict(plant_strelitzia=(1.2, 1.2, 1.2), plant_trail=(0.33, 0.3, 0.62), plant_small_a=(0.22, 0.25, 0.21), plant_snake=(0.34, 0.33, 0.85), elephant_wood=(0.11, 0.06, 0.1), bust=(0.27, 0.3, 0.52), drip_stand=(0.46, 0.15, 0.3), kettle=(0.3, 0.16, 0.17), till=(0.34, 0.19, 0.23), card_reader=(0.07, 0.15, 0.04), coffee_grinder=(0.2, 0.25, 0.55))


def build(K):
    f = P.fixtures(K); wood = lambda t, r=1.0: K.mat('wood_oak', tint=t, rough=r)
    m = dict(K=K, f=f, rnd=K.rnd, wall=K.mat('plaster_smooth', tint='#f4f2ee', slot='wall'), trim=K.paint('#f1efea', 0.40, name='trim'), brown=K.paint('#33291f', 0.72, name='ceiling'), black=K.paint('#17171a', 0.45, name='black'), blackwood=K.mat('wood_oak', plain=1, tint='#19191b', rough=0.95, bump=0.7), oak=wood('#cf9455'), oak2=wood('#c08142'), oak3=wood('#dba76a'), rough=wood('#b98149', 1.15), steel=K.paint('#bcbfc1', 0.27, 1.0, name='steel_satin'), chrome=K.paint('#c9ccce', 0.16, 1.0, name='chrome'),
        slate=K.mat('tile_slate_rust', slot='floor'), tile=K.mat('tile_white'), white=K.paint('#eceae4', 0.35, name='white'), pot=K.paint('#efece4', 0.55, name='pot_white'), blue=K.paint('#1d5fa6', 0.22, coat=0.5, name='blue'), dark=K.paint('#101011', 0.8, name='dark'), brass=K.paint('#b58a45', 0.28, 1.0, name='brass'), gray=K.paint('#4b4d4f', 0.6, name='gray'), glass=K.glass('#f3f9f7', 0.0))
    m.update(FB=S.wall_at(K, R0, R1), FA=S.wall_at(K, R1, R2), BW=S.wall_at(K, B0, B1), MW=S.wall_at(K, B1, M1), OW=S.wall_at(K, M1, O1), XW=S.wall_at(K, O1, K4), RW=S.wall_at(K, K4, K3), AE=At(K, 0, -T, 180), AC=S.wall_at(K, C0, N0), AN=S.wall_at(K, N0, cw(LONG)))
    P.ghosts(K, SIZES); plants(K, m)
    for part in (shell, windows, street, boards, niche, bar, on_bar, behind, mirrors, slab, tables, rail, overhead): part(**m)
    ways(K); P.wear(K, 0.10); S.finish(K); P.tidy(K)
    # the spots the photographs were taken from: a: 03, b: 01, c: 02, e: the one toward the door
    K.cam('a', (-0.48, 0.43, 1.13), (0.779, 5.26, 0.888), 19.0); K.cam('b', (4.11, 7.11, 1.12), (-0.685, 5.69, 1.19), 28.3); K.cam('c', (3.09, 8.56, 1.54), (-1.16, 5.94, 1.24), 29); K.cam('e', (2.89, 12.12, 1.24), (2.63, 7.43, -0.455), 26.5)
    K.cam('s', (15.5, -13.5, 1.7), (1.8, 2.2, 2.9), 30); K.cam('t', (9.0, -6.2, 1.65), (2.4, 1.2, 2.2), 26); K.cam('u', (13.5, 6.5, 1.7), (4.0, 5.0, 2.6), 24); K.cam('v', (-2.0, -9.5, 1.7), (-1.5, 0, 2.7), 24)


# ------------------------------------------------------------------------- floor, ceiling, walls
def flat(K, name, pts, z, mat, up=True, along=None):      # a many-sided piece of floor; along: which way the long side of its tiles runs
    q = [(p[0], p[1], z) for p in pts]; o = K.add(name, q if up else q[::-1], [tuple(range(len(q)))], mat)
    if along:
        u = o.data.uv_layers['uv']; d = Vector(along).normalized()
        for l in o.data.loops: v = o.data.vertices[l.vertex_index].co; u.data[l.index].uv = (v.x * d.y - v.y * d.x, v.x * d.x + v.y * d.y)
    return o

def shell(K, wall, brown, slate, trim, black, gray, white, f, MW, OW, XW, RW, BW, **_):
    # the floor in squares, so that it can wear where people walk (as parts.wear does for a plain one)
    P_ = [Vector(p) for p in OUTLINE]; cell = 0.42; V, F, at = [], [], {}
    def cut(poly, n, d):      # what of a polygon lies on the inner side of a line
        out = []
        for i, a in enumerate(poly):
            b = poly[(i + 1) % len(poly)]; da, db = n.dot(a) - d, n.dot(b) - d
            if da <= 1e-6: out.append(a)
            if (da < -1e-6 and db > 1e-6) or (da > 1e-6 and db < -1e-6): out.append(a + (b - a) * (da / (da - db)))
        return out
    x0, y0 = -5.9, 0.0
    for i in range(29):
        for j in range(33):
            q = [Vector((x0 + cell * (i + a), y0 + cell * (j + b))) for a, b in ((0, 0), (1, 0), (1, 1), (0, 1))]
            for a, b in ((K1, K2), (K2, K3), (K3, K4)): n = Vector(((b - a).y, -(b - a).x)).normalized(); q = cut(q, n, n.dot(a)) if q else q
            if len(q) < 3: continue
            ix = []
            for v in q: key = (round(v.x, 3), round(v.y, 3)); ix.append(at.setdefault(key, len(at)))
            F.append(tuple(ix))
    o = K.add('floor', [(x, y, 0) for x, y in at], F, slate); u = o.data.uv_layers['uv']; d = ND
    for l in o.data.loops: v = o.data.vertices[l.vertex_index].co; u.data[l.index].uv = (v.x * d.y - v.y * d.x, v.x * d.x + v.y * d.y)
    K.kept['floor'] = o; flat(K, 'ceil', [(-5.95, 0), K1, K2, K3, K4, (0.55, 13.4), (-5.95, 13.4)], H, brown, False)
    skirt = K.paint('#26262a', 0.5, name='skirt')
    P.wall(MW, 'wall_m', 0, MW.long, H, wall, solid=False); P.wall(OW, 'wall_o', 0, OW.long, H, wall, solid=False); P.wall(XW, 'wall_x', 0, XW.long, H, wall, solid=False); P.wall(RW, 'wall_r', 0, RW.long, H, wall, z0=1.12, solid=False); P.wall(RW, 'wainscot', 0, RW.long, 1.12, gray, solid=False); RW.box('cap', 0, -0.02, 1.12, RW.long, 0, 1.15, gray, 0.004)
    [P.along(A, 'skirt', a, b, 0, P.SKIRT, skirt) for A, a, b in ((XW, 0, 1.88), (XW, 2.82, XW.long), (RW, 0, RW.long))]
    K.wall([tuple(GB), tuple(K2), tuple(K3), tuple(K4), tuple(O1), tuple(M1), tuple(B1), (B0.x, 0), tuple(K1), tuple(GA)])
    P.door(XW, 1.95, 2.75, 2.05, K.paint('#4a3a30', 0.4, name='door_in'), f['steel'], trim, b=-0.05); XW.box('sign', 2.25, -0.062, 1.55, 2.45, -0.052, 1.68, black, 0.002); P.exit_sign(XW, f, 3.7, 2.5); P.outlet(RW, f, 1.0); P.thermostat(OW, f, 2.05, 1.45)


def windows(K, wall, trim, white, black, f, AE, AC, AN, **_):      # the walls to the two streets as one sees them from inside, and the windows in them
    cream, tan = K.paint('#f2f0ea', 0.45, name='frame_out'), K.mat('out_stucco', tint='#b5a68f'); K.kept['tan'], K.kept['cream'] = tan, cream; deep = (0.05, 0.05, cream)
    for A, bays, a0, a1, name in ((AE, EB, -5.88, K1.x, 'e'), (AN, NB, 0.13, 11.0, 'n')):
        I = S.inner(A, T); holes = [(-b, -a, z0, z1) for a, b in bays for z0, z1 in ((SILL, HEAD), (T0, T1))]; P.wall(I, 'wall_' + name, -a1, -a0, H, wall, holes, solid=False)
        for i, (a, b) in enumerate(bays):
            wide = b - a > 3.5; narrow = b - a < 2.2; n = 8 if wide else 4 if narrow else 6; cols = [0.75 * 0.5, 0.75] if wide else 1 if narrow else 2
            S.bay(A, a, b, SILL, HEAD, T, 0.14, cols, 1, cream, trim, tan, wall, sill=deep, frame=0.055, bar=0.07, case=0.07, stool=0.05)
            S.bay(A, a, b, T0, T1, T, 0.14, 1 if narrow else 2, 1, cream, trim, tan, wall, sill=None, frame=0.05, bar=0.075, case=0.07); S.thins(A, a, b, T0, T1, [j / n for j in range(1, n) if narrow or j != n // 2], T, 0.14, cream, trim, frame=0.05)
        q = [-5.88 if name == 'e' else 0.13] + [v for b in bays for v in b] + [a1]
        for l, r in zip(q[2::2], q[3::2]): I.box('pilaster', -(l + r) / 2 - 0.17, -0.07, 0, -(l + r) / 2 + 0.17, 0, H - 0.30, trim, 0.006, caps=(0, 0)) if r - l > 0.4 and r < a1 - 0.1 else None
        I.prism('bulkhead', 0, [(-0.24, H), (-0.24, H - 0.26), (-0.215, H - 0.29), (-0.03, H - 0.29), (0, H - 0.33), (0.02, H - 0.33), (0.02, H)], -a1, -a0, trim, 0.006); P.along(I, 'skirt', -a1, -a0, 0, P.SKIRT, trim)
    # the side door to Central Way takes the last quarter of the second bay; it is not in use
    a, b = NB[1][0] + (NB[1][1] - NB[1][0]) * 0.75 + 0.035, NB[1][1] - 0.055; I = S.inner(AN, T)
    with S.Out(K): AN.box('door', a, 0.10, 0.02, a + 0.09, 0.135, 2.12, cream, 0.004); AN.box('door', b - 0.09, 0.10, 0.02, b, 0.135, 2.12, cream, 0.004); AN.box('door', a + 0.09, 0.10, 2.0, b - 0.09, 0.135, 2.12, cream, 0.004); AN.box('door', a + 0.09, 0.10, 0.02, b - 0.09, 0.135, 0.62, cream, 0.004); AN.pipe('pull', [(a + 0.05, 0.05, 0.95), (a + 0.05, 0.05, 1.3)], 0.011, f['steel'], 8, 1); AN.box('kick', a - 0.03, 0.02, 0, b + 0.03, 0.14, 0.03, K.paint('#8d8a84', 0.5, name='sill_stone'), 0.004)
    I.box('door', -b, 0.0, 0.0, -a, 0.045, SILL, trim, 0.004); [I.box('door', -q - 0.09, 0.115, SILL, -q, 0.155, 2.12, trim, 0.004) for q in (a, b - 0.09)]; I.box('door', -b + 0.09, 0.115, 2.0, -a - 0.09, 0.155, 2.12, trim, 0.004); I.pipe('bar', [(-b + 0.1, -0.03, 0.98), (-a - 0.1, -0.03, 0.98)], 0.014, f['steel'], 8, 1); I.box('closer', -b + 0.12, 0.07, 2.13, -b + 0.42, 0.13, 2.19, f['steel'], 0.006)
    # the corner: door and one wide pane over it, pilasters where the walls meet
    I = S.inner(AC, T); a0, a1 = DOOR; P.wall(I, 'wall_c', -3.147, -0.091, H, wall, [(-a1, -a0, 0, 2.60), (-a1, -a0, T0, T1)], solid=False); S.bay(AC, a0, a1, T0, T1, T, 0.14, 1, 1, cream, trim, tan, wall, frame=0.05, case=0.07); S.thins(AC, a0, a1, T0, T1, [0.25, 0.5, 0.75], T, 0.14, cream, trim, frame=0.05)
    walnut, gold = K.paint('#3a2519', 0.38, coat=0.2, name='walnut'), K.paint('#d49a35', 0.42, coat=0.25, name='gold_paint'); wd = 0.075
    with S.Out(K):
        for x0, x1, z0, z1 in ((a0, a0 + wd, 0, 2.60), (a1 - wd, a1, 0, 2.60), (a0 + wd, a1 - wd, 2.60 - wd, 2.60)): AC.box('frame', x0, 0.06, z0, x1, 0.18, z1, gold, 0.004)
        AC.box('saddle', a0, 0.02, 0, a1, 0.24, 0.014, K.paint('#9b9d9e', 0.4, 1.0, name='saddle'), 0.004)
        for x, d in ((a0, 1), (a1, -1)): AC.quad('reveal', [(x, 0, 0), (x, 0.06, 0), (x, 0.06, 2.6), (x, 0, 2.6)][::d], tan)
        AC.quad('reveal', [(a0, 0, 2.6), (a0, 0.06, 2.6), (a1, 0.06, 2.6), (a1, 0, 2.6)], tan)
    for x0, x1, z0, z1 in ((-a0 - wd, -a0, 0, 2.60), (-a1, -a1 + wd, 0, 2.60), (-a1 + wd, -a0 - wd, 2.60 - wd, 2.60)): I.box('frame', x0, 0.0, z0, x1, 0.115, z1, walnut, 0.004)
    I.mold('casing', [(-a0, 0, 0), (-a0, 0, 2.6), (-a1, 0, 2.6), (-a1, 0, 0)], (0, -1, 0), [[-s, t] for s, t in ((0, 0), (0, 0.018), (0.09, 0.018), (0.1, 0.01), (0.1, 0))], walnut)
    S.leaves(AC, a0 + wd, a1 - wd, 2.60 - wd, 0.15, gold, walnut, K.paint('#2a2724', 0.35, 0.8, name='iron'), True, 0.115, 0.52, 0.12, 0.17, pull='thumb', panel=True)
    g = dict(a=I.xy(-a1 + 0.1, -0.012), b=I.xy(-a0 - 0.1, -0.012), z0=0.55, z1=2.42); K.kept['panes'].append(g)
    [I.box('pilaster', x - 0.13, -0.07, 0, x + 0.13, 0, H - 0.30, trim, 0.006, caps=(0, 0)) for x in (-0.29, -2.96)]; I.prism('bulkhead', 0, [(-0.24, H), (-0.24, H - 0.26), (-0.215, H - 0.29), (-0.03, H - 0.29), (0, H - 0.33), (0.02, H - 0.33), (0.02, H)], -3.25, 0.01, trim, 0.006)
    P.exit_sign(I, f, -1.64, 2.79); K.put('chalkboard_easel', 0.75, 0.42, h=20, solid=True) if 0 else None; I.box('mat', -a1 - 0.05, -1.25, 0, -a0 + 0.05, -0.08, 0.009, K.paint('#1c1c1d', 0.95, name='mat'), 0.004)
    # a landscape between the first two bays, a small framed sheet at the other pillar (pictures of our own)
    I = S.inner(AN, T); P.board(I, 'art3', -4.075, 1.72, 0.62, 0.50, K.paint('#d8d2c4', 0.6, name='canvas'), b=-0.07, frame=0.012, deep=0.03)


# ------------------------------------------------------------------------- what stands in the street
def street(K, AE, AC, AN, f, black, rnd, **_):
    tan, cream = K.kept['tan'], K.kept['cream']; base = K.mat('out_stucco', tint='#7d7468'); ledge = K.paint('#8f8371', 0.6, name='ledge'); cap = K.paint('#4c4a47', 0.5, 0.3, name='coping'); clay = [K.paint(c, 0.82, name='clay') for c in ('#8a4a38', '#7a3f31', '#97563f', '#6b392e', '#a3664a', '#59332b')]; TOP, Z1 = 6.55, 5.02
    with S.Out(K):
        for A, a0, a1, bays in ((AE, -6.03, CX, EB), (AC, 0, AC.long, None), (AN, 0, LONG, NB)):
            holes = [(a, b, z0, z1) for a, b in bays for z0, z1 in ((SILL, HEAD), (T0, T1))] if bays else [(*DOOR, 0, 2.60), (*DOOR, T0, T1)]
            if bays is NB: holes[2:3] = [(NB[1][0], NB[1][0] + 0.75 * 3.8 + 0.035, SILL, HEAD), (NB[1][0] + 0.75 * 3.8 + 0.035, NB[1][1], 0, HEAD)]
            P.wall(A, 'wall', a0, a1, Z1, tan, holes, solid=False)
            # a base of its own color under the windows, and the piers a little proud of the wall
            for l, r in ([(a0, a1)] if bays else [(a0, DOOR[0]), (DOOR[1], a1)]) if bays is not NB else [(0, NB[1][0] + 2.885), (NB[1][1], LONG)]: A.box('base', l, -0.025, 0, r, 0, 0.24, base, 0.008, caps=(0, 1))
            q = [a0] + [v for b in (bays or (DOOR,)) for v in b] + [a1]
            for l, r in zip(q[::2], q[1::2]):
                if r - l > 0.3: A.box('pier', l + (0.05 if l > a0 else 0), -0.045, 0.24, r - (0.05 if r < a1 else 0), 0, Z1 - 0.30, tan, 0.012, caps=(0, 0)); A.box('foot', l + (0.03 if l > a0 else 0), -0.07, 0, r - (0.03 if r < a1 else 0), 0, 0.30, base, 0.012); A.box('neck', l + (0.03 if l > a0 else 0), -0.075, Z1 - 0.62, r - (0.03 if r < a1 else 0), 0, Z1 - 0.54, ledge, 0.012)
            A.box('beam', a0, -0.03, 2.71, a1, 0, 2.86, cream, 0.008) if bays else None
        # the ledge the tiles stand on, all round the corner, the strip of clay tiles, and what closes it above
        L = [(-6.03, -T), tuple(C0), tuple(N0), tuple(cw(LONG))]; way = [(x, y, 0) for x, y in L][::-1]; Z = At(K); prof = [(0, -0.34), (0.05, -0.34), (0.06, -0.30), (0.06, -0.20), (0.12, -0.13), (0.20, -0.09), (0.30, -0.06), (0.34, -0.05), (0.34, 0.0), (0.30, 0.02), (-0.10, 0.06)]
        Z.mold('ledge', [(x, y, Z1) for x, y, _ in way], (0, 0, 1), [(-o, u) for o, u in prof], ledge, smooth=25)
        t1, t2 = math.tan(math.acos(max(-1, min(1, Vector((1, 0)).dot(CD)))) / 2), math.tan(math.acos(max(-1, min(1, CD.dot(ND)))) / 2); e, back, zt = 0.32, 0.62, TOP - 0.12      # (the tangents of half the turns at the two corners)
        for A, a0, a1, s0, s1 in ((AE, -6.03, CX, 0, t1), (AC, 0, AC.long, t1, t2), (AN, 0, LONG, t2, 0)): S.roof(A, a0 - e * s0, a1 + e * s1, -e, Z1 + 0.05, back, zt, clay, rows=4, rnd=rnd, skew=(s0, s1)); A.quad('under', [(a0 - e * s0, -e, Z1 + 0.035), (a1 + e * s1, -e, Z1 + 0.035), (a1 - back * s1, back, zt - 0.02), (a0 + back * s0, back, zt - 0.02)], K.paint('#3c2a24', 0.9, name='under_tiles'))
        inn = lambda d: [(-6.03, -T + d), tuple(cross(C0 + CN * d, CD, Vector((0, -T + d)), Vector((1, 0)))), tuple(cross(C0 + CN * d, CD, cw(0, d), ND)), tuple(cw(LONG, d))]
        for d, u in ((0, 0), ): # hips where the strip turns
            for p, q in ((0, 1), (1, 2)):
                lo, hi = [Vector((*inn(v)[p + 1], z)) for v, z in ((-e + 0.02, Z1 + 0.12), (back, zt + 0.07))]; n = 5
                for i in range(n): a, b = lo.lerp(hi, i / n), lo.lerp(hi, (i + 1.12) / n); Z.pipe('hip', [a, b], [0.095, 0.08], clay[(i * 2 + p) % 5], 10, 1)
        Z.mold('coping', [(x, y, TOP) for x, y in inn(back)[::-1]], (0, 0, 1), [(-o, u) for o, u in ((0.06, -0.16), (0.08, -0.14), (0.08, 0.0), (0.05, 0.03), (-0.30, 0.03), (-0.30, -0.16))], cap, smooth=20)
        for p, n in (((-6.03, -T), 1), (tuple(cw(LONG)), 0)):      # its two ends: a plain wall in the shape of the strip
            v = Vector(p); w = Vector((0, 1)) if n else NN; q = [(-0.30, Z1), (0.9, Z1), (0.9, TOP + 0.03), (back - 0.02, TOP + 0.03), (-0.30, Z1 + 0.12)]; V = [(*(v + w * o), z) for o, z in q]; Z.mesh('end', V, [tuple(range(5))[::1 if n else -1]], tan); Z.mesh('end', [(*(v + w * o), z) for o, z in ((-0.3, Z1), (0.9, Z1), (0.9, TOP + 0.03), (back - 0.02, TOP + 0.03), (-0.3, Z1 + 0.12))], [tuple(range(5))[::-1 if n else 1]], tan)
        # cast iron ornaments on the piers
        orn = K.paint('#3d3631', 0.55, 0.6, name='iron_old')
        for A, a in ((AE, -2.11), (AE, -5.82), (AN, 4.075), (AN, 8.525), (AN, 11.03)): ornament(A.at(a, -0.045, 180, 3.42), orn)
        sign(K, AC, cream, f)
        # small lamps that light the name
        for a in (0.62, 2.656): AC.pipe('arm', [(a, 0, 4.92), (a, -0.18, 5.0), (a, -0.40, 4.98), (a, -0.46, 4.88)], 0.012, black, 8, 4); AC.turn('hood', [[0.085, -0.10], [0.075, -0.06], [0.04, -0.01], [0.014, 0.02]], a, -0.46, 4.90, black, 16); AC.turn('bulb', [[0.0, -0.085], [0.03, -0.075], [0.03, -0.04]], a, -0.46, 4.90, K.glow('#ffe2b4', 5), 10)
        # the house number over the door
        AC.box('plate', 1.50, -0.012, 2.655, 1.776, 0, 2.785, black, 0.003); S.letters(AC, '129', 1.638, 2.69, 0.065, cream, 'mont_700', 0.006, 0.05, b=-0.012, res=2)
    # tables along Central Way, a bowl for the dogs, two pots at the door
    for n, k in ((2.2, 1), (6.0, 2), (9.9, 3)):
        p = cw(n, -0.62); hh = 68 + 10 + rnd.uniform(-6, 6); K.put('table_bistro', p.x, p.y, -0.16 + 0.0, h=hh, part='front', s=0.74); [K.put('chair_bistro', *(cw(n + s * 0.62, -0.62 + rnd.uniform(-0.05, 0.05))), -0.16, h=math.degrees(math.atan2(ND.x, ND.y)) + (180 if s > 0 else 0) + rnd.uniform(-12, 12), part='front') for s in (-1, 1)]
    for a in (0.30, 2.98): q = C0 + CD * a - CN * 0.30; K.put('plant_rubber' if a < 1 else 'plant_olive', q.x, q.y, -0.16, h=rnd.uniform(0, 360), s=0.95, part='front')

def ornament(A, m):      # a small cartouche, .28 x .5 m
    A.turn('rose', [[0.0, 0.055], [0.022, 0.05], [0.03, 0.034], [0.05, 0.036], [0.062, 0.026], [0.066, 0.012], [0.095, 0.016], [0.105, 0.0]], 0, 0, 0, m, 20, 1)
    for s in (1, -1):
        A.turn('tip', [[0.0, 0.03], [0.02, 0.026], [0.036, 0.012], [0.042, 0.0]], 0, 0, s * 0.135, m, 12, 1); A.turn('tip', [[0.0, 0.022], [0.014, 0.018], [0.024, 0.0]], 0, 0, s * 0.205, m, 10, 1)
        for d in (1, -1): A.pipe('leaf', [(d * 0.04, -0.012, s * 0.20), (d * 0.085, -0.02, s * 0.165), (d * 0.10, -0.018, s * 0.11), (d * 0.075, -0.014, s * 0.085)], [0.008, 0.016, 0.014, 0.006], m, 6, 3); A.pipe('leaf', [(d * 0.10, -0.012, s * 0.05), (d * 0.135, -0.016, s * 0.03), (d * 0.128, -0.012, 0)], [0.012, 0.014, 0.006], m, 6, 3)
    A.pipe('drop', [(0, -0.01, -0.22), (0, -0.012, -0.27), (0, -0.004, -0.31)], [0.012, 0.008, 0.002], m, 6, 2)

def sign(K, A, cream, f):      # the name in an arch over the door: letters on a board that is cut round the same way
    blue, edge = K.paint('#2a5b84', 0.42, coat=0.2, name='sign_blue'), K.paint('#1c3d59', 0.45, name='sign_edge'); a, r, th, y, n = 1.638, 2.35, 0.62, 4.07, 28; R = r; w = 1.18; c = y + 0.10 - math.sqrt(R * R - w * w)      # (a, c): the middle of the circles
    lo = [(a + R * math.sin(t), c + R * math.cos(t)) for t in [math.asin(w / R) * (2 * i / n - 1) for i in range(n + 1)]]; hi = [(a + (R + th) * math.sin(t), c + (R + th) * math.cos(t)) for t in [math.asin(w / R) * (2 * i / n - 1) for i in range(n + 1)]]
    A.prism('board', 1, lo + hi[::-1], -0.10, -0.045, blue, 0.004); A.mold('rim', [(x, -0.10, z) for x, z in lo + hi[::-1]], (0, -1, 0), [(0.0, 0.0), (0.0, 0.016), (0.022, 0.016), (0.022, 0.0)], cream, closed=True)
    S.letters(A, 'ZOKA COFFEE', a, c + R + 0.185, 0.25, cream, 'mont_700', 0.03, 0.10, arc=R + 0.185, b=-0.10, side=edge, wide=2.1)


# ------------------------------------------------------------------------- behind the bar
PLANK = ('#a08274', '#8d7062', '#b3978a', '#7d6256', '#bfa597', '#8a736a')
def boards(K, BW, black, wall, oak, white, tile, rnd, **_):      # dark boards, each a little different, up to the ceiling; under them white tiles; the menu stands on them in small letters on rails
    mats = [K.mat('wood_walnut', tint=c, rough=1.15, turn=90) for c in PLANK]; L = BW.long; hi, foot, A0 = 3.10, 1.70, 2.99; BW.face('behind', 0, foot, L, H, 0.012, black)
    z = foot; h = 0.0905
    while z < H - 0.01:
        a = 0.0 if z >= hi - 0.05 else A0; z1 = min(H, z + h)
        while a < L - 0.01: w = rnd.choice((0.45, 0.6, 0.75, 0.9, 1.2)) * rnd.uniform(0.9, 1.1); a1 = L if L - a - w < 0.25 else a + w; BW.box('board', a + 0.0008, rnd.uniform(-0.004, 0.0), z + 0.0008, a1 - 0.0008, 0.012, z1 - 0.0008, rnd.choice(mats), 0.0012, 0, caps=(0, 0)); a = a1
        z = z1
    for q in ((0, hi - 0.06, A0, hi - 0.05), (A0 - 0.012, foot, A0, hi - 0.05), (A0, foot - 0.012, L, foot)): BW.box('edge', q[0], -0.004, q[1], q[2], 0.16, q[3], black, 0.002)
    BW.face('tiles', A0, 0.9, L, foot, 0.0, tile); BW.box('end', L - 0.004, -0.004, foot, L + 0.004, 0.014, H, black, 0.001)
    rows = menu(); lamp = K.paint('#efece6', 0.5, name='letters'); rail = K.mat('wood_oak', tint='#c08a58')
    for (a0, a1), (head, lines) in zip(((3.13, 4.47), (4.72, 6.03), (6.20, 7.50)), rows):
        S.letters(BW, head, a0 + 0.01 + 0.30 * len(head) / 8, 3.215, 0.105, lamp, 'inter_700', 0.012, 0.0, b=-0.004, res=2)
        for i in range(12): z = 3.06 - i * 0.108; BW.box('rail', a0, -0.024, z - 0.012, a1, 0, z, rail, 0.0015, 0)
    letter_tiles(K, BW, rows)

def menu():      # what is on the wall: real drinks, set anew in our own words and order
    return [('Espresso', ['DOPPIO', 'MACCHIATO', 'CORTADO', 'CAPPUCCINO', 'LATTE', 'MOCHA', 'PISTACHIO LATTE', 'LAVENDER LATTE', 'AMERICANO', 'EXTRA SHOT']), ('Coffee + Chai', ['DRIP COFFEE', 'POUR OVER', 'CAFE AU LAIT', 'CHAI LATTE', 'DIRTY CHAI', 'MATCHA', 'HOT CHOCOLATE', 'LOOSE LEAF TEA']), ('Cold', ['COLD BREW', 'ICED LATTE', 'ICED CHAI', 'ICED MATCHA', 'LEMONADE', 'ICED TEA', 'OAT OR ALMOND MILK', 'BEANS BY THE BAG'])]

def letter_tiles(K, BW, rows):      # one picture with all the lines of the menu, white tiles with black letters, cut out round each word
    m = letter_mat(K, rows);
    for ci, ((a0, a1), (head, lines)) in enumerate(zip(((3.13, 4.47), (4.72, 6.03), (6.20, 7.50)), rows)):
        for i, t in enumerate(lines): z = 3.06 - (i + 1 + (i > 5)) * 0.108; u0, v0, u1, v1, w = K.kept['tiles_uv'][ci, i]; h = 0.062; BW.quad('tiles', [(a0 + 0.08, -0.018, z), (a0 + 0.08 + w * h, -0.018, z), (a0 + 0.08 + w * h, -0.013, z + h), (a0 + 0.08, -0.013, z + h)], m, uv=[(u0, v0), (u1, v0), (u1, v1), (u0, v1)])

def letter_mat(K, rows):
    import bpy, json, kit
    from PIL import Image, ImageDraw, ImageFont
    d = kit.LIB / 'src' / 'twins'; d.mkdir(parents=True, exist_ok=True); f = d / 'zoka_letters.png'; px = 40; W, Hh = 1024, 1024; im = Image.new('RGBA', (W, Hh), (236, 233, 226, 0)); g = ImageDraw.Draw(im); face = ImageFont.truetype(str(kit.LIB / 'src/type/inter_700.ttf'), 30); x = y = 2; uv = {}; step = 25
    for ci, (_, lines) in enumerate(rows):
        for i, t in enumerate(lines):
            w = len(t) * step
            if x + w > W - 4: x, y = 2, y + px + 4
            for j, ch in enumerate(t):
                if ch != ' ': g.rectangle([x + j * step, y, x + j * step + step - 2, y + px - 1], fill=(238, 235, 228, 255)); b = g.textbbox((0, 0), ch, font=face); g.text((x + j * step + (step - 2 - b[2] + b[0]) / 2 - b[0], y + (px - b[3] + b[1]) / 2 - b[1]), ch, font=face, fill=(34, 32, 31, 255))
            uv[ci, i] = (x / W, 1 - (y + px) / Hh, (x + w) / W, 1 - y / Hh, w / px); x += w + 12
    im.save(f); K.kept['tiles_uv'] = uv; return own_picture(K, 'letters', f, 0.55, cut=True)

def own_picture(K, name, file, rough=0.6, cut=False):      # a picture of the room's own as a material, laid out by the given corners (0..1)
    import bpy, json
    m = bpy.data.materials.new(name); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; b = N['Principled BSDF']; t = N.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(str(file), check_existing=False); u = N.new('ShaderNodeUVMap'); u.uv_map = 'uv'; L.new(u.outputs[0], t.inputs[0]); L.new(t.outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = rough
    if cut: L.new(t.outputs['Alpha'], b.inputs['Alpha'])
    m['room'] = json.dumps(dict(own=str(file), rough=rough, size=1, **(dict(cut=1) if cut else {}))); return m


def plants(K, m):      # the pots and plants of the house, each made once
    potw = m['pot']; P.own(K, 'z_pot_white', lambda A: pot(A, potw)); P.own(K, 'z_vines', lambda A: vines(A, 5)); P.own(K, 'z_vines_long', lambda A: vines(A, 9, 11, 1.25)); P.own(K, 'z_vines_short', lambda A: vines(A, 14, 9, 0.42)); P.own(K, 'z_snake', lambda A: snake(A, 3)); P.own(K, 'z_pothos', lambda A: pothos(A, 5)); P.own(K, 'z_fern', lambda A: fronds(A, 11, 46, 0.16, 0.30, 0.016, '#5c8a3c'))


def niche(K, BW, wall, white, oak, oak2, oak3, black, rnd, f, **_):      # the white corner between the boards and the window: live-edge shelves with plants, a green board to write on
    b = 0.16; A0 = 2.99; hi = 3.05; BW.face('niche', -0.2, 0, A0, hi, b, wall); BW.quad('soffit', [(0, 0.0, hi), (0, b, hi), (A0, b, hi), (A0, 0, hi)], wall); BW.quad('cheek', [(A0, b, 0.9), (A0, 0, 0.9), (A0, 0, hi), (A0, b, hi)][::-1], wall)
    def live(a0, a1, z, deep, m, th=0.045):      # a shelf sawn from a tree: its front edge as it grew
        n = max(4, round((a1 - a0) / 0.12)); ph = rnd.uniform(0, 6); e = [(a0 + (a1 - a0) * i / n, b - deep - 0.018 * math.sin(i * 0.9 + ph) - 0.012 * math.sin(i * 2.3 + ph)) for i in range(n + 1)]; q = [(a0, b)] + e + [(a1, b)]
        V = [(x, y, z) for x, y in q] + [(x, y + (0.014 if 0 < i <= n + 1 else 0), z - th) for i, (x, y) in enumerate(q)]; k = len(q); BW.mesh('shelf', V, [tuple(range(k)), tuple(reversed(range(k, 2 * k)))] + [(i, i + 1, k + i + 1, k + i)[::-1] for i in range(k - 1)], m, grain=0, smooth=True, sharp=30)
    live(0.38, 1.80, 2.73, 0.24, oak2); live(1.70, 2.94, 2.76, 0.22, oak3); [live(0.40, 1.16, z, 0.20, m) for z, m in ((2.31, oak3), (1.94, oak2), (1.57, oak3))]; [live(2.36, 2.95, z, 0.20, m) for z, m in ((2.31, oak2), (1.94, oak3), (1.57, oak2))]
    BW.box('green', 1.30, b - 0.025, 1.18, 2.24, b, 2.42, K.mat('chalkboard', tint='#5f8a86'), 0.003)
    y = b - 0.11; w = lambda n, a, z, h=0, s=1.0, **t: BW.put(n, a, y + rnd.uniform(-0.015, 0.02), z, h, s, solid=False, **t)
    for n, a, z, h, s in (('plant_small_b', 0.62, 2.73, 20, 0.8), ('elephant_wood', 1.05, 2.73, 30, 1.9), ('plant_small_e', 1.42, 2.73, 60, 0.9), ('elephant_wood', 1.98, 2.76, 330, 2.5), ('plant_small_d', 2.35, 2.76, 100, 0.8), ('w_jar_b', 2.62, 2.76, 0, 1.0), ('w_jar', 2.80, 2.76, 0, 0.9), ('z_vines', 0.66, 2.31, 176, 0.78), ('plant_small_e', 1.02, 2.31, 40, 0.9), ('z_vines_short', 0.98, 1.94, 190, 0.7), ('plant_small_c', 0.58, 1.94, 0, 0.9), ('z_vines_short', 0.62, 1.57, 170, 0.75), ('plant_small_a', 1.02, 1.57, 90, 1.0),
        ('z_vines_long', 2.70, 2.31, 184, 0.80), ('books_stack', 2.55, 1.94, 170, 0.9), ('z_vines_short', 2.84, 1.94, 178, 0.7), ('z_vines_short', 2.48, 1.57, 182, 0.7), ('w_mug', 2.76, 1.57, 60, 1.0), ('w_mug', 2.86, 1.57, 100, 1.0)):
        if n[:7] == 'z_vines': w('z_pot_white', a, z, 0, s)
        if n[:2] == 'w_': n = W_.name(K, n[2:])
        w(n, a, z, h, s)
    # a low cupboard under it, with the brewers and the bins for beans
    P.cabinet(BW.at(0, b - 0.60, 180), 0.12, 2.94, 0, 0.90, 0.60, black, f['steel'], [(0.7, 'pair'), (0.7, 'pair'), (0.7, 'pair'), (0.7, 'pair')], toe_mat=black); BW.box('top', 0.10, b - 0.63, 0.90, 2.99, b, 0.93, black, 0.004); BW.block(0.1, b - 0.6, 3.0, b, 0.93)
    for n, a, h in (('coffee_brewer', 0.45, 180), ('coffee_brewer', 0.75, 180), ('w_paper_cups', 1.10, 0), ('w_paper_cups', 1.32, 20), ('jar_beans', 1.62, 0), ('jar_beans', 1.80, 0), ('syrup_bottles', 2.30, 180), ('w_paper_cups', 2.75, 10)): BW.put(W_.name(K, n[2:]) if n[:2] == 'w_' else n, a, b - 0.30, 0.932, h, solid=False)


def strip_front(K, A, L, mats, rnd, first=True, whole=False):      # strips of oak on black, staggered like the lines of a letter
    for i in range(7):
        z1 = 0.876 - i * 0.095; a = 0.0 if first and i in (0, 3) else rnd.uniform(0.0, 0.5)
        if whole and i == 0: A.box('strip', 0, -0.022, z1 - 0.07, L * 0.62, 0, z1, mats[0], 0.003, 0); A.box('strip', L * 0.62 + 0.001, -0.022, z1 - 0.07, L, 0, z1, mats[2], 0.003, 0); continue
        while a < L - 0.12:
            w = rnd.choice((0.38, 0.7, 1.05, 1.5, 2.0, 2.6)) * rnd.uniform(0.85, 1.15); a1 = min(L - (0 if rnd.random() < 0.6 else 0.05), a + w)
            if L - a1 < 0.2: a1 = L
            A.box('strip', a, -0.022, z1 - 0.07, a1, 0, z1, rnd.choice(mats), 0.003, 0); a = a1 + rnd.choice((0.12, 0.2, 0.34, 0.5)) * rnd.uniform(0.9, 1.2)

def bar(K, FA, FB, black, steel, chrome, oak, oak2, oak3, white, dark, wall, rnd, **_):
    import mathutils
    nA, nB = Vector((-(R2 - R1).normalized().y, (R2 - R1).normalized().x)), Vector((-(R1 - R0).normalized().y, (R1 - R0).normalized().x)); uA, uB = (R2 - R1).normalized(), (R1 - R0).normalized(); bend = lambda d: cross(R0 + nB * d, uB, R1 + nA * d, uA)
    def ring(d0, d1): return [R0 + nB * d0, bend(d0), R2 + nA * d0, R2 + nA * d1, bend(d1), R0 + nB * d1]      # the bar seen from above, from d0 behind its front edge to d1
    def prism(name, d0, d1, z0, z1, m, e=0.004): q = ring(d0, d1); At(K).prism(name, 2, [tuple(v) for v in q], z0, z1, m, e)
    prism('body', 0.03, DEEP - 0.05, 0.0, 0.885, black, 0.002); prism('top', -0.028, DEEP, 0.888, 0.922, black, 0.004)
    # the middle of the top is steel, let in flush with a lip in front
    a0, a1 = 0.85, FA.long - 0.55; FA.box('steel', a0, -0.034, 0.884, a1, DEEP - 0.1, 0.9245, steel, 0.003, 0)
    A, B = FA.at(0, 0.03), FB.at(0, 0.03); strip_front(K, A, FA.long, [oak, oak2, oak3], rnd); strip_front(K, B, FB.long, [oak2, oak, oak3], rnd, True, True)
    FA.box('perch', 0.35, -0.10, 0.55, 1.62, 0.03, 0.60, black, 0.004); FB.box('perch', 0.0, -0.085, 0.655, FB.long - 0.45, 0.03, 0.695, black, 0.004); FB.box('lip', 0.0, -0.090, 0.682, FB.long - 0.45, -0.081, 0.698, steel, 0.001)
    for d, h in ((R0, 0),): FB.box('end', -0.002, 0.03, 0, 0.012, DEEP - 0.05, 0.885, black, 0.002)
    # solid: four boxes that follow the bend
    for A, l in ((FA, FA.long), (FB, FB.long)): A.block(0, -0.03, l, DEEP, 0.92)
    # its far end leans on a white pier with a plaster head on it
    q = At(K, 0.70, 8.38, 180 - 1.6); q.box('pier', -0.60, -0.14, 0, 0.60, 0.14, 1.40, wall, 0.006); q.put('bust', -0.30, 0.0, 1.40, 150, 0.95, solid=False); q.block(-0.60, -0.14, 0.60, 0.14, 1.4)


def machine(A, steel, chrome, black, dark, blue, white):      # a big machine with its round steel back to the guests: 1.04 m wide, 0.52 high, rounded sides of chrome
    w, d = 0.46, 0.27; prof = [(-d + 0.05, 0.10), (-d - 0.005, 0.15), (-d - 0.03, 0.22), (-d - 0.032, 0.29), (-d - 0.01, 0.36), (-d + 0.04, 0.42), (-d + 0.10, 0.45), (0.16, 0.45), (0.22, 0.42), (0.24, 0.36), (0.20, 0.30), (0.10, 0.26), (0.10, 0.10)]
    A.prism('body', 0, prof, -w, w, steel, 0.004, None)
    for s in (-1, 1):
        q = [(y * 1.10 - 0.005, 0.085 + (z - 0.10) * 1.10) for y, z in prof[:11]] + [(0.24, 0.24), (0.21, 0.085)]; A.prism('side', 0, q, s * w, s * (w + 0.055), chrome, 0.010); A.turn('boss', [[0.0, 0.0], [0.05, 0.0], [0.06, 0.008], [0.055, 0.02], [0.0, 0.026]] if s > 0 else [[0.0, -0.026], [0.055, -0.02], [0.06, -0.008], [0.05, 0.0], [0.0, 0.0]], s * (w + 0.055), -0.02, 0.27, black, 18, 0)
        for y in (-0.19, 0.20): A.turn('foot', [[0.03, 0], [0.034, 0.01], [0.022, 0.03], [0.022, 0.10]], s * (w - 0.05), y, 0, black, 12)
    A.box('tray', -w + 0.01, -0.22, 0.055, w - 0.01, 0.30, 0.10, steel, 0.006, 0); A.box('grate', -w + 0.03, 0.08, 0.10, w - 0.03, 0.29, 0.106, dark, 0.001); A.box('lip', -w, -0.325, 0.070, w, -0.30, 0.095, chrome, 0.005)
    for y in (-0.215, 0.19): A.pipe('rail', [(-w + 0.01, y, 0.452), (-w + 0.01, y, 0.51), (w - 0.01, y, 0.51), (w - 0.01, y, 0.452)], 0.006, chrome, 8, 1)
    A.box('plate', -w, -0.23, 0.45, w, 0.20, 0.456, steel, 0.002, 0)
    for x in (-0.22, 0.22): A.turn('group', [[0.0, 0.17], [0.036, 0.17], [0.038, 0.20], [0.044, 0.21], [0.044, 0.255], [0.03, 0.27]], x, 0.17, 0, chrome, 18); A.pipe('handle', [(x, 0.21, 0.185), (x, 0.30, 0.18), (x, 0.36, 0.172)], [0.012, 0.014, 0.017], black, 8, 2)
    for x in (-0.42, 0.42): A.pipe('wand', [(x, 0.22, 0.30), (x, 0.30, 0.27), (x, 0.30, 0.13)], 0.006, chrome, 8, 3)

def tumblers(A, m, n, tall=True):      # paper cups in one another, mouth down
    q = [[0.0375, 0.0]]; [q.extend(([0.0425, i * 0.0125 + 0.001], [0.0425, i * 0.0125 + 0.007], [0.0395, i * 0.0125 + 0.0085])) for i in range(n)]; t = n * 0.0125; A.turn('cups', q[1:] + [[0.0395, t], [0.030, t + 0.092], [0.0265, t + 0.093], [0.0, t + 0.090]], 0, 0, 0, m, 14, smooth=30)

def cup_blue(A, m, drink=None, saucer=True):      # the wide blue cups of the house
    z = 0.014 if saucer else 0
    if saucer: A.turn('saucer', [[0.0, 0.003], [0.032, 0.003], [0.06, 0.011], [0.076, 0.019], [0.0765, 0.0205], [0.06, 0.0150], [0.036, 0.009], [0.0, 0.0085]], 0, 0, 0, m, 22)
    A.turn('cup', [[0.0, 0.0], [0.022, 0.0], [0.024, 0.004], [0.036, 0.018], [0.045, 0.040], [0.0475, 0.060], [0.0462, 0.0605], [0.043, 0.042], [0.034, 0.021], [0.0, 0.012]], 0, 0, z, m, 20); A.pipe('ear', [(0.044, 0, z + 0.050), (0.066, 0, z + 0.052), (0.071, 0, z + 0.034), (0.042, 0, z + 0.024)], 0.0045, m, 6, 3)
    if drink: A.turn('coffee', [[0.0, 0.0515], [0.0448, 0.0510]][::-1], 0, 0, z, drink, 18); A.turn('leaf', [[0.0, 0.0519], [0.022, 0.0517]][::-1], 0.002, 0.004, z, A.K.paint('#e9d3ae', 0.5, name='milk'), 12)

def pot(A, m, r=0.10, h=0.17, dish=None):      # a pot a little wider above, with earth in it
    A.turn('pot', [[0.0, 0.0], [r * 0.72, 0.0], [r * 0.75, 0.005], [r, h * 0.86], [r * 1.07, h * 0.87], [r * 1.09, h], [r * 0.98, h], [r * 0.94, h * 0.86]], 0, 0, 0, m, 24); A.turn('earth', [[0.0, h * 0.87], [r * 0.95, h * 0.86]][::-1], 0, 0, 0, A.K.paint('#2e231b', 0.95, name='earth'), 16)
    if dish: A.turn('dish', [[0.0, 0.0], [r * 1.1, 0.0], [r * 1.35, 0.018], [r * 1.38, 0.026], [r * 1.28, 0.026], [r * 1.05, 0.008], [0.0, 0.008]], 0, 0, -0.008, dish, 24)

def snake(A, seed=1, n=17, high=0.36, wide=0.042, spread=0.11, z=0.14):      # sansevieria: stiff leaves, dark bands and a pale edge, leaning out a little
    K = A.K; r = random.Random(seed); leaf, edge = K.paint('#3f6242', 0.40, name='leaf_snake'), K.paint('#7d9058', 0.45, name='leaf_edge')
    for i in range(n):
        t = TAU_ * i / n + r.uniform(-0.3, 0.3); q = spread * math.sqrt(r.uniform(0.02, 1)) ; hh = high * r.uniform(0.55, 1.05) * (1.15 - 0.4 * q / spread); lean = r.uniform(0.15, 0.85) * (0.4 + q / spread); w = wide * r.uniform(0.8, 1.15); c, s = math.cos(t), math.sin(t); tw = t + math.pi / 2 + r.uniform(-0.6, 0.6); tx, ty = math.cos(tw), math.sin(tw); V, F, G = [], [], []; m = 6
        for j in range(m + 1):
            u = j / m; ww = w * (0.55 + 1.1 * u) * (1 - u ** 3.2) if u < 1 else 0.0006; ww = max(ww, 0.0006) * (0.9 if u < 0.2 else 1); out = q + lean * hh * u ** 1.7; X, Y, Z_ = c * out, s * out, z + hh * u * (1 - 0.12 * lean * u); fold = 0.22 * ww
            for k in (-1, -0.82, 0, 0.82, 1): V.append((X + tx * ww * k - c * fold * (1 - abs(k)) * -1, Y + ty * ww * k + s * fold * (1 - abs(k)), Z_))
        for j in range(m):
            for k in range(4): (G if k in (0, 3) else F).append((j * 5 + k, j * 5 + k + 1, j * 5 + 6 + k, j * 5 + 5 + k))
        two = lambda L: L + [f[::-1] for f in L]; A.mesh('leaf', V, two(F), leaf, smooth=True, sharp=80); A.mesh('leaf', V, two(G), edge, smooth=True, sharp=80)
TAU_ = math.pi * 2

def pothos(A, seed=1, n=46, r0=0.11, z=0.17, trail=0.16, size=0.052):      # a bushy pot plant: heart-shaped leaves on thin stalks, some hanging over the rim
    K = A.K; r = random.Random(seed); greens = [K.paint(c, 0.34, name='leaf_pothos') for c in ('#4f8a33', '#6aa43e', '#3f7430', '#83b94e')]; B = {i: ([], []) for i in range(4)}
    for i in range(n):
        t = r.uniform(0, TAU_); u = i / n; q = r0 * (0.35 + 1.25 * math.sqrt(r.random())); up = z + 0.20 * (1 - (q / (r0 * 1.7)) ** 2) * r.uniform(0.5, 1.15) + 0.02;
        if u > 0.72: q = r0 * r.uniform(1.15, 1.6); up = z - trail * r.uniform(0.0, 1.0)
        s = size * r.uniform(0.7, 1.25); c, d = math.cos(t), math.sin(t); tilt = r.uniform(-0.2, 0.9) + (0.7 if u > 0.72 else 0); turn = r.uniform(-0.7, 0.7); f = Vector((c * math.cos(tilt), d * math.cos(tilt), -math.sin(tilt))); side = Vector((-d, c, 0)); side = (side + Vector((0, 0, turn * 0.5))).normalized(); nn = side.cross(f).normalized(); nn = nn if nn.z > 0 else -nn; o = Vector((c * q, d * q, up)); V, F = B[r.randrange(4)]; k = len(V)
        for a, b, h in ((0, 0, 0), (-0.55, 0.30, 0.10), (-0.62, 0.75, 0.06), (-0.36, 1.25, -0.02), (0, 1.75, -0.16), (0.36, 1.25, -0.02), (0.62, 0.75, 0.06), (0.55, 0.30, 0.10), (0, 0.72, -0.04)): p = o + side * (a * s) + f * (b * s) + nn * (h * s); V.append(tuple(p))
        F += [(k + 8, k + j, k + j % 8 + 1) if j < 8 else (k + 8, k + 7, k) for j in range(0, 0)] + [(k + 8, k + j, k + (j + 1) % 8) for j in range(8)] + [(k + 8, k + (j + 1) % 8, k + j) for j in range(8)]
        if i % 3 == 0: A.pipe('stalk', [(c * r0 * 0.3, d * r0 * 0.3, z - 0.02), (c * q * 0.75, d * q * 0.75, max(up, z) + 0.02), tuple(o)], 0.0018, greens[2], 4, 2)
    for i, (V, F) in B.items(): F and A.mesh('leaf', V, F, greens[i], smooth=True, sharp=80)

def vines(A, seed=1, n=9, long=0.9, z=0.17, r0=0.10, size=0.050, side=True):      # an old pothos: a thick head of leaves, and vines that hang down in front (toward -y) and to the sides, leaf after leaf
    pothos(A, seed, 40, r0, z, 0.08, size * 1.05); K = A.K; r = random.Random(seed + 50); greens = [K.paint(c, 0.34, name='leaf_pothos') for c in ('#4f8a33', '#6aa43e', '#3f7430', '#83b94e')]; B = {i: ([], []) for i in range(4)}
    for i in range(n):
        t = -math.pi / 2 + (r.uniform(-1.25, 1.25) if side else r.uniform(-0.6, 0.6)); c, d = math.cos(t), math.sin(t); L = long * r.uniform(0.35, 1.05); q0 = r0 * r.uniform(1.15, 1.6); pts = [(c * r0 * 0.5, d * r0 * 0.5, z + 0.02), (c * r0 * 1.05, d * r0 * 1.05, z + 0.035), (c * q0, d * q0, z - 0.05)]; x, y, k = c * q0, d * q0, z - 0.05; m = max(3, round(L / 0.055))
        for j in range(m):
            x += r.uniform(-0.012, 0.012); y += r.uniform(-0.007, 0.005); k -= L / m; pts.append((x, y, k)); s = size * r.uniform(0.75, 1.2) * (1 - 0.35 * j / m); a = -math.pi / 2 + r.uniform(-1.3, 1.3) + (0.5 if j % 2 else -0.5); f = Vector((math.cos(a) * 0.75, math.sin(a) * 0.75, -0.62)).normalized(); w = Vector((-math.sin(a), math.cos(a), r.uniform(-0.25, 0.25))).normalized(); nn = w.cross(f).normalized(); nn = nn if nn.y < 0 else -nn; o = Vector((x, y, k)); V, F = B[r.randrange(4)]; e = len(V)
            for u, v, h in ((0, 0.12, 0), (-0.55, 0.30, 0.10), (-0.62, 0.75, 0.06), (-0.36, 1.25, -0.02), (0, 1.75, -0.16), (0.36, 1.25, -0.02), (0.62, 0.75, 0.06), (0.55, 0.30, 0.10), (0, 0.72, -0.04)): p = o + w * (u * s) + f * (v * s) + nn * (h * s); V.append((p.x, min(p.y, -r0 * 0.75) if side else p.y, p.z))
            F += [(e + 8, e + g, e + (g + 1) % 8) for g in range(8)] + [(e + 8, e + (g + 1) % 8, e + g) for g in range(8)]
        A.pipe('vine', pts[::2] + ([pts[-1]] if len(pts) % 2 == 0 else []), 0.0019, greens[2], 4, 1)
    for i, (V, F) in B.items(): F and A.mesh('leaf', V, F, greens[i], smooth=True, sharp=80)

def fronds(A, seed=1, n=26, z=0.15, long=0.34, wide=0.021, green='#3c6d35'):      # long narrow leaves in a fountain (dracaena, spider plant)
    K = A.K; r = random.Random(seed); m1, V, F = K.paint(green, 0.4, name='leaf_frond'), [], []
    for i in range(n):
        t = TAU_ * i / n * 2.4 + r.uniform(-0.3, 0.3); L = long * r.uniform(0.7, 1.1); rise = r.uniform(0.25, 1.15); c, s = math.cos(t), math.sin(t); k = len(V); m = 6
        for j in range(m + 1): u = j / m; x = L * u * math.cos(rise) * (1 + 0.15 * u); y = z + L * (math.sin(rise) * u - 0.85 * u * u * math.cos(rise) * 0.9); w = wide * (0.4 + 1.2 * u) * (1 - u) ** 0.5 + 0.0008; V += [(c * x - s * w, s * x + c * w, y), (c * x, s * x, y - w * 0.35), (c * x + s * w, s * x - c * w, y)]
        for j in range(m): a = k + 3 * j; F += [(a, a + 1, a + 4, a + 3), (a + 1, a + 2, a + 5, a + 4), (a + 3, a + 4, a + 1, a), (a + 4, a + 5, a + 2, a + 1)]
    A.mesh('leaf', V, F, m1, smooth=True, sharp=80)


def on_bar(K, FA, FB, steel, chrome, black, dark, blue, white, pot_=None, oak=None, oak2=None, glass=None, rnd=None, brass=None, gray=None, f=None, **m):
    potw, clay = m['pot'], K.paint('#a8573a', 0.75, name='clay_pot'); z = 0.9225; own = lambda n, g: P.own(K, 'z_' + n, g)
    mach = own('machine', lambda A: machine(A, steel, chrome, black, dark, blue, white)); FA.put(mach, 2.02, 0.36, z, 180, solid=False); K.mark('steam', *FA.xy(2.2, 0.6), z + 0.25)
    b_cup, b_dry = own('cup', lambda A: cup_blue(A, blue, K.paint('#a86f3c', 0.4, name='crema'))), own('cup_dry', lambda A: cup_blue(A, blue, None, False)); w_dry = W_.name(K, 'cup_dry')
    for i in range(7): FA.put(b_dry if i % 3 else w_dry, 1.64 + i * 0.125, 0.22 + rnd.uniform(-0.02, 0.02), z + 0.457, rnd.uniform(0, 360), 1.0 if i % 3 else 1.1, solid=False); FA.put(w_dry if i % 2 else b_dry, 1.67 + i * 0.118, 0.40, z + 0.457, rnd.uniform(0, 360), solid=False)
    s_blue, s_white = own('stack_blue', lambda A: tumblers(A, blue, 15)), own('stack_white', lambda A: tumblers(A, K.paint('#efece5', 0.6, name='paper_cup'), 18)); [FA.put(s_blue if i else s_white, 2.42 + i * 0.09, 0.30, z + 0.457, 0, 0.72, solid=False) for i in range(2)]
    [FA.put('coffee_grinder', a, 0.40, z, 180 + rnd.uniform(-3, 3), 1.08, solid=False) for a in (1.12, 1.38)]
    pt = own('pot_white', lambda A: pot(A, potw)); green = own('pot_green', lambda A: pot(A, K.paint('#1f4a40', 0.3, coat=0.4, name='pot_green'), 0.11, 0.18)); sn, po, vi, fe, dr = 'z_snake', 'z_pothos', 'z_vines_short', 'z_fern', own('dracaena', lambda A: fronds(A, 7, 34, 0.42, 0.40, 0.024)); stem = own('stem', lambda A: A.pipe('stem', [(0, 0, 0.13), (0.006, 0, 0.3), (0, 0.004, 0.44)], 0.011, K.paint('#6b5a43', 0.8, name='stem'), 8, 3))
    def plant(A, what, a, b, p=pt, s=1.0, h=0, z0=z, t=1.0): A.put(p, a, b, z0, h, s, solid=False); A.put(what, a, b, z0, h, s * t, solid=False)
    plant(FA, vi, 0.70, 0.17, s=1.25, h=172); plant(FA, sn, 0.22, 0.42, s=1.1, t=1.45); plant(FA, fe, 1.72, 0.10, s=0.62); plant(FA, vi, 3.52, 0.58, s=0.9, h=215); plant(FA, sn, 3.00, 0.50, s=0.8, h=70); plant(FA, sn, 2.72, 0.20, s=0.98, h=140, t=0.95); plant(FB, dr, 2.62, 0.52, green, 1.0); FB.put(stem, 2.62, 0.52, z, 0, solid=False)
    # the till at the bend, what one reads while one waits, and the pastries behind their glass
    FB.put('till', 3.20, 0.34, z, 0, solid=False); FB.put('card_reader', 3.02, 0.13, z, 176, solid=False); FB.put('tip_jar', 2.80, 0.18, z, 0, solid=False)
    card = own('stand_card', lambda A: (A.prism('card', 0, [(-0.05, 0), (0.0, 0.16), (0.05, 0)], -0.055, 0.055, K.paint('#f0ede6', 0.7, name='card'), 0.001), A.face('ink', -0.035, 0.03, 0.035, 0.11, -0.0512, K.paint('#4a4a4a', 0.8, name='ink')) if 0 else None)); FB.put(card, 3.50, 0.16, z, 170, solid=False); FA.put(card, 0.46, 0.14, z, 188, solid=False)
    bd = own('chalk_sign', lambda A: (A.prism('back', 0, [(0.0, 0.0), (0.012, 0.0), (0.112, 0.30), (0.10, 0.304)], -0.11, 0.11, black, 0.002), A.quad('slot_list', [(-0.092, -0.001 + 0.006, 0.02), (0.092, 0.005, 0.02), (0.092, 0.095, 0.29), (-0.092, 0.095, 0.29)], K.slot('list', 0.184, 0.285), uv=[(0, 0), (1, 0), (1, 1), (0, 1)]))); FB.put(bd, 3.62, 0.36, z, 200, solid=False)
    FA.put(own('jug_white', lambda A: (A.turn('jug', [[0.0, 0.0], [0.052, 0.0], [0.055, 0.005], [0.055, 0.17], [0.045, 0.20], [0.046, 0.215], [0.0, 0.22]], 0, 0, 0, white, 20), A.pipe('ear', [(0.05, 0, 0.17), (0.09, 0, 0.165), (0.09, 0, 0.08), (0.053, 0, 0.06)], 0.007, white, 8, 3), A.pipe('spout', [(-0.045, 0, 0.19), (-0.07, 0, 0.215)], 0.014, white, 8, 1))), 3.46, 0.20, z, 20, solid=False)
    box = own('napkin_box', lambda A: (A.box('box', -0.09, -0.07, 0, 0.09, 0.07, 0.15, oak, 0.004, 0), A.box('paper', -0.075, -0.055, 0.15, 0.075, 0.055, 0.162, white, 0.004), A.face('card', -0.05, 0.03, 0.05, 0.12, -0.0712, white))); FA.put(box, 1.28, 0.10, z, 184, solid=False)
    fr = own('frame_sign', lambda A: (A.prism('back', 0, [(0.0, 0.0), (0.02, 0.0), (0.10, 0.22), (0.082, 0.226)], -0.13, 0.13, oak2, 0.003), A.quad('ink', [(-0.11, 0.004, 0.02), (0.11, 0.004, 0.02), (0.11, 0.074, 0.21), (-0.11, 0.074, 0.21)], K.mat('chalkboard')))); FA.put(fr, 3.24, 0.18, z, 168, solid=False)
    FA.put('drip_stand', 2.98, 0.66, z, 0, solid=False); FA.put('kettle', 3.28, 0.60, z, 120, solid=False); FA.put(b_cup, 2.98, 0.22, z, 30, solid=False); FA.put('straws', 2.56, 0.12, z, 0, 1.0, solid=False); FA.put('vase_small', 2.53, 0.30, z, 0, solid=False); FA.put('napkins', 1.52, 0.12, z, 10, solid=False)
    post = own('guard_post', lambda A: (A.box('post', -0.022, -0.012, 0, 0.022, 0.012, 0.62, white, 0.003), A.box('foot', -0.045, -0.035, 0, 0.045, 0.035, 0.008, white, 0.002)))
    for a in (0.10, 1.18, 2.26): FB.put(post, a, 0.07, z, 180, solid=False)
    for a in (0.12, 1.20): FB.face('guard', a + 0.022, z + 0.05, a + 1.036, z + 0.60, 0.07, glass)
    plate = own('board_oak', lambda A: A.box('board', -0.20, -0.13, 0, 0.20, 0.13, 0.016, oak2, 0.005, 0)); tag = own('tag', lambda A: A.prism('tag', 0, [(0, 0), (0.02, 0), (0.004, 0.075), (0.0, 0.075)], -0.04, 0.04, K.paint('#caa27a', 0.8, name='kraft'), 0.0006))
    for a, n, c in ((0.36, 'croissant', 7), (0.82, 'muffin', 8), (1.42, 'cookie', 9), (1.90, 'roll', 6)):
        FB.put(plate, a, 0.32, z, 180, solid=False); FB.put(tag, a - 0.12, 0.165, z + 0.0, 180 + rnd.uniform(-8, 8), solid=False)
        for i in range(c): v = FB.p(a - 0.13 + (i % 3) * 0.125 + rnd.uniform(-0.012, 0.012), 0.255 + (i // 3 % 2) * 0.125 + rnd.uniform(-0.01, 0.01), z + 0.016 + (0.035 if i > 5 else 0)); W_.put(K, n, v.x, v.y, v.z, rnd.uniform(0, 360))
    [FB.put(s_blue if i % 2 else s_white, 2.36 + i * 0.105, 0.60, z, 0, solid=False) for i in range(3)]; FB.put('stack_lids', 2.42, 0.42, z, 0, solid=False)
    v = FB.p(3.20, -0.46); K.mark('order', v.x, v.y, 0.92, FB.deg(0), at=FB.xy(2.96, 0.14)); [K.mark('idle', *q, 0, h, role='queue', n=i) for i, (q, h) in enumerate((((0.95, 3.55), 250), ((1.55, 2.62), 215), ((1.95, 1.75), 200)))]; K.mark('idle', 1.55, 7.35, 0, 262, role='bar')
    a, b = FB.xy(3.1, DEEP + 0.42), FA.xy(2.05, DEEP + 0.42); K.mark('stand', a[0], a[1], 0, FB.deg(180), role='cashier'); K.mark('stand', b[0], b[1], 0, FA.deg(180), role='barista'); c = FA.xy(2.9, DEEP + 1.3); K.mark('stand', c[0], c[1], 0, 285, role='barista')


def behind(K, BW, black, steel, chrome, white, f, rnd, dark, wall, **_):      # the working side: cupboards along the boards, a sink, brewers, shelves for cups
    C = BW.at(0, -0.62); P.cabinet(C, 3.05, 7.45, 0, 0.90, 0.62, black, f['steel'], [(0.7, 'pair'), (0.62, 'drawers'), (0.75, 'pair'), (0.62, 'drawers'), (0.9, 'pair'), (0.7, 'steel')], toe_mat=dark); C.box('top', 3.03, -0.03, 0.90, 7.47, 0.62, 0.93, steel, 0.004, 0); C.block(3.05, 0, 7.45, 0.62, 0.93)
    for n, a, b, h, s in (('coffee_brewer', 3.45, 0.32, 0, 1), ('coffee_brewer', 3.75, 0.32, 0, 1), ('stack_paper_cups', 4.20, 0.34, 0, 1), ('jar_beans', 4.62, 0.40, 0, 1), ('jar_beans', 4.78, 0.40, 0, 1), ('blender', 5.15, 0.34, 0, 1), ('blender', 5.45, 0.34, 0, 1), ('stack_cups', 5.95, 0.36, 0, 1), ('syrup_bottles', 6.45, 0.44, 0, 1), ('containers', 7.05, 0.34, 0, 0.9), ('milk_jug', 6.80, 0.20, 30, 1), ('milk_jug', 6.68, 0.26, 130, 1)): C.put(n, a, b, 0.932, h, s, solid=False)
    BW.box('dispenser', 5.62, -0.10, 1.28, 5.86, 0, 1.62, white, 0.008); P.outlet(BW, f, 4.45, 1.18); P.outlet(BW, f, 6.2, 1.18)
    K.put('bin_kitchen', -2.55, 6.6, h=60); K.put('fridge_glass', -4.0 + 0.75, 7.55, h=150, s=0.98) if 0 else None
    at = At(K); at.box('mat', -0.2, 0, 0, 0.2, 0.01, 0.001, dark, 0) if 0 else None


# ------------------------------------------------------------------------- the big mirrors, the pictures, the shelves on the wall beside the bar
def framed(K, A, a0, a1, z0, z1, rough, wide=0.15, lean=0.0, old=True):      # a wall mirror in raw oak: the frame, and the old glass in squares with small buttons
    d = 0.055; p = [(a1, -d, z0), (a1, -d, z1), (a0, -d, z1), (a0, -d, z0)]
    for q in ((a0, z0, a1, z0 + wide), (a0, z1 - wide, a1, z1), (a0, z0 + wide, a0 + wide, z1 - wide), (a1 - wide, z0 + wide, a1, z1 - wide)): A.box('oak', q[0], -d, q[1], q[2], 0, q[3], rough, 0.004, 0 if q[2] - q[0] > q[3] - q[1] else 2)
    x0, x1, y0, y1 = a0 + wide, a1 - wide, z0 + wide, z1 - wide; m = ((a0 + a1) / 2, (z0 + z1) / 2); v = A.p(m[0], -0.03, m[1]); K.mark('mirror', v.x, v.y, v.z, A.deg(180), w=round(x1 - x0, 3), hh=round(y1 - y0, 3)); A.face('glass', x0, y0, x1, y1, -0.028, K.paint('#8e9596', 0.12, 1.0, name='mirror'))
    if old:
        n, k = 3, 3; line, pin = K.paint('#3c3f40', 0.5, name='seam'), K.paint('#1b1b1c', 0.4, 0.5, name='pin')
        for i in range(1, n): x = x0 + (x1 - x0) * i / n; A.box('seam', x - 0.0015, -0.0305, y0, x + 0.0015, -0.028, y1, line, 0)
        for j in range(1, k): z = y0 + (y1 - y0) * j / k; A.box('seam', x0, -0.0305, z - 0.0015, x1, -0.028, z + 0.0015, line, 0)
        for i in range(1, n):
            for j in range(1, k): A.turn('pin', [[0.0, 0.008], [0.009, 0.005], [0.011, 0.0]], x0 + (x1 - x0) * i / n, -0.030, y0 + (y1 - y0) * j / k, pin, 10, 1)

def mirrors(K, MW, OW, RW, XW, rough, oak, oak2, black, white, rnd, f, **m):
    framed(K, MW, 0.52, 2.32, 1.70, 3.52, rough); hexa = P.own(K, 'z_hex', lambda A: A.prism('hex', 1, [(0.105 * math.cos(math.radians(60 * i)), 0.105 * math.sin(math.radians(60 * i))) for i in range(6)], -0.022, 0, black, 0.002))
    for a, z in ((2.48, 1.56), (2.642, 1.467), (2.48, 1.374), (2.642, 1.28)): MW.put(hexa, a, 0, z, 180, solid=False)
    P.board(MW, 'art5', 0.34, 1.52, 0.22, 0.28, white, frame=0.006, deep=0.008); P.cabinet(MW.at(0, -0.5), 0.35, 2.55, 0, 0.90, 0.5, black, f['steel'], [(0.8, 'pair'), (0.6, 'drawers'), (0.8, 'pair')], toe_mat=black); MW.box('top', 0.32, -0.53, 0.90, 2.58, 0, 0.93, black, 0.004); MW.block(0.35, -0.5, 2.55, 0, 0.93); MW.put('microwave', 0.8, -0.3, 0.93, 180, 0.6, solid=False); MW.put('coffee_grinder', 1.5, -0.25, 0.93, 180, solid=False); MW.put('containers', 2.2, -0.25, 0.93, 180, 0.8, solid=False)
    P.board(OW, 'art1', 0.79, 2.595, 1.2, 0.9, black, frame=0.006, deep=0.03)
    for i, z in enumerate((3.47, 3.08, 2.68, 2.24, 1.80)): OW.box('shelf', 1.46, -0.22, z - 0.06, 2.24, 0, z, (oak, oak2)[i % 2], 0.004, 0)
    for n, a, z, h, s in (('z_vines_long', 1.68, 2.24, 182, 1.0), ('z_vines_long', 2.04, 2.24, 170, 1.12), ('z_vines', 1.86, 1.80, 186, 0.9), ('jug', 1.68, 2.68, 200, 0.75), ('w_mug', 1.90, 2.68, 60, 1.2), ('w_mug', 2.02, 2.68, 20, 1.2), ('w_bag', 2.13, 2.68, 180, 1), ('z_vines_short', 1.64, 3.08, 175, 0.8), ('w_bag', 1.88, 3.08, 175, 1.1), ('w_bag', 2.0, 3.08, 184, 1.1), ('w_bag', 2.12, 3.08, 180, 1.1), ('plant_small_b', 1.75, 3.47, 30, 1.0), ('w_jar', 2.02, 3.47, 0, 1.1)):
        if n[:7] == 'z_vines': OW.put('z_pot_white', a, -0.11, z, 0, s, solid=False)
        OW.put(W_.name(K, n[2:]) if n[:2] == 'w_' else n, a, -0.11, z, h, s, solid=False)
    # the far wall: a wide mirror, and four sheets of one landscape beside it
    L = RW.long; framed(K, RW, 0.55, 2.85, 1.38, 2.78, rough, 0.13); P.board(RW, 'art4', 3.62, 2.10, 1.10, 1.62, black, frame=0.004, deep=0.02); P.board(XW, 'art2', 1.05, 1.75, 0.62, 0.8, black, frame=0.02, deep=0.025, passe=0.06)


# ------------------------------------------------------------------------- where one sits
def chair_slat(A, black, worn):      # the black chairs: flat upright slats between square posts, a bowed top board
    for s in (-1, 1):
        A.prism('post', 0, [(0.17, 0.0), (0.205, 0.0), (0.205, 0.44), (0.245, 0.90), (0.213, 0.90), (0.17, 0.46)], s * 0.215 - 0.017, s * 0.215 + 0.017, black, 0.004, None); A.box('leg', s * 0.205 - 0.019, -0.205, 0, s * 0.205 + 0.019, -0.167, 0.425, black, 0.004)
        A.box('rail', s * 0.205 - 0.011, -0.17, 0.17, s * 0.205 + 0.011, 0.175, 0.20, black, 0.003); A.box('apron', s * 0.205 - 0.012, -0.17, 0.37, s * 0.205 + 0.012, 0.175, 0.425, black, 0.002)
    A.box('apron', -0.19, -0.200, 0.37, 0.19, -0.178, 0.425, black, 0.002); A.box('apron', -0.19, 0.178, 0.37, 0.19, 0.198, 0.425, black, 0.002); A.box('rail', -0.19, -0.196, 0.255, 0.19, -0.176, 0.285, black, 0.003); A.box('rail', -0.2, 0.18, 0.125, 0.2, 0.198, 0.155, black, 0.003)
    # the seat: a little hollow, its front edge round
    V, F = [], []; n, m = 8, 6
    for j in range(m + 1):
        for i in range(n + 1): u, v = 2 * i / n - 1, 2 * j / m - 1; x = u * (0.225 - 0.012 * (v + 1) / 2); y = v * 0.21 - 0.005; V.append((x, y, 0.450 - 0.011 * (1 - u * u) * (1 - (v - 0.15) ** 2) - (0.008 if v < -0.99 else 0)))
    F = [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(m) for i in range(n)]; A.mesh('seat', V, F, black, smooth=True, sharp=60, grain=1); e = [(-0.225, -0.215), (0.225, -0.215), (0.213, 0.205), (-0.213, 0.205)]; k = [(x, y, z) for x, y in e for z in (0.424, 0.447)]; A.mesh('edge', k, [(2 * i, 2 * ((i + 1) % 4), 2 * ((i + 1) % 4) + 1, 2 * i + 1) for i in range(4)] + [(6, 4, 2, 0)], black)
    # the top board: bowed back, higher in the middle
    V, F = [], []; n = 8
    for i in range(n + 1): u = 2 * i / n - 1; y = 0.222 + 0.022 * (1 - u * u); t = 0.905 + 0.022 * (1 - u * u); V += [(u * 0.232, y - 0.004, 0.800), (u * 0.232, y + 0.006, t), (u * 0.232, y + 0.026, t), (u * 0.232, y + 0.016, 0.800)]
    F = [(4 * i + j, 4 * i + 4 + j, 4 * i + 4 + (j + 1) % 4, 4 * i + (j + 1) % 4) for i in range(n) for j in range(4)] + [(0, 1, 2, 3), (4 * n + 3, 4 * n + 2, 4 * n + 1, 4 * n)]; A.mesh('top', V, F, black, smooth=True, sharp=40, grain=0)
    for i in range(6): x = -0.150 + i * 0.060; d = 0.018 * (1 - (x / 0.215) ** 2); A.prism('slat', 0, [(0.183, 0.43), (0.194, 0.43), (0.198, 0.50), (0.233 + d, 0.81), (0.222 + d, 0.81), (0.187, 0.50)], x - 0.0135, x + 0.0135, black, 0.002, None)
    A.box('lower', -0.2, 0.184, 0.475, 0.2, 0.202, 0.515, black, 0.003, 0)

def slab(K, oak, oak3, black, rnd, blue, f, **m):      # two slabs of one tree, one on a piece of its trunk, one on thick legs
    top, bark, inside, crack = K.mat('wood_slab'), K.mat('wood_oak', tint='#a9773f', rough=1.25, bump=1.6), K.mat('wood_oak', tint='#c69a62', rough=1.1), K.paint('#3a2a1c', 0.85, name='crack'); z = 0.765; th = 0.075; u = ND; v = Vector((u.y, -u.x)); chair = P.own(K, 'chair_slat', lambda A: chair_slat(A, m['blackwood'], black), solid=[[-0.23, -0.22, 0.23, 0.25, 0.9]], seat=dict(x=0, y=0, z=0.45, h=180)); K.kept['chair'] = chair
    def one(c, half, wide, seed, seam):      # c: its middle; it lies along Central Way
        r = random.Random(seed); A = S.wall_at(K, c - u * half, c + u * half); n = 26; ph = [r.uniform(0, 6) for _ in range(5)]; edge = lambda s, t: wide / 2 * (1 - 0.16 * abs(t) ** 6) + 0.045 * math.sin(3.1 * t + ph[0] + s) + 0.022 * math.sin(8.2 * t + ph[1] - s) + 0.010 * math.sin(19 * t + ph[2] + 2 * s)
        q = [(half + half * t, -edge(1, t)) for t in [2 * i / n - 1 for i in range(n + 1)]] + [(half + half * t, edge(-1, t)) for t in [1 - 2 * i / n for i in range(n + 1)]]; k = len(q); mid = [(half + (x - half) * 0.985, y * 0.975) for x, y in q]; low = [(half + (x - half) * 0.955, y * 0.94) for x, y in q]; V = [(x, y, z) for x, y in mid] + [(x, y, z - 0.012) for x, y in q] + [(x, y, z - th) for x, y in low]
        A.mesh('slab', V[:k], [tuple(range(k))], top, grain=0); A.mesh('rim', V, [(k + i, k + (i + 1) % k, (i + 1) % k, i) for i in range(k)] + [(2 * k + i, 2 * k + (i + 1) % k, k + (i + 1) % k, k + i) for i in range(k)], bark, smooth=True, sharp=70, grain=0); A.mesh('below', [(x, y, z - th) for x, y in low], [tuple(reversed(range(k)))], inside, grain=0)
        # the seam between its two halves, and the long cracks, filled dark
        def line(pts, w): W = [(x, y - w * (0.4 + 0.6 * math.sin(i * 1.7) ** 2) / 2, z + 0.0006) for i, (x, y) in enumerate(pts)] + [(x, y + w * (0.4 + 0.6 * math.cos(i * 1.3) ** 2) / 2, z + 0.0006) for i, (x, y) in enumerate(pts)]; j = len(pts); A.mesh('crack', W, [(i, i + 1, j + i + 1, j + i) for i in range(j - 1)], crack)
        if seam: line([(0.02 + (2 * half - 0.04) * i / 12, seam + 0.004 * math.sin(i)) for i in range(13)], 0.007)
        a = 0.12 * half; y = -0.18 * wide
        for j in range(2): line([(a + 0.07 * i, y + 0.05 * math.sin(i * 0.5 + ph[3] + j) + 0.014 * math.sin(i * 2.1 + ph[4])) for i in range(9 + 3 * j)], 0.012 - 0.004 * j); a += 0.8 * half; y = 0.16 * wide
        K.block(0, 0, 0, 0) if 0 else A.block(0.06, -wide / 2 + 0.03, 2 * half - 0.06, wide / 2 - 0.03, z); return A
    c1, c2 = Vector((2.70, 5.62)), Vector((3.07, 7.92)); A = one(c1, 1.15, 1.22, 3, 0.10); A2 = one(c2, 0.98, 0.98, 8, 0.0)
    T1_ = At(K, c1.x, c1.y, 180); n, R = 30, 0.33; prof = [(0.0, 1.10), (0.05, 1.04), (0.2, 0.97), (0.45, 0.95), (0.62, 1.0), (z - th, 1.12)]; r = random.Random(6); lob = [r.uniform(0.75, 1.0) for _ in range(9)]; V, F = [], []
    for zz, k in prof:
        for i in range(n): t = TAU_ * i / n; w = R * k * (1 + 0.055 * math.sin(3 * t + 1 + zz) + 0.045 * math.sin(5 * t + 2.2) + 0.028 * abs(math.sin(9 * t + zz * 2)) - 0.03); V.append((w * math.cos(t), w * math.sin(t), zz))
    F = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(len(prof) - 1) for i in range(n)]; o = T1_.mesh('trunk', V, F, bark, smooth=True, sharp=80, grain=2); K.tone(o, lambda x, y, zz: 0.72 + 0.28 * min(1, zz / 0.18)); T1_.block(-0.33, -0.33, 0.33, 0.33, 0.7)
    for a in (0.32, 1.64): A2.prism('leg', 0, [(-0.36, 0), (-0.24, 0), (-0.18, z - th), (-0.30, z - th)], a - 0.05, a + 0.05, bark, 0.006, 2); A2.prism('leg', 0, [(0.36, 0), (0.24, 0), (0.18, z - th), (0.30, z - th)], a - 0.05, a + 0.05, bark, 0.006, 2); A2.box('tie', a - 0.03, -0.24, 0.32, a + 0.03, 0.24, 0.39, inside, 0.004, 1)
    # who sits round them. heading of the table: its long side runs along ND
    hd = math.degrees(math.atan2(u.x, u.y)); K.mark('table', c1.x, c1.y, z, hd, id='slab', w=1.22, d=2.3); K.mark('table', c2.x, c2.y, z, hd, id='slab2', w=0.98, d=1.96)
    def at(A, a, b): return A.p(a, b)
    for A, t, wide, long, seats in ((A, 'slab', 1.22, 2.30, ((0.45, 1, 183), (1.10, 1, 178), (1.78, 1, 182), (0.62, -1, 3), (1.52, -1, -4), (0, 0, 92))), (A2, 'slab2', 0.98, 1.96, ((0.55, 1, 178), (1.36, 1, 185), (0, 9, 268)))):      # (along the table; which side: 1 the bar's, -1 the windows', 0 and 9 its two ends)
        for a, side, h in seats:
            if side in (0, 9): e = (0, -1) if side == 0 else (long, 1); p, q, back = A.p(e[0] + e[1] * 0.20, 0.06), A.p(e[0] - e[1] * 0.24, 0.05), A.p(e[0] + e[1] * 0.30, 0.66)
            else: b = side * wide / 2; p, q, back = A.p(a, b + side * 0.19), A.p(a, b - side * 0.21), A.p(a + 0.05, b + side * 0.80)
            P.seat(K, chair, p.x, p.y, A.deg(h), t, [q.x, q.y], [back.x, back.y], loose=(0.02, 5), guest={('slab2', 0.55): 'laptop'}.get((t, a)))
    # what is on them: the plant by the bar, a napkin, cups
    zz = z + 0.001; q = at(A_ := S.wall_at(K, c1 - u * 1.15, c1 + u * 1.15), 1.55, -0.40); K.put('z_pot_white', q.x, q.y, zz + 0.01, solid=False, s=1.15); K.put('z_snake', q.x, q.y, zz + 0.01, h=40, s=1.05, solid=False); K.put(P.own(K, 'z_dish', lambda D: D.turn('dish', [[0.0, 0.0], [0.10, 0.0], [0.135, 0.018], [0.138, 0.026], [0.128, 0.026], [0.10, 0.009], [0.0, 0.009]], 0, 0, 0, K.paint('#a8573a', 0.75, name='clay_pot'), 24)), q.x, q.y, zz, solid=False, s=1.1)
    q = at(A_, 0.75, 0.05); K.put('z_pot_white', q.x, q.y, zz, solid=False, s=0.62); K.put('z_pothos', q.x, q.y, zz, h=80, s=0.62, solid=False)
    for n, a, b, h in (('napkins', 1.45, -0.42, 20), ('z_cup', 1.30, 0.38, 200), ('z_cup', 0.45, -0.36, 40), ('napkin_used', 1.62, -0.30, 60), ('laptop', 0.60, 0.33, 180)): v = at(A_, a, b); (W_.put(K, n, v.x, v.y, zz, A_.deg(h)) if n in ('napkin_used', 'laptop') else K.put(n, v.x, v.y, zz, h=A_.deg(h), solid=False))
    A2_ = S.wall_at(K, c2 - u * 0.98, c2 + u * 0.98); q = at(A2_, 1.0, 0.02); K.put('z_pot_white', q.x, q.y, zz, solid=False, s=0.7); K.put('z_snake', q.x, q.y, zz, h=200, s=0.7, solid=False); v = at(A2_, 0.55, 0.28); W_.put(K, 'laptop', v.x, v.y, zz, A2_.deg(180)); v = at(A2_, 1.42, -0.25); K.put('z_cup', v.x, v.y, zz, h=10, solid=False)


def tables(K, oak, oak2, black, rnd, f, white, AN, AE, blue, **m):      # small tables along the windows to Central Way, round marble ones at the far end, two easy chairs by the first window
    chair = K.kept['chair']; top = K.paint('#d9d4c8', 0.35, name='table_top'); hd = math.degrees(math.atan2(ND.x, ND.y)); I = S.inner(AN, T)
    sq = P.own(K, 'table_white', lambda A: (A.box('top', -0.30, -0.34, 0.715, 0.30, 0.34, 0.745, top, 0.006), A.turn('foot', [[0.0, 0.0], [0.21, 0.0], [0.215, 0.008], [0.05, 0.03], [0.03, 0.05], [0.03, 0.70], [0.12, 0.715], [0.0, 0.715]], 0, 0, 0, black, 20)), solid=[[-0.3, -0.34, 0.3, 0.34, 0.745]])
    for i, n in enumerate((1.62, 6.50, 9.75)):
        c = cw(n, T + 0.42); t = 'w%d' % (i + 1); K.put(sq, c.x, c.y, h=hd); K.mark('table', c.x, c.y, 0.745, hd, id=t, w=0.6, d=0.68)
        for s in (-1, 1): p = c + ND * (s * 0.62); q = c + ND * (s * 0.18); b = p + NN * 0.56 + ND * (s * 0.05); P.seat(K, chair, p.x, p.y, (hd + (180 if s > 0 else 0)) % 360, t, [q.x, q.y], [b.x, b.y], loose=(0.02, 5), guest={(0, 1): 'cup', (1, -1): 'laptop'}.get((i, s)))
        if i in (1, 2): K.put('z_cup', c.x + 0.05, c.y - 0.1, 0.746, h=rnd.uniform(0, 360), solid=False)
        K.put('sugar_caddy' if i % 2 else 'vase_small', *(c - NN * 0.2), 0.746, h=rnd.uniform(0, 360), solid=False)
    v = cw(6.50, T + 0.5) - ND * 0.12; W_.put(K, 'laptop', v.x, v.y, 0.746, (hd + 180) % 360)
    for i, (x, y, hs) in enumerate(((1.72, 11.85, ((0, 0.62, -0.25), (88, -0.10, 0.62))), (3.42, 11.35, ((8, 0.60, -0.2), (182, -0.60, 0.25))))):      # marble rounds before the far mirror (h: which way one looks there; where one stands before sitting down, from the chair)
        t = 'm%d' % (i + 1); K.put('table_marble', x, y, s=1.12); K.mark('table', x, y, 0.83, 0, id=t, r=0.34)
        for h, ax, ay in hs: r_ = math.radians(h); p = (x - 0.60 * math.sin(r_), y - 0.60 * math.cos(r_)); P.seat(K, chair, *p, h, t, [x - 0.17 * math.sin(r_), y - 0.17 * math.cos(r_)], [p[0] + ax, p[1] + ay], loose=(0.02, 5))
        K.put('z_cup' if i == 1 else 'vase_small', x + 0.08, y + 0.06, 0.83, h=rnd.uniform(0, 360), solid=False)
    leather = K.mat('leather', tint='#1e1e20', rough=0.9)
    for x, y, h in ((-0.10, 0.62, 25),): K.put('armchair_leather', x, y, h=h, tint='#1c1c1e'); K.mark('seat', x + 0.02, y + 0.03, 0.42, h, sort='sofa', at=[x + 0.55, y + 0.62])


def rail(K, brass, oak, oak2, white, black, blue, gray, rnd, FB, **m):      # sweatshirts of the house on a brass rail, a crate on its lower board; the shelf with what is for sale
    A = At(K, 2.10, 2.92, 180 + 62); w, h, d = 0.56, 1.52, 0.23
    for s in (-1, 1): A.pipe('leg', [(s * (w + 0.02), -d, 0.0), (s * (w - 0.02), 0, 0.42), (s * (w - 0.03), 0, h - 0.10), (s * (w - 0.10), 0, h), (s * (w - 0.17), 0, h - 0.03)], 0.0125, brass, 10, 5); A.pipe('leg', [(s * (w + 0.02), d, 0.0), (s * (w - 0.02), 0, 0.42)], 0.0125, brass, 10, 1)
    A.pipe('rail', [(-w + 0.17, 0, h - 0.03), (w - 0.17, 0, h - 0.03)], 0.0125, brass, 10, 1); A.box('board', -w, -d + 0.05, 0.20, w, d - 0.05, 0.218, oak, 0.003, 0); [A.pipe('tie', [(-w, y, 0.19), (w, y, 0.19)], 0.009, brass, 8, 1) for y in (-0.16, 0.16)]; A.block(-w, -d, w, d, 1.4)
    def shirt(A, body):      # it hangs from its shoulders, flat, the sleeves straight down, folds running to the hem
        n = 18; V, F = [], []; rows = [(1.0, 0.055, 0.026, 0), (0.985, 0.105, 0.032, 0), (0.955, 0.175, 0.036, 0.1), (0.915, 0.222, 0.040, 0.2), (0.80, 0.236, 0.040, 0.6), (0.55, 0.243, 0.040, 1), (0.32, 0.250, 0.044, 1), (0.275, 0.236, 0.038, 0.4)]
        for z, a, b, f_ in rows:
            for i in range(n): t = TAU_ * i / n; c, s = math.cos(t), math.sin(t); V.append((a * math.copysign(abs(c) ** 0.7, c), b * math.copysign(abs(s) ** 0.8, s) + f_ * 0.012 * math.sin(a * c * 48 + z * 3), z - 0.02 * abs(c) * (z > 0.9)))
        F = [(j * n + (i + 1) % n, j * n + i, (j + 1) * n + i, (j + 1) * n + (i + 1) % n) for j in range(len(rows) - 1) for i in range(n)]; A.mesh('body', V, F + [f[::-1] for f in F[-n:]], body, smooth=True, sharp=70); A.pipe('collar', [(0.075 * math.cos(TAU_ * i / 10), 0.034 * math.sin(TAU_ * i / 10), 0.995 + 0.012 * math.sin(TAU_ * i / 10)) for i in range(10)], 0.013, body, 6, 1, cyclic=True)
        for s in (-1, 1):
            V, F, m_ = [], [], 10; path = [(0.188, 0.935, 0.052), (0.236, 0.86, 0.058), (0.262, 0.70, 0.056), (0.272, 0.48, 0.050), (0.270, 0.27, 0.042), (0.268, 0.215, 0.030)]
            for x, z, r_ in path:
                for i in range(m_): t = TAU_ * i / m_; V.append((s * (x + r_ * 0.86 * math.cos(t)), 0.004 + r_ * 0.62 * math.sin(t) + 0.004 * math.sin(z * 40 + t), z + 0.012 * math.cos(t)))
            F = [(j * m_ + (i + 1) % m_, j * m_ + i, (j + 1) * m_ + i, (j + 1) * m_ + (i + 1) % m_)[::s] for j in range(len(path) - 1) for i in range(m_)]; A.mesh('sleeve', V, F, body, smooth=True, sharp=80)
        A.pipe('hook', [(0, 0, 1.0), (0, 0, 1.055), (0.018, 0, 1.075), (0.0, 0, 1.095)], 0.0025, white, 5, 3)
    for i, (x, c) in enumerate(((-0.27, '#2f629c'), (-0.17, '#23252b'), (0.06, '#15161a'), (0.27, '#17181c'))): s_ = P.own(K, 'z_shirt%d' % (i % 3), lambda B, c=c: shirt(B, K.mat('jersey', tint=c))); A.put(s_, x, 0, h - 0.03 - 1.095, 180 + (62, 70, 48, 66)[i], solid=False)
    A.put('crate', -0.22, 0, 0.218, 180, 0.72, solid=False); A.put('z_pot_white', 0.20, 0.0, 0.218, 0, 0.55, solid=False); A.put('z_pothos', 0.20, 0.0, 0.218, 0, 0.5, solid=False); A.put('plant_small_e', 0.40, 0.0, 0.218, 0, 1.0, solid=False)
    B = S.inner(m['AC'], T).at(-0.30, -0.02, 180); C = At(K, 1.02, 0.36, 0)      # beans for sale, by the window beside the door
    dk = K.mat('wood_oak', tint='#8a4f2c')
    for z in (0.42, 0.80): C.box('shelf', -0.36, -0.17, z - 0.03, 0.36, 0.17, z, dk, 0.004, 0)
    [C.box('side', x - 0.015, -0.17, 0, x + 0.015, 0.17, 0.82, dk, 0.004, 2) for x in (-0.345, 0.345)]; C.box('shelf', -0.36, -0.17, 0.05, 0.36, 0.17, 0.08, dk, 0.004, 0); C.block(-0.36, -0.17, 0.36, 0.17, 0.82); bag = W_.name(K, 'bag')
    for z, n in ((0.08, 5), (0.42, 5), (0.80, 4)): [C.put(bag, -0.26 + i * 0.13 + rnd.uniform(-0.01, 0.01), -0.04, z, 180 + rnd.uniform(-7, 7), 1.0, solid=False) for i in range(n)]


# ------------------------------------------------------------------------- overhead
def caged(A, black, wire):      # a bulb with a glowing thread in a small wire cage, on a black cord; it hangs 1.62 m down from 0
    z = -1.62; A.turn('rose', [[0.0, -0.022], [0.045, -0.022], [0.05, -0.012], [0.05, 0]], 0, 0, 0, black, 16); A.pipe('cord', [(0, 0, -0.02), (0, 0, z + 0.15)], 0.0028, black, 5, 1); A.turn('socket', [[0.010, 0.165], [0.018, 0.155], [0.0205, 0.13], [0.0205, 0.085], [0.030, 0.078], [0.030, 0.066], [0.0, 0.064]][::-1], 0, 0, z, black, 14)
    A.turn('bulb', [[0.0, -0.062], [0.018, -0.056], [0.029, -0.038], [0.0315, -0.012], [0.026, 0.02], [0.016, 0.05], [0.0135, 0.07]], 0, 0, z, K_glass(A.K), 14); [A.pipe('thread', [(q * 0.004, 0, 0.045 + z), (q * 0.013, 0.004, 0.01 + z), (q * 0.010, -0.004, -0.03 + z)], 0.0016, A.K.glow('#ffb25a', 60), 4, 2) for q in (-1, 1)]
    n = 8; ring = lambda r, zz: A.pipe('ring', [(r * math.cos(TAU_ * i / n), r * math.sin(TAU_ * i / n), z + zz) for i in range(n)], 0.0017, wire, 4, 1, cyclic=True); [ring(r, zz) for r, zz in ((0.036, 0.062), (0.060, 0.0), (0.070, -0.045), (0.056, -0.088))]
    for i in range(n): t = TAU_ * i / n; c, s = math.cos(t), math.sin(t); A.pipe('wire', [(0.030 * c, 0.030 * s, z + 0.072), (0.036 * c, 0.036 * s, z + 0.062), (0.060 * c, 0.060 * s, z), (0.070 * c, 0.070 * s, z - 0.045), (0.056 * c, 0.056 * s, z - 0.088)], 0.0017, wire, 4, 1)
def K_glass(K): return K.glass('#ffe9c8', 0.0)
def bare(A, black): z = -1.45; A.turn('rose', [[0.0, -0.022], [0.045, -0.022], [0.05, -0.012], [0.05, 0]], 0, 0, 0, black, 16); A.pipe('cord', [(0, 0, -0.02), (0, 0, z + 0.12)], 0.0028, black, 5, 1); A.turn('socket', [[0.008, 0.135], [0.0185, 0.125], [0.0195, 0.055], [0.0, 0.05]][::-1], 0, 0, z, black, 14); A.turn('bulb', [[0.0, -0.062], [0.018, -0.056], [0.029, -0.038], [0.0315, -0.012], [0.026, 0.02], [0.016, 0.05]], 0, 0, z, K_glass(A.K), 14); [A.pipe('thread', [(q * 0.004, 0, 0.04 + z), (q * 0.013, 0.004, 0.01 + z), (q * 0.010, -0.004, -0.03 + z)], 0.0016, A.K.glow('#ffb25a', 60), 4, 2) for q in (-1, 1)]

def diffuser(A, m, r=0.42):      # round, in rings, at the lower end of a branch of the duct
    A.turn('collar', [[0.265, 0.62], [0.265, 0.07], [0.285, 0.035], [r, 0.012], [r + 0.012, 0.0], [r, -0.012], [r * 0.86, -0.004]][::-1], 0, 0, 0, m, 28); [A.turn('ring', [[q, 0.022], [q - 0.035, -0.012], [q - 0.055, -0.010], [q - 0.03, 0.028]][::-1], 0, 0, 0, m, 24) for q in (r * 0.84, r * 0.64, r * 0.44)]; A.turn('eye', [[0.0, -0.008], [0.05, -0.006], [0.07, 0.012], [0.0, 0.03]], 0, 0, 0, m, 20); A.turn('black', [[0.0, 0.05], [0.264, 0.05]][::-1], 0, 0, 0, A.K.paint('#0b0b0b', 0.9, name='dark'), 20)

def overhead(K, brown, black, wall, rnd, f, white, AN, **m):
    duct = K.paint('#2c241d', 0.55, name='duct'); strap = K.paint('#1b1613', 0.6, name='strap'); Z_ = At(K); r, z = 0.265, H - 0.36; c = lambda n: cw(n, T + 1.75); p0, p1, p2 = Vector((-3.65, 1.13)), Vector((0.95, 1.13)), c(1.2); p3 = c(10.2)
    P.duct(Z_, [(p0.x, p0.y, z), (p1.x, p1.y, z), (p2.x, p2.y, z), (p3.x, p3.y, z)], r, duct, strap, hang=H)
    for q in (p1, p2): Z_.turn('joint', [[0.0, -r - 0.01], [r * 0.7, -r * 0.72], [r + 0.012, -r * 0.2], [r + 0.012, r * 0.2], [r * 0.7, r * 0.72], [0.0, r + 0.01]], q.x, q.y, z, duct, 20)
    dif = P.own(K, 'z_diffuser', lambda A: diffuser(A, duct)); Z_.pipe('elbow', [(p0.x + 0.02, p0.y, z), (p0.x - 0.20, p0.y, z - 0.05), (p0.x - 0.28, p0.y, z - 0.30), (p0.x - 0.28, p0.y, z - 0.42)], r, duct, 20, 4); K.put(dif, p0.x - 0.28, p0.y, 3.42, solid=False)
    for n in (2.6, 6.6, 9.9): q = c(n); K.put(dif, q.x, q.y, 3.42, solid=False)
    wire = K.paint('#6b4a34', 0.4, 0.7, name='wire'); cage, plain = P.own(K, 'z_caged', lambda A: caged(A, black, wire)), P.own(K, 'z_bare', lambda A: bare(A, black))
    for x, y, zz in ((-1.23, 3.45, 2.75), (-0.47, 4.38, 2.78), (-3.10, 3.09, 2.69), (-0.03, 5.52, 2.82), (0.45, 6.75, 2.80), (0.85, 8.05, 2.74), (-2.0, 4.75, 2.62)): K.put(cage, x, y, zz + 1.62 if zz + 1.62 <= H + 0.2 else H, h=rnd.uniform(0, 360), solid=False); K.lamp('bulb', x, y, zz, lm=380, k=2500, r=0.03)
    for x, y, zz in ((-1.42, 1.62, 2.88), (-3.80, 2.03, 2.86), (3.05, 3.55, 2.72), (3.45, 6.35, 2.66), (2.55, 7.6, 2.78), (3.95, 9.35, 2.60), (2.3, 10.4, 2.7), (4.5, 11.3, 2.75), (1.55, 11.9, 2.62)): K.put(plain, x, y, min(H, zz + 1.45), solid=False); K.lamp('bulb', x, y, zz, lm=260, k=2500, r=0.03)
    lens = K.glow('#ffe6c4', 14); q = lambda A, a, b, z: list(A.p(a, b, z)); BW, MW, OW, RW, FA, FB = [m[k] for k in ('BW', 'MW', 'OW', 'RW', 'FA', 'FB')]; t = lambda A, a0, a1, b, z, aims, lm=1150: P.track(K, A.xy(a0, b), A.xy(a1, b), z, aims, black, lens, lm=lm, k=3100, deg=40, top=H)
    t(BW, 3.3, 5.2, -1.45, 4.02, [(0.15, q(BW, 3.8, 0, 2.6), 1.0), (0.55, q(BW, 4.6, 0, 2.5), 0.9), (0.92, q(BW, 5.4, 0, 2.6), 1.0)]); t(BW, 5.9, 7.3, -1.45, 4.02, [(0.2, q(BW, 6.2, 0, 2.5), 0.9), (0.8, q(BW, 7.0, 0, 2.5), 1.0)]); t(BW, 0.7, 2.2, -1.2, 4.02, [(0.2, q(BW, 0.9, 0.1, 2.3), 0.8), (0.85, q(BW, 2.0, 0.1, 2.2), 0.9)])
    t(MW, 1.05, 2.45, -0.75, 4.05, [(0.1, q(MW, 0.9, 0, 2.7), 0.8), (0.5, q(OW, 0.6, 0, 2.6), 0.9), (0.95, q(OW, 1.8, 0, 2.4), 1.0)]); t(RW, 0.9, 2.4, -1.3, 3.95, [(0.15, q(RW, 1.0, 0, 2.0), 0.8), (0.85, q(RW, 2.5, 0, 2.0), 0.8)]); t(RW, 3.2, 4.4, -1.3, 3.95, [(0.2, q(RW, 3.4, 0, 2.1), 0.9), (0.8, q(RW, 3.9, 0, 2.0), 0.8)])
    t(FA, 0.8, 2.8, 0.2, 3.98, [(0.12, q(FA, 0.9, 0.3, 0.95), 0.7), (0.55, q(FA, 2.0, 0.4, 1.0), 0.8), (0.9, q(FA, 3.1, 0.35, 0.95), 0.7)], 1000); t(FB, 0.5, 2.6, 0.3, 3.98, [(0.15, q(FB, 0.7, 0.3, 0.95), 0.7), (0.8, q(FB, 2.7, 0.3, 0.95), 0.7)], 1000)
    # what nobody looks at and everybody would miss
    [P.sprinkler(K, f, x, y, H) for x, y in ((-3.4, 4.4), (-1.0, 6.9), (1.9, 2.3), (3.9, 4.9), (2.0, 6.9), (4.4, 8.4), (2.9, 10.9))]; [P.smoke(K, f, x, y, H) for x, y in ((-2.9, 6.4), (3.2, 7.9))]
    for x, y in ((-3.2, 5.6), (1.25, 4.6), (4.1, 7.2), (3.4, 11.6)): At(K, x, y, 180, H).turn('speaker', [[0.0, -0.004], [0.10, -0.004], [0.112, 0.0]], 0, 0, 0, K.paint('#d8d3c8', 0.6, name='speaker'), 20)


def ways(K):
    W = lambda *p, **k: K.mark('way', 0, 0, pts=[[round(float(a), 2), round(float(b), 2)] for a, b in p], **k); door = tuple(cc(1.638, T + 0.35)); a, b, c, d, e, g = (1.90, 1.75), (1.12, 3.30), (1.25, 5.0), (1.42, 6.6), (1.72, 8.4), (1.95, 9.75)
    W(door, a, b, c, d, e, g, (2.55, 10.25)); W(a, (0.55, 1.70), (0.42, 1.28)); W(door, (3.25, 2.05), (3.05, 3.2), (3.20, 3.98), (3.82, 4.52), (4.23, 5.4), (4.25, 6.5), (4.02, 7.4), (4.06, 8.3), (4.25, 9.2), (4.2, 10.1), (2.55, 10.25)); W((2.55, 10.25), (2.45, 11.3), (2.5, 12.2), (1.5, 12.65)); W((4.2, 10.1), (4.32, 11.2), (4.35, 12.0))
    W((0.55, 1.70), (-1.6, 0.75), (-2.6, 1.5), (-1.75, 3.4), (-0.85, 5.2), (-0.35, 6.5), (-0.55, 7.3), (-0.92, 7.62), (-1.7, 6.9), staff=1); W((-0.35, 6.5), (-0.1, 7.2), staff=1)
