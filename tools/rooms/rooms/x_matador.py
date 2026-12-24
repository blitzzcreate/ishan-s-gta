# The Matador in Redmond, after photographs of it: the ground floor of a brick house of two storeys on the corner of Leary Way. The whole house is built here from outside: dark red brick with piers and corbelled courses, black shop windows
# with a row of small panes over them, the entrance at the corner between carved black pillars under a black board, and the same board smaller round the corner.
# Inside: a fire in a drum of steel in the middle, under a tall black cone whose pipe runs along the ceiling, high tables of heavy wood at both sides of it; the bar along the right wall, bottles lit in orange before old brick, colored windows over them;
# booths of upright boards along the brick on the left under a great dark mirror; a wall of weathered boards, red and ochre plaster at the far end; lanterns of amber glass and pierced metal everywhere.
import math, json
import dining as D, parts as P, xkit as X
from parts import At, own
from mathutils import Vector, noise

HALF, WALL = 9.93, 0.24; DOOR = -6.95      # half the length of the house along the street; the middle of the entrance
GF, TOP = 4.05, 8.70      # the band over the ground floor, the top of the parapet
BAYS = [(-5.02, -1.28), (-0.62, 0.52), (1.42, 8.72)]      # the shop windows right of the entrance; in the middle a narrow one
ROOM = dict(w=18.0, d=14.4, h=4.1, front=dict(glass=[-8.75, 8.72], sill=0.0, head=3.62, door=[DOOR - 0.88, DOOR + 0.88], hinge='l', leaves=2, wall=WALL, own=True, gate=dict(a=[DOOR - 0.88, 0.42], b=[DOOR + 0.88, 0.42]), at=dict(b='31928103', wall=1, s=9.93), cuts=[[1, 0.0, 19.86, TOP], [0, 0.0, 18.67, TOP], [2, 0.0, 11.3, TOP]]),
            panes=[dict(a=[b, 0.0], b=[a, 0.0], z0=z0, z1=z1) for a, b, z0, z1 in ((-4.90, -4.20, 0.62, 2.36), (-4.08, -1.40, 0.62, 2.36), (-4.90, -1.40, 2.56, 3.50), (-0.52, 0.42, 2.56, 3.50), (1.54, 3.30, 0.62, 2.36), (3.42, 4.26, 0.62, 2.36), (5.44, 6.28, 0.62, 2.36), (6.40, 8.60, 0.62, 2.36), (1.54, 8.60, 2.56, 3.50), (4.38, 5.32, 0.30, 2.26), (DOOR - 1.4, DOOR + 1.4, 0.0, 2.6))])
GAIN = 4.0
LOOKS = [dict(id='house', suits=['mexican'])]


