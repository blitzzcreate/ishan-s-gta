# The British Pantry in Redmond, after photographs of it: a tea room and a shop in a long low row of 1978. Outside a deep eave with a face of pale shingles, brown posts, large windows over red brick with half curtains of lace, a flag on a slanting
# pole from every post, and the board with scalloped ends that hangs before the gable. Inside a low room under a pressed white ceiling: ochre walls dabbed with a sponge over a high dado of ox-blood boards, plates of brass and china close under
# the ceiling, black openings with cut corners through which one sees the shop next door, cups upside down on their saucers.
import math, json
import dining as D, parts as P, xkit as X
from parts import At, own
from mathutils import Vector, noise

BAY, WALL = 1.567, 0.24; SX = 30.8; DOOR = -0.783; X1 = 6.6      # eight bays from post to post, six of them before the room; the way in is in the third of those; X1: where the front ends
Z0, Z1 = 0.60, 2.40      # the windows
ROOM = dict(w=9.4, d=11.0, h=2.74, front=dict(glass=[-4.62, 4.62], sill=0.0, head=2.42, door=[DOOR - 0.47, DOOR + 0.47], hinge='l', wall=WALL, own=True, awn=1.62, at=dict(b='35877901', wall=1, s=SX), cuts=[[1, SX - 7.1, SX + X1, 4.3]]),
            panes=[dict(a=[a, 0.0], b=[b, 0.0], z0=Z0, z1=Z1) for a, b in ((-4.58, -3.25), (-3.01, -1.68), (0.12, 1.45), (1.69, 3.01), (3.25, 4.58))] + [dict(a=[DOOR - 0.36, 0.0], b=[DOOR + 0.36, 0.0], z0=1.0, z1=1.95)])
GAIN = 2.0
LOOKS = [dict(id='house', suits=['british'])]