def build(K):
    W, H, r = K.w / 2, K.h, K.rnd; A0 = At(K); K.kept['front'] = 1; cs, sn = math.cos, math.sin; lamp0 = K.lamp; D_ = K.d
    K.lamp = lambda kind, x, y, z, lm=800, k=2900, **q: lamp0(kind, x, y, z, lm=lm * GAIN, k=2600 + (k - 2300) * 0.7, **q)      # (the numbers below say how the lamps are to each other; how bright all of it is was set by the photographs)
    black = K.paint('#151414', 0.42, name='black'); iron = K.paint('#1a1918', 0.46, 0.65, name='iron'); drum = K.paint('#23211f', 0.38, 0.75, name='drum'); silver = K.paint('#8f8b82', 0.36, 0.95, name='silver'); fir = K.mat('wood_oak', tint='#c78a50'); redfir = K.mat('wood_oak', tint='#b06a34'); dk = K.mat('wood_walnut', tint='#4a3226'); barn = K.mat('wood_barn', tint='#d2c6b4'); brick = K.mat('brick_old', tint='#f0d2ba', size=1.2); redp = K.mat('plaster', tint='#7d1f26'); yel = K.mat('plaster_lime', tint='#dcb86a'); ceil = K.paint('#74302f', 0.85); velvet = K.mat('velvet', tint='#b01f22'); honey = K.mat('wood_oak', tint='#b8703c'); blk = K.mat('wood_oak', tint='#26211e', rough=0.6); gloss = K.mat('butcher_block', tint='#a86640', coat=0.8, rough=0.45); stone = K.mat('marble_dark'); steel = K.mat('steel_brushed'); warm = K.glow('#ff9a3a', 4); amber = K.glow('#ffa02e', 2.4); bulb = K.glow('#ffd9a0', 10); glass = K.glass(); floor = K.mat('concrete_floor', tint='#c4a687', coat=0.25); conc = K.mat('concrete_floor', tint='#9c8d7c')

    # ============================================================= the house from outside
    YO = -WALL; br = K.mat('brick', tint='#bb9a8c', glow=1.1); brd = K.mat('brick', tint='#9c7c6e', glow=1.1); lime = K.paint('#e6ddcb', 0.7); trim = K.paint('#121112', 0.36, name='trim'); cap = K.paint('#2a2523', 0.55); dim = K.paint('#1b2226', 0.07, coat=1.0, name='upper_glass'); blind = K.paint('#cfcabd', 0.8); ivory = K.paint('#f3eee0', 0.5); lit = K.glow('#fff0d6', 0.95); plinth = K.mat('concrete_wall', tint='#8a837a')
    def outside():
        A = At(K, 0, YO); SW = At(K, -HALF, 0, 270); SE = At(K, HALF, 0, 90); DW, DE = D_ + 4.0, 11.05      # the side on the left (its left end is at the back), the one on the right
        SL = 18.43; SW = At(K, -HALF, SL, 270); up = [(-7.9, -4.5), (-3.75, -0.75), (0.75, 3.65), (4.55, 7.45)]; Z0, Z1 = 5.30, 7.24      # the windows upstairs
        # brick, with holes for the shop windows and the windows over them
        P.wall(A, 'house', -HALF, HALF, TOP, br, [(DOOR - 1.88, DOOR + 1.88, 0, 4.30)] + [(a, b, 0, 3.64) for a, b in BAYS] + [(a, b, Z0, Z1) for a, b in up], solid=False)
        P.wall(SW, 'side', 0.0, SL + 0.24, TOP, br, [(SL - 2.55, SL - 0.95, 0, 4.0), (SL - 6.6, SL - 5.4, 1.5, 2.9)] + [(a, a + 1.5, Z0, Z1) for a in (2.2, 6.0, 9.8, 13.6)], solid=False); P.wall(SE, 'side_r', -0.24, DE, TOP, br, [(a, a + 1.5, Z0, Z1) for a in (1.8, 5.2, 8.4)] + [(4.0, 5.6, 1.1, 2.9)], solid=False)
        def course(B, a0, a1, z, prof, m, holes=()):      # a course that stands out, not across the holes
            x = a0
            for h0, h1 in sorted(holes) + [(a1, a1)]:
                if h0 - x > 0.03: P.along(B, 'course', x, min(h0, a1), z, prof, m)
                x = max(x, h1)
        step = lambda o, h: [[0, 0], [0, o], [h, o], [h, 0]]
        for B, a0, a1 in ((A, -HALF, HALF), (SW, 0, SL + 0.24), (SE, -0.24, DE)):
            for z, o, h in ((4.36, 0.035, 0.07), (4.50, 0.035, 0.07), (5.04, 0.055, 0.16), (7.45, 0.03, 0.07), (7.57, 0.06, 0.07), (7.69, 0.09, 0.10)): course(B, a0, a1, z, step(o, h), brd if h < 0.1 else br)
            course(B, a0 - 0.0, a1 + 0.0, 7.97, [[0, 0], [0, 0.12], [0.05, 0.16], [0.13, 0.30], [0.24, 0.34], [0.30, 0.40], [0.36, 0.40], [0.40, 0.0]], cap); course(B, a0, a1, 7.91, step(0.13, 0.07), lime); course(B, a0, a1, TOP - 0.10, [[0, 0], [0, 0.07], [0.10, 0.07], [0.12, -0.24]], cap); B.quad('parapet_b', [(a1, 0.24, 7.2), (a0, 0.24, 7.2), (a0, 0.24, TOP), (a1, 0.24, TOP)], brd)
        for x in (-9.45, -4.15, 0.0, 4.10, 9.45): A.prism('bracket', 0, [(0, 7.57), (-0.10, 7.61), (-0.16, 7.79), (-0.34, 7.93), (-0.34, 8.01), (0, 8.01)], x - 0.10, x + 0.10, cap, 0.006)
        for x0, x1 in ((-HALF, -8.86), (-5.02 - 0.0, -5.02), (-1.20, -0.70), (0.60, 1.34), (8.80, HALF)):
            if x1 - x0 > 0.1: A.box('pier', x0, -0.075, 0.42, x1, 0, 4.36, br, 0.004); A.box('pier_f', x0 - 0.0, -0.095, 0, x1 + 0.0, 0, 0.42, br, 0.006)
        for x0, x1 in ((-HALF, -8.25), (-4.38, -3.87), (-0.62, 0.62), (3.78, 4.42), (7.60, HALF)): A.box('pier_u', x0, -0.06, 5.20, x1, 0, 7.45, br, 0.004)
        for x0, x1 in ((SL + 0.24 - 0.75, SL + 0.24), (SL - 4.2, SL - 3.5), (0.0, 0.8)): SW.box('pier_s', x0, -0.06, 0, x1, 0, 7.45, br, 0.004)
        SE.box('pier_e', -0.24, -0.06, 0, 0.55, 0, 7.45, br, 0.004); SE.box('pier_e', DE - 0.7, -0.06, 0, DE, 0, 7.45, br, 0.004); SW.box('end', 0, 0.002, 7.0, 0.02, 0.24, TOP, brd, 0); SE.box('end', DE - 0.02, 0.002, 7.0, DE, 0.24, TOP, brd, 0)
        # windows: black frames of three parts, small panes over large ones, pale blinds half drawn
        def upper(B, a, b, z0, z1, seed):
            w = b - a; X.band(B, 'rev', [(b, z0), (b, z1), (a, z1), (a, z0)], 0.0, 0.20, brd, True); B.box('sill', a - 0.06, -0.085, z0 - 0.10, b + 0.06, 0.05, z0, brd, 0.006); B.box('lintel', a - 0.08, -0.022, z1, b + 0.08, 0, z1 + 0.18, brd, 0.003); B.face('pane', a, z0, b, z1, 0.155, dim); R = __import__('random').Random(seed)
            cols = [0, 0.24, 0.76, 1] if w > 2 else [0, 0.5, 1]; zt = z0 + (z1 - z0) * 0.70
            for u in cols: x = a + 0.03 + (w - 0.06) * u; B.box('frame', x - 0.032, 0.085, z0, x + 0.032, 0.15, z1, trim, 0.003, None, (0, 0))
            for z in (z0 + 0.035, zt, z1 - 0.035): B.box('frame', a, 0.088, z - 0.035, b, 0.148, z + 0.035, trim, 0.003)
            for u, v in zip(cols, cols[1:]):
                if R.random() < 0.75: h = R.uniform(0.35, 1.0); B.face('blind', a + 0.03 + (w - 0.06) * u + 0.035, zt - (zt - z0) * h + 0.035, a + 0.03 + (w - 0.06) * v - 0.035, zt - 0.035, 0.150, blind)
        for i, (a, b) in enumerate(up): upper(A, a, b, Z0, Z1, i)
        for i, a in enumerate((2.2, 6.0, 9.8, 13.6)): upper(SW, a, a + 1.5, Z0, Z1, 10 + i)
        for i, a in enumerate((1.8, 5.2, 8.4)): upper(SE, a, a + 1.5, Z0, Z1, 20 + i)
        upper(SW, SL - 6.6, SL - 5.4, 1.5, 2.9, 31); upper(SE, 4.0, 5.6, 1.1, 2.9, 32)
        # the shop windows: a wooden front painted black, panels below, a heavy rail, small panes over it
        def bay(a, b, posts, foot=0.52, door=None):
            X.band(A, 'rev', [(b, 0), (b, 3.64), (a, 3.64), (a, 0)], 0.0, 0.10, brd); A.box('lintel', a - 0.12, -0.03, 3.64, b + 0.12, 0.02, 3.90, trim, 0.006)
            for u, v, z0, z1, d in ((a, b, 2.34, 2.58, 0.03), (a, b, 3.50, 3.64, 0.05)): A.box('rail', u, d, z0, v, 0.24, z1, trim, 0.006)
            P.along(A, 'mold', a, b, 2.52, [[0, -0.03], [0, -0.01], [0.03, 0.02], [0.05, 0.02], [0.07, -0.03]], trim)
            for x in (a + 0.06, b - 0.06, *posts): A.box('post', x - 0.06, 0.04, 0.0, x + 0.06, 0.24, 3.5, trim, 0.006, None, (0, 0))
            n = max(2, round((b - a) / 0.62)); [A.box('small', a + (b - a) * i / n - 0.018, 0.09, 2.58, a + (b - a) * i / n + 0.018, 0.16, 3.5, trim, 0.003, None, (0, 0)) for i in range(1, n)]
            for u, v in zip([a + 0.06, *posts], [*posts, b - 0.06]):
                if door and abs((u + v) / 2 - door) < 0.4: continue
                A.box('kick', u + 0.06, 0.09, 0.0, v - 0.06, 0.22, foot + 0.10, trim, 0.004); P.panels(A.at(0, 0.09), u + 0.06, v - 0.06, 0.10, foot + 0.02, trim, max(1, round((v - u) / 0.9)), ((0.08, 0.92),), rail=0.07, thick=0.02); A.box('sill', u + 0.02, 0.0, foot + 0.04, v - 0.02, 0.12, foot + 0.10, trim, 0.006)
        bay(*BAYS[0], [-4.14]); A.box('mid', -2.76, 0.10, 0.62, -2.72, 0.15, 2.34, trim, 0.002, None, (0, 0)); bay(*BAYS[2], [3.36, 4.32, 5.38, 6.34], door=4.85); A.box('mid', 7.48, 0.10, 0.62, 7.52, 0.15, 2.34, trim, 0.002, None, (0, 0))
        a, b = BAYS[1]; X.band(A, 'rev', [(b, 0), (b, 3.64), (a, 3.64), (a, 0)], 0.0, 0.10, brd); A.box('lintel', a - 0.12, -0.03, 3.64, b + 0.12, 0.02, 3.90, trim, 0.006); A.box('rail', a, 0.03, 2.34, b, 0.24, 2.58, trim, 0.006); A.box('rail', a, 0.05, 3.50, b, 0.24, 3.64, trim, 0.006); [A.box('post', x - 0.05, 0.04, 0, x + 0.05, 0.24, 3.5, trim, 0.006, None, (0, 0)) for x in (a + 0.05, b - 0.05)]; A.box('leaf', a + 0.10, 0.17, 0.02, b - 0.10, 0.21, 2.34, trim, 0.004); P.panels(A.at(0, 0.17), a + 0.10, b - 0.10, 0.02, 2.34, trim, 1, ((0.05, 0.36), (0.42, 0.95)), rail=0.10, thick=0.015); A.box('small', -0.07, 0.09, 2.58, -0.03, 0.16, 3.5, trim, 0.003, None, (0, 0))
        for x0, x1, z0, z1 in ((-4.96, -4.20, 0.62, 2.36), (-4.08, -1.34, 0.62, 2.36), (-4.96, -1.34, 2.56, 3.50), (-0.52, 0.42, 2.56, 3.50), (1.48, 3.30, 0.62, 2.36), (3.42, 4.26, 0.62, 2.36), (5.44, 6.28, 0.62, 2.36), (6.40, 8.66, 0.62, 2.36), (1.48, 8.66, 2.56, 3.50), (4.47, 5.23, 0.30, 2.24)): A.face('pane', x0, z0, x1, z1, 0.13, glass)
        # a second door in the wide window: glass in a black frame, always shut
        for q in ((4.38, 0.14, 0.02, 4.47, 0.19, 2.34), (5.23, 0.14, 0.02, 5.32, 0.19, 2.34), (4.47, 0.14, 0.02, 5.23, 0.19, 0.30), (4.47, 0.14, 2.24, 5.23, 0.19, 2.34)): A.box('stile', *q, trim, 0.004)
        A.pipe('pull', [(4.52, 0.13, 0.95), (4.52, 0.07, 0.98), (4.52, 0.07, 1.27), (4.52, 0.13, 1.30)], 0.011, K.paint('#8b6d3c', 0.35, 0.9), 8, 3)
        # the entrance: pillars turned and carved, a black board across them with the name, over the doors a grille of iron
        E = At(K, DOOR, YO); X.band(E, 'rev', [(1.88, 0), (1.88, 4.30), (-1.88, 4.30), (-1.88, 0)], 0.0, 0.24, trim); E.box('board', -1.96, -0.11, 3.34, 1.96, 0.02, 4.30, trim, 0.008); P.along(E, 'crown', -1.96, 1.96, 4.22, [[0, 0.10], [0, 0.12], [0.05, 0.15], [0.09, 0.22], [0.15, 0.24], [0.17, 0.24], [0.17, 0.0]], trim); [E.box('crown_e', s * 1.96, -0.24, 4.31, s * 1.99, 0, 4.39, trim, 0.004) for s in (-1, 1)]; P.along(E, 'foot_m', -1.96, 1.96, 3.30, [[0, 0.02], [0, 0.12], [0.03, 0.15], [0.06, 0.15], [0.08, 0.11]], trim)
        cinz = 'cinzel_700'; X.letters(E, 'MATADOR', cinz, 0.50, 0.0, -0.11, 3.50, 0.030, lit, ivory, 0.004, 3, 1.02); X.letters(E, '7824', cinz, 0.235, 0.0, -0.11, 3.975, 0.016, lit, ivory, 0.0, 3, 1.25)
        def scroll(B, x, z, s, k, m):      # three waves, one behind the other, each rolled in at its end
            for i in range(3): c = x + s * (0.06 + 0.17 * i) * k; pts = [(c - s * 0.155 * k, -0.118, z + 0.030 * k), (c - s * 0.11 * k, -0.118, z - 0.022 * k), (c - s * 0.055 * k, -0.118, z - 0.048 * k)] + [(c + s * 0.056 * (1 - a / 11) * k * cs(a - math.pi / 2), -0.118, z + 0.056 * (1 - a / 11) * k * sn(a - math.pi / 2)) for a in [0.55 * j for j in range(16)]]; B.pipe('scroll', pts, [0.005 * k, 0.012 * k, 0.010 * k, 0.004 * k], m, 5, 1)
        for s in (-1, 1): scroll(E, s * 0.60, 4.06, s, 1.55, lit)
        for s in (-1, 1):
            x = s * 1.66; E.box('pil', x - 0.21, -0.075, 0, x + 0.21, 0.33, 3.34, trim, 0.008, 2); E.box('pil_b', x - 0.25, -0.115, 0, x + 0.25, 0.20, 0.34, trim, 0.010); E.box('pil_t', x - 0.25, -0.115, 3.06, x + 0.25, 0.20, 3.30, trim, 0.010); E.turn('col', [[0.085, 0.36], [0.095, 0.42], [0.070, 0.50], [0.062, 0.60], [0.085, 0.86], [0.066, 1.10], [0.060, 2.30], [0.080, 2.46], [0.062, 2.60], [0.090, 2.86], [0.105, 2.98], [0.105, 3.06]], x, -0.075, 0, trim, 16)
            for k in range(7): z = 1.22 + k * 0.15; E.pipe('leaf', [(x - 0.055, -0.13, z), (x + 0.0, -0.15, z + 0.05), (x + 0.055, -0.13, z + 0.10)], 0.010, trim, 5, 2)
            E.pipe('arm', [(x - s * 0.0, -0.11, 2.62), (x, -0.13 - 0.02, 2.70), (x + s * 0.0, -0.148, 2.78)], 0.012, iron, 6, 2)
        def lampost(B):      # an amber lamp on an iron arm
            B.box('plate', -0.03, -0.012, -0.10, 0.03, 0, 0.10, iron, 0.003); B.pipe('arm', [(0, 0, -0.05), (0, -0.07, -0.08), (0, -0.115, -0.03), (0, -0.115, 0.03)], 0.009, iron, 6, 3); B.turn('cup', [[0.012, 0.02], [0.05, 0.035], [0.055, 0.05]], 0, -0.115, 0, iron, 10); B.turn('glass', [[0.046, 0.05], [0.062, 0.10], [0.058, 0.16], [0.034, 0.21], [0.0, 0.225]], 0, -0.115, 0, amber, 12)
        for s in (-1, 1): lampost(E.at(s * 1.28, 0.30, 180, 2.66))
        # over the doors: iron bent in scrolls round a plain star
        G = E.at(0, 0.34, 180, 0); G.box('head', -1.45, 0, 2.62, 1.45, 0.10, 2.72, trim, 0.004)
        for s in (-1, 1):
            for x, z, k in ((0.30, 2.90, 1.0), (0.72, 3.05, 1.2), (1.12, 2.90, 1.0), (0.52, 3.20, 0.7), (1.10, 3.18, 0.7)): G.pipe('curl', [(s * (x + 0.13 * k * cs(a) * (1 - a / 9.5)), 0.03, z + 0.13 * k * sn(a) * (1 - a / 9.5)) for a in [j * 0.55 for j in range(15)]], 0.009, iron, 5, 1)
            G.pipe('sweep', [(s * 0.06, 0.03, 2.74), (s * 0.45, 0.03, 2.98), (s * 0.95, 0.03, 2.78), (s * 1.38, 0.03, 3.12)], 0.011, iron, 5, 4)
        G.turn('star', [[0.0, 0.0], [0.10, 0.01], [0.105, 0.03], [0.0, 0.055]], 0, 0.03, 3.02, silver, 14, 1); [G.pipe('ray', [(0, 0.0, 3.02), (0.19 * cs(k * math.pi / 4), 0.012, 3.02 + 0.19 * sn(k * math.pi / 4))], [0.016, 0.004], silver, 5, 1) for k in range(8)]; G.face('dark', -1.45, 2.72, 1.45, 3.34, 0.075, trim)
        for s in (-1, 1): E.box('jamb', s * 1.45, 0.30, 0, s * 0.885, 0.64, 2.66, trim, 0.006, 2); P.panels(E.at(0, 0.30), min(s * 1.44, s * 0.89), max(s * 1.44, s * 0.89), 0.05, 2.62, trim, 1, ((0.03, 0.30), (0.34, 0.97)), rail=0.09, thick=0.014)
        E.box('step', -1.9, -0.05, -0.05, 1.9, 0.62, 0.0, K.paint('#8d8a84', 0.8), 0.004)
        # round the corner: the small board, the narrow way in under it that is never opened
        c = SL - 1.75; X.band(SW, 'rev', [(c + 0.8, 0), (c + 0.8, 4.0), (c - 0.8, 4.0), (c - 0.8, 0)], 0.0, 0.5, trim); SW.box('board', c - 0.92, -0.10, 3.26, c + 0.92, 0.02, 4.06, trim, 0.008); P.along(SW, 'crown', c - 0.92, c + 0.92, 3.98, [[0, 0.09], [0, 0.11], [0.05, 0.14], [0.12, 0.20], [0.14, 0.0]], trim); X.letters(SW, 'MATADOR', cinz, 0.255, c, -0.10, 3.42, 0.024, lit, ivory, 0.002, 3, 1.02); X.letters(SW, '7824', cinz, 0.16, c, -0.10, 3.73, 0.014, ivory, ivory, 0, 3, 1.2); [scroll(SW, c + s * 0.36, 3.785, s, 0.82, lit) for s in (-1, 1)]
        SW.box('back', c - 0.8, 0.46, 0, c + 0.8, 0.5, 4.0, trim, 0); P.panels(SW.at(0, 0.46), c - 0.78, c + 0.78, 0.05, 3.2, trim, 2, ((0.03, 0.26), (0.30, 0.70), (0.74, 0.97)), rail=0.10, thick=0.02)
        # two spots of iron on the brick over the shop windows
        for x in (-9.3, -4.5, 0.95, 5.1): A.pipe('gooseneck', [(x, 0, 4.62), (x, -0.16, 4.70), (x, -0.24, 4.60)], 0.012, iron, 6, 3); A.turn('spot', [[0.058, -0.13], [0.055, -0.07], [0.030, 0.0]], x, -0.245, 4.60, iron, 12); A.turn('spot_l', [[0.052, 0.0], [0.0, 0.001]][::-1], x, -0.245, 4.485, K.glow('#ffd9a0', 5), 10)
        shone = br      # what these throw on the brick: a cone on the pier below each, and along the band over the windows
        for x, a0, a1 in ((-9.3, -9.90, -8.88), (-4.5, -4.98, -1.32), (0.95, 0.62, 1.32), (5.1, 1.46, 8.76)): q_ = -0.087 if a1 - a0 < 1.2 else -0.012; z0 = 1.6 if a1 - a0 < 1.2 else 3.93; X.wash(A, 'shone', a0, a1, z0, 4.34, q_, shone, lambda a, c, x=x: math.exp(-((a - x) / (0.16 + 0.24 * (4.5 - c))) ** 2) * math.exp(-((4.3 - c) / 1.5) ** 2) / (1 + 0.35 * (4.5 - c)), 8 if a1 - a0 < 1.2 else 30, 10 if a1 - a0 < 1.2 else 4)
    X.front(K, outside)
    def door(s):      # a leaf of the double door: black wood, a round-headed pane in it, a long iron pull
        def f(A):
            w, h = 0.873, 2.60; x = lambda a: s * a; n = 10; I = [(x(0.15), 0.62), (x(w - 0.13), 0.62), (x(w - 0.13), 1.98)] + [(x(w - 0.13 - 0.297 + 0.297 * cs(t)), 1.98 + 0.297 * sn(t)) for t in [math.pi * i / n for i in range(1, n)]] + [(x(0.15), 1.98)]; O = [(x(0.004), 0.012), (x(w), 0.012), (x(w), h), (x(0.004), h)]
            X.plate(A, 'leaf', O if s > 0 else O[::-1], [I if s > 0 else I[::-1]], 0.0, trim); X.plate(A, 'leaf_b', O if s > 0 else O[::-1], [I if s > 0 else I[::-1]], 0.05, trim, back=True); X.band(A, 'leaf_i', I if s > 0 else I[::-1], 0.0, 0.05, trim, True); X.band(A, 'leaf_o', O if s > 0 else O[::-1], 0.0, 0.05, trim, True, True)
            A.mesh('pane', [(p[0], 0.025, p[1]) for p in I], [tuple(range(len(I))) if s > 0 else tuple(reversed(range(len(I))))], glass)
            A.mold('bead', [(p[0], 0.0, p[1]) for p in (I if s > 0 else I[::-1])], (0, -1, 0), [[-0.03, 0.0], [-0.03, 0.012], [0.0, 0.014], [0.004, 0.0]], trim, closed=True); P.panels(A, min(x(0.10), x(w - 0.09)), max(x(0.10), x(w - 0.09)), 0.10, 0.56, trim, 1, ((0.08, 0.92),), rail=0.05, b=0.0, thick=0.006)
            A.pipe('pull', [(x(w - 0.065), 0.0, 0.92), (x(w - 0.065), -0.06, 0.96), (x(w - 0.065), -0.065, 1.20), (x(w - 0.065), -0.06, 1.42), (x(w - 0.065), 0.0, 1.46)], 0.012, silver, 8, 3); A.pipe('pull', [(x(w - 0.065), 0.05, 0.96), (x(w - 0.065), 0.10, 1.0), (x(w - 0.065), 0.10, 1.38), (x(w - 0.065), 0.05, 1.42)], 0.011, silver, 8, 3)
        return f
    A0.box('transom', DOOR - 1.47, 0.18, 2.62, DOOR + 1.47, 0.26, 3.37, black, 0.004); P.panels(At(K, DOOR, 0.26, 0), -1.43, 1.43, 2.64, 3.35, black, 3, ((0.10, 0.90),), rail=0.09, thick=0.016)      # over the doors, as one sees it from inside
    X.leaf(K, 'door_l', DOOR - 0.88, 0.36, 0.0, door(1)); X.leaf(K, 'door_r', DOOR + 0.88, 0.36, 0.0, door(-1))

    # ============================================================= the shell inside
    q = lambda n, v, m: K.add(n, v, [(0, 1, 2, 3)], m); up = lambda n, x0, y0, x1, y1, z, m: q(n, [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], m); dn = lambda n, x0, y0, x1, y1, z, m: q(n, [(x0, y1, z), (x1, y1, z), (x1, y0, z), (x0, y0, z)], m); L_, F_, R_, IN = At(K, -W, 0, 90), At(K, 0, D_, 180), At(K, W, 0, 270), At(K, 0, 0, 0)
    up('floor', -W, 0, W, D_, 0, floor); dn('ceil', -W, 0, W, D_, H, ceil); q('left', [(-W, 0, 0), (-W, D_, 0), (-W, D_, H), (-W, 0, H)], brick); q('right', [(W, D_, 0), (W, 0, 0), (W, 0, H), (W, D_, H)], brick)
    holes = [[(-x1, z0), (-x0, z0), (-x0, z1), (-x1, z1)] for x0, x1, z0, z1 in ((-4.96, -1.34, 0.60, 3.52), (-0.56, 0.46, 0.0, 3.52), (1.48, 8.66, 0.60, 3.52))]; X.plate(IN, 'front_in', [(-W, 0), (-0.46, 0), (-0.46, 3.52), (0.56, 3.52), (0.56, 0), (-DOOR - 1.45, 0), (-DOOR - 1.45, 3.34), (-DOOR + 1.45, 3.34), (-DOOR + 1.45, 0), (W, 0), (W, H), (-W, H)], [holes[0], holes[2]], 0.0, brick)
    # curtains of red velvet at both ends of the shop windows, a strip of the same across the first of them
    drape = K.mat('velvet', tint='#8f1d20', two=1, id='drape')
    for a, b in ((-4.98, -4.52), (-1.78, -1.32), (1.46, 2.02), (8.12, 8.68)): n = 22; K.add('drape', [(a + (b - a) * i / n, 0.17 + 0.035 * math.sin(i * 1.15 + a) + 0.012 * math.sin(i * 2.6), z) for z in (0.63, 1.5, 3.46) for i in range(n + 1)], [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(2) for i in range(n)], drape); K.smooth(K.col['shell'].objects[-1], 80)
    n = 48; K.add('drape', [(-4.9 + 3.5 * i / n, 0.13 + 0.018 * math.sin(i * 1.3), 2.36 if t else 2.02 + 0.10 * abs(math.sin(i * math.pi / 12))) for t in (0, 1) for i in range(n + 1)], [(i, i + 1, n + 2 + i, n + 1 + i) for i in range(n)], drape); K.smooth(K.col['shell'].objects[-1], 80); K.pipe('rod', [(-4.95, 0.15, 3.47), (-1.35, 0.15, 3.47)], 0.014, iron, 8, res=1); K.pipe('rod', [(1.45, 0.15, 3.47), (8.7, 0.15, 3.47)], 0.014, iron, 8, res=1)
    for a, b in ((-8.72, -1.42), (1.28, 5.02)): IN.box('ledge', a, -0.16, 0.58, b, 0.20, 0.62, dk, 0.006, 0)
    IN.box('door_n', -0.46, -0.03, 0.0, 0.56, 0.05, 3.5, dk, 0.004, 2)
    # beams, posts of fir with vines of iron on them, sheets of red velvet that take the noise, a dark frieze over the brick
    for y in (4.7, 9.6): P.beam(K, -W, y - 0.12, W, y + 0.12, H - 0.30, H, fir)
    POSTS = [(1.15, 2.55), (1.15, 11.35), (-3.9, 9.6), (-3.9, 4.7)]
    for x, y in POSTS: K.box('post', x - 0.125, y - 0.125, 0, x + 0.125, y + 0.125, H - (0.3 if y in (4.7, 9.6) else 0), fir, 0.012, 2); K.block(x - 0.13, y - 0.13, x + 0.13, y + 0.13, H)
    def vine(A):      # iron bent like a vine, cups for candles on it
        A.pipe('stem', [(0, -0.01, 0), (0.05, -0.03, 0.25), (-0.05, -0.03, 0.55), (0.05, -0.03, 0.85), (-0.02, -0.03, 1.15), (0.03, -0.02, 1.35)], [0.013, 0.011, 0.006], silver, 6, 4)
        for x, z, k, s in ((0.02, 0.18, 0.9, 1), (-0.02, 0.42, 1.0, -1), (0.02, 0.70, 1.0, 1), (-0.02, 0.98, 0.9, -1), (0.0, 1.20, 0.7, 1)): A.pipe('curl', [(x + s * (0.10 * k - 0.085 * k * cs(a) * (1 - a / 8)), -0.03 - 0.004 * a, z + 0.085 * k * sn(a) * (1 - a / 8)) for a in [j * 0.6 for j in range(11)]], 0.006, silver, 5, 1)
        for s, z in ((1, 0.62), (-1, 0.78), (1, 0.95), (-1, 0.40)): A.pipe('arm', [(0, -0.03, z - 0.08), (s * 0.09, -0.06, z - 0.10), (s * 0.17, -0.08, z - 0.03), (s * 0.17, -0.08, z)], 0.006, silver, 5, 3); A.turn('cup', [[0.008, 0.0], [0.034, 0.012], [0.038, 0.05], [0.034, 0.05], [0.030, 0.018], [0.0, 0.016]], s * 0.17, -0.08, z, silver, 10); A.turn('wax', [[0.024, 0.016], [0.024, 0.06], [0.0, 0.062]], s * 0.17, -0.08, z, K.paint('#e9dcc0', 0.6), 8)
    own(K, 'mt_vine', vine)
    for x, y in POSTS: [K.put('mt_vine', *D.to(x, y, h, 0.126), 1.45, h=h, solid=False) for h in ((180, 270) if x > 0 else (90, 180))]
    baf = own(K, 'mt_baffle', lambda A: X.slab(A, 'baffle', 1.15, 0.62, 0.02, -0.03, 0.03, velvet, 0.012, 2))
    for i in range(6):
        for x in (-6.6, -1.6, 3.9, 7.0):
            y = 1.3 + i * 2.35
            if abs(y - 4.7) < 0.5 or abs(y - 9.6) < 0.5: y += 0.75
            K.put(baf, x, y, H - 0.22, h=180 + r.uniform(-1, 1), solid=False); [K.pipe('wire', [(x + dx, y, H - 0.19), (x + dx, y, H)], 0.002, iron, 3, res=1) for dx in (-0.45, 0.45)]
    carve = K.mat('wall_pressed', tint='#231f1d', plain=1, size=0.5)
    RB = At(K, W, D_ / 2, 270); RB.box('frieze', -D_ / 2, -0.09, 3.68, D_ / 2, 0, 3.98, black, 0.008); RB.face('frieze_c', -D_ / 2 + 0.05, 3.72, D_ / 2 - 0.05, 3.94, -0.0915, carve); P.along(RB, 'frieze_m', -D_ / 2, D_ / 2, 3.98, [[0, 0.09], [0.03, 0.14], [0.08, 0.16], [0.10, 0.0]], black)
    # pipes of the air, black and wide, with round mouths
    for x, y0, y1 in ((-2.6, 0.9, D_ - 0.3), (4.5, 1.2, D_ - 1.2)): P.duct(A0, [(x, y0, H - 0.52), (x, y1, H - 0.52)], 0.21, iron, black, H)
    mouth = own(K, 'mt_mouth', lambda A: [A.turn('stub', [[0.17, -0.10], [0.17, 0.10]], 0, 0, 0, iron, 20), A.turn('rim', [[0.14, -0.13], [0.30, -0.19], [0.32, -0.19], [0.31, -0.17], [0.17, -0.10]], 0, 0, 0, iron, 24), A.turn('cone', [[0.0, -0.215], [0.21, -0.215], [0.20, -0.20], [0.05, -0.12]], 0, 0, 0, iron, 24)])
    for x, y in ((-2.6, 2.4), (-2.6, 7.2), (-2.6, 12.0), (4.5, 3.2), (4.5, 9.8)): K.put(mouth, x, y, H - 0.80, solid=False)

    # ============================================================= the fire in the middle
    FX, FY = 1.15, 7.0; Q = At(K, FX, FY); Q.turn('well', [[0.52, 0.0], [0.52, 0.90], [0.56, 0.93]], 0, 0, 0, drum, 36); [Q.turn('rim', [[0.522, z], [0.532, z + 0.01], [0.532, z + 0.05], [0.522, z + 0.06]], 0, 0, 0, drum, 36) for z in (0.05, 0.80)]; Q.turn('rim', [[0.40, 0.94], [0.86, 0.94], [0.88, 0.955], [0.88, 0.99], [0.86, 1.005], [0.42, 1.005], [0.40, 0.99], [0.40, 0.94]], 0, 0, 0, K.paint('#3a332d', 0.34, 0.6), 44); Q.turn('ash', [[0.41, 0.90], [0.0, 0.90]], 0, 0, 0, K.paint('#1d1816', 0.95), 24)
    B_ = At(K, FX, FY - 0.525, 180); B_.box('hatch', -0.17, -0.02, 0.18, 0.17, 0, 0.58, drum, 0.006); B_.pipe('latch', [(0.12, -0.02, 0.36), (0.12, -0.05, 0.37), (0.12, -0.05, 0.42), (0.12, -0.02, 0.43)], 0.007, silver, 6, 1)
    hood = [[0.60, 1.98], [0.60, 1.93], [0.58, 1.93], [0.575, 1.99], [0.42, 2.38], [0.24, 2.90], [0.185, 3.05], [0.185, 3.42]]; Q.turn('dome', [[0.595, 1.94], [0.605, 1.94], [0.60, 1.99]] + hood[3:], 0, 0, 0, drum, 36, smooth=30); Q.turn('inside', [[0.0, 3.02], [0.16, 3.0], [0.39, 2.38], [0.55, 1.99], [0.595, 1.94]], 0, 0, 0, K.paint('#0f0e0e', 0.9), 28); A0.pipe('flue', [(FX, FY, 3.40), (FX, FY + 0.02, 3.56), (FX + 0.02, FY + 0.18, 3.68), (FX + 0.02, FY + 0.5, 3.70)], 0.186, drum, 18, 3); P.duct(A0, [(FX + 0.02, FY + 0.5, 3.70), (FX + 0.02, D_ - 0.05, 3.70)], 0.185, drum, black, H); K.block(FX - 0.62, FY - 0.62, FX + 0.62, FY + 0.62, 1.0); K.block(FX - 0.88, FY - 0.34, FX + 0.88, FY + 0.34, 1.0)
    # its cage of wire, four rods bent like flames that carry the hood
    n = 30; [Q.pipe('mesh', [(0.39 * cs(a), 0.39 * sn(a), 0.94), (0.39 * cs(a), 0.39 * sn(a), 1.66)], 0.0032, iron, 3, 1) for a in [math.tau * i / n for i in range(n)]]; [Q.pipe('mesh', [(0.392 * cs(a), 0.392 * sn(a), z) for a in [math.tau * i / 24 for i in range(24)]], 0.0032 if 0.96 < z < 1.6 else 0.008, iron, 4, 1, cyclic=True) for z in [0.95 + 0.0785 * j for j in range(10)]]
    for a0 in (45, 135, 225, 315): a = a0 * P.D2R; Q.pipe('flame_rod', [((0.60 + 0.03 * math.sin(k * 1.9 + a0)) * cs(a + 0.05 * math.sin(k * 2.3)), (0.60 + 0.03 * math.sin(k * 1.9 + a0)) * sn(a + 0.05 * math.sin(k * 2.3)), 1.0 + k * 0.135) for k in range(8)], [0.022, 0.018, 0.012], silver, 6, 3); [Q.pipe('flame_b', [(0.60 * cs(a + d), 0.60 * sn(a + d), 1.0), (0.62 * cs(a + d * 1.8), 0.62 * sn(a + d * 1.8), 1.22), (0.60 * cs(a + d * 1.2), 0.60 * sn(a + d * 1.2), 1.46)], [0.016, 0.005], silver, 5, 3) for d in (-0.10, 0.10)]
    coal = K.paint('#2b2422', 0.95); ember = K.glow('#ff5a1a', 2.5); R = __import__('random').Random(3)
    for k in range(34):
        a, d = R.random() * math.tau, 0.33 * R.random() ** 0.5; s = R.uniform(0.035, 0.065); x, y, z = d * cs(a), d * sn(a), 0.915 + R.uniform(0, 0.05); V = [(x + s * dx * R.uniform(0.7, 1.2), y + s * dy * R.uniform(0.7, 1.2), z + s * dz * R.uniform(0.6, 1.0)) for dx, dy, dz in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -0.6))]; Q.mesh('coal', V, [(0, 2, 4), (2, 1, 4), (1, 3, 4), (3, 0, 4), (2, 0, 5), (1, 2, 5), (3, 1, 5), (0, 3, 5)], ember if k % 4 == 0 else coal)
    P.fire(K, FX, FY, 0.94, 180, 0.56, 0.42); P.fire(K, FX, FY, 0.94, 90, 0.50, 0.36); [K.lamp('bulb', FX + dx, FY + dy, 1.16, lm=420, k=2000, r=0.10) for dx, dy in ((0.12, 0.05), (-0.12, -0.06))]

    # ============================================================= the high tables that run into it, black chairs with slats
    chairf = X.slat_chair
    own(K, 'mt_high', chairf(0.76, 1.20, blk), solid=[[-0.24, -0.23, 0.24, 0.30, 1.1]], seat=dict(x=0, y=0, z=0.76)); own(K, 'mt_chair', chairf(0.46, 0.93, honey, 0.45), solid=[[-0.25, -0.23, 0.25, 0.32, 0.9]], seat=dict(x=0, y=0, z=0.46))
    sunny = [K.mat('wood_mahogany', tint=c, coat=0.8, rough=0.45) for c in ('#c9814a', '#8e3f26', '#e0a05a', '#5f2a1c')]
    def rays(A, w, d, z, t):      # a table top laid out of wedges of four woods that run out from its middle to its rim, a dark band round it
        X.slab(A, 'rim', w, d, 0.02, z - t, z, dk, 0.008, 3); m = 20; hw, hd = w / 2 - 0.05, d / 2 - 0.05; per = []
        for i in range(m + 1): a = math.tau * i / m + 0.05; c, s = cs(a), sn(a); k = min(hw / max(1e-6, abs(c)), hd / max(1e-6, abs(s))); per.append((c * k, s * k))
        cor = [(hw, hd), (-hw, hd), (-hw, -hd), (hw, -hd)]
        for i in range(m):
            a, b = per[i], per[i + 1]; mid = [q for q in cor if (a[0] * q[1] - a[1] * q[0]) > 1e-6 and (q[0] * b[1] - q[1] * b[0]) > 1e-6 and a[0] * q[0] + a[1] * q[1] > 0]; A.mesh('ray', [(0, 0, z + 0.0006), (*a, z + 0.0006), *[(*q, z + 0.0006) for q in mid], (*b, z + 0.0006)], [tuple(range(3 + len(mid)))], sunny[i % 4])
    def mid_leg(A, z, base): A.turn('post', [[0.045, 0.02], [0.045, z]], 0, 0, 0, iron, 10); A.box('foot', -base, -0.16, 0, base, 0.16, 0.018, iron, 0.004); A.box('foot', -0.16, -base, 0, 0.16, base, 0.017, iron, 0.004)
    HT = [(FX, 4.55, 1.70 * 2, 'a'), (FX, 9.45, 1.70 * 2, 'b')]      # the two long ones (middle, length)
    for x, y, l, t in HT:
        K.box('high_t', x - 0.40, y - l / 2 + 0.10, 0.99, x + 0.40, y + l / 2 - 0.10, 1.05, gloss, 0.010, 2); K.block(x - 0.40, y - l / 2 + 0.1, x + 0.40, y + l / 2 - 0.1, 1.05)
        for dy in (-0.95, 0.95): B = At(K, x, y + dy); mid_leg(B, 0.99, 0.26)
        for i, dy in enumerate((-1.18, -0.39, 0.40, 1.19)):
            if abs(y + dy - 2.55) < 0.35 or abs(y + dy - 11.35) < 0.35: continue
            tid = 'h%s%d' % (t, i); K.mark('table', x, y + dy, 1.05, id=tid, w=0.8, d=0.7)
            for s in (-1, 1): e = K.slack(x + s * 0.62, y + dy, 270 if s > 0 else 90, 0.03, 8); K.put('mt_high', e[0], e[1], h=e[2]); K.mark('seat', x + s * 0.62, y + dy, 0.76, 270 if s > 0 else 90, table=tid, sort='stool', at=[round(x + s * 1.22, 3), round(y + dy, 3)], plate=[round(x + s * 0.20, 3), round(y + dy, 3)])
        for dy in (-0.75, 0.85): K.put('menu_stand', x + 0.05, y + dy, 1.052, h=r.uniform(0, 360), solid=False); K.put('salt_pepper_glass', x - 0.10, y + dy + 0.05, 1.052, h=r.uniform(0, 360), solid=False)

    # ============================================================= the bar along the brick on the right
    def bottles(seed):
        def f(A):
            R = __import__('random').Random(seed); G = [K.glass(c) for c in ('#ecca86', '#d9993f', '#f0ecdf', '#5f8c4a', '#a05c22', '#f5f2ea', '#5a88a8', '#3a2c22')]; Lb = [K.paint(c, 0.6) for c in ('#f2ecd9', '#e2cf9a', '#29303a', '#a3382c', '#1e1c1c')]; Cp = [K.paint(c, 0.4) for c in ('#1c1a18', '#a98448', '#7d3a28')]
            for i in range(9): x = -0.42 + i * 0.105 + R.uniform(-.008, .008); q_, h = R.uniform(0.033, 0.046), R.uniform(0.22, 0.31); s_ = h * R.uniform(0.52, 0.70); y = R.uniform(-.02, .02); A.turn('glass', [[q_ * 0.94, 0.0], [q_, 0.008], [q_, s_], [q_ * 0.70, s_ + 0.028], [0.014, s_ + 0.05], [0.013, h - 0.03]], x, y, 0, R.choice(G), 9, smooth=50); A.turn('label', [[q_ + 0.0008, s_ * 0.22], [q_ + 0.0008, s_ * R.uniform(0.55, 0.85)]], x, y, 0, R.choice(Lb), 9, smooth=50); A.turn('cap', [[0.015, h - 0.035], [0.016, h], [0.0, h]], x, y, 0, R.choice(Cp), 7)
        return f
    [own(K, 'mt_bottles%d' % i, bottles(21 + i)) for i in range(3)]
    BY0, BY1, BXF = 2.6, 11.6, 6.75; BR = At(K, W, (BY0 + BY1) / 2, 270); hl = (BY1 - BY0) / 2
    K.box('bar_b', BXF, BY0, 0.10, BXF + 0.50, BY1, 1.0, dk, 0.004, 1); FB = At(K, BXF, (BY0 + BY1) / 2, 270); P.beads(FB, -hl, hl, 0.14, 0.92, redfir, 0.10, 0.0, 0.004, 0.018); FB.box('bar_r', -hl, -0.03, 0.92, hl, 0, 1.0, dk, 0.004, 0); FB.box('bar_p', -hl, -0.03, 0.10, hl, 0, 0.16, dk, 0.004, 0); K.box('bar_t', BXF - 0.24, BY0 - 0.10, 1.0, BXF + 0.56, BY1 + 0.10, 1.065, gloss, 0.012, 2); K.box('bar_toe', BXF + 0.05, BY0 + 0.02, 0, BXF + 0.48, BY1 - 0.02, 0.10, black); K.block(BXF - 0.05, BY0 - 0.1, BXF + 0.56, BY1 + 0.1, 1.06); P.foot_rail(FB, -hl + 0.1, hl - 0.1, 0.17, 0.16, iron, 1.4)
    BR.box('low', -hl, -0.55, 0.08, hl, 0, 0.92, black, 0.004); BR.box('low_t', -hl - 0.02, -0.58, 0.92, hl + 0.02, 0, 0.96, stone, 0.005); K.block(W - 0.6, BY0, W, BY1, 2.2)
    tiers = (1.24, 1.60, 1.96); pil = (-hl, -1.5, 1.5, hl)
    for z in tiers:
        for a, b in zip(pil, pil[1:]): BR.box('shelf', a + 0.12, -0.30, z - 0.035, b - 0.12, 0, z, dk, 0.004, 0); BR.box('led', a + 0.16, -0.045, z - 0.042, b - 0.16, -0.03, z - 0.035, warm, 0); P.strip_light(BR, a + 0.16, b - 0.16, -0.05, z + 0.012, 380, 2100, n=1, down=False); [BR.put('mt_bottles%d' % ((i + int(z * 10)) % 3), a + 0.66 + i * (b - a - 1.32) / 1.0 if (b - a) < 0 else a + 0.62 + i * 0.98, -0.16, z, solid=False) for i in range(int((b - a - 0.3) / 0.98))]
    for x in pil:      # iron pillars between the shelves, a lit window of amber in each
        BR.box('pil', x - 0.13, -0.16, 0.96, x + 0.13, 0, 3.68, iron, 0.010, 2); BR.face('pil_c', x - 0.115, 2.10, x + 0.115, 3.62, -0.1615, carve); BR.box('pil_n', x - 0.055, -0.168, 1.36, x + 0.055, -0.15, 1.78, amber, 0.004); [BR.box('pil_f', x + s * 0.055, -0.178, 1.32, x + s * 0.075, -0.15, 1.82, silver, 0.003, 2) for s in (-1, 1)]; [BR.box('pil_f', x - 0.075, -0.178, z, x + 0.075, -0.15, z + 0.03, silver, 0.003, 0) for z in (1.30, 1.80)]
        BR.at(x, -0.165, 180, 1.98).put('mt_vine', 0, 0, 0, s=0.82, solid=False)
    # windows of colored glass over the shelves: a sun, a bird of flame, a great flower, cut into pieces of amber, orange, white and red
    lead = K.paint('#1c1a1a', 0.45, 0.6); pal = [K.glow(c, g) for c, g in (('#ffb428', 1.5), ('#f58a1f', 1.4), ('#fff0c8', 1.6), ('#ffd25a', 1.6), ('#c9241c', 0.9), ('#e85a1a', 1.1))]
    def window(B, a, z0, w, h, kind):
        import random as rm; R = rm.Random(kind * 7 + 1); N = 9; pts = {}; cx, cz = 0.5, (0.52, 0.45, 0.6)[kind]
        rings = [0.0, 0.16, 0.34, 0.60, 1.2]; segs = (12, 10, 14)[kind]; clampv = lambda p: (min(1, max(0, p[0])), min(1, max(0, p[1])))
        def at(i, j): a_ = math.tau * (j % segs) / segs + 0.13 * i; q_ = rings[i] * (1.0 + (0.22 if (j % 2) else -0.10) * (i in (2, 3))); return clampv((cx + q_ * cs(a_) * (h / w) * 0.72, cz + q_ * sn(a_) * 0.9))
        for i in range(4):
            for j in range(segs):
                P4 = [at(i, j), at(i, j + 1), at(i + 1, j + 1), at(i + 1, j)] if i else [(cx, cz), at(1, j + 1), at(1, j)]; Z = [(a - w / 2 + u * w, -0.05, z0 + v * h) for u, v in P4]; ar = sum(Z[k][0] * Z[(k + 1) % len(Z)][2] - Z[(k + 1) % len(Z)][0] * Z[k][2] for k in range(len(Z)))
                if abs(ar) < 1e-4: continue
                m = pal[4] if (i == 1 and (kind != 0 or j % 2)) else pal[2] if (i == 2 and j % 2 == 0) else pal[R.choice((0, 1, 3, 3, 0, 5))]; B.mesh('piece', Z, [tuple(range(len(Z))) if ar > 0 else tuple(reversed(range(len(Z))))], m)
                for p0, p1 in zip(Z, Z[1:] + Z[:1]):
                    if (Vector(p0) - Vector(p1)).length > 0.02 and not (abs(p0[0] - p1[0]) < 1e-5 and abs(abs(p0[0] - a) - w / 2) < 1e-4) and not (abs(p0[2] - p1[2]) < 1e-5 and (abs(p0[2] - z0) < 1e-4 or abs(p0[2] - z0 - h) < 1e-4)): B.pipe('lead', [(p0[0], -0.053, p0[2]), (p1[0], -0.053, p1[2])], 0.006, lead, 3, 1, caps=False)
        B.mold('w_frame', [(a + w / 2, -0.03, z0), (a + w / 2, -0.03, z0 + h), (a - w / 2, -0.03, z0 + h), (a - w / 2, -0.03, z0)], (0, -1, 0), [[0.012, 0.0], [0.012, 0.045], [-0.05, 0.055], [-0.07, 0.03], [-0.07, -0.03]], silver, closed=True); [B.pipe('w_curl', [(a + s * (w / 2 + 0.05 + 0.05 * math.sin(k * 1.3)), -0.06, z0 + h * k / 9) for k in range(10)], 0.009, silver, 5, 3) for s in (-1, 1)]; B.lamp('panel', a, -0.20, z0 + h / 2, lm=520, k=2300, w=w * 0.8, d=h * 0.8, aim=(a, -3.0, z0 + h / 2 - 1.2))
    for i, a in enumerate((-3.0, 0.0, 3.0)): window(BR, a if i != 1 else -0.62, 2.16, 1.38 if i != 1 else 1.10, 1.46, i)
    BR.put('tv', 0.72, 0, 2.72, s=0.78, solid=False)
    for i in range(10): y = BY0 + 0.55 + i * 0.88; e = K.slack(BXF - 0.55, y, 90, 0.03, 9); K.put('mt_high', e[0], e[1], h=e[2]); K.mark('table', BXF - 0.02, y, 1.065, id='b%d' % i, w=0.36, d=0.7); K.mark('seat', BXF - 0.55, y, 0.76, 90, table='b%d' % i, sort='stool', at=[round(BXF - 1.18, 3), round(y, 3)], plate=[round(BXF - 0.02, 3), round(y, 3)])
    K.put('beer_tap_old', BXF + 0.34, 7.0, 1.065, h=270, solid=False); K.put('till_vintage', W - 0.32, 10.9, 0.96, h=270, solid=False); [K.put(n_, BXF + 0.36, y, 1.065, h=270, solid=False) for n_, y in (('straws', 5.3), ('shaker', 5.55), ('bar_tools', 8.8), ('jug', 9.9))]; [K.put('fruit_lime', BXF + 0.33 + r.uniform(-.06, .06), 4.3 + r.uniform(-.09, .09), 1.065 + (0.05 if k > 4 else 0), solid=False) for k in range(7)]; K.put('bowl_wood', BXF + 0.33, 4.3, 1.062, solid=False)

    # ============================================================= booths of boards along the brick on the left, a great dark mirror over them
    BT = (3.25, 5.15, 7.05, 8.95, 10.85); bd = 1.90; X0 = -W; pad = K.mat('leather', tint='#3a1f1a'); topm = K.paint('#4a4440', 0.6)
    for i in range(6):      # the high walls between the booths, a seat on each side
        y = BT[0] - bd / 2 + i * bd; A = At(K, X0, y, 90); hb = 1.32; A.box('wall', -0.05, -1.50, 0, 0.05, 0, hb, dk, 0.004, 2); [P.beads(A.at(s * 0.05, -0.75, 90 if s > 0 else 270), -0.74, 0.74, 0.52, hb - 0.02, redfir, 0.095, 0.0, 0.004, 0.012) for s in (-1, 1)]; A.box('end', -0.065, -1.53, 0, 0.065, -1.48, hb, redfir, 0.006, 2); A.box('cap', -0.085, -1.56, hb, 0.085, 0, hb + 0.05, K.mat('wood_floor_worn', tint='#8d8378'), 0.006, 1)
        for s in (-1, 1):
            if (i == 0 and s < 0) or (i == 5 and s > 0): continue
            a0, a1 = sorted((s * 0.062, s * 0.50)); A.box('seat', a0, -1.46, 0.40, a1, 0, 0.44, dk, 0.004, 1); A.box('front', a1 - 0.03 if s > 0 else a0, -1.46, 0.08, a1 if s > 0 else a0 + 0.03, 0, 0.40, redfir, 0.003, 2); A.box('pad', a0 + 0.01, -1.45, 0.44, a1 + 0.012 * s if s > 0 else a1 - 0.01, -0.01, 0.50, pad, 0.02, None)
        K.block(X0, y - 0.05, X0 + 1.55, y + 0.05, hb)
        if 0 < i: K.block(X0, y - 0.5, X0 + 1.46, y - 0.05, 0.5)
        if i < 5: K.block(X0, y + 0.05, X0 + 1.46, y + 0.5, 0.5)
    for i, y in enumerate(BT):
        t = 'v%d' % i; own(K, 'mt_booth', lambda A: (X.slab(A, 'top', 0.72, 1.38, 0.03, 0.71, 0.755, gloss, 0.008, 3), A.box('brace', -0.02, 0.18, 0.30, 0.02, 0.24, 0.71, iron, 0.004), A.pipe('post', [(0, -0.35, 0.0), (0, -0.35, 0.71)], 0.035, iron, 8, 1))); K.put('mt_booth', X0 + 0.71, y, h=90); K.mark('table', X0 + 0.71, y, 0.755, id=t, w=1.38, d=0.72); K.block(X0, y - 0.36, X0 + 1.40, y + 0.36, 0.75)
        for s in (-1, 1): [K.mark('seat', X0 + dx, y + s * 0.62, 0.50, 180 if s > 0 else 0, table=t, sort='booth', at=[round(X0 + 1.86, 3), round(y + s * 0.40, 3)], plate=[round(X0 + dx, 3), round(y + s * 0.20, 3)]) for dx in (0.42, 1.02)]
        K.put('menu_stand', X0 + 0.16, y - 0.1, 0.757, h=90, solid=False); K.put('salt_pepper_glass', X0 + 0.15, y + 0.12, 0.757, h=90, solid=False); K.put('sauce_hot', X0 + 0.14, y + 0.24, 0.757, solid=False)
    LB = At(K, -W, 7.05, 90); P.beads(LB, -4.75, 4.75, 0.0, 1.36, dk, 0.10, 0.0, 0.004, 0.012); LB.box('dado', -4.75, -0.05, 1.36, 4.75, 0, 1.41, dk, 0.006, 0); mir = K.paint('#d8d6d0', 0.04, 1.0, name='mirror')
    LB.mold('frame', [(1.5, 0, 1.78), (1.5, 0, 3.12), (-1.5, 0, 3.12), (-1.5, 0, 1.78)], (0, -1, 0), [[0.0, 0.0], [0.0, 0.05], [-0.04, 0.08], [-0.09, 0.06], [-0.13, 0.09], [-0.18, 0.07], [-0.20, 0.0]], K.mat('wood_walnut', tint='#2c1f19'), closed=True); LB.face('mirror', -1.5, 1.78, 1.5, 3.12, -0.014, mir); K.mark('mirror', -W + 0.015, 7.05, 2.45, 90, w=3.0, hh=1.34); [LB.at(s * 2.6, 0, 180, 1.70).put('mt_vine', 0, 0, 0, s=0.9, solid=False) for s in (-1, 1)]
    for a, sl in ((-4.0, 'art1'), (4.05, 'art2')): P.board(LB, sl, a, 2.45, 0.78, 1.10, black, frame=0.05, deep=0.03, passe=0.0)

    # ============================================================= the far end: weathered boards, then red plaster under ochre, cut off aslant; tables with suns laid in them
    FB_ = At(K, 0, D_, 180)
    # as seen from the room looking in: left part boards (x from -W to 0.6), right part plaster
    WB = At(K, (-W + 0.4) / 2, D_, 180); WB.face('barn', -(W + 0.4) / 2, 0.0, (W + 0.4) / 2, H, 0.0, barn); WB.box('b_cap', -(W + 0.4) / 2, -0.05, 1.10, (W + 0.4) / 2, 0, 1.16, dk, 0.005, 0); P.beads(WB, -(W + 0.4) / 2, (W + 0.4) / 2, 0.0, 1.10, dk, 0.10, 0.0, 0.004, 0.034)
    X.plate(FB_, 'red', [(0.4, 0), (W, 0), (W, 1.95), (3.4, 3.75), (0.4, 3.75)], [], -0.002, redp); X.plate(FB_, 'ochre', [(W, 1.95), (W, H), (0.4, H), (0.4, 3.75), (3.4, 3.75)], [], -0.001, yel); FB_.mold('edge', [(W, -0.002, 1.95), (3.4, -0.002, 3.75), (0.4, -0.002, 3.75)], (0, -1, 0), [[-0.02, 0.0], [-0.02, 0.025], [0.02, 0.025], [0.02, 0.0]], dk); P.beads(At(K, (W + 0.4) / 2, D_, 180), -(W - 0.4) / 2, (W - 0.4) / 2, 0, 1.05, dk, 0.10, 0.0, 0.004, 0.02); FB_.box('r_cap', 0.4, -0.05, 1.05, W, 0, 1.10, dk, 0.005, 0)
    K.box('corner', 0.33, D_ - 0.16, 0, 0.47, D_, H, fir, 0.008, 2)
    for x, sl in ((2.0, 'art3'), (3.55, 'art4'), (5.1, 'art2')): P.board(FB_, sl, x, 2.15, 0.70, 1.0, black, frame=0.05, deep=0.03)
    WB.mold('frame', [(1.05, -0.02, 1.55), (1.05, -0.02, 3.0), (-0.35, -0.02, 3.0), (-0.35, -0.02, 1.55)], (0, -1, 0), [[0.0, 0.0], [0.0, 0.03], [-0.11, 0.035], [-0.12, 0.0]], barn, closed=True); WB.face('mirror', -0.35, 1.55, 1.05, 3.0, -0.030, mir); K.mark('mirror', (-W + 0.4) / 2 + 0.35, D_ - 0.032, 2.27, 180, w=1.4, hh=1.45); WB.at(-1.35, -0.022, 180, 1.55).put('mt_vine', 0, 0, 0, s=0.95, solid=False); [WB.at(a, -0.022, 180, 1.60).put('mt_vine', 0, 0, 0, s=0.9, solid=False) for a in (2.6,)]
    def suntable(A): rays(A, 1.25, 0.82, 0.76, 0.05); [A.turn('post', [[0.036, 0.02], [0.036, 0.71]], x, 0, 0, iron, 10) for x in (-0.36, 0.36)]; [A.box('foot', x - 0.05, -0.30, 0, x + 0.05, 0.30, 0.022, iron, 0.004) for x in (-0.36, 0.36)]
    own(K, 'mt_sun', suntable, solid=[[-0.62, -0.41, 0.62, 0.41, 0.76]]); own(K, 'mt_two', lambda A: (rays(A, 0.78, 0.78, 0.76, 0.05), mid_leg(A, 0.71, 0.27)), solid=[[-0.39, -0.39, 0.39, 0.39, 0.76]])
    def four(x, y, t, turn=0):
        K.put('mt_sun', x, y, h=180 + turn); K.mark('table', x, y, 0.76, id=t, w=1.25 if not turn else 0.82, d=0.82 if not turn else 1.25); K.put('menu_stand', x + 0.05, y, 0.762, h=30, solid=False); K.put('salt_pepper_glass', x - 0.12, y + 0.04, 0.762, h=70, solid=False)
        for s in (-1, 1):
            for d in (-0.31, 0.31):
                if turn: D.seat(K, 'mt_chair', x + s * 0.41, y + d, 270 if s > 0 else 90, t, 0.24, 0.46, by=0.03, deg=7, plate=0.19, at=[x + s * 0.72, y + d * 3.1])
                else: D.seat(K, 'mt_chair', x + d, y + s * 0.41, 180 if s > 0 else 0, t, 0.24, 0.46, by=0.03, deg=7, plate=0.19, at=[x + d * 3.1, y + s * 0.72])
    def pair(x, y, t, h):
        K.put('mt_two', x, y, h=h); K.mark('table', x, y, 0.76, id=t, w=0.78, d=0.78); K.put('salt_pepper_glass', x + 0.05, y + 0.05, 0.762, solid=False)
        for a in (h, h + 180): e = D.to(x, y, a, -0.39); D.seat(K, 'mt_chair', e[0], e[1], a % 360, t, 0.24, 0.46, by=0.03, deg=7, plate=0.19)
    four(-4.05, 7.15, 'm0', 90); four(-3.2, 12.55, 'm1'); four(-5.9, 12.95, 'm2'); four(3.6, 12.75, 'm3'); four(-3.15, 2.05, 'm4'); pair(6.6, 13.0, 'm5', 90)

    # ============================================================= lanterns, no two chains of the same length
    def onion(A):      # amber glass blown into an iron cage
        A.K.tone(A.turn('shade', [[0.045, -0.115], [0.085, -0.085], [0.108, -0.02], [0.100, 0.055], [0.066, 0.105]], 0, 0, 0, amber, 16), lambda x, y, z: 0.45 + 0.55 * math.exp(-((z + 0.01) / 0.07) ** 2)); A.turn('cap', [[0.072, 0.10], [0.078, 0.115], [0.05, 0.15], [0.022, 0.19], [0.0, 0.20]], 0, 0, 0, iron, 14); A.turn('tail', [[0.0, -0.20], [0.012, -0.185], [0.020, -0.16], [0.012, -0.145], [0.042, -0.125], [0.050, -0.11], [0.044, -0.105]], 0, 0, 0, iron, 12); [A.pipe('rib', [(0.050 * cs(a), 0.050 * sn(a), -0.115), (0.092 * cs(a), 0.092 * sn(a), -0.085), (0.115 * cs(a), 0.115 * sn(a), -0.02), (0.107 * cs(a), 0.107 * sn(a), 0.055), (0.072 * cs(a), 0.072 * sn(a), 0.108)], 0.004, iron, 4, 2) for a in [math.tau * k / 6 for k in range(6)]]
    def moor(A):      # pierced silver with six sides, a dome over it and one under it, colored glass in its corners
        n = 6; pm = K.mat('metal_pierced', tint='#e8e2d6', size=0.10, id='moor'); inner = K.glow('#ffc880', 1.1); ring = lambda q, z: [(q * cs(math.tau * i / n), q * sn(math.tau * i / n), z) for i in range(n)]
        def skin(P1, P2, m, nm): k = len(P1); A.mesh(nm, P1 + P2, [(i, (i + 1) % k, k + (i + 1) % k, k + i) for i in range(k)], m)
        skin(ring(0.150, -0.13), ring(0.165, 0.13), inner, 'inner'); A.turn('dome', [[0.170, 0.13], [0.150, 0.17], [0.09, 0.22], [0.05, 0.27], [0.03, 0.31], [0.0, 0.33]], 0, 0, 0, silver, 12); A.turn('bowl', [[0.0, -0.36], [0.012, -0.33], [0.028, -0.29], [0.035, -0.25], [0.10, -0.18], [0.155, -0.13]], 0, 0, 0, silver, 12); gems = [K.glow(c, 1.3) for c in ('#d8281c', '#2a8a4a', '#2a5ad0', '#f0a020')]
        for i in range(n):
            a, b = math.tau * i / n, math.tau * (i + 1) / n; A.pipe('edge', [(0.155 * cs(a), 0.155 * sn(a), -0.14), (0.170 * cs(a), 0.170 * sn(a), 0.14)], 0.009, silver, 5, 1)
            m_ = (a + b) / 2; h = 90 - math.degrees(m_); B = At(K, A.p(0.143 * cs(m_), 0.143 * sn(m_)).x, A.p(0.143 * cs(m_), 0.143 * sn(m_)).y, h, A.z); [B.face('gem', s * 0.066 - 0.012, z, s * 0.066 + 0.012, z + 0.035, -0.004 - 0.03 * (z + 0.13) * 0.22, gems[(i + k + (s > 0)) % 4]) for s in (-1, 1) for k, z in enumerate((-0.11, -0.055, 0.0, 0.055))]; [B.box('bar', x - 0.004, -0.010, -0.12, x + 0.004, 0.002, 0.125, silver, 0) for x in (-0.045, 0.045)]; [B.box('bar', -0.075, -0.010, z, 0.075, 0.002, z + 0.008, silver, 0) for z in (-0.125, -0.02, 0.118)]
    def square(A):      # a small lantern with four sides of orange glass
        A.box('glass', -0.055, -0.055, -0.085, 0.055, 0.055, 0.085, amber, 0); [A.box('bar', x - 0.007, y - 0.007, -0.10, x + 0.007, y + 0.007, 0.10, iron, 0) for x in (-0.06, 0.06) for y in (-0.06, 0.06)]; [A.box('rim', -0.068, -0.068, z, 0.068, 0.068, z + 0.012, iron, 0.002) for z in (-0.102, 0.09)]; A.turn('roof', [[0.082, 0.10], [0.05, 0.14], [0.018, 0.17], [0.0, 0.175]], 0, 0, 0, iron, 4); [A.box('cross', -0.061, y - 0.003, -0.004, 0.061, y + 0.003, 0.004, iron, 0) for y in (-0.058, 0.058)]
    [own(K, n_, f) for n_, f in (('mt_onion', onion), ('mt_moor', moor), ('mt_square', square))]
    hung = [('mt_onion', -0.9, 3.4, 2.62, 1.25), ('mt_moor', 2.6, 2.3, 2.75, 1.35), ('mt_onion', 3.0, 5.2, 2.70, 1.1), ('mt_square', 5.6, 3.6, 2.45, 1.0), ('mt_square', 5.6, 6.1, 2.50, 1.0), ('mt_square', 5.6, 8.6, 2.42, 1.0), ('mt_onion', 5.4, 11.2, 2.62, 1.1), ('mt_moor', -1.1, 6.3, 2.78, 1.2), ('mt_onion', 3.1, 8.4, 2.66, 1.2), ('mt_moor', 2.7, 11.6, 2.75, 1.2), ('mt_onion', -1.0, 10.2, 2.60, 1.2), ('mt_square', -4.05, 6.6, 2.35, 1.2), ('mt_onion', -4.05, 7.75, 2.55, 1.1), ('mt_square', -7.9, 3.25, 2.25, 1.0), ('mt_onion', -7.9, 5.15, 2.40, 0.9), ('mt_square', -7.9, 8.95, 2.28, 1.0), ('mt_onion', -7.9, 10.85, 2.40, 0.9), ('mt_onion', -3.2, 12.55, 2.50, 1.2), ('mt_moor', -5.9, 12.95, 2.55, 1.0), ('mt_square', 3.6, 12.75, 2.42, 1.2), ('mt_onion', -3.15, 2.05, 2.55, 1.1), ('mt_moor', -6.2, 2.0, 2.85, 1.2)]
    for n_, x, y, z, s in hung: K.put(n_, x, y, z, s=s, h=r.uniform(0, 360), solid=False).visible_shadow = False; K.pipe('chain', [(x, y, z + (0.33 if n_ == 'mt_moor' else 0.18) * s), (x, y, H - 0.01)], 0.006, iron, 4, res=1); K.lamp('bulb', x, y, z, lm=(520 if n_ == 'mt_moor' else 400) * s, k=2350, r=0.09 * s)
    spots = [(BXF - 0.6, y, BXF, y, 1.0) for y in (3.4, 5.4, 7.6, 9.8)] + [(-6.6, y, -8.6, y, 0.9) for y in BT] + [(-W + 2.2, 7.05, -W, 7.05, 2.5), (-4.6, D_ - 1.4, -4.6, D_, 2.2), (-2.4, D_ - 1.4, -2.4, D_, 2.4), (3.0, D_ - 1.4, 3.0, D_, 2.2), (6.4, D_ - 1.4, 6.4, D_, 2.0), (-0.3, 2.0, -0.6, 1.2, 0.0), (DOOR, 2.6, DOOR, 1.2, 0.0), (FX, 4.5, FX, 4.55, 1.0), (FX, 9.5, FX, 9.45, 1.0), (-4.05, 8.6, -4.05, 7.2, 0.76)]
    for x, y, ax, ay, az in spots: K.put('spot_ceiling', x, y, H, solid=False); K.lamp('spot', x, y, H - 0.14, lm=560, k=2700, deg=52, soft=0.7, r=0.025, aim=(ax, ay, az))
    K.put('fan_ceiling', -5.2, 10.9, H, solid=False)

    # ---- where one is received, wine in old boxes beside it, the small things
    HS = At(K, -5.05, 1.10, 270); HS.box('host', -0.40, -0.22, 0.06, 0.40, 0.22, 1.05, dk, 0.006, 2); P.panels(HS, -0.40, 0.40, 0.08, 1.02, redfir, 2, ((0.08, 0.92),), b=-0.22, rail=0.06, thick=0.012); HS.box('host_t', -0.45, -0.27, 1.05, 0.45, 0.27, 1.10, gloss, 0.008); K.block(-5.32, 0.65, -4.78, 1.55, 1.1); K.put('menu_stack', -5.05, 1.05, 1.10, h=270, solid=False); K.put('candle_votive', -5.0, 1.38, 1.10, solid=False)
    # a little light from nowhere, as in every photograph that was exposed long enough for the dark corners
    for x, y, z, lm, w, d, up_ in ((-4.4, 7.2, 1.9, 700, 8.5, 13.0, 1), (4.4, 7.2, 1.9, 700, 8.5, 13.0, 1), (0.0, 7.2, 3.3, 700, 16.0, 13.0, 0)): K.lamp('panel', x, y, z, lm=lm, k=2900, w=w, d=d, aim=(x, y, 5.0 if up_ else 0.0))
    D.fittings(K, [('exit', 7.6, D_, 180, 2.9), ('extinguisher', 8.4, D_, 180, 0.95), ('switch', 0.75, D_, 180, 1.24, 2), ('fire_alarm', 7.2, D_, 180, 1.3), ('speaker', -W, 1.6, 90, 3.3), ('speaker', W, 13.3, 270, 3.1)], [('sprinkler', -5.4, 4.2), ('sprinkler', 2.6, 4.0), ('sprinkler', 2.9, 9.0), ('sprinkler', -5.4, 9.0), ('camera', 0.2, 1.2), ('smoke', -4.6, 6.0)])
    D.door(K, 7.75, D_ - 0.022, 180, leaf=dk, frame=fir, metal=iron, sign=K.slot('art5', 0.15, 0.15))

    # ---- who stands and walks where
    K.wall([(DOOR + 0.88, 0.45), (DOOR + 1.45, 0.45), (DOOR + 1.45, 0), (W, 0), (W, D_), (-W, D_), (-W, 0), (DOOR - 1.45, 0), (DOOR - 1.45, 0.45), (DOOR - 0.88, 0.45)]); way = lambda *p, **k: K.mark('way', 0, 0, pts=[list(q_) for q_ in p], **k)
    way((DOOR, 0.75), (DOOR, 1.9), (-6.5, 2.7), (-6.5, 5.9), (-6.5, 8.5), (-6.5, 11.2), (-4.55, 11.05), (-1.5, 11.25), (-0.75, 10.9), (-0.75, 8.2), (-0.75, 5.8), (-0.75, 3.3), (-1.5, 2.9), (-3.1, 3.6), (-6.5, 2.7)); way((-0.75, 5.8), (-2.6, 5.9), (-4.1, 5.85), (-6.5, 5.9)); way((-0.75, 8.2), (-2.6, 8.4), (-4.8, 8.45), (-6.5, 8.5)); way((-4.55, 11.05), (-4.5, 13.6)); way((-1.5, 11.25), (-1.55, 13.4)); way((-6.5, 11.2), (-7.05, 12.1), (-7.2, 13.6))
    way((-1.5, 2.9), (-0.6, 1.3), (1.15, 1.5), (3.0, 1.9), (3.0, 4.6), (3.0, 7.0), (3.0, 9.4), (3.0, 11.3), (1.9, 11.8), (1.15, 12.1), (-0.6, 12.2), (-1.5, 11.25)); way((3.0, 1.9), (4.9, 2.4), (4.9, 4.6), (4.9, 7.0), (4.9, 9.4), (4.9, 11.5), (3.0, 11.3)); way((1.9, 11.8), (2.1, 13.5)); way((4.9, 11.5), (5.2, 12.1), (7.75, 12.25)); way((5.2, 12.1), (5.1, 13.5)); way((7.75, 12.25), (7.85, 13.6)); way((7.75, 12.25), (7.8, 10.8), (7.8, 7.0), (7.8, 3.4), staff=1); way((-0.6, 1.3), (-1.75, 1.2)); way((DOOR, 1.9), (-5.9, 2.05), (-4.6, 1.95), (-4.35, 1.2)); way((-5.9, 2.05), (-5.9, 1.2))
    K.mark('stand', -4.42, 1.10, h=270, role='host'); [K.mark('stand', 7.72, y, h=270, role='bartender') for y in (4.8, 9.3)]; K.mark('stand', -1.3, 12.0, h=180, role='server'); K.mark('order', -5.9, 1.15, 1.10, 90, at=[-5.05, 1.2]); K.mark('idle', -7.4, 2.1, h=60, role='queue', n=3); K.mark('idle', 3.1, 1.9, h=20, role='bar')

    K.cam('door', (-3.6, -9.8, 1.7), (-5.2, 0, 2.5), 26); K.cam('street', (-19.5, -14.5, 1.75), (0.5, 1.5, 3.6), 30); K.cam('front', (1.0, -15.5, 1.75), (0.6, 0, 3.7), 24); K.cam('fire', (-1.6, 4.4, 1.62), (7.0, 8.6, 1.75), 24); K.cam('long', (2.3, 12.9, 1.62), (-1.4, 1.0, 1.75), 24); K.cam('corner', (-0.3, 9.6, 1.45), (-3.6, D_, 1.75), 22); K.cam('in', (DOOR, 0.9, 1.62), (1.5, 8.6, 1.6), 20); K.cam('booth', (-3.2, 5.9, 1.5), (-W, 7.6, 1.6), 24)