def build(K):
    W, H, r = K.w / 2, K.h, K.rnd; A0 = At(K); K.kept['front'] = 1; cs, sn = math.cos, math.sin; lamp0 = K.lamp; D_ = K.d
    K.lamp = lambda kind, x, y, z, lm=800, k=2900, **q: lamp0(kind, x, y, z, lm=lm * GAIN, k=k, **q)
    post = K.paint('#4c4035', 0.6, name='post'); tan = K.paint('#8b7c62', 0.65, name='tan'); creamy = K.paint('#cdbd8b', 0.5, name='creamy'); shing = K.mat('shingles', tint='#f1efe6'); soffit = K.paint('#d9d3c2', 0.75); brick = K.mat('brick', tint='#c8705c', size=1.6); iron = K.paint('#1d1b1a', 0.5, 0.5, name='iron'); brass = K.paint('#b08a4a', 0.3, 1.0, name='brass_'); black = K.paint('#191615', 0.45, name='black'); ox = K.paint('#5b2a2f', 0.5, name='oxblood'); ochre = K.mat('plaster_lime', tint='#e2bd6c'); tin = K.mat('tin_ceiling', tint='#f3efe6'); dark = K.mat('wood_walnut', tint='#4b2f22'); cherry = K.mat('wood_oak', tint='#7e432a', coat=0.4, rough=0.8); topm = K.paint('#6e2f2f', 0.32, coat=0.5, name='top_'); hide = K.mat('leather', tint='#1c1b1b'); carpet = K.mat('carpet_feathers'); beige = K.mat('carpet', tint='#a4937a'); white = K.paint('#f0ece2', 0.3, coat=0.4, name='china'); lace = K.mat('linen', tint='#f6efdc', glow=0.30, id='lace'); glass = K.glass(); milk = K.glow('#ffe9c8', 2.6); oak = K.mat('wood_oak', tint='#a87a4c'); steel = K.mat('steel_brushed'); fl = K.mat('flags', size=1.0, two=1)

    # ============================================================= the outside
    YO = -WALL; EY, EZ = -1.62, 2.74      # the eave: how far it comes forward, its underside
    def outside():
        A = At(K, 0, YO); holes = [(-4.62, -3.21, Z0 - 0.02, Z1 + 0.02), (-3.05, -1.64, Z0 - 0.02, Z1 + 0.02), (DOOR - 0.72, DOOR + 0.72, 0, Z1 + 0.02), (0.08, 1.49, Z0 - 0.02, Z1 + 0.02), (1.65, 3.05, Z0 - 0.02, Z1 + 0.02), (3.21, 4.62, Z0 - 0.02, Z1 + 0.02), (4.93, 6.03, 0, 2.20)]
        P.wall(A, 'house', -7.1, X1, EZ, tan, holes + [(-6.75, -5.0, Z0, Z1)], solid=False); [X.band(A, 'rev_o', [(b, z0), (b, z1), (a, z1), (a, z0)], 0.0, 0.09, tan, z0 > 0) for a, b, z0, z1 in holes + [(-6.75, -5.0, Z0, Z1)]]
        for i in range(-1, 8): x = -4.7 + i * BAY; A.box('post', x - 0.085, -0.13, 0, x + 0.085, 0, EZ, post, 0.008, 2)
        for a, b in ((-6.95, -4.80), (-4.61, -3.22), (-3.05, -1.65), (0.09, 1.48), (1.65, 3.04), (3.22, 4.61)):      # red brick under the windows, a sloping course on it
            A.box('brick', a, -0.075, 0, b, 0.0, Z0 - 0.09, brick, 0.004); A.prism('course', 0, [(-0.12, Z0 - 0.09), (0.05, Z0 - 0.09), (0.05, Z0 - 0.02), (-0.11, Z0 - 0.045)], a, b, brick, 0.004)
        A.box('paving', -7.1, -1.66, -0.05, X1, -0.0, -0.004, K.mat('brick', tint='#c4897a', size=1.5), 0.004)      # a walk of red bricks under the eaves
        def win(a, b, kind):
            for q in ((a, 0.07, Z0 - 0.02, a + 0.05, 0.17, Z1 + 0.02), (b - 0.05, 0.07, Z0 - 0.02, b, 0.17, Z1 + 0.02), (a, 0.07, Z0 - 0.02, b, 0.17, Z0 + 0.04), (a, 0.07, Z1 - 0.04, b, 0.17, Z1 + 0.02)): A.box('frame', *q, post, 0.004)
            A.face('pane', a + 0.04, Z0 + 0.03, b - 0.04, Z1 - 0.03, 0.12, glass)
            n = 60; V = [(a + 0.05 + (b - a - 0.10) * i / n, 0.235 + 0.020 * math.sin(i * 1.05 + kind) * (0.5 + 0.5 * (1 - z)), Z0 + 0.03 + 0.74 * z - 0.012 * abs(math.sin(i * 0.52)) * (z < 0.01)) for z in (0, 0.5, 1) for i in range(n + 1)]; F = [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(2) for i in range(n)]; A.mesh('lace', V, F, lace, smooth=True, sharp=80); A.mesh('lace_b', [(x, y + 0.004, z) for x, y, z in V], [f[::-1] for f in F], lace, smooth=True, sharp=80); A.pipe('rod', [(a, 0.24, Z0 + 0.79), (b, 0.24, Z0 + 0.79)], 0.007, brass, 6, 1)
            if kind in (2, 3): [A.box('blind', a + 0.05, 0.225, Z1 - 0.05 - 0.026 * i, b - 0.05, 0.248, Z1 - 0.048 - 0.026 * i, K.paint('#e4ddcb', 0.6), 0) for i in range(12 if kind == 2 else 20)]
        [win(a, b, k) for (a, b), k in zip(((-4.62, -3.21), (-3.05, -1.64), (0.08, 1.49), (1.65, 3.05), (3.21, 4.62), (-6.75, -5.0)), (0, 1, 1, 2, 3, 2))]; A.face('dim', -6.7, Z0 + 0.03, -5.05, Z1 - 0.03, 0.26, K.paint('#2a2622', 0.9))
        for w, x in (('Bakery', 0.785), ('Gifts', 2.35)): X.letters(A, w, 'unifraktur', 0.36, x, 0.112, 1.42, 0.002, K.paint('#2d6a4a', 0.5), None, 0.006, 2, sides=False, thin=0.0015); X.letters(A, w, 'unifraktur', 0.36, x + 0.012, 0.116, 1.408, 0.002, K.paint('#a9352c', 0.5), None, 0.006, 2, sides=False, thin=0.0015)
        # the way in: a frame of brown wood with a narrow pane beside the door; and at the right end a door nobody uses, cream, six panels and a letter box
        for q in ((DOOR - 0.72, 0.06, 0, DOOR - 0.48, 0.18, Z1), (DOOR + 0.48, 0.06, 0, DOOR + 0.72, 0.18, Z1), (DOOR - 0.48, 0.06, 2.06, DOOR + 0.48, 0.18, Z1)): A.box('frame', *q, post, 0.005)
        A.box('sill', DOOR - 0.72, -0.03, -0.05, DOOR + 0.72, 0.24, 0.0, K.paint('#8d877e', 0.8), 0.004)
        for q in ((4.93, 0.05, 0, 5.03, 0.16, 2.20), (5.93, 0.05, 0, 6.03, 0.16, 2.20), (5.03, 0.05, 2.10, 5.93, 0.16, 2.20)): A.box('frame2', *q, tan, 0.004)
        A.box('leaf2', 5.03, 0.10, 0.01, 5.93, 0.14, 2.10, creamy, 0.003); P.panels(A.at(0, 0.10), 5.03, 5.93, 0.01, 2.10, creamy, 2, ((0.06, 0.36), (0.44, 0.74), (0.80, 0.94)), rail=0.13, thick=0.012); A.box('letters_', 5.35, 0.078, 0.98, 5.61, 0.092, 1.055, black, 0.003); [A.turn('knob', [[0.010, 0.0], [0.012, 0.03], [0.026, 0.042], [0.026, 0.055], [0.0, 0.062]], 5.85, 0.088, z, brass, 12, 1) for z in (0.96, 1.10)]; A.box('kick', 5.03, 0.04, -0.03, 5.93, 0.2, 0.01, K.paint('#a8a7a3', 0.35, 0.9), 0.002)
        # the eave: boards under it with square lamps, a face of shingles that leans back, a cap of metal; and the gable at the left end
        y0 = EY; V = [(-7.1, y0, EZ), (X1, y0, EZ), (X1, 0, EZ), (-7.1, 0, EZ)]; X.wash(A, 'soffit', -7.1, X1, y0, 0.0, 0, K.mat('plaster', tint='#ece6d8', glow=0.8, id='soffit'), lambda a, c: 0.10 + sum(0.9 * math.exp(-((a - x) ** 2 + (c - EY / 2) ** 2) / 0.62) for x in (-6.0, -2.35, 0.8, 3.95)), 44, 6, flat=EZ)
        def slope(a, b, z0, z1, ya, yb, nm='face'): q = [(a, ya, z0), (b, ya, z0), (b, yb, z1), (a, yb, z1)]; L = math.hypot(z1 - z0, yb - ya); A.mesh(nm, q, [(0, 1, 2, 3)], shing, uv=[(a, 0), (b, 0), (b, L), (a, L)])
        slope(-4.95, X1, EZ - 0.05, 4.02, y0, y0 + 0.42); A.box('drip', -4.95, y0 - 0.012, EZ - 0.075, X1, y0 + 0.03, EZ - 0.03, K.paint('#8f8a7d', 0.6), 0.003); A.mesh('top', [(-7.1, y0 + 0.42, 4.02), (X1, y0 + 0.42, 4.02), (X1, 0.2, 4.12), (-7.1, 0.2, 4.12)], [(0, 1, 2, 3)], K.paint('#6f6a62', 0.8)); A.box('cap', -4.95, y0 + 0.36, 4.00, X1, y0 + 0.48, 4.06, K.paint('#8f8a7d', 0.5, 0.3), 0.004); q = [(X1, y0, EZ - 0.05), (X1, 0, EZ - 0.05), (X1, 0, 4.1), (X1, y0 + 0.42, 4.02)]; A.mesh('side', q, [(0, 1, 2, 3)], shing, uv=[(p[1], p[2]) for p in q])
        gx, gw, gy, gz = -6.0, 1.05, y0 - 0.34, 5.45; q = [(gx - gw, gy, EZ - 0.05), (gx + gw, gy, EZ - 0.05), (gx + gw, gy, 3.75), (gx, gy, gz), (gx - gw, gy, 3.75)]; A.mesh('gable', q, [(0, 1, 2, 3, 4)], shing, uv=[(p[0], p[2]) for p in q])
        for s in (-1, 1): x = gx + s * gw; q = [(x, gy, EZ - 0.05), (x, 0.2, EZ - 0.05), (x, 0.2, 3.75), (x, gy, 3.75)]; A.mesh('gable_s', q, [(0, 1, 2, 3) if s > 0 else (3, 2, 1, 0)], shing, uv=[(p[1], p[2]) for p in q]); q = [(x + s * 0.10, gy - 0.10, 3.66), (x + s * 0.10, 0.2, 3.66), (gx, 0.2, gz + 0.08), (gx, gy - 0.10, gz + 0.08)]; A.mesh('gable_r', q, [(0, 1, 2, 3) if s > 0 else (3, 2, 1, 0)], shing, uv=[(p[1], math.hypot(p[0] - gx, p[2] - gz)) for p in q]); A.mesh('gable_ru', [(a_, b_, c_ - 0.03) for a_, b_, c_ in q], [(3, 2, 1, 0) if s > 0 else (0, 1, 2, 3)], soffit); A.prism('barge', 1, [(x + s * 0.10, 3.66), (gx, gz + 0.08), (gx, gz - 0.06), (x + s * 0.10, 3.52)], gy - 0.12, gy - 0.09, soffit, 0.003)
        A.mesh('gable_u', [(gx - gw, gy, EZ - 0.05), (gx + gw, gy, EZ - 0.05), (gx + gw, 0, EZ - 0.05), (gx - gw, 0, EZ - 0.05)], [(3, 2, 1, 0)], soffit)
        for x in (-6.0, -2.35, 0.8, 3.95): A.prism('lamp', 2, [(x - 0.17, EY / 2 - 0.17), (x + 0.17, EY / 2 - 0.17), (x + 0.17, EY / 2 + 0.17), (x - 0.17, EY / 2 + 0.17)], EZ - 0.09, EZ - 0.002, K.glow('#fff0d2', 1.2), 0.03)
        # flags, each on a pole that slants out from its post
        def flag(x, i, sway):
            b, t = Vector((x, -0.13, 1.86)), Vector((x + 0.06 * sway, -1.06, 2.66)); d = t - b; A.pipe('pole', [tuple(b), tuple(t)], 0.013, K.paint('#8a7048', 0.5), 6, 1); A.turn('ball', [[0.0, -0.022], [0.018, -0.012], [0.022, 0.0], [0.018, 0.012], [0.0, 0.022]], t.x, t.y, t.z + 0.012, brass, 10); A.box('socket', x - 0.035, -0.145, 1.82, x + 0.035, -0.128, 1.93, brass, 0.003)
            nu, nv = 10, 14; V, U = [], []; cu, cv = (i % 2) * 0.5, 1 - (i // 2) / 3
            for q_ in range(nv + 1):
                for p in range(nu + 1): u, v = p / nu, q_ / nv; s = t - d * (0.02 + 0.52 * u); mid = t - d * 0.28; k = 0.34 * v ** 1.2; s = s.lerp(Vector((mid.x, mid.y, s.z)), k); fold = 0.055 * v ** 0.7 * math.sin(u * 8.5 + v * 1.7 + sway * 2) + 0.03 * v * math.sin(u * 15 + sway); V.append((s.x + fold, s.y + 0.02 * v * math.sin(u * 6), s.z - v * (0.74 + 0.04 * math.sin(u * 7 + sway)))); U.append((cu + 0.003 + 0.494 * v, cv - 0.002 - (1 / 3 - 0.004) * u))
            A.mesh('flag', V, [(q_ * (nu + 1) + p, q_ * (nu + 1) + p + 1, (q_ + 1) * (nu + 1) + p + 1, (q_ + 1) * (nu + 1) + p) for q_ in range(nv) for p in range(nu)], fl, smooth=True, uv=U)
        for j, i in enumerate((3, 0, 1, 0, 2, 0, 4, 0)): flag(-4.7 + j * BAY, i, (-1) ** j * (0.5 + 0.3 * math.sin(j * 2.1)))
        # the board before the gable: scalloped above and below, brown violet with a thin line of gold
        S = At(K, gx + gw + 0.02, YO + gy - 0.05, 90); aub = K.paint('#54404c', 0.5); gold = K.paint('#c9a65a', 0.4, 0.4); cream_ = K.paint('#efe7d6', 0.5)
        def scallop(k): w, h = 0.35 * k, 0.40 * k; top = [(w * cs(t) * 0.80, h + 0.26 * k * sn(t)) for t in [math.pi * i / 10 for i in range(11)]]; return [(w, h), *top, (-w, h), (-w, -h), *[(-x, -z) for x, z in top], (w, -h)]
        O = scallop(1.0); B = S.at(-0.46, 0.0, 180, 3.02)
        for back in (False, True): C = B if not back else B.at(0, 0.036, 0); X.plate(C, 'board', O, [], 0.0, aub); I = scallop(0.93); J = scallop(0.915); k = len(I); C.mesh('line', [(x, -0.001, z) for x, z in I] + [(x, -0.001, z) for x, z in J], [(i, (i + 1) % k, k + (i + 1) % k, k + i) for i in range(k)], gold); [X.letters(C, s_, 'unifraktur', h_, 0.0, -0.001, z_, 0.002, cream_, None, 0.003, 2, sides=False, thin=0.0009) for s_, h_, z_ in (('The', 0.20, 0.36), ('British', 0.215, 0.19), ('Pantry', 0.215, -0.30), ('Ltd.', 0.19, -0.47))]; q = [(-0.215, -0.13), (0.215, -0.13), (0.215, 0.135), (-0.215, 0.135)]; C.mesh('jack', [(x, -0.002, z) for x, z in q], [(0, 1, 2, 3)], fl, uv=[(0.003, 1 - 0.3313), (0.497, 1 - 0.3313), (0.497, 0.998), (0.003, 0.998)]); C.mesh('jack_f', [(x * 1.03, -0.0012, z * 1.05) for x, z in q], [(0, 1, 2, 3)], cream_)
        X.band(B, 'edge', O, 0.0, 0.036, aub, True, True); S.pipe('bracket', [(0.05, 0.018, 3.92), (-0.92, 0.018, 3.92)], 0.013, iron, 6, 1); [S.pipe('hook', [(x, 0.018, 3.92), (x, 0.018, 3.60)], 0.005, iron, 4, 1) for x in (-0.68, -0.24)]; [S.pipe('curl', [(-0.10 - 0.14 * j + 0.085 * cs(a) * (1 - a / 9), 0.018, 4.03 + 0.085 * sn(a) * (1 - a / 9)) for a in [i * 0.55 for i in range(13)]], 0.006, iron, 5, 1) for j in range(4)]
    X.front(K, outside)
    def door(A):      # a brown door with one large pane, a brass push plate
        w, h = 0.93, 2.03
        for q in ((0.005, 0, 0.01, 0.13, 0.045, h), (w - 0.13, 0, 0.01, w, 0.045, h), (0.13, 0, 0.01, w - 0.13, 0.045, 0.98), (0.13, 0, h - 0.13, w - 0.13, 0.045, h)): A.box('stile', *q, ox, 0.004)
        P.panels(A, 0.13, w - 0.13, 0.12, 0.92, ox, 1, ((0.06, 0.94),), rail=0.05, thick=0.008); A.face('pane', 0.13, 0.98, w - 0.13, h - 0.13, 0.022, glass); A.box('plate', w - 0.105, -0.004, 0.98, w - 0.03, 0.0, 1.28, brass, 0.002); A.pipe('pull', [(w - 0.067, 0.0, 1.02), (w - 0.067, -0.045, 1.04), (w - 0.067, -0.045, 1.22), (w - 0.067, 0.0, 1.24)], 0.009, brass, 8, 2); A.box('plate', w - 0.105, 0.045, 0.98, w - 0.03, 0.049, 1.28, brass, 0.002)
    X.leaf(K, 'door', DOOR - 0.47, -0.145, 0.0, door)

    # ============================================================= the shell inside. The tea room is on the left, the shop on the right of a wall with openings
    q = lambda n, v, m: K.add(n, v, [(0, 1, 2, 3)], m); up = lambda n, x0, y0, x1, y1, z, m: q(n, [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], m); dn = lambda n, x0, y0, x1, y1, z, m: q(n, [(x0, y1, z), (x1, y1, z), (x1, y0, z), (x0, y0, z)], m)
    PX, BK = 1.62, 6.75; up('floor', -W, 0, PX, BK + 0.05, 0, carpet); up('floor_p', -1.4, BK + 0.05, PX, D_, 0, beige); up('floor_s', PX, 0, W, D_, 0, K.mat('wood_floor', tint='#a8764a')); dn('ceil', -W, 0, W, D_, H, tin); IN = At(K, 0, 0, 0)
    q('left', [(-W, 0, 0), (-W, BK, 0), (-W, BK, H), (-W, 0, H)], ochre); q('right', [(W, D_, 0), (W, 0, 0), (W, 0, H), (W, D_, H)], ochre); q('far', [(PX, D_, 0), (W, D_, 0), (W, D_, H), (PX, D_, H)], ochre)
    HW = [[(-b, Z0), (-a, Z0), (-a, Z1), (-b, Z1)] for a, b in ((-4.60, -3.23), (-3.03, -1.66), (0.10, 1.47), (1.67, 3.03), (3.23, 4.60))]
    X.plate(IN, 'front_in', [(-W, 0), (-DOOR - 0.72, 0), (-DOOR - 0.72, Z1), (-DOOR + 0.72, Z1), (-DOOR + 0.72, 0), (W, 0), (W, H), (-W, H)], HW, 0.0, ochre); [X.band(IN, 'rev_in', h_, 0.0, 0.10, ochre, True) for h_ in HW]; X.band(IN, 'rev_in', [(-DOOR + 0.72, 0), (-DOOR + 0.72, Z1), (-DOOR - 0.72, Z1), (-DOOR - 0.72, 0)], 0.0, 0.10, ochre)
    tudor = lambda a, b, z0, z1, c=0.24: [(b, z0), (b, z1 - c), (b - c, z1), (a + c, z1), (a, z1 - c), (a, z0)]
    # the wall between the two, seen from both sides: a way through at the back, two wide openings, black frames with cut corners. (Its left end as seen from the tea room is at the street)
    TW, SW = At(K, PX, 0, 270), At(K, PX + 0.16, 0, 90); T = lambda y0, y1: (-y1, -y0); HO = [(6.95, 7.85, 0.0, 2.18), (3.55, 4.95, 1.20, 2.24), (1.10, 2.50, 1.20, 2.24)]
    def holes(sign): L = []; [L.append([(sign * x, z) for x, z in tudor(a, b, z0, z1)]) for a, b, z0, z1 in HO[1:]]; return L
    a, b, _, z1 = HO[0]; g = tudor(a, b, 0.0, z1); X.plate(TW, 'between', [(-D_, 0)] + [(-x, z) for x, z in g] + [(0, 0), (0, H), (-D_, H)], holes(-1), 0.0, ochre); X.plate(SW, 'between_s', [(D_, 0), (D_, H), (0, H), (0, 0)] + [(x, z) for x, z in g[::-1]], holes(1), 0.0, ochre)
    for a, b, z0, z1 in HO:
        O = tudor(a, b, z0, z1); I = tudor(a + 0.07, b - 0.07, z0 + (0.07 if z0 else 0), z1 - 0.07, 0.215); n = len(O); cl = z0 > 0
        for S, sg in ((TW, -1), (SW, 1)): o = [(sg * x, z) for x, z in O]; i_ = [(sg * x, z) for x, z in I]; F = [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n if cl else n - 1)]; S.mesh('frame', [(x, -0.03, z) for x, z in o] + [(x, -0.03, z) for x, z in i_], F if sg > 0 else [f[::-1] for f in F], black); X.band(S, 'frame_o', o if sg > 0 else o[::-1], -0.03, 0.0, black, cl, True)
        X.band(SW, 'reveal', I, -0.03, 0.19, black, cl)
    K.wall([(PX + 0.08, 0), (PX + 0.08, 6.95)]); K.wall([(PX + 0.08, 7.85), (PX + 0.08, D_)])
    # ox-blood boards all round up to a black rail, a dark molding under the ceiling
    def dado(A, a0, a1, z=1.08): P.beads(A, a0, a1, 0.0, z, ox, 0.095, 0.0, 0.003, 0.014); A.box('rail', a0, -0.034, z, a1, 0, z + 0.05, black, 0.005, 0); A.box('foot', a0, -0.022, 0, a1, 0, 0.11, black, 0.004, 0); A.box('mid', a0, -0.018, 0.52, a1, 0, 0.535, black, 0)
    crown = lambda A, a0, a1: P.along(A, 'crown', a0, a1, H - 0.075, [[0, 0.0], [0, 0.012], [0.03, 0.030], [0.075, 0.055], [0.075, 0.0]], dark); LW = At(K, -W, 0, 90)
    dado(LW, 0, BK); crown(LW, 0, BK); dado(TW, -6.93, 0); crown(TW, -D_, 0); dado(TW, -D_, -7.87); [dado(IN, a_, b_, Z0 - 0.05 if low else 1.08) for a_, b_, low in ((-PX, -DOOR - 0.74 + 0.0, True), (-DOOR + 0.74, 4.7, True))]; crown(IN, -W, W); crown(SW, 0, D_); crown(At(K, W - 0.003, 0, 270), -D_, 0)
    [IN.box('sill', a_, -0.10, Z0 - 0.02, b_, 0.14, Z0 + 0.012, black, 0.005, 0) for a_, b_ in ((-1.49, -0.08), (1.64, 3.05), (3.21, 4.62), (-3.05, -1.65), (-4.62, -3.21))]
    # its far wall: a piece that stands forward with the screen on it, a recess beside it
    CX0, CX1, CY = -3.35, -1.35, 5.95; CF = At(K, 0, CY, 180); X.plate(CF, 'breast', [(CX0, 0), (CX1, 0), (CX1, H), (CX0, H)], [], 0.0, ochre); q('breast_r', [(CX1, CY, 0), (CX1, D_, 0), (CX1, D_, H), (CX1, CY, H)], ochre); q('breast_l', [(CX0, BK, 0), (CX0, CY, 0), (CX0, CY, H), (CX0, BK, H)], ochre); X.plate(At(K, 0, BK, 180), 'recess', [(-W, 0), (CX0, 0), (CX0, H), (-W, H)], [], 0.0, ochre); dado(CF, CX0, CX1); crown(CF, CX0, CX1); dado(At(K, 0, BK, 180), -W, CX0); crown(At(K, 0, BK, 180), -W, CX0); dado(At(K, CX0, 0, 270), -BK, -CY); crown(At(K, CX0, 0, 270), -BK, -CY); crown(At(K, CX1, 0, 90), CY, D_); K.wall([(-W, BK), (CX0, BK), (CX0, CY), (CX1, CY), (CX1, D_)])
    # the kitchen's window at the end of the passage, a rack of tea pots before it
    BE = At(K, 0, D_ - 1.35, 180); X.plate(BE, 'end', [(CX1, 0), (0.62, 0), (0.62, 2.1), (1.44, 2.1), (1.44, 0), (PX, 0), (PX, H), (CX1, H)], [[(-0.75, 1.02), (0.45, 1.02), (0.45, 2.02), (-0.75, 2.02)]], 0.0, ochre); BE.box('k_glow', -0.75, 0.55, 0.9, 1.6, 0.56, 2.3, K.glow('#eef4f2', 0.6), 0); X.band(BE, 'k_rev', [(0.45, 1.02), (0.45, 2.02), (-0.75, 2.02), (-0.75, 1.02)], 0.0, 0.14, white, True); BE.box('k_sill', -0.80, -0.10, 0.98, 0.50, 0.14, 1.02, steel, 0.004); D.door(K, 1.03, D_ - 1.34, 180, leaf=K.paint('#d9d3c4', 0.5), frame=black, metal=steel, kick=True); K.wall([(CX1, D_ - 1.35), (PX, D_ - 1.35)]); K.put('ac_unit', 0.35, D_ - 1.36, 2.33, h=180, solid=False); K.lamp('panel', -0.15, D_ - 1.2, 1.9, lm=700, k=4200, w=1.1, d=0.5, aim=(-0.15, D_ - 3.0, 1.0))

    # ============================================================= the counter in the middle, with cards in a rack and a slate
    CT = At(K, -0.24, 6.15, 180); cw = 1.05; CT.box('desk', -cw, 0.0, 0, cw, 0.62, 1.20, ox, 0.004, 2); P.beads(CT, -cw, cw, 0.10, 1.18, ox, 0.095, 0.0, 0.003, 0.012); CT.box('d_top', -cw - 0.04, -0.05, 1.20, cw + 0.04, 0.66, 1.25, black, 0.008); CT.box('d_foot', -cw, -0.02, 0, cw, 0, 0.10, black, 0.004); [CT.box('d_post', s * cw - 0.035, -0.03, 0, s * cw + 0.035, 0.05, 1.20, black, 0.004, 2) for s in (-1, 1)]; CT.box('d_wing', cw - 0.10, 0.0, 1.25, cw, 0.62, 1.42, ox, 0.004); CT.box('d_wing_t', cw - 0.13, -0.03, 1.42, cw + 0.03, 0.65, 1.46, black, 0.005); K.block(-0.24 - cw, 6.12, -0.24 + cw, 6.80, 1.25)
    for z in (0.78, 0.93): CT.box('rack', -0.12, -0.055, z, 0.92, -0.045, z + 0.018, black, 0.002, 0)
    for i in range(5): CT.box('rack_v', -0.12 + i * 0.26 - 0.006, -0.055, 0.74, -0.12 + i * 0.26 + 0.006, -0.02, 1.02, black, 0.002, 2); i < 4 and CT.pic('menu', -0.12 + (i + 0.5) * 0.26, 0.90, 0.21, 0.28, -0.030 - 0.002 * i)
    P.board(CT, 'board', -0.62, 0.86, 0.36, 0.50, oak, b=-0.012, frame=0.03, deep=0.02); CT.put('till', 0.55, 0.42, 1.25, h=0, solid=False); CT.put('vase_flowers', -0.80, 0.30, 1.25, s=0.62, solid=False); CT.put('menu_stack', -0.35, 0.34, 1.25, h=20, solid=False)
    def bell(A): A.turn('stem', [[0.007, 0.13], [0.007, 0.92]], 0, 0, 0, brass, 6); A.turn('neck', [[0.022, 0.09], [0.026, 0.13], [0.0, 0.14]], 0, 0, 0, brass, 12); A.turn('shade', [[0.090, -0.045], [0.074, -0.03], [0.052, 0.03], [0.040, 0.075], [0.024, 0.10]], 0, 0, 0, milk, 18); A.mesh('low', [(0.086 * cs(math.tau * i / 18), 0.086 * sn(math.tau * i / 18), -0.044) for i in range(18)], [tuple(reversed(range(18)))], milk)
    own(K, 'bp_bell', bell)
    for x in (-0.79, -0.24, 0.31): K.put('bp_bell', x, 6.35, H - 0.90, solid=False); K.lamp('bulb', x, 6.35, H - 0.98, lm=330, k=2700, r=0.05)
    K.box('bell_bar', -0.94, 6.32, H - 0.03, 0.46, 6.38, H - 0.005, brass, 0.003, 1); TR = At(K, CX1, 8.2, 90)      # shelves with tea pots on the left of the passage
    for z in (1.30, 1.64, 1.98): TR.box('tp_shelf', -0.70, -0.24, z - 0.025, 0.70, 0, z, dark, 0.004, 0); [TR.put('tea_pot_white', -0.52 + i * 0.35, -0.12, z, h=180 + r.uniform(-25, 25), s=0.95, solid=False) for i in range(4)] if z < 1.9 else [TR.put(n_, a_, -0.12, z, s=s_, solid=False) for n_, a_, s_ in (('vase_b', -0.5, 0.6), ('jug', -0.1, 0.8), ('vase_a', 0.35, 0.6))]
    TR.box('tp_low', -0.75, -0.45, 0, 0.75, 0, 0.92, ox, 0.004, 2); TR.box('tp_top', -0.78, -0.48, 0.92, 0.78, 0, 0.96, black, 0.006); K.block(CX1, 7.42, CX1 + 0.48, 8.98, 0.96); TR.put('coffee_brewer', -0.45, -0.24, 0.96, solid=False); TR.put('stack_cups', 0.25, -0.22, 0.96, solid=False); K.lamp('spot', 0.2, 8.2, H - 0.03, lm=700, k=2900, deg=80, soft=0.8, r=0.03)

    # ============================================================= chairs, tables, cups that wait upside down
    own(K, 'bp_chair', X.slat_chair(0.47, 0.96, cherry, 0.44, hide, 6), solid=[[-0.25, -0.23, 0.25, 0.32, 0.9]], seat=dict(x=0, y=0, z=0.482))
    def table(w, d): return lambda A: (X.slab(A, 'top', w, d, 0.05, 0.715, 0.752, topm, 0.010, 4), X.slab(A, 'edge', w - 0.02, d - 0.02, 0.05, 0.695, 0.715, dark, 0.003, 3), [A.turn('post', [[0.036, 0.02], [0.036, 0.70]], x, 0, 0, iron, 10) for x in ((0,) if w < 1 else (-w * 0.28, w * 0.28))], [(A.box('foot', x - 0.29, -0.03, 0, x + 0.29, 0.03, 0.03, iron, 0.006), A.box('foot', x - 0.03, -0.29, 0, x + 0.03, 0.29, 0.03, iron, 0.006)) for x in ((0,) if w < 1 else (-w * 0.28, w * 0.28))])
    own(K, 'bp_t2', table(0.76, 0.70), solid=[[-0.38, -0.35, 0.38, 0.35, 0.75]]); own(K, 'bp_t4', table(1.24, 0.76), solid=[[-0.62, -0.38, 0.62, 0.38, 0.75]])
    def cup(A): A.turn('saucer', [[0.0, 0.004], [0.028, 0.0], [0.034, 0.004], [0.072, 0.016], [0.074, 0.019], [0.036, 0.010], [0.0, 0.009]], 0, 0, 0, white, 18); A.turn('cup', [[0.040, 0.012], [0.042, 0.014], [0.038, 0.045], [0.024, 0.066], [0.022, 0.073], [0.019, 0.073], [0.018, 0.069], [0.0, 0.069]], 0.004, 0, 0, white, 16); A.pipe('ear', [(0.040, 0, 0.026), (0.064, 0, 0.030), (0.062, 0, 0.052), (0.036, 0, 0.056)], 0.0035, white, 5, 3)
    own(K, 'bp_cup', cup)
    def posy(A):      # a small bunch of green and red in a white pot
        A.turn('pot', [[0.022, 0.0], [0.032, 0.05], [0.028, 0.052], [0.0, 0.048]], 0, 0, 0, white, 12); R = __import__('random').Random(6); M = [K.paint(c, 0.6) for c in ('#3d6636', '#5a7d44', '#a62a2c', '#d8c9a0')]
        for i in range(34): a, e = R.random() * math.tau, R.uniform(0.15, 1.5); n = Vector((cs(a) * cs(e), sn(a) * cs(e), sn(e))); p = n * R.uniform(0.03, 0.055) + Vector((0, 0, 0.055)); t = n.orthogonal().normalized(); s = n.cross(t); l = R.uniform(0.012, 0.022); A.mesh('leaf', [p - t * l, p + s * l * 0.5 + n * 0.004, p + t * l, p - s * l * 0.5 + n * 0.004], [(3, 2, 1, 0)], M[0 if i % 5 < 3 else 2 if i % 5 == 3 else R.choice((1, 3))])
    own(K, 'bp_posy', posy)
    def laid(x, y, h): e = D.to(x, y, h, 0.02, 0.15); K.put('bp_cup', e[0], e[1], 0.753, h=r.uniform(0, 360), solid=False); e = D.to(x, y, h, -0.02, -0.10); K.put('napkin', e[0], e[1], 0.753, h=h + r.uniform(-4, 4), solid=False); K.put('tw_fork', e[0] - 0.015, e[1], 0.763, h=h + 180, solid=False); K.put('tw_knife', e[0] + 0.02, e[1], 0.763, h=h + 180, solid=False)
    def four(x, y, t, skip=()):      # the two seats at the wall are reached from behind, the others from the side; skip: a place nobody can get into
        K.put('bp_t4', x, y, h=180); K.mark('table', x, y, 0.752, id=t, w=1.24, d=0.76); K.put('salt_pepper_glass', x + 0.07, y - 0.03, 0.753, h=20, solid=False); K.put('bp_posy', x - 0.08, y + 0.03, 0.753, solid=False); k = 0
        for s in (-1, 1):
            for d in (-0.31, 0.31):
                k += 1; h = 180 if s > 0 else 0
                if k in skip:
                    if s < 0: K.put('bp_chair', x + d, y + s * 0.42, h=h)
                    continue
                D.seat(K, 'bp_chair', x + d, y + s * 0.38, h, t, 0.24, 0.48, by=0.03, deg=7, plate=0.19, at=[x + d, 2.38] if d < 0 and x < -3 else [x + d * 3.0, y + s * 0.70]); laid(x + d, y + s * 0.19, h)
    def two(x, y, t, sides):
        K.put('bp_t2', x, y, h=90); K.mark('table', x, y, 0.752, id=t, w=0.70, d=0.76); K.put('salt_pepper_glass', x + 0.10, y + 0.05, 0.753, h=20, solid=False); K.put('bp_posy', x + 0.12, y - 0.08, 0.753, solid=False)
        for h, at in sides: e = D.to(x, y, h, -0.38 if h in (0, 180) else -0.35); D.seat(K, 'bp_chair', e[0], e[1], h, t, 0.24, 0.48, by=0.03, deg=7, plate=0.18, at=at); laid(*D.to(x, y, h, -0.18), h)
    four(-3.90, 1.08, 'a', (1,)); four(-3.90, 3.66, 'b', (3,)); four(-1.25, 3.75, 'c'); two(1.22, 1.75, 'd', ((0, [0.55, 1.05]), (180, [0.55, 2.45]))); two(1.22, 4.25, 'e', ((0, [0.55, 3.55]), (180, [0.55, 4.95])))
    K.put('bp_t2', -4.02, 6.25, h=0); K.mark('table', -4.02, 6.25, 0.752, id='f', w=0.76, d=0.70); [(D.seat(K, 'bp_chair', -4.02 + 0.0, 5.90, 0, 'f', 0.24, 0.48, by=0.03, deg=7, plate=0.18, at=[-4.02, 5.05]), laid(-4.02, 6.07, 0))]; K.put('bp_posy', -3.9, 6.4, 0.753, solid=False)

    # ============================================================= on the walls: plates of brass and china in a row close under the ceiling, pictures, lamps with black shades
    beaten = K.mat('bronze_hammered', tint='#a5824c', size=0.30); blue = K.paint('#3a5a8c', 0.25, coat=0.4); rosec = K.paint('#a8505a', 0.3, coat=0.4)
    def dish(q, kind):
        def f(A):
            m = beaten if kind == 0 else white; A.turn('dish', [[q * 0.96, 0.0], [q, 0.010], [q * 0.97, 0.016], [q * 0.66, 0.008], [q * 0.58, 0.002], [0.0, 0.002]], 0, 0, 0, m, 24, 1)
            if kind: c = blue if kind == 1 else rosec; [A.turn('rim', [[q * a, z], [q * b, z2]], 0, 0, 0, c, 24, 1) for a, b, z, z2 in ((0.965, 0.90, 0.0165, 0.0148), (0.74, 0.70, 0.0108, 0.0098))]; [A.turn('dot', [[0.018 * q / 0.12, 0.0135], [0.0, 0.0145]], q * 0.82 * cs(a), 0, q * 0.82 * sn(a), c, 6, 1) for a in [k * math.tau / 8 for k in range(8)]]; A.turn('rose', [[q * 0.34, 0.0030], [q * 0.20, 0.0036], [0.0, 0.0036]], 0, 0, 0, c, 10, 1)
            else: [A.turn('boss', [[0.012, 0.0125], [0.0, 0.020]], q * 0.80 * cs(a), 0, q * 0.80 * sn(a), beaten, 6, 1) for a in [k * math.tau / 16 for k in range(16)]]; A.turn('star', [[q * 0.30, 0.003], [q * 0.16, 0.012], [0.0, 0.014]], 0, 0, 0, brass, 8, 1)
        return f
    for n_, q_, k_ in (('bp_brass', 0.17, 0), ('bp_brass_s', 0.115, 0), ('bp_blue', 0.125, 1), ('bp_rose', 0.115, 2)): own(K, n_, dish(q_, k_))
    for a_, z_, n_ in ((-0.35, 2.36, 'bp_brass'), (-0.80, 2.42, 'bp_blue'), (-2.80, 2.36, 'bp_brass'), (-3.18, 2.42, 'bp_rose'), (-3.0, 1.98, 'bp_brass_s'), (-5.20, 2.42, 'bp_blue'), (-5.62, 2.34, 'bp_brass'), (-6.05, 2.42, 'bp_rose'), (-6.45, 2.36, 'bp_brass_s'), (-1.45, 2.46, 'bp_rose'), (-2.15, 2.46, 'bp_blue'), (-3.9, 2.46, 'bp_brass_s'), (-4.55, 2.46, 'bp_rose')): TW.put(n_, a_, 0, z_, solid=False)
    for a_, z_, n_ in ((-3.12, 1.42, 'bp_brass'), (-1.60, 1.42, 'bp_brass'), (-1.62, 2.30, 'bp_brass_s')): CF.put(n_, a_, 0, z_, solid=False)
    for a_, z_, n_ in ((0.6, 2.36, 'bp_brass'), (1.1, 2.42, 'bp_blue'), (2.3, 2.42, 'bp_rose'), (2.8, 2.36, 'bp_brass'), (4.1, 2.40, 'bp_blue'), (4.6, 2.36, 'bp_brass_s'), (5.5, 2.40, 'bp_brass')): LW.put(n_, a_, 0, z_, solid=False)
    CF.put('tv', -2.35, 0, 1.86, s=0.80, solid=False); gilt = K.paint('#a07a3e', 0.4, 0.7)
    for A, sl, a_, z_, w_, h_ in ((LW, 'art1', 1.70, 1.80, 0.62, 0.46), (LW, 'art2', 3.45, 1.82, 0.46, 0.60), (LW, 'art3', 4.95, 1.80, 0.52, 0.40), (LW, 'art4', 0.75, 1.62, 0.26, 0.34), (LW, 'art5', 0.42, 1.98, 0.22, 0.30), (CF, 'art5', -2.35, 1.30, 0.24, 0.20), (LW, 'art4', 6.0, 1.75, 0.30, 0.38)): P.board(A, sl, a_, z_, w_, h_, gilt if a_ < 3 else dark, frame=0.035, deep=0.022, passe=0.035 if w_ > 0.3 else 0)
    P.board(TW, 'art2', -5.95, 1.76, 0.44, 0.56, oak, frame=0.06, deep=0.03, passe=0.0)
    def shade(A): A.box('plate', -0.035, -0.012, -0.10, 0.035, 0, 0.05, brass, 0.004); A.pipe('arm', [(0, -0.01, -0.05), (0, -0.07, -0.09), (0, -0.13, -0.06), (0, -0.13, 0.0)], 0.008, brass, 6, 3); A.turn('candle', [[0.014, 0.0], [0.014, 0.07], [0.0, 0.072]], 0, -0.13, 0, milk, 8); A.turn('shade', [[0.092, 0.035], [0.048, 0.155]], 0, -0.13, 0, black, 18); A.turn('shade_in', [[0.046, 0.152], [0.090, 0.036]], 0, -0.13, 0, K.glow('#ffca7a', 0.9), 18)
    own(K, 'bp_sconce', shade)
    for x, y, h in ((PX, 5.30, 270), (PX, 3.02, 270), (-W, 2.62, 90), (-W, 4.28, 90), (PX, 0.62, 270)): K.put('bp_sconce', x, y, 1.72, h=h, solid=False); e = D.to(x, y, h, 0.13); K.lamp('bulb', e[0], e[1], 1.80, lm=230, k=2500, r=0.03)
    def bowl(A): A.turn('rim', [[0.165, -0.06], [0.18, -0.07], [0.195, -0.05], [0.19, -0.03], [0.17, -0.02]], 0, 0, 0, K.paint('#6b5236', 0.4, 0.7), 24); A.turn('glass', [[0.0, -0.17], [0.05, -0.165], [0.115, -0.135], [0.16, -0.085], [0.172, -0.055]], 0, 0, 0, milk, 24); A.turn('stem', [[0.05, -0.03], [0.055, 0.0]], 0, 0, 0, K.paint('#6b5236', 0.4, 0.7), 14); A.turn('tip', [[0.0, -0.195], [0.012, -0.185], [0.016, -0.168]], 0, 0, 0, brass, 10)
    own(K, 'bp_bowl', bowl)
    for x, y, lm in ((-3.4, 2.1, 1300), (-0.6, 2.2, 1200), (-3.4, 4.6, 1200), (-0.4, 4.7, 1100), (3.2, 2.2, 1200), (3.2, 5.4, 1200), (3.2, 8.4, 1000)): K.put('bp_bowl', x, y, H, solid=False); K.lamp('bulb', x, y, H - 0.24, lm=lm, k=3000, r=0.12)

    # ============================================================= the shop next door, as one sees it through the openings and the windows
    pine = K.mat('wood_oak', tint='#b98a58'); tins = [K.paint(c, 0.4) for c in ('#1f4a7a', '#a8272c', '#2f6a44', '#d8b04a', '#6a2f5a', '#e6dcc4', '#c8642c', '#24303c')]; R = __import__('random').Random(12)
    def goods(seed):      # a shelf's length of boxes, tins and jars, all plain
        def f(A):
            Q = __import__('random').Random(seed); x = -0.45
            while x < 0.42:
                w = Q.uniform(0.06, 0.12); h = Q.uniform(0.10, 0.22); m = Q.choice(tins); n = Q.randint(1, 3); k = Q.random()
                for i in range(n):
                    if x + w > 0.46: break
                    if k < 0.55: A.box('box', x + 0.003, -0.05, 0, x + w - 0.003, 0.05, h, m, 0.002); A.face('label', x + 0.012, h * 0.3, x + w - 0.012, h * 0.75, -0.0505, tins[5] if m != tins[5] else tins[0])
                    else: A.turn('tin', [[w * 0.46, 0.0], [w * 0.46, h * 0.8], [w * 0.40, h * 0.84], [0.0, h * 0.84]], x + w / 2, 0, 0, m, 12); A.turn('label', [[w * 0.465, h * 0.2], [w * 0.465, h * 0.62]], x + w / 2, 0, 0, tins[5] if m != tins[5] else tins[2], 12)
                    x += w
                x += 0.008
        return f
    [own(K, 'bp_goods%d' % i, goods(31 + i)) for i in range(4)]
    def shelf(x, y, h, w, zs, deep=0.32):
        A = At(K, x, y, h); [A.box('side', s * w / 2 - 0.015, -deep, 0, s * w / 2 + 0.015, 0, zs[-1] + 0.30, pine, 0.004, 2) for s in (-1, 1)]; A.box('back', -w / 2, -0.015, 0, w / 2, 0, zs[-1] + 0.30, pine, 0); A.box('top', -w / 2 - 0.02, -deep - 0.01, zs[-1] + 0.30, w / 2 + 0.02, 0, zs[-1] + 0.33, pine, 0.004, 0); A.block(-w / 2, -deep, w / 2, 0, 1.8)
        for z in zs: A.box('board', -w / 2, -deep, z - 0.022, w / 2, 0, z, pine, 0.003, 0); [A.put('bp_goods%d' % R.randrange(4), -w / 2 + 0.5 + i * 0.95, -0.20, z, solid=False) for i in range(int((w - 0.05) / 0.94))]
    for y in (3.2, 5.2, 7.2): shelf(W, y, 270, 1.95, (0.12, 0.50, 0.86, 1.22, 1.58))
    shelf(3.3, D_, 180, 1.95, (0.12, 0.50, 0.86, 1.22, 1.58)); shelf(3.25, 5.3, 270, 1.92, (0.12, 0.46, 0.80, 1.10), 0.30); shelf(3.25, 5.3, 90, 1.92, (0.12, 0.46, 0.80, 1.10), 0.30)
    K.put('pastry_case', 3.55, 2.25, h=0); K.box('shop_c', 2.30, 1.98, 0, 2.94, 2.52, 0.95, ox, 0.006); K.box('shop_t', 2.26, 1.94, 0.95, 2.96, 2.56, 0.99, black, 0.006); K.block(2.28, 1.95, 2.95, 2.55, 1.0); K.put('till_shop', 2.6, 2.28, 0.99, h=0, solid=False)
    for x in (2.05, 2.40, 2.72): K.put(('tea_pot_white', 'cake_stand', 'tea_set')[int((x - 2.0) * 3)], x, 0.42, 0.74, h=180, s=0.8, solid=False)
    K.box('win_shelf', 1.72, 0.24, 0.70, 3.02, 0.62, 0.74, pine, 0.004, 0); [K.box('win_leg', x, 0.26, 0, x + 0.04, 0.58, 0.70, pine) for x in (1.76, 2.94)]; K.block(1.72, 0.2, 3.02, 0.62, 0.74); K.wall([(PX, 0.0), (W, 0.0)])

    # a little light from nowhere, as in every photograph that was exposed long enough for the dark corners
    for x, y, z, lm, w, d, up_ in ((-1.5, 3.4, 1.5, 500, 5.6, 6.0, 1), (-1.5, 3.4, 2.5, 350, 5.6, 6.0, 0), (3.2, 5.5, 1.6, 350, 2.6, 9.5, 1)): K.lamp('panel', x, y, z, lm=lm, k=3100, w=w, d=d, aim=(x, y, 5.0 if up_ else 0.0))

    # ---- the small things
    D.fittings(K, [('exit', DOOR, 0.0, 0, 2.56), ('extinguisher', PX, 6.62, 270, 0.95), ('switch', PX, 0.30, 270, 1.24, 2), ('thermostat', CX1, 6.5, 90, 1.5), ('outlet', -W, 2.0, 90), ('vent', -W, 5.3, 90, 0.3, 0.4, 0.18)], [('sprinkler', -2.2, 1.0), ('sprinkler', -2.2, 5.2), ('smoke', -0.4, 1.2), ('vent', 0.2, 3.3), ('vent', -2.6, 3.3), ('camera', 0.9, 6.0), ('sprinkler', 3.2, 3.8)])

    # ---- who stands and walks where
    K.wall([(DOOR + 0.47, 0), (W, 0), (W, D_), (-W, D_), (-W, 0), (DOOR - 0.47, 0)]); way = lambda *p, **k: K.mark('way', 0, 0, pts=[list(q_) for q_ in p], **k)
    way((DOOR, 0.45), (-0.80, 1.3), (-0.35, 2.45), (0.10, 3.0), (0.10, 4.6), (0.05, 5.45), (1.20, 5.9), (1.20, 7.4), (0.75, 8.6)); way((-0.35, 2.45), (-2.45, 2.42), (-2.55, 3.4), (-2.55, 5.1), (0.05, 5.45)); way((-0.80, 1.3), (-2.3, 1.45)); way((-2.45, 2.42), (-3.3, 2.38), (-4.2, 2.38)); way((-0.80, 1.3), (0.15, 1.25)); way((-2.55, 5.1), (-4.0, 5.05)); way((1.20, 7.4), (2.35, 7.4), (2.35, 5.4), (2.35, 3.0)); way((1.20, 7.4), (0.0, 7.45), (-0.2, 7.3), staff=1)
    K.mark('stand', -0.15, 7.18, h=180, role='host'); K.mark('stand', 0.25, 5.30, h=180, role='server'); K.mark('order', -0.24, 5.62, 1.25, 0, at=[-0.24, 6.4]); K.mark('idle', 0.0, 1.55, h=0, role='queue', n=2); K.mark('idle', 2.45, 6.2, h=90, role='browse')

    K.cam('door', (-3.4, -8.6, 1.65), (-0.9, 0, 2.05), 24); K.cam('street', (6.8, -3.9, 1.6), (-3.2, -0.9, 2.05), 26); K.cam('in', (-0.15, 1.25, 1.55), (0.35, 6.3, 1.35), 22); K.cam('left', (0.9, 0.8, 1.5), (-3.9, 5.2, 1.35), 21); K.cam('shop', (2.3, 8.6, 1.55), (3.6, 1.0, 1.3), 22)
